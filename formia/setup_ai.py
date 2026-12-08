"""Install signed Ollama on Windows, then download only selected local models."""
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

MODELS={"text":"qwen2.5:1.5b","vision":"moondream"}
URL="https://ollama.com/download/OllamaSetup.exe"
FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)

def find_ollama():
    p=shutil.which("ollama")
    if p:return p
    root=Path(os.environ.get("LOCALAPPDATA",""))
    p=root/"Programs"/"Ollama"/"ollama.exe"
    return str(p) if p.is_file() else None

def installed_models():
    try:
        with urlopen("http://127.0.0.1:11434/api/tags",timeout=3) as r:
            return [m["name"] for m in json.load(r).get("models",[])]
    except Exception:
        return None

def download_installer(path,log):
    with urlopen(URL,timeout=60) as r,open(path,"wb") as dest:
        if not r.geturl().startswith("https://"):raise RuntimeError("Download não seguro.")
        total=int(r.headers.get("Content-Length") or 0);read=0;last=0
        while True:
            chunk=r.read(1024*1024)
            if not chunk:break
            dest.write(chunk);read+=len(chunk)
            if read>4*1024**3:raise RuntimeError("Instalador excedeu o limite de tamanho.")
            if read-last>=20*1024**2:
                log(f"Baixando Ollama: {read//1024**2} MB"+(f" / {total//1024**2} MB" if total else ""));last=read
        if total and read!=total:raise RuntimeError("Download incompleto.")

def verify_installer(path):
    ps=shutil.which("powershell.exe")
    if not ps:raise RuntimeError("PowerShell não encontrado; instale Ollama pelo site oficial.")
    cmd="$s=Get-AuthenticodeSignature -LiteralPath $env:FORMIA_INSTALLER; if ($s.Status -eq 'Valid' -and $s.SignerCertificate.Subject -match '(?:^|,\\s*)O=Ollama Inc\\.?\\s*(?:,|$)') {exit 0} else {exit 1}"
    env={**os.environ,"FORMIA_INSTALLER":str(path)}
    result=subprocess.run([ps,"-NoProfile","-NonInteractive","-Command",cmd],env=env,creationflags=FLAGS,timeout=90)
    if result.returncode:raise RuntimeError("Assinatura do instalador não reconhecida. Nada foi executado. Use o site oficial do Ollama.")

def install_ai(include_vision,log):
    return install_models([MODELS["text"]]+([MODELS["vision"]] if include_vision else []),log)

def install_models(wanted,log):
    allowed={"qwen2.5:1.5b","llama3.2:1b","gemma2:2b","moondream"}
    if not wanted or any(model not in allowed for model in wanted):raise ValueError("Modelo não autorizado.")
    if os.name!="nt":raise RuntimeError("Instalação automática disponível apenas no Windows.")
    ollama=find_ollama()
    if not ollama:
        with tempfile.TemporaryDirectory(prefix="formia-") as temp:
            installer=Path(temp)/"OllamaSetup.exe"
            log("Baixando Ollama do site oficial…")
            download_installer(installer,log)
            log("Verificando assinatura digital…")
            verify_installer(installer)
            log("Instalando Ollama…")
            subprocess.run([str(installer),"/VERYSILENT","/NORESTART","/SUPPRESSMSGBOXES"],check=True,timeout=900)
        ollama=find_ollama()
    if not ollama:raise RuntimeError("Ollama não encontrado após a instalação. Reinicie o Formia.")
    if installed_models() is None:
        log("Iniciando servidor local…")
        subprocess.Popen([ollama,"serve"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=FLAGS)
        for _ in range(40):
            if installed_models() is not None:break
            time.sleep(1)
        else:raise RuntimeError("Ollama não iniciou. Abra o aplicativo Ollama e tente novamente.")
    for model in wanted:
        models=installed_models() or []
        if model in models or model+":latest" in models:
            log(model+" já instalado.");continue
        log("Baixando "+model+" — mantenha a internet conectada.")
        subprocess.run([ollama,"pull",model],check=True,timeout=3600,creationflags=FLAGS,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        log(model+" instalado.")
    return "IA local pronta: "+", ".join(wanted)
