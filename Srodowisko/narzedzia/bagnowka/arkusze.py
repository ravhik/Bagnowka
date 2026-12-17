# -*- coding: utf-8 -*-
"""Arkusze pilotażu strefy dziennej — architektura i wnętrza: P-A-01 rzut, P-A-02 przekroje, P-W-01/02 rozwinięcia."""
import math

from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from . import rzuty as R
from .cad import Rys, num, rzedna

POZ_POM = {"1.09": (11650, -16480), "1.10": (10600, -10750), "1.11": (3900, -11200), "1.13": (4960, -8050)}
SK = 25


def _plan_arkusz(nr, tytul, pod, branza, m, skala=SK):
    r = Rys("A1", nr, tytul, pod, branza, f"1:{skala}", m)
    # okno modelu 13,9 × 13,7 m w 1:25 → rzutnia 556 × 548 mm
    r.rzutnia(26, 12, 590, 548, (7700, -12480), skala)
    r.polnoc(600, 40)
    r.podzialka(440, 15, skala)
    return r


# ================================================================= P-A-01
def a01(m):
    r = _plan_arkusz("P-A-01", "Rzut strefy dziennej — układ, wymiary, wykończenie", "Kuchnia 1.11 • spiżarnia 1.13 • jadalnia 1.10 • salon 1.09 — cięcie na +1,10; wymiary w cm w świetle wykończenia", "Architektura wnętrz", m)
    s = SK
    ob = R.rzut(r, m, s)
    R.osie(r, m, s)
    # --- wymiary zewnętrzne
    W = r.wymiary
    W([3735, 4180, 4640, 4680, 5600, 5640, 6305], -6280, s, "x", -6700)
    W([3720, 4680, 5600, 6320, 6560], -6080, s, "x", -6560)
    W([-7015, -7520, -8120, -8720, -8825], 6900, s, "y", 6320, strona=-1)
    W([-13185, -11820, -10120, -8975], 1900, s, "y", 2160)
    W([-13690, -13440, -13200, -8960, -8840, -7000, -6760], 1560, s, "y", 2160)
    W([2180, 2380, 2620, 3340, 4340, 5820, 7320, 8820], -14000, s, "x", -13700, strona=-1)
    W([2160, 8800], -14220, s, "x", -13700, strona=-1)
    W([8800, 9020, 9260, 10105, 11860, 12860, 13460, 13640], -18120, s, "x", -17820, strona=-1)
    W([8800, 13640], -18340, s, "x", -17820, strona=-1)
    W([-17305, -13830 - 2450, -13830, -13200, -12613, -11794, -9899], 13900, s, "y", 13650, strona=-1)
    # --- wymiary wewnętrzne
    W([2635, 3261, 4558, 5558, 6045, 6950, 8950, 11525], -10330, s, "x")
    W([-13185, -12570, -12030, -11030, -10490, -9578, -8574], 9330, s, "y")
    W([-13185, -10755, -9615], 4000, s, "y")
    W([9275, 9380, 10430, 10900, 11600, 12995, 13445], -13400, s, "x", strona=-1)
    W([-17305, -16600, -15650, -13600, -13185], 10780, s, "y")
    W([-13200, -12613], 12720, s, "y")
    W([3735, 4410, 5745, 6305], -8640, s, "x")
    W([4720, 5520], -9760, s, "x")
    # --- numery pozycji, pomieszczenia
    R.pomieszczenia(r, m, s, POZ_POM)
    num_poz = {"KA-1": (2940, -12870), "KA-2": (3120, -12440), "KA-3": (2940, -11670), "KA-4": (3140, -10640), "KA-5": (2940, -10120), "KA-6": (2940, -9800), "KB-1": (3561, -9300), "K-LOD": (4261, -9250),
               "KB-4": (5130, -9330), "KC-1": (4860, -11180), "KC-2": (4860, -11980), "KW-1": (5058, -13005), "K-HOKER1": (5880, -11150), "K-HOKER2": (5880, -11800), "K-HOKER3": (5880, -12450),
               "J-STOL": (8480, -11530), "J-KRZ1": (7200, -10720), "J-KRZ2": (7950, -10720), "J-KRZ3": (8700, -10720), "J-KRZ4": (7200, -12340), "J-KRZ5": (7950, -12340), "J-KRZ6": (8700, -12340),
               "S-SOFA": (9950, -15150), "S-STOLIK": (11250, -14500), "S-FOTEL": (12340, -14380), "S-RTV": (13110, -15500), "S-KOL-L": (13175, -13625), "S-KOL-P": (13175, -16485), "KOMINEK": (12700, -12230),
               "P-CHLOD": (4080, -8500), "P-REGAL": (3960, -7860), "PE-1": (6040, -7900), "PE-2": (6040, -8480), "B-PN": (4950, -7270), "ZAB-SCHODY": (7050, -9300), "K-O6": (6500, -13110), "K-O5": (11450, -17230)}
    nrs = {"B-PN": "35", "K-LOD": "15"}
    for i, p in num_poz.items():
        e = m.el(i)
        r.numer(nrs.get(i, e.nr), p, s)
    # --- oznaczenia widoków i przekrojów
    for t, p, k in (("A", (3700, -11830), 180), ("B", (4150, -10480), 90), ("C", (3900, -12250), 270), ("D", (4250, -11900), 0), ("E", (6350, -11480), 180), ("S1", (11900, -15500), 0), ("S2", (11050, -13560), 90),
                    ("P1", (4500, -7730), 180), ("P2", (4960, -7720), 90), ("P3", (5450, -7730), 0)):
        r.znak_widoku(t, p, k, s, 3.6 if len(t) == 1 else 3.9)
    r.znak_przekroju("I", (2050, -11530), (13980, -11530), 90, s)
    r.znak_przekroju("II", (11180, -18650), (11180, -8300), 0, s)
    # --- opisy otworów i rzędne
    ob2 = unary_union([ob, m.obrys_scian()])
    for t, p, kk in ((["O1 170 × 137 FIX", "parapet = blat +0,91"], (2420, -10600), [180]), (["O7 100 × 230 RU"], (3840, -13400), [270]), (["O6 HS 300 × 230", "przesuwne skrzydło zach. (P-12)"], (6900, -13400), [270]),
                     (["O5 275 × 230 (FIX + RU)"], (11000, -17520), [270]), (["O11 92 × 110, +0,91", "rozwierne do garażu"], (5140, -6880), [90])):
        r.opis(t, p, s, 1.8, "X-OPISY", 9, None, kier=kk, tlo=True, maxr=60)
    r.opis(["P1 | P2", "y −13,20"], (12150, -13200), s, 1.8, przeszkody=ob2, promien=3)
    for p in ((6300, -9900), (10150, -13900)):
        x, y = p
        r.m.add_circle(p, 2.2 * s, dxfattribs={"layer": "X-WYMIARY"})
        r.linia((x - 3 * s, y), (x + 3 * s, y), "X-WYMIARY")
        r.linia((x, y - 3 * s), (x, y + 3 * s), "X-WYMIARY")
        r.tekst("±0,00", (x + 3.6 * s, y + .8 * s), 2.0, s, "L", "X-WYMIARY", tlo=True)
    # --- zestawienie
    poz = {}
    for e in m.elementy:
        n = nrs.get(e.id, e.nr)
        if n and n.isdigit():
            poz.setdefault((int(n), e.pom, e.nazwa), [n, e, 0])
            poz[(int(n), e.pom, e.nazwa)][2] += 1
    wi = []
    for (n, pom, _), (t, e, il) in sorted(poz.items(), key=lambda q: (q[0][1] != "1.11", q[0][1] != "1.13", q[0][1], q[0][0])):
        k = e.meta.get("kat") if isinstance(e.meta.get("kat"), dict) else None
        wym = " × ".join(f"{v / 10:g}".replace(".", ",") for v in k["wym"]) if k else f"{e.meta['szer'] / 10:g}".replace(".", ",") if "szer" in e.meta else "—"
        wi.append([pom, t, e.nazwa.replace(" — ", ": ", 1), wym, str(il)])
    x0 = 636
    y = r.tabela(x0, 574, [("Pom.", 11), ("Nr", 9), ("Element", 118), ("Wymiary [cm]", 34), ("Szt.", 9)], wi, 2.0, 0.75, "ZESTAWIENIE POZYCJI")
    fin = [[k, m.mat[k]["nazwa"], m.mat[k]["ncs"]] for k in ("P1", "P2", "Ś1", "Ś7", "Ś8", "F1", "F2", "B1")]
    y = r.tabela(x0, y - 5, [("Kod", 11), ("Wykończenie (E3, zaakceptowane)", 118), ("Kolor / wzór", 52)], fin, 2.0, 0.75, "WYKOŃCZENIA")
    y -= 5
    r.pt("UWAGI", x0, y - 3, 2.5, gr=True)
    y -= 5
    for t in ("1. Wymiary w świetle tynków 15 mm (PB). Przed zamówieniem zabudów — pomiar z natury.",
              "2. Krzesła Jenna 50 × 62: za siedzącymi 91 cm do schodów, 61 cm do przeszklenia — wyjście na taras prowadzi między hokerami a stołem (90 cm).",
              "3. Przed kominkiem 58,7 cm gresu (WT 2026 § 277 ust. 1: ≥ 50 cm).", "4. Linie przerywane — elementy nad cięciem (+1,10), szafki pod blatem, stół rozłożony do 340.",
              "5. Znaki A…E, S1, S2, P1…P3 — rozwinięcia na P-W-01 i P-W-02; I–I, II–II — przekroje na P-A-02.", "6. Czerwony okrąg w salonie — lampa podłogowa (GN59); roślina w donicy — aranżacja."):
        y = r.pakapit(t, x0, y, 181, 1.9) - .6
    return r


