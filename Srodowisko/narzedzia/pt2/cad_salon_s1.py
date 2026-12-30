"""1.09 Salon S1, etap 2 • DXF do druku przez CADCraft, A2, fit=false.
01 rzut 1:20 z przejściami i nakładką punktów, 02 ściana TV i narożnik kominka 1:20, 03 warianty i trzy sofy 1:50."""
import sys
import json
import math
from types import SimpleNamespace

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union

from cad_pralnia_funkcja import INK, LIGHT, LINEN, WOOD, panel
from bagnowka.cad import Rys
from kontrola_rysunkow import sprawdz
from salon_s1 import DATA, ROOT, Salon, read

OUT = ROOT/'Srodowisko/_build/S1'
SA = Salon()
C = SA.c
A = SA.arch
SL, EL, NL = SA.s, SA.e, SA.n
WL = A['sciany']['SZ5']['rdzen'][0][2]+15          # lico ściany SZ5 w salonie (poligon ma wnękę do x 9005)
MUR = (224, 224, 220)
TKANINA = (231, 226, 216)
SPIEK = (238, 235, 228)
SCIANA = (246, 244, 238)
DYWAN = (247, 243, 236)
ZIELEN = (150, 182, 150)
OGIEN = (196, 120, 70)
CIEMNY = (70, 74, 78)
NAZWY = {'F-1.09-01': 'F-1.09_01_S1_Rzut', 'F-1.09-02': 'F-1.09_02_S1_Sciana_TV_i_kominek', 'F-1.09-03': 'F-1.09_03_S1_Warianty_i_sofy'}


def sheet(i, title, caption, skala='1:20'):
    pr = read(DATA/'projekt.yaml')
    pr['projekt'].update(rewizja='S1', data='2026-12-29' if i == 1 else '2026-12-28' if i == 2 else C['data'])
    return Rys('A2', f'F-1.09-0{i}', 'Salon S1   /   '+title, caption, 'Wnętrza   /   funkcja', skala,
               SimpleNamespace(pr=pr), stadium='Etap 2, koncepcja do akceptacji — nie do realizacji')


def mm(v):
    return f'{v:.0f}'


def pl(v, q=2):
    return f'{v:.{q}f}'.replace('.', ',')


class D:
    """Rysowanie w modelu z przesunięciem (dx, dy) i skalą pisma sc."""

    def __init__(s, r, dx=0, dy=0, sc=20):
        s.r, s.dx, s.dy, s.sc = r, dx, dy, sc

    def g(s, geom):
        return affinity.translate(geom, s.dx, s.dy)

    def p(s, x, y):
        return (x+s.dx, y+s.dy)

    def fill(s, geom, rgb, lay='W-MEBLE', lw=25):
        geom = s.g(geom)
        s.r.wypelnij(geom, rgb)
        s.r.wielokat(geom, lay, lineweight=lw)

    def poly(s, geom, lay, lw=18, **k):
        s.r.wielokat(s.g(geom), lay, lineweight=lw, **k)

    def line(s, a, b, lay='W-MEBLE', lw=18, **k):
        s.r.linia(s.p(*a), s.p(*b), lay, lineweight=lw, **k)

    def pline(s, pts, lay='W-MEBLE', lw=18, zam=False, **k):
        s.r.lam([s.p(*q) for q in pts], lay, zam, lineweight=lw, **k)

    def circ(s, x, y, rad, lay='W-MEBLE', lw=18):
        s.r.m.add_circle(s.p(x, y), rad, dxfattribs={'layer': lay, 'lineweight': lw})

    def arc(s, x, y, rad, a0, a1, lay='A-OTWIERANIE'):
        s.r.m.add_arc(s.p(x, y), rad, a0, a1, dxfattribs={'layer': lay})

    def t(s, x, y, txt, h=2.0, rot=0, lay='X-OPISY', b=False, al='MC', tlo=False):
        s.r.tekst(txt, s.p(x, y), h, s.sc, al, lay, gr=b, rot=rot, tlo=tlo)

    def dim(s, vals, base, kier='x', ref=None):
        if kier == 'x':
            s.r.wymiary([v+s.dx for v in vals], base+s.dy, s.sc, 'x', None if ref is None else ref+s.dy, 'mm')
        else:
            s.r.wymiary([v+s.dy for v in vals], base+s.dx, s.sc, 'y', None if ref is None else ref+s.dx, 'mm')


# ------------------------------------------------------------------ elementy
def obla(g, r=60):
    """Zaokrąglenie wypukłych naroży bryły tapicerowanej."""
    return g.buffer(-r, join_style='round').buffer(r, join_style='round')


def sciany(d, widok):
    for k, w in A['sciany'].items():
        for key, mat in (('rdzen', 'SILIKAT'), ('ociep', 'EPS')):
            for rect in w.get(key, []):
                g = box(*rect).intersection(widok)
                if g.area < 100:
                    continue
                d.fill(g, MUR if key == 'rdzen' else (240, 240, 236), 'A-SCIANA-PRZEKROJ', 40 if key == 'rdzen' else 18)
                d.r.kreskuj(d.g(g), mat, d.sc)
    d.poly(SA.poly.union(SA.jad).intersection(widok), 'A-SCIANA-WYKONCZ', 25)


def okna(d, widok, opis=True):
    o = SA.okno
    x0, y0, x1, y1 = o['rect']
    xs = x0+(x1-x0)*o['podzial'][0]
    d.fill(box(x0, y0, x1, y1), LIGHT, 'A-STOLARKA')
    for y in (y0+100, y0+150):
        d.line((x0, y), (x1, y), 'A-STOLARKA', 18)
    d.line((xs, y0), (xs, y1), 'A-STOLARKA', 35)
    z = C['drzwi_ru']
    hx, hy = z['zawias']
    d.fill(box(hx, hy, hx+44, hy+z['szer']), LINEN, 'A-STOLARKA', 25)
    d.arc(hx, hy, z['szer'], 0, 90)
    if opis:
        d.t((x0+xs)/2, y0-150, f"O5   /   FIX {mm(xs-x0)}", 2.0, b=True)
        d.t((xs+x1)/2, y0-150, f"RU {mm(x1-xs)}", 2.0, b=True)
    o6 = box(*[SA.okno_jad['rect'][i] for i in (0, 1, 2, 3)]).intersection(widok)
    if o6.area:
        d.fill(o6, LIGHT, 'A-STOLARKA')


