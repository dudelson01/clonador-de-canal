"""Thumbnail 1280x720 a partir de uma especificação JSON (layouts livres para teste A/B).

Uso: python thumb_v2.py <spec.json> <saida.jpg>
spec = {
  "fundo": "caminho", "escurecer": {"lado": "esq"|"dir"|"tudo", "forca": 0-255},
  "textos": [{"t": "TEXTO", "x": 40, "y": 30, "larg": 700, "alt": 170, "cor": "amarelo|branco|#hex",
              "faixa": false, "contorno": 10, "alinhar": "esq|centro"}],
  "circulo": {"img": "caminho", "cx": 1100, "cy": 160, "r": 130},
  "seta": {"de": [x, y], "para": [x, y], "curva": [x, y]},
  "selo": {"t": "24 g", "cx": 150, "cy": 600, "r": 95}
}
Fonte Anton, contorno preto grosso; faixa = retângulo vermelho atrás do texto.
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONTE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fontes", "Anton-Regular.ttf")
W, H = 1280, 720
CORES = {"amarelo": (255, 230, 0), "branco": (255, 255, 255), "vermelho": (224, 27, 27), "preto": (0, 0, 0)}


def cor(c):
    if c in CORES:
        return CORES[c]
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def cobre(img, w, h, foco=0.5):
    r = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * r), round(img.height * r)), Image.LANCZOS)
    x = int((img.width - w) * foco); y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def fonte(txt, larg, alt):
    for tam in range(int(alt), 20, -2):
        f = ImageFont.truetype(FONTE, tam)
        b = f.getbbox(txt)
        if b[2] - b[0] <= larg:
            return f
    return ImageFont.truetype(FONTE, 20)


def main():
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    fundo = Image.open(spec["fundo"]).convert("RGB")
    if spec.get("espelhar"):  # inverte para deixar o lado livre onde vai o texto
        fundo = fundo.transpose(Image.FLIP_LEFT_RIGHT)
    base = cobre(fundo, W, H, spec.get("foco", 0.5))
    esc = spec.get("escurecer")
    if esc:
        m = Image.new("L", (W, H), 0); g = ImageDraw.Draw(m)
        for x in range(W):
            if esc["lado"] == "esq":
                v = max(0, 1 - x / (W * 0.62))
            elif esc["lado"] == "dir":
                v = max(0, (x - W * 0.38) / (W * 0.62))
            else:
                v = 1
            g.line([(x, 0), (x, H)], fill=int(esc["forca"] * v))
        base = Image.composite(Image.new("RGB", (W, H), (12, 8, 4)), base, m)
    d = ImageDraw.Draw(base)

    c = spec.get("circulo")
    if c:
        R, cx, cy = c["r"], c["cx"], c["cy"]
        sombra = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sombra).ellipse((cx - R, cy - R + 10, cx + R + 12, cy + R + 22), fill=150)
        base = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), base, sombra.filter(ImageFilter.GaussianBlur(12)))
        d = ImageDraw.Draw(base)
        d.ellipse((cx - R - 9, cy - R - 9, cx + R + 9, cy + R + 9), fill=(255, 255, 255))
        im = cobre(Image.open(c["img"]).convert("RGB"), 2 * R, 2 * R, c.get("foco", 0.5))
        mk = Image.new("L", (2 * R, 2 * R), 0); ImageDraw.Draw(mk).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
        base.paste(im, (cx - R, cy - R), mk); d = ImageDraw.Draw(base)

    s = spec.get("seta")
    if s:
        (ax, ay), (bx, by) = s["de"], s["para"]; qx, qy = s.get("curva", [(ax + bx) / 2, (ay + by) / 2])
        pts = [((1 - t) ** 2 * ax + 2 * (1 - t) * t * qx + t ** 2 * bx, (1 - t) ** 2 * ay + 2 * (1 - t) * t * qy + t ** 2 * by)
               for t in [k / 30 for k in range(31)]]
        d.line(pts, fill=(255, 255, 255), width=30, joint="curve"); d.line(pts, fill=CORES["vermelho"], width=19, joint="curve")
        ang = math.atan2(pts[-1][1] - pts[-4][1], pts[-1][0] - pts[-4][0])
        p = [(bx + 40 * math.cos(ang), by + 40 * math.sin(ang)), (bx + 34 * math.cos(ang + 2.3), by + 34 * math.sin(ang + 2.3)),
             (bx + 34 * math.cos(ang - 2.3), by + 34 * math.sin(ang - 2.3))]
        d.polygon(p, fill=CORES["vermelho"], outline=(255, 255, 255), width=5)

    for t in spec.get("textos", []):
        f = fonte(t["t"], t.get("larg", 700), t.get("alt", 150))
        b = f.getbbox(t["t"]); lw, lh = b[2] - b[0], b[3] - b[1]
        x = t["x"] - lw / 2 if t.get("alinhar") == "centro" else t["x"]
        if t.get("faixa"):
            pad = t.get("pad", 22)
            d.rectangle((x - pad - (40 if x < 60 else 0), t["y"] - 14, x + lw + pad + 10, t["y"] + lh + 18), fill=cor(t.get("cor_faixa", "vermelho")))
        d.text((x - b[0], t["y"] - b[1]), t["t"], font=f, fill=cor(t.get("cor", "branco")),
               stroke_width=t.get("contorno", 0 if t.get("faixa") else 10), stroke_fill=(0, 0, 0) if not t.get("faixa") else (110, 0, 0))

    se = spec.get("selo")
    if se:
        r, cx, cy = se["r"], se["cx"], se["cy"]
        d.ellipse((cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8), fill=(255, 255, 255))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cor(se.get("cor", "vermelho")))
        linhas = se["t"].split("|")
        fs = min((fonte(l, r * 1.5, 90 if len(linhas) == 1 else 72) for l in linhas), key=lambda q: q.size)
        alt = fs.getbbox("Hg")[3] - fs.getbbox("Hg")[1]; tot = len(linhas) * alt + (len(linhas) - 1) * 6
        for i, l in enumerate(linhas):
            b = fs.getbbox(l)
            d.text((cx - (b[2] - b[0]) / 2 - b[0], cy - tot / 2 + i * (alt + 6) - b[1]), l, font=fs, fill=(255, 255, 255),
                   stroke_width=3, stroke_fill=(110, 0, 0))

    base.save(sys.argv[2], quality=93)
    print("ok:", sys.argv[2])


if __name__ == "__main__":
    main()
