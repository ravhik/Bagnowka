# -*- coding: utf-8 -*-
"""E5 rev. B — opis etapu rozwinięć (HTML → PDF) + scalenie z arkuszami E5-01…E5-11; CSV rejestru zmian i zestawienia elementów."""
import csv
import subprocess

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e4c as D
import e4c_doc as CD
import e5
import e5b
import e5c
import qa_overlap as QA
import src

OUT = src.OUTP
esc, T, fmtxy = CD.esc, CD.T, CD.fmtxy
SHEETS = [("E5-01", "E5-01_Rozwiniecia_kuchnia_1", "Kuchnia — ściany A, B"), ("E5-02", "E5-02_Rozwiniecia_kuchnia_2", "Kuchnia — C, półwysep D/E, witryna F, przekrój 1-1"),
          ("E5-03", "E5-03_Rzut_zabudowy_kuchnia_spizarnia", "Rzut zabudowy kuchni i spiżarni 1:25"), ("E5-04", "E5-04_Rozwiniecia_spizarnia", "Spiżarnia P-A … P-D"),
          ("E5-05", "E5-05_Rozwiniecia_lazienka_1.05", "Łazienka 1.05"), ("E5-06", "E5-06_Rozwiniecia_WC_1.08", "WC gościnne 1.08"),
          ("E5-07", "E5-07_Rozwiniecia_lazienka_2.03_1", "Łazienka z sauną 2.03 (1/2)"), ("E5-08", "E5-08_Rozwiniecia_lazienka_2.03_2", "Łazienka z sauną 2.03 (2/2)"),
          ("E5-09", "E5-09_Rozwiniecia_sciany_TV", "Ściany TV: salon 1.09, sypialnia 1.07"), ("E5-10", "E5-10_Rozwiniecia_wiatrolap_1.01", "Wiatrołap 1.01"),
          ("E5-11", "E5-11_Rozwiniecia_sluza_1.12", "Śluza / garderoba 1.12")]
ROOM_OF = lambda pid: ("1.13" if pid in ("GN27", "GN28") else "1.05" if pid in ("GN9", "GN81", "GN50", "GN82") else "1.08" if pid == "GN83" else
                       "2.03" if pid in ("TS13", "W16", "GN38") else "1.09" if pid in ("TS08", "TH03") else "1.01" if pid == "TS01" else "1.12" if pid == "KL12" else "1.11")


