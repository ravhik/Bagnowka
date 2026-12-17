# -*- coding: utf-8 -*-
"""Karty pomieszczeń E2 (A4, HTML → PDF Edge): wycinek rzutu z arkusza E2-01/E2-02 (PDF z CADCraft), wykończenia wg kodów
(posadzka, ściany, sufit, listwy, drzwi, okna i osłony) oraz specyfikacja pozycji wyposażenia z numerami jak na rzucie."""
import html
import subprocess

import pymupdf as fitz

import e1
import e2
import e2b
import src

OUT = src.OUTP
IMG = src.GEN / "out" / "karty"
IMG.mkdir(exist_ok=True)
esc = lambda s: html.escape(str(s))
MM = 72 / 25.4
SHEET_PDF = {0: OUT / "PDF" / "E2-01_Uklad_parter.pdf", 1: OUT / "PDF" / "E2-02_Uklad_pietro.pdf"}
OSLONY = {"1.04": "żaluzje fasadowe N1/N2, karnisz z LED (N10)", "1.07": "żaluzja N3, karnisz elektryczny N4 dwuszynowy z LED, zasłony zaciemniające",
          "1.09": "żaluzja N5, karnisz N6: zasłony Wave na szynach podwójnych + tor na lampki, LED", "1.10": "żaluzja N7, karnisz N8 w kieszeni GK (K21)",
          "1.05": "dolna część O3 szkło matowe/folia", "2.06": "PDLC w O9", "2.02": "dolna kwatera O8 VSG do 1,1 m", "2.04": "dolna kwatera O8 VSG do 1,1 m",
          "2.05": "dolna kwatera O8 VSG do 1,1 m", "2.01": "dolna kwatera O8 VSG do 1,1 m"}


def crop(floor, room):
    d = fitz.open(str(SHEET_PDF[floor]))
    pg = d[0]
    x1, y1, x2, y2 = src.room_polys(floor)[room].buffer(700).bounds
    X0, Y0 = -2300.0, -19200.0
    px = lambda x: (x - X0) / 50 * MM
    py = lambda y: (420 - (y - Y0) / 50) * MM
    clip = fitz.Rect(px(x1), py(y2), px(x2), py(y1)) & pg.rect
    zoom = min(3.2, 520 / max(clip.width, 1))
    p = IMG / f"{room}.png"
    pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip).save(str(p))
    return p


def main():
    prog = {r[0]: r for r in e1.PROGRAM}
    rooms = [r for r in __import__("e0_plans").E0["rooms"]]
    ops = __import__("e0_plans").E0["openings"]
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4; margin: 12mm 12mm 12mm 14mm; } body { font-family: Arial, sans-serif; font-size: 8.4pt; line-height: 1.3; color:#111; }
.card { page-break-after: always; } h1 { font-size: 14pt; margin: 0 0 1mm 0; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
img { max-width: 100%; max-height: 105mm; display: block; margin: 1mm auto 2mm auto; border: 0.5px solid #bbb; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.6mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.8pt; } td { font-size: 7.6pt; } h2 { font-size: 10pt; margin: 2mm 0 1mm 0; }
</style></head><body>"""]
    for r in rooms:
        room, fl = r[0], (0 if r[3] == "parter" else 1)
        if room not in e2b.ROOMFIN:
            continue
        img = crop(fl, room)
        fin = e2b.ROOMFIN[room]
        numsR = e2b.numbering(fl, "R")
        numsV = e2b.numbering(fl, "V")
        pr = next((p for p in e1.PROGRAM if room in p[0].split("/") or p[0] == room), None)
        H.append("<div class='card'>")
        H.append(f"<h1>{room} {esc(r[1])} — {esc(r[2])}</h1><div class='meta'>{'parter' if fl == 0 else 'piętro'} • pow. {str(f"{r[4]:.2f}").replace(".", ",")} m² (PB) • wysokość: {esc(r[6])}</div>")
        if pr:
            H.append(f"<div class='meta'><b>Użytkownicy:</b> {esc(pr[1])} • <b>funkcje:</b> {esc(pr[2])}</div>")
        H.append(f"<img src='{img.as_uri()}'>")
        doors = sorted({e2b.DOORCODE.get(tuple(o['xy'])) for o in ops if o['kond'] == fl and ' → ' in o['room'] and room in o['room'].split(' → ')} - {None})
        win = [f"{o['id']} {o['w']:.2f} × {o['h']:.2f}".replace(".", ",") + (f" (parapet {o['hp']:.2f})".replace(".", ",") if o['hp'] else "") + (" → parapet 1,05 wg K14 (okno 1,70 × 1,25)" if o['id'] == "O1" else "")
               for o in ops if o['kond'] == fl and o['room'] == room and o['h'] and ' → ' not in o['room']]
        fin_rows = [("Posadzka", fin[0], "; ".join(e2b.FIN.get(c.strip()[:2], "") for c in fin[0].replace("/", " ").split() if c.strip()[:2] in e2b.FIN)),
                    ("Ściany", fin[1], "; ".join(f"{c}: {e2b.FIN[c]}" for c in e2b.FIN if c.startswith("Ś") and c in fin[1])),
                    ("Sufit", fin[2], ""), ("Listwy / cokół", fin[3], e2b.FIN.get(fin[3], "")),
                    ("Drzwi", ", ".join(doors) or "—", "; ".join(f"{c}: {e2b.FIN[c]}" for c in doors if c in e2b.FIN)),
                    ("Okna i osłony", "; ".join(win) or "—", OSLONY.get(room, "żaluzje fasadowe wg rev2 (jeśli występują)"))]
        H.append("<h2>Wykończenie</h2><table><thead><tr><th style='width:14%'>Element</th><th style='width:22%'>Kod / zakres</th><th>Opis</th></tr></thead><tbody>" +
                 "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in fin_rows) + "</tbody></table>")
        rows = []
        for f in e2.F_:
            if f[1] != fl or f[2] != room:
                continue
            inR, inV = "R" in f[7], ("V" in f[7] and "R" not in f[7])
            n = numsR.get(f[0]) if inR else (("W-" + numsV[f[0]]) if f[0] in numsV else None)
            if n is None and f[0] != "K01":
                continue
            x1, y1, x2, y2 = f[3]
            dim = f"{(x2 - x1) / 10:.0f} × {(y2 - y1) / 10:.0f}" + (f" × h {f[4] / 10:.0f}" if f[4] else "")
            rows.append((n or "—", f[5] or e2b.SPEC.get(f[0], "")[:40], dim, e2b.SPEC.get(f[0], ""), "wariant" if inV else ("rekomendowany" if "V" not in f[7] else "oba")))
        if rows:
            H.append("<h2>Wyposażenie (numery jak na rzucie; „W-” = tylko wariant)</h2><table><thead><tr><th style='width:6%'>Nr</th><th style='width:18%'>Pozycja</th>"
                     "<th style='width:12%'>Wymiary [cm]</th><th>Specyfikacja / wykończenie</th><th style='width:10%'>Arkusz</th></tr></thead><tbody>" +
                     "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows) + "</tbody></table>")
        H.append("</div>")
    H.append("</body></html>")
    hp = src.GEN / "out" / "E2_karty.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = OUT / "E2_karty_pomieszczen.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(pdf, fitz.open(str(pdf)).page_count, "stron")


if __name__ == "__main__":
    main()
