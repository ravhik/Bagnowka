# -*- coding: utf-8 -*-
"""Bramka 1 (Funkcja 2D): sypialnia 1.07 z przejściem i garderoba 1.06 — koncepcja 2026-12-18, do akceptacji inwestora.

Arkusze (DXF → CADCraft MCP → DWG + PDF). Geometria wyłącznie z syp_dane.py, tej samej co wizualizacje render_sypialnia.py:
  F-1.06_1.07_01_Rzut          A1, 1:20 — rzut z kreskowaniem murów, zabudowami, stolarką z łukami otwierania, wymiarami w mm,
                               kontrolą ergonomii, nakładką punktów EL/SH (warstwy O-, E-, T-), zestawieniem, zmianami punktów
                               do Bramki 3 i decyzjami do akceptacji.
  F-1.06_1.07_02_Rozwiniecia   A1, 1:25 — rozwinięcia A (ściana TV i szafa), A1 (szafa — wnętrze), B (ściana łóżka), C (okno),
                               D (ściana płn. sypialni), E (ściana przejścia z drzwiami do garderoby), F i G (zabudowy G01, G02).
Uruchomienie:  Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\narzedzia\\pt2\\cad_sypialnia.py
Wynik: Srodowisko/_build/parter/_robocze/dxf_pokoje/F-1.06_1.07_0x_*.dxf (druk: CADCraft, układ = numer arkusza, fit:false).
"""
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU.parent))
sys.path.insert(0, str(TU.parent / 'ogrod'))

from shapely.geometry import LineString, Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import src as OG  # noqa: E402  — ściany parteru z modelu domu (budynek.yaml + architektura.yaml)
import syp_dane as D  # noqa: E402
from bagnowka.cad import Rys  # noqa: E402
from cad_pokoje import _arc_pts, _draw_hanger_bar, _draw_view_marker, _sym_czujnik, _sym_gniazdo, _sym_lacznik, _sym_oprawa, _sym_wypust24  # noqa: E402
from model_pt2 import O, m, pts  # noqa: E402
import copy as _c
m = _c.copy(m)
m.pr = {**m.pr, 'projekt': {**m.pr['projekt'], 'data': '2026-12-28', 'rewizja': '10'}}

OUT = O / '_robocze' / 'dxf_pokoje'
OUT.mkdir(parents=True, exist_ok=True)
STADIUM = 'BRAMKI 1 i 2 — DECYZJE D1–D5 PRZYJĘTE (P-239, P-240)'
H = D.H

KOL = {  # wypełnienia [RGB] — jasne odcienie materiałów, czytelne w druku
    'tynk': (243, 241, 237), 'lam_tlo': (140, 124, 108), 'dab': (228, 208, 180), 'dab_jasny': (236, 222, 200), 'kaszmir': (226, 220, 210), 'biel': (247, 246, 243), 'cokol': (120, 112, 104),
    'welur': (216, 208, 198), 'posciel': (251, 250, 247), 'len': (238, 232, 222), 'dywan': (240, 236, 229), 'zaslona': (232, 226, 216),
    'czarny': (64, 64, 68), 'mosiadz': (204, 180, 136), 'lustro': (214, 228, 236), 'szklo_cz': (52, 52, 58), 'donica': (200, 166, 136),
    'led': (255, 206, 110), 'akcent_syp': (196, 204, 194), 'akcent': (196, 204, 194), 'led4k': (255, 226, 170), 'sufit': (247, 246, 243), 'tk1': (196, 194, 190), 'tk2': (226, 221, 212), 'tk3': (172, 182, 190),
}
NR = {'SZP': 1, 'SZP-bok': 2, 'PTV': 3, 'KTV-top': 4, 'TV': 5, 'DON-K': 6, 'BZ-E': 7, 'LOZ': 8, 'SN-N': 9, 'SN-S': 9, 'KK-N': 10, 'KK-S': 10,
      'KAR': 11, 'ZAS-L': 12, 'ZAS-P': 12, 'DYW': 13, 'ZG-W': 14, 'ZG-S': 15, 'DRZ-G': 16, 'G01': 17, 'G02': 18, 'LUS': 19, 'SB-TV': 20}
ZESTAWIENIE = [  # nr, element, wymiary [mm], materiał i uwagi
    (1, 'Szafa w przejściu SZ-P', '3460 × 600 × 2780', 'korpus płyta biała 18, 6 skrzydeł 560 otwieranych (wytyczna) + stała blenda 100 z KL8; fronty F4 kaszmir supermat, pionowe frezy uchwytowe; zawiasy z hamulcem 110°; LED nocny SM5a pod korpusem, LED SM10 wewnątrz (kontaktrony)'),
    (2, 'Bok szafy od sypialni', '600 × 18 × 2800', 'F4 kaszmir — czysty bok bez osprzętu (TH02 ukryty pod płytą TV)'),
    (3, 'Zabudowa za TV (dąb F2)', f'{D.YR - 18 - D.OS + 1200:.0f} × 1700 × 69, h +0,60…+2,30', 'płyta drewnopodobna / fornir dąb F2 (usłojenie pionowe) na ukrytej ramie 50 kotwionej do SW18, bok płn. dosunięty do SZ-P; wycięcie 900 × 450 na uchwyt TV i puszki; LED SM7 2700 K (halo 3 krawędzie); czujnik TH02 ukryty od spodu na skraju płn.'),
    (4, 'Konsola stojąca od zasłon do szafy', f'{D.K1 - D.K0:.0f} × 350 × 480', 'cokół 100 cofnięty 80 z LED SM5c — efekt lewitacji; korpus i fronty F4 push-to-open 3 × 575 + 3 × 626 (złącze w osi TV i łóżka); blat F4 do ściany zakrywa kanał kablowy 40; koniec płd. 30 mm przed pakietem zasłony'),
    (5, 'TV Sony BRAVIA 75″', 'ok. 1674 × 964 × 50 — do potw.', 'model do wyboru (BRAVIA 7 / BRAVIA 8); uchwyt płaski VESA 300 × 300 (do potw.) w wycięciu zabudowy; tył TV 35 mm od zabudowy — miejsce na Ambilight DIY z GN12; oś h +1,25; oczy → ekran 3,48 m'),
    (6, 'Roślina na konsoli', 'doniczka Ø ok. 260, wys. ok. 0,8 m', 'np. fikus sprężysty — na końcu konsoli przy oknie (najlepsze światło), poza pakietem zasłony (decyzja inwestora)'),
    (7, 'Lamele za łóżkiem BZ-E', f'h 1300, gr. 40; {D.Y_ZGS - D.YS}', 'listwy pionowe 30 × 18 co 45 (przerwa 15) w dekorze F2 jak płyta TV, ciemna płyta 10 na listwach 12, bez filcu; wieniec 40 × 20 z LED SM8; nad szafkami gładkie pola na gniazda i łączniki (+0,54…+0,78), klocki pod kinkiety'),
    (8, 'Łóżko Tapirobek 180 × 200', '2120 × 1960, zagłówek h 1150', 'posiadane — tkanina Fargotex Zoya 40266, nóżki czarne; wymiary do pomiaru z natury'),
    (9, 'Szafki nocne wiszące × 2', '500 × 400 × 300, h +250…+550', '2 szuflady F4 tip-on, korpus dąb F2; pod spodem gotowa oprawa nocna SM9 z czujnikiem ruchu i światła'),
    (10, 'Kinkiety × 2', 'oś szafki, h +1150', 'LED z ruchomą głowicą do czytania + światło w górę, 2700 K, CRI ≥ 90, ściemniane — model do wyboru (czarny / mosiądz)'),
    (11, 'Maskownica karnisza', '3970 × 160 × 150', 'od ściany do ściany, karnisz 2-szynowy (zasłona zaciemniająca + firana w przyszłości), napęd N4, LED SM4 ściemniany'),
    (12, 'Zasłony zaciemniające', 'pakiety 555 i 640', 'len + podszewka blackout, pakiety poza światłem okna O4'),
    (13, 'Dywan', '2400 × 2950', 'wełna, ton jasny greige'),
    (14, 'Ściana ZG-W + narożnik R150', 'gr. 100, 0…2800', 'zamiast SW15 przy garderobie: od przejścia dąb F2, kieszeń drzwi 800, lustro; narożnik R = 150 mm w kolorze ściany, na styku z dębem szczelina cienia 3 mm; TS06 dyskretny w murowanej SW15'),
    (15, 'Ściana ZG-S (gładka)', 'gr. 100, 0…2800', 'zamiast SW16: od łóżka gładka płyta GK malowana jak ściany, bez dębu i bez LED (40 + rdzeń 60 z wełną 24), od garderoby plecy G01; obraz 700 × 900'),
    (16, 'Drzwi do garderoby', '800 × 2100, światło 760', 'kasetowe (wytyczna) bezprzylgowe dąb F2, kaseta meblowa z domykiem w ZG-W (przesunięte 90 mm na N dla łuku R150)'),
    (17, 'Zabudowa G01 (płd.)', '2060 × 600 × 2780', 'otwarta, 2 moduły po ok. 1 m: na dole 4 szuflady F4 (0,09–1,06), prowadnice do frontów szer. 1 m, wyżej półki 25 mm 1,40 / 1,75 / 2,10 / 2,40 cofnięte 80, LED pod każdą (Ga2)'),
    (18, 'Zabudowa G02 (płn.)', '2060 × 600 × 2780', 'otwarta, 2 moduły po ok. 1 m: na dole 4 szuflady F4 (0,09–1,06), prowadnice do frontów szer. 1 m, wyżej półki 25 mm 1,40 / 1,75 / 2,10 / 2,40 cofnięte 80, LED pod każdą (Ga1)'),
    (19, 'Lustro w przejściu', '600 × 1900, h +250', 'na ścianie meblowej ZG-W, naprzeciw szafy (134 mm od łuku R150)'),
    (20, 'Soundbar pod TV', 'ok. 1150 × 110 × 65 — do potw.', 'np. Sony BRAVIA Theatre Bar 8 / Sonos Arc Ultra, czarny mat; stojący na blacie konsoli F4 w osi TV (z +480…+545), GN58 + HDMI eARC z HD01'),
]


