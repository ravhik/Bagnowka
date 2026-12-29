"""W7 • DXF do druku przez CADCraft, A2, 1:20, fit=false. Arkusze 01, 02, 05 i 06, pozostałe w cad_pralnia_w7b.py."""
from types import SimpleNamespace

from shapely import affinity
from shapely.geometry import Point, Polygon, box

from cad_pralnia_funkcja import (DATA, INK, JADE, LIGHT, LINEN, METAL, SEA, WOOD, circle, fill, label, line,
                                 measure, panel, shell)
from kontrola_rysunkow import sprawdz
from pralnia_funkcja import ROOT, read
from pralnia_w7 import PralniaW7
from bagnowka.cad import Rys

OUT = ROOT/'Srodowisko/_build/W7'
P = PralniaW7()
W, E, S, N, H = P.w, P.e, P.s, P.n, P.height
K, ST, A = P.c, P.stale, P.agd
SL, SU, DE, RA = K['slupek'], K['suszarki'], K['deska'], K['rama']
SC = {q['nr']: q for q in P.scenariusze()}
TOP = P.g['R02'].bounds
RACK = list(P.suszarki)
WASH = (226, 234, 232)
BIEL = (250, 250, 247)


def sheet(i, title, caption):
    pr = read(DATA/'projekt.yaml')
    pr['projekt'].update(rewizja='W7', data='2026-12-28' if i in (2, 3, 7) else K['data'])
    return Rys('A2', f'F-1.03-0{i}', 'Pralnia W7   /   '+title, caption, 'Wnętrza   /   funkcja', '1:20',
               SimpleNamespace(pr=pr), stadium='Etap 2, do uzgodnień branżowych — nie do realizacji')


def liczba(v, q=2):
    return f'{v:.{q}f}'.replace('.', ',')


def rect(b, dx=0):
    return box(b[0]+dx, b[1], b[3]+dx, b[4])


def osoba(r, x, y, kier):
    """Osoba Ø600 na rzucie, kier w stopniach."""
    fill(r, Point(x, y).buffer(300), SEA, 'K-STREFA', 13)
    ram = affinity.rotate(affinity.scale(Point(x, y).buffer(1), 120, 225), kier, origin=(x, y))
    fill(r, ram, JADE, 'W-MEBLE', 13)
    fill(r, Point(x, y).buffer(88), LINEN, 'W-MEBLE', 13)


def kratka(r, b, dx, pranie=False):
    """Suszarka ścienna z góry: ramka i osiem prętów."""
    g = rect(b, dx)
    if pranie:
        fill(r, g, WASH, 'W-MEBLE')
    r.wielokat(g, 'W-MEBLE', lineweight=25)
    n = SU['prety'] if b[3]-b[0] > 200 else 3
    for j in range(n):
        x = b[0]+(35 if n > 3 else 25)+(b[3]-b[0]-(55 if n > 3 else 50))*j/(n-1)+dx
        line(r, x, b[1], x, b[4], 'W-MEBLE', 18)


