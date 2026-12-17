# -*- coding: utf-8 -*-
"""E2 rev. C: karty pomieszczeń (pozycje W01/W02 z ich numerami + korekty Z-xx, wykończenia wg kodów) i opis → PDF; scalenie z arkuszami."""
import html
import json
import subprocess

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e0_plans as P
import e2_cards as C
import e2b
import e2c
import e2d
import qa_overlap as QA
import src

OUT = src.OUTP
esc = lambda s: html.escape(str(s))
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CSS = """<style>@page { size: A4; margin: 12mm 12mm 12mm 14mm; } body { font-family: Arial, sans-serif; font-size: 8.4pt; line-height: 1.3; color:#111; }
.card { page-break-after: always; } h1 { font-size: 14pt; margin: 0 0 1mm 0; } h2 { font-size: 10pt; margin: 2mm 0 1mm 0; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
img { max-width: 100%; max-height: 105mm; display: block; margin: 1mm auto 2mm auto; border: 0.5px solid #bbb; } .kor { color: #c00; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.6mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.8pt; } td { font-size: 7.6pt; } .box { border: 1px solid #c33; padding: 2mm; margin: 2mm 0; background: #fff6f4; }</style>"""


def pdf(html_text, name):
    hp = src.GEN / "out" / f"{name}.html"
    hp.write_text(html_text, encoding="utf-8")
    out = src.GEN / "out" / f"{name}.pdf"
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header", "--allow-file-access-from-files",
                    f"--print-to-pdf={out}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return out


