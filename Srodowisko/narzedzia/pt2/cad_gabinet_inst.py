# -*- coding: utf-8 -*-
"""Bramka 3 gabinetu 1.04 — rysunki wykonawcze instalacji (2026-12-20). Dane i obliczenia wyłącznie z gab_instalacje.py i gab_dane.py.

  IE-1.04_Elektryka_SmartHome         A1, 1:20 — punkty, wiązki przewodów na stropie, zejścia, kable z długościami, obwody z obliczeniami,
                                      puszki, tuleje i otwory w stropie przed betonowaniem;
  IE-1.04_02_Schemat_polaczen         A2 — schemat ideowy zasilania i zaciski modułów RPral, wejścia klawiszy żyła po żyle, odcięcie drukarki (L0),
                                      układ napędu żaluzji, próby i uruchomienie;
  IS-1.04_Sanitarne_CO_Wentylacja     A1, 1:20 — ślimaki CO02.03 / CO02.04 z rzeczywistym przebiegiem rur, dojścia do CO02 i kanały 1:50,
                                      przekrój posadzki 1:5, nawiewnik 1:10, bilans ciepła i chłodu, wentylacja.
Uruchomienie:  Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\narzedzia\\pt2\\cad_gabinet_inst.py
Wynik: Srodowisko/_build/parter/_robocze/dxf_pokoje/*.dxf (druk: CADCraft, układ = numer arkusza, fit:false)."""
import math

import cad_gabinet as CG
from cad_gabinet import D, OUT, Rys, box, m, okrag, podklad, punkty, zapisz
import gab_instalacje as I
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union

import src as OG

STADIUM = 'BRAMKA 3 — PROJEKT INSTALACJI — DO UZGODNIEŃ BRANŻOWYCH'
L2 = lambda v, n=1: f'{v:.{n}f}'.replace('.', ',')
XY = lambda p: f'{p[0] / 1000:.2f} / {p[1] / 1000:.2f}'.replace('.', ',')


def meble_kontur(r, dx=0, dy=0, zabudowa=True, nazwy=None):
    """Meble ruchome — kontur przerywany, zabudowa stała — wypełniona."""
    E = {e['id']: e['b'] for e in D.elementy()}
    for k in ('BRK', 'SOF', 'DYW'):
        b = E[k]
        r.wielokat(box(b[0] + dx, b[1] + dy, b[3] + dx, b[4] + dy), 'W-MEBLE', linetype='KRESKOWA', lineweight=13)
    if zabudowa:
        for k in ('WIT', 'KOM'):
            b = E[k]
            g = box(b[0] + dx, b[1] + dy, b[3] + dx, b[4] + dy)
            r.wypelnij(g, (232, 228, 220))
            r.wielokat(g, 'W-ZABUDOWA', lineweight=25)


