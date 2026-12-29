# -*- coding: utf-8 -*-
"""Kontrola wypału: odkryte powierzchnie ścian, sufitów i posadzek bez światła na żadnej mapie (zły podział wielokąta na trójkąty, zasłonięte wyspy).
blender -b --factory-startup -P blender/dziury.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
from strefy import STREFY  # noqa: E402

bpy.ops.wm.open_mainfile(filepath=str(BIB.parent / "sceny/pilotaz.blend"))
LM = Path(__file__).resolve().parents[3] / "_build/spacer3d/lm"
dg, s, los, ZLE = bpy.context.evaluated_depsgraph_get(), bpy.context.scene, np.random.default_rng(1), 0
for pak in [p for p, q in STREFY.items() if "auto" in q]:                       # pozostałe łupiny są modelowane ręcznie
    M = [np.load(p).astype("f4").mean(2) for p in LM.glob(f"{pak}_ob_*.npy")] + [np.load(LM / f"{pak}_niebo.npy").astype("f4").mean(2)]
    for o in s.collection.all_objects:
        if o.type != "MESH" or o.get("pak") != pak or not o.name.startswith(("tynk", "sufit", "podl")):
            continue
        d = o.data
        d.calc_loop_triangles()
        uv, mw, w = d.uv_layers["UV1"].data, o.matrix_world, {}
        for t in d.loop_triangles:
            for _ in range(min(400, int(t.area * 150))):
                a, b = los.random(2)
                a, b = (1 - a, 1 - b) if a + b > 1 else (a, b)
                k = (1 - a - b, a, b)
                u = sum((uv[l].uv * q for l, q in zip(t.loops, k)), Vector((0, 0)))
                if max(m[int(u.y * m.shape[0]) % m.shape[0], int(u.x * m.shape[0]) % m.shape[0]] for m in M) > 2e-5:
                    continue
                p, n = mw @ sum((d.vertices[v].co * q for v, q in zip(t.vertices, k)), Vector()), t.normal
                wolne = 0
                for _ in range(8):
                    r = (n + Vector(los.normal(size=3)).normalized() * .9).normalized()
                    h, q, *_r = s.ray_cast(dg, p + n * .003, r)
                    wolne += not h or (q - p).length > .4
                if wolne >= 6:
                    w.setdefault(t.polygon_index, []).append(p)
        for i, L in w.items():
            if len(L) > 5:
                ZLE += 1
                print("ZLE", o.name, "ścianka", i, "ok. m²", round(len(L) / 150, 2), "w", [round(x, 2) for x in sum(L, Vector()) / len(L)], flush=True)
print("dziury w wypale:", ZLE or "brak")