def kominek(d, opis=True, strefa=True):
    k = SA.kominek
    d.fill(box(*k['zabudowa']), SPIEK, 'W-ZABUDOWA', 35)
    x0, y0, x1, y1 = k['wklad']['rect']
    d.fill(box(x0, y0, x1, y1), CIEMNY, 'W-AGD', 25)
    d.fill(box(x0+120, y0+120, x1-150, y1-120), OGIEN, 'W-AGD', 13)
    d.line((x0, y0+20), (x1, y0+20), 'A-STOLARKA', 50)
    d.line((x0+20, y0), (x0+20, y1), 'A-STOLARKA', 50)
    d.fill(box(*k['drewno']['rect']), WOOD, 'W-ZABUDOWA', 18)
    d.poly(box(*k['schowek']['rect']), 'W-FRONTY', 18)
    d.line((x0, y0+k['wneka']['gl']), (k['zabudowa'][2], y0+k['wneka']['gl']), 'O-LED', 25, linetype='KRESKOWA')
    d.line((x0+k['wneka']['gl'], y0+k['wneka']['gl']), (x0+k['wneka']['gl'], k['zabudowa'][3]), 'O-LED', 25, linetype='KRESKOWA')
    cx, cy = k['czopuch']['os']
    d.circ(cx, cy, 75, 'A-NAD', 18)
    if strefa:
        S, W = SA.strefa_kominka()
        d.poly(S, 'K-STREFA', 13)
    if opis:
        d.t((x0+x1)/2, -12200, 'Wkład', 1.9, b=True, lay='X-OPISY')
        d.t((x0+x1)/2, -12330, 'szyba S + W', 1.8)
        q = k['drewno']['rect']
        d.t((q[0]+q[2])/2, (q[1]+q[3])/2, 'Drewno', 1.8, b=True)
        d.t(12560, -11950, 'Kominek zaoblony R80, kafelki zellige/kit-kat (P-334)', 1.8, b=True)


def karnisz(d, opis=True, zasuniete=False):
    k = SA.karnisz
    x0, y0, x1, y1 = k['rect']
    d.poly(box(x0, y0, x1, y1), 'A-NAD', 13)
    z = k['zaslona']
    yc = (y0+y1)/2
    if zasuniete:
        pts = [(x, yc+(35 if i % 2 else -35)) for i, x in enumerate(range(z['od'], z['do']+1, 70))]
        d.pline(pts, 'W-MEBLE', 25)
    else:
        for a, b in ((z['od'], z['od']+z['pakiet_l']), (z['do']-z['pakiet_p'], z['do'])):
            pts = [(x, yc+(40 if i % 2 else -40)) for i, x in enumerate(range(int(a), int(b)+1, 40))]
            d.pline(pts, 'W-MEBLE', 25)
    d.line((x0, y0+25), (x1, y0+25), 'O-LED', 35)
    if opis:
        d.t((x0+x1)/2+600, yc, 'Karnisz z LED S3, napęd N6, zasłona Wave', 1.8, lay='X-OPISY')


def sofa(d, model=None, opis=True):
    """Sofa wybrana (s1.yaml → sofa) z modułami, oparciem i podłokietnikiem; w porównaniu inne modele w tym samym miejscu."""
    s = dict(C['sofa'])
    kod = model['kod'] if model else s['model']
    if model:
        dl, wys, gl = model['wym']
        s = dict(s, y=[s['y'][0], s['y'][0]+dl], glebokosc=gl, otomana=bool(wys), szezlong={'dl': wys or gl, 'szer': model['otomana'] or 1})
    x0, (y0, y1) = s['plecy_x'], s['y']
    gl, sz = s['glebokosc'], s['szezlong']
    ot = s.get('otomana', True) and sz['dl'] > gl
    g = obla(unary_union([box(x0, y0, x0+gl, y1)] + ([box(x0, y0, x0+sz['dl'], y0+sz['szer'])] if ot else [])), 90 if kod != 'SOFIA' else 140)
    d.fill(g, TKANINA, 'W-MEBLE', 35)
    oparcie = 250 if kod == 'SOFIA' else 200 if gl < 1100 else 260
    d.fill(obla(box(x0, y0+40, x0+oparcie, y1-40), 60), (222, 216, 204), 'W-MEBLE', 18)
    if ot:
        d.line((x0+oparcie, y0+sz['szer']), (x0+sz['dl']-120, y0+sz['szer']), 'W-MEBLE', 13)
    bok = 210 if kod == 'SOFIA' else 250 if kod == 'SAGA' else 180
    d.fill(obla(box(x0+oparcie, y1-bok, x0+gl-40, y1-30), 80), (222, 216, 204), 'W-MEBLE', 18)
    if kod == 'SOFIA' and not model:
        yy = y0
        for m_ in s['moduly'][:-1]:                                   # styki modułów: szezlong | środkowy | z podłokietnikiem
            yy += m_
            d.line((x0+oparcie, yy), (x0+gl-60, yy), 'W-MEBLE', 13)
        n, yy = 0, y0
    else:
        yy = y0+(sz['szer'] if ot else 0)
        n = 3 if (y1-bok-yy) < 2300 else 4
        for i in range(1, n):
            y = yy+(y1-bok-yy)*i/n
            d.line((x0+oparcie, y), (x0+gl-60, y), 'W-MEBLE', 13)
    if kod == 'SAGA':
        for i in range(n):
            y = yy+(y1-bok-yy)*(i+.5)/n
            d.fill(obla(box(x0+20, y-250, x0+150, y+250), 40), (210, 203, 190), 'W-MEBLE', 13)
    if kod == 'SOFIA' and SA.podnozek is not None and (not model or model['kod'] == 'SOFIA'):
        d.fill(SA.podnozek, TKANINA, 'W-MEBLE', 35)
        d.poly(SA.podnozek.buffer(-60), 'W-MEBLE', 13)
        if opis:
            c = SA.podnozek.centroid
            d.t(c.x, c.y, 'Puf Sofia', 1.8, 90, b=True)
    if opis:
        nazwa = model['model'] if model else {'SOFIA': 'Sofa Sofia z szezlongiem  340 × 103', 'SAGA': 'Sofa Saga  317 × 167'}.get(kod, kod)
        d.t(x0+gl/2+60, (y0+y1)/2-150, nazwa, 2.0, 90, b=True)


def fotelik(d, xy=None, opis=True):
    f = C['fotelik']
    x, y = xy or f['xy']
    k = SA.kat_fotela if xy is None else math.degrees(math.atan2(C['tv']['os_y']-y, EL-900-x))+90
    g = obla(SA.prostokat((x, y), f['wym'][0], f['wym'][1]), 140)      # ten sam obrys co w kontroli (salon_s1.fotelik)
    oparcie = obla(box(x-f['wym'][0]/2+30, y+f['wym'][1]/2-190, x+f['wym'][0]/2-30, y+f['wym'][1]/2-20), 80)
    d.fill(affinity.rotate(g, k, origin=(x, y)), TKANINA, 'W-MEBLE', 35)
    d.fill(affinity.rotate(oparcie, k, origin=(x, y)), (222, 216, 204), 'W-MEBLE', 18)
    if opis:
        d.t(x, y-40, 'Fotelik', 1.8, b=True)


def pufa(d, xy=None, opis=True):
    p = C['pufa']
    x, y = xy or p['xy']
    d.fill(Point(x, y).buffer(p['d']/2, 48), TKANINA, 'W-MEBLE', 35)
    d.circ(x, y, p['d']/2-60, 'W-MEBLE', 13)
    if opis:
        d.t(x, y, 'Pufa', 1.8, b=True)


