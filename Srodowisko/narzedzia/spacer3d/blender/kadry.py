# -*- coding: utf-8 -*-
"""Kadry kontrolne sceny pilotażu z wysokości oczu (Cycles). Użycie: -- katalog kadr [kadr …]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403

KADRY = dict(wejscie=((11.8, 1.2, 1.6), (10.6, -4.6, 1.5), 24), brama=((3.2, 7.5, 1.6), (4.5, -1, 1.7), 24), zach=((-9.5, -4.0, 1.7), (2.3, -8.3, 3.4), 24), wsch=((26, -8, 1.7), (17.9, -9.5, 3.0), 24), dachpn=((9, 9, 9.5), (9, -6, 5.5), 35), garaz=((3.4, -6.2, 1.6), (3.0, 0, 1.4), 18), salon=((12.9, -13.6, 1.55), (10.0, -16.4, .75), 20), tv=((9.75, -13.7, 1.5), (13.4, -15.4, 1.0), 20), taras=((1.0, -21.5, 1.6), (7.5, -14.5, 1.6), 22), okno=((11.4, -14.6, 1.2), (11.5, -17.4, 1.0), 20), sciana=((12.6, -14.0, 1.6), (9.3, -13.6, 1.6), 20), front=((14.5, -30.5, 1.65), (11.5, -14, 3.0), 26), dach=((-4, -27, 11), (9, -10, 4), 30))
kat, L = ARG[0], ARG[1:] or list(KADRY)
bpy.ops.wm.open_mainfile(filepath=str(BIB.parent / "sceny/pilotaz.blend"))
s = bpy.context.scene
s.render.engine = "CYCLES"
c = bpy.context.preferences.addons["cycles"].preferences
c.compute_device_type = "CUDA"
c.get_devices()
for d in c.devices:
    d.use = d.type == "CUDA"
s.cycles.device, s.cycles.samples, s.cycles.use_denoising = "GPU", 96, True
s.cycles.denoiser = "OPENIMAGEDENOISE"
s.render.resolution_x, s.render.resolution_y = 1200, 750
s.view_settings.view_transform = "AgX"
s.world = s.world or bpy.data.worlds.new("w")
s.world.use_nodes = True
b = s.world.node_tree.nodes.get("Background") or s.world.node_tree.nodes.new("ShaderNodeBackground")
b.inputs[0].default_value, b.inputs[1].default_value = (.62, .76, 1, 1), 1.1
sl = bpy.data.objects.new("slonce", bpy.data.lights.new("slonce", "SUN"))
sl.data.energy, sl.data.angle, sl.data.color = 4.2, .009, (1, .93, .82)
sl.rotation_euler = (math.radians(48), 0, math.radians(-38))
s.collection.objects.link(sl)
k = bpy.data.objects.new("kam", bpy.data.cameras.new("kam"))
s.collection.objects.link(k)
s.camera = k
s.render.image_settings.file_format = "JPEG"
for n in L:
    p, q, f = KADRY[n]
    k.location, k.data.lens = p, f
    k.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    s.view_settings.exposure = 1.6 if n in ("salon", "tv", "okno", "sciana") else -.1
    s.render.filepath = f"{kat}/k_{n}.jpg"
    bpy.ops.render.render(write_still=True)