def plan(r, i, xc, title):
    dx = 5000*i
    panel(r, xc-83, 376, title)
    r.rzutnia(xc-89, 121, 178, 246, (12650+dx, -6540), 20)
    t = lambda x, y, s, h=2, rot=0, lay='X-OPISY': label(r, x+dx, y, s, h, rot, lay, True)
    R = lambda k: rect(ST[k], dx)
    shell(r, dx)
    serwis, susz = i == 2, i == 1
    fill(r, R('szafa RPral'), LINEN)
    t((ST['szafa RPral'][0]+ST['szafa RPral'][3])/2, -7984, 'Szafa RPral', 2, 90)
    fill(r, R('blat'), WOOD)
    for _, b, _ in P.kosze:
        r.wielokat(rect(b, dx), 'W-FRONTY')
    r.wielokat(R('CO02'), 'S-WODKAN')
    r.wielokat(R('przyłącze PR1'), 'S-WODKAN')
    t((P.co02[0]+P.co02[3])/2, (P.co02[1]+P.co02[4])/2+190, 'CO02', 1.8, 90, 'S-WODKAN')
    r.wielokat(R('szafka otwarta'), 'W-FRONTY')
    z = P.f['zsyp']
    r.wielokat(R('zsyp'), 'W-FRONTY')
    circle(r, z['os'][0]+dx, z['os'][1], z['fi']/2, 'K-STREFA')
    t(z['os'][0]+45, z['os'][1]-45, 'WK-01', 1.8)
    t(12190, -7330, 'Blat  +900', 2, 90)
    t(11757, -6640, 'PR1', 1.8, 0, 'S-WODKAN')
    fill(r, R('lewy bok'), LINEN)
    if serwis:
        r.wielokat(R('prawy bok'), 'W-FRONTY')
    else:
        fill(r, R('prawy bok'), LINEN)
    ox = RA['wysuw'] if serwis else 0
    pr = A['pralka']
    g = rect(pr['box'], dx+ox)
    if serwis:
        r.wielokat(rect(pr['box'], dx), 'W-FRONTY')
        fill(r, box(P.lico-RA['plyta'][1]+dx+ox, P.os-300, P.lico+dx+ox+40, P.os+300), METAL)
    fill(r, g, SEA if serwis else LIGHT, 'W-MEBLE', 35)
    fill(r, box(P.lico+dx+ox, P.os-230, pr['drzwi']+dx+ox, P.os+230), METAL, 'W-MEBLE', 15)
    t(g.centroid.x-dx, P.os+(-90 if serwis else 60), 'SŁUPEK AGD', 2.1)
    if not serwis:
        t(g.centroid.x-dx, P.os-70, 'pralka + suszarka', 1.8)
    fill(r, rect(ST['osłona KS1'], dx), METAL)
    ks = P.b['instalacje']['piony']['KS1']['rury'][0]
    circle(r, ks[0]+dx, ks[1], ks[4]/2, 'S-KAN')
    for k in ('półka KS1 1', 'półka KS1 5'):
        fill(r, R(k), WOOD)
    t(12330, -5000, 'Półki KS1', 1.8)
    wx, wy = P.water['WP1']['xy']
    if not serwis:
        circle(r, wx+dx, wy, 65, 'S-WODKAN', 30)
    for q in RACK[::-1]:
        kratka(r, q['otwarta'] if susz else q['zlozona'], dx, susz)
    base = [W+dx, P.lico+dx, E+dx]
    if i == 0:
        # Drzwi pralki w lewo, suszarki w prawo, oba do 90°.
        for k, piv, a0 in (('pralka', P.os-220, 0), ('suszarka', P.os+220, 270)):
            rad = A[k]['otwarte']-P.lico
            r.m.add_arc((P.lico+dx, piv), rad, a0, a0+90, dxfattribs={'layer': 'A-OTWIERANIE'})
            fill(r, box(P.lico+dx, piv-18, P.lico+rad+dx, piv+18), JADE, 'W-MEBLE')
        fill(r, R('deska złożona'), JADE, 'W-MEBLE')
        t(13405, (ST['deska złożona'][1]+ST['deska złożona'][4])/2, 'Deska', 1.8, 90)
        r.wielokat(box(W+z['odbiornik'][1]+dx, P.zsyp[0], W+z['odbiornik'][1]+z['gora']-z['spod']+dx, P.zsyp[1]), 'A-OTWIERANIE')
        t(12440, z['os'][1], 'klapa', 1.8, 90)
        t(13260, P.os, f"{SC[3]['mm']}", 2.4)
        t(12130, (P.yp+P.yk)/2, f'{P.strefa[0]:.0f}', 2.6)
        t(12130, (P.yp+P.yk)/2-110, 'na suszarki', 1.8)
        measure(r, base, -4420, -4660)
        measure(r, [W, K['polki_ks1']['x'][0], K['polki_ks1']['x'][1], P.window['rect'][2], E], -4210, -4660)
        measure(r, [S, TOP[1], P.y0, P.yp, P.yk, N], 11360, 11540, True)
        measure(r, [S, N], 11160, 11360, True)
        measure(r, [W, *P.door['rect'][::2], E], -8700, -8559)
    elif susz:
        b = P.deska_otwarta
        x0, x1 = b[0]+dx, b[3]+dx
        ya, yb = DE['y']
        m = (x0+x1)/2
        fill(r, Polygon([(x0+95, ya+60), (m, ya), (x1-95, ya+60), (x1-10, ya+330), (x1, yb-40), (x1-40, yb), (x0+40, yb),
                         (x0, yb-40), (x0+10, ya+330)]), SEA, 'W-MEBLE', 35)
        fill(r, box(m-115, yb+10, m+115, DE['stacja_y'][1]), METAL, 'W-MEBLE')
        label(r, m, (ya+yb)/2, '1240 × 450', 2.1, 90, bold=True)
        label(r, m, (yb+DE['stacja_y'][1])/2, 'Stacja', 1.8, 90, bold=True)
        osoba(r, (RACK[0]['otwarta'][3]+b[0])/2+dx, -5420, 0)
        t(W+265, -5420, 'Pranie', 2, 90)
        gx, gy, _ = K['punkty']['GN6']
        circle(r, gx-50+dx, gy, 45, 'E-GNIAZDO', 25)
        t(12750, P.os-110, f"{b[0]-pr['drzwi']:.0f}", 2.4)
        measure(r, [W+dx, RACK[0]['otwarta'][3]+dx, b[0]+dx, b[3]+dx, E+dx], -4420, -4660)
        measure(r, [S, P.yp, P.yk, N], 11360+dx, 11540+dx, True)
        measure(r, [S, ya, yb, DE['stacja_y'][1], N], 14080+dx, 13900+dx, True)
        measure(r, [W+dx, TOP[2]+dx, E+dx], -8700, -8559)
    else:
        fill(r, R('deska złożona'), JADE, 'W-MEBLE')
        circle(r, wx+dx, wy, 65, 'S-WODKAN', 40)
        osoba(r, 12010+dx, -5560, 90)
        line(r, 12010+dx, -5860, 12010+dx, -6180, 'K-STREFA', 40)
        t(12760, -5490, 'wejście po', 1.8)
        t(12760, -5580, 'zdjęciu boku', 1.8)
        t(13330, P.os, f"{SC[9]['mm']}", 2.4)
        measure(r, [W+dx, pr['box'][0]+ox+dx, P.lico+ox+dx, pr['drzwi']+ox+dx, E+dx], -4420, -4660)
        measure(r, [S, P.y0, P.yp, N], 11360+dx, 11540+dx, True)
        measure(r, [W+dx, TOP[2]+dx, E+dx], -8700, -8559)


def plans():
    r = sheet(1, 'Rzut funkcjonalny', '1.03    /    1970 × 3389 mm w tynku    /    wys. 2800    /    wymiary w mm    /    trzy stany tej samej pralni')
    for i, (xc, t) in enumerate([(116, '01    Pranie   /   suszarki i deska złożone'), (301, '02    Suszenie i prasowanie jednocześnie'),
                                 (486, '03    Serwis   /   wysunięty cały słupek')]):
        plan(r, i, xc, t)
    r.polnoc(563, 391, 6)
    r.podzialka(32, 18, 20, 2)
    b = P.bilans()
    w, _, h = K['blat']['kosz']
    r.tabela(32, 117, [('Wymiar projektowy', 76), ('W7 [mm]', 24), ('Uwagi', 78)], [
        ('Szerokość na suszarki, słupek – osłona KS1', f'{P.strefa[0]:.0f}', f"Suszarki {SU['szerokosc']}, po 7 luzu na stronę"),
        ('Słupek w zabudowie, szer. × gł. × wys.', f"{P.yp-P.y0:.0f} × {SL['glebokosc']} × 2800", f"Wnęka {SL['nisza']}, po 9 luzu. Lewy bok wspólny z zsypem"),
        ('Pralka + łącznik + suszarka, wys.', f'{P.wysokosc_slupka}', '845 + 42 + 842, nóżki pralki na posadzce'),
        ('Panel suszarki / środek jej bębna', f"+{P.wysokosc_slupka-77} / +{A['suszarka']['box'][2]+365}", 'Dla osoby 175 cm na wysokości oczu i nieco nad łokciem'),
        ('Środek drzwi pralki', '+365', 'W W6 było +815. Skutek ustawienia na posadzce'),
        ('Pręty suszarek, dół / góra', f"+{RACK[0]['z']} / +{RACK[1]['z']}", f"Wysięg {SU['wysieg']}, złożone {SU['zlozona']}"),
        ('Blat roboczy', f'{P.blat_dl:.0f} × 600', f'W W6 było 1281. Cztery kosze {w} × 400 × {h}'),
        ('CO02, oś Y', f"{K['punkty']['CO02'][1]}".replace('-', '−'), 'W W6 było −6870. Przesunięty o 350 do szafy RPral')], 2.1, 1.7, 'NAJWAŻNIEJSZE WYMIARY')
    panel(r, 222, 112, 'Co się zmienia', 170)
    y = 101
    for t in ('Słupek stoi bezpośrednio przy zsypie i ma z nim wspólny bok. Woda, odpływ i gniazda są pod blatem, za koszem 4. Rozdzielacz CO02 przesunięto obok nich, do szafy RPral.',
              f"Za słupkiem zostaje {P.strefa[0]:.0f} na dwie niezależne suszarki ścienne szerokości {SU['szerokosc']}. Prawy bok słupka jest zdejmowany. Po wysunięciu urządzeń do ich tyłu wchodzi się ze strefy suszenia.",
              'Pion KS1 ma drzwiczki od strony suszarek, dokładnie naprzeciw czyszczaka +300.',
              'Deska do prasowania stoi złożona obok okna, bez wieszaka. Rozkłada się w tym samym miejscu. Przy rozłożonej desce drzwi pralki i suszarki muszą być zamknięte.'):
        y = r.pakapit(t, 222, y, 166, 2.35, inter=1.7)-3
    r.tabela(404, 117, [('Porównanie', 58), ('W6', 56), ('W7', 58)], [
        ('Blat roboczy +900', liczba(b['blat6'])+' m²', liczba(b['blat7'])+' m²'),
        ('Blat nad AGD +1350', liczba(b['blat6_agd'])+' m²', 'brak'),
        ('Cztery kosze', f"4 × {b['kosz6']:.0f} l", f"4 × {b['kosz7']:.0f} l"),
        ('Przechowywanie', liczba(b['v6'])+' m³', liczba(b['v7'])+' m³'),
        ('Pręty do suszenia', liczba(b['suszenie6'], 1)+' m (6 prętów)', liczba(b['suszenie7'], 1)+' m (16 prętów)')], 2.1, 1.6, 'BILANS    /    obliczony z modelu')
    return r


