# -*- coding: utf-8 -*-
"""Opis techniczny z obliczeniami, zestawienie materiałów, dokument zbiorczy PDF (opis + rysunki)."""
import csv
import html
import json
import math
import subprocess
from pathlib import Path

import inst
import podlogowka as PD

GEN = Path(__file__).parent
ROOT = GEN.parent
OB = ROOT / "Obliczenia"
DATE = "2026-12-09"

SHEETS = [
    ("S-01", "S-01_Plan_sytuacyjny_instalacji_zewnetrznych", "Plan sytuacyjny — instalacje zewnętrzne sanitarne", "1:150", "A2"),
    ("T-01", "T-01_Maszynownia_1_14_rzut_i_widoki", "Maszynownia 1.14 — rzut i widoki ścian", "1:20", "A2"),
    ("CO-01", "CO-01_Ogrzewanie_chlodzenie_plaszczyznowe_parter", "Ogrzewanie i chłodzenie płaszczyznowe — rzut parteru", "1:50", "A1"),
    ("CO-02", "CO-02_Ogrzewanie_chlodzenie_plaszczyznowe_pietro", "Ogrzewanie i chłodzenie płaszczyznowe — rzut piętra", "1:50", "A1"),
    ("CO-03", "CO-03_Schemat_technologiczny_PC_CWU_woda", "Schemat technologiczny — PC, dolne źródło, chłodzenie, CWU, woda", "—", "A2"),
    ("WK-01", "WK-01_Woda_i_kanalizacja_parter", "Instalacja wodociągowa i kanalizacja — rzut parteru", "1:50", "A1"),
    ("WK-02", "WK-02_Woda_i_kanalizacja_pietro", "Instalacja wodociągowa i kanalizacja — rzut piętra", "1:50", "A1"),
    ("WK-03", "WK-03_Schematy_rozwiniec_wod_kan", "Schematy rozwinięć wod-kan", "—", "A2"),
    ("W-01", "W-01_Wentylacja_parter", "Wentylacja mechaniczna — rzut parteru", "1:50", "A1"),
    ("W-02", "W-02_Wentylacja_pietro_centrala", "Wentylacja mechaniczna — rzut piętra, centrala, czerpnia, wyrzutnia", "1:50", "A1"),
]

DEC = [
    ("D1", "Pompa ciepła solanka–woda klasy 12 kW, 3 sondy × 100 m", "rozdz. 4.1–4.3, CO-03, S-01"),
    ("D2", "Zasobnik CWU 400 l, wężownica ≥ 4 m², ograniczniki 10–12 l/min, cyrkulacja", "rozdz. 4.4, 6.4, CO-03"),
    ("D3", "Chłodzenie pasywne podłogówką z kontrolą punktu rosy", "rozdz. 4.6, 5.5, CO-01/02"),
    ("D4", "Wentylacja — system rozdzielaczowy z rur elastycznych", "rozdz. 9, W-01/02"),
    ("D5", "Okap wyciągowy z silnikiem zewnętrznym + nawiew kompensacyjny", "rozdz. 9.6, W-01/02"),
    ("D6", "Deszczówka tylko do ogrodu, zbiornik ok. 6 m³, rozsączanie", "rozdz. 8, S-01"),
    ("D7", "Zlew w garażu i pralni, RO w kuchni, bez przyłącza lodówki, 3 krany w ogrodzie", "rozdz. 6, WK-01, S-01"),
    ("D8", "Garaż temperowany podłogówką 8–12 °C", "rozdz. 5, CO-01"),
    ("D9", "Szambo 10 m³ + rezerwa pod sieć", "rozdz. 7.4, S-01"),
    ("D10", "Posadzki: salon deska, pokoje panele, reszta gres", "rozdz. 5.1, CO-01/02"),
    ("D11", "Bez grzejników drabinkowych (łazienki: ogrzewanie ścienne)", "rozdz. 5.4"),
    ("D12", "WC podwieszane, natryski walk-in z odpływem liniowym, sauna sucha", "rozdz. 6, 7, WK-01/02"),
    ("D13", "Jacuzzi zewnętrzne, napełnianie z kranu ogrodowego, bez stałych rur", "rozdz. 6.6, S-01"),
    ("D14", "Modele referencyjne „lub równoważne” zgodne z wymaganiami elektryki", "rozdz. 12"),
]


def cwu_scenarios():
    T_cold, T_mix = 8.0, 40.0

    def run(V, events, T_tank=55.0, P_kw=10.0, delay=8, usable=0.85):
        frac = (T_mix - T_cold) / (T_tank - T_cold)
        avail = V * usable
        reheat = P_kw * 1000 / (4186 * (T_tank - T_cold)) * 60
        t_end = max(s + d for s, d, q in events) + 1
        st = min(s for s, d, q in events)
        lo = avail
        drawn = 0.0
        for t in range(t_end):
            dr = sum(q * frac for s, d, q in events if s <= t < s + d)
            drawn += dr
            avail = min(V * usable, avail - dr + (reheat if t >= st + delay else 0.0))
            lo = min(lo, avail)
        return lo, drawn

    def seq(n, dur, q, gap=2, start=0):
        return [(start + i * (dur + gap), dur, q) for i in range(n)]
    sc = [("5 pryszniców po kolei, 10 l/min × 8 min", seq(5, 8, 10)),
          ("2 łazienki naraz (2+2+1), 10 l/min × 8 min", seq(3, 8, 10) + seq(2, 8, 10)),
          ("wanna 160 l + 4 prysznice 10 l/min × 8 min", [(0, 12, 160 / 12)] + seq(4, 8, 10, start=14)),
          ("5 × deszczownica 14 l/min × 10 min po kolei", seq(5, 10, 14)),
          ("2 łazienki naraz, deszczownice 14 l/min × 10 min", seq(3, 10, 14) + seq(2, 10, 14))]
    rows = []
    for nm, ev in sc:
        a = run(300, ev)
        b = run(400, ev)
        rows.append([nm, f"{a[1]:.0f}", f"{a[0]:.0f}" if a[0] > 0 else "brak CWU", f"{b[0]:.0f}" if b[0] > 0 else "brak CWU"])
    return rows


