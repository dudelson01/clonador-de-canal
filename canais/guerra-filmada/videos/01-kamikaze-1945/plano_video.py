"""Plano de edição do vídeo 01 — Kamikaze 1945 (Cameras Under Fire).

Montar:  python ferramentas/montar_video.py canais/guerra-filmada/videos/01-kamikaze-1945/plano_video.py <saida.mp4>
Cada cena: (tempo da narração em s, "FILME@segundo no filme", {opções}). A cena dura até a próxima.
Etiqueta do rodapé = FONTES[filme] (origem real do filme, mesmo quando ilustra outro navio/dia).
"""
import json, pathlib

PASTA = str(pathlib.Path(__file__).resolve().parent)
VOZ = "narracao.wav"
HTML = "guerra.html"
MUSICA_DB, DUCKING_DB, SFX_DB = -21, -6, -10

NA = " · National Archives"
FONTES = {
    "111-adc-9832": "Archival film · Japanese attack on USS Bunker Hill · 1945 · National Archives 111-ADC-9832",
    "428-npc-12309": "U.S. Navy film · Fire aboard USS Bunker Hill · May 1945 · National Archives 428-NPC-12309",
    "428-npc-12323": "U.S. Navy film · USS Enterprise afire after a suicide attack · 1945 · National Archives 428-NPC-12323",
    "428-npc-5126": "Marine combat photographer · Guam · 1944 · National Archives 428-NPC-5126",
    "428-npc-7844": "U.S. combat cameramen · 1945 · National Archives 428-NPC-7844",
    "428-npc-8914": "U.S. Navy film · Aboard USS Bunker Hill · 1945 · National Archives 428-NPC-8914",
    "NPC-10726": "U.S. Navy color film · Okinawa campaign · 1945" + NA,
    "NPC-11072": "U.S. Navy color film · Japanese air attack · 1945" + NA,
    "NPC-11073": "U.S. Navy color film · Aboard USS Bunker Hill · March 1945" + NA,
    "NPC-11162": "U.S. Navy color film · USS Nevada after a suicide hit · March 1945" + NA,
    "NPC-11164": "U.S. Navy color film · Ships off Okinawa · April 1945" + NA,
    "NPC-11212": "U.S. Navy color film · Aboard USS Essex · March 1945" + NA,
    "NPC-11213": "U.S. Navy color film · Carriers under suicide attack · 20 March 1945" + NA,
    "NPC-11306": "U.S. Navy color film · Okinawa · April 1945" + NA,
    "NPC-11549": "U.S. Navy color film · Suicide attack on the task force · 23 April 1945" + NA,
    "NPC-11622": "U.S. Navy color film · Invasion of Okinawa · April 1945" + NA,
    "NPC-11683": "U.S. Navy color film · Task force at sea · April 1945" + NA,
    "NPC-11686": "U.S. Navy color film · USS Wisconsin, an Iowa-class battleship · 1 May 1945" + NA,
    "NPC-11688": "U.S. Navy color film · Air attack on the task force · 6 April 1945" + NA,
    "NPC-11705": "U.S. Navy color film · Carrier hit by a kamikaze · 1945" + NA,
    "NPC-11742": "U.S. Navy color film · Carrier flight deck · 1945" + NA,
    "NPC-11755": "U.S. Navy color film · Task group under attack off Okinawa · April 1945" + NA,
    "NPC-15911": "U.S. Navy Combat Bulletin · Naval operations off Okinawa · 1945" + NA,
    "NPC-6305": "U.S. Navy film · Aboard USS Essex · November 1944" + NA,
    "NPC-6973": "U.S. Navy color film · Suicide attacks on the fleet · January 1945" + NA,
    "NPC-6981": "U.S. Navy color film · USS Ticonderoga after a suicide attack · January 1945" + NA,
    "NPC-6982": "U.S. Navy color film · Fire aboard USS Ticonderoga · January 1945" + NA,
    "NPC-7606": "U.S. Navy film · Captured Ohka (\"Baka\") bomb · Okinawa · April 1945" + NA,
    "NPC-7705": "U.S. Navy film · Destroyer damaged by a suicide plane · 16 April 1945" + NA,
    "NPC-8890": "U.S. Navy color film · USS Bunker Hill air group · February 1945" + NA,
    "NPC11559": "U.S. Navy color film · Suicide planes shot down · 7 April 1945" + NA,
}
ARQUIVO = {"NPC11559": "midia/NPC11559.mov"}
# filmes com contador de tempo gravado embaixo ou borda: começa com um pouco mais de zoom
TC = {"z0": 1.2, "foco": [0.5, 0.4]}  # corta o contador de tempo gravado no rodapé
ZOOM_EXTRA = {"NPC-6982": TC, "NPC-6973": TC, "NPC-6305": TC, "NPC-6981": TC, "428-npc-5126": TC, "NPC-7606": TC, "NPC-7705": TC,
              "NPC-11212": {"z0": 1.22, "foco": [0.4, 0.5]}}
PB = {"111-adc-9832", "428-npc-12309", "428-npc-12323", "428-npc-5126", "428-npc-7844", "428-npc-8914",
      "NPC-15911", "NPC-6305", "NPC-7606", "NPC-7705"}


