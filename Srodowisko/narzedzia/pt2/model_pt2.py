# -*- coding: utf-8 -*-
"""Model nadrzędny Parter PT02 (1.01–1.15) — jedno źródło danych Srodowisko/dane/parter_PT02.yaml + P4 F (z korektą 1.09 i 1.13)."""
import os
os.environ['BAG_PILOT'] = 'Srodowisko/_build/parter'
import csv, json, math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np
import yaml
from shapely.geometry import Point, box

from bagnowka import sciezki as S
from bagnowka.model import Model
from bagnowka.budynek import Budynek
from bagnowka.ksztalt import Czesc, pudlo, rotm, przesun

S.katalogi()
O = S.PROJEKT / 'Srodowisko/_build/parter'
SRC_DIR = O / '18_Modele_i_Pliki_Zrodlowe_PT02'
ZEST_DIR = SRC_DIR / 'Zestawienia'
KONT_DIR = SRC_DIR / 'Kontrola'
ROB_DIR = O / '_robocze'
for d in (O, SRC_DIR, ZEST_DIR, KONT_DIR, ROB_DIR, O / 'Moodboardy', O / 'Wizualizacje',
          SRC_DIR / 'DWG', SRC_DIR / 'PDF', SRC_DIR / 'DXF', SRC_DIR / 'IFC',
          SRC_DIR / 'Stolarka_CAD', SRC_DIR / 'Automatyka', SRC_DIR / 'Obliczenia'):
    d.mkdir(parents=True, exist_ok=True)

R_REV2 = S.PROJEKT / '00_Wejscie/Projekt wykonawczy rev2/Zestawienia'
E_CSV = Path(r'C:\Projects\Bagnowka_Archiwum\v1_przed_restrukturyzacja\Projekt wnetrz\CSV')
IS_DIR = S.PROJEKT / '00_Wejscie/Projekt sanitarny'
D01_CSV = Path(r'C:\Projects\Bagnowka_Archiwum\v1_przed_restrukturyzacja\PROJEKT_DOMU_BAGNÓWKA\04_Zestawienia')

Y = yaml.safe_load((S.DANE / 'parter_PT02.yaml').read_text('utf8'))
m = Model(wariant='F')
m.pr['projekt'].update(rewizja=Y['rewizja'], data=Y['data'], faza=Y['faza'])

if 'S1' in Y['korekta_salon_109']:
    from salon_model import zastosuj
    zastosuj(m)

B = Budynek(m)
for code, col in Y['paleta'].items():
    m.mat[code] = dict(rgb=list(bytes.fromhex(str(col))), nazwa=code, szklo=code in ('szklo', 'szyba', 'szklo_mleczne'))
rooms = {k: p for k, p in sorted(B.pomieszczenia.items()) if k.startswith('1.')}
M = Y['meble']
eq = B.d['instalacje']['urzadzenia']
ins = json.loads((IS_DIR / '_generator/inst.json').read_text('utf8'))

# Wentylacja mechaniczna parteru (14 punktów ze wszystkimi trasami i korektami PT02)
V = {}
for k, v in Y['wentylacja'].items():
    pom = k.split('-', 1)[1]
    rodzaj = 'kompensacja' if k.startswith('KN') else ('nawiew' if k.startswith('N-') else 'wywiew')
    V[k] = {
        'id': k, 'pom': pom, 'rodzaj': rodzaj, 'q': v['q'], 'rury': v['rury'],
        'xy': list(v['xy']), 'xy_is': list(v['xy_is']), 'trasa_m': v['trasa_m'],
        'typ': 'Ø160 czerpnia ścienna + PP-OK (Z-7)' if rodzaj == 'kompensacja' else f"Zehnder ComfoValve Luna {'S' if rodzaj == 'nawiew' else 'E'}125 + {v['rury']}×51×132",
        'uwaga': v['uwaga'], 'z': 2450 if rodzaj == 'kompensacja' else 2800,
    }

# Punkty instalacyjne całego parteru (292 punkty z D01/rev2/P4 + korekta CZ4 i zbalansowanie PWM)
def _rows(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f, delimiter=';'))


def save_csv(name, header, data, folder=ZEST_DIR):
    p = folder / f'{name}.csv'
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(header.split('|') if isinstance(header, str) else header)
        w.writerows(data)
    return p


def save_json(name, obj, folder=KONT_DIR):
    p = folder / f'{name}.json'
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=1, default=str), 'utf8')
    return p


