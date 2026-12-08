"""Official Discord bot API. Only individual, user-confirmed guild-channel messages."""
import json
import re
from urllib.request import Request,urlopen
from urllib.error import HTTPError
API="https://discord.com/api/v10"

def channel_id(value):
    if not isinstance(value,str) or not re.fullmatch(r"\d{17,20}",value):
        raise ValueError("Informe um ID de canal Discord válido.")
    return value

class DiscordBot:
    def __init__(self,token,channel):
        self.token=token.strip()
        if not self.token or "\n" in self.token or "\r" in self.token or self.token.startswith("Bot "):
            raise ValueError("Informe somente o token de um bot, nunca de conta pessoal.")
        self.channel=channel_id(channel.strip())
    def _request(self,path,payload=None):
        req=Request(API+path,data=None if payload is None else json.dumps(payload).encode("utf-8"),
                    headers={"Authorization":"Bot "+self.token,"Content-Type":"application/json",
                             "User-Agent":"Formia (https://github.com/BENJAMIMPRO111/formia, 1.1)"})
        try:
            with urlopen(req,timeout=12) as response:return json.loads(response.read().decode("utf-8"))
        except HTTPError as e:
            raise ValueError(f"Discord HTTP {e.code}: verifique permissões, token ou limite de requisições.") from None
    def verify(self):
        me=self._request("/users/@me")
        if not me.get("bot"):raise ValueError("A credencial deve pertencer a um bot.")
        ch=self._request("/channels/"+self.channel)
        if not ch.get("guild_id") or ch.get("type") not in (0,5,10,11,12):
            raise ValueError("Use um canal de texto de servidor autorizado. DMs não são aceitas.")
        return ch
    def messages(self,limit=50):
        self.verify()
        if not isinstance(limit,int) or not 1<=limit<=50:raise ValueError("Limite inválido.")
        rows=self._request("/channels/"+self.channel+"/messages?limit="+str(limit))
        return [{"id":str(m["id"]),"author":str(m.get("author",{}).get("username","Participante")),"bot":bool(m.get("author",{}).get("bot")),"content":str(m.get("content",""))[:2000],"timestamp":str(m.get("timestamp",""))} for m in reversed(rows) if m.get("content")]
    def recent(self):
        self.verify()
        rows=self._request("/channels/"+self.channel+"/messages?limit=10")
        return "\n".join(str(m.get("author",{}).get("username","Participante"))+": "+str(m.get("content",""))[:1000]
                         for m in reversed(rows) if m.get("content"))
    def send(self,message):
        if not isinstance(message,str) or not 1<=len(message.strip())<=2000:
            raise ValueError("Envie uma mensagem de 1 a 2000 caracteres.")
        self.verify()
        return self._request("/channels/"+self.channel+"/messages",
                             {"content":message.strip(),"allowed_mentions":{"parse":[]}})["id"]