def C(t, ref, **kw):
    """Cena presa ao tempo t da narração."""
    op = {}
    if "@" in ref:
        f = ref.split("@")[0]
        op.update(ZOOM_EXTRA.get(f, {}))
        if f in PB: op["efeito"] = "grao"
    op.update(kw)
    return (t, ref, op)


ESC = {"efeito": "escurece"}

# limites dos blocos a partir da linha do tempo da narração
TL = json.loads((pathlib.Path(PASTA) / "timeline.json").read_text(encoding="utf-8"))
_ini = []
for k, b in enumerate(TL["blocos"]):
    w0 = min(w["s"] for w in TL["palavras"] if w["bloco"] == k)
    _ini.append(round(min(b["ini"], w0) - 0.15, 2))
CUT = _ini[1:] + [round(TL["duracao"], 2)]  # fim de cada bloco
INI = [0.0] + _ini[1:]


def capitulo(c0, pre, k, titulo):
    return {"tipo": "capitulo", "ini": c0 - pre + 0.1, "fim": c0 - 0.15, "k": k, "titulo": titulo, "fadeIn": 0.5, "fadeOut": 0.4}


def data(ini, fim, l1, l2=""):
    return {"tipo": "data", "ini": ini, "fim": fim, "l1": l1, "l2": l2}


def mapa(ini, fim, nome, **kw):
    return dict({"tipo": "mapa", "ini": ini, "fim": fim, "svg_arquivo": f"build/mapas/{nome}.svg", "fadeIn": 0.5, "fadeOut": 0.5}, **kw)


def numero(ini, fim, ate, sufixo, topo=None, de=0, dur=1.2):
    e = {"tipo": "numero", "ini": ini, "fim": fim, "de": de, "ate": ate, "sufixo": sufixo, "dur": dur}
    if topo: e["topo"] = topo
    return e


def frase(ini, fim, texto):
    return {"tipo": "frase", "ini": ini, "fim": fim, "texto": texto}


def nome(ini, fim, titulo, sub=""):
    return {"tipo": "nome", "ini": ini, "fim": fim, "titulo": titulo, "sub": sub}


def selo(ini, fim, texto, sub):
    return {"tipo": "selo", "ini": ini, "fim": fim, "texto": texto, "sub": sub}


def sfx_auto(elementos):
    """Efeitos sonoros discretos para cada tipo de arte."""
    out = []
    for e in elementos:
        t = e["ini"]
        if e["tipo"] == "data": out += [(t + .05, "maquina", -16), (t + .25, "maquina", -18), (t + .45, "maquina", -17)]
        elif e["tipo"] == "selo": out.append((t, "carimbo", -8))
        elif e["tipo"] == "numero": out.append((t, "impacto", -14))
        elif e["tipo"] == "capitulo": out.append((t, "impacto", -11))
        elif e["tipo"] == "mapa": out.append((t, "whoosh", -16))
        elif e["tipo"] == "cartela": out.append((t, "impacto", -6))
    return out


def bloco(k, nome_, cenas, elementos, pre=0.0, pos=0.0, musica=None, legenda=False, sfx=()):
    b = {"nome": nome_, "c0": INI[k], "c1": CUT[k] if k else 59.8, "pre": pre, "pos": pos, "cenas": cenas,
         "elementos": elementos, "legenda": legenda, "sfx": sfx_auto(elementos) + list(sfx)}
    if musica: b["musica"] = musica
    return b


BLOCOS = []

# ---------------------------------------------------------------- 0 COLD OPEN (aprovado na amostra)
_a = json.loads((pathlib.Path(PASTA) / "build" / "plano_amostra.json").read_text(encoding="utf-8"))
_t = 0.0; _cenas = []
for c in _a["cenas"]:
    f = pathlib.Path(c["src"]).stem
    op = {k: v for k, v in c.items() if k in ("zoom", "efeito")}
    if "fonte" not in c: op["fonte"] = None
    _cenas.append((_t, f"{f}@{c['t']}", op)); _t += c["dur"]
BLOCOS.append(bloco(0, "abertura", _cenas, _a["elementos"], pos=4.5, legenda=True,
                    musica=("solene", {"bpm": 64, "seed": 2}),
                    sfx=[(0.45, "maquina", -14), (0.62, "maquina", -16), (0.8, "maquina", -15), (8.9, "impacto", -10), (17.3, "impacto", -12)]))
BLOCOS[0]["sfx"] = [s for s in BLOCOS[0]["sfx"] if not (s[1] in ("maquina", "impacto", "carimbo") and s[0] < 59)] + \
                   [(0.45, "maquina", -14), (0.62, "maquina", -16), (0.8, "maquina", -15), (8.9, "impacto", -10), (17.3, "impacto", -12)]

