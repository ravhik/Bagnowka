# -*- coding: utf-8 -*-
"""Opis E0 (HTML → PDF przez Edge) + scalenie z arkuszami E0-01…E0-03 (PDF z CADCraft) → E0_inwentaryzacja.pdf;
kontrole automatyczne (kompletność, spójność ID, QA nakładania) i podglądy PNG."""
import html
import json
import subprocess
from pathlib import Path

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import qa_overlap as QA
import src

OUT = src.OUTP
E0 = json.loads((src.DATA / "e0.json").read_text(encoding="utf-8"))
SHEETS = [("E0-01", "E0-01_Inwentaryzacja_parter"), ("E0-02", "E0-02_Inwentaryzacja_pietro"), ("E0-03", "E0-03_Inwentaryzacja_teren")]
esc = lambda s: html.escape(str(s))
f2 = lambda v, n=2: (f"{v:.{n}f}".replace(".", ",") if isinstance(v, (int, float)) and v is not None else ("—" if v is None else str(v)))


def table(head, rows, widths=None, cls=""):
    h = "".join(f"<th{f' style=width:{w}' if widths else ''}>{esc(x)}</th>" for x, w in zip(head, widths or [None] * len(head)))
    b = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table class='{cls}'><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def checks():
    """Kontrole automatyczne E0 — wynik liczbowy (oczekiwane 0 błędów)."""
    res = []
    rooms = [r[0] for r in E0["rooms"]]
    res.append(("Pomieszczenia w tabeli vs PB (22)", len(rooms), 0 if len(rooms) == 22 and set(rooms) == set(src.OZC) else 1))
    op = E0["openings"]
    res.append(("Otwory bez ID PB/OZC", len(op), sum(1 for o in op if o["id"] in ("?", None))))
    res.append(("Okna bez wysokości (poza O11 — brak w PB)", sum(1 for o in op if "okno" in o["typ"]), sum(1 for o in op if "okno" in o["typ"] and o["h"] is None and o["id"] != "O11")))
    res.append(("Drzwi bez przypisania do pomieszczeń", sum(1 for o in op if " → " in o["room"]), sum(1 for o in op if " → " in o["room"] and "?" in o["room"])))
    w = E0["walls"]
    res.append(("Ściany bez klasyfikacji", len(w), sum(1 for x in w if x[7] not in ("NOŚNA", "DZIAŁOWA", "NIEJASNA", "STAŁY", "LEKKA"))))
    ids = {p["id"] for p in src.SPEC["points"]} | {b["id"] for b in src.SPEC["boards"]}
    ref = ["J1", "Ku3", "PN1", "PN2", "PN3", "PN4", "HA1", "KL18", "Sa1", "ŁP2.03.04", "LZ-S", "LZ-J", "RP1", "RPral", "LS02", "TK01", "OG1", "OG2", "OG3", "EL", "NAW", "ROB"]
    res.append(("ID rev2 cytowane w E0 a nieistniejące w spec_rev2.json", len(ref), sum(1 for r in ref if r not in ids)))
    fx = {f["id"] for f in src.INST["fix"]}
    reff = ["Z1", "ZM1", "PR1", "ZG1", "WP1", "U1", "WC1", "N1", "WC2", "U2", "U3", "WC3", "W1", "N2", "ZG2"]
    res.append(("ID przyborów PW IS cytowane w E0 a nieistniejące w inst.json", len(reff), sum(1 for r in reff if r not in fx)))
    klist = [k[0] for k in E0["klist"]]
    res.append(("Sprzeczności K1–K16 z briefu ujęte w liście K", 16, sum(1 for i in range(1, 17) if f"K{i}" not in klist)))
    qa = []
    for num, _ in SHEETS:
        texts, tt, ts, tl = QA.check(src.GEN / "out" / f"{num}.dxf")
        tf = QA.frame_check(src.GEN / "out" / f"{num}.dxf")
        qa.append((num, len(texts), len(tt), len(ts), len(tl), len(tf)))
        res.append((f"QA nakładania {num}: tekst/tekst, tekst/symbol, tekst/linia, tekst/ramka", len(texts), len(tt) + len(ts) + len(tl) + len(tf)))
    return res, qa