# ================================================================= rozwinięcia
WID = {  # id: (tytuł, początek w planie, rot, szerokość, głębokość w stronę widza, ściana lewa/prawa w przekroju, pomijane)
    "A": ("A  Kuchnia: ciąg roboczy zachodni, widok na zach.", (2635, -13185), 90, 4210, 930, (240, 0), ()),
    "B": ("B  Kuchnia: zabudowa wysoka północna, widok na płn.", (2635, -8975), 0, 3820, 760, (240, 0), ()),
    "C": ("C  Kuchnia: ściana południowa z O7 i bokiem ciągu, widok na płd.", (6455, -13185), 180, 3820, 2650, (0, 240), ("K-HOKER1", "K-HOKER2", "K-HOKER3")),
    "D": ("D  Półwysep od strony przejścia, widok na wsch.", (5158, -10600), 270, 2585, 640, (0, 240), ()),
    "E": ("E  Półwysep od strony hokerów, widok na zach.", (5177, -13185), 90, 2585, 960, (240, 0), ()),
    "S1": ("S1  Salon: ściana TV i kominek, widok na wsch.", (13445, -11794), 270, 5511, 2250, (0, 240), ("S-FOTEL", "S-STOLIK")),
    "S2": ("S2  Salon i jadalnia: front kominka, widok na płn.", (11525, -12613), 0, 1920, 700, (0, 180), ("S-KOL-L",)),
    "P1": ("P1  Spiżarnia: chłodziarka i regał, widok na zach.", (3735, -8825), 90, 1810, 700, (120, 240), ("B-PN", "PN1", "SKRZ1", "PE1")),
    "P2": ("P2  Spiżarnia: okno podawcze O11 i blat, widok na płn.", (3735, -7015), 0, 2570, 700, (120, 240), ("PE-1", "PE-2", "P-MIKRO", "P-AIRF")),
    "P3": ("P3  Spiżarnia: blat na AGD, widok na wsch.", (6305, -7015), 270, 1810, 700, (240, 120), ("PN2",)),
}


