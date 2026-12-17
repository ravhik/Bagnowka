# -*- coding: utf-8 -*-
"""Zabudowy stolarskie → FreeCAD (freecadcmd, bez GUI): FCStd, STEP i kontrola przenikania płyt. Kod 1 przy kolizjach płyt."""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import sciezki as S
from bagnowka.model import Model
FC = os.environ.get("FREECADCMD", r"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe")
def main():
    S.katalogi(); m = Model(); D = {}
    for k, c in m.ciagi.items():
        D[k] = []
        for mid, cz in c.czesci.items():
            for q in cz:
                if q.mat in ("LED", "ALU", "GRAFIT", "GUMA") or q.nazwa.startswith(("skrzydło — pas", "kratka")): continue
                lo, hi = q.bbox(); sk = {}
                if c.c.get("skos") and ("front" in q.nazwa or "skośn" in q.nazwa or "klin" in q.nazwa or "panel stały" in q.nazwa or "podsufitka" in q.nazwa or "rama wnęki" in q.nazwa):
                    w_ = q.sylwetka("y"); w_ = max(getattr(w_, "geoms", [w_]), key=lambda g: g.area); sk = dict(wielokat=[[round(a, 2), round(b, 2)] for a, b in w_.simplify(.05).exterior.coords])
                D[k].append(dict(**sk, modul=mid, nazwa=q.nazwa, mat=q.mat, **{f"{a}{i}": round(float(v[j]), 2) for i, v in enumerate((lo, hi)) for j, a in enumerate("xyz")}))
    w = S.WYJ["rob"] / "stolarka.json"; w.write_text(json.dumps(D, ensure_ascii=False), encoding="utf-8")
    r = subprocess.run([FC, str(Path(__file__).parent / "freecad" / "stolarka.py")], env={**os.environ, "BAG_WEJ": str(w), "BAG_WYJ": str(S.WYJ["stol"])}, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    print([l for l in r.stdout.splitlines() if "FREECAD" in l] or r.stdout[-1500:] + r.stderr[-1500:])
    k = json.loads((S.WYJ["stol"] / "freecad_kontrola.json").read_text(encoding="utf-8")); zle = 0
    for c in k["ciagi"]:
        print(f"{c['ciag']}: {c['plyt']} płyt, {c['objetosc_dm3']} dm³ = STEP {c['step_objetosc_dm3']} dm³ ({c['step_bryl']} brył), przenikań {len(c['przenikanie'])}, połączeń nut/wręb {len(c['obrobka'])}")
        for p in c["przenikanie"][:8]: print("   ", p)
        zle += len(c["przenikanie"]) + (c["plyt"] != c["step_bryl"])
    return 1 if zle else 0
if __name__ == "__main__": sys.exit(main())
