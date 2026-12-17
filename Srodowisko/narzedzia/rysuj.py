# -*- coding: utf-8 -*-
"""Generuje arkusze DXF z danych nadrzędnych: rysuj.py [nr…] (domyślnie P4-xx). Konwersja DWG/PDF: CADCraft MCP (zob. skill rysunek-cad)."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka.model import Model
from bagnowka import arkusze, arkusze_stol, sciezki as S
REJ = {"P-A-01": arkusze.a01, "P-A-02": arkusze.a02, "P-W-01": arkusze.w01, "P-W-02": arkusze.w02, "P-M-01": arkusze_stol.m01}
try:
    from bagnowka import arkusze_inst as AI
    REJ.update(AI.REJ)
except ImportError as e:
    if "arkusze_inst" not in str(e): raise
K = {}
from bagnowka import arkusze_kuchnia as AK
K.update({f"K-{i:02d}": getattr(AK, f"k{i:02d}") for i in range(1, 8)})
try:
    from bagnowka import arkusze_kuchnia2 as AK2
    K.update(AK2.REJ)
except ImportError as e:
    if "arkusze_kuchnia2" not in str(e): raise
REJ.update(K)
P2 = {}
import importlib
for n in ("arkusze_p4", "arkusze_p4b"):                                       # arkusze P2 i P3 (arkusze_p2*.py, arkusze_p3*.py) opisują wcześniejsze układy; ich funkcji pomocniczych używa P4
    if (Path(__file__).parent / "bagnowka" / f"{n}.py").exists(): P2.update(importlib.import_module(f"bagnowka.{n}").REJ)
REJ.update(P2)
if __name__ == "__main__":
    m = Model()
    for nr in [a for a in sys.argv[1:] if not a.startswith("-")] or P2:        # domyślnie arkusze P4; P-xx (P0) i K-xx (P1) opisują wcześniejsze układy
        t = time.time(); f = REJ[nr](m).zapisz(); print(nr, f.name, f"{f.stat().st_size / 1e6:.1f} MB", f"{time.time() - t:.1f} s", flush=True)
