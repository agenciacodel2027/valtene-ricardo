"""Robô do Instagram. A marca está em marca.json. Só biblioteca padrão.
Publica só o que está APROVADO na agenda.json e já chegou na hora. Escreve só em resultados.json.
Na dúvida (rede caiu no meio), marca "conferir" e nunca repete sozinho."""
import json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BR = timezone(timedelta(hours=-3))
GRAPH = "https://graph.facebook.com/v23.0"
MARCA = json.loads((AQUI / "marca.json").read_text(encoding="utf-8"))
SITE, ARROBA = MARCA["site"] + "midia/", MARCA["arroba"]
ATRASO = timedelta(hours=20)
PAUSA = 5


class Duvida(Exception):
    pass


def ler(n, padrao):
    p = AQUI / n
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else padrao


def quando(p):
    return datetime.strptime(p["quando"], "%Y-%m-%dT%H:%M").replace(tzinfo=BR)


def problemas(p):
    e = []
    if p.get("formato") not in ("foto", "carrossel", "reel", "story"):
        e.append("Formato desconhecido.")
    m = p.get("midias") or []
    if not m or any(not re.fullmatch(r"[A-Za-z0-9._-]+\.(jpg|mp4)", x) for x in m):
        e.append("A arte precisa ser .jpg ou .mp4, com nome sem espaço.")
    if p.get("formato") == "carrossel" and not 2 <= len(m) <= 10:
        e.append("Carrossel precisa de 2 a 10 imagens.")
    if p.get("formato") in ("foto", "reel", "story") and len(m) > 1:
        e.append("Este formato leva uma arte só.")
    if p.get("formato") == "reel" and m and not m[0].endswith(".mp4"):
        e.append("Reel precisa de vídeo.")
    if p.get("formato") in ("foto", "carrossel") and any(x.endswith(".mp4") for x in m):
        e.append("Foto e carrossel levam só imagem.")
    t = p.get("texto", "")
    if len(t) > 2200:
        e.append("Legenda passou de 2.200 letras.")
    if ARROBA != "repetemusicoficial" and p.get("formato") != "story" and "@repetemusicoficial" not in t:
        e.append("Falta o @repetemusicoficial na legenda.")
    for f in re.findall(r"\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}", t):
        if re.sub(r"\D", "", f) != "34920043717":
            e.append("Telefone diferente do WhatsApp de shows.")
    try:
        quando(p)
    except (KeyError, ValueError):
        e.append("Data ou hora inválida.")
    return e


def chamar(metodo, url, dados, publicar=False):
    corpo = urllib.parse.urlencode(dados)
    if metodo == "GET":
        url, corpo = url + "?" + corpo, None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=corpo and corpo.encode(), method=metodo), timeout=90) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            x = json.loads(e.read().decode()).get("error", {})
        except ValueError:
            x = {}
        t = x.get("error_user_msg") or x.get("message") or "erro %s" % e.code
        raise (Duvida if publicar and e.code >= 500 else RuntimeError)(t)
    except (OSError, ValueError):
        raise (Duvida if publicar else RuntimeError)("a rede não respondeu")


