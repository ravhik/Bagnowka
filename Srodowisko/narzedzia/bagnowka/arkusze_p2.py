# -*- coding: utf-8 -*-
"""Arkusze rewizji P2 (A2), część 1: P2-01 plan prezentacyjny, P2-02/03 rzuty techniczne W1 i W2, P2-04 ergonomia, P2-05 wspólne rozwinięcie kuchnia–spiżarnia–schody, P2-06 ściany kuchni, P2-07 półwysep."""
import json

from shapely import affinity
from shapely.geometry import Point, box
from shapely.ops import unary_union

from . import kinematyka, rzuty as R, sciezki as S
from .arkusze import WID, _rozw
from .arkusze_kuchnia import _os, cm, uwagi
from .cad import Rys, num, szer
from .model import Model

STAD = "PILOTAŻ P2 — do akceptacji inwestora"
BR = "Architektura wnętrz"
OKNO = (1500, -14400, 10150, -6520)                                             # kuchnia, spiżarnia i schody na rzutach 1:25
DEK = ("DEK-",)
NP = (2635, -8975)                                                             # początek wspólnego rozwinięcia
BEZ_C = ("K-HOKER1", "K-HOKER2", "K-HOKER3", "J-KRZ4", "J-KRZ1", "J-STOL")
BEZ_H = ("K-HOKER1", "K-HOKER2", "K-HOKER3")

WID.update({
    "N": ("Kącik kawowy — lodówka — spiżarnia — piekarnik — schody, widok na północ", NP, 0, 7300, 800, (240, 0), ("D-MISKI", "KA-6", "KA-BL1", "KA-BL2", "KA-COK")),
    "Aw": ("A  Ściana zachodnia: ciąg roboczy, widok na zachód", (2635, -13185), 90, 4210, 930, (240, 0), ()),
    "C1": ("C  W1: ściana południowa, widok na południe", (6455, -13185), 180, 3820, 2650, (0, 240), BEZ_C),
    "C2": ("C  W2: ściana południowa, widok na południe", (6455, -13185), 180, 3820, 2650, (0, 240), BEZ_C),
    "D1": ("D  W1: od kuchni, widok na wschód", (5158, -10500), 270, 2685, 640, (0, 240), ()),
    "D2": ("D  W2: od kuchni, widok na wschód", (5158, -10500), 270, 2685, 640, (0, 240), ()),
    "E1": ("E  W1: od jadalni, widok na zachód", (4982, -13185), 90, 2685, 1155, (240, 0), BEZ_H),
    "E2": ("E  W2: od jadalni, widok na zachód", (5177, -13185), 90, 2685, 960, (240, 0), BEZ_H),
    "Q1": ("W  Ściana zachodnia: regał", (3735, -8825), 90, 1810, 700, (120, 240), ("B-P", "PN1", "SKRZ1", "PE1", "PN-1", "P-KOSZE1", "P-WARZ1", "S1-OB", "S1-OG")),
    "Q2": ("N  Ściana północna: okno O11 i blat", (3735, -7015), 0, 2570, 900, (120, 240), ("PE-1", "P-MIKRO", "P-CHLOD")),
    "Q3": ("E  Ściana wschodnia: urządzenia", (6305, -7015), 270, 1810, 700, (240, 120), ("PN2", "PN-3")),
    "Q4": ("S  Ściana południowa: wejście i pion S1", (6305, -8825), 180, 2570, 420, (240, 120), ()),
})


def ark(nr, tytul, pod, branza, skala, m, fmt="A2"):
    return Rys(fmt, nr, tytul, pod, branza, skala, m, stadium=STAD)


def plan(r, m, s=25, tlo=False, posadzki=True, kresk=True, bez=DEK, x=24, y=68, okno=OKNO, pom=None, osie=True):
    """Rzut strefy P2 w skali 1:s z rzutnią; podpisy pomieszczeń w podanych miejscach."""
    ob = R.rzut_okna(r, m, s, okno, tlo, posadzki, kresk, bez)
    w, h = (okno[2] - okno[0]) / s, (okno[3] - okno[1]) / s
    r.rzutnia(x, y, w, h, ((okno[0] + okno[2]) / 2, (okno[1] + okno[3]) / 2), s)
    if osie:
        u = m.pr["uklad"]
        for k, xx in u["osie_x"].items():
            if okno[0] + 500 < xx < okno[2] - 200:
                r.linia((xx, okno[1] + 10 * s), (xx, okno[3] - 3 * s), "A-OSIE")
                _os(r, k, (xx, okno[1] + 5.2 * s), s)
        for k, yy in u["osie_y"].items():
            if okno[1] + 400 < yy < okno[3] - 200:
                r.linia((okno[0] + 10 * s, yy), (okno[2] - 3 * s, yy), "A-OSIE")
                _os(r, k, (okno[0] + 5.2 * s, yy), s)
    if pom:
        R.pomieszczenia(r, m, s, pom, pelne=False)
    return ob


def obr(n):
    """Render końcowy albo podgląd (z przebudowy roboczej)."""
    for k in (S.WYJ["viz"] / f"{n}.png", S.WYJ["rob"] / "podglad" / f"{n}.png"):
        if k.exists():
            return k
    return None


def wstaw(r, n, x, y, w, podpis=None, h=2.2):
    """Obraz o szerokości w (mm) lewym górnym rogiem w (x, y); zwraca y dolnej krawędzi."""
    from PIL import Image
    f = obr(n)
    if f is None:
        return y
    a = Image.open(f).size
    hh = w * a[1] / a[0]
    r.obraz(f, x, y - hh, w, hh)
    r.p.add_lwpolyline([(x, y - hh), (x + w, y - hh), (x + w, y), (x, y)], close=True, dxfattribs={"layer": "X-RAMKA", "lineweight": 13})
    if podpis:
        r.pt(podpis, x, y - hh - h - 1.2, h)
        return y - hh - h - 2.6
    return y - hh


def b(m, i):
    return m.el(i).ob.obrys("z").bounds


def w2():
    return Model(wariant="W2")


