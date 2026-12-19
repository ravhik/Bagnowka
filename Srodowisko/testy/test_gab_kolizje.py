# -*- coding: utf-8 -*-
"""Test geometrii koncepcji gabinetu 1.04 (Srodowisko/narzedzia/pt2/gab_dane.py) — reguły z koncepcji 2026-12-19:
  G-01  żadna zabudowa, mebel ani sprzęt nie wchodzi w mur (rdzeń + tynk) — tryby dzień, goście i wariant S (sypialnia);
  G-02  bryły nie nachodzą na siebie w 3D (części zabudowy porównywane tylko z elementami spoza niej);
  G-03  wymiary ergonomiczne gab_dane.ERGONOMIA spełniają wymagania;
  G-04  skrzydło drzwi D-1.04 (810, 90°) i skrzydła okien O4 (zawiasy zach.) i O3 (zawiasy płd.) nie zahaczają o zabudowę i meble
        stałe (fotel na kółkach pominięty — odsuwa się);
  G-05  punkty instalacji z gab_dane.PUNKTY spełniają KP-01 / KP-02 (nie w świetle otworu, na licu ściany);
  G-06  łączniki i czujniki ścienne nie są zasłonięte meblem (punkt nad lub obok mebla), gniazda — świadome wyjątki (za biurkiem, w cokole);
  G-07  celowo wstawione błędy są wykrywane;
  G-08  (rev. 3, uwaga inwestora: stopy dotykają ściany za biurkiem) gniazda i RJ45 za biurkiem leżą poza strefą stóp
        (wtyczka nie jest kopana); osłony ściany inwestor nie chce — ściana farbą klasy 1;
  G-09  (preferencja inwestora z 1.07: narożniki i styki zabudów rozwiązane) na ścianie zach. między witryną, blendą, komodą i ścianami
        nie zostaje pas bez funkcji (1…300 mm) — błąd rev. 2: pas 200 przy ścianie płn. po usunięciu zasłony.
Danych projektu nie zmienia. Uruchomienie: Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\testy\\test_gab_kolizje.py (kod 1 przy błędzie)."""
import math
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(S / 'narzedzia' / 'ogrod'))
sys.path.insert(0, str(S / 'narzedzia' / 'pt2'))
from shapely.geometry import Polygon, box  # noqa: E402
from shapely.ops import unary_union  # noqa: E402

import gab_dane as D  # noqa: E402
import kontrola_punktow as KP  # noqa: E402
import src as OG  # noqa: E402

MURY = unary_union([b.buffer(15, join_style=2) for k, _, w, b in OG.sciany_parteru()])
POMIN_MUR = ('dywan', 'led', 'frez', 'plecy')
POMIN_3D = ('dywan', 'led', 'frez')
CZESCI = {'WIT': ('WIT-', 'W1-', 'CAR', 'SMN-W'), 'KOM': ('KOM-', 'SMN-K', 'DRK', 'AMS'), 'BRK': ('BRK-',), 'SOF': ('SOF-',),
          'PTV': ('PTV-', 'W2-')}                           # części zabudowy (korpus z częściami nie jest porównywany)
# świadome kolizje skrzydeł: stoliczek / szafka nocna przy oknie O3 (wytyczna inwestora rev. 1) — lekkie, przesuwane przy otwarciu
# na oścież; uchył bez kolizji
WYJATKI_SKRZYDEL = {('O3 (zawiasy płd.)', 'STO'), ('O3 (zawiasy płd.)', 'LMN'), ('O3 (zawiasy płd.)', 'SZN')}
bledy = []


def grupa(i):
    for g, pre in CZESCI.items():
        if i == g or i.startswith(pre):
            return g
    return None


def g01(E):
    return [(e['id'], round(box(*e['b'][:2], *e['b'][3:5]).intersection(MURY).area)) for e in E
            if e['typ'] not in POMIN_MUR and box(*e['b'][:2], *e['b'][3:5]).intersection(MURY).area > 5]


