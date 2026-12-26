# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla WC gościnnego 1.08 — WERSJA 4 FINAL (spójna z 1.05).

Wszystkie wymiary i pozycje pochodzą wyłącznie ze wspólnego SSOT: wc_dane.py + model_pt2.py.
Arkusze:
  1. F-1.08_01_Rzut.dxf               (01_funkcja — rzut 1:20, konsola 96 cm, 57 cm oddechu od WC, ergonomia 10/10 OK)
  2. F-1.08_02_Rozwiniecia.dxf        (01_funkcja — 4 rozwinięcia ścian A/B/C/D od ±0,00 do +2,80 m, półokrąg R69, ramka Γ LED, reling AK3)
  3. IE-1.08_Elektryka_SmartHome.dxf  (03_instalacje — elektryka, 4-elementowy LED WC2a/WC2b/WC3, Smart Home, tabela obwodów)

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
m.pr = {**_m_base.pr, 'projekt': {**_m_base.pr.get('projekt', {}), 'data': '2026-12-26', 'rewizja': 'W4'}}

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


def _pure_semicircle_2d(x_wall_2d, zc, rad, steps=40):
    """Czysty półokrąg 180° (R=rad) wychodzący ze ściany E (w widoku B ściana E jest po LEWEJ stronie, łuk idzie w PRAWO!)."""
    pts = []
    for i in range(steps + 1):
        a = -math.pi * 0.5 + math.pi * i / steps
        pts.append((x_wall_2d + rad * math.cos(a), zc + rad * math.sin(a)))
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
    my0, my1 = u['y0'] + 58, u['y0'] + 58 + u['misa_d']
    g_misa = _rect_r(mx0, my0, mx1, my1, 35)
    r.wypelnij(g_misa, (253, 253, 252), w='W-WYPELNIENIE')
    r.wielokat(g_misa, 'A-WYPOSAZ', lineweight=18)
    _kolo(r, (u['x_os'], (my0 + my1) / 2), 22, 'A-WYPOSAZ', 13)
    # Bateria podtynkowa ścienna
    r.linia((u['x_os'], u['y0']), (u['x_os'], my0 + 145), 'A-WYPOSAZ', lineweight=24)

    ry = D.RYFLE_S
    r.wielokat(box(ry['x0'], D.YS_G, ry['x1'], D.YS_G + ry['grub']), 'A-WYPOSAZ', lineweight=13)
    ls = D.LUSTRO
    r.wielokat(box(ls['x0'], D.YS_G + ry['grub'] + 14, ls['x1'], D.YS_G + ry['grub'] + 32), 'O-LED', lineweight=18)

    if detailed:
        _mtekst(r, 'W03 • Corian 96 cm + bat. podtynk.\n(57 cm oddechu od strefy WC!)', (12940, u['y1'] + 95), 1.0, sc, 'MC', 'X-OPISY', tlo=True)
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
        elif pid == 'WC2b':
            r.linia((z['x_lico'] - 20, z['y0'] + 20), (z['x_lico'] - 20, z['y1'] - 20), 'O-LED', lineweight=30)
            r.linia((D.RYFLE_S['x0'], D.YS_G + 20), (D.RYFLE_S['x1'] - 15, D.YS_G + 20), 'O-LED', lineweight=26)
            _kolo(r, (D.RYFLE_S['led_vert_x'], D.YS_G + 14), 18, 'O-LED', 24)
            r.tekst('WC2b (ramka Γ + szczelina)', (12220, -11400), 0.95, sc, 'MC', 'O-LED', gr=True, tlo=True)
        elif pid == 'WC3':
            r.tekst('WC3 (Halo R69)', (13050, D.YS_G + 125), 1.0, sc, 'MC', 'O-LED', gr=True, tlo=True)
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
        '1.08 WC gościnne — Projekt funkcjonalny, posadzka i koordynacja (W4 FINAL — spójna z 1.05)',
        'Skala 1:20 • Lewitująca konsola Corian 96 (30 cm) + bat. podtynk. • Półokrąg R69 HALO • Reling AK3 w strefie 57 cm • Monolit Geberit',
        'Architektura wnętrz — funkcja 2D', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W4',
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
        [('ID', 16), ('Wym. [cm]', 28), ('Wyposażenie, materiały i spójność z 1.05 Łazienką rodziców (W4 FINAL)', 224)],
        [
            ('W01', '22×115×280', 'Monolityczna zabudowa Geberit (1:1 jak nad WC w 1.05!): gres 120×60 (0–120) + szczelina LED WC2b (+120..122,6) + 3-frontowa szafka dąb F2 tip-on do sufitu (+122,6..278,5, 5 półek na środki czystości, zapas 30+ rolek papieru i ręczniki)'),
            ('W02', '53×36×41,5', 'Miska WC Geberit Acanto rimless (gładka ceramika jak w 1.05, bez bidetty wg 09.11.2026) + przycisk Sigma 30 stal szczotkowana'),
            ('W03', '96×44×30', 'Ultrasmukła lewitująca konsola (+54,5 cm nad podłogą!): monoblok Corian (gr. 6,5 cm, oś U2=13010) + bateria podtynkowa (mieszacz po prawej!) + 24 cm szuflada dąb F2 (organizer gościnny) + LED WC2a (+54,5)'),
            ('WC3', 'Półokrąg R69', 'Designerskie bezramowe lustro — czysty półokrąg 180° wychodzący ze ściany E (69×138 cm, +117..+255; w osi U2 aż 46,7 cm nad blatem!) z miękkim HALO LED 3000K CRI≥95'),
            ('Ryfle/P5', '96×199 / 120×60', 'Portal pionowych ryfli 3D (+78,5..+277,5, identyczne z 1.05!) w świetlnej ramie Γ LED WC2b (+85..+278, bez ogonka!) • gres P5 120×60'),
            ('AK1–4', 'Stal szczotk.', 'Uchwyt papieru z półką (W01, +72), podwieszana szczotka WC (W01), poziomy reling 30 cm z ręcznikiem (ściana S, +92 w strefie 57 cm!), taca 1.05'),
        ],
        h=1.60, pad=0.58, tytul='ZESTAWIENIE WYPOSAŻENIA I WYKOŃCZEŃ — 1.08 WC GOŚCINNE (W4 FINAL)',
    )

    erg_rows = [(k, f'{zm}  (wym.: {mn}) — {st}') for k, zm, mn, st in D.tabela_ergonomii()]
    y_t2 = r.tabela(
        316, y_t - 5,
        [('Kryterium ergonomiczne', 78), ('Wartość zweryfikowana (scenariusze z ludźmi)', 190)],
        erg_rows, h=1.52, pad=0.50, tytul='ANALIZA ERGONOMII I KOMUNIKACJI — 10/10 OK (0 KOLIZJI)',
    )

    uw = (
        'ARCHITEKTURA WNĘTRZ W4 FINAL (100% SPÓJNOŚĆ Z 1.05 ŁAZIENKĄ RODZICÓW):\n'
        '• 57 cm czystego oddechu między strefą WC a lewitującą konsolą umywalkową 96 cm (wys. 30 cm, +54,5 cm nad podłogą) → ZERO kolizji, w niszy poziomy reling 30 cm AK3.\n'
        '• 4-elementowy architektoniczny LED bez sufitu podwieszanego (+2800 mm): ramka Γ LED przy ryflach 3D (+85..+278 + góra) + szczelina pod szafką Geberitu + LED pod konsolą (+54,5) + HALO półokrągłego lustra R69.\n'
        '• ZERO gniazd na ryflach 3D: dyskretne GN13 IP44 (kaszmir) nisko na h+35 cm pod relingiem AK3 na gładkim gresie ściany S.\n'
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
    _draw_rzedna(r, ox - 80, oy + h, 2.80, sc, side=-1)
    _mtekst(r, title, (ox + w / 2, oy + h + 165), 2.1, sc, 'MC', 'X-TYTUL', gr=True)
    _mtekst(r, sub, (ox + w / 2, oy + h + 85), 1.30, sc, 'MC', 'X-OPISY')


def build_rozwiniecia_108():
    sc = 20
    r = Rys(
        'A2', 'F-1.08-02',
        '1.08 WC gościnne — Rozwinięcia ścian A / B / C / D (W4 FINAL — spójna z 1.05)',
        'Skala 1:20 • Rzędne od ±0,00 do +2,80 m • Lewitująca konsola 96 (30 cm) + bat. podtynk., półokrąg R69 HALO, reling AK3, monolit Geberit',
        'Architektura wnętrz — rozwinięcia ścian', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W4',
    )
    _ensure_layers(r)
    W_EW = D.XE_G - D.XW_G   # 1750
    W_NS = D.YN_G - D.YS_G   # 1590
    H = D.H                  # 2800

    ax, ay = 0, 3550
    bx, by = 2350, 3550
    cx, cy = 0, 0
    dx, dy = 2350, 0

    # A: ściana W (zabudowa W01 — czysty monolit 1:1 jak w 1.05!), lewo = S, prawo = N
    _draw_elev_frame(r, ax, ay, W_NS, H, 'WIDOK A — Ściana zachodnia (monolit W01)', 'Gres 120×60 + szczelina LED (+120..122,6) + 3-frontowa szafka F2 do sufitu (5 półek) + Acanto', sc)
    z = D.ZAB_WC
    sx0, sx1 = ax + (z['y0'] - D.YS_G), ax + (z['y1'] - D.YS_G)  # +440..+1590
    wcos = ax + (z['y_os'] - D.YS_G)
    # Lewa strefa w gładkim gresie (czysta wolna przestrzeń 57 cm od konsoli umywalkowej!)
    r.wypelnij(box(ax, ay, sx0, ay + H), (238, 234, 226), w='W-WYPELNIENIE')
    r.wielokat(box(ax, ay, sx0, ay + H), 'A-WYPOSAZ', lineweight=18)
    # Dół Geberit (0..1200)
    r.wypelnij(box(sx0, ay, sx1, ay + z['z_stelaz']), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(sx0, ay, sx1, ay + z['z_stelaz']), 'A-WYPOSAZ', lineweight=25)
    # 26 mm szczelina cieniowa LED WC2b pod lewitującą szafką!
    r.wypelnij(box(sx0, ay + z['z_szczelina0'], sx1, ay + z['z_szczelina1']), (255, 240, 210), w='W-WYPELNIENIE')
    r.linia((sx0 + 15, ay + 1213), (sx1 - 15, ay + 1213), 'O-LED', lineweight=35)
    _mtekst(r, 'Szczelina LED WC2b (+120..+122,6)', ((sx0 + sx1) / 2, ay + 1295), 1.05, sc, 'MC', 'O-LED', tlo=True)
    # Monolityczna 3-frontowa szafka dębowa F2 (+1226..+2785, 5 półek)
    r.wypelnij(box(sx0, ay + z['z_szafka0'], sx1, ay + z['z_szafka1']), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(sx0, ay + z['z_szafka0'], sx1, ay + z['z_szafka1']), 'A-WYPOSAZ', lineweight=25)
    w_tot = sx1 - sx0
    for k in (1, 2):
        r.linia((sx0 + k * w_tot / 3.0, ay + z['z_szafka0']), (sx0 + k * w_tot / 3.0, ay + z['z_szafka1']), 'A-WYPOSAZ', lineweight=15)
    for pz in z['polki_z'][1:]:
        r.linia((sx0 + 20, ay + pz), (sx1 - 20, ay + pz), 'A-SIATKA', linetype='KRESKOWA', lineweight=9)
    _mtekst(r, 'Monolit dąb F2 • 3 fronty tip-on\n(+122,6..+278,5 • 5 półek:\nśrodki czystości + 30+ rolek papieru)', ((sx0 + sx1) / 2, ay + 2040), 1.2, sc, 'MC', 'X-OPISY', tlo=True)
    r.wielokat(box(wcos - 123, ay + z['przycisk_z'] - 82, wcos + 123, ay + z['przycisk_z'] + 82), 'A-WYPOSAZ', lineweight=18)
    r.wypelnij(_rect_r(wcos - 180, ay + 135, wcos + 180, ay + 415, 65), (252, 252, 250), w='W-WYPELNIENIE')
    r.wielokat(_rect_r(wcos - 180, ay + 135, wcos + 180, ay + 415, 65), 'A-WYPOSAZ', lineweight=25)
    ak1x = ax + (-10930 - D.YS_G)
    r.wielokat(box(ak1x - 72, ay + 645, ak1x + 72, ay + 725), 'A-WYPOSAZ', lineweight=18)
    _mtekst(r, 'AK1 (+72)', (ak1x, ay + 795), 1.0, sc, 'MC', 'X-OPISY', tlo=True)
    r.wielokat(box(ak1x - 44, ay + 135, ak1x + 44, ay + 430), 'A-WYPOSAZ', lineweight=18)
    _mtekst(r, 'AK2', (ak1x, ay + 490), 1.0, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([ax, sx0, ak1x, wcos, sx1], ay - 160, sc, 'x', ay, 'mm', strona=-1)
    r.wymiary([ay, ay + 415, ay + 1200, ay + 1226, ay + 2785, ay + H], ax + W_NS + 140, sc, 'y', ax + W_NS, 'mm', strona=-1)

    # B: ściana S (SW19b), lewo = E, prawo = W
    _draw_elev_frame(r, bx, by, W_EW, H, 'WIDOK B — Ściana południowa (SW19b)', 'Konsola Corian 96 (30 cm) + bat. podtynk. + portal ryfli 3D + ramka Γ LED + półokrąg R69 + reling AK3 + GN13', sc)
    _bx = lambda x: bx + (D.XE_G - x)
    px0, px1 = _bx(D.ZAB_WC['x_lico']), _bx(D.XW_G)
    r.wypelnij(box(px0, by, px1, by + H), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(px0, by, px1, by + H), 'A-WYPOSAZ', lineweight=22)

    # Portal pionowych ryfli 3D (96 cm, +785..+2775) + ramka Γ LED WC2b (+850..+2775 + górny +2780)!
    ry = D.RYFLE_S
    rx0, rx1 = _bx(ry['x1']), _bx(ry['x0'])
    r.wypelnij(box(rx0, by + ry['z0'], rx1, by + ry['z1']), (242, 237, 228), w='W-WYPELNIENIE')
    r.wielokat(box(rx0, by + ry['z0'], rx1, by + ry['z1']), 'A-WYPOSAZ', lineweight=18)
    rx = rx0 + 26
    while rx < rx1 - 6:
        r.linia((rx, by + ry['z0']), (rx, by + ry['z1']), 'A-SIATKA', lineweight=7)
        rx += 26
    # Pionowa linia LED WC2b — czysta ramka świetlna Γ (od blatu +850 do +2775, ZERO ogonka pod szafką!)
    lx_v = _bx(ry['led_vert_x'])
    r.linia((lx_v, by + ry['led_vert_z0']), (lx_v, by + 2775), 'O-LED', lineweight=35)
    r.linia((rx0 + 10, by + 2785), (rx1, by + 2785), 'O-LED', lineweight=35)
    _mtekst(r, 'Górny LED WC2b', ((rx0 + rx1) / 2, by + 2680), 1.0, sc, 'MC', 'O-LED', tlo=True)
    _mtekst(r, 'Pionowy LED WC2b (+85..+278)', (lx_v + 65, by + 1800), 1.0, sc, 'ML', 'O-LED', tlo=True, rot=90)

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

    # Podtynkowa bateria ścienna (+1000 — mieszacz PO PRAWEJ stronie wylewki w widoku B!)
    uosx = _bx(u['x_os'])
    mieszx = _bx(u['mieszacz_x'])
    _kolo(r, (uosx, by + u['bateria_z']), 28, 'A-WYPOSAZ', 20)
    _kolo(r, (mieszx, by + u['bateria_z']), 28, 'A-WYPOSAZ', 20)
    r.linia((mieszx, by + u['bateria_z']), (mieszx, by + u['bateria_z'] + 70), 'A-WYPOSAZ', lineweight=20)

    # Designerskie bezramowe lustro — CZYSTY PÓŁOKRĄG 180° R=690 mm wychodzący ze ściany E!
    ls = D.LUSTRO
    xw_2d = _bx(ls['x1'])
    poly_halo = _pure_semicircle_2d(xw_2d, by + ls['zc'], ls['r_arch'] + 16)
    r.wielokat(poly_halo, 'O-LED', linetype='KRESKOWA', lineweight=22)
    poly_lu = _pure_semicircle_2d(xw_2d, by + ls['zc'], ls['r_arch'])
    r.wypelnij(poly_lu, (232, 240, 244), w='W-WYPELNIENIE')
    r.wielokat(poly_lu, 'A-WYPOSAZ', lineweight=25)
    _mtekst(r, 'Lustro półokrąg 180°\nWC3 • R=69 cm ze ściany E\nHALO LED 3000K', (xw_2d + 310, by + ls['zc']), 1.15, sc, 'MC', 'X-OPISY', tlo=True)

    # Poziomy reling 30 cm z ręcznikiem AK3 (+92 cm) w 57 cm strefie gładkiego gresu + dyskretne GN13 (+35 cm)!
    ak3 = D.AKCESORIA[2]
    ak3_x0, ak3_x1 = _bx(ak3['x1']), _bx(ak3['x0'])
    r.linia((ak3_x0, by + ak3['z']), (ak3_x1, by + ak3['z']), 'A-WYPOSAZ', lineweight=28)
    r.wielokat(box(ak3_x0 + 35, by + 585, ak3_x1 - 35, by + ak3['z']), 'A-SIATKA', linetype='KRESKOWA', lineweight=12)
    _mtekst(r, 'AK3 reling (+92)\n30 cm stal szczotk.', ((ak3_x0 + ak3_x1) / 2, by + 1045), 0.98, sc, 'MC', 'X-OPISY', tlo=True)
    gx = _bx(12205)
    _sym_gniazdo(r, gx, by + 350, sc, angle_deg=90)
    _mtekst(r, 'GN13 (+35)', (gx, by + 235), 0.98, sc, 'MC', 'E-GNIAZDO', tlo=True)
    r.wielokat(box(uosx - 25, by, uosx + 25, by + 35), 'T-SSWIN', lineweight=20)
    _mtekst(r, 'ZA03', (uosx, by + 95), 1.0, sc, 'MC', 'T-SSWIN', tlo=True)
    r.wymiary([bx, uosx, rx1, gx, px0, bx + W_EW], by - 160, sc, 'x', by, 'mm', strona=-1)
    r.wymiary([by, by + u['z_szafka0'], by + 850, by + ls['z0'], by + ls['z1'], by + H], bx + W_EW + 140, sc, 'y', bx + W_EW, 'mm', strona=-1)

    # C: ściana E (SW18), lewo = N, prawo = S — czysta gładka ściana gres 120×60 (ręcznik przeniesiony na S!)
    _draw_elev_frame(r, cx, cy, W_NS, H, 'WIDOK C — Ściana wschodnia (SW18)', 'Czysty gładki gres 120×60 (jak w 1.05) + przekrój lewitującej konsoli — brak pętli ściennych', sc)
    r.wypelnij(box(cx + W_NS - 440, cy + u['z_szafka0'], cx + W_NS, cy + u['z_szafka1']), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(cx + W_NS - 440, cy + u['z_szafka0'], cx + W_NS, cy + u['z_szafka1']), 'A-WYPOSAZ', lineweight=20)
    r.wypelnij(box(cx + W_NS - 440, cy + u['z_blat0'], cx + W_NS, cy + u['z_blat1']), (252, 250, 247), w='W-WYPELNIENIE')
    r.wielokat(box(cx + W_NS - 440, cy + u['z_blat0'], cx + W_NS, cy + u['z_blat1']), 'A-WYPOSAZ', lineweight=20)
    _mtekst(r, 'Czysta ściana w gresie 120×60 (spójna z 1.05)\nBRAK pętli ściennych (usunięto CO02.11)\nWYŁĄCZNIE podłogówka CO02.10', (cx + 620, cy + 1600), 1.35, sc, 'MC', 'X-OPISY', tlo=True)
    r.wymiary([cx, cx + W_NS - 440, cx + W_NS], cy - 160, sc, 'x', cy, 'mm', strona=-1)
    r.wymiary([cy, cy + u['z_szafka0'], cy + 850, cy + H], cx + W_NS + 140, sc, 'y', cx + W_NS, 'mm', strona=-1)

    # D: ściana N (SW19c), lewo = W, prawo = E
    _draw_elev_frame(r, dx, dy, W_EW, H, 'WIDOK D — Ściana północna (SW19c)', 'Drzwi D-WC 80×205 (kaszmir + stal szczotk.) + KL9 + TS07 + GN91 + bok monolitu W01', sc)
    dr = D.DRZWI
    drx0, drx1 = dx + (dr['x0'] - D.XW_G), dx + (dr['x1'] - D.XW_G)
    r.wypelnij(box(drx0, dy, drx1, dy + 2080), (244, 240, 232), w='W-WYPELNIENIE')
    r.wielokat(box(drx0, dy, drx1, dy + 2080), 'A-STOLARKA', lineweight=28)
    r.wielokat(box(drx0 + 55, dy, drx1 - 55, dy + 2025), 'A-STOLARKA', lineweight=16)
    r.linia((drx0 + 95, dy + 1020), (drx0 + 210, dy + 1020), 'A-STOLARKA', lineweight=28)
    _mtekst(r, 'D-WC (D5)\n80×205\n(na zewn.)', ((drx0 + drx1) / 2, dy + 1400), 1.3, sc, 'MC', 'A-STOLARKA', tlo=True)
    r.wypelnij(box(dx, dy, dx + 220, dy + 1200), (224, 218, 206), w='W-WYPELNIENIE')
    r.wielokat(box(dx, dy, dx + 220, dy + 1200), 'A-WYPOSAZ', lineweight=18)
    r.wypelnij(box(dx, dy + 1226, dx + 220, dy + 2785), (206, 174, 134), w='W-WYPELNIENIE')
    r.wielokat(box(dx, dy + 1226, dx + 220, dy + 2785), 'A-WYPOSAZ', lineweight=18)
    gn91x, kl9x = dx + (12050 - D.XW_G), dx + (12320 - D.XW_G)
    _sym_gniazdo(r, gn91x, dy + 450, sc, angle_deg=90)
    _mtekst(r, 'GN91\n(+45)', (gn91x, dy + 570), 1.05, sc, 'MC', 'E-GNIAZDO', tlo=True)
    _sym_lacznik(r, kl9x, dy + 1050, sc, klaw=2, angle_deg=0)
    _mtekst(r, 'KL9\n(+105)', (kl9x - 135, dy + 1050), 1.05, sc, 'MC', 'E-STEROWANIE', tlo=True)
    _sym_czujnik(r, kl9x, dy + 1450, sc, code='TS', layer='T-AUTOMATYKA')
    _mtekst(r, 'TS07\n(+145)', (kl9x - 135, dy + 1450), 1.05, sc, 'MC', 'T-AUTOMATYKA', tlo=True)
    r.wymiary([dx, dx + 220, gn91x, kl9x, drx0, drx1, dx + W_EW], dy - 160, sc, 'x', dy, 'mm', strona=-1)
    r.wymiary([dy, dy + 450, dy + 1050, dy + 1450, dy + 2080, dy + H], dx + W_EW + 140, sc, 'y', dx + W_EW, 'mm', strona=-1)

    r.rzutnia(22, 22, 310, 365, (2180, 3300), 20)
    y_t = r.tabela(
        344, 396,
        [('Widok', 28), ('Ściana i główne elementy wykończenia (W4 FINAL — spójna z 1.05)', 212)],
        [
            ('A — SW19a (W)', 'Monolit W01: gres 120×60 (0–120) + szczelina LED (+120..122,6) + 3-frontowa szafka F2 (5 półek do sufitu), Acanto W02, AK1/AK2 (stal szczotk.)'),
            ('B — SW19b (S)', 'Portal ryfli 3D 96 cm w ramce Γ LED WC2b, lewitująca konsola 30 cm + bat. podtynk., półokrąg R69, reling AK3 (+92), GN13 (+35)'),
            ('C — SW18 (E)', 'Czysty gładki piaskowy gres 120×60 (jak w 1.05), przekrój konsoli 30 cm, brak pętli ściennych'),
            ('D — SW19c (N)', 'Drzwi D-WC 80×205 na zewnątrz (kaszmir + klamka stal szczotk.), KL9 (+105), TS07 (+145), rezerwa GN91 IP44 (+45)'),
        ],
        h=1.66, pad=0.62, tytul='ZESTAWIENIE ROZWINIĘĆ ŚCIAN — 1.08 WC GOŚCINNE (W4 FINAL)',
    )
    r.tabela(
        344, y_t - 8,
        [('Element', 44), ('Wysokość montażu od gotowej posadzki ±0,00 [mm]', 196)],
        [
            ('Miska Geberit Acanto', 'górna krawędź ceramiki +415 (podwieszana +135)'),
            ('Przycisk Sigma 30', 'oś +1050 (stal szczotkowana); szczelina LED WC2b: +1200..+1226'),
            ('Monolit dąb F2 W01', '+1226..+2785 (3 fronty tip-on, 5 półek: +124,4/+155/+185,5/+216/+246,5)'),
            ('Konsola Corian / Szafka', 'Corian +785..+850 (gr. 65); szafka 24 cm F2: +545..+785 (organizer gościnny); LED WC2a: +545'),
            ('Bateria podtynkowa', 'oś +1000 (wylewka U2=13010, mieszacz po PRAWEJ ręce x=12905)'),
            ('Lustro półokrąg R69 WC3', '+1170..+2550 (wychodzi ze ściany E, w osi U2: +1317..+2403 = 46,7 cm nad blatem!)'),
            ('Ramka Γ LED WC2b', 'pion x=12464 (+850..+2775 — bez ogonka!) + góra ryfli +2780 (strop monolit +2800)'),
            ('GN13 / KL9 / TS07', '+350 (dyskretne gniazdo S pod relingiem) / +1050 / +1450 (GN91: +450)'),
            ('AK1 / AK2 / AK3', '+720 (półka tel.) / +135..+430 / poziomy reling 30 cm S +920 (dół ręcznika +58 cm)'),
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
        '1.08 WC gościnne — Instalacje elektryczne, oświetlenie LED i Smart Home (W4 FINAL)',
        'Skala 1:20 • RPral (1.03) • PWM1.CH3 (WC2a) + PWM1.CH4 (WC2b) + IO2.DO08 (WC1+WC3) • SATEL Z36 • LS02.Z4 • autonomia L0/L1',
        'Elektryka i Smart Home', '1:20', m,
        stadium='BRAMKA 3 — PROJEKT WYKONAWCZY W4',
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
    W([D.XW, 12205, 12464, 13010, D.XE], -11880, sc, 'x', -11644, 'mm', strona=-1)
    W([D.YS, -11050, -10420, D.YN], 13720, sc, 'y', 13445, 'mm', strona=-1)
    W([D.YS, -11030, D.YN], 11380, sc, 'y', 11540, 'mm', strona=1)

    rows = [(pt['id'], f'{pt["xy"][0]},{pt["xy"][1]},{pt["z"]}', pt['obwod'], pt['opis']) for pt in D.PUNKTY_EL]
    y_t = r.tabela(
        316, 396,
        [('ID', 14), ('X, Y, Z [mm]', 34), ('Obwód / Moduł', 48), ('Funkcja / uwagi montażowe (W4 FINAL)', 172)],
        rows, h=1.48, pad=0.50, tytul='ZESTAWIENIE PUNKTÓW ELEKTRYCZNYCH, LED I SMART HOME (11 PKT)',
    )

    r.tabela(
        316, y_t - 6,
        [('Funkcja SH', 34), ('Logika autonomiczna L0 / L1 (BoneIO / PWM1.CH3-4 / LS02 / SATEL)', 234)],
        [
            ('Tryb dzień', 'MW4 (obecność) → WC1 + WC3 (halo półokręgu 3000K) + WC2b (ramka Γ ryfli + szczelina Geberit 70%), zwłoka 3 min'),
            ('Tryb wieczór', 'KL9 k2 (krótkie) → nastrój SPA: WC2a (pod konsolą 60%) + WC2b (ramka Γ ryfli + szczelina 100%) + WC3 (halo), bez oczka WC1'),
            ('Tryb noc', 'MW4 (22:00–06:30) → wyłącznie WC2a (LED 2700K pod konsolą 15%) + WC2b (20% szczelina/ramka Γ) — nie razi oczu'),
            ('KL9 (2-klaw.)', 'k1: wymuszenie dzień (WC1+WC3+WC2b) | k2: nastrój SPA LED / przytrzymanie: ściemnianie PWM1.CH3-4'),
            ('Rezerwa PWM1', 'Wykorzystane dokładnie 2 istniejące kanały (CH3: WC2a, CH4: WC2b, ≤30 W) — rezerwa RPral/PWM1 = 37,5% (≥30% OK!)'),
            ('ZA03 / CO', 'ZA03 (SATEL Z36) → sprzętowe odcięcie zaworu W7; TS07 + TP03 → LS02.Z4 (wyłącznie podłogówka CO02.10)'),
            ('IP / Estetyka', 'ZERO gniazd na ryflach 3D! GN13 IP44 nisko h+35 cm pod relingiem AK3 (gładki gres S); GN91 IP44 na ścianie N'),
        ],
        h=1.54, pad=0.54, tytul='LOGIKA STEROWANIA, SCENY LED I BEZPIECZEŃSTWO',
    )

    r.pt('LEGENDA WARSTW IE-1.08 (W4 FINAL):', 22, 54, 1.85, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'WC1 — downlight dark-light 36° 3000K IP44 (oś umywalki 13010)', 22, 47),
        ('O-LED', 'WC2a (pod konsolą +54,5) | WC2b (ramka Γ ryfli +85..+278 + szczelina Geberitu) | WC3 (halo półokręgu R69)', 22, 40),
        ('E-GNIAZDO', 'GN13 (dyskretne gniazdo S h+35 pod relingiem!) / GN91 (rezerwa ściana N) — oba IP44', 22, 33),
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
