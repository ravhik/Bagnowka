# -*- coding: utf-8 -*-
"""E2 — układ funkcjonalny: rzuty z meblami 1:50 (E2-01 parter i E2-02 piętro — wariant rekomendowany; E2-03 parter i E2-04 piętro —
warianty i stan „za 8 lat”), kontrole (przejścia, kolizje ze skrzydłami drzwi, mieszczenie w pomieszczeniach, wysokości pod skosem),
macierz ocen, wstępne rejestry WE/WS/WK. Wysokości piętra: model dachu z A03 (kalenica główna w osi E, skrzydło 2.06 z koszami)."""
import csv
import json
import math
import subprocess

import ezdxf
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import e0_plans as P
import src
import wlib as L

TAN = math.tan(math.radians(30))
OUTD = src.OUTP
CSVD = OUTD / "CSV"


def hceil(x, y, flat=2500.0):
    """Wysokość w świetle nad posadzką piętra [mm]: dach główny (kalenica oś E, y −8440, h 3430 pod kalenicą),
    skrzydło 2.06 (kalenica x 13450, h 3050, kosze od (13450; −8960) do (9140/17760; −13320)), sufit podwieszany 2500."""
    hw = (-8960.0 - y) / 4360.0 * 4310.0 if y <= -8960.0 else -1.0
    roof = 3050.0 - abs(x - 13450.0) * TAN if hw >= abs(x - 13450.0) else 3430.0 - abs(y + 8440.0) * TAN
    return min(flat, roof) if flat else roof


