# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla pomieszczeń (DXF → CADCraft MCP → DWG + PDF).

Wszystkie wymiary, punkty i trasy instalacyjne pobierane są bezpośrednio ze źródeł SSOT
(01_Baza_Domu/budynek.yaml, 01_Baza_Domu/instalacje/*.yaml|json, 00_Wejscie/Projekt sanitarny/ — WK-01/CO-01/W-01).

Arkusze dla 1.01 Wiatrołap + 1.12 Garderoba wejściowa:
  - F-1.01_1.12_01_Rzut                 (01_funkcja/, 1:20, A2): rzut wykonawczy funkcji + koordynacyjna nakładka punktów.
  - F-1.01_1.12_02_Rozwiniecia          (01_funkcja/, 1:20, A2): Widoki A, B, C z osprzętem i rzędnymi od ±0,00.
  - IE-1.01_1.12_Elektryka_SmartHome    (03_instalacje/, 1:20, A2): czysta instalacja elektryczna, oświetlenie, SH i SSWiN.
  - IS-1.01_1.12_Sanitarne_CO_Wentylacja(03_instalacje/, 1:20, A2): czysta instalacja sanitarna — rzeczywisty ślimak
                                         podłogówki CO02.01 (zasilanie/powrót z wyłączeniami pod zabudowami), rzeczywiste
                                         trasy hydrauliki WOD-KAN z WK-01 oraz kanały wentylacji z W-01.
"""
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import LineString, Polygon, box

from bagnowka.cad import Rys
from model_pt2 import B, M, O, Y, m, pts
import copy as _c
m = _c.copy(m)
m.pr = {**m.pr, 'projekt': {**m.pr['projekt'], 'data': '2026-12-28', 'rewizja': '4'}}

OUT_DXF = O / '_robocze' / 'dxf_pokoje'
OUT_DXF.mkdir(parents=True, exist_ok=True)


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


def _arc_pts(cx, cy, r, a0_deg, a1_deg, steps=20):
    return [
        (cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)),
         cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)))
        for i in range(steps + 1)
    ]


def _fillet_poly(points, radius=65.0, steps=5):
    """Zaokrągla narożniki polilinii rury PE-Xa 16×2 łagodnym łukiem (min. R ≥ 5×d ≈ 65–80 mm)."""
    clean = [points[0]]
    for p in points[1:]:
        if math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 1e-3:
            clean.append(p)
    if len(clean) < 3:
        return clean
    out = [clean[0]]
    for i in range(1, len(clean) - 1):
        p0, p1, p2 = clean[i - 1], clean[i], clean[i + 1]
        v1 = (p0[0] - p1[0], p0[1] - p1[1])
        v2 = (p2[0] - p1[0], p2[1] - p1[1])
        L1, L2 = math.hypot(*v1), math.hypot(*v2)
        if L1 < 1 or L2 < 1:
            out.append(p1)
            continue
        u1 = (v1[0] / L1, v1[1] / L1)
        u2 = (v2[0] / L2, v2[1] / L2)
        dot = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))
        if abs(dot) > 0.995:
            out.append(p1)
            continue
        r_eff = min(radius, L1 * 0.45, L2 * 0.45)
        a_pt = (p1[0] + u1[0] * r_eff, p1[1] + u1[1] * r_eff)
        b_pt = (p1[0] + u2[0] * r_eff, p1[1] + u2[1] * r_eff)
        # Kwadratowa krzywa Beziera dająca płynne gięcie rury
        for s in range(steps + 1):
            t = s / steps
            mt = 1.0 - t
            qx = mt * mt * a_pt[0] + 2 * mt * t * p1[0] + t * t * b_pt[0]
            qy = mt * mt * a_pt[1] + 2 * mt * t * p1[1] + t * t * b_pt[1]
            out.append((qx, qy))
    out.append(clean[-1])
    return out


def _bifilar_rect(x0, y0, x1, y1, s, entry='TR'):
    """Generuje 100% bezkolizyjną spiralę bifilarną (zasilanie, powrót) w prostokącie (x0,y0,x1,y1)."""
    d = 2 * s
    sup = [(x1, y1)]
    ret_in = [(x1, y1 - s)]
    k = 0
    while True:
        Ls, Bs, Rs, Ts = x0 + k * d, y0 + k * d, x1 - k * d, y1 - k * d
        Lr, Br, Rr, Tr = Ls + s, Bs + s, Rs - s, Ts - s
        if Rr - Lr < s or Tr - Br < s:
            break
        sup.extend([(Ls, Ts), (Ls, Bs), (Rs, Bs)])
        ret_in.extend([(Lr, Tr), (Lr, Br), (Rr, Br)])
        nLs, nBs, nRs, nTs = x0 + (k + 1) * d, y0 + (k + 1) * d, x1 - (k + 1) * d, y1 - (k + 1) * d
        if (nRs - nLs) < 3 * s or (nTs - nBs) < 3 * s:
            sup.append((Rs, Br))
            break
        sup.extend([(Rs, nTs), (nRs, nTs)])
        ret_in.extend([(Rr, nTs - s), (Rr - d, nTs - s)])
        k += 1
    ret = list(reversed(ret_in))

    def tr(plist):
        if entry == 'TR':
            return plist
        if entry == 'BR':
            return [(x, y0 + y1 - y) for x, y in plist]
        if entry == 'TL':
            return [(x0 + x1 - x, y) for x, y in plist]
        if entry == 'BL':
            return [(x0 + x1 - x, y0 + y1 - y) for x, y in plist]
        return plist

    return tr(sup), tr(ret)


def _bifilar_top(x0, y0, x1, y1, s):
    """Spirala bifilarna z wejściem/wyjściem od górnej krawędzi (transpozycja)."""
    su, ru = _bifilar_rect(y0, x0, y1, x1, s, 'TR')
    return [(v, u) for u, v in su], [(v, u) for u, v in ru]


def _draw_arrow_on_seg(r, p0, p1, layer, sc, size=2.4):
    """Mały grot strzałki kierunku przepływu medium na przewodzie."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    if L < 1:
        return
    ux, uy = dx / L, dy / L
    px, py = -uy, ux
    mx, my = (p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0
    sz = size * sc
    tip = (mx + ux * sz * 0.6, my + uy * sz * 0.6)
    b1 = (mx - ux * sz * 0.6 + px * sz * 0.42, my - uy * sz * 0.6 + py * sz * 0.42)
    b2 = (mx - ux * sz * 0.6 - px * sz * 0.42, my - uy * sz * 0.6 - py * sz * 0.42)
    r.lam([b1, tip, b2], layer, zam=False, lineweight=25)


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


def _sym_wypust24(r, x, y, sc):
    """Wypust kablowy 24 V DC pod profile LED (NIE gniazdo 230 V!) — mały romb z kropką."""
    rad = 1.65 * sc
    poly = Polygon([(x, y + rad), (x + rad, y), (x, y - rad), (x - rad, y)])
    r.wypelnij(poly, (255, 245, 236), w='W-WYPELNIENIE')
    r.wielokat(poly, 'O-LED', lineweight=25)
    r.m.add_circle((x, y), rad * 0.28, dxfattribs={'layer': 'O-LED', 'lineweight': 30})


def _sym_gniazdo(r, x, y, sc, angle_deg=180):
    """Gniazdo wtyczkowe 230 V 2P+Z (półkole z bolcem PE skierowane od ściany)."""
    rad = 2.0 * sc
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    cx, cy = x + ux * (rad * 0.9), y + uy * (rad * 0.9)
    arc = _arc_pts(cx, cy, rad, angle_deg - 90, angle_deg + 90, 14)
    r.lam(arc, 'E-GNIAZDO', zam=False, lineweight=30)
    r.linia((cx - px * rad, cy - py * rad), (cx + px * rad, cy + py * rad), 'E-GNIAZDO', lineweight=25)
    r.linia((x, y), (cx + ux * (rad * 1.45), cy + uy * (rad * 1.45)), 'E-GNIAZDO', lineweight=30)
    r.linia((cx + ux * rad - px * (rad * 0.45), cy + uy * rad - py * (rad * 0.45)),
            (cx + ux * rad + px * (rad * 0.45), cy + uy * rad + py * (rad * 0.45)), 'E-GNIAZDO', lineweight=25)


def _sym_lacznik(r, x, y, sc, klaw=2, angle_deg=270):
    """Przycisk / łącznik monostabilny PN-EN 60617."""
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
    """Czujnik obecności / temperatury / alarmu."""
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
    """Anemostat wywiewny Ø125."""
    rad = 2.8 * sc
    r.wypelnij(Polygon(_arc_pts(x, y, rad, 0, 360, 24)), (236, 248, 252), w='W-WYPELNIENIE')
    r.m.add_circle((x, y), rad, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 30})
    r.m.add_circle((x, y), rad * 0.45, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 18})
    for ang in (45, 135, 225, 315):
        a = math.radians(ang)
        r.linia((x + rad * 0.45 * math.cos(a), y + rad * 0.45 * math.sin(a)),
                (x + rad * math.cos(a), y + rad * math.sin(a)), 'S-WENTYLACJA', lineweight=20)


def _draw_arch_bg_101_112(r, sc, detailed=True, show_led_sw09=True, extend_south=False):
    """Wspólny podkład architektoniczny (ściany, stolarka, meble) dla arkuszy F-01, IE i IS (100% SSOT)."""
    reg = box(6220, -9350 if extend_south else -8600, 12150 if extend_south else 11720, -4420)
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
        r.tekst('zasięg R=950 (+240 mm)', (11230, -7770), 1.55, sc, 'MC', 'K-STREFA', tlo=True)

    r.wielokat(box(6860, -6460, 8855, -6435), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    r.wypelnij(box(7260, -6445, 8290, -6405), (225, 220, 212) if detailed else (240, 240, 240), w='W-WYPELNIENIE')
    r.wielokat(box(7260, -6445, 8290, -6405), 'A-STOLARKA', lineweight=25 if detailed else 13)
    if detailed:
        r.linia((7950, -6340), (7450, -6340), 'A-OTWIERANIE', linetype='CONTINUOUS', lineweight=18)
        r.lam([(7530, -6305), (7450, -6340), (7530, -6375)], 'A-OTWIERANIE', linetype='CONTINUOUS', lineweight=18)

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

    y_top = -4915
    for s0, s1, stype in [(0, 300, 'dab'), (300, 680, 'lustro'), (680, 1100, 'dab'), (1100, 2200, 'lustro'), (2200, 2795, 'dab'), (2795, 3389, 'dab')]:
        ya, yb = y_top - s1, y_top - s0
        if stype == 'dab':
            r.wypelnij(box(11495, ya, 11525, yb), (226, 206, 182) if detailed else (244, 240, 234), w='W-WYPELNIENIE')
            r.wielokat(box(11495, ya, 11525, yb), w_z, lineweight=lw_i)
        else:
            r.wypelnij(box(11512, ya, 11525, yb), (210, 232, 240), w='W-WYPELNIENIE')
            r.wielokat(box(11512, ya, 11525, yb), 'A-STOLARKA', lineweight=25 if detailed else 13)
            if show_led_sw09:
                r.linia((11504, ya + 15), (11504, yb - 15), 'O-LED', linetype='KRESKOWA', lineweight=40)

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


def _draw_el_overlay_101_112(r, sc, mode='funkcja', include_vent=True):
    """Nakłada punkty elektryczne / Smart Home / SSWiN (oraz opcjonalnie wywiewy w trybie funkcji)."""
    pk = _pk_101_112()
    went = Y['wentylacja']

    if mode == 'elektryka':
        r.linia((10700, -4915), (10700, -8304), 'A-OSIE', lineweight=9)
        r.linia((8010, -6445), (8010, -7724), 'A-OSIE', lineweight=9)
        r.lam([(8750, -5620), (10700, -5400), (10700, -6600), (10700, -7625)], 'O-OBWOD', linetype='KRESKOWA', lineweight=13)
        r.linia((7180, -7710), (9320, -7710), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((7175, -6580), (7175, -7710), 'O-LED', linetype='KRESKOWA', lineweight=35)
        r.linia((8870, -7700), (8870, -6800), 'O-LED', linetype='KRESKOWA', lineweight=35)

    # 1. Oprawy sufitowe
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

    # 3. Wypust kablowy 24 V DC pod LED K2 (BEZ gniazda 230 V!) + Śl2 LED garderoby
    p = pk['GN86']
    _sym_wypust24(r, p['x'] - 45, p['y'], sc)
    if mode == 'elektryka':
        r.odnosnik((p['x'] - 75, p['y']), (11120, -6400), 'W-K2 wypust 24V h+2000 (bez gniazda)', sc, h=1.5, w='O-LED')
    else:
        r.tekst('W-K2 (24V)', (11130, -6565), 1.5, sc, 'MR', 'O-LED', gr=True, tlo=True)

    p = pk['Śl2']
    _sym_wypust24(r, p['x'] + 45, p['y'] + 45, sc)
    r.tekst('Śl2 LED' if mode == 'funkcja' else 'Śl2 LED 24V h+2100', (p['x'] + 105, p['y'] + 65), 1.5, sc, 'ML', 'O-LED', gr=True, tlo=True)

    # 4. Tylko 2 prawdziwe gniazda wtyczkowe 230 V (GN1 pod konsolą, GN26 pod siedziskiem E12c)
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
    _sym_czujnik(r, p_ts['x'] - 60, p_ts['y'], sc, code='TS', layer='T-AUTOMATYKA')
    r.odnosnik((p['x'], p['y']), (11140, -4540), 'KL1 h+1100', sc, h=1.55, w='E-STEROWANIE')
    r.tekst('TS01 h+1500', (p_ts['x'] - 130, p_ts['y']), 1.55, sc, 'MR', 'T-AUTOMATYKA', gr=True, tlo=True)

    p = pk['KL12']
    _sym_lacznik(r, p['x'], p['y'], sc, klaw=1, angle_deg=0)
    r.tekst('KL12 h+1100' if mode == 'funkcja' else 'KL12 h+1100 (brama W11)', (p['x'] + 110, p['y']), 1.55, sc, 'ML', 'E-STEROWANIE', gr=True, tlo=True)

    # 6. Czujniki obecności, alarm i kontrola dostępu
    for pid, code, dx, dy, al in [('MW1', 'MW', -95, 0, 'MR'), ('CZ3', 'CZ', 95, 0, 'ML')]:
        p = pk[pid]
        _sym_czujnik(r, p['x'], p['y'], sc, code=code, layer='T-AUTOMATYKA')
        r.tekst(pid if mode == 'funkcja' else f'{pid} (mmWave 24V)' if pid == 'MW1' else f'{pid} (PIR/HF 24V)', (p['x'] + dx, p['y'] + dy), 1.55, sc, al, 'T-AUTOMATYKA', gr=True, tlo=True)

    p = pk['PIR01']
    _sym_czujnik(r, p['x'], p['y'], sc, code='PIR', layer='T-SSWIN')
    r.odnosnik((p['x'], p['y']), (11780, -4740) if mode == 'elektryka' else (11740, -4560), 'PIR01 h+2600 (Z22)', sc, h=1.5, w='T-SSWIN')

    p = pk['MAN01']
    _sym_czujnik(r, p['x'], p['y'], sc, code='KP', layer='T-SSWIN')
    r.tekst('MAN01 (w E12a)' if mode == 'funkcja' else 'MAN01 h+1450 (szafa E12a)', (p['x'] + 80, p['y'] + 75), 1.5, sc, 'BL', 'T-SSWIN', gr=True, tlo=True)

    if mode == 'elektryka':
        p = pk['TP01']
        _sym_czujnik(r, p['x'], p['y'], sc, code='TP', layer='T-AUTOMATYKA')
        r.tekst('TP01 (NTC Ø16)', (p['x'] + 85, p['y']), 1.5, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
        r.lam([(p['x'], p['y']), (11140, -6300), (11140, -7234), (11385, -7234)], 'T-AUTOMATYKA', linetype='KROPKOWA', lineweight=18)

        for pid, code, dx, dy, al in [
            ('KD01', 'KD', 85, 55, 'BL'),
            ('KD02', 'ZM', 0, -90, 'TC'),
            ('KT01', 'KT', 0, -90, 'TC'),
            ('KT14', 'KT', -100, 0, 'MR'),
        ]:
            p = pk[pid]
            _sym_czujnik(r, p['x'], p['y'], sc, code=code, layer='T-SSWIN')
            r.tekst(f"{pid} h+{p['z']}", (p['x'] + dx, p['y'] + dy), 1.45, sc, al, 'T-SSWIN', gr=True, tlo=True)

    if include_vent:
        for wid, dx, dy, al in [('W-1.01', -105, 0, 'MR'), ('W-1.12', 105, 0, 'ML')]:
            wx, wy = went[wid]['xy']
            _sym_wywiew(r, wx, wy, sc)
            r.tekst(wid, (wx + dx, wy + dy), 1.55, sc, al, 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: RZUT WYKONAWCZY FUNKCJI 1:20 (01_funkcja/)
def build_rzut_101_112():
    sc = 20
    r = Rys(
        'A2',
        'F-1.01_1.12_01',
        '1.01 Wiatrołap + 1.12 Garderoba — Rzut wykonawczy funkcji + punkty',
        'Skala 1:20 • cięcie +1,10 m • wymiary w mm w świetle tynków • układ W3 v5 + warstwy koordynacyjne EL/SH/WENT',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='WYKONAWCZY — BRAMKA 1 I 2 ZATWIERDZONA',
    )
    cen = (9050, -6600)
    r.rzutnia(22, 16, 358, 382, cen, sc)
    r.polnoc(368, 386, 5.5)
    r.podzialka(28, 12, sc, 2)

    _draw_arch_bg_101_112(r, sc, detailed=True, show_led_sw09=True)
    _draw_el_overlay_101_112(r, sc, mode='funkcja', include_vent=True)

    r.tekst('1.01 WIATROŁAP', (10260, -7360), 2.1, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('6,45 m² • P1 gres', (10260, -7500), 1.55, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
    r.tekst('1.12 GARDEROBA', (7560, -6860), 2.0, sc, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True)
    r.tekst('5,85 m² • P1 gres', (7560, -7000), 1.5, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)

    for nr_k, px, py in [
        ('01', 11380, -5620), ('02', 11060, -5405), ('03', 11380, -6220),
        ('04', 10220, -8290), ('05', 9620, -7450), ('06', 9260, -6560),
        ('07', 9095, -6980), ('08', 8790, -8010), ('09', 7700, -8010),
        ('10', 6865, -7420), ('11', 7780, -6425),
    ]:
        r.numer(nr_k, (px, py), sc, r=2.2, h=1.8)

    _draw_view_marker(r, 11060, -6160, 1, 0, 'A', sc)
    _draw_view_marker(r, 10220, -7960, 0, -1, 'B', sc)
    _draw_view_marker(r, 10220, -7720, -1, 0, 'C', sc)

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
        'UWAGI WYKONAWCZE I ODNIESIENIA DO PROJEKTÓW BRANŻOWYCH:\n'
        '1. Wymiary w mm w świetle wykończonych tynków (15 mm) i gotowej posadzki ±0,00 (P1 gres 1200×600). Pomiar z natury przed produkcją zabudów.\n'
        '2. Nakładka punktów EL/SH/WENT na osobnych warstwach CAD (do wyłączania w DWG). Za lustrem W-K2 jest WYŁĄCZNIE wypust kablowy 24 V DC (bez gniazda 230 V).\n'
        '3. Odrębne arkusze wykonawcze branżowe w 03_instalacje/: IE-1.01_1.12 (Elektryka/SH), CO-1.01 i CO-1.12 (podłogówka) oraz IS-1.01 K1 i IS-1.12 K1 (woda, wentylacja).'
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
        'Skala 1:20 • wymiary w mm od gotowej posadzki ±0,00 • koordynacja osprzętu, wypustu LED 24 V i czujników',
        'Architektura wnętrz',
        '1:20',
        m,
        stadium='WYKONAWCZY — BRAMKA 1 I 2 ZATWIERDZONA',
    )

    r.rzutnia(22, 148, 550, 240, (4140, 1380), sc)
    r.podzialka(28, 138, sc, 2)

    # WIDOK A: SW09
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

    r.wypelnij(box(0, 760, 1100, 910), (228, 212, 194), w='W-WYPELNIENIE')
    r.wielokat(box(0, 760, 1100, 910), 'W-ZABUDOWA', lineweight=35)
    r.linia((550, 760), (550, 910), 'W-ZABUDOWA', lineweight=20)
    r.linia((0, 892), (1100, 892), 'W-ZABUDOWA', lineweight=13)
    r.tekst('E01 konsola dąb', (550, 835), 1.65, sc, 'MC', 'X-OPISY', gr=True)

    r.wypelnij(box(312, 0, 668, 26), (90, 90, 90), w='W-WYPELNIENIE')
    r.wypelnij(box(270, 26, 710, 380), (242, 238, 234), w='W-WYPELNIENIE')
    r.wielokat(box(270, 26, 710, 380), 'W-MEBLE', lineweight=25)
    r.tekst('E04 Ø440', (490, 200), 1.65, sc, 'MC', 'X-OPISY')

    # Punkty na Widoku A
    r.wielokat(box(890 - 42, 300 - 42, 890 + 42, 300 + 42), 'E-GNIAZDO', lineweight=30)
    r.m.add_circle((890, 300), 22, dxfattribs={'layer': 'E-GNIAZDO', 'lineweight': 20})
    r.tekst('GN1 h+300', (890, 405), 1.5, sc, 'BC', 'E-GNIAZDO', gr=True, tlo=True)
    # Wypust kablowy 24 V DC za lustrem 2 (BEZ gniazda 230 V!)
    _sym_wypust24(r, 1650, 2000, sc)
    r.tekst('W-K2: wypust kablowy 24V (za lustrem, bez gniazda)', (1650, 2220), 1.45, sc, 'BC', 'O-LED', gr=True, tlo=True)
    r.wielokat(box(2497 - 42, 300 - 42, 2497 + 42, 300 + 42), 'O-OPRAWA', lineweight=30)
    r.linia((2497 - 30, 300 - 30), (2497 + 30, 300 + 30), 'O-OPRAWA', lineweight=18)
    r.linia((2497 - 30, 300 + 30), (2497 + 30, 300 - 30), 'O-OPRAWA', lineweight=18)
    r.tekst('KN-P1 h+300', (2497, 410), 1.5, sc, 'BC', 'O-OPRAWA', gr=True, tlo=True)
    r.wielokat(box(18, 2555, 110, 2645), 'T-SSWIN', lineweight=30)
    r.tekst('PIR01 h+2600', (145, 2600), 1.5, sc, 'ML', 'T-SSWIN', gr=True, tlo=True)
    r.linia((0, 1100), (75, 1100), 'E-STEROWANIE', linetype='KRESKOWA', lineweight=18)
    r.tekst('KL1 h+1100 (ścianka płn.)', (100, 1100), 1.45, sc, 'ML', 'E-STEROWANIE', gr=True, tlo=True)
    r.wielokat(box(2320 - 40, 1500 - 40, 2320 + 40, 1500 + 40), 'T-AUTOMATYKA', lineweight=30)
    r.tekst('TS01 h+1500', (2320, 1590), 1.45, sc, 'BC', 'T-AUTOMATYKA', gr=True, tlo=True)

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

    # WIDOK B: E06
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
    r.tekst('(światło 910, otw. do 1.01)', (oxB + 507, 1620), 1.55, sc, 'MC', 'X-OPISY', tlo=True)
    r.tekst('WITRYNA FIX', (oxB + 1303, 1750), 1.7, sc, 'MC', 'X-OPISY', gr=True, tlo=True)
    r.tekst('585×2760', (oxB + 1303, 1620), 1.55, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([oxB, oxB + 32, oxB + 982, oxB + 1014, oxB + 1593, oxB + 1625], -260, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([oxB, oxB + 1625], -480, sc, 'x', 0, 'mm', strona=-1)
    r.wymiary([0, 700, 1400, 2100, 2800], oxB - 240, sc, 'y', oxB, 'mm', strona=1)
    r.tekst('WIDOK B — ŚCIANKA LOFTOWA E06 (1625×2800)', (oxB + 812, 3040), 2.25, sc, 'MC', 'X-OPISY', gr=True)

    # WIDOK C: E12a + R240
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
        ('Widok A — ściana SW09', 'Fornir dąb nat. mat (fuga 3 mm na +2100); 2 lustra 4 mm bezpieczne + LED 24 V K2 (wyłącznie wypust kablowy 24 V W-K2 za lustrem 2 — BEZ gniazda 230 V, zasilacz w RPral). Gniazdo GN1 h+300 pod konsolą; nocna KN-P1 h+300; PIR01 h+2600.'),
        ('Widok A — konsola E01', '1100×235×150 mm, fornir dąb nat., ukryty wspornik stalowy, 2 szuflady Tip-On, zlicowana z Dz1. Nad konsolą na ścianie płn. w jednej osi (x=11380): KL1 h+1100. Czujnik temperatury TS01 h+1500 w dębowym polu za lustrem 1100, przed zasięgiem drzwi loftowych.'),
        ('Widok B — ścianka E06', 'Alu-stal slim 32×48 mm RAL 9005 mat, szkło bezpieczne ESG 8 / VSG 44.2 Optiwhite, szprosy 18 mm (+700/+1400/+2100). Drzwi 950×2760 otwierane do wiatrołapu 1.01.'),
        ('Widok C — szafa E12a/b', 'Fornir dąb nat. 19 mm, łuk gięty R=240 mm, uchwyty czarne mat +960..+1260. Wewnątrz skrzydła 3: manipulator alarmowy SATEL MAN01 h+1450 (magistrala KPD przez tył szafy).'),
    ]
    r.tabela(22, 126, [('Widok / strefa', 54), ('Specyfikacja materiałowo-montażowa i koordynacja osprzętu', 318)], tab_wyk, h=1.95, pad=0.95, tytul='WYTYCZNE WYKONAWCZE ROZWINIĘĆ ŚCIAN (1.01 + 1.12)')

    out_path = OUT_DXF / 'F-1.01_1.12_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3A: ELEKTRYKA I SMART HOME 1:20 (03_instalacje/)
def build_elektryka_101_112():
    sc = 20
    r = Rys(
        'A2',
        'IE-1.01_1.12',
        '1.01 Wiatrołap + 1.12 Garderoba — Instalacja elektryczna, oświetlenie i Smart Home',
        'Skala 1:20 • pełne wymiarowanie osi punktów EL/SH/SSWiN • tabela obwodów, rozdzielnic i kanałów BoneIO/SATEL',
        'Instalacje elektryczne i Smart Home',
        '1:20',
        m,
        stadium='KOORDYNACYJNY — BRAMKA 3 (ELEKTRYKA / SH)',
    )
    cen = (9120, -6600)
    r.rzutnia(22, 74, 336, 324, cen, sc)
    r.polnoc(346, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_101_112(r, sc, detailed=False, show_led_sw09=True)
    _draw_el_overlay_101_112(r, sc, mode='elektryka', include_vent=False)

    # Pełne łańcuchy wymiarowe wyłącznie do osi punktów elektrycznych/SH/SSWiN
    W = r.wymiary
    W([6575, 7875, 8010, 8750, 9900, 10700, 11380, 11525], -4220, sc, 'x', -4660, 'mm', strona=1)
    W([-8304, -7625, -6600, -6000, -5400, -4915], 11900, sc, 'y', 11660, 'mm', strona=-1)
    W([-8304, -7412, -6565, -5805, -4915], 12160, sc, 'y', 11660, 'mm', strona=-1)
    W([-8304, -7090, -6650, -6120, -5620, -4915], 6100, sc, 'y', 6320, 'mm', strona=1)

    r.pt('LEGENDA SYMBOLI ELEKTRYCZNYCH I SMART HOME (PN-EN 60617):', 22, 61, 2.1, gr=True)
    leg_items = [
        ('O-OPRAWA', 'Tuba natynkowa LED 60° (K1a–d, Śl1) / oprawa nocna dopuszkowa (KN-P1)', 22, 54),
        ('O-LED', 'Profil LED 24 V (K2, Śl2) oraz wypust kablowy 24 V DC za lustrem (W-K2 — BEZ gniazda 230 V!)', 22, 47),
        ('E-GNIAZDO', 'Gniazdo wtyczkowe 230 V 2P+Z 16 A (wyłącznie GN1 pod konsolą oraz GN26 w zabudowie E12c)', 22, 40),
        ('E-STEROWANIE', 'Przycisk monostabilny SELV 24 V (KL1 2-klaw. przy Dz1, KL12 1-klaw. brama przy D-1.15a)', 192, 54),
        ('T-AUTOMATYKA', 'Czujniki obecności 24 V (MW1, CZ3), czujnik temperatury TS01 bez pokrętła + czujnik podłogowy NTC TP01 (rurka Ø16)', 192, 47),
        ('T-SSWIN', 'Alarm i KD SATEL: PIR01 (Z22), MAN01 (w szafie E12a), kontaktrony KT01/KT14, KD01/KD02', 192, 40),
    ]
    for lay, txt, lx, ly in leg_items:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.75)

    uw_e = (
        'WYTYCZNE ELEKTRYCZNE I SMART HOME: '
        '1. Brak sufitów podwieszanych (strop żelbetowy h=+2800 mm): lampy i czujniki K1a–d, Śl1, MW1, CZ3 natynkowe, bez puszek w stropie; kable przez otwory Ø25 wykonać przed tynkami w osiach x=10700 (1.01) i x=8010 (1.12). '
        '2. Za lustrem 2 (W-K2, d. kod GN86) NIE MA gniazda wtyczkowego 230 V — wyprowadzić wyłącznie przewód 24 V DC z zasilacza w rozdzielnicy RPral (obw. RPral-Q02 / PWM2) w płytkiej puszce łączeniowej do profili LED obu luster. '
        '3. Instalacje sanitarne pokazano na arkuszach CO-1.01, CO-1.12, IS-1.01 K1 i IS-1.12 K1.'
    )
    r.pakapit(uw_e, 22, 33, 336, 1.75)

    order_ids = [
        'K1a', 'K1b', 'K1c', 'K1d', 'K2', 'GN86', 'KN-P1', 'Śl1', 'Śl2',
        'KL1', 'KL12', 'MW1', 'CZ3', 'GN1', 'GN26',
        'TS01', 'TP01', 'PIR01', 'MAN01', 'KT01', 'KT14', 'KD01', 'KD02',
    ]
    short_desc = {
        'K1a': 'Tuba natynkowa 60° — próg Dz1 i konsola E01',
        'K1b': 'Tuba natynkowa 60° — oś lustra 1100 mm i E12a',
        'K1c': 'Tuba natynkowa 60° — przed ścianką E06, poza łukiem drzwi',
        'K1d': 'Tuba natynkowa 60° — przedsionek garażu D-1.15a',
        'K2': 'Profile LED 24 V w wnękach obu luster SW09 (2700–3000 K)',
        'GN86': 'Wypust kablowy 24 V DC za lustrem 2 (BEZ gniazda 230 V!)',
        'KN-P1': 'Oprawa nocna dopuszkowa 230 V (panel dąb SW09)',
        'Śl1': 'Tuba natynkowa 60° — środek garderoby 1.12',
        'Śl2': 'Profile LED 24 V w szafach E10/E11/E12c (kontaktrony)',
        'KL1': 'Stacja 2-klaw. przy Dz1: k1 K1/Wyjście, k2 K2',
        'KL12': 'Przycisk 1-klaw. przy D-1.15a: impuls bramy W11',
        'MW1': 'Czujnik obecności mmWave/HF 24 V → K1/K2',
        'CZ3': 'Czujnik obecności PIR/HF 24 V → Śl1',
        'GN1': 'Gniazdo 2P+Z 16 A na panelu SW09 pod konsolą E01',
        'GN26': 'Gniazdo 2P+Z 16 A w dolnej szafce pod siedziskiem E12c',
        'TS01': 'Ukryty czujnik temperatury strefy LS01.Z5 (1.01+1.12)',
        'TP01': 'Czujnik podłogowy NTC w rurce Ø16 do TS01',
        'PIR01': 'Czujka alarmowa PIR/dualna SATEL (narożnik N-E)',
        'MAN01': 'Manipulator alarmowy SATEL (wewnątrz szafy E12a)',
        'KT01': 'Kontaktron drzwi wejściowych Dz1 (SATEL Z01)',
        'KT14': 'Kontaktron drzwi garażowych D-1.15a (SATEL Z14)',
        'KD01': 'Czytnik linii papilarnych z klawiaturą i dzwonkiem przy Dz1',
        'KD02': 'Zamek motoryczny Dz1 12 V + przepust drzwiowy',
    }
    pk_map = _pk_101_112()
    rows = []
    for pid in order_ids:
        if pid not in pk_map:
            continue
        p = pk_map[pid]
        disp_id = 'W-K2*' if pid == 'GN86' else pid
        h_txt = 'sufit' if p['z'] >= 2750 else ('podł.' if p['z'] == 0 else f"+{p['z']}")
        obw = p['obwod'].replace('— (SELV 24 V z PS24)', 'SELV 24V').replace('— (SATEL)', 'SATEL').replace('— (12 V z zasilacza buforowego SATEL)', '12V SATEL').replace('— (24 V z LS)', '24V LS')
        mod_k = p['kanal'].replace('k1→IO1.DI01; k2→PWM2.IN1', 'DI01 / PWM2.IN1').replace('→ LS01 strefa Z5 (sterujący)', 'LS01.Z5').replace('kontroler wejścia (SATEL ACCO-KLCDR lub czytnik SIP) w 1.14', 'ACCO 1.14').replace('Wiegand → kontroler w 1.14', 'Wiegand').replace('stałe (kontaktron 24 V)', '24V kontr.')
        rows.append((disp_id, p['pom'], h_txt, p['rozdz'], obw[:12], mod_k[:18], short_desc[pid]))

    y_t = r.tabela(
        366, 396,
        [('ID', 15), ('Pom', 12), ('h mm', 13), ('Rozdz.', 14), ('Obwód', 23), ('Moduł / kanał', 36), ('Funkcja / opis', 105)],
        rows, h=1.68, pad=0.6, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH, SMART HOME I SSWiN (1.01 + 1.12)'
    )
    r.pt('*W-K2 (w dokumentacji archiwalnej D01 oznaczony kodem GN86) — wyłącznie wypust kablowy 24 V DC z RPral, brak gniazda 230 V za lustrem.', 366, y_t - 4, 1.7)

    out_path = OUT_DXF / 'IE-1.01_1.12_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3B: INSTALACJE SANITARNE, CO I WENTYLACJA 1:20 (03_instalacje/)
def build_sanitarne_101_112():
    sc = 20
    r = Rys(
        'A2',
        'IS-1.01_1.12',
        '1.01 Wiatrołap + 1.12 Garderoba — Instalacje sanitarne (CO, WOD-KAN, Wentylacja)',
        'Skala 1:20 • rzeczywisty ślimak bifilarny CO02.01 (zasilanie/powrót) • rzeczywiste trasy ZW/CWU/KA z PW IS (WK-01) i kanałów W-01',
        'Instalacje sanitarne (CO / WOD-KAN / WENT)',
        '1:20',
        m,
        stadium='KOORDYNACYJNY — BRAMKA 3 (SANITARNE)',
    )
    # Rzutnia obejmuje 1.01 + 1.12 oraz pas za SW06 (y=-9250) i próg pralni 1.03 (x=12050), żeby pokazać pełny kontekst rur!
    cen = (9160, -6880)
    r.rzutnia(22, 74, 336, 324, cen, sc)
    r.polnoc(346, 386, 5.0)
    r.podzialka(28, 70, sc, 2)

    _draw_arch_bg_101_112(r, sc, detailed=False, show_led_sw09=False, extend_south=True)

    # 1. STREFY WYŁĄCZONE Z OGRZEWANIA PODŁOGOWEGO (pod stałymi zabudowami E10a/b, E11, E12a/b/c)
    for ex_b, lbl in [
        (box(6575, -8304, 9340, -7724), 'STREFA BEZ CO (zabudowa E10)'),
        (box(6575, -7724, 7160, -6550), 'BEZ CO\n(E11)'),
        (box(8855, -7724, 9900, -6350), 'BEZ CO (E12a/b/c)'),
    ]:
        r.wielokat(ex_b, 'K-STREFA', linetype='KRESKOWA', lineweight=13)
        # Delikatne przekątne wyłączenia
        x0, y0, x1, y1 = ex_b.bounds
        r.linia((x0, y0), (x1, y1), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        r.linia((x0, y1), (x1, y0), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
        cx, cy = ex_b.centroid.x, ex_b.centroid.y
        r.tekst(lbl.replace('\n', ' '), (cx, cy), 1.4, sc, 'MC', 'K-STREFA', tlo=True)

    # 2. RZECZYWISTA, CIĄGŁA, BEZKOLIZYJNA PĘTLA ŚLIMAKOWA (BIFILARNA) CO02.01 — ZASILANIE (czerwone) + POWRÓT (niebieskie)!
    # Strefa B (wiatrołap płn. przy Dz1 + przedsionek garażu): 7980..11360 × -6240..-5040, T = 150 mm
    # Strefa C (garderoba 1.12 wolne pole): 7280..8680 × -7600..-6580, T = 150 mm
    # Strefa A (wiatrołap płd. przed ścianką loftową E06): 10040..11360 × -8180..-6500, T = 150 mm
    sC, rC = _bifilar_top(7280, -7600, 8680, -6580, 150)
    sB, rB = _bifilar_rect(7980, -6240, 11360, -5040, 150, 'BR')
    sA, rA = _bifilar_rect(10040, -8180, 11360, -6500, 150, 'TR')

    # Jedna ciągła bezkrzyżowa rura PE-Xa 16×2 od CO02 (1.03) przez SW09 -> B -> C -> B -> A -> powrót do CO02 (1.03)!
    # Rysujemy wyraźnie nitki ZASILANIA (czerwone, S-CO-ZAS) oraz POWROTU (niebieskie, S-CO-POW) z łukami gięcia R=65 mm!
    # Przejście przez SW09 z pralni 1.03: zasilanie wchodzi na y=-6090, powrót wychodzi na y=-6650 (oba w otulinie 6 mm!)
    sB_with_C = [sB[0], (8680, -6240)] + sC + rC + [(8530, -6240)] + sB[1:]
    full_raw = [(12080, -6090)] + list(reversed(rB)) + list(reversed(sB_with_C)) + [(11360, -6500)] + sA + rA + [(12080, -6650)]
    clean_full = [full_raw[0]]
    for pt in full_raw[1:]:
        if pt != clean_full[-1]:
            clean_full.append(pt)
    assert LineString(clean_full).is_simple, 'Pętla CO02.01 nie może mieć samoprzecięć!'

    # Rysujemy strefowo z DOKŁADNYM połączeniem nawrotów w centrum każdego ślimaka (zero przerw między czerwoną a niebieską nitką!)
    # Łączniki w środkach stref:
    mid_B = ((rB[0][0] + sB[-1][0]) / 2.0, (rB[0][1] + sB[-1][1]) / 2.0)
    mid_C = ((rC[0][0] + sC[-1][0]) / 2.0, (rC[0][1] + sC[-1][1]) / 2.0)
    mid_A = ((sA[-1][0] + rA[0][0]) / 2.0, (sA[-1][1] + rA[0][1]) / 2.0)

    # 2a. Strefa B (wiatrołap płn. + przedsionek)
    seg_B_zas = _fillet_poly([(12080, -6090)] + list(reversed(rB)) + [mid_B], 60)
    seg_B_pow_1 = _fillet_poly([mid_B] + list(reversed(sB[1:])) + [(8530, -6240)], 60)
    seg_B_pow_2 = _fillet_poly([(8680, -6240), sB[0], (11360, -6500)], 60)
    # 2b. Strefa C (garderoba 1.12 — wejście przez próg E13 na x=8530, nawrót w środku, wyjście na x=8680!)
    seg_C_zas = _fillet_poly([(8530, -6240)] + list(reversed(rC)) + [mid_C], 55)
    seg_C_pow = _fillet_poly([mid_C] + list(reversed(sC)) + [(8680, -6240)], 55)
    # 2c. Strefa A (wiatrołap płd. przed drzwiami loftowymi — ciągły ślimak z wyjściem do CO02!)
    seg_A_zas = _fillet_poly(sA + [mid_A], 60)
    seg_A_pow = _fillet_poly([mid_A] + rA + [(12080, -6650)], 60)

    for seg in (seg_B_zas, seg_C_zas, seg_A_zas):
        r.lam(seg, 'S-CO-ZAS', zam=False, lineweight=25)
    for seg in (seg_B_pow_1, seg_C_pow, seg_B_pow_2, seg_A_pow):
        r.lam(seg, 'S-CO-POW', zam=False, lineweight=25)

    # Strzałki kierunku przepływu zasilania (czerwone) i powrotu (niebieskie)
    _draw_arrow_on_seg(r, (12020, -6090), (11580, -6090), 'S-CO-ZAS', sc)
    _draw_arrow_on_seg(r, (10400, -5190), (9600, -5190), 'S-CO-ZAS', sc)
    _draw_arrow_on_seg(r, (8530, -6280), (8530, -6540), 'S-CO-ZAS', sc)
    _draw_arrow_on_seg(r, (8680, -6540), (8680, -6280), 'S-CO-POW', sc)
    _draw_arrow_on_seg(r, (11580, -6650), (12020, -6650), 'S-CO-POW', sc)

    # Policz realną długość zaokrąglonej pętli w 1.01+1.12 (+ 3,6 m dojścia do szafki CO02 w pralni 1.03!)
    len_room_m = sum(LineString(s).length for s in (seg_B_zas, seg_B_pow_1, seg_B_pow_2, seg_C_zas, seg_C_pow, seg_A_zas, seg_A_pow)) / 1000.0
    len_total_m = len_room_m + 3.0  # (w seg_B_zas/seg_A_pow jest już 2×0,55m w pralni, do szafki CO02 na x=13540 zostaje 2×1,5m = 3,0 m!)

    # Dylatacje jastrychu (w progach drzwi E06 i E13 + osłony peszel 30 cm na rurach)
    r.linia((7860, -6425), (8855, -6425), 'S-CO-DYL', linetype='OSIOWA', lineweight=20)
    r.linia((9900, -8295), (11525, -8295), 'S-CO-DYL', linetype='OSIOWA', lineweight=20)
    # Peszle ochronne na przejściu rur przez dylatację E13 (x=8530 i 8680, y=-6570..-6280)
    for px_p in (8530, 8680):
        r.wielokat(box(px_p - 22, -6560, px_p + 22, -6290), 'S-CO-DYL', lineweight=18)
    r.odnosnik((8530, -6425), (7550, -6340), 'dylatacja + peszel 0,3 m', sc, h=1.45, w='S-CO-DYL')

    # Czujnik podłogowy TP01 w rurce osłonowej Ø16 między rurami pętli (w połowie odstępu!)
    r.lam([(10700, -6300), (11140, -6300), (11140, -7234), (11385, -7234)], 'T-AUTOMATYKA', linetype='KROPKOWA', lineweight=18)
    _sym_czujnik(r, 10700, -6300, sc, code='TP', layer='T-AUTOMATYKA')
    r.tekst('TP01 (rurka Ø16)', (10620, -6360), 1.45, sc, 'TR', 'T-AUTOMATYKA', gr=True, tlo=True)

    # Opis pętli CO02.01 (czytelnie bez dotykania rury KA Ø110 ani linii wymiarowej!)
    r.tekst('→ CO02 (1.03)', (11920, -5980), 1.45, sc, 'BC', 'S-CO-ZAS', gr=True, tlo=True)
    r.tekst(f'Pętla CO02.01 (PE-Xa 16×2, T=15 cm, L={len_total_m:.1f} m)', (10680, -8040), 1.45, sc, 'MC', 'S-CO-ZAS', gr=True, tlo=True)

    # 3. RZECZYWISTE RURY HYDRAULIKI WOD-KAN Z PROJEKTU SANITARNEGO PW IS (WK-01.dxf!)
    # 3a. Przewód ZW 16×2 (PE-RT/Al/PE w otulinie 6 mm w warstwie EPS, POD podłogówką!) z kotłowni 1.14 do pralki PR1 (1.03)!
    zw_pr1 = [(6220, -7100), (8700, -7100), (8700, -5400), (11875, -5400)]
    r.lam(zw_pr1, 'S-WOD-ZW', zam=False, lineweight=35)
    _draw_arrow_on_seg(r, (7400, -7100), (8200, -7100), 'S-WOD-ZW', sc)
    _draw_arrow_on_seg(r, (9200, -5400), (10200, -5400), 'S-WOD-ZW', sc)
    r.tekst('ZW 16×2 w EPS (pod CO) → pralka PR1 (1.03)', (9650, -5470), 1.5, sc, 'TC', 'S-WOD-ZW', gr=True, tlo=True)

    # 3b. Główne magistrale tranzytowe w strefie przyległej za ścianą SW06 (po stronie holu 1.02 / schodów 1.10 wg WK-01.dxf!)
    # ZW 32×3 (gałąź wsch. 1.03/1.05/1.08) + CWU 20×2 + CYR 16×2 + kolektor podposadzkowy KA Ø110 PVC-U (i=2%)!
    r.lam([(6220, -9050), (8500, -9050), (8500, -8700), (12150, -8700)], 'S-WOD-ZW', zam=False, lineweight=30)
    r.lam([(6220, -9100), (8550, -9100), (8550, -8750), (12150, -8750)], 'S-WOD-CWU', zam=False, lineweight=25)
    r.lam([(6220, -9200), (11350, -9200), (11350, -8800), (12150, -8800)], 'S-WOD-ZW', zam=False, lineweight=20)
    r.lam([(6220, -9250), (11400, -9250), (11400, -8850), (12150, -8850)], 'S-WOD-CWU', zam=False, lineweight=18)
    # Kolektor kanalizacyjny podposadzkowy KA Ø110 PVC-U (i=2%, pod płytą) + odejście pionowe w pralni x=11800 do KS1!
    r.lam([(6220, -9150), (11800, -9150), (11800, -5000)], 'S-KAN', zam=False, lineweight=40)
    r.tekst('Magistrala za SW06 (1.02): ZW 32×3 + CWU 20×2 + KA Ø110 PVC-U i=2% → pion KS1 (1.03)', (9100, -8950), 1.45, sc, 'MC', 'S-KAN', gr=True, tlo=True)
    # Symbol pionu KS1 / podejścia pralki PR1 po drugiej stronie ściany SW09 w pralni 1.03 (kontekst!)
    r.m.add_circle((11875, -5400), 48, dxfattribs={'layer': 'S-WOD-ZW', 'lineweight': 25})
    r.tekst('PR1 (1.03)', (11960, -5400), 1.45, sc, 'ML', 'S-WOD-ZW', gr=True, tlo=True)
    r.m.add_circle((11800, -5000), 58, dxfattribs={'layer': 'S-KAN', 'lineweight': 30})
    r.tekst('KS1 Ø110', (11890, -5000), 1.45, sc, 'ML', 'S-KAN', gr=True, tlo=True)

    # 4. WENTYLACJA MECHANICZNA (REKUPERACJA) — RZECZYWISTE TRASY KANAŁÓW PŁASKICH 51×132 W WARSTWIE STROPU (wg W-01.dxf!)
    went = Y['wentylacja']
    w101 = went['W-1.01']['xy']  # (10700, -7225)
    w112 = went['W-1.12']['xy']  # (8010, -7500)
    # Kanał płaski 51×132 w stropie od W-1.01 -> na zachód do centrali Q600 (1.14)
    r.lam([tuple(w101), (10700, -6875), (6220, -6875)], 'S-WENT-KANAL', zam=False, lineweight=30)
    # Kanał płaski 51×132 w stropie od W-1.12 -> na zachód do centrali Q600 (1.14)
    r.lam([tuple(w112), (6220, w112[1])], 'S-WENT-KANAL', zam=False, lineweight=30)
    _sym_wywiew(r, w101[0], w101[1], sc)
    _sym_wywiew(r, w112[0], w112[1], sc)
    r.tekst('W-1.01 (20 m³/h, 1×51×132 w stropie)', (w101[0] - 90, w101[1] - 115), 1.5, sc, 'TR', 'S-WENTYLACJA', gr=True, tlo=True)
    r.tekst('W-1.12 (20 m³/h, 1×51×132 w stropie)', (w112[0] + 95, w112[1] - 10), 1.5, sc, 'ML', 'S-WENTYLACJA', gr=True, tlo=True)

    # 5. PEŁNE WYMIAROWANIE SANITARNE (osie rury ZW, osi kanałów wentylacyjnych, stref CO)
    W = r.wymiary
    W([6575, 7280, 8010, 8700, 9900, 10700, 11525], -4220, sc, 'x', -4660, 'mm', strona=1)
    W([-8304, -7225, -6650, -6090, -5400, -4915], 12260, sc, 'y', 11660, 'mm', strona=-1)
    W([-9150, -8304, -7500, -7100, -6875, -6425, -4915], 6050, sc, 'y', 6320, 'mm', strona=1)

    # 6. LEGENDA KOLORYSTYCZNA INSTALACJI SANITARNYCH (x = 22..358, y = 14..64)
    r.pt('LEGENDA INSTALACJI SANITARNYCH (WARSTWY CAD):', 22, 61, 2.1, gr=True)
    leg_s = [
        ('S-CO-ZAS', 'Ogrzewanie podłogowe CO02.01 — zasilanie (PE-Xa 16×2 EVOH, układ ślimakowy)', 22, 54),
        ('S-CO-POW', 'Ogrzewanie podłogowe CO02.01 — powrót (PE-Xa 16×2 EVOH, rozstaw 150 mm)', 22, 47),
        ('S-CO-DYL', 'Dylatacje jastrychu w progach drzwi (E06, E13) + osłony peszel 0,3 m', 22, 40),
        ('S-WOD-ZW', 'Instalacja wody zimnej ZW (PE-RT/Al/PE w otulinie 6 mm, warstwa EPS pod CO)', 192, 54),
        ('S-WOD-CWU', 'Instalacja CWU / CYR (magistrala za ścianą SW06 w holu 1.02 — wg WK-01)', 192, 47),
        ('S-KAN', 'Kanalizacja podposadzkowa KA Ø110 PVC-U (i=2%, pod płytą) → pion KS1 w 1.03', 192, 40),
        ('S-WENT-KANAL', 'Wentylacja mechaniczna: kanały płaskie 51×132 w stropie + zawory Ø125 (W-1.01/12)', 22, 33),
        ('K-STREFA', 'Strefy wyłączone z podłogówki (pod stałymi zabudowami E10a/b, E11, E12a/b/c)', 192, 33),
    ]
    for lay, txt, lx, ly in leg_s:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.72)

    uw_s = (
        'WYTYCZNE WYKONAWCZE (SANITARNE): '
        '1. Układ warstw w podłodze: pod płytą kanalizacja KA Ø110 → na płycie w EPS rura ZW 16×2 w otulinie 6 mm → folia/płyta z wypustkami → rura CO02.01 PE-Xa 16×2 → jastrych CT-C25-F4 min. 45 mm nad rurą. '
        f'2. Po wyłączeniu zabudów E10–E12 (Wersja 3 v5) zagęszczono rozstaw pętli CO02.01 z 200 do 150 mm, zachowując bilans mocy 341 W i długość hydrauliczną L={len_total_m:.1f} m (jedna ciągła rura bez połączeń w jastrychu). '
        '3. Przewody do salonu CO02.12/13 (w pierwotnym CO-01 schodzące przy SW09) poprowadzić przez próg pralni 1.03 → hol 1.02 (poza progiem ścianki loftowej E06).'
    )
    r.pakapit(uw_s, 22, 27, 336, 1.72)

    # 7. TABELE PARAMETRÓW PO PRAWEJ STRONIE (x = 366..584)
    co1 = Y['ogrzewanie']['CO02.01']
    tab_co = [
        ('Pętla / Rozdzielacz', 'CO02.01 / CO02 w pralni 1.03 (listwa LS02.Z5, termostat TS01)'),
        ('Rura / Układ', 'PE-Xa 16×2 z barierą EVOH, ślimakowy (bifilarny), min. R gięcia 65–80 mm'),
        ('Rozstaw / Strefa', 'T = 150 mm w wolnej posadzce 1.01+1.12 (wyłączona pod E10, E11, E12)'),
        ('Powierzchnia / Długość', f'A czynna ≈ 8,6 m² (po wyłączeniach) • L rys. = {len_total_m:.1f} m (PW IS: 66,5 m)'),
        ('Moc / Przepływ / Nastawa', f'Q = {co1["q_w"]} W • V = 39,6 l/h • rotametr 0,66 l/min • Δp ≈ 1,0 kPa'),
        ('Chłodzenie pasywne', 'TAK (strefa TS01 z czujnikiem podłogowym TP01 i kontrolą punktu rosy)'),
        ('Próba szczelności', '6 bar / 24 h przed wylewką; w trakcie wylewania ciśnienie robocze 3 bar'),
    ]
    y_t = r.tabela(
        366, 396,
        [('Parametr CO02.01', 56), ('Wartość projektowa i wytyczne wykonawcze', 162)],
        tab_co, h=1.78, pad=0.75, tytul='OGRZEWANIE I CHŁODZENIE PODŁOGOWE — PĘTLA CO02.01'
    )

    tab_wk = [
        ('ZW-PR1', 'ZW 16×2 PE-RT/Al/PE', '1.12 → 1.01 → 1.03', 'W warstwie EPS (otulina 6 mm) pod posadzką do pralki PR1; oś x=8700, y=-5400'),
        ('ZW-W', 'ZW 32×3 PE-RT/Al/PE', '1.02 (za SW06)', 'Magistrala gałęzi wschodniej (1.03, 1.05, 1.08) — poza obrysem 1.01/1.12'),
        ('CWU/CYR', 'CWU 20×2 / CYR 16×2', '1.02 (za SW06)', 'Magistrala CWU + cyrkulacja (otulina 9 mm, WT 2021) — za ścianą SW06'),
        ('KA-110', 'PVC-U SN8 Ø110', 'pod płytą (1.02/03)', 'Kolektor podposadzkowy i=2% (y=-9150) → pion KS1 Ø110 w narożniku pralni 1.03'),
    ]
    y_t = r.tabela(
        366, y_t - 5,
        [('Odcinek', 22), ('Średnica / mat.', 42), ('Strefa', 36), ('Przebieg i koordynacja wg WK-01', 118)],
        tab_wk, h=1.75, pad=0.7, tytul='HYDRAULIKA WOD-KAN (RZECZYWISTE TRASY Z PW IS WK-01)'
    )

    tab_we = [
        ('W-1.01', '1.01', 'Wywiew', '20 m³/h', '1× 51×132', 'Zehnder ComfoValve Luna E125, oś sufitu x=10700, y=-7225, kanał w stropie'),
        ('W-1.12', '1.12', 'Wywiew', '20 m³/h', '1× 51×132', 'Zehnder ComfoValve Luna E125, oś garderoby x=8010, y=-7500, kanał w stropie'),
    ]
    r.tabela(
        366, y_t - 5,
        [('ID', 16), ('Pom', 13), ('Typ', 18), ('Strum.', 20), ('Kanał', 24), ('Urządzenie i trasa wg W-01', 127)],
        tab_we, h=1.75, pad=0.7, tytul='WENTYLACJA MECHANICZNA (REKUPERACJA — CENTRALA Q600)'
    )

    out_path = OUT_DXF / 'IS-1.01_1.12_Sanitarne_CO_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_101_112()
    f2 = build_rozwiniecia_101_112()
    f3 = build_elektryka_101_112()
    # Dawny arkusz IS-1.01_1.12 zastąpiły CO-1.01 i IS-1.01 K1 (cad_instalacje_dom.py)
    print(f'CAD POKOJE OK:\n  {f1}\n  {f2}\n  {f3}')
