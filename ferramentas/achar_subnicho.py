#!/usr/bin/env python3
"""Acha subnichos com canais NOVOS, pequenos e cheios de outliers (sem API key).
Uso: python3 achar_subnicho.py saida.json buscas.txt
 1) cada linha de buscas.txt = "grupo | busca". Busca no YouTube: este mes, ordenado por views.
 2) canal com algum video >= MIN_VIEWS: abre /videos (inscritos + ate 80 videos longos).
 3) canal com < MAX_INSC inscritos: abre /about (data de criacao).
Retomavel: tudo vai sendo salvo no json. Para se o YouTube bloquear."""
import json, sys, time, subprocess, statistics, urllib.parse, urllib.request, re

MIN_VIEWS, MAX_INSC = 20000, 150000
FILTRO = "CAMSAggE"  # este mes + ordenar por views

def ytdlp(args):
    r = subprocess.run(["yt-dlp", "--extractor-args", "youtube:lang=en", *args], capture_output=True, text=True, timeout=180)
    if "HTTP Error 429" in r.stderr or "not a bot" in r.stderr:
        print("YouTube bloqueou. Parando (dados salvos).", flush=True); sys.exit(2)
    return r.stdout

def sobre(cid):
    """Pagina /about: data de criacao, inscritos, total de videos e views, pais."""
    req = urllib.request.Request(f"https://www.youtube.com/channel/{cid}/about", headers={"Accept-Language": "en-US", "User-Agent": "Mozilla/5.0"})
    try: html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
    except Exception: return {}
    def num(t):
        if not t: return None
        t = t.replace(",", ""); m = {"K": 1e3, "M": 1e6, "B": 1e9}
        return int(float(t[:-1]) * m[t[-1]]) if t[-1] in m else int(float(t))
    def g(rx):
        r = re.search(rx, html); return r.group(1) if r else None
    return {"criado": g(r'Joined ([A-Za-z]+ \d+, \d{4})'),
            "insc_about": num(g(r'"subscriberCountText":"([\d.,]+[KMB]?) subscribers?"')),
            "n_videos_total": num(g(r'"videoCountText":"([\d.,]+[KMB]?) videos?"')),
            "views_canal": num(g(r'"viewCountText":"([\d,]+) views?"')),
            "pais": g(r'"country":"([^"]+)"')}

def salvar(db, out): json.dump(db, open(out, "w"), ensure_ascii=False, indent=1)

def main():
    out, arq = sys.argv[1], sys.argv[2]
    try: db = json.load(open(out))
    except Exception: db = {"buscas": {}, "canais": {}}
    for linha in open(arq):
        if "|" not in linha: continue
        g, b = [x.strip() for x in linha.split("|", 1)]
        if b in db["buscas"]: continue
        url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(b) + "&sp=" + FILTRO
        n = 0
        for l in ytdlp(["--flat-playlist", "--playlist-items", "1:50", "-j", url]).splitlines():
            try: v = json.loads(l)
            except Exception: continue
            cid = v.get("channel_id")
            if not cid or v.get("ie_key") not in (None, "Youtube"): continue
            c = db["canais"].setdefault(cid, {"nome": v.get("channel"), "grupos": [], "buscas": [], "achados": {}})
            if g not in c["grupos"]: c["grupos"].append(g)
            if b not in c["buscas"]: c["buscas"].append(b)
            c["achados"][v["id"]] = {"titulo": v.get("title"), "views": v.get("view_count") or 0, "dur": v.get("duration")}
            n += 1
        db["buscas"][b] = {"grupo": g, "n": n}
        salvar(db, out); print("busca:", g, "|", b, "->", n, "| canais:", len(db["canais"]), flush=True)
        time.sleep(1.5)
    pend = [cid for cid, c in db["canais"].items() if "inscritos" not in c
            and max(a["views"] for a in c["achados"].values()) >= MIN_VIEWS]
    print("canais para abrir:", len(pend), flush=True)
    for i, cid in enumerate(pend):
        c = db["canais"][cid]
        try: d = json.loads(ytdlp(["-J", "--flat-playlist", "--playlist-items", "1:80", f"https://www.youtube.com/channel/{cid}/videos"]))
        except Exception: d = None
        if not isinstance(d, dict): c["inscritos"] = None; c["erro"] = 1; continue
        c["inscritos"] = d.get("channel_follower_count")
        c["videos"] = [{"id": e.get("id"), "titulo": e.get("title"), "views": e.get("view_count") or 0, "dur": e.get("duration")}
                       for e in d.get("entries") or [] if e]
        if c["inscritos"] is None or c["inscritos"] < MAX_INSC:
            c.update(sobre(cid))
            if c["inscritos"] is None: c["inscritos"] = c.get("insc_about")
        salvar(db, out)
        if i % 20 == 0: print(f"canal {i}/{len(pend)}: {c['nome']} {c['inscritos']} {c.get('criado')}", flush=True)
        time.sleep(1.2)
    for cid, c in db["canais"].items():  # completa canais abertos antes sem /about
        if "inscritos" in c and "criado" not in c and "erro" not in c and (c["inscritos"] is None or c["inscritos"] < MAX_INSC) and c.get("criado") is None and "insc_about" not in c:
            c.update(sobre(cid))
            if c["inscritos"] is None: c["inscritos"] = c.get("insc_about")
            salvar(db, out); time.sleep(1)
    print("fim. canais:", len(db["canais"]), flush=True)

main()