def elevations():
    r = sheet(2, 'Rozwinięcia ścian', '1.03    /    poziom ±0,00 = gotowa posadzka    /    wymiary w mm    /    suszarki i deska złożone')
    L = N-S
    for xc, width, x, length, t in [(138, 222, 0, L, 'A    Zachód   /   ściana główna, od wejścia do okna'), (357, 210, 6000, L, 'B    Wschód   /   od okna do wejścia'),
                                    (523, 118, 12000, E-W, 'C    Północ   /   okno i półki KS1')]:
        panel(r, xc-width/2+5, 376, t, width-10)
        r.rzutnia(xc-width/2, 153, width, 211, (x+length/2, 1410), 20)
        r.wielokat(box(x, 0, x+length, H), 'A-SCIANA-WYKONCZ')
        line(r, x-80, 0, x+length+80, 0, 'A-SCIANA-PRZEKROJ', 50)
        label(r, x+length/2, -80, '±0,00', 1.9)
    v = lambda b: box(b[1]-S, b[2], b[4]-S, b[5])
    sc = P.f['technika']['szafka']
    start, top = TOP[1]-S, P.rows['R02'][6]
    fill(r, v(ST['szafa RPral']), LINEN)
    m = (sc['blenda']+start-sc['bok'])/2
    for a, b in [(sc['blenda']+3, m-1.5), (m+1.5, start-sc['bok']-3)]:
        for lo, hi in [(sc['cokol']+3, top-2), (top+2, sc['podzial']-1.5), (sc['podzial']+1.5, H-3)]:
            fill(r, box(a, lo, b, hi), LINEN, lw=18)
            x = a+30 if a > m else b-30
            line(r, x, lo+100, x, lo+220, lw=40)
    label(r, 175, 1600, 'RPral', 2.1, bold=True)
    fill(r, v(ST['blat']), WOOD)
    cb = P.f['wiszaca']
    ca, cc = (q-S for q in cb['y'])
    fill(r, v(ST['szafka otwarta']), LINEN)
    fill(r, box(ca+18, cb['z'][0]+18, cc-18, H-18), LIGHT)
    for z in cb['polki']:
        fill(r, box(ca+18, z, cc-18, z+25), WOOD)
    label(r, (ca+cc)/2, 2480, 'Szafka otwarta', 1.9, bold=True)
    fill(r, v(ST['CO02']), LIGHT)
    label(r, (P.co02[1]+P.co02[4])/2-S, 700, 'CO02   /   za koszami', 1.9)
    for i, (n, b, _) in enumerate(P.kosze):
        x0, x1, h = b[1]-S, b[4]-S, b[5]
        fill(r, Polygon([(x0+12, 0), (x1-12, 0), (x1, h), (x0, h)]), LINEN, 'W-MEBLE', 15)
        fill(r, box(x0, h-35, x1, h), [WOOD, METAL, INK, SEA][i], 'W-MEBLE', 13)
        label(r, (x0+x1)/2, 225, n, 1.8)
    z = P.f['zsyp']
    a, b = (q-S for q in P.zsyp)
    fill(r, box(a, z['gora'], b, H), LINEN)
    fill(r, box(a, z['spod'], b, z['gora']), SEA)
    label(r, (a+b)/2, 2340, 'Zsyp WK-01', 2, 90, bold=True)
    label(r, (a+b)/2, 1670, 'Klapa', 2.1, bold=True)
    r.wielokat(v(ST['przyłącze PR1']), 'S-WODKAN')
    label(r, (P.pr1[1]+P.pr1[4])/2-S, 700, 'PR1', 1.9, layer='S-WODKAN')
    for k in ('lewy bok', 'prawy bok'):
        fill(r, v(ST[k]), LINEN)
    n0, n1 = P.nl-S, P.np-S
    mid = (n0+n1)/2
    for k in ('pralka', 'suszarka'):
        q = A[k]['box']
        x0, x1, zp, zk = q[1]-S, q[4]-S, q[2], q[5]
        fill(r, box(x0, zp, x1, zk), BIEL)
        fill(r, box(x0, zk-142, x1, zk-14), METAL, lw=13)
        fill(r, box(mid+60, zk-121, x1-16, zk-32), INK, lw=13)
        circle(r, mid, zk-77, 38, 'W-MEBLE')
        fill(r, Point(mid, zp+365).buffer(230), INK)
        fill(r, Point(mid, zp+365).buffer(185), METAL)
        label(r, mid, zp+365, k.capitalize(), 2, bold=True)
    fill(r, v(ST['łącznik']), WOOD)
    bl = SL['blenda']
    fill(r, v(ST['blenda']), LINEN)
    for j in range(5):
        line(r, n0+60, bl['spod']+25+j*16, n1-60, bl['spod']+25+j*16, lw=13)
    sz = SL['szafka']
    for a, b in ((n0+2, mid-1.5), (mid+1.5, n1-2)):
        fill(r, box(a, sz['spod']+2, b, H-3), LINEN)
    for x in (mid-32, mid+32):
        line(r, x, sz['spod']+50, x, sz['spod']+170, lw=40)
    label(r, n0+155, 2440, 'Szafka', 1.9, bold=True)
    label(r, n1-155, 2440, 'zamknięta', 1.9, bold=True)
    y0, y1 = P.yp-S, P.yk-S
    q = K['polka_nad']
    fill(r, box(y0, q['z'], y1, q['z']+q['grubosc']), WOOD)
    for i, d in enumerate(RACK):
        a, b = (t-S for t in d['y'])
        lo, hi = d['zlozona'][2], d['zlozona'][5]
        r.wielokat(box(a, lo, b, hi), 'W-MEBLE', lineweight=35)
        zz = [lo+30+(hi-lo-60)*j/(SU['prety']-1) for j in range(SU['prety'])]
        for q0 in zz:
            line(r, a, q0, b, q0, 'W-MEBLE', 18)
        label(r, (a+b)/2, (zz[3]+zz[4])/2, ('Dolna, złożona', 'Górna, złożona')[i], 1.9, bold=True)
    fill(r, box(y1, 0, L, H), METAL)
    label(r, (y1+L)/2, 1700, 'Osłona pionu KS1', 1.9, 90)
    label(r, (y1+L)/2, 420, 'rewizja +300', 1.8, 90)
    gn = K['punkty']['GN5']
    circle(r, gn[1]-S, gn[2], 38, 'E-GNIAZDO')
    label(r, gn[1]-S-145, gn[2], 'GN5', 1.8, layer='E-GNIAZDO')
    measure(r, [0, start, P.y0-S, y0, y1, L], 2990, H)
    measure(r, [start, P.zsyp[0]-S, P.y0-S, n0, n1, y0], 3190, 3085)
    measure(r, [0, L], 3370, H)
    measure(r, [0, top, z['spod'], z['gora'], H], -180, 0, True)
    measure(r, [0, RACK[0]['z'], RACK[1]['z'], q['z'], H], L+200, L, True)
    # B • deska na wieszaku i obrys deski w użyciu.
    X = lambda y: 6000+N-y
    a, b = X(DE['y'][1]), X(DE['y'][0])
    r.wielokat(Polygon([(a, 862), (b-250, 862), (b, 885), (b, 900), (a, 900)]), 'W-FRONTY')
    r.wielokat(box(X(DE['stacja_y'][1]), 868, a, 880), 'W-FRONTY')
    for q0, q1 in ((a+250, b-260), (b-330, a+320)):
        line(r, q0, 0, q1, 862, 'W-FRONTY')
    label(r, (a+b)/2+190, 960, 'Deska w użyciu   1240 × 450', 1.9)
    q = P.deska_zlozona
    x0, x1 = X(q[4]), X(q[1])
    xm = (x0+x1)/2
    fill(r, Polygon([(x0+20, 332), (x0+20, 1330), (xm-90, 1560), (xm, 1600), (xm+90, 1560), (x1-20, 1330), (x1-20, 332)]), SEA, 'W-MEBLE')
    r.wielokat(box(x0, 0, x1, q[5]), 'W-FRONTY')
    fill(r, box(x0+70, 0, x1-70, 332), METAL, 'W-MEBLE')
    label(r, xm-55, 1180, 'Deska', 2.2, 90, bold=True)
    label(r, xm+55, 1180, 'złożona, stoi', 1.9, 90)
    gx, gy, gz = K['punkty']['GN6']
    circle(r, X(gy), gz, 42, 'E-GNIAZDO')
    label(r, X(gy)+225, gz+10, f'GN6  +{gz}', 1.9, layer='E-GNIAZDO')
    gg = P.points['GN54']
    circle(r, X(gg[3]), gg[4], 42, 'E-GNIAZDO')
    label(r, X(gg[3])+60, gg[4]-100, f'GN54  +{gg[4]}', 1.8, layer='E-GNIAZDO')
    dd = P.door['skrzydlo']
    r.wielokat(box(X(dd['zawias'][1]+dd['szer']), 0, 6000+L, 2050), 'A-OTWIERANIE')
    label(r, 6000+L-400, 1450, 'D-1.03 otwarte 90°', 2, 90)
    measure(r, [6000, x0, x1, b, 6000+L], 2990, H)
    measure(r, [a, b], 3190, H)
    measure(r, [0, 900, 1600, H], 5800, 6000, True)
    # C • okno i półki.
    ox = 12000-W
    wi = P.window['rect']
    gx0, gx1 = ox+wi[0], ox+wi[2]
    fill(r, box(gx0, 0, gx1, P.window['z'][1]), LIGHT, 'A-STOLARKA')
    r.wielokat(box(gx0+55, 55, gx1-55, P.window['z'][1]-55), 'A-STOLARKA')
    line(r, gx0+55, 1600, gx1-55, 1600, 'A-STOLARKA')                        # granica szkła mlecznego (P-321)
    label(r, (gx0+gx1)/2, 1500, 'O3   /   FIX', 2.3, bold=True)
    label(r, (gx0+gx1)/2, 1400, '800 × 2300', 1.9)
    label(r, (gx0+gx1)/2, 1290, 'mleczne do +1600', 1.9)
    fill(r, box(12000, 0, 12340, H), METAL)
    label(r, 12170, 2560, 'KS1', 2)
    pk = K['polki_ks1']
    rz = pk['rewizja_ks1']
    fill(r, box(rz[0]+ox, rz[2], rz[1]+ox, rz[3]), SEA)
    label(r, (rz[0]+rz[1])/2+ox, 300, '+300', 1.9, bold=True)
    for zz in pk['poziomy']:
        fill(r, box(pk['x'][0]+ox, zz, pk['x'][1]+ox, zz+pk['grubosc']), WOOD)
    st = pk['stacja']['wym']
    sx = pk['x'][1]+ox-20-st[0]
    fill(r, Polygon([(sx, 880), (sx+st[0], 880), (sx+st[0]-20, 1010), (sx+20, 1030)]), LINEN, 'W-MEBLE')
    fill(r, Polygon([(sx+60, 1030), (sx+330, 1018), (sx+290, 1080), (sx+110, 1140), (sx+90, 1090)]), JADE, 'W-MEBLE')
    label(r, sx+200, 950, 'Stacja', 1.9)
    for j in range(5):
        x = pk['x'][0]+ox+30+j*118
        fill(r, box(x, 1650, x+100, 1650+(300, 300, 255, 270, 220)[j]), (LIGHT, SEA, LINEN, LIGHT, SEA)[j], 'W-MEBLE')
    label(r, 12640, 1560, 'chemia od +1620', 1.9)
    fill(r, box(ox+P.deska_zlozona[0], 0, ox+E, 1600), JADE, 'W-MEBLE')
    measure(r, [12000, pk['x'][0]+ox, pk['x'][1]+ox, gx0, gx1, 12000+E-W], 2990, H)
    measure(r, [0, *pk['poziomy'], H], 11860, 12000, True)
    r.tabela(32, 144, [('Element', 38), ('Wymiar', 36), ('Opis', 148)], [
        ('Słupek AGD', f"{P.yp-P.y0:.0f} × {SL['glebokosc']}", 'Lewy bok 18 do sufitu, wspólny z zsypem. Prawy 12, HPL kompakt, zdejmowany do +1880. Pralka stoi nóżkami na posadzce, bo instrukcja Bosch zabrania stawiać kolumnę na podwyższeniu.'),
        ('Łącznik', '595 × 574 × 42', 'Bosch WTZ27500 z wysuwaną półką na +845, niemal w linii blatu +900.'),
        ('Blenda', f"{SL['nisza']} × 112", 'Szczeliny co najmniej 200 cm² nad suszarką. Z tyłu szafki 60 wolnego na odpływ ciepłego powietrza.'),
        ('Szafka górna', f"{SL['nisza']} × 630 × 920", 'Zamknięta, dwoje drzwi, jedna półka. Dół w linii klapy zsypu na +1880. Zawieszona na SW09, nie na boku zdejmowanym.'),
        ('Zsyp WK-01', '410 × 490', 'Oś i rura Ø300 bez zmian. Komora węższa o 40 z prawej, bo słupek daje jej bok. W świetle 392.'),
        ('Suszarki ścienne', f"{SU['szerokosc']} × {SU['wysieg']}", f"Foxydry Fold 80, składane w dół. Każda {SU['prety']} prętów, {liczba(SU['metry'], 1)} m i {SU['nosnosc_kg']} kg. Nad nimi dębowa półka +2260."),
        ('Półki KS1', '625 × 180, gr. 30', 'Dąb, ukryte wsporniki w SZ14, zdejmowane. Dolna przy oknie 435 × 260. Do 30 kg na półkę, do potwierdzenia przez stolarza.')], 2.1, 1.7)
    panel(r, 266, 144, 'Wysokości dla osoby 175 cm', 130)
    y = 133
    for t in (f"Górne pręty +{RACK[1]['z']}. Od barku sięga się poziomo {P.zasieg(RACK[1]['z']):.0f}, więc górną wieszać stojąc blisko, przy złożonej dolnej.",
              f"Dolne pręty +{RACK[0]['z']}, tuż poniżej łokcia. Między poziomami {RACK[1]['z']-RACK[0]['z']}, mieści się koszula na wieszaku.",
              f"Po złożeniu dolnej pod górną zostaje {RACK[1]['z']-SU['ramka']}. Wystarcza na sukienkę i prześcieradło złożone na pół.",
              'Osoby wyższe niż 1,80 m muszą uważać na ramkę górnej suszarki. Przed wierceniem sprawdzić wzrost najwyższego domownika.'):
        y = r.pakapit(t, 266, y, 128, 2.3, inter=1.7)-2.6
    panel(r, 408, 144, 'Spójność z W6', 164)
    r.pakapit('Bez zmian: szafa z RPral, otwarta szafka, oś zsypu, wpust WP1, okno i drzwi, cztery kosze pod blatem. Len, dąb i uchwyty w odcieniu mosiądzu jak w W6. Linia +1880 łączy klapę zsypu i szafkę nad suszarką.', 408, 133, 163, 2.35, inter=1.8)
    r.pakapit('Zmiany na życzenie inwestora: CO02 bliżej szafy RPral, słupek przy zsypie, woda i gniazda za koszami, deska przy oknie bez wieszaka. GN6 przechodzi z y −6400 na −5520, GN5 z −6600 na −6690.', 408, 103, 163, 2.35, inter=1.8)
    return r


