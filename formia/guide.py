"""Guided setup with one-click optional local AI installation."""
import sys
import threading
import webbrowser
import tkinter as tk
import customtkinter as ctk
from .app import TEXT,MUTED,ACCENT
from tkinter import ttk,messagebox
from pathlib import Path
from .core import DATA,save_json
from .setup_ai import install_ai,installed_models

def environment():
    rows=["Ambiente Python: "+sys.version.split()[0]+(" (incluído)" if getattr(sys,"frozen",False) else "")]
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            rows.append("Navegador: "+("pronto" if Path(pw.chromium.executable_path).exists() else "ausente"))
    except Exception as e:rows.append("Navegador: "+str(e)[:140])
    models=installed_models()
    rows.append("IA local: "+("Ollama conectado" if models is not None else "não instalada ou desligada"))
    rows.append("Modelos: "+(", ".join(models) if models else "nenhum"))
    return "\n".join(rows)

def build_guide(app,frame):
    ttk.Label(frame,text="Tudo pronto para começar?",style="Title.TLabel").pack(anchor="w")
    ttk.Label(frame,text="Configure uma vez. Automatize tarefas sem precisar programar.",style="Muted.TLabel").pack(anchor="w",pady=(0,18))
    pane=ttk.Panedwindow(frame,orient="horizontal");pane.pack(fill="both",expand=True)
    left=ttk.Frame(pane,padding=(0,0,16,0));right=ttk.Frame(pane);pane.add(left,weight=3);pane.add(right,weight=2)
    scroll=ctk.CTkScrollableFrame(left,fg_color="transparent",corner_radius=0)
    scroll.pack(fill="both",expand=True)
    for number,title,desc in [
        ("01","Ambiente de execução","Python, Playwright, Chromium e PyAutoGUI já vêm no instalador. Nenhum download separado."),
        ("02","Inteligência artificial local","Opcional. Instale Ollama e o modelo de texto em um clique. Análise de imagens usa espaço adicional."),
        ("03","Sua primeira automação","Grave uma tarefa, organize as etapas e revise antes de executar."),
        ("04","Central comercial","Configure seu perfil, gere propostas e acompanhe contatos. Envie apenas mensagens revisadas."),
        ("05","Privacidade","Seus dados permanecem no computador. Use somente tarefas autorizadas e não grave senhas.")]:
        card=ctk.CTkFrame(scroll,fg_color="#222623",border_width=1,border_color="#354037",corner_radius=12)
        card.pack(fill="x",pady=(0,9))
        ctk.CTkLabel(card,text=number+"  /  "+title,text_color=TEXT,font=("Segoe UI",14,"bold")).pack(anchor="w",padx=14,pady=(12,3))
        label=ctk.CTkLabel(card,text=desc,text_color=MUTED,font=("Segoe UI",12),justify="left",anchor="w",wraplength=300)
        label.pack(fill="x",padx=14,pady=(0,12))
        card.bind("<Configure>",lambda e,w=label:w.configure(wraplength=max(160,e.width-32)),add="+")
    ttk.Label(right,text="Instalação assistida",style="Title.TLabel").pack(anchor="w",pady=(0,8))
    ttk.Label(right,text="Motor de automação incluído no instalador. IA opcional.",wraplength=360,style="Muted.TLabel").pack(anchor="w",pady=(0,12))
    vision=tk.BooleanVar(value=False)
    ttk.Checkbutton(right,text="Incluir análise de imagens (mais espaço)",variable=vision).pack(anchor="w")
    row=ttk.Frame(right);row.pack(fill="x",pady=10)
    def setup():
        include=vision.get()
        if not messagebox.askyesno("Instalar IA local","Baixar e instalar Ollama e o modelo de texto"+(" e de imagens" if include else "")+"? Pode usar vários GB de disco e internet."):return
        button.state(["disabled"]);check_btn.state(["disabled"]);bar.start(10)
        app.put(logs,"Iniciando instalação…\n");app.status.set("Instalando IA local…")
        def task():
            try:
                result=install_ai(include,lambda s:app.studio_events.put(("setup_progress",s)))
                app.studio_events.put(("setup_done",result))
            except Exception as e:app.studio_events.put(("setup_error",str(e)))
        threading.Thread(target=task,daemon=True).start()
    button=app.button(row,"Instalar IA local",setup,True)
    app.button(row,"Site oficial",lambda:webbrowser.open("https://ollama.com/download"))
    bar=ttk.Progressbar(right,mode="indeterminate");bar.pack(fill="x",pady=(0,10))
    ttk.Label(right,text="Diagnóstico e progresso").pack(anchor="w")
    logs=app.txt(right,8);logs.pack(fill="both",expand=True,pady=(4,8))
    app.put(logs,"Clique em Verificar instalação ou Instalar IA local.")
    def check():
        check_btn.state(["disabled"])
        def task():
            try:app.studio_events.put(("guide",environment()))
            except Exception as e:app.studio_events.put(("guide",str(e)))
        threading.Thread(target=task,daemon=True).start()
    def update(value):
        app.put(logs,value);check_btn.state(["!disabled"])
    def progress(value):
        logs.insert("end",value+"\n");logs.see("end");app.status.set(value)
    def finished(value):
        bar.stop();button.state(["!disabled"]);check_btn.state(["!disabled"]);progress(value)
    app.guide_update=update;app.guide_progress=progress;app.guide_finished=finished
    row=ttk.Frame(right);row.pack(fill="x")
    check_btn=app.button(row,"Verificar instalação",check)
    def done():
        save_json(DATA/"onboarding.json",{"seen":True});app.tabs.select(app.home)
    app.button(row,"Começar",done,True)