def load_parter_points():
    """Wczytuje 292 punkty parteru z PT01/Model_PT01.json (źródło: D01 + rev2 + P4) i stosuje korekty PT02:
    - CZ4 odsunięty spod belki Poz-0.5 (y=-8440 -> -7850)
    - normalna ściany (orientacja N/S/E/W/SUFIT) dla prawidłowego montażu podtynkowego Simon 55!
    - zbalansowanie kanałów PWM/DIM (Ku6->PWM2.CH5, S2->DIM2.O2, K2->RPral/PWM1.CH5)
    """
    baza_p = S.PROJEKT / 'Srodowisko/dane/punkty_parter_baza.json'
    if not baza_p.exists():
        baza_p = S.PROJEKT / 'Parter PT01/Model_PT01.json'
    pt1_m = json.loads(baza_p.read_text('utf8'))
    pts = {}
    for k, a in pt1_m['punkty'].items():
        row = list(a)
        if k == 'CZ4' and row[3] < -8350:
            row[3] = -7850  # PT02 ZP-06: poza podciągiem Poz-0.5 (+2600), czysty sufit +2800
        # Zbalansowanie adresów sterowania PT02 (ZP-08)
        if k == 'Ku6' and len(row) > 8:
            row[8] = str(row[8]).replace('PWM1.CH7', 'PWM2.CH5')
        elif k in ('S2a', 'S2b') and len(row) > 8:
            row[8] = str(row[8]).replace('DIM1.O2', 'DIM2.O2')
        elif k == 'K2' and len(row) > 8:
            row[8] = str(row[8]).replace('PWM2.CH1', 'PWM1.CH5')
        pts[k] = row

    # Oblicz kierunek normalnej ściany dla każdego punktu ściennego (koniec z wystającymi kostkami!)
    normals = {}
    for k, a in pts.items():
        pom, gr, x, y, z = a[0], a[1], a[2], a[3], a[4]
        if z >= 2650 or k.startswith(('MW', 'CZ', 'DET', 'AP', 'AU', 'ZB')) and z >= 2500:
            normals[k] = 'SUFIT'
            continue
        poly = rooms.get(pom)
        if poly is None:
            normals[k] = 'N'
            continue
        # Znajdź najbliższą krawędź wielokąta pomieszczenia i normalną do wnętrza
        coords = list(poly.exterior.coords)
        best_d, best_n = 1e9, 'S'
        pt = Point(x, y)
        for i in range(len(coords) - 1):
            (x1, y1), (x2, y2) = coords[i], coords[i + 1]
            dx, dy = x2 - x1, y2 - y1
            L2 = dx * dx + dy * dy
            if L2 < 1:
                continue
            t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / L2))
            px, py = x1 + t * dx, y1 + t * dy
            dist = math.hypot(x - px, y - py)
            if dist < best_d:
                best_d = dist
                # Normalna do wnętrza pomieszczenia
                nx, ny = -dy, dx
                if not poly.contains(Point(px + nx * 0.01, py + ny * 0.01)):
                    nx, ny = dy, -dx
                if abs(nx) > abs(ny):
                    best_n = 'E' if nx > 0 else 'W'
                else:
                    best_n = 'N' if ny > 0 else 'S'
        normals[k] = best_n
    return pts, normals, pt1_m['oprawy']


pts, pt_normals, oprawy_pt1 = load_parter_points()

# Przypisanie rzeczywistych modeli katalogowych do wszystkich 76 opraw parteru
def map_oprawa_model(k, info):
    pom = info[0]
    if k == 'J1':
        return 'OSW-J1-KLOSZ', 'Marset Ginger / Aromas Duna Ø60 dim-to-warm 22W 1800lm CRI>95'
    if k == 'Ku2':
        return 'OSW-KU2-TUBA', 'AQForm RAFTER slim 140 cm 24V 24W 2300lm 3000K CRI>90'
    if k == 'G1':
        return 'OSW-G1-PLAFON', 'Oprawa natynkowa Ø 600 lniana, ≥ 5000 lm 3000K CRI≥90, ściemniana (gabinet 1.04, model do wyboru)'
    if k == 'G4':
        return 'OSW-AQ-LIN-G4', 'AQForm SET RAW mini 115 cm UGR<16 18W 1950lm 3500K CRI>90'
    if k in ('SM2', 'SM3'):
        return 'OSW-KINKIET-SYP', 'Aromas Endo / Chors kinkiet opal 6W 550lm 2700K CRI>90'
    if k == 'Ł6':
        return 'OSW-AQ-IP65', 'AQForm PET Aqua IP65 24V SELV 7W 620lm 3000K CRI>90'
    if pom == '1.09':
        if k in ('S3','S4'):
            return 'LED-'+k, f'Profil LED 24 V, {info[2]}, {info[4]}, model do doboru'
        return 'S1-'+k, f'Tuba natynkowa z przesłoną, {info[2]} lm, {info[3]}, {info[4]}, model do doboru'
    if k.startswith(('S1', 'S2', 'SM1')):
        return 'OSW-AQ-DL-DW', 'Tuba natynkowa dim-to-warm, model do wyboru, 7,5W 600lm 2700→1800K CRI>95'
    if (pom=='1.15' and k.startswith('Gr')) or (pom=='1.14' and k in ('PG1','PG2')):
        typ='K' if k.startswith('Gr1') else {'Gr3':'D','GrW':'W'}.get(k,'L')
        pid='OSW-G3-'+typ
        return pid,Y['produkty'][pid]['model']
    if k.startswith(('PG', 'Sp1')):
        return 'OSW-TECH-LIN', 'Ledvance Damp Proof 120 cm IP65 24W 3000lm 4000K CRI>80'
    if any(t in str(info[1]).lower() for t in ('led', 'taśma', 'karnisz', 'cokół', 'lustro', 'schody', 'półk')):
        return 'OSW-LED-PRO', 'KLUŚ MICRO-ALU + Neonica COB 24V 9,6W/m CRI>95 2700K/CCT'
    if pom in ('1.05', '1.08'):
        return 'OSW-AQ-DL-GK', 'AQForm PET next LED wpuszczany w sufit GK 9W 850lm 3000K CRI>90'
    return 'OSW-AQ-DL-3000', 'AQForm PET next LED surface, tuba natynkowa 9W 850lm 3000K CRI>90'


