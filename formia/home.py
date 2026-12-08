"""A quiet assistant-style landing page."""
import customtkinter as ctk
from .visual import brand_image
from .app import TEXT,MUTED,ACCENT

def build_home(app,frame):
    content=ctk.CTkFrame(frame,fg_color="transparent")
    content.place(relx=.5,rely=.45,anchor="center",relwidth=.86)
    app.home_logo=brand_image(58)
    ctk.CTkLabel(content,image=app.home_logo,text="").pack(pady=(0,12))
    ctk.CTkLabel(content,text="O que vamos automatizar?",text_color=TEXT,font=("Segoe UI",30,"bold")).pack(pady=(0,7))
    ctk.CTkLabel(content,text="Descreva uma tarefa ou grave os passos. O Formia ajuda você a montar o fluxo.",text_color=MUTED,font=("Segoe UI",13),wraplength=500).pack(pady=(0,22))
    composer=ctk.CTkFrame(content,fg_color="#252728",corner_radius=20,border_width=1,border_color="#3b3e3c")
    composer.pack(fill="x",padx=5)
    app.home_prompt=ctk.CTkTextbox(composer,height=100,fg_color="transparent",text_color=TEXT,font=("Segoe UI",14),border_width=0,wrap="word")
    app.home_prompt.pack(fill="x",padx=14,pady=12)
    app.home_prompt.insert("1.0","")
    bar=ctk.CTkFrame(composer,fg_color="transparent");bar.pack(fill="x",padx=12,pady=(0,12))
    def create():
        request=app.home_prompt.get("1.0","end-1c").strip()
        app.tabs.select(app.editor)
        if request:app.put(app.instructions,request)
        app.status.set("Informe o domínio autorizado e gere o fluxo.")
    ctk.CTkButton(bar,text="Criar fluxo  →",fg_color=ACCENT,hover_color="#e0edcf",text_color="#202820",height=36,command=create,font=("Segoe UI",13,"bold")).pack(side="right")
    ctk.CTkLabel(bar,text="IA local  •  revise antes de executar",text_color=MUTED,font=("Segoe UI",11)).pack(side="left")
    row=ctk.CTkFrame(content,fg_color="transparent");row.pack(pady=15)
    for title,target in [("Gravar tarefa",app.editor),("Escolher IA",app.models),("Conversas",app.inbox)]:
        ctk.CTkButton(row,text=title,width=116,height=33,fg_color="#252728",hover_color="#353a36",text_color=TEXT,border_width=1,border_color="#3b3e3c",command=lambda t=target:app.tabs.select(t)).pack(side="left",padx=4)
    ctk.CTkButton(content,text="Como começar",fg_color="transparent",hover_color="#252728",text_color=MUTED,command=lambda:app.tabs.select(app.guide)).pack()
