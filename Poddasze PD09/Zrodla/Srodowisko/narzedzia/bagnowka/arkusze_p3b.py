# -*- coding: utf-8 -*-
"""Arkusze koncepcji P3 (A2), część 2: P3-06 wspólne rozwinięcie i materiały A/B, P3-07 kącik kawowy i lodówka, P3-08 robot w kontekście jadalni, P3-09 spiżarnia, P3-10 sterowanie."""
from shapely import affinity
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from .arkusze import WID, _rozw
from .arkusze_kuchnia import uwagi
from .arkusze_p2 import DEK, NP, b, plan, wstaw
from .arkusze_p2b import przek
from .arkusze_p3 import alt, ark, mini, mod, przecinek, sc

WID["Kp"] = ("Kącik kawowy i lodówka", (2635, -8975), 0, 2900, 800, (240, 0), ("KA-6", "KA-BL1", "KA-BL2", "KA-COK"))
WID["Tp"] = ("Stały panel", (5400, -8975), 0, 1200, 700, (0, 0), ())
PION = (3780, 4720, 5520, 5880, 6480, 7080, 7680, 8280, 8880, 9280)


def X(*v):
    return [q - NP[0] for q in v]


def _bez_frezu(q):
    return True


# ================================================================= P3-06
def p06(m):
    s = 25
    r = ark("P3-06", "Wspólne rozwinięcie: kącik – lodówka – spiżarnia – piekarnik – schody", "Czerwone: linie kompozycyjne; jedno lico frontów y −9,615; widok z modelu, ten sam układ w obu wariantach materiałowych", "1:25, 1:1", m)
    for i, (v, t) in enumerate(((m, "A  Naturalny dąb na całości, okleina cięta prosto, dobór kolejnych liści"), (mod("W2+B"), "B  Kaszmir (kuchnia do sufitu) i dąb (schody, piekarnik, wnęka na filiżanki)"))):
        T = (0, -5200 * i)
        _rozw(r, v, "N", T, s, pomy=(), opis_pkt=False, lancuch_pkt=False, otwieranie=i == 0, tytul=t,
              dol=([0] + X(2803, 3282, 3761, *PION, 9403, 9540)) if i == 0 else (), gora=[[0] + X(3761, 5520, 5736, 9540)] if i == 0 else (), piony=[[0, 100, 500, 910, 1560, 2200, 2780, 2800]] if i == 0 else [], rzedne=[],
              numery=[("08", (890, 250)), ("09", (410, 2480)), ("09", (890, 1880)), ("11", (1340, 2480)), ("12", (1595, 1300)), ("13", (2485, 1300)), ("15", (3065, 1900)), ("14", (3545, 1720)), ("17", (4145, 620)), ("16", (4745, 700)), ("16", (5345, 560)), ("18", (5945, 420)), ("18", (6400, 260))] if i == 0 else [])
        for z, x1, tt in ((100, 6800, "cokół +0,10"), (910, 5730, "+0,91 blat, frez, spód piekarnika"), (2200, 2885, "+2,20")):
            r.linia((-60, T[1] + z), (x1, T[1] + z), "A-OSIE", lineweight=35)
        if i == 0:
            for z, tt in ((100, "+0,10 cokół"), (910, "+0,91 blat — frez — piekarnik"), (2200, "+2,20 podział"), (2780, "+2,78 góra")):
                r.tekst(tt, (7330, T[1] + z), 1.9, s, "ML", "X-WYMIARY")
        r.linia((X(5736)[0], T[1] + 2780), (X(9540)[0], T[1] + 12), "A-OSIE", lineweight=35)
        r.linia((X(5520)[0], T[1] - 60), (X(5520)[0], T[1] + 2860), "A-OSIE", lineweight=35)
        r.rzutnia(24, (218, 60)[i], 372, (168, 150)[i], (3960, T[1] + (1330, 1350)[i]), s)
    # detale 1:1
    D = (100000, 0)
    g1 = Polygon([(0, 0), (19, 0), (19, 40), (8, 40), (8, 60), (19, 60), (19, 100), (0, 100)])
    g1 = affinity.scale(g1, -1, 1, origin=(9.5, 0))
    for g, c in ((g1, (206, 168, 122)), (box(19, -2, 60, 16), (235, 231, 224))):
        g = affinity.translate(g, *D)
        r.wypelnij(g, c)
        r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
    r.wymiary([D[1] + v for v in (0, 40, 60, 100)], D[0] - 10, 1, "y", D[0], j="mm")
    r.wymiary([D[0] + v for v in (0, 11, 19)], D[1] - 10, 1, "x", D[1], j="mm", strona=-1)
    r.tekst("Frez 20 × 11 w froncie 19", (D[0] + 25, D[1] + 112), 2.4, 1, "MC", gr=True)
    r.tekst("linia +0,90 i chwyt: szuflady, garaż, szafy", (D[0] + 25, D[1] - 24), 1.9, 1, "MC")
    r.rzutnia(404, 82, 88, 160, (D[0] + 24, D[1] + 46), 1)
    D = (101000, 0)
    for g, c in ((box(0, -60, 19, 0), (206, 168, 122)), (box(19, -30, 35, 0), (206, 168, 122)), (box(37, 12, 80, 60), (232, 230, 226)), (box(19, -60, 60, -48), (235, 231, 224))):
        g = affinity.translate(g, *D)
        r.wypelnij(g, c)
        r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
    r.wymiary([D[1] + v for v in (0, 12)], D[0] + 86, 1, "y", D[0] + 80, j="mm", strona=-1)
    r.wymiary([D[0] + v for v in (0, 19, 37)], D[1] - 70, 1, "x", D[1] - 60, j="mm", strona=-1)
    r.tekst("Front pod biegiem schodów", (D[0] + 50, D[1] + 74), 2.4, 1, "MC", gr=True)
    r.tekst("dąb zamyka krawędź, 12 mm cienia do boku biegu", (D[0] + 48, D[1] - 84), 1.9, 1, "MC")
    r.rzutnia(492, 82, 92, 160, (D[0] + 47, D[1] - 5), 1)
    x, w = 404, 180
    wi = [["Cokół +0,10", "ciągły od lodówki do końca schodów; drzwi spiżarni mają tę samą linię"], ["+0,91", "blat kącika, spód piekarnika i poziomy frez chwytowy w jednej linii"], ["+2,20", "wnęka lodówki, drzwi spiżarni, wnęka na filiżanki"], ["Skos", "jedna prosta od sufitu (x 5,74) do posadzki — bez uskoku, który był w P2"], ["Pion x 5,52", "krawędź drzwi spiżarni; w B jedyna granica materiałów"],
          ["Podział", "32–36 / 60 / 60 / 60 / 60 / 60 cm zamiast 32 / 50 / 50 / 60 / 60 / 50"], ["Fugi", "3 mm; kantówki ościeży 4 cm schowane w panelu i boku wnęki"]]
    y = r.tabela(x, 386, [("Linia", 28), ("Co porządkuje", w - 28)], wi, 2.1, 1.0, "LINIE KOMPOZYCYJNE")
    wi = [["Fronty kuchni do sufitu", "dąb", "kaszmir supermat ≈ NCS S 2505-Y30R"], ["Panel, piekarnik, garaż, szafy pod schodami", "dąb", "dąb"], ["Wnęka na filiżanki, półwysep", "dąb", "dąb"], ["Osprzęt w zabudowie", "piaskowy mat", "piaskowy mat"], ["Plusy", "spokój, jedno drewno", "lżej; schody stają się tłem dla drewna; o ok. 9 m² okleiny mniej"], ["Ryzyko", "dobór okleiny na ok. 14 m² frontów — jedna paczka liści", "ślady palców na supermacie — próbka"]]
    r.tabela(x, y - 5, [("", 50), ("A", 52), ("B (zalecany)", 78)], wi, 2.1, 1.0, "MATERIAŁY")
    return r


