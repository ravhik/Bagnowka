# -*- coding: utf-8 -*-
"""Kształty obiektów biblioteki (id jak w biblioteka/katalog.yaml). Każda funkcja zwraca listę części (ksztalt.Czesc) w układzie lokalnym.
Reguła: gabaryt bryły = `wym` z katalogu (sprawdza testy/test_biblioteka.py). Geometria własna, na podstawie wymiarów z kart."""
import math
import random

import numpy as np
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from .ksztalt import Czesc, Obiekt, obroc, poducha, przesun, pudlo, rura, toczony, walec, walec_x, walec_y, wyciag

REJ = {}


def ob(*ids):
    def d(f):
        for i in ids:
            REJ[i] = f
        return f
    return d


def ramka(x0, x1, z0, z1, gr, y0, y1, mat, **kw):
    """Rama prostokątna w płaszczyźnie xz (grubość profilu gr), głębokość y0…y1."""
    return wyciag(box(x0, z0, x1, z1).difference(box(x0 + gr, z0 + gr, x1 - gr, z1 - gr)), y0, y1, mat, "xz", **kw)


def zaokr(x0, y0, x1, y1, r):
    return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=6)


def _ogr(cz, x0, x1, y0, y1, z0, z1):
    for c in cz:
        c.V = np.clip(c.V, (x0, y0, z0), (x1, y1, z1))
    return cz


def _dopasuj(cz, wym, limit=0.08):
    """Dociągnięcie gabarytu do karty producenta (korekta ≤ limit): skala osiowa całości, środek rzutu w (0, 0)."""
    lo, hi = Obiekt(cz).bbox()
    s = np.array(wym, float) / (hi - lo)
    if (np.abs(s - 1) > limit).any():
        raise ValueError(f"za duża korekta gabarytu: {s.round(3)} (bryła {(hi - lo).round()})")
    c = (lo + hi) / 2
    for k in cz:
        k.V = (k.V - [c[0], c[1], lo[2]]) * s
        k._sil = {}
    return cz


# ================================================================= AGD
@ob("AGD-LOD-HAIER-FD70")
def lodowka_fd(**_):
    w, d, h = 700, 675, 1900
    k = d - 62                                                             # korpus bez drzwi
    out = [pudlo(-w / 2, w / 2, -k, 0, 25, h - 8, "GRAFIT", r=4, nazwa="korpus"), pudlo(-w / 2 + 30, w / 2 - 30, -k + 20, -40, 0, 25, "GUMA", nazwa="cokół")]
    zp = [(1012, h), (520, 1004), (30, 512)]                               # drzwi górne (2 skrzydła), szuflada górna, dolna
    y0, y1 = -d + 4, -k - 4
    out += [pudlo(-w / 2, -2, y0, y1, *zp[0], "CZ_SZKLO", r=5, nazwa="drzwi L"), pudlo(2, w / 2, y0, y1, *zp[0], "CZ_SZKLO", r=5, nazwa="drzwi P")]
    out += [pudlo(-w / 2, w / 2, y0, y1, *z, "CZ_SZKLO", r=5, nazwa="szuflada") for z in zp[1:]]
    out += [pudlo(-w / 2 + 6, w / 2 - 6, -k - 5, -k + 5, a, b, "CZARNY", plan=False) for a, b in ((1003, 1013), (511, 521))]
    out += [pudlo(a, b, -d, y0 + 4, 1060, 1500, "STAL", r=3, nazwa="uchwyt") for a, b in ((-30, -16), (16, 30))]
    out += [pudlo(-230, 230, -d, y0 + 4, z - 34, z - 20, "STAL", r=3, nazwa="uchwyt") for z in (1004, 512)]
    out += [pudlo(-300, -180, y0 - 1.5, y0 + 2, 1395, 1455, "EKRAN", nazwa="panel", plan=False)]
    return out


@ob("AGD-PIEK-60")
def piekarnik(**_):
    out = [pudlo(-280, 280, -548, 0, 8, 590, "STAL", nazwa="korpus", widok=False), pudlo(-297, 297, -557, -540, 0, 595, "CZ_SZKLO", r=2, nazwa="front")]
    out += [pudlo(-297, 297, -560, -556, 497, 595, "STAL", r=1, nazwa="panel", plan=False), pudlo(-75, 75, -561.5, -559, 522, 570, "EKRAN", nazwa="wyświetlacz", plan=False)]
    out += [walec_y(x, 546, -568, -560, 21, "STAL", nazwa="pokrętło", plan=False) for x in (-215, 215)]
    out += [ramka(-235, 235, 95, 400, 3, -558.2, -556, "GRAFIT", plan=False)]
    out += [walec_x(-563, 458, -250, 250, 5, "STAL", nazwa="uchwyt")] + [pudlo(x - 5, x + 5, -563, -556, 452, 464, "STAL", plan=False, widok=False) for x in (-235, 235)]
    return out


@ob("AGD-PIEK-SH")
def piekarnik_sh(otwarty=0, **_):
    """Piekarnik 60 z drzwiami chowanymi pod komorę (ref. NEFF Slide&Hide): po otwarciu przed licem zostaje tylko uchwyt."""
    out = [pudlo(-280, -262, -540, 0, 8, 590, "STAL", nazwa="korpus", widok=False), pudlo(262, 280, -540, 0, 8, 590, "STAL", nazwa="korpus", widok=False), pudlo(-262, 262, -540, 0, 480, 590, "STAL", nazwa="korpus", widok=False),
           pudlo(-262, 262, -540, 0, 8, 90, "STAL", nazwa="korpus", widok=False), pudlo(-262, 262, -90, 0, 90, 480, "STAL", nazwa="korpus", widok=False, plan=False)]
    out += [pudlo(-297, 297, -557, -540, 486, 595, "CZ_SZKLO", r=2, nazwa="panel"), pudlo(-60, 60, -558.4, -556.5, 520, 562, "EKRAN", nazwa="wyświetlacz", plan=False)]
    if otwarty:
        out += [pudlo(-255, 255, -520, -100, 92, 94, "GRAFIT", plan=False, widok=False), pudlo(-240, 240, -515, -110, 230, 234, "STAL", nazwa="ruszt", plan=False), walec_x(-572, 40, -240, 240, 9, "STAL", nazwa="uchwyt"),
                pudlo(-297, 297, -548, -540, 0, 86, "GRAFIT", nazwa="rama dolna", plan=False)]
    else:
        out += [pudlo(-297, 297, -557, -540, 0, 482, "CZ_SZKLO", r=2, nazwa="front"), walec_x(-563, 440, -240, 240, 5, "STAL", nazwa="uchwyt")] + [pudlo(x - 5, x + 5, -563, -556, 434, 446, "STAL", plan=False, widok=False) for x in (-225, 225)]
    return out


@ob("AGD-OKAP-BOX")
def okap_box(h=1240, szer=800, **_):
    """Okap podszafkowy w obudowie tynkowanej w kolorze ściany (P3): spód z listwą, wkład stalowy, dwa światła."""
    s = szer / 2
    return [pudlo(-s + 12, s - 12, -388, 0, 70, h, "Ś1", r=3, nazwa="obudowa"), pudlo(-s, s, -400, 0, 2, 70, "Ś1", r=3, nazwa="listwa dolna obudowy"), pudlo(-270, 270, -340, -50, .4, 3, "STAL", nazwa="wkład okapu", plan=False),
            pudlo(-220, 220, -300, -90, 0, 1, "GRAFIT", nazwa="filtr", plan=False, widok=False)] + [walec(x, -322, 0, 1, 22, "LED", nazwa="led", plan=False, widok=False) for x in (-200, 200)]


@ob("DEK-FILIZ")
def filizanki(n=5, rodzaj="filizanki", **_):
    """Rząd naczyń na półkę otwartej wnęki kącika kawowego."""
    out = []
    for i in range(n):
        x, y = (i - (n - 1) / 2) * (88 if rodzaj == "filizanki" else 78), -8 if i % 2 else 10
        if rodzaj == "filizanki":
            out += [toczony(x, y, [(.1, 4), (30, 0), (62, 9), (60, 11), (30, 4), (.1, 6)], "CERAM", n=32, nazwa="spodek"), toczony(x, y, [(20, 6), (33, 26), (38, 64), (35, 64), (30, 28), (.1, 12)], "CERAM" if i != 3 else "CERAM_B", n=32, nazwa="filiżanka"),
                    rura([(x + 33, y, 54), (x + 47, y, 50), (x + 47, y, 30), (x + 32, y, 24)], 3.5, "CERAM" if i != 3 else "CERAM_B", gladz=4, nazwa="ucho")]
        else:
            h = (128, 150, 128, 140, 128, 150)[i % 6]
            out.append(toczony(x, y, [(.1, 5), (24, 0), (32, 20), (33, h), (30.5, h), (29, 22), (.1, 12)], "SZKLO" if i % 3 else "CERAM_B", n=32, nazwa="kubek"))
    return out


@ob("DEK-TACE")
def tace(**_):
    """Tace i deski stojące na sztorc w schowku tunelu (oś y = 0 tył)."""
    return [pudlo(-150, 150, y - 6, y + 6, 0, h, m_, r=3, nazwa="taca") for y, h, m_ in ((165, 420, "DAB_LITY"), (55, 380, "STAL"), (-55, 450, "DAB_LITY"), (-165, 330, "CERAM"))]


@ob("AGD-PLYTA-60")
def plyta(**_):
    out = [pudlo(-280, 280, -245, 245, -51, 0, "STAL", nazwa="moduł", plan=False, widok=False), pudlo(-296, 296, -261, 261, 0, 6, "CZ_SZKLO", r=2, nazwa="szkło")]
    for x, y, r in ((-145, 120, 90), (-145, -100, 105), (145, 120, 105), (145, -100, 72)):
        out.append(wyciag(Point(x, y).buffer(r, quad_segs=16).difference(Point(x, y).buffer(r - 2.5, quad_segs=16)), 5.6, 6, "SZARY", nazwa="pole", widok=False))
    out.append(pudlo(-110, 110, -245, -222, 5.6, 6, "SZARY", nazwa="panel", widok=False))
    for c in out[2:]:
        c.V[:, 2] += 0.02
    return out


@ob("AGD-ZMYW-60")
def zmywarka(**_):
    return [pudlo(-299, 299, -550, 0, 100, 815, "STAL", nazwa="korpus"), pudlo(-280, 280, -480, -40, 0, 100, "GUMA", nazwa="podstawa"),
            pudlo(-299, 299, -550, -546, 740, 815, "GRAFIT", nazwa="panel", plan=False)]


@ob("AGD-OKAP-60")
def okap(h=1240, **_):
    out = [pudlo(-300, 300, -480, 0, 0, 45, "STAL", r=1.5, nazwa="daszek"), pudlo(-150, 150, -290, 0, 44, h, "STAL", r=1, nazwa="komin")]
    out += [pudlo(-250, 250, -440, -60, 0, 2, "GRAFIT", nazwa="filtr", widok=False, plan=False)]
    out += [walec(x, -400, 0, 2.5, 28, "LED", nazwa="led", plan=False, widok=False) for x in (-150, 150)]
    out += [pudlo(-60, 60, -480, -478, 14, 30, "EKRAN", plan=False)]
    return out


