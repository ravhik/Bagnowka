# -*- coding: utf-8 -*-
"""Mała architektura ogrodu, ogrodzenie frontowe i urządzenia terenu: obrysy z ogrod.json „bryly” (narzedzia/ogrod/e6.py), budowa wg arkusza detali E6 (e6_det.py F, G).
Układ budynku w mm. Projekt nie wskazuje producentów: tam, gdzie brakuje danych, model jest typowy (zaznaczone w opisie elementu)."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

O = json.loads((BUD / "ogrod.json").read_text("utf8"))
B = O["bryly"]
ZG = -70                                                                        # poziom rabat, żwiru i placu


def dod():
    """Materiały używane tylko w ogrodzie."""
    return dict(corten=mat("Corten", "corten"), blok=mat("Bloczek betonowy łupany", "bloczek"), roz=mat("Rozchodnik", "rozchodnik", wl="x"), slizg=mat("Ślizg i daszek placu zabaw", kol="687670", szorst=.42),
                przekroj=mat("Drewno, przekrój", kol="C9A271", szorst=.8), kaszt=mat("Drewno, przekrój ciemniejszy", kol="AE8457", szorst=.85), piasek=mat("Piasek", kol="D9C49C", szorst=.96),
                p1=mat("Tabliczka szara", kol="96969A", szorst=.5), p2=mat("Tabliczka niebieska", kol="3264AA", szorst=.5), p3=mat("Tabliczka żółta", kol="D6B428", szorst=.5), obrz=mat("Obrzeże stalowe", kol="3B3A38", szorst=.7, met=.4),
                mosiadz=mat("Mosiądz", kol="A98B52", szorst=.35, met=1.0), klosz_o=mat("Klosz oprawy ogrodowej", kol="F2EBDD", szorst=.5))


def kloda(V, F, MI, a, b, r, los, n=11, konce=(1, 1)):
    """Okrąglak od a do b: nieregularny przekrój; kora na boku (0), przekrój na końcach (1)."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
    v = d.cross(u)
    f = [r * los.uniform(.9, 1.07) for _ in range(n)]
    k = len(V)
    for c in (a, b):
        V += [tuple(c + (u * math.cos(6.2832 * i / n) + v * math.sin(6.2832 * i / n)) * f[i]) for i in range(n)]
    F += [[k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i] for i in range(n)]
    MI += [0] * n
    for q, s in ((0, konce[0]), (1, konce[1])):
        if s:
            F.append([k + q * n + i for i in (range(n) if q else reversed(range(n)))])
            MI.append(1)


def klody(nazwa, L, M, X, ziarno=1):
    """L: [(a, b, r), …]"""
    los, V, F, MI = random.Random(ziarno), [], [], []
    for a, b, r in L:
        kloda(V, F, MI, a, b, r, los)
    o = obj(nazwa, V, F, M["pien"], gladko=False)
    o.data.materials.append(X["przekroj"])
    o.data.polygons.foreach_set("material_index", MI)
    norm_na_zewn(o)
    return ostre(o, 50)


def lamele(x0, x1, y, z0=-260, n=15, os="x"):
    """Lamele ogrodzenia i wiat: 95 × 40 mm co 108 mm."""
    return [(x0, y - 20, z0 + i * 108, x1, y + 20, z0 + i * 108 + 95) if os == "x" else (y - 20, x0, z0 + i * 108, y + 20, x1, z0 + i * 108 + 95) for i in range(n)]


def front(M):
    """Ogrodzenie frontowe: słupki 30 × 30 z bloczków łupanych z daszkiem, przęsła z 15 lameli aluminiowych 95 × 40 co 108 mm."""
    X, y = dod(), B["front_y"]
    P, C, L, K = [], [], [], []
    for x0, x1 in B["front"]:
        n = max(1, round((x1 - x0) / 2400))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            for k in range(9):
                P.append((x - 148, y - 148, -400 + k * 197.8, x + 148, y + 148, -400 + k * 197.8 + 193))
            K.append((x - 140, y - 140, -400, x + 140, y + 140, 1379))
            C.append((x - 170, y - 170, 1380, x + 170, y + 170, 1420))
            if i < n:
                a, b = x + 150, x + (x1 - x0) / n - 150
                L += lamele(a, b, y)
                K += [(q - 15, y - 26, -300, q + 15, y - 21, 1350) for q in (a + 60, (a + b) / 2, b - 60)]
    pudla("słupki", P, X["blok"], r=5)["info"] = "Ogrodzenie frontowe, słupki z bloczków"
    pudla("spoiny i mocowania", K, M["antr"], r=0)["info"] = "Ogrodzenie frontowe, słupki z bloczków"
    pudla("daszki", C, M["antr"], r=6)["info"] = "Ogrodzenie frontowe, słupki z bloczków"
    pudla("lamele frontu", L, M["antr"], r=4)["info"] = "Ogrodzenie frontowe, lamele aluminiowe"


