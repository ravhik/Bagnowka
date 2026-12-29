# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Spiżarni 1.13 (wersja v7).

Układ v7 (wg wytycznych inwestora 26.12.2026):
  - Wnęka lodówki KB-1 z symetrycznymi cienkimi boczkami 19 + 19 mm (BEZ grubej blendy 6 cm przy lodówce!), nadstawka 45 + 45 cm,
  - Drzwi pivotowe KB-2 (100 × 220 cm, 2 równe fronty 50 + 50 cm):
      * zawias pivotowy 24 cm od lewej krawędzi (strona lodówki, x=4940, 76 cm w głąb tunelu — skrzydło NIE wystaje w spiżarnię!),
      * za ogonem pivotu po lewej (przy lodówce): 6 płytkich półeczek dębowych (szer. 16 × gł. 50 cm), odsłanianych po uchyleniu drzwi,
      * otwór D4 wraca do bazowych 80 × 222 cm z PB (x=4900..5700), światło przejścia 73,8 cm, 95,3 cm przejścia do półwyspu, 0 kolizji w 45 ruchach,
  - Stały panel KB-3 (18 cm przy wejściu do kuchni, między spiżarnią a piekarnikiem):
      * od strony kuchni: JEDYNY włącznik na całej ścianie kuchni KL25 (kaszmirowy F4, +110 cm — przeniesiony z dalekiego ZS-0 pod schodami; ZS-0 gładki dąb bez przycisku!),
      * w przejściu po stronie piekarnika: 6 płytkich półeczek dębowych (szer. 50 × gł. 15 cm) otwartych na tunel przejścia,
  - Przycisk spiżarni KL-Sp (+110 cm, U/UTP Cat.6 C484, P-234): bezpośrednio WEWNĄTRZ spiżarni na ścianie SW05a (13,5 cm od progu D4, biały w kolorze ściany, niewidoczny z kuchni),
  - Blat roboczy B-P w kształcie U na WSZYSTKICH TRZECH ŚCIANACH (+91 cm):
      * zachód 181 × 50 cm (mikrofalówka, GN29 +110 cm), północ pod oknem O11 257 × 50 cm (pusty blat przeładunkowy + 4 skrzynki na warzywa),
      * wschód 181 × 60 cm (AirFryer pod wywiewem W-1.13 50 m³/h, blender, opiekacz, robot; pod spodem chłodziarka podblatowa w rogu SE + GN27),
      * wolne przejście w środku: 147 cm; pod blatem ciągła otwarta półka PB-U (+45 cm) bez przegród w rogach NW i NE,
  - Długie ciągłe półki dębowe na CAŁĄ DŁUGOŚĆ SPIŻARNI (181 cm na bokach, 4 poziomy +152/+181/+210/+239 cm, gr. 28 mm na wspornikach w silikacie):
      * LED 24 V 4000 K po CAŁOŚCI nad blatem U: Sp2c (zachód 177 cm), Sp2b (północ nad oknem 185 cm), Sp2a (wschód 177 cm),
  - Ściana za lodówką (południowa wewnątrz spiżarni): całkowicie bez półeczek i haczyków (bez pionu S1 P-192),
  - Czujnik obecności CZ4 przesunięty poza podciąg Poz-0.5 (y = -8120, strop +2,80 m, natynkowy P-229).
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
m.pr['projekt'].update(rewizja='PT02.1', data='2026-12-29')      # P-331: KL25 w ramce pionowej


def _mtekst(r, txt, pos, h, sc, al='MC', w='X-OPISY', gr=False, tlo=False, rot=0):
    lines = str(txt).split('\n')
    step = h * sc * 1.45
    y0 = pos[1] + (len(lines) - 1) * step / 2.0
    for i, ln in enumerate(lines):
        r.tekst(ln, (pos[0], y0 - i * step), h, sc, al, w, gr=gr, tlo=tlo, rot=rot)


def _pk_113():
    out = {}
    for pid, a in pts.items():
        if a[0] == '1.13' or pid == 'KL25':
            out[pid] = {
                'id': pid, 'pom': a[0], 'typ': a[1],
                'x': a[2], 'y': a[3], 'z': a[4],
                'kanal': a[5], 'obwod': a[6], 'kod': a[7],
                'opis': a[8], 'rozdz': a[9], 'zr': a[10], 'uw': a[11],
            }
    return out


