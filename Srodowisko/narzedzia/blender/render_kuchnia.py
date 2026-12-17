# -*- coding: utf-8 -*-
"""Wizualizacje kuchni 1.11 (P1) — Cycles. Geometria, oprawy i sceny świetlne z pliku sceny (scena.py); silnik wspólny z render.py.
blender -b --factory-startup -P render_kuchnia.py -- <scena> <katalog> <R01,R02…> [--s próbki] [--w szerokość] [--blend plik.blend] [--szybko]
Dodatkowo: okleina dębowa z fotograficznej tekstury PBR (Poly Haven, CC0) z losowym przesunięciem na każdą płytę, dekoracje z modeli CC0, rzut ortogonalny."""
import sys
from pathlib import Path

_zr = Path(__file__).resolve().parent / "render.py"
exec(compile(_zr.read_text(encoding="utf-8").rsplit("\nmain()", 1)[0], str(_zr), "exec"), globals())
PH = Path(__file__).resolve().parents[2] / "biblioteka/zewnetrzne/polyhaven"

# widok: (opis, oko, cel, ogniskowa mm, pora, scena świetlna, proporcja, ekspozycja EV)
WIDOKI.clear()
WIDOKI.update({
    "R01": ("Kuchnia od strony jadalni", (7520, -10330, 1480), (2900, -11420, 1120), 22, "dzien", None, 1.6, 0.5),
    "R02": ("Główny ciąg roboczy", (4380, -9900, 1500), (2720, -11750, 1120), 19, "dzien", None, 1.6, 0.5),
    "R03": ("Półwysep i wysoka zabudowa", (3780, -12850, 1520), (4760, -9300, 1180), 18, "dzien", None, 1.6, 0.8),
    "R04": ("Strefa kawowa", (3330, -11050, 1440), (2985, -9230, 1380), 33, "dzien", "kawa", 1.25, 0.6),
    "R05": ("Wieczór — scena Gotowanie", (7520, -10330, 1480), (2900, -11420, 1120), 22, "wieczor", "Gotowanie", 1.6, -0.15),
    "R06": ("Wieczór — strefa kawowa i ciąg roboczy, scena Kolacja", (4250, -12350, 1480), (2950, -9500, 1200), 21, "wieczor", "Kolacja", 1.6, 1.65),
    "R07": ("Rzut z góry, ortogonalny", (4850, -10950, 2250), (4850, -10950, 0), 0, "rzut", None, 1.5, 0.0),
    "R08": ("Wnętrza szuflad i segregacja — stan otwarty", (4420, -10080, 1980), (2980, -11900, 640), 20, "dzien", None, 1.45, 0.55),
    "R09": ("Półwysep od strony hokerów", (7150, -12600, 1420), (4900, -11300, 950), 24, "dzien", None, 1.6, 0.6),
})


