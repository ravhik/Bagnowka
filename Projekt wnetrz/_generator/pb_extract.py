# -*- coding: utf-8 -*-
"""Etykiety z PB (rzuty A01/A02, wektorowy PDF): oznaczenia ścian SN1/SN2/SD/SZ, stolarki (O*, D*, Dz*, DG*),
pomieszczeń (+1/x), rzędnych parapetów (hp=), linii wysokości pod skosem (h=) — przeliczone do układu osi 1/A [mm]
przez dopasowanie do kółek osi (1…6, A…H). Wynik: data/pb_labels.json."""
import json
import re

import numpy as np
import pymupdf as fitz

import src

PAT = re.compile(r"(SN1|SN2|SD|SZ1|SZ2|SC1|SC2|D\d+|Dz\d+|O\d+|DG\d*|\+\d/\d+|h=\d+|hp=\d+|P\d)")


def main():
    d = fitz.open(str(src.PB_PDF))
    out = {}
    for pno, fl in ((2, 0), (3, 1)):
        pg = d[pno - 1]
        words = [w for w in pg.get_text("words") if w[2] < 990]          # bez tabel po prawej
        xs = {}
        for k in src.AXES_X:
            c = [((w[0] + w[2]) / 2, (w[1] + w[3]) / 2) for w in words if w[4] == k]
            if c:
                xs[k] = sorted(c, key=lambda p: p[1])[0]
        A = np.array([[xs[k][0], 1.0] for k in xs]); b = np.array([src.AXES_X[k] for k in xs])
        sx, ox = np.linalg.lstsq(A, b, rcond=None)[0]
        sy = -sx
        offs = [src.AXES_Y[k] - sy * ((w[1] + w[3]) / 2) for k in src.AXES_Y for w in words if w[4] == k]
        best = max(offs, key=lambda o: sum(1 for q in offs if abs(q - o) < 60))
        sel = [q for q in offs if abs(q - best) < 60]
        oy = sum(sel) / len(sel)
        res_x = max(abs(sx * xs[k][0] + ox - src.AXES_X[k]) for k in xs)
        items = []
        for w in words:
            if PAT.fullmatch(w[4]):
                cx, cy = (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
                items.append(dict(t=w[4], x=round(sx * cx + ox), y=round(sy * cy + oy),
                                  vert=bool((w[3] - w[1]) > (w[2] - w[0]) * 1.3 and len(w[4]) > 1)))
        out[str(fl)] = dict(scale_mm_per_pt=round(sx, 3), resid_x_mm=round(res_x), axis_hits_y=len(sel), items=items)
        print(f"kondygnacja {fl}: {len(items)} etykiet, skala {sx:.3f} mm/pt, odchyłka osi x ≤ {res_x:.0f} mm, osie y: {len(sel)} trafień")
    (src.DATA / "pb_labels.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
