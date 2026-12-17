# -*- coding: utf-8 -*-
"""Arkusze pilotażu kuchni 1.11 (A2): K-01 rzut funkcjonalny, K-02 rzut techniczny, K-03 ergonomia, K-04/05 rozwinięcia, K-06 przekroje, K-07 wnętrza szafek."""
import json
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import kinematyka, rzuty as R, sciezki as S
from .arkusze import WID, _rozw
from .cad import Rys, num, rzedna
from .ksztalt import Obiekt

STAD = "PILOTAŻ P1 — do akceptacji inwestora"
OKNO = (1350, -14650, 7050, -7600)                                            # fragment budynku na rzutach kuchni
X0 = 268                                                                       # prawa kolumna arkusza z rzutem
PRAWA = 584 - X0
BR = "Architektura wnętrz"

WID.update({
    "A": ("A  Ciąg roboczy, widok na zachód", (2635, -13185), 90, 4210, 930, (240, 0), ()),
    "B": ("B  Kącik kawowy i zabudowa wysoka, widok na północ", (2635, -8975), 0, 3820, 760, (240, 0), ("K-MISKI",)),
    "C": ("C  Ściana południowa: witryna i drzwi tarasowe O7, widok na południe", (6455, -13185), 180, 3820, 2650, (0, 240), ("K-HOKER1", "K-HOKER2", "K-HOKER3", "J-KRZ4", "J-KRZ1", "J-STOL")),
    "D": ("D  Półwysep od strony przejścia, widok na wschód", (5158, -10600), 270, 2585, 640, (0, 240), ()),
    "E": ("E  Półwysep od strony hokerów, widok na zachód", (5177, -13185), 90, 2585, 960, (240, 0), ()),
})


def ark(nr, tytul, pod, branza, skala, m, fmt="A2"):
    return Rys(fmt, nr, tytul, pod, branza, skala, m, stadium=STAD)


def plan(r, m, s=25, tlo=False, posadzki=True, kresk=True, bez=(), x=24, y=78, okno=OKNO, pom=True, osie=True):
    """Rzut kuchni w skali 1:s z rzutnią w lewej kolumnie arkusza; zwraca przeszkodę dla opisów."""
    ob = R.rzut_okna(r, m, s, okno, tlo, posadzki, kresk, bez)
    w, h = (okno[2] - okno[0]) / s, (okno[3] - okno[1]) / s
    r.rzutnia(x, y, w, h, ((okno[0] + okno[2]) / 2, (okno[1] + okno[3]) / 2), s)
    if osie:
        u = m.pr["uklad"]
        for k, xx in u["osie_x"].items():
            if okno[0] + 500 < xx < okno[2] - 200:
                r.linia((xx, okno[1] + 10 * s), (xx, okno[3] - 10 * s), "A-OSIE")
                _os(r, k, (xx, okno[1] + 5.2 * s), s)
        for k, yy in u["osie_y"].items():
            if okno[1] + 400 < yy < okno[3] - 200:
                r.linia((okno[0] + 10 * s, yy), (okno[2] - 3 * s, yy), "A-OSIE")
                _os(r, k, (okno[0] + 5.2 * s, yy), s)
    if pom:
        R.pomieszczenia(r, m, s, {"1.11": pom if isinstance(pom, tuple) else (3905, -10560)}, pelne=not tlo)
    return ob


def _os(r, k, p, s):
    r.m.add_circle(p, 4 * s, dxfattribs={"layer": "A-OSIE", "linetype": "Continuous", "lineweight": 25})
    r.tekst(str(k), p, 3.2, s, "MC", "A-OSIE", gr=True)


def uwagi(r, x, y, w, teksty, h=1.9, tytul="UWAGI", odst=.7):
    if tytul:
        r.pt(tytul, x, y - 3, 2.5, gr=True)
        y -= 5
    for t in teksty:
        y = r.pakapit(t, x, y, w, h) - odst
    return y


def cm(v, n=1):
    return f"{v / 10:.{n}f}".rstrip("0").rstrip(".").replace(".", ",") if n else f"{v / 10:.0f}"


def rodzaj_modelu(k):
    """Jawne rozróżnienie: model rzeczywistego produktu / model zastępczy (z metadanych biblioteki)."""
    if k["wer"] == "projekt" or k["producent"] == "na wymiar":
        return "na wymiar wg projektu"
    if "referencja" in str(k["model"]) or "referencja" in k["nazwa"]:
        return f"ZASTĘPCZY — wymiary {k['producent']} {k['model']}".replace(" (referencja)", "")
    if k["wer"] == "referencyjne":
        return "ZASTĘPCZY — gabaryt typowy, model do wyboru" if "posiadan" not in str(k["model"]) else "ZASTĘPCZY — sprzęt inwestora, zmierzyć"
    return f"PRODUKT — {k['producent']} {k['model']}" + (" (wymiary z oferty handlowej)" if k["wer"] == "handlowe" else "")


# ================================================================= K-01 rzut funkcjonalny
STREFY = [  # (znak, kolor, nazwa, co tu jest, punkty na rzucie)
    ("Z", (96, 125, 139), "Zapasy i chłodzenie", "lodówka Haier FD70 • drzwi ukryte D4 do spiżarni 1.13 • szuflady KC-3 na zapas dzienny", [(4261, -9280), (5120, -9290)]),
    ("M", (38, 120, 178), "Mycie i odpady", "zlew ETAGON 700 pod oknem O1 • zmywarka po północnej stronie • segregacja 30 + 19 + 16 l pod zlewem • filtr RO w KA-6", [(3080, -10700), (3080, -10270)]),
    ("P", (84, 130, 53), "Przygotowanie", "blat 64 cm między zlewem a płytą, światło dzienne z O1 • blat półwyspu 243 × 100 • noże i miski w KA-3", [(2830, -11650), (4800, -11950)]),
    ("G", (200, 80, 40), "Gotowanie", "indukcja 60 + okap Ø150 na zewnątrz • garnki w KA-1 i KA-2 • piekarnik na wysokości oczu w słupku KB-1", [(3140, -12270), (3561, -9300)]),
    ("K", (130, 84, 50), "Kącik kawowy", "ekspres Solis w podświetlonej niszy • czajnik obok • kubki i kawa w szafce KK-1", [(3060, -9560)]),
    ("W", (150, 90, 150), "Wydawanie i śniadania", "półwysep z 3 hokerami (65 cm na osobę) • talerze i sztućce w KC-1, 2 m od zmywarki", [(5330, -11250)]),
    ("X", (120, 120, 120), "Ekspozycja", "witryna 100 × 35 ze szkłem, światło Ku5", [(5058, -13005)]),
    ("N", (90, 90, 60), "Miejsce psa", "miski poza ciągiem roboczym, pod panelem PN4", [(5980, -9010)]),
]


