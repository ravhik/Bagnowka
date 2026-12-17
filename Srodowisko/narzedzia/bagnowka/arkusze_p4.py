# -*- coding: utf-8 -*-
"""Arkusze projektu docelowego P4 (A2), część 1: P4-01 przegląd, P4-02 rzut, P4-03 wspólne rozwinięcie, P4-04 ściana robocza i półwysep, P4-05 drzwi spiżarni, P4-06 słupek piekarnika i panel, P4-07 lodówka i kącik kawowy.
Model bazowy F = stan bez zgód projektantów; Z = po zgodzie (otwór D4 95 cm, wnęka lodówki); P = przyszłe miejsce psa."""
import csv
from functools import lru_cache

import yaml
from PIL import Image
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from . import kinematyka, sciezki as S
from .arkusze import WID, _rozw
from .arkusze_kuchnia import uwagi
from .arkusze_p2 import BR, DEK, NP, _tab_moduly, b, plan, wstaw
from .arkusze_p2b import okno_poz, przek
from .arkusze_p3 import mini, przecinek
from .cad import Rys
from .model import Model
from .scenariusze import Scenariusze

STAD = "PROJEKT DOCELOWY P4 — do uzgodnień branżowych"
WID.update({
    "Wf": ("Bok wolnostojący półwyspu, widok na południe", (6100, -10840), 180, 1750, 330, (0, 0), ("K-HOKER2", "K-HOKER3", "J-KRZ1", "J-KRZ4", "J-STOL")),
    "Pn": ("Panel sterowania przy schodach", (5700, -8975), 0, 1150, 700, (0, 0), ()),
    "Ln": ("Kącik kawowy i lodówka", (2635, -8975), 0, 2200, 800, (240, 0), ("KA-6", "KA-BL1", "KA-BL2", "KA-COK")),
    "Uz": ("Moduł uniwersalny", (7320, -8596), 0, 2320, 1100, (0, 0), ("J-STOL", "J-KRZ1", "J-KRZ2", "J-KRZ3", "J-KRZ4", "J-KRZ5", "J-KRZ6")),
})


def ark(nr, tytul, pod, skala, m, br=BR):
    return Rys("A2", nr, tytul, pod, br, skala, m, stadium=STAD)


@lru_cache(None)
def mod(w):
    return Model(wariant=w)


@lru_cache(None)
def sc(w):
    return Scenariusze(mod(w))


