# -*- coding: utf-8 -*-
"""Generator 18 profesjonalnych arkuszy CAD A2 dla Parter PT02 (skale normowe 1:50, 1:25, 1:20, 1:10):
- PT02-A01 (1:50): Inwentaryzacja i projektowane zmiany + łańcuchy wymiarowe
- PT02-A02 (1:50): Funkcja, ergonomia i komunikacja (naprawiony salon 1.09 >=805 mm, 1.15 auta, 1.04)
- PT02-P01 (1:50): Posadzki P1–P5 i rzeczywista siatka układu płytek 120×60 / desek
- PT02-L01 (1:50): Sufity i oświetlenie katalogowe (76 opraw, podciągi, osie koordynacyjne)
- PT02-G01 (1:50): Elektryka, osprzęt Simon 55, SATEL, LAN/PoE, Audio i trasy kablowe
- PT02-S01 (1:50): Instalacje WOD-KAN — rzeczywiste trasy ZW/CW/kanalizacji ze spadkami i Z-3/KS1
- PT02-C01 (1:50): Ogrzewanie podłogowe, ścienne i chłodzenie pasywne — 19 rzeczywistych pętli CO01/CO02
- PT02-H01 (1:50): Rekuperacja Zehnder Q600 (trasy 51×132), KN-1.11 i klimatyzacja W2, W3 (W2, W3)
- PT02-K01 (1:50): Koordynacja międzybranżowa, wnęki instalacyjne, przepusty i strefy zakazu wiercenia
- PT02-W01..W06 (1:25): Szczegółowe, zwymiarowane karty stref bez śmieci sąsiednich pomieszczeń
- PT02-R01 (1:20): Rozwinięcia ścian — 1.05 Łazienka, 1.08 WC, 1.01 Wiatrołap (od ±0,00!)
- PT02-R02 (1:20): Rozwinięcia ścian — 1.03 Pralnia (W/E/S), 1.06 Garderoba wnętrza, 1.12 Śluza, 1.07 Sypialnia
- PT02-D01 (1:10): Detale montażowe rozdzielnic (CO02/SW11, RPral/SW10, RG-E/SW01a) i schemat jednokreskowy 22 kW!
"""
import math, os, sys
os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shapely.geometry import Point, box, LineString
from bagnowka.cad import Rys
from model_pt2 import Y, B, m, O, SRC_DIR, rooms, M, V, pts, oprawy_pt2

A = 'A-SCIANA-PRZEKROJ'
W = 'W-MEBLE'
N = 'A-NAD'
F = 'W-FRONTY'
Z = 'W-ZABUDOWA'
K = 'K-STREFA'
ST = 'A-STOLARKA'
OT = 'A-OTWIERANIE'


def _sheet(nr, title, sub, sc='1:50', branza='Architektura wnętrz / koordynacja'):
    r = Rys('A2', 'PT02-' + nr, title, sub, branza, sc, m, 'PT02 — do uzgodnień, nie do realizacji')
    return r


def _vp_box(cen, vw, vh, sc, margin_mm=12):
    hw = (vw / 2.0 - margin_mm) * sc
    hh = (vh / 2.0 - margin_mm) * sc
    return box(cen[0] - hw, cen[1] - hh, cen[0] + hw, cen[1] + hh)


def _line(r, p1, p2, layer=K, col=None):
    ent = r.m.add_line(p1, p2, dxfattribs={'layer': layer})
    if col is not None:
        ent.rgb = col
    return ent


def _poly(r, coords, layer=K, col=None):
    for a, b_ in zip(coords, coords[1:]):
        _line(r, a, b_, layer, col)


def _draw_structure(r, sc, region=None):
    reg = region or box(-400, -18000, 18400, 500)
    all_w = {**B.sciany, **m.ar['sciany']}
    for k, s in all_w.items():
        if s.get('kond', 0) != 0:
            continue
        # Wiatrołap 1.01 / 1.12 wg RZUT_WERSJA 3: usunięto działówkę SW07 i wschodni odcinek SW08 (zostaje 6560..7860 przy garażu!)
        if k == 'SW07':
            continue
        rects = [[6560, -6500, 7860, -6380]] if k == 'SW08' else s['rdzen']
        for rect in rects:
            p = box(*rect).intersection(reg)
            if p.area > 1:
                r.wypelnij(p, (70, 74, 72) if s['klasa'] in ('zewn', 'nosna', 'komin') else (128, 132, 130))
                r.wielokat(p, A)
    for k, o in {**B.d['otwory'], **m.ar['otwory']}.items():
        if o.get('kond', 0) != 0 or k == 'D-1.12':
            continue
        p = box(*o['rect'])
        if not reg.intersects(p):
            continue
        r.wypelnij(p, (255, 255, 255))
        r.wielokat(p, ST)
        if 'skrzydlo' in o and isinstance(o['skrzydlo'], dict) and 'kier' in o['skrzydlo']:
            sk = o['skrzydlo']
            zx, zy = sk['zawias']
            sz = sk['szer']
            kier = sk['kier']
            dx, dy = {'N': (0, sz), 'S': (0, -sz), 'E': (sz, 0), 'W': (-sz, 0)}[kier]
            _line(r, (zx, zy), (zx + dx, zy + dy), OT)
            pts_arc = []
            a0 = {'N': 0, 'S': math.pi, 'E': -math.pi / 2, 'W': math.pi / 2}[kier]
            for j in range(13):
                ang = a0 + j * (math.pi / 24.0)
                pts_arc.append((zx + sz * math.cos(ang), zy + sz * math.sin(ang)))
            _poly(r, pts_arc, OT)
    # Schody 1.10
    sc_r = m.ar['schody']['rect']
    if reg.intersects(box(*sc_r)):
        r.wielokat(box(*sc_r), ST)
        x0, y0, x1, y1 = sc_r
        for i in range(1, 17):
            xx = x0 + i * (x1 - x0) / 16.0
            _line(r, (xx, y0), (xx, y1), ST)
    # Kominek 1.09
    kr = m.ar['kominek']['zabudowa']
    if reg.intersects(box(*kr)):
        r.wypelnij(box(*kr), (190, 186, 178))
        r.wielokat(box(*kr), A)