def stolik(d, opis=True):
    d.fill(SA.stolik, WOOD, 'W-MEBLE', 35)
    x, y = C['stolik']['xy']
    d.poly(affinity.scale(SA.stolik, .82, .88), 'W-MEBLE', 13)
    if opis:
        d.t(x+60, y+330, 'Stolik dąb', 1.8, 90, b=True)
        d.t(x+60, y-330, '1150 × 650', 1.8, 90)


def dywan(d):
    x, y = C['dywan']['x'], C['dywan']['y']
    d.fill(box(x[0], y[0], x[1], y[1]), DYWAN, 'W-MEBLE', 13)


def strefa_tv(d, opis=True, punkty=True):
    p, r, t = C['panel_tv'], C['rtv'], C['tv']
    x = EL-r['gl']
    d.fill(box(x, r['y'][0], EL, r['y'][1]), WOOD, 'W-ZABUDOWA', 35)
    d.line((EL-r['tyl'],r['y'][0]),(EL-r['tyl'],r['y'][1]),'A-NAD',13)
    for i in range(1, r['moduly']):
        y = r['y'][0]+(r['y'][1]-r['y'][0])*i/r['moduly']
        d.line((x, y), (EL, y), 'W-FRONTY', 13)
    d.fill(box(EL-p['gl'], p['y'][0], EL, p['y'][1]), SCIANA, 'W-ZABUDOWA', 18)
    tw = t['wym']
    d.fill(box(EL-p['gl']-tw[2], t['os_y']-tw[0]/2, EL-p['gl'], t['os_y']+tw[0]/2), INK, 'W-AGD', 25)
    for g in SA.kolumny:
        d.fill(obla(g, 40), CIEMNY, 'W-MEBLE', 25)
    fx, fy = C['fikus']['xy']
    d.fill(Point(fx, fy).buffer(C['fikus']['donica'][0]/2, 48), (205, 196, 182), 'W-MEBLE', 25)
    for a in range(0, 360, 40):
        q = affinity.rotate(affinity.scale(Point(fx+C['fikus']['r']*.55, fy).buffer(1, 16), 150, 70), a, origin=(fx, fy))
        d.poly(q, 'W-MEBLE', 13)
    if opis:
        d.t(x+85, r['y'][0]+420, 'Szafka RTV  dąb', 1.9, 90, b=True)
        d.t(x+205, r['y'][0]+420, f"{mm(r['y'][1]-r['y'][0])} × {r['gl']} × {r['h']-r['spod']}", 1.8, 90)
        d.t(x-150, r['y'][1]-560, 'TV 100″ na panelu', 1.9, 90, b=True)
        for g, n in zip(SA.kolumny, ('P', 'L')):
            c = g.centroid
            d.t(c.x-310, c.y+(70 if n == 'P' else 0), f"Kolumna {n}{', KG2' if n == 'P' else ', KG1'}" if punkty else f'Kolumna {n}', 1.8, 90, b=True)
        d.t(fx-420, fy+20, 'Fikus', 1.8, 90, b=True)


def jadalnia(d, widok, swieta=False):
    e = SA.wyp['J-STOL']
    x, y = e['xy']
    w, g, _ = SA.kat[e['typ']]['wym']
    if swieta:
        stol, kr = SA.stol_swieta
    else:
        stol = box(x-w/2, y-g/2, x+w/2, y+g/2)
        kw, kd, _ = SA.kat['MEB-KRZ-JENNA']['wym']
        kr = [box(cx-kw/2, cy-kd/2, cx+kw/2, cy+kd/2) for cx in (7500, 8250, 9000) for cy in (-10880, -12340)]
    for q in [stol]+list(kr):
        q = q.intersection(widok)
        if q.area:
            d.fill(q, (240, 238, 232), 'A-PODKLAD', 13)


def osoby(d, wzrok=True):
    """Oczy pięciu osób i linie wzroku na środek ekranu, kąt widzenia ze środka sofy."""
    tx, ty, _ = SA.tv_srodek
    w = C['tv']['wym'][0]
    for n, (x, y, z) in SA.miejsca():
        d.circ(x, y, 95, 'K-STREFA', 25)
        if wzrok:
            d.line((x+95, y+(ty-y)*95/max(1, tx-x)), (tx, ty), 'K-STREFA', 13)
    x, y, _ = min(SA.miejsca(), key=lambda q: abs(q[1][1]-ty))[1]      # klin pola widzenia z miejsca na osi ekranu
    for s in (-1, 1):
        d.line((x, y), (tx, ty+s*w/2), 'K-STREFA', 18)


def punkty(d, opis=True):
    """Nakładka koordynacyjna: punkty salonu z bazy domu na warstwach branżowych."""
    pk = json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
    war = {'L': 'O-OPRAWA', 'G': 'E-GNIAZDO', 'K': 'E-STEROWANIE', 'H': 'T-AUTOMATYKA', 'T': 'T-SSWIN'}
    out = []
    for k, v in pk.items():
        if v[0] != '1.09':
            continue
        lay = war[v[1]]
        if k in ('S3', 'S4'):
            lay = 'O-LED'
        if k.startswith(('LAN', 'HD', 'KG', 'CAM')):
            lay = 'T-AUTOMATYKA' if not k.startswith('LAN') else 'T-LAN'
        x, y = v[2], v[3]
        if k in ('S3', 'S4', 'CAM05', 'AP04', 'KT08', 'N5', 'N6', 'GN85'):
            continue                                       # w maskownicy, na oknie lub na zewnątrz
        out.append((k, x, y, lay))
        if lay == 'O-OPRAWA':
            d.circ(x, y, 90, lay, 35)
            d.line((x-90, y-90), (x+90, y+90), lay, 25)
            d.line((x-90, y+90), (x+90, y-90), lay, 25)
        else:
            d.fill(box(x-55, y-55, x+55, y+55), (255, 255, 255), lay, 35)
    from salon_kontrola import nawiewy
    for nk,(nx,ny) in nawiewy().items():
        d.circ(nx,ny,110,'S-WENTYLACJA',35)
        d.t(nx,ny+180,nk,1.8,lay='S-WENTYLACJA')
    d.line((EL-25,C['panel_tv']['y'][0]+60),(EL-25,C['panel_tv']['y'][1]-60),'O-LED',35)
    return out


def etykiety_punktow(d, pts):
    """Etykiety punktów: przesunięcia dobrane ręcznie do układu S1."""
    off = {'S1a': (0, 170), 'S1b': (0, -170), 'S1c': (0, 170), 'S1d': (0, 170), 'KL24': (220, 105), 
           'GN14': (-280, 0), 'GN15': (-280, -120), 'GN16': (220, -60), 'GN59': (230, 0), 'TS08': (255, 5),
           'TK01': (0, 170), 'PIR03': (-220, 60), 'DET06': (-250, 0), 'DET14': (225, 235), 'LAN03': (-280, 30), 'HD02': (-245, 60),
           'KG1': (-240, 0), 'KG2': (-240, 0)}
    for k, x, y, lay in pts:
        if k in ('KG1', 'KG2'):
            continue                                   # opisane przy kolumnach
        ox, oy = off.get(k, (0, 160))
        d.t(x+ox, y+oy, k, 1.8, lay=lay, b=True)


