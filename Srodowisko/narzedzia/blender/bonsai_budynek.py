# -*- coding: utf-8 -*-
"""Wczytanie IFC budynku w Bonsai (Blender w tle): gabaryty obiektów do JSON, plik .blend z projektem Bonsai i podglądy z samego IFC.
blender -b -P bonsai_budynek.py -- <plik.ifc> <wynik.json> <katalog podglądów> [plik.blend]"""
import json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]
ifc, wyn, kat = A[0], A[1], Path(A[2])
for mod in ("bl_ext.user_default.bonsai", "bl_ext.blender_org.bonsai"):
    try:
        bpy.ops.preferences.addon_enable(module=mod); break
    except Exception: pass
r = bpy.ops.bim.load_project(filepath=ifc)
import bonsai.tool as tool
f = tool.Ifc.get(); out = {}; EL = {}
for o in bpy.data.objects:
    e = tool.Ifc.get_entity(o)
    if e is None or not (e.is_a("IfcElement") or e.is_a("IfcSpace")) or o.type != "MESH" or not len(o.data.vertices): continue
    bb = [o.matrix_world @ v.co for v in o.data.vertices]; k = getattr(e, "Tag", None) or e.Name; EL[o.name] = (e, k)
    out[k] = dict(cls=e.is_a(), n=len(bb), min=[round(min(b[i] for b in bb) * 1000, 1) for i in range(3)], max=[round(max(b[i] for b in bb) * 1000, 1) for i in range(3)])
Path(wyn).write_text(json.dumps(dict(wynik=str(r), schemat=f.schema, blender=bpy.app.version_string, obiekty=out), ensure_ascii=False), encoding="utf-8")
print("BONSAI", r, f.schema, bpy.app.version_string, len(out), "obiektów", flush=True)
if len(A) > 3: bpy.ops.wm.save_as_mainfile(filepath=A[3]); print("BLEND", A[3], flush=True)
sc = bpy.context.scene
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
s = bpy.data.lights.new("s", "SUN"); s.energy, s.angle = 3.0, math.radians(6); so = bpy.data.objects.new("s", s); so.rotation_euler = (math.radians(48), math.radians(10), math.radians(35)); sc.collection.objects.link(so)
sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "CUDA"; p.get_devices()
for d in p.devices: d.use = d.type == "CUDA"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", 40, True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 1100, 100
cam = bpy.data.cameras.new("k"); cam.lens = 34; k = bpy.data.objects.new("k", cam); sc.collection.objects.link(k); sc.camera = k
pion = lambda e: e.is_a("IfcSpace") or e.is_a("IfcOpeningElement")
KAT = {"elewacja_SW": ((-14, -34, 12), (8.5, -8.5, 2.5), lambda e, t: True), "elewacja_NE": ((33, 16, 12), (8.5, -8.5, 2.5), lambda e, t: True),
       "parter": ((8.6, -30, 24), (8.8, -9.2, 0), lambda e, t: out[t]["min"][2] < 2500 and not e.is_a("IfcCovering") and out[t]["max"][2] < 4300 or t.startswith("POS")),
       "pietro": ((8.6, -30, 26), (9.6, -9.6, 3.2), lambda e, t: not (t.startswith(("SUF", "OCI", "D2")) or e.is_a("IfcMember") or t in ("DN", "DSW", "DSE", "DW", "DE") or t.startswith("O10"))),
       "konstrukcja": ((-13, -33, 13), (8.5, -8.5, 1.6), lambda e, t: e.is_a() in ("IfcFooting", "IfcColumn", "IfcBeam", "IfcMember") or t in ("STROP-0", "SC2", "SC1", "Sc-0.1", "SCHODY", "KOMIN-1"))}
for n, (oko, cel, fn) in KAT.items():
    for o in bpy.data.objects:
        if o.type == "MESH":
            x = EL.get(o.name); o.hide_render = x is None or pion(x[0]) or not fn(x[0], x[1])
    k.location = oko; k.rotation_euler = (Vector(cel) - Vector(oko)).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = str(kat / f"bim_{n}.png"); bpy.ops.render.render(write_still=True); print("PODGLĄD", n, flush=True)