oprawy_pt2 = {}
for k, info in oprawy_pt1.items():
    pid, mdesc = map_oprawa_model(k, info)
    oprawy_pt2[k] = list(info) + [pid, mdesc]


# ---------------------------------------------------------------- 1.03 Pralnia W7 (zatwierdzona 2026-12-21)
# Wymiary z pokoj.yaml → funkcja_pralni (klucze W6 bez zmian: blat, wiszaca, zsyp; układ W7 w podkluczu w7).
# Układ lokalny formatek: x wzdłuż ściany od początku wiersza, y = 0 przy froncie, y = d przy ścianie.
def pralnia_w7_blat(des, f, y, w, d, h):
    """Blat do boku słupka, szafka otwarta, odbiór zsypu i zdejmowane osłony CO02/PR1 pod blatem."""
    cfg, w7 = f['blat'], f['w7']
    des(0, w, 0, d, h-cfg['gr'], h, 'dab', 'blat nad koszami')
    cb = f['wiszaca']
    c0, c1 = (v-y for v in cb['y'])
    z0, z1 = cb['z']
    tp, cd = cb['plyta'], cb['glebokosc']
    tyl = d-cb['plecy']
    for side in (c0, c1-tp):
        des(side, side+tp, d-cd, d, z0, z1, 'len', 'bok szafki otwartej')
    for zz in (z0, z1-tp):
        des(c0+tp, c1-tp, d-cd, tyl, zz, zz+tp, 'len', 'wieniec szafki otwartej')
    des(c0+tp, c1-tp, tyl, d, z0, z1, 'len', 'plecy szafki otwartej')
    for zz in cb['polki']:
        des(c0+tp, c1-tp, d-cd+5, tyl, zz, zz+cb['polka_gr'], 'dab', f'półka szafki otwartej +{zz}')
    ch = f['zsyp']
    width, depth = ch['odbiornik']
    c = ch['os'][1]-y
    a, b = c-width/2, min(c+w7['zsyp']['bok_od_osi'], w)      # prawą ścianką odbioru jest lewy bok słupka
    t_p, za, zb = ch['plyta'], ch['spod'], ch['gora']
    des(a, a+t_p, d-depth+t_p, d, za, f['technika']['przegroda'][5], 'len', 'bok zsypu')
    des(a, b, d-depth, d-depth+t_p, zb, f['technika']['przegroda'][5], 'len', 'osłona rewizyjna WK-01')
    des(a+2, b-2, d-depth, d-depth+t_p, za+3, zb-3, 'len', 'klapa odbioru')
    p = w7['przylacze']
    o = p['oslona']
    yo = d-p['glebokosc']
    s = p['y'][0]-y-5
    des(2, s-1, yo-o['gr'], yo, o['z'][0], o['z'][1], 'len', 'osłona CO02 zdejmowana')
    des(s+1, w-2, yo-o['gr'], yo, o['z'][0], o['z'][1], 'len', 'osłona PR1 i gniazd zdejmowana')
    des(s+1, w-2, yo, d, p['polka_z'], p['polka_z']+18, 'len', 'półka okapowa między wodą a gniazdami')


