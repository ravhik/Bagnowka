# -*- coding: utf-8 -*-
"""E6 — koncepcja ogrodu: model (geometria stref, nawierzchnie, mała architektura, rośliny, sieci, słupki z gniazdami i kranami,
nowe położenie sond PC) + kontrole automatyczne (PBC, sondy S-01, kolizje K12, odstępy na tarasie, plac zabaw EN 1176, rzędne
deszczówki, zasięg gniazd). Układ osi 1/A [mm]; ±0,00 = 154,00 m n.p.m. (PB Z01).
Nawadnianie (zraszacze, symulacja opadu, hydraulika): e6_naw.py. Oświetlenie (oprawy, sceny, obliczenia): e6_osw.py.
Rev. D (2026-12-11) wg notatek inwestora na arkuszu E6-01 rev. C i polecenia z czatu: kostka do ogrodzenia zach. ze śmietnikiem
i drewutnią; taras do linii chodnika; pergola od linii chodnika do ściany salonu, nad grillem; plac zabaw 6 × 6 z gajem brzozowym
za nim (później palenisko); bez wyspy z brzozami na trawniku; deszczówka przy szklarni; 4 słupki z gniazdami, 3 krany;
oświetlenie warstwowe bez słupków na trawniku i bez kinkietów na froncie.
Rev. E (2026-12-12) wg uwag inwestora do rev. D: mniejsze rabaty i 3 brzozy zamiast 5 przy placu zabaw; trawnik z prostokątów (T + pasy
boczne), dwa „pokoje” w narożach płd. (plac zabaw, warzywnik) o jednej linii; bez grabów i świateł przy ślepej ścianie sypialni;
światło roślin równomiernie po obwodzie; 4 sekcje nawadniania zamiast 8; strefa wejścia przeprojektowana (dojście 1,80, podest poza
łukiem drzwi, rowery poza wnęką — w rev. D zasłaniały doświetle Dz1-d, dziedziniec ze świdośliwą na tle ściany garażu).
Źródła: PB Z01/A01/A07 (tarasy P153,98, pas tynku +2,30…+3,53, wnęka wejściowa z podsufitką +2,30), szkic inwestora,
PW IS S-01 (site.py), rev2 E-TEREN (Punkty/Obwody.csv), brief Q32–Q37."""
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
GATE = (1400, 5400)                      # brama wjazdowa przesuwna samonośna 4,00; skrzydło + przeciwwaga (1,6) odjeżdżają na zach. do x −4,2
WICKET = (10175, 11175)                  # furtka 1,00
ISLAND = box(7200, 1880, 9775, YN - FENCE_IN)          # wyspa przy furtce: od połączenia z podjazdem do ogrodzenia
DRIVE = unary_union([box(300, 380, 7200, YN - FENCE_IN), box(7200, 380, 9775, 1880)])     # podjazd + połączenie 1,5 m z dojściem wzdłuż linii garażu
XW0 = xW(3600) + FENCE_IN                # lico ogrodzenia zach. przy ZG
# ZG — śmietnik i drewutnia przy granicy zach., na kostce (uwaga inwestora): od bramy pojemniki, dalej drewno i narzędzia
ZG_BINS = box(XW0, 3450, XW0 + 900, 6750)          # wiata na 5 pojemników 240/120 l, h 1,45, klapy + drzwiczki, dach zielony
ZG_WOOD = box(XW0, 1450, XW0 + 1200, 3450)         # drewutnia 2,0 × 1,0 × 1,8 ≈ 3,6 mp, h 2,2
ZG_TOOLS = box(XW0, 500, XW0 + 1200, 1450)         # szafa na narzędzia ogrodowe, h 2,2
ZG = unary_union([ZG_BINS, ZG_WOOD, ZG_TOOLS])
YARD = box(XW0, 380, 300, YN - FENCE_IN).difference(ZG)   # kostka do ogrodzenia (uwaga inwestora)
GUEST = box(-2600, 1500, -100, 6500)                       # miejsce postojowe 2,5 × 5,0 (N–S); ≥ 1,5 m wolne przed ZG
PASS = box(-1420, 380, 300, 1500)
FPATH = box(9775, -2140, 11575, YN - FENCE_IN)              # dojście 1,80 w osi furtki i drzwi (oś x 10,675)
LAND = box(8040, -4440, 13430, -2140)                       # podest 5,39 × 2,30: wnęka 1,11 + 1,19; 1,27 m wolne poza łukiem drzwi
NICHE = box(8040, -4440, 13430, -3330)                     # wnęka wejściowa pod pasem tynku, podsufitka +2,30
DOOR_HINGE, DOOR_LEAF = (11192, -4440), 1033               # Dz1 otwierane na zewnątrz, zawias przy ościeżu wsch. (K01)
SIDELIGHT = ((9280, -4440), (10080, -4440))                 # doświetle stałe Dz1-d 0,80 na zach. od drzwi
BIKE_PAD = box(11575, -2140, 13430, -40)                    # stojak na 3 rowery prostopadle do dojścia (z wnęki: zasłaniały doświetle)
BIKE_HEDGE = box(11575, -40, 13430, 460)                    # grab formowany h 1,0 — zasłania rowery od furtki
WPATH = box(-1420, -13790, -420, 380)    # chodnik wzdłuż garażu aż do tarasu (w poziomie tarasu)
KBED = box(-420, -13440, 1630, -10370)    # rabata ziołowa przed oknem FIX kuchni O1
KGRAV = box(-420, -13790, 1630, -13440)   # pas żwirowy 0,35 za grillem (odstęp od ziół), w nim słupek SL3
T_MAIN = box(-1420, -19400, 8830, -13790)          # taras główny do linii chodnika (uwaga inwestora)
T_BAND = box(8830, -19400, 18700, -17900)          # tarasik 1,5 m przy salonie i sypialni, do linii opaski wsch. (prosta krawędź trawnika)
TERR = unary_union([T_MAIN, T_BAND]).difference(BLD)
STEPS = {}
PERGOLA = box(-1420, -17900, 8830, -13790)         # 10,25 × 4,11: od linii chodnika do ściany salonu, do linii elewacji ogrodowej
PERG_POSTS = [(-1360, -13850), (-1360, -17840), (2500, -17840), (5700, -17840)]   # + belka na ścianie kuchni/jadalni i naroże salonu
PERG_H = (2550, 2800)                              # spód / wierzch belki nad tarasem (pod pasem tynku +3,53, nad nadprożami +2,30)
GRILL = box(450, -14450, 1850, -13850)             # grill gazowy wolnostojący 1,4 × 0,6, tyłem do pasa żwirowego
GRILL_HOT = box(780, -14450, 1520, -13850)         # korpus z palnikami (półki boczne zimne)
GRILL_ST = box(450, -15250, 1850, -14450)          # miejsce kucharza 0,8 m
TUB_C, TUB_R = (-100, -16760), 1000                # jacuzzi dmuchane Ø 2,0 pod pergolą, między grillem a stołem
TUB = Point(*TUB_C).buffer(TUB_R)
TUB_FIELD = box(-1200, -17860, 1000, -15660)       # pole wzmocnione (płyta 12 cm)
TABLE = box(3100, -17000, 5100, -16000)            # stół 200 × 100 na 6–8 osób
SOFA = box(7950, -17500, 8800, -15600)             # kanapa przy ścianie salonu; gniazda po obu stronach
ARMCH = [box(6950, -16150, 7750, -15350), box(6950, -18050, 7750, -17250)]
COFFEE = box(7050, -17100, 7650, -16300)
STORE = box(4480, -14350, 5680, -13850)            # skrzynia-siedzisko (poduchy, pokrywa jacuzzi) przy lamelach między O7 i O6
HERBS = KBED
BAND_SEATS = [(box(12950, -19250, 13650, -18550), (13950, -18300)), (box(16500, -19250, 17200, -18550), (17600, -18300))]
Y_ROOM = -24780                                   # wspólna linia „pokoi” w narożach płd.: plac zabaw (zach.) i warzywnik (wsch.)
Y_SBED = -30780                                   # krawędź rabaty płd. 1,5 m
PLAY = box(-2750, Y_SBED, 3250, Y_ROOM)            # 6,0 × 6,0 — przy rabacie z brzozami (zach.) i rabacie płd.; później palenisko
FIRE_C = (1250, -27780)                            # przyszła misa ogniowa Ø 0,8 (≥ 4,5 m od brzóz)
LOGS = [(2450, -25700), (2650, -26700), (2700, -27700), (2600, -28700)]   # pnie do skakania, później siedziska
VEG = box(16600, yS(16600) + 150, xE(Y_ROOM) - 150, Y_ROOM).intersection(PLOT)
TECH = box(15200, -30150, 16600, Y_ROOM)           # pas techniczny żwirowy: właz ZD, NAW, SL4 — bez pokryw w trawniku
FRUIT = box(16600, -26200, xE(-25500) - 150, Y_ROOM)   # pas malin na płn. skraju warzywnika (szklarnia zostaje 4 m od sondy SG3)
GREENH = box(18000, -29200, 21800, -26700)         # szklarnia 3,8 × 2,5 na płn. skraju warzywnika
RAISED = [box(16900, -32050, 18100, -29800), box(18700, -32050, 19900, -29800), box(20500, -32050, 21700, -29800)]
COMPOST = box(15200, yS(15900) + 150, 16600, -30150)
BIKES = [(12500, -1790), (12500, -1090), (12500, -390)]   # środki rowerów, ustawione wsch.–zach. (koło przy krawędzi dojścia)
ROBOT = box(-3850, -900, -3150, -100)              # stacja robota na trawniku przy SL1
ACZ = box(18200, -10850, 18550, -9950)             # jednostka zewn. klimatyzacji AC-Z na wsporniku (rev2)
SZ_TANK = box(18800 - 1600, 3600 - 1400, 18800 + 1600, 3600 + 1400)
ZD_C, ZD_R = (15900, -27900), 1100                 # zbiornik deszczówki przy szklarni, właz w pasie technicznym (WS)
ZD_C_OLD = tuple(src.SITE["RAIN_TANK"]["c"])
CRATES = box(8800, -30300, 14000, -28300)          # RZ: płaskie drenaże rozsączające 3 × 5,2 m (przelew ZD) pod trawnikiem
CRATES_OLD = box(*src.SITE["CRATES"])
WATER_X = src.SITE["WATER_X"]