def przekroj(r, o):
    """Ściany, posadzka i strop przekroju poprzecznego, o = lico SW09."""
    wall = box(o-135, 0, o-15, H)
    fill(r, wall, LIGHT, 'A-SCIANA-PRZEKROJ')
    r.kreskuj(wall, 'SILIKAT', 20)
    line(r, o-135, 0, o+E-W, 0, 'A-SCIANA-PRZEKROJ', 40)
    line(r, o-135, H, o+E-W, H, 'A-SCIANA-PRZEKROJ', 40)
    line(r, o+E-W, 0, o+E-W, H, 'A-SCIANA-WYKONCZ')
    line(r, o, 0, o, H, 'A-SCIANA-WYKONCZ')


def slupek(r, o, dx=0, dz=0, rama=False):
    X = lambda x: o+x-W+dx
    for k in ('pralka', 'suszarka'):
        b = A[k]['box']
        fill(r, box(X(b[3]), b[2]+dz+150, X(A[k]['drzwi']), b[2]+dz+585), METAL)
        fill(r, box(X(b[0]), b[2]+dz+18, X(b[3]), b[5]+dz), SEA if dx else BIEL, 'W-MEBLE', 35)
        for q in (b[0]+50, b[3]-50):
            fill(r, box(X(q)-18, b[2]+dz, X(q)+18, b[2]+dz+18), INK, 'W-MEBLE', 13)
        m = X((b[0]+b[3])/2)
        label(r, m, b[2]+dz+480, k.upper(), 2.2, bold=True)
        label(r, m, b[2]+dz+380, liczba(A[k]['masa'], 1)+' kg', 2)
    b = ST['łącznik']
    fill(r, box(X(b[0]), b[2]+dz, X(b[3]), b[5]+dz), WOOD)
    if rama:
        p = RA['plyta']
        fill(r, box(X(P.lico-p[1]), dz-p[2], X(P.lico), dz), INK)
        for q in (P.lico+25, P.lico+25-RA['rozstaw_kol'][0]):
            circle(r, X(q), 25, 25, 'W-ZABUDOWA', 35)


