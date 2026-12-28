# -*- coding: utf-8 -*-
"""Scena → surowe GLB (_build/spacer3d/glb): salon, zewn, rosliny. Siatki łączone wg materiału, warstwy i ruchomego skrzydła;
w extras: w, k, dyn, lm oraz el = [[opis, pierwszy trójkąt], …] do wskazywania elementów."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

KAT = BUD / "glb"
KAT.mkdir(exist_ok=True)


def glb(nazwa, L, **k):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:
        o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
    bpy.ops.export_scene.gltf(filepath=str(KAT / f"{nazwa}.glb"), export_format="GLB", use_selection=True, export_yup=True, export_apply=False, export_extras=True, export_animations=False, export_skins=False, export_morph=False,
                              export_lights=False, export_cameras=False, export_texcoords=True, export_normals=True, export_tangents=False, export_image_format="AUTO", **k)
    print("GLB", nazwa, len(L), "siatek", round((KAT / f"{nazwa}.glb").stat().st_size / 1e6, 1), "MB", flush=True)


def pilot():
    bpy.ops.wm.open_mainfile(filepath=str(BIB.parent / "sceny/pilotaz.blend"))
    s = bpy.context.scene
    for pak in ("salon", "zewn"):
        G = {}
        for o in s.collection.all_objects:
            if o.type != "MESH" or o.get("pak") != pak:
                continue
            szk = any(m.get("szklo") for m in o.data.materials)
            lm = int(bool(o.get("lm")) and not szk and not o.name.startswith(("maskownica", "szyna")))      # maskownica karnisza: w mapie za ciemna i plamista, światło z sond
            if "UV1" not in o.data.uv_layers:
                o.data.uv_layers.new(name="UV1")
            G.setdefault((o.data.materials[0].name, o["w"], int(o["k"]), o.get("dyn", ""), lm), []).append(o)
        W = []
        for (m, w, k, dyn, lm), L in G.items():
            L.sort(key=lambda o: (o["info"], o.name))
            el, n = [], 0
            for o in L:
                o.data = o.data.copy() if o.data.users > 1 else o.data
                for u in list(o.data.uv_layers):
                    if u.name not in ("UV0", "UV1"):
                        o.data.uv_layers.remove(u)
                if o.data.uv_layers[0].name != "UV0":
                    raise SystemExit("kolejność UV: " + o.name)
                if not el or el[-1][0] != o["info"]:
                    el.append([o["info"], n])
                n += sum(len(p.vertices) - 2 for p in o.data.polygons)
            bpy.ops.object.select_all(action="DESELECT")
            for o in L:
                o.select_set(True)
            a = L[0]
            bpy.context.view_layer.objects.active = a
            if len(L) > 1:
                bpy.ops.object.join()
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            for q in list(a.keys()):
                del a[q]
            a["w"], a["k"], a["lm"], a["el"], a["pak"] = w, k, lm, json.dumps(el, ensure_ascii=False), pak
            if dyn:
                a["dyn"] = dyn
            a.name = f"{pak}|{m}|{k}" + (f"|{dyn[:2]}" if dyn else "")
            if m == a.data.materials[0].name and lm == 0:
                a.data.uv_layers.remove(a.data.uv_layers["UV1"])
            W.append(a)
        glb(pak, W)


def flora():
    bpy.ops.wm.open_mainfile(filepath=str(BIB / "rabata/rosliny.blend"))
    L = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in L:
        if not o.users_collection:
            bpy.context.scene.collection.objects.link(o)
        while o.data.uv_layers:
            o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.materials.clear()
        o.data.materials.append(bpy.data.materials.get("roślina") or bpy.data.materials.new("roślina"))
        o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), "i4"))
        o.location = 0, 0, 0
    glb("rosliny", L, export_vertex_color="ACTIVE", export_all_vertex_colors=False)


{"pilot": pilot, "flora": flora}[ARG[0]]()