def brama(M):
    """Brama przesuwna 4,00 m i furtka 1,00 m: rama z profilu 60 × 50, wypełnienie jak przęsła; rolki, klamka i zamek typowe (model osprzętu do doboru)."""
    y = B["front_y"]
    for (a, b), n, info in ((B["brama"], 4, "Brama wjazdowa przesuwna 4,00 m"), (B["furtka"], 1, "Furtka 1,00 m")):
        a, b = a + 20, b - 20
        q = [(a, y - 26, -300, a + 60, y + 26, 1370), (b - 60, y - 26, -300, b, y + 26, 1370), (a + 60, y - 26, -330, b - 60, y + 26, -270), (a + 60, y - 26, 1355, b - 60, y + 26, 1370)]
        q += [(a + (b - a) * i / n - 25, y - 24, -270, a + (b - a) * i / n + 25, y + 24, 1355) for i in range(1, n)]
        L = [pudla("rama", q, M["antr"], r=4), pudla("wypełnienie", lamele(a + 60, b - 60, y), M["antr"], r=4)]
        if n == 1:
            L += [pudla("szyld", [(a + 14, y - 32, 640, a + 46, y + 32, 860)], M["stal"], r=3), rura("klamka", [(a + 30, y - 30, 780), (a + 30, y - 75, 780), (a + 150, y - 75, 780)], 9, M["stal"], seg=12), rura("klamka", [(a + 30, y + 30, 780), (a + 30, y + 75, 780), (a + 150, y + 75, 780)], 9, M["stal"], seg=12),
                  pudla("zawiasy", [(b, y - 14, z, b + 22, y + 14, z + 90) for z in (-150, 1120)], M["stalcz"], r=3)]
        else:
            L += [pudla("szyna", [(a - 100, y - 60, -330, b + 100, y + 60, -326)], M["stalcz"], r=0)]
        for o in L:
            o["info"] = info


def zielony(M, X, x0, y0, x1, y1, h, los):
    """Dach zielony: obróbka 90 mm i mata rozchodnikowa z kępkami."""
    L = [pudla("obróbka dachu", [(x0 - 40, y0 - 30, h - 100, x1 + 60, y1 + 30, h - 10), (x0 - 40, y0 - 30, h - 10, x0, y1 + 30, h + 30), (x1 + 20, y0 - 30, h - 10, x1 + 60, y1 + 30, h + 30), (x0, y0 - 30, h - 10, x1 + 20, y0 + 10, h + 30), (x0, y1 - 10, h - 10, x1 + 20, y1 + 30, h + 30)], M["antr"], r=4)]
    n, m = int((x1 - x0) / 45), int((y1 - y0) / 45)
    V = [(x0 + (x1 + 20 - x0) * i / n, y0 + 10 + (y1 - y0 - 20) * j / m, h + 22 + 26 * abs(noise.noise(Vector((i, j, h)) * .55)) + 22 * abs(noise.noise(Vector((i, j, h)) * .19)) + los.uniform(0, 9)) for i in range(n + 1) for j in range(m + 1)]
    L.append(obj("rozchodnik", V, [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)], X["roz"]))
    return L