# ---------------------------------------------------------------- materiały fotograficzne
def okleina(kod, d, kier="z"):
    """Dąb z tekstury 1,83 × 1,83 m; rzut pudełkowy, włókna wzdłuż `kier`, przesunięcie losowe na płytę (atrybut `los`)."""
    m = M(kod)
    K = PH / "oak_veneer_01"
    g, at = m.n("ShaderNodeNewGeometry"), m.n("ShaderNodeAttribute")
    at.attribute_name = "los"
    ad, sk = m.n("ShaderNodeVectorMath", operation="ADD"), m.n("ShaderNodeVectorMath", operation="MULTIPLY")
    sk.inputs[1].default_value = (3.7, 5.1, 2.3)
    m.l(at.outputs["Fac"], sk.inputs[0])
    m.l(g.outputs["Position"], ad.inputs[0])
    m.l(sk.outputs[0], ad.inputs[1])
    mp = m.n("ShaderNodeMapping")
    s = 1 / 1.83
    mp.inputs["Scale"].default_value = (s, s, s)
    if kier == "x":                                                        # blaty i deski: włókna wzdłuż x
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(90))
    m.l(ad.outputs[0], mp.inputs[0])
    obr = {}
    for n, f, cs in (("k", "diff", "sRGB"), ("r", "rough", "Non-Color"), ("n", "nor_gl", "Non-Color")):
        t = m.n("ShaderNodeTexImage", projection="BOX", projection_blend=.02)
        t.image = bpy.data.images.load(str(K / f"oak_veneer_01_{f}_2k.jpg"), check_existing=True)
        t.image.colorspace_settings.name = cs
        m.l(mp.outputs[0], t.inputs[0])
        obr[n] = t
    hs = m.n("ShaderNodeHueSaturation")                                    # dąb lekko przygaszony (E3, K5)
    hs.inputs["Saturation"].default_value, hs.inputs["Value"].default_value = .96, 1.42
    m.l(obr["k"].outputs[0], hs.inputs["Color"])
    zm = m.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    zm.inputs[0].default_value = 1.0
    jr = m.n("ShaderNodeMapRange")
    jr.inputs[3].default_value, jr.inputs[4].default_value = .93, 1.05
    m.l(at.outputs["Fac"], jr.inputs[0])
    m.l(hs.outputs[0], zm.inputs[6])
    m.l(jr.outputs[0], zm.inputs[7])
    kon = m.n("ShaderNodeBrightContrast")
    kon.inputs[2].default_value = -.10
    m.l(zm.outputs[2], kon.inputs[0])
    b = m.n("ShaderNodeBsdfPrincipled")
    ro = m.n("ShaderNodeMapRange")
    ro.inputs[3].default_value, ro.inputs[4].default_value = .38, .68
    m.l(obr["r"].outputs[0], ro.inputs[0])
    m.l(kon.outputs[0], b.inputs["Base Color"])
    m.l(ro.outputs[0], b.inputs["Roughness"])
    bp = m.n("ShaderNodeBump")
    bp.inputs["Strength"].default_value, bp.inputs["Distance"].default_value = .10, .0004
    m.l(obr["r"].outputs[0], bp.inputs["Height"])
    m.l(bp.outputs[0], b.inputs["Normal"])
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


def kwarc(kod, d, polysk):
    """Konglomerat kwarcowy Noble Ivory White: jasne ziarno 1–3 mm, bardzo delikatne obłoki, bez żył."""
    m = M(kod)
    rgb = lin(d["rgb"])
    v = m.rampa(m.szum(m.poz((1, 1, 1)), 1.7, 6, .55), [(.30, rgb * .955), (.52, rgb), (.74, np.clip(rgb * 1.02, 0, 1))])
    vo = m.n("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 330
    m.l(m.poz((1, 1, 1)), vo.inputs["Vector"])
    z = m.rampa(vo.outputs["Color"], [(.0, (.90, .885, .855)), (.22, (.985, .98, .97)), (.80, (1, 1, 1)), (1.0, (1.03, 1.03, 1.03))])
    b = m.bsdf(m.mnoz(v, z, .75), szorst=polysk, powl=.18)
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


def lakier(kod, d):
    """Front lakierowany mat: minimalna struktura, lekki połysk kierunkowy."""
    m = M(kod)
    b = m.bsdf(rgb=lin(d["rgb"]), szorst=.42, wyp=m.szum(m.poz((1, 1, 1)), 700, 2, .5), wyp_s=.02, wyp_d=.0002)
    b.inputs["Specular IOR Level"].default_value = .42
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


_material0 = material


def material(kod, d):
    if d.get("wzor") == "fornir" and (PH / "oak_veneer_01").exists():
        return okleina(kod, d, "x" if kod == "DAB_LITY" else "z")
    if kod in ("B1", "Ś7"):
        return kwarc(kod, d, .16 if kod == "B1" else .20)
    if kod == "F1":
        return lakier(kod, d)
    if kod == "CZ_SZKLO":
        m = M(kod)
        b = m.bsdf(rgb=lin((10, 10, 11)), szorst=.045, powl=.6)
        m.l(b.outputs[0], m.out.inputs[0])
        return m.m
    return _material0(kod, d)


_scena0 = scena


def scena():
    """Scena jak w render.py + atrybut `los` (liczba losowa na część) dla oklein."""
    sc, mats = _scena0()
    rnd = np.random.RandomState(11)
    kol = {}
    for c in info["czesci"]:
        kol.setdefault(c["el"], []).append((c["f"][1] - c["f"][0], float(rnd.rand())))
    for el, cz in kol.items():
        o = bpy.data.objects.get(el)
        if o is None or len(o.data.polygons) != sum(n for n, _ in cz):
            continue
        a = o.data.attributes.new("los", "FLOAT", "FACE")
        a.data.foreach_set("value", np.concatenate([np.full(n, v, np.float32) for n, v in cz]))
    return sc, mats


# ---------------------------------------------------------------- dekoracje z modeli CC0
def model_ph(nazwa, loc, skala=1.0, rot=(0, 0, 0)):
    p = next((PH / nazwa).glob("*.gltf"), None)
    if p is None:
        return []
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(p))
    nowe = [o for o in bpy.data.objects if o not in przed]
    bpy.context.view_layer.update()
    ms = [o for o in nowe if o.type == "MESH"]
    pk = np.array([list(o.matrix_world @ Vector(c)) for o in ms for c in o.bound_box])
    sr, dol = (pk.max(0) + pk.min(0)) / 2, pk.min(0)[2]
    e = bpy.data.objects.new("PH_" + nazwa, None)
    bpy.context.scene.collection.objects.link(e)
    for o in nowe:
        if o.parent is None:
            o.parent = e
            o.location = (o.location.x - sr[0], o.location.y - sr[1], o.location.z - dol)
    e.location, e.rotation_euler, e.scale = loc, rot, (skala,) * 3
    return ms


