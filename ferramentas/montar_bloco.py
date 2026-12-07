"""Monta um bloco do vídeo a partir de um plano JSON (filme de arquivo + artes HTML + voz + música + efeitos).

Uso: python ferramentas/montar_bloco.py <plano.json> <saida.mp4> [--preview]

plano.json:
{
  "pasta": "<pasta do vídeo>",              # caminhos relativos partem daqui
  "voz": "narracao.wav", "ini": 0.0, "fim": 63.8,   # trecho da narração (tempo da narração)
  "voz_fim": 59.8,                          # opcional: voz para aqui (o resto do bloco fica sem fala)
  "html": "guerra.html",                    # artes de ferramentas/arte/
  "cenas": [ {"src": "midia/X.mov", "t": 62.0, "dur": 3.2, "zoom": 0.05, "efeito": null|"pb"|"cinema"|"grao",
              "fonte": "U.S. Navy film · USS Enterprise · 20 Mar 1945"} ],
  "elementos": [ {"tipo": "data", "ini": 0.5, "fim": 6.4, "l1": "...", "l2": "..."} ],   # tempos relativos ao bloco
  "legenda": true,                          # legenda da fala (timeline.json) no bloco
  "musicas": [["build/som/solene_a.wav", 0.0]], "musica_db": -19,   # tempos relativos ao bloco
  "sfx": [["build/som/impacto.wav", 9.0, -6]]
}
- "t" é o tempo desejado na fonte: o script encaixa o trecho dentro do plano (cena) da fonte, sem atravessar um corte.
- A etiqueta "fonte" de cada cena vira texto no rodapé enquanto a cena aparece (origem do filme).
"""
import argparse, json, pathlib, subprocess, sys, tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from montar import base, FPS
from mixar import mixar
from folha_cenas import cortes
from legendas import grupos

RAIZ = pathlib.Path(__file__).resolve().parent


def encaixar(cenas, pasta, cache):
    """Ajusta ss de cada cena para caber inteira dentro de um plano da fonte."""
    avisos = []
    for c in cenas:
        if c["src"] == "ARTE" or c["src"].lower().endswith((".jpg", ".png", ".jpeg")):
            continue
        src = str(pasta / c["src"])
        if src not in cache:
            cache[src] = cortes(src, 0.25)
        t = c.get("t", c.get("ss", 0)); dur = c["dur"] / c.get("vel", 1.0)
        plano = next((p for p in cache[src] if p["ini"] <= t < p["fim"]), None)
        if plano is None:
            c["ss"] = t; continue
        ini, fim = plano["ini"] + 0.15, plano["fim"] - 0.12
        if fim - ini < dur:
            avisos.append(f"{c['src']} t={t}: plano {plano['ini']}-{plano['fim']} curto para {dur:.1f}s")
            c["ss"] = max(plano["ini"], t - 0.0)
        else:
            c["ss"] = round(min(max(t, ini), fim - dur), 2)
        c["src"] = src
    return avisos


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plano"); ap.add_argument("saida"); ap.add_argument("--preview", action="store_true")
    a = ap.parse_args()
    plano = json.loads(pathlib.Path(a.plano).read_text(encoding="utf-8"))
    pasta = pathlib.Path(plano["pasta"])
    ini, fim = plano["ini"], plano["fim"]; dur = fim - ini
    cenas = plano["cenas"]
    soma = sum(c["dur"] for c in cenas)
    if abs(soma - dur) > 0.05:
        cenas[-1]["dur"] = round(cenas[-1]["dur"] + dur - soma, 3)
        print(f"aviso: cenas somavam {soma:.2f}s; última ajustada para fechar {dur:.2f}s")
    cache_f = pasta / "build" / "cortes_cache.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    for av in encaixar(cenas, pasta, cache):
        print("aviso:", av)
    cache_f.write_text(json.dumps(cache))

    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        # 1) imagem
        base_mp4 = str(d / "base.mp4")
        base(cenas, base_mp4, preview=a.preview)
        # 2) artes (etiquetas de fonte + elementos + legenda)
        elementos = list(plano.get("elementos", []))
        t = 0.0
        for c in cenas:
            if c.get("fonte"):
                elementos.append({"tipo": "fonte", "ini": round(t + 0.25, 2), "fim": round(t + c["dur"] - 0.05, 2),
                                  "texto": c["fonte"], "fadeIn": 0.25, "fadeOut": 0.15})
            t += c["dur"]
        leg = []
        if plano.get("legenda"):
            tl = json.loads((pasta / "timeline.json").read_text(encoding="utf-8"))
            for g in grupos(tl["palavras"], ini, plano.get("voz_fim", fim), max_palavras=9, max_dur=3.6):
                leg.append({"ini": round(g["ini"] - ini, 3), "fim": round(g["fim"] - ini, 3),
                            "texto": " ".join(p["w"] for p in g["palavras"])})
        spec = {"duracao": dur, "elementos": elementos, "legenda": leg}
        (d / "spec.json").write_text(json.dumps(spec, ensure_ascii=False))
        artes = str(d / "artes.mov")
        subprocess.run(["node", str(RAIZ / "arte" / "render.mjs"), str(d / "spec.json"), artes, "--fim", f"{dur:.3f}",
                        "--html", plano.get("html", "guerra.html")] + (["--escala", "0.5"] if a.preview else []), check=True,
                       stdout=subprocess.DEVNULL)
        # 3) som
        som = str(d / "som.wav")
        voz = str(d / "voz.wav")  # voz só até voz_fim (depois disso, silêncio: cartela, trecho original etc.)
        vf = plano.get("voz_fim", fim)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ini), "-t", f"{vf - ini:.3f}", "-i", str(pasta / plano["voz"]),
                        "-af", f"apad=whole_dur={dur:.3f}", "-ar", "48000", voz], check=True)
        mus = [(str(pasta / m), t0) for m, t0 in plano.get("musicas", [])]
        fx = [(str(pasta / f), t0, g) for f, t0, g in plano.get("sfx", [])]
        mixar(voz, som, 0.0, dur, musicas=mus, sfx=fx,
              musica_db=plano.get("musica_db", -19), ducking_db=plano.get("ducking_db", -6), sfx_bus_db=plano.get("sfx_db", -10))
        # 4) junta
        w, h = (960, 540) if a.preview else (1920, 1080)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base_mp4, "-i", artes, "-i", som, "-filter_complex",
                        f"[1]scale={w}:{h}[a];[0][a]overlay=0:0:format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "2:a",
                        "-c:v", "libx264", "-preset", "veryfast" if a.preview else "medium", "-crf", "18", "-r", str(FPS),
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", a.saida], check=True)
    print("ok", a.saida)


if __name__ == "__main__":
    main()