def wiaty(M):
    """Wiata na 3 pojemniki, drewutnia 4,0 mp i domek gospodarczy pod dachem zielonym: szkielet 80 × 80, lamele aluminiowe czarne (E6 detal F)."""
    X, los = dod(), random.Random(4)
    # pojemniki: drzwiczki i klapy od wschodu, tabliczki frakcji
    x0, y0, x1, y1 = B["pojemniki"]
    L = [pudla("szkielet", [(x, y, -60, x + 60, y + 60, 1350) for x in (x0, x1 - 60) for y in (y0, y1 - 60)] + [(x1 - 60, y0 + 60 + (y1 - y0 - 120) * i / 3 - 20, -60, x1 - 10, y0 + 60 + (y1 - y0 - 120) * i / 3 + 20, 1350) for i in (1, 2)], M["antr"], r=3),
         pudla("boki", [(x0 + 60, y, z, x1 - 60, y + 25, z + 95) for y in (y0 + 12, y1 - 37) for z in range(-30, 1260, 105)] + [(x0 + 12, y0 + 60, z, x0 + 37, y1 - 60, z + 95) for z in range(-30, 1260, 105)], M["antr"], r=3)]
    D, T, U = [], [], []
    for i in range(3):
        a, b = y0 + 60 + (y1 - y0 - 120) * i / 3 + 25, y0 + 60 + (y1 - y0 - 120) * (i + 1) / 3 - 25
        D += [(x1 - 22, a, z, x1 + 3, b, z + 95) for z in range(-20, 1230, 104)]
        U += [(x1 - 34, a + 30, -20, x1 - 22, a + 70, 1215), (x1 - 34, b - 70, -20, x1 - 22, b - 30, 1215)]
        T.append(pudla(f"tabliczka {i}", [(x1 + 3, (a + b) / 2 - 110, 1080, x1 + 7, (a + b) / 2 + 110, 1200)], X[("p1", "p2", "p3")[i]], r=1))
        T.append(rura("uchwyt", [(x1, b - 60, 800), (x1 + 38, b - 60, 800), (x1 + 38, b - 60, 980), (x1, b - 60, 980)], 7, M["stal"], seg=10))
    L += [pudla("drzwiczki", D, M["antr"], r=3), pudla("listwy drzwiczek", U, M["antr"], r=1), *T, pudla("cień wnętrza", [(x0 + 45, y0 + 45, -58, x1 - 45, y1 - 45, 1330)], M["guma"], r=0)] + zielony(M, X, x0, y0, x1, y1, 1450, los)
    for o in L:
        o["info"] = "Wiata na 3 pojemniki (zmieszane, papier, plastik), klapy i drzwiczki, dach zielony"
    # drewutnia: front otwarty, tył i boki ażurowe
    x0, y0, x1, y1 = B["drewutnia"]
    L = [pudla("słupy", [(x, y, -60, x + 80, y + 80, 2100) for x in (x0, x1 - 80) for y in (y0, y1 - 80)] + [(x1 - 80, y0 + 80, 2020, x1, y1 - 80, 2100), (x0 + 80, y0 + 40, 20, x0 + 140, y1 - 40, 60), (x1 - 160, y0 + 40, 20, x1 - 100, y1 - 40, 60)], M["antr"], r=3),
         pudla("ażur", [(x0 + 80, y, z, x1 - 80, y + 22, z + 70) for y in (y0 + 10, y1 - 32) for z in range(60, 2010, 130)] + [(x0 + 10, y0 + 80, z, x0 + 32, y1 - 80, z + 70) for z in range(60, 2010, 130)], M["antr"], r=3)] + zielony(M, X, x0, y0, x1, y1, 2200, los)
    for o in L:
        o["info"] = "Drewutnia 4,0 mp, tył i boki ażurowe, dach zielony"
    K, z, w = [], 142, 0
    while z < 1880:
        y = y0 + 168 + w * 76
        while y < y1 - 158:
            r = los.uniform(68, 82)
            c = los.uniform(-35, 25)
            K.append(((x0 + 210 + c, y + los.uniform(-7, 7), z + los.uniform(-6, 6)), (x1 - 125 + c, y + los.uniform(-7, 7), z + los.uniform(-6, 6)), r))
            y += 153
        z, w = z + 134, 1 - w
    klody("drewno", K, M, X)["info"] = "Drewno kominkowe"
    p = pudla("podłoże wiat", [(x0 - 60, B["domek"][1] - 20, -160, x1 + 20, B["pojemniki"][3] + 20, -68)], M["beton"], r=0)
    p["info"] = "Kostka pod wiatami"
    # domek: lamele na pełnej ścianie, drzwi dwuskrzydłowe 1,40
    x0, y0, x1, y1 = B["domek"]
    ym = (y0 + y1) / 2
    L = [pudla("ściany", [(x0 + 25, y0 + 25, -60, x1 - 30, y1 - 25, 2100)], M["guma"], r=0), pudla("narożniki", [(x, y, -60, x + 70, y + 70, 2100) for x in (x0, x1 - 70) for y in (y0, y1 - 70)] + [(x1 - 30, ym + s * 735 - 30, -60, x1, ym + s * 735 + 30, 2100) for s in (-1, 1)], M["antr"], r=3)]
    W = [(x0 + 70 + i * 76.5, y, -40, x0 + 70 + i * 76.5 + 68, y + 22, 2095) for i in range(int((x1 - x0 - 140) / 76.5)) for y in (y0 + 5, y1 - 27)] + [(x0 + 5, y0 + 70 + i * 76.5, -40, x0 + 27, y0 + 70 + i * 76.5 + 68, 2095) for i in range(int((y1 - y0 - 140) / 76.5))]
    W += [(x1 - 28, a + k * (b - a) / n + 4, -30, x1 - 4, a + (k + 1) * (b - a) / n - 4, 2070) for a, b, n in ((y0 + 70, ym - 765, 2), (ym + 765, y1 - 70, 2)) for k in range(n)]
    L += [pudla("lamele pionowe", W, M["antr"], r=3), pudla("skrzydła", [(x1 - 26, a + k * 86.9 + 4, -20, x1 + 2, a + (k + 1) * 86.9 - 4, 2060) for a in (ym - 703, ym + 8) for k in range(8)], M["antr"], r=3)]
    for s in (-1, 1):
        L.append(rura("pochwyt", [(x1, ym + s * 52, 900), (x1 + 42, ym + s * 52, 900), (x1 + 42, ym + s * 52, 1200), (x1, ym + s * 52, 1200)], 9, M["stal"], seg=12))
        L.append(pudla("zawias", [(x1 - 2, ym + s * 700 - 12, z, x1 + 14, ym + s * 700 + 12, z + 90) for z in (200, 1000, 1800)], M["stalcz"], r=3))
    for o in L + zielony(M, X, x0, y0, x1, y1, 2200, los):
        o["info"] = "Domek gospodarczy 2,05 × 1,2 m, drzwi dwuskrzydłowe 1,40, dach zielony"