def g02(E):
    rz = [e for e in E if e['typ'] not in POMIN_3D]
    out = []
    for i in range(len(rz)):
        for j in range(i + 1, len(rz)):
            a, b = rz[i], rz[j]
            ga, gb = grupa(a['id']), grupa(b['id'])
            if ga and ga == gb and (a['id'] != ga and b['id'] != ga or True):
                # części tej samej zabudowy: korpus z częściami pomijamy, części między sobą sprawdzamy
                if a['id'] == ga or b['id'] == ga:
                    continue
            A, B = a['b'], b['b']
            d = [min(A[k + 3], B[k + 3]) - max(A[k], B[k]) for k in range(3)]
            if min(d) > 1:
                out.append((a['id'], b['id'], [round(v) for v in d]))
    return out


def wycinek(c, r, a0, a1, n=24):
    return Polygon([c] + [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)])


SKRZYDLA = {  # nazwa: (wycinek obrotu skrzydła w rzucie, wysokość dolnej krawędzi skrzydła, górna)
    'D-1.04 (810, zawias zach.)': (wycinek(D.ZAWIAS, D.SKRZYDLO, 0, 90), 0, 2080),
    'O4 (zawiasy zach.)': (wycinek(D.ZAWIAS_O4, D.OKNO_O4[1] - D.OKNO_O4[0] - 30, 270, 360), 40, 2300),
    'O3 (zawiasy płd.)': (wycinek(D.ZAWIAS_O3, D.OKNO_O3[1] - D.OKNO_O3[0] - 30, 90, 180), 40, 2300),
}


def g04(E):
    out = []
    for nm, (g, z0, z1) in SKRZYDLA.items():
        for e in E:
            if e['typ'] in ('dywan', 'led', 'frez', 'fotel') or e['b'][2] >= z1 or e['b'][5] <= z0:
                continue
            p = box(*e['b'][:2], *e['b'][3:5]).intersection(g).area
            if p > 50 and (nm, e['id']) not in WYJATKI_SKRZYDEL:
                out.append((nm, e['id'], round(p)))
    return out


def g09(E):
    pas = sorted((e['b'][1], e['b'][4]) for e in E if e['id'] in ('WIT', 'WIT-bl', 'KOM'))
    gr = [D.YS] + [v for ab in pas for v in ab] + [D.YN]
    return [(round(gr[i]), round(gr[i + 1])) for i in range(0, len(gr), 2) if 1 < gr[i + 1] - gr[i] < 300]


def oczekuj(opis, ok, szczeg=''):
    print('OK  ' if ok else 'BŁĄD', opis, '' if ok else f'— {szczeg}')
    if not ok:
        bledy.append(opis)


for tryb in ('dzien', 'goscie', 'sypialnia'):
    E = D.elementy(tryb)
    w1, w2, w4 = g01(E), g02(E), g04(E)
    oczekuj(f'G-01 [{tryb}] brak elementów w murach ({len(E)} elementów)', not w1, w1)
    oczekuj(f'G-02 [{tryb}] brak nakładania brył', not w2, w2)
    oczekuj(f'G-04 [{tryb}] skrzydła drzwi i okien bez kolizji', not w4, w4)
for k, v, wym, _ in D.ERGONOMIA:
    lim = wym.replace('≥', '').replace(' ', '')
    ok = v >= float(lim) if '–' not in lim else float(lim.split('–')[0]) <= v <= float(lim.split('–')[1])
    oczekuj(f'G-03 {k}: {v:.0f} ({wym})', ok)
kp = KP.sprawdz([(p[0], p[3], p[4], p[5]) for p in D.PUNKTY if p[2] != 'nawiew'])
oczekuj(f'G-05 KP-01/KP-02 dla {len(D.PUNKTY)} punktów', not kp, kp)

