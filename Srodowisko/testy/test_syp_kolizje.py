# -*- coding: utf-8 -*-
"""Test geometrii koncepcji sypialni 1.07 / garderoby 1.06 (Srodowisko/narzedzia/pt2/syp_dane.py) — reguła wynikła z błędów
znalezionych 2026-12-18 (pakiet zasłony wchodził w panel TV, donica w zasłonę, boki regału w wieniec):
  K-01  żadna zabudowa, mebel ani element wyposażenia nie wchodzi w mur (rdzeń + tynk; SW16 i odcinek SW15 przy garderobie
        zastąpione zabudową wg decyzji D1);
  K-02  elementy nie nachodzą na siebie w 3D (poza świadomymi wyjątkami: skrzydło drzwi kasetowych w kieszeni ściany meblowej);
  K-03  wymiary ergonomiczne syp_dane.ERGONOMIA spełniają wymagania;
  K-04  celowo wstawiony element w murze i nakładające się bryły są wykrywane;
  K-05  drzwi D-1.06 w budynek.yaml (otwór i kieszeń) leżą tam, gdzie w syp_dane (rozbieżność 90 mm znaleziona 2026-12-26);
  K-06  gniazda, łączniki i kinkiety przy łóżku leżą w całości na gładkich polach lameli, nie na szczelinach.
Danych projektu nie zmienia. Uruchomienie: Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\testy\\test_syp_kolizje.py (kod 1 przy błędzie)."""
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(S / 'narzedzia' / 'ogrod'))
sys.path.insert(0, str(S / 'narzedzia' / 'pt2'))
from shapely.geometry import box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import src as OG  # noqa: E402
import syp_dane as D  # noqa: E402

MURY = unary_union([b.buffer(15, join_style=2) for k, _, w, b in OG.sciany_parteru() if k != 'SW16']).difference(box(15400, -13600, 15700, -11119))
POMIN_MUR = ('dywan', 'led', 'frez', 'ubranie', 'but', 'czujnik', 'drzwi', 'lustro', 'rama', 'plecy')
POMIN_3D = ('dywan', 'obrys', 'led', 'ubranie', 'but', 'ksiazka', 'dekor', 'frez', 'uchwyt')
WYJATKI = {frozenset(p) for p in (('ZG-W', 'DRZ-G'), ('ZG-W2', 'DRZ-G'),
                                       ('ZG-NAROZ', 'G01'))}   # narożnik ma wycięcie pod G01 (render: naroznik_r, rzut: poly_nr), nachodzi tylko obrys prostokątny
bledy = []


def k01(E):
    return [(e['id'], round(box(*e['b'][:2], *e['b'][3:5]).intersection(MURY).area)) for e in E
            if e['typ'] not in POMIN_MUR and box(*e['b'][:2], *e['b'][3:5]).intersection(MURY).area > 5]


def k02(E):
    rz = [e for e in E if e['typ'] not in POMIN_3D and not e['id'].startswith(('G01-', 'G02-', 'LOZ-', 'KK-', 'SN-N-', 'SN-S-'))]
    out = []
    for i in range(len(rz)):
        for j in range(i + 1, len(rz)):
            A, B = rz[i]['b'], rz[j]['b']
            d = [min(A[k + 3], B[k + 3]) - max(A[k], B[k]) for k in range(3)]
            if min(d) > 1 and frozenset((rz[i]['id'], rz[j]['id'])) not in WYJATKI:
                out.append((rz[i]['id'], rz[j]['id'], [round(v) for v in d]))
    return out


def oczekuj(opis, ok, szczeg=''):
    print('OK  ' if ok else 'BŁĄD', opis, '' if ok else f'— {szczeg}')
    if not ok:
        bledy.append(opis)


E = D.elementy()
w1, w2 = k01(E), k02(E)
oczekuj(f'K-01 brak elementów w murach ({len(E)} elementów)', not w1, w1)
oczekuj('K-02 brak nakładania brył (poza drzwiami w kieszeni)', not w2, w2)
for k, v, wym, _ in D.ERGONOMIA:
    lim = wym.replace('≥', '').replace(' ', '')
    ok = v >= float(lim) if '–' not in lim else float(lim.split('–')[0]) <= v <= float(lim.split('–')[1])
    oczekuj(f'K-03 {k}: {v:.0f} ({wym})', ok)
zly = [dict(id='TEST-MUR', typ='szafa', b=(D.XW - 100, -15000, 0, D.XW + 300, -14800, 900)),
       dict(id='TEST-A', typ='szafa', b=(14000, -15000, 0, 14300, -14800, 900)), dict(id='TEST-B', typ='szafa', b=(14200, -14900, 500, 14400, -14700, 1200))]
oczekuj('K-04 celowy element w murze wykryty', any(i == 'TEST-MUR' for i, _ in k01(zly)))
oczekuj('K-04 celowe nakładanie brył wykryte', any({'TEST-A', 'TEST-B'} == {a, b} for a, b, _ in k02(zly)))
import yaml  # noqa: E402

d106 = yaml.safe_load((S.parent / '01_Baza_Domu' / 'budynek.yaml').read_text('utf8'))['otwory']['D-1.06']
oczekuj('K-05 D-1.06: otwór i kieszeń zgodne z budynek.yaml', (d106['rect'][1], d106['rect'][3]) == D.DRZWI_G and (d106['kieszen'][1], d106['kieszen'][3]) == D.KIESZEN, (d106['rect'], d106['kieszen'], D.DRZWI_G, D.KIESZEN))
POLA = [e['b'] for e in E if e['id'].startswith('LAM-')]
OSPRZET = {'GN10': 152, 'GN11': 152, 'KL6': 81, 'KL7': 81, 'SM2': 80, 'SM3': 80}
poza = [p[0] for p in D.PUNKTY if p[0] in OSPRZET and not any(b[1] <= p[4] - OSPRZET[p[0]] / 2 and p[4] + OSPRZET[p[0]] / 2 <= b[4] and b[2] <= p[5] - 40 and p[5] + 40 <= b[5] for b in POLA)]
oczekuj('K-06 osprzęt przy łóżku na gładkich polach lameli', not poza, poza)
GAR = [e for e in E if e['id'].startswith(('G01-', 'G02-'))]
POL = [e['b'] for e in GAR if e['typ'] == 'polka' and e['b'][2] > 1100]
LED = [e['b'] for e in GAR if e['typ'] == 'led']
bez = [b for b in POL if not any(l[5] == b[2] and b[0] <= l[0] and l[3] <= b[3] and b[1] <= l[1] and l[4] <= b[4] for l in LED)]
oczekuj('K-07 garderoba: bez drążków, 2 moduły na stronę, 16 szuflad, LED pod każdą z 16 półek', not bez and len(POL) == 16 and sum(e['typ'] == 'front' for e in GAR) == 16 and not any(e['typ'] == 'drazek' for e in GAR), (len(POL), bez))
oczekuj('K-08 garderoba: LED ≤ 80 % zasilacza 100 W, punkty nad blatem', D.garderoba_led()[1] <= 80 and all(p[5] - 45 >= 1088 for p in D.PUNKTY if p[0] in ('GN55', 'GN56', 'Ga1', 'Ga2')), D.garderoba_led())
print('\nWYNIK:', 'wszystko poprawne' if not bledy else f'BŁĘDY: {bledy}')
sys.exit(1 if bledy else 0)
