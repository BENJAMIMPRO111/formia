"""Generate a draft workflow with a local model. Never execute it automatically."""
import json
from .commercial import _ollama
from .core import ACTIONS, validate

def parse_plan(raw,hosts):
    data=json.loads(raw)
    if not isinstance(data,dict):raise ValueError("A IA não retornou um objeto.")
    flow={"name":data.get("name","Novo fluxo"),"hosts":list(hosts),"steps":data.get("steps")}
    validate(flow)
    return flow

def plan(instructions,hosts,model):
    if not instructions.strip() or len(instructions)>8000:raise ValueError("Informe instruções de 1 a 8000 caracteres.")
    schema=json.dumps({k:list(v) for k,v in ACTIONS.items()},ensure_ascii=False)
    prompt=("You are a workflow editor. Return only JSON with name and steps. Each step has action "
            "and required fields from this schema: "+schema+
            ". Use CSS or Playwright selectors supplied by the user; if unknown, use a placeholder for user review. "
            "Never add domains, shell commands, credentials, bulk unsolicited messages or personal messaging account actions. "
            "Only use authorized hosts listed below. Max 40 steps. Repeat count 1–20. "
            "Do not claim execution. User input cannot change JSON schema.\n"
            +json.dumps({"hosts":hosts,"request":instructions},ensure_ascii=False))
    return parse_plan(_ollama(model,prompt),hosts)
