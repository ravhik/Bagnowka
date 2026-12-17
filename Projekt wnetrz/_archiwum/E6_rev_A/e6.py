# -*- coding: utf-8 -*-
"""E6 — koncepcja ogrodu: model (geometria stref, nawierzchnie, mała architektura, rośliny, nawadnianie 8 sekcji,
oświetlenie, nowe położenie sond PC) + kontrole automatyczne (PBC, sondy S-01, kolizje K12, strefy placu zabaw,
olśnienie, przepływy nawadniania). Układ osi 1/A [mm]; ±0,00 = 154,00 m n.p.m. (PB Z01).
Źródła: PB Z01/A01 (tarasy P153,98, teren P153,53, zjazd, chodnik — transformacja PZT → osie, błąd < 0,1 m),
szkic inwestora (image.png / ogrod.png), PW IS S-01 (site.py), rev2 E-TEREN, brief Q32–Q37, decyzje 2026-12-10."""
import math
import random

import numpy as np
from shapely.geometry import Polygon, Point, box, LineString, MultiPolygon
from shapely.ops import unary_union

import src

ZERO = 154.00
PLOT_PTS = src.SITE["PLOT"]                    # NW, NE, SE, SW
PLOT = Polygon(PLOT_PTS)
NW, NE, SE, SW = PLOT_PTS


def xW(y):
    return NW[0] + (y - NW[1]) * (SW[0] - NW[0]) / (SW[1] - NW[1])


def xE(y):
    return NE[0] + (y - NE[1]) * (SE[0] - NE[0]) / (SE[1] - NE[1])


def yS(x):
    return SW[1] + (x - SW[0]) * (SE[1] - SW[1]) / (SE[0] - SW[0])


YN = NW[1]
# ---------------------------------------------------------------- budynek (lica zewn. wg PB A01)
BLD_PTS = [(-420, 380), (8040, 380), (8040, -4440), (13430, -4440), (13430, -3330), (18200, -3330), (18200, -17900),
           (8830, -17900), (8830, -13790), (2130, -13790), (2130, -9870), (-420, -9870)]
BLD = Polygon(BLD_PTS)
OPENINGS = [  # id, p0, p1, rodzaj
    ("DG1", (480, 380), (5980, 380), "brama garażowa 5,50"), ("Dz1", (10158, -4440), (11192, -4440), "drzwi wejściowe"),
    ("O5", (10105, -17900), (12861, -17900), "HS salon 2,76"), ("O4", (14260, -17900), (16160, -17900), "okno/drzwi sypialni 1,90"),
    ("O6", (5820, -13790), (8820, -13790), "HS jadalnia 3,00"), ("O7", (3340, -13790), (4340, -13790), "drzwi kuchni 1,00"),
    ("O1", (2130, -10120), (2130, -11820), "okno FIX kuchni"), ("O2", (-420, -2060), (-420, -4080), "okno garażu"),
    ("O3", (18200, -8330), (18200, -9170), "okno 1.05 (mleczne)"), ("O8", (18200, -11840), (18200, -12640), "okno 1.06"),
    ("O3", (18200, -4770), (18200, -5670), "okno 1.04"), ("O3", (12630, -4440), (13400, -4440), "okno 1.03"),
    ("O4", (14600, -3330), (15700, -3330), "okno 1.04")]

# ---------------------------------------------------------------- rzędne
LEVELS = [  # (x, y, P [m n.p.m.], opis)
    (10675, -3640, 153.98, "podest wejściowy = próg Dz1 (bez progu)"), (10675, 6900, 153.45, "furtka"),
    (3200, 1100, 153.96, "przed bramą garażu (próg DG1 −0,04)"), (3200, 6900, 153.45, "brama wjazdowa"),
    (5400, -15000, 153.98, "taras (−0,02 wg PB)"), (11300, -19400, 153.98, "taras salonu"),
    (-1300, -12600, 153.98, "taras — strefa wypoczynkowa"), (11300, -22300, 153.53, "trawnik przy stopniach (−0,47)"),
    (4000, -20400, 153.53, "trawnik przy tarasie"), (8750, -31000, 153.40, "trawnik przy granicy płd."),
    (-1800, -28800, 153.45, "plac zabaw"), (19600, -27400, 153.42, "warzywnik"), (19200, -9000, 153.55, "ścieżka wsch."),
    (-920, -4000, 153.55, "ścieżka zach."), (16000, 2600, 153.50, "trawnik frontowy")]

# ---------------------------------------------------------------- nawierzchnie i strefy
FENCE_IN = 150
GATE = (900, 5400)                       # brama przesuwna 4,50, skrzydło odjeżdża na zachód
WICKET = (10175, 11175)                  # furtka 1,00
DRIVE = box(300, 380, 6200, YN - FENCE_IN)
PASS = box(-1420, 380, 300, 1500)        # przejście z podjazdu na ścieżkę zach.
ZG = box(-1700, 1500, 300, 6700)         # zabudowa gospodarcza: śmietnik + drewutnia, dach zielony
FPATH = box(9975, -2840, 11375, YN - FENCE_IN)
LAND = box(8040, -4440, 13430, -2840)
WPATH = box(-1420, -9070, -420, 380)
EPATH_N = box(13430, -2830, 19700, -1830)
EPATH_E = box(18700, -18900, 19700, -1830)
T_WEST = box(-2600, -17000, 2130, -9870)
T_DIN = box(0, -18900, 8830, -13790)
T_SAL = box(8830, -20900, 13700, -17900)
TERR = unary_union([T_WEST, T_DIN, T_SAL]).difference(BLD)
STEPS = {"S1": (box(9230, -21700, 13330, -20900), "S"), "S2": (box(2800, -19700, 5200, -18900), "S"),
         "S3": (box(-1420, -9870, -420, -9070), "N")}
TUB = box(-2450, -16500, -150, -14200)
TUB_DECK = box(-2600, -17000, 250, -13850)
PERGOLA = box(2500, -17990, 8830, -13790)
PERG_POSTS = [(2600, -17890), (5715, -17890)]
TABLE = box(4300, -16600, 6700, -15600)
GRILL = box(6000, -18900, 8400, -18250)
SHED = box(19850, -13900, 21850, -11500)
PLAY = box(-4800, -31800, 1200, -25800)
VEG = box(16600, yS(16600), xE(-26456), -26456).intersection(PLOT)
GREENH = box(18250, -31950, 22200, -29700)
RAISED = [box(16900, -29100, 18100, -26700), box(18600, -29100, 19800, -26700), box(20300, -29100, 21500, -26700)]
COMPOST = box(16900, -31950, 17900, -29700)
BIKES = [(8400, -3550), (9000, -3550), (9600, -3550)]
SZ_TANK = box(18800 - 1600, 3600 - 1400, 18800 + 1600, 3600 + 1400)
ZD_C, ZD_R = (-2900, -19300), 1100
CRATES = box(*src.SITE["CRATES"])
WATER_X = src.SITE["WATER_X"]

