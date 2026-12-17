# -*- coding: utf-8 -*-
"""Podgląd PDF: pdf2png.py plik.pdf [dpi] [x0 y0 x1 y1 w mm od lewego górnego rogu] → PNG obok (_podglad)"""
import sys
from pathlib import Path
import pymupdf
f = Path(sys.argv[1]); dpi = int(sys.argv[2]) if len(sys.argv) > 2 else 60
p = pymupdf.open(f)[0]; k = 72 / 25.4
clip = pymupdf.Rect(*[float(v) * k for v in sys.argv[3:7]]) if len(sys.argv) > 6 else None
o = f.with_name(f.stem + ("_w" if clip else "") + ".png"); p.get_pixmap(dpi=dpi, clip=clip).save(o); print(o, p.rect.width / k, p.rect.height / k)
