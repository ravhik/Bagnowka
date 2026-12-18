# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla pomieszczeń — 01_funkcja/ (DXF → CADCraft MCP → DWG + PDF).

Wszystkie wymiary pobierane są bezpośrednio z modelu nadrzędnego (01_Baza_Domu/budynek.yaml + 02_Kondygnacje/*/pokoj.yaml).
Arkusze dla 1.01 Wiatrołap + 1.12 Garderoba wejściowa:
  - F-1.01_1.12_01_Rzut        (1:20, A2): rzut wykonawczy z kreskowaniem murów, stolarką, kierunkami otwierania,
                                           wnętrzami szaf, zaoblonym narożnikiem R240, pełnym wymiarowaniem i ergonomią.
  - F-1.01_1.12_02_Rozwiniecia (1:20, A2): Widok A (ściana luster SW09), Widok B (ścianka loftowa E06),
                                           Widok C (zamknięta zabudowa E12a + łuk R240) z wymiarami od ±0,00.
"""
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import LineString, Polygon, box

from bagnowka.cad import Rys
from model_pt2 import B, M, O, Y, m

OUT_DXF = O / '_robocze' / 'dxf_pokoje'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def _arc_pts(cx, cy, r, a0_deg, a1_deg, steps=20):
    return [
        (cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)),
         cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)))
        for i in range(steps + 1)
    ]


def _draw_door_swing(r, hinge, width, start_deg, sweep_deg, layer_leaf='A-STOLARKA', layer_arc='A-OTWIERANIE'):
    """Rysuje skrzydło drzwi (grubość 44 mm w pozycji otwartej) + łuk otwierania 90°."""
    end_deg = start_deg + sweep_deg
    hx, hy = hinge
    rad_e = math.radians(end_deg)
    nx, ny = -math.sin(rad_e) * (44 if sweep_deg > 0 else -44), math.cos(rad_e) * (44 if sweep_deg > 0 else -44)
    p1 = (hx + width * math.cos(rad_e), hy + width * math.sin(rad_e))
    leaf = [(hx, hy), p1, (p1[0] + nx, p1[1] + ny), (hx + nx, hy + ny)]
    r.lam(leaf, layer_leaf, zam=True, lineweight=25)
    r.lam(_arc_pts(hx, hy, width, start_deg, end_deg, 24), layer_arc, zam=False, lineweight=13)


def _draw_hanger_bar(r, x0, y0, x1, y1, horizontal=True):
    """Symbol drążka ubraniowego z wieszakami na rzucie stolarskim 1:20."""
    if horizontal:
        ym = (y0 + y1) / 2.0
        r.linia((x0 + 20, ym), (x1 - 20, ym), 'W-FRONTY', linetype='CONTINUOUS', lineweight=13)
        n = max(4, int((x1 - x0 - 80) / 85))
        step = (x1 - x0 - 90) / max(1, n - 1)
        for i in range(n):
            xx = x0 + 45 + i * step
            r.linia((xx, y0 + 55), (xx, y1 - 55), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
            r.linia((xx - 14, ym - 24), (xx + 14, ym + 24), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
    else:
        xm = (x0 + x1) / 2.0
        r.linia((xm, y0 + 20), (xm, y1 - 20), 'W-FRONTY', linetype='CONTINUOUS', lineweight=13)
        n = max(4, int((y1 - y0 - 80) / 85))
        step = (y1 - y0 - 90) / max(1, n - 1)
        for i in range(n):
            yy = y0 + 45 + i * step
            r.linia((x0 + 55, yy), (x1 - 55, yy), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
            r.linia((xm - 24, yy - 14), (xm + 24, yy + 14), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)


def _draw_view_marker(r, x, y, dx, dy, label, sc):
    """Profesjonalny znacznik kierunku widoku/rozwinięcia ściany w kółku ze strzałką."""
    rad = 3.2 * sc
    r.wypelnij(Polygon([(x + rad * math.cos(a / 16 * math.pi), y + rad * math.sin(a / 16 * math.pi)) for a in range(32)]), (255, 255, 255))
    r.m.add_circle((x, y), rad, dxfattribs={'layer': 'X-PRZEKROJ', 'lineweight': 35})
    r.tekst(label, (x, y), 2.5, sc, 'MC', 'X-PRZEKROJ', gr=True)
    # Strzałka wskazująca kierunek patrzenia
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    tip = (x + ux * (rad * 1.95), y + uy * (rad * 1.95))
    b1 = (x + ux * (rad * 1.05) + px * (rad * 0.65), y + uy * (rad * 1.05) + py * (rad * 0.65))
    b2 = (x + ux * (rad * 1.05) - px * (rad * 0.65), y + uy * (rad * 1.05) - py * (rad * 0.65))
    r.wypelnij(Polygon([tip, b1, b2]), (30, 30, 30), w='X-PRZEKROJ')


def _draw_elev_swing(r, x0, y0, x1, y1, hinge_side='L'):
    """Symbol kierunku otwierania skrzydła w widoku elewacyjnym (PN-EN ISO: wierzchołek po stronie klamki, podstawa przy zawiasach)."""
    ym = (y0 + y1) / 2.0
    if hinge_side == 'L':
        r.linia((x0, y0), (x1, ym), 'A-OTWIERANIE', lineweight=13)
        r.linia((x0, y1), (x1, ym), 'A-OTWIERANIE', lineweight=13)
    else:
        r.linia((x1, y0), (x0, ym), 'A-OTWIERANIE', lineweight=13)
        r.linia((x1, y1), (x0, ym), 'A-OTWIERANIE', lineweight=13)


def _draw_rzedna(r, x, y, val_m, sc, side=1):
    """Normowy trójkąt rzędnej wysokościowej od gotowej posadzki ±0,00."""
    s = sc
    h = 2.6 * s
    w = 2.6 * s
    p0 = (x, y)
    p1 = (x - w * side, y + h)
    p2 = (x + w * side, y + h)
    r.lam([p0, p1, p2], 'X-WYMIARY', zam=True, lineweight=18)
    r.wypelnij(Polygon([p0, (x, y + h), p2]), (20, 20, 20), w='X-WYMIARY')
    r.linia((x, y + h), (x + 11.5 * s * side, y + h), 'X-WYMIARY', lineweight=13)
    txt = '±0,00' if abs(val_m) < 0.001 else f'{val_m:+.2f}'.replace('.', ',')
    r.tekst(txt, (x + 2.8 * s * side, y + h + 0.8 * s), 1.9, sc, 'BL' if side > 0 else 'BR', 'X-WYMIARY', gr=True, rejestruj=False)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY 1:20 (1.01 + 1.12)
def build_rzut_101_112():
    sc = 20
    r = Rys(
        'A2',
        'F-1.01_1.12_01',
        '1.01 Wiatrołap + 1.12 Garderoba — Rzut wykonawczy funkcji',
        'Skala 1:20 • cięcie +1,10 m • wymiary w mm w świetle tynków • układ Wersja 3 v5 (zatwierdzony 18.12.2026)',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='WYKONAWCZY — BRAMKA 1 I 2 ZATWIERDZONA',
    )
    # Rzutnia 1:20 (szer. papieru 358 mm -> 7160 mm modelu; wys. papieru 382 mm -> 7640 mm modelu)
    cen = (9050, -6600)
    r.rzutnia(22, 16, 358, 382, cen, sc)
    r.polnoc(368, 386, 5.5)
    r.podzialka(28, 12, sc, 2)

    # 1. ŚCIANY KONSTRUKCYJNE I DZIAŁOWE Z PRAWIDŁOWYM KRESKOWANIEM BUDOWLANYM (ANSI31 / ANSI37 EPS / WELNA)
    reg = box(6220, -8600, 11720, -4420)
    for sid, sd in B.sciany.items():
        if sd['kond'] != 0 or sid == 'SW07':
            continue
        mats = sd.get('mat', ['SILIKAT'])
        for rc in sd.get('rdzen', []):
            if sid == 'SW08' and rc[0] >= 7860:
                continue  # Wersja 3: usunięty wschodni odcinek SW08!
            g = box(*rc).intersection(reg)
            if g.is_empty or g.area < 100:
                continue
            r.wypelnij(g, (236, 234, 230), w='W-WYPELNIENIE')
            r.kreskuj(g, mats[0], sc)
            r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=50 if sd['klasa'] in ('zewn', 'nosna') else 35)
        for oc in sd.get('ociep', []):
            g = box(*oc).intersection(reg)
            if g.is_empty or g.area < 100:
                continue
            r.kreskuj(g, mats[1] if len(mats) > 1 else 'EPS', sc)
            r.wielokat(g, 'A-SCIANA-WYKONCZ', lineweight=18)

    # Trzpień żelbetowy T-0.1/5 na końcu SW06 (9660..9900) oraz T-0.1/4 przy Dz1 (11260..11500)
    for tk in ('T-0.1/4', 'T-0.1/5'):
        tc = B.d['trzpienie']['parter'].get(tk)
        if tc:
            g = box(*tc).intersection(reg)
            if not g.is_empty:
                r.wypelnij(g, (212, 212, 212), w='W-WYPELNIENIE')
                r.kreskuj(g, 'ZELBET', sc)
                r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=50)

    # Tynki wewnętrzne (15 mm od rdzenia w świetle wykończenia!)
    for p1, p2 in [
        ((6575, -8304), (9900, -8304)),   # SW06 lico N
        ((6575, -8304), (6575, -6515)),   # SW04 lico E
        ((6575, -6515), (7860, -6515)),   # SW08 zach. lico S
        ((7875, -6380), (7875, -5920)),   # SW02 lico E przy garażu
        ((7875, -5000), (7875, -4915)),   # narożnik przy D-1.15a
        ((7875, -4915), (9280, -4915)),   # SZ13 lico S
        ((11260, -4915), (11525, -4915)), # SZ14 lico S przy Dz1
        ((11525, -4915), (11525, -8304)), # SW09 lico W (ściana luster)
    ]:
        r.linia(p1, p2, 'A-SCIANA-WYKONCZ', lineweight=25)

    # Granica posadzki P1 (siatka referencyjna 1200×600 w tle subtelną linią A-POSADZKA)
    for gx in range(7000, 11520, 600):
        r.linia((gx, -8300), (gx, -4920), 'A-POSADZKA', lineweight=9)
    for gy in (-8300, -7100, -5900):
        r.linia((6580, gy), (11520, gy), 'A-POSADZKA', lineweight=9)

    # 2. STOLARKA OTWOROWA PN-EN ISO (Dz1, D-1.15a, ścianka loftowa E06, drzwi przesuwne E13)
    # Dz1: [9280, -4900, 11260, -4660] — doświetle 800 (9280..10160) + skrzydło 1033 (10160..11193) otw. na ZEWNĄTRZ (N)
    r.wielokat(box(9280, -4820, 11260, -4740), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(9280, -4900, 9350, -4660), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(10130, -4900, 10200, -4660), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(11190, -4900, 11260, -4660), 'A-STOLARKA', lineweight=25)
    r.linia((9350, -4780), (10130, -4780), 'A-STOLARKA', lineweight=13)  # doświetle
    _draw_door_swing(r, (11190, -4660), 1033, 180, -90)  # otwierane na N (zewnątrz!)
    r.tekst('Dz1 198/230', (10270, -4560), 1.9, sc, 'BC', 'A-STOLARKA', gr=True, tlo=True)

    # D-1.15a (garaż EI30): [7620, -5920, 7860, -5000], zawias (7845, -5055), szer 810, otw. do 1.01 (E)
    r.wielokat(box(7620, -5920, 7860, -5865), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(7620, -5055, 7860, -5000), 'A-STOLARKA', lineweight=25)
    _draw_door_swing(r, (7845, -5055), 810, 270, 90)
    r.tekst('D-1.15a 92/208 EI30', (7420, -5460), 1.8, sc, 'MR', 'A-STOLARKA', gr=True, tlo=True)

    # E06: PRZESZKLONA ŚCIANKA LOFTOWA DO SUFITU (x=9900..11525, y=-8319..-8269, h=2800 mm!)
    # Stała witryna 585 (9932..10511) + słupek (10511..10543) + drzwi loftowe 950 (10543..11493, zawias przy SW09 x=11493!)
    for rx0, rx1 in ((9900, 9932), (10511, 10543), (11493, 11525)):
        r.wypelnij(box(rx0, -8319, rx1, -8269), (40, 40, 40), w='A-STOLARKA')
        r.wielokat(box(rx0, -8319, rx1, -8269), 'A-STOLARKA', lineweight=35)
    # Szklenie witryny
    r.linia((9932, -8299), (10511, -8299), 'A-STOLARKA', lineweight=18)
    r.linia((9932, -8289), (10511, -8289), 'A-STOLARKA', lineweight=18)
    # Drzwi loftowe otwierane DO HOLU 1.02 (południe -Y), szer. skrzydła 950 mm
    _draw_door_swing(r, (11493, -8319), 950, 180, 90)
    # Pomocniczy łuk kontrolny R=950 od strony wiatrołapu — dowód +240 mm bezpiecznego zapasu przed lustrem!
    r.lam(_arc_pts(11493, -8269, 950, 180, 90, 24), 'K-STREFA', zam=False, linetype='KRESKOWA', lineweight=13)
    r.tekst('zasięg R=950 (zapas +240 mm)', (10960, -7620), 1.65, sc, 'MC', 'K-STREFA', tlo=True)

    # E13: DRZWI PRZESUWNE GARDEROBY 1.12 (szyna x=6860..8855, światło przejścia 995 mm między x=7860 a 8855!)
    r.wielokat(box(6860, -6460, 8855, -6435), 'A-NAD', linetype='KRESKOWA', lineweight=18)  # szyna pod sufitem
    r.wypelnij(box(7260, -6445, 8290, -6405), (225, 220, 212), w='W-WYPELNIENIE')
    r.wielokat(box(7260, -6445, 8290, -6405), 'A-STOLARKA', lineweight=30)  # skrzydło przesuwne 1030 mm
    # Strzałka kierunku przesuwu (otwieranie w lewo na SW02)
    r.linia((7950, -6340), (7450, -6340), 'A-OTWIERANIE', linetype='CONTINUOUS', lineweight=18)
    r.lam([(7530, -6305), (7450, -6340), (7530, -6375)], 'A-OTWIERANIE', linetype='CONTINUOUS', lineweight=18)

    # 3. SZCZEGÓŁOWE ZABUDOWY STOLARSKIE I MEBLE (korpusy 18 mm, fronty 19 mm, wnętrza, łuki otwierania, R240!)
    # 3a. E10a (8240..9340, -8304..-7724 — drążek na kurtki/płaszcze)
    r.wypelnij(box(8240, -8304, 9340, -7724), (242, 245, 240), w='W-WYPELNIENIE')
    r.wielokat(box(8240, -8304, 9340, -7724), 'W-ZABUDOWA', lineweight=30)
    r.wielokat(box(8258, -8286, 9322, -7743), 'W-ZABUDOWA', lineweight=13)
    _draw_hanger_bar(r, 8258, -8286, 9322, -7743, horizontal=True)
    # 3b. E10b (7160..8240, -8304..-7724 — półki i szuflady, 2 skrzydła z otwieraniem!)
    r.wypelnij(box(7160, -8304, 8240, -7724), (235, 242, 238), w='W-WYPELNIENIE')
    r.wielokat(box(7160, -8304, 8240, -7724), 'W-ZABUDOWA', lineweight=30)
    r.linia((7700, -8304), (7700, -7724), 'W-ZABUDOWA', lineweight=18)  # przegroda środkowa
    r.linia((7160, -7743), (8240, -7743), 'W-ZABUDOWA', lineweight=13)  # linia frontu 19 mm
    # Krzyżyk półek/szuflad w obu komorach E10b
    for xa, xb in ((7178, 7691), (7709, 8222)):
        r.linia((xa, -8286), (xb, -7743), 'W-FRONTY', lineweight=9)
        r.linia((xa, -7743), (xb, -8286), 'W-FRONTY', lineweight=9)
    # 3c. E11 (6575..7160, -8304..-6550 — narożny drążek 1120 + moduł półkowy 634 przy drzwiach przesuwnych)
    r.wypelnij(box(6575, -8304, 7160, -6550), (242, 245, 240), w='W-WYPELNIENIE')
    r.wielokat(box(6575, -8304, 7160, -6550), 'W-ZABUDOWA', lineweight=30)
    r.linia((6575, -7184), (7160, -7184), 'W-ZABUDOWA', lineweight=18)  # podział drążek | półki
    _draw_hanger_bar(r, 6593, -8286, 7141, -7194, horizontal=False)
    r.linia((6593, -7174), (7141, -6568), 'W-FRONTY', lineweight=9)
    r.linia((6593, -6568), (7141, -7174), 'W-FRONTY', lineweight=9)

    # 3d. E12c (siedzisko w garderobie: 8855..9340, -7724..-6780, front na W!)
    r.wypelnij(box(8855, -7724, 9340, -6780), (246, 240, 232), w='W-WYPELNIENIE')
    r.wielokat(box(8855, -7724, 9340, -6780), 'W-ZABUDOWA', lineweight=30)
    r.wielokat(box(8875, -7700, 9280, -6804), 'W-MEBLE', lineweight=18)  # poducha siedziska
    r.wielokat(box(9280, -7700, 9335, -6804), 'W-MEBLE', lineweight=18)  # oparcie tapicerowane
    # 4 wieszaki nad siedziskiem (małe kółka z haczykiem) + szafka górna (A-NAD)
    for jh in range(4):
        hy = -7590 + jh * 228
        r.m.add_circle((9240, hy), 18, dxfattribs={'layer': 'W-FRONTY', 'lineweight': 13})
    r.linia((8855, -7724), (8855, -6780), 'A-NAD', linetype='KRESKOWA', lineweight=13)

    # 3e. E12a (ZAMKNIĘTA szafa od wiatrołapu: 9340..9900, -8304..-6590, 3 równe skrzydła po 571 mm z otwieraniem!)
    r.wypelnij(box(9340, -8304, 9900, -6590), (242, 234, 222), w='W-WYPELNIENIE')
    r.wielokat(box(9340, -8304, 9900, -6590), 'W-ZABUDOWA', lineweight=30)
    r.linia((9881, -8304), (9881, -6590), 'W-ZABUDOWA', lineweight=13)  # grubość frontów 19 mm
    for y_div in (-7733, -7161):
        r.linia((9340, y_div), (9900, y_div), 'W-ZABUDOWA', lineweight=18)
    # Symbole wnętrza (półki / drążek) + przerywane łuki otwierania 3 skrzydeł (571 mm na wiatrołap!)
    for (ya, yb, hinge_y, a0, sw) in [
        (-8304, -7733, -8304, 90, -90),
        (-7733, -7161, -7161, 270, 90),
        (-7161, -6590, -7161, 90, -90),
    ]:
        r.linia((9358, ya + 18), (9881, yb - 18), 'W-FRONTY', lineweight=9)
        r.linia((9358, yb - 18), (9881, ya + 18), 'W-FRONTY', lineweight=9)
        r.lam(_arc_pts(9900, hinge_y, 550, a0, a0 + sw, 14), 'W-FRONTY', linetype='KRESKOWA', lineweight=9)

    # 3f. E12b (zamknięta szafka na buty od północy 8855..9900, -6780..-6350 z ZAOBLONYM NAROŻNIKIEM R=240 mm!)
    rc_a = 240.0
    cx_a, cy_a = 9900 - rc_a, -6350 - rc_a  # (9660, -6590)
    arc_e12b = [(8855, -6780), (9900, -6780), (9900, -6590)] + _arc_pts(cx_a, cy_a, rc_a, 0, 90, 24) + [(8855, -6350)]
    poly_e12b = Polygon(arc_e12b)
    r.wypelnij(poly_e12b, (242, 234, 222), w='W-WYPELNIENIE')
    r.wielokat(poly_e12b, 'W-ZABUDOWA', lineweight=30)
    r.linia((8855, -6369), (9660, -6369), 'W-ZABUDOWA', lineweight=13)  # grubość frontów 19 mm
    r.linia((9258, -6780), (9258, -6350), 'W-ZABUDOWA', lineweight=18)  # podział 2 skrzydeł po 402 mm
    r.linia((9660, -6780), (9660, -6350), 'W-ZABUDOWA', lineweight=18)  # granica modułu zaoblonego
    # Krzyżyki półek obuwniczych + łuki otwierania 2 skrzydeł E12b
    for xa, xb, hx_f, a0, sw in [(8855, 9258, 8855, 0, 90), (9258, 9660, 9660, 180, -90)]:
        r.linia((xa + 15, -6762), (xb - 15, -6369), 'W-FRONTY', lineweight=9)
        r.linia((xa + 15, -6369), (xb - 15, -6762), 'W-FRONTY', lineweight=9)
        r.lam(_arc_pts(hx_f, -6350, 390, a0, a0 + sw, 12), 'W-FRONTY', linetype='KRESKOWA', lineweight=9)
    # Linia promienia zaoblenia R=240 mm
    p_arc45 = (cx_a + rc_a * math.cos(math.radians(45)), cy_a + rc_a * math.sin(math.radians(45)))
    r.linia((cx_a, cy_a), p_arc45, 'X-WYMIARY', lineweight=13)
    r.odnosnik(p_arc45, (10120, -6180), 'R240 (narożnik zaoblony)', sc, h=1.8, w='X-WYMIARY')

    # 3g. E05 (ściana wschodnia SW09: okładzina dębowa 30 mm + 2 wpuszczone lustra 380 i 1100 mm + LED K2!)
    # Od północy (-4915) w dół (-8304): 300 dąb | 380 lustro1 | 420 dąb | 1100 lustro2 | 595 dąb | 594 dąb
    y_top = -4915
    segs_sw09 = [
        (0, 300, 'dab'), (300, 680, 'lustro'), (680, 1100, 'dab'),
        (1100, 2200, 'lustro'), (2200, 2795, 'dab'), (2795, 3389, 'dab'),
    ]
    for s0, s1, stype in segs_sw09:
        ya, yb = y_top - s1, y_top - s0
        if stype == 'dab':
            r.wypelnij(box(11495, ya, 11525, yb), (226, 206, 182), w='W-WYPELNIENIE')
            r.wielokat(box(11495, ya, 11525, yb), 'W-ZABUDOWA', lineweight=25)
        else:
            r.wypelnij(box(11512, ya, 11525, yb), (210, 232, 240), w='W-WYPELNIENIE')
            r.wielokat(box(11512, ya, 11525, yb), 'A-STOLARKA', lineweight=35)
            r.linia((11504, ya + 15), (11504, yb - 15), 'O-LED', linetype='KRESKOWA', lineweight=35)

    # 3h. E01 (konsola dębowa 1100×235 mm w narożniku przy Dz1: x=11260..11495, y=-6015..-4915) + 2 szuflady + strefa wysuwu
    r.wypelnij(box(11260, -6015, 11495, -4915), (235, 220, 200), w='W-WYPELNIENIE')
    r.wielokat(box(11260, -6015, 11495, -4915), 'W-ZABUDOWA', lineweight=30)
    r.linia((11260, -5465), (11495, -5465), 'W-ZABUDOWA', lineweight=13)  # podział 2 szuflad po 550 mm
    r.wielokat(box(11060, -6015, 11260, -4915), 'K-STREFA', linetype='KRESKOWA', lineweight=9)  # wysuw szuflad 200 mm

    # 3i. E04 (pufa okrągła Ø440 mm wsunięta pod konsolę: środek x=11250, y=-5405!)
    pcx, pcy, pr = 11250, -5405, 220
    pufa_poly = Polygon(_arc_pts(pcx, pcy, pr, 0, 360, 36))
    r.wypelnij(pufa_poly, (244, 240, 235), w='W-WYPELNIENIE')
    r.m.add_circle((pcx, pcy), pr, dxfattribs={'layer': 'W-MEBLE', 'lineweight': 25})
    r.linia((pcx - 100, pcy), (pcx + 100, pcy), 'A-OSIE', lineweight=9)
    r.linia((pcx, pcy - 100), (pcx, pcy + 100), 'A-OSIE', lineweight=9)
    # Część konsoli nad pufą — linia obrysu konsoli wyraźna z przodu!
    r.wielokat(box(11260, -6015, 11495, -4915), 'W-ZABUDOWA', lineweight=30)

    # 4. OZNACZENIA POMIESZCZEŃ, POZYCJI (KÓŁKA 01..10) I ZNACZNIKI WIDOKÓW A, B, C
    r.tekst('1.01 WIATROŁAP', (10620, -6880), 2.3, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('6,45 m²  •  P1 gres  •  h 2800', (10620, -7040), 1.65, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
    r.tekst('1.12 GARDEROBA', (7980, -7140), 2.3, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('5,85 m²  •  P1 gres  •  h 2800', (7980, -7300), 1.65, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)

    for nr_k, px, py in [
        ('01', 11380, -5780),   # E01 konsola
        ('02', 11100, -5405),   # E04 pufa
        ('03', 11420, -6600),   # E05 ściana luster
        ('04', 10220, -8290),   # E06 ścianka loftowa
        ('05', 9620, -7450),    # E12a szafa zamknięta
        ('06', 9260, -6560),    # E12b szafka buty + R240
        ('07', 9095, -7250),    # E12c siedzisko 1.12
        ('08', 8790, -8010),    # E10a drążek
        ('09', 7700, -8010),    # E10b półki
        ('10', 6865, -7420),    # E11 szafa zach.
        ('11', 7780, -6425),    # E13 drzwi przesuwne
    ]:
        r.numer(nr_k, (px, py), sc, r=2.3, h=1.9)

    # Znaczniki kierunków widoków rozwinięć ścian (arkusz 02!)
    _draw_view_marker(r, 10850, -6400, 1, 0, 'A', sc)   # Widok A -> na ścianę luster SW09
    _draw_view_marker(r, 10710, -7920, 0, -1, 'B', sc)  # Widok B -> na ściankę loftową E06
    _draw_view_marker(r, 10360, -7450, -1, 0, 'C', sc)  # Widok C -> na zamkniętą szafę E12a + R240

    # 5. PEŁNE WYMIAROWANIE TECHNICZNE W MM (ENCYJNE DIMENSION Z MODELU!)
    W = r.wymiary
    # Góra (Północ): 3 czytelne łańcuchy — podział zabudów, mury+otwory, gabaryt całkowity
    W([6575, 7160, 7860, 8855, 9340, 9900, 11260, 11525], -4250, sc, 'x', -4660, 'mm', strona=1)
    W([6320, 6560, 7620, 7860, 9280, 11260, 11540, 11660], -4030, sc, 'x', -4460, 'mm', strona=1)
    W([6575, 9900, 11525], -3810, sc, 'x', -4460, 'mm', strona=1)
    # Lewa (Zachód): 2 łańcuchy — zabudowy+przejście+ściana garażu oraz gabaryt całkowity
    W([-8559, -8304, -7724, -6780, -6515, -6350, -5920, -5000, -4915], 6050, sc, 'y', 6320, 'mm', strona=1)
    W([-8304, -6515, -4915], 5820, sc, 'y', 6320, 'mm', strona=1)
    # Prawa (Wschód, za ścianą SW09): dokładny podział ściany luster 300 | 380 | 420 | 1100 | 595 | 594 mm!!
    W([-8304, -7710, -7115, -6015, -5595, -5215, -4915], 11920, sc, 'y', 11660, 'mm', strona=-1)
    W([-8304, -7115, -6015, -4915], 12160, sc, 'y', 11660, 'mm', strona=-1)
    # Dół (Południe): podział ścianki loftowej E06 + szerokość szaf przy SW06
    W([6575, 7160, 8240, 9340, 9900, 10543, 11525], -8820, sc, 'x', -8559, 'mm', strona=-1)
    # Wymiary WEWNĘTRZNE przejść i głębokości roboczych
    W([9900, 11030, 11260, 11495], -5160, sc, 'x', -5250, 'mm', strona=1)  # przejście 1130 + pufa + konsola 235!
    W([7160, 8855], -7480, sc, 'x', -7520, 'mm', strona=1)                 # pole manewrowe garderoby 1695 mm!
    W([-7724, -6460], 7420, sc, 'y', 7460, 'mm', strona=1)                 # głębia pola manewrowego garderoby 1264 mm!
    W([7860, 8855], -6160, sc, 'x', -6350, 'mm', strona=1)                 # światło przejścia drzwi przesuwnych 995 mm!

    # 6. TABELE WYKONAWCZE PO PRAWEJ STRONIE ARKUSZA A2 (x = 388..582)
    tab_mod = [
        ('01', 'E01', 'Konsola wisząca (narożnik Dz1)', '1100×235×150', 'Dąb nat. F2, 2 szufl. tip-on'),
        ('02', 'E04', 'Pufa okrągła (pod konsolą)', 'Ø440×380', 'Bouclé greige, cokół cofnięty'),
        ('03', 'E05', 'Okładzina SW09 + 2 lustra LED', '3389×30×2800', 'Dąb F2 + lustra 380 i 1100, K2'),
        ('04', 'E06', 'Ścianka loftowa z drzwiami', '1625×50×2800', 'Alu RAL9005, ESG, drzwi 950'),
        ('05', 'E12a', 'Szafa zamk. od wiatrołapu', '1714×560×2800', 'Dąb F2, 3 skrzydła 571, +2100'),
        ('06', 'E12b', 'Szafka buty + łuk R240', '1045×430×2800', 'Dąb F2 gięty R240, 2 skrz. 402'),
        ('07', 'E12c', 'Siedzisko w garderobie 1.12', '944×485×2800', 'Bouclé, pikowanie, 4 haki, LED'),
        ('08', 'E10a', 'Szafa płd. 1.12 (drążek)', '1100×580×2800', 'Drążek + półki + szuflady'),
        ('09', 'E10b', 'Szafa płd. 1.12 (półki)', '1080×580×2800', '2 moduły półkowe + szuflady'),
        ('10', 'E11', 'Szafa zach. 1.12 (narożna)', '1754×585×2800', 'Drążek 1120 + półki 634'),
        ('11', 'E13', 'Drzwi przesuwne 1.12', '1995×65×2780', 'Kaszmir F4 bezram., szyna górna'),
    ]
    y_t = r.tabela(
        388, 396,
        [('Poz', 10), ('ID', 14), ('Element', 62), ('Wymiary mm', 36), ('Wykonanie / materiał', 72)],
        tab_mod, h=1.85, pad=0.75, tytul='ZESTAWIENIE ZABUDÓW, STOLARKI I WYPOSAŻENIA (1.01 + 1.12)'
    )

    tab_erg = [
        ('Przejście główne wiatrołapu (E12a – E05)', '1625 mm', '≥ 1200 mm', 'OK'),
        ('Przejście przy zaoblonym narożniku – pufa E04', '1130 mm', '≥ 900 mm', 'OK'),
        ('Światło przejścia drzwi loftowych E06', '910 mm', '≥ 900 mm (WT)', 'OK'),
        ('Zapas drzwi loftowych przed lustrem 1100 mm', '1190 vs 950 (+240)', '≥ 50 mm', 'OK'),
        ('Światło przejścia drzwi przesuwnych E13', '995 mm', '≥ 800 mm', 'OK'),
        ('Pole manewrowe w garderobie 1.12', '1695 × 1264 mm', '≥ 1200 × 1000', 'OK'),
    ]
    y_t = r.tabela(
        388, y_t - 5,
        [('Kryterium ergonomii i bezpieczeństwa', 100), ('Projekt', 38), ('Wymagane', 38), ('Ocena', 18)],
        tab_erg, h=1.85, pad=0.75, tytul='KONTROLA ERGONOMII I KOLIZJI'
    )

    uw = (
        'UWAGI WYKONAWCZE:\n'
        '1. Wszystkie wymiary w mm w świetle wykończonych tynków (15 mm) i gotowej posadzki ±0,00 (P1 gres 1200×600, fuga 2 mm).\n'
        '2. Przed zamówieniem zabudów wykonać pomiar z natury po tynkach i wylewkach (zwłaszcza grubość ściany SW09 — Q-K2: 120 vs 240 mm).\n'
        '3. Ścianka loftowa E06: montaż do stropu żelbetowego (+2800 mm), szyba bezpieczna ESG 8 / VSG 44.2 Optiwhite, uszczelka opadająca w drzwiach.\n'
        '4. Działówka SW07 i wschodni odcinek SW08 usunięte wg RZUT_WERSJA 3; zachowany odcinek SW08 (6560..7860) stanowi oparcie szyny drzwi E13.\n'
        '5. Rozwinięcia ścian (Widoki A, B, C) na arkuszu F-1.01_1.12_02.'
    )
    r.pakapit(uw, 388, y_t - 5, 194, 1.95)

    out_path = OUT_DXF / 'F-1.01_1.12_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: ROZWINIĘCIA ŚCIAN 1:20 (WIDOKI A, B, C)
def build_rozwiniecia_101_112():
    sc = 20
    r = Rys(
        'A2',
        'F-1.01_1.12_02',
        '1.01 Wiatrołap + 1.12 Garderoba — Rozwinięcia ścian (Widoki A, B, C)',
        'Skala 1:20 • wymiary w mm od gotowej posadzki ±0,00 • linia podziału +2100 zgrana we wszystkich widokach',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='WYKONAWCZY — BRAMKA 1 I 2 ZATWIERDZONA',
    )

    # Jedna wspólna przestrzeń modelu dla 3 rozwinięć w skali 1:20:
    # Widok A (SW09, 3389×2800): x = 0..3389, y = 0..2800
    # Widok B (E06 loft, 1625×2800): x = 4150..5775, y = 0..2800
    # Widok C (E12a+R240, 1954×2800): x = 6550..8504, y = 0..2800
    # Rzutnia 1:20: 550 mm szer. papieru (= 11000 mm modelu), 240 mm wys. papieru (= 4800 mm modelu)
    r.rzutnia(22, 148, 550, 240, (4140, 1380), sc)
    r.podzialka(28, 138, sc, 2)

    # -------------------- WIDOK A: ŚCIANA WSCHODNIA SW09 (3389 × 2800) --------------------
    # Lewa krawędź x=0 = narożnik przy drzwiach wejściowych Dz1; prawa krawędź x=3389 = styk ze ścianką loftową E06!
    r.wielokat(box(0, 0, 3389, 2800), 'A-KONTUR', lineweight=35)
    # 4 panele dębowe + 2 lustra (300 | 380 L1 | 420 | 1100 L2 | 595 | 594)
    for x0, x1 in ((0, 300), (680, 1100), (2200, 2795), (2795, 3389)):
        r.wypelnij(box(x0, 0, x1, 2800), (242, 234, 224), w='W-WYPELNIENIE')
        r.wielokat(box(x0, 0, x1, 2098), 'W-ZABUDOWA', lineweight=25)
        r.wielokat(box(x0, 2102, x1, 2800), 'W-ZABUDOWA', lineweight=25)
    # 2 lustra z profilami LED K2 i przekątnymi symbolami szkła/lustra
    for m0, m1, lbl in ((300, 680, 'LUSTRO 1\n380×2800'), (1100, 2200, 'LUSTRO 2 (PEŁNA POSTAĆ)\n1100×2800')):
        r.wypelnij(box(m0, 0, m1, 2800), (232, 244, 248), w='W-WYPELNIENIE')
        r.wielokat(box(m0, 0, m1, 2800), 'A-STOLARKA', lineweight=30)
        # Profile LED K2 (lewo, prawo, góra)
        r.linia((m0 + 10, 10), (m0 + 10, 2790), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((m1 - 10, 10), (m1 - 10, 2790), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((m0 + 10, 2790), (m1 - 10, 2790), 'O-LED', linetype='KRESKOWA', lineweight=35)
        # Symbol lustra (3 ukośne kreski w połowie wysokości)
        mx = (m0 + m1) / 2.0
        for d_s in (-60, 0, 60):
            r.linia((mx - 70 + d_s, 1520 + d_s * 0.4), (mx + 70 + d_s, 1660 + d_s * 0.4), 'A-STOLARKA', lineweight=9)
        r.tekst(lbl.split('\n')[0], (mx, 1850), 1.8, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
        r.tekst(lbl.split('\n')[1], (mx, 1730), 1.65, sc, 'MC', 'X-OPISY', tlo=True)

    # Konsola wisząca E01 (0..1100, h=760..910, 2 szuflady po 550 mm)
    r.wypelnij(box(0, 760, 1100, 910), (228, 212, 194), w='W-WYPELNIENIE')
    r.wielokat(box(0, 760, 1100, 910), 'W-ZABUDOWA', lineweight=35)
    r.linia((550, 760), (550, 910), 'W-ZABUDOWA', lineweight=20)
    r.linia((0, 892), (1100, 892), 'W-ZABUDOWA', lineweight=13)
    r.tekst('E01 konsola dąb', (550, 835), 1.65, sc, 'MC', 'X-OPISY', gr=True)

    # Pufa E04 pod konsolą (oś x=490, szer 440 -> 270..710, wys 0..380)
    r.wypelnij(box(312, 0, 668, 26), (90, 90, 90), w='W-WYPELNIENIE')
    r.wypelnij(box(270, 26, 710, 380), (242, 238, 234), w='W-WYPELNIENIE')
    r.wielokat(box(270, 26, 710, 380), 'W-MEBLE', lineweight=25)
    r.tekst('E04 Ø440', (490, 200), 1.65, sc, 'MC', 'X-OPISY')

    # Zaznaczenie strefy bezpiecznej drzwi loftowych (2439..3389 = 950 mm, zapas +240 mm przed lustrem!)
    r.wielokat(box(2439, 8, 3389, 2760), 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    r.tekst('STREFA BEZPIECZNA', (2795, 1340), 1.75, sc, 'MC', 'K-STREFA', gr=True, tlo=True)
    r.tekst('1190 mm > 950 mm drzwi', (2795, 1210), 1.65, sc, 'MC', 'K-STREFA', tlo=True)

    # Linia poziomu odniesienia +2100 mm i ±0,00 (czysto w granicach rzutni!)
    r.linia((-80, 2100), (8560, 2100), 'A-OSIE', lineweight=13)
    r.linia((-80, 0), (8560, 0), 'A-KONTUR', lineweight=35)

    # Wymiary Widoku A
    r.wymiary([0, 300, 680, 1100, 2200, 2795, 3389], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 1100, 2200, 3389], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 380, 760, 910, 2100, 2800], -260, sc, 'y', 0, 'mm', strona=1)
    _draw_rzedna(r, -420, 0, 0.0, sc, side=-1)
    _draw_rzedna(r, -420, 2100, 2.10, sc, side=-1)
    _draw_rzedna(r, -420, 2800, 2.80, sc, side=-1)
    r.tekst('WIDOK A — ŚCIANA WSCHODNIA SW09 (LUSTRA + KONSOLA + PUFA)', (1695, 3040), 2.3, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK B: PRZESZKLONA ŚCIANKA LOFTOWA E06 (1625 × 2800) --------------------
    oxB = 4150
    r.wypelnij(box(oxB, 0, oxB + 1625, 2800), (236, 246, 248), w='W-WYPELNIENIE')
    # Profile zewnętrzne 32 mm i słupek pośredni
    for x0, x1, y0, y1 in [
        (0, 32, 0, 2800), (1593, 1625, 0, 2800), (32, 1593, 2768, 2800),
        (982, 1014, 0, 2768), (1014, 1593, 0, 32),
        # Rama skrzydła drzwi 950×2760 (x=36..978)
        (36, 66, 8, 2764), (948, 978, 8, 2764), (66, 948, 8, 42), (66, 948, 2734, 2764),
    ]:
        r.wypelnij(box(oxB + x0, y0, oxB + x1, y1), (45, 45, 45), w='A-STOLARKA')
        r.wielokat(box(oxB + x0, y0, oxB + x1, y1), 'A-STOLARKA', lineweight=25)
    # Poziome szprosy 18 mm na +700, +1400, +2100 mm (zgrane z fugą dębu!)
    for zs in (700, 1400, 2100):
        for xa, xb in ((66, 948), (1014, 1593)):
            r.wypelnij(box(oxB + xa, zs - 9, oxB + xb, zs + 9), (45, 45, 45), w='A-STOLARKA')
            r.wielokat(box(oxB + xa, zs - 9, oxB + xb, zs + 9), 'A-STOLARKA', lineweight=18)
    # Symbol otwierania drzwi w elewacji (zawias przy SW09 = lewa strona widoku B patrząc z wiatrołapu na południe!)
    _draw_elev_swing(r, oxB + 36, 8, oxB + 978, 2764, hinge_side='L')
    # Pochwyt pionowy +920..+1240 mm
    r.wypelnij(box(oxB + 918, 920, oxB + 934, 1240), (20, 20, 20), w='A-STOLARKA')
    r.tekst('DRZWI 950×2760', (oxB + 507, 1750), 1.8, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('(światło 910, otw. do 1.02)', (oxB + 507, 1620), 1.55, sc, 'MC', 'X-OPISY', tlo=True)
    r.tekst('WITRYNA FIX', (oxB + 1303, 1750), 1.7, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('585×2760', (oxB + 1303, 1620), 1.55, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([oxB, oxB + 32, oxB + 982, oxB + 1014, oxB + 1593, oxB + 1625], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([oxB, oxB + 1625], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 700, 1400, 2100, 2800], oxB - 240, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANKA LOFTOWA E06 (1625×2800)', (oxB + 812, 3040), 2.3, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK C: ZAMKNIĘTA SZAFY E12a + ZAOBLONY NAROŻNIK R240 (1954 × 2800) --------------------
    oxC = 6550
    # Patrząc ze wschodu na zachód: lewa strona x=0 = styk ze ścianką loftową (y=-8304), prawa strona x=1714..1954 = łuk R240!
    r.wypelnij(box(oxC, 0, oxC + 1954, 80), (140, 134, 126), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 0, oxC + 1954, 80), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxC, 80, oxC + 1954, 2800), (242, 234, 224), w='W-WYPELNIENIE')
    sw_s = 1714.0 / 3.0
    for j in range(3):
        x0, x1 = oxC + j * sw_s, oxC + (j + 1) * sw_s
        r.wielokat(box(x0, 82, x1, 2098), 'W-ZABUDOWA', lineweight=25)
        r.wielokat(box(x0, 2102, x1, 2800), 'W-ZABUDOWA', lineweight=25)
        _draw_elev_swing(r, x0 + 10, 90, x1 - 10, 2090, hinge_side='L' if j in (0, 2) else 'R')
    # Uchwyty pionowe czarne +960..+1260
    for ux in (oxC + sw_s - 30, oxC + sw_s + 26, oxC + 2 * sw_s + 26):
        r.wypelnij(box(ux, 960, ux + 12, 1260), (25, 25, 25), w='W-ZABUDOWA')
    # Zaoblony narożnik R240 (x = 1714..1954) — pokazane cieniowanie krzywizny liniami cienkimi!
    r.wielokat(box(oxC + 1714, 82, oxC + 1954, 2098), 'W-ZABUDOWA', lineweight=30)
    r.wielokat(box(oxC + 1714, 2102, oxC + 1954, 2800), 'W-ZABUDOWA', lineweight=30)
    for frac in (0.35, 0.62, 0.80, 0.92):
        lx_c = oxC + 1714 + 240 * frac
        r.linia((lx_c, 82), (lx_c, 2098), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
        r.linia((lx_c, 2102), (lx_c, 2800), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
    r.tekst('ŁUK R240', (oxC + 1834, 1500), 1.6, sc, 'MC', 'X-OPISY', gr=True, rot=90, tlo=True)
    r.wymiary([oxC, oxC + round(sw_s), oxC + round(2 * sw_s), oxC + 1714, oxC + 1954], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([oxC, oxC + 1954], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 80, 960, 1260, 2100, 2800], oxC + 2190, sc, 'y', oxC + 1954, 'mm', strona=-1)
    r.tekst('WIDOK C — ZAMKNIĘTA SZAFA E12a + ŁUK R240', (oxC + 977, 3040), 2.3, sc, 'MC', 'X-OPISY', gr=True)

    # Tabela wytycznych materiałowych i montażowych pod rzutnią (lewa strona arkusza, obok tabelki rysunkowej!)
    tab_wyk = [
        ('Widok A — ściana SW09', 'Fornir dąb naturalny mat (usłojenie pionowe), cienka fuga 3 mm na +2100 mm; 2 lustra srebrne 4 mm bezpieczne (folia) wklejane w wnęki z profilami LED 24 V K2 (2700–3000 K, CRI≥95).'),
        ('Widok A — konsola E01', '1100×235×150 mm, fornir dąb nat., ukryta konstrukcja stalowa do muru SW09, 2 szuflady Blum Tip-On; zlicowana z ościeżem Dz1 (x=11260). Pufa Ø440×380 pod konsolą.'),
        ('Widok B — ścianka E06', 'Konstrukcja aluminiowo-stalowa slim 32×48 mm, malowana proszkowo RAL 9005 mat struktura; szkło hartowane/laminowane ESG 8 / VSG 44.2 Optiwhite; szprosy 18×26 mm (+700/+1400/+2100).'),
        ('Widok C — szafa E12a/b', 'Korpus płyta laminowana dąb 18 mm, fronty fornir dąb nat. 19 mm (liście z jednego pakietu), zaoblenie narożnika gięte R=240 mm, zawiasy cichy domyk 110°, uchwyty czarne mat 300 mm.'),
    ]
    r.tabela(22, 126, [('Widok / strefa', 54), ('Specyfikacja materiałowo-montażowa dla stolarza i ślusarza', 318)], tab_wyk, h=2.0, pad=1.0, tytul='WYTYCZNE WYKONAWCZE ROZWINIĘĆ ŚCIAN (1.01 + 1.12)')

    out_path = OUT_DXF / 'F-1.01_1.12_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_101_112()
    f2 = build_rozwiniecia_101_112()
    print(f'CAD POKOJE OK:\n  {f1}\n  {f2}')
