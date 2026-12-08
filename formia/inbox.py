"""Inbox for explicitly configured Discord server channels. No personal account or DMs."""
import threading
import tkinter as tk
from tkinter import messagebox,simpledialog
import customtkinter as ctk
from .app import TEXT,MUTED,ACCENT
from .core import DATA,load_json,save_json
from .discord_api import DiscordBot,channel_id

QUICK=[
 ("Interessado","Hey! I'm interested in the project. Could we go over the details?"),
 ("Agenda lotada","Hey, thanks for reaching out! I'm fully booked at the moment, but I'd love to stay in touch and reconnect when I'm available."),
 ("Disponível?","Hey! Are you still looking for someone for the project?"),
 ("Orçamento","What's the budget for this project?"),
 ("Manter contato","I'd be happy to stay in touch and discuss future opportunities.")]
def build_inbox(app,frame):
    ctk.CTkLabel(frame,text="Central comercial",text_color=TEXT,font=("Segoe UI",27,"bold")).pack(anchor="w")
    ctk.CTkLabel(frame,text="Conversas em canais Discord autorizados • envie como bot",text_color=MUTED,font=("Segoe UI",12)).pack(anchor="w",pady=(0,10))
    pane=ctk.CTkFrame(frame,fg_color="transparent");pane.pack(fill="both",expand=True)
    left=ctk.CTkFrame(pane,width=215,fg_color="#242627",corner_radius=14);left.pack(side="left",fill="y",padx=(0,10));left.pack_propagate(False)
    right=ctk.CTkFrame(pane,fg_color="#242627",corner_radius=14);right.pack(side="left",fill="both",expand=True)
    app.inbox_channels=load_json(DATA/"inbox-channels.json",[])
    if not isinstance(app.inbox_channels,list):app.inbox_channels=[]
    app.inbox_selected=None;app.inbox_cache={};app.inbox_busy=False;app.inbox_running=False;app.inbox_generation=0
    app.inbox_token=tk.StringVar()
    ctk.CTkLabel(left,text="Conversas",text_color=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w",padx=12,pady=(12,5))
    listing=ctk.CTkScrollableFrame(left,fg_color="transparent");listing.pack(fill="both",expand=True,padx=5)
    status=ctk.CTkLabel(left,text="Desconectado",text_color=MUTED,wraplength=185,justify="left");status.pack(anchor="w",padx=10,pady=5)
    title=ctk.CTkLabel(right,text="Selecione uma conversa",font=("Segoe UI",18,"bold"),text_color=TEXT);title.pack(anchor="w",padx=15,pady=(12,3))
    sub=ctk.CTkLabel(right,text="Nenhuma conversa selecionada",text_color=MUTED,font=("Segoe UI",11));sub.pack(anchor="w",padx=15)
    messages=ctk.CTkScrollableFrame(right,fg_color="#1d1f20",corner_radius=10);messages.pack(fill="both",expand=True,padx=12,pady=8)
    quick=ctk.CTkFrame(right,fg_color="transparent");quick.pack(fill="x",padx=12,pady=(0,5))
    composer=ctk.CTkTextbox(right,height=65,fg_color="#333637",border_width=1,border_color="#424643",corner_radius=9,text_color=TEXT,wrap="word");composer.pack(fill="x",padx=12,pady=4)
    footer=ctk.CTkFrame(right,fg_color="transparent");footer.pack(fill="x",padx=12,pady=(3,12))
    def compose(text):
        composer.delete("1.0","end");composer.insert("1.0",text)
    for label,msg in QUICK:
        ctk.CTkButton(quick,text=label,width=72,height=27,font=("Segoe UI",10),fg_color="#353a36",hover_color="#4b534b",text_color=TEXT,command=lambda m=msg:compose(m)).pack(side="left",padx=(0,4))
    def render():
        for w in messages.winfo_children():w.destroy()
        cid=app.inbox_selected;rows=app.inbox_cache.get(cid,[])
        item=next((x for x in app.inbox_channels if x.get("id")==cid),None)
        title.configure(text=item["name"] if item else "Selecione uma conversa")
        sub.configure(text="Discord · canal de servidor" if item else "Adicione um canal autorizado para começar")
        if not rows:
            ctk.CTkLabel(messages,text="Nenhuma mensagem disponível.",text_color=MUTED).pack(pady=25);return
        for msg in rows[-50:]:
            row=ctk.CTkFrame(messages,fg_color="transparent");row.pack(fill="x",pady=4)
            bubble=ctk.CTkFrame(row,fg_color="#374538" if msg["bot"] else "#292c2d",corner_radius=10)
            bubble.pack(side="right" if msg["bot"] else "left",padx=6)
            stamp=msg["timestamp"][11:16]
            ctk.CTkLabel(bubble,text=msg["author"]+(" · BOT" if msg["bot"] else "")+"  "+stamp,text_color=ACCENT if msg["bot"] else MUTED,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=10,pady=(5,0))
            ctk.CTkLabel(bubble,text=msg["content"],text_color=TEXT,justify="left",wraplength=340,font=("Segoe UI",12)).pack(anchor="w",padx=10,pady=(0,6))
    def choose(cid):
        app.inbox_selected=cid;refresh_list();render();poll_now()
    def refresh_list():
        for w in listing.winfo_children():w.destroy()
        for ch in app.inbox_channels:
            rows=app.inbox_cache.get(ch["id"],[])
            preview=(rows[-1]["content"].replace("\n"," ")[:25] if rows else "Sem mensagens")
            b=ctk.CTkButton(listing,text=ch["name"]+"\n"+preview,height=54,anchor="w",fg_color="#39463b" if ch["id"]==app.inbox_selected else "#2b2e2f",hover_color="#3d4540",text_color=TEXT,command=lambda cid=ch["id"]:choose(cid));b.pack(fill="x",pady=3)
    def add():
        if len(app.inbox_channels)>=5:messagebox.showinfo("Canais","Limite inicial: 5 canais autorizados.");return
        cid=simpledialog.askstring("Canal Discord","ID do canal de servidor autorizado:",parent=app)
        if not cid:return
        try:cid=channel_id(cid.strip())
        except ValueError as e:messagebox.showerror("Canal",str(e));return
        if any(x["id"]==cid for x in app.inbox_channels):choose(cid);return
        name=simpledialog.askstring("Nome","Nome do projeto ou conversa:",parent=app)
        if not name:return
        app.inbox_channels.append({"id":cid,"name":name[:60]});save_json(DATA/"inbox-channels.json",app.inbox_channels);choose(cid)
    def connect():
        if app.inbox_running:
            app.inbox_running=False;app.inbox_generation+=1;app.inbox_token.set("");app.inbox_cache={};status.configure(text="Desconectado");connect_btn.configure(text="Conectar bot");refresh_list();render();return
        token=simpledialog.askstring("Discord oficial","Token do seu bot de servidor (não use token pessoal):",show="*",parent=app)
        if not token:return
        if not messagebox.askyesno("Autorizar sincronização","Ler periodicamente as mensagens dos canais configurados? Use apenas canais em que você tem autorização. As mensagens ficam em memória nesta sessão."):return
        app.inbox_token.set(token);app.inbox_running=True;app.inbox_generation+=1;connect_btn.configure(text="Desconectar");poll_now()
    def poll_now():
        if not app.inbox_running or app.inbox_busy:return
        token=app.inbox_token.get();ids=[ch["id"] for ch in app.inbox_channels];generation=app.inbox_generation
        if not ids:status.configure(text="Adicione um canal");return
        app.inbox_busy=True
        def task():
            results={};errors=[]
            for cid in ids:
                try:results[cid]=DiscordBot(token,cid).messages()
                except Exception as e:errors.append(str(e))
            app.studio_events.put(("inbox_sync",(generation,results,errors)))
        threading.Thread(target=task,daemon=True).start()
    def tick():
        poll_now();app.after(20000,tick)
    def send():
        cid=app.inbox_selected;msg=composer.get("1.0","end-1c").strip()
        if not app.inbox_running or not cid:messagebox.showinfo("Discord","Conecte um bot e selecione um canal.");return
        if app.inbox_busy or not msg:return
        if not messagebox.askyesno("Enviar","Enviar esta mensagem como bot no canal selecionado?",parent=app):return
        token=app.inbox_token.get();generation=app.inbox_generation;app.inbox_busy=True
        def task():
            try:
                DiscordBot(token,cid).send(msg);app.studio_events.put(("inbox_sent",(generation,cid,msg)))
            except Exception as e:app.studio_events.put(("inbox_error",(generation,str(e))))
        threading.Thread(target=task,daemon=True).start()
    def event(kind,data):
        app.inbox_busy=False
        if data[0]!=app.inbox_generation:return
        if kind=="inbox_sync":
            _,results,errors=data
            changed=app.inbox_cache.get(app.inbox_selected)!=results.get(app.inbox_selected,app.inbox_cache.get(app.inbox_selected))
            app.inbox_cache.update(results);refresh_list()
            if changed:render()
            status.configure(text=("Erro: "+errors[0][:90]) if errors else "● Sincronizado • 20 s",text_color=MUTED if errors else ACCENT)
        elif kind=="inbox_sent":
            _,cid,msg=data
            if cid==app.inbox_selected and composer.get("1.0","end-1c").strip()==msg:compose("")
            poll_now()
        else:messagebox.showerror("Discord",data[1])
    def proposal():
        if app.inbox_selected:
            rows=app.inbox_cache.get(app.inbox_selected,[])
            app.put(app.conversation,"\n".join(m["author"]+": "+m["content"] for m in rows[-10:]))
        app.tabs.select(app.sales)
    ctk.CTkButton(footer,text="Criar proposta",fg_color="#353a36",width=110,command=proposal).pack(side="left")
    ctk.CTkButton(footer,text="Enviar  →",fg_color=ACCENT,text_color="#202820",width=105,hover_color="#e0edcf",command=send).pack(side="right")
    ctk.CTkButton(left,text="+ Canal",fg_color="#343a35",command=add).pack(fill="x",padx=10,pady=4)
    connect_btn=ctk.CTkButton(left,text="Conectar bot",fg_color=ACCENT,text_color="#202820",command=connect);connect_btn.pack(fill="x",padx=10,pady=(4,10))
    app.inbox_event=event;refresh_list();render();app.after(20000,tick)
