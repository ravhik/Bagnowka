# -*- coding: utf-8 -*-
"""Sterowanie strefy dziennej (P-331, P-332): kontrola 01_Baza_Domu/instalacje/sterowanie_dzienna.yaml z bazą punktów i modułami, tabele do arkuszy, dokument dla elektryka i stolarza.

SD-01 osprzęt tylko z listy, najwyżej 4 klawisze w puszce, krotność ramki = liczba modułów; SD-02 adresy = baza punktów i moduly_io;
SD-03 moduły w ramce co 71 mm, ta sama ściana; SD-04 ramka poza zasłoną i maskownicą, ≥ 100 mm w bok od panelu HA1;
SD-05 żyły: klawisze + wspólny + co najmniej 2 wolne ≤ 8 na Cat.6, powyżej 6 klawiszy w ramce dwa kable; SD-06 blokady KT08 i KT09 w module; SD-07 lista weryfikacyjna prefabrykacji kompletna;
SD-09 (P-333) w ramce tylko klawisze, czujnik w puszce za mechanizmem;
SD-08 bryła klawiszy w modelu (instalacje.yaml: par.moduly) = moduły z tego pliku.
Użycie: sterowanie_dzienna.py → kontrola i zapis dokumentu; test: Srodowisko/testy/test_sterowanie_dzienna.py.
"""
import json
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
INST = ROOT / '01_Baza_Domu/instalacje'
DOK = ROOT / '02_Kondygnacje/01_Parter/1.10_Jadalnia_schody/03_instalacje/Sterowanie_strefy_dziennej.md'
czyt = lambda p: yaml.safe_load(p.read_text(encoding='utf8'))
MIEJSCE = {'KL10': '1.10, ściana WC przy wejściu z holu', 'KL24': '1.09, za sofą, 150 mm od narożnika',
           'KL25': '1.11, panel KB-3 przy piekarniku', 'KL26': '1.11, przy drzwiach tarasowych O7'}
POZ = {4: ('lewa góra', 'lewa dół', 'prawa góra', 'prawa dół'), 2: ('lewy', 'prawy'), 1: ('cały',), 3: ('lewy', 'środkowy', 'prawy')}


def wczytaj():
    return (czyt(INST / 'sterowanie_dzienna.yaml'), json.loads((INST / 'punkty_parter_baza.json').read_text(encoding='utf8'))['punkty'],
            czyt(ROOT / 'Srodowisko/dane/instalacje.yaml'), czyt(ROOT / 'Srodowisko/dane/architektura.yaml'))


def symbol(mech, kolor='/142'):
    return mech + kolor if mech.startswith('T') and '.' in mech else mech


def klawisze(pt):
    return {k: l for m in pt['moduly'] for k, l in m.get('klawisze', {}).items()}


def adresy(ster):
    """'k1→IO1.DI02 + PWM1.IN1; k1→…' → {'k1': {adresy}}"""
    out = {}
    for c in ster.split(';'):
        m = re.match(r'\s*(k\d)→(.+)', c)
        if m:
            out.setdefault(m[1], set()).update(re.findall(r'(?:IO|PWM)\d\.(?:DI|IN)\d+', m[2]))
    return out


def ramka_mm(pt):
    """Obrys ramki wzdłuż ściany i w pionie: (x0, x1, y0, y1, z0, z1). Simon 55 Line: 90 mm + 71 na kolejny moduł."""
    p = [m['poz'] for m in pt['moduly']]
    os_ = 0 if pt['moduly'][0]['poz'][1] in (-13185, -9615) else 1
    d = [0, 0]
    d[os_] = 45
    return (min(q[0] for q in p) - d[0], max(q[0] for q in p) + d[0], min(q[1] for q in p) - d[1], max(q[1] for q in p) + d[1], min(q[2] for q in p) - 45, max(q[2] for q in p) + 45)


