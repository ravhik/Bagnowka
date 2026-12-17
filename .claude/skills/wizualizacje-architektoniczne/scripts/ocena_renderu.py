# -*- coding: utf-8 -*-
"""Ocena techniczna renderów: prześwietlenia, zabite cienie, średnia jasność, dominanta barwna, szum. ocena_renderu.py plik|katalog. Kod 1, gdy obraz wymaga poprawy."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
a = Path(sys.argv[1]); pl = sorted(a.glob("*.jpg")) + sorted(a.glob("*.png")) if a.is_dir() else [a]; zle = 0
print(f"{'plik':<28}{'bialy %':>8}{'czarny %':>9}{'jasność':>8}{'a*':>6}{'b*':>6}{'szum':>7}  ocena")
for f in pl:
    q = np.asarray(Image.open(f).convert("RGB"), float) / 255; Y = q @ [.2126, .7152, .0722]
    li = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4) @ np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]).T / [.9505, 1, 1.089]
    t = np.where(li > .008856, np.cbrt(li), 7.787 * li + 16 / 116); A, B = 500 * (t[..., 0] - t[..., 1]), 200 * (t[..., 1] - t[..., 2])
    neu = (np.abs(A) < 14) & (np.abs(B) < 26) & (Y > .35) & (Y < .95); ma, mb = (A[neu].mean(), B[neu].mean()) if neu.any() else (0, 0)
    wh, bk = (Y > .985).mean() * 100, (Y < .012).mean() * 100
    h, w = (v // 8 * 8 for v in Y.shape); st = Y[:h, :w].reshape(h // 8, 8, w // 8, 8).std((1, 3)); szum = np.percentile(st, 25) * 255       # szum na płaszczyznach gładkich
    wiecz = Y.mean() < .30; u = []
    if wh > (3 if wiecz else 6): u.append("prześwietlenia")
    if bk > (20 if wiecz else 6): u.append("zabite cienie")
    if not .10 < Y.mean() < (.82 if f.stem == "GORA" else .72): u.append("ekspozycja")
    if abs(ma) > 7: u.append("dominanta zielona/magenta")
    if mb > 22 or mb < -8: u.append("dominanta żółta/niebieska")
    if szum > 2.5: u.append("szum")
    zle += bool(u); print(f"{f.name[:27]:<28}{wh:8.1f}{bk:9.1f}{Y.mean():8.2f}{ma:6.1f}{mb:6.1f}{szum:7.2f}  {'OK' if not u else ', '.join(u)}")
sys.exit(1 if zle else 0)