# ---------------------------------------------------------------- 1 CONTEXTO
c0 = INI[1]; P = 2.6
BLOCOS.append(bloco(1, "contexto", [
    C(c0 - P, "NPC-11213@12", **ESC),
    C(c0, "MAPA"),
    C(76.5, "NPC-11072@30"), C(79.3, "NPC-11755@240"), C(81.0, "NPC-11212@452"),
    C(84.2, "NPC-11164@125", **ESC), C(90.1, "NPC-11622@250"), C(93.5, "NPC-11072@120"),
    C(96.7, "NPC-11549@10"), C(99.2, "NPC11559@15"),
    C(101.6, "NPC-11705@62"), C(105.4, "NPC-11072@150"), C(108.0, "NPC-11164@75", **ESC),
    C(110.9, "MAPA"),
    C(126.6, "NPC-6973@40"), C(131.0, "NPC-6973@100"), C(133.6, "NPC-6973@160"), C(136.1, "NPC-11164@8", **ESC),
    C(139.0, "NPC-6973@140"), C(144.1, "428-npc-12323@360"),
    C(145.8, "MAPA"),
    C(154.8, "NPC-11073@160"), C(158.9, "NPC-6305@112"), C(162.5, "NPC-6305@85"), C(166.2, "111-adc-9832@50", efeito="cinema"),
    C(170.0, "111-adc-9832@85", efeito="cinema"), C(173.8, "NPC11559@263"), C(175.5, "NPC-11073@410"),
], [
    capitulo(c0, P, "CHAPTER ONE", "A Weapon Born of Losing"),
    mapa(c0 - 0.05, 76.6, "pacifico", z0=1.0, z1=1.07),
    nome(84.6, 89.8, "Vice Admiral Takijirō Ōnishi", "Imperial Japanese Navy"),
    frase(101.8, 105.2, "Special Attack Units"),
    frase(108.1, 110.8, "Kamikaze — “divine wind.”"),
    mapa(110.85, 126.7, "samar", z0=1.0, z1=1.08, foco=[1300, 650]),
    mapa(145.75, 154.9, "pacifico_ataques", z0=1.03, z1=1.08),
    nome(159.2, 165.8, "Admiral Chester W. Nimitz", "Commander, U.S. Pacific Fleet"),
    selo(167.9, 173.6, "NEWS BLACKOUT", "SUICIDE ATTACKS · 1944–45"),
], pre=P, musica=("solene", {"bpm": 62, "seed": 3, "tom": -2})))

# ---------------------------------------------------------------- 2 OS PILOTOS
c0 = INI[2]
BLOCOS.append(bloco(2, "pilotos", [
    C(c0 - P, "NPC-11164@75", **ESC),
    C(c0, "NPC-11622@50"), C(180.1, "NPC-11072@90"), C(182.1, "NPC-11755@160"), C(185.5, "NPC-11622@60"),
    C(189.0, "NPC-11705@64"), C(191.9, "NPC-11164@45", **ESC), C(196.5, "NPC-11073@425", **ESC),
    C(201.7, "NPC-11213@12", **ESC), C(207.0, "NPC-11073@410", **ESC),
    C(211.4, "MAPA"),
    C(220.7, "NPC-11072@45"), C(222.6, "NPC-11072@130"), C(226.0, "NPC-11549@5"), C(231.0, "NPC-11622@250"),
    C(233.6, "NPC-11164@45"), C(237.3, "NPC-11073@160"), C(240.2, "NPC-11073@425"),
    C(242.1, "NPC-11164@75", **ESC),
    C(247.5, "ARTE"),
    C(253.1, "NPC-10726@475"), C(258.2, "NPC11559@263"), C(259.0, "NPC-11742@115"), C(259.9, "NPC11559@285"),
    C(261.4, "NPC-11213@165"),
], [
    capitulo(c0, P, "CHAPTER TWO", "The Young Men on Kyushu"),
    data(182.2, 189.0, "NAVY PILOTS: 18 TO 20", "ARMY PILOTS: 18 TO 24"),
    nome(201.9, 210.9, "Kiyoshi Ogawa", "Former student, Waseda University, Tokyo"),
    mapa(211.35, 220.7, "kyushu", z0=1.0, z1=1.08, foco=[700, 760]),
    data(242.3, 247.4, "KANOYA · CHIRAN", "MUSEUMS, TODAY"),
    frase(247.7, 253.0, "Rows and rows of young faces."),
    numero(258.2, 259.0, 18, "", dur=0.01, de=18), numero(259.03, 259.85, 19, "", dur=0.01, de=19),
    numero(259.87, 261.3, 20, "", dur=0.01, de=20),
], pre=P, musica=("solene", {"bpm": 60, "seed": 5, "tom": 0})))

