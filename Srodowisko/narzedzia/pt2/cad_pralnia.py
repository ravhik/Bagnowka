# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Pralni 1.03 — WERSJA 1.

Wszystkie wymiary i pozycje pochodzą wyłącznie ze wspólnego SSOT: pral_dane.py + model_pt2.py.
Arkusze W1:
  1. F-1.03_01_Rzut.dxf               (01_funkcja — rzut 1:20, ciąg W 64 cm, przejście 120,5 cm, łuki RPral i D-1.03)
  2. F-1.03_02_Rozwiniecia.dxf        (01_funkcja — 4 rozwinięcia A/B/C/D + wnętrza szaf + przekroje montażowe CO02 i RPral)
  3. IE-1.03_Elektryka_SmartHome.dxf  (03_instalacje — wszystkie 21 pkt, rozdzielnica RPral z szynami DIN i rezerwami ≥37,5%)
  4. IS-1.03_Sanitarne_CO_Wentylacja.dxf (03_instalacje — ślimak CO02.02 + wiązka CO02, krótkie WOD-KAN do KS1, W-1.03, WK-01)
"""
import os
import sys
from pathlib import Path

os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from shapely.geometry import box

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
import pral_dane as D
from model_pt2 import O, m

OUT_DXF = O / '_robocze' / 'dxf_pokoje'
OUT_DXF.mkdir(parents=True, exist_ok=True)


def _mtekst(r, txt, pos, h, sc, al='MC', w='X-OPISY', gr=False, tlo=False, rot=0):
    lines = str(txt).split('\n')
    step = h * sc * 1.45
    y0 = pos[1] + (len(lines) - 1) * step / 2.0
    for i, ln in enumerate(lines):
        r.tekst(ln, (pos[0], y0 - i * step), h, sc, al, w, gr=gr, tlo=tlo, rot=rot)


def _draw_arch_bg_103(r, sc, detailed=True):
    reg = box(11200, -8750, 14100, -4450)
    for nm, x0, y0, x1, y1, mat, gr_m in D.SCIANY_MUR:
        g = box(x0, y0, x1, y1).intersection(reg)
        if g.is_empty:
            continue
        r.wypelnij(g, (236, 234, 230) if detailed else (244, 243, 240), w='W-WYPELNIENIE')
        if detailed:
            r.kreskuj(g, mat, sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=(50 if gr_m >= 240 else 35) if detailed else 25)

    # Przedścianka techniczna GK H2 gr. 125 mm na nośnej SW11 (R05 — BEZ KUCIA SW11!)
    pe = D.PRZEDSCIANKA_E
    g_pe = box(pe['x0'], pe['y0'], pe['x1'], pe['y1'])
    r.wypelnij(g_pe, (224, 226, 224) if detailed else (240, 241, 240), w='W-WYPELNIENIE')
    r.wielokat(g_pe, 'A-SCIANA-WYKONCZ', lineweight=25 if detailed else 18)

    # Wnęka szafki CO02 w przedściance R05
    co = D.CO02_SZAFKA
    r.wypelnij(box(co['x0'], co['y0'], co['x1'] - 10, co['y1']), (246, 248, 250), w='W-WYPELNIENIE')
    r.wielokat(box(co['x0'], co['y0'], co['x1'] - 10, co['y1']), 'S-CO-ZAS' if not detailed else 'W-ZABUDOWA', lineweight=20)
    if detailed:
        _mtekst(r, 'CO02+LS02', (co['x0'] + 62, (co['y0'] + co['y1']) / 2), 0.92, sc, 'MC', 'W-ZABUDOWA', rot=90)

    # Obrys ścian netto pralni
    r.wielokat(box(D.XW_G, D.YS_G, D.XE_G, D.YN_G), 'A-SCIANA-WYKONCZ', lineweight=20 if detailed else 13)

    # Drzwi D-1.03 (80×205, otwierane DO WEWNĄTRZ na ścianę wschodnią SW11!)
    dr = D.DRZWI
    r.wypelnij(box(dr['x0'], dr['y_mur0'], dr['x1'], D.YS_G), (255, 255, 255), w='W-WYPELNIENIE')
    r.linia((dr['x0'], D.YS_G), (dr['x1'], D.YS_G), 'A-STOLARKA', lineweight=13)
    zx, zy = dr['zawias']
    sw = dr['skrzydlo_w']
    r.wielokat(box(zx - 44, zy, zx, zy + sw), 'A-STOLARKA', lineweight=25)
    r.lam(_arc_pts(zx, zy, sw, 90, 180, 24), 'A-OTWIERANIE', zam=False, lineweight=15)
    if detailed:
        _mtekst(r, 'D-1.03 80×205\n(podcięcie 10 mm)', ((dr['x0'] + dr['x1']) / 2, dr['y_mur0'] - 240), 1.2, sc, 'TC', 'A-STOLARKA', tlo=True)

    # Okno O3-1.03 (80×230 FIX od posadzki — 100% ODSŁONIĘTE!)
    ok = D.OKNO
    r.wypelnij(box(ok['x0'], D.YN_G, ok['x1'], ok['y_mur1']), (235, 246, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ok['x0'], ok['y_mur0'], ok['x1'], ok['y_mur1']), 'A-STOLARKA', lineweight=25)
    r.linia((ok['x0'], ok['y_mur0'] + 80), (ok['x1'], ok['y_mur0'] + 80), 'A-STOLARKA', lineweight=18)
    r.linia((ok['x0'], ok['y_mur0'] + 140), (ok['x1'], ok['y_mur0'] + 140), 'A-STOLARKA', lineweight=18)
    if detailed:
        _mtekst(r, 'O3-1.03 80×230 FIX\n(100% odsłonięte!)', ((ok['x0'] + ok['x1']) / 2, ok['y_mur1'] + 280), 1.2, sc, 'BC', 'A-STOLARKA', tlo=True)

    if detailed:
        # Siatka płytek P1 120×60 cm na otwartej posadzce
        for gx in D.PLYTKI['pos_x_fugi']:
            if D.ZAB_W_X1 < gx < D.XE_G:
                r.linia((gx, D.YS_G), (gx, D.YN_G), 'A-POSADZKA', lineweight=9)
        for gy in D.PLYTKI['pos_y_fugi']:
            r.linia((D.ZAB_W_X1, gy), (D.XE_G, gy), 'A-POSADZKA', lineweight=9)
        # Wpust podłogowy WP1 (HL510NPr, suchy syfon, strefa mokra przed pralką/zlewem!)
        wp = D.WPUST_WP1
        r.wypelnij(box(wp['x'] - 65, wp['y'] - 65, wp['x'] + 65, wp['y'] + 65), (218, 222, 226), w='W-WYPELNIENIE')
        r.wielokat(box(wp['x'] - 65, wp['y'] - 65, wp['x'] + 65, wp['y'] + 65), 'W-MEBLE', lineweight=18)
        r.linia((wp['x'] - 55, wp['y'] - 55), (wp['x'] + 55, wp['y'] + 55), 'W-MEBLE', lineweight=9)
        r.linia((wp['x'] - 55, wp['y'] + 55), (wp['x'] + 55, wp['y'] - 55), 'W-MEBLE', lineweight=9)
        r.tekst('WP1 (i=1%)', (wp['x'] + 100, wp['y']), 1.05, sc, 'ML', 'A-POSADZKA', gr=True, tlo=True)


def _draw_furniture_103(r, sc, detailed=True):
    x0, x1 = D.ZAB_W_X0, D.ZAB_W_X1

    # 1. Ciąg zabudowy zachodniej (R04 zlew + KS1, R01 pralka/suszarka, R02 zsyp WK-01, R03 szafa gosp.)
    r04 = D.MODULY_W['R04']
    r.wypelnij(box(x0, r04['y0'], x1, r04['y1']), (246, 242, 234) if detailed else (250, 249, 246), w='W-WYPELNIENIE')
    r.wielokat(box(x0, r04['y0'], x1, r04['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 15)
    # Pion KS1 w narożniku N-W (rewizja w R04!)
    ks = D.PION_KS1
    kx0, ky0, kx1, ky1 = ks['obudowa']
    r.wypelnij(box(kx0, ky0, kx1, ky1), (222, 220, 216), w='W-WYPELNIENIE')
    r.wielokat(box(kx0, ky0, kx1, ky1), 'A-SCIANA-WYKONCZ', lineweight=18)
    r.m.add_circle((ks['x'], ks['y']), 55, dxfattribs={'layer': 'S-KAN', 'lineweight': 20})
    if detailed:
        r.tekst('KS1', (ks['x'], ks['y'] - 85), 0.95, sc, 'TC', 'S-KAN', gr=True)
    # Komora zlewu BLANCO LEMIS 50×40 (x_os=12015, y_os=-5500)
    xc, yc = r04['x_komora_os'], r04['y_komora_os']
    r.wypelnij(box(xc - 200, yc - 250, xc + 200, yc + 250), (232, 236, 240), w='W-WYPELNIENIE')
    r.wielokat(box(xc - 200, yc - 250, xc + 200, yc + 250), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=20 if detailed else 13)
    r.m.add_circle((xc, yc), 22, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 13})
    r.m.add_circle((x0 + 55, yc), 20, dxfattribs={'layer': 'W-MEBLE' if detailed else 'A-PODKLAD', 'lineweight': 18})
    r.linia((x0 + 55, yc), (x0 + 205, yc), 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=18)
    if detailed:
        r.tekst('R04 ZG1', (xc, yc - 140), 1.05, sc, 'MC', 'W-MEBLE', gr=True)

    # R01: Słupek AGD Bosch Serie 8 (pralka + łącznik + suszarka)
    r01 = D.MODULY_W['R01']
    r.wypelnij(box(x0, r01['y0'], x1, r01['y1']), (240, 242, 245) if detailed else (250, 250, 250), w='W-WYPELNIENIE')
    r.wielokat(box(x0, r01['y0'], x1, r01['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 15)
    # Symbol drzwiczek pralki (otwierane na zewnątrz 55 cm!)
    if detailed:
        ym1 = (r01['y0'] + r01['y1']) / 2
        _mtekst(r, 'R01 Bosch\nPralka +\nSuszarka', ((x0 + x1) / 2, ym1), 1.05, sc, 'MC', 'W-MEBLE', gr=True)
        r.lam(_arc_pts(x1, r01['y1'] - 60, 520, 270, 355, 18), 'A-OTWIERANIE', zam=False, linetype='KRESKOWA', lineweight=9)

    # R02: Stacja zsypu WK-01 Ø300 (centrum y=-6755 vs WK-01 -6760!) + 2 wysuwane kosze segregacyjne
    r02 = D.MODULY_W['R02']
    r.wypelnij(box(x0, r02['y0'], x1, r02['y1']), (238, 228, 212) if detailed else (248, 246, 242), w='W-WYPELNIENIE')
    r.wielokat(box(x0, r02['y0'], x1, r02['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 15)
    zs = D.ZSYP_WK01
    r.m.add_circle((zs['x'], zs['y']), zs['d'] / 2, dxfattribs={'layer': 'K-STREFA', 'linetype': 'KRESKOWA', 'lineweight': 20})
    if detailed:
        _mtekst(r, 'R02 WK-01\nØ300 + kosze', ((x0 + x1) / 2, (r02['y0'] + r02['y1']) / 2), 1.0, sc, 'MC', 'W-ZABUDOWA', gr=True, tlo=True)

    # R03: Wysoka szafa gospodarcza 52 cm (odkurzacz GN5, mop, deska, suszarka)
    r03 = D.MODULY_W['R03']
    r.wypelnij(box(x0, r03['y0'], x1, r03['y1']), (234, 226, 214) if detailed else (248, 246, 242), w='W-WYPELNIENIE')
    r.wielokat(box(x0, r03['y0'], x1, r03['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 15)
    if detailed:
        r.linia((x0 + 20, (r03['y0'] + r03['y1']) / 2), (x1 - 20, (r03['y0'] + r03['y1']) / 2), 'W-FRONTY', linetype='KRESKOWA', lineweight=9)
        _mtekst(r, 'R03 Szafa\ngosp. 52', ((x0 + x1) / 2, (r03['y0'] + r03['y1']) / 2), 1.0, sc, 'MC', 'W-ZABUDOWA', gr=True)

    # 2. Rozdzielnica RPral na ścianie S (SW10, x=11700..12600, y=-8304..-8044) + łuki otwierania 2×43 cm!
    rp = D.RPRAL
    r.wypelnij(box(rp['x0'], rp['y0'], rp['x1'], rp['y1']), (228, 232, 238) if detailed else (240, 242, 246), w='W-WYPELNIENIE')
    r.wielokat(box(rp['x0'], rp['y0'], rp['x1'], rp['y1']), 'E-ROZDZIELNICA' if not detailed else 'W-ZABUDOWA', lineweight=28)
    r.tekst('RPral (Hager 90×25)', ((rp['x0'] + rp['x1']) / 2, (rp['y0'] + rp['y1']) / 2), 1.0, sc, 'MC', 'W-ZABUDOWA', gr=True)
    if detailed:
        # Łuki otwierania obu skrzydeł RPral (43 cm → 48,9 cm luzu do R03, >100° otwarcia!)
        r.lam(_arc_pts(rp['x0'] + 15, rp['y1'], rp['skrzydlo_w'], 0, 95, 18), 'A-OTWIERANIE', zam=False, linetype='KRESKOWA', lineweight=13)
        r.lam(_arc_pts(rp['x1'] - 15, rp['y1'], rp['skrzydlo_w'], 85, 180, 18), 'A-OTWIERANIE', zam=False, linetype='KRESKOWA', lineweight=13)

    # 3. Składany blat roboczy R06 na ścianie E (złożony 4 cm, rozłożony 45 cm przerywaną!)
    bs = D.BLAT_SKLADANY
    r.wypelnij(box(D.XE_G - 40, bs['y0'], D.XE_G, bs['y1']), (224, 200, 170), w='W-WYPELNIENIE')
    r.wielokat(box(D.XE_G - 40, bs['y0'], D.XE_G, bs['y1']), 'W-ZABUDOWA', lineweight=20)
    if detailed:
        r.wielokat(box(bs['x0'], bs['y0'], D.XE_G - 40, bs['y1']), 'A-NAD', linetype='KRESKOWA', lineweight=13)
        _mtekst(r, 'R06 Blat skład.\n95×45 (rozł.)\n+ reling +175', ((bs['x0'] + D.XE_G - 40) / 2, (bs['y0'] + bs['y1']) / 2), 0.92, sc, 'MC', 'W-ZABUDOWA', tlo=True)


def _draw_el_overlay_103(r, sc, mode='koord'):
    # Oprawy sufitowe Pr1a, Pr1b (h=2800 — bez sufitu podwieszanego!)
    for oid, (dx, dy) in (('Pr1a', (115, 0)), ('Pr1b', (115, 0))):
        p = D.PUNKTY_EL[oid]
        _sym_oprawa(r, p['x'], p['y'], sc)
        r.tekst(oid, (p['x'] + dx, p['y'] + dy), 1.25, sc, 'ML', 'O-OPRAWA', gr=True, tlo=True)

    # LED podszafkowy nad zlewem ZG1
    r.linia((11990, -5810), (11990, -5140), 'O-LED', lineweight=32)
    r.tekst('Pr-LED', (12055, -5220), 1.0, sc, 'ML', 'O-LED', gr=True, tlo=True)

    # Gniazda: GN3/GN4 (w szafce R04 obok słupka!), GN5 (w szafie R03), GN6 (nad blatem), GN54 (nad składanym blatem E)
    for gid, ang, (dx, dy) in (
        ('GN6',  0,   (175, 45)),
        ('GN3',  0,   (175, 45)),
        ('GN4',  0,   (175, -55)),
        ('GN5',  0,   (175, 0)),
        ('GN54', 180, (-175, 0)),
    ):
        p = D.PUNKTY_EL[gid]
        if gid == 'GN4':
            _sym_gniazdo(r, p['x'], p['y'] - 95, sc, angle_deg=ang)
            r.tekst(gid, (p['x'] + dx, p['y'] - 95 + dy), 1.0, sc, 'ML', 'E-GNIAZDO', gr=True, tlo=True)
        else:
            _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=ang)
            r.tekst(gid, (p['x'] + dx, p['y'] + dy), 1.0, sc, 'ML' if ang == 0 else 'MR', 'E-GNIAZDO', gr=True, tlo=True)

    # Sterowanie: KL-1.03, CZ1, TS03+TH01, ZA01, KT02
    kl = D.PUNKTY_EL['KL-1.03']
    _sym_lacznik(r, kl['x'], kl['y'], sc, klaw=2, angle_deg=90)
    r.tekst('KL-1.03', (kl['x'] + 40, kl['y'] + 120), 1.0, sc, 'BL', 'E-STEROWANIE', gr=True, tlo=True)
    cz = D.PUNKTY_EL['CZ1']
    _sym_czujnik(r, cz['x'], cz['y'], sc, code='CZ')
    r.tekst('CZ1', (cz['x'] + 95, cz['y']), 1.15, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
    ts = D.PUNKTY_EL['TS03']
    _sym_czujnik(r, ts['x'] - 55, ts['y'], sc, code='TS')
    r.tekst('TS03+TH01', (ts['x'] - 135, ts['y']), 1.0, sc, 'MR', 'T-AUTOMATYKA', gr=True, tlo=True)
    za = D.PUNKTY_EL['ZA01']
    _sym_czujnik(r, za['x'], za['y'], sc, code='ZA', layer='T-SSWIN')
    r.tekst('ZA01', (za['x'] + 85, za['y']), 1.0, sc, 'ML', 'T-SSWIN', gr=True, tlo=True)
    if mode == 'koord':
        _sym_wywiew(r, D.WENT['x'], D.WENT['y'], sc)
        r.tekst('W-1.03', (D.WENT['x'] - 100, D.WENT['y']), 1.1, sc, 'MR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: F-1.03_01_Rzut (W1)
def build_rzut_103():
    sc = 20
    r = Rys(
        'A2', 'F-1.03-01',
        '1.03 Pralnia — Projekt funkcjonalny, posadzka i koordynacja (Wersja 1)',
        'Skala 1:20 • Ciąg W 64 cm (120,5 cm przejścia!) • 100% odsłonięte okno O3-1.03 • zlicowane CO02 i RPral • zsyp WK-01 z PD10',
        'Architektura wnętrz — funkcja 2D', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W1',
    )
    r.rzutnia(22, 68, 286, 330, (12660, -6600), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_103(r, sc, detailed=True)
    _draw_furniture_103(r, sc, detailed=True)
    _draw_el_overlay_103(r, sc, mode='koord')

    _draw_view_marker(r, 12720, -6600, -1, 0, 'A', sc)
    _draw_view_marker(r, 13080, -6600, 1, 0, 'B', sc)
    _draw_view_marker(r, 12550, -7650, 0, -1, 'C', sc)
    _draw_view_marker(r, 12850, -5200, 0, 1, 'D', sc)

    W = r.wymiary
    W([D.XW_G, D.ZAB_W_X1, D.OKNO['x0'], D.OKNO['x1'], D.XE_G, D.XE], -4340, sc, 'x', -4660, 'mm', strona=1)
    W([D.XW, D.XE], -4120, sc, 'x', -4660, 'mm', strona=1)
    W([D.YS_G, D.RPRAL['y1'], D.MODULY_W['R03']['y0'], D.MODULY_W['R02']['y0'], D.MODULY_W['R01']['y0'], D.MODULY_W['R04']['y0'], D.YN_G], 11260, sc, 'y', 11540, 'mm', strona=1)
    W([D.YS_G, D.YN_G], 11040, sc, 'y', 11540, 'mm', strona=1)
    W([D.YS_G, D.CO02_SZAFKA['y0'], D.CO02_SZAFKA['y1'], D.BLAT_SKLADANY['y0'], D.BLAT_SKLADANY['y1'], D.YN_G], 14080, sc, 'y', 13900, 'mm', strona=-1)

    r.linia((D.ZAB_W_X1 + 20, -6800), (D.XE_G - 20, -6800), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('120,5 cm przejścia!', (12920, -6740), 1.15, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    r.linia((12050, D.RPRAL['y1'] + 15), (12050, D.MODULY_W['R03']['y0'] - 15), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('49 cm', (12100, -7800), 1.0, sc, 'ML', 'K-STREFA', gr=True, tlo=True)

    tab_meb = [
        ('R00/R04', '92×64×280', 'Zlew gosp. BLANCO LEMIS 50×40 (stal szczotk.) + bateria z wyciąganą wylewką przy pionie KS1 (0,6 m podejście!) + rewizja KS1 + przyłącza PR1/GN3/GN4 + szafka górna z LED i relingiem'),
        ('R01', '64×64×280', 'Słupek AGD Bosch Serie 8: pralka + wysuwny łącznik na kosz + suszarka bębnowa + szafka górna do +280 cm + czujnik zalania ZA01 w cokole'),
        ('R02', '56×64×280', 'Stacja odbioru zsypu WK-01 Ø300 (PD10 oś 11920, -6760): 2 wysuwane kosze segregacyjne pod wylotem + płytsza szafka 24 cm na detergenty przed wyciszoną rurą'),
        ('R03', '52×64×280', 'Wysoka szafa gospodarcza: ładowarka odkurzacza pionowego GN5, mop/wiadro, składana deska do prasowania, rozkładana suszarka, półki (+49 cm luzu do RPral!)'),
        ('R05/CO02', '12,5×339×280', 'Ciągła przedścianka GK H2 125 mm na nośnej SW11 (BEZ KUCIA!) ze zlicowaną lakierowaną szafką rozdzielacza CO02 (13 obw.) + listwą LS02 (100% dostępu!)'),
        ('R06', '95×45 (złoż. 4)', 'Składany ścienny blat dębowy do prasowania/składania (h+90) w świetle okna O3 + reling stal szczotk. na koszule (h+175) + gniazdo żelazka GN54'),
        ('RPral', '90×26×280', 'Rozdzielnica Hager Univers 900×2000×250 (na cokole +30 cm) w zlicowanej zabudowie na nośnej SW10 z kratkami wentylacji (2 skrzydła 43 cm, otwarcie >100°)'),
    ]
    y_t = r.tabela(
        316, 396,
        [('ID', 18), ('Wym. [cm]', 28), ('Wyposażenie, materiały i koordynacja techniczna (W1)', 222)],
        tab_meb, h=1.65, pad=0.62, tytul='ZESTAWIENIE WYPOSAŻENIA I ZABUDÓW — 1.03 PRALNIA (W1)',
    )

    tab_erg = [
        ('Światło i wysokość', '197 × 339 cm (6,68 m²; 184,5 cm po przedściance GK E), wysokość pełna 280 cm (BEZ sufitu podwieszanego!)'),
        ('Komunikacja i okno O3', '120,5 cm czystego przejścia przed całą zabudową W! Okno FIX O3-1.03 (80×230) w 100% odsłonięte — pełne światło dzienne'),
        ('Dostęp serwisowy RPral/CO02', 'RPral: +49 cm do boku R03 → skrzydła 43 cm otwierają się >100°! CO02/LS02: 120,5 cm wolnej przestrzeni przed szafką!'),
        ('Bezpieczeństwo woda↔prąd', 'Zlew ZG1 i pralka PR1 na północy (220–290 cm od RPral!); RPral na cokole +30 cm; wpust WP1 w strefie mokrej + ZA01 → W7'),
        ('Prasowanie i składanie', 'Składany blat R06 (95×45) przy oknie + miejsce na pełne rozłożenie deski do prasowania (120×40) w świetle 120,5 cm!'),
    ]
    y_t2 = r.tabela(
        316, y_t - 5,
        [('Kryterium ergonomii', 52), ('Wartość zweryfikowana (W1)', 216)],
        tab_erg, h=1.65, pad=0.60, tytul='ANALIZA ERGONOMII, SERWISU I BEZPIECZEŃSTWA',
    )

    uw = (
        'KLUCZOWE WYTYCZNE WYKONAWCZE I ZGODY (1.03 W1):\n'
        '• ZAKAZ KUCIA ścian nośnych SW11 (E) i SW10 (S)! CO02/LS02 wpuszczone w przedściankę GK H2 125 mm; RPral w zlicowanej szafie natynkowej 260 mm z wentylacją.\n'
        '• Zsyp prania WK-01 Ø300 (oś X=11920, Y=-6760 wg PD10) wymaga pisemnej zgody konstruktora (WK-01) na otwór w stropie żelbetowym przed wylaniem/wykuciem.\n'
        '• Gniazda GN3 (pralka) i GN4 (suszarka) + zawór pralki PR1 umieszczone w bocznej strefie szafki zlewowej R04 — serwis bez wysuwania 130 kg słupka AGD!\n'
        '• Potwierdzić u konstruktora (Q-K2 / R-B02) grubość ściany działowej SW09 = 12 cm (wg PW K i W01).'
    )
    r.pakapit(uw, 316, y_t2 - 4, 268, 1.62)

    r.pt('NAKŁADKA KOORDYNACYJNA INSTALACJI (W1):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawy sufitowe natynkowe LED IP44 (+2,80 m): Pr1a, Pr1b + LED podszafkowy Pr-LED nad zlewem', 22, 49),
        ('E-GNIAZDO', 'GN3 (pralka Q05), GN4 (suszarka Q06), GN5 (odkurzacz w R03), GN6 (2× blat), GN54 (żelazko R06)', 22, 42),
        ('E-STEROWANIE', 'CZ1 (obecność sufit), KL-1.03 (przycisk), TS03+TH01 (CO+BOOST), ZA01 (zalanie → W7), KT02 (okno)', 22, 35),
        ('S-WENTYLACJA', 'Wywiew W-1.03 (50/90 m³/h z TH01), pion KS1 Ø110, wpust WP1 (i=1%), zsyp WK-01 Ø300', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.60)

    out_path = OUT_DXF / 'F-1.03_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: F-1.03_02_Rozwiniecia + przekroje CO02/RPral
def build_rozwiniecia_103():
    sc = 20
    r = Rys(
        'A2', 'F-1.03-02',
        '1.03 Pralnia — Rozwinięcia 4 ścian A/B/C/D, wnętrza szaf oraz przekroje montażowe CO02 i RPral (W1)',
        'Skala 1:20 • Pełna wys. +2,80 m (BEZ sufitu podwiesz.) • otwarte wnętrza R02 (zsyp WK-01) i R03 • przekroje CO02 (125 mm) i RPral (260 mm)',
        'Architektura wnętrz — rozwinięcia i detale', '1:20', m,
        stadium='BRAMKA 1 — ROZWINIĘCIA I PRZEKROJE W1',
    )
    r.rzutnia(18, 63, 560, 329, (3420, 3450), sc)
    r.podzialka(24, 24, sc, 2)

    def _ramka(ox, oz, w, tytul):
        r.wypelnij(box(ox, oz, ox + w, oz + D.H), (250, 249, 246), w='W-WYPELNIENIE')
        r.linia((ox - 160, oz), (ox + w + 160, oz), 'A-SCIANA-PRZEKROJ', lineweight=40)
        r.wielokat(box(ox, oz, ox + w, oz + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
        _draw_rzedna(r, ox - 110, oz, 0.0, sc, side=-1)
        _draw_rzedna(r, ox - 110, oz + D.H, 2.80, sc, side=-1)
        r.tekst(tytul, (ox + w / 2, oz + D.H + 145), 1.85, sc, 'BC', 'X-OPISY', gr=True, tlo=True)

    # ---- WIDOK A: ŚCIANA W (SW09 — ciąg zabudowy R04/KS1 + R01 Bosch + R02 WK-01 + R03 Szafa gosp. + bok RPral!) ----
    oxA, ozA = 0, 3720
    wA = D.YN_G - D.YS_G  # 3389 mm

    def y_to_uA(y):
        return oxA + (y - D.YS_G)  # od lewej (S = -8304, RPral) do prawej (N = -4915, zlew/KS1)!

    _ramka(oxA, ozA, wA, 'WIDOK A — ŚCIANA W SW09 (CIĄG ZABUDOWY + WNĘTRZA SZAF R02/R03/R04, ZSYP WK-01 Ø300)')
    # Bok zabudowy RPral po lewej (S: -8304..-8044)
    rp_u1 = y_to_uA(D.RPRAL['y1'])
    r.wypelnij(box(oxA, ozA, rp_u1, ozA + D.H), (230, 232, 236), w='W-WYPELNIENIE')
    r.wielokat(box(oxA, ozA, rp_u1, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    r.tekst('Bok RPral', (oxA + 130, ozA + 1400), 1.0, sc, 'MC', 'W-ZABUDOWA', rot=90)

    # R03: Szafa gospodarcza 52 cm (wnętrze: odkurzacz GN5 + mop + deska do prasowania + 3 górne półki!)
    r03 = D.MODULY_W['R03']
    u30, u31 = y_to_uA(r03['y0']), y_to_uA(r03['y1'])
    r.wypelnij(box(u30, ozA, u31, ozA + D.H), (242, 236, 226), w='W-WYPELNIENIE')
    r.wielokat(box(u30, ozA, u31, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    r.linia(((u30 + u31) / 2, ozA + 80), ((u30 + u31) / 2, ozA + 1850), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
    for pz in (1850, 2180, 2490):
        r.linia((u30 + 18, ozA + pz), (u31 - 18, ozA + pz), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
    _sym_gniazdo(r, (u30 + u31) / 2 - 100, ozA + 1200, sc, angle_deg=90)
    _mtekst(r, 'R03 Szafa 52\nOdkurzacz GN5\nMop • Deska\nPółki +185..280', ((u30 + u31) / 2, ozA + 1450), 0.95, sc, 'MC', 'W-ZABUDOWA', gr=True, tlo=True)

    # R02: Stacja zsypu WK-01 Ø300 (wyrzut z 2.03 + 2 wysuwane kosze segregacyjne + szafka 24 cm przed rurą!)
    r02 = D.MODULY_W['R02']
    u20, u21 = y_to_uA(r02['y0']), y_to_uA(r02['y1'])
    r.wypelnij(box(u20, ozA, u21, ozA + D.H), (246, 240, 228), w='W-WYPELNIENIE')
    r.wielokat(box(u20, ozA, u21, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    uzs = y_to_uA(D.ZSYP_WK01['y'])
    r.wielokat(box(uzs - 150, ozA + 920, uzs + 150, ozA + D.H), 'K-STREFA', linetype='KRESKOWA', lineweight=22)
    r.linia((u20, ozA + 900), (u21, ozA + 900), 'W-FRONTY', lineweight=22)
    r.linia(((u20 + u21) / 2, ozA + 80), ((u20 + u21) / 2, ozA + 880), 'W-FRONTY', linetype='KRESKOWA', lineweight=13)
    _mtekst(r, 'Rura zsypu\nWK-01 Ø300\n(z łaz. 2.03)\n+ szafka 24 cm', (uzs, ozA + 1850), 1.0, sc, 'MC', 'K-STREFA', gr=True, tlo=True)
    _mtekst(r, '2× wysuwane\nkosze cargo\n(jasne/ciemne)', ((u20 + u21) / 2, ozA + 480), 0.95, sc, 'MC', 'W-ZABUDOWA', gr=True, tlo=True)

    # R01: Słupek AGD Bosch Serie 8 (pralka + łącznik wysuwny + suszarka + szafka górna do +280!)
    r01 = D.MODULY_W['R01']
    u10, u11 = y_to_uA(r01['y0']), y_to_uA(r01['y1'])
    r.wypelnij(box(u10, ozA, u11, ozA + D.H), (238, 240, 244), w='W-WYPELNIENIE')
    r.wielokat(box(u10, ozA, u11, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    # Pralka i suszarka (bębny Ø440!)
    um1 = (u10 + u11) / 2
    r.wielokat(box(u10 + 20, ozA + r01['z_pralka0'], u11 - 20, ozA + r01['z_pralka1']), 'W-MEBLE', lineweight=22)
    r.m.add_circle((um1, ozA + 460), 215, dxfattribs={'layer': 'W-MEBLE', 'lineweight': 20})
    r.wielokat(box(u10 + 20, ozA + r01['z_lacznik0'], u11 - 20, ozA + r01['z_lacznik1']), 'W-ZABUDOWA', lineweight=18)
    r.wielokat(box(u10 + 20, ozA + r01['z_suszarka0'], u11 - 20, ozA + r01['z_suszarka1']), 'W-MEBLE', lineweight=22)
    r.m.add_circle((um1, ozA + 1370), 215, dxfattribs={'layer': 'W-MEBLE', 'lineweight': 20})
    r.linia((u10, ozA + r01['z_szafka_g0']), (u11, ozA + r01['z_szafka_g0']), 'W-FRONTY', lineweight=20)
    r.tekst('Pralka Bosch', (um1, ozA + 460), 0.95, sc, 'MC', 'W-MEBLE', gr=True)
    r.tekst('Suszarka Bosch', (um1, ozA + 1370), 0.95, sc, 'MC', 'W-MEBLE', gr=True)
    r.tekst('Szafka +184..280', (um1, ozA + 2320), 0.95, sc, 'MC', 'W-ZABUDOWA')

    # R04: Zlew gospodarczy ZG1 + blat 92 cm + szafka górna z LED + pion KS1 po prawej!
    r04 = D.MODULY_W['R04']
    u40, u41 = y_to_uA(r04['y0']), y_to_uA(r04['y1'])
    r.wypelnij(box(u40, ozA, u41, ozA + 900), (242, 236, 226), w='W-WYPELNIENIE')
    r.wielokat(box(u40, ozA, u41, ozA + 900), 'W-ZABUDOWA', lineweight=25)
    r.linia((u40, ozA + 868), (u41, ozA + 868), 'W-MEBLE', lineweight=22)
    r.wypelnij(box(u40, ozA + r04['z_szafka_g0'], u41, ozA + D.H), (242, 236, 226), w='W-WYPELNIENIE')
    r.wielokat(box(u40, ozA + r04['z_szafka_g0'], u41, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    r.linia((u40 + 20, ozA + r04['z_szafka_g0'] - 10), (u41 - 20, ozA + r04['z_szafka_g0'] - 10), 'O-LED', lineweight=35)
    r.tekst('LED Pr-LED (+152) + reling ociekowy', ((u40 + u41) / 2, ozA + 1455), 0.9, sc, 'TC', 'O-LED', gr=True, tlo=True)
    # Bateria ZG1 + gniazda GN6 (+112) + GN3/GN4 wewnątrz szafki przy lewej ściance!
    uzg = y_to_uA(r04['y_komora_os'])
    r.linia((uzg, ozA + 900), (uzg, ozA + 1180), 'S-WOD-ZW', lineweight=25)
    r.linia((uzg, ozA + 1180), (uzg - 80, ozA + 1180), 'S-WOD-ZW', lineweight=20)
    _sym_gniazdo(r, y_to_uA(D.PUNKTY_EL['GN6']['y']), ozA + 1120, sc, angle_deg=90)
    r.tekst('GN6 (2×)', (y_to_uA(D.PUNKTY_EL['GN6']['y']), ozA + 1230), 0.9, sc, 'BC', 'E-GNIAZDO', gr=True)
    _sym_gniazdo(r, u40 + 85, ozA + 500, sc, angle_deg=90)
    _sym_gniazdo(r, u40 + 85, ozA + 620, sc, angle_deg=90)
    _mtekst(r, 'GN3/GN4\n+ zawór PR1\n(w szafce!)', (u40 + 250, ozA + 540), 0.85, sc, 'ML', 'E-GNIAZDO', gr=True, tlo=True)
    # Pion KS1 po prawej (N)
    uks = y_to_uA(D.PION_KS1['obudowa'][1])
    r.wielokat(box(uks, ozA, u41, ozA + D.H), 'S-KAN', linetype='KRESKOWA', lineweight=18)
    r.tekst('KS1', ((uks + u41) / 2, ozA + 2150), 0.95, sc, 'MC', 'S-KAN', gr=True)
    r.wymiary([ozA, ozA + 900, ozA + 1520, ozA + 1836, ozA + D.H], oxA + wA + 150, sc, 'y', oxA + wA, 'mm', strona=-1)
    r.wymiary([oxA, rp_u1, u30, u20, u10, u40, u41], ozA - 180, sc, 'x', ozA, 'mm', strona=-1)

    # ---- WIDOK B: ŚCIANA E (Przedścianka GK 125 mm z CO02+LS02 + składany blat R06 + reling + TS03/TH01!) ----
    oxB, ozB = 4020, 3720
    wB = D.YN_G - D.YS_G

    def y_to_uB(y):
        return oxB + (D.YN_G - y)  # od lewej (N = -4915, okno O3) do prawej (S = -8304, drzwi D-1.03)!

    _ramka(oxB, ozB, wB, 'WIDOK B — ŚCIANA E SW11 (PRZEDŚCIANKA GK 125 MM: ZLICOWANA CO02+LS02, SKŁADANY BLAT R06)')
    # Składany blat R06 + reling na koszule (+175) + GN54 (+108)
    bs = D.BLAT_SKLADANY
    ub0, ub1 = y_to_uB(bs['y1']), y_to_uB(bs['y0'])
    r.wypelnij(box(ub0, ozB + 460, ub1, ozB + bs['z']), (230, 210, 182), w='W-WYPELNIENIE')
    r.wielokat(box(ub0, ozB + 460, ub1, ozB + bs['z']), 'W-ZABUDOWA', lineweight=22)
    _mtekst(r, 'R06 Składany blat dębowy\n95×45 cm (złożony gr. 4 cm)', ((ub0 + ub1) / 2, ozB + 690), 1.0, sc, 'MC', 'W-ZABUDOWA', gr=True)
    r.linia((ub0 + 25, ozB + bs['reling_z']), (ub1 - 25, ozB + bs['reling_z']), 'W-MEBLE', lineweight=30)
    r.tekst('Reling stal szczotk. na koszule (+175 cm)', ((ub0 + ub1) / 2, ozB + bs['reling_z'] + 85), 1.0, sc, 'BC', 'W-MEBLE', gr=True)
    _sym_gniazdo(r, y_to_uB(D.PUNKTY_EL['GN54']['y']), ozB + 1080, sc, angle_deg=90)
    r.tekst('GN54 żelazko (+108)', (y_to_uB(D.PUNKTY_EL['GN54']['y']), ozB + 1200), 1.0, sc, 'BC', 'E-GNIAZDO', gr=True)

    # Czujniki TS03 (+150) i TH01 (+158) w jednej linii pionowej!
    uts = y_to_uB(D.PUNKTY_EL['TS03']['y'])
    _sym_czujnik(r, uts, ozB + 1500, sc, code='TS')
    _sym_czujnik(r, uts, ozB + 1620, sc, code='TH')
    r.tekst('TS03+TH01', (uts, ozB + 1740), 0.95, sc, 'BC', 'T-AUTOMATYKA', gr=True)

    # Zlicowana szafka rozdzielacza CO02 (13 obw.) + listwa LS02 (+35..+110 cm)!
    co = D.CO02_SZAFKA
    uc0, uc1 = y_to_uB(co['y1']), y_to_uB(co['y0'])
    r.wypelnij(box(uc0, ozB + co['z0'], uc1, ozB + co['z1']), (242, 246, 250), w='W-WYPELNIENIE')
    r.wielokat(box(uc0, ozB + co['z0'], uc1, ozB + co['z1']), 'S-CO-ZAS', lineweight=25)
    # Belki rozdzielacza 13 obw. + listwa LS02
    r.wielokat(box(uc0 + 90, ozB + 950, uc1 - 90, ozB + 1060), 'T-AUTOMATYKA', lineweight=18)
    r.tekst('LS02 (8 stref 24V NO)', ((uc0 + uc1) / 2, ozB + 1005), 0.95, sc, 'MC', 'T-AUTOMATYKA', gr=True)
    r.linia((uc0 + 70, ozB + 780), (uc1 - 70, ozB + 780), 'S-CO-ZAS', lineweight=35)
    r.linia((uc0 + 70, ozB + 620), (uc1 - 70, ozB + 620), 'S-CO-POW', lineweight=35)
    for k in range(13):
        kx = uc0 + 110 + k * 78
        r.linia((kx, ozB + 350), (kx, ozB + 780), 'S-CO-ZAS', lineweight=13)
        r.linia((kx + 24, ozB + 350), (kx + 24, ozB + 620), 'S-CO-POW', lineweight=13)
    _mtekst(r, 'Szafka CO02 (115×75×12,5 cm)\n12 obw. czynnych + 1 rez. (po 1.05)', ((uc0 + uc1) / 2, ozB + 1230), 1.0, sc, 'BC', 'S-CO-ZAS', gr=True, tlo=True)
    r.wymiary([ozB, ozB + 350, ozB + 900, ozB + 1100, ozB + 1750, ozB + D.H], oxB + wB + 150, sc, 'y', oxB + wB, 'mm', strona=-1)
    r.wymiary([oxB, ub0, ub1, uc0, uc1, oxB + wB], ozB - 180, sc, 'x', ozB, 'mm', strona=-1)

    # ---- WIDOK C: ŚCIANA S (SW10 — Rozdzielnica RPral z 6 szynami DIN + wentylacją + drzwi D-1.03!) ----
    oxC, ozC = 0, 390
    wC = D.XE_G - D.XW_G  # 1845 mm

    def x_to_uC(x):
        return oxC + (D.XE_G - x)  # patrząc na S: po lewej E (D-1.03), po prawej W (RPral)!

    _ramka(oxC, ozC, wC, 'WIDOK C — ŚCIANA S SW10 (ROZDZIELNICA RPRAL HAGER 90×200×25 + DRZWI D-1.03)')
    # Drzwi D-1.03 po lewej
    dr = D.DRZWI
    ud0, ud1 = max(oxC, x_to_uC(dr['x1'])), x_to_uC(dr['x0'])
    r.wypelnij(box(ud0, ozC, ud1, ozC + 2080), (242, 238, 232), w='W-WYPELNIENIE')
    r.wielokat(box(ud0, ozC, ud1, ozC + 2080), 'A-STOLARKA', lineweight=30)
    r.tekst('D-1.03 80×205', ((ud0 + ud1) / 2, ozC + 1080), 1.25, sc, 'MC', 'A-STOLARKA', gr=True)
    # Zabudowa rozdzielnicy RPral po prawej (900 mm szer., wys. 2800 mm, szafa Hager +300..+2300 + kratki went.!)
    rp = D.RPRAL
    ur0, ur1 = x_to_uC(rp['x1']), x_to_uC(rp['x0'])
    r.wypelnij(box(ur0, ozC, ur1, ozC + D.H), (236, 238, 242), w='W-WYPELNIENIE')
    r.wielokat(box(ur0, ozC, ur1, ozC + D.H), 'W-ZABUDOWA', lineweight=25)
    # Dolna i górna kratka wentylacyjna (odprowadzanie ciepła PS24 + BoneIO!)
    r.wypelnij(box(ur0 + 80, ozC + 120, ur1 - 80, ozC + 220), (195, 200, 208), w='W-WYPELNIENIE')
    r.wielokat(box(ur0 + 80, ozC + 120, ur1 - 80, ozC + 220), 'S-WENTYLACJA', lineweight=18)
    r.tekst('Kratka went. dół', ((ur0 + ur1) / 2, ozC + 170), 0.85, sc, 'MC', 'S-WENTYLACJA')
    r.wypelnij(box(ur0 + 80, ozC + 2520, ur1 - 80, ozC + 2640), (195, 200, 208), w='W-WYPELNIENIE')
    r.wielokat(box(ur0 + 80, ozC + 2520, ur1 - 80, ozC + 2640), 'S-WENTYLACJA', lineweight=18)
    r.tekst('Kratka went. góra', ((ur0 + ur1) / 2, ozC + 2580), 0.85, sc, 'MC', 'S-WENTYLACJA')
    # Wnętrze szafy Hager Univers (+300..+2300) — 6 szyn DIN opisanych!
    r.wielokat(box(ur0 + 25, ozC + 300, ur1 - 25, ozC + 2300), 'E-ROZDZIELNICA', lineweight=25)
    szyny = [
        (2120, 'S1: FR, SPD T2, RCD A 30mA, Q01–Q16'),
        (1820, 'S2: RPral/IO1 (32×10A, rez. 72%) + SW-DIN'),
        (1520, 'S3: RPral/IO2 (32×10A, rez. 59%) + GW-RS485'),
        (1220, 'S4: RPral/IO3 (32×10A, rez. 72%) + K-B2'),
        (920,  'S5: PWM1 (37,5%) + PWM2 (37,5%) + DIM1 (50%)'),
        (560,  'S6: PS24 10A + DC-UPS + Aku 7Ah + listwy ZAC'),
    ]
    for sz_z, opis in szyny:
        r.wielokat(box(ur0 + 55, ozC + sz_z - 55, ur1 - 55, ozC + sz_z + 55), 'E-ROZDZIELNICA', lineweight=15)
        r.tekst(opis, ((ur0 + ur1) / 2, ozC + sz_z), 0.82, sc, 'MC', 'E-ROZDZIELNICA', gr=True)
    _sym_lacznik(r, ur0 - 35, ozC + 1050, sc, klaw=2, angle_deg=90)
    r.wymiary([ozC, ozC + 300, ozC + 2080, ozC + 2300, ozC + D.H], oxC + wC + 150, sc, 'y', oxC + wC, 'mm', strona=-1)
    r.wymiary([oxC, ud1, ur0, ur1, oxC + wC], ozC - 180, sc, 'x', ozC, 'mm', strona=-1)

    # ---- WIDOK D: ŚCIANA N (SZ14 — 100% odsłonięte okno O3-1.03!) + PRZEKROJE MONTAŻOWE CO02 i RPral! ----
    oxD, ozD = 2650, 390
    wD = D.XE_G - D.XW_G
    _ramka(oxD, ozD, wD, 'WIDOK D — ŚCIANA N SZ14 (OKNO O3-1.03 100% ODSŁONIĘTE + ZABUDOWA W)')
    # Bok zabudowy W po lewej (640 mm)
    r.wypelnij(box(oxD, ozD, oxD + 640, ozD + 900), (242, 236, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxD, ozD, oxD + 640, ozD + 900), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxD, ozD + 1520, oxD + 380, ozD + D.H), (242, 236, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxD, ozD + 1520, oxD + 380, ozD + D.H), 'W-ZABUDOWA', lineweight=22)
    r.wielokat(box(oxD, ozD, oxD + 355, ozD + D.H), 'S-KAN', linetype='KRESKOWA', lineweight=18)
    r.tekst('Pion KS1', (oxD + 175, ozD + 1220), 0.95, sc, 'MC', 'S-KAN', gr=True)
    # Okno FIX O3-1.03 (100% wolne od podłogi do +2300!)
    ok0, ok1 = oxD + (D.OKNO['x0'] - D.XW_G), oxD + (D.OKNO['x1'] - D.XW_G)
    r.wypelnij(box(ok0, ozD, ok1, ozD + 2300), (222, 240, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ok0, ozD, ok1, ozD + 2300), 'A-STOLARKA', lineweight=30)
    _mtekst(r, 'O3-1.03 80×230 FIX\n(100% odsłonięte!\nZero zasłaniania meblami)', ((ok0 + ok1) / 2, ozD + 1150), 1.05, sc, 'MC', 'A-STOLARKA', gr=True)
    r.wymiary([oxD, oxD + 640, ok0, ok1, oxD + wD], ozD - 180, sc, 'x', ozD, 'mm', strona=-1)

    # ---- PRZEKROJE MONTAŻOWE (E: CO02 w przedściance GK 125 mm; F: RPral 260 mm na nośnej SW10!) ----
    oxP, ozP = 5150, 390
    r.tekst('DETAL E: PRZEKRÓJ CO02/LS02 (125 mm GK)', (oxP + 550, ozP + D.H + 85), 1.45, sc, 'BC', 'X-OPISY', gr=True, tlo=True)
    # Mur nośny SW11 (240 mm) + przedścianka GK (125 mm) + szafka CO02 (gł. 120 mm) + promień gięcia PEX od dołu!
    r.wypelnij(box(oxP + 500, ozP, oxP + 740, ozP + D.H), (236, 234, 230), w='W-WYPELNIENIE')
    r.kreskuj(box(oxP + 500, ozP, oxP + 740, ozP + D.H), 'SILIKAT', sc)
    r.wielokat(box(oxP + 500, ozP, oxP + 740, ozP + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
    r.tekst('SW11 NOŚNA 24 cm (ZAKAZ KUCIA!)', (oxP + 620, ozP + 1650), 0.95, sc, 'MC', 'X-OPISY', rot=90, gr=True)
    r.wypelnij(box(oxP + 375, ozP, oxP + 500, ozP + D.H), (226, 230, 226), w='W-WYPELNIENIE')
    r.wielokat(box(oxP + 375, ozP, oxP + 500, ozP + D.H), 'A-SCIANA-WYKONCZ', lineweight=22)
    r.wypelnij(box(oxP + 380, ozP + 350, oxP + 495, ozP + 1100), (248, 250, 252), w='W-WYPELNIENIE')
    r.wielokat(box(oxP + 380, ozP + 350, oxP + 495, ozP + 1100), 'S-CO-ZAS', lineweight=25)
    # Rura PEX z posadzki z promieniem gięcia R≥80 mm!
    r.lam(_fillet_poly([(oxP + 120, ozP - 50), (oxP + 435, ozP - 50), (oxP + 435, ozP + 760)], 65.0), 'S-CO-ZAS', zam=False, lineweight=28)
    _mtekst(r, 'Przedścianka\nGK H2 125 mm\n(CO02+LS02\n+ gięcie PEX\nR≥80 mm)', (oxP + 120, ozP + 750), 0.9, sc, 'MC', 'S-CO-ZAS', gr=True, tlo=True)
    r.wymiary([oxP + 375, oxP + 500, oxP + 740], ozP - 180, sc, 'x', ozP, 'mm', strona=-1)

    oxR = 6350
    r.tekst('DETAL F: PRZEKRÓJ RPRAL (260 mm)', (oxR + 480, ozP + D.H + 85), 1.45, sc, 'BC', 'X-OPISY', gr=True, tlo=True)
    r.wypelnij(box(oxR + 500, ozP, oxR + 740, ozP + D.H), (236, 234, 230), w='W-WYPELNIENIE')
    r.kreskuj(box(oxR + 500, ozP, oxR + 740, ozP + D.H), 'SILIKAT', sc)
    r.wielokat(box(oxR + 500, ozP, oxR + 740, ozP + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
    r.tekst('SW10 NOŚNA 24 cm (ZAKAZ KUCIA!)', (oxR + 620, ozP + 1650), 0.95, sc, 'MC', 'X-OPISY', rot=90, gr=True)
    r.wypelnij(box(oxR + 240, ozP, oxR + 500, ozP + D.H), (236, 238, 242), w='W-WYPELNIENIE')
    r.wielokat(box(oxR + 240, ozP, oxR + 500, ozP + D.H), 'W-ZABUDOWA', lineweight=22)
    r.wielokat(box(oxR + 255, ozP + 300, oxR + 495, ozP + 2300), 'E-ROZDZIELNICA', lineweight=25)
    _mtekst(r, 'Zabudowa\n260 mm\nHager Univers\n+ cokół 30 cm\n+ wentylacja\ndół/góra', (oxR + 10, ozP + 1250), 0.9, sc, 'MC', 'E-ROZDZIELNICA', gr=True, tlo=True)
    r.wymiary([oxR + 240, oxR + 500, oxR + 740], ozP - 180, sc, 'x', ozP, 'mm', strona=-1)

    out_path = OUT_DXF / 'F-1.03_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3: IE-1.03 Elektryka i Smart Home (W1)
def build_elektryka_103():
    sc = 20
    r = Rys(
        'A2', 'IE-1.03',
        '1.03 Pralnia — Instalacja elektryczna, podrozdzielnica RPral (BoneIO) i Smart Home (W1)',
        'Skala 1:20 • Rozdzielnica RPral (Hager 90×200×25, rezerwy ≥37,5%) • GN3/GN4 obok słupka • bezp. 220 cm od wody • TH01 BOOST',
        'Instalacje elektryczne i Smart Home', '1:20', m,
        stadium='BRAMKA 3 — ELEKTRYKA / SMART HOME W1',
    )
    r.rzutnia(22, 68, 286, 330, (12660, -6600), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_103(r, sc, detailed=False)
    _draw_furniture_103(r, sc, detailed=False)

    # Strefa serwisowa przed RPral (min. 80 cm wolne!)
    rp = D.RPRAL
    r.wypelnij(box(rp['x0'], rp['y1'], rp['x1'], rp['y1'] + 800), (235, 244, 255), w='W-WYPELNIENIE')
    r.wielokat(box(rp['x0'], rp['y1'], rp['x1'], rp['y1'] + 800), 'E-ROZDZIELNICA', linetype='KRESKOWA', lineweight=18)
    r.tekst('STREFA SERWISOWA RPral (≥80 cm)', ((rp['x0'] + rp['x1']) / 2, rp['y1'] + 320), 0.95, sc, 'MC', 'E-ROZDZIELNICA', gr=True, tlo=True)

    # Trasa magistrali RS-485 C430 + zasilania LS02 z RPral do szafki CO02!
    r.lam([(12150, -8044), (12150, -7680), (13520, -7680), (13520, -6725)], 'T-AUTOMATYKA', zam=False, lineweight=22)
    r.tekst('C430 RS-485 + Q15 → LS02', (12850, -7740), 0.95, sc, 'TC', 'T-AUTOMATYKA', gr=True, tlo=True)

    _draw_el_overlay_103(r, sc, mode='elektryka')

    W = r.wymiary
    W([D.XW_G, 11990, 12150, 12615, 12880, D.XE_G], -4340, sc, 'x', -4660, 'mm', strona=1)
    W([D.YS_G, -8044, -7280, -7000, -6725, -6280, -6050, -5780, -5550, -5100, D.YN_G], 11260, sc, 'y', 11540, 'mm', strona=1)

    order = [
        'Pr1a', 'Pr1b', 'Pr-LED', 'CZ1', 'KL-1.03',
        'GN3', 'GN4', 'GN5', 'GN6', 'GN54',
        'TS03', 'TH01', 'TP07', 'CO02', 'LS02',
        'PS24-RPral', 'UP-RPral', 'ZRZUT-RPral', 'C430', 'KT02', 'ZA01',
    ]
    rows = []
    for pid in order:
        p = D.PUNKTY_EL[pid]
        ht = 'sufit +280' if p['z'] >= D.H - 10 else f"+{p['z']}"
        rows.append((pid, ht, p['obw'], p['kan'], p['opis']))
    y_t = r.tabela(
        316, 396,
        [('ID', 20), ('h [mm]', 16), ('Obwód / zas.', 22), ('Kanał / moduł', 28), ('Funkcja, zabezpieczenie i lokalizacja (W1)', 182)],
        rows, h=1.44, pad=0.40, tytul='ZESTAWIENIE OBWODÓW, MODUŁÓW BONEIO I PUNKTÓW — 1.03 PRALNIA (W1)',
    )

    uw = (
        'WYTYCZNE WYKONAWCZE ELEKTRYKI I ROZDZIELNICY RPRAL (W1):\n'
        '1. Podrozdzielnica RPral (Hager Univers 900×2000×250, natynkowa w zlicowanej zabudowie na nośnej SW10, cokół +30 cm + kratki went.): '
        'RPral/IO1 (71,9% rez.), IO2 (59,4%), IO3 (71,9%), PWM1 (37,5%), PWM2 (37,5%), DIM1 (50%), PS24 10A + DC-UPS 7Ah, SW-DIN RSTP.\n'
        '2. Bezpieczeństwo elektryka ↔ woda: zlew ZG1 i pralka PR1 na północy (220–290 cm od RPral!); wszystkie obwody gniazd i światła na RCD typu A 30 mA.\n'
        '3. Gniazda wydzielone GN3 (pralka Q05 16A) i GN4 (suszarka Q06 16A) w bocznej strefie szafki zlewowej R04 (IP44) — łatwe odłączenie bez wysuwania AGD!\n'
        '4. Wymagane pomiary powykonawcze PN-HD 60364-6: pętla zwarcia, RCD, izolacja, ciągłość PE. Podpisuje projektant i sprawdzający z uprawnieniami.'
    )
    r.pakapit(uw, 316, y_t - 4, 268, 1.54)

    r.pt('LEGENDA WARSTW ELEKTRYCZNYCH I SMART HOME (W1):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('E-ROZDZIELNICA', 'RPral (Hager Univers 90×200×25, cokół +30 cm) + strefa serwisowa ≥80 cm przed drzwiczkami', 22, 49),
        ('O-OPRAWA', 'Oprawy LED IP44 (+2,80 m): Pr1a, Pr1b + LED podszafkowy Pr-LED nad zlewem ZG1', 22, 42),
        ('E-GNIAZDO', 'GN3/GN4 (w szafce R04 obok AGD), GN5 (w R03), GN6 (2× blat), GN54 (żelazko R06)', 22, 35),
        ('T-AUTOMATYKA', 'CZ1 (obecność), KL-1.03, TS03+TH01 (auto-BOOST W-1.03), C430 RS-485 → LS02, ZA01 → W7', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.60)

    out_path = OUT_DXF / 'IE-1.03_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 4: IS-1.03 Sanitarne, CO i Wentylacja (W1)
def build_sanitarne_103():
    sc = 20
    r = Rys(
        'A2', 'IS-1.03',
        '1.03 Pralnia — Instalacje sanitarne, ślimak podłogowy CO02.02, rozdzielacz CO02 i W-1.03 (W1)',
        'Skala 1:20 • Krótkie WOD-KAN do KS1 (0,6–1,5 m!) • ślimak CO02.02 + wiązka 12 pętli do CO02 • W-1.03 (TH01 BOOST) • zsyp WK-01',
        'Instalacje sanitarne, CO i wentylacja', '1:20', m,
        stadium='BRAMKA 3 — SANITARNE / CO / WENTYLACJA W1',
    )
    r.rzutnia(22, 68, 286, 330, (12660, -6600), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_103(r, sc, detailed=False)
    _draw_furniture_103(r, sc, detailed=False)

    # 1. Ślimak podłogowy CO02.02 (T=150 mm, PEX 16×2, cała otwarta posadzka przejścia 120,5 cm, 0 rur pod zabudową i RPral!)
    x0c, y0c, x1c, y1c = D.CO_PODLOGOWE['strefa_rect']
    zas, powr = _bifilar_rect(x0c, y0c, x1c, y1c, 130)
    dob_z = _fillet_poly([(13520, -6600), (x1c, -6600), (x1c, y1c)] + zas, radius=45.0)
    dob_p = _fillet_poly(powr + [(x1c, y1c - 130), (13520, -6720)], radius=45.0)
    r.lam(dob_z, 'S-CO-ZAS', zam=False, lineweight=22)
    r.lam(dob_p, 'S-CO-POW', zam=False, lineweight=18)
    _mtekst(r, 'CO02.02 ŚLIMAK T=150\n3,45 m², L≈28,5 m, Q=155 W\n(bez rur pod R01–R04 i RPral)', (12920, -5620), 1.05, sc, 'MC', 'S-CO-ZAS', gr=True, tlo=True)
    # Wiązka rur 11 pozostałych pętli CO02 wychodzących w peszlach przez próg D-1.03 na korytarz 1.02!
    r.lam([(13520, -6950), (13150, -6950), (13150, -8600)], 'S-CO-ZAS', zam=False, linetype='KRESKOWA', lineweight=28)
    r.lam([(13520, -7080), (13020, -7080), (13020, -8600)], 'S-CO-POW', zam=False, linetype='KRESKOWA', lineweight=24)
    r.tekst('Wiązka 11 pętli CO02 (peszle → 1.02)', (13100, -8050), 0.92, sc, 'MC', 'S-CO-ZAS', tlo=True, rot=90)
    # Czujnik podłogowy TP07
    tp = D.PUNKTY_EL['TP07']
    r.linia((D.XE_G, -6050), (tp['x'], tp['y']), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.m.add_circle((tp['x'], tp['y']), 32, dxfattribs={'layer': 'T-AUTOMATYKA', 'lineweight': 20})
    r.tekst('TP07 (NTC)', (tp['x'] - 60, tp['y'] - 80), 1.0, sc, 'TR', 'T-AUTOMATYKA', gr=True, tlo=True)

    # 2. Krótkie trasy WOD-KAN przy pionie KS1 (11900, -5000): ZG1 (0,6 m), PR1 (0,9 m), WP1 (1,5 m) + wyjście KS-ZB!
    r.lam([(11900, -5000), (11900, -4550)], 'S-KAN', zam=False, lineweight=45)
    r.tekst('KS-ZB DN110 → zbiornik', (11900, -4500), 1.0, sc, 'BC', 'S-KAN', gr=True, tlo=True)
    r.lam([(11900, -5000), (11760, -5500)], 'S-KAN', zam=False, lineweight=30)
    r.lam([(11760, -5500), (11760, -5800)], 'S-KAN', zam=False, lineweight=28)
    r.lam([(11900, -5000), (12820, -6150)], 'S-KAN', zam=False, lineweight=32)
    r.m.add_circle((D.WPUST_WP1['x'], D.WPUST_WP1['y']), 55, dxfattribs={'layer': 'S-KAN', 'lineweight': 22})
    r.tekst('WP1 DN50 i=2%', (12820, -6260), 0.95, sc, 'TC', 'S-KAN', gr=True, tlo=True)
    r.tekst('ZG1 DN50 (0,6m)', (11820, -5450), 0.92, sc, 'ML', 'S-KAN', gr=True, tlo=True)
    r.tekst('PR1 DN50 (0,9m)', (11820, -5820), 0.92, sc, 'ML', 'S-KAN', gr=True, tlo=True)

    # Trasy ZW/CWU w ścianie W (z magistrali od 1.02)
    r.lam([(12820, -8600), (12820, -7600), (11710, -7600), (11710, -5500)], 'S-WOD-ZW', zam=False, lineweight=24)
    r.lam([(12750, -8600), (12750, -7660), (11740, -7660), (11740, -5500)], 'S-WOD-CW', zam=False, lineweight=20)
    r.tekst('ZW20/CWU16 → ZG1 + PR1', (12050, -7530), 0.95, sc, 'BC', 'S-WOD-ZW', gr=True, tlo=True)

    # 3. Wentylacja mechaniczna W-1.03 (50/90 m³/h) + zsyp WK-01 Ø300
    wx, wy = D.WENT['x'], D.WENT['y']
    _sym_wywiew(r, wx, wy, sc)
    r.lam([(wx - 55, wy), (wx - 55, -8600)], 'S-WENT-KANAL', zam=False, lineweight=26)
    r.lam([(wx + 55, wy), (wx + 55, -8600)], 'S-WENT-KANAL', zam=False, lineweight=26)
    _mtekst(r, 'W-1.03: 50 m³/h\n(BOOST 90 z TH01)', (wx - 115, wy + 120), 1.0, sc, 'BR', 'S-WENTYLACJA', gr=True, tlo=True)

    W = r.wymiary
    W([D.XW_G, 11900, 12820, D.XE_G], -4340, sc, 'x', -4660, 'mm', strona=1)
    W([D.YS_G, -7600, -6760, -6150, -5800, -5500, -5000, D.YN_G], 11260, sc, 'y', 11540, 'mm', strona=1)

    tab_is = [
        ('CO02 + LS02', 'Rozdzielacz KAN-therm InoxFlow 13-obw. (12 czynnych + 1 wolny po rezygnacji z CO ściennego w 1.05!) + listwa LS02 w przedściance GK H2 125 mm na SW11 (ZERO kucia!).'),
        ('CO02.02 podłogówka', 'Ślimak ciągły PEX 16×2, T=150 mm, pow. 3,45 m², dł. ≈28,5 m, Q=155 W — cała otwarta posadzka przejścia (120,5 cm) aż do okna O3, bez rur pod R01–R04 i RPral.'),
        ('ZG1 Zlew BLANCO', 'Na ścianie W tuż przy pionie KS1 (x=11685, y=-5500, h+50): ZW 16×2, CWU 16×2, odpływ DN50 dł. tylko 0,6 m (i=2,5%) → KS1!'),
        ('PR1 Pralka Bosch', 'Podejście podtynkowe z zaworem kulowym + syfonem podtynkowym DN50 w bocznej strefie szafki R04 (y=-5800, h+55) — łatwy serwis bez przesuwania słupka AGD!'),
        ('WP1 + KS1 + KS-ZB', 'Wpust HL510NPr Ø50 z suchym syfonem (x=12820, y=-6150, spadek 1%) w strefie mokrej z dala od RPral → KS1 Ø110 (11900,-5000) → wyjście w gruncie KS-ZB do zbiornika.'),
        ('W-1.03 + WK-01', 'Wywiew W-1.03 50 m³/h (auto-BOOST 90 m³/h z TH01 przy suszeniu, 2×51×132 w stropie, podcięcie D-1.03 10 mm). Zsyp WK-01 Ø300 (11920,-6760 wg PD10 — zgoda WK!).'),
    ]
    r.tabela(
        316, 396,
        [('Instalacja / punkt', 38), ('Rozwiązanie wykonawcze, trasy i wymagane uzgodnienia (W1)', 230)],
        tab_is, h=1.72, pad=0.66, tytul='ZESTAWIENIE INSTALACJI SANITARNYCH, CO I WENTYLACJI — 1.03 PRALNIA (W1)',
    )

    r.pt('LEGENDA INSTALACJI SANITARNYCH, CO I WENTYLACJI (W1):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('S-CO-ZAS', 'Podłogówka CO02.02 — ślimak T=150 (3,45 m²) + wiązka 11 pętli parteru do CO02 (zasil./powrót S-CO-POW)', 22, 49),
        ('S-WOD-ZW', 'Instalacja wodna ZW / CWU (S-WOD-CW) do zlewu ZG1 i pralki PR1 w zabudowie W', 22, 42),
        ('S-KAN', 'Kanalizacja DN50/110: ZG1 (0,6 m), PR1 (0,9 m), WP1 (1,5 m) → pion KS1 Ø110 → KS-ZB', 22, 35),
        ('S-WENTYLACJA', 'Wywiew W-1.03 (50/90 m³/h, TH01 auto-BOOST, 2×51×132) + podcięcie D-1.03 10 mm', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.60)

    out_path = OUT_DXF / 'IS-1.03_Sanitarne_CO_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_103()
    f2 = build_rozwiniecia_103()
    f3 = build_elektryka_103()
    f4 = build_sanitarne_103()
    print(f'CAD PRALNIA 1.03 W1 OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
