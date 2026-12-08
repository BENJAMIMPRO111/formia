"""Short setup guide; installation is handled on the independent model page."""
import customtkinter as ctk
from .app import TEXT,MUTED,ACCENT
from .core import DATA,save_json

def build_guide(app,frame):
    ctk.CTkLabel(frame,text="Primeiros passos",font=("Segoe UI",29,"bold"),text_color=TEXT).pack(anchor="w")
    for title,body in [("Aplicativo pronto","O instalador inclui Python, Chromium, Playwright e PyAutoGUI. Python executa o aplicativo; Chromium e Playwright controlam o navegador; PyAutoGUI controla mouse e teclado."),
                       ("IA opcional","Na aba IA local, escolha um modelo e instale com um clique. Você não precisa baixar Python nem digitar comandos."),
                       ("Automação","Informe um domínio autorizado, grave ou descreva a tarefa e revise o fluxo antes de executar."),
                       ("Central comercial","Cadastre canais de servidor Discord autorizados ou prepare propostas para enviar manualmente.")]:
        card=ctk.CTkFrame(frame,fg_color="#252728",corner_radius=12);card.pack(fill="x",pady=5)
        ctk.CTkLabel(card,text=title,font=("Segoe UI",15,"bold"),text_color=TEXT).pack(anchor="w",padx=14,pady=(10,2))
        ctk.CTkLabel(card,text=body,font=("Segoe UI",12),text_color=MUTED,wraplength=600,justify="left").pack(anchor="w",padx=14,pady=(0,10))
    def start():
        save_json(DATA/"onboarding.json",{"seen":True});app.tabs.select(app.home)
    ctk.CTkButton(frame,text="Começar",fg_color=ACCENT,text_color="#202820",command=start).pack(anchor="w",pady=10)