def kol(e):
    return KOL.get(e['mat'], (245, 245, 245))


def luk(r, c, R_, a0, a1, w='K-STREFA', lt='KRESKOWA', lw=9):
    return r.m.add_arc(c, R_, a0, a1, dxfattribs={'layer': w, 'linetype': lt, 'lineweight': lw})


def okrag(c, r_, n=36):
    return Polygon([(c[0] + r_ * math.cos(2 * math.pi * i / n), c[1] + r_ * math.sin(2 * math.pi * i / n)) for i in range(n)])


# ====================================================================== ŚCIANY (model domu, PW K) + propozycja zmiany
REG = box(13250, -17950, 18250, -9560)
OTWORY = [box(14260, -17950, 16160, -17320), box(17640, -12639, 18250, -11839), box(14360, -10019, 15280, -9899)]
USUWANE = box(15480, -13479, 15600, -11119).union(box(15600, -13479, 17640, -13359))      # SW15 przy garderobie + SW16 — propozycja D1


def sciany():
    out = []
    for k, kl, w, b in OG.sciany_parteru():
        g = b.intersection(REG)
        if g.is_empty or k == 'SW16':
            continue
        if k == 'SW15':
            g = g.difference(USUWANE)
        g = g.difference(unary_union(OTWORY))
        if not g.is_empty:
            out.append((k, kl, w, g))
    return out


def tynk(r, a, b):
    g = LineString([a, b]).difference(unary_union(OTWORY + [box(D.PART_W[0], D.DRZWI_G[0], D.PART_W[1], D.DRZWI_G[1])]).buffer(16))
    r.linie(g, 'A-SCIANA-WYKONCZ', lineweight=25)


def podklad(r, sc):
    for k, kl, w, g in sciany():
        r.wypelnij(g, (236, 234, 230))
        r.kreskuj(g, 'EPS' if w == 'ociep' else 'MUR', sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=50 if w == 'rdzen' else 25)
    for a, b in (((D.XW, D.YNP), (D.XW, D.YS)), ((D.XW, D.YS), (D.XE, D.YS)), ((D.XE, D.YS), (D.XE, D.YG_N)), ((D.XW, D.YNP), (D.XP, D.YNP)),
                 ((D.XP, D.YNP), (D.XP, -11119)), ((D.PART_W[1], D.YG_N), (D.XE, D.YG_N))):
        tynk(r, a, b)
    # okno O4 — HS (podział 1/2: skrzydło przesuwne wsch.)
    x0, x1 = 14260, 16160
    r.wielokat(box(x0, -17470, x1, -17400), 'A-STOLARKA', lineweight=35)
    r.wielokat(box(x0 + 40, -17455, (x0 + x1) / 2 + 30, -17440), 'A-STOLARKA', lineweight=18)
    r.wielokat(box((x0 + x1) / 2 - 30, -17430, x1 - 40, -17415), 'A-STOLARKA', lineweight=18)
    r.lam([(15500, -17600), (15900, -17600)], 'A-STOLARKA', lineweight=18)
    r.lam([(15820, -17630), (15900, -17600), (15820, -17570)], 'A-STOLARKA', lineweight=18)
    r.tekst('O4 HS 190/230', (15210, -17680), 1.8, sc, 'TC', 'A-STOLARKA', tlo=True)
    # okno O8 — FIX
    r.wielokat(box(17730, -12639, 17800, -11839), 'A-STOLARKA', lineweight=35)
    r.linia((17765, -12639), (17765, -11839), 'A-STOLARKA', lineweight=18)
    r.tekst('O8 FIX 80/230', (17990, -12239), 1.8, sc, 'MC', 'A-STOLARKA', rot=90, tlo=True)
    # drzwi D-1.07: propozycja — zawias wsch. (D2); wariant PB (zawias zach.) przerywany
    hx, hy = D.ZAWIAS_D107
    r.wielokat(box(hx - 44, hy - 810, hx, hy), 'A-STOLARKA', lineweight=35)
    luk(r, (hx, hy), 810, 180, 270, 'A-OTWIERANIE', 'Continuous', 18)
    r.opis(['D-1.07 80/205 — zawiasy wsch.', '(decyzja D2 przyjęta 2026-12-19)'], (14700, -10300), sc, h=1.8, kier=[0, 345, 15], promien=6)


# ====================================================================== RZUT: zabudowy i meble
def szafa_rzut(r, sc):
    xf = D.XW + 600
    y0, y1 = D.YR, D.YNP - D.BLENDA_N
    w = (y1 - y0) / 6
    for i in range(6):
        ya, yb = y0 + i * w, y0 + (i + 1) * w
        r.linia((xf - 18, ya), (xf, ya), 'W-FRONTY', lineweight=18)
        hy, a0, a1 = (ya, 90, 0) if i % 2 == 0 else (yb, 270, 360)
        luk(r, (xf, hy), w, a0, a1)
    r.linia((xf - 18, D.YR), (xf - 18, D.YNP), 'W-FRONTY', lineweight=18)
    r.linia((xf - 18, y1), (xf, y1), 'W-FRONTY', lineweight=18)
    pary = [(D.YR + 18, D.YR + 1111), (D.YR + 1129, D.YR + 2231), (D.YR + 2249, D.YR + 3360)]
    _draw_hanger_bar(r, D.XW + 18, pary[0][0], D.XW + 564, pary[0][1], horizontal=False)
    _draw_hanger_bar(r, D.XW + 18, pary[2][0], D.XW + 564, pary[2][1], horizontal=False)
    r.linia((D.XW + 18, pary[1][0]), (D.XW + 564, pary[1][1]), 'W-FRONTY', lineweight=9)
    r.linia((D.XW + 18, pary[1][1]), (D.XW + 564, pary[1][0]), 'W-FRONTY', lineweight=9)
    for k, t in ((0, 'drążek długi'), (1, 'półki + szuflady'), (2, 'drążki podwójne')):
        r.tekst(t, (D.XW + 300, (pary[k][0] + pary[k][1]) / 2), 1.8, sc, 'MC', 'X-OPISY', rot=90, tlo=True)


def zigzag(r, x0, x1, y, amp=40, krok=70):
    p, x, s = [], x0, 1
    while x <= x1:
        p.append((x, y + s * amp))
        x += krok
        s = -s
    r.lam(p, 'W-MEBLE', lineweight=18)


