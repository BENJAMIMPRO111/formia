"""Optional local inference. Models are loaded on demand, not bundled."""
import io
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, Form
from fastapi.responses import Response
import threading

router = APIRouter()
lock = threading.Lock()
def fail(e):
    return HTTPException(503, str(e)[:1200])
def run(args, timeout=600, cwd=None):
    p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=False)
    if p.returncode:
        raise RuntimeError(p.stderr.decode(errors="replace")[-1500:])
    return p.stdout
def external(name):
    p=shutil.which(name)
    if not p:
        raise RuntimeError(name+" is not installed or not on PATH")
    return p
def media(file, path, limit=50*1024*1024):
    data=file.file.read(limit+1)
    if not data or len(data)>limit:
        raise ValueError("Invalid file size")
    path.write_bytes(data)
@router.get("/advanced/health")
def health():
    import importlib.util
    return {"kokoro":bool(importlib.util.find_spec("kokoro")),"diffusers":bool(importlib.util.find_spec("diffusers")),"ffmpeg":bool(shutil.which("ffmpeg")),"playwright":bool(importlib.util.find_spec("playwright")),"lighthouse":bool(shutil.which("lighthouse")),"triposr":bool(os.environ.get("FORMIA_TRIPOSR_DIR")),"rife":bool(os.environ.get("FORMIA_RIFE_DIR"))}
@router.post("/advanced/voice")
def voice(text:str=Form(...)):
    if not text.strip() or len(text)>4000: raise HTTPException(400,"Invalid text")
    try:
        with lock:
            from kokoro import KPipeline
            import numpy as np
            import soundfile as sf
            pipeline=KPipeline(lang_code="p",repo_id="hexgrad/Kokoro-82M")
            chunks=[audio for _,_,audio in pipeline(text,voice="pf_dora",speed=1)]
            if not chunks: raise ValueError("No audio")
            buf=io.BytesIO()
            sf.write(buf,np.concatenate(chunks),24000,format="WAV")
            return Response(buf.getvalue(),media_type="audio/wav")
    except Exception as e: raise fail(e)
@router.post("/advanced/image")
def image(prompt:str=Form(...)):
    if not prompt.strip() or len(prompt)>4000: raise HTTPException(400,"Invalid prompt")
    try:
        with lock:
            import torch
            from diffusers import AutoPipelineForText2Image
            device="cuda" if torch.cuda.is_available() else "cpu"
            dtype=torch.float16 if device=="cuda" else torch.float32
            pipe=AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo",torch_dtype=dtype).to(device)
            result=pipe(prompt,num_inference_steps=1,guidance_scale=0.0,height=512,width=512).images[0]
            buf=io.BytesIO();result.save(buf,format="PNG")
            del pipe
            if device=="cuda": torch.cuda.empty_cache()
            return Response(buf.getvalue(),media_type="image/png")
    except Exception as e: raise fail(e)
@router.post("/advanced/video")
def video(prompt:str=Form(...)):
    if not prompt.strip() or len(prompt)>4000: raise HTTPException(400,"Invalid prompt")
    try:
        with lock, tempfile.TemporaryDirectory() as d:
            import torch
            from diffusers import LTXPipeline
            from diffusers.utils import export_to_video
            if not torch.cuda.is_available(): raise RuntimeError("Local LTX requires a compatible CUDA GPU")
            pipe=LTXPipeline.from_pretrained("Lightricks/LTX-Video",torch_dtype=torch.bfloat16)
            pipe.enable_model_cpu_offload()
            frames=pipe(prompt=prompt,width=448,height=256,num_frames=33,num_inference_steps=20).frames[0]
            path=Path(d)/"video.mp4";export_to_video(frames,str(path),fps=24)
            result=path.read_bytes();del pipe;torch.cuda.empty_cache()
            return Response(result,media_type="video/mp4")
    except Exception as e: raise fail(e)
@router.post("/advanced/mesh")
def mesh(file:UploadFile):
    try:
        with lock,tempfile.TemporaryDirectory() as d:
            root=Path(os.environ["FORMIA_TRIPOSR_DIR"]).resolve()
            if not (root/"run.py").is_file(): raise RuntimeError("Configure a TripoSR checkout")
            inp=Path(d)/"input.png"
            from PIL import Image
            data=file.file.read(8*1024*1024+1)
            if len(data)>8*1024*1024: raise ValueError("Image too large")
            with Image.open(io.BytesIO(data)) as img:
                if img.width*img.height>16000000: raise ValueError("Image too large")
                img.convert("RGB").save(inp)
            out=Path(d)/"out"
            python=os.environ.get("FORMIA_TRIPOSR_PYTHON","python")
            run([python,str(root/"run.py"),str(inp),"--output-dir",str(out),"--model-save-format","obj"],cwd=root)
            paths=list(out.rglob("*.obj"))
            if not paths: raise RuntimeError("Mesh not generated")
            return Response(paths[0].read_bytes(),media_type="model/obj")
    except Exception as e: raise fail(e)