def rzut_bazowy(d, widok, wariant='fotelik', choinka=None, swieta=False, model=None, opisy=True, zasuniete=False):
    sciany(d, widok)
    okna(d, widok, opisy)
    jadalnia(d, widok, swieta)
    dywan(d)
    karnisz(d, opisy, zasuniete)
    kominek(d, opisy)
    strefa_tv(d, opisy)
    sofa(d, model, opisy)
    stolik(d, opisy)
    if wariant == 'fotelik':
        xy = C['fotelik']['swieta_xy'] if choinka == 'B' else None
        fotelik(d, xy, opisy)
    elif wariant == 'pufa':
        pufa(d, None, opisy)
    if choinka:
        c = C['choinki'][choinka]
        x, y = c['xy']
        d.fill(Point(x, y).buffer(c['d']/2, 48), ZIELEN, 'W-MEBLE', 25)
        for a in range(0, 360, 30):
            d.line((x, y), (x+c['d']/2*.8*math.cos(math.radians(a)), y+c['d']/2*.8*math.sin(math.radians(a))), 'W-MEBLE', 13)
        d.circ(x, y, 150, 'W-MEBLE', 25)


def droga(d, pts, txt, at, rot=0):
    d.pline(pts, 'K-STREFA', 35)
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    a = math.atan2(y1-y0, x1-x0)
    for s in (-1, 1):
        d.line((x1, y1), (x1-140*math.cos(a+s*.4), y1-140*math.sin(a+s*.4)), 'K-STREFA', 35)
    d.t(at[0], at[1], txt, 2.0, rot, b=True, tlo=True)


def odstep(d, a, b, txt=None, dx=0, dy=0, rot=None, h=2.0):
    """Wymiar między dwiema bryłami po najkrótszej linii, liczba obok."""
    p, q = nearest_points(a, b)
    d.line((p.x, p.y), (q.x, q.y), 'X-WYMIARY', 18)
    for c in (p, q):
        d.circ(c.x, c.y, 22, 'X-WYMIARY', 25)
    ang = math.degrees(math.atan2(q.y-p.y, q.x-p.x))
    if rot is None:
        rot = ang if -90 < ang <= 90 else ang-180
    d.t((p.x+q.x)/2+dx, (p.y+q.y)/2+dy, txt or mm(p.distance(q)), h, rot, b=True, tlo=True)


# ------------------------------------------------------------------ arkusz 01
def rzut():
    r = sheet(1, 'Rzut, przejścia i punkty instalacji', '1.09    /    sofa Sofia z pufem, fotelik, TV 100″    /    rzut 1:20    /    wymiary w mm')
    widok = box(8640, -18040, 13900, -11560)
    r.rzutnia(24, 60, (widok.bounds[2]-widok.bounds[0])/20, (widok.bounds[3]-widok.bounds[1])/20,
              ((widok.bounds[0]+widok.bounds[2])/2, (widok.bounds[1]+widok.bounds[3])/2), 20)
    d = D(r)
    rzut_bazowy(d, widok)
    d.line((WL, A['posadzki']['P2']['granica_y']), (11540, A['posadzki']['P2']['granica_y']), 'A-POSADZKA', 25)
    d.t(11400, A['posadzki']['P2']['granica_y']+100, 'P1', 1.8, b=True)
    d.t(11400, A['posadzki']['P2']['granica_y']-100, 'P2', 1.8, b=True)
    r.pt('Posadzki: P1 gres wielkoformatowy (jadalnia i pas przed kominkiem), P2 deska dąb (salon). Granica y −13 200 wg architektura.yaml.', 60, 19, 2.0)
    osoby(d)
    pts = punkty(d)
    etykiety_punktow(d, pts)
    p = SA.przeszkody()
    sc = {q['nazwa']: q['mm'] for q in SA.scenariusze()}
    droga(d, [(10850, -12150), (11150, -13250), (12250, -13800), (12380, -14800), (12380, -16950)],
          f"jadalnia → taras  {sc['jadalnia – drzwi tarasowe']}", (12640, -15520), 90)
    droga(d, [(10700,-12150),(11080,-13040),(11060,-13600),(10600,-13950),(10570,-14300)], f"do sofy  {sc['jadalnia – miejsce 1 na sofie']}", (10280, -12450), 0)
    odstep(d, p['fotelik'], p['kominek'], dx=-60, dy=60)
    S, W = SA.strefa_kominka()
    d.t((S.bounds[0]+S.bounds[2])/2, S.bounds[1]+120, f"strefa przed szybą {C['kominek_strefa']}", 1.8)
    tx, ty, _ = SA.tv_srodek
    sr = min(SA.film(), key=lambda q: q['kat'])
    d.t(11900, ty-190, f"oko – ekran {pl(sr['odl']/1000)} m   /   {sr['fov']:.0f}°", 2.0, b=True, tlo=True)
    d.t(10230, -13480, f"{SA.film()[4]['kat']:.0f}° do osi", 1.8)
    # wymiary zewnętrzne
    o = SA.okno['rect']
    xs = o[0]+(o[2]-o[0])*SA.okno['podzial'][0]
    d.dim([WL, o[0], xs, o[2], EL], -17930, 'x', -17560)
    d.dim([WL, C['sofa']['plecy_x'], C['sofa']['plecy_x']+C['sofa']['glebokosc'], SA.stolik.bounds[0], SA.stolik.bounds[2], EL-C['rtv']['gl'], EL], C['stolik']['xy'][1], 'x')
    yy, mod = [C['sofa']['y'][0]], C['sofa'].get('moduly', [])
    for m_ in mod:
        yy.append(yy[-1]+m_)
    d.dim([SL, *yy, -13185], 8740, 'y', 9020)
    d.dim([SL, C['panel_tv']['y'][0], C['tv']['os_y'], C['panel_tv']['y'][1], SA.kominek['zabudowa'][1]], 13800, 'y', 13640)
    # legenda i tabele
    tab = [(n, s, mm(w) if isinstance(w, (int, float)) else w, mm(pr) if isinstance(pr, (int, float)) else pr, u) for n, s, w, pr, u in SA.wiersze()]
    y = r.tabela(300, 384, [('Nr', 8), ('Scenariusz', 50), ('Wynik', 17), ('Próg', 25), ('Ustalenie', 182)], tab, 2.15, 1.5,
                 'SCENARIUSZE    /    policzone z modelu S1, wyjątek: robot pod sofą (nr 9)')
    f = SA.film()
    y = r.tabela(300, y-8, [('Miejsce', 30), ('Oko – ekran', 26), ('Kąt do osi', 24), ('Pole widzenia', 28)],
                 [(q['miejsce'], pl(q['odl']/1000)+' m', f"{q['kat']:.0f}°", f"{q['fov']:.0f}°") for q in f], 2.1, 1.4,
                 'FILM    /    TV 100″ 2235 × 1286, spód +530')
    fv = sorted(round(q['fov']) for q in f)
    r.pakapit(f'Kąty między krawędziami ekranu z pięciu miejsc wynoszą {fv[0]}–{fv[-1]}°. Oczy na sofie +1030, na fotelu +1100. W dzień zasłona lub żaluzja ogranicza odbicie O5. Przy filmie wyłączyć S1 i S3.', 418, y+40, 160, 2.0, inter=1.55)
    r.tabela(300, y-8, [('Punkt', 32), ('Położenie', 43), ('Koordynacja  /  mm od gotowych powierzchni', 204)], [
        ('KL24', 'SZ4 od salonu', '150 od narożnika z jadalnią, h 1100, jeden klawisz tylko dla LED. Przy stole 3400 za wsuniętymi krzesłami zostaje 605.'),
        ('PIR03', 'SW18 przy kominku', '300 od obudowy kominka, h 2400. Oś 45° na okno O5, wkład poza polem widzenia.'),
        ('S1c / S1a / S1d', 'jedna linia, X 11120', 'Rytm 1350 razem z J4d w przejściu. S1a nad środkiem owalu, DET06 w tej samej linii. DIM1.O1.'),
        ('S1b', 'kominek', 'Akcent na spieku powyżej szkła, na tym samym obwodzie. Tuba z cofniętym źródłem.'),
        ('S3 / S4', 'karnisz / panel', 'Profile osłonięte. Film wyłącznie S4 na 10%.'),
        ('GN14 / LAN03', 'za szafką', 'Osobne doprowadzenia w dwóch środkowych modułach. Dostęp po zdjęciu ramek.'),
        ('GN15 / HD02', 'za ekranem', 'Rozsunięte o 900. Zweryfikować punkty pod uchwyt wybranego TV.'),
        ('KG1 / KG2', 'kolumny', 'Wyloty w obrębie podstaw kolumn. Przyłącze subwoofera pozostaje rezerwą w szafce.')],
        2.05, 1.4, 'NAKŁADKA PUNKTÓW    /    szczegóły na IE-1.09')
    panel(r,300,182,'B    SZ4 od salonu   /   klawisze przy jadalni    1:20',135)
    d2 = D(r, 30000, 30000)
    r.rzutnia(291,33,130,143,(30130,31390),20)
    # Oś pozioma rozwinięcia zachodniej ściany rośnie ku jadalni.
    d2.poly(box(-1160,0,500,2800),'A-SCIANA-WYKONCZ',30)
    d2.fill(box(-1160,25,-15,720), TKANINA, 'W-MEBLE',20)
    d2.t(-595,340,'Sofia  /  oparcie',2)
    for k,w,h,lay in [('KL24',90,90,'E-STEROWANIE'),('DET14',80,80,'T-SSWIN'),('GN16',160,84,'E-GNIAZDO')]:
        _,y,z=SA.punkty()[k]
        x=y+13685
        d2.poly(box(x-w/2,z-h/2,x+w/2,z+h/2),lay,35)
        if k=='KL24':
            d2.poly(box(x-27.5,z-27.5,x+27.5,z+27.5),lay)            # P-333: TP1.01, TS08 w puszce pod klawiszem
        if k=='GN16':
            d2.t(x-110,z,k,1.9,al='MR',b=True,lay=lay,tlo=True)
    d2.t(230,1100,'KL24',1.9,b=True,lay='E-STEROWANIE',tlo=True)
    d2.t(230,1500,'DET14',1.9,b=True,lay='T-SSWIN',tlo=True)
    d2.dim([0,300,1100,2800],850,'y',500)
    d2.dim([350,500],1850,'x',1095)
    d2.t(-340,2330,'Do jadalni  →',2.2,b=True)
    d2.t(-715,90,'±0,00',1.9)
    panel(r,445,182,'C    Dostęp do KL24',133)
    r.pakapit('Jeden klawisz TP1.01/142 na ścianie zachodniej, od strony salonu, tylko dla LED salonu. Oś 150 mm od wykończonego narożnika, w tej samej osi czujka czadu DET14 (H 1500) i gniazdo GN16 (H 300). Czujnik temperatury TS08 jest w puszce pod klawiszem, bez osobnego pola. Lampy i osłony obsługuje KL10 przy wejściu z holu (P-333).',445,170,130,2.1,inter=1.6)
    r.pakapit('Dojście na co dzień od strony stołu, przy rozstawieniu świątecznym od strony okna jadalni. Zachować wolne miejsce przy podłokietniku. Wariant D z choinką na arkuszu 03 blokuje dostęp do klawiszy i odpada.',445,139,130,2.1,inter=1.6)
    r.polnoc(40, 40)
    r.podzialka(60, 30, 20, 4)
    return r