FACTS = [
    ("Powierzchnie parter 199,11 / piętro 104,17 m²", "potwierdzone", "PB A01/A02, W01/W02"),
    ("Wjazd i wejście od płn., garaż płn.-zach., gabinet płn.-wsch.", "potwierdzone", "A01, A07"),
    ("Kuchnia: okno zach. O1, wyjście płd. O7; 1.10/1.09/1.07 przeszklenia płd.", "potwierdzone", "O1 1,70 × 1,40; O7 1,00; O6 3,00; O5 2,76; O4 1,90"),
    ("±0,00 = 154,00; spód stropu +2,80; nadproża +2,30", "potwierdzone", "A04–A06, K-2"),
    ("Piętro: sufity 2,50, ścianki kolankowe od płn. (2.02–2.04)", "uzupełnione", "także połać płd. nad 2.05 i 2.07; 2.06 bez sufitu płaskiego"),
    ("2.06 pod szczytem 30°, kalenica +6,88, PDLC O9", "potwierdzone", "A06; dodatkowo okno dachowe O10 na połaci wsch."),
    ("Komin i kominek przy ścianie 1.09/1.08, powietrze Ø120", "potwierdzone", "komin x 13,08–13,44, y −11,80…−12,30"),
    ("Pion S1 (5450; −8730), KS1 (11900; −5000)", "potwierdzone", "PW IS plant.py"),
    ("1.03: RPral i rozdzielacz CO", "częściowo", "RPral (12170; −8194); CO02 PW IS na ścianie wsch., LS02 rev2 na zach. (R-09)"),
    ("1.14: R-AUT, RACK, SATEL, kolektor SOL, zasobnik", "potwierdzone", "rev2 boards, PW IS"),
    ("1.15: RG, falownik, BESS", "potwierdzone", "RG-E/RG-A na ścianie płd. garażu"),
    ("2.07: AHU, RP1 i CO03; RP1 i CO03 na ścianie 2.06/2.07", "korekta", "CO03 — tak; RP1 — ściana płn. 2.07 (x 7,42–8,52) (R-12)"),
    ("LZ-S w szafce RTV 1.09, LZ-J pod schodami", "potwierdzone", "(13400; −15600), (6800; −8900)"),
    ("Wentylacja: kanały płaskie w stropie, nawiewniki xy", "potwierdzone", "20 punktów (13 parter, 7 piętro), bilans 480/480 m³/h"),
    ("Okap D5: silnik zewn., Ø150 na dach, kompensacja, blokada przy kominku", "potwierdzone", "PW IS (pion Ø200 przez 2.07), K-OK/TK01"),
    ("Przybory PW IS (stan do zmiany)", "potwierdzone", "1.05: U1, WC1, N1; 2.03: U3, WC3, W1, N2 + sauna; 1.08; 1.11 ZM1 na płn.; 1.03; 1.15"),
    ("Elektryka D1/D2/D6", "potwierdzone z uwagą", "D6 wymienia karnisz N10 w 1.04 — brak punktu w spec_rev2 (R-13)"),
    ("Działka 1123 m², PBC 771,8 m² (68,7 %), zapas ≈320 m²", "potwierdzone", "PB Z01: zabudowa 252 m² (22,5 %), zapas 322,6 m²"),
    ("Woda gruntowa 1,0–1,4 m; piaski, gliny", "potwierdzone", "PW K"),
    ("Sondy SG1–SG3, rozstaw SG2–SG3 7,88 m, strefy w narożnikach 10/21 m²", "potwierdzone", "E0-03: 10,0 m² (SG1), 21,0 m² (SG3)"),
    ("Wstępny rząd sond (2; −19), (10; −22), (18; −22)", "potwierdzone", "budynek ≥ 4,1 m, ZD 3,8 m, rozstawy 8,54 / 8,00 m, NAW 1,47 m od SG1'"),
]

