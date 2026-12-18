# -*- coding: utf-8 -*-
"""E6 — opis projektu ogrodu rev. H (HTML → PDF) + scalenie z arkuszami E6-01…E6-14; CSV: rośliny, nasadzenia ze współrzędnymi, elementy, nawadnianie, zraszacze,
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
import e6_fwar as FW
import e6_kosz as K
import e6_naw as N
import e6_osw as O
import e6_plan as PL
import e6_rab as RB
import e6_ros as RO
import e6_sun as SUN
import e6_warz as W
import e6_wino as WN
import qa_overlap as QA
import src

OUT = src.OUTP
SHEETS = [("E6-01", "E6-01_Plan_zagospodarowania_ogrodu", "Plan zagospodarowania 1:100, wstawka: palenisko później"),
          ("E6-02", "E6-02_Plan_nasadzen", "Plan nasadzeń 1:100: granice grup, kody, liczby sztuk, zestawienie wg rabat"),
          ("E6-03", "E6-03_Sondy_i_sieci", "Koordynacja instalacji podziemnych 1:100"),
          ("E6-04", "E6-04_Detale_ogrodu", "Detale wykonawcze: ogrodzenia, tarasik, taras pod pergolą, śmietnik, słupek, LED wnęki"),
          ("E6-05", "E6-05_Nawadnianie", "Nawadnianie: 6 sekcji, 32 zraszacze, linie kroplujące 1:100"),
          ("E6-06", "E6-06_Oswietlenie_gniazda_krany", "Oświetlenie, sceny, gniazda, słupki, krany, pergola 1:100"),
          ("E6-07", "E6-07_Strefa_wejscia", "Strefa wejścia: plan i przekroje 1:50"),
          ("E6-08", "E6-08_Rosliny_na_froncie", "Rośliny na froncie: plan 1:50, widok 1:75, kalendarz"),
          ("E6-09", "E6-09_Rabata_poludniowa_i_zywoplot", "Rabata południowa i żywopłot: plan, widok i przekrój 1:25, porównanie gatunków, obrzeże"),
          ("E6-10", "E6-10_Brzozowy_zakatek", "Brzozowy zakątek: plac zabaw i palenisko 1:50, światło, korony, bezpieczeństwo"),
          ("E6-11", "E6-11_Warzywnik_i_jagodnik", "Warzywnik i jagodnik 1:50, detale 1:20, zbiory"),
          ("E6-12", "E6-12_Przekroje_i_analiza_sezonowa", "Przekroje kompozycji 1:50 i 1:75, analiza sezonowa"),
          ("E6-13", "E6-13_Front_warianty_drzewa", "Front: 4 warianty drzewa, odległości, widoki, dobór gatunku 1:100"),
          ("E6-14", "E6-14_Winorosl", "Winorośl: słońce w 6 miejscach, szpaler, plon, konstrukcja 1:25")]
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
        ("WS", "ZD", "zbiornik deszczówki 6 m³", f"{xy(G.ZD_C_OLD)} → {xy(G.ZD_C)}, właz w pasie żwirowym przy szklarni", "uwaga inwestora: deszczówka bliżej szklarni"),
        ("WS", "kanalizacja deszczowa", "dwa kolektory Ø160, spadek 1 %",
         f"wschodni {f1(R['la'], 0)} m (RS2, RS10, RS4, RS5, RS6) i zachodni {f1(R['lb'], 0)} m (RS1, RS3, RS7–RS9, pergola); razem z odgałęzieniami {f1(R['total_old'], 0)} → {f1(R['total'], 0)} m",
         f"start P{f1(R['z0'], 2)}, wlot do ZD P{f1(R['inlet'], 2)}; rev. E: rura z naroża garażu (RS2) pod połączeniem z podjazdem i pod dojściem (x 10,50), ≥ 1,5 m od świdośliwy"),
        ("WS", "RZ", "skrzynki rozsączające → płaski drenaż 3 × 5,2 m w żwirze", f"{xy(G.CRATES_OLD.centroid.coords[0])} → {xy(G.CRATES.centroid.coords[0])} (rev. F: {xy(G.CRATES_F.centroid.coords[0])})",
         f"dno P{f1(R['rz'], 2)}, czyli {f1(R['margin'], 2)} m nad wysoką wodą gruntową (wymagane 0,40); skrzynki h 0,42 nie zachowałyby zapasu; rev. G: 1,8 m na płn., ≥ 2,8 m od korzeni żywopłotu"),
        ("WS", "DOL", "dolewka z sieci PE 25", f"trasa {f1(L_(G.DOL_LINE), 0)} m: korytarz zachodni i południowy do ZD; rev. I: wyjście z 1.14 x 0,00 → {f1(G.DOL_LINE[0][0] / 1000, 2)}", "skutek przeniesienia ZD; rev. I: x 0,00 biegło wzdłuż muru SZ9 (KT-10)"),
        ("WS", "linia ogrodowa, SO", "wyjście z 1.14 i studzienka", f"x = 2,20 → x = 0,40; SO {xy(G.SO_OLD)} → {xy(G.SO)}; rev. F: odcinek do SL3 pod chodnikiem (x −0,80)", f"w PW IS linia x = 2,20 biegła pod ścianą kuchni (lico x = {f1(G.X_KW / 1000, 2)} wg PW K); rabata kuchenna zostaje wolna dla lilaka"),
        ("WS", "ZO1", "kran przy drewutni (słupek SL1)", f"{xy(G.ZO_OLD['ZO1'])} → {xy(G.ZO['ZO1'])}", "miejsce wskazane przez inwestora"),
        ("WS", "ZO2", "kran przy grillu (słupek SL3)", f"{xy(G.ZO_OLD['ZO2'])} → {xy(G.ZO['ZO2'])}", "miejsce wskazane przez inwestora; także napełnianie jacuzzi"),
        ("WS", "ZO3", "kran przy szklarni (słupek SL4), deszczówka z pompy DZ-P", f"{xy(G.ZO_OLD['ZO3'])} → {xy(G.ZO['ZO3'])}", "miejsce wskazane przez inwestora; tabliczka „woda nie do picia”"),
        ("WS", "NAW", "studzienka 6 zaworów (rev. F: 4)", f"{xy(G.NAW_OLD)} → {xy(G.NAW)}, pokrywa 60 × 40", "rev. G: dwie nowe sekcje kroplujące (S4 sucholubne, S5 drzewa i żywopłot); przyłącze sprężarki na zimę"),
        ("WS", "kanalizacja deszczowa przy drzewach", "rura Ø160 na odcinkach bliżej niż 2,5 m od pni (graby G1–G6, świdośliwy A1 i A2)", "PVC kielichowa → PE zgrzewana doczołowo, ok. 15 m", "rev. G: zamiast ekranów korzeniowych"),
        ("WS", "S6, borówki", "osobny zawór ręczny", "podlewanie deszczówką; wodą z sieci tylko awaryjnie (twarda woda podnosi pH); rev. H: linia 5,5 m na miejscu malin", "kwaśne podłoże"),
        ("WS", "S6, winorośl", "linia rozruchowa 2 × 7,4 m z zaworem ręcznym (nowa)", "rura PE 25 od końca linii borówek; S3 w rabacie wsch. skrócona do y −17,0", "rev. H: winorośl podlewana tylko 2 pierwsze lata i w suszy"),
        ("WS", "DZ-P", "pompa w zbiorniku", f"punkt pracy {f1(N.PUMP_Q)} m³/h przy {f1(N.PUMP_H)} bar, filtr 120 mesh, regulator 1,5 bar dla sekcji kroplujących", "dysze rotacyjne potrzebują 2,8 bar"),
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
        ("WE", "SL2", "słupek przy placu zabaw", f"nowy {xy(G.SLUPKI['SL2']['xy'])} (rev. F: (3,90; −31,35)): 2 gniazda + zasilacz 24 V IP67 i wzmacniacz PWM", "rev. G: przed żywopłotem; RG-Q14 (było: GZ04); rev. J: zasilacz lokalny LZ-SL2 (230 V RG-Q12, sygnał PWM3 po Cat.6) — reguła D2 domu"),
        ("WE", "SL3", "słupek przy grillu", f"nowy {xy(G.SLUPKI['SL3']['xy'])}: 2 gniazda + zasilacz 24 V IP67 i wzmacniacz PWM", "RG-Q14 (było: GZ03); rev. J: zasilacz lokalny LZ-SL3 (sygnał PWM1, PWM3 po Cat.6) — reguła D2 domu"),
        ("WE", "JAC", "zasilanie jacuzzi", f"(9,00; −24,00) → gniazdo 16 A w słupku SL3, {f1(Point(G.SLUPKI['SL3']['xy']).distance(G.TUB) / 1000, 2)} m od brzegu",
         "kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); gniazdo przez osobny wyłącznik 16 A i RCD 30 mA"),
        ("WE", "SL4", "słupek przy szklarni", f"nowy {xy(G.SLUPKI['SL4']['xy'])}: 2 gniazda, zasilanie szklarni, zasilacz 24 V IP67 i wzmacniacz PWM", f"RG-Q14; kabel ok. {f1(kp, 0)} m — przekrój 4 mm² (spadek napięcia); rev. J: zasilacz lokalny LZ-SL4 (sygnał PWM3 po Cat.6)"),
        ("WE", "W19", "pergola", f"{xy((6610, -13630))} → {xy(G.W19)}, h 2,50: L1 silniki dachu, LED, girlanda; L2 rolety ZIP; L3 promiennik 2 kW", "RG-Q07 B16 3P wystarcza; przewód wiatru/deszczu z WS01/WS02"),
        ("WE", "głośniki", "2 głośniki w belce pergoli (nowe)", "kabel 2 × 2,5 z salonu przez przepust przy W19", "decyzja inwestora"),
        ("WE", "EL", "kinkiety elewacji 6 szt.", "→ 4 małe kinkiety w dół: " + ", ".join(f"{l['id']} {xy(l['xy'])}" for l in O.PTS if l["grp"] in ("EL", "ELW")) + "; EL3 h 2,00, pozostałe h 2,15; EL2 usunięty",
         "rev. F (uwaga inwestora); EL5 wypada nad jednostką AC-Z — stożek światła pada na jej wierzch; przepusty kabli przed ociepleniem; rev. I: EL1 o 0,31 m na zach. od osi ściany nośnej SW18 (KT-10), EL z RG/PWM2, ELW z RG/PWM1"),
        ("WE", "LB", "LED nad bramą garażową (nowy)", "profil 5,5 m w nadprożu, 24 V, ściemniany", "RG-Q42; rev. I: zasilacz ZAS-G1 i kanał RG/PWM1.CH1 w RG"),
        ("WE", "LW", "LED we wnęce wejściowej (nowy)", "profil 5,3 m w podsufitce +2,30, 12 cm od lameli, 24 V", "RG-Q42; rev. I: zasilacz ZAS-G1 i kanał RG/PWM1.CH2 w RG"),
        ("WE", "OG1", "słupki 6 szt.", "→ 2 niskie słupki h 0,60 przy dojściu + 1 punkt OG4.4 w płycie na końcu chodnika", "żadnych słupków na trawniku; RG-Q42"),
        ("WE", "OG6", "oświetlenie chodnika przy garażu", "3 punkty w płytach (OG4.1–3) → 3 grzybki h 0,50 w rabacie zach.: " + ", ".join(xy(p) for p in G.OG6_XY), "rev. F (uwaga inwestora); RG-Q42, kabel w rabacie x −3,90"),
        ("WE", "OG2", "oprawy rabat 8 szt.", "→ 6 małych reflektorów grup: " + ", ".join(f"{l['id']} {xy(l['xy'])}" for l in O.PTS if l["grp"] == "OG2") + "; 3 grzybki OG5, 24 V", "rev. H: OG2.5 i OG2.6 przy winorośli; rev. I: RG/PWM3.CH2 kablami 24 V do SL2–SL4"),
        ("WE", "OG3", "reflektory drzew 6 szt.", "→ 9 reflektorów na szpilkach 24 V: 3 brzozy, 2 graby przy tarasie, 2 graby przy furtce, 2 świdośliwy", "rev. G: −1 (grab F3 ciemny); rev. H: OG3.9 przy świdośliwie " + xy(next(l["xy"] for l in O.PTS if l["id"] == "OG3.9")) + "; rev. I: ogród RG/PWM3.CH1 przez SL2–SL3, front RG/PWM1.CH4 kablem K24-F"),
        ("WE", "K-F", "kabel opraw frontu", "wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; pod dojściem do wyspy (K-F2) i do świdośliwy (K-F3) w rurach osłonowych", "rev. H: koniec K-F3 (16,45; 0,48)"),
        ("WE", "SZK", "LED w kalenicy szklarni (nowy)", "3,2 m, 24 V ze słupka SL4", "szklarnia jako lampion"),
        ("WE", "sterowanie", "12 grup, 7 scen", "rev. I: 3 moduły boneIO ESP Dimmer LED gen2 w RG — PWM1: LB, LW, DOJ, DRF, ELW; PWM2: PG1, PG2, EL, GIR; PWM3: DRO, TRA, SZK (12 z 24 kanałów, rezerwa 37,5–62,5 %); RG/IO1.DO03–DO06 zwolnione", "rev. H: przekaźniki DO03–DO06 nie ściemniały, a sceny mają 5–60 % (KT-13); standard domu: LED 24 V na PWM boneIO, 230 V na Shelly"),
        ("WE", "DZ-P, DZ-S", "pompa i pływak", f"(−4,00; −16,00) → {xy(G.ZD_C)}", f"kable C316, C317: 21 → ok. {f1(kp + 4, 0)} m, pompa 3×4 mm²"),
        ("WE", "NAW", "elektrozawory 24 V AC", f"(−3,00; −19,00) → {xy(G.NAW)}", f"kabel C318: 23 → ok. {f1(kp + 3, 0)} m, 8 żył (6 zaworów, wspólna, rezerwa)"),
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
        ("WK", "szpaler winorośli", "3 słupki 60 × 40 × 3 (nowe)", "wbijane 0,80 m, 0,45 m od granicy, nad stopą podmurówki oporowej (wierzch stopy −0,95 m)", "nie wbijać głębiej; wykonać po sondach PC (4,06 m od SG3)"),
        ("WK", "ZG, szklarnia", "posadowienie", "ZG 6,25 m przy granicy na wkrętach gruntowych (0,65 m od przyłącza wody): domek gospodarczy 2,05, drewutnia 2,20, wiata śmietnika 2,00; szklarnia na cokole, 1,0 m od ZD", "rev. F: nowy podział długości"),
        ("WK", "huśtawka i wieża", "zestaw ogrodowy na kotwach", "podpory ≥ 4,0 m od sondy SG1; belka h 2,10", "kotwy wg producenta, po wykonaniu sond i nasypu")]
    # --- rev. I (2026-12-18): obrys budynku wg PW K, ściemnianie wg standardu domu, przepusty (KT-04…KT-13) — dopisane na końcu, numery rev. H bez zmian
    from shapely.geometry import Polygon as _P
    dpb = _P(G.BLD_PB_PTS).hausdorff_distance(G.BLD)
    zr = {r["kabel"]: r for r in O.zasilanie_24v()}
    reg += [
        ("WK", "obrys budynku", "lico elewacji w modelu ogrodu", f"PB A01 → model domu wg PW K K-2: rdzeń 24 cm + EPS 20 / 25 cm + {f1(G.TYNK_ZEWN / 10, 0)} cm warstwy wykończeniowej (PB SZ1/SZ2); różnica do {f1(dpb, 0)} mm",
         "decyzja inwestora 2026-12-18: wymiary budynku wg projektu konstrukcyjnego (podstawa dla wykonawcy); tarasy, chodnik, podest, pergola, grill, skrzynia, rury spustowe i punkty na elewacji przeliczone od nowego lica"),
        ("WE", "RG/PWM1–PWM3", "moduły ściemniania oświetlenia ogrodu (nowe)", "3 × boneIO ESP Dimmer LED gen2 (7 DIN) w RG-A: " + "; ".join(f"{m['modul'][3:]}: {', '.join(m['kanaly'])} ({m['zajete']}/8)" for m in O.moduly_pwm()),
         "KT-13: przekaźnik nie ściemnia; standard domu — LED 24 V na PWM boneIO (katalog SH-BONEIO-PWM), rezerwa ≥ 30 % na moduł; miejsce 3 × 7 DIN + zasilacze sprawdzić na schemacie RG-A"),
        ("WE", "ZAS-G1", "zasilacz 24 V DC na szynie DIN w RG (nowy)", "; ".join(f"{z['zasilacz']} {z['Pn']} W z {z['obwod']} ({f1(z['W'], 0)} W, {f1(z['obc'], 0)} %)" for z in O.zasilacze() if z["D2"] == "A"),
         "parametry wymagane (24 V DC, DIN, obciążenie ≤ 80 %), model do wyboru; rev. J: zasilacze ogrodu w słupkach i przy pergoli — WE-E6-58"),
        ("WE", "kable 24 V", "zasilanie opraw przy domu, frontu i rabaty zach. z RG (nowe)", "; ".join(f"{r['kabel']} {r['przewod']} ok. {f1(r['L'], 0)} m" for r in zr.values() if r["D2"] == "A"),
         f"spadek napięcia od zasilacza do najdalszej oprawy ≤ {f1(O.DU_MAX, 0)} % (jak oświetlenie domu, ρ = 0,0185); najwięcej {f1(max(r['du'] for r in zr.values() if r['D2'] == 'A'), 2)} %; przekrój ≤ 2,5 mm² (reguła D2); kable 24 V w osobnych rurach od kabli 230 V"),
        ("WE", "KL-T", "klawisz scen na tarasie (nowy)", f"{xy(O.KLAWISZ['xy'])} h {f1(O.KLAWISZ['h'] / 1000, 2)}: Kolacja, Jacuzzi, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta)",
         f"{O.KLAWISZ['wejscia']} — L1: bez LAN i bez HA steruje kanałami PWM2 (pergola, stół, kinkiety EL, girlanda), pełne sceny przez LAN (ESPHome)"),
        ("WE", "przepusty elewacji", "GN-W1, GN-W2, GN-K2, EL1, K-Z, K-SL3", f"GN-W1/W2 y −3,90 → {f1(G.GN[0][1][1] / 1000, 2)} (poza trzpieniami T-0.3, T-0.4); GN-K2 bez zmian, przepust przez SZ5 na y −17,25, kabel w ociepleniu; EL1 0,31 m od osi SW18; K-Z y −7,00 → −6,50, K-SL3 przez ten sam przepust (było: naroże SZ9/SZ19 w 1.14)",
         "KT-10: przepust w polu jednej ściany, poza trzpieniami i stykami ścian; wszystkie przepusty przed ociepleniem, uszczelnione (WK-E6-44)"),
        ("WE", "LZ-SL2…LZ-PG", "zasilacze lokalne LED ogrodu — reguła D2 domu (rev. J)", "; ".join(f"{z['zasilacz']} ({z['miejsce']}) IP67 {z['Pn']} W, {f1(z['W'], 0)} W, wzmacniacz PWM {len(z['grupy'])} kan." for z in O.zasilacze() if z["D2"] == "C")
         + f"; 230 V z RG-Q12 przez {O.PRZEKAZNIK_LZ}; sygnał PWM z RG po Cat.6 do ziemi (żelowany) w rurze DVK",
         "decyzja inwestora 2026-12-18: bez grubych przewodów do opraw; rev. I miała 24 V z RG do 47 m (YDY 3×6, YKY 4×4). Z RG kablem 3×2,5 spadek: " + ", ".join(f"{r['kabel']} {f1(r['du_rg'], 2)} %" for r in zr.values() if r["D2"] == "C")
         + "; przy zasilaczu lokalnym ≤ " + f1(max(r['du'] for r in zr.values() if r['D2'] == 'C'), 2) + " %. Prąd rozruchu zasilaczy ≤ zdolność styku przekaźnika (ogranicznik ICL albo stycznik — do sprawdzenia WE)"),
    ]
    return [(r[0], f"{r[0]}-E6-{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]


G.SITE_JAC = src.SITE["JAC"]

VIZ = [  # nr widoku, opis pod obrazem
    ("01", "Działka od południowego wschodu. Dwa pasy zieleni i L żywopłotu zamykają ogród, a środek zostaje wolnym trawnikiem."),
    ("02", "Oczy 1,60 m, 1 m za szybą, skrzydło drzwi otwarte. W osi salonu grupa 'Limelight' ze wstęgą szałwii, po prawej brzozy."),
    ("03", "Spod pergoli, znad kanapy. Plac zabaw i rabata południowa są w jednym kadrze."),
    ("04", "Siedząc w jacuzzi, oczy 1,16 m. Po prawej poszerzona rabata z hortensjami i początek żywopłotu."),
    ("05", "Białe pnie na tle żywopłotu, pod nimi sesleria, ostnica i szałwia."),
    ("06", "Ten sam kadr po latach: grys zamiast kory, misa ogniowa, dwie ławy i fotele. Nasadzenia bez zmian."),
    ("07", "Od lewej: koniec szpaleru winorośli, borówki na miejscu malin, szklarnia, skrzynie warzywne, kompostownik, skrzynia na truskawki."),
    ("14", "Z trawnika przy sypialni. Przed szpalerem kocimiętka, sesleria, szałwia i kosodrzewiny 'Mops' — przedłużenie rabaty wschodniej."),
    ("08", "Tuż za furtką, oczy 1,66 m. Lustrzane grupy 'Strong Annabelle', świdośliwa 'Obelisk' na tle garażu, po lewej Lamarcka na trawniku."),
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
        ("Bezpieczeństwo dzieci", "dobra", f"Bez roślin silnie trujących dla ludzi (cis odrzucony). Winogrona i rodzynki są trujące dla psów: od VIII siatka do ziemi i zbieranie opadłych owoców. Z każdego sprawdzonego miejsca widać co najmniej {f1(min(v for _, v in pv) * 100, 0)} % placu. Miskant ma ostre brzegi liści, ale rośnie poza placem; ości ostnicy mogą wbijać się w sierść psa."),
        ("Atrakcyjność zimą", "dobra", f"Zimozielone {f1(ev[0] * 100, 0)} % rabat ozdobnych (w rev. F ok. 2,5 %). Front zimą jest skromniejszy: kosodrzewiny, suche kwiatostany i światło wnęki."),
        ("Łatwość pielęgnacji", "średnia", f"Szacunkowo {sum(h for _, h in K.HOURS)} godzin w roku od 3. roku, najwięcej przy warzywniku i odchwaszczaniu. Sama winorośl to ok. 6 godzin w roku plus zbiór."),
        ("Klimat i grunt", "dobra z dwoma ryzykami", "Poza ostnicą i winoroślą wszystko ma strefę 5 lub niższą. 'Solaris' ma tylko niewielki zapas ciepła: w chłodny rok grona mogą nie dojrzeć. Ostnica (strefa 6–7) to świadome ryzyko z gotowym zamiennikiem. Nasyp daje roślinom ok. 1,4–1,8 m nad wysoką wodą gruntową."),
        ("Zgodność z dokumentacją budynku", "dobra", "Bryła, rzędne i okna wg PB. Otwarta pozostaje zgoda projektanta PB na rzędne przy granicy."),
        ("Kolizje instalacyjne", "dobra", f"{len(s['k12'])} sprawdzonych par, żadna nie wymaga przeniesienia. W rev. H zmienione: koniec kabla K-F3, linie S3 i S6."),
        ("Dojrzały ogród (20 lat)", "dobra", "Korony brzóz wychodzą ok. 0,9 m poza granicę i skracają słońce na placu do ok. 6 h. Świdośliwa na froncie po 30 latach zasłoni ok. 47 % widoku z okna 1.04, jeśli nie będzie prześwietlana. Korona grabu przy furtce sięgnie ok. 0,5 m nad brzeg podjazdu, poza torem auta. Ostnica częściowo ustąpi seslerii."),
    ]


UNCERTAIN = [
    ("Wzrost drzew po 5, 10 i 20 latach", "ocena na podstawie wymiarów katalogowych; żadne źródło nie podaje wprost wielkości tych odmian w danym wieku", "szkółka przy zakupie"),
    ("Poziom i chemia wody gruntowej, odczyn ziemi nawożonej", "przyjęto 1,0–1,4 m p.p.t. wg dokumentacji; pH nasypu nieznane", "badanie gleby przed zamówieniem roślin"),
    ("Rzędne przy granicach (+0,4–0,6 m)", "decyzja o nawiezieniu ogrodu jest, zgody projektanta PB jeszcze nie", "projektant PB"),
    ("Słońce i cień", "liczone bez chmur i zabudowy sąsiadów; korony jako nieprzezroczyste bryły; oś domu może być odchylona od północy do ok. 8° (PB A03)", "obserwacja w pierwszym sezonie"),
    ("Przyszła zabudowa od południa i jej okna", "nieznana; policzono dom 4–12 m za granicą", "gdy pojawi się projekt sąsiada"),
    ("Równomierność podlewania", "symulacja bez wiatru; wartości katalogowe dysz", "próba kubeczkowa po montażu"),
    ("Pompa przy małym przepływie (S4 ok. 0,1 m³/h)", "zakłada otwieranie S4 razem z S5 albo zbiornik przeponowy", "dobór pompy w PW IS"),
    ("Nośność i fundamenty pergoli, pola jacuzzi, podmurówki", "nie liczone w tym projekcie", "konstruktor"),
    ("Koszty i czas pielęgnacji", "wartości szacunkowe, bez ofert", "oferty szkółki i wykonawców"),
    ("Zasady odbioru odpadów i wymagania dla paleniska", "nie potwierdzone lokalnie", "urząd miasta przed realizacją"),
    ("Plon i dojrzewanie winorośli", "suma temperatur liczona ze średnich miesięcznych 1991–2020 (ok. 2390 °C przy potrzebnych 2200–2350); plon 1,5–2,5 kg z krzewu to szacunek z jednego doświadczenia i praktyki domowej", "pomiar cukru w IX, od 3. roku"),
    ("Zabudowa sąsiadów przy winorośli", "policzono dom 4 m za granicą, kalenica +8 m; wyższy albo bliższy zabierze więcej słońca", "gdy pojawi się projekt sąsiada"),
    ("Wizualizacje", "geometria, położenia i rozmiary roślin z modelu; liście, kwiaty, materiały i tło za ogrodzeniem są umowne", "—"),
]
SOURCES = [("Ebben: świdośliwa Lamarcka", "https://ebben.nl/pl/treeebb/amlamarc-amelanchier-lamarckii/pdf"), ("ZSzP: świdośliwa Lamarcka", "https://e-katalogroslin.pl/pdf/413,swidosliwa-lamarcka_amelanchier-lamarckii"), ("RHS: świdośliwa Lamarcka", "https://www.rhs.org.uk/plants/26602/amelanchier-lamarckii/details"),
           ("Ebben: 'Robin Hill'", "https://ebben.nl/pl/treeebb/amarhill-amelanchier-arborea-robin-hill/pdf"), ("ZSzP: 'Robin Hill'", "https://e-katalogroslin.pl/pdf/409,swidosliwa-drzewiasta-robin-hill_amelanchier-arborea-robin-hill"), ("RHS: klon ginnala", "https://www.rhs.org.uk/plants/95568/wd/details"),
           ("RHS: dereń kousa chiński", "https://www.rhs.org.uk/plants/96780/cornus-kousa-var-chinensis/details"), ("USU: Heptacodium", "https://extension.usu.edu/botanicalcenter/trees-of-varga-arboretum/seven-sons-flower.php"),
           ("Katalog odmian winorośli, Instytut Ogrodnictwa", "https://www.inhort.pl/files/program_wieloletni/wykaz_publikacji/obszar7/7.6_katalog_odmian%20winorosli_2014.pdf"), ("Warunki klimatyczne dla winorośli, UJ", "https://ruj.uj.edu.pl/server/api/core/bitstreams/00533372-e1d9-4394-b1fc-c8a1a6c52c7b/content"), ("Plony odmian przerobowych (Czaplicka)", "https://wino-rosl.pl/wp-content/uploads/2025/06/1_Czaplicka_WINO-ROSL.pdf"),
           ("Winnica Mateo: mrozoodporność odmian", "https://winnicamateo.pl/sadzonki-winorosli.html"), ("RHS: cięcie Guyota", "https://www.rhs.org.uk/fruit/grapes/guyot-pruning-system"), ("Klimat Białegostoku 1991–2020", "https://www.climatsetvoyages.com/climat/pologne/bialystok"), ("UC IPM: mączniak a zraszanie", "https://ipm.ucanr.edu/home-and-landscape/downy-mildew-of-grape/"),
           ("Ebben: brzoza 'Doorenbos'", "https://www.ebben.nl/pl/treeebb/beudoore-betula-utilis-doorenbos/pdf"), ("ZSzP: brzoza 'Doorenbos'", "https://e-katalogroslin.pl/pdf/872,brzoza-pozyteczna-doorenbos_betula-utilis-doorenbos"),
           ("Ebben: grab 'Frans Fontaine'", "https://www.ebben.nl/pl/treeebb/cabffont-carpinus-betulus-frans-fontaine/pdf"), ("Ebben: cis 'Hillii'", "https://www.ebben.nl/pl/treeebb/tamhilli-taxus-x-media-hillii/pdf"), ("ZSzP: cis 'Hicksii'", "https://e-katalogroslin.pl/pdf/7080,cis-posredni-hicksii_taxus-media-hicksii"),
           ("GIS: cis jako roślina trująca", "https://www.gov.pl/web/psse-szczecin/te-rosliny-omijaj-z-daleka-sa-trujace-latozsanepidem"), ("Murator: świerk na żywopłot", "https://muratordom.pl/ogrod/rosliny/swierk-pospolity-jak-szybko-i-jak-wysoko-rosnie-czy-nadaje-sie-na-zywoplot-aa-PW6j-D7qQ-frqE.html"),
           ("BfR: żywotnik", "https://www.bfr.bund.de/en/risk-communication/dialog-formats/bfr-poisonous-plants-garden/arbor-vitae/"), ("ZSzP: choina kanadyjska", "https://e-katalogroslin.pl/pdf/7316,choina-kanadyjska_tsuga-canadensis"),
           ("ZSzP: sesleria jesienna", "https://e-katalogroslin.pl/pdf/6725,sesleria-jesienna_sesleria-autumnalis"), ("Benary: ostnica 'Pony Tails'", "https://benary.com/products/nassella-tenuissima-pony-tails"), ("ZSzP: 'Mops'", "https://e-katalogroslin.pl/pdf/4698,sosna-kosodrzewina-mops_pinus-mugo-mops"),
           ("ZSzP: 'Pumilio'", "https://e-katalogroslin.pl/pdf/4716,sosna-kosodrzewina-odm-pumilio_pinus-mugo-var-pumilio"), ("RHS: Sporobolus heterolepis", "https://www.rhs.org.uk/plants/108702/sporobolus-heterolepis/details"), ("UGA: borówki w ogrodzie", "https://fieldreport.caes.uga.edu/publications/C946/home-garden-blueberries/")]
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
        big = (f.stem.endswith("_10") and f.stem != "V06_10") or f.stem == "V06_20" or f.stem == "V21_10_W1"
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
    wcsv("E6_zmiany_G_H.csv", ["Co", "Rev. G", "Rev. H", "Dlaczego", "Arkusz"], K.CHANGES)
    wcsv("E6_front_warianty.csv", ["Kryterium", "W1: jedno drzewo na trawniku", "W2: jedno w poszerzonej rabacie", "W3: para", "W4: bez drzewa"], FW.compare())
    Rw, _ = WN.results()
    wcsv("E6_winorosl_slonce.csv", ["Miejsce", "Opis", "Kierunek", "Krzewy"] + [f"{d} [h]" for d, _ in WN.DAYS] + [f"{d} z domami sąsiadów [h]" for d, _ in WN.DAYS] + ["Skrzynie tracą [h]", "Szklarnia traci [h]", "Truskawki tracą [h]", "Borówki tracą [h]", "Ocena"],
         [[k, r["name"], r["dir"], r["n"]] + [f1(h[0]) for h in r["h"]] + [f1(h[0]) for h in r["nbES"]] + [f1(r["veg"][q]) for q in ("skrzynie warzywne", "szklarnia", "truskawki", "borówki")] + [WN.WHY[k]] for k, r in Rw.items()])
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
    # rev. H: warianty frontu z czterech tych samych punktów
    fn = {"21": "od furtki", "22": "z ulicy", "23": "z okna pokoju 1.04", "24": "z dojścia, przy wyjściu z domu"}
    vn = {"W1": "W1: jedno na trawniku (wybrany)", "W2": "W2: jedno w rabacie", "W3": "W3: para 'Robin Hill'", "W4": "W4: bez drzewa"}
    for y_, t_ in (("10", "po 10 latach"), ("20", "po 20 latach")):
        H.append(f"<div style='page-break-before:always'><h3>Front: cztery warianty z tych samych punktów — {t_}</h3><table class='plain grid'><tr>" + "".join(f"<th>{vn[w]}</th>" for w in vn) + "</tr>" +
                 "".join("<tr>" + "".join(f"<td><img src='{I[f'V{v}_{y_}_{w}']}'>" + (f"<span class='cap'>{fn[v]}</span>" if w == "W1" else "") + "</td>" for w in vn) + "</tr>" for v in fn) + "</table></div>")
    H.append("<div style='page-break-before:always'><h3>Wybrany wariant W1 po 10, 20 i 30 latach</h3><table class='plain grid' style='width:77%'><tr><th>po 10 latach</th><th>po 20 latach</th><th>po 30 latach</th></tr>" +
             "".join("<tr>" + "".join(f"<td><img src='{I[f'V{v}_{y_}_W1']}'>" + (f"<span class='cap'>{fn[v]}</span>" if y_ == "10" else "") + "</td>" for y_ in ("10", "20", "30")) + "</tr>" for v in fn) + "</table></div>")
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
    H.append(f"<h1>Bagnówka — ogród, E6 rev. {G.REV}</h1><p class='meta'>{G.DATA} • 14 arkuszy A2, opis, wizualizacje, 17 zestawień CSV • podstawa: E6 rev. H (2026-12-12) i polecenie inwestora z 2026-12-18 (poprawki koordynacji ogród ↔ dom; wymiary budynku wg projektu konstrukcyjnego; te same standardy co dom), PB Z01/A01/A03/A07/A08, PW konstrukcji K-1…K-3, PW IS S-01, PW elektryki rev2</p>")
    zr = O.zasilanie_24v()
    H.append("<h3>Zmiany rev. " + G.REV + " (poprawki koordynacji, 2026-12-18)</h3><ul>"
             f"<li><b>Obrys domu wg projektu konstrukcyjnego.</b> Lica elewacji liczone z modelu domu (rdzeń i ocieplenie wg PW K K-2 + 2 cm warstwy wykończeniowej wg PB). Rev. H brała obrys z PB A01 — leżał do {f1(Polygon(G.BLD_PB_PTS).hausdorff_distance(G.BLD), 0)} mm dalej od domu. Tarasy, chodnik, podest, pergola, grill, skrzynia, rury spustowe i punkty na elewacji przeliczone od nowego lica; tarasik ma teraz {f1((G.Y_S + 19400) / 1000, 2)} m, chodnik przy garażu {f1((G.X_GW + 1420) / 1000, 2)} m.</li>"
             "<li><b>Ściemnianie jak w domu.</b> 12 grup oświetlenia na 3 modułach boneIO ESP Dimmer LED gen2 w RG (PWM, jak LED 24 V w domu). W rev. H grupy miały wyjścia przekaźnikowe, które nie ściemniają. Klawisz scen KL-T na tarasie działa bez sieci.</li>"
             "<li><b>Zasilacze LED wg reguły D2 domu (rev. J).</b> Bez grubych przewodów do opraw: w słupkach SL2–SL4 i przy pergoli zasilacz 24 V IP67 ze wzmacniaczem PWM, z RG tylko sygnał po Cat.6 i 230 V z przekaźnika; "
             f"z RG (zasilacz ZAS-G1) tylko oprawy przy domu, na froncie i w rabacie zach., kable najwyżej 4×1,5 mm². Spadek do najdalszej oprawy najwyżej {f1(max(r['du'] for r in zr), 2)} %. Rev. I prowadziła 24 V z RG do 47 m (YDY 3×6, YKY 4×4).</li>"
             "<li><b>Przepusty przez ściany.</b> Gniazda przy wejściu przesunięte z trzpieni T-0.3/T-0.4, kinkiet EL1 z osi ściany nośnej SW18, dolewka i kable z styków ścian; GN-K2 — przepust przez mur SZ5.</li>"
             "<li><b>Standardy domu.</b> Te same: katalog produktów, barwa i CRI, rezerwy modułów ≥ 30 %, RCD 30 mA, ρ i kryteria spadku napięcia, warstwy i tabelka rysunków (kontrola KT-16).</li></ul>")
    H.append(f"<table class='plain'><tr><td style='width:56%'><img src='{I['V01_10']}' style='width:100%'></td><td><h3 style='margin-top:0'>Zmiany rev. H (2026-12-12)</h3><ul>"
             "<li><b>Front:</b> jedna wielopniowa świdośliwa Lamarcka na przecięciu osi trawnika z linią elewacji garażu, w kwadratowej rabacie 3,0 × 3,0 m. Wygrała z trzema innymi wariantami.</li>"
             "<li><b>Winorośl:</b> 6 krzewów 'Solaris' na stalowym szpalerze przy wschodnim ogrodzeniu. W czasie dojrzewania mają 10,8 h słońca na dobę, a 7,8 h, gdyby obok stanęły domy sąsiadów.</li>"
             f"<li><b>Plon:</b> ok. {WN.crop()[1]:.0f}–{WN.crop()[2]:.0f} kg owoców i {WN.crop()[3]:.0f}–{WN.crop()[4]:.0f} l wina rocznie od 4. roku. Więcej krzewów się nie zmieści bez szkody dla ogrodu.</li>"
             "<li><b>Maliny usunięte,</b> borówki stoją na ich miejscu. Truskawki i trzy skrzynie bez zmian.</li>"
             "<li><b>Rabata wschodnia</b> ciągnie się teraz do warzywnika: kocimiętka, sesleria, szałwia i 'Mops' przed winoroślą.</li></ul></td></tr></table>")
    H.append(T(["Liczba", "Rev. H", f"Rev. {G.REV}"], [["zieleń zimozielona w rabatach ozdobnych", "20 % (37 %)", f"{f1(evg * 100, 0)} % (z częściowo zimozieloną {f1(evs * 100, 0)} %)"], ["powierzchnia biologicznie czynna (wymagane ≥ 40 %)", "49,1 %", f"{f1(pbc / A * 100)} %"],
                                              ["trawnik", "318 m²", f"{f1(lawn, 0)} m²"], ["drzewa / wszystkie sadzonki", "14 / 631", f"14 / {sum(q['plants'].values())}"], ["koszt ogrodu w tle (szacunek)", "506 tys. zł", f"{f1(tc_, 0)} tys. zł"],
                                              ["obrys budynku", "PB A01", "PW konstrukcji (model domu)"], ["oświetlenie: sterowanie", "przekaźniki RG/IO1, zasilacze w słupkach", "3 moduły PWM i 3 zasilacze w RG"]]))
    H.append("<h3>Do Twojej decyzji</h3><ul><li><b>Pies i winogrona.</b> Winogrona są dla psów trujące, a grona wiszą nisko (0,75–0,95 m). Projekt przewiduje siatkę do ziemi od sierpnia i codzienne zbieranie opadłych owoców. Jeśli pies biega po ogrodzie bez nadzoru, lepiej zrezygnować z winorośli.</li><li><b>Światło w pokoju 1.04.</b> Świdośliwa zabierze oknu północnemu ok. 27 % światła nieba po 10 i 38 % po 20 latach. Pokój ma drugie okno od wschodu.</li><li><b>Ostnica 'Pony Tails'</b> może przemarzać (strefa 6–7, Białystok 6a). Zostawiłem ją zgodnie ze zleceniem, w najsłoneczniejszych miejscach. Jeśli nie chcesz ryzyka, od razu wpisz preriowca (Sporobolus heterolepis).</li>"
             f"<li><b>Żywopłot nie zasłoni widoku z piętra</b> przyszłego domu od południa. Do tego musiałby mieć ok. {f1(zmb + .1)} m. Można go kiedyś podnieść, kosztem cienia na rabacie.</li>"
             "<li><b>Szósty grab</b> przy tarasie (od rev. G) zamyka skośny widok sąsiada na jacuzzi.</li></ul>")
    H += viz_pages(I)
    # ---- 2. kompozycja
    H.append(h2("2. Kompozycja i geometria rabat", True) + "<p><b>Zasada: wolny środek, zielone ściany.</b> Ogród składa się z prostokątów, a naturalny charakter dają rośliny, nie falujące brzegi. Krawędzie są proste i załamują się pod kątem 90°, obrzeża ze stali są ukryte w poziomie trawnika.</p>" +
             T(["Rabata", "Głębokość", "Dlaczego"], [
                 ["południowa, przy placu zabaw (1,85 m długości)", "2,2 m", "żywopłot 0,85 + pas serwisowy 0,35 + niskie rośliny"], ["południowa, w osi salonu i jadalni (7,6 m)", "3,0 m", "tylko tu potrzebne są trzy piętra: miskant lub hortensja, szałwia, sesleria; to maksimum ze zlecenia"],
                 ["zachodnia przy narożniku tarasu (4,4 m)", "2,5 m", "osłona jacuzzi od płd.-zach.; ta sama krawędź co w gaju, więc taras i gaj łączy jeden pas zieleni"], ["zachodnia przy garażu i grabach", "1,5 m", "pas trawnika ma tylko 2,4 m"],
                 ["wschodnia, od frontu do warzywnika", "1,5 m", "pas trawnika przy sypialni ma 2,2 m; na końcu pod winoroślą pas grysu 0,61 m"], ["frontowa", "1,8 m", "ograniczają ją zbiornik szczelny i trawnik"], ["pod świdośliwą Lamarcka", "3,0 × 3,0 m", "kwadrat w osi trawnika; po obu stronach zostaje po 2,2 m na koszenie"]]) +
             "<p><b>Sesleria</b> rośnie w rabacie południowej, w gaju, w rabacie wschodniej, w obu zachodnich i pod grabami. <b>Śmiałek</b> został tylko na froncie i dziedzińcu. Z traw zostały cztery gatunki, każdy w swojej roli: dywan (sesleria), front (śmiałek), drugie piętro (miskant), akcent w słońcu (ostnica).</p>")
    # ---- 3. żywopłot
    H.append("<h2>3. Żywopłot i prywatność (E6-09)</h2>" + T(["Gatunek", "Po uformowaniu", "Mróz", "Woda gruntowa", "Światło od północy", "Trujący?", "Tempo i cięcie", "Wynik"], RO.HEDGE_CMP, "s") +
             "<p><b>Wybór: świerk pospolity.</b> Jest rodzimy, nietrujący, mrozoodporny i dobrze znosi wilgotny grunt. Słabe strony: nie odbija ze starego drewna, więc trzeba go ciąć co roku, i w suszę atakują go przędziorki — dlatego ma własne podlewanie (S5).</p>"
             "<p><b>Dostęp.</b> Przed żywopłotem biegnie pas 0,35 m bez roślin. Główne cięcie wypada w drugiej połowie lutego, zaraz po ścięciu traw, kiedy rabata jest pusta. Bok od ogrodzenia (0,25 m od granicy) tnie się z góry, z drabiny, nożycami na wysięgniku.</p>" +
             T(["Co ma być osłonięte", "Widz", "Dom sąsiada od granicy", "Wzrok nad osią żywopłotu", "Żywopłot 2,1 m zasłania?"], [[a, b, f"{c} m", f"{f1(h)} m", "tak" if ok else "nie"] for a, b, c, h, ok in SUN.privacy_south(10) if c == 8]) +
             T(["Jacuzzi od zachodu: zasłonięta część widoku sąsiada", "po posadzeniu", "po 5 latach", "po 10 latach", "po 20 latach"], [
                 ["6 grabów (rev. G)"] + [f"{f1(SUN.privacy_west(y) * 100, 0)} %" for y in RO.YEARS],
                 ["5 grabów (jak w rev. F)"] + [f"{f1(SUN.privacy_west(y, [p for c, p, t in G.TREES if t in ('G1', 'G2', 'G3', 'G4', 'G5')]) * 100, 0)} %" for y in RO.YEARS]]))
    # ---- 4. gaj
    sh_, tg, _ = RB.grove_share()
    H.append("<h2>4. Brzozowy zakątek (E6-10)</h2>" + T(["Roślina", "Orientacyjnie w zleceniu", "W projekcie", "Dlaczego"], [
        ["sesleria jesienna", "50 %", f"{f1(sh_['T6'] * 100, 0)} %", "ściana zachodnia po 10 latach ma tylko 3–5 h pełnego słońca; tam utrzyma się sesleria"], ["ostnica 'Pony Tails'", "30 %", f"{f1(sh_['T7'] * 100, 0)} %", "tylko miejsca najsłoneczniejsze po 10 latach"],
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
             "<h3>Drzewo ozdobne: cztery warianty (E6-13)</h3>" + T(["Kryterium", "W1: jedno, na trawniku", "W2: jedno, w poszerzonej rabacie", "W3: para 'Robin Hill'", "W4: bez drzewa"], FW.compare(), "s") +
             "<p><b>Wybór: W1.</b> Pień stoi na przecięciu osi trawnika z linią elewacji garażu, 2,0 m w bok od osi okna 1.04 i 3,7 m od ściany. Szeroka, lekka korona kontrastuje z trzema wąskimi grabami, a z ulicy do ok. 30. roku się z nimi nie miesza. Układ jest celowo niesymetryczny: drzewo równoważy wysunięty garaż.</p>"
             "<p><b>W2 odpada,</b> bo w rabacie od ulicy nie ma ani jednego miejsca, w którym Lamarcka spełnia wszystkie warunki: korona wrasta w grab F2 i wychodzi nad ulicę. <b>W3</b> mieści się na styk, ale po ok. 17 latach korony się łączą, a lewe drzewo stoi prawie na osi okna. <b>W4</b> zostawia pustą ścianę skrzydła.</p>" +
             T(["Gatunek", "H [m]", "S [m]", "Strefa", "Pokrój", "Ozdoba", "Ocena"], FW.SPECIES, "s") +
             "<h3>Pozostałe rośliny frontu</h3><p>Oś furtka–drzwi, ławka, lilaki, 'Obelisk' i pas lawendy zostały. Po obu stronach dojścia powtarza się ta sama sekwencja: kosodrzewiny przy furtce, potem jednolita grupa hortensji z brzegiem ze śmiałka. Właz zbiornika szczelnego ma wolny dostęp: 2,0 m przerwy w rabacie na wąż.</p>")
    # ---- 7. warzywnik
    H.append("<h2>7. Warzywnik i jagodnik (E6-11)</h2><p><b>Truskawki:</b> skrzynia corten 300 × 80 × 60, 18 sadzonek, po 6 z każdej odmiany. Stoi na nowym pasie żwiru przy zachodniej krawędzi, bo wzdłuż samego pasa technicznego biegną rura deszczowa, dolewka i kabel.</p>"
             "<p><b>Borówki:</b> pięć krzewów co 1,10 m na miejscu malin, w wykopie 0,5 m z kwaśnym podłożem oddzielonym geowłókniną. Owoce zbiera się z trawnika. Maliny, ich druty i ekran korzeniowy zniknęły.</p>" +
             T(["Słońce V–VIII [h na dobę]", "bez nasadzeń", "po 5 latach", "po 10", "po 20", "wymagane", ""], [[nm, *[f1(a + b, 0) for a, b in zip(v, bb)], f"≥ {rq:.0f}" if rq else "—", "OK" if ok else "NIE"] for nm, v, bb, rq, ok in SUN.veg_check()[:5]]) +
             T(["Przejście / dostęp", "Wymagane [m]", "Jest [m]", ""], [[a, ("≤ " if "zasięg" in a else "≥ ") + f1(b, 2), f1(c, 2), "OK" if ok else "NIE"] for a, b, c, ok in W.access()]))
    # ---- winorośl
    Rw, bw = WN.results()
    hh = lambda r, k: [f1(h[0]) for h in r[k]]
    n_, ka, kb, la, lb = WN.crop()
    H.append("<h2>7a. Winorośl (E6-14)</h2><p><b>Jak wybrałem miejsce.</b> Dla sześciu miejsc policzyłem godziny bezpośredniego słońca w strefie gron (0,9 m) w pięciu dniach od maja do września. Model zawiera dom, pergolę, szklarnię, żywopłot, drzewa po 20 latach i dwa możliwe domy sąsiadów.</p>" +
             T(["Miejsce", "21 V", "21 VI", "21 VII", "21 VIII", "21 IX", "VIII–IX", "VIII–IX z domami sąsiadów", "Zabiera warzywom [h/dobę]", "Krzewy", "Ocena"],
               [[f"{k}. {r['name']}", *hh(r, "h"), f1(WN.ripe(r["h"])), f1(WN.ripe(r["nbES"])), ", ".join(f"{q.split()[0]} {f1(v)}" for q, v in r["veg"].items() if v >= .25) or "nic", r["n"], WN.WHY[k]] for k, r in Rw.items()], "s") +
             f"<p><b>Wybór: A, wschodnie ogrodzenie.</b> Najwięcej słońca ma wprawdzie miejsce D, ale szpaler zabrałby tam skrzyniom {f1(Rw['D']['veg']['skrzynie warzywne'])} h słońca na dobę i nie byłoby do niego dojścia. Miejsce A spełnia próg 7–8 h nawet z domami sąsiadów (średnio {f1(WN.ripe(Rw['A']['nbES']))} h; w samym końcu września {f1(Rw['A']['nbES'][4][0])} h).</p>"
             f"<p><b>Odmiana.</b> Suma temperatur aktywnych w Białymstoku to ok. {round(WN.sat()[0], -1):.0f} °C (średnie 1991–2020). Wystarcza to 'Solarisowi' (2200–2350 °C, wino białe), a 'Rondo' potrzebuje już 2450–2550 °C. Zapas jest mały, więc w chłodne lata cukru będzie mniej.</p>"
             f"<p><b>Pojemność i plon.</b> Maksymalnie {n_} krzewów co 1,20 m. Rząd ograniczają hortensje przy sypialni, borówki i sonda SG3. Od 4. roku ok. {ka:.0f}–{kb:.0f} kg owoców, czyli ok. {la:.0f}–{lb:.0f} l wina. To hobby, nie zapas na rok.</p>"
             "<p><b>Konstrukcja.</b> Trzy słupki 60 × 40 w graficie, dwa zastrzały, drut nośny na 0,70 m i trzy pary drutów do 1,70 m. Słupki wbija się na 0,80 m, bo na 0,95 m leży stopa podmurówki. Do krzewów prowadzą trzy płyty w rabacie. Zraszacze nie moczą liści (średnio poniżej 1 % wody trawnika).</p>")
    # ---- 8. nawadnianie
    q1, w1, w4 = N.one_drip()
    H.append("<h2>8. Nawadnianie (E6-05)</h2>" + T(["Sekcja", "Co podlewa", "Rodzaj", "Zakres", "m³/h", "bar", "min", "Kiedy", "m³/dobę"], [[r["sec"], r["name"], r["kind"], r["area"], f1(r["q"], 2), f1(r["need"], 1), f1(r["minutes"], 0), r["every"], f1(r["day"], 2)] for r in secs]) +
             f"<p><b>Dlaczego 6 sekcji.</b> Hydraulicznie wystarczyłaby jedna linia kroplująca ({f1(q1, 1)} m³/h przy pompie {f1(N.PUMP_Q)} m³/h). O podziale decydują rośliny: wspólna linia dawałaby szałwii i ostnicy {f1(w1, 0)} mm tygodniowo zamiast ok. {f1(w4, 0)}, a drzewa i żywopłot potrzebują podlewania rzadko, ale długo. Borówki i winorośl mają w sekcji S6 własne zawory ręczne; winorośl podlewa się tylko przez 2 pierwsze lata i w suszy.</p>" +
             T(["Trawnik", "m²", "Średnio mm/h", "CU", "DU"], [[r[0], f1(r[1], 0), f1(r[2]), f"{f1(r[3] * 100, 0)} %", f"{f1(r[4] * 100, 0)} %"] for r in ev]) +
             f"<p>Dobry wynik to CU ≥ 80 % i DU ≥ 70 %. {len(hs)} zraszacze stoją na krawędziach trawnika, żaden w strefie huśtawki ani zjeżdżalni; woda nie trafia na taras, ściany ani do sąsiada. Sekcja S2 potrzebuje rury PE 40 na pierwszych 25 m — na PE 32 brakowało ciśnienia.</p>"
             f"<p><b>Woda:</b> w szczycie lata ok. {f1(d)} m³ na dobę; zbiornik 6 m³ wystarcza na ok. {f1(days)} dnia, potem dolewka z sieci. Pompa DZ-P {f1(N.PUMP_Q)} m³/h przy {f1(N.PUMP_H)} bar, bez zmian. Sekcja S4 bierze bardzo mało wody, dlatego sterownik otwiera ją razem z S5. Sterowanie i czujniki w Smart Home bez zmian, dochodzą dwa wyjścia.</p>")
    # ---- 9. światło
    ring = O.ring()
    ks = list(O.GROUPS)
    H.append(h2("9. Oświetlenie (E6-06)", True) + f"<table class='plain'><tr><td style='width:37%'><img src='{I['V12_10']}' style='width:100%'><span class='cap'>Widok z góry, scena Przyjęcie, po 10 latach. Świecą oprawy z projektu.</span></td><td>"
             "<p><b>Hierarchia.</b> Najjaśniejsze są pnie brzóz i świdośliwa Lamarcka (450 lm), potem graby (300 lm) i hortensje (200 lm), na końcu miskant, winorośl i grzybki (150 lm). Żywopłot, kosodrzewiny i grab F3 zostają ciemne i dają głębię. Wszystko 2700 K, sceny bez zmian.</p>" +
             T(["Miejsce", "Cel", "Wynik obliczenia", ""], [[a, b, c, "OK" if ok else "NIE"] for a, b, c, ok in O.calc()]) +
             f"<p><b>Olśnienie:</b> dla {len(gl)} reflektorów najmniejszy zapas kąta między wiązką a okiem (okna domu, taras, jacuzzi, palenisko, okna sąsiadów na parterze i piętrze) to {f1(min(r[3] for r in gl), 0)}° przy wymaganych 15°. Na trawniku nie ma opraw.</p>"
             f"<p><b>Rozkład:</b> z salonu widać {len(ring[0][1])} punktów światła, największa przerwa {f1(max(ring[0][2]), 0)}° — przy kompostowniku, celowo.</p></td></tr></table>" +
             T(["Scena", "Kiedy"] + ks + ["W"], [[n, w] + [str(dd.get(k, "–")) for k in ks] + [f1(sum(gp[k] * v / 100 for k, v in dd.items()), 0)] for n, w, dd in O.SCENES]) + "<p>Wartości w %. " + "; ".join(f"{k} — {v[0]}" for k, v in O.GROUPS.items()) + ".</p>")
    # rev. I: sterowanie i zasilanie 24 V wg standardu domu
    H.append("<h3>Sterowanie i zasilanie 24 V (standard domu, reguła D2)</h3><p>LED 24 V ściemnia się w domu modułami PWM boneIO ESP Dimmer LED gen2 w rozdzielnicy, a 230 V — ściemniaczami Shelly Pro Dimmer 2PM. "
             "Ogród jest w całości na 24 V SELV, więc dostał moduły PWM w RG (najwyżej 5 z 8 kanałów — rezerwa ≥ 30 %, jak w domu). Zasilacze stoją wg reguły D2 domu: przy domu, na froncie i w rabacie zach. zasilacz ZAS-G1 w RG i kable 24 V nie grubsze niż 3×2,5 mm² (A); "
             "w słupkach SL2–SL4 i przy pergoli zasilacz lokalny IP67 ze wzmacniaczem PWM (C) — z RG idzie tylko sygnał po Cat.6 i 230 V z RG-Q12 przez przekaźnik. "
             f"Klawisz {O.KLAWISZ['id']} na filarze tarasu {xy(O.KLAWISZ['xy'])}, h {f1(O.KLAWISZ['h'] / 1000, 2)}, jest podłączony do wejść {O.KLAWISZ['wejscia']}: bez sieci i bez Home Assistanta włącza sceny tarasu na tym module (poziom L1). "
             "Sceny czasowe (Zmierzch, Noc) i ruch na podjeździe działają przez LAN (ESPHome), też bez Home Assistanta.</p>" +
             T(["Moduł", "Kanały", "Zajęte", "Prąd stron 1–4 / 5–8 [A]"], [[m["modul"], ", ".join(f"{c} {g}" for g, c in m["kanaly"].items()), f"{m['zajete']}/8 (rezerwa {f1(m['rez'], 1)} %)", f"{f1(m['I'][0], 1)} / {f1(m['I'][1], 1)} ≤ 10"] for m in O.moduly_pwm()], "s") +
             T(["Zasilacz 24 V DC", "Gdzie", "Obwód 230 V", "Grupy", "Obciążenie"], [[f"{z['zasilacz']} {z['Pn']} W", z["miejsce"], z["obwod"], ", ".join(z["grupy"]), f"{f1(z['W'], 0)} W ({f1(z['obc'], 0)} %)"] for z in O.zasilacze()], "s") +
             T(["D2", "Kabel / zasilacz lokalny", "Przewody", "Długość [m]", "Kanały", "ΔU do najdalszej oprawy", "ΔU, gdyby z RG kablem 3×2,5"], [[r["D2"], r["kabel"], r["przewod"], f1(r["L"], 1), ", ".join(r["kanaly"]), f"{f1(r['du'], 2)} %", f"{f1(r['du_rg'], 2)} %"] for r in O.zasilanie_24v()], "s") +
             f"<p>Spadek napięcia liczony od zasilacza (ZAS-G1 w RG albo lokalnego LZ), ρ = {O.RHO} Ω·mm²/m (jak w obliczeniach domu), ostrożnie: przewód wspólny + i przewód kanału na pełny prąd kabla, odejścia do opraw 2 × 2,5 mm² o długości 1,25 × odległość. "
             "Długość kabla w domu: odległość w osiach × 1,2 + 5 m pionów (założenie). Zasilacze: parametry wymagane (24 V DC, klasa II; w RG obciążenie ≤ 80 %, lokalne IP67 ≤ 60 % — zamknięta obudowa na zewnątrz, latem do ok. 60 °C), model do wyboru; prąd rozruchu zasilaczy lokalnych na styku RG/IO1.DO05 do sprawdzenia (ogranicznik albo stycznik); zasilacze lokalne dostępne bez kucia (komora słupka, puszka przy W19). Barwa opraw 2700 K, girlanda 2200 K, CRI ≥ 90 — jak w domu.</p>")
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
             f"<p>Różnica ok. {f1(tc_ - K.COST_G, 1)} tys. zł to szpaler i winorośl. Ceny są szacunkiem, bez ofert.</p>")
    H.append("<h2>12. Harmonogram realizacji</h2>" + T(["Nr", "Kiedy", "Prace", "Warunek"], K.SCHEDULE))
    H.append(h2("13. Zmiany względem rev. G", True) + T(["Co", "Rev. G", "Rev. H", "Dlaczego", "Arkusz"], K.CHANGES, "s"))
    H.append(f"<h2>14. Rejestr zmian międzybranżowych ({len(reg)} pozycji)</h2>" + T(["Nr", "ID", "Element", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5]] for r in reg], "s"))
    H.append(h2("15. Audyt własnej pracy", True) + T(["Kryterium", "Ocena", "Uzasadnienie i słabe strony"], audit(s)))
    H.append("<h2>16. Niepewności i założenia do potwierdzenia</h2>" + T(["Temat", "Co przyjęto i czego nie wiadomo", "Kto / kiedy potwierdzi"], UNCERTAIN))
    H.append(h2("17. Arkusze, pliki i źródła", True) + T(["Nr", "Zawartość", "Teksty / kolizje opisów"], [[n, dd, f"{qa[n][0]} / {qa[n][1]}"] for n, _, dd in SHEETS]) +
             "<p><b>CSV:</b> E6_rosliny, E6_nasadzenia (współrzędne każdej sadzonki), E6_elementy, E6_front_ocena, E6_nawadnianie, E6_zraszacze, E6_oswietlenie, E6_gniazda_krany, E6_bilans, E6_materialy, E6_kosztorys, E6_harmonogram, E6_pielegnacja, E6_front_warianty, E6_winorosl_slonce, E6_zmiany_G_H, E6_rejestr_zmian. "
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
