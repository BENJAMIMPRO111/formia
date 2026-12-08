"""In-app installation guide, local environment check and copyable commands."""
import sys
import json
import importlib.util
import webbrowser
import threading
from urllib.request import urlopen
from tkinter import ttk
from .core import DATA, save_json

COMMANDS=[
 ("Instalar dependências (Windows)","install.bat"),
 ("Instalar navegador de automação",r".venv\Scripts\python.exe -m playwright install chromium"),
 ("Baixar modelo de texto (cerca de 1 GB)","ollama pull qwen2.5:1.5b"),
 ("Baixar modelo visual (opcional)","ollama pull moondream"),
 ("Iniciar Ollama se não estiver rodando","ollama serve"),
]
def environment():
    rows=[f"Python: {sys.version.split()[0]}"]
    for module,label in [("playwright","Playwright"),("pyautogui","PyAutoGUI")]:
        rows.append(label+": "+("instalado" if importlib.util.find_spec(module) else "ausente"))
    try:
        from playwright.sync_api import sync_playwright
        from pathlib import Path
        with sync_playwright() as pw:
            rows.append("Chromium: "+("instalado" if Path(pw.chromium.executable_path).exists() else "ausente"))
    except Exception:
        rows.append("Chromium: não verificado")
    try:
        with urlopen("http://127.0.0.1:11434/api/tags",timeout=4) as r:
            models=[m["name"] for m in json.load(r).get("models",[])]
        rows.append("Ollama: conectado")
        rows.append("Modelos: "+(", ".join(models) or "nenhum instalado"))
    except Exception:
        rows.append("Ollama: indisponível (opcional)")
    return "\n".join(rows)

def build_guide(app,frame):
    ttk.Label(frame,text="Comece por aqui",style="Title.TLabel").pack(anchor="w")
    ttk.Label(frame,text="Tudo roda no seu computador. A IA é opcional.",style="Muted.TLabel").pack(anchor="w",pady=(0,10))
    content=ttk.Panedwindow(frame,orient="horizontal");content.pack(fill="both",expand=True)
    left=ttk.Frame(content,padding=(0,0,10,0));right=ttk.Frame(content)
    content.add(left,weight=3);content.add(right,weight=2)
    text=app.txt(left,20);text.pack(fill="both",expand=True)
    text.insert("1.0", """01  PYTHON 3.12 — obrigatório
Python é a linguagem e o ambiente que executa o Formia. Se você está lendo esta tela, já possui uma instalação funcional. Em outro PC, baixe Python 3.12 (64 bits), instale com o launcher py e a opção Add Python to PATH. Python 3.11 também é suportado.

02  PLAYWRIGHT + CHROMIUM — automação web
Playwright controla um navegador de teste separado do seu navegador pessoal. Chromium é o navegador usado por ele. install.bat instala ambos em um ambiente isolado (.venv), junto com PyAutoGUI, que controla mouse e teclado no desktop.

03  OLLAMA — opcional, para inteligência artificial local
Instale Ollama no Windows. Ele executa os modelos diretamente na sua máquina, sem API paga. Abra PowerShell e execute os comandos à direita, um de cada vez. O download usa internet; as inferências ficam locais. Não precisa instalar modelos para usar o editor visual, a gravação ou os modelos básicos de mensagem.

04  MODELOS DE IA
Qwen 2.5 1.5B interpreta instruções e cria propostas. É um modelo pequeno, mas pode cometer erros. Moondream interpreta imagens e é opcional; não instale se não precisar. A memória necessária depende do modelo e do computador. Confira os nomes em Configurações.

05  PRIMEIRA AUTOMAÇÃO
Abra Editor visual, carregue a Demo na aba Automações ou crie etapas. Para gravar, autorize o domínio, informe a URL, clique Gravar e demonstre a tarefa. Pare a gravação, revise cada etapa e envie ao executor. Para criar com IA, descreva a tarefa e revise os seletores sugeridos.

06  CENTRAL COMERCIAL
Preencha seu perfil, informe orçamento e disponibilidade, cole o anúncio autorizado e escolha IA local ou Modelo básico. Revise as propostas antes de enviar. O Discord oficial usa um bot de servidor autorizado, não sua conta pessoal.

07  DADOS E SEGURANÇA
Fluxos e propostas são armazenados localmente. Não grave senhas, tokens ou informações privadas. Utilize apenas sites e tarefas autorizados. Você pode interromper uma execução e revisar qualquer ação antes de iniciar.
""")
    text.configure(state="disabled")
    def link(label,url):
        app.button(right,label,lambda:webbrowser.open(url))
    row=ttk.Frame(right);row.pack(fill="x",pady=(0,6))
    app.button(row,"Python",lambda:webbrowser.open("https://www.python.org/downloads/"))
    app.button(row,"Ollama",lambda:webbrowser.open("https://ollama.com/download"))
    ttk.Label(right,text="Comandos (copie para o terminal)").pack(anchor="w")
    for label,command in COMMANDS:
        ttk.Label(right,text=label,style="Muted.TLabel").pack(anchor="w",pady=(7,2))
        row=ttk.Frame(right);row.pack(fill="x")
        entry=ttk.Entry(row);entry.insert(0,command);entry.configure(state="readonly");entry.pack(side="left",fill="x",expand=True,padx=(0,5))
        def copy(c=command):
            app.clipboard_clear();app.clipboard_append(c);app.status.set("Comando copiado.")
        app.button(row,"Copiar",copy)
    ttk.Label(right,text="Diagnóstico do ambiente").pack(anchor="w",pady=(12,4))
    result=app.txt(right,6);result.pack(fill="both",expand=True)
    app.put(result,"Clique Verificar instalação.")
    def check():
        btn.state(["disabled"])
        threading.Thread(target=lambda:app.studio_events.put(("guide",environment())),daemon=True).start()
    def update(value):
        app.put(result,value);btn.state(["!disabled"])
    app.guide_update=update
    row=ttk.Frame(right);row.pack(fill="x",pady=(6,0))
    btn=app.button(row,"Verificar instalação",check)
    def done():
        save_json(DATA/"onboarding.json",{"seen":True})
        app.tabs.select(app.editor)
    app.button(row,"Começar",done,True)