# rabaty wzdłuż ogrodzeń + front — pasy po skosie granicy (xW/xE/yS)
def strip_w(y0, y1, a=150, b=1650):
    return Polygon([(xW(y1) + a, y1), (xW(y1) + b, y1), (xW(y0) + b, y0), (xW(y0) + a, y0)])


def strip_e(y0, y1, a=150, b=1650):
    return Polygon([(xE(y1) - b, y1), (xE(y1) - a, y1), (xE(y0) - a, y0), (xE(y0) - b, y0)])


def strip_s(x0, x1, a=150, b=1650):
    return Polygon([(x0, yS(x0) + a), (x1, yS(x1) + a), (x1, yS(x1) + b), (x0, yS(x0) + b)])


RW = strip_w(Y_ROOM, 380)                                    # zach. 1,5 m: od placu gospodarczego do placu zabaw
GROVE = Polygon([(xW(Y_ROOM) + 150, Y_ROOM), (-2750, Y_ROOM), (-2750, Y_SBED), (xW(Y_SBED) + 150, Y_SBED)])   # 2,5 m przy placu: 3 brzozy
RS = strip_s(xW(-31500) + 150, 15200)                        # płd. 1,5 m: od granicy zach. do warzywnika (za placem zabaw też)
RE = strip_e(Y_ROOM, 5400)                                   # wsch. 1,5 m: od rabaty frontowej do warzywnika
RF1 = box(13430, 5400, xE(6000) - 150, YN - FENCE_IN)        # wzdłuż ogrodzenia frontowego (model: kolumnowe iglaki + białe hortensje)
RF2 = box(11575, 460, 13430, YN - FENCE_IN)                 # aleja wsch. przy dojściu; krawędź = lico skrzydła wsch. (x 13,43)
RISL = ISLAND
RISL2 = box(8040, -2140, 9775, 380)                         # dziedziniec: świdośliwa kolumnowa na tle ślepej ściany garażu
BEDS = {"RW": RW, "GAJ": GROVE, "RS": RS, "RE": RE, "RF1": RF1, "RF2": RF2, "RISL": RISL, "RISL2": RISL2, "KBED": KBED, "ZB": BIKE_HEDGE,
        "OWOC": FRUIT}
HEDGES = {"ZB": LineString([(11575, 210), (13430, 210)])}     # grab formowany przy stojaku rowerowym
HEDGE_W = 500

# ---------------------------------------------------------------- sondy PC (S-01) — nowe położenie
PROBES_OLD = dict(src.SITE["SONDY"])
PROBES = {"SG1": (2500, -22600), "SG2": (10500, -22600), "SG3": (18500, -22600)}   # rząd 3,2 m od tarasu (bez zmian od rev. C)
SOL_IN_OLD, SOL_IN = src.SITE["SOL_IN"], (1400, -9880)
COLL_OLD, COLL = src.SITE["COLL"], (1400, -22600)
BRINE = [[PROBES["SG3"], PROBES["SG2"], PROBES["SG1"], COLL], [COLL, SOL_IN]]
BRINE_OLD = [[PROBES_OLD["SG1"], (1800, -21500), COLL_OLD], [PROBES_OLD["SG2"], (10000, -21500), COLL_OLD],
             [PROBES_OLD["SG3"], (17800, -21500), (10000, -21500)], [COLL_OLD, SOL_IN_OLD]]

# ---------------------------------------------------------------- deszczówka: dwa kolektory schodzą się przy szklarni
RS_PTS = {"RS1": (-450, 450), "RS2": (8200, 450), "RS3": (-450, -9750), "RS4": (18250, -3400), "RS5": (18250, -13300),
          "RS6": (18250, -17950), "RS7": (8650, -17950), "RS8": (8650, -13450), "RS9": (2300, -13450), "RS10": (7950, -3500)}
RAIN_A = [(8200, 450), (8200, 1150), (10500, 1150), (10500, -2600), (18900, -2600), (18900, -18700), (14500, -18700), (14500, -27900), (14800, -27900)]
RAIN_B = [(-450, 450), (-1200, 450), (-1200, -9750), (-2100, -9750), (-2100, -18700), (14500, -18700)]
RAIN_BR = [[(-450, -9750), (-1200, -9750)], [(2300, -13450), (2300, -14100), (3300, -15000), (3300, -18700)], [(8650, -13450), (8650, -18700)],
           [(18250, -3400), (18900, -3400)], [(18250, -13300), (18900, -13300)], [(18250, -17950), (18900, -17950)], [(7950, -3500), (8200, -3200), (8200, -2600), (10500, -2600)],
           [(-1360, -17840), (-2100, -17840)]]                      # odwodnienie pergoli słupem
RAIN_OVER = [(14800, -28300), (14000, -28700)]
RAIN_OLD = [[(18250, -3400), (18250, -2600), (8200, -2600), (8200, 1200), (-1200, 1200), (-1200, -18200), (-1800, -18200)],
            [(18250, -13300), (18250, -18700), (-1800, -18700)], [(8650, -13450), (8650, -18700)], [(2300, -13450), (2300, -18700)]]
GW_HIGH = 152.40                        # wysoki poziom wody gruntowej: teren pierwotny ok. 153,40 − 1,0 (PW K)

