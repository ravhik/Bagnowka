# -*- coding: utf-8 -*-
"""Zestawy PBR spaceru 3D z tekstur CC0 Poly Haven: barwa dopasowana do projektu, normalna OpenGL, ORM (AO, chropowatość, metal).
Wynik: biblioteka/spacer3d/tekstury/<zestaw>_{kolor,norm,orm}.jpg i zestawy.json (rozmiar wzoru w metrach)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

R = Path(__file__).resolve().parents[3]
PH, OUT = R / "biblioteka/zewnetrzne/polyhaven", R / "biblioteka/spacer3d/tekstury"
hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)], float)

# zestaw: (źródło, barwa średnia, kontrast, bok px, bok wzoru m, siła normalnych, chropowatość średnia, jej rozrzut)
Z = {
    "dab": ("oak_veneer_01", "BC9C78", .95, 2048, 1.83, 1.0, .50, .8),
    "lamela": ("oak_veneer_01", "96704E", 1.1, 1024, 1.83, 1.3, .62, .8),
    "stolarka": ("oak_veneer_01", "A5794F", 1.0, 1024, 1.83, 1.0, .52, .8),
    "teak": ("oak_veneer_01", "A07C58", 1.15, 1024, 1.83, 1.4, .66, .8),
    "boucle": ("curly_teddy_natural", "D6CDBF", .85, 1024, .333, 1.0, .95, .3),
    "fotel": ("curly_teddy_natural", "C6B69F", .9, 1024, .333, 1.0, .95, .3),
    "dywan": ("curly_teddy_natural", "DAD2C5", .7, 1024, .20, .8, .97, .2),
    "zaslona": ("rough_linen", "B9AC9B", .9, 1024, .271, 1.0, .9, .4),
    "szalwia": ("rough_linen", "86937B", 1.0, 1024, .271, 1.2, .92, .4),
    "len": ("rough_linen", "D5CBBB", 1.0, 1024, .271, 1.2, .92, .4),
    "taupe": ("rough_linen", "6E5D4E", 1.1, 1024, .20, 1.0, .9, .4),
    "zewn": ("rough_linen", "A8A399", 1.0, 1024, .271, 1.1, .9, .4),
    "pled": ("caban", "B5A186", .4, 1024, .274, 1.3, .95, .3),
    "mineral": ("concrete_floor_01", "C4B9A8", .28, 1024, 2.0, .35, .78, .6),
    "spiek": ("concrete_floor_01", "E2DBD0", .22, 1024, 2.0, .10, .36, .6),
    "tynkw": ("white_stucco", "ECE5DC", .10, 1024, 1.0, .22, .92, .2),
    "baranek": ("white_stucco", "EFEEE9", .55, 2048, 2.0, 1.5, .93, .3),
    "kamien": ("concrete_floor_01", "EEE8DD", .16, 1024, 1.6, .05, .24, .35),
    "tapic": ("rough_linen", "C2B7A9", .8, 1024, .22, 1.0, .92, .3),
    "welur": ("rough_linen", "B8ADA0", .35, 1024, .16, .5, .84, .3),
    "posciel": ("rough_linen", "F1ECE4", .35, 1024, .20, .55, .9, .2),
    "zaslona_s": ("rough_linen", "D2C8B9", .8, 1024, .271, 1.0, .9, .4),
    "zaslona_j": ("rough_linen", "E0D8CB", .8, 1024, .271, 1.0, .9, .4),
    "beton": ("concrete_floor_01", "8C8D8E", .5, 1024, 2.0, .7, .82, .6),
    "kora": ("wood_chip_path", "5A4433", 1.0, 2048, 2.1, 1.3, .95, .4),
    "pien": ("bark_willow_02", "7A6350", 1.0, 1024, 1.2, 1.3, .92, .4),
}


def wcz(a, m, n=None):
    p = PH / a / f"{a}_{m}_2k.jpg"
    if not p.exists():
        return None
    i = Image.open(p).convert("RGB")
    return np.asarray(i.resize((n, n), Image.LANCZOS) if n and i.size[0] != n else i, float)


def barwa(d, cel, k, gladko=False):
    if gladko == 2:                                                 # gładka płyta: tylko łagodne chmury i drobne ziarno
        s = Image.fromarray(d.astype("u1"))
        g, m = (np.asarray(s.filter(ImageFilter.GaussianBlur(r)), float) for r in (46, 1))
        q = np.asarray(Image.fromarray(d.astype("u1")).filter(ImageFilter.GaussianBlur(4)), float)
        d = g + np.clip(m - q, -4, 3)
    if gladko:                                                      # bez jasnych ziaren kruszywa
        s = np.asarray(Image.fromarray(d.astype("u1")).filter(ImageFilter.MedianFilter(15)).filter(ImageFilter.GaussianBlur(5)), float)
        d = s + np.clip(d - s, -7, 4)
    sr = d.mean((0, 1))
    return np.clip(hx(cel) * (1 + (d / sr - 1) * k), 0, 255)


def zapis(n, c, nr, orm):
    for s, a in (("kolor", c), ("norm", nr), ("orm", orm)):
        Image.fromarray(np.clip(a, 0, 255).astype("u1")).save(OUT / f"{n}_{s}.jpg", quality=94, subsampling=0)


def norm(nr, s):
    v = nr / 127.5 - 1
    v[..., :2] *= s
    v[..., 2] = np.maximum(v[..., 2], .05)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return (v + 1) * 127.5


def orm_(ro, ao, sr, k):
    ro = ro[..., 0] / 255
    ro = np.clip(sr + (ro - ro.mean()) * k, .04, 1) * 255
    ao = ao[..., 0] if ao is not None else np.full_like(ro, 255)
    return np.stack([ao, ro, np.zeros_like(ro)], -1)


def zwykly(n):
    a, cel, k, px, m, s, r, kr = Z[n]
    zapis(n, barwa(wcz(a, "diff", px), cel, k, 2 if n == "kamien" else n in ("mineral", "spiek", "beton")), norm(wcz(a, "nor_gl", px), s), orm_(wcz(a, "rough", px), wcz(a, "ao", px), r, kr))
    return n, [m, m]


def z_wys(h, mpp):
    """Normalna z mapy wysokości [m], powtarzalnej."""
    gx, gy = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) / (2 * mpp), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mpp)
    v = np.stack([gx, gy, np.ones_like(h)], -1)
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def podloga(q):
    """P3 panele 1380 × 190 (q = panel) i P2 deska dąb 2000 × 180: 12 rzędów po 2 deski, każda z innego wycinka forniru, mikrofaza na krawędziach. Włókna wzdłuż osi U."""
    rng = np.random.default_rng(5)
    W, H = 4096, 2048
    pan = q == "panel"
    lx, ly = (2 * 1.38, 12 * .19) if pan else (4.0, 12 * .18)
    dr = .0006 if pan else .0011
    d, nn, ro = (wcz("oak_veneer_01", m, 2048) for m in ("diff", "nor_gl", "rough"))
    if np.abs(np.diff(d.mean(2), axis=0)).mean() < np.abs(np.diff(d.mean(2), axis=1)).mean():      # fornir z włóknem pionowo → obrót
        d, ro = np.rot90(d), np.rot90(ro)
        nn = np.rot90(nn)
        nn = np.stack([255 - nn[..., 1], nn[..., 0], nn[..., 2]], -1)
    C, N, O = np.zeros((H, W, 3)), np.zeros((H, W, 3)), np.zeros((H, W))
    E = np.full((H, W), 1.0)
    yr = np.linspace(0, H, 13).round().astype(int)
    mpx, mpy = lx / W, ly / H
    for r in range(12):
        y0, y1 = yr[r], yr[r + 1]
        o = int(((r * .377) % 1) * W / 2)
        for k in range(2):
            x = (np.arange(W // 2) + o + k * W // 2) % W
            sy, sx = rng.integers(0, 2048), rng.integers(0, 2048)
            iy = (sy + (np.arange(y1 - y0) * mpy / 1.83 * 2048)).astype(int) % 2048
            ix = (sx + (np.arange(W // 2) * mpx / 1.83 * 2048)).astype(int) % 2048
            if rng.random() < .5:
                ix = ix[::-1]
            g = np.ix_(iy, ix)
            t = np.array([1.0, 1.0, 1.0]) * (1 + rng.normal() * .055) * (1 + rng.normal(size=3) * .006)
            w = np.ix_(np.arange(y0, y1), x)
            C[w], N[w], O[w] = d[g] * t, nn[g], ro[g][..., 0]
            u = np.minimum(np.arange(W // 2), W // 2 - 1 - np.arange(W // 2)) * mpx
            v = np.minimum(np.arange(y1 - y0), y1 - y0 - 1 - np.arange(y1 - y0)) * mpy
            E[w] = np.minimum(v[:, None], u[None])
    C = barwa(C, "BC9A72" if pan else "BE9F7C", .8 if pan else 1.05)
    rowek = np.exp(-(E / dr) ** 2)
    C *= 1 - .55 * rowek[..., None]
    n2 = z_wys(-rowek * .0006, mpx)
    v = N / 127.5 - 1
    v[..., :2] = v[..., :2] * .8 + n2[..., :2]
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    ro = np.clip(.40 + (O / 255 - O.mean() / 255) * .9 + rowek * .3, .1, 1) * 255
    zapis(q, C, (v + 1) * 127.5, np.stack([255 * (1 - .5 * rowek), ro, 0 * ro], -1))
    return q, [lx, ly]


def plytki(q):
    """Gres wewnętrzny 120 × 60 z fugą 2 mm (P1) i gres tarasowy 120 × 60 × 2 cm na wspornikach, szczelina 4 mm; wzór 2,4 × 2,4 m."""
    rng = np.random.default_rng(2)
    n, L = 2048, 2.4
    d, nn, ro = (wcz("concrete_floor_01", m, 2048) for m in ("diff", "nor_gl", "rough"))
    C, N, O, E = np.zeros((n, n, 3)), np.zeros((n, n, 3)), np.zeros((n, n)), np.zeros((n, n))
    for i in range(2):
        for j in range(4):
            Y, X = np.arange(j * n // 4, (j + 1) * n // 4), np.arange(i * n // 2, (i + 1) * n // 2)
            s = rng.integers(0, 2048, 2)
            g = np.ix_(((s[0] + (Y - Y[0]) * 1.2) % 2048).astype(int), ((s[1] + (X - X[0]) * 1.2) % 2048).astype(int))
            w = np.ix_(Y, X)
            C[w], N[w], O[w] = d[g] * (1 + rng.normal() * .02), nn[g], ro[g][..., 0]
            f = lambda q: (np.minimum(q - q[0], q[-1] - q) + .5) * L / n
            E[w] = np.minimum(f(Y)[:, None], f(X)[None])
    w = q == "gres"
    C = barwa(C, "DAD0C2" if w else "C7C0B4", .40 if w else .30, 2 if w else True)
    sz = 1 / (1 + np.exp((E - (.0012 if w else .0022)) / .0004))
    C = C * (1 - sz[..., None]) + (hx("A99E90") if w else 34) * sz[..., None]
    n2 = z_wys(-sz * (.0007 if w else .0022), L / n)
    v = N / 127.5 - 1
    v[..., :2] = v[..., :2] * (.12 if w else .35) + n2[..., :2]
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    zapis(q, C, (v + 1) * 127.5, np.stack([255 * (1 - (.3 if w else .8) * sz), np.clip((.42 if w else .62) + (O / 255 - O.mean() / 255) * .6 + sz * .3, 0, 1) * 255, 0 * O], -1))
    return q, [L, L]


def trawertyn(_):
    """Ś9 spiek trawertyn: poziome warstwy, delikatne żyły; satyna."""
    rng = np.random.default_rng(21)
    n = 1024
    f = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(f, f)
    def pas(ay, a, b):
        k = np.hypot(kx * ay, ky)
        w = np.where((k >= a) & (k < b), 1 / np.maximum(k, 1) ** 1.1, 0)
        q = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * w).real
        return q / q.std()
    a, b = pas(9, 2, 40), pas(14, 20, 260)
    c = hx("D6C6B0")[None, None] * (1 + (a * .035 + b * .018)[..., None] * np.array([.8, 1.0, 1.25]))
    nr = z_wys(b * .00003, 1.6 / n)
    zapis("trawertyn", c, (nr + 1) * 127.5, np.stack([a * 0 + 255, np.clip(.40 + b * .03, 0, 1) * 255, a * 0], -1))
    return "trawertyn", [1.6, 1.6]


def dab_prosty(q):
    """F2 dąb, usłojenie proste pionowe (fronty): drobne słoje, pory i łagodna zmiana tonu w poprzek."""
    rng = np.random.default_rng(31)
    n = 1024
    f = np.fft.fftfreq(n) * n
    kx, ky = np.meshgrid(f, f)
    def pas(wyd, a, b, p):
        k = np.hypot(kx, ky * wyd)
        w = np.where((k >= a) & (k < b), 1 / np.maximum(k, 1) ** p, 0)
        q = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * w).real
        return q / q.std()
    a, b, c = pas(60, 1, 24, .7), pas(45, 24, 180, .5), pas(26, 120, 500, .1)
    pory = np.clip(c - 1.1, 0, 2)
    k = hx("CDAE88" if q == "dab_jasny" else "BF9A6F")[None, None] * (1 + (a * .030 + b * .038 - pory * .075)[..., None] * np.array([.8, 1.0, 1.3]))
    nr = z_wys(b * .000012 - pory * .00004, 1.2 / n)
    zapis(q, k, (nr + 1) * 127.5, np.stack([a * 0 + 255, np.clip(.50 + pory * .08 + b * .02, 0, 1) * 255, a * 0], -1))
    return q, [1.2, 1.2]


def szum(n, fr, rng, okt=5):
    """Powtarzalny szum fBm przez widmo."""
    f = np.fft.fftfreq(n) * n
    k = np.hypot(*np.meshgrid(f, f))
    a = np.where((k >= fr) & (k < fr * 2 ** okt), 1 / np.maximum(k, 1) ** 1.6, 0)
    q = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * a).real
    return q / q.std()


def blacha(_):
    """Blacha powlekana RAL 7024: lekkie falowanie arkusza i zmienność połysku."""
    rng = np.random.default_rng(8)
    n = 1024
    a, b = szum(n, 2, rng, 2), szum(n, 60, rng, 3)
    v = z_wys(a * .00045 + b * .000012, 2.0 / n)
    c = np.stack([np.full((n, n), q) for q in hx("474A50")], -1) * (1 + (a * .012 + b * .012)[..., None])
    ro = np.clip(.46 + b * .03 + a * .02, 0, 1) * 255
    zapis("blacha", c, (v + 1) * 127.5, np.stack([ro * 0 + 255, ro, ro * 0], -1))
    return "blacha", [2.0, 2.0]


def corten(_):
    """Corten po kilku sezonach: rdza w plamach z drobnym nalotem i pionowymi zaciekami."""
    rng = np.random.default_rng(21)
    n = 1024
    a, b, c = szum(n, 3, rng, 3), szum(n, 24, rng, 4), szum(n, 150, rng, 2)
    z = np.repeat(szum(n, 12, rng, 4).mean(0)[None], n, 0) * 6 + szum(n, 2, rng, 2) * .4
    t = np.clip(.5 + a * .16 + b * .13 + z * .06, 0, 1)[..., None]
    k = hx("5E3220") * (1 - t) + hx("A2592E") * t
    k *= 1 + c[..., None] * .06
    v = z_wys(b * .00005 + c * .00003, 1.5 / n)
    ro = np.clip(.86 + b * .03 - t[..., 0] * .06, 0, 1) * 255
    zapis("corten", k, (v + 1) * 127.5, np.stack([ro * 0 + 255, ro, ro * 0], -1))
    return "corten", [1.5, 1.5]


def bloczek(_):
    """Bloczek betonowy łupany: chropowate lico, ziarno kruszywa."""
    rng = np.random.default_rng(22)
    n = 1024
    a, b, c = szum(n, 5, rng, 3), szum(n, 16, rng, 4), szum(n, 110, rng, 3)
    k = hx("84868A")[None, None] * (1 + (a * .05 + b * .06 + c * .07)[..., None])
    v = z_wys(b * .0016 + c * .00022, .8 / n)
    zapis("bloczek", k, (v + 1) * 127.5, np.stack([np.clip(1 + b * .06, .7, 1) * 255, a * 0 + 232, a * 0], -1))
    return "bloczek", [.8, .8]


def rozchodnik(_):
    """Mata rozchodnikowa: kępki w kilku zieleniach i czerwieni."""
    rng = np.random.default_rng(23)
    n = 1024
    a, b, c = szum(n, 4, rng, 3), szum(n, 30, rng, 2), szum(n, 90, rng, 2)
    t = np.clip(.5 + a * .3 + b * .12, 0, 1)[..., None]
    k = hx("5F7239") * (1 - t) + hx("93A25A") * t
    r = np.clip((szum(n, 7, rng, 3) - .7) * 1.4, 0, .75)[..., None]
    k = (k * (1 - r) + hx("99643E") * r) * (1 + np.clip(b * .16 + c * .16, -.5, .6)[..., None])
    v = z_wys(b * .0018 + c * .0007, 1.0 / n)
    zapis("rozchodnik", k, (v + 1) * 127.5, np.stack([np.clip(.85 + b * .12, .4, 1) * 255, a * 0 + 235, a * 0], -1))
    return "rozchodnik", [1.0, 1.0]


def lisc(_):
    """Liść fikusa sprężystego: nerw główny i boczne, U w poprzek, V wzdłuż liścia."""
    n = 512
    v, u = np.mgrid[0:n, 0:n] / n
    x = np.abs(u - .5) * 2
    nerw = np.exp(-(x / .035) ** 2)
    bok = np.exp(-((((v + x * .16) * 26) % 1 - .5) / .13) ** 2) * (1 - x) * .5
    rng = np.random.default_rng(1)
    s = szum(n, 4, rng, 4)
    c = hx("2B4424")[None, None] * (1 + .10 * s[..., None]) + (nerw[..., None] * .8 + bok[..., None] * .16) * (hx("8FA25E") - hx("2B4424"))
    nr = z_wys(nerw * .0016 - bok * .0007 + s * .00006, .25 / n)
    zapis("lisc_fikus", c, (nr + 1) * 127.5, np.stack([s * 0 + 255, np.clip(.33 + s * .03 + nerw * .15, 0, 1) * 255, s * 0], -1))
    return "lisc_fikus", [1, 1]


def druki(_):
    """Trzy grafiki nad sofą: warstwowe wzgórza w palecie szałwia i piasek (motyw poglądowy, jak w wizualizacjach S1)."""
    rng = np.random.default_rng(12)
    n = 768
    pal = [["E9E3D6", "C3C9B8", "9AA595", "74826F", "55634F"], ["EFE6D8", "E0CDB2", "C9B49A", "A98C6C", "7F674E"], ["E9E5DA", "CFCDBB", "A9AF98", "8A7F66", "5E5B48"]]
    C = np.zeros((n, n * 3, 3))
    x = np.arange(n) / n
    for i, p in enumerate(pal):
        I = np.repeat((hx(p[0])[None] + (np.arange(n) / n)[:, None] * -10)[:, None], n, 1)
        for j, q in enumerate(p[1:]):
            h = .34 + j * .155 + sum(rng.normal() * .05 / f * np.sin(6.28 * f * x + rng.uniform(0, 6.28)) for f in (1, 2, 3, 5))
            m = 1 / (1 + np.exp(-(np.arange(n)[:, None] / n - h[None]) * 260))
            I = I * (1 - m[..., None]) + (hx(q) + (np.arange(n)[:, None, None] / n - h[None, :, None]) * 42) * m[..., None]
        C[:, i * n:(i + 1) * n] = I
    g = szum(n, 90, rng, 2)
    C *= 1 + .025 * np.tile(g, (1, 3))[..., None]
    nr = z_wys(g * .00004, .5 / n)
    zapis("druki", C, np.tile((nr + 1) * 127.5, (1, 3, 1)), np.stack([C[..., 0] * 0 + 255, C[..., 0] * 0 + 215, C[..., 0] * 0], -1))
    return "druki", [1, 1]


def zrob(q):
    return {"podloga": podloga, "gres_taras": plytki, "gres": plytki, "trawertyn": trawertyn, "dab_prosty": dab_prosty, "dab_jasny": dab_prosty, "panel": podloga, "blacha": blacha, "corten": corten, "bloczek": bloczek, "rozchodnik": rozchodnik, "lisc_fikus": lisc, "druki": druki}.get(q, zwykly)(q)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    L = sys.argv[1:] or [*Z, "podloga", "gres_taras", "gres", "trawertyn", "dab_prosty", "dab_jasny", "panel", "blacha", "corten", "bloczek", "rozchodnik", "lisc_fikus", "druki"]
    P = OUT / "zestawy.json"
    S = json.loads(P.read_text("utf8")) if P.exists() else {}
    with ProcessPoolExecutor(5) as ex:
        S.update(dict(ex.map(zrob, L)))
    P.write_text(json.dumps(S, indent=0), "utf8")
    print(S)