@ob("AGD-CHLOD-60")
def chlodziarka(**_):
    return [pudlo(-300, 300, -585, 0, 20, 1860, "BIEL", r=4, nazwa="korpus"), pudlo(-270, 270, -560, -40, 0, 20, "GUMA"),
            pudlo(-300, 300, -630, -592, 40, 1860, "BIEL", r=6, nazwa="drzwi"), pudlo(-262, -244, -650, -628, 900, 1400, "STAL", r=4, nazwa="uchwyt")]


@ob("AGD-EKSPRES-SOLIS")
def ekspres(**_):
    w, d, h = 187, 372, 321
    x = w / 2
    out = [pudlo(-x, x, -d + 110, 0, 12, h - 6, "STAL", r=10, nazwa="korpus"), pudlo(-x, x, -d + 45, -d + 130, 205, h, "STAL", r=10, nazwa="głowica")]
    out += [pudlo(-x, x, -d, -d + 120, 0, 50, "STAL", r=5, nazwa="taca"), pudlo(-x + 10, x - 10, -d + 10, -d + 108, 50, 53, "GRAFIT", nazwa="kratka")]
    out += [pudlo(-x + 12, x - 12, -90, -10, 60, h - 1, "SZKLO", r=6, nazwa="zbiornik", plan=False, widok=False)]
    out += [walec_y(0, 265, -d + 30, -d + 46, 27, "BIEL", nazwa="manometr", plan=False), walec_y(0, 265, -d + 28, -d + 31, 24, "SZARY", plan=False)]
    out += [walec_y(q, 232, -d + 36, -d + 46, 9, "CZARNY", plan=False) for q in (-62, -38, 38, 62)]
    out += [walec(0, -d + 88, 172, 206, 35, "STAL", nazwa="grupa", plan=False), walec(0, -d + 88, 148, 172, 33, "STAL", nazwa="kolba", plan=False)]
    out += [rura([(0, -d + 60, 160), (0, -d + 8, 158)], 8, "CZARNY", nazwa="rączka", plan=False)]
    out += [rura([(76, -d + 70, 205), (80, -d + 56, 150), (84, -d + 40, 90)], 4, "STAL", plan=False)]
    return out


@ob("AGD-MIKRO")
def mikro(**_):
    return [pudlo(-245, 245, -360, 0, 8, 290, "STAL", r=5, nazwa="korpus"), pudlo(-245, 120, -378, -358, 12, 286, "CZ_SZKLO", r=3, nazwa="drzwi"),
            pudlo(124, 245, -378, -358, 12, 286, "STAL", r=3, nazwa="panel"), pudlo(140, 230, -380, -377, 225, 265, "EKRAN", plan=False),
            *[walec(x, y, 0, 8, 12, "GUMA", plan=False) for x in (-200, 200) for y in (-320, -40)],
            *[pudlo(145 + 30 * i, 168 + 30 * i, -380, -377, 60 + 34 * j, 82 + 34 * j, "SZARY", plan=False) for i in range(3) for j in range(4)]]


@ob("AGD-AIRFRYER")
def airfryer(**_):
    return [poducha(-145, 145, -320, 0, 0, 320, "CZARNY", r=55, n=5, podz=40, nazwa="korpus"), pudlo(-110, 110, -330, -300, 30, 180, "CZARNY", r=12, nazwa="szuflada", plan=False),
            pudlo(-18, 18, -370, -325, 95, 125, "STAL", r=8, nazwa="uchwyt"), pudlo(-60, 60, -321, -300, 225, 285, "EKRAN", r=3, plan=False)]


@ob("AGD-ROBOT")
def robot(**_):
    return [pudlo(-115, 115, -370, 0, 0, 45, "F1", r=20, nazwa="podstawa"), pudlo(-55, 55, -110, -10, 40, 270, "F1", r=30, nazwa="kolumna"),
            poducha(-62, 62, -340, 0, 235, 360, "F1", r=55, n=5, podz=40, nazwa="głowica"),
            toczony(0, -230, [(55, 48), (95, 70), (112, 130), (114, 205), (111, 205), (108, 130), (90, 74), (50, 54)], "STAL", nazwa="misa"),
            walec(0, -230, 205, 240, 18, "STAL", plan=False)]


@ob("AGD-CZAJNIK")
def czajnik(**_):
    out = [walec(-5, -80, 0, 18, 80, "CZARNY", nazwa="podstawa"), toczony(-5, -80, [(74, 18), (80, 30), (72, 130), (56, 215), (50, 225), (10, 238), (10, 250)], "STAL", nazwa="korpus"),
           rura([(46, -80, 215), (96, -80, 205), (99, -80, 130), (70, -80, 50)], 11, "CZARNY", gladz=6, nazwa="uchwyt"), rura([(-62, -80, 190), (-104, -80, 214)], [16, 9], "STAL", nazwa="dzióbek")]
    return _ogr(out, -110, 110, -160, 0, 0, 250)


# ================================================================= ARMATURA
@ob("ARM-ZLEW-ETAGON700")
def zlew(**_):
    """z = 0 wierzch blatu; kołnierz pod blatem (−20), komora −20…−220."""
    k = zaokr(-365, -230, 365, 230, 25).difference(zaokr(-357, -207, 357, 207, 25))          # kołnierz styka się ze ścianą komory od zewnątrz (bez ścianek w jednej płaszczyźnie)
    sc = zaokr(-358, -208, 358, 208, 26).difference(zaokr(-350, -200, 350, 200, 20))
    out = [wyciag(k, -32, -20, "CERAM", nazwa="kołnierz"), wyciag(sc, -220, -20, "CERAM", nazwa="ściany komory"), wyciag(zaokr(-352, -202, 352, 202, 20), -220, -210, "CERAM", nazwa="dno")]
    out += [walec(0, 60, -210, -207, 57, "STAL", nazwa="odpływ"), walec(0, 60, -207, -204, 42, "STAL", nazwa="koszyk")]
    out += [pudlo(-349, 349, y - 4, y + 4, -70, -62, "STAL", nazwa="szyna", widok=False) for y in (-192, 192)]
    out.append(wyciag(zaokr(-350.5, -200.5, 350.5, 200.5, 20).difference(zaokr(-349.5, -199.5, 349.5, 199.5, 20)), -3, 0, "CERAM", nazwa="krawędź wycięcia", widok=False))
    return out


@ob("ARM-BAT-CATRIS-SF")
def bateria(**_):
    out = [walec(0, 0, 0, 6, 27, "STAL", nazwa="rozeta"), walec(0, 0, 6, 200, 23, "STAL", nazwa="korpus", faza=1.5), walec(0, 0, 200, 232, 15, "STAL")]
    lk = [(0, 0, 232), (0, 0, 380), (0, -14, 432), (0, -52, 462), (0, -98, 472), (0, -144, 460), (0, -176, 424), (0, -187, 370), (0, -187, 330)]
    out += [rura(lk, 8, "CZARNY", n=14, gladz=6, nazwa="wąż")]
    out += [walec(0, -187, 157, 300, 16, "STAL", nazwa="wylewka", r2=14), walec(0, -187, 300, 332, 14, "STAL")]
    out += [pudlo(-6, 6, -178, 0, 206, 218, "STAL", r=2, nazwa="uchwyt wylewki")]
    out += [rura([(20, 0, 120), (30, 0, 120)], 13, "STAL"), rura([(25, 0, 124), (25, 55, 150)], 4.5, "STAL", nazwa="dźwignia"), rura([(-20, 0, 80), (-30, 0, 80)], 10, "STAL", nazwa="pokrętło wody filtrowanej")]
    lo, hi = Obiekt(out).bbox()
    _ogr(out, -30, 30, -203, 57, 0, 480)
    s = 480 / max(c.V[:, 2].max() for c in out)
    for c in out:
        c.V[:, 2] *= s
    return out


@ob("ARM-FILTR-MORION")
def morion(**_):
    return [poducha(-95, 95, -185.5, 185.5, 0, 420, "BIEL", r=22, n=4, podz=80, nazwa="obudowa"), walec_y(0, 330, -185.5, -183, 40, "SZARY", nazwa="znak", plan=False)]


@ob("ARM-ZAWOR-KATOWY")
def zawor(**_):
    return [walec_y(0, 0, -8, 0, 25, "STAL", nazwa="rozeta"), walec_y(0, 0, -50, -6, 10, "STAL"), walec_y(0, 0, -75, -50, 15, "STAL", nazwa="pokrętło"), walec(0, -35, 0, 35, 8, "STAL")]


@ob("ARM-PODEJSCIE-K50")
def podejscie_k(**_):
    return [wyciag(Point(0, 0).buffer(30, quad_segs=10).difference(Point(0, 0).buffer(25, quad_segs=10)), -60, 0, "SZARY", "xz", nazwa="kielich")]


# ================================================================= MEBLE
@ob("MEB-STOL-200")
def stol(**_):
    out = [pudlo(-1000, -0.8, -500, 500, 715, 750, "DAB_LITY", r=4, nazwa="blat"), pudlo(0.8, 1000, -500, 500, 715, 750, "DAB_LITY", r=4, nazwa="blat")]
    out += [pudlo(-800, 800, y - 12, y + 12, 640, 715, "CZARNY", nazwa="rama", plan=False) for y in (-330, 330)]
    tr = Polygon([(-400, 0), (-330, 0), (-250, 640), (250, 640), (330, 0), (400, 0), (300, 715), (-300, 715)])     # nogi trapezowe 80 × 20
    out += [wyciag(tr, s * 700 - 40, s * 700 + 40, "CZARNY", "yz", nazwa="noga", plan=False) for s in (-1, 1)]
    return out


@ob("MEB-KRZ-JENNA")
def krzeslo(**_):
    """Krzesło obrotowe: kubełek tapicerowany, 4 nogi stalowe, obrotnica; gabaryt 50 × 62 × 86, siedzisko 48."""
    out = [poducha(-225, 225, -265, 195, 405, 480, "T2", r=34, puch=10, nazwa="siedzisko", podz=40)]
    b = poducha(-240, 240, 0, 46, 0, 430, "T2", r=22, n=4, podz=34, nazwa="oparcie")
    u, z = b.V[:, 0] / 240, b.V[:, 2] / 430
    b.V[:, 0] *= (1.0 - 0.12 * z ** 2)
    b.V[:, 1] += -120 * np.abs(u) ** 2.4 * (1 - 0.55 * z) + 72 * z ** 1.3 + 180
    b.V[:, 2] += 430 - 26 * np.abs(u) ** 3 * z
    out.append(b)
    out += [walec(0, -30, 375, 408, 95, "CZARNY", nazwa="obrotnica", plan=False), walec(0, -30, 330, 378, 38, "CZARNY", plan=False)]
    for sx in (-1, 1):
        for yk in (-290, 250):
            a = np.array([sx * 233, yk, 0.0])
            out.append(rura([(sx * 30, -30, 356), tuple(a * .80 + [0, -30 * .2, 350]), tuple(a * .88 + [0, -3, 344]), tuple(a * .925 + [0, -2, 322]), tuple(a * .945 + [0, 0, 290]), tuple(a + [0, 0, 8])], 10, "CZARNY", nazwa="noga", plan=False))
            out.append(walec(sx * 233, yk, 0, 8, 13, "GUMA", plan=False))
    return _dopasuj(out, (500, 620, 860))


