# -*- coding: utf-8 -*-
"""Odtworzenie całego kompletu DXF: obliczenia -> arkusze -> kontrola kolizji."""
import subprocess, sys
steps = ["ozc.py", "podlogowka.py", "inst.py", "co_plans.py", "wk_plans.py", "went_plans.py", "site.py", "t01.py", "schemat.py", "qa_overlap.py"]
for s in steps:
    r = subprocess.run([sys.executable, s], capture_output=True, text=True, encoding="utf-8")
    out = (r.stdout or "").strip().splitlines()
    print(f"== {s}: rc={r.returncode}", out[-1] if out else "", (r.stderr or "").strip()[-300:])