def placzabaw(M):
    """Wieża 1,2 × 1,2 z podestem h 1,2, ścianką wspinaczkową, piaskownicą i daszkiem; zjeżdżalnia 2,0 m; belka h 2,1 z bocianim gniazdem Ø 1,0; trzy pnie."""
    X, los = dod(), random.Random(9)
    x0, y0, x1, y1 = B["wieza"]
    xm = (x0 + x1) / 2
    N = "Wieża placu zabaw ze ścianką wspinaczkową"
    L = [pudla("słupy", [(x, y, -100, x + 90, y + 90, 2500) for x in (x0, x1 - 90) for y in (y0, y1 - 90)], M["teak_z"], r=6),
         pudla("podest", [(x0 + 4, y0 + 92 + k * 112.4, 1172, x1 - 4, y0 + 92 + k * 112.4 + 106, 1200) for k in range(9)], M["teak_x"], r=3), pudla("belki podestu", [(x0 + 90, y, 1060, x1 - 90, y + 45, 1172) for y in (y0 + 22, y1 - 67)], M["teak_x"], r=3),
         pudla("belki boczne", [(x, y0 + 90, 1060, x + 45, y1 - 90, 1172) for x in (x0 + 22, x1 - 67)], M["teak_y"], r=3)]
    G = [(1450, 1510), (1700, 1760), (1920, 1980)]
    L += [pudla("balustrada", [(x0 + 90, y0 + 22, a, x1 - 90, y0 + 60, b) for a, b in G] + [(x0 + 90, y1 - 60, 1920, x1 - 90, y1 - 22, 1980)], M["teak_x"], r=4), pudla("balustrada bok", [(x, y0 + 90, a, x + 38, y1 - 90, b) for a, b in G for x in (x0 + 22, x1 - 60)], M["teak_y"], r=4),
          pudla("ścianka", [(x1 - 32, y0 + 92, 60 + k * 182, x1 - 4, y1 - 92, 60 + k * 182 + 176) for k in range(6)], M["teak_y"], r=3)]
    for k in range(11):                                                         # chwyty: rozstaw typowy
        o = toczony("chwyt", [(0, 0), (44, 0), (46, 10), (34, 32), (16, 42), (0, 43)], M[("ral", "szalwia", "tk1")[k % 3]] if 0 else (X["p1"], X["p3"], X["slizg"])[k % 3], seg=16, skala=(1, .72))
        ustaw(o, (x1 - 5, y0 + 200 + (k * 373) % 800, 170 + k * 92), (los.uniform(0, 90), 90, 0))
        L.append(o)
    L += [pudla("rama piaskownicy", [(x0 + 90, y0 + 10, -80, x1 - 90, y0 + 50, 160), (x0 + 90, y1 - 50, -80, x1 - 90, y1 - 10, 160)], M["teak_x"], r=5), pudla("rama piaskownicy bok", [(x0 + 10, y0 + 90, -80, x0 + 50, y1 - 90, 160)], M["teak_y"], r=5)]
    n = 22
    V = [(x0 + 50 + (x1 - x0 - 90) * i / n, y0 + 50 + (y1 - y0 - 100) * j / n, 62 + 34 * noise.noise(Vector((i, j, 2)) * .23) + 9 * noise.noise(Vector((i, j, 5)) * .8)) for i in range(n + 1) for j in range(n + 1)]
    p = obj("piasek", V, [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1] for i in range(n) for j in range(n)], X["piasek"])
    p["info"] = "Piaskownica pod podestem"
    for s in (-1, 1):                                                           # daszek dwuspadowy z grubością i okapem
        L.append(wielobok("połać", [(xm, 3050), (xm + s * 780, 2450), (xm + s * 768, 2432), (xm, 3026)][::s], y0 - 150, y1 + 150, X["slizg"], r=2, os="y"))
        L.append(rura("krokiew", [(xm + s * 20, y0 + 45, 2985), (xm + s * 590, y0 + 45, 2548)], 26, M["teak_x"], seg=4))
        L.append(rura("krokiew", [(xm + s * 20, y1 - 45, 2985), (xm + s * 590, y1 - 45, 2548)], 26, M["teak_x"], seg=4))
    L.append(pudla("kalenica", [(xm - 22, y0 - 100, 2950, xm + 22, y1 + 100, 3020)], M["teak_y"], r=4))
    for o in L:
        o["info"] = N
    # ślizg: koryto wzdłuż gładkiej krzywej
    a, _, b, _ = B["zjezdzalnia"]
    pkt = krzywka([(y1 - 60, 1206), (y1 + 180, 1185), (y1 + 420, 1040), (y1 + 1150, 560), (y1 + 1560, 300), (y1 + 1800, 225), (y1 + 2000, 215)], 12)
    pr = [(a, 165), (a + 16, 172), (a + 26, 160), (a + 34, 40), (a + 62, 8), (a + 110, 0), (b - 110, 0), (b - 62, 8), (b - 34, 40), (b - 26, 160), (b - 16, 172), (b, 165), (b - 8, 30), (b - 40, -14), (a + 40, -14), (a + 8, 30)]
    V, m = [], len(pr)
    for i, (y, z) in enumerate(pkt):
        q, r = pkt[min(i + 1, len(pkt) - 1)], pkt[max(i - 1, 0)]
        t = Vector((q[0] - r[0], q[1] - r[1])).normalized()
        V += [(x, y - t.y * h, z + t.x * h) for x, h in pr]
    F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(len(pkt) - 1) for j in range(m)] + [list(range(m)), list(range((len(pkt) - 1) * m, len(pkt) * m))[::-1]]
    o = obj("ślizg", V, F, X["slizg"])
    norm_na_zewn(o)
    ostre(o, 38)
    q = rura("noga ślizgu", [(a + 60, y1 + 1700, 235), (a + 60, y1 + 1700, -90)], 16, M["stal"], seg=10), rura("noga ślizgu", [(b - 60, y1 + 1700, 235), (b - 60, y1 + 1700, -90)], 16, M["stal"], seg=10)
    for t in (o, *q):
        t["info"] = "Zjeżdżalnia 2,0 m"
    # huśtawka
    sx, ya, yb, h = B["hustawka"]
    cy = (ya + yb) / 2
    L = [rura("belka", [(sx, ya - 60, h), (sx, yb + 45, h)], 50, M["teak_y"], seg=18), rura("noga", [(sx - 900, ya + 50, -100), (sx - 30, ya + 50, h - 10)], 45, M["teak_z"], seg=16), rura("noga", [(sx + 900, ya + 50, -100), (sx + 30, ya + 50, h - 10)], 45, M["teak_z"], seg=16),
         pudla("rozpora", [(sx - 520, ya + 32, 780, sx + 520, ya + 68, 850)], M["teak_x"], r=4), pudla("obejma", [(sx - 62, ya + 5, h - 62, sx + 62, ya + 12, h + 58), (sx - 62, ya + 90, h - 62, sx + 62, ya + 97, h + 58)], M["stalcz"], r=2)]
    R = [(sx + 500 * math.cos(t), cy + 500 * math.sin(t), 400) for t in np.linspace(0, 2 * math.pi, 49)[:-1]]
    L.append(rura("obręcz", R, 30, M["lina"], seg=12, zam=True))
    for t in np.linspace(-420, 420, 11):
        w = math.sqrt(500 ** 2 - t * t) - 22
        ug = lambda c, d: 392 - 55 * (1 - (c * c + d * d) / 250000)
        L.append(rura("siatka", [(sx + t, cy + w * k, ug(t, w * k)) for k in (-1, -.5, 0, .5, 1)], 5, M["lina"], seg=6))
        L.append(rura("siatka", [(sx + w * k, cy + t, ug(t, w * k)) for k in (-1, -.5, 0, .5, 1)], 5, M["lina"], seg=6))
    for t in (45, 135, 225, 315):
        c, s = math.cos(math.radians(t)), math.sin(math.radians(t))
        L.append(rura("lina", [(sx + 500 * c, cy + 500 * s, 405), (sx, cy + (450 if s > 0 else -450), h - 60)], 7, M["lina"], seg=8))
    for s in (-1, 1):
        L.append(toczony("zawiesie", [(0, -22), (12, -22), (14, 0), (12, 22), (0, 22)], M["stal"], (sx, h - 62), 16, "y"))
        ustaw(L[-1], (0, cy + s * 450, 0))
    for o in L:
        o["info"] = "Huśtawka przy wieży: belka h 2,10, bocianie gniazdo Ø 1,0"
    pni = klody("pnie", [((x, y, -110), (x, y, z), 170) for (x, y), z in zip(B["pnie"], (280, 280, 280))], M, X, 3)
    faza(pni, 8, 2, 50)
    pni["info"] = "Pień do skakania"