def miary(m):
    """Liczby porównawcze wariantu (z brył)."""
    c = m.ciagi
    q = {x["id"]: x for k, v in c.items() for x in v.c["moduly"]}
    szu = [o for k in ("KA", "KB", "KC", "KD", "KS") if k in c for o in c[k].okucia if o["okucie"].startswith("LEGRABOX")]
    dno = sum((q[o["modul"]]["szer"] - 74) * ((m.zb["ciagi"][o["ciag"]].get("nl", 500)) - 26) for o in szu) / 1e6
    ho = [b(m, f"K-HOKER{i}") for i in (1, 2, 3)]
    pw, wl = b(m, "B-KC"), m.polwysep_wolny
    pr = dict(kinematyka.przejscia(m))
    return dict(szuflady=len(szu), dno=dno, hoker=(m.el("K-HOKER1").xyz[1] - m.el("K-HOKER2").xyz[1]) / 10, przejscie=pr["wszystko zamknięte"], spiz=next(v for k, v in pr.items() if "odstawione" in k), piek=pr["piekarnik otwarty"],
                lod=pr["drzwi lodówki otwarte 90°"], blat=(wl[3] - wl[1]) / 10, pow=(pw[2] - pw[0]) * (pw[3] - pw[1]) / 1e6, pow_wolna=(wl[2] - wl[0]) * (wl[3] - wl[1]) / 1e6,
                robocze=(pw[0] - 3261) / 10, stol=(b(m, "J-STOL")[0] - ho[0][2]) / 10)


def L_(v, n=0):
    return f"{v:.{n}f}".replace(".", ",")


STREFY = [
    ("K", (130, 84, 50), "Kącik kawowy", "96 × 66 cm blatu przy ścianie + 67 cm do okna; ekspres, młynek, czajnik", (3280, -9480)),
    ("L", (96, 125, 139), "Lodówka", "Haier 70, jedne drzwi (zawias lewy), po 10 cm luzu", (4230, -9330)),
    ("S", (84, 130, 53), "Spiżarnia 1.13", "ukryte drzwi 80; regał 180 cm, blat L, mała lodówka", (4930, -8100)),
    ("P", (200, 80, 40), "Piekarnik", "na prawo od drzwi, na wysokości oczu", (5860, -9300)),
    ("G", (160, 60, 60), "Gotowanie", "indukcja 60 i okap — bez zmian", (2780, -12700)),
    ("M", (38, 120, 178), "Mycie", "zlew pod oknem, zmywarka, segregacja — bez zmian", (3120, -10960)),
    ("W", (150, 90, 150), "Półwysep 240 × 100", "3 hokery; W1 z witryną, W2 bez", (5300, -11950)),
    ("T", (70, 70, 70), "Panel sterowania", "jeden tablet i 6 przycisków przy wejściu do kuchni", (6320, -9380)),
    ("C", (120, 120, 60), "Szafa gospodarcza", "odkurzacz, mop, deska, środki czystości", (6980, -9300)),
    ("R", (20, 110, 110), "Garaż robota", "stacja za frontem, woda i odpływ", (7780, -9300)),
    ("D", (90, 90, 60), "Miejsce psa", "miski przy ścianie WC; legowisko w salonie", (11330, -11420)),
]


def znak(r, t, rgb, p, R_=3.2, h=2.8):
    h_ = r.p.add_hatch(dxfattribs={"layer": "W-NUMER"})
    h_.set_solid_fill(rgb=rgb)
    h_.paths.add_polyline_path(list(Point(p).buffer(R_, 24).exterior.coords)[:-1], is_closed=True)
    c = r.p.add_circle(p, R_, dxfattribs={"layer": "W-NUMER", "lineweight": 35})
    c.rgb = (255, 255, 255)
    e = r.pt(t, p[0], p[1], h, "MC", gr=True)
    e.rgb = (255, 255, 255)


# ================================================================= P2-01
def p01(m):
    r = ark("P2-01", "Plan prezentacyjny — kuchnia, spiżarnia i zabudowa pod schodami", "Widoki z góry modelu BIM, cięcie na +2,24; oba warianty półwyspu; elewacja całej ściany od narożnika do schodów", BR, "1:40", m)
    mm = {"W1": m, "W2": w2()}
    s = 40
    for i, (k, n) in enumerate((("W1", "12a_rzut_W1"), ("W2", "12b_rzut_W2"))):
        f = obr(n)
        q = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        w, h = q["szer_mm"] / s, q["wys_mm"] / s
        x0, y0 = 24 + i * (w + 8), 382 - h
        r.obraz(f, x0, y0, w, h)
        r.p.add_lwpolyline([(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)], close=True, dxfattribs={"layer": "X-RAMKA", "lineweight": 25})

        def P(a):
            return (x0 + (a[0] - q["srodek"][0]) / s + w / 2, y0 + (a[1] - q["srodek"][1]) / s + h / 2)
        r.pt({"W1": "W1 — witryna z kieszenią na zasłonę", "W2": "W2 — bez witryny, moduł przy ścianie"}[k], x0, y0 + h + 1.6, 3.0, gr=True)
        for t, rgb, _n, _o, p in STREFY:
            znak(r, t, rgb, P(p), 2.7, 2.3)

        def napis(t, p, hh=1.9):
            ww = szer(t, hh) / 2 + .8
            z = r.p.add_hatch(dxfattribs={"layer": "W-WYPELNIENIE"})
            z.set_solid_fill(rgb=(255, 255, 255))
            z.paths.add_polyline_path([(p[0] - ww, p[1] - 1.6), (p[0] + ww, p[1] - 1.6), (p[0] + ww, p[1] + 1.6), (p[0] - ww, p[1] + 1.6)], is_closed=True)
            r.pt(t, p[0], p[1], hh, "MC")

        def wym(a, c, t):
            a, c = P(a), P(c)
            r.p.add_line(a, c, dxfattribs={"layer": "X-WYMIARY", "lineweight": 18})
            for v in (a, c):
                r.p.add_line((v[0] - .8, v[1] - .8), (v[0] + .8, v[1] + .8), dxfattribs={"layer": "X-WYMIARY", "lineweight": 35})
            napis(t, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2))
        v = mm[k]
        pw = b(v, "B-KC")
        wym((3261, -12900), (pw[0], -12900), num(pw[0] - 3261))
        wym((5450, pw[3]), (5450, -9615), num(-9615 - pw[3]))
        wym((b(v, "K-HOKER2")[2], -11530), (6950, -11530), num(6950 - b(v, "K-HOKER2")[2]))
        wym((4700, pw[1]), (4700, pw[3]), num(pw[3] - pw[1]))
        for t, p in (("jadalnia 1.10", (9500, -9900)), ("garaż 1.15", (5140, -6690)), ("wiatrołap 1.01", (10500, -7500)), ("garderoba 1.12", (8200, -7500)), ("pom. techn. 1.14", (2750, -7900))):
            a = P(p)
            if x0 + 4 < a[0] < x0 + w - 4 and y0 + 2 < a[1] < y0 + h - 2:
                napis(t, a)
    y1 = y0 - 6
    yk = wstaw(r, "E1_elewacja_zamknieta", 24, y1, 372)
    r.pt("Jedna płaszczyzna frontów (y −9,615), wspólne linie: cokół 10, blat 91, podział 220, góra 278 cm", 24, yk - 4.2, 2.2)
    x = 404
    r.pt("STREFY", x, y1 - 2.4, 2.6, gr=True)
    y = y1 - 5
    for t, rgb, n, o, _p in STREFY:
        znak(r, t, rgb, (x + 3, y - 2.8), 2.4, 2.1)
        r.pt(n, x + 8, y - 2.4, 2.0, gr=True)
        r.pt(o, x + 8, y - 5.4, 1.8)
        y -= 7.4
    r.polnoc(573, y1 - 12, 5)
    r.podzialka(24, 24, 40, 4)
    return r


