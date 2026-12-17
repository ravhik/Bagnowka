# -*- coding: utf-8 -*-
"""E3 — materiały i kolory: paleta NCS, karta materiałów (kody jak na rzutach E2 i w kartach pomieszczeń), ocena podłogi strefy
dziennej W1–W3, łazienki (armatura — dostępność wykończeń), kuchnia, schody, drzwi i listwy, macierz pomieszczenie × wykończenie.
Wynik: E3_materialy_i_kolory.pdf, CSV/E3_wykonczenia.csv, CSV/E3_paleta.csv. Ceny orientacyjne brutto tylko w CSV."""
import csv
import html
import subprocess

import e0_plans as P
import e2b
import src

OUT = src.OUTP
esc = lambda s: html.escape(str(s))
PALETA = [  # kod, element, NCS / wzór, HEX orientacyjny (ekran ≠ wzornik)
    ("K1", "Ściany i sufity — ciepła biel", "NCS S 1502-Y50R", "#ECE5DC"), ("K2", "Biel stolarki i frontów lakierowanych", "NCS S 0502-Y50R", "#F3EFE9"),
    ("K3", "Płytki łazienek — kremowy beż", "jasny beż mat (≈ NCS S 1005-Y30R)", "#E2D8C9"), ("K4", "Posadzka gres strefy dziennej", "ciepły jasny beż/greige (≈ NCS S 1505-Y40R)", "#DAD0C2"),
    ("K5", "Drewno — dąb naturalny przygaszony", "jak okna Woodec Turner Oak", "#C39C6E"), ("K6", "Blat — Technistone Noble Ivory White", "biel kość słoniowa, polerowany", "#EEE8DD"),
    ("K7", "Blat alternatywny — Technistone Emperador Beige", "beż, delikatne żyłki", "#D8C9B3"), ("K8", "Metal armatury", "czarny chrom szczotkowany (grafit) / stal szczotkowana", "#7E7C78"),
    ("K9", "Akcent — czarny mat (balustrada, doniczki)", "RAL 9005 mat", "#2A2A2A"), ("K10", "Osprzęt Simon 55 Line", "jasnoszary mat / kaszmir", "#D7D3CC"),
    ("K11", "Tekstylia — zasłony", "len/len-poliester, ecru", "#E9E2D6"), ("K12", "Sofa", "tkanina strukturalna, ciepły szary-beż", "#BFB4A6"),
]
MAT = [  # kod, kategoria, materiał/produkt ref., format, kolor/wykończenie, pomieszczenia, trwałość/uwagi, zamiennik, cena orient. brutto, jm
    ("P1", "Posadzka", "Gres porcelanowy rektyfikowany, kl. ścieralności PEI IV/V (np. Paradyż, Tubądzin, Cerrad, Marazzi lub równoważny)", "120 × 60 × 1 cm, fuga 2 mm", "K4, mat R10", "1.01–1.03, 1.10, 1.11, 1.12, 1.13, pas przy kominku 1.09",
     "najwyższa odporność (pies, krzesła, wyjście na taras); klej elastyczny S1, system poziomowania; układ wzdłuż osi wsch.–zach.", "gres 60 × 120 klasy średniej", 180, "m²"),
    ("P2", "Posadzka", "Deska warstwowa dąb, 2-warstwowa klejona do podłogówki (np. Barlinek, Baltic Wood, Kährs lub równoważna)", "14 mm, lamela 3,5 mm, 180 × 1800–2200", "K5, szczotkowana, lakier mat twardy (2K/UV)",
     "1.09 cały salon (także pod szafką RTV)", "R ≈ 0,09–0,10 m²K/W ≤ 0,15; szczotkowanie maskuje rysy pazurów; renowacja lakieru co 8–12 lat", "deska 3-warstwowa 14 mm", 330, "m²"),
    ("P3", "Posadzka", "Panele laminowane AC5/kl. 33 z podkładem do ogrzewania (np. Egger PRO, Kronotex, Classen lub równoważne)", "10 mm, deska 1292 × 193", "dąb jasny jak K5, mat", "1.04, 1.06, 1.07, 2.01–2.02, 2.04–2.06",
     "R panel + podkład ≤ 0,10; dylatacje w progach drzwi (profil niski); w 2.06 maty gumowe pod sprzętem", "AC4/32", 110, "m²"),
    ("P4", "Posadzka", "Gres techniczny", "60 × 60", "szary jasny mat", "1.14, 2.07, 1.15 (etap III, mrozoodporny)", "—", "—", 80, "m²"),
    ("P5", "Posadzka", "Gres jak P1 w wersji antypoślizgowej", "120 × 60", "K3/K4, R10/B", "1.05, 1.08, 2.03", "spadek do odpływu liniowego, cięcie kopertowe przy odpływie", "60 × 60 R11", 190, "m²"),
    ("Ś1", "Ściany", "Gładź polimerowa + farba lateksowa kl. 1 odporności na szorowanie (np. Tikkurila, Beckers lub równoważna)", "—", "K1 mat", "wszystkie", "odporna na mycie; ta sama biel w całym domu", "farba kl. 2", 12, "m²"),
    ("Ś2", "Ściany", "Płytki ścienne/gres jak P5 do sufitu w strefie mokrej, hydroizolacja 2-warstwowa z taśmami", "120 × 60", "K3 mat", "kabiny i wanna 1.05, 2.03", "bez drobnych płytek i ryfli pod prysznicem ([A3])", "60 × 120 ścienne", 190, "m²"),
    ("Ś3", "Ściany", "Płytki jak Ś2 do h 1,20 + Ś1 powyżej", "120 × 60", "K3", "1.05, 1.08, 2.03 poza strefą mokrą", "listwa zakończeniowa stal szczotkowana", "—", 190, "m²"),
    ("Ś4", "Ściany", "Płytki ryflowane / drobne białe za lustrem (wzór koloru: Soloss Power Pearl — wycofane)", "np. 7,5 × 30 / 10 × 30", "biel ciepła mat", "1.05, 1.08 (za lustrem z LED)", "podświetlone LED lustra", "płytka gładka 60 × 120", 240, "m²"),
    ("Ś5", "Ściany", "Okładzina z płyty meblowej dąb (Egger/Cleaf) na stelażu, cokół cofnięty", "18 mm, panele do sufitu, fuga 5 mm", "K5 jak fronty F2", "1.01 ściana z lustrem, 1.12", "zmywalna, chroni ścianę w strefie wejścia (bez lameli)", "tapeta zmywalna", 420, "m²"),
    ("Ś6", "Ściany", "Tapeta winylowa zmywalna o strukturze lnu / 3D z LED", "rolka 0,53 / 1,06 m", "K1", "1.10 przy stole (etap III), opcja 1.09", "zmywalna", "farba strukturalna", 120, "m²"),
    ("Ś7", "Ściany", "Pas nad blatem z konglomeratu jak B1", "2 cm, h 55", "K6", "1.11", "bez fug ([A3]: nie drobne płytki nad blatem)", "szkło lakierowane", 1100, "m²"),
    ("Ś8", "Ściany", "Płytka zabudowa ściany TV: płyta drewnopodobna / GK z wnęką LED góra-dół, głęb. wieszaka 6–8 cm", "—", "K5 lub K1", "1.09, 1.07", "bez wnęki na TV — miejsce na 98\"", "—", 2500, "kpl"),
    ("L1", "Listwy", "Listwa przypodłogowa prosta (typ Vox Espumo, polistyren), malowana", "8 × 1,3 cm", "K1", "pokoje, salon, hol piętra", "nie MDF ([A2]); kurz na listwie — opcja L3", "—", 30, "mb"),
    ("L2", "Listwy", "Cokół z płytek P1/P5", "h 8 cm", "jak posadzka", "strefa gresu", "krawędź szlifowana", "—", 45, "mb"),
    ("L3", "Listwy (opcja)", "Listwa ukryta aluminiowa podtynkowa (montaż na etapie tynków)", "h 6–8 cm", "anodowana/malowana", "opcja dla strefy dziennej", "bez kurzu na listwie; koszt ≈3–4 × L1 + montaż przed tynkami", "L1", 130, "mb"),
    ("F1", "Fronty", "MDF lakierowany PU mat (gładki, opcja cienkiej ramki)", "18–19 mm", "K2", "kuchnia dolna, łazienki, garderoby, szafy", "lakier mat odporny na zarysowania (nie na blatach i półkach roboczych)", "laminat mat (Egger PerfectSense)", 900, "m²"),
    ("F2", "Fronty", "Płyta okleinowana dąb dopasowany do Woodec Turner Oak (Egger/Cleaf)", "18 mm, usłojenie pionowe", "K5", "kuchnia — wysoka zabudowa i panel półwyspu, szafki łazienek, okładzina Ś5", "bez ryfli i lameli", "laminat drewnopodobny", 650, "m²"),
    ("F3", "Korpusy", "Płyta melaminowa 18 mm", "—", "biel/kaszmir", "wszystkie zabudowy", "obrzeża ABS 1 mm", "—", 0, "—"),
    ("U1", "Uchwyty", "Profile krawędziowe aluminiowe / uchwyty montowane listwowe; tip-on tylko w górnych szafkach", "—", "aluminium szampan/stal szczotkowana (nie czarny — obija się)", "zabudowy", "[A2] krawędziowe akceptowane", "podcięcie frontu", 60, "szt"),
    ("Z1", "Okucia", "Szuflady pełnego wysuwu z cichym domykiem (np. Blum Legrabox/Merivobox lub równoważne)", "obciążenie 40/70 kg", "—", "kuchnia, 1.12 (buty), łazienki", "szuflady na buty głęb. 35 cm, dno 18 mm", "Blum Tandembox", 450, "szt"),
    ("B1", "Blaty", "Konglomerat kwarcowy Technistone Noble Ivory White, polerowany", "20 mm, krawędź prosta fazowana", "K6", "kuchnia, półwysep, Ś7, parapety, pralnia, 1.08, 2.03", "podwieszany zlew i umywalki; montaż przez wykonawcę blatów", "Technistone Emperador Beige (B2)", 1100, "m²"),
    ("B3", "Blaty", "Corian (solid surface) zintegrowany z 2 umywalkami", "12 mm + umywalki", "Glacier White / ciepła biel", "1.05 (rekomendacja E2)", "bez fug, naprawialny szlifem; wrażliwszy na gorące i rysy niż kwarc", "B1 + 2 umywalki podblatowe", 8500, "kpl"),
    ("A1", "Armatura łazienek", "Hansgrohe Talis E (stojące umywalkowe, podtynkowe natryskowe i wannowe) — wykończenie czarny chrom szczotkowany", "—", "K8 (≈ grafit szczotkowany)", "1.05, 1.08, 2.03",
     "Talis E nie występuje w stali szczotkowanej — dostępne: chrom, czarny mat, biały mat, czarny chrom szczotkowany, złoto, brąz szczotkowany; grafit szczotkowany akceptowany w [A2]", "seria z wykończeniem stal szczotkowana innego producenta", 1500, "szt"),
    ("A2", "Armatura kuchni", "BLANCO CATRIS-S Flexo Filter + zlew BLANCO ETAGON 700-U, filtr Aquaphor Morion", "—", "stal (wybór inwestora)", "1.11", "zlew pod oknem: parapet O1 +1,05 (K14)", "—", 4300, "kpl"),
    ("A3", "Armatura natrysk", "Zestaw podtynkowy z termostatem: deszczownica 30 cm + słuchawka klasyczna na drążku/uchwycie", "korpus uniwersalny (montaż w etapie I)", "K8", "1.05, 2.03", "ograniczniki przepływu 10–12 l/min (PW IS D2)", "—", 4000, "kpl"),
    ("C1", "Ceramika", "WC wiszące bezrantowe + deska wolnoopadająca; bidetta (bateria podtynkowa z rączką)", "—", "biel", "1.05, 1.08, 2.03", "stelaż z zabudową GK + płytki, szafka nad stelażem", "—", 1500, "szt"),
    ("C2", "Ceramika", "Umywalki podblatowe prostokątne (1.08, 2.03), 1 większa w 2.03", "50 × 35 / 60 × 40", "biel", "1.08, 2.03", "bez nablatowych, wiszących, okrągłych ([A2])", "Koło Traffic (meblowa)", 700, "szt"),
    ("C3", "Ceramika", "Wanna akrylowa przyścienna 180 × 70–80 do zabudowy, odpływ przy krawędzi (nie centralny)", "180 × 80", "biel", "2.03", "obudowa GK + płytki z rewizją; budżetowa ([S] 05)", "—", 1600, "szt"),
    ("G1", "Szkło", "Kabiny z drzwiami uchylnymi (np. Radaway lub równoważne), szkło 8 mm z powłoką łatwoczyszczącą", "100 × 100 / 100 × 110", "bezbarwne, profile K8", "1.05, 2.03", "bez brodzika, odpływ liniowy", "szkło 6 mm", 3500, "kpl"),
    ("G2", "Lustra", "Lustra LED (1.08, 2.03 podgrzewane), szafka lustrzana LED z gniazdami (1.05), lustra pionowe LED (1.01)", "wg rozwinięć E5", "—", "1.01, 1.05, 1.08, 2.03", "CRI ≥ 90, 3000 K", "—", 1500, "szt"),
    ("D1", "Drzwi", "Drzwi wewnętrzne gładkie 80/200, lakier mat, ościeżnica regulowana, zawiasy ukryte, klamka stal szczotkowana/grafit", "80/200", "K2", "pokoje", "standardowa wysokość ([Q13])", "okleina CPL", 1900, "szt"),
    ("D2", "Drzwi", "Drzwi kasetowe 80/200, lakier mat", "80/200", "K2", "1.06", "[M]", "—", 2400, "szt"),
    ("D3", "Drzwi", "Drzwi przesuwne naścienne 90/200 z domykiem, system z maskownicą", "90/200", "K2 lub F2", "1.12", "na co dzień otwarte ([A3])", "—", 2400, "szt"),
    ("D4", "Drzwi", "Drzwi ukryte w zabudowie kuchni (front F2) do spiżarni, otwierane do środka", "≈75/205", "K5", "1.11/1.13", "zawias 3D, zamek magnetyczny", "—", 2800, "szt"),
    ("D5", "Drzwi", "Drzwi łazienkowe jak D1 z tuleją/podcięciem wentylacyjnym", "80/200", "K2", "1.03, 1.05, 1.08, 2.03", "—", "—", 1900, "szt"),
    ("SCH", "Schody", "Stopnie dąb lity 40 mm (lakier mat jak P2), podstopnice białe płytki mat, LED pod stopniami; balustrada stal czarny mat (szczeble pionowe w prześwicie ≤ 11 cm), pochwyt dąb", "17 stopni, b 100 cm", "K5 + K9", "1.10/2.01",
     "bok schodów: okładzina z płyty F2/biała GK zamiast czarnej blachy; pochwyt ciągły z przejściem na balustradę piętra", "stopnie dywanowe", 1200, "stopień"),
    ("T1", "Tekstylia", "Zasłony Wave na szynach podwójnych z torem na lampki (bez firan), len/len-poliester; sypialnia — zaciemniające", "fałda Wave 2,2×", "K11", "1.04, 1.07, 1.09, 1.10", "LED zasłon w karniszach GK", "poliester lnopodobny", 180, "mb"),
    ("T2", "Tapicerka", "Tkanina strukturalna, Martindale ≥ 50 000, odporna na pazury (sofa, krzesła, pufy)", "—", "K12", "1.01, 1.09, 1.10", "zdejmowane pokrowce na sofie", "—", 0, "—"),
    ("E1", "Osprzęt", "Simon 55 Line", "—", "K10 (kolor dobrany do tła)", "wszystkie", "przyciski monostabilne + panele PoE ([Q29])", "—", 60, "moduł"),
]
FLOOR_ROWS = [
    ("W1", "Gres tylko kuchnia + wiatrołap; jadalnia (z hokerami) i salon w drewnie",
     "Drewno w strefie wyjścia na taras, pod krzesłami obrotowymi i w zasięgu psa — rysy i wgniecenia widoczne już w 1. roku; wymaga mat ochronnych i renowacji. Dwa przejścia płytka–drewno w ruchu.", "niska–średnia"),
    ("W2", "Gres w kuchni, jadalni, komunikacji i pasie przy kominku; deska warstwowa w całym salonie (także pod szafką RTV) — REKOMENDACJA",
     "Drewno tylko w strefie wypoczynku (bez krzeseł, bez wyjścia z kuchni), ciepło pod stopami przy sofie; pas gresu przed kominkiem spełnia wymóg niepalnej posadzki przed wkładem. Jedno przejście, prosta linia y −13,10.", "wysoka"),
    ("W3", "Gres drewnopodobny wielkoformatowy (20 × 120 / 30 × 180, fuga 2 mm) w całej strefie",
     "Najtrwalszy, jednolity, najlepszy dla chłodzenia podłogowego. Ryzyko powtórki złego doświadczenia (Marazzi: krzywizna długich płyt, brudne fugi, chłód) — wymaga płyt rektyfikowanych o płaskości ≤ 0,5 mm, przesunięcia ≤ 1/3, systemu poziomowania.", "najwyższa"),
]