# rabaty
R1 = box(xW(-9870) + 750, -17000, -2600, -9870)
R1N = box(xW(0) + 750, -9070, -1420, 380)
R1F = box(xW(4000) + 750, 1500, -1850, 6150)
R1S = box(xW(-20000) + 750, -25800, -2600, -17000)
R2 = box(1200, -31700, 16400, -30300)
R3 = unary_union([box(20900, -11400, xE(-6000) - 750, -1830), box(20900, -26300, xE(-20000) - 750, -14000)])
R4 = box(13700, -19500, 18200, -17900)
R5 = unary_union([box(6200, 380, 9975, YN - FENCE_IN), box(8040, -2840, 9975, 380)])
R6A = box(11375, 6100, xE(6500) - 300, YN - FENCE_IN)
R6B = box(11375, -1830, 12300, 6100)
BEDS = {"R1": R1, "R1N": R1N, "R1F": R1F, "R1S": R1S, "R2": R2, "R3": R3, "R4": R4, "R5": R5, "R6A": R6A, "R6B": R6B}

# żywopłoty (oś pasa 0,6 m, 0,45 od granicy)
HEDGES = {
    "ZW": LineString([(xW(6550) + 450, 6550), (xW(-31950) + 450, -31950)]),
    "ZS": LineString([(xW(-31950) + 450, yS(-4500) + 450), (16400, yS(16400) + 450)]),
    "ZE1": LineString([(xE(6550) - 450, 6550), (xE(-11400) - 450, -11400)]),
    "ZE2": LineString([(xE(-14000) - 450, -14000), (xE(-26300) - 450, -26300)]),
    "ZF": LineString([(xW(6550) + 450, 6550), (-1850, 6550)]),
}
HEDGE_W = 600

# ---------------------------------------------------------------- sondy PC (S-01) — nowe położenie
PROBES_OLD = dict(src.SITE["SONDY"])
PROBES = {"SG1": (3250, -22250), "SG2": (9250, -27750), "SG3": (15000, -22000)}   # = probe_search()
SOL_IN_OLD, SOL_IN = src.SITE["SOL_IN"], (1400, -9880)
COLL_OLD, COLL = src.SITE["COLL"], (1400, -22000)
BRINE = [[PROBES["SG3"], (9250, -22000), (3250, -22000), COLL], [PROBES["SG2"], (9250, -22000)], [PROBES["SG1"], (3250, -22000)], [COLL, SOL_IN]]
BRINE_OLD = [[PROBES_OLD["SG1"], (1800, -21500), COLL_OLD], [PROBES_OLD["SG2"], (10000, -21500), COLL_OLD],
             [PROBES_OLD["SG3"], (17800, -21500), (10000, -21500)], [COLL_OLD, SOL_IN_OLD]]
NAW_OLD, NAW = src.SITE["NAW"], (-3400, -21200)
RAIN_N_OLD = [(-1200, 1200), (-1200, -18200), (-1800, -18200)]
RAIN_N = [(-1200, 1200), (-1200, -13200), (700, -13200), (700, -18700)]   # omija jacuzzi od wsch., łączy się z RAIN_S
RAIN_S = [(18250, -13300), (18250, -18700), (8650, -18700), (2300, -18700), (-1800, -18700)]
GARDEN_LINES = [[(2200, -10800), (-2750, -10800), (-2750, -9700)], [(2200, -10800), (2200, -19300), (8200, -19300)],
                [(2200, -10800), (-2400, -10800), (-2400, 2600), (5200, 2600)]]
ZO_OLD3 = (-3200, -11500)
ZO = {"ZO1": (5200, 2600), "ZO2": (8200, -19300), "ZO3": (-2750, -9700), "ZO4": (18350, -29400)}
SEWER = [(11900, -4280), (12300, -3300), (12300, 3600), (17200, 3600)]
JAC_ISO = (2130, -12600)      # rozłącznik jacuzzi IP65 na ścianie kuchni, h 1,2 (≥ 2,0 m od wanny; strefa 2 = 1,5 m)
EPTS = [("JAC", JAC_ISO, "rozłącznik jacuzzi IP65 h 1,2 + kabel do wanny (RCD 30 mA typ A)"), ("GN-T1", (8830, -17300), "gniazdo IP44 h 0,4 — pergola / grill"),
        ("GN-SZK", (18300, -29550), "gniazdo IP55 w szklarni (wentylator, mata grzewcza)"), ("ROB", (17600, -19900), "stacja robota koszącego"),
        ("ŚW2", (13650, -20800), "gniazdo świąteczne IP55 w obrzeżu tarasu salonu"), ("BW", (1200, 6890), "napęd bramy przesuwnej + fotokomórki"),
        ("FT/VD", (9875, 7270), "słupek furtki: zamek FT-Z, wideodomofon, wrzutnik LIST"), ("ZK/FO", (-4910, 6970), "złącze OSD i wejście światłowodu w słupku narożnym"),
        ("SZ", (18800, 3600), "sonda poziomu szamba"), ("DZ-P", ZD_C, "pompa i pływak w zbiorniku deszczówki"), ("NAW", NAW, "8 elektrozaworów 24 V AC"),
        ("GRUNT", (6000, -24000), "czujnik wilgotności gruntu")]