def pralnia_w7_slupek(des, f, w, d, h):
    """Słupek AGD: boki, blenda wentylacyjna i szafka nad suszarką. Pralka, łącznik i suszarka to produkty."""
    s = f['w7']['slupek']
    b, bp = s['bok'], s['bok_prawy']
    zd = s['bok_zdejmowany'][1]
    des(0, b, 0, d, 0, h, 'len', 'lewy bok słupka, wspólny z zsypem')
    des(w-bp, w, 0, d, 0, zd, 'len', 'prawy bok HPL 12 zdejmowany')
    des(w-bp, w, 0, d, zd, h, 'len', 'prawy bok nad szafką')
    bl, sz = s['blenda'], s['szafka']
    tyl = d-s['odpowietrzenie_tyl']
    des(b, w-bp, 0, sz['front'], bl['spod'], bl['gora'], 'len', 'blenda wentylacyjna')
    des(b, w-bp, sz['front'], tyl, sz['spod'], sz['spod']+sz['plyta'], 'len', 'wieniec dolny szafki nad słupkiem')
    des(b, w-bp, sz['front'], tyl, h-sz['plyta'], h, 'len', 'wieniec górny szafki nad słupkiem')
    des(b, w-bp, sz['front']+5, tyl, sz['polka'], sz['polka']+sz['plyta'], 'len', f"półka szafki nad słupkiem +{sz['polka']}")
    des(b+2, w-bp-2, 0, sz['front'], sz['spod']+3, h-3, 'len', 'front szafki nad słupkiem')


def pralnia_w7_polki(des, f, t, w, d, h):
    """Półka dębowa nad suszarkami ściennymi albo półki przy osłonie KS1 (dolna poszerzona na stację parową)."""
    w7 = f['w7']
    if t == 'suszarki_scienne':
        q = w7['polka_nad']
        des(0, w, d-q['glebokosc'], d, q['z'], q['z']+q['grubosc'], 'dab', f"półka nad suszarkami +{q['z']}")
        return
    p = w7['polki_ks1']
    q, g = p['szersza'], p['grubosc']
    for z in p['poziomy']:
        if z == q['z']:
            des(0, q['x0']-p['x'][0], 0, d, z, z+g, 'dab', f'półka KS1 +{z}')
            des(q['x0']-p['x'][0], w, d-q['glebokosc'], d, z, z+g, 'dab', f'półka KS1 +{z} poszerzona na stację')
        else:
            des(0, w, 0, d, z, z+g, 'dab', f'półka KS1 +{z}')