def mechanism():
    r = sheet(5, 'Wysuwanie słupka do serwisu', '1.03    /    koncepcja ramy RS-1 wymaga konstruktora, prototypu i pisemnej zgody Bosch    /    wymiary w mm')
    pr = A['pralka']['box']
    d, T = SL['glebokosc'], RA['wysuw']
    sz, bl = SL['szafka'], SL['blenda']
    panel(r, 32, 376, 'A    Praca   /   pralka na własnych nóżkach', 160)
    r.rzutnia(26, 176, 172, 193, (960, 1370), 20)
    panel(r, 214, 376, 'B    Serwis   /   słupek podniesiony o 8 i wysunięty o 600', 170)
    r.rzutnia(210, 176, 172, 193, (4960, 1370), 20)
    for o in (0, 4000):
        przekroj(r, o)
        fill(r, box(o+SL['odpowietrzenie_tyl'], sz['spod'], o+d, H), LINEN)
        fill(r, box(o+d-19, bl['spod'], o+d, bl['gora']), LINEN)
        label(r, o+370, 2350, 'Szafka', 2, bold=True)
    slupek(r, 0)
    label(r, 1290, 1820, 'szczeliny nad suszarką', 1.9)
    line(r, 700, 1820, 925, 1820)
    label(r, 1290, 1180, 'woda i gniazda', 1.9, layer='S-WODKAN')
    label(r, 1290, 1090, 'obok, za koszem 4', 1.9, layer='S-WODKAN')
    label(r, 1290, 60, 'nóżki na posadzce', 1.9)
    measure(r, [0, pr[0]-W, d, A['pralka']['drzwi']-W, E-W], -185, 0)
    measure(r, [0, 845, 887, P.wysokosc_slupka, sz['spod'], H], -242, -135, True)
    st, sb = P.stabilnosc(), P.stabilnosc(False)
    slupek(r, 4000, T, RA['plyta'][2]+RA['mata']+RA['podnies'], True)
    r.wielokat(box(4000+pr[0]-W, 0, 4000+d, P.wysokosc_slupka), 'W-FRONTY')
    gx = 4000+T+d-310
    circle(r, gx, st['srodek'], 34, 'K-STREFA', 40)
    line(r, gx-60, st['srodek'], gx+60, st['srodek'], 'K-STREFA')
    line(r, gx, st['srodek']-60, gx, st['srodek']+60, 'K-STREFA')
    label(r, gx, st['srodek']+85, f"środek ciężkości +{st['srodek']:.0f}", 1.8, layer='K-STREFA')
    for z, t, h in ((1300, 'Dostęp', 2.2), (1200, 'od strony', 1.9), (1110, 'suszarek', 1.9)):
        label(r, 4330, z, t, h, bold=h > 2)
    measure(r, [4000, 4000+pr[0]-W+T, 4000+d+T, 4000+A['pralka']['drzwi']-W+T, 4000+E-W], -185, 0)
    measure(r, [4000, 4000+d, 4000+d+T], 3000, H)
    # C • rama RS-1 z góry, 1:10.
    panel(r, 398, 376, 'C    Rama RS-1 z góry   1:10', 172)
    o = 8000
    r.rzutnia(398, 280, 172, 90, (o+370, 20), 10)
    pw, pl, pt = RA['plyta']
    fill(r, box(o, -pw/2, o+pl, pw/2), METAL)
    r.wielokat(box(o+pl-590, -299, o+pl, 299), 'W-FRONTY')
    tr = RA['rozstaw_kol'][1]/2
    front = o+pl+25
    rear = front-RA['rozstaw_kol'][0]
    L10 = lambda x, y, s, h=1.9, b=False: r.tekst(s, (x, y), h, 10, 'MC', 'X-OPISY', gr=b)
    for x in (rear, front):
        for y in (-tr, tr):
            fill(r, box(x-32, y-26, x+32, y+26), LINEN)
            fill(r, box(x-25, y-12, x+25, y+12), INK, 'W-MEBLE')
    for y in (-tr+45, tr-45):
        line(r, rear, y, front+30, y, 'W-ZABUDOWA', 50)
        circle(r, front+42, y, 12, 'W-ZABUDOWA', 35)
    for x in (o+pl-540, o+pl-50):
        for y in (-190, 190):
            circle(r, x, y, 22, 'W-MEBLE', 35)
    L10(o+300, 50, f'płyta {pw} × {pl} × {pt}', 2.1, True)
    L10(o+300, 10, f"na macie {RA['mata']} mm", 1.9)
    L10(o+300, -30, 'cztery nóżki pralki na płycie', 1.9)
    L10(front+150, tr-45, 'napęd kluczem', 1.9)
    L10(front+150, tr-80, 'od frontu', 1.9)
    L10(front+150, -tr, 'koła Ø50', 1.9)
    r.wymiary([o, o+pl], 385, 10, 'x', pw/2, 'mm')
    r.wymiary([-pw/2, pw/2], o-70, 10, 'y', o, 'mm')
    wp = P.water['WP1']['xy']
    r.tabela(398, 274, [('Obciążenie i stateczność', 92), ('Bez ramy', 38), ('Z ramą', 42)], [
        ('Masa wysuwana, puste urządzenia', liczba(sb['masa'], 0)+' kg', liczba(st['masa'], 0)+' kg'),
        ('Masa podczas prania i suszenia, szacunek', '179 kg', '211 kg'),
        ('Środek ciężkości nad posadzką', liczba(sb['srodek'], 0), liczba(st['srodek'], 0)),
        ('Kąt wywrócenia na bok', '–', liczba(st['kat'], 0)+'°'),
        ('Siła wywracająca w bok na wys. 900', '–', liczba(st['sila_bok'], 0)+' N'),
        ('Siła potrzebna do przetoczenia', '–', 'ok. '+liczba(st['toczenie'], 0)+' N'),
        ('Oś koła od osi wpustu WP1', '–', f'{min(abs(wp[1]-P.os-s*tr) for s in (-1, 1)):.0f}')], 2.1, 1.7)
    r.pakapit('Środki ciężkości urządzeń +400 i +420 od ich spodu są założeniem. Masy z kart Bosch, rama 32 kg szacunkowo. Załadunek: 9 kg prania i ok. 20 l wody w pralce, 13 kg wilgotnego prania w suszarce.', 398, 216, 170, 2, inter=1.6)
    r.tabela(32, 168, [('Rozwiązanie', 50), ('Parametry i cena', 62), ('Co mówi producent', 62), ('Ocena dla słupka w W7', 60)], [
        ('Meliconi Base Move Evo, dwie dźwignie z przodu opuszczają koła', '600 × 550, podnosi pralkę o 65 mm, do 250 kg, 39–65 EUR', 'Meliconi dopuszcza kolumnę z własnym łącznikiem. Instrukcja także po polsku', 'Jedyny gotowy system. Sprzeczny z instrukcją Bosch i Miele, wymaga zgody producenta AGD'),
        ('Meliconi Base Wash Pro, koła z bocznymi dźwigniami', 'wys. 36–40 mm, do 250 kg, ok. 230 zł', 'Dopuszcza kolumnę. Dźwignie z boku', 'Odrzucone. Brak dostępu do dźwigni w zabudowie, opinia o silnych drganiach słupka'),
        ('Koła z podnoszoną stopą, np. Foot Master GDR-60F', '82 mm, 250 kg na sztukę, ok. 43–62 USD', 'Element do maszyn, nie do AGD', 'Zbyt wysokie pod pralkę. Możliwe jako część ramy'),
        ('Prowadnice wysuwne z W6', '227 kg na parę', 'Brak zgody na kolumnę', 'Odrzucone. Środek ciężkości za wysoko'),
        ('Rama RS-1 na zamówienie', 'płyta 8 mm, 4 koła opuszczane z przodu, brak wyceny', 'Do uzgodnienia z Bosch', 'Rozwiązanie docelowe po prototypie i obliczeniach konstruktora')], 1.95, 1.5, 'PRZEGLĄD ROZWIĄZAŃ    /    stan 20.12.2026')
    panel(r, 278, 164, 'Kolejność serwisu z ramą', 114)
    y = 154
    for t in ('1.   Opróżnić bębny i zbiornik. Spuścić wodę filtrem pralki.', '2.   Wyjąć kosz 4 i osłonę. Zamknąć zawór, wyjąć wtyczki. Węże odpiąć, gdy brakuje zapasu.', '3.   Złożyć suszarki i deskę. Zdjąć prawy bok słupka.',
              '4.   Odpiąć kotwę słupka. Kluczem opuścić cztery koła.', '5.   Wysunąć w dwie osoby o 600, trzymać nie wyżej niż +900.', '6.   Podnieść koła, dopiero wtedy zaczynać pracę.'):
        y = r.pakapit(t, 278, y, 112, 2.25, inter=1.65)-2.2
    panel(r, 278, 92, 'Wariant bezpieczny, bez ramy', 114)
    r.pakapit('Zgodny z instrukcją Bosch i niezależny od ramy. Zawór i wtyczki są za koszem 4, dostępne bez ruszania słupka. Po zdjęciu prawego boku sięga się też w szczelinę 77–100 za urządzeniami. Gdy trzeba wysunąć pralkę, dwie osoby najpierw zdejmują suszarkę (56,8 kg), potem wysuwają samą pralkę. Wnęka ma od razu wymiar na ramę, można ją dodać później.', 278, 82, 112, 2.25, inter=1.65)
    panel(r, 404, 194, 'Dlaczego nie na stałym podeście', 168)
    r.pakapit('Instrukcja suszarek Bosch: „Nie stawiać kolumny pralka-suszarka na podwyższeniu”. Tak samo Miele i Whirlpool. Dlatego w czasie prania koła nie mogą niczego nieść, pracują tylko podczas serwisu.', 404, 184, 166, 2.3, inter=1.65)
    r.pakapit('Płyta RS-1 leży płasko na posadzce, ale też podnosi słupek o 10 mm. Wymaga zgody Bosch. Bez niej obowiązuje wariant bez ramy.', 404, 160, 166, 2.3, inter=1.65)
    panel(r, 404, 138, 'Do sprawdzenia przed zamówieniem', 168)
    r.pakapit('Konstruktor: płyta, spawy, przekładnia, kotwa słupka do muru 12 cm.', 404, 128, 166, 2.3, inter=1.65)
    r.pakapit('Prototyp: wirowanie 1400 obr./min, przejazd 600 po fugach i obok wpustu. Posadzka pod słupkiem pozioma, spadek do WP1 zaczyna się przed nim.', 404, 118, 166, 2.3, inter=1.65)
    r.pakapit('IS: odejście DN50 do kolektora KA Ø110, który według WK-01 biegnie pod posadzką wzdłuż SW09. Zaznaczone siły nie obejmują drgań przy wirowaniu.', 404, 100, 166, 2.3, inter=1.65)
    return r