# ---------------------------------------------------------------- 3 OS HOMENS E AS CÂMERAS
c0 = INI[3]
BLOCOS.append(bloco(3, "cameras", [
    C(c0 - P, "428-npc-7844@492", efeito="cinema"),
    C(c0, "NPC-11306@116"), C(272.6, "NPC-6305@255"), C(274.6, "428-npc-5126@66"),
    C(277.6, "428-npc-7844@540"), C(280.3, "428-npc-7844@556"),
    C(282.9, "NPC-10726@426"),
    C(288.0, "NPC-11742@10"), C(289.9, "NPC-11212@241"), C(292.1, "NPC-8890@325"), C(294.1, "NPC-11742@88"), C(296.4, "NPC-10726@490"),
    C(298.7, "NPC-11755@160"), C(300.6, "NPC11559@15"),
    C(302.6, "NPC-11742@343"), C(304.0, "428-npc-5126@318"), C(307.8, "NPC-11622@40"), C(311.5, "NPC-11072@100"),
    C(315.1, "NPC-11072@181"),
    C(317.0, "428-npc-12323@110"), C(320.5, "NPC-11705@28"),
    C(324.2, "NPC-11742@163"), C(327.7, "NPC-11683@185"),
    C(333.8, "NPC-11742@456"), C(337.5, "NPC-11212@225"),
    C(341.1, "NPC-10726@10"), C(344.5, "NPC-10726@45"),
    C(348.0, "428-npc-7844@562"),
    C(352.7, "NPC-15911@30"), C(355.0, "NPC-15911@70"),
    C(357.5, "NPC-11212@462"), C(359.4, "NPC-11212@376"), C(363.5, "NPC-11686@177"),
    C(368.8, "NPC-6305@306"), C(373.9, "NPC-6982@40"),
    C(376.6, "NPC-11213@245"), C(380.2, "NPC-11688@40"), C(385.0, "NPC-11162@141"), C(387.0, "NPC-11742@22"),
    C(388.7, "428-npc-12323@60"),
], [
    capitulo(c0, P, "CHAPTER THREE", "The Men Behind the Lens"),
    data(328.0, 333.6, "“THE FIGHTING LADY”", "U.S. NAVY DOCUMENTARY · 1944"),
    nome(341.4, 347.8, "Edward Steichen", "Naval Aviation Photographic Unit"),
    nome(348.2, 352.5, "Dwight Long", "Navy officer and cinematographer"),
    data(359.6, 363.3, "ACADEMY AWARD", "BEST DOCUMENTARY"),
    selo(380.4, 388.5, "REAL COLOR", "1945 U.S. NAVY FILM"),
], pre=P, musica=("solene", {"bpm": 64, "seed": 7, "tom": 2})))

# ---------------------------------------------------------------- 4 OKINAWA
c0 = INI[4]
BLOCOS.append(bloco(4, "okinawa", [
    C(c0 - P, "NPC-11622@160", **ESC),
    C(c0, "MAPA"),
    C(408.1, "NPC-11164@400"), C(411.0, "NPC-11306@45"),
    C(414.1, "NPC-11683@150"), C(415.6, "NPC-11164@583"), C(416.9, "NPC11559@85"), C(417.9, "NPC-11306@30"), C(420.0, "NPC-10726@252"),
    C(422.0, "NPC-11164@480"), C(424.2, "NPC-11306@152"), C(428.0, "NPC-11622@175"),
    C(432.3, "NPC-11072@40"), C(435.5, "NPC-11755@100"), C(439.5, "NPC-11164@390"),
    C(442.4, "MAPA"),
    C(456.4, "NPC-11622@530"), C(460.8, "NPC-11073@30"), C(465.2, "NPC-11683@20"),
    C(467.1, "NPC-10726@80"), C(468.8, "NPC-11549@168"), C(471.0, "NPC-11755@88"), C(472.4, "NPC-11755@187"),
    C(473.6, "NPC11559@272"), C(475.6, "NPC-11755@200"),
], [
    capitulo(c0, P, "CHAPTER FOUR", "Okinawa"),
    mapa(c0 - 0.05, 408.1, "okinawa", z0=1.0, z1=1.06),
    mapa(442.35, 456.45, "piquetes", z0=1.0, z1=1.07),
], pre=P, musica=("tenso", {"bpm": 70, "seed": 1, "tom": 0})))

# ---------------------------------------------------------------- 5 6 DE ABRIL
c0 = INI[5]; P2 = 1.2
BLOCOS.append(bloco(5, "6-abril", [
    C(c0 - P2, "NPC-11688@320"), C(483.0, "NPC-11688@340"),
    C(484.8, "NPC-11755@154"), C(489.3, "NPC-11755@110"), C(494.0, "NPC-11622@55"),
    C(499.8, "MAPA"),
    C(503.8, "NPC-11622@532"), C(505.9, "NPC-11755@185"), C(508.0, "NPC-11072@100"),
    C(510.1, "NPC11559@15"), C(513.0, "NPC-6973@35"),
    C(515.4, "NPC-11549@5"), C(516.8, "NPC-10726@90"), C(518.4, "NPC-11688@20"), C(521.2, "NPC-11072@181"),
    C(524.5, "NPC-6973@82"), C(527.0, "NPC-11164@8", **ESC), C(530.2, "NPC-11164@300"), C(532.5, "NPC-11164@345"),
    C(534.9, "NPC-11073@160"), C(537.2, "NPC-11164@10", **ESC), C(540.5, "NPC11559@285"),
    C(544.3, "NPC-11755@120"), C(548.6, "NPC-6973@160"),
    C(550.1, "NPC-11688@330"), C(552.8, "NPC-6973@140"),
    C(555.8, "NPC-7705@25"), C(558.2, "NPC-11688@350"), C(560.6, "NPC-11755@200", **ESC),
], [
    data(c0 - P2 + 0.1, c0 + 4.6, "6 APRIL 1945", "KIKUSUI NO. 1"),
    frase(487.3, 489.2, "“Floating chrysanthemums.”"),
    numero(491.0, 499.6, 355, "kamikaze planes", topo="ABOUT"),
    mapa(499.75, 503.9, "piquetes", z0=1.04, z1=1.08),
    numero(560.6, CUT[5], 10, "mass attacks to come", dur=0.6),
], pre=P2))