def T(rows, head, cls=""):
    h = "".join(f"<th>{html.escape(str(x))}</th>" for x in head)
    b = "".join("<tr>" + "".join(f"<td>{html.escape(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table class='{cls}'><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table>"


def fm(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


def main():
    ozc = json.loads((GEN / "ozc.json").read_text(encoding="utf-8"))
    pd = json.loads((GEN / "podlogowka.json").read_text(encoding="utf-8"))
    ins = json.loads((GEN / "inst.json").read_text(encoding="utf-8"))
    loops = pd["loops"]
    heated = {k: v for k, v in ozc.items() if k != "1.15"}
    PHI_T = sum(v["PHI_T"] for v in heated.values())
    PHI_V = sum(v["PHI_V"] for v in heated.values())
    PHI = PHI_T + PHI_V
    PHI_G = ozc["1.15"]["PHI"]
    L_pipe = sum(l["L"] for l in loops if l["kind"] == "podłoga")
    L_wall = sum(l["L"] for l in loops if l["kind"] == "ściana")
    A_floor = sum(l["A"] for l in loops if l["kind"] == "podłoga")
    Q_cool = sum(r["Q_cool"] for r in pd["rooms"].values())
    v, vs = inst.vent()
    # zestawienie materiałów
    tube_len = 0.0
    from went_plans import BOX_SU, BOX_EX
    for o in v:
        box = BOX_SU if o["rodzaj"] == "nawiew" else BOX_EX
        tube_len += (abs(o["xy"][0] - box[0]) + abs(o["xy"][1] - box[1])) / 1000 * 1.25 * o["rury"]
    mat = [
        ("1", "Pompa ciepła solanka–woda, modulowana 3–12 kW (B0/W35), wbudowane pompy solanki i CO, zawór 3D, grzałka 7 kW, Modbus, SG-Ready — NIBE S1155-12 lub równoważna", "kpl.", 1),
        ("2", "Moduł chłodzenia pasywnego (wymiennik solanka/woda, zawór 3D, pompa) zgodny z PC — np. NIBE PCS 44", "kpl.", 1),
        ("3", "Zasobnik CWU 400 l, wężownica dla PC ≥ 4,0 m², Ø ≤ 700 mm z izolacją, h ≤ 1950 mm, anoda tytanowa", "szt.", 1),
        ("4", "Bufor/sprzęgło 100 l, 4 króćce, izolacja paroszczelna (praca chłodnicza)", "szt.", 1),
        ("5", "Grupa pompowa P1 obiegu rozdzielaczy (pompa elektroniczna Δp = const, ~1,3 m³/h, 3,5 m), separator magnetyczny + filtr", "kpl.", 1),
        ("6", "Naczynie wzbiorcze CO 25 l (p0 1,0 bar) + zawór bezpieczeństwa 2,5 bar", "kpl.", 1),
        ("7", "Naczynie wzbiorcze CWU 25 l przepływowe + grupa bezpieczeństwa 6 bar", "kpl.", 1),
        ("8", "Naczynie solanki 25 l + zawór bezp. 3 bar + zestaw napełniania i płukania z filtrem", "kpl.", 1),
        ("9", "Odwierty i sondy pionowe U PE100-RC 2×40×3,7, 100 m, z głowicą, wypełnienie bentonit–cement λ ≥ 2,0 W/mK, test TRT, próby ciśnieniowe", "kpl.", 3),
        ("10", "Rury solanki PE100-RC 40×3,7 w gruncie (6 rur od sond do 1.14)", "m", round(6 * 36)),
        ("11", "Kolektor solanki 3 obw. z rotametrami, zaworami, odpowietrzeniem, izolacja", "kpl.", 1),
        ("12", "Glikol propylenowy, roztwór gotowy do −15 °C", "l", 650),
        ("13", f"Rozdzielacze CO ze stali nierdz. z przepływomierzami: CO01 6 obw., CO02 13 obw., CO03 14 obw., w szafkach", "kpl.", 3),
        ("14", "Siłowniki termoelektryczne NO 24 V (wg PW elektryki)", "szt.", len(loops)),
        ("15", "Rura PE-Xa 16×2 z barierą EVOH (pętle podłogowe)", "m", round(L_pipe * 1.05)),
        ("16", "Rura PE-Xa/PE-RT 14×2 (ogrzewanie ścienne) + szyny montażowe", "m", round(L_wall * 1.05)),
        ("17", "Płyta systemowa z wypustkami / folia rastrowa + izolacja (powierzchnia pętli)", "m²", round(A_floor * 1.1)),
        ("18", "Taśma brzegowa 8 × 150 mm, profile dylatacyjne", "m", 420),
        ("19", "Rura PE-RT/Al/PE 26×3 w izolacji 9 mm (przewody do CO02 i CO03)", "m", 70),
        ("20", "Rury wielowarstwowe PE-RT/Al/PE 16–40 (ZW, CWU, CYR) z kształtkami zaprasowywanymi, otuliny", "m", 230),
        ("21", "Zestaw wodomierzowy: zawór, filtr, wodomierz z nadajnikiem, zawór EA, reduktor, zawór W7 (elektryka)", "kpl.", 1),
        ("22", "Zmiękczacz kolumnowy z by-passem i zaworem mieszającym twardości", "kpl.", 1),
        ("23", "Mieszacz termostatyczny 55 °C, zawory termostatyczne cyrkulacji (2), pompa cyrkulacji (GN30)", "kpl.", 1),
        ("24", "Przybory: WC podwieszane + stelaże (3), umywalki (3), wanna (1), baterie natryskowe podtynkowe z termostatem (2), odpływy liniowe (2), zlewy gospodarcze (2), zlewozmywak", "kpl.", 1),
        ("25", "Filtr odwróconej osmozy pod zlewem z kranikiem", "kpl.", 1),
        ("26", "Kanalizacja: PVC-U SN8 Ø110/160 (podposadzkowa i zewnętrzna), PP-HT Ø40/50/110, wpusty Ø50 z syfonem suchym (2), AAV (4), wywiewka Ø110", "kpl.", 1),
        ("27", "Studzienki PP Ø425 z kinetą (S1, S2)", "szt.", 2),
        ("28", "Zbiornik szczelny 10 m³ (żelbetowy lub prefabrykat z atestem) z włazem i odpowietrzeniem", "kpl.", 1),
        ("29", "Zbiornik deszczówki 6 m³ PE podziemny z filtrem, kotwieniem; skrzynki rozsączające 0,3 m³", "kpl./szt.", "1 / 12"),
        ("30", "Kanalizacja deszczowa PVC-U Ø110/160, osadniki pod rurami spustowymi", "m / szt.", "95 / 10"),
        ("31", "Linia ogrodowa PE 32, słupki z zaworami i EA (3), studzienka spustowa SO", "kpl.", 1),
        ("32", "Centrala wentylacyjna z odzyskiem ciepła 600 m³/h, przeciwprąd, EC, Modbus — Zehnder ComfoAir Q600 ST lub równoważna", "kpl.", 1),
        ("33", "Nagrzewnica wstępna PTC 1,5 kW modulowana (kanał czerpny Ø250)", "szt.", 1),
        ("34", "Skrzynki rozdzielcze z tłumikami: nawiew 20 króćców, wywiew 20 króćców", "szt.", 2),
        ("35", "Rury elastyczne Ø90 / płaskie 51 × 132 z kształtkami (wg trasy)", "m", round(tube_len)),
        ("36", "Zawory sufitowe Ø125 z plenum (nawiew 8, wywiew 12), zawór stalowy sauny Ø100", "szt.", 21),
        ("37", "Czerpnia ścienna Ø250, wyrzutnia dachowa Ø250, przewody Ø250 w izolacji 50 mm", "kpl.", 1),
        ("38", "Okap z silnikiem zewnętrznym 400–600 m³/h, przewód Ø200 stalowy, klapa zwrotna, tłumik; nawiew kompensacyjny Ø160 z przepustnicą 230 V", "kpl.", 1),
    ]
    with open(OB / "Zestawienie_materialow.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Poz.", "Opis", "j.m.", "Ilość"])
        for r in mat:
            w.writerow(r)
    H = []
    H.append(f"""<html><head><meta charset='utf-8'><style>
    @page {{ size: A4; margin: 16mm 14mm 16mm 16mm; }}
    body {{ font-family: Arial, sans-serif; font-size: 9.6pt; line-height: 1.38; color:#111; }}
    h1 {{ font-size: 17pt; margin: 0 0 4mm 0; }} h2 {{ font-size: 12.5pt; margin: 6mm 0 2mm 0; border-bottom: 1px solid #888; }}
    h3 {{ font-size: 10.5pt; margin: 4mm 0 1.5mm 0; }}
    table {{ border-collapse: collapse; width: 100%; margin: 2mm 0 3mm 0; font-size: 8.4pt; page-break-inside: auto; }}
    th, td {{ border: 0.5px solid #777; padding: 1.2px 3px; vertical-align: top; }} th {{ background: #e8e8e8; }}
    tr {{ page-break-inside: avoid; }} .title {{ height: 250mm; }} .small {{ font-size: 8pt; color:#333; }}
    .pb {{ page-break-before: always; }} ul {{ margin: 1mm 0 2mm 4mm; padding-left: 4mm; }}
    </style></head><body>""")
    H.append(f"""<div class='title'><h1>PROJEKT WYKONAWCZY<br>INSTALACJI SANITARNYCH</h1>
    <p style='font-size:12pt'><b>Ogrzewanie i chłodzenie płaszczyznowe, pompa ciepła solanka–woda z dolnym źródłem (sondy pionowe), instalacja wodociągowa (ZW, CWU, cyrkulacja), kanalizacja sanitarna i deszczowa, zbiorniki, wentylacja mechaniczna z odzyskiem ciepła</b></p>
    <p><b>Obiekt:</b> Dom jednorodzinny Bagnówka, dz. nr 21/27, obręb 0015, Białystok<br><b>Inwestor:</b> Rafał Dutkiewicz<br>
    <b>Stadium:</b> projekt wykonawczy, wydanie 0 — {DATE}<br><b>Podstawa:</b> projekt techniczny IS (Fabryka Projektu, R1 01.08.2026), PB 26.08.2026, PW konstrukcji WL-26-001, projekt funkcjonalny, PW elektryki rev2, decyzje inwestora D1–D14 z {DATE}</p>
    <p class='small'>Projekt opracowano z wykorzystaniem obliczeń inżynierskich (PN-EN 12831, PN-EN 1264, PN-92/B-01706, PN-EN 12056-2, PN-B-03430/Az3) w środowisku generatora rysunków CAD (DXF → CADCraft DWG/PDF). Przed realizacją projekt wymaga sprawdzenia i podpisania przez projektanta z uprawnieniami budowlanymi w specjalności instalacyjnej w zakresie sieci, instalacji i urządzeń cieplnych, wentylacyjnych, gazowych, wodociągowych i kanalizacyjnych (pola w tabelkach rysunkowych pozostawiono puste).</p>
    <h2>Zawartość</h2><ol>
    <li>Podstawa i zakres, decyzje inwestora</li><li>Dane wyjściowe</li><li>Projektowe obciążenie cieplne (OZC)</li><li>Źródło ciepła i chłodu, CWU</li>
    <li>Ogrzewanie i chłodzenie płaszczyznowe</li><li>Instalacja wodociągowa</li><li>Kanalizacja sanitarna, zbiornik szczelny</li><li>Kanalizacja deszczowa, zbiornik deszczówki</li>
    <li>Wentylacja mechaniczna z odzyskiem ciepła</li><li>Wytyczne branżowe (elektryka, konstrukcja, architektura)</li><li>Uzgodnienia do zamknięcia</li>
    <li>Zestawienie urządzeń i materiałów</li><li>Próby, odbiory, rozruch</li><li>Wykaz rysunków i plików</li></ol></div>""")
    # 1
    H.append("<h2 class='pb'>1. Podstawa i zakres opracowania</h2>")
    H.append("<p>Projekt wykonawczy uszczegóławia projekt techniczny instalacji sanitarnych (PT IS) do poziomu realizacji: wymiaruje pętle ogrzewania podłogowego i nastawy, dobiera urządzenia źródła ciepła, CWU i wentylacji, prowadzi trasy przewodów na rzutach 1:50 oraz koordynuje instalacje z konstrukcją (podciągi, przepusty, woda gruntowa) i PW elektryki rev2 (strefy, termostaty, rozdzielnice, maszynownia 1.14).</p>")
    H.append("<h3>1.1 Decyzje inwestora (2026-12-09)</h3>" + T([[a, b, c] for a, b, c in DEC], ["#", "Decyzja", "Realizacja w projekcie"]))
    H.append("""<h3>1.2 Korekty względem PT IS</h3><ul>
    <li>Studnia rozdzielaczowa sond w ogrodzie zastąpiona kolektorem w 1.14; drzwi zewnętrzne 1.14 zlikwidowane; zestaw wodomierzowy w narożniku płd.-wsch. 1.14 (PW elektryki rev2, U1.1–U1.4).</li>
    <li>Schemat technologii PC (SO-03) przeprojektowany — w PT tabelka z innego obiektu; bufor jako sprzęgło (100 % pętli z siłownikami), chłodzenie pasywne, zasobnik 400 l.</li>
    <li>Rozdzielacze: CO01 (1.14), CO02 (pralnia 1.03 — ściana wsch.), CO03 (2.07); strefy zgodne z listwami LS01–LS03 elektryki (zmiany w rozdz. 10.1).</li>
    <li>Grzejniki drabinkowe usunięte (D11); łazienki i WC dogrzewane ogrzewaniem ściennym z tego samego rozdzielacza.</li>
    <li>Wentylacja: centrala w 2.07 (jak rysunki PT, opis PT wskazywał pom. techniczne); system rozdzielaczowy zamiast kanałów spiro pod stropem; okap wyciągowy z silnikiem zewnętrznym i kompensacją.</li>
    <li>Wpust podłogowy w garażu z PT pominięty (ryzyko substancji ropopochodnych w zbiorniku szczelnym) — posadzka garażu ze spadkiem do bramy; dodatkowo wpusty w pralni i 1.14.</li>
    <li>Uwzględniono wodę gruntową 1,0–1,4 m p.p.t. (PW konstrukcji): wypór zbiorników, linia ogrodowa bez zaworów samoodwadniających.</li></ul>""")
    # 2
    H.append("<h2>2. Dane wyjściowe</h2>")
    H.append(T([["Strefa klimatyczna / θe", "IV / −22 °C; θm,e = 6,9 °C (stacja Białystok)"],
                ["Temperatury wewnętrzne", "pokoje, kuchnia, komunikacja, pom. gospodarcze 20 °C; łazienki, WC 24 °C; garaż 12 °C (praca 8–12 °C)"],
                ["Przegrody (charakterystyka energetyczna PT)", "SZ U = 0,131; dach D1 0,113; stropodach D2 0,138; podłoga P1 0,129; P2 0,180; strop nad garażem 0,132; okna 0,90; drzwi 1,30 W/m²K; ΔU mostków 0,05"],
                ["Szczelność / wentylacja", "n50 ≤ 1,5 1/h; odzysk ciepła η = 85 %; bilans 480/480 m³/h"],
                ["Stropy i posadzki", "płyta żelbetowa 20 cm (spód +2,80); posadzka parteru: wylewka 7 cm, EPS 20 cm; piętra: wylewka 7 cm, EPS 14 cm (+3,23)"],
                ["Konstrukcja — kolizje", "podciągi wystające ponad płytę: Poz-0.1 (oś G, 4–5) wierzch +3,20, Poz-0.3 (oś 2) +3,10 — bez rur i kanałów nad nimi"],
                ["Grunt i woda", "piaski drobne i średnie, piaski gliniaste, gliny; woda gruntowa 1,0–1,4 m p.p.t. (wahania sezonowe)"],
                ["Mieszkańcy / woda", "5 osób; 150 l/(os·d) → 0,75 m³/d"]], ["Parametr", "Wartość"]))
    # 3
    H.append("<h2 class='pb'>3. Projektowe obciążenie cieplne (PN-EN 12831)</h2>")
    H.append("<p>Obliczenie pokój po pokoju na podstawie wieloboków pomieszczeń z podkładu architektonicznego (zgodność powierzchni parteru z PB: 199,9 / 199,1 m²), przegród i otworów z PB i charakterystyki energetycznej. Straty przez grunt: f_g1 = 1,45, f_g2 = (θi − θm,e)/(θi − θe), U_equiv = 0,13 W/m²K. Wentylacja: nawiew po odzysku θsu = 13,7 °C, infiltracja 2·V·n50·e, powietrze transferowe do łazienek (20 → 24 °C).</p>")
    rows = [[k, v["name"], v["ti"], fm(v["A"], 2), f"{v['PHI_T']:.0f}", f"{v['PHI_V']:.0f}", f"{v['PHI']:.0f}", fm(v["q"], 1)] for k, v in sorted(ozc.items())]
    H.append(T(rows, ["Pom.", "Nazwa", "θi", "A [m²]", "Φ_T [W]", "Φ_V [W]", "Φ_HL [W]", "q [W/m²]"]))
    H.append(f"<p><b>Dom (bez garażu): Φ_T = {PHI_T:.0f} W, Φ_V = {PHI_V:.0f} W, Φ_HL = {PHI:.0f} W; garaż (12 °C): {PHI_G:.0f} W; razem {PHI + PHI_G:.0f} W.</b> "
             f"Charakterystyka energetyczna PT: Φ_HL = 9 190 W (z garażem). Różnica +{(PHI + PHI_G) / 9189.8 * 100 - 100:.0f} % wynika z przyjęcia n50 = 1,5 (górna granica WT) i strat do pomieszczeń o niższej temperaturze — obliczenie po stronie bezpiecznej.</p>")
    # 4
    H.append("<h2 class='pb'>4. Źródło ciepła i chłodu, CWU</h2>")
    H.append(f"""<h3>4.1 Dobór pompy ciepła</h3><p>Moc grzewcza wymagana przy θe = −22 °C: CO {PHI / 1000:.1f} kW (dom) + garaż {PHI_G / 1000:.1f} kW przy 12 °C (praca garażu 8 °C: ok. 1,7 kW) + CWU w doładowaniach. Doba projektowa: {PHI / 1000:.1f} kW × 24 h ≈ {PHI * 24 / 1000:.0f} kWh + CWU ok. 15 kWh → średnio {(PHI * 24 / 1000 + 15) / 24:.1f} kW; PC 12 kW (B0/W35) pracuje ok. {(PHI * 24 / 1000 + 15) / 12:.0f} h/dobę — zapas ok. 3–4 h na odszranianie zasobnika i przerwy EVU. Gruntowa PC zachowuje moc niezależnie od temperatury zewnętrznej (solanka ≈ 0 °C). Rezerwa: grzałka 6–9 kW (W6, PW elektryki). Większa PC (16 kW) wymagałaby 4. sondy i pracowałaby cyklicznie przy typowym obciążeniu 2–5 kW.</p>
    <p>Model referencyjny: NIBE S1155-12 (3–12 kW, zasilanie do 65 °C, wbudowane pompy obiegowe, zawór 3D CWU, grzałka 7 kW, Modbus TCP, SG-Ready) lub równoważny spełniający wymagania PW elektryki rozdz. 2.11 (Modbus RTU/TCP z publiczną mapą rejestrów, SG-Ready, wejście EVU, „heat demand”). Gabaryt ≤ 600 × 650 × 1500 mm, strefa obsługi 800 mm od frontu (T-01).</p>
    <h3>4.2 Dolne źródło</h3><p>3 sondy U PE100-RC 2×40×3,7 po 100 m (PT). Pobór z gruntu przy 12 kW i COP ≈ 4,5: ok. 9,3 kW → 31 W/m; dla piasków i glin nasyconych wodą VDI 4640 dopuszcza 40–55 W/m (1800–2400 h/rok). Roczny pobór ≈ 12–14 MWh → 40–47 kWh/(m·rok) (< 100). Regeneracja latem przez chłodzenie pasywne. Długość sond potwierdzić obliczeniem firmy wiertniczej (EED) i testem TRT; projekt robót geologicznych — wykonawca odwiertów. Rozstaw sond ≥ 8 m (S-01). Glikol propylenowy ok. 30 % (do −15 °C, PT), ok. 650 l zładu. Naczynie solanki 25 l, p0 = 1,0 bar, zawór 3 bar.</p>
    <h3>4.3 Bufor i obieg rozdzielaczy</h3><p>Wszystkie pętle mają siłowniki (strefy LS) — wg PT (SO-03) przy udziale pętli regulowanych &gt; 40 % bufor jest wymagany. Bufor 100 l pracuje jako sprzęgło: PC ładuje bufor własną pompą, pompa P1 (Δp = const, ok. 1,3 m³/h, 3,5 m) zasila rozdzielacze CO01–CO03. Izolacja bufora paroszczelna (chłodzenie). Naczynie CO: V ≈ 430 l zładu, e = 1,2 % → Vn = (5,2 + 2,0)·(2,5 + 1)/(2,5 − 1,0) ≈ 17 l → 25 l, p0 = 1,0 bar, zawór 2,5 bar.</p>""")
    H.append("<h3>4.4 Ciepła woda użytkowa (D2)</h3><p>Zasobnik 400 l z wężownicą ≥ 4 m² (≈ 0,33 m²/kW mocy PC), nastawa 52–55 °C, dezynfekcja 65 °C raz w tygodniu (PC + grzałka), mieszacz termostatyczny 55 °C. Symulacja minutowa (woda zimna 8 °C, mieszanina 40 °C, użyteczne 85 % pojemności, dogrzew PC 10 kW ≈ 180 l/h po 8 min):</p>"
             + T(cwu_scenarios(), ["Scenariusz", "pobór z zasobnika [l]", "zapas min. — 300 l", "zapas min. — 400 l"])
             + "<p>Wniosek: 400 l pokrywa wszystkie scenariusze z prysznicami do 10–12 l/min (ograniczniki przepływu deszczownic — D2); przy dwóch deszczownicach 14 l/min jednocześnie przez ok. 50 min zapas się wyczerpuje (scenariusz skrajny).</p>")
    H.append(f"""<h3>4.5 Krzywa grzewcza i automatyka</h3><p>Zasilanie 36 °C przy −22 °C, 30 °C przy 0 °C, 24 °C przy +15 °C. Strefy: termostaty TS → listwy LS01–LS03 → siłowniki NO (PW elektryki D7); sygnał „heat demand” z LS01 do PC; nastawy ECO z HA. Integracja: Modbus (PC, centrala), SG-Ready i EVU z RG (PW elektryki).</p>
    <h3>4.6 Chłodzenie pasywne (D3)</h3><p>PC wyłącza sprężarkę, solanka przez moduł PCS ochładza wodę w buforze; zasilanie podłogi ≥ punkt rosy + 2 K, min. 18 °C (czujniki RH w strefach chłodzonych). Moc chłodnicza płaszczyzn ≈ {Q_cool / 1000:.1f} kW (16–23 W/m²); dochładzanie i osuszanie — klimatyzacja AC-Z (PW elektryki). Strefy bez chłodzenia: łazienki, WC, garaż, 1.03, 1.06, 2.07.</p>""")
    # 5
    H.append("<h2 class='pb'>5. Ogrzewanie i chłodzenie płaszczyznowe (PN-EN 1264)</h2>")
    H.append(f"""<h3>5.1 Założenia</h3><p>Rura PE-Xa 16×2 z barierą EVOH; jastrych cementowy 45 mm nad rurą (λ = 1,2); opór posadzki R_λB: gres 0,02, panele 0,10 (z podkładem ≤ 0,03), deska warstwowa klejona 0,10 m²K/W (D10). Charakterystyka K_H = B·a_B·a_T^mT·a_D^mD (PN-EN 1264-2). θz = 36 °C przy θe = −22 °C; schłodzenie pomieszczenia miarodajnego 5 K; przepływy wyznaczone dla σ = 4–8 K (nastawialność przepływomierzy). Maks. długość pętli 100 m; maks. temperatura powierzchni 29 °C (pokoje), 33 °C (łazienki).</p>
    <p>Łącznie {len(loops)} obwodów: pętle podłogowe {L_pipe:.0f} m rury 16×2 na {A_floor:.0f} m², ogrzewanie ścienne {L_wall:.0f} m rury 14×2. Rozdzielacze: CO01 (1.14, LS01) — kuchnia, jadalnia, garaż; CO02 (1.03, LS02) — część wsch. parteru i salon; CO03 (2.07, LS03) — piętro. Bez pętli: 1.02 (ogrzewana doprowadzeniami), 1.13 spiżarnia (chłodna), 1.14 (zyski od urządzeń); 1.12 — wspólna pętla z 1.01.</p>""")
    rows = [[l["id"], l["room"], l["zone"], l["kind"], int(l["T"] * 100), fm(l["A"], 2), f"{l['L']:.0f}", f"{l['Lf']:.0f}", l["Q"], f"{l['flow']:.0f}", fm(l["l_min"], 2), fm(l["dp"], 1), "tak" if l["cool"] else "—"]
            for l in sorted(loops, key=lambda x: x["id"])]
    H.append(T(rows, ["Pętla", "Pom.", "Strefa", "Rodzaj", "T [cm]", "A [m²]", "L [m]", "dopr. [m]", "Q [W]", "V [l/h]", "nastawa [l/min]", "Δp [kPa]", "chł."]))
    rows = [[k, ozc[k]["name"][:28], fm(r["A_heat"], 2), fm(r["q_need"], 1), r["T"] if isinstance(r["T"], str) else int(r["T"] * 100), fm(r["K"], 2),
             fm(r["t_floor"], 1), (f"{r['wall']['A']} m², {r['wall']['Q']} W" if r["wall"] else "—"), r["Q_cool"] or "—"] for k, r in sorted(pd["rooms"].items())]
    H.append("<h3>5.2 Bilans pomieszczeń — płaszczyzny grzewcze</h3>" + T(rows, ["Pom.", "Nazwa", "A grzejna [m²]", "q wymag. [W/m²]", "T [cm]", "K_H", "θ pow. [°C]", "ogrzewanie ścienne", "Q ch. [W]"]))
    H.append("""<h3>5.3 Podciągi i dylatacje</h3><p>Na piętrze nad podciągami Poz-0.1 i Poz-0.3 (wierzch +3,20 / +3,10) nie układać rur — pętle w 2.06 obchodzą Poz-0.1 od wschodu (CO-02). Dylatacje jastrychu: taśma obwodowa, pola ≤ 30 m², bok ≤ 8 m, w progach; rury w osłonie w strefie dylatacji.</p>
    <h3>5.4 Ogrzewanie ścienne łazienek (D11)</h3><p>Moc podłogi łazienek przy 24 °C i 36/31 °C nie pokrywa strat (1.05: 484 W na 5 m² wolnej podłogi; 1.08: 245 W na 1,7 m²). Uzupełnienie: ogrzewanie ścienne w tynku cementowo-wapiennym (rura 14×2 co 10 cm, h 0,3–2,0 m) — 1.05: 3,8 m², 1.08: 2,6 m², 2.03: 1,7 m²; bez chłodzenia. Strefy ścienne oznaczyć na tynku przed montażem płytek (zakaz wiercenia — szablon/termowizja).</p>
    <h3>5.5 Wykonanie i próby</h3><ul><li>Próba szczelności pętli przed zalaniem: 6 bar / 24 h; podczas wylewania 3 bar.</li><li>Wygrzewanie jastrychu wg PN-EN 1264-4 (start 25 °C przez 3 dni, potem maks. temperatura przez 4 dni) — protokół; pomiar wilgotności przed posadzkami (CM ≤ 1,8 % jastrych cementowy pod panele/deskę).</li><li>Regulacja hydrauliczna wg tabeli nastaw, protokół przepływów.</li></ul>""")
    # 6
    w = ins["water"]
    ws = ins["water_sum"]
    H.append("<h2 class='pb'>6. Instalacja wodociągowa</h2>")
    H.append(T([[x["odcinek"], fm(x["sqn_zw"], 2), fm(x["sqn_cw"], 2), fm(x["q_zw"], 2), x["dn_zw"], fm(x["v_zw"], 2), fm(x["q_cw"], 2), x["dn_cw"], fm(x["v_cw"], 2)] for x in w],
                ["Odcinek", "Σqn ZW", "Σqn CWU", "q ZW [l/s]", "DN ZW", "v", "q CWU", "DN CWU", "v"]))
    p = ws["p_req"]
    H.append(f"""<p>Przepływ obliczeniowy budynku q = {fm(ws['q'], 2)} l/s (PT: 0,95 l/s). Wymagane ciśnienie za przyłączem: {fm(p['suma'], 2)} bar (geodezyjne {fm(p['geod'], 2)}, straty w rurach {fm(p['straty_rur'], 2)}, wodomierz {fm(p['wodomierz'], 2)}, filtr {fm(p['filtr'], 2)}, zmiękczacz {fm(p['zmiekczacz'], 2)}, EA {fm(p['zawor_EA'], 2)}, wypływ {fm(p['wyplyw'], 2)}). Reduktor ciśnienia — nastawa 4,0 bar; ciśnienie w sieci potwierdzić w warunkach przyłączenia (U15).</p>
    <h3>6.1 Przybory i punkty czerpalne</h3>""" + T([[f["id"], f["room"], f["opis"], "tak" if f["zw"] else "—", "tak" if f["cw"] else "—", f["h"]] for f in ins["fix"]], ["ID", "Pom.", "Przybór / punkt", "ZW", "CWU", "h [cm]"]))
    H.append(f"""<h3>6.2 Uzdatnianie i zabezpieczenia</h3><p>Za wodomierzem zawór antyskażeniowy EA (PN-EN 1717), filtr, reduktor, zawór W7 z napędem (SATEL, czujniki zalania ZA01–ZA08). Zmiękczacz kolumnowy z by-passem zasila całą instalację domową; linia ogrodowa, dolewka deszczówki (przerwa powietrzna AA) i napełnianie instalacji grzewczej — przed zmiękczaczem lub wężem. Filtr RO w kuchni (D7).</p>
    <h3>6.3 Materiały i izolacje</h3><p>Rury wielowarstwowe PE-RT/Al/PE z kształtkami zaprasowywanymi; w podłodze — ZW w otulinie 6 mm, CWU i CYR 9 mm (WT 2021); w maszynowni i pionie S1 — izolacja wg tabeli WT (20/30 mm).</p>
    <h3>6.4 Cyrkulacja CWU</h3>""" + T([[c["galaz"], c["L"], c["Q"], fm(c["m"], 1), c["dn"], c["zawor"]] for c in ins["circ"]], ["Gałąź", "L [m]", "straty [W]", "V [l/h]", "DN", "Armatura"])
             + "<p>Pompa cyrkulacji GN30 (PW elektryki) z zegarem; zawory termostatyczne utrzymują 55 °C na powrocie; dezynfekcja termiczna 65 °C przez otwarcie zaworów (funkcja termiczna).</p>")
    H.append("""<h3>6.5 Linia ogrodowa (D7)</h3><p>3 punkty poboru na słupkach (ZO1–ZO3) zasilane wodą niezmiękczoną, linia PE 32 sezonowa (0,6–0,8 m), ze spadkiem do studzienki spustowej SO. Zawory samoodwadniające nie są stosowane — przy wodzie gruntowej 1,0–1,4 m spust w strefie przemarzania groziłby zanieczyszczeniem i zamarzaniem. Każdy punkt z zaworem antyskażeniowym typu HA.</p>
    <h3>6.6 Jacuzzi (D13)</h3><p>Napełnianie wężem z ZO2 przy tarasie; spust na trawnik lub do skrzynek rozsączających po neutralizacji chloru/bromu — bez stałych przyłączy.</p>""")
    k = ins["sewer"]
    H.append(f"""<h2>7. Kanalizacja sanitarna, zbiornik szczelny</h2><p>PN-EN 12056-2, system I, K = 0,5: ΣDU = {fm(k['sdu'], 1)} l/s → Qww = {fm(k['q'], 2)} l/s (nie mniej niż DU miski WC 2,0 l/s). Kolektory podposadzkowe KA i KB Ø110 PVC-U SN8, i = 2 %; pion KS1 Ø110 z wywiewką nad dachem (w miejscu wietrzaka z PB); przybory parteru z zaworami napowietrzającymi (AAV). Poza budynkiem Ø160 PVC-U SN8, i = 1,5 % → studzienki S1, S2 Ø425 → zbiornik szczelny 10 m³.</p>
    <h3>7.1 Odpowietrzenie</h3><p>Główne odpowietrzenie przez KS1 (Ø110). Pozostałe wietrzaki z PB (rejon kuchni i skrzydła płd.) nie są wymagane — do uzgodnienia z architektem (mniej przejść przez dach) lub do wykorzystania jako dodatkowe odpowietrzenie gałęzi KB.</p>
    <h3>7.2 Zbiornik szczelny (D9)</h3><p>Pojemność 10 m³ (PB/PT), ścieki 0,75 m³/d → wywóz co ok. {k['days']:.0f} dni (sonda poziomu SZ, alarm 80 %). Lokalizacja: ≥ 2 m od granicy, ≥ 5 m od okien i drzwi (WT § 36). Woda gruntowa 1,0 m p.p.t. — sprawdzić stateczność na wypór pustego zbiornika (współczynnik ≥ 1,1): zbiornik żelbetowy monolityczny (PT) ma ciężar wystarczający przy nadsypce ≥ 0,5 m; prefabrykat — wg producenta, z płytą dociążającą. Odpowietrzenie Ø110 min. 0,5 m n.p.t.; rezerwa przyłączenia do sieci: odgałęzienie zaślepione w S2.</p>
    <h3>7.3 Próby</h3><p>Szczelność wodą przed zasypaniem (kanalizacja podposadzkowa i zewnętrzna), inwentaryzacja geodezyjna przed zasypaniem (BN-83/8836-02).</p>""")
    H.append("""<h2>8. Kanalizacja deszczowa i zbiornik deszczówki (D6)</h2><p>Dachy ok. 300 m², q = 130 l/(s·ha), ψ = 0,95 → Q ≈ 3,7 l/s; przewody Ø160 (Ø110 od rur spustowych), i ≥ 1 %, osadniki z koszem pod rurami spustowymi RS1–RS10 (położenia wg PB A03 do potwierdzenia). Zbiornik 6 m³ PE z filtrem koszowym, pompą DZ-P i pływakiem DZ-S (PW elektryki), kotwiony przeciw wyporowi; przelew do 12 skrzynek rozsączających (3,6 m³ brutto) w piaskach warstwy 1a, dno ≥ 0,4 m nad wysokim stanem wody gruntowej. Dolewka z sieci (DOL) wyłącznie przez przerwę powietrzną AA; deszczówka tylko do ogrodu (nawadnianie NAW 8 sekcji).</p>""")
    # 9
    H.append("<h2 class='pb'>9. Wentylacja mechaniczna z odzyskiem ciepła</h2>")
    H.append(T([[o["pom"], o["rodzaj"], o["q"], o["rury"], o["typ"]] for o in v], ["Pom.", "Rodzaj", "V [m³/h]", "rury", "Przewód"]))
    H.append(f"""<p>Bilans {vs['su']}/{vs['ex']} m³/h (≈ 0,61 1/h; ≥ 30 m³/h na osobę; wymagania PN-B-03430/Az3: kuchnia ≥ 50, łazienka ≥ 50, WC ≥ 30 m³/h spełnione). Sauna: 30 m³/h wywiewu z kabiny (stal Ø100).</p>
    <h3>9.1 Centrala</h3><p>Centrala przeciwprądowa 600 m³/h (Zehnder ComfoAir Q600 ST lub równoważna): η ≥ 85 %, wentylatory EC, SFP ≤ 0,30 W/(m³/h) przy 480 m³/h i 150 Pa, filtry ISO ePM1 55 % / Coarse, by-pass, Modbus RTU, wejście STOP (SATEL OUT5), tryb kominek. Zabezpieczenie przeciwzamrożeniowe: nagrzewnica wstępna PTC 1,5 kW (nowy obwód — rozdz. 10.1) + ograniczenie nawiewu poniżej −15 °C. Odpływ skroplin przez syfon kulowy.</p>
    <h3>9.2 Rozprowadzenie (D4)</h3><p>Skrzynki rozdzielcze z tłumikami przy centrali w 2.07; rury elastyczne z powłoką antystatyczną i antybakteryjną, max 30 m³/h na rurę: do parteru — płaskie 51 × 132 mm w warstwie EPS 14 cm stropu nad parterem, przejście Ø125 przez płytę do zaworu sufitowego; do piętra — Ø90 nad sufitem i w przestrzeniach za ściankami kolankowymi. Długość rur ok. {tube_len:.0f} m. Nad podciągami Poz-0.1/Poz-0.3 rur nie prowadzić (W-02).</p>
    <h3>9.3 Czerpnia i wyrzutnia</h3><p>Czerpnia ścienna Ø250 na elewacji zach. (PB), wyrzutnia dachowa Ø250 (PB); przewody izolowane paroszczelnie 50 mm; odległość czerpni od wyrzutni, wywiewki KS1 i wyrzutu okapu ≥ 8 m lub różnica wysokości.</p>
    <h3>9.4 Akustyka</h3><p>Tłumiki w skrzynkach; prędkość w rurach ≤ 2,5 m/s; centrala na konsoli z wibroizolacją; wymagany poziom w sypialniach ≤ 25 dB(A).</p>
    <h3>9.5 Kominek</h3><p>Kominek z zamkniętą komorą spalania i doprowadzeniem powietrza Ø120 pod posadzką (PB), z dopuszczeniem do pracy w budynku z wentylacją mechaniczną; tryb „kominek” centrali — lekkie nadciśnienie.</p>
    <h3>9.6 Okap (D5)</h3><p>Okap wyciągowy z wentylatorem zewnętrznym (dachowym lub kanałowym w poddaszu) 400–600 m³/h — hałas w kuchni ograniczony do szumu przepływu; przewód Ø200 stalowy (od okapu Ø150), izolowany 30 mm w poddaszu, klapa zwrotna szczelna, tłumik, wyrzut dachowy (PB). Nawiew kompensacyjny Ø160 z przepustnicą 230 V otwieraną sygnałem z okapu, wylot przy cokole szafek. Blokada okapu przy gorącym kominku: K-OK/TK01 (PW elektryki).</p>
    <h3>9.7 Garaż</h3><p>Wentylacja grawitacyjna wg PB/PT (nawiew szczelinami w bramie, wywiew Ø150 ponad dach), bez połączenia z centralą.</p>""")
    # 10
    H.append("<h2 class='pb'>10. Wytyczne branżowe</h2>")
    H.append("<h3>10.1 Elektryka (zmiany do PW elektryki rev2)</h3>" + T([
        ["E1", "LS02 i szafka CO02 przeniesione na ścianę wsch. pralni 1.03 (13530–13640; −7280…−6220), TS03 nad szafką", "przewody LS02, siłowniki"],
        ["E2", "TS08 (salon 1.09) przeniesiony z LS01 na LS02 (CO02)", "kabel C074 do 1.03"],
        ["E3", "TS17 — nowy termostat garażu 1.15 na LS01 (h 150, przy drzwiach do 1.14)", "nowy kabel YTKSY 2×2×0,8"],
        ["E4", "TS02 (1.02) bez strefy — czujnik temperatury dla HA; 1.12 w strefie TS01", "konfiguracja LS02"],
        ["E5", "Nagrzewnica wstępna centrali 1,5 kW 230 V, modulowana (sygnał z AHU), obwód B1 z RP1", "nowy obwód RP1"],
        ["E6", "Okap z wentylatorem zewnętrznym: zasilanie wentylatora (dach/poddasze) przez K-OK; przepustnica nawiewu kompensacyjnego 230 V/24 V sterowana stykiem okapu", "GN22, nowe przewody"],
        ["E7", "Moduł chłodzenia pasywnego PCS, pompa P1, czujniki RH stref chłodzonych — zasilanie i sygnały z PC-AUT / R-AUT", "PC-AUT"],
        ["E8", "Kolejność: listwy LS z wejściem trybu chłodzenia (blokada stref łazienek, WC, garażu, 1.03, 1.06, 2.07)", "konfiguracja LS"],
    ], ["#", "Zmiana", "Wpływ"]))
    H.append("<h3>10.2 Konstrukcja (przepusty i obciążenia)</h3>" + T([
        ["K1", "Pion S1: otwór w stropie 300 × 250 mm przy (5450; −8730), róg spiżarni 1.13 / hol 2.01", "przed betonowaniem stropu"],
        ["K2", "Pion KS1 Ø110: otwór Ø160 przy (11900; −5000), pralnia 1.03 / łazienka 2.03", "przed betonowaniem"],
        ["K3", "Zawory wentylacji parteru: 12 przepustów Ø125 w płycie (położenia W-01) — wiercone po uzgodnieniu zbrojenia", "uzgodnienie U14"],
        ["K4", "Przejścia przez ścianę fundamentową/ławę: 6 × PE 40 solanki (1.14, płd.), woda PE 40 (1.14, zach.), kanalizacja Ø160 (1.03, płn.), linia ogrodowa i DOL (1.14) — przepusty szczelne", "przed fundamentami"],
        ["K5", "Kanały podposadzkowe pod ławami wewnętrznymi — tuleje lub obniżenie ław w miejscach przejść (WK-01)", "przed fundamentami"],
        ["K6", "Podciągi Poz-0.1 i Poz-0.3 wystające ponad płytę — bez rur nad nimi (CO-02, W-02); brak potrzeby otworów w podciągach", "—"],
        ["K7", "Zbiornik szczelny i zbiornik deszczówki — sprawdzenie na wypór (woda gruntowa 1,0 m)", "U14"],
        ["K8", "Obciążenie stropu 2.07: centrala ok. 60 kg, rozdzielacz CO03 ok. 30 kg (na ścianie)", "—"],
    ], ["#", "Wymaganie", "Termin"]))
    H.append("<h3>10.3 Architektura i wnętrza</h3>" + T([
        ["A1", "Obudowy pionów: S1 w narożniku spiżarni i holu 2.01 (350 × 260), KS1 w narożniku pralni i 2.03 (przy końcu wanny) z rewizjami"],
        ["A2", "Pralka i suszarka w 1.03 przesunięte o 0,2 m na płd. (pion KS1 w narożniku); szafka CO02 na ścianie wsch. pralni"],
        ["A3", "Przejścia przez dach: wywiewka KS1 Ø110 (wietrzak PB), wyrzutnia Ø250, wyrzut okapu Ø200 — położenia wg PB A03; wywiewka ≥ 1 m nad górną krawędzią okien dachowych w promieniu 4 m"],
        ["A4", "Czerpnia Ø250 na elewacji zach. 2.07; nawiew kompensacyjny Ø160 w ścianie zach. kuchni (przy cokole)"],
        ["A5", "Ogrzewanie ścienne w łazienkach 1.05, 1.08, 2.03 — rozmieszczenie płytek i wyposażenia bez kotwienia w strefach z rurami"],
        ["A6", "Spadek posadzki garażu 1 % do bramy; korytko odwadniające przed bramą do kanalizacji deszczowej (zamiast wpustu w garażu)"],
    ], ["#", "Wymaganie"]))
    # 11
    H.append("<h2>11. Uzgodnienia do zamknięcia</h2>" + T([
        ["U12", "Sondy: długość (EED/TRT), projekt robót geologicznych, przepusty — wiertnik + konstruktor (z PW elektryki rev2)", "przed fundamentami"],
        ["U14", "Konstruktor: przepusty K1–K5, wypór zbiorników K7", "przed fundamentami / stropem"],
        ["U15", "Dostawca wody: warunki przyłączenia, ciśnienie w sieci, wodomierz główny", "przed przyłączem"],
        ["U16", "Projektant elektryki: zmiany E1–E8", "przed zamówieniem rozdzielnic"],
        ["U17", "Architekt: przejścia przez dach, obudowy pionów, elewacja zach. (czerpnia, kompensacja)", "przed SSZ"],
        ["U18", "Inwestor: wybór urządzeń równoważnych — weryfikacja gabarytów T-01 i interfejsów (Modbus)", "przed zamówieniem"],
    ], ["#", "Temat", "Termin"]))
    # 12
    H.append("<h2 class='pb'>12. Zestawienie urządzeń i materiałów (D14 — modele referencyjne lub równoważne)</h2>" + T([list(r) for r in mat], ["Poz.", "Opis", "j.m.", "Ilość"]))
    H.append("<p class='small'>Ilości rur i kształtek orientacyjne (z tras na rzutach + 5–25 % zapasu); ostateczne — z przedmiaru wykonawcy. Zestawienie w pliku Obliczenia/Zestawienie_materialow.csv.</p>")
    # 13
    H.append("""<h2>13. Próby, odbiory, rozruch</h2><ul>
    <li>Instalacja grzewcza: próba 1,5 × p robocze (min. 4 bar), pętle 6 bar przed jastrychem; płukanie, napełnienie wodą uzdatnioną (VDI 2035), odpowietrzenie.</li>
    <li>Dolne źródło: próba sond 6 bar przed i po zasypaniu (VDI 4640), protokół stężenia glikolu i przepływów rotametrów.</li>
    <li>Woda: 1,5 × p robocze, min. 10 bar (zeszyt 7 COBRTI / PN-EN 806-4), CWU przy 60 °C; dezynfekcja i badanie bakteriologiczne przed użytkowaniem.</li>
    <li>Kanalizacja: próba szczelności wodą przed zakryciem; inwentaryzacja geodezyjna sieci zewnętrznych.</li>
    <li>Wentylacja: pomiar strumieni na zaworach (±10 %), pomiar hałasu w sypialniach, protokół regulacji.</li>
    <li>Rozruch PC przez serwis producenta; nastawa krzywej, test SG-Ready/EVU/Modbus z elektryką; wygrzewanie jastrychu z protokołem.</li>
    <li>Dokumentacja powykonawcza: zdjęcia pętli i tras przed zakryciem (z miarką), protokoły, DTR, instrukcja obsługi i harmonogram serwisu (filtry centrali co 3–6 mies., zmiękczacz, glikol co 2 lata).</li></ul>""")
    # 14
    H.append("<h2>14. Wykaz rysunków i plików</h2>" + T([[a, c, d, e, f"DWG/{b}.dwg, PDF/{b}.pdf"] for a, b, c, d, e in SHEETS], ["Nr", "Tytuł", "Skala", "Format", "Pliki"]))
    H.append("<p>Obliczenia (CSV): OZC_pomieszczenia, Petle_ogrzewania, Przybory_i_punkty, Wentylacja_bilans, Zestawienie_materialow. Generator rysunków: _generator (Python/ezdxf → DXF → CADCraft DWG/PDF), odtworzenie: build_all.py.</p>")
    H.append("</body></html>")
    hp = GEN / "out" / "opis_sanitarny.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = ROOT / "Opis_techniczny_PW_instalacje_sanitarne.pdf"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from pypdf import PdfReader, PdfWriter
    n = len(PdfReader(str(pdf)).pages)
    wtr = PdfWriter()
    wtr.append(str(pdf))
    miss = []
    for a, b, *_ in SHEETS:
        f = ROOT / "PDF" / f"{b}.pdf"
        if f.exists():
            wtr.append(str(f))
        else:
            miss.append(b)
    out = ROOT / "Bagnowka_PW_Instalacje_sanitarne.pdf"
    wtr.write(str(out))
    print("opis stron:", n, "| arkuszy:", len(SHEETS) - len(miss), "| brak:", miss, "| razem stron:", len(PdfReader(str(out)).pages))
    print(f"Φ dom {PHI:.0f} W, garaż {PHI_G:.0f} W, pętle {len(loops)}, rura 16×2 {L_pipe:.0f} m, chłodzenie {Q_cool} W, rury went. {tube_len:.0f} m")


if __name__ == "__main__":
    main()
