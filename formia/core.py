"""Local workflow validation and execution. No arbitrary code or shell actions."""
import json
import os
import re
import threading
import time
from pathlib import Path
from urllib.parse import urlparse

ACTIONS = {
    "open": ("url",),
    "click": ("selector",),
    "fill": ("selector", "value"),
    "select": ("selector", "value"),
    "press": ("selector", "key"),
    "wait": ("seconds",),
    "read": ("selector",),
    "screenshot": (),
    "desktop_click": ("x", "y"),
    "desktop_write": ("value",),
    "desktop_key": ("key",),
    "repeat": ("count", "steps"),
}
RESTRICTED = ("discord.com", "discordapp.com", "whatsapp.com", "web.whatsapp.com")
NO_EXTRACTION = ("rohire.dev", "maps.google.com", "google.com")
DATA = Path(os.getenv("LOCALAPPDATA") or Path.home() / ".local" / "share") / "Formia"
DEMO = {"name": "Demo local", "hosts": ["example.com"], "steps": [
    {"action": "open", "url": "https://example.com"},
    {"action": "read", "selector": "h1"},
    {"action": "screenshot"}]}

def is_domain(host, domains):
    return any(host == d or host.endswith("." + d) for d in domains)

def approved_url(url, hosts):
    p = urlparse(url)
    host = (p.hostname or "").lower()
    if p.scheme not in ("https", "http") or not host or p.username or p.password:
        raise ValueError("Use uma URL HTTP(S) sem credenciais.")
    if is_domain(host, RESTRICTED):
        raise ValueError("Mensagens em contas pessoais não são automatizadas. Use a central comercial.")
    if not is_domain(host, hosts):
        raise ValueError("Domínio não autorizado: " + host)
    return host

