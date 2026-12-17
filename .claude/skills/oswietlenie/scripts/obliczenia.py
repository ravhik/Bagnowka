# -*- coding: utf-8 -*-
"""Tabela Em / U0 dla stref i scen wobec celów z wymagania.yaml. Kod 1, gdy cel nie jest spełniony."""
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[4] / "Srodowisko"; sys.path.insert(0, str(S / "narzedzia"))
from bagnowka.model import Model
from bagnowka.oswietlenie import Oswietlenie
o = Oswietlenie(Model()); zle = 0
for sc in o.w["sceny_cele"]:
    print(sc)
    for q in o.strefy(sc):
        c = q["cel"]; zle += bool(c) and not q["ok"]
        print(f"  {q['strefa']:<34}{q['Em']:>6.0f} lx  U0 {q['U0']:.2f}   " + (f"cel {c[0]} / {c[1]}  {'OK' if q['ok'] else 'BŁĄD'}" if c else "bez celu w tej scenie"))
sys.exit(1 if zle else 0)
