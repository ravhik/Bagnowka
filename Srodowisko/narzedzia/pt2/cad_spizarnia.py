# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Spiżarni 1.13 (wersja v3).

Układ v3 (zgodny 100% z uwagami inwestora i fotorealistycznym modelem P4):
  - ZERO szuflad — 100% proste, otwarte półki (regał zach. PW-1..3 + ciągła otwarta półka narożna L pod blatem PB-L + półki górne PE1/PN0),
  - Blat pod oknem O11 (104,5 × 50 cm, h +91 cm) połączony w L z blatem wschodnim (181 × 60 cm); NAPRZECIWKO OKNA O11 NIC NIE STOI,
  - ZERO martwych narożników: blat odsunięty 50,5 cm od regału PW-3 + otwarta półka narożna L w rogu NE bez słupka i przegród,
  - Mikrofalówka na prostej półce regału zachodniego PW-2 (+108 cm, gniazdo GN29 z tyłu),
  - Drzwi pivotowe KB-2 (1140 × 2200 mm, fuga wizualna 570 + 570 mm, oś zawiasu x=5639, y=-9592: 900 mm wew. / 240 mm zew.),
    spójny rytm ściany wysokiej kuchni KB: 450+450 | 570+570 | 600 (bez wąskiego paska 24 cm!), brak kolizji z KL25/HA1 na ZS-0.