# ================================================================= P3-07
def p07(m):
    r = ark("P3-07", "Kącik kawowy i lodówka", "Widok, przekroje przez model, warunki producenta lodówki; wsunięcie lodówki w ściankę działową — wariant do uzgodnienia", "1:20", m)
    s = 20
    _rozw(r, mod("W2+B"), "Kp", (0, 0), s, pomy=("1.11",), lancuch_pkt=False, otwieranie=False, tytul="Kącik kawowy i lodówka (wariant B)", dol=[0, 168, 647, 1126, 1145, 2045, 2085, 2885], piony=[[0, 910, 1560, 1860, 2200, 2780, 2800]], rzedne=[], numery=[("08", (890, 250)), ("09", (890, 2000)), ("12", (1595, 1300))])
    r.rzutnia(24, 209, 186, 182, (1380, 1360), s)
    T = (10000, 0)
    przek(r, m, T, s, "Kącik kawowy, x 3,05", (3050, -10200), 90, 1400, 420, [0, 910, 1560, 1860, 2200, 2780, 2800], [559, 825, 1225],
          [((1180, 2080), 2130, "profil LED u góry wnęki"), ((1150, 1870), 1900, "półka: szkło, kubki"), ((1150, 1580), 1650, "filiżanki pod ręką, h 158"), ((1215, 1250), 1300, "spiek jak trawertyn, jedna płyta od okna do lodówki"), ((860, 1552), 1480, "LED Ku6 na blat"), ((900, 905), 1000, "blat 66 cm"), ((900, 600), 560, "3 szuflady: kawa, kubki, akcesoria")], z=(-90, 2850), xo=1450)
    r.rzutnia(214, 220, 186, 168, (T[0] + 1500, 1340), s)
    for i, (w, t) in enumerate((("W2", "Lodówka jak w P2: drzwi 13,5 cm przed frontami"), ("W2+L", "Wariant L: ścianka otwarta za lodówką, drzwi 3 cm przed frontami"))):
        q = mod(w)
        T = (20000 + i * 9000, 0)
        ly = b(q, "K-LOD")
        przek(r, q, T, s, t, (4230, -10200), 90, 1700, 420, [0, 2006, 2200, 2800] if i == 0 else [], [ly[1] + 10200, 585, ly[3] + 10200, 1225] if i == 0 else [ly[1] + 10200, 585, ly[3] + 10200, 1340], [((1180 if i == 0 else 1280, 1700), 1760, "10 cm od ściany — wymóg Haier")] + ([((1350, 1200), 1250, "zamknięcie od spiżarni 2 cm")] if i else [((700, 2100), 2160, "19 cm nad lodówką, otwarte do kuchni")]), z=(-90, 2850), xo=1740)
        r.rzutnia(24 + i * 190, 42, 186, 165, (T[0] + 1400, 1370), s)
    x, w = 404, 180
    wstaw(r, "11_A_kacik", x, 386, 88, "A — dąb")
    y = wstaw(r, "11_B_kacik", x + 92, 386, 88, "B — kaszmir, wnęka dębowa")
    wstaw(r, "19_lodowka_jak_P2", x, y - 1, 88, "Lodówka jak w P2")
    y = wstaw(r, "19_lodowka_wsunieta_L", x + 92, y - 1, 88, "Wariant L — wsunięta o 10,5 cm")
    A = alt()["lodowka"]
    wi = [["Model", "Haier HTW7720DNGB / DNGW (czarne / białe szkło): jedne drzwi chłodziarki, dwie szuflady; potwierdzić z tabliczką"], ["Wymiary", "70 × 67,5 × 200,6; korpus 60 + drzwi 7,5 cm"], ["Odstępy", "instrukcja PL s. 4 i 32: co najmniej 10 cm nad i wokół urządzenia, 10 cm od ściany; „nie do zabudowy”"], ["Wnęka 90 cm", "nie da się jej zwęzić bez naruszenia instrukcji: 70 + 2 × 10"],
          ["Wariant L", f"lodówka 10,5 cm głębiej w grubość ścianki 12 cm; droga obok osoby przy lodówce {przecinek(A['poranek'][1])} zamiast {przecinek(A['poranek'][0])} cm"], ["Warunek L", "ścianka SW05a jest działowa; wspólne nadproże z drzwiami spiżarni — zatwierdza projektant"], ["Zawias", "lewy: otwarte drzwi nie zasłaniają drogi do spiżarni"]]
    y = r.tabela(x, y - 4, [("Lodówka", 28), ("", w - 28)], wi, 2.1, 1.0)
    wi = [["Ściana", "spiek 6 mm „trawertyn”, satyna, od okna przez trzpień do boku lodówki"], ["Wnęka 48 × 64", "dąb z 3 stron, półka, LED; filiżanki i szkło do latte pod ręką"], ["Szuflady KD-1", "kawa i herbata / kubki / ubijak, dzbanek, filtry"], ["Obsługa", "34 cm blatu obok ekspresu, 33 cm nad nim na zbiornik wody; 4 gniazda RA-Q24, czajnik RA-Q09"]]
    r.tabela(x, y - 4, [("Kącik", 28), ("", w - 28)], wi, 2.1, 1.0)
    return r