# ---------------------------------------------------------------- meble: (id, kond., pom., prostokąt, wys. [mm] lub None, opis, rodzaj, arkusze)
# arkusze: R = rekomendowany (E2-01/E2-02), V = wariant (E2-03/E2-04), F = „za 8 lat” (E2-04)
R, V, RV = {"R"}, {"V"}, {"R", "V"}
F_ = [
    # ---------- KUCHNIA 1.11 (wariant 1, szkic inwestora)
    ("K01", 0, "1.11", (2660, -13180, 3280, -8980), 900, "ciąg dolny 4,20 × 0,62, blat 90–91", "mebel", RV),
    ("K02", 0, "1.11", (2660, -9580, 3280, -8980), 900, "narożnik 60", "modul", RV),
    ("K03", 0, "1.11", (2660, -9980, 3280, -9580), 900, "40 Aquaphor", "modul", RV),
    ("K04", 0, "1.11", (2660, -10580, 3280, -9980), 900, "ekspres Solis + LED", "modul", RV),
    ("K05", 0, "1.11", (2660, -11380, 3280, -10580), 900, "zlew 80 ETAGON", "modul", RV),
    ("K06", 0, "1.11", (2660, -11980, 3280, -11380), 900, "zmywarka 60", "modul", RV),
    ("K07", 0, "1.11", (2660, -12580, 3280, -11980), 900, "indukcja 60 + okap", "modul", RV),
    ("K08", 0, "1.11", (2660, -13180, 3280, -12580), 900, "szuflady 60", "modul", RV),
    ("K10", 0, "1.11", (3280, -9580, 3680, -8980), 2300, "wysoka 40", "mebel", RV),
    ("K11", 0, "1.11", (3680, -9580, 4480, -8980), 2300, "lodówka Haier 70 (wnęka 80)", "mebel", RV),
    ("K12", 0, "1.11", (4480, -9580, 4780, -8980), 2300, "cargo 30", "mebel", RV),
    ("K13", 0, "1.11", (4780, -9580, 5520, -8980), 2300, "drzwi ukryte do spiżarni", "mebel", RV),
    ("K14", 0, "1.11", (5520, -9580, 6120, -8980), 2300, "słupek piekarnik 60", "mebel", RV),
    ("K15", 0, "1.11", (6120, -9580, 6460, -8980), 2300, "wysoka 34", "mebel", RV),
    ("K20", 0, "1.11", (4450, -13180, 5400, -10780), 900, "półwysep 240 × 95: 3 × 80 szuflady / 3 hokery", "mebel", RV),
    ("K21", 0, "1.11", (5400, -13180, 5820, -12880), 2800, "GK + LED: kieszeń zasłony", "mebel", R),
    ("K22", 0, "1.11", (4450, -13180, 5400, -12830), 2300, "witryna 35 z LED", "mebel", V),
    ("K23", 0, "1.11", (5450, -11550, 5850, -11150), 650, "", "krzeslo", RV),
    ("K24", 0, "1.11", (5450, -12250, 5850, -11850), 650, "", "krzeslo", RV),
    ("K25", 0, "1.11", (5450, -12950, 5850, -12550), 650, "", "krzeslo", RV),
    # ---------- JADALNIA 1.10
    ("J01", 0, "1.10", (6900, -12030, 8900, -11030), 750, "stół 200 × 100", "mebel", RV),
    ("J02", 0, "1.10", (8900, -12030, 10300, -11030), 750, "rozkładanie do 340", "strefa", RV),
    ("J03", 0, "1.10", (6480, -9578, 7280, -8578), 2200, "szafa gosp. (LZ-J)", "mebel", RV),
    ("J04", 0, "1.10", (7280, -9578, 7780, -8578), 1500, "robot", "mebel", RV),
    ("J05", 0, "1.10", (7780, -9578, 8270, -8578), 1000, "pies", "mebel", RV),
] + [(f"J1{i}", 0, "1.10", (x - 230, y - 230, x + 230, y + 230), 850, "", "krzeslo", RV)
     for i, (x, y) in enumerate([(7150, -10750), (7900, -10750), (8650, -10750), (7150, -12310), (7900, -12310), (8650, -12310)])] + [
    (f"J2{i}", 0, "1.10", (x - 230, y - 230, x + 230, y + 230), 850, "", "krzeslo", V)
    for i, (x, y) in enumerate([(9400, -10750), (10050, -10750), (9400, -12310), (10050, -12310), (10600, -11530)])] + [
    # ---------- SALON 1.09
    ("S01", 0, "1.09", (9380, -16600, 10430, -13300), 850, "sofa modułowa gł. 105", "mebel", RV),
    ("S02", 0, "1.09", (10430, -16600, 11080, -15650), 850, "szezlong", "mebel", RV),
    ("S03", 0, "1.09", (10950, -15350, 12150, -14650), 400, "stolik 120 × 70", "mebel", RV),
    ("S04", 0, "1.09", (11330, -14070, 12170, -13230), 900, "fotel obrotowy", "krzeslo", RV),
    ("S05", 0, "1.09", (13010, -16350, 13460, -13950), 550, "szafka RTV 240 × 45", "mebel", RV),
    ("S06", 0, "1.09", (13360, -16235, 13460, -14065), 1200, "TV 98\" (2,17)", "modul", RV),
    ("S07", 0, "1.09", (13060, -13900, 13410, -13600), 1100, "", "mebel", RV),
    ("S08", 0, "1.09", (13060, -16700, 13410, -16400), 1100, "", "mebel", RV),
    ("S09", 0, "1.10", (12460, -12950, 13460, -12280), 1300, "kominek narożny 57 × 75 przy kominie", "mebel", RV),
    ("S10", 0, "1.09", (12800, -17250, 13350, -16750), 1800, "fikus", "krzeslo", RV),
    ("S11", 0, "1.09", (9300, -13250, 10100, -12650), 2000, "choinka", "strefa", RV),
    # ---------- WC 1.08
    ("W01", 0, "1.08", (11660, -10950, 11880, -10250), 1200, "", "mebel", RV),
    ("W02", 0, "1.08", (11880, -10780, 12420, -10420), 400, "WC", "mebel", RV),
    ("W03", 0, "1.08", (12560, -11660, 13460, -11210), 850, "umywalka + blat 90", "mebel", RV),
    # ---------- ŁAZIENKA 1.05
    ("L01", 0, "1.05", (15800, -8120, 17400, -7620), 850, "blat 160, 2 umywalki", "mebel", RV),
    ("L02", 0, "1.05", (16540, -10980, 17640, -9780), 2100, "kabina 110 × 120", "mebel", RV),
    ("L03", 0, "1.05", (15600, -9750, 15820, -9150), 1200, "", "mebel", RV),
    ("L04", 0, "1.05", (15820, -9640, 16350, -9260), 400, "WC + bidetta", "mebel", RV),
    ("L05", 0, "1.05", (15600, -10900, 15700, -10150), 1700, "wieszaki", "mebel", RV),
    # ---------- GARDEROBA 1.06 i SYPIALNIA 1.07
    ("G01", 0, "1.06", (15600, -13360, 17640, -12760), 2400, "szafy 2,0 mb", "mebel", RV),
    ("G02", 0, "1.06", (17040, -11840, 17640, -11120), 2400, "0,7", "mebel", RV),
    ("B01", 0, "1.07", (13640, -13480, 14240, -10020), 2400, "szafa w przejściu 3,4 mb", "mebel", RV),
    ("B02", 0, "1.07", (15490, -16200, 17640, -14250), 1100, "łóżko 180 × 200", "mebel", RV),
    ("B03", 0, "1.07", (17140, -14250, 17640, -13750), 550, "", "mebel", RV),
    ("B04", 0, "1.07", (17140, -16700, 17640, -16200), 550, "", "mebel", RV),
    ("B05", 0, "1.07", (13640, -15950, 13740, -14500), 1000, "TV 75\"", "modul", RV),
    ("B06", 0, "1.07", (13740, -17300, 14240, -16800), 1500, "kwiat", "krzeslo", RV),
    # ---------- GABINET 1.04
    ("O01", 0, "1.04", (15900, -7400, 17500, -6600), 750, "biurko 160 × 80", "mebel", RV),
    ("O02", 0, "1.04", (16450, -6490, 16950, -5990), 1000, "", "krzeslo", RV),
    ("O03", 0, "1.04", (13940, -5900, 14840, -3900), 900, "sofa rozkładana", "mebel", RV),
    ("O04", 0, "1.04", (14840, -5900, 15940, -3900), 450, "po rozłożeniu", "strefa", RV),
    ("O05", 0, "1.04", (15900, -4340, 17100, -3740), 2400, "szafa 1,2", "mebel", RV),
    # ---------- WIATROŁAP 1.01, GARDEROBA 1.12
    ("E01", 0, "1.01", (11240, -7100, 11540, -6200), 850, "konsola", "mebel", RV),
    ("E02", 0, "1.01", (11490, -5900, 11540, -5100), 2000, "2 lustra pionowe LED", "modul", R),
    ("E03", 0, "1.01", (11490, -5900, 11540, -5100), 2000, "lustro półokrągłe 80 × 200 LED", "modul", V),
    ("E04", 0, "1.01", (11030, -7650, 11470, -7210), 450, "", "krzeslo", RV),
    ("E10", 0, "1.12", (6580, -8280, 9560, -7680), 2400, "szafy 3,0 mb: drążek, 8 szuflad na buty, 5 szuflad", "mebel", RV),
    ("E11", 0, "1.12", (6580, -6850, 8000, -6500), 1000, "buty 1,4 × 0,35", "mebel", RV),
    ("E12", 0, "1.12", (6580, -7680, 7000, -6850), 450, "siedzisko + haki", "mebel", RV),
    # ---------- SPIŻARNIA 1.13, PRALNIA 1.03
    ("P01", 0, "1.13", (3720, -8840, 4120, -7000), 2400, "regał", "mebel", RV),
    ("P02", 0, "1.13", (4120, -7600, 6320, -7000), 900, "blat + mała lodówka + AGD", "mebel", RV),
    ("P03", 0, "1.13", (5920, -8550, 6320, -7600), 2400, "regał", "mebel", RV),
    ("R01", 0, "1.03", (11700, -5650, 12300, -5050), 1800, "pralka + suszarka", "mebel", RV),
    ("R02", 0, "1.03", (11700, -6300, 12300, -5700), 900, "kosz zrzutu", "mebel", RV),
    ("R03", 0, "1.03", (11700, -7050, 12300, -6400), 2200, "mop, odkurzacz", "mebel", RV),
    ("R04", 0, "1.03", (13040, -6040, 13600, -4900), 900, "zlew + blat", "mebel", RV),
    # ================= PIĘTRO
    ("D01", 1, "2.02", (3000, -5500, 5000, -4600), 450, "łóżko 90 × 200", "mebel", R),
    ("D02", 1, "2.02", (5100, -8340, 7300, -7740), 2300, "szafa 2,2", "mebel", {"R", "V"}),
    ("D03", 1, "2.02", (2760, -8000, 3360, -6800), 750, "biurko 120", "mebel", R),
    ("D04", 1, "2.02", (5200, -5000, 7400, -4600), 900, "regał niski", "mebel", RV),
    ("D05", 1, "2.02", (3000, -6000, 5000, -4600), 450, "łóżko 140 × 200", "mebel", V),
    ("D06", 1, "2.02", (2760, -8100, 3460, -6700), 750, "biurko 140 + lampa", "mebel", V),
    ("C01", 1, "2.04", (14500, -5500, 16500, -4600), 450, "łóżko 90 × 200", "mebel", R),
    ("C02", 1, "2.04", (13400, -8120, 15600, -7520), 2300, "szafa 2,2", "mebel", RV),
    ("C03", 1, "2.04", (16850, -8000, 17450, -6800), 750, "biurko 120", "mebel", R),
    ("C04", 1, "2.04", (12500, -5000, 14300, -4600), 900, "regał niski", "mebel", RV),
    ("C05", 1, "2.04", (14500, -5800, 16500, -4600), 450, "łóżko 120 × 200", "mebel", V),
    ("C06", 1, "2.04", (16750, -8100, 17450, -6700), 750, "biurko 140 + lampa", "mebel", V),
    ("M01", 1, "2.05", (14500, -12720, 16500, -11820), 450, "łóżko 90 × 200", "mebel", R),
    ("M02", 1, "2.05", (14500, -9500, 16700, -8900), 2300, "szafa 2,2", "mebel", RV),
    ("M03", 1, "2.05", (14400, -12720, 16400, -11520), 450, "łóżko 120 × 200", "mebel", V),
    ("M04", 1, "2.05", (16750, -10100, 17450, -8900), 750, "biurko 120 + lampa", "mebel", V),
    ("A01", 1, "2.03", (7790, -8300, 9890, -6800), 2050, "sauna 210 × 150", "mebel", RV),
    ("A02", 1, "2.03", (7780, -6750, 7980, -6150), 1200, "", "mebel", RV),
    ("A03", 1, "2.03", (7980, -6630, 8530, -6270), 400, "WC + bidetta", "mebel", RV),
    ("A04", 1, "2.03", (8200, -5400, 10000, -4600), 600, "wanna 180 × 80", "mebel", RV),
    ("A05", 1, "2.03", (11600, -7150, 12140, -6000), 850, "umywalka 115, szafka 3 przegrody", "mebel", R),
    ("A06", 1, "2.03", (11650, -6000, 12140, -5520), 900, "zrzut", "mebel", R),
    ("A07", 1, "2.03", (11140, -8180, 12140, -7180), 2100, "kabina 100 × 100", "mebel", RV),
    ("A08", 1, "2.03", (11600, -7150, 12140, -5750), 850, "2 umywalki 140 + zrzut w szafce", "mebel", V),
    ("H01", 1, "2.01", (10150, -10800, 11850, -10250), 1950, "szafa na pościel 1,7", "mebel", RV),
    ("H02", 1, "2.01", (2700, -10050, 3500, -9250), 1000, "fotel", "krzeslo", RV),
    ("H03", 1, "2.01", (3550, -10800, 4150, -10450), 1900, "regał", "mebel", RV),
    ("T01", 1, "2.06", (12050, -16950, 12950, -14950), 1450, "bieżnia", "mebel", RV),
    ("T02", 1, "2.06", (13950, -16950, 14650, -15250), 1700, "orbitrek", "mebel", RV),
    ("T03", 1, "2.06", (12950, -14500, 14150, -13300), 2250, "brama", "mebel", RV),
    ("T04", 1, "2.06", (12100, -13200, 12850, -11800), 950, "piłkarzyki", "mebel", RV),
    ("T05", 1, "2.06", (9500, -11450, 11100, -10950), 1550, "ping-pong złożony", "mebel", R),
    ("T06", 1, "2.07", (7650, -11450, 9250, -10990), 1550, "ping-pong w kieszeni", "mebel", V),
    ("T07", 1, "2.06", (12690, -16300, 14215, -13560), 760, "stół rozłożony 274 × 153", "strefa", V),
    ("T08", 1, "2.06", (12690, -13560, 14215, -12360), 0, "gracz", "strefa", V),
    ("T09", 1, "2.06", (12690, -17150, 14215, -16300), 0, "gracz", "strefa", V),
    ("T10", 1, "2.07", (5600, -11060, 6700, -10940), 1700, "RP1 nowa", "mebel", V),
    ("T11", 1, "2.06", (9500, -12300, 10000, -11800), 600, "robot", "mebel", RV),
]
NEW_DOORS = [  # (nazwa, kond., zawias, kierunek zamknięty, kierunek otwarty, szer., arkusze)
    ("drzwi 1.06 → 1.05", 0, (15700.0, -11000.0), (1, 0), (0, 1), 800.0, RV),
    ("drzwi spiżarni (do środka)", 0, (4740.0, -8900.0), (1, 0), (0, 1), 760.0, RV),
]
# strefy użytkowe wymagające wysokości (piętro): (opis, prostokąt, h min [mm])
STAND = [("przed umywalką 2.03", (10900, -7150, 11600, -6000), 2000), ("przed WC 2.03", (8530, -6630, 9130, -6270), 2000),
         ("wejście do wanny 2.03", (8200, -6000, 10000, -5400), 1600), ("drzwi sauny — łuk skrzydła", (9150, -6800, 9800, -6150), 1950),
         ("bieżnia — użytkownik", (12050, -16950, 12950, -14950), 2200), ("orbitrek — użytkownik", (13950, -16950, 14650, -15250), 2300),
         ("brama do ćwiczeń", (12950, -14500, 14150, -13300), 2350), ("piłkarzyki — gracze", (11500, -13200, 13440, -11800), 1900)]
