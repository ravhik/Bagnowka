"""Łazienka 2.03 po uwagach inwestora: stelaż WC w ściance kolankowej, wanna przy ściance z wnęką, jednolita zabudowa zsypu, nowe lustro.
Mm, współrzędne domu, z od gotowej posadzki 2.03."""
import math
import numpy as np
from shapely.geometry import box, Polygon, Point
from shapely import affinity
from bagnowka.ksztalt import pudlo, wyciag, rura, walec, walec_x, walec_y, poducha, toczony
from bagnowka.ksztalt import rotm

# Własne nazwy, bo palety innych pokoi nadpisują wspólne akcenty.
PALETA = dict(akcent_l_front='e7dfd4', akcent_l_piasek='cbb99f', akcent_l_braz='6d5a48', akcent_l_krem='f1ebe1', akcent_l_lisc='5d6f56', akcent_l_tkanina='a9a08f')
F, D, K, MO = 'akcent_l_front', 'dab', 'kamien', 'mosiadz'
LUSTRO = (-6440, 1550, 560)        # środek y, z i promień; jak WC3 w 1.08, ścięte przy ścianie sauny
OS_U3 = -6337.5                    # oś misy i pierwszego modułu szuflad
MISA = 800                         # szerokość misy
KLAPA = (620, 997)                 # uchylna klapa zrzutu
LICO = -4619                       # lico GK ścianki kolankowej SP11a
GRES = -4629                       # lico okładziny z gresu
WNEKA = (10810, 11680, 850, 1060)  # wnęka nad wanną: x, x, z, z; w osi wanny
SPOD = -4515                       # tył wnęki nad wanną
Z0 = 1000                          # podział frontów A06: niżej wrzut zsypu, wyżej ręczniki


def butla(x, y, z, h, mat, r=31):
    return [walec(x, y, z, z + h, r, mat, n=32), walec(x, y, z + h, z + h + 9, r * .55, MO, n=24)]


def roslina(cx, cy, z0):
    o = [toczony(cx, cy, [(0, z0), (82, z0), (104, z0 + 175), (96, z0 + 175), (90, z0 + 150), (0, z0 + 150)], 'akcent_l_krem', n=48)]
    for j in range(13):
        a, b, z = cx + 78 * math.cos(j * 2.4), cy + 78 * math.sin(j * 2.4), z0 + 250 + j * 13
        o.append(rura([(cx, cy, z0 + 148), (a, b, z)], 3, 'akcent_l_lisc'))
        g = affinity.scale(Point(0, 0).buffer(1), 31, 74)
        o.append(wyciag(g, -1, 1, 'akcent_l_lisc').T(np.array(rotm('z', j * 137)) @ np.array(rotm('x', 60)), [a, b, z]))
    return o