def k01(m):
    r = ark("K-01", "Rzut funkcjonalny kuchni 1.11 — widok z góry", "Wizualizacja modelu BIM w rzucie ortogonalnym (Blender Cycles), cięcie na +2,25; wykończenia E3: dąb F2, fronty F1, konglomerat B1, gres P1", BR, "1:20", m)
    obr = S.WYJ["viz"] / "K7_rzut_z_gory.png"
    if not obr.exists():
        obr = S.WYJ["rob"] / "podglad" / "R07.png"
    q = json.loads(obr.with_suffix(".json").read_text(encoding="utf-8"))
    x0, y0, s = 24, 96, 20
    W, H = q["szer_mm"] / s, q["wys_mm"] / s
    r.obraz(obr, x0, y0, W, H)
    r.p.add_lwpolyline([(x0, y0), (x0 + W, y0), (x0 + W, y0 + H), (x0, y0 + H)], close=True, dxfattribs={"layer": "X-RAMKA", "lineweight": 25})
    P = lambda a: (x0 + (a[0] - q["srodek"][0]) / s + W / 2, y0 + (a[1] - q["srodek"][1]) / s + H / 2)

    def znak(t, rgb, p, R_=3.6, h=3.2):
        g = Point(p).buffer(R_, 24)
        h_ = r.p.add_hatch(dxfattribs={"layer": "W-NUMER"})
        h_.set_solid_fill(rgb=rgb)
        h_.paths.add_polyline_path(list(g.exterior.coords)[:-1], is_closed=True)
        c = r.p.add_circle(p, R_, dxfattribs={"layer": "W-NUMER", "lineweight": 35})
        c.rgb = (255, 255, 255)
        e = r.pt(t, p[0], p[1], h, "MC", gr=True)
        e.rgb = (255, 255, 255)
    # droga od zakupów do stołu
    dr = [(5120, -8900), (5120, -9900), (3560, -10200), (3560, -12250), (4330, -12450)]
    r.p.add_lwpolyline([P(a) for a in dr[:4]], dxfattribs={"layer": "X-PRZEKROJ", "lineweight": 50, "linetype": "KRESKOWA"}).rgb = (60, 60, 60)
    for a, b in ((dr[2], dr[3]),):
        e, f = P(a), P(b)
        g = [(f[0], f[1]), (f[0] - 1.6, f[1] + 4), (f[0] + 1.6, f[1] + 4)]
        h_ = r.p.add_hatch(dxfattribs={"layer": "X-PRZEKROJ"})
        h_.set_solid_fill(rgb=(60, 60, 60))
        h_.paths.add_polyline_path(g, is_closed=True)

    for t, rgb, _n, _o, pk in STREFY:
        for p in pk:
            znak(t, rgb, P(p))

    def napis(t, p, h=2.2, gr=False):
        from .cad import szer
        w = szer(t, h, gr) / 2 + 1.2
        hh = r.p.add_hatch(dxfattribs={"layer": "W-WYPELNIENIE"})
        hh.set_solid_fill(rgb=(255, 255, 255))
        hh.paths.add_polyline_path([(p[0] - w, p[1] - h * .95), (p[0] + w, p[1] - h * .95), (p[0] + w, p[1] + h * .95), (p[0] - w, p[1] + h * .95)], is_closed=True)
        r.pt(t, p[0], p[1], h, "MC", gr=gr)
    for t, p, g in (("1.11 KUCHNIA", (4020, -10560), True), ("1.10 JADALNIA", (8300, -10050), True), ("1.13 SPIŻARNIA", (4960, -8330), True), ("schody na poddasze", (7900, -9080), False), ("taras", (7200, -13690), False), ("O1 170 × 137", (2330, -11950), False), ("O7", (3840, -13600), False), ("O6", (7700, -13560), False)):
        napis(t, P(p), 2.4 if g else 2.0, g)

    def wym(a, b, t, kier="x", od=0):
        """Wymiar na obrazie (papier): linia z kreskami i liczbą na białym tle."""
        a, b = P(a), P(b)
        ln = r.p.add_line(a, b, dxfattribs={"layer": "X-WYMIARY", "lineweight": 18})
        for c in (a, b):
            r.p.add_line((c[0] - 1, c[1] - 1), (c[0] + 1, c[1] + 1), dxfattribs={"layer": "X-WYMIARY", "lineweight": 35})
        napis(t, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), 2.0)
    b = lambda i: m.el(i).ob.obrys("z").bounds
    wym((b("B-KA")[2], -12750), (b("B-KC")[0], -12750), num(b("B-KC")[0] - b("B-KA")[2]))
    wym((5400, b("B-KC")[3]), (5400, -9615), num(-9615 - b("B-KC")[3]))
    wym((b("K-HOKER3")[2], -12900), (b("J-STOL")[0], -12900), num(b("J-STOL")[0] - b("K-HOKER3")[2]))
    wym((4420, b("B-KC")[1]), (4420, b("B-KC")[3]), num(b("B-KC")[3] - b("B-KC")[1]))
    # kolumna prawa
    x = x0 + W + 8
    w = 584 - x
    y = 376
    r.pt("STREFY", x, y - 3, 2.8, gr=True)
    y -= 9
    for t, rgb, n, o, _p in STREFY:
        znak(t, rgb, (x + 4, y - 3), 3.2, 2.8)
        r.pt(n, x + 10, y - 3.2, 2.4, gr=True)
        y = r.pakapit(o, x + 10, y - 5.2, w - 10, 1.9) - 2.6
    y -= 2
    r.pt("DROGA: zakupy → spiżarnia → lodówka → zlew → blat → płyta", x, y - 2, 1.9, gr=True)
    y = r.pakapit("Linia przerywana. Brudne naczynia wracają ze stołu wzdłuż płn. końca półwyspu do zmywarki — bez krzyżowania z osobą gotującą.", x, y - 4, w, 1.9) - 3
    from . import warianty
    q_ = warianty.miary(m)
    wi = [["Blat między zlewem a płytą", f"{q_['blat_zp']:.0f} cm"], ["Blat płn. (zlew – kącik)", f"{q_['blat_pln']:.0f} cm"], ["Trójkąt roboczy", f"{q_['trojkat']:.1f} m".replace(".", ",")], ["Szuflady", f"{q_['szuflady']} szt. • " + f"{q_['dno']:.1f} m² dna".replace(".", ",")], ["Przejście robocze", f"{q_['przejscie']:.0f} cm"]]
    y = r.tabela(x, y, [("W liczbach", w * .55), ("z modelu", w * .45)], wi, 1.9, .9)
    per = next((q for q in (S.WYJ["viz"] / "K1_od_jadalni.png", S.WYJ["rob"] / "podglad" / "R01.png") if q.exists()), None)
    if per:
        r.obraz(per, x, y - 5 - w / 1.6, w, w / 1.6)
    r.polnoc(36, 74, 6)
    r.podzialka(56, 72, 20, 4)
    uwagi(r, 24, 60, 358, ["1. Położenia, wymiary i materiały pochodzą z modelu nadrzędnego (Srodowisko/dane). Wymiary w cm; pełne wymiarowanie — K-02.",
                           "2. Jasnobrązowe pola bez usłojenia to wysoka zabudowa przecięta płaszczyzną +2,25 (słupek, nadstawka lodówki, kącik, witryna).",
                           "3. Czajnik, owoce, zioła i naczynia to aranżacja; lodówka, zlew, bateria, ekspres — bryły wg wymiarów producenta; piekarnik, płyta, okap, zmywarka, hokery — modele zastępcze (K-14)."], 1.9, tytul=None)
    return r


