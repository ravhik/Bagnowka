# -*- coding: utf-8 -*-
"""Ścieżki projektu — jedyne miejsce, w którym są zdefiniowane."""
import os
from pathlib import Path

SROD = Path(__file__).resolve().parents[2]            # …/Srodowisko
PROJEKT = SROD.parent
DANE = SROD / "dane"
BIBL, SZABL, TESTY = SROD / "biblioteka", SROD / "szablony", SROD / "testy"
PILOT = PROJEKT / os.environ.get("BAG_PILOT", "Pilotaz P4 projekt docelowy")      # projekt docelowy P4; wydania P0–P2 i koncepcja P3 („Pilotaz …”) zostają bez zmian
REW = "P4"                                                  # rewizja w nazwach plików wydania
IFC = {w: f"Bagnowka_budynek_{REW}_{w}.ifc" for w in ("F", "Z")}
WYJ = dict(dxf=PILOT / "_robocze" / "dxf", dwg=PILOT / "DWG", pdf=PILOT / "PDF", ifc=PILOT / "IFC", viz=PILOT / "Wizualizacje", csv=PILOT / "Zestawienia",
           rob=PILOT / "_robocze", auto=PILOT / "Automatyka", stol=PILOT / "Stolarka CAD", qa=PILOT / "Kontrola")


def katalogi():
    for p in WYJ.values():
        p.mkdir(parents=True, exist_ok=True)
    return WYJ
