"""Catálogo de planos (cenas) de vários filmes de arquivo, para escolher imagens por assunto.

Uso: python ferramentas/catalogo_filmes.py <pasta_video> [--min 2.0] [--por-folha 48]
- Detecta os cortes de cada filme em <pasta_video>/midia (cache em build/cortes_cache.json, o mesmo do montar_bloco.py).
- Grava build/catalogo/planos.json: {filme: [{n, ini, fim}]} só com planos >= --min segundos.
- Grava folhas de contato numeradas build/catalogo/<filme>_<k>.jpg (cada miniatura: nº do plano, início e duração).
Quando um filme tem .mov e .mp4, usa o .mov (melhor qualidade).
"""
import argparse, json, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from folha_cenas import cortes

TW, TH = 320, 180


def quadro(video, t):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf",
                        f"scale={TW}:{TH}:force_original_aspect_ratio=decrease,pad={TW}:{TH}:(ow-iw)/2:(oh-ih)/2",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    if len(r.stdout) < TW * TH * 3:
        return Image.new("RGB", (TW, TH))
    return Image.fromarray(np.frombuffer(r.stdout[:TW * TH * 3], np.uint8).reshape(TH, TW, 3))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta"); ap.add_argument("--min", type=float, default=2.0); ap.add_argument("--por-folha", type=int, default=48)
    a = ap.parse_args()
    pasta = pathlib.Path(a.pasta).resolve(); midia = pasta / "midia"; out = pasta / "build" / "catalogo"
    out.mkdir(parents=True, exist_ok=True)
    filmes = {}
    for f in sorted(midia.iterdir()):
        if f.suffix.lower() in (".mov", ".mp4") and not (f.suffix == ".mp4" and f.with_suffix(".mov").exists()):
            filmes[f.stem] = str(f)
    cache_f = pasta / "build" / "cortes_cache.json"
    cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
    faltam = [v for v in filmes.values() if v not in cache]
    with ThreadPoolExecutor(4) as ex:
        for v, c in zip(faltam, ex.map(lambda v: cortes(v, 0.25), faltam)):
            cache[v] = c; print("cortes", pathlib.Path(v).name, len(c))
    cache_f.write_text(json.dumps(cache))
    planos = {}
    fonte = ImageFont.load_default(size=22)
    for nome, v in filmes.items():
        ps = [dict(n=i, **p) for i, p in enumerate(cache[v]) if p["fim"] - p["ini"] >= a.min]
        planos[nome] = {"arquivo": "midia/" + pathlib.Path(v).name, "planos": ps}
        if list(out.glob(f"{nome}_*.jpg")):
            continue
        with ThreadPoolExecutor(4) as ex:
            ims = list(ex.map(lambda p: quadro(v, (p["ini"] + p["fim"]) / 2), ps))
        for k in range(0, len(ps), a.por_folha):
            lote = list(zip(ps, ims))[k:k + a.por_folha]; col = 8; lin = (len(lote) + col - 1) // col
            folha = Image.new("RGB", (col * TW, lin * TH), (20, 20, 20)); d = ImageDraw.Draw(folha)
            for j, (p, im) in enumerate(lote):
                x, y = (j % col) * TW, (j // col) * TH; folha.paste(im, (x, y))
                txt = f"#{p['n']} {int(p['ini'] // 60)}:{p['ini'] % 60:04.1f} {p['fim'] - p['ini']:.0f}s"
                d.rectangle([x, y, x + 200, y + 28], fill=(0, 0, 0)); d.text((x + 4, y + 2), txt, fill=(255, 210, 80), font=fonte)
            folha.save(out / f"{nome}_{k // a.por_folha}.jpg", quality=80)
        print("folha", nome, len(ps))
    (out / "planos.json").write_text(json.dumps(planos, indent=0))


if __name__ == "__main__":
    main()
