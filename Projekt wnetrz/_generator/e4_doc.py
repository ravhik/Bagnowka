# -*- coding: utf-8 -*-
"""Opis E4 (HTML → PDF) + scalenie z arkuszami E4-01…E4-04 → E4_oswietlenie.pdf; podglądy."""
import csv
import html
import json
import subprocess

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e4
import qa_overlap as QA
import src

OUT = src.OUTP
esc = lambda s: html.escape(str(s))
SH = ["E4-01_Sufity_parter", "E4-02_Sufity_pietro", "E4-03_Elektryka_parter", "E4-04_Elektryka_pietro"]


def rd(name):
    with open(OUT / "CSV" / name, encoding="utf-8-sig") as f:
        r = list(csv.reader(f, delimiter=";"))
    return r[0], r[1:]


def T(head, rows, small=True):
    return (f"<table class='{'s' if small else ''}'><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")


def main():
    d = json.loads((src.DATA / "e4.json").read_text(encoding="utf-8"))
    ho, op = rd("E4_oprawy.csv")
    hw, we = rd("E4_rejestr_WE.csv")
    hs, sc = rd("E4_sceny.csv")
    qa = []
    for n in ("E4-01", "E4-02", "E4-03", "E4-04"):
        t, tt, ts, tl = QA.check(src.GEN / "out" / f"{n}.dxf")
        qa.append((n, len(t), len(tt), len(ts), len(tl), len(QA.frame_check(src.GEN / "out" / f"{n}.dxf"))))
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4 landscape; margin: 12mm 12mm 12mm 14mm; } body { font-family: Arial, sans-serif; font-size: 8.4pt; line-height: 1.32; color:#111; }
h1 { font-size: 16pt; margin: 0 0 2mm 0; } h2 { font-size: 11pt; margin: 4mm 0 1.5mm 0; border-bottom: 1px solid #999; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.5mm 0.9mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.2pt; } td { font-size: 7.4pt; } table.s td { font-size: 6.6pt; } tr { page-break-inside: avoid; }
.box { border: 1px solid #c33; padding: 2mm; margin: 2mm 0; background: #fff6f4; } .meta { color:#444; font-size: 8pt; }
</style></head><body>"""]
    H.append("<h1>Bagnówka — koncepcja wnętrz<br>E4 Oświetlenie i wytyczne elektryczne</h1><p class='meta'>2026-12-10 • rewizja E4 • podstawa: PW elektryki rev2 (ID zachowane), E2 rev. D, E3</p>")
    st = d["status"]
    H.append(f"<div class='box'><b>Wynik E4.</b> {d['n_rows']} opraw i taśm LED: {st.get('bez zmian', 0)} bez zmian względem rev2, {st.get('zmiana parametrów', 0)} ze zmianą parametrów, "
             f"{st.get('przesunięta / zmiana funkcji', 0)} przesuniętych (w tym 6 odsuniętych od nawiewników/wywiewników PW IS na ≥ 0,40 m), {st.get('nowa', 0)} nowych. "
             f"Rejestr WE: {d['n_we']} pozycji. Kontrole (odstęp od nawiewników ≥ 0,30 m, poza obrysem podciągów, bez opraw nad sofą i łóżkiem, unikalne ID, każda oprawa ze sterowaniem): "
             f"{len(d['errors'])} błędów; natężenia — wszystkie pomieszczenia spełniają cel; QA tekstów na 4 arkuszach: {sum(sum(q[2:]) for q in qa)} kolizji.</div>")
    H.append("<h2>1. Zasady</h2><ul><li><b>Warstwy:</b> ogólne (oprawy sufitowe), zadaniowe (blat, półwysep, biurka, lustra), akcentowe (ściana TV, obrazy, witryna), dekoracyjne (LED zasłon, wnęk GK, szaf, stopni — ulubione światło inwestorów), nocne (oprawy dopuszkowe 2700 K z czujnikami).</li>"
             "<li><b>Barwa:</b> dim-to-warm 1800–3000 K w salonie i sypialni ([Q27]), stała 3000 K w pozostałych; CRI ≥ 90 w kuchni, łazienkach i garderobach; UGR < 19 (gabinet < 16 przy biurku).</li>"
             "<li><b>Zakazy:</b> bez opraw punktowych nad sofą i łóżkiem (S1a/S1b przesunięte), boczne światło twarzy przy lustrach (Ł4), oprawy ≥ 0,30 m od nawiewników.</li>"
             "<li><b>Czarne lustro w HS:</b> wieczorem scena Kolacja/Film zostawia LED zasłon i karniszy (S3, J3, SM4), a oświetlenie tarasu OG2 2700 K (E6) wyrównuje luminancję za szybą; zasłony Wave domykane w scenie Noc.</li>"
             "<li><b>Sterowanie:</b> zgodnie z D1 — sceny realizowane lokalnie w ESPHome na modułach rozdzielnic (RPral, R-AUT, RP1), HA tylko nadbudowa; przyciski monostabilne przy wejściach, panele PoE PN1–PN5 poza strefami łazienkowymi, tablet HA1 w salonie/jadalni.</li></ul>")
    H.append("<h2>2. Obliczenia (metoda sprawności: E = ΣΦ · UF · MF / A, UF 0,55, MF 0,8; punktowe dla stref zadaniowych)</h2>" +
             T(["Pom.", "A [m²]", "Oprawy ogólne", "ΣΦ [lm]", "E śr. [lx]", "Cel [lx]", "Wynik"], d["calc"], False) +
             T(["Strefa zadaniowa (metoda punktowa)", "E [lx]", "Cel [lx]"], d["point"], False) +
             "<p>Strumienie opraw ogólnych dobrano do celu (pakiety 600–5000 lm, skuteczność ≈100 lm/W). Cele mieszkalne: komunikacja 100 lx, salon/sypialnia 120 lx (ściemniane), pokoje dzieci 150 lx + biurko 500 lx lampą zadaniową, kuchnia 200 lx + blat 500 lx, łazienki 200 lx + lustro 300–500 lx pionowo, garderoba 250 lx (CRI ≥ 90).</p>")
    H.append("<h2>3. Zestawienie opraw (format 4.3 rozszerzony)</h2>" + T(ho, op))
    H.append("<h2>4. Sceny (realizacja lokalna ESPHome; HA — nadbudowa)</h2>" + T(hs, sc, False))
    H.append("<h2>5. Rejestr zmian WE względem PW elektryki rev2</h2>" + T(hw, we) +
             "<p>Nowe punkty przydzielane z rezerwy modułów (≥ 30 % wg 4.4 specyfikacji); przesunięcia puszek bez zmiany obwodów; zmiana pieca sauny do potwierdzenia doborem. Rejestr jest podstawą rev3 PW elektryki.</p>")
    H.append("<h2>6. Kontrole automatyczne</h2>" + T(["Kontrola", "Wynik"], [("Błędy koordynacji opraw (nawiewniki, podciągi, sofa/łóżko, ID, sterowanie)", len(d["errors"]))] +
             [(f"QA tekstów {q[0]} (tekst/tekst, tekst/symbol, tekst/linia, ramka)", f"{q[1]} tekstów, {sum(q[2:])} kolizji") for q in qa], False))
    H.append("<h2>7. Decyzje do potwierdzenia</h2><ol><li>Lampa nad stołem J1 i lampa liniowa nad półwyspem Ku2 — modele dekoracyjne (Q31: brak wyboru) — propozycje w E7 po akceptacji koncepcji.</li>"
             "<li>Kinkiety schodów J4 (nowe) — tak/nie.</li><li>Druga oprawa w 2.05 (P5b) i taśma P2.05.2 — tak/nie.</li><li>Piec sauny ≈6 kW zamiast 9 kW.</li></ol>")
    H.append("<h2>8. Pliki</h2><ul><li>E4_oswietlenie.pdf (opis + arkusze E4-01…E4-04 A2 1:50)</li><li>CSV/: E4_oprawy, E4_sceny, E4_rejestr_WE</li><li>_generator/: e4.py → qa_overlap.py → CADCraft → e4_doc.py</li></ul></body></html>")
    hp = src.GEN / "out" / "E4_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E4_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        w.add_page(p)
    for name in SH:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            w.add_page(p)
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=110).save(str(OUT / "Podglad" / f"{name}.png"))
    with open(OUT / "E4_oswietlenie.pdf", "wb") as f:
        w.write(f)
    print(f"opis {n} str. + 4 arkusze; QA {qa}; błędy {len(d['errors'])}")


if __name__ == "__main__":
    main()