# przejścia: (id, kond., opis, geom A, geom B, min [mm]); geom: id mebla lub ("L", x1, y1, x2, y2)
CLEAR = [
    ("P01", 0, "kuchnia: ciąg zach. ↔ półwysep", "K01", "K20", 1100),
    ("P02", 0, "kuchnia: zabudowa wysoka ↔ półwysep", "K11", "K20", 1100),
    ("P03", 0, "jadalnia: stół ↔ bieg schodów (płn.)", "J01", ("L", 5722, -9578, 9882, -9578), 900),
    ("P04", 0, "jadalnia: stół ↔ przeszklenie HS (płd.)", "J01", ("L", 5820, -13340, 8820, -13340), 900),
    ("P05", 0, "jadalnia: stół ↔ hokery półwyspu", "J01", "K24", 900),
    ("P06", 0, "jadalnia: stół rozłożony ↔ ściana WC 1.08", "J02", ("L", 11540, -9900, 11540, -11900), 900),
    ("P07", 0, "salon: wejście między sofą a kominkiem", "S01", "S09", 900),
    ("P08", 0, "salon: sofa ↔ stolik (dostęp)", "S01", "S03", 400),
    ("P09", 0, "sypialnia: przejście szafa ↔ ściana 1.05/1.06", "B01", ("L", 15480, -9900, 15480, -13480), 900),
    ("P10", 0, "sypialnia: bok łóżka płn. ↔ ściana garderoby", "B02", ("L", 13640, -13480, 17640, -13480), 750),
    ("P11", 0, "sypialnia: bok łóżka płd. ↔ okno", "B02", ("L", 13640, -17460, 17640, -17460), 900),
    ("P12", 0, "sypialnia: stopy łóżka ↔ ściana TV", "B02", ("L", 13740, -13480, 13740, -17460), 900),
    ("P13", 0, "1.05: przed WC (do ściany wsch.)", "L04", ("L", 17640, -9100, 17640, -9800), 600),
    ("P14", 0, "1.05: przed umywalkami", "L01", "L04", 900),
    ("P15", 0, "1.08: przed WC", "W02", ("L", 13460, -10020, 13460, -11780), 600),
    ("P16", 0, "1.12: przejście między zabudowami", "E10", "E11", 750),
    ("P17", 0, "1.03: przejście (pralka/kosz ↔ zlew/CO02)", "R02", ("L", 13530, -7280, 13530, -6220), 900),
    ("P18", 0, "1.04: krzesło ↔ sofa", "O01", "O03", 900),
    ("P19", 1, "2.03: wejście między sauną a kabiną", "A01", "A07", 900),
    ("P20", 1, "2.01: szafa ↔ skrzydło drzwi 2.03", "H01", ("L", 10155, -9294, 10965, -9294), 900),
    ("P21", 1, "2.02: biurko ↔ szafa", "D03", "D02", 900),
]


