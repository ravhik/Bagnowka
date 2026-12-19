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
        nie zostaje pas bez funkcji (1…300 mm) — błąd rev. 2: pas 200 przy ścianie płn. po usunięciu zasłony;
  G-10  (rev. 4) ID punktów i adresy modułów RPral / linie SATEL z propozycji nie są zajęte przez inny pokój (baza parteru, pokoje
        poddasza) — błąd rev. 3: KL5 (łazienka 1.05), TH04 (2.06), DET08 i Z48 (2.07), IO1.DI08 (pralnia);
  G-11  (rev. 4, uwaga inwestora) osprzęt w poziomych ramkach Simon 55 na czterech wysokościach, bez kolizji z otworami, narożnikami
        i sąsiednią ramką; klawisze światła i żaluzji przy wejściu po stronie klamki; każdy punkt ścienny należy do ramki;
        ramka GN3D mieści się między drukarką a przegrodą wnęki (błąd rev. 3: 4 mm w przegrodzie).
Danych projektu nie zmienia. Uruchomienie: Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\testy\\test_gab_kolizje.py (kod 1 przy błędzie)."""
import json
import math
import re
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
CZESCI = {'WIT': ('WIT-', 'G5-', 'CAR', 'SMN-W'), 'KOM': ('KOM-', 'SMN-K', 'DRK', 'AMS'), 'BRK': ('BRK-',), 'SOF': ('SOF-',),
          'PTV': ('PTV-', 'G6-')}                           # części zabudowy (korpus z częściami nie jest porównywany)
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
SWIADOME = {'GN7': 'za biurkiem — listwa w koszu kablowym', 'LAN01': 'za biurkiem', 'LN01b': 'w cokole komód (zasilacz LED)', 'G5': 'za wieńcem witryny',
            'G6': 'w komodzie M3 (zasilacz LED za rewizją)', 'GN3D': 'we wnęce drukarki M1 (dostępne)', 'GN8a': 'za stoliczkiem — wtyczka lampki', 'GN8b': 'za stoliczkiem — gniazdo stałe',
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


# ---------------- G-10: ID i adresy wobec reszty domu
R = S.parent
ADR = re.compile(r'(?:(RPral|R-AUT|RG|RP1)[ /])?(IO\d|PWM\d|DIM\d)\.(DI|DO|IN|CH|O)(\d+)(?:[/–-](\d+))?')
# znana rozbieżność dokumentów (STATUS 1.04, 1.07): baza punktów ma SM4 na PWM2.CH3-4, elektryka_sh.yaml — na CH1; ujednolicić w Bramce 3
WYJATKI_ADR = {'RPral/PWM2.CH3'}


def adresy(tekst, szafa=None):
    """Adresy modułów z tekstu → {'RPral/IO1.DI4', …}; bez przedrostka szafy — szafa punktu (szafa=None: tylko adresy z przedrostkiem)."""
    out = set()
    for sz, mod, rodz, a, b in ADR.findall(tekst):
        if sz or szafa:
            for n in range(int(a), int(b or a) + 1) if int(b or a) >= int(a) else (int(a),):
                out.add(f'{sz or szafa}/{mod}.{rodz}{n}')
    return out


def zajete():
    """(ID → pokój, adres → ID, linia SATEL → ID) dla punktów spoza 1.04."""
    baza = json.loads((R / '01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text(encoding='utf-8'))['punkty']
    ids, adr, linie = {}, {}, {}
    for pid, p in baza.items():
        if p[0] == '1.04':
            continue
        ids[pid] = p[0]
        for a in adresy(str(p[5]), p[9]):
            adr.setdefault(a, pid)
        for q in re.findall(r'\bZ(\d{2})\b', str(p[5])):
            linie.setdefault(int(q), pid)
    for f in sorted((R / '02_Kondygnacje/02_Poddasze').glob('*/pokoj.yaml')):
        t = f.read_text(encoding='utf-8')
        for blok in re.split(r'\n(?=  [A-ZŁŚ][\w.-]*:\n    xyz:)', t)[1:]:
            pid = blok.strip().split(':')[0]
            ids.setdefault(pid, f.parent.name[:4])
            for q in re.findall(r'ster:.*?\bZ(\d{2})\b', blok):
                linie.setdefault(int(q), pid)
    return ids, adr, linie


def g10(punkty, zaj=None):
    ids, adr, linie = zaj or zajete()
    out = []
    for p in punkty:
        if p[0] in ids:
            out.append((p[0], f'ID zajęte w {ids[p[0]]}'))
        out += [(p[0], f'{a} zajęte przez {adr[a]}') for a in sorted(adresy(p[8], 'RPral')) if a in adr and a not in WYJATKI_ADR]
        out += [(p[0], f'linia Z{q} zajęta przez {linie[int(q)]}') for q in re.findall(r'SATEL Z(\d{2})', p[8]) if int(q) in linie]
    wl = {}                                                   # dwa punkty 1.04 na jednym wejściu
    for p in punkty:
        for a in adresy(p[8], 'RPral'):
            if re.search(r'\.(DI|IN)\d', a):
                wl.setdefault(a, []).append(p[0])
    return out + [(v[0], f'{a} użyte przez {v}') for a, v in wl.items() if len(v) > 1]


ZAJ = zajete()
w10 = g10(D.PUNKTY, ZAJ)
oczekuj(f'G-10 ID, adresy RPral i linie SATEL bez kolizji z domem ({len(ZAJ[0])} punktów, {len(ZAJ[1])} adresów, {len(ZAJ[2])} linii)', not w10, w10)

# ---------------- G-11: ramki osprzętu
w11 = D.kontrola_ramek()
w_ramce = {m for r in D.RAMKI for m in r[4]}
poza = [p[0] for p in D.PUNKTY if (p[2] in ('gniazdo', 'łącznik', 'LAN', 'nocna') or p[0].startswith(('TS', 'TH'))) and p[0] not in w_ramce]
obce = sorted(w_ramce - {p[0] for p in D.PUNKTY})
oczekuj(f'G-11 {len(D.RAMKI)} ramek poziomych: otwory, narożniki, odstępy, rzędy wysokości, sterowanie przy wejściu', not w11, w11)
oczekuj('G-11 każdy punkt ścienny należy do ramki i każda ramka ma punkty', not poza and not obce, (poza, obce))
EL = {e['id']: e['b'] for e in D.elementy('dzien')}
g3 = D.ramka_gran(D.ramka_punktu('GN3D'))
oczekuj(f"G-11 ramka GN3D między drukarką a przegrodą wnęki (luz {g3[0] - EL['DRK'][4]:.0f} / {EL['KOM-M1-p'][1] - g3[1]:.0f} mm)",
        g3[0] >= EL['DRK'][4] and g3[1] <= EL['KOM-M1-p'][1])
kl = {a for m in D.KLAWISZE.values() for k in m[1] for a in adresy(k[5], 'RPral') if re.search(r'\.(DI|IN)\d', a)}
pk = {a for p in D.PUNKTY if p[0] in D.KLAWISZE for a in adresy(p[8], 'RPral')}
oczekuj(f'G-11 wejścia klawiszy zgodne w tabeli KLAWISZE i PUNKTY ({len(kl)})', kl == pk, sorted(kl ^ pk))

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
T_ = ('1.04', 'łącznik', D.XE, -4690, 1050, '', '')
oczekuj('G-07 zajęte ID (KL5 — 1.05, TH04 — 2.06) wykryte', len(g10([('KL5', *T_, '—'), ('TH04', *T_, '—')], ZAJ)) == 2)
oczekuj('G-07 zajęte wejście (IO1.DI08) i linia SATEL (Z48) wykryte', len(g10([('TEST-1', *T_, 'IO1.DI08'), ('TEST-2', *T_, 'SATEL Z48')], ZAJ)) == 2)
bez = [r for r in D.RAMKI if r[0] != 'RM2']
oczekuj('G-07 brak klawiszy światła i żaluzji przy wejściu wykryty', len([w for w in D.kontrola_ramek(bez) if w[0].startswith('KL3')]) == 2)
oczekuj('G-07 ramka w świetle okna, na złej wysokości i nachodząca wykryta',
        len(D.kontrola_ramek(D.RAMKI + [('TEST-R', 'N', 17200, 320, ('LAN01',), True, ''), ('TEST-O', 'N', 15720, 300, ('GN7',), True, '')])) >= 4)
print('\nWYNIK:', 'wszystko poprawne' if not bledy else f'BŁĘDY: {bledy}')
sys.exit(1 if bledy else 0)