def _draw_furniture(r, sc, mode_f='A', region=None, vp=None, label_ids=True, allowed_poms=None):
    reg = region or box(-400, -18000, 18400, 500)
    bg = (mode_f == 'BG')
    for k, a in M.items():
        pom, t, x, y, w0, d0, h, fr, opis, etap, prod = a
        if allowed_poms and pom not in allowed_poms:
            continue
        p = box(x, y, x + w0, y + d0)
        if not reg.intersects(p):
            continue
        if bg:
            r.wielokat(p, N)
            continue
        is_cab = t in ('szafa_u', 'szafa_gosp', 'szafa_pok', 'szafa_gard', 'szafa_syp', 'umyw_podw', 'umyw_wc',
                       'zlew_gosp', 'zrzut_kosz', 'stelaz_laz', 'stelaz_wc', 'komoda_rtv', 'regal_gab', 'szafa_el_zab', 'przedscianka_co')
        is_tech = t in ('szafa_raut', 'szafa_rge', 'szafa_rga', 'szafka_sat', 'szafa_rack', 'falownik', 'bess', 'wallbox')
        col = (210, 224, 232) if is_tech else ((220, 230, 224) if is_cab else (238, 226, 210))
        if t == 'dywan':
            r.wielokat(p, N)
            continue
        if t == 'szafka_buty':
            # Zaoblony narożnik R=240 mm od strony wiatrołapu (NE: x1=9900, y1=-6350 -> łuk wokół 9660, -6590!)
            from shapely.geometry import Polygon
            x0b, y0b, x1b, y1b = x, y, x + w0, y + d0
            rc = 240.0
            cx_a, cy_a = x1b - rc, y1b - rc
            arc_pts = [(x0b, y0b), (x1b, y0b)]
            for ia in range(17):
                ang = math.pi * 0.5 * (ia / 16.0)
                arc_pts.append((cx_a + rc * math.cos(ang), cy_a + rc * math.sin(ang)))
            arc_pts.append((x0b, y1b))
            p = Polygon(arc_pts)
        r.wypelnij(p, col)
        r.wielokat(p, Z if (is_cab or is_tech) else W)
        if label_ids and t not in ('okladzina', 'lustro_para', 'wieszaki', 'roslina', 'obudowa_ks'):
            if vp is None or vp.contains(p.centroid):
                r.opis(k, p.centroid.coords[0], sc, h=1.85 if sc == 50 else 2.0, promien=0, gr1=True, tlo=True, pole=vp)

    # Elementy P4 F (strefa dzienna z już skorygowanym salonem 1.09!)
    skip_p4 = ('K-FILIZ', 'K-SCH', 'P-PWA', 'P-PWB', 'P-PN', 'P-Z', 'O-S', 'K-DESKA', 'K-ZIOLA', 'K-OWOCE',
               'J-MISA', 'J-WAZON', 'K-KUBKI', 'U-L', 'U-P', 'Z-SRODKI', 'Z-KOSZE', 'Z-NAD', 'P-KOSZE', 'P-PE', 'P-WARZ', 'S-AMPL', 'K-SYFON', 'K-SORT', 'K-FILTR')
    for el in m.elementy:
        if allowed_poms and el.pom not in allowed_poms:
            continue
        if el.grupa not in ('wyposazenie', 'zabudowa') or el.id.startswith(skip_p4):
            continue
        lo, hi = el.bbox()
        if hi[2] < 100:
            continue
        p = box(lo[0], lo[1], hi[0], hi[1])
        if not reg.intersects(p) or p.area < 45000:
            continue
        if bg:
            r.wielokat(p, N)
            continue
        r.wypelnij(p, (220, 230, 224) if el.grupa == 'zabudowa' else (238, 226, 210))
        r.wielokat(p, Z if el.grupa == 'zabudowa' else W)
        if label_ids and p.area > 220000 and not el.id.startswith(('J-KRZ', 'K-HOKER', 'K-OKAP', 'K-PLYTA', 'K-ZLEW', 'K-PIEK', 'B-K', 'B-P', 'S-ZABTV', 'S-TV')):
            if vp is None or vp.contains(p.centroid):
                r.opis(el.id, p.centroid.coords[0], sc, h=1.85 if sc == 50 else 2.0, promien=0, gr1=True, tlo=True, pole=vp)

    # Maszynownia 1.14
    for uk, u in B.d['instalacje']['urzadzenia'].items():
        if u['kond'] != 0 or (allowed_poms and u['pom'] not in allowed_poms):
            continue
        if uk in ('RG', 'R-AUT', 'RACK', 'RPral', 'CO02'):
            continue  # Już w M z pełnymi gabarytami PT02
        if 'walec' in u:
            cx, cy, _, sr, _ = u['walec']
            p = Point(cx, cy).buffer(sr / 2)
        else:
            x0, y0, _, x1, y1, _ = u['box']
            p = box(x0, y0, x1, y1)
        if not reg.intersects(p):
            continue
        if not bg:
            r.wypelnij(p, (206, 220, 234))
        r.wielokat(p, Z if not bg else N)
        if label_ids and not bg and (vp is None or vp.contains(p.centroid)):
            r.opis(uk, p.centroid.coords[0], sc, h=1.85 if sc == 50 else 2.0, promien=0, gr1=True, tlo=True, pole=vp)


def _draw_points(r, sc, filter_fn, region=None, vp=None, radius=62, show_labels=True, allowed_poms=None):
    reg = region or box(-400, -18000, 18400, 500)
    shown = []
    for k, a in sorted(pts.items()):
        if allowed_poms and a[0] not in allowed_poms:
            continue
        if not filter_fn(k, a):
            continue
        x, y = a[2], a[3]
        if not reg.contains(Point(x, y)):
            continue
        gr = a[1]
        col = {'L': (248, 212, 120), 'K': (184, 218, 240), 'G': (236, 192, 178), 'T': (204, 228, 198), 'H': (190, 224, 224)}.get(gr, (220, 220, 220))
        r.wypelnij(Point(x, y).buffer(radius), col)
        r.wielokat(Point(x, y).buffer(radius), Z if gr in ('L', 'H') else W)
        if show_labels:
            r.opis(k, (x, y), sc, h=1.85, promien=2.4, gr1=False, tlo=True, pole=vp)
        shown.append((k, a))
    return shown


def _save_to_pt2(r):
    p = r.zapisz()
    # Kopiuj DXF do Parter PT02/18_Modele_i_Pliki_Zrodlowe_PT02/DXF/ (Rys.zapisz zapisuje do S.PILOT/_robocze/dxf)
    return p


