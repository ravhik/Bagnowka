# -*- coding: utf-8 -*-
"""Wczytanie IFC w Bonsai (Blender w tle), zapis gabarytów obiektów do JSON i podgląd z samego modelu IFC.
blender -b -P bonsai_test.py -- <plik.ifc> <wynik.json> <podglad.png>"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ifc, wyn, png = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.preferences.addon_enable(module="bl_ext.user_default.bonsai")
r = bpy.ops.bim.load_project(filepath=ifc)
import bonsai.tool as tool

f = tool.Ifc.get()
out = {}
for o in bpy.data.objects:
    e = tool.Ifc.get_entity(o)
    if e is None or not e.is_a("IfcElement") and not e.is_a("IfcSpace") or o.type != "MESH" or not len(o.data.vertices):
        continue
    bb = [o.matrix_world @ v.co for v in o.data.vertices]
    out[getattr(e, "Tag", None) or e.Name] = dict(cls=e.is_a(), min=[min(b[i] for b in bb) * 1000 for i in range(3)], max=[max(b[i] for b in bb) * 1000 for i in range(3)])
v = getattr(__import__("bonsai"), "bl_info", {}).get("version", "")
Path(wyn).write_text(json.dumps(dict(wynik=str(r), schemat=f.schema, wersja=str(v), obiekty=out), ensure_ascii=False), encoding="utf-8")
print("BONSAI", r, f.schema, len(out), "obiektów", flush=True)
# podgląd z samego IFC: bez stropu i przestrzeni
sc = bpy.context.scene
for o in bpy.data.objects:
    e = tool.Ifc.get_entity(o)
    if e is not None and (e.is_a("IfcTypeProduct") or e.is_a("IfcSpace") or e.is_a("IfcOpeningElement") or getattr(e, "Tag", "") in ("STROP", "K-O6", "K-O5")):
        o.hide_render = True
cam = bpy.data.cameras.new("k")
cam.lens = 32
k = bpy.data.objects.new("k", cam)
sc.collection.objects.link(k)
k.location = (7.4, -23.5, 14.5)
k.rotation_euler = (Vector((7.7, -12.4, 0)) - k.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = k
s = bpy.data.lights.new("s", "SUN")
s.energy, s.angle = 3.2, math.radians(8)
so = bpy.data.objects.new("s", s)
so.rotation_euler = (math.radians(40), math.radians(16), math.radians(-30))
sc.collection.objects.link(so)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
sc.render.engine = "CYCLES"
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "CUDA"
p.get_devices()
for d in p.devices:
    d.use = d.type == "CUDA"
sc.cycles.device, sc.cycles.samples, sc.cycles.use_denoising = "GPU", 48, True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1600, 1150, 100
sc.render.filepath = png
bpy.ops.render.render(write_still=True)
print("PODGLĄD", png, flush=True)
