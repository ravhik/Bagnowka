# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla pomieszczeń (DXF → CADCraft MCP → DWG + PDF).

Wszystkie wymiary i punkty instalacyjne pobierane są bezpośrednio ze źródeł SSOT
(01_Baza_Domu/budynek.yaml, 01_Baza_Domu/instalacje/*.yaml|json, 02_Kondygnacje/*/pokoj.yaml).

Arkusze dla 1.01 Wiatrołap + 1.12 Garderoba wejściowa:
  - F-1.01_1.12_01_Rzut        (01_funkcja/, 1:20, A2): rzut wykonawczy funkcji z nakładką koordynacyjną punktów
                               instalacyjnych (oprawy, LED, gniazda, łączniki, czujniki, wentylacja — osobne warstwy CAD).
  - F-1.01_1.12_02_Rozwiniecia (01_funkcja/, 1:20, A2): Widok A (SW09), Widok B (E06 loft), Widok C (E12a+R240)
                               z naniesionym osprzętem i wysokościami montażu od ±0,00.
  - I-1.01_1.12_Instalacje     (03_instalacje/, 1:20, A2): dedykowany arkusz wykonawczy instalacji 1.01+1.12 —
                               zwymiarowane osie punktów EL/SH/SSWiN/WENT, pętla podłogówki CO02.01 z wyłączeniami
                               pod zabudowami, rurka czujnika TP01 oraz pełna tabela obwodów, rozdzielnic i kanałów BoneIO.
