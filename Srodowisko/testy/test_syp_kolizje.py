# -*- coding: utf-8 -*-
"""Test geometrii koncepcji sypialni 1.07 / garderoby 1.06 (Srodowisko/narzedzia/pt2/syp_dane.py) — reguła wynikła z błędów
znalezionych 2026-12-18 (pakiet zasłony wchodził w panel TV, donica w zasłonę, boki regału w wieniec):
  K-01  żadna zabudowa, mebel ani element wyposażenia nie wchodzi w mur (rdzeń + tynk; SW16 i odcinek SW15 przy garderobie
        zastąpione zabudową wg decyzji D1);
  K-02  elementy nie nachodzą na siebie w 3D (poza świadomymi wyjątkami: skrzydło drzwi kasetowych w kieszeni ściany meblowej);
  K-03  wymiary ergonomiczne syp_dane.ERGONOMIA spełniają wymagania;
  K-04  celowo wstawiony element w murze i nakładające się bryły są wykrywane.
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
WYJATKI = {frozenset(p) for p in (('ZG-W', 'DRZ-G'), ('ZG-W2', 'DRZ-G'))}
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
print('\nWYNIK:', 'wszystko poprawne' if not bledy else f'BŁĘDY: {bledy}')
sys.exit(1 if bledy else 0)