class Insta:
    def __init__(self, token):
        contas = chamar("GET", GRAPH + "/me/accounts", {"fields": "access_token,instagram_business_account{id,username}", "access_token": token}).get("data") or []
        for c in contas:
            ig = c.get("instagram_business_account") or {}
            if ig.get("username", "").lower() == ARROBA:
                self.id, self.token = ig["id"], c["access_token"]
                return
        raise RuntimeError("Esta chave não abre o @%s. Nada foi publicado." % ARROBA)

    def post(self, c, publicar=False, **k):
        return chamar("POST", GRAPH + "/" + c, {**k, "access_token": self.token}, publicar)

    def esperar(self, cid):
        for _ in range(60):
            s = chamar("GET", GRAPH + "/" + cid, {"fields": "status_code,status", "access_token": self.token})
            if s.get("status_code") == "FINISHED":
                return
            if s.get("status_code") in ("ERROR", "EXPIRED"):
                raise RuntimeError("O Instagram não aceitou o arquivo: " + str(s.get("status", "")))
            time.sleep(PAUSA)
        raise RuntimeError("O Instagram demorou para preparar o arquivo.")

    def publicar(self, p):
        u = [SITE + x for x in p["midias"]]
        m, txt, video = self.id + "/media", p.get("texto", ""), u[0].endswith(".mp4")
        if p["formato"] == "story":
            c = self.post(m, media_type="STORIES", **{"video_url" if video else "image_url": u[0]})
        elif p["formato"] == "reel":
            c = self.post(m, media_type="REELS", video_url=u[0], caption=txt, share_to_feed="true", **({"cover_url": SITE + p["capa"]} if p.get("capa") else {}))
        elif p["formato"] == "foto":
            c = self.post(m, image_url=u[0], caption=txt)
        else:
            f = [self.post(m, image_url=x, is_carousel_item="true")["id"] for x in u]
            for x in f:
                self.esperar(x)
            c = self.post(m, media_type="CAROUSEL", children=",".join(f), caption=txt)
        self.esperar(c["id"])
        i = self.post(self.id + "/media_publish", True, creation_id=c["id"])["id"]
        try:
            return chamar("GET", GRAPH + "/" + i, {"fields": "permalink", "access_token": self.token}).get("permalink", "")
        except RuntimeError:
            return ""


def gravar(res, recado):
    (AQUI / "resultados.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if os.environ.get("SEM_GIT"):
        return
    g = lambda *a: subprocess.run(["git", "-C", str(AQUI), "-c", "user.name=Robô do Instagram", "-c", "user.email=robo@users.noreply.github.com", *a], capture_output=True, text=True)
    g("add", "resultados.json")
    if g("diff", "--cached", "--quiet").returncode == 0:
        return
    g("commit", "-q", "-m", recado)
    for _ in range(4):
        if g("push", "-q", "origin", "HEAD:main").returncode == 0:
            return
        g("pull", "-q", "--rebase", "origin", "main")
    raise SystemExit("Não consegui gravar no GitHub. Parei para não publicar repetido.")


def fila(agenda, res, agora):
    """Separa o que publica agora e o que passou da hora."""
    vai, tarde = [], []
    for p in sorted(agenda, key=lambda x: x.get("quando", "")):
        if p.get("estado") != "aprovado" or p["id"] in res or problemas(p) or quando(p) > agora:
            continue
        (tarde if agora - quando(p) > ATRASO else vai).append(p)
    return vai, tarde


def ronda(insta=None, agora=None):
    agora = agora or datetime.now(BR)
    agenda, res = ler("agenda.json", []), ler("resultados.json", {})
    for v in res.values():
        if v["estado"] == "publicando":
            v.update(estado="conferir", recado="O robô parou no meio. Veja no Instagram se saiu.")
    vai, tarde = fila(agenda, res, agora)
    for p in tarde:
        res[p["id"]] = {"estado": "perdeu a hora", "em": agora.isoformat(timespec="minutes"), "recado": "Marque outra data no painel."}
    gravar(res, "Conferência da agenda")
    if not vai:
        return print("Nada para publicar agora.")
    if not insta:
        if not os.environ.get("META_TOKEN"):
            return print("Tem post na hora, mas o Instagram ainda não foi ligado (falta a chave META_TOKEN).")
        insta = Insta(os.environ["META_TOKEN"])
    ruim = 0
    for p in vai:
        r = res[p["id"]] = {"estado": "publicando", "em": agora.isoformat(timespec="minutes")}
        gravar(res, "Publicando " + p["id"])
        try:
            r.update(estado="publicado", link=insta.publicar(p))
        except Duvida as e:
            r.update(estado="conferir", recado="Pode ter saído ou não: %s. Veja no Instagram." % e)
        except (RuntimeError, KeyError) as e:
            r.update(estado="erro", recado=str(e))
        ruim += r["estado"] != "publicado"
        gravar(res, "%s: %s" % (p["id"], r["estado"]))
        print(p["id"], r["estado"])
    if ruim:
        sys.exit(1)


if __name__ == "__main__":
    ronda()
