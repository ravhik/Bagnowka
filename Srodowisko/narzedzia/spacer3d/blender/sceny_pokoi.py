# -*- coding: utf-8 -*-
"""Sceny zatwierdzonych wizualizacji (pt2/render_*.py) zapisane bez renderowania do _build/spacer3d/sceny/<pokój>.blend; modele_pokoje.py bierze z nich gotowe meble i wyposażenie.
Użycie: blender -b --factory-startup -P sceny_pokoi.py -- <pokój>"""
import collections
import os
import sys
from pathlib import Path

import bpy

R = Path(__file__).resolve().parents[3]
PT2 = R / "narzedzia/pt2"
sys.path[:0] = [str(PT2), str(R / "narzedzia")]
sys.dont_write_bytecode = True
Q = sys.argv[sys.argv.index("--") + 1]
CEL = R / "_build/spacer3d/sceny"
CEL.mkdir(exist_ok=True)
os.chdir(PT2)


def skrypt(nazwa, *arg):
    """Skrypt budujący scenę przy uruchomieniu: ta sama treść, bez zapisu obrazów."""
    sys.argv = [nazwa, "--", *arg]
    k = (PT2 / nazwa).read_text("utf8")
    assert "bpy.ops.render.render(write_still=True)" in k
    exec(compile(k.replace("bpy.ops.render.render(write_still=True)", "None"), str(PT2 / nazwa), "exec"), {"__name__": "__main__", "__file__": str(PT2 / nazwa)})


def modul(nazwa, *arg):
    sys.argv = [nazwa]
    __import__(nazwa).scena(*arg)


{"gabinet": lambda: modul("render_gabinet", "dzien", "dzien"), "lazienka": lambda: modul("render_lazienka", "dzien"), "wc": lambda: modul("render_wc", "dzien"), "hol": lambda: modul("render_komunikacja", "dzien"),
 "garaz": lambda: skrypt("render_garaz.py", "1000", "8"), "techniczne": lambda: skrypt("render_t1.py", "1000", "8", "A")}.get(Q, lambda: None)()
if Q == "pralnia":
    import render_pralnia_w7 as w7
    w6 = w7.w6
    k = (PT2 / "render_pralnia_w6.py").read_text("utf8")
    i = k.index("def render(")
    j = k.find("\nif __name__", i)
    exec(compile(k[i:j if j > 0 else None].replace("bpy.ops.render.render(write_still=True)", "None"), "w6", "exec"), w6.__dict__)
    w7.T.clear()
    w7.T.update(w7.DOM)
    w7.T.update(w7.STAN["a"])
    w6.render("a", 800, 8)
for i in bpy.data.images:                                                    # ścieżki bezwzględne, żeby dało się otworzyć z _build
    if i.filepath:
        i.filepath = bpy.path.abspath(i.filepath)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(CEL / f"{Q}.blend"), compress=True, relative_remap=False)
dg, C = bpy.context.evaluated_depsgraph_get(), collections.defaultdict(lambda: [0, 0])
for o in bpy.context.scene.objects:
    if o.type in ("MESH", "CURVE", "FONT", "SURFACE", "META"):
        me = o.evaluated_get(dg).to_mesh()
        n = sum(len(p.vertices) - 2 for p in me.polygons) if me else 0
        k = o.data.materials[0].name if o.data.materials and o.data.materials[0] else "-"
        C[k][0] += 1
        C[k][1] += n
print("SCENA", Q, len(bpy.context.scene.objects), sum(v[1] for v in C.values()), dict(C), [c.name for c in bpy.data.collections])
