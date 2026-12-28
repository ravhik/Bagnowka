"""W7 • arkusze 03 (przekroje), 04 (dostępy serwisowe i KS1) oraz 07 (punkty instalacyjne)."""
import json
from pathlib import Path
from shapely import affinity
from shapely.geometry import Point, Polygon, box

from cad_pralnia_funkcja import INK, JADE, LIGHT, LINEN, METAL, SEA, WOOD, circle, fill, label, line, measure, panel, shell
from cad_pralnia_w7 import A, E, H, K, N, P, RA, RACK, S, SL, ST, TOP, W, liczba, przekroj, rect, sheet, slupek

Q = K['przylacze']
_BAZA = json.loads((Path(__file__).resolve().parents[3]/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
PT = K['punkty'] | {k: _BAZA[k][2:5] for k in ('KL-1.03', 'TS03', 'TH01')}      # P-260, P-281: jedna ramka, współrzędne z bazy domu
TECH = P.f['technika']
SZ = TECH['szafka']
Z = P.f['zsyp']
RP = P.equipment['RPral']['box']
BLAT = P.rows['R02'][6]
GL = TOP[2]-W                       # głębokość blatu
KOSZ = [b for _, b, _ in P.kosze]


def blat_przekroj(r, o, kosz):
    fill(r, box(o, BLAT-32, o+GL, BLAT), WOOD)
    fill(r, box(o+GL-70, BLAT-72, o+GL-30, BLAT-32), METAL)
    x0, x1, h = o+kosz[0]-W, o+kosz[3]-W, kosz[5]
    fill(r, box(x0, 0, x1, h), LINEN, 'W-MEBLE')
    line(r, x0, h-35, x1, h-35, 'W-MEBLE')
    label(r, (x0+x1)/2, h/2, 'Kosz', 2)


def zsyp_przekroj(r, o):
    d, x = Z['odbiornik'][1], o+Z['os'][0]-W
    fill(r, box(o, Z['spod'], o+d, H), LINEN)
    fill(r, box(x-Z['fi']/2, Z['gora'], x+Z['fi']/2, H), LIGHT)
    fill(r, box(o+18, Z['spod']+18, o+d-18, Z['gora']), SEA)
    label(r, x, 2310, 'Ø300', 2.2)
    label(r, x, 1660, 'Odbiór', 2)


def osprzet_wody(r, o, skala=None):
    """Przyłącze PR1 z boku: zawór, syfon, półka okapowa i gniazdo."""
    fill(r, box(o, Q['syfon_z']-150, o+110, Q['syfon_z']+10), SEA, 'S-WODKAN')
    fill(r, box(o, Q['polka_z'], o+150, Q['polka_z']+8), METAL)
    fill(r, box(o, Q['gniazda_z']-42, o+45, Q['gniazda_z']+42), LINEN, 'E-GNIAZDO')


def oslona_przekroj(r, o):
    q = Q['oslona']
    fill(r, box(o+Q['glebokosc'], q['z'][0], o+Q['glebokosc']+q['gr'], q['z'][1]), LINEN)


def sections():
    r = sheet(3, 'Przekroje', '1.03    /    pionowe przekroje poprzeczne 1:20    /    wymiary w mm    /    lokalizacja RPral warunkowa do oceny WE, jak w W6')
    for i, (cx, t) in enumerate([(93, 'A    Szafa i RPral'), (234, 'B    Blat, kosze i CO02'), (375, 'C    Zsyp, woda i gniazda'), (516, 'D    Słupek AGD')]):
        o = 4000*i
        panel(r, cx-62, 376, t, 124)
        r.rzutnia(cx-68, 167, 136, 198, (o+655, 1390), 20)
        przekroj(r, o)
        label(r, o+1540, 96, '±0,00', 1.9)
    # A • szafa, bez zmian względem W6
    d, top = SZ['glebokosc'], BLAT
    fill(r, box(0, 0, d-22, SZ['cokol']), METAL)
    for z in [SZ['cokol'], *SZ['polki'], SZ['wieniec']-18, SZ['podzial']-9, H-18]:
        fill(r, box(0, z, d-22, z+18), WOOD)
    for a, b in [(SZ['cokol'], top), (top, SZ['podzial']), (SZ['podzial'], H)]:
        fill(r, box(d-19, a+2, d, b-2), LINEN)
    na = TECH['nadstawka']
    for q, t, kol, rot in ((RP, 'RPral', SEA, 90), (na, 'LZ1 / BAT', METAL, 0)):
        fill(r, box(q[0]-W, q[2], q[3]-W, q[5]), kol)
        label(r, (q[0]+q[3])/2-W, (q[2]+q[5])/2, t, 1.9, rot, bold=True)
    fill(r, box(0, RP[2], RP[0]-W, RP[5]), LIGHT)
    label(r, 90, 1530, 'Stelaż', 1.9, 90)
    label(r, 290, 760, 'Schowek', 1.9)
    label(r, RP[3]-W+116, 1600, 'Wolne', 1.9, 90)
    label(r, 1210, 1450, 'Pole obsługi', 2.2, bold=True)
    measure(r, [0, d, E-W], -185, 0)
    measure(r, [0, top, RP[2], RP[5], na[5], H], -242, -135, True)
    measure(r, [0, RP[3]-W, d], 3000, H)
    # B • blat przy szafie, za koszem rozdzielacz
    o = 4000
    blat_przekroj(r, o, KOSZ[1])
    co = P.co02
    fill(r, box(o, co[2], o+co[3]-W, co[5]), SEA, 'S-WODKAN')
    label(r, o+66, 480, 'CO02', 1.9, 90, bold=True)
    oslona_przekroj(r, o)
    cb = P.f['wiszaca']
    fill(r, box(o, cb['z'][0], o+cb['glebokosc'], H), LIGHT)
    for z in (cb['z'][0], H-18):
        fill(r, box(o, z, o+cb['glebokosc'], z+18), LINEN)
    for z in cb['polki']:
        fill(r, box(o, z, o+cb['glebokosc']-5, z+25), WOOD)
    line(r, o+290, cb['z'][0]-8, o+320, cb['z'][0]-8, 'O-LED', 50)
    label(r, o+180, 2490, 'Szafka', 2, bold=True)
    label(r, o+180, 2395, 'otwarta', 1.9)
    label(r, o+1210, 1450, 'Blat wolny', 2.2, bold=True)
    measure(r, [o, o+co[3]-W, o+KOSZ[1][0]-W, o+GL, o+E-W], -185, 0)
    measure(r, [0, KOSZ[1][5], top, cb['z'][0], *cb['polki'], H], o-242, o-135, True)
    measure(r, [o, o+cb['glebokosc'], o+GL], 3000, H)
    # C • zsyp, pod blatem woda i gniazda
    o = 8000
    blat_przekroj(r, o, KOSZ[3])
    osprzet_wody(r, o)
    oslona_przekroj(r, o)
    zsyp_przekroj(r, o)
    label(r, o+1210, 1140, 'Za koszem 4:', 2, bold=True)
    label(r, o+1210, 1040, f"gniazda +{Q['gniazda_z']}", 1.9, layer='E-GNIAZDO')
    label(r, o+1210, 950, f"syfon +{Q['syfon_z']}, zawór +{Q['zawor_z']}", 1.9, layer='S-WODKAN')
    measure(r, [o, o+Q['glebokosc'], o+KOSZ[3][0]-W, o+GL, o+E-W], -185, 0)
    measure(r, [0, Q['polka_z'], top, Z['spod'], Z['gora'], H], o-242, o-135, True)
    measure(r, [o, o+Z['odbiornik'][1], o+GL], 3000, H)
    # D • słupek
    o = 12000
    sz, bl, d = SL['szafka'], SL['blenda'], SL['glebokosc']
    fill(r, box(o+SL['odpowietrzenie_tyl'], sz['spod'], o+d, H), LINEN)
    fill(r, box(o+SL['odpowietrzenie_tyl'], sz['polka'], o+d-20, sz['polka']+18), WOOD)
    fill(r, box(o+d-19, bl['spod'], o+d, bl['gora']), LINEN)
    slupek(r, o)
    label(r, o+370, 2600, 'Szafka', 2, bold=True)
    pz, fi = Q['przepust']
    circle(r, o+52, pz, fi/2-8, 'S-WODKAN', 35)
    label(r, o+1290, 1820, 'szczeliny 200 cm²', 1.9)
    line(r, o+700, 1820, o+980, 1820)
    label(r, o+1270, 700, 'przepust Ø100', 1.9, layer='S-WODKAN')
    line(r, o+100, 700, o+1010, 700, 'S-WODKAN')
    measure(r, [o, A['pralka']['box'][0]-W+o, o+d, A['pralka']['drzwi']-W+o, o+E-W], -185, 0)
    measure(r, [0, 845, 887, P.wysokosc_slupka, sz['spod'], H], o-242, o-135, True)
    # Opis
    r.tabela(32, 160, [('Przekrój', 24), ('Warstwy od ściany SW09', 92), ('Uwagi', 60)], [
        ('A', f"Stelaż {RP[0]-W:.0f}, RPral {RP[3]-RP[0]:.0f}, wolne {SZ['glebokosc']-SZ['front']-(RP[3]-W):.0f}, front {SZ['front']}", 'Bez zmian względem W6. Przed RPral nic nie przechowywać.'),
        ('B', f"CO02 {co[3]-co[0]:.0f}, wolne {Q['glebokosc']-(co[3]-co[0]):.0f}, osłona 10, kosz 400, cofnięcie 15", 'Osłona zdejmowana bez narzędzi po wyjęciu koszy.'),
        ('C', f"Osprzęt do {Q['glebokosc']}, osłona 10, kosz 400, cofnięcie 15", 'Gniazda IP44 nad półką okapową, woda niżej.'),
        ('D', f"Wolne {SL['rezerwa_tyl']} za pralką i 77 za suszarką, korpus, drzwi {A['pralka']['drzwi']-P.lico:.0f}", 'Szafka górna wisi na SW09. Nad suszarką nic nie opierać.')], 2.2, 2, 'CO POKAZUJĄ PRZEKROJE')
    panel(r, 222, 158, 'Dlaczego woda i gniazda mogą być razem', 170)
    y = 146
    for t in (f"Półka okapowa na +{Q['polka_z']} oddziela gniazda od zaworu i syfonu. Gniazda są wyżej, z klapkami IP44, na osobnych obwodach RPral-Q05 i Q06 z wyłącznikiem różnicowoprądowym. Dobór potwierdzi projektant WE.",
              f"Instrukcja Bosch wymaga, żeby wąż odpływu suszarki wisiał 800–1000 nad podłogą. Dlatego za pralką jest pętla na +{Q['petla_z']}, a dopiero potem wąż schodzi do syfonu +{Q['syfon_z']}.",
              'Węże i przewody przechodzą przez przepust Ø100 w lewym boku słupka. Nie wychodzą na blat ani na ścianę.'):
        y = r.pakapit(t, 222, y, 168, 2.35, inter=1.75)-3.5
    panel(r, 404, 158, 'Warunki RPral', 167)
    r.pakapit('CO02 stoi teraz tuż za bokiem szafy z RPral. Pełny bok od posadzki do sufitu zostaje. Rur nie prowadzić za szafą ani przez jej wnętrze. Projektanci WE i IS ocenią rozbryzg, wyciek i kondensację oraz dobór obudowy.', 404, 146, 167, 2.4, inter=1.8)
    r.pakapit('Bilans miejsc DIN, pole LZ1 i baterii oraz otwieranie frontów bez zmian względem W6. Do czasu weryfikacji nie zamawiać obudowy ani zabudowy.', 404, 112, 167, 2.4, inter=1.8)
    return r


def access():
    r = sheet(4, 'Dostępy serwisowe i KS1', '1.03    /    fronty otwarte, kosze wyjęte, osłony zdjęte    /    wymiary w mm    /    schemat do weryfikacji branżowej')
    v = lambda b: box(b[1]-S, b[2], b[4]-S, b[5])
    start, end = TOP[1]-S, P.y0-S
    panel(r, 32, 376, 'A    Szafa i przestrzeń pod blatem, 1:20', 166)
    r.rzutnia(28, 173, 172, 196, (950, 1390), 20)
    line(r, -90, 0, end+150, 0, 'A-SCIANA-PRZEKROJ', 40)
    fill(r, box(0, 0, start, H), LINEN)
    fill(r, box(SZ['blenda']+18, BLAT, start-18, H-18), LIGHT)
    for z in [SZ['cokol'], *SZ['polki'], SZ['wieniec']-18, SZ['podzial']-9]:
        fill(r, box(SZ['blenda']+18, z, start-18, z+18), WOOD)
    for q, t in ((TECH['nadstawka'], 'LZ1 / BAT'), (RP, 'RPral')):
        fill(r, box(q[1]-S, q[2], q[4]-S, q[5]), SEA)
        if t == 'RPral':
            for j, zaj in enumerate(P.din[0]):
                z = q[5]-220-j*126
                fill(r, box(q[1]-S+46, z, q[4]-S-46, z+75), LINEN)
                fill(r, box(q[1]-S+46, z, q[1]-S+46+zaj*458/26, z+75), METAL, lw=13)
            label(r, 335, q[5]-81, t, 2.1, bold=True)
        else:
            label(r, 335, (q[2]+q[5])/2, t, 2.1, bold=True)
    fill(r, v(ST['blat']), WOOD)
    fill(r, v(ST['lewy bok']), LINEN)
    co = P.co02
    a, b = co[1]-S, co[4]-S
    fill(r, box(a, co[2], b, co[5]), LIGHT)
    label(r, (a+b)/2, 750, 'CO02   /   LS02', 2, bold=True)
    for z in (370, 570):
        fill(r, box(a+60, z, b-60, z+40), METAL)
        for j in range(12):
            x = a+104+j*59
            line(r, x, z-40, x, z, lw=30)
    label(r, (a+b)/2, 229, '12 obwodów', 1.9)
    fill(r, v(ST['przyłącze PR1']), SEA, 'S-WODKAN')
    label(r, (P.pr1[1]+P.pr1[4])/2-S, 600, 'PR1', 1.9, 90, bold=True)
    label(r, 1180, 1180, 'kosze wyjęte', 2, bold=True)
    measure(r, [0, start, a, b, P.pr1[1]-S, P.pr1[4]-S, end], -230, 0)
    measure(r, [0, BLAT, RP[2], RP[5], 2600, H], -210, 0, True)
    measure(r, [0, co[2], co[5]], end+172, end+18, True)
    # B • przyłącze 1:5, widok po wyjęciu kosza 4
    panel(r, 215, 376, 'B    Woda i gniazda za koszem 4, 1:5', 100)
    o = 4000
    r.rzutnia(211, 212, 108, 155, (o+95, 615), 5)
    txt = lambda x, y, t, h=1.9, w='X-OPISY', g=False, al='MC': r.tekst(t, (x, y), h, 5, al, w, gr=g)
    ya, yb = P.pr1[1], P.pr1[4]
    X = lambda y: o+y-ya
    sz = yb-ya
    fill(r, box(o, Q['z'][0]-30, o+sz, Q['z'][1]), LIGHT)
    line(r, o-60, BLAT-32, o+sz+60, BLAT-32, 'W-ZABUDOWA', 50)
    txt(o+sz/2, BLAT-18, 'spód blatu +868', 1.9)
    for k, t in (('GN3', 'Pralka'), ('GN4', 'Suszarka')):
        y, z = X(PT[k][1]), PT[k][2]
        fill(r, box(y-42, z-42, y+42, z+42), LINEN, 'E-GNIAZDO', 35)
        circle(r, y, z-4, 20, 'E-GNIAZDO', 30)
        txt(y, z+29, k, 1.8, 'E-GNIAZDO')
    fill(r, box(o, Q['polka_z'], o+sz, Q['polka_z']+8), METAL, lw=35)
    txt(o+sz/2, Q['polka_z']-14, 'półka okapowa', 1.8)
    yz, ys = o+48, o+sz-62
    circle(r, yz, Q['zawor_z'], 26, 'S-WODKAN', 40)
    fill(r, box(yz-5, Q['zawor_z']+8, yz+5, Q['zawor_z']+60), JADE, 'S-WODKAN')
    txt(yz, Q['zawor_z']-44, 'zawór 3/4″', 1.8, 'S-WODKAN')
    fill(r, box(ys-34, Q['syfon_z']-150, ys+34, Q['syfon_z']-20), SEA, 'S-WODKAN', 35)
    fill(r, box(ys-22, Q['syfon_z']-20, ys+22, Q['syfon_z']+10), SEA, 'S-WODKAN', 35)
    txt(ys, Q['syfon_z']-90, 'syfon', 1.8, 'S-WODKAN')
    txt(ys, Q['syfon_z']-168, 'DN50 do KA', 1.8, 'S-WODKAN')
    r.wymiary([o, yz, ys, o+sz], Q['z'][0]-62, 5, 'x', Q['z'][0]-30, 'mm')
    r.wymiary([Q['zawor_z'], Q['syfon_z']+10, Q['polka_z'], Q['gniazda_z'], BLAT-32], o-45, 5, 'y', o, 'mm')
    # C • rzut na poziomie koszy 1:20
    panel(r, 330, 376, 'C    Po wyjęciu koszy, 1:20', 62)
    o = 8000
    r.rzutnia(330, 212, 66, 155, (W+500+o, -7320), 20)
    sh = lambda g: affinity.translate(g, o)
    fill(r, sh(rect(ST['szafa RPral'])), LINEN)
    fill(r, sh(box(RP[0], RP[1], RP[3], RP[4])), SEA)
    label(r, (RP[0]+RP[3])/2+o, (RP[1]+RP[4])/2, 'RPral', 1.8, 90, bold=True)
    for f in P.fronts:
        fill(r, sh(f), METAL)
    r.wielokat(sh(rect(ST['blat'])), 'W-FRONTY')
    fill(r, sh(rect(co)), SEA, 'S-WODKAN')
    label(r, (co[0]+co[3])/2+o, (co[1]+co[4])/2, 'CO02', 1.8, 90, bold=True)
    fill(r, sh(rect(P.pr1)), SEA, 'S-WODKAN')
    label(r, (P.pr1[0]+P.pr1[3])/2+o, (P.pr1[1]+P.pr1[4])/2, 'PR1', 1.8, 90, bold=True)
    fill(r, sh(rect(ST['lewy bok'])), LINEN)
    fill(r, sh(rect(A['pralka']['box'])), LIGHT)
    label(r, 12030+o, -7180, 'wolne pole', 1.9, bold=True)
    label(r, 12030+o, -7280, f'{P.blat_dl:.0f} × 600', 1.9)
    line(r, W+o, S, W+o, -5900, 'A-SCIANA-WYKONCZ', 40)
    measure(r, [W+o, W+165+o, TOP[2]+o], -8420, S)
    # D • KS1
    panel(r, 404, 376, 'D    Pion KS1 od strony suszarek', 167)
    o = 12000
    r.pt('Rzut, po lewej strefa suszenia, 1:20', 404, 362, 2.4, gr=True)
    r.rzutnia(400, 286, 172, 72, (o+760, -330), 20)
    d = P.g['R00'].bounds
    line(r, o, -760, o, 0, 'A-SCIANA-WYKONCZ', 40)
    line(r, o, 0, o+965, 0, 'A-SCIANA-WYKONCZ', 40)
    fill(r, box(o, d[1]-N, o+d[2]-W, 0), METAL)
    ks = P.b['instalacje']['piony']['KS1']['rury'][0]
    fill(r, Point(o+ks[0]-W, ks[1]-N).buffer(ks[4]/2), JADE, 'S-KAN')
    rz = K['polki_ks1']['rewizja_ks1']
    fill(r, box(o+rz[0]-W, d[1]-N-18, o+rz[1]-W, d[1]-N), SEA)
    pk = K['polki_ks1']
    fill(r, box(o+pk['x'][0]-W, -pk['glebokosc'], o+pk['x'][1]-W, 0), WOOD)
    fill(r, box(o+pk['szersza']['x0']-W, -pk['szersza']['glebokosc'], o+pk['x'][1]-W, -pk['glebokosc']), WOOD)
    label(r, o+655, -90, 'Półki KS1', 1.9, bold=True)
    b = RACK[0]['zlozona']
    fill(r, box(o, max(b[1]-N, -760), o+b[3]-W, b[4]-N), LINEN, 'W-MEBLE')
    label(r, o+430, -470, 'dostęp z przodu', 2, bold=True)
    label(r, o+430, -570, f'pas {P.strefa[0]:.0f}', 1.9)
    label(r, o+1190, -330, 'dolna suszarka złożona', 1.8)
    label(r, o+1190, -410, f"kończy się na +{RACK[0]['z']-K['suszarki']['zwis']}", 1.8)
    measure(r, [o, o+rz[0]-W, o+rz[1]-W, o+d[2]-W, o+pk['x'][1]-W], 170, 0)
    r.pt('Widok na osłonę pionu ze strefy suszenia, 1:20', 404, 279, 2.4, gr=True)
    o = 16000
    r.rzutnia(400, 176, 172, 98, (o+760, 800), 20)
    line(r, o, 0, o+965, 0, 'A-SCIANA-PRZEKROJ', 40)
    fill(r, box(o, 0, o+340, 1700), METAL)
    r.wielokat(box(o+ks[0]-W-55, 0, o+ks[0]-W+55, 1700), 'S-KAN')
    fill(r, box(o+rz[0]-W, rz[2], o+rz[1]-W, rz[3]), SEA, lw=40)
    label(r, o+(rz[0]+rz[1])/2-W, 300, 'KS1', 1.9, bold=True)
    for z in pk['poziomy'][:3]:
        fill(r, box(o+340, z, o+965, z+30), WOOD)
    label(r, o+1330, 300, 'drzwiczki 220 × 300', 1.9, bold=True)
    label(r, o+1330, 215, 'oś czyszczaka +300', 1.9)
    label(r, o+225, 1200, 'Ø110', 1.9, 90)
    measure(r, [0, rz[2], rz[3], *pk['poziomy'][:3]], o-160, o, True)
    # Opis
    r.tabela(32, 156, [('Co trzeba zrobić', 46), ('Jak dojść', 92), ('Narzędzia', 36)], [
        ('Zakręcić wodę pralki', 'Wyjąć kosz 4, zdjąć małą osłonę na magnesach.', 'brak'),
        ('Wyjąć wtyczkę pralki lub suszarki', 'Jak wyżej. Gniazda opisane, nad półką okapową.', 'brak'),
        ('Wyczyścić syfon', 'Jak wyżej, podstawić miskę.', 'brak'),
        ('Nastawić CO02, odpowietrzyć', 'Wyjąć wszystkie kosze, zdjąć dużą osłonę.', 'klucz do siłowników'),
        ('Obsłużyć RPral', 'Otworzyć środkowe fronty i drzwi stalowe. Kosze zostają.', 'wg WE'),
        ('Wyczyścić pion KS1', 'Złożyć dolną suszarkę, otworzyć drzwiczki w osłonie.', 'kluczyk'),
        ('Zdjąć półki KS1', 'Odkręcić wkręty ukrytych wsporników od spodu.', 'imbus')], 2.15, 1.9, 'DOSTĘP KROK PO KROKU')
    panel(r, 222, 198, 'Ograniczenia', 174)
    y = 187
    for t in ('Pole pod blatem ma 868 wysokości w świetle. Przy rozdzielaczu pracuje się na kolanach, jak w W6.',
              'CO02 przesunięto o 350 w stronę szafy. Długości 12 pętli i doprowadzeń, spadki ciśnienia oraz nastawy trzeba przeliczyć. Osłona sięga od szafy do przyłącza.',
              'Odejście DN50 od syfonu schodzi do kolektora KA Ø110. Według rysunku WK-01 biegnie on pod posadzką ok. 130 od ściany SW09. Położenie sprawdzić przed wylaniem posadzki.',
              'Zawór wody pralki i suszarki jest widoczny dopiero po wyjęciu kosza. Przy dłuższym wyjeździe zakręcać główny zawór lub użyć odcięcia z czujnika zalania ZA01.'):
        y = r.pakapit(t, 222, y, 172, 2.35, inter=1.7)-3
    panel(r, 222, 112, 'Zgodność z W6', 174)
    r.pakapit('RPral, jej stelaż, drzwiczki i fronty szafy są w tym samym miejscu. Usunięto obudowę R07 i R08 przy oknie, bo przyłącze PR1 nie jest już pod oknem, a czyszczak KS1 ma własne drzwiczki.', 222, 101, 172, 2.35, inter=1.7)
    return r


# Punkty bez zmian dostają tylko opis, przesunięte mają współrzędne z w7.yaml.
OPISY = [
    ('GN3', 'E-GNIAZDO', 'Pralka, IP44, RPral-Q05'), ('GN4', 'E-GNIAZDO', 'Suszarka, IP44, RPral-Q06'), ('GN5', 'E-GNIAZDO', 'Nad blatem, RPral-Q07'),
    ('GN6', 'E-GNIAZDO', 'Stacja parowa, podwójne, RPral-Q07'), ('GN54', 'E-GNIAZDO', 'Gospodarcze, RPral-Q07'),
    ('Pr1a', 'O-OPRAWA', 'Oprawa sufitowa, IO1.DO05'), ('Pr1b', 'O-OPRAWA', 'Oprawa sufitowa, IO1.DO05'),
    ('Pr-LED1', 'O-LED', 'Pod szafką otwartą, na blat'), ('Pr-LED2', 'O-LED', 'Pod półką +2260, na suszarki'),
    ('KL-1.03', 'E-STEROWANIE', 'Przycisk przy drzwiach, ramka z TS03 i TH01'), ('TS03', 'T-AUTOMATYKA', 'Czujnik temperatury, strefa Z6'), ('TH01', 'T-AUTOMATYKA', 'Wilgotność i temperatura, BOOST'),
    ('CZ1', 'T-AUTOMATYKA', 'Czujnik obecności'), ('TP07', 'T-AUTOMATYKA', 'Czujnik podłogowy'), ('ZA01', 'T-SSWIN', 'Zalanie pod pralką'), ('KT02', 'T-SSWIN', 'Kontaktron okna'),
    ('LS02', 'T-AUTOMATYKA', 'Listwa siłowników'), ('C430', 'T-AUTOMATYKA', 'RS-485 do LS02'),
    ('CO02', 'S-WODKAN', 'Rozdzielacz, 12 obwodów'), ('PR1', 'S-WODKAN', 'Pralka i skropliny, ZW + DN50'), ('WP1', 'S-WODKAN', 'Wpust HL510NPr'), ('W-1.03', 'S-WENTYLACJA', 'Wywiew 50 m³/h')]


def stare(k):
    if k == 'Pr-LED1':
        return P.points['Pr-LED'][2:5]
    if k in P.points:
        return P.points[k][2:5]
    if k in ('PR1', 'WP1'):
        return [*P.water[k]['xy'], P.water[k]['h']]
    if k == 'W-1.03':
        return [*P.vent['xy'], H]
    return None


def points():
    r = sheet(7, 'Punkty instalacyjne', '1.03    /    współrzędne w układzie domu, mm    /    zmiany względem W6 wyróżnione w tabeli    /    do projektu WE i IS, nie do wykonania')
    panel(r, 33, 376, 'A    Rzut, 1:20', 166)
    r.rzutnia(27, 121, 178, 246, (12650, -6540), 20)
    shell(r, 0)
    for k, c in (('szafa RPral', LINEN), ('blat', WOOD), ('lewy bok', LINEN), ('prawy bok', LINEN), ('osłona KS1', METAL), ('półka KS1 1', WOOD), ('półka KS1 5', WOOD)):
        fill(r, rect(ST[k]), c)
    fill(r, rect(A['pralka']['box']), LIGHT, 'W-MEBLE')
    for k in ('CO02', 'przyłącze PR1'):
        fill(r, rect(ST[k]), SEA, 'S-WODKAN')
    r.wielokat(box(RP[0], RP[1], RP[3], RP[4]), 'E-GNIAZDO')
    label(r, (RP[0]+RP[3])/2, (RP[1]+RP[4])/2, 'RPral', 1.9, 90)
    for q in RACK[:1]:
        r.wielokat(rect(q['otwarta']), 'W-FRONTY')
    nowe = {k: (PT.get(k) or stare(k)) for k, *_ in OPISY}
    # Etykiety odsunięte ręcznie tam, gdzie punkty są blisko siebie.
    odn = {'GN3': (760, -95), 'GN4': (760, 5), 'PR1': (720, -40), 'GN5': (-1, 0), 'LS02': None, 'C430': None, 'CO02': (690, 0), 'Pr-LED1': (0, 0), 'Pr-LED2': (0, 0),
           'TS03': None, 'TH01': None, 'GN6': (-190, 0), 'GN54': (-190, 0), 'KL-1.03': (30, 125), 'KT02': (260, 60), 'ZA01': (0, -110)}
    for k, lay, _ in OPISY:
        x, y = nowe[k][:2]
        if k.startswith('Pr-LED'):
            d = 300 if k.endswith('1') else 380
            line(r, x, y-d, x, y+d, lay, 50)
            label(r, x+105, y, k, 1.8, 90, lay, True)
            continue
        if odn.get(k, 0) is None or k == 'GN5':
            continue
        circle(r, x, y+(60 if k == 'KT02' else 0), 65 if lay.startswith('S-') else 45, lay, 30)
        if k.startswith('Pr1'):
            for s in (-1, 1):
                line(r, x-32, y+s*32, x+32, y-s*32, lay)
        ox, oy = odn.get(k) or (190, 0)
        if abs(ox) > 250:
            line(r, x+50, y, x+ox-85, y+oy, lay)
        label(r, x+ox, y+oy, k, 1.8, layer=lay, bold=True)
    measure(r, [S, PT['CO02'][1], PT['GN3'][1], PT['GN4'][1], P.yp, N], 11360, 11540, True)
    measure(r, [S, P.points['GN54'][3], PT['GN6'][1], N], 14070, 13900, True)
    measure(r, [W, P.water['WP1']['xy'][0], P.points['Pr1a'][2], E], -4420, -4660)
    # B • ściana zachodnia z wysokościami
    panel(r, 215, 376, 'B    Ściana zachodnia, 1:20', 176)
    o = 30000
    X = lambda y: o+y-S
    L = N-S
    r.rzutnia(209, 205, 188, 162, (o+L/2, 1400), 20)
    r.wielokat(box(o, 0, o+L, H), 'A-SCIANA-WYKONCZ')
    line(r, o-60, 0, o+L+60, 0, 'A-SCIANA-PRZEKROJ', 50)
    for k, c in (('szafa RPral', LINEN), ('blat', WOOD), ('szafka otwarta', LIGHT), ('zsyp', LINEN), ('lewy bok', LINEN), ('prawy bok', LINEN), ('szafka górna', LINEN), ('osłona KS1', METAL), ('półka nad suszarkami', WOOD)):
        b = ST[k]
        fill(r, box(X(b[1]), b[2], X(b[4]), b[5]), c)
    for k in ('pralka', 'suszarka'):
        b = A[k]['box']
        r.wielokat(box(X(b[1]), b[2], X(b[4]), b[5]), 'W-FRONTY')
    for q in RACK:
        b = q['zlozona']
        r.wielokat(box(X(b[1]), b[2], X(b[4]), b[5]), 'W-FRONTY')
    for k in ('CO02', 'przyłącze PR1'):
        b = ST[k]
        fill(r, box(X(b[1]), b[2], X(b[4]), b[5]), SEA, 'S-WODKAN')
    fill(r, box(X(RP[1]), RP[2], X(RP[4]), RP[5]), SEA, 'E-GNIAZDO')
    label(r, X((RP[1]+RP[4])/2), 1600, 'RPral', 2.1, bold=True)
    label(r, X(-7220), 560, 'CO02   /   LS02', 1.9, layer='S-WODKAN', bold=True)
    for k in ('GN3', 'GN4', 'GN5'):
        circle(r, X(PT[k][1]), PT[k][2], 36, 'E-GNIAZDO', 35)
    label(r, X(PT['GN5'][1])-135, PT['GN5'][2], 'GN5', 1.8, layer='E-GNIAZDO')
    circle(r, X(PT['PR1'][1]), PT['PR1'][2], 36, 'S-WODKAN', 35)
    xx = X(P.os)
    for (k, z, zz, lay) in (('GN3, GN4', PT['GN4'][2], 760, 'E-GNIAZDO'), ('PR1', PT['PR1'][2], 600, 'S-WODKAN')):
        line(r, X(PT['GN4'][1])+38, z, xx-165, zz, lay)
        label(r, xx, zz, f'{k}  +{z}', 1.9, layer=lay, bold=True)
    for k, d in (('Pr-LED1', 300), ('Pr-LED2', 380)):
        line(r, X(PT[k][1])-d, PT[k][2], X(PT[k][1])+d, PT[k][2], 'O-LED', 60)
        label(r, X(PT[k][1]), PT[k][2]-95, f'{k}  +{PT[k][2]}', 1.8, layer='O-LED', bold=True)
    measure(r, [o, X(TOP[1]), X(PT['CO02'][1]), X(PT['GN3'][1]), X(PT['GN4'][1]), X(P.yp), o+L], -170, 0)
    measure(r, [0, PT['PR1'][2], PT['GN3'][2], PT['GN5'][2], PT['Pr-LED1'][2], PT['Pr-LED2'][2], H], o-130, o, True)
    # Tabela punktów
    fmt = lambda q: ', '.join(f'{v:.0f}'.replace('-', '−') for v in q)
    rows = []
    for k, lay, op in OPISY:
        st = stare(k)
        zm = 'nowy' if st is None else 'bez zmian' if [round(v) for v in st] == [round(v) for v in nowe[k]] else fmt(st)
        rows.append((k, op, fmt(nowe[k]), zm))
    y = r.tabela(404, 376, [('Punkt', 20), ('Funkcja', 62), ('X, Y, Z w W7', 44), ('Było w W6', 44)], rows, 2, 1.45, 'WYKAZ PUNKTÓW')
    print('tabela punktów do y =', round(y))
    panel(r, 215, 188, 'Zmiany dla elektryki', 176)
    yy = 177
    for t in ('GN3 i GN4 przechodzą pod blat za kosz 4. Osobne obwody, RCBO, IP44. Puszki poza osią zaworu i nad półką okapową.',
              'GN6 przesunięte do stacji parowej obok okna, wyżej niż deska. GN5 odsunięte od boku słupka.',
              'Pr-LED dzieli się na dwa odcinki: nad blatem 600 i nad suszarkami 760. Wspólny obwód Q01 i wyjście IO1.DO05, zasilacz lokalny do doboru.',
              'Przewody do LS02 i C430 wydłużają się lub skracają razem z CO02. Przepust z RPral poza strefą armatury.'):
        yy = r.pakapit(t, 215, yy, 174, 2.3, inter=1.65)-2.6
    panel(r, 215, 112, 'Zmiany dla instalacji sanitarnych', 176)
    yy = 101
    for t in ('CO02: oś Y z −6870 na −7220. Przeliczyć dojścia 12 pętli i nastawy.',
              'PR1: spod okna pod blat. Zimna woda przez SW09 od strony wiatrołapu, jak w WK-01, odpływ DN50 do kolektora KA pod posadzką.',
              'Rury ogrzewania ułożyć także pod słupkiem i zabudową, ominąć tylko odejście DN50 i wpust. Posadzka pod słupkiem pozioma.'):
        yy = r.pakapit(t, 215, yy, 174, 2.3, inter=1.65)-2.6
    r.pt('Zmiany nie są jeszcze wpisane do bazy domu ani do arkuszy IE i IS.', 215, 48, 2.3, gr=True)
    return r
