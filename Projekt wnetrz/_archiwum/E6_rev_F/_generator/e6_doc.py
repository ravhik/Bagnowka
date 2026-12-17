# -*- coding: utf-8 -*-
"""E6 — opis koncepcji ogrodu rev. F (HTML → PDF) + scalenie z arkuszami E6-01…E6-08; CSV: rośliny, elementy, nawadnianie, zraszacze,
oświetlenie, gniazda i krany, rejestr zmian WE/WS/WK. Liczby z modeli e6.py, e6_naw.py, e6_osw.py; wizualizacje nocne z e6_noc.py."""
import csv
import html
import subprocess
from collections import Counter

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter
from shapely.geometry import Point

import e6 as G
import e6_front as FR
import e6_naw as N
import e6_osw as O
import qa_overlap as QA
import src

OUT = src.OUTP
SHEETS = [("E6-01", "E6-01_Plan_zagospodarowania_ogrodu", "Plan zagospodarowania 1:100, wstawka: palenisko później"),
          ("E6-02", "E6-02_Plan_nasadzen", "Plan nasadzeń 1:100"),
          ("E6-03", "E6-03_Sondy_i_sieci", "Sondy PC, deszczówka, woda, kable 1:100"),
          ("E6-04", "E6-04_Detale_ogrodu", "Detale: ogrodzenia, tarasik, taras pod pergolą 1:50, domek gospodarczy z drewutnią i śmietnikiem 1:50, słupek 1:20, LED wnęki 1:20"),
          ("E6-05", "E6-05_Nawadnianie", "Nawadnianie: 4 sekcje, zraszacze tylko na krawędziach trawnika, linie kroplujące 1:100"),
          ("E6-06", "E6-06_Oswietlenie_gniazda_krany", "Oświetlenie równo po obwodzie, sceny, gniazda, słupki, krany, pergola 1:100"),
          ("E6-07", "E6-07_Strefa_wejscia", "Strefa wejścia od furtki do drzwi: plan i dwa przekroje 1:50, kontrola, warianty"),
          ("E6-08", "E6-08_Rosliny_na_froncie", "Rośliny na froncie: ocena Twojej listy, plan 1:50, widok 1:75, kalendarz")]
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
        ("WS", "RZ", "skrzynki rozsączające → płaski drenaż 3 × 5,2 m w żwirze", f"{xy(G.CRATES_OLD.centroid.coords[0])} → {xy(G.CRATES.centroid.coords[0])}",
         f"dno P{f1(R['rz'], 2)}, czyli {f1(R['margin'], 2)} m nad wysoką wodą gruntową (wymagane 0,40); skrzynki h 0,42 nie zachowałyby zapasu"),
        ("WS", "DOL", "dolewka z sieci PE 25", f"trasa {f1(L_(G.DOL_LINE), 0)} m: korytarz zachodni i południowy do ZD", "skutek przeniesienia ZD"),
        ("WS", "linia ogrodowa, SO", "wyjście z 1.14 i studzienka", f"x = 2,20 → x = 0,40; SO {xy(G.SO_OLD)} → {xy(G.SO)}; rev. F: odcinek do SL3 pod chodnikiem (x −0,80)", "w PW IS linia x = 2,20 biegła pod ścianą kuchni (lico x = 2,13); rabata kuchenna zostaje wolna dla lilaka"),
        ("WS", "ZO1", "kran przy drewutni (słupek SL1)", f"{xy(G.ZO_OLD['ZO1'])} → {xy(G.ZO['ZO1'])}", "miejsce wskazane przez inwestora"),
        ("WS", "ZO2", "kran przy grillu (słupek SL3)", f"{xy(G.ZO_OLD['ZO2'])} → {xy(G.ZO['ZO2'])}", "miejsce wskazane przez inwestora; także napełnianie jacuzzi"),
        ("WS", "ZO3", "kran przy szklarni (słupek SL4), deszczówka z pompy DZ-P", f"{xy(G.ZO_OLD['ZO3'])} → {xy(G.ZO['ZO3'])}", "miejsce wskazane przez inwestora; tabliczka „woda nie do picia”"),
        ("WS", "NAW", "studzienka 4 zaworów (rev. D: 8)", f"{xy(G.NAW_OLD)} → {xy(G.NAW)}", "przy zbiorniku, w żwirze; przyłącze sprężarki na zimę"),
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
        ("WE", "SL2", "słupek przy placu zabaw", f"nowy {xy(G.SLUPKI['SL2']['xy'])}: 2 gniazda + zasilacz 24 V", "RG-Q14 (było: GZ04); oprawy z RG-Q12"),
        ("WE", "SL3", "słupek przy grillu", f"nowy {xy(G.SLUPKI['SL3']['xy'])}: 2 gniazda + zasilacz 24 V", "RG-Q14 (było: GZ03); oprawy z RG-Q12"),
        ("WE", "JAC", "zasilanie jacuzzi", f"(9,00; −24,00) → gniazdo 16 A w słupku SL3, {f1(Point(G.SLUPKI['SL3']['xy']).distance(G.TUB) / 1000, 2)} m od brzegu",
         "kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); gniazdo przez osobny wyłącznik 16 A i RCD 30 mA"),
        ("WE", "SL4", "słupek przy szklarni", f"nowy {xy(G.SLUPKI['SL4']['xy'])}: 2 gniazda, zasilanie szklarni, zasilacz 24 V", f"RG-Q14; kabel ok. {f1(kp, 0)} m — przekrój 4 mm² (spadek napięcia)"),
        ("WE", "W19", "pergola", f"{xy((6610, -13630))} → {xy(G.W19)}, h 2,50: L1 silniki dachu, LED, girlanda; L2 rolety ZIP; L3 promiennik 2 kW", "RG-Q07 B16 3P wystarcza; przewód wiatru/deszczu z WS01/WS02"),
        ("WE", "głośniki", "2 głośniki w belce pergoli (nowe)", "kabel 2 × 2,5 z salonu przez przepust przy W19", "decyzja inwestora"),
        ("WE", "EL", "kinkiety elewacji 6 szt.", "→ 4 małe kinkiety w dół: EL1 (13,56; −17,90), EL3 (5,08; −13,79) h 2,00, EL4 (18,20; −7,00) i EL5 (18,20; −10,50) h 2,15; EL2 usunięty",
         "rev. F (uwaga inwestora); EL5 wypada nad jednostką AC-Z — stożek światła pada na jej wierzch; przepusty kabli przed ociepleniem; RG-Q42"),
        ("WE", "LB", "LED nad bramą garażową (nowy)", "profil 5,5 m w nadprożu, 24 V, ściemniany", "RG-Q42; zasilacz w garażu"),
        ("WE", "LW", "LED we wnęce wejściowej (nowy)", "profil 5,3 m w podsufitce +2,30, 12 cm od lameli, 24 V", "RG-Q42; zasilacz w garażu"),
        ("WE", "OG1", "słupki 6 szt.", "→ 2 niskie słupki h 0,60 przed kosodrzewiną przy dojściu + 1 punkt OG4.4 w płycie na końcu chodnika", "żadnych słupków na trawniku; RG-Q42"),
        ("WE", "OG6", "oświetlenie chodnika przy garażu", "3 punkty w płytach (OG4.1–3) → 3 grzybki h 0,50 w rabacie zach.: " + ", ".join(xy(p) for p in G.OG6_XY), "rev. F (uwaga inwestora); RG-Q42, kabel w rabacie x −3,90"),
        ("WE", "OG2", "oprawy rabat 8 szt.", "→ 6 reflektorów traw (OG2: zach., płd., wsch.) + 3 grzybki (OG5), 24 V", "RG-Q12 przez SL2–SL4; rev. E: światło równo po obwodzie ogrodu"),
        ("WE", "OG3", "reflektory drzew 6 szt.", "→ 10 reflektorów na szpilkach 24 V: 3 brzozy, 2 graby przy tarasie, 3 graby frontowe, 2 świdośliwy",
         "RG-Q12 przez SL2–SL3; front RG-Q42; wszystkie w rabatach (w rev. E lampy brzóz stały na korze placu)"),
        ("WE", "K-F", "kabel opraw frontu", "wzdłuż wsch. krawędzi dojścia (x 11,70), do grabów wzdłuż y 5,60; odgałęzienia: pod dojściem do wyspy (K-F2) i do świdośliwy na trawniku (K-F3), rury osłonowe", "rev. F: świdośliwa Lamarcka"),
        ("WE", "SZK", "LED w kalenicy szklarni (nowy)", "3,2 m, 24 V ze słupka SL4", "szklarnia jako lampion"),
        ("WE", "sterowanie", "12 ściemnianych grup", "LB, LW, DOJ, EL, ELW, PG1, PG2, GIR, DRO, DRF, TRA, SZK; 7 scen; OG1–OG3, EL z IO1 (DO03–DO06), reszta na wolnych wyjściach IO1/IO3", "sceny wg E6-06"),
        ("WE", "DZ-P, DZ-S", "pompa i pływak", f"(−4,00; −16,00) → {xy(G.ZD_C)}", f"kable C316, C317: 21 → ok. {f1(kp + 4, 0)} m, pompa 3×4 mm²"),
        ("WE", "NAW", "elektrozawory 24 V AC", f"(−3,00; −19,00) → {xy(G.NAW)}", f"kabel C318: 23 → ok. {f1(kp + 3, 0)} m"),
        ("WE", "GRUNT", "czujnik wilgotności", f"(−3,00; −21,00) → {xy(next(p for k, p, d in G.EPTS if k == 'GRUNT'))}", "środek trawnika głównego, wzdłuż trasy kabli"),
        ("WE", "BW, FT, ZK/FO, SZ", "brama, furtka, złącza, sonda szamba", "położenia wg E6-06 / CSV (bez zmian od rev. C)", "w rev2 położenia robocze")]
    fa, fv, fh = G.fill_volume()
    reg += [
        ("WK", "teren ogrodu", "rzędne PZT", f"ogród nawieziony do P153,88–153,95 (ok. {f1(fv, 0)} m³ nasypu + {f1(fh, 0)} m³ ziemi urodzajnej)",
         "PB: „bez zmian rzędnych terenu na granicy” — uzgodnić z projektantem PB; woda nie może spływać na działki sąsiednie (art. 234 Prawa wodnego)"),
        ("WK", "cokół budynku", "izolacja przeciwwodna i XPS", "do min. +0,30 ponad nowy teren", "teren przy ścianach podniesiony o ok. 0,37 m względem PB"),
        ("WK", "podmurówka oporowa", "ogrodzenie zach., płd., wsch. (ok. 107 m)", "prefabrykaty L h ok. 1,15; 0,5–0,6 m nad terenem sąsiada", "sprawdzenie konstruktora"),
        ("WK", "pergola 10,25 × 4,11", "belka na ścianie kuchni i jadalni nad nadprożami +2,30, naroże salonu, 4 słupy", "konsole termoizolacyjne; stopy 40 × 40 × 90", "w rev. C było 8,05 m; nośność, mostki termiczne, obciążenie śniegiem"),
        ("WK", "pole pod jacuzzi", "płyta C20/25 12 cm pod wspornikami", "obciążenie ≈ 4 kN/m²", "sprawdzenie konstruktora"),
        ("WK", "nadproże bramy i podsufitka wnęki", "bruzda na profil LED 3 × 3 cm + przepust kabla", "przed tynkowaniem", "bez osłabienia nadproża: bruzda tylko w ociepleniu"),
        ("WK", "ZG, szklarnia", "posadowienie", "ZG 6,25 m przy granicy na wkrętach gruntowych (0,65 m od przyłącza wody): domek gospodarczy 2,05, drewutnia 2,20, wiata śmietnika 2,00; szklarnia na cokole, 1,0 m od ZD", "rev. F: nowy podział długości"),
        ("WK", "huśtawka i wieża", "zestaw ogrodowy na kotwach", "podpory ≥ 4,0 m od sondy SG1; belka h 2,10", "kotwy wg producenta, po wykonaniu sond i nasypu")]
    return [(r[0], f"{r[0]}-E6-{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]


G.SITE_JAC = src.SITE["JAC"]

CARE = [("III", "cięcie traw i bylin, hortensje; nawożenie; start robota; przegląd nawadniania po mrozach"),
        ("IV–V", "odchwaszczanie, ściółka; siew i rozsada w skrzyniach i szklarni; uruchomienie NAW; jacuzzi i grill z garażu"),
        ("VI–VIII", "kontrola zraszaczy i linii kroplujących; filtr pompy raz w miesiącu; zbiory"),
        ("IX–X", "nawożenie jesienne; porządki bez cięcia traw; przestawienie reflektorów, jeśli drzewa urosły"),
        ("XI", "opróżnienie linii ogrodowej przez SO, przedmuchanie sekcji; robot, grill i jacuzzi do garażu"),
        ("XII–II", "śnieg z pergoli wg instrukcji producenta, z tarasu i dojścia bez soli (lawenda, iglaki)"),
        ("Rośliny na froncie", "II/III śmiałek; III hortensje; IV i VIII lawenda; V świece kosodrzewiny; VI lilaki po kwitnieniu; VIII graby do 1,6 m szerokości")]
COST = [("nasyp i ziemia urodzajna", 33), ("podmurówka oporowa pod ogrodzeniem ok. 107 m", 37), ("kostka, dojście 1,80, podest, miejsce na ławkę, chodnik (ok. 130 m²)", 34), ("tarasy 72 m² z polem pod jacuzzi", 46),
        ("pergola 10,25 × 4,11 z LED, 3 roletami ZIP, promiennikiem i głośnikami", 115), ("jacuzzi dmuchane, grill", 12), ("ogrodzenie frontowe, brama z napędem, furtka", 45), ("panele 3D ok. 107 m", 14),
        ("śmietnik na 3 pojemniki, drewutnia, domek gospodarczy", 18), ("ławka, 3 donice z roślinami", 5), ("szklarnia, skrzynie, kompostownik, maliny", 13), ("plac zabaw 6,5 × 5,1 (wieża z huśtawką i zjeżdżalnią, kora, obrzeże)", 14),
        ("rośliny (14 drzew, krzewy, kosodrzewina, trawy, lawenda, byliny)", 24),
        ("trawnik ok. 345 m² i robot", 17), ("nawadnianie: 31 zraszaczy, 4 sekcje, linie kroplujące, pompa, sterowanie", 17), ("oświetlenie ogrodu i frontu (oprawy, zasilacze; bez kabli)", 26), ("słupki z gniazdami i kranami (4 szt.)", 6)]
STAGES = [("I — wprowadzenie się", "w ziemi przed nasypem: sondy, solanka, deszczówka ze zbiornikiem, woda do słupków, rury osłonowe kabli, rury pod nawierzchniami; podmurówka, nasyp; "
           "kostka, dojście, podest, chodnik; ogrodzenie z bramą; LED we wnęce i nad bramą (bruzdy przed tynkiem); trawnik z siewu"),
          ("II — rok 1–2", "taras, pergola, śmietnik z drewutnią, słupki SL, nawadnianie, drzewa z reflektorami, front wg E6-08 (jesień), ławka"),
          ("III — rok 2–4", "jacuzzi, plac zabaw z huśtawką i brzozami, szklarnia z warzywnikiem, rabaty, donice, światło traw i grzybki")]


def main():
    s = G.summary()
    hs = N.build()
    secs, ev, wat = N.sections(hs)
    qa = {}
    for num, *_ in SHEETS:
        f = src.GEN / "out" / f"{num}.dxf"
        t, tt, ts, tl = QA.check(f)
        qa[num] = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(f)))
    reg = register()
    cnt = Counter(p[0] for p in G.plantings())

    def wcsv(name, head, rows):
        with open(OUT / "CSV" / name, "w", encoding="utf-8-sig", newline="") as fh_:
            w = csv.writer(fh_, delimiter=";")
            w.writerow(head)
            w.writerows(rows)
    wcsv("E6_rosliny.csv", ["Kod", "Łacina", "Nazwa polska", "Warstwa", "Wielkość przy sadzeniu", "H docelowa [m]", "Szer. [m]", "Rozstaw [m]", "Szt.", "Woda gruntowa", "Mróz (USDA)", "Uwagi"],
         [[c, sp[0], sp[1], sp[2], sp[3], f1(sp[4]), f1(sp[5]), f1(sp[6], 2), cnt.get(c, 0) + G.POT_PLANTS.get(c, 0), sp[7], sp[8], sp[9]] for c, sp in G.PLANTS.items()])
    front = FR.assess()
    wcsv("E6_front_ocena.csv", ["Roślina", "Gdzie", "Szt. na froncie", "Słońce V–VIII", "Słońce 21 IX", "Wynik", "Warunek"], front)
    wcsv("E6_elementy.csv", ["Nr", "Element", "Wymiary", "Materiał / uwagi"], [(n, t, d, m) for n, t, d, m, _ in G.ELEMENTS])
    wcsv("E6_nawadnianie.csv", ["Sekcja", "Zakres", "Rodzaj", "Powierzchnia", "Przepływ [m³/h]", "Ciśnienie [bar]", "Czas [min]", "Kiedy"],
         [(r["sec"], r["name"], r["kind"], r["area"], f1(r["q"], 2), f1(r["need"], 1), f1(r["minutes"], 0), r["every"]) for r in secs])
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
    pod = OUT / "Podglad"
    for num, name, _ in SHEETS:
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=90).save(str(pod / f"{name}.png"))
    import shutil
    IMG = {"taras": "E6_noc_taras.jpg", "front": "E6_noc_front.jpg", "plan": "E6_noc_plan.jpg"}
    for v in IMG.values():
        shutil.copy(src.GEN / "out" / v, pod / v)
    img = lambda k, w: f"<img src='{IMG[k]}' style='width:{w}'>"

    rows, A, pbc, tot = s["pbc"]
    pr, pp = s["probes"]
    R = s["rain"]
    lay = s["layout"]
    d, days, mins = N.water_day(secs)
    reach = s["reach"]
    fa, fv, fh = s["fill"]
    gl = O.glare()
    gp = O.group_power()
    H = [STYLE]
    ring = O.ring()
    ent = G.entry_check()
    H.append("<h1>Bagnówka — E6 rev. F: koncepcja ogrodu</h1><p class='meta'>2026-12-12 • 8 arkuszy A2 (nowy: E6-08 rośliny na froncie), opis, wizualizacje nocne • "
             "podstawa: Twoje uwagi naniesione na PDF rev. E („drobne zmiany”) i lista roślin na front, PB Z01/A01/A07, PW IS S-01, PW elektryki rev2</p>")
    gaps = {nm: (max(g), len(a_)) for nm, a_, g in ring}
    lux_path = next(c for a, b, c, ok in O.calc() if "OG6" in a and "chodnik" in a)
    H.append("<h2>Twoje uwagi na PDF-ie i co z nimi zrobiłem</h2>" + T(["Strona PDF", "Uwaga", "Rozwiązanie", "Arkusz"], [
        ["4, 21", "Skreślone 3 punkty w chodniku przy garażu, zaznaczone 3 miejsca w rabacie", f"3 grzybki OG6 h 0,50 w rabacie zachodniej, między parami hortensji. Uwaga: lampy są 3 m od chodnika, więc na płytach zostaje {lux_path} — widać krawędź i kierunek, "
         "ale nie jest to światło do pracy. Punkt OG4.4 na końcu chodnika zostaje.", "E6-06"],
        ["4, 17, 21", "Kinkiety na ścianie wschodniej", "2 małe kinkiety świecące w dół, symetrycznie po obu stronach okna 1.05 (h 2,15). Południowy wypada nad jednostką klimatyzacji.", "E6-06"],
        ["17, 21", "Kinkiety od ogrodu; EL2 skreślony", "Zostaje EL1 między salonem a sypialnią, nowy EL3 na lamelach między drzwiami kuchni a jadalnią, nad gniazdem GN-T. EL2 usunięty.", "E6-06, E6-04"],
        ["4, 17", "Trzy drzewa wokół placu zabaw, płytszy plac", "Brzozy stoją tam, gdzie je zaznaczyłeś: dwie od zachodu, jedna od południa. Południowa krawędź placu cofnięta o 0,9 m, za nią rabata.", "E6-01, E6-02"],
        ["17", "Musi być huśtawka", f"Huśtawka przy wieży (deska albo bocianie gniazdo Ø 1,0). Huśta się wschód–zachód, między drzewami. Potrzebuje ±{f1(G.SWING_R / 1000, 2)} m wolnego miejsca, dlatego plac ma teraz 6,5 × 5,1 m: 0,5 m doszło od wschodu.", "E6-01"],
        ["17", "Krzaczek i nasadzenia przed oknem kuchni", "Lilak 'Palibin' na pniu, trochę na lewo od osi okna, żeby nie zasłaniał ogrodu. Na wprost niska kosodrzewina (zielona zimą), bliżej szyby lawenda, od chodnika zioła. "
         "Wodę i kabel do grilla przełożyłem pod chodnik, żeby nic nie biegło pod krzewem.", "E6-02, E6-03"],
        ["17", "Ławka zamiast stojaka na rowery", "Ławka 1,6 m plecami do dwóch lilaków, przodem do drzwi. Żywopłot, który zasłaniał rowery, usunięty.", "E6-07"],
        ["17", "Może jakieś donice", "Tak: 3 donice 50 × 50 × 60 w zaznaczonych miejscach. Środkowa przesunięta o 0,9 m na zachód, żeby nie stała w wyjściu z salonu. W środku kosodrzewina i lawenda — zimują na zewnątrz.", "E6-01"],
        ["16", "Stacja robota w rabacie", "Przesunięta o 0,75 m na zachód; trawnik przy garażu jest teraz czystym prostokątem.", "E6-01"],
        ["18", "Śmietniki tylko na zmieszane, papier i plastik; większa drewutnia z domkiem", "Wiata 2,0 m na 3 pojemniki, drewutnia 2,2 m (4,0 mp), domek gospodarczy 2,05 × 1,2 m z drzwiami 1,4 m (była szafa 0,95 m). Całość nadal 6,25 m, bo przy granicy wolno 6,5 m. "
         "Szkło i bio też trzeba segregować: bio do kompostownika, na szkło półka w domku — sprawdź zasady odbioru w Białymstoku.", "E6-01, E6-04"],
        ["21, 22", "Gniazdo GN-W2 na ścianę boczną", "Naprzeciw GN-W1, ta sama wysokość.", "E6-06, E6-07"]], "s") +
        "<p><b>Rośliny na froncie:</b> wszystkie osiem z Twojej listy się mieści — ocena w rozdz. 9 i na arkuszu E6-08.</p>"
        "<h3>Do potwierdzenia</h3><ul><li><b>Graby zamiast sosen.</b> Grab 'Fastigiata' z listy zajął miejsce 6 sosen kolumnowych, które wcześniej wybrałeś. Zimą front będzie mniej zielony: zostaje kosodrzewina i pełne ogrodzenie.</li>"
        "<li><b>Cięcie grabów.</b> 'Fastigiata' wymaga cięcia raz w roku. Bez cięcia lepsza jest bardzo podobna, węższa odmiana 'Frans Fontaine' — ta sama, która rośnie przy tarasie.</li></ul>")
    H.append("<h2 style='page-break-before:always'>1. Ogród wieczorem</h2><p><b>Z tarasu na ogród, scena Kolacja.</b> Widok poglądowy: światło policzone z tych samych opraw, kierunków i ściemnień co na E6-06, "
             "bez cieni i odbić. Meble i rośliny są umowne.</p>" + img("taras", "100%") + "<ul>"
             "<li><b>Brzozy wokół placu zabaw</b> — trzy reflektory w rabacie. Białe pnie widać ze stołu, z jacuzzi i z salonu.</li>"
             "<li><b>Trawy</b> — sześć małych reflektorów: w rabacie zachodniej, trzy w południowej i dwa we wschodniej. Wiązki idą wzdłuż rabat, nie w stronę sąsiadów.</li>"
             "<li><b>Szklarnia</b> — delikatny LED w kalenicy, świeci jak lampion w głębi ogrodu.</li>"
             "<li><b>Taras</b> — LED w belkach i dwa reflektory na stół z boku, żeby nie świeciły w oczy. Na przyjęcia girlanda.</li></ul>")
    H.append("<p style='page-break-before:always'><b>Od furtki na drzwi, scena Zmierzch</b> (stoisz w furtce, w osi dojścia)</p>" + img("front", "100%") + "<ul>"
             "<li><b>Wnęka</b> — LED w podsufitce muska drewniane lamele, drzwi i doświetle. Przed przeszkleniem nic już nie stoi.</li>"
             "<li><b>Dziedziniec</b> — świdośliwa 'Obelisk' na tle ślepej ściany garażu, podświetlona od dojścia; z prawej widać światło nad bramą garażu.</li>"
             "<li><b>Trawnik frontowy</b> (z lewej) — świdośliwa Lamarcka z reflektorem w kręgu ściółki.</li>"
             "<li><b>Aleja</b> — dwa niskie słupki stoją przed kosodrzewiną, więc hortensje ich nie zasłonią. Za lilakami z lewej stoi ławka.</li></ul>")
    H.append(f"<table class='plain' style='page-break-before:always'><tr><td style='width:45%'><b>Plan nocny, scena Przyjęcie</b><br>{img('plan', '100%')}</td><td>"
             "<p><b>Zasada.</b> Światło pada na to, na co się patrzy, a źródła są schowane. Trawnik zostaje ciemny, więc ogród wydaje się głębszy.</p><ul>"
             "<li><b>Graby:</b> podświetlone dwa z pięciu przy tarasie (G3, G5) — dalej od siedzisk; przy ślepej ścianie sypialni nie ma drzew ani reflektorów.</li>"
             "<li><b>Rabata przy garażu:</b> trzy grzybki między hortensjami (OG6).</li>"
             "<li><b>Grzybki przy domu i placu:</b> w rabacie przed kuchnią i dwa przy placu zabaw, gdzie później będzie palenisko.</li>"
             "<li><b>Kinkiety:</b> dwa od ogrodu (EL1, EL3) i dwa na ścianie wschodniej (EL4, EL5), wszystkie świecą tylko w dół.</li>"
             "<li><b>Front:</b> graby F1, F3 i F4, świdośliwa na dziedzińcu i na trawniku.</li>"
             "<li>Reflektory są na szpilkach i na 24 V: możesz je sam przestawić, gdy drzewa urosną.</li></ul><p><b>Kontrola natężenia</b></p>" +
             T(["Miejsce", "Cel", "Wynik obliczenia", ""], [[a, b, c, "OK" if ok else "NIE"] for a, b, c, ok in O.calc()]) +
             f"<p><b>Olśnienie.</b> Dla każdego z {len(gl)} reflektorów drzew i traw policzyłem kąt między krawędzią wiązki a okiem widza: w oknach domu, na tarasie, w jacuzzi, przy przyszłym palenisku "
             f"oraz w oknach sąsiadów na parterze i piętrze. Najmniejszy zapas to {f1(min(r[3] for r in gl), 0)}° (wymagane 15°).</p>"
             f"<p><b>Oprawy na trawniku:</b> {'brak' if not O.lamps_not_on_lawn() else ', '.join(O.lamps_not_on_lawn())}. O 22:30 wszystko gaśnie, dojścia świecą tylko na ruch.</p></td></tr></table>")
    H.append("<h3>Rozkład świateł roślin widzianych z domu i tarasu</h3>" + T(["Skąd", "Punktów", "Azymuty [°]", "Odstępy między sąsiednimi [°]"],
             [[nm, len(a_), " ".join(f1(x, 0) for x, _ in a_), " ".join(f1(x, 0) for x in g)] for nm, a_, g in ring]) +
             "<p>Przesunięte brzozy nie zepsuły równowagi: z salonu największa przerwa to nadal " + f1(gaps[ring[0][0]][0], 0) + "°. Skupienie przy placu zabaw jest celowe — to główny akcent widoku.</p>")
    ks = list(O.GROUPS)
    H.append("<h3>Sceny</h3>" + T(["Scena", "Kiedy"] + [f"{k}" for k in ks] + ["W"],
                                  [[n, w] + [str(dd.get(k, "–")) for k in ks] + [f1(sum(gp[k] * v / 100 for k, v in dd.items()), 0)] for n, w, dd in O.SCENES]) +
             "<p>Wartości w %. " + "; ".join(f"{k} — {v[0]}" for k, v in O.GROUPS.items()) + ".</p>")
    H.append("<h2>2. Strefa wejścia: od furtki do drzwi (E6-07)</h2>"
             "<p><b>Co się zmieniło.</b> Układ z rev. E zostaje: dojście 1,80 m w osi drzwi, podest 2,3 m, dziedziniec przy ścianie garażu. Zamiast stojaka na rowery jest ławka 1,6 m: za plecami ma dwa lilaki 'Palibin', "
             "przed sobą 1,1 m wolnych płyt i widok na drzwi oraz świdośliwę. Gniazdo GN-W2 przeszło na ścianę boczną, więc tylna ściana z lamelami zostaje czysta. Kanalizacja do szamba przesunięta o 0,2 m, żeby lilaki miały 1,0 m od rury.</p>"
             "<p><b>Sekwencja.</b> (1) Furtka w osi drzwi — od progu widać cel, nocą świecą lamele wnęki. (2) Aleja ok. 6 m: 'Strong Annabelle' na zmianę z kosodrzewiną, śmiałek przy płytach. "
             "(3) Otwarcie przy linii garażu: z prawej połączenie 1,5 m z podjazdem, z lewej ławka. (4) Dziedziniec: świdośliwa 'Obelisk' na tle ślepej ściany garażu. (5) Podest 5,4 × 2,3 m pod podsufitką, odwodnienie liniowe przy progu.</p>" +
             T(["Kontrola (z modelu)", "Wymagane", "Jest", "Wynik"], [[a_, b_, c_, "OK" if ok else "NIE"] for a_, b_, c_, ok in ent]) +
             T(["Rozważony wariant", "Dlaczego nie"], [
                 ["Ławka we wnęce, pod podsufitką", "Suche miejsce, ale zasłania doświetle albo okno O3 i przeszkadza skrzydłu drzwi 1,03 m."],
                 ["Ławka przy ścianie garażu", "Ślepa ściana jest najlepszym tłem dla świdośliwy i jej cienia."],
                 ["Ławka przodem do dojścia", "Plecami do otwartego trawnika i wiatru; kolana wchodzą na trasę do drzwi."],
                 ["Świdośliwa Lamarcka na dziedzińcu zamiast 'Obelisk'", "Korona 4–5 m, a do ściany jest 0,9 m; owoce brudziłyby płyty przed drzwiami."]]) +
             "<p><b>Materiały.</b> Płyty betonowe 120 × 60 × 8 jasnoszare, w poprzek dojścia w półwiązaniu, ten sam raster na podeście i pod ławką; obrzeża ukryte; spadek 3 % do furtki i 1 % w poprzek do rabaty; "
             "odwodnienia liniowe przy progu i przy furtce. Śnieg trafia na rabaty po obu stronach. Wąż wozu asenizacyjnego idzie nad ogrodzeniem w osi włazu szamba — między grabami F2 i F3 są 2 m obsadzone tylko śmiałkiem.</p>")
    H.append("<h2>3. Gniazda, krany i pergola</h2>" + T(["Słupek", "Gdzie", "Gniazda", "Kran"], [[k, v["name"], v["sock"], f"{v['tap']} — {v['water']}" if v["tap"] else "—"] for k, v in G.SLUPKI.items()]) +
             f"<p>Słupki h 0,60 stoją w rabatach i w żwirze, żaden na trawniku. Kosiarka na przewodzie 25 m sięga każdego miejsca trawnika (najdalszy punkt jest {f1(reach[0], 0)} m od gniazda). Stacja robota stoi przy słupku SL1.</p>" +
             T(["Gniazdo na elewacji", "Opis"], [[k, dd] for k, p, dd in G.GN]) +
             "<p><b>Pergola.</b> Puszka W19 w belce przy domu, trzy fazy: L1 silniki dachu, LED i girlanda; L2 rolety ZIP; L3 promiennik 2 kW między stołem a kanapą. Rolety są od zachodu (przy jacuzzi) i w dwóch modułach od południa. "
             "Moduł przy kanapie zostaje otwarty, bo tędy wychodzi się z jadalni do ogrodu; kabel do rolety będzie w rezerwie. Przy wietrze i deszczu stacja pogodowa podnosi rolety.</p>"
             f"<p><b>Jacuzzi i prąd.</b> Gniazdo jacuzzi jest {f1(Point(G.SLUPKI['SL3']['xy']).distance(G.TUB) / 1000, 2)} m od brzegu (wymagane 2,0 m). Belki pergoli mają spód na 2,55–2,57 m, więc LED i silniki są ponad strefą 1 (2,50 m); w module z jacuzzi tylko 24 V.</p>")
    H.append(f"<h2>4. Nawadnianie — 4 sekcje, {len(hs)} zraszaczy</h2>"
             "<p><b>Co zmieniłem.</b> Przesunąłem dwa zraszacze do nowych narożników placu zabaw. Żaden nie stoi w strefie huśtawki ani zjeżdżalni. Lawenda wzdłuż podjazdu nie jest podlewana — inaczej by gniła. "
             "Układ 4 sekcji bez zmian: dwie trawnikowe, rabaty z drzewami i warzywnik.</p>" +
             T(["Sekcja", "Co podlewa", "Rodzaj", "Pow.", "m³/h", "bar", "min", "Kiedy"], [[r["sec"], r["name"], r["kind"], r["area"], f1(r["q"], 2), f1(r["need"], 1), f1(r["minutes"], 0), r["every"]] for r in secs]) +
             "<p><b>Jak dobrałem zraszacze.</b> Dysze rotacyjne (np. Hunter MP Rotator) leją wolno, ok. 10 mm/h, i mają ten sam opad przy każdym łuku i zasięgu. Policzyłem opad na siatce co 20 cm i przesuwałem zraszacze, "
             "aż trawnik był podlany równo, z twardym zakazem wody na tarasie, ścianach i za ogrodzeniem.</p>" +
             T(["Trawnik", "m²", "Średnio mm/h", "CU", "DU", "Najsuchsze miejsce mm/h"], [[r[0], f1(r[1], 0), f1(r[2]), f"{f1(r[3] * 100, 0)} %", f"{f1(r[4] * 100, 0)} %", f1(r[5])] for r in ev]) +
             f"<p>Za dobry wynik uważa się CU ≥ 80 % i DU ≥ 70 %. To wynik modelu bez wiatru, z liniowym spadkiem opadu do końca zasięgu; po montażu trzeba go sprawdzić kubeczkami. "
             f"{f1(wat['lawn'] / wat['total'] * 100, 0)} % wody z dysz trafia na trawnik, reszta na brzeg rabat i żwir.</p><ul>"
             f"<li><b>Woda:</b> w szczycie lata ok. {f1(d)} m³ na dobę. Zbiornik 6 m³ wystarcza na ok. {f1(days)} dnia, potem uzupełnia go wodociąg (DOL).</li>"
             f"<li><b>Pompa DZ-P:</b> {f1(N.PUMP_Q)} m³/h przy {f1(N.PUMP_H)} bar. W projekcie sanitarnym było 3,6 m³/h przy 3 bar — za niskie ciśnienie dla dysz.</li>"
             f"<li><b>Godziny:</b> start o 3:30, ok. {f1(mins, 0)} min na dobę. Trawa schnie rano, a podlewanie nie koliduje z robotem ani z wieczorem na tarasie.</li>"
             "<li><b>Wąskie pasy</b> (2,4 m przy garażu, 2,2 m przy sypialni): dwa rzędy na mijankę co ok. 4,2 m. Jeden rząd dawał w symulacji tylko 68–70 % równomierności.</li>"
             "<li><b>Rabaty i drzewa (S3):</b> jedna sekcja kroplująca 1,6 l/h co 40 cm, przy pniach dodatkowa pętla; rabata przed kuchnią z zaworkiem ręcznym. Donice mają zasobnik wody.</li>"
             "<li><b>Zima:</b> przyłącze sprężarki w studzience przy szklarni, przedmuchanie sekcji po kolei.</li></ul>")
    H.append("<h2>5. Deszczówka i sieci</h2>"
             f"<p>Dach odprowadzają dwa kolektory, wschodni ({f1(R['la'], 0)} m) i zachodni ({f1(R['lb'], 0)} m). Schodzą się przed tarasikiem i wchodzą do zbiornika przy szklarni. Wszystkich rur jest {f1(R['total'], 0)} m zamiast {f1(R['total_old'], 0)} m. "
             "W zamian woda jest tam, gdzie jej potrzebujesz, a rury nie idą pod podjazdem ani pod drzewami. Właz, zawory i słupek stoją w pasie żwirowym przy warzywniku.</p>"
             f"<p><b>Poziomy:</b> start P{f1(R['z0'], 2)}, wlot do zbiornika P{f1(R['inlet'], 2)} przy spadku 1 %. Wysoka woda gruntowa jest na ok. P{f1(R['gw'], 2)}, dlatego skrzynki rozsączające zamieniłem na płaski drenaż: "
             f"jego dno jest {f1(R['margin'], 2)} m nad wodą (wymagane 0,40 m). Zbiornik trzeba zakotwić przeciw wyporowi.</p>"
             "<p><b>Znaleziony błąd PW IS:</b> linia ogrodowa (x = 2,20) biegła pod ścianą kuchni. Teraz wychodzi z pomieszczenia technicznego przy x = 0,40.</p>" +
             T(["Kryterium sond S-01", "Wymagane [m]", "SG1", "SG2", "SG3", "Wynik"], [[nm, f1(v[0][1])] + [f1(dd) for dd, _, _ in v] + ["OK" if all(o for _, _, o in v) else "NIE"] for nm, v in _group(pr).items()] +
               [[f"rozstaw {k}", "8,0", f1(dd, 2), "", "", "OK" if ok else "NIE"] for k, dd, ok in pp]))
    pl, fire = s["play"]
    H.append("<h2>6. Taras, plac zabaw, bilans</h2>" + T(["Kontrola odstępów", "Wymagane [m]", "Jest", "Wynik"], [[a, b, c, "OK" if ok else "NIE"] for a, b, c, ok in lay]) +
             "<p><b>Plac zabaw (strefy wg PN-EN 1176):</b> " + "; ".join(f"{esc(n)} — {'OK' if ok else 'NIE'}, {esc(t)}" for n, ok, a, t in pl) +
             ". Wieża i huśtawka to jeden zestaw ogrodowy (EN 71-8), dlatego ich strefy stykają się od południa — wieża ma z tej strony balustradę bez wyjścia. Huśtawkę widać z salonu, z sypialni i z kanapy; od stołu, z jacuzzi i z drzwi jadalni częściowo zasłania ją wieża, dlatego balustrada ma być ażurowa. Na placu publicznym te strefy nie mogłyby się nakładać."
             f" <b>Palenisko później:</b> misa ogniowa {f1(fire[0])} m od pni brzóz, {f1(fire[1])} m od domu, {f1(fire[2])} m od granicy.</p>")
    agg = {}
    for k, a, t in rows:
        agg["biologicznie czynna" if t == "tak" else k] = agg.get("biologicznie czynna" if t == "tak" else k, 0) + a
    H.append(T(["Pozycja", "m²", "%"], [[k, f1(a), f1(a / A * 100)] for k, a in agg.items()]) + f"<p>Powierzchnia biologicznie czynna {f1(pbc / A * 100)} % (wymagane ≥ 40 %). Nasyp ok. {f1(fv, 0)} m³ piasku i {f1(fh, 0)} m³ ziemi urodzajnej — bez zmian od rev. C.</p>")
    H.append("<h2>7. Nawierzchnia tarasu: gres czy deska kompozytowa</h2>" + T(["", "Gres 2 cm 60 × 120", "Deska kompozytowa (pełna, z osłoną)"], [
        ["Grill i tłuszcz", "nie plami się, odporny na żar", "tłuszcz zostawia ślady, żar topi powierzchnię — pod grillem i tak płyta gresowa"],
        ["Jacuzzi", "duży ciężar przenoszą wsporniki co 30 cm", "legary co 30 cm; woda stojąca pod pokrywą odbarwia"],
        ["Słońce (płd.)", "nagrzewa się, ale oddaje ciepło szybciej; jasny kolor wystarcza", "ciemna deska w upał parzy w stopy; jasna mniej"],
        ["Boso, zimą", "chłodniejszy, R11 nie ślizga się", "przyjemniejsza, cieplejsza w dotyku"],
        ["Trwałość i ruch", "stały wymiar, kolor się nie zmienia", "pracuje 3–5 mm na metr, po roku lekko jaśnieje"],
        ["Dostęp do rur pod tarasem", "podnosi się jedną płytę", "odkręca się kilka desek"]]) +
             "<p><b>Rekomenduję gres</b>, bo na jednym tarasie są grill i jacuzzi. Obie nawierzchnie leżą na tych samych wspornikach i w tym samym poziomie, więc wybór możesz odłożyć do zakupu. "
             "Jeśli wolisz wygląd drewna, jest też gres drewnopodobny.</p>")
    H.append("<h2>8. Elementy (numery z E6-01)</h2>" + T(["Nr", "Element", "Wymiary", "Materiał / uwagi"], [[n, t, dd, m] for n, t, dd, m, _ in G.ELEMENTS], "s"))
    H.append("<h2 style='page-break-before:always'>9. Rośliny</h2><h3>Twoja lista na front: wszystkie osiem pasuje, trzy z warunkiem</h3>" +
             T(["Roślina", "Gdzie", "Szt.", "Słońce V–VIII", "Słońce 21 IX", "Pasuje?", "Warunek / dlaczego tak"], front) +
             "<p>Godziny słońca policzyłem z bryły domu wg PB, przy czystym niebie i wolnym horyzoncie, bez drzew i domów sąsiadów. Front leży od północy, ale dom jest niski, więc latem ma prawie pełne słońce. "
             "Wyjątek to dziedziniec przy ścianie garażu: rośnie tam śmiałek, a nie lawenda.</p>"
             "<p><b>Co zeszło z planu:</b> " + "; ".join(f"{a} → {b}" for a, b in FR.OUT_PLAN) + ".</p><h3>Wszystkie rośliny w ogrodzie</h3>" + T(["Kod", "Gatunek", "Warstwa", "Sadzenie", "H × S docel. [m]", "Rozstaw [m]", "Szt.", "Woda gruntowa", "Mróz (USDA)", "Uwagi"],
                                       [[c, f"<span>{esc(sp[1])}</span><br><i>{esc(sp[0])}</i>", sp[2], sp[3], f"{f1(sp[4])} × {f1(sp[5])}", f1(sp[6], 2), f"{cnt.get(c, 0)} + {G.POT_PLANTS[c]} do donic" if c in G.POT_PLANTS else cnt.get(c, 0), sp[7], sp[8], sp[9]] for c, sp in G.PLANTS.items()], "s") +
             "<p>Bez roślin silnie trujących. Lawenda i hortensje mogą podrażnić żołądek psa po zjedzeniu większej ilości. <b>Poprawka:</b> szczypiorek jest dla psa szkodliwy, a w rev. E był w rabacie na ziemi — "
             "przeniosłem go do skrzyń warzywnych. Drzewa stoją co najmniej 4 m od sond; brzozy ok. 2 m od granic, koronę od strony sąsiada trzeba prześwietlać.</p>")
    H.append("<h2>10. Kolizje i koordynacja</h2>" + T(["Element", "Sieć / obiekt", "Odległość [m]", "Rozwiązanie"], [[a, b, f1(dd, 2), r] for a, b, dd, r in s["k12"]], "s"))
    tot_c = sum(c for _, c in COST)
    H.append("<h2>11. Etapy, pielęgnacja i koszt w tle</h2>" + T(["Etap", "Zakres"], STAGES) + T(["Miesiąc", "Prace"], CARE) +
             T(["Pozycja", "tys. zł brutto, orientacyjnie"], [[k, v] for k, v in COST] + [["RAZEM (bez kabli i instalacji PW IS)", tot_c]]) +
             f"<p>Rev. E: ok. 464 tys. Teraz ok. {tot_c} tys.: doszły huśtawka, ławka, donice, 2 kinkiety i większy domek. Największą pozycją zostaje pergola. Kwoty są szacunkiem, pełny plan etapów będzie w E7.</p>")
    H.append(f"<h2>12. Rejestr zmian dla innych branż ({len(reg)} pozycji)</h2>" + T(["Nr", "ID", "Element", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5]] for r in reg], "s"))
    H.append("<h2>13. Arkusze i pliki</h2>" + T(["Nr", "Zawartość", "Teksty / kolizje opisów"], [[n, dd, f"{qa[n][0]} / {qa[n][1]}"] for n, _, dd in SHEETS]) +
             "<p><b>Skala wydruku.</b> PDF-y arkuszy do rev. E włącznie miały rysunek pomniejszony do 97,6 % (arkusz opisany 1:100 miał naprawdę 1:102,4). Od rev. F arkusze E6 są w dokładnej skali, jeśli drukujesz bez dopasowania do strony. "
             "Wymiary w liczbach i pliki DWG były dobre.</p><p>CSV: E6_rosliny, E6_front_ocena, E6_elementy, E6_nawadnianie, E6_zraszacze (położenie, łuk i zasięg każdej dyszy), E6_oswietlenie (kierunek każdego reflektora), E6_gniazda_krany, E6_rejestr_zmian. "
             "Rev. A–E w _archiwum.</p></body></html>")
    hp = src.GEN / "out" / "E6_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E6_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf-no-header", "--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wr = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        wr.add_page(p)
    for num, name, _ in SHEETS:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            wr.add_page(p)
    with open(OUT / "E6_ogrod.pdf", "wb") as f:
        wr.write(f)
    print(f"opis {n} str. + {len(SHEETS)} arkusze; QA {qa}; rejestr {len(reg)} (WE {sum(r[0] == 'WE' for r in reg)}, WS {sum(r[0] == 'WS' for r in reg)}, "
          f"WK {sum(r[0] == 'WK' for r in reg)}); PBC {f1(pbc / A * 100)} %; koszt {tot_c} tys.")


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
</style></head><body>"""

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