# Generator formatek stolarskich (w tym PEŁNE WNĘTRZA SZAF 1.06 i 1.12 oraz poprawione 1.03!) dla FreeCAD STEP/FCStd
def build_joinery_panels():
    """Generuje wolne od przenikań formatki stolarskie (płyty 18/19/20 mm) w układzie światowym dla FreeCAD 1.1.4."""
    runs = {}
    cuts = []
    for k, a in M.items():
        pom, t, x, y, w0, d0, h, f, opis, etap, prod = a
        if t not in ('okladzina', 'okladzina_w3', 'konsola', 'konsola_w3', 'szafa_u', 'szafa_gosp', 'szafa_pok', 'szafa_gard', 'szafa_syp',
                     'blok_wiat', 'siedz_wneka', 'szafka_buty',
                     'zrzut_kosz', 'blat_kosze', 'pralka_susz', 'suszarki_scienne', 'polki_ks1', 'szafa_pralni', 'zlew_gosp', 'biurko', 'regal_gab', 'umyw_podw', 'stelaz_laz', 'stelaz_wc',
                     'szafka_noc', 'komoda_rtv', 'sciana_tv75', 'umyw_wc', 'szafa_el_zab', 'przedscianka_co'):
            continue
        rot = {'S': 0, 'N': 180, 'E': 90, 'W': 270}[f]
        w, d = (d0, w0) if rot % 180 else (w0, d0)
        jparts = []

        def des(x0, x1, y0, y1, z0, z1, mat, label):
            if x1 - x0 < 1 or y1 - y0 < 1 or z1 - z0 < 1:
                return
            cz = pudlo(x0, x1, y0, y1, z0, z1, mat, r=0.2, nazwa=label)
            jparts.append(cz)
            cuts.append([k, pom, label, round(x1 - x0, 1), round(y1 - y0, 1), round(z1 - z0, 1), mat])

        if t in ('okladzina', 'okladzina_w3'):
            if t == 'okladzina_w3':
                # 4 pasy dębowe rozdzielone 2 asymetrycznymi lustrami (38+110 cm) -> 119 cm bezpiecznego dębu przed drzwiami loftowymi!
                for idx_p, (x0p, x1p) in enumerate(((0, 300), (680, 1100), (2200, 2795), (2795, w)), 1):
                    des(x0p + 2, x1p - 2, 0, d, 0, 2098, 'dab', f'panel Ś5-{idx_p}D')
                    des(x0p + 2, x1p - 2, 0, d, 2102, h, 'dab', f'panel Ś5-{idx_p}G')
            else:
                n_pan = max(1, round(w / 600))
                pw = w / n_pan
                for j in range(n_pan):
                    des(j * pw + 2.5, (j + 1) * pw - 2.5, 0, d, 80, h, 'dab', f'panel Ś5-{j+1}')
        elif t in ('konsola', 'konsola_w3'):
            z0, z1 = (760, 910) if t == 'konsola_w3' else (740, 900)
            mt_k = 'dab'
            des(0, w, 0, d, z1 - 20, z1, mt_k, 'blat konsoli')
            des(0, w, 20, d, z0, z0 + 18, mt_k, 'spód konsoli')
            for aa in (0, w - 18):
                des(aa, aa + 18, 20, d, z0 + 18, z1 - 20, mt_k, 'bok konsoli')
            des(2, w - 2, 0, 19, z0 + 2, z1 - 22, mt_k, 'front szuflady')
        elif t in ('blok_wiat', 'siedz_wneka', 'szafka_buty'):
            des(0, w, 40, d - 15, 0, 100, 'cokol', 'cokół')
            for aa in (0, w - 18):
                des(aa, aa + 18, 22, d - 15, 100, h, 'dab', 'bok')
            des(18, w - 18, 22, d - 23, 100, 118, 'dab', 'wieniec D')
            des(18, w - 18, 22, d - 23, h - 18, h, 'dab', 'wieniec G')
            des(18, w - 18, d - 23, d - 15, 100, h, 'dab', 'plecy')
            if t == 'siedz_wneka':
                des(18, w - 18, 22, d - 23, 410, 430, 'dab', 'płyta siedziska')
                des(18, w - 18, 22, d - 23, 1980, 1998, 'dab', 'wieniec szafki G')
                des(2, w - 2, 0, 19, 1982, h - 3, 'kaszmir', 'front górny')
            elif t == 'szafka_buty':
                for zs in (320, 560, 800, 1980):
                    des(18, w - 18, 30, d - 23, zs, zs + 18, 'dab', f'półka buty {zs}')
                des(2, w / 2 - 2, 0, 19, 820, h - 3, 'kaszmir', 'front L')
                des(w / 2 + 2, w - 2, 0, 19, 820, h - 3, 'kaszmir', 'front P')
            else:
                des(w * 0.42 - 9, w * 0.42 + 9, 22, d - 23, 118, h - 18, 'dab', 'przegroda')
                des(2, w * 0.42 - 2, 0, 19, 103, h - 3, 'kaszmir', 'front szafy 1')
                des(w * 0.42 + 2, w - 2, 0, 19, 103, h - 3, 'kaszmir', 'front szafy 2')
        elif t in ('szafa_u', 'szafa_gosp', 'szafa_pok', 'szafa_gard', 'szafa_syp'):
            n = {'E10': 4, 'E10a': 2, 'E10b': 2, 'E11': 3, 'E12': 2, 'R03': 1, 'O05': 2, 'G01': 3, 'G02': 3, 'B01': 5}.get(k, max(1, round(w / 620)))
            L = w / n
            mat_f = 'kaszmir' if k == 'B01' else 'biel' if k in ('E10', 'E10a', 'E10b', 'E11', 'E12', 'R03') else 'len'
            des(0, w, 50, d - 15, 0, 100, 'cokol', 'cokół')
            for j in range(n):
                aa, bb = j * L, (j + 1) * L
                des(aa, aa + 18, 22, d - 15, 100, h, 'len', f'bok L-{j+1}')
                des(bb - 18, bb, 22, d - 15, 100, h, 'len', f'bok P-{j+1}')
                des(aa + 18, bb - 18, 22, d - 23, 100, 118, 'len', f'wieniec D-{j+1}')
                des(aa + 18, bb - 18, 22, d - 23, h - 18, h, 'len', f'wieniec G-{j+1}')
                des(aa + 18, bb - 18, d - 23, d - 15, 100, h, 'len', f'plecy-{j+1}')
                # RZECZYWISTE WNĘTRZA SZAF (półki bez przenikania z bokami i plecami!)
                shelves_z = [420, 740, 1060, 1960, 2320] if k in ('G01', 'G02', 'E10', 'E11', 'E12') else [520, 920, 1980, 2320]
                for idx_s, zs in enumerate(shelves_z, 1):
                    if zs + 18 < h - 25:
                        des(aa + 18, bb - 18, 30, d - 23, zs, zs + 18, 'dab' if k in ('G01', 'G02') else 'len', f'półka {j+1}.{idx_s}')
                if h > 2450:
                    des(aa + 2, bb - 2, 0, 19, 103, 2180, mat_f, f'front-{j+1}')
                    des(aa + 2, bb - 2, 0, 19, 2184, h - 3, mat_f, f'nadstawka-{j+1}')
                else:
                    des(aa + 2, bb - 2, 0, 19, 103, h - 3, mat_f, f'front-{j+1}')
        elif t == 'blat_kosze' and Y['funkcje_pom'][pom].get('wersja') == 'W7':
            pralnia_w7_blat(des, Y['funkcje_pom'][pom], y, w, d, h)
        elif t == 'pralka_susz' and Y['funkcje_pom'].get(pom, {}).get('wersja') == 'W7':
            pralnia_w7_slupek(des, Y['funkcje_pom'][pom], w, d, h)
        elif t in ('suszarki_scienne', 'polki_ks1'):
            pralnia_w7_polki(des, Y['funkcje_pom'][pom], t, w, d, h)
        elif t == 'blat_kosze':
            f = Y['funkcje_pom'][pom]
            cfg = f['blat']
            z = h-cfg['gr']
            ab = f['agd']['blat']
            des(0, w-cfg['bok'], 0, d, z, h, 'dab', 'blat nad wolnymi koszami')
            # Wspólny bok niesie też blat nad pralką i suszarką.
            des(w-cfg['bok'], w, d-ab['glebokosc_boku'], d, 0, ab['gora']-ab['gr'], 'len', 'bok przy pralce pod oba blaty')
            # Otwarta szafka nad suszarką ścienną, bez frontów.
            cb = f['wiszaca']
            c0, c1 = (v-y for v in cb['y'])
            z0, z1 = cb['z']
            tp, cd = cb['plyta'], cb['glebokosc']
            tyl = d-cb['plecy']
            for side in (c0, c1-tp):
                des(side, side+tp, d-cd, d, z0, z1, 'len', 'bok szafki otwartej')
            for zz in (z0, z1-tp):
                des(c0+tp, c1-tp, d-cd, tyl, zz, zz+tp, 'len', 'wieniec szafki otwartej')
            des(c0+tp, c1-tp, tyl, d, z0, z1, 'len', 'plecy szafki otwartej')
            for zz in cb['polki']:
                des(c0+tp, c1-tp, d-cd+5, tyl, zz, zz+cb['polka_gr'], 'dab', f'półka szafki otwartej +{zz}')
            # Osłona zdejmowana od frontu, kanał WK-01 pozostaje niezależny.
            ch = f['zsyp']
            width, depth = ch['odbiornik']
            c = ch['os'][1]-y
            a, b = c-width/2, c+width/2
            t_p = ch['plyta']
            za, zb = ch['spod'], ch['gora']
            for side in (a,b-t_p):
                des(side,side+t_p,d-depth+t_p,d,za,M['R01'][6],'len','bok zsypu')
            des(a,b,d-depth,d-depth+t_p,zb,M['R01'][6],'len','osłona rewizyjna WK-01')
            des(a+2,b-2,d-depth,d-depth+t_p,za+3,zb-3,'len','klapa odbioru')
        elif t == 'pralka_susz' and pom == '1.03':
            ag = Y['funkcje_pom'][pom]['agd']
            wt = ag['blat']
            des(0, w, 0, d, wt['gora']-wt['gr'], wt['gora'], 'dab', 'blat nad pralką i suszarką')
            des(w-wt['bok'], w, d-wt['glebokosc_boku'], d, ag['podest'], wt['gora']-wt['gr'], 'len', 'podpora blatu przy oknie')
            for j in range(2):
                x1 = j*w/2
                des(x1+2, x1+w/2-2, 0, 19, 100, ag['podest']-46, 'len', 'panel pod podestem')
                des(x1+2, x1+w/2-2, 0, ag['wysuw']['czolo'], ag['podest']-42, ag['podest'], 'dab', 'czoło tacy wysuwnej')
            for z in ag['polki']:
                des(10, w-10, d-ag['glebokosc_polek'], d-15, z, z+ag['grubosc'], 'dab', f'półka na szynach +{z}')
        elif t == 'zrzut_kosz':
            des(0, w, 50, d - 15, 0, 100, 'cokol', 'cokół')
            for aa in (0, w - 18):
                des(aa, aa + 18, 22, d - 15, 100, h - 20, 'len', 'bok')
            des(18, w - 18, 22, d - 23, 100, 118, 'len', 'wieniec D')
            des(0, w, 0, d, h - 20, h, 'kamien', 'blat zrzutu B1')
            des(2, w - 2, 0, 19, 103, h - 24, 'biel', 'front uchylny kosza')
        elif t == 'zlew_gosp':
            des(0, w, 50, d - 15, 0, 100, 'cokol', 'cokół')
            for aa in (0, w / 2 - 9, w - 18):
                des(aa, aa + 18, 22, d - 15, 100, h - 20, 'len', 'bok')
            des(18, w / 2 - 9, 22, d - 23, 100, 118, 'len', 'wieniec L')
            des(w / 2 + 9, w - 18, 22, d - 23, 100, 118, 'len', 'wieniec P')
            des(2, w / 2 - 2, 0, 19, 103, h - 24, 'biel', 'front L')
            des(w / 2 + 2, w - 2, 0, 19, 103, h - 24, 'biel', 'front P')
        elif t == 'biurko':
            des(0, w, 0, d, h - 30, h, 'dab', 'blat biurka 160x80')
        elif t == 'regal_gab':
            des(0, w, 40, d - 15, 0, 80, 'cokol', 'cokół')
            for aa in (0, w - 18):
                des(aa, aa + 18, 0, d, 80, h, 'dab', 'bok')
            des(w / 2 - 9, w / 2 + 9, 0, d - 12, 80, h, 'dab', 'przegroda')
            des(18, w - 18, d - 12, d, 80, h, 'len', 'plecy')
            for z in (80, 420, 760, 1100, 1440, 1780, h - 18):
                des(18, w / 2 - 9, 8, d - 12, z, z + 18, 'dab', f'półka L {z}')
                des(w / 2 + 9, w - 18, 8, d - 12, z, z + 18, 'dab', f'półka P {z}')
            # Zamknięta strefa dolna regału (tło wideorozmów bez bałaganu)
            des(2, w / 2 - 2, -19, 0, 82, 756, 'kaszmir', 'front dolny L')
            des(w / 2 + 2, w - 2, -19, 0, 82, 756, 'kaszmir', 'front dolny P')
        elif t == 'umyw_podw':
            z0, zb = 350, 825
            for aa in (0, w / 2 - 9, w - 18):
                des(aa, aa + 18, 22, d, z0, zb, 'dab', 'bok')
            des(18, w / 2 - 9, 22, d - 15, z0, z0 + 18, 'dab', 'wieniec L')
            des(w / 2 + 9, w - 18, 22, d - 15, z0, z0 + 18, 'dab', 'wieniec P')
            for j in range(2):
                aa = j * (w / 2)
                for zs in (z0 + 3, (z0 + zb) / 2 + 2):
                    des(aa + 3, aa + w / 2 - 3, 0, 19, zs, zs + (zb - z0) / 2 - 5, 'dab', f'front-{j+1}-{round(zs)}')
            des(0, w, d - 150, d, 1100, 1900, 'dab', 'korpus szafki lustrzanej')
        elif t in ('stelaz_laz', 'stelaz_wc'):
            des(0, w, 0, d, 1205, h, 'dab', 'szafka nad stelażem')
            des(2, w - 2, -19, 0, 1208, h - 3, 'dab', 'front nad stelażem')
        elif t == 'szafka_noc':
            des(0, w, 0, d, h - 22, h, 'dab', 'blat nocny')
            for aa in (0, w - 18):
                des(aa, aa + 18, 20, d, 80, h - 22, 'dab', 'bok')
            for z in (85, 295):
                des(3, w - 3, 0, 19, z, z + 202, 'dab', f'front szuflady {z}')
        elif t == 'komoda_rtv':
            des(0, w, 0, d, h - 22, h, 'biel', 'blat komody')
            for aa in (0, w - 18):
                des(aa, aa + 18, 20, d, 120, h - 22, 'biel', 'bok')
            des(18, w - 18, 20, d - 12, 120, 138, 'biel', 'wieniec')
            for j in range(3):
                aa = j * (w / 3)
                des(aa + 2, aa + w / 3 - 2, 0, 19, 123, h - 25, 'biel', f'front-{j+1}')
        elif t == 'sciana_tv75':
            des(0, w, d - 60, d, 780, 2200, 'dab', 'panel Ś8 TV 75')
        elif t == 'umyw_wc':
            z0, zb = 350, 825
            for aa in (0, w - 18):
                des(aa, aa + 18, 22, d, z0, zb, 'dab', 'bok WC')
            des(18, w - 18, 22, d - 15, z0, z0 + 18, 'dab', 'wieniec WC')
            des(2, w - 2, 0, 19, z0 + 2, zb - 3, 'dab', 'front szuflady WC')
        elif t == 'szafa_pralni':
            cfg = Y['funkcje_pom'][pom]['technika']['szafka']
            a, b = cfg['blenda'], cfg['bok']
            u, v = d-cfg['glebokosc'], cfg['front']
            z, q, base = cfg['wieniec'], cfg['podzial'], cfg['cokol']
            des(0, a, u, u+v, 0, h, 'len', 'blenda przy wejściu')
            des(a, a+b, u+v+3, d, 0, h, 'len', 'bok przy wejściu')
            des(w-b, w, 0, d, 0, h, 'len', 'pełny bok od prania')
            des(a+b, w-b, u+50, d, 0, base, 'cokol', 'cokół szafki')
            for pos in [base, z-b, h-b]:
                des(a+b, w-b, u+v+3, d, pos, pos+b, 'len', 'wieniec '+str(pos))
            des(a+b, w-b, u+v+3, d, q-9, q+9, 'len', 'przegroda pozioma z przepustem kabli')
            for pos in cfg['polki']:
                des(a+b+1, w-b-1, u+40, d-30, pos, pos+b, 'dab', 'suche akcesoria '+str(pos))
            mid = (a+w-b)/2
            for i, (start, end) in enumerate([(a+3, mid-1.5), (mid+1.5, w-b-3)]):
                for lo, hi, name in [(base+3,z-2,'gospodarczy'),(z+2,q-1.5,'RPral'),(q+1.5,h-3,'techniczny')]:
                    des(start, end, u, u+v, lo, hi, 'len', f'front {name} {i+1}')
        elif t == 'szafa_el_zab':
            # Zintegrowana zabudowa rewizyjna RPral na SW10 (boki + góra + 2 zlicowane drzwi rewizyjne z kratką went.)
            des(0, 18, 20, d, 0, h, 'biel', 'bok L zabudowy RPral')
            des(w - 18, w, 20, d, 0, h, 'biel', 'bok P zabudowy RPral')
            des(18, w - 18, 20, d, h - 18, h, 'biel', 'wieniec G zabudowy RPral')
            des(2, w / 2 - 2, 0, 19, 20, h - 20, 'biel', 'drzwi rewizyjne L RPral')
            des(w / 2 + 2, w - 2, 0, 19, 20, h - 20, 'biel', 'drzwi rewizyjne P RPral')
        elif t == 'przedscianka_co':
            # Zlicowane drzwiczki rewizyjne CO02 w przedściance SW11 (h +320..+1100, szer. 1150)
            des(1000, 2150, 0, 18, 320, 1100, 'biel', 'drzwiczki zlicowane CO02')

        if jparts:
            world_parts = [c.T(rotm('z', rot), [x + w0 / 2, y + d0 / 2, 0]) for c in przesun(jparts, (-w / 2, -d / 2, 0))]
            runs[k] = world_parts
    return runs, cuts


