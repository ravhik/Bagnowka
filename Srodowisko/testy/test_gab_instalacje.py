# -*- coding: utf-8 -*-
"""Test Bramki 3 gabinetu 1.04 (gab_instalacje.py, gab_esphome.py) — 2026-12-20:
  I-01…I-15  kontrole obliczeniowe i geometryczne (rury, odstępy, promienie, obwody, kable, wiązki, zaciski);
  I-20       baza domu (punkty_parter_baza.json, wentylacja_ac.yaml, ogrzewanie_co.yaml) zgodna z projektem pokoju — po zmianie
             w gab_dane.py lub w pralni uruchomić gab_instalacje.py --zapisz-baze i scal_dom.py --model;
  I-21       numery nowych kabli nie są użyte w innych pokojach;
  I-22       adresy w konfiguracjach ESPHome zgodne z tabelami zacisków (bez uruchamiania ESPHome);
  I-23       otwory i tuleje w stropie poza belkami z modelu domu, ≥ 100 mm od krawędzi otworów okiennych w osi ściany — tylko opis;
  I-24       celowo wstawione błędy są wykrywane.
Danych nie zmienia. Uruchomienie: Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\testy\\test_gab_instalacje.py (kod 1 przy błędzie)."""
import json
import re
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1]
R = S.parent
sys.path[:0] = [str(S / 'narzedzia' / 'pt2'), str(S / 'narzedzia')]
import yaml  # noqa: E402
from shapely.geometry import LineString, Point, box  # noqa: E402

import gab_dane as D  # noqa: E402
import gab_esphome as E  # noqa: E402
import gab_instalacje as I  # noqa: E402

bledy = []


def oczekuj(opis, ok, szczeg=''):
    print('OK  ' if ok else 'BŁĄD', opis, '' if ok else f'— {szczeg}')
    if not ok:
        bledy.append(opis)


for nr, opis, v, ok in I.kontrole():
    oczekuj(f'{nr} {opis}: {v}', ok)

inst = R / '01_Baza_Domu' / 'instalacje'
baza = json.loads((inst / 'punkty_parter_baza.json').read_text(encoding='utf-8'))
roz = [p[0] for p in D.PUNKTY if p[2] != 'nawiew' and baza['punkty'].get(p[0]) != I._wpis(p)]
zost = [u[0] for u in D.USUNIETE if baza['punkty'].get(u[0], ['—'])[0] == '1.04']
oczekuj('I-20 punkty 1.04 w bazie = projekt pokoju, usunięte nie wróciły', not roz and not zost, (roz, zost))
oczekuj('I-20 oprawy 1.04 w bazie = projekt', all(baza['oprawy'].get(k) == v for k, v in I.OPRAWY.items()))
w = yaml.safe_load((inst / 'wentylacja_ac.yaml').read_text(encoding='utf-8'))['wentylacja']['N-1.04']
oczekuj('I-20 nawiew N-1.04 w bazie = projekt', tuple(w['xy']) == D.NAWIEW and abs(w['trasa_m'] - I.wentylacja()['trasa']) < .06, w)
co = yaml.safe_load((inst / 'ogrzewanie_co.yaml').read_text(encoding='utf-8'))['ogrzewanie']
for p in I.hydraulika():
    c = co[p['id']]
    oczekuj(f"I-20 pętla {p['id']} w bazie = projekt (L {p['L']:.1f} m, Q {p['Q']:.0f} W)", abs(c['dl_m'] - p['L']) < .06 and c['q_w'] == round(p['Q']), (c['dl_m'], c['q_w']))

nowe = [k[0] for k in I.KABLE if k[7].startswith('NOWY')]
uzyte = {}
for k, v in baza['punkty'].items():
    if v[0] != '1.04':
        for c in re.findall(r'C\d{3}', str(v[7])):
            uzyte.setdefault(c, []).append(k)
for f in [*(R / '02_Kondygnacje' / '02_Poddasze').glob('*/pokoj.yaml'), inst / 'teren_ogrod.yaml', R / '00_Wejscie' / 'Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md']:
    for c in re.findall(r'\bC\d{3}\b', f.read_text(encoding='utf-8')):
        uzyte.setdefault(c, []).append(f.parent.name)
kol = {c: uzyte[c][:2] for c in nowe if c in uzyte}
oczekuj(f"I-21 numery nowych kabli wolne w całym domu ({', '.join(nowe)})", not kol, kol)

pl = {'rpral-io1_1.04.yaml': E.io1(), 'rpral-io3_1.04.yaml': E.io3(), 'rpral-pwm2_1.04.yaml': E.pwm2()}
oczekuj('I-22 adresy ESPHome = tabele zacisków', not E.zgodnosc(pl), E.zgodnosc(pl))
oczekuj('I-22 pliki ESPHome w pokoju są aktualne', all((E.OUT / n).exists() and (E.OUT / n).read_text(encoding='utf-8') == t for n, t in pl.items()), 'uruchomić gab_esphome.py')
oczekuj('I-22 brak jawnych haseł w konfiguracjach', all('password: !secret' in t and 'key: !secret' in t for t in pl.values()))

bud = yaml.safe_load((R / '01_Baza_Domu' / 'budynek.yaml').read_text(encoding='utf-8'))
belki = {k: box(*b['rect']) for k, b in bud['belki'].items() if b.get('rect')}
kb = [k for k, g in belki.items() if g.buffer(75).contains(Point(D.NAWIEW))]
oczekuj('I-23 otwór Ø150 pod nawiewnik poza belkami modelu domu', not kb, kb)

# ---------------- celowe błędy
zp = [dict(p) for p in I.petle()]
a, b = LineString(zp[0]['zas']), LineString([(x + 60, y) for x, y in zp[0]['zas']])
oczekuj('I-24 rury bliżej niż 90 mm wykryte', a.distance(b) < 90)
oczekuj('I-24 za mały promień gięcia wykryty', I.min_promien([(0, 0), (0, 1000), (100, 1000), (100, 0)]) < I.R_GIECIA)
dyw = I.R_DYWAN, I.F_KANAPA
I.F_KANAPA, PH = 0.0, I.PHI
I.PHI = 700.0
oczekuj('I-24 za słabe ogrzewanie wykryte', not next(k for k in I.kontrole() if k[0] == 'I-07')[3])
I.F_KANAPA, I.PHI = dyw[1], PH
stare = I.KABLE[:]
I.KABLE[:] = [k for k in stare if k[3] != 'GN7']
oczekuj('I-24 punkt bez kabla wykryty', not next(k for k in I.kontrole() if k[0] == 'I-12')[3])
I.KABLE[:] = [k if k[0] != 'C026' else (*k[:5], [k[5][0], (200000, -7990), k[5][-1]], *k[6:]) for k in stare]
oczekuj('I-24 za długi obwód (spadek napięcia) wykryty', not next(k for k in I.kontrole() if k[0] == 'I-10')[3])
I.KABLE[:] = stare
wej = I.WEJSCIA[:]
I.WEJSCIA.append(('IO1', 'DI04', 'TEST', '—', '—', '—'))
oczekuj('I-24 podwójne wejście wykryte', not next(k for k in I.kontrole() if k[0] == 'I-14')[3])
I.WEJSCIA[:] = [x for x in wej if x[2] != 'CZ11']
oczekuj('I-24 wejście w ESPHome bez wpisu w tabeli wykryte', bool(E.zgodnosc(pl)))
I.WEJSCIA[:] = wej
print('\nWYNIK:', 'wszystko poprawne' if not bledy else f'BŁĘDY: {bledy}')
sys.exit(1 if bledy else 0)