def _rozw(r, m, k, T, s, opis_pkt=True, dol=(), gora=(), piony=(), rzedne=(), numery=(), nota=(), lancuch_pkt=True, pomy=None, otwieranie=True, tytul=True, filtr=None):
    """Rozwinięcie: przegrody w przekroju, widok brył, punkty instalacji, linie otwierania, łańcuchy wymiarów, rzędne, numery pozycji."""
    tyt, p0, rot, L, gl, (sl, sp), bez = WID[k]
    pomy = pomy if pomy is not None else {"A": ("1.11",), "B": ("1.11",), "C": ("1.11",), "D": ("1.11",), "E": ("1.11",), "S": ("1.09", "1.10"), "P": ("1.13",)}[k[0]]
    w = R.Widok(m, p0, rot, L, gl)
    if filtr:                                                                # np. widok bez frontów
        zb0 = w.zbierz
        w.zbierz = lambda bez=(), tylko=None: [q for q in zb0(bez, tylko) if filtr(q)]
    w.obwiednia(r, T, s, sl, sp)
    r.wypelnij(affinity.translate(box(0, 0, L, 2800), *T), (246, 243, 238))
    wid = w.rysuj(r, T, s, bez)
    X = lambda q: (T[0] + q[0], T[1] + q[1])
    # linie otwierania frontów (wierzchołek przy zawiasach) i klap
    for cid, c in m.ciagi.items():
        if not otwieranie or c.c["rot"] != rot or c.c["pom"] not in pomy:
            continue
        o = w.lok(__import__("numpy").array([[*c.c["pocz"], 0.0]]))[0]
        if not -gl < o[1] < 400:
            continue
        for md in c.c["moduly"]:
            a, b, u = o[0] + md["x"], o[0] + md["x"] + md["szer"], md["uklad"]
            fr = []
            if u == "DD":
                fr = [(a, (a + b) / 2, 100, 890, "L"), ((a + b) / 2, b, 100, 890, "P")]
            elif u in ("D", "SLEPA"):
                fr = [(a, b, 100, 890, md.get("zawias", "L"))]
            elif u == "UNI":                                                  # moduł uniwersalny: dwa skrzydła skośne, zawiasy na bokach
                xs = a + md["przegroda"]
                za, zb = c.zgora(md["x"] + md["przegroda"]), c.zgora(md["x"] + md["szer"])
                r.lam([X(q) for q in [(xs - 12, 112), (a + 12, 500), (xs - 12, za - 14)]], "W-FRONTY")
                r.lam([X(q) for q in [(xs + 12, 112), (b - 12, zb / 2 + 50), (xs + 12, za - 14)]], "W-FRONTY")
            elif u == "ZM":
                fr = [(a, b, 100, 890, "dol")]
            elif u == "DRZWI":
                fr = [(a, b, 10, 2200, md["drzwi"].get("zawias", "L"))]
            elif u in ("SD", "SR"):                                          # front skośny: wierzchołek przy zawiasie w połowie niższego boku
                za, zb = c.zgora(md["x"]), c.zgora(md["x"] + md["szer"])
                h = min(za, zb)
                a2, b2 = a + 12, b - 12
                r.lam([X(q) for q in ([(b2, 112), (a2, h / 2 + 50), (b2, zb - 14)] if md.get("zawias", "L") == "L" else [(a2, 112), (b2, h / 2 + 50), (a2, za - 14)])], "W-FRONTY")
            elif u == "SW":                                                   # moduł wysuwny: strzałka do widza
                xm, zm = (a + b) / 2, (c.zgora(md["x"] + md["szer"]) + 100) / 2
                r.lam([X((xm - 60, zm - 22)), X((xm + 60, zm - 22)), X((xm, zm - 62)), X((xm - 60, zm - 22))], "W-FRONTY")
            elif u == "WITR2":
                zm = 1560
                for q0, q1 in ((a + 120, a + 330), (b - 120, b - 330)):
                    r.lam([X((q0, zm)), X((q1, zm))], "W-FRONTY")
                    r.lam([X((q1 - (40 if q1 > q0 else -40), zm + 22)), X((q1, zm)), X((q1 - (40 if q1 > q0 else -40), zm - 22))], "W-FRONTY")
            elif u == "WITR":
                fr = [(a, (a + b) / 2, 910, 2780, "L"), ((a + b) / 2, b, 910, 2780, "P")]
            for q in md.get("fronty", []):
                if q[2] == "drzwi":
                    fr.append((a, b, q[0], q[1], md.get("zawias", "L")))
                if q[2] == "klapa":
                    fr.append((a, b, q[0], q[1], "gora"))
                if q[2] == "drzwi2":
                    f_ = 19
                    s_ = (a + f_ + b - md.get("boczek_P", f_)) / 2
                    fr += [(a + f_, s_, q[0], q[1], "L"), (s_, b - md.get("boczek_P", f_), q[0], q[1], "P")]
            for a1, b1, z0, z1, zw in fr:
                a2, b2 = a1 + 12, b1 - 12
                pk = {"L": [(b2, z0 + 12), (a2, (z0 + z1) / 2), (b2, z1 - 12)], "P": [(a2, z0 + 12), (b2, (z0 + z1) / 2), (a2, z1 - 12)], "gora": [(a2, z0 + 12), ((a2 + b2) / 2, z1 - 12), (b2, z0 + 12)], "dol": [(a2, z1 - 12), ((a2 + b2) / 2, z0 + 12), (b2, z1 - 12)]}[zw]
                r.lam([X(q) for q in pk], "W-FRONTY")
    # punkty instalacji na ścianie widoku: symbol w osi puszki + opis
    for n, z in numery:
        pass
    pk_s, ops = [], []
    for pos in numery:
        t, q = pos
        r.numer(t, X(q), s, 2.4, 2.0)
    if opis_pkt:
        for g in ("punkty", "wodkan"):
            for p in m.inst[g]:
                if p.get("mont", "sciana") != "sciana" or p.get("rot") != rot or p["typ"] in ("EL-KONTAKTRON",):
                    continue
                q = w.lok(__import__("numpy").array([[*p["xy"], float(p["z"])]]))[0]
                if not (-1 <= q[0] <= L + 1 and -60 < q[1] < 60) or p["pom"] not in pomy:
                    continue
                pk_s.append(q[0])
                wod = g == "wodkan"
                wl = "S-WODKAN" if wod else {"gniazda": "E-GNIAZDO", "sterowanie": "E-STEROWANIE", "sila": "E-SILA", "lan": "T-LAN", "sswin": "T-SSWIN", "hvac": "T-AUTOMATYKA"}[p["br"]]
                b = (80, 45) if p["typ"] == "EL-GN2" else (151, 45) if p["typ"] == "EL-GN4" else (130, 88) if p["typ"] == "EL-PANEL-10" else (45, 45)
                if wod:
                    r.m.add_circle(X((q[0], q[2])), 32, dxfattribs={"layer": wl})
                    r.linia(X((q[0] - 45, q[2])), X((q[0] + 45, q[2])), wl)
                    r.linia(X((q[0], q[2] - 45)), X((q[0], q[2] + 45)), wl)
                else:
                    r.lam([X((q[0] - b[0], q[2] - b[1])), X((q[0] + b[0], q[2] - b[1])), X((q[0] + b[0], q[2] + b[1])), X((q[0] - b[0], q[2] + b[1]))], wl, True)
                    for xx in {"EL-GN2": (-35, 35), "EL-GN4": (-106, -35, 35, 106), "EL-GN1": (0,)}.get(p["typ"], ()):
                        r.m.add_circle(X((q[0] + xx, q[2])), 20, dxfattribs={"layer": wl, "lineweight": 18})
                r.zajete.append(affinity.translate(box(q[0] - b[0], q[2] - b[1], q[0] + b[0], q[2] + b[1]), *T))
                ops.append((f"{p['id']} h {p['z'] / 10:.0f}", X((q[0], q[2])), wl, max(b) / s))
        for t, p, wl, rb in ops:
            r.opis([t], p, s, 1.8, wl, rb + .6, maxr=40)
    # wymiary
    y = T[1] - 290 - 7 * s
    if dol:
        r.wymiary([T[0] + v for v in dol], y, s, "x", T[1] - 290)
        y -= 8 * s
    if pk_s and opis_pkt and lancuch_pkt:
        r.wymiary([T[0] + v for v in [0, *pk_s, L]], y, s, "x", T[1] - 290)
        r.tekst("punkty", (T[0] - sl - 2 * s, y), 1.8, s, "MR", "X-WYMIARY")
        y -= 8 * s
    for g in gora:
        r.wymiary([T[0] + v for v in g], y, s, "x", T[1] - 290)
        y -= 8 * s
    x = T[0] - sl - 7 * s
    for i, pn in enumerate(piony):
        r.wymiary([T[1] + v for v in pn], x - i * 8 * s, s, "y", T[0] - sl)
    r.rzedne(T[0] + L + sp + 7 * s, [(T[1] + z, f"{rzedna(z)}{' ' + t if t else ''}") for z, t in rzedne], s)
    if tytul:
        r.tekst((tytul if isinstance(tytul, str) else tyt) + f"   1:{s}", (T[0] - sl, T[1] + 2800 + 200 + 4.5 * s), 3.0, s, "L", gr=True)
    return wid