# ================================================================= P2-02, P2-03 rzuty techniczne
NUM = {"KA-1": (3110, -12860), "K-PLYTA": (2760, -12270), "KA-3": (3110, -11640), "K-ZLEW": (3150, -10970), "KA-5": (3120, -10270), "KA-6": (3120, -9800), "KD-1": (3600, -9510), "KK-2": (3600, -9150), "K-EKSPRES": (3430, -9290), "KB-1": (3850, -9520), "K-LOD": (4230, -9320),
       "KB-2": (5120, -9300), "KB-4": (5860, -9300), "ZS-0": (6320, -9300), "ZS-1": (6730, -9330), "ZS-3": (7930, -9400), "ZS-4": (8380, -9350), "KC-1": (4750, -11046), "KC-2": (4750, -11826), "K-HOKER1": None, "K-HOKER2": None, "K-HOKER3": None,
       "PW-2": (3940, -8000), "PN-1": (4420, -7330), "PE-1": (5820, -7800), "P-CHLOD": (5800, -8720), "P-MIKRO": (6060, -8340), "P-AIRF": (5900, -7450), "P-ROBOT": (5980, -8100)}


def _rzut_tech(m, nr, tytul, pod):
    s = 25
    r = ark(nr, tytul, pod, BR, "1:25", m)
    plan(r, m, s, posadzki=True, bez=DEK + ("MEB-KRZ", "MEB-STOL"), pom={"1.11": (3905, -12250), "1.13": (4800, -8250)})
    W = r.wymiary
    W([-13185, -11820, -10120, -9455, -8975], 2060, s, "y", 2160)
    W([-13440, -13200, -10120, -9440, -8840, -7015, -6760], 1840, s, "y", 2160)
    W([2180, 2380, 2620, 3340, 4340, 5820, 8820], -13990, s, "x", -13700, strona=-1)
    W([-13185, -13170, -12570, -11970, -11370, -10570, -9970, -9637, -9615], 3440, s, "y", 3261, strona=-1)
    W([2803, 3291, 3761, 3780, 4680, 4720, 5520, 5560, 6160, 6480, 6980, 7480, 8080, 8680, 9180], -9930, s, "x", -9615, strona=-1)
    W([2635, 3261, b(m, "B-KC")[0], b(m, "B-KC")[2], b(m, "K-HOKER2")[2]], -11430, s, "x")
    pw = b(m, "B-KC")
    W([-13185, pw[1], pw[3], -9615], 4400, s, "y", 4558)
    W(sorted([-13185] + [m.el(f"K-HOKER{i}").xyz[1] for i in (1, 2, 3)] + [pw[3]]), 6330, s, "y", 6045, strona=-1)
    W([3735, 4135, 5685, 6305], -8560, s, "x")
    W([-8825, -7615, -7015], 5290, s, "y", strona=-1)
    W([-9615, -8574], 9980, s, "y", strona=-1)
    for i, p in NUM.items():
        if not any(e.id == i for e in m.elementy):
            continue
        if p is None:
            p = (5880, m.el(i).xyz[1])
        r.numer(m.el(i).nr, p, s, 2.4, 2.0)
    for t, p, k in (("A", (3700, -11700), 180), ("N", (7900, -10350), 90), ("C", (3700, -12980), 270), ("D", (4130, -11900), 0), ("E", (6600, -12250), 180)):
        r.znak_widoku(t, p, k, s, 3.0)
    for t, p, kk in ((["O1 FIX 170 × 137"], (2300, -11500), [180]), (["O7 100 × 230", "zawias wsch. (P-29)"], (3900, -13560), [270, 250, 290]), (["O6 HS 300 × 230"], (6900, -13560), [270]), (["T-0.2 żelbet", "(P-25)"], (2600, -8900), [110, 120, 105, 130]),
                     (["O11 92 × 110 do garażu", "EI 30 (P-57)"], (5140, -6900), [80, 90, 70, 100]), (["pion S1 (P-47)"], (4540, -8760), [60, 75, 45]), (["bieg schodów nad zabudową"], (8900, -9000), [60, 45, 30])):
        r.opis(t, p, s, 1.8, "X-OPISY", 7, None, kier=kk, tlo=True, maxr=60)
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    return r