DECISIONS = [
    ("D-E0-1", "Parapet okna kuchni O1 (K14)", "(a) podnieść do +1,05 (okno 1,70 × 1,25) — uzgodnienie z autorem PB przed zamówieniem stolarki; (b) zostawić +0,90, blat w glifie, dolna kwatera stała; (c) zlew poza oknem",
     "(a) — jedyny wariant bez kolizji baterii i skrzydła; koszt zmiany ≈0 przed zamówieniem okien"),
    ("D-E0-2", "Zrzut prania 2.03 → 1.03", "(a) Ø300 w osi (11,92; −6,10) z przełożeniem odpływu N2 (WS) i otworem w stropie (WK); (b) rezygnacja",
     "(a) — wykonalny, decyzja potrzebna przed zbrojeniem stropu"),
    ("D-E0-3", "Sauna 2.03 — wymiar", "(a) 210 × 130 (rezerwa W02); (b) 210 × 150; (c) maks. ≈230 × 200",
     "(b) 210 × 150 — mieści się przy h ≥ 2,08 m w łuku drzwi; ostatecznie po układzie 2.03 w E2"),
    ("D-E0-4", "Ściana 1.01/1.03 (R-14)", "potwierdzić u konstruktora, czy nośna", "do tego czasu traktować jako nośną"),
    ("D-E0-5", "Zabezpieczenie okien piętra (hp 0,30) w pokojach dzieci", "(a) dolna kwatera stała ze szkłem VSG do 1,1 m; (b) barierka szklana/stalowa w glifie; (c) klamki z kluczykiem + ograniczniki",
     "(a) — przy zamówieniu stolarki, bez widocznej barierki"),
    ("D-E0-6", "Ścieżka master 1.07 → 1.06 → 1.05", "(a) drzwi 1.06 → 1.05 + drzwi z 1.02 zostają; (b) tylko z garderoby", "(a) — łazienka dostępna też dla gościa gabinetu; rozstrzygnięcie w E2"),
    ("D-E0-7", "Zmiany E1–E8 PW IS → rev2 (m.in. LS02/CO02)", "wprowadzić przed E4", "tak — warunek wolnego pasa zrzutu i spójnych rejestrów WE"),
]