# ================================================================= P3-08
def p08(m):
    r = ark("P3-08", "Garaż robota w kontekście jadalni", "Cała jadalnia przy normalnie ustawionych krzesłach i przy stole rozłożonym do 340 cm; gabaryty stacji od producentów", "1:50, 1:20", m)
    s = 50
    s_ = sc("W2")
    ok = (3000, -13450, 11500, -8300)
    pas = box(6570, -13080, 6990, -9616)
    nap = lambda z: [affinity.translate(s_.stol, 1400, 0)] + [affinity.translate(s_.krz[i], 1400 - d, 0) for i in (2, 5) for d in (0, 700)] if z else []
    for i, t in enumerate(("Na co dzień: stół 200, sześć krzeseł", "Święta: stół 340, dziesięć krzeseł")):
        D = (i * 20000, 60000)
        w, h = mini(r, s_, D, s, ok, 24 + i * 175, 272, t, przeszkody=nap(i), drzwi=[s_.rzut(("KB-2", 0), 0)], robot=(pas, "348 cm wolne", True))
        for x0, x1, n, kol in ((6480, 7080, "P3", 94), (7480, 8080, "P2", 1)):
            r.lam([(x0 + D[0], -9600 + D[1]), (x1 + D[0], -9600 + D[1]), (x1 + D[0], -8590 + D[1]), (x0 + D[0], -8590 + D[1])], "K-STREFA", True, lineweight=50)
            r.tekst(n, ((x0 + x1) / 2 + D[0], -9000 + D[1]), 3.0, s, "MC", gr=True, kolor=kol, tlo=True)
        if i == 0:
            W = lambda war, baza, kier: r.wymiary([q + D[0 if kier == "x" else 1] for q in war], baza + D[1 if kier == "x" else 0], s, kier)
            W([b(m, "K-HOKER2")[2], 6570, 6990, b(m, "J-STOL")[0]], -10350, "x")
            W([b(m, "J-KRZ3")[3], -9616], 9350, "y")
    s = 20
    plan(r, m, s, posadzki=False, bez=DEK + ("ROB-ROBOT",), x=24, y=140, okno=(5060, -10150, 9360, -8000), osie=False)
    r.linia((5880, -9615), (5880, -9549), "W-ZABUDOWA", lineweight=18)
    r.wymiary([5520, 5880, 6480, 7080, 7680, 8280, 8880, 9280], -9800, s, "x", -9615, strona=-1)
    r.wymiary([-9615, -9137, -8650, -8574], 6560, s, "y")
    for t, p, kk in ((["stacja 34 × 49"], (6780, -8800), [60, 80]), (["woda RB-ZW h 50,", "odpływ RB-K h 35"], (6700, -8574), [80, 100]), (["GN17 h 75 IP44"], (6498, -9250), [200, 220]), (["ZA04 zalanie"], (6960, -8600), [40, 60]), (["LZ-J nad schowkiem,", "76 cm od wody"], (5700, -9300), [60, 80, 100]), (["odkurzacz, deska"], (7300, -9000), [90]), (["półki: środki, worki"], (7980, -9100), [90])):
        r.opis(t, p, s, 1.9, "X-OPISY", 5, None, kier=kk, tlo=True, maxr=60)
    r.pt("Zabudowa pod schodami, rzut +1,10   1:20", 24, 249, 2.6, gr=True)
    T = (40000, 0)
    przek(r, m, T, s, "Przekrój przez garaż", (6780, -10300), 90, 1800, 420, [0, 150, 890, 910, 2030], [685, 1163, 1650, 1726], [((720, 1400), 1500, "osobna szafka: worki, filtry, narzędzia"), ((1000, 700), 760, "pokrywy stacji po wysunięciu płyty 75 cm"), ((1400, 400), 470, "stacja 56 cm"), ((690, 80), 200, "otwór na całą szerokość 60 × 15, bez progu"), ((1726, 450), 330, "zawór i syfon")], z=(-90, 2250), xo=1850)
    r.rzutnia(244, 114, 156, 134, (T[0] + 1300, 1060), s)
    x, w = 404, 180
    y = wstaw(r, "12a_robot_jadalnia", x, 386, w, "Garaż (ciemna szczelina przy posadzce) widziany z jadalni")
    wi = [[a["nazwa"], f"{a['x'][0] / 1000:.2f}–{a['x'][1] / 1000:.2f}".replace(".", ","), str(a["wys_min"]), str(a["glebokosc"]), str(a["pas"]), a["uwagi"]] for a in alt()["robot"]]
    y = r.tabela(x, y - 4, [("Miejsce", 46), ("x [m]", 22), ("wys.", 11), ("głęb.", 12), ("pas", 11), ("Ocena", w - 102)], wi, 2.0, 1.0, "POŁOŻENIE STACJI [cm] — wymagany pas 42 × 100")
    wi = [["Wymiana na inny model", "stacja do 54 × 70 × 84 cm, robot do 13 cm wysokości"], ["Serwis", "front 60 × 74 otwierany, stacja wyjeżdża 75 cm na płycie HPL"], ["Wilgoć", "otwór 900 cm² dołem + szczelina 2 cm u góry garażu; boki HPL; suszenie mopów ciepłym powietrzem"], ["Woda i prąd", "GN17 na ścianie bocznej 25 cm nad zaworem, IP44, RCD; czujnik ZA04 odcina wodę; zasilacz LZ-J po drugiej stronie piekarnika"], ["Do uzgodnienia", "woda i DN 50 do kolektora Ø110 pod posadzką — projektant instalacji, przed wylewką"]]
    r.tabela(x, y - 4, [("", 34), ("Rozwiązanie", w - 34)], wi, 2.0, 1.0)
    return r