# ====================================================================== IE-1.04 — plan
def opisy_podkladu(r, sc, komunikacja=(14640, -8212), drzwi=(14700, -7560)):
    """Opisy stolarki i sąsiednich pomieszczeń poza wiązkami i rurami."""
    r.tekst('O4 RU 110/230 — zawiasy zach.', (15150, -3120), 1.8, sc, 'MC', 'A-STOLARKA', tlo=True)
    r.tekst('O3 RU 90/230 — zawiasy płd.', (18300, -5219), 1.8, sc, 'MC', 'A-STOLARKA', rot=90, tlo=True)
    r.tekst('D-1.04', drzwi, 1.8, sc, 'MC', 'A-STOLARKA', tlo=True)
    r.tekst('1.02 KOMUNIKACJA', komunikacja, 1.8, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
    r.tekst('1.05 ŁAZIENKA', (16800, -7950), 1.8, sc, 'MC', 'A-POMIESZCZENIE', tlo=True)
    r.tekst('1.03 PRALNIA', (13400, -6100), 1.8, sc, 'MC', 'A-POMIESZCZENIE', rot=90, tlo=True)


def wiazki(r, sc):
    for k, (rodz, pts, opis) in I.WIAZKI.items():
        w, kol = ('E-TRASA', 1) if rodz == 'E' else ('T-LAN', 150)
        e = r.lam(pts, w, linetype='KRESKOWA', lineweight=50)
        e.dxf.color = kol
    YE, YSG = I.YE, I.YSG
    tag = {'E0': (13300, YE), 'E1': (14050, -5100), 'E2': (16250, -7150), 'E3': (14900, YE), 'S0': (13700, YSG), 'S1': (14200, -6000), 'S2': (16350, -7000), 'S3': (14420, YSG)}
    for k, p in tag.items():
        r.wypelnij(okrag(p, 62, 20), (255, 255, 255))
        r.m.add_circle(p, 62, dxfattribs={'layer': 'X-OPISY', 'color': 1 if k[0] == 'E' else 150, 'lineweight': 25})
        r.tekst(k, p, 1.8, sc, 'MC', 'X-OPISY', gr=True, kolor=1 if k[0] == 'E' else 150, rejestruj=False)
    for k in I.KABLE:                                           # odejścia od wiązki do punktu
        pid, pts = k[3], k[5]
        if pid in ('K-3D', 'M3', 'GN8b', 'KL3', 'TS04', 'TH08', 'GN53', 'LN01') or len(pts) < 2:
            continue
        rodz = 'E' if k[1].startswith('YDY') else 'S'
        a, b = pts[-2], pts[-1]
        g = LineString([a, b])
        for w in I.WIAZKI.values():
            if w[0] == rodz:
                g = g.difference(LineString(w[1]).buffer(2))
        for q in ([g] if g.geom_type == 'LineString' else list(g.geoms)):
            if q.length > 30:
                e = r.lam(list(q.coords), 'E-TRASA' if rodz == 'E' else 'T-LAN', linetype='KRESKOWA', lineweight=18)
                e.dxf.color = 1 if rodz == 'E' else 150


TULEJE = [  # nr, x, y, średnica, kable — zejścia przez płytę; lico ściany + 30
    ('O1', *D.NAWIEW, 'Ø150', 'nawiewnik N-1.04 (zawór Ø125)'),
    ('T1', D.XC, D.YC, 'Ø32', 'C023 → oprawa G1'),
    ('T2', D.CZ[0], D.CZ[1], 'Ø32', 'C386 → CZ11'),
    ('T3', D.DET[0], D.DET[1], 'Ø32', 'C476 → DET09'),
    ('T4', D.OSW - 60, D.YS + 30, 'Ø40', 'C373, C371, C387 → RM3'),
    ('T5', D.OSW + 60, D.YS + 30, 'Ø40', 'C025, C475, C426 → RM1, RM2'),
    ('T6', D.XE - 30, D.KLY + 60, 'Ø40', 'C028, C239 → KL4, KT04'),
    ('T7', D.XE - 30, D.KLY - 60, 'Ø40', 'C027, C472 → GN8, GN8a'),
    ('T8', D.XE - 30, -4700, 'Ø32', 'C029 → N1 (nad O3)'),
    ('T9', 17425, D.YN - 30, 'Ø32', 'C026 → GN7'),
    ('T10', 17180, D.YN - 30, 'Ø40', 'C203, C204 → LAN01'),
    ('T11', 14540, D.YN - 30, 'Ø40', 'C030, C238 → N2, KT03'),
    ('T12', D.XW + 30, (D.WY0 + D.WY1) / 2, 'Ø32', 'C452 → G5 (witryna)'),
    ('T13', D.XW + 30, D.M3[1] - 150, 'Ø32', 'C470 → G6 (M3)'),
    ('T14', D.XW + 30, D.TVY + 300, 'Ø40', 'C381, C382 → LAN08'),
    ('T15', D.XW + 30, -5850, 'Ø50', 'C371, C474, C471 → GN51, GN3D, LN01b'),
]


TUL_OP = {'O1': (-210, 190), 'T1': (-120, 110), 'T2': (-120, 110), 'T3': (-130, 110), 'T4': (-330, 130), 'T5': (330, 70), 'T6': (-420, 60), 'T7': (-420, -60), 'T8': (-230, -90), 'T9': (60, -150), 'T10': (-60, -150),
          'T11': (-130, -150), 'T12': (330, 0), 'T13': (330, 110), 'T14': (330, 0), 'T15': (330, -110)}       # przesunięcie numeru względem tulei


def tuleje_rzut(r, sc):
    for nr, x, y, sr, _ in TULEJE:
        ox, oy = TUL_OP[nr]
        r.linia((x, y), (x + ox, y + oy), 'K-KOLIZJA', lineweight=9, color=6)
        r.tekst(nr, (x + ox, y + oy), 1.8, sc, 'MC', 'K-KOLIZJA', kolor=6, tlo=True, rejestruj=False)
        rr = 75 if nr == 'O1' else 28
        r.m.add_circle((x, y), rr, dxfattribs={'layer': 'K-KOLIZJA', 'lineweight': 35, 'color': 6})
        s = rr * .7
        r.linia((x - s, y - s), (x + s, y + s), 'K-KOLIZJA', lineweight=13, color=6)


def arkusz_ie():
    sc = 20
    r = Rys('A1', 'IE-1.04', '1.04 Gabinet — instalacja elektryczna i Smart Home: punkty, trasy, obwody',
            'Skala 1:20 • osie ramek od lic ścian [mm], h od ±0,00 • przewody na płycie stropu w styropianie podłogi poddasza, zejścia pionowe • schemat: IE-1.04_02',
            'Instalacje elektryczne i Smart Home', '1:20', m, stadium=STADIUM)
    r.rzutnia(22, 214, 330, 352, (15720, -5450), sc)
    r.polnoc(340, 556, 5.5)
    r.podzialka(30, 220, sc, 2)
    podklad(r, sc, opisy=False)
    opisy_podkladu(r, sc)
    meble_kontur(r)
    wiazki(r, sc)
    CG.nakladka_rzut(r, sc, maxr=40)
    tuleje_rzut(r, sc)
    W = r.wymiary
    osie = lambda s: [q[2] for q in D.RAMKI if q[1] == s]
    luz = [p for p in punkty() if p['h'] < 2750 and not D.ramka_punktu(p['id']) and not p['id'].startswith('KT')]
    W([D.XW] + osie('N') + [p['x'] for p in luz if abs(p['y'] - D.YN) < 5] + [D.XE], -2950, sc, 'x', j='mm')
    W([D.XW, D.DRZWI[1]] + osie('S') + [D.XE], -8380, sc, 'x', j='mm', strona=-1)
    W([D.YS] + osie('W') + [p['y'] for p in luz if abs(p['x'] - D.XW) < 5] + [D.YN], 13050, sc, 'y', j='mm')
    W([D.YS] + osie('E') + [p['y'] for p in luz if abs(p['x'] - D.XE) < 5] + [D.YN], 18450, sc, 'y', j='mm')
    W([D.XW, D.DET[0], D.NAWIEW[0], D.XC, D.CZ[0], D.XE], -2700, sc, 'x', j='mm')
    W([D.YS, D.DET[1], D.CZ[1], D.YC, D.NAWIEW[1], D.YN], 18800, sc, 'y', j='mm')
    r.tekst('łańcuchy zewnętrzne: punkty w stropie', (15770, -2560), 1.8, sc, 'MC', 'X-OPISY', tlo=True)
    # ---------------- legenda linii (papier)
    y = 204
    r.pt('LINIE I ZNAKI (symbole punktów — legenda na F-1.04_01)', 24, y, 2.5, gr=True)
    for i, (kol, lw, t) in enumerate(((1, 50, 'wiązka energii E0–E3 (230 V, 24 V LED): peszle na płycie stropu'), (150, 50, 'wiązka sygnału S0–S3 (SELV 24 V, Cat.6, SATEL)'),
                                      (1, 18, 'odejście kabla od wiązki do punktu'), (6, 35, 'tuleja T… lub otwór O1 w płycie stropu — wykonać przed betonowaniem'))):
        yy = y - 6 - i * 4.6
        if i < 3:
            r.p.add_line((26, yy), (46, yy), dxfattribs={'layer': 'X-OPISY', 'lineweight': lw, 'color': kol, 'linetype': 'KRESKOWA'})
        else:
            r.p.add_circle((36, yy), 1.4, dxfattribs={'layer': 'X-OPISY', 'lineweight': lw, 'color': kol})
        r.pt(t, 50, yy - .8, 2.0)
    wz = []
    for k, (rodz, pts, opis) in I.WIAZKI.items():
        kb = [q[0] for q in I.KABLE if k in _wiazki_kabla(q)]
        wz.append([k, opis, ', '.join(kb)])
    y = r.tabela(24, 176, [('Wiązka', 13), ('Przebieg', 88), ('Kable', 227)], wz, h=2.0, pad=.5, tytul='WIĄZKI PRZEWODÓW')
    y = r.tabela(24, y - 5, [('Nr', 9), ('x / y [m]', 25), ('Średnica', 14), ('Kable, punkt', 112)], [[t[0], XY(t[1:3]), t[3], t[4]] for t in TULEJE[:8]], h=2.0, pad=.5,
                 tytul='TULEJE I OTWORY W STROPIE — PRZED BETONOWANIEM')
    y0 = y
    r.tabela(192, 176 - (176 - y0) + (len(TULEJE[:8]) + 1) * 0 + _wys(TULEJE[:8]), [('Nr', 9), ('x / y [m]', 25), ('Średnica', 14), ('Kable, punkt', 112)], [[t[0], XY(t[1:3]), t[3], t[4]] for t in TULEJE[8:]], h=2.0, pad=.5)
    # ---------------- kable i obwody
    rows = []
    for k in I.KABLE:
        d = I.dlugosc(k)
        rows.append([k[0], k[1], k[2], k[3], k[6], L2(d), str(math.ceil(d * 1.1)), k[7]])
    y = r.tabela(358, 566, [('Kabel', 14), ('Typ', 42), ('Od', 52), ('Do', 18), ('Obwód', 26), ('L [m]', 13), ('Zamówić', 16), ('Uwagi', 92)], rows, h=2.0, pad=.5,
                 tytul='KABLE 1.04 (długości z tras + 1,0 m w szafie + 0,3 m w puszce; „Zamówić” + 10 %)')
    r.pakapit('Usunięte względem rev2: ' + '; '.join(f'{a} — {b}' for a, b in I.KABLE_USUNIETE) + '. Położenie RPral i CO02 z modelu domu (pralnia 1.03 w opracowaniu) — po jej zatwierdzeniu wygenerować arkusz ponownie, długości przeliczą się same.', 358, y - 4, 273, 2.0)
    ob = []
    for o in I.oblicz_obwody():
        ob.append([o['id'], o['szyna'], o['zab'], o['rcd'], o['odb'], L2(o['P'], 2), L2(o['Ib'], 1), f"{o['In']} / {L2(o['Iz'], 1)}", f"{L2(o['L'])} ({o['kabel']})", f"{L2(o['dU'], 2)} / {o['lim']}",
                   '—' if o['Zs'] is None else f"{L2(o['Zs'], 2)} / {L2(o['Zd'], 2)}", 'OK' if o['ok'] else 'NIE'])
    y = r.tabela(358, y - 16, [('Obwód', 17), ('Szyna', 14), ('Zabezp.', 18), ('Ochrona różnicowa', 40), ('Odbiory w 1.04', 74), ('P [kW]', 13), ('Ib [A]', 12), ('In / Iz [A]', 17), ('L max [m]', 22), ('ΔU / gran. [%]', 21),
                               ('Zs / dop. [Ω]', 20), ('Wynik', 12)], ob, h=2.0, pad=.5, tytul='OBWODY — OBLICZENIA (B2, ρ 0,0225, pętla do RPral 0,5 Ω — założenie, potwierdzić pomiarem)')
    yk = y
    pu = [[q[0], {'S': 'płd.', 'N': 'płn.', 'E': 'wsch.', 'W': 'zach.'}[q[1]], L2(q[3] / 1000, 2), f'{len(q[4])} × Ø60', ' | '.join(dict.fromkeys(q[4])), PUSZKI.get(q[0], '—')] for q in D.RAMKI]
    r.tabela(642, 566, [('Ramka', 12), ('Ściana', 13), ('h [m]', 11), ('Puszki', 15), ('Moduły (od lewej)', 34), ('Wymagania', 99)], pu, h=2.0, pad=.5, tytul='PUSZKI I RAMKI — Simon 55 Line, wszystkie poziome')
    uw = [
        '1. Przewody: peszle Ø20 (Cat.6, SATEL, 3×1,5) i Ø25 (3×2,5, 4×1,5) na płycie stropu, w styropianie 14 cm podłogi poddasza, ułożyć i sfotografować przed wylewką. '
        'Energia i sygnał osobno, równolegle ≥ 50 mm, przecięcia pod kątem prostym (PN-EN 50174-2). Kanały N-1.04 omijać z wierzchu: 51 + 25 mm mieści się w 14 cm.',
        '2. Zejścia tylko pionowe. Ściana zach. SW11 (nośna) bez bruzd: przewody w przestrzeni 50 mm za zabudową TV i za witryną. Pozostałe ściany: YDYp płasko w tynku 15 mm, '
        'Cat.6 i SATEL w peszlu Ø16 w bruździe pionowej do 30 mm — głębokość bruzd potwierdza konstruktor (PN-EN 1996-1-1). Bez bruzd poziomych.',
        '3. RM4 łączy klawisze 24 V z gniazdem 230 V: puszka podwójna z przegrodą separacyjną. RM3 ma dwa obwody (Q08 i Q01) — przegroda i opis „2 obwody” w puszce.',
        '4. GN7 ma 4 gniazda, ale używaj 2: listwa w koszu biurka i napęd biurka; 2 wolne. Listwa z wyłącznikiem, bez kaskady przedłużaczy. Komputer — UPS wg wyboru inwestora.',
        '5. GN3D (drukarka) ma osobny obwód Q17 i przekaźnik K-3D. Gniazda nie wolno zasilić z Q08. Oznaczyć „Drukarka 3D — odcięcie pożarowe”.',
        '6. LED: G5 (witryna) z zasilacza LZ1 w RPral i PWM2.CH8; G6 (halo TV) i LN01b (cokoły) z zasilaczy 24 V 30 W w komodzie M3 za rewizją — dostęp bez narzędzi stolarskich.',
        '7. Czujka dymu DET09: ≥ 1,0 m od nawiewu, ≥ 0,5 m od ścian i oprawy; położenie sprawdzić z kartą wybranego modelu. Linia pożarowa 24 h, Z42 — potwierdzić z konfiguracją centrali.',
        '8. Pomiary odbiorcze wg PN-HD 60364-6: ciągłość PE, rezystancja izolacji ≥ 1 MΩ (500 V), pętla zwarcia każdego gniazda, czas i prąd zadziałania RCD, kolejność L/N, próba K-3D. Cat.6: certyfikacja linii.',
        '9. Projektant i sprawdzający z uprawnieniami weryfikują dobór i podpisują dokumentację.',
    ]
    yy = 566 - 6 - 62
    r.pt('UWAGI WYKONAWCZE', 642, yy, 2.5, gr=True)
    yy -= 4
    for t in uw:
        yy = r.pakapit(t, 642, yy, 184, 2.0) - 1.6
    r.tabela(642, min(yy - 2, 330), [('Reguła', 13), ('Kontrola automatyczna', 112), ('Wartość', 42), ('Wynik', 17)],
             [[a, b, str(c).replace('.', ','), 'OK' if d else 'NIE'] for a, b, c, d in I.kontrole() if a in ('I-10', 'I-11', 'I-12', 'I-13', 'I-14')], h=2.0, pad=.5, tytul='KONTROLE (gab_instalacje.kontrole)')
    return r


def _wiazki_kabla(k):
    """Wiązki, którymi idzie kabel (zakres „E0–E2” → E0, E2)."""
    t = k[4].replace('–', ' ').replace('T03', '').split()
    return set(t)


def _wys(rows):
    return (len(rows) + 1) * 3.5


PUSZKI = {
    'RM1': 'głębokość 60; TS04 i TH08 za zaślepkami z otworami; bez przewiewu z rury — wylot peszla uszczelnić',
    'RM2': 'głębokość 60; jeden kabel C025 (8 żył) na oba moduły',
    'RM3': 'głębokość 60 z przegrodą; obwody Q08 i Q01, opis „2 obwody”',
    'RM4': 'głębokość 60 z przegrodą SELV / 230 V; KL4 od okna',
    'RM5': 'głębokość 60; GN8a sterowane (Q01) i GN8b stałe (Q08) — przegroda, opis „2 obwody”',
    'RM6': 'głębokość 60; 2 × keystone Cat.6',
    'RM7': 'głębokość 60, rząd poczwórny; oś 17,43, 10 mm poza strefą stóp',
    'RM8': 'w wycięciu zabudowy TV, wtyczki kątowe (prześwit do TV 35 mm przed panelem)',
    'RM9': 'w wycięciu zabudowy TV, w linii z RM8',
    'RM10': 'we wnęce M1 między drukarką a przegrodą; sterowane przez K-3D',
}


# ====================================================================== IE-1.04_02 — schemat (układ papieru)
def arkusz_schemat():
    r = Rys('A2', 'IE-1.04_02', '1.04 Gabinet — schemat ideowy zasilania i Smart Home',
            'Zaciski modułów rozdzielnicy RPral • przydział 1.04 • kolory żył Cat.6 wg T568B: para 1 niebieska, 2 pomarańczowa, 3 zielona, 4 brązowa',
            'Instalacje elektryczne i Smart Home', '—', m, stadium=STADIUM)
    p = r.p
    L = lambda a, b, w='X-SCHEMAT', lw=25, **k: p.add_line(a, b, dxfattribs={'layer': w, 'lineweight': lw, **k})

    def B(x0, y0, x1, y1, w='X-SCHEMAT', lw=25, **k):
        p.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={'layer': w, 'lineweight': lw, **k})

    def blok(x, y, w, t, t2='', h=7.0, war='X-SCHEMAT'):
        B(x, y - h / 2, x + w, y + h / 2, war)
        if t2:
            r.pt(t, x + w / 2, y + .5, 2.0, 'C', gr=True)
            r.pt(t2, x + w / 2, y - 2.6, 1.8, 'C')
        else:
            r.pt(t, x + w / 2, y - .9, 2.0, 'C', gr=True)

    def wyl(x, y, t, rcd):                                                   # wyłącznik nadprądowy: styk + opis
        L((x, y), (x + 5, y))
        L((x + 5, y), (x + 11, y + 3))
        B(x + 6.6, y + 1.0, x + 8.2, y + 2.2, lw=18)
        L((x + 11, y), (x + 15, y))
        r.pt(t, x + 1, y + 4.2, 2.0, gr=True)
        r.pt(rcd, x + 1, y - 4.2, 1.8)
    # ------------------------------------------------ zasilanie
    x0 = 24
    r.pt('1. ZASILANIE I WYJŚCIA (230 V, 24 V LED)', x0, 378, 2.5, gr=True)
    xb, xm, xd, xk, xo = 70, 100, 138, 176, 204
    for x, t in ((x0, 'Obwód RPral'), (xm, 'Moduł / zacisk'), (xd, 'Urządzenie'), (xk, 'Kabel'), (xo, 'Odbiornik')):
        r.pt(t, x, 371.5, 1.8)
    L((x0, 370), (296, 370), lw=13)
    G = [
        ('Q01', 'B10', 'RCD P1', [('IO1.DO06 → SW1', ('DIM2.O1', 'Shelly Pro Dimmer 2PM'), 'C023', 'G1 oprawa centralna, ściemniana'),
                                  ('IO1.DO07', None, 'C387', 'LN01 oprawa nocna przy drzwiach'),
                                  ('', ('24 V 30 W', 'zasilacz w M3'), 'C471', 'LN01b LED nocny w cokołach'),
                                  ('IO1.DO09', None, 'C472', 'GN8a gniazdo lampki'),
                                  ('IO1.DO11', ('24 V 30 W', 'zasilacz w M3'), 'C470', 'G6 LED halo zabudowy TV')]),
        ('Q02', 'B6', 'RCD P2', [('PWM2.CH8', ('LZ1 24 V 60 W', 'zasilacz w RPral'), 'C452', 'G5 LED witryny 4000 K, 35 W')]),
        ('Q08', 'B16', 'RCD P2', [('—', None, 'C026', 'GN7 biurko 4 × 2P+Z'), ('—', None, 'C027, C473', 'GN8 z USB-C → GN8b'), ('—', None, 'C373, C371', 'GN53 przy wejściu → GN51 za TV (3 × 2P+Z)')]),
        ('Q09', 'B10', 'RCD P3', [('IO3.DO01 + DO02', ('ZAŁ + KIER', 'układ w p. 4'), 'C029', 'N1 żaluzja fasadowa O3 (wsch.)'), ('IO3.DO03 + DO04', ('ZAŁ + KIER', 'układ w p. 4'), 'C030', 'N2 żaluzja fasadowa O4 (płn.)')]),
        ('Q17', 'RCBO B10', '30 mA typ A, NOWY', [('IO1.DO10 → cewka', ('K-3D', 'przekaźnik 20 A, 24 V DC'), 'C474', 'GN3D drukarka 3D')]),
    ]
    y = 362
    for q, zab, rcd, od in G:
        ys = [y - i * 9.2 for i in range(len(od))]
        wyl(x0, ys[0], f'RPral-{q}  {zab}', rcd)
        L((x0 + 15, ys[0]), (xb, ys[0]))
        if len(ys) > 1:
            L((xb, ys[0]), (xb, min(v for v, o_ in zip(ys, od) if o_[0])))
        for i, (yy, (zac, urz, kab, odb)) in enumerate(zip(ys, od)):
            if zac:
                L((xb, yy), (xm, yy))
            else:                                                            # drugi odbiornik na tym samym wyjściu modułu
                L((xm + 34.5, ys[i - 1]), (xm + 34.5, yy))
                p.add_circle((xm + 34.5, ys[i - 1]), .7, dxfattribs={'layer': 'X-SCHEMAT'})
            if zac and zac != '—':
                blok(xm, yy, 32, zac, h=6)
                L((xm + 32, yy), (xd, yy))
            else:
                L((xm if zac else xm + 34.5, yy), (xd, yy))
            if urz:
                blok(xd, yy, 34, *urz, h=8)
                L((xd + 34, yy), (xo, yy), 'E-TRASA', 35, color=1)
            else:
                L((xd, yy), (xo, yy), 'E-TRASA', 35, color=1)
            r.pt(kab, xk - (0 if urz else 18), yy + 1.2, 1.8, kolor=1)
            p.add_circle((xo + 1.6, yy), 1.6, dxfattribs={'layer': 'E-GNIAZDO', 'lineweight': 30})
            r.pt(odb, xo + 5, yy - .9, 2.0)
        y = ys[-1] - 13.5
    # ------------------------------------------------ wejścia
    xw = 306
    ye = r.tabela(xw, 380, [('Źródło', 30), ('Kabel', 22), ('Żyła', 42), ('Zacisk', 26), ('Działanie lokalne (L1, bez HA i sieci)', 156)],
                  [[w[2], w[3], w[4], f'{w[0]}.{w[1]}' if w[0] not in ('SATEL', 'LS02', 'GW-RPral') else f'{w[0]} {w[1]}', w[5]] for w in I.WEJSCIA], h=2.0, pad=.8, tytul='2. WEJŚCIA — KLAWISZE I CZUJNIKI (24 V SELV)')
    r.pakapit('Wspólne dla klawiszy: para 1 biała = +24 V PS24-RPral, para 1 kolor = GND (podświetlenie). Klawisze monostabilne NO, zwierają +24 V na wejście. Scena na dwóch modułach = ta sama żyła '
              'na dwóch wejściach (mostek w RPral, wspólny PS24), dlatego „Wieczór” i „Dobranoc” działają bez sieci. RS-485: A/B do czujnika parą 2, z powrotem parą 3 — magistrala bez odgałęzień, 120 Ω tylko na końcach.',
              xw, ye - 3, 276, 2.0)
    # ------------------------------------------------ kabel klawiszy przy wejściu
    yk = 262
    r.pt('KABEL C025 — KLAWISZE PRZY WEJŚCIU (RM2), ŻYŁA PO ŻYLE', xw, yk + 5, 2.5, gr=True)
    ZY = [('biało-niebieska', 5, '+24 V PS24', 'wspólna'), ('niebieska', 5, 'GND PS24', 'podświetlenie'), ('biało-pomarańczowa', 30, 'IO1.DI04', 'KL3.k1  słońce — G1'), ('pomarańczowa', 30, 'IO1.DI10 + PWM2.IN6', 'KL3.k2  księżyc — Wieczór'),
          ('biało-zielona', 3, 'IO3.DI01', 'KL3-ROL.k1  ▲ okno wsch.'), ('zielona', 3, 'IO3.DI02', 'KL3-ROL.k3  ▼ okno wsch.'), ('biało-brązowa', 34, 'IO3.DI03', 'KL3-ROL.k2  ▲ okno płn.'), ('brązowa', 34, 'IO3.DI04', 'KL3-ROL.k4  ▼ okno płn.')]
    h_ = 6.6
    B(xw, yk - len(ZY) * h_ - 1, xw + 62, yk + 1, 'E-STEROWANIE', 30)
    B(xw + 182, yk - len(ZY) * h_ - 1, xw + 232, yk + 1, 'X-SCHEMAT', 30)
    for i, (zy, c_, zac, kl_) in enumerate(ZY):
        yy = yk - (i + .5) * h_ - .5
        r.pt(kl_.replace('▲', 'góra —').replace('▼', 'dół —'), xw + 2, yy - .9, 2.0)
        L((xw + 62, yy), (xw + 182, yy), 'E-STEROWANIE', 50, color=c_, **({'linetype': 'KRESKOWA'} if zy.startswith('biało') else {}))
        r.pt(zy, xw + 122, yy + 1.0, 1.8, 'C')
        r.pt(zac, xw + 184, yy - .9, 2.0, gr=True)
    r.pakapit('Linia przerywana — żyła biało-kolorowa. KL4 (C028): te same kolory par 1 i 2; pary 3 i 4 wolne — klawisz można wymienić na poczwórny (żaluzje przy łóżku) bez nowego kabla.', xw, yk - len(ZY) * h_ - 4, 232, 2.0)
    # ------------------------------------------------ L0 drukarka
    y3 = 196
    r.pt('3. ODCIĘCIE DRUKARKI 3D — POZIOM L0 (bez boneIO, HA i sieci)', x0, y3 + 14, 2.5, gr=True)
    for x, w, a, b in ((24, 30, 'DET09', 'czujka dymu'), (64, 34, 'SATEL Z42', 'linia pożarowa 24 h'), (108, 36, 'INT-ORS OUT7', 'styk NC'), (154, 34, 'cewka K-3D', '24 V DC'), (198, 30, 'styk K-3D', 'w obwodzie Q17'), (238, 30, 'GN3D', 'drukarka')):
        blok(x, y3, w, a, b, h=9)
    for a, b, t in ((54, 64, 'C476'), (98, 108, ''), (144, 154, 'C477'), (188, 198, ''), (228, 238, 'C474')):
        L((a, y3), (b, y3), lw=35)
        L((b - 2, y3 + 1), (b, y3), lw=25)
        L((b - 2, y3 - 1), (b, y3), lw=25)
        if t:
            r.pt(t, (a + b) / 2, y3 + 5.6, 1.8, 'C', kolor=1)
    r.pt('+24 V PS24', 112, y3 - 14.5, 1.8)
    blok(132, y3 - 13.5, 26, 'IO1.DO10', h=6)
    L((128, y3 - 13.5), (132, y3 - 13.5))
    L((158, y3 - 13.5), (171, y3 - 13.5))
    L((171, y3 - 13.5), (171, y3 - 4.5))
    r.tabela(x0, y3 - 22, [('Stan', 52), ('Skutek', 192)], [
        ['praca', 'DO10 zwarty i OUT7 zwarty → K-3D załączony, drukarka ma zasilanie'],
        ['dym (DET09)', 'SATEL otwiera OUT7 → K-3D odpada → drukarka bez napięcia, syrena i powiadomienie; działa bez boneIO i HA'],
        ['po skasowaniu alarmu', 'styk pomocniczy K-3D (IO1.DI13) skasował zezwolenie DO10 — drukarka nie wystartuje sama, trzeba ją załączyć'],
        ['brak 24 V lub przerwany kabel C477', 'K-3D odpada — stan bezpieczny'],
    ], h=2.0, pad=.6)
    # ------------------------------------------------ żaluzja
    y4 = 112
    r.pt('4. NAPĘD ŻALUZJI (N1, tak samo N2)', x0, y4 + 14, 2.5, gr=True)
    r.pt('L z Q09', x0, y4 + .8, 1.8)
    L((x0 + 14, y4), (x0 + 24, y4))
    L((x0 + 24, y4), (x0 + 31, y4 + 3.4))
    L((x0 + 32, y4), (x0 + 52, y4))
    r.pt('DO01 ZAŁ', x0 + 21, y4 + 5, 1.8, gr=True)
    L((x0 + 52, y4), (x0 + 60, y4 + 3.2))
    L((x0 + 61, y4 + 4), (x0 + 84, y4 + 4))
    L((x0 + 61, y4 - 4), (x0 + 84, y4 - 4))
    p.add_circle((x0 + 52, y4), .8, dxfattribs={'layer': 'X-SCHEMAT'})
    r.pt('DO02 KIER', x0 + 48, y4 + 8, 1.8, gr=True)
    r.pt('L↑ góra', x0 + 63, y4 + 5, 1.8)
    r.pt('L↓ dół', x0 + 62, y4 - 3, 1.8)
    blok(x0 + 84, y4, 26, 'N1', '230 V, 4 żyły', h=14)
    L((x0 + 84, y4 - 5.8), (x0 + 72, y4 - 5.8))
    r.pt('N, PE', x0 + 62, y4 - 7, 1.8)
    r.pakapit('Oba kierunki naraz są niemożliwe: kierunek wybiera styk przełączny. Zmiana kierunku: DO01 wył. → 0,3 s → DO02 → 0,3 s → DO01 zał. Przytrzymanie klawisza: impulsy 150 ms co 0,9 s obracają lamele. '
              'Wiatr (IO3.DI09) podnosi żaluzje i blokuje zjazd na 15 min. Czas przejazdu 60 s — zmierzyć przy uruchomieniu.', x0 + 118, y4 + 9, 126, 2.0)
    # ------------------------------------------------ próby
    r.tabela(x0, 92, [('Próba przy uruchomieniu', 122), ('Wynik poprawny', 122)], [
        ['odłączyć LAN i HA; nacisnąć każdy klawisz krótko i z przytrzymaniem', 'działa wszystko poza poziomem G1 w scenach i gaszeniem G1 przez „wyłącz wszystko”'],
        ['KL3-ROL: każda kolumna osobno', 'rusza tylko właściwe okno (lewa — wsch. O3, prawa — płn. O4)'],
        ['próbny dym na DET09 przy pracującej drukarce', 'GN3D bez napięcia ≤ 2 s, po skasowaniu alarmu nadal wyłączone'],
        ['zwarcie wejścia WIATR', 'obie żaluzje w górę, klawisz „w dół” nie działa'],
        ['ruch pod CZ11 w nocy / w dzień', 'LN01 i cokoły na 2 min / brak reakcji'],
        ['zanik i powrót zasilania', 'światła wyłączone, żaluzje nie ruszają same'],
    ], h=2.0, pad=.5, tytul='5. PRÓBY ODBIOROWE SMART HOME')
    bil = [['IO1 wejścia', 'DI10, DI11, DI12, DI13', '13 / 32', '59 %'], ['IO1 wyjścia', 'DO08 zwolnione; DO09, DO10, DO11', '10 / 32', '69 %'], ['IO3 wejścia', 'DI03, DI04, DI10', '11 / 32', '66 %'],
           ['PWM2 kanały', 'CH8 za G3 (CH5)', '7 / 8', '12 % *'], ['DIM2', 'O1', '1 / 2', '50 %'], ['szyna DIN', 'Q17 2 M + K-3D 1 M w rzędzie 2; DIM2 ujęty w projekcie 1.03', '122 / 182 M', '33 %']]
    yb = r.tabela(xw, 150, [('Moduł RPral', 34), ('Zmiana 1.04', 84), ('Po zmianie', 28), ('Rezerwa', 26)], bil, h=2.0, pad=.5, tytul='6. BILANS MODUŁÓW')
    r.pakapit('* PWM2 wg bazy punktów (K2 CH1–2, SM4 CH3–4, SM7 CH6–7) ma rezerwę poniżej wymaganych 30 %. Wg elektryka_sh.yaml K2 jest na PWM1.CH5, ale tam 1.05 i 1.08 używają tych samych CH3–CH4. '
              'To rozbieżność całego domu, do rozstrzygnięcia przed prefabrykacją RPral (P-181).', xw, yb - 3, 172, 2.0)
    return r


