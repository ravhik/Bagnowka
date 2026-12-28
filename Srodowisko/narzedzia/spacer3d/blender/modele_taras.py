# -*- coding: utf-8 -*-
"""Taras i meble ogrodowe wg narzedzia/ogrod/e6.py (obrysy i wysokości). Projekt nie wskazuje produktów: modele typowe w podanych gabarytach.
Meble: środek rzutu, zero na wierzchu tarasu; pergola i nawierzchnia: układ budynku."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
from mathutils.geometry import tessellate_polygon  # noqa: E402

PIL = json.loads((BUD / "pilot.json").read_text("utf8"))
ZT = -20


def nawierzchnia(M):
    """Tarasy: gres 120 × 60 × 2 cm na wspornikach, spoiny 4 mm; krawędź z listwą."""
    for k, P in enumerate(PIL["taras"]):
        P = [Vector((x * 1000, y * 1000, 0)) for x, y in P[:-1]]
        n = len(P)
        T = [list(t) for t in tessellate_polygon([P])]
        V = [(p.x, p.y, ZT) for p in P]
        o = obj(f"gres {k}", V, T, M["gres_taras"], gladko=False)
        for f in o.data.polygons:
            if f.normal.z < 0:
                f.flip()
        obj(f"krawędź {k}", V + [(p.x, p.y, ZT - 90) for p in P], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], M["beton"], gladko=False)
        norm_na_zewn(bpy.data.objects[f"krawędź {k}"])


def pergola(M):
    """Pergola bioklimatyczna 10,2 × 4,1 m, h 2,80: słupy 120, rama 140 × 180 z rynną, lamele 200 mm uchylone 38°, stopy z maskownicą."""
    X0, Y0, X1, Y1, z0, z1 = -1420, -17830, 8800, -13710, 2620, 2800
    for x, y in ((-1360, -13770), (-1360, -17770), (2500, -17770), (5700, -17770)):
        pudlo("słup", (x - 60, y - 60, ZT, x + 60, y + 60, z0), M["antr"], r=4)
        pudla("stopa", [(x - 85, y - 85, ZT, x + 85, y + 85, ZT + 10)], M["antr"], r=2)
    pudla("rama", [(X0, Y0, z0, X1, Y0 + 140, z1), (X0, Y1 - 140, z0, X1, Y1, z1), (X0, Y0 + 140, z0, X0 + 140, Y1 - 140, z1), (X1 - 100, Y0 + 140, z0, X1, Y1 - 140, z1)] + [(x - 70, Y0 + 140, z0, x + 70, Y1 - 140, z1) for x in (2500, 5700)], M["antr"], r=3)
    pudla("rynna wewnętrzna", [(X0 + 140, Y0 + 140, z0, X1 - 100, Y0 + 185, z0 + 45), (X0 + 140, Y1 - 185, z0, X1 - 100, Y1 - 140, z0 + 45)], M["antr"], r=2)
    pola, y = [(X0 + 144, 2426), (2574, 5626), (5774, X1 - 104)], Y0 + 240
    kat = math.radians(38)
    c, s = math.cos(kat), math.sin(kat)
    pr = [(-100, -4), (-92, -10), (-20, -14), (70, -10), (88, -16), (100, -8), (96, 2), (60, 6), (-30, 10), (-96, 6)]                 # profil aerodynamiczny z rynienką
    while y < Y1 - 200:
        for a, b in pola:
            wielobok("lamela", [(y + u * c - v * s, 2712 + u * s + v * c) for u, v in pr], a, b, M["antr"], r=0, os="x")
        y += 200
    L = [o for o in bpy.context.scene.objects if o.name.startswith("lamela")]
    for o in L:
        ostre(o, 40)
    scal(L, "lamele dachu")


def scal(L, nazwa):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    bpy.ops.object.join()
    L[0].name = nazwa


def stol(M):
    """Stół 200 × 100 × 76: blat z listew drewnianych w ramie aluminiowej, nogi 70 mm."""
    a, b, h = 1000, 500, 760
    pudla("blat", [(-a + 6, -b + 6 + i * 98.8, h - 26, a - 6, -b + 6 + i * 98.8 + 94, h) for i in range(10)], M["teak_x"], r=3)
    pudla("rama", [(-a, -b, h - 62, a, -b + 30, h - 27), (-a, b - 30, h - 62, a, b, h - 27), (-a, -b + 30, h - 62, -a + 30, b - 30, h - 27), (a - 30, -b + 30, h - 62, a, b - 30, h - 27), (-20, -b + 30, h - 62, 20, b - 30, h - 27)], M["antr"], r=2)
    pudla("nogi", [(x, y, 0, x + 70, y + 70, h - 62.5) for x in (-a, a - 70) for y in (-b, b - 70)], M["antr"], r=4)


def krzeslo(M):
    """Krzesło 45 × 53 × 86: rama z rurki aluminiowej Ø 22, siedzisko i oparcie z tkaniny na pasach, poducha. Przód w stronę −Y."""
    w = 214
    for s in (-1, 1):
        x = s * w
        rura("rama", krzywa([(x, -235, 0), (x, -215, 425), (x, -200, 440), (x, 170, 428), (x, 196, 440), (x, 262, 860)], 40), 11, M["antr"], seg=12)
        rura("noga tylna", krzywa([(x, 90, 431), (x, 250, 0)], 10), 11, M["antr"], seg=12)
        toczony("stopka", [(0, 0), (13, 0), (13, 8), (0, 8)], M["guma"], (x, -235), 12)
        toczony("stopka", [(0, 0), (13, 0), (13, 8), (0, 8)], M["guma"], (x, 250), 12)
    for y, z in ((-180, 438), (165, 428)):
        rura("poprzeczka", [(-w, y, z), (w, y, z)], 9, M["antr"], seg=10)
    rura("poprzeczka górna", [(-w, 260, 850), (w, 260, 850)], 10, M["antr"], seg=10)
    n = 14
    V, F = [], []                                                     # tkanina siedziska i oparcia ugięta pod ciężarem
    tor = krzywa([(0, -205, 446), (0, 160, 436), (0, 192, 452), (0, 256, 838)], 60, 26)
    for i, p in enumerate(tor):
        for j in range(n + 1):
            u = j / n * 2 - 1
            V.append((u * (w - 8), p[1], p[2] - (10 if i < 15 else 0) * (1 - u * u)))
            if i >= 15:
                V[-1] = (V[-1][0], p[1] + 14 * (1 - u * u), p[2])
    m = len(tor)
    F = [[i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j] for i in range(m - 1) for j in range(n)]
    o = obj("tkanina", V, F, M["zewn"])
    norm_na_zewn(o)
    o.modifiers.new("Gr", "SOLIDIFY").thickness = .006
    miekka("poducha", (-200, -205, 446, 200, 175, 488), M["zewn"], r=19, kopula=8, fald=3, ziarno=2, gest=40, seg=4)


def krzywa(P, r, n=6):
    """Łamana z zaokrąglonymi załamaniami."""
    P = [Vector(p) for p in P]
    Q = [P[0]]
    for i in range(1, len(P) - 1):
        a, b = P[i - 1] - P[i], P[i + 1] - P[i]
        q = min(r, a.length * .48, b.length * .48)
        A, B = P[i] + a.normalized() * q, P[i] + b.normalized() * q
        Q += [A.lerp(P[i], t).lerp(P[i].lerp(B, t), t) for t in np.linspace(0, 1, n)]
    return Q + [P[-1]]


def _siedzisko(M, dl, gl, moduly, hop):
    """Rama z listew drewnianych na ślizgach, oparcie z listew, poduchy siedziska i oparcia. Przód −X, oparcie +X."""
    x0, x1, y0, y1 = -gl / 2, gl / 2, -dl / 2, dl / 2
    pudla("ślizgi", [(x0 + 60, y, 0, x1 - 60, y + 50, 40) for y in (y0 + 90, y1 - 140)], M["antr"], r=4)
    pudla("rama siedziska", [(x0, y0, 170, x0 + 28, y1, 270), (x1 - 28, y0, 170, x1, y1, 270)], M["teak_y"], r=4)
    pudla("rama siedziska boki", [(x0 + 28, y, 170, x1 - 28, y + 28, 270) for y in (y0, y1 - 28)], M["teak_x"], r=4)
    pudla("nogi", [(x, y, 40, x + 55, y + 55, 172) for x in (x0 + 4, x1 - 59) for y in (y0 + 4, y1 - 59)], M["teak_z"], r=5)
    n = int((dl - 60) / 95)
    s = (dl - 60 + 14) / n
    pudla("listwy siedziska", [(x0 + 28, y0 + 30 + i * s, 246, x1 - 28, y0 + 30 + i * s + s - 14, 266) for i in range(n)], M["teak_x"], r=2.5)
    pudla("słupki oparcia", [(x1 - 36, y, 268, x1 - 4, y + 50, hop - 40) for y in np.linspace(y0 + 20, y1 - 70, max(2, moduly + 1))], M["teak_z"], r=4)
    pudla("listwy oparcia", [(x1 - 54, y0, z, x1 - 34, y1, z + 70) for z in (430, 540, hop - 100)], M["teak_y"], r=4)
    w = (dl - 16) / moduly
    for i in range(moduly):
        a = y0 + 8 + i * w
        miekka(f"poducha siedziska {i}", (x0 + 14, a + 3, 268, x1 - 60, a + w - 3, 415), M["zewn"], r=46, kopula=16, fald=7, ziarno=i, gest=36)
        o = miekka(f"poducha oparcia {i}", (-75, -w / 2 + 6, -200, 75, w / 2 - 6, 200), M["zewn"], r=62, kopula=8, fald=8, ziarno=30 + i, gest=36)
        ustaw(o, (x1 - 150, a + w / 2, 622), (0, 14, 0))


def kanapa(M):
    """Kanapa tarasowa 190 × 86 × 86."""
    _siedzisko(M, 1900, 860, 2, 830)
    ustaw(poduszka("jasiek", 420, 420, 140, M["szalwia"], 3), (180, 640, 610), (0, 68, 14))


def fotel_taras(M):
    """Fotel tarasowy 80 × 80."""
    _siedzisko(M, 800, 800, 1, 790)


def stolik_taras(M):
    """Stolik kawowy 60 × 80 × 38, blat z listew."""
    a, b, h = 300, 400, 380
    pudla("blat", [(-a, -b + i * 80.6, h - 24, a, -b + i * 80.6 + 74, h) for i in range(10)], M["teak_x"], r=3)
    pudla("rama", [(-a + 40, -b + 40, h - 60, a - 40, -b + 70, h - 24), (-a + 40, b - 70, h - 60, a - 40, b - 40, h - 24)], M["antr"], r=2)
    pudla("nogi", [(x, y, 0, x + 32, y + 32, h - 24) for x in (-a + 40, a - 72) for y in (-b + 40, b - 72)], M["antr"], r=3)


def krzeslo_tarasik(M):
    """Niski fotel na tarasiku 70 × 70 × 86: rama z rurki, pasy z liny, poducha. Przód −Y."""
    w = 325
    for s in (-1, 1):
        x = s * w
        rura("rama", krzywa([(x, 300, 0), (x, 200, 380), (x, -300, 560), (x, -320, 0)][::-1], 60), 12, M["antr"], seg=12)
        rura("oparcie bok", krzywa([(x * .92, -290, 330), (x * .92, 190, 270), (x * .92, 345, 860)], 70), 11, M["antr"], seg=12)
        rura("łącznik", [(x, 210, 345), (x * .92, 205, 330)], 9, M["antr"], seg=8)
        rura("łącznik", [(x, -310, 330), (x * .92, -290, 330)], 9, M["antr"], seg=8)
    rura("poprzeczka", [(-w * .92, 343, 852), (w * .92, 343, 852)], 11, M["antr"], seg=12)
    rura("poprzeczka", [(-w * .92, -288, 330), (w * .92, -288, 330)], 11, M["antr"], seg=12)
    for i in range(19):
        x = -w * .92 + 30 + i * (w * 1.84 - 60) / 18
        rura("lina", krzywa([(x, -290, 334), (x, 180, 276), (x, 340, 846)], 80, 8), 4, M["lina"], seg=6)
    ustaw(miekka("poducha", (-280, -290, 0, 280, 190, 95), M["zewn"], r=40, kopula=14, fald=6, ziarno=4, gest=36), (0, 0, 322), (-7, 0, 0))
    ustaw(miekka("oparcie", (-270, -50, 0, 270, 50, 400), M["zewn"], r=44, kopula=6, fald=7, ziarno=6, gest=36), (0, 210, 425), (-15, 0, 0))


def stolik_tarasik(M):
    """Okrągły stolik Ø 50 × 49 na nodze z talerzem."""
    toczony("blat", [(0, 466), (244, 466), (250, 472), (250, 484), (246, 490), (0, 490)], M["teak_x"], seg=64)
    toczony("noga", [(0, 0), (170, 0), (170, 6), (150, 10), (22, 14), (18, 24), (18, 452), (90, 460), (90, 466), (0, 466)], M["antr"], seg=48)


def skrzynia(M):
    """Skrzynia-siedzisko na poduchy 120 × 50 × 47: listwy pionowe, wieko z listew, zawiasy."""
    a, b, h = 600, 250, 470
    pudla("ściany", [(-a + i * 80.2, y, 30, -a + i * 80.2 + 77.5, y + 20, h - 40) for i in range(15) for y in (-b, b - 20)], M["teak_z"], r=2.5)
    pudla("boki", [(x, -b + 22 + i * 76.4, 30, x + 20, -b + 22 + i * 76.4 + 73.6, h - 40) for i in range(6) for x in (-a, a - 20)], M["teak_z"], r=2.5)
    pudla("wieko", [(-a - 12, -b - 12 + i * 105, h - 36, a + 12, -b - 12 + i * 105 + 102, h - 12) for i in range(5)], M["teak_x"], r=3)
    pudla("rama", [(-a + 20, -b + 20, 0, a - 20, b - 20, 30)], M["antr"], r=2)
    pudla("wnętrze", [(-a + 20, -b + 20, 32, a - 20, b - 20, h - 42)], M["guma"], r=0)
    pudla("listwa cieniowa", [(-a + 4, -b + 4, h - 41, a - 4, b - 4, h - 36)], M["guma"], r=0)


def grill(M):
    """Grill gazowy 140 × 60 × 118: korpus z dwojgiem drzwi, panel z 4 pokrętłami, pokrywa łukowa z termometrem i uchwytem, dwie półki. Przód −Y (od tarasu)."""
    x0, x1, b = -370, 370, 300
    pudlo("korpus", (x0, -b + 20, 90, x1, b, 760), M["antr"], r=5)
    pudla("drzwi", [(x0 + 8, -b, 100, -3, -b + 20, 742), (3, -b, 100, x1 - 8, -b + 20, 742)], M["antr"], r=4)
    pudla("uchwyty drzwi", [(-40, -b - 26, 560, -28, -b - 14, 720), (28, -b - 26, 560, 40, -b - 14, 720)], M["stal"], r=4)
    pudla("mocowania", [(x, -b - 16, z, x + 8, -b + 2, z + 8) for x in (-38, 30) for z in (572, 700)], M["stal"], r=1)
    wielobok("panel", [(-b - 12, 760), (-b - 42, 852), (-b + 60, 862), (-b + 60, 760)], x0, x1, M["stal"], r=3, os="x")
    for x in (-255, -85, 85, 255):
        o = toczony("pokrętło", [(0, 34), (17, 34), (20, 30), (22, 8), (28, 6), (28, 0), (0, 0)], M["czarny"], seg=28)
        ustaw(o, (x, -b - 28, 806), (72, 0, 0))
    pudla("półki", [(-700, -b + 10, 838, x0, b - 10, 862), (x1, -b + 10, 838, 700, b - 10, 862)], M["stal"], r=6)
    pudlo("rynna paleniska", (x0, -b + 40, 760, x1, b, 872), M["antr"], r=4)
    P = [(-b + 26 + 548 * (1 - math.cos(t)) / 2, 876 + 292 * math.sin(t) ** .62) for t in np.linspace(0, math.pi, 25)]
    wielobok("pokrywa", P[::-1], x0 + 26, x1 - 26, M["stal"], r=0, os="x")
    ostre(bpy.data.objects["pokrywa"], 50)
    for s in (-1, 1):
        wielobok("bok pokrywy", [((y + 0) * 1.012 - 0, 874 + (z - 874) * 1.02) for y, z in P[::-1]], s * 344 - 14, s * 344 + 14, M["antr"], r=2, os="x")
    rura("uchwyt pokrywy", [(-270, -b - 26, 985), (270, -b - 26, 985)], 12, M["stal"], seg=16)
    for x in (-240, 240):
        rura("wspornik", [(x, -b - 26, 985), (x, -b + 60, 985)], 7, M["czarny"], seg=10)
    o = toczony("termometr", [(0, 14), (34, 14), (38, 10), (38, 0), (0, 0)], M["chrom"], seg=36)
    ustaw(o, (0, -b + 62, 1075), (62, 0, 0))
    for x in (x0 + 60, x1 - 60):
        for y in (-b + 80, b - 60):
            toczony("kółko", [(0, x - 16), (40, x - 16), (44, x - 10), (44, x + 10), (40, x + 16), (0, x + 16)], M["guma"], (y, 44), 28, "x")


def jacuzzi(M):
    """Jacuzzi dmuchane Ø 2,06 × 0,70: ściana z komorami, kołnierz, dysze na dnie, woda."""
    n, V, F = 144, [], []
    prof = [(960, 0), (1000, 12), (1022, 60), (1030, 160), (1028, 470), (1022, 590), (1004, 662), (960, 696), (900, 704), (842, 692), (806, 655), (800, 590), (800, 200), (790, 60), (0, 50)]
    P = []
    for (a, b), (c, d) in zip(prof[:-1], prof[1:]):
        k = 5 if abs(d - b) > 200 else 2
        P += [(a + (c - a) * t / k, b + (d - b) * t / k) for t in range(k)]
    P.append(prof[-1])
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, z in P:
            kom = abs(math.sin(a * 12)) ** .35                          # 24 komory pionowe ze zgrzewami
            w = 24 * (1 - kom) * (1 if r > 1015 and 90 < z < 600 else 0) + 10 * (1 - kom) * (1 if 799 < r < 805 and 150 < z < 600 else 0) * -1
            V.append(((r - w) * math.cos(a), (r - w) * math.sin(a), z))
    k = len(P)
    F = [[i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + j + 1, i * k + j + 1] for i in range(n) for j in range(k - 1)]
    o = obj("niecka", V, F, M["pcv"])
    norm_na_zewn(o)
    toczony("dno", [(0, 56), (795, 66)], M["dno"], seg=64)
    toczony("pas dolny", [(1031, 30), (1036, 40), (1036, 70), (1031, 80)], M["lina"], seg=96)
    V, F = [(0, 0, 580)], []
    for q in range(1, 17):
        for i in range(72):
            a, r = 2 * math.pi * i / 72, 803 * q / 16
            x, y = r * math.cos(a), r * math.sin(a)
            V.append((x, y, 580 + 2.4 * noise.noise(Vector((x, y, 0)) * .009) + 1.4 * noise.noise(Vector((x, y, 9)) * .022)))
    F = [[0, 1 + i, 1 + (i + 1) % 72] for i in range(72)] + [[1 + (q - 1) * 72 + i, 1 + q * 72 + i, 1 + q * 72 + (i + 1) % 72, 1 + (q - 1) * 72 + (i + 1) % 72] for q in range(1, 16) for i in range(72)]
    obj("woda", V, F, M["woda"])
    for a in (.6, 2.6, 4.7):                                             # uchwyty
        c, s = math.cos(a), math.sin(a)
        rura("uchwyt", krzywa([(1026 * c - 90 * -s, 1026 * s - 90 * c, 520), (1058 * c - 70 * -s, 1058 * s - 70 * c, 505), (1058 * c + 70 * -s, 1058 * s + 70 * c, 505), (1026 * c + 90 * -s, 1026 * s + 90 * c, 520)], 20), 9, M["lina"], seg=8)


def donica(M):
    """Donica betonowa 50 × 50 × 60 ze ścianką 30 mm, spód cofnięty, podłoże 60 mm poniżej krawędzi."""
    a, h, g = 250, 600, 30
    kw = lambda q, z: [(-q, -q, z), (q, -q, z), (q, q, z), (-q, q, z)]
    V = kw(a - 14, 0) + kw(a - 14, 12) + kw(a, 14) + kw(a, h) + kw(a - g, h) + kw(a - g, h - 70)
    F = [[3, 2, 1, 0]] + [[j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i] for j in range(5) for i in range(4)]
    faza(obj("donica", V, F, M["beton"], gladko=False), 4, 3)
    n = 14
    V = [(-220 + 440 * i / n, -220 + 440 * j / n, h - 62 + 9 * noise.noise(Vector((i, j, 0)) * .7)) for i in range(n + 1) for j in range(n + 1)]
    obj("podłoże", V, [[i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1] for i in range(n) for j in range(n)], M["kora"])


INFO = dict(nawierzchnia="Taras, gres 120 × 60 × 2 cm na wspornikach", pergola="Pergola bioklimatyczna 10,2 × 4,1 m, h 2,80", stol="Stół tarasowy 200 × 100", krzeslo="Krzesło tarasowe", kanapa="Kanapa tarasowa",
            fotel_taras="Fotel tarasowy", stolik_taras="Stolik tarasowy", krzeslo_tarasik="Fotel na tarasiku", stolik_tarasik="Stolik na tarasiku", skrzynia="Skrzynia-siedzisko na poduchy", grill="Grill gazowy", jacuzzi="Jacuzzi dmuchane Ø 2,0 m", donica="Donica 50 × 50 × 60")
MODELE = {f.__name__: f for f in (nawierzchnia, pergola, stol, krzeslo, kanapa, fotel_taras, stolik_taras, krzeslo_tarasik, stolik_tarasik, skrzynia, grill, jacuzzi, donica)}
if __name__ == "__main__":
    for n in [a for a in ARG if a in MODELE] or MODELE:
        M = nowa()
        MODELE[n](M)
        for o in bpy.context.scene.objects:
            o["w"], o["k"], o["info"] = "ogrod", 9, INFO[n]
        zapisz(n, "taras", (MODELE[n].__doc__ or "").strip())
