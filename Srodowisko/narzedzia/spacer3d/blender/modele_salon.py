# -*- coding: utf-8 -*-
"""Modele salonu 1.09 wg _build/S1/scena.json (układ i wymiary S1) i zatwierdzonych wizualizacji S1. Meble: początek układu w środku rzutu na posadzce;
zabudowy stałe i okna: układ budynku. Uruchomienie: blender -b --factory-startup -P modele_salon.py -- [nazwy] [--nadpisz]"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

D = json.loads((R / "_build/S1/scena.json").read_text("utf8"))
H, XE, YS, XW = D["H"], D["E"], D["S"], D["W"]


def sofa(M):
    s = D["sofa"]
    (ya, yb), gl, nogi, op, pl = s["y"], s["glebokosc"], s["nogi"], s["oparcie"][0], s["podlokietnik"]
    dl, x0 = yb - ya, -gl / 2
    y0, y1 = -dl / 2, dl / 2
    B = M["boucle"]
    yy = y0
    for i, m in enumerate(s["moduly"]):
        a, b = yy + 3, yy + m - 3
        for xx in (x0 + 90, x0 + gl - 100):
            for y in (a + 110, b - 110):
                walec(f"noga {i}", (xx, y), 24, 0, nogi + 12, M["czarny"], f=2)
        miekka(f"skrzynia {i}", (x0 + 6, a, nogi, x0 + gl - 6, b, 262), B, r=62, kopula=7, fald=2, ziarno=i)
        kon = b - (pl - 6 if i == len(s["moduly"]) - 1 else 0)
        miekka(f"siedzisko {i}", (x0 + 232, a + 2, 236, x0 + gl, kon, s["siedzisko"] - 14), B, r=88, kopula=20, fald=6, ziarno=10 + i, skala=.22, gest=34)
        miekka(f"oparcie {i}", (x0, a + 1, 215, x0 + 282, kon, op - 10), B, r=112, kopula=15, fald=6, ziarno=20 + i, skala=.2, gest=34)
        yy += m
    miekka("podłokietnik", (x0, y1 - pl, nogi, x0 + gl, y1, 590), B, r=98, kopula=12, fald=4, ziarno=31, gest=34)
    for k, (yc, m, kat, a, g) in enumerate(((y1 - pl - 300, "szalwia", 6, 480, 170), (y1 - pl - 640, "len", -9, 430, 150), (y0 + 420, "len", 12, 480, 170), (y0 + 760, "szalwia", -7, 400, 140))):
        p = poduszka(f"poduszka {k}", a, a, g, M[m], ziarno=k)
        ustaw(p, (x0 + 282 + 122, yc, s["siedzisko"] + a / 2 - 4), (0, 72, kat))
    # pled przerzucony przez siedzisko szezlonga: symulacja tkaniny
    kol = [o for o in bpy.context.scene.objects if o.name.startswith(("siedzisko 0", "skrzynia 0"))]
    n, w, l = 74, 620, 1120
    V = [(x0 + 330 + l * i / n, y0 + 470 + w * j / 34 + 18 * math.sin(i * .2), 470 + 3 * math.sin(i * .9 + j)) for i in range(n + 1) for j in range(35)]
    F = [[i * 35 + j, (i + 1) * 35 + j, (i + 1) * 35 + j + 1, i * 35 + j + 1] for i in range(n) for j in range(34)]
    p = obj("pled", V, F, M["pled"], uvs=[(w * j / 34 * MM / .274, l * i / n * MM / .274) for i in range(n + 1) for j in range(35)])
    for o in kol:
        c = o.modifiers.new("K", "COLLISION")
        o.collision.thickness_outer, o.collision.cloth_friction = .006, 25
    podl = pudlo("podłoga pomocnicza", (-2000, -3000, -50, 2000, 3000, 0), M["czarny"], r=0)
    podl.modifiers.new("K", "COLLISION")
    g = p.vertex_groups.new(name="przypiecie")                          # brzeg wsunięty przy oparciu trzyma pled na miejscu
    g.add(list(range(35 * 5)), 1.0, "REPLACE")
    c = p.modifiers.new("Tkanina", "CLOTH")
    c.settings.vertex_group_mass = "przypiecie"
    c.settings.quality, c.settings.mass, c.settings.bending_stiffness, c.settings.tension_stiffness = 7, .35, .6, 12
    c.collision_settings.use_self_collision, c.collision_settings.distance_min, c.collision_settings.self_distance_min = True, .005, .006
    sc = bpy.context.scene
    c.point_cache.frame_end = 55
    for f in range(1, 56):
        sc.frame_set(f)
    utrwal(p)
    bpy.data.objects.remove(podl)
    for o in kol:
        o.modifiers.clear()
    p.modifiers.new("Gr", "SOLIDIFY").thickness = .007
    z = p.modifiers.new("Gł", "SUBSURF")
    z.levels = z.render_levels = 1
    p.data.shade_smooth()


def puf(M):
    w, d, h = D["podnozek"]["wym"]
    for x in (-1, 1):
        for y in (-1, 1):
            walec("noga", (x * (w / 2 - 95), y * (d / 2 - 95)), 24, 0, 40, M["czarny"], f=2)
    miekka("skrzynia", (-w / 2 + 6, -d / 2 + 6, 25, w / 2 - 6, d / 2 - 6, 262), M["boucle"], r=62, kopula=7, fald=2, ziarno=3)
    miekka("siedzisko", (-w / 2, -d / 2, 236, w / 2, d / 2, h - 14), M["boucle"], r=88, kopula=20, fald=6, ziarno=5, skala=.22, gest=34)


def fotelik(M):
    """Mały fotel kubełkowy: ciągła skorupa oparcia i boków, siedzisko na wkład, cztery stożkowe nogi dębowe."""
    w, d, h = D["fotelik"]["wym"]
    n, prof, gr = 60, [], 95
    for i in range(16):                                               # przekrój ścianki: zaokrąglony prostokąt
        a = 2 * math.pi * i / 16
        s = lambda v: math.copysign(abs(v) ** .62, v)
        prof.append((s(math.cos(a)), s(math.sin(a))))
    V, F = [], []
    P = []
    for i in range(n + 1):
        t = -1.52 + 3.04 * i / n                                        # od lewego przodu przez tył do prawego przodu
        a = math.pi / 2 + min(1.25, max(-1.25, t)) * 1.18
        x, y = (w / 2 - gr / 2) * math.copysign(abs(math.cos(a)) ** .72, -math.cos(a)), (d / 2 - gr / 2) * math.copysign(abs(math.sin(a)) ** .72, math.sin(a))
        P.append((x, y - max(0, abs(t) - 1.25) * 640, t))
    for i, (x, y, t) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n, i + 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        l = math.hypot(tx, ty)
        nx, ny = ty / l, -tx / l
        k = min(1, max(0, (abs(t) - .42) / .55))
        k = k * k * (3 - 2 * k)
        gora = h * (1 - k) + 585 * k
        kon = max(0, (abs(t) - 1.38) / .14)
        gz = gr / 2 * math.sqrt(max(.03, 1 - kon ** 2 * .97))
        for u, v in prof:
            z = 165 + (gora - 165) * (v + 1) / 2
            od = (z - 165) / (h - 165) * 46 * (1 - k)                  # oparcie odchylone do tyłu
            V.append((x + nx * u * gz, y + ny * u * gz + od, z + (0 if abs(v) > .9 else 4 * noise.noise(Vector((x, y, z)) * .006))))
    m = len(prof)
    for i in range(n):
        F += [[i * m + a, (i + 1) * m + a, (i + 1) * m + (a + 1) % m, i * m + (a + 1) % m] for a in range(m)]
    F += [list(range(m)), [n * m + a for a in range(m)][::-1]]
    o = obj("skorupa", V, F, M["fotel"])
    norm_na_zewn(o)
    z = o.modifiers.new("Gł", "SUBSURF")
    z.levels = z.render_levels = 1
    miekka("siedzisko", (-w / 2 + gr - 12, -d / 2 + 6, 255, w / 2 - gr + 12, d / 2 - gr + 30, 425), M["fotel"], r=74, kopula=24, fald=6, ziarno=8, gest=30)
    miekka("spód", (-w / 2 + 40, -d / 2 + 30, 160, w / 2 - 40, d / 2 - 45, 262), M["fotel"], r=45, kopula=0, fald=1, ziarno=9)
    for x in (-1, 1):
        for y in (-1, 1):
            o = toczony("noga", [(0, 0), (10, 0), (11, 3), (18, 175), (0, 175)], M["dab_z"], seg=20)
            ustaw(o, (x * (w / 2 - 120), y * (d / 2 - 125), 0), (y * 7, -x * 7, 0))
            ustaw(o, (x * 20, -y * -18, 0))


def stolik(M):
    """Owalny stolik dębowy 115 × 65 × 38 na owalnej podstawie; blat z podcięciem od spodu."""
    sx, sy, h = D["stolik"]["wym"]
    V, F, U = [], [], []
    n = 128
    E = lambda q: elipsa(sx / 2 - q, sy / 2 - q, n, pot=2.25)
    prof = [(70, h - 40), (24, h - 40), (6, h - 27), (1.5, h - 22), (0, h - 17), (0, h - 5), (1.2, h - 1.6), (5, h)]
    for q, z in prof:
        V += [(*p, z) for p in E(q)]
    k = len(prof)
    for j in range(k - 1):
        F += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    F += [[(k - 1) * n + i for i in range(n)], [i for i in range(n)][::-1]]
    ostre(obj("blat", V, F, M["dab_y"]), 28)
    a, b = sx / 2 * .60, sy / 2 * .60
    V, F = [], []
    pr = [(4, 0), (0, 4), (0, h - 42), (3, h - 39)]
    for q, z in pr:
        V += [(*p, z) for p in elipsa(a - q, b - q, n, pot=2.25)]
    for j in range(len(pr) - 1):
        F += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
    F.append([i for i in range(n)][::-1])
    ostre(obj("podstawa", V, F, M["dab_z"]), 28)


def ksiazka(M, nazwa, w, l, g, okl):
    pudlo(f"{nazwa} papier", (-w / 2 + 4, -l / 2 + 4, 3, w / 2 - 1, l / 2 - 4, g - 3), M["papier"], r=.6)
    pudla(f"{nazwa} okładka", [(-w / 2, -l / 2, 0, w / 2 + 3, l / 2, 3), (-w / 2, -l / 2, g - 3, w / 2 + 3, l / 2, g), (-w / 2, -l / 2, 0, -w / 2 + 3, l / 2, g)], M[okl], r=1.1)


def ksiazki(M):
    ksiazka(M, "A", 240, 310, 30, "okl2")
    for o in list(bpy.context.scene.objects):
        ustaw(o, (0, 0, 0), (0, 0, 4))
    przed = set(bpy.context.scene.objects)
    ksiazka(M, "B", 205, 255, 24, "okl1")
    ustaw([o for o in bpy.context.scene.objects if o not in przed], (8, -6, 30), (0, 0, -9))


def wazon(M):
    """Wazon ceramiczny CC0 Poly Haven ceramic_vase_01, wysokość 260 mm."""
    bpy.ops.import_scene.gltf(filepath=str(PH / "ceramic_vase_01/ceramic_vase_01_1k.gltf"))
    L = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    P = [o.matrix_world @ Vector(v) for o in L for v in o.bound_box]
    a, b = [Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max)]
    s = .26 / (b.z - a.z)
    T = Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((a.x + b.x) / 2, (a.y + b.y) / 2, a.z)))
    for o in L:
        o.data.transform(T @ o.matrix_world)
        o.parent, o.matrix_world = None, Matrix()
        o.data.uv_layers[0].name = "UV0"
        for m in o.data.materials:
            m["zestaw"], m["wl"] = "", "uv"
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH":
            bpy.data.objects.remove(o)


def dywan(M):
    (x0, x1), (y0, y1), g = D["dywan"]["x"], D["dywan"]["y"], D["dywan"]["gr"]
    a, b = (x1 - x0) / 2, (y1 - y0) / 2
    nx, ny = 60, 90
    V, F = [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -a + 2 * a * i / nx, -b + 2 * b * j / ny
            e = min(a - abs(x), b - abs(y))
            z = g - 1 + 1.3 * noise.noise(Vector((x, y, 0)) * .004) - (7 if e < 1 else 0)
            fx, fy = 2.2 * noise.noise(Vector((y * .012, 1, i > nx / 2))) * (e < 40), 2.2 * noise.noise(Vector((x * .012, 9, j > ny / 2))) * (e < 40)
            V.append((x + fx, y + fy, z))
    F = [[i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1] for i in range(nx) for j in range(ny)]
    br = [i * (ny + 1) for i in range(nx + 1)] + [nx * (ny + 1) + j for j in range(1, ny + 1)] + [i * (ny + 1) + ny for i in range(nx - 1, -1, -1)] + [j for j in range(ny - 1, 0, -1)]
    n0 = len(V)
    V += [(V[i][0], V[i][1], 0) for i in br]
    F += [[br[k], n0 + k, n0 + (k + 1) % len(br), br[(k + 1) % len(br)]] for k in range(len(br))]
    obj("runo", V, F, M["dywan"])


def rtv(M):
    """Wisząca szafka RTV: korpus dąb, 2 fronty dąb i 2 z tkaniną akustyczną, szczelina chwytowa; początek układu: środek przy ścianie, posadzka."""
    r = D["rtv"]
    L, gl, n, h, ply, fu = r["y"][1] - r["y"][0], r["gl"], r["spod"], r["h"], r["plyta"], r["fuga"]
    y0, xr, m = -L / 2, -gl, L / r["moduly"]
    pudlo("blat", (xr, y0, h - ply, -4, -y0, h), M["dab_y"], r=1.2)
    pudla("korpus", [(xr + 22, y0, n, -r["tyl"], -y0, n + ply)] + [(xr + 22, min(-y0 - ply, max(y0, y0 + m * i - ply / 2)), n + ply, -r["tyl"], min(-y0, max(y0 + ply, y0 + m * i + ply / 2)), h - ply) for i in range(5)], M["dab_y"], r=.8)
    pudlo("cień chwytu", (xr + 24, y0 + ply, n + ply, xr + 60, -y0 - ply, h - ply), M["czarny"], r=0)
    zg = h - ply - r["pod_blatem"] - 6
    for i in range(4):
        a, b = y0 + i * m + fu / 2, y0 + (i + 1) * m - fu / 2
        if i in (1, 2):                                                 # ramka frontu z naciągniętą tkaniną
            pudlo(f"front akustyczny {i}", (xr, a, n + 2, xr + r["front"], b, zg), M["taupe"], r=3.5, seg=3)
        else:
            pudlo(f"front {i}", (xr, a, n + 2, xr + r["front"], b, zg), M["dab_y"], r=1.0)


def panel_tv(M):
    """Panel mineralny z podświetleniem S4 i telewizor 100″; początek układu: oś TV przy ścianie, posadzka."""
    p, t = D["panel"], D["tv"]
    os_, tw = t["os_y"], t["wym"]
    y0, y1, (z0, z1), g = p["y"][0] - os_, p["y"][1] - os_, p["z"], p["gl"]
    pudlo("panel mineralny", (-g, y0, z0, -g + 19, y1, z1), M["mineral"], r=1.5)
    pudlo("ruszt", (-g + 19, y0 + 55, z0 + 55, 0, y1 - 55, z1 - 55), M["czarny"], r=0)
    pudla("profil LED S4", [(-25, y0 + 60, z1 - 26, -13, y1 - 60, z1 - 18), (-25, y0 + 60, z0 + 18, -13, y1 - 60, z0 + 26)], M["led"], r=0)["swieci"] = 1
    b, h0 = tw[0] / 2, t["spod"]
    h1 = h0 + tw[1]
    pudlo("TV obudowa tylna", (-g - tw[2] + 34, -b + 90, h0 + 60, -g, b - 90, h1 - 90), M["czarny"], r=14, seg=3)
    pudla("TV ramka", [(-g - tw[2], -b, h0, -g - tw[2] + 34, -b + 5, h1), (-g - tw[2], b - 5, h0, -g - tw[2] + 34, b, h1), (-g - tw[2], -b, h1 - 5, -g - tw[2] + 34, b, h1), (-g - tw[2], -b, h0, -g - tw[2] + 34, b, h0 + 16)], M["kolumna"], r=1)
    pudlo("TV ekran", (-g - tw[2] + 3, -b + 5, h0 + 16, -g - tw[2] + 30, b - 5, h1 - 5), M["ekran"], r=0)
    pudlo("TV odbiornik IR", (-g - tw[2] - 1, -22, h0 + 4, -g - tw[2] + 2, 22, h0 + 12), M["ekran"], r=.5)


def kolumna(M):
    """Kolumna podłogowa 220 × 330 × 1000: skrzynia z promieniem R28, dwa głośniki niskotonowe, wysokotonowy, cokół na kolcach. Front w stronę −X."""
    w, d, h = D["kolumny"]["wym"]
    P = [(x * (d / 2 - 28) + 28 * math.cos(a), y * (w / 2 - 28 - 6) + 28 * math.sin(a)) for x, y, k in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in (math.pi / 2 * (k + j / 8) for j in range(9))]
    wielobok("skrzynia", P, 30, h, M["kolumna"], r=2.5)
    pudlo("cokół", (-d / 2, -w / 2, 12, d / 2, w / 2, 28), M["czarny"], r=4)
    for x in (-1, 1):
        for y in (-1, 1):
            toczony("kolec", [(0, 0), (3, 0), (9, 12), (9, 16), (0, 16)], M["stal"], (x * (d / 2 - 28), y * (w / 2 - 24)), 16)
    x = -d / 2
    for z, q in ((h - 330, 68), (h - 520, 68)):
        toczony("pierścień", [(q + 12, x), (q + 12, x - 3), (q + 9, x - 5), (q + 2, x - 4), (q, x)], M["czarny"], (0, z), 56, "x")
        toczony("zawieszenie", [(q + 1, x - 1), (q - 5, x - 5), (q - 11, x - 1)], M["guma"], (0, z), 56, "x")
        toczony("membrana", [(q - 11, x - 1), (q * .62, x + 14), (22, x + 27), (21, x + 27), (16, x + 21), (0, x + 18)], M["membrana"], (0, z), 56, "x")
    toczony("falowód", [(52, x), (52, x - 3), (48, x - 4), (30, x + 4), (14, x + 10)], M["czarny"], (0, h - 140), 48, "x")
    toczony("kopułka", [(14, x + 10), (13, x + 5), (8, x + 1), (0, x - 1)], M["stal"], (0, h - 140), 32, "x")


def fikus(M):
    """Fikus sprężysty 1,8 m w matowej donicy Ø 460 × 420: trzy pędy, liście 18–28 cm z nerwem głównym, młode liście jaśniejsze i węższe."""
    rnd = random.Random(23)
    R0, h = D["fikus"]["donica"][0] / 2, D["fikus"]["donica"][1]
    toczony("donica", [(0, 0), (R0 - 34, 0), (R0 - 26, 6), (R0 - 4, h * .55), (R0, h - 12), (R0 - 2, h - 2), (R0 - 9, h), (R0 - 18, h - 4), (R0 - 20, h - 60)], M["ceramika"], seg=72)
    V, F = [(0, 0, h - 52)], []
    for k in range(1, 9):
        for i in range(40):
            a, r = 2 * math.pi * i / 40, (R0 - 19) * k / 8
            V.append((r * math.cos(a), r * math.sin(a), h - 52 + 7 * noise.noise(Vector((r * math.cos(a), r * math.sin(a), 0)) * .03)))
    F = [[0, 1 + i, 1 + (i + 1) % 40] for i in range(40)] + [[1 + (k - 1) * 40 + i, 1 + k * 40 + i, 1 + k * 40 + (i + 1) % 40, 1 + (k - 1) * 40 + (i + 1) % 40] for k in range(1, 8) for i in range(40)]
    obj("podłoże", V, F, M["ziemia"])
    LV, LF, LU = [], [], []

    def lisc(p, kier, dl, sz, zw):
        """Liść: 12 × 6 pól, złożony wzdłuż nerwu i wygięty w dół."""
        t = Vector(kier).normalized()
        b = t.cross(Vector((0, 0, 1))).normalized()
        n = b.cross(t).normalized()
        o, q = len(LV), Vector(p)
        nt, ns = 12, 6
        fa = rnd.uniform(0, 6)
        for i in range(nt + 1):
            v = i / nt
            q2 = q + t * dl * v
            q2 = q2 - Vector((0, 0, 1)) * dl * zw * v * v
            hw = sz / 2 * (math.sin(math.pi * min(1, v * .97 + .03) ** .82) ** .72 if v < 1 else 0)
            for j in range(ns + 1):
                s = j / ns * 2 - 1
                LV.append(tuple(q2 + b * s * hw + n * (abs(s) * hw * .28 + math.sin(v * 9 + fa) * abs(s) * 3)))
                LU.append((.5 + s * .5 * (hw / (sz / 2) * .5 + .5), v))
        LF.extend([o + i * (ns + 1) + j, o + i * (ns + 1) + j + 1, o + (i + 1) * (ns + 1) + j + 1, o + (i + 1) * (ns + 1) + j] for i in range(nt) for j in range(ns))
    for k in range(3):
        a = k * 2.1 + .4
        g = 1800 - h - rnd.uniform(0, 260) * (k > 0)
        P = [Vector((38 * math.cos(a), 38 * math.sin(a), h - 60)) + Vector((math.cos(a + t * .5) * 150 * t ** 1.4, math.sin(a + t * .5) * 150 * t ** 1.4, g * .93 * t)) for t in np.linspace(0, 1, 16)]
        rura(f"pęd {k}", P, 8.5, M["lodyga"], seg=8)
        nl = 19 - k * 2
        for j in range(nl):
            t = .16 + .84 * j / (nl - 1)
            i = min(14, int(t * 15))
            p = P[i].lerp(P[i + 1], t * 15 - i)
            f = a + j * 2.399 + rnd.uniform(-.3, .3)
            el = .25 + .85 * t ** 2 + rnd.uniform(-.15, .15)
            kier = Vector((math.cos(f) * math.cos(el), math.sin(f) * math.cos(el), math.sin(el)))
            og = p + kier * 45
            rura(f"ogonek {k}.{j}", [p, p + kier * 20, og], 2.6, M["lodyga"], seg=5)
            dl = (235 - 90 * t ** 3) * rnd.uniform(.88, 1.12)
            lisc(og, kier, dl, dl * rnd.uniform(.46, .54), .42 - .25 * t)
        toczony(f"pąk {k}", [(0, 0), (6, 4), (5, 40), (0, 95)], M["lodyga"], seg=8).data.transform(Matrix.Translation(P[-1] * MM))
    o = obj("liście", LV, LF, M["lisc_f"], uvs=LU)
    og = [q for q in bpy.context.scene.objects if q.name.startswith("ogonek")]
    scal(og, "ogonki")


def scal(L, nazwa):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    bpy.ops.object.join()
    L[0].name = nazwa


def kominek(M):
    """Kominek narożny v3: ława ze spieku nad wnęką z LED S5, wkład 75 × 57 z szybą od południa i zachodu, wnęka na drewno, półka dębowa. Układ budynku."""
    k = D["kominek"]
    x0, y0, x1, y1 = k["zabudowa"]
    a0, b0, a1, b1 = k["wklad"]["rect"]
    z0, z1 = k["wklad"]["z"]
    wz, wg = k["wneka"]["z"][1], k["wneka"]["gl"]
    dr, sc, pk = k["drewno"]["rect"], k["schowek"]["rect"], k["polka"]
    S = M["spiek"]
    f = 1.5
    pudlo("ława", (x0, y0, wz, x1, y1, z0), S, r=1.5)
    pudlo("cokół wnęki", (x0 + wg, y0 + wg, 0, x1, y1, wz), S, r=0)
    pudlo("okap", (x0, y0, z1, x1, y1, H - 1), M["tynkw"], r=1.5)
    pudla("słupki", [(a1, y0, z0, dr[0], b1, z1), (dr[2], y0, z0, x1, y1, z1)], S, r=1.2)
    pudla("wnętrze wnęki na drewno", [(dr[0], dr[3], z0, dr[2], y1, z1), (dr[0], y0 + 2, z0 - 1, dr[2], dr[3], z0 + 1), (dr[0], y0 + 2, z1 - 1, dr[2], dr[3], z1 + 1)], M["stalcz"], r=0)
    pudla("tył wkładu", [(a0, b1, z0, a1, y1, z1)], S, r=0)
    pudla("LED S5", [(x0 + 24, y0 + 18, wz - 8, x1 - 20, y0 + 30, wz - 1), (x0 + 18, y0 + 30, wz - 8, x0 + 30, y1 - 10, wz - 1)], M["led"], r=0)["swieci"] = 1
    # wkład: ramy, komora z szamotu z podziałem na płyty, ruszt, deflektor, szyby
    pudla("rama wkładu", [(a0, b0, z0, a1, b0 + 26, z0 + 38), (a0, b0 + 26, z0, a0 + 26, b1, z0 + 38), (a0, b0, z1 - 52, a1, b0 + 26, z1), (a0, b0 + 26, z1 - 52, a0 + 26, b1, z1),
                          (a1 - 26, b0, z0 + 38, a1, b0 + 26, z1 - 52), (a0, b1 - 26, z0 + 38, a0 + 26, b1, z1 - 52)], M["stalcz"], r=1.5)
    pl = []
    for i in range(3):
        w = (a1 - 36 - a0 - 40) / 3
        pl.append((a0 + 40 + i * w + 1.5, b1 - 40, z0 + 40, a0 + 40 + (i + 1) * w - 1.5, b1 - 4, z1 - 60))
    for i in range(2):
        w = (b1 - 40 - b0 - 36) / 2
        pl.append((a1 - 36, b0 + 36 + i * w + 1.5, z0 + 40, a1 - 4, b0 + 36 + (i + 1) * w - 1.5, z1 - 60))
    pudla("szamot", pl + [(a0 + 34, b0 + 34, z0 + 20, a1 - 4, b1 - 4, z0 + 40)], M["szamot"], r=3)
    pudla("deflektor", [(a0 + 60, b0 + 120, z1 - 130, a1 - 36, b1 - 40, z1 - 108)], M["szamot"], r=4)
    pudla("ruszt żeliwny", [(a0 + 250 + i * 26, b0 + 180, z0 + 40, a0 + 262 + i * 26, b1 - 160, z0 + 48) for i in range(10)], M["stalcz"], r=2)
    pudlo("szyba południowa", (a0 + 5, b0 + 8, z0 + 34, a1 - 22, b0 + 12, z1 - 48), M["szyba"], r=0)
    pudlo("szyba zachodnia", (a0 + 5, b0 + 12, z0 + 34, a0 + 9, b1 - 22, z1 - 48), M["szyba"], r=0)
    pudlo("uchwyt", (a1 - 60, b0 - 26, z0 + 14, a1 - 40, b0 - 14, z0 + 150), M["stal"], r=3)
    pudla("mocowania uchwytu", [(a1 - 55, b0 - 16, z0 + 24, a1 - 45, b0 + 2, z0 + 34), (a1 - 55, b0 - 16, z0 + 130, a1 - 45, b0 + 2, z0 + 140)], M["stal"], r=1)
    rnd = random.Random(4)

    def polano(nazwa, r, dl, pocz, kat, pol=False):
        n, m = 20, 9
        V, F = [], []
        g = rnd.uniform(0, 99)
        for i in range(m + 1):
            for j in range(n):
                a = 2 * math.pi * j / n
                q = r * (1 + .10 * noise.noise(Vector((math.cos(a) * 1.3, math.sin(a) * 1.3, i * .25 + g))) + .035 * noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, i * .5 + g))))
                y, z = q * math.cos(a), q * math.sin(a)
                if pol:
                    z = min(z, r * .12)                                  # polano łupane
                V.append((-dl / 2 + dl * i / m, y, z))
        F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m) for j in range(n)]
        o = obj(nazwa, V, F, M["pien"])
        norm_na_zewn(o)
        ostre(o, 50)
        c = obj(nazwa + " czoła", V, [[j for j in range(n)], [m * n + j for j in range(n)][::-1]], M["dab_z"], gladko=False)
        norm_na_zewn(c)
        ustaw([o, c], pocz, kat)
    cx, cy = (a0 + a1) / 2, (b0 + b1) / 2 + 20
    polano("polano A", 48, 400, (cx - 10, cy - 60, z0 + 92), (0, 0, 6))
    polano("polano B", 44, 380, (cx + 10, cy + 60, z0 + 90), (0, 0, -9))
    polano("polano C", 40, 360, (cx, cy, z0 + 168), (0, 5, 24), True)
    x, z, nr = dr[0] + 12, z0 + 3, 0
    for w, r in enumerate((62, 58, 60, 52, 46)):                           # sztapel w 5 warstwach
        n = int((dr[2] - dr[0] - 20) / (2 * r + 3))
        od = (dr[2] - dr[0] - n * (2 * r + 3)) / 2
        for i in range(n):
            q = r * rnd.uniform(.88, .99)
            polano(f"sztapel {w}.{i}", q, 300 * rnd.uniform(.9, 1), (dr[0] + od + (i + .5) * (2 * r + 3), y0 + 185 + rnd.uniform(-9, 9), z + r), (rnd.uniform(0, 360) if w % 2 else 0, 0, 90), w % 2 == 1)
        z += 2 * r * .93
        if z + 90 > z1:
            break
    pudlo("półka", (x0, y0 - pk["wysuniecie"], pk["z"][0], x1 - 1, y0 + 4, pk["z"][1]), M["dab_x"], r=1.5)
    pudla("schowek", [(sc[0], y0 - 1.5, wz + 22, sc[2], y0 + 10, z0 - 26)], S, r=1)
    L = [o for o in bpy.context.scene.objects if o.name.startswith("sztapel")]
    scal([o for o in L if "czoła" not in o.name], "sztapel drewna")
    scal([o for o in bpy.context.scene.objects if o.name.startswith("sztapel") and "czoła" in o.name], "sztapel czoła")


def zaslona(nazwa, a, b, yc, m_, zi, H=H, zd=12):
    """Zasłona odsunięta na bok: podwójna fałda przypięta u góry, rozluźniona ku dołowi."""
    nf = round((b - a) / 74)
    n, m = nf * 14, 34
    V, F, U = [], [], []
    for j in range(m + 1):
        v = j / m                                                      # 0 u góry
        hz = H - 16 - (H - 16 - zd) * v
        for i in range(n + 1):
            u = i / n
            f = u * nf * 2 * math.pi + .5 * math.sin(u * 9 + zi) * v
            amp = (34 + 10 * v) * (1 + .22 * noise.noise(Vector((u * nf * .5, v * 1.4, zi * 5))))
            x = a + (b - a) * u + 16 * math.sin(2 * f) * (.75 + .25 * v) + 9 * v * noise.noise(Vector((u * 4, v * 2, zi * 9)))
            V.append((x, yc + amp * math.sin(f) + 8 * v * noise.noise(Vector((u * 3, v * 1.1, zi * 3))), hz))
            U.append((u * nf * .19 / .271, (H - hz) * MM / .271))
    F = [[j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1] for j in range(m) for i in range(n)]
    return obj(nazwa, V, F, m_, uvs=U)


def karnisz(M):
    """Maskownica karnisza z LED S3, szyna i dwie zasłony odsunięte na boki: podwójna fałda przypięta u góry, rozluźniona ku dołowi. Układ budynku."""
    k = D["karnisz"]
    x0, y0, x1, y1 = k["rect"]
    zk, z = k["z"][0], k["zaslona"]
    pudlo("maskownica", (x0 + 1, y1 - 16, zk, x1 - 1, y1, H - 1), M["biel"], r=1)
    pudlo("szyna", (x0 + 30, y0 + 52, H - 14, x1 - 30, y0 + 68, H - 1), M["biel"], r=1)
    pudlo("profil LED S3", (x0 + 30, y1 - 34, zk + 24, x1 - 30, y1 - 16, zk + 32), M["led"], r=0)["swieci"] = 1
    for nazwa, a, b, zi in (("zasłona zachodnia", z["od"], z["od"] + z["pakiet_l"], 1), ("zasłona wschodnia", z["do"] - z["pakiet_p"], z["do"], 2)):
        zaslona(nazwa, a, b, y0 + 60, M["zaslona"], zi)


def obrazy(M):
    """Trzy grafiki 520 × 680 nad sofą w ramach dębowych, passe-partout ze ścięciem; motyw poglądowy jak w wizualizacjach S1. Układ budynku."""
    for k, yc in enumerate((-14420, -15040, -15660)):
        x, a, b, z0, z1, g = XW, yc - 260, yc + 260, 1300, 1980, 12
        for nazwa, P, m in (("ramiak pion", [(x, a, z0, x + 26, a + g, z1), (x, b - g, z0, x + 26, b, z1)], "dab_z"), ("ramiak poziom", [(x, a + g, z0, x + 26, b - g, z0 + g), (x, a + g, z1 - g, x + 26, b - g, z1)], "dab_y")):
            pudla(f"{nazwa} {k}", P, M[m], r=.8)
        q, w = (yc - 165, yc + 165, 1420, 1860), 4
        L = lambda d, X: [(X, q[0] - d, q[2] - d), (X, q[1] + d, q[2] - d), (X, q[1] + d, q[3] + d), (X, q[0] - d, q[3] + d)]
        Z = [(x + 15, a + g, z0 + g), (x + 15, b - g, z0 + g), (x + 15, b - g, z1 - g), (x + 15, a + g, z1 - g)]
        obj(f"passe-partout {k}", Z + L(3, x + 15) + L(0, x + 12), [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i] for i in range(4)], M["passe"], gladko=False)
        u = k / 3
        obj(f"grafika {k}", L(0, x + 12), [[0, 1, 2, 3]], M["druki"], gladko=False, uvs=[(u + 1 / 3, 0), (u, 0), (u, 1), (u + 1 / 3, 1)][::1])


MODELE = {f.__name__: f for f in (sofa, puf, fotelik, stolik, ksiazki, wazon, dywan, rtv, panel_tv, kolumna, fikus, kominek, karnisz, obrazy)}
if __name__ == "__main__":
    for n in [a for a in ARG if a in MODELE] or MODELE:
        M = nowa()
        MODELE[n](M)
        zapisz(n, "salon", (MODELE[n].__doc__ or "").strip())