# ================================================================= P3-09
def p09(m):
    r = ark("P3-09", "Spiżarnia — dopracowanie", "Układ bez zmian; przeniesione małe AGD, oświetlenie całego blatu, okno do garażu, obsługa robota planetarnego", "1:25", m)
    s = 25
    plan(r, m, s, posadzki=False, bez=("DEK-WARZYWA",), x=24, y=256, okno=(3480, -9700, 6700, -6500), osie=False)
    r.wymiary([3735, 4135, 5685, 6305], -8400, s, "x")
    r.wymiary([-8825, -7615, -7015], 5450, s, "y")
    for t, p, kk in ((["AirFryer pod wywiewem", "W-1.13"], (4400, -7300), [250, 270]), (["opiekacz"], (5130, -7250), [270]), (["blender, narożnik:", "obrotnica Ø 55 pod blatem"], (5880, -7250), [230, 250]), (["robot planetarny"], (6150, -8010), [180]), (["mikrofala,", "pod nią lodówka"], (6100, -8510), [180, 200]), (["skrzydło drzwi", "4 cm w spiżarni"], (4743, -8800), [100, 120]), (["O11, skrzydło do garażu"], (5140, -6800), [70, 90])):
        r.opis(t, p, s, 1.9, "X-OPISY", 5, None, kier=kk, tlo=True, maxr=60)
    r.m.add_arc((4720, -6760), 840, 0, 90, dxfattribs={"layer": "A-OTWIERANIE"})
    r.linia((4720, -6760), (4720, -5920), "A-OTWIERANIE", lineweight=35)
    r.pt("Rzut +1,10   1:25", 24, 385.5, 2.6, gr=True)
    for i, (k, d, p) in enumerate((("Q2", [0, 405, 925, 945, 1865, 1885, 2270, 2570], [0, 470, 910, 1560, 1900, 2060, 2400, 2800]), ("Q3", [0, 625, 1190, 1225, 1775, 1810], [0, 320, 600, 910, 1560, 1900, 2240, 2800]))):
        T = (30000 + i * 6000, 0)
        _rozw(r, m, k, T, s, pomy=("1.13",), lancuch_pkt=False, dol=d, piony=[p], rzedne=[], otwieranie=False)
        r.rzutnia((156, 290)[i], 238, (132, 108)[i], 152, (T[0] + (1150, 800)[i], 1350), s)
    y = wstaw(r, "17_spizarnia_blat", 24, 232, 190, "Cały blat doświetlony: LED pod półką nad oknem i pod półkami wschodnimi")
    x, w = 222, 178
    wi = [["Półki regulowane", "nośniki w rastrze 32 mm w regale i pod blatem; półki nad blatem stałe"], ["Robot planetarny", "na ślizgu, 50 cm wolnego blatu obok, 65 cm do półki: głowica odchyla się bez wysuwania; misy i końcówki tuż pod nim"], ["AirFryer", "pod wywiewem; pierwsza półka 115 cm nad blatem; HPL na ścianie; 14 cm od ściany"], ["Wentylacja", "drzwi: szczelina 10 mm (79 cm²); wywiew 50 m³/h podczas pracy AirFryera — do projektanta"],
          ["Lodówka pod blatem", "luz 3,5 cm z boków i z tyłu, kratka 30 × 8 w blacie przy ścianie; sprawdzić z instrukcją wybranego modelu"], ["Światło", "Sp1 + LED na trzech odcinkach; zapala czujnik CZ4"], ["Gniazda", "GN28, GN29 po 2 przy urządzeniach, GN83 przy AirFryerze, GN81 w kuchni wolne; trzy obwody"], ["Narożnik", "na blacie blender i opiekacz, pod blatem obrotnica Ø 55 na garnki"],
          ["Okno O11", "skrzydło otwierane do garażu — nie zamiata blatu; samozamykacz, blokada otwarcia zwalniana czujką dymu"], ["Oddzielenie garażu", "ściana REI 60, okno EI 30 i szczelne na spaliny (WT 2026 § 287, § 104) — projektant PB; gdy brak wyrobu otwieranego: okno stałe EI 30"]]
    r.tabela(x, 228, [("Temat", 34), ("Rozwiązanie", w - 34)], wi, 2.0, 1.0, "CO DOPRACOWANO")
    uwagi(r, 404, 386, 176, ["1. Układ spiżarni z P2 bez zmian: regał po lewej, blat pod oknem, urządzenia po prawej.", "2. Do spiżarni przeszły opiekacz i blender — półwysep w kuchni jest pusty.", "3. Trzy grzejne urządzenia na trzech obwodach: AirFryer RA-Q26, mikrofala i robot RA-Q27, lodówka RA-Q08. Opiekacz (0,9 kW) na RA-Q27: nie włączać razem z mikrofalą dłużej niż chwilę — razem 2,3 kW, mieści się w B16.", "4. Schowek w tunelu drzwi (34 × 56 cm, pięć poziomów) odciąża regał: tace, deski, fartuchy, folie."], 2.1)
    wstaw(r, "17b_spizarnia_regal", 404, 232, 180, "Regał zachodni — półki w rastrze 32 mm")
    return r