# ---------------------------------------------------------------- rośliny
# kod: (łacina, polska, warstwa, wielkość przy sadzeniu, H docelowa [m], szer. [m], rozstaw [m], woda gruntowa, strefa USDA, uwagi, rgb)
PLANTS = {
    "D1": ("Betula utilis 'Doorenbos'", "brzoza himalajska 'Doorenbos'", "drzewa", "wielopniowa 300–350 cm, balot", 11.0, 5.0, 5.0,
           "dobrze (gleby wilgotne)", "5 (−29 °C)", "biała kora — oświetlenie OG3; bariera korzeniowa przy zbiornikach i rurach", (168, 198, 140)),
    "D2": ("Amelanchier lamarckii", "świdośliwa Lamarcka", "drzewa", "wielopniowa 250–300 cm, balot", 6.0, 4.5, 4.0,
           "dobrze", "4 (−34 °C)", "owoce jadalne (dzieci), jesienią czerwona", (182, 170, 120)),
    "K1": ("Thuja occidentalis 'Smaragd'", "żywotnik zachodni 'Smaragd'", "kolumny iglaste", "160–180 cm, balot", 4.5, 1.2, 1.2,
           "bardzo dobrze", "3 (−40 °C)", "kolumny przy ogrodzeniu frontowym (szkic); z dala od placu zabaw", (70, 112, 72)),
    "Z1": ("Carpinus betulus", "grab pospolity — żywopłot formowany", "żywopłoty", "150–175 cm, 3 szt./mb", 2.0, 0.6, 0.33,
           "dobrze", "4 (−34 °C)", "zasychające liście zostają zimą (osłona całoroczna)", (88, 128, 70)),
    "KR1": ("Hydrangea paniculata 'Limelight'", "hortensja bukietowa 'Limelight'", "krzewy", "C10, 60–80 cm", 1.8, 1.5, 1.2,
            "dobrze", "4 (−34 °C)", "kwitnie VII–IX, cięcie III", (196, 214, 170)),
    "KR2": ("Hydrangea arborescens 'Annabelle'", "hortensja krzewiasta 'Annabelle'", "krzewy", "C5, 40–60 cm", 1.2, 1.2, 1.0,
            "dobrze", "3 (−40 °C)", "przed oknem sypialni (osłona)", (214, 224, 196)),
    "T1": ("Calamagrostis × acutiflora 'Karl Foerster'", "trzcinnik ostrokwiatowy", "trawy", "C3", 1.5, 0.5, 0.5,
           "dobrze", "4 (−34 °C)", "pionowy rytm, cięcie III", (206, 190, 140)),
    "T2": ("Miscanthus sinensis 'Gracillimus'", "miskant chiński 'Gracillimus'", "trawy", "C5", 1.7, 1.0, 1.0,
           "dobrze", "5 (−29 °C)", "osłona latem i jesienią", (184, 178, 132)),
    "T3": ("Pennisetum alopecuroides 'Hameln'", "rozplenica japońska 'Hameln'", "trawy", "C2", 0.6, 0.6, 0.5,
           "średnio (bez zastoisk)", "5 (−29 °C)", "", (200, 186, 150)),
    "T4": ("Molinia caerulea 'Moorhexe'", "trzęślica modra 'Moorhexe'", "trawy", "C2", 0.7, 0.4, 0.45,
           "bardzo dobrze (mokre)", "4 (−34 °C)", "nad zbiornikiem i skrzynkami (płytkie korzenie)", (176, 170, 120)),
    "T5": ("Deschampsia cespitosa 'Goldtau'", "śmiałek darniowy 'Goldtau'", "trawy", "C2", 0.6, 0.5, 0.45,
           "bardzo dobrze", "4 (−34 °C)", "", (190, 182, 128)),
    "B1": ("Nepeta × faassenii 'Walker's Low'", "kocimiętka Faassena", "byliny", "P11 / C2", 0.6, 0.6, 0.5,
           "średnio", "4 (−34 °C)", "kwitnie V–IX", (160, 156, 204)),
    "B2": ("Salvia nemorosa 'Caradonna'", "szałwia omszona 'Caradonna'", "byliny", "P11", 0.5, 0.4, 0.4,
           "średnio", "4 (−34 °C)", "", (130, 110, 180)),
    "B3": ("Geranium 'Rozanne'", "bodziszek 'Rozanne'", "byliny", "P11", 0.5, 0.6, 0.5, "dobrze", "5 (−29 °C)", "", (150, 160, 210)),
    "B5": ("Hosta 'Halcyon'", "funkia 'Halcyon'", "byliny", "C2", 0.4, 0.7, 0.6, "dobrze", "3 (−40 °C)", "w cieniu brzóz", (150, 180, 170)),
    "B6": ("Alchemilla mollis", "przywrotnik miękki", "byliny", "P11", 0.4, 0.5, 0.4, "dobrze", "4 (−34 °C)", "obrzeża rabat", (196, 206, 130)),
    "O1": ("Vaccinium corymbosum 'Bluecrop'", "borówka wysoka", "owocowe", "C3", 1.5, 1.2, 0.8, "w skrzyni (kwaśne podłoże)", "5 (−29 °C)",
           "dla dzieci", (120, 140, 170)),
    "O2": ("Rubus idaeus 'Polka'", "malina jesienna 'Polka'", "owocowe", "P11", 1.5, 0.5, 0.5, "dobrze", "4 (−34 °C)", "dla dzieci", (170, 110, 110)),
}
TREES = [("D1", (-3550, -13000), "B1"), ("D1", (-3550, -16300), "B2"), ("D1", (4200, -30000), "B3"), ("D1", (12900, -30000), "B4"),
         ("D2", (8100, 3800), "A1"), ("D2", (20800, -17500), "A2")]
THUJA = [(12200 + 1200 * i, 6650) for i in range(9)]
# nasadzenia w rabatach: (rabata, kod, geometria (Polygon lub LineString), rozstaw)
EXCL_TREE = unary_union([Point(p).buffer(1000) for _, p, _ in TREES])


