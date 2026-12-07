"""Monta o vídeo inteiro a partir de um plano em Python (blocos com cenas presas a frases da narração).

Uso: python ferramentas/montar_video.py <plano.py> <saida.mp4> [--blocos 0,3,5] [--preview] [--so-som]

O plano.py define:
  PASTA   = pasta do vídeo (caminhos relativos partem daqui)
  VOZ     = "narracao.wav"
  FONTES  = {"NPC-11213": "U.S. Navy color film · ... · National Archives", ...}   # etiqueta do rodapé por filme
  ARQUIVO = {"NPC-11213": "midia/NPC-11213.mov", ...}                                # opcional (senão acha em midia/)
  BLOCOS  = [ {
      "nome": "contexto",
      "c0": 60.08, "c1": 177.4,          # trecho da narração (segundos da narracao.wav)
      "pre": 0.0, "pos": 0.0,            # silêncio antes/depois da fala (cartela, trecho original, tela final)
      "cenas": [(60.08, "NPC-11213@61", {"zoom": .05}), (64.9, "MAPA"), ...],   # cada cena vai até a próxima âncora
      "elementos": [{"tipo": "mapa", "ini": 60.1, "fim": 76.5, "svg_arquivo": "build/mapas/pacifico.svg"}, ...],
      "legenda": False,
      "musica": ("solene", {"bpm": 64, "seed": 2, "tom": 0, "atraso": 0, "ganho": 0}),   # opcional: começa no início do bloco (+atraso) e vai até a próxima; ganho em dB para trechos sem fala
      "sfx": [(126.6, "impacto", -10)],
  }, ... ]
Tempos de cenas/elementos/sfx são da narração (antes de c0 = silêncio "pre"; depois de c1 = "pos").
Cena "MAPA"/"ARTE" = fundo escuro (para arte em tela cheia). "FILME@t" = trecho do filme perto do segundo t.
Cada bloco vira um .mp4 sem som em build/blocos/ (refeito só se o plano do bloco mudar). O som é mixado uma vez só.
"""
import argparse, hashlib, importlib.util, json, pathlib, subprocess, sys, tempfile, wave

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from montar import base, FPS
from mixar import mixar
from montar_bloco import encaixar
from legendas import grupos

RAIZ = pathlib.Path(__file__).resolve().parent
q = lambda x: round(round(x * FPS) / FPS, 4)  # arredonda no quadro


def carregar(plano_py):
    spec = importlib.util.spec_from_file_location("plano", plano_py)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def linha_do_tempo(P):
    """Início global de cada bloco e duração."""
    t = 0.0; out = []
    for b in P.BLOCOS:
        dur = q(b.get("pre", 0) + (b["c1"] - b["c0"]) + b.get("pos", 0))
        out.append((q(t), dur)); t += dur
    return out


def rel(b, x):  # tempo da narração -> tempo dentro do bloco
    return b.get("pre", 0) + (x - b["c0"])


def cenas_do_bloco(P, b, dur):
    pasta = pathlib.Path(P.PASTA); arq = getattr(P, "ARQUIVO", {})
    ents = b["cenas"]; marcas = [0.0] + [q(rel(b, e[0])) for e in ents[1:]] + [dur]
    cenas = []
    for i, e in enumerate(ents):
        ref = e[1]; extra = dict(e[2]) if len(e) > 2 else {}
        d = round(marcas[i + 1] - marcas[i], 4)
        if d <= 0.05:
            raise SystemExit(f"bloco {b['nome']}: cena {i} ({ref}) com duração {d}")
        if ref in ("MAPA", "ARTE"):
            c = {"src": "ARTE", "dur": d}
        else:
            filme, t = ref.split("@")
            src = arq.get(filme) or next((f"midia/{filme}{x}" for x in (".mov", ".mp4") if (pasta / f"midia/{filme}{x}").exists()), None)
            if not src:
                raise SystemExit(f"filme não encontrado: {filme}")
            c = {"src": src, "t": float(t), "dur": d, "zoom": 0.05, "fonte": P.FONTES.get(filme)}
        c.update(extra)
        cenas.append(c)
    return cenas


