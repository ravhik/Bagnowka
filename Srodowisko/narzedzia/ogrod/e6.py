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
Rev. F (2026-12-12) wg drobnych zmian inwestora (PDF „E6_ogrod- drobne zmiany”) i jego listy roślin na front: huśtawka na placu zabaw, 3 drzewa
w literę L, ławka zamiast stojaka rowerowego, krzew przed oknem kuchni, 3 donice na krawędzi tarasu, stacja robota w rabacie, śmietnik na
3 pojemniki + większa drewutnia i domek gospodarczy, GN-W2 na ścianie bocznej wnęki; front: grab 'Fastigiata', kosodrzewina 'Pumilio',
'Limelight', 'Strong Annabelle', lilak 'Palibin', lawenda, świdośliwa Lamarcka, śmiałek darniowy.
Rev. G (2026-12-12) wg zlecenia „Aktualizacja projektu ogrodu — rev. G”: żywopłot formowany ze świerka (L: płd. + ściana zach. gaju), rabata płd. 2,2 / 3,0 m,
rabata zach. poszerzona przy narożniku tarasu, brzozy w dywanie seslerii, ostnicy i szałwii, sesleria jako trawa łącząca, grupy zamiast rzędów, jedna odmiana
grabu ('Frans Fontaine'), skrzynia na truskawki, 5 borówek w kwaśnej rabacie wsch., drenaż RZ odsunięty od żywopłotu, 6 sekcji nawadniania.
Rev. H (2026-12-12) wg korekty inwestora: front — jedno wielopniowe drzewo w świadomie wybranym miejscu (4 warianty: FRONT, zmienna środowiskowa E6_FRONT),
winorośl na szpalerze przy wschodnim ogrodzeniu (wybór z obliczeń słońca, e6_wino.py), maliny usunięte, borówki na ich miejscu.
Źródła: PB Z01/A01/A07 (tarasy P153,98, pas tynku +2,30…+3,53, wnęka wejściowa z podsufitką +2,30), szkic inwestora,
PW IS S-01 (site.py), rev2 E-TEREN (Punkty/Obwody.csv), brief Q32–Q37."""
import math
import os
import random

import numpy as np
from shapely.geometry import Polygon, Point, box, LineString, MultiPolygon
from shapely.ops import unary_union
from shapely.prepared import prep

import src

ZERO = 154.00
REV, DATA = "J", "2026-12-18"          # rev. I: obrys budynku wg PW K, ściemnianie PWM, przepusty (KT-04…KT-16); rev. J: zasilacze LED wg reguły D2 domu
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
# ---------------------------------------------------------------- budynek: lico elewacji wg PW konstrukcji (rev. I, decyzja inwestora 2026-12-18)
# Do rev. H obrys przepisany z PB A01 (BLD_PB_PTS) leżał 40–130 mm dalej od domu niż lico wg PW K. Od rev. I obrys liczy model domu
# (budynek.yaml + architektura.yaml: rdzeń i ocieplenie wg PW K K-2 + 2 cm warstwy wykończeniowej wg PB) — src.obrys_domu().
BLD_PB_PTS = [(-420, 380), (8040, 380), (8040, -4440), (13430, -4440), (13430, -3330), (18200, -3330), (18200, -17900),
              (8830, -17900), (8830, -13790), (2130, -13790), (2130, -9870), (-420, -9870)]
BLD, _OT, TYNK_ZEWN = src.obrys_domu()
BLD_PTS = [(round(x, 1), round(y, 1)) for x, y in list(BLD.exterior.coords)[:-1]]


def _lico(p, kier):
    """Współrzędna lica elewacji: promień z punktu p (poza domem) w kierunku kier (E, W, N, S) do pierwszego przecięcia z obrysem."""
    dx, dy = {"E": (1, 0), "W": (-1, 0), "N": (0, 1), "S": (0, -1)}[kier]
    g = LineString([p, (p[0] + dx * 150000, p[1] + dy * 150000)]).intersection(BLD)
    q = min((c for s in getattr(g, "geoms", [g]) for c in s.coords), key=lambda c: math.dist(c, p))
    return round(q[0] if dx else q[1], 1)


X_GW = _lico((-3000, -5000), "E")      # ściana zach. garażu i 1.14
Y_GN = _lico((3000, 3000), "S")        # ściana płn. garażu (linia garażu od ulicy)
X_GE = _lico((9000, -1000), "W")       # ściana wsch. garażu = bok zach. wnęki wejściowej
Y_WN = _lico((10000, -3000), "S")      # ściana wnęki wejściowej z drzwiami Dz1
X_WE = _lico((12000, -4000), "E")      # bok wsch. wnęki = lico zach. skrzydła wsch. (1.04)
Y_104 = _lico((16000, 0), "S")         # ściana płn. 1.04
X_E = _lico((25000, -15000), "W")      # ściana wsch. przy narożach (EPS 25 cm, PB SZ2)
X_E2 = _lico((25000, -7000), "W")      # ściana wsch. między oknami 1.04–1.06 (EPS 20 cm)
Y_S = _lico((17000, -25000), "N")      # ściana płd. salonu i sypialni przy narożach (EPS 25 cm)
Y_S2 = _lico((13500, -25000), "N")     # ściana płd. między O5 i O4 (EPS 20 cm)
X_SW = _lico((5000, -15000), "E")      # ściana zach. salonu (od tarasu)
Y_JS = _lico((7000, -16000), "N")      # ściana płd. jadalni i filar między O7 i O6
Y_KS = _lico((2700, -16000), "N")      # naroże płd.-zach. kuchni (EPS 25 cm)
X_KW = _lico((0, -11000), "E")         # ściana zach. kuchni (okno O1)
Y_114 = _lico((1000, -12000), "N")     # ściana płd. pom. technicznego 1.14
Y_PN = min(Y_JS, Y_KS)                 # linia tarasu i pergoli przy domu = najbardziej wysunięte lico ściany kuchni i jadalni
_OPIS = {"DG1": ("DG1", "brama garażowa 5,50"), "Dz1": ("Dz1", "drzwi wejściowe"), "O3-1.03": ("O3", "okno 1.03"), "O4-1.04": ("O4", "okno 1.04"),
         "O3-1.04": ("O3", "okno 1.04"), "O3-1.05": ("O3", "okno 1.05 (mleczne)"), "O8-1.06": ("O8", "okno 1.06"), "O4-1.07": ("O4", "okno/drzwi sypialni 1,90"),
         "O2": ("O2", "okno garażu"), "O1": ("O1", "okno FIX kuchni"), "O7": ("O7", "drzwi kuchni 1,00"), "O6": ("O6", "HS jadalnia 3,00"), "O5": ("O5", "HS salon 2,76")}


def _otwory():
    out = []
    for k, s, (x0, y0, x1, y1) in _OT:
        nm, op = _OPIS.get(k, (k, k))
        if s in ("N", "S"):
            yf = _lico(((x0 + x1) / 2, 60000 if s == "N" else -60000), "S" if s == "N" else "N")
            if k == "Dz1":                          # skrzydło 1033 od zawiasu przy ościeżu wsch. (K01, budynek.yaml), doświetle osobno (SIDELIGHT)
                x0, x1 = 11192 - 1033, 11192
            out.append((nm, (x0, yf), (x1, yf), op))
        else:
            xf = _lico((60000 if s == "E" else -60000, (y0 + y1) / 2), "W" if s == "E" else "E")
            out.append((nm, (xf, y1), (xf, y0), op))
    return out


OPENINGS = _otwory()  # id, p0, p1, rodzaj — na licu elewacji


def podklad():
    """Linie podkładu ścian parteru z modelu domu (rdzenie i trzpienie wg PW K, ocieplenie) — zamiast K01 (rev. I)."""
    sc = src.sciany_parteru()
    out = []
    for war in ("rdzen", "ociep"):
        U = unary_union([q for _, _, w, q in sc if w == war]).buffer(1, join_style=2).buffer(-1, join_style=2)
        for P in getattr(U, "geoms", [U]):
            out += [LineString(P.exterior.coords)] + [LineString(r.coords) for r in P.interiors]
    return out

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
DRIVE = unary_union([box(300, Y_GN, 7200, YN - FENCE_IN), box(7200, Y_GN, 9775, 1880)])     # podjazd + połączenie 1,5 m z dojściem wzdłuż linii garażu
XW0 = xW(3600) + FENCE_IN                # lico ogrodzenia zach. przy ZG
# ZG — śmietnik i drewutnia przy granicy zach., na kostce (uwaga inwestora): od bramy pojemniki, dalej drewno i narzędzia
ZG_BINS = box(XW0, 4750, XW0 + 900, 6750)          # rev. F: 3 pojemniki 240 l (zmieszane, papier, plastik), h 1,45, klapy + drzwiczki, dach zielony
ZG_WOOD = box(XW0, 2550, XW0 + 1200, 4750)         # drewutnia 2,2 × 1,0 × 1,8 ≈ 4,0 mp, h 2,2
ZG_TOOLS = box(XW0, 500, XW0 + 1200, 2550)         # domek gospodarczy 2,05 × 1,2, h 2,2 (narzędzia, kosiarka, zimą robot)
ZG = unary_union([ZG_BINS, ZG_WOOD, ZG_TOOLS])
YARD = box(XW0, Y_GN, 300, YN - FENCE_IN).difference(ZG)   # kostka do ogrodzenia (uwaga inwestora)
GUEST = box(-2600, 1500, -100, 6500)                       # miejsce postojowe 2,5 × 5,0 (N–S); ≥ 1,5 m wolne przed ZG
PASS = box(-1420, Y_GN, 300, 1500)
FPATH = box(9775, -2140, 11575, YN - FENCE_IN)              # dojście 1,80 w osi furtki i drzwi (oś x 10,675)
LAND = box(X_GE, Y_WN, X_WE, -2140)                         # podest 5,36 × 2,30: wnęka 1,11 + 1,19; 1,27 m wolne poza łukiem drzwi
NICHE = box(X_GE, Y_WN, X_WE, Y_104)                       # wnęka wejściowa pod pasem tynku, podsufitka +2,30
DOOR_HINGE, DOOR_LEAF = (11192, Y_WN), 1033               # Dz1 otwierane na zewnątrz, zawias przy ościeżu wsch. (K01)
SIDELIGHT = ((9280, Y_WN), (10080, Y_WN))                 # doświetle stałe Dz1-d 0,80 na zach. od drzwi
BENCH_PAD = box(11575, -2140, X_WE, -450)                  # rev. F: miejsce na ławkę przy podeście (zamiast stojaka rowerowego)
BENCH = box(11800, -1050, 13400, -600)                      # ławka 1,60 × 0,45 z oparciem, plecami do lilaków, przodem do drzwi
WPATH = box(-1420, Y_PN, X_GW, Y_GN)      # chodnik wzdłuż garażu aż do tarasu (w poziomie tarasu); rev. I: do lica wg PW K — szer. 1,08
KBED = box(X_GW, Y_PN + 350, 1630, -10370)    # rabata przed oknem FIX kuchni O1: lilak na pniu, kosodrzewina, lawenda, zioła
KGRAV = box(X_GW, Y_PN, 1630, Y_PN + 350)   # pas żwirowy 0,35 za grillem (odstęp od ziół), w nim słupek SL3
T_MAIN = unary_union([box(-1420, -19400, X_SW, Y_PN), box(X_KW, Y_PN, X_SW, Y_PN + 300)])   # taras główny do linii chodnika (uwaga inwestora), przy domu do lica
T_BAND = unary_union([box(X_SW, -19400, 18700, Y_S), box(X_SW, Y_S, X_E, Y_S + 300)])   # tarasik 1,57 m (rev. H: 1,50) przy salonie i sypialni, do linii opaski wsch. (prosta krawędź trawnika)
TERR = unary_union([T_MAIN, T_BAND]).difference(BLD)
STEPS = {}
PERGOLA = box(-1420, Y_S, X_SW, Y_PN)              # 10,22 × 4,12: od linii chodnika do ściany salonu, do linii elewacji ogrodowej
PERG_POSTS = [(-1360, Y_PN - 60), (-1360, Y_S + 60), (2500, Y_S + 60), (5700, Y_S + 60)]   # + belka na ścianie kuchni/jadalni i naroże salonu
PERG_H = (2550, 2800)                              # spód / wierzch belki nad tarasem (pod pasem tynku +3,53, nad nadprożami +2,30)
GRILL = box(450, Y_PN - 660, 1850, Y_PN - 60)             # grill gazowy wolnostojący 1,4 × 0,6, tyłem do pasa żwirowego
GRILL_HOT = box(780, Y_PN - 660, 1520, Y_PN - 60)         # korpus z palnikami (półki boczne zimne)
GRILL_ST = box(450, Y_PN - 1460, 1850, Y_PN - 660)          # miejsce kucharza 0,8 m
TUB_C, TUB_R = (-100, -16760), 1000                # jacuzzi dmuchane Ø 2,0 pod pergolą, między grillem a stołem
TUB = Point(*TUB_C).buffer(TUB_R)
TUB_FIELD = box(-1200, -17860, 1000, -15660)       # pole wzmocnione (płyta 12 cm)
TABLE = box(3100, -17000, 5100, -16000)            # stół 200 × 100 na 6–8 osób
SOFA = box(X_SW - 850, -17500, X_SW, -15600)             # kanapa przy ścianie salonu; gniazda po obu stronach
ARMCH = [box(6950, -16150, 7750, -15350), box(6950, -18050, 7750, -17250)]
COFFEE = box(7050, -17100, 7650, -16300)
STORE = box(4480, Y_JS - 560, 5680, Y_JS - 60)            # skrzynia-siedzisko (poduchy, pokrywa jacuzzi) przy lamelach między O7 i O6
HERBS = KBED
BAND_SEATS = [(box(12950, -19250, 13650, -18550), (13950, -18300)), (box(16500, -19250, 17200, -18550), (17600, -18300))]
Y_ROOM = -24780                                   # wspólna linia „pokoi” w narożach płd.: plac zabaw (zach.) i warzywnik (wsch.)
Y_PLAY = -29850                                   # płd. krawędź placu (kreska inwestora z rev. F)
Y_RW2 = -20400                                    # rev. G: od tej linii na płd. rabata zach. ma 2,5 m (narożnik tarasu → gaj)
Y_SN, Y_SB = -30230, -29450                       # krawędź rabaty płd.: odcinek prosty 2,2 m i zatoka 3,0 m (głębokość liczona od granicy)
X_GROVE, X_BAY, X_SE = -2750, 5600, 13200         # krawędź gaju, początek zatoki, wsch. koniec rabaty płd. (dalej warzywnik)
PLAY = box(X_GROVE, Y_PLAY, 3750, Y_ROOM)         # 6,5 × 5,07
FIRE_C = (1500, -26200)                            # przyszła misa ogniowa Ø 0,8 (≥ 4 m od pni; po 20 latach korony sięgną ok. 1 m od misy)
LOGS = [(3250, -25200), (3300, -26100), (3200, -27000)]   # pnie do skakania poza strefami huśtawki i zjeżdżalni, później siedziska
VEG = box(16600, yS(16600) + 150, xE(Y_ROOM) - 150, Y_ROOM).intersection(PLOT)
TECH = box(15200, -30150, 16600, Y_ROOM)           # pas techniczny żwirowy: właz ZD, NAW, SL4 — bez pokryw w trawniku
FRUIT = box(16600, -26200, xE(-25500) - 150, Y_ROOM)   # rev. H: pas borówek na płn. skraju warzywnika (do rev. G rosły tu maliny)
GREENH = box(18000, -29200, 21800, -26700)         # szklarnia 3,8 × 2,5 na płn. skraju warzywnika
RAISED = [box(16900, -32050, 18100, -29800), box(18700, -32050, 19900, -29800), box(20500, -32050, 21700, -29800)]
COMPOST = box(15200, yS(15900) + 150, 16600, -30150)
VEG2 = Polygon([(X_SE, yS(X_SE) + 150), (15200, yS(15200) + 150), (15200, -28850), (X_SE, -28850)])   # rev. G: przyłączony pas 2,0 m na zach. od kompostownika
STRAW = box(13600, -32200, 14400, -29200)          # rev. G: skrzynia na truskawki 300 × 80 × 60, corten, na zach. krawędzi warzywnika
_XB = xW(-650) + 1650                              # wsch. krawędź rabaty zach. przy stacji
ROBOT = box(_XB - 750, -1050, _XB, -250)           # rev. F: stacja robota w rabacie zach., wyjazd na trawnik (kreska inwestora)
POTS = [(-1080, -19080), (9450, -19080), (18400, -19080)]   # donice 50 × 50 × 60 na krawędzi tarasu: naroże zach., między tarasami, naroże wsch.
POT = 500
ACZ = box(X_E2, -10850, X_E2 + 350, -9950)             # jednostka zewn. klimatyzacji AC-Z na wsporniku (rev2)
SZ_TANK = box(18800 - 1600, 3600 - 1400, 18800 + 1600, 3600 + 1400)
ZD_C, ZD_R = (15900, -27900), 1100                 # zbiornik deszczówki przy szklarni, właz w pasie technicznym (WS)
ZD_C_OLD = tuple(src.SITE["RAIN_TANK"]["c"])
CRATES = box(8400, -28500, 13600, -26500)          # RZ: płaski drenaż 5,2 × 2,0 m (przelew ZD) pod trawnikiem; rev. G: 1,8 m na płn., z dala od korzeni żywopłotu
CRATES_F = box(8800, -30300, 14000, -28300)        # położenie w rev. F (do rejestru zmian)
CRATES_OLD = box(*src.SITE["CRATES"])
WATER_X = src.SITE["WATER_X"]


# rabaty wzdłuż ogrodzeń + front — pasy po skosie granicy (xW/xE/yS)
def strip_w(y0, y1, a=150, b=1650):
    return Polygon([(xW(y1) + a, y1), (xW(y1) + b, y1), (xW(y0) + b, y0), (xW(y0) + a, y0)])


def strip_e(y0, y1, a=150, b=1650):
    return Polygon([(xE(y1) - b, y1), (xE(y1) - a, y1), (xE(y0) - a, y0), (xE(y0) - b, y0)])


def strip_s(x0, x1, a=150, b=1650):
    return Polygon([(x0, yS(x0) + a), (x1, yS(x1) + a), (x1, yS(x1) + b), (x0, yS(x0) + b)])


RW = strip_w(Y_RW2, Y_GN)                                     # zach. 1,5 m: od placu gospodarczego do narożnika tarasu
RW2 = Polygon([(xW(Y_RW2) + 150, Y_RW2), (X_GROVE, Y_RW2), (X_GROVE, Y_ROOM), (xW(Y_ROOM) + 150, Y_ROOM)])     # rev. G: poszerzenie do 2,5 m — łączy taras z gajem
GROVE = Polygon([(xW(Y_ROOM) + 150, Y_ROOM), (X_GROVE, Y_ROOM), (X_GROVE, Y_PLAY), (xW(Y_PLAY) + 150, Y_PLAY)])   # ściana zach. gaju 2,5 m
GROVE_S = Polygon([(xW(Y_PLAY) + 150, Y_PLAY), (3750, Y_PLAY), (3750, yS(3750) + 150), (xW(-32270) + 150, yS(-5200) + 150)])   # ściana płd. gaju 2,6 m
RS = Polygon([(3750, yS(3750) + 150), (3750, Y_SN), (X_BAY, Y_SN), (X_BAY, Y_SB), (X_SE, Y_SB), (X_SE, yS(X_SE) + 150)])   # rabata reprezentacyjna 2,2 / 3,0 m
RE = strip_e(Y_ROOM, 5400)                                   # wsch. 1,5 m: rev. H znów na całej długości, od rabaty frontowej do warzywnika
BOR = FRUIT                                                  # rev. H: kwaśna rabata na 5 borówek w miejscu malin (wykop 0,5 m w geowłókninie)
# --- winorośl: szpaler N–S przy wsch. ogrodzeniu (położenie i liczba krzewów z e6_wino.py)
VINE_OFF = 450                                               # oś szpaleru od granicy
VINE_POSTS = [-24400, -20800, -17200]                        # słupki co 3,60 m, każdy ≥ 4,0 m od sondy SG3
VINE_Y = [-23300, -22100, -20900, -19700, -18500, -17300]    # krzewy co 1,20 m; łoza każdego biegnie 1,0 m na płd., ostatnia kończy się przed słupkiem
VINE_STRIP = Polygon([(xE(-24700) - 150, -24700), (xE(-24700) - 760, -24700), (xE(-17050) - 760, -17050), (xE(-17050) - 150, -17050)])   # pas grysu pod krzewami, bez roślin
VINE_STEPS = [box(xE(y) - 1300, y - 200, xE(y) - 700, y + 200) for y in (-18300, -20800, -23200)]      # płyty 60 × 40: dojście do krzewów przez rabatę, po jednej na 2 krzewy
VINE_DRY = -17000                                            # od tej linii na płd. rabata wsch. nie ma linii S3 (rośliny sucholubne przed winoroślą)
RF1 = box(X_WE, 5400, xE(6000) - 150, YN - FENCE_IN)        # wzdłuż ogrodzenia frontowego
RF2 = box(11575, -450, X_WE, YN - FENCE_IN)                 # aleja wsch. przy dojściu, od ławki do ogrodzenia; krawędź = lico skrzydła wsch. (x 13,44)
RISL = ISLAND
# --- drzewo ozdobne na froncie: warianty porównawcze (rev. H); wybrany W1
LAWN_AX = round((X_WE + 20850) / 2)                         # oś trawnika frontowego (między aleją x 13,44 a rabatą wsch. x 20,85)
FRONT = {  # wariant: (nazwa, [(kod, punkt, nr)], rabaty pod drzewami, poszerzenie rabaty od ulicy)
    "W1": ("jedno drzewo na trawniku, w osiach", [("D6", (LAWN_AX, Y_GN), "A2")], [box(LAWN_AX - 1500, -1120, LAWN_AX + 1500, 1880)], None),
    "W2": ("jedno drzewo w poszerzonej rabacie od ulicy", [("D6", (15700, 5150), "A2")], [], box(X_WE, 3900, 17000, 5400)),
    "W3": ("dwa mniejsze drzewa, symetrycznie do osi trawnika", [("D7", (LAWN_AX - 1600, 200), "A2"), ("D7", (LAWN_AX + 1600, 200), "A3")],
           [box(LAWN_AX + d - 900, -700, LAWN_AX + d + 900, 1100) for d in (-1600, 1600)], None),
    "W4": ("bez dodatkowego drzewa", [], [], None),
}
FRONT_OLD = (17000, -300)                                   # położenie w rev. F i G
FV = os.environ.get("E6_FRONT", "W1")
FRONT_TREES = FRONT[FV][1]
LAMB = FRONT_TREES[0][1] if FRONT_TREES else FRONT_OLD
SOL = unary_union(FRONT[FV][2]) if FRONT[FV][2] else Polygon()      # W1: kwadrat 3,0 × 3,0 m ze śmiałkiem
if FRONT[FV][3] is not None:
    RF1 = unary_union([RF1, FRONT[FV][3]])
DRY = box(7200, 1880, 8200, 5550)                           # lawenda na żwirze wzdłuż podjazdu: bez linii kroplującej
RISL2 = box(X_GE, -2140, 9775, Y_GN)                         # dziedziniec: świdośliwa kolumnowa na tle ślepej ściany garażu
BEDS = {"RW": RW, "RW2": RW2, "GAJ": GROVE, "GAJ2": GROVE_S, "RS": RS, "RE": RE, "BOR": BOR, "RF1": RF1, "RF2": RF2, "RISL": RISL, "RISL2": RISL2, "KBED": KBED,
        "SOL": SOL}
if SOL.is_empty:
    del BEDS["SOL"]
BED_NAMES = {"RW": "zachodnia przy garażu i tarasie", "RW2": "zachodnia poszerzona", "GAJ": "gaj — ściana zach.", "GAJ2": "gaj — ściana płd.", "RS": "południowa",
             "RE": "wschodnia", "BOR": "borówki (dawny pas malin)", "RF1": "frontowa przy ogrodzeniu", "RF2": "aleja wsch.", "RISL": "wyspa przy furtce", "RISL2": "dziedziniec",
             "KBED": "przed oknem kuchni", "SOL": "pod świdośliwą Lamarcka", "TRUS": "skrzynia na truskawki"}
# --- żywopłot formowany (rev. G): pas 0,25–1,10 m od granicy, oś 0,675; pas serwisowy 0,35 m przed nim (bez roślin)
HEDGE_A, HEDGE_W, HEDGE_H, HEDGE_SERV = 250, 850, 2100, 350
_ho = HEDGE_A + HEDGE_W / 2
HEDGE_Y0, HEDGE_X1 = Y_ROOM - 100, X_SE - 100
HEDGES = {"Ż1": LineString([(xW(HEDGE_Y0) + _ho, HEDGE_Y0), (xW(-31745) + _ho, yS(-4714) + _ho), (HEDGE_X1, yS(HEDGE_X1) + _ho)])}
HEDGE_POLY = HEDGES["Ż1"].buffer(HEDGE_W / 2, cap_style=2, join_style=2)
HEDGE_FREE = HEDGES["Ż1"].buffer(HEDGE_W / 2 + HEDGE_SERV, cap_style=2, join_style=2)     # żywopłot + pas serwisowy

# ---------------------------------------------------------------- sondy PC (S-01) — nowe położenie
PROBES_OLD = dict(src.SITE["SONDY"])
PROBES = {"SG1": (2500, -22600), "SG2": (10500, -22600), "SG3": (18500, -22600)}   # rząd 3,2 m od tarasu (bez zmian od rev. C)
SOL_IN_OLD, SOL_IN = src.SITE["SOL_IN"], (1400, Y_114)
COLL_OLD, COLL = src.SITE["COLL"], (1400, -22600)
BRINE = [[PROBES["SG3"], PROBES["SG2"], PROBES["SG1"], COLL], [COLL, SOL_IN]]
BRINE_OLD = [[PROBES_OLD["SG1"], (1800, -21500), COLL_OLD], [PROBES_OLD["SG2"], (10000, -21500), COLL_OLD],
             [PROBES_OLD["SG3"], (17800, -21500), (10000, -21500)], [COLL_OLD, SOL_IN_OLD]]

# ---------------------------------------------------------------- deszczówka: dwa kolektory schodzą się przy szklarni
RS_PTS = {"RS1": (-370, 450), "RS2": (8200, 450), "RS3": (-370, -9750), "RS4": (18200, -3400), "RS5": (18200, -13300),     # rev. I: 3 cm od lica wg PW K
          "RS6": (18200, -17880), "RS7": (8650, -17880), "RS8": (8650, -13450), "RS9": (2300, -13450), "RS10": (7950, -3500)}
RAIN_A = [(8200, 450), (8200, 1150), (10500, 1150), (10500, -2600), (18900, -2600), (18900, -18700), (14500, -18700), (14500, -27900), (14800, -27900)]
RAIN_B = [(-370, 450), (-1200, 450), (-1200, -9750), (-2100, -9750), (-2100, -18700), (14500, -18700)]
RAIN_BR = [[(-370, -9750), (-1200, -9750)], [(2300, -13450), (2300, -14100), (3300, -15000), (3300, -18700)], [(8650, -13450), (8650, -18700)],
           [(18200, -3400), (18900, -3400)], [(18200, -13300), (18900, -13300)], [(18200, -17880), (18900, -17880)], [(7950, -3500), (8200, -3200), (8200, -2600), (10500, -2600)],
           [(-1360, -17840), (-2100, -17840)]]                      # odwodnienie pergoli słupem
RAIN_OVER = [(14860, -28250), (13600, -28250)]
RAIN_OVER_F = [(14800, -28300), (14000, -28700)]
RAIN_OLD = [[(18250, -3400), (18250, -2600), (8200, -2600), (8200, 1200), (-1200, 1200), (-1200, -18200), (-1800, -18200)],
            [(18250, -13300), (18250, -18700), (-1800, -18700)], [(8650, -13450), (8650, -18700)], [(2300, -13450), (2300, -18700)]]
GW_HIGH = 152.40                        # wysoki poziom wody gruntowej: teren pierwotny ok. 153,40 − 1,0 (PW K)

# ---------------------------------------------------------------- woda: linia ogrodowa (sieć) i deszczówka (pompa DZ-P)
SO_OLD, SO = src.SITE["SO"], (400, -10120)
SLUPKI = {  # słupki ogrodowe: gniazda + kran (decyzja inwestora) — wszystkie w rabacie lub żwirze, żaden na trawniku
    "SL1": dict(xy=(-4150, 150), name="przy drewutni", sock="2 × 230 V (w tym stacja robota)", tap="ZO1", water="wodociąg"),
    "SL2": dict(xy=(4000, -30550), name="przy placu zabaw (później palenisko)", sock="2 × 230 V", tap=None, water=None),
    "SL3": dict(xy=(100, -13610), name="przy grillu", sock="2 × 230 V + osobne gniazdo jacuzzi 16 A", tap="ZO2", water="wodociąg"),
    "SL4": dict(xy=(15500, -26750), name="przy szklarni", sock="2 × 230 V + zasilanie szklarni", tap="ZO3", water="deszczówka"),
}
NAW_OLD, NAW = src.SITE["NAW"], (16200, -26850)
ZO_OLD = {"ZO1": (5200, 2600), "ZO2": (8200, -19300), "ZO3": (-3200, -11500)}
ZO = {v["tap"]: v["xy"] for v in SLUPKI.values() if v["tap"]}
GARDEN_OUT = (400, Y_114)
GARDEN_LINES = [[GARDEN_OUT, SO], [(-800, -10120), (-800, -13610), (100, -13610)], [SO, (-1750, -10120), (-1750, 150), (-4150, 150)]]   # rev. F: pod chodnikiem, nie pod krzewem
DOL_LINE = [(700, Y_114), (700, -10400),        # rev. I: x 0,00 → 0,70 (KT-10: x 0,00 biegło w murze SZ9)
            (-2400, -10400), (-2400, -20000), (14200, -20000), (14200, -27500), (14850, -27500)]
SEWER_OLD = [(11900, -4280), (12300, -3300), (12300, 3600), (17200, 3600)]
SEWER = [(11900, -4280), (11900, -2700), (14000, -600), (14000, 3600), (17200, 3600)]   # 1,5 m od naroża skrzydła wsch., ≥ 1,0 m od lilaków (rev. F)

# ---------------------------------------------------------------- zasilanie: trasy kablowe i punkty
CABLES = {  # trasy (rury osłonowe DVK w jednym wykopie, gł. 0,7–0,8 m)
    "K-Z": [(X_GW, -6500), (-2700, -6500), (-2700, 150), (-4150, 150)],      # rev. I: przepust y −7,00 → −6,50 (KT-10: styk SZ9 i SW01c), bliżej RG
    "K-P": [(-2700, -6500), (-2700, -20300), (13900, -20300), (13900, -26750), (15500, -26750)],
    "K-SL2": [(4000, -20300), (4000, -30550)],
    "K-SL3": [(X_GW, -6500), (-550, -6500), (-550, -13610), (100, -13610)],    # rev. I: z RG przez przepust K-Z w garażu (było: przez naroże SZ9/SZ19 w 1.14), dalej pod chodnikiem jak w rev. F
    "K-F": [(8600, Y_WN), (8600, -1900), (11700, -1900), (11700, 5450), (21000, 5450)],
    "K-F2": [(11700, 5450), (8550, 5450)],                          # pod dojściem w rurze osłonowej: grab na wyspie
    "K-F3": [(11700, -1900), (16450, -1900), (16450, 480)],        # świdośliwa na trawniku frontowym
    "K-OG6": [(-2700, -5600), (-3900, -5600)], "K-OG6b": [(-3900, -2050), (-3900, -9100)],   # grzybki w rabacie zach.
}
W19 = (5080, Y_JS)
GN = [  # gniazda na elewacji — tylko miejsca wskazane przez inwestora
    ("GN-W1", (X_GE, -4000), "wnęka wejściowa, ściana boczna (lico garażu), na lewo od doświetla: podwójne IP44 z klapką h 0,40; jedno stałe, drugie sterowane (świąteczne)"),
    ("GN-W2", (X_WE, -4000), "wnęka wejściowa, ściana boczna skrzydła wsch. (naprzeciw GN-W1, ta sama wysokość): jak GN-W1"),
    ("GN-K1", (X_SW, -15400), "taras, po lewej stronie kanapy: podwójne IP44 z klapką h 0,45"),
    ("GN-K2", (X_SW, -17690), "taras, po prawej stronie kanapy: podwójne IP44 z klapką h 0,45"),
    ("GN-T", (5080, Y_JS), "między oknami kuchni (O7) i jadalni (O6), w polu lameli: podwójne IP44 h 1,10 nad skrzynią"),
]
EPTS = GN + [
    ("W19", W19, "zasilanie pergoli: puszka IP65 3F pod belką h 2,50 (silniki dachu, LED, rolety ZIP, promiennik, girlanda, głośniki)"),
    ("ROB", ((ROBOT.bounds[0] + ROBOT.bounds[2]) / 2, -650), "stacja robota koszącego, zasilana ze słupka SL1"),
    ("BW", (1600, 6890), "napęd bramy przesuwnej + fotokomórki"),
    ("FT/VD", (10055, 7270), "słupek furtki: zamek FT-Z, wideodomofon, wrzutnik LIST, podświetlany numer domu"), ("ZK/FO", (-4910, 6970), "złącze OSD i wejście światłowodu w słupku narożnym"),
    ("SZ", (18800, 3600), "sonda poziomu szamba"), ("DZ-P", ZD_C, "pompa i pływak w zbiorniku deszczówki"), ("NAW", NAW, "6 elektrozaworów 24 V AC"),
    ("GRUNT", (9900, -20400), "czujnik wilgotności gruntu w środku trawnika, poza słońcem odbitym od szyb")]

# ---------------------------------------------------------------- rośliny
# kod: (łacina, polska, warstwa, wielkość przy sadzeniu, H docelowa [m], szer. [m], rozstaw [m], woda gruntowa, strefa USDA, uwagi, rgb)
PLANTS = {
    "D1": ("Betula utilis 'Doorenbos'", "brzoza himalajska 'Doorenbos'", "drzewa", "wielopniowa 300–350 cm, 3–4 pnie, balot", 10.5, 6.2, 3.9,
           "dobrze (gleby wilgotne)", "5 (−29 °C)", "gaj przy placu zabaw; biała kora podświetlana; ≥ 4 m od sond, 2,2–2,4 m od granicy; po 20 latach korony się łączą", (168, 198, 140)),
    "D3": ("Carpinus betulus 'Frans Fontaine'", "grab pospolity kolumnowy 'Frans Fontaine'", "drzewa kolumnowe", "ugałęziony od ziemi 250–300 cm, balot", 8.0, 2.5, 1.7,
           "dobrze", "5 (−29 °C)", "jedna odmiana w całym ogrodzie: 6 szt. jako osłona tarasu i jacuzzi od zach., 3 szt. na froncie; bez corocznego cięcia", (110, 150, 86)),
    "D4": ("Amelanchier alnifolia 'Obelisk'", "świdośliwa olcholistna 'Obelisk'", "drzewa kolumnowe", "wielopniowa 200–250 cm, balot", 5.0, 1.8, 1.8,
           "dobrze", "4 (−34 °C)", "dziedziniec wejściowy na tle ślepej ściany garażu: kwiaty IV, owoce VI (jadalne), jesień pomarańczowa", (176, 196, 150)),
    "D6": ("Amelanchier lamarckii", "świdośliwa Lamarcka", "drzewa", "wielopniowa 250–300 cm, balot", 6.5, 5.2, 5.2,
           "dobrze", "4 (−34 °C)", "jedno efektowne drzewo frontu: parasolowata korona kontrastuje z kolumnami grabów; kwiaty IV/V, owoce VI/VII (jadalne, dlatego nie nad płytami), jesień czerwona", (186, 204, 150)),
    "Z1": ("Picea abies", "świerk pospolity (żywopłot formowany)", "żywopłot", "C5–C10 lub balot, 100–125 cm, gęsty od ziemi", 2.1, 0.85, 0.33,
           "dobrze (płytki korzeń), nie w zastoisku", "3 (−40 °C)", "jeden rząd, 3 szt./m; cięty w trapez h 2,0–2,2, szer. 0,85; nietrujący; nie ciąć w stare, bezigielne drewno", (58, 92, 62)),
    "K3": ("Pinus mugo var. pumilio", "kosodrzewina 'Pumilio'", "iglaki niskie", "C10, Ø 40–50", 0.8, 1.6, 1.2,
           "dobrze (nie w zastoisku)", "2 (−46 °C)", "tylko tam, gdzie ma 1,5 m miejsca: rabata zach. przy tarasie i wsch. przy froncie; może rosnąć bez cięcia", (70, 104, 76)),
    "K4": ("Pinus mugo 'Mops'", "kosodrzewina 'Mops'", "iglaki niskie", "C7,5, Ø 30–40", 0.9, 1.1, 0.95,
           "dobrze (nie w zastoisku)", "3 (−40 °C)", "zwarta kula, rośnie 5–6 cm na rok — bez skracania świec; węższe rabaty, aleja, donice", (74, 112, 84)),
    "KR1": ("Hydrangea paniculata 'Limelight'", "hortensja bukietowa 'Limelight'", "krzewy", "C10, 60–80 cm", 1.8, 1.6, 1.3,
            "dobrze", "4 (−34 °C)", "grupy po 2–3; kwitnie VII–IX, kwiatostany zostają na zimę, cięcie III", (206, 222, 172)),
    "KR2": ("Hydrangea arborescens 'Strong Annabelle'", "hortensja krzewiasta 'Strong Annabelle'", "krzewy", "C5, 40–60 cm", 1.3, 1.3, 1.05,
            "dobrze", "3 (−40 °C)", "grupy po 3–4, pędy nie kładą się po deszczu; cięcie III", (224, 232, 210)),
    "KR3": ("Syringa meyeri 'Palibin'", "lilak Meyera 'Palibin'", "krzewy", "C10, 60–80 cm", 1.4, 1.3, 1.1,
            "średnio (bez zastoisk)", "3 (−40 °C)", "za ławką przy wejściu: pachnie w V/VI; cięcie zaraz po kwitnieniu", (196, 170, 206)),
    "KR4": ("Syringa meyeri 'Palibin' (na pniu)", "lilak Meyera 'Palibin' szczepiony na pniu 1,0 m", "krzewy", "pień 100 cm, korona Ø 50", 1.9, 1.1, 1.1,
            "średnio (bez zastoisk)", "3 (−40 °C)", "akcent w rabacie przed oknem kuchni; pod koroną widać ogród", (196, 170, 206)),
    "T2": ("Miscanthus sinensis 'Kleine Silberspinne'", "miskant chiński 'Kleine Silberspinne'", "trawy", "C5", 1.5, 1.0, 0.95,
           "dobrze", "5 (−29 °C)", "grupy po 3: drugie piętro rabaty płd., osłona okien wsch.; kłosy VIII–II, cięcie III", (196, 188, 138)),
    "T5": ("Deschampsia cespitosa 'Goldtau'", "śmiałek darniowy 'Goldtau'", "trawy", "C2", 0.6, 0.5, 0.45,
           "bardzo dobrze", "4 (−34 °C)", "tylko front i dziedziniec (wilgotniej, więcej cienia); złote kłosy VI–XI", (206, 190, 120)),
    "T6": ("Sesleria autumnalis", "sesleria jesienna", "trawy", "P11 / C1,5", 0.45, 0.45, 0.42,
           "dobrze na przepuszczalnym nasypie", "5 (−29 °C)", "trawa łącząca cały ogród: limonkowa kępa, jasne kłosy VIII–X, częściowo zimozielona; bez torfu i kory kwaśnej", (178, 200, 104)),
    "T7": ("Nassella tenuissima 'Pony Tails'", "ostnica mocna 'Pony Tails'", "trawy", "P11 / C1,5", 0.5, 0.4, 0.38,
           "słabo — podnieść 10 cm, podłoże 1 : 1 z grysem", "6–7 (do ok. −18 °C)", "RYZYKO zimowania (strefa 6a): najsłoneczniejsze miejsca, drenaż, okrycie XI–III; wariant: Sporobolus heterolepis", (222, 206, 150)),
    "B1": ("Nepeta × faassenii 'Walker's Low'", "kocimiętka Faassena 'Walker's Low'", "byliny", "P11 / C2", 0.6, 0.6, 0.45,
           "średnio", "4 (−34 °C)", "jedna duża plama na słonecznym końcu rabaty wsch., widok z sypialni; kwitnie V–IX", (164, 160, 208)),
    "B2": ("Salvia nemorosa 'Caradonna'", "szałwia omszona 'Caradonna'", "byliny", "P11 / C1,5", 0.55, 0.4, 0.38,
           "średnio (przepuszczalnie)", "4 (−34 °C)", "fioletowe świece V–VII, po cięciu drugi raz VIII–IX", (122, 98, 178)),
    "L1": ("Lavandula angustifolia 'Hidcote'", "lawenda wąskolistna 'Hidcote'", "byliny", "P11 / C1,5", 0.4, 0.4, 0.36,
           "słabo — żwirowy wał +15 cm", "5 (−29 °C)", "zwarty pas wzdłuż podjazdu (bez podlewania), rabata przed kuchnią, donice; cięcie po kwitnieniu i w IV", (158, 140, 204)),
    "H1": ("Thymus, Salvia officinalis, Origanum, Satureja montana", "zioła: tymianek, szałwia, oregano, cząber",
           "zioła", "P9 / P11", 0.4, 0.4, 0.45, "średnio (przepuszczalne)", "5 (−29 °C)", "rabata przed oknem kuchni, od strony chodnika; szczypiorek (szkodliwy dla psa) i mięta w skrzyniach warzywnika", (150, 170, 120)),
    "O1": ("Vaccinium corymbosum 'Duke' ×2, 'Bluecrop' ×2, 'Chandler' ×1", "borówka wysoka (3 odmiany)", "owocowe", "C3–C5, 3-letnia", 1.6, 1.2, 1.1,
           "dobrze w podniesionym kwaśnym podłożu", "4–5 (−29 °C)", "osobna kwaśna rabata (pH 4,0–4,8) na płn. skraju warzywnika, kora sosnowa, deszczówka; zbiór VII–IX, jesień czerwona", (120, 140, 170)),
    "V1": ("Vitis 'Solaris'", "winorośl 'Solaris'", "owocowe", "sadzonka szczepiona lub C2, jednopędowa", 1.95, 0.5, 1.2,
           "dobrze na nasypie (korzeń ok. 1 m)", "6a (−24…−25 °C)", "odmiana na wino białe, suma temperatur 2200–2350 °C (Białystok ok. 2400); szpaler stalowy, Guyot pojedynczy; zbiór od połowy IX", (156, 182, 104)),
    "O3": ("Fragaria × ananassa 'Honeoye' ×6, 'Senga Sengana' ×6, 'Albion' ×6", "truskawka (3 odmiany)", "owocowe", "sadzonka frigo / doniczkowana", 0.25, 0.33, 0.33,
           "w skrzyni h 0,60", "4–5 (−29 °C)", "skrzynia corten 300 × 80; 'Honeoye' VI, 'Senga Sengana' VI/VII, 'Albion' powtarza VI–X", (206, 92, 84)),
}
if FV == "W3":                                      # tylko wariant porównawczy
    PLANTS["D7"] = ("Amelanchier arborea 'Robin Hill'", "świdośliwa 'Robin Hill'", "drzewa", "wielopniowa 200–250 cm, balot", 6.0, 3.5, 3.2,
                    "dobrze", "5 (−29 °C)", "wariant W3", (190, 206, 156))
_W = lambda o, y: (xW(y) + o, y)                    # punkt w rabacie zach.: o — odległość od granicy
_E = lambda o, y: (xE(y) - o, y)
_S = lambda x, d: (x, yS(x) + d)
G_OFF = 1200                                        # graby zach. 1,20 m od granicy (rev. F: 1,05) — korona Ø 2,5 m po 20 latach mieści się w działce
TREES = [("D3", _W(G_OFF, y), f"G{i + 1}") for i, y in enumerate([-10400, -12100, -13800, -15500, -17200, -18900])] + \
        [("D1", p, f"B{i + 1}") for i, p in enumerate([(-3050, -26250), (-3050, -30130), (1700, -30200)])] + \
        [("D4", (8950, -900), "A1")] + FRONT_TREES + \
        [("D3", p, f"F{i + 1}") for i, p in enumerate([(7950, 6250), (14350, 6250), (21300, 6250)])]
CONIF = []
EXCL_TREE = unary_union([Point(p).buffer(520) for _, p, _ in TREES])
OG1_XY = [(11850, 1350), (11850, 4800)]   # niskie słupki przy dojściu, w paśmie śmiałka
OG5_XY = [(-150, -11500), (-2950, -27650), (3560, -29990)]   # grzybki: rabata przed kuchnią, plac zabaw / palenisko ×2
OG6_XY = [(xW(y) + 1450, y) for y in (-2050, -5600, -9100)]   # grzybki w rabacie zach. (kreski inwestora z rev. F)
POT_PLANTS = {"K4": 3, "L1": 12}          # do 3 donic: po 1 kosodrzewinie 'Mops' i 4 lawendy
EXCL_SL = unary_union([Point(v["xy"]).buffer(420) for v in SLUPKI.values()] + [Point(p).buffer(270) for p in OG5_XY + OG1_XY + OG6_XY])
KSHRUB, KPINE = (450, -12250), (250, -10950)   # rabata przed kuchnią: lilak na pniu (na lewo od osi okna), kosodrzewina na wprost

SPOTS = [  # krzewy, kosodrzewiny i miskanty — grupy jednogatunkowe: (rabata, kod, punkty)
    # zach. przy garażu: hortensje między grzybkami, 'Mops' przy stacji robota
    ("RW", "K4", [_W(550, -1650), _W(1250, -1500), _W(600, 0)]), ("RW", "KR2", [_W(950, y) for y in (-2900, -3950, -5000)]), ("RW", "KR2", [_W(950, y) for y in (-6250, -7300, -8350)]),
    # zach. poszerzona: 'Pumilio' na narożniku od tarasu, 'Strong Annabelle', miskant z tyłu
    ("RW2", "K3", [_W(1050, -20950), _W(2050, -21150)]), ("RW2", "KR2", [_W(1850, -22300), _W(1700, -23300), _W(1900, -24200)]), ("RW2", "T2", [_W(720, -22050), _W(650, -23000), _W(750, -23950)]),
    # płd.: miskant → 'Limelight' w osi salonu → 'Mops' przy warzywniku; między grupami widać żywopłot
    ("RS", "K4", [_S(4700, 1640), _S(5480, 1760)]), ("RS", "T2", [_S(6250, 1800), _S(7200, 1740), _S(6700, 2430)]), ("RS", "KR1", [_S(9200, 1920), _S(10450, 1920), _S(11700, 1920)]), ("RS", "K4", [_S(12700, 1700), _S(12720, 2500)]),
    # wsch.: dwa razy ten sam moduł (miskant na wprost okien, hortensje, kosodrzewina)
    ("RE", "KR1", [_E(1000, y) for y in (4150, 2900, 1650)]), ("RE", "K3", [_E(900, -750), _E(950, -2050)]),
    ("RE", "T2", [_E(700, y) for y in (-4250, -5200, -6150)]), ("RE", "KR2", [_E(950, y) for y in (-7350, -8400, -9450)]), ("RE", "K4", [_E(650, -10500), _E(1200, -10750)]),
    ("RE", "T2", [_E(700, y) for y in (-11650, -12550, -13450)]), ("RE", "KR2", [_E(950, y) for y in (-14450, -15450, -16450)]), ("RE", "K4", [_E(1200, -17480)]), ("RE", "K4", [_E(1180, -23900), _E(1230, -24440)]),
    # front
    ("RF1", "KR1", [(15950, 6350), (17300, 6350)] if FV != "W2" else [(16600, 6450), (17600, 6450)]), ("RF2", "KR3", [(12030, 180), (12950, 180)]), ("RF2", "KR2", [(12750, y) for y in (1550, 2600, 3650, 4700)]),
    ("RF2", "K4", [(12330, 5850), (12330, 6700), (13000, 6300)]), ("RISL", "KR2", [(8880, y) for y in (2650, 3700, 4750)]), ("RISL", "K4", [(9020, 5850), (9020, 6700)]),
    # kuchnia
    ("KBED", "KR4", [KSHRUB]), ("KBED", "K4", [KPINE]),
    # borówki: 'Duke', 'Bluecrop', 'Chandler', 'Bluecrop', 'Duke' — od zachodu
    ("BOR", "O1", [(17300 + 1100 * k, -25490) for k in range(5)]),
    ("RE", "V1", [_E(VINE_OFF, y) for y in VINE_Y]),
]
BLUE_VAR = ["Duke", "Bluecrop", "Chandler", "Bluecrop", "Duke"]
STRAW_VAR = ["Honeoye", "Senga Sengana", "Albion"]
_SPOT_R = {"KR1": 640, "KR2": 600, "KR3": 560, "KR4": 260, "K3": 560, "K4": 450, "T2": 430, "O1": 600, "V1": 250}
EXCL_SPOT = unary_union([Point(q).buffer(_SPOT_R[c]) for b, c, pts in SPOTS for q in pts])

AREAS = [  # plamy traw i bylin (rabata, kod, wielokąt) — kolejne plamy nie wchodzą na poprzednie
    # gaj: ostnica i szałwia tylko tam, gdzie po 10 latach zostaje ≥ 7 h słońca (pas przed placem, x > −1,5) i na płn. końcu ściany zach.; pod koronami sesleria
    ("GAJ", "T7", Polygon([(-3950, -24850), (-2790, -24850), (-2790, -25620), (-3300, -25780), (-3950, -25500)])),
    ("GAJ2", "T7", Polygon([(-2560, -29890), (-60, -29890), (120, -30300), (-150, -30640), (-1300, -30690), (-2350, -30420)])),
    ("GAJ2", "B2", Polygon([(-60, -29890), (1300, -29890), (1250, -30300), (1050, -30700), (-150, -30690), (120, -30300)])),
    ("GAJ2", "B2", Polygon([(2150, -29890), (2780, -29890), (2900, -30300), (2650, -30700), (2150, -30600)])),
    ("GAJ2", "T7", Polygon([(2780, -29890), (3710, -29890), (3710, -30700), (2650, -30700), (2900, -30300)])),
    ("GAJ", "T6", box(-3960, Y_PLAY, -2790, Y_ROOM - 60)), ("GAJ2", "T6", box(-3960, -30970, 3710, Y_PLAY - 40)),
    # płd.: wstęga szałwii na słonecznym przodzie zatoki (≥ 10 h), w przerwie między grupami dochodzi do żywopłotu; reszta sesleria
    ("RS", "B2", Polygon([_S(7350, 2950), _S(7700, 2200), _S(7780, 1650), _S(8330, 1650), _S(8480, 2350), _S(9200, 2560), _S(10450, 2600), _S(10600, 2950)])),
    ("RS", "B2", Polygon([_S(11300, 2950), _S(11300, 2600), _S(12050, 2480), _S(12250, 2950)])),
    ("RS", "T6", Polygon([_S(3800, 1500), _S(3800, 2160), _S(X_BAY + 40, 2160), _S(X_BAY + 40, 2950), _S(X_SE - 40, 2950), _S(X_SE - 40, 1500)])),
    # zach.: sesleria pod grabami i jako dywan do gaju
    ("RW", "T6", Polygon([_W(230, 250), _W(1580, 250), _W(1580, Y_RW2), _W(230, Y_RW2)]).difference(ROBOT.buffer(220))),
    ("RW2", "T6", Polygon([_W(230, Y_RW2 - 40), (X_GROVE - 50, Y_RW2 - 40), (X_GROVE - 50, Y_ROOM + 40), _W(230, Y_ROOM + 40)])),
    # wsch.: śmiałek tylko przy froncie, kocimiętka na końcu widocznym z sypialni, dalej sesleria
    ("RE", "T5", Polygon([_E(230, 5350), _E(1580, 5350), _E(1580, -2700), _E(230, -2700)])),
    # przed winoroślą tylko niskie rośliny (≤ 0,6 m), żeby nie zasłaniały strefy gron: kocimiętka → sesleria → szałwia, kosodrzewiny na końcach
    ("RE", "B1", Polygon([_E(820, -18560), _E(1590, -18560), _E(1590, -19900), _E(820, -20250)])),
    ("RE", "B2", Polygon([_E(820, -21450), _E(1590, -21100), _E(1590, -22950), _E(820, -22950)])),
    ("RE", "T6", Polygon([_E(230, -2750), _E(1580, -2750), _E(1590, Y_ROOM + 60), _E(230, Y_ROOM + 60)])),
    # front: śmiałek
    ("RF1", "T5", box(13520, 5480, 22180, 7120)), ("RF2", "T5", box(11660, 800, 12130, 5450)), ("RF2", "T5", box(12250, 5350, 13350, 7120)),
    ("RISL", "T5", box(9330, 1960, 9700, 5450)), ("RISL", "T5", box(8260, 5400, 8620, 7120)),
    ("RISL2", "T5", RISL2.buffer(-150, join_style=2).difference(Point(9550, -1550).buffer(300))), *([("SOL", "T5", SOL.buffer(-120, join_style=2))] if not SOL.is_empty else []),
    # sucho: lawenda na żwirowym wale, rabata kuchenna
    ("RISL", "L1", box(7250, 1950, 8180, 5500)), ("KBED", "L1", box(850, -12000, 1550, -10450)), ("KBED", "H1", KBED.buffer(-150, join_style=2).difference(box(700, -12100, 1700, -10300))),
]
BULBS = [q for q in [  # cebulowe (opcja) sadzone między trawami: (rabata, gatunek, szt./m², obszar) — bez tulipanów, narcyzów, czosnków i hiacyntów (szkodliwe dla psa)
    ("krokus wiosenny, biały i fioletowy", "Crocus vernus", 60, SOL.buffer(-250, join_style=2)), ("krokus wiosenny, biały i fioletowy", "Crocus vernus", 40, box(-3900, -30900, 3650, -29950)),
    ("kamasja Leichtlina, biała i niebieska", "Camassia leichtlinii", 12, Polygon([_S(7100, 1600), _S(7100, 2850), _S(13000, 2850), _S(13000, 1600)])),
    ("kamasja Leichtlina, biała i niebieska", "Camassia leichtlinii", 12, Polygon([_W(1200, -22000), _W(2500, -22000), _W(2500, -24500), _W(1200, -24500)]))] if not q[3].is_empty]


def bulb_count():
    out = {}
    for pl, la, n, g in BULBS:
        out[(pl, la)] = out.get((pl, la), 0) + int(round(g.area / 1e6 * n / 10.0)) * 10
    return out


def _drifts():
    """Grupy: (rabata, kod, geometria, rozstaw). Krzewy i miskanty punktowo, trawy i byliny jako plamy o wspólnej granicy."""
    d = [(b, c, Point(q), 0) for b, c, pts in SPOTS for q in pts]
    used = unary_union([EXCL_TREE, EXCL_SL, EXCL_SPOT, HEDGE_FREE, VINE_STRIP] + [v.buffer(60) for v in VINE_STEPS])
    for b, c, g in AREAS:
        g = g.intersection(BEDS[b]).difference(used)
        s = PLANTS[c][6] * 1000
        d.append((b, c, g, s))
        used = unary_union([used, g.buffer(s * 0.06)])
    for k in range(2):
        d.append(("TRUS", "O3", LineString([(STRAW.bounds[0] + 220 + 360 * k, STRAW.bounds[1] + 180), (STRAW.bounds[0] + 220 + 360 * k, STRAW.bounds[3] - 180)]), 330))
    for ls in HEDGES.values():
        d.append(("ZYW", "Z1", ls, PLANTS["Z1"][6] * 1000))
    return d


def _tri(poly, pp, s, ox, oy):
    x0, y0, x1, y1 = poly.bounds
    pts, row, y = [], 0, y0 + oy
    while y < y1:
        x = x0 + ox + (s / 2 if row % 2 else 0) - s
        while x < x1:
            if pp.contains(Point(x, y)):
                pts.append((x, y))
            x += s
        y += s * 0.866
        row += 1
    return pts


def tri_grid(poly, s, seed=1):
    """Punkty siatki trójkątnej o rozstawie s w wielokącie; środek sadzonki ≥ 0,15 s od granicy plamy; wybierane jest przesunięcie siatki z największą liczbą sztuk."""
    q = poly.buffer(-0.15 * s)
    if q.is_empty:
        return []
    pp = prep(q)
    best = []
    for a in range(6):
        for b in range(6):
            t = _tri(q, pp, s, s * a / 6, s * 0.866 * b / 6)
            if len(t) > len(best):
                best = t
    return best


def line_pts(ls, s):
    out = []
    geoms = [ls] if ls.geom_type == "LineString" else list(ls.geoms)
    for g in geoms:
        n = max(1, int(g.length // s))
        for i in range(n + 1):
            p = g.interpolate(min(g.length, i * s + (g.length - n * s) / 2))
            out.append((p.x, p.y))
    return out


_PL = []


def plantings():
    """Lista egzemplarzy: (kod, xy, rabata)."""
    if not _PL:
        _PL.extend((c, p, "drzewa") for c, p, _ in TREES)
        for bed, code, g, s in _drifts():
            if g.is_empty:
                continue
            pts = [(g.x, g.y)] if g.geom_type == "Point" else (line_pts(g, s) if g.geom_type in ("LineString", "MultiLineString") else tri_grid(g, s))
            _PL.extend((code, p, bed) for p in pts)
    return list(_PL)


EVERGREEN = ("Z1", "K3", "K4")                      # zieleń w pełni zimozielona; sesleria, lawenda i zioła — częściowo (liczone osobno)
SEMI = ("T6", "L1", "H1")


def cover(step=100, age_w=None):
    """Powierzchnia rabat zajęta przez gatunki [m²]: raster 0,1 m, każde oczko należy do rośliny o najmniejszej odległości względnej d/r
    (r — promień docelowy krzewu albo pół rozstawu), dalej niż 1,15 r — ściółka. Korony drzew nie zasłaniają podszytu. Zwraca {rabata: {kod: m²}}."""
    out = {}
    pl = plantings()
    for b, g in BEDS.items():
        g = g.difference(unary_union([BLD, HEDGE_POLY]))
        pts = [(c, p) for c, p, k in pl if k == b]
        row = {}
        x0, y0, x1, y1 = g.bounds
        X, Y = np.meshgrid(np.arange(x0 + step / 2, x1, step), np.arange(y0 + step / 2, y1, step))
        pg = prep(g)
        M = np.array([[pg.contains(Point(a, c)) for a, c in zip(ra, rc)] for ra, rc in zip(X, Y)])
        if pts:
            R = np.array([((age_w or {}).get(c) or (PLANTS[c][5] if PLANTS[c][6] >= 0.9 else max(PLANTS[c][5], PLANTS[c][6] * 1.1))) * 500 for c, _ in pts])
            D = np.stack([np.hypot(X - p[0], Y - p[1]) / r for (c, p), r in zip(pts, R)])
            k = D.argmin(0)
            near = D.min(0) <= 1.15
            for n, (c, _) in enumerate(pts):
                row[c] = row.get(c, 0.0) + float(((k == n) & near & M).sum()) * step * step / 1e6
        row["ściółka"] = g.area / 1e6 - sum(row.values())
        hz = HEDGE_POLY.intersection(BEDS[b]).area / 1e6
        if hz > 0.05:
            row["Z1"] = hz
        out[b] = row
    return out


def evergreen_share(cv=None):
    """Udział zieleni zimozielonej w powierzchni rabat ozdobnych (bez borówek) po ok. 10–15 latach: (pełna, z częściową, m² rabat)."""
    cv = cv or cover()
    orn = {b: r for b, r in cv.items() if b != "BOR"}
    tot = sum(sum(r.values()) for r in orn.values())
    f = sum(r.get(c, 0) for r in orn.values() for c in EVERGREEN)
    h = sum(r.get(c, 0) for r in orn.values() for c in SEMI)
    return f / tot, (f + h) / tot, tot


def hedge_len():
    return {k: v.length for k, v in HEDGES.items()}

# ---------------------------------------------------------------- powierzchnie
def opaska():
    g = BLD.buffer(500, join_style=2).difference(BLD).difference(
        unary_union([TERR, DRIVE, PASS, FPATH, LAND, WPATH, ZG, YARD, KBED, KGRAV, RISL2, BENCH_PAD, RF2])).intersection(PLOT)
    return unary_union([g, KGRAV])


def surfaces():
    hard = {
        "podjazd, plac przed garażem i plac gospodarczy do ogrodzenia (kostka betonowa 60 × 30 × 8, grafit)": unary_union([DRIVE, PASS, YARD]).intersection(PLOT),
        "dojście, podest, miejsce na ławkę i chodnik wzdłuż garażu (płyty 120 × 60 / 60 × 40, jasnoszare)": unary_union([FPATH, LAND, BENCH_PAD, WPATH]).intersection(PLOT).difference(BLD),
        "tarasy (gres 2 cm 60 × 120 na wspornikach; wariant: deska kompozytowa)": TERR,
        "ścieżki żwirowe w warzywniku i pas techniczny": unary_union([VEG, TECH, VEG2]).difference(unary_union(RAISED + [STRAW, GREENH, COMPOST, FRUIT])),
        "opaska żwirowa 0,5 m": opaska(),
        "plac zabaw 6,5 × 5,1 — kora placowa 30 cm (później palenisko)": PLAY,
        "śmietnik, drewutnia i domek gospodarczy ZG (dach zielony)": ZG, "szklarnia": GREENH, "kompostownik": COMPOST,
    }
    hedges = HEDGE_POLY
    beds = unary_union(list(BEDS.values()) + RAISED + [STRAW]).difference(unary_union(list(hard.values()) + [BLD]))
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
    area = PLOT.intersection(box(-9000, -40000, 30000, Y_GN)).difference(BLD).area / 1e6
    hard, beds, hedges, lawn = surfaces()
    green = (lawn.intersection(box(-9000, -40000, 30000, Y_GN)).area + beds.intersection(box(-9000, -40000, 30000, Y_GN)).area) / 1e6
    return area, area * 0.47, green * 0.15


# ---------------------------------------------------------------- kontrole
SWING_X, SWING_H, SWING_L = 500, 2100, 1.70           # oś belki huśtawki, wys. belki [mm], długość zawiesia [m] (siedzisko h 0,40)
SWING_Y = (-29650, -27600)                           # belka N–S 2,05 m od wieży do podpory A; huśtanie wsch.–zach., między pniami
SWING_R = 867 * SWING_L + 1750                       # zasięg strefy od osi belki (PN-EN 1176-2: 0,867 L + 1,75 m)
EQUIP = [  # plac zabaw: (nazwa, obrys, strefa bezpieczeństwa wg PN-EN 1176-1/-2/-3 — przyjęta jako ostrożniejsza niż EN 71-8)
    ("wieża 1,2 × 1,2 z daszkiem, podest h 1,2, piaskownica pod podestem, ścianka wspinaczkowa; od strony huśtawki ażurowa balustrada bez wyjścia",
     box(-100, -27600, 1100, -26400), box(-1600, -27600, 2600, -24900)),
    ("zjeżdżalnia 2,0 m z wieży na płn. (ślizg w cieniu wieży, wybieg w stronę domu)",
     box(250, -26400, 750, -24400), box(-750, -26400, 1750, -22400)),
    ("huśtawka przy wieży: belka h 2,1 dł. 2,05 m, deska albo bocianie gniazdo Ø 1,0; huśtanie wsch.–zach.",
     box(SWING_X - 900, SWING_Y[0], SWING_X + 900, SWING_Y[0] + 90), box(SWING_X - SWING_R, -29500, SWING_X + SWING_R, -27750)),
]
FOOTINGS = unary_union([EQUIP[0][1], EQUIP[2][1]])


def _probe_obst():
    zd = Point(*ZD_C).buffer(ZD_R)
    return {"budynek": (BLD, 4000), "granica działki": (PLOT.exterior, 4000), "zbiornik ZD": (zd, 3000), "pole rozsączające RZ": (CRATES, 3000),
            "zbiornik szczelny": (SZ_TANK, 3000), "stopy wieży i huśtawki": (FOOTINGS, 4000), "szklarnia": (GREENH, 4000),
            "stopy pergoli": (unary_union([Point(p).buffer(250) for p in PERG_POSTS]), 4000),
            "ZG": (ZG, 4000), "drzewa (pień)": (unary_union([Point(p).buffer(150) for _, p, _ in TREES]), 4000), "żywopłot": (HEDGE_POLY, 4000),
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
    for code, p, tid in TREES:
        for nm, g in nets.items():
            lim = 3.0 if nm not in ("kable", "dolewka DOL", "linia ogrodowa") else 1.5
            d = Point(p).distance(g) / 1000
            if d < lim:
                if nm == "kable":
                    act = "rura osłonowa DVK wystarczy" if d >= 0.5 else "PRZENIEŚĆ"
                elif nm in ("linia ogrodowa", "dolewka DOL"):
                    act = "OK — rura PE zgrzewana, bez złączy przy drzewie" if d >= 0.8 else "PRZENIEŚĆ"
                elif nm in ("kanalizacja deszczowa", "kanalizacja sanitarna"):
                    act = "OK (≥ 2,5 m), bez bariery" if d >= 2.5 else ("rura PE zgrzewana (bez kielichów) na odcinku przy drzewie — zamiast bariery" if d >= 1.5 else "PRZENIEŚĆ")
                else:
                    act = "bez bariery; rura PE/zbiornik szczelny, ≥ 1,5 m" if d >= 1.5 else "PRZENIEŚĆ"
                rows.append((f"{tid} {PLANTS[code][1]}", nm, d, act))
    # żywopłot: sieci, instalacje z dostępem serwisowym, drzewa, stopa prefabrykatu oporowego
    hz = HEDGE_POLY
    for nm, dmin in (("pole rozsączające RZ", 2.5), ("zbiornik ZD", 2.5), ("kanalizacja deszczowa", 2.0), ("solanka (nowa trasa)", 3.0), ("kable", 0.5), ("dolewka DOL", 2.0)):
        d = hz.distance(nets[nm]) / 1000
        rows.append(("żywopłot świerkowy (lico)", nm, d, f"OK (≥ {dmin:.1f} m), nic pod żywopłotem".replace(".", ",", 1) if d >= dmin else "PRZENIEŚĆ"))
    d = min(hz.distance(Point(p)) for c, p, t in TREES if c == "D1") / 1000
    rows.append(("żywopłot świerkowy (lico)", "pnie brzóz", d, "OK (≥ 0,9 m); wspólne podlewanie S5 — brzozy konkurują o wodę" if d >= 0.9 else "PRZENIEŚĆ"))
    rows.append(("żywopłot świerkowy (oś)", "stopa podmurówki oporowej (0–0,70 m od granicy, gł. −0,98)", 0.0, "nad stopą jest 0,98 m ziemi — wystarcza płytkim korzeniom świerka"))
    for bn, nm in (("RS", "rabata płd."), ("GAJ2", "gaj płd.")):
        d = min(Point(p).distance(CRATES) for c, p, b in plantings() if b == bn and c in ("KR1", "T2", "K4")) / 1000 if bn == "RS" else BEDS[bn].distance(CRATES) / 1000
        rows.append((nm + (" — krzewy i miskanty" if bn == "RS" else ""), "pole rozsączające RZ", d, "OK (≥ 0,9 m)" if d >= 0.9 else "PRZENIEŚĆ"))
    d = BOR.distance(unary_union([nets["solanka (nowa trasa)"], nets["kanalizacja deszczowa"], nets["zbiornik ZD"]])) / 1000
    rows.append(("rabata borówek (wykop 0,5 m)", "solanka, rura deszczowa, zbiornik ZD", d, "OK (≥ 0,6 m)" if d >= 0.6 else "PRZENIEŚĆ"))
    for nm, g in (("słupki szpaleru winorośli", unary_union([Point(xE(y) - VINE_OFF, y) for y in VINE_POSTS])),):
        d = min(Point(q).distance(g) for q in PROBES.values()) / 1000
        rows.append((nm, "sonda SG3 (fundamenty ≥ 4,0 m)", d, "OK; słupki wbijane 0,8 m, bez betonu" if d >= 4.0 else "PRZENIEŚĆ"))
        d = g.distance(nets["solanka (nowa trasa)"]) / 1000
        rows.append((nm, "solanka", d, "OK" if d >= 3.0 else "PRZENIEŚĆ"))
    d = min(Point(p).distance(Point(q)) for c, p, b in plantings() if c == "V1" for q in PROBES.values()) / 1000
    rows.append(("krzewy winorośli", "sonda SG3", d, "OK (krzew, ≥ 3,0 m); sadzić po wykonaniu sond" if d >= 3.0 else "PRZENIEŚĆ"))
    for code, p, bed in plantings():
        if code in ("KR1", "KR2", "KR3", "KR4"):
            d = Point(p).distance(nets["kanalizacja sanitarna"]) / 1000
            if d < 1.0:
                rows.append((f"{PLANTS[code][1]} ({bed})", "kanalizacja sanitarna", d, "PRZENIEŚĆ"))
            if code == "KR4":
                for nm in ("linia ogrodowa", "kable", "solanka (nowa trasa)"):
                    d = Point(p).distance(nets[nm]) / 1000
                    rows.append((PLANTS[code][1], nm, d, "OK (≥ 0,8 m)" if d >= 0.8 else "PRZENIEŚĆ"))

    def add(a, an, b, bn, dmin, act_ok, act_bad):
        d = a.distance(b) / 1000
        rows.append((an, bn, d, act_ok if d >= dmin - 1e-3 else act_bad))
    posts = unary_union([Point(p).buffer(200) for p in PERG_POSTS])
    zd = Point(*ZD_C).buffer(ZD_R)
    add(ZG, "ZG (śmietnik, drewutnia, domek gospodarczy)", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 0.6, "OK (≥ 0,6 m, wkręty gruntowe)", "PRZENIEŚĆ")
    for k, v in SLUPKI.items():
        add(Point(v["xy"]), f"słupek {k} ({v['name']})", TUB, "brzeg jacuzzi (strefa 1 = 2,0 m, PN-HD 60364-7-702)", 2.0, "OK — poza strefą 1", "PRZENIEŚĆ") if k == "SL3" else None
    add(Point(SLUPKI["SL1"]["xy"]).buffer(150), "słupek SL1", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 0.4, "OK", "PRZENIEŚĆ")
    add(Point(SLUPKI["SL3"]["xy"]).buffer(150), "słupek SL3", nets["solanka (nowa trasa)"], "solanka", 0.7, "OK", "PRZENIEŚĆ")
    add(GRILL_HOT, "korpus grilla (butla w szafce)", Point(SLUPKI["SL3"]["xy"]), "słupek z gniazdami SL3", 0.5, "OK", "PRZENIEŚĆ")
    for nm in ("solanka (nowa trasa)", "kanalizacja deszczowa", "linia ogrodowa", "dolewka DOL"):
        add(TUB_FIELD, "pole pod jacuzzi", nets[nm], nm, 0.3, "OK — nic pod jacuzzi", "PRZENIEŚĆ")
    add(ROBOT, "stacja robota w rabacie zach.", nets["przyłącze wody (x = −3,5)"], "przyłącze wody", 0.2, "OK (stacja na kotwach 10 cm)", "PRZENIEŚĆ")
    add(ROBOT, "stacja robota w rabacie zach.", Point(SLUPKI["SL1"]["xy"]).buffer(130), "słupek SL1 z kranem", 0.2, "OK", "PRZENIEŚĆ")
    add(GREENH, "szklarnia (cokół)", zd, "zbiornik ZD", 0.8, "OK", "KOLIZJA")
    add(RAISED[0], "skrzynia warzywna", zd, "zbiornik ZD", 0.5, "OK", "KOLIZJA")
    add(COMPOST, "kompostownik", zd, "zbiornik ZD", 1.0, "OK", "KOLIZJA")
    add(CRATES, "pole rozsączające RZ", PLOT.exterior, "granica działki", 2.0, "OK (≥ 2,0 m)", "PRZENIEŚĆ")
    add(CRATES, "pole rozsączające RZ", BLD, "budynek", 6.0, "OK (≥ 6 m)", "PRZENIEŚĆ")
    add(STRAW, "skrzynia na truskawki", nets["kanalizacja deszczowa"], "kanalizacja deszczowa i przelew", 0.5, "OK (skrzynia bez fundamentu)", "KOLIZJA")
    add(STRAW, "skrzynia na truskawki", zd, "zbiornik ZD", 0.5, "OK", "KOLIZJA")
    add(STRAW, "skrzynia na truskawki", CRATES, "pole rozsączające RZ", 0.5, "OK", "KOLIZJA")
    add(STRAW, "skrzynia na truskawki", COMPOST, "kompostownik (przejście z taczką)", 0.75, "OK", "ZA WĄSKO")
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
    hs6 = box(5820, Y_JS - 1500, 8820, Y_JS)
    o7 = box(3340, Y_JS - 1200, 4340, Y_JS)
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
        ("przejście wzdłuż tarasiku przy donicy środkowej (między salonem a tarasem głównym)", 0.9, (Y_S - (POTS[1][1] + POT / 2)) / 1000),
        ("donica środkowa ↔ światło HS salonu (wyjście wolne)", 0.3, (10105 - (POTS[1][0] + POT / 2)) / 1000),
        ("krzesło na tarasiku ↔ donica wsch.", 0.3, box(POTS[2][0] - 250, POTS[2][1] - 250, POTS[2][0] + 250, POTS[2][1] + 250).distance(Point(*BAND_SEATS[1][1]).buffer(250)) / 1000),
        ("lilak na pniu ↔ korpus grilla (ciepło)", 0.8, Point(KSHRUB).buffer(550).distance(GRILL_HOT) / 1000),
        ("przejazd robota między narożnikiem tarasu a poszerzoną rabatą zach.", 1.2, Point(-1420, -19400).distance(RW2) / 1000),
        ("jacuzzi ↔ rabata zach. (dostęp do trawnika wokół tarasu)", 1.2, TERR.distance(RW) / 1000),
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
    o3 = LS([(12660, Y_WN), (13440, Y_WN)]).buffer(10)
    path_len = (YN - FENCE_IN - LAND.bounds[3]) / 1000
    slope = (153.98 - 0.01 * (LAND.bounds[3] - DOOR_HINGE[1]) / 1000 - 153.68) / path_len * 100
    tA1 = next(p for _, p, t in TREES if t == "A1")
    tA2 = next(p for _, p, t in TREES if t == "A2")
    cr = [p for c, p, b in plantings() if b in ("RF2", "RISL") and c in ("KR2", "K4", "KR3")]
    edge = min(abs(p[0] - (FPATH.bounds[2] if p[0] > 10675 else FPATH.bounds[0])) - PLANTS[c][5] / 2 * 1000 for c, p, b in plantings()
               if b in ("RF2", "RISL") and c in ("KR2", "K4")) / 1000
    beds_len = (RF2.bounds[3] - RF2.bounds[1] + ISLAND.bounds[3] - ISLAND.bounds[1] + RISL2.bounds[3] - RISL2.bounds[1]) / 2
    rows = [
        ("oś dojścia = oś furtki = oś drzwi Dz1 (odchyłka)", 0.0, abs((FPATH.bounds[0] + FPATH.bounds[2]) / 2 - (WICKET[0] + WICKET[1]) / 2) / 1000, "max"),
        ("szerokość dojścia (2 osoby obok siebie, wózek, walizka)", 1.50, (FPATH.bounds[2] - FPATH.bounds[0]) / 1000, "min"),
        ("podest: wolne miejsce poza łukiem drzwi otwieranych na zewnątrz", 1.20, (LAND.bounds[3] - (DOOR_HINGE[1] + DOOR_LEAF)) / 1000, "min"),
        ("spadek dojścia do furtki [%] (bez stopni, wózek)", 5.0, slope, "max"),
        ("ławka ↔ przeszklenia wnęki (doświetle Dz1-d, okno O3)", 1.0, BENCH.distance(unary_union([glaz, o3])) / 1000, "min"),
        ("ławka ↔ łuk drzwi", 0.9, BENCH.distance(swing) / 1000, "min"),
        ("wolne miejsce przed ławką (do krawędzi podestu i dalej)", 1.0, (BENCH.bounds[1] - LAND.bounds[3]) / 1000, "min"),
        ("ławka ↔ krawędź dojścia (nogi nie wchodzą na trasę)", 0.2, (BENCH.bounds[0] - FPATH.bounds[2]) / 1000, "min"),
        ("połączenie z podjazdem przy linii garażu (wysiadający z auta)", 1.20, (ISLAND.bounds[1] - Y_GN) / 1000, "min"),
        ("gniazda GN-W1 i GN-W2 poza przeszkleniem", 0.3, min(Point(g[1]).distance(unary_union([glaz, o3])) for g in GN[:2]) / 1000, "min"),
        ("hortensje i kosodrzewina ↔ krawędź płyt (mokre liście, śnieg)", 0.20, edge, "min"),
        ("rabaty po obu stronach na śnieg z dojścia (średnia długość [m])", 5.0, beds_len / 1000, "min"),
        ("świdośliwa 'Obelisk' ↔ rury (deszczowa, kanalizacja) [m]", 1.5, min(Point(tA1).distance(LS(RAIN_A)), Point(tA1).distance(LS(SEWER)), Point(tA1).distance(LS(RAIN_BR[6]))) / 1000, "min"),
        ("świdośliwa 'Obelisk' ↔ ściana garażu (korona 1,8 m)", 0.85, Point(tA1).distance(BLD) / 1000, "min"),
        ("świdośliwa Lamarcka ↔ ściana domu (korona 6,2 m po 30 latach)", 3.1, Point(tA2).distance(BLD) / 1000, "min"),
        ("świdośliwa Lamarcka ↔ płyty dojścia i podjazd (owoce w VI) — brzeg korony po 30 latach", 0.5, Point(tA2).buffer(3100).distance(unary_union([FPATH, LAND, BENCH_PAD, DRIVE])) / 1000, "min"),
        ("wolna przerwa w osi włazu szamba między hortensją a grabem F3 (wąż wozu, po 20 latach)", 1.5, (21300 - 1250 - (17300 + 800)) / 1000, "min"),
        ("graby F2, F3 ↔ zbiornik szczelny (pień)", 1.5, min(Point(p).distance(SZ_TANK) for c, p, t in TREES if t in ("F2", "F3")) / 1000, "min"),
        ("rabata pod świdośliwą Lamarcka: bok kwadratu na rysunku = w opisie (3,00 m)", 3.0, (SOL.bounds[2] - SOL.bounds[0]) / 1000, "min"),
        ("trawnik po obu stronach rabaty świdośliwy — równe pasy do koszenia", 1.8, min(SOL.bounds[0] - X_WE, xE(0) - 1650 - SOL.bounds[2]) / 1000, "min"),
        ("rabata pod świdośliwą ↔ właz zbiornika szczelnego Ø 600", 1.0, SOL.distance(Point(18800, 3600).buffer(300)) / 1000, "min"),
        ("kanalizacja ↔ naroże skrzydła wsch. (ława)", 1.0, LS(SEWER).distance(Point(X_WE, Y_104)) / 1000, "min"),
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
            (EQUIP[2][0], EQUIP[2][2].within(PLAY.buffer(1)) and min(Point(p).buffer(350).distance(EQUIP[2][2]) for _, p, _ in TREES) > 0
             and not any(Point(p).buffer(200).intersects(unary_union([EQUIP[1][2], EQUIP[2][2]])) for p in LOGS), EQUIP[2][2].area / 1e6,
             f"w obrysie kory, bez pni i słupków w strefie; zasięg ±{SWING_R / 1000:.2f} m".replace(".", ",")),
            (EQUIP[1][0], EQUIP[1][2].within(unary_union([PLAY, lawn]).buffer(80)), EQUIP[1][2].area / 1e6,
             f"{(EQUIP[1][2].bounds[3] - PLAY.bounds[3]) / 1000:.1f} m wybiegu na trawniku".replace(".", ","))]
    d_tree = min(Point(p).distance(Point(*FIRE_C)) for c, p, _ in TREES if c == "D1") / 1000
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
    (6, "Śmietnik: wiata na 3 pojemniki (zmieszane, papier, plastik) przy ogrodzeniu", "2,0 × 0,9 m, h 1,45", "klapy na siłownikach, drzwiczki; lamele alu czarne, dach zielony", ((ZG_BINS.bounds[0] + ZG_BINS.bounds[2]) / 2, 5750)),
    (7, "Plac gospodarczy na kostce do samego ogrodzenia + miejsce postojowe", "2,5 × 5,0 m", "jak podjazd", (-1350, 4000)),
    (8, "Ławka przy wejściu, plecami do lilaków, przodem do drzwi (zamiast stojaka rowerowego; 5 rowerów w garażu)", "1,6 × 0,45 m", "stal czarna + drewno; za nią 2 lilaki 'Palibin'", (12600, -825)),
    (9, "Ogrodzenie frontowe pełne h 1,60, słupki z bloczków grafit co ok. 2,4 m", "28 m", "lamele aluminiowe czarne", (16500, YN - 250)),
    (10, "Ogrodzenie panelowe 3D h 1,53 na podmurówce oporowej", "ok. 107 m", "panel RAL 9005; podmurówka z prefabr. L h 0,6–0,7", (xE(-7000) - 150, -7000)),
    (11, "Chodnik wzdłuż garażu: od domku gospodarczego prosto na taras; światło z rabaty zach.", "1,0 × 14,2 m", "płyty 60 × 40 jasnoszare", (-920, -5200)),
    (12, "Rabata przed oknem kuchni: lilak na pniu, kosodrzewina 'Mops', lawenda, zioła", "2,05 × 3,1 m", "ściółka z grysu, obrzeże stalowe", (900, -12900)),
    (13, "Grill gazowy wolnostojący pod pergolą (dach uchylony przy grillowaniu); zimą w garażu", "1,4 × 0,6 m", "za nim pas żwirowy 0,35 m od ziół", (1650, -14650)),
    (14, "Jacuzzi dmuchane Ø 2,0 m na polu wzmocnionym, między grillem a stołem", "Ø 2,0, h 0,7", "płyta 12 cm pod wspornikami; pokrywa", TUB_C),
    (15, "Stół 200 × 100 na 6–8 osób", "3,5 × 2,5 m z krzesłami", "pod pergolą", (4100, -16500)),
    (16, "Kanapa przy ścianie salonu, 2 fotele, stolik; gniazda po obu stronach kanapy", "1,9 × 2,7 m", "meble alu + tkanina outdoor", (7350, -16700)),
    (17, "Pergola bioklimatyczna od linii chodnika do ściany salonu, nad grillem", "10,25 × 4,11 m, h 2,80",
     "alu RAL 7024; 3 moduły, 4 słupy; LED, rolety ZIP, promiennik, girlanda, głośniki", (2000, -15400)),
    (18, "Tarasik 1,5 m przy salonie i sypialni: krzesło + stolik przy każdym wyjściu", "9,9 × 1,5 m", "jak taras główny", (11000, -18500)),
    (19, "Skrzynia-siedzisko na poduchy i pokrywę jacuzzi, przy lamelach", "1,2 × 0,5 m", "HPL drewnopodobny; nad nią gniazdo GN-T", (5080, -14100)),
    (20, "Plac zabaw: huśtawka przy wieży z piaskownicą pod podestem, zjeżdżalnia, pnie do skakania", "6,5 × 5,1 m", "kora placowa 30 cm, obrzeże gumowe; później palenisko z wypoczynkiem", (2300, -25600)),
    (21, "Warzywnik: 3 skrzynie podwyższone h 0,7, ścieżki żwirowe, pas borówek od trawnika", "7,3 × 7,5 m + 2,0 × 3,5 m", "skrzynie stal corten 120 × 225", (19200, -30900)),
    (22, "Szklarnia, podświetlana od środka", "3,8 × 2,5 m", "aluminium + szkło hartowane 4 mm, cokół na nasypie", (19900, -27950)),
    (23, "Kompostownik 2-komorowy", "1,4 × 2,1 m", "modrzew, dno z siatki", (15800, -31150)),
    (24, "Trawnik z prostokątów: pas zach. 2,4 m, pas wsch. 2,2 m, front 7,5 × 8,2 m, ogród 24,7 × 5,4 m + część między gajem a warzywnikiem", "—", "bez słupków i pokryw; bez wysp na trawniku głównym; robot koszący", (9300, -22300)),
    (25, "Rabata zach. 1,5 m: 6 grabów 'Frans Fontaine' w dywanie seslerii, przy garażu hortensje", "1,5 m", "graby 1,2 m od granicy", (xW(-19900) + 900, -19900)),
    (26, "Gaj: 3 brzozy 'Doorenbos' w dywanie seslerii, ostnicy i szałwii (arkusz E6-10)", "2,5 m zach., 2,6 m płd.", "ściany z żywopłotu świerkowego; tło placu i paleniska", (-3500, -28200)),
    (27, "Rabata wsch. 1,5 m: moduły miskant – hortensje – kosodrzewina na seslerii; przy winorośli tylko niskie rośliny", "1,5 m", "bez drzew przy ślepej ścianie sypialni", (xE(-9000) - 900, -8900)),
    (28, "Rabata frontowa: 2 graby 'Frans Fontaine', grupa 'Limelight', śmiałek", "1,8 m", "przerwa w osi włazu szamba", (18800, 6350)),
    (29, "Zbiornik deszczówki 6 m³ pod pasem technicznym; właz, zawory i słupek w żwirze", "Ø 2,2 m", "przelew do płaskiego drenażu pod trawnikiem", ZD_C),
    (30, "Zbiornik szczelny 10 m³ (PW IS), właz Ø 600 w trawniku", "3,2 × 2,8 m", "wąż wozu nad ogrodzeniem w osi włazu (4 m)", (18800, 3600)),
    (31, "Wyspa przy furtce: grab kolumnowy, grupa 'Strong Annabelle', lawenda wzdłuż podjazdu", "2,6 × 5,3 m", "lawenda na żwirowym wale, bez podlewania", (7700, 3600)),
    (32, "Rabata płd.: miskant, 'Limelight', szałwia i sesleria na tle żywopłotu (arkusz E6-09)", "gł. 2,2 i 3,0 m", "główny widok z salonu, jadalni i tarasu", (8050, -30300)),
    (33, "Drewutnia 4,0 mp (sezon kominka)", "2,2 × 1,2 m, h 2,2", "tył i boki ażurowe, dach zielony", ((ZG_WOOD.bounds[0] + ZG_WOOD.bounds[2]) / 2, 3650)),
    (34, "Domek gospodarczy: narzędzia, kosiarka, zimą robot i poduchy", "2,05 × 1,2 m, h 2,2", "drzwi dwuskrzydłowe 1,4 m, półki; jak drewutnia", ((ZG_TOOLS.bounds[0] + ZG_TOOLS.bounds[2]) / 2, 1525)),
    (35, "Stacja robota koszącego w rabacie, wyjazd wprost na trawnik", "0,75 × 0,8 m", "zasilanie ze słupka SL1", ((ROBOT.bounds[0] + ROBOT.bounds[2]) / 2, -650)),
    (36, "Słupki SL1–SL4: gniazda, krany przy SL1, SL3, SL4 (arkusz E6-06)", "h 0,60", "stal RAL 7024, w rabatach i żwirze", SLUPKI["SL2"]["xy"]),
    (37, "Dziedziniec wejściowy: świdośliwa 'Obelisk' na tle ślepej ściany garażu, śmiałek darniowy", "1,7 × 2,5 m", "reflektor rzuca cień korony na ścianę", (8950, -300)),
    (38, "Aleja przy dojściu: grupy 'Strong Annabelle', przy furtce pary kosodrzewiny 'Mops', brzeg ze śmiałka; 2 niskie słupki", "obie strony", "arkusz E6-07", (12750, 3120)),
    (39, "Świdośliwa Lamarcka na przecięciu osi trawnika frontowego i linii elewacji garażu, w kwadratowej rabacie ze śmiałkiem i krokusami", "rabata 3,0 × 3,0 m; korona Ø 5 m", "na tle pełnej części ściany, obok okna 1.04 (arkusz E6-13)", (LAMB[0] + 900, LAMB[1] - 900)),
    (40, "Donice mrozoodporne na krawędzi tarasu: kosodrzewina 'Mops' + lawenda", "3 szt. 50 × 50 × 60", "z zasobnikiem wody; kompozyt betonowy grafit", POTS[0]),
    (41, "Żywopłot formowany ze świerka pospolitego: ściana płd. i zach. gaju", f"{HEDGE_POLY.area / HEDGE_W / 1000:.1f} m, h 2,0–2,2, szer. 0,85".replace(".", ",", 1), "3 szt./m; pas serwisowy 0,35 m od strony ogrodu", (2000, -31745)),
    (42, "Skrzynia na truskawki: 18 sadzonek w 2 rzędach, 3 odmiany", "3,0 × 0,8 m, h 0,6", "corten jak skrzynie warzywne; linia kroplująca", (14000, -30300)),
    (43, "Borówki: 5 krzewów w osobnym kwaśnym podłożu ('Duke', 'Bluecrop', 'Chandler') na miejscu malin", "5,7 × 1,4 m", "wykop 0,5 m w geowłókninie, kora sosnowa, zbiór z trawnika", (19500, -24950)),
    (44, "Rabata zach. poszerzona przy narożniku tarasu: 'Pumilio', hortensje, miskant, sesleria", "2,5 × 4,4 m", "łączy taras z gajem, osłania jacuzzi od płd.-zach.", (-3600, -23300)),
    (45, "Winorośl 'Solaris': 6 krzewów na stalowym szpalerze z 4 poziomami drutów, Guyot", "7,2 m, h 1,95", "stal grafit RAL 7024, słupki wbijane co 3,60 m (arkusz E6-14)", (xE(-21000) - 1150, -21250)),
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