def garderoba_rzut(r, sc, nm, g, front):
    x0, y0, x1, y1 = g
    yf = y1 if front == 'N' else y0
    sg = 1 if front == 'N' else -1
    E = {e['id']: e for e in D.elementy()}
    prz = sorted(E[k]['b'][0] for k in E if k.startswith(f'{nm}-p') and E[k]['typ'] == 'przegroda') + [x1]
    for xa, xb in zip(prz[:-1], prz[1:]):
        r.linia((xa, y0), (xa, y1), 'W-ZABUDOWA', lineweight=18)
        if xb - xa < 100:
            continue
        r.wielokat(box(xa + 20, min(yf, yf + sg * 500), xb - 2, max(yf, yf + sg * 500)), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        r.tekst('wysuw szuflad 500', ((xa + xb) / 2, yf + sg * 250), 1.8, sc, 'MC', 'K-STREFA', tlo=True)
        yp = yf - sg * D.GARD_COF
        r.linia((xa + 18, yp), (xb, yp), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
        r.linia((xa + 30, yp - sg * 26), (xb - 12, yp - sg * 26), 'O-LED', lineweight=25, color=30)
        r.tekst('szuflady + półki LED', ((xa + xb) / 2, (y0 + y1) / 2 - sg * 130), 1.8, sc, 'MC', 'X-OPISY', tlo=True)


def meble_rzut(r, sc):
    E = {e['id']: e for e in D.elementy()}
    rysuj = ['DYW', 'SZP', 'SZP-bok', 'KTV-top', 'PTV', 'TV', 'SB-TV', 'BZ-E', 'LOZ', 'SN-N', 'SN-S', 'ZG-W', 'ZG-W2', 'ZG-S', 'G01', 'G02']
    for k in rysuj:
        e = E[k]
        x0, y0, _, x1, y1, _ = e['b']
        g = box(x0, y0, x1, y1)
        if k == 'DYW':
            r.wielokat(g, 'W-MEBLE', linetype='KRESKOWA', lineweight=13)
            continue
        if k == 'LOZ':
            g = box(x0, y0, x1 + 100, y1)
        r.wypelnij(g, kol(e))
        lw = 50 if k in ('ZG-W', 'ZG-W2', 'ZG-S') else 35 if e['warstwa'] == 'W-ZABUDOWA' else 25
        r.wielokat(g, e['warstwa'], lineweight=lw)
    # Zaoblony narożnik dębowy ZG-NAROZ (R = 150 mm) między ZG-W a ZG-S (0 strat w G01)
    cx, cy, rr = D.PART_W[0] + D.ZG_R, D.Y_ZGS + D.ZG_R, D.ZG_R
    arc_pts = [(cx + rr * math.cos(math.pi + 0.5 * math.pi * i / 20), cy + rr * math.sin(math.pi + 0.5 * math.pi * i / 20)) for i in range(21)]
    poly_nr = Polygon(arc_pts + [(cx, D.PART_S[1]), (D.PART_W[1], D.PART_S[1]), (D.PART_W[1], cy)])
    r.wypelnij(poly_nr, KOL['tynk'])
    r.wielokat(poly_nr, 'W-ZABUDOWA', lineweight=50)
    r.tekst('R150', (D.PART_W[0] - 85, D.Y_ZGS - 95), 1.8, sc, 'MC', 'X-OPISY', tlo=True)
    for e in E.values():                                           # lamele przecięte na +1,10
        if e['typ'] == 'lamela' and e['b'][2] <= 1100 < e['b'][5] or e['id'].startswith('LAM-kk'):
            x0, y0, _, x1, y1, _ = e['b']
            r.wypelnij(box(x0, y0, x1, y1), KOL['dab'])
            r.wielokat(box(x0, y0, x1, y1), 'W-ZABUDOWA', lineweight=13)
    # przekroje ścian meblowych: płyty 18 + przestrzeń
    for k in ('ZG-W', 'ZG-W2'):
        x0, y0, _, x1, y1, _ = E[k]['b']
        r.linia((x0 + 18, y0), (x0 + 18, y1), 'W-ZABUDOWA', lineweight=13)
        r.linia((x1 - 18, y0), (x1 - 18, y1), 'W-ZABUDOWA', lineweight=13)
    x0, y0, _, x1, y1, _ = E['ZG-S']['b']
    r.linia((x0, y0 + 18), (x1, y0 + 18), 'W-ZABUDOWA', lineweight=13)
    r.linia((x0, y1 - 18), (x1, y1 - 18), 'W-ZABUDOWA', lineweight=13)
    # drzwi kasetowe: skrzydło zamknięte + kieszeń
    ya, yb = D.DRZWI_G
    r.wielokat(box(D.XP + 30, ya - 20, D.XP + 70, yb + 20), 'A-STOLARKA', lineweight=35)
    r.wielokat(box(D.XP + 26, D.KIESZEN[0], D.XP + 74, D.KIESZEN[1]), 'A-STOLARKA', linetype='KRESKOWA', lineweight=13)
    r.lam([(D.XP + 160, yb - 120), (D.XP + 160, ya - 220)], 'A-OTWIERANIE', lineweight=13)
    r.lam([(D.XP + 130, ya - 140), (D.XP + 160, ya - 220), (D.XP + 190, ya - 140)], 'A-OTWIERANIE', lineweight=13)
    # łóżko: zagłówek, poduszki, linia kołdry
    xl1 = D.XE - 40
    r.linia((xl1 - 100, D.OS - 980), (xl1 - 100, D.OS + 980), 'W-MEBLE', lineweight=18)
    for yp in (D.OS + 480, D.OS - 480):
        r.wielokat(box(xl1 - 560, yp - 380, xl1 - 140, yp + 380), 'W-MEBLE', lineweight=13)
    r.linia((xl1 - 600, D.OS - 970), (xl1 - 600, D.OS + 970), 'W-MEBLE', lineweight=13)
    # konsola stojąca: front, cokół cofnięty (pod blatem — przerywany); regał: półki otwarte, drzwiczki dołem
    xf = D.XW + 331
    r.linia((xf, D.K0), (xf, D.K1), 'W-FRONTY', lineweight=18)
    for k in sorted(E):
        if k.startswith('KTV-F') and k != 'KTV-F1':
            r.linia((xf, E[k]['b'][1] - 1.5), (D.XW + 350, E[k]['b'][1] - 1.5), 'W-FRONTY', lineweight=13)
    r.wielokat(box(D.XW + 40, D.K0 + 40, D.XW + 270, D.K1 - 40), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=13)
    r.tekst('TV 75″ + soundbar na dębowej płycie F2', (D.XW + 240, D.OS - 150), 1.8, sc, 'MC', 'W-AGD', rot=90, tlo=True)
    r.tekst('konsola h 0,48', (D.XW + 240, D.OS + 870), 1.8, sc, 'MC', 'X-OPISY', rot=90, tlo=True)
    # szafki nocne: wysuw szuflad
    for k in ('SN-N', 'SN-S'):
        x0, y0, _, x1, y1, _ = E[k]['b']
        r.wielokat(box(x0 - 300, y0 + 20, x0, y1 - 20), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    # maskownica karnisza i zasłony (nad płaszczyzną cięcia)
    x0, y0, _, x1, y1, _ = E['KAR']['b']
    r.wielokat(box(x0, y0, x1, y1), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    for k in ('ZAS-L', 'ZAS-P'):
        x0, y0, _, x1, y1, _ = E[k]['b']
        zigzag(r, x0, x1, (y0 + y1) / 2)
    # roślina na konsoli (doniczka + korona przerywana)
    x0, y0, _, x1, y1, _ = E['DON-K']['b']
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    r.wypelnij(okrag(c, 120), KOL['donica'])
    r.wielokat(okrag(c, 120), 'W-MEBLE', lineweight=25)
    r.wielokat(okrag(c, 260, 14), 'W-MEBLE', linetype='KRESKOWA', lineweight=9)
    # kinkiety (nad cięciem)
    for k in ('KK-N-g', 'KK-S-g'):
        x0, y0, _, x1, y1, _ = E[k]['b']
        r.wielokat(box(x0, y0, D.XE - 40, y1), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    szafa_rzut(r, sc)
    garderoba_rzut(r, sc, 'G01', E['G01']['b'][:2] + E['G01']['b'][3:5], 'N')
    garderoba_rzut(r, sc, 'G02', E['G02']['b'][:2] + E['G02']['b'][3:5], 'S')
    # lustro na ZG-W
    x0, y0, _, x1, y1, _ = E['LUS']['b']
    r.wielokat(box(x0, y0, x1, y1), 'W-ZABUDOWA', lineweight=25)


def usuwane_rzut(r, sc):
    """Ścianki PB zastąpione zabudową (propozycja D1) — obrys przerywany na wierzchu."""
    r.wielokat(USUWANE, 'A-PODKLAD', linetype='KRESKOWA', lineweight=25, color=1)
    r.tekst('SW15 / SW16 wg PB — przerywane', (16380, -12660), 1.8, sc, 'MC', 'X-OPISY', kolor=1, tlo=True)
    r.tekst('zastąpione zabudową (D1 przyjęta)', (16380, -12760), 1.8, sc, 'MC', 'X-OPISY', kolor=1, tlo=True)


def numery_rzut(r, sc):
    poz = {1: (13955, -11450), 2: (14000, -13720), 3: (13560, -15000), 4: (13830, D.OS - 1000), 5: (13870, D.OS + 430), 6: (14130, D.K0 + 560),
           7: (17300, -15800), 8: (16300, D.OS), 9: (16980, D.OS + 1650), 11: (15700, -17225), 12: (16500, -17060),
           13: (15050, -16550), 14: (15515, -13000), 15: (16150, -13484), 16: (15700, -12174), 17: (16100, -13150), 18: (16100, -11420), 19: (15300, -12950), 20: (14060, D.OS - 240)}
    for n, p in poz.items():
        r.numer(str(n), p, sc)


def nazwy_rzut(r, sc):
    a107 = ((D.XP - D.XW) * (D.YNP - D.YR) + (D.XE - D.XW) * (D.YR - D.YS)) / 1e6
    a106 = ((D.XE - D.PART_W[1]) * (D.YG_N - D.PART_S[1])) / 1e6
    for t, p, a in (('1.07 SYPIALNIA RODZICÓW', (16050, -16150), a107), ('1.06 GARDEROBA', (16620, -12380), a106)):
        r.tekst(t, p, 2.6, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
        r.tekst(f'{a:.2f} m² • P3 panel dąb • h 2,80'.replace('.', ','), (p[0], p[1] - 130), 1.8, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
    r.tekst('przejście / strefa szafy', (14860, -11700), 1.8, sc, 'MC', 'A-POMIESZCZENIE', rot=90, tlo=True)


def ergonomia_rzut(r, sc):
    W = r.wymiary
    W([D.XW + 600, D.XP], -12450, sc, 'x', j='mm')
    W([D.XW + 600, D.XW + 1160, D.XP], -11250, sc, 'x', j='mm')
    W([D.XW + 600, D.ZAWIAS_D107[0] - 44], -10600, sc, 'x', j='mm')
    W([D.XW + 350, D.XE - 40 - 2120], D.OS + 250, sc, 'x', j='mm')
    W([D.YR - 40, D.OS + 980], 15900, sc, 'y', j='mm')
    W([D.OS - 980, D.YS + 140], 15900, sc, 'y', j='mm')
    W([D.PART_S[1] + 600, D.YG_N - 600], 17300, sc, 'y', j='mm')
    # oś widzenia TV
    r.lam([(D.XE - 340, D.OS), (D.XW + 154, D.OS)], 'K-STREFA', linetype='OSIOWA', lineweight=13)
    for s in (1, -1):
        r.lam([(D.XE - 340, D.OS), (D.XW + 154, D.OS + s * 837)], 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    r.tekst('oś łóżka = oś TV  y −15,40 • oczy → ekran 3,48 m • kąt 27°', (15350, D.OS - 140), 1.8, sc, 'MC', 'K-STREFA', tlo=True)
    # droga nocna
    for p in ([(16700, -14000), (14900, -14000), (14900, -10500), (14900, -10150)], [(16700, -16750), (15200, -16750), (15200, -14200)]):
        r.lam(p, 'K-STREFA', linetype='KROPKOWA', lineweight=35, color=30)
    r.lam([(14840, -10260), (14900, -10150), (14960, -10260)], 'K-STREFA', lineweight=35, color=30)
    r.tekst('droga nocna: SM9 → SM5 (PIR08)', (15250, -11850), 1.8, sc, 'MC', 'K-STREFA', rot=90, kolor=30, tlo=True)


def wymiary_rzut(r, sc):
    W = r.wymiary
    W([D.XW, D.XW + 600, 14360, 15280, D.XP, D.PART_W[1], D.XE], -9330, sc, 'x', j='mm')
    W([D.XW, 14260, 16160, D.XE], -18130, sc, 'x', j='mm', strona=-1)
    W([D.XW, D.XW + 350, D.XE - 40 - 2120, D.XE - 40, D.XE], -18430, sc, 'x', j='mm', strona=-1)
    W([D.YNP, D.YNP - D.BLENDA_N, D.YR, D.YR - 18, D.OS, D.OS - 1200, D.K0, D.YS], 12980, sc, 'y', j='mm')
    W([D.YNP, D.YR, D.YS], 12680, sc, 'y', j='mm')
    W([D.YG_N, D.YG_N - 600, -11839, -12639, D.PART_S[1] + 600, D.PART_S[1], D.YR, D.YR - 40, D.OS + 1743, D.OS + 1243, D.OS + 980, D.OS - 980,
       D.OS - 1243, D.OS - 1743, D.YS], 18420, sc, 'y', j='mm')
    W([D.YG_N, D.PART_S[1], D.YR, D.YS], 18720, sc, 'y', j='mm')


# ====================================================================== PUNKTY (baza SSOT + propozycje z syp_dane.PUNKTY)
def punkty():
    zm = {p[0]: p for p in D.PUNKTY}
    out = []
    for k, a in pts.items():
        if a[0] not in ('1.06', '1.07') or k == 'CAM04' or k in zm:
            continue
        out.append(dict(id=k, typ=a[1], x=a[2], y=a[3], h=a[4], opis=str(a[8]), nowy=False))
    for p in D.PUNKTY:
        if p[2] == 'usunięty':
            continue
        t = {'kinkiet': 'Lk', 'LED': 'Ll', 'downlight': 'Ld', 'czujnik': 'K', 'gniazdo': 'G', 'łącznik': 'Kl', 'przepust': 'T', 'napęd': 'N'}[p[2]]
        out.append(dict(id=p[0], typ=t, x=p[3], y=p[4], h=p[5], opis=p[6], nowy=False))
    return out


def kierunek(x, y):
    if abs(x - D.XE) < 120:
        return 180
    if abs(x - (D.XW + 600)) < 5:
        return 0
    if x <= D.XW + 120:
        return 0
    if abs(y - D.YS) < 200:
        return 90
    if abs(y - D.YNP) < 150:
        return 270
    if abs(y - D.YG_N) < 60:
        return 270
    if abs(y - D.PART_S[1]) < 60:
        return 90
    if abs(y - (D.YR - 18)) < 5:
        return 270
    if abs(x - D.XP) < 40:
        return 180
    return 270


def symbol(r, p, sc):
    x, y, t, k, opis = p['x'], p['y'], p['typ'], p['id'], p['opis'].lower()
    a = kierunek(x, y)
    if t in ('Ld',) or (t == 'L' and 'natynkow' in opis):
        _sym_oprawa(r, x, y, sc)
    elif t == 'Lk' or (t == 'L' and 'kinkiet' in opis):
        _sym_oprawa(r, x, y, sc, night=True)
    elif t in ('L', 'Ll'):
        _sym_wypust24(r, x, y, sc)
    elif t == 'Kl' or k.startswith('KL'):
        _sym_lacznik(r, x, y, sc, klaw=2, angle_deg=a)
    elif t in ('K', 'H'):
        _sym_czujnik(r, x, y, sc, code='', layer='T-AUTOMATYKA')
    elif t == 'G' and k.startswith('GN'):
        _sym_gniazdo(r, x, y, sc, angle_deg=a)
    elif t == 'G':
        r.wielokat(box(x - 90, y - 50, x + 90, y + 50), 'E-GNIAZDO', lineweight=30)
    elif t == 'N' or k.startswith('N'):
        r.wielokat(box(x - 45, y - 45, x + 45, y + 45), 'E-STEROWANIE', lineweight=30)
        r.linia((x - 45, y - 45), (x + 45, y + 45), 'E-STEROWANIE', lineweight=18)
    elif k.startswith('KT'):
        _sym_czujnik(r, x, y, sc, code='', layer='T-SSWIN')
    else:
        r.wielokat(Polygon([(x, y + 45), (x + 45, y - 40), (x - 45, y - 40)]), 'T-LAN', lineweight=30)
    return a


def nakladka_rzut(r, sc):
    for p in punkty():
        a = symbol(r, p, sc)
        h = '' if p['h'] >= 2750 else f" h{p['h'] / 1000:.2f}".replace('.', ',')
        t = p['id'] + ('*' if p['nowy'] else '') + h
        kier = None
        if p['h'] < 2750:
            kier = [a - 30, a, a + 30, a - 60, a + 60]
        r.opis([t], (p['x'], p['y']), sc, h=1.8, promien=4.2, gr1=False, kier=kier, kolor=1 if p['nowy'] else None, maxr=22)


# ====================================================================== LEGENDA (osobna rzutnia)
LEG0 = (40000, 0)


def legenda(r, sc):
    x, y = LEG0
    poz = [('lampa natynkowa', lambda q: _sym_oprawa(r, q[0], q[1], sc)), ('kinkiet', lambda q: _sym_oprawa(r, q[0], q[1], sc, night=True)),
           ('wypust LED 24 V / 230 V', lambda q: _sym_wypust24(r, q[0], q[1], sc)), ('gniazdo 230 V', lambda q: _sym_gniazdo(r, q[0], q[1], sc, 0)),
           ('łącznik / stacja klawiszy', lambda q: _sym_lacznik(r, q[0], q[1], sc, 2, 0)), ('czujnik', lambda q: _sym_czujnik(r, q[0], q[1], sc, '', 'T-AUTOMATYKA'))]
    for i, (t, f) in enumerate(poz):
        q = (x + 150 + (i % 3) * 1600, y + 1380 - (i // 3) * 260)
        f(q)
        r.tekst(t, (q[0] + 170, q[1]), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)
    for i, (t, lt, w, kk) in enumerate((('zasięg otwarcia skrzydeł / wysuwu szuflad', 'KRESKOWA', 'K-STREFA', None),
                                         ('element nad płaszczyzną cięcia +1,10', 'KRESKOWA', 'A-NAD', None),
                                         ('ścianka wg PB zastąpiona zabudową (D1)', 'KRESKOWA', 'A-PODKLAD', 1),
                                         ('droga nocna (oświetlenie nocne)', 'KROPKOWA', 'K-STREFA', 30))):
        yy = y + 860 - i * 220
        e = r.linia((x + 40, yy), (x + 640, yy), w, linetype=lt, lineweight=25)
        if kk:
            e.dxf.color = kk
        r.tekst(t, (x + 760, yy), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)
    r.tekst('ID — komplet punktów wg zatwierdzonej bazy domu (D1–D5, P-229, P-231)', (x + 40, y - 20), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)
    r.tekst('h — wysokość osi punktu od ±0,00 [m]; punkty bez h — natynkowe pod stropem +2,80, kabel przez otwór Ø25', (x + 40, y - 220), 1.8, sc, 'ML', 'X-OPISY', rejestruj=False)


SCENARIUSZE = [
    ('Rano: jedna osoba przy otwartej szafie, druga idzie do garderoby', 'obok skrzydła 560 zostaje 650; drzwi kasetowe garderoby bez łuku otwierania', 'OK'),
    ('Dzień: drzwi D-1.07 otwarte, ktoś sięga do szafy przy wejściu', 'po D2 skrzydło drzwi 926 od frontu szafy; KL8 w blendzie po stronie klamki', 'OK po D2'),
    ('Wieczór: TV z łóżka, pół-siedząco (oczy ok. +0,95)', 'oś ekranu +1,25 — 0,30 nad oczami (ok. 5°), 3,48 m, kąt 27°; halo SM7 wokół zabudowy zmniejsza kontrast ekranu; okno O4 z boku — bez odbić', 'OK'),
    ('Noc: jedna osoba wstaje, druga śpi', 'oprawa pod szafką i LED w cokole (PIR08) 2700 K / 10 % w podłogę — bez olśnienia; droga 886 / 785 → 1210', 'OK'),
    ('Czytanie w łóżku', 'kinkiet h 1,15 z ruchomą głowicą — światło na książkę, nie na partnera; KL6 / KL7 h 0,70 w zasięgu ręki', 'OK'),
    ('Ścielenie łóżka, zmiana pościeli', 'dostęp z trzech stron: 886 / 785 / 1460', 'OK'),
    ('Sprzątanie', 'szafki nocne wiszą h +0,25 — robot przejeżdża; konsola na cokole cofniętym (robot omija, kurz nie wpada); pod łóżkiem prześwit ok. 0,10 — sprawdzić z robotem', 'UWAGA'),
    ('Ubieranie w garderobie przy wysuniętej szufladzie', 'przejście 1100 − 500 = 600 na stanie; lustro 600 × 1900 w przejściu', 'OK'),
    ('Zasłony wieczorem', 'napęd N4: scena Dobranoc z KL6 / KL7 / KL8 — bez podchodzenia do okna', 'OK'),
]

DECYZJE = [
    ('D1', 'Garderoba w zabudowie meblowej (jak wiatrołap 1.01/1.12) zamiast ścianek SW16 i SW15 przy garderobie',
     '4,74 m² (było 4,44), przejście 1100 (było 1008), drzwi kasetowe w kieszeni meblowej; wprowadzone do budynek.yaml (SW16 usunięta, SW15 skrócona, D-1.06 w ścianie meblowej); autor PB — do wiadomości (P-145)', 'PRZYJĘTA 19.12'),
    ('D2', 'Drzwi D-1.07 z zawiasami po stronie wsch.', 'otwarte skrzydło nie blokuje szafy; KL8 w stałej blendzie szafy po stronie klamki; wprowadzone do budynek.yaml (P-146)', 'PRZYJĘTA 19.12'),
    ('D3', 'Za łóżkiem dębowe lamele h 1,30 z LED zamiast litej płyty; ściana z boku gładka w kolorze ściany', 'jeden akcent drewna przy łóżku, spokojny narożnik; gładkie pola nad szafkami łatwo przetrzeć; bez filcu; gniazda, łączniki i kable kinkietów w okładzinie (P-239)', 'PRZYJĘTA 26.12'),
    ('D4', 'Ściana TV: płyta drewnopodobna w dekorze lameli zamiast zielonej, halo LED SM7, konsola F4 od zasłon do szafy, soundbar', 'jeden dekor drewna na obu ścianach; uchwyt TV ukryty, halo jako światło tła; TH02 ukryty od spodu płyty TV (P-239)', 'PRZYJĘTA 26.12'),
    ('D5', 'Kinkiety z ruchomą głowicą + gotowe oprawy pod szafkami z czujnikiem ruchu', 'LN02 i PNO02 zastąpione oprawami SM9N/S na stałym 230 V, bez boneIO (P-284)', 'PRZYJĘTA 26.12'),
]


# ====================================================================== ARKUSZ 1 — RZUT
def arkusz_rzut():
    sc = 20
    r = Rys('A1', 'F-1.06_1.07_01', '1.06 / 1.07 Sypialnia z przejściem i garderoba — rzut funkcjonalny',
            'Skala 1:20 • cięcie +1,10 • wymiary w mm • ściana TV i szafa w jednej linii • lamele za łóżkiem • garderoba w zabudowie meblowej (D1–D5 przyjęte)',
            'Architektura wnętrz', '1:20', m, stadium=STADIUM)
    r.rzutnia(22, 16, 316, 544, (15700, -13900), sc)
    r.rzutnia(344, 16, 238, 90, (LEG0[0] + 2380, LEG0[1] + 600), sc)
    r.polnoc(328, 548, 5.5)
    r.podzialka(30, 24, sc, 2)
    podklad(r, sc)
    meble_rzut(r, sc)
    ergonomia_rzut(r, sc)
    wymiary_rzut(r, sc)
    usuwane_rzut(r, sc)
    numery_rzut(r, sc)
    nazwy_rzut(r, sc)
    nakladka_rzut(r, sc)
    for t, p, d in (('A', (14700, -14700), (-1, 0)), ('B', (15100, -15900), (1, 0)), ('C', (15650, -16950), (0, -1)), ('D', (15100, -13900), (0, 1)),
                    ('E', (15200, -12620), (1, 0)), ('A1', (14600, -11450), (-1, 0)), ('F', (15800, -12600), (0, -1)), ('G', (15800, -11960), (0, 1))):
        _draw_view_marker(r, p[0], p[1], d[0], d[1], t, sc)
    legenda(r, sc)
    r.pt('LEGENDA NAKŁADKI I LINII', 344, 110, 2.5, gr=True)
    # ---------------- tabele (papier)
    xa, xb, h = 344, 588, 2.0
    y = r.tabela(xa, 562, [('Nr', 9), ('Element', 44), ('Wymiary [mm]', 45), ('Materiał, wyposażenie, uwagi', 140)], [list(z) for z in ZESTAWIENIE], h=h, pad=0.7,
                 tytul='ZESTAWIENIE ZABUDOWY I WYPOSAŻENIA (numery na rzucie i rozwinięciach)')
    erg = []
    for k, v, w, z in D.ERGONOMIA:
        lim = w.replace('≥', '').replace(' ', '')
        ok = (v >= float(lim)) if '–' not in lim else (float(lim.split('–')[0]) <= v <= float(lim.split('–')[1]))
        erg.append([k, f'{v:.0f}', w, 'OK' if ok else 'NIE'])
    y = r.tabela(xa, y - 5, [('Kryterium', 132), ('Projekt [mm]', 30), ('Wymóg [mm]', 46), ('Wynik', 30)], erg, h=h, pad=0.7, tytul='ERGONOMIA — WYMIARY')
    r.tabela(xa, y - 5, [('Scenariusz z ludźmi', 72), ('Jak działa w projekcie', 140), ('Wynik', 26)], [list(s) for s in SCENARIUSZE], h=h, pad=0.7,
             tytul='ERGONOMIA — SCENARIUSZE UŻYTKOWANIA')
    zm = [[p[0], f"{p[3] / 1000:.2f} / {p[4] / 1000:.2f} / {p[5] / 1000:.2f}".replace('.', ','), p[7]] for p in D.PUNKTY]
    y2 = r.tabela(xb, 562, [('ID', 16), ('x / y / h [m]', 40), ('Zmiana względem bazy rev2 (wprowadzone do SSOT, D1–D5, P-229, P-231)', 182)], zm, h=h, pad=0.55,
                  tytul='NAKŁADKA PUNKTÓW — ZMIANY WZGLĘDEM REV2 (ZATWIERDZONE)')
    r.tabela(xb, y2 - 5, [('Nr', 10), ('Decyzja', 62), ('Uzasadnienie, skutki', 140), ('Status', 26)], [list(d) for d in DECYZJE], h=h, pad=0.7,
             tytul='DECYZJE INWESTORA (D1–D5 PRZYJĘTE)')
    return r


# ====================================================================== ROZWINIĘCIA
SC2 = 25
M0 = (100000, 100000)


def pz(px, py):
    return (M0[0] + px * SC2, M0[1] + py * SC2)


WIDOKI = {  # os: płaszczyzna ⟂ do osi; w0 — położenie ściany; n — strona pokoju; u0, s — u = s * (wsp − u0); L — długość; gl — głębokość warstwy
    'A': dict(t='A — ściana zachodnia: konsola od zasłon do szafy, zabudowa TV dosunięta do szafy', os='x', w0=D.XW, n=1, u0=D.YS, s=1, L=D.YNP - D.YS, gl=1000, p=(50, 430)),
    'B': dict(t='B — ściana wschodnia: łóżko, lamele, szafki nocne, kinkiety', os='x', w0=D.XE, n=-1, u0=D.YR, s=-1, L=D.YR - D.YS, gl=2200, p=(395, 430)),
    'C': dict(t='C — ściana południowa: okno O4, karnisz, zasłony', os='y', w0=D.YS, n=1, u0=D.XE, s=-1, L=D.XE - D.XW, gl=900, p=(625, 430)),
    'D': dict(t='D — ściana północna sypialni', os='y', w0=D.YR, n=-1, u0=D.XW, s=1, L=D.XE - D.XW, gl=1000, p=(50, 245)),
    'E': dict(t='E — przejście, ściana wsch.: drzwi do garderoby, lustro', os='x', w0=D.XP, n=-1, u0=D.YNP, s=-1, L=D.YNP - D.YR, gl=900, p=(262, 245)),
    'A1': dict(t='A1 — szafa w przejściu, fronty zdjęte', os='x', w0=D.XW, n=1, u0=D.YR, s=1, L=D.YNP - D.YR, gl=700, p=(450, 245)),
    'F': dict(t='F — garderoba G01', os='y', w0=D.PART_S[1], n=1, u0=D.XE, s=-1, L=D.XE - D.PART_W[1], gl=650, p=(638, 245)),
    'G': dict(t='G — garderoba G02', os='y', w0=D.YG_N, n=-1, u0=D.PART_W[1], s=1, L=D.XE - D.PART_W[1], gl=650, p=(745, 245)),
}


def rzut_el(v, b):
    """(u0, u1, z0, z1, d0, d1) elementu w widoku v."""
    x0, y0, z0, x1, y1, z1 = b
    if v['os'] == 'x':
        d = sorted((v['n'] * (x0 - v['w0']), v['n'] * (x1 - v['w0'])))
        u = sorted((v['s'] * (y0 - v['u0']), v['s'] * (y1 - v['u0'])))
    else:
        d = sorted((v['n'] * (y0 - v['w0']), v['n'] * (y1 - v['w0'])))
        u = sorted((v['s'] * (x0 - v['u0']), v['s'] * (x1 - v['u0'])))
    return u[0], u[1], z0, z1, d[0], d[1]


def _przegrody(nm, v):
    E = [e for e in D.elementy() if e['id'].startswith(nm + '-p') and e['typ'] == 'przegroda']
    us = set()
    for e in E:
        u0, u1, *_ = rzut_el(v, e['b'])
        us.update((round(u0), round(u1)))
    return sorted(us)


def wymiary_widoku(k):
    v = WIDOKI[k]
    L = v['L']
    UD = {
        'A': [0, D.K0 - D.YS, D.OS - 1200 - D.YS, D.OS - 837 - D.YS, D.OS - D.YS, D.OS + 837 - D.YS, D.YR - 18 - D.YS, D.YR - D.YS]
             + [D.YR - D.YS + 560 * i for i in range(1, 7)] + [L],
        'B': [0, 40, D.YR - D.OS - 1743, D.YR - D.OS - 1243, D.YR - D.OS - 980, D.YR - D.OS + 980, D.YR - D.OS + 1243, D.YR - D.OS + 1743, L],
        'C': [0, 40, 440, D.XE - 16160, D.XE - 14260, L],
        'D': [0, 600, D.XP - D.XW, D.PART_W[1] - D.XW, D.XE - 40 - D.XW, L],
        'E': [0, D.YNP + 11119, D.YNP - D.DRZWI_G[1], D.YNP - D.DRZWI_G[0], D.YNP + 12650, D.YNP + 13250, L],
        'A1': [0, 1120, 2240, 3360, L],
        'F': [0, L] + _przegrody('G01', v),
        'G': [0, L] + _przegrody('G02', v),
    }[k]
    ZD = {
        'A': [0, 100, 480, 600, 768, 1732, 2300, 2650, H], 'B': [0, 250, 550, 650, 700, 1150, 1300, 2650, H], 'C': [0, 250, 550, 2300, 2650, H],
        'D': [0, 250, 550, 1300, H], 'E': [0, 250, 2100, 2150, H], 'A1': [0, 80, 600, 850, 1200, 2270, 2380, H],
        'F': [0, 80, 330, 574, 818, 1088, 1400, 1750, 2100, 2400, H], 'G': [0, 80, 330, 574, 818, 1088, 1400, 1750, 2100, 2400, H],
    }[k]
    return sorted(set(round(u) for u in UD if 0 <= u <= L)), ZD


def elementy_widoku(k):
    v = WIDOKI[k]
    E = D.elementy()
    if k == 'A1':
        E = [e for e in E if e['id'] in ('SZP', 'SZP-cok', 'SZP-bok', 'SM5a', 'SM10')] + D.szafa_wnetrze()
    elif k in ('F', 'G'):
        nm = 'G01' if k == 'F' else 'G02'
        E = [e for e in E if e['id'].startswith(nm + '-')]
    else:
        E = [e for e in E if not e['id'].startswith(('G01', 'G02')) and e['typ'] not in ('czujnik', 'obrys')]
        if k != 'E':
            E = [e for e in E if e['typ'] != 'drzwi']
    out = []
    for e in E:
        u0, u1, z0, z1, d0, d1 = rzut_el(v, e['b'])
        wch = d1 >= -1 or (k == 'E' and e['typ'] == 'drzwi')
        if not wch or d0 > v['gl'] or u1 <= 0 or u0 >= v['L']:
            continue
        pr = 0 if e['typ'] == 'dywan' or (k == 'A1' and e['id'] == 'SZP') else 1
        out.append((pr, d1, d0, e, (max(0, u0), min(v['L'], u1), z0, z1)))
    out.sort(key=lambda q: (q[0], q[1], -q[2]))
    return out


def sciana_widoku(r, k, o):
    v = WIDOKI[k]
    L = v['L']
    P = lambda u, z: (o[0] + u, o[1] + z)
    for g, mat in ((box(*P(-100, H), *P(L + 100, H + 220)), 'ZELBET'), (box(*P(-100, -120), *P(L + 100, 0)), 'PLYTA')):
        r.wypelnij(g, (236, 234, 230))
        r.kreskuj(g, mat, SC2)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=35)
    for g in (box(*P(-100, 0), *P(0, H)), box(*P(L, 0), *P(L + 100, H))):
        r.wypelnij(g, (236, 234, 230))
        r.kreskuj(g, 'MUR', SC2)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=35)
    r.wielokat(box(*P(0, 0), *P(L, H)), 'A-KONTUR', lineweight=25)
    if k == 'C':                                                   # okno O4
        u0, u1 = sorted((D.XE - 14260, D.XE - 16160))
        g = box(*P(u0, 0), *P(u1, 2300))
        r.wypelnij(g, (232, 241, 246))
        r.wielokat(g, 'A-STOLARKA', lineweight=35)
        r.wielokat(box(*P(u0 + 60, 60), *P(u1 - 60, 2240)), 'A-STOLARKA', lineweight=13)
        r.linia(P((u0 + u1) / 2, 0), P((u0 + u1) / 2, 2300), 'A-STOLARKA', lineweight=25)
        r.tekst('O4 HS 190/230 — skrzydło przesuwne wsch.', P((u0 + u1) / 2, 2200), 1.8, SC2, 'TC', 'A-STOLARKA', tlo=True)
    if k == 'D':                                                   # przejście (otwarte) między szafą a ZG-W
        g = box(*P(600, 0), *P(D.XP - D.XW, H))
        r.wypelnij(g, (250, 250, 250))
        r.tekst('przejście (otwarte)', P((600 + D.XP - D.XW) / 2, 1400), 1.8, SC2, 'MC', 'X-OPISY')
    if k == 'E':                                                   # mur SW15 przy łazience
        r.wypelnij(box(*P(0, 0), *P(D.YNP + 11119, H)), (243, 241, 237))
        r.tekst('SW15 — mur (łazienka 1.05)', P((D.YNP + 11119) / 2, 1900), 1.8, SC2, 'MC', 'X-OPISY', tlo=True)


def widok(r, k):
    v = WIDOKI[k]
    o = pz(*v['p'])
    L = v['L']
    P = lambda u, z: (o[0] + u, o[1] + z)
    sciana_widoku(r, k, o)
    for _, d1, d0, e, (u0, u1, z0, z1) in elementy_widoku(k):
        g = box(*P(u0, z0), *P(u1, z1))
        t = e['typ']
        if t == 'led':
            r.wypelnij(g, KOL['led'])
            r.linia(P(u0, (z0 + z1) / 2), P(u1, (z0 + z1) / 2), 'O-LED', lineweight=50, color=30)
            continue
        if t == 'zaslona':
            r.wypelnij(g, KOL['zaslona'])
            for uu in range(int(u0) + 60, int(u1), 90):
                r.linia(P(uu, z0 + 20), P(uu, z1 - 20), 'W-MEBLE', lineweight=9)
            r.wielokat(g, 'W-MEBLE', lineweight=18)
            continue
        if t == 'roslina':
            uc = (u0 + u1) / 2
            r.wypelnij(g, KOL['donica'])
            r.wielokat(g, 'W-MEBLE', lineweight=25)
            r.linia(P(uc, z1), P(uc, 1000), 'W-MEBLE', lineweight=25)
            for dx, z, rr in ((0, 1450, 330), (-160, 1250, 230), (170, 1650, 230), (40, 1850, 180)):
                c = okrag(P(uc + dx, z), rr, 18)
                r.wypelnij(c, (214, 226, 204))
                r.wielokat(c, 'W-MEBLE', lineweight=18)
            continue
        if t == 'drzwi' and k == 'E':
            r.wypelnij(g, KOL['dab'])
            r.wielokat(g, 'A-STOLARKA', lineweight=35)
            r.tekst('drzwi kasetowe 800 × 2100', P((u0 + u1) / 2, 1500), 1.8, SC2, 'MC', 'A-STOLARKA', tlo=True)
            r.tekst('skrzydło w kieszeni →', P((u0 + u1) / 2, 1400), 1.8, SC2, 'MC', 'A-STOLARKA', tlo=True)
            continue
        if t == 'kinkiet' and k == 'B':
            if e['id'].endswith('-g'):
                c = P((u0 + u1) / 2, (z0 + z1) / 2)
                r.wypelnij(okrag(c, 48, 20), KOL['mosiadz'])
                r.wielokat(okrag(c, 48, 20), 'O-OPRAWA', lineweight=35)
                for s in (-1, 1):
                    r.linia((c[0] + s * 40, c[1] - 40), (c[0] + s * 260, c[1] - 520), 'O-OPRAWA', linetype='KRESKOWA', lineweight=9)
                r.linia((c[0], c[1] + 60), (c[0], c[1] + 260), 'O-OPRAWA', linetype='KRESKOWA', lineweight=9)
            elif not e['id'].endswith(('-r', '-s')):
                r.wypelnij(g, KOL['czarny'])
                r.wielokat(g, 'O-OPRAWA', lineweight=25)
            continue
        if t == 'ubranie':
            r.wypelnij(g, KOL.get(e['mat'], (220, 220, 220)))
            r.wielokat(g, 'W-MEBLE', lineweight=9)
            continue
        r.wypelnij(g, kol(e))
        lw = 9 if t in ('frez', 'lamela') else 25 if t in ('front', 'polka', 'przegroda', 'szuflada') else 35
        w = e['warstwa'] if e['warstwa'] in ('O-OPRAWA', 'O-LED') else 'W-ZABUDOWA'
        r.wielokat(g, w, lineweight=lw)
        if t == 'front' and e['id'].startswith('SZP-F'):
            i = int(e['id'][-1]) - 1
            _drzwi_symbol(r, P, u0, u1, z0, z1, 'L' if i % 2 == 0 else 'R')
    if k == 'E':                                                   # kieszeń drzwi kasetowych (w ścianie meblowej) — na wierzchu
        ku0, ku1 = sorted((D.YNP - D.KIESZEN[0], D.YNP - D.KIESZEN[1]))
        r.wielokat(box(*P(ku0, 0), *P(ku1, 2100)), 'A-STOLARKA', linetype='KRESKOWA', lineweight=18)
        r.lam([P(ku0 - 500, 1050), P(ku0 + 400, 1050)], 'A-OTWIERANIE', lineweight=18)
        r.lam([P(ku0 + 310, 1000), P(ku0 + 400, 1050), P(ku0 + 310, 1100)], 'A-OTWIERANIE', lineweight=18)
    if k == 'E':                                                   # otwarte skrzydło D-1.07 (D2) przed ścianą
        r.wielokat(box(*P(0, 0), *P(810, 2080)), 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=18)
        r.tekst('skrzydło D-1.07 otwarte (D2)', P(405, 2180), 1.8, SC2, 'MC', 'A-OTWIERANIE', tlo=True)
    if k == 'A':                                                   # LED SM7 za zabudową TV (halo) — obwód przerywany
        u0, u1 = D.OS - 1170 - D.YS, D.YR - 48 - D.YS
        r.lam([P(u1, 630), P(u0, 630), P(u0, 2270), P(u1, 2270)], 'O-LED', linetype='KRESKOWA', lineweight=35, color=30)
        r.tekst('LED SM7 na tylnym obwodzie zabudowy (3 krawędzie) — halo', P((u0 + u1) / 2, 2190), 1.8, SC2, 'MC', 'O-LED', tlo=True)
        r.wielokat(box(*P(D.OS - 450 - D.YS, 1025), *P(D.OS + 450 - D.YS, 1475)), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=13)
    if k in ('A', 'B'):                                            # oś TV / łóżka
        uo = D.OS - D.YS if k == 'A' else D.YR - D.OS
        r.linia(P(uo, -60), P(uo, H - 60), 'X-OPISY', linetype='OSIOWA', lineweight=13)
        r.tekst('oś TV = oś łóżka' + (' • środek ekranu +1250' if k == 'A' else ''), P(uo + 40, 2560 if k == 'A' else 2000), 1.8, SC2, 'L', 'X-OPISY', tlo=True)
    for p in punkty():
        uv = _punkt_w_widoku(k, p)
        if uv is not None:
            _sym_elew(r, P(*uv), p)
    vis = {}
    for _, _, _, e, (u0, u1, z0, z1) in elementy_widoku(k):
        n = NR.get(e['id'])
        if not n or n in vis or n == 13 or (u1 - u0) < 150:
            continue
        vis[n] = P((u0 + u1) / 2, (z0 + z1) / 2 if z1 - z0 < 450 else z1 - 320)
    if k in ('F', 'G'):
        vis[17 if k == 'F' else 18] = P(L / 2, 2600)
    for n, q in vis.items():
        r.numer(str(n), q, SC2)
    us, zs = wymiary_widoku(k)
    r.wymiary([o[0] + u for u in us], o[1] - 330, SC2, 'x', odn=o[1], j='mm', strona=-1)
    r.wymiary([o[0], o[0] + L], o[1] - 620, SC2, 'x', odn=o[1], j='mm', strona=-1)
    r.wymiary([o[1] + z for z in zs], o[0] - 330, SC2, 'y', odn=o[0], j='mm')
    r.tekst(v['t'], (o[0], o[1] - 900), 3.0, SC2, 'L', 'X-OPISY', gr=True)
    r.tekst('skala 1:25', (o[0], o[1] - 1020), 1.8, SC2, 'TL', 'X-OPISY')


def _drzwi_symbol(r, P, u0, u1, z0, z1, zaw):
    zm = (z0 + z1) / 2
    if zaw == 'L':
        r.lam([P(u1, z0), P(u0, zm), P(u1, z1)], 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=9)
    else:
        r.lam([P(u0, z0), P(u1, zm), P(u0, z1)], 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=9)


def _punkt_w_widoku(k, p):
    x, y, h = p['x'], p['y'], p['h']
    if h >= 2700 and not p['id'].startswith(('SM4', 'N4')):
        return None
    v = WIDOKI[k]
    if k == 'A' and (x <= D.XW + 100 or abs(x - (D.XW + 600)) < 5) and D.YS <= y <= D.YNP and p['id'] != 'SM10':
        return y - D.YS, h
    if k == 'B' and x >= D.XE - 450 and D.YS <= y <= D.YR:
        return D.YR - y, h
    if k == 'C' and y <= D.YS + 200 and D.XW <= x <= D.XE:
        return D.XE - x, h
    if k == 'D' and abs(y - (D.YR - 18)) < 30 and x < D.XE:
        return x - D.XW, h
    if k == 'E' and abs(x - D.XP) < 40 and D.YR <= y <= D.YNP:
        return D.YNP - y, h
    if k == 'F' and abs(y - D.PART_S[1]) < 40:
        return D.XE - x, h
    if k == 'G' and abs(y - D.YG_N) < 120 and x > D.PART_W[1]:
        return x - D.PART_W[1], h
    return None


def _sym_elew(r, q, p):
    x, y = q
    t, k = p['typ'], p['id']
    if k.startswith('GN') or t == 'G':
        w = 220 if 'RTV' in p['opis'] or '3 ×' in p['opis'] else 150 if '2 ×' in p['opis'] else 81
        g = box(x - w / 2, y - 40, x + w / 2, y + 40)
        r.wypelnij(g, (255, 255, 255))
        r.wielokat(g, 'E-GNIAZDO', lineweight=25)
        for i in range(int(w // 75)):
            r.m.add_circle((x - w / 2 + 40 + i * 72, y), 22, dxfattribs={'layer': 'E-GNIAZDO', 'lineweight': 13})
    elif k.startswith('KL') or t == 'Kl':
        g = box(x - 40, y - 40, x + 40, y + 40)
        r.wypelnij(g, (255, 255, 255))
        r.wielokat(g, 'E-STEROWANIE', lineweight=25)
        r.linia((x, y - 30), (x, y + 30), 'E-STEROWANIE', lineweight=13)
    elif t in ('K', 'H') or k.startswith(('PNO', 'TH', 'TS', 'PIR', 'CZ')):
        r.wypelnij(okrag(q, 35, 16), (236, 248, 238))
        r.wielokat(okrag(q, 35, 16), 'T-AUTOMATYKA', lineweight=25)
    elif k.startswith('N'):
        r.wielokat(box(x - 45, y - 45, x + 45, y + 45), 'E-STEROWANIE', lineweight=25)
        r.linia((x - 45, y - 45), (x + 45, y + 45), 'E-STEROWANIE', lineweight=13)
    elif t == 'T':
        r.wielokat(okrag(q, 30, 12), 'T-LAN', lineweight=25)
    else:
        r.wielokat(Polygon([(x, y + 45), (x + 45, y), (x, y - 45), (x - 45, y)]), 'O-LED', lineweight=25)
    lab = k + ('*' if p['nowy'] else '')
    r.tekst(lab, (x + 70, y + 60), 1.8, SC2, 'BL', 'X-OPISY', kolor=1 if p['nowy'] else None, tlo=True, rejestruj=False)


# ====================================================================== DETALE 1:5
SC5 = 5
SC10 = 10
DET0 = (300000, 0)


def _pr(r, g, rgb, w='W-ZABUDOWA', lw=25, mat=None, sc=SC5):
    r.wypelnij(g, rgb)
    if mat:
        r.kreskuj(g, mat, sc)
    r.wielokat(g, w, lineweight=lw)


def _promienie(r, a, pts_):
    for q in pts_:
        r.linia(a, q, 'O-LED', linetype='KRESKOWA', lineweight=13, color=30)


def detal_S1(r, o):
    """Lamele za łóżkiem — górna krawędź z LED SM8 (przekrój pionowy)."""
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    _pr(r, B(-255, 1130, -15, 1440), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 50, 'MUR')
    _pr(r, B(-15, 1130, 0, 1440), (244, 242, 238), 'A-SCIANA-WYKONCZ', 18)
    r.wielokat(B(0, 1130, 12, 1280), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=13)
    _pr(r, B(12, 1130, 22, 1280), KOL['lam_tlo'])
    _pr(r, B(22, 1130, 40, 1280), KOL['dab'])
    _pr(r, B(0, 1280, 40, 1300), KOL['dab'], lw=35)
    _pr(r, B(5, 1288, 19, 1300), KOL['led'], 'O-LED', 25)
    _promienie(r, P(12, 1300), [P(1, 1440), P(14, 1440), P(40, 1430)])
    r.m.add_circle(P(6, 1200), 4, dxfattribs={'layer': 'O-LED', 'lineweight': 18})
    r.tekst('SZ17 silikat 24 + tynk', P(-90, 1280), 1.8, SC5, 'MC', 'X-OPISY', rot=90, tlo=True)
    r.odnosnik(P(12, 1294), P(60, 1380), 'profil LED 14 × 12, klosz mleczny, 2700 K, CRI ≥ 90 — SM8', SC5)
    r.odnosnik(P(20, 1289), P(60, 1335), 'wieniec 40 × 20 w dekorze F2 — góra +1,30, zamyka lamele', SC5)
    r.odnosnik(P(30, 1240), P(60, 1250), 'lamela 30 × 18 co 45, dekor F2, na ciemnej płycie 10', SC5)
    r.odnosnik(P(6, 1200), P(60, 1195), 'przewód 24 V między listwami 12 × 40', SC5)
    r.wymiary([P(0, 0)[0], P(22, 0)[0], P(40, 0)[0]], o[1] + 1105, SC5, 'x', odn=o[1] + 1130, j='mm', strona=-1)


def detal_S2(r, o):
    """Zabudowa TV i konsola stojąca (rev. 2) — przekrój pionowy w osi TV, 1:10: halo LED SM7, ukryty uchwyt TV, cokół z LED SM5c."""
    s = SC10
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    _pr(r, B(-60, -80, 460, 0), (240, 238, 234), 'A-SCIANA-PRZEKROJ', 35, 'PLYTA', sc=s)
    _pr(r, B(-195, 0, -15, 1150), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 50, 'MUR', sc=s)
    _pr(r, B(-15, 0, 0, 1150), (244, 242, 238), 'A-SCIANA-WYKONCZ', 18, sc=s)
    # konsola stojąca: cokół cofnięty 80, korpus, front, blat do ściany (przykrywa przestrzeń kablową 40)
    _pr(r, B(40, 6, 270, 100), KOL['cokol'], lw=25)
    _pr(r, B(40, 100, 331, 118), KOL['kaszmir'])
    _pr(r, B(40, 118, 58, 461), KOL['kaszmir'])
    _pr(r, B(331, 102, 350, 459), KOL['kaszmir'], lw=35)
    _pr(r, B(0, 461, 350, 480), KOL['kaszmir'], lw=35)
    _pr(r, B(275, 92, 290, 100), KOL['led'], 'O-LED', 25)
    _promienie(r, P(282, 92), [P(250, 0), P(300, 0), P(380, 0)])
    # zabudowa za TV: płyta dąb F2 gr. 19 na ramie 50, wycięcie 900 × 450 (z 1025…1475) na uchwyt + soundbar na blacie konsoli
    _pr(r, B(0, 720, 50, 1025), (180, 172, 160), 'W-ZABUDOWA', 18)
    _pr(r, B(50, 600, 69, 1025), KOL['dab'], lw=35)
    _pr(r, B(40, 626, 50, 632), KOL['led'], 'O-LED', 25)
    _promienie(r, P(40, 629), [P(0, 560), P(0, 520), P(30, 490)])
    # soundbar na konsoli (z +480…+545, x +140…+250)
    _pr(r, B(140, 480, 250, 545), KOL['czarny'], 'W-AGD', 30)
    # uchwyt TV przez wycięcie: płyta ścienna + dystans, TV z odstępem 35 od płyty zabudowy
    _pr(r, B(0, 1080, 25, 1150), (90, 90, 95), 'W-AGD', 25)
    _pr(r, B(25, 1100, 104, 1130), (120, 120, 125), 'W-AGD', 25)
    _pr(r, B(104, 768, 154, 1150), KOL['szklo_cz'], 'W-AGD', 35)
    r.lam([P(20, 1060), P(20, 650), P(20, 470)], 'O-LED', linetype='KRESKOWA', lineweight=13)
    r.tekst('SW18 nośna', P(-100, 560), 1.8, s, 'MC', 'X-OPISY', rot=90, tlo=True)
    for p_, q, t in (((60, 900), (520, 1120), 'zabudowa: płyta dąb F2 gr. 19 na ramie 50 × 40 (TH02 ukryty od spodu płn.)'),
                     ((45, 629), (520, 1040), 'LED SM7 w profilu kątowym na tylnym obwodzie — halo na ścianie'),
                     ((129, 1000), (520, 960), 'TV Sony 75″, tył 35 mm od zabudowy (Ambilight DIY)'),
                     ((60, 1115), (520, 880), 'uchwyt płaski VESA przez wycięcie 900 × 450 + dystans'),
                     ((20, 800), (520, 800), 'kable w przestrzeni 50 za zabudową → konsola'),
                     ((195, 512), (520, 640), 'soundbar 1150 × 110 × 65 na blacie konsoli (HDMI eARC → HD01)'),
                     ((200, 470), (520, 560), 'blat konsoli F4 do ściany — zakrywa kanał kablowy 40'),
                     ((340, 300), (520, 470), 'front F4 push-to-open, korpus 310'),
                     ((282, 96), (520, 160), 'LED SM5c we wnęce cokołu — konsola „lewituje”'),
                     ((150, 50), (520, 80), 'cokół 100 cofnięty 80, nóżki regulowane')):
        r.odnosnik(P(*p_), P(*q), t, s)
    r.wymiary([o[1] + z for z in (0, 100, 480, 600, 768, 1025)], o[0] - 240, s, 'y', odn=o[0] - 195, j='mm')
    r.wymiary([o[0] + x for x in (0, 40, 69, 104, 154, 270, 350)], o[1] + 540, s, 'x', odn=o[1] + 540, j='mm')


def detal_S3(r, o):
    """Cokół szafy w przejściu — LED nocny SM5a (przekrój pionowy)."""
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    _pr(r, B(-195, -60, 760, 0), (240, 238, 234), 'A-SCIANA-PRZEKROJ', 35, 'PLYTA')
    _pr(r, B(-195, 0, -15, 300), (236, 234, 230), 'A-SCIANA-PRZEKROJ', 50, 'MUR')
    _pr(r, B(-15, 0, 0, 300), (244, 242, 238), 'A-SCIANA-WYKONCZ', 18)
    _pr(r, B(0, 80, 582, 98), KOL['biel'])
    _pr(r, B(0, 98, 18, 300), KOL['biel'])
    _pr(r, B(582, 82, 600, 300), KOL['kaszmir'], lw=35)
    _pr(r, B(522, 6, 540, 78), KOL['cokol'])
    for x in (60, 470):
        r.wielokat(B(x, 0, x + 40, 80), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=13)
    _pr(r, B(546, 70, 566, 80), KOL['led'], 'O-LED', 25)
    _promienie(r, P(556, 70), [P(545, 0), P(600, 0), P(700, 0)])
    r.tekst('SW18', P(-60, 150), 1.8, SC5, 'MC', 'X-OPISY', rot=90, tlo=True)
    r.odnosnik(P(591, 200), P(650, 250), 'front F4 18, zawias 110° z hamulcem', SC5)
    r.odnosnik(P(300, 89), P(650, 210), 'wieniec dolny 18 (korpus biały)', SC5)
    r.odnosnik(P(556, 75), P(650, 165), 'LED SM5a 2700 K — światło w podłogę', SC5)
    r.odnosnik(P(531, 40), P(650, 120), 'cokół 18 cofnięty 60, nóżki regul.', SC5)
    r.odnosnik(P(300, -30), P(650, 60), 'P3 panel 10 + mata, jastrych', SC5)
    r.wymiary([o[0] + x for x in (0, 540, 600)], o[1] - 90, SC5, 'x', odn=o[1], j='mm', strona=-1)
    r.wymiary([o[1] + z for z in (0, 80, 98)], o[0] - 230, SC5, 'y', odn=o[0] - 195, j='mm')


def detale(r):
    for i, (f, t, (px, py, w, h), c) in enumerate((
            (detal_S1, 'S1 — lamele za łóżkiem: wieniec z LED SM8', (22, 18, 190, 92), (330, 1290)),
            (detal_S2, 'S2 — zabudowa TV i konsola stojąca: halo SM7, ukryty uchwyt, LED SM5c', (218, 18, 216, 112), (740, 540)),
            (detal_S3, 'S3 — cokół szafy w przejściu: LED nocny SM5a', (440, 18, 196, 76), (500, 120)))):
        o = (DET0[0] + i * 3000, DET0[1])
        f(r, o)
        sk = SC10 if f is detal_S2 else SC5
        r.rzutnia(px, py, w, h, (o[0] + c[0], o[1] + c[1]), sk)
        r.pt(t + f'   1:{sk}', px + 2, py + h + 2, 2.5, gr=True)


def arkusz_rozwiniecia():
    r = Rys('A1', 'F-1.06_1.07_02', '1.06 / 1.07 Sypialnia, przejście i garderoba — rozwinięcia ścian',
            'Skala 1:25 • wymiary w mm od ±0,00 • kierunki widoków A–G na rzucie F-1.06_1.07_01 • numery elementów wg zestawienia na rzucie',
            'Architektura wnętrz', '1:25', m, stadium=STADIUM)
    r.rzutnia(20, 10, 811, 574, pz(425.5, 297), SC2)
    for k in WIDOKI:
        widok(r, k)
    detale(r)
    mat = [
        ['F2 dąb (fornir / Woodec Turner Oak, mat)', 'zabudowa za TV PTV, lamele za łóżkiem BZ-E (ten sam dekor), ściana ZG-W od przejścia, drzwi D-1.06, szafki nocne'],
        ['F4 kaszmir supermat (MDF lakierowany, anti-finger)', 'szafa SZ-P z bokiem, konsola TV, szuflady szafek nocnych i garderoby'],
        ['Dąb jasny (płyta laminowana)', 'korpusy otwartych zabudów G01, G02'],
        ['Tynk NCS S 1502-Y50R, sufit biały', 'ściany, w tym gładka ZG-S z narożnikiem R150 (GK), za płytą TV i w przejściu, strop +2,80 bez sufitu podwieszanego'],
        ['P3 panel dąb AC5 10 mm', 'posadzka 1.06 i 1.07 bezprogowo, mata pod podłogówkę'],
        ['Tkaniny', 'łóżko Zoya 40266 (greige), zasłony len + blackout, dywan wełna'],
        ['Metal / RTV', 'kinkiety czarny mat / mosiądz szczotkowany; drążki w szafie SZ-P czarne; TV 75″ + soundbar czarny mat'],
    ]
    y = r.tabela(24, 196, [('Materiał (kierunek K1 Japandi)', 84), ('Gdzie', 146)], mat, h=2.0, pad=0.7, tytul='MATERIAŁY I WYKOŃCZENIA')
    sw = [
        ['SM1a–d', 'tuby natynkowe, wys. ok. 120 mm', 'dzień, sprzątanie'],
        ['SM2, SM3', 'kinkiety, ruchoma głowica + światło w górę', 'czytanie, wieczór'],
        ['SM4', 'LED w maskownicy karnisza, ściemniany', 'wieczór 30 %'],
        ['SM7', 'LED halo na obwodzie zabudowy TV, 2700 K, ściemniany', 'TV 20 %, wieczór 40 %'],
        ['SM8', 'LED w wieńcu lameli za łóżkiem', 'wieczór 40 %, TV 15 %'],
        ['SM5', 'LED nocny: cokoły szafy i konsoli (PIR08)', 'noc 10 %, 22:00–6:00'],
        ['SM9N/S', 'oprawy pod szafkami nocnymi, własny czujnik ruchu i światła', 'noc — wstawanie z łóżka'],
        ['SM10', 'szafa w przejściu: LED w drążkach i u góry, kontaktrony', 'automatycznie'],
        ['Ga1–Ga3', 'garderoba: LED pod półkami i lampy sufitowe, czujnik CZ2', 'automatycznie'],
    ]
    r.tabela(262, 196, [('Grupa', 28), ('Oświetlenie (koncepcja; obwody i reguła D2 — Bramka 3)', 122), ('Scena', 46)], sw, h=2.0, pad=0.7, tytul='OŚWIETLENIE I SCENY')
    uw = ('UWAGI WYKONAWCZE. 1. Wymiary łóżka (posiadane) i TV Sony 75″ oraz uchwytu VESA do potwierdzenia przed produkcją panelu TV. '
          '2. Panel TV, lamele i ściany meblowe na listwach — kable 24 V i 230 V w przestrzeni za okładziną, bez bruzd w murze nośnym SW18. '
          '3. Szafki nocne wiszące: kotwy chemiczne w SZ17 (nośność do potwierdzenia). Konsola stoi na nóżkach regulowanych; rama zabudowy TV i uchwyt TV kotwione do SW18. '
          '4. Ściany meblowe ZG-W i ZG-S: od posadzki do stropu, uszczelki akustyczne, ZG-S z wełną 24 mm. '
          '5. Podłogówka na całej posadzce, także pod zabudowami: nie wiercić w posadzce, zabudowy kotwić do ścian (CO-1.06, CO-1.07). '
          '6. Ściana TV symetryczna do osi TV i łóżka; moduł lameli 45 bez docinania przy bokach; pola osprzętu i klocki kinkietów kończą się na krawędziach lameli. Pomiar łóżka przed zamówieniem lameli.')
    r.pakapit(uw, 644, 196, 184, 2.0)
    return r


def zapisz(r, nazwa):
    f = OUT / f'{nazwa}.dxf'
    r.d.saveas(str(f))
    print('DXF', f)
    return f


if __name__ == '__main__':
    zapisz(arkusz_rzut(), 'F-1.06_1.07_01_Rzut')
    zapisz(arkusz_rozwiniecia(), 'F-1.06_1.07_02_Rozwiniecia')