# ---------------------------------------------------------------- 6 11 DE ABRIL — MISSOURI
c0 = INI[6]
BLOCOS.append(bloco(6, "11-abril", [
    C(c0 - P2, "NPC-11686@177"), C(566.0, "NPC-11686@80"),
    C(570.4, "NPC-11686@218"), C(574.7, "NPC-11705@62"), C(577.0, "NPC-11686@200"), C(578.9, "NPC11559@256"),
    C(581.1, "NPC-11162@443"), C(583.8, "NPC11559@331"),
    C(587.2, "NPC-11164@75", **ESC),
    C(591.0, "NPC-11164@32"), C(594.3, "NPC-11705@70"), C(598.0, "NPC-11164@45"),
    C(601.2, "NPC-11073@176"), C(602.9, "NPC-11164@12", **ESC), C(605.5, "NPC-11073@426"),
    C(608.1, "NPC-11073@411", **ESC),
    C(614.1, "NPC-11686@220"),
], [
    data(c0 - P2 + 0.1, c0 + 4.6, "11 APRIL 1945", "USS MISSOURI"),
    nome(587.5, 594.0, "Captain William M. Callaghan", "Commanding officer, USS Missouri"),
], pre=P2))

# ---------------------------------------------------------------- 7 12 DE ABRIL
c0 = INI[7]
BLOCOS.append(bloco(7, "12-abril", [
    C(c0 - P2, "NPC-11755@156"), C(621.1, "NPC-11622@536"),
    C(628.6, "NPC-7606@20"), C(630.4, "NPC-7606@35"), C(634.0, "NPC-7606@50"), C(637.0, "NPC-7606@60"),
    C(639.9, "NPC-11164@75", **ESC), C(641.8, "NPC-7606@25"), C(645.6, "NPC-7606@45", **ESC),
    C(651.5, "NPC-11164@14", **ESC),
    C(654.4, "ARTE"),
    C(660.3, "111-adc-9832@52", efeito="cinema"), C(663.5, "111-adc-9832@88", efeito="cinema"), C(666.0, "111-adc-9832@230", efeito="cinema"),
    C(672.6, "NPC-11212@462"), C(676.0, "NPC-11213@245"), C(679.2, "NPC-11742@392"),
], [
    data(c0 - P2 + 0.1, c0 + 9.0, "12 APRIL 1945", "USS MANNERT L. ABELE"),
    frase(639.9, 641.7, "Ohka — “cherry blossom.”"),
    frase(645.7, 651.3, "“Baka” — “idiot.”"),
    numero(651.6, 654.2, 84, "men of the Abele killed", dur=0.9),
    nome(654.6, 660.0, "Franklin D. Roosevelt", "Died 12 April 1945, Warm Springs, Georgia"),
    selo(660.5, 666.0, "BLACKOUT LIFTED", "12 APRIL 1945"),
    nome(672.9, 682.0, "Cameras Under Fire", "Subscribe: the war, as the men who were there filmed it"),
], pre=P2, musica=("tenso", {"bpm": 68, "seed": 4, "tom": 2})))

# ---------------------------------------------------------------- 8 16 DE ABRIL — LAFFEY
c0 = INI[8]
BLOCOS.append(bloco(8, "16-abril", [
    C(c0 - P2, "MAPA"),
    C(690.3, "NPC-11755@88"), C(693.4, "NPC-11755@187"),
    C(694.9, "NPC-11622@42", **ESC), C(699.7, "NPC-11072@132"), C(702.1, "NPC11559@52"), C(704.4, "NPC-11549@6"),
    C(705.9, "NPC-7705@25"), C(708.5, "NPC-7705@5"), C(710.9, "NPC-7705@44"), C(712.4, "NPC-6982@42"),
    C(714.7, "NPC-11164@10", **ESC),
    C(718.8, "NPC-11162@296"), C(722.5, "NPC-11162@308"),
    C(726.4, "NPC-11164@162"), C(730.8, "NPC-11162@142", **ESC),
    C(735.0, "NPC-7705@50"), C(736.7, "NPC-11683@152"), C(740.8, "NPC-11164@584"), C(744.5, "NPC-11073@427"),
], [
    mapa(c0 - P2, 690.4, "piquete1", z0=1.0, z1=1.1, foco=[960, 420]),
    data(c0 - P2 + 0.3, c0 + 5.5, "16 APRIL 1945", "USS LAFFEY"),
    numero(695.0, 699.6, 22, "Japanese aircraft in 80 minutes"),
    numero(714.8, 718.6, 32, "killed · 71 wounded"),
    frase(730.9, 735.0, "“I'll never abandon ship as long as a single gun will fire.”"),
], pre=P2))

