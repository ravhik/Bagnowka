# -*- coding: utf-8 -*-
"""Opis E2 (HTML → PDF Edge) + scalenie z arkuszami E2-01…E2-04 → E2_uklad_funkcjonalny.pdf; podglądy PNG."""
import csv
import html
import subprocess

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e2
import qa_overlap as QA
import src

OUT = src.OUTP
esc = lambda s: html.escape(str(s))
SH = [("E2-01", "E2-01_Uklad_parter"), ("E2-02", "E2-02_Uklad_pietro"), ("E2-03", "E2-03_Warianty_parter"), ("E2-04", "E2-04_Warianty_pietro")]


def rd(name):
    with open(OUT / "CSV" / f"E2_{name}.csv", encoding="utf-8-sig") as f:
        r = list(csv.reader(f, delimiter=";"))
    return r[0], r[1:]


def T(head, rows, cls=""):
    return (f"<table class='{cls}'><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")


ROOMS = [
    ("1.11 Kuchnia", "Wariant 1 wg szkicu inwestora: ciąg zach. 4,20 (60 narożnik | 40 Aquaphor | 60 ekspres Solis z LED | 80 zlew ETAGON pod oknem | 60 zmywarka | 60 indukcja z okapem | 60); "
     "wysoka zabudowa płn. (40 | lodówka Haier 70 we wnęce 80 | cargo 30 | drzwi spiżarni licowane z frontami | słupek piekarnika 60 | 34 — dwa ostatnie pod biegiem schodów, h ≥ 2,40); "
     "półwysep 240 × 95 (3 × 80 po 3 szuflady, od jadalni 3 hokery standardowe). Przejścia 1,17 i 1,20 m. Ściana przy półwyspie: A — kieszeń GK z LED na zasłonę O6."),
    ("1.10 Jadalnia", "Stół 200 × 100 w osi (7,90; −11,53), rozkładany na wschód do 340 (12 krzeseł + 3 hokery = 15 os.); odstępy 1,45 (schody), 1,31 (HS), 1,05 (hokery), 1,24 (WC) — wszystkie ≥ 0,90 także po rozłożeniu. "
     "Pod schodami: szafa gospodarcza z LZ-J (h 2,0–2,4), stacja robota (h ≥ 1,5), legowisko psa (h 1,0–1,4). Wideodomofon i tablet HA1 przy wejściu do strefy."),
    ("1.09 Salon", "Sofa modułowa gł. 105 przy ścianie zach. z szezlongiem przy oknie, stolik 120 × 70, fotel obrotowy przy kominku; ściana TV (SN2): szafka RTV 240 × 45 na nóżkach, TV 85\" → 98\" (oś y −15,15), kolumny po bokach, "
     "fikus przy oknie; kominek narożny przy kominie (strefa x 12,46–13,46). Odległość oglądania ≈3,2 m. Choinka w narożniku płn.-zach."),
    ("1.08 WC", "WC na ścianie zach. (bez zmian PW IS), umywalka podblatowa z blatem 90 (miejsce na mydło i telefon) na ścianie płd., lustro LED na tle płytek ryflowanych."),
    ("1.05 Łazienka", "Blat 160 z 2 umywalkami na ścianie płn.; kabina 110 × 120 z drzwiami uchylnymi w narożniku płd.-wsch., wnęka z LED w ścianie płd. (SD, obudowa w garderobie — WK-02); "
     "WC + bidetta na ścianie zach.; wieszaki 3/2/1 przy kabinie; nowe drzwi z garderoby 1.06 (K21), drzwi z korytarza zostają."),
    ("1.06/1.07 Sypialnia", "Szafa 3,4 mb w przejściu (ściana SN2), garderoba 2,0 + 0,7 mb z drzwiami kasetowymi; łóżko 180 wezgłowiem do ściany wsch. (kinkiety SM2/SM3 bez przesunięć), szafki nocne, TV 75\" w płytkiej zabudowie na ścianie zach., kwiat w narożniku."),
    ("1.04 Gabinet", "Biurko przy ścianie płd. (okno wsch. z boku — bez odbić w monitorach, tło kamery: zamknięta szafa 1,2 mb), sofa rozkładana przy ścianie zach. (po rozłożeniu 2,0 m), panele akustyczne w E3."),
    ("1.01/1.12 Wejście", "Wiatrołap: na ścianie z pralnią konsola podwieszana, pufa i 2 pionowe lustra z LED (A); garderoba 1.12: szafy zamknięte 3,0 mb (drążek, 8 szuflad na buty głęb. 35, 5 szuflad), szafka na buty 1,4 × 0,35, siedzisko z hakami, drzwi przesuwne; przejście 0,83 m."),
    ("1.13/1.03", "Spiżarnia: regały 40 cm na 2 ścianach, blat z małą lodówką i AGD; drzwi do środka. Pralnia: słupek pralka + suszarka przy KS1, kosz zrzutu pod otworem Ø300, szafa na mop i odkurzacz, zlew z blatem; front RPral wolny."),
    ("2.03 Łazienka/SPA", "Sauna 210 × 150 w narożniku płd.-zach. (drzwi od płn., h w łuku 2,11), WC + bidetta na ścianie zach. (h 2,18), wanna 180 pod oknem dachowym (wejście h ≥ 1,67), umywalka 115 z szafką 3 przegrody na ścianie wsch. (h 2,02), "
     "zrzut w szafce obok (pas nad pralnią), kabina 100 × 100 przy drzwiach; przejście 1,25 m."),
    ("2.02/2.04/2.05", "Dziś: łóżka 90 pod skosem (2.05 — pod połacią płd.), szafy 2,2 mb pod płaskim sufitem (h 2,50), biurka 120 przy oknach, regały niskie pod skosem. Za ≈8 lat (E2-04): łóżka 120–140, biurka 140 z lampą zadaniową."),
    ("2.01/2.06/2.07", "Hol: szafa na pościel 1,7 mb (h 1,95), kącik czytania przy oknie zach. Siłownia: bieżnia, orbitrek i brama w paśmie h ≥ 2,2–2,35 wzdłuż kalenicy, piłkarzyki w części płn. (h ≥ 1,92), "
     "stół do ping-ponga złożony w niskiej części przy drzwiach (B, bez zmian ściany), robot piętra. 2.07 bez zmian (AHU, RP1, CO03)."),
]