# ================================================================= K-02 rzut techniczny
def k02(m):
    s = 25
    r = ark("K-02", "Rzut techniczny kuchni 1.11", "Cięcie na +1,10; wymiary w cm w świetle wykończenia; współrzędne i osie wg PB / PW K; przed produkcją zabudów — pomiar z natury", BR, "1:25", m)
    plan(r, m, s, bez=("DEK-OWOCE", "DEK-KUBKI"))
    W = r.wymiary
    # zewnętrzne
    W([-13185, -11820, -10120, -9455, -8975], 1950, s, "y", 2160)
    W([-13690, -13440, -13200, -10120, -9440, -8840, -7015], 1700, s, "y", 2160)
    W([2180, 2380, 2620, 3340, 4340, 5820], -13950, s, "x", -13700, strona=-1)
    # wewnętrzne: moduły, przejścia
    W([-13185, -13170, -12570, -11970, -11370, -10570, -9970, -9635, -9615], 3440, s, "y", 3261, strona=-1)
    W([3261, 3861, 4661, 4720, 5520, 5540], -9760, s, "x", -9615, strona=-1)
    W([2635, 2783, 3261], -9560, s, "x", -9455, strona=-1)
    W([2635, 3261, 4558, 5558, 6045, 6950], -11400, s, "x")
    W([-13185, -12830, -10755, -9615, -8975], 4400, s, "y", strona=1)
    W([-13185, -12450, -11800, -11150, -10755], 6330, s, "y", 6045, strona=-1)
    # numery pozycji
    num_poz = {"KA-1": (3110, -12860), "K-PLYTA": (2760, -12270), "KA-3": (3110, -11640), "K-ZLEW": (3150, -10970), "KA-5": (3120, -10270), "KA-6": (3120, -9800), "KB-1": (3561, -9430), "K-LOD": (4261, -9300), "KB-4": (5290, -9330),
               "KC-1": (4750, -11180), "KC-2": (4750, -11980), "KW-1": (5058, -13005), "K-HOKER1": (5880, -11150), "K-HOKER2": (5880, -11800), "K-HOKER3": (5880, -12450), "K-MISKI": (5980, -9300), "KK-1": (3150, -9300)}
    nrs = {"K-LOD": "15", "KC-1": "20", "KC-2": "20"}
    for i, p in num_poz.items():
        r.numer(nrs.get(i, m.el(i).nr), p, s, 2.4, 2.0)
    for t, p, k in (("A", (3800, -11750), 180), ("B", (4650, -10250), 90), ("C", (3900, -12250), 270), ("D", (4130, -11750), 0), ("E", (6560, -11480), 180)):
        r.znak_widoku(t, p, k, s, 3.0)
    for t, a, b, k in (("1", (2080, -11110), (3560, -11110), 90), ("2", (2080, -12270), (3560, -12270), 90), ("6", (4380, -12120), (6500, -12120), 90)):
        r.znak_przekroju(t, a, b, k, s)
    r.znak_przekroju("3", (3440, -9950), (3440, -8750), 180, s)
    r.znak_przekroju("4", (4140, -9950), (4140, -8750), 180, s)
    r.znak_przekroju("7", (5010, -9950), (5010, -8500), 180, s)
    r.znak_przekroju("5", (2960, -10000), (2960, -8750), 180, s)
    for t, p, kk in ((["O1 FIX 170 × 137", "parapet = blat +0,91"], (2300, -11500), [180]), (["O7 100 × 230", "zawias wsch. (P-29)"], (3900, -13560), [270, 250, 290]), (["O6 HS 300 × 230"], (6400, -13560), [270]),
                     (["T-0.2 żelbet 24 × 60", "wystaje 14,8 cm (P-25)"], (2600, -8900), [110, 115, 120, 125, 105]), (["D4 80 × 220", "do spiżarni"], (5000, -8700), [90, 70, 45])):
        r.opis(t, p, s, 1.8, "X-OPISY", 7, None, kier=kk, tlo=True, maxr=60)
    r.polnoc(36, 66, 5)
    r.podzialka(56, 62, 25, 3)
    # tabela modułów
    wi = []
    for c in ("KA", "KB", "KC", "KW", "KK"):
        for q in m.zb["ciagi"][c]["moduly"]:
            nr = {"KC": "20"}.get(c, q.get("nr", "—"))
            z = {"KB": "0–278", "KW": "91–278", "KK": "156–278"}.get(c, "10–89")
            wi.append([nr, q["id"], cm(q["szer"]), z, q["opis"]])
    y = r.tabela(X0, 384, [("Nr", 9), ("Moduł", 14), ("Szer.", 12), ("z [cm]", 17), ("Opis", 118)], wi, 2.0, .8, "MODUŁY ZABUDOWY")
    ym = y
    wi = [["15" if i == "K-LOD" else e.nr or "—", e.meta["kat"]["nazwa"], " × ".join(cm(v) for v in e.meta["kat"]["wym"]), rodzaj_modelu(e.meta["kat"])]
          for i in ("K-PLYTA", "K-ZLEW", "K-BATERIA", "K-ZMYW", "K-OKAP", "K-FILTR", "K-SORT", "K-HOKER1", "K-PIEK", "K-LOD", "K-EKSPRES", "K-MISKI") for e in [m.el(i)]]
    y = r.tabela(X0 + 176, 384, [("Nr", 9), ("Urządzenie / mebel", 48), ("S × G × W [cm]", 30), ("Model 3D", PRAWA - 176 - 87)], wi, 1.8, .6, "URZĄDZENIA I MEBLE RUCHOME")
    # rzut górnej zabudowy (+2,00) w 1:50
    s2, D = 50, (20000, 0)
    mv = lambda g: affinity.translate(g, *D)
    O2 = box(2100, -13900, 6700, -8300)
    r.wypelnij(mv(m.obrys_scian(2000).intersection(O2)), (205, 205, 205))
    r.linie(mv(m.obrys_scian(2000).intersection(O2).boundary.difference(O2.boundary.buffer(2))), "A-SCIANA-PRZEKROJ", lineweight=35)
    for b_ in ("B-KA", "B-KC"):
        r.linie(mv(m.el(b_).ob.obrys("z").boundary), "A-NAD")
    for i in ("KB-1", "KB-2", "KB-3", "KB-5", "KK-1", "KK-P1", "KW-1", "K-OKAP"):
        g = unary_union([c.sylwetka("z") for c in m.el(i).czesci if c.V[:, 2].max() > 1990]).envelope
        r.wypelnij(mv(g), (232, 214, 190) if i != "K-OKAP" else (214, 218, 220))
        r.linie(mv(g.boundary), "W-ZABUDOWA")
        if i in ("KB-1", "KB-2", "KK-1", "KW-1"):
            a, b, c, d = mv(g).bounds
            r.linia((a, b), (c, d), "W-ZABUDOWA", lineweight=13)
            r.linia((a, d), (c, b), "W-ZABUDOWA", lineweight=13)
    for o in m.inst["oprawy"]:
        if o["pom"] == "1.11":
            R.sym_oprawa(r, {**o, "xy": [o["xy"][0] + D[0], o["xy"][1]]}, s2)
    for t, p, kk in (("KK-1", (3030, -9235), [0]), ("KB-1", (3561, -9300), [270]), ("KB-2", (4261, -9300), [270]), ("KW-1 witryna", (4620, -12950), [135, 150, 120]), ("okap 60 × 48", (2870, -12270), [0])):
        r.opis([t], (p[0] + D[0], p[1]), s2, 1.8, "X-OPISY", 6, None, kier=kk)
    b_ = m.el("KK-1").ob.obrys("z").bounds
    r.wymiary([D[0] + v for v in (2635, 2803, 3261, 3861, 4661, 5540)], -8560, s2, "x", -8960)
    r.wymiary([-13185, -12830, -9475, -8975], D[0] + 6250, s2, "y", D[0] + 5600, strona=-1)
    yr = min(y, ym) - 12
    h2 = min(112, yr - 72)
    r.pt("Rzut górnej zabudowy, cięcie +2,00   1:50", X0, yr + 2, 2.5, gr=True)
    r.rzutnia(X0, yr - 112, 92, 112, (D[0] + 4400, -11100), s2)
    y = yr + 7
    # materiały i uwagi po lewej stronie tabelki
    uwagi(r, X0 + 100, y - 4, PRAWA - 100, ["1. Płyty P1 gres 120 × 60 mijankowo; oś podłużna płyt wzdłuż x; start wg dane/architektura.yaml. Kreskowanie: ukośne — silikat 24, krzyżowe — EPS, podwójne — żelbet (trzpienie PW K).",
                                "2. Blat B-KA ma wycięcie 14,8 × 48 na trzpień T-0.2; jeżeli konstruktor pozwoli cofnąć trzpień do 1.14, blat i szafka KK-1 zyskują 14,8 cm.",
                                "3. A…E — rozwinięcia K-04, K-05; 1…7 — przekroje K-06.",
                                "4. Okno O1 i zmywarka: obowiązuje E5 rev. B — O1 FIX 170 × 137 w osi zlewu (y −10,97), zmywarka po północnej stronie zlewu. Wcześniejszy szkic (zmywarka między zlewem a płytą) nieaktualny."], 2.0)
    return r


