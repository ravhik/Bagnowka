"""Salon 1.09 S1. Weryfikacja osi montażu, pola widzenia i światła bezpośredniego."""
import json
import math

import numpy as np
from shapely.geometry import LineString, Point, box

from salon_s1 import Salon, ROOT, DATA, read


LAMPY = ('S1a', 'S1b', 'S1c', 'S1d')
LINIA = ('J4d', 'S1c', 'S1a', 'S1d')          # P-333: jedna linia i jeden rytm od przejścia do okna


def baza():
    return json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))


def nawiew():
    return read(ROOT/'01_Baza_Domu/instalacje/wentylacja_ac.yaml')['wentylacja']['N-1.09']


def nawiewy():
    """P-327: dwa nawiewniki salonu po 45 m³/h."""
    w = read(ROOT/'01_Baza_Domu/instalacje/wentylacja_ac.yaml')['wentylacja']
    return {k: w[k]['xy'] for k in ('N-1.09', 'N-1.09b')}


def optyka(s, punkty):
    """Test widoczności całej średnicy świecącej i odbicia w pionowej tafli TV."""
    a = s.c['oswietlenie']
    granica = math.degrees(math.atan((a['otwor']+a['zrodlo'])/2/a['cofniecie']))
    tx, ty, _ = s.tv_srodek
    t = s.c['tv']
    wyniki = []
    for nazwa, (x, y, z) in s.miejsca():
        for k in LAMPY:
            u, v, h = punkty[k]
            h += a['cofniecie']-a['wysokosc']
            # S1b jest nakierowana na ścianę kominka, pozostałe pionowo.
            os = np.array([0, s.komin.bounds[1]-v, 1400-h]) if k == 'S1b' else np.array([0, 0, -1])
            wektor = np.array([x-u, y-v, z-h])
            kat = math.degrees(math.acos(os@wektor/np.linalg.norm(os)/np.linalg.norm(wektor)))
            r = (tx-x)/(2*tx-u-x)
            yr, zr = y+r*(v-y), z+r*(h-z)
            odbicie = abs(yr-ty) <= t['wym'][0]/2 and t['spod'] <= zr <= t['spod']+t['wym'][1]
            wyniki.append((nazwa, k, kat, granica, odbicie, zr))
    return wyniki


def siatka(s, d, scena):
    """Rozsył cos^n dla pełnego kąta połówkowego. Granica ścięcia wynika z przesłony.
    Bez S1b (akcent). Światło odbite z LED S3 i S4: równomierna ocena ze współczynnika odbicie.
    Ocena porównawcza przed doborem IES.
    """
    a = s.c['oswietlenie']
    mnoz = a['sceny'][scena]
    stan = read(DATA/'wymagania.yaml')['oswietlenie']
    led = lumeny_led(s, d)
    tlo = a['odbicie']*(mnoz[1]*led[0]+mnoz[2]*led[1])/(s.poly.area/1e6)
    for nazwa, pom, pole, wys, cel, prog in stan['strefy']:
        if pom != '1.09':
            continue
        x0, y0, x1, y1 = pole
        x, y = np.mgrid[x0:x1:41j,y0:y1:61j]
        if 'Stolik' in nazwa:
            t = s.c['stolik']
            xc, yc = t['xy']
            maska = ((x-xc)*2/t['wym'][0])**2 + ((y-yc)*2/t['wym'][1])**2 <= 1
            x, y = x[maska], y[maska]
        E = np.full_like(x, tlo)
        for k in ('S1a', 'S1c', 'S1d'):
            u, v, h = d['punkty'][k][2:5]
            H = (h-a['wysokosc']-wys)/1000
            lm, rozsyl = d['oprawy'][k][2:4]
            n = math.log(.5)/math.log(math.cos(math.radians(float(rozsyl.rstrip('°'))/2)))
            r = np.hypot((x-u)*.001, (y-v)*.001)/H
            cos = (1+r*r)**-.5
            wid = np.clip(((a['otwor']+a['zrodlo'])/2-r*a['cofniecie'])/a['zrodlo'], 0, 1)
            E += mnoz[0]*lm*(n+1)/(2*math.pi*H**2)*cos**(n+3)*wid
        E *= stan['wsp_utrzymania']
        yield nazwa, float(E.mean()), float(E.min()/E.mean()) if E.max() else None, cel, prog


