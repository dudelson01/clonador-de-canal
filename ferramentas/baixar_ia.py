"""Baixa filmes do Internet Archive direto do servidor do item (d1/d2), sem o redirecionamento
do archive.org/download (que cai em servidores que a rede da nuvem pode bloquear).

Uso: python ferramentas/baixar_ia.py <pasta_midia> <id> [<id> ...] [--formato mp4|mov]
Grava <pasta_midia>/<id>.<ext> e acrescenta a origem em <pasta_midia>/fontes.json
(título, data, cor, som, descrição do Arquivo Nacional, URL), para contestar reivindicação de direitos.
"""
import argparse, json, pathlib, re, time, urllib.request

p = argparse.ArgumentParser()
p.add_argument("pasta"); p.add_argument("ids", nargs="+"); p.add_argument("--formato", default="mp4")
a = p.parse_args()
pasta = pathlib.Path(a.pasta); pasta.mkdir(parents=True, exist_ok=True)
fontes_f = pasta / "fontes.json"
fontes = json.loads(fontes_f.read_text(encoding="utf-8")) if fontes_f.exists() else {}

for ident in a.ids:
    m = json.load(urllib.request.urlopen(f"https://archive.org/metadata/{ident}", timeout=60))
    md = m.get("metadata", {})
    arqs = [f for f in m.get("files", []) if f["name"].lower().endswith("." + a.formato) and "/" not in f["name"]]
    if not arqs:
        print(ident, "sem arquivo", a.formato); continue
    f = max(arqs, key=lambda x: int(x.get("size", 0)))
    destino = pasta / f"{ident}.{a.formato}"
    if not (destino.exists() and destino.stat().st_size == int(f.get("size", -1))):
        ok = False
        for host in [m.get("d1"), m.get("d2"), m.get("server")]:
            if not host:
                continue
            url = f"https://{host}{m['dir']}/{urllib.request.quote(f['name'])}"
            try:
                with urllib.request.urlopen(url, timeout=300) as r, open(destino, "wb") as out:
                    while True:
                        b = r.read(1 << 20)
                        if not b:
                            break
                        out.write(b)
                ok = True; break
            except Exception as e:
                print(ident, "falhou em", host, e); time.sleep(2)
        if not ok:
            continue
    desc = md.get("description", ""); desc = desc if isinstance(desc, str) else " ".join(desc)
    fontes[ident] = {"titulo": md.get("title"), "data": md.get("date"), "cor": md.get("color"), "som": md.get("sound"),
                     "arquivo": destino.name, "url": f"https://archive.org/details/{ident}",
                     "nara_id": (re.findall(r"Identifier:?\s*(\d+)", desc) or [None])[0],
                     "descricao": re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", desc)).strip()[:2000],
                     "licenca": "Domínio público (filme do governo dos EUA, Naval Photographic Center / Arquivo Nacional)"}
    fontes_f.write_text(json.dumps(fontes, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ok", ident, round(destino.stat().st_size / 1e6), "MB")