# ---------------------------------------------------------------- woda: linia ogrodowa (sieć) i deszczówka (pompa DZ-P)
SO_OLD, SO = src.SITE["SO"], (400, -10120)
SLUPKI = {  # słupki ogrodowe: gniazda + kran (decyzja inwestora) — wszystkie w rabacie lub żwirze, żaden na trawniku
    "SL1": dict(xy=(-4150, 150), name="przy drewutni", sock="2 × 230 V (w tym stacja robota)", tap="ZO1", water="wodociąg"),
    "SL2": dict(xy=(3900, -31350), name="przy placu zabaw (później palenisko)", sock="2 × 230 V", tap=None, water=None),
    "SL3": dict(xy=(100, -13610), name="przy grillu", sock="2 × 230 V + osobne gniazdo jacuzzi 16 A", tap="ZO2", water="wodociąg"),
    "SL4": dict(xy=(15500, -26750), name="przy szklarni", sock="2 × 230 V + zasilanie szklarni", tap="ZO3", water="deszczówka"),
}
NAW_OLD, NAW = src.SITE["NAW"], (16200, -26850)
ZO_OLD = {"ZO1": (5200, 2600), "ZO2": (8200, -19300), "ZO3": (-3200, -11500)}
ZO = {v["tap"]: v["xy"] for v in SLUPKI.values() if v["tap"]}
GARDEN_OUT = (400, -9880)
GARDEN_LINES = [[GARDEN_OUT, SO], [SO, (400, -13300), (100, -13610)], [SO, (-1750, -10120), (-1750, 150), (-4150, 150)]]
DOL_LINE = [(0, -9880), (0, -10400), (-2400, -10400), (-2400, -20000), (14200, -20000), (14200, -27500), (14850, -27500)]
SEWER_OLD = [(11900, -4280), (12300, -3300), (12300, 3600), (17200, 3600)]
SEWER = [(11900, -4280), (11900, -2700), (13800, -800), (13800, 3600), (17200, 3600)]   # rev. E: 1,5 m od naroża skrzydła wsch., poza aleją hortensji

# ---------------------------------------------------------------- zasilanie: trasy kablowe i punkty
CABLES = {  # trasy (rury osłonowe DVK w jednym wykopie, gł. 0,7–0,8 m)
    "K-Z": [(-420, -7000), (-2700, -7000), (-2700, 150), (-4150, 150)],
    "K-P": [(-2700, -7000), (-2700, -20300), (13900, -20300), (13900, -26750), (15500, -26750)],
    "K-SL2": [(3900, -20300), (3900, -31350)],
    "K-SL3": [(-200, -9870), (-200, -13610), (100, -13610)],
    "K-F": [(8600, -4440), (8600, -1900), (11700, -1900), (11700, 5600), (19400, 5600)],
    "K-F2": [(11700, 4400), (8300, 4400)],                          # pod dojściem w rurze osłonowej: sosna na wyspie
}
W19 = (5080, -13790)
GN = [  # gniazda na elewacji — tylko miejsca wskazane przez inwestora
    ("GN-W1", (8040, -3900), "wnęka wejściowa, ściana boczna (lico garażu), na lewo od doświetla: podwójne IP44 z klapką h 0,40; jedno stałe, drugie sterowane (świąteczne)"),
    ("GN-W2", (11700, -4440), "wnęka wejściowa, prawa strona drzwi: jak GN-W1"),
    ("GN-K1", (8830, -15400), "taras, po lewej stronie kanapy: podwójne IP44 z klapką h 0,45"),
    ("GN-K2", (8830, -17690), "taras, po prawej stronie kanapy: podwójne IP44 z klapką h 0,45"),
    ("GN-T", (5080, -13790), "między oknami kuchni (O7) i jadalni (O6), w polu lameli: podwójne IP44 h 1,10 nad skrzynią"),
]
EPTS = GN + [
    ("W19", W19, "zasilanie pergoli: puszka IP65 3F pod belką h 2,50 (silniki dachu, LED, rolety ZIP, promiennik, girlanda, głośniki)"),
    ("ROB", (-3500, -500), "stacja robota koszącego, zasilana ze słupka SL1"),
    ("BW", (1600, 6890), "napęd bramy przesuwnej + fotokomórki"),
    ("FT/VD", (10055, 7270), "słupek furtki: zamek FT-Z, wideodomofon, wrzutnik LIST, podświetlany numer domu"), ("ZK/FO", (-4910, 6970), "złącze OSD i wejście światłowodu w słupku narożnym"),
    ("SZ", (18800, 3600), "sonda poziomu szamba"), ("DZ-P", ZD_C, "pompa i pływak w zbiorniku deszczówki"), ("NAW", NAW, "8 elektrozaworów 24 V AC"),
    ("GRUNT", (9900, -20400), "czujnik wilgotności gruntu w środku trawnika, poza słońcem odbitym od szyb")]

# ---------------------------------------------------------------- rośliny
# kod: (łacina, polska, warstwa, wielkość przy sadzeniu, H docelowa [m], szer. [m], rozstaw [m], woda gruntowa, strefa USDA, uwagi, rgb)
PLANTS = {
    "D1": ("Betula utilis 'Doorenbos'", "brzoza himalajska 'Doorenbos'", "drzewa", "wielopniowa 300–350 cm, balot", 11.0, 5.0, 3.6,
           "dobrze (gleby wilgotne)", "5 (−29 °C)", "3 szt. przy placu zabaw (cień popołudniowy); biała kora podświetlana; ≥ 4 m od sond, pnie ok. 2 m od granicy", (168, 198, 140)),
    "D4": ("Amelanchier alnifolia 'Obelisk'", "świdośliwa olcholistna 'Obelisk'", "drzewa kolumnowe", "wielopniowa 200–250 cm, balot", 5.0, 1.8, 1.8,
           "dobrze", "4 (−34 °C)", "dziedziniec wejściowy na tle ślepej ściany garażu: kwiaty IV, owoce VI (jadalne), jesień pomarańczowa; nietrująca", (176, 196, 150)),
    "D3": ("Carpinus betulus 'Frans Fontaine'", "grab pospolity kolumnowy 'Frans Fontaine'", "drzewa kolumnowe", "ugałęziony od ziemi 250–300 cm, balot", 8.0, 2.0, 1.7,
           "dobrze", "4 (−34 °C)", "zach.: osłona tarasu i jacuzzi od sąsiada; 1,1 m od granicy (korona w obrysie)", (110, 150, 86)),
    "Z1": ("Carpinus betulus", "grab pospolity — żywopłot formowany", "żywopłot", "60–80 cm, 3 szt./m", 1.0, 0.5, 0.33,
           "dobrze", "4 (−34 °C)", "osłona stojaka rowerowego od furtki; liście zostają zimą (brązowe)", (96, 132, 74)),
    "K1": ("Pinus sylvestris 'Fastigiata'", "sosna pospolita kolumnowa 'Fastigiata'", "kolumny iglaste", "175–200 cm, balot", 6.0, 1.5, 2.0,
           "dobrze (piaski)", "2 (−46 °C)", "kolumnowe iglaki z modelu inwestora; nietrująca (zamiast tui)", (88, 120, 100)),
    "K2": ("Pinus mugo 'Mops'", "sosna górska 'Mops' (kula)", "kule iglaste", "C10, Ø 40–50", 0.8, 0.9, 1.0,
           "dobrze", "2 (−46 °C)", "zimozielony rytm alei przy dojściu; nietrująca", (70, 104, 76)),
    "KR1": ("Hydrangea paniculata 'Limelight'", "hortensja bukietowa 'Limelight'", "krzewy", "C10, 60–80 cm", 1.8, 1.5, 2.0,
            "dobrze", "4 (−34 °C)", "u stóp sosen przy ogrodzeniu frontowym; kwitnie VII–IX, cięcie III", (196, 214, 170)),
    "KR2": ("Hydrangea arborescens 'Annabelle'", "hortensja krzewiasta 'Annabelle'", "krzewy", "C5, 40–60 cm", 1.2, 1.2, 1.1,
            "dobrze", "3 (−40 °C)", "białe hortensje z modelu: aleja przy dojściu (parami), pas przy garażu, rabata wsch.", (214, 224, 196)),
    "T1": ("Calamagrostis × acutiflora 'Karl Foerster'", "trzcinnik ostrokwiatowy", "trawy", "C3", 1.5, 0.5, 0.6,
           "dobrze", "4 (−34 °C)", "pionowy rytm wzdłuż ogrodzeń, cięcie III", (206, 190, 140)),
    "T2": ("Miscanthus sinensis 'Kleine Silberspinne'", "miskant chiński 'Kleine Silberspinne'", "trawy", "C5", 1.4, 1.0, 1.0,
           "dobrze", "5 (−29 °C)", "osłona od pola (płd.), tło widoku z salonu; kwitnie wcześnie (VIII)", (184, 178, 132)),
    "T3": ("Pennisetum alopecuroides 'Hameln'", "rozplenica japońska 'Hameln'", "trawy", "C2", 0.6, 0.6, 0.5,
           "średnio (bez zastoisk)", "5 (−29 °C)", "wyspa frontowa", (200, 186, 150)),
    "T4": ("Molinia caerulea 'Moorhexe'", "trzęślica modra 'Moorhexe'", "trawy", "C2", 0.7, 0.4, 0.45,
           "bardzo dobrze (mokre)", "4 (−34 °C)", "przód rabaty zach.", (176, 170, 120)),
    "T5": ("Deschampsia cespitosa 'Goldtau'", "śmiałek darniowy 'Goldtau'", "trawy", "C2", 0.6, 0.5, 0.45,
           "bardzo dobrze", "4 (−34 °C)", "pod grabami i brzozami (półcień)", (190, 182, 128)),
    "B1": ("Nepeta × faassenii 'Walker's Low'", "kocimiętka Faassena", "byliny", "P11 / C2", 0.6, 0.6, 0.5,
           "średnio", "4 (−34 °C)", "kwitnie V–IX", (160, 156, 204)),
    "B2": ("Salvia nemorosa 'Caradonna'", "szałwia omszona 'Caradonna'", "byliny", "P11", 0.5, 0.4, 0.4,
           "średnio", "4 (−34 °C)", "", (130, 110, 180)),
    "B3": ("Geranium 'Rozanne'", "bodziszek 'Rozanne'", "byliny", "P11", 0.5, 0.6, 0.5, "dobrze", "5 (−29 °C)", "okrywa pod brzozami i grabami", (150, 160, 210)),
    "T6": ("Hakonechloa macra", "hakonechloa smukła", "trawy", "C2", 0.4, 0.5, 0.45, "dobrze", "5 (−29 °C)",
           "pod świdośliwą (cień płn.); zamiast funkii z rev. D (funkia trująca dla psa)", (168, 190, 120)),
    "B6": ("Alchemilla mollis", "przywrotnik miękki", "byliny", "P11", 0.4, 0.5, 0.4, "dobrze", "4 (−34 °C)", "obrzeża rabat", (196, 206, 130)),
    "H1": ("Thymus, Salvia officinalis, Origanum, Allium schoenoprasum, Lavandula 'Hidcote'", "zioła: tymianek, szałwia, oregano, szczypiorek, lawenda",
           "zioła", "P9 / P11", 0.4, 0.4, 0.45, "średnio (przepuszczalne)", "5 (−29 °C)", "rabata przed oknem kuchni; mięta tylko w donicy", (150, 170, 120)),
    "O1": ("Vaccinium corymbosum 'Bluecrop'", "borówka wysoka", "owocowe", "C3", 1.5, 1.2, 0.8, "w skrzyni (kwaśne podłoże)", "5 (−29 °C)",
           "dla dzieci", (120, 140, 170)),
    "O2": ("Rubus idaeus 'Polka'", "malina jesienna 'Polka'", "owocowe", "P11", 1.5, 0.5, 0.5, "dobrze", "4 (−34 °C)", "pas malin na płn. skraju warzywnika, na drucie; bariera korzeniowa 0,4 m", (170, 110, 110)),
}
TREES = [("D3", (xW(y) + 1050, y), f"G{i + 1}") for i, y in enumerate([-10400, -12100, -13800, -15500, -17200])] + \
        [("D1", (xW(y) + dx, y), f"B{i + 1}") for i, (dx, y) in enumerate([(2100, -25900), (1850, -28100), (2100, -30300)])] + \
        [("D4", (8950, -900), "A1")]       # rev. E: bez grabów przy ślepej ścianie sypialni (G6–G9), 3 brzozy zamiast 5