# ------------------------------------------------------------------ arkusz 02
def rozwiniecie():
    r = sheet(2, 'Ściana TV i narożnik kominka', '1.09    /    rozwinięcie ściany SW18 i lica kominka    /    1:20    /    wymiary w mm')
    H = SA.h
    # Widok A: ściana TV (SW18) — oś pozioma = od kominka do okna (widok na wschód), z = wysokość. Model: x' = y + 20000, y' = z + 30000.
    ox, oz = 20000+17305, 30000
    X = lambda y: ox+SL-12613-y
    d = D(r)
    panel(r, 24, 386, 'A    Ściana TV  SW18  od kominka do okna', 300)
    r.rzutnia(24, 205, 300, 176, (X(-14960), oz+1250), 20)
    d.poly(box(X(SL), oz, X(-12613), oz+H), 'A-SCIANA-WYKONCZ', 35)
    d.fill(box(X(-12613)-300, oz-150, X(SL)+300, oz), MUR, 'A-SCIANA-PRZEKROJ', 35)
    d.fill(box(X(-12613)-300, oz+H, X(SL)+300, oz+H+200), MUR, 'A-SCIANA-PRZEKROJ', 35)
    p, rt, t = C['panel_tv'], C['rtv'], C['tv']
    d.fill(box(X(p['y'][0]), oz+p['z'][0], X(p['y'][1]), oz+p['z'][1]), SCIANA, 'W-ZABUDOWA', 25)
    for z in (p['z'][0]+20, p['z'][1]-20):
        d.line((X(p['y'][0])-60, oz+z), (X(p['y'][1])+60, oz+z), 'O-LED', 50)
    tw = t['wym']
    d.fill(box(X(t['os_y']-tw[0]/2), oz+t['spod'], X(t['os_y']+tw[0]/2), oz+t['spod']+tw[1]), INK, 'W-AGD', 25)
    d.t(X(t['os_y']), oz+t['spod']+tw[1]-230, 'TV 100″   2235 × 1286', 2.4, b=True, lay='X-OPISY', tlo=True)
    d.poly(box(X(t['os_y'])-945,oz+633,X(t['os_y'])+945,oz+1713),'A-NAD',25,linetype='KRESKOWA',color=2)
    d.t(X(t['os_y']), oz+830, '85″ na start   /   obrys orientacyjny', 1.9, b=True, tlo=True)
    n = rt['spod']
    m = (rt['y'][1]-rt['y'][0])/rt['moduly']
    d.fill(box(X(rt['y'][0]), oz+n, X(rt['y'][1]), oz+rt['h']), WOOD, 'W-ZABUDOWA', 35)
    for i, nazwa in enumerate(('szuflada','amplituner','konsola','szuflada')):
        y = rt['y'][0]+m*(i+.5)
        front = box(X(y)-m/2+rt['fuga']/2, oz+n+2, X(y)+m/2-rt['fuga']/2, oz+rt['h']-rt['plyta']-rt['pod_blatem'])
        d.fill(front, (182,166,145) if i in (1,2) else WOOD,'W-FRONTY',18)
        d.t(X(y), oz+n+60, nazwa, 1.8)
    kw, kd, kh = C['kolumny']['wym']
    for y in C['kolumny']['y']:
        d.fill(obla(box(X(y-kw/2), oz, X(y+kw/2), oz+kh), 30), CIEMNY, 'W-MEBLE', 25)
        d.circ(X(y), oz+kh-260, 70, 'W-MEBLE', 18)
        d.circ(X(y), oz+kh-520, 90, 'W-MEBLE', 18)
        d.circ(X(y), oz+kh-760, 90, 'W-MEBLE', 18)
    fx, fy = C['fikus']['xy']
    dw, dh = C['fikus']['donica']
    d.fill(box(X(fy-dw/2), oz, X(fy+dw/2), oz+dh), (205, 196, 182), 'W-MEBLE', 25)
    import random
    rnd = random.Random(7)
    d.line((X(fy), oz+dh), (X(fy)+20, oz+1450), 'W-MEBLE', 35)
    for _ in range(70):
        a, rr = rnd.uniform(0, 2*math.pi), math.sqrt(rnd.random())
        lx, lz = X(fy)+math.cos(a)*rr*C['fikus']['r']*1.05, oz+1330+math.sin(a)*rr*450
        leaf = affinity.rotate(affinity.scale(Point(lx, lz).buffer(1, 12), 32, 70), rnd.uniform(-60, 60), origin=(lx, lz))
        d.fill(leaf, ZIELEN, 'W-MEBLE', 9)
    k = SA.karnisz
    d.fill(box(X(SL), oz+k['z'][0], X(SL+150), oz+H), SCIANA, 'W-ZABUDOWA', 18)
    zs = [(X(SL+20+(i % 2)*45), oz+40+i*95) for i in range(int((k['z'][0]-80)/95))]
    d.pline(zs, 'W-MEBLE', 18)
    d.t(X(SL+230), oz+2000, 'zasłona', 1.8, 90)
    kx = X(-12613)
    d.fill(box(kx, oz, kx+30, oz+H), SPIEK, 'W-ZABUDOWA', 18)
    pn = {'PIR03': (*SA.punkty()['PIR03'][1:], 64, 116), 'GN14': (-14670, 300, 290, 80),
          'GN15': (-15350, 1200, 160, 80), 'LAN03': (*SA.punkty()['LAN03'][1:], 160, 80), 'HD02': (*SA.punkty()['HD02'][1:], 80, 80)}
    for nm, (y, z, w, h) in pn.items():
        lay = 'T-SSWIN' if nm=='PIR03' else 'E-STEROWANIE' if nm == 'KL24' else 'T-AUTOMATYKA' if nm == 'HD02' else 'T-LAN' if nm == 'LAN03' else 'E-GNIAZDO'
        ukryty = nm in ('GN15', 'HD02', 'GN14', 'LAN03')
        d.poly(box(X(y)-w/2, oz+z-h/2, X(y)+w/2, oz+z+h/2), lay, 35, **({'linetype': 'KRESKOWA'} if ukryty else {}))
    d.t(X(-13180), oz+2400, 'PIR03', 1.8, lay='T-SSWIN', b=True)
    d.t(X(-14970), oz+390, 'za frontem GN14, LAN03', 1.8, lay='E-GNIAZDO', tlo=True)
    d.t(X(-14940), oz+1000, 'za ekranem GN15, HD02', 1.8, lay='E-GNIAZDO', tlo=True)
    d.r.wymiary([X(v) for v in (SL, C['kolumny']['y'][0]-kw/2, p['y'][0], t['os_y']-tw[0]/2, t['os_y'], t['os_y']+tw[0]/2, p['y'][1], C['kolumny']['y'][1]+kw/2, -12613)],
                oz-280, 20, 'x', oz, 'mm')
    d.r.wymiary([X(v) for v in (SL, -12613)], oz-440, 20, 'x', None, 'mm')
    d.r.wymiary([oz+v for v in (0, rt['spod'], rt['h'], t['spod'], t['spod']+tw[1]/2, t['spod']+tw[1], p['z'][1], H)], X(SL)+420, 20, 'y', X(SL), 'mm')
    d.r.wymiary([oz+v for v in (0, kh)], X(-12613)-260, 20, 'y', X(-12613), 'mm')
    d.t(X(SL)+590, oz+t['spod']+tw[1]/2+420, 'oś ekranu', 1.8, 90)
    # Widok B: lico kominka od salonu (od zachodu x 11525 do SW18), model x' = x + 30000
    ox2 = 30000-11525+26000
    Xb = lambda x: x+ox2
    panel(r, 336, 386, 'B    Narożnik kominka od strony salonu', 236)
    r.rzutnia(336, 205, 236, 176, (Xb(12485)+200, oz+1290), 20)
    kz = SA.kominek
    kx0 = kz['zabudowa'][0]
    d.fill(box(Xb(kx0), oz, Xb(13445), oz+H), SPIEK, 'W-ZABUDOWA', 35)
    d.fill(box(Xb(13445), oz-150, Xb(13645), oz+H+200), MUR, 'A-SCIANA-PRZEKROJ', 35)
    d.fill(box(Xb(11325), oz-150, Xb(13645), oz), MUR, 'A-SCIANA-PRZEKROJ', 35)
    d.fill(box(Xb(11325), oz+H, Xb(13645), oz+H+200), MUR, 'A-SCIANA-PRZEKROJ', 35)
    x0, _, x1, _ = kz['wklad']['rect']
    d.fill(box(Xb(x0), oz+kz['wklad']['z'][0], Xb(x1), oz+kz['wklad']['z'][1]), CIEMNY, 'W-AGD', 25)
    d.fill(box(Xb(x0)+90, oz+kz['wklad']['z'][0]+80, Xb(x1)-90, oz+kz['wklad']['z'][1]-160), OGIEN, 'W-AGD', 13)
    d.fill(box(Xb(kx0)-kz['polka']['wysuniecie'], oz+kz['polka']['z'][0], Xb(13445), oz+kz['polka']['z'][1]), (218, 206, 189), 'W-ZABUDOWA', 25)
    q = kz['drewno']['rect']
    d.fill(box(Xb(q[0]), oz+kz['drewno']['z'][0], Xb(q[2]), oz+kz['drewno']['z'][1]), WOOD, 'W-ZABUDOWA', 18)
    for i in range(3):
        for j in range(4):
            d.circ(Xb(q[0])+90+j*140, oz+kz['drewno']['z'][0]+80+i*130, 60, 'W-MEBLE', 13)
    q = kz['schowek']['rect']
    d.poly(box(Xb(q[0]), oz+kz['schowek']['z'][0]+20, Xb(q[2]), oz+kz['schowek']['z'][1]-20), 'W-FRONTY', 25)
    wn = kz['wneka']                                          # P-287 + P-334: wnęka przy posadzce z LED S5
    d.fill(box(Xb(kx0), oz, Xb(13445), oz+wn['z'][1]), (222, 217, 206), 'W-ZABUDOWA', 25)
    d.line((Xb(kx0)+30, oz+wn['z'][1]-12), (Xb(13445)-20, oz+wn['z'][1]-12), 'O-LED', 50)
    d.t(Xb(12180), oz+60, 'wnęka 120 × 120, LED S5', 1.8, tlo=True)
    d.line((Xb(kx0)-15, oz+85), (Xb(kx0)-15, oz+2785), 'O-LED', 40)
    d.t(Xb(kx0)-90, oz+1550, 'LED S6', 1.8, 90, lay='O-LED', b=True)
    d.t(Xb((x0+x1)/2), oz+760, 'wkład 4–7 kW (zagł. 80)', 1.8, b=True, lay='X-OPISY')
    d.t(Xb(12520), oz+480, 'ława spiek Ś9 +425 (R90)', 1.8, tlo=True)
    d.t(Xb(12720), oz+310, 'drewno', 1.8)
    d.t(Xb(13240), oz+260, 'schowek', 1.8, 90)
    d.t(Xb(12520), oz+2200, 'płytki pionowe zellige/kit-kat ~24×250, narożnik R80', 1.8)
    d.circ(Xb(13260), oz+2300, 55, 'T-AUTOMATYKA', 25)
    d.t(Xb(13260), oz+2450, 'TK01', 1.8, lay='T-AUTOMATYKA', b=True)
    d.r.wymiary([Xb(v) for v in (kx0, x0, x1, kz['drewno']['rect'][0], kz['drewno']['rect'][2], kz['schowek']['rect'][0], kz['schowek']['rect'][2], 13445)], oz-420, 20, 'x', oz, 'mm')
    d.r.wymiary([oz+v for v in (0, wn['z'][1], kz['polka']['z'][0], kz['wklad']['z'][0], kz['wklad']['z'][1], H)], Xb(kx0)-420, 20, 'y', Xb(kx0), 'mm')
    # Przekrój C przez szafkę i panel, 1:20
    panel(r, 24, 186, 'C    Przekrój przez szafkę RTV i panel', 150)
    cx = 80000
    r.rzutnia(24, 40, 150, 140, (cx+250, oz+1000), 20)
    sciana = box(cx+600, oz-150, cx+780, oz+2380)
    d.fill(sciana, MUR, 'A-SCIANA-PRZEKROJ', 35)
    r.kreskuj(sciana, 'SILIKAT', 20)
    d.fill(box(cx-900, oz-150, cx+600, oz), MUR, 'A-SCIANA-PRZEKROJ', 35)
    d.fill(box(cx+600-p['gl'], oz+p['z'][0], cx+600, oz+p['z'][1]), SCIANA, 'W-ZABUDOWA', 25)
    d.fill(box(cx+600-p['gl']-tw[2], oz+t['spod'], cx+600-p['gl'], oz+t['spod']+tw[1]), INK, 'W-AGD', 25)
    front = cx+600-rt['gl']
    for z in (n, rt['h']-rt['plyta']):
        d.fill(box(front+20,oz+z,cx+600-rt['tyl'],oz+z+rt['plyta']), WOOD,'W-ZABUDOWA',25)
    d.fill(box(front,oz+n+2,front+rt['front'],oz+rt['h']-22),CIEMNY,'W-FRONTY',25)
    d.poly(box(front+34,oz+n+18,front+373,oz+n+169),'W-AGD',25)
    d.t(front+195,oz+n+90,'AV',1.8)
    for z in (p['z'][0]+20,p['z'][1]-20):
        d.circ(cx+575,oz+z,9,'O-LED',35)
    for txt,z,tx in [('prześwit 120',55,front),('LED góra',p['z'][1]-20,cx+575),('LED dół',p['z'][0]+20,cx+575)]:
        d.t(cx-400,oz+z,txt,1.8,al='MR')
        d.line((cx-370,oz+z),(tx,oz+z),'X-OPISY',13)
    d.t(cx+600-p['gl']-tw[2]-180, oz+t['spod']+tw[1]/2, 'TV', 1.8, 90, b=True)
    r.wymiary([front, cx+600-p['gl']-tw[2], cx+600-p['gl'], cx+600], oz-330, 20, 'x', oz, 'mm')
    r.wymiary([oz, oz+n, oz+rt['h'], oz+t['spod'], oz+p['z'][1]], cx-850, 20, 'y', front, 'mm')
    panel(r, 190, 186, 'Panel TV, szafka i dźwięk', 380)
    y = 176
    for txt in (
            'Panel 2480 × 1560, od +490. Ciepły mat mineralny, próbka NCS S 2505-Y20R. Łączna grubość 70 z rusztem, cień na obwodzie. TV bez wnęki. Uchwyt do SW18 bez kucia, mocowanie do sprawdzenia przez konstruktora.',
            'Oś TV +1173. Na początek ekran 85″, obrys poglądowy 1890 × 1080. Na rysunku rezerwa 100″, po 122,5 mm po bokach. Przed zamówieniem sprawdzić wymiary, rozstaw VESA, odsunięcie i gniazda.',
            'S4 za krawędzią panelu. Profile 2 × 2360 skierować na ścianę. Osłonić diody także od strony fotela. Sprawdzić odbicie w blacie i obrazie po zmroku.',
            'Wisząca szafka 2480 × 450 × 330 na +120. Cztery pola po 620. Fornir F2 dąb mat, poziomy rysunek, szuflady push-to-open. Fugi 3, pod blatem 4. Podparcie i kotwy wg obciążeń, pomiar z natury przed produkcją.',
            'Dwie ramki z przepuszczalną tkaniną taupe, zdejmowane od przodu. Otwarty tył, szczelina 25. Przekrój przez amplituner 434 × 339 × 151. Prześwity i chłodzenie zatwierdzić wg DTR sprzętu. Nie zasłaniać wylotów.',
            'Kominek (P-287, P-334): obudowa cofnięta o 65 mm (X=11590) za skrzydełko GK z pionowym LED S6 (PWM2.CH6), narożnik SW zaoblony R=80 mm w pionowych płytkach zellige/kit-kat ~24×250 mm do sufitu. Wkład BeF Feel 7 CL zagłębiony 80 mm w czarnej stalowej wnęce, pod nim niepalna ława ze spieku trawertynowego Ś9 (+395…+425, R=90). Przy posadzce wnęka 120×120 z LED S5 (PWM2.CH5, LZ-S). Powietrze Ø120 z zewnątrz, regulacja dźwignią wkładu.',
            'Kolumny 220 × 330 × 1000. KG1 od kominka, KG2 od O5. Ewentualny subwoofer po próbie odsłuchowej. Przewód RCA i rezerwę zasilania wyprowadzić z szafki po wyborze miejsca.'):
        y = r.pakapit(txt, 190, y, 380, 2.2, inter=1.6)-2.4
    return r


