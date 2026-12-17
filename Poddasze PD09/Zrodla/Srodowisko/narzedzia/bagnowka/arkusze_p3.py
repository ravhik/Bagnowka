# -*- coding: utf-8 -*-
"""Arkusze koncepcji P3 (A2), część 1: P3-01 przegląd, P3-02 rzut techniczny W2, P3-03 półwysep W2 i W3 z przekrojami, P3-04 drzwi spiżarni, P3-05 scenariusze użytkowania."""
import csv
import json
import math
from functools import lru_cache

from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from . import kinematyka, sciezki as S
from .arkusze_kuchnia import uwagi
from .arkusze_p2 import BR, DEK, L_, _tab_agd, _tab_moduly, b, plan, wstaw, znak
from .arkusze_p2b import okno_poz, przek
from .cad import Rys
from .model import Model
from .scenariusze import Scenariusze

STAD = "KONCEPCJA P3 — do wyboru przez inwestora"
ARCH = S.PROJEKT / "_archiwum" / "Pilotaz_P2_2026-12-13_dane_i_generatory" / "dane"
CZ, ZI = 1, 94                                                                # kolory napisów (ACI): za wąsko, w porządku


def ark(nr, tytul, pod, skala, m, br=BR):
    return Rys("A2", nr, tytul, pod, br, skala, m, stadium=STAD)


@lru_cache(None)
def mod(w):
    return Model(dane=ARCH, wariant=w[3:]) if w.startswith("P2 ") else Model(wariant=w)


@lru_cache(None)
def sc(w):
    return Scenariusze(mod(w))


def alt():
    return json.loads((S.WYJ["qa"] / "alternatywy.json").read_text(encoding="utf-8"))


