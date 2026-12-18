# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Spiżarni 1.13 (wersja v2 — układ równoległy bez martwych narożników + drzwi pivotowe KB-2).

Arkusze generowane do DXF → CADCraft MCP → DWG + PDF:
  - F-1.13_01_Rzut                 (01_funkcja/, 1:20, A2): rzut wykonawczy Spiżarni 1.13 + zabudowa wysoka kuchni KB
                                   (lodówka KB-1, drzwi pivotowe KB-2 z osią x=5620, piekarnik KB-4, panel ZS-0 z KL25/HA1),
                                   pełne wymiarowanie mm, tabela planu przechowywania, ergonomia i nakładka punktów EL/SH/WENT.
  - F-1.13_02_Rozwiniecia          (01_funkcja/, 1:20, A2): 4 rozwinięcia 1:20 —
                                   Widok A (ściana wsch. PE: AGD + chłodziarka + segregacja + LED),
                                   Widok B (ściana zach. PW: 3×60 cm + wnęka mikrofalówki h+1020 + wysuwane skrzynki warzyw),
                                   Widok C (ściana płn. O11: wolne okno podawcze + parapet przeładunkowy + miejsce na stołek),
                                   Widok D (elewacja zabudowy kuchni KB: dowód spójności frontów 480+480 | 580+579 pivot | 600).
  - IE-1.13_Elektryka_SmartHome    (03_instalacje/, 1:20, A2): czysta instalacja elektryczna/SH/SSWiN 1.13 (zwymiarowane osie,
                                   obwody Q08/Q26/Q27/Q02, brak kolizji KL25/HA1 z drzwiami pivotowymi, przycisk KL-Sp).
  - IS-1.13_Sanitarne_Wentylacja   (03_instalacje/, 1:20, A2): czysta instalacja sanitarna 1.13 (pom. chłodne BEZ CO,
                                   przesunięcie pionu S1 Z-3, rura ZW 16×2 do robota RB1 Z-4, wywiew W-1.13 50 m³/h nad AirFryerem Z-6).