# ================================================================= P3-10
def p10(m):
    r = ark("P3-10", "Sterowanie oświetleniem kuchni", "Jeden tablet, włącznik czteroklawiszowy w stałym panelu, dwuklawiszowy przy tarasie; wszystkie cztery funkcje działają bez sieci i bez Home Assistant", "1:10", m, br="Elektryka")
    s = 10
    _rozw(r, m, "Tp", (0, 0), s, pomy=(), opis_pkt=False, lancuch_pkt=False, otwieranie=False, tytul=False, dol=(), piony=[[0, 910, 1100, 1450, 1505]], rzedne=[])
    for p, t in (((300, 1450), "tablet 10″ wpuszczony, ramka 2 mm, h 145"), ((300, 1100), "włącznik 4 klawisze, piaskowy mat, h 110"), ((300, 900), "poziomy frez")):
        r.odnosnik(p, (1270, p[1] + (60 if p[1] > 1200 else -330 if p[1] < 1000 else -60)), t, s, h=2.2)
    r.rzutnia(24, 226, 210, 160, (900, 1050), s)
    r.pt("Stały panel przy wejściu do kuchni   1:10", 24, 387.5, 2.6, gr=True)
    y = wstaw(r, "13_panel", 240, 386, 180, "Osprzęt w stałym panelu, nie na ruchomych frontach")
    wi = [["1", "Robocze", "Ku1 — linia nad blatem", "Ku4 — światło główne", "IO1.DI05 → DO01; PWM1.IN3 → CH8"], ["2", "Półwysep", "Ku2 — lampa", "ściemnianie Ku2", "PWM1.IN5 → CH6"], ["3", "Dekoracyjne", "Ku6 (kącik, wnęka; w W3 witryna)", "Ku3 — cokół, światło nocne", "PWM1.IN7 → CH7, CH4–5"], ["4", "Wyłącz kuchnię", "wszystko zgaszone", "—", "IO1.DI06 + PWM1.IN6 (ten sam klawisz do obu modułów)"]]
    y = r.tabela(24, 216, [("Nr", 8), ("Klawisz", 30), ("Krótko", 62), ("Przytrzymanie", 46), ("Wejście i wyjście w R-AUT", 80)], wi, 2.3, 1.3, "KL25 — WŁĄCZNIK PRZY WEJŚCIU")
    wi = [["1", "Robocze", "jak KL25.1"], ["2", "Wyłącz kuchnię", "jak KL25.4"]]
    y = r.tabela(24, y - 6, [("Nr", 8), ("Klawisz", 30), ("Działanie", 62)], wi, 2.3, 1.3, "KL26 — WŁĄCZNIK PRZY DRZWIACH TARASOWYCH")
    wi = [["Stacje przycisków", "2 × 6 klawiszy", "4 + 2 klawisze"], ["Lampa nad półwyspem Ku2", "ściemniacz Shelly (Wi-Fi do wyłączania)", "24 V, kanał PWM1.CH6 w rozdzielnicy"], ["Światło główne Ku4", "ściemniacz Shelly", "24 V, kanał PWM1.CH8"], ["„Wyłącz kuchnię” bez sieci", "nie gasiło Ku2 i Ku4", "gasi wszystko"], ["Zwolnione", "—", "DIM2.O2, DIM3.O2, DO02, DO13"], ["Osprzęt", "kaszmir", "piaskowy mat na dębie, kaszmir na ścianach"]]
    y = r.tabela(24, y - 6, [("Zmiana", 50), ("P2", 76), ("P3", 90)], wi, 2.3, 1.3, "P2 → P3")
    uwagi(r, 260, 216, 324, ["1. Cztery klawisze to cztery decyzje przy wchodzeniu. Główne światło jest pod przytrzymaniem pierwszego klawisza, nocne pod przytrzymaniem trzeciego; w nocy Ku3 zapala też czujnik ruchu.", "2. Drugi włącznik ma sens tylko przy tarasie: wracając z grilla albo stojąc przy płycie jest 4 m od głównego. Włącznik na boku półwyspu (P2) znika.", "3. Klawisz 4 jest podłączony równolegle do wejść IO1 i PWM1, więc oba moduły gaszą swoje obwody same. Home Assistant i tablet tylko dodają sceny.",
                             "4. Ku2 i Ku4 przechodzą na 24 V DC z zasilacza LZ2: razem +45 W (Ku2 27 W, Ku4 2 × 9 W) — sprawdzić moc LZ2 i spadek napięcia na 13 m (2 × 2,5 mm²) w projekcie rev3.", "5. Tablet i włącznik siedzą w panelu, który się nie otwiera; dostęp do puszek po zdjęciu panelu (6 zaczepów). Za panelem schowek od strony tunelu i zasilacz LZ-J nad nim.", "6. To koncepcja: konfiguracja ESPHome i zmiany do Smart Home rev3 powstaną po akceptacji."], 2.3)
    wstaw(r, "16_B_wieczor", 260, 150, 140, "Scena Gotowanie wieczorem")
    return r


REJ = {"P3-06": p06, "P3-07": p07, "P3-08": p08, "P3-09": p09, "P3-10": p10}