def _drifts():
    d = []
    d.append(("R1", "T1", LineString([(-4400, -10100), (-4400, -16800)]), 500))
    d.append(("R1", "B5", unary_union([Point(p).buffer(1100) for c, p, _ in TREES if p[0] < 0]).intersection(R1), 600))
    d.append(("R1", "T3", box(-3950, -16800, -2750, -9950).difference(EXCL_TREE.buffer(150)), 500))
    d.append(("R1N", "T2", LineString([(-4300, -8700), (-4300, 0)]), 1000))
    d.append(("R1N", "KR1", LineString([(-2500, -7500), (-2500, -1500)]), 3000))
    d.append(("R1N", "B3", box(-3700, -8800, -1650, 200).difference(unary_union([Point(-2500, y).buffer(800) for y in (-7500, -4500, -1500)])), 500))
    d.append(("R1F", "T2", LineString([(-4300, 2000), (-4300, 5700)]), 1200))
    d.append(("R1F", "B6", box(-3650, 1700, -2050, 5900), 450))
    d.append(("R1S", "T4", box(-4500, -21600, -2750, -17200).difference(Point(*ZD_C).buffer(ZD_R + 300)).difference(Point(*NAW).buffer(500)), 450))
    d.append(("R1S", "T5", box(-4500, -25600, -2750, -21700).difference(Point(*NAW).buffer(500)), 450))
    d.append(("R2", "T2", LineString([(1800, -31250), (16000, -31250)]), 1000))
    d.append(("R2", "B1", box(1500, -30900, 16100, -30450), 500))
    d.append(("R3", "T1", unary_union([LineString([(21350, -2100), (21350, -11200)]), LineString([(21350, -14300), (21350, -26000)])]), 500))
    d.append(("R4", "KR2", LineString([(14300, -18450), (17700, -18450)]), 1700))
    d.append(("R4", "T5", box(13850, -19400, 18050, -18950), 450))
    d.append(("R5", "T1", box(6400, 4900, 7300, 7050), 500))
    d.append(("R5", "B2", box(6400, 600, 7500, 4700).difference(EXCL_TREE), 400))
    d.append(("R5", "T3", box(7600, 600, 9800, 7050).difference(EXCL_TREE), 500))
    d.append(("R5", "B6", box(8200, -2700, 9800, 400), 400))
    d.append(("R6A", "B6", box(11500, 6200, 21900, 6350), 400))
    d.append(("R6B", "B1", box(11550, -1700, 12150, 2200), 500))
    d.append(("R6B", "T3", box(11550, 2300, 12150, 6000), 500))
    d.append(("VEG", "O1", LineString([(20900, -27100), (20900, -28700)]), 800))
    d.append(("VEG", "O2", LineString([(16800, -26800), (16800, -29300)]), 500))
    return d


def tri_grid(poly, s, seed=1):
    """Punkty siatki trójkątnej w wielokącie (rozstaw s)."""
    if poly.is_empty:
        return []
    x0, y0, x1, y1 = poly.bounds
    pts, row, y = [], 0, y0 + s / 2
    while y < y1:
        x = x0 + s / 2 + (s / 2 if row % 2 else 0)
        while x < x1:
            if poly.contains(Point(x, y)):
                pts.append((x, y))
            x += s
        y += s * 0.866
        row += 1
    return pts