def _draw_pivot_door_left(r, pivot_xy, tail_left=240, arm_right=758, thickness=46, layer_leaf='A-STOLARKA', layer_arc='A-OTWIERANIE'):
    """Drzwi pivotowe 100 cm z osią 24 cm od lewej krawędzi (strona lodówki): ogon 24 cm na kuchnię, ramię 76 cm w głąb tunelu."""
    px, py = pivot_xy
    ht = thickness / 2.0
    r.wielokat(box(px - tail_left, py - ht, px + arm_right, py + ht), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
    r.wypelnij(box(px - ht, py - tail_left, px + ht, py + arm_right), (235, 228, 220), w='W-WYPELNIENIE')
    r.wielokat(box(px - ht, py - tail_left, px + ht, py + arm_right), layer_leaf, lineweight=30)
    r.lam(_arc_pts(px, py, arm_right, 0, 90, 26), layer_arc, zam=False, lineweight=18)
    r.lam(_arc_pts(px, py, tail_left, 180, 270, 16), layer_arc, zam=False, lineweight=18)
    r.wypelnij(Polygon(_arc_pts(px, py, 22, 0, 360, 16)), (40, 40, 40), w=layer_leaf)
    r.m.add_circle((px, py), 34, dxfattribs={'layer': layer_leaf, 'lineweight': 25})


def _draw_arch_bg_113(r, sc, detailed=True):
    reg = box(3380, -10350, 7050, -6620)
    walls_solid = [
        (box(3480, -7000, 4680, -6760), 'SILIKAT', 50),
        (box(5600, -7000, 6800, -6760), 'SILIKAT', 50),
        (box(3480, -9015, 3720, -7000), 'SILIKAT', 50),
        (box(6320, -8840, 6560, -7000), 'SILIKAT', 50),
        (box(3720, -8960, 4900, -8840), 'SILIKAT', 35),
        (box(5700, -8960, 6560, -8840), 'SILIKAT', 35),
    ]
    for g_raw, mat, lw in walls_solid:
        g = g_raw.intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=lw if detailed else 30)

    if not detailed:
        r.wielokat(box(3735, -8560, 6305, -8320), 'A-NAD', linetype='KRESKOWA', lineweight=9)
        r.tekst('Poz-0.5 (spód +2,60)', (4970, -8440), 1.15, sc, 'MC', 'A-NAD', tlo=True)

    for p1, p2 in [
        ((3735, -8825), (3735, -7015)),
        ((3735, -7015), (4680, -7015)),
        ((5600, -7015), (6305, -7015)),
        ((6305, -7015), (6305, -8825)),
        ((3735, -8825), (4900, -8825)),
        ((5700, -8825), (6305, -8825)),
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

    # WYSOKA ZABUDOWA KUCHNI KB (3761..6480 = 2719 mm: KB-1 938 + KB-2 pivot 1001 [500+500] + KB-3 180 [KL25 + 6 półek] + KB-4 600) + ZS-0 (6480..6720 = gładki dąb)
    lw_z = 25 if detailed else 13
    w_z = 'W-ZABUDOWA' if detailed else 'A-PODKLAD'
    r.wypelnij(box(3761, -9615, 4699, -9015), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(3761, -9615, 4699, -9015), w_z, lineweight=lw_z)
    r.wielokat(box(3880, -9665, 4580, -9030), 'W-AGD' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)
    if detailed:
        _mtekst(r, 'KB-1 Lodówka\nHaier 70 (45+45)', (4230, -9320), 1.4, sc, 'MC', 'X-OPISY')

    # 6 płytkich półeczek za ogonem pivotu po lewej (x=4699..4895)
    r.wypelnij(box(4699, -9535, 4895, -9015), (235, 224, 208) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(4699, -9535, 4895, -9015), w_z, lineweight=20 if detailed else 11)
    if detailed:
        r.tekst('6 półek L', (4797, -9275), 1.0, sc, 'MC', 'X-OPISY', rot=90)

    # STAŁY PANEL KB-3 (x=5700..5880 = 180 mm): z przodu kanał na KL25 kaszmirowy, z tyłu 6 półeczek w przejściu po str. piekarnika!
    r.wypelnij(box(5700, -9615, 5880, -9528), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(5700, -9615, 5880, -9528), w_z, lineweight=lw_z)
    r.wypelnij(box(5704, -9528, 5862, -9015), (235, 224, 208) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(5704, -9528, 5862, -9015), w_z, lineweight=20 if detailed else 11)
    if detailed:
        r.tekst('6 półek P', (5785, -9270), 1.0, sc, 'MC', 'X-OPISY', rot=90)

    r.wypelnij(box(5880, -9615, 6480, -9015), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(5880, -9615, 6480, -9015), w_z, lineweight=lw_z)
    if detailed:
        r.linia((5880, -9615), (6480, -9015), 'W-FRONTY', lineweight=9)
        r.linia((5880, -9015), (6480, -9615), 'W-FRONTY', lineweight=9)
        _mtekst(r, 'KB-4 Piekarnik\n600', (6180, -9310), 1.45, sc, 'MC', 'X-OPISY', tlo=True)

    r.wypelnij(box(6480, -9615, 6720, -8596), (235, 224, 210) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(6480, -9615, 6720, -8596), w_z, lineweight=lw_z)
    if detailed:
        _mtekst(r, 'ZS-0\n(gładki dąb)', (6600, -9150), 1.2, sc, 'MC', 'X-OPISY')

    # DRZWI PIVOTOWE KB-2 (1001 mm, oś 240 mm od lewej przy lodówce x=4940, y=-9592)
    _draw_pivot_door_left(r, (4940, -9592), tail_left=240, arm_right=758, thickness=46)
    if detailed:
        r.odnosnik((4940, -9592), (4520, -9990), 'Oś zawiasu PIVOT x=4940 (24 cm ogon / 76 cm wew.)', sc, h=1.4, w='A-STOLARKA')

    # ZABUDOWA SPIŻARNI 1.13 V7 — BLAT U NA 3 ŚCIANACH (W: 500, N: 500, E: 600) + DŁUGIE PÓŁKI 181 CM + PUSTA ŚCIANA ZA LODÓWKĄ!
    blat_u = Polygon([
        (3735, -8825), (4235, -8825), (4235, -7515), (5705, -7515),
        (5705, -8825), (6305, -8825), (6305, -7015), (3735, -7015),
    ])
    r.wypelnij(blat_u, (244, 240, 234) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
    r.wielokat(blat_u, w_z, lineweight=lw_z)

    if detailed:
        r.linia((5705, -8215), (6305, -8215), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=18)
        r.linia((4085, -8825), (4085, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        r.linia((5955, -8825), (5955, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        r.linia((4085, -7275), (5955, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        for sx0, sx1 in ((4270, 4590), (4630, 4950), (4990, 5310), (5350, 5670)):
            r.wielokat(box(sx0, -7465, sx1, -7065), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        r.wielokat(box(3755, -8160, 4135, -7680), 'W-AGD', lineweight=20)
        _mtekst(r, 'MIKROFALA\nna blacie +91', (3945, -7920), 1.1, sc, 'MC', 'W-AGD', gr=True)
        for ax0, ay0, ax1, ay1, nm, dy in [
            (5860, -7435, 6230, -7145, 'AIRFRYER', 0),
            (6030, -7810, 6210, -7630, 'BLENDER', 0),
            (6050, -8265, 6220, -7975, 'OPIEKACZ', 0),
            (5905, -8675, 6275, -8445, 'ROBOT\n(pod: CHŁODZ.)', 0),
        ]:
            r.wielokat(box(ax0, ay0, ax1, ay1), 'W-AGD', lineweight=18)
            _mtekst(r, nm, ((ax0 + ax1) / 2, (ay0 + ay1) / 2 + dy), 1.1, sc, 'MC', 'W-AGD', gr=True, tlo=True)
        _mtekst(r, 'WOLNY BLAT PRZED OKNEM O11\n(pod spodem: otwarta półka U + 4 skrzynki)', (4970, -7165), 1.15, sc, 'MC', 'X-OPISY', tlo=True)
        _mtekst(r, 'Ściana za lodówką\nbez półek', (4490, -8690), 1.0, sc, 'MC', 'X-OPISY')


def _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True):
    pk = _pk_113()
    went = Y['wentylacja']

    if mode == 'elektryka':
        r.linia((4945, -8825), (4945, -7015), 'A-OSIE', lineweight=9)
        r.linia((6005, -8805), (6005, -7035), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((4035, -8805), (4035, -7035), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((4095, -7235), (5945, -7235), 'O-LED', linetype='KRESKOWA', lineweight=35)

    p = pk['Sp1']
    _sym_oprawa(r, p['x'], p['y'], sc)
    r.tekst('Sp1' if mode == 'funkcja' else 'Sp1 LED natynk. (RA-Q02)', (p['x'] + 85, p['y']), 1.5, sc, 'ML', 'O-OPRAWA', gr=True, tlo=True)

    p = pk['CZ4']
    _sym_czujnik(r, p['x'], p['y'], sc, code='CZ', layer='T-AUTOMATYKA')
    r.tekst('CZ4' if mode == 'funkcja' else 'CZ4 natynk. (poza Poz-0.5)', (p['x'] + 85, p['y']), 1.45, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    p = pk['DET03']
    _sym_czujnik(r, p['x'], p['y'], sc, code='DT', layer='T-SSWIN')
    r.tekst('DET03' if mode == 'funkcja' else 'DET03 (ciepło Z30)', (p['x'] - 85, p['y'] - 210), 1.4, sc, 'MR', 'T-SSWIN', gr=True, tlo=True)

    p = pk['GN29']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=0)
    r.odnosnik((p['x'] + 80, p['y']), (4320, -7920), 'GN29 h+1100 (Q27)' if mode == 'elektryka' else 'GN29 h110', sc, h=1.35, w='E-GNIAZDO')

    p = pk['GN28']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5540, -7640), 'GN28 h+1100 (Q26)' if mode == 'elektryka' else 'GN28 h110', sc, h=1.35, w='E-GNIAZDO')

    p = pk['GN83']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5660, -8360), 'GN83 h+1100 (Q26)' if mode == 'elektryka' else 'GN83 h110', sc, h=1.35, w='E-GNIAZDO')

    p = pk['GN27']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5540, -8040), 'GN27 h+460 (Q08)' if mode == 'elektryka' else 'GN27 h46', sc, h=1.35, w='E-GNIAZDO')

    # KL-Sp wewnątrz spiżarni (ściana SW05a, 13,5 cm od otworu D4)
    p = pk['KL-Sp']
    _sym_lacznik(r, p['x'], p['y'], sc, klaw=1, angle_deg=90)
    r.tekst('KL-Sp h+1100 (Cat.6)' if mode == 'elektryka' else 'KL-Sp', (p['x'] - 40, p['y'] + 165), 1.35, sc, 'BR', 'E-STEROWANIE', gr=True, tlo=True)

    # JEDYNY włącznik od strony kuchni: KL25 na panelu KB-3 (kaszmir F4, między spiżarnią a piekarnikiem!)
    p25 = pk['KL25']
    _sym_lacznik(r, p25['x'], p25['y'], sc, klaw=4, angle_deg=270)
    r.tekst('KL25 kaszmir (KB-3)' if mode == 'elektryka' else 'KL25 (KB-3)', (p25['x'], p25['y'] - 210), 1.35, sc, 'TC', 'E-STEROWANIE', gr=True, tlo=True)

    if mode == 'elektryka':
        _sym_wypust24(r, 6005, -7920, sc)
        r.tekst('Sp2a LED (177 cm)', (6005, -7770), 1.25, sc, 'BC', 'O-LED', gr=True, tlo=True)
        _sym_wypust24(r, 4035, -7920, sc)
        r.tekst('Sp2c LED (177 cm)', (4035, -7770), 1.25, sc, 'BC', 'O-LED', gr=True, tlo=True)
        _sym_wypust24(r, 5020, -7235, sc)
        r.tekst('Sp2b LED (185 cm nad O11)', (5020, -7125), 1.25, sc, 'BC', 'O-LED', gr=True, tlo=True)

    if include_vent:
        wx, wy = went['W-1.13']['xy']
        _sym_wywiew(r, wx, wy, sc)
        r.tekst('W-1.13 (50 m³/h)' if mode == 'elektryka' else 'W-1.13', (wx - 95, wy - 195), 1.35, sc, 'TR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY 1:20 (V7)
def build_rzut_113():
    sc = 20
    r = Rys(
        'A2',
        'F-1.13_01',
        '1.13 Spiżarnia — Rzut wykonawczy (v7: pivot 24 cm L, półki L+P, KL25 w kuchni)',
        'Skala 1:20 • cięcie +1,10 m • drzwi pivot 100 cm (50+50) • półki po obu stronach przejścia • jedyny włącznik kuchni KL25 kaszmirowy na KB-3 • blat U + półki 181 cm',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='PROJEKT WYKONAWCZY V7 — ZATWIERDZONY',
    )
    r.rzutnia(22, 16, 326, 382, (5200, -8300), sc)
    r.polnoc(336, 386, 5.5)
    r.podzialka(28, 12, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=True)
    _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True)

    r.tekst('1.13 SPIŻARNIA', (4970, -7720), 2.1, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('5,02 m² • P1 gres • BEZ CO', (4970, -7860), 1.5, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)

    for nr, px, py in [
        ('01', 3985, -8560),  # Blat W 50 + 4 długie półki 181 cm
        ('02', 3985, -7320),  # Otwarty narożnik NW + półki U
        ('03', 4970, -7390),  # Blat PN pod oknem O11 + 4 skrzynki
        ('04', 5800, -7880),  # Blat E 60 AGD + 4 długie półki 181 cm
        ('05', 5800, -8620),  # Chłodziarka SE + robot
        ('06', 5320, -9220),  # Drzwi pivotowe KB-2 (100 cm, oś 24 cm L) + 6 półek L
        ('07', 5785, -9460),  # Stały panel KB-3 (18 cm, KL25 kaszmir + 6 półek P)
    ]:
        r.numer(nr, (px, py), sc, r=2.05, h=1.7)

    _draw_view_marker(r, 5280, -8120, 1, 0, 'A', sc)
    _draw_view_marker(r, 4640, -8120, -1, 0, 'B', sc)
    _draw_view_marker(r, 4970, -7620, 0, 1, 'C', sc)
    _draw_view_marker(r, 5140, -10120, 0, 1, 'D', sc)
    _draw_view_marker(r, 4970, -8480, 0, -1, 'E', sc)

    W = r.wymiary
    W([3735, 4235, 4680, 5600, 5705, 6305], -6380, sc, 'x', -6760, 'mm', strona=1)
    W([3735, 6305], -6160, sc, 'x', -6760, 'mm', strona=1)
    W([-9615, -8960, -8825, -8215, -7515, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)
    W([-8825, -7015], 2980, sc, 'y', 3480, 'mm', strona=1)
    W([3761, 4699, 4940, 5700, 5880, 6480, 6720], -10280, sc, 'x', -9615, 'mm', strona=-1)
    W([4235, 5705], -8040, sc, 'x', -8080, 'mm', strona=1)
    W([4963, 5700], -8620, sc, 'x', -8700, 'mm', strona=1)

    tab_store = [
        ('01', 'Blat W 50 + półki 181', 'Blat B1 181×50 cm (+91): mikrofalówka (GN29 +110) + zapas roboczy. Pod blatem ciągła półka PB-U (+45, woda, karma, zapasy). Nad blatem 4 długie półki 181 cm (+152/+181/+210/+239), LED Sp2c po całości.'),
        ('02', 'Narożnik NW + PU_G', 'Pod blatem otwarty narożnik NW (zero przegród). Nad oknem O11 2 górne ciągłe półki U (+210/+239 cm) łączące zachód i wschód bez przerwy.'),
        ('03', 'Blat PN pod O11', 'Ciągły blat B1 257×50 cm (+91 cm) — NAPRZECIWKO OKNA NIC NIE STOI. Pod spodem otwarta półka PB-U (kosze) + 4 skrzynki na warzywa. Nad oknem LED Sp2b (185 cm).'),
        ('04', 'Blat E 60 + półki 181', 'Blat B1 181×60 cm na AGD (AirFryer pod wywiewem W-1.13 50 m³/h, blender, opiekacz, robot). Nad blatem 4 długie półki 181 cm, LED Sp2a po całości. Otwarty narożnik NE pod blatem.'),
        ('05', 'Chłodziarka SE', 'Chłodziarka podblatowa 55×58×85 przy wejściu wsch. (gniazdo GN27 za otwartą półką obok — dostęp bez odsuwania).'),
        ('06', 'Pivot KB-2 + 6 półek L', 'Skrzydło 1001×2200 (500+500, bez grubej blendy przy lodówce), oś 24 cm od lewej (x=4940, ramię 76 cm chowa się w 100% w tunelu!). Za ogonem 6 półeczek dębowych odsłanianych po uchyleniu.'),
        ('07', 'Panel KB-3 + 6 półek P', 'Stały panel 180 mm przy piekarniku: JEDYNY włącznik kuchni KL25 (kaszmirowy, ramka pionowa 90 × 161, osie +110 i +117 cm, P-331; ZS-0 gładki dąb); w przejściu po str. piekarnika 6 płytkich półeczek dębowych (50×15 cm).'),
    ]
    y_t = r.tabela(
        356, 396,
        [('Poz', 10), ('Strefa / Moduł', 38), ('Co dokładnie jest przechowywane i jak działa ergonomia (v7)', 180)],
        tab_store, h=1.68, pad=0.58, tytul='PLAN PRZECHOWYWANIA I UKŁAD FUNKCJONALNY SPIŻARNI 1.13 (V7)'
    )

    tab_erg = [
        ('Wolne przejście środkowe między blatem W a E', '1470 mm', '≥ 1000 mm', 'OK'),
        ('Martwe / zablokowane narożniki pod blatem (NW i NE)', '0 szt. (otwarta PB-U)', '0 szt.', 'OK'),
        ('Otwór w murze D4 (szerokość zgodna z bazowym PB!)', '800 × 2220 mm', '800 mm (PB)', 'OK'),
        ('Światło przejścia drzwi pivotowych KB-2', '737 mm (chowane w tunel)', '≥ 700 mm', 'OK'),
        ('Przejście w kuchni (ogon 24 cm ↔ półwysep)', '953 mm', '≥ 750 mm', 'OK'),
        ('Kolizje (45 ruchów) i zasłonięcie KL25', '0 kolizji / 0% KL25', '0', 'OK'),
    ]
    y_t = r.tabela(
        356, y_t - 4,
        [('Kryterium ergonomii i koordynacji', 112), ('Projekt v7', 42), ('Wymagane', 44), ('Ocena', 30)],
        tab_erg, h=1.68, pad=0.55, tytul='KONTROLA ERGONOMII, KINEMATYKI DRZWI PIVOTOWYCH I KOLIZJI'
    )

    uw = (
        'UWAGI WYKONAWCZE V7: 1. Fronty kuchni KB (bez grubej blendy przy lodówce): 45+45 (boczki 19+19) | 50+50 pivot (oś 24 cm L, 6 półek L) | 18 panel KL25 kaszmir (+ 6 półek P w przejściu) | 60 piekarnik | 24 gładki dąb ZS-0. '
        '2. Blat U na 3 ścianach (+91 cm, W: 50, N: 50, E: 60 cm); 4 długie półki 181 cm (+152/+181/+210/+239, gr. 28 mm na wspornikach w silikacie); LED po całości (Sp2a+Sp2b+Sp2c). '
        '3. Otwór D4 80×222 cm (szer. wg PB, x=4900..5700); przycisk KL-Sp wewnątrz spiżarni 13,5 cm od progu; ściana za lodówką bez półek. Rozwinięcia A–E na F-1.13_02.'
    )
    r.pakapit(uw, 356, y_t - 4, 228, 1.72)

    out_path = OUT_DXF / 'F-1.13_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: ROZWINIĘCIA ŚCIAN A, B, C, E + D (1:20, 2 RZĘDY)
def build_rozwiniecia_113():
    sc = 20
    r = Rys(
        'A2',
        'F-1.13_02',
        '1.13 Spiżarnia — Rozwinięcia wszystkich ścian (A, B, C, E) + Kuchnia KB (D)',
        'Skala 1:20 • wymiary od ±0,00 • blat U na 3 ścianach • 4 długie półki 181 cm z LED • fronty KB 45+45 | 50+50 PIVOT | 18 KL25 | 60',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='PROJEKT WYKONAWCZY V7 — ZATWIERDZONY',
    )
    r.rzutnia(18, 218, 556, 172, (4850, 1340), sc)
    r.rzutnia(18, 20, 378, 184, (3050, -2380), sc)
    r.podzialka(28, 12, sc, 2)

    r.linia((-80, 0), (10550, 0), 'A-KONTUR', lineweight=35)
    r.linia((-80, 910), (10550, 910), 'A-OSIE', lineweight=9)

    # --- WIDOK A: ŚCIANA WSCHODNIA PE (0..1810, blat 60 cm, chłodziarka SE) ---
    oxA = 0
    r.wielokat(box(oxA, 0, oxA + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxA, 890, oxA + 1810, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 890, oxA + 1810, 910), 'W-ZABUDOWA', lineweight=30)
    r.wypelnij(box(oxA, 450, oxA + 1200, 472), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 450, oxA + 1200, 472), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxA + 1200, 0, oxA + 1218, 890), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'OTWARTA PÓŁKA PB-U (+45)\n(zero przegród w rogu NE)', (oxA + 600, 680), 1.25, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Otwarta podłoga: garnki, kosze', (oxA + 600, 220), 1.2, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxA + 1235, 0, oxA + 1785, 850), (226, 228, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + 1235, 0, oxA + 1785, 850), 'W-AGD', lineweight=25)
    _mtekst(r, 'CHŁODZIARKA\n55×85', (oxA + 1510, 430), 1.3, sc, 'MC', 'W-AGD', gr=True)
    for x0, x1, h_a, nm in ((120, 430, 320, 'AirFryer'), (610, 790, 400, 'Blender'), (960, 1250, 200, 'Opiekacz'), (1420, 1660, 360, 'Robot')):
        r.wypelnij(box(oxA + x0, 910, oxA + x1, 910 + h_a), (222, 224, 228), w='W-WYPELNIENIE')
        r.wielokat(box(oxA + x0, 910, oxA + x1, 910 + h_a), 'W-AGD', lineweight=20)
        r.tekst(nm, (oxA + (x0 + x1) / 2, 910 + h_a / 2), 1.15, sc, 'MC', 'W-AGD')
    for zp in (1520, 1810, 2100, 2390):
        r.wypelnij(box(oxA, zp, oxA + 1810, zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxA, zp, oxA + 1810, zp + 28), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxA + 15, 1512), (oxA + 1795, 1512), 'O-LED', linetype='KRESKOWA', lineweight=35)
    r.tekst('LED Sp2a po całości (177 cm)', (oxA + 905, 1440), 1.25, sc, 'MC', 'O-LED', gr=True)
    for gx, gy, lb in ((470, 1100, 'GN28'), (1300, 1100, 'GN83'), (1100, 460, 'GN27')):
        r.wielokat(box(oxA + gx - 42, gy - 32, oxA + gx + 42, gy + 32), 'E-GNIAZDO', lineweight=25)
        r.tekst(lb, (oxA + gx, gy + 75), 1.25, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    r.wymiary([oxA, oxA + 500, oxA + 1200, oxA + 1810], -210, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 450, 910, 1520, 1810, 2100, 2390, 2800], -190, sc, 'y', 0, 'mm', strona=1)
    _draw_rzedna(r, -310, 0, 0.0, sc, side=-1)
    _draw_rzedna(r, -310, 2800, 2.80, sc, side=-1)
    r.tekst('WIDOK A — ŚCIANA WSCH. PE (BLAT 60 + CHŁODZ. + 4 PÓŁKI 181 CM)', (oxA + 905, 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # --- WIDOK B: ŚCIANA ZACHODNIA PW (2500..4310, blat 50 cm, mikrofalówka) ---
    oxB = 2500
    r.wielokat(box(oxB, 0, oxB + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxB, 890, oxB + 1810, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxB, 890, oxB + 1810, 910), 'W-ZABUDOWA', lineweight=30)
    r.wypelnij(box(oxB + 18, 450, oxB + 1810, 472), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxB + 18, 450, oxB + 1810, 472), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxB, 0, oxB + 18, 890), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'OTWARTA PÓŁKA PB-U (+45)\n(zero przegród w rogu NW)', (oxB + 905, 680), 1.25, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Woda / napoje / karma psa 25 l', (oxB + 905, 220), 1.2, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxB + 665, 910, oxB + 1145, 1210), (218, 220, 224), w='W-WYPELNIENIE')
    r.wielokat(box(oxB + 665, 910, oxB + 1145, 1210), 'W-AGD', lineweight=28)
    _mtekst(r, 'MIKROFALÓWKA\nna blacie +91', (oxB + 905, 1060), 1.15, sc, 'MC', 'W-AGD', gr=True)
    r.wielokat(box(oxB + 1240 - 42, 1100 - 32, oxB + 1240 + 42, 1100 + 32), 'E-GNIAZDO', lineweight=25)
    r.tekst('GN29 (+110)', (oxB + 1240, 1180), 1.25, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    for zp in (1520, 1810, 2100, 2390):
        r.wypelnij(box(oxB, zp, oxB + 1810, zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxB, zp, oxB + 1810, zp + 28), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxB + 15, 1512), (oxB + 1795, 1512), 'O-LED', linetype='KRESKOWA', lineweight=35)
    r.tekst('LED Sp2c po całości (177 cm)', (oxB + 905, 1440), 1.25, sc, 'MC', 'O-LED', gr=True)
    _mtekst(r, 'Słoiki, puszki, makarony, mąka, kasze (długie ciągłe półki 181 cm bez podziałów)', (oxB + 905, 1965), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Kosze z zapasem papieru / sezonowe (pod podciągiem +2,60)', (oxB + 905, 2560), 1.1, sc, 'MC', 'X-OPISY')
    r.wymiary([oxB, oxB + 665, oxB + 1145, oxB + 1810], -210, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 450, 910, 1520, 1810, 2100, 2390, 2800], oxB - 180, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANA ZACH. PW (BLAT 50 + MIKROFALA + 4 PÓŁKI 181 CM)', (oxB + 905, 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # --- WIDOK C: ŚCIANA PÓŁNOCNA O11 (5020..7590) ---
    oxC = 5020
    r.wielokat(box(oxC, 0, oxC + 2570, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxC, 890, oxC + 2570, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 890, oxC + 2570, 910), 'W-ZABUDOWA', lineweight=30)
    r.wypelnij(box(oxC, 450, oxC + 2570, 472), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 450, oxC + 2570, 472), 'W-ZABUDOWA', lineweight=25)
    for sx0, sx1 in ((535, 855), (895, 1215), (1255, 1575), (1615, 1935)):
        r.wypelnij(box(oxC + sx0, 20, oxC + sx1, 320), (234, 218, 196), w='W-WYPELNIENIE')
        r.wielokat(box(oxC + sx0, 20, oxC + sx1, 320), 'W-ZABUDOWA', lineweight=20)
        r.tekst('Warzywa', (oxC + (sx0 + sx1) / 2, 170), 1.0, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'CIĄGŁA OTWARTA PÓŁKA PB-U: kosze (ZERO przegród w obu narożnikach NW i NE!)', (oxC + 1285, 680), 1.2, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxC + 945, 910, oxC + 1865, 2010), (232, 244, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 945, 910, oxC + 1865, 2010), 'A-STOLARKA', lineweight=30)
    r.wielokat(box(oxC + 1005, 970, oxC + 1805, 1950), 'A-STOLARKA', lineweight=18)
    _mtekst(r, 'OKNO O11 (EI 30)\nPUSTY BLAT PRZED OKNEM!', (oxC + 1405, 1480), 1.25, sc, 'MC', 'A-STOLARKA', gr=True, tlo=True)
    r.wypelnij(box(oxC + 2125, 910, oxC + 2495, 1230), (220, 222, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 2125, 910, oxC + 2495, 1230), 'W-AGD', lineweight=22)
    r.tekst('AirFryer', (oxC + 2310, 1070), 1.15, sc, 'MC', 'W-AGD')
    for zp in (1520, 1810):
        r.wypelnij(box(oxC, zp, oxC + 350, zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxC, zp, oxC + 350, zp + 28), 'W-ZABUDOWA', lineweight=20)
        r.wypelnij(box(oxC + 2220, zp, oxC + 2570, zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxC + 2220, zp, oxC + 2570, zp + 28), 'W-ZABUDOWA', lineweight=20)
    for zp in (2100, 2390):
        r.wypelnij(box(oxC, zp, oxC + 2570, zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxC, zp, oxC + 2570, zp + 28), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxC + 360, 2092), (oxC + 2210, 2092), 'O-LED', linetype='KRESKOWA', lineweight=32)
    r.tekst('LED Sp2b po całości (185 cm)', (oxC + 1285, 2245), 1.2, sc, 'MC', 'O-LED', gr=True)
    r.wymiary([oxC, oxC + 350, oxC + 945, oxC + 1865, oxC + 2220, oxC + 2570], -210, sc, 'x', 0, 'mm', strona=-1)
    r.tekst('WIDOK C — ŚCIANA PŁN. O11 (BLAT U + 2 CIĄGŁE PÓŁKI U NAD OKNEM)', (oxC + 1285, 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # ===================== RZĄD DOLNY: WIDOK E (ŚCIANA PŁD. WEWNĄTRZ) + WIDOK D (KUCHNIA KB) =====================
    y2 = -3750
    r.linia((-80, y2), (6450, y2), 'A-KONTUR', lineweight=35)
    r.linia((-80, y2 + 910), (6450, y2 + 910), 'A-OSIE', lineweight=9)
    r.linia((-80, y2 + 2200), (6450, y2 + 2200), 'A-OSIE', lineweight=9)

    # --- WIDOK E: ŚCIANA POŁUDNIOWA WEWNĄTRZ (E=lewo 0..600, drzwi D4 605..1405, PUSTA ŚCIANA ZA LODÓWKĄ 1405..2070 z KL-Sp, bok W 2070..2570) ---
    oxE = 0
    r.wielokat(box(oxE, y2, oxE + 2570, y2 + 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxE, y2, oxE + 600, y2 + 910), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxE, y2, oxE + 600, y2 + 910), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'Bok PE\n(chłodziarka\n+ blat 60)', (oxE + 300, y2 + 455), 1.15, sc, 'MC', 'X-OPISY')
    for zp in (1520, 1810, 2100, 2390):
        r.wypelnij(box(oxE, y2 + zp, oxE + 350, y2 + zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxE, y2 + zp, oxE + 350, y2 + zp + 28), 'W-ZABUDOWA', lineweight=20)
    r.wypelnij(box(oxE + 605, y2, oxE + 1405, y2 + 2200), (242, 236, 228), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 605, y2, oxE + 1405, y2 + 2200), 'A-STOLARKA', lineweight=30)
    r.linia((oxE + 1365, y2), (oxE + 1365, y2 + 2200), 'A-OSIE', lineweight=20)
    _mtekst(r, 'DRZWI PIVOT KB-2\notwór D4 800 × 2220 (PB)\noś pivot 24 cm L\n(światło 73,7 cm)', (oxE + 990, y2 + 1160), 1.15, sc, 'MC', 'A-STOLARKA', gr=True, tlo=True)
    # KL-Sp na ścianie wewnątrz spiżarni (13,5 cm od otworu D4, x_E = 1555)
    r.wielokat(box(oxE + 1515, y2 + 1060, oxE + 1595, y2 + 1140), 'E-STEROWANIE', lineweight=25)
    r.tekst('KL-Sp', (oxE + 1630, y2 + 1100), 1.15, sc, 'ML', 'E-STEROWANIE', gr=True)
    _mtekst(r, 'GŁADKA ŚCIANA\nZA LODÓWKĄ\n(bez półeczek,\nbez pionu S1)', (oxE + 1740, y2 + 1580), 1.1, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxE + 2070, y2, oxE + 2570, y2 + 910), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 2070, y2, oxE + 2570, y2 + 910), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'Bok PW\n(blat 50\n+ PB-U)', (oxE + 2320, y2 + 455), 1.15, sc, 'MC', 'X-OPISY')
    for zp in (1520, 1810, 2100, 2390):
        r.wypelnij(box(oxE + 2220, y2 + zp, oxE + 2570, y2 + zp + 28), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxE + 2220, y2 + zp, oxE + 2570, y2 + zp + 28), 'W-ZABUDOWA', lineweight=20)

    r.wymiary([oxE, oxE + 605, oxE + 1405, oxE + 2070, oxE + 2570], y2 - 210, sc, 'x', y2, 'mm', strona=-1)
    r.wymiary([y2, y2 + 910, y2 + 1520, y2 + 2200, y2 + 2800], -190, sc, 'y', 0, 'mm', strona=1)
    r.tekst('WIDOK E — ŚCIANA PŁD. WEWNĄTRZ (KL-Sp + GŁADKA ŚCIANA ZA LODÓWKĄ)', (oxE + 1285, y2 + 2970), 1.7, sc, 'MC', 'X-OPISY', gr=True)

    # --- WIDOK D: ELEWACJA KUCHNI KB (3180..5899 = 2719 mm: 938 [19+900+19] | 1001 pivot [500+500] | 180 KL25 kaszmir | 600 piekarnik) ---
    oxD = 3180
    r.wielokat(box(oxD, y2, oxD + 2719, y2 + 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxD, y2, oxD + 2719, y2 + 100), (130, 126, 122), w='W-WYPELNIENIE')
    r.wielokat(box(oxD, y2, oxD + 2719, y2 + 100), 'W-ZABUDOWA', lineweight=20)
    r.wypelnij(box(oxD, y2 + 100, oxD + 2719, y2 + 2780), (236, 228, 218), w='W-WYPELNIENIE')
    # KB-1 Lodówka (symetryczne boczki 19+19)
    r.wypelnij(box(oxD + 19, y2, oxD + 919, y2 + 2195), (50, 52, 56), w='W-WYPELNIENIE')
    r.wypelnij(box(oxD + 119, y2, oxD + 819, y2 + 2000), (88, 92, 98), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 119, y2, oxD + 819, y2 + 2000), 'W-AGD', lineweight=25)
    _mtekst(r, 'LODÓWKA\nHaier 70\n(wnęka 900)', (oxD + 469, y2 + 1100), 1.3, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD + 19, y2 + 2200, oxD + 469, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 469, y2 + 2200, oxD + 919, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 919, y2, oxD + 938, y2 + 2780), 'W-ZABUDOWA', lineweight=18)
    # KB-2 Drzwi pivotowe 1001 mm (500 + 500, oś 24 cm od lewej = oxD + 1179)
    r.wielokat(box(oxD + 938, y2 + 100, oxD + 1438, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1438, y2 + 100, oxD + 1939, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 938, y2 + 2200, oxD + 1438, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1438, y2 + 2200, oxD + 1939, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.linia((oxD + 1179, y2), (oxD + 1179, y2 + 2300), 'A-OSIE', lineweight=25)
    for zp in (300, 600, 900, 1200, 1500, 1850):
        r.linia((oxD + 956, y2 + zp), (oxD + 1116, y2 + zp), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    _mtekst(r, 'DRZWI PIVOT\n(500 + 500)', (oxD + 1570, y2 + 1520), 1.25, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('OŚ PIVOT 24 cm + 6 półek L', (oxD + 1179, y2 + 1150), 1.05, sc, 'MC', 'A-OSIE', rot=90, gr=True, tlo=True)
    # KB-3 Stały panel 180 mm z JEDYNYM KL25 (kaszmir F4) + 6 półek P w przejściu!
    r.wielokat(box(oxD + 1939, y2 + 100, oxD + 2119, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1939, y2 + 2200, oxD + 2119, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    for zp in (380, 680, 980, 1280, 1580, 1880):
        r.linia((oxD + 1950, y2 + zp), (oxD + 2108, y2 + zp), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    r.wielokat(box(oxD + 1984, y2 + 1055, oxD + 2074, y2 + 1216), 'E-STEROWANIE', lineweight=25)      # P-331: ramka pionowa TR2, osie +1100 i +1171
    for zk in (1100, 1171):
        r.wielokat(box(oxD + 2001.5, y2 + zk - 27.5, oxD + 2056.5, y2 + zk + 27.5), 'E-STEROWANIE', lineweight=13)
        r.linia((oxD + 2029, y2 + zk - 27.5), (oxD + 2029, y2 + zk + 27.5), 'E-STEROWANIE', lineweight=13)
        r.linia((oxD + 2001.5, y2 + zk), (oxD + 2056.5, y2 + zk), 'E-STEROWANIE', lineweight=9)
    r.tekst('KL25', (oxD + 2029, y2 + 1240), 1.05, sc, 'BC', 'E-STEROWANIE', gr=True, tlo=True)
    r.tekst('6 półek P', (oxD + 2029, y2 + 1650), 0.95, sc, 'MC', 'X-OPISY', rot=90, tlo=True)
    # KB-4 Piekarnik 600
    r.wielokat(box(oxD + 2119, y2 + 100, oxD + 2719, y2 + 495), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, y2 + 495, oxD + 2719, y2 + 890), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxD + 2124, y2 + 910, oxD + 2714, y2 + 1505), (56, 58, 62), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 2124, y2 + 910, oxD + 2714, y2 + 1505), 'W-AGD', lineweight=25)
    _mtekst(r, 'PIEKARNIK\n600', (oxD + 2419, y2 + 1210), 1.3, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD + 2119, y2 + 1505, oxD + 2719, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, y2 + 2200, oxD + 2719, y2 + 2780), 'W-ZABUDOWA', lineweight=25)

    r.wymiary([oxD, oxD + 469, oxD + 938, oxD + 1179, oxD + 1438, oxD + 1939, oxD + 2119, oxD + 2719], y2 - 210, sc, 'x', y2, 'mm', strona=-1)
    r.wymiary([y2, y2 + 100, y2 + 910, y2 + 1505, y2 + 2200, y2 + 2780], oxD + 2900, sc, 'y', oxD + 2719, 'mm', strona=-1)
    r.tekst('WIDOK D — FRONTY KUCHNI KB (45+45 | 50+50 PIVOT L | 18 KL25 | 60)', (oxD + 1360, y2 + 2970), 1.68, sc, 'MC', 'X-OPISY', gr=True)

    tab_w = [
        ('Widok A — PE', 'Blat B1 181×60 (+91) na AGD; pod nim chłodziarka SE + ciągła półka PB-U (zero przegród NE); wyżej 4 długie półki 181 cm (+152/+181/+210/+239) z LED Sp2a po całości.'),
        ('Widok B — PW', 'Blat B1 181×50 (+91): mikrofalówka na blacie + GN29 (+110); pod blatem PB-U (otwarty róg NW); 4 długie półki 181 cm z LED Sp2c po całości.'),
        ('Widok C — O11', 'Blat U na całej szerokości 257 cm (pusty przed oknem); pod spodem 4 skrzynki na warzywa + półka PB-U; nad oknem 2 ciągłe półki U (+210/+239) + LED Sp2b po całości.'),
        ('Widok E — Płd.', 'Otwór D4 80×222 cm (wg PB); wewnątrz spiżarni dyskretny KL-Sp 13,5 cm od progu; gładka ściana za lodówką bez półeczek i bez pionu S1.'),
        ('Widok D — KB', 'Fronty F4 bez blendy przy lodówce: 45+45 (19+19) | 50+50 pivot L (6 półek L za ogonem) | 18 panel z JEDYNYM KL25 kaszmirowym (+ 6 półek P w przejściu) | 60 piekarnik | gładki ZS-0.'),
    ]
    r.tabela(404, 204, [('Widok', 28), ('Wytyczne stolarskie (Spiżarnia 1.13 v7)', 152)], tab_w, h=1.65, pad=0.65, tytul='ZESTAWIENIE ROZWINIĘĆ (A–E)')

    out_path = OUT_DXF / 'F-1.13_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3A: ELEKTRYKA I SMART HOME 1.13 (V7)
def build_elektryka_113():
    sc = 20
    r = Rys(
        'A2',
        'IE-1.13',
        '1.13 Spiżarnia — Instalacja elektryczna, oświetlenie i Smart Home (v7)',
        'Skala 1:20 • zwymiarowane osie punktów v7 • LED Sp2a/b/c po całości nad blatem U • KL-Sp wewnątrz spiżarni (Cat.6 C484) • KL25 kaszmir na KB-3 • CZ4 poza Poz-0.5',
        'Instalacje elektryczne i Smart Home',
        '1:20',
        m,
        stadium='PROJEKT WYKONAWCZY V7 — ELEKTRYKA / SH',
    )
    r.rzutnia(22, 74, 326, 324, (5200, -8300), sc)
    r.polnoc(336, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=False)
    _draw_el_overlay_113(r, sc, mode='elektryka', include_vent=False)

    W = r.wymiary
    W([3735, 4035, 4750, 4945, 5790, 6005, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-8825, -8180, -7920, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)
    W([-8825, -8120, -7820, -7235, -7015], 2960, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA SYMBOLI ELEKTRYCZNYCH I SMART HOME (1.13 V7):', 22, 61, 2.0, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawa sufitowa liniowa LED Sp1 natynkowa (4000 K, strop +2,80 m, P-229, oś x=4945)', 22, 54),
        ('O-LED', 'Profile LED 24 V po całości nad blatem U: Sp2a (E 177 cm), Sp2b (N 185 cm nad O11), Sp2c (W 177 cm) → IO1.DO06', 22, 47),
        ('E-GNIAZDO', 'Gniazda 230 V: GN29 (blat W h+1100, Q27), GN28 (AirFryer NE, Q26), GN83 (blat E, Q26), GN27 (chłodziarka SE h+460, Q08)', 22, 40),
        ('E-STEROWANIE', 'Przyciski SELV 24 V: KL-Sp wewnątrz spiżarni 13,5 cm od D4 (Cat.6 C484, P-234) + KL25 kaszmirowy na panelu KB-3 (jedyny w kuchni)', 22, 33),
        ('T-AUTOMATYKA', 'Czujnik obecności CZ4 natynkowy (y=-8120, poza podciągiem Poz-0.5, P-229) + czujka ciepła SATEL DET03 (Z30)', 22, 26),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.7)

    pk = _pk_113()
    order = ['Sp1', 'Sp2a', 'Sp2b', 'Sp2c', 'CZ4', 'KL-Sp', 'DET03', 'GN29', 'GN28', 'GN83', 'GN27']
    short_d = {
        'Sp1': 'Oprawa liniowa LED 4000 K natynkowa (P-229, oś x=4945)',
        'Sp2a': 'Profil LED 24 V po całej długości półki wsch. PE1 (177 cm)',
        'Sp2b': 'Profil LED 24 V po całej szerokości półki U nad O11 (185 cm)',
        'Sp2c': 'Profil LED 24 V po całej długości półki zach. PW1 (177 cm)',
        'CZ4': 'Czujnik obecności mmWave 24 V natynkowy (y=-8120, poza Poz-0.5)',
        'KL-Sp': 'Przycisk 1-klaw. 24 V wewnątrz spiżarni 13,5 cm od D4 (Cat.6 C484)',
        'DET03': 'Czujka ciepła SATEL natynkowa (P-229, oś x=4945, strefa AGD)',
        'GN29': 'Gniazdo 2×2P+Z nad blatem zach. za mikrofalówką (+1100, Q27)',
        'GN28': 'Gniazdo 2×2P+Z nad blatem wsch. (róg NE): AirFryer (Q26)',
        'GN83': 'Gniazdo 2×2P+Z nad blatem wsch.: opiekacz, blender, robot',
        'GN27': 'Gniazdo 1×2P+Z na ścianie wsch. za otwartą półką PB-U (chłodziarka SE)',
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
        [('ID', 15), ('h mm', 13), ('Rozdz.', 14), ('Obwód', 22), ('Moduł / kanał', 36), ('Funkcja i lokalizacja (v7)', 128)],
        rows, h=1.72, pad=0.60, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH I SMART HOME — SPIŻARNIA 1.13 (V7)'
    )
    uw_e = (
        'KOORDYNACJA Z ZABUDOWĄ V7, STROPEM I OBWODAMI:\n'
        '1. Mikrofalówka na blacie zach. (RA-Q27, GN29 h+1100) i AirFryer w rogu NE (RA-Q26, GN28) pracują na dwóch niezależnych obwodach B16.\n'
        '2. Od strony kuchni jedyny włącznik KL25 (kaszmirowy F4, x=5790, y=-9615) na panelu KB-3, ramka pionowa 90 × 161, puszki +1100 i +1171, C417 i C508 w kanale panelu od strony drzwi, min. 100 mm od piekarnika (P-331). Przycisk spiżarni KL-Sp (Cat.6 C484, P-234) wewnątrz spiżarni (x=4750, y=-8825), równolegle z CZ4 (IO1.DI09).\n'
        '3. Montaż natynkowy Sp1, CZ4 i DET03 na pełnym stropie żelbetowym +2,80 m (bez sufitu podwieszanego, P-229). Oś CZ4 na y=-8120 (15 cm czystego luzu od podciągu Poz-0.5).\n'
        '4. Trzy ciągłe profile LED 24 V (Sp2a + Sp2b + Sp2c = ~5,4 mb, 4000 K) z jednego zasilacza 60 W na górnej półce nad O11, przy Sp2b, w osłonie z otworami. Zasilacz włącza IO1.DO06 (RA-Q02), 24 V do Sp2a i Sp2c pod półkami. Arkusze sanitarne: CO-1.13 i IS-1.13_K1.'
    )
    r.pakapit(uw_e, 356, y_t - 5, 228, 1.82)

    out_path = OUT_DXF / 'IE-1.13_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_113()
    f2 = build_rozwiniecia_113()
    f3 = build_elektryka_113()
    print(f'CAD SPIZARNIA V7 OK:\n  {f1}\n  {f2}\n  {f3}')
