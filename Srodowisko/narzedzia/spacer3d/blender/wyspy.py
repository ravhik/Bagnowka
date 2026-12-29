# -*- coding: utf-8 -*-
"""Wyspy map światła: wielokąty UV1 z numerem wyspy → _build/spacer3d/lm/<pak>_wyspy.npz. Uruchamiać po zmianie sceny lub UV1, przed lm_koduj.py.
blender -b --factory-startup -P blender/wyspy.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bl import *  # noqa: E402,F403
from strefy import STREFY  # noqa: E402

bpy.ops.wm.open_mainfile(filepath=str(BIB.parent / "sceny/pilotaz.blend"))
CEL = Path(__file__).resolve().parents[3] / "_build/spacer3d/lm"
for pak in STREFY:
    UV, IL, NR, n0 = [], [], [], 0
    for o in bpy.context.scene.collection.all_objects:
        if o.type != "MESH" or o.get("pak") != pak or "UV1" not in o.data.uv_layers or not o.data.polygons:
            continue
        d = o.data
        u = np.empty(len(d.loops) * 2, "f4")
        d.uv_layers["UV1"].data.foreach_get("uv", u)
        u = u.reshape(-1, 2)
        il = np.empty(len(d.polygons), "i4")
        d.polygons.foreach_get("loop_total", il)
        w = np.empty(len(d.loops), "i4")
        d.loops.foreach_get("vertex_index", w)
        klucz = np.column_stack([w, np.round(u * 1e5).astype("i4")])            # ten sam wierzchołek i to samo UV = ta sama wyspa
        _, id_ = np.unique(klucz, axis=0, return_inverse=True)
        id_ = id_.ravel()
        sc = np.repeat(np.arange(len(il)), il)
        et = np.arange(len(il))
        while True:                                                            # najmniejszy numer ścianki rozchodzi się po wyspie
            m = np.full(id_.max() + 1, len(il))
            np.minimum.at(m, id_, et[sc])
            nw = et.copy()
            np.minimum.at(nw, sc, m[id_])
            nw = np.minimum(nw, nw[nw])
            if (nw == et).all():
                break
            et = nw
        d.calc_loop_triangles()                                                # wielokąty wklęsłe rysowane wprost gubiły powierzchnię
        t = np.empty(len(d.loop_triangles) * 3, "i4")
        d.loop_triangles.foreach_get("loops", t)
        w = np.empty(len(d.loop_triangles), "i4")
        d.loop_triangles.foreach_get("polygon_index", w)
        UV.append(u[t])
        IL.append(np.full(len(w), 3))
        NR.append(et[w] + n0 + 1)
        n0 += len(il)
    np.savez(CEL / f"{pak}_wyspy.npz", uv=np.concatenate(UV), il=np.concatenate(IL), nr=np.concatenate(NR))
    print("wyspy", pak, len(np.unique(np.concatenate(NR))), flush=True)
