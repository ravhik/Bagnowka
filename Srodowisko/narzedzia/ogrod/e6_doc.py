# -*- coding: utf-8 -*-
"""E6 — opis projektu ogrodu rev. L (HTML → PDF) + scalenie z arkuszami E6-01…E6-13; CSV: rośliny, nasadzenia ze współrzędnymi, elementy, nawadnianie, zraszacze,
oświetlenie, gniazda i krany, bilans, materiały, kosztorys, harmonogram, pielęgnacja, rejestry zmian. Liczby z modeli e6.py, e6_ros.py, e6_naw.py, e6_osw.py, e6_sun.py, e6_kosz.py;
wizualizacje z e6_viz.py."""
import csv
import html
import subprocess
import time
from collections import Counter

import pymupdf as fitz
from PIL import Image
from shapely.geometry import Point, Polygon

import e6 as G
import e6_front as FR
import e6_kosz as K
import e6_naw as N
import e6_osw as O
import e6_plan as PL
import e6_rab as RB
import e6_ros as RO
import e6_sun as SUN
import e6_warz as W
import qa_overlap as QA
import src

OUT = src.OUTP
SHEETS = [("E6-01", "E6-01_Plan_zagospodarowania_ogrodu", "Plan zagospodarowania 1:50 (A0), wstawka: palenisko później"),
          ("E6-02", "E6-02_Plan_nasadzen", "Plan nasadzeń 1:50 (A0): granice grup, kody, liczby sztuk, zestawienie wg rabat"),
          ("E6-03", "E6-03_Sondy_i_sieci", "Koordynacja instalacji podziemnych 1:50 (A0)"),
          ("E6-04", "E6-04_Detale_ogrodu", "Detale wykonawcze: ogrodzenia, tarasik, taras pod pergolą, śmietnik, słupek, LED wnęki"),
          ("E6-05", "E6-05_Nawadnianie", "Nawadnianie: 46 zraszaczy, zasięgi, pętle trawnika 1:50 (A0)"),
          ("E6-06", "E6-06_Oswietlenie_gniazda_krany", "Oświetlenie, sceny, gniazda, słupki, krany, pergola 1:50 (A0)"),
          ("E6-07", "E6-07_Strefa_wejscia", "Strefa wejścia: plan i przekroje 1:25 (A0)"),
          ("E6-08", "E6-08_Rosliny_na_froncie", "Rośliny na froncie: plan 1:50, widok 1:75, kalendarz"),
          ("E6-09", "E6-09_Rabata_poludniowa_i_zywoplot", "Rabata południowa i żywopłot: plan, widok i przekrój 1:25, porównanie gatunków, obrzeże"),
          ("E6-10", "E6-10_Brzozowy_zakatek", "Brzozowy zakątek: plac zabaw i palenisko 1:50, światło, korony, bezpieczeństwo"),
          ("E6-11", "E6-11_Warzywnik_i_jagodnik", "Warzywnik i jagodnik 1:50, detale 1:20, zbiory"),
          ("E6-12", "E6-12_Przekroje_i_analiza_sezonowa", "Przekroje kompozycji 1:50 i 1:75, analiza sezonowa"),
          ("E6-13", "E6-13_Nawadnianie_rury_i_linie", "Nawadnianie: rury, linie kroplujące w rzeczywistych trasach, detale 1:50 (A0)")]
esc = html.escape
f1 = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
xy = lambda p: f"({f1(p[0] / 1000, 2)}; {f1(p[1] / 1000, 2)})"