def dekoracje():
    """Zastępuje uproszczone owoce i deskę modelami skanowanymi; położenia z danych (wyposazenie.yaml)."""
    o = bpy.data.objects.get("K-OWOCE")
    if o is not None and (PH / "food_apple_01").exists():
        me = o.data
        idx = [i for i, s in enumerate(me.materials) if s.name in ("JABLKO", "CYTRYNA")]
        import bmesh
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in idx], context="FACES")
        b.to_mesh(me)
        b.free()
        x, y = (v * MM for v in (info.get("owoce") or (4960, -11420)))
        z = .910
        for dx, dy, dz, r in ((-.058, -.026, .028, .3), (.040, .052, .028, 1.9), (.046, -.046, .028, 3.3), (-.030, .062, .030, 5.2), (.004, .004, .088, 4.1)):
            model_ph("food_apple_01", (x + dx, y + dy, z + dz), .86, (.2 * r, .1, r))
    d = bpy.data.objects.get("K-DESKA")
    if d is not None and (PH / "wooden_cutting_board").exists():
        bpy.data.objects.remove(d)
        model_ph("wooden_cutting_board", (2.985, -11.655, .910), 1.0, (0, 0, math.radians(90)))
    if (PH / "potted_plant_04").exists():
        model_ph("potted_plant_04", (5.36, info["polwysep"][3] * MM - .26 if "polwysep" in info else -11.02, .910), .62, (0, 0, .6))


_otoczenie0 = otoczenie