# ================================================================= K-03 ergonomia
def k03(m):
    s = 25
    r = ark("K-03", "Rzut ergonomiczny — strefy użytkowania i otwierania", "Każdy front, szuflada i drzwi w pełnym otwarciu (wysuw 50 cm, drzwi 90°); wolne przejścia i trójkąt roboczy obliczone z modelu", BR, "1:25", m)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=("DEK-",), pom=(6380, -10050))
    K = kinematyka.sprawdz(m)
    kol = {"szuflada": (196, 220, 240), "drzwi": (250, 224, 190), "klapa": (222, 236, 208)}
    lin = {"szuflada": (40, 100, 160), "drzwi": (200, 110, 20), "klapa": (70, 130, 50)}
    by = {}
    for w in K:
        by.setdefault((w["id"], w["ruch"]), []).append(w["obrys"])
    meb = unary_union([Polygon(q.exterior) for i in ("B-KA", "B-KC", "KB-1", "KB-2", "KB-3", "KB-5", "KW-1") for g in [m.el(i).ob.obrys("z")] for q in getattr(g, "geoms", [g])])
    for (i, ru), g in by.items():
        if i.startswith(("KW", "KK")) or i == "KB-1" and ru == "klapa" or i == "KB-2":
            continue
        g = unary_union([q.envelope if ru != "drzwi" else q for q in g]).buffer(2).buffer(-2).difference(meb)
        if i == "KB-4":                                                       # drzwi ukryte — skrzydło + łuk
            continue
        if ru == "drzwi":
            g = unary_union(g)
        for q in getattr(g, "geoms", [g]):
            if q.area > 4000:
                r.wypelnij(q, kol[ru])
                x = r.m.add_lwpolyline(list(q.exterior.coords)[:-1], close=True, dxfattribs={"layer": "K-STREFA", "lineweight": 25, "linetype": "Continuous"})
                x.rgb = lin[ru]
    # łuki drzwi lodówki i KA-6
    xl, yl = m.el("K-LOD").xyz[:2]
    for sx, a0, a1 in ((-1, 270, 360), (1, 180, 270)):
        e = r.m.add_arc((xl + sx * 350, yl - 640), 350, a0, a1, dxfattribs={"layer": "A-OTWIERANIE"})
        e.rgb = lin["drzwi"]
    # trójkąt roboczy
    from .warianty import stanowisko
    pk = [stanowisko(m, i) for i in ("K-LOD", "K-ZLEW", "K-PLYTA")]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        e = r.linia(pk[a], pk[b], "K-KOLIZJA", lineweight=35, linetype="KRESKOWA")
        d = math.dist(pk[a], pk[b])
        r.tekst(f"{d / 1000:.2f} m".replace(".", ","), ((pk[a][0] + pk[b][0]) / 2, (pk[a][1] + pk[b][1]) / 2), 2.0, s, "MC", "K-KOLIZJA", gr=True, tlo=True)
    for p in pk:
        r.wypelnij(Point(p).buffer(1.1 * s), (220, 0, 0), w="K-KOLIZJA")
    # szerokości miejsc przy hokerach i wolne przejścia po otwarciu
    b = lambda i: m.el(i).ob.obrys("z").bounds
    W = r.wymiary
    W([3261, 3703, 4558], -12870, s, "x")
    W([4558, 4116, 3261], -11180, s, "x")
    W([3261, 3956, 4558], -10470, s, "x")
    yk = min(w["obrys"].bounds[1] for w in K if w["id"] == "K-LOD" and w["ruch"] == "szuflada")
    W([b("B-KC")[3], yk, b("K-LOD")[1]], 4470, s, "y")
    W([b("B-KC")[3], -9615], 5800, s, "y", 5558, strona=-1)
    W([b("K-HOKER2")[2], b("J-STOL")[0]], -13020, s, "x")
    W([-12450, -11800, -11150], 6230, s, "y", 5900, strona=-1)
    for t, p in (("Z", (4261, -9330)), ("M", (2900, -10700)), ("P", (2900, -11670)), ("G", (2780, -12270)), ("K", (2900, -9650)), ("W", (5300, -11450))):
        n = next(q for q in STREFY if q[0] == t)
        r.wypelnij(Point(p).buffer(2.9 * s), n[1], w="W-NUMER")
        e = r.tekst(t, p, 2.6, s, "MC", "W-NUMER", gr=True)
        e.rgb = (255, 255, 255)
    r.polnoc(36, 66, 5)
    r.podzialka(56, 62, 25, 3)
    # legenda barw
    yy = 50
    for t, ru in (("szuflady i fronty wysuwne — pełny wysuw 50 cm", "szuflada"), ("drzwi — 90° (lodówka 100°)", "drzwi"), ("klapy w dół: zmywarka, piekarnik", "klapa")):
        h = r.p.add_hatch(dxfattribs={"layer": "W-WYPELNIENIE"})
        h.set_solid_fill(rgb=kol[ru])
        h.paths.add_polyline_path([(24, yy - 3), (31, yy - 3), (31, yy), (24, yy)], is_closed=True)
        e = r.p.add_lwpolyline([(24, yy - 3), (31, yy - 3), (31, yy), (24, yy)], close=True, dxfattribs={"layer": "K-STREFA", "linetype": "Continuous"})
        e.rgb = lin[ru]
        r.pt(t, 34, yy - 2.6, 1.9)
        yy -= 5.5
    r.pt("trójkąt roboczy między miejscami, w których się stoi (0,8 m przed urządzeniem); litery — strefy jak na K-01", 34, yy - 2.6, 1.9)
    r.p.add_line((24, yy - 1.6), (31, yy - 1.6), dxfattribs={"layer": "K-KOLIZJA", "linetype": "KRESKOWA", "lineweight": 35})
    # tabela: ruchy
    wi, wid = [], set()
    nz = {"szuflada": "wysuw", "drzwi": "drzwi", "klapa": "klapa"}
    for w in K:
        k = (w["id"], w["ruch"])
        if k in wid:
            continue
        wid.add(k)
        gr = [q for q in K if (q["id"], q["ruch"]) == k]
        ko = {a for q in gr for a in q["kolizje"]}
        pr = min([q["przejscie"] for q in gr if q["przejscie"] is not None], default=None)
        oc = "—" if pr is None else ("stoi 1 os., przejście wolne" if pr >= 80 else "użytkownik stoi z boku" if pr >= 60 else "!")
        wi.append([w["id"], f"{nz[w['ruch']]} × {len(gr)}", w["opis"].split("—")[0].split(":")[0].strip()[:44], "brak" if not ko else ", ".join(sorted(ko)), "—" if pr is None else f"{pr:.0f} cm do {next(q['do'] for q in gr if q['do'])}", oc])
    y = r.tabela(X0, 384, [("Element", 16), ("Ruch", 22), ("Opis", 84), ("Kolizje", 18), ("Wolne po otwarciu", 52), ("Ocena", PRAWA - 192)], wi, 1.9, .6, "SYMULACJA OTWIERANIA (4 położenia każdego frontu)")
    from . import kontrola
    kk = kontrola.Kontrola(m)
    kk.ergonomia()
    ok = {"OK": "zalecane", "UWAGA": "w minimum", "BŁĄD": "za mało"}
    wyb = [q for q in kk.wyn if any(t in q["id"] for t in ("półwysep", "hokery", "zlew", "płyty", "ekspres", "lodówk", "Okap", "półwyspu"))]
    y = r.tabela(X0, y - 3, [("Odległość", 92), ("Jest", 22), ("Wymóg", 46), ("Ocena", 24), ("Źródło", PRAWA - 184)], [[q["id"], q["wartosc"], q["wymog"], ok[q["wynik"]], q["zrodlo"]] for q in wyb], 1.9, .6, "ODLEGŁOŚCI")
    # strefy zasięgu na widoku B (1:25)
    D = (20000, 0)
    w = R.Widok(m, (2635, -8975), 0, 2905, 760, z=(0, 2800))
    w.rysuj(r, D, s, bez=("K-MISKI", "PN4", "KL25", "TS10"), kolory=False, war=lambda c: "A-STOLARKA")
    for z0, z1, rgb, t in ((0, 600, (252, 236, 214), "0–60 schylanie: ciężkie i rzadziej używane"), (600, 1500, (214, 234, 208), "60–150 bez wysiłku: codzienne"), (1500, 2000, (252, 244, 204), "150–200 w zasięgu ręki"), (2000, 2800, (238, 226, 230), "> 200 ze stopniem: sezonowe")):
        r.wypelnij(box(D[0] - 260, z0, D[0] - 60, z1), rgb)
        r.linia((D[0] - 260, z1), (D[0] + 2905, z1), "K-STREFA")
        r.tekst(t, (D[0] + 3000, (z0 + z1) / 2), 1.9, s, "ML")
    r.linia((D[0] - 260, 0), (D[0] + 2905, 0), "A-SCIANA-PRZEKROJ")
    r.wymiary([0, 600, 910, 1500, 2000, 2800], D[0] - 420, s, "y", D[0] - 260)
    yr = y - 9
    r.pt("Zasięg i wysokości — widok B   1:25", X0, yr, 2.5, gr=True)
    r.rzutnia(X0, yr - 4 - 118, 196, 118, (D[0] + 1890, 1380), s)
    uwagi(r, X0 + 202, yr + 3, PRAWA - 202, ["1. Przejście 130 cm wystarcza, żeby dwie osoby minęły się przy zamkniętych frontach; przy otwartej zmywarce zostaje 60 cm — obchodzi się półwysep od północy.",
                                "2. Szuflad KA i KC naprzeciw siebie nie wysuwa się jednocześnie (41 cm luzu) — wynika z szerokości pomieszczenia.",
                                "3. Blat +91 cm: właściwy przy wzroście 170–185 cm (łokieć minus 10–15 cm). Wzrost użytkowników — do potwierdzenia.",
                                "4. Piekarnik: dno komory ok. +1,00; wyjmowanie blachy na wysokości łokcia, odkładanie na blat KA-6 lub półwysep.",
                                "5. Strefy sięgania — wytyczne ergonomiczne, nie przepis."], 1.9)
    return r


