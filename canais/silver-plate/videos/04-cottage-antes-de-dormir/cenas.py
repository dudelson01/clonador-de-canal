"""Plano de cenas do vídeo 04 (cottage cheese antes de dormir) — só inglês. Gera cenas-prompts.json e cenas-blocos.json."""
import json, os, shutil

P = ", cinematic photo, warm natural light, shallow depth of field, realistic, 35mm film look, no text, no logos, no labels"
PN = ", cinematic photo, cozy warm lamp light at night, shallow depth of field, realistic, 35mm film look, no text, no logos, no labels"
X = "Medical 3D render in glowing blue X-ray style, translucent anatomy, dark navy background, cinematic lighting, highly detailed, no text, "
N = ("Vintage illustrated notebook page, aged yellowed paper, hand-drawn ink and watercolor sketch, scientific journal aesthetic, "
     "the drawing placed in the lower two thirds of the page, large empty blank paper area at the top, no text, no letters, no numbers, drawing of ")
V1 = "01-queijo-cottage/midia/img/"; V2 = "02-pernas-fortes/midia/img/"
REUSO = {f"v1_{c}": V1 + c for c in ["c72", "c71", "c67", "c69", "c33", "c26", "c21", "c32", "c36", "c37", "c38", "c73", "c74", "c75", "c78", "c81", "c09", "c13", "c54", "c68", "c25"]}
REUSO.update({f"v2_{c}": V2 + c for c in ["d11", "d10", "d14", "d33", "d37"]})


def T(t, y=0.17, tam=0.085, x=0.5, cor="#3b2a1a"):
    return {"t": {"en": t}, "x": x, "y": y, "tam": tam, "cor": cor}