"""
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import Polygon, box

from bagnowka.cad import Rys
from model_pt2 import B, M, O, Y, m, pts


def _pk_101_112():
    """Zwraca słownik punktów 1.01 i 1.12 bezpośrednio z SSOT (pts z model_pt2)."""
    out = {}
    for pid, a in pts.items():
        if a[0] in ('1.01', '1.12'):
            out[pid] = {
                'id': pid, 'pom': a[0], 'typ': a[1],
                'x': a[2], 'y': a[3], 'z': a[4],
                'kanal': a[5], 'obwod': a[6], 'kod': a[7],
                'opis': a[8], 'rozdz': a[9], 'zr': a[10], 'uw': a[11],
            }
    return out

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
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    tip = (x + ux * (rad * 1.95), y + uy * (rad * 1.95))
    b1 = (x + ux * (rad * 1.05) + px * (rad * 0.65), y + uy * (rad * 1.05) + py * (rad * 0.65))
    b2 = (x + ux * (rad * 1.05) - px * (rad * 0.65), y + uy * (rad * 1.05) - py * (rad * 0.65))
    r.wypelnij(Polygon([tip, b1, b2]), (30, 30, 30), w='X-PRZEKROJ')


def _draw_elev_swing(r, x0, y0, x1, y1, hinge_side='L'):
    """Symbol kierunku otwierania skrzydła w widoku elewacyjnym."""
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


# ====================================================================== SYMBOLE INSTALACYJNE PN-EN 60617 (MODEL 1:20)
def _sym_oprawa(r, x, y, sc, night=False):
    """Oprawa oświetleniowa sufitowa (downlight) lub ścienna nocna — PN-EN 60617."""
    rad = (2.2 if not night else 1.7) * sc
    r.wypelnij(Polygon(_arc_pts(x, y, rad, 0, 360, 20)), (255, 250, 245), w='W-WYPELNIENIE')
    r.m.add_circle((x, y), rad, dxfattribs={'layer': 'O-OPRAWA', 'lineweight': 35})
    d = rad * 0.707
    r.linia((x - d, y - d), (x + d, y + d), 'O-OPRAWA', lineweight=25)
    r.linia((x - d, y + d), (x + d, y - d), 'O-OPRAWA', lineweight=25)
    if night:
        r.m.add_circle((x, y), rad * 0.45, dxfattribs={'layer': 'O-OPRAWA', 'lineweight': 25})


def _sym_gniazdo(r, x, y, sc, angle_deg=180, puszka24=False):
    """Gniazdo 2P+Z (półkole z bolcem PE skierowane od ściany) lub puszka 24 V."""
    rad = 2.0 * sc
    if puszka24:
        r.wypelnij(box(x - rad, y - rad, x + rad, y + rad), (255, 248, 242), w='W-WYPELNIENIE')
        r.wielokat(box(x - rad, y - rad, x + rad, y + rad), 'O-LED', lineweight=25)
        r.tekst('24V', (x, y), 1.15, sc, 'MC', 'O-LED', gr=True, rejestruj=False)
        return
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    cx, cy = x + ux * (rad * 0.9), y + uy * (rad * 0.9)
    arc = _arc_pts(cx, cy, rad, angle_deg - 90, angle_deg + 90, 14)
    r.lam(arc, 'E-GNIAZDO', zam=False, lineweight=30)
    r.linia((cx - px * rad, cy - py * rad), (cx + px * rad, cy + py * rad), 'E-GNIAZDO', lineweight=25)
    # Bolec PE + wypust do ściany
    r.linia((x, y), (cx + ux * (rad * 1.45), cy + uy * (rad * 1.45)), 'E-GNIAZDO', lineweight=30)
    r.linia((cx + ux * rad - px * (rad * 0.45), cy + uy * rad - py * (rad * 0.45)),
            (cx + ux * rad + px * (rad * 0.45), cy + uy * rad + py * (rad * 0.45)), 'E-GNIAZDO', lineweight=25)


def _sym_lacznik(r, x, y, sc, klaw=2, angle_deg=270):
    """Przycisk / łącznik monostabilny PN-EN 60617 (kółko z flagą 1- lub 2-klawiszową)."""
    rad = 1.6 * sc
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    cx, cy = x + ux * (rad * 1.1), y + uy * (rad * 1.1)
    r.wypelnij(Polygon(_arc_pts(cx, cy, rad, 0, 360, 16)), (240, 246, 255), w='W-WYPELNIENIE')
    r.m.add_circle((cx, cy), rad, dxfattribs={'layer': 'E-STEROWANIE', 'lineweight': 30})
    tip = (cx + ux * (rad * 2.2) + px * (rad * 0.9), cy + uy * (rad * 2.2) + py * (rad * 0.9))
    r.linia((cx + ux * rad, cy + uy * rad), tip, 'E-STEROWANIE', lineweight=30)
    r.linia(tip, (tip[0] + px * (rad * 0.8), tip[1] + py * (rad * 0.8)), 'E-STEROWANIE', lineweight=30)
    if klaw >= 2:
        mid = (cx + ux * (rad * 1.75) + px * (rad * 0.72), cy + uy * (rad * 1.75) + py * (rad * 0.72))
        r.linia(mid, (mid[0] + px * (rad * 0.8), mid[1] + py * (rad * 0.8)), 'E-STEROWANIE', lineweight=25)


def _sym_czujnik(r, x, y, sc, code='MW', layer='T-AUTOMATYKA'):
    """Czujnik obecności / temperatury / alarmu — czytelny kwadrat/kółko z kodem."""
    rad = 2.1 * sc
    if code in ('MW', 'CZ'):
        r.wypelnij(Polygon(_arc_pts(x, y, rad, 0, 360, 20)), (236, 248, 238), w='W-WYPELNIENIE')
        r.m.add_circle((x, y), rad, dxfattribs={'layer': layer, 'lineweight': 30})
        r.m.add_circle((x, y), rad * 0.68, dxfattribs={'layer': layer, 'lineweight': 13})
    else:
        r.wypelnij(box(x - rad, y - rad, x + rad, y + rad), (255, 246, 232) if layer == 'T-SSWIN' else (236, 248, 238), w='W-WYPELNIENIE')
        r.wielokat(box(x - rad, y - rad, x + rad, y + rad), layer, lineweight=30)
    r.tekst(code, (x, y), 1.35, sc, 'MC', layer, gr=True, rejestruj=False)


def _sym_wywiew(r, x, y, sc):
    """Anemostat wywiewny Ø125 (kółko z przekątnym krzyżem i grotem do środka)."""
    rad = 2.8 * sc
    r.wypelnij(Polygon(_arc_pts(x, y, rad, 0, 360, 24)), (236, 248, 252), w='W-WYPELNIENIE')
    r.m.add_circle((x, y), rad, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 30})
    r.m.add_circle((x, y), rad * 0.45, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 18})
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        r.linia((x + rad * 0.45 * math.cos(a), y + rad * 0.45 * math.sin(a)),
                (x + rad * math.cos(a), y + rad * math.sin(a)), 'S-WENTYLACJA', lineweight=20)


def _draw_arch_bg_101_112(r, sc, detailed=True):
    """Wspólny podkład architektoniczny (ściany, stolarka, meble) dla arkuszy F-01 i I-01 (100% SSOT)."""
    reg = box(6220, -8600, 11720, -4420)
    for sid, sd in B.sciany.items():
        if sd['kond'] != 0 or sid == 'SW07':
            continue
        mats = sd.get('mat', ['SILIKAT'])
        for rc in sd.get('rdzen', []):
            if sid == 'SW08' and rc[0] >= 7860:
                continue
            g = box(*rc).intersection(reg)
            if g.is_empty or g.area < 100:
                continue
            r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
            if detailed:
                r.kreskuj(g, mats[0], sc)
            r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=50 if (detailed and sd['klasa'] in ('zewn', 'nosna')) else 30)
        for oc in sd.get('ociep', []):
            g = box(*oc).intersection(reg)
            if g.is_empty or g.area < 100:
                continue
            if detailed:
                r.kreskuj(g, mats[1] if len(mats) > 1 else 'EPS', sc)
            r.wielokat(g, 'A-SCIANA-WYKONCZ', lineweight=13)

    for tk in ('T-0.1/4', 'T-0.1/5'):
        tc = B.d['trzpienie']['parter'].get(tk)
        if tc:
            g = box(*tc).intersection(reg)
            if not g.is_empty:
                r.wypelnij(g, (212, 212, 212) if detailed else (232, 232, 232), w='W-WYPELNIENIE')
                if detailed:
                    r.kreskuj(g, 'ZELBET', sc)
                r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=50 if detailed else 30)

    for p1, p2 in [
        ((6575, -8304), (9900, -8304)),
        ((6575, -8304), (6575, -6515)),
        ((6575, -6515), (7860, -6515)),
        ((7875, -6380), (7875, -5920)),
        ((7875, -5000), (7875, -4915)),
        ((7875, -4915), (9280, -4915)),
        ((11260, -4915), (11525, -4915)),
        ((11525, -4915), (11525, -8304)),
    ]:
        r.linia(p1, p2, 'A-SCIANA-WYKONCZ', lineweight=25 if detailed else 18)

    if detailed:
        for gx in range(7000, 11520, 600):
            r.linia((gx, -8300), (gx, -4920), 'A-POSADZKA', lineweight=9)
        for gy in (-8300, -7100, -5900):
            r.linia((6580, gy), (11520, gy), 'A-POSADZKA', lineweight=9)

    # Stolarka: Dz1, D-1.15a, E06, E13
    r.wielokat(box(9280, -4820, 11260, -4740), 'A-STOLARKA', lineweight=25 if detailed else 18)
    for ox0, ox1 in ((9280, 9350), (10130, 10200), (11190, 11260)):
        r.wielokat(box(ox0, -4900, ox1, -4660), 'A-STOLARKA', lineweight=20)
    r.linia((9350, -4780), (10130, -4780), 'A-STOLARKA', lineweight=13)
    _draw_door_swing(r, (11190, -4660), 1033, 180, -90)
    r.tekst('Dz1 198/230', (9740 if not detailed else 10270, -4560), 1.8, sc, 'BC', 'A-STOLARKA', gr=True, tlo=True)

    r.wielokat(box(7620, -5920, 7860, -5865), 'A-STOLARKA', lineweight=20)
    r.wielokat(box(7620, -5055, 7860, -5000), 'A-STOLARKA', lineweight=20)
    _draw_door_swing(r, (7845, -5055), 810, 270, 90)
    if detailed:
        r.tekst('D-1.15a 92/208 EI30', (7420, -5460), 1.75, sc, 'MR', 'A-STOLARKA', gr=True, tlo=True)

    for rx0, rx1 in ((9900, 9932), (10511, 10543), (11493, 11525)):
        r.wypelnij(box(rx0, -8319, rx1, -8269), (40, 40, 40) if detailed else (120, 120, 120), w='A-STOLARKA')
        r.wielokat(box(rx0, -8319, rx1, -8269), 'A-STOLARKA', lineweight=30 if detailed else 18)
    r.linia((9932, -8299), (10511, -8299), 'A-STOLARKA', lineweight=13)
    r.linia((9932, -8289), (10511, -8289), 'A-STOLARKA', lineweight=13)
    _draw_door_swing(r, (11493, -8319), 950, 180, 90)
    if detailed:
        r.lam(_arc_pts(11493, -8269, 950, 180, 90, 24), 'K-STREFA', zam=False, linetype='KRESKOWA', lineweight=13)
        r.tekst('zasięg R=950 (+240 mm)', (11030, -7640), 1.55, sc, 'MC', 'K-STREFA', tlo=True)

    r.wielokat(box(6860, -6460, 8855, -6435), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    r.wypelnij(box(7260, -6445, 8290, -6405), (225, 220, 212) if detailed else (240, 240, 240), w='W-WYPELNIENIE')
    r.wielokat(box(7260, -6445, 8290, -6405), 'A-STOLARKA', lineweight=25 if detailed else 13)
    if detailed:
        r.linia((7950, -6340), (7450, -6340), 'A-OTWIERANIE', linetype='CONTINUOUS', lineweight=18)
        r.lam([(7530, -6305), (7450, -6340), (7530, -6375)], 'A-OTWIERANIE', linetype='CONTINUOUS', lineweight=18)

    # Zabudowy — na rzucie instalacyjnym w stonowanym podkładzie (cienkie linie, jasne tło)
    lw_z = 30 if detailed else 13
    lw_i = 18 if detailed else 9
    w_z = 'W-ZABUDOWA' if detailed else 'A-PODKLAD'

    for bx, col in [
        (box(8240, -8304, 9340, -7724), (242, 245, 240)),
        (box(7160, -8304, 8240, -7724), (235, 242, 238)),
        (box(6575, -8304, 7160, -6550), (242, 245, 240)),
        (box(8855, -7724, 9340, -6780), (246, 240, 232)),
        (box(9340, -8304, 9900, -6590), (242, 234, 222)),
    ]:
        r.wypelnij(bx, col if detailed else (247, 247, 245), w='W-WYPELNIENIE')
        r.wielokat(bx, w_z, lineweight=lw_z)

    if detailed:
        r.wielokat(box(8258, -8286, 9322, -7743), 'W-ZABUDOWA', lineweight=13)
        _draw_hanger_bar(r, 8258, -8286, 9322, -7743, horizontal=True)
        r.linia((7700, -8304), (7700, -7724), 'W-ZABUDOWA', lineweight=18)
        r.linia((7160, -7743), (8240, -7743), 'W-ZABUDOWA', lineweight=13)
        for xa, xb in ((7178, 7691), (7709, 8222)):
            r.linia((xa, -8286), (xb, -7743), 'W-FRONTY', lineweight=9)
            r.linia((xa, -7743), (xb, -8286), 'W-FRONTY', lineweight=9)
        r.linia((6575, -7184), (7160, -7184), 'W-ZABUDOWA', lineweight=18)
        _draw_hanger_bar(r, 6593, -8286, 7141, -7194, horizontal=False)
        r.linia((6593, -7174), (7141, -6568), 'W-FRONTY', lineweight=9)
        r.linia((6593, -6568), (7141, -7174), 'W-FRONTY', lineweight=9)
        r.wielokat(box(8875, -7700, 9280, -6804), 'W-MEBLE', lineweight=18)
        r.wielokat(box(9280, -7700, 9335, -6804), 'W-MEBLE', lineweight=18)
        for jh in range(4):
            r.m.add_circle((9240, -7590 + jh * 228), 18, dxfattribs={'layer': 'W-FRONTY', 'lineweight': 13})
        r.linia((8855, -7724), (8855, -6780), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        r.linia((9881, -8304), (9881, -6590), 'W-ZABUDOWA', lineweight=13)
        for y_div in (-7733, -7161):
            r.linia((9340, y_div), (9900, y_div), 'W-ZABUDOWA', lineweight=18)
        for ya, yb, hinge_y, a0, sw in [(-8304, -7733, -8304, 90, -90), (-7733, -7161, -7161, 270, 90), (-7161, -6590, -7161, 90, -90)]:
            r.linia((9358, ya + 18), (9881, yb - 18), 'W-FRONTY', lineweight=9)
            r.linia((9358, yb - 18), (9881, ya + 18), 'W-FRONTY', lineweight=9)
            r.lam(_arc_pts(9900, hinge_y, 550, a0, a0 + sw, 14), 'W-FRONTY', linetype='KRESKOWA', lineweight=9)

    # E12b z łukiem R240
    rc_a = 240.0
    cx_a, cy_a = 9900 - rc_a, -6350 - rc_a
    poly_e12b = Polygon([(8855, -6780), (9900, -6780), (9900, -6590)] + _arc_pts(cx_a, cy_a, rc_a, 0, 90, 24) + [(8855, -6350)])
    r.wypelnij(poly_e12b, (242, 234, 222) if detailed else (247, 247, 245), w='W-WYPELNIENIE')
    r.wielokat(poly_e12b, w_z, lineweight=lw_z)
    if detailed:
        r.linia((8855, -6369), (9660, -6369), 'W-ZABUDOWA', lineweight=13)
        r.linia((9258, -6780), (9258, -6350), 'W-ZABUDOWA', lineweight=18)
        r.linia((9660, -6780), (9660, -6350), 'W-ZABUDOWA', lineweight=18)
        for xa, xb, hx_f, a0, sw in [(8855, 9258, 8855, 0, 90), (9258, 9660, 9660, 180, -90)]:
            r.linia((xa + 15, -6762), (xb - 15, -6369), 'W-FRONTY', lineweight=9)
            r.linia((xa + 15, -6369), (xb - 15, -6762), 'W-FRONTY', lineweight=9)
            r.lam(_arc_pts(hx_f, -6350, 390, a0, a0 + sw, 12), 'W-FRONTY', linetype='KRESKOWA', lineweight=9)
        p_arc45 = (cx_a + rc_a * math.cos(math.radians(45)), cy_a + rc_a * math.sin(math.radians(45)))
        r.linia((cx_a, cy_a), p_arc45, 'X-WYMIARY', lineweight=13)
        r.odnosnik(p_arc45, (10020, -6220), 'R240', sc, h=1.7, w='X-WYMIARY')

    # Okładzina SW09 + 2 lustra + LED K2
    y_top = -4915
    for s0, s1, stype in [(0, 300, 'dab'), (300, 680, 'lustro'), (680, 1100, 'dab'), (1100, 2200, 'lustro'), (2200, 2795, 'dab'), (2795, 3389, 'dab')]:
        ya, yb = y_top - s1, y_top - s0
        if stype == 'dab':
            r.wypelnij(box(11495, ya, 11525, yb), (226, 206, 182) if detailed else (244, 240, 234), w='W-WYPELNIENIE')
            r.wielokat(box(11495, ya, 11525, yb), w_z, lineweight=lw_i)
        else:
            r.wypelnij(box(11512, ya, 11525, yb), (210, 232, 240), w='W-WYPELNIENIE')
            r.wielokat(box(11512, ya, 11525, yb), 'A-STOLARKA', lineweight=25)
            r.linia((11504, ya + 15), (11504, yb - 15), 'O-LED', linetype='KRESKOWA', lineweight=40)

    # Konsola E01 + Pufa E04
    r.wypelnij(box(11260, -6015, 11495, -4915), (235, 220, 200) if detailed else (248, 246, 242), w='W-WYPELNIENIE')
    r.wielokat(box(11260, -6015, 11495, -4915), w_z, lineweight=lw_z)
    if detailed:
        r.linia((11260, -5465), (11495, -5465), 'W-ZABUDOWA', lineweight=13)
        r.wielokat(box(11060, -6015, 11260, -4915), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    pcx, pcy, pr = 11250, -5405, 220
    r.wypelnij(Polygon(_arc_pts(pcx, pcy, pr, 0, 360, 36)), (244, 240, 235) if detailed else (250, 249, 247), w='W-WYPELNIENIE')
    r.m.add_circle((pcx, pcy), pr, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 20 if detailed else 9})
    if detailed:
        r.linia((pcx - 90, pcy), (pcx + 90, pcy), 'A-OSIE', lineweight=9)
        r.linia((pcx, pcy - 90), (pcx, pcy + 90), 'A-OSIE', lineweight=9)
    r.wielokat(box(11260, -6015, 11495, -4915), w_z, lineweight=lw_z)


def _draw_inst_overlay_101_112(r, sc, mode='funkcja'):
    """Nakłada punkty instalacyjne 1.01 + 1.12 z SSOT na odpowiednich warstwach PN-EN ISO 13567.
    mode='funkcja': kompaktowe etykiety koordynacyjne (ID + h), aby zachować czytelność funkcji.
    mode='instalacje': pełne etykiety techniczne (ID + h + obwód/moduł) + osie sufitowe + LED szaf."""
    pk = _pk_101_112()
    went = Y['wentylacja']

    # Osie sufitowe (w trybie instalacyjnym) + przerywana linia obwodu oświetlenia K1a–K1d
    if mode == 'instalacje':
        r.linia((10700, -4915), (10700, -8304), 'A-OSIE', lineweight=9)
        r.linia((8010, -6445), (8010, -7724), 'A-OSIE', lineweight=9)
        # Powiązanie grupy oświetlenia K1 (przerywane łuki O-OBWOD)
        r.lam([(8750, -5620), (10700, -5400), (10700, -6600), (10700, -7850)], 'O-OBWOD', linetype='KRESKOWA', lineweight=13)
        # Profile LED zabudowy garderoby 1.12 (Śl2)
        r.linia((7180, -7710), (9320, -7710), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((7175, -6580), (7175, -7710), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((8870, -7700), (8870, -6800), 'O-LED', linetype='KRESKOWA', lineweight=35)

    # 1. Oprawy sufitowe (K1a..d, Śl1)
    for pid, dx, dy, al in [
        ('K1a', -95, 0, 'MR'),
        ('K1b', -95, 0, 'MR'),
        ('K1c', 95, 0, 'ML'),
        ('K1d', 0, 105, 'BC'),
        ('Śl1', 95, 0, 'ML'),
    ]:
        p = pk[pid]
        _sym_oprawa(r, p['x'], p['y'], sc)
        lbl = pid if mode == 'funkcja' else f"{pid} (Q01)" if pid.startswith('K1') else f"{pid} (RA-Q02)"
        r.tekst(lbl, (p['x'] + dx, p['y'] + dy), 1.65, sc, al, 'O-OPRAWA', gr=True, tlo=True)

    # 2. Oprawa nocna KN-P1
    p = pk['KN-P1']
    _sym_oprawa(r, p['x'] - 35, p['y'], sc, night=True)
    r.tekst('KN-P1 h30' if mode == 'funkcja' else 'KN-P1 h+300 (DO03)', (p['x'] - 110, p['y']), 1.55, sc, 'MR', 'O-OPRAWA', gr=True, tlo=True)

    # 3. Puszka 24 V GN86 + LED K2 (za lustrem 2) oraz Śl2 (LED garderoby)
    p = pk['GN86']
    _sym_gniazdo(r, p['x'] - 45, p['y'], sc, puszka24=True)
    if mode == 'instalacje':
        r.odnosnik((p['x'] - 80, p['y']), (11140, -6400), 'GN86/K2 24V h+2000 (PWM2)', sc, h=1.55, w='O-LED')
    else:
        r.tekst('K2/GN86', (11120, -6565), 1.5, sc, 'MR', 'O-LED', gr=True, tlo=True)
    p = pk['Śl2']
    _sym_gniazdo(r, p['x'] + 45, p['y'] + 45, sc, puszka24=True)
    r.tekst('Śl2 LED' if mode == 'funkcja' else 'Śl2 LED 24V h+2100', (p['x'] + 115, p['y'] + 65), 1.5, sc, 'ML', 'O-LED', gr=True, tlo=True)

    # 4. Gniazda 230 V (GN1 pod konsolą na panelu dębowym, GN26 pod siedziskiem E12c)
    p = pk['GN1']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.odnosnik((p['x'] - 80, p['y']), (11060, -5805), 'GN1 h+300' if mode == 'funkcja' else 'GN1 h+300 (Q04)', sc, h=1.55, w='E-GNIAZDO')

    p = pk['GN26']
    _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=180)
    r.tekst('GN26 h30' if mode == 'funkcja' else 'GN26 h+300 (RA-Q28)', (p['x'] - 85, p['y'] - 85), 1.5, sc, 'TR', 'E-GNIAZDO', gr=True, tlo=True)

    # 5. Przyciski / łączniki (KL1 przy Dz1, KL12 przy D-1.15a)
    p = pk['KL1']
    _sym_lacznik(r, p['x'], p['y'], sc, klaw=2, angle_deg=270)
    p_ts = pk['TS01']
    _sym_czujnik(r, p_ts['x'] - 95, p_ts['y'] - 55, sc, code='TS', layer='T-AUTOMATYKA')
    if mode == 'funkcja':
        r.odnosnik((p['x'], p['y']), (11140, -4560), 'KL1 h+1100 / TS01 h+1500', sc, h=1.55, w='E-STEROWANIE')
    else:
        r.odnosnik((p['x'], p['y']), (11140, -4520), 'KL1 h+1100 + TS01 h+1500', sc, h=1.55, w='E-STEROWANIE')

    p = pk['KL12']
    _sym_lacznik(r, p['x'], p['y'], sc, klaw=1, angle_deg=0)
    r.tekst('KL12 h+1050' if mode == 'funkcja' else 'KL12 h+1050 (brama W11)', (p['x'] + 110, p['y']), 1.55, sc, 'ML', 'E-STEROWANIE', gr=True, tlo=True)

    # 6. Czujniki obecności (MW1, CZ3), podłogowy TP01, alarm (PIR01, MAN01, KT01, KT14, KD01/02)
    for pid, code, dx, dy, al in [
        ('MW1', 'MW', -95, 0, 'MR'),
        ('CZ3', 'CZ', 95, 0, 'ML'),
    ]:
        p = pk[pid]
        _sym_czujnik(r, p['x'], p['y'], sc, code=code, layer='T-AUTOMATYKA')
        r.tekst(pid if mode == 'funkcja' else f'{pid} (mmWave 24V)' if pid == 'MW1' else f'{pid} (PIR/HF 24V)', (p['x'] + dx, p['y'] + dy), 1.55, sc, al, 'T-AUTOMATYKA', gr=True, tlo=True)

    p = pk['PIR01']
    _sym_czujnik(r, p['x'], p['y'], sc, code='PIR', layer='T-SSWIN')
    r.odnosnik((p['x'], p['y']), (11780, -4740) if mode == 'instalacje' else (11740, -4560), 'PIR01 h+2600 (Z22)', sc, h=1.5, w='T-SSWIN')

    p = pk['MAN01']
    _sym_czujnik(r, p['x'], p['y'], sc, code='KP', layer='T-SSWIN')
    r.tekst('MAN01 (w E12a)' if mode == 'funkcja' else 'MAN01 h+1450 (szafa E12a)', (p['x'] + 80, p['y'] + 75), 1.5, sc, 'BL', 'T-SSWIN', gr=True, tlo=True)

    if mode == 'instalacje':
        # TP01 (czujnik podłogowy NTC + rurka Ø16 do TS01)
        p = pk['TP01']
        _sym_czujnik(r, p['x'], p['y'], sc, code='TP', layer='T-AUTOMATYKA')
        r.tekst('TP01 (NTC Ø16)', (p['x'] + 85, p['y']), 1.5, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
        r.lam([(p['x'], p['y']), (11140, -6300), (11140, -4970), (11285, -4970)], 'T-AUTOMATYKA', linetype='KROPKOWA', lineweight=18)

        # Kontaktrony i kontrola dostępu przy drzwiach Dz1 i D-1.15a
        for pid, code, dx, dy, al in [
            ('KD01', 'KD', 85, 55, 'BL'),
            ('KD02', 'ZM', -85, 55, 'BR'),
            ('KT01', 'KT', 0, -90, 'TC'),
            ('KT14', 'KT', -100, 0, 'MR'),
        ]:
            p = pk[pid]
            _sym_czujnik(r, p['x'], p['y'], sc, code=code, layer='T-SSWIN')
            r.tekst(f"{pid} h+{p['z']}", (p['x'] + dx, p['y'] + dy), 1.45, sc, al, 'T-SSWIN', gr=True, tlo=True)

    # 7. Anemostaty wywiewne W-1.01 i W-1.12
    for wid, dx, dy, al in [('W-1.01', -105, 0, 'MR'), ('W-1.12', 105, 0, 'ML')]:
        wx, wy = went[wid]['xy']
        _sym_wywiew(r, wx, wy, sc)
        r.tekst(f"{wid} ({went[wid]['q']} m³/h)" if mode == 'instalacje' else wid, (wx + dx, wy + dy), 1.55, sc, al, 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY FUNKCJI 1:20 (01_funkcja/)
def build_rzut_101_112():
    sc = 20
    r = Rys(
        'A2',
        'F-1.01_1.12_01',
        '1.01 Wiatrołap + 1.12 Garderoba — Rzut wykonawczy funkcji + punkty',
        'Skala 1:20 • cięcie +1,10 m • wymiary w mm w świetle tynków • układ W3 v5 + nakładka koordynacyjna punktów EL/SH/WENT',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='WYKONAWCZY — BRAMKA 1 I 2 ZATWIERDZONA',
    )
    cen = (9050, -6600)
    r.rzutnia(22, 16, 358, 382, cen, sc)
    r.polnoc(368, 386, 5.5)
    r.podzialka(28, 12, sc, 2)

    _draw_arch_bg_101_112(r, sc, detailed=True)
    _draw_inst_overlay_101_112(r, sc, mode='funkcja')

    # Oznaczenia pomieszczeń i kółka pozycji 01..11 (rozmieszczone bez kolizji z punktami!)
    r.tekst('1.01 WIATROŁAP', (10260, -7360), 2.1, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('6,45 m² • P1 gres', (10260, -7500), 1.55, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
    r.tekst('1.12 GARDEROBA', (7560, -6860), 2.0, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('5,85 m² • P1 gres', (7560, -7000), 1.5, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)

    for nr_k, px, py in [
        ('01', 11380, -5620),   # E01 konsola
        ('02', 11060, -5405),   # E04 pufa
        ('03', 11380, -6220),   # E05 ściana luster
        ('04', 10220, -8290),   # E06 ścianka loftowa
        ('05', 9620, -7450),    # E12a szafa zamknięta
        ('06', 9260, -6560),    # E12b szafka buty + R240
        ('07', 9095, -6980),    # E12c siedzisko 1.12
        ('08', 8790, -8010),    # E10a drążek
        ('09', 7700, -8010),    # E10b półki
        ('10', 6865, -7420),    # E11 szafa zach.
        ('11', 7780, -6425),    # E13 drzwi przesuwne
    ]:
        r.numer(nr_k, (px, py), sc, r=2.2, h=1.8)

    # Znaczniki kierunków widoków rozwinięć ścian (arkusz 02!)
    _draw_view_marker(r, 11060, -6160, 1, 0, 'A', sc)
    _draw_view_marker(r, 10220, -7960, 0, -1, 'B', sc)
    _draw_view_marker(r, 10220, -7720, -1, 0, 'C', sc)

    # Pełne wymiarowanie architektoniczne w mm
    W = r.wymiary
    W([6575, 7160, 7860, 8855, 9340, 9900, 11260, 11525], -4250, sc, 'x', -4660, 'mm', strona=1)
    W([6320, 6560, 7620, 7860, 9280, 11260, 11540, 11660], -4030, sc, 'x', -4460, 'mm', strona=1)
    W([6575, 9900, 11525], -3810, sc, 'x', -4460, 'mm', strona=1)
    W([-8559, -8304, -7724, -6780, -6515, -6350, -5920, -5000, -4915], 6050, sc, 'y', 6320, 'mm', strona=1)
    W([-8304, -6515, -4915], 5820, sc, 'y', 6320, 'mm', strona=1)
    W([-8304, -7710, -7115, -6015, -5595, -5215, -4915], 11920, sc, 'y', 11660, 'mm', strona=-1)
    W([-8304, -7115, -6015, -4915], 12160, sc, 'y', 11660, 'mm', strona=-1)
    W([6575, 7160, 8240, 9340, 9900, 10543, 11525], -8820, sc, 'x', -8559, 'mm', strona=-1)
    W([9900, 11030, 11260, 11495], -5120, sc, 'x', -5220, 'mm', strona=1)
    W([7160, 8855], -7650, sc, 'x', -7700, 'mm', strona=1)
    W([-7724, -6460], 7260, sc, 'y', 7220, 'mm', strona=1)
    W([7860, 8855], -6260, sc, 'x', -6350, 'mm', strona=1)

    # Tabele po prawej stronie arkusza A2 (x = 388..582)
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
        tab_mod, h=1.8, pad=0.7, tytul='ZESTAWIENIE ZABUDÓW, STOLARKI I WYPOSAŻENIA (1.01 + 1.12)'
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
        388, y_t - 4,
        [('Kryterium ergonomii i bezpieczeństwa', 100), ('Projekt', 38), ('Wymagane', 38), ('Ocena', 18)],
        tab_erg, h=1.8, pad=0.7, tytul='KONTROLA ERGONOMII I KOLIZJI'
    )

    uw = (
        'UWAGI WYKONAWCZE I KOORDYNACJA INSTALACJI:\n'
        '1. Wymiary w mm w świetle wykończonych tynków (15 mm) i gotowej posadzki ±0,00 (P1 gres 1200×600). Pomiar z natury przed produkcją zabudów.\n'
        '2. Punkty świetlne (O-OPRAWA, O-LED), gniazda (E-GNIAZDO), łączniki (E-STEROWANIE), czujniki (T-AUTOMATYKA, T-SSWIN) i wywiewy (S-WENTYLACJA)\n'
        '   naniesiono jako warstwy koordynacyjne CAD (można je włączać/wyłączać w pliku DWG). Pełne zwymiarowanie osi, obwody i pętla CO02.01: ark. I-1.01_1.12.\n'
        '3. Rozwinięcia ścian (Widoki A, B, C) z wysokościami osprzętu od ±0,00: arkusz F-1.01_1.12_02.'
    )
    r.pakapit(uw, 388, y_t - 4, 194, 1.85)

    out_path = OUT_DXF / 'F-1.01_1.12_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: ROZWINIĘCIA ŚCIAN 1:20 (01_funkcja/)
def build_rozwiniecia_101_112():
    sc = 20
    r = Rys(
        'A2',
        'F-1.01_1.12_02',
        '1.01 Wiatrołap + 1.12 Garderoba — Rozwinięcia ścian (Widoki A, B, C)',
        'Skala 1:20 • wymiary w mm od gotowej posadzki ±0,00 • z koordynacją osprzętu elektrycznego, LED K2 i czujników',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='WYKONAWCZY — BRAMKA 1 I 2 ZATWIERDZONA',
    )

    r.rzutnia(22, 148, 550, 240, (4140, 1380), sc)
    r.podzialka(28, 138, sc, 2)

    # -------------------- WIDOK A: ŚCIANA WSCHODNIA SW09 (3389 × 2800) --------------------
    r.wielokat(box(0, 0, 3389, 2800), 'A-KONTUR', lineweight=35)
    for x0, x1 in ((0, 300), (680, 1100), (2200, 2795), (2795, 3389)):
        r.wypelnij(box(x0, 0, x1, 2800), (242, 234, 224), w='W-WYPELNIENIE')
        r.wielokat(box(x0, 0, x1, 2098), 'W-ZABUDOWA', lineweight=25)
        r.wielokat(box(x0, 2102, x1, 2800), 'W-ZABUDOWA', lineweight=25)
    for m0, m1, lbl in ((300, 680, 'LUSTRO 1\n380×2800'), (1100, 2200, 'LUSTRO 2 (PEŁNA POSTAĆ)\n1100×2800')):
        r.wypelnij(box(m0, 0, m1, 2800), (232, 244, 248), w='W-WYPELNIENIE')
        r.wielokat(box(m0, 0, m1, 2800), 'A-STOLARKA', lineweight=30)
        r.linia((m0 + 10, 10), (m0 + 10, 2790), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((m1 - 10, 10), (m1 - 10, 2790), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((m0 + 10, 2790), (m1 - 10, 2790), 'O-LED', linetype='KRESKOWA', lineweight=35)
        mx = (m0 + m1) / 2.0
        for d_s in (-60, 0, 60):
            r.linia((mx - 70 + d_s, 1520 + d_s * 0.4), (mx + 70 + d_s, 1660 + d_s * 0.4), 'A-STOLARKA', lineweight=9)
        r.tekst(lbl.split('\n')[0], (mx, 1850), 1.8, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
        r.tekst(lbl.split('\n')[1], (mx, 1730), 1.65, sc, 'MC', 'X-OPISY', tlo=True)

    # Konsola E01 + Pufa E04
    r.wypelnij(box(0, 760, 1100, 910), (228, 212, 194), w='W-WYPELNIENIE')
    r.wielokat(box(0, 760, 1100, 910), 'W-ZABUDOWA', lineweight=35)
    r.linia((550, 760), (550, 910), 'W-ZABUDOWA', lineweight=20)
    r.linia((0, 892), (1100, 892), 'W-ZABUDOWA', lineweight=13)
    r.tekst('E01 konsola dąb', (550, 835), 1.65, sc, 'MC', 'X-OPISY', gr=True)

    r.wypelnij(box(312, 0, 668, 26), (90, 90, 90), w='W-WYPELNIENIE')
    r.wypelnij(box(270, 26, 710, 380), (242, 238, 234), w='W-WYPELNIENIE')
    r.wielokat(box(270, 26, 710, 380), 'W-MEBLE', lineweight=25)
    r.tekst('E04 Ø440', (490, 200), 1.65, sc, 'MC', 'X-OPISY')

    # Punkty instalacyjne na Widoku A (współrzędna u = -4915 - y, h = z!):
    # GN1: y=-5805 -> u=890 (środek panelu dębowego 680..1100), h=300 (pod konsolą E01!)
    r.wielokat(box(890 - 42, 300 - 42, 890 + 42, 300 + 42), 'E-GNIAZDO', lineweight=30)
    r.m.add_circle((890, 300), 22, dxfattribs={'layer': 'E-GNIAZDO', 'lineweight': 20})
    r.tekst('GN1 h+300', (890, 405), 1.5, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    # GN86 (puszka 24V ukryta ZA lustrem 2): y=-6565 -> u=1650, h=2000
    r.wielokat(box(1650 - 42, 2000 - 42, 1650 + 42, 2000 + 42), 'O-LED', linetype='KRESKOWA', lineweight=25)
    r.tekst('GN86 24V (za lustrem, h+2000)', (1650, 2240), 1.5, sc, 'BC', 'O-LED', gr=True, tlo=True)
    # KN-P1 (oprawa nocna dopuszkowa): y=-7412 -> u=2497, h=300
    r.wielokat(box(2497 - 42, 300 - 42, 2497 + 42, 300 + 42), 'O-OPRAWA', lineweight=30)
    r.linia((2497 - 30, 300 - 30), (2497 + 30, 300 + 30), 'O-OPRAWA', lineweight=18)
    r.linia((2497 - 30, 300 + 30), (2497 + 30, 300 - 30), 'O-OPRAWA', lineweight=18)
    r.tekst('KN-P1 h+300', (2497, 410), 1.5, sc, 'BC', 'O-OPRAWA', gr=True, tlo=True)
    # PIR01 (narożnik N-E przy u=45, h=2600)
    r.wielokat(box(18, 2555, 110, 2645), 'T-SSWIN', lineweight=30)
    r.tekst('PIR01 h+2600', (145, 2600), 1.5, sc, 'ML', 'T-SSWIN', gr=True, tlo=True)
    # Rzut KL1 (h+1100) i TS01 (h+1500) na sąsiedniej ścianie płn. SZ14 (przy krawędzi u=0)
    r.linia((0, 1100), (75, 1100), 'E-STEROWANIE', linetype='KRESKOWA', lineweight=18)
    r.tekst('KL1 h+1100 (ścianka płn.)', (100, 1100), 1.45, sc, 'ML', 'E-STEROWANIE', gr=True, tlo=True)
    r.linia((0, 1500), (75, 1500), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=18)
    r.tekst('TS01 h+1500 (ścianka płn.)', (100, 1500), 1.45, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    r.wielokat(box(2439, 8, 3389, 2760), 'K-STREFA', linetype='KRESKOWA', lineweight=13)
    r.tekst('STREFA BEZPIECZNA', (2795, 1340), 1.75, sc, 'MC', 'K-STREFA', gr=True, tlo=True)
    r.tekst('1190 mm > 950 mm drzwi', (2795, 1210), 1.65, sc, 'MC', 'K-STREFA', tlo=True)

    r.linia((-80, 2100), (8560, 2100), 'A-OSIE', lineweight=13)
    r.linia((-80, 0), (8560, 0), 'A-KONTUR', lineweight=35)

    r.wymiary([0, 300, 680, 1100, 2200, 2795, 3389], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 1100, 2200, 3389], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 300, 760, 910, 1100, 1500, 2100, 2600, 2800], -260, sc, 'y', 0, 'mm', strona=1)
    _draw_rzedna(r, -420, 0, 0.0, sc, side=-1)
    _draw_rzedna(r, -420, 2100, 2.10, sc, side=-1)
    _draw_rzedna(r, -420, 2800, 2.80, sc, side=-1)
    r.tekst('WIDOK A — ŚCIANA WSCHODNIA SW09 (LUSTRA + KONSOLA + OSPRZĘT)', (1695, 3040), 2.25, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK B: PRZESZKLONA ŚCIANKA LOFTOWA E06 (1625 × 2800) --------------------
    oxB = 4150
    r.wypelnij(box(oxB, 0, oxB + 1625, 2800), (236, 246, 248), w='W-WYPELNIENIE')
    for x0, x1, y0, y1 in [
        (0, 32, 0, 2800), (1593, 1625, 0, 2800), (32, 1593, 2768, 2800),
        (982, 1014, 0, 2768), (1014, 1593, 0, 32),
        (36, 66, 8, 2764), (948, 978, 8, 2764), (66, 948, 8, 42), (66, 948, 2734, 2764),
    ]:
        r.wypelnij(box(oxB + x0, y0, oxB + x1, y1), (45, 45, 45), w='A-STOLARKA')
        r.wielokat(box(oxB + x0, y0, oxB + x1, y1), 'A-STOLARKA', lineweight=25)
    for zs in (700, 1400, 2100):
        for xa, xb in ((66, 948), (1014, 1593)):
            r.wypelnij(box(oxB + xa, zs - 9, oxB + xb, zs + 9), (45, 45, 45), w='A-STOLARKA')
            r.wielokat(box(oxB + xa, zs - 9, oxB + xb, zs + 9), 'A-STOLARKA', lineweight=18)
    _draw_elev_swing(r, oxB + 36, 8, oxB + 978, 2764, hinge_side='L')
    r.wypelnij(box(oxB + 918, 920, oxB + 934, 1240), (20, 20, 20), w='A-STOLARKA')
    r.tekst('DRZWI 950×2760', (oxB + 507, 1750), 1.8, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('(światło 910, otw. do 1.02)', (oxB + 507, 1620), 1.55, sc, 'MC', 'X-OPISY', tlo=True)
    r.tekst('WITRYNA FIX', (oxB + 1303, 1750), 1.7, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('585×2760', (oxB + 1303, 1620), 1.55, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([oxB, oxB + 32, oxB + 982, oxB + 1014, oxB + 1593, oxB + 1625], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([oxB, oxB + 1625], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 700, 1400, 2100, 2800], oxB - 240, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANKA LOFTOWA E06 (1625×2800)', (oxB + 812, 3040), 2.25, sc, 'MC', 'X-OPISY', gr=True)

    # -------------------- WIDOK C: ZAMKNIĘTA SZAFA E12a + ZAOBLONY NAROŻNIK R240 (1954 × 2800) --------------------
    oxC = 6550
    r.wypelnij(box(oxC, 0, oxC + 1954, 80), (140, 134, 126), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, 0, oxC + 1954, 80), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxC, 80, oxC + 1954, 2800), (242, 234, 224), w='W-WYPELNIENIE')
    sw_s = 1714.0 / 3.0
    for j in range(3):
        x0, x1 = oxC + j * sw_s, oxC + (j + 1) * sw_s
        r.wielokat(box(x0, 82, x1, 2098), 'W-ZABUDOWA', lineweight=25)
        r.wielokat(box(x0, 2102, x1, 2800), 'W-ZABUDOWA', lineweight=25)
        _draw_elev_swing(r, x0 + 10, 90, x1 - 10, 2090, hinge_side='L' if j in (0, 2) else 'R')
    for ux in (oxC + sw_s - 30, oxC + sw_s + 26, oxC + 2 * sw_s + 26):
        r.wypelnij(box(ux, 960, ux + 12, 1260), (25, 25, 25), w='W-ZABUDOWA')
    # Manipulator MAN01 ukryty WEWNĄTRZ 3. skrzydła szafy E12a (y=-6880 -> u_C = 8304 - 6880 = 1424, h=1450)
    mx_man = oxC + 1424
    r.wielokat(box(mx_man - 65, 1450 - 55, mx_man + 65, 1450 + 55), 'T-SSWIN', linetype='KRESKOWA', lineweight=25)
    r.tekst('MAN01 (wewnątrz)', (mx_man, 1580), 1.45, sc, 'BC', 'T-SSWIN', gr=True, tlo=True)
    r.tekst('h +1450', (mx_man, 1345), 1.4, sc, 'TC', 'T-SSWIN', tlo=True)

    r.wielokat(box(oxC + 1714, 82, oxC + 1954, 2098), 'W-ZABUDOWA', lineweight=30)
    r.wielokat(box(oxC + 1714, 2102, oxC + 1954, 2800), 'W-ZABUDOWA', lineweight=30)
    for frac in (0.35, 0.62, 0.80, 0.92):
        lx_c = oxC + 1714 + 240 * frac
        r.linia((lx_c, 82), (lx_c, 2098), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
        r.linia((lx_c, 2102), (lx_c, 2800), 'W-FRONTY', linetype='CONTINUOUS', lineweight=9)
    r.tekst('ŁUK R240', (oxC + 1834, 1500), 1.6, sc, 'MC', 'X-OPISY', gr=True, rot=90, tlo=True)
    r.wymiary([oxC, oxC + round(sw_s), oxC + round(2 * sw_s), oxC + 1714, oxC + 1954], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([oxC, oxC + 1954], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 80, 960, 1260, 1450, 2100, 2800], oxC + 2190, sc, 'y', oxC + 1954, 'mm', strona=-1)
    r.tekst('WIDOK C — ZAMKNIĘTA SZAFA E12a + ŁUK R240', (oxC + 977, 3040), 2.25, sc, 'MC', 'X-OPISY', gr=True)

    tab_wyk = [
        ('Widok A — ściana SW09', 'Fornir dąb nat. mat (fuga 3 mm na +2100); 2 lustra 4 mm bezpieczne + LED 24V K2 (puszka GN86 h+2000 za lustrem 2). Gniazdo GN1 h+300 na panelu 420 mm pod konsolą; nocna KN-P1 h+300 w strefie bezpiecznej; PIR01 h+2600.'),
        ('Widok A — konsola E01', '1100×235×150 mm, fornir dąb nat., ukryty wspornik stalowy, 2 szuflady Tip-On, zlicowana z Dz1. Nad konsolą na ścianie płn. w jednej osi (x=11380): KL1 h+1100 oraz TS01 h+1500.'),
        ('Widok B — ścianka E06', 'Alu-stal slim 32×48 mm RAL 9005 mat, szkło bezpieczne ESG 8 / VSG 44.2 Optiwhite, szprosy 18 mm (+700/+1400/+2100). Drzwi 950×2760 otwierane do holu 1.02.'),
        ('Widok C — szafa E12a/b', 'Fornir dąb nat. 19 mm, łuk gięty R=240 mm, uchwyty czarne mat +960..+1260. Wewnątrz skrzydła 3 (przy wejściu): manipulator alarmowy SATEL MAN01 h+1450 (magistrala KPD w przepuście przez tył szafy).'),
    ]
    r.tabela(22, 126, [('Widok / strefa', 54), ('Specyfikacja materiałowo-montażowa i koordynacja osprzętu', 318)], tab_wyk, h=1.95, pad=0.95, tytul='WYTYCZNE WYKONAWCZE ROZWINIĘĆ ŚCIAN (1.01 + 1.12)')

    out_path = OUT_DXF / 'F-1.01_1.12_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3: INSTALACJE 1:20 (03_instalacje/)
def build_instalacje_101_112():
    sc = 20
    r = Rys(
        'A2',
        'I-1.01_1.12',
        '1.01 Wiatrołap + 1.12 Garderoba — Projekt instalacji (EL / SH / WENT / CO)',
        'Skala 1:20 • pełne wymiarowanie osi punktów od ścian • pętla podłogowa CO02.01 (bez zabudów) • obwody i kanały BoneIO/SATEL',
        'Instalacje EL / SH / Sanitarne',
        '1:20',
        m,
        stadium='KOORDYNACYJNY — BRAMKA 3 (DO SCALENIA DOMU)',
    )
    # Rzutnia lewa (szer. 336 mm -> 6720 mm modelu; wys. 324 mm -> 6480 mm modelu) — pod rzutnią legenda symboli!
    cen = (9120, -6600)
    r.rzutnia(22, 74, 336, 324, cen, sc)
    r.polnoc(346, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_101_112(r, sc, detailed=False)

    # Pętla ogrzewania podłogowego CO02.01 (schemat meandra co 200 mm w strefie WOLNEJ posadzki, z wyłączeniem pod E10–E12!)
    # Strefy wyłączone (pod stałymi szafami) — delikatne przekątne K-STREFA
    for ex_b, lbl in [
        (box(6575, -8304, 9340, -7724), 'bez CO (E10)'),
        (box(6575, -7724, 7160, -6550), 'bez CO'),
        (box(8855, -7724, 9900, -6350), 'bez CO (E12)'),
    ]:
        r.wielokat(ex_b, 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        cx, cy = ex_b.centroid.x, ex_b.centroid.y
        r.tekst(lbl, (cx, cy), 1.3, sc, 'MC', 'K-STREFA')

    # Meander rury PEX 16×2 (co 200 mm) w wolnej posadzce 1.01 (9980..11380 × -8200..-5050) + przedsionek + 1.12 (7260..8750 × -7620..-6550)
    # Pokazany subtelną linią kreskową E-TRASA (cienko 9), żeby nie dominował punktów!
    coil_101 = []
    xs_c = [10040, 10240, 10440, 10640, 10840, 11040, 11240]
    for i, xc in enumerate(xs_c):
        y_top_c = -5120 if xc < 11040 else -6080
        y_bot_c = -8180
        if i % 2 == 0:
            coil_101.extend([(xc, y_bot_c), (xc, y_top_c)])
        else:
            coil_101.extend([(xc, y_top_c), (xc, y_bot_c)])
    r.lam(coil_101, 'E-TRASA', linetype='KRESKOWA', lineweight=9)

    coil_prz = []
    for i, yc in enumerate([-5120, -5320, -5520, -5720, -5920, -6120]):
        xa, xb = 8040, 9840
        coil_prz.extend([(xa, yc), (xb, yc)] if i % 2 == 0 else [(xb, yc), (xa, yc)])
    r.lam(coil_prz, 'E-TRASA', linetype='KRESKOWA', lineweight=9)

    coil_112 = []
    for i, yc in enumerate([-6620, -6820, -7020, -7220, -7420, -7600]):
        xa, xb = 7280, 8740
        coil_112.extend([(xa, yc), (xb, yc)] if i % 2 == 0 else [(xb, yc), (xa, yc)])
    r.lam(coil_112, 'E-TRASA', linetype='KRESKOWA', lineweight=9)
    # Doprowadzenie zasilania/powrotu pętli CO02.01 przez ścianę SW09 do rozdzielacza CO02 w pralni 1.03!
    r.lam([(11240, -8080), (11680, -8080)], 'E-TRASA', linetype='CONTINUOUS', lineweight=18)
    r.tekst('CO02.01 (200 mm, 66,5 m) → CO02 (1.03)', (10620, -8080), 1.45, sc, 'MC', 'E-TRASA', gr=True, tlo=True)

    # Nakładka instalacyjna w trybie pełnym
    _draw_inst_overlay_101_112(r, sc, mode='instalacje')

    # Pełne łańcuchy wymiarowe DO OSI PUNKTÓW INSTALACYJNYCH (mm od wykończonych ścian!)
    W = r.wymiary
    # Północ (X): osie sufitowe 8010 (1.12), 8750 (K1d), 10700 (1.01), 11380 (KL1/TS01)
    W([6575, 7875, 8010, 8750, 9900, 10700, 11380, 11525], -4220, sc, 'x', -4660, 'mm', strona=1)
    # Wschód (Y): dokładny rytm osi sufitowej x=10700 oraz punktów ściennych na SW09!
    W([-8304, -7850, -7225, -6600, -6000, -5400, -4915], 11900, sc, 'y', 11660, 'mm', strona=-1)
    W([-8304, -7412, -6565, -5805, -4915], 12160, sc, 'y', 11660, 'mm', strona=-1)
    # Zachód (Y): rytm osi garderoby x=8010 (CZ3, Śl1, W-1.12) oraz KL12 i K1d!
    W([-8304, -7500, -7090, -6650, -6120, -5620, -4915], 6100, sc, 'y', 6320, 'mm', strona=1)

    # LEGENDA SYMBOLI NA PAPIERZE POD RZUTNIĄ (x = 22..358, y = 14..64)
    r.pt('LEGENDA SYMBOLI INSTALACYJNYCH (PN-EN 60617 / PN-EN ISO 13567):', 22, 61, 2.1, gr=True)
    leg_items = [
        ('O-OPRAWA', 'Oprawa sufitowa LED (downlight 60°) / oprawa nocna dopuszkowa', 22, 54),
        ('O-LED', 'Profil LED 24 V w wnękach luster (K2) i zabudowie (Śl2) + puszka 24 V (GN86)', 22, 47),
        ('E-GNIAZDO', 'Gniazdo 230 V 2P+Z 16 A (GN1 pod konsolą, GN26 w zabudowie E12c)', 22, 40),
        ('E-STEROWANIE', 'Przycisk monostabilny SELV 24 V (KL1 2-klaw., KL12 1-klaw. brama)', 22, 33),
        ('T-AUTOMATYKA', 'Czujniki obecności 24 V (MW1, CZ3), termostat TS01 + czujnik podłogowy TP01', 192, 54),
        ('T-SSWIN', 'System alarmowy SATEL (PIR01, MAN01, KT01/KT14, kontrola dostępu KD01/02)', 192, 47),
        ('S-WENTYLACJA', 'Anemostat wywiewny rekuperacji Ø125 (W-1.01, W-1.12 — po 20 m³/h)', 192, 40),
        ('E-TRASA', 'Pętla ogrzewania podłogowego CO02.01 (PEX 16, co 200 mm, bez stref E10–E12)', 192, 33),
    ]
    for lay, txt, lx, ly in leg_items:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.75)

    uw_i = (
        'WYTYCZNE KOORDYNACYJNE I MONTAŻOWE (BRAMKA 3): '
        '1. Brak sufitów podwieszanych (strop żelbetowy h=+2800 mm): wszystkie wypusty K1a–d, Śl1, MW1, CZ3 i skrzynki W-1.01/W-1.12 wykonać na etapie zbrojenia/bruzd przed tynkami. '
        '2. Wszystkie punkty oświetleniowe i obecności 1.01 zgrane w jednej osi x=10700 (odstępy ≥600 mm); w 1.12 w osi x=8010 (odstępy ≥410 mm). '
        '3. Zero osprzętu w świetle luster (GN1 przesunięto na panel dębowy pod E01; KN-P1 na panel strefy bezpiecznej; GN86 24 V ukryto za lustrem 2). '
        '4. Rysunki zbiorcze całego parteru (trasy główne, rozdzielnice RPral/R-AUT/RG, schematy jednokreskowe) publikowane w 03_Projekt_Techniczny_Domu/.'
    )
    r.pakapit(uw_i, 22, 28, 336, 1.75)

    # PEŁNA TABELA ZESTAWIENIA PUNKTÓW PO PRAWEJ STRONIE (x = 366..584) — Z MODELU SSOT!
    order_ids = [
        'K1a', 'K1b', 'K1c', 'K1d', 'K2', 'KN-P1', 'Śl1', 'Śl2',
        'KL1', 'KL12', 'MW1', 'CZ3', 'GN1', 'GN26', 'GN86',
        'TS01', 'TP01', 'PIR01', 'MAN01', 'KT01', 'KT14', 'KD01', 'KD02',
    ]
    short_desc = {
        'K1a': 'Downlight 60° sufitowy — próg Dz1 i konsola E01',
        'K1b': 'Downlight 60° sufitowy — oś lustra 1100 mm i E12a',
        'K1c': 'Downlight 60° sufitowy — przejście przy ściance E06',
        'K1d': 'Downlight 60° sufitowy — przedsionek garażu D-1.15a',
        'K2': 'LED 24 V w wnękach obu luster SW09 (2700–3000 K)',
        'KN-P1': 'Oprawa nocna dopuszkowa 230 V (panel dąb SW09)',
        'Śl1': 'Downlight 60° sufitowy — środek garderoby 1.12',
        'Śl2': 'LED 24 V w szafach E10/E11/E12c (kontaktrony)',
        'KL1': 'Stacja 2-klaw. przy Dz1: k1 K1/Wyjście, k2 K2',
        'KL12': 'Przycisk 1-klaw. przy D-1.15a: impuls bramy W11',
        'MW1': 'Czujnik obecności mmWave/HF 24 V → K1/K2',
        'CZ3': 'Czujnik obecności PIR/HF 24 V → Śl1',
        'GN1': 'Gniazdo 2P+Z 16 A na panelu SW09 pod konsolą',
        'GN26': 'Gniazdo 2P+Z 16 A pod siedziskiem E12c',
        'GN86': 'Puszka 24 V ukryta za lustrem 2 (zasilanie K2)',
        'TS01': 'Czujnik temp. / termostat strefy LS02.Z5 (1.01+1.12)',
        'TP01': 'Czujnik podłogowy NTC w rurce Ø16 do TS01',
        'PIR01': 'Czujka alarmowa PIR/dualna SATEL (narożnik N-E)',
        'MAN01': 'Manipulator alarmowy SATEL (wewnątrz szafy E12a)',
        'KT01': 'Kontaktron drzwi wejściowych Dz1 (SATEL Z01)',
        'KT14': 'Kontaktron drzwi garażowych D-1.15a (SATEL Z14)',
        'KD01': 'Czytnik RFID/PIN z domofonem przy Dz1',
        'KD02': 'Zamek motoryczny Dz1 12 V + przepust drzwiowy',
    }
    pk_map = _pk_101_112()
    rows = []
    for pid in order_ids:
        if pid not in pk_map:
            continue
        p = pk_map[pid]
        h_txt = 'sufit' if p['z'] >= 2750 else ('podł.' if p['z'] == 0 else f"+{p['z']}")
        obw = p['obwod'].replace('— (SELV 24 V z PS24)', 'SELV 24V').replace('— (SATEL)', 'SATEL').replace('— (12 V z zasilacza buforowego SATEL)', '12V SATEL').replace('— (24 V z LS)', '24V LS')
        mod_k = p['kanal'].replace('k1→IO1.DI01; k2→PWM2.IN1', 'DI01 / PWM2.IN1').replace('→ LS02 strefa Z5 (sterujący)', 'LS02.Z5').replace('kontroler wejścia (SATEL ACCO-KLCDR lub czytnik SIP) w 1.14', 'ACCO 1.14').replace('Wiegand → kontroler w 1.14', 'Wiegand').replace('stałe (kontaktron 24 V)', '24V kontr.')
        funk = short_desc.get(pid, p['opis'].split('•')[0].strip())
        rows.append((pid, p['pom'], h_txt, p['rozdz'], obw[:12], mod_k[:18], funk))
    # Dopisz punkty wentylacji i pętlę CO02.01
    for wid, pm in (('W-1.01', '1.01'), ('W-1.12', '1.12')):
        w = Y['wentylacja'][wid]
        rows.append((wid, pm, 'sufit', 'Q600', f"{w['q']} m³/h", f"{w['rury']}×51×132", 'Anemostat wywiewny Ø125'))
    co1 = Y['ogrzewanie']['CO02.01']
    rows.append(('CO02.01', '1.01/12', 'podł.', 'CO02', f"{co1['q_w']} W", f"{co1['listwa']} ({co1['ts']})", f"Podłogówka {co1['rozstaw']}mm, {co1['dl_m']}m, chł."))

    r.tabela(
        366, 396,
        [('ID', 15), ('Pom', 13), ('h mm', 13), ('Rozdz.', 14), ('Obwód', 23), ('Moduł / kanał', 36), ('Funkcja / opis', 104)],
        rows, h=1.65, pad=0.55, tytul='ZESTAWIENIE PUNKTÓW INSTALACYJNYCH 1.01 + 1.12 (Z BAZY SSOT)'
    )

    out_path = OUT_DXF / 'I-1.01_1.12_Instalacje.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_101_112()
    f2 = build_rozwiniecia_101_112()
    f3 = build_instalacje_101_112()
    print(f'CAD POKOJE OK:\n  {f1}\n  {f2}\n  {f3}')