def w01(m):
    s = 20
    r = Rys("A1", "P-W-01", "Rozwinięcia ścian kuchni 1.11", "Widoki wygenerowane z modelu 3D; fronty z fugą 3 mm; linie przerywane — otwieranie (wierzchołek przy zawiasach); punkty instalacji: oś puszki od posadzki gotowej", "Architektura wnętrz", "1:20", m)
    SA = [0, 15, 615, 1215, 1815, 2615, 3215, 3550, 3570, 4210]
    _rozw(r, m, "A", (0, 0), s, dol=SA, gora=[[0, 1365, 3065, 4210]], piony=[[0, 100, 890, 910, 1460, 2280, 2800], [0, 910, 1560, 2800]],
          rzedne=[(0, ""), (910, "blat = parapet O1"), (1560, "spód okapu"), (2280, ""), (2800, "strop")],
          numery=[("01", (315, 430)), ("02", (915, 300)), ("03", (1515, 430)), ("04", (2470, 250)), ("05", (2915, 300)), ("06", (3400, 760)), ("07", (915, 1950)), ("13", (3890, 2400))])
    T = (6150, 0)
    _rozw(r, m, "B", T, s, dol=[0, 626, 1226, 2026, 2085, 2885, 2905, 3820], piony=[[0, 100, 495, 893, 1488, 2200, 2780, 2800]], rzedne=[(0, ""), (910, "blat"), (2000, "spód nadstawki"), (2200, "podział"), (2780, "wierzch zabudowy")],
          numery=[("13", (926, 1840)), ("14", (926, 1120)), ("15", (1626, 700)), ("16", (1626, 2560)), ("17", (2485, 1500))])
    T = (11850, 0)
    _rozw(r, m, "D", T, s, dol=[0, 155, 180, 980, 1780, 2230, 2580, 2585], piony=[[0, 100, 268, 579, 890, 910, 1710, 2780]], rzedne=[(0, ""), (910, "blat"), (1710, "spód Ku2"), (2780, "")], numery=[("23", (580, 420)), ("23", (1380, 420)), ("23", (2000, 420)), ("19", (2400, 1700))])
    T = (0, -9000)
    _rozw(r, m, "E", T, s, dol=[0, 355, 735, 1385, 2035, 2430, 2585], piony=[[0, 650, 890, 910, 2780]], rzedne=[(0, ""), (650, "siedzisko"), (910, "blat")], numery=[("10", (735, 520)), ("10", (1385, 520)), ("10", (2035, 520)), ("19", (180, 1700))])
    T = (4700, -9000)
    _rozw(r, m, "C", T, s, dol=[0, 897, 1897, 2115, 3115, 3194, 3820], piony=[[0, 910, 2300, 2800]], rzedne=[(0, ""), (910, ""), (2300, "nadproże O7")], numery=[("19", (1170, 1900)), ("01", (3560, 500))])
    r.rzutnia(24, 290, 805, 272, (7450, 1120), s)
    r.rzutnia(24, 12, 590, 276, (5300, -7800), s)
    _legenda_rozw(r, 640, 262, m)
    return r


