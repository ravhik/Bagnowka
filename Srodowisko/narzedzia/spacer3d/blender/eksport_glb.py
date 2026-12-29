# -*- coding: utf-8 -*-
"""Scena → surowe GLB (_build/spacer3d/glb): salon, zewn, rosliny. Siatki łączone wg materiału, warstwy i ruchomego skrzydła;
w extras: w, k, dyn, lm oraz el = [[opis, pierwszy trójkąt], …] do wskazywania elementów."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
import smart  # noqa: E402
from strefy import STREFY  # noqa: E402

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
    for o in list(s.collection.all_objects):                                 # jedna siatka = jeden materiał, inaczej GLTFLoader gubi opis elementu
        if o.type == "MESH" and o.get("pak") and len({p.material_index for p in o.data.polygons}) > 1:
            bpy.ops.object.select_all(action="DESELECT")
            o.data = o.data.copy() if o.data.users > 1 else o.data
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.mesh.separate(type="MATERIAL")
            bpy.ops.object.mode_set(mode="OBJECT")
            for c in list(bpy.context.selected_objects):
                m = c.data.materials[c.data.polygons[0].material_index]
                c.data.materials.clear()
                c.data.materials.append(m)
    smart.rozdziel(bpy, s.collection.all_objects)
    for pak in (*STREFY, "zewn"):
        if len(ARG) > 1 and pak not in ARG[1:]:
            continue
        G = {}
        for o in s.collection.all_objects:
            if o.type != "MESH" or o.get("pak") != pak:
                continue
            szk = any(m.get("szklo") for m in o.data.materials)
            lm = int(bool(o.get("lm")) and not szk and not o.name.startswith(("maskownica", "szyna")))      # maskownica karnisza: w mapie za ciemna i plamista, światło z sond
            if "UV1" not in o.data.uv_layers:
                o.data.uv_layers.new(name="UV1")
            G.setdefault((o.data.materials[0].name, o["w"], int(o["k"]), o.get("dyn", ""), lm, o.get("ob", "")), []).append(o)
        W = []
        for (m, w, k, dyn, lm, ob), L in G.items():
            L.sort(key=lambda o: (o["info"], o.name))
            op = []                                                          # numer opisu w każdej ściance: join nie zachowuje kolejności obiektów
            for o in L:
                o.data = o.data.copy() if o.data.users > 1 else o.data
                for u in list(o.data.uv_layers):
                    if u.name not in ("UV0", "UV1"):
                        o.data.uv_layers.remove(u)
                if o.data.uv_layers[0].name != "UV0":
                    raise SystemExit("kolejność UV: " + o.name)
                q = (o["info"], o.get("pom", "1.09" if pak == "salon" else None))
                if q not in op:
                    op.append(q)
                o.data.attributes.new("nr_opisu", "INT", "FACE").data.foreach_set("value", np.full(len(o.data.polygons), op.index(q), "i4"))
            bpy.ops.object.select_all(action="DESELECT")
            for o in L:
                o.select_set(True)
            a = L[0]
            bpy.context.view_layer.objects.active = a
            if len(L) > 1:
                bpy.ops.object.join()
            nr, el, n = np.empty(len(a.data.polygons), "i4"), [], 0
            a.data.attributes["nr_opisu"].data.foreach_get("value", nr)
            a.data.attributes.remove(a.data.attributes["nr_opisu"])
            for i, p in zip(nr.tolist(), a.data.polygons):
                if not el or el[-1][3] != i:
                    el.append([op[i][0], n, op[i][1], i])
                n += len(p.vertices) - 2
            el = [q[:3] for q in el]
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            for q in list(a.keys()):
                del a[q]
            a["w"], a["k"], a["lm"], a["el"], a["pak"] = w, k, lm, json.dumps(el, ensure_ascii=False), pak
            if dyn:
                a["dyn"] = dyn
            if ob:
                a["ob"] = ob
            a.name = f"{pak}|{m}|{k}" + (f"|{ob}" if ob else "") + (f"|{dyn[:2]}" if dyn else "")
            if m == a.data.materials[0].name and lm == 0:
                a.data.uv_layers.remove(a.data.uv_layers["UV1"])
            W.append(a)
        if W:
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