def kontrola(S, P, I, A):
    e = []
    mech = S['osprzet']['mechanizmy']
    mod = {m['module'].split('/')[1]: m['assign'] for m in I['moduly_io']}
    wpis = {f'{n}.{a}': t.strip() for n, s in mod.items() for a, t in re.findall(r'(DI\d+|IN\d+)\s+([^;]+)', s)}
    for n, pt in S['punkty'].items():
        K = klawisze(pt)
        if pt['ramka'] != len(pt['moduly']):
            e.append((n, 'SD-01', 'krotność ramki'))
        for m in pt['moduly']:
            k = m.get('klawisze')
            if k and (m['mech'] not in mech or len(k) != mech[m['mech']]['klaw'] or len(k) > 4):
                e.append((n, 'SD-01', f"{m['mech']}: {len(k)} klawiszy"))
        baza = adresy(P[n][5])
        for k, l in K.items():
            we = set(S['linie'][l]['we'])
            if baza.get(k) != we:
                e.append((n, 'SD-02', f'{k}: baza {sorted(baza.get(k, []))}, linia {l} {sorted(we)}'))
            for a in we:
                if f'{n}.{k}' not in wpis.get(a, '').split(' + '):
                    e.append((n, 'SD-02', f'{k}: brak w moduly_io {a}'))
        if set(baza) - set(K):
            e.append((n, 'SD-02', f'nadmiar w bazie {sorted(set(baza) - set(K))}'))
        if any(not m.get('klawisze') for m in pt['moduly']):
            e.append((n, 'SD-09', 'pole bez klawiszy'))
        c = pt.get('pod_klawiszem')
        if c and P[c][2:5] != P[n][2:5]:
            e.append((n, 'SD-09', f'{c} poza puszką klawisza'))
        for a, b in zip(pt['moduly'], pt['moduly'][1:]):
            r = [abs(x - y) for x, y in zip(a['poz'], b['poz'])]
            if sorted(r) != [0, 0, 71]:
                e.append((n, 'SD-03', f'raster {r}'))
        x0, x1, y0, y1, z0, z1 = ramka_mm(pt)
        for kn, q in A['karnisze'].items():
            a, z = q['rect'], q['zaslona']
            if pt['pom'] == q['pom'] and y1 >= a[1] - 60 and y0 <= a[3] and x1 > z['od'] - 50 and x0 < z['do'] + 50:
                e.append((n, 'SD-04', f"w zasłonie {kn}"))
        h = P['HA1']
        if abs(x0 - h[2]) < 100 and y0 < h[3] + 100 + 100 and y1 > h[3] - 100 - 100:
            e.append((n, 'SD-04', 'pod panelem HA1'))
        w = [k for l in pt['kable'].values() for k in l]
        if sorted(w) != sorted(K) or any(len(l) + 1 + 2 > 8 for l in pt['kable'].values()) or (len(K) > 6 and len(pt['kable']) < 2):
            e.append((n, 'SD-05', 'rozkład żył'))
        if set(re.findall(r'C\d+', P[n][7])) != set(pt['kable']):
            e.append((n, 'SD-05', f'kable w bazie {P[n][7]}'))
    for kt, a in (('KT08', 'IO1.DI21'), ('KT09', 'IO1.DI22')):
        if wpis.get(a) != kt:
            e.append((kt, 'SD-06', f'{a}: {wpis.get(a)}'))
    ID = {p['id']: p for p in I['punkty']}
    for n, pt in S['punkty'].items():
        p = ID[n]
        dx, dy = {0: (1, 0), 90: (0, 1), 180: (-1, 0), 270: (0, -1)}[p['rot']]                 # w prawo, patrząc na ścianę
        w = [[(m['poz'][0] - p['xy'][0]) * dx + (m['poz'][1] - p['xy'][1]) * dy, m['poz'][2] - p['z'], len(m.get('klawisze', {}))] for m in pt['moduly']]
        if p.get('par', {}).get('moduly') != w:
            e.append((n, 'SD-08', f'model {p.get("par", {}).get("moduly")}, dane {w}'))
    L = S.get('lista_RAUT', [])
    if [q['nr'] for q in L] != [1, 2, 3, 4] or not all(q.get(k) for q in L for k in ('co', 'jak', 'dobrze', 'zle')):
        e.append(('R-AUT', 'SD-07', 'lista weryfikacyjna'))
    return e


