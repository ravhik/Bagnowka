# -*- coding: utf-8 -*-
"""Układ funkcjonalny kuchni z danych nadrzędnych: trójkąt roboczy, długości blatów, drogi podawania. Kod 1 przy przekroczeniu wartości granicznych."""
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[4] / "Srodowisko"; sys.path.insert(0, str(S / "narzedzia"))
from bagnowka.model import Model
import math
m = Model(); e = {x.id: x for x in m.elementy}; W = []
def sr(i): b = [c.bbox() for c in e[i].czesci]; return tuple((min(q[0][k] for q in b) + max(q[1][k] for q in b)) / 2000 for k in (0, 1))
P = {"lodówka": "K-LOD", "zlew": "K-ZLEW", "płyta": "K-PLYTA"}; XY = {k: sr(v) for k, v in P.items()}
# dojście: punkt 0,5 m przed frontem (rot: 0 płd., 90 wsch., 180 płn., 270 zach.)
def przod(k): a = math.radians(e[P[k]].rot); return XY[k][0] + .8 * math.sin(a), XY[k][1] - .8 * math.cos(a)
b = {f"{p} – {q}": math.dist(przod(p), przod(q)) for p, q in (("lodówka", "zlew"), ("zlew", "płyta"), ("lodówka", "płyta"))}; s = sum(b.values())
for k, v in b.items(): W.append((k, f"{v:.2f} m", "0,6–2,7 m zalec.", .5 <= v <= 2.9))
W.append(("suma trójkąta roboczego", f"{s:.2f} m", "≤ 6,6 m (zalec. 4,0–6,0)", s <= 6.6))
pw = math.dist(przod("płyta"), sr("B-KC")); W.append(("płyta – półwysep (wydawanie)", f"{pw:.2f} m", "≤ 2,5 m", pw <= 2.5))
zm = abs(sr("K-ZMYW")[1] - sr("K-ZLEW")[1]); W.append(("zmywarka przy zlewie (oś–oś)", f"{zm:.2f} m", "≤ 1,2 m", zm <= 1.2))
for n, j, w, ok in W: print(f"{'OK' if ok else 'UWAGA':<6}{n:<36}{j:<10}{w}")
sys.exit(0 if all(w[-1] for w in W) else 1)