def line_pts(ls, s):
    out = []
    geoms = [ls] if ls.geom_type == "LineString" else list(ls.geoms)
    for g in geoms:
        n = max(1, int(g.length // s))
        for i in range(n + 1):
            p = g.interpolate(min(g.length, i * s + (g.length - n * s) / 2))
            out.append((p.x, p.y))
    return out


def plantings():
    """Lista egzemplarzy: (kod, xy, rabata)."""
    out = [(c, p, "drzewa") for c, p, _ in TREES] + [("K1", p, "R6A") for p in THUJA]
    for bed, code, g, s in _drifts():
        pts = line_pts(g, s) if g.geom_type in ("LineString", "MultiLineString") else tri_grid(g, s)
        out += [(code, p, bed) for p in pts]
    return out


def hedge_len():
    return {k: v.length for k, v in HEDGES.items()}


# ---------------------------------------------------------------- oświetlenie (2700 K, korekta OG1–OG3 i EL z rev2)
def _aim(lamp, tree):
    return math.degrees(math.atan2(tree[1] - lamp[1], tree[0] - lamp[0]))


def _uplight(code, tree):
    hx, hy = 9000, -14000                                       # środek budynku → lampa po stronie domu, świeci od domu
    a = math.atan2(tree[1] - hy, tree[0] - hx)
    lamp = (tree[0] - 700 * math.cos(a), tree[1] - 700 * math.sin(a))
    return lamp, math.degrees(a)


LIGHTS = []
for i, p in enumerate([(9750, 5500), (9750, 2000), (9750, -1500), (6450, 5500), (6450, 2000), (-1950, 900)], 1):
    LIGHTS.append(dict(id=f"OG1.{i}", grp="OG1", kind="słupek LED h 0,6, optyka asymetryczna, ULOR 0 %", xy=p, h=600, lm=300, W=5, ip="IP65",
                       circ="RG-Q42", note="dojście / podjazd, 2700 K"))
for i, (p, h, why) in enumerate([((9950, -4440), 2000, "przy Dz1 (lewa)"), ((11400, -4440), 2000, "przy Dz1 (prawa)"),
                                 ((250, 380), 2400, "brama garażu (zach.)"), ((6200, 380), 2400, "brama garażu (wsch.)"),
                                 ((2130, -13250), 2000, "strefa wypoczynkowa (ściana kuchni)"), ((13560, -17900), 2200, "taras salonu (między O5 i O4)")], 1):
    LIGHTS.append(dict(id=f"EL{i}", grp="EL", kind="kinkiet elewacyjny, światło tylko w dół", xy=p, h=h, lm=400, W=6, ip="IP54", circ="RG-Q42", note=why))
for i, p in enumerate([(-3300, -10500), (-3300, -13300), (14600, -18800), (17000, -18800), (7000, 6200), (9000, 1500), (11850, 4800), (11850, 700)], 1):
    LIGHTS.append(dict(id=f"OG2.{i}", grp="OG2", kind="reflektor na szpilce 24 V, 36°, osłona", xy=p, h=0, lm=200, W=3, ip="IP67", circ="RG-Q12",
                       note="trawy przy tarasie / froncie"))
for code, p, tid in TREES:
    lamp, az = _uplight(code, p)
    LIGHTS.append(dict(id=f"OG3.{len([l for l in LIGHTS if l['grp'] == 'OG3']) + 1}", grp="OG3",
                       kind="najazdowy reflektor gruntowy 24°, kratka plaster miodu, osłona", xy=lamp, h=0, lm=500, W=7, ip="IP67",
                       circ="RG-Q12", note=f"iluminacja {tid} ({PLANTS[code][1]})", aim_az=az, aim_el=78.0, beam=24.0, tree=p))
LED_LINES = [  # id, odcinki (linie nosków stopni / belek), lm/m
    ("OG2.S1", [((9230, -20900 - k * 400), (13330, -20900 - k * 400)) for k in range(2)] + [((9230, -21700), (13330, -21700))], 150),
    ("OG2.S2", [((2800, -18900 - k * 400), (5200, -18900 - k * 400)) for k in range(2)] + [((2800, -19700), (5200, -19700))], 150),
    ("OG2.S3", [((-1420, -9870 + k * 400), (-420, -9870 + k * 400)) for k in range(3)], 150),
    ("PG1", [((2600, -14400), (8700, -14400)), ((2600, -17400), (8700, -17400))], 600),
]
VIEWERS = [  # punkty widza (oko 1,6 m): okna domu i działki sąsiednie (okno parteru 1,6 m i piętra 4,5 m, 4 m za granicą)
    ("salon O5", (11480, -17600), 1600), ("jadalnia O6", (7320, -13500), 1600), ("kuchnia O1", (2430, -10970), 1600),
    ("sypialnia O4", (15210, -17600), 1600), ("sąsiad zach.", (xW(-13000) - 4000, -13000), 1600), ("sąsiad zach. piętro", (xW(-13000) - 4000, -13000), 4500),
    ("sąsiad płd.", (8000, yS(8000) - 4000), 1600), ("sąsiad płd. piętro", (8000, yS(8000) - 4000), 4500),
    ("sąsiad wsch.", (xE(-15000) + 4000, -15000), 1600), ("sąsiad wsch. piętro", (xE(-15000) + 4000, -15000), 4500)]

# ---------------------------------------------------------------- nawadnianie (NAW, 8 sekcji 24 V AC, deszczówka ZD + dolewka DOL)
PUMP_M3H = 3.6       # DZ-P przyjęta wydajność przy 3 bar (do potwierdzenia doborem pompy)
Q_ROTOR = 12.0       # mm/h (opad zraszaczy rotacyjnych / turbinowych)
Q_DRIP_M2 = 17.0     # l/h/m² (linia kroplująca 2,3 l/h co 0,33 m, rzędy co 0,4 m)
Q_DRIP_M = 7.0       # l/h/mb żywopłotu
Q_TREE = 60.0        # l/h na drzewo (2 × bubbler 30 l/h)


# ---------------------------------------------------------------- powierzchnie
def surfaces():
    hard = {
        "podjazd i przejście (płyty betonowe 60 × 30, grafit)": unary_union([DRIVE, PASS]).intersection(PLOT),
        "dojście i podest wejściowy (płyty 60 × 60, jasnoszare)": unary_union([FPATH, LAND]).intersection(PLOT).difference(BLD),
        "tarasy i stopnie (gres 2 cm 60 × 120 na wspornikach, siedziska dąb termo)": unary_union([TERR] + [g for g, _ in STEPS.values()]).difference(BLD),
        "ścieżki żwirowe w obrzeżu stalowym (zach., warzywnik)": unary_union([WPATH, VEG.difference(unary_union(RAISED + [GREENH, COMPOST]))]),
        "ścieżka wsch. z płyt w trawniku (70 % płyt)": unary_union([EPATH_N, EPATH_E]),
        "opaska żwirowa 0,5 m": BLD.buffer(500, join_style=2).difference(BLD).difference(
            unary_union([TERR, DRIVE, PASS, FPATH, LAND, WPATH, EPATH_N, EPATH_E, ZG] + [g for g, _ in STEPS.values()])),
        "plac zabaw — kora placowa 30 cm": PLAY,
        "zabudowa gospodarcza ZG (dach zielony)": ZG, "domek narzędziowy": SHED, "szklarnia": GREENH, "kompostownik": COMPOST,
    }
    hedges = unary_union([h.buffer(HEDGE_W / 2, cap_style=2) for h in HEDGES.values()]).intersection(PLOT).difference(
        unary_union(list(hard.values()) + [BLD]))
    beds = unary_union(list(BEDS.values()) + RAISED).difference(unary_union(list(hard.values()) + [BLD, hedges]))
    occupied = unary_union(list(hard.values()) + [BLD, beds, hedges])
    lawn = PLOT.difference(occupied)
    lawn = unary_union([g for g in (lawn.geoms if lawn.geom_type == "MultiPolygon" else [lawn]) if g.area > 2e5])
    return hard, beds, hedges, lawn


def pbc_balance():
    hard, beds, hedges, lawn = surfaces()
    A = PLOT.area / 1e6
    rows = [("budynek (obrys ścian zewn.)", BLD.area / 1e6, "nie")]
    for k, g in hard.items():
        a = g.area / 1e6
        if "70 %" in k:
            rows.append((k, a * 0.7, "nie (płyty)"))
            rows.append(("  — trawnik między płytami", a * 0.3, "tak"))
        else:
            rows.append((k, a, "nie"))
    rows += [("rabaty i skrzynie warzywne", beds.area / 1e6, "tak"), ("żywopłoty", hedges.area / 1e6, "tak"), ("trawniki", lawn.area / 1e6, "tak")]
    pbc = sum(a for _, a, t in rows if t == "tak")
    tot = sum(a for _, a, _ in rows)
    return rows, A, pbc, tot


# ---------------------------------------------------------------- kontrole
def probe_check():
    """Kryteria PW IS S-01: rozstaw ≥ 8 m, od budynku ≥ 4 m, od granic ≥ 4 m, od zbiorników ≥ 3 m; strefa r = 4 m bez
    fundamentów (pergola, jacuzzi, ZG, domek, szklarnia, urządzenia placu zabaw), drzew i narożników 6 × 6."""
    zd = Point(*ZD_C).buffer(ZD_R)
    obst = {"budynek": (BLD, 4000), "granica działki": (PLOT.exterior, 4000), "zbiornik ZD": (zd, 3000), "skrzynki RZ": (CRATES, 3000),
            "zbiornik szczelny": (SZ_TANK, 3000), "plac zabaw 6 × 6": (PLAY, 4000), "warzywnik 6 × 6": (VEG, 4000),
            "jacuzzi (płyta)": (TUB, 4000), "stopy pergoli": (unary_union([Point(p).buffer(250) for p in PERG_POSTS]), 4000),
            "domek narzędziowy": (SHED, 4000), "ZG": (ZG, 4000), "drzewa (pień)": (unary_union([Point(p).buffer(150) for _, p, _ in TREES]), 4000),
            "taras / stopnie (bez fundamentów — odstęp roboczy)": (unary_union([TERR] + [g for g, _ in STEPS.values()]), 1500)}
    rows = []
    for k, xy in PROBES.items():
        p = Point(xy)
        for nm, (g, dmin) in obst.items():
            d = p.distance(g)
            rows.append((k, nm, d / 1000, dmin / 1000, d >= dmin - 1))
    ks = list(PROBES)
    pairs = []
    for i in range(3):
        for j in range(i + 1, 3):
            d = math.dist(PROBES[ks[i]], PROBES[ks[j]])
            pairs.append((f"{ks[i]}–{ks[j]}", d / 1000, d >= 8000))
    return rows, pairs


def probe_search(step=250):
    """Przegląd siatki: wszystkie pozycje spełniające kryteria; najlepsza trójka (min. suma odległości do wejścia SOL_IN)."""
    zd = Point(*ZD_C).buffer(ZD_R)
    hard = [(BLD, 4000), (PLOT.exterior, 4000), (zd, 3000), (CRATES, 3000), (PLAY, 4000), (VEG, 4000), (TUB, 4000), (SHED, 4000),
            (unary_union([Point(p).buffer(250) for p in PERG_POSTS]), 4000), (ZG, 4000),
            (unary_union([TERR] + [g for g, _ in STEPS.values()]), 1500)]
    cand = []
    for x in range(-2000, 19001, step):
        for y in range(-30000, -18000, step):
            p = Point(x, y)
            if PLOT.contains(p) and not TERR.contains(p) and all(p.distance(g) >= d - 1e-6 for g, d in hard):
                cand.append((x, y))
    C = np.array(cand, float)
    E = np.array(SOL_IN, float)
    dE = np.hypot(*(C - E).T)
    D = np.hypot(C[:, None, 0] - C[None, :, 0], C[:, None, 1] - C[None, :, 1])
    ok = D >= 8000
    best = (1e18,)
    for i in range(len(C)):
        js = np.where(ok[i])[0]
        for j in js[js > i]:
            ks = np.where(ok[i] & ok[j])[0]
            ks = ks[ks > j]
            if len(ks):
                k = ks[np.argmin(dE[ks])]
                s = dE[i] + dE[j] + dE[k]
                if s < best[0]:
                    best = (s, cand[i], cand[j], cand[k])
    return len(cand), best


def trench_len(paths):
    segs = []
    for p in paths:
        segs += [LineString([a, b]) for a, b in zip(p[:-1], p[1:])]
    return unary_union(segs).length / 1000


def k12_check():
    """Kolizje K12: drzewa ↔ rury i zbiorniki, drewutnia ↔ przyłącze wody, plac zabaw ↔ skrzynki, jacuzzi ↔ ZD i rury."""
    nets = {"przyłącze wody (x = −3,5)": LineString([(WATER_X, YN), (WATER_X, -8900), (-340, -8900)]),
            "solanka (nowa trasa)": unary_union([LineString(p) for p in BRINE]),
            "kanalizacja deszczowa": unary_union([LineString(RAIN_N), LineString(RAIN_S)]),
            "kanalizacja sanitarna": LineString(SEWER), "linia ogrodowa": unary_union([LineString(p) for p in GARDEN_LINES]),
            "zbiornik ZD": Point(*ZD_C).buffer(ZD_R), "skrzynki RZ": CRATES, "zbiornik szczelny": SZ_TANK}
    rows = []
    for code, p, tid in TREES:
        for nm, g in nets.items():
            d = Point(p).distance(g) / 1000
            if d < 4.0:
                act = "OK" if d >= 3.0 else ("bariera korzeniowa 0,6 m po stronie sieci" if d >= 1.5 else "PRZENIEŚĆ")
                rows.append((f"{tid} {PLANTS[code][1]}", nm, d, act))
    def add(a, an, b, bn, dmin, act_ok, act_bad):
        d = a.distance(b) / 1000
        rows.append((an, bn, d, act_ok if d >= dmin else act_bad))
    add(ZG, "ZG (drewutnia + śmietnik)", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 1.0, "OK (≥ 1,0 m, stopy punktowe)", "PRZENIEŚĆ")
    add(PLAY, "plac zabaw", CRATES, "skrzynki RZ", 1.5, "OK", "PRZENIEŚĆ")
    add(TUB, "jacuzzi (płyta)", nets["zbiornik ZD"], "zbiornik ZD", 1.5, "OK (najpierw ZD, potem płyta)", "PRZENIEŚĆ")
    add(TUB, "jacuzzi (płyta)", nets["kanalizacja deszczowa"], "kanalizacja deszczowa (po zmianie trasy)", 0.8, "OK", "KOLIZJA")
    add(TUB, "jacuzzi (płyta)", nets["solanka (nowa trasa)"], "solanka", 1.0, "OK", "KOLIZJA")
    add(Point(JAC_ISO), "rozłącznik jacuzzi", TUB, "wanna (strefa 2 = 1,5 m, PN-HD 60364-7-702)", 2.0, "OK (≥ 2,0 m)", "PRZENIEŚĆ")
    add(unary_union([Point(p).buffer(200) for p in PERG_POSTS]), "stopy pergoli", nets["kanalizacja deszczowa"], "kanalizacja deszczowa", 0.5, "OK", "KOLIZJA")
    add(unary_union([Point(p).buffer(200) for p in PERG_POSTS]), "stopy pergoli", nets["solanka (nowa trasa)"], "solanka", 0.7, "OK", "KOLIZJA")
    add(SHED, "domek narzędziowy", nets["kanalizacja deszczowa"], "kanalizacja deszczowa", 0.5, "OK", "KOLIZJA")
    add(GREENH, "szklarnia (cokół)", nets["zbiornik szczelny"], "zbiornik szczelny", 3.0, "OK", "KOLIZJA")
    d_sol_ogr = nets["solanka (nowa trasa)"].distance(LineString(GARDEN_LINES[1])) / 1000
    rows.append(("solanka (pień x = 1,4)", "linia ogrodowa x = 2,2", d_sol_ogr, "OK (≥ 0,7 m)" if d_sol_ogr >= 0.7 else "IZOLACJA"))
    d_rs = LineString(RAIN_N).distance(LineString([COLL, SOL_IN])) / 1000
    rows.append(("kanalizacja deszczowa x = 0,7", "solanka (pień x = 1,4)", d_rs, "OK (≥ 0,7 m)" if d_rs >= 0.7 else "ODSUNĄĆ"))
    return rows


EQUIP = [  # plac zabaw: (nazwa, obrys urządzenia, strefa bezpieczeństwa EN 1176)
    ("wieża h podestu 1,0 m z daszkiem + ścianka wspinaczkowa", box(-3300, -28500, -2100, -27300), box(-4800, -30000, -600, -25800)),
    ("zjeżdżalnia 2,2 m (wybieg 1,0 m)", box(-3000, -30700, -2400, -28500), box(-4500, -31700, -900, -28500)),
    ("piaskownica 150 × 150 z pokrywą-siedziskiem", box(-400, -27600, 1100, -26100), box(-400, -27600, 1100, -26100)),
]


def play_check():
    rows = []
    for nm, g, z in EQUIP:
        rows.append((nm, z.within(PLAY.buffer(1)), z.area / 1e6))
    ov = []
    for i in range(len(EQUIP)):
        for j in range(i + 1, len(EQUIP)):
            a, b = EQUIP[i], EQUIP[j]
            if a[1].intersects(b[1]) and a[0] != b[0]:
                continue
            o = a[2].intersection(b[1]).area + b[2].intersection(a[1]).area
            if o > 1 and not (i == 0 and j == 1):
                ov.append((a[0], b[0], o / 1e6))
    return rows, ov


def glare_check():
    rows = []
    for l in LIGHTS:
        if l["grp"] != "OG3":
            continue
        az, el, half = math.radians(l["aim_az"]), math.radians(l["aim_el"]), l["beam"] / 2
        ax = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
        worst = (999, "")
        for nm, v, h in VIEWERS:
            d = (v[0] - l["xy"][0], v[1] - l["xy"][1], h)
            n = math.sqrt(sum(c * c for c in d))
            ang = math.degrees(math.acos(max(-1, min(1, sum(a * b / n for a, b in zip(ax, d))))))
            m = ang - half
            if m < worst[0]:
                worst = (m, nm)
        rows.append((l["id"], l["note"], worst[1], worst[0], worst[0] >= 15.0))
    bnd = []
    for l in LIGHTS:
        d = PLOT.exterior.distance(Point(l["xy"])) / 1000
        bnd.append((l["id"], d))
    return rows, bnd


def irrigation():
    hard, beds, hedges, lawn = surfaces()
    L = lawn
    south = L.intersection(box(-6000, -33000, 8750, -17500))
    southe = L.intersection(box(8750, -33000, 23000, -17500))
    north = L.difference(box(-6000, -33000, 23000, -17500))
    bed_a = lambda *ks: sum(BEDS[k].difference(BLD).area for k in ks) / 1e6
    hl = hedge_len()
    veg_a = sum(r.area for r in RAISED) / 1e6 + GREENH.area / 1e6 * 0.5
    secs = [
        ("S1", "trawnik płd.-zach. (zraszacze turbinowe)", south.area / 1e6, "m²", south.area / 1e6 * Q_ROTOR),
        ("S2", "trawnik płd.-wsch. (zraszacze turbinowe)", southe.area / 1e6, "m²", southe.area / 1e6 * Q_ROTOR),
        ("S3", "trawnik frontowy i pas wsch. (zraszacze wynurzalne)", north.area / 1e6, "m²", north.area / 1e6 * Q_ROTOR),
        ("S4", "żywopłot zach. + front zach. + rabaty R1 (linia kroplująca)", bed_a("R1", "R1N", "R1F", "R1S") + (hl["ZW"] + hl["ZF"]) / 1000 * 0.6, "m²",
         bed_a("R1", "R1N", "R1F", "R1S") * Q_DRIP_M2 + (hl["ZW"] + hl["ZF"]) / 1000 * Q_DRIP_M),
        ("S5", "żywopłoty płd. i wsch. + rabaty R2, R3 (linia kroplująca)", bed_a("R2", "R3") + (hl["ZS"] + hl["ZE1"] + hl["ZE2"]) / 1000 * 0.6, "m²",
         bed_a("R2", "R3") * Q_DRIP_M2 + (hl["ZS"] + hl["ZE1"] + hl["ZE2"]) / 1000 * Q_DRIP_M),
        ("S6", "rabaty frontowe R5, R6, kolumny K1, rabata sypialni R4 (kroplująca)", bed_a("R4", "R5", "R6A", "R6B"), "m²",
         bed_a("R4", "R5", "R6A", "R6B") * Q_DRIP_M2),
        ("S7", "drzewa — 6 szt. (2 × bubbler 30 l/h, pierścień kroplujący)", 6, "szt.", 6 * Q_TREE),
        ("S8", "warzywnik: 3 skrzynie + szklarnia (kroplująca, osobny harmonogram)", veg_a, "m²", veg_a * Q_DRIP_M2),
    ]
    return [(s, d, a, u, q / 1000, q / 1000 <= PUMP_M3H * 0.85) for s, d, a, u, q in secs]


def water_balance():
    hard, beds, hedges, lawn = surfaces()
    day = lawn.area / 1e6 * 4.0 + beds.area / 1e6 * 3.0 + hedges.area / 1e6 * 3.0      # l/d w upale (4 / 3 mm)
    return day / 1000, 6.0 / (day / 1000)


# ---------------------------------------------------------------- elementy (numery na planie E6-01)
ELEMENTS = [  # nr, opis, wymiary, materiał/uwagi, punkt odniesienia (xy)
    (1, "Podjazd do garażu, spadek do bramy 7,3 %", "5,9 × 7,0 m", "płyty betonowe 60 × 30 grafit, fuga 3 mm, podbudowa 40 cm", (3250, 3500)),
    (2, "Brama przesuwna (BW), skrzydło odjeżdża na zach.", "4,50 m", "aluminium czarne, wypełnienie pełne jak ogrodzenie, napęd + fotokomórki", (3150, YN - 400)),
    (3, "Furtka ze słupkiem: wideodomofon, wrzutnik, numer", "1,00 m", "jak ogrodzenie; zamek elektromagnetyczny FT-Z", (10675, YN - 400)),
    (4, "Dojście do wejścia, spadek 4,5 % (bez stopni)", "1,40 × 10,2 m", "płyty 60 × 60 jasnoszare, obrzeża ukryte", (10675, 2000)),
    (5, "Podest wejściowy na poziomie progu (bez progu)", "5,4 × 1,6 m", "jak dojście; odwodnienie liniowe przy drzwiach", (12200, -3640)),
    (6, "Zabudowa gospodarcza ZG: śmietnik (5 pojemników) + drewutnia 5 mp", "2,0 × 5,2 m, h 2,2", "stal czarna + lamele modrzew, dach zielony (sedum)", (-700, 4100)),
    (7, "Stojak na 3 rowery (codzienne); 5 rowerów w garażu na hakach (ściana zach.)", "1,8 × 1,6 m", "stal czarna", (9000, -3550)),
    (8, "Ogrodzenie frontowe pełne h 1,60, słupki z bloczków grafit co 2,4 m", "28 m", "lamele aluminiowe czarne, bez prześwitów", (16500, YN - 250)),
    (9, "Ogrodzenie panelowe 3D h 1,53 (boki, tył), przejścia dla jeży 12 × 12 cm", "ok. 107 m", "stal ocynk. malowana RAL 9005", (xE(-7000) - 150, -7000)),
    (10, "Strefa wypoczynkowa: narożnik, fotele, stół z paleniskiem gazowym", "4,7 × 3,9 m", "taras gres; meble aluminium + tkanina outdoor", (-1000, -11300)),
    (11, "Jacuzzi 5-os. zagłębione 45 cm w tarasie (wejście z siedziska)", "2,2 × 2,2 m", "płyta żelbet 20 cm na gruncie P153,53, obudowa dąb termo", (-1300, -15350)),
    (12, "Jadalnia letnia: stół 240 × 100 na 8 osób", "6,3 × 4,2 m", "pod pergolą; wyjście z kuchni O7 i jadalni O6", (5500, -16100)),
    (13, "Pergola bioklimatyczna z lamelami obrotowymi i LED (PG1)", "6,3 × 4,2 m, h 2,60", "aluminium RAL 7016; mocowana do ścian płn. i wsch., 2 słupy", (8300, -14300)),
    (14, "Stanowisko grilla z blatem i szafką na butlę", "2,4 × 0,65 m", "stal nierdzewna + spiek; poza pergolą", (7200, -18575)),
    (15, "Taras salonu ze stopniami-siedziskami", "4,9 × 3,0 m", "gres 60 × 120; obrzeże-siedzisko h 0,45 z dębu termo", (11300, -19400)),
    (16, "Stopnie 3 × 15 / 40 cm z LED pod noskiem (S1, S2, S3)", "4,1 / 2,4 / 1,0 m", "bloki betonowe okładane gresem, LED 24 V IP67", (11300, -21300)),
    (17, "Ścieżka wsch. z płyt w trawniku (dojazd taczką, robot)", "1,0 m", "płyty 60 × 40 co 0,7 m, trawnik w szczelinach", (19200, -9000)),
    (18, "Ścieżka zach. przy garażu", "1,0 m", "żwir płukany 8–16 w obrzeżu stalowym", (-920, -4500)),
    (19, "Plac zabaw 6 × 6: wieża + zjeżdżalnia + ścianka, piaskownica", "6,0 × 6,0 m", "kora placowa 30 cm (wys. upadku ≤ 1,0 m), obrzeże gumowe", (-1800, -29300)),
    (20, "Warzywnik: 3 skrzynie podwyższone h 0,6, maliny, borówki", "6,0 × 6,0 m", "skrzynie stal corten / modrzew 120 × 240", (19200, -27900)),
    (21, "Szklarnia przy ogrodzeniu płd. (kalenica E–W)", "4,0 × 2,25 m", "aluminium + szkło hartowane 4 mm, cokół betonowy", (20200, -30800)),
    (22, "Kompostownik 3-komorowy", "1,0 × 2,25 m", "modrzew, dno z siatki", (17400, -30800)),
    (23, "Domek narzędziowy (narzędzia, ziemia, akcesoria robota)", "2,0 × 2,4 m", "drewno malowane grafit, płyta fundamentowa 10 cm", (20850, -12700)),
    (24, "Trawnik z rolki (mieszanka sportowo-rekreacyjna), robot koszący", "—", "stacja ROB przy tarasie sypialni", (8750, -24500)),
    (25, "Żywopłot grabowy formowany h 1,8–2,0", "3 szt./mb", "osłona od zach. (strefa wypoczynkowa), wsch. i płd.", (xW(-5000) + 450, -5000)),
    (26, "Rabaty bylinowo-trawiaste, ściółka: kora sosnowa / grys", "—", "linia kroplująca", (-3300, -6000)),
    (27, "Wyspa frontowa ze świdośliwą wielopniową", "3,8 × 6,8 m", "trawy + szałwia + przywrotnik", (6800, 2200)),
    (28, "Zbiornik deszczówki ZD 6 m³ + skrzynki rozsączające (PW IS)", "Ø 2,2 m", "właz w rabacie; trawy o płytkich korzeniach", (ZD_C[0], ZD_C[1])),
    (29, "Zbiornik szczelny 10 m³ (PW IS), właz Ø 600 w trawniku", "3,2 × 2,8 m", "dojazd wozu z ulicy (wąż przez furtkę, 9 m)", (18800, 3600)),
    (30, "Sondy PC SG1–SG3 — nowe położenie, strefy r = 4 m", "3 × 100 m", "bez fundamentów, drzew i wykopów w strefie (E6-03)", (8750, -27000)),
    (31, "Kolumny iglaste wzdłuż ogrodzenia frontowego (szkic inwestora)", "9 szt.", "żywotnik 'Smaragd' co 1,2 m", (16500, 6650)),
    (32, "Opaska żwirowa przy budynku", "0,5 m", "grys 16–32 na geowłókninie", (18450, -7000)),
]
SECTIONS = [("A", (11300, -17400), (11300, -22200)), ("B", (-2700, -15350), (500, -15350))]


def summary():
    rows, A, pbc, tot = pbc_balance()
    pr, pp = probe_check()
    k12 = k12_check()
    pl, ov = play_check()
    gl, bnd = glare_check()
    irr = irrigation()
    old_len, new_len = trench_len(BRINE_OLD), trench_len(BRINE)
    n_c, best = probe_search()
    return dict(pbc=(rows, A, pbc, tot), probes=(pr, pp), k12=k12, play=(pl, ov), glare=(gl, bnd), irr=irr,
                trench=(old_len, new_len), search=(n_c, best), water=water_balance())


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    s = summary()
    rows, A, pbc, tot = s["pbc"]
    print(f"działka {A:.1f} m², suma pozycji {tot:.1f}, PBC {pbc:.1f} m² = {pbc / A * 100:.1f} %")
    for r in rows:
        print(f"   {r[0]:70s} {r[1]:7.1f} {r[2]}")
    pr, pp = s["probes"]
    print("sondy:", [r for r in pr if not r[4]] or "wszystkie kryteria OK", pp)
    print("przegląd siatki:", s["search"][0], "pozycji; najlepsza trójka", s["search"][1][1:])
    print("rowy solanki: stare", round(s["trench"][0], 1), "m, nowe", round(s["trench"][1], 1), "m")
    for r in s["k12"]:
        print("K12", r)
    print("plac zabaw:", s["play"])
    for r in s["glare"][0]:
        print("olśnienie", r)
    print("min. odl. opraw od granicy:", min(s["glare"][1], key=lambda r: r[1]))
    for r in s["irr"]:
        print("nawadnianie", r)
    print("woda: doba upału %.2f m³, ZD 6 m³ wystarcza na %.1f dnia" % s["water"])
    from collections import Counter
    c = Counter(p[0] for p in plantings())
    print("rośliny:", dict(c), "żywopłot mb", {k: round(v / 1000, 1) for k, v in hedge_len().items()})
