# -*- coding: utf-8 -*-
"""Kontrola spaceru: każde drzwi przechodnie, każde pomieszczenie osiągalne, kluczowe trasy piesze (salon → taras → ogród, wejście → hol, schody)."""
import json
import sys
from collections import deque

import numpy as np

from wspolne import OUT

D = json.loads((OUT / "dom.json").read_text("utf8"))
g = D["chod"]
H = np.fromfile(OUT / "chod.bin", "<i2").reshape(2, g["ny"], g["nx"]) / 1000
kom = lambda x, y: (int((y - g["y0"]) / g["s"]), int((x - g["x0"]) / g["s"]))
bledy = []


def blisko(k, x, y, r=8):
    j, i = kom(x, y)
    q = [(a * a + b * b, k, j + a, i + b) for a in range(-r, r + 1) for b in range(-r, r + 1) if H[k, j + a, i + b] > -30]
    return min(q)[1:] if q else None


def droga(a, b):
    """Długość najkrótszej drogi [m] między punktami (k, x, y)."""
    s, c = blisko(*a), blisko(*b)
    if not s or not c:
        return None
    Q, d = deque([s]), {s: 0}
    while Q:
        u = Q.popleft()
        if u == c:
            return d[u] * g["s"]
        for dj, di in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for k in (0, 1):
                v = (k, u[1] + dj, u[2] + di)
                if 0 <= v[1] < g["ny"] and 0 <= v[2] < g["nx"] and v not in d and H[v] > -30 and abs(H[v] - H[u]) < .33:
                    d[v] = d[u] + 1
                    Q.append(v)


widz = set()
for e in D["el"]:
    if "dyn" in e and e["n"] not in widz:
        widz.add(e["n"])
        c, o, k = e["dyn"]["c"], e["dyn"].get("o"), int(e["k"] == 1)
        if e["dyn"]["t"] == "przesuw" and "O6" in e["n"] or "O4" in e["n"]:
            pion = False
        else:
            pion = bool(o) and abs(o[0] - c[0]) < abs(o[1] - c[1])
        a, b = ((c[0] - .6, c[1]), (c[0] + .6, c[1])) if pion else ((c[0], c[1] - .6), (c[0], c[1] + .6))
        L = droga((k, *a), (k, *b))
        ok = L is not None and L < 4
        print(f"{'OK  ' if ok else 'BŁĄD'} {e['n'][:44]:46} obejście drzwi {L if L is None else round(L, 1)} m")
        if not ok:
            bledy.append(e["n"])
for p in D["pokoje"]:
    if not p.get("start"):
        bledy.append(p["id"])
for n, a, b, mx in (("salon → taras", (0, 9.0, -12.9), (0, 8.6, -15.5), 9), ("taras → ogród", (0, 8.6, -15.5), (0, 9, -23), 14), ("wejście → hol", (0, 10.67, -2.5), (0, 11.8, -9.3), 12), ("jadalnia → hol poddasza", (0, 10.4, -10.5), (1, 4.6, -9.6), 12)):
    L = droga(a, b)
    print(n, L and round(L, 1), "m")
    if L is None or L > mx:
        bledy.append(n)
print("BŁĘDY:", bledy or "brak")
sys.exit(bool(bledy))
