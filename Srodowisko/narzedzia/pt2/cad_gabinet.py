# -*- coding: utf-8 -*-
"""Bramka 1 (Funkcja 2D) z nakładką Smart Home: gabinet 1.04 — koncepcja 2026-12-19, do akceptacji inwestora.

Arkusze (DXF → CADCraft MCP → DWG + PDF). Geometria wyłącznie z gab_dane.py, tej samej co wizualizacje render_gabinet.py:
  F-1.04_01_Rzut          A1, 1:20 — rzut z kreskowaniem murów, zabudową, meblami, sprzętem, stolarką z łukami otwierania (drzwi,
                          skrzydła okien, witryna, komoda), wymiarami w mm, kontrolą ergonomii (wymiary, scenariusze z ludźmi,
                          obliczenia oświetlenia), nakładką punktów EL/SH (warstwy O-, E-, T-, S-), wariantem S (sypialnia na starość,
                          1:50), zestawieniem i decyzjami.
  F-1.04_02_Rozwiniecia   A1, 1:25 — widoki A (ściana zach.: witryna, komoda, drukarka), B (płn.: okno O4, biurko, panel), C (wsch.:
                          okno O3, roślina, punkty przy łóżku), D (płd.: kanapa, stolik, drzwi) + detale S1 witryna (1:10), S2 stanowisko
                          drukarki (1:10), S3 stanowisko pracy (1:20).
  F-1.04_03_SmartHome     A1, 1:25 — nakładka punktów zwymiarowana od lic ścian, tabela punktów (sterowanie, zmiana względem bazy),
                          logika L0/L1/L2, bilans modułów boneIO / SATEL — propozycja do Bramki 3 (baza punktów bez zmian).
Uruchomienie:  Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\narzedzia\\pt2\\cad_gabinet.py
Wynik: Srodowisko/_build/parter/_robocze/dxf_pokoje/F-1.04_0x_*.dxf (druk: CADCraft, układ = numer arkusza, fit:false).
"""
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU.parent))
sys.path.insert(0, str(TU.parent / 'ogrod'))
sys.path.insert(0, str(TU))

from shapely.affinity import translate  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import gab_dane as D  # noqa: E402
import src as OG  # noqa: E402  — ściany parteru z modelu domu (budynek.yaml + architektura.yaml)
from bagnowka.cad import Rys  # noqa: E402
from cad_pokoje import _draw_view_marker, _sym_czujnik, _sym_gniazdo, _sym_lacznik, _sym_oprawa, _sym_wypust24  # noqa: E402
from model_pt2 import O, m, pts  # noqa: E402

OUT = O / '_robocze' / 'dxf_pokoje'
OUT.mkdir(parents=True, exist_ok=True)
STADIUM = 'rev. 4 — BRAMKI 1 i 2 ZATWIERDZONE przez inwestora'
DATA = '2026-12-20'                    # data wydania arkuszy gabinetu (tabelka); model domu ma własną datę
H = D.H
XF = D.XW + D.WD                      # lico frontów zabudowy ściany zach.

KOL = {  # wypełnienia [RGB] — jasne odcienie materiałów, czytelne w druku
    'dab_blat': (228, 208, 180), 'kaszmir': (226, 220, 210), 'cokol': (120, 112, 104), 'boucle': (236, 231, 222), 'len': (238, 232, 222),
    'dywan': (240, 236, 229), 'zaslona': (232, 226, 216), 'czarny': (64, 64, 68), 'donica': (200, 166, 136), 'kaszmir_c': (204, 196, 182),
    'ekran': (52, 52, 58), 'siatka': (214, 214, 216), 'drukarka': (150, 152, 156), 'ams': (196, 198, 200), 'kamien': (200, 200, 198),
    'szklo': (214, 232, 236), 'antracyt': (90, 92, 96), 'led': (255, 206, 110), 'led4k': (255, 226, 170), 'sufit': (247, 246, 243),
    'len_tap': (226, 220, 208), 'alu': (200, 202, 204), 'obraz': (240, 238, 232), 'szyba_rama': (60, 60, 64), 'filc_ciemny': (90, 92, 96),
    'trawertyn': (214, 198, 176),
    'bugatti': (40, 80, 150), 'lambo': (130, 190, 60), 'ferrari': (200, 40, 40), 'mclaren': (240, 190, 30), 'porsche': (240, 120, 30), 'koenigsegg': (130, 134, 140),
}
NR = {'BRK': 1, 'MON': 2, 'KRZ': 3, 'KWI': 4, 'WIT': 5, 'KOM': 6, 'DRK': 7, 'TV': 8, 'PTV': 8, 'SOF': 9, 'LOZ': 9, 'OBR1': 10, 'OBR2': 10, 'OBR3': 10, 'STO': 11, 'SZN': 11,
      'G1': 12, 'DYW': 13}
ZESTAWIENIE = [  # nr, element, wymiary [mm], materiał i uwagi
    (1, 'Biurko z regulacją wysokości', '1800 × 800, h 620…1270', 'stelaż elektryczny 2-silnikowy czarny mat, pamięć pozycji (siedząco +0,75, stojąco ok. +1,15); blat dąb F2 25 mm; kosz kablowy z listwą i stacją dokującą; prowadnica kabli do GN7 / LAN01 (ramki poziome +0,30)'),
    (2, 'Monitor 49″ 32:9 + lampka monitorowa', 'ok. 1140 × 370, krzywizna 3800R', 'np. Dell U4924DW (do potw.), ramię gazowe VESA 100; lampka monitorowa do ekranów zakrzywionych (np. BenQ ScreenBar Halo 2), USB-C; laptop na podstawce z lewej'),
    (3, 'Fotel ergonomiczny', 'podstawa Ø 700, siedzisko h 420…520', 'siatka, regulacja lędźwi i głębokości siedziska, podłokietniki 4D, zagłówek; kółka miękkie (panele P3)'),
    (4, 'Roślina na biurku', 'donica Ø 140, wys. z rośliną ok. 0,43 m', 'np. pilea peperomioides lub zamiokulkas; prawy tylny narożnik blatu — światło z O3 i O4, poza polem monitora, myszy i lampki; przy drzwiach wolne przejście (uwaga inwestora: fikus przy kanapie nie pasował)'),
    (5, 'Witryna LEGO', '800 × 450 × 2200 + blenda 40', 'w narożniku przy O4, połączona bokiem z komodą (jeden mebel); korpus F4, plecy antracyt; dno ekspozycji dąb F2 w linii blatu komody +0,70; 6 poziomów co 243 (h 0,70…2,16), półki ESG 8; drzwi VSG 33.1 (filtr UV 99 %) w ramie alu czarnej, zamek, uszczelka; LED G5 4000 K CRI ≥ 95; 2 szuflady w linii szuflad komody'),
    (6, 'Komoda pod TV (lowboard)', '1800 × 450 × 700 = 3 × 600', 'korpus i fronty F4 push-to-open, szuflady M2 i M3 w jednej linii (fronty 284 / 282, fuga 3, front–blat 4), blat dąb F2 25, cokół pełny 100 cofnięty 80 z LED nocnym (jak konsola 1.07) i kratkami wentylacyjnymi — pod zabudową jest ogrzewana podłoga, kotwienie do SW11; M1 — otwarta wnęka drukarki wyłożona antracytem jak plecy witryny; M2 — szuflada z AMS + szuflada filamentów (szczelna, pochłaniacz wilgoci); M3 — szuflada + teczki zawieszkowe A4 (rama wg karty Blum, do potw.)'),
    (7, 'Drukarka 3D Bambu Lab P1S + AMS', '389 × 389 × 458; AMS 368 × 283 × 224', 'karta producenta: 12,95 kg (+ AMS 2,5 kg); we wnęce M1 na płycie granitowej 30 i 4 podkładkach tłumiących, na dnie 36 mm, które leży na cokole pełnym — podłoże nie buja się; AMS w szufladzie M2, rury PTFE przez przegrodę; GN3D we wnęce, czujka dymu DET09 nad nią'),
    (8, 'TV 65″ na zabudowie z LED', f'TV ok. 1446 × 832 × 45; zabudowa {D.PY1 - D.PY0} × {D.PZ1 - D.PZ0} × 69', 'zabudowa MDF 19 ryflowana (frezy pionowe 8 × 4 co 50) lakier supermat F4 kaszmir — ta sama barwa co komoda i witryna; połączona bokiem z witryną, stoi na blacie komody, góra w linii witryny +2,20; rama ukryta 50 kotwiona do SW11 (bez kucia), uchwyt TV w wycięciu 900 × 450; kable w przestrzeni 50 → przepust 80 × 40 w blacie → M3; LED G6 halo 2700 K na krawędzi górnej i płd.'),
    (9, 'Kanapa rozkładana DL', '2050 × 990, siedzisko h 450', '3-osobowa, w narożniku płd.-wsch., spanie ok. 1960 × 1400 równolegle do ściany łazienki, pojemnik na pościel; bouclé jasne; po rozłożeniu = obrys łóżka 140 × 200 (wariant S)'),
    (10, 'Galeria zdjęć nad kanapą', '3 × 500 × 700, odstęp 60, h +1,05…+1,75', 'tryptyk w ramach alu czarnych 20 × 25 z passe-partout 80, szkło akrylowe antyrefleksyjne; oś galerii = oś kanapy, dół 200 nad oparciem; zawieszki z blokadą (wariant S — nad łóżkiem bez szkła); tło wideorozmów — zdjęcia neutralne'),
    (11, 'Stoliczek przy kanapie', 'Ø 400 × 500', 'blat trawertyn Ś9 na czarnej kolumnie stalowej, przy oknie O3; lampka z abażurem lnianym w gnieździe sterowanym GN8a; w wariancie S w tym miejscu szafka nocna 380 × 380 × 500, nad nią KL4 i GN8 (jedna ramka)'),
    (12, 'Oprawa centralna G1', 'Ø 600 × 140', 'natynkowa, klosz lniany + dyfuzor opal, 3000 K, CRI ≥ 90, ≥ 5000 lm, UGR ≤ 19, ściemniana (DIM2)'),
    (13, 'Dywan', '2000 × 1200', 'wełna, płasko tkany, greige — przed kanapą, poza strefą kółek fotela'),
    (14, 'Okna O3, O4 — żaluzje fasadowe N1, N2', 'zewnętrzne, lamele C80', 'bez karniszy, maskownic i zasłon (uwaga inwestora): zacienienie, prywatność i zaciemnienie nocą (lamele zamknięte); każde okno osobno z klawiszy KL3-ROL przy wejściu, sceny, wiatr (L0)'),
    (15, 'Osprzęt Simon 55 Line, kaszmir mat', 'ramki 90 / 161 / 232 / 303 × 90 × 7,5', 'wszystkie ramki poziome; osie +0,30 gniazda, +0,70 przy łóżku, +1,05 klawisze, +1,50 czujniki; przy wejściu trzy ramki 2× w jednej osi x 15,13; piktogramy na klawiszach; puszki podwójne i poczwórne z przegrodą tam, gdzie SELV sąsiaduje z 230 V (arkusz F-1.04_03)'),
]

# ====================================================================== ŚCIANY (model domu, PW K)
REG = box(13050, -8250, 18450, -2950)
OTWORY = [box(14600, -3800, 15700, -3300), box(17630, -5669, 18200, -4769), box(14020, -7620, 14940, -7360)]


def okrag(c, r_, n=36):
    return Polygon([(c[0] + r_ * math.cos(2 * math.pi * i / n), c[1] + r_ * math.sin(2 * math.pi * i / n)) for i in range(n)])


def luk(r, c, R_, a0, a1, w='K-STREFA', lt='KRESKOWA', lw=9):
    return r.m.add_arc(c, R_, a0, a1, dxfattribs={'layer': w, 'linetype': lt, 'lineweight': lw})


def sciany(dx=0, dy=0):
    out = []
    for k, kl, w, b in OG.sciany_parteru():
        g = b.intersection(REG)
        if g.is_empty:
            continue
        g = g.difference(unary_union(OTWORY))
        if not g.is_empty:
            out.append((k, kl, w, translate(g, dx, dy)))
    return out