def krzywka(P, n):
    """Krzywa Catmulla–Roma w płaszczyźnie."""
    P = [Vector(p) for p in P]
    P, W = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]], []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        W += [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in (k / n for k in range(n))]
    return W + [tuple(P[-2])]


def warzywnik(M):
    """Trzy skrzynie warzywne i skrzynia na truskawki z cortenu: blacha z zawiniętym rantem 30 mm i przetłoczeniami; kompostownik dwukomorowy z desek 25 × 120."""
    X, los = dod(), random.Random(6)
    for (x0, y0, x1, y1), h, info in [(r, 700, "Skrzynia warzywna, corten") for r in B["skrzynie"]] + [(B["truskawki"], 620, "Skrzynia na truskawki")]:
        L = [pudla("blacha", [(x0, y0, -100, x0 + 5, y1, h), (x1 - 5, y0, -100, x1, y1, h), (x0 + 5, y0, -100, x1 - 5, y0 + 5, h), (x0 + 5, y1 - 5, -100, x1 - 5, y1, h)], X["corten"], r=1.5),
             pudla("rant", [(x0, y0, h - 4, x0 + 32, y1, h), (x1 - 32, y0, h - 4, x1, y1, h), (x0 + 32, y0, h - 4, x1 - 32, y0 + 32, h), (x0 + 32, y1 - 32, h - 4, x1 - 32, y1, h)], X["corten"], r=1.5)]
        for a, b, o_ in ((x0, x1, "x"), (y0, y1, "y")):                         # żebra zewnętrzne
            for k in range(1, max(2, round((b - a) / 750))):
                t = a + (b - a) * k / max(2, round((b - a) / 750))
                L.append(pudla("żebro", [(t - 3, y0 - 9, -90, t + 3, y0, h - 3), (t - 3, y1, -90, t + 3, y1 + 9, h - 3)] if o_ == "x" else [(x0 - 9, t - 3, -90, x0, t + 3, h - 3), (x1, t - 3, -90, x1 + 9, t + 3, h - 3)], X["corten"], r=1))
        n, m = int((x1 - x0) / 40), int((y1 - y0) / 40)
        V = [(x0 + 4 + (x1 - x0 - 8) * i / n, y0 + 4 + (y1 - y0 - 8) * j / m, h - 82 + 16 * noise.noise(Vector((i, j, x0 * .01)) * .4) + los.uniform(-6, 6)) for i in range(n + 1) for j in range(m + 1)]
        L.append(obj("ziemia", V, [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)], M["ziemia"], gladko=False))
        for o in L:
            o["info"] = info
    x0, y0, x1, y1 = B["kompostownik"]
    pudla("grunt pod kompostownikiem", [(x0 - 20, y0 - 20, -160, x1 + 20, y1 + 20, -72)], M["ziemia"], r=0)["info"] = "Kompostownik 2-komorowy"
    ym = (y0 + y1) / 2
    Zz = [ZG + 10 + k * 160 for k in range(6)]
    L = [pudla("deski x", [(x0, y, z, x1, y + 25, z + 120) for z in Zz for y in (y0, ym - 12, y1 - 25)], M["teak_x"], r=3), pudla("deski y", [(x, y0 + 26, z, x + 25, y1 - 26, z + 120) for z in Zz for x in (x0, x1 - 25)], M["teak_y"], r=3),
         pudla("słupki", [(x, y, -100, x + 60, y + 60, 880) for x in (x0 + 26, x1 - 86) for y in (y0 + 26, ym + 14, y1 - 86)], M["teak_z"], r=3)]
    for o in L:
        o["info"] = "Kompostownik 2-komorowy"
    for a, b, h in ((y0 + 30, ym - 16, 560), (ym + 16, y1 - 30, 300)):
        n = 22
        V = [(x0 + 30 + (x1 - x0 - 60) * i / n, a + (b - a) * j / n, h + 130 * (1 - ((i / n - .5) ** 2 + (j / n - .5) ** 2) * 2.4) - 60 + 26 * noise.noise(Vector((i, j, a)) * .5) + los.uniform(-9, 9)) for i in range(n + 1) for j in range(n + 1)]
        o = obj("kompost", V, [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1] for i in range(n) for j in range(n)], M["kora"])
        o["info"] = "Kompost"