# ------------------------------------------------------------------ arkusz 03
def warianty():
    r = sheet(3, 'Warianty: fotelik, pufa, choinka i trzy sofy', '1.09    /    schematy 1:50    /    te same obrysy co na rzucie 1:20    /    wymiary w mm', '1:50')
    widok = box(8640, -17900, 13800, -11560)
    cw, ch = (widok.bounds[2]-widok.bounds[0])/50, (widok.bounds[3]-widok.bounds[1])/50
    sl = [('A    Fotelik (wybór)', dict(wariant='fotelik')), ('B    Pufa ze schowkiem', dict(wariant='pufa')),
          ('C    Choinka przy przeszkleniu', dict(wariant='fotelik', choinka='A', swieta=True)),
          ('D    Choinka przy oknie jadalni', dict(wariant='fotelik', choinka='B', swieta=True))]
    ch_ = SA.choinki()
    opisy = {
        0: [f"Przejście na taras {SA.scenariusze('fotelik')[0]['mm']}", f"Do sofy {SA.scenariusze('fotelik')[1]['mm']}", f"Pełne oparcie, ekran {[q for q in SA.film() if q['miejsce'] == 'fotelik'][0]['kat']:.0f}° od osi"],
        1: [f"Przejście na taras {SA.scenariusze('pufa')[0]['mm']}", f"Do sofy {SA.scenariusze('pufa')[1]['mm']}", 'Lżejsza, siedzi się bez oparcia'],
        2: [f"Do drzwi {ch_['A']['drogi']['jadalnia – drzwi tarasowe']}, drzwi {min(ch_['A']['drzwi'], 90)}°",
            'Na szezlong siada się od strony stolika', 'Zasłona się zasuwa. Fikus zostaje'],
        3: [f"Do drzwi {ch_['B']['drogi']['jadalnia – drzwi tarasowe']}, do sofy {ch_['B']['drogi']['jadalnia – miejsce 1 na sofie']}",
            f"Do krzesła przy rozłożonym stole {ch_['B']['od_krzesel']:.0f}", 'Odrzucony, brak dostępu do KL24'],
    }
    for i, (tyt, kw) in enumerate(sl):
        x = 24+i*137
        panel(r, x, 386, tyt, 128)
        dx = i*8000
        r.rzutnia(x, 252, cw, ch, ((widok.bounds[0]+widok.bounds[2])/2+dx, (widok.bounds[1]+widok.bounds[3])/2), 50)
        d = D(r, dx, 0, 50)
        rzut_bazowy(d, widok, opisy=False, **kw)
        yy = 246
        for txt in opisy[i]:
            r.pt(txt, x, yy, 2.0, gr=yy == 246)
            yy -= 3.6
    mods = SA.dopasowanie_sof()
    for i, m in enumerate(mods):
        x = 24+i*137
        panel(r, x, 226, f"{'EFG'[i]}    {m['model']}" + ('   /   wybrana' if m.get('wybrana') else ''), 128)
        dx = (i+4)*8000
        r.rzutnia(x, 92, cw, ch, ((widok.bounds[0]+widok.bounds[2])/2+dx, (widok.bounds[1]+widok.bounds[3])/2), 50)
        d = D(r, dx, 0, 50)
        rzut_bazowy(d, widok, model=m, opisy=False)
        dr = m['drogi']
        kol = ('fotelik nie mieści się przy końcu sofy' if m['kolizje'] else
               'fotelik odcina dojście do sofy' if dr['jadalnia – miejsce 1 na sofie'] < 600 else 'brak kolizji')
        yy = 86
        do_sofy = f", do sofy {dr['jadalnia – miejsce 1 na sofie']}" if not m['kolizje'] else ''
        for txt in (f"{m['wym'][0]/10:.0f} × {max(m['wym'][1], m['wym'][2])/10:.0f} cm, {m['uklad']}", f"sofa – stolik {dr['sofa – stolik']}{do_sofy}", kol):
            r.pt(txt, x, yy, 2.0, gr=yy == 86)
            yy -= 3.6
    rows = [(m['model'], m['cena'], m['wys'], m['nogi'], 'tak' if m['zaglowki'] else 'nie', m['cechy'], m['gdzie']) for m in mods]
    r.tabela(436, 226, [('Model', 24), ('Cena', 36), ('Wys.', 14), ('Nóżki', 18), ('Zagł.', 10), ('Cechy', 38)],
             [q[:6] for q in rows], 1.9, 1.2, 'PORÓWNANIE    /    ceny z ofert 21.12.2026')
    r.pakapit('Wybrana Sofia (decyzja inwestora 21.12.2026): sofa z szezlongiem 4-os. 340 × 103 i puf Sofia jako podnóżek. Bez regulacji zagłówków, nóżki 2,5 cm, więc robot nie wjedzie pod sofę. Fotelik stoi przy podłokietniku.', 436, 130, 136, 2.1, inter=1.55)
    r.pakapit('Choinka: rekomendacja C. Nie blokuje drzwi ani stołu. W D choinka zasłania KL24 i dzieli ją tylko 85 mm od krzesła.', 436, 106, 136, 2.1, inter=1.55)
    return r