def otoczenie():
    """Tło poglądowe wg E6 rev. H: od zachodu graby kolumnowe i trawy ozdobne zamiast żywopłotu, taras jako płyta z krawędzią."""
    _otoczenie0()
    for o in [o for o in bpy.data.objects if o.name.startswith(("liscie", "Cube"))]:
        c = np.array([list(o.matrix_world @ Vector(v)) for v in o.bound_box])
        if c[:, 0].max() < -5.0 and c[:, 1].max() - c[:, 1].min() > 20:
            bpy.data.objects.remove(o)
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Cube")]:
        bpy.context.view_layer.update()
        c = np.array([list(o.matrix_world @ Vector(v)) for v in o.bound_box])
        if c[:, 0].max() < -5.0 and c[:, 1].max() - c[:, 1].min() > 20:
            bpy.data.objects.remove(o)
    lm, rd = bpy.data.materials["liscie_zywoplotu"], bpy.data.materials["zywoplot"]
    rnd = np.random.RandomState(8)
    t = bpy.data.materials["taras"]
    for n_ in ("taras", "tarasik"):
        if n_ in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n_])
    for a, b, c, d in ((-1.42, -19.4, 8.83, -13.44), (8.83, -19.4, 18.7, -17.56), (-1.42, -13.44, -.42, .38)):     # E6 rev. H: T_MAIN, T_BAND, WPATH
        bpy.ops.mesh.primitive_cube_add(size=1, location=((a + c) / 2, (b + d) / 2, -.061))
        o = bpy.context.object
        o.scale = (c - a, d - b, .08)
        o.data.materials.append(t)
    n = 5200
    for y in np.arange(-16.2, -4.0, 1.75):
        x, h = -5.15 + rnd.normal(0, .06), 3.1 + rnd.uniform(-.25, .35)
        z = rnd.beta(1.3, 1.15, n) * (h - .35) + .35
        w = (z - .35) / (h - .35)
        r = .44 * np.sin(np.clip(w * 1.02 + .10, 0, 1) * np.pi) ** .55 * (1 - .25 * w)
        a, q = rnd.uniform(0, 6.283, n), np.sqrt(rnd.uniform(.35, 1.05, n))
        P = np.column_stack([x + r * q * np.cos(a), y + r * q * np.sin(a), z]) + rnd.normal(0, .02, (n, 3))
        u, v = rnd.normal(size=(n, 3)), rnd.normal(size=(n, 3))
        u /= np.linalg.norm(u, axis=1)[:, None]
        v -= (v * u).sum(1)[:, None] * u
        v /= np.linalg.norm(v, axis=1)[:, None]
        L = rnd.uniform(.026, .045, (n, 1))
        V = np.stack([P - u * L, P + v * L * .55, P + u * L, P - v * L * .55], 1).reshape(-1, 3)
        me = bpy.data.meshes.new("grab")
        me.from_pydata(V.tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist())
        me.materials.append(lm)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("grab", me))
        bpy.ops.mesh.primitive_cylinder_add(radius=.045, depth=h * .8, location=(x, y, h * .4))
        bpy.context.object.data.materials.append(rd)
    tz = bpy.data.materials["zdzbla"]                                       # trawy ozdobne 60–90 cm między grabami
    K = []
    for y in np.arange(-16.6, -4.0, .42):
        K += [(-4.75 + rnd.normal(0, .08), y + rnd.normal(0, .08)), (-5.35 + rnd.normal(0, .08), y + rnd.normal(0, .1))]
    m = 170
    P = np.repeat(np.array(K), m, 0)
    a, l = rnd.uniform(0, 6.283, len(P)), rnd.uniform(.45, .92, len(P))
    od = rnd.uniform(.05, .42, len(P)) * l
    B = np.column_stack([P + rnd.normal(0, .035, P.shape), np.full(len(P), -.09)])
    S2 = B + np.column_stack([np.cos(a) * od * .45, np.sin(a) * od * .45, l * .75])
    G = B + np.column_stack([np.cos(a) * od, np.sin(a) * od, l * .92])
    w = np.column_stack([-np.sin(a), np.cos(a), np.zeros(len(P))]) * .0035
    V = np.stack([B - w, B + w, S2 + w, S2 - w, G], 1).reshape(-1, 3)
    i = np.arange(len(P)) * 5
    me = bpy.data.meshes.new("trawy")
    me.from_pydata(V.tolist(), [], [tuple(q) for q in np.stack([i, i + 1, i + 2, i + 3], 1).tolist()] + [tuple(q) for q in np.stack([i + 3, i + 2, i + 4], 1).tolist()])
    me.materials.append(tz)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("trawy", me))
    pl = bpy.data.materials.new("ogrodzenie")                               # ogrodzenie panelowe przy granicy zach.
    pl.use_nodes = True
    pl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.035, .038, .042, 1)
    V, F = [], []
    for y in np.arange(-27, 4, .12):
        b = len(V)
        V += [(-5.62, y, 0), (-5.60, y, 0), (-5.60, y + .02, 0), (-5.62, y + .02, 0), (-5.62, y, 1.5), (-5.60, y, 1.5), (-5.60, y + .02, 1.5), (-5.62, y + .02, 1.5)]
        F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 2, b + 3, b + 7, b + 6), (b + 3, b, b + 4, b + 7)]
    me = bpy.data.meshes.new("ogrodzenie")
    me.from_pydata(V, [], F)
    me.materials.append(pl)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("ogrodzenie", me))


# ---------------------------------------------------------------- światło
_swiatla0 = swiatla


def swiatla(sn):
    """Oprawy projektu; LED Ku6 (kącik kawowy) i oświetlenie okapu jako osobne powierzchnie."""
    led = info["led"]
    info["led"] = [l for l in led if l["id"] != "Ku6"]
    col = _swiatla0(sn)
    info["led"] = led
    poz = info["sceny"].get(sn, {})
    led_ku6(poz.get("Ku6", 1.0))
    if poz.get("Ku1b", 1.0) > 0:                                             # okap 2 × 250 lm
        for dy in (-.15, .15):
            d = bpy.data.lights.new("okap", "SPOT")
            d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = 4 * math.pi * 250 * .8 * 1.9 / (2 * math.pi) / 683, tuple(temp(3000)), math.radians(120), 1.0, .025
            o = bpy.data.objects.new("okap", d)
            o.location = (3.035, -12.27 + dy, 1.55)
            col.objects.link(o)
    return col


