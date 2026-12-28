# -*- coding: utf-8 -*-
"""Stolarka całego domu poza pilotażem: okna, drzwi wejściowe Dz1, brama DG1, okna dachowe, 12 kompletów drzwi wewnętrznych.
Otwory, podziały i zawiasy: siatki IFC (dom.json) i 01_Baza_Domu/budynek.yaml. Profile, okucia i pochwyty: ZAŁOŻENIE (PB nie podaje modeli)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modele_elewacja import *  # noqa: E402,F403
from modele_elewacja import rama, scalone, J, DV  # noqa: E402

OBROT = {"S": 0, "E": 90, "N": 180, "W": -90}


def bb(pocz, mat_=None, dyn=None):
    L = [DV[e["v"][0]:sum(e["v"])] for e in J["el"] if e["n"].startswith(pocz) and (mat_ is None or e["m"] == mat_) and (dyn is None or bool(e.get("dyn")) == dyn)]
    v = np.concatenate(L) * 1000
    return v.min(0), v.max(0)


def nazwa(pocz):
    return next(e["n"] for e in J["el"] if e["n"].startswith(pocz))


def grupuj():
    """Łączy bryły o wspólnym opisie, skrzydle i materiale."""
    G = {}
    for o in list(bpy.context.scene.objects):
        utrwal(o)
        G.setdefault((o["info"], o.get("dyn", ""), o["k"], o.data.materials[0].name), []).append(o)
    for (i, d, k, m), L in G.items():
        scalone(L, f"{i.split(' ')[0]} {'skrzydło ' if d else ''}{m}")


def uszczelki(nz, I, yc, M):
    c = sum(I, Vector((0, 0))) / 4
    W = [p + (c - p).normalized() * 9 for p in I]
    for d0, d1 in ((yc - 14, yc - 8), (yc + 8, yc + 14)):
        V = [(p.x, y, p.y) for y in (d0, d1) for q in (I, W) for p in q]
        F = []
        for k in range(4):
            j = (k + 1) % 4
            F += [[k, j, 4 + j, 4 + k], [8 + k, 12 + k, 12 + j, 8 + j], [4 + k, 4 + j, 12 + j, 12 + k]]
        norm_na_zewn(obj(f"{nz} uszczelka", V, F, M["guma"], gladko=False))


def klamka_okna(x, z, M):
    """Klamka od strony pokoju (y dodatnie), w dół."""
    pudlo("rozeta", (x - 14, 46, z - 34, x + 14, 54, z + 34), M["pvd"], r=3)
    rura("klamka", [(x, 50, z), (x, 88, z), (x, 92, z - 8), (x, 92, z - 118)], 8, M["pvd"], seg=12)


def okno(poc, strona, M, piony=(), slemie=None, ruchome=(), kond=0, prog=0, wymiar=None, mleko=0):
    """Okno w układzie lokalnym: x wzdłuż ściany, −y na zewnątrz, y = 0 w osi szyby; potem obrót na stronę świata.
    piony: podziały (ułamki szerokości), slemie: rzędna rygla [mm], ruchome: (pole, strona klamki −1/1); prog: 1 = okno do podłogi."""
    a, b = bb(poc, "#b78b5c") if wymiar is None else wymiar
    g = [q.mean() for q in np.array(bb(poc, "szklo")).T]
    os_x = strona in "SN"
    sz, z0, z1 = (b - a)[0 if os_x else 1], a[2], b[2]
    przed = set(bpy.context.scene.objects)
    x0, x1 = -sz / 2, sz / 2
    rama(f"{poc} ościeżnica", [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], 44, -40, 40, M, 1, r=2)
    X = [x0 + 30, *[x0 + sz * p for p in piony], x1 - 30]
    Z = [z0 + 30, *([slemie] if slemie else []), z1 - 30]
    pole = 0
    for i, (p, q) in enumerate(zip(X[:-1], X[1:])):
        for j, (r, s) in enumerate(zip(Z[:-1], Z[1:])):
            p1, q1 = p + (3 if i else 0), q - (3 if i < len(X) - 2 else 0)
            r1, s1 = r + (3 if j else 0), s - (3 if j < len(Z) - 2 else 0)
            _, I = rama(f"{poc} skrzydło", [(p1, r1), (q1, r1), (q1, s1), (p1, s1)], 60, -30, 46, M, 1, r=4)
            uszczelki(poc, I, 0, M)
            if mleko:                                                       # pole matowe w szybie, od dołu do rzędnej mleko
                pudlo(f"{poc} szkło mleczne", (min(v.x for v in I), -3, min(v.y for v in I), max(v.x for v in I), 3, mleko), M["mleczne"], r=0)
            for f, st in ruchome:
                if f == pole:
                    klamka_okna(q1 - 32 if st > 0 else p1 + 32, r1 + min(1050, (s1 - r1) / 2) if prog else (r1 + s1) / 2, M)
            pole += 1
    if prog:
        pudlo(f"{poc} próg", (x0, -52, -8, x1, 30, 20), M["ral"], r=4)
        pudlo(f"{poc} listwa progu", (x0, -238, -14, x1, -50, -6), M["blacha"], r=1)
    else:
        d = 330 if kond else 262
        o = wielobok(f"{poc} parapet zewnętrzny", [(-38, z0 + 4), (-d, z0 - 14), (-d, z0 - 40), (-d + 2, z0 - 40), (-d + 2, z0 - 16), (-38, z0 + 1)], x0 + 2, x1 - 2, M["blacha"], r=0, os="x")
    L = list(set(bpy.context.scene.objects) - przed)
    c = ((a + b) / 2)
    ustaw(L, (c[0], g[1], 0) if os_x else (g[0], c[1], 0), (0, 0, OBROT[strona]))
    for o in L:
        o["info"], o["k"], o["w"] = nazwa(poc), kond, "stolarka"


def okna2(M):
    """Okna elewacji N, E, W i poddasza: ościeżnica 70, skrzydło 76, uszczelki, klamki od środka, parapety i progi z blachy. Podziały wg budynek.yaml; strona klamek: ZAŁOŻENIE."""
    okno("O1 ", "W", M)
    okno("O2 ", "W", M, piony=[.5], ruchome=[(0, 1), (1, -1)])
    okno("O3-1.03", "N", M, prog=1, mleko=1600)                              # decyzja inwestora 28.12.2026 (P-321), wysokość jak O3-1.05
    okno("O4-1.04", "N", M, prog=1, ruchome=[(0, 1)])
    okno("O3-1.04", "E", M, prog=1, ruchome=[(0, 1)])
    okno("O3-1.05", "E", M, prog=1, ruchome=[(0, 1)], mleko=1600)            # budynek.yaml: mleczne do +1,60 (WK-E5-42)
    okno("O8-1.06", "E", M, prog=1)
    okno("O11 ", "N", M, ruchome=[(0, 1)])
    for n, s in (("O8-2.02", "W"), ("O8-2.01", "W"), ("O8-2.04", "E"), ("O8-2.05", "E")):
        okno(n, s, M, slemie=4130, ruchome=[(1, 1)], kond=1)
    grupuj()


def pochwyt(x, z0, z1, y0, s, M):
    """Pochwyt okrągły Ø 30 na dwóch wspornikach."""
    rura("pochwyt", [(x, y0 + s * 62, z0), (x, y0 + s * 62, z1)], 15, M["pvd"], seg=20)
    for z in (z0 + 150, z1 - 150):
        rura("wspornik", [(x, y0, z), (x, y0 + s * 56, z)], 9, M["pvd"], seg=12)


def dz1(M):
    """Dz1 103 z doświetlem 80 (PB: drewnopodobne): skrzydło gładkie, usłojenie pionowe, pochwyt 1200 (ZAŁOŻENIE), klamka od środka, próg."""
    a, b = bb("Dz1", "#b78b5c", False)
    s0, s1 = bb("Dz1", None, True)
    yc, H = -4700, b[2]
    n = nazwa("Dz1")
    rama("Dz1 ościeżnica", [(a[0], 0), (b[0], 0), (b[0], H), (a[0], H)], 58, yc - 40, yc + 40, M, 1, r=2)
    sl = s0[0]                                                              # słupek między doświetlem a skrzydłem
    pudlo("Dz1 słupek", (sl - 62, yc - 40, 20, sl - 3, yc + 40, H - 50), M["st_z"], r=2)
    _, I = rama("Dz1 doświetle", [(a[0] + 50, 30), (sl - 56, 30), (sl - 56, H - 50), (a[0] + 50, H - 50)], 34, yc - 30, yc + 30, M, 1, r=3)
    przed = set(bpy.context.scene.objects)
    uszczelki("Dz1", I, 0, M)
    ustaw(list(set(bpy.context.scene.objects) - przed), (0, yc, 0))
    pudlo("Dz1 próg", (a[0], yc - 42, -8, b[0], yc + 52, 18), M["ral"], r=4)
    for o in bpy.context.scene.objects:
        o["info"], o["k"], o["w"] = n, 0, "stolarka"
    przed = set(bpy.context.scene.objects)
    x0, x1 = s0[0], s1[0]
    pudlo("Dz1 skrzydło", (x0, yc - 38, 22, x1, yc + 40, H - 44), M["st_z"], r=3)
    pochwyt(x0 + 75, 500, 1700, yc + 40, 1, M)
    pudlo("Dz1 szyld", (x0 + 40, yc - 45, 930, x0 + 78, yc - 38, 1150), M["pvd"], r=3)
    rura("Dz1 klamka", [(x0 + 59, yc - 42, 1050), (x0 + 59, yc - 86, 1050), (x0 + 67, yc - 90, 1050), (x0 + 185, yc - 90, 1050)], 9, M["pvd"], seg=14)
    toczony("Dz1 wkładka", [(0, 0), (15, 0), (15, 9), (13, 11), (0, 11)], M["pvd"], (0, 0), 24)
    ustaw(bpy.context.scene.objects["Dz1 wkładka"], (x0 + 75, yc + 40, 400), (-90, 0, 0))
    for o in set(bpy.context.scene.objects) - przed:
        o["info"], o["k"], o["w"], o["dyn"] = n, 0, "stolarka", n
    grupuj()


def brama(M):
    """DG1 brama segmentowa 550 × 230 drewnopodobna (PB E5): cztery panele z poziomym usłojeniem, fuga 6 mm, uszczelki; od środka biały panel, zawiasy, prowadnice i wał (układ typowy: ZAŁOŻENIE)."""
    a, b = bb("DG1", "#383e42")
    n, h = nazwa("DG1"), (b[2] - a[2] - 20) / 4
    Z = [20 + h * i for i in range(5)]
    x0, x1, y = a[0], b[0], b[1]
    for i in range(4):
        pudlo("DG1 panel", (x0, y - 22, Z[i] + 5, x1, y, Z[i + 1] - 5), M["st_x"], r=5)
        pudlo("DG1 rdzeń", (x0 + 2, y - 40, Z[i] + 1, x1 - 2, y - 21, Z[i + 1] - 1), M["bialy"], r=2)
        pudlo("DG1 fuga", (x0 + 1, y - 24, Z[i] - 6, x1 - 1, y - 9, Z[i] + 6), M["guma"], r=0) if i else None
    pudlo("DG1 uszczelka dolna", (x0, y - 34, 0, x1, y - 6, 24), M["guma"], r=4)
    for i in range(1, 4):
        pudla("DG1 zawias", [(x - 22, y - 46, Z[i] - 45, x + 22, y - 39, Z[i] + 45) for x in np.linspace(x0 + 160, x1 - 160, 5)], M["stal"], r=1)
    for o in bpy.context.scene.objects:
        o["dyn"] = n
    przed = set(bpy.context.scene.objects)
    for x, s in ((x0 - 2, 1), (x1 + 2, -1)):                                # prowadnice pionowe i poziome po stronie garażu
        P = [(x, y - 78, 0), (x, y - 78, 2170)] + [(x, y - 78 - 230 * math.sin(t), 2170 + 230 * (1 - math.cos(t))) for t in np.linspace(.25, 1.32, 5)] + [(x, y - 330, 2400), (x, -2900, 2400)]
        rura("DG1 prowadnica", P, 0, M["stal"], prof=[(-24, -14), (24, -14), (24, 14), (20, 14), (20, -10), (-20, -10), (-20, 14), (-24, 14)])
    rura("DG1 wał sprężyn", [(x0 + 40, y - 150, 2520), (x1 - 40, y - 150, 2520)], 14, M["stal"], seg=14)
    for x in (x0 + 900, x1 - 1700):
        rura("DG1 sprężyna", [(x, y - 150, 2520), (x + 800, y - 150, 2520)], 34, M["stalcz"], seg=16)
    pudla("DG1 uszczelka boczna", [(x0 - 26, y - 6, 0, x0 + 8, y + 2, b[2]), (x1 - 8, y - 6, 0, x1 + 26, y + 2, b[2]), (x0 - 26, y - 6, b[2] - 10, x1 + 26, y + 2, b[2] + 16)], M["guma"], r=1)
    for o in bpy.context.scene.objects:
        o["info"], o["k"], o["w"] = n, 0, "stolarka"
    grupuj()


def dachowe(M):
    """Okna dachowe 80 × 160: kołnierz z blachy, ościeżnica i skrzydło RAL 7024 od zewnątrz, białe od środka, uchwyt u góry skrzydła. Bez O10c (decyzja P-110, P-219)."""
    for poc in ("O10a", "O10b", "O10d"):
        a, b = bb(poc, "#383e42")
        c = np.array(bb(poc, "szklo")).mean(0)
        przed = set(bpy.context.scene.objects)
        dl = max(b[0] - a[0], b[1] - a[1]) / math.cos(math.radians(30)) / 2
        sr = min(b[0] - a[0], b[1] - a[1]) / 2
        r4 = lambda x, y, g: [(-x, -y, 0, x, -y + g, 0), (-x, y - g, 0, x, y, 0), (-x, -y + g, 0, -x + g, y - g, 0), (x - g, -y + g, 0, x, y - g, 0)]
        w = lambda L, z0, z1: [(p[0], p[1], z0, p[3], p[4], z1) for p in L]
        pudla(f"{poc} kołnierz", w(r4(sr + 85, dl + 95, 98), 1, 9), M["blacha"], r=2)
        pudla(f"{poc} ościeżnica", w(r4(sr, dl, 40), 0, 34), M["ral"], r=2)
        pudla(f"{poc} skrzydło", w(r4(sr - 24, dl - 24, 62), 28, 48), M["ral"], r=3)
        pudla(f"{poc} ościeże", w(r4(sr, dl, 38), -110, 0), M["biel"], r=1)
        pudla(f"{poc} skrzydło od środka", w(r4(sr - 38, dl - 38, 48), -34, -13), M["biel"], r=3)
        pudla(f"{poc} uszczelka", w(r4(sr - 85, dl - 85, 7), 12, 30), M["guma"], r=0)
        rura(f"{poc} uchwyt", [(-sr + 160, dl - 66, -36), (-sr + 160, dl - 66, -56), (sr - 160, dl - 66, -56), (sr - 160, dl - 66, -36)], 7, M["pvd"], seg=10)
        L = list(set(bpy.context.scene.objects) - przed)
        ustaw(L, c, (30, 0, 180) if poc != "O10d" else (30, 0, 90))           # lokalne +y: w górę połaci DN (na płd.) i DE (na zach.)
        for o in L:
            o["info"], o["k"], o["w"] = nazwa(poc), 2, "stolarka"
    grupuj()


def drzwi(M):
    """12 kompletów 80 × 205 jak w zatwierdzonym holu 1.02: kaszmir mat D5CCC0, opaska 52 + 38 / 14 mm, skrzydło 40 zlicowane ze stroną otwierania, szczelina 3 mm, klamka ze stali szczotkowanej, przylga i próg opadający. Zawiasy kryte. Blokady WC w 1.05, 1.08 i 2.03."""
    for e in J["el"]:
        if not (e["n"].startswith("D-") and e.get("dyn") and e["m"] == "#f3efe9"):
            continue
        n, k, n0 = e["n"], e["k"], e["n"].split(" ")[0]
        a, b = bb(n0 + " ", "#f3efe9", False)
        s0, s1 = bb(n0 + " ", "#f3efe9", True)
        h = 0 if b[0] - a[0] > b[1] - a[1] else 1                             # oś wzdłuż ściany
        u0, u1, v0, v1 = a[h], b[h], a[1 - h], b[1 - h]
        zb = s0[2] - 5 if k else 0
        zh = b[2] - 38
        lv = 1 if (s0[1 - h] + s1[1 - h]) / 2 > (v0 + v1) / 2 else -1          # strona skrzydła
        lic = v1 if lv > 0 else v0
        zaw = e["dyn"]["o"][h] * 1000
        dz = 1 if zaw < (u0 + u1) / 2 else -1                                # klamka po przeciwnej stronie
        B = lambda uu, vv, zz: (uu[0], min(vv), zz[0], uu[1], max(vv), zz[1]) if h == 0 else (min(vv), uu[0], zz[0], max(vv), uu[1], zz[1])
        T = lambda u, v, z: (u, v, z) if h == 0 else (v, u, z)
        przed = set(bpy.context.scene.objects)
        g = 40
        pudla("ościeżnica", [B((u0, u0 + g), (v0, v1), (zb, zh)), B((u1 - g, u1), (v0, v1), (zb, zh)), B((u0, u1), (v0, v1), (zh, b[2]))], M["kaszmir"], r=.5)
        for v, s in ((v0, -1), (v1, 1)):
            pudla("opaska", [B((u0 - 40, u0 + g - 1), (v, v + s * 12), (zb, zh)), B((u1 - g + 1, u1 + 40), (v, v + s * 12), (zb, zh)), B((u0 - 40, u1 + 40), (v, v + s * 12), (zh, zh + 88))], M["kaszmir"], r=1.5)
        w = lic - lv * 43
        pudla("przylga", [B((u0 + g, u0 + g + 14), (w, w - lv * 14), (zb, zh)), B((u1 - g - 14, u1 - g), (w, w - lv * 14), (zb, zh)), B((u0 + g, u1 - g), (w, w - lv * 14), (zh - 14, zh))], M["kaszmir"], r=1)
        for o in set(bpy.context.scene.objects) - przed:
            o["info"], o["k"], o["w"] = n, k, "stolarka"
        przed = set(bpy.context.scene.objects)
        p0, p1 = u0 + g + 3, u1 - g - 3
        pudlo("skrzydło", B((p0, p1), (lic - lv * 41, lic - lv * 1), (zb + 8, zh - 3)), M["kaszmir"], r=1.6)
        uk = p1 - 58 if dz > 0 else p0 + 58
        zk = zb + 1045
        for v, s in ((lic - lv, lv), (lic - lv * 41, -lv)):
            rura("rozeta", [T(uk, v, zk), T(uk, v + s * 8, zk)], 25, M["pvd"], seg=32)
            rura("klamka", [T(uk, v + s * 6, zk), T(uk, v + s * 44, zk), T(uk - dz * 4, v + s * 50, zk), T(uk - dz * 12, v + s * 52, zk), T(uk - dz * 122, v + s * 52, zk)], 9, M["pvd"], seg=14)
            rura("rozeta dolna", [T(uk, v, zk - 90), T(uk, v + s * 7, zk - 90)], 25 if n0 not in ("D-1.05", "D-WC", "D-2.03") else 23, M["pvd"], seg=32)
            if n0 in ("D-1.05", "D-WC", "D-2.03"):
                rura("blokada", [T(uk, v + s * 6, zk - 90), T(uk, v + s * 22, zk - 90)], 7, M["pvd"], seg=12)
        for o in set(bpy.context.scene.objects) - przed:
            o["info"], o["k"], o["w"], o["dyn"] = n, k, "stolarka", n
    grupuj()


if __name__ == "__main__":
    F = {f.__name__: f for f in (okna2, dz1, brama, dachowe, drzwi)}
    for n in [a for a in ARG if a in F] or F:
        M = nowa()
        F[n](M)
        zapisz(n, "stolarka", (F[n].__doc__ or "").strip(), lm=n in ("okna2", "dz1"))
