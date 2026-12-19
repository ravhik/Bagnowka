# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Spiżarni 1.13 (wersja v4).

Układ v4 (100% zgodny z uwagami inwestora i fotorealistycznym modelem P4):
  - ZERO szuflad — 100% proste otwarte półki na spójnych poziomach (+45 / +91 / +123 / +156 / +190 / +224 cm),
  - ZERO wolnej dziury po lewej od okna — blat L (B-P) styka się bezpośrednio z regałem PW (x=4155) i przechodzi płynnie w półkę +91 cm;
    NAPRZECIWKO OKNA O11 NIC NIE STOI (wolny blat przeładunkowy z garażu),
  - ZERO martwych narożników pod blatem — ciągła otwarta półka podblatowa PB-U (+45 cm) BEZ słupków i przegród w OBU narożnikach NW i NE,
  - Mikrofalówka na prostej półce regału zachodniego PW-2 (+123 cm, gniazdo GN29 z tyłu),
  - W pełni zagospodarowana STREFA PRZY DRZWIACH (pokazana na rzucie F-1.13_01, Widoku E na F-1.13_02 i renderze 20_spizarnia_strefa_drzwi.png):
      * nisza obok pionu S1 ze składanym 2-stopniowym stołkiem-drabinką + drzwiczki rewizyjne S1,
      * włącznik KL-Sp (+110 cm), dębowa listwa z 4 haczykami na torby/fartuchy (+134 cm), 3 płytkie dębowe półeczki 53,5×13 cm (+156/+190/+224 cm),
      * 6 wąskich półek dębowych w prawym ościeżu tunelu drzwi pivotowych KB-2 (dostępnych od kuchni, 0 kolizji z drzwiami!).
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

    # STREFA PRZY DRZWIACH WEWNĄTRZ SPIŻARNI (ściana południowa x=4155..4700, gł. 130 mm!):
    # 1) Wnęka na składany stołek-drabinkę (x=4160..4380) + 2) Obudowa pionu S1 (x=4385..4700) + nad całością półeczki 13 cm i wieszaki!
    r.wypelnij(box(4385, -8825, 4700, -8695), (224, 224, 224), w='W-WYPELNIENIE')
    r.wielokat(box(4385, -8825, 4700, -8695), 'A-SCIANA-WYKONCZ', lineweight=25)
    r.wypelnij(box(4160, -8825, 4385, -8695), (238, 226, 210) if detailed else (246, 244, 240), w='W-WYPELNIENIE')
    r.wielokat(box(4160, -8825, 4385, -8695), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)
    if detailed:
        # Półeczki płytkie PS-P nad całością (4160..4695, gł. 130 mm) — linia przerywana A-NAD
        r.wielokat(box(4160, -8825, 4695, -8695), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        r.tekst('Stołek', (4272, -8760), 1.15, sc, 'MC', 'X-OPISY')
        r.tekst('S1 (Z-3)', (4542, -8760), 1.25, sc, 'MC', 'X-OPISY')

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

    # 6 wąskich półek dębowych w prawym ościeżu tunelu pivot (x=5685..5862, y=-9550..-9015 — poza torem skrzydła!)
    r.wypelnij(box(5685, -9550, 5880, -9015), (235, 224, 208) if detailed else (248, 248, 246), w='W-WYPELNIENIE')
    r.wielokat(box(5685, -9550, 5880, -9015), w_z, lineweight=20 if detailed else 11)
    if detailed:
        r.tekst('6 półek 18', (5782, -9280), 1.05, sc, 'MC', 'X-OPISY', rot=90)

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

    # DRZWI PIVOTOWE KB-2 (szer. 1140 mm: x=4740..5880, OŚ PIVOTU x=5639, y=-9592: 898 wew. / 240 zew.)
    _draw_pivot_door(r, (5639, -9592), len_left=898, len_right=240, thickness=46)
    if detailed:
        r.odnosnik((5639, -9592), (5950, -9960), 'Oś zawiasu PIVOT x=5639 (900 wew. / 240 zew.)', sc, h=1.5, w='A-STOLARKA')

    # ZABUDOWA SPIŻARNI 1.13 V4 — PROSTE PÓŁKI + BLAT L BEZPOŚREDNIO DO REGAŁU PW + OTWARTE OBA NAROŻNIKI NW/NE!
    # 1. Regał zachodni PW (650 + 650 + 495: x=3740..4155, y=-8815..-7020)
    for j, (ya, yb, lbl) in enumerate([
        (-8815, -8165, 'PW-1\nPÓŁKI'),
        (-8165, -7515, 'PW-2\nMIKROFALA'),
        (-7515, -7020, 'PW-3\n(+91=BLAT)'),
    ]):
        bx = box(3740, ya, 4155, yb)
        r.wypelnij(bx, (240, 244, 238) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
        r.wielokat(bx, w_z, lineweight=lw_z)
        if detailed:
            if j == 1:
                r.wielokat(box(3755, ya + 80, 4135, yb - 80), 'W-AGD', lineweight=20)
                _mtekst(r, 'MIKROFALA\nna półce +123', (3945, (ya + yb) / 2), 1.15, sc, 'MC', 'W-AGD', gr=True)
            else:
                _mtekst(r, lbl, (3945, (ya + yb) / 2), 1.2, sc, 'MC', 'X-OPISY')

    # 2. BLAT L (B-P): OD SAMEGO REGAŁU PW (x=4155!) przez okno O11 (gł. 500 mm) do ściany wsch. (gł. 600 mm)
    blat_poly = Polygon([(4155, -7015), (6305, -7015), (6305, -8825), (5705, -8825), (5705, -7515), (4155, -7515)])
    r.wypelnij(blat_poly, (244, 240, 234) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
    r.wielokat(blat_poly, w_z, lineweight=lw_z)

    if detailed:
        # Przegroda przy chłodziarce (y=-8215); w OBU narożnikach NW i NE ZERO pionowych przegród pod blatem!
        r.linia((5705, -8215), (6305, -8215), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=18)
        # Półki wiszące PE1 (gł. 300: x=6005..6305) i ciągła półka nad oknem PN0 (x=4155..6005, gł. 260)
        r.linia((6005, -8825), (6005, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        r.linia((4155, -7275), (6005, -7275), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        # 4 skrzynki na warzywa pod blatem północnym (przerywane — pod blatem)
        for sx0, sx1 in ((4200, 4540), (4580, 4920), (4960, 5300), (5340, 5680)):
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
        _mtekst(r, 'WOLNY BLAT PRZED OKNEM O11 (155×50)\n(pod spodem: otwarta półka + 4 skrzynki)', (5000, -7165), 1.2, sc, 'MC', 'X-OPISY', tlo=True)


def _draw_el_overlay_113(r, sc, mode='funkcja', include_vent=True):
    pk = _pk_113()
    went = Y['wentylacja']

    if mode == 'elektryka':
        r.linia((4945, -8825), (4945, -7015), 'A-OSIE', lineweight=9)
        r.linia((6040, -8800), (6040, -7040), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((4175, -7240), (5980, -7240), 'O-LED', linetype='KRESKOWA', lineweight=35)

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
    r.odnosnik((p['x'] + 80, p['y']), (4320, -7840), 'GN29 h+1340 (Q27)' if mode == 'elektryka' else 'GN29 h134', sc, h=1.4, w='E-GNIAZDO')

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
    r.tekst('KL-Sp h+1100' if mode == 'elektryka' else 'KL-Sp', (p['x'] - 60, p['y'] + 165), 1.4, sc, 'BR', 'E-STEROWANIE', gr=True, tlo=True)

    _sym_lacznik(r, 6570, -9615, sc, klaw=2, angle_deg=270)
    _sym_czujnik(r, 6650, -9655, sc, code='HA', layer='T-AUTOMATYKA')
    r.tekst('KL25 + HA1 (ZS-0, bez kolizji z pivotem!)', (6600, -9840), 1.4, sc, 'TC', 'E-STEROWANIE', gr=True, tlo=True)

    if mode == 'elektryka':
        _sym_wypust24(r, 6040, -7920, sc)
        r.tekst('Sp2a LED', (6040, -7780), 1.35, sc, 'BC', 'O-LED', gr=True, tlo=True)
        _sym_wypust24(r, 5080, -7240, sc)
        r.tekst('Sp2b LED (PW→O11→PE)', (5080, -7140), 1.3, sc, 'BC', 'O-LED', gr=True, tlo=True)

    if include_vent:
        wx, wy = went['W-1.13']['xy']
        _sym_wywiew(r, wx, wy, sc)
        r.tekst('W-1.13 (50 m³/h)' if mode == 'elektryka' else 'W-1.13', (wx - 90, wy - 190), 1.4, sc, 'TR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY 1:20 (V4)
def build_rzut_113():
    sc = 20
    r = Rys(
        'A2',
        'F-1.13_01',
        '1.13 Spiżarnia — Rzut wykonawczy (v4: proste półki, blat do PW, strefa drzwi)',
        'Skala 1:20 • cięcie +1,10 m • ZERO szuflad • blat L płynnie do PW (+91 cm) • otwarte oba narożniki NW/NE • pełne zagospodarowanie strefy przy drzwiach',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='KONCEPCJA WYKONAWCZA V4 — DO AKCEPTACJI INWESTORA',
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
        ('02', 3945, -7640),  # PW-2 mikrofalówka
        ('03', 3945, -7140),  # PW-3 zlicowany z blatem +91
        ('04', 4980, -7410),  # Blat PN pod oknem + 4 skrzynki
        ('05', 5800, -7880),  # Blat PE + otwarte półki PB-U
        ('06', 5800, -8620),  # Chłodziarka + robot
        ('07', 4430, -8560),  # Strefa przy drzwiach wew. (stołek + wieszaki + półeczki nad S1)
        ('08', 5639, -9180),  # Drzwi pivot KB-2 + 6 półek tunelu
    ]:
        r.numer(nr, (px, py), sc, r=2.05, h=1.7)

    _draw_view_marker(r, 5260, -8120, 1, 0, 'A', sc)   # ściana wsch. PE
    _draw_view_marker(r, 4620, -8120, -1, 0, 'B', sc)  # ściana zach. PW
    _draw_view_marker(r, 4945, -7640, 0, 1, 'C', sc)   # ściana płn. O11
    _draw_view_marker(r, 5140, -10120, 0, 1, 'D', sc)  # elewacja kuchni KB
    _draw_view_marker(r, 4945, -8480, 0, -1, 'E', sc)  # NOWY: ściana płd. — strefa przy drzwiach!

    W = r.wymiary
    W([3735, 4155, 4680, 5600, 5705, 6305], -6380, sc, 'x', -6760, 'mm', strona=1)
    W([3735, 6305], -6160, sc, 'x', -6760, 'mm', strona=1)
    W([-9615, -8960, -8825, -8165, -7515, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)
    W([-8825, -7015], 2980, sc, 'y', 3480, 'mm', strona=1)
    W([3761, 4740, 5639, 5880, 6480, 6720], -10280, sc, 'x', -9615, 'mm', strona=-1)
    W([4155, 5705], -8040, sc, 'x', -8080, 'mm', strona=1)
    W([4740, 5616], -8620, sc, 'x', -8700, 'mm', strona=1)

    tab_store = [
        ('01', 'PW-1 (65×41,5)', '6 prostych półek (+45/+91/+123/+156/+190/+224, ZERO szuflad): zgrzewki wody/napoje, słoiki, puszki, makarony, mąka, kosze papieru.'),
        ('02', 'PW-2 (65×41,5)', 'Proste półki + MIKROFALÓWKA na półce +123 cm (GN29 z tyłu); pod blatem OTWARTY w narożnik NW (bez ścianki); karma psa 25 l, słoiki, kawa.'),
        ('03', 'PW-3 (49,5×41,5)', 'Regał narożny NW nad blatem — blat pod oknem przechodzi BEZPOŚREDNIO w półkę +91 cm (zero dziury!); pod blatem otwarta półka PB-U.'),
        ('04', 'Blat PN pod O11', 'Ciągły blat B1 155×50 cm (+91 cm) od PW do PE — NAPRZECIWKO OKNA NIC NIE STOI. Pod blatem otwarta półka (kosze) + 4 skrzynki na warzywa.'),
        ('05', 'Blat PE + róg NE', 'Blat roboczy 181×60 cm na AGD (AirFryer pod W-1.13, blender, opiekacz, robot). Pod blatem ciągła półka PB-U bez słupka i przegród w rogu NE.'),
        ('06', 'Chłodziarka PE', 'Chłodziarka podblatowa 55×58×85 przy wejściu wsch. (GN27 za otwartą półką obok, dostęp bez odsuwania); wyżej 3 dębowe półki PE1 z LED Sp2a.'),
        ('07', 'Strefa drzwi wew.', 'Ściana płd. (56,5 cm obok D4, Widok E): dół wnęka na składany stołek-drabinkę + rewizja S1; KL-Sp +110; listwa z 4 hakami na torby +134; 3 płytkie półeczki dębowe 13 cm (+156/+190/+224).'),
        ('08', 'Pivot KB-2 + tunel', 'Skrzydło 1140×2200 (podział 570+570 spójny z 600 piekarnika); oś pivot x=5639 (900 wew. / 240 zew.); za ogonem 6 wąskich półek dębowych 18 cm od kuchni (0 kolizji!).'),
    ]
    y_t = r.tabela(
        356, 396,
        [('Poz', 10), ('Strefa / Moduł', 36), ('Co dokładnie jest przechowywane i jak działa ergonomia (v4)', 182)],
        tab_store, h=1.68, pad=0.58, tytul='PLAN PRZECHOWYWANIA I UKŁAD FUNKCJONALNY SPIŻARNI 1.13 (V4)'
    )

    tab_erg = [
        ('Wolne przejście środkowe między PW a blatem PE', '1550 mm', '≥ 1000 mm', 'OK'),
        ('Styk blatu pod oknem z regałem zachodnim PW', '0 mm (ciągły +91)', 'bez dziury', 'OK'),
        ('Martwe / zablokowane narożniki pod blatem (NW i NE)', '0 szt. (otwarta PB-U)', '0 szt.', 'OK'),
        ('Szuflady w spiżarni (wymaganie: tylko proste półki)', '0 szt.', '0 szt.', 'OK'),
        ('Światło przejścia drzwi pivotowych KB-2 (po Z-1)', '860 mm', '≥ 750 mm', 'OK'),
        ('Odległość ogona drzwi pivotowych od KL25/HA1 / półwyspu', '720 mm / 954 mm', '≥ 100 / 750 mm', 'OK'),
    ]
    y_t = r.tabela(
        356, y_t - 4,
        [('Kryterium ergonomii i koordynacji', 112), ('Projekt v4', 42), ('Wymagane', 44), ('Ocena', 30)],
        tab_erg, h=1.68, pad=0.55, tytul='KONTROLA ERGONOMII, KINEMATYKI DRZWI PIVOTOWYCH I KOLIZJI'
    )

    uw = (
        'UWAGI WYKONAWCZE V4: 1. W całej spiżarni wyłącznie proste otwarte półki (zero szuflad) na wspólnych poziomach +45/+91/+156/+190/+224 cm. '
        '2. Blat pod oknem O11 przechodzi bezpośrednio w półkę regału PW (+91 cm); w obu narożnikach pod blatem (NW i NE) brak przegród pionowych. '
        '3. Rozwinięcia wszystkich 4 ścian spiżarni (A, B, C + strefa przy drzwiach E) i elewacja kuchni D na arkuszu F-1.13_02.'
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
        '1.13 Spiżarnia — Rozwinięcia wszystkich ścian (A, B, C, E strefa drzwi) + Kuchnia KB (D)',
        'Skala 1:20 • wymiary od ±0,00 • proste półki bez szuflad • blat płynnie w PW (+91) • pełny widok strefy przy drzwiach (E) • fronty KB 45+45 | 57+57 | 60',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='KONCEPCJA WYKONAWCZA V4 — DO AKCEPTACJI INWESTORA',
    )
    # 2 czyste rzędy 1:20:
    # Rząd 1 (y_model = 0..3100): Widok A (0..1810), Widok B (2360..4170), Widok C (4740..7310) -> rzutnia górna x=18..396 (378 mm = 7560 mm + marginesy)
    # Rząd 2 (y_model = -3700..-600): Widok E strefa drzwi (0..2570), Widok D kuchnia KB (3180..5899) -> rzutnia dolna x=18..396
    # Całość w jednej rzutni obejmującej x=-420..7620 (8040 mm / 20 = 402 mm papieru -> x_pap=16..418? Nie! Mamy 556 mm papieru, tabliczka jest w x=404..584, y=10..66!)
    # Dlatego użyjmy 2 osobnych rzutni!
    # Rzutnia 1 (górny rząd A, B, C): x_pap=18..574 (szer. 556 mm = 11120 mm modelu!), y_pap=218..390 (wys. 172 mm = 3440 mm modelu!)
    # Rzutnia 2 (dolny rząd E, D): x_pap=18..396 (szer. 378 mm = 7560 mm modelu!), y_pap=22..204 (wys. 182 mm = 3640 mm modelu!)
    # A w wolnym rogu po prawej (x_pap=404..584, y_pap=74..204) czysta tabela wytycznych wszystkich 5 widoków A–E!
    r.rzutnia(18, 218, 556, 172, (4850, 1340), sc)
    r.rzutnia(18, 20, 378, 184, (3050, -2380), sc)
    r.podzialka(28, 12, sc, 2)

    # ===================== RZĄD GÓRNY: WIDOKI A, B, C (y_base = 0) =====================
    r.linia((-80, 0), (10550, 0), 'A-KONTUR', lineweight=35)
    r.linia((-80, 910), (10550, 910), 'A-OSIE', lineweight=9)

    # --- WIDOK A: ŚCIANA WSCHODNIA PE (0..1810) ---
    oxA = 0
    r.wielokat(box(oxA, 0, oxA + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxA, 890, oxA + 1810, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 890, oxA + 1810, 910), 'W-ZABUDOWA', lineweight=30)
    r.wypelnij(box(oxA, 450, oxA + 1200, 468), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, 450, oxA + 1200, 468), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxA + 1200, 0, oxA + 1218, 890), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'OTWARTA PÓŁKA PB-U (+45)\n(zero słupka w rogu NE)', (oxA + 600, 680), 1.25, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Otwarta podłoga: garnki, kosze', (oxA + 600, 220), 1.2, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxA + 1235, 0, oxA + 1785, 850), (226, 228, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + 1235, 0, oxA + 1785, 850), 'W-AGD', lineweight=25)
    _mtekst(r, 'CHŁODZIARKA\n55×85', (oxA + 1510, 430), 1.3, sc, 'MC', 'W-AGD', gr=True)
    for x0, x1, h_a, nm in ((120, 430, 320, 'AirFryer'), (610, 790, 400, 'Blender'), (960, 1250, 200, 'Opiekacz'), (1420, 1660, 360, 'Robot')):
        r.wypelnij(box(oxA + x0, 910, oxA + x1, 910 + h_a), (222, 224, 228), w='W-WYPELNIENIE')
        r.wielokat(box(oxA + x0, 910, oxA + x1, 910 + h_a), 'W-AGD', lineweight=20)
        r.tekst(nm, (oxA + (x0 + x1) / 2, 910 + h_a / 2), 1.15, sc, 'MC', 'W-AGD')
    for zp in (1560, 1900, 2240):
        r.wypelnij(box(oxA, zp, oxA + 1810, zp + 18), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxA, zp, oxA + 1810, zp + 18), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxA + 20, 1552), (oxA + 1790, 1552), 'O-LED', linetype='KRESKOWA', lineweight=35)
    r.tekst('LED Sp2a', (oxA + 905, 1475), 1.3, sc, 'MC', 'O-LED', gr=True)
    for gx, gy, lb in ((470, 1100, 'GN28'), (1300, 1100, 'GN83'), (1100, 460, 'GN27')):
        r.wielokat(box(oxA + gx - 42, gy - 32, oxA + gx + 42, gy + 32), 'E-GNIAZDO', lineweight=25)
        r.tekst(lb, (oxA + gx, gy + 75), 1.25, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    r.wymiary([oxA, oxA + 500, oxA + 1200, oxA + 1810], -210, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 450, 910, 1560, 1900, 2240, 2800], -190, sc, 'y', 0, 'mm', strona=1)
    _draw_rzedna(r, -310, 0, 0.0, sc, side=-1)
    _draw_rzedna(r, -310, 2800, 2.80, sc, side=-1)
    r.tekst('WIDOK A — ŚCIANA WSCH. PE (AGD + OTWARTA PÓŁKA PB-U)', (oxA + 905, 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # --- WIDOK B: ŚCIANA ZACHODNIA PW (2500..4310) ---
    oxB = 2500
    r.wielokat(box(oxB, 0, oxB + 1810, 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxB, 0, oxB + 1795, 2480), (246, 244, 240), w='W-WYPELNIENIE')
    # 3 moduły: PW-1 (0..650), PW-2 (650..1300, otwarty w NW pod blatem!), PW-3 (1300..1795, pod blatem otwarty narożnik NW!)
    modsB = [
        (0, 650, [450, 892, 1228, 1560, 1900, 2240], 0, 0),
        (650, 1300, [450, 892, 1210, 1600, 1900, 2240], 0, 892),
        (1300, 1795, [892, 1228, 1560, 1900, 2240], 892, 892),
    ]
    for xa, xb, plk, zL, zP in modsB:
        r.linia((oxB + xa, zL), (oxB + xa, 2480), 'W-ZABUDOWA', lineweight=25)
        r.linia((oxB + xb, zP), (oxB + xb, 2480), 'W-ZABUDOWA', lineweight=25)
        r.linia((oxB + xa, 2480), (oxB + xb, 2480), 'W-ZABUDOWA', lineweight=25)
        for zp in plk:
            r.wypelnij(box(oxB + xa + 12, zp, oxB + xb - 12, zp + 18), (235, 232, 226), w='W-WYPELNIENIE')
            r.wielokat(box(oxB + xa + 12, zp, oxB + xb - 12, zp + 18), 'W-ZABUDOWA', lineweight=18)
    # Ciągła półka PB-U pod blatem w narożniku NW (1300..1795, z=450)
    r.wypelnij(box(oxB + 1300, 450, oxB + 1795, 468), (235, 232, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxB + 1300, 450, oxB + 1795, 468), 'W-ZABUDOWA', lineweight=18)
    _mtekst(r, 'Woda / napoje', (oxB + 325, 225), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Słoiki / puszki', (oxB + 325, 675), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Makarony, mąka,\nkasze, płatki', (oxB + 325, 1730), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Karma psa 25 l', (oxB + 975, 225), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Słoiki / zapasy', (oxB + 975, 675), 1.15, sc, 'MC', 'X-OPISY')
    r.wypelnij(box(oxB + 730, 1228, oxB + 1220, 1518), (218, 220, 224), w='W-WYPELNIENIE')
    r.wielokat(box(oxB + 730, 1228, oxB + 1220, 1518), 'W-AGD', lineweight=28)
    _mtekst(r, 'MIKROFALÓWKA\n(+123, GN29)', (oxB + 975, 1375), 1.15, sc, 'MC', 'W-AGD', gr=True)
    _mtekst(r, 'Kawa, wypieki', (oxB + 975, 2070), 1.15, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'OTWARTY\nNAROŻNIK NW\n(PB-U +45)', (oxB + 1548, 225), 1.1, sc, 'MC', 'K-STREFA')
    _mtekst(r, 'Blat → półka\n+91 (chlebak)', (oxB + 1548, 1070), 1.1, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'Ręczniki pap.,\nkosze sez.', (oxB + 1548, 1730), 1.1, sc, 'MC', 'X-OPISY')
    r.wymiary([oxB, oxB + 650, oxB + 1300, oxB + 1795], -210, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 450, 910, 1228, 1600, 2480, 2800], oxB - 180, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANA ZACH. PW (PROSTE PÓŁKI + MIKROFALA)', (oxB + 905, 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # --- WIDOK C: ŚCIANA PÓŁNOCNA Z OKNEM O11 I BLATEM BEZPOŚREDNIO DO PW (5020..7590) ---
    oxC = 5020
    r.wielokat(box(oxC, 0, oxC + 2570, 2800), 'A-KONTUR', lineweight=30)
    # Regał PW-3 nad blatem (0..420, z=910..2480) + otwarty narożnik NW pod blatem (0..420, z=0..890)!
    r.wypelnij(box(oxC, 910, oxC + 420, 2480), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 910, oxC + 420, 2480), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'PW-3\n(nad blatem)', (oxC + 210, 1680), 1.2, sc, 'MC', 'X-OPISY')
    # Blat L od samego PW (x=420..2570, h +890..+910) przechodzący w półkę PW-3 (+892..+910)!
    r.wypelnij(box(oxC, 890, oxC + 2570, 910), (236, 234, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 890, oxC + 2570, 910), 'W-ZABUDOWA', lineweight=30)
    # Ciągła otwarta półka PB-U pod CAŁYM blatem od ściany zach. (0) do ściany wsch. (2570) — ZERO przegród w obu rogach!
    r.wypelnij(box(oxC, 450, oxC + 2570, 468), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 450, oxC + 2570, 468), 'W-ZABUDOWA', lineweight=25)
    # 4 skrzynki na warzywa pod blatem (x=465..1945)
    for sx0, sx1 in ((465, 805), (845, 1185), (1225, 1565), (1605, 1945)):
        r.wypelnij(box(oxC + sx0, 20, oxC + sx1, 320), (234, 218, 196), w='W-WYPELNIENIE')
        r.wielokat(box(oxC + sx0, 20, oxC + sx1, 320), 'W-ZABUDOWA', lineweight=20)
        r.tekst('Warzywa', (oxC + (sx0 + sx1) / 2, 170), 1.0, sc, 'MC', 'X-OPISY')
    _mtekst(r, 'CIĄGŁA OTWARTA PÓŁKA PB-U: kosze (ZERO słupków w obu narożnikach NW i NE!)', (oxC + 1285, 680), 1.2, sc, 'MC', 'X-OPISY')
    # Okno O11 (945..1865, z=910..2010) — PUSTY BLAT PRZED OKNEM!
    r.wypelnij(box(oxC + 945, 910, oxC + 1865, 2010), (232, 244, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 945, 910, oxC + 1865, 2010), 'A-STOLARKA', lineweight=30)
    r.wielokat(box(oxC + 1005, 970, oxC + 1805, 1950), 'A-STOLARKA', lineweight=18)
    _mtekst(r, 'OKNO O11 (EI 30)\nPUSTY BLAT PRZED OKNEM!', (oxC + 1405, 1480), 1.25, sc, 'MC', 'A-STOLARKA', gr=True, tlo=True)
    # AirFryer po prawej + ciągła półka PN0 od PW (420) do PE1 (2270) z LED Sp2b
    r.wypelnij(box(oxC + 2085, 910, oxC + 2455, 1230), (220, 222, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 2085, 910, oxC + 2455, 1230), 'W-AGD', lineweight=22)
    r.tekst('AirFryer', (oxC + 2270, 1070), 1.15, sc, 'MC', 'W-AGD')
    r.wypelnij(box(oxC + 420, 2060, oxC + 2270, 2078), (228, 208, 184), w='W-WYPELNIENIE')
    r.wielokat(box(oxC + 420, 2060, oxC + 2270, 2078), 'W-ZABUDOWA', lineweight=20)
    r.linia((oxC + 440, 2045), (oxC + 2250, 2045), 'O-LED', linetype='KRESKOWA', lineweight=30)
    r.tekst('LED Sp2b (PW→O11→PE)', (oxC + 1405, 2135), 1.2, sc, 'BC', 'O-LED', gr=True)
    for zp in (1560, 1900, 2240):
        r.wielokat(box(oxC + 2270, zp, oxC + 2570, zp + 18), 'W-ZABUDOWA', lineweight=20)
    r.wymiary([oxC, oxC + 420, oxC + 945, oxC + 1865, oxC + 1970, oxC + 2570], -210, sc, 'x', 0, 'mm', strona=-1)
    r.tekst('WIDOK C — ŚCIANA PŁN. O11 (BLAT DO PW + OTWARTE ROGI NW/NE)', (oxC + 1285, 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # ===================== RZĄD DOLNY: WIDOK E (STREFA PRZY DRZWIACH!) + WIDOK D (KUCHNIA KB) =====================
    y2 = -3750
    r.linia((-80, y2), (6450, y2), 'A-KONTUR', lineweight=35)
    r.linia((-80, y2 + 910), (6450, y2 + 910), 'A-OSIE', lineweight=9)
    r.linia((-80, y2 + 2200), (6450, y2 + 2200), 'A-OSIE', lineweight=9)

    # --- WIDOK E: ŚCIANA POŁUDNIOWA WEWNĄTRZ SPIŻARNI — STREFA PRZY DRZWIACH (0..2570, patrząc na południe: E=lewo 0..600, drzwi 635..1585, pas S1+stołek 1585..2150, PW-1 2150..2570!) ---
    # Uwaga: patrząc od wnętrza spiżarni NA POŁUDNIE (-Y), lewa strona to WSCHÓD (x_świat=6305 -> oxE=0), prawa strona to ZACHÓD (x_świat=3735 -> oxE=2570)!
    oxE = 0
    r.wielokat(box(oxE, y2, oxE + 2570, y2 + 2800), 'A-KONTUR', lineweight=30)
    # Lewa strona (wschód, 0..600): przekrój/bok blatu PE, chłodziarki i 3 półek PE1
    r.wypelnij(box(oxE, y2, oxE + 600, y2 + 910), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxE, y2, oxE + 600, y2 + 910), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'Bok PE\n(chłodziarka\n+ blat)', (oxE + 300, y2 + 455), 1.15, sc, 'MC', 'X-OPISY')
    for zp in (1560, 1900, 2240):
        r.wielokat(box(oxE, y2 + zp, oxE + 300, y2 + zp + 18), 'W-ZABUDOWA', lineweight=20)
    # Środek (635..1585 = 950 mm): OTWÓR DRZWI PIVOTOWYCH D4 (wys. 2200) + nad nim obudowa odsadzki pionu S1 (2350..2800)!
    r.wypelnij(box(oxE + 635, y2, oxE + 1585, y2 + 2200), (242, 236, 228), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 635, y2, oxE + 1585, y2 + 2200), 'A-STOLARKA', lineweight=30)
    r.linia((oxE + 665, y2), (oxE + 665, y2 + 2200), 'A-OSIE', lineweight=20)
    _mtekst(r, 'DRZWI PIVOTOWE KB-2\n(otwór D4 950 × 2200)\notwierane wzdłuż lewego ościeża\n(światło przejścia 86 cm)', (oxE + 1110, y2 + 1160), 1.2, sc, 'MC', 'A-STOLARKA', gr=True, tlo=True)
    r.wypelnij(box(oxE + 705, y2 + 2350, oxE + 1920, y2 + 2800), (232, 232, 230), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 705, y2 + 2350, oxE + 1920, y2 + 2800), 'A-SCIANA-WYKONCZ', lineweight=20)
    r.tekst('Obudowa odsadzki pionu S1 (+235..+280)', (oxE + 1310, y2 + 2575), 1.15, sc, 'MC', 'X-OPISY')
    # Prawa strona od drzwi (1605..2150 = 545 mm między D4 a PW-1!): ZAGOSPODAROWANA STREFA PRZY DRZWIACH!
    # 1) Obudowa pionu S1 (1605..1920, wys. 0..2350) z drzwiczkami rewizyjnymi (300..750) i przyciskiem KL-Sp (+1100)!
    r.wypelnij(box(oxE + 1605, y2, oxE + 1920, y2 + 1560), (236, 236, 234), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 1605, y2, oxE + 1920, y2 + 2350), 'A-SCIANA-WYKONCZ', lineweight=20)
    r.wielokat(box(oxE + 1645, y2 + 280, oxE + 1880, y2 + 760), 'W-ZABUDOWA', linetype='KRESKOWA', lineweight=18)
    _mtekst(r, 'Rewizja\npionu S1', (oxE + 1762, y2 + 520), 1.1, sc, 'MC', 'X-OPISY')
    # Przycisk KL-Sp (+1100)
    r.wielokat(box(oxE + 1635, y2 + 1065, oxE + 1715, y2 + 1145), 'E-STEROWANIE', lineweight=25)
    r.tekst('KL-Sp', (oxE + 1785, y2 + 1105), 1.15, sc, 'ML', 'E-STEROWANIE', gr=True)
    # 2) Wnęka 23 cm obok pionu S1 (1920..2150, z=0..880): składany 2-stopniowy stołek-drabinka!
    r.wypelnij(box(oxE + 1930, y2, oxE + 2130, y2 + 740), (228, 208, 184), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 1930, y2, oxE + 2130, y2 + 740), 'W-MEBLE', lineweight=22)
    r.linia((oxE + 1950, y2 + 250), (oxE + 2110, y2 + 250), 'W-MEBLE', lineweight=18)
    r.linia((oxE + 1950, y2 + 530), (oxE + 2110, y2 + 530), 'W-MEBLE', lineweight=18)
    _mtekst(r, 'Stołek\nskład.', (oxE + 2030, y2 + 390), 1.05, sc, 'MC', 'X-OPISY', gr=True)
    # 3) Dębowa listwa z 3 haczykami na torby/fartuchy NA obudowie pionu S1 (1620..1905, z=1360..1440)
    r.wypelnij(box(oxE + 1620, y2 + 1360, oxE + 1905, y2 + 1440), (218, 194, 166), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 1620, y2 + 1360, oxE + 1905, y2 + 1440), 'W-ZABUDOWA', lineweight=20)
    r.tekst('3 haki', (oxE + 1762, y2 + 1400), 1.0, sc, 'MC', 'X-OPISY')
    # 4) 5 płytkich półeczek dębowych w niszy obok pionu S1 (1925..2145, gł. 13 cm, zlicowane z PW-1: +91/+123/+156/+190/+224)
    for zp in (892, 1228, 1560, 1900, 2240):
        r.wypelnij(box(oxE + 1925, y2 + zp, oxE + 2145, y2 + zp + 18), (228, 208, 184), w='W-WYPELNIENIE')
        r.wielokat(box(oxE + 1925, y2 + zp, oxE + 2145, y2 + zp + 18), 'W-ZABUDOWA', lineweight=20)
    _mtekst(r, '5 półek\nwnęki\n(folie)', (oxE + 2035, y2 + 1740), 0.95, sc, 'MC', 'X-OPISY')
    # Prawa krawędź (zachód, 2150..2570): bok regału PW-1
    r.wypelnij(box(oxE + 2150, y2, oxE + 2570, y2 + 2480), (238, 236, 232), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 2150, y2, oxE + 2570, y2 + 2480), 'W-ZABUDOWA', lineweight=25)
    _mtekst(r, 'Bok PW-1\n415', (oxE + 2360, y2 + 1300), 1.25, sc, 'MC', 'X-OPISY')

    r.wymiary([oxE, oxE + 635, oxE + 1585, oxE + 1920, oxE + 2150, oxE + 2570], y2 - 210, sc, 'x', y2, 'mm', strona=-1)
    r.wymiary([y2, y2 + 740, y2 + 1100, y2 + 1380, y2 + 1560, y2 + 2200, y2 + 2800], -190, sc, 'y', 0, 'mm', strona=1)
    r.tekst('WIDOK E — STREFA PRZY DRZWIACH WEWNĄTRZ SPIŻARNI (ŚCIANA PŁD.)', (oxE + 1285, y2 + 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # --- WIDOK D: ELEWACJA ZABUDOWY WYSOKIEJ KUCHNI KB (3180..5899) ---
    oxD = 3180
    r.wielokat(box(oxD, y2, oxD + 2719, y2 + 2800), 'A-KONTUR', lineweight=30)
    r.wypelnij(box(oxD, y2, oxD + 2719, y2 + 100), (130, 126, 122), w='W-WYPELNIENIE')
    r.wielokat(box(oxD, y2, oxD + 2719, y2 + 100), 'W-ZABUDOWA', lineweight=20)
    r.wypelnij(box(oxD, y2 + 100, oxD + 2719, y2 + 2780), (236, 228, 218), w='W-WYPELNIENIE')
    r.wypelnij(box(oxD + 19, y2, oxD + 919, y2 + 2195), (50, 52, 56), w='W-WYPELNIENIE')
    r.wypelnij(box(oxD + 119, y2, oxD + 819, y2 + 2000), (88, 92, 98), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 119, y2, oxD + 819, y2 + 2000), 'W-AGD', lineweight=25)
    _mtekst(r, 'LODÓWKA\nHaier 70\n(wnęka 900)', (oxD + 469, y2 + 1100), 1.3, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD + 19, y2 + 2200, oxD + 469, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 469, y2 + 2200, oxD + 919, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 919, y2, oxD + 979, y2 + 2780), 'W-ZABUDOWA', lineweight=20)
    r.wielokat(box(oxD + 979, y2 + 100, oxD + 1549, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1549, y2 + 100, oxD + 2119, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 979, y2 + 2200, oxD + 1549, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 1549, y2 + 2200, oxD + 2119, y2 + 2780), 'W-ZABUDOWA', lineweight=25)
    r.linia((oxD + 1878, y2), (oxD + 1878, y2 + 2300), 'A-OSIE', lineweight=25)
    # Zaznaczenie ukrytych za ogonem 6 półek dębowych w tunelu (1924..2101)
    for zp in (300, 600, 900, 1200, 1500, 1850):
        r.linia((oxD + 1924, y2 + zp), (oxD + 2101, y2 + zp), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    _mtekst(r, 'DRZWI PIVOT\n(570 + 570)', (oxD + 1410, y2 + 1520), 1.3, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('OŚ PIVOT + półki 18 cm', (oxD + 1878, y2 + 1150), 1.15, sc, 'MC', 'A-OSIE', rot=90, gr=True, tlo=True)
    r.wielokat(box(oxD + 2119, y2 + 100, oxD + 2719, y2 + 495), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, y2 + 495, oxD + 2719, y2 + 890), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxD + 2124, y2 + 910, oxD + 2714, y2 + 1505), (56, 58, 62), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 2124, y2 + 910, oxD + 2714, y2 + 1505), 'W-AGD', lineweight=25)
    _mtekst(r, 'PIEKARNIK\n600', (oxD + 2419, y2 + 1210), 1.3, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.wielokat(box(oxD + 2119, y2 + 1505, oxD + 2719, y2 + 2200), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxD + 2119, y2 + 2200, oxD + 2719, y2 + 2780), 'W-ZABUDOWA', lineweight=25)

    r.wymiary([oxD, oxD + 469, oxD + 979, oxD + 1549, oxD + 1878, oxD + 2119, oxD + 2719], y2 - 210, sc, 'x', y2, 'mm', strona=-1)
    r.wymiary([y2, y2 + 100, y2 + 910, y2 + 1505, y2 + 2200, y2 + 2780], oxD + 2900, sc, 'y', oxD + 2719, 'mm', strona=-1)
    r.tekst('WIDOK D — FRONTY KUCHNI KB (450+450 | 570+570 PIVOT | 600)', (oxD + 1360, y2 + 2970), 1.75, sc, 'MC', 'X-OPISY', gr=True)

    # Tabela wytycznych w prawym dolnym pasie nad tabliczką (x_pap=404..584, y_pap=204..72)
    tab_w = [
        ('Widok A — PE', 'Blat B1 181×60 (+91) na AGD; pod nim chłodziarka + ciągła półka PB-U (zero słupka w rogu NE); wyżej 3 półki dębowe PE1 z LED Sp2a.'),
        ('Widok B — PW', 'Proste otwarte półki (ZERO szuflad) zlicowane z blatem +91; mikrofalówka w PW-2 (+123, GN29); pod blatem otwarty narożnik NW.'),
        ('Widok C — O11', 'Blat przechodzi bezpośrednio w półkę PW-3 (+91) — zero wolnej dziury! Przed oknem pusto; pod spodem 4 skrzynki na warzywa + półka PB-U.'),
        ('Widok E — Drzwi', 'Strefa wejściowa wew. (56,5 cm): na obudowie pionu S1 rewizja, włącznik KL-Sp (+110) i listwa z 3 hakami (+136); obok w niszy 23 cm składany stołek-drabinka i 5 płytkich półek dębowych 13 cm zlicowanych z PW-1.'),
        ('Widok D — KB', 'Spójne fronty F4: 450+450 | 570+570 pivot (oś 24 cm od piekarnika) | 600. Za ogonem 6 wąskich półek dębowych 18 cm w tunelu (0 kolizji!).'),
    ]
    r.tabela(404, 204, [('Widok', 28), ('Wytyczne stolarskie (Spiżarnia 1.13 v4)', 152)], tab_w, h=1.65, pad=0.65, tytul='ZESTAWIENIE ROZWINIĘĆ (A–E)')

    out_path = OUT_DXF / 'F-1.13_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3A: ELEKTRYKA I SMART HOME 1.13 (V4)