def czlowiek(r, x, kier, reka):
    """Sylwetka 175 cm z boku. kier ±1, reka = punkt chwytu."""
    tors = Polygon([(x-105, 820), (x+105, 820), (x+120, 1400), (x+60, 1480), (x-60, 1480), (x-120, 1400)])
    nogi = Polygon([(x-95, 0), (x+95, 0), (x+105, 820), (x-105, 820)])
    for g in (nogi, tors, affinity.scale(Point(x+kier*15, 1625).buffer(100), .92, 1.22)):
        fill(r, g, SEA, 'W-MEBLE', 18)
    bark = (x+kier*30, 1435)
    lok = ((bark[0]+reka[0])/2+kier*10, (bark[1]+reka[1])/2-70)
    for p, q in ((bark, lok), (lok, reka)):
        r.m.add_line(p, q, dxfattribs={'layer': 'W-MEBLE', 'lineweight': 100})


def pranie(r, o, rack, dlug):
    x0, x1 = rack['otwarta'][0], rack['otwarta'][3]
    for n, j in enumerate(range(1, SU['prety'], 2)):
        x = o+x0+35+(x1-x0-55)*j/(SU['prety']-1)-W
        L = dlug[n % len(dlug)]
        fill(r, Polygon([(x-12, rack['z']+4), (x+12, rack['z']+4), (x+17, rack['z']-L), (x-15, rack['z']-L+12)]), WASH, 'W-MEBLE', 13)


