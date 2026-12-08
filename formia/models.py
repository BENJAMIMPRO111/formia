"""Dedicated local model gallery."""
import threading
import webbrowser
import customtkinter as ctk
from tkinter import messagebox
from .app import TEXT,MUTED,ACCENT
from .visual import brand_image
from .setup_ai import installed_models,install_models
from .core import DATA,save_json

CATALOG=[
 ("qwen2.5:1.5b","Qwen 2.5","qwen","Texto • 1,5B","Leve, recomendado para comandos e propostas.","Cerca de 1 GB"),
 ("llama3.2:1b","Llama 3.2","llama","Texto • 1B","Modelo pequeno para tarefas de texto.","Cerca de 1,3 GB"),
 ("gemma2:2b","Gemma 2","gemma","Texto • 2B","Alternativa para geração de texto.","Cerca de 1,6 GB"),
 ("moondream","Moondream","vision","Visão","Interpreta imagens e referências visuais.","Cerca de 1,8 GB")]
def present(model,installed):
    return model in installed or model+":latest" in installed

def build_models(app,frame):
    ctk.CTkLabel(frame,text="IA local",text_color=TEXT,font=("Segoe UI",29,"bold")).pack(anchor="w")
    ctk.CTkLabel(frame,text="Escolha o modelo que combina com seu computador. Sem API paga.",text_color=MUTED,font=("Segoe UI",13)).pack(anchor="w",pady=(0,14))
    header=ctk.CTkFrame(frame,fg_color="#252728",corner_radius=12);header.pack(fill="x",pady=(0,12))
    state=ctk.CTkLabel(header,text="Verificando Ollama…",text_color=MUTED,font=("Segoe UI",13));state.pack(side="left",padx=14,pady=12)
    scroll=ctk.CTkScrollableFrame(frame,fg_color="transparent");scroll.pack(fill="both",expand=True)
    scroll.grid_columnconfigure(0,weight=1,uniform="model");scroll.grid_columnconfigure(1,weight=1,uniform="model")
    controls={};app.model_busy=False;app.model_installed=[];app.model_images=[]
    def select(model,kind):
        if not present(model,app.model_installed):return
        key="vision_model" if kind=="vision" else "model"
        app.profile[key]=model;app.pvars[key].set(model);save_json(DATA/"profile.json",app.profile)
        update(app.model_installed)
        app.status.set("Modelo padrão: "+model)
    def update(installed):
        app.model_installed=installed or []
        state.configure(text="●  Ollama conectado" if installed is not None else "Ollama não conectado",text_color=ACCENT if installed is not None else MUTED)
        for model,(status,download,choose,kind) in controls.items():
            ready=present(model,app.model_installed)
            current=app.profile.get("vision_model" if kind=="vision" else "model")==model
            status.configure(text="Padrão" if ready and current else "Instalado" if ready else "Não instalado",text_color=ACCENT if ready else MUTED)
            download.configure(text="Instalado" if ready else "Instalar",state="disabled" if ready or app.model_busy else "normal")
            choose.configure(state="normal" if ready and not current and not app.model_busy else "disabled")
    def check():
        threading.Thread(target=lambda:app.studio_events.put(("models_status",installed_models())),daemon=True).start()
    def download(model):
        if app.model_busy:return
        if not messagebox.askyesno("Instalar modelo","Baixar "+model+" e instalar Ollama se necessário? O download usa internet e pode ocupar vários GB."):return
        app.model_busy=True;update(app.model_installed);progress.start()
        log.configure(text="Preparando instalação…")
        def task():
            try:
                result=install_models([model],lambda s:app.studio_events.put(("models_progress",s)))
                app.studio_events.put(("models_done",result))
            except Exception as e:app.studio_events.put(("models_error",str(e)))
        threading.Thread(target=task,daemon=True).start()
    for i,(model,name,kind,category,desc,size) in enumerate(CATALOG):
        card=ctk.CTkFrame(scroll,fg_color="#252728",corner_radius=15,border_width=1,border_color="#373a38")
        card.grid(row=i//2,column=i%2,padx=5,pady=6,sticky="nsew")
        top=ctk.CTkFrame(card,fg_color="transparent");top.pack(fill="x",padx=15,pady=(14,7))
        image=brand_image(46,kind);app.model_images.append(image)
        ctk.CTkLabel(top,image=image,text="").pack(side="left")
        titles=ctk.CTkFrame(top,fg_color="transparent");titles.pack(side="left",padx=10)
        ctk.CTkLabel(titles,text=name,text_color=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w")
        ctk.CTkLabel(titles,text=category,text_color=MUTED,font=("Segoe UI",11)).pack(anchor="w")
        ctk.CTkLabel(card,text=desc,text_color=MUTED,font=("Segoe UI",12),wraplength=260,justify="left").pack(anchor="w",padx=15)
        ctk.CTkLabel(card,text=size,text_color=MUTED,font=("Segoe UI",11)).pack(anchor="w",padx=15,pady=4)
        status=ctk.CTkLabel(card,text="Verificando",text_color=MUTED,font=("Segoe UI",11));status.pack(anchor="w",padx=15)
        row=ctk.CTkFrame(card,fg_color="transparent");row.pack(fill="x",padx=15,pady=(8,14))
        dl=ctk.CTkButton(row,text="Instalar",width=86,fg_color=ACCENT,text_color="#202820",hover_color="#e0edcf",command=lambda m=model:download(m));dl.pack(side="left",padx=(0,6))
        ch=ctk.CTkButton(row,text="Usar",width=65,fg_color="#3b423b",text_color=TEXT,command=lambda m=model,k=kind:select(m,k));ch.pack(side="left")
        controls[model]=(status,dl,ch,kind)
    log=ctk.CTkLabel(frame,text="Modelos rodam localmente. Os tamanhos são aproximados.",text_color=MUTED,wraplength=640);log.pack(anchor="w",pady=(8,3))
    progress=ctk.CTkProgressBar(frame,mode="indeterminate",progress_color=ACCENT);progress.pack(fill="x",pady=(0,8));progress.set(0)
    ctk.CTkButton(header,text="Atualizar",width=90,fg_color="#3b423b",command=check).pack(side="right",padx=12)
    ctk.CTkButton(header,text="Ollama",width=70,fg_color="transparent",text_color=MUTED,command=lambda:webbrowser.open("https://ollama.com/download")).pack(side="right")
    def event(kind,data):
        if kind=="models_status":update(data)
        elif kind=="models_progress":log.configure(text=data)
        else:
            app.model_busy=False;progress.stop();progress.set(0);log.configure(text=("Falha: " if kind=="models_error" else "")+str(data));update(app.model_installed);check()
    app.models_event=event;update(None);check()