def build_elektryka_113():
    sc = 20
    r = Rys(
        'A2',
        'IE-1.13',
        '1.13 Spiżarnia — Instalacja elektryczna, oświetlenie i Smart Home (v4)',
        'Skala 1:20 • zwymiarowane osie punktów v4 • GN29 za mikrofalówką PW-2 (+1340) • ciągły LED Sp2b nad blatem PN • KL-Sp przy drzwiach',
        'Instalacje elektryczne i Smart Home',
        '1:20',
        m,
        stadium='KOORDYNACYJNY V4 — ELEKTRYKA / SH',
    )
    r.rzutnia(22, 74, 326, 324, (5200, -8300), sc)
    r.polnoc(336, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_113(r, sc, detailed=False)
    _draw_el_overlay_113(r, sc, mode='elektryka', include_vent=False)

    W = r.wymiary
    W([3735, 4640, 4945, 5080, 6040, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-8825, -8300, -8180, -8100, -7840, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA SYMBOLI ELEKTRYCZNYCH I SMART HOME (1.13 V4):', 22, 61, 2.0, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawa sufitowa liniowa LED Sp1 (4000 K, oś x=4945)', 22, 54),
        ('O-LED', 'Profile LED 24 V: Sp2a (pod półką PE1 180 cm), Sp2b (ciągły pod półką PN0 od PW przez O11 do PE1)', 22, 47),
        ('E-GNIAZDO', 'Gniazda 230 V: GN29 (mikrofala PW-2 h+1340, Q27), GN28 (AirFryer, Q26), GN83 (blat E), GN27 (chłodziarka, Q08)', 22, 40),
        ('E-STEROWANIE', 'Przyciski SELV 24 V: KL-Sp (strefa przy drzwiach, h+1100) + kontrola KL25/HA1 na ZS-0 (bez kolizji)', 22, 33),
        ('T-AUTOMATYKA', 'Czujnik obecności CZ4 (24 V → Sp1+Sp2) + czujka ciepła SATEL DET03 (Z30)', 22, 26),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.7)

    pk = _pk_113()
    order = ['Sp1', 'Sp2a', 'Sp2b', 'CZ4', 'KL-Sp', 'DET03', 'GN29', 'GN28', 'GN83', 'GN27']
    short_d = {
        'Sp1': 'Oprawa liniowa LED 4000 K (oś sufitu x=4945)',
        'Sp2a': 'Profil LED 24 V pod dolną półką wschodnią PE1 (180 cm)',
        'Sp2b': 'Profil LED 24 V pod półką PN0 (ciągły od PW przez O11 do PE1)',
        'CZ4': 'Czujnik obecności PIR/HF 24 V (oś x=4945) → Sp1+Sp2',
        'KL-Sp': 'Przycisk 1-klaw. 24 V w strefie przy drzwiach (obok S1)',
        'DET03': 'Czujka ciepła SATEL (oś x=4945, strefa AGD)',
        'GN29': 'Gniazdo 2×2P+Z na ścianie zach. PW-2 za mikrofalówką (+1340)',
        'GN28': 'Gniazdo 2×2P+Z nad blatem wsch. (róg NE): AirFryer (Q26)',
        'GN83': 'Gniazdo 2×2P+Z nad blatem wsch.: opiekacz, blender, robot',
        'GN27': 'Gniazdo 1×2P+Z za otwartą półką PB-U (chłodziarka, Q08)',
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
        [('ID', 15), ('h mm', 13), ('Rozdz.', 14), ('Obwód', 22), ('Moduł / kanał', 36), ('Funkcja i lokalizacja (v4)', 128)],
        rows, h=1.75, pad=0.65, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH I SMART HOME — SPIŻARNIA 1.13'
    )
    uw_e = (
        'KOORDYNACJA Z DRZWIAMI PIVOTOWYMI I OBWODAMI (V4):\n'
        '1. Mikrofalówka na półce PW-2 (RA-Q27, GN29 h+1340) i AirFryer w rogu NE (RA-Q26, GN28) pracują na dwóch niezależnych obwodach B16.\n'
        '2. Drzwi pivotowe KB-2 (oś x=5639, ogon 240 mm) kończą się 720 mm przed panelem ZS-0 — włącznik KL25 i tablet HA1 zostają bez zmian.\n'
        '3. Przycisk KL-Sp (h+1100, x=4640) na obudowie pionu S1 w strefie wejściowej działa równolegle z czujnikiem obecności CZ4 (IO1.DI09).'
    )
    r.pakapit(uw_e, 356, y_t - 5, 228, 1.85)

    out_path = OUT_DXF / 'IE-1.13_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3B: SANITARNE I WENTYLACJA 1.13 (V4)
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
        stadium='KOORDYNACYJNY V4 — SANITARNE / WENTYLACJA',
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

    wx, wy = Y['wentylacja']['W-1.13']['xy']
    _sym_wywiew(r, wx, wy, sc)
    r.lam([(wx, wy + 55), (3400, wy + 55)], 'S-WENT-KANAL', zam=False, lineweight=30)
    r.lam([(wx, wy - 55), (3400, wy - 55)], 'S-WENT-KANAL', zam=False, lineweight=30)
    _mtekst(r, 'W-1.13: 50 m³/h (Z-6)\n2× płaska 51×132 w stropie\n(nad AirFryerem w rogu NE)', (wx - 110, wy - 190), 1.35, sc, 'MR', 'S-WENTYLACJA', gr=True, tlo=True)
    r.tekst('← dopływ: szczelina 10 mm pod drzwiami KB-2 (89 cm²)', (5140, -8920), 1.35, sc, 'MC', 'S-WENTYLACJA', tlo=True)

    W = r.wymiary
    W([3735, 4385, 4700, 5950, 6305], -6460, sc, 'x', -6760, 'mm', strona=1)
    W([-9150, -8825, -8695, -7320, -7015], 3200, sc, 'y', 3480, 'mm', strona=1)

    r.pt('LEGENDA INSTALACJI SANITARNYCH I WENTYLACJI (1.13 V4):', 22, 61, 2.0, gr=True)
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
        ('Pion S1 (Z-3)', 'Przesunięcie z x=5,30–5,65 na x=4,39–4,70 (5 rur w rzędzie, obudowa 31,5×13 cm z rewizją w strefie drzwi), odsadzka pod stropem (+2,35..+2,80) do przepustu z PW IS.'),
        ('Wywiew W-1.13 (Z-6)', 'Zwiększenie z 20 na 50 m³/h (2 kanały płaskie 51×132 w stropie) i przesunięcie nad AirFryer w rogu NE (x=5950, y=-7320).'),
        ('Dopływ powietrza', 'Podcięcie / szczelina 10 mm pod skrzydłem drzwi pivotowych KB-2 (powierzchnia czynna ~89 cm²).'),
        ('Okno O11 (Z-5)', 'Okno podawcze do garażu w klasie odporności ogniowej EI 30 ze szczelnością dymową/spalinową.'),
    ]
    r.tabela(356, 396, [('Zagadnienie IS', 44), ('Rozwiązanie projektowe i wymagane uzgodnienia branżowe', 184)], tab_s, h=1.85, pad=0.85, tytul='KOORDYNACJA SANITARNA I WENTYLACYJNA SPIŻARNI 1.13 (V4)')

    out_path = OUT_DXF / 'IS-1.13_Sanitarne_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_113()
    f2 = build_rozwiniecia_113()
    f3 = build_elektryka_113()
    f4 = build_sanitarne_113()
    print(f'CAD SPIZARNIA V4 OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