def T(head, rows, cls=""):
    h = "".join(f"<th>{esc(str(c))}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c if str(c).startswith('<') else esc(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table class='{cls}'><tr>{h}</tr>{b}</table>"


def register():
    reg = []
    so = G.PROBES_OLD
    L_ = lambda p: G.trench_len([p])
    R = G.rain_levels()
    kp = 4 + L_(G.CABLES["K-P"])
    # --- WS
    reg += [
        ("WS", "SG1–SG3", "sondy PC (S-01, site.py)", f"{xy(so['SG1'])} / {xy(so['SG2'])} / {xy(so['SG3'])} → {xy(G.PROBES['SG1'])} / {xy(G.PROBES['SG2'])} / {xy(G.PROBES['SG3'])}",
         "bliżej budynku; wszystkie kryteria S-01 spełnione (bez zmian od rev. C)"),
        ("WS", "COLL, SOL_IN", "rowy i przejście rur solanki", f"pień x = 1,40; przejście {xy(G.SOL_IN_OLD)} → {xy(G.SOL_IN)}; rowy {f1(G.trench_len(G.BRINE_OLD))} → {f1(G.trench_len(G.BRINE))} m", "krótsze trasy"),
        ("WS", "ZD", "zbiornik deszczówki 6 → 5 m³ (rev. N)", f"{xy(G.ZD_C_OLD)} → {xy(G.ZD_C)}, właz w pasie żwirowym przy szklarni", "uwaga inwestora: deszczówka bliżej szklarni; rev. N: uzupełniany ze studni, sonda poziomu"),
        ("WS", "kanalizacja deszczowa", "dwa kolektory Ø160, spadek 1 %",
         f"wschodni {f1(R['la'], 0)} m (RS2, RS10, RS4, RS5, RS6) i zachodni {f1(R['lb'], 0)} m (RS1, RS3, RS7–RS9, pergola); razem z odgałęzieniami {f1(R['total_old'], 0)} → {f1(R['total'], 0)} m",
         f"start P{f1(R['z0'], 2)}, wlot do ZD P{f1(R['inlet'], 2)}; rev. E: rura z naroża garażu (RS2) pod połączeniem z podjazdem i pod dojściem (x 10,50), ≥ 1,5 m od świdośliwy"),
        ("WS", "RZ", "skrzynki rozsączające 3,6 m³ → 9,0 × 2,0 × 0,42 m, 7,2 m³ (rev. M)", f"{xy(G.CRATES_OLD.centroid.coords[0])} → {xy(G.CRATES.centroid.coords[0])} (rev. F: {xy(G.CRATES_F.centroid.coords[0])})",
         f"dno P{f1(R['rz'], 2)}, czyli {f1(R['margin'], 2)} m nad wysoką wodą gruntową (wymagane 0,40); wierzch nad poziomem przelewu, przy ulewie woda cofa się do zbiornika; rev. G: 1,8 m na płn., ≥ 2,8 m od korzeni żywopłotu"),
        ("WS", "DOL", "dolewka z sieci PE 25", "usunięta razem z przepustem i zaworem w 1.14", "rev. N: decyzja inwestora 28.12.2026 (P-308), zbiornik uzupełnia studnia"),
        ("WS", "linia ogrodowa, SO", "wyjście z 1.14 i studzienka", f"x = 2,20 → x = 0,40; SO {xy(G.SO_OLD)} → {xy(G.SO)}; rev. F: odcinek do SL3 pod chodnikiem (x −0,80)", f"w PW IS linia x = 2,20 biegła pod ścianą kuchni (lico x = {f1(G.X_KW / 1000, 2)} wg PW K); rabata kuchenna zostaje wolna dla lilaka"),
        ("WS", "ZO1", "kran przy drewutni (słupek SL1)", "usunięty", "rev. N: decyzja inwestora 28.12.2026 (P-308); słupek zostaje z gniazdami"),
        ("WS", "ZO2", "kran przy grillu (słupek SL3)", f"{xy(G.ZO_OLD['ZO2'])} → {xy(G.ZO['ZO2'])}", "miejsce wskazane przez inwestora; także napełnianie jacuzzi"),
        ("WS", "ZO3", "kran przy szklarni (słupek SL4), woda ze studni (rev. N)", f"{xy(G.ZO_OLD['ZO3'])} → {xy(G.ZO['ZO3'])}", "miejsce wskazane przez inwestora; tabliczka „woda nie do picia”"),
        ("WS", "NAW", "komora wody ogrodowej (do rev. M studzienka 60 × 40)", f"{xy(G.NAW_OLD)} → {xy(G.NAW)}, 80 × 120, gł. 90", "rev. N: zawory 6 sekcji, filtry, naczynia, spusty i przyłącza sprężarki w jednym miejscu, obok zbiornika"),
        ("WS", "kanalizacja deszczowa przy drzewach", "rura Ø160 na odcinkach bliżej niż 2,5 m od pni (graby G1–G6, świdośliwa A1)", "PVC kielichowa → PE zgrzewana doczołowo, ok. 15 m", "rev. G: zamiast ekranów korzeniowych"),
        ("WS", "S6, borówki", "osobny zawór ręczny", "deszczówka z domieszką wody ze studni; twarda woda podnosi pH, sprawdzać raz w roku; rev. H: linia 5,5 m na miejscu malin", "kwaśne podłoże"),
        ("WS", "S6, winorośl", "linia rozruchowa (rev. H–J)", "usunięta; S3 podlewa całą rabatę wsch.", "rev. K: bez winorośli, decyzja inwestora 26.12.2026 (P-224)"),
        ("WS", "DZ-P", "pompa w zbiorniku", f"punkt pracy {f1(N.PUMP_Q)} m³/h przy {f1(N.PUMP_H)} bar, filtr 120 mesh, regulator 1,5 bar dla sekcji kroplujących", "dysze rotacyjne potrzebują 2,8 bar; rev. N: pętle zmniejszyły straty"),
        ("WS", "kanalizacja sanitarna", "odcinek do zbiornika szczelnego", "PW IS x = 12,30 → wyjście x 11,90 prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba",
         "1,5 m od naroża ławy skrzydła wsch.; rev. F: x 13,80 → 14,00, żeby lilaki miały 1,0 m od rury"),
        ("WS", "JAC", "jacuzzi", f"{xy(G.SITE_JAC)} → {xy(G.TUB_C)}: dmuchane Ø 2,0 pod pergolą", "bez stałych rur; spust na trawnik po odstaniu (bez chloru)"),
        ("WS", "nasyp", "wszystkie sieci w ogrodzie", "ok. 0,45 m więcej przykrycia; włazy i rewizje do nowego terenu", "ogród w poziomie tarasów")]
    # --- WE
    reg += [
        ("WE", "GZ01, ŚW1", "gniazda elewacyjne front → GN-W1 i GN-W2", f"{xy(G.GN[0][1])} i {xy(G.GN[1][1])}: obie ściany boczne wnęki, naprzeciw siebie, h 0,40, podwójne IP44",
         "rev. F: GN-W2 z tylnej ściany na boczną (uwaga inwestora); w każdym jedno stałe (RG-Q14), drugie sterowane (RG-Q13)"),
        ("WE", "GN48", "gniazdo tarasowe → GN-K1, GN-K2, GN-T", f"{xy(G.GN[2][1])} i {xy(G.GN[3][1])} h 0,45; {xy(G.GN[4][1])} h 1,10", "po obu stronach kanapy i między oknami kuchni i jadalni; RG-Q08"),
        ("WE", "GZ02–GZ04, ŚW2", "gniazda elewacyjne wsch., zach., płd. i świąteczne ogrodowe", "usunięte", "inwestor nie chce gniazd na elewacji; zastępują je słupki"),
        ("WE", "SL1", "słupek przy drewutni", f"nowy {xy(G.SLUPKI['SL1']['xy'])}: 2 gniazda; zasila też stację robota ROB {xy(next(p for k, p, d in G.EPTS if k == 'ROB'))} (rev. F: w rabacie)", "RG-Q09 (było: ROB)"),
        ("WE", "SL2", "słupek przy placu zabaw", f"nowy {xy(G.SLUPKI['SL2']['xy'])} (rev. F: (3,90; −31,35)): 2 gniazda + zasilacz 24 V IP67", "rev. G: przed żywopłotem; RG-Q14 (było: GZ04); rev. L: LZ-SL2 20 W na żyle łączonej RG-Q12"),
        ("WE", "SL3", "słupek przy grillu", f"nowy {xy(G.SLUPKI['SL3']['xy'])}: 2 gniazda + zasilacz 24 V IP67", "RG-Q14 (było: GZ03); rev. L: LZ-SL3 20 W na żyle łączonej RG-Q12"),
        ("WE", "JAC", "zasilanie jacuzzi", f"(9,00; −24,00) → gniazdo 16 A w słupku SL3, {f1(Point(G.SLUPKI['SL3']['xy']).distance(G.TUB) / 1000, 2)} m od brzegu",
         "kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); gniazdo przez osobny wyłącznik 16 A i RCD 30 mA"),
        ("WE", "SL4", "słupek przy szklarni", f"nowy {xy(G.SLUPKI['SL4']['xy'])}: 2 gniazda, zasilanie i lampa szklarni", f"RG-Q14; kabel ok. {f1(kp, 0)} m — przekrój 4 mm² (spadek napięcia); rev. L: lampa na żyle łączonej RG-Q12"),
        ("WE", "W19", "pergola", f"{xy((6610, -13630))} → {xy(G.W19)}, h 2,50: L1 silniki dachu, LED; L2 rolety ZIP; L3 promiennik 2 kW", "RG-Q07 B16 3P wystarcza; rev. M: czujnik wiatru i deszczu w komplecie z pergolą (P-304)"),
        ("WE", "głośniki", "1 głośnik w belce pergoli", "kabel C230 ze wzmacniacza w 1.14 przez przepust przy W19", "rev. N: decyzja inwestora 28.12.2026 (P-311), bez głośników AU04 i AU05 na elewacji"),
        ("WE", "EL", "kinkiety elewacji 6 szt.", "→ 4 małe kinkiety w dół: " + ", ".join(f"{l['id']} {xy(l['xy'])}" for l in O.PTS if l["grp"] in ("EL", "ELW")) + "; EL3 h 2,00, pozostałe h 2,15; EL2 usunięty",
         "rev. F (uwaga inwestora); klimatyzacja AC-W2, AC-W3 i AC-W17 stoi dalej na południe (P-322), EL5 oświetla lamele; przepusty kabli przed ociepleniem; rev. I: EL1 o 0,31 m na zach. od osi ściany nośnej SW18 (KT-10); rev. L: 230 V z RG-Q12"),
        ("WE", "LB", "LED nad bramą garażową (nowy)", "profil 5,5 m w nadprożu, 24 V, zasilacz w garażu", "RG-Q42; rev. L: RG/IO1.DO15"),
        ("WE", "LW", "LED we wnęce wejściowej (nowy)", "profil 5,3 m w podsufitce +2,30, 12 cm od lameli, 24 V, zasilacz w garażu", "RG-Q42; rev. L: RG/IO1.DO16"),
        ("WE", "OG1", "słupki 6 szt.", "→ 2 niskie słupki h 0,60 przy dojściu + 1 punkt OG4.4 w płycie na końcu chodnika", "żadnych słupków na trawniku; RG-Q42"),
        ("WE", "OG6", "oświetlenie chodnika przy garażu", "3 punkty w płytach (OG4.1–3) → 3 grzybki h 0,50 w rabacie zach.: " + ", ".join(xy(p) for p in G.OG6_XY), "rev. F (uwaga inwestora); RG-Q42, kabel w rabacie x −3,90"),
        ("WE", "OG2, OG5", "oprawy rabat 8 szt.", "bez opraw; puste rury z pilotem do 9 miejsc: " + ", ".join(f"{i} {xy(p)}" for i, p, _, _ in O.REZERWA), "rev. L: decyzja inwestora 28.12.2026 (P-286)"),
        ("WE", "OG3", "reflektory drzew 6 szt.", "→ 8 reflektorów na szpilkach 24 V: 3 brzozy, 2 graby przy tarasie, 2 graby przy furtce, świdośliwa na dziedzińcu", "rev. G: −1 (grab F3 ciemny); rev. K: OG3.9 usunięty razem z drzewem przed oknem 1.04; rev. L: ogród 24 V z zasilaczy w SL2 i SL3 (DO05), front 230 V kablem K23-F (DO18)"),
        ("WE", "K-F", "kabel opraw frontu", "wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; pod dojściem do wyspy (K-F2) w rurze osłonowej", "rev. K: odcinek K-F3 usunięty"),
        ("WE", "SZK", "lampa szklarni (nowa)", "oprawa liniowa IP65 230 V 1,2 m ze słupka SL4", "rev. L: włączana razem z drzewami"),
        ("WE", "sterowanie", f"{len(O.GROUPS)} grup, 7 scen", "rev. L: przekaźniki RG/IO1: " + ", ".join(f"{k} {v[1]}" for k, v in O.WYJ.items()), "decyzja inwestora 28.12.2026 (P-286): bez ściemniania i bez modułów PWM; pary styków w jednym obwodzie"),
        ("WE", "DZ-P, DZ-S", "pompa, sonda poziomu, pływak", f"(−4,00; −16,00) → {xy(G.ZD_C)}", f"kable C316, C317: 21 → ok. {f1(kp + 4, 0)} m, pompa 3×4 mm²"),
        ("WE", "NAW", "elektrozawory 24 V AC", f"(−3,00; −19,00) → {xy(G.NAW)}", f"kabel C318: 23 → ok. {f1(kp + 3, 0)} m, 12 żył (7 zaworów, wspólna, 4 wolne)"),
        ("WE", "GRUNT", "czujnik wilgotności", f"(−3,00; −21,00) → {xy(next(p for k, p, d in G.EPTS if k == 'GRUNT'))}", "środek trawnika głównego, wzdłuż trasy kabli"),
        ("WE", "BW, FT, ZK/FO, SZ", "brama, furtka, złącza, sonda szamba", "położenia wg E6-06 / CSV (bez zmian od rev. C)", "w rev2 położenia robocze")]
    fa, fv, fh = G.fill_volume()
    reg += [
        ("WK", "teren ogrodu", "rzędne PZT", f"ogród nawieziony do P153,88–153,95 (ok. {f1(fv, 0)} m³ nasypu + {f1(fh, 0)} m³ ziemi urodzajnej)",
         "PB: „bez zmian rzędnych terenu na granicy” — uzgodnić z projektantem PB; woda nie może spływać na działki sąsiednie (art. 234 Prawa wodnego)"),
        ("WK", "cokół budynku", "izolacja przeciwwodna i XPS", "do min. +0,30 ponad nowy teren", "teren przy ścianach podniesiony o ok. 0,37 m względem PB"),
        ("WK", "podmurówka oporowa", "ogrodzenie zach., płd., wsch. (ok. 107 m)", "prefabrykaty L h ok. 1,15; 0,5–0,6 m nad terenem sąsiada; stopa 0,70 m w głąb działki, wierzch ≥ 0,95 m pod terenem", "sprawdzenie konstruktora; rev. G: nad stopą rośnie żywopłot (korzeń płytki)"),
        ("WK", f"pergola {f1((G.PERGOLA.bounds[2] - G.PERGOLA.bounds[0]) / 1000, 2)} × {f1((G.PERGOLA.bounds[3] - G.PERGOLA.bounds[1]) / 1000, 2)}", "belka na ścianie kuchni i jadalni nad nadprożami +2,30, naroże salonu, 4 słupy", "konsole termoizolacyjne; stopy 40 × 40 × 90", "w rev. C było 8,05 m; nośność, mostki termiczne, obciążenie śniegiem"),
        ("WK", "pole pod jacuzzi", "płyta C20/25 12 cm pod wspornikami", "obciążenie ≈ 4 kN/m²", "sprawdzenie konstruktora"),
        ("WK", "nadproże bramy i podsufitka wnęki", "bruzda na profil LED 3 × 3 cm + przepust kabla", "przed tynkowaniem", "bez osłabienia nadproża: bruzda tylko w ociepleniu"),
        ("WK", "szpaler winorośli", "3 słupki 60 × 40 × 3 (rev. H–J)", "usunięty", "rev. K: bez winorośli, decyzja inwestora 26.12.2026 (P-224)"),
        ("WK", "ZG, szklarnia", "posadowienie", "ZG 6,25 m przy granicy na wkrętach gruntowych (0,65 m od przyłącza wody): domek gospodarczy 2,05, drewutnia 2,20, wiata śmietnika 2,00; szklarnia na cokole, 1,0 m od ZD", "rev. F: nowy podział długości"),
        ("WK", "huśtawka i wieża", "zestaw ogrodowy na kotwach", "podpory ≥ 4,0 m od sondy SG1; belka h 2,10", "kotwy wg producenta, po wykonaniu sond i nasypu")]
    # --- rev. I (2026-12-18): obrys budynku wg PW K, oświetlenie, przepusty (KT-04…KT-13) — dopisane na końcu, numery rev. H bez zmian
    from shapely.geometry import Polygon as _P
    dpb = _P(G.BLD_PB_PTS).hausdorff_distance(G.BLD)
    zr = {r["kabel"]: r for r in O.zasilanie_230v()}
    reg += [
        ("WK", "obrys budynku", "lico elewacji w modelu ogrodu", f"PB A01 → model domu wg PW K K-2: rdzeń 24 cm + EPS 20 / 25 cm + {f1(G.TYNK_ZEWN / 10, 0)} cm warstwy wykończeniowej (PB SZ1/SZ2); różnica do {f1(dpb, 0)} mm",
         "decyzja inwestora 2026-12-18: wymiary budynku wg projektu konstrukcyjnego (podstawa dla wykonawcy); tarasy, chodnik, podest, pergola, grill, skrzynia, rury spustowe i punkty na elewacji przeliczone od nowego lica"),
        ("WE", "RG/IO1", "wyjścia oświetlenia ogrodu (rev. L zamiast RG/PWM1–PWM3)", "DO05, DO06, DO13–DO20; moduły PWM i wzmacniacze usunięte", "P-286; rezerwa wyjść ≥ 20 % (P-285)"),
        ("WE", "zasilacze LB i LW", "zasilacze 24 V w garażu (rev. L zamiast ZAS-G1)", "; ".join(f"{z['zasilacz']} {z['Pn']} W: {z['miejsce']}" for z in O.zasilacze() if z["zasilacz"] in ("LZ-LB", "LZ-LW")),
         "obciążenie ≤ 80 %, obudowa natynkowa, dostęp z garażu"),
        ("WE", "kable 230 V", "zasilanie opraw z RG (rev. L zamiast kabli 24 V)", "; ".join(f"{r['kabel']} {r['przewod']} ok. {f1(r['L'], 0)} m" for r in zr.values() if r["kabel"].startswith("K23")),
         f"spadek napięcia ≤ {f1(max(r['du'] for r in zr.values()), 2)} % ({f1(O.DU_MAX, 0)} % dopuszczalne); w jednym kablu tylko jeden obwód oświetlenia; RCD 30 mA"),
        ("WE", "KL-T", "klawisz scen na tarasie (nowy)", f"{xy(O.KLAWISZ['xy'])} h {f1(O.KLAWISZ['h'] / 1000, 2)}: Kolacja, Ogród, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta)",
         f"{O.KLAWISZ['wejscia']} — L1: bez LAN i bez HA, wejścia i wyjścia w tym samym module"),
        ("WE", "przepusty elewacji", "GN-W1, GN-W2, GN-K2, EL1, K-Z, K-SL3", f"GN-W1/W2 y −3,90 → {f1(G.GN[0][1][1] / 1000, 2)} (poza trzpieniami T-0.3, T-0.4); GN-K2 bez zmian, przepust przez SZ5 na y −17,25, kabel w ociepleniu; EL1 0,31 m od osi SW18; K-Z y −7,00 → −6,50, K-SL3 przez ten sam przepust (było: naroże SZ9/SZ19 w 1.14)",
         "KT-10: przepust w polu jednej ściany, poza trzpieniami i stykami ścian; wszystkie przepusty przed ociepleniem, uszczelnione (WK-E6-44)"),
        ("WE", "LZ-SL2, LZ-SL3, LZ-PG", "zasilacze lokalne LED ogrodu", "; ".join(f"{z['zasilacz']} ({z['miejsce']}) IP67 {z['Pn']} W, {f1(z['W'], 0)} W" for z in O.zasilacze() if z["zasilacz"] not in ("LZ-LB", "LZ-LW")),
         "rev. L: bez wzmacniaczy PWM i bez Cat.6; obciążenie ≤ 60 %. Prąd rozruchu zasilaczy ≤ zdolność styku przekaźnika — do sprawdzenia WE"),
        ("WE", "FT/VD", "stacja furtki", "słupek z zamkiem i LIST → wideodomofon IP SIP PoE z klawiaturą kodową (P-233), kabel C309 bez zmian", "rev. K: domownik otwiera kodem lub telefonem, gościom otwiera się z panelu HA1 albo telefonu"),
        ("WS", "S3 + S4", "linie kroplujące", "trzy sieci (wilgociolubne, sucholubne, drzewa) → jeden zamknięty ruszt w każdej rabacie, S3 od wschodu, S4 od zachodu", "rev. P (P-314): dawne S4 i S5 zniesione; rośliny sucholubne na kroplownikach wpinanych przez 2 sezony"),
        ("WE", "PIR09", "czujka światła wejścia (nowa)", f"{xy(O.CZUJKA['xy'])} h 2,40, SATEL OPAL Plus, kabel C500", "rev. M (P-301): po 22:30 światło wejścia na ruch; sygnał przez SATEL do RG/IO1.DI15"),
        ("WS", "ST", "studnia wiercona (nowa)", f"{xy(G.ST)}, do 30 m, co najmniej 1,5 m³/h (założenia)", "rev. N (P-308): uzupełnia zbiornik i zasila kran ZO3; miejsce, głębokość i jakość wody ustala hydrogeolog"),
        ("WE", "ST-P", "pompa w studni (nowa)", f"RG-Q43, kabel C501 YKY 3×4 ok. {f1(kp + 4 + L_(G.CABLES['K-ST']), 0)} m", "rev. N (P-308): zezwolenie RG/IO1.DO12, start i stop ze sterownika ciśnieniowego w NAW"),
        ("WS", "S1–S6", "układ rur i zraszacze", "32 → 46 zraszaczy, łuki tylko 90, 180 i 270°, zasięgi poza nawierzchnią, domem i placem zabaw; pętle trawnika S1, S2, S5", "rev. P (P-314): uwagi inwestora 28.12.2026; każda sekcja do 1,5 m³/h; trzy przejścia pod dojściem i chodnikiem w rurach Ø 50, nic pod podjazdem; arkusze E6-05 i E6-13"),
    ]
    return [(r[0], f"{r[0]}-E6-{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]


G.SITE_JAC = src.SITE["JAC"]

VIZ = [  # nr widoku, opis pod obrazem
    ("01", "Działka od południowego wschodu. Dwa pasy zieleni i L żywopłotu zamykają ogród, a środek zostaje wolnym trawnikiem."),
    ("02", "Oczy 1,60 m, 1 m za szybą, skrzydło drzwi otwarte. W osi salonu grupa 'Limelight' ze wstęgą szałwii, po prawej brzozy."),
    ("03", "Spod pergoli, znad kanapy. Plac zabaw i rabata południowa są w jednym kadrze."),
    ("04", "Siedząc w jacuzzi, oczy 1,16 m. Po prawej poszerzona rabata z hortensjami i początek żywopłotu."),
    ("05", "Białe pnie na tle żywopłotu, pod nimi sesleria, preriowiec i szałwia."),
    ("06", "Ten sam kadr po latach: grys zamiast kory, misa ogniowa, dwie ławy i fotele. Nasadzenia bez zmian."),
    ("07", "Od lewej: koniec rabaty wschodniej, borówki, szklarnia, skrzynie warzywne, kompostownik, skrzynia na truskawki."),
    ("08", "Tuż za furtką, oczy 1,66 m. Lustrzane grupy 'Strong Annabelle', świdośliwa 'Obelisk' na tle garażu, po lewej wolny trawnik przed gabinetem."),
    ("09", "Zima: żywopłot i kosodrzewiny trzymają formę, hortensje i miskant zostają nieścięte do lutego."),
    ("10", "Scena Kolacja. Moc, kierunek i ściemnienie opraw z arkusza E6-06; jasność całego zdjęcia dobrana na oko."),
]
YEARS = {"09": (("01", "pierwsza zima"), ("05", "po 5 latach"), ("20", "po 20 latach"))}
DEF_Y = (("00", "po realizacji (pierwsze lato)"), ("05", "po 5 latach"), ("20", "po 20 latach"))


def monthly():
    """Kalendarz kwitnienia z e6_ros.INFO: (roślina, {miesiąc: kolor})."""
    return [(G.PLANTS[c][1], v[4]) for c, v in RO.INFO.items() if v[4]]


def audit(s):
    """Krytyczna ocena własnego projektu: (kryterium, ocena, uzasadnienie i słabe strony)."""
    ev = G.evergreen_share()
    pv = SUN.play_view(10)
    return [
        ("Spójność stylistyczna", "dobra", "Te same trzy piętra i kilka gatunków wraca w każdej części. Słabiej: rabata przed oknem kuchni (zioła, lawenda, lilak na pniu) jest osobnym mikroświatem."),
        ("Proporcje roślin", "dobra", "Grupy po 3, dywan 0,4–0,6 m, tło 2,1 m. Przez pierwsze 3–4 lata żywopłot ma dopiero 1,1–1,8 m, więc hortensje chwilowo będą od niego wyższe."),
        ("Powtarzalność", "dobra", "'Strong Annabelle', kosodrzewina i sesleria wracają w każdej części ogrodu. Rabaty 1,5 m są jednak wąskie: z góry nadal czyta się w nich rytm wzdłuż ogrodzenia, choć złożony z grup."),
        ("Prywatność", "częściowa", f"Z parteru od południa pełna po 3–4 latach. Z piętra przyszłego domu widać taras i salon (linia wzroku 2,6–3,3 m nad ogrodem). Od zachodu graby zasłaniają jacuzzi w {f1(SUN.privacy_west(5) * 100, 0)} % po 5 i {f1(SUN.privacy_west(10) * 100, 0)} % po 10 latach. Strona wschodnia i warzywnik pozostają otwarte."),
        ("Funkcjonalność", "dobra", f"Wszystkie kontrole przejść spełnione. Trawnik {f1(G.surfaces()[3].area / 1e6, 0)} m². Z salonu widać kompostownik obok skrzyni na truskawki — jeśli przeszkadza, wystarczy pełna ścianka od północy."),
        ("Bezpieczeństwo dzieci", "dobra", f"Bez roślin silnie trujących dla ludzi (cis odrzucony). Bez winorośli, bo owoce są trujące dla psów. Z każdego sprawdzonego miejsca widać co najmniej {f1(min(v for _, v in pv) * 100, 0)} % placu. Miskant ma ostre brzegi liści, ale rośnie poza placem."),
        ("Atrakcyjność zimą", "dobra", f"Zimozielone {f1(ev[0] * 100, 0)} % rabat ozdobnych (w rev. F ok. 2,5 %). Front zimą jest skromniejszy: kosodrzewiny, suche kwiatostany i światło wnęki."),
        ("Łatwość pielęgnacji", "średnia", f"Szacunkowo {sum(h for _, h in K.HOURS)} godzin w roku od 3. roku, najwięcej przy warzywniku i odchwaszczaniu."),
        ("Klimat i grunt", "dobra", "Wszystkie rośliny mają strefę 5 lub niższą, Białystok to 6a. Nasyp daje roślinom ok. 1,4–1,8 m nad wysoką wodą gruntową."),
        ("Zgodność z dokumentacją budynku", "dobra", "Bryła, rzędne i okna wg PB. Otwarta pozostaje zgoda projektanta PB na rzędne przy granicy."),
        ("Kolizje instalacyjne", "dobra", f"{len(s['k12'])} sprawdzonych par, żadna nie wymaga przeniesienia. W rev. K zmienione: bez kabla K-F3, linie S3 i S6."),
        ("Dojrzały ogród (20 lat)", "dobra", "Korony brzóz wychodzą ok. 0,9 m poza granicę i skracają słońce na placu do ok. 6 h. Korona grabu przy furtce sięgnie ok. 0,5 m nad brzeg podjazdu, poza torem auta. Preriowiec częściowo ustąpi seslerii."),
    ]


UNCERTAIN = [
    ("Wzrost drzew po 5, 10 i 20 latach", "ocena na podstawie wymiarów katalogowych; żadne źródło nie podaje wprost wielkości tych odmian w danym wieku", "szkółka przy zakupie"),
    ("Poziom i chemia wody gruntowej, odczyn ziemi nawożonej", "przyjęto 1,0–1,4 m p.p.t. wg dokumentacji; pH nasypu nieznane", "badanie gleby przed zamówieniem roślin"),
    ("Rzędne przy granicach (+0,4–0,6 m)", "decyzja o nawiezieniu ogrodu jest, zgody projektanta PB jeszcze nie", "projektant PB"),
    ("Słońce i cień", "liczone bez chmur i zabudowy sąsiadów; korony jako nieprzezroczyste bryły; oś domu może być odchylona od północy do ok. 8° (PB A03)", "obserwacja w pierwszym sezonie"),
    ("Przyszła zabudowa od południa i jej okna", "nieznana; policzono dom 4–12 m za granicą", "gdy pojawi się projekt sąsiada"),
    ("Równomierność podlewania", "symulacja bez wiatru; wartości katalogowe dysz", "próba kubeczkowa po montażu"),
    ("Studnia: głębokość, wydajność, żelazo i twardość wody", "założono do 30 m i 1,5 m³/h; żelazo zatyka kroplowniki i brudzi elewację", "hydrogeolog, próba wydajności i badanie wody przed zakupem filtrów"),
    ("Nośność i fundamenty pergoli, pola jacuzzi, podmurówki", "nie liczone w tym projekcie", "konstruktor"),
    ("Koszty i czas pielęgnacji", "wartości szacunkowe, bez ofert", "oferty szkółki i wykonawców"),
    ("Zasady odbioru odpadów i wymagania dla paleniska", "nie potwierdzone lokalnie", "urząd miasta przed realizacją"),
    ("Wizualizacje", "geometria, położenia i rozmiary roślin z modelu; liście, kwiaty, materiały i tło za ogrodzeniem są umowne", "—"),
]
SOURCES = [("Klimat Białegostoku 1991–2020", "https://www.climatsetvoyages.com/climat/pologne/bialystok"),
           ("Ebben: brzoza 'Doorenbos'", "https://www.ebben.nl/pl/treeebb/beudoore-betula-utilis-doorenbos/pdf"),
           ("ZSzP: brzoza 'Doorenbos'", "https://e-katalogroslin.pl/pdf/872,brzoza-pozyteczna-doorenbos_betula-utilis-doorenbos"),
           ("Ebben: grab 'Frans Fontaine'", "https://www.ebben.nl/pl/treeebb/cabffont-carpinus-betulus-frans-fontaine/pdf"),
           ("Ebben: cis 'Hillii'", "https://www.ebben.nl/pl/treeebb/tamhilli-taxus-x-media-hillii/pdf"),
           ("ZSzP: cis 'Hicksii'", "https://e-katalogroslin.pl/pdf/7080,cis-posredni-hicksii_taxus-media-hicksii"),
           ("GIS: cis jako roślina trująca", "https://www.gov.pl/web/psse-szczecin/te-rosliny-omijaj-z-daleka-sa-trujace-latozsanepidem"),
           ("Murator: świerk na żywopłot", "https://muratordom.pl/ogrod/rosliny/swierk-pospolity-jak-szybko-i-jak-wysoko-rosnie-czy-nadaje-sie-na-zywoplot-aa-PW6j-D7qQ-frqE.html"),
           ("BfR: żywotnik", "https://www.bfr.bund.de/en/risk-communication/dialog-formats/bfr-poisonous-plants-garden/arbor-vitae/"),
           ("ZSzP: choina kanadyjska", "https://e-katalogroslin.pl/pdf/7316,choina-kanadyjska_tsuga-canadensis"),
           ("ZSzP: sesleria jesienna", "https://e-katalogroslin.pl/pdf/6725,sesleria-jesienna_sesleria-autumnalis"),
           ("ZSzP: 'Mops'", "https://e-katalogroslin.pl/pdf/4698,sosna-kosodrzewina-mops_pinus-mugo-mops"),
           ("ZSzP: 'Pumilio'", "https://e-katalogroslin.pl/pdf/4716,sosna-kosodrzewina-odm-pumilio_pinus-mugo-var-pumilio"),
           ("RHS: Sporobolus heterolepis", "https://www.rhs.org.uk/plants/108702/sporobolus-heterolepis/details"),
           ("UGA: borówki w ogrodzie", "https://fieldreport.caes.uga.edu/publications/C946/home-garden-blueberries/")]
MN = "I II III IV V VI VII VIII IX X XI XII".split()


def images():
    """Kopie wizualizacji do Podglad/wizualizacje i mniejsze wersje do opisu."""
    import shutil
    d, small = OUT / "Podglad" / "wizualizacje", src.OUT / "doc_img"
    d.mkdir(parents=True, exist_ok=True)
    small.mkdir(parents=True, exist_ok=True)
    out = {}
    for f in sorted((src.OUT / "viz").glob("V*.jpg")):
        dst = d / f"E6_{f.name}"
        if not (dst.exists() and dst.read_bytes() == f.read_bytes()):      # bez nadpisywania plików otwartych w podglądzie
            for k in range(8):                                             # plik może być otwarty w przeglądarce zdjęć
                try:
                    shutil.copy(f, dst)
                    break
                except OSError:
                    time.sleep(3)
            else:
                print("ZABLOKOWANY, nie zaktualizowano:", dst.name)
        im = Image.open(f)
        big = (f.stem.endswith("_10") and f.stem != "V06_10") or f.stem == "V06_20" or f.stem[:3] in ("V21", "V22", "V23", "V24")
        im.thumbnail((1600, 1600) if big else (900, 900))
        im.save(small / f.name, quality=86)
        out[f.stem] = f"doc_img/{f.name}"
    return out


def write_csv(s, hs, secs, reg, pl, cnt, q, co):
    def wcsv(name, head, rows):
        with open(OUT / "CSV" / name, "w", encoding="utf-8-sig", newline="") as fh_:
            w = csv.writer(fh_, delimiter=";")
            w.writerow(head)
            w.writerows(rows)
    hs_ = lambda c, y: " × ".join(f1(v) for v in RO.size(c, y))
    bloom = lambda c: ", ".join(MN[m - 1] for m in sorted(RO.INFO[c][4], key=lambda m: (m - 3) % 12)) or "—"
    wcsv("E6_rosliny.csv", ["Kod", "Łacina", "Nazwa polska", "Warstwa", "Szt.", "w tym donice", "Rozstaw [m]", "Sadzonka", "H × S po 5 latach [m]", "H × S po 10 latach [m]", "H × S po 20 latach [m]", "Gleba", "Woda", "Sekcja", "Woda gruntowa",
                            "Mróz (USDA)", "Toksyczność", "Kwitnienie / ozdoba", "Pielęgnacja", "Uwagi"],
         [[c, sp[0], sp[1], sp[2], cnt.get(c, 0) + G.POT_PLANTS.get(c, 0), G.POT_PLANTS.get(c, 0), f1(sp[6], 2), sp[3], hs_(c, 5), hs_(c, 10), hs_(c, 20), RO.INFO[c][0], RO.INFO[c][1], RO.INFO[c][2], sp[7], sp[8], RO.INFO[c][3], bloom(c),
           RO.INFO[c][5], sp[9]] for c, sp in G.PLANTS.items()])
    ib = iter(G.BLUE_VAR)
    ids = {tuple(p): t for c, p, t in G.TREES}
    rows = []
    sy = G.STRAW.bounds[3]
    for k, (c, p, b) in enumerate(pl, 1):
        v = next(ib) if c == "O1" else (G.STRAW_VAR[min(2, int((sy - p[1]) // 1000))] if c == "O3" else "")
        bed = b if b != "drzewa" else next((qq for qq, g in G.BEDS.items() if g.contains(Point(p))), "")
        rows.append((k, c, ids.get(tuple(p), v), G.PLANTS[c][1], G.BED_NAMES.get(bed, "żywopłot" if bed == "ZYW" else bed), f1(p[0] / 1000, 2), f1(p[1] / 1000, 2)))
    wcsv("E6_nasadzenia.csv", ["Lp.", "Kod", "Nr / odmiana", "Roślina", "Rabata", "x [m]", "y [m]"], rows)
    wcsv("E6_front_ocena.csv", ["Roślina", "Gdzie", "Szt. na froncie", "Słońce V–VIII", "Słońce 21 IX", "Wynik", "Warunek"], FR.assess())
    wcsv("E6_elementy.csv", ["Nr", "Element", "Wymiary", "Materiał / uwagi"], [(n, t, d, m) for n, t, d, m, _ in G.ELEMENTS])
    wcsv("E6_nawadnianie.csv", ["Sekcja", "Zakres", "Rodzaj", "Powierzchnia", "Przepływ [m³/h]", "Ciśnienie [bar]", "Czas [min]", "Kiedy", "m³ na dobę (szczyt)"],
         [(r["sec"], r["name"], r["kind"], r["area"], f1(r["q"], 2), f1(r["need"], 1), f1(r["minutes"], 0), r["every"], f1(r["day"], 2)) for r in secs])
    wcsv("E6_zraszacze.csv", ["Nr", "Sekcja", "x [m]", "y [m]", "Dysza", "Łuk [°]", "Kierunek środka łuku [°, 0 = wschód]", "Zasięg [m]", "Przepływ [m³/h]"],
         [(h["id"], h["sec"], f1(h["xy"][0] / 1000, 2), f1(h["xy"][1] / 1000, 2), h["model"], h["arc"], h["face"] % 360, f1(h["R"]), f1(h["q"], 3)) for h in hs])
    wcsv("E6_oswietlenie.csv", ["ID", "Grupa", "Rodzaj", "x [m]", "y [m]", "h [m]", "lm", "W", "Wiązka [°]", "Azymut [°]", "Elewacja [°]", "IP", "Zasilanie", "Uwagi"],
         [[l["id"], l["grp"], l["kind"], f1(l["xy"][0] / 1000, 2), f1(l["xy"][1] / 1000, 2), f1(l["h"] / 1000, 2), l["lm"], l["W"], f1(l["beam"], 0) if l["beam"] else "", f1(l["az"] % 360, 0) if l["az"] is not None else "",
           f1(l["el"], 0) if l["el"] is not None else "", l["ip"], l["circ"], l["note"]] for l in O.PTS] +
         [[lid, "LED", d, "", "", f1(h / 1000, 2), f"{lmm} lm/m", f"{f1(wm)} W/m", "", "", "", "IP65", c, ""] for lid, sg, h, lmm, wm, d, c in O.LINES])
    wcsv("E6_gniazda_krany.csv", ["ID", "Rodzaj", "x [m]", "y [m]", "Opis"],
         [[k, "gniazdo na elewacji", f1(p[0] / 1000, 2), f1(p[1] / 1000, 2), d] for k, p, d in G.GN] +
         [[k, "słupek", f1(v["xy"][0] / 1000, 2), f1(v["xy"][1] / 1000, 2), f"{v['name']}: {v['sock']}" + (f"; kran {v['tap']} ({v['water']})" if v["tap"] else "")] for k, v in G.SLUPKI.items()])
    wcsv("E6_rejestr_zmian.csv", ["Rejestr", "Nr", "ID", "Element", "Zmiana", "Uzasadnienie"], reg)
    wcsv("E6_zmiany_K_L.csv", ["Co", "Rev. K", "Rev. L", "Dlaczego", "Arkusz"], K.CHANGES)
    rows, A, pbc, _ = s["pbc"]
    wcsv("E6_bilans.csv", ["Pozycja", "m²", "%", "Biologicznie czynna"], [(k, f1(a), f1(a / A * 100), t) for k, a, t in rows])
    wcsv("E6_materialy.csv", ["Materiał", "Gdzie", "Ilość"], K.MATERIALS(q))
    wcsv("E6_kosztorys.csv", ["Pozycja", "Ilość", "tys. zł brutto (szacunek)", "Wobec rev. G"], [(a, b, f1(c), d) for a, b, c, d in co])
    wcsv("E6_harmonogram.csv", ["Nr", "Kiedy", "Prace", "Warunek"], K.SCHEDULE)
    wcsv("E6_pielegnacja.csv", ["Kiedy", "Prace"], K.CARE)


def viz_pages(I):
    import e6_names as EN
    H = ["<h2 style='page-break-before:always'>1. Wizualizacje</h2><p>Obrazy powstały z modelu projektu: dom wg PB, każda roślina stoi tam, gdzie na planie E6-02, w rozmiarze przewidywanym dla danego roku. Duże zdjęcie pokazuje ogród po 10 latach. Tło za ogrodzeniem jest umowne.</p>"]
    cell = lambda k, t, w: f"<td style='width:{w}%'><img src='{I[k]}' style='width:100%'><span class='cap'>{t}</span></td>" if k in I else ""
    for k, (v, cap) in enumerate(VIZ):
        brk = "style='page-break-before:always'" if k else ""
        if v == "06":
            H.append(f"<div class='viz' {brk}><h3>Widok 6. {EN.VIEWS[v]} — po 20 latach</h3><img src='{I['V06_20']}' style='width:168mm'><p class='cap'>{cap}</p><table class='plain strip'><tr>{cell('V06_10', 'palenisko już po 10 latach', 33.3)}"
                     f"{cell('V05_10', 'dla porównania: plac zabaw po 10 latach', 33.3)}{cell('V05_20', 'plac zabaw, gdyby został do 20 lat', 33.3)}</tr></table></div>")
            continue
        strip = "".join(cell(f"V{v}_{y}", t, 33.3) for y, t in YEARS.get(v, DEF_Y))
        H.append(f"<div class='viz' {brk}><h3>Widok {int(v)}. {EN.VIEWS[v]} — po 10 latach</h3><img src='{I[f'V{v}_10']}' style='width:{'168mm' if k else '156mm'}'><p class='cap'>{cap}</p><table class='plain strip'><tr>{strip}</tr></table></div>")
    fn = {"21": "od furtki", "22": "z ulicy", "23": "z okna gabinetu 1.04", "24": "z dojścia, przy wyjściu z domu"}
    H.append("<div style='page-break-before:always'><h3>Front z czterech punktów, po 10 latach</h3><table class='plain grid'>" +
             "".join("<tr>" + "".join(f"<td><img src='{I[f'V{v}_10']}'><span class='cap'>{fn[v]}</span></td>" for v in p) + "</tr>" for p in (("21", "22"), ("23", "24"))) + "</table></div>")
    H.append("<div class='viz' style='page-break-before:always'><h3>Widoki dodatkowe</h3><table class='plain strip'><tr>" + cell("V11_10", "Front z lotu ptaka, po 10 latach", 50) + cell("V13_10", "Wieczorem z gaju na dom, scena Kolacja, po 10 latach", 50) + "</tr></table>"
             "<table class='plain strip'><tr>" + "".join(cell(f"V11_{y}", "Front " + t, 33.3) for y, t in DEF_Y) + "</tr></table></div>")
    return H


def main():
    s = G.summary()
    hs = N.build()
    secs, ev, wat = N.sections(hs)
    qa = {}
    for num, *_ in SHEETS:
        f = src.OUT / f"{num}.dxf"
        t, tt, ts, tl = QA.check(f)
        qa[num] = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(f)))
    reg = register()
    pl = G.plantings()
    cnt = Counter(p[0] for p in pl)
    q, co = K.qty(), K.cost()
    write_csv(s, hs, secs, reg, pl, cnt, q, co)
    pod = OUT / "Podglad"
    for num, name, _ in SHEETS:
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=90).save(str(pod / f"{name}.png"))
    I = images()

    rows, A, pbc, _ = s["pbc"]
    pr, pp = s["probes"]
    R = s["rain"]
    d, days, mins = N.water_day(secs)
    gl, gp = O.glare(), O.group_power()
    evg, evs, bt = G.evergreen_share()
    zmb = max(r[3] for r in SUN.privacy_south(10) if r[1] == "piętro")
    lawn = G.surfaces()[3].area / 1e6
    hs_ = lambda c, y: " × ".join(f1(v) for v in RO.size(c, y))
    tc_ = sum(c for _, _, c, _ in co)
    h2 = lambda t, brk=False: f"<h2{' style=page-break-before:always' if brk else ''}>{t}</h2>"
    H = [STYLE]
    H.append(f"<h1>Bagnówka — ogród, E6 rev. {G.REV}</h1><p class='meta'>{G.DATA} • {len(SHEETS)} arkuszy, opis, wizualizacje, 15 zestawień CSV • ogród zaakceptowany przez inwestora 27.12.2026 • podstawa: PB Z01/A01/A03/A07/A08, PW konstrukcji K-1…K-3 (obrys domu), PW IS S-01, PW elektryki rev2, standardy domu</p>")
    H.append(f"<table class='plain'><tr><td style='width:56%'><img src='{I['V01_10']}' style='width:100%'></td><td><h3 style='margin-top:0'>Zmiany rev. L wobec rev. K</h3><ul>" + "".join(f"<li><b>{esc(a)}:</b> {esc(c)}. <span class='cap'>{esc(d)}</span></li>" for a, b, c, d, _ in K.CHANGES) + "</ul></td></tr></table>")
    H.append(T(["Liczba", "Wartość"], [["zieleń zimozielona w rabatach ozdobnych", f"{f1(evg * 100, 0)} % (z częściowo zimozieloną {f1(evs * 100, 0)} %)"], ["powierzchnia biologicznie czynna (wymagane ≥ 40 %)", f"{f1(pbc / A * 100)} %"],
                                      ["trawnik", f"{f1(lawn, 0)} m²"], ["drzewa / wszystkie sadzonki", f"{len(G.TREES)} / {sum(q['plants'].values())}"], ["koszt ogrodu w tle (szacunek)", f"{f1(tc_, 0)} tys. zł"],
                                      ["największy spadek napięcia oświetlenia", f"{f1(max(r['du'] for r in O.zasilanie_230v() + O.zasilacze()), 2)} %"]]))
    H.append("<h3>Co warto wiedzieć</h3><ul>"
             f"<li><b>Żywopłot nie zasłoni widoku z piętra</b> przyszłego domu od południa. Do tego musiałby mieć ok. {f1(zmb + .1)} m. Można go kiedyś podnieść, kosztem cienia na rabacie.</li>"
             "<li><b>Szósty grab</b> przy tarasie zamyka skośny widok sąsiada na jacuzzi; zostaje decyzją inwestora z 27.12.2026.</li>"
             "<li><b>Podniesienie terenu o 0,4–0,6 m</b> wymaga zgody projektanta PB, a woda nie może spływać na sąsiednie działki.</li></ul>")
    H += viz_pages(I)
    # ---- 2. kompozycja
    H.append(h2("2. Kompozycja i geometria rabat", True) + "<p><b>Zasada: wolny środek, zielone ściany.</b> Ogród składa się z prostokątów, a naturalny charakter dają rośliny, nie falujące brzegi. Krawędzie są proste i załamują się pod kątem 90°, obrzeża ze stali są ukryte w poziomie trawnika.</p>" +
             T(["Rabata", "Głębokość", "Dlaczego"], [
                 ["południowa, przy placu zabaw (1,85 m długości)", "2,2 m", "żywopłot 0,85 + pas serwisowy 0,35 + niskie rośliny"], ["południowa, w osi salonu i jadalni (7,6 m)", "3,0 m", "tylko tu potrzebne są trzy piętra: miskant lub hortensja, szałwia, sesleria; to maksimum ze zlecenia"],
                 ["zachodnia przy narożniku tarasu (4,4 m)", "2,5 m", "osłona jacuzzi od płd.-zach.; ta sama krawędź co w gaju, więc taras i gaj łączy jeden pas zieleni"], ["zachodnia przy garażu i grabach", "1,5 m", "pas trawnika ma tylko 2,4 m"],
                 ["wschodnia, od frontu do warzywnika", "1,5 m", "pas trawnika przy sypialni ma 2,2 m"], ["frontowa", "1,8 m", "ograniczają ją zbiornik szczelny i trawnik"]]) +
             "<p><b>Sesleria</b> rośnie w rabacie południowej, w gaju, w rabacie wschodniej, w obu zachodnich i pod grabami. <b>Śmiałek</b> został tylko na froncie i dziedzińcu. Z traw zostały cztery gatunki, każdy w swojej roli: dywan (sesleria), front (śmiałek), drugie piętro (miskant), akcent w słońcu (preriowiec).</p>")
    # ---- 3. żywopłot
    H.append("<h2>3. Żywopłot i prywatność (E6-09)</h2>" + T(["Gatunek", "Po uformowaniu", "Mróz", "Woda gruntowa", "Światło od północy", "Trujący?", "Tempo i cięcie", "Wynik"], RO.HEDGE_CMP, "s") +
             "<p><b>Wybór: świerk pospolity.</b> Jest rodzimy, nietrujący, mrozoodporny i dobrze znosi wilgotny grunt. Słabe strony: nie odbija ze starego drewna, więc trzeba go ciąć co roku, i w suszę atakują go przędziorki — dlatego ma dwie linie kroplujące (S4).</p>"
             "<p><b>Dostęp.</b> Przed żywopłotem biegnie pas 0,35 m bez roślin. Główne cięcie wypada w drugiej połowie lutego, zaraz po ścięciu traw, kiedy rabata jest pusta. Bok od ogrodzenia (0,25 m od granicy) tnie się z góry, z drabiny, nożycami na wysięgniku.</p>" +
             T(["Co ma być osłonięte", "Widz", "Dom sąsiada od granicy", "Wzrok nad osią żywopłotu", "Żywopłot 2,1 m zasłania?"], [[a, b, f"{c} m", f"{f1(h)} m", "tak" if ok else "nie"] for a, b, c, h, ok in SUN.privacy_south(10) if c == 8]) +
             T(["Jacuzzi od zachodu: zasłonięta część widoku sąsiada", "po posadzeniu", "po 5 latach", "po 10 latach", "po 20 latach"], [
                 ["6 grabów (rev. G)"] + [f"{f1(SUN.privacy_west(y) * 100, 0)} %" for y in RO.YEARS],
                 ["5 grabów (jak w rev. F)"] + [f"{f1(SUN.privacy_west(y, [p for c, p, t in G.TREES if t in ('G1', 'G2', 'G3', 'G4', 'G5')]) * 100, 0)} %" for y in RO.YEARS]]))
    # ---- 4. gaj
    sh_, tg, _ = RB.grove_share()
    H.append("<h2>4. Brzozowy zakątek (E6-10)</h2>" + T(["Roślina", "Orientacyjnie w zleceniu", "W projekcie", "Dlaczego"], [
        ["sesleria jesienna", "50 %", f"{f1(sh_['T6'] * 100, 0)} %", "ściana zachodnia po 10 latach ma tylko 3–5 h pełnego słońca; tam utrzyma się sesleria"], ["preriowiec różnołuskowy", "30 % (ostnica)", f"{f1(sh_['T7'] * 100, 0)} %", "tylko miejsca najsłoneczniejsze po 10 latach"],
        ["szałwia 'Caradonna'", "20 %", f"{f1(sh_['B2'] * 100, 0)} %", "dwie plamy w słonecznym pasie przed placem"]]) +
        "<p><b>Korony.</b> Katalogi podają dla dojrzałej 'Doorenbos' 10–15 m wysokości i 6–10 m szerokości, więc 5 m z rev. F było za mało. Przyjmuję 4,2 m po 10 i 6,2 m po 20 latach. Pnie odsunąłem do 2,2–2,4 m od granic; po 20 latach korony wyjdą za granicę o ok. 0,9 m i trzeba je od tej strony prześwietlać.</p>"
        f"<p><b>Dzieci widać</b> z tarasu, jacuzzi, salonu, kuchni i sypialni: z każdego z tych miejsc co najmniej {f1(min(v for _, v in SUN.play_view(10)) * 100, 0)} % placu. Strefy huśtawki i zjeżdżalni pozostają wolne. Pełne słońce na placu: ok. 10 h po 5 latach, 7 h po 10, 6 h po 20.</p>"
        "<p><b>Palenisko później.</b> Znikają wieża, huśtawka i kora. Zostają brzozy, żywopłot, dywan, oprawy i słupek z gniazdami. Misa stoi 4,0 m od najbliższego pnia i 5,1 m od żywopłotu.</p>")
    # ---- 5. rośliny
    H.append(h2("5. Rośliny", True) + T(["Kod", "Gatunek", "Szt.", "Rozstaw", "Sadzonka", "H × S [m] po 10 / 20 latach", "Gleba", "Woda (sekcja)", "Mróz", "Toksyczność"],
             [[c, f"<span>{esc(sp[1])}</span><br><i>{esc(sp[0])}</i>", f"{cnt.get(c, 0)} + {G.POT_PLANTS[c]}" if c in G.POT_PLANTS else cnt.get(c, 0), f1(sp[6], 2), sp[3], f"<span style=white-space:nowrap>{hs_(c, 10)}<br>{hs_(c, 20)}</span>", RO.INFO[c][0], f"{RO.INFO[c][1]} ({RO.INFO[c][2]})", sp[8],
               RO.INFO[c][3]] for c, sp in G.PLANTS.items()], "s") +
             "<p>„+” oznacza sztuki do donic. Liczby pochodzą z planu: każda sadzonka ma współrzędne w E6_nasadzenia.csv. Cebulowe (opcja): " + "; ".join(f"{a} <i>{l}</i> {n} szt." for (a, l), n in G.bulb_count().items()) + ". Tulipany, narcyzy, hiacynty i ozdobne czosnki pominięte, bo szkodzą psu.</p>")
    bt_ = PL.bed_table()
    H.append("<h3>Nasadzenia wg rabat</h3>" + T(["Rabata", "Rośliny"], [[G.BED_NAMES[b], ", ".join(f"{G.PLANTS[c][1]} {n}" for c, n in bt_[b].items())] for b in list(G.BEDS) + ["TRUS"] if bt_.get(b)], "s"))
    cal = "".join("<tr><td>" + esc(nm) + "</td>" + "".join(f"<td style='background:rgb{tuple(mm[m])};text-align:center'>•</td>" if m in mm else "<td></td>" for m in range(1, 13)) + "</tr>" for nm, mm in monthly())
    H.append("<h3>Kalendarz kwitnienia i kłosów</h3><table class='cal'><tr><th style='width:26%'>Roślina</th>" + "".join(f"<th>{m}</th>" for m in MN) + f"</tr>{cal}</table><p>Pełna analiza czterech pór roku — także liście, pnie i zimowe sylwetki — jest na arkuszu E6-12.</p>")
    H.append("<h3>Kalendarz pielęgnacji</h3>" + T(["Kiedy", "Prace"], K.CARE) + "<p>Szacowany czas od trzeciego roku: " + "; ".join(f"{a} {n} h" for a, n in K.HOURS) + f" — razem ok. {sum(n for _, n in K.HOURS)} h w roku. W pierwszych dwóch latach odchwaszczanie zajmie ok. dwa razy więcej.</p>")
    # ---- 6. front
    H.append("<h2>6. Front (E6-07, E6-08)</h2>" + T(["Roślina", "Gdzie", "Szt.", "Słońce V–VIII", "Słońce 21 IX", "Pasuje?", "Warunek"], FR.assess(), "s") +
             "<h3>Układ frontu</h3><p>Trawnik przed oknem gabinetu 1.04 zostaje wolny, bez drzewa. Oś furtka–drzwi, ławka, lilaki, 'Obelisk' i pas lawendy zostały. Po obu stronach dojścia powtarza się ta sama sekwencja: kosodrzewiny przy furtce, potem jednolita grupa hortensji z brzegiem ze śmiałka. Właz zbiornika szczelnego ma wolny dostęp: 2,0 m przerwy w rabacie na wąż.</p>")
    # ---- 7. warzywnik
    H.append("<h2>7. Warzywnik i jagodnik (E6-11)</h2><p><b>Truskawki:</b> skrzynia corten 300 × 80 × 60, 18 sadzonek, po 6 z każdej odmiany. Stoi na nowym pasie żwiru przy zachodniej krawędzi, bo wzdłuż samego pasa technicznego biegną rura deszczowa, dolewka i kabel.</p>"
             "<p><b>Borówki:</b> pięć krzewów co 1,10 m, w wykopie 0,5 m z kwaśnym podłożem oddzielonym geowłókniną. Owoce zbiera się z trawnika.</p>" +
             T(["Słońce V–VIII [h na dobę]", "bez nasadzeń", "po 5 latach", "po 10", "po 20", "wymagane", ""], [[nm, *[f1(a + b, 0) for a, b in zip(v, bb)], f"≥ {rq:.0f}" if rq else "—", "OK" if ok else "NIE"] for nm, v, bb, rq, ok in SUN.veg_check()[:5]]) +
             T(["Przejście / dostęp", "Wymagane [m]", "Jest [m]", ""], [[a, ("≤ " if "zasięg" in a else "≥ ") + f1(b, 2), f1(c, 2), "OK" if ok else "NIE"] for a, b, c, ok in W.access()]))
    # ---- 8. nawadnianie
    H.append("<h2>8. Nawadnianie (E6-05, E6-13)</h2>" + T(["Sekcja", "Co podlewa", "Rodzaj", "Zakres", "m³/h", "bar", "min", "Kiedy", "m³/dobę"], [[r["sec"], r["name"], r["kind"], r["area"], f1(r["q"], 2), f1(r["need"], 1), f1(r["minutes"], 0), r["every"], f1(r["day"], 2)] for r in secs]) +
             "<p><b>Sekcje.</b> Trawnik ma trzy, żeby żadna nie brała więcej wody, niż daje studnia. Rabaty dzielą się na wschodnie z frontowymi i zachodnie z południowymi, dlatego nic nie przechodzi pod podjazdem. W każdej rabacie leży jeden zamknięty ruszt linii kroplujących, przy drzewie rozchodzi się w pętlę. Szałwia, preriowiec i kosodrzewina dostają wodę z wpinanych kroplowników tylko przez dwa pierwsze sezony. Borówki mają własny zawór ręczny.</p>" +
             T(["Trawnik", "m²", "Średnio mm/h", "CU", "DU"], [[r[0], f1(r[1], 0), f1(r[2]), f"{f1(r[3] * 100, 0)} %", f"{f1(r[4] * 100, 0)} %"] for r in ev]) +
             f"<p>Dobry wynik to CU ≥ 80 % i DU ≥ 70 %. {len(hs)} zraszaczy stoi w narożach i na krawędziach trawnika, żaden w strefie huśtawki ani zjeżdżalni. Łuki mają 90, 180 albo 270° i biegną po krawędzi, więc zasięg nie zachodzi na dom, taras, chodnik, żwir, plac zabaw ani działkę sąsiada. Przy silniejszym wietrze krople mogą dolecieć na chodnik. Pętle trawnika idą jego krawędzią przez wszystkie zraszacze: woda dochodzi z dwóch stron, więc ciśnienie w jednej sekcji różni się najwyżej o {f1(max(r['rozrzut'] for r in secs if r['rozrzut'] is not None), 2)} bar.</p>"
             f"<p><b>Woda:</b> w szczycie lata ok. {f1(d)} m³ na dobę; zbiornik 5 m³ wystarcza na ok. {f1(days)} dnia, potem uzupełnia go studnia. W trzytygodniowej suszy wystarcza studnia 0,5 m³/h (zakładamy 1,5). Stałej rury z domu nie ma: gdy studnia zawiedzie, zbiornik napełnia się wężem z kranu ZO2, z wylotem nad wodą. Pompa DZ-P {f1(N.PUMP_Q)} m³/h przy {f1(N.PUMP_H)} bar lub więcej. Uzupełnianiem steruje sonda poziomu, tylko w sezonie podlewania.</p>")
    # ---- 9. światło
    ring = O.ring()
    ks = list(O.GROUPS)
    H.append(h2("9. Oświetlenie (E6-06)", True) + f"<table class='plain'><tr><td style='width:37%'><img src='{I['V12_10']}' style='width:100%'><span class='cap'>Widok z góry, scena Przyjęcie, po 10 latach. Świecą oprawy z projektu.</span></td><td>"
             "<p><b>Hierarchia.</b> Najjaśniejsze są pnie brzóz (300 lm), potem graby i świdośliwa (200 lm). Rabaty, żywopłot i grab F3 zostają ciemne; do 9 miejsc w rabatach prowadzą puste rury, więc oprawy można dołożyć później. Wszystko 2700 K. Wizualizacje wieczorne pokazują jeszcze oświetlenie rev. K.</p>" +
             T(["Miejsce", "Cel", "Wynik obliczenia", ""], [[a, b, c, "OK" if ok else "NIE"] for a, b, c, ok in O.calc()]) +
             f"<p><b>Olśnienie:</b> dla {len(gl)} reflektorów najmniejszy zapas kąta między wiązką a okiem (okna domu, taras, jacuzzi, palenisko, okna sąsiadów na parterze i piętrze) to {f1(min(r[3] for r in gl), 0)}° przy wymaganych 15°. Na trawniku nie ma opraw.</p>"
             f"<p><b>Rozkład:</b> z salonu widać {len(ring[0][1])} punktów światła, największa przerwa {f1(max(ring[0][2]), 0)}° — przy kompostowniku, celowo.</p></td></tr></table>" +
             T(["Scena", "Kiedy"] + ks + ["W"], [[n, w] + ["wł." if dd.get(k) else "–" for k in ks] + [f1(sum(gp[k] * v / 100 for k, v in dd.items()), 0)] for n, w, dd in O.SCENES]) + "<p>" + "; ".join(f"{k} — {v[0]}" for k, v in O.GROUPS.items()) + ".</p>")
    # rev. L: włącz / wyłącz
    H.append("<h3>Sterowanie i zasilanie (rev. L)</h3><p>Oświetlenie ogrodu nie jest ściemniane. Każdą grupę włącza przekaźnik modułu boneIO RG/IO1. Kinkiety, słupki, grzybki, reflektory frontu i stołu oraz lampa szklarni to oprawy 230 V z zasilaczem w środku. "
             "Taśmy LED i reflektory drzew mają zasilacz 24 V obok, w miejscu dostępnym bez kucia. "
             f"Klawisz {O.KLAWISZ['id']} na filarze tarasu {xy(O.KLAWISZ['xy'])}, h {f1(O.KLAWISZ['h'] / 1000, 2)}, jest na wejściach {O.KLAWISZ['wejscia']}, więc działa bez sieci i bez Home Assistanta.</p>" +
             T(["Grupa", "Co świeci", "Wyjście", "Obwód", "W"], [[k, O.GROUPS[k][0], f"{v[0]}.{v[1]}", v[2], f1(gp[k], 0)] for k, v in O.WYJ.items()], "s") +
             T(["Zasilacz 24 V", "Gdzie", "Dostęp", "Obwód", "Grupy", "Obciążenie"], [[f"{z['zasilacz']} {z['Pn']} W", z["miejsce"], z["dostep"], z["obwod"], ", ".join(z["grupy"]), f"{f1(z['W'], 0)} W ({f1(z['obc'], 0)} %)"] for z in O.zasilacze()], "s") +
             T(["Kabel 230 V", "Przewód", "Długość [m]", "Grupy", "ΔU", "Trasa"], [[r["kabel"], r["przewod"], f1(r["L"], 1), ", ".join(r["grupy"]), f"{f1(r['du'], 2)} %", r["trasa"]] for r in O.zasilanie_230v()], "s") +
             "<p>Długość kabla w domu: odległość w osiach × 1,2 + 5 m pionów (założenie). Modele opraw i zasilaczy do wyboru; prąd rozruchu zasilaczy na styku przekaźnika sprawdza projektant. W gruncie YKY w rurach osłonowych, RCD 30 mA. Barwa 2700 K, CRI ≥ 90.</p>")
    # ---- 10. koordynacja
    H.append("<h2>10. Koordynacja techniczna (E6-03)</h2><p><b>Obrys domu (rev. I).</b> Wszystkie odległości od domu liczone są od lica elewacji wg projektu konstrukcyjnego: rdzeń 24 cm i ocieplenie EPS 20 cm (przy narożach skrzydła wsch. i salonu 25 cm, jak w PW K K-2) plus 2 cm warstwy wykończeniowej wg PB. "
             "Przepusty kabli i rur przez ściany parteru leżą w polu jednej ściany, poza trzpieniami i stykami ścian (kontrola KT-10 w teren_dom.py).</p>" + "<p><b>Bariery korzeniowe.</b> Nie są potrzebne: korzenie wchodzą do rur przez kielichy, a nie do rur PE zgrzewanych, kabli w osłonach ani monolitycznego zbiornika. Dlatego przy drzewach bliżej niż 2,5 m rura deszczowa jest zgrzewana, a ekranów nie ma. "
             "Graby rosną w pasie ok. 3 m między podmurówką a rurą — ekran zabrałby im część miejsca na korzenie.</p>" +
             T(["Element", "Sieć / obiekt", "Odległość [m]", "Ocena"], [[a, b, f1(dd, 2), r] for a, b, dd, r in s["k12"]], "s"))
    H.append(T(["Kryterium sond S-01", "Wymagane [m]", "SG1", "SG2", "SG3", "Wynik"], [[nm, f1(v[0][1])] + [f1(dd) for dd, _, _ in v] + ["OK" if all(o for _, _, o in v) else "NIE"] for nm, v in _group(pr).items()] +
               [[f"rozstaw {k}", "8,0", f1(dd, 2), "", "", "OK" if ok else "NIE"] for k, dd, ok in pp], "s") +
             f"<p><b>Deszczówka:</b> wlot do zbiornika P{f1(R['inlet'], 2)}, dno drenażu P{f1(R['rz'], 2)}, czyli {f1(R['margin'], 2)} m nad wysoką wodą gruntową (wymagane 0,40). Przesunięcie drenażu o 1,8 m nie zmienia rzędnych.</p>")
    H.append("<h3>Taras</h3>" + T(["Kontrola odstępów", "Wymagane [m]", "Jest", "Wynik"], [[a, b, c, "OK" if ok else "NIE"] for a, b, c, ok in s["layout"]], "s"))
    # ---- 11. materiały, bilans, koszt
    H.append(h2("11. Materiały, bilans i koszt", True) + T(["Materiał", "Gdzie", "Ilość"], K.MATERIALS(q)) + "<p>Paleta ma trzy barwy (jasny szary, antracyt, drewno) i corten tylko w warzywniku, później także przy palenisku. Bez białego kamienia.</p>")
    agg = {}
    for k, a, t in rows:
        key = "biologicznie czynna (trawniki, rabaty, skrzynie)" if t == "tak" else k
        agg[key] = agg.get(key, 0) + a
    H.append("<h3>Bilans powierzchni działki</h3>" + T(["Pozycja", "m²", "%"], [[k, f1(a), f1(a / A * 100)] for k, a in agg.items()]))
    H.append("<h3>Kosztorys orientacyjny</h3>" + T(["Pozycja", "Ilość", "tys. zł brutto", "Wobec rev. G"], [[a, b, f1(c), dd] for a, b, c, dd in co] + [["RAZEM (bez kabli i instalacji PW IS)", "", f1(tc_, 0), f"rev. G: {f1(K.COST_G, 0)}"]], "s") +
             f"<p>Różnica ok. {f1(tc_ - K.COST_G, 1)} tys. zł wobec rev. G to borówki, truskawki i nowe rośliny. Ceny są szacunkiem, bez ofert.</p>")
    H.append("<h2>12. Harmonogram realizacji</h2>" + T(["Nr", "Kiedy", "Prace", "Warunek"], K.SCHEDULE))
    H.append(h2("13. Zmiany względem rev. J", True) + T(["Co", "Rev. J", "Rev. K", "Dlaczego", "Arkusz"], K.CHANGES, "s"))
    H.append(f"<h2>14. Rejestr zmian międzybranżowych ({len(reg)} pozycji)</h2>" + T(["Nr", "ID", "Element", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5]] for r in reg], "s"))
    H.append(h2("15. Audyt własnej pracy", True) + T(["Kryterium", "Ocena", "Uzasadnienie i słabe strony"], audit(s)))
    H.append("<h2>16. Niepewności i założenia do potwierdzenia</h2>" + T(["Temat", "Co przyjęto i czego nie wiadomo", "Kto / kiedy potwierdzi"], UNCERTAIN))
    H.append(h2("17. Arkusze, pliki i źródła", True) + T(["Nr", "Zawartość", "Teksty / kolizje opisów"], [[n, dd, f"{qa[n][0]} / {qa[n][1]}"] for n, _, dd in SHEETS]) +
             "<p><b>CSV:</b> E6_rosliny, E6_nasadzenia (współrzędne każdej sadzonki), E6_elementy, E6_front_ocena, E6_nawadnianie, E6_zraszacze, E6_oswietlenie, E6_gniazda_krany, E6_bilans, E6_materialy, E6_kosztorys, E6_harmonogram, E6_pielegnacja, E6_zmiany_K_L, E6_rejestr_zmian. "
             "Wizualizacje w pełnym rozmiarze: 02_Kondygnacje/03_Zewnetrze/02_zielen/wizualizacje. Rev. A–G: Bagnowka_Archiwum/v1_przed_restrukturyzacja/Projekt wnetrz/_archiwum.</p>"
             "<p><b>Źródła wymiarów i wymagań roślin:</b> " + "; ".join(f"<a href='{u}'>{esc(t)}</a>" for t, u in SOURCES) + ".</p></body></html>")
    hp = src.OUT / "E6_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.OUT / "E6_opis.pdf"
    if pdf.exists():
        pdf.unlink()                                   # rev. I: Edge kończy zapis po powrocie — bez tego składany był stary opis
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf-no-header", "--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0, last = time.time(), -1
    while time.time() - t0 < 300:                      # czekaj, aż plik powstanie i przestanie rosnąć
        sz = pdf.stat().st_size if pdf.exists() else -1
        if sz > 0 and sz == last:
            break
        last = sz
        time.sleep(3)
    wr = fitz.open()                                   # składanie PDF przez pymupdf (bez dodatkowej zależności pypdf)
    with fitz.open(str(pdf)) as op:
        n = op.page_count
        wr.insert_pdf(op)
    for num, name, _ in SHEETS:
        with fitz.open(str(OUT / "PDF" / f"{name}.pdf")) as sp:
            wr.insert_pdf(sp)
    wr.save(str(OUT / "E6_ogrod.pdf"), garbage=3, deflate=True)
    print(f"opis {n} str. + {len(SHEETS)} arkuszy; QA {qa}; rejestr {len(reg)} (WE {sum(r[0] == 'WE' for r in reg)}, WS {sum(r[0] == 'WS' for r in reg)}, "
          f"WK {sum(r[0] == 'WK' for r in reg)}); PBC {f1(pbc / A * 100)} %; koszt {f1(tc_)} tys.")


def _group(pr):
    out = {}
    for k, nm, d, dmin, ok in pr:
        out.setdefault(nm, []).append((d, dmin, ok))
    return out


STYLE = """<html><head><meta charset='utf-8'><style>
@page { size: A4 landscape; margin: 11mm 12mm 11mm 13mm; } body { font-family: Arial, sans-serif; font-size: 8.8pt; line-height: 1.36; color:#111; }
h3 { font-size: 9.5pt; margin: 3mm 0 1mm 0; page-break-after: avoid; } table.plain, table.plain td { border: none; } img { display:block; margin: 1mm 0; }
h1 { font-size: 16pt; margin: 0 0 1mm 0; } h2 { font-size: 11pt; margin: 4mm 0 1.5mm 0; border-bottom: 1px solid #999; page-break-after: avoid; }
p { margin: 1mm 0; } li { margin: 0.6mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.5mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.4pt; } td { font-size: 7.6pt; } table.s td { font-size: 7.2pt; } tr { page-break-inside: avoid; }
.box { border: 1px solid #555; padding: 2mm 3mm; margin: 2mm 0; background: #f6f6f6; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
.cap { font-size: 7.6pt; color:#444; } .viz img { display:block; margin:0 auto 1mm auto; } table.strip td { padding: 0 1mm; } table.strip { margin-top: 1mm; table-layout: fixed; } table.grid { table-layout: fixed; } table.grid td { padding: 0 0.8mm 0.6mm 0.8mm; } table.grid th { border: none; background: none; } table.grid img { width: 100%; } table.cal td { height: 3.2mm; } table.cal th { text-align:center; } a { color:#1a4fa0; }
</style></head><body>"""

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
