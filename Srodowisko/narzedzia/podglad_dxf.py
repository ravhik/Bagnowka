# -*- coding: utf-8 -*-
"""Szybki podgląd arkusza z DXF bez CADCraft (ezdxf + PyMuPDF) — tylko do pracy; wydruk do oceny i do wydania robi CADCraft. podglad_dxf.py <katalog> <dpi> nr…"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ezdxf
from ezdxf.addons.drawing import Frontend, RenderContext, layout, pymupdf as B, config
from bagnowka import sciezki as S
for nr in sys.argv[3:]:
    d = ezdxf.readfile(S.WYJ["dxf"] / f"{nr}.dxf"); l = next(x for x in d.layouts if x.name != "Model")
    b = B.PyMuPdfBackend(); c = config.Configuration(background_policy=config.BackgroundPolicy.WHITE, color_policy=config.ColorPolicy.COLOR, image_policy=config.ImagePolicy.DISPLAY, hatch_policy=config.HatchPolicy.NORMAL, lineweight_scaling=1.0)
    Frontend(RenderContext(d), b, config=c).draw_layout(l)
    pg = layout.Page(l.dxf.paper_width, l.dxf.paper_height, layout.Units.mm, margins=layout.Margins.all(0))
    f = Path(sys.argv[1]) / f"{nr}.png"; f.write_bytes(b.get_pixmap_bytes(pg, fmt="png", dpi=int(sys.argv[2]), settings=layout.Settings(fit_page=False, scale=1))); print(f)