# ================================================================= K-04, K-05 rozwinięcia
def k04(m):
    s = 20
    r = ark("K-04", "Rozwinięcia A i B — ciąg roboczy, kącik kawowy, zabudowa wysoka", "Widoki z modelu 3D; fugi 3 mm; linie przerywane — otwieranie (wierzchołek przy zawiasach); punkty: oś puszki od posadzki gotowej; wymiary w cm", BR, "1:20", m)
    _rozw(r, m, "A", (0, 0), s, dol=[0, 15, 615, 1215, 1815, 2615, 3215, 3550, 3570, 3730, 4210], gora=[[0, 1365, 3065, 4210]], piony=[[0, 100, 411, 722, 890, 910, 1560, 2280, 2800]],
          rzedne=[(0, ""), (910, "blat"), (1560, "Ś7, okap"), (2280, "O1"), (2800, "strop")],
          numery=[("01", (315, 260)), ("02", (915, 260)), ("03", (1515, 260)), ("04", (2300, 640)), ("05", (2915, 500)), ("06", (3390, 330)), ("07", (915, 1950)), ("24", (3970, 1900))])
    T = (5650, 0)
    _rozw(r, m, "B", T, s, dol=[0, 168, 623, 626, 1226, 2026, 2085, 2885, 2905, 3820], piony=[[0, 100, 495, 893, 1488, 2200, 2780, 2800], [0, 910, 1560, 2800]],
          rzedne=[(0, ""), (910, "blat"), (1560, "spód KK-1"), (2000, "nadstawka"), (2200, "podział"), (2780, "wierzch")],
          numery=[("13", (760, 700)), ("13", (1100, 1840)), ("14", (926, 1020)), ("15", (1626, 700)), ("16", (1626, 2560)), ("17", (2485, 1500)), ("24", (400, 2350))])
    r.rzutnia(22, 186, 560, 200, (4950, 1170), s)
    # A′: korpusy bez frontów
    T = (0, -3600)
    zm = {}
    for e in m.elementy:                                                      # części wewnętrzne pokazywane tylko na tym widoku
        if e.meta.get("ciag") == "KA" or e.id in ("K-FILTR", "K-SORT", "K-SYFON"):
            for q in e.czesci:
                zm[id(q)] = (q, q.widok)
                q.widok = True
    w = R.Widok(m, (2640, -13185), 90, 4200, 760, z=(0, 915))
    org = w.zbierz
    w.zbierz = lambda bez=(), tylko=None: [q for q in org(bez, tylko) if q.nazwa != "front" and "uchwyt krawędziowy" not in q.nazwa and (q.el.grupa in ("zabudowa", "instalacja") and not q.el.id.startswith("KB") or q.el.id in ("K-FILTR", "K-SORT", "K-SYFON", "K-ZMYW", "K-ZLEW", "K-PLYTA"))]
    w.rysuj(r, T, s)
    for q, v in zm.values():
        q.widok = v
    r.linia((T[0] - 60, T[1]), (T[0] + 4260, T[1]), "A-SCIANA-PRZEKROJ", lineweight=70)
    r.tekst("A′  Ciąg roboczy bez frontów   1:20", (T[0], T[1] + 1000), 3.0, s, "L", gr=True)
    r.wymiary([T[0] + v for v in (0, 15, 615, 1215, 1815, 2615, 3215, 3712, 4150)], T[1] - 7 * s, s, "x", T[1] - 10)
    r.wymiary([T[1] + v for v in (0, 100, 890, 910)], T[0] - 7 * s, s, "y", T[0] - 10)
    for q, yy, t in (((300, 250), 0, "01"), ((915, 250), 0, "02"), ((1515, 250), 0, "03")):
        r.numer(t, (T[0] + q[0], T[1] + q[1]), s, 2.4, 2.0)
    for q, xx, t in (((2000, 260), 1700, "sortownik 30 + 19 + 16 l"), ((2290, 590), 2350, "syfon płaski"), ((2915, 500), 2830, "zmywarka"), ((3380, 330), 3250, "filtr RO"), ((3950, 450), 3800, "schowek za słupkiem")):
        r.linia((T[0] + q[0], T[1] + q[1]), (T[0] + xx + 100, T[1] - 11 * s - 20), "X-OPISY", lineweight=9)
        r.tekst(t, (T[0] + xx + 100, T[1] - 13.2 * s), 1.8, s, "MC", "X-OPISY")
    r.rzutnia(22, 92, 250, 86, (2060, -3600 + 350), s)
    uwagi(r, 24, 84, 360, ["1. Numery pozycji jak na K-02. Uchwyty U1 — profil aluminiowy szampan na górnej krawędzi frontów F1; drzwi i klapy F2 na tip-on, szuflady słupka z uchwytem U1.",
                           "2. Fronty F2: usłojenie pionowe, ciągłe przez nadstawki i fronty jednego pionu — arkusze okleiny dobrać kolejno.",
                           "3. Punkty w szafkach i za urządzeniami pokazano jako widoczne. Otwór O1 w świetle muru 170 cm (tynk ościeży 1,5 cm).",
                           "4. Nawiew kompensacyjny KN-1.11 Ø160 — koło nad blatem, oś h 245 (P-33). Za korpusami 2,5 cm na przewody."], 2.0)
    _legenda(r, 290, 182, m, ("01", "02", "03", "04", "05", "06", "07", "13", "14", "15", "16", "17", "24"), 294)
    return r