def podklad(r, sc, dx=0, dy=0, opisy=True):
    for k, kl, w, g in sciany(dx, dy):
        r.wypelnij(g, (236, 234, 230))
        r.kreskuj(g, 'EPS' if w == 'ociep' else 'MUR', sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=50 if w == 'rdzen' else 25)
    T = lambda x, y: (x + dx, y + dy)
    tynk = LineString([T(D.XW, D.YN), T(D.XE, D.YN), T(D.XE, D.YS), T(D.XW, D.YS), T(D.XW, D.YN)])
    tynk = tynk.difference(unary_union([translate(o, dx, dy) for o in OTWORY]).buffer(16))
    r.linie(tynk, 'A-SCIANA-WYKONCZ', lineweight=25)
    # okno O4 — RU, zawiasy zach. (propozycja)
    x0, x1 = D.OKNO_O4[:2]
    r.wielokat(box(*T(x0, -3690), *T(x1, -3610)), 'A-STOLARKA', lineweight=35)
    r.linia(T(x0 + 60, -3650), T(x1 - 60, -3650), 'A-STOLARKA', lineweight=18)
    hx, hy = D.ZAWIAS_O4
    L4 = x1 - x0 - 30
    luk(r, T(hx, hy), L4, 270, 360, 'A-OTWIERANIE', 'KRESKOWA', 13)
    r.linia(T(hx, hy), T(hx, hy - L4), 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=13)
    # okno O3 — RU, zawiasy płd. (propozycja)
    y0, y1 = D.OKNO_O3[:2]
    r.wielokat(box(*T(17690, y0), *T(17770, y1)), 'A-STOLARKA', lineweight=35)
    r.linia(T(17730, y0 + 60), T(17730, y1 - 60), 'A-STOLARKA', lineweight=18)
    hx, hy = D.ZAWIAS_O3
    L3 = y1 - y0 - 30
    luk(r, T(hx, hy), L3, 90, 180, 'A-OTWIERANIE', 'KRESKOWA', 13)
    r.linia(T(hx, hy), T(hx - L3, hy), 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=13)
    # drzwi D-1.04 — zawias zach., skrzydło otwarte 90°
    hx, hy = D.ZAWIAS
    r.wielokat(box(*T(hx, hy), *T(hx + 44, hy + D.SKRZYDLO)), 'A-STOLARKA', lineweight=35)
    luk(r, T(hx, hy), D.SKRZYDLO, 0, 90, 'A-OTWIERANIE', 'Continuous', 18)
    if opisy:
        r.tekst('O4 RU 110/230', T(15150, -3180), 1.8, sc, 'MC', 'A-STOLARKA', tlo=True)
        r.tekst('zawiasy zach. (propozycja D6)', T(15150, -3060), 1.8, sc, 'MC', 'A-STOLARKA', tlo=True)
        r.tekst('O3 RU 90/230 — zawiasy płd. (D6)', T(18300, -5219), 1.8, sc, 'MC', 'A-STOLARKA', rot=90, tlo=True)
        r.tekst('D-1.04 80/205', T(14480, -7880), 1.8, sc, 'MC', 'A-STOLARKA', tlo=True)
        r.tekst('1.02 KOMUNIKACJA', T(14480, -8120), 1.8, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
        r.tekst('1.05 ŁAZIENKA (umywalki U1A, U1B za ścianą)', T(16620, -7950), 1.8, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
        r.tekst('1.03 PRALNIA', T(13400, -6100), 1.8, sc, 'MC', 'A-POMIESZCZENIE', rot=90, tlo=True)


# ====================================================================== RZUT: meble, zabudowa, sprzęt
def kol(e):
    return KOL.get(e['mat'], (245, 245, 245))


def zigzag(r, x0, x1, y, amp=40, krok=70):
    p, x, s = [], x0, 1
    while x <= x1:
        p.append((x, y + s * amp))
        x += krok
        s = -s
    r.lam(p, 'W-MEBLE', lineweight=18)


def monitor_luk(r, dx=0, dy=0):
    """Ekran zakrzywiony 3800R — lico (łuk) i tył."""
    R, w = 3800, 1140
    cx, cy = D.KRZ[0] + dx, -4110 - R + dy
    a = math.degrees(math.asin(w / 2 / R))
    for rr, lw in ((R, 35), (R + 60, 18)):
        luk(r, (cx, cy), rr, 90 - a, 90 + a, 'W-AGD', 'Continuous', lw)


def meble_rzut(r, sc, tryb='dzien', dx=0, dy=0, uproszczony=False):
    E = {e['id']: e for e in D.elementy(tryb)}
    T = lambda x, y: (x + dx, y + dy)
    B = lambda x0, y0, x1, y1: box(*T(x0, y0), *T(x1, y1))
    rysuj = ['DYW', 'OBR1', 'OBR2', 'OBR3', 'BRK', 'WIT', 'KOM', 'DRK', 'PTV', 'TV', 'SZN', 'SOF', 'LOZ', 'LOZ-z']
    for k in rysuj:
        if k not in E:
            continue
        e = E[k]
        x0, y0, _, x1, y1, _ = e['b']
        g = B(x0, y0, x1, y1)
        if k == 'DYW':
            r.wielokat(g, 'W-MEBLE', linetype='KRESKOWA', lineweight=13)
            continue
        r.wypelnij(g, kol(e))
        lw = 35 if e['warstwa'] == 'W-ZABUDOWA' else 25
        r.wielokat(g, e['warstwa'], lineweight=lw)
    if 'STO' in E:                                                  # stoliczek okrągły
        x0, y0, _, x1, y1, _ = E['STO']['b']
        c, rr = T((x0 + x1) / 2, (y0 + y1) / 2), (x1 - x0) / 2
        r.wypelnij(okrag(c, rr, 40), KOL['trawertyn'])
        r.wielokat(okrag(c, rr, 40), 'W-MEBLE', lineweight=25)
    c = T(D.KWI[0], D.KWI[1])                                       # kwiatek na biurku: doniczka + korona
    r.wypelnij(okrag(c, D.KWI[2]), KOL['donica'])
    r.wielokat(okrag(c, D.KWI[2]), 'W-MEBLE', lineweight=18)
    r.wielokat(okrag(c, 110, 14), 'W-MEBLE', linetype='KRESKOWA', lineweight=9)
    if uproszczony:
        return
    # biurko: monitor (łuk), laptop, klawiatura, stelaż przerywany, kosz kablowy
    monitor_luk(r, dx, dy)
    for k in ('LAP', 'KLW', 'MYS', 'PDK'):
        x0, y0, _, x1, y1, _ = E[k]['b']
        r.wielokat(B(x0, y0, x1, y1), 'W-AGD', lineweight=9)
    for k in ('BRK-sL', 'BRK-sP', 'BRK-kosz'):
        x0, y0, _, x1, y1, _ = E[k]['b']
        r.wielokat(B(x0, y0, x1, y1), 'W-MEBLE', linetype='KRESKOWA', lineweight=9)
    # fotel: podstawa Ø 700 (5 ramion), siedzisko, oparcie
    cx, cy = T(*D.KRZ)
    r.wielokat(okrag((cx, cy), 350, 40), 'W-MEBLE', linetype='KRESKOWA', lineweight=9)
    for i in range(5):
        a = math.radians(90 + 72 * i)
        r.linia((cx, cy), (cx + 330 * math.cos(a), cy + 330 * math.sin(a)), 'W-MEBLE', lineweight=9)
    r.wypelnij(B(D.KRZ[0] - 250, D.KRZ[1] - 230, D.KRZ[0] + 250, D.KRZ[1] + 250), KOL['siatka'])
    r.wielokat(B(D.KRZ[0] - 250, D.KRZ[1] - 230, D.KRZ[0] + 250, D.KRZ[1] + 250), 'W-MEBLE', lineweight=25)
    r.wielokat(B(D.KRZ[0] - 240, D.KRZ[1] - 330, D.KRZ[0] + 240, D.KRZ[1] - 250), 'W-MEBLE', lineweight=25)
    # witryna: półka szklana (przerywana), drzwi z łukiem (zawias przy boku płn.)
    r.wielokat(B(D.XW + 18, D.WY0 + 18, XF - 30, D.WY1 - 18), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=9)
    r.linia(T(XF - 12, D.WY0 + 2), T(XF - 12, D.WY1 - 2), 'W-FRONTY', lineweight=25)
    luk(r, T(XF, D.WY1 - 2), D.WY1 - D.WY0 - 4, 270, 360)
    # komody: podział modułów, wnęka M1 otwarta, fronty M2/M3, wysuw szuflad; zabudowa TV i TV (nad cięciem — przerywane)
    for y in (D.M1[1], D.M2[1]):
        r.linia(T(D.XW, y), T(XF, y), 'W-ZABUDOWA', lineweight=18)
    r.linia(T(XF - 19, D.M2[0]), T(XF - 19, D.LY1), 'W-FRONTY', lineweight=13)
    for ya, yb in (D.M2, D.M3):
        r.wielokat(B(XF, ya + 20, XF + 450, yb - 20), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    for t, (ya, yb) in (('M1 wnęka drukarki', D.M1), ('M2 AMS / filamenty', D.M2), ('M3 dokumenty A4', D.M3)):
        r.tekst(t, T(D.XW + 300 if t.startswith('M1') else D.XW + 140, (ya + yb) / 2), 1.8, sc, 'MC', 'X-OPISY', rot=90, tlo=True)
    x0, y0, _, x1, y1, _ = E['DRK']['b']                           # drukarka: drzwiczki (zawias lewy = płd.)
    luk(r, T(x1, y0), y1 - y0, 0, 90)
    x0, y0, _, x1, y1, _ = E['AMS']['b']
    r.wielokat(B(x0, y0, x1, y1), 'W-AGD', linetype='KRESKOWA', lineweight=9)

    # kanapa: siedziska, oparcie, boki; obrys po rozłożeniu
    if 'SOF' in E:
        r.linia(T(D.SX0 + 180, D.SY0 + 220), T(D.SX1 - 180, D.SY0 + 220), 'W-MEBLE', lineweight=18)
        for x in (D.SX0 + 180, D.SX1 - 180):
            r.linia(T(x, D.SY0), T(x, D.SY1), 'W-MEBLE', lineweight=18)
        xm = (D.SX0 + D.SX1) / 2
        r.linia(T(xm, D.SY0 + 220), T(xm, D.SY1), 'W-MEBLE', lineweight=9)
        r.wielokat(B(D.SX0, D.SY1, D.SX1, D.SY1R), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
        r.tekst('po rozłożeniu = łóżko 140 × 200 (wariant S)', T(xm - 150, D.SY1 + 280), 1.8, sc, 'MC', 'K-STREFA', tlo=True)
    if 'LOZ' in E:
        for yp in (-6990, -6260):
            r.wielokat(B(D.XE - 560, yp - 320, D.XE - 120, yp + 320), 'W-MEBLE', lineweight=13)
        r.linia(T(D.XE - 640, D.YS), T(D.XE - 640, D.LOZ[3]), 'W-MEBLE', lineweight=13)
    # stoliczek: lampka (nad cięciem)
    x0, y0, _, x1, y1, _ = E['LMN']['b']
    r.wielokat(okrag(T((x0 + x1) / 2, (y0 + y1) / 2), 125), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    # oprawa G1 (nad cięciem)
    r.wielokat(okrag(T(D.XC, D.YC), 300, 48), 'A-NAD', linetype='KRESKOWA', lineweight=13)


def numery_rzut(r, sc):
    poz = {1: (15950, -4480), 2: (16250, -4200), 3: (16300, -5260), 4: (17450, -4270), 5: (14140, -4224), 6: (14200, -5150), 7: (14180, -6124),
           8: (14600, -5524), 9: (16100, -6750), 10: (16250, -7200), 11: (17080, -5560), 12: (16120, -5480), 13: (15500, -6000)}
    for n, p in poz.items():
        r.numer(str(n), p, sc)


def nazwa_rzut(r, sc):
    a = (D.XE - D.XW) * (D.YN - D.YS) / 1e6
    r.tekst('1.04 GABINET', (15250, -5230), 2.6, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst(f'{a:.2f} m² • P3 panel dąb • h 2,80'.replace('.', ','), (15250, -5360), 1.8, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)


def ergonomia_rzut(r, sc):
    W = r.wymiary
    W([D.BY0, D.SY1], 16450, sc, 'y', j='mm')                         # strefa fotela: biurko → kanapa
    W([D.BY0, D.SY1R], 15830, sc, 'y', j='mm')                        # tryb gościnny
    W([XF, D.SX0], -6950, sc, 'x', j='mm')                            # droga do drzwi
    W([D.ZAWIAS[1] + D.SKRZYDLO, D.LY0], 14250, sc, 'y', j='mm')      # skrzydło drzwi → komody
    W([D.SY1, D.STO[1] - D.STO[2]], 17000, sc, 'y', j='mm')           # stoliczek → przód kanapy
    W([XF, D.ZAWIAS_O4[0]], -4250, sc, 'x', j='mm')                   # skrzydło O4 → witryna
    # oś stanowiska i oko → ekran
    r.lam([(D.KRZ[0], D.OKO_Y), (D.KRZ[0], D.EKRAN_Y)], 'K-STREFA', linetype='OSIOWA', lineweight=13)
    r.tekst('oko → ekran 840', (D.KRZ[0] + 60, -4560), 1.8, sc, 'L', 'K-STREFA', tlo=True)
    # droga nocna (z łóżka / kanapy do drzwi)
    r.lam([(17000, -5780), (14950, -5780), (14950, -7100), (14600, -7300)], 'K-STREFA', linetype='KROPKOWA', lineweight=35, color=30)
    # przepływ powietrza: nawiew przy O4 → podcięcie drzwi (drukarka po stronie wypływu)
    nx, ny = D.NAWIEW
    r.lam([(nx - 140, ny - 140), (14700, -5150), (14700, -6950), (14480, -7250)], 'S-WENTYLACJA', linetype='KRESKOWA', lineweight=18)
    r.lam([(14490, -7140), (14480, -7250), (14590, -7240)], 'S-WENTYLACJA', lineweight=18)


def wymiary_rzut(r, sc):
    W = r.wymiary
    W([D.XW, D.OKNO_O4[0], D.OKNO_O4[1], D.BX0, D.BX1, D.XE], -3000, sc, 'x', j='mm')
    W([D.XW, D.XE], -2850, sc, 'x', j='mm')
    W([D.XW, D.DRZWI[0], D.DRZWI[1], D.SX0, D.SX1, D.XE], -8250, sc, 'x', j='mm', strona=-1)
    W([D.YS, D.ZAWIAS[1] + D.SKRZYDLO, D.LY0, D.M1[1], D.M2[1], D.LY1, D.WY1, D.YN], 13050, sc, 'y', j='mm')
    W([D.YS, D.YN], 12900, sc, 'y', j='mm')
    W([D.YS, D.SY1, D.STO[1] - D.STO[2], D.STO[1] + D.STO[2], D.OKNO_O3[0], D.OKNO_O3[1], D.BY0, D.YN], 18450, sc, 'y', j='mm')
    W([D.YS, D.SY0, D.SY1], 16650, sc, 'y', j='mm')
    W([D.BX0, D.KRZ[0], D.BX1], -3950, sc, 'x', j='mm')


# ====================================================================== PUNKTY (propozycja z gab_dane.PUNKTY + usunięte z bazy)
TYP = {'oprawa': 'Lo', 'LED': 'Ll', 'nocna': 'Ln', 'czujnik': 'K', 'czujka': 'S', 'gniazdo': 'G', 'łącznik': 'Kl', 'LAN': 'T', 'napęd': 'N', 'nawiew': 'W', 'przepust': 'T'}


def punkty():
    out = []
    for p in D.PUNKTY:
        out.append(dict(id=p[0], typ=TYP[p[2]], x=p[3], y=p[4], h=p[5], opis=p[6], zm=p[7], ster=p[8], nowy=not p[7].startswith('bez zmian')))
    return out


def kierunek(x, y):
    if abs(x - D.XE) < 150:
        return 180
    if abs(x - D.XW) < 5:
        return 0
    if abs(y - D.YS) < 5:
        return 90
    return 270


def odsun(p, sc):
    """Ramki jednej osi (S — wejście, E — przy łóżku) na różnych wysokościach: symbole kolejnych rzędów odsunięte od ściany o 5 mm na papierze,
    moduły jednej ramki rozsunięte wzdłuż ściany; położenie rzeczywiste — tabela, łańcuchy i detale S4–S6."""
    rm = D.ramka_punktu(p['id'])
    if not rm or rm[1] not in ('S', 'E'):
        return 0, 0
    rz = sorted((q for q in D.RAMKI if q[1] == rm[1]), key=lambda q: (q[3] != (1050 if rm[1] == 'S' else 700), q[3]))
    d = rz.index(rm) * 5.0 * sc
    w = (p['x'] - rm[2] if rm[1] == 'S' else p['y'] - rm[2]) * .045 * sc / 2
    return (w, d) if rm[1] == 'S' else (-d, w)


def symbol(r, p, sc, dx=0, dy=0):
    ox, oy = odsun(p, sc)
    x, y, t, k = p['x'] + dx + ox, p['y'] + dy + oy, p['typ'], p['id']
    a = kierunek(p['x'], p['y'])
    if math.hypot(ox, oy) > 3 * sc:
        r.linia((p['x'] + dx, p['y'] + dy), (x, y), 'X-OPISY', lineweight=9)
    if t == 'Lo':
        _sym_oprawa(r, x, y, sc)
        r.m.add_circle((x, y), 1.0 * sc, dxfattribs={'layer': 'O-OPRAWA', 'lineweight': 25})
    elif t == 'Ln':
        _sym_oprawa(r, x, y, sc, night=True)
    elif t == 'Ll':
        _sym_wypust24(r, x, y, sc)
    elif t == 'Kl':
        _sym_lacznik(r, x, y, sc, klaw=2, angle_deg=a)
    elif t == 'K':
        _sym_czujnik(r, x, y, sc, code='', layer='T-AUTOMATYKA')
    elif t == 'S':
        _sym_czujnik(r, x, y, sc, code='', layer='T-SSWIN')
        if k.startswith('DET'):
            r.tekst('D', (x, y), 1.6, sc, 'MC', 'T-SSWIN', gr=True, rejestruj=False)
    elif t == 'G':
        _sym_gniazdo(r, x, y, sc, angle_deg=a)
    elif t == 'N':
        r.wielokat(box(x - 45, y - 45, x + 45, y + 45), 'E-STEROWANIE', lineweight=30)
        r.linia((x - 45, y - 45), (x + 45, y + 45), 'E-STEROWANIE', lineweight=18)
    elif t == 'W':
        r.wielokat(box(x - 130, y - 130, x + 130, y + 130), 'S-WENTYLACJA', lineweight=30)
        r.linia((x - 130, y - 130), (x + 130, y + 130), 'S-WENTYLACJA', lineweight=13)
        r.linia((x - 130, y + 130), (x + 130, y - 130), 'S-WENTYLACJA', lineweight=13)
    else:
        r.wielokat(Polygon([(x, y + 45), (x + 45, y - 40), (x - 45, y - 40)]), 'T-LAN', lineweight=30)
    return a


def grupy(P_, odl=320):
    """Punkty ścienne tej samej ściany bliżej niż odl [mm] — jeden opis (wiele wierszy) z jednym odnośnikiem."""
    out = []
    for p in sorted(P_, key=lambda q: (kierunek(q['x'], q['y']), q['x'] + q['y'])):
        for g in out:
            if p['h'] < 2750 and g[0]['h'] < 2750 and kierunek(p['x'], p['y']) == kierunek(g[0]['x'], g[0]['y']) and \
                    min(math.dist((p['x'], p['y']), (q['x'], q['y'])) for q in g) < odl:
                g.append(p)
                break
        else:
            out.append([p])
    return out


def przeszkody_rzut(dx=0, dy=0, tryb='dzien'):
    E = {e['id']: e for e in D.elementy(tryb)}
    return unary_union([box(E[k]['b'][0] + dx, E[k]['b'][1] + dy, E[k]['b'][3] + dx, E[k]['b'][4] + dy)
                        for k in ('WIT', 'KOM', 'BRK', 'SOF', 'LOZ', 'SZN', 'STO', 'DRK', 'MON', 'PTV') if k in E])


def nakladka_rzut(r, sc, dx=0, dy=0, h_opis=True, maxr=34, usuniete=False, tylko=None, tryb='dzien'):
    P_ = [p for p in punkty() if tylko is None or p['id'] in tylko]
    for p in P_:
        symbol(r, p, sc, dx, dy)
    prz = przeszkody_rzut(dx, dy, tryb)
    for g in grupy(P_):
        a = kierunek(g[0]['x'], g[0]['y'])
        g.sort(key=lambda q: -q['h'])
        lin = [q['id'] + ('*' if q['nowy'] else '') + ('' if (q['h'] >= 2750 or not h_opis) else f" h{q['h'] / 1000:.2f}".replace('.', ',')) for q in g]
        ods = [odsun(q, sc) for q in g]
        c = (sum(q['x'] + o_[0] for q, o_ in zip(g, ods)) / len(g) + dx, sum(q['y'] + o_[1] for q, o_ in zip(g, ods)) / len(g) + dy)
        kier = [a, a - 30, a + 30, a - 60, a + 60, a - 90, a + 90] if g[0]['h'] < 2750 else None
        rozp = max(math.dist(c, (q['x'] + o_[0] + dx, q['y'] + o_[1] + dy)) for q, o_ in zip(g, ods)) / sc if a else 0       # opis poza symbolami grupy
        r.opis(lin, c, sc, h=1.8, promien=4.2 + rozp, gr1=False, kier=kier, kolor=1 if any(q['nowy'] for q in g) else None, maxr=maxr, przeszkody=prz)
    if not usuniete:
        return
    for pid, _ in D.USUNIETE:                                  # usunięte z bazy — szare krzyżyki w położeniu z bazy
        if pid not in pts:
            continue
        x, y = pts[pid][2] + dx, pts[pid][3] + dy
        for s in (1, -1):
            e = r.linia((x - 60, y - 60 * s), (x + 60, y + 60 * s), 'A-PODKLAD', lineweight=13)
            e.dxf.color = 8
        r.tekst(pid + ' ×', (x + 80, y + 80), 1.8, sc, 'BL', 'A-PODKLAD', kolor=8, tlo=True, rejestruj=False)


# ====================================================================== LEGENDA (osobna rzutnia)
LEG0 = (40000, 0)


def legenda(r, sc):
    x, y = LEG0
    poz = [('oprawa w stropie (G1)', lambda q: _sym_oprawa(r, q[0], q[1], sc)), ('oprawa nocna h 0,30', lambda q: _sym_oprawa(r, q[0], q[1], sc, night=True)),
           ('wypust LED 24 V / 230 V', lambda q: _sym_wypust24(r, q[0], q[1], sc)), ('gniazdo 230 V', lambda q: _sym_gniazdo(r, q[0], q[1], sc, 0)),
           ('stacja klawiszy 24 V', lambda q: _sym_lacznik(r, q[0], q[1], sc, 2, 0)), ('czujnik (ruch, T, CO2)', lambda q: _sym_czujnik(r, q[0], q[1], sc, '', 'T-AUTOMATYKA')),
           ('czujka SATEL (dym D, kontaktron)', lambda q: _sym_czujnik(r, q[0], q[1], sc, '', 'T-SSWIN')), ('LAN RJ45', lambda q: r.wielokat(Polygon([(q[0], q[1] + 45), (q[0] + 45, q[1] - 40), (q[0] - 45, q[1] - 40)]), 'T-LAN', lineweight=30)),
           ('nawiew / napęd żaluzji', lambda q: (r.wielokat(box(q[0] - 110, q[1] - 110, q[0] + 110, q[1] + 110), 'S-WENTYLACJA', lineweight=30), r.wielokat(box(q[0] + 200, q[1] - 45, q[0] + 290, q[1] + 45), 'E-STEROWANIE', lineweight=30)))]
    for i, (t, f) in enumerate(poz):
        q = (x + 150 + (i % 3) * 1700, y + 1800 - (i // 3) * 260)
        f(q)
        r.tekst(t, (q[0] + 340 if 'napęd' in t else q[0] + 170, q[1]), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)
    for i, (t, lt, w, kk) in enumerate((('zasięg otwarcia skrzydeł / wysuwu szuflad, obrys po rozłożeniu', 'KRESKOWA', 'K-STREFA', None),
                                         ('element nad płaszczyzną cięcia +1,10 (oprawa, maskownica, AMS)', 'KRESKOWA', 'A-NAD', None),
                                         ('droga nocna (oświetlenie nocne)', 'KROPKOWA', 'K-STREFA', 30),
                                         ('przepływ powietrza nawiew → drzwi', 'KRESKOWA', 'S-WENTYLACJA', None))):
        yy = y + 1000 - i * 220
        e = r.linia((x + 40, yy), (x + 640, yy), w, linetype=lt, lineweight=25)
        if kk:
            e.dxf.color = kk
        r.tekst(t, (x + 760, yy), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)
    r.tekst('ID* (czerwony) — punkt nowy lub zmieniony względem PT02, wprowadzony do bazy 2026-12-20 (usunięte — arkusz F-1.04_03); trasy i obwody — IE-1.04', (x + 40, y + 120), 1.8, sc, 'ML', 'X-OPISY', kolor=1, rejestruj=False)
    r.tekst('h — wysokość osi punktu od ±0,00 [m]; punkty bez h — w stropie +2,80 (puszki przed betonowaniem)', (x + 40, y - 100), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)


# ====================================================================== WARIANT S — sypialnia na starość (1:50, kopia rzutu przesunięta w modelu)
DS = (12000, 0)


def wariant_s(r):
    sc = 25
    podklad(r, sc, *DS, opisy=False)
    meble_rzut(r, sc, 'sypialnia', *DS, uproszczony=True)
    T = lambda x, y: (x + DS[0], y + DS[1])
    for yp in (-6990, -6260):
        r.wielokat(box(*T(D.XE - 560, yp - 320), *T(D.XE - 120, yp + 320)), 'W-MEBLE', lineweight=13)
    r.linia(T(D.XE - 640, D.YS), T(D.XE - 640, D.LOZ[3]), 'W-MEBLE', lineweight=13)
    r.tekst('łóżko 140 × 200', T(16350, -6550), 2.2, sc, 'MC', 'W-MEBLE', gr=True, tlo=True)
    r.tekst('(obrys rozłożonej kanapy)', T(16350, -6680), 1.8, sc, 'MC', 'W-MEBLE', tlo=True)
    r.tekst('szafka nocna', T(16950, -5450), 1.8, sc, 'MC', 'W-MEBLE', tlo=True)
    nakladka_rzut(r, sc, *DS, tylko=('KL4', 'GN8', 'GN8a', 'GN8b', 'LN01', 'GN53', 'CZ11', 'G1', 'TS04', 'TH08', 'KL3', 'KL3-ROL'), tryb='sypialnia', maxr=30)
    r.wymiary([T(0, D.LOZ[3])[1], T(0, D.BY0)[1]], T(16300, 0)[0], sc, 'y', j='mm')
    r.wymiary([T(D.XW + D.LD, 0)[0], T(D.LOZ[0], 0)[0]], T(0, -6560)[1], sc, 'x', j='mm')
    r.wymiary([T(0, D.SNY0)[1], T(0, D.SNY1)[1], T(0, D.OKNO_O3[0])[1]], T(17950, 0)[0], sc, 'y', j='mm')
    r.lam([T(16900, -5800), T(14950, -5800), T(14950, -7100), T(14600, -7300)], 'K-STREFA', linetype='KROPKOWA', lineweight=35, color=30)
    r.tekst('droga nocna', T(15400, -5700), 1.8, sc, 'MC', 'K-STREFA', kolor=30, tlo=True)
    r.lam([T(D.OKO_LOZ[0], D.OKO_LOZ[1]), T(D.XW + 149, D.TVY)], 'K-STREFA', linetype='OSIOWA', lineweight=13)
    r.tekst('oko → TV 65″ 3,30 m', T(15600, -6250), 1.8, sc, 'MC', 'K-STREFA', tlo=True)


# ====================================================================== tabele (arkusz 1)
SCENARIUSZE = [
    ('Praca 8 h — siedząc i stojąc', 'oko → ekran 840, górna krawędź ekranu 25 mm pod okiem; blat 0,75 / 1,15 (pamięć pozycji); okno O4 z lewej — światło dzienne bez odbić; za fotelem 1704 do kanapy', 'OK'),
    ('Nogi wyprostowane pod biurkiem', 'stopy sięgają ściany za biurkiem: ramki GN7 i LAN01 (poziome, +0,30) w całości poza strefą stóp, wtyczki ≥ 55 mm od niej (G-08); ściana farbą klasy 1 — ślady zmywalne (osłony ściany inwestor nie chce); opcja: podnóżek', 'OK'),
    ('Wideorozmowa', 'kamera na monitorze patrzy na kanapę: galeria zdjęć i stoliczek z lampką w tle (zdjęcia neutralne — widać je w każdej rozmowie), twarz oświetlona G1 + lampką; bez paneli filcowych pogłos nieco większy — tłumią dywan, kanapa i zasłona (opcja: zdjęcia na panelach akustycznych, D11)', 'OK'),
    ('Poranne słońce w O3 (wsch.)', 'odbicie okna w prawej części monitora i w TV oglądanym z łóżka — ekran matowy, żaluzja N1 śledzi słońce sama (L2), ręcznie z komputera albo klawiszem okna O3 przy wejściu (2,8 m od fotela)', 'UWAGA'),
    ('Druk 3D w trakcie pracy', 'drukarka we wnęce komody przy drzwiach, 2,6 m od fotela, „za” strumieniem powietrza (nawiew przy O4 → podcięcie drzwi); sztywne podłoże (cokół pełny + dno 36 + granit 30 + tłumiki), komody kotwione do muru; ABS/ASA: rekuperacja bieg 2', 'OK'),
    ('Wyjmowanie wydruku', 'płyta robocza ok. +0,25…+0,60 (jak zmywarka — przyklęk lub skłon), drzwiczki P1S otwierane w wolną przestrzeń przed komodami (1195 do kanapy); serwis pokrywy — po wysunięciu drukarki', 'UWAGA'),
    ('Wyjęcie auta z witryny', 'drzwi witryny na zawiasie płn. otwierane do okna; przed witryną ok. 2,5 m wolnej podłogi; półki +1,43 i +1,67 na wysokości oczu', 'OK'),
    ('Film z kanapy / łóżka', 'TV 65″ na ścianie zach.: z łóżka (wariant S) i z rozłożonej kanapy ok. 3,3 m na wprost, środek ekranu +1,30 (ok. 7° nad oczami); z siedziska kanapy ekran z boku (ok. 65°) — kanapa służy do siedzenia i gości, TV głównie z łóżka i z fotela (2,7 m)', 'OK'),
    ('Goście śpią na rozłożonej kanapie', 'spanie ok. 1960 × 1400, stoliczek zostaje na miejscu (stolik nocny gościa), nad nim jedna ramka +0,70: KL4 (światło górne, lampka) i GN8 z USB-C; droga do drzwi 1195 wzdłuż komód z LED w cokole (CZ11 → LN01)', 'OK'),
    ('Otwieranie okien', 'O4 — skrzydło przy witrynie (250 wolnego), bez zasłony i karnisza; O3 — uchył bez kolizji, na oścież po przesunięciu lekkiego stoliczka / szafki nocnej (zawiasy płd.)', 'UWAGA'),
    ('Noc — zaciemnienie bez zasłon', 'żaluzje fasadowe N1, N2 w dół, lamele zamknięte (Goście / Dobranoc, KL3-ROL przy wejściu) — zaciemnienie i prywatność bez karniszy; okno w uchyle przy opuszczonej żaluzji', 'OK'),
    ('Starość — wariant S (sypialnia)', 'łóżko 140 × 200 zagłówkiem do ściany wsch. w obrysie rozłożonej kanapy; szafka nocna przy oknie w miejscu stoliczka, KL4 nad szafką, od strony okna (uwaga inwestora), 97 mm wolnego od zagłówka; gniazdo stałe GN8b na napęd łóżka regulowanego; punkty już w ścianie, bez kucia', 'OK'),
    ('Wejście z zajętymi rękami', 'klawisze na ścianie po stronie klamki, 155 mm od ościeża, h 1,05 (klamka 1,03): światło pierwsze pod ręką, obok żaluzje — strzałki, lewa kolumna okno wsch. O3, prawa płn. O4; wyjście: przytrzymanie „Wieczór” gasi pokój', 'OK'),
    ('Odkurzanie, dodatkowy odbiornik', 'GN53 przy drzwiach +0,30 — wolne gniazdo bez schylania się za mebel; pozostałe gniazda mają stałe odbiorniki', 'OK'),
    ('Ładowanie telefonu, laptop gościa przy biurku', 'telefon i laptop — USB-C z monitora (PD, do potw. z kartą modelu); 230 V na blacie nie ma — opcja D15', 'UWAGA'),

]
DECYZJE = [
    ('D1', 'Układ: biurko płn.-wsch.; ściana od pralni — witryna w narożniku + komoda 3 × 600 z TV 65″; kanapa DL w narożniku płd.-wsch. ze stoliczkiem przy oknie', 'uwagi inwestora do rev. 1 i 2; stoliczek = miejsce szafki nocnej wariantu S, KL4 nad nim', 'TAK'),
    ('D2', 'Oprawa centralna G1 ściemniana + lampka monitorowa zamiast G1a, G1b i G4', 'wytyczna inwestora; ściemnianie: nowy moduł DIM2 w RPral (ok. 450 zł, O2 — rezerwa 50 %)', 'TAK'),
    ('D3', 'Biurko z elektryczną regulacją wysokości', '8 h pracy dziennie — zmiana pozycji; kable z zapasem na ruch blatu', 'TAK'),
    ('D4', 'Witryna z LED 4000 K CRI ≥ 95, drzwi VSG z filtrem UV i zamkiem', 'wierne kolory, ochrona przed żółknięciem i kurzem, dzieci w domu', 'TAK'),
    ('D5', 'Okna O3, O4 bez karniszy, maskownic i zasłon — żaluzje fasadowe N1, N2', 'uwaga inwestora; zacienienie, prywatność i zaciemnienie dają żaluzje; G3a i G3b usunięte — PWM2 4 / 8 (rezerwa 50 %)', 'TAK'),
    ('D6', 'Okna: O4 zawiasy zach., O3 zawiasy płd. (zamówienie Woodec)', 'skrzydła poza biurkiem i fotelem; O3 na oścież po przesunięciu stoliczka', 'TAK'),
    ('D7', 'Nawiew N-1.04 przed okno O4 (15,15 / −4,80)', '0,30 m od oprawy G1 (wymóg ≥ 0,40) — do projektanta wentylacji', 'TAK'),
    ('D8', 'Drukarka we wnęce komód (sztywne dno na cokole pełnym, granit, tłumiki) + GN3D sterowane + czujka DET09 z odcięciem L0', 'uwaga inwestora: podłoże, które nie buja się; druk bez nadzoru bezpieczny', 'TAK'),
    ('D9', 'Zabudowa TV: MDF ryflowany F4 kaszmir połączony bokiem z witryną, góra w linii witryny; halo G6 na krawędzi górnej i płd.', 'uwaga inwestora: spójna z komodą i witryną; alternatywa — gładki panel antracyt jak plecy witryny (TV ginie w tle, mocniejsze halo)', 'TAK'),
    ('D10', 'Bez osłony ściany pod biurkiem; GN7 / LAN01 przy prowadnicy kabli, poza strefą stóp; ściana farbą klasy 1', 'decyzja inwestora; ślady stóp zmywalne; opcja: podnóżek ergonomiczny (nie jest częścią zabudowy)', 'TAK'),
    ('D11', 'Galeria 3 zdjęć 50 × 70 nad kanapą; bez panelu za monitorem', 'uwaga inwestora; bez filcu pogłos nieco większy — opcja: zdjęcia drukowane na panelach akustycznych 40 mm (ten sam układ, bez szkła)', 'TAK'),
    ('D12', 'Witryna w narożniku (blenda 40) i komoda 3 × 600 jako jeden mebel: szuflady w jednej linii, dno ekspozycji dąb w linii blatu, cokół cofnięty 80, wnęka drukarki w antracycie', 'uwaga inwestora: poprawić design komody; bez pasa 200 przy ścianie po usunięciu zasłony (reguła G-09)', 'TAK'),
    ('D13', 'Kwiatek na biurku zamiast fikusa przy kanapie', 'uwaga inwestora; światło z O3 i O4, wolne przejście przy drzwiach', 'TAK'),
    ('D14', 'Osprzęt: klawisze światła i żaluzji w jednej ramce przy wejściu (KL3 + KL3-ROL), każde okno osobno; bez stacji na ścianie przy biurku; gniazda biurka GN7 w ramce poziomej w linii z LAN01', 'uwaga inwestora do rev. 3; przy biurku żaluzje prowadzi słońce (HA), ręcznie — z komputera; czujniki TS04 / TH08 przeniesione znad kanapy na oś wejścia', 'TAK'),
    ('D15', 'Opcja: blok 2 × 230 V + USB-C na blacie pod monitorem, zasilany z listwy w koszu', 'wyposażenie biurka, nie instalacja — można dokupić w każdej chwili; nad blatem nie ma gniazd w ścianie, bo blat jeździ 0,62…1,27 i zahaczałby o wtyczki', 'później'),
]


# ====================================================================== ARKUSZ 1 — RZUT
def arkusz_rzut():
    sc = 20
    r = Rys('A1', 'F-1.04_01', '1.04 Gabinet — rzut funkcjonalny z nakładką punktów',
            'Skala 1:20 • cięcie +1,10 • wymiary w mm • gabinet programisty, pokój gościnny, w przyszłości druga sypialnia (wariant S)',
            'Architektura wnętrz', '1:20', m, stadium=STADIUM)
    r.rzutnia(22, 214, 330, 352, (15720, -5600), sc)
    r.rzutnia(358, 72, 200, 196, (D.XC + DS[0], D.YC + DS[1] - 50), 25)
    r.rzutnia(22, 72, 330, 124, (LEG0[0] + 3300, LEG0[1] + 900), sc)
    r.polnoc(340, 556, 5.5)
    r.podzialka(30, 220, sc, 2)
    podklad(r, sc)
    meble_rzut(r, sc)
    ergonomia_rzut(r, sc)
    wymiary_rzut(r, sc)
    numery_rzut(r, sc)
    nazwa_rzut(r, sc)
    nakladka_rzut(r, sc)
    for t, p, d in (('A', (14700, -4900), (-1, 0)), ('B', (15150, -4350), (0, 1)), ('C', (16950, -5450), (1, 0)), ('D', (15250, -6170), (0, -1))):
        _draw_view_marker(r, p[0], p[1], d[0], d[1], t, sc)
    wariant_s(r)
    legenda(r, sc)
    r.pt('WARIANT S — SYPIALNIA NA STAROŚĆ (łóżko 140 × 200)   1:25', 360, 272, 2.5, gr=True)
    r.pt('LEGENDA NAKŁADKI I LINII', 24, 200, 2.5, gr=True)
    r.pakapit('Wariant S (wytyczna inwestora: druga sypialnia na starość). Łóżko 140 × 200 (rama 2100 × 1460) w narożniku płd.-wsch., zagłówkiem '
              'do ściany wsch., w obrysie rozłożonej kanapy. Szafka nocna 380 × 380 stoi przy oknie O3 w miejscu dzisiejszego stoliczka; łącznik KL4 '
              'jest nad nią (uwaga inwestora), w jednej ramce z GN8 (USB-C), za szafką gniazda GN8a (lampka) i GN8b. Punkty są w ścianie już dziś — zamiana mebli bez kucia '
              'i bez zmian w rozdzielnicy (tylko konfiguracja scen). Biurko, witryna, komody i TV zostają; TV 65″ na wprost łóżka (3,30 m). '
              'Szafka zachodzi 155 mm na pas okna — uchył O3 bez kolizji, otwarcie na oścież po przesunięciu szafki. Łóżko 120 × 200 mieści się bez zmian.', 566, 268, 263, 2.0)
    ws = [['KL4 h 0,70', 'nad szafką nocną, od strony okna: k1 — światło górne G1 (przytrzymanie ściemnia), k2 — lampka; przytrzymanie k2 — Dobranoc'],
          ['GN8 h 0,70', '2P+Z z USB-C w tej samej ramce poziomej — telefon, ładowarki'],
          ['GN8a, GN8b h 0,30', 'za szafką: gniazdo sterowane — lampka nocna (KL4.k2, sceny); gniazdo stałe — napęd łóżka regulowanego'],
          ['CZ11 (strop) + LN01', 'światło nocne: ruch przy łóżku w nocy → LN01 przy drzwiach i LED w cokołach komód na 2 min'],
          ['TS04, TH08 h 1,50', 'temperatura strefy podłogówki, CO2 / wilgotność (wentylacja)'],
          ['G1, G6 + TV', 'oprawa centralna z KL3 i KL4; TV 65″ na ścianie zach. na wprost łóżka (3,30 m)']]
    r.tabela(566, 196, [('Punkt przy szafce nocnej', 42), ('Funkcja w wariancie S', 221)], ws, h=2.0, pad=0.6, tytul='PUNKTY PRZYGOTOWANE DZIŚ DLA WARIANTU S')
    # ---------------- tabele (papier)
    xa, xb, h = 358, 600, 2.0
    y = r.tabela(xa, 566, [('Nr', 8), ('Element', 40), ('Wymiary [mm]', 44), ('Materiał, wyposażenie, uwagi', 144)], [list(z) for z in ZESTAWIENIE], h=h, pad=0.6,
                 tytul='ZESTAWIENIE ZABUDOWY, MEBLI I SPRZĘTU (numery na rzucie i rozwinięciach)')
    erg = []
    for k, v, w, z in D.ERGONOMIA:
        lim = w.replace('≥', '').replace(' ', '')
        ok = (v >= float(lim)) if '–' not in lim else (float(lim.split('–')[0]) <= v <= float(lim.split('–')[1]))
        erg.append([k, f'{v:.0f}', w, z, 'OK' if ok else 'NIE'])
    y = r.tabela(xa, y - 4, [('Kryterium', 84), ('Projekt', 16), ('Wymóg', 18), ('Źródło wymagania', 100), ('Wynik', 18)], erg, h=h, pad=0.5, tytul='ERGONOMIA — WYMIARY [mm] (gab_dane.ERGONOMIA, test G-03)')
    obl = [[n, str(e), str(ed), w, 'OK' if e >= float(w.split()[1]) else 'UWAGA'] for n, e, ed, w in D.oblicz()]
    r.tabela(xa, y - 4, [('Strefa (scena praca, G1 100 %)', 86), ('Em [lx]', 16), ('bezp.', 14), ('Zalecenie [lx]', 92), ('Wynik', 28)], obl, h=h, pad=0.5,
             tytul='OŚWIETLENIE — OBLICZENIE PUNKTOWE (metoda E4B, MF 0,8, ρ 0,5)')
    y2 = r.tabela(xb, 566, [('Scenariusz z ludźmi', 50), ('Jak działa w projekcie', 156), ('Wynik', 19)], [list(s) for s in SCENARIUSZE], h=h, pad=0.6,
                  tytul='ERGONOMIA — SCENARIUSZE UŻYTKOWANIA')
    r.tabela(xb, y2 - 4, [('Nr', 9), ('Decyzja', 74), ('Uzasadnienie, skutki', 122), ('Rekom.', 20)], [list(d) for d in DECYZJE], h=h, pad=0.6,
             tytul='DECYZJE INWESTORA — ZATWIERDZONE 2026-12-20 (D15 — do późniejszego wyboru)')
    return r


# ====================================================================== ROZWINIĘCIA (arkusz 2)
SC2 = 25
M0 = (100000, 100000)


def pz(px, py):
    return (M0[0] + px * SC2, M0[1] + py * SC2)


WIDOKI = {  # os: płaszczyzna ⟂ do osi; w0 — położenie ściany; n — strona pokoju; u0, s — u = s * (wsp − u0); L — długość; gl — głębokość warstwy
    'A': dict(t='A — ściana zach. (pralnia): witryna, zabudowa TV, komoda, wnęka drukarki', os='x', w0=D.XW, n=1, u0=D.YS, s=1, L=D.YN - D.YS, gl=700, p=(40, 395)),
    'B': dict(t='B — ściana płn.: okno O4 (bez zasłony), biurko, kwiatek', os='y', w0=D.YN, n=-1, u0=D.XW, s=1, L=D.XE - D.XW, gl=1000, p=(240, 395)),
    'C': dict(t='C — ściana wsch.: okno O3, stoliczek / szafka nocna, KL4 + GN8', os='x', w0=D.XE, n=-1, u0=D.YN, s=-1, L=D.YN - D.YS, gl=1000, p=(40, 215)),
    'D': dict(t='D — ściana płd.: kanapa, galeria zdjęć, oś osprzętu przy wejściu, drzwi', os='y', w0=D.YS, n=1, u0=D.XE, s=-1, L=D.XE - D.XW, gl=850, p=(240, 215)),
}


def rzut_el(v, b):
    x0, y0, z0, x1, y1, z1 = b
    if v['os'] == 'x':
        d = sorted((v['n'] * (x0 - v['w0']), v['n'] * (x1 - v['w0'])))
        u = sorted((v['s'] * (y0 - v['u0']), v['s'] * (y1 - v['u0'])))
    else:
        d = sorted((v['n'] * (y0 - v['w0']), v['n'] * (y1 - v['w0'])))
        u = sorted((v['s'] * (x0 - v['u0']), v['s'] * (x1 - v['u0'])))
    return u[0], u[1], z0, z1, d[0], d[1]


def wymiary_widoku(k):
    v = WIDOKI[k]
    L = v['L']
    UD = {
        'A': [0, D.LY0 - D.YS, D.M1[1] - D.YS, D.M2[1] - D.YS, D.LY1 - D.YS, D.WY0 - D.YS, D.WY1 - D.YS, L],
        'B': [0, D.OKNO_O4[0] - D.XW, D.OKNO_O4[1] - D.XW, D.BX0 - D.XW, D.KRZ[0] - D.XW, *[q[2] - D.XW for q in D.RAMKI if q[1] == 'N'], L],
        'C': [0, D.YN - D.BY0, D.YN - D.OKNO_O3[1], D.YN - D.OKNO_O3[0], D.YN - D.KLY, D.YN - (D.STO[1] - D.STO[2]), D.YN - D.SY1, L],
        'D': [0, D.XE - D.OSW, D.XE - D.SX1, D.XE - (D.GAL_X0 + 3 * D.GAL_W + 2 * D.GAL_G), D.XE - D.GAL_X0, D.XE - D.SX0, D.XE - D.DRZWI[1], D.XE - D.DRZWI[0], L],
    }[k]
    ZD = {'A': [0, 100, 166, 624, 700, D.TVZ - D.TVH / 2, D.TVZ + D.TVH / 2, 2200, H], 'B': [0, 300, 750, 1215, 2300, H],
          'C': [0, 300, 500, 700, 2300, 2450, H], 'D': [0, 300, 450, 850, D.GAL_Z0, 1500, D.GAL_Z0 + D.GAL_H, 2080, H]}[k]
    return sorted(set(round(u) for u in UD if 0 <= u <= L)), ZD


POMIN_W = ('dywan', 'fotel', 'kabel')


def elementy_widoku(k):
    v = WIDOKI[k]
    out = []
    for e in D.elementy():
        if e['typ'] in POMIN_W or (k != 'B' and e['id'] in ('KAR', 'G3', 'G1')) or (k == 'B' and e['id'] == 'G1'):
            continue
        u0, u1, z0, z1, d0, d1 = rzut_el(v, e['b'])
        if d1 < -1 or d0 > v['gl'] or u1 <= 0 or u0 >= v['L']:
            continue
        pr = 0 if e['id'] in ('WIT', 'KOM') else 1               # korpusy zabudowy pod spodem, części na wierzchu
        out.append((pr, d1, d0, e, (max(0, u0), min(v['L'], u1), z0, z1)))
    out.sort(key=lambda q: (q[0], q[1], -q[2]))                  # od ściany do widza: bliższe widzowi na wierzchu
    return [q[1:] for q in out]


def sciana_widoku(r, k, o):
    v = WIDOKI[k]
    L = v['L']
    P = lambda u, z: (o[0] + u, o[1] + z)
    for g, mat in ((box(*P(-100, H), *P(L + 100, H + 200)), 'ZELBET'), (box(*P(-100, -120), *P(L + 100, 0)), 'PLYTA')):
        r.wypelnij(g, (236, 234, 230))
        r.kreskuj(g, mat, SC2)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=35)
    for g in (box(*P(-240, 0), *P(0, H)), box(*P(L, 0), *P(L + 240, H))):
        r.wypelnij(g, (236, 234, 230))
        r.kreskuj(g, 'MUR', SC2)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=35)
    r.wielokat(box(*P(0, 0), *P(L, H)), 'A-KONTUR', lineweight=25)
    otw = {'B': (D.OKNO_O4[0] - D.XW, D.OKNO_O4[1] - D.XW, 2300, 'O4 RU 110/230 — zawiasy zach.'),
           'C': (D.YN - D.OKNO_O3[1], D.YN - D.OKNO_O3[0], 2300, 'O3 RU 90/230 — zawiasy płd.'),
           'D': (D.XE - D.DRZWI[1], D.XE - D.DRZWI[0], 2080, 'D-1.04 80/205')}.get(k)
    if otw:
        u0, u1, zt, t = otw
        g = box(*P(u0, 0), *P(u1, zt))
        r.wypelnij(g, (232, 241, 246) if k != 'D' else (250, 250, 250))
        r.wielokat(g, 'A-STOLARKA', lineweight=35)
        if k != 'D':
            r.wielokat(box(*P(u0 + 70, 70), *P(u1 - 70, zt - 70)), 'A-STOLARKA', lineweight=13)
            zaw = 'L' if k == 'B' else 'R'
            uu = (u0 + 70, u1 - 70)
            r.lam([P(uu[1], 70), P(uu[0], zt / 2), P(uu[1], zt - 70)] if zaw == 'L' else [P(uu[0], 70), P(uu[1], zt / 2), P(uu[0], zt - 70)], 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=9)
        r.tekst(t, P((u0 + u1) / 2, zt + 120), 1.8, SC2, 'MC', 'A-STOLARKA', tlo=True)


def _auto(r, P, u0, u1, z0, z1, rgb):
    """Sylwetka auta 1:8 z boku: nadwozie, kabina, koła."""
    L, Hh = u1 - u0, z1 - z0
    body = Polygon([P(u0, z0 + .18 * Hh), P(u0 + .04 * L, z0 + .55 * Hh), P(u0 + .30 * L, z0 + .62 * Hh), P(u0 + .42 * L, z1), P(u0 + .66 * L, z1),
                    P(u0 + .82 * L, z0 + .66 * Hh), P(u1, z0 + .60 * Hh), P(u1, z0 + .18 * Hh)])
    r.wypelnij(body, rgb)
    r.wielokat(body, 'W-MEBLE', lineweight=18)
    rk = min(.16 * L, .34 * Hh)
    for uc in (u0 + .18 * L, u0 + .80 * L):
        c = okrag(P(uc, z0 + rk), rk, 20)
        r.wypelnij(c, (40, 40, 42))
        r.wielokat(c, 'W-MEBLE', lineweight=13)


def widok(r, k):
    v = WIDOKI[k]
    o = pz(*v['p'])
    L = v['L']
    P = lambda u, z: (o[0] + u, o[1] + z)
    sciana_widoku(r, k, o)
    for d1, d0, e, (u0, u1, z0, z1) in elementy_widoku(k):
        g = box(*P(u0, z0), *P(u1, z1))
        t = e['typ']
        if t == 'led':
            r.wypelnij(g, KOL['led'])
            r.linia(P(u0, (z0 + z1) / 2), P(u1, (z0 + z1) / 2), 'O-LED', lineweight=50, color=30)
            continue
        if t == 'auto':
            if k == 'A':
                _auto(r, P, u0, u1, z0, z1, KOL[e['mat']])
            continue
        if t == 'zaslona':
            r.wypelnij(g, KOL['zaslona'])
            for uu in range(int(u0) + 60, int(u1), 90):
                r.linia(P(uu, z0 + 20), P(uu, z1 - 20), 'W-MEBLE', lineweight=9)
            r.wielokat(g, 'W-MEBLE', lineweight=18)
            continue
        if t == 'kwiatek':
            uc = (u0 + u1) / 2
            gd = box(*P(uc - 70, z0), *P(uc + 70, z0 + 125))
            r.wypelnij(gd, KOL['donica'])
            r.wielokat(gd, 'W-MEBLE', lineweight=18)
            for du, z, rr in ((0, z0 + 300, 110), (-60, z0 + 220, 70), (60, z0 + 240, 70)):
                c = okrag(P(uc + du, z), rr, 16)
                r.wypelnij(c, (214, 226, 204))
                r.wielokat(c, 'W-MEBLE', lineweight=13)
            continue
        if t == 'roslina':
            uc = (u0 + u1) / 2
            gd = box(*P(u0, 0), *P(u1, 320))
            r.wypelnij(gd, KOL['donica'])
            r.wielokat(gd, 'W-MEBLE', lineweight=25)
            for du, z, rr in ((0, 900, 300), (-150, 700, 200), (160, 1050, 220), (30, 1180, 150)):
                c = okrag(P(uc + du, z), rr, 18)
                r.wypelnij(c, (214, 226, 204))
                r.wielokat(c, 'W-MEBLE', lineweight=18)
            continue
        if t in ('polka_szklo', 'drzwi_szkl'):
            if t == 'drzwi_szkl':
                r.wielokat(g, 'W-ZABUDOWA', lineweight=35)
                r.wielokat(box(*P(u0 + 20, z0 + 20), *P(u1 - 20, z1 - 20)), 'W-ZABUDOWA', lineweight=13)
                r.lam([P(u0 + 20, z0 + 20), P(u1 - 20, (z0 + z1) / 2), P(u0 + 20, z1 - 20)], 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=9)
            else:
                r.wypelnij(g, KOL['szklo'])
                r.wielokat(g, 'W-ZABUDOWA', lineweight=13)
            continue
        if t == 'plafon':
            r.wypelnij(g, KOL['len'])
            r.wielokat(g, 'O-OPRAWA', lineweight=25)
            continue
        if t == 'kanapa':
            r.wypelnij(g, KOL['boucle'])
            r.wielokat(g, 'W-MEBLE', lineweight=25)
            if k == 'D':
                for uu in (u0 + 180, u1 - 180):
                    r.linia(P(uu, 80), P(uu, 620), 'W-MEBLE', lineweight=13)
                r.linia(P(u0 + 180, 450), P(u1 - 180, 450), 'W-MEBLE', lineweight=13)
                r.linia(P((u0 + u1) / 2, 450), P((u0 + u1) / 2, 830), 'W-MEBLE', lineweight=9)
            continue
        if t == 'stoliczek':
            uc = (u0 + u1) / 2
            for g_ in (box(*P(u0, z1 - 20), *P(u1, z1)), box(*P(uc - 20, z0 + 10), *P(uc + 20, z1 - 20)), box(*P(uc - 150, z0), *P(uc + 150, z0 + 10))):
                r.wypelnij(g_, KOL['trawertyn'] if g_.bounds[3] > P(0, z1 - 21)[1] else KOL['czarny'])
                r.wielokat(g_, 'W-MEBLE', lineweight=25)
            continue
        if t == 'obraz':                                          # rama 20, passe-partout 80, zdjęcie
            r.wypelnij(g, KOL['czarny'])
            r.wielokat(g, 'W-MEBLE', lineweight=25)
            gp = box(*P(u0 + 20, z0 + 20), *P(u1 - 20, z1 - 20))
            r.wypelnij(gp, (250, 250, 248))
            r.wielokat(gp, 'W-MEBLE', lineweight=9)
            gf = box(*P(u0 + 100, z0 + 100), *P(u1 - 100, z1 - 100))
            r.wypelnij(gf, (206, 210, 214))
            r.wielokat(gf, 'W-MEBLE', lineweight=13)
            continue
        if t == 'tv':
            r.wypelnij(g, KOL['ekran'])
            r.wielokat(g, 'W-AGD', lineweight=35)
            r.wielokat(box(*P(u0 + 8, z0 + 8), *P(u1 - 8, z1 - 8)), 'W-AGD', lineweight=9)
            continue
        if t == 'lampka':
            uc = (u0 + u1) / 2
            r.wielokat(box(*P(uc - 56, z0), *P(uc + 56, z0 + 180)), 'O-OPRAWA', lineweight=18)
            r.wielokat(box(*P(uc - 8, z0 + 180), *P(uc + 8, z0 + 250)), 'O-OPRAWA', lineweight=13)
            sh = Polygon([P(uc - 100, z0 + 250), P(uc + 100, z0 + 250), P(uc + 100, z1), P(uc - 100, z1)])
            r.wypelnij(sh, KOL['len'])
            r.wielokat(sh, 'O-OPRAWA', lineweight=25)
            continue
        r.wypelnij(g, kol(e))
        lw = 9 if t in ('frez',) else 25 if t in ('front', 'polka', 'bok', 'noga') else 35
        w = e['warstwa'] if e['warstwa'] in ('O-OPRAWA', 'O-LED', 'W-AGD') else 'W-ZABUDOWA'
        r.wielokat(g, w, lineweight=lw)

    if k == 'B':                                                   # oś stanowiska
        uo = D.KRZ[0] - D.XW
        r.linia(P(uo, -60), P(uo, 2500), 'X-OPISY', linetype='OSIOWA', lineweight=13)
        r.tekst('oś monitora = oś fotela', P(uo + 40, 2420), 1.8, SC2, 'L', 'X-OPISY', tlo=True)
        r.linia(P(D.BX0 - D.XW, D.BH_STOJ), P(D.BX1 - D.XW, D.BH_STOJ), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
        r.tekst('blat stojąco +1,15', P(D.BX0 - D.XW + 40, D.BH_STOJ + 60), 1.8, SC2, 'L', 'K-STREFA', tlo=True)
    if k == 'A':
        r.tekst('LEGO Technic (od dołu): Bugatti, Lamborghini, Ferrari, McLaren, Porsche, Koenigsegg', P(D.WY1 - D.YS, 2420), 1.8, SC2, 'R', 'X-OPISY', tlo=True)
        r.tekst('zabudowa TV — MDF ryflowany F4, połączona z witryną; LED G6 (halo)', P(D.TVY - D.YS, D.PZ1 + 90), 1.8, SC2, 'MC', 'X-OPISY', tlo=True)
        r.tekst('wnęka M1: P1S na granicie', P(D.M1[0] - D.YS + 20, 690 - 120), 1.6, SC2, 'L', 'X-OPISY', tlo=True)
        r.lam([P(D.PY0 - D.YS + 29, D.PZ0 + 30), P(D.PY0 - D.YS + 29, D.PZ1 - 29), P(D.PY1 - D.YS - 30, D.PZ1 - 29)], 'O-LED', linetype='KRESKOWA', lineweight=35, color=30)
    if k == 'D':
        r.tekst('galeria 3 × 50 × 70 — oś kanapy, dół 200 nad oparciem', P(D.XE - (D.SX0 + D.SX1) / 2, D.GAL_Z0 + D.GAL_H + 90), 1.8, SC2, 'MC', 'X-OPISY', tlo=True)
    if k == 'C':
        r.wielokat(box(*P(D.YN - D.SY1R, 0), *P(D.YN - D.SY0, 450)), 'K-STREFA', linetype='KRESKOWA', lineweight=13)
        r.tekst('kanapa rozłożona / łóżko (wariant S)', P((2 * D.YN - D.SY1R - D.SY0) / 2, 520), 1.8, SC2, 'MC', 'K-STREFA', tlo=True)
    for rm in D.RAMKI:
        if rm[1] == {'A': 'W', 'B': 'N', 'C': 'E', 'D': 'S'}[k]:
            ramka_elew(r, o, k, rm, SC2)
    poprz = []
    for p, uv in sorted(((p, _punkt_w_widoku(k, p)) for p in punkty() if _punkt_w_widoku(k, p) is not None and not D.ramka_punktu(p['id'])), key=lambda q: (q[1][1], q[1][0])):
        dol = any(abs(uv[0] - a) < 420 and abs(uv[1] - b) < 150 and not d for a, b, d in poprz)
        _sym_elew(r, P(*uv), p, dol)
        poprz.append((uv[0], uv[1], dol))
    vis = {}
    for _, _, e, (u0, u1, z0, z1) in elementy_widoku(k):
        n = NR.get(e['id'])
        if not n or n in vis or n == 12 or (u1 - u0) < 150:
            continue
        vis[n] = P((u0 + u1) / 2, (z0 + z1) / 2 if z1 - z0 < 450 else z1 - 260)
    for n, q in vis.items():
        r.numer(str(n), q, SC2)
    us, zs = wymiary_widoku(k)
    r.wymiary([o[0] + u for u in us], o[1] - 330, SC2, 'x', odn=o[1], j='mm', strona=-1)
    r.wymiary([o[0], o[0] + L], o[1] - 620, SC2, 'x', odn=o[1], j='mm', strona=-1)
    r.wymiary([o[1] + z for z in zs], o[0] - 480, SC2, 'y', odn=o[0] - 240, j='mm')
    r.tekst(v['t'], (o[0], o[1] - 900), 3.0, SC2, 'L', 'X-OPISY', gr=True)
    r.tekst('skala 1:25', (o[0], o[1] - 1020), 1.8, SC2, 'TL', 'X-OPISY')


def ramka_elew(r, o, k, rm, sc, opis=True, ikony=False):
    """Ramka Simon 55 Line w widoku ściany (wymiary rzeczywiste): obrys 90 × n, moduły 55 × 55 co 71, gniazda, klawisze, RJ45, czujniki.
    Ramki ukryte (za TV, we wnęce) — linią kreskową."""
    v = WIDOKI[k]
    wsp = lambda q: v['s'] * ((q[2] if v['os'] == 'x' else q[1]) - v['u0'])
    mods = [(q[0], wsp(q), q[3]) for q in D.moduly(rm)]
    uc, h, w = sum(q[1] for q in mods) / len(mods), rm[3], D.RAMKA_SZER[len(mods)] / 2
    B = lambda u0, z0, u1, z1: box(o[0] + min(u0, u1), o[1] + z0, o[0] + max(u0, u1), o[1] + z1)
    lt = {} if rm[5] else {'linetype': 'KRESKOWA'}
    typ = {p['id']: p for p in punkty()}
    WAR = {'G': 'E-GNIAZDO', 'Kl': 'E-STEROWANIE', 'K': 'T-AUTOMATYKA', 'T': 'T-LAN', 'Ln': 'O-OPRAWA'}
    g = B(uc - w, h - 45, uc + w, h + 45)
    if rm[5]:
        r.wypelnij(g, (250, 248, 244))
    r.wielokat(g, WAR[typ[mods[0][0]]['typ']], lineweight=30, **lt)
    for pid, u, zz in mods:
        t, lay = typ[pid]['typ'], WAR[typ[pid]['typ']]
        if t == 'Ln':
            r.wypelnij(B(u - 27.5, zz - 27.5, u + 27.5, zz + 27.5), (255, 236, 190))
        r.wielokat(B(u - 27.5, zz - 27.5, u + 27.5, zz + 27.5), lay, lineweight=13, **lt)
        if t == 'G':
            r.m.add_circle((o[0] + u, o[1] + zz), 19.5, dxfattribs={'layer': lay, 'lineweight': 13})
            if ikony:
                for du, dz, q in ((-9.5, 0, 2.4), (9.5, 0, 2.4), (0, 10, 2.4)):
                    r.m.add_circle((o[0] + u + du, o[1] + zz + dz), q, dxfattribs={'layer': lay, 'lineweight': 13})
        elif t == 'T':
            for du in (-12, 12):
                r.wielokat(B(u + du - 8, zz - 7, u + du + 8, zz + 7), lay, lineweight=13, **lt)
        elif t == 'Kl':
            (kol_, wie), kl = D.KLAWISZE[pid]
            for i in range(1, kol_):
                r.linia((o[0] + u - 27.5 + 55 * i / kol_, o[1] + zz - 27.5), (o[0] + u - 27.5 + 55 * i / kol_, o[1] + zz + 27.5), lay, lineweight=13)
            for j in range(1, wie):
                r.linia((o[0] + u - 27.5, o[1] + zz - 27.5 + 55 * j / wie), (o[0] + u + 27.5, o[1] + zz - 27.5 + 55 * j / wie), lay, lineweight=13)
            if ikony:
                for n, q in enumerate(kl):
                    cu = u - 27.5 + 55 / kol_ * (n % kol_ + .5)
                    cz = zz + 27.5 - 55 / wie * (n // kol_ + .5)
                    for pg in D.ikona(q[1]):
                        r.wypelnij(Polygon([(o[0] + cu + a, o[1] + cz + b) for a, b in pg]), (60, 60, 64), min_pole=0)
    if opis:
        nowe = any(typ[q[0]]['nowy'] for q in mods)
        ids = [pid + ('*' if typ[pid]['nowy'] else '') for pid in dict.fromkeys(q[0] for q in mods)]
        r.tekst(' | '.join(ids), (o[0] + (uc + w if k == 'D' else uc), o[1] + h + 45 + 1.3 * sc), 1.8, sc, 'BR' if k == 'D' else 'BC', 'X-OPISY', kolor=1 if nowe else None, tlo=True, rejestruj=False)


def _punkt_w_widoku(k, p):
    x, y, h = p['x'], p['y'], p['h']
    if h >= 2700 and not p['id'].startswith('G3'):
        return None
    if k == 'A' and abs(x - D.XW) < 5:
        return y - D.YS, h
    if k == 'B' and abs(y - D.YN) < 5:
        return x - D.XW, h
    if k == 'C' and abs(x - D.XE) < 5 and not p['id'].startswith('KT'):
        return D.YN - y, h
    if k == 'D' and abs(y - D.YS) < 5:
        return D.XE - x, h
    return None


def _sym_elew(r, q, p, dol=False):
    x, y = q
    t, k = p['typ'], p['id']
    if t == 'G':
        w = 220 if '4 ×' in p['opis'] else 152 if ('2 ×' in p['opis'] or 'USB' in p['opis']) else 81
        pion = 'pionow' in p['opis']
        g = box(x - 40, y - w / 2, x + 40, y + w / 2) if pion else box(x - w / 2, y - 40, x + w / 2, y + 40)
        r.wypelnij(g, (255, 255, 255))
        r.wielokat(g, 'E-GNIAZDO', lineweight=25)
        for i in range(max(1, int(w // 75))):
            c_ = (x, y - w / 2 + 40 + i * 72) if pion else (x - w / 2 + 40 + i * 72, y)
            r.m.add_circle(c_, 22, dxfattribs={'layer': 'E-GNIAZDO', 'lineweight': 13})
    elif t == 'Kl':
        g = box(x - 40, y - 40, x + 40, y + 40)
        r.wypelnij(g, (255, 255, 255))
        r.wielokat(g, 'E-STEROWANIE', lineweight=25)
        for du in ((-20, 20) if '4 klaw' in p['opis'] else (0,)):
            r.linia((x + du, y - 30), (x + du, y + 30), 'E-STEROWANIE', lineweight=13)
    elif t in ('K', 'S'):
        r.wypelnij(okrag(q, 35, 16), (236, 248, 238))
        r.wielokat(okrag(q, 35, 16), 'T-AUTOMATYKA' if t == 'K' else 'T-SSWIN', lineweight=25)
    elif t == 'N':
        r.wielokat(box(x - 45, y - 45, x + 45, y + 45), 'E-STEROWANIE', lineweight=25)
        r.linia((x - 45, y - 45), (x + 45, y + 45), 'E-STEROWANIE', lineweight=13)
    elif t == 'T':
        r.wielokat(box(x - 76, y - 40, x + 76, y + 40), 'T-LAN', lineweight=25)
    elif t == 'Ln':
        r.wypelnij(box(x - 40, y - 35, x + 40, y + 35), (255, 236, 190))
        r.wielokat(box(x - 40, y - 35, x + 40, y + 35), 'O-OPRAWA', lineweight=25)
    else:
        r.wielokat(Polygon([(x, y + 45), (x + 45, y), (x, y - 45), (x - 45, y)]), 'O-LED', lineweight=25)
    lab = k + ('*' if p['nowy'] else '')
    r.tekst(lab, (x + 70, y - 60) if dol else (x + 70, y + 60), 1.8, SC2, 'TL' if dol else 'BL', 'X-OPISY', kolor=1 if p['nowy'] else None, tlo=True, rejestruj=False)


# ====================================================================== DETALE
DET0 = (300000, 0)


def _pr(r, g, rgb, w='W-ZABUDOWA', lw=25, mat=None, sc=10):
    r.wypelnij(g, rgb)
    if mat:
        r.kreskuj(g, mat, sc)
    r.wielokat(g, w, lineweight=lw)


def _promienie(r, a, pts_):
    for q in pts_:
        r.linia(a, q, 'O-LED', linetype='KRESKOWA', lineweight=13, color=30)


def detal_S1(r, o):
    """Witryna — przekrój pionowy przez środek (1:10), x od lica ściany, z od ±0,00: cokół z LED, szuflady w linii komody, dno dąb w linii
    blatu komody +0,70, 2 półki z LED, drzwi (geometria z gab_dane)."""
    s = 10
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    zp, cr = D.POLKI, 450 - D.CR
    zt = zp[2] + 120
    _pr(r, B(-160, -60, 620, 0), (240, 238, 234), 'A-SCIANA-PRZEKROJ', 35, 'PLYTA', sc=s)
    _pr(r, B(-255, 0, -15, zt), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 50, 'MUR', sc=s)
    _pr(r, B(-15, 0, 0, zt), (244, 242, 238), 'A-SCIANA-WYKONCZ', 18, sc=s)
    _pr(r, B(20, 6, cr, 100), KOL['cokol'], lw=25)
    _pr(r, B(cr + 5, 85, cr + 20, 100), KOL['led'], 'O-LED', 25)
    _promienie(r, P(cr + 12, 85), [P(cr, 0), P(cr + 50, 0), P(cr + 140, 0)])
    _pr(r, B(0, 100, 428, 118), KOL['kaszmir'])                                    # wieniec dolny
    _pr(r, B(0, 118, 18, D.LH - 25), KOL['kaszmir'])                               # plecy części szufladowej
    _pr(r, B(431, 102, 450, D.ZS - 1.5), KOL['kaszmir'], lw=35)                     # fronty szuflad — linia szuflad komody
    _pr(r, B(431, D.ZS + 1.5, 450, D.LH - 29), KOL['kaszmir'], lw=35)
    _pr(r, B(40, 130, 410, D.ZS - 40), (250, 250, 250), lw=13)                      # skrzynka szuflady
    _pr(r, B(18, D.LH - 25, 450, D.LH), KOL['dab_blat'], lw=35)                     # dno ekspozycji dąb 25 = linia blatu
    _pr(r, B(0, D.LH - 25, 18, zt), KOL['antracyt'])                               # plecy antracyt
    for z in zp[1:3]:
        _pr(r, B(18, z, 420, z + 8), KOL['szklo'], lw=18)
        _pr(r, B(390, z - 10, 405, z), KOL['led4k'], 'O-LED', 25)
        _promienie(r, P(397, z - 10), [P(150, z - 235), P(260, z - 235), P(380, z - 235)])
    for zb, Hc, w in ((zp[0], 140, 320), (zp[1] + 8, 130, 250)):
        _auto_przekroj(r, P, 85, zb, 85 + w, Hc)
    _pr(r, B(428, D.LH + 2, 448, zt), KOL['szyba_rama'], lw=35)                     # drzwi: rama alu 20 + VSG
    r.linia(P(438, D.LH + 20), P(438, zt), 'W-ZABUDOWA', lineweight=13)
    for p_, q, t in (((438, zp[2] - 80), (560, zt - 40), 'drzwi VSG 33.1 (filtr UV) w ramie alu 20, zamek'),
                     ((398, zp[2] - 5), (560, zt - 100), 'profil LED G5 15 × 10 pod półką, skos 30°, 4000 K, CRI ≥ 95'),
                     ((300, zp[2] + 4), (560, zt - 160), 'półka ESG 8 mm na wspornikach, co 243'),
                     ((9, zp[1] + 100), (560, zt - 220), 'plecy MDF lakier antracyt supermat'),
                     ((200, zp[0] + 70), (560, zt - 280), 'model LEGO 1:8 (dł. 560–600)'),
                     ((200, D.LH - 12), (560, zt - 340), 'dno ekspozycji dąb F2 25 — w linii blatu komody +0,70'),
                     ((440, D.ZS - 60), (560, zt - 460), 'szuflady F4 push-to-open — w linii szuflad komody'),
                     ((cr + 12, 92), (560, 160), 'LED nocny w cokole (grupa LN01)'),
                     ((200, 50), (560, 80), 'cokół 100 cofnięty 80, nóżki regulowane')):
        r.odnosnik(P(*p_), P(*q), t, s)
    r.wymiary([o[1] + z for z in (0, 100, D.ZS, D.LH, zp[1], zp[2])], o[0] - 300, s, 'y', odn=o[0] - 255, j='mm')
    r.wymiary([o[0] + x for x in (0, 18, 420, 450)], o[1] + zt + 30, s, 'x', odn=o[1] + zt, j='mm')


def _auto_przekroj(r, P, x0, z0, x1, Hc):
    g = Polygon([P(x0, z0 + 20), P(x0 + 20, z0 + .62 * Hc), P(x0 + .3 * (x1 - x0), z0 + Hc), P(x1 - .3 * (x1 - x0), z0 + Hc), P(x1 - 20, z0 + .62 * Hc), P(x1, z0 + 20)])
    r.wypelnij(g, (210, 210, 214))
    r.wielokat(g, 'W-MEBLE', lineweight=13)
    for xc in (x0 + 25, x1 - 25):
        r.wielokat(box(*P(xc - 22, z0), *P(xc + 22, z0 + 80)), 'W-MEBLE', lineweight=13)


def detal_S2(r, o):
    """Wnęka drukarki M1 w komodach — przekrój pionowy przez oś drukarki (1:10): cokół pełny, dno 36, granit 30 na tłumikach, P1S, blat, zabudowa TV."""
    s = 10
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    _pr(r, B(-160, -60, 620, 0), (240, 238, 234), 'A-SCIANA-PRZEKROJ', 35, 'PLYTA', sc=s)
    _pr(r, B(-255, 0, -15, 1250), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 50, 'MUR', sc=s)
    _pr(r, B(-15, 0, 0, 1250), (244, 242, 238), 'A-SCIANA-WYKONCZ', 18, sc=s)
    _pr(r, B(20, 4, 450 - D.CR, 100), KOL['cokol'], lw=25)                        # cokół pełny (płyta 18 na obwodzie + żebra)
    for x in (60, 450 - D.CR - 60):
        r.wielokat(B(x, 0, x + 30, 100), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=13)
    _pr(r, B(450 - D.CR + 5, 85, 450 - D.CR + 20, 100), KOL['led'], 'O-LED', 25)
    _pr(r, B(0, 100, 450, 136), KOL['kaszmir'], lw=35)                            # dno 2 × 18 klejone
    r.linia(P(0, 118), P(450, 118), 'W-ZABUDOWA', lineweight=9)
    for x in (45, 425):
        r.wielokat(B(x - 15, 136, x + 15, 142), 'W-MEBLE', lineweight=13)          # podkładki tłumiące
    _pr(r, B(0, 136, 18, 675), KOL['kaszmir'], lw=25)                            # plecy 18
    _pr(r, B(18, 136, 21, 672), KOL['antracyt'], lw=9)                           # wyłożenie wnęki antracyt
    _pr(r, B(30, 142, 450, 172), KOL['kamien'], lw=25, mat='PLYTA')              # granit 30
    _pr(r, B(61, 172, 450, 630), KOL['drukarka'], 'W-AGD', 35)
    r.wielokat(B(80, 200, 445, 610), 'W-AGD', lineweight=13)
    _pr(r, B(0, 675, 450, 700), KOL['dab_blat'], lw=35)
    _pr(r, B(0, 630, 450, 675), (250, 250, 250), lw=9)
    r.lam([P(61, 420), P(8, 420)], 'S-WENTYLACJA', lineweight=18)
    r.lam([P(28, 400), P(8, 420), P(28, 440)], 'S-WENTYLACJA', lineweight=18)
    r.wielokat(B(-6, 310, 0, 390), 'E-GNIAZDO', linetype='KRESKOWA', lineweight=18)
    _pr(r, B(0, D.PZ0 + 120, 50, 1250), (180, 172, 160), 'W-ZABUDOWA', 18)
    _pr(r, B(50, D.PZ0, 69, 1250), KOL['kaszmir'], lw=35)
    _pr(r, B(104, 884, 149, 1250), KOL['ekran'], 'W-AGD', 35)
    for p_, q, t in (((126, 1100), (560, 1210), 'TV 65″ (dół ekranu +0,88), zabudowa F4 na ramie 50'),
                     ((300, 690), (560, 1080), 'blat dąb F2 25 — wieniec górny komód'),
                     ((250, 650), (560, 1010), 'luz 51 nad drukarką: wentylacja wnęki, otwarta od frontu'),
                     ((250, 420), (560, 940), 'Bambu Lab P1S 389 × 389 × 458, 12,95 kg'),
                     ((20, 420), (560, 870), 'wylot wentylatora — 60 mm do ściany'),
                     ((-3, 350), (560, 800), 'GN3D h 0,35 we wnęce obok drukarki (za płaszczyzną przekroju)'),
                     ((240, 157), (560, 590), 'płyta granitowa 30 na 4 podkładkach tłumiących'),
                     ((240, 118), (560, 520), 'dno 36 (2 × 18 klejone) — leży na cokole na całej powierzchni'),
                     ((200, 50), (560, 450), 'cokół pełny 100 cofnięty 80, żebra co 300, nóżki stalowe'),
                     ((450 - D.CR + 12, 92), (560, 380), 'LED nocny w cokole (grupa LN01)'),
                     ((9, 640), (560, 300), 'plecy 18 kotwione do SW11 (2 kątowniki), wnęka wyłożona antracytem')):
        r.odnosnik(P(*p_), P(*q), t, s)
    r.tekst('DET09 — czujka dymu na stropie +2,80 nad wnęką', P(225, 1290), 1.8, s, 'MC', 'T-SSWIN', tlo=True)
    r.wymiary([o[1] + z for z in (0, 100, 136, 172, 630, 700, 884)], o[0] - 300, s, 'y', odn=o[0] - 255, j='mm')
    r.wymiary([o[0] + x for x in (0, 30, 61, 450)], o[1] - 110, s, 'x', odn=o[1] - 60, j='mm', strona=-1)


def detal_S3(r, o):
    """Stanowisko pracy — przekrój pionowy w osi monitora (1:20): biurko siedząco i stojąco, monitor, lampka, oko, zasięg stóp."""
    s = 20
    P = lambda x, z: (o[0] + x, o[1] + z)          # x — odległość od lica ściany płn. w głąb pokoju
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    _pr(r, B(-300, -80, 1700, 0), (240, 238, 234), 'A-SCIANA-PRZEKROJ', 35, 'PLYTA', sc=s)
    _pr(r, B(-255, 0, -15, 2200), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 50, 'MUR', sc=s)
    _pr(r, B(-15, 0, 0, 2200), (244, 242, 238), 'A-SCIANA-WYKONCZ', 18, sc=s)
    by0, by1 = D.YN - D.BY1, D.YN - D.BY0
    _pr(r, B(by0, D.BH - 25, by1, D.BH), KOL['dab_blat'], lw=35)
    r.wielokat(B(by0, D.BH_STOJ - 25, by1, D.BH_STOJ), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    _pr(r, B(380, 40, 450, D.BH - 25), KOL['czarny'], lw=18)
    _pr(r, B(by0 + 40, 0, by1 - 40, 40), KOL['czarny'], lw=18)
    _pr(r, B(by0 + 40, D.BH - 145, by0 + 200, D.BH - 30), KOL['czarny'], lw=13)
    ey0, ey1 = D.YN - (-3970), D.YN - (-4110)
    _pr(r, B(ey0, 830, ey1, 1215), KOL['ekran'], 'W-AGD', 35)
    _pr(r, B(ey0 - 10, 1215, ey1 + 30, 1245), KOL['czarny'], 'O-OPRAWA', 25)
    _promienie(r, P(ey1 + 20, 1215), [P(ey1 + 120, D.BH), P(ey1 + 380, D.BH), P(ey1 + 620, D.BH)])
    r.lam([P(ey0 - 10, 1240), P(-0, 1500)], 'O-LED', linetype='KRESKOWA', lineweight=13, color=30)
    r.lam([P(86, D.BH), P(86, 1060), P(ey0, 1060)], 'W-AGD', lineweight=25)
    oy = D.YN - D.OKO_Y
    r.wielokat(okrag(P(oy, D.OKO_Z), 45, 16), 'K-STREFA', lineweight=25)
    r.lam([P(oy, D.OKO_Z), P(ey1, 1020)], 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    r.lam([P(oy, D.OKO_Z), P(ey1, 1215)], 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    r.wielokat(okrag(P(oy - 80, 1640), 45, 16), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    # fotel (sylwetka)
    fx = D.YN - D.KRZ[1]
    _pr(r, B(fx - 250, 450, fx + 250, 520), KOL['siatka'], 'W-MEBLE', 18)
    _pr(r, B(fx + 200, 520, fx + 260, 1180), KOL['siatka'], 'W-MEBLE', 18)
    r.lam([P(fx, 450), P(fx, 120), P(fx - 330, 60), P(fx + 330, 60)], 'W-MEBLE', lineweight=18)
    for xs in (-330, 330):
        r.wielokat(okrag(P(fx + xs, 30), 30, 12), 'W-MEBLE', lineweight=13)
    r.wielokat(B(-6, 260, 0, 340), 'E-GNIAZDO', linetype='KRESKOWA', lineweight=18)
    r.lam([P(by1 - 300, D.BH - 145), P(by1 - 300, 300), P(0, 300)], 'W-AGD', linetype='KRESKOWA', lineweight=13)
    r.lam([P(fx - 150, 500), P(620, 400), P(170, 95), P(5, 70)], 'K-STREFA', linetype='KRESKOWA', lineweight=25)   # noga wyprostowana
    r.wielokat(okrag(P(620, 400), 30, 12), 'K-STREFA', lineweight=13)
    for p_, q, t in (((3, 120), (1750, 2050), 'ściana w strefie stóp: farba klasy 1 odporności na szorowanie (PN-EN 13300) — ślady zmywalne'),
                     (((ey0 + ey1) / 2, 1100), (1750, 1900), 'monitor 49″ 32:9 na ramieniu VESA, lico 270 od krawędzi tylnej'),
                     ((ey1, 1230), (1750, 1780), 'lampka monitorowa: światło na blat + podświetlenie ściany'),
                     ((oy, D.OKO_Z), (1750, 1660), 'oko siedzącego +1,24: 840 do ekranu, górna krawędź −25'),
                     ((oy - 80, 1640), (1750, 1540), 'oko stojącego ≈ +1,64 przy blacie +1,15'),
                     ((by1 - 200, D.BH), (1750, 1100), 'blat dąb 25: +0,75 siedząco / +1,15 stojąco (pamięć)'),
                     ((by0 + 120, D.BH - 90), (1750, 980), 'kosz kablowy: listwa, stacja dokująca'),
                     ((300, 230), (1750, 760), 'zasięg stóp przy nogach wyprostowanych (oś fotela ± 450)'),
                     ((10, 300), (1750, 300), 'GN7 (ramka pozioma 4×) i LAN01 h 0,30 w jednej linii przy prowadnicy kabli — za płaszczyzną przekroju, poza strefą stóp')):
        r.odnosnik(P(*p_), P(*q), t, s)
    r.wymiary([o[1] + z for z in (0, 300, D.BH, 830, D.OKO_Z, 2000)], o[0] - 330, s, 'y', odn=o[0] - 255, j='mm')
    r.wymiary([o[0] + x for x in (0, by0, ey1, by1, oy)], o[1] - 160, s, 'x', odn=o[1], j='mm', strona=-1)


def detale(r):
    for f, t, (px, py, w, h), c, sk in (
            (detal_S1, 'S1 — witryna: dno w linii blatu komody, półki z LED, drzwi VSG, cokół z LED nocnym', (446, 296, 175, 150), (420, 640), 10),
            (detal_S2, 'S2 — wnęka drukarki 3D w komodach (M1) i TV nad nimi', (628, 296, 196, 196), (420, 640), 10),
            (detal_S3, 'S3 — stanowisko pracy w osi monitora (siedząco / stojąco)', (446, 90, 270, 156), (1700, 1000), 20)):
        o = (DET0[0] + {detal_S1: 0, detal_S2: 4000, detal_S3: 10000}[f], DET0[1])
        f(r, o)
        r.rzutnia(px, py, w, h, (o[0] + c[0], o[1] + c[1]), sk)
        r.pt(t + f'   1:{sk}', px + 2, py + h + 2, 2.5, gr=True)


def arkusz_rozwiniecia():
    r = Rys('A1', 'F-1.04_02', '1.04 Gabinet — rozwinięcia ścian i detale',
            'Skala 1:25 (detale 1:10, 1:20) • wymiary w mm od ±0,00 • kierunki widoków A–D na rzucie F-1.04_01 • numery elementów wg zestawienia',
            'Architektura wnętrz', '1:25', m, stadium=STADIUM)
    r.rzutnia(20, 66, 420, 514, pz(210, 323), SC2)
    for k in WIDOKI:
        widok(r, k)
    detale(r)
    mat = [
        ['F4 kaszmir supermat (MDF lakier, anti-finger)', 'witryna (korpus), komoda, zabudowa za TV (MDF ryflowany), szafka nocna (wariant S)'],
        ['F2 dąb (fornir, olej twardy)', 'blat biurka 25, blat komody i dno witryny 25 (jedna linia +0,70) — akcent drewna'],
        ['Zdjęcia: rama alu czarna 20, passe-partout, akryl AR', 'galeria nad kanapą (tryptyk 3 × 50 × 70)'],
        ['Akcent 7B8978 (szałwia)', 'poduszki kanapy — jedyny akcent koloru'],
        ['Trawertyn Ś9, stal czarna', 'stoliczek przy kanapie'],
        ['Antracyt supermat 282A2E', 'plecy witryny (tło modeli), wyłożenie wnęki drukarki'],
        ['Szkło: VSG 33.1 (filtr UV), ESG 8', 'drzwi i półki witryny'],
        ['Aluminium czarne mat, RAL 9005', 'rama drzwi witryny, stelaż biurka, cokoły'],
        ['Tynk NCS S 1502-Y50R, farba klasy 1 (PN-EN 13300), sufit biały', 'ściany (zmywalne — strefa stóp za biurkiem), strop bez sufitu podwieszanego'],
        ['P3 panel dąb AC5 10 mm', 'posadzka, mata pod podłogówkę; kółka fotela miękkie'],
        ['Tkaniny', 'kanapa bouclé jasne, dywan wełna greige; okna bez zasłon (żaluzje fasadowe)'],
    ]
    y = r.tabela(446, 584 - 14, [('Materiał (kierunek K1 Japandi)', 82), ('Gdzie', 100)], mat, h=2.0, pad=0.6, tytul='MATERIAŁY I WYKOŃCZENIA')
    sw = [
        ['G1', 'oprawa centralna Ø 600, ściemniana (DIM2)', 'praca 100 %, wieczór 30 %, noc 10 %'],
        ['LMP', 'lampka monitorowa (USB-C z monitora)', 'praca — sterowana z monitora'],
        ['G5', 'LED witryny 4000 K CRI ≥ 95 (PWM2.CH3)', 'wieczór 40 %, wideorozmowa 30 %'],
        ['G6', 'LED halo zabudowy TV (krawędź górna i płd.), 2700 K, wł./wył.', 'TV, wieczór'],
        ['LN01', 'oprawa nocna przy drzwiach (w ramce z GN53) + LED w cokołach (CZ11)', 'noc — 2 min po ruchu'],
        ['GN8a', 'lampka nocna (gniazdo sterowane)', 'KL4.k2, Dobranoc — wył.'],
    ]
    r.tabela(634, 584 - 14, [('Grupa', 16), ('Oświetlenie (koncepcja; obwody i reguła D2)', 98), ('Sceny', 76)], sw, h=2.0, pad=0.6, tytul='OŚWIETLENIE I SCENY')
    uw = ('UWAGI WYKONAWCZE. 1. Witryna i komody: pomiar z natury po tynkach; kotwienie do SW11 (witryna 2,2 m, komody — sztywność pod drukarką). '
          '2. Kable TV, LED i zasilania w przestrzeni 50 za zabudową TV → przepust 80 × 40 w blacie → M3 — bez bruzd w murze nośnym SW11. '
          '3. Drukarka we wnęce M1: dno 36 na cokole pełnym, granit 30, tłumiki; obwód GN3D B10 + RCD 30 mA przez IO1.DO10, odcięcie z SATEL (L0); AMS w szufladzie M2 (rury PTFE ≤ 1 m — wg instrukcji Bambu Lab, do potw.). '
          '4. Podłogówka jest na całej posadzce, także pod komodą i witryną (IS-1.04): nie wiercić w podłodze, cokół z kratkami wentylacyjnymi. '
          '5. Okna Woodec: O4 zawiasy zach., O3 zawiasy płd. (D6) — potwierdzić przed zamówieniem. '
          '6. Modele LEGO wg kart producenta; Bugatti z lusterkami 320 szer. — głębokość wewnętrzna witryny 377. '
          '7. Ściana za biurkiem: farba klasy 1 odporności na szorowanie na mokro (PN-EN 13300); GN7 / LAN01 przy prowadnicy kabli, poza strefą stóp. '
          '8. Osprzęt: wszystkie ramki poziome, osie wg detali S4–S6 (arkusz F-1.04_03), tolerancja ± 2 mm w jednej ramce i osi.')
    r.pakapit(uw, 446, y - 6, 182, 2.0)
    return r


# ====================================================================== DETALE OSPRZĘTU (arkusz 3): pasy ścian z ramkami 1:10 i klawisze 1:2
OSP0 = (300000, 30000)


def _pas(r, o, k, u0, u1, z1, sc):
    """Pas ściany widoku k od u0 do u1, od posadzki do z1 — tło, posadzka, linie urwania."""
    r.wypelnij(box(o[0] + u0, o[1], o[0] + u1, o[1] + z1), (252, 251, 248))
    g = box(o[0] + u0 - 40, o[1] - 80, o[0] + u1 + 40, o[1])
    r.wypelnij(g, (236, 234, 230))
    r.kreskuj(g, 'PLYTA', sc)
    r.linia((o[0] + u0 - 40, o[1]), (o[0] + u1 + 40, o[1]), 'A-SCIANA-PRZEKROJ', lineweight=50)


def detal_S4(r, o):
    """Wejście (widok D od wewnątrz): drzwi po prawej, bok kanapy po lewej, trzy ramki 2× na jednej osi. 1:10."""
    s, ud, uo, uk = 10, D.XE - D.DRZWI[1], D.XE - D.OSW, D.XE - D.SX0
    _pas(r, o, 'D', uk - 110, ud + 190, 1700, s)
    P = lambda u, zz: (o[0] + u, o[1] + zz)
    _pr(r, box(*P(uk - 110, 90), *P(uk, 640)), KOL['boucle'], 'W-MEBLE', 25)
    _pr(r, box(*P(ud, 0), *P(ud + 190, 1700)), (250, 250, 250), 'A-STOLARKA', 35)
    r.linia(P(ud + 42, 0), P(ud + 42, 1700), 'A-STOLARKA', lineweight=13)
    _pr(r, box(*P(ud + 90, 1020), *P(ud + 190, 1040)), KOL['czarny'], 'A-STOLARKA', 18)
    r.linia(P(uo, -60), P(uo, 1660), 'X-OPISY', linetype='OSIOWA', lineweight=13)
    for rm in D.RAMKI:
        if rm[1] == 'S':
            ramka_elew(r, o, 'D', rm, s, opis=False, ikony=True)
    for zz, txt in ((1500, 'RM1 czujniki: TS04 | TH08'), (1050, 'RM2 klawisze: KL3-ROL | KL3'), (300, 'RM3: GN53 | LN01 (noc)')):
        r.tekst(txt, P(uo - 260, zz + 78), 1.8, s, 'L', 'X-OPISY', gr=True, tlo=True, rejestruj=False)
    r.tekst('klamka', P(ud + 180, 1085), 1.8, s, 'R', 'A-STOLARKA', tlo=True, rejestruj=False)
    r.tekst('kanapa', P(uk - 55, 400), 1.8, s, 'MC', 'W-MEBLE', rot=90, rejestruj=False)
    r.wymiary([o[1] + q for q in (0, 300, 1050, 1500)], o[0] + uk - 190, s, 'y', odn=o[0] + uk - 120, j='mm')
    r.wymiary([o[0] + q for q in (uk, uo - 80.5, uo + 80.5, ud)], o[1] - 150, s, 'x', odn=o[1] - 80, j='mm', strona=-1)
    r.wymiary([o[0] + q for q in (uk, uo, ud)], o[1] - 230, s, 'x', odn=o[1] - 80, j='mm', strona=-1)


def detal_S5(r, o):
    """Przy kanapie / szafce nocnej (widok C): pas między kanapą / łóżkiem a oknem O3. 1:10."""
    s, uk, uo, un = 10, D.YN - D.KLY, D.YN - D.OKNO_O3[0], D.YN - D.LOZ[3]
    _pas(r, o, 'C', uo - 90, un + 90, 1120, s)
    P = lambda u, zz: (o[0] + u, o[1] + zz)
    _pr(r, box(*P(uo - 90, 0), *P(uo, 1120)), (232, 241, 246), 'A-STOLARKA', 35)
    r.wielokat(box(*P(un, 0), *P(un + 90, 1000)), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    r.wielokat(box(*P(D.YN - D.SNY1, 150), *P(D.YN - D.SNY0, 500)), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    r.linia(P(uk, -60), P(uk, 1080), 'X-OPISY', linetype='OSIOWA', lineweight=13)
    for rm in D.RAMKI:
        if rm[1] == 'E':
            ramka_elew(r, o, 'C', rm, s, opis=False, ikony=True)
    r.tekst('RM4: KL4 | GN8', P(uk, 778), 1.8, s, 'MC', 'X-OPISY', gr=True, tlo=True, rejestruj=False)
    r.tekst('RM5: GN8a | GN8b', P(uk, 378), 1.8, s, 'MC', 'X-OPISY', gr=True, tlo=True, rejestruj=False)
    r.tekst('okno O3', P(uo - 45, 900), 1.8, s, 'MC', 'A-STOLARKA', rot=90, rejestruj=False)
    r.tekst('zagłówek (wariant S)', P(un + 45, 550), 1.8, s, 'MC', 'K-STREFA', rot=90, rejestruj=False)
    r.wymiary([o[1] + q for q in (0, 300, 500, 700)], o[0] + uo - 170, s, 'y', odn=o[0] + uo - 100, j='mm')
    r.wymiary([o[0] + q for q in (uo, uk - 80.5, uk + 80.5)], o[1] - 150, s, 'x', odn=o[1] - 80, j='mm', strona=-1)
    r.wymiary([o[0] + q for q in (uo, uk, un)], o[1] - 230, s, 'x', odn=o[1] - 80, j='mm', strona=-1)


def detal_S6(r, o):
    """Za biurkiem (widok B): strefa stóp, LAN01 i GN7 w jednej linii, ruch blatu. 1:10."""
    s, us, ue = 10, D.STOPY[1] - D.XW, D.XE - D.XW
    _pas(r, o, 'B', us - 200, ue, 800, s)
    P = lambda u, zz: (o[0] + u, o[1] + zz)
    _pr(r, box(*P(ue, 0), *P(ue + 60, 800)), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 35, 'MUR', s)
    _pr(r, box(*P(us - 200, D.BH - 25), *P(D.BX1 - D.XW, D.BH)), KOL['dab_blat'], 'W-MEBLE', 25)
    r.wielokat(box(*P(us - 200, 595), *P(D.BX1 - D.XW, 620)), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    r.wielokat(box(*P(us - 200, 475), *P(D.BX1 - 300 - D.XW, 590)), 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    g = box(*P(us - 200, 0), *P(us, 440))
    r.wypelnij(g, (236, 242, 232))
    r.wielokat(g, 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    r.tekst('strefa stóp', P(us - 100, 200), 1.8, s, 'MC', 'K-STREFA', rejestruj=False)
    r.linia(P(us - 200, 300), P(ue, 300), 'X-OPISY', linetype='OSIOWA', lineweight=13)
    e = {q['id']: q['b'] for q in D.elementy()}['BRK-sp']
    r.wielokat(box(*P(e[0] - D.XW, 0), *P(e[3] - D.XW, 595)), 'W-AGD', linetype='KRESKOWA', lineweight=13)
    for rm in D.RAMKI:
        if rm[1] == 'N':
            ramka_elew(r, o, 'B', rm, s, opis=False, ikony=True)
    r.tekst('RM6: LAN01', P(D.RAMKI[5][2] - D.XW - 30, 378), 1.8, s, 'MC', 'X-OPISY', gr=True, tlo=True, rejestruj=False)
    r.tekst('RM7: GN7 — 4 × 2P+Z', P(D.RAMKI[6][2] - D.XW, 378), 1.8, s, 'MC', 'X-OPISY', gr=True, tlo=True, rejestruj=False)
    r.tekst('najniżej: blat +0,62, kosz kablowy +0,48', P(us - 190, 532), 1.8, s, 'ML', 'K-STREFA', tlo=True, rejestruj=False)
    r.wymiary([o[1] + q for q in (0, 300, 475, 750)], o[0] + us - 280, s, 'y', odn=o[0] + us - 210, j='mm')
    w6, w7 = D.ramka_gran(D.RAMKI[5]), D.ramka_gran(D.RAMKI[6])
    r.wymiary([o[0] + q - D.XW for q in (D.STOPY[1], w6[0], w6[1], w7[0], w7[1], D.XE)], o[1] - 150, s, 'x', odn=o[1] - 80, j='mm', strona=-1)
    r.wymiary([o[0] + q - D.XW for q in (D.RAMKI[5][2], D.RAMKI[6][2], D.XE)], o[1] - 260, s, 'x', odn=o[1] - 80, j='mm', strona=-1)


def detal_S7(r, o):
    """Klawisze przy wejściu (RM2) i przy łóżku (RM4) — układ i piktogramy, 1:2."""
    s = 2
    for i, (k, nr) in enumerate((('D', 1), ('C', 3))):
        rm = D.RAMKI[nr]
        v = WIDOKI[k]
        uc = v['s'] * (rm[2] - v['u0'])
        q = (o[0] + i * 235 - uc, o[1] - rm[3])
        ramka_elew(r, q, k, rm, s, opis=False, ikony=True)
        for pid, x, y, _ in D.moduly(rm):
            u = v['s'] * ((y if v['os'] == 'x' else x) - v['u0'])
            r.tekst(pid, (q[0] + u, o[1] + 52), 2.2, s, 'BC', 'X-OPISY', gr=True, rejestruj=False)
            if pid not in D.KLAWISZE:
                continue
            (kol_, wie), kl = D.KLAWISZE[pid]
            for n, kk in enumerate(kl):
                cu, cz = u - 27.5 + 55 / kol_ * (n % kol_ + .5), rm[3] + 27.5 - 55 / wie * (n // kol_ + .5)
                r.tekst(kk[0], (q[0] + cu - 12.4, q[1] + cz + 55 / wie / 2 - 1.6), 1.8, s, 'TL', 'E-STEROWANIE', rejestruj=False)
                if kk[2]:
                    r.tekst(kk[2], (q[0] + cu, q[1] + cz - 9.2), 1.8, s, 'MC', 'X-OPISY', rejestruj=False)
        if k == 'D':
            r.tekst('lewa kolumna — okno O3 (wsch.), prawa — O4 (płn.)', (o[0], o[1] - 54), 1.8, s, 'TC', 'X-OPISY', rejestruj=False)
            r.tekst('← od strony kanapy          od strony drzwi →', (o[0], o[1] - 61), 1.8, s, 'TC', 'X-OPISY', rejestruj=False)
        else:
            r.tekst('← od strony okna          od strony łóżka →', (o[0] + i * 235, o[1] - 54), 1.8, s, 'TC', 'X-OPISY', rejestruj=False)


def detale_osprzetu(r):
    for f, t, (px, py, w, h), (u, zc), sk in (
            (detal_S4, 'S4 — wejście: jedna oś, trzy ramki', (358, 78, 106, 204), ((D.XE - D.SX0 + D.XE - D.DRZWI[1]) / 2 - 20, 720), 10),
            (detal_S5, 'S5 — przy kanapie / szafce nocnej', (472, 78, 76, 146), ((2 * D.YN - D.OKNO_O3[0] - D.LOZ[3]) / 2 - 50, 440), 10),
            (detal_S6, 'S6 — za biurkiem: gniazda poziomo', (556, 78, 92, 118), ((D.STOPY[1] + D.XE) / 2 - D.XW - 110, 260), 10),
            (detal_S7, 'S7 — klawisze przy wejściu (RM2) i przy łóżku (RM4)', (472, 234, 232, 70), (118, -6), 2)):
        o = (OSP0[0] + {detal_S4: 0, detal_S5: 8000, detal_S6: 16000, detal_S7: 24000}[f], OSP0[1])
        f(r, o)
        r.rzutnia(px, py, w, h, (o[0] + u, o[1] + zc), sk)
        r.pt(t + f'   1:{sk}', px + 2, py + h + 2, 2.2, gr=True)


# ====================================================================== ARKUSZ 3 — NAKŁADKA SMART HOME
def arkusz_sh():
    sc = 20
    r = Rys('A1', 'F-1.04_03', '1.04 Gabinet — nakładka punktów EL / SH i logika Smart Home',
            'Skala 1:20, detale 1:10 i 1:2 • osie ramek zwymiarowane od lic ścian [mm], h od ±0,00 • trasy, kable i obwody: IE-1.04, schemat: IE-1.04_02',
            'Instalacje elektryczne i Smart Home', '1:20', m, stadium=STADIUM)
    r.rzutnia(22, 214, 330, 352, (15720, -5450), sc)
    r.polnoc(340, 556, 5.5)
    r.podzialka(30, 220, sc, 2)
    podklad(r, sc)
    meble_rzut(r, sc, uproszczony=True)
    nakladka_rzut(r, sc, maxr=34, usuniete=True)
    W = r.wymiary
    P_ = punkty()
    luz = [p for p in P_ if p['h'] < 2750 and not D.ramka_punktu(p['id']) and not p['id'].startswith('KT')]          # punkty poza ramkami
    osie = lambda s: [q[2] for q in D.RAMKI if q[1] == s]                                                             # osie ramek
    W([D.XW] + osie('N') + [p['x'] for p in luz if abs(p['y'] - D.YN) < 5] + [D.XE], -2950, sc, 'x', j='mm')
    W([D.XW, D.DRZWI[1]] + osie('S') + [D.XE], -8300, sc, 'x', j='mm', strona=-1)
    W([D.YS] + osie('W') + [p['y'] for p in luz if abs(p['x'] - D.XW) < 5] + [D.YN], 13050, sc, 'y', j='mm')
    W([D.YS] + osie('E') + [p['y'] for p in luz if abs(p['x'] - D.XE) < 5] + [D.YN], 18450, sc, 'y', j='mm')
    W([D.XW, D.NAWIEW[0], D.DET[0], D.XC, D.CZ[0], D.XE], -2700, sc, 'x', j='mm')
    W([D.YS, D.DET[1], D.CZ[1], D.YC, D.NAWIEW[1], D.YN], 18800, sc, 'y', j='mm')
    r.tekst('łańcuchy zewnętrzne: punkty w stropie (nawiew, DET09, G1, CZ11)', (15770, -2550), 1.8, sc, 'MC', 'X-OPISY', tlo=True)
    r.tabela(24, 204, [('Poziom', 14), ('Działanie (L0 — sprzęt; L1 — boneIO bez HA i LAN; L2 — Home Assistant)', 314)], [list(x) for x in D.LOGIKA], h=2.0, pad=0.5,
             tytul='LOGIKA SMART HOME 1.04')
    rows = [[p[0] + ('*' if not p[7].startswith('bez zmian') else ''), f"{p[3] / 1000:.2f} / {p[4] / 1000:.2f} / {p[5] / 1000:.2f}".replace('.', ','), p[6], p[8], p[7]] for p in D.PUNKTY]
    y = r.tabela(358, 566, [('ID', 15), ('x / y / h [m]', 32), ('Punkt', 150), ('Sterowanie, obwód (propozycja)', 128), ('Zmiana względem bazy', 146)], rows, h=2.0, pad=0.5,
                 tytul='PUNKTY 1.04 — STAN BAZY 2026-12-20 (* nowy lub zmieniony względem PT02)')
    yu = y - 12
    y = r.tabela(358, y - 5, [('Usunięty', 18), ('Dlaczego', 160)], [list(u) for u in D.USUNIETE], h=2.0, pad=0.5, tytul='PUNKTY BAZY USUNIĘTE (szare × na rzucie)')
    bil = [
        ['RPral/IO1 DO', '8 (G1a/b DO06, LN01 DO07, G4 DO08…)', 'DO08 zwolnione (G4); DO09 GN8a, DO10 GN3D, DO11 G6 (halo TV)', '10 / 32', '69 %'],
        ['RPral/IO1 DI', '9 (DI08 pralnia KL-1.03, DI09 SATEL PIR02)', 'DI10 KL3.k2, DI11 KL4.k2, DI12 CZ11; DI04 KL3.k1 i DI05 KL4.k1 bez zmian', '12 / 32', '62 %'],
        ['RPral/IO3 DI', '8 (DI09 WIATR, DI11 ZRZUT)', 'DI01/02 okno O3 ↑/↓, DI03/04 okno O4 ↑/↓ (wolne po karniszu N10), DI10 Dobranoc (KL4.k2)', '11 / 32', '66 %'],
        ['RPral/PWM2 CH', '5 / 8 (SM4, G3a/b, SM7 — elektryka_sh.yaml)', 'G3a, G3b usunięte (okna bez karniszy); G5 witryna (CH8)', '4 / 8 *', '50 %'],
        ['RPral/PWM2 IN', 'IN6 KL3.k4, IN7 KL4.k2', 'IN6 → KL3.k2 (Wieczór), IN7 KL4.k2 (Dobranoc)', 'bez zmian', '—'],
        ['RPral/DIM2 (nowy)', '—', 'Shelly Pro Dimmer 2PM: O1 G1, O2 rezerwa (D2)', '1 / 2', '50 %'],
        ['SATEL', 'Z03, Z04 (kontaktrony)', '+ strefa DET09 (Z42 — do potw.) + wyjście odcięcia GN3D', '—', 'wg centrali'],
        ['GW-RPral RS-485', 'TH01, TH02', '+ TH08 (CO2/RH/T Modbus)', '—', '—'],
    ]
    y = r.tabela(358, y - 5, [('Moduł', 32), ('Baza', 70), ('Zmiana (gabinet)', 112), ('Po zmianie', 22), ('Rezerwa', 18)], bil, h=2.0, pad=0.5,
                 tytul='BILANS MODUŁÓW (zasada: rezerwa ≥ 30 %)')
    y = r.tabela(358, y - 5, [('Scena', 28), ('Wyzwalacz', 52), ('G1', 16), ('G5', 16), ('G6 TV', 16), ('Lampka GN8a', 18), ('LN01 + cokoły', 22), ('Żaluzje fasadowe N1/N2', 46), ('GN3D drukarka', 26), ('Wentylacja', 31)],
                 [list(x) for x in D.SCENY], h=2.0, pad=0.5, tytul='SCENY 1.04 (L2 Home Assistant; KL3, KL3-ROL i KL4 działają też bez HA i LAN — L1)')
    r.pakapit('Uwaga: przydział kanałów RPral/PWM2 w punkty_parter_baza.json (G3a/G3b na CH5, SM7 na CH6-7) jest niezgodny z elektryka_sh.yaml '
              '(G3a/b CH2-3, SM7 CH4-5) — dotyczy 1.01, 1.05, 1.07 i 1.08, rejestr P-181. G5 ma CH8, wolny w obu dokumentach.', 552, yu, 276, 2.0)
    detale_osprzetu(r)
    kl = [[f'{pid}.{q[0]}', q[3], q[4], q[5]] for pid, (_, kk) in D.KLAWISZE.items() for q in kk]
    r.tabela(656, 232, [('Klawisz', 18), ('Krótko', 52), ('Przytrzymanie (≥ 0,8 s)', 50), ('Wejście (RPral)', 50)], kl, h=2.0, pad=0.5, tytul='KLAWISZE — DZIAŁANIE LOKALNE (L1, bez HA i sieci)')
    return r


def zapisz(r, nazwa):
    stara = str(r.model.pr['projekt']['data'])                     # data arkusza zamiast daty modelu domu
    for e in [*r.p.query('TEXT'), *(x for i in r.p.query('INSERT') for x in i.attribs)]:
        if e.dxf.text == stara:
            e.dxf.text = DATA
    f = OUT / f'{nazwa}.dxf'
    r.d.saveas(str(f))
    print('DXF', f)
    return f


if __name__ == '__main__':
    zapisz(arkusz_rzut(), 'F-1.04_01_Rzut')
    zapisz(arkusz_rozwiniecia(), 'F-1.04_02_Rozwiniecia')
    zapisz(arkusz_sh(), 'F-1.04_03_SmartHome')
