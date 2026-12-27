# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla WC gościnnego 1.08 — WERSJA 9 FINAL (okrągłe ścięte lustro przy narożniku E + płytki do +120 cm + bat. nablatowa).

Wszystkie wymiary i pozycje pochodzą wyłącznie ze wspólnego SSOT: wc_dane.py + model_pt2.py.
Arkusze:
  1. F-1.08_01_Rzut.dxf               (01_funkcja — rzut 1:20, płytki do +120 cm + farba, ścięty okrąg Ø112 przy E, konsola 96 cm + bat. nablatowa)
  2. F-1.08_02_Rozwiniecia.dxf        (01_funkcja — 4 rozwinięcia ścian A/B/C/D od ±0,00 do +2,66 m, linia płytek +120 cm, ścięty okrąg Ø112, monolit W01)
  3. IE-1.08_Elektryka_SmartHome.dxf  (03_instalacje — elektryka, 2-strefowy ściemniany LED WC2a/WC3, Smart Home, tabela obwodów)

Nadrzędne arkusze instalacji sanitarnych i podłogówki: CO-1.08_Podlogowka (rew. 2), IS-1.08_K1 (rew. 1).
"""
import copy
import math
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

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
    _sym_wywiew,
)
import wc_dane as D
from model_pt2 import O, m as _m_base

m = copy.copy(_m_base)
m.pr = {**_m_base.pr, 'projekt': {**_m_base.pr.get('projekt', {}), 'data': '2026-12-26', 'rewizja': 'W10'}}

OUT_DXF = O / '_robocze' / 'dxf_wc'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def _mtekst(r, txt, pos, h, sc, al='MC', w='X-OPISY', gr=False, tlo=False, rot=0):
    lines = str(txt).split('\n')
    step = h * sc * 1.45
    y0 = pos[1] + (len(lines) - 1) * step / 2.0
    for i, ln in enumerate(lines):
        r.tekst(ln, (pos[0], y0 - i * step), h, sc, al, w, gr=gr, tlo=tlo, rot=rot)


def _rect_r(x0, y0, x1, y1, rr, steps=6):
    pts = []
    corners = [
        (x1 - rr, y0 + rr, -90, 0),
        (x1 - rr, y1 - rr, 0, 90),
        (x0 + rr, y1 - rr, 90, 180),
        (x0 + rr, y0 + rr, 180, 270),
    ]
    for cx, cy, a0, a1 in corners:
        for i in range(steps + 1):
            a = math.radians(a0 + (a1 - a0) * i / steps)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return Polygon(pts)


def _clipped_circle_2d(xc, zc, rad, x_wall_left, steps=64):
    """2D obrys okrągłego lustra ściętego przy narożniku E (w widoku B ściana E jest po LEWEJ: x_wall_left < xc!)."""
    cos_a = max(-1.0, min(1.0, (xc - x_wall_left) / rad))
    a_cut = math.acos(cos_a)
    a0 = -(math.pi - a_cut)
    a1 = (math.pi - a_cut)
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((xc + rad * math.cos(a), zc + rad * math.sin(a)))
    return Polygon(pts)


def _kolo(r, xy, rad, layer, lineweight=18):
    r.m.add_circle(xy, rad, dxfattribs={'layer': layer, 'lineweight': lineweight})


def _ensure_layers(r):
    extra = [
        ('A-WYPOSAZ', (75, 65, 55), 25),
        ('A-ZAKAZ', (195, 40, 40), 25),
        ('A-SIATKA', (190, 185, 175), 9),
        ('K-STREFA', (60, 115, 165), 15),
        ('O-OPRAWA', (180, 120, 20), 25),
        ('O-LED', (210, 140, 10), 30),
        ('E-GNIAZDO', (35, 110, 175), 25),
        ('E-STEROWANIE', (55, 130, 80), 25),
        ('T-AUTOMATYKA', (120, 60, 160), 25),
        ('T-SSWIN', (175, 45, 45), 25),
        ('S-WENTYLACJA', (25, 135, 150), 25),
    ]
    for name, rgb, lw in extra:
        if name not in r.d.layers:
            ly = r.d.layers.add(name)
            ly.rgb = rgb
            ly.dxf.lineweight = lw


def _draw_arch_bg(r, sc, detailed=True):
    reg = box(11320, -11980, 13840, -9620)
    for nm, x0, y0, x1, y1, mat, gr_m in D.SCIANY_MUR:
        g = box(x0, y0, x1, y1).intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=(50 if gr_m >= 180 else 35) if detailed else 25)

    r.wielokat(box(D.XW, D.YS, D.XE, D.YN), 'A-SCIANA-WYKONCZ', lineweight=20 if detailed else 13)

    dr = D.DRZWI
    r.wypelnij(box(dr['x0'], dr['y_mur0'], dr['x1'], dr['y_mur1'] + 20), (255, 255, 255), w='W-WYPELNIENIE')
    r.linia((dr['x0'], D.YN), (dr['x1'], D.YN), 'A-STOLARKA', lineweight=13)
    zx, zy = dr['zawias']
    sw = dr['skrzydlo_w']
    r.wielokat(box(zx - 44, zy, zx, zy + sw), 'A-STOLARKA', lineweight=25)
    r.lam(_arc_pts(zx, zy, sw, 90, 180, 24), 'A-OTWIERANIE', zam=False, lineweight=15)
    if detailed:
        _mtekst(r, 'D-WC 80×205\n(na zewn. do 1.02)', (zx - 420, zy + 450), 1.35, sc, 'MC', 'A-STOLARKA', tlo=True)


def _draw_tiles_p5(r):
    dx, dy = 600, 1200
    x = D.XW_G + dx
    while x < D.XE_G - 20:
        r.linia((x, D.YS_G), (x, D.YN_G), 'A-SIATKA', lineweight=9)
        x += dx
    y = D.YN_G - dy
    while y > D.YS_G + 20:
        r.linia((D.XW_G, y), (D.XE_G, y), 'A-SIATKA', lineweight=9)
        y -= dy


def _draw_fixtures_plan(r, sc, detailed=True):
    z = D.ZAB_WC
    g_bok = box(z['x0'], z['y_bok_s0'], z['x1'], z['y_bok_s1'])
    r.wypelnij(g_bok, (232, 228, 220), w='W-WYPELNIENIE')
    r.wielokat(g_bok, 'A-WYPOSAZ', lineweight=18)

    g_z = box(z['x0'], z['y0'], z['x1'], z['y1'])
    r.wypelnij(g_z, (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(g_z, 'A-WYPOSAZ', lineweight=25 if detailed else 18)
    r.linia((z['x1'] - 16, z['y_os'] - 123), (z['x1'] - 16, z['y_os'] + 123), 'A-WYPOSAZ', lineweight=13)
    w_tot = z['y1'] - z['y0']
    for k in (1, 2):
        yp = z['y0'] + k * w_tot / 3.0
        r.linia((z['x0'] + 20, yp), (z['x1'], yp), 'A-SIATKA', linetype='KRESKOWA', lineweight=9)
    if detailed:
        _mtekst(r, 'W01\nGeberit\n+ monolit\nF2 3-fr.', ((z['x0'] + z['x1']) / 2, z['y_os'] + 270), 0.92, sc, 'MC', 'X-OPISY', tlo=True)

    wc = D.WC
    poly_wc = _rect_r(wc['x0'], wc['y0'], wc['x1'], wc['y1'], 95)
    r.wypelnij(poly_wc, (250, 250, 248), w='W-WYPELNIENIE')
    r.wielokat(poly_wc, 'A-WYPOSAZ', lineweight=25 if detailed else 18)
    r.wielokat(_rect_r(wc['x0'] + 90, wc['y0'] + 42, wc['x1'] - 38, wc['y1'] - 42, 72), 'A-WYPOSAZ', lineweight=13)
    if detailed:
        _mtekst(r, 'W02\nAcanto', ((wc['x0'] + wc['x1']) / 2 + 15, wc['y_os']), 1.1, sc, 'MC', 'X-OPISY', tlo=True)

    # Konsola umywalkowa W03 (96 cm, 57 cm czystego oddechu od ściany W!)
    u = D.UMYWALKA
    g_u = box(u['x0'], u['y0'], u['x1'], u['y1'])
    r.wypelnij(g_u, (242, 234, 220), w='W-WYPELNIENIE')
    r.wielokat(g_u, 'A-WYPOSAZ', lineweight=25 if detailed else 18)
    mx0, mx1 = u['x_os'] - u['misa_w'] / 2, u['x_os'] + u['misa_w'] / 2
    my0, my1 = u['y0'] + 96, u['y0'] + 96 + u['misa_d']
    g_misa = _rect_r(mx0, my0, mx1, my1, 35)
    r.wypelnij(g_misa, (253, 253, 252), w='W-WYPELNIENIE')
    r.wielokat(g_misa, 'A-WYPOSAZ', lineweight=18)
    _kolo(r, (u['x_os'], (my0 + my1) / 2), 22, 'A-WYPOSAZ', 13)
    # Stojąca bateria nablatowa (w tylnej półce 96 mm Corianu)
    _kolo(r, (u['x_os'], u['bateria_y']), 22, 'A-WYPOSAZ', 20)
    r.linia((u['x_os'], u['bateria_y']), (u['x_os'], u['bateria_y'] + 140), 'A-WYPOSAZ', lineweight=24)

    # Okrągłe ścięte lustro Ø 112 cm (szer. 96 cm równo z konsolą, prosta ścięta krawędź przy narożniku E!)
    ls = D.LUSTRO
    r.wielokat(box(ls['x0'], D.YS_G + 14, ls['x1'], D.YS_G + 24), 'O-LED', lineweight=18)

    if detailed:
        _mtekst(r, 'W03 • Corian 96 cm + bat. nablatowa\n(57 cm oddechu od strefy WC!)', (12940, u['y1'] + 95), 1.0, sc, 'MC', 'X-OPISY', tlo=True)
        ak1 = D.AKCESORIA[0]
        r.wielokat(box(ak1['x'], ak1['y'] - 72, ak1['x'] + 98, ak1['y'] + 72), 'A-WYPOSAZ', lineweight=15)
        _mtekst(r, 'AK1/AK2', (ak1['x'] + 175, ak1['y']), 0.95, sc, 'ML', 'X-OPISY', tlo=True)
        ak3 = D.AKCESORIA[2]
        r.linia((ak3['x0'], D.YS_G + 65), (ak3['x1'], D.YS_G + 65), 'A-WYPOSAZ', lineweight=24)
        _mtekst(r, 'AK3 reling', (ak3['x'], D.YS_G + 130), 0.9, sc, 'MC', 'X-OPISY', tlo=True)


def _draw_point_overlay(r, sc):
    u = D.UMYWALKA
    z = D.ZAB_WC
    for pt in D.PUNKTY_EL:
        x, y = pt['xy']
        pid = pt['id']
        if pid == 'WC1':
            _sym_oprawa(r, x, y, sc, night=False)
            r.tekst(pid, (x + 85, y + 60), 1.2, sc, 'ML', 'O-OPRAWA', gr=True, tlo=True)
        elif pid == 'WC2a':
            r.linia((u['szafka_x0'] + 24, u['y1'] - 70), (u['szafka_x1'] - 24, u['y1'] - 70), 'O-LED', lineweight=35)
            r.tekst('WC2a', (u['x_os'] - 240, u['y1'] - 135), 1.0, sc, 'MC', 'O-LED', gr=True, tlo=True)
        elif pid == 'WC3':
            r.tekst('WC3 (Okrąg ścięty Ø112)', (12960, D.YS_G + 125), 0.92, sc, 'MC', 'O-LED', gr=True, tlo=True)
        elif pt['grupa'] == 'G':
            ang = 90 if pid == 'GN13' else 270
            _sym_gniazdo(r, x, y, sc, angle_deg=ang)
            r.tekst(pid, (x, y + 95 if pid == 'GN13' else y - 85), 1.05, sc, 'MC', 'E-GNIAZDO', gr=True, tlo=True)
        elif pid == 'KL9':
            _sym_lacznik(r, x, y, sc, klaw=2, angle_deg=270)
            r.tekst(pid, (x - 45, y - 95), 1.05, sc, 'MC', 'E-STEROWANIE', gr=True, tlo=True)
        elif pid == 'MW4':
            _sym_czujnik(r, x, y, sc, code='MW', layer='T-AUTOMATYKA')
            r.tekst(pid, (x - 20, y + 80), 1.1, sc, 'MC', 'T-AUTOMATYKA', gr=True, tlo=True)
        elif pid == 'TS07':
            _sym_czujnik(r, x + 78, y, sc, code='TS', layer='T-AUTOMATYKA')
            r.tekst(pid, (x + 110, y - 95), 1.05, sc, 'MC', 'T-AUTOMATYKA', gr=True, tlo=True)
        elif pid == 'TP03':
            _sym_czujnik(r, x, y, sc, code='TP', layer='T-AUTOMATYKA')
            r.tekst(pid, (x - 75, y - 55), 1.05, sc, 'MR', 'T-AUTOMATYKA', gr=True, tlo=True)
        elif pid == 'ZA03':
            _sym_czujnik(r, x, y, sc, code='ZA', layer='T-SSWIN')
            r.tekst(pid, (x + 85, y + 35), 1.05, sc, 'ML', 'T-SSWIN', gr=True, tlo=True)


# ====================================================================== 1. F-1.08_01_Rzut
def build_rzut_108():
    sc = 20
    r = Rys(
        'A2', 'F-1.08-01',
        '1.08 WC gościnne — Projekt funkcjonalny, posadzka i koordynacja (W9 FINAL — ścięty okrąg Ø112 + płytki +120 cm)',
        'Skala 1:20 • Płytki 120×60 do +120 cm + farba kaszmir • Konsola 96 + bat. nablatowa • Lustro ścięty okrąg Ø112 przy E • Monolit W01',
        'Architektura wnętrz — funkcja 2D', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W9',
    )
    _ensure_layers(r)
    r.rzutnia(22, 68, 286, 330, (12560, -10810), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg(r, sc, detailed=True)
    _draw_tiles_p5(r)
    _draw_fixtures_plan(r, sc, detailed=True)
    _draw_point_overlay(r, sc)

    _sym_wywiew(r, D.WYWIEW['xy'][0], D.WYWIEW['xy'][1], sc)
    r.tekst('W-1.08', (D.WYWIEW['xy'][0], D.WYWIEW['xy'][1] + 90), 1.1, sc, 'BC', 'S-WENTYLACJA', gr=True, tlo=True)

    _draw_view_marker(r, 12640, -10820, -1, 0, 'A', sc)
    _draw_view_marker(r, 12640, -10820, 0, -1, 'B', sc)
    _draw_view_marker(r, 12640, -10820, 1, 0, 'C', sc)
    _draw_view_marker(r, 12640, -10820, 0, 1, 'D', sc)

    W = r.wymiary
    W([D.XW, D.ZAB_WC['x1'], D.WC['x1'], D.XE], -9760, sc, 'x', -9899, 'mm', strona=1)
    W([D.XW, D.XE], -9560, sc, 'x', -9899, 'mm', strona=1)
    W([D.XW, D.ZAB_WC['x1'], D.UMYWALKA['x0'], D.UMYWALKA['x_os'], D.XE], -11880, sc, 'x', -11644, 'mm', strona=-1)
    W([D.YS, D.UMYWALKA['y1'], D.WC['y0'], D.WC['y_os'], D.YN], 13720, sc, 'y', 13445, 'mm', strona=-1)
    W([D.YS, D.YN], 11380, sc, 'y', 11540, 'mm', strona=1)

    r.linia((D.WC['x1'] + 30, D.WC['y_os']), (D.XE_G - 45, D.WC['y_os']), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('100 cm przed WC', (12760, D.WC['y_os'] + 48), 1.05, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    r.linia((D.UMYWALKA['x_os'], D.UMYWALKA['y1'] + 30), (D.UMYWALKA['x_os'], D.YN_G - 30), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('115 cm strefa stania', (D.UMYWALKA['x_os'] + 45, -10620), 1.05, sc, 'ML', 'K-STREFA', gr=True, tlo=True, rot=90)

    y_t = r.tabela(
        316, 396,
        [('ID', 16), ('Wym. [cm]', 28), ('Wyposażenie, materiały i spójność z 1.05 Łazienką rodziców (W9 FINAL)', 224)],
        [
            ('W01', '22×115×266', 'Monolityczna zabudowa Geberit (BEZ LED-a nad Geberitem): gres 120×60 (0–120) + czysty styk 4 mm + 3-frontowa szafka dąb F2 tip-on do sufitu (+120,4..264,5, 5 półek na środki czystości, zapas 30+ rolek papieru i ręczniki)'),
            ('W02', '53×36×41,5', 'Miska WC Geberit Acanto rimless (gładka ceramika jak w 1.05, bez bidetty wg 09.11.2026) + przycisk Sigma 30 stal szczotkowana'),
            ('W03', '96×44×30', 'Ultrasmukła lewitująca konsola (+54,5 cm nad podłogą!): monoblok Corian (gr. 6,5 cm, oś U2=13010) + stojąca BATERIA NABLATOWA stal szczotk. PVD (jak w 1.05!) + 24 cm szuflada dąb F2 (organizer) + LED WC2a (+54,5)'),
            ('WC3', 'Okrąg Ø112', 'Designerskie bezramowe lustro okrągłe ścięte (R=56 cm, ścięte 16 cm NIE przez środek — prosta krawędź przylega do narożnika E, szer. 96 cm równo z konsolą, h=+122..+234 cm nad płytkami!) + ściemniane HALO LED 3000K'),
            ('Płytki/Farba', '0..120 / +120..266', 'Ciepły piaskowy gres 120×60 na posadzce i WSZYSTKICH ścianach DO WYSOKOŚCI +120 cm (równo z płytkami Geberitu, listwa PVD 2 mm) + wyżej aksamitna zmywalna farba ceramiczna piaskowy kaszmir!'),
            ('AK1–4', 'Stal szczotk.', 'Uchwyt papieru z półką (W01, +72), podwieszana szczotka WC (W01), poziomy reling 30 cm z ręcznikiem (ściana S, +92 w strefie 57 cm!), taca 1.05'),
        ],
        h=1.60, pad=0.58, tytul='ZESTAWIENIE WYPOSAŻENIA I WYKOŃCZEŃ — 1.08 WC GOŚCINNE (W9 FINAL)',
    )

    erg_rows = [(k, f'{zm}  (wym.: {mn}) — {st}') for k, zm, mn, st in D.tabela_ergonomii()]
    y_t2 = r.tabela(
        316, y_t - 5,
        [('Kryterium ergonomiczne', 78), ('Wartość zweryfikowana (scenariusze z ludźmi)', 190)],
        erg_rows, h=1.52, pad=0.50, tytul='ANALIZA ERGONOMII I KOMUNIKACJI — 10/10 OK (0 KOLIZJI)',
    )

    uw = (
        'ARCHITEKTURA WNĘTRZ W9 FINAL (PŁYTKI DO +120 cm + FARBA • OKRĄGŁE ŚCIĘTE LUSTRO Ø112 PRZY NAROŻNIKU E • BATERIA NABLATOWA):\n'
        '• Jednolita linia horyzontu płytek 120×60 na wysokości +120 cm dookoła całego WC (równo z Geberitem, 2 pełne płyty bez docinek!); wyżej ciepła, matowa farba ceramiczna w odcieniu piaskowego kaszmiru.\n'
        '• Bezramowe okrągłe lustro Ø112 cm ścięte NIE przez środek (ucięte 16 cm — prosta krawędź przylega do narożnika ściany E, szer. 96 cm = szer. konsoli!) w całości na malowanej ścianie (+122..+234 cm, 37 cm nad blatem — ZERO chlapania!).\n'
        '• Stojąca bateria nablatowa stal szczotkowana PVD (jak w 1.05!), bez ryfli i bez LED-a nad Geberitem (czysty styk 4 mm). W 57 cm strefie: reling ręcznika AK3 (+92) i dyskretne GN13 IP44 h+30 cm.\n'
        '• Osie sanitarne bez zmian (U2 x=13010, WC2 y=-10550): nadrzędne arkusze CO-1.08 rew. 2 i IS-1.08 K1 (wyłącznie podłogówka CO02.10, brak pętli ściennych).'
    )
    r.pakapit(uw, 316, y_t2 - 5, 268, 1.54)

    out_path = OUT_DXF / 'F-1.08_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== 2. F-1.08_02_Rozwiniecia
def _draw_elev_frame(r, ox, oy, w, h, title, sub, sc):
    r.wypelnij(box(ox, oy, ox + w, oy + h), (249, 247, 243), w='W-WYPELNIENIE')
    r.wielokat(box(ox, oy, ox + w, oy + h), 'A-SCIANA-PRZEKROJ', lineweight=35)
    r.linia((ox - 120, oy), (ox + w + 120, oy), 'A-SCIANA-PRZEKROJ', lineweight=45)
    _draw_rzedna(r, ox - 80, oy, 0.0, sc, side=-1)
    _draw_rzedna(r, ox - 80, oy + h, h / 1000, sc, side=-1)
    _mtekst(r, title, (ox + w / 2, oy + h + 165), 2.1, sc, 'MC', 'X-TYTUL', gr=True)
    _mtekst(r, sub, (ox + w / 2, oy + h + 85), 1.30, sc, 'MC', 'X-OPISY')


def build_rozwiniecia_108():
    sc = 20
    r = Rys(
        'A2', 'F-1.08-02',
        '1.08 WC gościnne — Rozwinięcia ścian A / B / C / D (W9 FINAL — płytki +120 cm + ścięty okrąg Ø112)',
        'Skala 1:20 • Rzędne od ±0,00 do +2,66 m • Płytki 120×60 do +120 cm + farba kaszmir, konsola 96 + bat. nablatowa, ścięty okrąg Ø112, monolit W01',
        'Architektura wnętrz — rozwinięcia ścian', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W9',
    )
    _ensure_layers(r)
    W_EW = D.XE_G - D.XW_G   # 1750
    W_NS = D.YN_G - D.YS_G   # 1590
    H = D.H                  # 2660
    HP = D.H_PLYTKI          # 1200 mm — linia płytek na wszystkich ścianach!

    ax, ay = 0, 3550
    bx, by = 2350, 3550
    cx, cy = 0, 0
    dx, dy = 2350, 0

    # A: ściana W (zabudowa W01 — czysty monolit BEZ LED-a nad Geberitem!), lewo = S, prawo = N
    _draw_elev_frame(r, ax, ay, W_NS, H, 'WIDOK A — Ściana zachodnia (monolit W01)', 'Gres 0..+120 cm + farba wyżej + czysty styk 4 mm (BEZ LED!) + 3-frontowa szafka F2 + Acanto', sc)
    z = D.ZAB_WC
    sx0, sx1 = ax + (z['y0'] - D.YS_G), ax + (z['y1'] - D.YS_G)  # +440..+1590
    wcos = ax + (z['y_os'] - D.YS_G)
    # Lewa strefa: gres 0..1200 + farba kaszmir +1200..2660
    r.wypelnij(box(ax, ay, sx0, ay + HP), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(ax, ay, sx0, ay + HP), 'A-WYPOSAZ', lineweight=18)
    r.linia((ax, ay + HP), (sx0, ay + HP), 'A-SCIANA-WYKONCZ', lineweight=22)
    # Dół Geberit (0..1200)
    r.wypelnij(box(sx0, ay, sx1, ay + z['z_stelaz']), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(sx0, ay, sx1, ay + z['z_stelaz']), 'A-WYPOSAZ', lineweight=25)
    # Monolityczna 3-frontowa szafka dębowa F2 (+1204..+2645, 5 półek — czysty styk 4 mm, BEZ LED-a!)
    r.wypelnij(box(sx0, ay + z['z_szafka0'], sx1, ay + z['z_szafka1']), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(sx0, ay + z['z_szafka0'], sx1, ay + z['z_szafka1']), 'A-WYPOSAZ', lineweight=25)
    w_tot = sx1 - sx0
    for k in (1, 2):
        r.linia((sx0 + k * w_tot / 3.0, ay + z['z_szafka0']), (sx0 + k * w_tot / 3.0, ay + z['z_szafka1']), 'A-WYPOSAZ', lineweight=15)
    for pz in z['polki_z'][1:]:
        r.linia((sx0 + 20, ay + pz), (sx1 - 20, ay + pz), 'A-SIATKA', linetype='KRESKOWA', lineweight=9)
    _mtekst(r, 'Monolit dąb F2 • 3 fronty tip-on\n(+120,4..+264,5 • czysty styk 4 mm)\n5 półek: chemia + 30+ rolek papieru', ((sx0 + sx1) / 2, ay + 2040), 1.2, sc, 'MC', 'X-OPISY', tlo=True)
    r.wielokat(box(wcos - 123, ay + z['przycisk_z'] - 82, wcos + 123, ay + z['przycisk_z'] + 82), 'A-WYPOSAZ', lineweight=18)
    r.wypelnij(_rect_r(wcos - 180, ay + 135, wcos + 180, ay + 415, 65), (252, 252, 250), w='W-WYPELNIENIE')
    r.wielokat(_rect_r(wcos - 180, ay + 135, wcos + 180, ay + 415, 65), 'A-WYPOSAZ', lineweight=25)
    ak1x = ax + (-10930 - D.YS_G)
    r.wielokat(box(ak1x - 72, ay + 645, ak1x + 72, ay + 725), 'A-WYPOSAZ', lineweight=18)
    _mtekst(r, 'AK1 (+72)', (ak1x, ay + 795), 1.0, sc, 'MC', 'X-OPISY', tlo=True)
    r.wielokat(box(ak1x - 44, ay + 135, ak1x + 44, ay + 430), 'A-WYPOSAZ', lineweight=18)
    _mtekst(r, 'AK2', (ak1x, ay + 490), 1.0, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([ax, sx0, ak1x, wcos, sx1], ay - 160, sc, 'x', ay, 'mm', strona=-1)
    r.wymiary([ay, ay + 415, ay + 1200, ay + z['z_szafka1'], ay + H], ax + W_NS + 140, sc, 'y', ax + W_NS, 'mm', strona=-1)

    # B: ściana S (SW19b) — gres 0..+120 cm + farba +120..+266 cm + okrągłe ścięte lustro Ø112 przy narożniku E + bateria nablatowa
    _draw_elev_frame(r, bx, by, W_EW, H, 'WIDOK B — Ściana południowa (SW19b)', 'Gres 0..+120 + farba wyżej + konsola 96 + bat. nablatowa + ścięty okrąg Ø112 przy E + AK3 + GN13', sc)
    _bx = lambda x: bx + (D.XE_G - x)
    r.wypelnij(box(bx, by, bx + W_EW, by + HP), (236, 231, 222), w='W-WYPELNIENIE')
    r.linia((bx, by + HP), (bx + W_EW, by + HP), 'A-SCIANA-WYKONCZ', lineweight=24)
    px0, px1 = _bx(D.ZAB_WC['x_lico']), _bx(D.XW_G)
    r.wypelnij(box(px0, by, px1, by + HP), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(px0, by, px1, by + H), 'A-WYPOSAZ', lineweight=22)

    # Ultrasmukła konsola umywalkowa 96 cm (szafka F2 24 cm: +545..+785, Corian +785..+850) + LED WC2a (+545)
    u = D.UMYWALKA
    ux0, ux1 = _bx(u['x1']), _bx(u['x0'])
    sx_l = _bx(u['szafka_x1'])
    r.wypelnij(box(ux0, by + u['z_szafka0'], ux1, by + u['z_szafka1']), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(ux0, by + u['z_szafka0'], ux1, by + u['z_szafka1']), 'A-WYPOSAZ', lineweight=25)
    r.linia((sx_l, by + u['z_szafka0']), (sx_l, by + u['z_szafka1']), 'A-WYPOSAZ', lineweight=13)
    r.linia((sx_l + 20, by + u['z_szafka0'] - 12), (ux1 - 20, by + u['z_szafka0'] - 12), 'O-LED', lineweight=35)
    _mtekst(r, 'LED WC2a (+54,5)', ((sx_l + ux1) / 2, by + 440), 1.05, sc, 'MC', 'O-LED', tlo=True)
    r.wypelnij(box(ux0, by + u['z_blat0'], ux1, by + u['z_blat1']), (252, 250, 247), w='W-WYPELNIENIE')
    r.wielokat(box(ux0, by + u['z_blat0'], ux1, by + u['z_blat1']), 'A-WYPOSAZ', lineweight=24)

    # Stojąca bateria nablatowa na tylnej półce Corianu (+850..+1025 mm, oś U2=13010)
    uosx = _bx(u['x_os'])
    r.wielokat(box(uosx - 19, by + 850, uosx + 19, by + 1025), 'A-WYPOSAZ', lineweight=20)
    r.linia((uosx - 12, by + 1025), (uosx + 12, by + 1025), 'A-WYPOSAZ', lineweight=22)

    # Designerskie bezramowe lustro okrągłe ścięte Ø 112 cm (prosta krawędź przylega do ściany E na x=bx, szer. 96 cm!)
    ls = D.LUSTRO
    xc_2d = _bx(ls['xc'])
    r.wielokat(_clipped_circle_2d(xc_2d, by + ls['zc'], ls['r'] + 16, bx), 'O-LED', linetype='KRESKOWA', lineweight=22)
    poly_s = _clipped_circle_2d(xc_2d, by + ls['zc'], ls['r'], bx)
    r.wypelnij(poly_s, (232, 240, 244), w='W-WYPELNIENIE')
    r.wielokat(poly_s, 'A-WYPOSAZ', lineweight=25)
    _mtekst(r, 'Lustro okrągłe ścięte WC3\nØ 112 cm (R=56) • szer. 96 cm\nŚcięcie przy E • HALO LED 3000K', (xc_2d + 50, by + ls['zc']), 1.10, sc, 'MC', 'X-OPISY', tlo=True)

    # Poziomy reling 30 cm z ręcznikiem AK3 (+92 cm) w 57 cm strefie gładkiego gresu + dyskretne GN13 (+30 cm)!
    ak3 = D.AKCESORIA[2]
    ak3_x0, ak3_x1 = _bx(ak3['x1']), _bx(ak3['x0'])
    r.linia((ak3_x0, by + ak3['z']), (ak3_x1, by + ak3['z']), 'A-WYPOSAZ', lineweight=28)
    r.wielokat(box(ak3_x0 + 35, by + 585, ak3_x1 - 35, by + ak3['z']), 'A-SIATKA', linetype='KRESKOWA', lineweight=12)
    _mtekst(r, 'AK3 reling (+92)\n30 cm stal szczotk.', ((ak3_x0 + ak3_x1) / 2, by + 1045), 0.98, sc, 'MC', 'X-OPISY', tlo=True)
    gx = _bx(12205)
    _sym_gniazdo(r, gx, by + 300, sc, angle_deg=90)
    _mtekst(r, 'GN13 (+30)', (gx, by + 185), 0.98, sc, 'MC', 'E-GNIAZDO', tlo=True)
    r.wielokat(box(uosx - 25, by, uosx + 25, by + 35), 'T-SSWIN', lineweight=20)
    _mtekst(r, 'ZA03', (uosx, by + 95), 1.0, sc, 'MC', 'T-SSWIN', tlo=True)
    r.wymiary([bx, uosx, ux1, gx, px0, bx + W_EW], by - 160, sc, 'x', by, 'mm', strona=-1)
    r.wymiary([by, by + u['z_szafka0'], by + 850, by + ls['z0'], by + ls['z1'], by + H], bx + W_EW + 140, sc, 'y', bx + W_EW, 'mm', strona=-1)

    # C: ściana E (SW18), lewo = N, prawo = S — gres 120×60 do +120 cm + aksamitna farba kaszmir wyżej!
    _draw_elev_frame(r, cx, cy, W_NS, H, 'WIDOK C — Ściana wschodnia (SW18)', 'Gres 120×60 do +120 cm + farba kaszmir wyżej + przekrój konsoli i baterii — brak pętli ściennych', sc)
    r.wypelnij(box(cx, cy, cx + W_NS, cy + HP), (236, 231, 222), w='W-WYPELNIENIE')
    r.linia((cx, cy + HP), (cx + W_NS, cy + HP), 'A-SCIANA-WYKONCZ', lineweight=24)
    r.wypelnij(box(cx + W_NS - 440, cy + u['z_szafka0'], cx + W_NS, cy + u['z_szafka1']), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(cx + W_NS - 440, cy + u['z_szafka0'], cx + W_NS, cy + u['z_szafka1']), 'A-WYPOSAZ', lineweight=20)
    r.wypelnij(box(cx + W_NS - 440, cy + u['z_blat0'], cx + W_NS, cy + u['z_blat1']), (252, 250, 247), w='W-WYPELNIENIE')
    r.wielokat(box(cx + W_NS - 440, cy + u['z_blat0'], cx + W_NS, cy + u['z_blat1']), 'A-WYPOSAZ', lineweight=20)
    r.wielokat(box(cx + W_NS - 72, cy + 850, cx + W_NS - 34, cy + 1025), 'A-WYPOSAZ', lineweight=18)
    _mtekst(r, 'Gres 120×60: 0..+120 cm (równo z Geberitem)\nFarba ceramiczna kaszmir: +120..+266 cm\nBRAK pętli ściennych (wyłącznie CO02.10)', (cx + 620, cy + 1900), 1.30, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([cx, cx + W_NS - 440, cx + W_NS], cy - 160, sc, 'x', cy, 'mm', strona=-1)
    r.wymiary([cy, cy + u['z_szafka0'], cy + 850, cy + HP, cy + H], cx + W_NS + 140, sc, 'y', cx + W_NS, 'mm', strona=-1)

    # D: ściana N (SW19c), lewo = W, prawo = E
    _draw_elev_frame(r, dx, dy, W_EW, H, 'WIDOK D — Ściana północna (SW19c)', 'Gres 0..+120 + farba wyżej + drzwi D-WC 80×205 + KL9 + TS07 + GN91 + bok monolitu W01', sc)
    r.wypelnij(box(dx, dy, dx + W_EW, dy + HP), (236, 231, 222), w='W-WYPELNIENIE')
    r.linia((dx, dy + HP), (dx + W_EW, dy + HP), 'A-SCIANA-WYKONCZ', lineweight=24)
    dr = D.DRZWI
    drx0, drx1 = dx + (dr['x0'] - D.XW_G), dx + (dr['x1'] - D.XW_G)
    r.wypelnij(box(drx0, dy, drx1, dy + 2080), (244, 240, 232), w='W-WYPELNIENIE')
    r.wielokat(box(drx0, dy, drx1, dy + 2080), 'A-STOLARKA', lineweight=28)
    r.wielokat(box(drx0 + 55, dy, drx1 - 55, dy + 2025), 'A-STOLARKA', lineweight=16)
    r.linia((drx0 + 95, dy + 1020), (drx0 + 210, dy + 1020), 'A-STOLARKA', lineweight=28)
    _mtekst(r, 'D-WC (D5)\n80×205\n(na zewn.)', ((drx0 + drx1) / 2, dy + 1400), 1.3, sc, 'MC', 'A-STOLARKA', tlo=True)
    r.wypelnij(box(dx, dy, dx + 220, dy + 1200), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(dx, dy, dx + 220, dy + 1200), 'A-WYPOSAZ', lineweight=18)
    r.wypelnij(box(dx, dy + 1204, dx + 220, dy + D.ZAB_WC['z_szafka1']), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(dx, dy + 1204, dx + 220, dy + D.ZAB_WC['z_szafka1']), 'A-WYPOSAZ', lineweight=18)
    gn91x, kl9x = dx + (12050 - D.XW_G), dx + (12320 - D.XW_G)
    _sym_gniazdo(r, gn91x, dy + 300, sc, angle_deg=90)
    _mtekst(r, 'GN91\n(+30)', (gn91x, dy + 185), 1.05, sc, 'MC', 'E-GNIAZDO', tlo=True)
    _sym_lacznik(r, kl9x, dy + 1100, sc, klaw=2, angle_deg=0)
    _mtekst(r, 'KL9\n(+110)', (kl9x - 135, dy + 1100), 1.05, sc, 'MC', 'E-STEROWANIE', tlo=True)
    _sym_czujnik(r, kl9x, dy + 1450, sc, code='TS', layer='T-AUTOMATYKA')
    _mtekst(r, 'TS07\n(+145)', (kl9x - 135, dy + 1450), 1.05, sc, 'MC', 'T-AUTOMATYKA', tlo=True)
    r.wymiary([dx, dx + 220, gn91x, kl9x, drx0, drx1, dx + W_EW], dy - 160, sc, 'x', dy, 'mm', strona=-1)
    r.wymiary([dy, dy + 300, dy + 1100, dy + 1450, dy + 2080, dy + H], dx + W_EW + 140, sc, 'y', dx + W_EW, 'mm', strona=-1)

    r.rzutnia(22, 22, 310, 365, (2180, 3300), 20)
    y_t = r.tabela(
        344, 396,
        [('Widok', 28), ('Ściana i główne elementy wykończenia (W9 FINAL — płytki +120 cm + ścięty okrąg Ø112)', 212)],
        [
            ('A — SW19a (W)', 'Monolit W01 (BEZ LED-a nad Geberitem): gres 0..+120 + czysty styk 4 mm + 3-frontowa szafka F2 (5 półek), po lewej farba wyżej +120, Acanto W02'),
            ('B — SW19b (S)', 'Gres 0..+120 + farba kaszmir wyżej, konsola 96 + bat. nablatowa PVD, ścięty okrąg Ø112 przy E (+122..+234) HALO, reling AK3 (+92), GN13 (+30)'),
            ('C — SW18 (E)', 'Gres 120×60 do +120 cm (równo z Geberitem) + farba ceramiczna kaszmir wyżej, przekrój konsoli 30 cm, brak pętli ściennych'),
            ('D — SW19c (N)', 'Gres 0..+120 + farba kaszmir wyżej, drzwi D-WC 80×205 (kaszmir + stal szczotk.), KL9 (+110), TS07 (+145), GN91 IP44 (+30)'),
        ],
        h=1.66, pad=0.62, tytul='ZESTAWIENIE ROZWINIĘĆ ŚCIAN — 1.08 WC GOŚCINNE (W9 FINAL)',
    )
    r.tabela(
        344, y_t - 8,
        [('Element', 44), ('Wysokość montażu od gotowej posadzki ±0,00 [mm]', 196)],
        [
            ('Okładzina ścienna', 'gres piaskowy 120×60: 0..+1200 (listwa 2 mm PVD); farba ceramiczna kaszmir: +1200..+2660'),
            ('Miska Geberit Acanto', 'górna krawędź ceramiki +415 (podwieszana +135)'),
            ('Przycisk Sigma 30', 'oś +1050 (stal szczotkowana); gres 0..+1200, czysty styk 4 mm (BEZ LED-a!)'),
            ('Monolit dąb F2 W01', '+1204..+2645 (3 fronty tip-on, 5 półek: +122,2/+150,3/+178,4/+206,5/+234,6)'),
            ('Konsola Corian / Szafka', 'Corian +785..+850 (gr. 65); szafka 24 cm F2: +545..+785 (organizer gościnny); LED WC2a: +545'),
            ('Bateria nablatowa', 'stojąca na tylnej półce Corianu (oś U2=13010, +850..+1025, stal szczotk. PVD — czysta ściana!)'),
            ('Lustro ścięty okrąg WC3', '+1220..+2340 (Ø 112 cm, ścięte 16 cm przy narożniku E, szer. 96 cm; 2 cm nad płytkami, 37 cm nad blatem!)'),
            ('HALO LED WC3 / WC2a', 'ściemniane obwodowe HALO 3000K (PWM1.CH4) + LED nocny pod konsolą +545 (PWM1.CH3)'),
            ('GN13 / KL9 / TS07 / AK3', '+300 / +1100 / +1450 (GN91: +300) | reling 30 cm S +920 (na płytkach, dół ręcznika +58 cm)'),
        ],
        h=1.60, pad=0.56, tytul='RZĘDNE MONTAŻOWE WYPOSAŻENIA I OSPRZĘTU',
    )

    out_path = OUT_DXF / 'F-1.08_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== 3. IE-1.08_Elektryka_SmartHome
def build_elektryka_108():
    sc = 20
    r = Rys(
        'A2', 'IE-1.08-01',
        '1.08 WC gościnne — Instalacje elektryczne, oświetlenie LED i Smart Home (W9 FINAL)',
        'Skala 1:20 • RPral (1.03) • PWM1.CH3 (WC2a) + PWM1.CH4 (WC3 ścięty okrąg Ø112 HALO) + IO2.DO08 (WC1) • SATEL Z36 • LS02.Z4 • autonomia L0/L1',
        'Elektryka i Smart Home', '1:20', m,
        stadium='BRAMKA 3 — PROJEKT WYKONAWCZY W9',
    )
    _ensure_layers(r)
    r.rzutnia(22, 68, 286, 330, (12560, -10810), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg(r, sc, detailed=False)
    _draw_fixtures_plan(r, sc, detailed=False)
    _draw_point_overlay(r, sc)

    r.linia((12320, -10044), (12220, -10420), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.linia((12220, -10420), (13010, -11050), 'O-OPRAWA', linetype='KRESKOWA', lineweight=15)
    r.linia((13010, -11050), (13010, -11600), 'O-OPRAWA', linetype='KRESKOWA', lineweight=15)
    r.linia((12320, -10044), (12300, -11030), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)

    W = r.wymiary
    W([D.XW, 11905, 12050, 12220, 12320, 13010, D.XE], -9760, sc, 'x', -9899, 'mm', strona=1)
    W([D.XW, 12205, 12475, 13010, D.XE], -11880, sc, 'x', -11644, 'mm', strona=-1)
    W([D.YS, -11050, -10420, D.YN], 13720, sc, 'y', 13445, 'mm', strona=-1)
    W([D.YS, -11030, D.YN], 11380, sc, 'y', 11540, 'mm', strona=1)

    rows = [(pt['id'], f'{pt["xy"][0]},{pt["xy"][1]},{pt["z"]}', pt['obwod'], pt['opis']) for pt in D.PUNKTY_EL]
    y_t = r.tabela(
        316, 396,
        [('ID', 14), ('X, Y, Z [mm]', 34), ('Obwód / Moduł', 48), ('Funkcja / uwagi montażowe (W9 FINAL)', 172)],
        rows, h=1.48, pad=0.50, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH, LED I SMART HOME (10 PKT)',
    )

    r.tabela(
        316, y_t - 6,
        [('Funkcja SH', 34), ('Logika autonomiczna L0 / L1 (BoneIO / PWM1.CH3-4 / LS02 / SATEL)', 234)],
        [
            ('Tryb dzień', 'MW4 (obecność) → WC1 (lampa wpuszczana 36°) + WC3 (obwodowe HALO ściętego okręgu Ø112 100%), zwłoka 3 min'),
            ('Tryb wieczór', 'KL9 k2 (krótkie) → nastrój SPA: WC2a (pod konsolą 65%) + WC3 (HALO ściętego okręgu Ø112 75%), bez oczka WC1'),
            ('Tryb noc', 'MW4 (22:00–06:30) → wyłącznie WC2a (LED 2700K pod konsolą 15%) + subtelne HALO WC3 (12%) — nie razi oczu'),
            ('KL9 (2-klaw.)', 'k1: wymuszenie dzień (WC1+WC3) | k2: nastrój SPA LED / przytrzymanie: płynne ściemnianie PWM1.CH3-4'),
            ('Rezerwa PWM1', 'Wykorzystane dokładnie 2 istniejące kanały (CH3: WC2a, CH4: WC3 HALO, ≤30 W) — rezerwa RPral/PWM1 = 37,5% (≥30% OK!)'),
            ('ZA03 / CO', 'ZA03 (SATEL Z36) → sprzętowe odcięcie zaworu W7; TS07 + TP03 → LS02.Z4 (wyłącznie podłogówka CO02.10)'),
            ('IP / Estetyka', 'Płytki 0..+120 cm + farba kaszmir wyżej, ścięty okrąg Ø112 przy narożniku E, bat. nablatowa, czysty monolit W01 (bez LED nad Geberitem)'),
        ],
        h=1.54, pad=0.54, tytul='LOGIKA STEROWANIA, SCENY LED I BEZPIECZEŃSTWO',
    )

    r.pt('LEGENDA WARSTW IE-1.08 (W9 FINAL):', 22, 54, 1.85, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'WC1 — lampa wpuszczana w sufit GK +2,66 m, dark-light 36° 3000K IP44 (oś umywalki 13010)', 22, 47),
        ('O-LED', 'WC2a (pod konsolą +54,5, PWM1.CH3) | WC3 (ściemniane obwodowe HALO ściętego okręgu Ø112 przy E, PWM1.CH4 — BEZ LED nad Geberitem!)', 22, 40),
        ('E-GNIAZDO', 'GN13 (dyskretne gniazdo S h+30 pod relingiem!) / GN91 (rezerwa ściana N) — oba IP44', 22, 33),
        ('T-AUTOMATYKA', 'KL9, MW4, TS07, TP03 (SELV 24 V) | T-SSWIN: ZA03 (SATEL Z36)', 22, 26),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.52)

    out_path = OUT_DXF / 'IE-1.08_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    for fn in (build_rzut_108, build_rozwiniecia_108, build_elektryka_108):
        p = fn()
        print(f'DXF OK: {p} ({p.stat().st_size // 1024} KB)')