@router.post("/advanced/frames")
def frames(file:UploadFile):
    try:
        with lock,tempfile.TemporaryDirectory() as d:
            from zipfile import ZipFile, ZIP_DEFLATED
            inp=Path(d)/"input.mp4";media(file,inp)
            run([external("ffmpeg"),"-nostdin","-v","error","-i",str(inp),"-t","15","-vf","fps=12,scale=720:-2","-frames:v","180",str(Path(d)/"frame-%04d.jpg")])
            buf=io.BytesIO()
            with ZipFile(buf,"w",ZIP_DEFLATED) as z:
                for p in sorted(Path(d).glob("frame-*.jpg")): z.write(p,p.name)
            return Response(buf.getvalue(),media_type="application/zip")
    except Exception as e: raise fail(e)
@router.post("/advanced/interpolate")
def interpolate(file:UploadFile):
    try:
        with lock,tempfile.TemporaryDirectory() as d:
            root=Path(os.environ["FORMIA_RIFE_DIR"]).resolve()
            if not (root/"inference_video.py").is_file(): raise RuntimeError("Configure the RIFE checkout and weights")
            inp=Path(d)/"input.mp4";media(file,inp);out=Path(d)/"smooth.mp4"
            python=os.environ.get("FORMIA_RIFE_PYTHON","python")
            run([python,str(root/"inference_video.py"),"--video",str(inp),"--exp","1","--output",str(out)],cwd=root)
            if not out.is_file(): raise RuntimeError("No interpolated video")
            return Response(out.read_bytes(),media_type="video/mp4")
    except Exception as e: raise fail(e)
@router.post("/advanced/audit")
def audit(html:str=Form(...)):
    if len(html)>4000000: raise HTTPException(400,"HTML too large")
    try:
        from playwright.sync_api import sync_playwright
        import base64
        result=[]
        # Audit a static, isolated document only. Do not execute generated scripts.
        wrapped='<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src data:; font-src data:; form-action \'none\'">'+html
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True)
            try:
                for w,h in [(375,812),(768,1024),(1440,900)]:
                    page=browser.new_page(viewport={"width":w,"height":h},java_script_enabled=False)
                    page.route("**/*",lambda route:route.abort())
                    page.set_content(wrapped,wait_until="domcontentloaded")
                    metrics=page.evaluate("() => ({width:innerWidth, content:document.documentElement.scrollWidth, title:document.title})")
                    result.append({"viewport":str(w)+"x"+str(h),"overflow":metrics["content"]>w,"screenshot":"data:image/png;base64,"+base64.b64encode(page.screenshot()).decode()})
                    page.close()
            finally: browser.close()
        return {"results":result}
    except Exception as e: raise fail(e)
@router.post("/advanced/lighthouse")
def lighthouse(html:str=Form(...)):
    if len(html)>4000000: raise HTTPException(400,"HTML too large")
    try:
        import json
        import http.server
        with tempfile.TemporaryDirectory() as d:
            # Apply CSP in HTTP response rather than trusting embedded markup.
            payload=html.encode()
            class Handler(http.server.BaseHTTPRequestHandler):
                def do_GET(self):
                    self.send_response(200)
                    self.send_header("Content-Type","text/html; charset=utf-8")
                    self.send_header("Content-Security-Policy","default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; form-action 'none'; base-uri 'none'")
                    self.end_headers();self.wfile.write(payload)
                def log_message(self,*args): pass
            server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
            thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
            try:
                out=Path(d)/"report.json"
                run([external("lighthouse"),"http://127.0.0.1:"+str(server.server_port),"--output=json","--output-path="+str(out),"--chrome-flags=--headless --disable-background-networking","--quiet"],timeout=180)
                report=json.loads(out.read_text(encoding="utf-8"))
                return {"categories":{k:v.get("score") for k,v in report.get("categories",{}).items()}}
            finally: server.shutdown();server.server_close();thread.join()
    except Exception as e: raise fail(e)
