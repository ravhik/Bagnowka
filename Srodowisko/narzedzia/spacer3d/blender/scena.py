# -*- coding: utf-8 -*-
"""Składa scenę pilotażu z biblioteki modeli, rozkłada UV mapy światła i zapisuje biblioteka/spacer3d/sceny/pilotaz.blend (dołączane .blend zostają nietknięte).
Położenia mebli: scena.json salonu i obrysy z e6.py (przez ogrod.json)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
from strefy import STREFY  # noqa: E402

S1 = json.loads((R / "_build/S1/scena.json").read_text("utf8"))
OG = json.loads((BUD / "ogrod.json").read_text("utf8"))
XE, ZT = S1["E"], -20
fo, fk, so, st, pd = S1["fotelik"], S1["kolumny"], S1["sofa"], S1["stolik"], S1["podnozek"]
sx = st["xy"]
INFO = dict(sofa="S-SOFA Westwing Sofia 340", puf="S-PUF Podnóżek Sofia", fotelik="S-FOTEL Fotelik", stolik="S-STOLIK Owal dębowy", ksiazki="Książki (aranżacja)", wazon="Wazon (aranżacja)", dywan="S-DYWAN Dywan",
            rtv="S-RTV Wisząca RTV 2480", panel_tv="S-ZABTV Panel mineralny i TV 100″", kolumna="S-KOL Kolumna podłogowa", fikus="S-FIKUS Fikus", kominek="KOMINEK Kominek narożny 75 × 57 w zabudowie (v3)", karnisz="Karnisz z LED S3 i zasłony", obrazy="Grafiki nad sofą (aranżacja)")
# (model, x, y, z [mm], obrót [°], paczka)
UKLAD = [
    ("salon/sofa", so["plecy_x"] + so["glebokosc"] / 2, sum(so["y"]) / 2, 0, 0, "salon"), ("salon/puf", *pd["xy"], 0, 0, "salon"), ("salon/fotelik", *fo["xy"], 0, fo["kat"], "salon"),
    ("salon/stolik", *sx, 12, 0, "salon"), ("salon/ksiazki", sx[0] + 20, sx[1] - 210, 392, 0, "salon"), ("salon/wazon", sx[0] - 60, sx[1] + 250, 392, 30, "salon"),
    ("salon/dywan", sum(S1["dywan"]["x"]) / 2, sum(S1["dywan"]["y"]) / 2, 0, 0, "salon"), ("salon/rtv", XE, sum(S1["rtv"]["y"]) / 2, 0, 0, "salon"), ("salon/panel_tv", XE, S1["tv"]["os_y"], 0, 0, "salon"),
    *[("salon/kolumna", XE - fk["od_sciany"] - fk["wym"][1] / 2, y, 0, 0, "salon") for y in fk["y"]], ("salon/fikus", *S1["fikus"]["xy"], 0, 0, "salon"),
    ("salon/kominek", 0, 0, 0, 0, "salon"), ("salon/karnisz", 0, 0, 0, 0, "salon"), ("salon/obrazy", 0, 0, 0, 0, "salon"),
    *[(f"dzienna/{n}", 0, 0, 0, 0, "dzienna") for n in ("posadzka", "listwy", "ciag_zach", "polwysep", "wysoka", "agd", "drobiazgi", "hokery", "stol", "krzesla", "lampa", "schody", "zabudowa_schody", "karnisz_j")],
    *[(f"sypialnia/{n}", 0, 0, 0, 0, "sypialnia") for n in ("szafa", "sciana_tv", "dekor", "lamele_lozka", "lozko", "szafki_nocne", "dywan_s", "karnisz_s", "sciana_garderoby", "garderoba")], ("osprzet/osprzet", 0, 0, 0, 0, "zewn"), *[(f"pokoje/{m}", 0, 0, 0, 0, p) for p, q in STREFY.items() if "auto" in q for m in q["modele"]],
    *[(f"elewacja/{n}", 0, 0, 0, 0, "zewn") for n in ("tynk", "lamele", "dach", "scianka", "rynny", "okna", "wyloty")], *[(f"stolarka/{n}", 0, 0, 0, 0, "zewn") for n in ("okna2", "dz1", "brama", "dachowe", "drzwi")], ("taras/nawierzchnia", 0, 0, 0, 0, "zewn"), ("taras/pergola", 0, 0, 0, 0, "zewn"),
    ("taras/stol", 4095, -16500, ZT, 0, "zewn"), *[("taras/krzeslo", 3095 + 350 + k * 650, -16500 + s * (500 + 225), ZT, 0 if s > 0 else 180, "zewn") for k in range(3) for s in (1, -1)],
    ("taras/kanapa", 8370, -16550, ZT, 0, "zewn"), ("taras/fotel_taras", 7350, -15750, ZT, 90, "zewn"), ("taras/fotel_taras", 7350, -17650, ZT, -90, "zewn"), ("taras/stolik_taras", 7350, -16700, ZT, 0, "zewn"),
    ("taras/krzeslo_tarasik", 13300, -18900, ZT, 0, "zewn"), ("taras/krzeslo_tarasik", 16850, -18900, ZT, 0, "zewn"), ("taras/stolik_tarasik", 13950, -18300, ZT, 0, "zewn"), ("taras/stolik_tarasik", 17600, -18300, ZT, 0, "zewn"),
    ("taras/skrzynia", 5080, -13970, ZT, 0, "zewn"), ("taras/grill", 1150, -14070, ZT, 0, "zewn"), ("taras/jacuzzi", -100, -16760, ZT, 0, "zewn"),
    *[("taras/donica", x, -19080, ZT, 0, "zewn") for x in (-1080, 9450, 18400)], ("rabata/sciolka", 0, 0, 0, 0, "zewn"), *[(f"ogrod/{n}", 0, 0, 0, 0, "zewn") for n in ("front", "brama", "wiaty", "placzabaw", "warzywnik", "szklarnia", "drobne", "oprawy")]]
KOLEKCJE = {"dzienna": "Kitchen", "sypialnia": "Furniture", "osprzet": "Electrical", "pokoje": "Interior", "salon": "Interior", "elewacja": "Architecture", "stolarka": "Architecture", "taras": "Garden", "rabata": "Vegetation", "ogrod": "Garden"}


def powloka(M):
    """Wykończenie salonu: deska P2, tynk i sufit jako warstwa 1 mm przed licem ścian z IFC (docięta do pokoju), listwy przypodłogowe."""
    J = json.loads((BUD / "dom.json").read_text("utf8"))
    V, F = np.fromfile(BUD / "dom.v.bin", "f4").reshape(-1, 3), np.fromfile(BUD / "dom.f.bin", "u4").reshape(-1, 3)
    e = next(e for e in J["el"] if e["n"].startswith("PODLOGA-P2"))
    v, f = V[e["v"][0]:sum(e["v"])], F[e["f"][0]:sum(e["f"])]
    o = obj("P2 deska", v * 1000, f, M["podloga"], gladko=False)
    o["info"], o["w"], o["k"] = e["n"], "podlogi", 0
    X0, Y0, X1, Y1, H = 9.273, -17.562, 13.447, -12.58, 2.8                  # z głębokością ościeży okna O5
    VV, FF = [], []
    for e in J["el"]:
        if e["w"] in ("sciany", "konstrukcja") and e["m"] == "tynk" and e["k"] == 0:
            v = V[e["v"][0]:sum(e["v"])]
            a, b = v.min(0), v.max(0)
            if a[0] > X1 + .05 or b[0] < X0 - .05 or a[1] > Y1 or b[1] < Y0 or b[2] < .1 or "fundament" in e["n"]:
                continue
            FF += (F[e["f"][0]:sum(e["f"])] + len(VV)).tolist()
            VV += v.tolist()
    o = obj("tynk 1.09", np.array(VV) * 1000, FF, M["tynkw"], gladko=False)
    c = pudlo("nic", (90000, 0, 0, 90100, 100, 100), M["tynkw"], r=0)          # suma zachodzących na siebie ścian (SZ4 i SZ5 w IFC mają wspólne 3 cm)
    b = o.modifiers.new("Suma", "BOOLEAN")
    b.operation, b.object, b.solver, b.use_self = "DIFFERENCE", c, "EXACT", True
    utrwal(o)
    bpy.data.objects.remove(c)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges)
    G = lambda: bm.verts[:] + bm.edges[:] + bm.faces[:]
    for co, no in (((X0 - .002, 0, 0), (-1, 0, 0)), ((X1 + .002, 0, 0), (1, 0, 0)), ((0, Y0, 0), (0, -1, 0)), ((0, Y1, 0), (0, 1, 0)), ((0, 0, .001), (0, 0, -1)), ((0, 0, H - .0005), (0, 0, 1))):
        bmesh.ops.bisect_plane(bm, geom=G(), plane_co=co, plane_no=no, clear_outer=True)
    for y in (-17.305,):
        bmesh.ops.bisect_plane(bm, geom=G(), plane_co=(0, y, 0), plane_no=(0, 1, 0))
    for x in (9.275, 13.445, 10.1, 12.86):
        bmesh.ops.bisect_plane(bm, geom=G(), plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    zle = []
    for q in bm.faces:
        c = q.calc_center_median() + q.normal * .004
        if not (X0 - .01 < c.x < X1 + .01 and c.y > Y0 + .001 and c.y < Y1 - .001) or c.z < .002 or c.y < -17.31 or abs(q.normal.z) > .5 and c.z > 2.7:
            zle.append(q)
    bmesh.ops.delete(bm, geom=zle, context="FACES")
    for q in bm.faces:                                                      # bez podwójnych, pokrywających się lic
        q.tag = False
    wid, dub = {}, []
    for q in bm.faces:
        k = tuple(round(t, 3) for t in q.calc_center_median()) + (round(q.calc_area(), 4),)
        (dub.append(q) if k in wid else wid.setdefault(k, q))
    bmesh.ops.delete(bm, geom=dub, context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
    for q in bm.faces:
        q.normal_update()
    pr = {}
    for q in bm.faces:
        for x in q.verts:
            n = q.normal
            if not any(n.dot(m) > .9 for m in pr.setdefault(x, [])):
                pr[x].append(n.copy())
    for x, L in pr.items():
        x.co += sum(L, Vector()) * .001
    bm.to_mesh(o.data)
    bm.free()
    o["info"], o["w"], o["k"] = "Tynk wewnętrzny NCS S 1502-Y50R", "sciany", 0
    s = pudlo("sufit 1.09", (9275, -17305, 2799, 13445, -11600, 2799.4), M["sufit"], r=0)
    bm = bmesh.new()
    bm.from_mesh(s.data)
    bmesh.ops.delete(bm, geom=[q for q in bm.faces if q.normal.z > -.5], context="FACES")
    bm.to_mesh(s.data)
    bm.free()
    s["info"], s["w"], s["k"] = "Sufit: strop tynkowany, malowany", "stropy", 0
    l = pudla("listwa przypodłogowa", [(9275, -17305, 0, 9287, -13200, 65), (13433, -17305, 0, 13445, -12613, 65), (9287, -17305, 0, 10090, -17293, 65), (12872, -17305, 0, 13433, -17293, 65)], M["tynkw"], r=1.5)
    l["info"], l["w"], l["k"] = "Listwa przypodłogowa 65 mm", "sciany", 0
    q = pudla("tynk ościeży O5", [(10098, -17481, 1.5, 10107, -17304, 2299), (12843, -17481, 1.5, 12862, -17304, 2299), (10098, -17481, 2297, 12862, -17304, 2306)], M["tynkw"], r=0)   # w IFC tynk jest tylko na licu, w ościeżu goły beton
    q["info"], q["w"], q["k"] = "Tynk wewnętrzny NCS S 1502-Y50R, ościeże O5", "sciany", 0
    d = pudlo("deska w ościeżu O5", (10102, -17482, -10, 12860, -17303, 1.5), M["podloga"], r=0)
    d["info"], d["w"], d["k"] = "P2 deska do ramy okna O5 (założenie)", "podlogi", 0
    L = [o, s, l, d, q, bpy.data.objects["P2 deska"]]
    for q in L:
        utrwal(q)
        uv(q)
        q["lm"], q["pak"] = 1, "salon"
    return L


def lupina(M, pak):
    """Tynk ścian, sufit i posadzka strefy (strefy.py): lica z IFC przesunięte 1 mm do środka; bez lic ukrytych i tych, które ma już salon."""
    J = json.loads((BUD / "dom.json").read_text("utf8"))
    V, F = np.fromfile(BUD / "dom.v.bin", "f4").reshape(-1, 3), np.fromfile(BUD / "dom.f.bin", "u4").reshape(-1, 3)
    S = STREFY[pak]
    STR = S["reg"]
    X0, Y0, X1, Y1 = min(r[0] for r in STR), min(r[1] for r in STR), max(r[2] for r in STR), max(r[3] for r in STR)
    w = lambda c: any(a < c.x < d and b < c.y < e for a, b, d, e in STR) and 0 < c.z < 2.801
    L = []
    for nz, war, mt in ((f"tynk {pak}", ("sciany",), "tynkw"), (f"sufit {pak}", ("stropy",), "sufit")):
        VV, FF = [], []
        for e in J["el"]:
            if e["w"] in war and (e["m"] == "tynk" and e["k"] == 0 or e["n"].startswith("STROP-0")):
                v = V[e["v"][0]:sum(e["v"])]
                a, b = v.min(0), v.max(0)
                if e["n"].startswith("ZG-") or a[0] > X1 + .05 or b[0] < X0 - .06 or a[1] > Y1 + .06 or b[1] < Y0 - .05 or b[2] < .1:
                    continue
                FF += (F[e["f"][0]:sum(e["f"])] + len(VV)).tolist()
                VV += v.tolist()
        o = obj(nz, np.array(VV) * 1000, FF, M[mt], gladko=False)
        if war[0] == "sciany":
            c = pudlo("nic", (90000, 0, 0, 90100, 100, 100), M["tynkw"], r=0)
            b = o.modifiers.new("Suma", "BOOLEAN")
            b.operation, b.object, b.solver, b.use_self = "DIFFERENCE", c, "EXACT", True
            utrwal(o)
            bpy.data.objects.remove(c)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
        bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges)
        for co, no in [((x, 0, 0), (1, 0, 0)) for x in S["x"]] + [((0, y, 0), (0, 1, 0)) for y in S["y"]] + [((0, 0, z), (0, 0, 1)) for z in (.001, 2.7995)]:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
        zle, wid = [], set()
        for q in bm.faces:
            q.normal_update()
            c = q.calc_center_median()
            k = tuple(round(t, 3) for t in c) + (round(q.calc_area(), 4),)
            ok = w(c + q.normal * .006) and not w(c - q.normal * .006) or w(c + q.normal * .006) and war[0] == "sciany" and .001 < c.z < 2.7995
            if war[0] == "stropy":
                ok = q.normal.z < -.9 and w(c - Vector((0, 0, .01))) and not (c.x > 9.2705 and c.y < -11.6 and c.x < 9.27)
            elif abs(q.normal.z) > .5 and c.z > 2.7:
                ok = False
            if not ok or k in wid:
                zle.append(q)
            wid.add(k)
        bmesh.ops.delete(bm, geom=zle, context="FACES")
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
        pr = {}
        for q in bm.faces:
            q.normal_update()
            for x in q.verts:
                if not any(q.normal.dot(m) > .9 for m in pr.setdefault(x, [])):
                    pr[x].append(q.normal.copy())
        for x, N in pr.items():
            x.co += sum(N, Vector()) * .001
        bm.to_mesh(o.data)
        bm.free()
        o["info"], o["w"], o["k"] = ("Tynk wewnętrzny NCS S 1502-Y50R", "sciany", 0) if war[0] == "sciany" else ("Sufit: strop tynkowany, malowany", "stropy", 0)
        uv(o)
        o["lm"], o["pak"] = 1, pak
        if S["pom"]:
            o["pom"] = S["pom"]
        L.append(o)
        print("łupina", nz, len(o.data.polygons), "lic")
    for pocz, mt in S["podl"].items():
        for e in J["el"]:
            if e["n"].startswith(pocz) and e["w"] == "podlogi":
                o = obj(pocz, V[e["v"][0]:sum(e["v"])] * 1000, F[e["f"][0]:sum(e["f"])], M[mt], gladko=False)
                o["info"], o["w"], o["k"], o["lm"], o["pak"], o["pom"] = e["n"], "podlogi", 0, 1, pak, e["p"]
                uv(o)
                L.append(o)
    return L


def lupina_auto(M, pak):
    """Tynk, sufit ze skosami i posadzka pokoju: wszystkie lica przegród przecięte ze sobą i z obrysem pokoju, zostają te, które widać z wnętrza (promienie do punktów w pokoju). Lica przesunięte 1 mm do środka."""
    from mathutils.bvhtree import BVHTree
    sys.path.append(str(R / ".venv/Lib/site-packages"))                       # shapely ze środowiska projektu; numpy zostaje z Blendera
    from shapely.geometry import Point, Polygon, box as pr
    from shapely.ops import unary_union
    S, J = STREFY[pak], json.loads((BUD / "dom.json").read_text("utf8"))
    V, F = np.fromfile(BUD / "dom.v.bin", "f4").reshape(-1, 3), np.fromfile(BUD / "dom.f.bin", "u4").reshape(-1, 3)
    PK = [p for p in J["pokoje"] if p["id"] in S["poms"]]
    P0 = unary_union([Polygon(p["obrys"]).buffer(0) for p in PK])
    z0, z1 = PK[0]["z"][0], max(p["z"][1] for p in PK)
    kond = 1 if z0 > 2 else 0
    P = P0.buffer(.004, join_style=2)
    for e in J["el"]:                                                       # ościeża okien i przejść
        if e["k"] == kond and e["w"] == "stolarka" and e["m"] not in ("szklo",) and e["n"][0] in "OD":
            v = V[e["v"][0]:sum(e["v"])]
            a, b = v.min(0), v.max(0)
            os_ = 0 if b[0] - a[0] < b[1] - a[1] else 1
            for s in (-.3, .3) if e["n"][0] == "O" else ():
                q = [a[0], a[1], b[0], b[1]]
                q[os_ if s < 0 else os_ + 2] += s
                r = pr(*q)
                if r.intersection(P0).area > .002:
                    P = P.union(r.buffer(.006, join_style=2))
    KAT = {}
    for e in J["el"]:
        v = V[e["v"][0]:sum(e["v"])]
        a, b = v.min(0), v.max(0)
        if b[0] < P.bounds[0] - .05 or a[0] > P.bounds[2] + .05 or b[1] < P.bounds[1] - .05 or a[1] > P.bounds[3] + .05 or e["m"] in ("elewacja", "blacha", "papa", "szklo") or e.get("dyn"):
            continue
        kat = "tynk" if e["w"] == "sciany" and e["k"] == kond and b[2] > z0 + .1 and "fundament" not in e["n"] and not e["n"].startswith("ZG-") else "sufit" if e["w"] == "stropy" and (kond == 0 and e["n"].startswith("STROP-0") or kond == 1 and e["n"].startswith(("OCI", "SUF"))) else None
        if e["w"] == "podlogi" and any(e["n"].startswith(q) for q in S["podl"]):
            m = next(m for q, m in S["podl"].items() if e["n"].startswith(q))
            if kond == 0 or (e["m"] == "gres") == (m == "gres"):
                kat = "podl " + m
        if kat:
            KAT.setdefault(kat, []).append((v, F[e["f"][0]:sum(e["f"])], e["n"]))
    nazwy = list(KAT)
    VV, FF, MI, n = [], [], [], 0
    for j, k in enumerate(nazwy):
        for v, f, _ in KAT[k]:
            VV.append(v)
            FF.append(f + n)
            MI += [j] * len(f)
            n += len(v)
    o = obj("łupina " + pak, np.concatenate(VV) * 1000, np.concatenate(FF), M["tynkw"], gladko=False)
    mt = {"tynk": M["tynkw"], "sufit": M["sufit"]}
    for k in nazwy[1:] if nazwy else []:
        o.data.materials.append(M["tynkw"])
    o.data.polygons.foreach_set("material_index", MI)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
    X, Y = set(), set()
    for g in (P.geoms if P.geom_type == "MultiPolygon" else [P]):
        for r in (g.exterior, *g.interiors):
            for x, y in r.coords:
                X.add(round(x, 3))
                Y.add(round(y, 3))
    for co, no in [((x, 0, 0), (1, 0, 0)) for x in X] + [((0, y, 0), (0, 1, 0)) for y in Y]:
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, dist=1e-4)
    PB = P.buffer(.02, join_style=2)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not PB.contains(Point(f.calc_center_median()[:2])) or not z0 - .05 < f.calc_center_median().z < z1 + 1.2], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.intersect(mode="SELECT", separate_mode="NONE", solver="EXACT")
    bpy.ops.object.mode_set(mode="OBJECT")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    T = BVHTree.FromBMesh(bm)
    PT = []
    for p in PK:
        g, b = Polygon(p["obrys"]).buffer(-.12), p["b"]
        for x in np.linspace(b[0], b[2], 9)[1:-1]:
            for y in np.linspace(b[1], b[3], 9)[1:-1]:
                if g.contains(Point(x, y)):
                    PT += [Vector((x, y, z0 + h)) for h in (.35, 1.3, 2.2)]
    PT = [q for q in PT if (h := T.ray_cast(q, Vector((.13, .21, .97))))[0] is not None and h[1].z < 0]      # punkty w świetle pokoju: nad nimi spód sufitu
    zle, wid = [], set()
    for f in bm.faces:
        c, k = f.calc_center_median(), nazwy[f.material_index]
        kl = tuple(round(t, 3) for t in c) + (round(f.calc_area(), 4),)
        ok = False
        if kl not in wid and PB.contains(Point(c[:2])) and not (k.startswith("podl") and f.normal.z < .9) and not (k == "tynk" and abs(f.normal.z) > .5 and c.z < z0 + .05):
            s = c + f.normal * .004
            for q in sorted(PT, key=lambda q: (q - c).length_squared)[::max(1, len(PT) // 40)]:
                d = q - s
                if d.dot(f.normal) > .001 and T.ray_cast(s, d.normalized(), d.length)[0] is None:
                    ok = True
                    break
        if ok:
            wid.add(kl)
        else:
            zle.append(f)
    bmesh.ops.delete(bm, geom=zle, context="FACES")
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=3e-4)
    bmesh.ops.dissolve_limit(bm, angle_limit=.01, verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    pr_ = {}
    for q in bm.faces:
        q.normal_update()
        for x in q.verts:
            if not any(q.normal.dot(m) > .9 for m in pr_.setdefault(x, [])):
                pr_[x].append(q.normal.copy())
    for x, N in pr_.items():
        x.co += sum(N, Vector()) * .001
    bm.to_mesh(o.data)
    bm.free()
    W = []
    for j, k in enumerate(nazwy):
        q = o.copy()
        q.data = o.data.copy()
        bpy.context.collection.objects.link(q)
        bm = bmesh.new()
        bm.from_mesh(q.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != j], context="FACES")
        for f in bm.faces:
            f.material_index = 0
        bm.to_mesh(q.data)
        bm.free()
        if not len(q.data.polygons):
            bpy.data.objects.remove(q)
            continue
        q.data.materials.clear()
        q.data.materials.append(mt.get(k) or (mat("Posadzka PU-G jasnoszara", kol="C2C3C1", szorst=.38) if k == "podl pu" else M[k[5:]]))
        op = KAT[k][0][2] if k.startswith("podl") else ""
        q.name = f"{k} {pak}"
        q["info"] = "Tynk wewnętrzny NCS S 1502-Y50R" if k == "tynk" else ("Sufit: strop tynkowany, malowany" if kond == 0 else "Sufit i skosy: płyta GK, malowana") if k == "sufit" else "P3 panele laminowane, jak w pokojach (P-316)" if op.startswith("POS-1.02") else op
        q["w"], q["k"], q["lm"], q["pak"], q["pom"] = {"tynk": "sciany", "sufit": "stropy"}.get(k, "podlogi"), kond, 1, pak, S["pom"]
        uv(q)
        W.append(q)
        print("łupina", pak, k, len(q.data.polygons), "lic", round(sum(p.area for p in q.data.polygons), 1), "m²", flush=True)
    bpy.data.objects.remove(o)
    return W


def zloz():
    M = nowa()
    sc = bpy.context.scene
    KOL = {}
    for n in ("Architecture", "Structural Elements", "Interior", "Furniture", "Kitchen", "Bathroom", "Lighting", "Electrical", "Plumbing", "HVAC", "Garden", "Vegetation", "Terrain", "Decorative Assets"):
        KOL[n] = bpy.data.collections.new(n)
        sc.collection.children.link(KOL[n])
    for o in powloka(M) + [o for p in STREFY if "reg" in STREFY[p] or "auto" in STREFY[p] for o in (lupina if "reg" in STREFY[p] else lupina_auto)(M, p)]:
        KOL["Architecture"].objects.link(o)
        sc.collection.objects.unlink(o)
    src = {}
    for n in {u[0] for u in UKLAD}:
        with bpy.data.libraries.load(str(BIB / f"{n}.blend")) as (a, b):
            b.collections = [n.split("/")[-1]]
        src[n] = list(b.collections[0].objects)
        bpy.data.collections.remove(b.collections[0])
    wlasne = {}                                                              # wspólne materiały: jeden blok na nazwę
    for o in [q for L in src.values() for q in L]:
        for i, m in enumerate(o.data.materials):
            baza = m.name.rsplit(".", 1)[0] if m.name[-4:-3] == "." else m.name
            wlasne.setdefault(baza, bpy.data.materials.get(baza) or m)
            o.data.materials[i] = wlasne[baza]
    uz = set()
    for n, x, y, z, k, pak in UKLAD:
        gr, naz = n.split("/")
        kol = KOL["Furniture" if gr == "salon" and naz not in ("kominek", "karnisz", "wazon", "ksiazki", "obrazy", "fikus") else "Decorative Assets" if naz in ("wazon", "ksiazki", "obrazy", "fikus") else "Terrain" if naz == "sciolka" else KOLEKCJE[gr]]
        for o in src[n]:
            q = o if o.name not in uz else o.copy()
            if q is not o:
                q.data = o.data.copy()                                       # osobna siatka: każda sztuka ma swoje miejsce w mapie światła
            uz.add(o.name)
            nt = sum(len(f.vertices) - 2 for f in q.data.polygons)
            if q is o and pak not in ("rosl", "dzienna", "sypialnia") and gr not in ("osprzet", "pokoje") and nt > 5000 and naz not in ("fikus", "sciolka"):      # do przeglądarki: gęste miękkie bryły ok. 4 razy lżejsze
                d = q.modifiers.new("Lżejsza", "DECIMATE")
                d.ratio = max(.22, 5000 / nt)
            if q is o and naz == "lozko" and nt > 12000:
                d = q.modifiers.new("Lżejsza", "DECIMATE")
                d.ratio = max(.3, 12000 / nt)
            q.location, q.rotation_euler = Vector((x, y, z)) * MM, (0, 0, math.radians(k))
            q["pak"] = pak
            if q.data.materials[0].get("zestaw") in ("zaslona", "zaslona_j", "zaslona_s") or q.get("roslina"):
                q["lm"] = 0                                                # cienka tkanina oglądana z obu stron: światło z sond
            if gr == "salon":
                q["info"], q["w"], q["k"] = INFO[naz], "wyposazenie", 0
            kol.objects.link(q)
    bpy.context.view_layer.update()
    for o in list(sc.collection.all_objects):
        if o.modifiers:
            utrwal(o)
    print("trójkąty", {p: sum(len(f.vertices) - 2 for o in sc.collection.all_objects if o.get("pak") == p for f in o.data.polygons) for p in (*STREFY, "zewn")})


def siatka_uv(pak, px):
    """UV1 mapy światła: rozwinięcie każdej bryły, wyrównanie skali, wspólne ułożenie w atlasie."""
    L = [o for o in bpy.context.scene.collection.all_objects if o.get("pak") == pak and o.get("lm") and not any(m.get("szklo") for m in o.data.materials)]
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:
        me = o.data
        if "UV1" not in me.uv_layers:
            me.uv_layers.new(name="UV1")
        me.uv_layers.active = me.uv_layers["UV1"]
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(68), island_margin=0, area_weight=.2, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", margin_method="FRACTION", margin=3 / px, shape_method="AABB")
    bpy.ops.object.mode_set(mode="OBJECT")
    a = 0
    for o in L:
        me = o.data
        n = len(me.loops)
        u = np.empty(n * 2, "f4")
        me.uv_layers["UV1"].data.foreach_get("uv", u)
        me.uv_layers["UV1"].data.foreach_set("uv", np.clip(u, 0, 1))
        me.uv_layers.active = me.uv_layers["UV0"]
        a += sum(p.area for p in me.polygons)
    print(f"UV1 {pak}: {len(L)} obiektów, {a:.0f} m²")


if __name__ == "__main__":
    import time
    t = time.time()
    zloz()
    print("złożone", round(time.time() - t, 1), "s")
    for p, px in (*((p, q["px"]) for p, q in STREFY.items()), ("zewn", 2048)):
        siatka_uv(p, px)
        print("UV", p, round(time.time() - t, 1), "s")
    cel = BIB.parent / "sceny/pilotaz.blend"
    cel.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    wywroc(bpy.context.scene.collection.all_objects)
    podziel(bpy.context.scene.collection.all_objects)
    bpy.ops.wm.save_as_mainfile(filepath=str(cel), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    print("SCENA", len(bpy.data.objects), "obiektów", round(cel.stat().st_size / 1e6, 1), "MB", round(time.time() - t, 1), "s")