"""
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import Polygon, box

from bagnowka.cad import Rys
from cad_pokoje import (
    _arc_pts,
    _draw_rzedna,
    _draw_view_marker,
    _sym_czujnik,
    _sym_gniazdo,
    _sym_lacznik,
    _sym_oprawa,
    _sym_wypust24,
    _sym_wywiew,
)
from model_pt2 import O, Y, m, pts

OUT_DXF = O / '_robocze' / 'dxf_pokoje'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def _mtekst(r, txt, pos, h, sc, al='MC', w='X-OPISY', gr=False, tlo=False, rot=0):
    lines = str(txt).split('\n')
    step = h * sc * 1.45
    y0 = pos[1] + (len(lines) - 1) * step / 2.0
    for i, ln in enumerate(lines):
        r.tekst(ln, (pos[0], y0 - i * step), h, sc, al, w, gr=gr, tlo=tlo, rot=rot)


def _pk_113():
    out = {}
    for pid, a in pts.items():
        if a[0] == '1.13' or pid in ('KL25', 'HA1'):
            out[pid] = {
                'id': pid, 'pom': a[0], 'typ': a[1],
                'x': a[2], 'y': a[3], 'z': a[4],
                'kanal': a[5], 'obwod': a[6], 'kod': a[7],
                'opis': a[8], 'rozdz': a[9], 'zr': a[10], 'uw': a[11],
            }
    return out


def _draw_pivot_door(r, pivot_xy, len_left, len_right, thickness=46, layer_leaf='A-STOLARKA', layer_arc='A-OTWIERANIE'):
    px, py = pivot_xy
    ht = thickness / 2.0
    r.wielokat(box(px - len_left, py - ht, px + len_right, py + ht), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
    r.wypelnij(box(px - ht, py - len_right, px + ht, py + len_left), (235, 228, 220), w='W-WYPELNIENIE')
    r.wielokat(box(px - ht, py - len_right, px + ht, py + len_left), layer_leaf, lineweight=30)
    r.lam(_arc_pts(px, py, len_left, 180, 90, 26), layer_arc, zam=False, lineweight=18)
    r.lam(_arc_pts(px, py, len_right, 0, -90, 16), layer_arc, zam=False, lineweight=18)
    r.wypelnij(Polygon(_arc_pts(px, py, 24, 0, 360, 16)), (40, 40, 40), w=layer_leaf)
    r.m.add_circle((px, py), 34, dxfattribs={'layer': layer_leaf, 'lineweight': 25})


def _draw_arch_bg_113(r, sc, detailed=True):
    reg = box(3380, -10350, 7050, -6620)
    walls_solid = [
        (box(3480, -7000, 4680, -6760), 'SILIKAT', 50),
        (box(5600, -7000, 6800, -6760), 'SILIKAT', 50),
        (box(3480, -9015, 3720, -7000), 'SILIKAT', 50),
        (box(6320, -8840, 6560, -7000), 'SILIKAT', 50),
        (box(3720, -8960, 4720, -8840), 'SILIKAT', 35),
        (box(5670, -8960, 6560, -8840), 'SILIKAT', 35),
    ]
    for g_raw, mat, lw in walls_solid:
        g = g_raw.intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=lw if detailed else 30)

    # Przesunięty pion S1 (Z-3)
    r.wypelnij(box(4385, -8825, 4700, -8695), (224, 224, 224), w='W-WYPELNIENIE')
    r.wielokat(box(4385, -8825, 4700, -8695), 'A-SCIANA-WYKONCZ', lineweight=25)
    if detailed:
        r.tekst('S1 (Z-3)', (4542, -8760), 1.35, sc, 'MC', 'X-OPISY')

    # Tynki wewnętrzne 1.13
    for p1, p2 in [
        ((3735, -8825), (3735, -7015)),
        ((3735, -7015), (4680, -7015)),
        ((5600, -7015), (6305, -7015)),
        ((6305, -7015), (6305, -8825)),
        ((3735, -8825), (4720, -8825)),
        ((5670, -8825), (6305, -8825)),
    ]:
        r.linia(p1, p2, 'A-SCIANA-WYKONCZ', lineweight=25 if detailed else 18)

    if detailed:
        for gx in (4335, 4935, 5535, 6135):
            r.linia((gx, -8820), (gx, -7020), 'A-POSADZKA', lineweight=9)
        for gy in (-8225, -7625):
            r.linia((3740, gy), (6300, gy), 'A-POSADZKA', lineweight=9)

    # Okno podawcze O11 (4680..5600, EI 30)
    r.wielokat(box(4680, -6920, 5600, -6840), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(4680, -7000, 4740, -6760), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(5540, -7000, 5600, -6760), 'A-STOLARKA', lineweight=25)
    r.linia((4740, -6880), (5540, -6880), 'A-STOLARKA', lineweight=13)
    if detailed:
        r.tekst('O11 92/110 (EI30, Z-5)', (5140, -6710), 1.65, sc, 'BC', 'A-STOLARKA', gr=True, tlo=True)

    # WYSOKA ZABUDOWA KUCHNI KB (3761..6480 = 2719 mm: KB-1 979 + KB-2 pivot 1140 [570+570] + KB-4 600) + ZS-0 (6480..6720)
    lw_z = 25 if detailed else 13
    w_z = 'W-ZABUDOWA' if detailed else 'A-PODKLAD'
    r.wypelnij(box(3761, -9615, 4740, -9015), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(3761, -9615, 4740, -9015), w_z, lineweight=lw_z)
    r.wielokat(box(3880, -9665, 4580, -9030), 'W-AGD' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)
    if detailed:
        _mtekst(r, 'KB-1 Lodówka\nHaier 70 (45+45)', (4230, -9320), 1.4, sc, 'MC', 'X-OPISY')

    r.wypelnij(box(5880, -9615, 6480, -9015), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(5880, -9615, 6480, -9015), w_z, lineweight=lw_z)
    if detailed:
        r.linia((5880, -9615), (6480, -9015), 'W-FRONTY', lineweight=9)
        r.linia((5880, -9015), (6480, -9615), 'W-FRONTY', lineweight=9)
        _mtekst(r, 'KB-4 Piekarnik\n600', (6180, -9310), 1.45, sc, 'MC', 'X-OPISY', tlo=True)

    r.wypelnij(box(6480, -9615, 6720, -8596), (235, 224, 210) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(6480, -9615, 6720, -8596), w_z, lineweight=lw_z)
    if detailed:
        r.tekst('ZS-0', (6600, -9150), 1.4, sc, 'MC', 'X-OPISY')

    # DRZWI PIVOTOWE KB-2 (szer. 1140 mm: x=4740..5880, OŚ PIVOTU x=5639, y=-9592: 899 wew. / 240 zew.)
    _draw_pivot_door(r, (5639, -9592), len_left=898, len_right=240, thickness=46)
    if detailed:
        r.odnosnik((5639, -9592), (5950, -9960), 'Oś zawiasu PIVOT x=5639 (900 wew. / 240 zew.)', sc, h=1.55, w='A-STOLARKA')

    # ZABUDOWA SPIŻARNI 1.13 V3 — PROSTE PÓŁKI BEZ SZUFLAD + BLAT L POD OKNEM O11 Z OTWARTYM NAROŻNIKIEM NE!
    # 1. Regał zachodni PW (3 równe otwarte regały 60+60+60: x=3740..4155 gł. 415 mm, y=-8815..-7020)
    for j, (ya, yb, lbl) in enumerate([
        (-8815, -8217, 'PW-1\nPÓŁKI'),
        (-8217, -7618, 'PW-2\nMIKROFALA'),
        (-7618, -7020, 'PW-3\nPÓŁKI'),
    ]):
        bx = box(3740, ya, 4155, yb)
        r.wypelnij(bx, (240, 244, 238) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
        r.wielokat(bx, w_z, lineweight=lw_z)
        if detailed:
            if j == 1:
                r.wielokat(box(3755, ya + 55, 4135, yb - 55), 'W-AGD', lineweight=20)
                _mtekst(r, 'MIKROFALA\nna półce +108', (3945, (ya + yb) / 2), 1.2, sc, 'MC', 'W-AGD', gr=True)
            else:
                _mtekst(r, lbl, (3945, (ya + yb) / 2), 1.25, sc, 'MC', 'X-OPISY')

    # 2. BLAT L (B-P): pod oknem O11 (x=4660..6305, gł. 500 mm, y=-7515..-7015) + ściana wschodnia (x=5705..6305, gł. 600 mm, y=-8825..-7015)
    blat_poly = Polygon([(4660, -7015), (6305, -7015), (6305, -8825), (5705, -8825), (5705, -7515), (4660, -7515)])
    r.wypelnij(blat_poly, (244, 240, 234) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
    r.wielokat(blat_poly, w_z, lineweight=lw_z)

    if detailed:
        # Pod blatem: przegroda przy chłodziarce (y=-8215) + przerywany obrys otwartej półki narożnej L (bez słupka w narożniku NE!)
        r.linia((5705, -8215), (6305, -8215), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=18)
        # Półki wiszące PE1 (gł. 300: x=6005..6305) i półka nad oknem PN0 (gł. 260: y=-7275..-7015, x=4660..6005)
        r.linia((6005, -8825), (6005, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        r.linia((4660, -7275), (6005, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        # 3 skrzynki pod blatem pod oknem (przerywane — pod blatem)
        for sx0, sx1 in ((4710, 5020), (5050, 5360), (5390, 5700)):
            r.wielokat(box(sx0, -7470, sx1, -7070), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        # Małe AGD na blacie wschodnim (wszystkie na prawo od okna O11!)
        for ax0, ay0, ax1, ay1, nm, dy in [
            (5820, -7435, 6190, -7145, 'AIRFRYER', -75),
            (6030, -7810, 6210, -7630, 'BLENDER', 0),
            (6050, -8265, 6220, -7975, 'OPIEKACZ', 0),
            (5905, -8675, 6275, -8445, 'ROBOT\n(pod: CHŁODZ.)', 0),
        ]:
            r.wielokat(box(ax0, ay0, ax1, ay1), 'W-AGD', lineweight=18)
            _mtekst(r, nm, ((ax0 + ax1) / 2, (ay0 + ay1) / 2 + dy), 1.15, sc, 'MC', 'W-AGD', gr=True)
        # Opis wolnego blatu przed oknem + otwartego podejścia do PW-3
        _mtekst(r, 'WOLNY BLAT PRZED OKNEM O11\n(pod spodem: półka + 3 skrzynki)', (5240, -7165), 1.2, sc, 'MC', 'X-OPISY', tlo=True)
        r.wielokat(box(4165, -7515, 4650, -7025), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        _mtekst(r, '50,5 cm\ndostęp\ndo PW-3', (4408, -7270), 1.15, sc, 'MC', 'K-STREFA', tlo=True)


def _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True):
    pk = _pk_113()
    went = Y['wentylacja']

    if mode == 'elektryka':
        r.linia((4945, -8825), (4945, -7015), 'A-OSIE', lineweight=9)
        r.linia((6040, -8800), (6040, -7040), 'O-LED', linetype='KRESKOWA', lineweight=35)  # Sp2a
        r.linia((4680, -7240), (5980, -7240), 'O-LED', linetype='KRESKOWA', lineweight=35)  # Sp2b

    p = pk['Sp1']
    _sym_oprawa(r, p['x'], p['y'], sc)
    r.tekst('Sp1' if mode == 'funkcja' else 'Sp1 LED (RA-Q02)', (p['x'] + 85, p['y']), 1.55, sc, 'ML', 'O-OPRAWA', gr=True, tlo=True)

    p = pk['CZ4']
    _sym_czujnik(r, p['x'], p['y'], sc, code='CZ', layer='T-AUTOMATYKA')
    r.tekst('CZ4' if mode == 'funkcja' else 'CZ4 (PIR/HF 24V)', (p['x'] + 85, p['y']), 1.5, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    p = pk['DET03']
    _sym_czujnik(r, p['x'], p['y'], sc, code='DT', layer='T-SSWIN')
    r.tekst('DET03' if mode == 'funkcja' else 'DET03 (ciepło Z30)', (p['x'] - 85, p['y'] - 240), 1.45, sc, 'MR', 'T-SSWIN', gr=True, tlo=True)

    p = pk['GN29']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=0)
    r.odnosnik((p['x'] + 80, p['y']), (4320, -7918), 'GN29 h+1200 (Q27)' if mode == 'elektryka' else 'GN29 h120', sc, h=1.4, w='E-GNIAZDO')

    p = pk['GN28']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5540, -7640), 'GN28 h+1100 (Q26)' if mode == 'elektryka' else 'GN28 h110', sc, h=1.4, w='E-GNIAZDO')

    p = pk['GN83']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5660, -8360), 'GN83 h+1100 (Q26)' if mode == 'elektryka' else 'GN83 h110', sc, h=1.4, w='E-GNIAZDO')

    p = pk['GN27']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5540, -8040), 'GN27 h+460 (Q08)' if mode == 'elektryka' else 'GN27 h46', sc, h=1.4, w='E-GNIAZDO')

    p = pk['KL-Sp']
    _sym_lacznik(r, p['x'], p['y'], sc, klaw=1, angle_deg=90)
    r.tekst('KL-Sp h+1100' if mode == 'elektryka' else 'KL-Sp', (p['x'] - 60, p['y'] + 115), 1.45, sc, 'BR', 'E-STEROWANIE', gr=True, tlo=True)

    _sym_lacznik(r, 6570, -9615, sc, klaw=2, angle_deg=270)
    _sym_czujnik(r, 6650, -9655, sc, code='HA', layer='T-AUTOMATYKA')
    r.tekst('KL25 + HA1 (ZS-0, bez kolizji z pivotem!)', (6600, -9840), 1.4, sc, 'TC', 'E-STEROWANIE', gr=True, tlo=True)

    if mode == 'elektryka':
        _sym_wypust24(r, 6040, -7920, sc)
        r.tekst('Sp2a LED', (6040, -7780), 1.35, sc, 'BC', 'O-LED', gr=True, tlo=True)
        _sym_wypust24(r, 5330, -7240, sc)
        r.tekst('Sp2b LED (nad O11)', (5330, -7140), 1.3, sc, 'BC', 'O-LED', gr=True, tlo=True)

    if include_vent:
        wx, wy = went['W-1.13']['xy']  # (5950, -7320)
        _sym_wywiew(r, wx, wy, sc)
        r.tekst('W-1.13 (50 m³/h)' if mode == 'elektryka' else 'W-1.13', (wx - 90, wy - 190), 1.4, sc, 'TR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY 1:20 (V3)
def build_rzut_113():
    sc = 20
    r = Rys(
        'A2',
        'F-1.13_01',
        '1.13 Spiżarnia — Rzut wykonawczy (v3: proste półki, blat pod oknem, drzwi pivot)',
        'Skala 1:20 • cięcie +1,10 m • ZERO szuflad • ZERO martwych narożników • blat L pod oknem O11 (pusty przed oknem) • mikrofalówka na PW-2 • spójne fronty KB',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='KONCEPCJA WYKONAWCZA V3 — DO AKCEPTACJI INWESTORA',
    )
    r.rzutnia(22, 16, 326, 382, (5200, -8300), sc)
    r.polnoc(336, 386, 5.5)
    r.podzialka(28, 12, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=True)
    _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True)

    r.tekst('1.13 SPIŻARNIA', (4945, -7720), 2.1, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('5,02 m² • P1 gres • BEZ CO', (4945, -7860), 1.5, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)

    for nr, px, py in [
        ('01', 3945, -8690),  # PW-1
        ('02', 3945, -7700),  # PW-2 mikrofalówka
        ('03', 3945, -7140),  # PW-3
        ('04', 5180, -7420),  # B-P pod oknem + skrzynki
        ('05', 5800, -7880),  # PB-L otwarte półki narożne L
        ('06', 5800, -8620),  # Chłodziarka + robot
        ('07', 5639, -9180),  # Drzwi pivot KB-2
    ]:
        r.numer(nr, (px, py), sc, r=2.1, h=1.75)

    _draw_view_marker(r, 5260, -8120, 1, 0, 'A', sc)
    _draw_view_marker(r, 4620, -8120, -1, 0, 'B', sc)
    _draw_view_marker(r, 4945, -7640, 0, 1, 'C', sc)
    _draw_view_marker(r, 5140, -10120, 0, 1, 'D', sc)

    W = r.wymiary
    W([3735, 4155, 4660, 5600, 5705, 6305], -6380, sc, 'x', -6760, 'mm', strona=1)
    W([3735, 6305], -6160, sc, 'x', -6760, 'mm', strona=1)
    W([-9615, -8960, -8825, -8217, -7618, -7515, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)
    W([-8825, -7015], 2980, sc, 'y', 3480, 'mm', strona=1)
    W([3761, 4740, 5639, 5880, 6480, 6720], -10280, sc, 'x', -9615, 'mm', strona=-1)
    W([4155, 5705], -8040, sc, 'x', -8080, 'mm', strona=1)  # przejście 1550 mm
    W([4740, 5616], -8620, sc, 'x', -8700, 'mm', strona=1)  # światło drzwi 876 mm

    tab_store = [
        ('01', 'PW-1 (60×41,5)', '6 prostych otwartych półek (ZERO szuflad): dół zgrzewki wody/napoje; środek słoiki, puszki, makarony, kasze, mąka, płatki; góra kosze z papierem.'),
        ('02', 'PW-2 (60×41,5)', 'Proste półki + MIKROFALÓWKA na półce +108 cm (wnęka 40 cm, GN29 z tyłu); dół karma psa 25 l, słoiki; góra kawa, herbata, wypieki.'),
        ('03', 'PW-3 (60×41,5)', '6 prostych otwartych półek z pełnym dostępem od podłogi (50,5 cm luzu od blatu pod oknem!): segregacja szkło/papier, duże garnki, chemia, pieczywo.'),
        ('04', 'Blat PN pod O11', 'Blat B1 104,5×50 cm (+91 cm) — NAPRZECIWKO OKNA NIC NIE STOI (przeładunek zakupów z garażu). Pod spodem otwarta półka (kosze) + 3 skrzynki na warzywa.'),
        ('05', 'Blat PE + róg NE', 'Blat roboczy 181×60 cm na AGD (AirFryer pod W-1.13, blender, opiekacz, robot). Pod blatem ciągła otwarta półka narożna L bez słupka i przegród (pełny dostęp!).'),
        ('06', 'Chłodziarka PE', 'Chłodziarka podblatowa 55×58×85 przy wejściu wsch. (GN27 za otwartą półką obok, dostęp bez odsuwania); wyżej 3 dębowe półki PE1 z LED Sp2a.'),
        ('07', 'Drzwi pivot KB-2', 'Skrzydło 1140×2200 (podział wizualny 570+570 spójny z 600 piekarnika i 450+450 lodówki); oś pivot x=5639 (900 wew. / 240 zew.); brak kolizji z KL25/HA1.'),
    ]
    y_t = r.tabela(
        356, 396,
        [('Poz', 10), ('Strefa / Moduł', 36), ('Co dokładnie jest przechowywane i jak działa ergonomia (v3)', 182)],
        tab_store, h=1.72, pad=0.62, tytul='PLAN PRZECHOWYWANIA I UKŁAD FUNKCJONALNY SPIŻARNI 1.13 (V3)'
    )

    tab_erg = [
        ('Wolne przejście środkowe między PW a blatem PE', '1550 mm', '≥ 1000 mm', 'OK'),
        ('Wolne podejście do skrajnego regału PW-3 (brak rogu NW)', '505 mm', '≥ 450 mm', 'OK'),
        ('Martwe / zablokowane narożniki pod blatem (NW i NE)', '0 szt. (otwarty L)', '0 szt.', 'OK'),
        ('Szuflady w spiżarni (wymaganie: tylko proste półki)', '0 szt.', '0 szt.', 'OK'),
        ('Światło przejścia drzwi pivotowych KB-2 (po Z-1)', '860 mm', '≥ 750 mm', 'OK'),
        ('Odległość ogona drzwi pivotowych od KL25/HA1 (ZS-0)', '720 mm', '≥ 100 mm', 'OK'),
    ]
    y_t = r.tabela(
        356, y_t - 4,
        [('Kryterium ergonomii i koordynacji', 112), ('Projekt v3', 42), ('Wymagane', 44), ('Ocena', 30)],
        tab_erg, h=1.72, pad=0.58, tytul='KONTROLA ERGONOMII, KINEMATYKI DRZWI PIVOTOWYCH I KOLIZJI'
    )

    uw = (
        'UWAGI WYKONAWCZE V3: 1. W całej spiżarni wyłącznie proste, otwarte półki (zero szuflad). '
        '2. Ciągły blat L obejmuje wolny blat przeładunkowy pod oknem O11 (104,5×50 cm) i strefę AGD na wschodzie (181×60 cm); w rogu NE otwarta półka narożna PB-L bez słupka! '
        '3. Osobne arkusze branżowe: IE-1.13 (Elektryka/SH), IS-1.13 (Sanitarne/Wentylacja); rozwinięcia A–D na arkuszu F-1.13_02.'
    )
    r.pakapit(uw, 356, y_t - 4, 228, 1.75)

    out_path = OUT_DXF / 'F-1.13_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: ROZWINIĘCIA ŚCIAN A, B, C, D (1:20)
def build_rozwiniecia_113():
    sc = 20
    r = Rys(
        'A2',
        'F-1.13_02',
        '1.13 Spiżarnia — Rozwinięcia ścian (Widoki A, B, C) + Elewacja zabudowy kuchni KB (Widok D)',
        'Skala 1:20 • wymiary od ±0,00 • proste otwarte półki bez szuflad • blat pod oknem O11 • mikrofalówka w PW-2 • spójne fronty KB 45+45 | 57+57 | 60',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='KONCEPCJA WYKONAWCZA V3 — DO AKCEPTACJI INWESTORA',
    )
    r.rzutnia(18, 140, 556, 248, (4960, 1380), sc)
    r.podzialka(28, 130, sc, 2)

    r.linia((-80, 0), (10160, 0), 'A-KONTUR', lineweight=35)
    r.linia((-80, 910), (10160, 910), 'A-OSIE', lineweight=9)
    r.linia((-80, 2200), (10160, 2200), 'A-OSIE', lineweight=9)

    # -------------------- WIDOK A: ŚCIANA WSCHODNIA PE (1810 × 2800: N=lewo → S=prawo) --------------------
    oxA = 0
    r.wielokat(box(oxA, 0, oxA + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxA, 890, oxA + 1810, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 890, oxA + 1810, 910), 'W-ZABUDOWA', lineweight=30)
    # Otwarta półka narożna PB-L pod blatem (x=0..1200, BEZ słupka w rogu NE!) + przegroda przy chłodziarce (1200..1218) + chłodziarka (1225..1775)
    r.wypelnij(box(oxA, 450, oxA + 1200, 468), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 450, oxA + 1200, 468), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxA + 1200, 0, oxA + 1218, 890), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'OTWARTA PÓŁKA NAROŻNA L (PB-L)\n(zero słupka w rogu NE — kosze, garnki)', (oxA + 600, 680), 1.25, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Otwarta podłoga pod półką\n(duże garnki, kosze, formy)', (oxA + 600, 220), 1.2, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxA + 1235, 0, oxA + 1785, 850), (226, 228, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + 1235, 0, oxA + 1785, 850), 'W-AGD', lineweight=25)
    _mtekst(r, 'CHŁODZIARKA\n55×85', (oxA + 1510, 430), 1.35, sc, 'MC', 'W-AGD', gr=True)
    # Małe AGD na blacie
    for x0, x1, h_a, nm in ((120, 430, 320, 'AirFryer'), (610, 790, 400, 'Blender'), (960, 1250, 200, 'Opiekacz'), (1420, 1660, 360, 'Robot')):
        r.wypelnij(box(oxA + x0, 910, oxA + x1, 910 + h_a), (222, 224, 228), w='W-WYPELNIENIE')
        r.wielokat(box(oxA + x0, 910, oxA + x1, 910 + h_a), 'W-AGD', lineweight=20)
        r.tekst(nm, (oxA + (x0 + x1) / 2, 910 + h_a / 2), 1.2, sc, 'MC', 'W-AGD')
    for zp in (1560, 1900, 2240):
        r.wypelnij(box(oxA, zp, oxA + 1810, zp + 18), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxA, zp, oxA + 1810, zp + 18), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxA + 20, 1552), (oxA + 1790, 1552), 'O-LED', linetype='KRESKOWA', lineweight=35)
    r.tekst('LED Sp2a', (oxA + 905, 1480), 1.35, sc, 'MC', 'O-LED', gr=True)
    for gx, gy, lb in ((470, 1100, 'GN28'), (1300, 1100, 'GN83'), (1100, 460, 'GN27')):
        r.wielokat(box(oxA + gx - 42, gy - 32, oxA + gx + 42, gy + 32), 'E-GNIAZDO', lineweight=25)
        r.tekst(lb, (oxA + gx, gy + 75), 1.3, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    r.wymiary([oxA, oxA + 500, oxA + 1200, oxA + 1810], -240, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 450, 890, 910, 1100, 1560, 1900, 2240, 2800], -200, sc, 'y', 0, 'mm', strona=1)
    _draw_rzedna(r, -330, 0, 0.0, sc, side=-1)
    _draw_rzedna(r, -330, 2800, 2.80, sc, side=-1)
    r.tekst('WIDOK A — ŚCIANA WSCH. PE (AGD + OTWARTA PÓŁKA L)', (oxA + 905, 3020), 1.85, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK B: ŚCIANA ZACHODNIA PW (1810 × 2800 — PROSTE PÓŁKI, ZERO SZUFLAD!) --------------------
    oxB = 2230
    r.wielokat(box(oxB, 0, oxB + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxB, 0, oxB + 1795, 2480), (246, 244, 240), w='W-WYPELNIENIE')
    for j in range(3):
        x0, x1 = oxB + j * 598, oxB + (j + 1) * 598
        r.wielokat(box(x0, 0, x1, 2480), 'W-ZABUDOWA', lineweight=25)
        polki = [380, 730, 1060, 1480, 1810, 2140] if j == 1 else [380, 730, 1080, 1430, 1780, 2130]
        for zp in polki:
            r.wypelnij(box(x0 + 18, zp, x1 - 18, zp + 18), (235, 232, 226), w='W-WYPELNIENIE')
            r.wielokat(box(x0 + 18, zp, x1 - 18, zp + 18), 'W-ZABUDOWA', lineweight=18)
    _mtekst(r, 'Woda / napoje', (oxB + 299, 190), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Słoiki / puszki', (oxB + 299, 555), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Makarony, kasze,\nmąka, płatki', (oxB + 299, 1260), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Kosze: papier', (oxB + 299, 2310), 1.15, sc, 'MC', 'X-OPISY')

    _mtekst(r, 'Karma psa 25 l', (oxB + 897, 190), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Słoiki / zapasy', (oxB + 897, 555), 1.15, sc, 'MC', 'X-OPISY')
    # Mikrofalówka na prostej półce PW-2 (+1078 mm)
    r.wypelnij(box(oxB + 652, 1078, oxB + 1142, 1368), (218, 220, 224), w='W-WYPELNIENIE')
    r.wielokat(box(oxB + 652, 1078, oxB + 1142, 1368), 'W-AGD', lineweight=28)
    _mtekst(r, 'MIKROFALÓWKA\n(na półce +108)\nGN29 z tyłu', (oxB + 897, 1225), 1.2, sc, 'MC', 'W-AGD', gr=True)
    _mtekst(r, 'Kawa, herbata,\nwypieki, kosze', (oxB + 897, 1970), 1.15, sc, 'MC', 'X-OPISY')

    _mtekst(r, 'Segregacja:\nszkło + papier', (oxB + 1495, 190), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Duże garnki,\nbrytfanny', (oxB + 1495, 555), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Chemia, pieczywo,\nręczniki pap.', (oxB + 1495, 1260), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Kosze sezonowe', (oxB + 1495, 2310), 1.15, sc, 'MC', 'X-OPISY')

    r.wymiary([oxB, oxB + 598, oxB + 1197, oxB + 1795], -240, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 380, 730, 1078, 1480, 2480, 2800], oxB - 180, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANA ZACH. PW (PROSTE PÓŁKI + MIKROFALA)', (oxB + 905, 3020), 1.85, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK C: ŚCIANA PÓŁNOCNA Z OKNEM O11 I BLATEM POD OKNEM (2570 × 2800) --------------------
    oxC = 4420
    r.wielokat(box(oxC, 0, oxC + 2570, 2800), 'A-KONTUR', lineweight=30)
    # Bok regału PW-3 z lewej (0..420)
    r.wypelnij(box(oxC, 0, oxC + 420, 2480), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 0, oxC + 420, 2480), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'PW-3\n415', (oxC + 210, 1300), 1.3, sc, 'MC', 'X-OPISY')
    # Wolna przerwa 505 mm (420..925) dająca 100% dostęp do PW-3!
    r.wielokat(box(oxC + 425, 0, oxC + 920, 910), 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    _mtekst(r, '50,5 cm\nDOSTĘP\nDO PW-3', (oxC + 672, 460), 1.2, sc, 'MC', 'K-STREFA', tlo=True)
    # Blat L pod oknem O11 (925..2570, h +890..+910) + lewy bok nośny (925..943) + otwarta półka PB-L (450..468)
    r.wypelnij(box(oxC + 925, 890, oxC + 2570, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 925, 890, oxC + 2570, 910), 'W-ZABUDOWA', lineweight=30)
    r.wielokat(box(oxC + 925, 0, oxC + 943, 890), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxC + 943, 450, oxC + 2570, 468), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 943, 450, oxC + 2570, 468), 'W-ZABUDOWA', lineweight=25)
    # 3 skrzynki na warzywa pod oknem (na podłodze 20..320) + kosze na półce (468..710)
    for sx0, sx1 in ((975, 1285), (1315, 1625), (1655, 1965)):
        r.wypelnij(box(oxC + sx0, 20, oxC + sx1, 320), (234, 218, 196), w='W-WYPELNIENIE')
        r.wielokat(box(oxC + sx0, 20, oxC + sx1, 320), 'W-ZABUDOWA', lineweight=20)
        r.tekst('Warzywa', (oxC + (sx0 + sx1) / 2, 170), 1.05, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Otwarta półka PB-L: kosze (ZERO słupka w rogu NE!)', (oxC + 1750, 680), 1.2, sc, 'MC', 'X-OPISY')
    # Okno O11 (945..1865, z=910..2010) — PUSTY BLAT PRZED OKNEM!
    r.wypelnij(box(oxC + 945, 910, oxC + 1865, 2010), (232, 244, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 945, 910, oxC + 1865, 2010), 'A-STOLARKA', lineweight=30)
    r.wielokat(box(oxC + 1005, 970, oxC + 1805, 1950), 'A-STOLARKA', lineweight=18)
    _mtekst(r, 'OKNO O11 (EI 30)\nPUSTY BLAT PRZED OKNEM!', (oxC + 1405, 1480), 1.3, sc, 'MC', 'A-STOLARKA', gr=True, tlo=True)
    # AirFryer po prawej od okna (x_lok=2085..2455) + półki górne PE1 (2270..2570) + półka nad oknem PN0 (925..2270, z=2060)
    r.wypelnij(box(oxC + 2085, 910, oxC + 2455, 1230), (220, 222, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 2085, 910, oxC + 2455, 1230), 'W-AGD', lineweight=22)
    r.tekst('AirFryer', (oxC + 2270, 1070), 1.15, sc, 'MC', 'W-AGD')
    r.wypelnij(box(oxC + 925, 2060, oxC + 2270, 2078), (228, 208, 184), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 925, 2060, oxC + 2270, 2078), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxC + 945, 2045), (oxC + 2250, 2045), 'O-LED', linetype='KRESKOWA', lineweight=30)
    r.tekst('LED Sp2b', (oxC + 1405, 2135), 1.25, sc, 'BC', 'O-LED', gr=True)
    for zp in (1560, 1900, 2240):
        r.wielokat(box(oxC + 2270, zp, oxC + 2570, zp + 18), 'W-ZABUDOWA', lineweight=20)
    r.wymiary([oxC, oxC + 420, oxC + 925, oxC + 1865, oxC + 1970, oxC + 2570], -240, sc, 'x', 0, 'mm', strona=-1)
    r.tekst('WIDOK C — ŚCIANA PŁN. O11 (BLAT POD OKNEM + 50,5 cm LUZU)', (oxC + 1285, 3020), 1.85, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK D: ELEWACJA ZABUDOWY WYSOKIEJ KUCHNI KB (450+450 | 570+570 PIVOT | 600) --------------------
    oxD = 7380
    r.wielokat(box(oxD, 0, oxD + 2719, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxD, 0, oxD + 2719, 100), (130, 126, 122), w='W-WYPELNIENIE')
    r.wielokat(box(oxD, 0, oxD + 2719, 100), 'W-ZABUDOWA', lineweight=20)
    r.wypelnij(box(oxD, 100, oxD + 2719, 2780), (236, 228, 218), w='W-WYPELNIENIE')
    # Wnęka lodówki 900 mm (19..919) + prawy boczek 60 mm (919..979)
    r.wypelnij(box(oxD + 19, 0, oxD + 919, 2195), (50, 52, 56), w='W-WYPELNIENIE')
    r.wypelnij(box(oxD + 119, 0, oxD + 819, 2000), (88, 92, 98), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 119, 0, oxD + 819, 2000), 'W-AGD', lineweight=25)
    _mtekst(r, 'LODÓWKA\nHaier 70\n(wnęka 900)', (oxD + 469, 1100), 1.35, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    # Nadstawka nad lodówką 450 + 450
    r.wielokat(box(oxD + 19, 2200, oxD + 469, 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 469, 2200, oxD + 919, 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 919, 0, oxD + 979, 2780), 'W-ZABUDOWA', lineweight=20)
    # DRZWI PIVOTOWE KB-2 (979..2119 = 1140 mm → podział wizualny 570 + 570 mm, oś pivot 1878 mm!)
    r.wielokat(box(oxD + 979, 100, oxD + 1549, 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1549, 100, oxD + 2119, 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 979, 2200, oxD + 1549, 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1549, 2200, oxD + 2119, 2780), 'W-ZABUDOWA', lineweight=25)
    r.linia((oxD + 1878, 0), (oxD + 1878, 2300), 'A-OSIE', lineweight=25)
    _mtekst(r, 'DRZWI PIVOT\n(570 + 570)', (oxD + 1410, 1520), 1.35, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('OŚ PIVOT', (oxD + 1878, 1220), 1.3, sc, 'MC', 'A-OSIE', rot=90, gr=True, tlo=True)
    # Słupek piekarnika KB-4 (2119..2719 = 600 mm)
    r.wielokat(box(oxD + 2119, 100, oxD + 2719, 495), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, 495, oxD + 2719, 890), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxD + 2124, 910, oxD + 2714, 1505), (56, 58, 62), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 2124, 910, oxD + 2714, 1505), 'W-AGD', lineweight=25)
    _mtekst(r, 'PIEKARNIK\n600', (oxD + 2419, 1210), 1.35, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD + 2119, 1505, oxD + 2719, 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, 2200, oxD + 2719, 2780), 'W-ZABUDOWA', lineweight=25)

    r.wymiary([oxD, oxD + 469, oxD + 979, oxD + 1549, oxD + 1878, oxD + 2119, oxD + 2719], -240, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 100, 910, 1505, 2200, 2780], oxD + 2900, sc, 'y', oxD + 2719, 'mm', strona=-1)
    r.tekst('WIDOK D — SPÓJNOŚĆ FRONTÓW KUCHNI KB (450+450 | 570+570 PIVOT | 600)', (oxD + 1360, 3020), 1.8, sc, 'MC', 'X-OPISY', gr=True)

    tab_w = [
        ('Widok A — PE (Wschód)', 'Blat B1 181×60 cm (+910) na AGD (AirFryer pod W-1.13, blender, opiekacz, robot); pod blatem chłodziarka podblatowa + ciągła otwarta półka narożna L (PB-L, bez słupka w rogu NE, ZERO szuflad); wyżej 3 półki dębowe PE1 z LED Sp2a.'),
        ('Widok B — PW (Zachód)', '3 otwarte regały po 60 cm (gł. 41,5 cm, wys. 248 cm) — wyłącznie proste półki, ZERO szuflad. Mikrofalówka stoi na półce w środkowym module PW-2 (+108 cm, gniazdo GN29 z tyłu).'),
        ('Widok C — O11 (Północ)', 'Blat pod oknem O11 (104,5×50 cm, h +910) całkowicie pusty przed oknem; 50,5 cm wolnego przejścia z lewej zapewnia pełny dostęp do PW-3; pod blatem 3 wyjmowane skrzynki warzywne + otwarta półka na kosze; nad oknem półka PN0 z LED Sp2b.'),
        ('Widok D — Fronty KB', 'Spójny rytm kaszmirowych frontów F4 od kuchni bez wąskiego paska 24 cm: nadstawka lodówki 450+450 | drzwi pivotowe 570+570 (oś zawiasu cofnięta 240 mm od piekarnika) | słupek piekarnika 600. Wspólna linia +2200 i cokół 100 mm.'),
    ]
    r.tabela(22, 120, [('Widok / ściana', 50), ('Specyfikacja stolarska i montażowa (Spiżarnia 1.13 v3)', 322)], tab_w, h=1.88, pad=0.82, tytul='WYTYCZNE WYKONAWCZE ROZWINIĘĆ ŚCIAN (1.13 V3)')

    out_path = OUT_DXF / 'F-1.13_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3A: ELEKTRYKA I SMART HOME 1.13 (V3)
def build_elektryka_113():
    sc = 20
    r = Rys(
        'A2',
        'IE-1.13',
        '1.13 Spiżarnia — Instalacja elektryczna, oświetlenie i Smart Home (v3)',
        'Skala 1:20 • zwymiarowane osie punktów v3 • GN29 za mikrofalówką PW-2 • LED Sp2b nad oknem O11 • KL-Sp przy wejściu • kontrola KL25/HA1',
        'Instalacje elektryczne i Smart Home',
        '1:20',
        m,
        stadium='KOORDYNACYJNY V3 — ELEKTRYKA / SH',
    )
    r.rzutnia(22, 74, 326, 324, (5200, -8300), sc)
    r.polnoc(336, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=False)
    _draw_el_overlay_113(r, sc, mode='elektryka', include_vent=False)

    W = r.wymiary
    W([3735, 4640, 4945, 5330, 6040, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-8825, -8300, -8180, -8100, -7918, -7820, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA SYMBOLI ELEKTRYCZNYCH I SMART HOME (1.13 V3):', 22, 61, 2.0, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawa sufitowa liniowa LED Sp1 (4000 K, oś x=4945)', 22, 54),
        ('O-LED', 'Profile LED 24 V: Sp2a (pod półką PE1 180 cm), Sp2b (pod półką PN0 nad oknem O11)', 22, 47),
        ('E-GNIAZDO', 'Gniazda 230 V: GN29 (mikrofala PW-2, Q27), GN28 (AirFryer, Q26), GN83 (blat E), GN27 (chłodziarka, Q08)', 22, 40),
        ('E-STEROWANIE', 'Przyciski SELV 24 V: KL-Sp (spiżarnia, po lewej) + kontrola KL25/HA1 na ZS-0 (bez kolizji z pivotem)', 22, 33),
        ('T-AUTOMATYKA', 'Czujnik obecności CZ4 (24 V → Sp1+Sp2) + czujka ciepła SATEL DET03 (Z30)', 22, 26),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.7)

    pk = _pk_113()
    order = ['Sp1', 'Sp2a', 'Sp2b', 'CZ4', 'KL-Sp', 'DET03', 'GN29', 'GN28', 'GN83', 'GN27']
    short_d = {
        'Sp1': 'Oprawa liniowa LED 4000 K (oś sufitu x=4945)',
        'Sp2a': 'Profil LED 24 V pod dolną półką wschodnią PE1 (180 cm)',
        'Sp2b': 'Profil LED 24 V pod półką PN0 nad oknem O11 (doświetla blat)',
        'CZ4': 'Czujnik obecności PIR/HF 24 V (oś x=4945) → Sp1+Sp2',
        'KL-Sp': 'Przycisk 1-klaw. 24 V przy wejściu (po lewej od pivotu)',
        'DET03': 'Czujka ciepła SATEL (oś x=4945, strefa AGD)',
        'GN29': 'Gniazdo 2×2P+Z na ścianie zach. PW-2 za mikrofalówką',
        'GN28': 'Gniazdo 2×2P+Z nad blatem wsch. (róg NE): AirFryer (Q26)',
        'GN83': 'Gniazdo 2×2P+Z nad blatem wsch.: opiekacz, blender, robot',
        'GN27': 'Gniazdo 1×2P+Z za otwartą półką PB-L (chłodziarka, Q08)',
    }
    rows = []
    for pid in order:
        p = pk[pid]
        ht = 'sufit' if p['z'] >= 2750 else f"+{p['z']}"
        obw = p['obwod'].replace('— (SELV 24 V z PS24)', 'SELV 24V').replace('— (SATEL)', 'SATEL')
        kan = 'IO1.DI09 (+CZ4)' if pid == 'KL-Sp' else p['kanal'][:18]
        rows.append((pid, ht, p['rozdz'], obw[:11], kan, short_d[pid]))
    y_t = r.tabela(
        356, 396,
        [('ID', 15), ('h mm', 13), ('Rozdz.', 14), ('Obwód', 22), ('Moduł / kanał', 36), ('Funkcja i lokalizacja (v3)', 128)],
        rows, h=1.75, pad=0.65, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH I SMART HOME — SPIŻARNIA 1.13'
    )
    uw_e = (
        'KOORDYNACJA Z DRZWIAMI PIVOTOWYMI I OBWODAMI (V3):\n'
        '1. Mikrofalówka na półce PW-2 (obwód RA-Q27, GN29) i AirFryer w rogu NE (obwód RA-Q26, GN28) pracują na dwóch niezależnych obwodach B16.\n'
        '2. Drzwi pivotowe KB-2 (oś x=5639, ogon 240 mm w kuchnię) kończą się na linii piekarnika (720 mm od panelu ZS-0) — włącznik KL25 i tablet HA1 zostają bez zmian.\n'
        '3. Przycisk 1-klaw. KL-Sp (h+1100, x=4640) działa równolegle z czujnikiem obecności CZ4 (IO1.DI09).'
    )
    r.pakapit(uw_e, 356, y_t - 5, 228, 1.85)

    out_path = OUT_DXF / 'IE-1.13_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3B: SANITARNE I WENTYLACJA 1.13 (V3)
def build_sanitarne_113():
    sc = 20
    r = Rys(
        'A2',
        'IS-1.13',
        '1.13 Spiżarnia — Instalacje sanitarne i wentylacja (BEZ CO, pion S1, W-1.13)',
        'Skala 1:20 • pomieszczenie chłodne bez podłogówki • przesunięcie pionu S1 (Z-3) • wywiew 50 m³/h nad AirFryerem w rogu NE (Z-6)',
        'Instalacje sanitarne i wentylacja',
        '1:20',
        m,
        stadium='KOORDYNACYJNY V3 — SANITARNE / WENTYLACJA',
    )
    r.rzutnia(22, 74, 326, 324, (5200, -8300), sc)
    r.polnoc(336, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=False)

    bx_no = box(3740, -8820, 6300, -7020)
    r.wielokat(bx_no, 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    r.linia((3740, -8820), (6300, -7020), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    r.linia((3740, -7020), (6300, -8820), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    _mtekst(r, '1.13 SPIŻARNIA — POMIESZCZENIE CHŁODNE\nBEZ PĘTLI OGRZEWANIA PODŁOGOWEGO', (4945, -7820), 1.6, sc, 'MC', 'K-STREFA', gr=True, tlo=True)

    r.wielokat(box(5300, -8825, 5650, -8600), 'K-KOLIZJA', linetype='KRESKOWA', lineweight=35)
    r.linia((5300, -8712), (4720, -8712), 'K-KOLIZJA', lineweight=25)
    r.lam([(4790, -8680), (4720, -8712), (4790, -8744)], 'K-KOLIZJA', lineweight=25)
    _mtekst(r, 'STARY S1 (PW IS)\nKOLIZJA Z PIVOTEM!', (5475, -8470), 1.4, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True)
    r.wypelnij(box(4385, -8825, 4700, -8695), (210, 238, 222), w='W-WYPELNIENIE')
    r.wielokat(box(4385, -8825, 4700, -8695), 'S-WOD-ZW', lineweight=35)
    for rx in (4425, 4480, 4535, 4595, 4655):
        r.m.add_circle((rx, -8760), 18, dxfattribs={'layer': 'S-WOD-ZW', 'lineweight': 20})
    r.linia((4540, -8695), (4540, -8440), 'S-WOD-ZW', lineweight=18)
    _mtekst(r, 'NOWY PION S1 (Z-3)\n5 rur w rzędzie (4385..4700)', (4540, -8340), 1.35, sc, 'MC', 'S-WOD-ZW', gr=True, tlo=True)

    r.lam([(4545, -8760), (4545, -8650), (4900, -8650), (4900, -9050), (6860, -9050), (6860, -8620)], 'S-WOD-ZW', zam=False, lineweight=30)
    r.tekst('ZW 16×2 w EPS → robot RB1 (Z-4)', (5880, -9020), 1.4, sc, 'BC', 'S-WOD-ZW', gr=True, tlo=True)
    r.lam([(3400, -9150), (7050, -9150)], 'S-KAN', zam=False, lineweight=40)
    r.tekst('Kolektor KB Ø110 PVC-U (pod płytą, PW IS)', (5140, -9220), 1.4, sc, 'TC', 'S-KAN', gr=True, tlo=True)

    wx, wy = Y['wentylacja']['W-1.13']['xy']  # (5950, -7320)
    _sym_wywiew(r, wx, wy, sc)
    r.lam([(wx, wy + 55), (3400, wy + 55)], 'S-WENT-KANAL', zam=False, lineweight=30)
    r.lam([(wx, wy - 55), (3400, wy - 55)], 'S-WENT-KANAL', zam=False, lineweight=30)
    _mtekst(r, 'W-1.13: 50 m³/h (Z-6)\n2× płaska 51×132 w stropie\n(nad AirFryerem w rogu NE)', (wx - 110, wy - 190), 1.35, sc, 'MR', 'S-WENTYLACJA', gr=True, tlo=True)
    r.tekst('← dopływ: szczelina 10 mm pod drzwiami KB-2 (89 cm²)', (5140, -8920), 1.35, sc, 'MC', 'S-WENTYLACJA', tlo=True)

    W = r.wymiary
    W([3735, 4385, 4700, 5950, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-9150, -8825, -8695, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA INSTALACJI SANITARNYCH I WENTYLACJI (1.13 V3):', 22, 61, 2.0, gr=True)
    for lay, txt, lx, ly in [
        ('S-WENTYLACJA', 'Anemostat wywiewny W-1.13 Ø125 (50 m³/h nad AirFryerem w rogu NE, zgoda Z-6)', 22, 54),
        ('S-WENT-KANAL', '2 × kanał płaski 51×132 w warstwie stropu → centrala Zehnder Q600 (1.14)', 22, 47),
        ('S-WOD-ZW', 'Nowy pion S1 (Z-3: ZW 25, CWU 20, CYR 16, CO 2×26) + podejście ZW 16×2 do robota RB1 (Z-4)', 22, 40),
        ('S-KAN', 'Kolektor podposadzkowy KB Ø110 PVC-U (za ścianą SW05a, pod płytą)', 22, 33),
        ('K-KOLIZJA', 'Pierwotne położenie pionu S1 z PW IS — KOLIZJA z drzwiami pivotowymi KB-2 (do przesunięcia!)', 22, 26),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.7)

    tab_s = [
        ('Ogrzewanie CO', 'BRAK pętli podłogowej (strefa chłodna na zapasy i warzywa); zachować ciągłość izolacji EPS.'),
        ('Pion S1 (Z-3)', 'Przesunięcie z x=5,30–5,65 na x=4,39–4,70 (5 rur w rzędzie, obudowa 31,5×13 cm z rewizją), odsadzka pod stropem (+2,35..+2,80) do przepustu z PW IS — bez tego drzwi pivotowe KB-2 nie otworzą się!'),
        ('Wywiew W-1.13 (Z-6)', 'Zwiększenie z 20 na 50 m³/h (2 kanały płaskie 51×132 w stropie) i przesunięcie nad AirFryer w rogu NE (x=5950, y=-7320) — szybkie usuwanie ciepła i zapachów.'),
        ('Dopływ powietrza', 'Podcięcie / szczelina 10 mm pod skrzydłem drzwi pivotowych KB-2 (powierzchnia czynna ~89 cm²).'),
        ('Okno O11 (Z-5)', 'Okno podawcze do garażu w klasie odporności ogniowej EI 30 ze szczelnością dymową/spalinową.'),
    ]
    r.tabela(356, 396, [('Zagadnienie IS', 44), ('Rozwiązanie projektowe i wymagane uzgodnienia branżowe', 184)], tab_s, h=1.85, pad=0.85, tytul='KOORDYNACJA SANITARNA I WENTYLACYJNA SPIŻARNI 1.13 (V3)')

    out_path = OUT_DXF / 'IS-1.13_Sanitarne_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_113()
    f2 = build_rozwiniecia_113()
    f3 = build_elektryka_113()
    f4 = build_sanitarne_113()
    print(f'CAD SPIZARNIA V3 OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