def door_sectors(floor, sheet):
    out = []
    msp = ezdxf.readfile(str(src.PODKLAD[floor])).modelspace()
    for e in msp.query("ARC"):
        if e.dxf.layer != "A_Stolarka":
            continue
        c, r = e.dxf.center, e.dxf.radius
        if floor == 0 and 690 <= c.x <= 1870 and c.y <= -9300:
            continue                                      # drzwi 1.14 zlikwidowane
        a0, a1 = e.dxf.start_angle, e.dxf.end_angle
        if a1 < a0:
            a1 += 360
        pts = [(c.x, c.y)] + [(c.x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 12)), c.y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 12)))
                              for i in range(13)]
        out.append((f"drzwi PB ({round(c.x)}; {round(c.y)})", Polygon(pts)))
    for name, fl, h, dc, do, w, sh in NEW_DOORS:
        if fl == floor and sheet in sh:
            a0, a1 = math.degrees(math.atan2(dc[1], dc[0])), math.degrees(math.atan2(do[1], do[0]))
            if a1 < a0:
                a0, a1 = a1, a0
            pts = [h] + [(h[0] + w * math.cos(math.radians(a0 + (a1 - a0) * i / 12)), h[1] + w * math.sin(math.radians(a0 + (a1 - a0) * i / 12))) for i in range(13)]
            out.append((name, Polygon(pts)))
    return out


def items(floor, sheet):
    return [f for f in F_ if f[1] == floor and (sheet in f[7] or (sheet == "V" and "F" in f[7]))]


def geom_of(ref, its):
    if isinstance(ref, tuple):
        return LineString([(ref[1], ref[2]), (ref[3], ref[4])]) if ref[1:3] != ref[3:5] else Point(ref[1], ref[2])
    f = next(i for i in its if i[0] == ref)
    return box(*f[3])


def min_h(rect, flat=2500.0):
    x1, y1, x2, y2 = rect
    return min(hceil(x, y, flat) for x in np.linspace(x1, x2, 12) for y in np.linspace(y1, y2, 12))


