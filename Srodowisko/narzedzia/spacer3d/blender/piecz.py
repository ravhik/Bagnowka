# -*- coding: utf-8 -*-
"""Mapy światła pilotażu (Cycles, CUDA): warstwa nieba (kopuła o radiancji 1, poniżej horyzontu .15, jak zestaw 0 sond) i warstwa lamp salonu.
Wynik: _build/spacer3d/lm/<pak>_niebo.npy i <pak>_ob_<obwód>.npy (jeden plik na obwód światła) = E/π, barwa liniowa. Użycie: -- pak niebo|lampy próbki px"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
import smart  # noqa: E402
from strefy import STREFY  # noqa: E402

PAK, WAR = ARG[0], ARG[1]
PROB, PX = (int(ARG[2]), int(ARG[3])) if len(ARG) > 3 and ARG[2].isdigit() else (STREFY[PAK]["pr"], STREFY[PAK]["px"])
if WAR == "lampy" and PAK != "salon" and PX > 1024 and not (len(ARG) > 3 and ARG[2].isdigit()):   # światło lamp jest miękkie: połowa boku, więcej próbek
    PROB, PX = 192, PX // 2
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=str(BIB.parent / "sceny/pilotaz.blend"))
s = bpy.context.scene
ALB = dict(tynk="e6e1d6", elewacja="efeee8", beton="a5a39e", dab="b98f60", panel="c4a57f", gres="cbc5ba", gres60="b9b7b1", pu="c2c3c1", drewnokon="c9a572", trawnik="5a7434", laka="7a8649", rozchodnik="66733f", kora="4a3426", koraplac="866440", zwir="96918a",
           grys="c8c0b2", ziemia="40302a", piasek="dcc69c", asfalt="58585a", kostka="606163", plyty="adaca8", bloczek="bab9b5", blacha="33393e", papa="55575a")
Z = json.loads((BUD / "pilot.json").read_text("utf8"))["zast"]


def reszta():
    """Pozostały dom i teren jako tło rzucające i odbijające światło (bez szyb i skrzydeł drzwi wewnętrznych)."""
    for n in ("dom", "ogrod"):
        J = json.loads((BUD / f"{n}.json").read_text("utf8"))
        V, F = np.fromfile(BUD / f"{n}.v.bin", "f4").reshape(-1, 3), np.fromfile(BUD / f"{n}.f.bin", "u4").reshape(-1, 3)
        zl, G = set(Z[n]), {}
        for i, e in enumerate(J["el"]):
            if i in zl or e["m"] == "szklo" or e["w"] not in ("sciany", "stropy", "dach", "podlogi", "stolarka", "konstrukcja", "wyposazenie", "ogrod") or e.get("dyn") and e["n"].startswith(("D-", "E06", "E13")):
                continue
            v = V[e["v"][0]:sum(e["v"])]
            if np.linalg.norm(v.max(0) - v.min(0)) > .12:
                G.setdefault(e["m"], []).append((v, F[e["f"][0]:sum(e["f"])]))
        for m, L in G.items():
            o, vv, ff = 0, [], []
            for v, f in L:
                vv.append(v)
                ff.append(f + o)
                o += len(v)
            me = bpy.data.meshes.new("tło " + m)
            me.from_pydata(np.concatenate(vv).tolist(), [], np.concatenate(ff).tolist())
            me.materials.append(mat("tło " + m, kol=ALB.get(m, m[1:7] if m[0] == "#" else "8a8a8a"), szorst=1))
            s.collection.objects.link(bpy.data.objects.new("tło " + m, me))


smart.rozdziel(bpy, s.collection.all_objects)
reszta()
CEL = [o for o in s.collection.all_objects if o.get("pak") == PAK and o.get("lm") and not any(m.get("szklo") or m.name.startswith("Szkło mleczne") for m in o.data.materials)]
for o in list(s.collection.all_objects):
    if o.type == "MESH" and any(m and (m.get("szklo") or m.name.startswith("Szkło mleczne")) for m in o.data.materials) and o not in CEL:      # mleczna szyba przepuszcza światło
        o.hide_render = True
bpy.ops.object.select_all(action="DESELECT")
for o in CEL:
    o.data.uv_layers.active = o.data.uv_layers["UV0"]
    o.select_set(True)
bpy.context.view_layer.objects.active = CEL[0]
bpy.ops.object.join()
o = CEL[0]
# światło
w = s.world = bpy.data.worlds.new("niebo")
w.use_nodes = True
t = w.node_tree
bg = next(n for n in t.nodes if n.type == "BACKGROUND")
if WAR == "niebo":
    c, x, g, a = (t.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath"))
    g.operation, a.operation = "GREATER_THAN", "MULTIPLY_ADD"
    g.inputs[1].default_value, a.inputs[1].default_value, a.inputs[2].default_value = -.02, .85, .15
    t.links.new(c.outputs["Generated"], x.inputs[0])
    t.links.new(x.outputs["Z"], g.inputs[0])
    t.links.new(g.outputs[0], a.inputs[0])
    t.links.new(a.outputs[0], bg.inputs["Strength"])
    bg.inputs["Color"].default_value = (1, 1, 1, 1)
else:
    bg.inputs["Strength"].default_value = 0
    BAR = (1, .76, .50)

    def lampa(n, typ, p, moc, **k):
        l = bpy.data.lights.new(n, typ)
        l.energy, l.color = moc, BAR
        for a, b in k.items():
            if a != "obr":
                setattr(l, a, b)
        q = bpy.data.objects.new(n, l)
        q.location, q.rotation_euler = Vector(p) * MM, k.get("obr", (0, 0, 0))
        s.collection.objects.link(q)
    OBW, LAMP = smart.OB, {}

    def dodaj(k, *a, **b):                                                  # lampa przypisana do obwodu
        n = len(s.collection.objects)
        lampa(k, *a, **b)
        LAMP.setdefault(k, []).append(s.collection.objects[-1] if len(s.collection.objects) > n else None)
    for p, q in STREFY.items():
        for k, (typ, xyz, moc, par) in zip(smart.RECZNE.get(p, []), q["lampy"], strict=True):
            dodaj(k, typ, xyz, moc, **par)
    for k, q in OBW.items():
        for x, y, z, sx, sy, moc, *os_ in q.get("lampy", ()):
            dodaj(k, "AREA", (x, y, z), moc, shape="RECTANGLE", size=sx, size_y=sy, **({"obr": (0, math.pi / 2, 0)} if os_ else {}))
    PUNKTY = [q for q in json.loads((BUD / "dom.json").read_text("utf8"))["punkty"] if q["id"] in smart.PKT]
    for pom, typ, x, y, z, *w in json.loads((BUD / "osprzet.json").read_text("utf8"))["lampy"]:
        if not any("auto" in q and pom in q["poms"] for q in STREFY.values()):
            continue
        k = smart.PKT[min((q for q in PUNKTY if q["p"] == pom), key=lambda q: math.hypot(q["x"] - x / 1000, q["y"] - y / 1000) + (0 if (q["z"] > 1.9) == (z % 3200 > 1900) else 9))["id"]]
        if typ in ("tuba", "oczko"):
            gest = {"2.01": 26, "2.06": 30}.get(pom, 38)
            dodaj(k, "SPOT", (x, y, z - (130 if typ == "tuba" and z < 3000 else 12)), gest, spot_size=2.0, spot_blend=.9, shadow_soft_size=.03)
        elif typ == "tasma":
            dodaj(k, "AREA", (x, y, z - 8), max(w) / 1000 * 7, shape="RECTANGLE", size=w[0] * MM, size_y=w[1] * MM)
        elif typ == "nocna":
            b = next(q["b"] for q in json.loads((BUD / "dom.json").read_text("utf8"))["pokoje"] if q["id"] == pom)
            odl = {(1, 0): x - b[0] * 1000, (-1, 0): b[2] * 1000 - x, (0, 1): y - b[1] * 1000, (0, -1): b[3] * 1000 - y}
            (nx, ny) = min(odl, key=lambda t: abs(odl[t]))                    # najbliższa ściana: światło 60 mm przed ramką
            dodaj(k, "POINT", (x + nx * 60, y + ny * 60, z - 30), 4, shadow_soft_size=.02)
        else:                                                                # oprawy robocze garażu, pralni, kotłowni i strychu
            dodaj(k, "AREA", (x, y, z - 90), 45, shape="DISK", size=.5)
    SWIECI = {}
    for q in list(s.collection.all_objects):                                 # taśmy i klosze w meblach świecą same: ok. 7 W/m, najwyżej 6 W na bryłę (założenie)
        k = q.get("ob") if q.type == "MESH" and q.get("pak") != "zewn" else None
        if k and (k not in LAMP or OBW[k].get("swieci")) and q.data.polygons:
            a, (d0, d1) = sum(f.area for f in q.data.polygons), sorted(q.dimensions)[1:]
            m = mat(f"świeci {q.name}", kol="EFE8DA", emis="FFFFFF", moc=1)
            b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            b.inputs["Emission Color"].default_value = (*BAR, 1)
            q.data = q.data.copy()
            q.data.materials.clear()
            q.data.materials.append(m)
            q.data.polygons.foreach_set("material_index", np.zeros(len(q.data.polygons), "i4"))
            SWIECI.setdefault(k, []).append((b.inputs["Emission Strength"], min(70, min(6, 7 * max(d0 + d1, .3)) / (math.pi * max(a, 1e-4)))))
    print("obwody", {k: (len(LAMP.get(k, ())), len(SWIECI.get(k, ()))) for k in smart.wszystkie(PAK)}, flush=True)

    def tylko(k):
        for q, L in LAMP.items():
            for l in L:
                l.hide_render = q != k
        for q, L in SWIECI.items():
            for wej, moc in L:
                wej.default_value = moc if q == k else 0
s.render.engine = "CYCLES"
c = bpy.context.preferences.addons["cycles"].preferences
c.compute_device_type = "CUDA"
c.get_devices()
for d in c.devices:
    d.use = d.type == "CUDA"
s.cycles.device, s.cycles.samples, s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.use_adaptive_sampling = "CPU" if "--cpu" in ARG else "GPU", PROB, 8, 6, False
s.cycles.sample_clamp_indirect = 6
im = bpy.data.images.new("LM", PX, PX, alpha=False, float_buffer=True)
im.colorspace_settings.name = "Non-Color"
for m in {q.material for q in o.material_slots}:
    n = m.node_tree.nodes.new("ShaderNodeTexImage")
    n.image = im
    m.node_tree.nodes.active = n
    m.use_backface_culling = False
o.data.uv_layers.active = o.data.uv_layers["UV1"]
bpy.ops.object.select_all(action="DESELECT")
o.select_set(True)
bpy.context.view_layer.objects.active = o
b = s.render.bake
b.use_pass_direct = b.use_pass_indirect = True
b.use_pass_color = False
b.margin, b.margin_type, b.use_clear = 6, "EXTEND", True
print("przygotowanie", round(time.time() - t0, 1), "s", flush=True)
def zapisz(WAR):
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, uv_layer="UV1")
    print("wypał", round(time.time() - t0, 1), "s", flush=True)

    # odszumienie OpenImageDenoise w kompozytorze
    KAT = BUD / "lm"
    KAT.mkdir(exist_ok=True)
    GL = bpy.context.scene
    q = bpy.data.scenes.new("odszum")
    bpy.context.window.scene = q
    q.render.resolution_x = q.render.resolution_y = PX
    q.render.resolution_percentage = 100
    kam = bpy.data.objects.new("k", bpy.data.cameras.new("k"))
    q.collection.objects.link(kam)
    q.camera = kam
    im.filepath_raw, im.file_format = str(KAT / f"{PAK}_{WAR}_sz.exr"), "OPEN_EXR"
    im.save()
    g = bpy.data.node_groups.new("odszum", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    ni, nd, no = g.nodes.new("CompositorNodeImage"), g.nodes.new("CompositorNodeDenoise"), g.nodes.new("NodeGroupOutput")
    ni.image = ni_im = bpy.data.images.load(im.filepath_raw)
    ni.image.colorspace_settings.name = "Non-Color"
    g.links.new(ni.outputs[0], nd.inputs[0])
    g.links.new(nd.outputs[0], no.inputs[0])
    q.compositing_node_group = g
    q.render.use_compositing = True
    q.render.engine = "CYCLES"
    q.cycles.samples = 1
    f = q.render.image_settings
    f.file_format, f.color_depth = "OPEN_EXR", "32"
    q.view_settings.view_transform = "Raw" if "Raw" in [i.identifier for i in q.view_settings.bl_rna.properties["view_transform"].enum_items] else q.view_settings.view_transform
    q.render.filepath = str(KAT / f"{PAK}_{WAR}.exr")
    bpy.ops.render.render(write_still=True, scene=q.name)
    r = bpy.data.images.load(q.render.filepath)
    r.colorspace_settings.name = "Non-Color"
    A = np.empty(PX * PX * 4, "f4")
    r.pixels.foreach_get(A)
    A = A.reshape(PX, PX, 4)[:, :, :3]
    S0 = np.empty(PX * PX * 4, "f4")
    im.pixels.foreach_get(S0)
    S0 = S0.reshape(PX, PX, 4)[:, :, :3]
    np.save(KAT / f"{PAK}_{WAR}.npy", A.astype("f2"))
    # posadzka: średnia do kalibracji lamp
    u = np.empty(len(o.data.loops) * 2, "f4")
    o.data.uv_layers["UV1"].data.foreach_get("uv", u)
    u = u.reshape(-1, 2)
    if PAK == "salon":
        P = [p for p in o.data.polygons if p.normal.z > .9 and abs((o.matrix_world @ p.center).z) < .002]
        X = [A[min(PX - 1, int(v * PX)), min(PX - 1, int(q * PX))] for p in P for q, v in [u[list(p.loop_indices)].mean(0)]]
        print("posadzka E/pi", np.mean(X, 0).round(4), len(X))
    print("KONIEC", PAK, WAR, "średnia", A.mean().round(4), "surowa", S0.mean().round(4), "p99", np.percentile(A, [50, 99, 99.9]).round(3), round(time.time() - t0, 1), "s")
    bpy.context.window.scene = GL
    bpy.data.node_groups.remove(g)
    bpy.data.scenes.remove(q)
    for t in (r, ni_im):
        bpy.data.images.remove(t)


if WAR == "niebo":
    zapisz(WAR)
else:
    for k in [a for a in ARG[2:] if a in smart.OB] or smart.wszystkie(PAK):
        tylko(k)
        zapisz("ob_" + k)