def main():
    with open(OUT / "CSV" / "E3_wykonczenia.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kod", "Kategoria", "Materiał / produkt referencyjny", "Format", "Kolor / wykończenie", "Pomieszczenia", "Trwałość / uwagi", "Zamiennik", "Cena orient. brutto [zł]", "j.m."])
        w.writerows(MAT)
    with open(OUT / "CSV" / "E3_paleta.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kod", "Element", "NCS / wzór", "HEX orientacyjny"])
        w.writerows(PALETA)
    T = lambda head, rows: ("<table><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>" +
                            "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")
    sw = "".join(f"<div class='sw'><div class='chip' style='background:{h}'></div><b>{k}</b> {esc(e)}<br><span>{esc(n)}</span></div>" for k, e, n, h in PALETA)
    roomrows = []
    for r in P.E0["rooms"]:
        fin = e2b.ROOMFIN[r[0]]
        fronts = {"1.11": "F1 dolne, F2 wysoka + panel półwyspu, B1, Ś7, A2, U1, Z1", "1.05": "F2 szafka, B3 (lub B1), A1, A3, C1, G1, G2", "1.08": "F2, B1, C1, C2, A1, G2",
                  "2.03": "F2, B1, C1–C3, A1, A3, G1, G2", "1.12": "F1/F2, Z1 (buty 35 cm), D3", "1.07": "F1 szafy, Ś8, T1 zaciemniające", "1.09": "Ś8, T1, T2, szafka RTV F2",
                  "1.01": "Ś5, G2, konsola F2", "1.10": "SCH, T2 krzesła, Ś6 (III)", "1.13": "regały, D4", "1.04": "F1 szafa, T1"}.get(r[0], "—")
        roomrows.append((r[0], r[1], fin[0], fin[1], fin[2], fin[3], fronts))
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4; margin: 14mm 13mm 14mm 15mm; } body { font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.34; color:#111; }
h1 { font-size: 16pt; margin: 0 0 2mm 0; } h2 { font-size: 11.5pt; margin: 5mm 0 1.5mm 0; border-bottom: 1px solid #999; } p { margin: 1mm 0 2mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.6mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.6pt; } td { font-size: 7.3pt; } tr { page-break-inside: avoid; } .meta { color:#444; font-size: 8pt; }
.sw { display: inline-block; width: 31%; margin: 0 1% 2mm 0; vertical-align: top; font-size: 7.6pt; } .sw span { color:#555; }
.chip { width: 100%; height: 14mm; border: 0.5px solid #999; margin-bottom: 1mm; } .box { border: 1px solid #c33; padding: 2mm; margin: 2mm 0; background: #fff6f4; }
</style></head><body>"""]
    H.append("<h1>Bagnówka — koncepcja wnętrz<br>E3 Materiały i kolory</h1><p class='meta'>2026-12-10 • rewizja E3 • podstawa: E2 rev. D (W01/W02 + korekty), ankiety A1–A3, [S], [M]</p>")
    H.append("<div class='box'><b>Kierunek:</b> przytulny, nowoczesny, naturalny — ciepły minimalizm z elementami japandi i modern classic, odwaga 3/10. Jedna ciepła biel na wszystkich ścianach (K1), "
             "dąb naturalny przygaszony dopasowany do okien Woodec Turner Oak (K5), jasny kremowy beż w łazienkach (K3), blaty z konglomeratu bez wyraźnych żył (K6), armatura metal szczotkowany (K8), "
             "czarny mat wyłącznie jako akcent (balustrada, doniczki). Wszystko zamknięte w szafkach, fronty gładkie matowe, bez lameli, ryfli, zaokrąglonych szafek i lakierowanych powierzchni roboczych. "
             "Kody materiałów są te same co na rzutach E2 i w kartach pomieszczeń.</div>")
    H.append("<h2>1. Paleta (barwy orientacyjne — dobór na fizycznych wzornikach NCS i próbkach)</h2>" + sw)
    H.append("<h2>2. Karta materiałów</h2>" + T(["Kod", "Kategoria", "Materiał / produkt referencyjny", "Format", "Kolor / wykończenie", "Gdzie", "Trwałość / uwagi", "Zamiennik"], [m[:8] for m in MAT]))
    H.append("<h2>3. Podłoga strefy dziennej — ocena (K8)</h2>" + T(["Wariant", "Zakres", "Ocena", "Trwałość"], FLOOR_ROWS) +
             "<p><b>Zgodność z ogrzewaniem i chłodzeniem podłogowym:</b> deska dwuwarstwowa 14 mm klejona całopowierzchniowo klejem elastycznym (silanowym) ma R ≈ 0,09–0,10 m²K/W (≤ 0,15), panele z podkładem ≤ 0,10, gres ≈ 0,01. "
             "Warunki dla drewna: wylewka wygrzana wg protokołu, wilgotność CM ≤ 1,8 % (cementowa) / ≤ 0,3 % (anhydrytowa), temperatura powierzchni ≤ 27 °C przy grzaniu, przy chłodzeniu kontrola punktu rosy i RH 40–60 % (rekuperator + AC-Z). "
             "Dąb szczotkowany w jasnym kolorze najlepiej ukrywa ślady pazurów; lakier mat twardy (nie olej) przy wejściu z jadalni.</p>"
             "<p><b>Przejście płytka–drewno w jednym poziomie:</b> gres 10 mm + klej ≈ 5 mm = 15 mm; deska 14 mm + klej ≈ 1 mm = 15 mm — bez podnoszenia wylewki. Styk na linii y −13,10 (granica salonu), dylatacja 3–5 mm wypełniona korkiem lub niskim profilem w kolorze K8. "
             "W2 obejmuje deską cały salon, także pod szafką RTV; gres zostaje w pasie przed kominkiem (niepalna posadzka przed wkładem).</p>")
    H.append("<h2>4. Łazienki</h2><p>Jasne, kremowo-beżowe płytki 120 × 60 (Ś2/Ś3/P5), za lustrami płytki ryflowane lub drobne białe (Ś4), szafki podwieszane w dębie (F2), blaty z konglomeratu lub Corian (1.05). "
             "<b>Armatura:</b> wybrana seria Hansgrohe Talis E nie jest oferowana w stali szczotkowanej. Producent podaje dla Talis E wykończenia: chrom, czarny mat, biały mat, czarny chrom szczotkowany, złoto polerowane i brąz szczotkowany "
             "(nikiel szczotkowany tylko na niektórych rynkach). Rekomendacja: Talis E w czarnym chromie szczotkowanym — odpowiada „grafitowi szczotkowanemu” zaakceptowanemu w ankiecie A2; jeśli ma zostać stal, trzeba wybrać inną serię "
             "z wykończeniem stal szczotkowana (do decyzji). Słuchawka prysznicowa klasyczna (nie wąska), bateria wannowa podtynkowa, bez baterii nawannowej z wyciąganą słuchawką.</p>"
             "<p><b>Corian a konglomerat (1.05):</b> Corian zintegrowany — bez fug i szczelin przy umywalkach, ciepły w dotyku, naprawialny szlifowaniem; wrażliwszy na gorące przedmioty i rysy. "
             "Konglomerat z 2 umywalkami podblatowymi — twardszy, odporniejszy na plamy, ale z szczeliną silikonową przy każdej umywalce. Różnica rzędu kilku tysięcy złotych (CSV).</p>")
    H.append("<h2>5. Kuchnia</h2><p>Dolne fronty lakier mat K2 z cienkimi profilami krawędziowymi w kolorze szampana (czarne się obijają), wysoka zabudowa i panel półwyspu od strony jadalni w dębie F2, "
             "blat i pas nad blatem z Technistone Noble Ivory White polerowanego 20 mm (alternatywa Emperador Beige), zlew ETAGON 700-U podwieszany, bateria CATRIS-S Flexo Filter. "
             "Szuflady wszędzie, gdzie się da (1 niska + 2 równe), tip-on tylko w górnych szafkach. Kącik kawowy z LED we wnęce nad blatem przy zlewie.</p>")
    H.append("<h2>6. Schody, drzwi, listwy</h2><p>Stopnie dąb lity 40 mm w tym samym tonie co P2, podstopnice białe płytki mat, LED pod stopniami; balustrada stalowa ażurowa (szczeble pionowe, prześwit ≤ 11 cm — bezpieczeństwo dzieci) w czarnym macie, pochwyt dębowy prowadzony ciągle na balustradę piętra. "
             "Bok schodów nad zabudową: zamiast czarnej blachy okładzina z płyty dębowej F2 lub biała GK (lżej optycznie). Drzwi gładkie 200 cm w bieli K2, kasetowe do garderoby 1.06, przesuwne w 1.12, ukryte do spiżarni. "
             "Listwy: proste L1 malowane w kolorze ściany; opcja L3 — listwa ukryta aluminiowa (bez kurzu, ≈3–4 × droższa, decyzja przed tynkami).</p>")
    H.append("<h2>7. Macierz: pomieszczenie × wykończenie</h2>" + T(["Pom.", "Nazwa", "Posadzka", "Ściany", "Sufit", "Listwa", "Zabudowy, blaty, armatura, tekstylia"], roomrows))
    H.append("<h2>8. Decyzje do podjęcia</h2><ol><li>Armatura łazienek: Talis E czarny chrom szczotkowany (rekomendacja, ≈ grafit z ankiety) albo inna seria w stali szczotkowanej.</li>"
             "<li>Blat kuchni: Noble Ivory White (rekomendacja — sprawdzony u Was) albo Emperador Beige.</li><li>Umywalki 1.05: Corian zintegrowany albo konglomerat + 2 podblatowe.</li>"
             "<li>Listwy: L1 proste albo L3 ukryte (decyzja przed tynkami).</li><li>Bok schodów: dąb F2 albo biała GK.</li><li>Próbki do zamówienia: gres P1/P5, deska P2, fronty F1/F2, blat B1/B2, farba K1 (próbne malowanie na ścianie).</li></ol>")
    H.append("<h2>9. Pliki</h2><ul><li>E3_materialy_i_kolory.pdf</li><li>CSV/E3_wykonczenia.csv (z cenami orientacyjnymi i zamiennikami), CSV/E3_paleta.csv</li><li>_generator/e3.py</li></ul>"
             "<p class='meta'>Źródło wykończeń Talis E: hansgrohe FinishPlus (ArchDaily), strony produktów hansgrohe.com, Harvey Norman (nikiel szczotkowany).</p></body></html>")
    hp = src.GEN / "out" / "E3.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = OUT / "E3_materialy_i_kolory.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import pymupdf as fitz
    d = fitz.open(str(pdf))
    d[0].get_pixmap(dpi=85).save(str(OUT / "Podglad" / "E3_str1.png"))
    codes_doc = {m[0] for m in MAT}
    used = set()
    for fin in e2b.ROOMFIN.values():
        for c in list(e2b.FIN):
            if c in " ".join(fin):
                used.add(c)
    print("E3:", d.page_count, "str.; kodów w karcie:", len(MAT), "| kody z rzutów bez opisu w karcie:", sorted(used - codes_doc))


if __name__ == "__main__":
    main()
