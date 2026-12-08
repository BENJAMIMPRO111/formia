"""Guided setup with one-click optional local AI installation."""
import sys
import threading
import webbrowser
import tkinter as tk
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
    intro=app.txt(left,14);intro.pack(fill="both",expand=True)
    intro.insert("1.0","""01   APLICATIVO E NAVEGADOR

Se você instalou pelo FormiaSetup.exe, Python, Playwright, Chromium e PyAutoGUI já estão incluídos. Python executa o programa, Chromium é o navegador de automação e PyAutoGUI controla o mouse e o teclado. Não precisa baixar esses componentes separadamente.

02   INTELIGÊNCIA ARTIFICIAL LOCAL (OPCIONAL)

Clique em Instalar IA local. O Formia baixa e verifica o instalador oficial do Ollama, instala o programa e baixa o modelo de texto Qwen 2.5 1.5B. Marque análise de imagens se quiser também instalar Moondream. O download pode ocupar vários GB e depende da internet. Depois os modelos funcionam localmente. Não há API paga.

03   CRIE SUA PRIMEIRA AUTOMAÇÃO

Abra Editor visual. Carregue a demonstração ou grave ações em um site autorizado. Revise as etapas antes de executar. Também pode descrever a tarefa e pedir à IA um rascunho de fluxo.

04   ORGANIZE SEUS CLIENTES

Na Central comercial, configure seu perfil, orçamento mínimo, disponibilidade e idioma. Importe um anúncio autorizado, gere uma proposta e revise. Use a integração oficial do Discord apenas em servidores autorizados.

05   PRIVACIDADE

Os dados ficam neste computador. O Formia não precisa de conta e não pede tokens de contas pessoais. Não grave senhas ou informações privadas.
""")
    intro.configure(state="disabled")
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
        save_json(DATA/"onboarding.json",{"seen":True});app.tabs.select(app.editor)
    app.button(row,"Começar",done,True)