CONIF = [(13950, 6700), (15850, 6700), (17750, 6700), (19650, 6700), (21550, 6700), (7950, 6250)]   # 5 przy ogrodzeniu + 1 na wyspie
EXCL_TREE = unary_union([Point(p).buffer(800) for _, p, _ in TREES] + [Point(p).buffer(700) for p in CONIF])
OG1_XY = [(11850, 950), (11850, 3950)]   # niskie słupki przy dojściu: przed kulami sosny (nie zarosną, hortensje się nie pokładają na nie)
OG5_XY = [(-150, -11900), (-3050, -25150), (500, -31350)]   # grzybki: zioła (widok z kuchni), plac zabaw / palenisko ×2
ALLEY_E = {"K2": [(12450, 950), (12450, 3950), (12450, 6850)], "KR2": [(12450, 1950), (12450, 2950), (12450, 4950), (12450, 5950)]}
ALLEY_W = {"K2": [(8900, 3950), (8900, 6850)], "KR2": [(8900, 2950), (8900, 4950), (8900, 5950)]}
EXCL_SL = unary_union([Point(v["xy"]).buffer(450) for v in SLUPKI.values()] + [Point(p).buffer(380) for p in OG5_XY + OG1_XY])


def _drifts():
    d = []
    xw = lambda y, o: xW(y) + o
    xe = lambda y, o: xE(y) - o
    ex = unary_union([EXCL_TREE, EXCL_SL])
    # RW — zach. 1,5 m: trzcinnik wzdłuż płotu; przy garażu białe hortensje; przy tarasie graby + śmiałek; dalej miskant i trzęślica
    d.append(("RW", "T1", LineString([(xw(-400, 450), -400), (xw(-9600, 450), -9600)]), 600))
    d.append(("RW", "KR2", LineString([(xw(-1200, 1100), -1200), (xw(-8800, 1100), -8800)]), 1800))
    d.append(("RW", "T5", Polygon([(xw(-9700, 350), -9700), (xw(-9700, 1450), -9700), (xw(-18300, 1450), -18300), (xw(-18300, 350), -18300)]).difference(ex), 450))
    d.append(("RW", "T2", LineString([(xw(-18900, 600), -18900), (xw(-24300, 600), -24300)]), 1000))
    d.append(("RW", "T4", LineString([(xw(-18800, 1250), -18800), (xw(-24300, 1250), -24300)]), 450))
    # GAJ — 3 brzozy w dywanie bodziszka, miskant przy płocie
    d.append(("GAJ", "T2", LineString([(xw(-25000, 550), -25000), (xw(-30500, 550), -30500)]), 1100))
    d.append(("GAJ", "B3", Polygon([(xw(Y_ROOM, 1150), Y_ROOM - 250), (-3000, Y_ROOM - 250), (-3000, Y_SBED + 250), (xw(Y_SBED, 1150), Y_SBED + 250)]).difference(ex), 500))
    # RS — płd. 1,5 m: miskant przy płocie na całej długości (tło placu i widoku z salonu), kocimiętka i szałwia między „pokojami”
    d.append(("RS", "T2", LineString([(-4300, yS(-4300) + 600), (14600, yS(14600) + 600)]), 1000))
    d.append(("RS", "B3", box(-2500, -31450, 2800, -30950).difference(ex), 500))
    d.append(("RS", "B1", box(3700, -31450, 9200, -30950).difference(ex), 500))
    d.append(("RS", "B2", box(9300, -31450, 15000, -30950), 400))
    # RE — wsch. 1,5 m: trzcinnik wzdłuż płotu; hortensje przy froncie; bodziszek w pasie przy domu; miskant naprzeciw salonu (światło)
    d.append(("RE", "T1", LineString([(xe(5200, 450), 5200), (xe(-24300, 450), -24300)]), 600))
    d.append(("RE", "KR2", LineString([(xe(4300, 1100), 4300), (xe(-11000, 1100), -11000)]), 2500))
    d.append(("RE", "B3", Polygon([(xe(-12300, 1500), -12300), (xe(-12300, 900), -12300), (xe(-19300, 900), -19300), (xe(-19300, 1500), -19300)]), 500))
    d.append(("RE", "T2", LineString([(xe(-20000, 1050), -20000), (xe(-24300, 1050), -24300)]), 1050))
    # front: sosny przy płocie, 'Limelight' między nimi — przerwa w osi włazu szamba (wąż wozu przez ogrodzenie)
    for x in (14900, 16800, 20600):
        d.append(("RF1", "KR1", Point(x, 5950), 0))
    d.append(("RF1", "B6", box(13600, 5480, 22000, 5620), 400))
    # aleja przy dojściu: hortensje parami między kulami sosny górskiej, przywrotnik przy krawędzi płyt
    for bed, al, xb in (("RF2", ALLEY_E, 11800), ("RISL", ALLEY_W, 9550)):
        for code, pts in al.items():
            d += [(bed, code, Point(p), 0) for p in pts]
        y0 = 650 if bed == "RF2" else 2100
        d.append((bed, "B6", LineString([(xb, y0), (xb, 7000)]).difference(EXCL_SL.buffer(-100)), 450))
    d.append(("RISL", "T3", box(7400, 2100, 8350, 5450), 500))
    d.append(("RISL2", "T6", RISL2.buffer(-170, join_style=2).difference(Point(8950, -900).buffer(500)), 420))
    d.append(("ZB", "Z1", LineString([(11700, 210), (13330, 210)]), 330))
    d.append(("KBED", "H1", KBED.buffer(-200, join_style=2).difference(Point(-150, -11900).buffer(350)), 450))
    d.append(("VEG", "O1", LineString([(21100, -30300), (21100, -31700)]), 700))
    d.append(("OWOC", "O2", LineString([(16900, -25350), (21900, -25350)]), 500))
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
    out = [(c, p, "drzewa") for c, p, _ in TREES] + [("K1", p, "RF1" if p[0] > 12000 else "RISL") for p in CONIF]
    for bed, code, g, s in _drifts():
        pts = [(g.x, g.y)] if g.geom_type == "Point" else (line_pts(g, s) if g.geom_type in ("LineString", "MultiLineString") else tri_grid(g, s))
        out += [(code, p, bed) for p in pts]
    return out