@ob("MEB-HOKER-65")
def hoker(**_):
    out = [poducha(-205, 205, -215, 175, 590, 650, "T2", r=28, puch=8, nazwa="siedzisko", podz=40)]
    b = poducha(-205, 205, 0, 40, 0, 230, "T2", r=19, n=4, podz=34, nazwa="oparcie")
    u = b.V[:, 0] / 205
    b.V[:, 1] += -95 * np.abs(u) ** 2.4 + 168 + 22 * b.V[:, 2] / 230
    b.V[:, 2] += 650
    out.append(b)
    n = [(-190, -205), (190, -205), (190, 200), (-190, 200)]
    out += [rura([(x * .72, y * .7, 592), (x, y, 0)], 10, "CZARNY", nazwa="noga", plan=False) for x, y in n]
    out += [rura([(a[0] * .9, a[1] * .9, 205), (c[0] * .9, c[1] * .9, 205)], 8, "CZARNY", plan=False) for a, c in zip(n, n[1:] + n[:1])]
    return _dopasuj(out, (430, 450, 880))


@ob("MEB-SOFA-L-300")
def sofa(**_):
    """Sofa 300 × 105 + szezlong do 170 po stronie −x. Tył y = 0; moduły: szezlong 95, 2 × 92,5, boczek 20."""
    T, hs = "T2", 430
    out = [pudlo(x - 14, x + 14, y - 14, y + 14, 0, 110, "CZARNY", nazwa="nóżka", plan=False) for x, y in
           ((-1440, -60), (-1440, -1640), (-620, -1640), (1440, -60), (1440, -990), (-520, -990), (460, -990), (460, -60), (-520, -60))]
    out += [poducha(-1500, -550, -1700, -20, 110, 290, T, r=25, n=3, podz=120, nazwa="podstawa szezlonga"), poducha(-550, 1500, -1050, -20, 110, 290, T, r=25, n=3, podz=120, nazwa="podstawa")]
    out += [poducha(-1495, -553, -1695, -250, 285, hs, T, r=50, puch=14, nazwa="siedzisko szezlonga", podz=70)]
    out += [poducha(a + 3, a + 922, -1045, -250, 285, hs, T, r=50, puch=14, nazwa="siedzisko", podz=70) for a in (-550, 375)]
    out += [poducha(1300, 1500, -1050, -10, 285, 610, T, r=45, nazwa="boczek", podz=70), poducha(-1500, 1300, -150, 0, 285, 700, T, r=45, nazwa="oparcie", podz=90)]
    for a, b in ((-1490, -560), (-545, 370), (380, 1295)):
        p = poducha(a, b, -330, -110, 420, 700, T, r=70, puch=10, nazwa="poduszka oparcia", podz=60)
        p.V[:, 1] += (p.V[:, 2] - 420) * 0.22
        out += [p, poducha(a + 40, b - 40, -215, -95, 690, 850, T, r=45, nazwa="zagłówek", podz=60)]
    for x, y, k in ((-1250, -420, 14), (1130, -430, -16)):                 # poduszki dekoracyjne
        q = poducha(-210, 210, -55, 55, 0, 400, "T3", r=52, nazwa="poduszka", podz=50, plan=False, widok=False)
        q.V[:, 1] *= 1 - 0.55 * np.maximum(np.abs(q.V[:, 0] / 210), np.abs(q.V[:, 2] / 200 - 1)) ** 3
        q.V[:, 1] += q.V[:, 2] * 0.30
        out += przesun(obroc([q], "z", k), (x, y - 60, hs - 12))
    for c in out:
        c.V[:, 1] = np.minimum(c.V[:, 1], 0)
    return out


@ob("MEB-STOLIK-120")
def stolik(**_):
    return [wyciag(zaokr(-600, -350, 600, 350, 120), 372, 400, "DAB_LITY", nazwa="blat"), wyciag(zaokr(-330, -170, 330, 170, 90), 0, 20, "CZARNY", nazwa="podstawa", plan=False),
            pudlo(-230, 230, -14, 14, 20, 372, "CZARNY", r=3, nazwa="noga", plan=False), pudlo(-14, 14, -110, 110, 20, 372, "CZARNY", r=3, nazwa="noga", plan=False)]


@ob("MEB-FOTEL-OBR")
def fotel(**_):
    out = [walec(0, 0, 0, 14, 250, "CZARNY", nazwa="podstawa", plan=False), walec(0, 0, 14, 190, 36, "CZARNY", plan=False)]
    out += [poducha(-285, 285, -400, 190, 190, 420, "T2", r=70, puch=12, nazwa="siedzisko", podz=55)]
    b = poducha(-620, 620, -50, 50, 0, 560, "T2", r=46, n=4, podz=45, nazwa="oparcie kubełkowe")
    u, z = b.V[:, 0] / 620, b.V[:, 2] / 560
    a = u * math.radians(118)                                              # zawinięcie oparcia wokół siedziska
    R = 328 + b.V[:, 1] * .9 + 8 * z
    obn = 190 * np.clip(np.abs(u) - 0.30, 0, 1) ** 1.2 * z
    b.V = np.stack([R * np.sin(a), R * np.cos(a) - 6, 235 + b.V[:, 2] - obn], 1)
    out.append(b)
    return _dopasuj(out, (760, 780, 800))


@ob("MEB-RTV-245")
def rtv(**_):
    """Szafka RTV 2450 × 450 × 450: korpus dąb, 4 fronty (2 uchylne środkowe = sprzęt), nóżki 100, wentylacja w plecach."""
    dl, gl, h = 2450, 450, 450
    x0 = -dl / 2
    out = [pudlo(x0, -x0, -gl + 22, 0, h - 22, h, "F2", r=1, nazwa="wieniec górny"), pudlo(x0, -x0, -gl + 22, 0, 100, 122, "F2", r=1, nazwa="wieniec dolny")]
    out += [pudlo(x0 + a, x0 + a + 22, -gl + 22, 0, 122, h - 22, "F2", nazwa="bok") for a in (0, dl - 22)]
    out += [pudlo(x0 + k * dl / 4 - 9, x0 + k * dl / 4 + 9, -gl + 40, -12, 122, h - 22, "F3", nazwa="przegroda", plan=False, widok=False) for k in (1, 2, 3)]
    out += [pudlo(x0 + k * dl / 4 + 1.5, x0 + (k + 1) * dl / 4 - 1.5, -gl, -gl + 19, 101.5, h - 24, "F2", r=1, nazwa=f"front {k + 1}", plan=False) for k in range(4)]
    out += [pudlo(x - 18, x + 18, y - 18, y + 18, 0, 100, "CZARNY", nazwa="nóżka", plan=False) for x in (x0 + 80, 0, -x0 - 80) for y in (-gl + 60, -50)]
    out += [pudlo(x0 + 30, -x0 - 30, -gl + 48, -gl + 60, 30, 100, "F2", nazwa="blenda", plan=False)]
    return out


@ob("MEB-ZAB-TV")
def zab_tv(**_):
    dl, g, h = 2450, 80, 1650
    out = [pudlo(-dl / 2 + k * dl / 4 + (1 if k else 0), -dl / 2 + (k + 1) * dl / 4 - (1 if k < 3 else 0), -g, -g + 19, 0, h, "F2", r=.6, nazwa="panel") for k in range(4)]
    out += [pudlo(a, b, -g + 19, 0, 40, h - 40, "F3", plan=False, widok=False) for a, b in ((-dl / 2 + 12, -dl / 2 + 60), (dl / 2 - 60, dl / 2 - 12))]
    out += [pudlo(-dl / 2 + 60, dl / 2 - 60, -g + 22, -g + 40, a, b, "LED", nazwa="LED", plan=False, widok=False) for a, b in ((h - 16, h - 8), (8, 16))]
    return out


@ob("MEB-REGAL-SP")
def regal(szer=680, gl=400, polki=(400, 750, 1100, 1450, 1800, 2150), **_):
    x = szer / 2
    out = [pudlo(-x, -x + 18, -gl, 0, 0, polki[-1] + 20, "F3", nazwa="bok"), pudlo(x - 18, x, -gl, 0, 0, polki[-1] + 20, "F3", nazwa="bok")]
    return out + [pudlo(-x + 18, x - 18, -gl, 0, z - 9, z + 9, "F3", nazwa="półka") for z in polki] + [pudlo(-x + 18, x - 18, -gl + 40, 0, 60, 78, "F3", nazwa="dno")]


# ================================================================= RTV
@ob("RTV-TV98")
def tv(**_):
    return [pudlo(-1090.5, 1090.5, -47.4, -26, 0, 1244, "CZARNY", r=3, nazwa="obudowa"), pudlo(-1082, 1082, -48, -46, 10, 1236, "EKRAN", nazwa="ekran", plan=False),
            pudlo(-320, 320, -27, 0, 400, 840, "CZARNY", nazwa="wieszak VESA 600 × 400")]


@ob("RTV-AMPL-DENON")
def ampl(**_):
    return [pudlo(-217, 217, -160, 169.5, 12, 151, "CZARNY", r=2, nazwa="korpus"), pudlo(-217, 217, -164, -158, 12, 151, "CZARNY", r=2, nazwa="front"),
            pudlo(-85, 85, -165.5, -163, 95, 130, "EKRAN", plan=False), *[walec_y(x, 92, -169.5, -164, 27, "GRAFIT", nazwa="pokrętło") for x in (-165, 165)],
            *[walec(x, y, 0, 12, 24, "GUMA", plan=False) for x in (-170, 170) for y in (-120, 130)]]


@ob("RTV-KOLUMNA")
def kolumna(**_):
    """Kolumna 3-drożna: skrzynia, przednia płyta z otworami, wklęsłe membrany z gumowym zawieszeniem i nakładką przeciwpyłową."""
    gl = ((905, 30), (790, 82), (610, 82), (430, 82))
    plyta = box(-109, 21, 109, 999).difference(unary_union([Point(0, z).buffer(r, quad_segs=14) for z, r in gl]))
    out = [pudlo(-110, 110, -140, 165, 20, 1000, "CZARNY", r=4, nazwa="obudowa"), wyciag(plyta, -160, -139.5, "CZARNY", "xz", nazwa="płyta przednia", plan=False), pudlo(-105, 105, -150, 155, 0, 20, "CZARNY", nazwa="cokół", plan=False, widok=False)]
    for z, r in gl:
        d = lambda prof, mat, n: out.append(toczony(0, 0, prof, mat, n=40, nazwa=n, os="y", plan=False).T(None, (0, 0, z)))
        pier = lambda a, b, y0, y1, mat, n: out.append(wyciag(Point(0, z).buffer(a, quad_segs=16).difference(Point(0, z).buffer(b, quad_segs=16)), y0, y1, mat, "xz", nazwa=n, plan=False))
        pier(r + 4, r - 5, -164, -159.8, "GRAFIT", "pierścień montażowy")
        if r > 40:
            pier(r - 4, r - 16, -159.5, -150, "GUMA", "zawieszenie")
            d([(.02, -141.5), (22, -142), (r - 15, -157), (r - 15, -154), (22, -139.6), (.02, -139.6)], "GRAFIT", "membrana")
            d([(.02, -152), (14, -149), (21, -142.5), (21, -139.8), (.02, -139.8)], "GUMA", "nakładka przeciwpyłowa")
        else:
            d([(.02, -156), (9, -154), (14, -148), (r - 4, -146), (r - 4, -139.8), (.02, -139.8)], "GRAFIT", "kopułka wysokotonowa")
    return out