def build():
    if SA.errors():
        raise ValueError(SA.errors())
    OUT.mkdir(exist_ok=True, parents=True)
    ile = 0
    for r in ((rzut(),) if '--rzut' in sys.argv else (rzut(), rozwiniecie(), warianty())):
        path = OUT/(r.nr+'.dxf')
        r.d.saveas(path)
        errors, texts, dims = sprawdz(path)
        print(path.name, texts, dims, len(errors))
        for e in errors:
            print('   ', e)
        ile += len(errors)
    return ile


def publikuj():
    """Kopiuje PDF i DWG wydrukowane przez CADCraft z _build/S1 do 1.09_Salon/S1/01_funkcja (wymaga obu plików i świeżego DXF)."""
    import shutil
    dst = ROOT/'02_Kondygnacje/01_Parter/1.09_Salon/S1/01_funkcja'
    dst.mkdir(parents=True, exist_ok=True)
    branże = {'IE-1.09':'IE-1.09_S1_Oswietlenie_i_sterowanie'}     # podłogówka i nawiew: CO-1.09 i IS-1.09 K1
    for nr, nazwa in {**NAZWY,**branże}.items():
        if nr in branże:
            dst = ROOT/'02_Kondygnacje/01_Parter/1.09_Salon/S1/03_instalacje'
            dst.mkdir(parents=True,exist_ok=True)
        dxf = OUT/f'{nr}.dxf'
        for ext in ('pdf', 'dwg'):
            src = OUT/f'{nr}.{ext}'
            if not src.exists() or src.stat().st_mtime < dxf.stat().st_mtime:
                raise FileNotFoundError(f'{src.name}: brak albo starszy niż DXF — wydrukuj ponownie przez CADCraft')
            shutil.copy2(src, dst/f'{nazwa}.{ext}')
            print('→', (dst/f'{nazwa}.{ext}').relative_to(ROOT))


if __name__ == '__main__':
    if '--publikuj' in sys.argv:
        publikuj()
    else:
        raise SystemExit(bool(build()))