"""
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import Polygon, box

from bagnowka.cad import Rys
from cad_pokoje import (
    _arc_pts,
    _draw_elev_swing,
    _draw_rzedna,
    _draw_view_marker,
    _sym_czujnik,
    _sym_gniazdo,
    _sym_lacznik,
    _sym_oprawa,
    _sym_wypust24,
    _sym_wywiew,
)
from model_pt2 import B, O, Y, m, pts

OUT_DXF = O / '_robocze' / 'dxf_pokoje'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def _mtekst(r, txt, pos, h, sc, al='MC', w='X-OPISY', gr=False, tlo=False, rot=0):
    """Wieloliniowy tekst w DXF (rozbija \\n na osobne encje TEXT z czystym odstępem)."""
    lines = str(txt).split('\n')
    step = h * sc * 1.45
    y0 = pos[1] + (len(lines) - 1) * step / 2.0
    for i, ln in enumerate(lines):
        r.tekst(ln, (pos[0], y0 - i * step), h, sc, al, w, gr=gr, tlo=tlo, rot=rot)


def _pk_113():
    """Punkty instalacyjne Spiżarni 1.13 (+ sąsiednie KL25/HA1 na ZS-0 do kontroli kolizji!) z SSOT."""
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
    """Rysuje drzwi pivotowe (obrotowe z przesuniętą osią zawiasu!):
    - w pozycji zamkniętej (poziomo na y_p),
    - w pozycji otwartej o 90° (ramię długie len_left w głąb +Y do spiżarni, ramię krótkie len_right -Y do kuchni!),
    - z dwoma łukami otwierania (90° do wewnątrz + 90° ogon na zewnątrz) oraz wyraźnym punktem osi obrotu."""
    px, py = pivot_xy
    ht = thickness / 2.0
    # Pozycja zamknięta (cienki obrys w licu frontów)
    r.wielokat(box(px - len_left, py - ht, px + len_right, py + ht), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
    # Pozycja otwarta 90° (ramię główne w +Y, ogon w -Y)
    r.wypelnij(box(px - ht, py - len_right, px + ht, py + len_left), (235, 228, 220), w='W-WYPELNIENIE')
    r.wielokat(box(px - ht, py - len_right, px + ht, py + len_left), layer_leaf, lineweight=30)
    # Łuk główny (ramię zachodnie otwierane do wewnątrz spiżarni: od 180° do 90°)
    r.lam(_arc_pts(px, py, len_left, 180, 90, 26), layer_arc, zam=False, lineweight=18)
    # Łuk ogona (ramię wschodnie wychylane na zewnątrz do kuchni: od 0° do -90°)
    r.lam(_arc_pts(px, py, len_right, 0, -90, 16), layer_arc, zam=False, lineweight=18)
    # Znacznik osi obrotu (pivot)
    r.wypelnij(Polygon(_arc_pts(px, py, 24, 0, 360, 16)), (40, 40, 40), w=layer_leaf)
    r.m.add_circle((px, py), 34, dxfattribs={'layer': layer_leaf, 'lineweight': 25})


def _draw_arch_bg_113(r, sc, detailed=True):
    """Wspólny podkład architektoniczny Spiżarni 1.13 + wysokiej zabudowy kuchni KB (100% SSOT)."""
    # Ściany w strefie 1.13 + sąsiedni pas kuchni KB i ZS-0 (x=3400..7000, y=-10400..-6600)
    reg = box(3380, -10350, 7050, -6620)
    # Rysujemy ściany konstrukcyjne i działowe wokół 1.13 z dokładnym uwzględnieniem otworu O11 i poszerzonego D4 (4720..5670)!
    # Ściana płn. (od garażu, 240 mm: y=-7000..-6760) z otworem O11 (4680..5600)
    walls_solid = [
        (box(3480, -7000, 4680, -6760), 'SILIKAT', 50),  # ściana garażowa zach. od O11
        (box(5600, -7000, 6800, -6760), 'SILIKAT', 50),  # ściana garażowa wsch. od O11
        (box(3480, -9015, 3720, -7000), 'SILIKAT', 50),  # ściana zach. 1.13 (od kotłowni 1.14, 240 mm)
        (box(6320, -8840, 6560, -7000), 'SILIKAT', 50),  # ściana wsch. 1.13 (od garderoby 1.12, 240 mm)
        (box(3720, -8960, 4720, -8840), 'SILIKAT', 35),  # działówka płd. 1.13 zach. od D4 (120 mm)
        (box(5670, -8960, 6560, -8840), 'SILIKAT', 35),  # działówka płd. 1.13 wsch. od D4 (120 mm, po poszerzeniu Z-1 do 950 mm!)
    ]
    for g_raw, mat, lw in walls_solid:
        g = g_raw.intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=lw if detailed else 30)

    # Obudowa przesuniętego pionu S1 (x=4385..4700, y=-8825..-8695, zgoda Z-3 — czysto po lewej od D4!)
    r.wypelnij(box(4385, -8825, 4700, -8695), (224, 224, 224), w='W-WYPELNIENIE')
    r.wielokat(box(4385, -8825, 4700, -8695), 'A-SCIANA-WYKONCZ', lineweight=25)
    if detailed:
        r.tekst('S1 (Z-3)', (4542, -8760), 1.35, sc, 'MC', 'X-OPISY')

    # Tynki wewnętrzne 1.13 (15 mm)
    for p1, p2 in [
        ((3735, -8825), (3735, -7015)),
        ((3735, -7015), (4680, -7015)),
        ((5600, -7015), (6305, -7015)),
        ((6305, -7015), (6305, -8825)),
        ((3735, -8825), (4720, -8825)),
        ((5670, -8825), (6305, -8825)),
    ]:
        r.linia(p1, p2, 'A-SCIANA-WYKONCZ', lineweight=25 if detailed else 18)

    # Siatka posadzki P1 (1200×600)
    if detailed:
        for gx in (4335, 4935, 5535, 6135):
            r.linia((gx, -8820), (gx, -7020), 'A-POSADZKA', lineweight=9)
        for gy in (-8225, -7625):
            r.linia((3740, gy), (6300, gy), 'A-POSADZKA', lineweight=9)

    # OKNO PODAWCZE O11 DO GARAŻU (4680..5600, y=-7000..-6760, EI 30, otwierane do garażu +N!)
    r.wielokat(box(4680, -6920, 5600, -6840), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(4680, -7000, 4740, -6760), 'A-STOLARKA', lineweight=25)
    r.wielokat(box(5540, -7000, 5600, -6760), 'A-STOLARKA', lineweight=25)
    r.linia((4740, -6880), (5540, -6880), 'A-STOLARKA', lineweight=13)
    if detailed:
        r.tekst('O11 92/110 (EI30, Z-5)', (5140, -6710), 1.65, sc, 'BC', 'A-STOLARKA', gr=True, tlo=True)

    # WYSOKA ZABUDOWA KUCHNI KB OD STRONY POŁUDNIOWEJ (kontekst spójności frontów i drzwi pivotowych!)
    # KB-1 lodówka (3761..4721), KB-2 drzwi pivotowe (4721..5880, oś x=5620!), KB-4 piekarnik (5880..6480), ZS-0 panel (6480..6720)
    lw_z = 25 if detailed else 13
    w_z = 'W-ZABUDOWA' if detailed else 'A-PODKLAD'
    # KB-1 wnęka lodówki 800 mm (3781..4581) + boki (3761..3781 i 4581..4721)
    r.wypelnij(box(3761, -9596, 4721, -8995), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(3761, -9596, 4721, -8995), w_z, lineweight=lw_z)
    r.wielokat(box(3831, -9660, 4531, -9020), 'W-AGD' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)  # Haier 70
    if detailed:
        _mtekst(r, 'KB-1 Lodówka 70\n(wnęka 800)', (4181, -9320), 1.45, sc, 'MC', 'X-OPISY')

    # KB-4 słupek piekarnika (5880..6480, y=-9596..-8995)
    r.wypelnij(box(5880, -9596, 6480, -8995), (242, 238, 232) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(5880, -9596, 6480, -8995), w_z, lineweight=lw_z)
    if detailed:
        r.linia((5880, -9596), (6480, -8995), 'W-FRONTY', lineweight=9)
        r.linia((5880, -8995), (6480, -9596), 'W-FRONTY', lineweight=9)
        _mtekst(r, 'KB-4 Piekarnik\n600', (6180, -9300), 1.45, sc, 'MC', 'X-OPISY', tlo=True)

    # ZS-0 panel z tabletem HA1 i włącznikiem KL25 (6480..6720, y=-9596..-8596) + początek ZS-3 robota (6720..7000)
    r.wypelnij(box(6480, -9596, 6720, -8596), (235, 224, 210) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(6480, -9596, 6720, -8596), w_z, lineweight=lw_z)
    if detailed:
        r.tekst('ZS-0', (6600, -9150), 1.4, sc, 'MC', 'X-OPISY')

    # DRZWI PIVOTOWE KB-2 (szer. 1159 mm: x=4721..5880, OŚ PIVOTU x=5620, y=-9570: 899 mm do spiżarni + 260 mm ogon do kuchni!)
    _draw_pivot_door(r, (5620, -9570), len_left=899, len_right=260, thickness=46)
    if detailed:
        r.odnosnik((5620, -9570), (5950, -9960), 'Oś zawiasu PIVOT (899 wew. / 260 zew.)', sc, h=1.55, w='A-STOLARKA')

    # ZABUDOWA SPIŻARNI 1.13 V2 — UKŁAD RÓWNOLEGŁY (ZERO MARTWYCH NAROŻNIKÓW, WOLNE OKNO O11!)
    # 1. Ściana ZACHODNIA PW (3 równe moduły 600+600+600: x=3735..4185 gł. 450 mm, y=-8815..-7021)
    for j, (ya, yb, lbl) in enumerate([
        (-8815, -8217, 'PW-1'),
        (-8217, -7619, 'PW-2'),
        (-7619, -7021, 'PW-3'),
    ]):
        bx = box(3735, ya, 4185, yb)
        r.wypelnij(bx, (240, 244, 238) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
        r.wielokat(bx, w_z, lineweight=lw_z)
        if detailed:
            r.linia((4167, ya), (4167, yb), 'W-ZABUDOWA', lineweight=13)
            # Zaznacz wysuw szuflad (400 mm w prawo)
            r.wielokat(box(4185, ya + 15, 4565, yb - 15), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
            if j == 1:
                # Obrys mikrofalówki we wnęce PW-2 (h +1020..+1410)
                r.wielokat(box(3765, ya + 45, 4155, yb - 45), 'W-AGD', lineweight=20)
                _mtekst(r, 'MIKROFALA\nh+102', (3960, (ya + yb) / 2 - 45), 1.25, sc, 'MC', 'W-AGD', gr=True)
            else:
                r.linia((3755, ya + 20), (4160, yb - 20), 'W-FRONTY', lineweight=9)
                r.linia((3755, yb - 20), (4160, ya + 20), 'W-FRONTY', lineweight=9)

    # 2. Ściana WSCHODNIA PE (3 równe moduły 600+600+600: x=5705..6305 gł. 600 mm, y=-8815..-7021, blat B1 h+910!)
    for j, (ya, yb, agd_lbl) in enumerate([
        (-8815, -8217, 'ROBOT\n(pod: CHŁODZ.)'),
        (-8217, -7619, 'OPIEKACZ\n+ BLENDER'),
        (-7619, -7021, 'AIRFRYER\n(pod W-1.13)'),
    ]):
        bx = box(5705, ya, 6305, yb)
        r.wypelnij(bx, (244, 240, 234) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
        r.wielokat(bx, w_z, lineweight=lw_z)
        if detailed:
            # Półki górne gł. 300 mm (A-NAD linią przerywaną)
            r.linia((6005, ya), (6005, yb), 'A-NAD', linetype='KRESKOWA', lineweight=13)
            # Wysuw szuflad / koszy segregacji / drzwi chłodziarki (500 mm w lewo)
            r.wielokat(box(5225, ya + 15, 5705, yb - 15), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
            r.tekst(agd_lbl.split('\n')[0], (6065, (ya + yb) / 2 + 40), 1.3, sc, 'MC', 'W-AGD', gr=True)
            r.tekst(agd_lbl.split('\n')[1], (6065, (ya + yb) / 2 - 55), 1.15, sc, 'MC', 'X-OPISY')

    # 3. Ściana PÓŁNOCNA pod oknem O11 — TYLKO lekki poszerzony parapet przeładunkowy (960×350 mm: 240 w glifie + 110 przed ścianą! Pod spodem 100% wolna podłoga!)
    r.wypelnij(box(4660, -7125, 5620, -6880), (242, 242, 240) if detailed else (248, 248, 248), w='W-WYPELNIENIE')
    r.wielokat(box(4660, -7125, 5620, -6880), w_z, lineweight=20 if detailed else 13)
    if detailed:
        r.tekst('PARAPET PRZEŁADUNKOWY (pod spodem wolne / stołek)', (5140, -7210), 1.35, sc, 'TC', 'X-OPISY', tlo=True)


def _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True):
    """Punkty elektryczne, Smart Home i wentylacji dla Spiżarni 1.13 (+ kontrola KL25/HA1 na ZS-0)."""
    pk = _pk_113()
    went = Y['wentylacja']

    if mode == 'elektryka':
        r.linia((4945, -8825), (4945, -7015), 'A-OSIE', lineweight=9)
        # LED Sp2a (pod półką PE) + Sp2b (we wnęce mikrofalówki PW-2)
        r.linia((6020, -8800), (6020, -7035), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((4155, -8205), (4155, -7630), 'O-LED', linetype='KRESKOWA', lineweight=35)

    # Oprawa sufitowa Sp1 + czujnik obecności CZ4 + czujka ciepła DET03 na osi x=4945
    p = pk['Sp1']
    _sym_oprawa(r, p['x'], p['y'], sc)
    r.tekst('Sp1' if mode == 'funkcja' else 'Sp1 LED (RA-Q02)', (p['x'] + 85, p['y']), 1.55, sc, 'ML', 'O-OPRAWA', gr=True, tlo=True)

    p = pk['CZ4']
    _sym_czujnik(r, p['x'], p['y'], sc, code='CZ', layer='T-AUTOMATYKA')
    r.tekst('CZ4' if mode == 'funkcja' else 'CZ4 (PIR/HF 24V)', (p['x'] + 85, p['y']), 1.5, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    p = pk['DET03']
    _sym_czujnik(r, p['x'], p['y'], sc, code='DT', layer='T-SSWIN')
    r.tekst('DET03' if mode == 'funkcja' else 'DET03 (ciepło Z30)', (p['x'] - 85, p['y']), 1.5, sc, 'MR', 'T-SSWIN', gr=True, tlo=True)

    # Gniazda 230 V (GN29 za mikrofalówką na W; GN28 AirFryer, GN83 robot/opiekacz, GN27 lodówka na E!)
    p = pk['GN29']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=0)
    r.odnosnik((p['x'] + 80, p['y']), (4320, -7920), 'GN29 h+1180 (Q27)' if mode == 'elektryka' else 'GN29 h118', sc, h=1.45, w='E-GNIAZDO')

    p = pk['GN28']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5580, -7320), 'GN28 h+1100 (Q26)' if mode == 'elektryka' else 'GN28 h110', sc, h=1.45, w='E-GNIAZDO')

    p = pk['GN83']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5580, -8260), 'GN83 h+1100 (Q26)' if mode == 'elektryka' else 'GN83 h110', sc, h=1.45, w='E-GNIAZDO')

    p = pk['GN27']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (5580, -8040), 'GN27 h+460 (Q08)' if mode == 'elektryka' else 'GN27 h46', sc, h=1.45, w='E-GNIAZDO')

    # Przycisk KL-Sp po lewej stronie wejścia (wewnątrz 1.13, z dala od drzwi pivotowych!)
    p = pk['KL-Sp']
    _sym_lacznik(r, p['x'], p['y'], sc, klaw=1, angle_deg=90)
    r.tekst('KL-Sp h+1100' if mode == 'elektryka' else 'KL-Sp', (p['x'] - 60, p['y'] + 115), 1.45, sc, 'BR', 'E-STEROWANIE', gr=True, tlo=True)

    # Kontrola sąsiednich KL25 i HA1 na panelu ZS-0 (x=6600, y=-9596 — aż 98 cm od osi pivotu 5620!)
    _sym_lacznik(r, 6570, -9596, sc, klaw=2, angle_deg=270)
    _sym_czujnik(r, 6650, -9640, sc, code='HA', layer='T-AUTOMATYKA')
    r.tekst('KL25 + HA1 (ZS-0, bez kolizji z pivotem!)', (6600, -9820), 1.4, sc, 'TC', 'E-STEROWANIE', gr=True, tlo=True)

    # Wypusty LED Sp2a / Sp2b
    if mode == 'elektryka':
        _sym_wypust24(r, 6020, -7920, sc)
        r.tekst('Sp2a LED', (6020, -7780), 1.35, sc, 'BC', 'O-LED', gr=True, tlo=True)
        _sym_wypust24(r, 4155, -7920, sc)
        r.tekst('Sp2b', (4250, -7720), 1.35, sc, 'BL', 'O-LED', gr=True, tlo=True)

    if include_vent:
        wx, wy = went['W-1.13']['xy']
        _sym_wywiew(r, wx, wy, sc)
        r.tekst('W-1.13 (50 m³/h)' if mode == 'elektryka' else 'W-1.13', (wx - 85, wy - 70), 1.45, sc, 'TR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY 1:20 (1.13 SPIŻARNIA)
def build_rzut_113():
    sc = 20
    r = Rys(
        'A2',
        'F-1.13_01',
        '1.13 Spiżarnia — Rzut wykonawczy (układ v2 równoległy + drzwi pivotowe)',
        'Skala 1:20 • cięcie +1,10 m • ZERO martwych narożników • wolne okno O11 • mikrofalówka w regale PW-2 • spójne fronty KB',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='KONCEPCJA WYKONAWCZA V2 — DO AKCEPTACJI INWESTORA',
    )
    r.rzutnia(22, 16, 326, 382, (5200, -8300), sc)
    r.polnoc(336, 386, 5.5)
    r.podzialka(28, 12, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=True)
    _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True)

    r.tekst('1.13 SPIŻARNIA', (4945, -7560), 2.1, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('5,02 m² • P1 gres • BEZ CO', (4945, -7700), 1.5, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)

    # Kółka pozycji 01..08
    for nr, px, py in [
        ('01', 3960, -8515),  # PW-1
        ('02', 3960, -7720),  # PW-2 mikrofalówka
        ('03', 3960, -7320),  # PW-3 warzywa
        ('04', 5785, -8515),  # PE-1 chłodziarka + robot
        ('05', 5785, -7920),  # PE-2 szuflady + opiekacz
        ('06', 5785, -7320),  # PE-3 segregacja + AirFryer
        ('07', 5140, -6995),  # PN-0 parapet przeładunkowy
        ('08', 5620, -9180),  # KB-2 drzwi pivotowe
    ]:
        r.numer(nr, (px, py), sc, r=2.1, h=1.75)

    # Znaczniki kierunków widoków rozwinięć A, B, C, D (arkusz F-1.13_02!)
    _draw_view_marker(r, 5260, -7920, 1, 0, 'A', sc)   # Widok A -> na ścianę wsch. PE
    _draw_view_marker(r, 4620, -7920, -1, 0, 'B', sc)  # Widok B -> na ścianę zach. PW (mikrofalówka!)
    _draw_view_marker(r, 4945, -7420, 0, 1, 'C', sc)   # Widok C -> na wolne okno O11
    _draw_view_marker(r, 5140, -10120, 0, 1, 'D', sc)  # Widok D -> na spójne fronty KB od kuchni!

    # Pełne wymiarowanie architektoniczne w mm
    W = r.wymiary
    W([3735, 4185, 4680, 5600, 5705, 6305], -6380, sc, 'x', -6760, 'mm', strona=1)
    W([3735, 6305], -6160, sc, 'x', -6760, 'mm', strona=1)
    W([-9596, -8960, -8825, -8217, -7619, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)
    W([-8825, -7015], 2980, sc, 'y', 3480, 'mm', strona=1)
    W([3761, 4721, 5620, 5880, 6480, 6720], -10280, sc, 'x', -9596, 'mm', strona=-1)
    W([4185, 5705], -8080, sc, 'x', -8120, 'mm', strona=1)  # wolne przejście 1520 mm!
    W([4740, 5597], -8620, sc, 'x', -8700, 'mm', strona=1)  # światło drzwi pivotowych 857 mm!

    # Tabele po prawej stronie (x = 356..584) — SZCZEGÓŁOWY PLAN PRZECHOWYWANIA + ERGONOMIA!
    tab_store = [
        ('01', 'PW-1 (60×45)', 'Dół: 2 głęb. szuflady (zgrzewki wody, mleko, karma psa). Środek: makarony, kasze, mąka, płatki, pieczywo. Góra: ręczniki pap., folie.'),
        ('02', 'PW-2 (60×45)', 'Dół: 3 szuflady (butelki/oleje, puszki, akcesoria pieczenia). Środek h+102: WNĘKA MIKROFALÓWKI (GN29). Góra: słoiki, przetwory, kawa.'),
        ('03', 'PW-3 (60×45)', 'Dół: 3 wysuwane skrzynki ażurowe (ziemniaki, cebula, warzywa, owoce). Środek: duże garnki, brytfanny. Góra: weki, lodówka turyst.'),
        ('04', 'PE-1 (60×60)', 'Pod blatem: chłodziarka/zamrażarka podblatowa (55×58×85, GN27 w PE-2). Blat: stacja robota planetarnego + pas roboczy.'),
        ('05', 'PE-2 (60×60)', 'Pod blatem: 3 szuflady (końcówki robota, blachy/kosze AirFryera, miski, torby). Blat: opiekacz + blender / blat odkładczy przy mikrofali.'),
        ('06', 'PE-3 (60×60)', 'Pod blatem: wysuwana segregacja dodatkowa (2 kosze: szkło + papier/karton). Blat: AirFryer dokładnie pod wywiewem W-1.13 (50 m³/h).'),
        ('07', 'PN-0 (okno O11)', 'Naprzeciwko okna NIC nie stoi! Poszerzony parapet przeładunkowy B1 (96×35 cm, h+91) na torby z garażu; pod spodem stołek-drabinka.'),
        ('08', 'KB-2 (pivot)', 'Drzwi pivotowe 1159×2200 (oś x=5620: 899 wew. / 260 zew.), podział frontu 580+579 spójny z piekarnikiem 600 i lodówką 960 (2×480).'),
    ]
    y_t = r.tabela(
        356, 396,
        [('Poz', 10), ('Strefa / Moduł', 36), ('Co dokładnie jest przechowywane i jak działa ergonomia', 182)],
        tab_store, h=1.72, pad=0.6, tytul='PLAN PRZECHOWYWANIA I UKŁAD FUNKCJONALNY SPIŻARNI 1.13 (V2)'
    )

    tab_erg = [
        ('Wolne przejście między zabudowami PW – PE', '1520 mm', '≥ 1000 mm', 'OK'),
        ('Przejście przy otwartej szufladzie PE (50 cm) + PW (40 cm)', '620 mm (naraz!)', '≥ 500 mm', 'OK'),
        ('Martwe / niedostępne narożniki pod blatem', '0 szt.', '0 szt.', 'OK'),
        ('Światło przejścia drzwi pivotowych KB-2 (po Z-1)', '857 mm', '≥ 750 mm (torby)', 'OK'),
        ('Odległość ogona drzwi pivotowych od KL25/HA1 (ZS-0)', '860 mm', '≥ 100 mm', 'OK'),
        ('Wysokość wnęki mikrofalówki w regale PW-2', '+1020..+1410 mm', '+950..+1450 mm', 'OK'),
    ]
    y_t = r.tabela(
        356, y_t - 4,
        [('Kryterium ergonomii i koordynacji', 112), ('Projekt v2', 42), ('Wymagane', 44), ('Ocena', 30)],
        tab_erg, h=1.72, pad=0.58, tytul='KONTROLA ERGONOMII, KINEMATYKI DRZWI PIVOTOWYCH I KOLIZJI'
    )

    uw = (
        'UWAGI WYKONAWCZE: 1. Układ równoległy eliminuje wszystkie ślepe narożniki i w 100% odsłania okno podawcze O11. '
        '2. Drzwi pivotowe KB-2 (oś x=5620) otwierają się 899 mm w tunel zabudowy (wystają tylko 135 mm w głąb spiżarni) i 260 mm w stronę kuchni — bez kolizji z piekarnikiem, półwyspem ani włącznikami KL25/HA1. '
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
        'Skala 1:20 • wymiary w mm od ±0,00 • mikrofalówka w regale PW-2 • wolne okno O11 • spójny rytm frontów KB z drzwiami pivotowymi',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='KONCEPCJA WYKONAWCZA V2 — DO AKCEPTACJI INWESTORA',
    )
    # 4 rozwinięcia w jednym rzędzie (skala 1:20, szer. 556 mm papieru = 11120 mm modelu, z pełnymi marginesami na wymiary pionowe!):
    # A (ściana wsch. PE, 1810): x = 0..1810
    # B (ściana zach. PW, 1810): x = 2230..4040
    # C (ściana płn. O11, 2570): x = 4420..6990
    # D (elewacja kuchni KB, 2719): x = 7380..10099
    r.rzutnia(18, 140, 556, 248, (4960, 1380), sc)
    r.podzialka(28, 130, sc, 2)

    r.linia((-80, 0), (10160, 0), 'A-KONTUR', lineweight=35)
    r.linia((-80, 910), (10160, 910), 'A-OSIE', lineweight=9)
    r.linia((-80, 2200), (10160, 2200), 'A-OSIE', lineweight=9)

    # -------------------- WIDOK A: ŚCIANA WSCHODNIA PE (1810 × 2800: od N=lewo PE-3 do S=prawo PE-1) --------------------
    oxA = 0
    r.wielokat(box(oxA, 0, oxA + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxA, 890, oxA + 1810, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 890, oxA + 1810, 910), 'W-ZABUDOWA', lineweight=30)
    r.wypelnij(box(oxA, 0, oxA + 1800, 890), (244, 242, 238), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + 4, 80, oxA + 596, 886), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'PE-3\nSEGREGACJA\n(szkło+papier)', (oxA + 300, 480), 1.35, sc, 'MC', 'X-OPISY')
    for y0, y1, tx in ((80, 380, 'torby/pojemn.'), (384, 650, 'kosze AirFryer'), (654, 886, 'końcówki robota')):
        r.wielokat(box(oxA + 604, y0, oxA + 1196, y1), 'W-ZABUDOWA', lineweight=25)
        r.tekst(tx, (oxA + 900, (y0 + y1) / 2), 1.25, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxA + 1225, 0, oxA + 1775, 850), (226, 228, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + 1225, 0, oxA + 1775, 850), 'W-AGD', lineweight=25)
    _mtekst(r, 'CHŁODZIARKA\n55×85', (oxA + 1500, 430), 1.35, sc, 'MC', 'W-AGD', gr=True)
    for x0, x1, h_a, nm in ((80, 460, 340, 'AirFryer'), (690, 960, 220, 'Opiekacz'), (1010, 1170, 380, 'Blender'), (1340, 1680, 350, 'Robot')):
        r.wypelnij(box(oxA + x0, 910, oxA + x1, 910 + h_a), (222, 224, 228), w='W-WYPELNIENIE')
        r.wielokat(box(oxA + x0, 910, oxA + x1, 910 + h_a), 'W-AGD', lineweight=20)
        r.tekst(nm, (oxA + (x0 + x1) / 2, 910 + h_a / 2), 1.25, sc, 'MC', 'W-AGD')
    for zp in (1560, 1900, 2240):
        r.wypelnij(box(oxA, zp, oxA + 1810, zp + 22), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxA, zp, oxA + 1810, zp + 22), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxA + 20, 1552), (oxA + 1790, 1552), 'O-LED', linetype='KRESKOWA', lineweight=35)
    r.tekst('LED Sp2a', (oxA + 905, 1480), 1.35, sc, 'MC', 'O-LED', gr=True)
    for gx, gy, lb in ((510, 1100, 'GN28'), (1210, 1100, 'GN83'), (1120, 460, 'GN27')):
        r.wielokat(box(oxA + gx - 42, gy - 32, oxA + gx + 42, gy + 32), 'E-GNIAZDO', lineweight=25)
        r.tekst(lb, (oxA + gx, gy + 75), 1.3, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    r.wymiary([oxA, oxA + 600, oxA + 1200, oxA + 1810], -240, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 890, 910, 1100, 1560, 1900, 2240, 2800], -200, sc, 'y', 0, 'mm', strona=1)
    _draw_rzedna(r, -330, 0, 0.0, sc, side=-1)
    _draw_rzedna(r, -330, 2800, 2.80, sc, side=-1)
    r.tekst('WIDOK A — ŚCIANA WSCH. PE (AGD + BLAT)', (oxA + 905, 3020), 1.9, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK B: ŚCIANA ZACHODNIA PW (1810 × 2800) --------------------
    oxB = 2230
    r.wielokat(box(oxB, 0, oxB + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxB, 0, oxB + 1800, 2650), (244, 242, 238), w='W-WYPELNIENIE')
    for j in range(3):
        x0, x1 = oxB + j * 600, oxB + (j + 1) * 600
        r.wielokat(box(x0, 0, x1, 2650), 'W-ZABUDOWA', lineweight=25)
    for y0, y1, tx in ((80, 450, 'Zgrzewki wody\n/ napoje'), (454, 820, 'Mleko / karma\npsa (szuflada)')):
        r.wielokat(box(oxB + 16, y0, oxB + 584, y1), 'W-ZABUDOWA', lineweight=20)
        _mtekst(r, tx, (oxB + 300, (y0 + y1) / 2), 1.2, sc, 'MC', 'X-OPISY')
    for zp in (1140, 1460, 1780, 2100, 2400):
        r.linia((oxB + 16, zp), (oxB + 584, zp), 'W-ZABUDOWA', lineweight=18)
    _mtekst(r, 'Makarony, kasze,\nmąka, płatki', (oxB + 300, 1300), 1.2, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Ręczniki pap.,\nfolie, worki', (oxB + 300, 2250), 1.2, sc, 'MC', 'X-OPISY')

    for y0, y1, tx in ((80, 480, 'Butelki / oleje'), (484, 780, 'Puszki / konserwy'), (784, 1002, 'Pieczenie / waga')):
        r.wielokat(box(oxB + 616, y0, oxB + 1184, y1), 'W-ZABUDOWA', lineweight=20)
        r.tekst(tx, (oxB + 900, (y0 + y1) / 2), 1.2, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxB + 618, 1020, oxB + 1182, 1410), (222, 224, 228), w='W-WYPELNIENIE')
    r.wielokat(box(oxB + 618, 1020, oxB + 1182, 1410), 'W-AGD', lineweight=30)
    r.linia((oxB + 625, 1402), (oxB + 1175, 1402), 'O-LED', linetype='KRESKOWA', lineweight=30)
    _mtekst(r, 'MIKROFALÓWKA\n(h +102..+141)\nGN29 z tyłu', (oxB + 900, 1215), 1.25, sc, 'MC', 'W-AGD', gr=True)
    for zp in (1760, 2080, 2380):
        r.linia((oxB + 616, zp), (oxB + 1184, zp), 'W-ZABUDOWA', lineweight=18)
    _mtekst(r, 'Słoiki, przetwory,\ndżemy, kawa', (oxB + 900, 1920), 1.2, sc, 'MC', 'X-OPISY')

    for y0, y1, tx in ((80, 380, 'Skrzynka: ziemniaki'), (395, 695, 'Skrzynka: warzywa'), (710, 1002, 'Skrzynka: owoce')):
        r.wypelnij(box(oxB + 1220, y0, oxB + 1780, y1), (235, 220, 200), w='W-WYPELNIENIE')
        r.wielokat(box(oxB + 1220, y0, oxB + 1780, y1), 'W-ZABUDOWA', lineweight=20)
        r.tekst(tx, (oxB + 1500, (y0 + y1) / 2), 1.2, sc, 'MC', 'X-OPISY')
    for zp in (1410, 1780, 2140, 2420):
        r.linia((oxB + 1216, zp), (oxB + 1784, zp), 'W-ZABUDOWA', lineweight=18)
    _mtekst(r, 'Garnki okazj.,\nbrytfanny', (oxB + 1500, 1595), 1.2, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Sezonowe,\nweki, termosy', (oxB + 1500, 2280), 1.2, sc, 'MC', 'X-OPISY')

    r.wymiary([oxB, oxB + 600, oxB + 1200, oxB + 1800], -240, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 1020, 1410, 2650, 2800], oxB - 180, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANA ZACH. PW (MIKROFALA + SKRZYNKI)', (oxB + 905, 3020), 1.9, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK C: ŚCIANA PÓŁNOCNA Z WOLNYM OKNEM O11 (2570 × 2800) --------------------
    oxC = 4420
    r.wielokat(box(oxC, 0, oxC + 2570, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxC, 0, oxC + 450, 2650), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 0, oxC + 450, 2650), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'PW\n450', (oxC + 225, 1400), 1.35, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxC + 1970, 0, oxC + 2570, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 1970, 0, oxC + 2570, 910), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'PE\n600', (oxC + 2270, 450), 1.35, sc, 'MC', 'X-OPISY')
    for zp in (1560, 1900, 2240):
        r.wielokat(box(oxC + 2270, zp, oxC + 2570, zp + 22), 'W-ZABUDOWA', lineweight=20)
    r.wypelnij(box(oxC + 945, 910, oxC + 1865, 2010), (232, 244, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 945, 910, oxC + 1865, 2010), 'A-STOLARKA', lineweight=30)
    r.wielokat(box(oxC + 1005, 970, oxC + 1805, 1950), 'A-STOLARKA', lineweight=18)
    _mtekst(r, 'OKNO PODAWCZE O11\n920 × 1100 (EI 30)\nWOLNE DO ZAKUPÓW!', (oxC + 1405, 1480), 1.35, sc, 'MC', 'A-STOLARKA', gr=True, tlo=True)
    r.wypelnij(box(oxC + 925, 880, oxC + 1885, 910), (226, 224, 220), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 925, 880, oxC + 1885, 910), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxC + 1150, 0, oxC + 1660, 620), 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    _mtekst(r, 'WOLNA STREFA POD OKNEM\n(składany stołek / skrzynki)', (oxC + 1405, 320), 1.25, sc, 'MC', 'K-STREFA', tlo=True)
    r.linia((oxC + 520, 1550), (oxC + 880, 1550), 'W-MEBLE', lineweight=25)
    _mtekst(r, 'haki na\ntorby', (oxC + 700, 1400), 1.2, sc, 'MC', 'X-OPISY')
    r.wymiary([oxC, oxC + 450, oxC + 945, oxC + 1865, oxC + 1970, oxC + 2570], -240, sc, 'x', 0, 'mm', strona=-1)
    r.tekst('WIDOK C — ŚCIANA PŁN. O11 (100% WOLNA)', (oxC + 1285, 3020), 1.9, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK D: ELEWACJA ZABUDOWY WYSOKIEJ KUCHNI KB (DOWÓD SPÓJNOŚCI FRONTÓW!) --------------------
    oxD = 7380
    r.wielokat(box(oxD, 0, oxD + 2719, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxD, 0, oxD + 2719, 100), (130, 126, 122), w='W-WYPELNIENIE')
    r.wielokat(box(oxD, 0, oxD + 2719, 100), 'W-ZABUDOWA', lineweight=20)
    r.wypelnij(box(oxD, 100, oxD + 2719, 2780), (236, 228, 218), w='W-WYPELNIENIE')
    r.wypelnij(box(oxD + 20, 0, oxD + 820, 2195), (50, 52, 56), w='W-WYPELNIENIE')
    r.wypelnij(box(oxD + 70, 0, oxD + 770, 2000), (88, 92, 98), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 70, 0, oxD + 770, 2000), 'W-AGD', lineweight=25)
    _mtekst(r, 'LODÓWKA\nHaier 70\n(wnęka 800)', (oxD + 420, 1100), 1.35, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD, 2200, oxD + 480, 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 480, 2200, oxD + 960, 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 820, 100, oxD + 960, 2200), 'W-ZABUDOWA', lineweight=20)
    r.wielokat(box(oxD + 960, 100, oxD + 1540, 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1540, 100, oxD + 2119, 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 960, 2200, oxD + 1540, 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1540, 2200, oxD + 2119, 2780), 'W-ZABUDOWA', lineweight=25)
    r.linia((oxD + 820, 910), (oxD + 2719, 910), 'W-ZABUDOWA', lineweight=18)
    r.linia((oxD + 1859, 0), (oxD + 1859, 2300), 'A-OSIE', lineweight=25)
    _mtekst(r, 'DRZWI PIVOT\n(580 + 579)', (oxD + 1410, 1520), 1.35, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('OŚ PIVOT', (oxD + 1859, 1220), 1.3, sc, 'MC', 'A-OSIE', rot=90, gr=True, tlo=True)
    r.wielokat(box(oxD + 2119, 100, oxD + 2719, 495), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, 495, oxD + 2719, 890), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxD + 2124, 910, oxD + 2714, 1505), (56, 58, 62), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 2124, 910, oxD + 2714, 1505), 'W-AGD', lineweight=25)
    _mtekst(r, 'PIEKARNIK\n600', (oxD + 2419, 1210), 1.35, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD + 2119, 1505, oxD + 2719, 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, 2200, oxD + 2719, 2780), 'W-ZABUDOWA', lineweight=25)

    r.wymiary([oxD, oxD + 480, oxD + 960, oxD + 1540, oxD + 1859, oxD + 2119, oxD + 2719], -240, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 100, 910, 1505, 2200, 2780], oxD + 2900, sc, 'y', oxD + 2719, 'mm', strona=-1)
    r.tekst('WIDOK D — SPÓJNOŚĆ FRONTÓW KUCHNI KB (480+480 | 580+579 PIVOT | 600)', (oxD + 1360, 3020), 1.85, sc, 'MC', 'X-OPISY', gr=True)

    tab_w = [
        ('Widok A — PE (Wschód)', '3 moduły 60 cm (gł. 60 cm), blat konglomerat B1 (+910), półki dębowe +1560/+1900/+2240 z LED Sp2a. Pod blatem: chłodziarka podblatowa, 3 szuflady, wysuwana segregacja (szkło+papier).'),
        ('Widok B — PW (Zachód)', '3 moduły 60 cm (gł. 45 cm) do +2650. Mikrofalówka w otwartej wnęce PW-2 (+1020..+1410, GN29 z tyłu, LED Sp2b); pod spodem szuflady na zgrzewki wody, butelki i 3 ażurowe skrzynki warzyw.'),
        ('Widok C — O11 (Północ)', 'Naprzeciwko okna podawczego O11 (EI 30) 100% wolnej przestrzeni. Poszerzony parapet przeładunkowy B1 (+910, gł. 35 cm), pod spodem miejsce na stołek-drabinkę; po lewej haki na torby.'),
        ('Widok D — Fronty KB', 'Spójny rytm kaszmirowych frontów F4 od kuchni: nadstawka lodówki 480+480 | drzwi pivotowe 580+579 (frez 3 mm, oś pivotu cofnięta o 260 mm od piekarnika) | słupek piekarnika 600. Ciągłe linie +910 i +2200.'),
    ]
    r.tabela(22, 120, [('Widok / ściana', 50), ('Specyfikacja stolarska i montażowa (Spiżarnia 1.13 v2)', 322)], tab_w, h=1.9, pad=0.85, tytul='WYTYCZNE WYKONAWCZE ROZWINIĘĆ ŚCIAN (1.13)')

    out_path = OUT_DXF / 'F-1.13_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3A: ELEKTRYKA I SMART HOME 1.13 (1:20)
def build_elektryka_113():
    sc = 20
    r = Rys(
        'A2',
        'IE-1.13',
        '1.13 Spiżarnia — Instalacja elektryczna, oświetlenie i Smart Home',
        'Skala 1:20 • zwymiarowane osie punktów po reorganizacji v2 • GN29 za mikrofalówką PW-2 • KL-Sp przy wejściu • kontrola KL25/HA1',
        'Instalacje elektryczne i Smart Home',
        '1:20',
        m,
        stadium='KOORDYNACYJNY V2 — ELEKTRYKA / SH',
    )
    r.rzutnia(22, 74, 326, 324, (5200, -8300), sc)
    r.polnoc(336, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=False)
    _draw_el_overlay_113(r, sc, mode='elektryka', include_vent=False)

    W = r.wymiary
    W([3735, 4155, 4640, 4945, 6020, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-8825, -8300, -8220, -8100, -7920, -7820, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA SYMBOLI ELEKTRYCZNYCH I SMART HOME (1.13):', 22, 61, 2.0, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawa sufitowa liniowa LED Sp1 (4000 K, oś x=4945)', 22, 54),
        ('O-LED', 'Profile LED 24 V: Sp2a (pod półką PE 180 cm), Sp2b (wnęka mikrofalówki PW-2)', 22, 47),
        ('E-GNIAZDO', 'Gniazda 230 V: GN29 (mikrofala, Q27), GN28 (AirFryer, Q26), GN83 (blat E), GN27 (chłodziarka, Q08)', 22, 40),
        ('E-STEROWANIE', 'Przyciski SELV 24 V: KL-Sp (spiżarnia, po lewej) + kontrola KL25/HA1 na ZS-0 (bez kolizji z pivotem)', 22, 33),
        ('T-AUTOMATYKA', 'Czujnik obecności CZ4 (24 V → Sp1+Sp2) + czujka ciepła SATEL DET03 (Z30)', 22, 26),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.7)

    pk = _pk_113()
    order = ['Sp1', 'Sp2a', 'Sp2b', 'CZ4', 'KL-Sp', 'DET03', 'GN29', 'GN28', 'GN83', 'GN27']
    short_d = {
        'Sp1': 'Oprawa liniowa LED 4000 K (oś sufitu x=4945)',
        'Sp2a': 'Profil LED 24 V pod dolną półką wschodnią PE (180 cm)',
        'Sp2b': 'Profil LED 24 V we wnęce mikrofalówki PW-2 (ściana zach.)',
        'CZ4': 'Czujnik obecności PIR/HF 24 V (oś x=4945) → Sp1+Sp2',
        'KL-Sp': 'Przycisk 1-klaw. 24 V przy wejściu (po lewej od pivotu)',
        'DET03': 'Czujka ciepła SATEL (oś x=4945, strefa AGD)',
        'GN29': 'Gniazdo 2×2P+Z za wnęką mikrofalówki PW-2 (ściana zach.)',
        'GN28': 'Gniazdo 2×2P+Z nad blatem PE-3: AirFryer (dedyk. Q26)',
        'GN83': 'Gniazdo 2×2P+Z nad blatem PE-1/2: robot + opiekacz/blender',
        'GN27': 'Gniazdo 1×2P+Z w PE-2 (zasilanie chłodziarki PE-1, Q08)',
    }
    rows = []
    for pid in order:
        p = pk[pid]
        ht = 'sufit' if p['z'] >= 2750 else f"+{p['z']}"
        obw = p['obwod'].replace('— (SELV 24 V z PS24)', 'SELV 24V').replace('— (SATEL)', 'SATEL')
        rows.append((pid, ht, p['rozdz'], obw[:11], p['kanal'][:18], short_d[pid]))
    y_t = r.tabela(
        356, 396,
        [('ID', 15), ('h mm', 13), ('Rozdz.', 14), ('Obwód', 22), ('Moduł / kanał', 36), ('Funkcja i lokalizacja (v2)', 128)],
        rows, h=1.75, pad=0.65, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH I SMART HOME — SPIŻARNIA 1.13'
    )
    uw_e = (
        'KOORDYNACJA Z DRZWIAMI PIVOTOWYMI I OBWODAMI:\n'
        '1. Przeniesienie mikrofalówki na ścianę zachodnią PW-2 (obwód RA-Q27, GN29) i pozostawienie AirFryera na ścianie wschodniej PE-3 (obwód RA-Q26, GN28) rozdziela dwa największe odbiory mocy na dwa niezależne obwody B16 — można używać ich równocześnie!\n'
        '2. Drzwi pivotowe KB-2 (oś x=5620, ogon 260 mm w kuchnię) kończą się 860 mm przed panelem ZS-0, więc włącznik KL25 i tablet HA1 pozostają na swoim miejscu bez kolizji.\n'
        '3. Nowy przycisk 1-klaw. KL-Sp (h+1100) umieszczono po lewej stronie wejścia (x=4640) — równolegle z czujnikiem CZ4 (wejście IO1.DI09).'
    )
    r.pakapit(uw_e, 356, y_t - 5, 228, 1.85)

    out_path = OUT_DXF / 'IE-1.13_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3B: SANITARNE I WENTYLACJA 1.13 (1:20)
def build_sanitarne_113():
    sc = 20
    r = Rys(
        'A2',
        'IS-1.13',
        '1.13 Spiżarnia — Instalacje sanitarne i wentylacja (BEZ CO, pion S1, W-1.13)',
        'Skala 1:20 • pomieszczenie chłodne bez podłogówki • rozwiązanie kolizji pionu S1 z drzwiami pivotowymi (Z-3) • wywiew 50 m³/h nad AirFryerem (Z-6)',
        'Instalacje sanitarne i wentylacja',
        '1:20',
        m,
        stadium='KOORDYNACYJNY V2 — SANITARNE / WENTYLACJA',
    )
    r.rzutnia(22, 74, 326, 324, (5200, -8300), sc)
    r.polnoc(336, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=False)

    # 1. Cała spiżarnia 1.13 = STREFA CHŁODNA BEZ OGRZEWANIA PODŁOGOWEGO!
    bx_no = box(3740, -8820, 6300, -7020)
    r.wielokat(bx_no, 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    r.linia((3740, -8820), (6300, -7020), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    r.linia((3740, -7020), (6300, -8820), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    _mtekst(r, '1.13 SPIŻARNIA — POMIESZCZENIE CHŁODNE\nBEZ PĘTLI OGRZEWANIA PODŁOGOWEGO', (4945, -7820), 1.6, sc, 'MC', 'K-STREFA', gr=True, tlo=True)

    # 2. KOLIZJA PIONU S1 (stare położenie z PW IS x=5300..5650 wprost na drzwiach pivotowych!) vs NOWE S1 (x=4385..4700, Z-3!)
    r.wielokat(box(5300, -8825, 5650, -8600), 'K-KOLIZJA', linetype='KRESKOWA', lineweight=35)
    r.linia((5300, -8712), (4720, -8712), 'K-KOLIZJA', lineweight=25)
    r.lam([(4790, -8680), (4720, -8712), (4790, -8744)], 'K-KOLIZJA', lineweight=25)
    _mtekst(r, 'STARY S1 (PW IS)\nKOLIZJA Z PIVOTEM!', (5475, -8470), 1.4, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True)
    # Nowy pion S1 (5 rur w rzędzie: ZW 25, CWU 20, CYR 16, CO 2×26 → piętro 2.03/CO03)
    r.wypelnij(box(4385, -8825, 4700, -8695), (210, 238, 222), w='W-WYPELNIENIE')
    r.wielokat(box(4385, -8825, 4700, -8695), 'S-WOD-ZW', lineweight=35)
    for rx in (4425, 4480, 4535, 4595, 4655):
        r.m.add_circle((rx, -8760), 18, dxfattribs={'layer': 'S-WOD-ZW', 'lineweight': 20})
    r.linia((4540, -8695), (4540, -8440), 'S-WOD-ZW', lineweight=18)
    _mtekst(r, 'NOWY PION S1 (Z-3)\n5 rur w rzędzie (4385..4700)', (4540, -8340), 1.35, sc, 'MC', 'S-WOD-ZW', gr=True, tlo=True)

    # 3. Trasa wody ZW 16×2 z S1 do stacji robota RB1 (Z-4) oraz kolektor podposadzkowy KB Ø110 pod kuchnią/schodami
    r.lam([(4545, -8760), (4545, -8650), (4900, -8650), (4900, -9050), (6860, -9050), (6860, -8620)], 'S-WOD-ZW', zam=False, lineweight=30)
    r.tekst('ZW 16×2 w EPS → robot RB1 (Z-4)', (5880, -9020), 1.4, sc, 'BC', 'S-WOD-ZW', gr=True, tlo=True)
    r.lam([(3400, -9150), (7050, -9150)], 'S-KAN', zam=False, lineweight=40)
    r.tekst('Kolektor KB Ø110 PVC-U (pod płytą, PW IS)', (5140, -9220), 1.4, sc, 'TC', 'S-KAN', gr=True, tlo=True)

    # 4. WENTYLACJA MECHANICZNA W-1.13 (50 m³/h, 2 × kanał płaski 51×132 w warstwie stropu nad AirFryerem PE-3! Zgoda Z-6)
    wx, wy = Y['wentylacja']['W-1.13']['xy']  # (5700, -7320)
    _sym_wywiew(r, wx, wy, sc)
    # 2 równoległe płaskie kanały 51×132 biegnące na zachód w stropie do centrali Q600 (1.14)
    r.lam([(wx, wy + 55), (3400, wy + 55)], 'S-WENT-KANAL', zam=False, lineweight=30)
    r.lam([(wx, wy - 55), (3400, wy - 55)], 'S-WENT-KANAL', zam=False, lineweight=30)
    _mtekst(r, 'W-1.13: 50 m³/h (Z-6)\n2× płaska 51×132 w stropie\n(nad AirFryerem PE-3)', (wx - 110, wy - 190), 1.35, sc, 'MR', 'S-WENTYLACJA', gr=True, tlo=True)
    # Szczelina transferowa 10 mm pod drzwiami pivotowymi KB-2 (dopływ powietrza z kuchni!)
    r.tekst('← dopływ: szczelina 10 mm pod drzwiami KB-2 (89 cm²)', (5140, -8920), 1.35, sc, 'MC', 'S-WENTYLACJA', tlo=True)

    W = r.wymiary
    W([3735, 4385, 4700, 5700, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-9150, -8825, -8695, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA INSTALACJI SANITARNYCH I WENTYLACJI (1.13):', 22, 61, 2.0, gr=True)
    for lay, txt, lx, ly in [
        ('S-WENTYLACJA', 'Anemostat wywiewny W-1.13 Ø125 (50 m³/h nad AirFryerem PE-3, zgoda Z-6)', 22, 54),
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
        ('Wywiew W-1.13 (Z-6)', 'Zwiększenie z 20 na 50 m³/h (2 kanały płaskie 51×132 w stropie) i przesunięcie bezpośrednio nad strefę AirFryera (x=5700, y=-7320) — szybkie usuwanie ciepła (~2 kW) i zapachów.'),
        ('Dopływ powietrza', 'Podcięcie / szczelina 10 mm pod skrzydłem drzwi pivotowych KB-2 (powierzchnia czynna ~89 cm²).'),
        ('Okno O11 (Z-5)', 'Okno podawcze do garażu w klasie odporności ogniowej EI 30 ze szczelnością dymową/spalinową.'),
    ]
    r.tabela(356, 396, [('Zagadnienie IS', 44), ('Rozwiązanie projektowe i wymagane uzgodnienia branżowe', 184)], tab_s, h=1.85, pad=0.85, tytul='KOORDYNACJA SANITARNA I WENTYLACYJNA SPIŻARNI 1.13 (V2)')

    out_path = OUT_DXF / 'IS-1.13_Sanitarne_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_113()
    f2 = build_rozwiniecia_113()
    f3 = build_elektryka_113()
    f4 = build_sanitarne_113()
    print(f'CAD SPIZARNIA OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
