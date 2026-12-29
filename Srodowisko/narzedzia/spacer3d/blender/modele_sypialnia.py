# -*- coding: utf-8 -*-
"""Sypialnia 1.07 i garderoba 1.06: elementy i wymiary z pt2/syp_dane.py (rev. 6, zatwierdzona 26.12.2026), te same co na rysunkach i wizualizacjach. Układ budynku.
Łóżko Tapirobek jest posiadane, więc pościel, poduszki i odzież to tylko aranżacja."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "pt2"))
import modele_salon as MS  # noqa: E402
from bl import *  # noqa: E402,F403
import syp_dane as D  # noqa: E402

E = {e["id"]: e for e in D.elementy()}
MA = dict(biel="biel", kaszmir="front_k", cokol="membrana", dab="dab_p", lam_tlo="lam_tlo", tk1="tk1", tk2="tk2", tk3="tk3", czarny="czarny", mosiadz="mosiadz", dab_jasny="dab_jasny", len="len", led="led", led4k="led", sufit="sufit", lustro="lustro", welur="welur", tynk="tynkw")
POM = lambda i: "1.06" if i.startswith("G0") else "1.07"


def grupa(M, n, ids, r=1.0, info=None):
    """Bryły o wspólnym materiale w jednym obiekcie."""
    G = {}
    for i in ids:
        G.setdefault((MA[E[i]["mat"]], POM(i)), []).append(E[i]["b"])
    for (m, p), L in G.items():
        o = pudla(f"{n} {m}", L, M[m], r=0 if m == "led" else r)
        o["pom"] = p
        if m.startswith("dab"):
            o["deski"] = 1


def wg(*p, bez=()):
    return [i for i in E if i.startswith(p) and not i.startswith(tuple(bez) or ("\0",))]


def szafa(M):
    """Szafa SZ-P w przejściu, sześć frontów F4, frezy uchwytowe, LED nocny SM5a"""
    grupa(M, "szafa", wg("SZP", bez=("SZP-U",)) + ["SM5a"], r=1.2)
    grupa(M, "frez", wg("SZP-U"), r=0)


def sciana_tv(M):
    """Zabudowa TV z halo SM7, TV 75″, soundbar, konsola stojąca F4 z LED SM5c"""
    grupa(M, "konsola", wg("KTV", "SM5c"), r=1.2)
    grupa(M, "zabudowa TV", wg("PTV", "SM7"), r=1)
    x0, y0, z0, x1, y1, z1 = E["TV"]["b"]
    pudlo("TV obudowa", (x0, y0, z0, x1 - 3, y1, z1), M["czarny"], r=3)
    pudlo("TV ekran", (x1 - 4, y0 + 6, z0 + 14, x1, y1 - 6, z1 - 6), M["ekran"], r=1)
    x0, y0, z0, x1, y1, z1 = E["SB-TV"]["b"]
    pudlo("soundbar", (x0, y0, z0, x1 - 2, y1, z1), M["czarny"], r=12, seg=5)
    pudlo("soundbar siatka", (x1 - 12, y0 + 14, z0 + 10, x1, y1 - 14, z1 - 10), M["siatka"], r=5, seg=3)


def dekor(M):
    """Aranżacja konsoli: roślina w ceramicznej donicy, wazon, książki; obraz 700 × 900"""
    x0, y0, z0, x1, y1, z1 = E["DEK-waz"]["b"]
    h, r = z1 - z0, (x1 - x0) / 2
    toczony("wazon", [(0, 0), (r * .55, 0), (r * .8, h * .12), (r, h * .38), (r * .82, h * .66), (r * .42, h * .84), (r * .40, h * .97), (r * .46, h), (r * .36, h - 3), (r * .34, h * .84), (0, h * .8)], M["terakota"], ((x0 + x1) / 2, (y0 + y1) / 2), 56).data.transform(Matrix.Translation((0, 0, z0 * MM)))
    for k, i in enumerate(wg("DEK-k")):
        a = E[i]["b"]
        L = [(a[0], a[1], a[2], a[3], a[4], a[2] + 3), (a[0], a[1], a[5] - 3, a[3], a[4], a[5] - .5), (a[0], a[1], a[2], a[0] + 3, a[4], a[5] - .5)]
        pudla(f"okładka {k}", L, M[("okl2", "tk3", "tk1")[k]], r=.6)
        pudlo(f"kartki {k}", (a[0] + 3, a[1] + 3, a[2] + 3, a[3] - 4, a[4] - 3, a[5] - 3), M["papier"], r=0)
    grupa(M, "obraz rama", ["OBR-r"], r=1.5)
    pudlo("passe-partout", E["OBR-p"]["b"], M["passe"], r=0)
    a = E["OBR"]["b"]
    obj("grafika", [(a[3], a[1] - .5, a[2]), (a[0], a[1] - .5, a[2]), (a[0], a[1] - .5, a[5]), (a[3], a[1] - .5, a[5])], [[1, 0, 3, 2]], M["druki"], gladko=False, uvs=[(.98 / 3, .02), (.02 / 3, .02), (.02 / 3, .98), (.98 / 3, .98)])
    # roślina: krępy fikus w skali 0,42 (dekoracja, gatunek dowolny)
    przed = set(bpy.context.scene.objects)
    MS.fikus(M)
    b = E["DON-K"]["b"]
    s = (b[5] - b[2]) / 1800
    for o in set(bpy.context.scene.objects) - przed:
        o.data.transform(Matrix.Translation(((b[0] + b[3]) / 2 * MM, (b[1] + b[4]) / 2 * MM, b[2] * MM)) @ Matrix.Diagonal((s * 1.15, s * 1.15, s, 1)))
        o["roslina"] = 1


def lamele_lozka(M):
    """Dębowe lamele za łóżkiem z wieńcem LED SM8"""
    grupa(M, "lamele", wg("BZ-", "LAM", "SM8"), r=.8)


def lozko(M):
    """Łóżko Tapirobek 180 × 200 (posiadane): welur, materac, kołdra i narzuta ułożone symulacją tkaniny"""
    x0, y0, z0, x1, y1, z1 = E["LOZ"]["b"]
    miekka("rama", (x0, y0, z0, x1, y1, z1), M["welur"], r=22, kopula=4, fald=1.0, gest=60)
    for i in wg("LOZ-zag"):
        miekka(i, E[i]["b"], M["welur"], r=30, kopula=10, fald=1.6, ziarno=len(i), gest=48)
    for i in wg("LOZ-n"):
        b = E[i]["b"]
        walec(i, ((b[0] + b[3]) / 2, (b[1] + b[4]) / 2), 14, b[2], b[5] + 6, M["czarny"], f=1)
    m0, n0, _, m1, n1, _ = E["LOZ-mat"]["b"]
    mt = miekka("materac", (m0, n0, 395, m1, n1, 612), M["posciel"], r=48, kopula=9, fald=2, gest=50)
    ram = bpy.data.objects["rama"]
    podl = pudlo("podłoga pomocnicza", (x0 - 900, y0 - 900, -50, x1 + 300, y1 + 900, 14), M["czarny"], r=0)
    sc = bpy.context.scene

    def tkanina(nazwa, a, b, z, m, zes, gr, kolid, sztyw, gest):
        xa, ya, xb, yb = *a, *b
        nx, ny = round((xb - xa) / gest), round((yb - ya) / gest)
        s = ZEST[zes][0]
        V = [(xa + (xb - xa) * i / nx, ya + (yb - ya) * j / ny, z + 5 * noise.noise(Vector((i * .16, j * .16, gr)))) for i in range(nx + 1) for j in range(ny + 1)]
        F = [[i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1] for i in range(nx) for j in range(ny)]
        p = obj(nazwa, V, F, m, uvs=[((yb - ya) * j / ny * MM / s, (xb - xa) * i / nx * MM / s) for i in range(nx + 1) for j in range(ny + 1)])
        for o in kolid:
            o.modifiers.new("K", "COLLISION")
            o.collision.thickness_outer, o.collision.cloth_friction = .008, 40
        c = p.modifiers.new("Tkanina", "CLOTH")
        c.settings.quality, c.settings.mass, c.settings.bending_stiffness, c.settings.tension_stiffness, c.settings.air_damping = 6, .5, sztyw, 14, 3
        c.collision_settings.distance_min = .006
        c.point_cache.frame_end = 60
        for f in range(1, 61):
            sc.frame_set(f)
        utrwal(p)
        sc.frame_set(1)
        for o in kolid:
            o.modifiers.clear()
        p.data.shade_smooth()
        return p
    k = tkanina("kołdra", (m0 - 150, n0 - 230), (m1 - 520, n1 + 230), 660, M["posciel"], "posciel", 1, [mt, ram, podl], 1.6, 30)
    k2 = k.modifiers.new("Gr", "SOLIDIFY")
    k2.thickness, k2.offset = .030, 1
    utrwal(k)
    q = tkanina("narzuta", (m0 - 190, n0 - 300), (m0 + 620, n1 + 300), 730, M["len"], "len", 2, [k, mt, ram, podl], .5, 27)
    q.modifiers.new("Gr", "SOLIDIFY").thickness = .006
    bpy.data.objects.remove(podl)
    for o in (k, q):
        g = o.modifiers.new("Gł", "SUBSURF")
        g.levels = g.render_levels = 1
        o.data.shade_smooth()
    for j, i in enumerate(wg("LOZ-pod")):                                  # po dwie poduszki na osobę, oparte o zagłówek
        b = E[i]["b"]
        yc = (b[1] + b[4]) / 2
        for t, (xx, zz, kat, w, h, gr) in enumerate(((1945, 830, 62, 720, 480, 170), (1800, 790, 48, 660, 440, 160))):
            p = poduszka(f"poduszka {j}{t}", h, w, gr, M["posciel" if t == 0 else "len2"], ziarno=j * 3 + t + 5)
            ustaw(p, (15465 + xx, yc + (6 - 12 * t), zz), (0, -kat, (-2, 3)[(j + t) % 2]))


def szafki_nocne(M):
    """Wiszące szafki nocne z oprawą SM9 i kinkiety SM2, SM3 z głowicą z mosiądzu szczotkowanego"""
    grupa(M, "szafka", wg("SN-", "SM9"), r=1.2)
    for k in "NS":
        b, r, g = (E[f"KK-{k}{s}"]["b"] for s in ("", "-r", "-g"))
        yc, zc = (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
        walec("tarcza", (yc, zc), 38, b[0] - 8, b[3], M["czarny"], os="x", seg=48, f=1.5)
        rura("ramię", [(b[0], yc, zc), (b[0] - 40, yc, (r[2] + r[5]) / 2 + 2), ((g[0] + g[3]) / 2, yc, (r[2] + r[5]) / 2)], 6, M["czarny"], seg=14)
        xg, z0, z1 = (g[0] + g[3]) / 2, g[2], g[5]
        toczony("głowica", [(33, z0 + 8), (36, z0), (36, z1 - 4), (32, z1), (0, z1), (0, z1 - 6), (30, z1 - 8), (33, z0 + 8)], M["mosiadz"], (xg, yc), 48)
        walec("źródło", (xg, yc), 31, z0 + 6, z0 + 9, M["led"], seg=32)


def dywan_s(M):
    """Dywan wełniany 2400 × 2950 pod łóżkiem"""
    b = E["DYW"]["b"]
    miekka("dywan", (b[0], b[1], 1, b[3], b[4], b[5]), M["dywan"], r=6, kopula=1, fald=1.2, gest=70, seg=4)


def karnisz_s(M):
    """Maskownica karnisza od ściany do ściany, LED SM4, zasłony zaciemniające"""
    b = E["KAR"]["b"]
    pudlo("maskownica", (b[0] + 1, b[4] - 16, b[2], b[3] - 1, b[4], b[5] - 1), M["biel"], r=1)
    pudlo("szyna", (b[0] + 20, b[1] + 80, b[5] - 14, b[3] - 20, b[1] + 100, b[5] - 1), M["biel"], r=1)
    grupa(M, "LED SM4", ["SM4"], r=0)
    for k, i in enumerate(("ZAS-L", "ZAS-P")):
        a = E[i]["b"]
        MS.zaslona(f"zasłona {i}", a[0], a[3], (a[1] + a[4]) / 2, M["zaslona_s"], 7 + k, H=2796, zd=20)


def sciana_garderoby(M):
    """Ściana meblowa garderoby: dąb od przejścia, narożnik R 150 i lico w kolorze ściany, lustro"""
    grupa(M, "ściana", [i for i in wg("ZG-") if i not in ("ZG-NAROZ", "ZG-FR")], r=.8)
    grupa(M, "frez", ["ZG-FR"], r=0)
    x0, y0, _, x1, y1, h = E["ZG-NAROZ"]["b"]
    for z0, z1, d, m in ((40, h, 0, "tynkw"), (0, 40, 10, "membrana")):
        r = 150 - d
        cx, cy = x0 + 150, y0 + 150
        P = [(cx + r * math.cos(math.pi * (1 + i / 48)), cy + r * math.sin(math.pi * (1 + i / 48))) for i in range(25)] + [(cx, cy)]
        o = wielobok("narożnik R150", P, z0, z1, M[m], r=0)
        ostre(o, 25)
    b = E["LUS"]["b"]
    pudlo("lustro", b, M["lustro"], r=1)


def garderoba(M):
    """Zabudowa garderoby G01, G02: dąb jasny, szuflady F4, półki z LED, odzież i buty (aranżacja)"""
    I = wg("G0")
    typ = lambda *t: [i for i in I if E[i]["typ"] in t]
    grupa(M, "korpus", typ("przegroda", "polka", "cokol"), r=.8)
    grupa(M, "szuflady", typ("front"), r=1.2)
    grupa(M, "LED półek", typ("led"), r=0)
    G = {}
    for i in typ("zlozone", "but", "pudelko"):
        G.setdefault((E[i]["typ"], MA[E[i]["mat"]]), []).append(E[i]["b"])
    for (t, m), L in G.items():
        o = pudla(f"{t} {m}", L, M[m], r={"zlozone": 13, "but": 20}.get(t, 4), seg=3)
        o["pom"] = "1.06"


OPISY = {f.__name__: f for f in (szafa, sciana_tv, dekor, lamele_lozka, lozko, szafki_nocne, dywan_s, karnisz_s, sciana_garderoby, garderoba)}
if __name__ == "__main__":
    for n in [a for a in ARG if a in OPISY] or OPISY:
        M = nowa()
        OPISY[n](M)
        t = OPISY[n].__doc__.split(";")[0]
        for o in bpy.context.scene.objects:
            o["info"], o["w"], o["k"] = t, "wyposazenie", 0
            if "pom" not in o:
                o["pom"] = "1.06" if n == "garderoba" else "1.07"
        zapisz(n, "sypialnia", t)