def render_bloco(P, k, b, dur, saida, preview):
    pasta = pathlib.Path(P.PASTA)
    cenas = cenas_do_bloco(P, b, dur)
    cache_f = pasta / "build" / "cortes_cache.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    for av in encaixar(cenas, pasta, cache):
        print(f"  aviso bloco {k}:", av)
    tmp = cache_f.with_suffix(f".{k}.tmp"); tmp.write_text(json.dumps(cache)); tmp.replace(cache_f)  # gravação atômica
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        base_mp4 = str(d / "base.mp4")
        base(cenas, base_mp4, preview=preview)
        elementos = []
        for e in b.get("elementos", []):
            e = dict(e); e["ini"] = round(rel(b, e["ini"]), 3); e["fim"] = round(min(dur, rel(b, e["fim"])), 3)
            if "svg_arquivo" in e:
                e["svg"] = (pasta / e.pop("svg_arquivo")).read_text(encoding="utf-8")
            elementos.append(e)
        t = 0.0
        for c in cenas:
            if c.get("fonte"):
                elementos.append({"tipo": "fonte", "ini": round(t + 0.25, 2), "fim": round(t + c["dur"] - 0.05, 2),
                                  "texto": c["fonte"], "fadeIn": 0.25, "fadeOut": 0.15})
            t += c["dur"]
        leg = []
        if b.get("legenda"):
            tl = json.loads((pasta / "timeline.json").read_text(encoding="utf-8"))
            for g in grupos(tl["palavras"], b["c0"], b["c1"], max_palavras=9, max_dur=3.6):
                leg.append({"ini": round(rel(b, g["ini"]), 3), "fim": round(rel(b, g["fim"]), 3),
                            "texto": " ".join(p["w"] for p in g["palavras"])})
        (d / "spec.json").write_text(json.dumps({"duracao": dur, "elementos": elementos, "legenda": leg}, ensure_ascii=False))
        artes = str(d / "artes.mov")
        subprocess.run(["node", str(RAIZ / "arte" / "render.mjs"), str(d / "spec.json"), artes, "--fim", f"{dur:.4f}",
                        "--html", getattr(P, "HTML", "guerra.html")] + (["--escala", "0.5"] if preview else []),
                       check=True, stdout=subprocess.DEVNULL)
        w, h = (960, 540) if preview else (1920, 1080)
        n = round(dur * FPS)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base_mp4, "-i", artes, "-filter_complex",
                        f"[1]scale={w}:{h}[a];[0][a]overlay=0:0:format=auto,format=yuv420p,fps={FPS}[v]", "-map", "[v]",
                        "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast" if preview else "medium", "-crf", "18",
                        "-g", "60", "-an", saida], check=True)