# ================================================================= OŚWIETLENIE
def _pierscien(r1, r0, z0, z1, mat, **kw):
    return wyciag(Point(0, 0).buffer(r1, quad_segs=10).difference(Point(0, 0).buffer(r0, quad_segs=10)), z0, z1, mat, **kw)


@ob("OSW-DL-36", "OSW-DL-60", "OSW-DL-24")
def downlight(**_):
    """Tuba natynkowa Ø 83 × 120 z cofniętym źródłem (P-229: parter bez puszek w stropie)."""
    return [_pierscien(41.5, 33, -120, 0, "BIEL", nazwa="obudowa"), walec(0, 0, -72, -68, 33, "CZARNY", n=28, nazwa="przesłona", plan=False, widok=False),
            walec(0, 0, -76, -72, 20, "LED", n=20, nazwa="LED", widok=False)]


@ob("OSW-SPOT-20")
def spot(**_):
    return [_pierscien(41.5, 30, -120, 0, "BIEL", nazwa="obudowa"), walec(0, 0, -62, -58, 30, "CZARNY", nazwa="głowica", plan=False, widok=False), walec(0, 6, -66, -62, 17, "LED", n=20, widok=False)]


@ob("OSW-TUBA-140", "OSW-TUBA-130")
def tuba(id="OSW-TUBA-140", **_):
    """Smukła lampa liniowa: rura Ø 32 z kloszem opalowym od dołu (P3)."""
    dl = int(id[-3:]) * 10
    return [walec_x(0, 18, -dl / 2, dl / 2, 16, "CZARNY", n=32, nazwa="profil"), pudlo(-dl / 2 + 8, dl / 2 - 8, -10, 10, 0, 6, "LED", r=2, nazwa="klosz", plan=False)]


@ob("OSW-KLOSZ-60")
def klosz60(**_):
    """Płaski klosz-soczewka Ø 60 × 18 z tkaniny (P3, nad stołem), od dołu opal."""
    z = [(1, 180), (70, 177), (160, 160), (235, 130), (282, 96), (300, 66), (292, 36), (262, 12), (240, 6)]
    w = [(x - 4 if x > 10 else 1, y - 3) for x, y in z[::-1]]
    return [toczony(0, 0, ([(a, b) for a, b in z] + [(236, 6)] + [(max(.5, a), b) for a, b in w[1:]])[::-1], "KLOSZ", n=56, nazwa="klosz z tkaniny"), walec(0, 0, 8, 12, 238, "LED", n=56, nazwa="klosz dolny", plan=False),
            walec(0, 0, 176, 184, 22, "CZARNY", n=28, nazwa="oprawka", plan=False)]


@ob("OSW-LIN-160", "OSW-LIN-150", "OSW-LIN-130")
def liniowa(id="OSW-LIN-160", **_):
    dl = int(id[-3:]) * 10
    return [pudlo(-dl / 2, dl / 2, -30, 30, 6, 60, "CZARNY", r=3, nazwa="profil"), pudlo(-dl / 2 + 6, dl / 2 - 6, -22, 22, 0, 7, "LED", nazwa="klosz", plan=False)]


@ob("OSW-NAT-56")
def natynk(**_):
    return [pudlo(-280, 280, -40, 40, -50, 0, "BIEL", r=4, nazwa="korpus"), pudlo(-272, 272, -34, 34, -60, -49, "LED", r=3, nazwa="klosz", plan=False)]


@ob("OSW-LAMPA-PODL")
def lampa_podl(**_):
    return [walec(0, 0, 0, 18, 140, "CZARNY", faza=3, nazwa="podstawa"), rura([(0, 90, 18), (0, 90, 1330), (0, 70, 1420), (0, 0, 1460)], 8, "CZARNY", gladz=6, nazwa="ramię", plan=False),
            toczony(0, 0, [(160, 1240), (112, 1480), (40, 1500), (38, 1496), (109, 1476), (157, 1242)], "T1", nazwa="klosz"), toczony(0, 0, [(.1, 1330), (28, 1345), (32, 1375), (20, 1405), (.1, 1412)], "LED", n=20, plan=False, widok=False)]


# ================================================================= OSPRZĘT
def _ramka55(n, rozst=71, mat="OSPRZET"):
    w = 90 + (n - 1) * rozst
    return pudlo(-w / 2, w / 2, -8, 0, -45, 45, mat, r=3, nazwa="ramka"), [(-(n - 1) / 2 + k) * rozst for k in range(n)]


def _gniazdo(x):
    out = [pudlo(x - 27.5, x + 27.5, -10.5, -7, -27.5, 27.5, "OSPRZET", r=1.5, nazwa="klucz", plan=False)]
    pier = Point(x, 0).buffer(20.5, quad_segs=10).difference(Point(x, 0).buffer(19, quad_segs=10))
    out += [wyciag(pier, -12, -10, "OSPRZET", "xz", plan=False), walec_y(x, 0, -11, -10.4, 19, "SZARY", plan=False)]
    return out + [walec_y(x + dx, 0, -11.3, -10.9, 2.6, "GUMA", n=10, plan=False) for dx in (-9.5, 9.5)] + [walec_y(x, 11, -12, -10.9, 2.4, "STAL", n=10, plan=False)]


@ob("EL-GN1", "EL-GN2", "EL-GN4")
def gniazdo(id="EL-GN1", **_):
    r, xs = _ramka55({"EL-GN1": 1, "EL-GN2": 2, "EL-GN4": 4}[id])
    return [r] + [_gniazdo(x) for x in xs]


@ob("EL-LAN2")
def lan(**_):
    r, _x = _ramka55(1)
    return [r, pudlo(-27.5, 27.5, -11.6, -7, -27.5, 27.5, "OSPRZET", r=1.5, plan=False)] + [pudlo(x - 8, x + 8, -12, -11.4, -12, 4, "GUMA", plan=False) for x in (-13, 13)]