# ====================================================================== IS-1.04
DET1 = (500000, 0)


def petle_rzut(r, sc, pokoj=True, dojscia=False, lw=35):
    for p in I.petle():
        if pokoj:
            r.lam(p['zas'], 'S-CO-ZAS', lineweight=lw)
            r.lam(p['pow'], 'S-CO-POW', lineweight=lw)
            z = p['zawrot']
            r.lam(z[:7], 'S-CO-ZAS', lineweight=lw)
            r.lam(z[6:], 'S-CO-POW', lineweight=lw)
        if dojscia:
            r.lam(p['doj_zas'], 'S-CO-ZAS', lineweight=lw)
            r.lam(p['doj_pow'], 'S-CO-POW', lineweight=lw)


def plan_szeroki(r, sc, reg, dx, dy):
    """Podkład z otoczeniem (1.02, 1.03, 1.04, 1.05): ściany z modelu domu, bez mebli."""
    from shapely.affinity import translate
    for k, kl, w, b in OG.sciany_parteru():
        g = b.intersection(reg)
        if g.is_empty:
            continue
        g = translate(g.difference(unary_union(CG.OTWORY)), dx, dy)
        r.wypelnij(g, (236, 234, 230))
        if w == 'ociep':
            r.kreskuj(g, 'EPS', sc)
        r.wielokat(g, 'A-SCIANA-PRZEKROJ', lineweight=35 if w == 'rdzen' else 18)


