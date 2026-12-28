# -*- coding: utf-8 -*-
"""Elewacja i dach wg PB A07, A08 (E1 tynk baranek z boniami, E2 lamele, E4 blacha na rąbek RAL 7024, stolarka drewnopodobna).
Ściany i połacie: siatki z IFC (te same współrzędne), dochodzi detal. Układ budynku. Rynny, rury spustowe, profile okien i parapety: ZAŁOŻENIE (PB nie podaje modeli)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

PIL = json.loads((BUD / "pilot.json").read_text("utf8"))
J = json.loads((BUD / "dom.json").read_text("utf8"))
DV, DF = np.fromfile(BUD / "dom.v.bin", "f4").reshape(-1, 3), np.fromfile(BUD / "dom.f.bin", "u4").reshape(-1, 3)


def z_ifc(e, m, nazwa=None):
    v, f = DV[e["v"][0]:sum(e["v"])], DF[e["f"][0]:sum(e["f"])]
    me = bpy.data.meshes.new(nazwa or e["n"][:60])
    me.from_pydata(v.round(4).tolist(), [], f.tolist())
    me.materials.append(m)
    o = bpy.data.objects.new(me.name, me)
    bpy.context.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o["info"], o["k"], o["w"] = e["n"], e["k"], e["w"]
    return o


def tynk(M):
    """E1 tynk baranek biały na siatkach ścian z IFC; bonia pozioma 20 × 12 mm na +2,30 w całym obrysie parteru (PB A07, A08)."""
    P = PIL["obrys"]
    n, B = len(P), []
    ar = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n))
    for i in range(n):
        a, b = Vector(P[i]), Vector(P[(i + 1) % n])
        t = (b - a).normalized()
        nz = Vector((t.y, -t.x)) * (1 if ar > 0 else -1)
        q = [a - t * 30 - nz * 12, b + t * 30 - nz * 12, b + t * 30 + nz * 40, a - t * 30 + nz * 40]
        B.append([min(p.x for p in q), min(p.y for p in q), 2300, max(p.x for p in q), max(p.y for p in q), 2320])
    c = pudla("bonie", B, M["ral"], r=0)
    L = {0: [], 1: []}
    for e in J["el"]:
        if e["m"] == "elewacja":
            L[e["k"]].append(z_ifc(e, M["baranek"]))
    q = pudlo("pas nad wnęką", (8060, -4460, 2300, 13460, max(p[1] for p in P if p[0] > 13500), 3530), M["baranek"], r=0)      # wnęka wejściowa: pas tynku +2,30…+3,53 i podsufitka (PB A07, e6.NICHE)
    L[0].append(q)
    for x0, y0, x1, y1 in PIL["pasy"]:                                  # P-319: nad i pod polami lameli tynk w licu grubszego ocieplenia
        L[0] += [pudlo("tynk w licu", (x0, y0, z0, x1, y1, z1), M["baranek"], r=0) for z0, z1 in ((-470, 0), (2300, 3530))]
    wn = {0: [], 1: []}
    for w in PIL["wneki"]:                                              # wnęki w ociepleniu tylko na lamele
        y0, y1 = sorted((w["y"], w.get("y1", w["y"] + w["s"] * 200)))
        if w["skos"]:
            zs = lambda x: 6880 - .57735 * abs(x - 13450) - 830
            wn[1].append(wielobok("wnęka", [(w["a"], w["z0"]), (w["b"], w["z0"]), (w["b"], zs(w["b"])), *([(13450, zs(13450))] if w["b"] > 13450 else []), (w["a"], zs(w["a"]))], y0, y1, M["baranek"], r=0, os="y"))
        else:
            wn[0].append(pudlo("wnęka", (w["a"], y0, w["z0"], w["b"], y1, w["z1"]) if w["x"] else (y0, w["a"], w["z0"], y1, w["b"], w["z1"]), M["baranek"], r=0))
    for k, G in L.items():                                              # jedna powłoka na kondygnację, bez łączeń między ścianami
        o = scalone(G, "tynk parteru" if k == 0 else "tynk piętra")
        b = o.modifiers.new("Scalenie i bonia", "BOOLEAN")
        b.operation, b.object, b.solver, b.use_self = "DIFFERENCE", c, "EXACT", True
        c1 = scalone(wn[k], "wnęki")
        norm_na_zewn(c1)
        b = o.modifiers.new("Wnęki na lamele", "BOOLEAN")
        b.operation, b.object, b.solver, b.use_self = "DIFFERENCE", c1, "EXACT", True
        utrwal(o)
        bpy.data.objects.remove(c1)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
        bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges)
        bm.to_mesh(o.data)
        bm.free()
        o["info"], o["w"], o["k"] = "E1 tynk baranek biały na wełnie (ściany zewnętrzne)", "sciany", k
        o.data.shade_flat()
    bpy.data.objects.remove(c)
    for s in (-1, 1):                                                    # tynk przed krokwią skrajną: we wnęce szczytu krokiew wystaje 2 cm przed lico (IFC)
        x = lambda t: 13450 + s * t
        o = wielobok("tynk przy połaci", [(x(0), 6732), (x(4460), 4157), (x(4460), 3895), (x(0), 6470)][::s], -17680.5, -17648, M["baranek"], r=0, os="y")
        o["info"], o["w"], o["k"] = "E1 tynk baranek biały, szczyt pod połacią", "sciany", 1
    ok = pudla("otwory", [(x, y, 3400, x + 200, y + 1200, 5430) for x in (2200, 17850) for y in (-8085, -10085)], M["ral"], r=0)
    for x0, x1 in ((2303, 2330), (17930, 17957)):                         # szczyty zach. i wsch.: jedna płaszczyzna tynku do połaci (PB A08), zakrywa krokwie skrajne zlicowane w IFC z tynkiem
        z = lambda y: 7034 - .57735 * abs(y + 8480)
        o = wielobok("tynk szczytu", [(-3478, 3532), (-3478, z(-3478)), (-8480, 7034), (-13492, z(-13492)), (-13492, 3532)], x0, x1, M["baranek"], r=0, os="x")
        b = o.modifiers.new("Okna", "BOOLEAN")
        b.operation, b.object, b.solver = "DIFFERENCE", ok, "EXACT"
        utrwal(o)
        o["info"], o["w"], o["k"] = "E1 tynk baranek biały, szczyt", "sciany", 1
    bpy.data.objects.remove(ok)


def lamele(M):
    """E2 lamele 50 × 40 mm na ruszcie, za nimi ciemna membrana; pola i ościeża z budynek.yaml: elewacja_lamele (P-319, P-320)."""
    zg = lambda x: 6880 - .57735 * abs(x - 13450) - 830               # szczyt płd.: lamele docięte równolegle do połaci (PB A07)
    for n, L, m, r in (("lamele", PIL["lamele"], M["lamela"], 2.5), ("membrana za lamelami", PIL["membrana"], M["guma"], 0)):
        dol, gora = [q for q in L if q[2] < 3000], [q for q in L if q[2] > 3000]
        if not r:                                                    # membrana szczytu łamie się w kalenicy
            gora = [k for q in gora for k in ([q[:3] + [13450] + q[4:], [13450] + q[1:]] if q[0] < 13450 < q[3] else [q])]
        pudla(n, dol, m, r=r, seg=1)
        o = pudla(n + " szczytu", gora, m, r=r, seg=1)
        for v in o.data.vertices:
            if v.co.z > 4:
                v.co.z = zg(v.co.x * 1000) * MM


def rabki():
    """Linie rąbków co 550 mm, te same co w eksport_ogrod.elewacja(), z przerwami na oknach dachowych."""
    kal, r = -8.48, []
    zn, zw = lambda y: 7.18 - .5777 * abs(y - kal), lambda x: 6.88 - .5777 * abs(x - 13.45)
    OK = [(8.72, 9.52, -6.01, -4.62), (10.76, 11.56, -6.01, -4.62)]
    for x in np.arange(2.55, 17.9, .55):
        od = [(-3.46, kal)]
        for a, b, c, d in OK:
            if a - .03 < x < b + .03:
                od = [(-3.46, d + .06), (c - .06, kal)]
        r += [((x, a, zn(a)), (x, b, zn(b))) for a, b in od]
        ys = -13.51 if x <= 8.95 else kal - (7.18 - zw(x)) / .5777
        r.append(((x, kal, zn(kal)), (x, ys, zn(ys))))
    for y in np.arange(-17.45, -9.1, .55):
        for s in (-1, 1):
            xk = 13.45 + s * 4.5
            if y > -13.5:
                xk = 13.45 + s * max(0, min(4.5, (6.88 - zn(y)) / .5777))
            if s > 0 and -14.64 < y < -13.78:
                r += [((13.45, y, zw(13.45)), (15.46, y, zw(15.46))), ((16.97, y, zw(16.97)), (xk, y, zw(xk)))]
            else:
                r.append(((13.45, y, zw(13.45)), (xk, y, zw(xk))))
    return [q for q in r if math.dist(*q) > .12]


def dach(M):
    """E4 blacha na rąbek stojący RAL 7024: arkusze na połaciach z IFC, rąbki 9 × 28 mm co 550 mm, gąsiory, wiatrownice, pas okapowy, kosze; opierzenie komina."""
    for e in J["el"]:
        if e["m"] == "blacha" and e["w"] == "dach":
            z_ifc(e, M["blacha"]).data.shade_flat()
    prof = [(-4.5, -2), (4.5, -2), (4.5, 26), (2.5, 28), (-2.5, 28), (-4.5, 26)]
    L = [rura("rąbek", [Vector(a) * 1000, Vector(b) * 1000], 0, M["blacha"], prof=prof) for a, b in rabki()]
    scalone(L, "rąbki stojące")
    k = lambda P, pr, n: rura(n, P, 0, M["blacha"], prof=pr)
    c = .866 * 150, -.5 * 150
    gas = [(-c[0], c[1] + 34), (0, 36), (c[0], c[1] + 34), (c[0] - 4, c[1] + 26), (0, 28), (-c[0] + 4, c[1] + 26)]
    G = [k([(2300, -8480, 7180), (17960, -8480, 7180)], gas, "gąsior główny"), k([(13450, -17690, 6880), (13450, -8980, 6880)], gas, "gąsior skrzydła")]
    for x, s in ((2310, -1), (17950, 1)):                             # wiatrownice szczytów wsch. i zach.
        for a, b in (((x, -8480, 7180), (x, -3440, 4275)), ((x, -8480, 7180), (x, -13530, 4265))):
            G.append(k([a, b], [(-14, -120), (14, -120), (14, 32), (-14, 32)], "wiatrownica"))
    for x in (2296, 17950):
        wielobok("zaślepka kalenicy", [(-8480, 7217), (-8630, 7130), (-8480, 7040), (-8330, 7130)], x, x + 14, M["blacha"], r=0, os="x")
    for s in (-1, 1):
        G.append(k([(13450, -17680, 6880), (13450 + s * 4520, -17680, 4268)], [(-14, -120), (14, -120), (14, 32), (-14, 32)], "wiatrownica szczytu"))
        wielobok("zaślepka kalenicy", [(13450, 6917), (13450 - 150, 6830), (13450, 6740), (13450 + 150, 6830)], -17694, -17680, M["blacha"], r=0, os="y") if s > 0 else None
        G.append(k([(13450 + s * 4490, -13490, 4290), (13450 + s * 20, -9020, 6874)], [(-150, 12), (0, 4), (150, 12), (150, 9), (0, 1), (-150, 9)], "kosz"))
    scalone(G, "obróbki połaci")
    # komin: PB E4, opierzenie blachą na rąbek
    x0, x1, y0, y1 = 13058, 13462, -12350, -11450
    pudlo("komin", (x0, y0, 5600, x1, y1, 7640), M["blacha"], r=2)
    pudla("rąbki komina", [(x0 - 22, y, 5650, x0, y + 8, 7640) for y in (-12055, -11755)] + [(x1, y, 5650, x1 + 22, y + 8, 7640) for y in (-12055, -11755)] + [(x, y0 - 22, 5650, x + 8, y0, 7640) for x in (13255,)] + [(x, y1, 5650, x + 8, y1 + 22, 7640) for x in (13255,)], M["blacha"], r=1)
    pudla("czapa komina", [(x0 - 45, y0 - 45, 7640, x1 + 45, y1 + 45, 7665), (x0 + 30, y0 + 30, 7665, x1 - 30, y1 - 30, 7700)], M["blacha"], r=2)


def wyloty(M):
    """Przebicia dachu i kratki wg danych instalacji: OKAP Ø200, WYRZ Ø200, KS1 Ø110 (budynek.yaml), czerpnia i kompensacja okapu na ścianie zach. Kształt czap i kratek: ZAŁOŻENIE, RAL 7024."""
    zn = lambda y: 7180 - .57735 * abs(y + 8480)
    def wylot(x, y, r, zt, opis, czapa=1):
        z = zn(y)
        s = 1 if y > -8480 else -1
        przed = set(bpy.context.scene.objects)
        P = [(x + a, y + b, zn(y + b) + 4) for a, b in ((-r - 130, -r - 130), (r + 130, -r - 130), (r + 130, r + 130), (-r - 130, r + 130))]
        V = P + [(p[0], p[1], p[2] + 6) for p in P]
        norm_na_zewn(obj("kołnierz przebicia", V, [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], M["blacha"], gladko=False))
        toczony("stożek przebicia", [(r + 75, z - 60), (r + 14, z + 130), (r + 14, z + 150), (r, z + 150)], M["ral"], (x, y), 40)
        toczony("rura przebicia", [(r, z - 60), (r, zt - 60), (r - 4, zt - 60), (r - 4, z - 60)], M["ral"], (x, y), 40)
        if czapa:
            toczony("czapa", [(0, zt), (r + 55, zt - 38), (r + 55, zt - 46), (0, zt - 12)], M["ral"], (x, y), 40)
            for t in range(4):
                a = math.radians(45 + 90 * t)
                rura("wspornik czapy", [(x + r * math.cos(a), y + r * math.sin(a), zt - 110), (x + (r + 20) * math.cos(a), y + (r + 20) * math.sin(a), zt - 36)], 4, M["ral"], seg=6)
        for o in set(bpy.context.scene.objects) - przed:
            o["info"], o["k"], o["w"] = opis, 2, "dach"
    wylot(6330, -8890, 100, 7550, "Wylot okapu kuchennego Ø200 nad dachem")
    wylot(5430, -9165, 100, 7550, "Wyrzutnia rekuperacji Ø200 nad dachem")
    wylot(11960, -7350, 55, 7030, "Wywiewka kanalizacyjna KS1 Ø110, 0,5 m nad połacią")
    def kratka(x, y, z, b, opis, k):
        przed = set(bpy.context.scene.objects)
        g = 24
        L = [(x - 18, y - b, z - b, x + 4, y - b + g, z + b), (x - 18, y + b - g, z - b, x + 4, y + b, z + b), (x - 18, y - b, z - b, x + 4, y + b, z - b + g), (x - 18, y - b, z + b - g, x + 4, y + b, z + b)]
        pudla("rama kratki", L, M["ral"], r=1.5)
        pudlo("wnętrze kratki", (x - 1, y - b + 5, z - b + 5, x + 3, y + b - 5, z + b - 5), M["guma"], r=0)
        for h in np.arange(z - b + g + 8, z + b - g, 26):
            obj("lamela kratki", [(x - 16, y - b + g, h - 9), (x - 16, y + b - g, h - 9), (x - 2, y + b - g, h + 10), (x - 2, y - b + g, h + 10), (x - 14, y - b + g, h - 10), (x - 14, y + b - g, h - 10), (x, y + b - g, h + 9), (x, y - b + g, h + 9)], [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [2, 6, 7, 3]], M["ral"], gladko=False)
        for o in set(bpy.context.scene.objects) - przed:
            o["info"], o["k"], o["w"] = opis, k, "sciany"
    kratka(2303, -12000, 4150, 160, "Czerpnia ścienna rekuperacji Ø200", 1)
    kratka(2160, -12830, 2450, 115, "Kratka nawiewu kompensacyjnego okapu Ø160", 0)
    G = {}
    for o in list(bpy.context.scene.objects):
        G.setdefault((o["info"], o.data.materials[0].name), []).append(o)
    for (n, _), L in G.items():
        scalone(L, n)


def scalone(L, nazwa):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    bpy.ops.object.join()
    L[0].name = nazwa
    return L[0]


def scianka(M):
    """E4 na ściankach kolankowych +3,53…+4,28 (PB A07, A08): blacha na rąbek przed licem ścian; opierzenie gzymsu na +3,53."""
    P = [("y", -13510, 2310, 8950, -1), ("x", 8950, -17680, -13500, -1), ("x", 17950, -17680, -13500, 1), ("y", -3460, 2310, 17950, 1)]
    A, B = [], []
    for os_, c, a, b, s in P:
        f = (lambda u0, u1, d0, d1, z0, z1: (u0, c + s * d0, z0, u1, c + s * d1, z1)) if os_ == "y" else (lambda u0, u1, d0, d1, z0, z1: (c + s * d0, u0, z0, c + s * d1, u1, z1))
        A.append(f(a, b, 0, 8, 3532, 4262))
        n0 = 2550 if os_ == "y" else -17450
        for u in np.arange(n0, b - 40, 550):
            if u > a + 40:
                B.append(f(u - 4.5, u + 4.5, 8, 34, 3560, 4250))
    pudla("blacha ścianki kolankowej", A, M["blacha"], r=0)
    pudla("rąbki ścianki kolankowej", B, M["blacha"], r=1.5, seg=1)
    # gzyms: czapa na murze parteru z kapinosem
    P = PIL["obrys"]
    n = len(P)
    ar = 1 if sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)) > 0 else -1
    pr = [(-250, 0), (28, -4), (28, -58), (31, -58), (31, 6), (-250, 12)]
    o = rura("opierzenie gzymsu", [(*p, 3532) for p in (P if ar < 0 else P[::-1])], 0, M["blacha"], prof=[(-a, b) for a, b in pr], zam=True)


def rynny(M):
    """ZAŁOŻENIE: rynna półokrągła Ø 125 i rury spustowe Ø 90 RAL 7024 na hakach i obejmach; miejsca pionów wg RS4–RS10 z projektu ogrodu, dosunięte do lica."""
    r = 62
    def rynna(a, b, s):
        w = Vector(b) - Vector(a)
        os_x = abs(w.x) > abs(w.y)
        k = [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 15)]
        pr = k + [(r + 7, 3), (r + 4, 8), (r - 3, 3)] + [((r - 3) * math.cos(t), (r - 3) * math.sin(t)) for t in np.linspace(2 * math.pi, math.pi, 15)] + [(-r, 10)]
        o = rura("rynna", [a, b], 0, M["ral"], prof=pr if s > 0 else [(-u, v) for u, v in pr])
        n = int(w.length // 600)
        for i in range(n + 1):
            p = Vector(a) + w * ((i + .5) / (n + 1))
            t = w.normalized() * 11
            K = [(q[0] * 1.05, q[1] * 1.05) for q in k]
            d = Vector((0, 1, 0)) if os_x else Vector((1, 0, 0))
            rura("hak", [p + d * u + Vector((0, 0, v)) for u, v in K], 0, M["ral"], prof=[(-12, -2), (12, -2), (12, 2), (-12, 2)])
    zr = 4205
    rynna((2300, -13510 - 74, zr), (8890, -13510 - 74, zr), 1)
    rynna((8950 - 74, -17690, zr), (8950 - 74, -13500, zr), 1)
    rynna((17950 + 74, -17690, zr), (17950 + 74, -13500, zr), 1)
    rynna((2300, -3460 + 74, zr), (17960, -3460 + 74, zr), 1)
    def pion(g, d, sc):
        """g: oś rynny, d: oś pionu przy licu parteru, sc: kierunek do ściany."""
        gx, dx = Vector((*g, zr - r + 4)), Vector((*d, 0))
        P = [gx, gx - Vector((0, 0, 60)), Vector((d[0], d[1], 3650)) + (gx - Vector((*d, gx.z))) * .55, Vector((d[0], d[1], 3440)), Vector((d[0], d[1], -60))]
        Q = [P[0]]
        for i in range(1, 4):                                         # kolana
            a, b = (P[i - 1] - P[i]).normalized(), (P[i + 1] - P[i]).normalized()
            for t in np.linspace(0, 1, 6):
                Q.append(P[i] + a * 70 * (1 - t) ** 2 + b * 70 * t ** 2)
        rura("rura spustowa", Q + [P[4]], 45, M["ral"], seg=20)
        toczony("wylot rynny", [(46, zr - r - 50), (50, zr - r - 50), (50, zr - r + 2), (46, zr - r + 2)], M["ral"], g, 20)
        for z in (3150, 1700, 300):
            toczony("obejma", [(45, z - 12), (49, z - 12), (49, z + 12), (45, z + 12)], M["ral"], d, 20)
            rura("trzpień", [(d[0], d[1], z), (d[0] + sc[0] * 110, d[1] + sc[1] * 110, z)], 5, M["ral"], seg=6)
    pion((2420, -13584), (2420, -13710 - 65), (0, 1))                 # RS9
    pion((8876, -17560), (8800 - 65, -17560), (1, 0))                 # RS7
    pion((8876, -13640), (8800 - 65, -13790), (1, 0))                 # RS8
    pion((18024, -17560), (18150 + 65, -17560), (-1, 0))              # RS6
    pion((18024, -13640), (18150 + 65, -13400), (-1, 0))              # RS5
    pion((17800, -3386), (18150 + 65, -3440), (-1, 0))                # RS4
    G = {}
    for o in list(bpy.context.scene.objects):
        G.setdefault(o.name.split(".")[0], []).append(o)
    for n, L in G.items():
        scalone(L, n)


# ---------------------------------------------------------------- okna
def rama(nazwa, P, sz, y0, y1, M, zew, r=3):
    """Rama uciosowa z obrysu P (x, z), szerokość profilu sz, od y0 (zewnątrz) do y1; włókna wzdłuż ramiaków."""
    n = len(P)
    P = [Vector(p) for p in P]
    I = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        t1, t2 = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-t1.y, t1.x)), Vector((-t2.y, t2.x))
        d = (n1 + n2).normalized()
        I.append(b + d * sz / max(.2, d.dot(n1)))
    L = []
    for i in range(n):
        j = (i + 1) % n
        q = [P[i], P[j], I[j], I[i]]
        V = [(p.x, y, p.y) for y in (y0, y1) for p in q]
        m = "st_z" if abs(P[j].y - P[i].y) > abs(P[j].x - P[i].x) else "st_x"
        o = obj(f"{nazwa} {i}", V, [[0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]], M[m], gladko=False)
        norm_na_zewn(o)
        faza(o, r, 2)
        L.append(o)
    return L, I


def okna(M):
    """Stolarka drewnopodobna: ościeżnica 70, skrzydło 82 z przylgą, uszczelki, listwy przyszybowe, progi i parapety z blachy. Podziały wg IFC i PB. Profile: ZAŁOŻENIE (typowy system 82 mm)."""
    O5 = "O5 przeszklenie O5 276 × 230 (FIX + RU)"
    okn = [  # nazwa, obrys x0..x1, z0, wierzch (z przy x0, z przy x1), oś y, podziały x, skrzydło ruchome, kondygnacja, dyn
        ("O7", 3345, 4335, 0, 2292, 2292, -13400, [], {0: "O7 drzwi tarasowe O7 100 × 230 (RU)"}, 0),
        ("O6", 5825, 8815, 0, 2292, 2292, -13400, [7320], {1: "O6 przeszklenie O6 300 × 230 (HS)"}, 0),
        ("O5", 10105, 12855, 0, 2292, 2292, -17520, [11860], {1: O5}, 0),
        ("O4-1.07", 14265, 16155, 0, 2292, 2292, -17520, [15210], {}, 0),
        ("O9", 10105, 12855, 3535, 4215, 5795, -17370, [11860], {}, 1)]
    for nz, x0, x1, z0, za, zb, yc, pod, dyn, kond in okn:
        g = lambda x: za + (zb - za) * (x - x0) / (x1 - x0)
        przed = set(bpy.context.scene.objects)
        rama(f"{nz} ościeżnica", [(x0, z0), (x1, z0), (x1, zb), (x0, za)], 44, yc - 40, yc + 40, M, 1, r=2)
        X = [x0 + 30, *pod, x1 - 30]
        for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
            a, b = a + (0 if i == 0 else 3), b - (0 if i == len(X) - 2 else 3)
            hs = nz == "O6"
            dy = 0 if not hs else (22 if i in dyn else -14)
            sk = set(bpy.context.scene.objects)
            P = [(a, z0 + 30), (b, z0 + 30), (b, g(b) - 30), (a, g(a) - 30)]
            _, I = rama(f"{nz} skrzydło {i}", P, 76, yc - 30 + dy, yc + (46 if not hs else 16) + dy, M, 1, r=4)
            for s, d0, d1 in ((-1, yc - 14 + dy, yc - 8 + dy), (1, yc + 8 + dy, yc + 14 + dy)):     # uszczelki przyszybowe z obu stron
                c = sum(I, Vector((0, 0))) / 4
                W = [p + (c - p).normalized() * 9 for p in I]
                V = [(p.x, y, p.y) for y in (d0, d1) for q in (I, W) for p in q]
                F = []
                for k in range(4):
                    j = (k + 1) % 4
                    F += [[k, j, 4 + j, 4 + k], [8 + k, 12 + k, 12 + j, 8 + j], [4 + k, 4 + j, 12 + j, 12 + k]]
                u = obj(f"{nz} uszczelka {i}", V, F, M["guma"], gladko=False)
                norm_na_zewn(u)
            if i in dyn:
                for o in set(bpy.context.scene.objects) - sk:
                    o["dyn"] = dyn[i]
        if kond:
            pudlo(f"{nz} parapet zewnętrzny", (x0 - 20, yc - 330, z0 - 26, x1 + 20, yc - 38, z0 + 2), M["blacha"], r=2)
        else:
            pudlo(f"{nz} próg aluminiowy", (x0, yc - 52, -8, x1, yc + 30, 20), M["ral"], r=4)
            pudlo(f"{nz} listwa okapowa progu", (x0, yc - 268, -14, x1, yc - 50, -6), M["blacha"], r=1)
        info = {"O7": "O7 drzwi tarasowe 100 × 230 (RU)", "O6": "O6 przeszklenie 300 × 230 (HS)", "O5": "O5 przeszklenie 276 × 230 (FIX + RU)", "O4-1.07": "O4 okno HS 190 × 230", "O9": "O9 okno FIX + RU"}[nz]
        for o in set(bpy.context.scene.objects) - przed:
            o["info"], o["k"], o["w"] = info, kond, "stolarka"
    G = {}
    for o in list(bpy.context.scene.objects):
        G.setdefault((o["info"], o.get("dyn", ""), o.data.materials[0].name), []).append(o)
    for (i, d, m), L in G.items():
        for o in L:
            utrwal(o)
        scalone(L, f"{i.split(' ')[0]} {'skrzydło ruchome ' if d else ''}{m}")


OPIS = {"tynk": ("sciany", 0, "E1 tynk baranek biały z boniami"), "lamele": ("sciany", 0, "E2 lamele drewniane elewacji"), "dach": ("dach", 2, "E4 blacha na rąbek stojący RAL 7024"),
        "scianka": ("sciany", 1, "E4 blacha na rąbek, ścianka kolankowa"), "rynny": ("dach", 2, "Rynna Ø 125 i rura spustowa Ø 90 (założenie)"), "okna": ("stolarka", 0, ""), "wyloty": ("dach", 2, "")}
MODELE = {f.__name__: f for f in (tynk, lamele, dach, scianka, rynny, okna, wyloty)}
if __name__ == "__main__":
    for n in [a for a in ARG if a in MODELE] or MODELE:
        M = nowa()
        MODELE[n](M)
        w, k, i = OPIS[n]
        for o in bpy.context.scene.objects:
            for q, v in (("w", w), ("k", k), ("info", i)):
                if q not in o:
                    o[q] = v
        zapisz(n, "elewacja", (MODELE[n].__doc__ or "").strip(), lm=n not in ("dach", "rynny", "wyloty"))