def _legenda_rozw(r, x, y, m):
    y = r.tabela(x, y, [("Nr", 8), ("Element", 124), ("Wykończenie", 46)], [[e.nr, e.nazwa, w] for e, w in _poz_kuchni(m)], 2.0, .8, "POZYCJE")
    y -= 4
    r.pt("OZNACZENIA", x, y - 3, 2.5, gr=True)
    y -= 5
    for t in ("Prostokąt z kołami — gniazdo 2P+Z (liczba kół = liczba gniazd); kwadrat — stacja przycisków, czujnik, puszka; koło z krzyżem — podejście wod-kan.",
              "Elementy w szafkach i za urządzeniami pokazano jako widoczne. Uchwyty: profil krawędziowy U1 aluminium szampan; fronty F2 — tip-on.",
              "Wysokości od posadzki gotowej ±0,00. Wymiary zabudowy w cm; rysunek warsztatowy w mm — P-M-01. Otwory okien w świetle muru (tynk ościeży 15 mm)."):
        y = r.pakapit(t, x, y, 178, 1.9) - .6


def _poz_kuchni(m):
    wid, out = set(), []
    for e in m.elementy:
        if e.pom == "1.11" and e.nr and e.nr not in wid and e.grupa in ("zabudowa", "wyposazenie"):
            wid.add(e.nr)
            u = e.meta.get("uklad")
            c = m.ciagi.get(e.meta.get("ciag"))
            out.append((e, f"{c.c['front']}" + (", Z1" if u in ("S2", "S3", "SL") else "") if c else e.meta["kat"]["model"][:30] if isinstance(e.meta.get("kat"), dict) else "—"))
    return sorted(out, key=lambda q: q[0].nr)