def _legenda(r, x, y, m, nry, w):
    wid, wi = set(), []
    for e in m.elementy:
        if e.pom == "1.11" and e.nr in nry and e.nr not in wid and e.grupa in ("zabudowa", "wyposazenie"):
            wid.add(e.nr)
            c = m.ciagi.get(e.meta.get("ciag"))
            wi.append([e.nr if e.nr != "23" else "20", e.nazwa, c.c["front"] if c else e.meta["kat"]["model"]])
    wi.sort()
    y = r.tabela(x, y, [("Nr", 8), ("Element", w - 100), ("Front / model", 92)], wi, 2.0, .55, "POZYCJE")
    mt = [[k, m.mat[k]["nazwa"], m.mat[k]["ncs"]] for k in ("F1", "F2", "B1", "Ś7", "Ś1", "U1" if "U1" in m.mat else "ALU")]
    y = r.tabela(x, y - 3, [("Kod", 10), ("Wykończenie", w - 102), ("Kolor / wzór", 92)], mt, 2.0, .55, None)
    return y


def k05(m):
    s = 20
    r = ark("K-05", "Rozwinięcia C, D, E — ściana południowa i półwysep", "Widoki z modelu 3D; hokery i stół pominięte na widoku C; linie przerywane — otwieranie; wymiary w cm", BR, "1:20", m)
    _rozw(r, m, "C", (0, 0), s, dol=[0, 897, 1897, 2115, 3115, 3194, 3820], piony=[[0, 100, 910, 2300, 2780, 2800]], rzedne=[(0, ""), (910, "blat"), (2300, "nadproże O7"), (2780, "witryna")], numery=[("19", (1170, 1900)), ("01", (3560, 500))])
    T = (5350, 0)
    _rozw(r, m, "D", T, s, dol=[0, 180, 980, 1780, 2230, 2580], piony=[[0, 100, 411, 722, 890, 910, 1710, 2780]], rzedne=[(0, ""), (910, "blat"), (1710, "spód Ku2"), (2780, "")], numery=[("20", (580, 260)), ("20", (1380, 260)), ("20", (2180, 260)), ("19", (2400, 1900))])
    r.rzutnia(22, 199, 480, 189, (4150, 1290), s)
    T = (0, -7000)
    _rozw(r, m, "E", T, s, lancuch_pkt=False, dol=[0, 355, 485, 735, 1385, 2035, 2430, 2585], piony=[[0, 650, 890, 910, 2780]], rzedne=[(0, ""), (650, "siedzisko"), (910, "blat"), (2780, "witryna")], numery=[("10", (735, 520)), ("10", (1385, 520)), ("10", (2035, 520)), ("19", (180, 1900))])
    r.rzutnia(22, 11, 214, 187, (1480, -7000 + 1290), s)
    y = _legenda(r, 244, 186, m, ("01", "10", "19", "23"), 340)
    uwagi(r, 244, y - 3, 340, ["1. Blat półwyspu wysunięty 38 cm nad panel tylny — miejsce na kolana (zalecane ≥ 30 cm); odległość siedzisko – blat 26 cm.",
                               "2. Witryna stoi na blacie; drzwi 2 × 50 otwierają się nad blatem, nie blokują przejścia.",
                               "3. GN25 na panelu tylnym: przewód w rurze pod posadzką do KC-3 — ułożyć przed wylewką.",
                               "4. Trzecia szuflada KC-3 pod witryną jest w pełni dostępna: witryna stoi 35 cm w głąb blatu od ściany, front KC-3 otwiera się do przejścia."], 2.0)
    return r


# ================================================================= K-06 przekroje
def przekroj_k(r, m, T, s, p0, rot, L, z, gl, bez=(), wylacz_tlo=()):
    """Przekrój przez zabudowę z widokiem w głąb `gl`: kreskowanie wg materiałów, żelbet trzpieni i stropu osobno."""
    w = R.Widok(m, p0, rot, L, 0, z=z, za=gl)
    org = w.zbierz

    def zb(bez_=(), tylko=None):
        out = []
        for c in org(bez_, tylko):
            if c.el is None or c.V[:, 1].max() <= 1 or c.el.id.startswith(tuple(wylacz_tlo) or ("~",)):
                continue
            c.V = c.V.copy()
            c.V[:, 1] = np.maximum(c.V[:, 1], 0)
            c._sil = {}
            out.append(c)
        return out
    w.zbierz = zb
    r.wypelnij(affinity.translate(box(0, 0, L, min(z[1], 2800)), *T), (250, 249, 246))
    w.rysuj(r, T, s, bez=bez, uprosc=1)
    okno = box(0, z[0], L, z[1])
    u = np.array([np.cos(np.radians(rot)), np.sin(np.radians(rot))])
    lin = LineString([tuple(p0), (p0[0] + u[0] * L, p0[1] + u[1] * L)])
    odc = lambda g: [sorted((np.array(p) - np.array(p0)) @ u for p in k.coords) for k in getattr(lin.intersection(g), "geoms", [lin.intersection(g)]) if not k.is_empty and k.geom_type == "LineString"]
    zel = R.trzpienie()
    for (i, mt), g in R.przekroj_plaski(m, p0, rot, L, bez=bez).items():
        g = affinity.translate(g.intersection(okno), *T)
        if g.is_empty:
            continue
        if i == "SCIANY":
            r.wypelnij(g, (255, 255, 255))
            for rodz, mat in (("rdzen", "SILIKAT"), ("ociep", "EPS")):
                for ss in odc(m.mury(400, rodz)):
                    czy = odc(zel) if rodz == "rdzen" else []
                    pas = box(ss[0], -1e4, ss[-1], 1e4)
                    zb_ = unary_union([box(a[0], -1e4, a[-1], 1e4) for a in czy]) if czy else Polygon()
                    for q, mm in ((pas.difference(zb_), mat), (pas.intersection(zb_), "ZELBET")):
                        h = g.intersection(affinity.translate(q, *T)) if not q.is_empty else Polygon()
                        if not h.is_empty:
                            r.kreskuj(h, mm, s)
                            r.linie(h.boundary, "A-SCIANA-PRZEKROJ" if rodz == "rdzen" else "A-SCIANA-WYKONCZ")
            r.linie(g.boundary, "A-SCIANA-WYKONCZ", lineweight=25)
        elif i == "STROP" or i.startswith("Poz-"):
            r.wypelnij(g, (255, 255, 255))
            r.kreskuj(g, "ZELBET", s)
            r.linie(g.boundary, "A-SCIANA-PRZEKROJ")
        elif i == "PLYTA-GRUNT":
            for a, b, q in ((-90, -20, "ZELBET"), (-290, -90, "EPS")):
                h = g.intersection(box(-1e6, T[1] + a, 1e6, T[1] + b))
                r.wypelnij(h, (255, 255, 255))
                r.kreskuj(h, q, s)
                r.linie(h.boundary, "A-SCIANA-WYKONCZ")
        elif i.startswith("PODLOGA"):
            r.wypelnij(g, tuple(m.mat[mt]["rgb"]))
            r.linie(g.boundary, "A-SCIANA-PRZEKROJ", lineweight=35)
        elif mt in ("F1", "F2", "F3", "COK", "DAB_LITY"):
            r.wypelnij(g, (255, 250, 238))
            for q in getattr(g, "geoms", [g]):
                a, b, c, d = q.bounds
                r.wypelnij(q, desen="ANSI31", skala=.16 * s, kat=0 if (c - a) > (d - b) else 90, w="A-SCIANA-KRESK")
            r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
        else:
            rgb = {"B1": (206, 198, 186), "Ś7": (206, 198, 186), "SZKLO": (205, 224, 232)}.get(mt) or tuple(int(v * .55 + 115) for v in m.mat[mt]["rgb"])
            r.wypelnij(g, rgb)
            r.linie(g.boundary, "W-ZABUDOWA" if mt in ("B1", "Ś7") else "A-KONTUR", lineweight=35)