def element(k, a, H, cuts):
    """Bryły mebla k albo None, gdy zostaje dotychczasowy model."""
    _, t, x, y, w, d, h, *_ = a
    u, v = x + w, y + d
    o = []

    def p(*q, mat, r=1, n=''):
        o.append(pudlo(*q, mat, r=r, nazwa=n))

    if k == 'A02':                 # stelaż w przestrzeni za GK, w pokoju widać tylko przycisk
        for q in (x, u - 40):
            p(q, q + 40, y, y + 40, 0, h, mat='ocynk')
        p(x, u, y, y + 40, h - 40, h, mat='ocynk')
        p(x + 45, u - 45, y + 5, y + 125, 480, h - 45, mat='biel', r=8)
        m = x + w / 2
        p(m - 123, m + 123, GRES - 5, GRES, 800, 964, mat=MO, r=2)
        p(m - 1, m + 1, GRES - 6, GRES - 5, 806, 958, mat='akcent_l_braz', r=0)
    elif k == 'A16':               # jedna płaszczyzna gresu za WC i wanną
        g = Polygon([(x, 0), (u, 0), (u, h), (x, h)]).difference(box(WNEKA[0], WNEKA[2], WNEKA[1], WNEKA[3]))
        o.append(wyciag(g, y, v, K, 'xz'))
        a0, a1, z0, z1 = WNEKA
        p(a0 - 10, a1 + 10, SPOD, SPOD + 10, z0 - 10, z1 + 10, mat=K, r=0)
        for q in ((a0 - 10, a0, z0 - 10, z1 + 10), (a1, a1 + 10, z0 - 10, z1 + 10), (a0, a1, z0 - 10, z0), (a0, a1, z1, z1 + 10)):
            p(q[0], q[1], LICO, SPOD, q[2], q[3], mat=K, r=0)
        p(a0 + 12, a1 - 12, SPOD - 24, SPOD - 12, z1 - 6, z1, mat='swiatlo', r=0)
        for j, (q, hh, m) in enumerate([(95, 165, 'akcent_l_krem'), (170, 190, 'akcent_l_piasek'), (246, 150, 'akcent_l_braz')]):
            o += butla(a0 + q, -4568, z0, hh, m)
    elif k == 'W1':
        def soft(x0, y0, x1, y1, r):
            return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=16)
        # narożna: tył i bok wschodni przy ścianach, jeden zaokrąglony róg od strony pokoju
        g = soft(x, y, u, v, 340).union(box(x + d / 2, y, u, v)).union(box(x, y + d / 2, u, v))
        rant = soft(x + 16, y + 16, u, v, 326).union(box(x + d / 2, y + 16, u, v)).union(box(x + 16, y + d / 2, u, v))
        wn = soft(x + 62, y + 58, u - 62, v - 88, 280)
        o.append(wyciag(g.difference(wn), h - 22, h, 'biel'))
        o.append(wyciag(wn.buffer(18).difference(wn), 165, h - 22, 'biel'))
        o.append(wyciag(wn.buffer(12), 145, 165, 'biel'))
        o.append(wyciag(rant.difference(rant.buffer(-18)), 6, h - 22, 'biel'))
        o.append(walec(x + w / 2, y + d / 2 - 8, 165, 170, 35, MO, n=32))
        # Bateria podtynkowa w ściance: wylewka, pokrętło, słuchawka
        bx, bz = x + w / 2, 705
        o += [walec_y(bx, bz, GRES - 6, GRES, 30, MO), rura([(bx, GRES, bz), (bx, GRES - 165, bz), (bx, GRES - 178, bz - 6), (bx, GRES - 182, bz - 30)], 12, MO)]
        o += [walec_y(bx - 150, bz, GRES - 6, GRES, 30, MO), walec_y(bx - 150, bz, GRES - 48, GRES - 6, 19, MO)]
        o += [walec_y(bx + 150, bz, GRES - 6, GRES, 26, MO), walec_y(bx + 150, bz, GRES - 40, GRES, 10, MO)]
        o.append(walec(bx + 150, GRES - 46, bz - 105, bz + 105, 12, MO, n=24))
    elif k == 'A14':               # koniec natrysku; półka na kosmetyki otwarta do kabiny
        q0, q1, z0, z1 = 11790, 12105, 1010, 1330
        g = Polygon([(x, 0), (u, 0), (u, h), (x, h)])
        o.append(wyciag(g.difference(box(q0, z0, q1, z1)), y, y + 100, K, 'xz'))
        o.append(wyciag(g, y + 100, v, K, 'xz'))
        for j, (q, hh, m) in enumerate([(70, 185, 'akcent_l_krem'), (150, 165, 'akcent_l_piasek'), (228, 195, 'akcent_l_braz')]):
            o += butla(q0 + q, y + 50, z0, hh, m)
    elif k == 'A06':
        top = lambda yy: H(12000, yy, 3) - 5
        yg = [y, *[q for q in np.arange(y + 20, v, 20)], v]

        def tafla(x0, x1, y0, y1, z0, z1, mat, n):
            zz = [(q, min(z1, top(q))) for q in np.linspace(y0, y1, 24)]
            o.append(wyciag(Polygon([(y0, z0), (y1, z0), *zz[::-1]]), x0, x1, mat, 'yz', n))
            cuts.append([k, 1, n, round(y1 - y0), round(max(q[1] for q in zz) - z0), x1 - x0, mat])
        for y0, y1 in ((y, y + 19), (v - 19, v)):
            tafla(x + 21, u, y0, y1, 0, 9999, F, 'bok')
        p(x + 40, x + 58, y + 19, v - 19, 0, 78, mat=F, n='cokół')
        tafla(x, x + 19, y + 2, v, 80, KLAPA[0] - 3, F, 'front dolny')
        tafla(x, x + 19, y + 2, v, *KLAPA, F, 'front klapa')
        tafla(x, x + 19, y + 2, v, Z0, 9999, F, 'front górny')
        for z in (Z0 - 10, 1330, 1660, 1990):
            p(x + 24, u, y + 19, v - 19, z, z + 18, mat=F, n='półka')
        for zz in (Z0 + 75, Z0 + 225):
            o.append(walec_x(v - 42, zz, x - 24, x, 4, MO, nazwa='uchwyt'))
        p(x - 32, x - 22, v - 47, v - 37, Z0 + 50, Z0 + 250, mat=MO, r=3, n='uchwyt')
        m = (y + 2 + v) / 2
        for q in (-85, 85):
            o.append(walec_x(m + q, KLAPA[1] - 45, x - 24, x, 4, MO, nazwa='uchwyt klapa'))
        p(x - 32, x - 22, m - 110, m + 110, KLAPA[1] - 50, KLAPA[1] - 40, mat=MO, r=3, n='uchwyt klapa')
        for z in (Z0 + 9, 1349):
            for j, yy in enumerate((y + 45, y + 320)):
                for q in range(3):
                    o.append(poducha(x + 40, x + 330, yy, yy + 232, z + q * 68, z + 66 + q * 68, ('akcent_l_krem', 'akcent_l_piasek')[j], r=24, puch=4))
        # wrzut: stalowa rura Ø300 z własną klapą
        o.append(wyciag(Point(11920, -6760).buffer(150, quad_segs=16).difference(Point(11920, -6760).buffer(147, quad_segs=16)), 0, 560, 'ocynk'))
        o.append(wyciag(box(x + 24, y + 19, u, v - 19).difference(Point(11920, -6760).buffer(147, quad_segs=16)), 556, 562, 'ocynk'))
    elif k == 'A09':               # okrągłe lustro ścięte jak w 1.08: szkło 6, dystans 22, światło za krawędzią
        yc, zc, R = LUSTRO
        kolo = lambda q: Point(yc, zc).buffer(q, quad_segs=48).intersection(box(y, 0, v, 9999))
        o.append(wyciag(kolo(R - 45), x, x + 20, 'akcent_l_krem', 'yz'))
        o.append(wyciag(kolo(R - 22).difference(kolo(R - 40)), x + 2, x + 20, 'swiatlo', 'yz'))
        o.append(wyciag(kolo(R), x + 22, x + 28, 'lustro', 'yz'))
    elif k == 'A18':               # listwa z czterema haczykami na mokre ręczniki i szlafroki
        p(u - 10, u, y, v, h - 40, h, mat=D, r=3)
        for j in range(4):
            m = y + 80 + j * (d - 160) / 3
            o.append(walec_x(m, h - 20, x, u - 10, 7, MO))
            o.append(walec_x(m, h - 20, x - 4, x + 4, 15, MO))
        m = y + 80
        o.append(poducha(x + 2, x + 30, m - 70, m + 95, h - 820, h - 25, 'akcent_l_piasek', r=13, puch=5))
    elif k == 'U3':                # dwa równe moduły, cztery jednakowe szuflady
        gx = lambda q: u - q
        mod = d / 2

        def q_(a0, a1, b0, b1, z0, z1, mat, n='', r=1, lista=True):
            p(gx(b1), gx(b0), y + a0, y + a1, z0, z1, mat=mat, r=r, n=n)
            if lista:
                cuts.append([k, 1, n, round(a1 - a0), round(z1 - z0), round(b1 - b0), mat])
        for a0 in (0, mod - 9.5, d - 19):
            q_(a0, a0 + 19, 30, w, 299, 841, D, 'bok')
        for j in (0, 1):
            m0 = j * mod
            q_(m0 + (19 if not j else 9.5), m0 + mod - (9.5 if not j else 19), 32, w, 299, 318, D, 'wieniec')
            for z in (322, 579):
                q_(m0 + 2, m0 + mod - 2, 9, 28, z, z + 244, D, 'front')
                q_(m0 + mod / 2 - 110, m0 + mod / 2 + 110, 0, 9, z + 215, z + 225, MO, 'uchwyt', 3, False)
                pola = [(31, mod / 2 - 110), (mod / 2 + 110, mod - 31)] if not j and z == 579 else [(31, mod - 31)]
                gl = 440 if j or z == 579 else 366
                wb, wc = (105, 95) if not j and z == 579 else (182, 148)   # pod misą niskie skrzynki, dno misy na 697
                for a0, a1 in pola:       # przy misie dwie skrzynki po bokach syfonu
                    q_(m0 + a0, m0 + a1, 39, gl, z + 20, z + 32, 'len', 'dno')
                    for e in (a0, a1 - 12):
                        q_(m0 + e, m0 + e + 12, 39, gl, z + 32, z + wb, 'len', 'bok wysuwu')
                    if j and z == 579:            # przegródki dla trzech osób
                        for e in (1, 2):
                            q_(m0 + a0 + e * (a1 - a0) / 3 - 6, m0 + a0 + e * (a1 - a0) / 3 + 6, 51, gl - 12, z + 32, z + 148, 'len', 'przegroda wysuwu')
                    for e in (39, gl - 12):
                        q_(m0 + a0 + 12, m0 + a1 - 12, e, e + 12, z + 32, z + wc, 'len', 'czoło skrzynki')
        for z0, z1 in ((566, 579), (823, 841)):
            q_(19, d - 19, 30, 45, z0, z1, 'antracyt', 'listwa cienia', 1, False)
        misa = box(gx(440) + 64, OS_U3 - MISA / 2 + 64, gx(62) - 64, OS_U3 + MISA / 2 - 64).buffer(64, quad_segs=16)
        blat = box(gx(w) + 6, y - 3 + 6, u + 6 - 6, v + 3 - 6).buffer(6)
        o.append(wyciag(blat.difference(misa), 841, 870, K))
        o.append(wyciag(misa.buffer(12).difference(misa), 706, 841, 'biel'))
        o.append(wyciag(misa.buffer(12), 697, 710, 'biel'))
        o.append(walec(gx(313), OS_U3, 710, 715, 29, MO, n=32))
        o.append(rura([(gx(313), OS_U3, 697), (gx(313), OS_U3, 626), (gx(488), OS_U3, 626), (gx(488), OS_U3, 550), (gx(530), OS_U3, 550)], 20, 'metal'))
        o.append(walec(gx(483), OS_U3, 870, 1090, 17, MO, n=32))
        o.append(rura([(gx(483), OS_U3, 1080), (gx(316), OS_U3, 1080), (gx(316), OS_U3, 1054)], 14, MO))
        o.append(walec(gx(484), OS_U3 + 62, 870, 915, 21, MO, n=32))
        o += butla(gx(400), OS_U3 - 482, 870, 135, 'akcent_l_braz', r=31)
        # taca z trzema kubkami, po jednym na osobę
        p(gx(440), gx(300), y + 1015, y + 1355, 870, 882, mat=D, r=4)
        for j, kol in enumerate(('akcent_l_braz', 'akcent_l_piasek', 'akcent_l_lisc')):
            c = y + 1075 + j * 110
            o.append(walec(gx(370), c, 882, 975, 34, kol, n=36))
            for e in (-1, 1):
                o.append(rura([(gx(370) + 6 * e, c, 900), (gx(370) + 12 * e, c + 18 * e, 1065)], 5, 'biel'))
        o.append(poducha(gx(420), gx(130), y + 1390, y + 1560, 870, 925, 'akcent_l_krem', r=24, puch=3))
        o.append(poducha(gx(420), gx(130), y + 1580, y + 1750, 870, 925, 'akcent_l_piasek', r=24, puch=3))
        q_(65, d - 65, 66, 79, 293, 299, 'swiatlo', '', 1, False)
    else:
        return None
    return o