def kontrola(s, d):
    p = {k:v[2:5] for k,v in d['punkty'].items()}
    e = s.errors()
    a = s.c['oswietlenie']
    if p['KL24'] != [s.arch['sciany']['SZ4']['rdzen'][0][2]+15, -13185-150, 1100]:
        e.append('KL24 poza narożem SZ4')
    # P-299, decyzja inwestora: przy kominku, patrzy na okno tarasowe O5; wkład poza polem 81°, oś 45° na południowy zachód
    x, y, z = p['PIR03']
    if x != s.e or z != 2400 or not 250 <= s.kominek['zabudowa'][1]-y <= 600:
        e.append('PIR03 poza ścianą przy kominku')
    kat = lambda u, v: math.degrees(math.atan2(v-y, u-x)) % 360
    w0, _, w1, _ = s.arch['otwory']['O5']['rect']
    if any(abs(kat(u, s.s)-225) > 40.5 for u in (w0, w1)):
        e.append('PIR03 nie widzi okna O5')
    k = s.kominek['wklad']['rect']
    if any(abs(kat(u, k[1])-225) <= 40.5 for u in (k[0], k[2])):
        e.append('PIR03 widzi wkład kominka')
    if not 1000 <= box(*s.kominek['wklad']['rect']).distance(Point(*p['DET14'][:2])) <= 3000 or p['DET14'][2] != 1500:
        e.append('DET14 poza zasięgiem kominka')
    # Podejście od jadalni przy stole 3400. Obrys ramion 600 i zasięg dłoni 500 (założenie).
    cel = (9545, -12980)
    for swieta, trasa in [(False, [(9570,-12450), cel]), (True, [(9080,-12882),(9500,-12882),cel])]:
        pas = LineString(trasa).buffer(300)
        meble = s.przeszkody(swieta=swieta)
        if not swieta:
            meble['krzesło'] = s.prostokat((9000,-12340), *s.scena()['krzeslo'][:2])
        if (not s.poly.union(s.jad).covers(pas) or any(pas.intersects(g) for g in meble.values())
                or max(Point(cel).distance(Point(p['KL24'][0],p['KL24'][1]+dy)) for dy in (-60,60))>500):
            e.append('KL24 niedostępne')
    if p['S1a'][:2] != s.c['stolik']['xy']:
        e.append('S1a poza środkiem stolika')
    if len({p[k][0] for k in (*LINIA,'DET06')}) > 1 or len({p[a][1]-p[b][1] for a,b in zip(LINIA,LINIA[1:])}) > 1:
        e.append('lampy poza linią albo rytmem')
    if len({d['oprawy'][k][2] for k in LINIA[1:]}) > 1 or len({d['punkty'][k][5] for k in LAMPY}) > 1:
        e.append('lampy salonu różne albo na kilku obwodach')
    if p['GN59'] != [9275, round(s.s)+300, 300]:
        e.append('GN59 poza 30 cm od rogu i podłogi')
    if abs(p['GN15'][1]-p['HD02'][1]) < 160:
        e.append('GN15 koliduje z HD02')
    if box(*s.kominek['wklad']['rect']).distance(Point(*p['DET06'][:2])) < 2500:
        e.append('DET06 zbyt blisko wkładu')
    N = nawiewy().values()
    if min(math.dist(n,p['DET06'][:2]) for n in N) < 1000:
        e.append('DET06 w strefie nawiewu')
    for k in LAMPY:
        if min(math.dist(n,p[k][:2]) for n in N) < 450 or math.dist(p['DET06'][:2], p[k][:2]) < 500:
            e.append(k+' kolizja na suficie')
        if d['punkty'][k][5] != d['oprawy'][k][7]:
            e.append(k+' błędny kanał')
    for miejsce,k,kat,limit,odbicie,_ in optyka(s,p):
        if kat <= limit or odbicie:
            e.append(f'{miejsce} / {k} widoczne źródło lub odbicie')
    if a['sceny']['Film'][:2] != [0,0] or not 0 < a['sceny']['Film'][2] <= .1:
        e.append('Film wymaga wyłącznie S4 do 10%')
    for nazwa,em,u,cel,prog in siatka(s,d,'Sprzątanie'):
        if em < cel or not u or u < prog:
            e.append(nazwa+' za ciemno lub nierównomiernie')
    return e


def lumeny_led(s,d):
    op, p = d['oprawy'], s.c['panel_tv']['y']
    return (s.e-9275-120)*int(op['S3'][2].split()[0])/1000, (p[1]-p[0]-120)*2*int(op['S4'][2].split()[2])/1000


def lumeny(s,d):
    return sum(d['oprawy'][k][2] for k in LAMPY)+sum(lumeny_led(s,d))


if __name__ == '__main__':
    s, d = Salon(), baza()
    for nazwa in s.c['oswietlenie']['sceny']:
        print(nazwa, list(siatka(s,d,nazwa)))
    o = optyka(s,s.punkty())
    print('Kąt minimalny',min(o,key=lambda x:x[2]),'najniższe odbicie', min(q[-1] for q in o),lumeny(s,d))
    print(kontrola(s,d))