def w02(m):
    s = 25
    r = Rys("A1", "P-W-02", "Rozwinięcia — salon (TV, kominek) i spiżarnia", "Widoki wygenerowane z modelu 3D; TV 98″ z karty producenta, szafka RTV pogłębiona do 45 cm (P-03), kominek wg wybranego wariantu v3 (P-01)", "Architektura wnętrz", "1:25", m)
    y = lambda v: -11794 - v
    _rozw(r, m, "S1", (0, 0), s, dol=[0, 819, y(-13515), y(-13735), y(-13830), y(-13969), y(-16150), y(-16280), y(-16375), y(-16595), y(-17155), 5511], piony=[[0, 100, 450, 550, 1794, 2200, 2800], [0, 420, 1050, 1090, 2800]],
          rzedne=[(0, ""), (450, "szafka RTV"), (550, "spód Ś8 i TV"), (1172, "oś ekranu"), (2200, "wierzch Ś8")], numery=[("04", (2650, 330)), ("08", (2350, 2080)), ("09", (3250, 1500)), ("06", (1831, 560)), ("07", (4691, 560)), ("12", (5430, 1700)), ("11", (400, 1800))])
    T = (8000, 0)
    _rozw(r, m, "S2", T, s, dol=[0, 750, 895, 1495, 1557, 1875, 1920], piony=[[0, 420, 1050, 1090, 2800]], rzedne=[(0, ""), (420, ""), (1090, "")], numery=[("11", (380, 1800))])
    for (a, b), yy, t in (((1500, 1070), 1500, "półka z konglomeratu, wysunięta 6 cm"), ((375, 900), 1250, "wkład narożny 75 × 57, szyby od płd. i zach."), ((1190, 800), 860, "wnęka na drewno 60 × 63 × 35"), ((375, 250), 560, "ława B1; pod posadzką powietrze Ø 120"), ((1715, 210), 210, "schowek na szczotkę i szufelkę, front na klik")):
        r.odnosnik((T[0] + a, T[1] + b), (T[0] + 2480, T[1] + yy), t, s)
    T = (0, -9000)
    _rozw(r, m, "P1", T, s, dol=[0, 25, 625, 1305, 1810], piony=[[0, 400, 750, 1100, 1450, 1800, 2150, 2800]], rzedne=[(0, ""), (1860, "chłodziarka"), (2600, "Poz-0.5")], numery=[("31", (325, 900)), ("32", (960, 900))])
    T = (4000, -9000)
    _rozw(r, m, "P2", T, s, dol=[0, 445, 905, 945, 1865, 1905, 2570], piony=[[0, 890, 910, 1400, 1750, 2010, 2100, 2800]], rzedne=[(0, ""), (910, "parapet O11"), (2010, "")], numery=[("35", (1400, 560)), ("38", (675, 1580))])
    T = (8700, -9000)
    _rozw(r, m, "P3", T, s, dol=[0, 505, 1105, 1705, 1810], piony=[[0, 100, 890, 910, 1400, 1750, 2100, 2800]], rzedne=[(0, ""), (910, "blat"), (2600, "Poz-0.5")], numery=[("37", (805, 500)), ("37", (1405, 500)), ("38", (905, 1900))])
    r.rzutnia(24, 290, 566, 272, (5500, 1150), s)
    r.rzutnia(24, 12, 560, 274, (5450, -7830), s)
    x0 = 596
    wi = []
    wid = set()
    for e in m.elementy:
        if e.pom in ("1.09", "1.10", "1.13") and e.nr and (e.pom, e.nr) not in wid and e.nr not in ("01", "02", "03", "05") and e.grupa in ("zabudowa", "wyposazenie"):
            wid.add((e.pom, e.nr))
            wi.append([e.pom, e.nr, e.nazwa])
    wi.sort()
    yy = r.tabela(x0, 574, [("Pom.", 12), ("Nr", 9), ("Element", 200)], wi, 2.2, .9, "POZYCJE")
    yy -= 5
    r.pt("SPRAWDZENIE ŚCIANY TV", x0, yy - 3, 2.5, gr=True)
    yy -= 5
    for t in ("TV 98″: 218,1 × 124,4 × 4,8 cm (karta Samsung Q80C); wieszak VESA 600 × 400 w grubości zabudowy Ś8 (8 cm); bez wnęki — TV 85″ i 98″ na tym samym wieszaku.",
              "Oś ekranu +1,17 przy oku widza +1,10; odległość oglądania 3,4 m od oparcia sofy (zalecane dla 98″ 4K: 2,9–4,6 m).",
              "Amplituner Denon DRA-900H 43,4 × 33,9 × 15,1 cm mieści się w szafce o głębokości 45 cm z 6 cm na wtyki; w poprzedniej szafce 36 cm nie mieścił się.",
              "Zasilacze LED S3/S4 (LZ-S) w wentylowanej części szafki RTV; GN14 i LAN03 za szafką, GN15 za ekranem.",
              "Kominek: okładziny i izolacja wg DTR wkładu; przewód powietrza Ø 120 pod posadzką ułożyć przed wylewką; odbiór kominiarski."):
        yy = r.pakapit("• " + t, x0, yy, 225, 2.0) - 1
    return r