def checks():
    res = []
    for floor, sheet in ((0, "R"), (0, "V"), (1, "R"), (1, "V")):
        its = items(floor, sheet)
        rooms = unary_union(list(src.room_polys(floor).values()) + ([box(7750, -8300, 10000, -6980)] if floor == 1 else [])).buffer(40, join_style=2)
        doors = door_sectors(floor, sheet)
        for f in its:
            g = box(*f[3])
            if f[6] in ("mebel", "krzeslo") and not rooms.contains(g):
                res.append(("mieści się w pomieszczeniu", floor, sheet, f[0], f"{g.difference(rooms).area / 1e6:.3f} m² poza", 1))
            if f[6] in ("mebel",):
                for name, sec in doors:
                    a = sec.intersection(g).area
                    if a > 2500:
                        res.append(("kolizja ze skrzydłem drzwi", floor, sheet, f[0], f"{name}: {a / 1e6:.3f} m²", 1))
        mebel = [f for f in its if f[6] == "mebel"]
        for i, a in enumerate(mebel):
            for b in mebel[i + 1:]:
                if box(*a[3]).intersection(box(*b[3])).area > 2500 and {a[0], b[0]} not in ({"K01", "K20"}, {"K20", "K22"}):
                    res.append(("nakładanie mebli", floor, sheet, f"{a[0]}/{b[0]}", f"{box(*a[3]).intersection(box(*b[3])).area / 1e6:.3f} m²", 1))
        for c in CLEAR:
            if c[1] != floor:
                continue
            try:
                d = geom_of(c[3], its).distance(geom_of(c[4], its))
            except StopIteration:
                continue
            res.append((f"przejście {c[0]}: {c[2]}", floor, sheet, "", f"{d / 1000:.2f} m (min {c[5] / 1000:.2f})", 0 if d >= c[5] - 1 else 1))
        if floor == 1:
            for f in its:
                if f[6] == "mebel" and f[4] and f[4] > 1200:
                    flat = None if f[2] == "2.06" else 2500.0
                    h = min_h(f[3], flat)
                    res.append((f"wysokość nad meblem {f[0]} ({f[5][:28]})", 1, sheet, f[0], f"min {h / 1000:.2f} m ≥ {(f[4] + 50) / 1000:.2f}", 0 if h >= f[4] + 50 else 1))
            for nm, rc, hmin in STAND:
                flat = None if rc[0] > 10000 and rc[1] < -12900 else 2500.0
                h = min_h(rc, flat)
                res.append((f"strefa użytkowa: {nm}", 1, sheet, "", f"min {h / 1000:.2f} m ≥ {hmin / 1000:.2f}", 0 if h >= hmin else 1))
    # unikalność wierszy (wspólne meble R/V) — zostaw pierwszy wynik dla tych samych opisów
    seen, out = set(), []
    for r in res:
        k = (r[0], r[1], r[3], r[4])
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def hcontours(msp, placer):
    """Izolinie wysokości piętra (1,20 / 1,90 / 2,10) z modelu dachu, przycięte do pomieszczeń."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rooms = src.room_polys(1)
    flatmask = unary_union([g for k, g in rooms.items() if k != "2.06"])
    xs = np.arange(2600, 17800, 50.0)
    ys = np.arange(-17300, -4400, 50.0)
    X, Y = np.meshgrid(xs, ys)
    Z = np.vectorize(lambda x, y: hceil(x, y, None))(X, Y)
    cs = plt.contour(X, Y, Z, levels=[1200, 1900, 2100])
    allr = unary_union(list(rooms.values()))
    for lev, segs in zip(cs.levels, cs.allsegs):
        for seg in segs:
            if len(seg) < 2:
                continue
            ln = LineString(seg).intersection(allr)
            for g in ([ln] if ln.geom_type == "LineString" else list(getattr(ln, "geoms", []))):
                if g.geom_type != "LineString" or g.length < 400:
                    continue
                e = L.pline(msp, list(g.coords), "W-SKOS")
                e.dxf.ltscale = 50 * 0.4
    plt.close("all")


def label_inside(msp, placer, rect, txt, h=1.5):
    x1, y1, x2, y2 = rect
    w, ht = x2 - x1, y2 - y1
    tw = L.text_width(txt, h * 50) + 0.6 * 50
    th = h * 50 * 1.4
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    if tw < w * 0.92 and th < ht * 0.9 and placer.free((cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2), 0.0, True):
        L.text(msp, txt, (cx, cy), h * 50, "W-OPIS-MEBLE", "OPIS-W", "MIDDLE_CENTER")
        placer.add_obstacle(cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)
        return True
    if tw < ht * 0.92 and th < w * 0.9 and placer.free((cx - th / 2, cy - tw / 2, cx + th / 2, cy + tw / 2), 0.0, True):
        L.text(msp, txt, (cx, cy), h * 50, "W-OPIS-MEBLE", "OPIS-W", "MIDDLE_CENTER", rot=90)
        placer.add_obstacle(cx - th / 2, cy - tw / 2, cx + th / 2, cy + tw / 2)
        return True
    return False


SHEETS = [("E2-01", 0, "R", "Układ funkcjonalny — parter (wariant rekomendowany)"),
          ("E2-02", 1, "R", "Układ funkcjonalny — piętro dziś (wariant rekomendowany)"),
          ("E2-03", 0, "V", "Warianty — parter (witryna, lustro półokrągłe, stół rozłożony)"),
          ("E2-04", 1, "V", "Warianty — piętro za ≈8 lat, 2 umywalki 2.03, kieszeń ping-ponga, strefa gry")]
NOTES = {
    "E2-01": ["UWAGI", "Kuchnia wariant 1 wg szkicu inwestora: 60 | 40 | 60 ekspres | 80 zlew | 60 zmywarka | 60 indukcja | 60;",
              "wysoka zabudowa płn. z wnęką lodówki 80 i drzwiami spiżarni licowanymi z frontami. Ściana przy półwyspie: A — GK z LED.",
              "Jadalnia: stół 200 × 100 rozkładany na wsch. do 340 (12–15 os. z hokerami). Pod schodami: szafa, robot, legowisko.",
              "Salon: TV 98\" na ścianie SN2, kominek narożny przy kominie, sofa z szezlongiem przy oknie, fotel przy kominku.",
              "1.05: kabina 110 × 120 w narożniku płd.-wsch., WC + bidetta na ścianie zach., 2 umywalki (B — Corian), nowe drzwi z 1.06.",
              "Sypialnia: łóżko wezgłowiem do ściany wsch. (kinkiety SM2/SM3 bez zmian), TV 75\" na ścianie zach., szafa 3,4 mb w przejściu.",
              "Przejścia i kolizje: tabela E2_kontrole.csv (wynik w opisie)."],
    "E2-02": ["UWAGI", "Izolinie h 1,20 / 1,90 / 2,10 z modelu dachu A03 (kalenica w osi E, skrzydło 2.06 z koszami) — korekta E0: zach. część",
              "2.05 i hol przy 2.06 leżą pod połacią skrzydła (wyżej niż w E0). Sauna 210 × 150 w narożniku płd.-zach. 2.03, drzwi od płn.;",
              "WC + bidetta na ścianie zach., wanna pod oknem dachowym, umywalka 115 i zrzut na ścianie wsch. (pas nad pralnią), kabina 100 × 100.",
              "Ping-pong: wariant B — złożony stół w niskiej części 2.06 przy drzwiach (bez przesuwania ściany, RP1 i CO03 bez zmian).",
              "Pokoje dzieci dziś: łóżka pod skosem, szafy 2,2 mb pod płaskim sufitem, biurka przy oknach (parapet 0,30 → VSG)."],
    "E2-03": ["WARIANTY PARTERU", "Kuchnia B: witryna 35 z LED na końcu półwyspu (zasłona za witryną) — półwysep użytkowy 2,05 m.",
              "Wiatrołap B: lustro półokrągłe 80 × 200 z LED zamiast dwóch pionowych.", "Jadalnia w trybie przyjęcia: stół 340, 11 krzeseł + 3 hokery.",
              "1.05 A: blat z konglomeratu + 2 umywalki podblatowe (rysunek jak B)."],
    "E2-04": ["WARIANTY PIĘTRA", "Pokoje dzieci za ≈8 lat: łóżka 120–140, biurka 140 z lampą zadaniową przy oknach, szafy bez zmian.",
              "2.03 B: 2 umywalki na blacie 140, zrzut w szafce umywalkowej — przy płn. umywalce h ≈1,95 m.",
              "Ping-pong A: kieszeń w 2.07 (1,65 × 0,75, h 1,6–2,0) dostępna z 2.06; RP1 przeniesiona na ścianę płn. (x 5,6–6,7), CO03 przesunięty.",
              "Strefa gry: stół 274 × 153 wzdłuż kalenicy + strefy graczy; bieżnię i orbitrek trzeba odsunąć (składane / na kółkach)."],
}


def build_sheet(num, floor, sheet, title):
    P.LATER.clear()
    L.REV, L.STADIUM = "E2", "Stadium: KONCEPCJA • etap E2 układ funkcjonalny • 2026-12-10"
    doc, msp, labels = P.load_base(floor)
    for nm, col in (("W-MEBLE", 7), ("W-OPIS-MEBLE", 7), ("W-PRZEJSCIA", 30), ("W-STREFY", 8)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=25 if nm == "W-MEBLE" else 13)
    sh = L.Sheet(msp, "A2", 50.0, (-2300.0, -19200.0), num, title, "Koncepcja wnętrz Bagnówka — rzut z meblami 1:50, wymiary przejść w m; podkład W01/W02 + E0")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(418, 402)), cell=400.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(418, 10), *sh.m(590, 410))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))
    P.base_obstacles(msp, placer)
    P.PL[0] = placer
    its = items(floor, sheet)
    for f in its:
        x1, y1, x2, y2 = f[3]
        if f[6] == "krzeslo":
            msp.add_circle(((x1 + x2) / 2, (y1 + y2) / 2), min(x2 - x1, y2 - y1) / 2, dxfattribs={"layer": "W-MEBLE"})
        else:
            e = L.rect(msp, x1, y1, x2, y2, "W-STREFY" if f[6] == "strefa" else "W-MEBLE")
            if f[6] == "strefa":
                e.dxf.linetype = "DASHED"
                e.dxf.ltscale = 50 * 0.3
    for name, fl, h, dc, do, w, shs in NEW_DOORS:
        if fl == floor and sheet in shs:
            a0, a1 = math.degrees(math.atan2(dc[1], dc[0])), math.degrees(math.atan2(do[1], do[0]))
            msp.add_arc(h, w, min(a0, a1), max(a0, a1), dxfattribs={"layer": "W-MEBLE"})
            L.line(msp, h, (h[0] + do[0] * w, h[1] + do[1] * w), "W-MEBLE")
    if floor == 1:
        hcontours(msp, placer)
        L.line(msp, (5722, -9578), (9882, -9578), "W-MEBLE")
    # przejścia (wymiary)
    for c in CLEAR:
        if c[1] != floor:
            continue
        try:
            ga, gb = geom_of(c[3], its), geom_of(c[4], its)
        except StopIteration:
            continue
        from shapely.ops import nearest_points
        pa, pb = nearest_points(ga, gb)
        if pa.distance(pb) < 200:
            continue
        L.line(msp, (pa.x, pa.y), (pb.x, pb.y), "W-PRZEJSCIA")
        P.tag(msp, placer, [(f"{pa.distance(pb) / 1000:.2f}".replace(".", ","), 1.5, "OPIS-WB")], ((pa.x + pb.x) / 2, (pa.y + pb.y) / 2), r=60,
              color=30, rings=40)
    for e in list(msp):
        if e.dxf.layer.startswith("W-") and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
    # opisy mebli: w środku, jeśli się mieści; inaczej z odnośnikiem
    for f in its:
        if not f[5]:
            continue
        if not label_inside(msp, placer, f[3], f[5]):
            x1, y1, x2, y2 = f[3]
            P.tag(msp, placer, [(f[5], 1.5, "OPIS-W")], ((x1 + x2) / 2, (y1 + y2) / 2), r=max(60, min(x2 - x1, y2 - y1) / 2), rings=50)
    for name, (x, y) in labels:
        if name in src.OZC:
            row = next(r for r in P.E0["rooms"] if r[0] == name)
            P.tag(msp, placer, [(f"{name} {row[1]}", 2.2, "OPIS-B"), (f"{row[4]:.2f} m²".replace(".", ","), 1.7, "OPIS")], (x, y), r=50,
                  prefer=[(0, 0), (0, -1), (0, 1), (1, 0), (-1, 0)], leader=False, prio=0)
    P.flush()
    y = 398
    for i, ln in enumerate(NOTES[num]):
        sh.t(ln, 424, y, 2.2 if i == 0 else 1.75, "S-OPISY", "OPIS-B" if i == 0 else "OPIS")
        y -= 5.0 if i == 0 else 3.9
    y -= 3
    for a, b in (("▭ —", "meble i zabudowy (wys. w CSV E2_meble)"), ("▭ - - -", "strefy: rozkładanie, gra, sofa po rozłożeniu"),
                 ("— 1,17", "przejście / odstęp [m] (kontrola P01–P21)"), ("- - -", "izolinie h 1,20 / 1,90 / 2,10 m (piętro)")):
        sh.t(a, 424, y, 1.8, "S-OPISY", "OPIS-B")
        sh.t(b, 445, y, 1.8, "S-OPISY")
        y -= 4.4
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path


MATRIX = [  # decyzja, wariant, funkcja, światło, ergonomia, przechowywanie, akustyka, WE, WS, WK, Δ koszt [zł], rekomendacja
    ("Ściana przy półwyspie", "A: GK z LED (kieszeń zasłony)", 4, 5, 5, 3, 3, 1, 0, 0, 0, "TAK — czysta bryła, pełna długość półwyspu (2,40), wybór Emilii i [S]"),
    ("Ściana przy półwyspie", "B: witryna 35 z LED", 4, 4, 4, 4, 3, 1, 0, 0, 3500, "nie — dzieli strefę, skraca półwysep do 2,05 m"),
    ("Lustro w wiatrołapie", "A: 2 pionowe z LED", 5, 5, 5, 3, 3, 1, 0, 0, 0, "TAK — geometria zgodna ze stylem (bez obłych form)"),
    ("Lustro w wiatrołapie", "B: półokrągłe 80 × 200", 5, 5, 5, 3, 3, 1, 0, 0, 800, "możliwe jako akcent"),
    ("Umywalki 1.05", "A: konglomerat + 2 podblatowe", 4, 4, 4, 4, 3, 0, 1, 0, 0, "tańszy, twardszy blat"),
    ("Umywalki 1.05", "B: Corian zintegrowany 2 umywalki", 5, 4, 5, 4, 3, 0, 1, 0, 6000, "TAK — bez fug, efekt z inspiracji; rysy matowego Coriana usuwalne"),
    ("Umywalki 2.03", "A: 1 umywalka 115 z szafką 3 przegrody", 4, 4, 5, 5, 3, 0, 1, 0, 0, "TAK — stoi w strefie h ≥ 2,08 m"),
    ("Umywalki 2.03", "B: 2 umywalki na blacie 140", 4, 4, 3, 4, 3, 0, 2, 0, 1800, "nie — płn. umywalka pod skosem h ≈1,95 m"),
    ("Ping-pong", "A: kieszeń w 2.07 (przesunięcie/obudowa)", 4, 3, 4, 5, 4, 2, 1, 1, 7500, "dopuszczalny, jeśli stół ma być niewidoczny"),
    ("Ping-pong", "B: stół złożony w niskiej części 2.06", 4, 3, 4, 3, 4, 0, 0, 0, 0, "TAK — bez zmian ściany, RP1 i CO03"),
    ("Pokoje dzieci", "dziś: łóżka pod skosem, strefy zabawy", 5, 4, 4, 4, 4, 0, 0, 0, 0, "etap II"),
    ("Pokoje dzieci", "za ≈8 lat: łóżka 120–140, biurka 140 przy oknach", 5, 5, 5, 4, 4, 0, 0, 0, 0, "gniazda i światło biurek przewidziane już w E4"),
]
WEIGHTS = (0.25, 0.15, 0.25, 0.15, 0.10)   # funkcja, światło, ergonomia, przechowywanie, akustyka; koszt zmian −0,1 pkt / pozycję

WS = [("WS-01", "1.11", "Zmywarka ZM1 na płd. od zlewu", "(2,90; −10,55)", "(2,97; −11,68)", "podejście ZW + odpływ w szafce 60"),
      ("WS-02", "1.11", "Zlew Z1 + filtr RO w osi okna", "(2,90; −11,20)", "(2,97; −10,98)", "bez zmiany trasy (Δ 0,23 m)"),
      ("WS-03", "1.11", "Okap — pion Ø150/Ø200 w osi płyty", "(2,92; −12,85)", "(2,92; −12,28)", "przejście przez strop i trasa w 2.07"),
      ("WS-04", "1.05", "2 umywalki zamiast U1", "(16,70; −7,90)", "(16,20; −7,87) i (17,00; −7,87)", "2 podejścia, syfony podblatowe"),
      ("WS-05", "1.05", "WC1 + bidetta na ścianę zach.", "(17,45; −9,47)", "(15,71; −9,45)", "stelaż przy ścianie SD, odpływ Ø110 do pionu"),
      ("WS-06", "1.05", "N1: kabina 110 × 120 z odpływem liniowym", "(17,30; −10,50)", "(17,09; −10,38)", "K3; spadki w wylewce — etap I"),
      ("WS-07", "2.03", "U3 → umywalka 115 na ścianie wsch.", "(8,00; −5,95)", "(11,90; −6,67)", "podejścia z pionu przy KS1"),
      ("WS-08", "2.03", "WC3 + bidetta na ścianę zach.", "(9,61; −4,80)", "(7,85; −6,45)", "odpływ Ø110 w warstwie EPS do KS1 (≈4,2 m, i ≥ 2 %)"),
      ("WS-09", "2.03", "W1 wanna pod oknem dachowym", "(11,06; −5,00)", "(9,10; −5,00)", "bateria podtynkowa — korpus etap I"),
      ("WS-10", "2.03", "N2 kabina 100 × 100", "(11,65; −8,05)", "(11,65; −7,80)", "K3; odpływ liniowy poza pasem zrzutu"),
      ("WS-11", "2.03/1.03", "Zrzut prania Ø300", "—", "(11,92; −5,85)", "pętle CO-02 omijają otwór; WK-01"),
      ("WS-12", "parter/piętro", "Podłogówka bez pętli pod stałą zabudową", "—", "kuchnia, 1.12, 1.06/1.07, pod schodami, sauna, wanna", "korekta pętli CO01–CO03")]
WE = [("WE-01", "Ku3", "Taśma podszafkowa przy ścianie płd. — brak szafek wiszących", "przenieść do wnęki kącika kawowego (K04)"),
      ("WE-02", "Ku2", "Lampa liniowa nad półwyspem — oś półwyspu", "(5,07; −11,98) → (4,93; −11,98)"),
      ("WE-03", "S1a/S1b", "Oprawy nad sofą (S1a nad siedziskiem)", "przenieść poza sofę (zasada E4: bez oczek nad sofą)"),
      ("WE-04", "nowy", "Przycisk przy drzwiach 1.06 → 1.05 (światło 1.05)", "stacja 1-klaw. w 1.06"),
      ("WE-05", "nowy", "Panel PoE 2.03 poza strefami", "R-11"),
      ("WE-06", "J1", "Lampa nad stołem — oś stołu (7,90; −11,53)", "Δ 0,04 m — w tolerancji puszki"),
      ("WE-07", "Ł2", "LED lustra 1.05 nad blatem 160", "puszka (16,60; −7,62), h 2,00"),
      ("WE-08", "ŁP2.03.04", "LED lustra 2.03 na ścianie wsch.", "(7,89; −5,07) → (12,15; −6,67)")]
WK = [("WK-01", "Otwór zrzutu Ø300 w stropie, oś (11,92; −5,85)", "przed zbrojeniem stropu"),
      ("WK-02", "Nadproże wnęki 1.05 w ścianie SD 1.05/1.06 (wnęka 110 × 30, obudowa po stronie garderoby)", "przed tynkami"),
      ("WK-03", "Nadproże wnęki 2.03 (ściana z baterią natryskową)", "przed tynkami"),
      ("WK-04", "Otwór drzwiowy 1.06 → 1.05 z nadprożem (ściana SD)", "przed tynkami"),
      ("WK-05", "Parapet O1 +1,05 (okno 1,70 × 1,25) — uzgodnienie z autorem PB", "przed zamówieniem okien")]


def main():
    paths = [build_sheet(*s) for s in SHEETS]
    chk = checks()
    n_err = sum(r[5] for r in chk)
    with open(CSVD / "E2_kontrole.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kontrola", "Kondygnacja", "Arkusz (R/V)", "Element", "Wynik", "Błąd"])
        w.writerows(chk)
    with open(CSVD / "E2_meble.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ID", "Kondygnacja", "Pomieszczenie", "x1", "y1", "x2", "y2", "Wysokość [mm]", "Opis", "Rodzaj", "Arkusze"])
        for it in F_:
            w.writerow([it[0], it[1], it[2], *it[3], it[4], it[5], it[6], "".join(sorted(it[7]))])
    rows = []
    for m in MATRIX:
        score = sum(wt * v for wt, v in zip(WEIGHTS, m[2:7])) - 0.1 * (m[7] + m[8] + m[9])
        rows.append((*m[:7], f"WE {m[7]} / WS {m[8]} / WK {m[9]}", m[10], f"{score:.2f}".replace(".", ","), m[11]))
    for name, data, head in (("macierz", rows, ["Decyzja", "Wariant", "Funkcja", "Światło", "Ergonomia", "Przechowywanie", "Akustyka", "Zmiany w branżach", "Δ koszt [zł]", "Ocena", "Rekomendacja"]),
                             ("rejestr_WS_wstepny", WS, ["ID", "Pom.", "Zmiana", "Było (PW IS)", "Jest", "Uwagi"]),
                             ("rejestr_WE_wstepny", WE, ["ID", "ID rev2", "Zmiana", "Uwagi"]), ("rejestr_WK_wstepny", WK, ["ID", "Zmiana", "Termin"])):
        with open(CSVD / f"E2_{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(head)
            w.writerows(data)
    json.dump(dict(errors=n_err, checks=len(chk), sheets=[str(p) for p in paths]), open(src.DATA / "e2.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(f"kontrole: {len(chk)}, błędów: {n_err}")
    for r in chk:
        if r[5]:
            print("  !!", r)


if __name__ == "__main__":
    main()