def detal_posadzka(r, o):
    """Przekrój posadzki na gruncie przy ścianie zewn. 1:5 — pas 640 mm."""
    s, J = 5, I.JASTR
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    z = 0
    warstwy = []
    for t, gr, rgb, mat in (('panel dąb AC5 10 mm (R ≤ 0,07)', J['panel'], (222, 196, 156), None), ('podkład pod ogrzewanie 3 mm (R ≤ 0,03)', J['podklad'], (200, 214, 200), None),
                            (f'jastrych cementowy {J["jastrych"]} mm, min. 45 mm nad rurą', J['jastrych'], (232, 230, 226), 'ZELBET'), ('EPS 100-037 200 mm + folia PE', J['eps'], (246, 246, 250), 'EPS'),
                            ('chudy beton 100 mm + folia PE', J['chudy'], (222, 220, 216), 'ZELBET')):
        g = B(12, z - gr, 640, z)
        r.wypelnij(g, rgb)
        if mat:
            r.kreskuj(g, mat, s)
        r.wielokat(g, 'A-KONTUR', lineweight=25)
        warstwy.append((t, z - gr / 2, gr))
        z -= gr
    r.wypelnij(B(-70, -390, 0, 120), (236, 234, 230))                           # ściana + tynk
    r.kreskuj(B(-70, -390, -15, 120), 'MUR', s)
    r.wielokat(B(-70, -390, 0, 120), 'A-SCIANA-PRZEKROJ', lineweight=50)
    r.wypelnij(B(4, -90, 12, 4), (120, 170, 210))                               # taśma brzegowa 8
    r.wielokat(B(4, -90, 12, 4), 'S-CO-DYL', lineweight=18)
    zr = -(J['panel'] + J['podklad'] + J['jastrych']) + 5 + J['rura'] / 2
    for i, x in enumerate((100, 200, 300, 400, 500, 600)):
        for rr, lw in ((8, 35), (6, 13)):
            r.m.add_circle(P(x, zr), rr, dxfattribs={'layer': 'S-CO-ZAS' if i % 2 == 0 else 'S-CO-POW', 'lineweight': lw})
    r.wypelnij(B(0, 0, 14, 70), (190, 160, 120))                                # listwa
    r.wielokat(B(0, 0, 14, 70), 'W-ZABUDOWA', lineweight=18)
    for (t, zz, gr), zq in zip(warstwy, (70, 35, -5, -180, -320)):
        r.odnosnik(P(625, zz), P(700, zq), t, s)
    r.odnosnik(P(600, zr), P(700, -75), 'PE-Xa 16×2 z EVOH co 100: zasilanie / powrót', s)
    r.odnosnik(P(8, 2), P(60, 105), 'taśma brzegowa 8 × 150', s)
    r.wymiary([o[0] + x for x in (0, 100, 200)], o[1] - 420, s, 'x', odn=o[1] - 392, j='mm', strona=-1)
    r.wymiary([o[1] + v for v in (0, -13, -13 - J['jastrych'], -13 - J['jastrych'] - J['eps'], -13 - J['jastrych'] - J['eps'] - J['chudy'])], o[0] - 110, s, 'y', odn=o[0] - 72, j='mm')