def okladzina_natrysku():
    """Gres w kabinie do sufitu (strefa mokra)."""
    return [pudlo(12155, 12165, -8304, -7260, 0, 2494, K, r=0), pudlo(11140, 12155, -8304, -8294, 0, 2494, K, r=0)]


def wykonczenie(o):
    """Kolory drobiazgów zgodne z paletą łazienki."""
    for c in o:
        c.mat = {'mech': 'akcent_l_braz', 'glina': 'akcent_l_piasek'}.get(c.mat, c.mat)
    return o


def sciana_sp11a():
    """Lico GK 2.02–2.04 z otworem na wnękę nad wanną, tylko do sceny."""
    o = []
    for a, b in ((2785, 7665), (7815, 12165), (12315, 17475)):
        g = box(a, 0, b, 1196)
        if a == 7815:
            g = g.difference(box(WNEKA[0] - 10, WNEKA[2] - 10, WNEKA[1] + 10, WNEKA[3] + 10))
        o.append(wyciag(g, -4619, -4604, 'tynk', 'xz'))
    return o


def klapa_otwarta(a):
    """Klapa zrzutu odchylona o 38°, z bokami i ogranicznikiem. Tylko do sceny."""
    x, y, v = a[2], a[3], a[3] + a[5]
    kat, z0 = 38, KLAPA[0]
    R = np.array(rotm('y', -kat))
    h = KLAPA[1] - z0
    o = [pudlo(0, 19, y + 2, v, 0, h, F, r=1).T(R, [x, 0, z0])]
    m = (y + 2 + v) / 2
    o.append(pudlo(-32, -22, m - 110, m + 110, h - 50, h - 40, MO, r=3).T(R, [x, 0, z0]))
    for q in (-85, 85):
        o.append(walec_x(m + q, h - 45, -24, 0, 4, MO).T(R, [x, 0, z0]))
    s, c = math.sin(math.radians(kat)), math.cos(math.radians(kat))
    bok = Polygon([(x + 16, z0 + 10), (x + 16 - s * (h - 12), z0 + c * (h - 12)), (x + 19, z0 + h - 14)])
    for q in (y + 24, v - 34):
        o.append(wyciag(bok, q, q + 10, 'ocynk', 'xz'))
    o.append(pudlo(x + 160, x + 166, y + 19, v - 19, 562, KLAPA[1], 'ocynk', r=0))
    return o