# ---------------------------------------------------------------- 9 COMO A FROTA REAGIU
c0 = INI[9]; P3 = 0.8
BLOCOS.append(bloco(9, "frota", [
    C(c0 - P3, "NPC-11212@242"), C(752.8, "NPC-11549@168"), C(756.5, "NPC-10726@140"), C(760.2, "NPC-11688@22"),
    C(763.2, "NPC-11212@452"), C(766.8, "NPC-11212@478"),
    C(770.5, "NPC-8890@432"), C(772.5, "NPC-11622@456"),
    C(773.9, "NPC11559@55"), C(776.0, "NPC-11742@423"),
    C(778.7, "NPC-11742@24"), C(782.0, "NPC-11212@46"), C(785.5, "NPC-11162@156"),
    C(788.7, "NPC-11622@45"), C(791.1, "NPC-11622@251"),
    C(792.3, "NPC-11755@112"), C(797.0, "NPC-11212@465"), C(802.2, "NPC-11742@392"),
    C(805.9, "NPC-11705@28"), C(808.8, "428-npc-12323@105"),
], [
    data(795.6, 805.7, "NEARLY HALF: STOPPED BY FIGHTERS", "MORE THAN A THIRD: STOPPED BY THE GUNS"),
    numero(806.0, CUT[9], 6, "still hit a ship", topo="ONE IN", de=6, dur=0.01),
], pre=P3, musica=("epico", {"bpm": 60, "seed": 3, "tom": -2})))

# ---------------------------------------------------------------- 10 3 E 4 DE MAIO
c0 = INI[10]
BLOCOS.append(bloco(10, "maio", [
    C(c0 - P2, "NPC-11073@176"), C(816.0, "NPC-11162@97"),
    C(817.8, "NPC-11162@20"), C(819.8, "NPC-11073@246"), C(821.6, "NPC-11073@470"), C(824.0, "NPC-11164@33"),
    C(825.4, "NPC-11755@162"), C(830.4, "NPC-11688@342", **ESC),
    C(835.7, "NPC-6973@96"), C(837.8, "NPC-11688@24"),
    C(842.4, "NPC-11073@162"), C(846.5, "NPC-11073@428"),
    C(850.6, "NPC-11755@262"), C(853.8, "NPC-6973@162"), C(856.8, "NPC11559@18"),
    C(859.7, "NPC-6982@76"), C(861.0, "NPC-11162@297"), C(862.6, "NPC-6973@125"),
    C(865.3, "NPC-11164@16", **ESC), C(867.4, "NPC-6982@482"), C(870.5, "NPC-11073@32"),
    C(872.9, "NPC-7705@52"), C(877.1, "NPC11559@274"), C(879.3, "NPC11559@306"),
    C(881.4, "NPC-11073@396"), C(886.1, "NPC-11162@107"), C(888.2, "NPC-11073@222"), C(891.0, "NPC-11755@241"),
], [
    data(c0 - P2 + 0.1, c0 + 4.6, "3 – 4 MAY 1945", "KIKUSUI NO. 5"),
    numero(830.5, 835.6, 600, "American lives aboard ship", topo="ALMOST"),
    data(842.6, 850.4, "USS AARON WARD · USS LITTLE", "3 MAY 1945, AT SUNSET"),
    frase(879.4, 881.3, "“The ship that couldn't be licked.”"),
], pre=P2, musica=("tenso", {"bpm": 66, "seed": 9, "tom": -1})))

# ---------------------------------------------------------------- 11 11 DE MAIO — BUNKER HILL
c0 = INI[11]
BLOCOS.append(bloco(11, "bunker-hill", [
    C(c0 - P, "NPC-11073@62", **ESC),
    C(c0, "NPC-11073@64"), C(897.5, "NPC-11073@164"), C(900.5, "NPC-8890@330"),
    C(903.7, "NPC-11742@458"), C(907.4, "NPC-11742@22"), C(908.4, "NPC-8890@335"), C(909.4, "NPC-11212@256"),
    C(910.8, "111-adc-9832@186"), C(914.2, "NPC-11072@134"), C(917.4, "111-adc-9832@30"), C(920.0, "111-adc-9832@62"),
    C(923.1, "111-adc-9832@196"), C(926.8, "NPC-11213@14", **ESC), C(930.5, "111-adc-9832@100"),
    C(933.4, "428-npc-12309@40"),
    C(937.7, "428-npc-12309@62"), C(940.3, "428-npc-12309@100"), C(942.2, "NPC-15911@143"), C(943.8, "428-npc-12309@18"),
    C(945.7, "428-npc-12309@130"), C(949.9, "NPC-6982@22"),
    C(953.2, "428-npc-12309@190"), C(959.2, "428-npc-12309@210", **ESC),
    C(962.0, "428-npc-12309@176"), C(964.4, "428-npc-12309@440"), C(967.9, "428-npc-12309@462"),
    C(970.0, "NPC-11164@18", **ESC), C(972.1, "ARTE"), C(976.5, "428-npc-8914@60"), C(979.4, "428-npc-12309@480"),
    C(981.9, "NPC-15911@185"),
    C(987.5, "NPC-11164@47"), C(990.5, "NPC-11164@20", **ESC),
    C(993.8, "NPC-11073@178"), C(996.5, "NPC-11073@224"),
    C(999.4, "NPC-11073@430", **ESC), C(1003.7, "NPC-11073@412"),
    C(1008.5, "NPC-11549@224"), C(1014.6, "NPC-11549@66"), C(1015.8, "NPC-11213@122"), C(1018.3, "NPC-6305@112"),
    C(1023.5, "428-npc-12323@60"), C(1028.5, "428-npc-12323@102"), C(1032.0, "428-npc-12323@150"),
    C(1036.0, "428-npc-12323@164"), C(1040.6, "428-npc-12323@268"), C(1042.8, "428-npc-12323@306"),
    C(1044.7, "428-npc-12323@452"), C(1046.8, "428-npc-12323@492"), C(1050.5, "428-npc-12323@560"),
], [
    capitulo(c0, P, "CHAPTER FIVE", "Bunker Hill"),
    data(c0 + 0.1, c0 + 6.4, "11 MAY 1945", "USS BUNKER HILL"),
    nome(897.8, 903.4, "Vice Admiral Marc A. Mitscher", "Commander, Fast Carrier Task Force"),
    nome(914.4, 917.2, "Lt. Seizō Yasunori", "First pilot"),
    nome(927.0, 933.2, "Kiyoshi Ogawa", "Second pilot · age 22"),
    numero(959.3, 961.8, 14, "of Mitscher's staff killed", dur=0.8),
    numero(972.2, 976.4, 396, "men killed — U.S. Navy figure"),
    data(976.6, 981.7, "OTHER RECORDS", "372 · 373 · 389 · 392"),
    data(987.7, 993.6, "12 MAY 1945 · 12:03", "BURIAL AT SEA"),
    numero(999.5, 1003.6, 352, "men committed to the sea"),
    data(1008.7, 1015.6, "USS ENTERPRISE (CV-6)", "“THE BIG E”"),
    data(1023.6, 1028.3, "14 MAY 1945", "USS ENTERPRISE"),
], pre=P, musica=("solene", {"bpm": 58, "seed": 11, "tom": -3})))