def register():
    reg = []
    rev2 = {p["id"]: p for p in src.SPEC["points"]}
    for pid, (xy, h, d, rg, sy) in e5.E5_PTS.items():
        if rg != "WE":
            continue
        p = rev2.get(pid)
        was = f"{fmtxy(p['xy'])}, h {p['h']}" if p else "nowy (E4)"
        reg.append(("WE", pid, ROOM_OF(pid), "gniazdo / łącznik / czujnik", f"{was} → {fmtxy(xy)}, h {h / 10:.0f}", d))
    for l in D.LUM:
        if l["id"].startswith(("Ku1", "Ku2", "Ku5")):
            g = l["xy"] if l["kind"] == "DL" else l["xy"][0] if l["kind"] == "PEN" else l["xy"][0][0]
            reg.append(("WE", l["id"], "1.11", "oprawa (E4-11)", f"→ {fmtxy(g)}", l["why"]))
    reg += [("WE", "AU01, AU02", "1.11", "głośniki", "→ (3,91; −10,27) / (3,91; −11,67)", "w rzędach opraw Ku1d / Ku1b"),
            ("WE", "Sp1, CZ4", "1.13", "oprawa / czujnik", "Sp1 → (5,00; −7,60…−8,16), CZ4 → (5,00; −8,44)", "oś przejścia spiżarni E5"),
            ("WE", "Ł3", "1.05", "LED nocne", "zabudowa w narożu płd.-zach. → pod podwieszaną szafką umywalkową", "światło nocne na posadzkę; zasilacz w szafce"),
            ("WE", "ŁP2.03.04", "2.03", "LED lustra", "lustro 70 × 70 → 60 × 60, do +1,75", "skos: sufit +1,82 przy krawędzi lustra"),
            ("WS", "Z1", "1.11", "zlewozmywak", "(2,90; −11,20) → (2,90; −10,97); ZW / CW h 0,50, K h 0,45", "oś zlewu w siatce modułów (= oś okna O1)"),
            ("WS", "ZM1", "1.11", "zmywarka", "(2,90; −10,55) → podłączenie pod zlewem", "zmywarka po płn. stronie zlewu"),
            ("WS", "OKAP", "1.11", "okap / kanał", "(2,90; −12,65) → (2,90; −12,27); pion −12,85 do korekty", "płyta w osi modułu 60"),
            ("WS", "U1", "1.05", "umywalki", "1 punkt (16,70; −7,90) → 2 umywalki w osiach 16,17 i 17,07: ZW / CW h 0,55, K DN40 h 0,48", "blat 180 z 2 umywalkami (E2 Z02)"),
            ("WS", "BD1", "1.05", "bidetta", "nowy: bateria podtynkowa z rączką (17,62; −9,72) h 0,65", "E2 Z03; ZW + CW"),
            ("WS", "U2", "1.08", "umywalka", "(12,93; −11,50) → oś umywalki 13,01", "8 cm — oś blatu 86"),
            ("WK", "O1", "1.11", "okno (PB)", "oś −11,07 → −10,97; FIX; dół +0,91 = blat, góra +2,28 (170 × 137)", "okno w osi zlewu, blat jako parapet"),
            ("WK", "SW05 / D4", "1.11/1.13", "otwór w ściance działowej", "położenie bez zmian; nadproże +2,05 → +2,22", "drzwi ukryte D4 w linii podziału nadstawek"),
            ("WK", "O11", "1.13/1.15", "okno wewnętrzne (PB)", "92 × 110, parapet +0,91 = blat, rozwierne do garażu, klamka dwustronna", "podawanie zakupów z garażu"),
            ("WK", "O3", "1.05", "okno (PB)", "szkło mleczne do +1,60 (decyzja inwestora)", "okno od posadzki obok WC — prywatność"),
            ("WK", "1.01/1.12", "1.12", "drzwi", "D3 przesuwne 90 → drzwi rozwierne 80/205 do śluzy z magnesem (decyzja inwestora)", "D3 nie mieści się na ścianie po żadnej stronie otworu")]
    return [(r[0], f"{r[0]}-E5-{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]


def main():
    pod = OUT / "Podglad"
    qa = {}
    for num, *_ in SHEETS:
        f = src.GEN / "out" / f"{num}.dxf"
        t, tt, ts, tl = QA.check(f)
        qa[num] = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(f)))
    reg = register()
    with open(OUT / "CSV" / "E5_rejestr_zmian.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Rejestr", "Nr", "ID", "Pom.", "Rodzaj", "Zmiana", "Uzasadnienie"])
        w.writerows(reg)
    items = e5.ITEMS_K + e5.ITEMS_P + e5b.ITEMS_L + e5b.ITEMS_W + e5b.ITEMS_2 + e5c.ITEMS_TV + e5c.ITEMS_E + e5c.ITEMS_G
    with open(OUT / "CSV" / "E5_elementy.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Nr", "Element", "Wymiary [cm]", "Wykończenie (E3)", "Uwagi"])
        w.writerows(items)
    for num, name, _ in SHEETS:
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=110).save(str(pod / f"{name}.png"))
    kc = D.zone_stats(D.SCENES["Pełne (Goście / sprzątanie)"], "Pełne (Goście / sprzątanie)")
    H = [STYLE]
    H.append("<h1>Bagnówka — E5: rozwinięcia ścian 1:25</h1>"
             "<p class='meta'>2026-12-10 • kuchnia, spiżarnia, łazienki 1.05 / 1.08 / 2.03, ściany TV salonu i sypialni, wiatrołap, śluza • podstawa: E2 rev. D, E3, "
             "E4 rev. B, PW elektryki rev2, PW IS wyd. 0, PB</p>")
    H.append("<div class='box'><b>Uwagi inwestora do E5 rev. B — wprowadzone.</b><ul>"
             "<li><b>Okno O1 FIX.</b> Blat dochodzi do szyby i jest parapetem (+0,91). Okno stałe usuwa kolizję z baterią; przekrój 1-1 pokazuje blat w ościeżu.</li>"
             "<li><b>Sprzęty narysowane dokładnie, wygląd realistyczny:</b>"
             "<ul><li>wypełnienia w kolorach palety E3: fronty dąb z usłojeniem i lakier, konglomerat, płytki z fugami 60 × 120, szkło, stal;</li>"
             "<li>AGD i armatura z detalami: piekarnik z panelem i szybą, okap z kominem, lodówka Haier Cube, bateria z wylewką, ekspres, Talis E, WC na stelażu, kabina, sauna, TV, kolumny, kominek;</li>"
             "<li>drzwi i okna z ramą, skrzydłem, klamką i kierunkiem otwierania;</li>"
             "<li>meble ruchome: hokery, pufa, roślina.</li></ul></li>"
             "<li>Narożna z półkami, O11 otwierane do garażu — bez zmian.</li></ul></div>")
    H.append("<h2>1. Arkusze</h2>" + T(["Nr", "Zawartość", "Teksty / kolizje"], [[n, d, f"{qa[n][0]} / {qa[n][1]}"] for n, _, d in SHEETS]))
    H.append("<p>Każde rozwinięcie pokazuje:</p><ul>"
             "<li>przegrody i strop (na poddaszu sufit pod skosem) w przekroju;</li>"
             "<li>fronty z fugą 3 mm i kierunkiem otwierania;</li>"
             "<li>łańcuchy wymiarowe: moduły, położenie punktów instalacji, otwory i wymiar całkowity od lic ścian;</li>"
             "<li>rzędne poziomów, oprawy E4 z odległością od ściany;</li>"
             "<li>numery elementów powiązane z zestawieniem na arkuszu.</li></ul>")
    H.append("<h2>2. Co wyszło dopiero na rozwinięciach — i jak to rozwiązałem</h2><ol>"
             "<li><b>Kuchnia.</b>"
             "<ul><li>Zlew i okno w jednej osi; moduły 60 / 60 / 60 / 80 / 60 i narożna 33,5.</li>"
             "<li>Słupek piekarnika i lodówka przesunięte 20 cm, więc otwór do spiżarni zostaje na miejscu.</li>"
             "<li>Gniazda poza oknem i przy sprzętach z dostępem bez ich wysuwania.</li>"
             f"<li>Blat {kc[0]['Em']} lx, przy płycie {kc[1]['Em']} lx.</li></ul></li>"
             "<li><b>Łazienka 1.05.</b>"
             "<ul><li>Gniazdo GN82 przy WC wypadało w strefie 2 natrysku (zakaz) — przeniesione na drugą stronę WC.</li>"
             "<li>GN50 było zasłonięte szafką lustrzaną — obniżone nad blat.</li>"
             "<li>Taśma Ł3 z rev2 wisiała w miejscu, którego nie ma w obecnym układzie — teraz świeci pod szafką umywalkową.</li>"
             "<li>PW IS ma jedną umywalkę zamiast dwóch — rozdzielone podejścia (WS).</li>"
             "<li>Okno O3 sięga posadzki tuż obok WC — szkło mleczne do +1,60.</li></ul></li>"
             "<li><b>Łazienka 2.03 (skos).</b>"
             "<ul><li>Lustro z E4 sięgało +1,85, a sufit nad nim ma +1,82 — zmniejszone do 60 × 60 (do +1,75).</li>"
             "<li>WC na niskim stelażu (+1,10) przy ściance kolankowej +1,21.</li>"
             "<li>Czujnik TS13 z rev2 wypadał w otworze drzwi, a sterownik sauny W16 był wewnątrz kabiny — oba przeniesione.</li></ul></li>"
             "<li><b>Salon.</b> Czujnik CO₂/RH/T TH03 stał tuż przy kominku (fałszywe odczyty) — przeniesiony na drugi koniec ściany. TS08 wypadał pod krawędzią zabudowy TV.</li>"
             "<li><b>Wiatrołap i śluza.</b>"
             "<ul><li>Termostat TS01 z rev2 nie leżał na żadnej ścianie, a przycisk bramy KL12 był w ościeżu.</li>"
             "<li>Drzwi przesuwne 90 cm do śluzy nie mieszczą się po żadnej stronie otworu (85,5 cm / 23,5 cm ściany, po stronie śluzy szafy). "
             "Drzwi otwierane do wiatrołapu kolidowałyby z drzwiami z garażu, więc proponuję drzwi 80 otwierane do śluzy.</li></ul></li></ol>")
    H.append(f"<h2>3. Rejestr zmian dla innych branż ({len(reg)} pozycji)</h2>")
    H.append(T(["Nr", "ID", "Pom.", "Rodzaj", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5], r[6]] for r in reg], "s"))
    H.append("<h2>4. Decyzje inwestora (2026-12-10)</h2><ol>"
             "<li>Wejście do śluzy 1.12: drzwi 80/205 otwierane do śluzy, z magnesem do trzymania otwartych.</li>"
             "<li>Okno O3 w łazience 1.05: szkło mleczne do +1,60.</li>"
             "<li>Łazienka 1.05 bez grzejnika (ogrzewanie podłogowe wg PW IS).</li></ol>"
             "<p>Etap E5 zamknięty — dalej E6: ogród.</p>")
    H.append("<h2>5. Pliki</h2><ul><li>E5_rozwiniecia.pdf — ten opis + 11 arkuszy A2 1:25</li><li>DWG\\ i PDF\\: E5-01 … E5-11</li>"
             "<li>CSV\\: E5_elementy.csv, E5_rejestr_zmian.csv</li><li>Zaktualizowane w E4: E4-11, E4-01 … E4-04, E4B_oswietlenie.pdf</li></ul></body></html>")
    hp = src.GEN / "out" / "E5_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E5_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    "--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wr = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        wr.add_page(p)
    for num, name, _ in SHEETS:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            wr.add_page(p)
    with open(OUT / "E5_rozwiniecia.pdf", "wb") as f:
        wr.write(f)
    print(f"opis {n} str. + {len(SHEETS)} arkuszy; QA {qa}; rejestr {len(reg)} (WE {sum(r[0] == 'WE' for r in reg)}, WS {sum(r[0] == 'WS' for r in reg)}, WK {sum(r[0] == 'WK' for r in reg)})")


STYLE = """<html><head><meta charset='utf-8'><style>
@page { size: A4 landscape; margin: 11mm 12mm 11mm 13mm; } body { font-family: Arial, sans-serif; font-size: 8.8pt; line-height: 1.36; color:#111; }
h1 { font-size: 16pt; margin: 0 0 1mm 0; } h2 { font-size: 11pt; margin: 4mm 0 1.5mm 0; border-bottom: 1px solid #999; page-break-after: avoid; }
p { margin: 1mm 0; } li { margin: 0.6mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.5mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.4pt; } td { font-size: 7.6pt; } table.s td { font-size: 7.2pt; } tr { page-break-inside: avoid; }
.box { border: 1px solid #555; padding: 2mm 3mm; margin: 2mm 0; background: #f6f6f6; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
</style></head><body>"""

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