B = [
 [("w01", 1, "in", "A 70-year-old woman with shoulder-length silver hair wearing a soft gray sweater sleeping peacefully in bed at night, soft blue moonlight" + PN, []), ("n01", 1, "right", "A dark bedroom at night with a clock on the nightstand showing late night, moonlight through the window" + PN, [])],
 [("n02", 1, "in", "A small bowl of cottage cheese on a nightstand next to a warm bedside lamp" + PN, []), ("v1_c37", 1, "right", None, [])],
 [("n03", 4, "in", "Moody top view of a bowl of cottage cheese on a dark wooden nightstand, a pair of reading glasses and a small clock beside it, empty space on the left" + PN,
   [T("Cottage cheese before bed", y=0.5, tam=0.09, x=0.35, cor="#ffffff")]),
  ("n04", 6, "right", "A pair of reading glasses resting on an open notebook next to a cup of tea at night" + PN, [T("Sources in the description", y=0.15, tam=0.08, cor="#ffffff")])],
 [("v1_c69", 1, "in", None, [])],
 [("n05", 1, "in", N + "a round 24-hour clock with the night hours shaded dark and a small moon", [T("the longest fast of the day")])],
 [("v1_c33", 1, "in", None, []), ("v1_c26", 1, "out", None, [])],
 [("v1_c21", 1, "out", None, [T("1.0–1.2 g protein per kg / day", tam=0.08)])],
 [("n06", 1, "in", N + "four small plates in a row, with a small moon drawn above the last plate", [T("25–30 g per meal + a 4th meal at night", tam=0.07)]),
  ("v1_c25", 1, "right", None, [])],
 [("v1_c71", 1, "in", None, [])],
 [("v1_c68", 1, "in", None, [T("48 men · age 72 · 40 g before sleep", tam=0.075)])],
 [("v1_c32", 1, "left", None, []), ("n07", 1, "in", X + "glowing amino acid particles reaching a thigh muscle at night, a crescent moon shape in the background", [])],
 [("w02", 1, "in", "A 70-year-old woman with shoulder-length silver hair wearing a soft gray sweater doing slow sit-to-stand exercises from a dining chair in the evening, warm lamp light" + PN, [])],
 [("n09", 1, "in", N + "two vertical bars side by side, the second one about a third taller, with a small chair drawn next to the taller bar", [T("protein + evening exercise ≈ +30%", tam=0.075)])],
 [("n10", 1, "in", "An older woman doing gentle leg raises while holding the back of a chair in her living room" + P, []), ("w03", 1, "right", "A 70-year-old woman with shoulder-length silver hair wearing a soft gray sweater standing up from a dining chair in a bright living room, focused and steady" + P, [])],
 [("n11", 1, "in", "A bowl of cottage cheese with a spoon on a wooden table in the evening, soft lamp light" + PN, [])],
 [("v1_c38", 1, "in", None, [T("1 cup ≈ 24 g  +  milk ≈ 8 g  =  ≈ 32 g", tam=0.07)]), ("v2_d37", 1, "right", None, [])],
 [("n12", 1, "in", "A bowl of cottage cheese, a cup of plain Greek yogurt and a glass of milk side by side on a table at night" + PN, [])],
 [("n13", 1, "in", N + "a bowl of cottage cheese, a cup of yogurt and a glass of milk in a row", [T("24 g  ·  17–20 g  ·  8 g", tam=0.09)]), ("v2_d33", 1, "right", None, [])],
 [("n14", 1, "in", "A folded newspaper on a kitchen table next to a coffee cup, the headline blurred and unreadable" + P, [])],
 [("n15", 1, "in", N + "ten small figures of young women in a row next to a small bowl", [T("10 young women · no change in metabolism", tam=0.07)])],
 [("v1_c73", 1, "in", None, [])],
 [("n16", 1, "in", "A bathroom scale on a wooden floor in soft morning light" + P, [])],
 [("n17", 1, "in", "A small bowl of cottage cheese next to a bowl of ice cream that is being pushed away, on a table at night" + PN, [])],
 [("n18", 1, "in", N + "a small checklist with three empty boxes and a pencil", [T("3 simple steps", tam=0.1)])],
 [("n19", 1, "in", "A wall clock showing late evening above a kitchen table with a small bowl of cottage cheese" + PN, [])],
 [("n20", 1, "in", "A measuring cup filled with cottage cheese on a kitchen counter" + P, [])],
 [("n21", 1, "right", "An older couple taking a short evening walk on a quiet tree-lined street at dusk" + P, [])],
 [("n22", 1, "in", "Top view of a bowl of cottage cheese with blueberries and a pinch of cinnamon" + P, [])],
 [("n23", 1, "in", "A bowl of cottage cheese topped with chopped walnuts and a drizzle of honey" + P, [])],
 [("n24", 1, "in", "A bowl of cottage cheese with sliced cucumber, black pepper and fresh herbs" + P, [])],
 [("n25", 1, "in", "A small glass bowl of smooth chocolate pudding made from blended cottage cheese and cocoa, with a spoon" + P, [])],
 [("v1_c74", 1, "in", None, []), ("v1_c75", 1, "right", None, [T("≈ 700 mg sodium per cup", tam=0.08)])],
 [("v1_c78", 1, "in", None, [])],
 [("w04", 1, "in", "A 70-year-old woman with shoulder-length silver hair wearing a soft gray sweater sitting up in bed at night with a hand on her chest, mild discomfort, soft lamp light" + PN, [])],
 [("n27", 1, "in", "A wall calendar in a kitchen with four weeks marked with small check marks, no readable text" + P, [])],
 [("v2_d10", 1, "in", None, []), ("w05", 1, "right", "A 70-year-old woman with shoulder-length silver hair wearing a soft gray sweater sitting in the middle of a sturdy chair against a wall, feet flat on the floor, arms crossed over her chest" + P, []), ("v2_d14", 1, "in", None, [])],
 [("n28", 1, "in", N + "a small upward curve from a little chair on the left to a strong standing figure on the right", [T("week 1  ·  week 4", tam=0.1)])],
 [("n29", 2, "in", N + "a crescent moon, a muscle and a small bowl drawn in a row", []), ("v1_c13", 1, "out", None, []), ("v1_c54", 1, "in", None, []),
  ("w06", 1, "right", "A 70-year-old woman with shoulder-length silver hair wearing a soft gray sweater getting out of bed in the morning with energy and a smile, sunlight through the window" + P, [])],
 [("v1_c81", 1, "in", None, [])],
 [("v1_c09", 1, "in", None, [T("=", x=0.415, y=0.5, tam=0.16), T("1 cup ≈ 24 g", x=0.24, y=0.66, tam=0.075), T("4 eggs ≈ 25 g", x=0.66, y=0.66, tam=0.075), T("protein", y=0.2, tam=0.10, cor="#7a4a22")])],
]

if __name__ == "__main__":
    os.makedirs("midia/img", exist_ok=True)
    for novo, velho in REUSO.items():
        dst = f"midia/img/{novo}.webp"
        if not os.path.exists(dst):
            shutil.copy(f"../{velho}.webp", dst)
    cenas, blocos, vistos = [], [], set()
    for bl in B:
        itens = []
        for cid, peso, mov, prompt, textos in bl:
            if prompt and cid not in vistos:
                cenas.append({"id": cid, "prompt": prompt, "ratio": "16:9"}); vistos.add(cid)
            itens.append({"id": cid, "img": cid, "peso": peso, "mov": mov, "textos": textos})
        blocos.append(itens)
    json.dump(cenas, open("cenas-prompts.json", "w"), ensure_ascii=False, indent=1)
    json.dump(blocos, open("cenas-blocos.json", "w"), ensure_ascii=False, indent=1)
    print(len(blocos), "blocos |", sum(len(b) for b in blocos), "cenas |", len(cenas), "imagens novas")
