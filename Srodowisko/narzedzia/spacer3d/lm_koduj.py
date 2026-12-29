# -*- coding: utf-8 -*-
"""Mapy światła .npy (E/π) → WebP: <pak>.webp = niebo (barwa), <pak>_ob<i>.webp = obwody lamp (szare, pierwiastek 3. stopnia; barwa 3000 K dodawana w shaderze).
Skala lamp dopasowana do świateł aplikacji na posadzce salonu (4,2·√A + 1,2 na punkt, app/lampy.js) z 1,45 na odbicia (założenie); jedna dla całego domu.
Zapisuje też smart.json: obwody, klawisze, sceny i osłony ze smart_home.yaml dla aplikacji."""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent / "blender"))
import smart  # noqa: E402
from strefy import STREFY  # noqa: E402

B = Path(__file__).resolve().parents[2] / "_build/spacer3d"
LM = B / os.environ.get("SPACER_LM", "lm")                                      # inny folder: próba bez ruszania map docelowych
D = json.loads((B / "dom.json").read_text("utf8"))
W = np.array([1, .76, .50]) / 3


# Wyrównanie jasności pomieszczeń pod ekspozycję spaceru (moc opraw jest tu założeniem): 1 = jak w salonie
JASNOSC = {"p207": .12, "techniczne": .55, "pralnia": .75, "spizarnia": .75, "garaz": .9, "p201": 1.9, "p206": 1.8, "p202": 1.5, "p203": 1.5, "p204": 1.5, "p205": 1.3, "wc": 1.1}


def lampa(p):
    return np.load(p).astype("f4")[::-1].mean(2) / W.sum()


