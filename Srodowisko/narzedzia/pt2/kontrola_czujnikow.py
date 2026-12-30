# -*- coding: utf-8 -*-
"""Reguła CT (P-231, uwaga inwestora 26.12.2026): czujnik temperatury sterujący ogrzewaniem nie może mierzyć czegoś innego niż powietrze w pokoju.

CT-01 ściana wewnętrzna; CT-02 oś 1,45–1,50 m; CT-03 odległość od źródeł fałszu; CT-04 nie za meblem ani otwartym skrzydłem;
CT-05 (P-281, P-333) zamiast CT-02 wolno H 1100, gdy czujnik jest w puszce klawiszy 24 V, za mechanizmem (to samo miejsce co KL).
CT-06 (P-333, decyzja inwestora) czujnik nie ma własnego widocznego pola w ramce; pokoje jeszcze nieprzerobione: DO_PRZEROBIENIA.
Odległości to założenie projektu (dobra praktyka), do porównania z DTR wybranego czujnika. Punkt PT-T: element w puszce pod zaślepką ze szczelinami.
Użycie: kontrola_czujnikow.py → tabela; sprawdz(punkty) → lista naruszeń; test: Srodowisko/testy/test_kontrola_czujnikow.py.
"""
import json
import sys
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import nearest_points, unary_union

ROOT = Path(__file__).resolve().parents[3]
BAZA = ROOT / '01_Baza_Domu/instalacje/punkty_parter_baza.json'
POMIAROWE = {'TS02'}                                   # nie sterują ogrzewaniem
WYJATEK_SCIANA = {'TS08': 'jedyna ściana wewnętrzna salonu (SW18) sąsiaduje z kominkiem i TV; puszka izolowana, korekta po pomiarze'}
KOMINEK = box(11670, -12533, 12327, -12073)            # wkład BeF Feel 7 CL zagłębiony 80 mm w zaoblonym kominku (P-334)
TV = box(13280, -16250, 13445, -13870)
# strefa, w której punktu nie wolno zasłonić: (prostokąt, z od, z do, co)
ZASLONIETE = [
    (box(15240, -10954, 15480, -10019), 0, 2080, 'otwarte skrzydło D-1.07'),
    (box(13655, -13495, 14255, -10034), 0, 2800, 'szafa SZ-P'),
    (box(15440, -12650, 15600, -11119), 0, 2800, 'ściana meblowa ZG-W z kieszenią drzwi'),
    (box(11480, -8574, 11530, -7353), 0, 2800, 'otwarte drzwi loftowe E06'),
    (box(11480, -7114, 11530, -6014), 0, 2300, 'lustro LED 1100'),
    (box(11480, -5594, 11530, -5214), 0, 2300, 'lustro LED 380'),
    (box(13090, -17305, 13450, -16300), 0, 2800, 'fikus i zasłona salonu'),
    (box(9270, -17305, 9400, -16950), 0, 2800, 'pakiet zasłony salonu'),
    (box(5600, -6670, 6220, -6300), 0, 2250, 'regał garażu'),
    (box(4670, -6670, 5610, -6300), 0, 2100, 'szafka CO01 i okno O11'),
]


MODUL = 71
DO_PRZEROBIENIA = {'1.03', '1.04', '1.08'}                      # P-281: tu czujnik ma jeszcze pole obok klawiszy; tak samo 2.02, 2.04, 2.05


def w_ramce(xyz, klawisze):
    """CT-05: klawisze {id: (x, y, z)} z tego samego pokoju (H 1100 lub H 1315 przy KL10 obok HA1, P-334)."""
    for n, (x, y, z) in klawisze.items():
        dx, dy = abs(x - xyz[0]), abs(y - xyz[1])
        if z == xyz[2] and z in (1100, 1315) and (max(dx, dy) < 2 or min(dx, dy) < 2 and abs(max(dx, dy) - MODUL) <= 2):
            return n
    return None


def _otwory_zewn():
    import kontrola_punktow as KP
    return [(k, b) for k, b, z0, z1 in KP.otwory_parteru() if k[0] == 'O' or k in ('Dz1', 'DG1')]


def _sciany(zewn=False):
    import src as OG
    return unary_union([b for k, _t, _w, b in OG.sciany_parteru() if k.startswith('SZ') or not zewn])