def wiersze(S, punkty=None):
    """[(punkt, klawisz, położenie, krótko, długo, dwuklik, wejścia, wyjścia)]"""
    out = []
    for n, pt in S['punkty'].items():
        if punkty and n not in punkty:
            continue
        for m in sorted((m for m in pt['moduly'] if 'klawisze' in m), key=lambda m: min(m['klawisze'])):
            for (k, l), poz in zip(m['klawisze'].items(), POZ[len(m['klawisze'])]):
                q = S['linie'][l]
                out.append((n, k, poz, q['krotko'], q['dlugo'], q['dwuklik'], ' + '.join(q['we']), q['wy']))
    return out


def wiersze_linii(S):
    """Tabela dla P4-13: jeden wiersz na linię, klawisze z tą samą funkcją razem."""
    out = []
    for l, q in S['linie'].items():
        kl = ', '.join(f'{n}.{k[1:]}' for n, pt in S['punkty'].items() for k, x in sorted(klawisze(pt).items()) if x == l)
        out.append((kl, q['krotko'], q['dlugo'], q['dwuklik'], ' + '.join(q['we']), q['wy']))
    return out


def osprzet(S):
    out = []
    kod = S['osprzet']['kolor']['kod']
    for n, pt in S['punkty'].items():
        out.append((n, MIEJSCE[n], ' | '.join(symbol(m['mech'], kod) for m in pt['moduly']), S['osprzet']['ramki'][pt['ramka']] + kod, pt['uklad']))
    return out


def zamowienie(S):
    kod, ile = S['osprzet']['kolor']['kod'], {}
    for pt in S['punkty'].values():
        for s in [symbol(m['mech'], kod) for m in pt['moduly'] if 'klawisze' in m] + [S['osprzet']['ramki'][pt['ramka']] + kod]:
            ile[s] = ile.get(s, 0) + 1
    return sorted(ile.items())


def bilans(S):
    out = []
    for n, pt in S['punkty'].items():
        for c, k in pt['kable'].items():
            out.append((n, c, f'{k[0]}–{k[-1]}', len(k), len(k) + 1, 8 - len(k) - 1))
    return out


def lista(S):
    return tab(('Nr', 'Co sprawdzić', 'Jak', 'Wynik prawidłowy', 'Gdy jest inaczej'), [(q['nr'], q['co'], q['jak'], q['dobrze'], q['zle']) for q in S['lista_RAUT']])


def rysuj_ramki(r, x, y, skala=5, punkty=None):
    """Widok ramek od frontu na papierze (lewy górny róg x, y); zwraca y pod rysunkiem."""
    S = wczytaj()[0]
    q = 1 / skala
    L = lambda pkt, lay='E-STEROWANIE', lw=25, z=False: r.p.add_lwpolyline(pkt, close=z, dxfattribs={'layer': lay, 'lineweight': lw})
    pr = lambda a, b, c, d, **k: L([(a, b), (c, b), (c, d), (a, d)], z=True, **k)
    ymin = y
    for n, pt in S['punkty'].items():
        if punkty and n not in punkty:
            continue
        pion, k = pt['uklad'] == 'pionowa', pt['ramka']
        W, H = (90 if pion else 19 + 71 * k) * q, (19 + 71 * k if pion else 90) * q
        r.pt(f"{n}   {S['osprzet']['ramki'][k]}{S['osprzet']['kolor']['kod']}", x, y - 2.4, 2.1, gr=True)
        t = y - 4
        pr(x, t - H, x + W, t, lw=35)
        for i, m in enumerate(pt['moduly']):
            a = x + (17.5 + (0 if pion else 71 * i)) * q
            b = t - (17.5 + (71 * i if pion else 0)) * q
            d = 55 * q
            pr(a, b - d, a + d, b, lw=18)
            kl = list(m.get('klawisze', {}).items())
            if len(kl) > 1:
                L([(a + d / 2, b), (a + d / 2, b - d)], lw=18)
            if len(kl) == 4:
                L([(a, b - d / 2), (a + d, b - d / 2)], lw=9)
            for (nr, l), (u, v) in zip(kl, ((0, .5), (0, 0), (.5, .5), (.5, 0)) if len(kl) == 4 else ((0, .25), (.5, .25)) if len(kl) == 2 else ((.25, .25),)):
                r.pt(nr[1:], a + (u + .25) * d - .45, b - d + (v + .25) * d - .6, 1.8)
        ymin = min(ymin, t - H)
        x += max(W, 24) + 5
    return ymin