def main():
    hm, mrows = rd("macierz")
    hk, krows = rd("kontrole")
    hws, ws = rd("rejestr_WS_wstepny")
    hwe, we = rd("rejestr_WE_wstepny")
    hwk, wk = rd("rejestr_WK_wstepny")
    n_err = sum(int(r[5]) for r in krows)
    qa = []
    for num, _ in SH:
        texts, tt, ts, tl = QA.check(src.GEN / "out" / f"{num}.dxf")
        tf = QA.frame_check(src.GEN / "out" / f"{num}.dxf")
        qa.append((num, len(texts), len(tt), len(ts), len(tl), len(tf)))
    qerr = sum(sum(q[2:]) for q in qa)
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4; margin: 15mm 13mm 15mm 15mm; } body { font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.33; color:#111; }
h1 { font-size: 16pt; margin: 0 0 2mm 0; } h2 { font-size: 11.5pt; margin: 5mm 0 1.5mm 0; border-bottom: 1px solid #999; } h3 { font-size: 9.6pt; margin: 3mm 0 1mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.7mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.8pt; } td { font-size: 7.4pt; } tr { page-break-inside: avoid; } .box { border: 1px solid #c33; padding: 2mm; margin: 2mm 0; background: #fff6f4; } .meta { color:#444; font-size: 8pt; }
</style></head><body>"""]
    H.append("<h1>Bagnówka — koncepcja wnętrz i ogrodu<br>E2 Układ funkcjonalny i wykończenie (rev. B)</h1><p class='meta'>stan na 2026-12-10 • rewizja E2 • podstawa: E0, E1 (potwierdzone przez inwestora 2026-12-10)</p>")
    H.append(f"<div class='box'><b>Rev. B (uwagi inwestora 2026-12-10):</b> rzuty w konwencji W01 — obramowane numery pomieszczeń, bloki wyposażenia z numerem pozycji, szafy z przekątnymi, sanitariaty i AGD w kolorze zielonym, opisy w tabelach i kartach pomieszczeń; dodane posadzki (siatka gresu 120 × 60, deska, panele), kody wykończeń ścian (Ś1–Ś8), posadzek (P1–P5), listew i drzwi (D1–D5) oraz karty pomieszczeń ze specyfikacją każdej pozycji (E2_karty_pomieszczen.pdf). Koszty pominięte na tym etapie.</div><div class='box'><b>Wynik E2.</b> 4 arkusze A2 1:50 (parter i piętro — wariant rekomendowany; warianty parteru; piętro za ≈8 lat i warianty), {len(e2.F_)} elementów wyposażenia z wymiarami i wysokościami. "
             f"Kontrole automatyczne: {len(krows)} testów (przejścia P01–P21, kolizje ze skrzydłami drzwi, mieszczenie w pomieszczeniach, nakładanie mebli, wysokości pod skosem) — <b>{n_err} błędów</b>; "
             f"QA nakładania tekstów na 4 arkuszach — <b>{qerr} kolizji</b>. Wstępne rejestry: WS {len(ws)}, WE {len(we)}, WK {len(wk)} pozycji.</div>")
    H.append("<h2>1. Korekta wysokości piętra względem E0</h2><p>Model dachu z A03: kalenica główna w osi E (h pod kalenicą 3,43 m), skrzydło 2.06 z kalenicą x 13,45 (h 3,05) i koszami od (13,45; −8,96) do (9,14 / 17,76; −13,32). "
             "Zachodnia część 2.05 oraz hol przy drzwiach 2.06 leżą pod połacią skrzydła i są wyższe, niż przyjęto w E0 (symetria połaci głównej). Izolinie h 1,20 / 1,90 / 2,10 na E2-02 i E2-04 liczone z tego modelu; "
             "wszystkie strefy użytkowe (umywalka, WC, wanna, sauna, sprzęt siłowni, piłkarzyki) sprawdzone automatycznie.</p>")
    H.append("<h2>2. Układ rekomendowany — opis</h2>" + T(["Pomieszczenie", "Rozwiązanie"], [(a, b.replace("Blat 160 z 2 umywalkami na ścianie płn.", "Blat 160 z 2 umywalkami na ścianie płn.")) for a, b in ROOMS]))
    H.append("<h2>3. Warianty i macierz ocen</h2><p>Oceny 1–5; wagi: funkcja 0,25, światło 0,15, ergonomia 0,25, przechowywanie 0,15, akustyka 0,10; liczba zmian w branżach −0,1 pkt za pozycję WE/WS/WK.</p>" + T([h for i, h in enumerate(hm) if i != 8], [[c for i, c in enumerate(r) if i != 8] for r in mrows]))
    H.append("<h2>4. Kontrole automatyczne</h2>" + T(hk, krows) + T(["Arkusz", "Teksty", "tekst/tekst", "tekst/symbol", "tekst/linia", "tekst/ramka"], qa))
    H.append("<h2>5. Wstępne rejestry zmian w branżach</h2><h3>WS — instalacje sanitarne (PW IS)</h3>" + T(hws, ws) +
             "<h3>WE — elektryka (rev2)</h3>" + T(hwe, we) + "<h3>WK — konstrukcja i budowa</h3>" + T(hwk, wk) +
             "<p>Pełne rejestry z ID rev2/PW IS, wpływem na moduły i obwody oraz trasami — w E4 (WE) i E7 (komplet).</p>")
    H.append("<h2>6. Decyzje do podjęcia</h2><ol>"
             "<li><b>Ściana przy półwyspie:</b> A — kieszeń GK z LED (rekomendacja, zgodna z [S] i wyborem Emilii) / B — witryna 35 (półwysep 2,05 m).</li>"
             "<li><b>Lustro w wiatrołapie:</b> A — 2 pionowe z LED (rekomendacja) / B — półokrągłe 80 × 200.</li>"
             "<li><b>Umywalki 1.05:</b> B — Corian zintegrowany (rekomendacja — bez fug, efekt z inspiracji) / A — konglomerat + 2 podblatowe.</li>"
             "<li><b>Umywalki 2.03:</b> A — 1 umywalka 115 z szafką z przegrodami (rekomendacja) / B — 2 umywalki (płn. pod skosem h ≈1,95).</li>"
             "<li><b>Ping-pong:</b> B — stół złożony w niskiej części 2.06 bez zmian ściany (rekomendacja, 0 zmian w branżach) / A — kieszeń w 2.07 z przeniesieniem RP1 i CO03 (WE 2 / WS 1 / WK 1).</li>"
             "<li><b>Siłownia w trybie gry:</b> bieżnia składana na kółkach i orbitrek przestawny — warunek wspólnego pasa h ≥ 2,2 m.</li></ol>")
    H.append("<h2>7. Ryzyka</h2><ul><li>Słupek piekarnika i wysoka 34 w kuchni stoją pod biegiem schodów (h 2,40–2,67) — wysokość zabudowy 2,30 m, potwierdzić w E5 na rozwinięciu.</li>"
             "<li>WC 2.03 na ścianie zach.: odpływ Ø110 ≈4,2 m do KS1 w warstwie EPS (i ≥ 2 %) — sprawdzić grubość warstw P3 w PW IS (WS-08).</li>"
             "<li>Wnęka 1.05 w ścianie działowej 12 cm wymaga obudowy po stronie garderoby (−10 cm szafy) — WK-02.</li>"
             "<li>Przejście w 1.12 = 0,83 m (lokalnie ≥ 0,75) — szuflady na buty o głęb. 35 cm są warunkiem.</li></ul>")
    H.append("<h2>8. Pliki</h2><ul><li>E2_uklad_funkcjonalny.pdf (opis + 4 arkusze A2)</li><li>E2_karty_pomieszczen.pdf (24 karty A4: rzut, wykończenie, specyfikacja pozycji)</li><li>DWG/, PDF/: E2-01_Uklad_parter, E2-02_Uklad_pietro, E2-03_Warianty_parter, E2-04_Warianty_pietro</li>"
             "<li>CSV/: E2_meble, E2_kontrole, E2_macierz, E2_rejestr_WS_wstepny, E2_rejestr_WE_wstepny, E2_rejestr_WK_wstepny</li><li>_generator/: e2.py (układ, kontrole) → e2b.py (rysunki W01) → qa_overlap.py → CADCraft → e2_cards.py → e2_doc.py</li></ul></body></html>")
    hp = src.GEN / "out" / "E2_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E2_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        w.add_page(p)
    for _, name in SH:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            w.add_page(p)
    with open(OUT / "E2_uklad_funkcjonalny.pdf", "wb") as f:
        w.write(f)
    for _, name in SH:
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=110).save(str(OUT / "Podglad" / f"{name}.png"))
    print(f"opis {n} str. + 4 arkusze; kontrole {len(krows)} / błędy {n_err}; QA {qerr}")


if __name__ == "__main__":
    main()