def led_ku6(p):
    l = next((q for q in info["led"] if q["id"] == "Ku6"), None)
    if l is None or p <= 0:
        return
    (xa, ya), (xb, _) = l["linie"][0]
    d = bpy.data.lights.new("Ku6", "AREA")
    d.shape, d.size, d.size_y = "RECTANGLE", (xb - xa) * MM, .012
    d.energy, d.color = l["lm_m"] * (xb - xa) * MM * p * .8 / 683, tuple(temp(3000))
    o = bpy.data.objects.new("Ku6", d)
    o.location = ((xa + xb) / 2 * MM, ya * MM, 1.551)
    o.rotation_euler = (math.radians(12), 0, 0)                              # lekko w stronę ściany
    bpy.context.scene.collection.objects.link(o)


_swiat0 = swiat


def swiat(pora):
    if pora != "dzien":
        return _swiat0("makieta" if pora == "rzut" else pora)
    _swiat0("dzien")
    o = bpy.data.objects["slonce"]
    az, h = math.radians(243 - 8.2), math.radians(31)                        # popołudnie: azymut geograficzny 243°, układ budynku obrócony o 8,2°
    kier = Vector((math.sin(az) * math.cos(h), math.cos(az) * math.cos(h), math.sin(h)))
    o.rotation_euler = kier.to_track_quat("Z", "Y").to_euler()
    o.data.energy = 40.0


LED_OB = {"KA-COK": "Ku3", "KC-COK": "Ku3", "KW-1": "Ku5", "KK-1": "Ku6", "KK-2": "Ku6", "S-ZABTV": "S4", "K-O6": "J3", "K-O5": "S3", "SCHODY": "J2"}
BALANS.update(R04=4800, R05=3350, R06=3150)
TINTA.update(R06=26, R05=16)
_emisja0 = emisja


def emisja(mats, pora, scena_n, sn=None):
    """Jak w render.py, ale każda taśma i oprawa świeci barwą z danych i poziomem ze sceny (0 % = zgaszona)."""
    _emisja0(mats, pora, scena_n)
    if pora not in ("wieczor", "dzien"):
        return
    poz, cc = info["sceny"].get(sn, {}) if pora == "wieczor" else {}, {q["id"]: cct(q["cct"]) for q in info["oprawy"] + info["led"]}
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        for sl in o.material_slots:
            if sl.material and sl.material.name == "LED":
                i = LED_OB.get(o.name, o.name)
                p = (poz.get(i, 1.0) if pora == "wieczor" else 1.0 if i == "Ku6" and sn == "kawa" else 0.0) if i in cc else 1.0
                m = bpy.data.materials.new(f"LED {i}")
                m.use_nodes = True
                b = m.node_tree.nodes["Principled BSDF"]
                b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.82, .82, .80, 1), .5      # klosz opalowy
                b.inputs["Emission Color"].default_value = (*temp(cc.get(i, 3000)), 1)
                b.inputs["Emission Strength"].default_value = (5.0 if pora == "wieczor" else 2.0) * p
                sl.link = "OBJECT"
                sl.material = m


# ---------------------------------------------------------------- rzut z góry
def rzut_gora():
    """Cięcie +2,25: usunięte elementy nad płaszczyzną, ciemne wypełnienie murów, jasne wypełnienie wysokiej zabudowy."""
    for n in ("STROP", "K-O5", "K-OKAP", "Ku2", "J1", "Poz-0.5", "S1-OG"):
        if n in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[n])
    for o in list(bpy.data.objects):
        if o.type == "MESH" and min((o.matrix_world @ Vector(c)).z for c in o.bound_box) > 2.2:
            bpy.data.objects.remove(o)
    mur, zab, ok_, sz_, sch = (bpy.data.materials.new("poche_" + n) for n in ("mur", "zab", "okna", "szyby", "schody"))
    for m_, c in ((mur, (.030, .030, .032)), (zab, (.50, .345, .20)), (ok_, (.30, .19, .10)), (sz_, (.42, .58, .66)), (sch, (.62, .61, .59))):
        m_.use_nodes = True
        nt = m_.node_tree
        nt.nodes.clear()
        e, u = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeOutputMaterial")
        e.inputs[0].default_value, e.inputs[1].default_value = (*c, 1), 1.15
        nt.links.new(e.outputs[0], u.inputs[0])
    for k, m_, z in (("poche_mury", mur, 2.2440), ("poche_zabudowa", zab, 2.2436), ("poche_okna", ok_, 2.2446), ("poche_szyby", sz_, 2.2444), ("poche_schody", sch, 2.2438)):
        for i, (V, F) in enumerate(info.get(k, [])):
            me = bpy.data.meshes.new(k)
            me.from_pydata([(x * MM, y * MM, z) for x, y in V], [], F)
            me.materials.append(m_)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new(f"{k}{i}", me))