def _przek(r, m, T, s, nr, tyt, p0, rot, L, gl, pion, poz, odn, strona="P", z=(-290, 3000), bez=(), xo=None):
    przekroj_k(r, m, T, s, p0, rot, L, z, gl, bez=bez)
    r.tekst(f"{nr}–{nr}  {tyt}", (T[0], T[1] + z[1] + 4 * s), 2.6, s, "L", gr=True)
    r.wymiary([T[1] + v for v in pion], T[0] - 6 * s, s, "y", T[0] - 1 * s)
    r.wymiary([T[0] + v for v in poz], T[1] + z[0] - 6 * s, s, "x", T[1] + z[0])
    xo = L + 7 * s if xo is None else xo
    for q, yy, t in odn:
        r.odnosnik((T[0] + q[0], T[1] + q[1]), (T[0] + xo, T[1] + yy), t, s)


def k06(m):
    s = 20
    r = ark("K-06", "Przekroje przez zabudowę kuchni", "Ślady cięcia i widok w głąb obliczone z brył modelu; kreskowanie: ukośne — silikat, podwójne — żelbet, krzyżowe — EPS; wymiary w cm", BR, "1:20", m)
    yA, yB = 0, -4000
    zl, pl = m.el("K-ZLEW").xyz, m.el("K-PLYTA").xyz
    _przek(r, m, (0, yA), s, "1", "Zlew i okno O1", (2150, -11110), 0, 1200, 420, [0, 100, 910, 2280, 2800, 3000], [30, 230, 485, 1111],
           [((270, 1700), 1900, "O1 FIX, szyba od blatu"), ((600, 1300), 1500, "bateria z wyciąganą wylewką"), ((400, 900), 1150, "blat wchodzi w ościeże"), ((820, 780), 800, "ETAGON 700, komora 19 cm"), ((700, 350), 480, "sortownik 30 + 19 + 16 l"), ((520, 470), 220, "woda h 50, odpływ DN 50 h 45")])
    _przek(r, m, (2350, yA), s, "2", "Płyta, okap, kanał Ø150", (2150, -12270), 0, 1200, 420, [0, 100, 495, 890, 910, 1560, 2800, 3000], [30, 230, 485, 1111],
           [((700, 2400), 2500, "komin okapu, kanał Ø150 (P-34)"), ((800, 1570), 1720, "okap 60 bez silnika, h 156"), ((495, 1250), 1350, "Ś7 do spodu okapu (P-37)"), ((800, 905), 1080, "indukcja 60; szczelina — K-12"), ((760, 700), 760, "szuflada górna — luz wg K-12"), ((500, 600), 480, "W4 400 V za szufladą, h 60")])
    _przek(r, m, (4700, yA), s, "3", "Słupek piekarnika", (3440, -9950), 90, 1350, 420, [0, 100, 495, 893, 1488, 2200, 2780, 2800], [335, 355, 935, 975, 1110],
           [((600, 2480), 2560, "nadstawka, klapa"), ((600, 1850), 1950, "schowek z półką, klapa"), ((600, 1200), 1300, "piekarnik 60, oś h 119"), ((930, 500), 700, "GN21 za szufladą"), ((600, 300), 420, "2 szuflady NL 50"), ((960, 1600), 1640, "szczelina 4 cm — wentylacja")], xo=1350 + 5 * s)
    _przek(r, m, (7250, yA), s, "4", "Lodówka", (4140, -9950), 90, 1350, 420, [0, 1910, 2000, 2780, 2800], [253, 938, 975, 1110],
           [((700, 2400), 2560, "nadstawka, klapa; GN18 wewnątrz"), ((600, 1955), 2100, "wylot powietrza nad lodówką 9 cm"), ((955, 1200), 1300, "3,7 cm od ściany (P-39)"), ((600, 800), 900, "Haier FD70, 70 × 68 × 191"), ((340, 2100), 1850, "lico frontów 63,5 cm od ściany")], xo=1350 + 5 * s)
    _przek(r, m, (0, yB), s, "5", "Kącik kawowy", (2960, -9950), 90, 1350, 420, [0, 910, 1560, 2200, 2780, 2800], [0, 495, 955, 975, 1110],
           [((700, 2500), 2560, "nadstawka, klapa"), ((700, 1900), 2050, "kubki, kawa; drzwi"), ((510, 1556), 1700, "LED Ku6 w spodzie"), ((960, 1250), 1400, "GN24 h 110, Ś7"), ((800, 1100), 1150, "Solis; 33 cm wolne nad"), ((500, 500), 600, "KA-6: filtr RO, w głębi schowek")], xo=1350 + 5 * s)
    _przek(r, m, (2350, yB), s, "6", "Półwysep z hokerem", (4400, -12120), 0, 1800, 900, [0, 100, 910, 1710, 2800, 3000], [158, 720, 777, 1158, 1645],
           [((777, 2790), 2450, "zasilanie Ku2 w osi"), ((700, 1740), 1900, "Ku2, 80 cm nad blatem"), ((900, 900), 1080, "blat B1, nawis 38"), ((1300, 650), 700, "hoker, siedzisko h 65"), ((400, 500), 420, "szuflady NL 50")])
    _przek(r, m, (5050, yB), s, "7", "Drzwi ukryte D4 do spiżarni", (5010, -9950), 90, 1250, 700, [0, 2200, 2780, 2800], [335, 375, 975, 1110],
           [((350, 2500), 2560, "panel stały F2"), ((600, 2210), 2330, "podsufitka ościeża F2"), ((355, 1200), 1500, "skrzydło 40 mm, fornir dąb"), ((355, 8), 300, "bez progu, uszczelka"), ((1040, 2500), 2080, "ściana 12 cm")], xo=1250 + 3 * s)
    r.rzutnia(22, 198, 560, 190, (5150, 1280), s)
    r.rzutnia(22, 12, 370, 186, (3290, -2720), s)
    uwagi(r, 400, 180, 182, ["1. Miejsca przekrojów — K-02. Wszystkie przekroje patrzą na północ (1, 2, 6) lub na zachód (3, 4, 5, 7).",
                             "2. Głębokość słupka 60 cm: korpus 58,1 + front 1,9; za korpusem 4 cm na przewody i wentylację piekarnika.",
                             "3. Okap: wentylator na dachu, w okapie tylko filtr, światło i regulator. Otwór w stropie Ø220 i odsadzka kanału — do zgody konstruktora (P-34).",
                             "4. Odstępy wentylacyjne lodówki i piekarnika — sprawdzić z instrukcją wybranego modelu przed zamówieniem płyt.",
                             "5. Ściany i strop wg PW K; okno O1 — oś = oś zlewu, parapet równy z blatem (E5, przyjęte)."], 1.9)
    return r


