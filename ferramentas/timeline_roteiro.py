"""Monta timeline.json (cada palavra com início e fim) a partir da transcrição da narração,
usando a GRAFIA do roteiro (blocos.json do narrar.py) e o TEMPO do Whisper.

Uso: python ferramentas/timeline_roteiro.py <pasta_do_video>
Lê build/blocos.json e build/transcricao.json (do transcrever.py). Grava timeline.json e
imprime as diferenças que sobraram (palavra a mais com probabilidade baixa = ruído do Whisper, é descartada).
"""
import difflib, json, pathlib, re, sys

pasta = pathlib.Path(sys.argv[1])
blocos = json.loads((pasta / "build/blocos.json").read_text(encoding="utf-8"))
trans = json.loads((pasta / "build/transcricao.json").read_text(encoding="utf-8"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())

ref = [(norm(w), w, bi) for bi, b in enumerate(blocos) for w in b["texto"].split() if norm(w)]
hyp = [p for p in trans["palavras"] if norm(p["w"]) and p["p"] >= 0.1]
sm = difflib.SequenceMatcher(None, [r[0] for r in ref], [norm(h["w"]) for h in hyp], autojunk=False)

palavras = []
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for k in range(i2 - i1):
            h = hyp[j1 + k]
            palavras.append({"w": ref[i1 + k][1], "s": h["s"], "e": h["e"], "bloco": ref[i1 + k][2]})
    elif i2 > i1 and j2 > j1:  # mesma fala escrita diferente (ex.: "nineteen forty-five" x "1945"): divide o tempo
        s, e = hyp[j1]["s"], hyp[j2 - 1]["e"]
        n = i2 - i1
        for k in range(n):
            palavras.append({"w": ref[i1 + k][1], "s": round(s + (e - s) * k / n, 2),
                             "e": round(s + (e - s) * (k + 1) / n, 2), "bloco": ref[i1 + k][2]})
    elif i2 > i1:
        print("SEM TEMPO (palavra do roteiro não ouvida):", " ".join(r[1] for r in ref[i1:i2]))
    else:
        print("A MAIS no áudio:", " ".join(h["w"] for h in hyp[j1:j2]), "em", hyp[j1]["s"])

for bi, b in enumerate(blocos):
    ps = [p for p in palavras if p["bloco"] == bi]
    if ps:
        b["ini_fala"], b["fim_fala"] = ps[0]["s"], ps[-1]["e"]
out = {"duracao": trans["duracao"], "blocos": [{k: b.get(k) for k in ("titulo", "ini", "fim", "ini_fala", "fim_fala")} for b in blocos],
       "palavras": palavras}
(pasta / "timeline.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
print(f"timeline.json: {len(palavras)} de {len(ref)} palavras do roteiro com tempo; {trans['duracao']/60:.1f} min")
