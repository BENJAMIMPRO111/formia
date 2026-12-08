"""Formia desktop V1."""
import json
import queue
import threading
import tkinter as tk
import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from datetime import datetime
from .core import DATA, DEMO, ACTIONS, Runner, Stopped, validate, needs_desktop, load_json, save_json
from .commercial import DEFAULT_PROFILE, eligible, draft, template

BG = "#171917"
PANEL = "#222623"
TEXT = "#f2f3ef"
MUTED = "#9da89e"
ACCENT = "#c8e5ae"

class App(tk.Tk):
    def __init__(self):
        ctk.set_appearance_mode("dark")
        super().__init__()
        self.title("Formia · Local automation studio")
        sw,sh=self.winfo_screenwidth(),self.winfo_screenheight()
        self.geometry(f"{min(1280,sw-50)}x{min(820,sh-90)}")
        self.minsize(min(1000,sw-50),min(640,sh-90))
        self.configure(bg=BG)
        DATA.mkdir(parents=True, exist_ok=True)
        self.profile = {**DEFAULT_PROFILE, **load_json(DATA / "profile.json", {})}
        self.contacts = load_json(DATA / "contacts.json", [])
        self.events = queue.Queue()
        self.stop = threading.Event()
        self.worker = None
        self.drafting = False
        self.image_path = ""
        self.last_draft = None
        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure(".", background=BG, foreground=TEXT, fieldbackground=PANEL, font=("Segoe UI", 10), bordercolor="#343c35", lightcolor=PANEL, darkcolor=PANEL, troughcolor=BG)
        self.style.configure("TFrame", background=BG)
        self.style.configure("Panel.TFrame", background=PANEL)
        self.style.configure("TLabel", background=BG, foreground=TEXT)
        self.style.configure("Muted.TLabel", foreground=MUTED)
        self.style.configure("Title.TLabel", font=("Segoe UI", 25, "bold"))
        self.style.configure("TProgressbar", background=ACCENT, troughcolor=PANEL, bordercolor=PANEL)
        self.style.configure("TScrollbar", background="#3b463d", troughcolor=BG, arrowsize=11)
        self.style.configure("TPanedwindow", sashthickness=5)
        self.style.configure("TButton", background=PANEL, foreground=TEXT, padding=8, borderwidth=0)
        self.style.map("TButton", background=[("active", "#33362e")])
        self.style.configure("Accent.TButton", background=ACCENT, foreground=BG)
        self.style.map("Accent.TButton", background=[("active", "#e1eccb")])
        self.style.configure("TNotebook", background=BG, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=PANEL, foreground=TEXT, padding=(18,10))
        self.style.layout("Studio.TNotebook.Tab", [])
        self.style.configure("Nav.TButton", background=PANEL, foreground=TEXT, anchor="w", padding=(14,12), font=("Segoe UI",11))
        self.style.map("Nav.TButton", background=[("active","#353d32")])
        self.style.configure("NavActive.TButton", background=ACCENT, foreground=BG, anchor="w", padding=(14,12), font=("Segoe UI",11,"bold"))
        self.style.configure("TEntry", padding=7, insertcolor=TEXT)
        self.style.configure("Treeview.Heading", background="#343a35", foreground=TEXT, padding=8)
        self.style.configure("TCheckbutton", background=BG, foreground=TEXT)
        self.style.configure("TCombobox", padding=6)
        self.style.map("TCombobox", fieldbackground=[("readonly",PANEL)], foreground=[("readonly",TEXT)])
        self.style.map("TNotebook.Tab", background=[("selected", "#41473a")])
        self.style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=42, borderwidth=0, font=("Segoe UI",10))
        self.style.map("Treeview", background=[("selected", "#424a39")])
        self.style.configure("TCombobox", fieldbackground=PANEL, foreground=TEXT)
        self.shell = ttk.Frame(self)
        self.shell.pack(fill="both", expand=True, padx=16, pady=16)
        self.sidebar = ctk.CTkFrame(self.shell, width=204, corner_radius=16, fg_color="#202420", border_width=1, border_color="#313931")
        self.sidebar.pack(side="left", fill="y", padx=(0,14))
        self.sidebar.pack_propagate(False)
        self.workspace = ttk.Frame(self.shell)
        self.workspace.pack(side="left",fill="both",expand=True)
        top=ctk.CTkFrame(self.workspace,fg_color="transparent",height=42)
        top.pack(fill="x",padx=9,pady=(0,4))
        ctk.CTkLabel(top,text="FORMIA / WORKSPACE",font=("Segoe UI",11,"bold"),text_color=MUTED).pack(side="left")
        ctk.CTkLabel(top,text="●  LOCAL  •  V1.3",font=("Segoe UI",11,"bold"),text_color=ACCENT).pack(side="right")
        self.tabs = ttk.Notebook(self.workspace, style="Studio.TNotebook")
        self.tabs.pack(fill="both", expand=True)
        self.flows = ttk.Frame(self.tabs, padding=16)
        self.sales = ttk.Frame(self.tabs, padding=16)
        self.settings = ttk.Frame(self.tabs, padding=16)
        self.tabs.add(self.flows, text="Automações")
        self.tabs.add(self.sales, text="Central comercial")
        self.tabs.add(self.settings, text="Configurações")
        self.status = tk.StringVar(value="Pronto · dados armazenados neste computador")
        ttk.Label(self, textvariable=self.status, style="Muted.TLabel").pack(anchor="w", padx=24, pady=(0,12))
        self.build_flows()
        self.build_sales()
        self.build_settings()
        self.rebuild_nav()
        self.after(100, self.poll)
        self.protocol("WM_DELETE_WINDOW", self.close)

    def rebuild_nav(self):
        for w in self.sidebar.winfo_children():w.destroy()
        brand=ctk.CTkFrame(self.sidebar,fg_color="transparent")
        brand.pack(fill="x",padx=15,pady=(21,24))
        ctk.CTkLabel(brand,text="f.",fg_color=ACCENT,text_color="#172217",corner_radius=10,width=38,height=38,font=("Segoe UI",24,"bold")).pack(side="left")
        ctk.CTkLabel(brand,text="formia",text_color=TEXT,font=("Segoe UI",25,"bold")).pack(side="left",padx=10)
        ctk.CTkLabel(self.sidebar,text="WORKSPACE",font=("Segoe UI",10,"bold"),text_color=MUTED).pack(anchor="w",padx=16,pady=(0,10))
        self.nav_buttons={}
        symbols={"Início":"⌂","Primeiros passos":"◎","Editor visual":"◇","Automações":"▷","Central comercial":"▤","Configurações":"⚙","Discord oficial":"↗"}
        for tab in self.tabs.tabs():
            label=self.tabs.tab(tab,"text")
            b=ctk.CTkButton(self.sidebar,text=f"{symbols.get(label,'·')}   {label}",anchor="w",height=41,corner_radius=9,fg_color="transparent",hover_color="#353e35",text_color=MUTED,font=("Segoe UI",13),command=lambda t=tab:self.tabs.select(t))
            b.pack(fill="x",padx=10,pady=2);self.nav_buttons[tab]=b
        footer=ctk.CTkFrame(self.sidebar,fg_color="#293229",corner_radius=10)
        footer.pack(side="bottom",fill="x",padx=10,pady=12)
        ctk.CTkLabel(footer,text="●  Ambiente local",text_color=ACCENT,font=("Segoe UI",12,"bold")).pack(anchor="w",padx=11,pady=(9,0))
        ctk.CTkLabel(footer,text="Seus dados ficam aqui",text_color=MUTED,font=("Segoe UI",10)).pack(anchor="w",padx=11,pady=(0,9))
        def active(_=None):
            selected=self.tabs.select()
            for tab,b in self.nav_buttons.items():
                b.configure(fg_color="#394c36" if tab==selected else "transparent",text_color=ACCENT if tab==selected else MUTED)
        self.tabs.bind("<<NotebookTabChanged>>",active)
        active()

    def txt(self, parent, height=5):
        return tk.Text(parent, height=height, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                       relief="flat", wrap="word", padx=12, pady=10, font=("Segoe UI",10), highlightthickness=1, highlightbackground="#343c35", highlightcolor=ACCENT,
                       selectbackground="#515b43", undo=True)

    def put(self, widget, value):
        widget.delete("1.0", "end")
        widget.insert("1.0", value)

    def get(self, widget):
        return widget.get("1.0", "end-1c")

    def button(self, parent, text, command, accent=False):
        b = ttk.Button(parent, text=text, command=command, style="Accent.TButton" if accent else "TButton")
        b.pack(side="left", padx=(0,6))
        return b

    def build_flows(self):
        f = self.flows
        ttk.Label(f, text="Seus fluxos", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="Monte etapas, autorize domínios e execute no computador.", style="Muted.TLabel").pack(anchor="w", pady=(0,12))
        header = ttk.Frame(f)
        header.pack(fill="x")
        for title, attr, default, width in [("Nome", "flow_name", "", 25), ("Domínios autorizados (vírgulas)", "hosts", "", 50)]:
            col = ttk.Frame(header)
            col.pack(side="left", fill="x", expand=True, padx=(0,12))
            ttk.Label(col, text=title).pack(anchor="w")
            var = tk.StringVar(value=default)
            setattr(self, attr, var)
            ttk.Entry(col, textvariable=var, width=width).pack(fill="x", pady=(3,8))
        split = ttk.Panedwindow(f, orient="horizontal")
        split.pack(fill="both", expand=True)
        left = ttk.Frame(split, padding=(0,0,12,0))
        right = ttk.Frame(split)
        split.add(left, weight=3)
        split.add(right, weight=2)
        ttk.Label(left, text="Etapas · JSON editável").pack(anchor="w")
        self.steps = self.txt(left, 14)
        self.steps.pack(fill="both", expand=True, pady=(5,8))
        tools = ttk.Frame(left)
        tools.pack(fill="x")
        self.action = tk.StringVar(value="open")
        ttk.Combobox(tools, values=list(ACTIONS), textvariable=self.action, state="readonly", width=17).pack(side="left", padx=(0,8))
        self.button(tools, "+ Adicionar ação", self.add_action)
        self.button(tools, "Demo", lambda: self.set_flow(DEMO))
        controls = ttk.Frame(left)
        controls.pack(fill="x", pady=8)
        self.button(controls, "Abrir JSON", self.open_flow)
        self.button(controls, "Salvar JSON", self.save_flow)
        self.button(controls, "Validar", self.check_flow)
        ttk.Label(right, text="Execução e resultados").pack(anchor="w")
        self.logs = self.txt(right, 16)
        self.logs.pack(fill="both", expand=True, pady=(5,8))
        row = ttk.Frame(right)
        row.pack(fill="x")
        self.run_btn = self.button(row, "Executar", self.run_flow, True)
        self.stop_btn = self.button(row, "Parar", self.stop_run)
        self.stop_btn.state(["disabled"])
        self.set_flow(load_json(DATA / "last-flow.json", DEMO))

    def set_flow(self, flow):
        self.flow_name.set(flow.get("name",""))
        self.hosts.set(", ".join(flow.get("hosts",[])))
        self.put(self.steps, json.dumps(flow.get("steps",[]), ensure_ascii=False, indent=2))

    def get_flow(self):
        return {"name": self.flow_name.get().strip(),
                "hosts": [x.strip().lower() for x in self.hosts.get().split(",") if x.strip()],
                "steps": json.loads(self.get(self.steps))}

    def add_action(self):
        try:
            steps = json.loads(self.get(self.steps))
            if not isinstance(steps,list):
                raise ValueError("Etapas devem ser uma lista.")
            a = self.action.get()
            defaults = {"url":"https://example.com","selector":"h1","value":"","key":"Enter",
                        "seconds":1,"x":100,"y":100,"count":2,"steps":[{"action":"wait","seconds":1}]}
            steps.append({"action":a, **{k:defaults[k] for k in ACTIONS[a]}})
            self.put(self.steps, json.dumps(steps, ensure_ascii=False, indent=2))
        except Exception as e:
            messagebox.showerror("Etapas", str(e))

    def check_flow(self):
        try:
            n = validate(self.get_flow())
            self.status.set(f"Fluxo válido · {n} ações")
            messagebox.showinfo("Validado", f"{n} ações planejadas.")
        except Exception as e:
            messagebox.showerror("Fluxo inválido", str(e))

    def open_flow(self):
        path = filedialog.askopenfilename(filetypes=[("Fluxo JSON","*.json")])
        if path:
            try:
                flow = load_json(path,{})
                validate(flow)
                self.set_flow(flow)
            except Exception as e:
                messagebox.showerror("Importação", str(e))

    def save_flow(self):
        try:
            flow = self.get_flow()
            validate(flow)
            path = filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("Fluxo JSON","*.json")])
            if path:
                save_json(path,flow)
                save_json(DATA / "last-flow.json",flow)
                self.status.set("Fluxo salvo.")
        except Exception as e:
            messagebox.showerror("Salvar", str(e))

    def run_flow(self):
        if self.worker and self.worker.is_alive():
            return
        try:
            flow = self.get_flow()
            n = validate(flow)
            desktop = needs_desktop(flow["steps"])
            if not messagebox.askyesno("Autorizar execução", f"Executar {n} ações nos domínios:\n{', '.join(flow['hosts']) or '(nenhum)'}\n"
                + ("Inclui controle físico do mouse/teclado. Não use para mensagens automáticas em contas pessoais. Mova o mouse ao canto para abortar.\n" if desktop else "")
                + "Use apenas fluxos permitidos pelo site. Revise ações que alteram dados."):
                return
            save_json(DATA / "last-flow.json", flow)
            self.stop.clear()
            self.put(self.logs, "")
            self.run_btn.state(["disabled"])
            self.stop_btn.state(["!disabled"])
            self.status.set("Executando…")
            if desktop:
                self.iconify()
            def task():
                try:
                    if desktop and self.stop.wait(3):
                        raise Stopped("Execução interrompida.")
                    runner = Runner(flow, lambda s: self.events.put(("log",s)), self.stop, desktop)
                    runner.run()
                    self.events.put(("run_done", "Concluído · " + str(runner.out)))
                except Exception as e:
                    self.events.put(("run_done", str(e)))
            self.worker = threading.Thread(target=task, daemon=True)
            self.worker.start()
        except Exception as e:
            messagebox.showerror("Executar",str(e))

    def stop_run(self):
        self.stop.set()
        self.status.set("Solicitando parada…")

    def build_sales(self):
        f = self.sales
        ttk.Label(f, text="Central comercial", style="Title.TLabel").pack(anchor="w")
        ttk.Label(f, text="Anúncios autorizados · propostas para revisão humana · histórico local", style="Muted.TLabel").pack(anchor="w", pady=(0,10))
        top = ttk.Frame(f)
        top.pack(fill="x")
        self.contact = tk.StringVar()
        self.category = tk.StringVar(value="Scripting")
        self.currency = tk.StringVar(value="USD")
        self.budget = tk.StringVar(value="20")
        self.stage = tk.StringVar(value="Oportunidade")
        for label,var,values,width in [("Contato / projeto",self.contact,None,26),("Categoria",self.category,["Scripting","Programming","Building","Animation","Other"],15),("Moeda",self.currency,["USD","Robux","Voluntário"],10),("Orçamento",self.budget,None,10),("Etapa",self.stage,["Oportunidade","Aguardando","Negociação","Contratado","Contato futuro","Encerrado"],17)]:
            c=ttk.Frame(top)
            c.pack(side="left",fill="x",expand=True,padx=(0,8))
            ttk.Label(c,text=label).pack(anchor="w")
            w=ttk.Combobox(c,textvariable=var,values=values,state="readonly",width=width) if values else ttk.Entry(c,textvariable=var,width=width)
            w.pack(fill="x",pady=(3,8))
        split=ttk.Panedwindow(f,orient="horizontal")
        split.pack(fill="both",expand=True)
        left=ttk.Frame(split,padding=(0,0,10,0)); right=ttk.Frame(split)
        split.add(left,weight=1); split.add(right,weight=1)
        ttk.Label(left,text="Descrição do anúncio").pack(anchor="w")
        self.description=self.txt(left,6); self.description.pack(fill="both",expand=True,pady=(4,8))
        ttk.Label(left,text="Conversa recebida (cole manualmente)").pack(anchor="w")
        self.conversation=self.txt(left,5); self.conversation.pack(fill="both",expand=True,pady=(4,8))
        row=ttk.Frame(left);row.pack(fill="x")
        self.button(row,"Anexar imagem",self.attach_image)
        self.button(row,"Remover imagem",self.clear_image)
        self.img_label=tk.StringVar(value="Sem imagem")
        ttk.Label(left,textvariable=self.img_label,style="Muted.TLabel").pack(anchor="w")
        ttk.Label(right,text="Proposta editável · blocos separados").pack(anchor="w")
        self.output=self.txt(right,8); self.output.pack(fill="both",expand=True,pady=(4,8))
        ttk.Label(right,text="Tradução / observações").pack(anchor="w")
        self.translation=self.txt(right,5);self.translation.pack(fill="both",expand=True,pady=(4,8))
        row=ttk.Frame(right);row.pack(fill="x")
        self.generate_btn=self.button(row,"Gerar com IA local",lambda:self.generate(True),True)
        self.button(row,"Modelo básico",lambda:self.generate(False))
        self.button(row,"Copiar proposta",self.copy_draft)
        bottom=ttk.Frame(f);bottom.pack(fill="x",pady=(8,0))
        self.button(bottom,"Salvar contato",self.save_contact)
        self.button(bottom,"Histórico",self.history)
        self.button(bottom,"Limpar",self.clear_sales)

    def attach_image(self):
        p=filedialog.askopenfilename(filetypes=[("Imagens","*.png *.jpg *.jpeg *.webp")])
        if p:
            self.image_path=p
            self.img_label.set(Path(p).name)
    def clear_image(self):
        self.image_path=""
        self.img_label.set("Sem imagem")

    def generate(self,use_ai):
        if self.drafting:
            return
        if not self.save_settings(quiet=True):return
        profile=dict(self.profile)
        desc=self.get(self.description)
        conv=self.get(self.conversation)
        if not desc.strip():
            messagebox.showwarning("Descrição","Cole o anúncio.")
            return
        if not eligible(self.currency.get(),self.budget.get(),profile):
            if not messagebox.askyesno("Abaixo do filtro","O orçamento está abaixo do mínimo ou não é remunerado. Gerar mesmo assim?"):
                return
        if profile["mode"]=="Prospecção":
            conv=""
        if not use_ai:
            self.show_draft(template(profile,desc,conv))
            return
        self.drafting=True
        self.generate_btn.state(["disabled"])
        self.status.set("Gerando localmente…")
        image=self.image_path
        def task():
            try:
                self.events.put(("draft_done",draft(profile,desc,conv,image or None)))
            except Exception as e:
                self.events.put(("draft_error",str(e)))
        threading.Thread(target=task,daemon=True).start()

    def show_draft(self,data):
        self.last_draft=data
        self.put(self.output,"\n\n".join(data["messages"]))
        self.put(self.translation,"\n\n".join(data["pt"])+"\n\n"+data["note"])
        self.status.set("Rascunho pronto · revise os fatos e envie manualmente.")

    def copy_draft(self):
        value=self.get(self.output).strip()
        if not value:
            return
        self.clipboard_clear()
        self.clipboard_append(value)
        self.status.set("Rascunho copiado · envio manual.")

    def save_contact(self):
        name=self.contact.get().strip()
        if not name:
            messagebox.showwarning("Contato","Informe o nome do contato ou projeto.")
            return
        obj={"name":name,"category":self.category.get(),"currency":self.currency.get(),
             "budget":self.budget.get(),"stage":self.stage.get(),"description":self.get(self.description),
             "conversation":self.get(self.conversation),"draft":self.get(self.output),
             "translation":self.get(self.translation),"updated":datetime.now().isoformat(timespec="minutes")}
        self.contacts=[c for c in self.contacts if c["name"].casefold()!=name.casefold()]+[obj]
        save_json(DATA/"contacts.json",self.contacts)
        self.status.set("Contato salvo localmente.")

    def clear_sales(self):
        self.contact.set("")
        self.stage.set("Oportunidade")
        for w in (self.description,self.conversation,self.output,self.translation):self.put(w,"")
        self.clear_image()

    def history(self):
        win=tk.Toplevel(self);win.title("Contatos · Formia");win.geometry("780x440");win.configure(bg=BG)
        tree=ttk.Treeview(win,columns=("name","budget","stage","updated"),show="headings")
        for key,label in [("name","Contato"),("budget","Orçamento"),("stage","Etapa"),("updated","Atualizado")]:
            tree.heading(key,text=label);tree.column(key,width=175)
        for i,c in enumerate(self.contacts):
            tree.insert("", "end",iid=str(i),values=(c["name"],c["budget"]+" "+c["currency"],c["stage"],c["updated"]))
        tree.pack(fill="both",expand=True,padx=12,pady=12)
        def selected():
            s=tree.selection()
            return self.contacts[int(s[0])] if s else None
        def restore():
            c=selected()
            if not c:return
            self.contact.set(c["name"]);self.category.set(c["category"]);self.currency.set(c["currency"])
            self.budget.set(c["budget"]);self.stage.set(c["stage"])
            for w,k in [(self.description,"description"),(self.conversation,"conversation"),(self.output,"draft"),(self.translation,"translation")]:
                self.put(w,c.get(k,""))
            self.clear_image();win.destroy()
        def delete():
            c=selected()
            if c and messagebox.askyesno("Remover","Excluir este contato local?",parent=win):
                self.contacts.remove(c);save_json(DATA/"contacts.json",self.contacts);win.destroy()
        row=ttk.Frame(win,padding=12);row.pack(fill="x")
        self.button(row,"Abrir contato",restore,True);self.button(row,"Excluir",delete)
        tree.bind("<Double-1>",lambda e:restore())

    def build_settings(self):
        f=self.settings
        ttk.Label(f,text="Seu perfil",style="Title.TLabel").pack(anchor="w")
        ttk.Label(f,text="Use apenas experiências reais. As informações não são enviadas a APIs externas.",style="Muted.TLabel").pack(anchor="w",pady=(0,12))
        cols=ttk.Frame(f);cols.pack(fill="both",expand=True)
        left=ttk.Frame(cols);left.pack(side="left",fill="both",expand=True,padx=(0,20))
        right=ttk.Frame(cols);right.pack(side="left",fill="both",expand=True)
        self.pvars={}
        self.ptexts={}
        for key,label,h in [("skills","Habilidades e experiência",5),("portfolio","Portfólio e links",4),("limits","Limites de negociação e prazos",4)]:
            ttk.Label(left,text=label).pack(anchor="w")
            w=self.txt(left,h);w.pack(fill="both",expand=True,pady=(4,10));self.put(w,self.profile[key]);self.ptexts[key]=w
        fields=[("name","Nome profissional",None),("availability","Disponibilidade",["Disponível","Limitado","Lotado","Ausente"]),("mode","Modo",["Prospecção","Assistente comercial"]),("tone","Tom",["Natural e profissional","Casual","Formal"]),("language","Idioma",["Inglês americano","Inglês britânico","Português brasileiro","Automático"]),("length","Comprimento",["Curtas","Médias","Longas"]),("min_usd","Mínimo USD",None),("min_robux","Mínimo Robux",None),("model","Modelo Ollama de texto",None),("vision_model","Modelo de visão",None)]
        for key,label,values in fields:
            row=ttk.Frame(right);row.pack(fill="x",pady=3)
            ttk.Label(row,text=label,width=23).pack(side="left")
            var=tk.StringVar(value=str(self.profile[key]));self.pvars[key]=var
            w=ttk.Combobox(row,values=values,state="readonly",textvariable=var) if values else ttk.Entry(row,textvariable=var)
            w.pack(side="left",fill="x",expand=True)
        for key,label in [("split","Dividir em blocos curtos"),("emoji","Permitir emojis")]:
            v=tk.BooleanVar(value=self.profile[key]);self.pvars[key]=v
            ttk.Checkbutton(right,text=label,variable=v).pack(anchor="w",pady=3)
        row=ttk.Frame(f);row.pack(fill="x",pady=8)
        self.button(row,"Salvar preferências",self.save_settings,True)
        ttk.Label(row,text=str(DATA),style="Muted.TLabel").pack(side="left",padx=8)

    def save_settings(self,quiet=False):
        try:
            p={**self.profile,**{k:v.get() for k,v in self.pvars.items()},**{k:self.get(w) for k,w in self.ptexts.items()}}
            for k in ("min_usd","min_robux"):
                p[k]=float(p[k])
                if not 0<=p[k]<=1e9:raise ValueError("Orçamento mínimo inválido.")
            save_json(DATA/"profile.json",p);self.profile=p
            if not quiet:self.status.set("Preferências salvas.")
            return True
        except Exception as e:
            messagebox.showerror("Configurações",str(e))
            return False

    def poll(self):
        try:
            while True:
                kind,data=self.events.get_nowait()
                if kind=="log":
                    self.logs.insert("end",data+"\n");self.logs.see("end")
                elif kind=="run_done":
                    self.logs.insert("end",data+"\n");self.logs.see("end")
                    self.status.set(data);self.run_btn.state(["!disabled"]);self.stop_btn.state(["disabled"]);self.deiconify()
                elif kind=="draft_done":
                    self.drafting=False;self.generate_btn.state(["!disabled"]);self.show_draft(data)
                elif kind=="draft_error":
                    self.drafting=False;self.generate_btn.state(["!disabled"]);self.status.set("IA local indisponível.")
                    messagebox.showerror("IA local",data+"\n\nConfira Ollama/modelos ou use Modelo básico.")
        except queue.Empty:
            pass
        self.after(100,self.poll)

    def close(self):
        if self.worker and self.worker.is_alive():
            self.stop_run()
            self.after(300,self.close)
            return
        self.destroy()

if __name__=="__main__":
    App().mainloop()