# ================================================================= K-07 wnętrza
def k07(m):
    from . import zawartosc
    s = 20
    r = ark("K-07", "Wnętrza szafek i szuflad — co gdzie leży", "Rzuty szuflad z wkładami (od góry: szuflada najwyższa → najniższa); wymiary użytkowe obliczone z korpusu i prowadnic NL 500; układ wg ankiety", BR, "1:20", m)
    from .zabudowa import UKL
    nl = m.zb["standard"]["szuflady"]["nl"]
    kol = []
    for c in ("KA", "KB", "KC"):
        for q in m.zb["ciagi"][c]["moduly"]:
            if q["uklad"] in ("S2", "S3"):
                p = UKL[q["uklad"]]
                kol.append((q, list(zip(p[:-1], p[1:]))))
            elif q["uklad"] == "SL":
                kol.append((q, [(f[0], f[1]) for f in q["fronty"] if f[2] == "szuflada"]))
            elif q["uklad"] == "SEG":
                kol.append((q, [(100, 890)]))
    wi, x = [], 0
    dy = 760
    for q, z in kol:
        w = q["szer"]
        lw = w - 36 - 40
        r.tekst(q["id"], (x + w / 2, 3 * dy - 60), 2.6, s, "MC", "W-NUMER", gr=True)
        for i, (a, b) in enumerate(z):
            rz = len(z) - 1 - i                                              # 0 = górny rząd
            y0 = (2 - rz) * dy
            r.lam([(x, y0 - 19), (x + w, y0 - 19), (x + w, y0), (x, y0)], "W-ZABUDOWA", True)
            r.wypelnij(box(x, y0 - 19, x + w, y0), m.mat[m.zb["ciagi"][q["id"][:2]]["front"]]["rgb"])
            r.wypelnij(box(x + 24, y0, x + w - 24, y0 + nl), (247, 247, 245))
            r.lam([(x + 24, y0), (x + w - 24, y0), (x + w - 24, y0 + nl), (x + 24, y0 + nl)], "W-ZABUDOWA", True)
            r.lam([(x + 37, y0), (x + w - 37, y0), (x + w - 37, y0 + nl - 26), (x + 37, y0 + nl - 26)], "W-ZABUDOWA", True, lineweight=13)
            zw = (q.get("zawartosc") or [])
            ws = zw[i] if i < len(zw) else {}
            if q["uklad"] == "SEG":
                o = next(e for e in m.wy if e["id"] == "K-SORT")
                from . import obiekty
                ob = Obiekt(obiekty.zbuduj(o["typ"]).czesci)
                dx, dd = x + w / 2, y0 + 250
                bz = ob.obrys("z").bounds
                T = (dx - (bz[0] + bz[2]) / 2, y0 + 30 - bz[1])
            elif ws.get("wklad", "brak") != "brak":
                ob = Obiekt(zawartosc.wklad(ws["wklad"], lw, nl - 36, b - a - 60))
                T = (x + w / 2, y0 + 8)
            else:
                ob = None
            if ob:
                for ln, pole, mat, _n in ob.widok("z", min_pole=40):
                    g = affinity.translate(pole, *T)
                    rgb = np.array(m.mat[mat]["rgb"], float) * .6 + 102
                    if not m.mat[mat].get("szklo"):
                        r.wypelnij(g, tuple(int(v) for v in rgb), min_pole=200)
                    for k in ln:
                        r.linie(affinity.translate(k, *T).simplify(1.2), "W-MEBLE", lineweight=9)
            hu = b - a - 22 - 16 - 20
            if q.get("agd") == "K-PLYTA" and i == len(z) - 1:                # pod płytą: góra naczyń ≥ 65 mm od wierzchu blatu
                hu = 910 - 65 - a - 38
            dno = (w - 36 - 38) * (nl - 26)
            wi.append([q["id"], {0: "dolna", len(z) - 1: "górna"}.get(i, "środkowa") if len(z) > 1 else "wysuwna", f"{(w - 74) / 10:.0f} × {(nl - 26) / 10:.0f}", f"{hu / 10:.0f}" if q["uklad"] != "SEG" else "do 40", ws.get("co", ""), "40 kg"])
        x += w + 130
    sz = x - 130
    r.rzutnia(22, 388 - (3 * dy + 120) / s, (sz + 120) / s, (3 * dy + 120) / s, (sz / 2, (3 * dy) / 2 - 30), s)
    y = 388 - (3 * dy + 120) / s - 4
    pol = (len(wi) + 1) // 2
    y = min(y, 388 - 226 / 1.45 - 6)
    k_ = [("Szafka", 15), ("Szuflada", 20), ("Dno [cm]", 19), ("Wys.", 13), ("Zawartość", 130), ("Nośn.", 13)]
    y1 = r.tabela(24, y, k_, wi[:pol], 2.1, .8, "SZUFLADY — WYMIAR UŻYTKOWY I ZAWARTOŚĆ")
    y2 = r.tabela(24 + 220, y, k_, wi[pol:], 2.1, .8, "cd.")
    wi = []
    for c in ("KA", "KB", "KW", "KK"):
        for q in m.zb["ciagi"][c]["moduly"]:
            z = q.get("zawartosc") or []
            if q["uklad"] in ("SLEPA", "WITR", "WISZ"):
                wi += [[q["id"], f"poziom {i + 1}", a["co"]] for i, a in enumerate(z)]
            elif q["uklad"] == "SL":
                wi += [[q["id"], t, a["co"]] for t, a in zip(("klapa środkowa", "nadstawka"), z[2:])]
    wi += [["KB-2", "nadstawka", "naczynia sezonowe; GN18 lodówki"], ["1.13", "skrzynki", "szkło i papier do segregacji, zgrzewki wody"]]
    y3 = r.tabela(24, min(y1, y2) - 3, [("Szafka", 15), ("Miejsce", 30), ("Zawartość", 165)], wi, 2.1, .8, "SZAFKI Z DRZWIAMI I KLAPAMI")
    uwagi(r, 24 + 220, min(y1, y2) - 3, 145, ["1. Układ „jedna niska na sztućce, dwie wyższe” — ankieta; niska szuflada jest u góry (P-27).",
                                              "2. Talerze, kubki dzieci i sztućce codzienne w KC-1 — 2 kroki od zmywarki i od hokerów; dzieci biorą je bez wchodzenia w strefę gotowania.",
                                              "3. Segregacja: 3 frakcje pod zlewem (Blanco FLEXON II 80/3: 30 + 19 + 16 l), szkło i papier w spiżarni.",
                                              "4. Filtr Aquaphor RO (19 × 37 × 42) w KA-6; wymiana wkładów od przodu po otwarciu drzwi.",
                                              "5. Wkłady szuflad: dąb lub stal — typ do wyboru ze stolarzem; podziały rysunkowe."], 2.0)
    # zdjęcie modelu: otwarte szuflady
    obr = S.WYJ["viz"] / "K8_szuflady.png"
    if not obr.exists():
        obr = S.WYJ["rob"] / "podglad" / "R08.png"
    xx = 22 + (sz + 120) / s + 5
    w = 584 - xx
    r.obraz(obr, xx, 388 - w / 1.45, w, w / 1.45)
    return r