def przekroj_suszenia(r, o, dolna, deska):
    przekroj(r, o)
    q = K['polka_nad']
    fill(r, box(o, q['z'], o+q['glebokosc'], q['z']+q['grubosc']), WOOD)
    for d, otw in ((RACK[0], dolna), (RACK[1], True)):
        b = d['otwarta'] if otw else d['zlozona']
        if otw:
            fill(r, box(o, d['z']-30, o+b[3]-W, d['z']), LINEN, 'W-MEBLE')
            for j in range(SU['prety']):
                circle(r, o+35+(b[3]-W-55)*j/(SU['prety']-1), d['z']+4, 5, 'W-MEBLE', 25)
        else:
            fill(r, box(o, b[2], o+b[3]-W, b[5]), LINEN, 'W-MEBLE')
    if deska:
        b = P.deska_otwarta
        x0, x1 = o+b[0]-W, o+b[3]-W
        fill(r, box(x0, 862, x1, 900), SEA, 'W-MEBLE')
        m = (x0+x1)/2
        for s in (-1, 1):
            line(r, m-s*175, 0, m+s*130, 862, 'W-MEBLE', 40)


def ergonomics():
    r = sheet(6, 'Suszenie, prasowanie i kolizje', '1.03    /    12 scenariuszy policzonych z modelu W7    /    przekroje 1:20    /    wymiary w mm')
    panel(r, 32, 376, 'A    Dwa poziomy prania i prasowanie', 160)
    r.rzutnia(26, 181, 172, 190, (960, 1385), 20)
    przekroj_suszenia(r, 0, True, True)
    pranie(r, 0, RACK[1], [640, 700, 560, 690])
    pranie(r, 0, RACK[0], [520, 800, 610, 760])
    b = P.deska_otwarta
    mx = (RACK[0]['otwarta'][3]+b[0])/2-W
    czlowiek(r, mx+70, 1, (b[0]-W+120, 940))
    measure(r, [0, RACK[0]['otwarta'][3]-W, b[0]-W, b[3]-W, E-W], -185, 0)
    measure(r, [0, RACK[0]['z'], RACK[1]['z'], K['polka_nad']['z'], H], -242, -135, True)
    panel(r, 214, 376, 'B    Długie ubrania, dolna suszarka złożona', 170)
    r.rzutnia(210, 181, 172, 190, (4960, 1385), 20)
    przekroj_suszenia(r, 4000, False, False)
    pranie(r, 4000, RACK[1], [1450, 1080, 1300, 1500])
    czlowiek(r, 4790, -1, (4455, RACK[1]['z']-20))
    label(r, 5350, 2100, f"zasięg {P.zasieg(RACK[1]['z']):.0f} na +{RACK[1]['z']}", 2, bold=True)
    label(r, 5350, 2005, 'osoba 175 cm', 1.9)
    measure(r, [4000, 4000+SU['zlozona'], 4000+RACK[1]['otwarta'][3]-W, 4000+E-W], -185, 0)
    measure(r, [0, RACK[1]['z'], H], 4000-242, 4000-135, True)
    rows = [(str(q['nr']), q['nazwa'], str(q['mm']), str(q['prog']), q['opis']) for q in P.scenariusze()]
    print('tabela scenariuszy do y =', round(r.tabela(396, 374, [('Nr', 9), ('Scenariusz', 43), ('Wolne', 16), ('Próg', 13), ('Ustalenie', 95)], rows, 2.3, 2.2,
                                                      'SCENARIUSZE    /    wszystkie spełnione, ograniczenia w ostatniej kolumnie')))
    r.tabela(32, 168, [('Suszarka ścienna', 52), ('Szer. × wysięg', 30), ('Pręty', 28), ('Nośność', 20), ('Ocena w strefie 834', 52)], [
        ('Foxydry Fold 80, w dół', '820 × 500', '8 szt., 6,4 m', '10 kg', 'Wybrana. Dwie sztuki, ok. 750 zł'),
        ('Foxydry Fold 60, w dół', '620 × 500', '8 szt., 4,8 m', '10 kg', 'Rezerwa, gdyby 80 się nie zmieściła'),
        ('Foxydry Hide 71', '710 × 350', '5 szt., 3,6 m', '25 kg', 'Mocniejsza, ale prawie o połowę krótsza'),
        ('Juwel Ruck Zuck 80', '805 × 585', '7 szt., 5,2 m', '20 kg', 'Harmonijkowa, mocniejsza, krótsze pręty'),
        ('Gimi Brio 60 z W6', '600 × 470', '6 szt., ok. 3,5 m', '10 kg', 'Usunięta')], 2.1, 1.9, 'WYBÓR SUSZAREK    /    dane z kart i ofert, stan 20.12.2026')
    r.pakapit('Przed zamówieniem stolarki zmierzyć kupioną suszarkę. Na każdą stronę jest tylko 7 luzu. Jeżeli rama okaże się szersza niż 824, zamontować wersję 60. Kotwy dobrać do muru SW09 gr. 12 cm i pełnego obciążenia 10 kg na końcu ramion.', 32, 106, 180, 2.3, inter=1.7)
    r.pakapit('Pod suszarkami nie ma zabudowy. Ścianę za praniem wykończyć farbą zmywalną o podwyższonej odporności na wilgoć.', 32, 84, 180, 2.3, inter=1.7)
    panel(r, 226, 168, 'Kolejność codziennego użycia', 158)
    y = 157
    for t in ('1.   Odebrać pranie z klapy zsypu, rozdzielić do koszy od lewej: sportowe, białe, czarne, kolorowe.',
              '2.   Kosz postawić przed pralką. Po praniu wysunąć półkę łącznika, odstawić na niej miskę i przełożyć rzeczy do suszarki.',
              '3.   Rzeczy delikatne powiesić obok. Najpierw górny poziom przy złożonym dolnym, potem dolny.',
              '4.   Suche złożyć na blacie. Do prasowania wziąć deskę spod okna i rozłożyć ją na miejscu, nosem w stronę wejścia.'):
        y = r.pakapit(t, 226, y, 154, 2.35, inter=1.7)-3
    r.tabela(226, 88, [('Deska do prasowania', 48), ('Zajmuje', 24), ('Ocena', 86)], [
        ('Rama z W6, 1240 × 400', '460', 'Brak gotowego produktu. Długi bok przy ścianie, nie da się nałożyć koszuli'),
        ('Ścienna, np. Goodée 120 × 38', 'ok. 1280', 'Jeśli rozkłada się prostopadle, nie zmieści się naprzeciw słupka (1222). Oferta nie podaje kierunku'),
        ('Klasyczna 124 × 45, stoi przy oknie', '570', 'Wybrana. Cztery nogi, podstawa na stację, 8,4 kg, 557–699 zł')], 2.05, 1.5)
    r.pt(f"Razem 16 prętów i {liczba(2*SU['metry'], 1)} m, po 10 kg na poziom.", 404, 92, 2.5, gr=True)
    r.pakapit('To około dwie trzecie stojaka 18–20 m. Pełny wsad 9 kg najlepiej podzielić między pręty i suszarkę bębnową. Podczas suszenia wywiew 50 m³/h w trybie BOOST.', 404, 86, 166, 2.25, inter=1.65)
    return r


NAZWY = {'F-1.03-01': 'F-1.03_01_W7_Rzut', 'F-1.03-02': 'F-1.03_02_W7_Rozwiniecia', 'F-1.03-03': 'F-1.03_03_W7_Przekroje',
         'F-1.03-04': 'F-1.03_04_W7_Dostepy_serwisowe_i_KS1', 'F-1.03-05': 'F-1.03_05_W7_Mechanizm_slupka',
         'F-1.03-06': 'F-1.03_06_W7_Suszenie_i_prasowanie', 'F-1.03-07': 'F-1.03_07_W7_Punkty_instalacyjne'}


def build():
    if P.errors():
        raise ValueError(P.errors())
    OUT.mkdir(exist_ok=True, parents=True)
    import cad_pralnia_w7b as b
    ile = 0
    for r in (plans(), elevations(), b.sections(), b.access(), mechanism(), ergonomics(), b.points()):
        path = OUT/(r.nr+'.dxf')
        r.d.saveas(path)
        errors, texts, dims = sprawdz(path)
        print(path.name, texts, dims, len(errors))
        for e in errors:
            print('   ', e)
        ile += len(errors)
    return ile


if __name__ == '__main__':
    raise SystemExit(bool(build()))