def hedge_len():
    return {k: v.length for k, v in HEDGES.items()}

# ---------------------------------------------------------------- powierzchnie
def opaska():
    g = BLD.buffer(500, join_style=2).difference(BLD).difference(
        unary_union([TERR, DRIVE, PASS, FPATH, LAND, WPATH, ZG, YARD, KBED, KGRAV, RISL2, BIKE_PAD, BIKE_HEDGE, RF2])).intersection(PLOT)
    return unary_union([g, KGRAV])


def surfaces():
    hard = {
        "podjazd, plac przed garażem i plac gospodarczy do ogrodzenia (kostka betonowa 60 × 30 × 8, grafit)": unary_union([DRIVE, PASS, YARD]).intersection(PLOT),
        "dojście, podest, stojak rowerowy i chodnik wzdłuż garażu (płyty 120 × 60 / 60 × 40, jasnoszare)": unary_union([FPATH, LAND, BIKE_PAD, WPATH]).intersection(PLOT).difference(BLD),
        "tarasy (gres 2 cm 60 × 120 na wspornikach; wariant: deska kompozytowa)": TERR,
        "ścieżki żwirowe w warzywniku i pas techniczny": unary_union([VEG, TECH]).difference(unary_union(RAISED + [GREENH, COMPOST, FRUIT])),
        "opaska żwirowa 0,5 m": opaska(),
        "plac zabaw 6 × 6 — kora placowa 30 cm (później palenisko)": PLAY,
        "śmietnik, drewutnia i narzędzia ZG (dach zielony)": ZG, "szklarnia": GREENH, "kompostownik": COMPOST,
    }
    hedges = unary_union([h.buffer(HEDGE_W / 2, cap_style=2) for h in HEDGES.values()])
    beds = unary_union(list(BEDS.values()) + RAISED).difference(unary_union(list(hard.values()) + [BLD]))
    occupied = unary_union(list(hard.values()) + [BLD, beds])
    lawn = PLOT.buffer(-150, join_style=2).difference(occupied).buffer(-300, join_style=2).buffer(300, join_style=2)
    lawn = unary_union([g for g in (lawn.geoms if lawn.geom_type == "MultiPolygon" else [lawn]) if g.area > 1e6])
    return hard, beds, hedges, lawn


def pbc_balance():
    hard, beds, hedges, lawn = surfaces()
    A = PLOT.area / 1e6
    rows = [("budynek (obrys ścian zewn.)", BLD.area / 1e6, "nie")]
    for k, g in hard.items():
        rows.append((k, g.area / 1e6, "nie"))
    fence = PLOT.area / 1e6 - BLD.area / 1e6 - sum(g.area for g in hard.values()) / 1e6 - beds.area / 1e6 - lawn.area / 1e6
    rows += [("podmurówka i pas przy ogrodzeniu", fence, "nie"), ("rabaty i skrzynie warzywne", beds.area / 1e6, "tak"), ("trawniki", lawn.area / 1e6, "tak")]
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
EQUIP = [  # plac zabaw: (nazwa, obrys, strefa bezpieczeństwa EN 1176-1/-3)
    ("wieża 1,2 × 1,2 z daszkiem, podest h 1,2, piaskownica pod podestem, ścianka wspinaczkowa (w cieniu brzóz po południu)",
     box(-1250, -29280, -50, -28080), box(-2750, -30780, 1450, -26580)),
    ("zjeżdżalnia 2,0 m z wieży na płn. (ślizg w cieniu wieży, wybieg w stronę domu)",
     box(-900, -28080, -400, -26080), box(-1900, -28080, 600, -24080)),
]
FOOTINGS = EQUIP[0][1]