def szklarnia(M):
    """Szklarnia 3,8 × 2,5 m, okap 1,75, kalenica 2,45: profile aluminiowe 36 mm, szkło 4 mm, cokół betonowy, drzwi w szczycie zachodnim (strona drzwi: założenie), okno dachowe, dwie grządki z desek."""
    X = dod()
    x0, y0, x1, y1 = B["szklarnia"]
    ym, ze, zr = (y0 + y1) / 2, 1750, 2450
    N = "Szklarnia 3,8 × 2,5 m, rama"
    pudla("cokół", [(x0, y0, -100, x1, y0 + 80, 120), (x0, y1 - 80, -100, x1, y1, 120), (x0, y0 + 80, -100, x0 + 80, ym - 420, 120), (x0, ym + 420, -100, x0 + 80, y1 - 80, 120), (x1 - 80, y0 + 80, -100, x1, y1 - 80, 120)], M["beton"], r=5)["info"] = "Szklarnia, cokół"
    s, L = 18, []
    Xs = [x0 + 40 + (x1 - x0 - 80) * i / 6 for i in range(7)]
    a, b, za = y0 + 40, y1 - 40, 120
    L.append(pudla("słupki", [(x - s, y - s, za, x + s, y + s, ze) for x in Xs for y in (a, b)] + [(x, y - s, za, x + 2 * s, y + s, ze + (zr - ze) * (1 - abs(y - ym) / (b - ym)) - 10) for x in (x0 + 22, x1 - 58) for y in (ym - 400, ym + 400)], M["antr"], r=2))
    L.append(pudla("rygle", [(Xs[0], y - s, z - s, Xs[-1], y + s, z + s) for y in (a, b) for z in (za + s, 950, ze)] + [(Xs[0], ym - 24, zr - 24, Xs[-1], ym + 24, zr + 24)]
                   + [(x0 + 22, p, z - s, x0 + 58, q, z + s) for z in (za + s, 950, ze) for p, q in ((a, ym - 400), (ym + 400, b))] + [(x0 + 22, ym - 400, 2010, x0 + 58, ym + 400, 2046)] + [(x1 - 58, a, z - s, x1 - 22, b, z + s) for z in (za + s, 950, ze)], M["antr"], r=2))
    for x in Xs:
        for y in (a, b):
            L.append(rura("krokiew", [(x, y, ze), (x, ym, zr)], 24, M["antr"], seg=4))
    D = pudla("skrzydło drzwi", [(x0 + 6, y - 22, 40, x0 + 34, y + 22, 1985) for y in (ym - 370, ym + 370)] + [(x0 + 6, ym - 350, z - 24, x0 + 34, ym + 350, z + 24) for z in (64, 950, 1962)], M["antr"], r=2)
    L += [D, rura("pochwyt", [(x0 + 6, ym + 330, 980), (x0 - 34, ym + 330, 980), (x0 - 34, ym + 330, 1180), (x0 + 6, ym + 330, 1180)], 7, M["stal"], seg=10)]
    k = (zr - ze) / (b - ym)                                                     # uchylne okno w połaci południowej
    p = lambda y, d: ze + (y - a) * k + d
    L.append(rura("okno dachowe", [(Xs[2] + 30, ym - 60, p(ym - 60, 30)), (Xs[3] - 30, ym - 60, p(ym - 60, 30)), (Xs[3] - 30, ym - 620, p(ym - 620, 210)), (Xs[2] + 30, ym - 620, p(ym - 620, 210))], 14, M["antr"], seg=4, zam=True))
    for o in L:
        o["info"] = N
    V, F = [], []
    def szyba(*Q):
        F.append([len(V) + i for i in range(len(Q))])
        V.extend(Q)
    for y in (a, b):
        szyba((Xs[0], y, za), (Xs[-1], y, za), (Xs[-1], y, ze), (Xs[0], y, ze))
        szyba((Xs[0], y, ze), (Xs[-1], y, ze), (Xs[-1], ym, zr), (Xs[0], ym, zr))
    szyba((x1 - 40, a, za), (x1 - 40, b, za), (x1 - 40, b, ze), (x1 - 40, ym, zr), (x1 - 40, a, ze))
    szyba((x0 + 40, a, za), (x0 + 40, ym - 400, za), (x0 + 40, ym - 400, ze), (x0 + 40, a, ze))
    szyba((x0 + 40, ym + 400, za), (x0 + 40, b, za), (x0 + 40, b, ze), (x0 + 40, ym + 400, ze))
    szyba((x0 + 40, a, ze), (x0 + 40, ym - 400, ze), (x0 + 40, ym - 400, 2028), (x0 + 40, ym + 400, 2028), (x0 + 40, ym + 400, ze), (x0 + 40, b, ze), (x0 + 40, ym, zr))
    szyba((x0 + 20, ym - 360, 64), (x0 + 20, ym + 360, 64), (x0 + 20, ym + 360, 1962), (x0 + 20, ym - 360, 1962))
    szk = M["szyba"].copy()
    szk.name, szk.use_backface_culling, szk["krycie"] = "Szkło szklarni", False, .07
    obj("szkło", V, F, szk, gladko=False)["info"] = "Szklarnia, szkło hartowane 4 mm"
    los = random.Random(2)
    for c in (y0 + 400, y1 - 400):
        g = pudla("grządka", [(x0 + 300, c + s_ * 238 - 12, -60 + k * 145, x1 - 200, c + s_ * 238 + 12, -60 + k * 145 + 138) for s_ in (-1, 1) for k in (0, 1)], M["teak_x"], r=3)
        h = pudla("grządka czoło", [(x, c - 226, -60 + k * 145, x + 24, c + 226, -60 + k * 145 + 138) for x in (x0 + 300, x1 - 224) for k in (0, 1)], M["teak_y"], r=3)
        n, m = 66, 11
        V = [(x0 + 324 + (x1 - x0 - 548) * i / n, c - 226 + 452 * j / m, 185 + 14 * noise.noise(Vector((i, j, c)) * .4) + los.uniform(-5, 5)) for i in range(n + 1) for j in range(m + 1)]
        z = obj("ziemia", V, [[i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1] for i in range(n) for j in range(m)], M["ziemia"], gladko=False)
        for o in (g, h, z):
            o["info"] = "Szklarnia, grządki"