def _tab_agd(r, m, x, y, w, ids=("K-LOD", "K-PIEK", "K-PLYTA", "K-OKAP", "K-ZLEW", "K-ZMYW", "K-EKSPRES", "K-MLYNEK", "K-CZAJNIK", "K-HOKER1", "Z-STACJA", "Z-ROBOT", "Z-ODKURZ"), tytul="URZĄDZENIA"):
    from .arkusze_kuchnia import rodzaj_modelu
    wi = []
    for i in ids:
        e = next((e for e in m.elementy if e.id == i), None)
        if e is not None:
            k = e.meta["kat"]
            wi.append([e.nr or "—", k["nazwa"].split(",")[0], " × ".join(cm(v) for v in k["wym"]), rodzaj_modelu(k)])
    return r.tabela(x, y, [("Nr", 8), ("Urządzenie", 62), ("S × G × W [cm]", 32), ("Model 3D", w - 102)], wi, 2.0, .9, tytul)


def _tab_moduly(r, m, x, y, w, ciagi, tytul, h=1.9, pad=.7):
    wi = []
    for c in ciagi:
        if c not in m.zb["ciagi"]:
            continue
        d = m.zb["ciagi"][c]
        for q in d["moduly"]:
            if q.get("nr"):
                z = d["korpus"]["z"]
                wi.append([q["nr"], q["id"], cm(q["szer"]), f"{z[0] / 10:.0f}–{z[1] / 10:.0f}", q["opis"]])
    return r.tabela(x, y, [("Nr", 8), ("Moduł", 13), ("Szer.", 12), ("z [cm]", 17), ("Opis", w - 50)], wi, h, pad, tytul)


def p02(m):
    r = _rzut_tech(m, "P2-02", "Rzut techniczny — wariant W1 (witryna z kieszenią na zasłonę)", "Cięcie na +1,10; wymiary w cm w świetle wykończenia; przed produkcją zabudów — pomiar z natury")
    s = 25
    for t, p, kk in ((["kieszeń zasłony 17 cm", "poza obrysem blatu"], (5400, -13110), [290, 300, 310]), (["witryna 90 × 22"], (5195, -12216), [0]), (["ścianka-ekran", "6 cm"], (4565, -12985), [180, 170])):
        r.opis(t, p, s, 1.8, "X-OPISY", 6, None, kier=kk, maxr=60)
    y = _tab_moduly(r, m, 376, 386, 208, ("KA", "KD", "KK", "KB", "ZS", "KC", "KW"), "MODUŁY: KUCHNIA I SCHODY", 2.1, .9)
    y = _tab_agd(r, m, 376, y - 4, 208)
    uwagi(r, 376, y - 3, 208, ["1. W obrysie blatu 240 × 100: 3 szafki po 78 cm, 2 boki po 1,9 i nawis 2,2 cm. Trzy szafki po 80 cm z bokami mają 243,8 cm — nie mieszczą się.",
                               "2. Poza obrysem blatu: kieszeń zasłony 17 cm przy ścianie płd. i hokery. Witryna i ścianka-ekran stoją na blacie.",
                               "3. A, C, D, E, N — widoki: P2-05, P2-06, P2-07. Ściany, trzpienie, nadproża i otwór D4 bez zmian."], 1.9)
    return r


def p03(m):
    v = w2()
    r = _rzut_tech(v, "P2-03", "Rzut techniczny — wariant W2 (bez witryny)", "Cięcie na +1,10; różni się od W1 tylko półwyspem, zasłoną, hokerami i lampą Ku2; wymiary w cm")
    s = 25
    for t, p, kk in ((["moduł 45 cm pod nawisem:", "blenda 13 + szuflady 30 + bok 2"], (5400, -12950), [215, 225, 200]), (["zasłona zsunięta 42 cm"], (5900, -13110), [300, 320, 285])):
        r.opis(t, p, s, 1.8, "X-OPISY", 6, None, kier=kk, maxr=60)
    y = _tab_moduly(r, v, 376, 386, 208, ("KC", "KS", "PW", "PN", "PE"), "MODUŁY: PÓŁWYSEP W2 I SPIŻARNIA", 2.1, .9)
    a, c = miary(m), miary(v)
    wi = [["Przejście półwysep – zabudowa wysoka", "przejscie", "cm", 0], ["— drzwi spiżarni odstawione na 150°", "spiz", "cm", 0], ["— piekarnik otwarty", "piek", "cm", 0], ["— drzwi lodówki otwarte 90°", "lod", "cm", 0], ["Szerokość miejsca przy hokerze", "hoker", "cm", 0],
          ["Blat wolny na całej głębokości (długość)", "blat", "cm", 0], ["Szuflady w kuchni", "szuflady", "szt.", 0], ["Powierzchnia den szuflad", "dno", "m²", 2], ["Hokery – stół", "stol", "cm", 0]]
    y = r.tabela(376, y - 4, [("Porównanie (z modeli)", 108), ("W1", 50), ("W2", 50)], [[n, f"{L_(a[k], d)} {j}", f"{L_(c[k], d)} {j}"] for n, k, j, d in wi], 2.1, .9)
    y = wstaw(r, "W2_a_od_jadalni", 376, y - 4, 150, "W2 — widok od jadalni")
    uwagi(r, 376, y - 3, 208, ["1. W obrysie blatu 240 × 100: 3 szafki po 78 cm i moduł KS-1 pod nawisem. Poza obrysem: hokery.", "2. Moduł KS-1 odsuwa pierwszy hoker 45 cm od ściany; szuflady otwierają się do jadalni, obok zsuniętej zasłony, nie w nią."], 1.9)
    return r


# ================================================================= P2-04 ergonomia
KOL = {"szuflada": (196, 220, 240), "wysuw": (196, 220, 240), "drzwi": (250, 224, 190), "klapa": (222, 236, 208)}
LIN = {"szuflada": (40, 100, 160), "wysuw": (40, 100, 160), "drzwi": (200, 110, 20), "klapa": (70, 130, 50)}
RUCH = {"szuflada": "wysuw", "drzwi": "drzwi", "klapa": "klapa", "wysuw": "wysuw", "przesuw": "przesuw"}
KROTKO = {"KB-2": "drzwi spiżarni", "K-LOD": "lodówka", "K-PIEK": "piekarnik", "KB-4": "szuflada pod piekarnikiem", "KD-1": "szuflady kawowe", "KA-6": "szafka narożna"}