def scen():
    with open(S.WYJ["qa"] / "scenariusze.csv", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def przecinek(v, n=0):
    return f"{v:.{n}f}".replace(".", ",")


def mini(r, s_, D, s, okno, x, y, tyt, przeszkody=(), osoby=(), drzwi=(), wezl=None, robot=None, opis=None, stol=True):
    """Mały plan sytuacyjny: ściany, meble, otwarte skrzydła, ludzie, najwęższe miejsce drogi (koło o średnicy = szerokość)."""
    O = box(*okno)
    mv = lambda g: affinity.translate(g.intersection(O), *D)
    m = s_.m
    r.wypelnij(mv(s_.baza[0]), (238, 230, 218))
    r.linie(mv(s_.baza[0]).boundary, "W-ZABUDOWA", lineweight=13)
    r.wypelnij(mv(m.obrys_scian(1100)), (92, 92, 92))
    for g in ([s_.stol] if stol else []) + (list(s_.krz) if stol else []) + [h for h, _ in s_.hok]:
        r.wypelnij(mv(g), (214, 196, 170) if g is s_.stol else (232, 228, 220))
        r.linie(mv(g).boundary, "W-MEBLE", lineweight=13)
    for g in przeszkody:
        r.wypelnij(mv(g), (232, 190, 150))
        r.linie(mv(g).boundary, "W-AGD", lineweight=18)
    for g in drzwi:
        r.wypelnij(mv(g), (190, 120, 70))
        r.linie(mv(g).boundary, "A-OTWIERANIE", lineweight=25)
    for g in osoby:
        r.wypelnij(mv(g), (150, 178, 206))
        r.linie(mv(g).boundary, "K-STREFA", lineweight=18)
    if wezl:
        (px, py), w, ok = wezl
        c = Point(px, py).buffer(w * 5, 32)
        r.linie(mv(c).boundary, "K-STREFA", lineweight=50)
        qx, qy = min(px + 1150, okno[2] - 9 * s), max(py - 420, okno[1] + 4 * s)
        r.tekst(f"{przecinek(w)} cm", (qx + D[0], qy + D[1]), 3.0, s, "MC", gr=True, kolor=ZI if ok else CZ, tlo=True)
    if robot:
        g, t, ok = robot
        r.wypelnij(mv(g), (206, 226, 208) if ok else (244, 210, 202))
        r.linie(mv(g).boundary, "K-STREFA", lineweight=35)
        c = g.centroid
        r.tekst(t, (c.x + D[0], c.y + D[1] - 150), 2.4, s, "MC", gr=True, kolor=ZI if ok else CZ, tlo=True)
    w, h = (okno[2] - okno[0]) / s, (okno[3] - okno[1]) / s
    r.rzutnia(x, y, w, h, ((okno[0] + okno[2]) / 2 + D[0], (okno[1] + okno[3]) / 2 + D[1]), s)
    r.p.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": "X-RAMKA", "lineweight": 9})
    r.pt(tyt, x, y + h + 1.4, 2.5, gr=True)
    if opis:
        r.pt(opis, x, y - 3.6, 2.0)
    return w, h


# ================================================================= P3-01
def p01(m):
    r = ark("P3-01", "Koncepcja P3 — przegląd rozwiązań", "Widoki z góry modelu (cięcie +2,24) i elewacje z tych samych kamer; liczby z modelu", "1:50", m)
    s, kad = 50, (6800, -10180)
    for i, (n, t, v) in enumerate((("15_rzut_W2", "W2 — bez witryny (zalecany)", m), ("15_rzut_W3", "W3 — witryna wbudowana w ścianę", mod("W3")))):
        x = 24 + i * 196
        r.pt(t, x, 388, 3.0, gr=True)
        wstaw(r, n, x, 386, 192)
        D = (30000 * i, 0)
        pw = b(v, "B-KC")
        W = lambda war, baza, kier: r.wymiary([q + D[0 if kier == "x" else 1] for q in war], baza + D[1 if kier == "x" else 0], s, kier)
        W([pw[3], -9615], 5050, "y")
        W([3261, pw[0]], -12700, "x")
        W([b(v, "K-HOKER2")[2], b(v, "J-STOL")[0]], -11480, "x")
        W([b(v, "J-KRZ3")[3], -9615], 8850, "y")
        for k, (kol, p) in {"1": ((196, 74, 44), (5120, -9300)), "2": ((170, 60, 60), (6180, -9330)), "3": ((20, 110, 104), (6780, -9330)), "4": ((90, 120, 50), (5000, -8150)), "5": ((130, 84, 50), (3300, -9400)), "6": ((140, 90, 150), (5058, -11900)), "7": ((70, 70, 70), (5700, -9450))}.items():
            znak(r, k, kol, ((p[0] - 2000) / 50 + x, 0) if False else (x + 96 + (p[0] - kad[0]) / s, 386 - 72.5 + (p[1] - kad[1]) / s), 2.6, 2.4)
        r.rzutnia(x, 241, 192, 145, (kad[0] + D[0], kad[1] + D[1]), s)
    y0 = 234
    for i, (n, t) in enumerate((("08_A_elewacja", "A — naturalny dąb, cięcie proste"), ("08_B_elewacja", "B — kaszmir i dąb (zalecany)"))):
        x = 24 + i * 196
        r.pt(t, x, y0, 2.6, gr=True)
        wstaw(r, n, x, y0 - 2, 192)
    for i, (n, t) in enumerate((("06_B_kuchnia_i_schody", "W2 w wariancie B"), ("01_W3_od_jadalni", "W3 od wejścia"))):
        wstaw(r, n, 24 + i * 196, 152, 186 if i == 0 else 175, None)
    x, w = 420, 164
    op = [("1", "Drzwi spiżarni otwierają się do tunelu za licem frontów — nie wchodzą do kuchni"), ("2", "Piekarnik 32 cm dalej od wejścia, drzwi chowane pod komorę"), ("3", "Robot wyjeżdża w wolny pas między hokerami a stołem"), ("4", "Opiekacz, blender i AirFryer w spiżarni; AirFryer pod wywiewem"),
          ("5", "Kącik kawowy: wnęka na filiżanki, ściana ze spieku, LED"), ("6", "Półwysep 240 × 100 bez zmian; hokery co 62 cm, dalej od ściany"), ("7", "Stały panel: tablet i włącznik 4-klawiszowy")]
    y = r.tabela(x, 386, [("Nr", 9), ("Co się zmieniło względem P2", w - 9)], [list(q) for q in op], 2.2, 1.0, "ROZWIĄZANIA")
    q = scen()
    wi = [[z["Sytuacja"], z["Wymagane [cm]"]] + [przecinek(float(z[k])) + ("" if z[k.replace("[cm]", "ocena")].startswith("OK") else " ×") for k in ("P2 W1 [cm]", "P2 W2 [cm]", "P3 W2 [cm]", "P3 W3 [cm]")] for z in q]
    y = r.tabela(x, y - 5, [("Sytuacja (droga w najwęższym miejscu, cm)", 82), ("min.", 12), ("P2 W1", 17), ("P2 W2", 17), ("P3 W2", 18), ("P3 W3", 18)], wi, 1.9, .9, "CODZIENNE SYTUACJE — P2 I P3")
    uwagi(r, x, y - 3, w, ["× — droga węższa niż wymagana: błąd projektu, nie uwaga. Zakupy do spiżarni: brakuje 1,5 cm; z otworem w ściance 84 zamiast 80 cm jest 75 cm (do uzgodnienia).", "Liczby dla P3 zakładają piekarnik z drzwiami chowanymi. Ze zwykłym piekarnikiem 60 sytuacja 1 ma 37 cm (P3-05).", "Pion S1, T-0.2, T-0.8, przepusty, okno O11 i woda robota — nadal do uzgodnienia z projektantami."], 2.1)
    wi = [["1", "Półwysep", "W2 / W3", "W2"], ["2", "Drzwi spiżarni", "do tunelu / na zewnątrz", "do tunelu, otwór 84"], ["3", "Piekarnik", "drzwi chowane / zwykłe", "chowane"], ["4", "Materiał wysokiej zabudowy", "A dąb / B kaszmir + dąb", "B"], ["5", "Garaż robota", "6,48–7,08", "przyjąć"], ["6", "Włącznik", "4 klawisze + 2 przy tarasie", "przyjąć"], ["7", "Lodówka w ściance działowej", "tak / nie", "tak, po uzgodnieniu"]]
    r.tabela(x, 176, [("", 7), ("Do wyboru", 56), ("Możliwości", 56), ("Zalecenie", 45)], wi, 2.2, 1.1, "DECYZJE")
    return r


# ================================================================= P3-02 rzut techniczny
NUM = {"KA-1": (2940, -12940), "KA-2": (2790, -12020), "KA-3": (3090, -11420), "KA-4": (3140, -10800), "KA-5": (3060, -10270), "KA-6": (3080, -9790), "KD-1": (3560, -9520), "KK-1": (2900, -9290), "KB-1": (3830, -9300), "K-LOD": (4240, -9250),
       "KB-2": (5120, -9420), "KB-3": (5640, -9460), "KB-4": (6180, -9330), "ZS-3": (6780, -9470), "ZS-1": (7380, -9420), "ZS-2": (7980, -9100), "ZS-4": (8580, -9100), "ZS-5": (9060, -9100), "KC-1": (4960, -11000), "KC-3": (4960, -12700), "KS-1": (5380, -12870), "PW-2": (3935, -7900), "PN-1": (4400, -7380), "PE-1": (5950, -8010), "P-CHLOD": (5860, -8650)}


def p02(m):
    s = 25
    r = ark("P3-02", "Rzut zwymiarowany — wariant W2", "Cięcie +1,10; wymiary w cm w świetle wykończenia; układ północnej ściany, spiżarni i schodów jest wspólny dla W2 i W3", "1:25", m)
    plan(r, m, s, posadzki=True, bez=DEK + ("MEB-KRZ", "MEB-STOL"), pom={"1.11": (3905, -12250), "1.13": (4800, -8250)})
    W = r.wymiary
    W([-13185, -11820, -10120, -9455, -8975], 2060, s, "y", 2160)
    W([2180, 2380, 2620, 3340, 4340, 5820, 8820], -13990, s, "x", -13700, strona=-1)
    W([2803, 3291, 3761, 3780, 4680, 4720, 5520, 5880, 6480, 7080, 7680, 8280, 8880, 9280], -9930, s, "x", -9615, strona=-1)
    pw = b(m, "B-KC")
    W([2635, 3261, pw[0], pw[2], b(m, "K-HOKER2")[2], b(m, "J-STOL")[0]], -11430, s, "x")
    W([pw[1], pw[3], -9615], 4400, s, "y", 4558)
    W(sorted([-13185] + [m.el(f"K-HOKER{i}").xyz[1] for i in (1, 2, 3)] + [pw[3]]), 6330, s, "y", 6045, strona=-1)
    W([3735, 4135, 5685, 6305], -8560, s, "x")
    W([-9615, -8975, -8825, -7615, -7015], 5290, s, "y", strona=-1)
    W([-9615, -8574], 9980, s, "y", strona=-1)
    W([b(m, "J-KRZ2")[3], -9615], 8560, s, "y", strona=-1)
    for i, p in NUM.items():
        e = next((e for e in m.elementy if e.id == i), None)
        if e is not None:
            r.numer(e.nr, p, s, 2.4, 2.0)
    for i in (1, 2, 3):
        r.numer("23", (5880, m.el(f"K-HOKER{i}").xyz[1]), s, 2.4, 2.0)
    for e in ("J-STOL", "J-KRZ1", "J-KRZ2", "J-KRZ3", "J-KRZ4", "J-KRZ5", "J-KRZ6"):
        r.linie(m.el(e).ob.obrys("z").boundary, "W-MEBLE", lineweight=18)
    g = box(6780 - 210, -12900, 6780 + 210, -9616)
    r.linie(g.boundary, "K-STREFA", linetype="KRESKOWA")
    r.tekst("wolny pas robota 42 cm", (6780, -12200), 1.9, s, "MC", "K-STREFA", rot=90, tlo=True)
    for t, p, kk in ((["O1 FIX 170 × 137"], (2300, -11500), [180]), (["O7 100 × 230"], (3900, -13560), [270, 250]), (["O6 HS 300 × 230"], (6900, -13560), [270]), (["T-0.2 żelbet (P-25)"], (2600, -8900), [110, 120, 105, 130]), (["O11 — EI 30 (P-57)"], (5140, -6900), [80, 90, 70]),
                     (["pion S1 (P-47)"], (4540, -8760), [60, 75, 45]), (["KL26 h 115"], (3200, -13180), [60, 80, 100]), (["bieg schodów nad zabudową"], (8900, -9000), [60, 45, 30])):
        r.opis(t, p, s, 1.8, "X-OPISY", 7, None, kier=kk, tlo=True, maxr=60)
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    y = _tab_moduly(r, m, 404, 386, 180, ("KA", "KD", "KK", "KB", "ZS", "KC", "KS"), "MODUŁY", h=1.8, pad=.55)
    uwagi(r, 404, y - 3, 180, ["1. Ściany, trzpienie, nadproża, otwór D4 i położenie półwyspu jak w P2 W2.", "2. Stół przesunięty o 15 cm na wschód i 8 cm na południe; lampa idzie za nim.", "3. Nowe względem P2: panel 36 przed piekarnikiem, garaż robota 6,48–7,08, szafa gospodarcza 7,08–8,28."], 2.1)
    return r


# ================================================================= P3-03 półwysep
def p03(m):
    v = mod("W3")
    r = ark("P3-03", "Półwysep: W2 i W3 — rzut, przekroje, widoki", "Blat 240 × 100 i wejście 117 cm w obu wariantach; przekroje przez model: zasłona, karnisz, napęd, witryna, półwysep", "1:20", m)
    s = 20
    ok = (4420, -13460, 6480, -10560)
    for i, (n, q) in enumerate((("W2 — rzut +1,05", m), ("W3 — rzut +1,05", v))):
        D = (i * 20000, 0)
        r.zajete = []
        okno_poz(r, q, 1050, ok, D, s, 34 + i * 128, 238, n, bez=("K-OWOCE",), zapas=(220, 60, 10, 20))
        z_ = q.ar["karnisze"]["K-O6"]["zaslona"]
        g = affinity.translate(box(z_["od"], -13161, z_["od"] + z_["pakiet_l"], -13045), *D)          # pakiet zsuniętej zasłony
        r.wypelnij(g, (216, 204, 186))
        r.lam([(g.bounds[0] + k_ * 26, -13161 + (116 if k_ % 2 else 0)) for k_ in range(int(z_["pakiet_l"] / 26) + 1)], "W-MEBLE", lineweight=18)
        for e in ("K-HOKER1", "K-HOKER2", "K-HOKER3"):
            r.linie(affinity.translate(q.el(e).ob.obrys("z"), *D).boundary, "W-MEBLE", lineweight=18)
        bl = affinity.translate(q.el("B-KC").ob.obrys("z"), *D)
        for k_ in ("KC-1", "KC-2", "KC-3", "KS-1", "KS-P1"):
            g = affinity.translate(q.el(k_).ob.obrys("z"), *D).intersection(bl)
            r.wypelnij(g, (236, 226, 210))
            r.linie(g.boundary, "A-NAD", lineweight=13)
        r.linie(bl.boundary, "W-ZABUDOWA", lineweight=50)
        r.tekst("nawis 38", (D[0] + 5360, -11700), 1.9, s, "MC", rot=90, tlo=True)
        pw = b(q, "B-KC")
        ks = b(q, "KS-P1")[3]
        hs = sorted(q.el(f"K-HOKER{k}").xyz[1] for k in (1, 2, 3))
        r.wymiary([y_ + D[1] for y_ in [-13185] + hs + [pw[3]]], 6280 + D[0], s, "y", 6045 + D[0], strona=-1)
        r.wymiary([y_ + D[1] for y_ in ([-13185, ks, pw[3]] if i == 0 else [-13185, -12965, ks, pw[3]])], 4420 + D[0], s, "y", 4558 + D[0])
        r.wymiary([x_ + D[0] for x_ in ((4558, 5558, 5820) if i == 0 else (4558, 5368, 5820))], -13330, s, "x", -13200, strona=-1)
        for t, p, kk in (((["zasłona zsunięta 45 cm"], (5750, -13100), [30, 45, 60]), (["szafka końcowa 35", "3 szuflady od jadalni"], (5400, -12860), [100, 120, 90])) if i == 0 else
                         ((["kieszeń 45 × 20:", "cała zasłona poza światłem okna"], (5650, -13080), [50, 60, 40]), (["witryna 81 × 22"], (4900, -13060), [80, 90, 100]), (["szafka końcowa 30"], (5400, -12800), [100, 120, 90]))):
            r.opis(t, (p[0] + D[0], p[1]), s, 1.9, "X-OPISY", 4, None, kier=kk, tlo=True, maxr=60)
    # przekroje południe–północ, widok na wschód (x rośnie od ściany)
    for i, (tyt, q, x0, gl, poz, odn) in enumerate((
            ("W2, x 5,74: zasłona i karnisz", m, 5740, 420, [315, 465], [((390, 2730), 2740, "maskownica 15 × 15, napęd N8"), ((390, 1500), 1600, "zasłona Wave, fala 12 cm"), ((320, 1200), 1250, "filar obok okna"), ((900, 900), 1000, "hoker 41 cm od zasłony")]),
            ("W3, x 5,60: kieszeń zasłony", v, 5600, 420, [315, 535], [((390, 2730), 2740, "karnisz i napęd N8 w kieszeni"), ((390, 1700), 1800, "cała zasłona, fala 12 cm"), ((525, 1400), 1450, "panel 2 cm, zdejmowany"), ((900, 900), 1000, "blat 240 × 100"), ]),
            ("W3, x 4,96: witryna w grubości ściany", v, 4963, 420, [315, 535], [((420, 2500), 2560, "gładka ściana w licu szkła"), ((530, 1900), 2000, "2 szyby przesuwne 6 mm"), ((330, 1600), 1650, "plecy dębowe, LED w narożach"), ((700, 900), 1060, "blat przechodzi pod witryną"), ((700, 500), 560, "szafki 3 × 78 bez zmian")]))):
        T = (60000 + i * 8000, 0)
        przek(r, q, T, s, tyt, (x0, -13500), 90, 1500, gl, [0, 890, 910, 2200, 2800] if i == 2 else [0, 910, 2650, 2800], poz, odn, z=(-90, 2850), xo=1560)
        if i < 2:
            g = box(T[0] + 340, 15, T[0] + 456, 2655)                             # zasłona w przekroju: fala między 2,4 a 14 cm od ściany
            r.wypelnij(g, (224, 214, 198))
            for xx in (362, 385, 408, 432):
                r.linia((T[0] + xx, 15), (T[0] + xx, 2655), "W-MEBLE", lineweight=9)
            r.linie(g.boundary, "W-MEBLE", lineweight=25)
            r.m.add_lwpolyline([(T[0] + 345, 2655), (T[0] + 435, 2655), (T[0] + 435, 2715), (T[0] + 345, 2715)], close=True, dxfattribs={"layer": "E-STEROWANIE", "lineweight": 35})
        r.rzutnia(24 + i * 127, 62, 126, 166, (T[0] + 1020, 1330), s)
    x, w = 404, 88
    y = 386
    for k, (a, c, t) in enumerate((("01_W2_od_jadalni", "01_W3_od_jadalni", "od wejścia"), ("02_W2_od_stolu", "02_W3_od_stolu", "od stołu"), ("04_W2_zaslona_zsunieta", "04_W3_zaslona_zsunieta", "zasłona zsunięta"))):
        wstaw(r, a, x, y, w, "W2 — " + t)
        y = wstaw(r, c, x + w + 4, y, w, "W3 — " + t) - 1
    wi = [["Wejście do kuchni", "100 cm", "117 cm", "117 cm"], ["Wolna długość blatu", "144 cm", "240 cm", "218 cm"], ["Miejsce na osobę", "78 cm", "62 cm", "60 cm"], ["Ostatni hoker: oś od ściany", "58 cm", "85 cm", "89 cm"], ["Zasłona zsunięta zasłania okno", "0 cm", "22 cm", "0 cm"], ["Witryna od strony stołu", "na wprost", "—", "pod kątem"], ["Wykonanie", "trudne", "proste", "średnie: GK + szkło"]]
    r.tabela(404, y - 3, [("Porównanie", 66), ("P2 W1", 34), ("W2", 34), ("W3", 46)], wi, 2.2, 1.0)
    return r


# ================================================================= P3-04 drzwi spiżarni
def _detal(r, D, s):
    """Schemat wrębu drzwi otwieranych do środka, zlicowanych z frontami (rzut): strona zawiasów i strona zamka."""
    for k, zn in ((0, 1), (1, -1)):
        ox = D[0] + k * 190
        X = lambda v: ox + zn * v if zn > 0 else ox + 120 - v
        pr = lambda a, b_, c, d: box(min(X(a), X(b_)), D[1] + c, max(X(a), X(b_)), D[1] + d)
        for g, mat in ((pr(0, 40, 0, 19), (214, 180, 138)), (pr(0, 26, 19, 62), (214, 180, 138)), (pr(43, 120, 0, 19), (206, 168, 122)), (pr(30, 120, 20, 41), (232, 222, 206))):
            r.wypelnij(g, mat)
            r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
        u = pr(30, 40, 19, 21.5)
        r.wypelnij(u, (40, 40, 40))
        if k == 0:
            h1, h2 = pr(8, 26, 25, 41), pr(30, 58, 25, 41)
            for g in (h1, h2):
                r.wypelnij(g, (190, 190, 190))
                r.linie(g.boundary, "W-AGD", lineweight=18)
        else:
            g = pr(22, 34, 30, 36)
            r.wypelnij(g, (120, 120, 120))
        for p, yy, t in (((20, 10), -9, "ościeże 40, fornir / lakier jak front"), ((80, 10), -16, "front skrzydła 19 — w licu zabudowy"), ((85, 30), 70, "rdzeń 21, szerszy o 13 mm: opiera się o ościeże"), ((35, 20), 77, "uszczelka w niewidocznym wrębie")) if k == 0 else (((90, 10), -9, "szczelina 3 mm, jak między frontami"), ((28, 33), 70, "zatrzask magnetyczny"), ((15, 45), 77, "ościeże zamkowe = bok stałego panelu z tabletem")):
            r.linia((X(p[0]), D[1] + p[1]), (X(p[0]), D[1] + yy + (2.4 if yy < 0 else -2.4)), "X-OPISY", lineweight=9)
            r.tekst(t, (min(max(X(p[0]), ox + 34), ox + 92), D[1] + yy), 1.9, s, "MC", tlo=True)
        r.wymiary(sorted([X(0), X(40), X(43)]), D[1] - 24, s, "x", D[1], j="mm", strona=-1)
        r.tekst("A  Strona zawiasów (przy lodówce)" if k == 0 else "B  Strona zatrzasku (przy tablecie)", (ox + 60, D[1] + 88), 2.5, s, "MC", gr=True)


def p04(m):
    r = ark("P3-04", "Ukryte drzwi spiżarni — porównanie rozwiązań", "Siedem sposobów otwierania na tym samym układzie; koło = najwęższe miejsce drogi hol → kuchnia; zdjęcie referencyjne nie dotarło", "1:50, 1:20, 1:1", m)
    A = alt()["drzwi"]
    s, s_ = 50, sc("W2")
    ok = (3700, -11150, 6900, -8450)
    from .scenariusze import HOL, KUCHNIA, OB_DUZY, droga
    sk0 = s_.rzut(("KB-2", 0), 0)
    for i, a in enumerate(A):
        g = unary_union([Polygon(q) for q in a["obrys"]])
        w, gd = droga([q for q in s_.stan() if not q.equals(sk0)] + [g], HOL, KUCHNIA, OB_DUZY)
        x, y = 24 + (i % 4) * 68, 326 - (i // 4) * 71
        in_ = gd and ok[0] < gd[0] < ok[2] and ok[1] < gd[1] < ok[3]
        mini(r, s_, (i * 12000, 40000), s, ok, x, y, f"{a['kod'][-1]}  " + ("na zewnątrz, 90°", "na zewnątrz, 150° (P2)", "zawias przy lodówce", "dwa skrzydła po 40", "obrotowo-wsuwane", "do środka, w ścianie (P1)", "do tunelu, w licu (P3)")[i], drzwi=[g], wezl=(gd, float(w), w >= 60) if in_ else None, opis=f"wejście do kuchni {przecinek(a['hol_kuchnia'])} cm, do spiżarni {przecinek(a['kuchnia_spiz'])} cm", stol=False)
    # zalecane — rzut 1:20
    s = 20
    o2 = (3700, -10120, 6620, -8600)
    plan(r, m, s, posadzki=False, bez=DEK, x=24, y=150, okno=o2, osie=False)
    R_ = {(i, n): f for i, n, _r, _o, f in kinematyka.ruchy(m)}
    for a, kol in ((45, (246, 232, 214)), (90, (222, 182, 138))):
        g = unary_union([c.sylwetka("z") for c in R_["KB-2", 0](a / 90)])
        r.wypelnij(g, kol)
        r.linie(g.boundary, "A-OTWIERANIE", lineweight=35)
    r.m.add_arc((4723, -9575), 794, 0, 90, dxfattribs={"layer": "A-OTWIERANIE"})
    r.linia((5880, -9615), (5880, -9549), "W-ZABUDOWA", lineweight=18)
    r.wymiary([4720, 4763, 5520, 5880], -9760, s, "x", -9615, strona=-1)
    r.wymiary([-9615, -8975, -8825], 3760, s, "y", strona=1)
    for t, p, kk in ((["lodówka"], (4230, -9330), [90]), (["piekarnik"], (6180, -9330), [90]), (["tablet, włącznik"], (5700, -9640), [270, 290]), (["schowek 34 × 56:", "tace, deski, fartuchy"], (5700, -9200), [60, 80, 100]), (["skrzydło 4 cm", "przy boku wnęki"], (4743, -9200), [150, 170, 190])):
        r.opis(t, p, s, 1.9, "X-OPISY", 3, None, kier=kk, maxr=60, gr1=False, tlo=True)
    r.pt("Zalecane (g): skrzydło w licu frontów, otwierane do tunelu   1:20", 24, 228.5, 2.8, gr=True)
    _detal(r, (200000, 0), 1)
    r.rzutnia(24, 18, 330, 124, (200155, 34), 1)
    x, w = 306, 278
    wi = [[a["kod"][-1], a["nazwa"], przecinek(a["hol_kuchnia"]) + (f" (w ruchu {przecinek(a['w_ruchu'])})" if a["w_ruchu"] else ""), przecinek(a["kuchnia_spiz"]), a["uwagi"]] for a in A]
    y = r.tabela(x, 386, [("", 7), ("Rozwiązanie", 82), ("Wejście do kuchni", 46), ("Do spiżarni", 24), ("Skutek", w - 159)], wi, 2.1, 1.1, "PORÓWNANIE [cm]")
    wi = [["Skrzydło", "79,4 × 218,8 × 4,0; front 19 mm jak sąsiednie, rdzeń 21 mm; ok. 35–40 kg"], ["Zawiasy", "3 × ukryte 3D do skrzydeł 40 mm (ref. Simonswerk TECTUS TE 540 3D A8), oś po stronie tunelu"], ["Otwieranie", "pchnięcie biodrem lub łokciem; zatrzask magnetyczny zwalnia się od nacisku"],
          ["Zamykanie", "samozamykacz ukryty w skrzydle 40 mm z blokadą otwarcia (ref. dormakaba ITS 96, GEZE Boxer)"], ["Od spiżarni", "pochwyt wpuszczany h 90–120"], ["Światło przejścia", "73,5 cm w grubości ściany; z otworem D4 84 cm — 75 cm; bez progu"], ["Do potwierdzenia", "wrąb i zawias — producent drzwi; otwór D4 w ściance działowej 84 zamiast 80 — projektant"]]
    y = r.tabela(x, y - 5, [("Drzwi (g)", 34), ("Rozwiązanie", w - 34)], wi, 2.1, 1.0)
    wstaw(r, "09_B_na_wprost", 180, 226, 118, "Drzwi zamknięte — front jak sąsiednie (wariant B)")
    for i, (n, t) in enumerate((("10a_drzwi_zamkniete", "Zamknięte"), ("10b_drzwi_45", "W połowie otwarcia"), ("10c_drzwi_otwarte_piekarnik_otwarty", "Otwarte razem z piekarnikiem"))):
        wstaw(r, n, x + i * 93.5, y - 4, 91, t)
    return r


# ================================================================= P3-05 scenariusze
def p05(m):
    r = ark("P3-05", "Czy rodzina się mieści — scenariusze P2 i P3", "Niebieskie: stojący domownicy 52 × 30 cm; brązowe: otwarte drzwi; koło: najwęższe miejsce drogi (średnica = szerokość); bez zmiany mebli między rysunkami", "1:50", m)
    from .scenariusze import HOL, KUCHNIA, OB_DUZY, SPIZ, droga
    s = 50
    ok = (2950, -12950, 9100, -7350)
    W, H = (ok[2] - ok[0]) / s, (ok[3] - ok[1]) / s

    def scena(w, i, kol, rz, tyt, st, a, c, wym, dr):
        q = sc(w)
        p = q.osoby()
        ob = [p[k] for k in st.get("osoby", ())]
        o = q.stan(**{**st, "osoby": ob})
        d, g = droga(o, a, c, OB_DUZY)
        z = []
        if st.get("piekarnik"):
            z.append(q.rzut(("K-PIEK", "drzwi")))
        skr = [q.rzut(("KB-2", 0), {None: 0, "90": 90 / q.drzwi_kat, "max": 1}[st.get("drzwi")])]
        mini(r, q, (i * 12000, -30000), s, ok, 24 + kol * (W + 4), 270 - rz * (H + 10.5), f"{w if w[0] == 'P' else 'P3 ' + w}: {tyt}", przeszkody=z, osoby=ob, drzwi=skr, wezl=(g, float(d), d >= wym) if g else None, opis=dr)
    Z1 = ("ktoś piecze, drugi wchodzi", dict(piekarnik=True, osoby=("piecze", "gotuje")), HOL, KUCHNIA, 60, "hol → kuchnia")
    Z6 = ("gotowanie, piekarnik, kawa, spiżarnia", dict(drzwi="max", piekarnik=True, osoby=("gotuje", "piecze", "kawa")), HOL, SPIZ, 60, "hol → spiżarnia")
    for rz, z in enumerate((Z1, Z6)):
        for kol, w in enumerate(("P2 W2", "P3 W2")):
            scena(w if w[0:2] == "P2" else "W2", rz * 2 + kol, kol, rz, *z)
    for kol, w in enumerate(("P2 W2", "W2")):
        q = sc(w)
        mo = next(x for x in q.m.zb["ciagi"]["ZS"]["moduly"] if x.get("otwor"))
        xc = q.m.zb["ciagi"]["ZS"]["pocz"][0] + mo["x"] + mo["szer"] / 2
        pas = q.pas_robota()
        dl = min(pas * 10, 3200)
        mini(r, q, ((4 + kol) * 12000, -30000), s, ok, 24 + kol * (W + 4), 270 - 2 * (H + 10.5), f"{'P2' if kol == 0 else 'P3'}: wyjazd robota przy normalnie ustawionych krzesłach", drzwi=[q.rzut(("KB-2", 0), 0)],
             robot=(box(xc - 210, -9616 - dl, xc + 210, -9616), f"{pas} cm", pas >= 100), opis="wymagany wolny pas 42 × 100 cm przed stacją")
    x, w = 280, 304
    q = scen()
    wi = [[z["Nr"], z["Sytuacja"], z["Jak często"], z["Droga"], z["Wymagane [cm]"]] + [przecinek(float(z[k + " [cm]"])) + " — " + z[k + " ocena"].replace("OK: ", "").replace("BŁĄD: ", "× ") for k in ("P2 W1", "P2 W2", "P3 W2", "P3 W3")] for z in q]
    y = r.tabela(x, 386, [("Nr", 7), ("Sytuacja", 72), ("Jak często", 30), ("Droga", 42), ("min.", 11), ("P2 W1", 36), ("P2 W2", 36), ("P3 W2", 35), ("P3 W3", 35)], wi, 1.9, 1.0, "SCENARIUSZE [cm w najwęższym miejscu]")
    a = alt()
    wi = [[p["nazwa"], przecinek(p["z_osoba"]), przecinek(p["bez_osoby"])] for p in a["piekarnik"]]
    y2 = r.tabela(x, y - 6, [("Piekarnik (układ P3)", 84), ("ktoś przy nim stoi", 32), ("otwarty, stygnie", 30)], wi, 2.1, 1.0, "PIEKARNIK — WEJŚCIE DO KUCHNI [cm]")
    lo = a["lodowka"]
    wi = [["Drzwi wystają przed fronty", "13,5", "3,0"], ["Poranek: ktoś przy otwartej lodówce", przecinek(lo["poranek"][0]), przecinek(lo["poranek"][1])], ["Sama otwarta lodówka", przecinek(lo["drzwi_otwarte"][0]), przecinek(lo["drzwi_otwarte"][1])]]
    r.tabela(x + 152, y - 6, [("Lodówka [cm]", 80), ("jak w P2", 28), ("wsunięta (wariant L)", 44)], wi, 2.1, 1.0, "LODÓWKA — DO UZGODNIENIA")
    wi = [["≥ 90", "wygodnie"], ["75–90", "z tacą lub zakupami"], ["60–75", "jedna osoba z wolnymi rękami"], ["45–60", "tylko bokiem"], ["< 45", "zablokowane"]]
    r.tabela(x, y2 - 6, [("cm", 20), ("Ocena", 60)], wi, 2.1, .9, "SKALA")
    uwagi(r, x + 90, y2 - 6, 210, ["1. Sytuacja poniżej progu to błąd projektu: P2 ma ich " + ", ".join(str(sum(not z[k + " ocena"].startswith("OK") for z in q)) + f" ({k[3:]})" for k in ("P2 W1", "P2 W2")) + ", P3 jeden: zakupy do spiżarni, 73,5 cm.", "   Otwór D4 w ściance działowej 84 zamiast 80 cm daje 75,1 cm i usuwa go — do uzgodnienia z projektantem.", "2. Progi 45/60/75/90 cm przyjęto od szerokości barków ok. 53 cm (założenie projektowe, nie przepis).", "3. Zwykły piekarnik też pasuje do wnęki, ale przy nim nie da się przejść."], 2.1)
    wstaw(r, "10c_drzwi_otwarte_piekarnik_otwarty", x, 206, 122, "Spiżarnia i piekarnik otwarte jednocześnie — wejście wolne")
    wstaw(r, "12b_robot_wyjazd", x + 126, 206, 113, "Robot wyjeżdża między hokerami a stołem")
    return r


REJ = {"P3-01": p01, "P3-02": p02, "P3-03": p03, "P3-04": p04, "P3-05": p05}
