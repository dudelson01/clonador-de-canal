#!/usr/bin/env python3
"""Le a saida do achar_subnicho.py e ranqueia canais novos/pequenos com outliers.
Uso: python3 ranking_subnicho.py varredura.json [meses_max=6]"""
import json, sys, statistics
from datetime import datetime, date

HOJE = date.today()
db = json.load(open(sys.argv[1]))
meses = float(sys.argv[2]) if len(sys.argv) > 2 else 6
linhas = []
for cid, c in db["canais"].items():
    if not c.get("criado") or not c.get("inscritos"): continue
    try: cri = datetime.strptime(c["criado"], "%b %d, %Y").date()
    except Exception: continue
    idade = (HOJE - cri).days
    if idade > meses * 30.5: continue
    longos = [v for v in c.get("videos", []) if (v["dur"] or 0) >= 180 and v["views"]]
    if len(longos) < 3: continue
    vs = [v["views"] for v in longos]
    med = statistics.median(vs)
    insc = c["inscritos"]
    out3 = [v for v in longos if v["views"] >= 3 * med]
    acima_insc = [v for v in longos if v["views"] >= insc]
    top = max(longos, key=lambda v: v["views"])
    linhas.append({"cid": cid, "nome": c["nome"], "grupos": c["grupos"], "buscas": c["buscas"],
        "insc": insc, "idade_d": idade, "criado": c["criado"], "n": len(longos),
        "n_total": c.get("n_videos_total"), "med": int(med), "med_insc": round(med / insc, 2),
        "n_out3x": len(out3), "n_acima_insc": len(acima_insc), "pct_acima_insc": round(len(acima_insc) / len(longos), 2),
        "top_views": top["views"], "top_titulo": top["titulo"], "views_total": sum(vs),
        "views_por_dia": int(sum(vs) / max(idade, 1)),
        "top5": sorted(longos, key=lambda v: -v["views"])[:5]})
linhas.sort(key=lambda r: -r["views_por_dia"])
json.dump(linhas, open(sys.argv[1].replace(".json", "_ranking.json"), "w"), ensure_ascii=False, indent=1)
for r in linhas:
    print(f"{r['nome'][:32]:32} | {'/'.join(r['grupos'])[:22]:22} | insc {r['insc']:>7} | {r['idade_d']:>3}d | n {r['n']:>3} | med {r['med']:>8} | med/insc {r['med_insc']:>5} | >insc {r['pct_acima_insc']:.0%} | top {r['top_views']:>9} | {r['views_por_dia']:>7}/d | {r['top_titulo'][:60]}")