def p04(m):
    s = 50
    r = ark("P2-04", "Rzut ergonomiczny — W1 i W2", "Górny rząd: codzienne użycie (hokery zajęte, zasłona zsunięta, O7 otwarte); dolny rząd: wszystkie fronty, szuflady i drzwi w pełnym otwarciu", BR, "1:50", m)
    ok = (2450, -13780, 10200, -6900)
    W2 = w2()
    K = {"W1": kinematyka.sprawdz(m), "W2": kinematyka.sprawdz(W2)}
    for i, (k, v, st) in enumerate((("W1", m, 0), ("W2", W2, 0), ("W1", m, 1), ("W2", W2, 1))):
        przed = {e.dxf.handle for e in r.m}
        r.zajete = []
        x, y = 24 + (i % 2) * 160, 236 - (i // 2) * 152
        plan(r, v, s, posadzki=False, kresk=False, x=x, y=y, okno=ok, osie=False)
        pw = b(v, "B-KC")
        if not st:
            for j in (1, 2, 3):                                                # osoba na hokerze: ok. 47 × 55 cm
                q = v.el(f"K-HOKER{j}").xyz
                g = affinity.scale(Point(q[0] + 40, q[1]).buffer(300, 12), .78, .92)
                r.wypelnij(g, (226, 232, 214))
                r.linie(g.exterior, "K-STREFA")
            r.m.add_arc((4325, -13185), 970, 90, 180, dxfattribs={"layer": "A-OTWIERANIE"})
            r.lam([(4325, -13185), (4325, -12215), (4285, -12215), (4285, -13185)], "A-STOLARKA", True)
            r.wymiary([3261, 4285], -12350, s, "x")
            r.wymiary([3261, pw[0]], -11200, s, "x")
            r.wymiary([pw[3], -9615], 5000, s, "y")
            r.wymiary([b(v, "K-HOKER2")[2], 6950], -11530, s, "x")
            r.wymiary([b(v, "J-KRZ3")[3], -9615], 9200, s, "y", 8950)
            r.wymiary([4135, 5685], -7800, s, "x")
        else:
            by = {}
            for w in K[k]:
                by.setdefault((w["id"], w["nr"], w["ruch"]), []).append(w["obrys"])
            meb = unary_union([v.el(e).ob.obrys("z").buffer(1) for e in ("B-KA", "B-KC")] + [box(3761, -9600, 9420, -8975)])
            for (iid, _nr, ru), g in by.items():
                if iid.startswith(("KW", "KK")) or iid in ("KB-1", "Z-STACJA") or iid == "KB-4" and ru == "klapa":
                    continue
                g = unary_union(g)
                g = (g.envelope if ru != "drzwi" else g).difference(meb)
                for q in getattr(g, "geoms", [g]):
                    if q.geom_type == "Polygon" and q.area > 4000:
                        r.wypelnij(q, KOL[ru])
                        e = r.lam(list(q.exterior.coords)[:-1], "K-STREFA", True, lineweight=25, linetype="Continuous")
                        e.rgb = LIN[ru]
            o = {(w["id"], w["nr"]): w["obrys"] for w in K[k]}
            r.wymiary([pw[3], o["K-PIEK", "drzwi"].bounds[1]], 5700, s, "y", strona=-1)
            r.wymiary([4558 if k == "W1" else 4558, 3261], -12700, s, "x")
        for e in list(r.m):
            if e.dxf.handle not in przed:
                e.translate(i * 20000, 0, 0)
        vp = r.p.query("VIEWPORT")[-1]
        vp.dxf.view_center_point = ((ok[0] + ok[2]) / 2 + i * 20000, (ok[1] + ok[3]) / 2, 0)
        r.pt(f"{k} — " + ("codzienne użycie" if not st else "wszystkie fronty otwarte (zasięg ruchu)"), x, y + 139.2, 2.6, gr=True)
    x, w = 350, 234
    pr = {k: dict(kinematyka.przejscia(v)) for k, v in (("W1", m), ("W2", W2))}

    def f(v):
        return "wygodnie" if v >= 90 else "jedna osoba" if v >= 70 else "bokiem" if v >= 55 else "zablokowane na chwilę"
    wi = [[n.replace("wszystko zamknięte", "wszystko zamknięte (stan zwykły)"), f"{L_(pr['W1'][n])} cm", f(pr["W1"][n]), f"{L_(pr['W2'][n])} cm", f(pr["W2"][n])] for n in pr["W1"]]
    y = r.tabela(x, 386, [("Wejście do kuchni (półwysep – ściana)", 92), ("W1", 18), ("ocena", 53), ("W2", 18), ("ocena", 53)], wi, 2.2, 1.0, "NAJWĘŻSZE MIEJSCE WEJŚCIA")
    tb, wid = [], set()
    for q in K["W1"] + [z for z in K["W2"] if z["id"] == "KS-1"]:
        kl = (q["id"], q["ruch"])
        if kl in wid:
            continue
        wid.add(kl)
        g = [z for z in K["W1"] + K["W2"] if (z["id"], z["ruch"]) == kl]
        mn = [min([z["przejscie"] for z in K[k] if (z["id"], z["ruch"]) == kl and z["przejscie"] is not None], default=None) for k in ("W1", "W2")]
        kol = {a for z in g for a in z["kolizje"]}
        tb.append([q["id"], RUCH[q["ruch"]], "brak" if not kol else ", ".join(kol), "—" if mn[0] is None else L_(mn[0]), "—" if mn[1] is None else L_(mn[1]), q["do"] or "—"])
    h = len(tb) // 2 + 1
    kk = [("Element", 17), ("Ruch", 15), ("Kolizje", 14), ("W1", 11), ("W2", 11), ("do", 46)]
    ya = r.tabela(x, y - 5, kk, tb[:h], 2.0, .7, "OTWIERANIE — wolne przejście po pełnym otwarciu [cm]")
    yb = r.tabela(x + 120, y - 5, kk, tb[h:], 2.0, .7, " ")
    pa = kinematyka.pary(m)
    uwagi(r, x, min(ya, yb) - 3, w, ["1. Nie otworzą się jednocześnie: " + "; ".join(f"{KROTKO.get(p[0], p[0])} – {KROTKO.get(q_[0], q_[0])}" for p, q_, _x in pa) + ". Drzwi spiżarni odstawione na 150° stoją przed piekarnikiem: nie odstawiać ich, gdy jest gorący.",
                              "2. Zawias lodówki od lewej: przy prawym otwarte drzwi zostawiałyby w wejściu 23 cm (W1) i 40 cm (W2).",
                              "3. Przyciski KL25 i KL26 oraz tablet są dostępne przy otwartej spiżarni i lodówce (zasłonięcie 0 %).",
                              "4. Otwarty piekarnik zwęża wejście do kuchni: W1 44 cm, W2 61 cm. To najsłabsze miejsce układu; wynika z piekarnika po prawej stronie drzwi i blatu 240 cm."], 2.1, odst=1.0)
    yy = min(ya, yb) - 62
    for j, (n, t) in enumerate((("W1_f_szuflady", "W1 — otwarte szuflady"), ("W2_f_szuflady", "W2 — otwarte szuflady"))):
        wstaw(r, n, x + j * 118, yy, 115, t)
    for j, (t, ru) in enumerate((("szuflady i moduły wysuwne", "szuflada"), ("drzwi", "drzwi"), ("klapy w dół", "klapa"))):
        xx = 24 + (0, 52, 78)[j]
        hh = r.p.add_hatch(dxfattribs={"layer": "W-WYPELNIENIE"})
        hh.set_solid_fill(rgb=KOL[ru])
        hh.paths.add_polyline_path([(xx, 74), (xx + 7, 74), (xx + 7, 77), (xx, 77)], is_closed=True)
        r.pt(t, xx + 9, 74.4, 1.9)
    r.polnoc(338, 74, 4)
    r.podzialka(150, 72, 50, 4)
    return r


# ================================================================= P2-05 wspólne rozwinięcie
def _opis_lica(r, m, T, s, ids):
    """Punkty w licu zabudowy schodów (nie na ścianie): tablet i przyciski."""
    for i, kk in ids:
        p = next(q for q in m.inst["punkty"] if q["id"] == i)
        r.opis([f"{i} h {p['z'] / 10:.0f}"], (T[0] + p["xy"][0] - NP[0], T[1] + p["z"]), s, 1.8, "E-STEROWANIE", 4.2, None, kier=kk)


NUM_N = [("08", (890, 250)), ("09", (410, 1880)), ("09", (890, 1880)), ("11", (1340, 2480)), ("12", (1595, 1300)), ("13", (2485, 1300)), ("14", (3225, 1840)), ("15", (3685, 700)), ("16", (4095, 900)), ("16", (4595, 700)), ("17", (5145, 620)), ("18", (5745, 360)), ("18", (6220, 210)), ("10", (560, 1180))]


def p05(m):
    s = 25
    r = ark("P2-05", "Wspólne rozwinięcie: kuchnia — spiżarnia — zabudowa pod schodami", "Jedno lico frontów y −9,615; widok z modelu 3D; linie przerywane — kierunek otwierania (wierzchołek przy zawiasach); wymiary w cm", BR, "1:25", m)

    def X(*v):
        return [q - NP[0] for q in v]
    _rozw(r, m, "N", (0, 0), s, pomy=("1.11", "1.10"), lancuch_pkt=False, dol=[0] + X(2803, 3282, 3761, 3780, 4680, 4720, 5520, 5560, 6160, 6480, 6980, 7480, 8080, 8680, 9180, 9403, 9540), gora=[[0] + X(3761, 4720, 5520, 6160, 9540)],
          piony=[[0, 100, 411, 722, 890, 910, 1560, 2200, 2780, 2800], [0, 910, 2200, 2800]], rzedne=[], numery=NUM_N, tytul="N  Fronty zamknięte")
    _opis_lica(r, m, (0, 0), s, (("HA1", [60, 75, 45]), ("KL25", [300, 320, 340])))
    for z, t in ((0, "±0,00"), (100, "+0,10 cokół"), (910, "+0,91 blat"), (1560, "+1,56"), (2200, "+2,20 podział"), (2780, "+2,78 góra")):
        r.linia((-60, z), (7420, z), "A-OSIE", lineweight=9)
        r.tekst(t, (7450, z), 1.8, s, "ML", "X-WYMIARY")
    r.rzutnia(24, 220, 384, 168, (4020, 1330), s)
    T = (0, -5200)                                                              # wnętrza: bez frontów

    def bezf(q):
        if q.el.id.startswith("K-LOD"):
            return True
        return not (q.nazwa.startswith(("front", "skrzydło", "pochwyt", "uszczelka", "opaska", "zawias", "panel stały")) or "uchwyt krawędziowy" in q.nazwa or q.el.id in ("KB-G", "HA1", "KL25") or q.el.id == "K-PIEK" and q.nazwa != "korpus")
    zm = {}
    for e in m.elementy:
        if e.meta.get("ciag") in ("KB", "KD", "KK", "ZS") or e.id in ("K-PIEK",):
            for q in e.czesci:
                zm[id(q)] = (q, q.widok)
                q.widok = True
    _rozw(r, m, "N", T, s, opis_pkt=False, pomy=("1.11", "1.10"), otwieranie=False, filtr=bezf, piony=[[0, 438, 818, 1198, 1560, 2200, 2460, 2800]], rzedne=[], tytul="N′  Wnętrza — bez frontów, drzwi spiżarni otwarte")
    for q, v in zm.values():
        q.widok = v
    for q, n, t in (((400, 1700), 0, "kubki, filiżanki, kawa"), ((1595, 2450), 0, "nadstawka, GN18"), ((2485, 1800), 1, "przejście do 1.13"), ((3225, 2320), 0, "nadstawka 24 cm"), ((3685, 1500), 1, "za panelem LZ-J"), ((4100, 1000), 0, "odkurzacz, deska, mop"), ((4595, 900), 1, "półki: środki, worki"),
                    ((5145, 420), 0, "stacja robota"), ((5745, 330), 1, "moduł wysuwny 60 × 90"), ((6270, 190), 0, "moduł niski 50 × 90")):
        yy = T[1] - 330 - n * 90
        r.linia((T[0] + q[0], T[1] + q[1]), (T[0] + q[0], yy + 34), "X-OPISY", lineweight=9)
        r.tekst(t, (T[0] + q[0], yy), 1.8, s, "MC", "X-OPISY", tlo=True)
    for ty in (0, T[1]):                                                        # ciąg zachodni przecięty płaszczyzną widoku
        g = box(25, ty + 100, 604, ty + 890)
        r.wypelnij(g, (255, 250, 238))
        r.wypelnij(g, desen="ANSI31", skala=.9 * s, w="A-SCIANA-KRESK")
        r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
        r.tekst("ciąg A", (315, ty + 560), 1.8, s, "MC", "X-OPISY", tlo=True)
        r.tekst("(przekrój)", (315, ty + 470), 1.8, s, "MC", "X-OPISY", tlo=True)
    r.rzutnia(24, 68, 384, 150, (4020, T[1] + 1400), s)
    x, w = 414, 170
    wi = [["Cokół 10 cm", "wszystkie fronty; w drzwiach spiżarni dolne 10 cm cofnięte jak cokół"], ["Blat 91 cm", "kącik kawowy; w tej linii kończą się szuflady słupka (+89,3)"], ["Podział 220 cm", "szafki kawowe, wnęka lodówki, drzwi spiżarni, klapy słupka"], ["Góra 278 cm", "do x 6,16; dalej skos równoległy do biegu 19/26"],
          ["Lico y −9,615", "wszystkie fronty od kącika do końca schodów"], ["Wyjątek 1", "szafki nad kącikiem cofnięte 24 cm — miejsce na głowę nad blatem"], ["Wyjątek 2", "drzwi lodówki 13,5 cm przed licem — producent wymaga 10 cm od ściany"], ["Fugi", "3 mm; ościeża drzwi spiżarni 4 cm w tym samym fornirze"]]
    y = r.tabela(x, 386, [("Linia", 28), ("Co się do niej odnosi", w - 28)], wi, 2.1, .9, "LINIE WSPÓLNE")
    y = _tab_moduly(r, m, x, y - 4, w, ("KD", "KK", "KB", "ZS"), "POZYCJE")
    uwagi(r, x, y - 3, w, ["1. Fornir F2: usłojenie pionowe, ciągłe od cokołu do góry w każdym pionie; arkusze dobrać kolejno na całej długości 6,7 m.", "2. Fronty bez uchwytów (tip-on); uchwyt U1 tylko na szufladach słupka i kącika.",
                           "3. Dawna nisza z tabletem PN4 i miskami znika: stoi w niej słupek piekarnika i panel sterowania."], 2.1)
    yy = 148
    for n, t in (("E1_elewacja_zamknieta", "zamknięte"),):
        wstaw(r, n, x, yy, w, "Elewacja — " + t)
    return r


# ================================================================= P2-06 ściany kuchni
def p06(m):
    s = 25
    r = ark("P2-06", "Rozwinięcia kuchni: ściana zachodnia i południowa", "Widoki z modelu 3D; hokery i stół pominięte; ściana południowa w obu wariantach z tego samego miejsca; wymiary w cm", BR, "1:25", m)
    _rozw(r, m, "Aw", (0, 0), s, pomy=("1.11",), dol=[0, 15, 615, 1215, 1815, 2615, 3215, 3550, 3730, 4210], gora=[[0, 1365, 3065, 4210]], piony=[[0, 100, 411, 722, 890, 910, 1560, 2280, 2800]], rzedne=[(0, ""), (910, "blat"), (1560, "Ś7"), (2280, "O1"), (2800, "strop")],
          numery=[("01", (315, 260)), ("02", (915, 260)), ("03", (1515, 260)), ("04", (2300, 640)), ("05", (2915, 500)), ("06", (3390, 330)), ("07", (915, 1950)), ("09", (3900, 2050))])
    r.rzutnia(24, 218, 224, 170, (2030, 1220), s)
    T = (0, -6000)
    _rozw(r, m, "C1", T, s, pomy=("1.11",), dol=[0, 897, 1897, 2115, 3115, 3194, 3820], piony=[[0, 100, 910, 2200, 2300, 2800]], rzedne=[], numery=[("21", (1420, 1850)), ("01", (3560, 500))])
    r.rzutnia(24, 54, 190, 162, (T[0] + 1980, T[1] + 1170), s)
    v = w2()
    T2 = (7000, -6000)
    _rozw(r, v, "C2", T2, s, pomy=("1.11",), dol=[0, 897, 1897, 2115, 3115, 3194, 3820], piony=[[0, 100, 910, 2300, 2800]], rzedne=[], numery=[("01", (3560, 500))])
    r.rzutnia(214, 54, 188, 162, (T2[0] + 1980, T2[1] + 1170), s)
    x, w = 252, 332
    mt = [[k, m.mat[k]["nazwa"], m.mat[k]["ncs"]] for k in ("F1", "F2", "F3", "B1", "Ś7", "Ś1", "COK", "ALU")]
    y = r.tabela(x, 386, [("Kod", 10), ("Wykończenie", 190), ("Kolor / wzór", w - 200)], mt, 2.2, 1.0, "WYKOŃCZENIA")
    y = _tab_moduly(r, m, x, y - 4, w, ("KA",), "POZYCJE — CIĄG ZACHODNI (bez zmian wobec P1)", 2.2, 1.0)
    uwagi(r, x, y - 3, w, ["1. Ciąg zachodni zostaje z P1: płyta, zlew pod oknem, zmywarka, segregacja, filtr RO. Nowe: blat skręca na ścianę północną, szafka KA-6 sięga pod kącik kawowy.",
                           "2. W1: ścianka-ekran w kolorze ściany sięga stropu, witryna kończy się na +2,20 — w linii podziału zabudowy wysokiej.",
                           "3. W2: na ścianie zostają gniazda GN81 i czujnik TS10; małe AGD stoi na blacie i jest widoczne z jadalni.",
                           "4. TS10 (czujnik temperatury kuchni) przeniesiony z niszy przy schodach; ściana zewnętrzna — puszka izolowana (P-54)."], 2.1)
    wstaw(r, "W1_a_od_jadalni", 410, 222, 174, "W1 — ściana zachodnia i półwysep od jadalni")
    return r


# ================================================================= P2-07 półwysep
def p07(m):
    s = 25
    r = ark("P2-07", "Półwysep — widoki od kuchni i od jadalni, W1 i W2", "Szafki 3 × 78 wspólne dla obu wariantów; hokery pominięte na widoku od jadalni; wymiary w cm", BR, "1:25", m)
    v = w2()
    for i, (q, k1, k2, y0) in enumerate(((m, "D1", "E1", 0), (v, "D2", "E2", -5200))):
        pn = -b(q, "B-KC")[3] - 10500
        T = (0, y0)
        d = [pn, pn + 22, pn + 41, pn + 821, pn + 1601, pn + 2381] + ([pn + 2400, 2685] if i == 0 else [2685])
        _rozw(r, q, k1, T, s, pomy=("1.11",), opis_pkt=i == 0, lancuch_pkt=False, dol=sorted(d), piony=[[0, 100, 411, 722, 890, 910] + ([2200, 2800] if i == 0 else [1710, 2800])], rzedne=[],
              numery=[("20", (pn + 431, 250)), ("20", (pn + 1211, 250)), ("20", (pn + 1991, 250))] + ([("21", (2000, 1700))] if i == 0 else []))
        r.rzutnia(24, 230 - i * 162, 152, 160, (1430, y0 + 1260), s)
        T = (6000, y0)
        hk = [13185 + q.el(f"K-HOKER{j}").xyz[1] for j in (3, 2, 1)]
        dd = [0, 170, 230, 1130, 2570, 2685] if i == 0 else [0, 131, 431, 450, 2400, 2685]
        _rozw(r, q, k2, T, s, pomy=("1.11",), lancuch_pkt=False, dol=dd, gora=[sorted([0, *hk, 13185 + b(q, "B-KC")[3]])], piony=[[0, 100, 890, 910] + ([1340, 1770, 2200, 2800] if i == 0 else [1710, 2800])], rzedne=[],
              numery=([("21", (680, 1560))] if i == 0 else [("22", (281, 560))]))
        for h_ in hk:                                                         # osie hokerów
            r.linia((T[0] + h_, y0 - 380), (T[0] + h_, y0 + 660), "A-OSIE")
        r.tekst("osie hokerów", (T[0] + 2650, T[1] - 290 - 15 * s), 1.8, s, "L", "X-WYMIARY")
        if i == 0:
            p = next(z for z in q.inst["punkty"] if z["id"] == "GN25")
            r.opis(["GN25 h 75"], (T[0] + 13185 + p["xy"][1], T[1] + p["z"]), s, 1.8, "E-GNIAZDO", 4.4, None, kier=[0])
        r.rzutnia(178, 230 - i * 162, 152, 160, (T[0] + 1280, y0 + 1260), s)
    x, w = 338, 246
    y = 386
    for n, t in (("W1_b_od_stolu", "W1"), ("W2_b_od_stolu", "W2")):
        wstaw(r, n, x + (0 if t == "W1" else 124.5), y, 121.5, f"{t} — od stołu")
    y -= 121.5 / 1.6 + 7
    wi = [["Blat", "240 × 100, konglomerat B1", "240 × 100, dosunięty do ściany"], ["W obrysie blatu", "3 × szafka 78 cm; witryna 90 × 22; ścianka 6 cm; małe AGD", "3 × szafka 78 cm; moduł KS-1 45 × 36 cm pod nawisem; małe AGD"], ["Poza obrysem", "kieszeń zasłony 17 × 98 cm; hokery", "hokery"], ["Miejsce na osobę", "78 cm", "64 cm"], ["Głębokość blatu przed hokerem", "36 cm przed witryną (1 miejsce), 100 cm dalej", "100 cm, przed AGD ok. 70 cm"],
          ["Na kolana", "38 cm pod nawisem, wys. 89", "38 cm pod nawisem, wys. 89"], ["Gniazda", "GN25 od hokerów + USB-C, GN81 w ściance", "GN25 od hokerów + USB-C, GN81 na ścianie"], ["Lampa Ku2", "130 cm, środek nad wolną częścią blatu", "160 cm, środek nad blatem"], ["Przyciski KL26", "bok płn., h 80", "bok płn., h 80"]]
    y = r.tabela(x, y, [("", 46), ("W1 — witryna", (w - 46) / 2), ("W2 — bez witryny", (w - 46) / 2)], wi, 2.1, 1.1, "CO JEST W OBRYSIE, A CO POZA NIM")
    uwagi(r, x, y - 3, w, ["1. Trzy szafki po 80 cm: 240 + 2 boki 1,9 = 243,8 cm — wystają poza blat 240. Szafki 78 cm mają te same prowadnice; szuflady tracą po 2 cm szerokości.", "2. Panel boczny płd. (W1) na pełną szerokość blatu podpiera nawis i zamyka kieszeń zasłony.",
                           "3. Szuflady KC wysuwają się do przejścia 130 cm; przy pełnym wysuwie zostaje 85 cm."], 2.1)
    for n, xx in (("W1_c_od_zlewu", x), ("W2_c_od_zlewu", x + 124.5)):
        wstaw(r, n, xx, 152, 121.5 if xx == x else 121.5, n[:2] + " — od zlewu")
    return r


REJ = {"P2-01": p01, "P2-02": p02, "P2-03": p03, "P2-04": p04, "P2-05": p05, "P2-06": p06, "P2-07": p07}
