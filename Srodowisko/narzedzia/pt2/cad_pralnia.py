# -*- coding: utf-8 -*-
"""Wykonawcze rysunki techniczne 2D (skala 1:20, A2, PN-EN ISO) dla Pralni 1.03 — WERSJA 2.

100% zgodne z nowym SSOT pral_dane.py (decyzje inwestora 2026-12-19):
  - ZERO zlewu gospodarczego; ściana E czysta (TYLKO 2 gniazdka: GN54 przy drzwiach i GN6 przy oknie!).
  - Ściana W (od wejścia S do okna N):
      * R-TECH (95×28 cm): CO02 (12 obw.+LS02) na dole + szczelna przegroda + RPral (Hager 80×140×25) u góry!
      * R02 (95×64 cm): blat do składania, kosz na blacie pod zsypem WK-01 Ø300 (PD10: 11920,-6760),
        rozkładana suszarka ścienna nad lewą częścią blatu i 4 kosze pod blatem (kolorowe/białe/czarne/sportowe).
      * R01 (127×66 cm): pralka + suszarka Bosch OBOK SIEBIE na podwyższeniu +45 cm (2 niezależne wysuwne
        stelaże serwisowe 150 kg + 2 szuflady pod spodem) + szafki wiszące do +280 z LED.
      * R00/R07: pion KS1 Ø110 + otwarte półki 31,5 cm między pralką a oknem O3-1.03.
  - Wiecznie rozłożona deska do prasowania (124×40 cm) wzdłuż ściany E przy oknie i GN6 (86,5 cm przejścia!).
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

    # Pełny obrys ścian netto pralni (1970×3389 mm — BEZ przedścianki na ścianie E!)
    r.wielokat(box(D.XW_G, D.YS_G, D.XE_G, D.YN_G), 'A-SCIANA-WYKONCZ', lineweight=20 if detailed else 13)

    # Drzwi D-1.03 (80×205, otwierane do wewnątrz na ścianę wschodnią SW11)
    dr = D.DRZWI
    r.wypelnij(box(dr['x0'], dr['y_mur0'], dr['x1'], D.YS_G), (255, 255, 255), w='W-WYPELNIENIE')
    r.linia((dr['x0'], D.YS_G), (dr['x1'], D.YS_G), 'A-STOLARKA', lineweight=13)
    zx, zy = dr['zawias']
    sw = dr['skrzydlo_w']
    r.wielokat(box(zx - 44, zy, zx, zy + sw), 'A-STOLARKA', lineweight=25)
    r.lam(_arc_pts(zx, zy, sw, 90, 180, 24), 'A-OTWIERANIE', zam=False, lineweight=15)
    if detailed:
        _mtekst(r, 'D-1.03 80×205\n(podcięcie 10 mm)', ((dr['x0'] + dr['x1']) / 2, dr['y_mur0'] - 240), 1.2, sc, 'TC', 'A-STOLARKA', tlo=True)

    # Okno FIX O3-1.03 (80×230 od posadzki — 100% odsłonięte!)
    ok = D.OKNO
    r.wypelnij(box(ok['x0'], D.YN_G, ok['x1'], ok['y_mur1']), (235, 246, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ok['x0'], ok['y_mur0'], ok['x1'], ok['y_mur1']), 'A-STOLARKA', lineweight=25)
    r.linia((ok['x0'], ok['y_mur0'] + 80), (ok['x1'], ok['y_mur0'] + 80), 'A-STOLARKA', lineweight=18)
    r.linia((ok['x0'], ok['y_mur0'] + 140), (ok['x1'], ok['y_mur0'] + 140), 'A-STOLARKA', lineweight=18)
    if detailed:
        _mtekst(r, 'O3-1.03 80×230 FIX\n(od posadzki, 100% wolne)', ((ok['x0'] + ok['x1']) / 2, ok['y_mur1'] + 280), 1.15, sc, 'BC', 'A-STOLARKA', tlo=True)

    if detailed:
        for gx in D.PLYTKI['pos_x_fugi']:
            if D.ZAB_W_X1 < gx < D.XE_G:
                r.linia((gx, D.YS_G), (gx, D.YN_G), 'A-POSADZKA', lineweight=9)
        for gy in D.PLYTKI['pos_y_fugi']:
            r.linia((D.ZAB_W_X1, gy), (D.XE_G, gy), 'A-POSADZKA', lineweight=9)
        wp = D.WPUST_WP1
        r.wypelnij(box(wp['x'] - 65, wp['y'] - 65, wp['x'] + 65, wp['y'] + 65), (218, 222, 226), w='W-WYPELNIENIE')
        r.wielokat(box(wp['x'] - 65, wp['y'] - 65, wp['x'] + 65, wp['y'] + 65), 'W-MEBLE', lineweight=18)
        r.linia((wp['x'] - 55, wp['y'] - 55), (wp['x'] + 55, wp['y'] + 55), 'W-MEBLE', lineweight=9)
        r.linia((wp['x'] - 55, wp['y'] + 55), (wp['x'] + 55, wp['y'] - 55), 'W-MEBLE', lineweight=9)
        r.tekst('WP1 (i=1%)', (wp['x'] + 95, wp['y']), 1.0, sc, 'ML', 'A-POSADZKA', gr=True, tlo=True)


def _draw_furniture_103(r, sc, detailed=True):
    # 1. R-TECH: Szafa techniczna przy wejściu na SW09 (CO02 dół + przegroda + RPral góra!)
    rt = D.RTECH
    r.wypelnij(box(rt['x0'], rt['y0'], rt['x1'], rt['y1']), (228, 232, 238) if detailed else (240, 242, 246), w='W-WYPELNIENIE')
    r.wielokat(box(rt['x0'], rt['y0'], rt['x1'], rt['y1']), 'E-ROZDZIELNICA' if not detailed else 'W-ZABUDOWA', lineweight=28)
    _mtekst(r, 'R-TECH\nCO02 +\nRPral', ((rt['x0'] + rt['x1']) / 2, (rt['y0'] + rt['y1']) / 2), 0.92, sc, 'MC', 'W-ZABUDOWA', gr=True)
    if detailed:
        # Łuki otwierania skrzydeł szafy R-TECH (2×46 cm)
        r.lam(_arc_pts(rt['x1'], rt['y0'] + 15, 455, 0, 90, 16), 'A-OTWIERANIE', zam=False, linetype='KRESKOWA', lineweight=11)
        r.lam(_arc_pts(rt['x1'], rt['y1'] - 15, 455, 270, 360, 16), 'A-OTWIERANIE', zam=False, linetype='KRESKOWA', lineweight=11)

    # 2. R02: Blat do składania (95×64) + kosz na blacie pod zsypem WK-01 Ø300 + 4 kosze pod blatem + suszarka nad blatem!
    r02 = D.R02_BLAT
    r.wypelnij(box(r02['x0'], r02['y0'], r02['x1'], r02['y1']), (244, 235, 220) if detailed else (248, 246, 242), w='W-WYPELNIENIE')
    r.wielokat(box(r02['x0'], r02['y0'], r02['x1'], r02['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 15)
    # Zsyp WK-01 Ø300 + kosz odbiorczy na blacie
    zs = D.ZSYP_WK01
    r.m.add_circle((zs['x'], zs['y']), zs['d'] / 2, dxfattribs={'layer': 'K-STREFA', 'linetype': 'KRESKOWA', 'lineweight': 22})
    if detailed:
        r.wielokat(box(zs['x'] - 180, zs['y'] - 210, zs['x'] + 220, zs['y'] + 210), 'W-MEBLE', lineweight=15)
        r.linia((r02['x0'] + 20, (r02['y0'] + r02['y1']) / 2), (r02['x1'] - 20, (r02['y0'] + r02['y1']) / 2), 'W-FRONTY', linetype='KRESKOWA', lineweight=9)
        _mtekst(r, 'WK-01 Ø300\n+ kosz na blacie', (zs['x'] + 20, zs['y']), 0.88, sc, 'MC', 'K-STREFA', gr=True, tlo=True)
        _mtekst(r, 'Blat skład.\n+ suszarka\n4 kosze pod', ((r02['x0'] + r02['x1']) / 2, r02['y0'] + 220), 0.88, sc, 'MC', 'W-ZABUDOWA', gr=True)

    # 3. R01: Pralka + Suszarka OBOK SIEBIE na podwyższeniu +45 cm + wysuwne stelaże serwisowe (+60 cm)!
    r01 = D.R01_AGD
    r.wypelnij(box(r01['x0'], r01['y0'], r01['x1'], r01['y1']), (238, 241, 245) if detailed else (250, 250, 250), w='W-WYPELNIENIE')
    r.wielokat(box(r01['x0'], r01['y0'], r01['x1'], r01['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=25 if detailed else 15)
    ym1 = (r01['y0'] + r01['y1']) / 2.0
    r.linia((r01['x0'], ym1), (r01['x1'], ym1), 'W-FRONTY', lineweight=18)
    if detailed:
        _mtekst(r, 'Suszarka\nBosch (+45)\nstelaż wys.', ((r01['x0'] + r01['x1']) / 2, r01['y_suszarka_os']), 0.92, sc, 'MC', 'W-MEBLE', gr=True)
        _mtekst(r, 'Pralka\nBosch (+45)\nstelaż wys.', ((r01['x0'] + r01['x1']) / 2, r01['y_pralka_os']), 0.92, sc, 'MC', 'W-MEBLE', gr=True)
        # Zakres wysuwu stelaża serwisowego (60 cm)
        r.wielokat(box(r01['x1'], r01['y0'] + 20, r01['x1'] + 560, r01['y1'] - 20), 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=9)

    # 4. R00 (pion KS1 w rogu N-W) + R07 (otwarte półki 31,5×32 cm między pralką a oknem O3-1.03!)
    ks = D.PION_KS1
    kx0, ky0, kx1, ky1 = ks['obudowa']
    r.wypelnij(box(kx0, ky0, kx1, ky1), (222, 220, 216), w='W-WYPELNIENIE')
    r.wielokat(box(kx0, ky0, kx1, ky1), 'A-SCIANA-WYKONCZ', lineweight=18)
    r.m.add_circle((ks['x'], ks['y']), 55, dxfattribs={'layer': 'S-KAN', 'lineweight': 20})
    if detailed:
        r.tekst('KS1', (ks['x'], ks['y'] - 80), 0.90, sc, 'TC', 'S-KAN', gr=True)
    r07 = D.R07_POLKI
    r.wypelnij(box(r07['x0'], r07['y0'], r07['x1'], r07['y1']), (238, 224, 202) if detailed else (248, 246, 242), w='W-WYPELNIENIE')
    r.wielokat(box(r07['x0'], r07['y0'], r07['x1'], r07['y1']), 'W-ZABUDOWA' if detailed else 'A-PODKLAD', lineweight=20)
    if detailed:
        _mtekst(r, 'R07\nPółki', ((r07['x0'] + r07['x1']) / 2, (r07['y0'] + r07['y1']) / 2), 0.85, sc, 'MC', 'W-ZABUDOWA', gr=True)

    # 5. R06: Wiecznie rozłożona deska do prasowania (wyprofilowany kształt z noskiem!) przy oknie na ścianie E!
    ds = D.DESKA
    dx0, dx1, dy0, dy1 = ds['x0'], ds['x1'], ds['y0'], ds['y1']
    dxm = (dx0 + dx1) / 2.0
    g_deska = Polygon([
        (dx0, dy0 + 180), (dx0 + 55, dy0 + 50), (dxm, dy0), (dx1 - 55, dy0 + 50), (dx1, dy0 + 180),
        (dx1, dy1 - 40), (dx1 - 30, dy1), (dx0 + 30, dy1), (dx0, dy1 - 40),
    ])
    r.wypelnij(g_deska, (238, 242, 245) if detailed else (248, 249, 250), w='W-WYPELNIENIE')
    r.wielokat(g_deska, 'W-MEBLE' if detailed else 'A-PODKLAD', lineweight=20 if detailed else 11)
    if detailed:
        _mtekst(r, 'R06 Deska\ndo prasowania\n(stała 124×40)', (dxm, (dy0 + dy1) / 2), 0.90, sc, 'MC', 'W-MEBLE', gr=True, rot=90)


def _draw_el_overlay_103(r, sc, mode='koord'):
    # Oprawy sufitowe Pr1a, Pr1b (+2,80 m)
    for oid in ('Pr1a', 'Pr1b'):
        p = D.PUNKTY_EL[oid]
        _sym_oprawa(r, p['x'], p['y'], sc)
        r.tekst(oid, (p['x'] - 110, p['y']), 1.2, sc, 'MR', 'O-OPRAWA', gr=True, tlo=True)

    # LED podszafkowy pod szafkami wiszącymi nad pralką i suszarką
    r.linia((11990, -6380), (11990, -5160), 'O-LED', lineweight=32)
    r.tekst('Pr-LED', (12040, -5230), 0.95, sc, 'ML', 'O-LED', gr=True, tlo=True)

    # NA ŚCIANIE E (PRAWEJ) WYŁĄCZNIE 2 GNIAZDKA: GN54 (drzwi) i GN6 (okno/deska)!
    for gid, ang, (dx, dy) in (
        ('GN54', 180, (-175, 0)),
        ('GN6',  180, (-175, 0)),
        ('GN3',  0,   (175, 0)),
        ('GN4',  0,   (175, 0)),
        ('GN5',  0,   (175, 0)),
    ):
        p = D.PUNKTY_EL[gid]
        _sym_gniazdo(r, p['x'], p['y'], sc, angle_deg=ang)
        r.tekst(gid, (p['x'] + dx, p['y'] + dy), 1.0, sc, 'ML' if ang == 0 else 'MR', 'E-GNIAZDO', gr=True, tlo=True)

    # Sterowanie: KL-1.03 + TS03/TH01 na SW10 (ściana S przy wejściu!), CZ1 sufit, ZA01 pod pralką
    kl = D.PUNKTY_EL['KL-1.03']
    _sym_lacznik(r, kl['x'], kl['y'], sc, klaw=2, angle_deg=90)
    r.tekst('KL-1.03 + TS03/TH01', (kl['x'], kl['y'] + 175), 0.95, sc, 'BC', 'E-STEROWANIE', gr=True, tlo=True)
    cz = D.PUNKTY_EL['CZ1']
    _sym_czujnik(r, cz['x'], cz['y'], sc, code='CZ')
    r.tekst('CZ1', (cz['x'] + 95, cz['y']), 1.1, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)
    za = D.PUNKTY_EL['ZA01']
    _sym_czujnik(r, za['x'], za['y'], sc, code='ZA', layer='T-SSWIN')
    r.tekst('ZA01', (za['x'] + 85, za['y']), 0.95, sc, 'ML', 'T-SSWIN', gr=True, tlo=True)
    if mode == 'koord':
        _sym_wywiew(r, D.WENT['x'], D.WENT['y'], sc)
        r.tekst('W-1.03', (D.WENT['x'] - 105, D.WENT['y']), 1.05, sc, 'MR', 'S-WENTYLACJA', gr=True, tlo=True)


# ====================================================================== ARKUSZ 1: F-1.03_01_Rzut (W2)
def build_rzut_103():
    sc = 20
    r = Rys(
        'A2', 'F-1.03-01',
        '1.03 Pralnia — Projekt funkcjonalny, posadzka i koordynacja (Wersja 2)',
        'Skala 1:20 • BEZ zlewu • R-TECH (RPral nad CO02) • Blat ze zsypem WK-01 + 4 kosze • Pralka+Suszarka obok siebie (+45) • Stała deska + 2 gniazdka E',
        'Architektura wnętrz — funkcja 2D', '1:20', m,
        stadium='BRAMKA 1 — PROJEKT FUNKCJONALNY W2',
    )
    r.rzutnia(22, 68, 286, 330, (12660, -6600), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_103(r, sc, detailed=True)
    _draw_furniture_103(r, sc, detailed=True)
    _draw_el_overlay_103(r, sc, mode='koord')

    _draw_view_marker(r, 12650, -6850, -1, 0, 'A', sc)
    _draw_view_marker(r, 13150, -6850, 1, 0, 'B', sc)
    _draw_view_marker(r, 12800, -5350, 0, 1, 'C', sc)

    W = r.wymiary
    W([D.XW_G, D.RTECH['x1'], D.ZAB_W_X1, D.OKNO['x0'], D.DESKA['x0'], D.OKNO['x1'], D.XE_G], -4340, sc, 'x', -4660, 'mm', strona=1)
    W([D.XW_G, D.XE_G], -4120, sc, 'x', -4660, 'mm', strona=1)
    W([D.YS_G, D.RTECH['y1'], D.R02_BLAT['y1'], D.R01_AGD['y1'], D.YN_G], 11260, sc, 'y', 11540, 'mm', strona=1)
    W([D.YS_G, D.YN_G], 11040, sc, 'y', 11540, 'mm', strona=1)
    W([D.YS_G, -7550, D.DESKA['y0'], -5550, D.DESKA['y1'], D.YN_G], 14080, sc, 'y', 13900, 'mm', strona=-1)

    r.linia((D.R01_AGD['x1'] + 15, -5850), (D.DESKA['x0'] - 15, -5850), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('86,5 cm (AGD↔deska)', (12765, -5790), 1.0, sc, 'BC', 'K-STREFA', gr=True, tlo=True)
    r.linia((D.R02_BLAT['x1'] + 15, -7000), (D.XE_G - 15, -7000), 'K-STREFA', linetype='KRESKOWA', lineweight=15)
    r.tekst('133 cm (strefa blatu)', (12980, -6940), 1.05, sc, 'BC', 'K-STREFA', gr=True, tlo=True)

    tab_meb = [
        ('R-TECH', '95×28×280', 'Szafa techniczna przy wejściu (SW09, bez przebicia do 1.01!): dół CO02 (12 obw.+LS02, +20..+90), szczelna przegroda wodoodporna (+90..+96), góra RPral (Hager 80×140×25, +98..+238) + wentylacja'),
        ('R02', '95×64×90', 'Blat roboczy do składania + kosz NA BLACIE pod zsypem WK-01 Ø300 (PD10: 11920,-6760) + rozkładana suszarka ścienna nad lewą częścią blatu + 4 wysuwane kosze pod blatem (kolorowe, białe, czarne, sportowe)'),
        ('R01', '127×66×280', 'Pralka + Suszarka Bosch Serie 8 OBOK SIEBIE na podwyższeniu +45 cm (2 niezależne wysuwne stelaże serwisowe 150 kg + 2 szuflady na detergenty) + blat nad AGD (+133,5) + szafki wiszące do +280 z LED'),
        ('R00/R07', '22 / 31,5×22', 'Obudowa pionu KS1 Ø110 z rewizją + otwarte półki dębowe (31,5×22×230 cm, zlicowane z R01 — bezkolizyjny wysuw pralki) między pralką a oknem O3-1.03'),
        ('R06', '124×40×90', 'Wiecznie rozłożona deska do prasowania wzdłuż czystej ściany E przy oknie O3-1.03 i gniazdku GN6 (86,5 cm wolnego miejsca przed AGD!)'),
    ]
    y_t = r.tabela(
        316, 396,
        [('ID', 18), ('Wym. [cm]', 28), ('Wyposażenie, materiały i decyzje inwestora (W2)', 222)],
        tab_meb, h=1.68, pad=0.62, tytul='ZESTAWIENIE WYPOSAŻENIA I ZABUDÓW — 1.03 PRALNIA (W2)',
    )

    tab_erg = [
        ('Światło i brak zlewu', 'Pełne 197 × 339 cm (6,68 m², brak przedścianki E!), wys. 280 cm (BEZ sufitu podwieszanego); ZERO zlewu w 1.03'),
        ('Ściana wschodnia (E)', 'Czysta ściana z WYŁĄCZNIE 2 gniazdkami: GN54 (bliżej drzwi, h+30) i GN6 (bliżej okna przy desce, h+105)'),
        ('Strefa techniczna R-TECH', 'RPral nad CO02 w 1 szafie 95×28 cm przy wejściu — 169 cm wolnej przestrzeni serwisowej! Szczelna przegroda woda/prąd'),
        ('Pralka + suszarka (+45)', 'Ergonomiczna wysokość bębnów (~85 cm) + niezależne wysuwne stelaże serwisowe 150 kg + łatwy dostęp do GN3/GN4/PR1'),
        ('Prasowanie i zsyp WK-01', 'Stała deska 124×40 przy oknie (86,5 cm luzu od AGD; 133 cm przy blacie); zsyp z 2.03 prosto do kosza na blacie!'),
    ]
    y_t2 = r.tabela(
        316, y_t - 5,
        [('Kryterium ergonomii', 52), ('Wartość zweryfikowana (W2)', 216)],
        tab_erg, h=1.66, pad=0.60, tytul='ANALIZA ERGONOMII, SERWISU I BEZPIECZEŃSTWA (W2)',
    )

    uw = (
        'KLUCZOWE WYTYCZNE WYKONAWCZE I ZGODY (1.03 W2):\n'
        '• Szafa R-TECH (28 cm przy SW09): działówka SW09 ma 12 cm (za nią lustra wiatrołapu 1.01), więc CO02 i RPral wbudowane są w zabudowę techniczną 28 cm zlicowaną z frontem (ZERO przebicia do 1.01!).\n'
        '• Między CO02 (+20..+90) a RPral (+98..+238) obowiązkowa szczelna przegroda wodoodporna HPL/stal z okapnikiem + grawitacyjna wentylacja RPral (wlot +96, kratka górna +255).\n'
        '• Zsyp WK-01 Ø300 (oś X=11920, Y=-6760 wg PD10) wymaga zgody konstruktora (WK-01) na otwór w stropie żelbetowym. Wpust WP1 + ZA01 chronią przed zalaniem z pralki i CO02.\n'
        '• Potwierdzić u konstruktora (Q-K2 / R-B02) grubość SW09 = 12 cm (wg PW K i W01).'
    )
    r.pakapit(uw, 316, y_t2 - 4, 268, 1.62)

    r.pt('NAKŁADKA KOORDYNACYJNA INSTALACJI (W2):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('O-OPRAWA', 'Oprawy sufitowe natynkowe LED IP44 (+2,80 m): Pr1a, Pr1b + LED podszafkowy Pr-LED nad AGD', 22, 49),
        ('E-GNIAZDO', 'Ściana E: TYLKO GN54 (drzwi) i GN6 (okno/deska)! Ściana W: GN3/GN4 (pod AGD), GN5 (blat)', 22, 42),
        ('E-STEROWANIE', 'CZ1 (obecność sufit), KL-1.03 + TS03/TH01 (na SW10 przy wejściu!), ZA01 (zalanie → W7), KT02', 22, 35),
        ('S-WENTYLACJA', 'Wywiew W-1.03 (50/90 m³/h z TH01), pion KS1 Ø110, wpust WP1 (i=1%), zsyp WK-01 Ø300', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.58)

    out_path = OUT_DXF / 'F-1.03_01_Rzut.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 2: F-1.03_02_Rozwiniecia + przekroje R-TECH i stelaża!
def build_rozwiniecia_103():
    sc = 20
    r = Rys(
        'A2', 'F-1.03-02',
        '1.03 Pralnia — Rozwinięcia ścian A/B/C oraz przekroje montażowe R-TECH (RPral/CO02) i stelaża AGD (W2)',
        'Skala 1:20 • Pełna wys. +2,80 m • RPral nad CO02 ze szczelną przegrodą • Zsyp WK-01 + 4 kosze • Pralka+suszarka +45 ze stelażem wysuwnym',
        'Architektura wnętrz — rozwinięcia i detale', '1:20', m,
        stadium='BRAMKA 1 — ROZWINIĘCIA I PRZEKROJE W2',
    )
    r.rzutnia(18, 63, 560, 329, (3450, 3480), sc)
    r.podzialka(24, 24, sc, 2)

    def _ramka(ox, oz, w, tytul):
        r.wypelnij(box(ox, oz, ox + w, oz + D.H), (250, 249, 246), w='W-WYPELNIENIE')
        r.linia((ox - 160, oz), (ox + w + 160, oz), 'A-SCIANA-PRZEKROJ', lineweight=40)
        r.wielokat(box(ox, oz, ox + w, oz + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
        _draw_rzedna(r, ox - 110, oz, 0.0, sc, side=-1)
        _draw_rzedna(r, ox - 110, oz + D.H, 2.80, sc, side=-1)
        r.tekst(tytul, (ox + w / 2, oz + D.H + 145), 1.80, sc, 'BC', 'X-OPISY', gr=True, tlo=True)

    # ---- WIDOK A: ŚCIANA W (SW09 — R-TECH + R02 blat/zsyp/suszarka/4 kosze + R01 pralka+suszarka +45 + KS1!) ----
    oxA, ozA = 0, 3720
    wA = D.YN_G - D.YS_G  # 3389 mm

    def y_to_uA(y):
        return oxA + (y - D.YS_G)  # od lewej (S = -8304, wejście) do prawej (N = -4915, okno)!

    _ramka(oxA, ozA, wA, 'WIDOK A — ŚCIANA W SW09 (R-TECH CO02/RPRAL • BLAT ZSYP + 4 KOSZE + SUSZARKA • PRALKA+SUSZARKA +45)')

    # 1) R-TECH (95 cm): CO02 (+20..+90) + przegroda (+90..+96) + RPral (+98..+238, 5 szyn DIN!) + kratka (+255)
    rt = D.RTECH
    ut0, ut1 = y_to_uA(rt['y0']), y_to_uA(rt['y1'])
    r.wypelnij(box(ut0, ozA, ut1, ozA + D.H), (234, 237, 242), w='W-WYPELNIENIE')
    r.wielokat(box(ut0, ozA, ut1, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    # Komora CO02 (+200..+900)
    r.wypelnij(box(ut0 + 50, ozA + 200, ut1 - 50, ozA + 900), (244, 248, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ut0 + 50, ozA + 200, ut1 - 50, ozA + 900), 'S-CO-ZAS', lineweight=22)
    r.wielokat(box(ut0 + 130, ozA + 770, ut1 - 130, ozA + 865), 'T-AUTOMATYKA', lineweight=15)
    r.tekst('LS02 (8 stref)', ((ut0 + ut1) / 2, ozA + 818), 0.85, sc, 'MC', 'T-AUTOMATYKA', gr=True)
    r.linia((ut0 + 95, ozA + 630), (ut1 - 95, ozA + 630), 'S-CO-ZAS', lineweight=30)
    r.linia((ut0 + 95, ozA + 490), (ut1 - 95, ozA + 490), 'S-CO-POW', lineweight=30)
    for k in range(12):
        kx = ut0 + 125 + k * 62
        r.linia((kx, ozA + 200), (kx, ozA + 630), 'S-CO-ZAS', lineweight=11)
        r.linia((kx + 18, ozA + 200), (kx + 18, ozA + 490), 'S-CO-POW', lineweight=11)
    # Szczelna przegroda wodoodporna (+900..+960)
    r.wypelnij(box(ut0 + 20, ozA + 900, ut1 - 20, ozA + 960), (190, 200, 208), w='W-WYPELNIENIE')
    r.wielokat(box(ut0 + 20, ozA + 900, ut1 - 20, ozA + 960), 'K-STREFA', lineweight=22)
    r.tekst('Przegroda wodoodporna + wlot went.', ((ut0 + ut1) / 2, ozA + 930), 0.78, sc, 'MC', 'X-OPISY', gr=True)
    # Rozdzielnica RPral (+980..+2380) — 5 szyn DIN!
    r.wielokat(box(ut0 + 50, ozA + 980, ut1 - 50, ozA + 2380), 'E-ROZDZIELNICA', lineweight=25)
    for sz_z, opis in [
        (2200, 'S5: Listwy ZAC + rezerwa kabli'),
        (1950, 'S4: IO3 (72%) + GW-RS485 + K-B2'),
        (1700, 'S3: IO1 (72%) + IO2 (59%) + SW-DIN'),
        (1450, 'S2: FR, SPD, 2×RCD, Q01–Q16 (ergon.!)'),
        (1170, 'S1: PWM1/2 (37,5%) + DIM1 + PS24/UPS/7Ah'),
    ]:
        r.wielokat(box(ut0 + 80, ozA + sz_z - 55, ut1 - 80, ozA + sz_z + 55), 'E-ROZDZIELNICA', lineweight=13)
        r.tekst(opis, ((ut0 + ut1) / 2, ozA + sz_z), 0.78, sc, 'MC', 'E-ROZDZIELNICA', gr=True)
    r.wielokat(box(ut0 + 120, ozA + 2540, ut1 - 120, ozA + 2640), 'S-WENTYLACJA', lineweight=18)
    r.tekst('Kratka went. góra', ((ut0 + ut1) / 2, ozA + 2590), 0.80, sc, 'MC', 'S-WENTYLACJA')

    # 2) R02: Blat do składania (95 cm) + 4 kosze pod blatem + kosz na blacie pod zsypem WK-01 + rozkładana suszarka!
    r02 = D.R02_BLAT
    u20, u21 = y_to_uA(r02['y0']), y_to_uA(r02['y1'])
    r.wypelnij(box(u20, ozA, u21, ozA + 900), (244, 236, 224), w='W-WYPELNIENIE')
    r.wielokat(box(u20, ozA, u21, ozA + 900), 'W-ZABUDOWA', lineweight=25)
    r.linia((u20, ozA + 868), (u21, ozA + 868), 'W-MEBLE', lineweight=22)
    # 4 kosze segregacyjne pod blatem!
    um2 = (u20 + u21) / 2.0
    r.linia((um2, ozA + 70), (um2, ozA + 868), 'W-FRONTY', lineweight=18)
    r.linia((u20 + 20, ozA + 470), (u21 - 20, ozA + 470), 'W-FRONTY', lineweight=18)
    for cx, cz, lbl in [
        ((u20 + um2) / 2, 670, 'KOLOROWE'), ((um2 + u21) / 2, 670, 'BIAŁE'),
        ((u20 + um2) / 2, 270, 'CZARNE'),   ((um2 + u21) / 2, 270, 'SPORTOWE'),
    ]:
        r.tekst(lbl, (cx, ozA + cz), 0.82, sc, 'MC', 'W-ZABUDOWA', gr=True)
    # Rura zsypu WK-01 Ø300 schodząca z sufitu do +1460 + kosz odbiorczy NA BLACIE (+900..+1340)!
    uzs = y_to_uA(D.ZSYP_WK01['y'])
    r.wypelnij(box(uzs - 170, ozA + 1460, uzs + 170, ozA + D.H), (236, 238, 240), w='W-WYPELNIENIE')
    r.wielokat(box(uzs - 170, ozA + 1460, uzs + 170, ozA + D.H), 'K-STREFA', lineweight=22)
    _mtekst(r, 'Zsyp WK-01\nØ300 (z 2.03)', (uzs, ozA + 2150), 0.90, sc, 'MC', 'K-STREFA', gr=True)
    r.wypelnij(box(uzs - 185, ozA + 900, uzs + 185, ozA + 1320), (228, 214, 194), w='W-WYPELNIENIE')
    r.wielokat(box(uzs - 185, ozA + 900, uzs + 185, ozA + 1320), 'W-MEBLE', lineweight=20)
    _mtekst(r, 'Kosz odbiorczy\nna blacie', (uzs, ozA + 1110), 0.82, sc, 'MC', 'W-MEBLE', gr=True)
    # Rozkładana suszarka ścienna nad lewą częścią blatu (gdzie nie ma zsypu!) + GN5 (+1100)
    su = r02['suszarka_scienna']
    us0, us1 = y_to_uA(su['y0']), y_to_uA(su['y1'])
    r.wielokat(box(us0, ozA + su['z0'], us1, ozA + su['z1']), 'W-MEBLE', linetype='KRESKOWA', lineweight=18)
    for sz_p in range(su['z0'] + 90, su['z1'], 110):
        r.linia((us0 + 25, ozA + sz_p), (us1 - 25, ozA + sz_p), 'W-MEBLE', lineweight=11)
    _mtekst(r, 'Rozkładana\nsuszarka', ((us0 + us1) / 2, ozA + 1820), 0.85, sc, 'MC', 'W-MEBLE', gr=True, tlo=True)
    _sym_gniazdo(r, y_to_uA(D.PUNKTY_EL['GN5']['y']), ozA + 1100, sc, angle_deg=90)

    # 3) R01: Pralka + Suszarka OBOK SIEBIE na podwyższeniu +45 cm + szafki wiszące do +280 z LED!
    r01 = D.R01_AGD
    u10, u11 = y_to_uA(r01['y0']), y_to_uA(r01['y1'])
    um1 = (u10 + u11) / 2.0
    # Podwyższenie +450 z 2 szufladami + szynami stelaża wysuwnego + gniazdami GN3/GN4 pod spodem!
    r.wypelnij(box(u10, ozA, u11, ozA + 450), (238, 232, 222), w='W-WYPELNIENIE')
    r.wielokat(box(u10, ozA, u11, ozA + 450), 'W-ZABUDOWA', lineweight=25)
    r.linia((um1, ozA + 60), (um1, ozA + 450), 'W-FRONTY', lineweight=18)
    r.linia((u10, ozA + 415), (u11, ozA + 415), 'K-STREFA', lineweight=22)
    r.tekst('Szuflada + stelaż wysuwny 150 kg', ((u10 + um1) / 2, ozA + 230), 0.78, sc, 'MC', 'W-ZABUDOWA', gr=True)
    r.tekst('Szuflada + stelaż wysuwny 150 kg', ((um1 + u11) / 2, ozA + 230), 0.78, sc, 'MC', 'W-ZABUDOWA', gr=True)
    # Suszarka (L) i Pralka (P) OBOK SIEBIE (+450..+1298)
    for ux_c, nm_a in ((y_to_uA(r01['y_suszarka_os']), 'Suszarka Bosch'), (y_to_uA(r01['y_pralka_os']), 'Pralka Bosch')):
        r.wypelnij(box(ux_c - 299, ozA + 450, ux_c + 299, ozA + 1298), (244, 246, 248), w='W-WYPELNIENIE')
        r.wielokat(box(ux_c - 299, ozA + 450, ux_c + 299, ozA + 1298), 'W-MEBLE', lineweight=22)
        r.m.add_circle((ux_c, ozA + 850), 215, dxfattribs={'layer': 'W-MEBLE', 'lineweight': 20})
        r.tekst(nm_a, (ux_c, ozA + 850), 0.90, sc, 'MC', 'W-MEBLE', gr=True)
    # Ciągły blat dębowy nad AGD (+1300..+1335) + szafki wiszące (+1950..+2800) z LED podszafkowym!
    r.wypelnij(box(u10, ozA + 1300, u11, ozA + 1335), (226, 206, 178), w='W-WYPELNIENIE')
    r.wielokat(box(u10, ozA + 1300, u11, ozA + 1335), 'W-MEBLE', lineweight=22)
    r.wypelnij(box(u10, ozA + 1950, u11, ozA + D.H), (242, 236, 226), w='W-WYPELNIENIE')
    r.wielokat(box(u10, ozA + 1950, u11, ozA + D.H), 'W-ZABUDOWA', lineweight=25)
    r.linia((um1, ozA + 1950), (um1, ozA + D.H), 'W-FRONTY', lineweight=18)
    r.linia((u10 + 25, ozA + 1940), (u11 - 25, ozA + 1940), 'O-LED', lineweight=35)
    r.tekst('Szafki wiszące do +280 + LED podszafkowy Pr-LED (+195)', (um1, ozA + 2360), 0.90, sc, 'MC', 'W-ZABUDOWA', gr=True)

    # 4) Pion KS1 po prawej (N: 22 cm)
    r.wypelnij(box(u11, ozA, oxA + wA, ozA + D.H), (226, 224, 220), w='W-WYPELNIENIE')
    r.wielokat(box(u11, ozA, oxA + wA, ozA + D.H), 'S-KAN', linetype='KRESKOWA', lineweight=18)
    r.tekst('KS1', ((u11 + oxA + wA) / 2, ozA + 1400), 0.90, sc, 'MC', 'S-KAN', rot=90, gr=True)
    r.wymiary([ozA, ozA + 200, ozA + 450, ozA + 900, ozA + 1335, ozA + 1950, ozA + 2380, ozA + D.H], oxA + wA + 150, sc, 'y', oxA + wA, 'mm', strona=-1)
    r.wymiary([oxA, ut1, u21, u11, oxA + wA], ozA - 180, sc, 'x', ozA, 'mm', strona=-1)

    # ---- WIDOK B: ŚCIANA E (SW11 — CZYSTA ŚCIANA Z TYLKO 2 GNIAZDKAMI + STAŁA DESKA DO PRASOWANIA!) ----
    oxB, ozB = 4020, 3720
    wB = D.YN_G - D.YS_G

    def y_to_uB(y):
        return oxB + (D.YN_G - y)

    _ramka(oxB, ozB, wB, 'WIDOK B — ŚCIANA E SW11 (CZYSTA ŚCIANA: TYLKO 2 GNIAZDKA GN6 I GN54 + STAŁA DESKA DO PRASOWANIA)')
    # Stała deska do prasowania po lewej (przy oknie O3-1.03!)
    ds = D.DESKA
    ud0, ud1 = y_to_uB(ds['y1']), y_to_uB(ds['y0'])
    r.wypelnij(box(ud0, ozB + 865, ud1, ozB + 905), (230, 236, 240), w='W-WYPELNIENIE')
    r.wielokat(box(ud0, ozB + 865, ud1, ozB + 905), 'W-MEBLE', lineweight=22)
    r.linia((ud0 + 220, ozB), (ud1 - 240, ozB + 865), 'W-MEBLE', lineweight=18)
    r.linia((ud1 - 220, ozB), (ud0 + 240, ozB + 865), 'W-MEBLE', lineweight=18)
    r.tekst('Stała deska do prasowania 124×40 (h+90)', ((ud0 + ud1) / 2, ozB + 500), 1.0, sc, 'MC', 'W-MEBLE', gr=True, tlo=True)
    # WYŁĄCZNIE 2 gniazdka na całej ścianie E!
    u_g6 = y_to_uB(D.PUNKTY_EL['GN6']['y'])
    _sym_gniazdo(r, u_g6, ozB + 1050, sc, angle_deg=90)
    r.tekst('GN6 (2× żelazko +105)', (u_g6, ozB + 1180), 1.0, sc, 'BC', 'E-GNIAZDO', gr=True)
    u_g54 = y_to_uB(D.PUNKTY_EL['GN54']['y'])
    _sym_gniazdo(r, u_g54, ozB + 300, sc, angle_deg=90)
    r.tekst('GN54 (bliżej drzwi +30)', (u_g54, ozB + 430), 1.0, sc, 'BC', 'E-GNIAZDO', gr=True)
    r.tekst('CZYSTA ŚCIANA NOŚNA SW11 — TYLKO 2 GNIAZDKA (GN6 + GN54)', (oxB + wB / 2, ozB + 1950), 1.15, sc, 'MC', 'K-STREFA', gr=True, tlo=True)
    r.wymiary([ozB, ozB + 300, ozB + 900, ozB + 1050, ozB + D.H], oxB + wB + 150, sc, 'y', oxB + wB, 'mm', strona=-1)
    r.wymiary([oxB, ud0, u_g6, ud1, u_g54, oxB + wB], ozB - 180, sc, 'x', ozB, 'mm', strona=-1)

    # ---- WIDOK C: ŚCIANA N (SZ14 — Okno O3-1.03 + otwarte półki R07 + bok AGD + bok deski!) ----
    oxC, ozC = 0, 390
    wC = D.XE_G - D.XW_G  # 1970 mm
    _ramka(oxC, ozC, wC, 'WIDOK C — ŚCIANA N SZ14 (OKNO O3-1.03 • OTWARTE PÓŁKI R07 • BOK AGD +45 • DESKA)')
    # Bok zabudowy AGD +45 po lewej (660 mm)
    r.wypelnij(box(oxC, ozC, oxC + 660, ozC + 1335), (240, 236, 228), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, ozC, oxC + 660, ozC + 1335), 'W-ZABUDOWA', lineweight=25)
    r.wypelnij(box(oxC, ozC + 1950, oxC + 380, ozC + D.H), (240, 236, 228), w='W-WYPELNIENIE')
    r.wielokat(box(oxC, ozC + 1950, oxC + 380, ozC + D.H), 'W-ZABUDOWA', lineweight=22)
    r.tekst('Bok AGD +45', (oxC + 330, ozC + 750), 0.95, sc, 'MC', 'W-ZABUDOWA', gr=True)
    # Otwarte półki R07 (315 mm między AGD a oknem!)
    up0, up1 = oxC + 660, oxC + (D.R07_POLKI['x1'] - D.XW_G)
    r.wypelnij(box(up0, ozC, up1, ozC + 2300), (242, 228, 206), w='W-WYPELNIENIE')
    r.wielokat(box(up0, ozC, up1, ozC + 2300), 'W-ZABUDOWA', lineweight=22)
    for pz in range(380, 2200, 340):
        r.linia((up0 + 12, ozC + pz), (up1 - 12, ozC + pz), 'W-FRONTY', lineweight=16)
    r.tekst('R07 Półki', ((up0 + up1) / 2, ozC + 1200), 0.85, sc, 'MC', 'W-ZABUDOWA', rot=90, gr=True)
    # Okno FIX O3-1.03 (80×230 od podłogi)
    ok0, ok1 = oxC + (D.OKNO['x0'] - D.XW_G), oxC + (D.OKNO['x1'] - D.XW_G)
    r.wypelnij(box(ok0, ozC, ok1, ozC + 2300), (222, 240, 252), w='W-WYPELNIENIE')
    r.wielokat(box(ok0, ozC, ok1, ozC + 2300), 'A-STOLARKA', lineweight=30)
    r.tekst('O3-1.03 80×230 FIX', ((ok0 + ok1) / 2, ozC + 1500), 1.0, sc, 'MC', 'A-STOLARKA', gr=True)
    # Bok deski po prawej
    ds0, ds1 = oxC + (D.DESKA['x0'] - D.XW_G), oxC + (D.DESKA['x1'] - D.XW_G)
    r.wielokat(box(ds0, ozC + 865, ds1, ozC + 905), 'W-MEBLE', lineweight=20)
    r.linia((ds0 + 40, ozC), (ds1 - 40, ozC + 865), 'W-MEBLE', lineweight=15)
    r.linia((ds1 - 40, ozC), (ds0 + 40, ozC + 865), 'W-MEBLE', lineweight=15)
    r.wymiary([oxC, up0, ok0, ok1, oxC + wC], ozC - 180, sc, 'x', ozC, 'mm', strona=-1)

    # ---- DETAL D: PRZEKRÓJ MONTAŻOWY R-TECH (CO02 pod RPral przy działówce SW09 12 cm!) ----
    oxD, ozD = 2750, 390
    r.tekst('DETAL D: PRZEKRÓJ R-TECH (RPRAL NAD CO02 PRZY SW09)', (oxD + 520, ozD + D.H + 145), 1.45, sc, 'BC', 'X-OPISY', gr=True, tlo=True)
    r.wypelnij(box(oxD + 200, ozD, oxD + 320, ozD + D.H), (236, 234, 230), w='W-WYPELNIENIE')
    r.kreskuj(box(oxD + 200, ozD, oxD + 320, ozD + D.H), 'SILIKAT', sc)
    r.wielokat(box(oxD + 200, ozD, oxD + 320, ozD + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
    r.tekst('SW09 12 cm (za nią lustra 1.01!)', (oxD + 260, ozD + 1650), 0.88, sc, 'MC', 'X-OPISY', rot=90, gr=True)
    # Zabudowa techniczna 280 mm (x: +320..+600)
    r.wypelnij(box(oxD + 320, ozD, oxD + 600, ozD + D.H), (236, 239, 244), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 320, ozD, oxD + 600, ozD + D.H), 'W-ZABUDOWA', lineweight=22)
    r.wielokat(box(oxD + 440, ozD + 200, oxD + 585, ozD + 900), 'S-CO-ZAS', lineweight=22)
    r.lam(_fillet_poly([(oxD + 820, ozD - 40), (oxD + 510, ozD - 40), (oxD + 510, ozD + 600)], 55.0), 'S-CO-ZAS', zam=False, lineweight=26)
    r.wypelnij(box(oxD + 330, ozD + 900, oxD + 595, ozD + 960), (190, 200, 208), w='W-WYPELNIENIE')
    r.wielokat(box(oxD + 335, ozD + 980, oxD + 585, ozD + 2380), 'E-ROZDZIELNICA', lineweight=25)
    _mtekst(r, 'RPral Hager\n80×140×25\n(+98..+238)', (oxD + 860, ozD + 1700), 0.90, sc, 'ML', 'E-ROZDZIELNICA', gr=True)
    _mtekst(r, 'Przegroda\nwodoodporna\n(+90..+96)', (oxD + 860, ozD + 930), 0.88, sc, 'ML', 'K-STREFA', gr=True)
    _mtekst(r, 'CO02 + LS02\n(+20..+90)\n+ gięcie PEX', (oxD + 860, ozD + 520), 0.90, sc, 'ML', 'S-CO-ZAS', gr=True)
    r.wymiary([oxD + 200, oxD + 320, oxD + 600], ozD - 180, sc, 'x', ozD, 'mm', strona=-1)

    # ---- DETAL E: PRZEKRÓJ PODWYŻSZENIA +45 Z WYSUWNYM STELAŻEM SERWISOWYM AGD ----
    oxE = 4700
    r.tekst('DETAL E: PRZEKRÓJ PODWYŻSZENIA +45 I STELAŻA WYSUWNEGO AGD', (oxE + 680, ozD + D.H + 145), 1.45, sc, 'BC', 'X-OPISY', gr=True, tlo=True)
    r.wypelnij(box(oxE + 100, ozD, oxE + 220, ozD + D.H), (236, 234, 230), w='W-WYPELNIENIE')
    r.kreskuj(box(oxE + 100, ozD, oxE + 220, ozD + D.H), 'SILIKAT', sc)
    r.wielokat(box(oxE + 100, ozD, oxE + 220, ozD + D.H), 'A-SCIANA-PRZEKROJ', lineweight=35)
    # Podwyższenie +450 z ramą stalową + szufladą + szyną wysuwną 150 kg
    r.wypelnij(box(oxE + 220, ozD, oxE + 880, ozD + 450), (238, 232, 222), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 220, ozD, oxE + 880, ozD + 450), 'W-ZABUDOWA', lineweight=25)
    r.wielokat(box(oxE + 240, ozD + 390, oxE + 870, ozD + 445), 'K-STREFA', lineweight=25)
    # Pralka w pozycji roboczej + przerywana pozycja wysunięta serwisowa (+560 mm!)
    r.wypelnij(box(oxE + 260, ozD + 450, oxE + 860, ozD + 1298), (244, 246, 248), w='W-WYPELNIENIE')
    r.wielokat(box(oxE + 260, ozD + 450, oxE + 860, ozD + 1298), 'W-MEBLE', lineweight=22)
    r.wielokat(box(oxE + 860, ozD + 450, oxE + 1420, ozD + 1298), 'A-OTWIERANIE', linetype='KRESKOWA', lineweight=15)
    r.wielokat(box(oxE + 220, ozD + 1950, oxE + 600, ozD + D.H), 'W-ZABUDOWA', lineweight=22)
    _mtekst(r, 'Wysuw serwisowy\nstelaża +56 cm\n(szyny 150 kg)', (oxE + 1140, ozD + 880), 0.90, sc, 'MC', 'A-OTWIERANIE', gr=True)
    _mtekst(r, 'Przyłącza GN3/PR1\ndostępne po wysuwie!', (oxE + 1140, ozD + 300), 0.88, sc, 'MC', 'E-GNIAZDO', gr=True)
    r.wymiary([oxE + 220, oxE + 880, oxE + 1420], ozD - 115, sc, 'x', ozD, 'mm', strona=-1)

    out_path = OUT_DXF / 'F-1.03_02_Rozwiniecia.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 3: IE-1.03 Elektryka i Smart Home (W2)
def build_elektryka_103():
    sc = 20
    r = Rys(
        'A2', 'IE-1.03',
        '1.03 Pralnia — Instalacja elektryczna, RPral nad CO02 i Smart Home (W2)',
        'Skala 1:20 • Ściana E: TYLKO 2 gniazdka (GN54 + GN6)! • RPral (Hager 80×140×25) nad CO02 • GN3/GN4 pod podwyższeniem AGD',
        'Instalacje elektryczne i Smart Home', '1:20', m,
        stadium='BRAMKA 3 — ELEKTRYKA / SMART HOME W2',
    )
    r.rzutnia(22, 68, 286, 330, (12660, -6600), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_103(r, sc, detailed=False)
    _draw_furniture_103(r, sc, detailed=False)

    # Strefa serwisowa przed szafą techniczną R-TECH (min. 80 cm — mamy aż 169 cm!)
    rt = D.RTECH
    r.wypelnij(box(rt['x1'], rt['y0'], rt['x1'] + 800, rt['y1']), (235, 244, 255), w='W-WYPELNIENIE')
    r.wielokat(box(rt['x1'], rt['y0'], rt['x1'] + 800, rt['y1']), 'E-ROZDZIELNICA', linetype='KRESKOWA', lineweight=18)
    _mtekst(r, 'STREFA SERWISOWA\nR-TECH (169 cm!)', (rt['x1'] + 400, (rt['y0'] + rt['y1']) / 2), 0.90, sc, 'MC', 'E-ROZDZIELNICA', gr=True, tlo=True)

    _draw_el_overlay_103(r, sc, mode='elektryka')

    W = r.wymiary
    W([D.XW_G, D.RTECH['x1'], 12460, 12950, D.XE_G], -4340, sc, 'x', -4660, 'mm', strona=1)
    W([D.YS_G, -7830, -7550, -7120, -6400, -6090, -5550, -5460, D.YN_G], 11260, sc, 'y', 11540, 'mm', strona=1)

    order = [
        'Pr1a', 'Pr1b', 'Pr-LED', 'CZ1', 'KL-1.03',
        'GN54', 'GN6', 'GN3', 'GN4', 'GN5',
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
        [('ID', 20), ('h [mm]', 16), ('Obwód / zas.', 22), ('Kanał / moduł', 28), ('Funkcja, zabezpieczenie i lokalizacja (W2)', 182)],
        rows, h=1.44, pad=0.40, tytul='ZESTAWIENIE OBWODÓW, MODUŁÓW BONEIO I PUNKTÓW — 1.03 PRALNIA (W2)',
    )

    uw = (
        'WYTYCZNE WYKONAWCZE ELEKTRYKI I ROZDZIELNICY RPRAL (W2):\n'
        '1. Ściana wschodnia (SW11) czysta — WYŁĄCZNIE 2 gniazdka: GN54 (bliżej drzwi, h+30) oraz GN6 (2×2P+Z bliżej okna przy desce, h+105). Czujniki TS03/TH01 przeniesione na SW10 przy wejściu.\n'
        '2. Pionowa szafa techniczna R-TECH na SW09 (95×28 cm, bez przebicia działówki 12 cm): CO02 na dole (+20..+90), szczelna przegroda wodoodporna (+90..+96), RPral u góry (+98..+238, 5 szyn DIN z rezerwą ≥37,5%).\n'
        '3. Gniazda wydzielone GN3 (pralka Q05 16A) i GN4 (suszarka Q06 16A) w komorze pod podwyższeniem +45 cm — dostęp po wysunięciu szuflady lub stelaża serwisowego.\n'
        '4. Wszystkie obwody na RCD typu A 30 mA; wymagane pomiary powykonawcze PN-HD 60364-6 (pętla zwarcia, RCD, izolacja, PE).'
    )
    r.pakapit(uw, 316, y_t - 4, 268, 1.54)

    r.pt('LEGENDA WARSTW ELEKTRYCZNYCH I SMART HOME (W2):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('E-ROZDZIELNICA', 'R-TECH (SW09): RPral Hager 80×140×25 nad CO02 ze szczelną przegrodą + strefa serwisowa 169 cm', 22, 49),
        ('O-OPRAWA', 'Oprawy LED IP44 (+2,80 m): Pr1a, Pr1b + LED podszafkowy Pr-LED pod szafkami nad AGD', 22, 42),
        ('E-GNIAZDO', 'Ściana E: TYLKO GN54 (drzwi) + GN6 (okno/deska); Ściana W: GN3/GN4 (pod AGD), GN5 (blat)', 22, 35),
        ('T-AUTOMATYKA', 'CZ1 (obecność), KL-1.03 + TS03/TH01 (na SW10 — auto-BOOST W-1.03), C430 wewnątrz R-TECH, ZA01 → W7', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.58)

    out_path = OUT_DXF / 'IE-1.03_Elektryka_SmartHome.dxf'
    r.d.saveas(str(out_path))
    return out_path


# ====================================================================== ARKUSZ 4: IS-1.03 Sanitarne, CO i Wentylacja (W2 — BEZ ZLEWU!)
def build_sanitarne_103():
    sc = 20
    r = Rys(
        'A2', 'IS-1.03',
        '1.03 Pralnia — Instalacje sanitarne (BEZ zlewu), ślimak CO02.02, CO02 na SW09 i W-1.03 (W2)',
        'Skala 1:20 • ZERO zlewu • Krótkie PR1/WP1 → KS1 • CO02 na dole szafy R-TECH (SW09) + ślimak CO02.02 • W-1.03 + zsyp WK-01',
        'Instalacje sanitarne, CO i wentylacja', '1:20', m,
        stadium='BRAMKA 3 — SANITARNE / CO / WENTYLACJA W2',
    )
    r.rzutnia(22, 68, 286, 330, (12660, -6600), sc)
    r.polnoc(296, 386, 5.0)
    r.podzialka(28, 64, sc, 2)

    _draw_arch_bg_103(r, sc, detailed=False)
    _draw_furniture_103(r, sc, detailed=False)

    # 1. Ślimak podłogowy CO02.02 (T=150 mm, 3,65 m², cała wolna posadzka!) podłączony prosto do CO02 na ścianie W!
    x0c, y0c, x1c, y1c = D.CO_PODLOGOWE['strefa_rect']
    zas, powr = _bifilar_rect(x0c, y0c, x1c, y1c, 135)
    dob_z = _fillet_poly([(11955, -7750), (x0c, -7750), (x0c, y0c)] + zas, radius=45.0)
    dob_p = _fillet_poly(powr + [(x0c + 135, y0c), (11955, -7870)], radius=45.0)
    r.lam(dob_z, 'S-CO-ZAS', zam=False, lineweight=22)
    r.lam(dob_p, 'S-CO-POW', zam=False, lineweight=18)
    _mtekst(r, 'CO02.02 ŚLIMAK T=150\n3,65 m², L≈29,8 m, Q=162 W\n(bez rur pod R-TECH/R02/R01)', (12960, -5650), 1.0, sc, 'MC', 'S-CO-ZAS', gr=True, tlo=True)
    # Wiązka 11 pozostałych pętli CO02 wychodząca najkrótszą drogą z R-TECH (SW09) przez próg D-1.03 na 1.02!
    r.lam([(11955, -8020), (13020, -8020), (13020, -8600)], 'S-CO-ZAS', zam=False, linetype='KRESKOWA', lineweight=28)
    r.lam([(11955, -8130), (12900, -8130), (12900, -8600)], 'S-CO-POW', zam=False, linetype='KRESKOWA', lineweight=24)
    r.tekst('Wiązka 11 pętli CO02 (peszle → 1.02)', (12500, -8210), 0.90, sc, 'TC', 'S-CO-ZAS', tlo=True)
    # Czujnik podłogowy TP07
    tp = D.PUNKTY_EL['TP07']
    r.linia((12460, D.YS_G), (tp['x'], tp['y']), 'T-AUTOMATYKA', linetype='KRESKOWA', lineweight=15)
    r.m.add_circle((tp['x'], tp['y']), 32, dxfattribs={'layer': 'T-AUTOMATYKA', 'lineweight': 20})
    r.tekst('TP07 (NTC)', (tp['x'] + 65, tp['y']), 0.95, sc, 'ML', 'T-AUTOMATYKA', gr=True, tlo=True)

    # 2. Krótkie WOD-KAN (BEZ zlewu!): PR1 (pralka + kondensat suszarki, 0,6 m → KS1) + WP1 (1,5 m → KS1) + KS-ZB!
    r.lam([(11900, -5000), (11900, -4550)], 'S-KAN', zam=False, lineweight=45)
    r.tekst('KS-ZB DN110 → zbiornik', (11900, -4500), 1.0, sc, 'BC', 'S-KAN', gr=True, tlo=True)
    r.lam([(11900, -5000), (11760, -5460), (11760, -6090)], 'S-KAN', zam=False, lineweight=30)
    r.lam([(11900, -5000), (12780, -6150)], 'S-KAN', zam=False, lineweight=32)
    r.m.add_circle((D.WPUST_WP1['x'], D.WPUST_WP1['y']), 55, dxfattribs={'layer': 'S-KAN', 'lineweight': 22})
    r.tekst('WP1 DN50 i=2%', (12780, -6260), 0.95, sc, 'TC', 'S-KAN', gr=True, tlo=True)
    r.tekst('PR1 DN50 (0,6 m) + skropliny susz.', (11820, -5780), 0.90, sc, 'ML', 'S-KAN', gr=True, tlo=True)
    # Tylko ZW do pralki PR1 (brak CWU, bo brak zlewu!)
    r.lam([(12780, -8600), (12780, -7650), (11710, -7650), (11710, -5460)], 'S-WOD-ZW', zam=False, lineweight=24)
    r.tekst('ZW20 → PR1 (brak CWU / brak zlewu)', (12050, -7560), 0.92, sc, 'BC', 'S-WOD-ZW', gr=True, tlo=True)

    # 3. Wentylacja mechaniczna W-1.03 + zsyp WK-01
    wx, wy = D.WENT['x'], D.WENT['y']
    _sym_wywiew(r, wx, wy, sc)
    r.lam([(wx - 55, wy), (wx - 55, -8600)], 'S-WENT-KANAL', zam=False, lineweight=26)
    r.lam([(wx + 55, wy), (wx + 55, -8600)], 'S-WENT-KANAL', zam=False, lineweight=26)
    _mtekst(r, 'W-1.03: 50 m³/h\n(BOOST 90 z TH01)', (wx + 100, wy + 120), 0.98, sc, 'BL', 'S-WENTYLACJA', gr=True, tlo=True)

    W = r.wymiary
    W([D.XW_G, 11900, 12780, D.XE_G], -4340, sc, 'x', -4660, 'mm', strona=1)
    W([D.YS_G, -7750, -6760, -6150, -5460, -5000, D.YN_G], 11260, sc, 'y', 11540, 'mm', strona=1)

    tab_is = [
        ('Brak zlewu (W2)', 'Zrezygnowano ze zlewu gospodarczego ZG1 i podejścia CWU w pralni (decyzja inwestora 2026-12-19) — prostsza, tańsza i suchsza instalacja!'),
        ('CO02 + LS02 (SW09)', 'Rozdzielacz KAN-therm InoxFlow 12-obw. + listwa LS02 w dolnej komorze szafy R-TECH przy wejściu (+20..+90 cm), pod szczelną przegrodą wodoodporną pod RPral.'),
        ('CO02.02 podłogówka', 'Ślimak ciągły PEX 16×2, T=150 mm, pow. 3,65 m², dł. ≈29,8 m, Q=162 W — cała otwarta posadzka (bez rur pod R-TECH, R02 i R01).'),
        ('PR1 Pralka + suszarka', 'Podejście ZW 16×2 z zaworem kulowym + 2 syfony podtynkowe DN50 (pralka + odpływ skroplin suszarki) w strefie za wysuwnym stelażem (0,6 m → KS1!).'),
        ('WP1 + KS1 + KS-ZB', 'Wpust HL510NPr Ø50 z suchym syfonem (x=12780, y=-6150, spadek 1%) chroniący przed awarią pralki i CO02 → KS1 Ø110 → wyjście w gruncie KS-ZB do zbiornika.'),
        ('W-1.03 + WK-01', 'Wywiew W-1.03 50 m³/h (auto-BOOST 90 m³/h z TH01, 2×51×132 w stropie, podcięcie D-1.03 10 mm). Zsyp WK-01 Ø300 (11920,-6760 wg PD10 — zgoda WK!).'),
    ]
    r.tabela(
        316, 396,
        [('Instalacja / punkt', 38), ('Rozwiązanie wykonawcze, trasy i wymagane uzgodnienia (W2)', 230)],
        tab_is, h=1.72, pad=0.66, tytul='ZESTAWIENIE INSTALACJI SANITARNYCH, CO I WENTYLACJI — 1.03 PRALNIA (W2)',
    )

    r.pt('LEGENDA INSTALACJI SANITARNYCH, CO I WENTYLACJI (W2):', 22, 56, 1.9, gr=True)
    for lay, txt, lx, ly in [
        ('S-CO-ZAS', 'Podłogówka CO02.02 — ślimak T=150 (3,65 m²) + wiązka 11 pętli parteru z CO02 na SW09 → 1.02', 22, 49),
        ('S-WOD-ZW', 'Instalacja wody zimnej ZW20 → pralka PR1 (brak zlewu i brak CWU w pralni!)', 22, 42),
        ('S-KAN', 'Kanalizacja DN50/110: PR1 + skropliny suszarki (0,6 m), WP1 (1,5 m) → pion KS1 Ø110 → KS-ZB', 22, 35),
        ('S-WENTYLACJA', 'Wywiew W-1.03 (50/90 m³/h, TH01 auto-BOOST, 2×51×132) + podcięcie D-1.03 10 mm', 22, 28),
    ]:
        r.p.add_line((lx, ly + 1.0), (lx + 10, ly + 1.0), dxfattribs={'layer': lay, 'lineweight': 35})
        r.pt(f'[{lay}]  {txt}', lx + 12, ly, 1.58)

    out_path = OUT_DXF / 'IS-1.03_Sanitarne_CO_Wentylacja.dxf'
    r.d.saveas(str(out_path))
    return out_path


if __name__ == '__main__':
    f1 = build_rzut_103()
    f2 = build_rozwiniecia_103()
    f3 = build_elektryka_103()
    f4 = build_sanitarne_103()
    print(f'CAD PRALNIA 1.03 W2 OK:\n  {f1}\n  {f2}\n  {f3}\n  {f4}')
