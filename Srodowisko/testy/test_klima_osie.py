# -*- coding: utf-8 -*-
"""Przewody klimatyzacji w IFC: długości jak w obliczeniach IS-K, żaden przewód nie przenika innego (P-323)."""
import math
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R / "narzedzia"), str(R / "narzedzia/pt2")]
import klima_osie as O  # noqa: E402
import klimatyzacja as K  # noqa: E402

W = {w["id"]: w for w in O.osie()}


def dl(p):
    return sum(math.dist(a, b) for a, b in zip(p, p[1:])) / 1000


def test_dlugosci():
    for k in K.T:
        bez = sum(v for n, v in K.odcinki(k) if n[:5] not in ("za je", "pętla"))
        assert abs(dl(W[f"KL-{k}-gaz"]["pkt"]) - bez) < .75, (k, dl(W[f"KL-{k}-gaz"]["pkt"]), bez)


def test_bez_przenikania():
    P = {i: np.array([[x + (y - x) * t for x, y in zip(u, v)] for u, v in zip(w["pkt"], w["pkt"][1:]) for t in np.linspace(0, 1, max(2, int(math.dist(u, v) // 5)))]) for i, w in W.items()}
    I, zle = list(W), []
    for n, a in enumerate(I):
        for b in I[n + 1:]:
            m = min(np.linalg.norm(P[a][i:i + 200, None] - P[b][None], axis=2).min() for i in range(0, len(P[a]), 200)) - (W[a]["d"] + W[b]["d"]) / 2
            if m < -3:                                  # 3 mm: ściśnięcie miękkiej otuliny 9 mm na łuku
                zle.append((a, b, round(float(m), 1)))
    assert not zle, zle