@ob("EL-KL")
def klawisze(klaw=2, mat="OSPRZET", kolumny=None, moduly=None, **_):
    """moduly: [[dx, dz, liczba klawiszy], …] względem punktu; 0 = pole czujnika, który ma własny punkt (P-332)."""
    if moduly:
        xs, zs = [q[0] for q in moduly], [q[1] for q in moduly]
        cz = [pudlo(min(xs) - 45, max(xs) + 45, -8.4, 0, min(zs) - 45, max(zs) + 45, mat, r=3, nazwa="ramka")]
        for dx, dz, n in moduly:
            wr = max(1, n // 2)
            b = 55 / wr
            cz += [pudlo(dx - 27.5 + (i // wr) * 27.5 + .5, dx + (i // wr) * 27.5 - .5, -12, -7, dz + 27.5 - (i % wr + 1) * b + .5, dz + 27.5 - (i % wr) * b - .5, mat, r=1.5, nazwa="klawisz", plan=False) for i in range(n)]
        return cz
    r, _x = _ramka55(1, mat=mat)
    kol = kolumny or (2 if klaw > 1 else 1)
    wr = math.ceil(klaw / kol)
    a, b = 55 / kol, 55 / wr
    return [r] + [pudlo(-27.5 + (i % kol) * a + .6, -27.5 + (i % kol + 1) * a - .6, -12, -7, 27.5 - (i // kol + 1) * b + .6, 27.5 - (i // kol) * b - .6, mat, r=1.5, nazwa="klawisz", plan=False)
                  for i in range(klaw)]


@ob("EL-PANEL-8")
def panel8(wpust=False, **_):
    """Panel dotykowy 8″ PoE (200 × 125) wpuszczony w płytę meblową, ramka 2 mm przed licem (P4)."""
    if wpust:
        return [pudlo(-103, 103, -2, 36, -65.5, 65.5, "CZARNY", r=1, nazwa="ramka"), pudlo(-95, 95, -2.8, -1.5, -58, 58, "EKRAN", nazwa="ekran", plan=False)]
    return [pudlo(-100, 100, -24, 0, -62.5, 62.5, "CZARNY", r=4, nazwa="obudowa"), pudlo(-93, 93, -25, -23, -56, 56, "EKRAN", nazwa="ekran", plan=False)]


@ob("MEB-LEGOWISKO-100")
def legowisko100(**_):
    """Legowisko do wnęki pod schodami 98 × 78 × 14: płaski materac z niskim rantem z trzech stron, pokrowiec zdejmowany."""
    return [poducha(-490, 490, -390, 390, 0, 90, "T2", r=45, puch=6, nazwa="materac"), poducha(-490, 490, 290, 390, 30, 140, "T3", r=45, nazwa="rant tył"),
            poducha(-490, -390, -300, 300, 30, 140, "T3", r=45, nazwa="rant L"), poducha(390, 490, -300, 300, 30, 140, "T3", r=45, nazwa="rant P")]


@ob("EL-PANEL-10")
def panel(wpust=False, **_):
    if wpust:                                                                # P3: tablet wpuszczony w stały panel meblowy, ramka 2 mm przed licem
        return [pudlo(-128, 128, -2, 40, -85, 85, "CZARNY", r=1, nazwa="ramka"), pudlo(-122, 122, -2.8, -1.5, -79, 79, "EKRAN", nazwa="ekran", plan=False)]
    return [pudlo(-130, 130, -23, 0, -87.5, 87.5, "CZARNY", r=4, nazwa="obudowa"), pudlo(-122, 122, -25, -22, -80, 80, "EKRAN", nazwa="ekran", plan=False)]


@ob("EL-PUSZKA-3F")
def puszka3f(**_):
    return [pudlo(-42.5, 42.5, -30, 0, -42.5, 42.5, "SZARY", r=4, nazwa="puszka")]


@ob("EL-CZUJNIK")
def czujnik(mat="OSPRZET", pod_klawiszem=False, **_):
    if pod_klawiszem:                                                        # P-333: czujnik w puszce za klawiszem albo w skrzynce wywiewu, z zewnątrz niewidoczny
        return [walec(0, 30, -4, 4, 4, "SZARY", n=8, nazwa="czujnik w puszce", plan=False)]
    r, _x = _ramka55(1, mat=mat)
    return [r, pudlo(-27.5, 27.5, -14.8, -7, -27.5, 27.5, mat, r=2, plan=False)] + [pudlo(-18, 18, -15, -14.6, z, z + 1.6, "SZARY", plan=False) for z in range(-14, 16, 5)]


@ob("EL-PIR")
def pir(**_):
    return [pudlo(-32.5, 32.5, -42, 0, -60, 60, "BIEL", r=10, nazwa="obudowa"), pudlo(-25, 25, -50, -38, -35, 22, "BIEL", r=5, nazwa="soczewka")]


@ob("EL-KONTAKTRON")
def kontaktron(**_):
    return [pudlo(-20, 20, -15, 0, -7.5, 7.5, "BIEL", r=2, nazwa="czujnik")]


@ob("EL-ZALANIE")
def zalanie(**_):
    return [walec(0, 0, 4, 25, 30, "BIEL", faza=3, nazwa="czujnik"), *[walec(x, y, 0, 4, 3, "STAL", n=8, plan=False) for x, y in ((-12, 0), (12, 0))]]


@ob("TT-GLOSNIK-200")
def glosnik(**_):
    return [walec(0, 0, -95, 0, 115, "BIEL", n=48, nazwa="obudowa natynkowa"), walec(0, 0, -98, -95, 104, "GRAFIT", n=48, nazwa="maskownica", plan=False)]


@ob("TT-AP")
def ap(**_):
    return [toczony(0, 0, [(60, -46), (95, -38), (103, -18), (100, 0)], "BIEL", n=40, nazwa="AP")]


@ob("TT-ZIGBEE")
def zigbee(**_):
    return [pudlo(-45, 45, -45, 45, -30, 0, "BIEL", r=8, nazwa="koordynator")]


@ob("TT-CZUJKA-SUF")
def czujka(**_):
    return [toczony(0, 0, [(30, -50), (44, -42), (50, -18), (55, -14), (55, 0)], "BIEL", nazwa="czujka")]


@ob("TT-OBECNOSC")
def obecnosc(**_):
    return [toczony(0, 0, [(12, -35), (28, -28), (38, -10), (40, 0)], "BIEL", nazwa="czujnik")]


# ================================================================= ROZDZIELNICE I AUTOMATYKA
@ob("EL-APARAT-1M", "EL-APARAT-4M")
def aparat(id="EL-APARAT-1M", **_):
    w = 72 if id.endswith("4M") else 18
    return [pudlo(-w / 2, w / 2, -58, 0, 0, 85, "BIEL", r=1, nazwa="korpus"), pudlo(-w / 2, w / 2, -64, -50, 20, 65, "BIEL", r=1), pudlo(-5, 5, -70, -62, 36, 54, "GRAFIT", nazwa="dźwignia")]


@ob("EL-ROZDZ-RAUT", "EL-ROZDZ-POD")
def rozdzielnica(id="EL-ROZDZ-RAUT", **_):
    w, d, h, pola = (550, 160, 800, 1) if id == "EL-ROZDZ-POD" else (1100, 250, 1450, 2)
    out = [pudlo(-w / 2, w / 2, -d + 20, 0, 0, h, "BIEL", r=2, nazwa="obudowa")]
    pw = w / pola
    for p in range(pola):
        a = -w / 2 + p * pw
        out.append(pudlo(a + 3, a + pw - 3, -d + 4, -d + 20, 4, h - 4, "BIEL", r=2, nazwa="drzwi"))
        z0 = a + pw - 34 if p == 0 else a + 20
        out.append(pudlo(z0, z0 + 14, -d, -d + 8, h / 2 - 50, h / 2 + 50, "GRAFIT", r=2, nazwa="zamek"))
    return out


@ob("AUT-BONEIO-24x16")
def boneio(**_):
    out = [pudlo(-135, 135, -45, 0, 0, 110, "GRAFIT", r=1.5, nazwa="obudowa"), pudlo(-135, 135, -59, -44, 32, 78, "GRAFIT", r=1.5, nazwa="front")]
    out += [pudlo(-130 + 16.2 * k, -117 + 16.2 * k, -58, -44, z, z + 16, "SZARY", nazwa="zacisk", plan=False) for k in range(16) for z in (6, 88)]
    return out + [pudlo(60, 120, -60, -58, 40, 70, "EKRAN", nazwa="OLED", plan=False)] + [pudlo(-120 + 10 * k, -116 + 10 * k, -60, -58, 52, 56, "LED", plan=False) for k in range(16)]


@ob("AUT-BONEIO-32x10A", "AUT-BONEIO-DIM8")
def boneio_esp(id="AUT-BONEIO-32x10A", **_):
    """Obudowa DIN z gniazdami wtyków u góry i u dołu, stopień z wyświetlaczem, diody kanałów."""
    b, h, n = (108, 123, 16) if id.endswith("10A") else (63, 108, 8)
    out = [pudlo(-b, b, -43, 0, 8, h - 8, "GRAFIT", r=1.5, nazwa="obudowa"), pudlo(-b, b, -57, -42, 34, h - 34, "GRAFIT", r=1.5, nazwa="front")]
    p = (2 * b - 8) / n
    out += [pudlo(-b + 4 + p * k + .6, -b + 4 + p * (k + 1) - .6, -40, -10, z, z + 18, "SZARY", nazwa="wtyk", plan=False) for k in range(n) for z in (0, h - 18)]
    out.append(pudlo(b - 44, b - 10, -57.6, -56, h / 2 - 10, h / 2 + 10, "EKRAN", nazwa="wyświetlacz", plan=False) if b > 100 else pudlo(b - 20, b - 12, -57.6, -56, h / 2 - 4, h / 2 + 4, "EKRAN", nazwa="przycisk", plan=False))
    return out + [pudlo(-b + 10 + 7 * k, -b + 13 + 7 * k, -57.8, -56, h / 2 - 2, h / 2 + 1, "LED", nazwa="dioda", plan=False) for k in range(n)]


@ob("TT-RACK-22U")
def rack(**_):
    return [pudlo(-300, 300, -575, 0, 20, 1100, "CZARNY", r=2, nazwa="obudowa"), ramka(-300, 300, 20, 1100, 28, -600, -576, "CZARNY", nazwa="drzwi"),
            pudlo(-272, 272, -592, -588, 48, 1072, "SZKLO", nazwa="szyba", plan=False), pudlo(-300, 300, -600, 0, 0, 20, "CZARNY", nazwa="cokół")]


# ================================================================= TECHNIKA
@ob("TE-NAWIEW")
def nawiew(**_):
    return [_pierscien(82.5, 62, -8, 0, "BIEL", nazwa="pierścień"), toczony(0, 0, [(40, -40), (58, -34), (52, -18), (12, -12), (12, 0)], "BIEL", nazwa="talerz")]


@ob("TE-AHU-Q600")
def ahu(**_):
    return [pudlo(-362.5, 362.5, -566, 0, 0, 809, "BIEL", r=8, nazwa="korpus"), pudlo(-355, 355, -569, -560, 300, 800, "SZARY", r=3, plan=False, nazwa="pokrywa"), pudlo(-80, 80, -570, -566, 330, 400, "EKRAN", plan=True),
            *[walec(x, y, 809, 850, 90, "GRAFIT", nazwa="króciec Ø180") for x in (-240, 240) for y in (-150, -420)]]


@ob("TE-PC-12")
def pc(**_):
    return [pudlo(-300, 300, -606, 0, 20, 1500, "BIEL", r=6, nazwa="korpus"), pudlo(-296, 296, -619, -604, 24, 900, "BIEL", r=4), pudlo(-296, 296, -619, -604, 906, 1496, "CZ_SZKLO", r=4, plan=False),
            pudlo(-280, 280, -580, -20, 0, 20, "GUMA", plan=False, widok=False), pudlo(-70, 70, -620, -617, 1250, 1330, "EKRAN", plan=False)]


@ob("TE-ZAS-400")
def zasobnik(**_):
    return [toczony(0, 0, [(330, 0), (350, 20), (350, 1770), (330, 1795), (60, 1800)], "BIEL", n=48, nazwa="płaszcz"), *[walec_y(0, z, -350, -335, 24, "STAL", plan=False) for z in (250, 700, 1200, 1600)]]


# ================================================================= DEKORACJE
@ob("DEK-FIKUS")
def fikus(h=1800, r=400, ziarno=7, **_):
    """Fikus dębolistny: pień i liście lirowate na spirali filotaksji (137,5°)."""
    rnd = random.Random(ziarno)
    out = [toczony(0, 0, [(120, 0), (165, 20), (185, 330), (172, 330), (150, 40)], "CZARNY", n=44, nazwa="donica"), walec(0, 0, 295, 300, 170, "ZIEMIA", n=32, nazwa="podłoże")]
    out.append(rura([(0, 0, 300), (18, 8, 700), (-8, 14, 1050), (10, -6, 1420), (4, 4, 1640)], 13, "KORA", n=10, gladz=5, nazwa="pień", plan=False))
    LV, LF = [], []
    for i in range(40):
        t = i / 39
        z, a = 640 + t * 1010, math.radians(137.5 * i + rnd.uniform(-12, 12))
        dl, og, wz = rnd.uniform(250, 330) * (1 - .25 * t), rnd.uniform(40, 90), math.radians(rnd.uniform(18, 44) + 22 * t)
        u = np.linspace(0, 1, 9)
        sz = dl * .34 * (np.sin(math.pi * np.clip(u, .001, .999) ** .8) ** .8) * (1 + .22 * np.sin(u * 9)) + 1.5
        b = len(LV)
        for k, uu in enumerate(u):
            s = og + dl * uu
            zz, rr = z + math.sin(wz) * s - .33 * dl * uu ** 2 * math.cos(wz), math.cos(wz) * s
            LV += [(rr * math.cos(a) - q * sz[k] * math.sin(a), rr * math.sin(a) + q * sz[k] * math.cos(a), zz + abs(q) * sz[k] * .22) for q in (-1, 0, 1)]
        for k in range(len(u) - 1):
            for q in (0, 1):
                p = b + k * 3 + q
                LF += [(p, p + 3, p + 4), (p, p + 4, p + 1)]
    lv = np.array(LV)
    f = np.minimum(1, (r - 1) / np.maximum(np.hypot(lv[:, 0], lv[:, 1]), 1))
    lv[:, 0] *= f
    lv[:, 1] *= f
    lv[:, 2] = np.minimum(lv[:, 2], h)
    out.append(Czesc(lv, LF, "LISC", "liście", plan=False, widok=True, gladka=True))
    for q in (0, 1, 2):                                                    # symbol korony w rzucie (nie wchodzi do 3D)
        k = _pierscien(r - q * 110, r - q * 110 - 3, h - 1, h, "LISC", nazwa="symbol korony", widok=False)
        k.symbol = True
        out.append(k)
    return out


@ob("DEK-MISA")
def misa(**_):
    return [toczony(0, 0, [(55, 0), (70, 4), (135, 50), (160, 90), (152, 90), (126, 52), (60, 12)], "DAB_LITY", n=48, nazwa="misa")]


@ob("DEK-WAZON")
def wazon(**_):
    rnd = random.Random(3)
    out = [toczony(0, 0, [(45, 0), (72, 40), (78, 120), (40, 220), (34, 260), (29, 260), (34, 222), (70, 120)], "CERAM", n=40, nazwa="wazon")]
    for i in range(8):
        a, rr = i * 0.785 + rnd.uniform(-.2, .2), rnd.uniform(110, 148)
        out.append(rura([(0, 0, 200), (rr * .4 * math.cos(a), rr * .4 * math.sin(a), 400), (rr * math.cos(a), rr * math.sin(a), rnd.uniform(540, 618))], 1.8, "KORA", n=6, gladz=4, nazwa="gałąź", plan=False))
    return _dopasuj(out, (300, 300, 620), limit=0.2)


# ================================================================= KUCHNIA P1
@ob("ARM-SORT-FLEXON80")
def sortownik(**_):
    """Trzy kubły w ramie (30 + 19 + 16 l), pokrywa systemowa; szer. 762, gł. 400, wys. 330."""
    out = [pudlo(-381, 381, -200, 200, 0, 8, "SZARY", r=2, nazwa="rama")]
    x = -381
    for sz in (318, 222, 222):
        g0, g1 = zaokr(x + 3, -197, x + sz - 3, 197, 22), zaokr(x + 6, -194, x + sz - 6, 194, 20)
        out += [wyciag(g0.difference(g1), 8, 312, "GRAFIT", nazwa="kubeł"), wyciag(g1, 8, 14, "GRAFIT", nazwa="dno kubła"), wyciag(zaokr(x + 1, -199, x + sz - 1, 199, 24).difference(g1), 306, 318, "SZARY", nazwa="obrzeże"),
                rura([(x + 20, -60, 316), (x + 20, 0, 326), (x + 20, 60, 316)], 4, "SZARY", nazwa="uchwyt kubła")]
        x += sz
    return _dopasuj(out, (762, 400, 330))


@ob("ARM-SYFON-PLASKI")
def syfon(**_):
    """z = 0 w osi podejścia kanalizacji; tył y = 0 przy ścianie. Odpływ zlewu przy y = −280, z = 240."""
    out = [walec(0, -280, 205, 240, 42, "SZARY", nazwa="sitko"), rura([(0, -280, 215), (0, -280, 175), (0, -250, 160), (0, -70, 150), (0, -38, 138), (0, -38, 40), (0, -30, 10), (0, 0, 0)], 20, "BIEL", gladz=4, nazwa="syfon płaski")]
    out += [toczony(0, -280, [(60, 238), (60, 240)], "STAL", nazwa="kołnierz")]
    return _dopasuj(out, (120, 330, 260), limit=.15) if False else _ogr(out, -60, 60, -330, 0, -20, 240)


@ob("TE-KN-160")
def nawiew_komp(**_):
    """Talerz ścienny Ø210 w osi z = 0, ściana y = 0."""
    return [wyciag(Point(0, 0).buffer(105, quad_segs=14).difference(Point(0, 0).buffer(78, quad_segs=14)), -12, 0, "BIEL", "xz", nazwa="pierścień"), toczony(0, 0, [(.02, -45), (60, -43), (72, -34), (62, -28), (14, -22), (14, 0)], "BIEL", n=36, nazwa="talerz", os="y")]


@ob("MEB-MISKI-PIES")
def miski_psa(**_):
    out = [pudlo(-220, 220, -240, 0, 60, 78, "DAB_LITY", r=2, nazwa="blat podstawki")] + [pudlo(x - 9, x + 9, -230, -10, 0, 60, "DAB_LITY", nazwa="noga") for x in (-205, 205)]
    for x in (-105, 105):
        out += [toczony(x, -120, [(60, 34), (84, 44), (92, 88), (96, 90), (88, 90), (78, 48), (.1, 44)], "STAL", n=36, nazwa="miska")]
    return out


@ob("DEK-KUBKI")
def kubki(**_):
    out = [wyciag(zaokr(-115, -75, 115, 75, 18), 0, 8, "DAB_LITY", nazwa="taca")]
    for x, y in ((-62, 20), (18, -22), (72, 34)):
        out += [toczony(x, y, [(22, 8), (34, 30), (37, 78), (34, 78), (31, 32), (.1, 14)], "CERAM", n=32, nazwa="filiżanka"), rura([(x + 34, y, 66), (x + 46 if x < 60 else x + 43, y, 60), (x + 46 if x < 60 else x + 43, y, 36), (x + 32, y, 30)], 4, "CERAM", gladz=4, nazwa="ucho")]
    out.append(toczony(-64, 20, [(22, 78), (34, 84), (36, 95), (33, 95), (.1, 86)], "CERAM", n=32, nazwa="filiżanka"))
    return _ogr(out, -115, 115, -75, 75, 0, 95)


@ob("DEK-DESKA")
def deski(**_):
    """Deska do krojenia leżąca na blacie, nóż."""
    return [wyciag(zaokr(-210, -140, 210, 140, 22).difference(Point(180, 0).buffer(12)), 0, 24, "DAB_LITY", nazwa="deska"), pudlo(-120, -10, 92, 112, 24, 40, "CZARNY", r=6, nazwa="rękojeść noża"), pudlo(-10, 160, 90, 114, 28, 31, "STAL", nazwa="ostrze")]


@ob("DEK-ZIOLA")
def ziola(**_):
    rnd, out = random.Random(5), []
    for x, h in ((-82, 1.0), (72, .86)):
        out += [toczony(x, -65, [(40, 0), (52, 92), (55, 94), (55, 104), (48, 104), (44, 88), (.1, 86)], "CERAM", n=32, nazwa="doniczka"), walec(x, -65, 84, 90, 45, "ZIEMIA", nazwa="ziemia")]
        V, F = [], []
        for i in range(150):
            a, r, z = rnd.uniform(0, 6.283), rnd.uniform(0, 48) , rnd.uniform(96, 255 * h)
            r *= .55 + .55 * math.sin((z - 80) / 175 * 2.2)
            c = np.array([x + r * math.cos(a), -65 + r * math.sin(a), z]); u = np.array([math.cos(a), math.sin(a), rnd.uniform(-.1, .6)]); u /= np.linalg.norm(u); w = np.cross(u, [0, 0, 1]); w /= np.linalg.norm(w)
            L, S_ = rnd.uniform(16, 26), rnd.uniform(7, 11); b = len(V); V += [c - u * L * .3, c + w * S_, c + u * L, c - w * S_]; F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        V = np.clip(np.array(V), (-140, -130, 80), (140, 0, 260))
        out.append(Czesc(V, F, "ZIOLA", "zioła", plan=True, widok=True, gladka=True))
    return out


@ob("DEK-OWOCE")
def owoce(**_):
    out = [toczony(0, 0, [(60, 0), (78, 5), (140, 50), (160, 84), (154, 84), (132, 54), (70, 14), (.1, 12)], "CERAM", n=56, nazwa="misa")]
    for x, y, z, r, m in ((-62, -20, 74, 38, "JABLKO"), (22, -66, 72, 37, "CYTRYNA"), (66, 18, 74, 38, "JABLKO"), (-18, 62, 73, 37, "CYTRYNA"), (2, 0, 112, 38, "JABLKO")):
        out.append(toczony(x, y, [(.1, z - r * .9), (r * .6, z - r * .78), (r, z - r * .05), (r * .78, z + r * .7), (r * .3, z + r * .92), (.1, z + r * .84)], m, n=28, nazwa="owoc"))
    return _dopasuj(out, (320, 320, 150))


@ob("DEK-WITRYNA")
def witryna_zaw(**_):
    """Półki witryny na +18, +448, +898, +1348 nad blatem (z = 0 — wierzch blatu)."""
    from .zawartosc import miska, szklanka, talerz
    out = []
    P = (19, 449, 899, 1349)
    kiel = lambda x, y, z, h=190, r=34: toczony(x, y, [(30, z), (30, z + 3), (4, z + 8), (4, z + h * .5), (r * .6, z + h * .58), (r, z + h * .78), (r * .82, z + h), (r * .78, z + h), (r * .94, z + h * .78), (.1, z + h * .6)], "SZKLO", n=24, nazwa="kieliszek")
    out += [toczony(-300, -140, [(48, P[0]), (62, P[0] + 60), (24, P[0] + 190), (30, P[0] + 235), (27, P[0] + 235), (20, P[0] + 190), (56, P[0] + 60), (.1, P[0] + 8)], "SZKLO", n=36, nazwa="karafka"), toczony(-120, -120, [(40, P[0]), (70, P[0] + 90), (40, P[0] + 200), (46, P[0] + 215), (42, P[0] + 215), (34, P[0] + 200), (.1, P[0] + 20)], "CERAM", n=36, nazwa="wazon")]
    out += [c for c in talerz(150, -125, 104, 6, P[0])] + [miska(350, -125, 92, 80, P[0] + i * 18) for i in range(3)]
    out += [kiel(-390 + 88 * i, -80 - 95 * j, P[1]) for i in range(10) for j in (0, 1) if abs(i - 4.5) > 1]
    out += [szklanka(-380 + 84 * i, -90, 34, 120, P[2]) for i in range(4)] + talerz(90, -125, 108, 8, P[2]) + talerz(330, -125, 92, 8, P[2])
    out += [miska(-280, -125, 100, 120, P[3]), toczony(0, -125, [(50, P[3]), (84, P[3] + 90), (30, P[3] + 260), (40, P[3] + 300), (36, P[3] + 300), (.1, P[3] + 40)], "CERAM", n=36, nazwa="wazon"), miska(280, -125, 96, 90, P[3], "DAB_LITY")]
    for c in out:
        c.plan = False
    r = pudlo(-450, 450, -240, 0, 0, 1, "SZKLO", nazwa="gabaryt", plan=True, widok=False); t = pudlo(-450, -449, -240, 0, 1719, 1720, "SZKLO", nazwa="gabaryt", plan=False, widok=False)
    return out + [r, t]


def _dopasuj_sc(cz, wym):
    """Jak _dopasuj, ale dla obiektów przyściennych (tył y = 0)."""
    lo, hi = Obiekt(cz).bbox()
    s = np.array(wym, float) / (hi - lo)
    for k in cz:
        k.V = (k.V - [(lo[0] + hi[0]) / 2, hi[1], lo[2]]) * s
        k._sil = {}
    return cz


# ================================================================= tekstylia
def zaslona(szer, wys, pakiet=1.0, gl=90, fala=85, mat="T1"):
    """Zasłona Wave: falista tkanina o szer. `szer` w płaszczyźnie xz; pakiet < 1 — zasłona złożona (gęstsza fala)."""
    n = max(12, int(szer / (fala * pakiet) * 10))
    x, zs, f = np.linspace(-szer / 2, szer / 2, n + 1), np.linspace(0, wys, 7), 2 * math.pi / (fala * pakiet)
    V = [(xx, gl / 2 * (0.92 + 0.08 * z / wys) * math.sin(f * xx) + 4 * math.sin(xx / 170 + z / 900), z) for z in zs for xx in x]
    m = n + 1
    F = [t for i in range(len(zs) - 1) for k in range(n) for t in ((i * m + k, i * m + k + 1, i * m + k + m + 1), (i * m + k, i * m + k + m + 1, i * m + k + m))]
    return Czesc(V, F, mat, "zasłona", gladka=True)


def zbuduj(id, **par):
    """Obiekt biblioteki o podanym id (parametry opcjonalne, np. klaw=3)."""
    return Obiekt(REJ[id](**{"id": id, **par}))


# ================================================================= P2: lodówka jednodrzwiowa, spiżarnia, zabudowa schodów
@ob("AGD-LOD-HAIER-3D70")
def lodowka_3d(drzwi=0, szuflada=0, zawias="P", **_):
    """Jedne drzwi chłodziarki (zawias L albo P, patrząc od frontu — drzwi odwracalne) i dwie szuflady zamrażarki. drzwi — kąt otwarcia [°], szuflada — wysuw górnej szuflady [mm]."""
    w, d, h = 700, 675, 2006
    k = 600                                                                # korpus bez drzwi (instrukcja: D1 = 600)
    x = w / 2
    zp = [(838, h), (438, 830), (30, 430)]                                 # podział frontów — przyjęty ze zdjęć, producent nie podaje rzędnych
    y0, y1 = -d, -k - 6
    s = 45
    out = [pudlo(-x, -x + s, -k, 0, 25, h - 6, "GRAFIT", r=3, nazwa="korpus"), pudlo(x - s, x, -k, 0, 25, h - 6, "GRAFIT", r=3, nazwa="korpus"), pudlo(-x + s, x - s, -s, 0, 25, h - 6, "GRAFIT", nazwa="korpus"),
           pudlo(-x + s, x - s, -k, -s, h - 6 - s, h - 6, "GRAFIT", nazwa="korpus"), pudlo(-x + s, x - s, -k, -s, 810, 860, "GRAFIT", nazwa="korpus"), pudlo(-x + s, x - s, -k, -s, 25, 60, "GRAFIT", nazwa="korpus"),
           pudlo(-x + 30, x - 30, -k + 20, -40, 0, 25, "GUMA", nazwa="cokół")]
    if drzwi or szuflada:                                                  # wnętrze tylko w stanie otwartym
        wn = [pudlo(-x + s, -x + s + 4, -k + 4, -s, 860, h - 52, "BIEL", nazwa="wnętrze"), pudlo(x - s - 4, x - s, -k + 4, -s, 860, h - 52, "BIEL", nazwa="wnętrze"), pudlo(-x + s, x - s, -s - 4, -s, 860, h - 52, "BIEL", nazwa="wnętrze"),
              pudlo(-x + s, x - s, -k + 4, -s, 860, 864, "BIEL", nazwa="wnętrze"), pudlo(-x + s, x - s, -k + 4, -s, h - 56, h - 52, "BIEL", nazwa="wnętrze"), pudlo(-200, 200, -420, -380, h - 60, h - 56, "LED", nazwa="światło lodówki", plan=False, widok=False)]
        wn += [pudlo(-x + s + 5, x - s - 5, -k + 60, -s - 6, z, z + 6, "SZKLO", nazwa="półka szklana") for z in (1130, 1340, 1550, 1760)]
        wn += [pudlo(a, b, -k + 50, -80, 866, 1050, "SZKLO", r=8, nazwa="pojemnik na warzywa") for a, b in ((-x + s + 8, -4), (4, x - s - 8))]
        rnd = random.Random(11)
        for z, rod in ((1136, "sloik"), (1346, "pojemnik"), (1556, "sloik"), (1766, "karton")):
            xx = -x + s + 45
            while xx < x - s - 60:
                r_ = rnd.uniform(28, 48)
                yy = -rnd.uniform(220, 420)
                if rod == "sloik":
                    wn.append(walec(xx + r_, yy, z, z + rnd.uniform(90, 160), r_, rnd.choice(["OP_KREM", "OP_ZOL", "OP_CZER", "BIEL", "OP_ZIEL"]), nazwa="produkt"))
                else:
                    wn.append(pudlo(xx, xx + 2 * r_, yy - 60, yy + 60, z, z + rnd.uniform(60, 150), rnd.choice(["BIEL", "KARTON", "CERAM", "T3"]), r=5, nazwa="produkt"))
                xx += 2 * r_ + rnd.uniform(14, 40)
        for i in range(5):
            wn.append(walec(-230 + i * 60, -330 + 40 * (i % 2), 872, 940, 30, "OP_CZER" if i % 2 else "OP_ZIEL", nazwa="warzywa"))
        out += wn
    D = [pudlo(-x, x, y0, y1, *zp[0], "CZ_SZKLO", r=5, nazwa="drzwi"), pudlo(-x + 2, -x + 16, y0 + 4, y1 - 4, 1000, 1500, "GRAFIT", r=3, nazwa="pochwyt", plan=False), pudlo(-260, -120, y0 - 0, y0 + 2, 1500, 1560, "EKRAN", nazwa="panel", plan=False)]
    if zawias == "L":                                                      # odbicie: pochwyt po stronie przeciwnej do zawiasu
        D = [D[0], pudlo(x - 16, x - 2, y0 + 4, y1 - 4, 1000, 1500, "GRAFIT", r=3, nazwa="pochwyt", plan=False), D[2]]
    if drzwi:
        D += [pudlo(-x + 60, x - 60, y1, y1 + 4, 880, h - 40, "BIEL", nazwa="wewnętrzna strona drzwi")]
        for z in (960, 1260, 1520, 1760):
            D += [pudlo(-x + 70, x - 70, y1 + 4, y1 + 92, z, z + 8, "BIEL", nazwa="półka drzwi"), pudlo(-x + 70, x - 70, y1 + 88, y1 + 92, z, z + 70, "SZKLO", nazwa="półka drzwi")]
            D += [walec(-230 + 85 * i, y1 + 46, z + 8, z + (230 if z < 1000 else 150) - 12 * (i % 3), 30, ("SZKLO", "BIEL", "OP_KREM", "OP_ZOL", "OP_CZER", "OP_ZIEL")[(i + int(z)) % 6], nazwa="butelka") for i in range(6)]
        D = obroc(D, "z", drzwi if zawias == "P" else -drzwi, (x - 4 if zawias == "P" else -x + 4, -k - 12, 0))                      # oś zawiasu przyjęta w narożu korpusu — do sprawdzenia z modelem
    out += D
    S1 = [pudlo(-x, x, y0, y1, *zp[1], "CZ_SZKLO", r=5, nazwa="szuflada"), pudlo(-x + 40, x - 40, y0 + 6, y1 - 6, zp[1][1] - 5, zp[1][1] - 1, "GRAFIT", nazwa="pochwyt", plan=False)]
    if szuflada:
        S1 += [pudlo(-x + 60, x - 60, y1, y1 + 440, 470, 480, "BIEL", nazwa="kosz")] + [pudlo(a, b, y1, y1 + 440, 480, 700, "BIEL", nazwa="kosz") for a, b in ((-x + 60, -x + 66), (x - 66, x - 60))]
        S1 = [c.T(None, (0, -szuflada, 0)) for c in S1]
    out += S1
    out += [pudlo(-x, x, y0, y1, *zp[2], "CZ_SZKLO", r=5, nazwa="szuflada"), pudlo(-x + 40, x - 40, y0 + 6, y1 - 6, zp[2][1] - 5, zp[2][1] - 1, "GRAFIT", nazwa="pochwyt", plan=False)]
    out += [pudlo(-x + 6, x - 6, -k - 6, -k, a, b, "CZARNY", plan=False, nazwa="uszczelka") for a, b in ((831, 837), (431, 437))]
    return out


@ob("AGD-CHLOD-PB")
def chlodziarka_pb(**_):
    return [pudlo(-275, 275, -540, 0, 15, 850, "BIEL", r=4, nazwa="korpus"), pudlo(-250, 250, -510, -30, 0, 15, "GUMA", nazwa="nóżki"), pudlo(-275, 275, -585, -545, 40, 838, "BIEL", r=6, nazwa="drzwi"), pudlo(240, 262, -590, -583, 560, 800, "ALU", r=2, nazwa="uchwyt")]


@ob("AGD-MLYNEK")
def mlynek(**_):
    return _dopasuj_sc([pudlo(-70, 70, -210, 0, 0, 22, "STAL", r=6, nazwa="podstawa"), pudlo(-62, 62, -120, -4, 22, 262, "STAL", r=12, nazwa="korpus"), pudlo(-55, 55, -190, -100, 200, 262, "STAL", r=10, nazwa="głowica"),
            toczony(0, -70, [(40, 262), (52, 285), (66, 395), (60, 395), (46, 290), (.1, 268)], "SZKLO", n=32, nazwa="lejek na ziarno"), toczony(0, -70, [(.1, 290), (44, 290), (58, 360), (.1, 366)], "KORA", n=28, nazwa="ziarno"), walec(0, -70, 395, 410, 64, "CZARNY", nazwa="pokrywa"),
            walec(0, -160, 150, 200, 20, "CZARNY", nazwa="wylot", plan=False), rura([(-26, -120, 150), (-26, -196, 150), (26, -196, 150), (26, -120, 150)], 4, "STAL", nazwa="uchwyt kolby", plan=False)], (140, 210, 410))


@ob("AGD-OPIEKACZ")
def opiekacz(**_):
    return [pudlo(-145, 145, -170, 0, 12, 190, "STAL", r=24, nazwa="korpus"), pudlo(-135, 135, -160, -10, 0, 14, "CZARNY", nazwa="podstawa"), *[pudlo(-115, 115, y, y + 32, 186, 190.5, "CZARNY", nazwa="szczelina", plan=False) for y in (-130, -72)],
            pudlo(-145, -138, -100, -70, 110, 130, "CZARNY", r=3, plan=False, nazwa="dźwignia")]


@ob("AGD-BLENDER")
def blender_kiel(**_):
    return [toczony(0, -90, [(90, 0), (88, 20), (70, 120), (62, 150), (.1, 152)], "CZARNY", n=36, nazwa="podstawa"), toczony(0, -90, [(58, 152), (66, 180), (84, 380), (78, 380), (60, 184), (.1, 172)], "SZKLO", n=36, nazwa="kielich"), walec(0, -90, 380, 400, 80, "CZARNY", nazwa="pokrywa")]


@ob("ROB-STACJA")
def stacja_robota(robot=False, **_):
    """Stacja dokująca z opróżnianiem, myciem i suszeniem mopów; tył y = 0. Gabaryt: Roborock Qrevo."""
    out = [pudlo(-170, 170, -300, 0, 170, 561, "BIEL", r=22, nazwa="obudowa"), pudlo(-170, -150, -330, 0, 12, 180, "BIEL", r=6, nazwa="noga"), pudlo(150, 170, -330, 0, 12, 180, "BIEL", r=6, nazwa="noga"), pudlo(-150, 150, -40, 0, 12, 180, "SZARY", nazwa="tył wnęki"),
           wyciag(Polygon([(-487, 0), (0, 0), (0, 14), (-330, 14), (-487, 3)]), -168, 168, "SZARY", "yz", nazwa="rampa"), pudlo(-150, 150, -290, -40, 14, 24, "GRAFIT", nazwa="tacka mycia mopów", plan=False),
           pudlo(-2, 2, -303, -299, 200, 540, "SZARY", plan=False, nazwa="podział pokryw"), pudlo(-25, 25, -303, -299, 250, 262, "LED_N", plan=False, nazwa="dioda stanu")]
    return out


@ob("ROB-ROBOT")
def robot_sprz(**_):
    g = Point(0, 0).buffer(175, quad_segs=24)
    return [wyciag(g.buffer(-6), 9, 24, "GRAFIT", nazwa="zderzak dolny"), wyciag(g, 22, 74, "BIEL", nazwa="korpus"), wyciag(g.buffer(-5), 73, 78, "BIEL", nazwa="pokrywa"), walec(0, 45, 77, 96.5, 45, "GRAFIT", nazwa="czujnik LDS"), pudlo(-60, 60, -176.5, -168, 34, 62, "EKRAN", r=3, nazwa="kamera", plan=False),
            walec(-90, 0, 0, 34, 34, "GUMA", nazwa="koło", plan=False), walec(90, 0, 0, 34, 34, "GUMA", nazwa="koło", plan=False), pudlo(-5, 5, 168, 176.5, 34, 50, "GRAFIT", plan=False, nazwa="styk ładowania")]


@ob("AGD-ODKURZACZ")
def odkurzacz(**_):
    """Odkurzacz pionowy na wieszaku ściennym (tył y = 0)."""
    return _ogr([pudlo(-40, 40, -30, 0, 780, 1060, "SZARY", r=6, nazwa="wieszak"), walec(0, -95, 120, 900, 16, "ALU", nazwa="rura"), walec(0, -100, 880, 1080, 55, "GRAFIT", nazwa="pojemnik"), pudlo(-45, 45, -190, -40, 1060, 1180, "GRAFIT", r=20, nazwa="silnik"),
                 rura([(0, -60, 1170), (0, -50, 1240), (0, -150, 1245), (0, -170, 1150)], 14, "CZARNY", gladz=5, nazwa="rękojeść"), pudlo(-125, 125, -150, -50, 0, 70, "GRAFIT", r=14, nazwa="szczotka"), walec(0, -95, 60, 130, 22, "CZARNY", nazwa="przegub")], -125, 125, -220, 0, 0, 1250)


@ob("DEK-GOSP")
def gospodarcze(**_):
    """Deska do prasowania i mop na haczykach tylnej ściany szafy."""
    out = [wyciag(zaokr(-190, 60, 190, 1440, 120), -60, -30, "T2", "xz", nazwa="deska do prasowania"), wyciag(zaokr(-150, 100, 150, 1380, 60), -30, 0, "STAL", "xz", nazwa="stelaż deski")]
    out += [walec(250, -40, 120, 1350, 12, "ALU", nazwa="mop — drążek"), pudlo(190, 310, -100, -5, 0, 120, "BIEL", r=16, nazwa="mop")]
    return _dopasuj_sc(out, (500, 100, 1440)) if False else _ogr(out, -190, 310, -100, 0, 0, 1440)


@ob("DEK-WIADRO")
def wiadro(**_):
    return [toczony(0, 0, [(100, 0), (135, 260), (140, 268), (132, 268), (98, 10), (.1, 8)], "SZARY", n=40, nazwa="wiadro"), rura([(-134, 0, 250), (-120, 60, 290), (0, 100, 300), (120, 60, 290), (134, 0, 250)], 4, "STAL", gladz=5, nazwa="pałąk", plan=False)]


@ob("DEK-SRODKI")
def srodki(szer=420, **_):
    """Butelki ze środkami i pojemnik — rząd na półce, tył y = 0."""
    out, x, i = [], -szer / 2 + 40, 0
    while x < szer / 2 - 40:
        h = (240, 200, 270, 180, 225)[i % 5]
        out += [walec(x, -60, 0, h - 45, 33, ("BIEL", "T3", "SZARY", "OP_ZIEL", "CERAM")[i % 5], nazwa="butelka"), walec(x, -60, h - 45, h, 12, "GRAFIT", nazwa="nakrętka", plan=False)]
        x += 82
        i += 1
    return _ogr(out, -szer / 2, szer / 2, -100, 0, 0, 270)


@ob("DEK-ZAPASY")
def zapasy(szer=540, gl=300, wys=260, rodzaj="sloiki", ziarno=1, **_):
    """Zapełnienie półki: sloiki | puszki | kartony | butelki | kosze. Tył y = 0, środek x = 0; wysokość ≤ wys."""
    rnd, out = random.Random(ziarno), []
    x = -szer / 2 + 12
    K = {"sloiki": ((38, 48), ("OP_KREM", "OP_ZOL", "OP_CZER", "OP_ZIEL", "KARTON")), "puszki": ((36, 42), ("STAL", "OP_CZER", "OP_KREM", "OP_ZOL", "STAL")), "butelki": ((34, 40), ("OP_ZIEL", "OP_ZOL", "OP_KREM", "OP_ZIEL"))}
    if rodzaj in K:
        (a, b), mt = K[rodzaj]
        while x + 2 * b < szer / 2 - 8:
            r = rnd.uniform(a, b)
            h = {"sloiki": rnd.choice((120, 150, 175)), "puszki": 112, "butelki": rnd.choice((250, 270, 290))}[rodzaj]
            h = min(h, wys)
            m = rnd.choice(mt)
            # W wąskiej niszy P-DRZ1 mieści się jeden rząd, bez kolejnej
            # szczeliny między rzędami. Pusta lista dawała wadliwą mapę IFC.
            for y in range(max(int(gl >= 2 * r + 8), int(gl // (2 * b + 12)))):
                yy = -gl + r + 8 + y * (2 * b + 12)
                if yy + r > 0:
                    break
                if rodzaj == "sloiki":
                    out += [walec(x + r, yy, 0, h - 16, r, "SZKLO" if m == "SZKLO" else m, nazwa="słoik", faza=3), walec(x + r, yy, h - 16, h, r * .92, "STAL", nazwa="zakrętka"), walec(x + r, yy, h * .22, h * .62, r + .6, "CERAM", nazwa="etykieta")]
                elif rodzaj == "puszki":
                    out += [q for z in range(0, max(1, int(min(wys, 230) // 112)) * 112, 112) for q in (walec(x + r, yy, z, z + 108, r, "STAL", nazwa="puszka", faza=2), walec(x + r, yy, z + 8, z + 100, r + .5, m, nazwa="etykieta"))]
                else:
                    out += [toczony(x + r, yy, [(r, 0), (r, h * .62), (r * .4, h * .78), (r * .4, h), (.1, h)], m, n=24, nazwa="butelka")]
            x += 2 * r + rnd.uniform(6, 16)
    elif rodzaj == "kartony":
        while x < szer / 2 - 70:
            w = min(rnd.uniform(60, 130), szer / 2 - 8 - x)
            h = min(rnd.uniform(150, 270), wys)
            y0 = -gl + rnd.uniform(6, 40)
            out.append(pudlo(x + w * .12, x + w * .88, y0 - .8, y0 + .5, h * .55, h * .86, "CERAM", nazwa="etykieta", plan=False))
            out.append(pudlo(x, x + w, y0, -gl * .3, 0, h, rnd.choice(("KARTON", "OP_KREM", "T3", "OP_ZOL", "CERAM", "OP_ZIEL")), r=2, nazwa="karton"))
            x += w + rnd.uniform(4, 10)
    else:                                                                    # kosze
        n = max(1, int(szer // 280))
        w = (szer - 16) / n
        h = min(200, wys)
        for i in range(n):
            a = x + i * w
            g = zaokr(a + 4, -gl + 6, a + w - 4, -8, 26)
            out += [wyciag(g.difference(g.buffer(-9)), 0, h, "WIKLINA", nazwa="kosz"), wyciag(g.buffer(-8), 0, 8, "WIKLINA", nazwa="kosz — dno"), wyciag(g.buffer(1).difference(g.buffer(-11)), h - 18, h, "WIKLINA", nazwa="kosz — obrzeże")]
    for c in out:
        c.plan = False
    return out


@ob("DEK-WARZYWA")
def warzywa(**_):
    rnd, out = random.Random(8), []
    for i in range(16):
        r = rnd.uniform(30, 40)
        x, y = -110 + 72 * (i % 4) + rnd.uniform(-4, 4), -150 + 76 * (i // 4) + rnd.uniform(-4, 4)
        out.append(toczony(x, y, [(.1, 0), (r * .7, r * .2), (r, r * .9), (r * .7, r * 1.6), (.1, r * 1.8)], ("OP_CZER", "OP_ZIEL", "OP_ZOL", "KARTON")[i // 4], n=20, nazwa="warzywo"))
    return _dopasuj(out, (300, 320, 72))


@ob("DEK-WITRYNA-S")
def witryna_s(**_):
    """Zawartość smukłej witryny W1: dno +30, półki +438 i +868 (z = 0 — wierzch blatu); wnętrze 86 × 17 cm, tył y = 0."""
    from .zawartosc import miska, szklanka
    P = (31, 439, 869)
    kiel = lambda x, y, z, h=200, r=34: toczony(x, y, [(30, z), (30, z + 3), (4, z + 8), (4, z + h * .5), (r * .6, z + h * .58), (r, z + h * .78), (r * .82, z + h), (r * .78, z + h), (r * .94, z + h * .78), (.1, z + h * .6)], "SZKLO", n=24, nazwa="kieliszek")
    out = [toczony(-300, -85, [(46, P[0]), (62, P[0] + 60), (24, P[0] + 190), (30, P[0] + 240), (27, P[0] + 240), (20, P[0] + 190), (56, P[0] + 60), (.1, P[0] + 8)], "SZKLO", n=36, nazwa="karafka"),
           toczony(-120, -85, [(34, P[0]), (62, P[0] + 100), (30, P[0] + 250), (38, P[0] + 290), (34, P[0] + 290), (24, P[0] + 250), (.1, P[0] + 20)], "CERAM", n=36, nazwa="wazon"), miska(90, -85, 72, 70, P[0], "DAB_LITY"), *[miska(290, -85, 70, 60, P[0] + 18 * i) for i in range(3)]]
    out += [kiel(-360 + 90 * i, -85, P[1], 190 + 14 * (i % 2)) for i in range(9) if i not in (4,)]
    out += [szklanka(-340 + 84 * i, -85, 34, 120, P[2]) for i in range(3)] + [toczony(40, -85, [(40, P[2]), (66, P[2] + 70), (28, P[2] + 200), (34, P[2] + 230), (30, P[2] + 230), (.1, P[2] + 30)], "CERAM", n=36, nazwa="dzbanek"), miska(250, -85, 74, 90, P[2]), miska(250, -85, 60, 70, P[2] + 60, "DAB_LITY")]
    for c in out:
        c.plan = False
    return out + [pudlo(-425, 425, -165, 0, 0, 1, "SZKLO", nazwa="gabaryt", widok=False), pudlo(-425, -424, -165, 0, 1199, 1200, "SZKLO", nazwa="gabaryt", plan=False, widok=False)]


@ob("DEK-PUSZKI")
def puszki_kawy(**_):
    return [z for i, (x, h) in enumerate(((-62, 150), (2, 190), (62, 130))) for z in (walec(x, -30, 0, h - 14, 29, "CERAM", nazwa="pojemnik na kawę", faza=2), walec(x, -30, h - 14, h, 30, "DAB_LITY", nazwa="pokrywka", faza=1))]


@ob("MEB-LEGOWISKO")
def legowisko(**_):
    g = zaokr(-350, -250, 350, 250, 120)
    return [wyciag(g.difference(g.buffer(-80)), 0, 150, "T2", nazwa="wałek"), poducha(-275, 275, -175, 175, 10, 95, "T1", r=38, puch=14, nazwa="materac", podz=60)]


@ob("EL-ZASLEPKA")
def zaslepka(**_):
    r, _x = _ramka55(1)
    return [r, pudlo(-27.5, 27.5, -9.5, -7, -27.5, 27.5, "OSPRZET", r=1, plan=False, nazwa="zaślepka")]
