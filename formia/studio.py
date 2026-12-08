"""Visual editor and onboarding layered on the V1 desktop app."""
import json
import queue
import threading
import tkinter as tk
from tkinter import ttk,messagebox,simpledialog
from .app import App
from .core import ACTIONS,DEMO,DATA,validate,approved_url,load_json
from .recorder import record
from .planner import plan
from .discord_api import DiscordBot
from .guide import build_guide
from .home import build_home
from .models import build_models
from .inbox import build_inbox

DEFAULTS={"url":"https://example.com","selector":"h1","value":"","key":"Enter","seconds":1,"x":100,"y":100,"count":2,"steps":[{"action":"wait","seconds":1}]}

class Studio(App):
    def __init__(self):
        super().__init__()
        self.title("Formia")
        self.studio_events=queue.Queue()
        self.editor=ttk.Frame(self.tabs,padding=16)
        self.guide=ttk.Frame(self.tabs,padding=16)
        self.integration=ttk.Frame(self.tabs,padding=16)
        self.home=ttk.Frame(self.tabs,padding=16)
        self.models=ttk.Frame(self.tabs,padding=16)
        self.inbox=ttk.Frame(self.tabs,padding=10)
        self.tabs.tab(self.flows,text="Executor")
        self.tabs.tab(self.sales,text="Propostas")
        self.tabs.insert(0,self.home,text="Início")
        self.tabs.insert(1,self.models,text="IA local")
        self.tabs.insert(2,self.editor,text="Automação")
        self.tabs.insert(3,self.inbox,text="Central comercial")
        self.tabs.add(self.guide,text="Primeiros passos")
        self.tabs.add(self.integration,text="Discord oficial")
        self.rebuild_nav()
        self.edit_steps=[]
        self.recording=False
        self.planning=False
        self.discord_busy=False
        self.record_stop=threading.Event()
        self.drag_index=None
        self.build_editor()
        self.build_discord()
        build_guide(self,self.guide)
        build_models(self,self.models)
        build_inbox(self,self.inbox)
        build_home(self,self.home)
        links=ttk.Frame(self.settings);links.pack(fill="x",pady=(4,0))
        self.button(links,"Guia inicial",lambda:self.tabs.select(self.guide))
        self.button(links,"Integração Discord",lambda:self.tabs.select(self.integration))
        self.button(links,"IA local",lambda:self.tabs.select(self.models))
        self.load_editor()
        if not load_json(DATA/"onboarding.json",{}).get("seen"):
            self.tabs.select(self.home)
        else:
            self.tabs.select(self.home)
        self.after(100,self.poll_studio)

    def hosts_list(self):
        return [h.strip().lower() for h in self.editor_hosts.get().split(",") if h.strip()]

    def busy(self):
        return self.recording or self.planning

    def build_editor(self):
        f=self.editor
        ttk.Label(f,text="Automação",style="Title.TLabel").pack(anchor="w")
        ttk.Label(f,text="1. Escolha um site   •   2. Grave ou descreva   •   3. Revise e execute",style="Muted.TLabel").pack(anchor="w",pady=(0,12))
        top=ttk.Frame(f);top.pack(fill="x")
        self.editor_name=tk.StringVar(value="Novo fluxo")
        self.editor_hosts=tk.StringVar(value="example.com")
        self.start_url=tk.StringVar(value="https://example.com")
        for label,var in [("Nome",self.editor_name),("Domínios autorizados",self.editor_hosts),("URL inicial para gravação",self.start_url)]:
            c=ttk.Frame(top);c.pack(side="left",fill="x",expand=True,padx=(0,8))
            ttk.Label(c,text=label).pack(anchor="w")
            ttk.Entry(c,textvariable=var).pack(fill="x",pady=(4,10))
        split=ttk.Panedwindow(f,orient="horizontal");split.pack(fill="both",expand=True)
        left=ttk.Frame(split,padding=(0,0,12,0));right=ttk.Frame(split);split.add(left,weight=3);split.add(right,weight=2)
        ttk.Label(left,text="Etapas · arraste uma linha para mover").pack(anchor="w")
        self.tree=ttk.Treeview(left,columns=("number","action","params"),show="headings",selectmode="browse")
        for key,label,width in [("number","#",40),("action","Ação",125),("params","Parâmetros",340)]:
            self.tree.heading(key,text=label);self.tree.column(key,width=width,stretch=key=="params")
        table=ttk.Frame(left)
        table.pack(fill="both",expand=True,pady=6)
        self.tree.pack(in_=table,side="left",fill="both",expand=True)
        scroll=ttk.Scrollbar(table,orient="vertical",command=self.tree.yview)
        scroll.pack(side="right",fill="y");self.tree.configure(yscrollcommand=scroll.set)
        self.tree.tag_configure("even",background="#252b26")
        self.tree.tag_configure("odd",background="#202420")
        self.tree.bind("<ButtonPress-1>",self.drag_start,add="+")
        self.tree.bind("<ButtonRelease-1>",self.drag_end,add="+")
        self.tree.bind("<Double-1>",lambda _:self.edit_step())
        row=ttk.Frame(left);row.pack(fill="x")
        self.add_type=tk.StringVar(value="open")
        ttk.Combobox(row,values=list(ACTIONS),textvariable=self.add_type,state="readonly",width=16).pack(side="left",padx=(0,6))
        self.button(row,"Adicionar",self.add_step)
        self.button(row,"Editar",self.edit_step)
        self.button(row,"Excluir",self.delete_step)
        self.button(row,"↑",lambda:self.move(-1))
        self.button(row,"↓",lambda:self.move(1))
        row=ttk.Frame(left);row.pack(fill="x",pady=8)
        self.button(row,"Carregar do executor",self.load_editor)
        self.button(row,"Revisar e executar →",self.to_executor,True)
        ttk.Label(right,text="Gravação no navegador").pack(anchor="w")
        ttk.Label(right,text="Abra uma janela isolada, faça a tarefa e pare. Revise valores e seletores.",wraplength=350,style="Muted.TLabel").pack(anchor="w",pady=5)
        row=ttk.Frame(right);row.pack(fill="x",pady=(0,12))
        self.rec_btn=self.button(row,"Gravar",self.begin_record,True)
        self.rec_stop_btn=self.button(row,"Parar gravação",self.end_record);self.rec_stop_btn.state(["disabled"])
        ttk.Label(right,text="Descreva em português").pack(anchor="w")
        self.instructions=self.txt(right,9);self.instructions.pack(fill="both",expand=True,pady=6)
        self.instructions.insert("1.0","Abra https://example.com, leia o título h1 e salve uma captura da página.")
        row=ttk.Frame(right);row.pack(fill="x")
        self.plan_btn=self.button(row,"Gerar fluxo com IA local",self.begin_plan,True)
        ttk.Label(right,text="O fluxo gerado nunca é executado automaticamente.",style="Muted.TLabel",wraplength=350).pack(anchor="w",pady=6)

    def refresh(self,selected=None):
        self.tree.delete(*self.tree.get_children())
        for i,s in enumerate(self.edit_steps):
            params=json.dumps({k:v for k,v in s.items() if k!="action"},ensure_ascii=False)
            names={"open":"Abrir página","click":"Clicar","fill":"Preencher","select":"Selecionar","press":"Tecla","wait":"Aguardar","read":"Ler conteúdo","screenshot":"Capturar","repeat":"Repetir","desktop_click":"Mouse","desktop_write":"Digitar","desktop_key":"Teclado"}
            self.tree.insert("","end",iid=str(i),values=(f"{i+1:02}",names.get(s.get("action"),s.get("action","?")),params),tags=("even" if i%2==0 else "odd",))
        if selected is not None and 0<=selected<len(self.edit_steps):
            self.tree.selection_set(str(selected));self.tree.see(str(selected))

    def selected(self):
        s=self.tree.selection();return int(s[0]) if s else None

    def load_editor(self):
        if self.busy():return
        try:
            flow=self.get_flow()
            self.editor_name.set(flow["name"]);self.editor_hosts.set(", ".join(flow["hosts"]))
            self.edit_steps=flow["steps"];self.refresh()
        except Exception as e:messagebox.showerror("Editor",str(e))

    def add_step(self):
        if self.busy():return
        a=self.add_type.get()
        self.edit_steps.append({"action":a,**{k:DEFAULTS[k] for k in ACTIONS[a]}})
        self.refresh(len(self.edit_steps)-1);self.edit_step()

    def edit_step(self):
        if self.busy():return
        i=self.selected()
        if i is None:return
        original=self.edit_steps[i]
        win=tk.Toplevel(self);win.title("Editar · "+original["action"]);win.transient(self);win.grab_set()
        frame=ttk.Frame(win,padding=16);frame.pack(fill="both",expand=True)
        entries={}
        for key in ACTIONS[original["action"]]:
            ttk.Label(frame,text=key).pack(anchor="w")
            entry=self.txt(frame,4 if key=="steps" else 2);entry.pack(fill="x",pady=(3,8))
            value=original.get(key,DEFAULTS[key])
            entry.insert("1.0",json.dumps(value,ensure_ascii=False,indent=2) if key=="steps" else str(value))
            entries[key]=entry
        def save():
            try:
                s={"action":original["action"]}
                for key,w in entries.items():
                    value=self.get(w)
                    s[key]=json.loads(value) if key in ("steps","seconds","x","y","count") else value
                validate({"name":"step","hosts":self.hosts_list(),"steps":[s]})
                self.edit_steps[i]=s;self.refresh(i);win.destroy()
            except Exception as e:messagebox.showerror("Ação inválida",str(e),parent=win)
        row=ttk.Frame(frame);row.pack(fill="x")
        self.button(row,"Salvar",save,True);self.button(row,"Cancelar",win.destroy)

    def delete_step(self):
        if self.busy():return
        i=self.selected()
        if i is not None:self.edit_steps.pop(i);self.refresh(min(i,len(self.edit_steps)-1))

    def reorder(self,i,j):
        if self.busy() or not (0<=i<len(self.edit_steps) and 0<=j<len(self.edit_steps)):return
        self.edit_steps.insert(j,self.edit_steps.pop(i));self.refresh(j)

    def move(self,n):
        i=self.selected()
        if i is not None:self.reorder(i,i+n)

    def drag_start(self,e):
        row=self.tree.identify_row(e.y);self.drag_index=int(row) if row else None

    def drag_end(self,e):
        row=self.tree.identify_row(e.y)
        if row and self.drag_index is not None and int(row)!=self.drag_index:self.reorder(self.drag_index,int(row))
        self.drag_index=None

    def flow(self):
        return {"name":self.editor_name.get().strip(),"hosts":self.hosts_list(),"steps":self.edit_steps}

    def to_executor(self):
        if self.busy():return
        try:
            flow=self.flow();validate(flow);self.set_flow(flow);self.tabs.select(self.flows)
            self.status.set("Fluxo validado. Revise antes de executar.")
        except Exception as e:messagebox.showerror("Fluxo inválido",str(e))

    def begin_record(self):
        if self.busy() or (self.worker and self.worker.is_alive()):return
        try:
            url=self.start_url.get().strip();hosts=self.hosts_list();approved_url(url,hosts)
            if not messagebox.askyesno("Gravação autorizada","Gravar uma tarefa autorizada em navegador isolado? Não digite senhas, tokens ou dados privados. As etapas atuais serão substituídas."):return
        except Exception as e:messagebox.showerror("Gravação",str(e));return
        self.recording=True;self.record_stop.clear();self.edit_steps=[];self.refresh()
        self.rec_btn.state(["disabled"]);self.rec_stop_btn.state(["!disabled"])
        self.status.set("Gravação ativa. Faça a tarefa no navegador.")
        def task():
            try:
                result=record(url,hosts,self.record_stop,lambda s:self.studio_events.put(("record_step",s)))
                self.studio_events.put(("record_done",result))
            except Exception as e:self.studio_events.put(("record_error",str(e)))
        threading.Thread(target=task,daemon=True).start()

    def end_record(self):
        self.record_stop.set();self.status.set("Encerrando gravação…")

    def begin_plan(self):
        if self.busy():return
        if not messagebox.askyesno("Gerar fluxo","Substituir as etapas atuais por um rascunho da IA local?"):return
        if not self.save_settings(quiet=True):return
        request=self.get(self.instructions);hosts=self.hosts_list();model=self.profile["model"]
        self.planning=True;self.plan_btn.state(["disabled"]);self.status.set("Criando rascunho local…")
        def task():
            try:self.studio_events.put(("plan_done",plan(request,hosts,model)))
            except Exception as e:self.studio_events.put(("plan_error",str(e)))
        threading.Thread(target=task,daemon=True).start()

    def build_discord(self):
        f=self.integration
        ttk.Label(f,text="Discord · integração oficial",style="Title.TLabel").pack(anchor="w")
        ttk.Label(f,text="Somente bot em servidor autorizado. Sem DMs, envios em massa ou conta pessoal.",style="Muted.TLabel").pack(anchor="w",pady=(0,12))
        self.token=tk.StringVar();self.channel=tk.StringVar()
        for label,var,secret in [("Token do bot (somente memória)",self.token,True),("ID do canal autorizado",self.channel,False)]:
            ttk.Label(f,text=label).pack(anchor="w")
            ttk.Entry(f,textvariable=var,show="*" if secret else "").pack(fill="x",pady=(4,8))
        row=ttk.Frame(f);row.pack(fill="x")
        self.button(row,"Verificar bot",lambda:self.discord_task("verify"))
        self.button(row,"Ler últimas 10 mensagens",lambda:self.discord_task("recent"))
        self.button(row,"Limpar credenciais",lambda:self.token.set(""))
        ttk.Label(f,text="Mensagem individual (revise antes de enviar)").pack(anchor="w",pady=(12,4))
        self.discord_message=self.txt(f,8);self.discord_message.pack(fill="both",expand=True)
        row=ttk.Frame(f);row.pack(fill="x",pady=8)
        self.button(row,"Usar rascunho comercial",lambda:self.put(self.discord_message,self.get(self.output)))
        self.button(row,"Enviar com confirmação",lambda:self.discord_task("send"),True)
        ttk.Label(f,text="Crie um bot no Developer Portal, instale no seu servidor e conceda apenas View Channel, Read Message History e Send Messages. Para mensagens de outros usuários, verifique a disponibilidade do Message Content Intent.",wraplength=820,style="Muted.TLabel").pack(anchor="w")
        import webbrowser
        row=ttk.Frame(f);row.pack(fill="x",pady=6)
        self.button(row,"Developer Portal",lambda:webbrowser.open("https://discord.com/developers/applications"))

    def discord_task(self,kind):
        if self.discord_busy:return
        try:bot=DiscordBot(self.token.get(),self.channel.get())
        except Exception as e:messagebox.showerror("Discord",str(e));return
        msg=self.get(self.discord_message)
        if kind=="send" and not messagebox.askyesno("Confirmar envio",f"Enviar uma mensagem como bot no canal {bot.channel}?\n\n{msg[:500]}"):return
        if kind=="recent" and not messagebox.askyesno("Importar conversa","Importar as últimas 10 mensagens do canal autorizado para a central comercial?"):return
        self.discord_busy=True;self.status.set("Consultando Discord…")
        def task():
            try:
                data=bot.send(msg) if kind=="send" else bot.recent() if kind=="recent" else bot.verify().get("name","canal")
                self.studio_events.put(("discord_done",(kind,data)))
            except Exception as e:self.studio_events.put(("discord_error",str(e)))
        threading.Thread(target=task,daemon=True).start()

    def poll_studio(self):
        try:
            while True:
                kind,data=self.studio_events.get_nowait()
                if kind=="guide":self.guide_update(data)
                elif kind=="setup_progress":self.guide_progress(data)
                elif kind=="setup_done":self.guide_finished(data)
                elif kind=="setup_error":self.guide_finished("Falha: "+data)
                elif kind.startswith("models_"):self.models_event(kind,data)
                elif kind.startswith("inbox_"):self.inbox_event(kind,data)
                elif kind=="record_step":self.edit_steps.append(data);self.refresh(len(self.edit_steps)-1)
                elif kind.startswith("record_"):
                    self.recording=False;self.rec_btn.state(["!disabled"]);self.rec_stop_btn.state(["disabled"])
                    if kind=="record_done":self.edit_steps=data;self.refresh();self.status.set("Gravação pronta. Revise cada etapa.")
                    else:messagebox.showerror("Gravação",data);self.status.set("Gravação interrompida; etapas parciais disponíveis.")
                elif kind.startswith("plan_"):
                    self.planning=False;self.plan_btn.state(["!disabled"])
                    if kind=="plan_done":
                        self.editor_name.set(data["name"]);self.edit_steps=data["steps"];self.refresh();self.status.set("Rascunho criado. Confira seletores e ações.")
                    else:messagebox.showerror("IA local",data);self.status.set("Não foi possível criar o fluxo.")
                elif kind=="discord_done":
                    self.discord_busy=False;action,value=data
                    if action=="recent":
                        self.put(self.conversation,value);self.tabs.select(self.sales);self.status.set("Conversa importada. Revise antes de gerar.")
                    elif action=="send":self.status.set("Mensagem enviada pelo bot · "+str(value))
                    else:self.status.set("Bot autorizado no canal "+str(value))
                elif kind=="discord_error":
                    self.discord_busy=False;messagebox.showerror("Discord",data);self.status.set("Discord: operação não concluída.")
        except queue.Empty:pass
        self.after(100,self.poll_studio)

    def close(self):
        if self.recording:
            self.record_stop.set();self.after(300,self.close);return
        super().close()

if __name__=="__main__":
    Studio().mainloop()