# ---------------------------------------------------------------- 12 O PREÇO
c0 = INI[12]
BLOCOS.append(bloco(12, "preco", [
    C(c0 - P, "ARTE"),
    C(c0, "NPC-11164@482"), C(1057.2, "ARTE"),
    C(1067.4, "428-npc-12323@444"), C(1071.2, "NPC-11306@137"), C(1075.6, "NPC-11164@20", **ESC),
    C(1082.8, "NPC-10726@476"), C(1086.4, "NPC11559@264"), C(1088.1, "NPC-11742@116"), C(1089.2, "NPC-10726@492"),
    C(1095.8, "NPC-11072@102"), C(1101.6, "NPC-11705@29"), C(1103.6, "NPC-11622@252"), C(1106.0, "NPC-11164@76", **ESC),
], [
    capitulo(c0, P, "CHAPTER SIX", "The Price"),
    numero(1057.3, 1061.6, 36, "ships sunk", topo="ABOUT"),
    numero(1061.8, 1063.7, 350, "ships damaged", topo="MORE THAN", dur=0.8),
    numero(1063.9, 1067.3, 5000, "sailors killed", topo="NEARLY"),
], pre=P, musica=("solene", {"bpm": 54, "seed": 13, "tom": -5})))

# ---------------------------------------------------------------- 13 A HISTÓRIA DO FILME
c0 = INI[13]
BLOCOS.append(bloco(13, "o-filme", [
    C(c0 - P, "111-adc-9832@86", efeito="cinema"),
    C(c0, "NPC-10726@8"), C(1112.6, "428-npc-12309@42"), C(1115.6, "428-npc-12309@172"),
    C(1118.1, "111-adc-9832@54", efeito="cinema"), C(1123.1, "111-adc-9832@90", efeito="cinema"),
    C(1125.2, "111-adc-9832@232", efeito="cinema"), C(1131.2, "111-adc-9832@102", efeito="cinema"),
    C(1134.5, "428-npc-7844@494"), C(1137.5, "428-npc-5126@68"), C(1140.4, "428-npc-7844@544"),
    C(1143.3, "NPC-6305@28"), C(1145.4, "111-adc-9832@64", efeito="cinema"), C(1149.9, "428-npc-12323@108"),
    C(1151.8, "428-npc-12323@166", **ESC),
    C(1158.7, "NPC-11212@466"), C(1163.0, "NPC-11686@178"),
    C(1165.5, "428-npc-12323@352"), C(1168.8, "428-npc-12323@446"), C(1171.5, "111-adc-9832@194", efeito="cinema"),
    C(1173.9, "NPC-11306@118"), C(1177.3, "NPC-10726@428"),
    C(1180.5, "NPC-11213@166"), C(1182.5, "NPC-11549@70"), C(1184.4, "NPC-11705@30"), C(1185.9, "NPC-6973@102"),
    C(1189.0, "NPC-10726@42"), C(1193.3, "NPC-10726@16"), C(1195.9, "NPC-10726@26", **ESC),
    C(1200.4, "NPC-11688@42"), C(1203.5, "NPC-11622@176"), C(1205.1, "NPC-11622@534"), C(1206.6, "NPC-6982@287"),
    C(1208.1, "NPC11559@266"), C(1210.8, "NPC-10726@478"),
], [
    capitulo(c0, P, "CHAPTER SEVEN", "The Film America Saw"),
    selo(1112.8, 1118.0, "HELD BACK", "BUNKER HILL · MAY 1945"),
    data(1118.3, 1125.0, "27 JUNE 1945", "STORY RELEASED"),
    data(1125.4, 1134.3, "“THE FLEET THAT CAME TO STAY”", "U.S. NAVY · PARAMOUNT · 1945"),
    frase(1151.9, 1158.5, "“A shattering and dreadful record…”<br><small style='font-size:40px'>— TIME, 1945</small>"),
    data(1196.0, 1200.2, "U.S. NATIONAL ARCHIVES", "WHERE THE COLOR FILM IS KEPT"),
], pre=P, musica=("solene", {"bpm": 62, "seed": 17, "tom": 1})))

