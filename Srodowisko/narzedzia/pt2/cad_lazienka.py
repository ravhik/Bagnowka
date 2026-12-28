# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Łazienki rodziców 1.05 — WERSJA 2.

Wszystkie wymiary i pozycje pochodzą wyłącznie ze wspólnego SSOT: laz_dane.py + model_pt2.py.
Arkusze W2:
  1. F-1.05_01_Rzut.dxf               (01_funkcja — rzut 1:20, Radaway DWJ łuk drzwi, wnęka 179 cm, Corian ZATW.)
  2. F-1.05_02_Rozwiniecia.dxf        (01_funkcja — 4 rozwinięcia A/B/C/D, sufit GK +2,66 z wnękami LED, CO02.06)
  3. IE-1.05_Elektryka_SmartHome.dxf  (03_instalacje — ukryte gniazda 2×2+2×1, KL5+KL5-ROL bez PN1, RH05, AU03)
  4. IS-1.05_Sanitarne_CO_Wentylacja.dxf (03_instalacje — ślimak CO02.05, CO02.06, ZW/CWU/CYR/KA, W-1.05+RH05)
"""
import os
import sys
from pathlib import Path

import copy
os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import Polygon, box

from bagnowka.cad import Rys
from cad_pokoje import (
    _arc_pts,
    _bifilar_rect,
    _draw_rzedna,
    _draw_view_marker,
    _fillet_poly,
    _sym_czujnik,
    _sym_gniazdo,
    _sym_lacznik,
    _sym_oprawa,
    _sym_wywiew,
)
import laz_dane as D
from model_pt2 import O, m

OUT_DXF = O / '_robocze' / 'dxf_pokoje'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def _mtekst(r, txt, pos, h, sc, al='MC', w='X-OPISY', gr=False, tlo=False, rot=0):
    lines = str(txt).split('\n')
    step = h * sc * 1.45
    y0 = pos[1] + (len(lines) - 1) * step / 2.0
    for i, ln in enumerate(lines):
        r.tekst(ln, (pos[0], y0 - i * step), h, sc, al, w, gr=gr, tlo=tlo, rot=rot)


def _draw_arch_bg_105(r, sc, detailed=True):
    reg = box(15150, -11350, 18150, -7200)
    for nm, x0, y0, x1, y1, mat, gr_m in D.SCIANY_MUR:
        g = box(x0, y0, x1, y1).intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=(50 if gr_m >= 240 else 35) if detailed else 25)

    # Przedścianka instalacyjna E (17415..17625, -10974..-9169)
    ze = D.ZAB_E
    g_ze = box(ze['x_lico'], D.YS_G, D.XE, ze['y1'])
    r.wypelnij(g_ze, (224, 224, 222) if detailed else (240, 240, 238), w='W-WYPELNIENIE')
    r.wielokat(g_ze, 'A-SCIANA-WYKONCZ', lineweight=25 if detailed else 18)

    # Wnęka kosmetyczna OD ŚCIANY DO ŚCIANY w SW14 (15625..17415 = 1790 mm!)
    wn = D.KABINA['wneka']
    g_wn = box(wn['x0'], wn['y0'], wn['x1'], D.YS_G)
    r.wypelnij(g_wn, (252, 248, 240), w='W-WYPELNIENIE')
    r.wielokat(g_wn, 'A-NAD', linetype='KRESKOWA', lineweight=18)

    # Obrys gotowych płytek wewnątrz 1.05
    r.wielokat(box(D.XW_G, D.YS_G, D.XE_G, D.YN_G), 'A-SCIANA-WYKONCZ', lineweight=20 if detailed else 13)

    # Drzwi D-1.05 (80×205, otwierane NA ZEWNĄTRZ na korytarz 1.02)
    dr = D.DRZWI
    r.wypelnij(box(dr['x_mur0'], dr['y0'], D.XW_G, dr['y1']), (255, 255, 255), w='W-WYPELNIENIE')
    r.linia((D.XW_G, dr['y0']), (D.XW_G, dr['y1']), 'A-STOLARKA', lineweight=13)
    zx, zy = dr['zawias']
    sw = dr['skrzydlo_w']
    r.wielokat(box(zx - sw, zy - 44, zx, zy), 'A-STOLARKA', lineweight=25)
    r.lam(_arc_pts(zx, zy, sw, 180, 270, 24), 'A-OTWIERANIE', zam=False, lineweight=15)
    if detailed:
        _mtekst(r, 'D-1.05 80×205\n(na zewn.)', (zx - 610, zy - 440), 1.3, sc, 'MC', 'A-STOLARKA', tlo=True)

    # Okno O3-1.05 (84×230, mleczne +160, roleta na KL5-ROL)
    ok = D.OKNO
    r.wypelnij(box(D.XE_G, ok['y0'], ok['x_mur1'], ok['y1']), (235, 246, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ok['x_mur0'], ok['y0'], ok['x_mur1'], ok['y1']), 'A-STOLARKA', lineweight=25)
    r.linia((ok['x_mur0'] + 80, ok['y0']), (ok['x_mur0'] + 80, ok['y1']), 'A-STOLARKA', lineweight=18)
    r.linia((ok['x_mur0'] + 140, ok['y0']), (ok['x_mur0'] + 140, ok['y1']), 'A-STOLARKA', lineweight=18)
    if detailed:
        _mtekst(r, 'O3-1.05 84×230\n(mleczne +160,\nroleta KL5-ROL)', (ok['x_mur1'] + 370, (ok['y0'] + ok['y1']) / 2), 1.2, sc, 'ML', 'A-STOLARKA', tlo=True)

    if detailed:
        for gx in D.PLYTKI['pos_x_fugi']:
            r.linia((gx, D.YS_G), (gx, D.YN_G), 'A-POSADZKA', lineweight=9)
        for gy in D.PLYTKI['pos_y_fugi']:
            xe_l = ze['x_lico'] if gy < ze['y1'] else D.XE_G
            r.linia((D.XW_G, gy), (xe_l, gy), 'A-POSADZKA', lineweight=9)


def _draw_furniture_105(r, sc, detailed=True):
    # 1. Zabudowa umywalkowa Corian 196×52 cm (ZATWIERDZONA!)
    u = D.UMYWALKA
    g_u = box(D.XW_G, u['y0'], D.XE_G, u['y1'])
    r.wypelnij(g_u, (246, 241, 232) if detailed else (250, 248, 244), w='W-WYPELNIENIE')
    r.wielokat(g_u, 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 13)
    y_m1 = u['y1'] - 105
    y_m0 = y_m1 - u['misa_d']
    for ax in u['osie_x']:
        g_m = box(ax - u['misa_w'] / 2, y_m0, ax + u['misa_w'] / 2, y_m1)
        r.wypelnij(g_m, (255, 255, 255), w='W-WYPELNIENIE')
        r.wielokat(g_m, 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)
        r.m.add_circle((ax, (y_m0 + y_m1) / 2 + 15), 22, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 13})
        r.m.add_circle((ax, u['y1'] - 56), 20, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 18})
        r.linia((ax, u['y1'] - 56), (ax, y_m1 - 65), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=18)
    lu = u['lustro']
    r.wielokat(box(lu['x0'], lu['y0'], lu['x1'], lu['y1']), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    if detailed:
        r.tekst('L01 Corian 196×52 ZATW. (2×2 szufl., gniazda ukryte)', (16620, u['y0'] - 85), 1.35, sc, 'TC', 'W-ZABUDOWA', gr=True, tlo=True)

    # 2. Kabina 3-elementowa Radaway Essenza Pro DWJ+S (stała W 30 + drzwi wahadłowe 74 + stała E 75 cm — ZERO kolizji!)
    kb = D.KABINA
    ys = kb['y_szklo']
    od = kb['odplyw']
    r.wypelnij(box(od['x0'], od['y0'], od['x1'], od['y1']), (210, 214, 218), w='W-WYPELNIENIE')
    r.wielokat(box(od['x0'], od['y0'], od['x1'], od['y1']), 'W-MEBLE' if detailed else 'S-KAN', lineweight=20)
    if detailed:
        for p1, p2 in [((kb['x0'], kb['y0']), (od['x0'], od['y0'])), ((kb['x0'], kb['y1']), (od['x0'], od['y1']))]:
            r.linia(p1, p2, 'A-POSADZKA', linetype='KRESKOWA', lineweight=9)
        r.tekst('i=1,5% →', (16820, -10430), 1.25, sc, 'MC', 'A-POSADZKA', tlo=True)
    des = kb['deszczownica']
    r.m.add_circle((des['x'], des['y']), des['r'], dxfattribs={'layer': 'A-NAD', 'linetype': 'KRESKOWA', 'lineweight': 15})
    r.linia((des['x'], des['y']), (D.ZAB_E['x_lico'], des['y']), 'A-NAD', linetype='KRESKOWA', lineweight=15)
    # Stała tafla W (300 mm — osłania ręczniki!) + drzwi uchylne wahadłowe 180° (740 mm) + stała tafla E (750 mm)
    r.wielokat(box(kb['x_stalaW0'], ys - 8, kb['x_stalaW1'], ys + 8), 'A-STOLARKA', lineweight=30)
    r.wielokat(box(kb['x_stala0'], ys - 8, kb['x_stala1'], ys + 8), 'A-STOLARKA', lineweight=30)
    r.linia((kb['x_zawias'] + 40, ys), (D.ZAB_E['x_lico'], -10420), 'A-NAD', linetype='KRESKOWA', lineweight=15)
    r.wielokat(box(kb['x_drzwi0'], ys - 6, kb['x_drzwi1'], ys + 6), 'A-STOLARKA', lineweight=22)
    r_drz = kb['x_drzwi1'] - kb['x_drzwi0']
    # Łuk otwierania 90° NA ZEWNĄTRZ (30 cm od ściany W → +20 cm luzu od ręczników!) + przerywany 90° DO WEWNĄTRZ
    r.lam(_arc_pts(kb['x_zawias'], ys, r_drz, 180, 90, 26), 'A-OTWIERANIE', zam=False, lineweight=15)
    r.linia((kb['x_zawias'], ys), (kb['x_zawias'], ys + r_drz), 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=15)
    r.lam(_arc_pts(kb['x_zawias'], ys, r_drz, 180, 270, 22), 'A-OTWIERANIE', zam=False, linetype='KRESKOWA', lineweight=9)
    if detailed:
        _mtekst(r, 'L02 RADAWAY 3-CZ. (30+74+75 cm)\nDrzwi wahadłowe — 0 kolizji z wieszakami!', (16550, -10315), 1.15, sc, 'MC', 'W-MEBLE', gr=True, tlo=True)
        r.tekst('WNĘKA LED 179×32 + NISZA SUFITU GK TYLKO ŚCIANA S (SW14)', (16520, -11075), 1.12, sc, 'TC', 'O-LED', gr=True, tlo=True)

    # 3. WC Geberit Acanto (530 mm) + Bidetta + ergonomiczny stojak WC 3w1 (z lewej!)
    wc = D.WC
    yc = wc['y_os']
    g_wc = Polygon([
        (wc['x_sciana'], yc - 180), (wc['x_front'] + 140, yc - 180),
        (wc['x_front'] + 45, yc - 150), (wc['x_front'], yc - 75),
        (wc['x_front'], yc + 75), (wc['x_front'] + 45, yc + 150),
        (wc['x_front'] + 140, yc + 180), (wc['x_sciana'], yc + 180),
    ])
    r.wypelnij(g_wc, (252, 252, 250), w='W-WYPELNIENIE')
    r.wielokat(g_wc, 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 13)
    r.linia((wc['x_sciana'] - 105, yc - 150), (wc['x_sciana'] - 105, yc + 150), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=13)
    bd = wc['bidetta']
    r.m.add_circle((bd['x'] - 38, bd['y']), 22, dxfattribs={'layer': 'W-MEBLE' if detailed else 'S-WOD-ZW', 'lineweight': 18})
    # Ścienny uchwyt papieru z półeczką na telefon (na zabudowie Geberitu po lewej — BEZ stojaka!) + podwieszana szczotka WC
    pa = wc['papier']
    r.wypelnij(box(pa['x'] - pa['gleb'], pa['y'] - pa['szer'] / 2, pa['x'], pa['y'] + pa['szer'] / 2), (236, 236, 234), w='W-WYPELNIENIE')
    r.wielokat(box(pa['x'] - pa['gleb'], pa['y'] - pa['szer'] / 2, pa['x'], pa['y'] + pa['szer'] / 2), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)
    sz = wc['szczotka']
    r.m.add_circle((sz['x'] - 68, sz['y']), 44, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 13})
    if detailed:
        r.tekst('L04 Geberit', (wc['x_front'] + 245, yc), 1.25, sc, 'MC', 'W-MEBLE', gr=True)
        r.tekst('BD1', (bd['x'] - 110, bd['y']), 1.1, sc, 'MR', 'W-MEBLE')
        r.tekst('Papier+półka', (pa['x'] - 125, pa['y'] + 15), 0.95, sc, 'MR', 'W-MEBLE', tlo=True)

    # 4. Rozszerzona listwa 4 wieszaków L05 (bez tabletu PN1!)
    wi = D.WIESZAKI
    r.wypelnij(box(D.XW_G, wi['y0'], D.XW_G + 45, wi['y1']), (230, 214, 192), w='W-WYPELNIENIE')
    r.wielokat(box(D.XW_G, wi['y0'], D.XW_G + 45, wi['y1']), 'W-ZABUDOWA', lineweight=20)
    if detailed:
        r.tekst('L05 (4×)', (D.XW_G + 80, (wi['y0'] + wi['y1']) / 2), 1.2, sc, 'ML', 'W-ZABUDOWA', gr=True, tlo=True)


def _draw_el_overlay_105(r, sc, mode='koord'):
    # Oprawy wpuszczane w sufit GK H2 (h=2660)
    for oid, (dx, dy) in (('Ł1a', (0, -110)), ('Ł1b', (0, -110)), ('Ł1c', (115, 0)), ('Ł6', (-110, 0))):
        p = D.PUNKTY_EL[oid]
        _sym_oprawa(r, p['x'], p['y'], sc)
        r.tekst(oid, (p['x'] + dx, p['y'] + dy), 1.28, sc, 'MC', 'O-OPRAWA', gr=True, tlo=True)

    # Profile LED:
    # Ł3 (nocny pod szafką dębową), Ł2d/Ł2g (pod szafką lustrzaną + w niszy sufitu nad szafką — ZERO LED na szkle!),
    # Ł6-LED (obwodowa szczelina pływającego sufitu GK w kabinie W+S+E + wnęka SW14 179 cm!)
    u = D.UMYWALKA
    r.linia((u['x0'] + 40, u['y0'] + 65), (u['x1'] - 40, u['y0'] + 65), 'O-LED', lineweight=32)
    r.tekst('Ł3 LED noc', (16620, u['y0'] + 135), 1.12, sc, 'MC', 'O-LED', gr=True, tlo=True)
    r.linia((u['lustro']['x0'] + 25, D.YN_G - 120), (u['lustro']['x1'] - 25, D.YN_G - 120), 'O-LED', lineweight=32)
    r.tekst('Ł2d (pod szafką) + Ł2g (sufit GK)', (16620, D.YN_G - 65), 1.05, sc, 'MC', 'O-LED', gr=True, tlo=True)

    # Wnęka LED sufitu GK TYLKO przy ścianie S (SW14 — 179 cm równolegle nad wnęką kosmetyczną!)
    y_nisz = D.KABINA['sufit_nisza']['y_krawedz']
    r.linia((D.XW_G + 10, y_nisz), (D.ZAB_E['x_lico'] - 10, y_nisz), 'O-LED', lineweight=35)
    r.linia((D.XW_G + 10, D.YS_G - 22), (D.ZAB_E['x_lico'] - 10, D.YS_G - 22), 'O-LED', lineweight=35)
    r.tekst('Ł6-LED (nisza sufitu GK + wnęka SW14 — tylko ściana S)', (16520, y_nisz + 85), 1.08, sc, 'BC', 'O-LED', gr=True, tlo=True)

    # Gniazda UKRYTE przy lustrze (2×2 pod + 2×1 w) + dyskretne GN-WC na BOKU N przedścianki WC!
    for gid, ang, (dx, dy) in (
        ('GN50a', 270, (-30, -175)),
        ('GN50b', 270, (30, -175)),
        ('GN89a', 270, (130, -75)),
        ('GN89b', 270, (-130, -75)),
        ('GN-WC', 90,  (-50, 145)),
        ('GN90',  180, (-175, -45)),
    ):
        p = D.PUNKTY_EL[gid]
        _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=ang)
        r.tekst(gid, (p['x'] + dx, p['y'] + dy), 1.05, sc, 'MC', 'E-GNIAZDO', gr=True, tlo=True)

    # Sterowanie: 2-krotna ramka KL5 + KL5-ROL (BEZ PN1!), TS05, RH05 przy W-1.05, MW3, AU03, ZA02
    kl = D.PUNKTY_EL['KL5']
    _sym_lacznik(r, kl['x'], kl['y'], sc, klaw=4, angle_deg=0)
    r.tekst('KL5 + KL5-ROL', (kl['x'] + 165, kl['y']), 1.15, sc, 'ML', 'E-STEROWANIE', gr=True, tlo=True)
    ts = D.PUNKTY_EL['TS05']
    _sym_czujnik(r, ts['x'] + 45, ts['y'], sc, code='TS')
    r.tekst('TS05', (ts['x'] + 135, ts['y']), 1.15, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
    mw = D.PUNKTY_EL['MW3']
    _sym_czujnik(r, mw['x'], mw['y'], sc, code='MW')
    r.tekst('MW3', (mw['x'], mw['y'] + 95), 1.15, sc, 'BC', 'T-AUTOMATYKA', gr=True, tlo=True)
    au = D.PUNKTY_EL['AU03']
    _sym_czujnik(r, au['x'], au['y'], sc, code='AU')
    r.tekst('AU03 (IP65)', (au['x'], au['y'] - 95), 1.1, sc, 'TC', 'T-AUTOMATYKA', gr=True, tlo=True)
    za = D.PUNKTY_EL['ZA02']
    _sym_czujnik(r, za['x'], za['y'], sc, code='ZA', layer='T-SSWIN')
    r.tekst('ZA02', (za['x'], za['y'] - 95), 1.1, sc, 'TC', 'T-SSWIN', gr=True, tlo=True)
    rh = D.PUNKTY_EL['RH05']
    _sym_czujnik(r, rh['x'], rh['y'], sc, code='RH')
    r.tekst('RH05 (BOOST)', (rh['x'] + 95, rh['y'] - 55), 1.05, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
    if mode == 'koord':
        _sym_wywiew(r, D.WENT['x'], D.WENT['y'], sc)
        r.tekst('W-1.05', (D.WENT['x'] - 95, D.WENT['y'] + 95), 1.15, sc, 'BR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: F-1.05_01_Rzut (W2)
def build_rzut_105():
    sc = 20
    r = Rys(
        'A2', 'F-1.05-01',
        '1.05 Łazienka rodziców — Projekt funkcjonalny, posadzka i koordynacja (Wersja 5)',
        'Skala 1:20 • Radaway 3-cz. (0 kolizji z wieszakami!) • monolit WC + papier z półeczką na Gebericie + GN-WC z boku • LED sufitu GK tylko ściana S',
        'Architektura wnętrz — funkcja 2D', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W5',
    )
    r.rzutnia(22, 68, 286, 330, (16600, -9300), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_105(r, sc, detailed=True)
    _draw_furniture_105(r, sc, detailed=True)
    _draw_el_overlay_105(r, sc, mode='koord')

    _draw_view_marker(r, 16620, -8600, 0, 1, 'A', sc)
    _draw_view_marker(r, 16720, -9525, 1, 0, 'B', sc)
    _draw_view_marker(r, 16520, -10120, 0, -1, 'C', sc)
    _draw_view_marker(r, 16180, -9220, -1, 0, 'D', sc)

    W = r.wymiary
    W([D.XW_G, 15925, 16665, 17070, D.ZAB_E['x_lico'], D.XE_G], -7180, sc, 'x', -7369, 'mm', strona=1)
    W([D.XW, D.XE], -6940, sc, 'x', -7369, 'mm', strona=1)
    W([D.YS_G, D.KABINA['y1'], D.DRZWI['y0'], D.DRZWI['y1'], D.UMYWALKA['y0'], D.YN_G], 15140, sc, 'y', 15480, 'mm', strona=1)
    W([D.YS, D.YN], 14900, sc, 'y', 15480, 'mm', strona=1)
    W([D.YS_G, D.KABINA['y1'], D.WC['y_os'], D.OKNO['y0'], D.OKNO['y1'], D.YN_G], 18120, sc, 'y', 17880, 'mm', strona=-1)

    r.linia((D.XW_G + 40, -9525), (D.WC['x_front'], -9525), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('126 cm przed WC', (16250, -9470), 1.2, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    r.linia((16620, D.KABINA['y1'] + 30), (16620, D.UMYWALKA['y0']), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('173 cm strefa ruchu', (16660, -8940), 1.2, sc, 'ML', 'K-STREFA', gr=True, tlo=True)

    tab_meb = [
        ('L01', '199×52×85', 'Corian Glacier White ZATW., 2×2 szuflady dąb F2 z blendami 40 mm (0 gniazd pod umywalką!); szafka lustrzana 196×105 (LED Ł2d pod + Ł2g sufit GK, ukryte gniazda 2×2 pod spodem + 2×1 w środku)'),
        ('L02', '179×109×200', 'Kabina 3-elementowa Radaway Essenza Pro DWJ+S (stal szczotk., szkło 8 mm: stała W 30 cm + drzwi wahadłowe 180° 74 cm + stała E 75 cm — ZERO kolizji z wieszakami i WC!), Viega 800, Raindance S 300, wnęka SW14 179×32 + nisza LED GK TYLKO ściana S'),
        ('L03', '21×181×266', 'Przedścianka E gł. 20 cm (bez kucia SZ!): iBox + Geberit Duofix Sigma + zlicowana monolityczna szafka dębowa (+121,5..+264,5, BEZ otwartej półki!) + ukryte GN-WC na boku N przedścianki (h+76)'),
        ('L04', '53×36×41,5', 'Miska WC Geberit Acanto (gładka ceramika) + bidetta Hansgrohe BD1 + ścienny uchwyt papieru ze stali szczotk. z górną półeczką na tel. (na Gebericie po lewej h+72 przy GN-WC, BEZ stojaka!) + podwieszana szczotka WC + rezerwa GN90'),
        ('L05', '36×6×168', 'Listwa dębowa 4 haczyki stal szczotk. na ścianie W (BEZ CO ściennego; +20 cm czystego luzu do drzwi kabiny!) + 2 haczyki na ręczniki do rąk WYŻEJ nad blatem (h+122 cm)'),
    ]
    y_t = r.tabela(
        316, 396,
        [('ID', 14), ('Wym. [cm]', 28), ('Wyposażenie, materiały i zatwierdzone decyzje inwestora (W5)', 226)],
        tab_meb, h=1.75, pad=0.72, tytul='ZESTAWIENIE WYPOSAŻENIA I DECYZJI INWESTORA — 1.05 ŁAZIENKA RODZICÓW (W5)',
    )

    tab_erg = [
        ('Światło i wysokość', '201 × 336 cm (6,75 m²; 199 × 334 w płytkach), sufit podwieszany GK H2 h = 266 cm (pustka 14 cm)'),
        ('Drzwi kabiny Radaway 3-cz.', 'Stała W 30 cm odsuwa skrzydło wahadłowe 74 cm od ściany W → +20 cm luzu od ręczników, +22 cm od WC, 0 kolizji!'),
        ('Strefa WC (BEZ stojaka!)', 'Ścienny uchwyt papieru z półeczką na tel. (stal szczotk.) na zabudowie Geberitu (h+72) 8 cm od ukrytego GN-WC + podwieszana szczotka WC'),
        ('Odstęp blat ↔ drzwi/okno', '17,5 cm po obu stronach; blendy 40 mm + ręczniki do rąk nad blatem (+122 cm) → 0 kolizji z szufladami'),
        ('Ogrzewanie i Smart Home', 'WYŁĄCZNIE podłogówka CO02.05 (5,75 m², 430 W); KL5+KL5-ROL (bez PN1), RH05 auto-BOOST, audio AU03 z tel.'),
    ]
    y_t2 = r.tabela(
        316, y_t - 6,
        [('Kryterium ergonomii', 52), ('Wartość zweryfikowana (W5)', 216)],
        tab_erg, h=1.72, pad=0.68, tytul='ANALIZA ERGONOMII I KOMUNIKACJI (SCENARIUSZ 2 OSÓB)',
    )

    uw = (
        'KLUCZOWE WYTYCZNE WYKONAWCZE (W5):\n'
        '• Kabina Radaway 3-elementowa (30+74+75 cm): stała tafla W 30 cm całkowicie eliminuje kolizję drzwi z ręcznikami na ścianie W; zawiasy wahadłowe 180° pozwalają też na otwieranie do wewnątrz.\n'
        '• Zabudowa WC = czysty monolit bez stojaka na podłodze (szafka dębowa od +121,5 do +264,5 bez otwartej półki); ścienny uchwyt papieru z półeczką na tel. na Gebericie (h+72) + ukryte GN-WC na boku N (h+76) + podwieszana szczotka WC.\n'
        '• Wnęka LED sufitu GK nad prysznicem TYLKO wzdłuż ściany południowej SW14 (179 cm od ściany do ściany, symetrycznie do niszy nad lustrem i idealnie nad wnęką kosmetyczną SW14!).\n'
        '• Ogrzewanie WYŁĄCZNIE podłogowe CO02.05 (5,75 m², 430 W) — brak CO ściennego; ZERO gniazd w szafce pod umywalką i na płytce ryflowanej.'
    )
    r.pakapit(uw, 316, y_t2 - 5, 268, 1.72)

    r.pt('NAKŁADKA KOORDYNACYJNA INSTALACJI (W5):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawy wpuszczane w sufit GK H2 (+2,66 m): Ł1a, Ł1b, Ł1c (IP44), Ł6 (IP65 24V SELV)', 22, 49),
        ('O-LED', 'LED: Ł2d (pod szafką) + Ł2g (sufit GK nad szafką), Ł3 (noc), Ł6-LED (nisza sufitu GK + wnęka SW14 — tylko S)', 22, 42),
        ('E-GNIAZDO', 'Gniazda IP44 (0 pod umyw.!): GN50a/b (2×2 pod lustrem), GN89a/b (2×1 w lustrze), GN-WC (bok N przy WC), GN90', 22, 35),
        ('E-STEROWANIE', 'KL5 (4-klaw.) + KL5-ROL (roleta O3), TS05, RH05 (BOOST Q600), MW3, AU03 (IP65), ZA02, W-1.05', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.62)

    out_path = OUT_DXF / 'F-1.05_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: F-1.05_02_Rozwiniecia (W2 — sufit GK +2,66!)
def build_rozwiniecia_105():
    sc = 20
    r = Rys(
        'A2', 'F-1.05-02',
        '1.05 Łazienka rodziców — Rozwinięcia 4 ścian A/B/C/D, monolit WC, blendy 40 mm i LED SW14 (W5)',
        'Skala 1:20 • monolityczna zabudowa WC + papier z półką + GN-WC bok N • LED sufitu GK TYLKO na ścianie S • Radaway 3-cz. • BEZ CO ściennego',
        'Architektura wnętrz — rozwinięcia ścian', '1:20', m,
        stadium='BRAMKA 1 — ROZWINIĘCIA ŚCIAN W5',
    )
    r.rzutnia(18, 63, 560, 329, (3200, 3370), sc)
    r.podzialka(24, 24, sc, 2)

    def _ramka_sciany(ox, oz, w, tytul):
        # Tło ściany do stropu +2800 + strefa sufitu podwieszanego GK H2 (+2660..+2800)
        r.wypelnij(box(ox, oz, ox + w, oz + D.H), (250, 248, 244), w='W-WYPELNIENIE')
        r.wypelnij(box(ox, oz + D.H, ox + w, oz + D.H_STROP), (236, 234, 230), w='W-WYPELNIENIE')
        for gz in D.PLYTKI['sciana_z_fugi']:
            if gz < D.H:
                r.linia((ox, oz + gz), (ox + w, oz + gz), 'A-POSADZKA', lineweight=9)
        gx = ox + 1200
        while gx < ox + w - 50:
            r.linia((gx, oz), (gx, oz + D.H), 'A-POSADZKA', lineweight=9)
            gx += 1200
        r.linia((ox - 180, oz), (ox + w + 180, oz), 'A-SCIANA-PRZEKROJ', lineweight=40)
        r.linia((ox, oz + D.H), (ox + w, oz + D.H), 'A-SCIANA-PRZEKROJ', lineweight=25)
        r.wielokat(box(ox, oz, ox + w, oz + D.H_STROP), 'A-SCIANA-PRZEKROJ', lineweight=35)
        _draw_rzedna(r, ox - 120, oz, 0.0, sc, side=-1)
        _draw_rzedna(r, ox - 120, oz + D.H, 2.66, sc, side=-1)
        r.tekst(tytul, (ox + w / 2, oz + D.H_STROP + 85), 1.9, sc, 'BC', 'X-OPISY', gr=True, tlo=True)

    # ---- WIDOK A: ŚCIANA N (Corian 196, gładkie lustra BEZ LED na szkle, LED Ł2d pod + Ł2g sufit, ukryte gniazda!) ----
    oxA, ozA = 0, 3620
    wA = D.XE_G - D.XW_G
    _ramka_sciany(oxA, ozA, wA, 'WIDOK A — ŚCIANA N SW12 (CORIAN 196 ZATW., LED POD SZAFKĄ I W SUFICIE GK, GNIAZDA UKRYTE)')
    for rx in range(60, wA, 55):
        r.linia((oxA + rx, ozA + 850), (oxA + rx, ozA + D.H_STROP), 'A-PODKLAD', lineweight=5)
    # Nisza sufitu GK nad szafką lustrzaną (+2660..+2780) + LED Ł2g
    r.wypelnij(box(oxA, ozA + D.H, oxA + wA, ozA + D.H_STROP), (255, 250, 238), w='W-WYPELNIENIE')
    r.linia((oxA + 25, ozA + D.H + 20), (oxA + wA - 25, ozA + D.H + 20), 'O-LED', lineweight=35)
    r.tekst('LED Ł2g w niszy sufitu GK (+2,66 m)', (oxA + wA / 2, ozA + D.H + 65), 1.15, sc, 'MC', 'O-LED', gr=True, tlo=True)
    # Zabudowa dolna 2×2 szuflady z blendami bocznymi 40 mm + Corian 26 mm + LED Ł3 (ZERO gniazd w szafce dolnej!)
    u0, u1 = D.UMYWALKA['x0'] - D.XW_G, D.UMYWALKA['x1'] - D.XW_G
    um = (u0 + u1) / 2.0
    r.wypelnij(box(oxA, ozA + 250, oxA + wA, ozA + 824), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, ozA + 250, oxA + wA, ozA + 824), 'W-ZABUDOWA', lineweight=25)
    # Blendy boczne 40 mm po obu stronach szuflad
    r.linia((oxA + u0, ozA + 250), (oxA + u0, ozA + 824), 'W-FRONTY', lineweight=22)
    r.linia((oxA + u1, ozA + 250), (oxA + u1, ozA + 824), 'W-FRONTY', lineweight=22)
    r.linia((oxA + um, ozA + 250), (oxA + um, ozA + 824), 'W-FRONTY', lineweight=20)
    r.linia((oxA + u0, ozA + 537), (oxA + u1, ozA + 537), 'W-FRONTY', lineweight=20)
    r.wypelnij(box(oxA, ozA + 824, oxA + wA, ozA + 850), (252, 252, 250), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, ozA + 824, oxA + wA, ozA + 850), 'W-MEBLE', lineweight=25)
    r.linia((oxA + 40, ozA + 240), (oxA + wA - 40, ozA + 240), 'O-LED', lineweight=35)
    r.tekst('LED Ł3 (h+25) • Blendy boczne 40 mm • ZERO gniazd w szafce dolnej', (oxA + wA / 2, ozA + 150), 1.15, sc, 'MC', 'O-LED', gr=True, tlo=True)
    for ax in D.UMYWALKA['osie_x']:
        lx = oxA + (ax - D.XW_G)
        r.wielokat(box(lx - 20, ozA + 850, lx + 20, ozA + 1020), 'W-MEBLE', lineweight=20)
        r.linia((lx, ozA + 200), (lx, ozA + 2300), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    # Szafka lustrzana 196×105 — CZYSTE LUSTRA BEZ LED NA SZKLE! + LED Ł2d pod spodem + GN50a/b od spodu + GN89a/b w środku!
    lu0, lu1 = D.UMYWALKA['lustro']['x0'] - D.XW_G, D.UMYWALKA['lustro']['x1'] - D.XW_G
    r.wypelnij(box(oxA + lu0, ozA + 1150, oxA + lu1, ozA + 2200), (235, 244, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + lu0, ozA + 1150, oxA + lu1, ozA + 2200), 'W-ZABUDOWA', lineweight=25)
    for k in (1, 2):
        sx = oxA + lu0 + k * (lu1 - lu0) / 3.0
        r.linia((sx, ozA + 1150), (sx, ozA + 2200), 'W-FRONTY', lineweight=13)
    r.linia((oxA + lu0 + 25, ozA + 1142), (oxA + lu1 - 25, ozA + 1142), 'O-LED', lineweight=35)
    _mtekst(r, 'Szafka lustrzana 196×105 (3 gładkie lustra — BEZ LED na szkle!)\nPo otwarciu drzwi: GN89a (1×L) + GN89b (1×P) + mata W1', (oxA + wA / 2, ozA + 1700), 1.2, sc, 'MC', 'W-ZABUDOWA', gr=True, tlo=True)
    r.tekst('Od spodu: LED Ł2d + ukryte GN50a (2×L) i GN50b (2×P)', (oxA + wA / 2, ozA + 1065), 1.08, sc, 'TC', 'E-GNIAZDO', gr=True, tlo=True)
    _sym_gniazdo(r, oxA + (D.PUNKTY_EL['GN89a']['x'] - D.XW_G), ozA + 1350, sc, angle_deg=90)
    _sym_gniazdo(r, oxA + (D.PUNKTY_EL['GN89b']['x'] - D.XW_G), ozA + 1350, sc, angle_deg=90)
    _sym_gniazdo(r, oxA + (D.PUNKTY_EL['GN50a']['x'] - D.XW_G), ozA + 1150, sc, angle_deg=270)
    _sym_gniazdo(r, oxA + (D.PUNKTY_EL['GN50b']['x'] - D.XW_G), ozA + 1150, sc, angle_deg=270)
    r.wymiary([ozA, ozA + 250, ozA + 850, ozA + 1150, ozA + 2200, ozA + D.H], oxA + wA + 160, sc, 'y', oxA + wA, 'mm', strona=-1)
    r.wymiary([oxA, oxA + (16170 - D.XW_G), oxA + (17070 - D.XW_G), oxA + wA], ozA - 180, sc, 'x', ozA, 'mm', strona=-1)

    # ---- WIDOK B: ŚCIANA E (Okno O3, WC Geberit gładki, szafka do +2,65, Radaway DWJ h=2,00, pływający sufit!) ----
    oxB, ozB = 2850, 3620
    wB = D.YN_G - D.YS_G

    def y_to_uB(y):
        return oxB + (D.YN_G - y)

    _ramka_sciany(oxB, ozB, wB, 'WIDOK B — ŚCIANA E SZ (OKNO O3, WC GEBERIT GŁADKI, SZAFKA DO GK +2,66, PRYSZNIC STAL SZCZOTK.)')
    r.wypelnij(box(oxB, ozB + 250, oxB + 520, ozB + 850), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(oxB, ozB + 250, oxB + 520, ozB + 850), 'W-ZABUDOWA', lineweight=25)
    ok0, ok1 = y_to_uB(D.OKNO['y1']), y_to_uB(D.OKNO['y0'])
    r.wypelnij(box(ok0, ozB, ok1, ozB + 1600), (235, 242, 245), w='W-WYPELNIENIE')
    r.wypelnij(box(ok0, ozB + 1600, ok1, ozB + 2300), (218, 238, 250), w='W-WYPELNIENIE')
    r.wielokat(box(ok0, ozB, ok1, ozB + 2300), 'A-STOLARKA', lineweight=30)
    r.linia((ok0, ozB + 1600), (ok1, ozB + 1600), 'A-STOLARKA', lineweight=25)
    _mtekst(r, 'SZKŁO MLECZNE\n0..+160 cm', ((ok0 + ok1) / 2, ozB + 820), 1.3, sc, 'MC', 'A-STOLARKA', gr=True)
    r.tekst('roleta KL5-ROL', ((ok0 + ok1) / 2, ozB + 1950), 1.15, sc, 'MC', 'A-STOLARKA')
    wc0, wc1 = y_to_uB(D.ZAB_E['y1']), y_to_uB(D.ZAB_E['y_split'])
    # Zlicowana MONOLITYCZNA szafka dębowa od razu nad Geberitem (+121,5..+264,5 — BEZ otwartej półki i BEZ gniazdka na froncie!)
    r.wypelnij(box(wc0, ozB + D.ZAB_E['z_szafka0'], wc1, ozB + D.ZAB_E['z_szafka1']), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(wc0, ozB + D.ZAB_E['z_szafka0'], wc1, ozB + D.ZAB_E['z_szafka1']), 'W-ZABUDOWA', lineweight=25)
    r.linia(((wc0 + wc1) / 2, ozB + D.ZAB_E['z_szafka0']), ((wc0 + wc1) / 2, ozB + D.ZAB_E['z_szafka1']), 'W-FRONTY', lineweight=15)
    _mtekst(r, 'Monolityczna szafka\ndębowa do GK\n(+121,5..+264,5)', ((wc0 + wc1) / 2, ozB + 1930), 1.2, sc, 'MC', 'W-ZABUDOWA', gr=True)
    r.linia((wc0, ozB + 1200), (wc1, ozB + 1200), 'W-MEBLE', lineweight=30)
    wy_os = y_to_uB(D.WC['y_os'])
    r.wielokat(box(wy_os - 123, ozB + 968, wy_os + 123, ozB + 1132), 'W-MEBLE', lineweight=18)
    # Ścienny uchwyt papieru z półeczką na telefon (na zabudowie Geberitu po lewej, h+72) + podwieszana szczotka + opis bok N GN-WC!
    up = y_to_uB(D.WC['papier']['y'])
    r.wielokat(box(up - 72, ozB + 712, up + 72, ozB + 726), 'W-MEBLE', lineweight=20)
    r.wielokat(box(up - 49, ozB + 585, up + 49, ozB + 680), 'W-MEBLE', lineweight=15)
    _mtekst(r, '← GN-WC bok N (+76)\nPapier + półka tel. (+72)', (wc0 + 18, ozB + 810), 0.88, sc, 'ML', 'E-GNIAZDO', gr=True, tlo=True)
    r.wypelnij(box(wy_os - 180, ozB + 135, wy_os + 180, ozB + 415), (255, 255, 255), w='W-WYPELNIENIE')
    r.wielokat(box(wy_os - 180, ozB + 135, wy_os + 180, ozB + 415), 'W-MEBLE', lineweight=25)
    r.tekst('Geberit', (wy_os, ozB + 275), 1.25, sc, 'MC', 'W-MEBLE', gr=True)
    usz = y_to_uB(D.WC['szczotka']['y'])
    r.wielokat(box(usz - 44, ozB + 135, usz + 44, ozB + 315), 'W-MEBLE', lineweight=15)
    r.m.add_circle((y_to_uB(D.WC['bidetta']['y']), ozB + 680), 28, dxfattribs={'layer': 'S-WOD-ZW', 'lineweight': 20})
    r.tekst('BD1', (y_to_uB(D.WC['bidetta']['y']), ozB + 760), 1.1, sc, 'BC', 'S-WOD-ZW', gr=True)
    # Szkło kabiny Radaway (h = 2000) — brak bocznej szczeliny LED na ścianie E (nisza LED TYLKO na ścianie S!)
    r.linia((wc1, ozB), (wc1, ozB + 2000), 'A-STOLARKA', lineweight=35)
    u_bat = y_to_uB(D.KABINA['bateria']['y'])
    r.wielokat(box(u_bat - 78, ozB + 1072, u_bat + 78, ozB + 1228), 'S-WOD-ZW', lineweight=22)
    r.tekst('iBox +115', (u_bat, ozB + 990), 1.2, sc, 'TC', 'S-WOD-ZW', gr=True)
    u_sl = y_to_uB(D.KABINA['sluchawka']['y'])
    r.linia((u_sl, ozB + 950), (u_sl, ozB + 1620), 'W-MEBLE', lineweight=22)
    r.wielokat(box(u_bat - 150, ozB + 2145, u_bat + 150, ozB + 2180), 'S-WOD-ZW', lineweight=25)
    r.tekst('Raindance Ø300 stal szczotk.', (u_bat, ozB + 2250), 1.15, sc, 'BC', 'S-WOD-ZW', gr=True)
    r.wymiary([ozB, ozB + 415, ozB + 1200, ozB + 1600, ozB + 2000, ozB + 2300, ozB + D.H], oxB + wB + 160, sc, 'y', oxB + wB, 'mm', strona=-1)
    r.wymiary([oxB, ok0, ok1, wc1, oxB + wB], ozB - 180, sc, 'x', ozB, 'mm', strona=-1)

    # ---- WIDOK C: ŚCIANA S SW14 (WNĘKA OD ŚCIANY DO ŚCIANY 179×32 cm + PŁYWAJĄCY SUFIT LED GK!) ----
    oxC, ozC = 0, 390
    wC = D.XE_G - D.XW_G
    _ramka_sciany(oxC, ozC, wC, 'WIDOK C — ŚCIANA S SW14 (WNĘKA 179×32 OD ŚCIANY DO ŚCIANY + NISZA LED SUFITU GK TYLKO S)')
    r.wypelnij(box(oxC, ozC, oxC + 200, ozC + D.H_STROP), (226, 224, 220), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, ozC, oxC + 200, ozC + D.H_STROP), 'A-SCIANA-PRZEKROJ', lineweight=25)
    r.tekst('Przedśc. E', (oxC + 100, ozC + 1400), 1.15, sc, 'MC', 'X-OPISY', rot=90)
    # Wnęka OD ŚCIANY DO ŚCIANY (x: oxC+200 .. oxC+wC = pełne 1790 mm!)
    wn = D.KABINA['wneka']
    wn0, wn1 = oxC + 200, oxC + wC
    r.wypelnij(box(wn0, ozC + wn['z0'], wn1, ozC + wn['z1']), (218, 208, 195), w='W-WYPELNIENIE')
    r.wielokat(box(wn0, ozC + wn['z0'], wn1, ozC + wn['z1']), 'A-SCIANA-PRZEKROJ', lineweight=30)
    r.wielokat(box(wn0, ozC + wn['z1'], wn1, ozC + wn['z1'] + 90), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    r.tekst('Nadproże SW14 (SSO) na całą szer. + wedi 20 mm od 1.06', ((wn0 + wn1) / 2, ozC + wn['z1'] + 135), 1.1, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    r.linia((wn0 + 10, ozC + wn['z1'] - 12), (wn1 - 10, ozC + wn['z1'] - 12), 'O-LED', lineweight=40)
    _mtekst(r, 'WNĘKA OD ŚCIANY DO ŚCIANY 179×32×11 cm\nCiągły LED IP67 24V SELV 2700K', ((wn0 + wn1) / 2, ozC + (wn['z0'] + wn['z1']) / 2 - 15), 1.28, sc, 'MC', 'O-LED', gr=True)
    # Nisza sufitu GK H2 TYLKO na ścianie S (SW14, od garderoby 1.06 — 179 cm idealnie nad wnęką kosmetyczną!)
    r.wypelnij(box(wn0, ozC + D.H, wn1, ozC + D.H_STROP), (255, 250, 238), w='W-WYPELNIENIE')
    r.linia((wn0 + 10, ozC + D.H + 20), (wn1 - 10, ozC + D.H + 20), 'O-LED', lineweight=45)
    r.tekst('Nisza LED sufitu GK (+2,66 m) TYLKO na ścianie S (SW14)', ((wn0 + wn1) / 2, ozC + D.H - 95), 1.12, sc, 'TC', 'O-LED', gr=True, tlo=True)
    dx_c = oxC + (D.XE_G - D.KABINA['deszczownica']['x'])
    r.linia((oxC + 200, ozC + 2205), (dx_c, ozC + 2205), 'W-MEBLE', lineweight=22)
    r.wielokat(box(dx_c - 150, ozC + 2145, dx_c + 150, ozC + 2165), 'W-MEBLE', lineweight=22)
    r.wymiary([ozC, ozC + wn['z0'], ozC + wn['z1'], ozC + 2000, ozC + D.H], oxC + wC + 160, sc, 'y', oxC + wC, 'mm', strona=-1)
    r.wymiary([oxC, oxC + 200, oxC + wC], ozC - 180, sc, 'x', ozC, 'mm', strona=-1)

    # ---- WIDOK D: ŚCIANA W (4 WIESZAKI L05 + KL5/KL5-ROL — BRAK CO ŚCIENNEGO, PEŁNA SWOBODA WIERCENIA!) ----
    oxD, ozD = 2850, 390
    wD = D.YN_G - D.YS_G

    def y_to_uD(y):
        return oxD + (y - D.YS_G)

    _ramka_sciany(oxD, ozD, wD, 'WIDOK D — ŚCIANA W SW13/SW15 (4 WIESZAKI L05, KL5+KL5-ROL, BRAK CO ŚCIENNEGO!)')
    _mtekst(r, 'BRAK OGRZEWANIA ŚCIENNEGO\n(wyłącznie podłogówka CO02.05)\nPełna swoboda wiercenia i montażu!', (y_to_uD(-10430), ozD + 1150), 1.25, sc, 'MC', 'K-STREFA', gr=True, tlo=True)
    wi = D.WIESZAKI
    r.wypelnij(box(y_to_uD(wi['y0']), ozD + 1650, y_to_uD(wi['y1']), ozD + 1710), (210, 180, 145), w='W-WYPELNIENIE')
    r.wielokat(box(y_to_uD(wi['y0']), ozD + 1650, y_to_uD(wi['y1']), ozD + 1710), 'W-ZABUDOWA', lineweight=22)
    for hy in wi['haczyki_y']:
        r.m.add_circle((y_to_uD(hy), ozD + 1680), 16, dxfattribs={'layer': 'W-ZABUDOWA', 'lineweight': 20})
    r.tekst('L05: 4 haczyki (+168)', (y_to_uD(-9665), ozD + 1790), 1.12, sc, 'BC', 'W-ZABUDOWA', gr=True, tlo=True)
    # Haczyk ręcznika do rąk WYŻEJ nad blatem (+122 cm)
    r.m.add_circle((y_to_uD(-8235), ozD + 1220), 18, dxfattribs={'layer': 'W-ZABUDOWA', 'lineweight': 20})
    r.tekst('Ręcznik +122', (y_to_uD(-8235), ozD + 1140), 0.95, sc, 'TC', 'W-ZABUDOWA', tlo=True)

    ukab = y_to_uD(D.KABINA['y1'])
    r.linia((ukab, ozD), (ukab, ozD + 2000), 'A-STOLARKA', lineweight=35)
    ud0, ud1 = y_to_uD(D.DRZWI['y0']), y_to_uD(D.DRZWI['y1'])
    r.wypelnij(box(ud0, ozD, ud1, ozD + 2080), (242, 238, 232), w='W-WYPELNIENIE')
    r.wielokat(box(ud0, ozD, ud1, ozD + 2080), 'A-STOLARKA', lineweight=30)
    r.tekst('D-1.05 80×205', ((ud0 + ud1) / 2, ozD + 1080), 1.45, sc, 'MC', 'A-STOLARKA', gr=True)
    # 2-krotna ramka KL5 + KL5-ROL (BEZ tabletu PN1!) + TS05 po prawej od drzwi
    ukl = y_to_uD(D.PUNKTY_EL['KL5']['y'])
    _sym_lacznik(r, ukl, ozD + 1100, sc, klaw=4, angle_deg=90)
    _sym_lacznik(r, ukl, ozD + 1190, sc, klaw=2, angle_deg=90)
    _mtekst(r, 'KL5 + KL5-ROL\n(+110/+117)', (ukl, ozD + 890), 1.05, sc, 'TC', 'E-STEROWANIE', gr=True, tlo=True)
    uts = y_to_uD(D.PUNKTY_EL['TS05']['y'])
    _sym_czujnik(r, uts, ozD + 1480, sc, code='TS')
    r.tekst('TS05 +148', (uts, ozD + 1600), 1.15, sc, 'BC', 'T-AUTOMATYKA', gr=True, tlo=True)
    r.wypelnij(box(y_to_uD(D.UMYWALKA['y0']), ozD + 250, oxD + wD, ozD + 850), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(y_to_uD(D.UMYWALKA['y0']), ozD + 250, oxD + wD, ozD + 850), 'W-ZABUDOWA', lineweight=25)

    r.wymiary([ozD, ozD + 300, ozD + 1100, ozD + 1550, ozD + 1680, ozD + 2080, ozD + D.H], oxD + wD + 160, sc, 'y', oxD + wD, 'mm', strona=-1)
    r.wymiary([oxD, ukab, y_to_uD(-9480), ud0, ud1, oxD + wD], ozD - 180, sc, 'x', ozD, 'mm', strona=-1)

    out_path = OUT_DXF / 'F-1.05_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3: IE-1.05 Elektryka i Smart Home (W2)
def build_elektryka_105():
    sc = 20
    mi = copy.copy(m)
    mi.pr = {**m.pr, 'projekt': dict(m.pr['projekt'], data='2026-12-28')}      # P-280: RH05 na RPral/IO3
    r = Rys(
        'A2', 'IE-1.05',
        '1.05 Łazienka rodziców — Instalacja elektryczna, oświetlenie GK, strefy IP i Smart Home (W5)',
        'Skala 1:20 • gniazda 2×2 pod + 2×1 w lustrze • ukryte GN-WC na boku N przedścianki • LED sufitu GK tylko ściana S • KL5+KL5-ROL',
        'Instalacje elektryczne i Smart Home', '1:20', mi,
        stadium='BRAMKA 3 — ELEKTRYKA / SMART HOME W5',
    )
    r.rzutnia(22, 68, 286, 330, (16600, -9300), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_105(r, sc, detailed=False)
    _draw_furniture_105(r, sc, detailed=False)

    kb = D.KABINA
    r.wypelnij(box(kb['x0'], kb['y0'], kb['x1'], kb['y1']), (255, 232, 232), w='W-WYPELNIENIE')
    r.wielokat(box(kb['x0'], kb['y0'], kb['x1'], kb['y1']), 'K-KOLIZJA', linetype='KRESKOWA', lineweight=22)
    _mtekst(r, 'STREFA 1 (IP65 / 24V SELV)\nRadaway 179×109', (16820, -10560), 1.25, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True)
    r.wypelnij(box(kb['x_drzwi0'], kb['y1'], kb['x_drzwi1'], kb['y1'] + 600), (255, 246, 224), w='W-WYPELNIENIE')
    r.wielokat(box(kb['x_drzwi0'], kb['y1'], kb['x_drzwi1'], kb['y1'] + 600), 'O-LED', linetype='KRESKOWA', lineweight=18)
    r.tekst('STREFA 2 (IP44, 60 cm przed drzwiami)', (16295, -9620), 1.0, sc, 'MC', 'O-LED', gr=True, tlo=True)

    _draw_el_overlay_105(r, sc, mode='elektryka')

    W = r.wymiary
    W([D.XW_G, 15820, 16170, 16550, 17070, 17420, D.XE_G], -7180, sc, 'x', -7369, 'mm', strona=1)
    W([D.YS_G, -10430, -9884, -9370, -9150, -8760, -8235, -8100, D.YN_G], 15120, sc, 'y', 15480, 'mm', strona=1)

    order = [
        'Ł1a', 'Ł1b', 'Ł1c', 'Ł6', 'Ł2d', 'Ł2g', 'Ł3', 'Ł6-LED',
        'KL5', 'KL5-ROL', 'TS05', 'RH05', 'MW3', 'AU03',
        'GN50a', 'GN50b', 'GN89a', 'GN89b', 'GN-WC', 'GN90', 'W1', 'KT05', 'ZA02',
    ]
    rows = []
    for pid in order:
        p = D.PUNKTY_EL[pid]
        ht = 'sufit GK' if p['z'] >= D.H - 10 else f"+{p['z']}"
        rows.append((pid, ht, p['obw'], p['kan'], p['opis']))
    y_t = r.tabela(
        316, 396,
        [('ID', 16), ('h [mm]', 15), ('Obwód / zas.', 24), ('Kanał / moduł', 33), ('Funkcja, stopień ochrony IP i lokalizacja (W5)', 180)],
        rows, h=1.48, pad=0.42, tytul='ZESTAWIENIE OBWODÓW, KANAŁÓW BONEIO I PUNKTÓW — 1.05 ŁAZIENKA RODZICÓW (W5)',
    )
    uw = (
        'WYTYCZNE WYKONAWCZE ELEKTRYKI I SMART HOME (W5):\n'
        '1. Gniazda umywalkowe (strefa 3, IP44, RCD 30 mA): ZERO w szafce pod umywalką i ZERO na płytce ryflowanej! Od spodu szafki lustrzanej po 2×2P+Z (GN50a/b) + wewnątrz po otwarciu drzwi po 1×2P+Z (GN89a/b).\n'
        '2. Dyskretne gniazdo przy WC GN-WC (2P+Z + USB-C IP44 z klapką): schowane NA PÓŁNOCNYM BOKU przedścianki (y=-9169, h=+76 cm — niewidoczne z frontu Geberitu!), 8 cm za rogiem od półeczki tel. w uchwycie papieru na Gebericie (h+72).\n'
        '3. Oświetlenie LED w suficie GK nad prysznicem TYLKO wzdłuż ściany S (SW14, 179 cm) zgrane w pionie z wnęką kosmetyczną SW14; sterowanie bez tabletu PN1 (KL5 + KL5-ROL, lokalnie na BoneIO).\n'
        '4. Czujnik wilgoci RH05 przy W-1.05: RS-485 do RPral/IO3 (C038), Home Assistant włącza Wietrzenie rekuperatora (P-280); głośnik IP65 AU03 w suficie GK z backboxem (AirPlay 2 / Spotify Connect z telefonu).'
    )
    r.pakapit(uw, 316, y_t - 4, 268, 1.58)

    r.pt('LEGENDA STREF IP I WARSTW ELEKTRYCZNYCH (W5):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('K-KOLIZJA', 'Strefa 1 (kabina Radaway 179×109): wyłącznie 24 V SELV, IP65/IP67 (Ł6, Ł6-LED, AU03 IP65)', 22, 49),
        ('O-LED', 'LED: Ł2d (pod szafką) + Ł2g (sufit GK), Ł3 (noc), Ł6-LED (nisza sufitu GK + wnęka SW14 — tylko ściana S)', 22, 42),
        ('E-GNIAZDO', 'Gniazda IP44 (0 pod umyw.!): GN50a/b (2×2 pod lustrem), GN89a/b (2×1 w lustrze), GN-WC (bok N), GN90', 22, 35),
        ('E-STEROWANIE', 'KL5 + KL5-ROL (ramka 2×, bez PN1), TS05, RH05 (wilgoć → Wietrzenie), MW3, KT05, ZA02', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.62)

    out_path = OUT_DXF / 'IE-1.05_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 4: IS-1.05 Sanitarne, CO i Wentylacja (W2)
def build_sanitarne_105():
    sc = 20
    r = Rys(
        'A2', 'IS-1.05',
        '1.05 Łazienka rodziców — Instalacje sanitarne, ślimak podłogowy CO02.05 (BEZ CO ściennego) i W-1.05 (W5)',
        'Skala 1:20 • WYŁĄCZNIE podłogówka ślimak CO02.05 (5,75 m², T=100, 430 W) • BEZ pętli ściennej • ZW/CWU/CYR/KA • W-1.05 + RH05',
        'Instalacje sanitarne, CO i wentylacja', '1:20', m,
        stadium='BRAMKA 3 — SANITARNE / CO / WENTYLACJA W5',
    )
    r.rzutnia(22, 68, 286, 330, (16600, -9300), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_105(r, sc, detailed=False)
    _draw_furniture_105(r, sc, detailed=False)

    # 1. Ślimak podłogówki CO02.05 (T=100 mm, PEX 16×2) na PEŁNEJ POSADZCE (w tym pod podwieszaną szafką i w kabinie!)
    x0c, y0c, x1c, y1c = D.CO_PODLOGOWE['strefa_rect']
    zas, powr = _bifilar_rect(x0c, y0c, x1c, y1c, 100)
    dob_z = _fillet_poly([(15200, -8580), (15640, -8580), (15640, y1c), (x1c, y1c)] + zas, radius=45.0)
    dob_p = _fillet_poly(powr + [(x1c, y1c - 100), (15690, y1c - 100), (15690, -8680), (15200, -8680)], radius=45.0)
    r.lam(dob_z, 'S-CO-ZAS', zam=False, lineweight=22)
    r.lam(dob_p, 'S-CO-POW', zam=False, lineweight=18)
    _mtekst(r, 'CO02.05 ŚLIMAK T=100 mm (CAŁA POSADZKA)\n5,75 m², L≈64 m, Q≈430 W (>300 W zapotrz.)\nBRAK OGRZEWANIA ŚCIENNEGO!', (16450, -8480), 1.18, sc, 'MC', 'S-CO-ZAS', gr=True, tlo=True)
    tp = D.PUNKTY_EL['TP02']
    r.linia((D.XW_G, -8235), (D.XW_G, -9450), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.linia((D.XW_G, -9450), (tp['x'], tp['y']), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.m.add_circle((tp['x'], tp['y']), 32, dxfattribs={'layer': 'T-AUTOMATYKA', 'lineweight': 20})
    r.tekst('TP02 (NTC)', (tp['x'] + 65, tp['y']), 1.15, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    # 3. Trasy WOD-KAN: ZW, CWU/CYR, KA
    r.lam([(15200, -8420), (15680, -8420), (15680, -7680), (16170, -7680), (17070, -7680), (17520, -7680), (17520, -10430)], 'S-WOD-ZW', zam=False, lineweight=28)
    r.lam([(15200, -8480), (15730, -8480), (15730, -7730), (16170, -7730), (17070, -7730), (17470, -7730), (17470, -10430)], 'S-WOD-CW', zam=False, lineweight=24)
    r.linia((17520, -9525), (17415, -9525), 'S-WOD-ZW', lineweight=22)
    r.linia((17520, -9760), (17415, -9760), 'S-WOD-ZW', lineweight=20)
    r.linia((17470, -9760), (17415, -9760), 'S-WOD-CW', lineweight=20)
    r.tekst('ZW20/CWU20/CYR16', (16620, -7790), 1.1, sc, 'TC', 'S-WOD-ZW', gr=True, tlo=True)

    r.lam([(16170, -7650), (17550, -7650), (17550, -9525)], 'S-KAN', zam=False, lineweight=30)
    r.lam([(17320, -10430), (17550, -10430), (17550, -9525)], 'S-KAN', zam=False, lineweight=35)
    r.lam([(17550, -9525), (16650, -9525), (15200, -9525)], 'S-KAN', zam=False, lineweight=45)
    r.tekst('KA DN110 i=2% → Kolektor K2', (16380, -9590), 1.2, sc, 'TC', 'S-KAN', gr=True, tlo=True)
    r.tekst('KA DN40 i=2,5%', (16620, -7610), 1.05, sc, 'BC', 'S-KAN', tlo=True)
    r.tekst('DN50 Viega', (17160, -10560), 1.1, sc, 'MC', 'S-KAN', gr=True, tlo=True)

    # 4. Wentylacja W-1.05 + szybki czujnik wilgoci RH05 (w pustce sufitu podwieszanego GK 14 cm!)
    wx, wy = D.WENT['x'], D.WENT['y']
    _sym_wywiew(r, wx, wy, sc)
    r.lam([(wx, wy + 55), (15200, wy + 55)], 'S-WENT-KANAL', zam=False, lineweight=28)
    r.lam([(wx, wy - 55), (15200, wy - 55)], 'S-WENT-KANAL', zam=False, lineweight=28)
    _mtekst(r, 'W-1.05: 60 m³/h (BOOST 100)\n+ czujnik RH05 w pustce GK', (wx + 120, wy + 130), 1.15, sc, 'BL', 'S-WENTYLACJA', gr=True, tlo=True)
    r.tekst('← dopływ: podcięcie drzwi 10 mm (80 cm²)', (15460, -8850), 1.15, sc, 'MC', 'S-WENTYLACJA', tlo=True, rot=90)

    W = r.wymiary
    W([D.XW_G, 16170, 17070, 17320, D.ZAB_E['x_lico'], D.XE_G], -7180, sc, 'x', -7369, 'mm', strona=1)
    W([D.YS_G, -10430, -9760, -9525, D.YN_G], 15120, sc, 'y', 15480, 'mm', strona=1)

    tab_is = [
        ('CO02.05 podłogówka', 'WYŁĄCZNIE ogrzewanie podłogowe (ślimak ciągły PEX 16×2, T=100 mm, pow. 5,75 m², dł. ≈64 m, Q≈430 W — obejmuje całą posadzkę w tym pod podwieszaną szafką +25 cm i w kabinie do odpływu Viega). Pokrywa z zapasem obliczeniowe zapotrzebowanie 1.05 (~300 W przy -22°C).'),
        ('Brak CO ściennego', 'Usunięto pętlę ścienną CO02.06 z PW IS/CO-01 (decyzja inwestora W3 2026-12-19) — pełna swoboda wiercenia na ścianie W i 1 wolny obwód rezerwy na rozdzielaczu CO02 w pralni 1.03!'),
        ('U1A / U1B Corian ZATW.', 'Osie x=16170 i x=17070 (rozstaw 90 cm), podejścia h+55 cm: ZW 16×2, CWU 16×2 + cyrkulacja, odpływ DN40 z syfonem płaskim (wycięcie U w górnych szufladach). Baterie Hansgrohe Talis E 110 stal szczotk.'),
        ('WC1 Geberit + BD1', 'Stelaż Geberit Duofix Sigma 112 w przedściance E (gł. 20 cm — ZERO kucia SZ!), miska Geberit Acanto gładka, DN110 i=2% → K2. Bidetta Hansgrohe BD1 (stal szczotk., y=-9760, h+68).'),
        ('N1 Radaway + Viega', 'Hansgrohe iBox 2 + Raindance S 300 (stal szczotk.) w przedściance E. Odpływ liniowy Viega Advantix Vario 800 (x=17320, DN50, spadek 1,5% w kier. E). Hydroizolacja folia w płynie + taśmy narożne.'),
        ('W-1.05 + RH05 (BOOST)', 'Anemostat Ø125 (x=16150, y=-9480) w suficie podwieszanym GK (+2,66 m), Q=60 m³/h (BOOST 100 m³/h automatycznie z czujnika wilgoci RH05!), 2×51×132 w pustce sufitu GK → Zehnder Q600.'),
    ]
    r.tabela(
        316, 396,
        [('Instalacja / punkt', 38), ('Rozwiązanie wykonawcze, trasy i wymagane uzgodnienia (W5)', 230)],
        tab_is, h=1.75, pad=0.70, tytul='ZESTAWIENIE INSTALACJI SANITARNYCH, CO I WENTYLACJI — 1.05 ŁAZIENKA RODZICÓW (W5)',
    )

    r.pt('LEGENDA INSTALACJI SANITARNYCH, CO I WENTYLACJI (W5):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('S-CO-ZAS', 'Ogrzewanie podłogowe CO02.05 — ślimak T=100 na całej posadzce 5,75 m² (zasilanie / powrót S-CO-POW)', 22, 49),
        ('S-WOD-ZW', 'Instalacja wodna ZW / CWU (S-WOD-CW) + cyrkulacja w przedściance E i ścianie N', 22, 42),
        ('S-KAN', 'Kanalizacja DN40/50/110 (i=2%) → Kolektor K2 + odpływ liniowy Viega 800 (DN50)', 22, 35),
        ('S-WENTYLACJA', 'Wywiew W-1.05 60/100 m³/h + szybki czujnik wilgoci RH05 w pustce GK (2×51×132)', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.65)

    out_path = OUT_DXF / 'IS-1.05_Sanitarne_CO_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_105()
    f2 = build_rozwiniecia_105()
    f3 = build_elektryka_105()
    f4 = build_sanitarne_105()
    print(f'CAD LAZIENKA 1.05 W5 OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