def detal_nawiew(r, o):
    """Nawiewnik N-1.04: płyta 200, styropian 140, kanały 51 × 132, skrzynka rozprężna, zawór Ø125. 1:10."""
    s = 10
    P = lambda x, z: (o[0] + x, o[1] + z)
    B = lambda x0, z0, x1, z1: box(*P(x0, z0), *P(x1, z1))
    for x0, x1 in ((-420, -75), (75, 420)):
        r.wypelnij(B(x0, 0, x1, 200), (230, 228, 224))
        r.kreskuj(B(x0, 0, x1, 200), 'ZELBET', s)
        r.wielokat(B(x0, 0, x1, 200), 'A-SCIANA-PRZEKROJ', lineweight=50)
    r.wypelnij(B(-420, 200, 420, 340), (246, 246, 250))
    r.kreskuj(B(-420, 200, 420, 340), 'EPS', s)
    r.wielokat(B(-420, 200, 420, 340), 'A-KONTUR', lineweight=18)
    r.wypelnij(B(-420, 340, 420, 410), (232, 230, 226))
    r.kreskuj(B(-420, 340, 420, 410), 'ZELBET', s)
    r.wielokat(B(-420, 340, 420, 410), 'A-KONTUR', lineweight=18)
    r.wypelnij(B(-110, 200, 110, 275), (214, 232, 244))                          # skrzynka
    r.wielokat(B(-110, 200, 110, 275), 'S-WENTYLACJA', lineweight=35)
    r.wypelnij(B(-62, -8, 62, 200), (226, 240, 248))
    r.wielokat(B(-62, -8, 62, 200), 'S-WENTYLACJA', lineweight=30)
    r.wypelnij(B(-420, 206, -110, 257), (214, 232, 244))
    r.wielokat(B(-420, 206, -110, 257), 'S-WENT-KANAL', lineweight=35)
    r.lam([P(-82, 0), P(-82, -10), P(82, -10), P(82, 0)], 'S-WENTYLACJA', lineweight=35)
    r.lam([P(-40, -10), P(-26, -30), P(26, -30), P(40, -10)], 'S-WENTYLACJA', lineweight=35)
    for a in (-1, 1):
        r.lam([P(60 * a, -22), P(230 * a, -42), P(205 * a, -30)], 'S-WENTYLACJA', lineweight=18)
        r.linia(P(230 * a, -42), P(212 * a, -56), 'S-WENTYLACJA', lineweight=18)
    for p_, q, t in (((-300, 232), (470, 400), '2 × kanał płaski 51 × 132 w styropianie, 30 m³/h każdy'), ((100, 262), (470, 330), 'skrzynka rozprężna niska h ≤ 75, 2 króćce'),
                     ((62, 120), (470, 220), 'rura Ø125 w otworze Ø150 w płycie 200; uszczelnić'), ((82, -6), (470, 60), 'zawór nawiewny Ø125 w licu sufitu, nastawa 60 m³/h'), ((300, 300), (470, 280), 'styropian 14 cm podłogi poddasza')):
        r.odnosnik(P(*p_), P(*q), t, s)
    r.tekst('+2,80', P(-400, -28), 1.8, s, 'ML', 'X-WYMIARY', tlo=True, rejestruj=False)
    r.wymiary([o[1] + v for v in (0, 200, 340, 410)], o[0] - 500, s, 'y', odn=o[0] - 422, j='mm')
    r.wymiary([o[0] - 75, o[0] + 75], o[1] - 110, s, 'x', odn=o[1], j='mm', strona=-1)