# ---------------------------------------------------------------- 14 TRECHO ORIGINAL (filme colorido quase sem narração)
c0, c1 = INI[14], CUT[14]; POS = 100.0
_orig = ["NPC-11213@52", "NPC-11213@63", "NPC-11213@166", "NPC-11213@246", "NPC-11705@28", "NPC-11705@162",
         "NPC-11549@68", "NPC-11549@146", "NPC-11688@322", "NPC-11688@44", "NPC-11755@186", "NPC-11755@233",
         "NPC-11622@36", "NPC-11622@251", "NPC11559@16", "NPC11559@52", "NPC-6982@40", "NPC-6982@76",
         "NPC-11742@164", "NPC-11162@8", "NPC-11073@164", "NPC-11073@176"]
_passo = (c1 - c0 + 1.0 + POS) / len(_orig)
BLOCOS.append(bloco(14, "trecho-original",
    [C(c0 - 1.0 + i * _passo, r, zoom=0.03) for i, r in enumerate(_orig)],
    [data(c0 - 0.9, c1 - 0.2, "U.S. NAVY FILM, 1945", "ORIGINAL COLOR"),
     selo(c1 + 0.3, c1 + 7.0, "ORIGINAL COLOR", "U.S. NAVY FILM, 1945")],
    pre=1.0, pos=POS, musica=("solene", {"bpm": 58, "seed": 19, "tom": 0, "atraso": 1.0 + c1 - c0, "ganho": 9})))

# ---------------------------------------------------------------- 15 FINAL HOJE
c0 = INI[15]
BLOCOS.append(bloco(15, "hoje", [
    C(c0 - P, "NPC-11073@426", **ESC),
    C(c0, "NPC-11686@178"), C(1222.0, "NPC-11686@217"), C(1224.8, "NPC-11686@201"), C(1229.8, "NPC-11686@81"),
    C(1234.3, "NPC-11164@76"), C(1240.8, "NPC-11073@428"),
    C(1248.5, "ARTE"),
    C(1249.7, "428-npc-12309@462"), C(1253.5, "428-npc-8914@100"),
    C(1257.2, "ARTE"),
    C(1265.4, "NPC-11073@430"), C(1267.9, "NPC-11073@414", **ESC),
    C(1272.96, "ARTE"),
    C(1279.5, "NPC-11213@356", **ESC), C(1286.9, "ARTE"),
    C(1290.8, "NPC-11073@412"), C(1292.7, "NPC-11164@22", **ESC), C(1294.8, "NPC-11073@426"),
    C(1296.7, "428-npc-12309@44"), C(1300.5, "NPC-11072@181"), C(1302.4, "NPC-11306@120"),
    C(1304.5, "428-npc-7844@496"), C(1306.0, "NPC-10726@430"), C(1308.4, "NPC-11213@358", **ESC),
], [
    capitulo(c0, P, "CHAPTER EIGHT", "Still There"),
    data(c0 + 0.2, c0 + 5.6, "USS MISSOURI", "PEARL HARBOR · TODAY"),
    data(1234.5, 1240.6, "APRIL 2025", "80 YEARS LATER"),
    frase(1248.6, 1249.6, "And the letter."),
    nome(1250.0, 1256.9, "Robert Schock", "Sailor, USS Bunker Hill"),
    data(1259.8, 1265.2, "A NAME TAG · PHOTOGRAPHS", "A LETTER"),
    nome(1268.2, 1272.7, "Dax Berg", "Grandson of Robert Schock"),
    nome(1273.2, 1279.3, "Kiyoshi Ogawa", "Second pilot, USS Bunker Hill attack"),
    data(1279.7, 1286.7, "27 MARCH 2001", "SAN FRANCISCO"),
    numero(1287.0, 1290.7, 56, "years later"),
], pre=P, musica=("solene", {"bpm": 60, "seed": 23, "tom": -2})))

# ---------------------------------------------------------------- 16 CTA FINAL + tela final
c0, c1 = INI[16], CUT[16]; FIM = 18.0
BLOCOS.append(bloco(16, "final", [
    C(c0, "NPC-10726@477"), C(1314.0, "NPC11559@275"), C(1316.5, "NPC-11164@585"), C(1318.2, "NPC-11073@428"),
    C(c1 + 0.2, "NPC-11073@245", **ESC),
], [
    {"tipo": "cartela", "ini": c1 + 0.3, "fim": c1 + FIM, "titulo": "CAMERAS UNDER FIRE", "faixa": "THE WAR, AS THEY FILMED IT",
     "canal": "THANK YOU FOR WATCHING", "fadeIn": 0.8, "fadeOut": 1.0},
], pos=FIM, musica=("solene", {"bpm": 60, "seed": 29, "tom": -2, "atraso": c1 - c0, "ganho": 8})))
