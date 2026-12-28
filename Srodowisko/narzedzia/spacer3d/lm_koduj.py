# -*- coding: utf-8 -*-
"""Mapy światła .npy (E/π) → WebP RGBA: RGB niebo, A lampy (luminancja, barwa 3000 K dodawana w shaderze); zapis pierwiastkowy ze skalą w lm.json.
Moc lamp salonu dopasowana do świateł aplikacji: średnie natężenie na posadzce jak z app/lampy.js (4,2·√A + 1,2 na punkt) z 1,45 na odbicia (założenie)."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

B = Path(__file__).resolve().parents[2] / "_build/spacer3d"
LM = B / "lm"
D = json.loads((B / "dom.json").read_text("utf8"))
W = np.array([1, .76, .50]) / 3
wy = {}
for pak in ("salon", "zewn"):
    N = np.load(LM / f"{pak}_niebo.npy").astype("f4")[::-1]
    m = [float(max(.05, np.percentile(N, 99.98))), 0, 0]
    A = np.zeros(N.shape[:2], "f4")
    if (LM / f"{pak}_lampy.npy").exists():
        L = np.load(LM / f"{pak}_lampy.npy").astype("f4")[::-1]
        A = L.mean(2) / W.sum()
        p = next(p for p in D["pokoje"] if p["id"] == "1.09")
        n = min(4, max(1, round(p["a"] / 9)))
        moc, h = 4.2 * p["a"] ** .5 + 1.2 * n, 2.5
        b = p["b"]
        x, y = np.meshgrid(np.linspace(b[0], b[2], 40), np.linspace(b[1], b[3], 40))
        X = [(b[0] + (b[2] - b[0]) * (i % 2 + .5) / 2, b[1] + (b[3] - b[1]) * (i // 2 + .5) / 2) for i in range(4)]
        E = sum(moc / 4 * h / ((x - q) ** 2 + (y - r) ** 2 + h * h) ** 1.5 for q, r in X).mean() * 1.45
        v = A[A > 1e-4]
        ref = np.percentile(v, 60)                                         # typowa oświetlona powierzchnia pokoju
        A *= E * .62 / np.pi / ref
        m[1], m[2] = min(5.0, float(np.percentile(A, 99.95))), 1
        print("lampy: E posadzki z aplikacji", round(E, 2), "skala", round(E * .62 / np.pi / ref, 3), "maks", round(m[1], 2))
    R = np.concatenate([N / m[0], (A / max(m[1], 1e-6))[..., None]], 2)
    R = np.clip(R, 0, 1)
    R[..., :3], R[..., 3] = R[..., :3] ** .5, R[..., 3] ** (1 / 3)                # lampy: pierwiastek 3. stopnia, więcej poziomów w cieniach
    R = R * 255 + np.random.default_rng(1).uniform(-.5, .5, R.shape)
    Image.fromarray(np.clip(np.round(R), 0, 255).astype("u1"), "RGBA").save(LM / f"{pak}.webp", quality=93, alpha_quality=100, method=5, exact=True)
    wy[pak] = [round(t, 4) for t in m]
    print(pak, wy[pak], round((LM / f"{pak}.webp").stat().st_size / 1e6, 2), "MB")
(LM / "lm.json").write_text(json.dumps(wy), "utf8")