def cards():
    data = json.loads((src.DATA / "e2c.json").read_text(encoding="utf-8"))
    H = ["<html><head><meta charset='utf-8'>" + CSS + "</head><body>"]
    for r in P.E0["rooms"]:
        room, fl = r[0], (0 if r[3] == "parter" else 1)
        sh = data[f"E2-0{fl + 1}"]
        removed = {x[1] for x in sh["removed"]}
        img = C.crop(fl, room)
        fin = e2b.ROOMFIN[room]
        H.append(f"<div class='card'><h1>{room} {esc(r[1])}</h1><div class='meta'>{'parter' if fl == 0 else 'piętro'} • pow. {str(f'{r[4]:.2f}').replace('.', ',')} m² (PB) • wysokość: {esc(r[6])}</div>")
        H.append(f"<img src='{img.as_uri()}'>")
        doors = sorted({e2b.DOORCODE.get(tuple(o['xy'])) for o in P.E0["openings"] if o['kond'] == fl and ' → ' in o['room'] and room in o['room'].split(' → ')} - {None})
        win = [f"{o['id']} {o['w']:.2f} × {o['h']:.2f}".replace(".", ",") + (f" (parapet {o['hp']:.2f})".replace(".", ",") if o['hp'] else "") +
               (" → parapet 1,05 (K14)" if o['id'] == "O1" else "") for o in P.E0["openings"] if o['kond'] == fl and o['room'] == room and o['h'] and ' → ' not in o['room']]
        rows = [("Posadzka", fin[0], "; ".join(e2b.FIN[c] for c in e2b.FIN if c.startswith("P") and c in fin[0])),
                ("Ściany", fin[1], "; ".join(f"{c}: {e2b.FIN[c]}" for c in e2b.FIN if c.startswith("Ś") and c in fin[1])),
                ("Sufit", fin[2], ""), ("Listwy / cokół", fin[3], e2b.FIN.get(fin[3], "")),
                ("Drzwi", ", ".join(doors) or "—", "; ".join(f"{c}: {e2b.FIN[c]}" for c in doors if c in e2b.FIN)),
                ("Okna i osłony", "; ".join(win) or "—", C.OSLONY.get(room, "wg rev2"))]
        H.append("<h2>Wykończenie</h2><table><thead><tr><th style='width:14%'>Element</th><th style='width:22%'>Kod / zakres</th><th>Opis</th></tr></thead><tbody>" +
                 "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td><td>{esc(c)}</td></tr>" for a, b, c in rows) + "</tbody></table>")
        its = []
        for it in sorted(sh["items"], key=lambda i: i["num"] or "99"):
            if it["room"] != room or it["name"] in removed:
                continue
            x1, y1, x2, y2 = it["rect"]
            if it["name"] in data.get("created", {}):
                zid, fid = data["created"][it["name"]]
                z = next(c for c in e2d.CORR if c[0] == zid)
                its.append((it["num"] or "—", e2b.SPEC.get(fid, it["name"].split("_", 1)[1].replace("_", " ")), f"{(x2 - x1) / 10:.0f} × {(y2 - y1) / 10:.0f}", zid, z[7]))
                continue
            key = it["name"].split("_", 1)[1] if "_" in it["name"] else it["name"]
            key = key.rstrip("_AB0123456789") if key.startswith("Krzeslo") else key
            spec = next((v for k, v in e2c.SRC_DESC.items() if key.startswith(k)), key.replace("_", " "))
            its.append((it["num"] or "—", spec, f"{(x2 - x1) / 10:.0f} × {(y2 - y1) / 10:.0f}", "W01/W02", ""))
        made = {v[0] for v in data.get("created", {}).values()}
        for zid, f_, rm_, rem, new, nm, desc, srcs in e2d.CORR:
            if f_ == fl and rm_ == room:
                its.append(("—", desc, "", zid, srcs))
        H.append("<h2>Wyposażenie (numery jak na rzucie W01/W02; korekty na czerwono)</h2><table><thead><tr><th style='width:7%'>Nr</th><th>Pozycja / specyfikacja</th>"
                 "<th style='width:12%'>Wymiary [cm]</th><th style='width:9%'>Źródło</th><th style='width:16%'>Podstawa</th></tr></thead><tbody>" +
                 "".join(f"<tr class='{'kor' if row[3].startswith('Z') else ''}'>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in its) + "</tbody></table></div>")
    H.append("</body></html>")
    out = pdf("\n".join(H), "E2c_karty")
    (OUT / "E2_karty_pomieszczen.pdf").write_bytes(out.read_bytes())
    return fitz.open(str(out)).page_count


def main():
    n_cards = cards()
    data = json.loads((src.DATA / "e2c.json").read_text(encoding="utf-8"))
    qa = []
    for num in ("E2-01", "E2-02"):
        t, tt, ts, tl = QA.check(src.GEN / "out" / f"{num}.dxf", skip_layers=("A_", "K_", "REF", "W_Tabele"))
        qa.append((num, len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(src.GEN / "out" / f"{num}.dxf"))))
    rows = "".join(f"<tr><td>{z}</td><td>{r}</td><td>{esc(d)}</td><td>{esc(s)}</td></tr>" for z, f, r, rm, n, nm, d, s in e2d.CORR)
    H = ["<html><head><meta charset='utf-8'>" + CSS + "</head><body>",
         "<h1>Bagnówka — koncepcja wnętrz<br>E2 Układ funkcjonalny (rev. D)</h1><p class='meta'>2026-12-10 • podstawa: projekt funkcjonalny W01/W02</p>",
         "<div class='box'><b>Zasada rev. C (uwaga inwestora):</b> projekt funkcjonalny W01/W02 przejęty bez zmian — układ i bloki mebli, numery pozycji, ramki pomieszczeń. "
         "Naniesiono wyłącznie punktowe korekty Z01–Z20 wynikające z decyzji ([S], ankiety, rozstrzygnięcia K) oraz usprawnienia mebli Z21–Z25 (sofa głęboka L, stół 200 × 95 z przejściami 0,90, blat narożny kuchni, szafa na pościel i kącik czytania w holu, odkurzacz w 2.07). Rev. D: każdy nowy element jest blokiem W01 (W{pom}-{nr}_{nazwa}, geometria na warstwie 0) wstawionym na W_Meble lub W_Sanitarne_AGD, numery na W_Numer_wyposazenia, drzwi na A_Stolarka, znaczniki Z-xx na osobnej warstwie W-KOREKTY-ZNACZNIKI. "
         "Wycofano z rev. A/B: nowe drzwi 1.06 → 1.05 (łazienka zostaje z wejściem z korytarza), własne ustawienie łóżek i szaf na piętrze (pokoje dzieci jak W02), arkusze wariantów. "
         f"Kontrola korekt (mieszczenie w pomieszczeniu, skrzydła drzwi, nakładanie na meble W01/W02): {len(data['errors'])} błędów; QA tekstów: {sum(q[2] for q in qa)} kolizji.</div>",
         "<h2>Korekty względem W01/W02</h2><table><thead><tr><th>Z</th><th>Pom.</th><th>Korekta</th><th>Podstawa</th></tr></thead><tbody>" + rows + "</tbody></table>",
         "<h2>Decyzje do potwierdzenia</h2><ol><li>Każda korekta Z01–Z25 — akceptacja albo powrót do stanu W01/W02.</li><li>J1 (rev2) wymaga przesunięcia nad nową oś stołu (9,20; −11,45) — WE.</li>"
         "<li>Z07 ściana przy półwyspie: kieszeń GK z LED (rekomendacja) lub witryna 35.</li><li>Z02 umywalki 1.05: Corian zintegrowany lub konglomerat + 2 podblatowe.</li>"
         "<li>Z18 sauna: 210 × 120 w obudowie W02 lub powiększenie obudowy (maks. ≈230 × 200).</li><li>Ping-pong w 2.06/2.07 — bez zmian w W02 do czasu decyzji (wnęka kosztem 2.07 lub złożony stół w niskiej części 2.06).</li></ol>",
         f"<h2>Pliki</h2><ul><li>E2_uklad_funkcjonalny.pdf (ten opis + arkusze E2-01, E2-02 A2 1:50)</li><li>E2_karty_pomieszczen.pdf ({n_cards} str.: rzut, wykończenie wg kodów, pozycje W01/W02 i korekty)</li>"
         "<li>DWG/, PDF/: E2-01_Uklad_parter, E2-02_Uklad_pietro</li><li>_archiwum/E2_rev_A_B — poprzednie wersje</li><li>_generator: e2d.py (W01/W02 + korekty, bloki) → qa_overlap.py → CADCraft → e2c_doc.py</li></ul></body></html>"]
    opis = pdf("\n".join(H), "E2c_opis")
    w = PdfWriter()
    for p in PdfReader(str(opis)).pages:
        w.add_page(p)
    for name in ("E2-01_Uklad_parter", "E2-02_Uklad_pietro"):
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            w.add_page(p)
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=110).save(str(OUT / "Podglad" / f"{name}.png"))
    with open(OUT / "E2_uklad_funkcjonalny.pdf", "wb") as f:
        w.write(f)
    print("karty:", n_cards, "| błędy korekt:", len(data["errors"]), "| QA:", qa)


if __name__ == "__main__":
    main()
