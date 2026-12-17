# -*- coding: utf-8 -*-
"""E6 — koncepcja ogrodu: model (geometria stref, nawierzchnie, mała architektura, rośliny, nawadnianie 8 sekcji,
oświetlenie, nowe położenie sond PC) + kontrole automatyczne (PBC, sondy S-01, kolizje K12, strefy placu zabaw,
olśnienie, przepływy nawadniania). Układ osi 1/A [mm]; ±0,00 = 154,00 m n.p.m. (PB Z01).
Rev. B (2026-12-11) wg szkicu inwestora: tarasik 1,5 m przy salonie i sypialni, taras główny przy jadalni (kanapa przy HS,
stół przed kuchnią, jacuzzi dmuchane Ø 2,0, grill na zach. końcu), pergola nad stołem, jacuzzi i częścią grilla; chodnik wzdłuż garażu;
od wsch. tylko opaska, trawnik i rabata; bez ścieżek do szklarni i placu zabaw; rabaty wzdłuż ogrodzeń, bez żywopłotów formowanych.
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
    (7000, -18700, 153.98, "taras główny (−0,02 wg PB)"), (15400, -18700, 153.98, "tarasik przy sypialni"),
    (-1400, -11300, 153.98, "taras przy kuchni"), (11500, -20800, 153.53, "trawnik przy stopniach (−0,47)"),
    (2000, -20500, 153.53, "trawnik przy tarasie"), (8750, -31000, 153.40, "trawnik przy granicy płd."),
    (-1800, -28800, 153.45, "plac zabaw"), (19600, -27400, 153.42, "warzywnik"), (20000, -9000, 153.50, "trawnik wsch."),
    (-920, -4000, 153.55, "chodnik wzdłuż garażu"), (16000, 2600, 153.50, "trawnik frontowy"), (-3400, 3700, 153.47, "miejsce postojowe")]

# ---------------------------------------------------------------- nawierzchnie i strefy
FENCE_IN = 150
GATE = (900, 5400)                       # brama przesuwna 4,50, skrzydło odjeżdża na zachód
WICKET = (10175, 11175)                  # furtka 1,00
ISLAND = box(7200, 3300, 9975, YN - FENCE_IN)
DRIVE = unary_union([box(300, 380, 7200, YN - FENCE_IN), box(7200, 380, 9975, 3300)])     # podjazd + plac przed garażem (szkic)
ZG = box(-1700, 1500, 300, 6700)         # zabudowa gospodarcza: śmietnik + drewutnia + narzędzia, dach zielony
YARD = box(-4950, 380, 300, 6650).difference(ZG)                                             # utwardzenie płn.-zach. + miejsce dla gości
GUEST = box(-4700, 1200, -2200, 6200)
PASS = box(-1420, 380, 300, 1500)
FPATH = box(9975, -2840, 11375, YN - FENCE_IN)
LAND = box(8040, -4440, 13430, -2840)
WPATH = box(-1420, -9070, -420, 380)     # chodnik wzdłuż garażu (płyty)
T_STRIP = box(-2400, -13790, 2130, -9870)          # przy kuchni — przedłużenie tarasu na zach. (wejście z chodnika)
T_MAIN = box(-2400, -19400, 8830, -13790)          # taras główny: grill — jacuzzi — stół — kanapa
T_BAND = box(8830, -19400, 18200, -17900)          # tarasik 1,5 m przy salonie i sypialni
TERR = unary_union([T_STRIP, T_MAIN, T_BAND]).difference(BLD)
STEPS = {"S1": (box(10100, -20200, 12900, -19400), "S"), "S2": (box(3000, -20200, 5400, -19400), "S"),
         "S3": (box(-1420, -9870, -420, -9070), "N")}
TUB_C, TUB_R = (200, -16200), 1000                 # jacuzzi dmuchane Ø 2,0 (na tarasie, bez fundamentu)
TUB = Point(*TUB_C).buffer(TUB_R)
TUB_FIELD = box(-900, -17300, 1300, -15100)        # pole wzmocnione pod jacuzzi (płyta 12 cm, wsporniki co 30 cm)
PERGOLA = box(-2000, -17300, 5900, -13790)
PERG_POSTS = [(-1900, -13890), (-1900, -17200), (2900, -17200), (5800, -17200)]   # ≥ 0,5 m od RAIN_N i linii ogrodowej
TABLE = box(2800, -16600, 5200, -15600)
GRILL = box(-2400, -16600, -1700, -14600)          # blat grilla wzdłuż zach. krawędzi, grill przodem na wsch.
HERBS = box(-2300, -12700, -1300, -10700)          # donica z ziołami przy kuchni (szkic: zielone wcięcie)
SOFA = box(7950, -16800, 8800, -14600)
ARMCH = [box(6000, -15550, 6750, -14800), box(6000, -16750, 6750, -16000)]
COFFEE = box(6950, -16100, 7650, -15300)
BAND_SEATS = [(box(9000, -19250, 9700, -18550), (9350, -18200)), (box(16500, -19250, 17200, -18550), (16850, -18200))]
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

# rabaty wzdłuż ogrodzeń (szkic) + front
RW = box(xW(380) + 150, -25800, xW(-25800) + 1650, 380)
RS = box(1200, yS(8000) + 150, 16600, yS(8000) + 1650)
RE = box(xE(-10000) - 1650, -26300, xE(-10000) - 150, 6000)
RF1 = box(12500, 6000, xE(6500) - 150, YN - FENCE_IN)
RF2 = box(11375, -2840, 12500, 6000)
RISL = ISLAND
RISL2 = box(8040, -2840, 9975, 380)
BEDS = {"RW": RW, "RS": RS, "RE": RE, "RF1": RF1, "RF2": RF2, "RISL": RISL, "RISL2": RISL2}
HEDGES = {}
HEDGE_W = 600

# ---------------------------------------------------------------- sondy PC (S-01) — nowe położenie
PROBES_OLD = dict(src.SITE["SONDY"])
PROBES = {"SG1": (1750, -21500), "SG2": (7500, -27250), "SG3": (13750, -22000)}   # = probe_search() (rev. B)
SOL_IN_OLD, SOL_IN = src.SITE["SOL_IN"], (1400, -9880)
COLL_OLD, COLL = src.SITE["COLL"], (1400, -22000)
BRINE = [[PROBES["SG3"], (7500, -22000), COLL], [PROBES["SG2"], (7500, -22000)], [PROBES["SG1"], (1750, -22000)], [COLL, SOL_IN]]
BRINE_OLD = [[PROBES_OLD["SG1"], (1800, -21500), COLL_OLD], [PROBES_OLD["SG2"], (10000, -21500), COLL_OLD],
             [PROBES_OLD["SG3"], (17800, -21500), (10000, -21500)], [COLL_OLD, SOL_IN_OLD]]
NAW_OLD, NAW = src.SITE["NAW"], (-3400, -21200)
RAIN_N_OLD = [(-1200, 1200), (-1200, -18200), (-1800, -18200)]
RAIN_N = RAIN_N_OLD          # jacuzzi dmuchane bez fundamentu — trasa PW IS bez zmian
RAIN_S = [(18250, -13300), (18250, -18700), (8650, -18700), (2300, -18700), (-1800, -18700)]
GARDEN_LINES = [[(2200, -10800), (-3200, -10800), (-3200, -11500)], [(2200, -10800), (2200, -19300), (8200, -19300)],
                [(2200, -10800), (-2400, -10800), (-2400, 2600), (5200, 2600)]]
ZO_OLD3 = (-3200, -11500)
ZO = {"ZO1": (5200, 2600), "ZO2": (8200, -19700), "ZO3": (-3200, -11500), "ZO4": (18350, -29400)}
SEWER = [(11900, -4280), (12300, -3300), (12300, 3600), (17200, 3600)]
GN_JAC = (2130, -11400)      # gniazdo 230 V 16 A IP44 z klapką dla jacuzzi dmuchanego (osobny obwód, RCD 30 mA typ A)
EPTS = [("GN-JAC", GN_JAC, "gniazdo jacuzzi 16 A IP44 h 0,6, osobny obwód, RCD 30 mA typ A — poza strefą 1 (≥ 2 m od brzegu)"),
        ("GN-T1", (8830, -15100), "gniazdo IP44 h 0,4 przy kanapie (lampa, ładowanie)"), ("GN-T2", (2130, -13300), "gniazdo IP44 h 1,1 przy grillu (rożen, oświetlenie)"),
        ("GN-SZK", (18300, -29550), "gniazdo IP55 w szklarni (wentylator, mata grzewcza)"), ("ROB", (-2600, -6000), "stacja robota przy chodniku, gniazdo IP55 na ścianie garażu"),
        ("ŚW2", (13600, -19400), "gniazdo świąteczne IP55 w obrzeżu tarasiku"), ("BW", (1200, 6890), "napęd bramy przesuwnej + fotokomórki"),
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
    "K1": ("Thuja occidentalis 'Smaragd'", "żywotnik zachodni 'Smaragd'", "kolumny iglaste", "160–180 cm, balot", 4.5, 1.2, 1.5,
           "bardzo dobrze", "3 (−40 °C)", "rząd wzdłuż dojścia (szkic); z dala od placu zabaw", (70, 112, 72)),
    "D3": ("Carpinus betulus 'Frans Fontaine'", "grab pospolity kolumnowy 'Frans Fontaine'", "drzewa kolumnowe", "Pa 250–300 cm, balot", 8.0, 2.0, 3.5,
           "dobrze", "4 (−34 °C)", "rząd wzdłuż ogrodzenia zach. (szkic) — osłona tarasu od zach.; system korzeni sercowy", (110, 150, 86)),
    "KR1": ("Hydrangea paniculata 'Limelight'", "hortensja bukietowa 'Limelight'", "krzewy", "C10, 60–80 cm", 1.8, 1.5, 1.2,
            "dobrze", "4 (−34 °C)", "kwitnie VII–IX, cięcie III", (196, 214, 170)),
    "KR2": ("Hydrangea arborescens 'Annabelle'", "hortensja krzewiasta 'Annabelle'", "krzewy", "C5, 40–60 cm", 1.2, 1.2, 1.0,
            "dobrze", "3 (−40 °C)", "rabata wsch. (półcień)", (214, 224, 196)),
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
    "B5": ("Hosta 'Halcyon'", "funkia 'Halcyon'", "byliny", "C2", 0.4, 0.7, 0.6, "dobrze", "3 (−40 °C)", "cień przy garażu", (150, 180, 170)),
    "B6": ("Alchemilla mollis", "przywrotnik miękki", "byliny", "P11", 0.4, 0.5, 0.4, "dobrze", "4 (−34 °C)", "obrzeża rabat", (196, 206, 130)),
    "O1": ("Vaccinium corymbosum 'Bluecrop'", "borówka wysoka", "owocowe", "C3", 1.5, 1.2, 0.8, "w skrzyni (kwaśne podłoże)", "5 (−29 °C)",
           "dla dzieci", (120, 140, 170)),
    "O2": ("Rubus idaeus 'Polka'", "malina jesienna 'Polka'", "owocowe", "P11", 1.5, 0.5, 0.5, "dobrze", "4 (−34 °C)", "dla dzieci", (170, 110, 110)),
}
TREES = [("D3", (-5000, -2000), "G1"), ("D3", (-5000, -5600), "G2"), ("D3", (-4600, -12400), "G3"), ("D3", (-4600, -14800), "G4"),
         ("D3", (-4600, -17200), "G5"), ("D1", (5200, -30900), "B1"), ("D1", (13600, -30900), "B2"), ("D1", (19500, -23800), "B3"),
         ("D2", (8600, 5300), "A1")]
THUJA = [(12000, 5500 - 1500 * i) for i in range(6)]
EXCL_TREE = unary_union([Point(p).buffer(900) for _, p, _ in TREES])


def _drifts():
    d = []
    d.append(("RW", "T1", LineString([(-5000, 0), (-5000, -25500)]), 500))
    d.append(("RW", "B3", box(-4450, -8900, -3950, 200).difference(EXCL_TREE), 500))
    d.append(("RW", "T2", box(-4450, -18000, -3950, -9200).difference(EXCL_TREE), 1000))
    d.append(("RW", "T4", box(-4450, -25600, -3950, -18300).difference(Point(*NAW).buffer(500)), 450))
    d.append(("RS", "T2", LineString([(1600, -32050), (16200, -32050)]), 1000))
    d.append(("RS", "B1", box(1500, -31600, 16300, -31100).difference(EXCL_TREE), 500))
    d.append(("RS", "B2", box(1500, -31000, 16300, -30600).difference(EXCL_TREE), 450))
    d.append(("RE", "T1", LineString([(xE(-10000) - 450, 5800), (xE(-10000) - 450, -26100)]), 500))
    d.append(("RE", "KR2", LineString([(xE(-10000) - 1150, 4500), (xE(-10000) - 1150, -25000)]), 3000))
    d.append(("RE", "B3", box(xE(-10000) - 1550, -25800, xE(-10000) - 900, 5600).difference(
        unary_union([Point(xE(-10000) - 1150, 4500 - 3000 * k).buffer(700) for k in range(11)])), 500))
    d.append(("RF1", "KR1", LineString([(13300, 6650), (21300, 6650)]), 2000))
    d.append(("RF1", "B6", box(12700, 6050, 21800, 6200), 400))
    d.append(("RF2", "B6", box(11500, -2700, 11650, 5900), 400))
    d.append(("RF2", "T3", box(12200, -2700, 12400, 5900), 500))
    d.append(("RISL", "T1", box(7350, 3450, 8000, 7050), 500))
    d.append(("RISL", "B2", box(9100, 3450, 9850, 7050).difference(EXCL_TREE), 400))
    d.append(("RISL", "T3", box(8000, 3450, 9100, 4300).difference(EXCL_TREE), 500))
    d.append(("RISL2", "B5", box(8200, -2700, 9100, 250), 600))
    d.append(("RISL2", "B6", box(9200, -2700, 9850, 250), 400))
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
    out = [(c, p, "drzewa") for c, p, _ in TREES] + [("K1", p, "RF2") for p in THUJA]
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
for i, p in enumerate([(11750, 5300), (11750, 2000), (11750, -1300), (7450, 6400), (7450, 3700), (-1750, -1000)], 1):
    LIGHTS.append(dict(id=f"OG1.{i}", grp="OG1", kind="słupek LED h 0,6, optyka asymetryczna, ULOR 0 %", xy=p, h=600, lm=300, W=5, ip="IP65",
                       circ="RG-Q42", note="dojście / podjazd / chodnik przy garażu, 2700 K"))
for i, (p, h, why) in enumerate([((9950, -4440), 2000, "przy Dz1 (lewa)"), ((11400, -4440), 2000, "przy Dz1 (prawa)"),
                                 ((250, 380), 2400, "brama garażu (zach.)"), ((6200, 380), 2400, "brama garażu (wsch.)"),
                                 ((2130, -12600), 2000, "taras przy kuchni (ściana zach. kuchni)"), ((13560, -17900), 2200, "tarasik (między O5 i O4)")], 1):
    LIGHTS.append(dict(id=f"EL{i}", grp="EL", kind="kinkiet elewacyjny, światło tylko w dół", xy=p, h=h, lm=400, W=6, ip="IP54", circ="RG-Q42", note=why))
for i, p in enumerate([(-4000, -12200), (-4000, -15500), (8000, 6600), (9500, 4600), (15000, 6300), (19000, 6300), (21000, -8000), (21000, -15000)], 1):
    LIGHTS.append(dict(id=f"OG2.{i}", grp="OG2", kind="reflektor na szpilce 24 V, 36°, osłona", xy=p, h=0, lm=200, W=3, ip="IP67", circ="RG-Q12",
                       note="trawy i krzewy przy tarasie / froncie / rabacie wsch."))
for code, p, tid in [t for t in TREES if t[2] in ("G3", "G4", "G5", "B1", "B2", "A1")]:
    lamp, az = _uplight(code, p)
    LIGHTS.append(dict(id=f"OG3.{len([l for l in LIGHTS if l['grp'] == 'OG3']) + 1}", grp="OG3",
                       kind="najazdowy reflektor gruntowy 24°, kratka plaster miodu, osłona", xy=lamp, h=0, lm=500, W=7, ip="IP67",
                       circ="RG-Q12", note=f"iluminacja {tid} ({PLANTS[code][1]})", aim_az=az, aim_el=78.0, beam=24.0, tree=p))
LED_LINES = [  # id, odcinki (linie nosków stopni / belek), lm/m
    ("OG2.S1", [((10100, -19400 - k * 400), (12900, -19400 - k * 400)) for k in range(2)] + [((10100, -20200), (12900, -20200))], 150),
    ("OG2.S2", [((3000, -19400 - k * 400), (5400, -19400 - k * 400)) for k in range(2)] + [((3000, -20200), (5400, -20200))], 150),
    ("OG2.S3", [((-1420, -9870 + k * 400), (-420, -9870 + k * 400)) for k in range(3)], 150),
    ("PG1", [((-1900, -14300), (5800, -14300)), ((-1900, -16900), (5800, -16900))], 600),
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
        "podjazd, plac przed garażem i przejście (płyty betonowe 60 × 30, grafit)": unary_union([DRIVE, PASS]).intersection(PLOT),
        "utwardzenie płn.-zach. z miejscem dla gości (jak podjazd)": YARD.difference(PASS),
        "dojście, podest i chodnik wzdłuż garażu (płyty 60 × 60 / 60 × 40, jasnoszare)": unary_union([FPATH, LAND, WPATH]).intersection(PLOT).difference(BLD),
        "tarasy i stopnie (gres 2 cm 60 × 120 na wspornikach)": unary_union([TERR] + [g for g, _ in STEPS.values()]).difference(BLD),
        "ścieżki żwirowe w warzywniku": VEG.difference(unary_union(RAISED + [GREENH, COMPOST])),
        "opaska żwirowa 0,5 m": BLD.buffer(500, join_style=2).difference(BLD).difference(
            unary_union([TERR, DRIVE, PASS, FPATH, LAND, WPATH, ZG, YARD] + [g for g, _ in STEPS.values()])).intersection(PLOT),
        "plac zabaw — kora placowa 30 cm": PLAY,
        "zabudowa gospodarcza ZG (dach zielony)": ZG, "szklarnia": GREENH, "kompostownik": COMPOST,
    }
    hedges = Polygon()
    beds = unary_union(list(BEDS.values()) + RAISED).difference(unary_union(list(hard.values()) + [BLD]))
    occupied = unary_union(list(hard.values()) + [BLD, beds])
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
    rows += [("rabaty i skrzynie warzywne", beds.area / 1e6, "tak"), ("trawniki", lawn.area / 1e6, "tak")]
    pbc = sum(a for _, a, t in rows if t == "tak")
    tot = sum(a for _, a, _ in rows)
    return rows, A, pbc, tot


# ---------------------------------------------------------------- kontrole
def probe_check():
    """Kryteria PW IS S-01: rozstaw ≥ 8 m, od budynku ≥ 4 m, od granic ≥ 4 m, od zbiorników ≥ 3 m; strefa r = 4 m bez
    fundamentów (pergola, ZG, szklarnia, urządzenia placu zabaw), drzew i narożników 6 × 6; jacuzzi dmuchane — bez fundamentu."""
    zd = Point(*ZD_C).buffer(ZD_R)
    obst = {"budynek": (BLD, 4000), "granica działki": (PLOT.exterior, 4000), "zbiornik ZD": (zd, 3000), "skrzynki RZ": (CRATES, 3000),
            "zbiornik szczelny": (SZ_TANK, 3000), "plac zabaw 6 × 6": (PLAY, 4000), "warzywnik 6 × 6": (VEG, 4000),
            "stopy pergoli": (unary_union([Point(p).buffer(250) for p in PERG_POSTS]), 4000),
            "ZG": (ZG, 4000), "drzewa (pień)": (unary_union([Point(p).buffer(150) for _, p, _ in TREES]), 4000),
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
    hard = [(BLD, 4000), (PLOT.exterior, 4000), (zd, 3000), (CRATES, 3000), (PLAY, 4000), (VEG, 4000),
            (unary_union([Point(p).buffer(150) for _, p, _ in TREES]), 4000),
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
    add(ZG, "ZG (śmietnik, drewutnia, narzędzia)", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 1.0, "OK (≥ 1,0 m, stopy punktowe)", "PRZENIEŚĆ")
    add(PLAY, "plac zabaw", CRATES, "skrzynki RZ", 1.5, "OK", "PRZENIEŚĆ")
    add(Point(GN_JAC), "gniazdo jacuzzi GN-JAC", TUB, "brzeg jacuzzi (strefa 1 = 2,0 m, PN-HD 60364-7-702)", 2.0, "OK — poza strefą 1", "PRZENIEŚĆ")
    add(TUB, "jacuzzi dmuchane", Point(*ZD_C).buffer(ZD_R), "zbiornik ZD", 1.0, "OK (bez fundamentu)", "PRZENIEŚĆ")
    add(unary_union([Point(p).buffer(200) for p in PERG_POSTS]), "stopy pergoli", nets["kanalizacja deszczowa"], "kanalizacja deszczowa", 0.5, "OK", "KOLIZJA")
    add(unary_union([Point(p).buffer(200) for p in PERG_POSTS]), "stopy pergoli", nets["solanka (nowa trasa)"], "solanka", 0.7, "OK", "KOLIZJA")
    add(unary_union([Point(p).buffer(200) for p in PERG_POSTS]), "stopy pergoli", nets["linia ogrodowa"], "linia ogrodowa", 0.5, "OK", "KOLIZJA")
    add(GREENH, "szklarnia (cokół)", nets["zbiornik szczelny"], "zbiornik szczelny", 3.0, "OK", "KOLIZJA")
    d_sol_ogr = nets["solanka (nowa trasa)"].distance(LineString(GARDEN_LINES[1])) / 1000
    rows.append(("solanka (pień x = 1,4)", "linia ogrodowa x = 2,2", d_sol_ogr, "OK (≥ 0,7 m)" if d_sol_ogr >= 0.7 else "IZOLACJA"))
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
    veg_a = sum(r.area for r in RAISED) / 1e6 + GREENH.area / 1e6 * 0.5
    secs = [
        ("S1", "trawnik płd.-zach. (zraszacze turbinowe)", south.area / 1e6, "m²", south.area / 1e6 * Q_ROTOR),
        ("S2", "trawnik płd.-wsch. (zraszacze turbinowe)", southe.area / 1e6, "m²", southe.area / 1e6 * Q_ROTOR),
        ("S3", "trawnik frontowy i pas wsch. (zraszacze wynurzalne)", north.area / 1e6, "m²", north.area / 1e6 * Q_ROTOR),
        ("S4", "rabata zach. RW z grabami kolumnowymi (linia kroplująca)", bed_a("RW"), "m²", bed_a("RW") * Q_DRIP_M2),
        ("S5", "rabaty płd. RS i wsch. RE (linia kroplująca)", bed_a("RS", "RE"), "m²", bed_a("RS", "RE") * Q_DRIP_M2),
        ("S6", "rabaty frontowe RF1, RF2, wyspa, pas przy garażu, donica z ziołami (kroplująca)", bed_a("RF1", "RF2", "RISL", "RISL2") + HERBS.area / 1e6, "m²",
         (bed_a("RF1", "RF2", "RISL", "RISL2") + HERBS.area / 1e6) * Q_DRIP_M2),
        ("S7", f"drzewa — {len(TREES)} szt. (2 × bubbler 30 l/h, pierścień kroplujący)", len(TREES), "szt.", len(TREES) * Q_TREE),
        ("S8", "warzywnik: 3 skrzynie + szklarnia (kroplująca, osobny harmonogram)", veg_a, "m²", veg_a * Q_DRIP_M2),
    ]
    return [(s, d, a, u, q / 1000, q / 1000 <= PUMP_M3H * 0.85) for s, d, a, u, q in secs]


def water_balance():
    hard, beds, hedges, lawn = surfaces()
    day = lawn.area / 1e6 * 4.0 + beds.area / 1e6 * 3.0 + hedges.area / 1e6 * 3.0      # l/d w upale (4 / 3 mm)
    return day / 1000, 6.0 / (day / 1000)


# ---------------------------------------------------------------- elementy (numery na planie E6-01)
ELEMENTS = [  # nr, opis, wymiary, materiał/uwagi, punkt odniesienia (xy)
    (1, "Podjazd i plac przed garażem, spadek do bramy 7,3 %", "6,9 × 7,0 m", "płyty betonowe 60 × 30 grafit, fuga 3 mm, podbudowa 40 cm", (3250, 3500)),
    (2, "Brama przesuwna (BW), skrzydło odjeżdża na zach.", "4,50 m", "aluminium czarne, wypełnienie pełne jak ogrodzenie, napęd + fotokomórki", (3150, YN - 400)),
    (3, "Furtka ze słupkiem: wideodomofon, wrzutnik, numer", "1,00 m", "jak ogrodzenie; zamek elektromagnetyczny FT-Z", (10675, YN - 400)),
    (4, "Dojście do wejścia, spadek 4,5 % (bez stopni)", "1,40 × 10,2 m", "płyty 60 × 60 jasnoszare, obrzeża ukryte", (10675, 2000)),
    (5, "Podest wejściowy na poziomie progu (bez progu)", "5,4 × 1,6 m", "jak dojście; odwodnienie liniowe przy drzwiach", (12200, -3640)),
    (6, "Zabudowa gospodarcza ZG: śmietnik (5 pojemników), drewutnia 3 mp, schowek na narzędzia", "2,0 × 5,2 m, h 2,2",
     "stal czarna + lamele modrzew, dach zielony (sedum)", (-700, 4100)),
    (7, "Miejsce postojowe dla gości (utwardzenie płn.-zach.)", "2,5 × 5,0 m", "jak podjazd", (-3450, 3700)),
    (8, "Stojak na 3 rowery; 5 rowerów w garażu na hakach (ściana zach.)", "1,8 × 1,6 m", "stal czarna", (9000, -3550)),
    (9, "Ogrodzenie frontowe pełne h 1,60, słupki z bloczków grafit co 2,4 m", "28 m", "lamele aluminiowe czarne", (16500, YN - 250)),
    (10, "Ogrodzenie panelowe 3D h 1,53 (boki, tył), przejścia dla jeży 12 × 12 cm", "ok. 107 m", "stal ocynk. malowana RAL 9005", (xE(-7000) - 150, -7000)),
    (11, "Chodnik wzdłuż garażu do tarasu (stopnie S3)", "1,0 × 9,4 m", "płyty 60 × 40 jasnoszare", (-920, -4500)),
    (12, "Taras przy kuchni (przedłużenie tarasu głównego), donica z ziołami", "4,5 × 3,9 m", "gres; donica corten 100 × 200 h 60", (-500, -11400)),
    (13, "Stanowisko grilla na zach. końcu tarasu, grill przodem do stołu", "2,0 × 0,7 m", "stal nierdzewna + spiek, szafka na butlę", (-2050, -15600)),
    (14, "Jacuzzi dmuchane Ø 2,0 m na polu wzmocnionym tarasu", "Ø 2,0, h 0,7", "płyta 12 cm pod wspornikami co 30 cm; pokrywa", (200, -16200)),
    (15, "Stół 240 × 100 na 8 osób — przed kuchnią (wyjście O7)", "3,6 × 2,2 m z krzesłami", "pod pergolą", (4000, -16100)),
    (16, "Kanapa przy wyjściu z jadalni (HS O6), 2 fotele, stolik", "2,9 × 2,2 m", "meble aluminium + tkanina outdoor", (7300, -15700)),
    (17, "Pergola bioklimatyczna nad grillem (część), jacuzzi i stołem, LED (PG1)", "7,9 × 4,1 m, h 2,60",
     "alu RAL 7016; mocowana do ściany kuchni, 4 słupy", (1900, -14200)),
    (18, "Tarasik 1,5 m przy salonie i sypialni: krzesło + stolik kawowy przy każdym wyjściu", "9,4 × 1,5 m", "gres jak taras główny", (14000, -18650)),
    (19, "Stopnie 3 × 15 / 40 cm z LED pod noskiem (S1, S2, S3)", "2,8 / 2,4 / 1,0 m", "bloki betonowe okładane gresem, LED 24 V IP67", (11500, -19800)),
    (20, "Plac zabaw 6 × 6: wieża + zjeżdżalnia + ścianka, piaskownica (dojście po trawniku)", "6,0 × 6,0 m",
     "kora placowa 30 cm (wys. upadku ≤ 1,0 m), obrzeże gumowe", (-1800, -29300)),
    (21, "Warzywnik: 3 skrzynie podwyższone h 0,6, maliny, borówki (dojście po trawniku)", "6,0 × 6,0 m", "skrzynie stal corten / modrzew 120 × 240", (19200, -27900)),
    (22, "Szklarnia przy ogrodzeniu płd. (kalenica E–W)", "4,0 × 2,25 m", "aluminium + szkło hartowane 4 mm, cokół betonowy", (20200, -30800)),
    (23, "Kompostownik 3-komorowy", "1,0 × 2,25 m", "modrzew, dno z siatki", (17400, -30800)),
    (24, "Trawnik z rolki, robot koszący (stacja przy chodniku zach.)", "—", "", (8750, -24500)),
    (25, "Rabata zach. 1,5 m z rzędem grabów kolumnowych (osłona tarasu)", "1,5 m", "trawy + bodziszek; nad ZD trzęślica", (xW(-8000) + 900, -8000)),
    (26, "Rabaty wzdłuż ogrodzeń płd. i wsch. 1,5 m, ściółka kora / grys", "1,5 m", "linia kroplująca", (xE(-9000) - 900, -9000)),
    (27, "Wyspa frontowa ze świdośliwą wielopniową", "2,8 × 3,9 m", "trawy + szałwia", (8000, 5000)),
    (28, "Rząd kolumnowych 'Smaragd' wzdłuż dojścia (szkic)", "6 szt.", "co 1,5 m", (12000, 2500)),
    (29, "Zbiornik deszczówki ZD 6 m³ + skrzynki rozsączające (PW IS)", "Ø 2,2 m", "właz w rabacie / trawniku", (ZD_C[0], ZD_C[1])),
    (30, "Zbiornik szczelny 10 m³ (PW IS), właz Ø 600 w trawniku", "3,2 × 2,8 m", "dojazd wozu z ulicy (wąż przez furtkę)", (18800, 3600)),
    (31, "Sondy PC SG1–SG3 — nowe położenie, strefy r = 4 m", "3 × 100 m", "bez fundamentów, drzew i wykopów w strefie (E6-03)", (7500, -27250)),
    (32, "Od wsch.: tylko opaska, trawnik i rabata (bez ścieżek)", "—", "opaska grys 0,5 m", (19700, -12000)),
]
SECTIONS = [("A", (11500, -17400), (11500, -20900)), ("B", (-2600, -16200), (2400, -16200))]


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