# ================================================================= P-A-02 przekroje
def a02(m):
    s = 25
    r = Rys("A1", "P-A-02", "Przekroje I–I i II–II przez strefę dzienną", "Przekroje i widoki obliczone z brył modelu 3D (zasłanianie automatyczne); wysokości od posadzki gotowej", "Architektura wnętrz", "1:25", m)
    _przekroj(r, m, "I–I  Przekrój przez kuchnię i jadalnię, widok na płn.", (2100, -11530), 0, 9600, 3600, (0, 0), s)
    _przekroj(r, m, "II–II  Przekrój przez jadalnię i salon, widok na wsch.", (11180, -8290), 270, 9560, 2300, (0, -9000), s)
    r.rzutnia(24, 300, 626, 262, (5300, 1200), s)
    r.rzutnia(24, 12, 626, 282, (5300, -7850), s)
    x0 = 656
    y = r.tabela(x0, 574, [("Warstwa", 24), ("Budowa (PB A01)", 142)], [
        ["SZ ściana zewn.", "wyprawa 2 cm • EPS 0,040 20 cm (płd. 20–25) • silikat / żelbet 24 cm • tynk cem.-wap. 1,5 cm"], ["Strop", "płyta żelbetowa 20 cm (PW K) • EPS 14 cm • wylewka 7 cm • wykończenie 2 cm"],
        ["Posadzka", "gres lub deska 2 cm • wylewka z ogrzewaniem 7 cm • folia PE • EPS 100 20 cm • folia PE • chudy beton 10 cm"], ["Schody", "żelbet, 17 × 19,0 / 26; 2h + s = 64 cm (WT: 60–65); stopnie dąb 4 cm; LED J2 pod noskami"]], 2.0, 1.0, "PRZEGRODY")
    y = r.tabela(x0, y - 6, [("Sprawdzenie wysokości", 96), ("Wymagane", 35), ("Jest", 35)], [
        ["Światło pomieszczeń mieszkalnych (WT 2026 § 67 / WT 2002 § 72)", "≥ 250 cm", "280 cm"], ["Wysokość stopni — dom jednorodzinny (§ 63 / § 68)", "≤ 19,0 cm", "19,0 cm"], ["Szerokość biegu (§ 63 / § 68)", "≥ 80 cm", "98 cm"],
        ["Balustrada schodów — dom jednorodzinny", "≥ 90 cm", "90 cm"], ["Spód lampy J1 nad stołem", "60–80 cm nad blatem", "75 cm"], ["Spód lampy Ku2 nad półwyspem", "70–90 cm nad blatem", "80 cm"], ["Spód podciągu Poz-0.5 w spiżarni", "≥ 220 cm", "260 cm"]], 2.0, 1.0, "KONTROLA WYSOKOŚCI")
    r.pakapit("Grubość płyty biegu schodów i otwór w stropie nad schodami przyjęto do rysunku — obowiązuje PW konstrukcji. Grubości ścian i otwory w świetle muru (tynk 15 mm).", x0, y - 4, 166, 1.9)
    return r


