# -*- coding: utf-8 -*-
"""Uruchomienie e6_viz.py w Blenderze 5.2 (Python 3.13 = Srodowisko/.venv): blender.exe -b -P e6_viz_blender.py -- 01:10,02:10 [--w 1600] [--s 96]."""
import runpy
import sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path[:0] = [str(D)]
sys.path.append(str(D.parents[1] / ".venv" / "Lib" / "site-packages"))
import bpy  # noqa: E402

p = bpy.context.preferences.addons["cycles"].preferences
for typ in ("OPTIX", "CUDA"):
    try:
        p.compute_device_type = typ
        p.get_devices()
        for d in p.devices:
            d.use = d.type == typ
        break
    except TypeError:
        continue
runpy.run_path(str(D / "e6_viz.py"), run_name="__main__")
