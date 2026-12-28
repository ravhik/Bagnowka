# -*- coding: utf-8 -*-
"""Składa scenę pilotażu z biblioteki modeli, rozkłada UV mapy światła i zapisuje biblioteka/spacer3d/sceny/pilotaz.blend (dołączane .blend zostają nietknięte).
Położenia mebli: scena.json salonu i obrysy z e6.py (przez ogrod.json)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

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
    *[(f"elewacja/{n}", 0, 0, 0, 0, "zewn") for n in ("tynk", "lamele", "dach", "scianka", "rynny", "okna", "wyloty")], *[(f"stolarka/{n}", 0, 0, 0, 0, "zewn") for n in ("okna2", "dz1", "brama", "dachowe", "drzwi")], ("taras/nawierzchnia", 0, 0, 0, 0, "zewn"), ("taras/pergola", 0, 0, 0, 0, "zewn"),
    ("taras/stol", 4095, -16500, ZT, 0, "zewn"), *[("taras/krzeslo", 3095 + 350 + k * 650, -16500 + s * (500 + 225), ZT, 0 if s > 0 else 180, "zewn") for k in range(3) for s in (1, -1)],
    ("taras/kanapa", 8370, -16550, ZT, 0, "zewn"), ("taras/fotel_taras", 7350, -15750, ZT, 90, "zewn"), ("taras/fotel_taras", 7350, -17650, ZT, -90, "zewn"), ("taras/stolik_taras", 7350, -16700, ZT, 0, "zewn"),
    ("taras/krzeslo_tarasik", 13300, -18900, ZT, 0, "zewn"), ("taras/krzeslo_tarasik", 16850, -18900, ZT, 0, "zewn"), ("taras/stolik_tarasik", 13950, -18300, ZT, 0, "zewn"), ("taras/stolik_tarasik", 17600, -18300, ZT, 0, "zewn"),
    ("taras/skrzynia", 5080, -13970, ZT, 0, "zewn"), ("taras/grill", 1150, -14070, ZT, 0, "zewn"), ("taras/jacuzzi", -100, -16760, ZT, 0, "zewn"),
    *[("taras/donica", x, -19080, ZT, 0, "zewn") for x in (-1080, 9450, 18400)], ("rabata/sciolka", 0, 0, 0, 0, "zewn")]
KOLEKCJE = {"salon": "Interior", "elewacja": "Architecture", "stolarka": "Architecture", "taras": "Garden", "rabata": "Vegetation"}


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


def zloz():
    M = nowa()
    sc = bpy.context.scene
    KOL = {}
    for n in ("Architecture", "Structural Elements", "Interior", "Furniture", "Kitchen", "Bathroom", "Lighting", "Electrical", "Plumbing", "HVAC", "Garden", "Vegetation", "Terrain", "Decorative Assets"):
        KOL[n] = bpy.data.collections.new(n)
        sc.collection.children.link(KOL[n])
    for o in powloka(M):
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
            if q is o and pak != "rosl" and nt > 5000 and naz not in ("fikus", "sciolka"):      # do przeglądarki: gęste miękkie bryły ok. 4 razy lżejsze
                d = q.modifiers.new("Lżejsza", "DECIMATE")
                d.ratio = max(.22, 5000 / nt)
            q.location, q.rotation_euler = Vector((x, y, z)) * MM, (0, 0, math.radians(k))
            q["pak"] = pak
            if q.data.materials[0].get("zestaw") == "zaslona":
                q["lm"] = 0                                                # cienka tkanina oglądana z obu stron: światło z sond
            if gr == "salon":
                q["info"], q["w"], q["k"] = INFO[naz], "wyposazenie", 0
            kol.objects.link(q)
    bpy.context.view_layer.update()
    for o in list(sc.collection.all_objects):
        if o.modifiers:
            utrwal(o)
    print("trójkąty", {p: sum(len(f.vertices) - 2 for o in sc.collection.all_objects if o.get("pak") == p for f in o.data.polygons) for p in ("salon", "zewn")})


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
    for p, px in (("salon", 2048), ("zewn", 2048)):
        siatka_uv(p, px)
        print("UV", p, round(time.time() - t, 1), "s")
    cel = BIB.parent / "sceny/pilotaz.blend"
    cel.parent.mkdir(exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(cel), compress=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    print("SCENA", len(bpy.data.objects), "obiektów", round(cel.stat().st_size / 1e6, 1), "MB", round(time.time() - t, 1), "s")