def _przekroj(r, m, tyt, p0, rot, L, gl, T, s):
    """Przekrój z widokiem w głąb: widok elementów za płaszczyzną + ślady cięcia z kreskowaniem materiałów."""
    import numpy as np
    # płaszczyzna cięcia: lokalne y = 0 w p0; widok w stronę +y lokalnego (od widza) — zbieramy elementy od 0 do gl
    M = np.array(R.rotm("z", -rot))
    w = R.Widok(m, p0, rot, L, 0, z=(0, 3000), za=gl)
    w.zbierz_org = w.zbierz

    def zb(bez=(), tylko=None):
        out = []
        for c in w.zbierz_org(bez, tylko):
            if c.V[:, 1].max() <= 1 or (c.el is not None and c.el.id == "SCIANY"):
                continue
            c.V = c.V.copy()
            c.V[:, 1] = np.maximum(c.V[:, 1], 0)
            c._sil = {}
            out.append(c)
        return out
    w.zbierz = zb
    X = lambda a, b: (T[0] + a, T[1] + b)
    w.rysuj(r, T, s, uprosc=3, war=lambda c: "A-KONTUR")
    c = R.przekroj_plaski(m, p0, rot, L)
    u = np.array([math.cos(math.radians(rot)), math.sin(math.radians(rot))])
    ln = lambda z, rodz: m.mury(z, rodz)
    for (i, mt), g in c.items():
        g = affinity.translate(g.intersection(box(0, -500, L, 3100)), *T)
        if g.is_empty:
            continue
        if i == "SCIANY":
            r.wypelnij(g, (255, 255, 255))
            for rodz, mat in (("rdzen", "SILIKAT"), ("ociep", "EPS")):
                cz = []
                poz = sorted({0, 2800} | {v for o in m.ar["otwory"].values() for v in (o["z"][0], o["z"][1]) if 0 < v < 2800})
                for a, b in zip(poz[:-1], poz[1:]):
                    from shapely.geometry import LineString
                    q = LineString([tuple(p0), (p0[0] + u[0] * L, p0[1] + u[1] * L)]).intersection(ln((a + b) / 2, rodz))
                    for k in getattr(q, "geoms", [q]):
                        if k.is_empty or k.geom_type != "LineString":
                            continue
                        ss = sorted((np.array(pt) - np.array(p0)) @ u for pt in k.coords)
                        cz.append(box(ss[0], a, ss[-1], b))
                if cz:
                    h = affinity.translate(unary_union(cz), *T)
                    r.kreskuj(h, mat, s)
                    r.linie(h.boundary, "A-SCIANA-PRZEKROJ" if rodz == "rdzen" else "A-SCIANA-WYKONCZ")
            r.linie(g.boundary, "A-SCIANA-WYKONCZ", lineweight=25)
        elif i == "STROP":
            r.wypelnij(g, (255, 255, 255))
            r.kreskuj(g, "ZELBET", s)
            r.linie(g.boundary, "A-SCIANA-PRZEKROJ")
        elif i == "PLYTA-GRUNT":
            for a, b, q in ((-90, -20, "ZELBET"), (-290, -90, "EPS"), (-390, -290, "ZELBET")):
                h = g.intersection(box(-1e6, T[1] + a, 1e6, T[1] + b))
                r.kreskuj(h, q, s)
                r.linie(h.boundary, "A-SCIANA-WYKONCZ", lineweight=18)
        elif i.startswith("PODLOGA"):
            r.wypelnij(g, tuple(m.mat[mt]["rgb"]))
            r.linie(g.boundary, "A-SCIANA-PRZEKROJ", lineweight=35)
        else:
            r.wypelnij(g, tuple(int(v) for v in m.mat[mt]["rgb"]))
            if mt in ("F1", "F2", "F3", "B1"):
                r.kreskuj(g, "PLYTA", s)
            r.linie(g.boundary, "A-KONTUR", lineweight=35)
    r.tekst(f"{tyt}   1:{s}", X(0, 3000 + 5 * s), 3.5, s, "L", gr=True)
    if rot == 0:
        x = lambda v: T[0] + v - p0[0]
        r.wymiary([x(v) for v in (2635, 3261, 4558, 5558, 6950, 8950, 11525)], T[1] - 390 - 7 * s, s, "x", T[1] - 390)
        r.wymiary([x(v) for v in (2180, 2380, 2620, 11540, 11660)], T[1] - 390 - 15 * s, s, "x", T[1] - 390)
        r.wymiary([T[1] + v for v in (0, 910, 2280, 2800, 3000)], T[0] - 5 * s, s, "y", T[0])
        rz = [(0, ""), (750, "stół"), (910, "blat"), (1500, "spód J1"), (1710, "spód Ku2"), (2200, "podział zabudowy"), (2800, "strop")]
        pom = [(3900, "1.11 KUCHNIA"), (8000, "1.10 JADALNIA")]
        for v, t in pom:
            r.tekst(t, (x(v), T[1] + 2480), 3.0, s, "MC", "A-POMIESZCZENIE", gr=True, tlo=True)
    else:
        y = lambda v: T[0] + (p0[1] - v)
        r.wymiary([y(v) for v in (-8574, -11794, -12613, -13200, -13830, -16280, -17305)], T[1] - 390 - 7 * s, s, "x", T[1] - 390)
        r.wymiary([y(v) for v in (-8559, -8319, -17320, -17560, -17760)], T[1] - 390 - 15 * s, s, "x", T[1] - 390)
        r.wymiary([T[1] + v for v in (0, 420, 1050, 1090, 2800, 3000)], T[0] - 5 * s, s, "y", T[0])
        rz = [(0, ""), (550, "spód TV"), (1172, "oś ekranu"), (2300, "nadproże O5"), (2650, "maskownica D1"), (2800, "strop")]
        for v, t in ((-10600, "1.10 JADALNIA"), (-15100, "1.09 SALON")):
            r.tekst(t, (y(v), T[1] + 2480), 3.0, s, "MC", "A-POMIESZCZENIE", gr=True, tlo=True)
    r.rzedne(T[0] + L + 6 * s, [(T[1] + z, f"{rzedna(z)} {t}".strip()) for z, t in rz], s)