def arkusz_is():
    sc = 20
    M_, P = I.moc(), I.hydraulika()
    r = Rys('A1', 'IS-1.04', '1.04 Gabinet — ogrzewanie i chłodzenie podłogowe, wentylacja',
            'Skala 1:20 (trasy 1:50, przekroje 1:5 i 1:10) • rury PE-Xa 16×2 na całej posadzce, także pod meblami: co 100 mm, przy oknach do podłogi co 50 mm • bez wody i kanalizacji',
            'Instalacje sanitarne: ogrzewanie, chłodzenie, wentylacja', '1:20', m, stadium=STADIUM)
    r.rzutnia(22, 214, 330, 352, (15720, -5450), sc)
    r.polnoc(340, 556, 5.5)
    r.podzialka(30, 220, sc, 2)
    podklad(r, sc, opisy=False)
    opisy_podkladu(r, sc, (16000, -8150), (14760, -7440))
    meble_kontur(r)
    for p in P:                                                   # strefy zagęszczone przy oknach do podłogi
        g = box(*p['strefa'])
        r.wypelnij(g, (255, 236, 214))
        r.wielokat(g, 'K-STREFA', linetype='KRESKOWA', lineweight=18)
    petle_rzut(r, sc)
    T = lambda t, p, h=1.8, **k: r.tekst(t, p, h, sc, k.pop('al', 'MC'), k.pop('w', 'X-OPISY'), tlo=k.pop('tlo', True), rejestruj=False, **k)
    for p, q in zip(P, ((15100, -5560), (16760, -6130))):
        T(p['id'], (q[0], q[1] + 130), 2.2, gr=True)
        T(f"{L2(p['A'])} m², L = {L2(p['L'])} m", (q[0], q[1] + 40))
        T(f"{L2(p['G'])} l/h = {L2(p['l_min'], 2)} l/min", (q[0], q[1] - 40))
    T('witryna i komoda — rury także pod zabudową', (14215, -5100), rot=90)
    T('STREFA OKNA O4: 8 rur co 50', (15150, -4330), kolor=30, gr=True)
    T('STREFA OKNA O3: 8 rur co 50', (17085, -4900), kolor=30, gr=True, rot=90)
    # próg: dylatacja i osłony
    yd = (-7609 - 7369) / 2
    r.linia((14020, yd), (14940, yd), 'S-CO-DYL', lineweight=50)
    for x in I.DX:
        r.wielokat(box(x - 14, yd - 150, x + 14, yd + 150), 'S-CO-DYL', lineweight=18)
    r.odnosnik((14640, yd), (15050, -7700), 'dylatacja w progu D-1.04, rury w osłonie 300 mm', sc)
    r.odnosnik((I.DX[3], -7900), (15050, -7850), '4 rury do CO02 przez próg — nie przez SW11 (nośna)', sc)
    for x, t in zip(I.DX, ('Z3', 'P3', 'Z4', 'P4')):
        T(t, (x, -7980), kolor=1 if t[0] == 'Z' else 5)
    for q in I.petle():                                           # odcinki do progu
        for k, w in (('doj_zas', 'S-CO-ZAS'), ('doj_pow', 'S-CO-POW')):
            g = LineString(q[k]).intersection(box(13910, -8200, 18000, -7690))
            for c in ([g] if g.geom_type == 'LineString' else g.geoms):
                if c.length > 10:
                    r.lam(list(c.coords), w, lineweight=35)
    # nawiew, kanały nad stropem
    nx, ny = D.NAWIEW
    for d in (-70, 70):
        g = LineString([(13000, -5570 + d), (nx - 0 + (70 if d < 0 else -70), -5570 + d), (nx + (70 if d < 0 else -70), ny - 110)])
        r.linie(g.buffer(62, cap_style=2, join_style=2).exterior.intersection(box(13050, -8250, 18450, -2950)), 'S-WENT-KANAL', lineweight=18)
    r.m.add_circle((nx, ny), 110, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 35})
    r.m.add_circle((nx, ny), 62, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 25})
    T('N-1.04  60 m³/h, Ø125', (nx, ny - 190), kolor=142, gr=True)
    T('2 kanały 51 × 132 nad stropem', (13560, -5300), kolor=30)
    r.m.add_circle((15165.5, D.YS + 40), 32, dxfattribs={'layer': 'T-AUTOMATYKA', 'lineweight': 30})
    T('TS04, TH08 h 1,50', (15400, -7230), kolor=94)
    # D16 rezerwa klimatyzacji
    g = box(D.XE - 210, -7050, D.XE, -6250)
    r.wielokat(g, 'K-STREFA', linetype='KRESKOWA', lineweight=35)
    T('D16 rezerwa klimatyzacji h 2,45', (D.XE - 105, -6650), rot=90)
    W = r.wymiary
    W([D.XW, *I.DX[:3]], -6750, sc, 'x', j='mm')
    W([I.DW['x1'], I.DE['x0'], I.DE['x0'] + 100], -6850, sc, 'x', j='mm')
    W([D.XE - 410, D.XE - 60, D.XE], -5900, sc, 'x', j='mm')                 # strefa O3: 8 rur co 50
    W([D.YN, D.YN - 60, D.YN - 410], 14950, sc, 'y', j='mm')                 # strefa O4
    W([D.YN, D.YN - 100, D.YN - 200], 16750, sc, 'y', j='mm')
    W([D.YS, D.YS + 70, D.YS + 170, D.YS + 270], 15000, sc, 'y', j='mm')
    W([D.DRZWI[0], *I.DX, D.DRZWI[1]], -8330, sc, 'x', j='mm', strona=-1)
    W([D.XW, nx, D.XE], -2950, sc, 'x', j='mm')
    W([D.YS, ny, D.YN], 18450, sc, 'y', j='mm')
    # ---------------- plan tras 1:50
    dx = 100000
    reg = box(11350, -9650, 18200, -3250)
    r.rzutnia(358, 430, 140, 130, (dx + 14780, -6450), 50)
    plan_szeroki(r, 50, reg, dx, 0)
    from shapely.affinity import translate
    mv = lambda pts: [(a + dx, b) for a, b in pts]
    for q in I.petle():
        for k, w in (('zas', 'S-CO-ZAS'), ('pow', 'S-CO-POW'), ('zawrot', 'S-CO-POW'), ('doj_zas', 'S-CO-ZAS'), ('doj_pow', 'S-CO-POW')):
            r.lam(mv(q[k]), w, lineweight=30 if k.startswith('doj') else 18)
    r.wypelnij(box(dx + I.BOX_CO02[0], I.BOX_CO02[1], dx + I.BOX_CO02[3], I.BOX_CO02[4]), (250, 220, 200))
    r.wielokat(box(dx + I.BOX_CO02[0], I.BOX_CO02[1], dx + I.BOX_CO02[3], I.BOX_CO02[4]), 'S-CO-ZAS', lineweight=35)
    r.wielokat(box(dx + I.BOX_RPRAL[0], I.BOX_RPRAL[1], dx + I.BOX_RPRAL[3], I.BOX_RPRAL[4]), 'E-SILA', lineweight=35)
    for d in (-70, 70):
        ds = -d
        g = LineString([(I.WENT['trasa'][0][0] + d, -9500), (13030 + d, -5570 + ds), (nx + d, -5570 + ds), (nx + d, ny)])
        r.lam(mv(list(g.coords)), 'S-WENT-KANAL', lineweight=35)
    r.m.add_circle((nx + dx, ny), 110, dxfattribs={'layer': 'S-WENTYLACJA', 'lineweight': 35})
    for t, p_ in (('1.04', (16000, -5900)), ('1.03 pralnia', (12700, -5300)), ('1.02', (14900, -8900)), ('1.05', (16700, -8700)), ('CO02', (I.BOX_CO02[3] + 260, I.BOX_CO02[4] + 90)), ('RPral', (I.BOX_RPRAL[3] + 330, I.BOX_RPRAL[1] + 260))):
        r.tekst(t, (p_[0] + dx, p_[1]), 2.0, 50, 'MC', 'A-POMIESZCZENIE', gr=True, tlo=True, rejestruj=False)
    r.tekst('kanały 2 × 51×132 → W-01, centrala 2.07', (dx + 13250, -9420), 1.8, 50, 'ML', 'S-WENTYLACJA', tlo=True, rejestruj=False)
    r.pt('TRASY DO ROZDZIELACZA CO02 I KANAŁY NAWIEWU   1:50', 360, 563, 2.5, gr=True)
    # ---------------- detale
    o1, o2 = DET1, (DET1[0] + 5000, 0)
    detal_posadzka(r, o1)
    detal_nawiew(r, o2)
    r.rzutnia(24, 74, 222, 118, (o1[0] + 430, o1[1] - 165), 5)
    r.pt('PRZEKRÓJ POSADZKI NA GRUNCIE   1:5', 26, 195, 2.5, gr=True)
    r.rzutnia(256, 100, 190, 78, (o2[0] + 400, o2[1] + 150), 10)
    r.pt('NAWIEWNIK N-1.04 W STROPIE   1:10', 258, 181, 2.5, gr=True)
    # ---------------- tabele
    xt = 506
    rows = [[p['id'], p['nazwa'], L2(p['A'], 2), L2(p['L_pok']), L2(p['L_doj']), L2(p['L']), L2(p['Q'], 0), L2(p['G']), L2(p['l_min'], 2), L2(p['dp'], 2), L2(p['v'], 2)] for p in P]
    y = r.tabela(xt, 566, [('Pętla', 18), ('Obszar', 66), ('Pole [m²]', 20), ('L pokój', 19), ('L dojście', 21), ('L razem [m]', 25), ('Q [W]', 17), ('G [l/h]', 18), ('Nastawa [l/min]', 33), ('Δp [kPa]', 20), ('v [m/s]', 20)], rows, h=2.0, pad=.7,
                 tytul='PĘTLE CO02.03 i CO02.04 — PE-Xa 16×2, T = 100 mm, przy oknach do podłogi T = 50 mm (PN-EN 1264-2, metoda PW IS)')
    bil = [
        ['Strata ciepła pokoju przy −22 °C (OZC, PW IS)', f'{L2(I.PHI, 0)} W', '20 °C w pokoju'],
        ['Zasilanie / powrót, schłodzenie', f"{L2(I.TV_, 0)} / {L2(M_['tr'], 0)} °C, {L2(M_['sigma'])} K", 'krzywa grzewcza PC wg PW IS'],
        ['Moc podłogi bez mebli', f"{L2(M_['nominalna'], 0)} W", f"pole {L2(M_['q'])} W/m², {L2(M_['t_podl'])} °C; przy oknach {L2(M_['q_brz'])} W/m², {L2(M_['t_brz'])} °C na {L2(M_['A_brz'])} m² (≤ 29)"],
        ['Moc z meblami i dywanem 12 mm', f"{L2(M_['skuteczna'], 0)} W = {L2(M_['pokrycie'] * 100, 0)} %", f"dywan R {L2(I.R_DYWAN, 2)} na {L2(M_['A_dywan'])} m², kanapa −50 % na {L2(M_['A_kanapa'])} m², pod komodą i witryną 0 W na {L2(M_['A_zab'])} m² (założenia)"],
        ['Pełne pokrycie strat bez zysków', f"do {L2(M_['the_pelne'], 0)} °C na zewnątrz", f"przy −22 °C pusty pokój ok. {L2(M_['t_pusty'])} °C; człowiek i komputer (ok. 325 W) pokrywają brak"],
        ['Posadzka pod zabudową na cokole przy −22 °C', f"ok. {L2(M_['t_pod_zab'], 0)} °C", 'więcej niż zwykłe ograniczenie paneli (ok. 27–28 °C, sprawdzić kartę) — cokół komody i witryny z kratkami wentylacyjnymi'],
        ['Zalecenie: cienki dywan R ≤ 0,05', f"{L2(I.moc(R_d=.05)['skuteczna'], 0)} W", 'płasko tkany ok. 5 mm, bez podkładu filcowego'],
    ]
    y = r.tabela(xt, y - 5, [('Ogrzewanie', 78), ('Wartość', 58), ('Uwagi', 141)], bil, h=2.0, pad=.6, tytul='BILANS CIEPŁA')
    Z = I.zyski()
    sz = sum(z[1] for z in Z)
    cr = [[z[0], f'{z[1]} W', z[2]] for z in Z] + [['Razem zyski', f'{sz} W', 'szacunek — dzień pracy w upale'], ['Chłodzenie pasywne podłogą (18 / 21 °C, 26 °C w pokoju)', f"{L2(M_['Qc'], 0)} W", f"{L2(M_['qc'])} W/m²; zasilanie ≥ punkt rosy + 2 K (TH08)"],
                                                   ['Niedobór', f"{sz - M_['Qc']:.0f} W", 'pokój przekroczy 26 °C — decyzja D16: rezerwa pod jednostkę klimatyzacji']]
    y = r.tabela(xt, y - 5, [('Chłodzenie', 98), ('Wartość', 28), ('Podstawa', 151)], cr, h=2.0, pad=.6, tytul='BILANS CHŁODU')
    w = I.wentylacja()
    wt = [
        ['Nawiew N-1.04', '60 m³/h, 2 × 51×132', f"{L2(w['v_kan'])} m/s w kanale, {L2(w['krotnosc'])} wymiany/h; położenie {XY(D.NAWIEW)} (było 15,60 / −5,81)"],
        ['Długość kanałów', f"{L2(w['trasa'])} m", 'PW IS 16,5 m, po przesunięciu nawiewnika; trasa poza 1.04 bez zmian'],
        ['CO2 w stanie ustalonym', f"{w['praca1']:.0f} / {w['praca2']:.0f} / {w['sen2']:.0f} ppm", '1 osoba przy pracy / 2 osoby / 2 osoby śpiące; > 1000 ppm → wyższy bieg (TH08)'],
        ['Odpływ powietrza', f"podcięcie drzwi 15 mm = {w['szczelina']:.0f} cm²", f"{L2(w['v_drzwi'])} m/s pod drzwiami do 1.02 (≥ 80 cm², PN-B-03430)"],
    ]
    y = r.tabela(xt, y - 5, [('Wentylacja', 44), ('Wartość', 58), ('Uwagi', 175)], wt, h=2.0, pad=.6, tytul='WENTYLACJA')
    yk = r.tabela(xt, y - 5, [('Reguła', 14), ('Kontrola automatyczna', 160), ('Wartość', 76), ('Wynik', 27)],
                  [[a, b, str(c).replace('.', ','), 'OK' if d else 'NIE'] for a, b, c, d in I.kontrole() if a in ('I-01', 'I-03', 'I-05', 'I-06', 'P-01', 'P-02', 'I-07', 'I-08', 'I-09', 'I-15')], h=2.0, pad=.5, tytul='KONTROLE (gab_instalacje.kontrole)')
    uw = [
        '1. Pętle wchodzą progiem D-1.04. PW IS prowadził je i cztery cudze pętle przez ścianę nośną SW11, bo CO02 stał na tej ścianie. Teraz stoi po drugiej stronie pralni — dojścia w 1.02 i 1.03 uzgodnić z IS razem z projektem 1.03.',
        '2. Rury są na całej posadzce, także pod witryną, komodą i kanapą (zasada inwestora). Nigdzie nie wiercić w posadzce: zabudowę kotwić tylko do ściany, odbojnik drzwi kleić. W cokole komody i witryny kratki wentylacyjne.',
        '3. Przy oknach do podłogi O3 i O4 strefa brzegowa: 8 rur co 50 mm, pierwsza 60 mm od lica ściany; zasilanie dochodzi do okna pierwszym zwojem. Przy ościeżach okien pas ma co najmniej 5 rur.',
        '4. Jastrych 77 mm zamiast 70 mm (PB): panel z podkładem ma 13 mm, gres w 1.02 — 20 mm; posadzki zlicują się na ±0,00. Nad rurą ≥ 45 mm.',
        '5. Próba szczelności pętli 6 bar / 24 h przed zalaniem, 3 bar w czasie wylewania. Wygrzewanie wg PN-EN 1264-4. Panele przy wilgotności ≤ 1,8 % CM. Zdjęcia rur z miarką przed zalaniem.',
        '6. Przepływomierze ustawić na podane l/min; siłowniki obu pętli na LS02.Z1 (czujnik TS04). Termostat nie ma nastawy na ścianie — nastawa z HA, działanie strefy bez HA.',
        '7. Otwór Ø150 pod nawiewnik w płycie stropu — przed betonowaniem, zbrojenie wymianowe wg konstruktora (PW K). Zawór ≥ 0,5 m od ścian, 0,99 m od oprawy G1, 1,49 m od czujki DET09.',
        '8. Wod-kan: brak przyborów i rur w 1.04 (PW IS WK-01). Po drugiej stronie SW12 są umywalki 1.05 — zdjęcia nad kanapą wieszać na kołkach do 40 mm.',
        '9. D16 (do decyzji): rezerwa pod klimatyzację — 2 peszle Ø40, przewód 4G1,5 i odpływ skroplin Ø32 w ociepleniu elewacji wsch., od jednostki AC-Z (18,30 / −10,40), ok. 4 m. Jednostka referencyjna MXZ-3F68 ma 3 porty, zajęte przez W2, W3 i W17 — wybrać 4-portową przed zakupem.',
    ]
    yy = yk - 8
    r.pt('UWAGI WYKONAWCZE', xt, yy, 2.5, gr=True)
    yy -= 4
    for t in uw:
        yy = r.pakapit(t, xt, yy, 316, 2.0) - 1.6
    return r, yk, yy


if __name__ == '__main__':
    CG.DATA = '2026-12-20'
    zapisz(arkusz_ie(), 'IE-1.04_Elektryka_SmartHome')
    zapisz(arkusz_schemat(), 'IE-1.04_02_Schemat_polaczen')
    r_, a_, b_ = arkusz_is()
    print('IS: dół kontroli', round(a_), 'dół uwag', round(b_))
    zapisz(r_, 'IS-1.04_Sanitarne_CO_Wentylacja')