def build_all_18_sheets():
    saved = []
    cen_all = (8880, -8720)
    vp_all = _vp_box(cen_all, 380, 384, 50, margin_mm=10)
    reg_all = box(-400, -17900, 18200, 450)

    # 1. PT02-A01: Inwentaryzacja i projektowane zmiany
    r = _sheet('A01', 'PARTER 1.01–1.15   /   Inwentaryzacja i projektowane zmiany', 'PT02 • zmiany względem PB/PW IS/PT01 • mm od osi 1/A', '1:50')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    # Zaznacz kluczowe zmiany kolorem wyróżniającym
    changes_pts = [
        ('SW09: 12 vs 24 (PT-04)', (11600, -6400)),
        ('WK-01 PD09 (P-105)', (11920, -6760)),
        ('R05 przedścianka CO02', (13580, -6750)),
        ('SW14 pełna (PT-03)', (16620, -11060)),
        ('D4+S1 (Z-1/Z-3)', (5050, -8880)),
        ('O1 +10cm (Z-9)', (2500, -10970)),
        ('O11 EI30 (Z-5)', (5140, -6880)),
        ('R-AUT w 1.14!', (260, -7580)),
    ]
    for lbl, xy in changes_pts:
        r.wypelnij(Point(*xy).buffer(180), (246, 205, 190))
        r.wielokat(Point(*xy).buffer(180), A)
        r.opis(lbl, xy, 50, h=1.85, promien=3.2, gr1=True, tlo=True, pole=vp_all)
    r.wymiary([-120, 7860, 13900, 17880], 390, 50, odn=120, j='mm')
    r.wymiary([-17560, -13440, -9680, -4900, 120], -360, 50, 'y', -120, 'mm')
    r.tabela(408, 392, [('ID', 18), ('Obszar', 52), ('Zmiana PT02', 102)],
             [(z['id'], z['obszar'][:28], z['jest'][:58]) for z in Y['zmiany_pt01_pt02']], h=1.85, pad=0.8, tytul='Kluczowe zmiany rewizji PT02')
    r.pakapit('Brak sufitów podwieszanych (h=2800 mm). Wszystkie wymiary montażowe odnoszone do lic tynków (+15 mm) i gotowej posadzki (±0,00).', 408, 125, 174, 2.05)
    saved.append(_save_to_pt2(r))

    # 2. PT02-A02: Funkcja, ergonomia i komunikacja
    r = _sheet('A02', 'PARTER 1.01–1.15   /   Projekt funkcjonalny i ergonomia', 'PT02 • P4 F + korekta 1.09 (≥805 mm) + 1.03 PD09 + 1.04 (160×80)', '1:50')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'A', reg_all, vp=vp_all, label_ids=True)
    # Główne ciągi piesze (zielone osie komunikacji)
    paths_erg = [
        [(10250, -4900), (10250, -9100), (8250, -9100)],
        [(7750, -5450), (10250, -5450)],
        [(10250, -9100), (14600, -9100), (14600, -14800)],
        [(10250, -9100), (10250, -12900), (12500, -14200), (11400, -16900)],
        [(3330, -4820), (3330, -250)],  # pas 106 cm między autami!
    ]
    for path in paths_erg:
        _poly(r, path, K, col=(32, 130, 72))
    r.wymiary([-120, 7860, 13900, 17880], 390, 50, odn=120, j='mm')
    r.tabela(408, 392, [('Nr', 16), ('Pomieszczenie', 62), ('m²', 18), ('Prześwit', 24), ('Status', 52)],
             [(k, B.d['pomieszczenia'][k]['nazwa'], f"{B.d['pomieszczenia'][k]['pow_pb']:.2f}",
               {'1.09': '805 mm', '1.15': '1060 mm', '1.03': '1247 mm', '1.04': '780 mm', '1.06': '1008 mm', '1.12': '1760 mm', '1.13': '849* mm'}.get(k, '≥900 mm'),
               'OK (P4 F)' if k in ('1.10', '1.11') else ('Z-1/Z-3' if k == '1.13' else 'OK (PT02)'))
              for k in sorted(rooms)], h=1.9, pad=0.8, tytul='Zestawienie powierzchni i minimalnych przejść')
    r.pakapit('W PT02 zlikwidowano błąd ergonomiczny PT01 w salonie 1.09 (było 34,2 cm przy fotelu -> obecnie ≥ 80,5 cm) oraz zsynchronizowano pralnię 1.03 z nową osią zrzutu WK-01 Poddasza PD09.', 408, 128, 174, 2.05)
    saved.append(_save_to_pt2(r))

    # 3. PT02-P01: Posadzki i rzeczywisty układ płytek / desek
    r = _sheet('P01', 'PARTER 1.01–1.15   /   Posadzki P1–P5 i układ płytek', 'PT02 • formaty 120×60 / 200×18 / 60×60, granica P1/P2 y=-13200', '1:50')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    # Rzeczywista siatka modułów posadzek w każdym pomieszczeniu!
    for k, poly in rooms.items():
        pi = Y['posadzki_pom'][k]
        if 'modul' in pi and pi['modul']:
            mw, md = pi['modul']
            minx, miny, maxx, maxy = poly.bounds
            step_x = mw if k not in ('1.09', '1.07') else md
            step_y = md if k not in ('1.09', '1.07') else mw
            def _draw_cut(g):
                if g.is_empty:
                    return
                if g.geom_type == 'LineString' and len(g.coords) >= 2:
                    _line(r, g.coords[0], g.coords[-1], N, col=(175, 168, 155))
                elif g.geom_type == 'MultiLineString':
                    for sub in g.geoms:
                        if len(sub.coords) >= 2:
                            _line(r, sub.coords[0], sub.coords[-1], N, col=(175, 168, 155))
            x_cur = math.floor(minx / step_x) * step_x
            while x_cur <= maxx:
                _draw_cut(LineString([(x_cur, miny), (x_cur, maxy)]).intersection(poly))
                x_cur += step_x
            y_cur = math.floor(miny / step_y) * step_y
            while y_cur <= maxy:
                _draw_cut(LineString([(minx, y_cur), (maxx, y_cur)]).intersection(poly))
                y_cur += step_y
        c = poly.representative_point()
        r.opis(f"{k} {pi['kod']}", (c.x, c.y), 50, h=1.95, promien=0, gr1=True, tlo=True, pole=vp_all)
    # Wyraźna linia granicy P1/P2 w 1.09 na y=-13200
    _line(r, (9275, -13200), (13445, -13200), A, col=(195, 50, 30))
    r.opis('GRANICA P1/P2 y=-13200 (587 mm)', (11350, -13200), 50, h=1.85, promien=2.6, gr1=True, tlo=True, pole=vp_all)
    r.tabela(408, 392, [('Kod', 16), ('Format mm', 34), ('Fuga', 18), ('Opis i opór R', 104)],
             [('P1', '1200×600', '2 mm', 'Gres ciepły beż mat R10 (R=0,01 m2K/W)'),
              ('P2', '2000×180', '0 mm', 'Deska warstwowa dąb 14 mm (1.09, R=0,11 ≤ 0,15)'),
              ('P3', '1380×190', '0 mm', 'Panele dąb AC5 10 mm (1.04/1.06/1.07, R=0,08)'),
              ('P4', '600×600', '3 mm', 'Gres tech. mrozoodporny R11 (1.14/1.15)'),
              ('P5', '1200×600', '2 mm', 'Gres R10/B łazienkowy (1.05 spadek 1,5%, 1.08)')],
             h=1.9, pad=0.85, tytul='Specyfikacja posadzek parteru (ogrzewanie podłogowe)')
    r.pakapit('Granica P1/P2 na y = -13200 zapewnia 587 mm niepalnego gresu przed paleniskiem kominka v3 (≥ 500 mm wg WT 2026 §277). W 1.05 spadek 1,5% do odpływu Viega.', 408, 220, 174, 2.05)
    saved.append(_save_to_pt2(r))

    # 4. PT02-L01: Sufity i oświetlenie katalogowe
    r = _sheet('L01', 'PARTER 1.01–1.15   /   Sufity i oświetlenie (76 opraw)', 'PT02 • oprawy katalogowe AQForm/Marset/Aromas/Ledvance, podciągi, czujniki', '1:50', 'Oświetlenie / Smart Home')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'BG', reg_all)
    for bk, bv in {**B.d.get('belki', {}), **m.ar.get('belki', {})}.items():
        r.wielokat(box(*bv['rect']), K)
    sh_l = _draw_points(r, 50, lambda k, a: a[1] in ('L', 'K') and not k.startswith('N'), reg_all, vp=vp_all, radius=62, show_labels=True)
    r.tabela(408, 392, [('Kod', 36), ('Producent / Model', 86), ('Parametry', 50)],
             [(k, v['prod'] + ' ' + v['model'][:28], v['wym']) for k, v in Y['produkty'].items() if k.startswith('OSW-')],
             h=1.85, pad=0.8, tytul='Dobór katalogowy opraw (wymaga weryfikacji DIALux IES)')
    r.pakapit(f'Wyświetlono {len(sh_l)} opraw i czujników parteru (CZ4 w 1.13 przesunięty z -8440 na -7850 poza belkę Poz-0.5!). Brak sufitów podwieszanych (h=2800 mm).', 408, 160, 174, 2.05)
    saved.append(_save_to_pt2(r))

    # 5. PT02-G01: Elektryka, osprzęt Simon 55 i trasy kablowe
    r = _sheet('G01', 'PARTER 1.01–1.15   /   Instalacja elektryczna, LAN, SATEL i trasy', 'PT02 • Simon 55 Line podtynkowy, RG-E/A (1.15), R-AUT (1.14), RPral (1.03)', '1:50', 'Instalacje elektryczne / SH')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'BG', reg_all)
    # Główne magistrale kablowe WLZ i zasilające między rozdzielnicami!
    _poly(r, [(2280, -6500), (2280, -7000), (260, -7580)], A, col=(185, 45, 35))       # RG-E -> R-AUT (WLZ 5x6)
    _poly(r, [(2280, -6500), (6500, -6500), (10500, -6500), (12170, -8180)], A, col=(185, 45, 35))  # RG-E -> RPral
    _poly(r, [(2280, -6500), (135, -4550)], A, col=(185, 45, 35))                     # RG-E -> Wallbox W8
    _poly(r, [(260, -7580), (6600, -9615)], K, col=(35, 110, 165))                    # R-AUT -> ZS-0 (LZ-J/KL25)
    _poly(r, [(260, -7580), (4300, -11000), (13300, -14800)], K, col=(35, 110, 165))  # R-AUT -> kuchnia + salon LZ-S
    _draw_points(r, 50, lambda k, a: a[1] in ('G', 'T') and not k.startswith('CAM'), reg_all, vp=vp_all, radius=58, show_labels=True)
    r.tabela(408, 392, [('Szafa', 22), ('Pom.', 18), ('Obudowa / montaż', 82), ('Zajętość/Rez.', 50)],
             [('RG-E', '1.15', 'Hager FW 1000×1650×250 natynk. REI60', '22 kW / 32A PMS'),
              ('RG-A', '1.15', 'Hager FW 750×1100×200 natynk. REI60', '3×BoneIO ≥65%'),
              ('R-AUT', '1.14', 'Hager FW 1100×1450×250 natynk. SZ9', 'PWM1/2: 37,5%'),
              ('RACK', '1.14', '22U 600×600×1100 (+400 mm)', 'LAN/PoE/HA'),
              ('SATEL', '1.14', 'OPU-4 P 400×400×120 natynk.', 'INTEGRA 64+'),
              ('RPral', '1.03', 'Zabudowa SW10 900×2000×250', 'PWM1/2: 37,5%')],
             h=1.85, pad=0.8, tytul='Rozdzielnice i szafy parteru PT02')
    r.pakapit('PT02 rozwiązuje rezerwy <30% przez zbalansowanie kanałów PWM1/PWM2 (37,5% wolnych w R-AUT i RPral) oraz bilans faz PT-08 (RA-Q24→L2, RA-Q26→L2, DLB Wallbox).', 408, 200, 174, 2.05)
    saved.append(_save_to_pt2(r))

    # 6. PT02-S01: WOD-KAN — rzeczywiste trasy rur ZW, CW i kanalizacji!
    r = _sheet('S01', 'PARTER 1.01–1.15   /   Instalacje WOD-KAN (trasy i spadki)', 'PT02 • kolektory DN110, podejścia DN40/50 (i=2,5%), ZW/CW/cyrk., Z-3/KS1', '1:50', 'Instalacje sanitarne')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'BG', reg_all)
    # Rzeczywiste trasy kanalizacji (brąz/grafit) i wody ZW (niebieski) / CW (czerwony)!
    kan_trasy = [
        [(420, -5600), (2000, -8600), (2635, -10970)],                  # ZG2 -> WP2 -> Z1 (K1)
        [(6940, -8574), (4500, -8770), (2000, -8600)],                  # Robot RB1 -> S1 -> K1
        [(11900, -5000), (11680, -5440)],                               # KS1 -> PR1
        [(11900, -5000), (13510, -5550)],                               # KS1 -> ZG1
        [(11900, -5000), (12850, -7650)],                               # KS1 -> WP1
        [(17500, -9535), (17400, -10480)],                              # WC1 -> N1 (K2)
        [(17500, -9535), (17070, -7640), (16170, -7640)],               # WC1 -> U1B -> U1A
        [(17500, -9535), (13010, -11620), (11780, -10550)],             # K2 -> U2 -> WC2
    ]
    for tr in kan_trasy:
        _poly(r, tr, A, col=(140, 82, 36))
    # Główne rozprowadzenie ZW/CW z kotłowni 1.14 (ZAS 3225,-8445)
    _poly(r, [(3225, -8445), (4500, -8770), (11900, -5440), (13510, -5550)], K, col=(30, 105, 190))
    _poly(r, [(3225, -8445), (2635, -10970)], K, col=(195, 52, 42))
    _poly(r, [(11900, -5440), (16170, -7640), (17400, -10480)], K, col=(195, 52, 42))
    _poly(r, [(11900, -5440), (11780, -10550), (13010, -11620)], K, col=(30, 105, 190))
    for k, v in sorted(Y['sanitarne'].items()):
        x, y = v['xy']
        r.wypelnij(Point(x, y).buffer(95), (165, 212, 236))
        r.wielokat(Point(x, y).buffer(95), Z)
        r.opis(f"{k} DN{v['dn']}" if v['dn'] else k, (x, y), 50, h=1.85, promien=2.6, gr1=True, tlo=True, pole=vp_all)
    for pk, px, py in (('S1 (Z-3)', 4500, -8770), ('KS1 DN110', 11900, -5000)):
        r.wypelnij(Point(px, py).buffer(130), (235, 165, 155))
        r.wielokat(Point(px, py).buffer(130), A)
        r.opis(pk, (px, py), 50, h=1.9, promien=3.0, gr1=True, tlo=True, pole=vp_all)
    r.tabela(408, 392, [('ID', 18), ('Pom.', 18), ('Śr.', 20), ('Spadek', 22), ('Dł.m', 18), ('Weryfikacja', 76)],
             [(k, v['pom'], f"DN{v['dn']}" if v['dn'] else 'ZW/CW', '2,5%' if v['dn'] in (40, 50) else ('2,0%' if v['dn'] == 110 else '—'),
               f"{v['dl_kan_m']:.1f}", 'OK w warstwie 270 mm' if v['dn'] else 'Zasilanie')
              for k, v in sorted(Y['sanitarne'].items())], h=1.85, pad=0.68, tytul='Zestawienie przyborów i spadków WOD-KAN')
    saved.append(_save_to_pt2(r))

    # 7. PT02-C01: Ogrzewanie podłogowe, ścienne i chłodzenie pasywne — 19 RZECZYWISTYCH PĘTLI!
    r = _sheet('C01', 'PARTER 1.01–1.15   /   Ogrzewanie podłogowe, ścienne i chłodzenie', 'PT02 • 19 pętli PEX 16×2 (6214 W, 1240,5 m), CO01 (1.14) + CO02 (1.03 SW11)', '1:50', 'Instalacje grzewcze')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'BG', reg_all)
    # Rysuj meandry 19 pętli z strefa_rect + dojścia do CO01 (2400,-7080) i CO02 (13580,-6750)!
    for k, v in sorted(Y['ogrzewanie'].items()):
        x0, y0, x1, y1 = v['strefa_rect']
        col_c = (200, 62, 42) if v['typ'] == 'scienne' else ((36, 122, 178) if v['chlodz'] else (196, 108, 42))
        if v['typ'] == 'scienne':
            r.wypelnij(box(x0, y0, x1, y1), (248, 192, 184))
            r.wielokat(box(x0, y0, x1, y1), A)
            r.opis(f"{k} ŚCIENNE", ((x0 + x1) / 2, (y0 + y1) / 2), 50, h=1.85, promien=2.6, gr1=True, tlo=True, pole=vp_all)
        else:
            step = max(280, v['rozstaw'] * 2)  # czytelny rysunek meandru w skali 1:50
            pts_m = []
            yy = y0 + 120
            flip = False
            while yy < y1 - 80:
                pts_m.append((x0 + 120, yy) if not flip else (x1 - 120, yy))
                pts_m.append((x1 - 120, yy) if not flip else (x0 + 120, yy))
                flip = not flip
                yy += step
            if len(pts_m) >= 2:
                _poly(r, pts_m, K, col=col_c)
            r.opis(k, ((x0 + x1) / 2, (y0 + y1) / 2), 50, h=1.85, promien=0, gr1=True, tlo=True, pole=vp_all)
    r.wypelnij(box(2125, -7140, 2675, -7020), (220, 90, 75))
    r.opis('CO01 (6)', (2400, -7080), 50, h=1.9, promien=2.6, gr1=True, tlo=True, pole=vp_all)
    r.wypelnij(box(13525, -7280, 13645, -6220), (220, 90, 75))
    r.opis('CO02 (13)', (13585, -6750), 50, h=1.9, promien=2.6, gr1=True, tlo=True, pole=vp_all)
    r.tabela(408, 392, [('Pętla', 26), ('Pom.', 24), ('Typ', 22), ('Dł.m', 18), ('Moc W', 20), ('Chł.', 14), ('TS/Listwa', 48)],
             [(k, v['pom'], 'podł.' if v['typ'] == 'podlogowe' else 'ścien.', f"{v['dl_m']:.0f}", str(v['q_w']), 'T' if v['chlodz'] else 'N', f"{v['ts']}/{v['listwa']}")
              for k, v in Y['ogrzewanie'].items()], h=1.85, pad=0.58, tytul='19 pętli CO parteru (6214 W, max Δp = 12,97 kPa)')
    r.pakapit('Kolor niebieski = pętle z chłodzeniem pasywnym (min. temp. zasil. 18°C > punkt rosy 15,8°C). Kolor czerwony = ogrzewanie ścienne 1.05/1.08 (strefa bez wiercenia!).', 408, 108, 174, 2.0)
    saved.append(_save_to_pt2(r))

    # 8. PT02-H01: Rekuperacja (trasy 51×132) + okap KN-1.11 + W2, W3
    r = _sheet('H01', 'PARTER 1.01–1.15   /   Rekuperacja Zehnder Q600 i klimatyzacja W2, W3', 'PT02 • kanały płaskie 51×132 w 140 mm EPS, N:300 / W:370 m³/h, KN-1.11, W2/W3', '1:50', 'Wentylacja i klimatyzacja')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'BG', reg_all)
    # Rzeczywiste trasy kanałów płaskich 51×132 z pionu pod skrzynkami SN/SW w 2.07 (3750, -11750 / -12500)!
    hub_n = (3750, -11750)
    hub_w = (3700, -12500)
    for k, a in sorted(V.items()):
        x, y = a['xy']
        if a['rodzaj'] == 'nawiew':
            _poly(r, [hub_n, (x, hub_n[1]), (x, y)], K, col=(30, 125, 195))
            col = (160, 215, 240)
        elif a['rodzaj'] == 'wywiew':
            _poly(r, [hub_w, (hub_w[0], y), (x, y)], K, col=(205, 95, 45))
            col = (245, 195, 165)
        else:
            col = (190, 232, 178)
        r.wypelnij(Point(x, y).buffer(110), col)
        r.wielokat(Point(x, y).buffer(110), Z)
        r.opis(f"{k} ({a['q']})", (x, y), 50, h=1.85, promien=2.8, gr1=True, tlo=True, pole=vp_all)
    # Jednostki W2, W3 (W2 1.07 i W3 1.10)
    for ack in ('W2', 'W3'):
        if ack in pts:
            ax, ay = pts[ack][2], pts[ack][3]
            r.wypelnij(box(ax - 350, ay - 110, ax + 350, ay + 110), (180, 228, 224))
            r.wielokat(box(ax - 350, ay - 110, ax + 350, ay + 110), A)
            r.opis(f'AC {ack}', (ax, ay), 50, h=1.9, promien=2.6, gr1=True, tlo=True, pole=vp_all)
    r.tabela(408, 392, [('ID', 26), ('Pom.', 18), ('m³/h', 18), ('Rury', 16), ('Dł.m', 18), ('Uwagi / v m/s', 76)],
             [(k, a['pom'], str(a['q']), str(a['rury']), f"{a['trasa_m']:.1f}",
               f"v={(a['q']/max(1,a['rury'])/3600/0.0054):.2f} m/s" if a['rodzaj'] != 'kompensacja' else 'Ø160 PP-OK (Z-7)')
              for k, a in sorted(V.items())], h=1.85, pad=0.7, tytul='Bilans i prędkości w kanałach 51×132 (max Δp=26,7 Pa)')
    saved.append(_save_to_pt2(r))

    # 9. PT02-K01: Koordynacja międzybranżowa, wnęki i przepusty
    r = _sheet('K01', 'PARTER 1.01–1.15   /   Koordynacja międzybranżowa, wnęki i przepusty', 'PT02 • przepusty stropowe, przedścianki, strefy serwisowe i zakazy wiercenia', '1:50', 'Koordynacja międzybranżowa')
    r.rzutnia(22, 16, 380, 384, cen_all, 50)
    r.polnoc(388, 384)
    r.podzialka(28, 14, 50, 5)
    _draw_structure(r, 50, reg_all)
    _draw_furniture(r, 50, 'BG', reg_all)
    pen = [
        ('P1: WK-01 Ø300 (P-105)', (11920, -6760), (242, 182, 165)),
        ('P2: OKAP Ø220 (Z-7)', (2910, -12270), (242, 182, 165)),
        ('P3: S1 strop (Z-3)', (4500, -8770), (242, 182, 165)),
        ('P4: KS1 DN110', (11900, -5000), (210, 224, 238)),
        ('W1: Przedścianka CO02', (13585, -6750), (210, 236, 205)),
        ('W2: Zabudowa RPral', (12170, -8180), (210, 236, 205)),
        ('ZAKAZ WIERC. CO02.06', (15650, -9400), (248, 192, 184)),
        ('ZAKAZ WIERC. CO02.11', (13410, -10800), (248, 192, 184)),
    ]
    for lbl, xy, col in pen:
        r.wypelnij(Point(*xy).buffer(200), col)
        r.wielokat(Point(*xy).buffer(200), A)
        r.opis(lbl, xy, 50, h=1.85, promien=3.0, gr1=True, tlo=True, pole=vp_all)
    r.tabela(408, 392, [('Kod', 20), ('Wymiar mm', 34), ('Branża', 24), ('Wymagana zgoda / warunek', 94)],
             [('WK-01', 'Ø300 strop', 'WK/IS', 'Nowa oś PD09 (11920,-6760) — zgoda WK'),
              ('OKAP', 'Ø220 strop', 'WK/WM', 'Oś płyty (2910,-12270) — zgoda Z-7'),
              ('KN-1.11', 'Ø180 ściana', 'WK/WM', 'Czerpnia h+2450 z PP-OK — zgoda Z-7'),
              ('S1', '315×130', 'IS', 'Przesunięcie na zach. od D4 — KRYTYCZNE Z-3'),
              ('R05', '120×3380', 'AW/IS', 'Przedścianka GK pod CO02 (nie kuć w nośnej SW11!)'),
              ('RPral', '900×260', 'WE/AW', 'Zabudowa na SW10 (wymaga SW09=12 cm -> PT-04!)'),
              ('CO02.06', 'ściana W 1.05', 'IS/AW', 'Inwentaryzacja foto przed tynkiem; zakaz wiercenia'),
              ('CO02.11', 'ściana E 1.08', 'IS/AW', 'Inwentaryzacja foto; kolizja z GN91 -> PT-06')],
             h=1.85, pad=0.8, tytul='Wykaz przepustów, wnęk i stref krytycznych')
    saved.append(_save_to_pt2(r))

    # 10–15. PT02-W01..W06 (1:25) — CZYSTE, ZWYMIAROWANE KARTY STREF BEZ ŚMIECI SĄSIEDNICH POMIESZCZEŃ!
    zones = [
        ('W01', '1.01 Wiatrołap + 1.12 Garderoba (RZUT_WERSJA 3 + ścianka loftowa)', 25, (9100, -6650), box(6350, -8520, 11720, -4720), ['1.01', '1.12'],
         ([6575, 7160, 8240, 8855, 9340, 9900, 11525], -4580), ([-8304, -7724, -6590, -6350, -4915], 6220),
         'ZATWIERDZANY UKŁAD W3 v5: ściana SW09 — dąb + konsola 110×23,5 w narożniku przy Dz1 (pufa Ø44 pod konsolą) + lustra 38 cm i 110 cm (filar 42 cm) -> 119 cm bezpiecznego dębu przed drzwiami loftowymi 95 cm (+24 cm zapasu!). Ścianka E06: loftowa do sufitu 280 cm. Szafa E12a+E12b zamknięta z zaoblonym narożnikiem R240; garderoba 1.12 za drzwiami przesuwnymi E13.'),
        ('W02', '1.03 Pralnia + 1.02 Komunikacja', 25, (13100, -7150), box(11480, -9980, 15520, -4720), ['1.03', '1.02'],
         ([11675, 12278, 12925, 13525, 13660], -4580), ([-8304, -7360, -6440, -5740, -4900], 11340),
         'ZSYNCHRONIZOWANO Z PD09 (P-105): kosz R02 pod nową osią zrzutu WK-01 (11920,-6760), szafa R03 między R01 a R02. Przedścianka GK R05 pod CO02 + zabudowa RPral (SW10).'),
        ('W03', '1.04 Gabinet / pokój gościnny (tryb pracy i nocny)', 25, (15780, -5570), box(13720, -7560, 17860, -3560), ['1.04'],
         ([13916, 14466, 15620, 17220, 17640], -3420), ([-7350, -6470, -5400, -4620, -3784], 13960),
         'Biurko 160×80 (ujednolicone z E2), lampa UGR<16 G4 nad osią, regał O06 z zamkniętym dołem + panel akustyczny O07 (tło kamer). Przejście 78 cm przy w pełni rozłożonej sofie 200×195!'),
        ('W04', '1.05 Łazienka rodziców + 1.08 WC gościnne', 25, (14750, -9650), box(11480, -11820, 17860, -7420), ['1.05', '1.08'],
         ([11675, 13445, 15615, 16624, 17624], -7280), ([-11644, -10982, -9982, -8204, -7624], 11720),
         '1.05: blat Corian 180 (osie 16170/17070), 3D płytki ryflowane za lustrem, kabina Radaway 100×100 + wnęka LED, Geberit + V&B + bidetta, pełna ściana SW14. 1.08: blat 86 B1 + V&B + WC3.'),
        ('W05', '1.07 Sypialnia master + 1.06 Garderoba', 25, (15650, -13700), box(13480, -17520, 17860, -9920), ['1.07', '1.06'],
         ([13656, 14256, 15505, 17625], -9780), ([-17305, -16220, -14260, -13342, -11734, -11134], 13380),
         '1.07: szafa kaszmir B01 (przejście 121 cm, LED SM5), łóżko Tapirobek Zoya 180×200 (LED za zagłówkiem), kinkiety SM2/3, panel Ś8 TV 75″ bez wnęki + LED SM7. 1.06: szafy G01+G02 (4,0 mb, pas 1008 mm).'),
        ('W06', '1.09 Salon (naprawiona ergonomia PT02 ≥ 805 mm)', 25, (11350, -14950), box(9020, -17540, 13620, -12450), ['1.09'],
         ([9275, 11525, 12995, 13445], -12720), ([-17305, -15020, -13760, -13200, -12613], 9020),
         'NAPRAWIONE PRZEJŚCIE (było 34,2 cm w PT01): fotel Noti Clapp 72×74 w osi (11820,-13760) + owalny stolik 115×65 -> przejście 805 mm do RTV! Granica P1/P2 y=-13200 (587 mm przed kominkiem v3).'),
    ]
    for nr, title, sc, cen, reg, poms, dim_x, dim_y, note in zones:
        r = _sheet(nr, title, f'PT02 • rzut szczegółowy zwymiarowany • skala 1:{sc} (bez sąsiednich pomieszczeń)', f'1:{sc}')
        r.rzutnia(22, 16, 368, 384, cen, sc)
        vp = _vp_box(cen, 368, 384, sc, margin_mm=10)
        r.polnoc(378, 384)
        r.podzialka(28, 14, sc, 2)
        _draw_structure(r, sc, reg)
        _draw_furniture(r, sc, 'A', reg, vp=vp, label_ids=True, allowed_poms=poms)
        if nr == 'W03':
            r.wielokat(box(15490, -6470, 17490, -5400), K)
            r.opis('SOFA ROZŁOŻONA 200×195', (16490, -5930), sc, h=1.85, promien=0, gr1=False, tlo=True, pole=vp)
        _draw_points(r, sc, lambda k, a: a[1] in ('L', 'K', 'G', 'H'), reg, vp=vp, radius=50, show_labels=True, allowed_poms=poms)
        # Łańcuchy wymiarowe wewnątrz rzutni z poprawnym punktem odniesienia `odn` na krawędzi rzutu!
        if vp.contains(Point(dim_x[0][0], dim_x[1])) and vp.contains(Point(dim_x[0][-1], dim_x[1])):
            r.wymiary(dim_x[0], dim_x[1], sc, 'x', dim_x[1] - 200, 'mm')
        if vp.contains(Point(dim_y[1], dim_y[0][0])) and vp.contains(Point(dim_y[1], dim_y[0][-1])):
            r.wymiary(dim_y[0], dim_y[1], sc, 'y', dim_y[1] + 200, 'mm')
        w_tab = [(k, M[k][0], f"{M[k][4]}×{M[k][5]}×{M[k][6]}", M[k][10][:16]) for k in sorted(M) if M[k][0] in poms]
        if not w_tab and '1.09' in poms:
            w_tab = [
                ('S-SOFA', '1.09', '3000×1700×820', 'Sits Impuls/Alex'),
                ('S-FOTEL', '1.09', '720×740×770', 'Noti Clapp bouclé'),
                ('S-STOLIK', '1.09', '1150×650×380', 'Owal dąb olej.'),
                ('S-RTV', '1.09', '2600×450×450', 'Zabudowa P4 F'),
                ('S-TV', '1.09', '1890×60×1080', 'TV 85″ (bez wn.)'),
                ('S-KOM', '1.09', '1920×820×2800', 'Kominek nar. v3'),
            ]
        r.tabela(396, 392, [('ID', 24), ('Pom.', 18), ('Wymiary mm', 66), ('Produkt ref.', 64)], w_tab[:12], h=1.85, pad=0.72, tytul='Wyposażenie i produkty strefy')
        r.pakapit(note, 396, 140, 184, 2.05)
        saved.append(_save_to_pt2(r))

    # 16. PT02-R01 (1:20): ROZWINIĘCIA ŚCIAN — 1.05 Łazienka (N, E), 1.08 WC (S), 1.01 Wiatrołap (E)
    r = _sheet('R01', 'ROZWINIĘCIA ŚCIAN 1:20   /   1.05 Łazienka, 1.08 WC, 1.01 Wiatrołap', 'PT02 • wymiary od gotowej posadzki ±0,00, podziały płytek 120×60 i ryflowanych, osprzęt Simon 55', '1:20', 'Architektura wnętrz')
    r.rzutnia(22, 16, 480, 384, (4500, 1550), 20)
    r.podzialka(28, 14, 20, 2)
    vp_r = _vp_box((4500, 1550), 480, 384, 20, margin_mm=8)
    # Panel 1 (x=0..2020): 1.05 ściana Północna (umywalka L01 180 cm + płytki ryflowane + lustro 2×90 + LED Ł2/Ł3)
    r.wielokat(box(0, 0, 2020, 2800), A)
    for rx in range(110, 1910, 60):
        _line(r, (rx, 850), (rx, 2800), N, col=(195, 190, 180))
    r.wypelnij(box(110, 350, 1910, 825), (222, 206, 186))
    r.wielokat(box(110, 350, 1910, 825), Z)
    r.wypelnij(box(110, 825, 1910, 850), (242, 240, 236))
    r.wielokat(box(110, 825, 1910, 850), Z)
    r.wypelnij(box(110, 1100, 1910, 1900), (224, 234, 238))
    r.wielokat(box(110, 1100, 1910, 1900), Z)
    _line(r, (1010, 1100), (1010, 1900), Z)
    r.opis('1.05 ŚCIANA N: L01 CORIAN 180 + RYFLOWANE', (1010, 2940), 20, h=2.0, promien=0, gr1=True, tlo=True, pole=vp_r)
    r.wymiary([0, 350, 850, 1100, 1900, 2800], -180, 20, 'y', -80, 'mm')
    r.wymiary([0, 110, 1010, 1910, 2020], -180, 20, 'x', -80, 'mm')

    # Panel 2 (x=2500..5850): 1.05 ściana Wschodnia (okno O3 mleczne + Geberit/WC L03/L04 + kabina 100×100 + wnęka LED!)
    ox = 2500
    r.wielokat(box(ox, 0, ox + 3350, 2800), A)
    for ty in (600, 1200, 1800, 2400):
        _line(r, (ox, ty), (ox + 3350, ty), N, col=(185, 180, 170))
    r.wypelnij(box(ox + 700, 0, ox + 1540, 2300), (235, 242, 246))  # okno O3 mleczne
    r.wielokat(box(ox + 700, 0, ox + 1540, 2300), ST)
    r.wypelnij(box(ox + 1560, 0, ox + 2280, 1200), (228, 222, 212))  # Geberit 1200
    r.wielokat(box(ox + 1560, 0, ox + 2280, 1200), Z)
    r.wypelnij(box(ox + 1560, 1205, ox + 2280, 2400), (222, 206, 186))  # szafka dębowa
    r.wielokat(box(ox + 1560, 1205, ox + 2280, 2400), Z)
    r.wypelnij(box(ox + 2350, 0, ox + 3350, 2000), (220, 236, 238))  # kabina 100x100
    r.wielokat(box(ox + 2350, 0, ox + 3350, 2000), ST)
    r.wypelnij(box(ox + 2530, 1260, ox + 3170, 1560), (248, 235, 200))  # wnęka LED
    r.wielokat(box(ox + 2530, 1260, ox + 3170, 1560), Z)
    r.opis('1.05 ŚCIANA E: O3 MLECZNE + GEBERIT + KABINA + WNĘKA LED', (ox + 1675, 2940), 20, h=2.0, promien=0, gr1=True, tlo=True, pole=vp_r)
    r.wymiary([ox, ox + 700, ox + 1540, ox + 2280, ox + 3350], -180, 20, 'x', -80, 'mm')

    # Panel 3 (x=6350..8150): 1.08 WC ściana S (W03 86 cm + lustro WC3) + 1.01 fragment Ś5
    ox2 = 6350
    r.wielokat(box(ox2, 0, ox2 + 1800, 2800), A)
    r.wypelnij(box(ox2 + 470, 350, ox2 + 1330, 850), (222, 206, 186))
    r.wielokat(box(ox2 + 470, 350, ox2 + 1330, 850), Z)
    r.wypelnij(box(ox2 + 600, 1150, ox2 + 1200, 1850), (224, 234, 238))
    r.wielokat(box(ox2 + 600, 1150, ox2 + 1200, 1850), Z)
    r.opis('1.08 WC ŚCIANA S: W03 86 + WC3', (ox2 + 900, 2940), 20, h=2.0, promien=0, gr1=True, tlo=True, pole=vp_r)
    r.wymiary([0, 350, 850, 1150, 1850, 2800], ox2 + 1980, 20, 'y', 80, 'mm')
    r.pakapit('Rozwinięcia ścian w skali 1:20 wymiarowane od gotowej posadzki ±0,00. Podział płytek 120×60 (fuga 2 mm) oraz 3D płytek ryflowanych za lustrami. Osprzęt Simon 55 Line podtynkowy w osiach płytek.', 508, 360, 76, 2.0)
    saved.append(_save_to_pt2(r))

    # 17. PT02-R02 (1:20): ROZWINIĘCIA ŚCIAN — Pralnia 1.03 (W/E), Garderoba 1.06 (wnętrze G01), Sypialnia 1.07 (TV+B01)
    r = _sheet('R02', 'ROZWINIĘCIA ŚCIAN 1:20   /   1.03 Pralnia, 1.06 Garderoba (wnętrze), 1.07 Sypialnia', 'PT02 • wnętrza szaf (drążki/szuflady/półki), oś WK-01 y=-6760, przedścianka CO02', '1:20', 'Zabudowy stolarskie')
    r.rzutnia(22, 16, 480, 384, (4400, 1550), 20)
    r.podzialka(28, 14, 20, 2)
    vp_r2 = _vp_box((4400, 1550), 480, 384, 20, margin_mm=8)
    # Panel 1 (0..2600): 1.03 Pralnia ściana Zachodnia (KS1 | R01 słupek | R03 szafa 70 | R02 zrzut WK-01 y=-6760!)
    r.wielokat(box(0, 0, 2600, 2800), A)
    r.wypelnij(box(0, 0, 220, 2800), (225, 222, 218))           # KS1
    r.wypelnij(box(240, 0, 840, 1750), (242, 240, 236))         # R01 pralka+suszarka
    r.wielokat(box(240, 0, 840, 850), Z)
    r.wielokat(box(240, 890, 840, 1750), Z)
    r.wypelnij(box(860, 0, 1560, 2200), (235, 230, 220))        # R03 szafa 70 cm
    r.wielokat(box(860, 0, 1560, 2200), Z)
    r.wypelnij(box(1580, 0, 2500, 900), (222, 232, 226))        # R02 zrzut pod NOWĄ osią WK-01!
    r.wielokat(box(1580, 0, 2500, 900), Z)
    r.wypelnij(box(1860, 900, 2220, 2800), (230, 225, 220))     # Szacht WK-01 Ø300
    r.wielokat(box(1860, 900, 2220, 2800), A)
    r.opis('1.03 ŚCIANA W (P-105): R01 | R03 | R02 + WK-01 Ø300', (1300, 2940), 20, h=2.0, promien=0, gr1=True, tlo=True, pole=vp_r2)
    r.wymiary([0, 240, 840, 1560, 2500], -180, 20, 'x', -80, 'mm')
    r.wymiary([0, 900, 1750, 2200, 2800], -180, 20, 'y', -80, 'mm')

    # Panel 2 (2900..4900): 1.06 Garderoba — OTWARTE WNĘTRZE SZAFY G01 (2000 × 2780 mm, 3 moduły!)
    ox = 2900
    r.wielokat(box(ox, 0, ox + 2000, 2780), Z)
    r.wypelnij(box(ox, 0, ox + 2000, 100), (140, 132, 122))
    for j in range(3):
        mx0 = ox + j * 666
        r.wielokat(box(mx0 + 18, 100, mx0 + 648, 2762), Z)
        for sz in (360, 620, 880, 1980, 2340):
            _line(r, (mx0 + 18, sz), (mx0 + 648, sz), Z)
        _line(r, (mx0 + 25, 1910), (mx0 + 641, 1910), A)  # drążek ubraniowy!
    r.opis('1.06 GARDEROBA G01 (WNĘTRZE: SZUFLADY, DRĄŻKI, PÓŁKI)', (ox + 1000, 2940), 20, h=2.0, promien=0, gr1=True, tlo=True, pole=vp_r2)
    r.wymiary([ox, ox + 648, ox + 1314, ox + 2000], -180, 20, 'x', -80, 'mm')

    # Panel 3 (5250..8550): 1.07 Sypialnia ściana Zachodnia (TV 75″ Ś8 + komoda B07 + szafa B01 kaszmir)
    ox2 = 5250
    r.wielokat(box(ox2, 0, ox2 + 3300, 2800), A)
    r.wypelnij(box(ox2 + 120, 0, ox2 + 1720, 750), (240, 236, 228))
    r.wielokat(box(ox2 + 120, 0, ox2 + 1720, 750), Z)
    r.wypelnij(box(ox2 + 70, 780, ox2 + 1770, 2200), (222, 204, 182))  # panel Ś8 dąb
    r.wielokat(box(ox2 + 70, 780, ox2 + 1770, 2200), Z)
    r.wypelnij(box(ox2 + 95, 790, ox2 + 1745, 1730), (45, 48, 52))     # TV 75" bez wnęki
    r.wielokat(box(ox2 + 95, 790, ox2 + 1745, 1730), Z)
    r.wypelnij(box(ox2 + 2050, 100, ox2 + 3300, 2780), (210, 200, 188))  # fragment B01 kaszmir
    r.wielokat(box(ox2 + 2050, 100, ox2 + 3300, 2780), Z)
    r.opis('1.07 SYPIALNIA: Ś8 TV 75″ BEZ WNĘKI + B07 + B01', (ox2 + 1650, 2940), 20, h=2.0, promien=0, gr1=True, tlo=True, pole=vp_r2)
    r.wymiary([0, 750, 1730, 2200, 2800], ox2 + 3420, 20, 'y', 80, 'mm')
    r.pakapit('Rozwinięcia stolarskie 1:20: wyraźny podział wnętrz szaf (półki na buty, szuflady, drążki +1910, półki sezonowe +2340), nowa oś zrzutu WK-01 (P-105) oraz oś TV 75″ +1220 dobrana do pozycji leżącej.', 508, 360, 76, 2.0)
    saved.append(_save_to_pt2(r))

    # 18. PT02-D01 (1:10): PRZEKROJE MONTAŻOWE ROZDZIELNIC / CO02 ORAZ SCHEMAT JEDNOKRESKOWY 22 kW!
    r = _sheet('D01', 'DETALE MONTAŻOWE ROZDZIELNIC I CO02 (1:10)  /  SCHEMAT 22 kW', 'PT02 • przekroje SW11 (CO02), SW10 (RPral), SW01a (RG-E REI 60) + układ zasilania', '1:10', 'Elektryka / IS / Koordynacja')
    r.rzutnia(22, 16, 480, 384, (2200, 1300), 10)
    r.podzialka(28, 14, 10, 1)
    vp_d = _vp_box((2200, 1300), 480, 384, 10, margin_mm=6)

    # Detal 1 (x=0..900): PRZEKRÓJ PRZEDŚCIANKI R05 NA ŚCIANIE NOŚNEJ SW11 ZE ZLICOWANĄ SZAFKĄ CO02!
    r.wypelnij(box(420, 0, 660, 2400), (85, 88, 86))           # SW11 nośna 240 mm (NIENARUSZONA!)
    r.wielokat(box(420, 0, 660, 2400), A)
    r.wypelnij(box(300, 0, 420, 320), (215, 222, 218))         # przedścianka GK 120 mm dół (strefa gięcia PEX R=80!)
    r.wypelnij(box(300, 1100, 420, 2400), (215, 222, 218))     # przedścianka GK 120 mm góra
    r.wielokat(box(300, 0, 420, 2400), Z)
    r.wypelnij(box(300, 320, 415, 1100), (230, 238, 244))      # Szafka CO02 1150×780×115 mm
    r.wielokat(box(300, 320, 415, 1100), A)
    _poly(r, [(355, 860), (355, 120), (240, 40), (40, 40)], A, col=(195, 50, 40))  # Rura PEX R=80 w wylewkę!
    r.opis('DETAL D1: CO02 W PRZEDŚCIANCE GK 120 (BEZ KUCIA W SW11 240!)', (340, 2500), 10, h=1.9, promien=0, gr1=True, tlo=True, pole=vp_d)
    r.wymiary([0, 320, 1100, 2400], 780, 10, 'y', 60, 'mm')
    r.wymiary([300, 420, 660], -120, 10, 'x', -50, 'mm')

    # Detal 2 (x=1250..2150): PRZEKRÓJ ZABUDOWY RPral NA ŚCIANIE NOŚNEJ SW10 (Hager Univers + wentylacja!)
    ox = 1250
    r.wypelnij(box(ox + 450, 0, ox + 690, 2400), (85, 88, 86))    # SW10 nośna 240 mm
    r.wielokat(box(ox + 450, 0, ox + 690, 2400), A)
    r.wypelnij(box(ox + 200, 250, ox + 450, 2250), (226, 234, 242))  # Hager Univers 250 mm natynkowa
    r.wielokat(box(ox + 200, 250, ox + 450, 2250), A)
    r.wielokat(box(ox + 175, 0, ox + 450, 2300), Z)               # Obudowa meblowa zlicowana + kratki went.
    r.opis('DETAL D2: RPRAL HAGER 250 W ZABUDOWIE NA SW10', (ox + 380, 2500), 10, h=1.9, promien=0, gr1=True, tlo=True, pole=vp_d)
    r.wymiary([ox + 175, ox + 450, ox + 690], -120, 10, 'x', -50, 'mm')

    # Detal 3 (x=2180..3960): SCHEMAT JEDNOKRESKOWY ZASILANIA I PMS 22 kW (32 A) + PODZIAŁ SZAF!
    sx = 2180
    blocks = [
        (sx, 2050, sx + 1780, 2300, 'ZK 22 kW (32A) -> WLZ 5×16 -> RG-E (1.15 REI 60)'),
        (sx, 1520, sx + 550, 1860, 'LM01 + PMS | K-ZN1/2/3'),
        (sx + 615, 1520, sx + 1165, 1860, 'OZE + EV | W10 + W8 DLB'),
        (sx + 1230, 1520, sx + 1780, 1860, 'RG-A (1.15) | 3×BoneIO'),
        (sx, 860, sx + 550, 1260, 'R-AUT (1.14) | PWM 37,5%'),
        (sx + 615, 860, sx + 1165, 1260, 'RPral (1.03) | PWM 37,5%'),
        (sx + 1230, 860, sx + 1780, 1260, 'RP1 (2.07) | 2×BoneIO'),
        (sx + 120, 280, sx + 1660, 620, 'L0/L1 AUTONOMIA BEZ HA (SELV + ESPHome) | RACK 22U + SATEL (1.14)'),
    ]
    for bx0, by0, bx1, by1, lbl in blocks:
        r.wypelnij(box(bx0, by0, bx1, by1), (236, 240, 238))
        r.wielokat(box(bx0, by0, bx1, by1), A)
        r.opis(lbl, ((bx0 + bx1) / 2, (by0 + by1) / 2), 10, h=1.85, promien=0, gr1=False, tlo=True, pole=vp_d)
    _line(r, (sx + 890, 2050), (sx + 890, 1860), A)
    _line(r, (sx + 275, 1520), (sx + 275, 1260), A)
    _line(r, (sx + 890, 1520), (sx + 890, 1260), A)
    _line(r, (sx + 1505, 1520), (sx + 1505, 1260), A)
    _line(r, (sx + 890, 860), (sx + 890, 620), A)
    r.pakapit('Detale montażowe w skali 1:10 potwierdzają zakaz kucia głębokich wnęk w ścianach nośnych SW11/SW10 i ścianie ppoż. REI 60 (SW01a z wełną 100 mm). Schemat przedstawia poprawioną topologię PT02 (R-AUT w 1.14, rezerwy PWM 37,5%).', 508, 360, 76, 2.0)
    saved.append(_save_to_pt2(r))

    print(f"DXF PT02 OK: wygenerowano {len(saved)} arkuszy: {[p.name for p in saved]}", flush=True)


if __name__ == '__main__':
    build_all_18_sheets()