def skala():
    p = next(p for p in D["pokoje"] if p["id"] == "1.09")
    n = min(4, max(1, round(p["a"] / 9)))
    moc, h, b = 4.2 * p["a"] ** .5 + 1.2 * n, 2.5, p["b"]
    x, y = np.meshgrid(np.linspace(b[0], b[2], 40), np.linspace(b[1], b[3], 40))
    X = [(b[0] + (b[2] - b[0]) * (i % 2 + .5) / 2, b[1] + (b[3] - b[1]) * (i // 2 + .5) / 2) for i in range(4)]
    E = sum(moc / 4 * h / ((x - q) ** 2 + (y - r) ** 2 + h * h) ** 1.5 for q, r in X).mean() * 1.45
    A = sum(lampa(LM / f"salon_ob_{k}.npy") for k in smart.wszystkie("salon"))
    return E * .62 / np.pi / np.percentile(A[A > 1e-4], 60)                     # typowa oświetlona powierzchnia pokoju


def zapisz(R, plik, los):
    R = np.clip(R, 0, 1) * 255 + np.random.default_rng(los).uniform(-.5, .5, R.shape)
    Image.fromarray(np.clip(np.round(R), 0, 255).astype("u1")).convert("RGB").save(plik, quality=95, method=4)


def przes(a, dy, dx):
    return np.roll(a, (dy, dx), (0, 1))


SAS = [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1) if y or x]


class Wyspy:
    """Krawędzie wysp mapy: skrajne teksele wypału są zaszumione, więc biorą wartość z wnętrza tej samej wyspy (posadzka nie miesza się ze ścianą)."""

    def __init__(self, pak, px):
        z = np.load(LM / f"{pak}_wyspy.npz")
        im = Image.new("I", (px, px))
        r, uv, k = ImageDraw.Draw(im), np.column_stack([z["uv"][:, 0], 1 - z["uv"][:, 1]]) * px - .5, 0
        for n, nr in zip(z["il"].tolist(), z["nr"].tolist()):
            r.polygon(uv[k:k + n].ravel().tolist(), fill=nr)
            k += n
        self.L = L = np.array(im)
        w = L > 0
        for _ in range(2):
            w = w & np.logical_and.reduce([(przes(L, *s) == L) & przes(w, *s) for s in SAS])
        ile = np.bincount(L[w], minlength=L.max() + 1)                          # małe wyspy zostają z wypału: skrajne teksele niosą tam prawdziwe światło
        w = w & (ile[L] >= 600) | (L > 0) & (ile[L] < 600) & (ile[L] > 0)
        d = w
        for _ in range(4):
            d = d | (L > 0) & np.logical_or.reduce([(przes(L, *s) == L) & przes(d, *s) for s in SAS])
        self.waskie = (L > 0) & ~d                                              # wyspy bez wnętrza: listwy, krawędzie
        self.pewne = w | self.waskie
        M = L.copy()                                                            # margines wokół wysp
        for _ in range(8):
            for s in SAS:
                M = np.where(M == 0, przes(M, *s), M)
        self.M = M

    def popraw(self, A):
        A0, A = A, A.copy()
        if self.waskie.any():
            for _ in range(4):
                sm, n = A * self.waskie, self.waskie.astype("f4")
                for s in SAS:
                    q = self.waskie & przes(self.waskie, *s) & (przes(self.L, *s) == self.L)
                    sm += np.where(q, przes(A, *s), 0)
                    n += q
                A = np.where(self.waskie, sm / np.maximum(n, 1), A)
        g = self.pewne.copy()
        A = A * g
        for _ in range(12):
            sm, n = np.zeros_like(A), np.zeros_like(A)
            for s in SAS:
                q = przes(g, *s) & ~g & (przes(self.M, *s) == self.M) & (self.M > 0)
                sm += np.where(q, przes(A, *s), 0)
                n += q
            t = n > 0
            if not t.any():
                break
            A = np.where(t, sm / np.maximum(n, 1), A)
            g = g | t
        return np.where(g, A, A0)                                               # czego obrys nie objął, zostaje z wypału


def pakiet(pak):
    N = np.load(LM / f"{pak}_niebo.npy").astype("f4")[::-1]
    m = float(max(.05, np.percentile(N, 99.98)))
    zapisz((N / m) ** .5, LM / f"{pak}.webp", 1)
    ob, suma, wys = [], np.zeros(N.shape[:2], "f4"), {}
    for i, k in enumerate(smart.wszystkie(pak) if pak in STREFY else []):
        A = lampa(LM / f"{pak}_ob_{k}.npy") * SK * JASNOSC.get(pak, 1)
        px = A.shape[0]
        A = (wys.get(px) or wys.setdefault(px, Wyspy(pak, px))).popraw(A)
        suma += np.kron(A, np.ones((N.shape[0] // A.shape[0],) * 2, "f4")) if A.shape != suma.shape else A
        mx = max(.02, min(5.0, float(np.percentile(A, 99.97))))
        zapisz((A / mx) ** (1 / 3), LM / f"{pak}_ob{i}.webp", i + 2)
        ob.append([k, round(mx, 4)])
    maks = min(6.0, float(np.percentile(suma, 99.95))) if ob else 0
    r = [LM / f"{pak}.webp", *(LM / f"{pak}_ob{i}.webp" for i in range(len(ob)))]
    print(pak, N.shape[0], "px, niebo", round(m, 3), "lampy", round(maks, 2), "obwody", len(ob), round(sum(p.stat().st_size for p in r) / 1e6, 2), "MB", flush=True)
    return pak, {"m": [round(m, 4), round(maks, 4), STREFY[pak]["z"] if pak in STREFY else 0], "ob": ob, "px": N.shape[0]}


if __name__ == "__main__":
    smart.sprawdz(D["punkty"])
    (B / "smart.json").write_text(json.dumps(dict(smart.D, punkty=smart.PKT, pola=smart.pola()), ensure_ascii=False), "utf8")
    if "smart" in sys.argv:                                                     # sama logika, bez map
        raise SystemExit
    SK = skala()
    print("skala lamp", round(SK, 3))
    with ThreadPoolExecutor(6) as ex:
        wy = dict(ex.map(pakiet, [p for p in (*STREFY, "zewn") if (LM / f"{p}_niebo.npy").exists()]))
    (LM / "lm.json").write_text(json.dumps(wy, ensure_ascii=False), "utf8")