if __name__ == '__main__':
    runs, cuts = build_joinery_panels()
    # Zapisz stolarka_pt02.json dla FreeCAD 1.1.4
    fc_data = {}
    for cid, plist in sorted(runs.items()):
        fc_data[cid] = []
        for idx, cz in enumerate(plist, 1):
            lo, hi = cz.V.min(0), cz.V.max(0)
            fc_data[cid].append({
                'modul': cid,
                'nazwa': f'{idx:02d}_{cz.nazwa or "plyta"}',
                'mat': cz.mat,
                'x0': round(float(lo[0]), 2), 'x1': round(float(hi[0]), 2),
                'y0': round(float(lo[1]), 2), 'y1': round(float(hi[1]), 2),
                'z0': round(float(lo[2]), 2), 'z1': round(float(hi[2]), 2),
            })
    (ROB_DIR / 'stolarka_pt02.json').write_text(json.dumps(fc_data, ensure_ascii=False, indent=1), 'utf8')
    save_csv('Rozkroj_Stolarki_PT02', 'Zabudowa|Pom.|Element|X mm|Y mm|Z mm|Materiał', cuts)

    # Zapisz Model_PT02.json
    model_out = {
        'rewizja': Y['rewizja'], 'data': Y['data'], 'faza': Y['faza'],
        'pomieszczenia': {k: B.d['pomieszczenia'][k] for k in sorted(rooms)},
        'meble': M,
        'korekta_salon_109': Y['korekta_salon_109'],
        'produkty': Y['produkty'],
        'punkty': pts,
        'punkty_normalne': pt_normals,
        'oprawy': oprawy_pt2,
        'wentylacja': V,
        'sanitarne': Y['sanitarne'],
        'ogrzewanie': Y['ogrzewanie'],
        'smarthome': Y['smarthome_pt02'],
    }
    (O / 'Model_PT02.json').write_text(json.dumps(model_out, ensure_ascii=False, indent=1, default=str), 'utf8')
    print(f'MODEL PT02 OK: {len(M)} mebli, {len(pts)} punktów, {len(oprawy_pt2)} opraw, {len(runs)} zabudów FreeCAD ({len(cuts)} formatek)')
