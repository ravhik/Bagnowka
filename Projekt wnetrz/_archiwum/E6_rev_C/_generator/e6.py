# -*- coding: utf-8 -*-
"""E6 — koncepcja ogrodu: model (geometria stref, nawierzchnie, mała architektura, rośliny, nawadnianie 8 sekcji,
oświetlenie, nowe położenie sond PC) + kontrole automatyczne (PBC, sondy S-01, kolizje K12, strefy placu zabaw,
olśnienie, przepływy nawadniania). Układ osi 1/A [mm]; ±0,00 = 154,00 m n.p.m. (PB Z01).
Rev. C (2026-12-11) po przeglądzie błędów rev. B i decyzjach inwestora: teren ogrodu nawieziony do poziomu tarasów (bez stopni i skarp,
podmurówka oporowa na granicach), graby kolumnowe + trawy od zach., grill gazowy wolnostojący, plac zabaw z huśtawką (ok. 7,6 × 8 m).
Układ wg szkicu: tarasik 1,5 m przy salonie i sypialni; taras główny: kanapa przy HS jadalni, stół przed kuchnią, jacuzzi dmuchane Ø 2,0,
grill na zach. końcu; pergola nad stołem, jacuzzi i częścią stanowiska grilla; chodnik wzdłuż garażu; bez ścieżek do szklarni i placu zabaw.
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
LEVELS = [  # (x, y, P [m n.p.m.], opis) — front wg PB Z01 (podjazd 1,5 %, furtka P153,68); ogród nawieziony do poziomu tarasów (decyzja 2026-12-11)
    (10675, -3640, 153.98, "podest wejściowy = próg Dz1 (bez progu)"), (10675, 6900, 153.68, "furtka (PB)"),
    (3200, 1100, 153.96, "przed bramą garażu (PB)"), (4700, 6300, 153.86, "brama wjazdowa (podjazd 1,5 %)"),
    (7000, -15000, 153.98, "taras główny (−0,02 wg PB)"), (15400, -18700, 153.98, "tarasik przy sypialni"),
    (11500, -21000, 153.95, "trawnik przy tarasie (−0,05, bez stopni)"), (9000, -31200, 153.88, "trawnik przy granicy płd. (spadek 0,5 %)"),
    (-1800, -24800, 153.90, "plac zabaw"), (19600, -26000, 153.89, "warzywnik"), (19900, -9000, 153.92, "trawnik wsch."),
    (-920, -4000, 153.93, "chodnik wzdłuż garażu"), (16000, 1000, 153.78, "trawnik frontowy"), (-2600, 3700, 153.88, "plac gospodarczy")]

# ---------------------------------------------------------------- nawierzchnie i strefy
FENCE_IN = 150
GATE = (1400, 5400)                      # brama przesuwna samonośna 4,00; skrzydło + przeciwwaga (1,6) odjeżdżają na zach. do x −4,2 (słupek ZK od x −4,71)
WICKET = (10175, 11175)                  # furtka 1,00
ISLAND = box(7200, 3300, 9975, YN - FENCE_IN)
DRIVE = unary_union([box(300, 380, 7200, YN - FENCE_IN), box(7200, 380, 9975, 3300)])     # podjazd + plac przed garażem (szkic)
ZG = box(xW(1100) + 150, 1100, xW(1100) + 1350, 6600)   # budynek gosp. przy granicy zach. (ściana bez otworów, dł. 5,5 ≤ 6,5, h 2,4 ≤ 3,0 — WT § 12)
YARD = box(ZG.bounds[2], 380, 300, YN - FENCE_IN)          # plac gospodarczy płn.-zach. (szkic: front utwardzony do granicy zach.)
GUEST = box(-2600, 1500, -100, 6500)                       # miejsce postojowe 2,5 × 5,0 (N–S); 1,55 m wolne przed ZG (pojemniki)
PASS = box(-1420, 380, 300, 1500)
FPATH = box(9975, -2840, 11375, YN - FENCE_IN)
LAND = box(8040, -4440, 13430, -2840)
WPATH = box(-1420, -13790, -420, 380)    # chodnik wzdłuż garażu aż do tarasu (płyty, w poziomie tarasu — bez stopni)
KBED = box(-420, -13790, 1630, -10370)    # rabata ziołowa przed oknem FIX kuchni O1 (widok z blatu); opaska 0,5 m przy ścianach
T_MAIN = box(-3000, -19400, 8830, -13790)          # taras główny: grill — jacuzzi — stół — kanapa (zach. krawędź 0,9 m od rabaty: przejazd robota)
T_BAND = box(8830, -19400, 18200, -17900)          # tarasik 1,5 m przy salonie i sypialni
TERR = unary_union([T_MAIN, T_BAND]).difference(BLD)
STEPS = {}                                         # teren nawieziony do poziomu tarasów — bez stopni
TUB_C, TUB_R = (300, -16900), 1000                 # jacuzzi dmuchane Ø 2,0 (na tarasie, bez fundamentu)
TUB = Point(*TUB_C).buffer(TUB_R)
TUB_FIELD = box(-800, -18000, 1400, -15800)        # pole wzmocnione pod jacuzzi (płyta 12 cm)
PERGOLA = box(-2250, -17900, 5800, -13790)         # 8,05 × 4,1: moduł zach. 5,1 (wolnostojący, narożnik przy ścianie kuchni) + moduł wsch. 2,9 na ścianie
PERG_POSTS = [(-2190, -13900), (-2190, -17800), (2900, -17800), (5700, -17800)]
GRILL = box(-2950, -16400, -2350, -15000)          # grill gazowy wolnostojący 1,4 × 0,6: palniki poza dachem, kucharz pod pergolą
GRILL_ST = box(-3000, -16600, -1450, -14800)       # stanowisko (strefa kucharza 0,9 m)
TABLE = box(3100, -16900, 5100, -15900)            # stół 200 × 100 (6 + 2 osoby) przed drzwiami kuchni O7
HERBS = KBED
SOFA = box(7950, -18400, 8800, -16200)             # kanapa przy ścianie salonu, przodem na zach.; 1,56 m wolne przed HS O6
ARMCH = [box(6900, -16150, 7700, -15350), box(6900, -19200, 7700, -18400)]
COFFEE = box(6950, -17800, 7550, -16800)
STORE = box(150, -14400, 1500, -13850)               # skrzynia-siedzisko na poduchy i pokrywę jacuzzi
BAND_SEATS = [(box(12950, -19250, 13650, -18550), (13950, -18300)), (box(16500, -19250, 17200, -18550), (17600, -18300))]
PLAY = box(-5250, -32250, 2350, -24250).intersection(PLOT.buffer(-150))   # ok. 7,6 × 8,0 m (z huśtawką)
VEG = box(16600, yS(16600) + 150, xE(-26456) - 150, -26456).intersection(PLOT)
GREENH = box(18000, -29200, 21800, -26700)         # szklarnia 3,8 × 2,5, kalenica E–W, na płn. skraju — nie zacienia skrzyń
RAISED = [box(16900, -32050, 18100, -29800), box(18700, -32050, 19900, -29800), box(20500, -32050, 21700, -29800)]
COMPOST = box(15200, -32150, 16400, -30150)        # kompostownik 2-komorowy obok warzywnika
BIKES = [(8400, -3550), (9000, -3550), (9600, -3550)]
SZ_TANK = box(18800 - 1600, 3600 - 1400, 18800 + 1600, 3600 + 1400)
ZD_C, ZD_R = (-3600, -20900), 1100                  # przesunięty z (−2,9; −19,3): poza tarasem i stopą pergoli (WS)
ZD_C_OLD = (-2900, -19300)
CRATES = box(*src.SITE["CRATES"])
WATER_X = src.SITE["WATER_X"]

# rabaty wzdłuż ogrodzeń (szkic) + front — pasy po skosie granicy (xW/xE/yS)
def strip_w(y0, y1, a=150, b=1650):
    return Polygon([(xW(y1) + a, y1), (xW(y1) + b, y1), (xW(y0) + b, y0), (xW(y0) + a, y0)])


def strip_e(y0, y1, a=150, b=1650):
    return Polygon([(xE(y1) - b, y1), (xE(y1) - a, y1), (xE(y0) - a, y0), (xE(y0) - b, y0)])


def strip_s(x0, x1, a=150, b=1650):
    return Polygon([(x0, yS(x0) + a), (x1, yS(x1) + a), (x1, yS(x1) + b), (x0, yS(x0) + b)])


RW = strip_w(-24250, 1000, b=1550)                                   # zach.: od ZG do placu zabaw
RS = unary_union([strip_s(2350, 15200), box(8700, yS(8700) + 150, 14300, -28100)])   # płd. + kieszeń brzóz na osi salonu
RE = strip_e(-26456, 5400)                                   # wsch.: od rabaty frontowej do warzywnika
RF1 = box(12600, 5400, xE(6000) - 150, YN - FENCE_IN)        # wzdłuż ogrodzenia frontowego (model: kolumnowe iglaki + białe hortensje)
RF2 = box(11375, -2840, 12600, YN - FENCE_IN)               # wzdłuż dojścia (model: białe hortensje)
RISL = ISLAND
RISL2 = box(8040, -2840, 9975, 380)
BEDS = {"RW": RW, "RS": RS, "RE": RE, "RF1": RF1, "RF2": RF2, "RISL": RISL, "RISL2": RISL2, "KBED": KBED}
HEDGES = {}
HEDGE_W = 600

# ---------------------------------------------------------------- sondy PC (S-01) — nowe położenie
PROBES_OLD = dict(src.SITE["SONDY"])
PROBES = {"SG1": (2500, -22600), "SG2": (10500, -22600), "SG3": (18500, -22600)}   # rząd 3,2 m od tarasu (rev. C)
SOL_IN_OLD, SOL_IN = src.SITE["SOL_IN"], (1400, -9880)
COLL_OLD, COLL = src.SITE["COLL"], (1400, -22600)
BRINE = [[PROBES["SG3"], PROBES["SG2"], PROBES["SG1"], COLL], [COLL, SOL_IN]]
BRINE_OLD = [[PROBES_OLD["SG1"], (1800, -21500), COLL_OLD], [PROBES_OLD["SG2"], (10000, -21500), COLL_OLD],
             [PROBES_OLD["SG3"], (17800, -21500), (10000, -21500)], [COLL_OLD, SOL_IN_OLD]]
NAW_OLD, NAW = src.SITE["NAW"], (-2000, -21600)
RAIN_N_OLD = [(-1200, 1200), (-1200, -18200), (-1800, -18200)]
RAIN_N = [(-1200, 1200), (-1200, -20900), (-2500, -20900)]          # przedłużona do przesuniętego ZD (WS)
RAIN_S_OLD = [(18250, -13300), (18250, -18700), (8650, -18700), (2300, -18700), (-1800, -18700)]
RAIN_S = [(18250, -13300), (18250, -18700), (-1200, -18700)]        # włączona do RAIN_N (WS)
ZO1_LINE = [(2200, -10800), (-2400, -10800), (-2400, 2600), (9700, 2600), (9700, 3500)]
GARDEN_LINES = [[(2200, -10800), (-2000, -10800), (-2000, -11100)], [(2200, -10800), (2200, -19300), (8200, -19300), (8200, -19700)], ZO1_LINE]
ZO_OLD = {"ZO1": (5200, 2600), "ZO2": (8200, -19300), "ZO3": (-3200, -11500)}
ZO = {"ZO1": (9700, 3500), "ZO2": (8200, -19700), "ZO3": (-2000, -11100), "ZO4": (16850, -29500)}
SEWER_OLD = [(11900, -4280), (12300, -3300), (12300, 3600), (17200, 3600)]
SEWER = [(11900, -4280), (13300, -3000), (13300, 3600), (17200, 3600)]   # odsunięta od hortensji przy dojściu (WS)
GN_JAC = (2450, -13790)      # gniazdo 230 V 16 A IP44 z klapką dla jacuzzi dmuchanego (osobny obwód, RCD 30 mA typ A)
EPTS = [("GN-JAC", GN_JAC, "gniazdo jacuzzi 16 A IP44 z klapką h 1,0 na ścianie płd. kuchni, osobny obwód, RCD 30 mA typ A — poza strefą 1 (≥ 2 m od brzegu)"),
        ("GN-T1", (8830, -16000), "gniazdo IP44 h 0,4 przy kanapie (lampa, ładowanie)"), ("GN-T2", (5400, -13790), "gniazdo IP44 h 0,4 przy stole (lampki, muzyka)"),
        ("GN-SZK", (21650, -27900), "gniazdo IP55 w szklarni (wentylator, mata grzewcza)"), ("ROB", (-2600, -6000), "stacja robota przy chodniku, gniazdo IP55 na ścianie garażu"),
        ("ŚW2", (13600, -19400), "gniazdo świąteczne IP55 w obrzeżu tarasiku"), ("BW", (1600, 6890), "napęd bramy przesuwnej + fotokomórki"),
        ("FT/VD", (9875, 7270), "słupek furtki: zamek FT-Z, wideodomofon, wrzutnik LIST"), ("ZK/FO", (-4910, 6970), "złącze OSD i wejście światłowodu w słupku narożnym"),
        ("SZ", (18800, 3600), "sonda poziomu szamba"), ("DZ-P", ZD_C, "pompa i pływak w zbiorniku deszczówki"), ("NAW", NAW, "8 elektrozaworów 24 V AC"),
        ("GRUNT", (6200, -26000), "czujnik wilgotności gruntu")]

# ---------------------------------------------------------------- rośliny
# kod: (łacina, polska, warstwa, wielkość przy sadzeniu, H docelowa [m], szer. [m], rozstaw [m], woda gruntowa, strefa USDA, uwagi, rgb)
PLANTS = {
    "D1": ("Betula utilis 'Doorenbos'", "brzoza himalajska 'Doorenbos'", "drzewa", "wielopniowa 300–350 cm, balot", 11.0, 5.0, 3.6,
           "dobrze (gleby wilgotne)", "5 (−29 °C)", "para na osi widoku z salonu; biała kora — OG3; ≥ 4 m od sond, korona w obrysie działki", (168, 198, 140)),
    "D3": ("Carpinus betulus 'Frans Fontaine'", "grab pospolity kolumnowy 'Frans Fontaine'", "drzewa kolumnowe", "ugałęziony od ziemi 250–300 cm, balot", 8.0, 2.0, 1.7,
           "dobrze", "4 (−34 °C)", "zach.: osłona tarasu i jacuzzi; wsch.: osłona od okien sąsiada; 1,1 m od granicy (korona w obrysie)", (110, 150, 86)),
    "K1": ("Pinus sylvestris 'Fastigiata'", "sosna pospolita kolumnowa 'Fastigiata'", "kolumny iglaste", "175–200 cm, balot", 6.0, 1.5, 2.0,
           "dobrze (piaski)", "2 (−46 °C)", "kolumnowe iglaki z modelu inwestora; nietrująca (zamiast tui)", (88, 120, 100)),
    "KR1": ("Hydrangea paniculata 'Limelight'", "hortensja bukietowa 'Limelight'", "krzewy", "C10, 60–80 cm", 1.8, 1.5, 2.0,
            "dobrze", "4 (−34 °C)", "u stóp sosen przy ogrodzeniu frontowym; kwitnie VII–IX, cięcie III", (196, 214, 170)),
    "KR2": ("Hydrangea arborescens 'Annabelle'", "hortensja krzewiasta 'Annabelle'", "krzewy", "C5, 40–60 cm", 1.2, 1.2, 1.1,
            "dobrze", "3 (−40 °C)", "białe hortensje z modelu: dojście, wyspa, pas przy garażu, rabata wsch.", (214, 224, 196)),
    "T1": ("Calamagrostis × acutiflora 'Karl Foerster'", "trzcinnik ostrokwiatowy", "trawy", "C3", 1.5, 0.5, 0.6,
           "dobrze", "4 (−34 °C)", "pionowy rytm wzdłuż ogrodzeń, cięcie III", (206, 190, 140)),
    "T2": ("Miscanthus sinensis 'Kleine Silberspinne'", "miskant chiński 'Kleine Silberspinne'", "trawy", "C5", 1.4, 1.0, 1.0,
           "dobrze", "5 (−29 °C)", "osłona od pola (płd.) i nad zbiornikiem; kwitnie wcześnie (VIII)", (184, 178, 132)),
    "T3": ("Pennisetum alopecuroides 'Hameln'", "rozplenica japońska 'Hameln'", "trawy", "C2", 0.6, 0.6, 0.5,
           "średnio (bez zastoisk)", "5 (−29 °C)", "wyspa frontowa", (200, 186, 150)),
    "T4": ("Molinia caerulea 'Moorhexe'", "trzęślica modra 'Moorhexe'", "trawy", "C2", 0.7, 0.4, 0.45,
           "bardzo dobrze (mokre)", "4 (−34 °C)", "nad zbiornikiem i skrzynkami (płytkie korzenie)", (176, 170, 120)),
    "T5": ("Deschampsia cespitosa 'Goldtau'", "śmiałek darniowy 'Goldtau'", "trawy", "C2", 0.6, 0.5, 0.45,
           "bardzo dobrze", "4 (−34 °C)", "pod grabami (półcień)", (190, 182, 128)),
    "B1": ("Nepeta × faassenii 'Walker's Low'", "kocimiętka Faassena", "byliny", "P11 / C2", 0.6, 0.6, 0.5,
           "średnio", "4 (−34 °C)", "kwitnie V–IX", (160, 156, 204)),
    "B2": ("Salvia nemorosa 'Caradonna'", "szałwia omszona 'Caradonna'", "byliny", "P11", 0.5, 0.4, 0.4,
           "średnio", "4 (−34 °C)", "", (130, 110, 180)),
    "B3": ("Geranium 'Rozanne'", "bodziszek 'Rozanne'", "byliny", "P11", 0.5, 0.6, 0.5, "dobrze", "5 (−29 °C)", "okrywa pod brzozami i grabami", (150, 160, 210)),
    "B5": ("Hosta 'Halcyon'", "funkia 'Halcyon'", "byliny", "C2", 0.4, 0.7, 0.6, "dobrze", "3 (−40 °C)", "cień przy garażu (strona płn.)", (150, 180, 170)),
    "B6": ("Alchemilla mollis", "przywrotnik miękki", "byliny", "P11", 0.4, 0.5, 0.4, "dobrze", "4 (−34 °C)", "obrzeża rabat", (196, 206, 130)),
    "H1": ("Thymus, Salvia officinalis, Origanum, Allium schoenoprasum, Lavandula 'Hidcote'", "zioła: tymianek, szałwia, oregano, szczypiorek, lawenda",
           "zioła", "P9 / P11", 0.4, 0.4, 0.45, "średnio (przepuszczalne)", "5 (−29 °C)", "rabata przed oknem kuchni; mięta tylko w donicy", (150, 170, 120)),
    "O1": ("Vaccinium corymbosum 'Bluecrop'", "borówka wysoka", "owocowe", "C3", 1.5, 1.2, 0.8, "w skrzyni (kwaśne podłoże)", "5 (−29 °C)",
           "dla dzieci", (120, 140, 170)),
    "O2": ("Rubus idaeus 'Polka'", "malina jesienna 'Polka'", "owocowe", "P11", 1.5, 0.5, 0.5, "dobrze", "4 (−34 °C)", "dla dzieci; bariera korzeniowa 0,4 m", (170, 110, 110)),
}
TREES = [("D3", (xW(y) + 1050, y), f"G{i + 1}") for i, y in enumerate([-10400, -12100, -13800, -15500, -17200])] + \
        [("D3", (xE(y) - 1100, y), f"G{i + 6}") for i, y in enumerate([-13400, -15200, -17000, -18800])] + \
        [("D1", (9700, -29300), "B1"), ("D1", (13300, -29300), "B2")]
CONIF = [(13400, 6700), (15400, 6700), (17400, 6700), (19400, 6700), (21300, 6700), (8500, 6050)]   # 5 przy ogrodzeniu + 1 na wyspie
EXCL_TREE = unary_union([Point(p).buffer(800) for _, p, _ in TREES] + [Point(p).buffer(700) for p in CONIF])


def _drifts():
    d = []
    xw = lambda y, o: xW(y) + o
    xe = lambda y, o: xE(y) - o
    # RW — zach.: trzcinnik wzdłuż płotu; przy garażu białe hortensje; przy tarasie graby + śmiałek; przy zbiorniku trzęślica i miskant
    d.append(("RW", "T1", LineString([(xw(800, 500), 800), (xw(-9800, 500), -9800)]), 600))
    d.append(("RW", "KR2", LineString([(xw(200, 1250), 200), (xw(-8800, 1250), -8800)]), 1800))
    d.append(("RW", "T5", Polygon([(xw(-9700, 350), -9700), (xw(-9700, 1500), -9700), (xw(-18300, 1500), -18300), (xw(-18300, 350), -18300)]).difference(EXCL_TREE), 450))
    d.append(("RW", "T2", LineString([(xw(-18800, 500), -18800), (xw(-24000, 500), -24000)]), 1000))
    d.append(("RW", "T4", Polygon([(xw(-18700, 1000), -18700), (xw(-18700, 1550), -18700), (xw(-24100, 1550), -24100), (xw(-24100, 1000), -24100)]), 450))
    # RS — płd.: miskant przy płocie (osłona od pola), kocimiętka i szałwia z przodu; kieszeń brzóz z bodziszkiem i śmiałkiem
    d.append(("RS", "T2", LineString([(2800, yS(2800) + 600), (14800, yS(14800) + 600)]), 1000))
    d.append(("RS", "B1", box(2700, -31350, 8600, -30950), 500))
    d.append(("RS", "B2", box(14400, -31350, 15100, -30950), 400))
    d.append(("RS", "B2", box(2700, -30900, 8600, -30650), 400))
    d.append(("RS", "B3", box(8850, -31200, 14150, -28250).difference(EXCL_TREE), 500))
    # RE — wsch.: trzcinnik wzdłuż płotu, hortensje w części płn., graby naprzeciw sypialni, maliny przy warzywniku
    d.append(("RE", "T1", LineString([(xe(5200, 450), 5200), (xe(-22000, 450), -22000)]).difference(EXCL_TREE), 600))
    d.append(("RE", "KR2", LineString([(xe(4300, 1150), 4300), (xe(-11000, 1150), -11000)]), 2500))
    d.append(("RE", "B3", Polygon([(xe(-12300, 1550), -12300), (xe(-12300, 900), -12300), (xe(-21800, 900), -21800), (xe(-21800, 1550), -21800)]).difference(EXCL_TREE), 500))
    d.append(("RE", "O2", LineString([(xe(-22600, 900), -22600), (xe(-26100, 900), -26100)]), 500))
    # front
    d.append(("RF1", "KR1", LineString([(14400, 5950), (20400, 5950)]), 2000))
    d.append(("RF1", "B6", box(12800, 5480, 22000, 5620), 400))
    d.append(("RF2", "KR2", LineString([(11990, -2250), (11990, 6650)]), 1100))
    d.append(("RISL", "KR2", LineString([(7800, 4100), (9500, 4100)]), 1700))
    d.append(("RISL", "T3", box(7350, 6500, 8000, 7100).union(box(9100, 5300, 9850, 7100)), 500))
    d.append(("RISL2", "B5", box(8200, -2700, 9100, 250), 600))
    d.append(("RISL2", "B6", box(9250, -2700, 9850, 250), 400))
    d.append(("KBED", "H1", KBED.buffer(-200, join_style=2), 450))
    d.append(("VEG", "O1", LineString([(21100, -30300), (21100, -31700)]), 700))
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
    out = [(c, p, "drzewa") for c, p, _ in TREES] + [("K1", p, "RF1" if p[1] > 6500 else "RISL") for p in CONIF]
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
for i, p in enumerate([(11600, 5300), (11600, 2000), (11600, -1300), (7400, 6400), (7400, 3700), (-1700, -2500), (-1700, -8500)], 1):
    LIGHTS.append(dict(id=f"OG1.{i}", grp="OG1", kind="słupek LED h 0,6, optyka asymetryczna, ULOR 0 %", xy=p, h=600, lm=300, W=5, ip="IP65",
                       circ="RG-Q42", note="dojście / podjazd / chodnik przy garażu, 2700 K"))
for i, (p, h, why) in enumerate([((9950, -4440), 2000, "przy Dz1 (lewa)"), ((11400, -4440), 2000, "przy Dz1 (prawa)"),
                                 ((250, 380), 2400, "brama garażu (zach.)"), ((6200, 380), 2400, "brama garażu (wsch.)"),
                                 ((300, -9870), 2200, "koniec chodnika przy garażu / rabata ziołowa"), ((13560, -17900), 2200, "tarasik salonu (między O5 i O4)"),
                                 ((17650, -17900), 2200, "tarasik sypialni")], 1):
    LIGHTS.append(dict(id=f"EL{i}", grp="EL", kind="kinkiet elewacyjny, światło tylko w dół", xy=p, h=h, lm=400, W=6, ip="IP54", circ="RG-Q42", note=why))
for i, p in enumerate([(-3600, -19900), (-3600, -22600), (12300, 4300), (9300, 4900), (20500, -6500), (20500, -1500), (5000, -30500), (15000, -30400)], 1):
    LIGHTS.append(dict(id=f"OG2.{i}", grp="OG2", kind="reflektor na szpilce 24 V, 36°, osłona", xy=p, h=0, lm=200, W=3, ip="IP67", circ="RG-Q12",
                       note="trawy i hortensje: rabata zach., dojście, wyspa, rabata wsch., rabata płd."))
_OG3 = [(c, p, t) for c, p, t in TREES if t in ("G2", "G4", "G7", "B1", "B2")] + [("K1", CONIF[-1], "K-wyspa")]
for code, p, tid in _OG3:
    lamp, az = _uplight(code, p)
    LIGHTS.append(dict(id=f"OG3.{len([l for l in LIGHTS if l['grp'] == 'OG3']) + 1}", grp="OG3",
                       kind="najazdowy reflektor gruntowy 24°, kratka plaster miodu, osłona", xy=lamp, h=0, lm=500, W=7, ip="IP67",
                       circ="RG-Q12", note=f"iluminacja {tid} ({PLANTS[code][1]})", aim_az=az, aim_el=78.0, beam=24.0, tree=p))
LED_LINES = [  # id, odcinki, lm/m
    ("PG1", [((-2200, -14400), (5700, -14400)), ((-2200, -17300), (5700, -17300))], 600),
]
VIEWERS = [  # punkty widza: okna domu, siedzący w jacuzzi i działki sąsiednie (okno parteru 1,6 m i piętra 4,5 m, 4 m za granicą)
    ("salon O5", (11480, -17600), 1600), ("jadalnia O6", (7320, -13500), 1600), ("kuchnia O1", (2430, -10970), 1600),
    ("sypialnia O4", (15210, -17600), 1600), ("jacuzzi (siedzący)", TUB_C, 800), ("kanapa", (8300, -17300), 1100),
    ("sąsiad zach.", (xW(-13000) - 4000, -13000), 1600), ("sąsiad zach. piętro", (xW(-13000) - 4000, -13000), 4500),
    ("sąsiad płd.", (8000, yS(8000) - 4000), 1600), ("sąsiad płd. piętro", (8000, yS(8000) - 4000), 4500),
    ("sąsiad wsch.", (xE(-15000) + 5500, -15000), 1600), ("sąsiad wsch. piętro", (xE(-15000) + 5500, -15000), 4500)]

# ---------------------------------------------------------------- nawadnianie (NAW, 8 sekcji 24 V AC, deszczówka ZD + dolewka DOL)
PUMP_M3H = 3.6       # DZ-P przyjęta wydajność przy 3 bar (do potwierdzenia doborem pompy)
Q_ROTOR = 12.0       # mm/h (opad zraszaczy rotacyjnych / turbinowych)
Q_DRIP_M2 = 17.0     # l/h/m² (linia kroplująca 2,3 l/h co 0,33 m, rzędy co 0,4 m)
Q_DRIP_M = 7.0       # l/h/mb
Q_TREE = 60.0        # l/h na drzewo (2 × bubbler 30 l/h)


# ---------------------------------------------------------------- powierzchnie
def opaska():
    return BLD.buffer(500, join_style=2).difference(BLD).difference(
        unary_union([TERR, DRIVE, PASS, FPATH, LAND, WPATH, ZG, YARD, KBED])).intersection(PLOT)


def surfaces():
    hard = {
        "podjazd, plac przed garażem i plac gospodarczy (płyty betonowe 60 × 30, grafit)": unary_union([DRIVE, PASS, YARD]).intersection(PLOT),
        "dojście, podest i chodnik wzdłuż garażu (płyty 60 × 60 / 60 × 40, jasnoszare)": unary_union([FPATH, LAND, WPATH]).intersection(PLOT).difference(BLD),
        "tarasy (gres 2 cm 60 × 120 na wspornikach, w poziomie trawnika)": TERR,
        "ścieżki żwirowe w warzywniku": VEG.difference(unary_union(RAISED + [GREENH])),
        "opaska żwirowa 0,5 m": opaska(),
        "plac zabaw — kora placowa 30 cm": PLAY,
        "budynek gospodarczy ZG (dach zielony)": ZG, "szklarnia": GREENH, "kompostownik": COMPOST,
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
        rows.append((k, g.area / 1e6, "nie"))
    rows += [("rabaty i skrzynie warzywne", beds.area / 1e6, "tak"), ("trawniki", lawn.area / 1e6, "tak")]
    pbc = sum(a for _, a, t in rows if t == "tak")
    tot = sum(a for _, a, _ in rows)
    return rows, A, pbc, tot


def fill_volume():
    """Nawiezienie ogrodu do poziomu tarasów: powierzchnia za frontem (y < 0,38) bez budynku; istniejący teren ok. 153,40,
    PB przy domu 153,53; nowy 153,88–153,95 → średnio ok. +0,47 m; humus 15 cm w trawnikach i rabatach."""
    area = PLOT.intersection(box(-9000, -40000, 30000, 380)).difference(BLD).area / 1e6
    hard, beds, hedges, lawn = surfaces()
    green = (lawn.intersection(box(-9000, -40000, 30000, 380)).area + beds.intersection(box(-9000, -40000, 30000, 380)).area) / 1e6
    return area, area * 0.47, green * 0.15


# ---------------------------------------------------------------- kontrole
EQUIP = [  # plac zabaw: (nazwa, obrys urządzenia / stóp, strefa bezpieczeństwa EN 1176-1/-2)
    ("huśtawka podwójna h 2,2 (belka E–W, huśtanie N–S: dzieci przodem do domu, słońce za plecami)",
     box(-4900, -29500, -2200, -27700), box(-5100, -31900, -1900, -25300)),
    ("wieża 1,2 × 1,2 z daszkiem, podest h 1,2, piaskownica pod podestem, ścianka wspinaczkowa",
     box(-350, -30400, 850, -29200), box(-1850, -31900, 2250, -27700)),
    ("zjeżdżalnia 2,4 m z wieży na płn. (ślizg w cieniu, wybieg w stronę domu)",
     box(0, -29200, 500, -26600), box(-1250, -29200, 1750, -24400)),
]
FOOTINGS = unary_union([EQUIP[0][1], EQUIP[1][1]])


def _probe_obst():
    zd = Point(*ZD_C).buffer(ZD_R)
    return {"budynek": (BLD, 4000), "granica działki": (PLOT.exterior, 4000), "zbiornik ZD": (zd, 3000), "skrzynki RZ": (CRATES, 3000),
            "zbiornik szczelny": (SZ_TANK, 3000), "stopy urządzeń placu zabaw": (FOOTINGS, 4000), "szklarnia": (GREENH, 4000),
            "stopy pergoli": (unary_union([Point(p).buffer(250) for p in PERG_POSTS]), 4000),
            "ZG": (ZG, 4000), "drzewa (pień)": (unary_union([Point(p).buffer(150) for _, p, _ in TREES] + [Point(p).buffer(150) for p in CONIF]), 4000),
            "taras na nasypie, bez ław (odstęp roboczy)": (TERR, 2000)}


def probe_check():
    """Kryteria PW IS S-01: rozstaw ≥ 8 m, od budynku ≥ 4 m, od granic ≥ 4 m, od zbiorników ≥ 3 m; strefa r = 4 m bez
    fundamentów (pergola, ZG, szklarnia, stopy urządzeń placu zabaw) i drzew. Tarasy w nasypie bez ław — odstęp roboczy wiertnicy 2 m."""
    obst = _probe_obst()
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
            pairs.append((f"{ks[i]}–{ks[j]}", d / 1000, d >= 8000 - 1))
    return rows, pairs


def probe_search(step=250):
    """Przegląd siatki: wszystkie pozycje spełniające kryteria; najlepsza trójka (min. suma odległości do wejścia SOL_IN)."""
    hard = list(_probe_obst().values())
    cand = []
    for x in range(-2000, 19001, step):
        for y in range(-30000, -18000, step):
            p = Point(x, y)
            if PLOT.contains(p) and not TERR.contains(p) and not PLAY.contains(p) and not VEG.contains(p) and all(p.distance(g) >= d - 1e-6 for g, d in hard):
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
    """Kolizje K12: drzewa ↔ rury i zbiorniki, ZG ↔ przyłącze wody, plac zabaw ↔ skrzynki, jacuzzi ↔ ZD i rury, słupy pergoli ↔ sieci."""
    nets = {"przyłącze wody (x = −3,5)": LineString([(WATER_X, YN), (WATER_X, -8900), (-340, -8900)]),
            "solanka (nowa trasa)": unary_union([LineString(p) for p in BRINE]),
            "kanalizacja deszczowa": unary_union([LineString(RAIN_N), LineString(RAIN_S)]),
            "kanalizacja sanitarna": LineString(SEWER), "linia ogrodowa": unary_union([LineString(p) for p in GARDEN_LINES]),
            "zbiornik ZD": Point(*ZD_C).buffer(ZD_R), "skrzynki RZ": CRATES, "zbiornik szczelny": SZ_TANK}
    rows = []
    for code, p, tid in TREES + [("K1", p, f"K{i + 1}") for i, p in enumerate(CONIF)]:
        for nm, g in nets.items():
            d = Point(p).distance(g) / 1000
            if d < 3.0:
                act = "OK" if d >= 3.0 else ("bariera korzeniowa 0,6 m po stronie sieci" if d >= 1.5 else "PRZENIEŚĆ")
                rows.append((f"{tid} {PLANTS[code][1]}", nm, d, act))
    for code, p, bed in plantings():
        if code in ("KR1", "KR2", "O2"):
            d = Point(p).distance(nets["kanalizacja sanitarna"]) / 1000
            if d < 1.0:
                rows.append((f"{PLANTS[code][1]} ({bed})", "kanalizacja sanitarna", d, "PRZENIEŚĆ"))

    def add(a, an, b, bn, dmin, act_ok, act_bad):
        d = a.distance(b) / 1000
        rows.append((an, bn, d, act_ok if d >= dmin - 1e-3 else act_bad))
    posts = unary_union([Point(p).buffer(200) for p in PERG_POSTS])
    add(ZG, "ZG (śmietnik, drewutnia, narzędzia)", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 0.6, "OK (≥ 0,6 m, wkręty gruntowe)", "PRZENIEŚĆ")
    add(PLAY, "plac zabaw", CRATES, "skrzynki RZ", 0.5, "OK", "PRZENIEŚĆ")
    add(Point(GN_JAC), "gniazdo jacuzzi GN-JAC", TUB, "brzeg jacuzzi (strefa 1 = 2,0 m, PN-HD 60364-7-702)", 2.0, "OK — poza strefą 1", "PRZENIEŚĆ")
    add(TUB, "jacuzzi dmuchane", Point(*ZD_C).buffer(ZD_R), "zbiornik ZD", 1.0, "OK (bez fundamentu)", "PRZENIEŚĆ")
    add(TERR, "taras", Point(*ZD_C).buffer(ZD_R), "zbiornik ZD", 0.0, "OK — poza obrysem tarasu", "KOLIZJA")
    add(posts, "stopy pergoli", Point(*ZD_C).buffer(ZD_R), "zbiornik ZD", 1.0, "OK", "KOLIZJA")
    add(posts, "stopy pergoli", nets["kanalizacja deszczowa"], "kanalizacja deszczowa", 0.5, "OK", "KOLIZJA")
    add(posts, "stopy pergoli", nets["solanka (nowa trasa)"], "solanka", 0.7, "OK", "KOLIZJA")
    add(posts, "stopy pergoli", nets["linia ogrodowa"], "linia ogrodowa", 0.5, "OK", "KOLIZJA")
    add(LineString([(GATE[0] - (GATE[1] - GATE[0]) - 1600, YN - 100), (GATE[1], YN - 100)]), "brama przesuwna (skrzydło + przeciwwaga po otwarciu)",
        box(-5510, YN - 400, -4710, YN), "słupek narożny ZK/FO", 0.3, "OK", "KOLIZJA")
    add(ZG, "ZG", LineString([(GATE[0] - (GATE[1] - GATE[0]) - 1600, YN - 100), (GATE[1], YN - 100)]), "tor bramy przesuwnej", 0.4, "OK", "KOLIZJA")
    d_sol_ogr = nets["solanka (nowa trasa)"].distance(LineString(GARDEN_LINES[1])) / 1000
    rows.append(("solanka (pień x = 1,4)", "linia ogrodowa x = 2,2", d_sol_ogr, "OK (≥ 0,7 m)" if d_sol_ogr >= 0.7 else "IZOLACJA"))
    for nm, xy in ZO.items():
        inside = DRIVE.buffer(-1).contains(Point(xy)) or TERR.buffer(-1).contains(Point(xy))
        rows.append((f"kran {nm}", "podjazd / taras", 0.0 if inside else 1.0, "KOLIZJA" if inside else "OK (poza nawierzchnią jezdną i tarasem)"))
    return rows


def layout_check():
    """Odstępy funkcjonalne tarasu: (opis, wymagane [m], jest [m], OK)."""
    chairs_n = box(TABLE.bounds[0] + 200, TABLE.bounds[3], TABLE.bounds[2] - 200, TABLE.bounds[3] + 750)
    chairs_s = box(TABLE.bounds[0] + 200, TABLE.bounds[1] - 750, TABLE.bounds[2] - 200, TABLE.bounds[1])
    chairs_e = box(TABLE.bounds[2], TABLE.bounds[1] + 250, TABLE.bounds[2] + 750, TABLE.bounds[3] - 250)
    chairs_w = box(TABLE.bounds[0] - 750, TABLE.bounds[1] + 250, TABLE.bounds[0], TABLE.bounds[3] - 250)
    dining = unary_union([TABLE, chairs_n, chairs_s, chairs_e, chairs_w])
    lounge = unary_union([SOFA, COFFEE] + ARMCH)
    hs6 = box(5820, -13790 - 1500, 8820, -13790)
    o7 = box(3340, -13790 - 1200, 4340, -13790)
    posts = unary_union([Point(p).buffer(60) for p in PERG_POSTS])
    rows = [
        ("grill ↔ brzeg jacuzzi (ciepło, iskry; PVC)", 1.5, GRILL.distance(TUB) / 1000),
        ("strefa kucharza ↔ brzeg jacuzzi (przejście)", 0.6, box(GRILL.bounds[2], -16400, GRILL.bounds[2] + 900, -15000).distance(TUB) / 1000),
        ("jacuzzi ↔ krzesła przy stole (przejście)", 0.9, TUB.distance(dining) / 1000),
        ("stół z krzesłami ↔ wypoczynek (przejście z HS O6 do ogrodu)", 0.9, dining.distance(lounge) / 1000),
        ("strefa 1,5 m przed HS O6 wolna od mebli", 0.0, 0.0 if hs6.intersects(unary_union([dining, lounge])) else 1.5),
        ("strefa 1,2 m przed drzwiami kuchni O7 wolna", 0.0, 0.0 if o7.intersects(dining) else 1.2),
        ("słupy pergoli ↔ krzesła", 0.3, posts.distance(dining) / 1000),
        ("słupy pergoli ↔ jacuzzi", 0.5, posts.distance(TUB) / 1000),
        ("meble i jacuzzi w obrysie tarasu", 0.0, 0.0 if not unary_union([dining, lounge, TUB, GRILL]).within(TERR.buffer(1)) else 1.0),
        ("jacuzzi pod pergolą (liście, deszcz)", 0.0, 1.0 if TUB.within(PERGOLA.buffer(150)) else 0.0),
        ("palniki grilla poza dachem pergoli (dym i ciepło do góry)", 0.0, 0.0 if GRILL.intersection(PERGOLA).area > 1 else 1.0),
        ("wejście z chodnika na taras (1,0 × 1,2) wolne", 0.0, 0.0 if box(-1420, -14990, -420, -13790).intersects(unary_union([STORE, GRILL_ST, TUB])) else 1.0),
        ("miejsce postojowe ↔ front ZG (wyjmowanie pojemników)", 1.5, GUEST.distance(ZG) / 1000),
    ]
    out = []
    for nm, req, val in rows:
        if req == 0.0:
            ok = val > 0
            out.append((nm, "—", "tak" if ok else "NIE", ok))
        else:
            out.append((nm, f"{req:.1f}".replace(".", ","), f"{val:.2f}".replace(".", ","), val >= req - 1e-3))
    return out


def play_check():
    rows = []
    for nm, g, z in EQUIP:
        rows.append((nm, z.within(PLAY.buffer(1)), z.area / 1e6))
    ov = []
    sw = EQUIP[0][2]
    for nm, g, z in EQUIP[1:]:
        o = sw.intersection(z).area
        if o > 1:
            ov.append((EQUIP[0][0], nm, o / 1e6))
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
    ntree = len(TREES) + len(CONIF)
    secs = [
        ("S1", "trawnik płd.-zach. (zraszacze turbinowe)", south.area / 1e6, "m²", south.area / 1e6 * Q_ROTOR),
        ("S2", "trawnik płd.-wsch. (zraszacze turbinowe)", southe.area / 1e6, "m²", southe.area / 1e6 * Q_ROTOR),
        ("S3", "trawnik frontowy i pasy boczne (zraszacze wynurzalne)", north.area / 1e6, "m²", north.area / 1e6 * Q_ROTOR),
        ("S4", "rabata zach. RW (linia kroplująca)", bed_a("RW"), "m²", bed_a("RW") * Q_DRIP_M2),
        ("S5", "rabaty płd. RS i wsch. RE (linia kroplująca)", bed_a("RS", "RE"), "m²", bed_a("RS", "RE") * Q_DRIP_M2),
        ("S6", "rabaty frontowe RF1, RF2, wyspa, pas przy garażu, rabata ziołowa (kroplująca)", bed_a("RF1", "RF2", "RISL", "RISL2", "KBED"), "m²",
         bed_a("RF1", "RF2", "RISL", "RISL2", "KBED") * Q_DRIP_M2),
        ("S7", f"drzewa i sosny — {ntree} szt. (2 × bubbler 30 l/h, pierścień kroplujący)", ntree, "szt.", ntree * Q_TREE),
        ("S8", "warzywnik: 3 skrzynie + szklarnia (kroplująca, osobny harmonogram)", veg_a, "m²", veg_a * Q_DRIP_M2),
    ]
    return [(s, d, a, u, q / 1000, q / 1000 <= PUMP_M3H * 0.85) for s, d, a, u, q in secs]


def water_balance():
    hard, beds, hedges, lawn = surfaces()
    day = lawn.area / 1e6 * 4.0 + beds.area / 1e6 * 3.0
    return day / 1000, 6.0 / (day / 1000)


# ---------------------------------------------------------------- elementy (numery na planie E6-01)
ELEMENTS = [  # nr, opis, wymiary, materiał/uwagi, punkt odniesienia (xy)
    (1, "Podjazd i plac przed garażem, spadek 1,5 % do bramy (PB)", "6,9 × 6,8 m", "płyty betonowe 60 × 30 grafit, fuga 3 mm, podbudowa 40 cm", (3250, 3000)),
    (2, "Brama przesuwna samonośna; skrzydło z przeciwwagą odjeżdża na zach. (do x −4,2)", "4,00 m", "aluminium czarne, wypełnienie pełne, napęd + fotokomórki", (2100, YN - 450)),
    (3, "Furtka ze słupkiem: wideodomofon, wrzutnik, numer", "1,00 m", "jak ogrodzenie; zamek elektromagnetyczny FT-Z", (10675, YN - 450)),
    (4, "Dojście do wejścia, spadek ok. 3 % (P153,68 → P153,98, bez stopni)", "1,40 × 10,1 m", "płyty 60 × 60 jasnoszare, obrzeża ukryte", (10675, 1500)),
    (5, "Podest wejściowy na poziomie progu", "5,4 × 1,6 m", "jak dojście; odwodnienie liniowe przy drzwiach", (12300, -3640)),
    (6, "Budynek gospodarczy ZG przy granicy: 5 pojemników, drewutnia 3 mp, szafa na narzędzia", "1,2 × 5,5 m, h 2,4",
     "ściana od granicy pełna; stal czarna + lamele modrzew, dach zielony; wkręty gruntowe", (xW(3800) + 750, 3800)),
    (7, "Plac gospodarczy: dojście do ZG (1,5 m przed pojemnikami) + miejsce postojowe", "2,5 × 5,0 m", "jak podjazd", (-1350, 4000)),
    (8, "Stojak na 3 rowery przy wejściu; 5 rowerów w garażu na hakach", "1,8 × 1,6 m", "stal czarna", (9000, -3550)),
    (9, "Ogrodzenie frontowe pełne h 1,60, słupki z bloczków grafit co ok. 2,4 m", "28 m", "lamele aluminiowe czarne", (16500, YN - 250)),
    (10, "Ogrodzenie panelowe 3D h 1,53 na podmurówce oporowej (ogród +0,4–0,6 m nad terenem sąsiadów)",
     "ok. 107 m", "panel RAL 9005; podmurówka z prefabr. L h 0,6–0,7", (xE(-7000) - 150, -7000)),
    (11, "Chodnik wzdłuż garażu do tarasu (bez stopni)", "1,0 × 14,2 m", "płyty 60 × 40 jasnoszare", (-920, -5200)),
    (12, "Rabata ziołowa przed oknem kuchni (widok z blatu)", "2,05 × 3,4 m", "zioła + lawenda, obrzeże stalowe", (600, -12000)),
    (13, "Stanowisko grilla gazowego wolnostojącego: palniki poza dachem pergoli, kucharz pod pergolą; zimą grill w garażu",
     "1,55 × 1,8 m", "gres; butla w szafce grilla", (-2550, -15700)),
    (14, "Jacuzzi dmuchane Ø 2,0 m na polu wzmocnionym, 1,6 m od grilla", "Ø 2,0, h 0,7", "płyta 12 cm pod wspornikami; pokrywa", (300, -16900)),
    (15, "Stół 200 × 100 na 6–8 osób przed drzwiami kuchni O7", "3,5 × 2,5 m z krzesłami", "pod pergolą", (4100, -16400)),
    (16, "Kanapa przy wyjściu z jadalni (HS O6), 2 fotele, stolik; przed HS 1,5 m wolne", "1,9 × 3,9 m", "meble alu + tkanina outdoor", (7700, -17300)),
    (17, "Pergola bioklimatyczna nad stołem, jacuzzi i strefą kucharza, LED (PG1)", "8,1 × 4,1 m, h 2,60",
     "alu RAL 7024 (jak obróbki dachu); 4 słupy + belka na ścianie kuchni", (1700, -14400)),
    (18, "Tarasik 1,5 m przy salonie i sypialni: krzesło + stolik przy każdym wyjściu", "9,4 × 1,5 m", "gres jak taras główny", (11000, -18650)),
    (19, "Skrzynia-siedzisko na poduchy i pokrywę jacuzzi (poza wejściem z chodnika)", "1,35 × 0,55 m", "modrzew / HPL", (820, -14120)),
    (20, "Plac zabaw: huśtawka podwójna, wieża z piaskownicą pod podestem, zjeżdżalnia na płn. (dojście po trawniku)", "7,6 × 8,0 m",
     "kora placowa 30 cm, obrzeże gumowe; strefy EN 1176 w obrysie", (-1500, -26000)),
    (21, "Warzywnik: 3 skrzynie podwyższone h 0,7 (płd.), ścieżki żwirowe, kran deszczówki ZO4", "6,0 × 5,8 m", "skrzynie stal corten / modrzew 120 × 225", (19200, -30900)),
    (22, "Szklarnia na płn. skraju warzywnika (kalenica E–W, nie zacienia skrzyń)", "3,8 × 2,5 m", "aluminium + szkło hartowane 4 mm, cokół na nasypie", (19900, -27950)),
    (23, "Kompostownik 2-komorowy obok warzywnika", "1,2 × 2,0 m", "modrzew, dno z siatki", (15800, -31150)),
    (24, "Trawnik z rolki na nawiezionym terenie (bez stopni i skarp), robot koszący", "—", "przejazdy robota ≥ 0,9 m", (6000, -27500)),
    (25, "Rabata zach.: graby kolumnowe (osłona tarasu i jacuzzi) + trawy; przy garażu białe hortensje", "1,5 m", "graby 1,1 m od granicy", (xW(-21000) + 900, -21000)),
    (26, "Rabata płd. z parą brzóz 'Doorenbos' na osi widoku z salonu", "1,5 / 4,2 m", "miskant od pola, kocimiętka, szałwia", (11500, -30300)),
    (27, "Rabata wsch.: graby kolumnowe naprzeciw sypialni (osłona od okien sąsiada), hortensje, maliny", "1,5 m", "", (xE(-9000) - 900, -9000)),
    (28, "Rabata frontowa: kolumnowe sosny + hortensje 'Limelight' (model inwestora)", "1,8 m", "", (17000, 6200)),
    (29, "Zbiornik deszczówki ZD 6 m³ (przesunięty poza taras) + skrzynki rozsączające", "Ø 2,2 m", "właz w trawniku", (ZD_C[0], ZD_C[1])),
    (30, "Zbiornik szczelny 10 m³ (PW IS), właz Ø 600 w trawniku", "3,2 × 2,8 m", "wąż wozu przez furtkę", (18800, 3600)),
    (31, "Wyspa frontowa: sosna kolumnowa, białe hortensje, rozplenica", "2,8 × 3,9 m", "", (8100, 5000)),
    (32, "Od wsch.: tylko opaska, trawnik i rabata (bez ścieżek)", "—", "opaska grys 0,5 m", (19700, -12000)),
]
SECTIONS = [("A", (11500, -17400), (11500, -21000)), ("B", (-4500, -16200), (5600, -16200)), ("E", (6000, -30600), (6000, -33200))]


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
                trench=(old_len, new_len), search=(n_c, best), water=water_balance(), layout=layout_check(), fill=fill_volume())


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
    for r in pr:
        print("   ", r[0], r[1], round(r[2], 2))
    print("przegląd siatki:", s["search"][0], "pozycji; najlepsza trójka", s["search"][1][1:], "suma", round(s["search"][1][0] / 1000, 1))
    print("rowy solanki: stare", round(s["trench"][0], 1), "m, nowe", round(s["trench"][1], 1), "m")
    for r in s["k12"]:
        print("K12", r)
    for r in s["layout"]:
        print("TARAS", r)
    print("plac zabaw:", s["play"])
    for r in s["glare"][0]:
        print("olśnienie", r)
    print("min. odl. opraw od granicy:", min(s["glare"][1], key=lambda r: r[1]))
    for r in s["irr"]:
        print("nawadnianie", r)
    print("woda: doba upału %.2f m³, ZD 6 m³ wystarcza na %.1f dnia" % s["water"])
    print("nasyp: pow. %.0f m², objętość ok. %.0f m³, humus %.0f m³" % s["fill"])
    from collections import Counter
    c = Counter(p[0] for p in plantings())
    print("rośliny:", dict(c))
