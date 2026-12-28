# -*- coding: utf-8 -*-
"""Podgląd modeli biblioteki na neutralnym tle (Cycles, CUDA). -- plik wynikowy.png grupa/nazwa [az el] …"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

wyn, L = ARG[0], ARG[1:]
import numpy as np  # noqa: E402
KAF = []
bpy.ops.wm.read_factory_settings(use_empty=True)
pr = bpy.context.preferences.addons["cycles"].preferences
pr.compute_device_type = "CUDA"
pr.get_devices()
for d in pr.devices:
    d.use = d.type == "CUDA"
for q in L:
    n, az, el, zm = (q.split(":") + ["", "", ""])[:4]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "CYCLES", "GPU", 48, True
    s.render.resolution_x, s.render.resolution_y = 760, 560
    s.view_settings.view_transform = "AgX"
    for x in n.split("+"):
        with bpy.data.libraries.load(str(BIB / f"{x}.blend")) as (a, b):
            b.collections = [x.split("/")[-1]]
        for c in b.collections:
            s.collection.children.link(c)
    P = [o.matrix_world @ Vector(v) for o in s.collection.all_objects for v in o.bound_box]
    lo, hi = [Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max)]
    c, r = (lo + hi) / 2, (hi - lo).length / 2
    az, el = math.radians(float(az or 215)), math.radians(float(el or 22))
    k = bpy.data.objects.new("k", bpy.data.cameras.new("k"))
    k.data.lens, k.data.clip_end = 60, 1000
    s.collection.objects.link(k)
    k.location = c + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * r * 3.6 * float(zm or 1)
    k.rotation_euler = (k.location - c).to_track_quat("Z", "Y").to_euler()
    s.camera = k
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    bg = next(x for x in w.node_tree.nodes if x.type == "BACKGROUND")
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.75, .8, .88, 1), .7
    l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    l.data.energy, l.data.angle = 3.2, .1
    l.rotation_euler = (math.radians(48), 0, az + math.radians(130))
    s.collection.objects.link(l)
    me = bpy.data.meshes.new("p")
    me.from_pydata([(-30, -30, lo.z - .001), (30, -30, lo.z - .001), (30, 30, lo.z - .001), (-30, 30, lo.z - .001)], [], [(0, 1, 2, 3)])
    s.collection.objects.link(bpy.data.objects.new("p", me))
    s.render.filepath = str(Path(wyn).with_suffix("")) + f"_{len(KAF)}.png"
    bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(s.render.filepath)
    KAF.append(np.array(i.pixels[:]).reshape(560, 760, 4)[::-1])
kol = 3
W = np.ones((-(-len(KAF) // kol) * 560, kol * 760, 4))
for i, a in enumerate(KAF):
    W[i // kol * 560:(i // kol + 1) * 560, i % kol * 760:(i % kol + 1) * 760] = a
o = bpy.data.images.new("w", W.shape[1], W.shape[0])
o.pixels = W[::-1].ravel().tolist()
o.filepath_raw, o.file_format = wyn, "JPEG"
o.save()
