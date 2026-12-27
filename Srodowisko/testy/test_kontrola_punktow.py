# -*- coding: utf-8 -*-
"""Test reguły KP-01/KP-02 (Srodowisko/narzedzia/pt2/kontrola_punktow.py): punkt instalacyjny ścienny nie może leżeć w świetle otworu
i musi leżeć na licu ściany albo zabudowy. Przypadki wzięte z koncepcji sypialni 1.07 (2026-12-18):
  • położenia rev2 KL8 i N4 (KP-01) oraz TH02 (KP-02) reguła MUSI wykryć, w bazie po P-213 nie może ich być;
  • propozycje syp_dane.PUNKTY (z zabudowami koncepcji jako licami i ścianami SW15/SW16 zastąpionymi zabudową) MUSZĄ przejść bez ustaleń;
  • ustalenia KP-01 dla całego parteru są drukowane informacyjnie (do Bramki 3 innych pomieszczeń).
Danych projektu nie zmienia. Uruchomienie: Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\testy\\test_kontrola_punktow.py (kod 1 przy błędzie)."""
import os
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1]
os.environ.setdefault('BAG_PILOT', 'Srodowisko/_build/parter')
sys.path.insert(0, str(S / 'narzedzia'))
sys.path.insert(0, str(S / 'narzedzia' / 'pt2'))
from shapely.geometry import box  # noqa: E402

import kontrola_punktow as KP  # noqa: E402
import syp_dane as D  # noqa: E402
from model_pt2 import pts  # noqa: E402

bledy = []


def oczekuj(opis, warunek, szczegoly=''):
    print('OK  ' if warunek else 'BŁĄD', opis, '' if warunek else f'— {szczegoly}')
    if not warunek:
        bledy.append(opis)


baza = [(k, a[2], a[3], a[4]) for k, a in pts.items() if a[0] in ('1.06', '1.07')]
w = KP.sprawdz(baza, dodatkowe=[box(*e['b'][:2], *e['b'][3:5]) for e in D.elementy() if e['rzut']])
ids = {(r[0], r[1]) for r in w}
oczekuj('baza: KL8, N4 i TH02 na nowych położeniach bez ustaleń (P-213)', not {r[0] for r in w} & {'KL8', 'N4', 'TH02'}, w)
stare = {(r[0], r[1]) for r in KP.sprawdz([('KL8', 15150, -10040, 1050), ('N4', 14373, -17256, 1100), ('TH02', 14650, -13560, 1500)], dodatkowe=[box(*e['b'][:2], *e['b'][3:5]) for e in D.elementy() if e['rzut']])}
oczekuj('położenia rev2: KL8 w świetle drzwi D-1.07 (KP-01)', ('KL8', 'KP-01') in stare, stare)
oczekuj('położenia rev2: N4 w świetle okna O4 (KP-01)', ('N4', 'KP-01') in stare, stare)
oczekuj('położenia rev2: TH02 poza ścianą i zabudową (KP-02)', ('TH02', 'KP-02') in stare, stare)
oczekuj('baza: kontaktrony KT06/KT07 pominięte (montaż w ramie okna)', not any(r[0].startswith('KT') for r in w), w)

prop = [(p[0], p[3], p[4], p[5]) for p in D.PUNKTY if p[2] != 'usunięty']
zab = [box(*e['b'][:2], *e['b'][3:5]) for e in D.elementy() if e['rzut'] or e['typ'] in ('blenda',)]
wp = KP.sprawdz(prop, dodatkowe=zab, pomin_sciany=('SW16',), wytnij=box(15400, -13600, 15700, -11119))
oczekuj(f'propozycje syp_dane.PUNKTY ({len(prop)}): bez ustaleń KP-01/KP-02', not wp, wp)

# próba celowego błędu: punkt w świetle okna O8 garderoby
wb = KP.sprawdz([('TEST', 17700, -12200, 1100)])
oczekuj('celowy błąd: punkt w świetle okna O8 wykryty', any(r[1] == 'KP-01' and 'O8' in r[2] for r in wb), wb)

wh = KP.wysokosci(pts)
oczekuj('KP-03: gniazda H 300 i włączniki H 1100 na parterze (P-260)', not wh, wh)
oczekuj('celowy błąd KP-03: włącznik H 1050 wykryty', [r[0] for r in KP.wysokosci({**pts, 'KL10': [*pts['KL10'][:4], 1050, *pts['KL10'][5:]]})] == ['KL10'])

caly = KP.sprawdz([(k, a[2], a[3], a[4]) for k, a in pts.items()])
print('\nINFORMACYJNIE — KP-01 w całym parterze (baza punktów):')
for r in [r for r in caly if r[1] == 'KP-01']:
    print('  ', pts[r[0]][0], r[0], r[2])
print('\nWYNIK:', 'wszystko wykryte' if not bledy else f'BŁĘDY: {bledy}')
sys.exit(1 if bledy else 0)