def montar_som(P, tl, saida):
    pasta = pathlib.Path(P.PASTA); SR = 48000
    total = tl[-1][0] + tl[-1][1]
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        # voz: cada trecho no seu lugar na linha do tempo global
        ent, filt = [], []
        for k, (b, (g0, dur)) in enumerate(zip(P.BLOCOS, tl)):
            atraso = int(round((g0 + b.get("pre", 0)) * 1000))
            ent += ["-ss", f"{b['c0']:.3f}", "-t", f"{b['c1'] - b['c0']:.3f}", "-i", str(pasta / P.VOZ)]
            filt.append(f"[{k}]aresample={SR},aformat=channel_layouts=mono,afade=t=in:d=0.02,afade=t=out:st={b['c1'] - b['c0'] - 0.03:.3f}:d=0.03,adelay={atraso}:all=1[v{k}]")
        n = len(P.BLOCOS)
        filt.append("".join(f"[v{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0,apad=whole_dur={total:.3f}[o]")
        voz = str(d / "voz.wav")
        subprocess.run(["ffmpeg", "-v", "error", "-y"] + ent + ["-filter_complex", ";".join(filt), "-map", "[o]", "-ar", str(SR), voz], check=True)
        # música: cada bloco com "musica" começa uma faixa que vai até a próxima
        cues = [(g0 + b["musica"][1].get("atraso", 0), b["musica"]) for b, (g0, _) in zip(P.BLOCOS, tl) if b.get("musica")]
        musicas = []
        for i, (g0, (estilo, op)) in enumerate(cues):
            fim = cues[i + 1][0] if i + 1 < len(cues) else total
            seg = fim - g0 + 1.5
            f = pasta / "build" / "som" / f"mus_{i:02d}_{estilo}_{op.get('seed', 1)}_{op.get('tom', 0)}_{int(seg)}.wav"
            if not f.exists():
                subprocess.run([sys.executable, str(RAIZ / "musica.py"), str(f), f"{seg:.2f}", "--estilo", estilo,
                                "--bpm", str(op.get("bpm", 64)), "--seed", str(op.get("seed", 1)), "--tom", str(op.get("tom", 0))],
                               check=True, stdout=subprocess.DEVNULL)
            if op.get("ganho"):  # trecho sem fala: música mais alta
                fg = f.with_name(f.stem + f"_g{op['ganho']}.wav")
                if not fg.exists():
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-af", f"volume={op['ganho']}dB", str(fg)], check=True)
                f = fg
            musicas.append((str(f), g0))
        fx = []
        for b, (g0, _) in zip(P.BLOCOS, tl):
            for t, nome, g in b.get("sfx", []):
                fx.append((str(pasta / "build" / "som" / f"{nome}.wav"), g0 + rel(b, t), g))
        mixar(voz, saida, 0.0, total, musicas=musicas, sfx=fx, musica_db=getattr(P, "MUSICA_DB", -21),
              ducking_db=getattr(P, "DUCKING_DB", -6), sfx_bus_db=getattr(P, "SFX_DB", -10))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plano"); ap.add_argument("saida")
    ap.add_argument("--blocos", default=""); ap.add_argument("--preview", action="store_true"); ap.add_argument("--so-som", action="store_true")
    a = ap.parse_args()
    P = carregar(a.plano)
    pasta = pathlib.Path(P.PASTA); tl = linha_do_tempo(P)
    dirb = pasta / "build" / "blocos"; dirb.mkdir(parents=True, exist_ok=True)
    escolha = {int(x) for x in a.blocos.split(",") if x != ""}
    arquivos = []
    for k, (b, (g0, dur)) in enumerate(zip(P.BLOCOS, tl)):
        so_imagem = {x: y for x, y in b.items() if x not in ("musica", "sfx")}  # som não muda a imagem
        chave = hashlib.sha1(json.dumps([so_imagem, dur, a.preview, P.FONTES], sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:10]
        f = dirb / f"{k:02d}_{b['nome']}_{chave}{'_p' if a.preview else ''}.mp4"
        arquivos.append(f)
        if a.so_som or f.exists() or (escolha and k not in escolha):
            continue
        print(f"bloco {k} {b['nome']}: {dur:.1f}s (começa em {int(g0 // 60)}:{g0 % 60:04.1f})", flush=True)
        render_bloco(P, k, b, dur, str(f), a.preview)
    if escolha and not a.so_som:
        print("blocos prontos"); return
    som = str(pasta / "build" / "som_final.wav")
    montar_som(P, tl, som)
    faltam = [str(f) for f in arquivos if not f.exists()]
    if faltam:
        print("som pronto; faltam blocos:", faltam); return
    lista = pasta / "build" / "blocos" / "lista.txt"
    lista.write_text("".join(f"file '{f}'\n" for f in arquivos))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", som,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", a.saida], check=True)
    print("ok", a.saida)


if __name__ == "__main__":
    main()