def drobne(M):
    """Ławka 1,6 m przy wejściu, stacja robota, płyta z trzema jednostkami zewnętrznymi klimatyzacji, słupki SL1–SL4, włazy, obrzeża trawnika."""
    X = dod()
    x0, y0, x1, y1 = B["lawka"]
    pudla("listwy ławki", [(x0, y0 + k * 90, 372, x1, y0 + k * 90 + 80, 410) for k in range(5)] + [(x0, y1 - 40, 520 + k * 110, x1, y1 - 14, 610 + k * 110) for k in range(3)], M["teak_x"], r=5)["info"] = "Ławka przy wejściu 1,6 m"
    for x in (x0 + 130, x1 - 180):
        for o in (pudla("noga", [(x, y0 + 30, -50, x + 50, y0 + 38, 364), (x, y1 - 60, -50, x + 50, y1 - 50, 850), (x, y0 + 30, 362, x + 50, y1 - 50, 371), (x, y0 + 38, -48, x + 50, y1 - 60, -40)], M["antr"], r=2),):
            o["info"] = "Ławka przy wejściu, stelaż"
    x0, y0, x1, y1 = B["robot"]
    ym = (y0 + y1) / 2
    L = [pudla("płyta stacji", [(x0 + 40, y0 + 100, ZG - 5, x1 - 10, y1 - 100, ZG + 14)], M["czarny"], r=6), pudla("dok", [(x0 + 40, ym - 150, ZG + 14, x0 + 130, ym + 150, ZG + 250)], M["antr"], r=22, seg=4), pudla("daszek", [(x0 + 60, y0 + 90, ZG + 330, x1 - 120, y1 - 90, ZG + 342)], M["antr"], r=5),
         pudla("wsporniki daszka", [(x0 + 66, y, ZG, x0 + 90, y + 16, ZG + 332) for y in (y0 + 94, y1 - 110)], M["antr"], r=2)]
    r = miekka("obudowa robota", (x0 + 150, ym - 195, ZG + 40, x0 + 690, ym + 195, ZG + 235), M["antr"], r=110, kopula=34, fald=0, pot=3.0)
    L += [r, *[toczony("koło", [(0, y - 22), (96, y - 22), (104, y - 14), (104, y + 14), (96, y + 22), (0, y + 22)], M["guma"], (x0 + 270, ZG + 104), 32, "y") for y in (ym - 212, ym + 212)]]
    for o in L:
        o["info"] = "Stacja robota koszącego (model typowy, urządzenie do doboru)"
    x0, y0, x1, y1 = B["ac_plyta"]
    pudla("płyta AC", [(x0, y0, -130, x1, y1, 20)], M["beton"], r=8)["info"] = "Płyta pod jednostki klimatyzacji"
    for k, u in B["ac"].items():                                                # nadmuch na wschód, od ściany
        x0, y0, x1, y1 = u["b"]
        z0, z1 = u["z"]
        cy, cz, r = y0 + (y1 - y0) * .60, (z0 + z1) / 2, min((z1 - z0) * .43, (y1 - y0) * .34)
        L = [pudla("obudowa", [(x0, y0, z0, x1, y1, z1)], M["bialy"], r=12, seg=3), pudla("stopy", [(x0 - 15, y, 20, x1 + 15, y + 50, z0) for y in (y0 + 110, y1 - 160)], M["stal"], r=2), pudla("podział", [(x1 - 1, y0 + (y1 - y0) * .22, z0 + 14, x1 + 1.5, y0 + (y1 - y0) * .22 + 3, z1 - 14)], M["ramka"], r=0),
             toczony("wnęka wentylatora", [(0, x1 + 1), (r, x1 + 1), (r + 12, x1 + 5), (r + 14, x1)], M["czarny"], (cy, cz), 64, "x"), toczony("piasta", [(0, x1 + 8), (46, x1 + 8), (50, x1 + 2)], M["ral"], (cy, cz), 28, "x"),
             pudla("pokrywa zaworów", [(x0 + 50, y0 - 26, z0 + 60, x0 + 200, y0 + 2, z0 + 250)], M["bialy"], r=8), pudla("lamele wymiennika", [(x0 - 3, y0 + 60 + i * 24, z0 + 30, x0 + 1, y0 + 60 + i * 24 + 8, z1 - 30) for i in range(int((y1 - y0 - 120) / 24))], M["ral"], r=0)]
        L += [rura("kratka", [(x1 + 14 - 5 * (q / r), cy + q * math.cos(t), cz + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 41)[:-1]], 2.2, M["bialy"], seg=5, zam=True) for q in np.linspace(r * .24, r, 9)]
        L += [rura("ramię kratki", [(x1 + 14, cy + 40 * math.cos(t), cz + 40 * math.sin(t)), (x1 + 8, cy + r * math.cos(t), cz + r * math.sin(t))], 2.6, M["bialy"], seg=5) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
        for o in L:
            o["info"] = u["n"]
    for k, u in B["slupki"].items():
        x, y = u["xy"]
        L = [pudla("słupek", [(x - 60, y - 60, -100, x + 60, y + 60, 590)], M["antr"], r=5), pudla("czapka", [(x - 63, y - 63, 590, x + 63, y + 63, 600)], M["antr"], r=3),
             pudla("gniazda", [(x - 42, y - 72, z, x + 42, y - 58, z + 88) for z in (330, 450)], M["ral"], r=6, seg=3), pudla("klapka", [(x - 36, y - 76, z + 6, x + 36, y - 71, z + 82) for z in (330, 450)], M["czarny"], r=4)]
        if u["kran"]:
            L += [rura("kran", [(x + 58, y, 225), (x + 118, y, 225), (x + 130, y, 213), (x + 130, y, 160)], 11, X["mosiadz"], seg=14), toczony("zawór", [(0, 236), (8, 236), (8, 262), (26, 264), (26, 272), (0, 272)], M["antr"], (x + 92, y), 20), toczony("szybkozłączka", [(0, 138), (13, 138), (15, 146), (15, 162), (0, 162)], M["czarny"], (x + 130, y), 20)]
        for o in L:
            o["info"] = u["n"]
    for x, y, n in B["wlazy"]:
        L = [toczony("rama włazu", [(296, ZG - 30), (296, ZG + 3), (322, ZG + 3), (322, ZG - 30)], M["stalcz"], (x, y), 56), toczony("pokrywa włazu", [(0, ZG), (292, ZG), (292, ZG - 20)], M["stalcz"], (x, y), 56),
             pudla("ryfle", [(x + i * 52 - 17 + (j % 2) * 26, y + j * 52 - 4, ZG, x + i * 52 + 17 + (j % 2) * 26, y + j * 52 + 4, ZG + 3) for i in range(-5, 6) for j in range(-5, 6) if math.hypot(i * 52 + (j % 2) * 26, j * 52) < 262], M["stalcz"], r=0)]
        for o in L:
            o["info"] = n
    V, F = [], []
    for R in O["trawnik"]:
        for (ax, ay), (bx, by) in zip(R[:-1], R[1:]):
            d = Vector((bx - ax, by - ay))
            if d.length < .02:
                continue
            n = Vector((-d.y, d.x)).normalized() * 5
            a, b, k = Vector((ax, ay)) * 1000, Vector((bx, by)) * 1000, len(V)
            V += [(*(q + s * n), z) for z in (-200, -62) for q, s in ((a, 1), (b, 1), (b, -1), (a, -1))]
            F += [[k + i for i in q] for q in ((4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6))]
    o = obj("obrzeża", V, F, X["obrz"], gladko=False)
    norm_na_zewn(o)
    o["info"] = "Obrzeże trawnika"


def oprawy(M):
    """Oprawy ogrodu wg e6_osw: słupki h 0,60 z daszkiem, grzybki h 0,50, reflektory na szpilce, punkt w płycie, kinkiety-tuby (kształty typowe, modele do doboru)."""
    X = dod()
    for q in O["oprawy"]:
        x, y, z, g = q["x"] * 1000, q["y"] * 1000, q["z"] * 1000 + 70, q["g"]
        L = []
        if g in ("OG1", "OG6"):
            r = 62 if g == "OG1" else 88
            L = [toczony("trzon", [(0, -80), (19, -80), (19, z - 50), (0, z - 50)], M["antr"], (x, y), 20), toczony("stopa", [(0, ZG), (46, ZG), (46, ZG + 7), (0, ZG + 7)], M["antr"], (x, y), 28),
                 toczony("daszek", [(0, z - 38), (r - 6, z - 38), (r, z - 34), (r - 2, z - 26), (r * .55, z - 8 if g == "OG6" else z - 22), (0, z if g == "OG6" else z - 20)], M["antr"], (x, y), 40), toczony("klosz", [(20, z - 78), (26, z - 40)], X["klosz_o"], (x, y), 24)]
        elif g == "OG3":
            c, s = math.cos(math.radians(q["az"])), math.sin(math.radians(q["az"]))
            e, f = math.cos(math.radians(q["el"])), math.sin(math.radians(q["el"]))
            a = Vector((x, y, 30))
            d = Vector((c * e, s * e, f))
            L = [toczony("szpilka", [(0, -200), (7, -120), (9, 0), (0, 0)], M["antr"], (x, y), 14), rura("korpus", [tuple(a - d * 30), tuple(a + d * 62)], 30, M["antr"], seg=24), rura("osłona", [tuple(a + d * 60), tuple(a + d * 82)], 33, M["czarny"], seg=24)]
        elif g == "OG4":
            L = [toczony("punkt w płycie", [(0, -40), (30, -42), (30, -48)], M["stal"], (x, y), 28)]
        elif g in ("EL", "ELW"):
            dx, dy = (1, 0) if x > 18000 else (0, -1)
            L = [toczony("tuba", [(0, z - 75), (34, z - 75), (38, z - 70), (38, z + 75), (0, z + 75)], M["antr"], (x + dx * 62, y + dy * 62), 32), rura("mocowanie", [(x, y, z), (x + dx * 40, y + dy * 40, z)], 14, M["antr"], seg=14)]
        for o in L:
            o["info"] = q["n"]


MODELE = {f.__name__: f for f in (front, brama, wiaty, placzabaw, warzywnik, szklarnia, drobne, oprawy)}

if __name__ == "__main__":
    for n in [a for a in ARG if a in MODELE] or MODELE:
        M = nowa()
        MODELE[n](M)
        for o in bpy.context.scene.objects:
            o["w"], o["k"] = "ogrod", 9
            assert o.get("info"), o.name
        zapisz(n, "ogrod", (MODELE[n].__doc__ or "").strip(), lm=False)
