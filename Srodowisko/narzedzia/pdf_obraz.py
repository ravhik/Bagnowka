# -*- coding: utf-8 -*-
"""CADCraft nie drukuje obrazów rastrowych (encja IMAGE) — skrypt podkłada je pod wektory gotowego PDF w położeniu odczytanym z DXF. Uruchamiać po każdym druku.
pdf_obraz.py [nr…]; bez argumentów: wszystkie arkusze P3-* + scalony komplet PDF."""
import io, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ezdxf, pymupdf
from PIL import Image
from bagnowka import sciezki as S
MM = 72 / 25.4
def podloz(nr):
    f = S.WYJ["pdf"] / f"{nr}.pdf"; d = ezdxf.readfile(S.WYJ["dxf"] / f"{nr}.dxf"); lay = next(l for l in d.layouts if l.name != "Model")
    ob = list(lay.query("IMAGE"))
    if not ob: return 0
    p = pymupdf.open(f); pg = p[0]
    if pg.get_images(): return -1                                          # już podłożone
    H = pg.rect.height
    for e in ob:
        w, h = e.dxf.u_pixel.magnitude * e.dxf.image_size.x, e.dxf.v_pixel.magnitude * e.dxf.image_size.y; x, y = e.dxf.insert.x, e.dxf.insert.y
        im = Image.open(e.image_def.dxf.filename).convert("RGB"); n = int(w / 25.4 * 250)
        if im.width > n: im = im.resize((n, round(im.height * n / im.width)), Image.LANCZOS)
        b = io.BytesIO(); im.save(b, "JPEG", quality=90)
        pg.insert_image(pymupdf.Rect(x * MM, H - (y + h) * MM, (x + w) * MM, H - y * MM), stream=b.getvalue(), overlay=False)
    t = f.with_suffix(".tmp.pdf"); p.save(t, garbage=3, deflate=True); p.close(); t.replace(f)
    return len(ob)
if __name__ == "__main__":
    wyb = sys.argv[1:] or [f.stem for f in sorted(S.WYJ["pdf"].glob("P3-*.pdf"))]
    for n in wyb: print(n, "obrazy:", podloz(n))
    if not sys.argv[1:]:
        k = pymupdf.open()
        for n in wyb:
            with pymupdf.open(S.WYJ["pdf"] / f"{n}.pdf") as q: k.insert_pdf(q)
        k.set_toc([[1, n, i + 1] for i, n in enumerate(wyb)]); k.save(S.WYJ["pdf"] / f"Komplet_rysunkow_{S.REW}.pdf", garbage=3, deflate=True); print("komplet:", len(k), "arkuszy")
