"""Optional local-only media service. Install dependencies separately."""
import io
import os
import threading
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.responses import Response
from faster_whisper import WhisperModel
from PIL import Image
from rembg import remove, new_session
import tempfile

from advanced import router
app = FastAPI()
app.include_router(router)
lock = threading.Lock()
whisper = None
session = None
@app.get("/health")
def health():
    return {"status": "ok"}
@app.post("/transcribe")
def transcribe(file: UploadFile):
    global whisper
    data = file.file.read(20*1024*1024+1)
    if not data or len(data)>20*1024*1024:
        raise HTTPException(400, "Invalid audio size")
    with lock, tempfile.NamedTemporaryFile(suffix=".audio", delete=False) as temp:
        temp.write(data)
        path=temp.name
    try:
        with lock:
            if whisper is None:
                whisper=WhisperModel("tiny", device="cpu", compute_type="int8")
            segments,_=whisper.transcribe(path, language="pt")
            return {"text":" ".join(s.text.strip() for s in segments)}
    finally:
        os.unlink(path)
@app.post("/remove-background")
def background(file: UploadFile):
    global session
    data=file.file.read(8*1024*1024+1)
    if not data or len(data)>8*1024*1024:
        raise HTTPException(400,"Invalid image size")
    with lock:
        with Image.open(io.BytesIO(data)) as img:
            if img.width*img.height>16000000:
                raise HTTPException(400,"Image dimensions too large")
        if session is None:
            session=new_session("u2netp")
        result=remove(data, session=session)
    return Response(result,media_type="image/png")
if __name__=="__main__":
    import uvicorn
    uvicorn.run(app,host="127.0.0.1",port=7869)
