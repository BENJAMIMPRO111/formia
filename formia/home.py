"""Home screen — no cloud calls, only local workspace navigation."""
import customtkinter as ctk
from .app import TEXT,MUTED,ACCENT

def build_home(app,frame):
    hero=ctk.CTkFrame(frame,fg_color="#263629",corner_radius=20,border_width=1,border_color="#405440")
    hero.pack(fill="x",pady=(0,16))
    ctk.CTkLabel(hero,text="SEU TEMPO, DE VOLTA.",text_color=ACCENT,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=24,pady=(20,6))
    ctk.CTkLabel(hero,text="Automatize o repetitivo.",font=("Segoe UI",31,"bold"),text_color=TEXT).pack(anchor="w",padx=24)
    ctk.CTkLabel(hero,text="Crie fluxos, encontre oportunidades e organize seu trabalho em um só lugar.",text_color="#c0d0bd",font=("Segoe UI",13),wraplength=550,justify="left").pack(anchor="w",padx=24,pady=(7,14))
    ctk.CTkButton(hero,text="Criar automação   →",fg_color=ACCENT,hover_color="#d9edc9",text_color="#192419",height=40,corner_radius=8,font=("Segoe UI",13,"bold"),command=lambda:app.tabs.select(app.editor)).pack(anchor="w",padx=24,pady=(0,20))
    ctk.CTkLabel(frame,text="Seu espaço de trabalho",font=("Segoe UI",19,"bold"),text_color=TEXT).pack(anchor="w",pady=(0,9))
    grid=ctk.CTkFrame(frame,fg_color="transparent")
    grid.pack(fill="both",expand=True)
    for col in range(2):grid.grid_columnconfigure(col,weight=1,uniform="home")
    items=[("01  /  CONSTRUIR","Editor visual","Grave ações ou descreva uma tarefa.",app.editor),
           ("02  /  EXECUTAR","Automações","Valide, execute e acompanhe resultados.",app.flows),
           ("03  /  NEGOCIAR","Central comercial","Propostas, contatos e disponibilidade.",app.sales),
           ("04  /  CONFIGURAR","IA local","Instale modelos ou verifique o ambiente.",app.guide)]
    for i,(tag,title,desc,target) in enumerate(items):
        card=ctk.CTkFrame(grid,fg_color="#222623",corner_radius=14,border_width=1,border_color="#343d35")
        card.grid(row=i//2,column=i%2,sticky="nsew",padx=(0,7) if i%2==0 else (7,0),pady=(0,10))
        ctk.CTkLabel(card,text=tag,text_color=ACCENT,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=15,pady=(13,4))
        ctk.CTkLabel(card,text=title,text_color=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w",padx=15)
        ctk.CTkLabel(card,text=desc,text_color=MUTED,font=("Segoe UI",11),wraplength=240,justify="left").pack(anchor="w",padx=15,pady=(2,8))
        ctk.CTkButton(card,text="Abrir  →",height=28,width=92,fg_color="#354136",hover_color="#475747",text_color=TEXT,command=lambda t=target:app.tabs.select(t)).pack(anchor="w",padx=15,pady=(0,12))