def sprawdz(P):
    """P: słownik punktów bazy. Zwraca [(id, reguła, opis)]."""
    otw, zewn, mury, out = _otwory_zewn(), _sciany(True), _sciany(), []
    for k, a in P.items():
        if not k.startswith('TS') or k in POMIAROWE or a[0].startswith('2'):
            continue
        q, z = Point(a[2], a[3]), a[4]
        d = lambda opis, reg='CT-03': out.append((k, reg, opis))
        if not 1450 <= z <= 1500 and not w_ramce(a[2:5], {n: p[2:5] for n, p in P.items() if n.startswith('KL') and p[0] == a[0]}):
            d(f'oś {z} mm', 'CT-02')
        if a[0] not in DO_PRZEROBIENIA and z in (1100, 1315) and not any(n.startswith('KL') and p[2:5] == a[2:5] for n, p in P.items()):
            d('osobne pole czujnika', 'CT-06')
        if q.distance(zewn) < 60 and k not in WYJATEK_SCIANA:
            d('ściana zewnętrzna', 'CT-01')
        for n, b in otw:
            if q.distance(b) < 1000 and LineString(nearest_points(q, b)).intersection(mury).length < 150:     # za narożnikiem lub murem nie ma wpływu
                d(f'{n} w odległości {q.distance(b):.0f} mm (< 1000)')
        for b, lim, n in ((KOMINEK, 2000, 'szyba kominka'), (TV, 500, 'TV')):
            if q.distance(b) < lim:
                d(f'{n} w odległości {q.distance(b):.0f} mm (< {lim})')
        for b, z0, z1, n in ZASLONIETE:
            if b.covers(q) and z0 <= z <= z1:
                d(n, 'CT-04')
        for i, p in P.items():
            if i == k or p[0] != a[0] or not isinstance(p[4], (int, float)):
                continue
            r, dz = q.distance(Point(p[2], p[3])), abs(p[4] - z)
            if i.startswith(('HA', 'PN', 'WD')) and r < 300 and dz < 400:
                d(f'panel {i} w odległości {r:.0f} mm (< 300)')
            elif i in ('W8', 'W9', 'W10', 'LS01', 'CO01', 'PS24-RPral') and r < 500:
                d(f'urządzenie {i} w odległości {r:.0f} mm (< 500)')
            elif i in ('W2', 'W3') and r < 800:
                d(f'klimatyzator {i} w odległości {r:.0f} mm (< 800)')
            elif p[1] == 'G' and r < 150 and dz < 300:
                d(f'gniazdo {i} obok')
            elif i.startswith('N-') and r < 1000:
                d(f'nawiew {i} w odległości {r:.0f} mm (< 1000)')
    return out



def sprawdz_poddasze(pokoje=None, bud=None):
    """Te same reguły dla TS12–TS16 (P-238). pokoje: {'2.03': pokoj.yaml, …}."""
    import math

    import yaml
    czyt = lambda p: yaml.safe_load(p.read_text(encoding='utf8'))
    bud = bud or czyt(ROOT / '01_Baza_Domu/budynek.yaml')
    pokoje = pokoje or {p.parent.name[:4]: czyt(p) for p in sorted((ROOT / '02_Kondygnacje/02_Poddasze').glob('2.0*/pokoj.yaml'))}
    pr = lambda r: box(min(r[0], r[2]), min(r[1], r[3]), max(r[0], r[2]), max(r[1], r[3]))
    okna = {k: pr(o['rect']) for k, o in bud['otwory'].items() if o['kond'] == 1 and o['typ'] == 'okno'}
    zewn = unary_union([pr(r) for s in bud['sciany'].values() if s['kond'] == 1 and s['klasa'] == 'zewn' for r in s['rdzen']])
    limity = {'sauna': 1000, 'grzejnik': 1000, 'prysznic': 500, 'lustro': 300}
    out = []
    for pom, y in pokoje.items():
        for k, a in y['punkty'].items():
            if not k.startswith('TS') or k == 'TS11':                         # TS11 tylko mierzy
                continue
            q, z = Point(a['xyz'][:2]), a['xyz'][2]
            d = lambda opis, reg='CT-03': out.append((k, reg, opis))
            if not 1450 <= z <= 1500 and not w_ramce(a['xyz'], {n: p['xyz'] for n, p in y['punkty'].items() if n.startswith('KL')}):
                d(f'oś {z} mm', 'CT-02')
            if q.distance(zewn) < 60:
                d('ściana zewnętrzna', 'CT-01')
            for n, b in okna.items():
                if q.distance(b) < 1000:
                    d(f'{n} w odległości {q.distance(b):.0f} mm (< 1000)')
            for n, m in y['meble'].items():
                b = box(m[1], m[2], m[1] + m[3], m[2] + m[4])
                if q.distance(b) < limity.get(m[0], 0):
                    d(f'{n} w odległości {q.distance(b):.0f} mm (< {limity[m[0]]})')
                if m[5] > z and b.buffer(-1).intersects(q.buffer(20)):
                    d(f'za meblem {n}', 'CT-04')
            for n, xy in (y.get('wentylacja') or {}).items():
                if n.startswith('N-') and math.dist(xy, a['xyz'][:2]) < 1000:
                    d(f'nawiew {n} obok')
            for n, p in y['punkty'].items():
                if n.startswith('W17') and math.dist(p['xyz'][:2], a['xyz'][:2]) < 800:
                    d(f'klimatyzator {n} obok')
            for n, o in bud['otwory'].items():
                s = o.get('skrzydlo')
                if o['kond'] != 1 or not s:
                    continue
                (zx, zy), L, (ex, ey) = s['zawias'], s['szer'], {'N': (0, 1), 'S': (0, -1), 'E': (1, 0), 'W': (-1, 0)}[s['kier']]
                if LineString([(zx, zy), (zx + ex * L, zy + ey * L)]).distance(q) < 100:
                    d(f'za otwartym skrzydłem {n}', 'CT-04')
    return out


if __name__ == '__main__':
    P = json.loads(BAZA.read_text(encoding='utf8'))['punkty']
    w = sprawdz(P)
    for k in sorted(k for k in P if k.startswith('TS')):
        print(k, P[k][0], P[k][2:5], [f'{r}: {o}' for i, r, o in w if i == k] or 'OK', WYJATEK_SCIANA.get(k, ''))
    sys.exit(bool(w))