def tab(nag, w):
    f = lambda r: '| ' + ' | '.join(str(x).replace(' | ', ', ') for x in r) + ' |'
    return '\n'.join([f(nag), '|' + '---|' * len(nag), *map(f, w)]) + '\n'


def dokument(S, P, A):
    O = S['osprzet']
    uz = {a for l in S['linie'].values() for a in l['we']}
    lok = []
    for n, pt in S['punkty'].items():
        for m in pt['moduly']:
            lok.append((n, symbol(m['mech']), *m['poz']))
    y = ramka_mm(S['punkty']['KL10'])
    t = f"""# Sterowanie strefy dziennej 1.09–1.11 (P-331, P-332, P-333)

> Wygenerowano z `01_Baza_Domu/instalacje/sterowanie_dzienna.yaml` skryptem `sterowanie_dzienna.py`. Nie edytować ręcznie. Do sprawdzenia przez projektanta elektryka z uprawnieniami.

## 1. Osprzęt

{O['seria']}. Kolor {O['kolor']['nazwa']}, kod {O['kolor']['kod']}.

{tab(('Punkt', 'Miejsce', 'Moduły (ramka pozioma: od lewej, pionowa: od góry)', 'Ramka', 'Układ'), osprzet(S))}
Do zamówienia:

{tab(('Symbol', 'Sztuk'), zamowienie(S))}
- Pod panelem HA1 nie ma żadnych klawiszy.
- Niedozwolone: {', '.join(O['zakaz'])}.
- Czujniki temperatury TS08 (KL24) i TS09 (KL10, dolna puszka): {O['czujnik']}. Końcówkę NTC umieścić przy dolnej krawędzi puszki, z dala od ściany; izolacja 5–10 mm na dnie i bokach. Wskazanie reaguje wolniej niż przy czujniku odsłoniętym, dlatego po uruchomieniu porównać je z termometrem w pokoju i wpisać korektę.
- TH03 (CO₂, wilgotność) nie jest w ramce, bo musi mieć ruch powietrza: sonda w skrzynce wywiewu W-1.11.
- Puszka {O['puszka']}. Złącza: {O['zlacza']}.
- Podświetlenie klawiszy: {O['podswietlenie']}.
- Karta przycisku podaje 10 A i 250 V, a nie podaje najmniejszego prądu styku. Przy wejściach 24 V o prądzie kilku mA zapytać producenta albo zrobić próbę na jednej sztuce przed zakupem reszty.

## 2. Klawisze i adresy w R-AUT

Krótko: {S['gesty']['krotko']}. Długo: {S['gesty']['dlugo']}. Dwuklik: {S['gesty']['dwuklik']}.

{tab(('Punkt', 'Klawisz', 'Położenie', 'Krótko', 'Długo', 'Dwuklik', 'Wejście', 'Wyjście'), wiersze(S))}
- Ten sam klawisz w różnych miejscach działa identycznie, bo jego styki są połączone równolegle na zaciskach w R-AUT.
- Bez Home Assistant i sieci LAN nie działają tylko: sceny Kolacja i Relaks, dołączenie J1 do Nastroju, zamknięcie osłon w scenie Film oraz długie naciśnięcie KL26.2 (ogród). Wtedy ogród włącza klawisz KL-T na tarasie.
- KL26.2 długo: moduł IO1 wysyła zdarzenie do Home Assistant, a ten naciska przycisk w module RG/IO1. Gdy świeci taras (kinkiety, stół albo pergola), gaśnie taras i ogród. W przeciwnym razie włącza się Kolacja. Drzewa świecące same od zmierzchu nie blokują Kolacji. Program: `rg-io1_ogrod.yaml`.
- KL25, górny moduł, lewa kołyska: Wietrzenie 30 min / koniec (decyzja inwestora 29.12.2026).
- „Wszystko wył.” gasi lampy ściemniane dwoma impulsami na wejściu ściemniacza Shelly. Wymaga to małego skryptu w Shelly (`shelly_wylacz.js`), który działa bez sieci. Sprawdzenie: rozdział 5, punkt 1.
- Linie J4, LED salonu, Gotowanie i KL26.2 wchodzą do kilku modułów. Sprawdzenie: rozdział 5, punkty 2 i 3.

### Blokady osłon

{tab(('Działanie', 'Kiedy', 'Droga', 'Poziom'), [(b['co'], b['gdy'], b['droga'], b['poziom']) for b in S['blokady']])}
Styk kontaktronu nie jest wpięty szeregowo w przekaźnik kierunku: przy otwarciu drzwi w czasie zjazdu odwróciłby napęd bez przerwy 0,3 s. Blokadę robi moduł R-AUT, a brak sygnału traktuje jak otwarte drzwi.

## 3. Położenie i korekty na rzutach

{tab(('Punkt', 'Moduł', 'X', 'Y', 'H'), lok)}
- **Ściana WC (tapeta Vinylpex Henry, zaoblenie R 80 mm przy holu, P-334):** przy zaobleniu w osi Y −10070 czujka PIR04 (H 2350) i pionowa ramka KL10 od +{y[4]} do +{y[5]} (do naroża zostaje {abs(-9884 - y[3])} mm, 61 mm prostej ściany od końca łuku). Obok tablet HA1 (Y −10380, H 1350; przerwa {abs(P['HA1'][3] + 100 - y[2])} mm ≥ 100 mm), pod parą gniazdo GN92 (Y −10225, H 300). Klimatyzator W3 bez zmian na osi Y −10984 (H 2350).
- **KL11 usunięty** razem z kablem C083. Jego funkcje: J1 i osłony jadalni na KL10 i KL25, LED zasłony J3 w Nastroju (KL25.2) i na tablecie.
- **IE-1.09, KL24:** ta sama oś, jeden klawisz tylko dla LED. Lampy i osłony salonu z KL10 i tabletu.
- **IE-1.11, KL25:** zostaje na osi X 5790, dochodzi drugi moduł na +1171.
- **IE-1.11, KL26:** miejsce bez zmian, długie naciśnięcie k2 steruje tarasem i ogrodem.

### Wytyczne dla stolarza, panel KB-3

{chr(10).join('- ' + q for q in S['stolarz_KB3'])}

## 4. Bilans wejść i żył

{tab(('Punkt', 'Kabel U/UTP Cat.6', 'Klawisze', 'Styki', 'Żyły ze wspólną', 'Wolne żyły'), bilans(S))}
- Klawiszy razem {sum(len(klawisze(p)) for p in S['punkty'].values())}, zajętych wejść {len(uz)}: IO1 {sum(a.startswith('IO1') for a in uz)}, PWM1 {sum(a.startswith('PWM1') for a in uz)}, PWM2 {sum(a.startswith('PWM2') for a in uz)}.
- Cały moduł IO1: 20 z 32 wejść i 23 z 32 wyjść. PWM1: 5 z 8 wejść. PWM2: 2 z 8 wejść. Wolny kanał ściemniacza DIM2.O2.
- Kable względem rev2: dochodzą C507 (KL10, ok. 18 m) i C508 (KL25, ok. 12 m), odpadają C083, C509, C066 i C067. YTKSY nie jest potrzebny.
- TS09 i TS08 mają własne kable (C428, C074), wprowadzone do tej samej puszki, i nie zajmują żył klawiszy.
- Każdy kabel ma własną żyłę wspólną. Biegunowość ustala się na dostarczonej płytce: rozdział 5, punkt 2. Liczba żył się nie zmienia.
- KT08 zajmuje ósmy, ostatni przekaźnik modułu INT-IORS w kasecie 1.14.

## 5. Lista weryfikacyjna prefabrykacji R-AUT

Uwagi wykonawcze (P-332). Wszystkie cztery punkty muszą mieć wynik, zanim rozdzielnica opuści warsztat. Wpisuje i podpisuje wykonawca.

{lista(S)}
{tab(('Nr', 'Wynik', 'Data', 'Podpis'), [(q['nr'], '', '', '') for q in S['lista_RAUT']])}"""
    return t


if __name__ == '__main__':
    S, P, I, A = wczytaj()
    e = kontrola(S, P, I, A)
    print(f"sterowanie strefy dziennej: {len(S['punkty'])} punktów, błędów {len(e)}", *e, sep='\n  ')
    if e:
        sys.exit(1)
    DOK.write_text(dokument(S, P, A), encoding='utf8', newline='\n')
    print(DOK)