def _probe_obst():
    zd = Point(*ZD_C).buffer(ZD_R)
    return {"budynek": (BLD, 4000), "granica działki": (PLOT.exterior, 4000), "zbiornik ZD": (zd, 3000), "pole rozsączające RZ": (CRATES, 3000),
            "zbiornik szczelny": (SZ_TANK, 3000), "stopy wieży na placu zabaw": (FOOTINGS, 4000), "szklarnia": (GREENH, 4000),
            "stopy pergoli": (unary_union([Point(p).buffer(250) for p in PERG_POSTS]), 4000),
            "ZG": (ZG, 4000), "drzewa (pień)": (unary_union([Point(p).buffer(150) for _, p, _ in TREES] + [Point(p).buffer(150) for p in CONIF]), 4000),
            "słupki SL": (unary_union([Point(v["xy"]).buffer(150) for v in SLUPKI.values()]), 4000),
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

def rain_levels():
    """Rzędne kanalizacji deszczowej [m n.p.m.]: start pod rurą spustową (przykrycie 0,40, Ø110), spadek 1 %; wlot do ZD, przelew, dno RZ."""
    n4 = RAIN_A.index((14500, -18700))
    tail = trench_len([RAIN_A[n4:]])
    la, lb = trench_len([RAIN_A]), trench_len([RAIN_B]) + tail
    z0 = 153.96 - 0.40 - 0.11
    za, zb = z0 - 0.01 * la, z0 - 0.01 * lb
    inlet = min(za, zb)
    over = inlet - 0.05
    rz = over - 0.12
    return dict(la=la, lb=lb, z0=z0, za=za, zb=zb, inlet=inlet, over=over, rz=rz, gw=GW_HIGH, margin=rz - GW_HIGH,
                total=trench_len([RAIN_A, RAIN_B] + RAIN_BR), total_old=trench_len(RAIN_OLD), cover=153.90 - inlet - 0.16)


def k12_check():
    """Kolizje K12: drzewa ↔ rury i zbiorniki, ZG ↔ przyłącze wody, plac zabaw ↔ sieci, jacuzzi ↔ gniazda, słupy pergoli ↔ sieci, słupki."""
    nets = {"przyłącze wody (x = −3,5)": LineString([(WATER_X, YN), (WATER_X, -8900), (-340, -8900)]),
            "solanka (nowa trasa)": unary_union([LineString(p) for p in BRINE]),
            "kanalizacja deszczowa": unary_union([LineString(p) for p in [RAIN_A, RAIN_B] + RAIN_BR[:-1]]),
            "kanalizacja sanitarna": LineString(SEWER), "linia ogrodowa": unary_union([LineString(p) for p in GARDEN_LINES]),
            "dolewka DOL": LineString(DOL_LINE), "kable": unary_union([LineString(p) for p in CABLES.values()]),
            "zbiornik ZD": Point(*ZD_C).buffer(ZD_R), "pole rozsączające RZ": CRATES, "zbiornik szczelny": SZ_TANK}
    rows = []
    for code, p, tid in TREES + [("K1", p, f"K{i + 1}") for i, p in enumerate(CONIF)]:
        for nm, g in nets.items():
            lim = 3.0 if nm not in ("kable", "dolewka DOL", "linia ogrodowa") else 1.5
            d = Point(p).distance(g) / 1000
            if d < lim:
                act = "bariera korzeniowa 0,6 m po stronie sieci" if d >= 1.5 else ("rura osłonowa + bariera 0,6 m" if d >= 0.5 and nm == "kable" else "PRZENIEŚĆ")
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
    zd = Point(*ZD_C).buffer(ZD_R)
    add(ZG, "ZG (śmietnik, drewutnia, narzędzia)", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 0.6, "OK (≥ 0,6 m, wkręty gruntowe)", "PRZENIEŚĆ")
    for k, v in SLUPKI.items():
        add(Point(v["xy"]), f"słupek {k} ({v['name']})", TUB, "brzeg jacuzzi (strefa 1 = 2,0 m, PN-HD 60364-7-702)", 2.0, "OK — poza strefą 1", "PRZENIEŚĆ") if k == "SL3" else None
    add(Point(SLUPKI["SL1"]["xy"]).buffer(150), "słupek SL1", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 0.4, "OK", "PRZENIEŚĆ")
    add(Point(SLUPKI["SL3"]["xy"]).buffer(150), "słupek SL3", nets["solanka (nowa trasa)"], "solanka", 0.7, "OK", "PRZENIEŚĆ")
    add(GRILL_HOT, "korpus grilla (butla w szafce)", Point(SLUPKI["SL3"]["xy"]), "słupek z gniazdami SL3", 0.5, "OK", "PRZENIEŚĆ")
    for nm in ("solanka (nowa trasa)", "kanalizacja deszczowa", "linia ogrodowa", "dolewka DOL"):
        add(TUB_FIELD, "pole pod jacuzzi", nets[nm], nm, 0.3, "OK — nic pod jacuzzi", "PRZENIEŚĆ")
    add(GREENH, "szklarnia (cokół)", zd, "zbiornik ZD", 0.8, "OK", "KOLIZJA")
    add(RAISED[0], "skrzynia warzywna", zd, "zbiornik ZD", 0.5, "OK", "KOLIZJA")
    add(COMPOST, "kompostownik", zd, "zbiornik ZD", 1.0, "OK", "KOLIZJA")
    add(CRATES, "pole rozsączające RZ", PLOT.exterior, "granica działki", 2.0, "OK (≥ 2,0 m)", "PRZENIEŚĆ")
    add(CRATES, "pole rozsączające RZ", BLD, "budynek", 6.0, "OK (≥ 6 m)", "PRZENIEŚĆ")
    add(CRATES, "pole rozsączające RZ", RS, "rabata płd. (korzenie traw)", 0.3, "OK", "PRZENIEŚĆ")
    add(posts, "stopy pergoli", nets["kanalizacja deszczowa"], "kanalizacja deszczowa", 0.5, "OK", "KOLIZJA")
    add(posts, "stopy pergoli", nets["solanka (nowa trasa)"], "solanka", 0.7, "OK", "KOLIZJA")
    add(posts, "stopy pergoli", nets["linia ogrodowa"], "linia ogrodowa", 0.1, "OK (na skrzyżowaniu z chodnikiem)", "KOLIZJA")
    leaf = LineString([(GATE[0] - (GATE[1] - GATE[0]) - 1600, YN - 100), (GATE[1], YN - 100)])
    add(leaf, "brama przesuwna (skrzydło + przeciwwaga po otwarciu)", box(-5510, YN - 400, -4710, YN), "słupek narożny ZK/FO", 0.3, "OK", "KOLIZJA")
    add(ZG, "ZG", leaf, "tor bramy przesuwnej", 0.4, "OK", "KOLIZJA")
    hard, beds, hedges, lawn = surfaces()
    for k, v in SLUPKI.items():
        on = lawn.buffer(-50).contains(Point(v["xy"])) or DRIVE.contains(Point(v["xy"])) or TERR.contains(Point(v["xy"]))
        rows.append((f"słupek {k}", "trawnik / podjazd / taras", Point(v["xy"]).distance(lawn) / 1000, "NA NAWIERZCHNI — PRZENIEŚĆ" if on else "OK — w rabacie lub żwirze"))
    return rows


def layout_check():
    """Odstępy funkcjonalne tarasu i frontu: (opis, wymagane [m], jest [m], OK). Stół: 6 krzeseł na stałe, 2 dostawiane na końcach."""
    ch_n = box(TABLE.bounds[0] + 100, TABLE.bounds[3], TABLE.bounds[2] - 100, TABLE.bounds[3] + 750)
    ch_s = box(TABLE.bounds[0] + 100, TABLE.bounds[1] - 750, TABLE.bounds[2] - 100, TABLE.bounds[1])
    ch_e = box(TABLE.bounds[2], TABLE.bounds[1] + 250, TABLE.bounds[2] + 750, TABLE.bounds[3] - 250)
    ch_w = box(TABLE.bounds[0] - 750, TABLE.bounds[1] + 250, TABLE.bounds[0], TABLE.bounds[3] - 250)
    d8 = unary_union([TABLE, ch_n, ch_s, ch_e, ch_w])
    lounge = unary_union([SOFA, COFFEE] + ARMCH)
    hs6 = box(5820, -13790 - 1500, 8820, -13790)
    o7 = box(3340, -13790 - 1200, 4340, -13790)
    posts = unary_union([Point(p).buffer(60) for p in PERG_POSTS])
    rows = [
        ("korpus grilla ↔ brzeg jacuzzi (ciepło, PVC)", 1.2, GRILL_HOT.distance(TUB) / 1000),
        ("miejsce kucharza 0,8 m ↔ brzeg jacuzzi (przejście za plecami)", 0.6, GRILL_ST.distance(TUB) / 1000),
        ("korpus grilla ↔ ściana kuchni (ocieplenie)", 0.6, GRILL_HOT.distance(BLD) / 1000),
        ("korpus grilla ↔ rabata ziołowa", 0.4, GRILL_HOT.distance(KBED) / 1000),
        ("jacuzzi ↔ krzesła przy stole na 8 osób (przejście)", 0.9, TUB.distance(d8) / 1000),
        ("stół na 8 osób ↔ wypoczynek (droga z HS jadalni do ogrodu)", 0.9, d8.distance(lounge) / 1000),
        ("strefa 1,5 m przed HS jadalni wolna od mebli", 0.0, 0.0 if hs6.intersects(unary_union([d8, lounge, STORE])) else 1.5),
        ("strefa 1,2 m przed drzwiami kuchni wolna", 0.0, 0.0 if o7.intersects(unary_union([d8, STORE])) else 1.2),
        ("skrzynia ↔ krzesła (przejście)", 0.8, STORE.distance(d8) / 1000),
        ("słupy pergoli ↔ krzesła", 0.15, posts.distance(d8) / 1000),
        ("jacuzzi ↔ roleta ZIP zach.", 0.15, (TUB_C[0] - TUB_R - (-1300)) / 1000),
        ("krzesła od płd. mieszczą się przed opuszczoną roletą ZIP", 0.0, 1.0 if d8.bounds[1] >= -17790 else 0.0),
        ("grill, jacuzzi, stół i kanapa pod dachem pergoli", 0.0, 1.0 if unary_union([GRILL, TUB, TABLE, SOFA]).within(PERGOLA) else 0.0),
        ("wejście z chodnika na taras (światło przy słupie pergoli)", 0.85, (1000 - 120 - 0) / 1000),
        ("miejsce postojowe ↔ pojemniki (wyjmowanie)", 1.5, GUEST.distance(ZG_BINS) / 1000),
        ("miejsce postojowe ↔ drewutnia (wózek z drewnem)", 1.2, GUEST.distance(ZG_WOOD) / 1000),
        ("gniazda przy kanapie odsłonięte z obu stron", 0.1, min(abs(-15400 - SOFA.bounds[3]), abs(SOFA.bounds[1] + 17690)) / 1000),
    ]
    out = []
    for nm, req, val in rows:
        if req == 0.0:
            ok = val > 0
            out.append((nm, "—", "tak" if ok else "NIE", ok))
        else:
            out.append((nm, f"{req:.2f}".replace(".", ","), f"{val:.2f}".replace(".", ","), val >= req - 1e-3))
    return out


def entry_check():
    """Strefa furtka → drzwi (arkusz E6-07): (opis, wymagane, jest, OK)."""
    from shapely.geometry import LineString as LS
    swing = Point(*DOOR_HINGE).buffer(DOOR_LEAF).intersection(box(DOOR_HINGE[0] - DOOR_LEAF, DOOR_HINGE[1], DOOR_HINGE[0], DOOR_HINGE[1] + DOOR_LEAF))
    glaz = LS(SIDELIGHT).buffer(10)
    o3 = LS([(12630, -4440), (13400, -4440)]).buffer(10)
    path_len = (YN - FENCE_IN - LAND.bounds[3]) / 1000
    slope = (153.98 - 0.01 * (LAND.bounds[3] - DOOR_HINGE[1]) / 1000 - 153.68) / path_len * 100
    cr = [p for c, p, b in plantings() if b in ("RF2", "RISL") and c in ("KR2", "K2")]
    edge = min(abs(p[0] - (FPATH.bounds[2] if p[0] > 10675 else FPATH.bounds[0])) - PLANTS["KR2" if True else ""][5] / 2 * 1000 for p in cr) / 1000
    beds_len = (RF2.bounds[3] - RF2.bounds[1] + ISLAND.bounds[3] - ISLAND.bounds[1] + RISL2.bounds[3] - RISL2.bounds[1]) / 2
    rows = [
        ("oś dojścia = oś furtki = oś drzwi Dz1 (odchyłka)", 0.0, abs((FPATH.bounds[0] + FPATH.bounds[2]) / 2 - (WICKET[0] + WICKET[1]) / 2) / 1000, "max"),
        ("szerokość dojścia (2 osoby obok siebie, wózek, walizka)", 1.50, (FPATH.bounds[2] - FPATH.bounds[0]) / 1000, "min"),
        ("podest: wolne miejsce poza łukiem drzwi otwieranych na zewnątrz", 1.20, (LAND.bounds[3] - (DOOR_HINGE[1] + DOOR_LEAF)) / 1000, "min"),
        ("spadek dojścia do furtki [%] (bez stopni, wózek)", 5.0, slope, "max"),
        ("stojak rowerowy ↔ przeszklenia wnęki (doświetle Dz1-d, okno O3)", 1.0, BIKE_PAD.distance(unary_union([glaz, o3])) / 1000, "min"),
        ("stojak rowerowy ↔ łuk drzwi", 0.6, BIKE_PAD.distance(swing) / 1000, "min"),
        ("połączenie z podjazdem przy linii garażu (wysiadający z auta)", 1.20, (ISLAND.bounds[1] - 380) / 1000, "min"),
        ("gniazdo GN-W1 poza przeszkleniem", 0.3, Point(GN[0][1]).distance(glaz) / 1000, "min"),
        ("korony hortensji i kul ↔ krawędź płyt (mokre liście, śnieg)", 0.20, edge, "min"),
        ("rabaty po obu stronach na śnieg z dojścia (średnia długość [m])", 5.0, beds_len / 1000, "min"),
        ("świdośliwa ↔ rury (deszczowa, kanalizacja) [m]", 1.5, min(Point(TREES[-1][1]).distance(LS(RAIN_A)), Point(TREES[-1][1]).distance(LS(SEWER)),
                                                              Point(TREES[-1][1]).distance(LS(RAIN_BR[6]))) / 1000, "min"),
        ("świdośliwa ↔ ściana garażu (korona 1,8 m)", 0.85, Point(TREES[-1][1]).distance(BLD) / 1000, "min"),
        ("kanalizacja ↔ naroże skrzydła wsch. (ława)", 1.0, LS(SEWER).distance(Point(13430, -3330)) / 1000, "min"),
    ]
    out = []
    for nm, req, val, kind in rows:
        ok = val <= req + 1e-6 if kind == "max" else val >= req - 1e-3
        out.append((nm, f"{'≤' if kind == 'max' else '≥'} {req:.2f}".replace(".", ","), f"{val:.2f}".replace(".", ","), ok))
    return out


def play_check():
    """Strefa upadku wieży w obrysie kory; wybieg zjeżdżalni (wys. upadku < 0,6 m) może wychodzić na trawnik równy z korą."""
    hard, beds, hedges, lawn = surfaces()
    rows = [(EQUIP[0][0], EQUIP[0][2].within(PLAY.buffer(1)), EQUIP[0][2].area / 1e6, "w obrysie kory"),
            (EQUIP[1][0], EQUIP[1][2].within(unary_union([PLAY, lawn]).buffer(80)), EQUIP[1][2].area / 1e6,
             f"{(EQUIP[1][2].bounds[3] - PLAY.bounds[3]) / 1000:.1f} m wybiegu na trawniku".replace(".", ","))]
    d_tree = min(Point(p).distance(Point(*FIRE_C)) for _, p, _ in TREES) / 1000
    d_bld = BLD.distance(Point(*FIRE_C)) / 1000
    d_plot = PLOT.exterior.distance(Point(*FIRE_C)) / 1000
    return rows, (d_tree, d_bld, d_plot)


def socket_reach(cable=25.0):
    """Najdalszy punkt trawnika od najbliższego gniazda zewnętrznego (kosiarka z przewodem), z obejściem budynku."""
    hard, beds, hedges, lawn = surfaces()
    src_pts = [v["xy"] for v in SLUPKI.values()] + [p for _, p, _ in GN]
    x0, y0, x1, y1 = [int(v) for v in lawn.bounds]
    b = BLD.buffer(-50)
    corners = [c for c in BLD.buffer(200, join_style=2).exterior.coords]
    worst = (0, None, None)
    for x in range(x0 + 250, x1, 1000):
        for y in range(y0 + 250, y1, 1000):
            p = (x, y)
            if not lawn.contains(Point(p)):
                continue
            best = (1e9, None)
            for s in src_pts:
                if not LineString([p, s]).intersects(b):
                    d = math.dist(p, s)
                else:
                    d = min((math.dist(p, c) + math.dist(c, s) for c in corners
                             if not LineString([p, c]).intersects(b) and not LineString([c, s]).intersects(b)), default=1e9)
                if d < best[0]:
                    best = (d, s)
            if best[0] > worst[0]:
                worst = (best[0], p, best[1])
    return worst[0] / 1000, worst[1], worst[2], worst[0] / 1000 <= cable


# ---------------------------------------------------------------- elementy (numery na planie E6-01)
ELEMENTS = [  # nr, opis, wymiary, materiał/uwagi, punkt odniesienia (xy)
    (1, "Podjazd i plac przed garażem, spadek 1,5 % do bramy (PB)", "6,9 × 6,8 m", "kostka betonowa 60 × 30 × 8 grafit, fuga 3 mm, podbudowa 40 cm", (3250, 3000)),
    (2, "Brama wjazdowa przesuwna; skrzydło z przeciwwagą odjeżdża na zach.", "4,00 m", "aluminium czarne, wypełnienie pełne, napęd + fotokomórki", (2100, YN - 450)),
    (3, "Furtka ze słupkiem: wideodomofon, wrzutnik, podświetlany numer", "1,00 m", "jak ogrodzenie; zamek elektromagnetyczny FT-Z", (10675, YN - 450)),
    (4, "Dojście w osi furtki i drzwi, spadek 3 % do furtki, 1 % w poprzek do rabaty", "1,80 × 9,4 m", "płyty 120 × 60 × 8 jasnoszare, półwiązanie w poprzek, obrzeża ukryte", (10675, 2600)),
    (5, "Podest przed wnęką: 1,27 m wolne poza łukiem drzwi (otwierane na zewn.); LED w podsufitce, odwodnienie liniowe przy progu", "5,4 × 2,3 m", "jak dojście", (12300, -3640)),
    (6, "Śmietnik: wiata na 5 pojemników przy ogrodzeniu, 8 m od bramy", "3,3 × 0,9 m, h 1,45", "klapy na siłownikach, drzwiczki; lamele alu czarne, dach zielony", ((ZG_BINS.bounds[0] + ZG_BINS.bounds[2]) / 2, 5500)),
    (7, "Plac gospodarczy na kostce do samego ogrodzenia + miejsce postojowe", "2,5 × 5,0 m", "jak podjazd", (-1350, 4000)),
    (8, "Stojak na 3 rowery prostopadle do dojścia, za grabem formowanym; 5 rowerów w garażu", "1,9 × 2,1 m", "pałąki stal czarna; żywopłot h 1,0", (12500, -1090)),
    (9, "Ogrodzenie frontowe pełne h 1,60, słupki z bloczków grafit co ok. 2,4 m", "28 m", "lamele aluminiowe czarne", (16500, YN - 250)),
    (10, "Ogrodzenie panelowe 3D h 1,53 na podmurówce oporowej", "ok. 107 m", "panel RAL 9005; podmurówka z prefabr. L h 0,6–0,7", (xE(-7000) - 150, -7000)),
    (11, "Chodnik wzdłuż garażu: od drewutni prosto na taras", "1,0 × 14,2 m", "płyty 60 × 40 jasnoszare", (-920, -5200)),
    (12, "Rabata ziołowa przed oknem kuchni (widok z blatu)", "2,05 × 3,1 m", "zioła + lawenda, obrzeże stalowe", (600, -12300)),
    (13, "Grill gazowy wolnostojący pod pergolą (dach uchylony przy grillowaniu); zimą w garażu", "1,4 × 0,6 m", "za nim pas żwirowy 0,35 m od ziół", (1650, -14650)),
    (14, "Jacuzzi dmuchane Ø 2,0 m na polu wzmocnionym, między grillem a stołem", "Ø 2,0, h 0,7", "płyta 12 cm pod wspornikami; pokrywa", TUB_C),
    (15, "Stół 200 × 100 na 6–8 osób", "3,5 × 2,5 m z krzesłami", "pod pergolą", (4100, -16500)),
    (16, "Kanapa przy ścianie salonu, 2 fotele, stolik; gniazda po obu stronach kanapy", "1,9 × 2,7 m", "meble alu + tkanina outdoor", (7350, -16700)),
    (17, "Pergola bioklimatyczna od linii chodnika do ściany salonu, nad grillem", "10,25 × 4,11 m, h 2,80",
     "alu RAL 7024; 3 moduły, 4 słupy; LED, rolety ZIP, promiennik, girlanda, głośniki", (2000, -15400)),
    (18, "Tarasik 1,5 m przy salonie i sypialni: krzesło + stolik przy każdym wyjściu", "9,9 × 1,5 m", "jak taras główny", (11000, -18650)),
    (19, "Skrzynia-siedzisko na poduchy i pokrywę jacuzzi, przy lamelach", "1,2 × 0,5 m", "HPL drewnopodobny; nad nią gniazdo GN-T", (5080, -14100)),
    (20, "Plac zabaw: wieża z piaskownicą pod podestem, zjeżdżalnia, pnie do skakania", "6,0 × 6,0 m", "kora placowa 30 cm, obrzeże gumowe; później palenisko z wypoczynkiem", (1800, -25600)),
    (21, "Warzywnik: 3 skrzynie podwyższone h 0,7, ścieżki żwirowe, pas malin od trawnika", "7,3 × 7,5 m", "skrzynie stal corten 120 × 225", (19200, -30900)),
    (22, "Szklarnia, podświetlana od środka", "3,8 × 2,5 m", "aluminium + szkło hartowane 4 mm, cokół na nasypie", (19900, -27950)),
    (23, "Kompostownik 2-komorowy", "1,4 × 2,1 m", "modrzew, dno z siatki", (15800, -31150)),
    (24, "Trawnik z prostokątów: pas zach. 2,4 m, pas wsch. 2,2 m, front 7,5 × 8,2 m, ogród 24,8 × 5,4 m + 12,0 × 6,0 m", "—", "bez wysp, słupków i pokryw; robot koszący", (9300, -22300)),
    (25, "Rabata zach. 1,5 m: graby kolumnowe przy tarasie, hortensje przy garażu, trawy", "1,5 m", "graby 1,1 m od granicy", (xW(-21000) + 900, -20700)),
    (26, "Rabata z 3 brzozami 'Doorenbos' przy placu zabaw, bodziszek, miskant", "2,5 × 6,0 m", "cień na plac po południu; tło paleniska", (-3700, -27000)),
    (27, "Rabata wsch. 1,5 m: trzcinnik, hortensje przy froncie, miskant naprzeciw salonu", "1,5 m", "bez drzew przy ślepej ścianie sypialni", (xE(-9000) - 900, -9000)),
    (28, "Rabata frontowa: kolumnowe sosny + hortensje 'Limelight'", "1,8 m", "przerwa w osi włazu szamba", (17000, 6200)),
    (29, "Zbiornik deszczówki 6 m³ pod pasem technicznym; właz, zawory i słupek w żwirze", "Ø 2,2 m", "przelew do płaskiego drenażu pod trawnikiem", ZD_C),
    (30, "Zbiornik szczelny 10 m³ (PW IS), właz Ø 600 w trawniku", "3,2 × 2,8 m", "wąż wozu nad ogrodzeniem w osi włazu (4 m)", (18800, 3600)),
    (31, "Wyspa przy furtce: sosna kolumnowa, hortensje i kule sosny (aleja), rozplenica od podjazdu", "2,6 × 5,3 m", "", (8100, 4600)),
    (32, "Rabata płd. 1,5 m: miskant przy ogrodzeniu, kocimiętka i szałwia z przodu", "1,5 m", "tło widoku z salonu", (11000, -31700)),
    (33, "Drewutnia 3,6 mp (sezon kominka)", "2,0 × 1,2 m, h 2,2", "tył i boki ażurowe, dach zielony", ((ZG_WOOD.bounds[0] + ZG_WOOD.bounds[2]) / 2, 2450)),
    (34, "Szafa na narzędzia ogrodowe", "0,95 × 1,2 m, h 2,2", "zamykana, jak drewutnia", ((ZG_TOOLS.bounds[0] + ZG_TOOLS.bounds[2]) / 2, 975)),
    (35, "Stacja robota koszącego", "0,7 × 0,8 m", "zasilanie ze słupka SL1", (-3500, -500)),
    (36, "Słupki SL1–SL4: gniazda, krany przy SL1, SL3, SL4 (arkusz E6-06)", "h 0,60", "stal RAL 7024, w rabatach i żwirze", SLUPKI["SL2"]["xy"]),
    (37, "Dziedziniec wejściowy: świdośliwa kolumnowa na tle ślepej ściany garażu, hakonechloa", "1,7 × 2,5 m", "reflektor rzuca cień korony na ścianę", (8950, -300)),
    (38, "Aleja przy dojściu: hortensje 'Annabelle' parami, kule sosny górskiej, przywrotnik; 2 niskie słupki", "obie strony", "arkusz E6-07", (12450, 2450)),
]
SECTIONS = [("A", (11500, -17400), (11500, -21000)), ("B", (-4500, -16500), (9300, -16500)), ("E", (6500, -30600), (6500, -33200))]


def summary():
    rows, A, pbc, tot = pbc_balance()
    pr, pp = probe_check()
    n_c, best = probe_search()
    return dict(pbc=(rows, A, pbc, tot), probes=(pr, pp), k12=k12_check(), play=play_check(),
                trench=(trench_len(BRINE_OLD), trench_len(BRINE)), search=(n_c, best), layout=layout_check(), fill=fill_volume(),
                rain=rain_levels(), reach=socket_reach(), entry=entry_check())


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    s = summary()
    rows, A, pbc, tot = s["pbc"]
    print(f"działka {A:.1f} m², suma pozycji {tot:.1f}, PBC {pbc:.1f} m² = {pbc / A * 100:.1f} %")
    for r in rows:
        print(f"   {r[0]:90s} {r[1]:7.1f} {r[2]}")
    pr, pp = s["probes"]
    print("sondy:", [r for r in pr if not r[4]] or "wszystkie kryteria OK", pp)
    print("przegląd siatki:", s["search"][0], "pozycji; najlepsza trójka", s["search"][1][1:])
    print("rowy solanki", [round(v, 1) for v in s["trench"]])
    print("deszczówka", {k: round(v, 2) for k, v in s["rain"].items()})
    for r in s["k12"]:
        print("K12", r)
    for r in s["layout"]:
        print("TARAS", r)
    for r in s["entry"]:
        print("WEJŚCIE", r)
    print("plac zabaw:", s["play"])
    print("zasięg gniazd:", s["reach"])
    print("nasyp: pow. %.0f m², objętość ok. %.0f m³, humus %.0f m³" % s["fill"])
    from collections import Counter
    print("rośliny:", dict(Counter(p[0] for p in plantings())))