def scen():
    with open(S.WYJ["qa"] / "scenariusze.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def zgody():
    return yaml.safe_load((S.DANE / "rejestr_zgod.yaml").read_text(encoding="utf-8"))["zgody"]


def X(*v):
    return [q - NP[0] for q in v]


def bryla(r, g, mat, lw=35, w="W-ZABUDOWA"):
    r.wypelnij(g, mat)
    r.linie(g.boundary, w, lineweight=lw)


KASZ, DAB, KAM, SKL, HPL_, MUR, LED_ = (206, 194, 178), (206, 168, 122), (238, 232, 221), (214, 190, 150), (196, 186, 172), (176, 176, 172), (255, 214, 120)


# ================================================================= P4-01
ARKUSZE = [("P4-01", "Przegląd"), ("P4-02", "Rzut"), ("P4-03", "Wspólne rozwinięcie i materiały"), ("P4-04", "Ściana robocza i półwysep"), ("P4-05", "Drzwi spiżarni"), ("P4-06", "Słupek piekarnika i panel"), ("P4-07", "Lodówka i kącik kawowy"), ("P4-08", "Zabudowa schodów i robot"),
           ("P4-09", "Moduł uniwersalny"), ("P4-10", "Spiżarnia"), ("P4-11", "Ergonomia"), ("P4-12", "Punkty elektryczne"), ("P4-13", "Oświetlenie i sterowanie"), ("P4-14", "Wod-kan i wentylacja"), ("P4-15", "Rejestr zgód"), ("P4-16", "Urządzenia, okucia, materiały")]


def p01(m):
    r = ark("P4-01", "Projekt docelowy — kuchnia, spiżarnia, zabudowa pod schodami", "Wizualizacje z modelu, z którego powstały rysunki; stan bez zgód projektantów branżowych", "—", m)
    y = wstaw(r, "02_kuchnia_i_schody", 24, 386, 276)
    y = wstaw(r, "16a_elewacja", 24, y - 3, 276, "Jedna ściana od kącika kawowego do ostatniego stopnia: kaszmir do końca słupka piekarnika, dąb od początku schodów")
    for i, (n, t) in enumerate((("05_polwysep_bok_kamienny", "Bok półwyspu z tego samego kamienia co blat"), ("15a_modul_dzis", "Dziś: zamknięta szafka"), ("15c_modul_pies", "Kiedyś: wnęka na legowisko"))):
        wstaw(r, n, 24 + i * 92.7, y - 3, 90.6, t)
    wstaw(r, "12c_spizarnia_i_piekarnik_otwarte", 306, 386, 92, "Spiżarnia i piekarnik otwarte jednocześnie")
    x, w = 404, 180
    wi = [["Półwysep", "240 × 100, 3 hokery, bok z konglomeratu do posadzki na ucios 45°, od hokerów dąb"], ["Materiały", "kaszmir do końca słupka piekarnika, dąb od pierwszego modułu pod schodami, jeden ciemny cokół"], ["Drzwi spiżarni", "skrzydło 90 cm w licu frontów, do tunelu; w przejściu dębowe półki na przyprawy i oleje"], ["Piekarnik", "NEFF Slide&Hide: drzwi chowane pod komorę, droga obok 75 cm"],
          ["Lodówka", "bez ingerencji w ścianę; cofnięcie o 10,5 cm czeka na zgodę"], ["Stół", "oś 8,25 m; pas 120 cm między hokerami a stołem"], ["Robot", "garaż z otworem 60 × 15, wyjazd wolny na 3,48 m"], ["Moduł uniwersalny", "120 cm: dziś szafka, w przyszłości wnęka na legowisko 100 × 70"], ["Sterowanie", "4 + 2 klawisze i jeden tablet; światło działa bez sieci"]]
    y = r.tabela(x, 386, [("", 34), ("Rozwiązanie", w - 34)], wi, 2.3, 1.3, "CO PRZYJĘTO")
    q = scen()
    zle = [z for z in q if not z["P4 bez zgody ocena"].startswith("OK")]
    y = uwagi(r, x, y - 4, w, [f"Sprawdzono {len(q)} codziennych i świątecznych sytuacji. Bez zgód projektantów {len(q) - len(zle)} z {len(q)} mieści się w wymaganiach.",
                               "Wyjątek: wejście z zakupami do spiżarni ma 70 cm zamiast 75 cm. Przyczyną jest otwór 80 cm z projektu budowlanego. Po zgodzie na otwór 95 cm przejście ma 85 cm i wszystkie sytuacje są spełnione."], 2.4, tytul="ERGONOMIA", odst=1.2)
    y = uwagi(r, x, y - 3, w, ["Zmiany wymagające podpisu projektanta branżowego są w osobnym rejestrze P4-15: rekomendacja, bezpieczna alternatywa i termin. Dwie warto uzgodnić najpierw: otwór drzwi spiżarni (Z-1) i pion S1 (Z-3)."], 2.4, tytul="ZGODY", odst=1.2)
    h = (len(ARKUSZE) + 1) // 2
    r.tabela(x, y - 4, [("Arkusz", 16), ("Treść", 72)], [list(a) for a in ARKUSZE[:h]], 2.1, .9, "ARKUSZE")
    r.tabela(x + 92, y - 4, [("Arkusz", 16), ("Treść", 72)], [list(a) for a in ARKUSZE[h:]], 2.1, .9, " ")
    return r


# ================================================================= P4-02
NUM = {"KA-1": (2940, -12940), "KA-2": (2790, -12020), "KA-3": (3090, -11420), "KA-4": (3140, -10800), "KA-5": (3060, -10270), "KA-6": (3080, -9790), "KD-1": (3560, -9520), "KK-1": (2900, -9290), "KB-1": (3830, -9300), "K-LOD": (4240, -9250), "KB-2": (5300, -9420), "KB-3": (5770, -9250),
       "KB-4": (6180, -9330), "ZS-0": (6600, -9300), "ZS-3": (7020, -9470), "ZS-1": (7760, -9380), "ZS-4": (8520, -9300), "KC-1": (4960, -11000), "KC-3": (4960, -12700), "KS-1": (5380, -12870), "PW-2": (3935, -7900), "PN-1": (4400, -7380), "PE-1": (5950, -8010)}


def p02(m):
    s = 25
    r = ark("P4-02", "Rzut zwymiarowany", "Cięcie +1,10; wymiary w cm w świetle wykończenia; układ bez zgód projektantów (otwór D4 80 cm, lodówka przed ścianą)", "1:25", m)
    plan(r, m, s, posadzki=True, bez=DEK + ("MEB-KRZ", "MEB-STOL"), pom={"1.11": (3905, -12250), "1.13": (4800, -8250)})
    W = r.wymiary
    W([-13185, -11820, -10120, -9455, -8975], 2060, s, "y", 2160)
    W([2180, 2380, 2620, 3340, 4340, 5820, 8820], -13990, s, "x", -13700, strona=-1)
    W([2803, 3291, 3761, 4740, 5640, 5880, 6480, 6720, 7320, 7920, 9120, 9403], -9930, s, "x", -9615, strona=-1)
    pw = b(m, "B-KC")
    W([2635, 3261, pw[0], pw[2], b(m, "K-HOKER2")[2], b(m, "J-STOL")[0]], -11430, s, "x")
    W([pw[1], pw[3], -9615], 4400, s, "y", 4558)
    W(sorted([-13185] + [m.el(f"K-HOKER{i}").xyz[1] for i in (1, 2, 3)] + [pw[3]]), 6330, s, "y", 6045, strona=-1)
    W([3735, 4135, 5685, 6305], -8560, s, "x")
    W([-9615, -8975, -8825, -7615, -7015], 5290, s, "y", strona=-1)
    W([-9615, -8574], 9980, s, "y", strona=-1)
    W([b(m, "J-KRZ2")[3], -9615], 8560, s, "y", strona=-1)
    W([b(m, "J-STOL")[0], b(m, "J-STOL")[2]], -12360, s, "x", b(m, "J-STOL")[1], strona=-1)
    for i, p in NUM.items():
        e = next((e for e in m.elementy if e.id == i), None)
        if e is not None and e.nr:
            r.numer(e.nr, p, s, 2.4, 2.0)
    for i in (1, 2, 3):
        r.numer("23", (5880, m.el(f"K-HOKER{i}").xyz[1]), s, 2.4, 2.0)
    for e in ("J-STOL", "J-KRZ1", "J-KRZ2", "J-KRZ3", "J-KRZ4", "J-KRZ5", "J-KRZ6"):
        r.linie(m.el(e).ob.obrys("z").boundary, "W-MEBLE", lineweight=18)
    for i in ("KB-3", "ZS-0", "ZS-4", "ZS-6"):                                # moduły niższe niż cięcie albo zasłonięte — sam obrys
        g = m.el(i).ob.obrys("z")
        r.linie((g.convex_hull if i != "ZS-6" else box(9120, -9615, 9403, -9596)).boundary, "W-ZABUDOWA", lineweight=25)
    r.linia((8520, -9596), (8520, -9036), "A-NAD", lineweight=18)
    r.linie(box(7020 - 210, -12900, 7020 + 210, -9616).boundary, "K-STREFA", linetype="KRESKOWA")
    r.tekst("wolny pas robota 42 cm", (7020, -12450), 1.9, s, "MC", "K-STREFA", rot=90, tlo=True)
    for t, p, kk in ((["O1 FIX 170 × 137"], (2300, -11500), [180]), (["O7 100 × 230"], (3900, -13560), [270, 250]), (["O6 HS 300 × 230"], (6900, -13560), [270]), (["T-0.2 żelbet (Z-8)"], (2600, -8900), [110, 120, 105, 130]), (["O11 — EI 30 (Z-5)"], (5140, -6900), [80, 90, 70]), (["pion S1 (Z-3)"], (4540, -8760), [60, 75, 45]),
                     (["KL26 h 110"], (3200, -13180), [60, 80, 100]), (["KL25 i tablet"], (6600, -9620), [250, 270, 290]), (["bok z konglomeratu"], (5000, -10790), [70, 90, 110]), (["bieg schodów nad zabudową"], (8900, -9000), [60, 45, 30])):
        r.opis(t, p, s, 1.8, "X-OPISY", 7, None, kier=kk, tlo=True, maxr=60)
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    y = _tab_moduly(r, m, 404, 386, 180, ("KA", "KD", "KK", "KB", "ZS", "KC", "KS"), "MODUŁY", h=1.8, pad=.5)
    y = r.tabela(404, y - 4, [("Odległość [cm]", 110), ("Jest", 22), ("Wymagane", 48)], [["Wejście do kuchni: półwysep – zabudowa", "117", "≥ 90"], ["Przejście robocze: ciąg – półwysep", "129,7", "≥ 120 dla dwóch osób"], ["Hokery – krawędź stołu", "120,5", "≥ 90"], ["Krzesła dosunięte – zabudowa schodów", "95,5", "≥ 90"], ["Hoker – hoker, w osi", "62", "≥ 60"], ["Pas wyjazdowy robota", "42 × 348", "42 × 100"]], 2.1, .9, "PRZEJŚCIA")
    y = uwagi(r, 404, y - 3, 180, ["1. Wymiary zabudowy sprawdzić na budowie po tynkach i wylewkach; zapas na ścianach: KB-1 i panel ZS-0 mają listwy dopasowujące 10 mm.", "2. Stół na co dzień w osi x 8,25. Na święta rozłożony do 340 cm i przesunięty o 40 cm na zachód.", "3. Po zgodzie Z-1 i Z-2 zmienia się tylko otwór w ściance i położenie lodówki (P4-05, P4-07)."], 2.1)
    wstaw(r, "23_rzut", 416, y - 2, 156)
    return r


# ================================================================= P4-03
def p03(m):
    s = 25
    r = ark("P4-03", "Wspólne rozwinięcie: kącik – lodówka – spiżarnia – piekarnik – schody", "Jedno lico frontów y −9,615; czerwone linie porządkują podziały; linie przerywane — otwieranie (wierzchołek przy zawiasach)", "1:25, 1:1", m)
    T = (0, 0)
    _rozw(r, m, "N", T, s, pomy=(), opis_pkt=False, lancuch_pkt=False, otwieranie=True, tytul=False, dol=[0] + X(2803, 3282, 3761, 4740, 5640, 5880, 6480, 6720, 7320, 7920, 9120, 9403, 9540), gora=[[0] + X(3761, 6480, 9540)], piony=[[0, 100, 495, 890, 910, 1505, 2200, 2780, 2800]], rzedne=[],
          numery=[("08", (890, 250)), ("09", (410, 2480)), ("09", (890, 1880)), ("11", (1340, 2480)), ("12", (1595, 1300)), ("13", (2400, 1500)), ("15", (3125, 1500)), ("14", (3545, 1750)), ("16", (3965, 750)), ("17", (4385, 600)), ("17", (4385, 1300)), ("18", (4985, 600)), ("19", (5585, 420)), ("19", (6100, 250))])
    for z, x1 in ((100, 6800), (910, 5700), (2200, 3845)):
        r.linia((-60, z), (x1, z), "A-OSIE", lineweight=35)
    for z, tt in ((100, "+0,10 cokół, jeden kolor"), (910, "+0,91 blat – frez – piekarnik"), (2200, "+2,20 wnęka – drzwi – klapa"), (2780, "+2,78 góra")):
        r.tekst(tt, (7330, z), 1.9, s, "ML", "X-WYMIARY")
    r.linia((X(6480)[0], -60), (X(6480)[0], 2860), "A-OSIE", lineweight=35)
    r.tekst("KASZMIR", (2600, 2905), 2.6, s, "MC", gr=True)
    r.tekst("DĄB", (5300, 2905), 2.6, s, "MC", gr=True)
    r.rzutnia(24, 214, 372, 172, (3960, 1260), s)
    wstaw(r, "16b_elewacja_otwarta", 24, 208, 372, "To samo lico z otwartymi drzwiami: spiżarnia, piekarnik, garaż robota, szafa gospodarcza, moduł uniwersalny")
    x, w = 404, 180
    wi = [["Granica materiałów", "x 6,48 — koniec kuchni i początek skosu. W P3 dąb zaczynał się przed piekarnikiem: słupek urządzenia wyglądał jak część schodów, a kaszmir kończył się przypadkowo na drzwiach"], ["Piekarnik w kaszmirze", "czarne szkło lodówki i piekarnika leży na jednym jasnym tle; dąb zostaje spokojną płaszczyzną schodów"],
          ["Dąb w kuchni", "wraca w trzech miejscach: wnęka na filiżanki, półki w przejściu, półwysep od hokerów"], ["Usłojenie", "pionowe, liście okleiny kolejno z jednego pakietu od ZS-0 do ZS-6; front nad i pod frezem z jednego arkusza"], ["Cokół", "ciemny greige na całej długości; bez kratki w innym kolorze"], ["Skos", "jedna prosta równoległa do biegu, listwa dębowa 8 cm zamyka krawędź"]]
    y = r.tabela(x, 386, [("Decyzja", 34), ("Uzasadnienie", w - 34)], wi, 2.1, 1.1, "KOMPOZYCJA")
    wi = [["Piekarnik do sufitu, kaszmir", "jak na szkicu"], ["Wąski panel z tabletem i włącznikiem", "jak na szkicu, 24 cm"], ["Stacja robota, otwór przy posadzce", "jak na szkicu, 60 cm"], ["Szafa gospodarcza", "jak na szkicu, 60 cm"], ["Legowisko w przyszłości", "jak na szkicu, 120 cm"], ["Mała końcówka", "stały klin 28 cm"], ["Ciągły skos i cokół", "jak na szkicu"]]
    y = r.tabela(x, y - 5, [("Szkic inwestora (od lewej)", 84), ("Projekt", w - 84)], wi, 2.1, 1.0, "ZGODNOŚĆ ZE SZKICEM")
    y = uwagi(r, x, y - 3, w, ["Kolor kaszmiru wybrać z próbki na miejscu, przy świetle 3000 K i dziennym: NCS S 2505-Y30R jest punktem wyjścia, nie zamówieniem."], 2.1) - 3
    DET = [("Frez chwytowy w froncie 19", [(affinity.scale(Polygon([(0, 0), (19, 0), (19, 20), (8, 20), (8, 40), (19, 40), (19, 60), (0, 60)]), -1, 1, origin=(9.5, 0)), DAB)], [("y", (0, 20, 40, 60), -8, 0, 1), ("x", (0, 11, 19), -8, 0, -1)], "linia +0,90: szuflady, garaż, szafy"),
           ("Styk kaszmir – dąb, rzut", [(box(-12, 0, 18, 19), KASZ), (box(21, 0, 52, 19), DAB), (box(0, 19, 18, 50), KASZ), (box(21, 19, 39, 50), HPL_)], [("x", (18, 21), -8, 0, -1), ("y", (0, 19), -20, -12, 1)], "x 6,48: fuga 3 mm jak wszędzie"),
           ("Cokół, przekrój", [(box(-20, 24, -1, 60), KASZ), (box(-1, 24, 45, 42), (235, 231, 224)), (box(29, -8, 39, 22), (116, 106, 94)), (box(-28, -12, 50, -8), MUR)], [("x", (-20, 29), -20, -12, -1)], "cofnięty 49 mm; na drzwiach pas zlicowany"),
           ("Front pod biegiem, przekrój", [(box(-10, -10, 9, 26), DAB), (box(9, 4, 25, 26), DAB), (box(27, 38, 52, 60), (232, 230, 226)), (box(9, -10, 45, 0), (235, 231, 224))], [("y", (26, 38), 60, 52, -1)], "12 mm cienia do boku biegu")]
    for k, (tt, br_, wy, op) in enumerate(DET):
        D = (100000 + 1000 * k, 0)
        for g, c in br_:
            bryla(r, affinity.translate(g, *D), c)
        for ki, v, ba, od, st in wy:
            r.wymiary([q + D[0 if ki == "x" else 1] for q in v], ba + D[1 if ki == "x" else 0], 1, ki, od + D[1 if ki == "x" else 0], j="mm", strona=st)
        xx, yy = x + (k % 2) * 91, y - 5 - (k // 2) * 97
        r.pt(tt + "   1:1", xx, yy, 2.2, gr=True)
        r.rzutnia(xx, yy - 88, 88, 86, (D[0] + 18, 20), 1)
        r.pt(op, xx, yy - 91, 1.9)
    return r


# ================================================================= P4-04
def _ucios(r, D):
    """Detal 1:1: blat 20 i bok 20 na ucios 45°, sklejka 19 pod bokiem, pas nośny pod blatem."""
    for g, c in ((Polygon([(0, 70), (20, 50), (112, 50), (112, 70)]), KAM), (Polygon([(0, 68.6), (0, -40), (20, -40), (20, 48.6)]), KAM), (box(22, -40, 41, 48), SKL), (box(43, 30, 112, 48), SKL)):
        bryla(r, affinity.translate(g, *D), c)
    r.wymiary([D[0] + v for v in (0, 20, 22, 41)], D[1] - 50, 1, "x", D[1] - 40, j="mm", strona=-1)
    r.wymiary([D[1] + v for v in (50, 70)], D[0] - 8, 1, "y", D[0], j="mm")
    for p, q, t in (((10, 59), (28, 94), "ucios 45°, klej epoksydowy w kolorze płyty"), ((1, 69), (28, 86), "krawędź fazowana 1 × 1, spoina ok. 1 mm"), ((21, 10), (50, 14), "silikon punktowo, 2 mm"), ((31, -10), (50, -6), "sklejka 19 wodoodporna"), ((80, 39), (62, 22), "pas sklejki")):
        r.odnosnik((D[0] + p[0], D[1] + p[1]), (D[0] + q[0], D[1] + q[1]), t, 1, 2.0)


def p04(m):
    s = 25
    r = ark("P4-04", "Ściana robocza i półwysep", "Widoki z modelu; hokery i stół pominięte tam, gdzie zasłaniają zabudowę; detal połączenia blatu z bokiem w skali 1:1", "1:25, 1:20, 1:1", m)
    _rozw(r, m, "Aw", (0, 0), s, pomy=("1.11",), lancuch_pkt=False, dol=[0, 600, 1200, 1830, 2630, 3230, 3730], piony=[[0, 100, 890, 910, 1560, 2800]], rzedne=[])
    r.rzutnia(24, 233, 222, 153, (2130, 1310), s)
    opc = dict(pomy=("1.11",), lancuch_pkt=False, rzedne=[], tytul=False)
    _rozw(r, m, "D2", (10000, 0), s, dol=[285, 326, 1106, 1886, 2666, 2685], piony=[[0, 100, 890, 910]], **opc)
    _rozw(r, m, "E2", (16000, 0), s, dol=[0, 150, 500, 2359, 2400], piony=[[0, 100, 890, 910]], otwieranie=False, **opc)
    _rozw(r, m, "Wf", (24000, 0), s, opis_pkt=False, otwieranie=False, dol=[542, 1542], piony=[[0, 890, 910]], **opc)
    przek(r, m, (30000, 0), s, "Przekrój przez szuflady", (4900, -13185), 90, 2560, 300, [0, 100, 890, 910], [0, 2359, 2400], [], z=(-290, 1250))
    for x, y, w, h, c, t in ((24, 147, 130, 78, (11300, 430), "Od kuchni, widok na wschód"), (158, 147, 96, 78, (24000 + 850, 430), "Bok wolnostojący od przejścia"), (24, 58, 130, 78, (17125, 430), "Od jadalni, hokery pominięte"), (158, 58, 120, 82, (31230, 480), "")):
        r.rzutnia(x, y, w, h, c, s)
        if t: r.pt(t + "   1:25", x, y + h + 1.2, 2.4, gr=True)
    D = (200000, 0)
    _ucios(r, D)
    r.pt("Połączenie blatu z bokiem   1:1", 282, 225.5 + 1, 2.6, gr=True)
    r.rzutnia(282, 66, 118, 158, (D[0] + 46, D[1] + 22), 1)
    y = wstaw(r, "05_polwysep_bok_kamienny", 250, 386, 150, "Bok z konglomeratu: płaszczyzna blatu schodzi do posadzki")
    x, w = 404, 180
    wi = [["Płyta", "Technistone Noble Ivory White 20 mm, polerowana; format płyty 318,5 × 155 cm"], ["Podział", "blat 240 × 100 z jednej płyty; bok 100 × 89 z tej samej płyty obok blatu, żeby wzór przeszedł przez krawędź. Zlewozmywakowy ciąg z drugiej płyty — plan cięcia robi kamieniarz"], ["Połączenie", "ucios 45° klejony w warsztacie lub na miejscu na pasach; krawędź fazowana 1 × 1 mm, spoina w kolorze płyty"],
          ["Podparcie", "bok klejony do sklejki wodoodpornej 19 mm na całej powierzchni; blat na korpusach i pasach sklejki; nawis 38 cm podparty 3 wspornikami stalowymi przykręconymi do korpusów"], ["Posadzka", "bok stoi na podkładkach 2 mm nad gresem, szczelina silikonem; nie przenosi ruchów posadzki"], ["Masa boku", "ok. 45 kg (przyjęto 2500 kg/m³) — montaż w dwie osoby"], ["Od hokerów", "dąb pod nawisem: cieplejszy w dotyku i odporny na buty; pas kopany 10 cm w kolorze cokołu"]]
    y = r.tabela(x, 386, [("", 28), ("Półwysep", w - 28)], wi, 2.1, 1.1, "PÓŁWYSEP 240 × 100")
    wi = [["Hokery", "3 × 62 cm, oś ostatniego 85 cm od ściany; nawis 38 cm na kolana"], ["Szafka końcowa KS-1", "3 szuflady od jadalni: serwetki, świeczki, ładowarki"], ["Gniazda", "GN25 pod nawisem h 75, GN81 na ścianie nad blatem h 110"], ["Wejście", "117 cm między półwyspem a zabudową, przy otwartej lodówce 78 cm"]]
    y = r.tabela(x, y - 5, [("", 34), ("Użytkowanie", w - 34)], wi, 2.1, 1.0)
    y = uwagi(r, x, y - 3, w, ["1. Ucios 45° w płycie 20 mm potwierdza kamieniarz na próbce; karta producenta go nie opisuje. Jeśli odmówi: styk czołowy, spoina 1 mm na boku, niewidoczna od hokerów.", "2. Wzór blatu i boku zatwierdzić na zdjęciu płyt ułożonych obok siebie, przed cięciem.", "3. Mocowanie wsporników nawisu: stolarz, obciążenie skupione na krawędzi przyjęto 100 kg (założenie)."], 2.1)
    y = wstaw(r, "06_polwysep_od_stolu", x, y - 2, 132)
    wstaw(r, "07_polwysep_od_zlewu", x, y - 3, 132)
    return r


# ================================================================= P4-05
def _detal_drzwi(r, D, s=5):
    """Rzut 1:5: słupek zawiasowy, skrzydło 46, schowek przejścia z półkami, po obu stronach 3 mm fugi."""
    x0 = 4640
    q = lambda a, c, e, d: affinity.translate(box(a - x0, c + 9615, e - x0, d + 9615), *D)
    for g, c in ((q(4680, -9615, 4740, -9380), KASZ), (q(4743, -9615, 5638, -9603), KASZ), (q(4743, -9603, 5638, -9569), SKL), (q(5642, -9615, 5878, -9596), KASZ), (q(5862, -9596, 5880, -9380), KASZ), (q(5655, -9596, 5695, -9556), SKL), (q(5656, -9555, 5862, -9380), DAB)):
        bryla(r, g, c)
    for a in (4712, 4748):                                                    # zawias 3D: kieszenie w słupku i w skrzydle
        g = q(a, -9597, a + 26, -9575)
        bryla(r, g, (188, 188, 188), 18, "W-AGD")
    bryla(r, q(5600, -9592, 5636, -9574), (120, 120, 120), 18, "W-AGD")
    bryla(r, q(5640, -9590, 5655, -9576), (120, 120, 120), 18, "W-AGD")
    r.wymiary([D[0] + v - x0 for v in (4680, 4740, 4743, 5638.5, 5642, 5878)], D[1] - 34, s, "x", D[1], j="mm", strona=-1)
    r.wymiary([D[1] + v for v in (0, 12, 46)], D[0] + 20, s, "y", D[0] + 40, j="mm")
    for p, o, t in (((4728, -9480), (4790, -9420), "słupek 60: kantówka klejona pod zawiasy 3D"), ((4760, -9586), (4800, -9470), "3 zawiasy kryte 3D, oś od strony tunelu"), ((5100, -9609), (4960, -9530), "okładzina 12 mm: ten sam lakier co fronty"), ((5618, -9583), (5500, -9510), "zatrzask magnetyczny, pchnięcie otwiera"),
                    ((5675, -9576), (5520, -9400), "słupek zamkowy 40 × 40 z uszczelką"), ((5760, -9450), (5910, -9420), "półki dębowe od strony przejścia")):
        r.odnosnik((D[0] + p[0] - x0, D[1] + p[1] + 9615), (D[0] + o[0] - x0, D[1] + o[1] + 9615), t, s, 2.0)


def p05(m):
    r = ark("P4-05", "Wejście do spiżarni jako część zabudowy", "Analiza zdjęcia referencyjnego, rzuty bez zgody i po zgodzie na szerszy otwór, szczegół skrzydła; schemat wrębu i zawiasów potwierdza producent drzwi", "1:20, 1:5", m)
    s = 20
    f = S.DANE / "zrodla_P4" / "drzwi_spizarni_zdjecie_referencyjne.jpg"
    a, c = Image.open(f).size
    h = 118
    w0 = h * a / c
    r.obraz(f, 24, 386 - h, w0, h)
    r.pt("Zdjęcie inwestora", 24, 386 - h - 3.6, 2.2)
    wstaw(r, "13_przejscie_i_polki", 24 + w0 + 3, 386, h * .99, "Projekt (po zgodzie Z-1)")
    wstaw(r, "12a_drzwi_zamkniete", 24 + w0 + 3 + h * .99 + 3, 386, 86, "Zamknięte: front jak pozostałe")
    wstaw(r, "12b_drzwi_w_polowie", 24 + w0 + 3 + h * .99 + 3, 316, 86, "W połowie otwarcia")
    o2 = (3700, -10060, 6620, -8560)
    for i, (n, t) in enumerate((("F", "Bez zgody — otwór 80 cm wg PB: przejście ok. 70 cm"), ("Z", "Po zgodzie Z-1 — otwór 95 cm: przejście ok. 85 cm; lodówka cofnięta wg Z-2"))):
        q = mod(n)
        x = 24 + i * 186
        if i == 0:
            plan(r, q, s, posadzki=False, bez=DEK, x=x, y=161, okno=o2, osie=False)
            D = (0, 0)
        else:
            from . import rzuty as RZ
            D = (0, 0)
            r2 = r
            m0 = r.m
            blk = r.d.blocks.new("RZUT_Z")                                    # drugi stan tego samego miejsca — blok przesunięty poza rysunek
            r2.m = blk
            RZ.rzut_okna(r2, q, s, o2, False, False, True, DEK)
            r2.m = m0
            D = (40000, 0)
            r.m.add_blockref("RZUT_Z", D)
            r.rzutnia(x, 161, (o2[2] - o2[0]) / s, (o2[3] - o2[1]) / s, ((o2[0] + o2[2]) / 2 + D[0], (o2[1] + o2[3]) / 2), s)
        R_ = {(i_, n_): fn for i_, n_, _r, _o, fn in kinematyka.ruchy(q)}
        g = affinity.translate(unary_union([k.sylwetka("z") for k in R_["KB-2", 0](1)]), *D)
        bryla(r, g, (222, 182, 138), 35, "A-OTWIERANIE")
        r.m.add_arc((4743 + D[0], -9575), 894, 0, 90, dxfattribs={"layer": "A-OTWIERANIE"})
        otw = q.ar["otwory"]["D4"]["rect"]
        lic = 4789
        r.wymiary([v + D[0] for v in (lic, otw[2] - 15)], -8760, s, "x", -8840)
        r.wymiary([v + D[0] for v in (4680, 4740, 5640, 5880)], -9760, s, "x", -9615, strona=-1)
        r.wymiary([-9615, -8975, -8825], 3770 + D[0], s, "y", strona=1)
        for tt, p, kk in ((["półki gł. 20"], (5760, -9200), [60, 80]), (["lodówka"], (4230, -9330), [90])):
            r.opis(tt, (p[0] + D[0], p[1]), s, 1.9, "X-OPISY", 3, None, kier=kk, maxr=60, gr1=False, tlo=True)
        r.pt(t + "   1:20", x, 238.5, 2.4, gr=True)
    D = (200000, 0)
    _detal_drzwi(r, D)
    r.rzutnia(24, 46, 300, 96, (D[0] + 700, D[1] + 100), 5)
    r.pt("Skrzydło w licu frontów, rzut   1:5", 24, 145, 2.6, gr=True)
    x, w = 404, 180
    wi = [["Skrzydło w jednym licu i kolorze z frontami", "tak: okładzina 12 mm, fuga 3 mm, ten sam lakier"], ["Skrzydło wchodzi do przejścia i stoi przy boku", "tak: 90°, przy słupku lodówki"], ["Otwarte półki w boku przejścia, ok. 16 cm", "tak: 7 półek gł. 20 cm, szer. 21 cm"], ["Cokół biegnie przez drzwi", "tak: pas w kolorze cokołu na skrzydle"], ["Podświetlona nisza u góry", "zastąpiona wnęką na filiżanki w kąciku; nad drzwiami pełna nadstawka"]]
    y = r.tabela(x, 386, [("Na zdjęciu", 84), ("W projekcie", w - 84)], wi, 2.1, 1.1, "CO PRZENIESIONO ZE ZDJĘCIA")
    wi = [["Na zewnątrz, 90°", "wejście do kuchni 20–37 cm", "odrzucone"], ["Na zewnątrz, 150°", "zasłania piekarnik i półki", "odrzucone"], ["Dwa skrzydła 45 cm", "słupki i podwójne okucia, szczelina na środku", "odrzucone"], ["Przesuwne w ścianie", "ściana 12 cm bez miejsca na kasetę", "odrzucone"], ["Obrotowo-wsuwane", "skrzydło 35–40 kg ponad nośność okuć meblowych", "odrzucone"], ["Do tunelu, w licu", "nie wchodzi do kuchni; działa przy otwartym piekarniku", "przyjęte"]]
    y = r.tabela(x, y - 4, [("Otwieranie", 42), ("Skutek", w - 66), ("", 24)], wi, 2.1, 1.0, "SPOSÓB OTWIERANIA")
    wi = [["Skrzydło", "89,4 × 219 × 4,6 cm, rdzeń stabilny klejony + okładzina MDF 12; masę (ok. 40–45 kg, szacunek) podaje producent"], ["Zawiasy", "3 szt. kryte 3D do 100 kg, ref. Simonswerk TECTUS TE 540 3D A8"], ["Zamykanie", "samozamykacz kryty z blokadą 90°, ref. dormakaba ITS 96 albo GEZE Boxer; grubość skrzydła dla wersji z blokadą potwierdzić w karcie"],
          ["Obsługa", "pchnięcie biodrem z kuchni; od spiżarni pochwyt wpuszczany h 90–120"], ["Gotowe systemy", "Porta HIDE: do 40 kg i okładzina do 2 mm — za mało; systemy rewersyjne 45 mm (LAGRUS, Eclisse) bliżej, ale okładzina 12 mm wymaga uzgodnienia"], ["Powietrze", "szczelina 10 mm pod skrzydłem, 89 cm²"]]
    y = r.tabela(x, y - 4, [("", 26), ("Drzwi", w - 26)], wi, 2.1, 1.0)
    uwagi(r, x, y - 3, w, ["Światła 80–85 cm nie da się uzyskać bez zmiany ściany: otwór 80 cm minus tynk i grubość skrzydła. Meble i drzwi są takie same w obu stanach, więc zgoda Z-1 może przyjść później niż projekt stolarki, ale przed murowaniem."], 2.1)
    return r


# ================================================================= P4-06
PIEK = [("NEFF B54CR31N0 (N 70)", "Slide&Hide", "58,5–59,5 × 56–56,8 × 55", "34,4", "3 600–5 700"), ("NEFF B64CS71G0B (N 90)", "Slide&Hide", "jak wyżej", "—", "nie sprawdzono w PL")]


def p06(m):
    r = ark("P4-06", "Słupek piekarnika i panel sterowania", "Piekarnik z drzwiami chowanymi pod komorę; obok stały panel z tabletem i włącznikiem, który nigdy się nie otwiera", "1:20, 1:10", m)
    s = 20
    T = (0, 0)
    przek(r, m, T, s, "Przekrój przez słupek piekarnika, x 6,18", (6180, -10400), 90, 1650, 420, [0, 100, 495, 890, 910, 1505, 2200, 2780, 2800], [785, 1344, 1385, 1425], [((1395, 2500), 2560, "blenda: za nią bieg schodów"), ((1100, 2050), 2080, "klapa: mikser, waga, formy"), ((1100, 1200), 1250, "piekarnik +0,91…+1,51"), ((1405, 1000), 1010, "szczelina 40 za korpusem"),
          ((900, 700), 720, "naczynia żaroodporne"), ((900, 300), 420, "blachy do ciast"), ((835, 50), 150, "kratka cokołowa 30 × 5,6")], xo=1780)
    r.rzutnia(24, 204, 186, 182, (T[0] + 1500, 1335), s)
    T, s = (10000, 0), 10
    _rozw(r, m, "Pn", T, s, pomy=(), opis_pkt=False, lancuch_pkt=False, otwieranie=False, tytul=False, dol=(), piony=[[0, 890, 910, 1100, 1440, 1505]], rzedne=[])
    for p, t, yy in (((900, 1440), "tablet 8″ PoE, środek h 144", 1560), ((900, 1100), "włącznik 4 klawisze, h 110", 1180), ((900, 900), "frez biegnie przez panel", 770), ((480, 1480), "góra szkła piekarnika = góra tabletu", 1680)):
        r.odnosnik((T[0] + p[0], p[1]), (T[0] + 1200, yy), t, s, 2.1)
    r.rzutnia(214, 238, 186, 148, (T[0] + 760, 1090), s)
    r.pt("Panel sterowania   1:10", 214, 387.5, 2.6, gr=True)
    wstaw(r, "14_panel_tablet_wlacznik", 214, 232, 186, "Osprzęt w jednej osi x 6,60, w licu zabudowy")
    okno_poz(r, m, 1440, (5860, -9760, 7340, -8560), (60000, 0), 10, 24, 70, "Rzut na wysokości tabletu: kanał instalacyjny 12 cm", zapas=(0, 0, 200, 0))
    for t, p, kk in ((["piekarnik"], (6180, -9300), [90]), (["kanał: puszki, LZ-J"], (6560, -9470), [80, 60]), (["schowek"], (6600, -9000), [90]), (["szafka nad garażem"], (7000, -9100), [90]), (["tablet 8″"], (6600, -9620), [270])):
        r.opis(t, (p[0] + 60000, p[1]), 10, 2.0, "X-OPISY", 2, None, kier=kk, tlo=True, maxr=60, gr1=False)
    r.wymiary([q + 60000 for q in (5880, 6480, 6720, 7320)], -9700, 10, "x", -9625, strona=-1)
    x, w = 404, 180
    y = r.tabela(x, 386, [("Model", 48), ("Drzwi", 22), ("Nisza S × W × G [cm]", 52), ("kg", 14), ("Cena PL [zł]", w - 136)], [list(p) for p in PIEK], 2.1, 1.1, "PIEKARNIK — MODELE SPRAWDZONE")
    wi = [["Wymiar urządzenia", "59,5 × 59,6 × 54,8 cm (karta BSH B54CR31N0B)"], ["Wysokość", "spód +0,91, środek komory ok. +1,15: blachę wyjmuje się na wysokości łokcia"], ["Przejście", "75 cm obok osoby przy otwartym piekarniku; ze zwykłą klapą 37 cm (P3)"], ["Blat obok", "odkładanie na półwysep: 117 cm, jeden krok w bok"], ["Wentylacja", "kratka w cokole 30 × 5,6, szczelina 4 cm za korpusem, wylot 2 cm pod sufitem nad blendą"], ["Zasilanie", "GN21 za dolną szufladą, obwód Q22 B16; przewód bez wtyczki — wtyczkę zakłada instalator"], ["Boki", "płyta 18 mm z folią odbijającą ciepło od strony schowka z przyprawami"]]
    y = r.tabela(x, y - 5, [("", 32), ("Wymagania i ergonomia", w - 32)], wi, 2.1, 1.1)
    wi = [["Tablet", "8″, zasilany PoE, ok. 200 × 125 × 38 mm (ref. ALLNET UD8RK3566A11, EVI-YZ08P); po bokach zostaje po 2 cm. Wpuszczony w licu panelu, w ramce montażowej"], ["Dlaczego 8″", "10″ ma ok. 25 cm szerokości — nie mieści się w panelu 24 cm, a szerszy panel zabrałby miejsce robotowi"], ["Włącznik", "24 V, piaskowy mat, piktogramy grawerowane; 34 cm pod tabletem, w tej samej osi"], ["Kanał za panelem", "12 cm: puszki, zasilacz LZ-J, przewody; oddzielony od garażu robota płytą HPL"], ["Dostęp", "panel na 6 zaczepach, zdejmowany do przodu; tablet i włącznik na wtykach"]]
    y = r.tabela(x, y - 5, [("", 32), ("Panel ZS-0", w - 32)], wi, 2.1, 1.1)
    uwagi(r, x, y - 3, w, ["Ceny: Morele 5 699 zł, PickAShop 3 603–4 658 zł (odczyt 2026-12-14; najniższa z zagranicznego sklepu). Przed zamówieniem słupka potwierdzić model i instrukcję montażu."], 2.1)
    wstaw(r, "12c_spizarnia_i_piekarnik_otwarte", x, 226, w, "Otwarty piekarnik nie blokuje wejścia do kuchni ani do spiżarni")
    return r


# ================================================================= P4-07
def p07(m):
    r = ark("P4-07", "Lodówka i kącik kawowy", "Po lewej rozwiązanie bez ingerencji w ścianę (projekt bazowy), po prawej propozycja do uzgodnienia Z-2 — niezatwierdzona", "1:20, 1:5", m)
    s = 20
    for i, (n, t) in enumerate((("F", "Bazowe: ściana bez zmian"), ("Z", "Propozycja Z-2: wnęka w ściance 12 cm"))):
        q = mod(n)
        T = (i * 9000, 0)
        ly = b(q, "K-LOD")
        tyl = -8975 if i == 0 else -8870
        przek(r, q, T, s, t, (4230, -10200), 90, 1750, 420, [0, 2006, 2200, 2800] if i == 0 else [], [ly[1] + 10200, 585, ly[3] + 10200, tyl + 10200], [((ly[3] + 10250, 1700), 1760, "10 cm od ściany — wymóg Haier")] + ([((1342, 1200), 1250, "2 × GK na blasze + mata 20 mm"), ((1300, 2260), 2330, "wspólne nadproże Z-1 + Z-2")] if i else [((1285, 900), 950, "ścianka silikat 12 cm, bez zmian"), ((700, 2100), 2160, "wolne 19 cm nad urządzeniem")]), xo=1820)
        r.rzutnia(24 + i * 190, 204, 186, 182, (T[0] + 1480, 1335), s)
    _rozw(r, m, "Ln", (30000, 0), s, pomy=("1.11",), lancuch_pkt=False, otwieranie=False, tytul=False, dol=[0, 168, 647, 1126, 2105], piony=[[0, 910, 1560, 1860, 2200, 2780, 2800]], rzedne=[])
    r.rzutnia(24, 56, 140, 144, (30000 + 900, 1340), s)
    # warstwy przegrody 1:5
    D = (60000, 0)
    x0 = 0
    for g, c in ((box(0, 0, 120, 170), MUR), (box(105, 190, 117.5, 520), (232, 230, 226)), (box(92.5, 190, 105, 520), (232, 230, 226)), (box(91.5, 190, 92.5, 520), (120, 120, 120)), (box(71.5, 190, 91.5, 520), (226, 206, 150)), (box(-12, 0, 0, 170), (240, 236, 228)), (box(120, 0, 132, 170), (240, 236, 228))):
        g = affinity.translate(g, D[0] + x0, D[1])
        bryla(r, g, c, 25)
    r.wymiary([D[0] + v for v in (0, 120)], D[1] - 30, 5, "x", D[1], j="mm", strona=-1)
    for p, yy, t in (((60, 90), 60, "silikat 12 + tynk"), ((111, 260), 260, "2 × GK 12,5 od strony spiżarni"), ((92, 350), 330, "blacha 1 mm na profilach"), ((80, 440), 400, "mata wygłuszająca 20 mm"), ((40, 500), 470, "wolne 10 cm za lodówką")):
        r.odnosnik((D[0] + p[0], D[1] + p[1]), (D[0] + 170, D[1] + yy), t, 5, 2.0)
    r.tekst("Przegroda wnęki, rzut   1:5", (D[0] - 12, D[1] + 545), 2.4, 5, "L", gr=True)
    r.rzutnia(168, 74, 88, 126, (D[0] + 190, D[1] + 250), 5)
    wstaw(r, "10_kacik_kawowy", 260, 199, 66, "Kącik: wnęka dębowa, spiek")
    yy = wstaw(r, "11_lodowka_bez_zgody", 330, 199, 70, "Bazowe: 13,5 cm przed frontami")
    wstaw(r, "11_lodowka_po_zgodzie", 330, yy - 2, 70, "Z-2: 3 cm przed frontami")
    x, w = 404, 180
    wi = [["Konstrukcja ściany", "ścianka 12 cm nienośna (PW K 4.3.3), 3 cm szczeliny pod stropem. Otwór 90 × 222 ze słupkiem 4 cm przy przejściu: jedno nadproże 3,78–5,67 podparte w murze po obu stronach — dobiera projektant"], ["Akustyka", "w miejscu wnęki lekka przegroda zamiast muru, 2 m². Sprężarka nie dotyka przegrody; mata i blacha tłumią drgania. Po drugiej stronie jest regał spiżarni, nie pokój"], ["Wentylacja", "bez zmian: 10 cm z tyłu i boków, 19 cm u góry; powietrze wchodzi dołem przed cokołem, wychodzi nad urządzeniem i przez szczelinę nadstawki"],
          ["Spiżarnia", "przegroda kończy się w licu tynku (−8,84): regał i blat bez zmian, tylko kotwić je w profile, nie w silikat"], ["Wymiana lodówki", "wnęka 90 × 220 mieści lodówki wolnostojące do 70 cm (z luzem 10 cm) i 83 cm przy modelach z luzem 3,5 cm; przegrodę można zdjąć od spiżarni. Nowa lodówka do 210 cm wysokości"], ["Powrót", "bez zgody lub przy innej lodówce: wnękę zamyka się murem i wraca układ bazowy — szafki są te same"]]
    y = r.tabela(x, 386, [("Pytanie inwestora", 32), ("Odpowiedź dla propozycji Z-2", w - 32)], wi, 2.1, 1.1, "COFNIĘCIE LODÓWKI — DO UZGODNIENIA")
    q = scen()
    po = next(z for z in q if z["Nr"] == "5")
    wi = [["Drzwi lodówki przed frontami", "13,5 cm", "3,0 cm"], ["Droga obok osoby przy lodówce", przecinek(float(po["P4 bez zgody [cm]"]), 1) + " cm", przecinek(float(po["P4 po zgodzie [cm]"]), 1) + " cm"], ["Wejście przy otwartych drzwiach lodówki", "78 cm", "84 cm"], ["Zgoda projektanta", "nie", "tak"]]
    y = r.tabela(x, y - 5, [("", 80), ("Bazowe", 50), ("Z-2", w - 130)], wi, 2.1, 1.0, "PORÓWNANIE")
    wi = [["Lodówka", "Haier HTW7720DNGB 70 × 67,5 × 200,6 — model zastępczy, potwierdzić z tabliczką; producent: nie do zabudowy, 10 cm wokół"], ["Zawias", "lewy: otwarte drzwi nie wchodzą w drogę do spiżarni"], ["Kącik", "34 cm blatu obok ekspresu, 33 cm nad nim na zbiornik wody; 4 gniazda Q24; wnęka 48 × 64 z LED Ku6"], ["Ściana", "spiek 6 mm jak trawertyn, jedna płyta od okna do boku lodówki"]]
    y = r.tabela(x, y - 5, [("", 24), ("Dane", w - 24)], wi, 2.1, 1.0)
    uwagi(r, x, y - 3, w, ["Rekomendacja: uzgodnić Z-2 razem z Z-1 w jednym piśmie do projektanta — to jedna zmiana ścianki. Rysunki stolarki nie zależą od wyniku."], 2.1)
    return r


REJ = {"P4-01": p01, "P4-02": p02, "P4-03": p03, "P4-04": p04, "P4-05": p05, "P4-06": p06, "P4-07": p07}