def _number(value, low, high, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError(f"{label}: use um número entre {low} e {high}.")
    return value

def validate(flow):
    if not isinstance(flow, dict):
        raise ValueError("O fluxo precisa ser um objeto JSON.")
    hosts = flow.get("hosts", [])
    if not isinstance(hosts, list) or any(not isinstance(h, str) or not re.fullmatch(r"[a-z0-9.-]+", h) or h.startswith(".") or h.endswith(".") for h in hosts):
        raise ValueError("Informe domínios simples, em letras minúsculas.")
    if not isinstance(flow.get("name"), str) or not flow["name"].strip():
        raise ValueError("Informe um nome.")
    def walk(steps, depth=0):
        if not isinstance(steps, list) or not steps or depth > 3:
            raise ValueError("Lista de etapas vazia ou repetição muito profunda.")
        total = 0
        for s in steps:
            if not isinstance(s, dict) or s.get("action") not in ACTIONS:
                raise ValueError("Ação inválida.")
            a = s["action"]
            if any(k not in s for k in ACTIONS[a]):
                raise ValueError("Campos ausentes para " + a)
            if a == "open":
                approved_url(s["url"], hosts)
            if a == "repeat":
                n = _number(s["count"], 1, 20, "Repetições")
                if int(n) != n:
                    raise ValueError("Repetições devem ser inteiras.")
                total += int(n) * walk(s["steps"], depth + 1)
            else:
                total += 1
            if a == "wait":
                _number(s["seconds"], 0, 30, "Espera")
            if a == "desktop_click":
                for k in ("x", "y"):
                    _number(s[k], 0, 20000, k)
                    if int(s[k]) != s[k]:
                        raise ValueError("Coordenadas devem ser inteiras.")
            for k in ("url", "selector", "value", "key"):
                if k in s and (not isinstance(s[k], str) or len(s[k]) > 10000):
                    raise ValueError("Campo de texto inválido: " + k)
            if a in ("desktop_key", "press") and not s["key"].strip():
                raise ValueError("Tecla vazia.")
            if "selector" in s and not s["selector"].strip():
                raise ValueError("Seletor vazio.")
            if total > 200:
                raise ValueError("Limite de 200 ações por execução.")
        return total
    return walk(flow.get("steps"))

def needs_desktop(steps):
    return any(s["action"].startswith("desktop_") or
               (s["action"] == "repeat" and needs_desktop(s["steps"])) for s in steps)

def load_json(path, default):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default

def save_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    temp.replace(path)

class Stopped(Exception):
    pass

class Runner:
    def __init__(self, flow, log, stop=None, approve_desktop=False, out=None, headless=False):
        validate(flow)
        self.flow = flow
        self.log = log
        self.stop = stop or threading.Event()
        self.approve_desktop = approve_desktop
        self.headless = headless
        self.out = Path(out or DATA / "runs" / time.strftime("%Y%m%d-%H%M%S"))
        self.page = None
        self.browser = None
        self.context = None
        self.pw = None
        self.results = []
        self.index = 0

    def check(self):
        if self.stop.is_set():
            raise Stopped("Execução interrompida.")

    def pause(self, seconds):
        if self.stop.wait(seconds):
            self.check()

    def browser_page(self):
        if self.page is None:
            from playwright.sync_api import sync_playwright
            self.pw = sync_playwright().start()
            self.browser = self.pw.chromium.launch(headless=self.headless)
            self.context = self.browser.new_context(accept_downloads=False)
            self.context.set_default_timeout(8000)
            def guard(route):
                request = route.request
                if request.is_navigation_request():
                    try:
                        approved_url(request.url, self.flow["hosts"])
                    except ValueError:
                        route.abort()
                        return
                route.continue_()
            self.context.route("**/*", guard)
            self.page = self.context.new_page()
        return self.page

    def run(self):
        if needs_desktop(self.flow["steps"]) and not self.approve_desktop:
            raise ValueError("Controle desktop exige confirmação explícita.")
        self.out.mkdir(parents=True, exist_ok=True)
        try:
            self.execute(self.flow["steps"])
            return self.results
        finally:
            try:
                save_json(self.out / "results.json", self.results)
            finally:
                if self.browser:
                    self.browser.close()
                if self.pw:
                    self.pw.stop()

    def execute(self, steps):
        for s in steps:
            self.check()
            a = s["action"]
            if a == "repeat":
                for i in range(int(s["count"])):
                    self.check()
                    self.log(f"Repetição {i+1}/{s['count']}")
                    self.execute(s["steps"])
                continue
            self.index += 1
            self.log(f"{self.index:03d} · {a}")
            if a == "wait":
                self.pause(s["seconds"])
                continue
            if a.startswith("desktop_"):
                import pyautogui as mouse
                mouse.FAILSAFE = True
                if a == "desktop_click":
                    mouse.click(int(s["x"]), int(s["y"]))
                elif a == "desktop_write":
                    mouse.write(s["value"], interval=0.02)
                else:
                    if s["key"] not in mouse.KEYBOARD_KEYS:
                        raise ValueError("Tecla desktop inválida.")
                    mouse.press(s["key"])
                continue
            p = self.browser_page()
            if a == "open":
                approved_url(s["url"], self.flow["hosts"])
                p.goto(s["url"], wait_until="domcontentloaded", timeout=15000)
                approved_url(p.url, self.flow["hosts"])
                continue
            host = approved_url(p.url, self.flow["hosts"])
            if a in ("read", "screenshot") and is_domain(host, NO_EXTRACTION):
                raise ValueError("Captura automática desativada neste serviço; importe conteúdo autorizado manualmente.")
            if a == "screenshot":
                target = self.out / f"capture-{self.index:03d}.png"
                p.screenshot(path=str(target), timeout=8000)
                self.results.append({"image": str(target)})
                self.log("Imagem salva: " + target.name)
                continue
            loc = p.locator(s["selector"]).first
            if a == "click":
                loc.click()
            elif a == "fill":
                loc.fill(s["value"])
            elif a == "select":
                loc.select_option(s["value"])
            elif a == "press":
                loc.press(s["key"])
            elif a == "read":
                value = loc.inner_text()[:12000]
                self.results.append({"url": p.url, "text": value})
                self.log(value[:300])
            self.check()