# G-06: łączniki, czujniki ścienne i gniazda ogólne — nie za meblem (rzut punktu 60 mm przed ścianę nie trafia w mebel na jego wysokości)
SWIADOME = {'GN7': 'za biurkiem — listwa w koszu kablowym', 'LAN01': 'za biurkiem', 'LN01b': 'w cokole komód (zasilacz LED)', 'W1': 'za wieńcem witryny',
            'W2': 'w komodzie M3 (zasilacz LED za rewizją)', 'GN3D': 'we wnęce drukarki M1 (dostępne)', 'GN8a': 'za stoliczkiem — wtyczka lampki',
            'GN51': 'w wycięciu zabudowy za TV', 'LAN08': 'w wycięciu zabudowy za TV', 'HD04': 'w wycięciu zabudowy za TV'}
E = D.elementy('dzien')


def zaslaniajace(p):
    pid, x, y, h = p[0], p[3], p[4], p[5]
    if h >= 2700:
        return []
    nx, ny = (60 if abs(x - D.XW) < 5 else -60 if abs(x - D.XE) < 5 else 0), (-60 if abs(y - D.YN) < 5 else 60 if abs(y - D.YS) < 5 else 0)
    q = (x + nx, y + ny)
    return [e['id'] for e in E if e['typ'] not in ('dywan', 'led', 'frez', 'zaslona') and e['b'][0] <= q[0] <= e['b'][3] and e['b'][1] <= q[1] <= e['b'][4]
            and e['b'][2] - 40 <= h <= e['b'][5] + 40]


zas = [(p[0], zaslaniajace(p)) for p in D.PUNKTY if p[0] not in SWIADOME and zaslaniajace(p)]
oczekuj('G-06 punkty ścienne nie są zasłonięte meblami (wyjątki: ' + ', '.join(SWIADOME) + ')', not zas, zas)

w9 = g09(D.elementy('dzien'))
oczekuj('G-09 ściana zach.: brak pasów bez funkcji między zabudowami i ścianami', not w9, w9)
g8 = D.strefa_stop()
oczekuj(f'G-08 gniazda i RJ45 za biurkiem poza strefą stóp {D.STOPY[0]}…{D.STOPY[1]} (zapas {g8[0]:.0f} mm)', not g8[1], g8[1])

zly = [dict(id='TEST-MUR', typ='szafa', b=(D.XW - 100, -5000, 0, D.XW + 300, -4800, 900)),
       dict(id='TEST-A', typ='szafa', b=(15000, -5000, 0, 15300, -4800, 900)), dict(id='TEST-B', typ='szafa', b=(15200, -4900, 500, 15400, -4700, 1200)),
       dict(id='TEST-DRZWI', typ='szafa', b=(D.XW, -6700, 0, D.XW + 450, -6500, 800))]
oczekuj('G-07 celowy element w murze wykryty', any(i == 'TEST-MUR' for i, _ in g01(zly)))
oczekuj('G-07 celowe nakładanie brył wykryte', any({'TEST-A', 'TEST-B'} == {a, b} for a, b, _ in g02(zly)))
oczekuj('G-07 komoda w zasięgu skrzydła drzwi wykryta', any(e == 'TEST-DRZWI' for _, e, _ in g04(zly)))
oczekuj('G-07 punkt w świetle okna wykryty', bool(KP.sprawdz([('TEST-N', D.XE, -5200, 1100)])))
oczekuj('G-07 pas 200 między witryną a ścianą wykryty', bool(g09([dict(id='WIT', b=(D.XW, -4784, 100, D.XW + 450, -3984, 2200)),
                                                                 dict(id='KOM', b=(D.XW, -6454, 100, D.XW + 450, -4784, 700))])))
oczekuj('G-07 gniazdo w strefie stóp za biurkiem wykryte', D.strefa_stop([('TEST-GN', '1.04', 'gniazdo', D.KRZ[0], D.YN, 300)])[1] == ['TEST-GN'])
print('\nWYNIK:', 'wszystko poprawne' if not bledy else f'BŁĘDY: {bledy}')
sys.exit(1 if bledy else 0)
