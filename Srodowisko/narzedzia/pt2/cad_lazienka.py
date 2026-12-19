# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Łazienki rodziców 1.05 (Wersja 1).

Wszystkie wymiary i pozycje pochodzą wyłącznie ze wspólnego SSOT: laz_dane.py + model_pt2.py.
Arkusze:
  1. F-1.05_01_Rzut.dxf               (01_funkcja — rzut 1:20, płytki 120×60, ergonomia, nakładka instalacyjna)
  2. F-1.05_02_Rozwiniecia.dxf        (01_funkcja — 4 rozwinięcia A/B/C/D 1:20, wnęka SW14, strefa CO02.06)
  3. IE-1.05_Elektryka_SmartHome.dxf  (03_instalacje — strefy IP 0/1/2/3, punkty, obwody RPral/BoneIO/SATEL)
  4. IS-1.05_Sanitarne_CO_Wentylacja.dxf (03_instalacje — ślimak CO02.05 T=100, CO02.06, ZW/CWU/CYR/KA, W-1.05)
"""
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
    _bifilar_rect,
    _draw_rzedna,
    _draw_view_marker,
    _fillet_poly,
    _sym_czujnik,
    _sym_gniazdo,
    _sym_lacznik,
    _sym_oprawa,
    _sym_wypust24,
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
    """Rysuje mury nośne/działowe, ościeża, tynki, płytki, drzwi D-1.05, okno O3-1.05 i przedściankę E."""
    reg = box(15150, -11350, 18150, -7200)
    for nm, x0, y0, x1, y1, mat, gr_m in D.SCIANY_MUR:
        g = box(x0, y0, x1, y1).intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=(50 if gr_m >= 240 else 35) if detailed else 25)

    # Przedścianka instalacyjna E (17415..17625, -10974..-9169) — Geberit + iBox (bez kucia ściany nośnej SZ!)
    ze = D.ZAB_E
    g_ze = box(ze['x_lico'], D.YS_G, D.XE, ze['y1'])
    r.wypelnij(g_ze, (224, 224, 222) if detailed else (240, 240, 238), w='W-WYPELNIENIE')
    r.wielokat(g_ze, 'A-SCIANA-WYKONCZ', lineweight=25 if detailed else 18)

    # Wnęka kosmetyczna w ścianie działowej SW14 (15920..17120, gł. 110 mm)
    wn = D.KABINA['wneka']
    g_wn = box(wn['x0'], wn['y0'], wn['x1'], D.YS_G)
    r.wypelnij(g_wn, (252, 248, 240), w='W-WYPELNIENIE')
    r.wielokat(g_wn, 'A-NAD', linetype='KRESKOWA', lineweight=18)

    # Obrys gotowych płytek wewnątrz 1.05
    r.wielokat(box(D.XW_G, D.YS_G, D.XE_G, D.YN_G), 'A-SCIANA-WYKONCZ', lineweight=20 if detailed else 13)

    # Drzwi D-1.05 (80×205, otwierane NA ZEWNĄTRZ na korytarz 1.02 — zero kolizji wewnątrz!)
    dr = D.DRZWI
    r.wypelnij(box(dr['x_mur0'], dr['y0'], D.XW_G, dr['y1']), (255, 255, 255), w='W-WYPELNIENIE')
    r.linia((D.XW_G, dr['y0']), (D.XW_G, dr['y1']), 'A-STOLARKA', lineweight=13)
    # Skrzydło otwarte na W + łuk otwierania (zawias N: [15495, -8384])
    zx, zy = dr['zawias']
    sw = dr['skrzydlo_w']
    r.wielokat(box(zx - sw, zy - 44, zx, zy), 'A-STOLARKA', lineweight=25)
    r.lam(_arc_pts(zx, zy, sw, 180, 270, 24), 'A-OTWIERANIE', zam=False, lineweight=15)
    if detailed:
        _mtekst(r, 'D-1.05 80×205\n(na zewn.)', (zx - 610, zy - 440), 1.3, sc, 'MC', 'A-STOLARKA', tlo=True)

    # Okno O3-1.05 (84×230, z=0..2300, mleczne do +1600)
    ok = D.OKNO
    r.wypelnij(box(D.XE_G, ok['y0'], ok['x_mur1'], ok['y1']), (235, 246, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ok['x_mur0'], ok['y0'], ok['x_mur1'], ok['y1']), 'A-STOLARKA', lineweight=25)
    r.linia((ok['x_mur0'] + 80, ok['y0']), (ok['x_mur0'] + 80, ok['y1']), 'A-STOLARKA', lineweight=18)
    r.linia((ok['x_mur0'] + 140, ok['y0']), (ok['x_mur0'] + 140, ok['y1']), 'A-STOLARKA', lineweight=18)
    if detailed:
        _mtekst(r, 'O3-1.05 84×230\n(mleczne +160)', (ok['x_mur1'] + 370, (ok['y0'] + ok['y1']) / 2), 1.25, sc, 'ML', 'A-STOLARKA', tlo=True)

    # Siatka płytek podłogowych 120×60 (P5)
    if detailed:
        for gx in D.PLYTKI['pos_x_fugi']:
            r.linia((gx, D.YS_G), (gx, D.YN_G), 'A-POSADZKA', lineweight=9)
        for gy in D.PLYTKI['pos_y_fugi']:
            xe_l = ze['x_lico'] if gy < ze['y1'] else D.XE_G
            r.linia((D.XW_G, gy), (xe_l, gy), 'A-POSADZKA', lineweight=9)


def _draw_furniture_105(r, sc, detailed=True):
    """Rysuje pełne wyposażenie 1.05: umywalka Corian 196, kabina 181×110, WC + bidetta, wieszaki."""
    # 1. Zabudowa umywalkowa L01 (196×52 cm + blendy 2×15 mm, 2 umywalki Corian)
    u = D.UMYWALKA
    g_u = box(D.XW_G, u['y0'], D.XE_G, u['y1'])
    r.wypelnij(g_u, (246, 241, 232) if detailed else (250, 248, 244), w='W-WYPELNIENIE')
    r.wielokat(g_u, 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 13)
    # 2 zintegrowane misy Corian 520×340 (osie 16170, 17070)
    y_m1 = u['y1'] - 105
    y_m0 = y_m1 - u['misa_d']
    for ax in u['osie_x']:
        g_m = box(ax - u['misa_w'] / 2, y_m0, ax + u['misa_w'] / 2, y_m1)
        r.wypelnij(g_m, (255, 255, 255), w='W-WYPELNIENIE')
        r.wielokat(g_m, 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=18 if detailed else 9)
        r.m.add_circle((ax, (y_m0 + y_m1) / 2 + 15), 22, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 13})
        # Bateria stojąca
        r.m.add_circle((ax, u['y1'] - 56), 20, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 18})
        r.linia((ax, u['y1'] - 56), (ax, y_m1 - 65), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=18)
    # Linia szafki lustrzanej 140 mm (przerywana A-NAD)
    lu = u['lustro']
    r.wielokat(box(lu['x0'], lu['y0'], lu['x1'], lu['y1']), 'A-NAD', linetype='KRESKOWA', lineweight=13)
    if detailed:
        r.tekst('L01 Corian 196×52 (2×2 szufl.)', (16620, u['y0'] - 85), 1.45, sc, 'TC', 'W-ZABUDOWA', gr=True, tlo=True)

    # 2. Kabina prysznicowa przesuwna 181×110 (L02)
    kb = D.KABINA
    ys = kb['y_szklo']
    # Odpływ liniowy Viega 800 + linie koperty spadku 1,5%
    od = kb['odplyw']
    r.wypelnij(box(od['x0'], od['y0'], od['x1'], od['y1']), (210, 214, 218), w='W-WYPELNIENIE')
    r.wielokat(box(od['x0'], od['y0'], od['x1'], od['y1']), 'W-MEBLE' if detailed else 'S-KAN', lineweight=20)
    if detailed:
        for p1, p2 in [
            ((kb['x0'], kb['y0']), (od['x0'], od['y0'])),
            ((kb['x0'], kb['y1']), (od['x0'], od['y1'])),
        ]:
            r.linia(p1, p2, 'A-POSADZKA', linetype='KRESKOWA', lineweight=9)
        r.tekst('i=1,5% →', (16820, -10430), 1.25, sc, 'MC', 'A-POSADZKA', tlo=True)
    # Deszczownica Ø300 (linia przerywana A-NAD)
    des = kb['deszczownica']
    r.m.add_circle((des['x'], des['y']), des['r'], dxfattribs={'layer': 'A-NAD', 'linetype': 'KRESKOWA', 'lineweight': 15})
    r.linia((des['x'], des['y']), (D.ZAB_E['x_lico'], des['y']), 'A-NAD', linetype='KRESKOWA', lineweight=15)
    # Stała tafla szkła E + drzwi przesuwne W + strzałka przesuwu
    r.wielokat(box(kb['x_stala0'], ys - 8, kb['x_stala1'], ys + 8), 'A-STOLARKA', lineweight=30)
    r.wielokat(box(kb['x_drzwi0'], ys + 10, kb['x_drzwi1'], ys + 24), 'A-STOLARKA', lineweight=25)
    r.linia((kb['x_drzwi0'] + 160, ys + 58), (kb['x_drzwi1'] - 60, ys + 58), 'A-OTWIERANIE', lineweight=15)
    r.lam([(kb['x_drzwi1'] - 130, ys + 85), (kb['x_drzwi1'] - 60, ys + 58), (kb['x_drzwi1'] - 130, ys + 31)], 'A-OTWIERANIE', zam=False, lineweight=15)
    if detailed:
        _mtekst(r, 'L02 KABINA ZAMKNIĘTA 179×109 netto\n(przesuwna: wejście 79,5 cm po str. W)', (16620, -10230), 1.25, sc, 'MC', 'W-MEBLE', gr=True, tlo=True)
        r.tekst('WNĘKA LED 120×32 (SW14)', (16520, -11075), 1.2, sc, 'TC', 'O-LED', gr=True, tlo=True)

    # 3. WC V&B Subway 2.0 (L04) + Bidetta (BD1)
    wc = D.WC
    yc = wc['y_os']
    g_wc = Polygon([
        (wc['x_sciana'], yc - 185), (wc['x_front'] + 140, yc - 185),
        (wc['x_front'] + 45, yc - 155), (wc['x_front'], yc - 80),
        (wc['x_front'], yc + 80), (wc['x_front'] + 45, yc + 155),
        (wc['x_front'] + 140, yc + 185), (wc['x_sciana'], yc + 185),
    ])
    r.wypelnij(g_wc, (252, 252, 250), w='W-WYPELNIENIE')
    r.wielokat(g_wc, 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 13)
    # Deska
    r.linia((wc['x_sciana'] - 110, yc - 155), (wc['x_sciana'] - 110, yc + 155), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=13)
    # Bidetta BD1
    bd = wc['bidetta']
    r.m.add_circle((bd['x'] - 38, bd['y']), 22, dxfattribs={'layer': 'W-MEBLE' if detailed else 'S-WOD-ZW', 'lineweight': 18})
    if detailed:
        r.tekst('L04 WC', (wc['x_front'] + 260, yc), 1.3, sc, 'MC', 'W-MEBLE', gr=True)
        r.tekst('BD1', (bd['x'] - 110, bd['y']), 1.1, sc, 'MR', 'W-MEBLE')

    # 4. Listwa wieszaków L05 na ścianie W (obok wyjścia z kabiny)
    wi = D.WIESZAKI
    r.wypelnij(box(D.XW_G, wi['y0'], D.XW_G + 45, wi['y1']), (230, 214, 192), w='W-WYPELNIENIE')
    r.wielokat(box(D.XW_G, wi['y0'], D.XW_G + 45, wi['y1']), 'W-ZABUDOWA', lineweight=20)
    if detailed:
        r.tekst('L05', (D.XW_G + 85, (wi['y0'] + wi['y1']) / 2), 1.25, sc, 'ML', 'W-ZABUDOWA', gr=True, tlo=True)


def _draw_el_overlay_105(r, sc, mode='koord'):
    """Nakładka punktów elektrycznych, oświetlenia, SH i wentylacji na odpowiednich warstwach CAD."""
    # Oprawy sufitowe
    for oid, (dx, dy) in (('Ł1a', (0, -110)), ('Ł1b', (0, -110)), ('Ł1c', (115, 0)), ('Ł6', (-110, 0))):
        p = D.PUNKTY_EL[oid]
        _sym_oprawa(r, p['x'], p['y'], sc)
        r.tekst(oid, (p['x'] + dx, p['y'] + dy), 1.3, sc, 'MC', 'O-OPRAWA', gr=True, tlo=True)
    # Profile LED: Ł2 (lustro), Ł3 (pod szafką), Ł6-LED (sufit + wnęka SW14)
    u = D.UMYWALKA
    r.linia((u['x0'] + 40, u['y0'] + 65), (u['x1'] - 40, u['y0'] + 65), 'O-LED', lineweight=35)
    r.tekst('Ł3 LED noc', (16620, u['y0'] + 135), 1.15, sc, 'MC', 'O-LED', gr=True, tlo=True)
    r.linia((u['lustro']['x0'] + 30, D.YN_G - 25), (u['lustro']['x1'] - 30, D.YN_G - 25), 'O-LED', lineweight=30)
    r.tekst('Ł2 (3×LED)', (16620, D.YN_G - 85), 1.1, sc, 'MC', 'O-LED', tlo=True)
    ls = D.KABINA['led_sufit']
    r.linia((ls['x0'], (ls['y0'] + ls['y1']) / 2), (ls['x1'], (ls['y0'] + ls['y1']) / 2), 'O-LED', lineweight=35)
    r.tekst('Ł6-LED (sufit 1,4 m + wnęka 1,2 m)', (16520, ls['y0'] + 75), 1.15, sc, 'BC', 'O-LED', gr=True, tlo=True)
    wn = D.KABINA['wneka']
    r.linia((wn['x0'], D.YS_G - 25), (wn['x1'], D.YS_G - 25), 'O-LED', lineweight=35)

    # Gniazda (IP44 strefa 3)
    for gid, ang, (dx, dy) in (
        ('GN50', 270, (0, -155)),
        ('GN89', 270, (0, -235)),
        ('GN9', 270, (0, -155)),
        ('GN90', 180, (-175, 0)),
    ):
        p = D.PUNKTY_EL[gid]
        _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=ang)
        r.tekst(gid, (p['x'] + dx, p['y'] + dy), 1.15, sc, 'MC', 'E-GNIAZDO', gr=True, tlo=True)
    # Sterowanie i czujniki
    kl = D.PUNKTY_EL['KL5']
    _sym_lacznik(r, kl['x'], kl['y'], sc, klaw=3, angle_deg=0)
    r.tekst('KL5', (kl['x'] + 165, kl['y']), 1.2, sc, 'ML', 'E-STEROWANIE', gr=True, tlo=True)
    ts = D.PUNKTY_EL['TS05']
    _sym_czujnik(r, ts['x'] + 45, ts['y'], sc, code='TS')
    r.tekst('TS05', (ts['x'] + 135, ts['y']), 1.15, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
    pn = D.PUNKTY_EL['PN1']
    _sym_wypust24(r, pn['x'] + 35, pn['y'] - 95, sc)
    r.tekst('PN1*', (pn['x'] + 125, pn['y'] - 95), 1.1, sc, 'ML', 'T-AUTOMATYKA', tlo=True)
    mw = D.PUNKTY_EL['MW3']
    _sym_czujnik(r, mw['x'], mw['y'], sc, code='MW')
    r.tekst('MW3', (mw['x'], mw['y'] + 95), 1.15, sc, 'BC', 'T-AUTOMATYKA', gr=True, tlo=True)
    au = D.PUNKTY_EL['AU03']
    _sym_czujnik(r, au['x'], au['y'], sc, code='AU')
    r.tekst('AU03', (au['x'], au['y'] + 95), 1.15, sc, 'BC', 'T-AUTOMATYKA', gr=True, tlo=True)
    za = D.PUNKTY_EL['ZA02']
    _sym_czujnik(r, za['x'], za['y'], sc, code='ZA', layer='T-SSWIN')
    r.tekst('ZA02', (za['x'], za['y'] - 95), 1.15, sc, 'TC', 'T-SSWIN', gr=True, tlo=True)
    if mode == 'koord':
        _sym_wywiew(r, D.WENT['x'], D.WENT['y'], sc)
        r.tekst('W-1.05', (D.WENT['x'] - 95, D.WENT['y'] - 95), 1.15, sc, 'TR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: F-1.05_01_Rzut (1:20 A2)
def build_rzut_105():
    sc = 20
    r = Rys(
        'A2', 'F-1.05-01',
        '1.05 Łazienka rodziców — Projekt funkcjonalny, posadzka i koordynacja (Wersja 1)',
        'Skala 1:20 • Corian 196 cm (bez słupka, 2×2 szuflady) • kabina zamknięta przesuwna 181×110 • wnęka LED SW14 • wieszaki poza CO02.06',
        'Architektura wnętrz — funkcja 2D', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W1',
    )
    r.rzutnia(22, 68, 286, 330, (16600, -9300), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_105(r, sc, detailed=True)
    _draw_furniture_105(r, sc, detailed=True)
    _draw_el_overlay_105(r, sc, mode='koord')

    # Oznaczenia widoków rozwinięć A, B, C, D (odnoszą się do F-1.05-02)
    _draw_view_marker(r, 16620, -8600, 0, 1, 'A', sc)
    _draw_view_marker(r, 16720, -9525, 1, 0, 'B', sc)
    _draw_view_marker(r, 16520, -10120, 0, -1, 'C', sc)
    _draw_view_marker(r, 16180, -9525, -1, 0, 'D', sc)

    # Wymiary zewnętrzne i wewnętrzne (mm)
    W = r.wymiary
    # Góra (oś X): szerokość całkowita, osie umywalek, przedścianka E
    W([D.XW_G, 16170, 17070, D.ZAB_E['x_lico'], D.XE_G], -7180, sc, 'x', -7369, 'mm', strona=1)
    W([D.XW, D.XE], -6940, sc, 'x', -7369, 'mm', strona=1)
    # Lewa (oś Y): długość pokoju, kabina 1090, pas wieszaków/sterowania 635, drzwi 920, umywalka 520 + 175
    W([D.YS_G, D.KABINA['y1'], D.DRZWI['y0'], D.DRZWI['y1'], D.UMYWALKA['y0'], D.YN_G], 15140, sc, 'y', 15480, 'mm', strona=1)
    W([D.YS, D.YN], 14900, sc, 'y', 15480, 'mm', strona=1)
    # Prawa (oś Y): kabina, oś WC, okno O3-1.05
    W([D.YS_G, D.KABINA['y1'], D.WC['y_os'], D.OKNO['y0'], D.OKNO['y1'], D.YN_G], 18120, sc, 'y', 17880, 'mm', strona=-1)

    # Przejścia ergonomiczne (zielone linie K-STREFA)
    r.linia((D.XW_G + 40, -9525), (D.WC['x_front'], -9525), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('123 cm przed WC', (16250, -9470), 1.2, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    r.linia((16620, D.KABINA['y1'] + 30), (16620, D.UMYWALKA['y0']), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('173 cm strefa ruchu', (16660, -8940), 1.2, sc, 'ML', 'K-STREFA', gr=True, tlo=True)

    # Tabele po prawej (x = 316..584 mm na arkuszu A2)
    tab_meb = [
        ('L01', '196×52×85', 'Zabudowa od ściany do ściany (bez słupka!): Corian 2 umywalki (blat 27/38/27 cm), 2×2 szuflady dąb F2, lustro 196×105 (3×LED Ł2), LED nocny Ł3'),
        ('L02', '179×109×205', 'Kabina zamknięta przesuwna (stała E 92,5 cm + drzwi W 89,5 cm, wejście 79,5 cm), Viega 800, Raindance S 300, wnęka LED SW14 120×32 + LED sufit'),
        ('L03', '21×181×280', 'Ciągła przedścianka E (bez kucia ściany nośnej SZ!): iBox + Geberit Duofix Sigma (półka +120) + szafka dębowa nadstelażowa (h +122..+265)'),
        ('L04', '56×37×41,5', 'Miska WC V&B Subway 2.0 (oś y=-9525, po 36 cm do szkła i okna) + bidetta Hansgrohe BD1 (h+68) + rezerwa GN90'),
        ('L05', '29×6×168', 'Listwa dębowa 3 haczyki na ręczniki kąpielowe (h+168 — bezpieczna strefa nad CO02.06!) + 2 haczyki na ręczniki do rąk przy umywalce'),
    ]
    y_t = r.tabela(
        316, 396,
        [('ID', 14), ('Wym. [cm]', 28), ('Wyposażenie, materiały i realizacja decyzji ze spotkania 09.11.2026', 226)],
        tab_meb, h=1.8, pad=0.75, tytul='ZESTAWIENIE WYPOSAŻENIA I DECYZJI INWESTORA — 1.05 ŁAZIENKA RODZICÓW',
    )

    tab_erg = [
        ('Światło pomieszczenia', '201 × 336 cm (6,75 m² w tynku; 199 × 334 cm w płytkach), h = 280 cm bez sufitu podwiesz.'),
        ('Strefa przed umywalką', '173 cm wolnej głębokości × 199 cm szer. (jednoczesne korzystanie 2 osób, rozstaw osi 90 cm)'),
        ('Wejście do kabiny 181×110', '79,5 cm netto po str. W (drzwi przesuwne — 0 kolizji z WC, wieszakami i drzwiami D-1.05!)'),
        ('Strefa WC + bidetta', '71,5 cm szer. (po 35,8 cm od osi do szkła i okna), 123 cm przed miską, bidetta po prawej'),
        ('Odstęp blat ↔ drzwi/okno', '17,5 cm po obu stronach (blat gł. 52 cm, brak kolizji z ościeżnicą D-1.05 i oknem O3-1.05)'),
        ('Posadzka P5 120×60', 'Gres piaskowy mat R10/B, fuga 2 mm, spadek 1,5% w kabinie do Viega 800; ściany 4 pełne rzędy + 40 cm'),
    ]
    y_t2 = r.tabela(
        316, y_t - 6,
        [('Kryterium ergonomii', 52), ('Wartość zweryfikowana (wg PN i wytycznych ergonomii)', 216)],
        tab_erg, h=1.75, pad=0.7, tytul='ANALIZA ERGONOMII I KOMUNIKACJI (SCENARIUSZ 2 OSÓB)',
    )

    uw = (
        'UWAGI KOORDYNACYJNE (BRAMKA 1):\n'
        '• Ściana SW14 (działowa silikat 12 cm do garderoby 1.06): wnękę prysznicową 120×32×11 cm (h+115..+147) wymurować na etapie SSO z nadprożem i płytą wedi 20 mm od strony 1.06 (za wnęką stoi tył szafy G02 — brak kucia!).\n'
        '• Ściana SZ (nośna zewn. E 24 cm): ZAKAZ kucia! Cała armatura podtynkowa iBox/Geberit schowana w ciągłej przedściance 20 cm (L03).\n'
        '• Czujnik TS05 przeniesiono z y=-10150 (teren nowej kabiny 181×110) na ścianę W między umywalką a drzwiami (y=-8235, h+148).\n'
        '• Oświetlenie sufitowe w kabinie: profil LED wtynkowy 10 mm w tynku (bez sufitu podwieszanego!) zgrany z osią wnęki SW14.'
    )
    r.pakapit(uw, 316, y_t2 - 5, 268, 1.75)

    # Legenda warstw instalacyjnych na dole po lewej
    r.pt('NAKŁADKA KOORDYNACYJNA INSTALACJI (OSOBNE WARSTWY CAD):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawy sufitowe natynkowe IP44/IP65: Ł1a, Ł1b, Ł1c, Ł6 (24V SELV)', 22, 49),
        ('O-LED', 'LED: Ł2 (3×lustro), Ł3 (noc pod szafką), Ł6-LED (wnęka SW14 + sufit wtynk. 10 mm)', 22, 42),
        ('E-GNIAZDO', 'Gniazda IP44 strefa 3: GN50 (blat), GN89 (lustro), GN9 (szafka), GN90 (WC)', 22, 35),
        ('E-STEROWANIE', 'KL5 (h+105), PN1* (opcja h+146), TS05 (h+148), MW3, AU03, ZA02, W-1.05 (60 m³/h)', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.65)

    out_path = OUT_DXF / 'F-1.05_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: F-1.05_02_Rozwiniecia (1:20 A2)
def build_rozwiniecia_105():
    sc = 20
    r = Rys(
        'A2', 'F-1.05-02',
        '1.05 Łazienka rodziców — Rozwinięcia 4 ścian A/B/C/D, podział płytek i strefa CO02.06',
        'Skala 1:20 • wszystkie wysokości od gotowej posadzki ±0,00 do +2800 mm • wnęka LED SW14 • mapa bezpiecznego wiercenia CO02.06',
        'Architektura wnętrz — rozwinięcia ścian', '1:20', m,
        stadium='BRAMKA 1 — ROZWINIĘCIA ŚCIAN W1',
    )
    # 4 rozwinięcia w układzie 2×2 z wyraźnym luzem nad tabliczką rysunkową (prawy dół arkusza A2!):
    #   Góra-Lewo:  Widok A (Ściana N, 1990 mm) w X=[0..1990], Z=[3950..6750]
    #   Góra-Prawo: Widok B (Ściana E, 3340 mm) w X=[2850..6190], Z=[3950..6750]
    #   Dół-Lewo:   Widok C (Ściana S, 1990 mm) w X=[0..1990], Z=[550..3350]
    #   Dół-Prawo:  Widok D (Ściana W, 3340 mm) w X=[2850..6190], Z=[550..3350]
    r.rzutnia(18, 66, 560, 326, (3200, 3380), sc)
    r.podzialka(24, 24, sc, 2)

    def _ramka_sciany(ox, oz, w, tytul):
        # Obrys ściany od ±0,00 do +2800
        r.wypelnij(box(ox, oz, ox + w, oz + D.H), (250, 248, 244), w='W-WYPELNIENIE')
        # Poziome fugi płytek 120×60 (co 600 mm: 600, 1200, 1800, 2400)
        for gz in D.PLYTKI['sciana_z_fugi']:
            r.linia((ox, oz + gz), (ox + w, oz + gz), 'A-POSADZKA', lineweight=9)
        # Pionowe fugi co 1200 mm
        gx = ox + 1200
        while gx < ox + w - 50:
            r.linia((gx, oz), (gx, oz + D.H), 'A-POSADZKA', lineweight=9)
            gx += 1200
        # Linia posadzki ±0,00 i stropu +2800
        r.linia((ox - 180, oz), (ox + w + 180, oz), 'A-SCIANA-PRZEKROJ', lineweight=40)
        r.wielokat(box(ox, oz, ox + w, oz + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
        _draw_rzedna(r, ox - 120, oz, 0.0, sc, side=-1)
        _draw_rzedna(r, ox - 120, oz + D.H, 2.80, sc, side=-1)
        r.tekst(tytul, (ox + w / 2, oz + D.H + 135), 2.0, sc, 'BC', 'X-OPISY', gr=True, tlo=True)

    # ---- WIDOK A: ŚCIANA PÓŁNOCNA SW12 (x: 15625..17615 -> u: 0..1990) ----
    oxA, ozA = 0, 3540
    wA = D.XE_G - D.XW_G
    _ramka_sciany(oxA, ozA, wA, 'WIDOK A — ŚCIANA PÓŁNOCNA SW12 (UMYWALKA CORIAN 196 cm, PŁYTKA RYFLOWANA)')
    # Strefa płytki ryflowanej (+850..+2800)
    for rx in range(60, wA, 55):
        r.linia((oxA + rx, ozA + 850), (oxA + rx, ozA + D.H), 'A-PODKLAD', lineweight=5)
    # Szafka podwieszana 196 cm (2×2 szuflady dąb F2, z=250..824) + Corian 26 mm (824..850)
    u0, u1 = D.UMYWALKA['x0'] - D.XW_G, D.UMYWALKA['x1'] - D.XW_G
    um = (u0 + u1) / 2.0
    r.wypelnij(box(oxA, ozA + 250, oxA + wA, ozA + 824), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, ozA + 250, oxA + wA, ozA + 824), 'W-ZABUDOWA', lineweight=25)
    # Podział 2×2 szuflad
    r.linia((oxA + um, ozA + 250), (oxA + um, ozA + 824), 'W-FRONTY', lineweight=20)
    r.linia((oxA + u0, ozA + 537), (oxA + u1, ozA + 537), 'W-FRONTY', lineweight=20)
    r.wypelnij(box(oxA, ozA + 824, oxA + wA, ozA + 850), (252, 252, 250), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, ozA + 824, oxA + wA, ozA + 850), 'W-MEBLE', lineweight=25)
    # LED nocny Ł3 pod szafką
    r.linia((oxA + 40, ozA + 240), (oxA + wA - 40, ozA + 240), 'O-LED', lineweight=35)
    r.tekst('LED nocny Ł3 (h+25 cm)', (oxA + wA / 2, ozA + 150), 1.35, sc, 'MC', 'O-LED', gr=True, tlo=True)
    # 2 baterie stojące
    for ax in D.UMYWALKA['osie_x']:
        lx = oxA + (ax - D.XW_G)
        r.wielokat(box(lx - 20, ozA + 850, lx + 20, ozA + 1020), 'W-MEBLE', lineweight=20)
        r.linia((lx, ozA + 200), (lx, ozA + 2300), 'K-STREFA', linetype='KRESKOWA', lineweight=9)
    # Szafka lustrzana 196×105 (z=1150..2200) + 3 pionowe pasy LED Ł2
    r.wypelnij(box(oxA + u0, ozA + 1150, oxA + u1, ozA + 2200), (235, 244, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxA + u0, ozA + 1150, oxA + u1, ozA + 2200), 'W-ZABUDOWA', lineweight=25)
    for k in (1, 2):
        sx = oxA + u0 + k * (u1 - u0) / 3.0
        r.linia((sx, ozA + 1150), (sx, ozA + 2200), 'W-FRONTY', lineweight=13)
    for px in D.UMYWALKA['lustro']['led_pasy_x']:
        lx = oxA + (px - D.XW_G)
        r.linia((lx, ozA + 1185), (lx, ozA + 2165), 'O-LED', lineweight=35)
    r.tekst('Szafka lustrzana 196×105 (3×LED Ł2 + W1 + GN89)', (oxA + wA / 2, ozA + 1680), 1.35, sc, 'MC', 'W-ZABUDOWA', gr=True, tlo=True)
    # Gniazda GN50 (+1010), GN9 (+500)
    gx50 = oxA + (D.PUNKTY_EL['GN50']['x'] - D.XW_G)
    _sym_gniazdo(r, gx50, ozA + 1010, sc, angle_deg=90)
    r.tekst('GN50 +101', (gx50 - 90, ozA + 1010), 1.15, sc, 'MR', 'E-GNIAZDO', gr=True, tlo=True)
    gx9 = oxA + (D.PUNKTY_EL['GN9']['x'] - D.XW_G)
    _sym_gniazdo(r, gx9, ozA + 500, sc, angle_deg=90)
    r.tekst('GN9 +50 (wew.)', (gx9 + 95, ozA + 500), 1.1, sc, 'ML', 'E-GNIAZDO', tlo=True)
    # Wymiary pionowe i poziome Widoku A
    r.wymiary([ozA, ozA + 250, ozA + 850, ozA + 1150, ozA + 2200, ozA + D.H], oxA + wA + 160, sc, 'y', oxA + wA, 'mm', strona=-1)
    r.wymiary([oxA, oxA + (16170 - D.XW_G), oxA + (17070 - D.XW_G), oxA + wA], ozA - 180, sc, 'x', ozA, 'mm', strona=-1)

    # ---- WIDOK B: ŚCIANA WSCHODNIA SZ (y: -7634 -> -10974, tj. od N do S = 3340 mm) ----
    # Patrząc na ścianę E: po lewej N (umywalka), środek okno O3 + WC, po prawej S (prysznic)
    oxB, ozB = 2850, 3540
    wB = D.YN_G - D.YS_G

    def y_to_uB(y):
        return oxB + (D.YN_G - y)

    _ramka_sciany(oxB, ozB, wB, 'WIDOK B — ŚCIANA WSCHODNIA SZ (UMYWALKA BOK, OKNO O3 MLECZNE +160, WC + PRZEDŚCIANKA, PRYSZNIC)')
    # Przekrój boku umywalki L01 po lewej (0..520)
    r.wypelnij(box(oxB, ozB + 250, oxB + 520, ozB + 850), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(oxB, ozB + 250, oxB + 520, ozB + 850), 'W-ZABUDOWA', lineweight=25)
    # Okno O3-1.05 (y: -8329..-9169, z: 0..2300, mleczne 0..1600!)
    ok0, ok1 = y_to_uB(D.OKNO['y1']), y_to_uB(D.OKNO['y0'])
    r.wypelnij(box(ok0, ozB, ok1, ozB + 1600), (235, 242, 245), w='W-WYPELNIENIE')
    r.wypelnij(box(ok0, ozB + 1600, ok1, ozB + 2300), (218, 238, 250), w='W-WYPELNIENIE')
    r.wielokat(box(ok0, ozB, ok1, ozB + 2300), 'A-STOLARKA', lineweight=30)
    r.linia((ok0, ozB + 1600), (ok1, ozB + 1600), 'A-STOLARKA', lineweight=25)
    _mtekst(r, 'SZKŁO MLECZNE\n0..+160 cm', ((ok0 + ok1) / 2, ozB + 820), 1.3, sc, 'MC', 'A-STOLARKA', gr=True)
    r.tekst('przezrocz.', ((ok0 + ok1) / 2, ozB + 1950), 1.2, sc, 'MC', 'A-STOLARKA')
    # Przedścianka WC + szafka dębowa nadstelażowa (y: -9169..-9884)
    wc0, wc1 = y_to_uB(D.ZAB_E['y1']), y_to_uB(D.ZAB_E['y_split'])
    r.wypelnij(box(wc0, ozB + 1220, wc1, ozB + 2650), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(wc0, ozB + 1220, wc1, ozB + 2650), 'W-ZABUDOWA', lineweight=25)
    r.linia(((wc0 + wc1) / 2, ozB + 1220), ((wc0 + wc1) / 2, ozB + 2650), 'W-FRONTY', lineweight=15)
    _mtekst(r, 'Szafka dębowa\nnadstelażowa\ngł. 20 cm', ((wc0 + wc1) / 2, ozB + 1930), 1.25, sc, 'MC', 'W-ZABUDOWA', gr=True)
    # Półka +1200, przycisk Geberit +1050, miska WC +415, bidetta +680
    r.linia((wc0, ozB + 1200), (wc1, ozB + 1200), 'W-MEBLE', lineweight=30)
    wy_os = y_to_uB(D.WC['y_os'])
    r.wielokat(box(wy_os - 123, ozB + 968, wy_os + 123, ozB + 1132), 'W-MEBLE', lineweight=18)
    r.wypelnij(box(wy_os - 185, ozB + 125, wy_os + 185, ozB + 415), (255, 255, 255), w='W-WYPELNIENIE')
    r.wielokat(box(wy_os - 185, ozB + 125, wy_os + 185, ozB + 415), 'W-MEBLE', lineweight=25)
    r.tekst('WC', (wy_os, ozB + 270), 1.3, sc, 'MC', 'W-MEBLE', gr=True)
    r.m.add_circle((y_to_uB(D.WC['bidetta']['y']), ozB + 680), 28, dxfattribs={'layer': 'S-WOD-ZW', 'lineweight': 20})
    r.tekst('BD1', (y_to_uB(D.WC['bidetta']['y']), ozB + 760), 1.15, sc, 'BC', 'S-WOD-ZW', gr=True)
    # Przekrój szkła kabiny (y = -9884, h = 2050)
    r.linia((wc1, ozB), (wc1, ozB + 2050), 'A-STOLARKA', lineweight=35)
    # Strefa prysznicowa: termostat +1150, drążek +950..1620, deszczownica +2160
    u_bat = y_to_uB(D.KABINA['bateria']['y'])
    r.wielokat(box(u_bat - 78, ozB + 1072, u_bat + 78, ozB + 1228), 'S-WOD-ZW', lineweight=22)
    r.tekst('iBox +115', (u_bat, ozB + 990), 1.2, sc, 'TC', 'S-WOD-ZW', gr=True)
    u_sl = y_to_uB(D.KABINA['sluchawka']['y'])
    r.linia((u_sl, ozB + 950), (u_sl, ozB + 1620), 'W-MEBLE', lineweight=22)
    r.wielokat(box(u_bat - 150, ozB + 2145, u_bat + 150, ozB + 2180), 'S-WOD-ZW', lineweight=25)
    r.tekst('Raindance Ø300 (+216)', (u_bat, ozB + 2250), 1.2, sc, 'BC', 'S-WOD-ZW', gr=True)
    r.wymiary([ozB, ozB + 415, ozB + 1200, ozB + 1600, ozB + 2050, ozB + 2300, ozB + D.H], oxB + wB + 160, sc, 'y', oxB + wB, 'mm', strona=-1)
    r.wymiary([oxB, ok0, ok1, wc1, oxB + wB], ozB - 180, sc, 'x', ozB, 'mm', strona=-1)

    # ---- WIDOK C: ŚCIANA POŁUDNIOWA SW14 (KABINA 179 cm + WNĘKA LED 120×32 + LED SUFIT!) ----
    # Patrząc na S: po lewej przedścianka E (200 mm), dalej wnętrze kabiny 1790 mm do ściany W
    oxC, ozC = 0, 420
    wC = D.XE_G - D.XW_G
    _ramka_sciany(oxC, ozC, wC, 'WIDOK C — ŚCIANA POŁUDNIOWA SW14 (WNĘKA LED 120×32 + SPÓJNY LED SUFITU)')
    # Przedścianka E po lewej (200 mm szer.)
    r.wypelnij(box(oxC, ozC, oxC + 200, ozC + D.H), (226, 224, 220), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, ozC, oxC + 200, ozC + D.H), 'A-SCIANA-PRZEKROJ', lineweight=25)
    r.tekst('Przedśc. E', (oxC + 100, ozC + 1400), 1.15, sc, 'MC', 'X-OPISY', rot=90)
    # Długa wnęka kosmetyczna 120×32 cm (x: 15920..17120 -> od E: 17615-17120=495 .. 17615-15920=1695)
    wn = D.KABINA['wneka']
    wn0 = oxC + (D.XE_G - wn['x1'])
    wn1 = oxC + (D.XE_G - wn['x0'])
    r.wypelnij(box(wn0, ozC + wn['z0'], wn1, ozC + wn['z1']), (218, 208, 195), w='W-WYPELNIENIE')
    r.wielokat(box(wn0, ozC + wn['z0'], wn1, ozC + wn['z1']), 'A-SCIANA-PRZEKROJ', lineweight=30)
    # Nadproże murowane nad wnęką (przerywana)
    r.wielokat(box(wn0 - 120, ozC + wn['z1'], wn1 + 120, ozC + wn['z1'] + 90), 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    r.tekst('Nadproże SW14 (SSO) + wedi 20 mm od str. 1.06', ((wn0 + wn1) / 2, ozC + wn['z1'] + 135), 1.15, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    # LED IP67 w górnej krawędzi wnęki + spójny LED wtynkowy 10 mm w suficie!
    r.linia((wn0 + 15, ozC + wn['z1'] - 12), (wn1 - 15, ozC + wn['z1'] - 12), 'O-LED', lineweight=40)
    _mtekst(r, 'WNĘKA KOSMETYCZNA 120×32×11 cm\nLED IP67 24V SELV (górna krawędź)', ((wn0 + wn1) / 2, ozC + (wn['z0'] + wn['z1']) / 2 - 15), 1.3, sc, 'MC', 'O-LED', gr=True)
    ls = D.KABINA['led_sufit']
    ls0, ls1 = oxC + (D.XE_G - ls['x1']), oxC + (D.XE_G - ls['x0'])
    r.linia((ls0, ozC + D.H - 12), (ls1, ozC + D.H - 12), 'O-LED', lineweight=45)
    r.tekst('LED wtynkowy sufit 1,4 m (10 mm, bez sufitu podw.)', ((ls0 + ls1) / 2, ozC + D.H - 110), 1.2, sc, 'TC', 'O-LED', gr=True, tlo=True)
    # Deszczownica Raindance z boku (na tle ściany S)
    dx_c = oxC + (D.XE_G - D.KABINA['deszczownica']['x'])
    r.linia((oxC + 200, ozC + 2205), (dx_c, ozC + 2205), 'W-MEBLE', lineweight=22)
    r.wielokat(box(dx_c - 150, ozC + 2145, dx_c + 150, ozC + 2165), 'W-MEBLE', lineweight=22)
    r.wymiary([ozC, ozC + wn['z0'], ozC + wn['z1'], ozC + 2050, ozC + D.H], oxC + wC + 160, sc, 'y', oxC + wC, 'mm', strona=-1)
    r.wymiary([oxC, oxC + 200, wn0, wn1, oxC + wC], ozC - 180, sc, 'x', ozC, 'mm', strona=-1)

    # ---- WIDOK D: ŚCIANA ZACHODNIA SW13/SW15 (KABINA + WIESZAKI + MAPA OGRZEWANIA ŚCIENNEGO CO02.06!) ----
    # Patrząc na W: po lewej S (kabina -10974..-9884), środek wieszaki/KL5/PN1, dalej drzwi D-1.05, po prawej N (umywalka)
    oxD, ozD = 2850, 420
    wD = D.YN_G - D.YS_G

    def y_to_uD(y):
        return oxD + (y - D.YS_G)

    _ramka_sciany(oxD, ozD, wD, 'WIDOK D — ŚCIANA ZACHODNIA SW13/SW15 (WIESZAKI L05 + MAPA STREF CO02.06 — ZAKAZ WIERCENIA!)')
    # CZERWONE STREFY ZAKAZU WIERCENIA CO02.06 (rurki ogrzewania ściennego!)
    for sy0, sy1, sz0, sz1, sopis in D.CO_SCIANA['strefy_zakazu']:
        gx0, gx1 = y_to_uD(sy0), y_to_uD(sy1)
        g_co = box(gx0, ozD + sz0, gx1, ozD + sz1)
        r.wypelnij(g_co, (254, 232, 232), w='W-WYPELNIENIE')
        r.wielokat(g_co, 'K-KOLIZJA', linetype='KRESKOWA', lineweight=25)
        # Symbol meandra rurek ściennych co 100 mm
        zz = sz0 + 80
        while zz < sz1 - 50:
            r.linia((gx0 + 35, ozD + zz), (gx1 - 35, ozD + zz), 'S-CO-ZAS', lineweight=13)
            zz += 140
    _mtekst(r, 'CO02.06 STREFA A\n(wew. kabiny h+30..+200)\nZAKAZ WIERCENIA!', (y_to_uD(-10430), ozD + 1150), 1.3, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True)
    _mtekst(r, 'CO02.06 B\nh+30..+155\nZAKAZ!', (y_to_uD(-9700), ozD + 920), 1.15, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True)

    # ZIELONA BEZPIECZNA STREFA WIERCENIA WIESZAKÓW (h+160..+205!)
    by0, by1, bz0, bz1, _ = D.CO_SCIANA['strefa_bezpieczna']
    r.wypelnij(box(y_to_uD(by0), ozD + bz0, y_to_uD(by1), ozD + bz1), (222, 248, 228), w='W-WYPELNIENIE')
    r.wielokat(box(y_to_uD(by0), ozD + bz0, y_to_uD(by1), ozD + bz1), 'K-STREFA', lineweight=22)
    # Listwa dębowa + 3 haczyki L05 (+168 cm)
    wi = D.WIESZAKI
    r.wypelnij(box(y_to_uD(wi['y0']), ozD + 1648, y_to_uD(wi['y1']), ozD + 1712), (210, 180, 145), w='W-WYPELNIENIE')
    r.wielokat(box(y_to_uD(wi['y0']), ozD + 1648, y_to_uD(wi['y1']), ozD + 1712), 'W-ZABUDOWA', lineweight=22)
    for hy in wi['haczyki_y']:
        r.m.add_circle((y_to_uD(hy), ozD + 1680), 18, dxfattribs={'layer': 'W-ZABUDOWA', 'lineweight': 20})
    _mtekst(r, 'BEZPIECZNE WIERCENIE\nL05 wieszaki (h+168)', (y_to_uD(-9700), ozD + 1890), 1.15, sc, 'MC', 'K-STREFA', gr=True, tlo=True)

    # Szkło kabiny (y = -9884)
    ukab = y_to_uD(D.KABINA['y1'])
    r.linia((ukab, ozD), (ukab, ozD + 2050), 'A-STOLARKA', lineweight=35)
    # Drzwi D-1.05 (-9249..-8329, h=2080)
    ud0, ud1 = y_to_uD(D.DRZWI['y0']), y_to_uD(D.DRZWI['y1'])
    r.wypelnij(box(ud0, ozD, ud1, ozD + 2080), (242, 238, 232), w='W-WYPELNIENIE')
    r.wielokat(box(ud0, ozD, ud1, ozD + 2080), 'A-STOLARKA', lineweight=30)
    r.tekst('D-1.05 80×205', ((ud0 + ud1) / 2, ozD + 1080), 1.45, sc, 'MC', 'A-STOLARKA', gr=True)
    # Osprzęt: KL5 (+105), PN1* (+146), TS05 (+148 po prawej od drzwi!)
    ukl = y_to_uD(D.PUNKTY_EL['KL5']['y'])
    _sym_lacznik(r, ukl, ozD + 1050, sc, klaw=3, angle_deg=90)
    r.tekst('KL5 +105', (ukl, ozD + 930), 1.15, sc, 'TC', 'E-STEROWANIE', gr=True, tlo=True)
    r.wielokat(box(y_to_uD(-9500), ozD + 1390, y_to_uD(-9310), ozD + 1530), 'T-AUTOMATYKA', lineweight=20)
    r.tekst('PN1* +146', (y_to_uD(-9405), ozD + 1580), 1.15, sc, 'BC', 'T-AUTOMATYKA', gr=True)
    uts = y_to_uD(D.PUNKTY_EL['TS05']['y'])
    _sym_czujnik(r, uts, ozD + 1480, sc, code='TS')
    r.tekst('TS05 +148', (uts, ozD + 1600), 1.15, sc, 'BC', 'T-AUTOMATYKA', gr=True, tlo=True)
    # Bok umywalki L01 po prawej
    r.wypelnij(box(y_to_uD(D.UMYWALKA['y0']), ozD + 250, oxD + wD, ozD + 850), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(y_to_uD(D.UMYWALKA['y0']), ozD + 250, oxD + wD, ozD + 850), 'W-ZABUDOWA', lineweight=25)

    r.wymiary([ozD, ozD + 300, ozD + 1050, ozD + 1550, ozD + 1680, ozD + 2080, ozD + D.H], oxD + wD + 160, sc, 'y', oxD + wD, 'mm', strona=-1)
    r.wymiary([oxD, ukab, y_to_uD(-9550), ud0, ud1, oxD + wD], ozD - 180, sc, 'x', ozD, 'mm', strona=-1)

    out_path = OUT_DXF / 'F-1.05_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3: IE-1.05 Elektryka i Smart Home
def build_elektryka_105():
    sc = 20
    r = Rys(
        'A2', 'IE-1.05',
        '1.05 Łazienka rodziców — Instalacja elektryczna, oświetlenie, strefy IP i Smart Home',
        'Skala 1:20 • PN-HD 60364-7-701 (strefy IP 0/1/2/3) • SELV 24V w kabinie (Ł6, Ł6-LED) • TS05 przeniesiony poza kabinę • RPral / BoneIO',
        'Instalacje elektryczne i Smart Home', '1:20', m,
        stadium='BRAMKA 3 — ELEKTRYKA / SMART HOME W1',
    )
    r.rzutnia(22, 68, 286, 330, (16600, -9300), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_105(r, sc, detailed=False)
    _draw_furniture_105(r, sc, detailed=False)

    # STREFY OCHRONNE IP wg PN-HD 60364-7-701:
    # Strefa 0/1: wnętrze kabiny 181×110 (do h=2,25 m, IPX5/IP65 + 24V SELV)
    kb = D.KABINA
    r.wypelnij(box(kb['x0'], kb['y0'], kb['x1'], kb['y1']), (255, 232, 232), w='W-WYPELNIENIE')
    r.wielokat(box(kb['x0'], kb['y0'], kb['x1'], kb['y1']), 'K-KOLIZJA', linetype='KRESKOWA', lineweight=22)
    _mtekst(r, 'STREFA 1 (IP65 / 24V SELV)\nKabina 181×110', (16820, -10280), 1.3, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True)
    # Strefa 2: pas 60 cm przed wejściem do kabiny (y = -9884..-9284, x = 15625..16520) — za stałą szybą E strefa 2 nie sięga WC!
    r.wypelnij(box(kb['x0'], kb['y1'], kb['x_drzwi1'], kb['y1'] + 600), (255, 246, 224), w='W-WYPELNIENIE')
    r.wielokat(box(kb['x0'], kb['y1'], kb['x_drzwi1'], kb['y1'] + 600), 'O-LED', linetype='KRESKOWA', lineweight=18)
    r.tekst('STREFA 2 (IP44, 60 cm przed wejściem)', (16070, -9620), 1.1, sc, 'MC', 'O-LED', gr=True, tlo=True)

    _draw_el_overlay_105(r, sc, mode='elektryka')

    # Wymiary osi punktów
    W = r.wymiary
    W([D.XW_G, 16170, 16550, 17070, 17495, D.XE_G], -7180, sc, 'x', -7369, 'mm', strona=1)
    W([D.YS_G, -10705, -10430, -9884, -9385, -9150, -8760, -8235, -8100, D.YN_G], 15120, sc, 'y', 15480, 'mm', strona=1)

    # Tabela obwodów i kanałów BoneIO / RPral / SATEL
    order = ['Ł1a', 'Ł1b', 'Ł1c', 'Ł6', 'Ł6-LED', 'Ł2', 'Ł3', 'KL5', 'PN1', 'TS05', 'MW3', 'AU03', 'GN50', 'GN89', 'GN9', 'GN90', 'W1', 'KT05', 'ZA02']
    rows = []
    for pid in order:
        p = D.PUNKTY_EL[pid]
        ht = 'sufit' if p['z'] >= 2750 else f"+{p['z']}"
        rows.append((pid, ht, p['obw'], p['kan'], p['opis']))
    y_t = r.tabela(
        316, 396,
        [('ID', 16), ('h [mm]', 14), ('Obwód / zas.', 25), ('Kanał / moduł', 34), ('Funkcja, stopień ochrony IP i lokalizacja', 179)],
        rows, h=1.62, pad=0.52, tytul='ZESTAWIENIE OBWODÓW, KANAŁÓW BONEIO I PUNKTÓW — 1.05 ŁAZIENKA RODZICÓW',
    )
    uw = (
        'WYTYCZNE WYKONAWCZE (PN-HD 60364-7-701 + BEZPIECZEŃSTWO):\n'
        '1. Wszystkie obwody 230 V łazienki chronione wyłącznikiem RCD 30 mA typu A w RPral (Q02, Q03, Q10); połączenia wyrównawcze miejscowe.\n'
        '2. W strefie 1 (kabina 181×110) WYŁĄCZNIE zasilanie 24 V SELV ze szczelnych zasilaczy w RPral: oprawa Ł6 (IP65) oraz taśmy Ł6-LED (wnęka SW14 IP67 + profil wtynkowy sufit IP65).\n'
        '3. Tryb nocny (wg spotkania 09.11.2026): czujnik obecności MW3 w godzinach 22:00–06:30 uruchamia wyłącznie Ł3 pod szafką (20%) + delikatną poświatę Ł6-LED (10%) — lokalnie na PWM1 bez udziału Home Assistant!\n'
        '4. Czujnik zalania ZA02 pod szafką umywalkową podłączony sprzętowo do SATEL (Z35) → natychmiastowe zamknięcie elektrozaworu głównego W7.\n'
        '5. PN1* (tablet PoE 8″ na ścianie W przy drzwiach): oznaczony jako opcja do potwierdzenia przez inwestora — przy rezygnacji zyskujemy pełną przestrzeń pod wieszaki.'
    )
    r.pakapit(uw, 316, y_t - 5, 268, 1.7)

    r.pt('LEGENDA STREF IP I WARSTW ELEKTRYCZNYCH:', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('K-KOLIZJA', 'Strefa 1 (wnętrze kabiny 181×110): wyłącznie 24 V SELV, IP65/IP67', 22, 49),
        ('O-LED', 'Strefa 2 (60 cm przed wejściem kabiny): osprzęt min. IP44, zakaz gniazd 230 V', 22, 42),
        ('E-GNIAZDO', 'Strefa 3 (poza strefą 2): gniazda IP44 z klapką (GN50, GN89, GN9, GN90)', 22, 35),
        ('E-STEROWANIE', 'KL5 (SELV 24V), TS05 (przeniesiony poza kabinę!), MW3 (mmWave), KT05, ZA02', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.65)

    out_path = OUT_DXF / 'IE-1.05_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 4: IS-1.05 Sanitarne, CO i Wentylacja
def build_sanitarne_105():
    sc = 20
    r = Rys(
        'A2', 'IS-1.05',
        '1.05 Łazienka rodziców — Instalacje sanitarne, podłogówka ślimak CO02.05, CO02.06 i W-1.05',
        'Skala 1:20 • rzeczywisty ślimak CO02.05 (T=100) • ogrzewanie ścienne CO02.06 z mapą wiercenia • trasy ZW/CWU/CYR/KA • wywiew 60 m³/h',
        'Instalacje sanitarne, CO i wentylacja', '1:20', m,
        stadium='BRAMKA 3 — SANITARNE / CO / WENTYLACJA W1',
    )
    r.rzutnia(22, 68, 286, 330, (16600, -9300), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_105(r, sc, detailed=False)
    _draw_furniture_105(r, sc, detailed=False)

    # 1. RZECZYWISTY CIĄGŁY ŚLIMAK OGRZEWANIA PODŁOGOWEGO CO02.05 (T=100 mm, PEX 16×2, gięcia R=45 mm!)
    # Obejmuje strefę otwartą ORAZ posadzkę kabiny 181×110 (omija odpływ Viega 800 i przedściankę E!)
    zas, powr = _bifilar_rect(15725, -10870, 17180, -8230, 100)
    # Dobiegi zasilania i powrotu prowadzone czysto PRZEZ PRÓG DRZWI D-1.05 (-9249..-8329) do CO02 (pralnia 1.03)
    dob_z = _fillet_poly([(15200, -8580), (15640, -8580), (15640, -8230), (17180, -8230)] + zas, radius=45.0)
    dob_p = _fillet_poly(powr + [(17180, -8330), (15690, -8330), (15690, -8680), (15200, -8680)], radius=45.0)
    r.lam(dob_z, 'S-CO-ZAS', zam=False, lineweight=22)
    r.lam(dob_p, 'S-CO-POW', zam=False, lineweight=18)
    _mtekst(r, 'CO02.05 ŚLIMAK T=100 mm\n(4,85 m², L≈57,5 m, 250 W)', (16450, -8540), 1.25, sc, 'MC', 'S-CO-ZAS', gr=True, tlo=True)
    # Czujnik podłogowy TP02 w rurce Ø16 między zwojami
    tp = D.PUNKTY_EL['TP02']
    r.linia((D.XW_G, -8235), (D.XW_G, -9450), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.linia((D.XW_G, -9450), (tp['x'], tp['y']), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.m.add_circle((tp['x'], tp['y']), 32, dxfattribs={'layer': 'T-AUTOMATYKA', 'lineweight': 20})
    r.tekst('TP02 (NTC)', (tp['x'] + 65, tp['y']), 1.15, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    # 2. OGRZEWANIE ŚCIENNE CO02.06 na ścianie W (2 pasy z przerwą przed KL5/drzwiami!)
    for sy0, sy1, _, _, _ in D.CO_SCIANA['strefy_zakazu']:
        r.linia((D.XW_G + 18, sy0), (D.XW_G + 18, sy1), 'K-KOLIZJA', lineweight=40)
    r.tekst('CO02.06 (ściana W)', (D.XW_G + 120, -10380), 1.15, sc, 'MC', 'K-KOLIZJA', gr=True, tlo=True, rot=90)

    # 3. RZECZYWISTE TRASY WOD-KAN: ZW (niebieska), CWU (czerwona), CYR (pomarańczowa), KA (brązowa/szara)
    # Magistrala wodna wchodzi w przedściance E od strony N/pralni (kolektor pod posadzką → przedścianka E + ściana N)
    # ZW (S-WOD-ZW)
    r.lam([(15200, -8420), (15680, -8420), (15680, -7680), (16170, -7680), (17070, -7680), (17520, -7680), (17520, -10430)], 'S-WOD-ZW', zam=False, lineweight=28)
    # CWU + CYR (S-WOD-CW)
    r.lam([(15200, -8480), (15730, -8480), (15730, -7730), (16170, -7730), (17070, -7730), (17470, -7730), (17470, -10430)], 'S-WOD-CW', zam=False, lineweight=24)
    # Podejścia od przedścianki do WC1, BD1, iBox N1
    r.linia((17520, -9525), (17415, -9525), 'S-WOD-ZW', lineweight=22)
    r.linia((17520, -9760), (17415, -9760), 'S-WOD-ZW', lineweight=20)
    r.linia((17470, -9760), (17415, -9760), 'S-WOD-CW', lineweight=20)
    r.tekst('ZW20/CWU20/CYR16', (16620, -7790), 1.1, sc, 'TC', 'S-WOD-ZW', gr=True, tlo=True)

    # Kanalizacja KA (DN40 umywalki, DN50 Viega, DN110 WC → Kolektor K2 pod płytą)
    r.lam([(16170, -7650), (17550, -7650), (17550, -9525)], 'S-KAN', zam=False, lineweight=30)
    r.lam([(17320, -10430), (17550, -10430), (17550, -9525)], 'S-KAN', zam=False, lineweight=35)
    r.lam([(17550, -9525), (16650, -9525), (15200, -9525)], 'S-KAN', zam=False, lineweight=45)
    r.tekst('KA DN110 i=2% → Kolektor K2', (16380, -9590), 1.2, sc, 'TC', 'S-KAN', gr=True, tlo=True)
    r.tekst('KA DN40 i=2,5%', (16620, -7610), 1.05, sc, 'BC', 'S-KAN', tlo=True)
    r.tekst('DN50 Viega', (17160, -10560), 1.1, sc, 'MC', 'S-KAN', gr=True, tlo=True)

    # 4. WENTYLACJA MECHANICZNA W-1.05 (60 m³/h, 2×51×132 w stropie)
    wx, wy = D.WENT['x'], D.WENT['y']
    _sym_wywiew(r, wx, wy, sc)
    r.lam([(wx, wy + 55), (15200, wy + 55)], 'S-WENT-KANAL', zam=False, lineweight=28)
    r.lam([(wx, wy - 55), (15200, wy - 55)], 'S-WENT-KANAL', zam=False, lineweight=28)
    _mtekst(r, 'W-1.05: 60 m³/h\n2×51×132 (Zehnder)', (wx + 120, wy + 130), 1.2, sc, 'BL', 'S-WENTYLACJA', gr=True, tlo=True)
    r.tekst('← dopływ: podcięcie drzwi 10 mm (80 cm²)', (15460, -8850), 1.15, sc, 'MC', 'S-WENTYLACJA', tlo=True, rot=90)

    # Wymiary przyłączy (bez zagęszczenia 45 mm na lewym łańcuchu)
    W = r.wymiary
    W([D.XW_G, 16170, 17070, 17320, D.ZAB_E['x_lico'], D.XE_G], -7180, sc, 'x', -7369, 'mm', strona=1)
    W([D.YS_G, -10430, -9760, -9525, D.YN_G], 15120, sc, 'y', 15480, 'mm', strona=1)

    # Tabela koordynacji sanitarnej, CO i wentylacji
    tab_is = [
        ('CO02.05 podłogówka', 'Ślimak ciągły PEX 16×2, rozstaw T=100 mm, pow. 4,85 m², dł. ≈57,5 m, Q=250 W (strefa otwarta + posadzka kabiny 181×110 do odpływu Viega). Zasilanie z rozdzielacza CO02 (pralnia 1.03), sterowanie TS05 + TP02 (LS02.Z2).'),
        ('CO02.06 ścienne', 'Pętla ścienna na SW15 (rozstaw T=100, dł. ≈28,5 m, Q=195 W): Strefa A w kabinie (-10930..-9930, h+30..+200) + Strefa B suszenie ręczników (-9850..-9550, h+30..+155). BEZPIECZNE WIERCENIE wieszaków h+160..+205 cm (patrz F-1.05/02 Widok D)!'),
        ('U1A / U1B umywalki', 'Osie x=16170 i x=17070 (rozstaw 90 cm), podejścia h+55 cm: ZW 16×2, CWU 16×2 z cyrkulacją, odpływ DN40 z syfonem płaskim pod górną szufladą (wycięcie U).'),
        ('WC1 + BD1', 'Stelaż Geberit Duofix Sigma 112 w przedściance E (gł. 20 cm — ZERO kucia ściany nośnej SZ!), oś y=-9525, DN110 i=2% → K2. Bidetta Hansgrohe BD1 po prawej (y=-9760, h+68, ZW+CW).'),
        ('N1 prysznic 181×110', 'Hansgrohe iBox 2 + Raindance S 300 w przedściance E (oś y=-10430, ZW+CW+CYR). Odpływ liniowy Viega Advantix Vario 800 (x=17320, DN50, spadek posadzki 1,5% w kier. E). Hydroizolacja folia w płynie + taśmy narożne.'),
        ('W-1.05 wentylacja', 'Anemostat wywiewny Ø125 (x=16150, y=-9480 — tuż przed wyjściem z kabiny!), Q=60 m³/h, 2× kanał płaski 51×132 w warstwie stropu → Zehnder Q600. Podcięcie drzwi D-1.05 min. 10 mm (80 cm²).'),
    ]
    r.tabela(
        316, 396,
        [('Instalacja / punkt', 38), ('Rozwiązanie wykonawcze, trasy i wymagane uzgodnienia', 230)],
        tab_is, h=1.78, pad=0.72, tytul='ZESTAWIENIE INSTALACJI SANITARNYCH, CO I WENTYLACJI — 1.05 ŁAZIENKA RODZICÓW',
    )

    r.pt('LEGENDA INSTALACJI SANITARNYCH, CO I WENTYLACJI:', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('S-CO-ZAS', 'Ogrzewanie podłogowe CO02.05 — ślimak T=100 (zasilanie / powrót S-CO-POW)', 22, 49),
        ('K-KOLIZJA', 'Ogrzewanie ścienne CO02.06 na ścianie W — strefy zakazu wiercenia (mapa na F-1.05/02)', 22, 42),
        ('S-WOD-ZW', 'Instalacja wodna ZW / CWU (S-WOD-CW) + cyrkulacja w przedściance E i ścianie N', 22, 35),
        ('S-KAN', 'Kanalizacja DN40/50/110 (i=2%) → Kolektor K2 + wywiew W-1.05 60 m³/h (S-WENT-KANAL)', 22, 28),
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
    print(f'CAD LAZIENKA 1.05 W1 OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