_render0 = render


def render(sc, kod, plik):
    opis, oko, cel, f, pora, sn, prop, ev = WIDOKI[kod]
    if pora != "rzut":
        return _render0(sc, kod, plik)
    WIDOKI[kod] = (opis, oko, (cel[0], cel[1] + .001, cel[2]), 50, "makieta", sn, prop, ev)
    import bpy.types
    cam0 = bpy.data.cameras.new

    def kamera(n):
        c = cam0(n)
        c.type, c.ortho_scale = "ORTHO", 8.4
        return c
    r0 = bpy.ops.render.render
    sc.render.film_transparent = False
    _render_ortho(sc, kod, plik)


def _render_ortho(sc, kod, plik):
    """Kamera ortogonalna 8,4 m szerokości, północ u góry; parametry obrazu zapisane obok (skala do arkusza K-01)."""
    opis, oko, cel, *_r = WIDOKI[kod]
    prop, ev = WIDOKI[kod][6], WIDOKI[kod][7]
    cam = bpy.data.cameras.new(kod)
    cam.type, cam.ortho_scale, cam.clip_start = "ORTHO", 8.4, .001
    o = bpy.data.objects.new(kod, cam)
    o.location, o.rotation_euler = (oko[0] * MM, oko[1] * MM, oko[2] * MM), (0, 0, 0)
    sc.collection.objects.link(o)
    WIDOKI[kod] = (opis, (0, 0, 0), (0, 1, 0), 20, "makieta", None, prop, ev)
    zap = bpy.ops.render.render
    _render0_bez(sc, kod, plik, o, ev, prop)
    (plik.with_suffix(".json")).write_text(json.dumps(dict(srodek=[oko[0], oko[1]], szer_mm=8400, wys_mm=8400 / prop)), encoding="utf-8")


def _render0_bez(sc, kod, plik, kam, ev, prop):
    sc.camera = kam
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = W_, int(W_ / prop), 100
    p = bpy.context.preferences.addons["cycles"].preferences
    p.compute_device_type = "CUDA"
    p.get_devices()
    for d in p.devices:
        d.use = d.type == "CUDA"
    sc.cycles.device = "GPU"
    sc.cycles.samples, sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = S_, True, .01
    sc.cycles.use_denoising, sc.cycles.denoiser = True, "OPENIMAGEDENOISE"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = .25 + ev
    r.image_settings.file_format = "PNG"
    r.filepath = str(plik)
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {kod} -> {plik}", flush=True)


def main():
    WYJ.mkdir(parents=True, exist_ok=True)
    for kod in WID:
        pora, sn = WIDOKI[kod][4], WIDOKI[kod][5]
        sc, mats = scena()
        sc["zrodlo"] = "Srodowisko/dane/*.yaml → scena.py; nie edytować ręcznie"
        if pora == "rzut":
            rzut_gora()
        else:
            otoczenie()
        dekoracje()
        swiat(pora)
        if pora == "wieczor":
            swiatla(sn)
        elif sn == "kawa":                                                   # za dnia zapalony tylko LED kącika
            led_ku6(1.0)
            for q in ("Ku6",):
                bpy.data.objects[q].data.energy *= 2.2                          # względem ekspozycji dziennej
        emisja(mats, {"rzut": "makieta"}.get(pora, pora), sn if sn in ("Film", "Kolacja") else None, sn)
        render(sc, kod, WYJ / f"{arg("--nazwa", "") or kod}.png")
        if arg("--blend", ""):
            bpy.ops.file.pack_all()
            bpy.ops.wm.save_as_mainfile(filepath=arg("--blend", ""))


main()