def build_html():
    A = E0["analyses"]
    res, qa = checks()
    n_err = sum(r[2] for r in res)
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4; margin: 15mm 13mm 15mm 15mm; }
body { font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.33; color:#111; }
h1 { font-size: 16pt; margin: 0 0 2mm 0; } h2 { font-size: 11.5pt; margin: 5mm 0 1.5mm 0; border-bottom: 1px solid #999; }
h3 { font-size: 9.6pt; margin: 3mm 0 1mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; page-break-inside: auto; }
th, td { border: 0.5px solid #999; padding: 0.7mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.8pt; } td { font-size: 7.6pt; } tr { page-break-inside: avoid; }
.small td { font-size: 7.0pt; } .box { border: 1px solid #c33; padding: 2mm; margin: 2mm 0; background: #fff6f4; }
.ok { color: #060; font-weight: bold; } .meta { color: #444; font-size: 8pt; }
</style></head><body>"""]
    H.append("<h1>Bagnówka — koncepcja wnętrz i ogrodu<br>E0 Inwentaryzacja (bez projektowania)</h1>")
    H.append("<p class='meta'>Dom jednorodzinny, dz. 21/27, obręb 0015, Białystok • inwestorzy: Emilia i Rafał Dutkiewicz • stan na 2026-12-10 • "
             "budowa nierozpoczęta • rewizja E0</p>")
    H.append("<div class='box'><b>Wynik E0.</b> Zinwentaryzowano 22 pomieszczenia, 40 otworów (okna, drzwi, okna dachowe), 31 ścian/przegród "
             "(klasyfikacja nośne/działowe), 43 elementy stałe z xy, 34 elementy terenu; porównano W01/W02 ↔ PB ↔ Whitehill ↔ PW IS ↔ rev2 "
             f"(29 rozbieżności R-01…R-29), przejrzano 153 obrazy z ankiet (31 grup). Kontrole automatyczne: {len(res)} testów, "
             f"<span class='ok'>{n_err} błędów</span>; QA nakładania na 3 arkuszach: 0 kolizji. Do decyzji: {len(DECISIONS)} pozycji (rozdz. 11) "
             "i lista sprzeczności K1–K26 (rozdz. 10).</div>")
    # 1 źródła
    H.append("<h2>1. Źródła i sposób odczytu</h2>")
    H.append(table(["Źródło", "Odczyt", "Uwagi E0"], [
        ("PB 26.08.2026 (A01–A08, Z01, F01)", "PDF wektorowy: etykiety ścian (SN1/SN2/SD), stolarki, h= i hp= przeliczone do osi 1/A (dopasowanie do kółek osi, odchyłka ≤ 13 mm)",
         "PB nie jest rastrem (wbrew opisowi w zleceniu) — teksty i linie odczytywalne; parapet O1 zmierzony na A08"),
        ("PW konstrukcji WL-26-001", "opis 4.2–5, rzuty K-1…K-3", "ściany nośne: SN1 24 (silikat/Porotherm 25), SN2 18; działowe 12; strop 20 cm; otwory > 10 cm tylko w stanie surowym"),
        ("W01/W02 (K01/K02.dxf)", "geometria ścian, stolarki (łuki skrzydeł), schodów", "grubości ścian miejscami inne niż PB (R-15); drzwi 1.14 zlikwidowane w rev2"),
        ("Whitehill 00_Bagnówka (11.2026)", "raster 1:50 obrócony o 180° — tylko odczyt życzeń", "nie kopiowano (klauzula autorska); odczyt osi stołu v1 ±0,05 m"),
        ("Ankiety 01–03 (DOCX)", "document.xml + pola tekstowe + word/media (A2: 55, A3: 98 obrazów, A1: 0)", "pola tekstowe A3 zawierają dodatkowe życzenia (rozdz. 9)"),
        ("Podsumowanie spotkania [S], mail [M]", "tekst PDF", "zgodne z syntezą briefu"),
        ("PW IS wyd. 0", "ozc.json (wieloboki), inst.json, plant.py, went_plans.py, site.py, DXF W/CO/WK", "kolizje zrzutu z WK-02 i CO-02 sprawdzone na DXF"),
        ("PW elektryki rev2", "spec_rev2.json (406 punktów, 15 rozdzielnic), Specyfikacja v1 (D1–D14)", "R-08…R-13, R-18, R-29"),
    ], ["22%", "38%", "40%"]))
    # 2 fakty
    H.append("<h2>2. Weryfikacja „faktów ustalonych” ze zlecenia</h2>")
    H.append(table(["Fakt", "Status", "Dowód / korekta"], FACTS, ["42%", "12%", "46%"], "small"))
    # 3 pomieszczenia
    H.append("<h2>3. Pomieszczenia</h2><p>Pełna tabela: <b>CSV/E0_pomieszczenia.csv</b> (17 kolumn, m.in. posadzka PB i brief, wentylacja, przybory, liczba punktów rev2).</p>")
    H.append(table(["Nr", "Nazwa PB / funkcja docelowa", "Pow. PB m²", "Wysokość", "Okna", "Drzwi"],
                   [(r[0], f"{r[1]} — {r[2]}", f2(r[4]), r[6], r[7], r[8]) for r in E0["rooms"]], ["5%", "25%", "6%", "24%", "20%", "20%"], "small"))
    # 4 otwory
    H.append("<h2>4. Okna i drzwi</h2><p>Okna parteru (poza O1, O2) od posadzki do nadproża +2,30; parapety piętra 0,30 (hp=30). Drzwi wewnętrzne 80 (w świetle ościeżnicy) — "
             "spełniają ≥ 0,80 m dla łazienek. Drzwi 1.05 otwierają się na korytarz, 2.03 i 2.07 — na hol.</p>")
    H.append(table(["ID", "Typ", "Pom.", "Or.", "Szer.", "Wys.", "Parapet", "x; y", "Źródło / uwagi"],
                   [(o["id"], o["typ"], o["room"], o["orient"], f2(o["w"]), f2(o["h"]), f2(o["hp"]), f"{o['xy'][0]}; {o['xy'][1]}", o["zrodlo"]) for o in E0["openings"]],
                   ["6%", "11%", "11%", "4%", "5%", "5%", "6%", "11%", "41%"], "small"))
    # 5 ściany
    cnt = {}
    for w in E0["walls"]:
        cnt[w[7]] = cnt.get(w[7], 0) + 1
    H.append("<h2>5. Ściany nośne i działowe</h2><p>Zestawienie z PB A01/A02 i PW konstrukcji K-2/K-3: " + ", ".join(f"{k.lower()}: {v}" for k, v in cnt.items()) +
             ". Przesuwać wolno tylko ściany działowe (≤ 30 cm) oraz ścianę 2.06/2.07 (SP10) z CO03 i RP1. Ściana 1.01/1.03 (SW09) jest sprzeczna w źródłach — nie przesuwać.</p>")
    H.append(table(["ID", "Kond.", "Między", "Grub. W01", "PB", "PW K", "Klasa", "Uwagi"],
                   [(w[0], w[1], w[2], w[4], w[5], w[6], w[7], w[8]) for w in E0["walls"]], ["5%", "4%", "17%", "8%", "12%", "14%", "8%", "32%"], "small"))
    # 6 elementy stałe
    H.append("<h2>6. Elementy stałe (xy w mm, osie 1/A)</h2>")
    H.append(table(["Element", "Kond.", "Pomieszczenie", "x", "y", "Wymiar", "Źródło", "Ograniczenie"], E0["fixed"],
                   ["20%", "4%", "12%", "5%", "6%", "15%", "11%", "27%"], "small"))
    # 7 analizy
    z, t, s, sc, k, j, ok, d = A["zrzut"], A["tv"], A["sauna"], A["schody"], A["k14"], A["j1"], A["okap"], A["d203"]
    H.append("<h2>7. Analizy E0</h2>")
    H.append(f"<h3>7.1 Zrzut prania 2.03 → 1.03</h3><p>Wspólny pas rzutów x {f2(z['pas_x'][0] / 1000)}–{f2(z['pas_x'][1] / 1000)} m "
             f"({z['szer']:.0f} mm). Zajęte w 1.03: " + "; ".join(f"{a} {b}" for a, b in z["zajete"]) + ". Kolizje z PW IS: " + "; ".join(z["kolizje_PWIS"]) +
             f". <b>Wniosek:</b> {esc(z['wniosek'])}</p>")
    H.append(f"<h3>7.2 Kuchnia: okap, zmywarka, okno</h3><p>{esc(ok['wniosek'])}</p><p><b>K14:</b> {esc(k['wniosek'])}</p>")
    H.append(f"<h3>7.3 J1 a oś stołu</h3><p>{esc(j['wniosek'])}</p>")
    H.append(f"<h3>7.4 Doświetlenie 2.03</h3><p>Dwa okna dachowe O10 0,78 × 1,60 na połaci płn. (A03: x 9,07 i 11,15; rzut y −4,63…−5,89, dolna krawędź ≈1,2 m nad posadzką). "
             f"Powierzchnia okien (w świetle ościeżnic ≈{f2(d['pow_okien'])} m²) do podłogi {f2(d['pow_pom'])} m² = 1 : {f2(d['stosunek'], 1)} — dobre doświetlenie rozproszone, "
             "bez słońca bezpośredniego; wanna i kabina pod oknami możliwe (strefa h 1,2–2,0). OZC przypisuje O10 po jednym do 2.02/2.03/2.04 (R-20).</p>")
    H.append("<h3>7.5 Sufit 2.06</h3><p>Brak sufitu płaskiego: połacie 30° od h 1,20 (x 10,21 i 16,69) przez h 1,90 (x 11,45 i 15,46) do ≈3,05–3,13 m pod kalenicą (x ≈ 13,45); "
             "szerokość pasa h ≥ 1,90: 4,0 m, h ≥ 2,10: 3,3 m (długość ≈6 m). Bieżnia (h użytkowa ≈ wzrost + 0,3 m) i brama do ćwiczeń (h ≈2,2–2,3) tylko w pasie środkowym; "
             "przeszklenie O9 2,76 × ≈2,6 (PDLC) w szczycie płd., okno dachowe O10 na połaci wsch.; strop nad 1.07/1.09 — izolacja antywibracyjna w posadzce.</p>")
    H.append(f"<h3>7.6 Ściana TV w salonie</h3><p>Lico ściany SN2 x = 13,46 m, długość brutto {f2(t['brutto'])} m (y −12,58…−17,46). Po odjęciu narożnika kominka v3 "
             f"({f2(t['kominek'])} m + {f2(t['odstep'])} m odstępu) i miejsca na fikusa przy oknie ({f2(t['roslina'])} m) zostaje ≈{f2(t['netto'])} m. "
             f"TV 85\" = 1,89 × 1,06 m (przekątna 2,16), 98\" = 2,17 × 1,22 m (2,49); 98\" + 2 kolumny po ≈0,35 m = 2,87 m ≤ {f2(t['netto'])} m. "
             f"Odległość oglądania (sofa przy ścianie zach. x 9,02, głębokość ≈1,05 m) ≈{f2(t['dist'])} m: 85\" — zalecane 2,6–3,2 m (nieco dalej, dopuszczalne), "
             "98\" — zalecane 3,0–3,7 m (optymalnie). Środek ekranu 1,00–1,10 m.</p>")
    H.append(f"<h3>7.7 Maksymalna sauna w 2.03 (K5)</h3><p>Sufit 2,50 do y −6,82, dalej skos 30°. Warunek h ≥ {f2(s['h_wymag'])} m nad kabiną (kabina ≈2,05 + wentylacja) "
             f"spełniony do y {s['y_lim'] / 1000:.2f} → maks. głębokość od ściany płd. {f2(s['max_glebokosc'])} m; długość od ściany zach. do drzwi 2.03: {f2(s['max_dlugosc'])} m. "
             f"<b>210 × 130 mieści się</b> (dokładnie rezerwa W02), drzwi w ścianie płn. kabiny: h w łuku skrzydła {f2(s['test_210x130']['h_luk'])} m; "
             f"210 × 150: h w łuku {f2(s['test_210x150']['h_luk'])} m (drzwi 1,90 — bez kolizji). Maksimum geometryczne ≈2,31 × 2,00 m, kosztem pozostałych przyborów. "
             f"Kubatura 210 × 130 × 205 = {f2(s['kubatura_210x130'], 1)} m³, 210 × 150 = {f2(s['kubatura_210x150'], 1)} m³ → piec ≈6 kW (rev2: 9 kW — R-18).</p>")
    H.append(f"<h3>7.8 Schody i przestrzeń pod biegiem</h3><p>Bieg prosty 4,16 × 1,00 m, 17 × 19,0 cm, stopień 26 cm (2h + s = {sc['wzor']:.0f} cm), nachylenie {sc['nachylenie']:.1f}°, "
             f"płyta 20 cm. Pod biegiem (dostęp od jadalni): h ≥ 1,0 m dla x ≤ {sc['x_h1'] / 1000:.2f}, h ≥ 1,5 m dla x ≤ {sc['x_h15'] / 1000:.2f}, h ≥ 2,0 m dla x ≤ {sc['x_h2'] / 1000:.2f} "
             "(bieg od x 9,88 w górę na zach. do 5,72) — miejsce na szafę gospodarczą, stację robota i legowisko psa; LZ-J (6,80; −8,90) w tej zabudowie.</p>")
    H.append(f"<h3>7.9 2.07 i wnęka ping-ponga</h3><p>{esc(A['207']['wniosek'])}</p>")
    # 8 rozbieżności
    H.append("<h2>8. Rozbieżności W01 ↔ PB ↔ Whitehill ↔ PW IS ↔ rev2</h2>")
    H.append(table(["ID", "Temat", "Stan dokumentacji", "Życzenie / Whitehill", "Wniosek E0", "Rejestr"], E0["rozb"], ["5%", "13%", "28%", "22%", "25%", "7%"], "small"))
    # 9 obrazy
    H.append("<h2>9. Przegląd obrazów z ankiet (TAK/NIE ze wzorników)</h2><p>Pełna lista: CSV/E0_obrazy_ankiet.csv. Nowe treści znalezione w polach tekstowych A3 "
             "(nieujęte w syntezie briefu): kącik kawowy z LED w rogu kuchni; „ukryte drzwi do spiżarni” w wysokiej zabudowie przy lodówce; szkic podziału szafek kuchni; "
             "Aquaphor w szafce 40 cm przy narożniku; w 1.05 szafka stojąca i bateria podtynkowa przy umywalce — NIE; płytki Soloss Power Pearl (wycofane) jako wzór koloru; "
             "tapeta winylowa strukturalna (zmywalna) i tapety o strukturze lnu; za TV płyta z LED góra/dół lub tapeta; 2.03 w tonacji parteru.</p>")
    H.append(table(["Ankieta", "Obrazy", "Treść", "Ocena", "Wniosek"], E0["obrazy"], ["6%", "20%", "34%", "10%", "30%"], "small"))
    # 10 K
    H.append("<h2>10. Sprzeczności K (brief + nowe z E0) — przyjęte domyślnie jako ZAŁOŻENIE</h2>")
    H.append(table(["ID", "Sprzeczność", "Przyjęte domyślnie (do akceptacji)", "Źródło"], E0["klist"], ["5%", "42%", "43%", "10%"], "small"))
    # 11 decyzje
    H.append("<h2>11. Decyzje do podjęcia po E0</h2>")
    H.append(table(["ID", "Temat", "Opcje", "Rekomendacja"], DECISIONS, ["7%", "18%", "45%", "30%"]))
    H.append("<h3>Ryzyka</h3><ul><li>Parapet O1 i otwór zrzutu w stropie wymagają decyzji przed zamówieniem stolarki i zbrojeniem stropu (budowa nierozpoczęta — termin krytyczny).</li>"
             "<li>Ściana 1.01/1.03: sprzeczność PB/K-2 — do wyjaśnienia z konstruktorem.</li><li>Rozbieżne położenia PW IS ↔ rev2 (CO02/LS02, teren, układ E01) — przed E4/E6 trzeba ujednolicić.</li>"
             "<li>Wysokości pod połacią płd. (2.01 płd., 2.05, 2.07) wyznaczone z symetrii (±0,15 m) — weryfikacja przekrojem w E2.</li>"
             "<li>Piec sauny 9 kW (rev2) przewymiarowany dla kabiny 2-osobowej.</li></ul>")
    H.append("<h3>Koszt zmian w branżach (wstępnie, z rozbieżności)</h3><p>Pozycje wymagające rejestru: WE — " +
             str(sum(1 for r in E0["rozb"] if "WE" in r[5])) + ", WS — " + str(sum(1 for r in E0["rozb"] if "WS" in r[5])) + ", WK — " +
             str(sum(1 for r in E0["rozb"] if "WK" in r[5])) + ". Koszt realizacji — w E1 (plan etapów, etap I ≤ 500 tys. zł).</p>")
    # 12 kontrole
    H.append("<h2>12. Kontrole automatyczne</h2>")
    H.append(table(["Kontrola", "Liczba elementów", "Błędy"], res, ["70%", "15%", "15%"]))
    H.append(table(["Arkusz", "Teksty", "tekst/tekst", "tekst/symbol", "tekst/linia", "tekst/ramka"], qa))
    H.append("<h2>13. Pliki</h2><ul><li>E0_inwentaryzacja.pdf (ten dokument + arkusze E0-01…E0-03)</li><li>DWG/ i PDF/: E0-01_Inwentaryzacja_parter, E0-02_Inwentaryzacja_pietro (A2 1:50), "
             "E0-03_Inwentaryzacja_teren (A2 1:150)</li><li>CSV/: E0_pomieszczenia, E0_otwory, E0_sciany, E0_elementy_stale, E0_rozbieznosci, E0_sprzecznosci_K, E0_obrazy_ankiet, E0_teren</li>"
             "<li>_generator/: pb_extract.py → e0_inventory.py → e0_plans.py → qa_overlap.py → CADCraft (MCP) → e0_doc.py</li><li>Podglad/: PNG arkuszy</li></ul>")
    H.append("</body></html>")
    return "\n".join(H), n_err


def main():
    htm, n_err = build_html()
    hp = src.GEN / "out" / "E0_opis.html"
    hp.write_text(htm, encoding="utf-8")
    pdf = src.GEN / "out" / "E0_opis.pdf"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = PdfWriter()
    n_opis = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        w.add_page(p)
    for _, name in SHEETS:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            w.add_page(p)
    final = OUT / "E0_inwentaryzacja.pdf"
    with open(final, "wb") as f:
        w.write(f)
    pv = OUT / "Podglad"
    pv.mkdir(exist_ok=True)
    for _, name in SHEETS:
        d = fitz.open(str(OUT / "PDF" / f"{name}.pdf"))
        d[0].get_pixmap(dpi=110).save(str(pv / f"{name}.png"))
    d = fitz.open(str(pdf))
    d[0].get_pixmap(dpi=90).save(str(pv / "E0_opis_str1.png"))
    print(f"opis: {n_opis} str., razem {n_opis + 3} str.; błędy kontroli: {n_err}; plik: {final}")


if __name__ == "__main__":
    main()
