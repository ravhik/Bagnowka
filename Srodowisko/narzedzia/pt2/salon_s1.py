"""1.09 Salon S1 • geometria koncepcji, kontrola ergonomii i warianty. Wymiary w mm, układ domu.

Dane: 1.09_Salon/S1/s1.yaml. Ściany, okno, kominek, karnisz i jadalnia z bazy domu (architektura, wyposażenie)."""
import math
from pathlib import Path

import yaml
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
ROOM = ROOT/'02_Kondygnacje/01_Parter/1.09_Salon'
DATA = ROOT/'Srodowisko/dane'


def read(p):
    return yaml.safe_load(Path(p).read_text('utf8'))


class Salon:
    def __init__(self):
        self.c = read(ROOM/'S1/s1.yaml')
        a = read(DATA/'architektura.yaml')
        self.arch = a
        self.poly = Polygon(a['pomieszczenia']['1.09']['poly'])
        self.jad = Polygon(a['pomieszczenia']['1.10']['poly'])
        self.w, self.s, self.e, _ = self.poly.bounds
        self.n = -12580                       # granica z jadalnią
        self.h = a['pomieszczenia']['1.09']['wys']
        self.okno = a['otwory']['O5']
        self.okno_jad = a['otwory']['O6']
        self.kominek = a['kominek']
        self.karnisz = a['karnisze']['K-O5']
        self.karnisz_jad = a['karnisze']['K-O6']
        wy = read(DATA/'wyposazenie.yaml')
        self.wyp = {e['id']: e for e in wy if isinstance(e, dict) and 'id' in e}
        self.kat = read(ROOT/'Srodowisko/biblioteka/katalog.yaml')

    # ---------------------------------------------------------------- elementy
    @property
    def sofa(self):
        """Część prosta i szezlong jako jeden obrys oraz osobno."""
        s = self.c['sofa']
        x0, (y0, y1) = s['plecy_x'], s['y']
        prosta = box(x0, y0, x0+s['glebokosc'], y1)
        sz = box(x0, y0, x0+s['szezlong']['dl'], y0+s['szezlong']['szer'])
        return prosta, sz, unary_union([prosta, sz])

    def prostokat(self, xy, w, d, kat=0):
        x, y = xy
        return affinity.rotate(box(x-w/2, y-d/2, x+w/2, y+d/2), kat, origin=(x, y))

    @property
    def fotelik(self):
        f = self.c['fotelik']
        g = self.prostokat(f['xy'], f['wym'][0], f['wym'][1], self.kat_fotela)
        return g.buffer(-140, join_style='round').buffer(140, join_style='round')       # obły fotel jak na rysunku

    @property
    def kat_fotela(self):
        """Fotel zwrócony między TV a stolik: przód w stronę punktu na osi TV przed szafką."""
        x, y = self.c['fotelik']['xy']
        tx, ty = self.e-900, self.c['tv']['os_y']
        return math.degrees(math.atan2(ty-y, tx-x))+90

    @property
    def pufa(self):
        p = self.c['pufa']
        return Point(p['xy']).buffer(p['d']/2, 48)

    @property
    def podnozek(self):
        """Puf Sofia przy szezlongu (podnóżek), zaokrąglony jak moduły sofy."""
        p = self.c.get('podnozek')
        if not p:
            return None
        g = self.prostokat(p['xy'], p['wym'][0], p['wym'][1])
        return g.buffer(-120, join_style='round').buffer(120, join_style='round')

    @property
    def stolik(self):
        s = self.c['stolik']
        x, y = s['xy']
        return affinity.scale(Point(x, y).buffer(1, 64), s['wym'][0]/2, s['wym'][1]/2)

    @property
    def rtv(self):
        r = self.c['rtv']
        return box(self.e-r['gl'], r['y'][0], self.e, r['y'][1])

    @property
    def kolumny(self):
        k = self.c['kolumny']
        w, d = k['wym'][:2]
        x = self.e-k['od_sciany']-d/2
        return [box(x-d/2, y-w/2, x+d/2, y+w/2) for y in k['y']]

    @property
    def fikus(self):
        """Donica: korona może zachodzić nad kolumnę."""
        f = self.c['fikus']
        return Point(f['xy']).buffer(f['donica'][0]/2, 48)

    @property
    def fikus_korona(self):
        f = self.c['fikus']
        return Point(f['xy']).buffer(f['r'], 48)

    @property
    def tv_srodek(self):
        t = self.c['tv']
        return (self.e-self.c['panel_tv']['gl']-t['wym'][2], t['os_y'], t['spod']+t['wym'][1]/2)

    @property
    def komin(self):
        return box(*self.kominek['zabudowa'])

    def strefa_kominka(self):
        """Strefa przed szybą S (w salonie) i W (w jadalni)."""
        x0, y0, x1, y1 = self.kominek['wklad']['rect']
        d = self.c['kominek_strefa']
        return box(x0, y0-d, x1, y0), box(x0-d, y0, x0, y1)

    @property
    def drzwi_sektor(self):
        z = self.c['drzwi_ru']
        x, y = z['zawias']
        r = z['szer']
        pts = [(x, y)]+[(x+r*math.cos(math.radians(a)), y+r*math.sin(math.radians(a))) for a in range(0, 91, 3)]
        return Polygon(pts)

    @property
    def zaslona(self):
        k = self.karnisz
        return box(k['zaslona']['od'], k['rect'][1], k['zaslona']['do'], k['rect'][3])

    @property
    def stol_swieta(self):
        """Stół jadalni rozłożony do 340 i przesunięty o 40 na zachód, z krzesłami od strony salonu."""
        e = self.wyp['J-STOL']
        x, y = e['xy']
        w, d, _ = self.kat[e['typ']]['wym']
        r = e['rozlozenie']
        x0, x1 = x-w/2+r['przesun'], x+w/2+r['o']+r['przesun']
        stol = box(x0, y-d/2, x1, y+d/2)
        kw, kd, _ = self.kat['MEB-KRZ-JENNA']['wym']
        n = int((x1-x0)//750)
        krzesla = [box(x0+375+i*750-kw/2, y-d/2-kd+150, x0+375+i*750+kw/2, y-d/2+150) for i in range(n)]
        return stol, krzesla

    def choinka(self, k):
        c = self.c['choinki'][k]
        return Point(c['xy']).buffer(c['d']/2, 48)

    # ---------------------------------------------------------------- miary
    def miejsca(self):
        """Oczy pięciu osób: trzy na sofie, szezlong i fotelik."""
        s = self.c['sofa']
        ox, oz = s['oko']
        out = [(f'sofa {i+1}', (s['plecy_x']+ox, y, oz)) for i, y in enumerate(s['miejsca'])]
        if s.get('otomana', True):                                  # Saga: osobne miejsce na wysuniętej otomanie
            out.append(('szezlong', (s['plecy_x']+ox, s['y'][0]+s['szezlong']['szer']/2, oz-60)))
        f = self.c['fotelik']
        a = math.radians(self.kat_fotela-90)
        out.append(('fotelik', (f['xy'][0]-math.cos(a)*120, f['xy'][1]-math.sin(a)*120, f['oko'])))
        return out

    def film(self):
        tx, ty, tz = self.tv_srodek
        w, h = self.c['tv']['wym'][:2]
        rows = []
        for n, (x, y, z) in self.miejsca():
            d = math.hypot(tx-x, ty-y)
            rows.append(dict(miejsce=n, odl=d, kat=abs(math.degrees(math.atan2(ty-y, tx-x))),
                             fov=math.degrees(math.atan2(ty+w/2-y, tx-x)-math.atan2(ty-w/2-y, tx-x)), pion=math.degrees(math.atan2(tz-z, d))))
        return rows

    def przeszkody(self, wariant='fotelik', choinka=None, swieta=False):
        prosta, sz, sofa = self.sofa
        out = {'sofa': sofa, 'stolik': self.stolik, 'szafka RTV': self.rtv, 'fikus': self.fikus, 'kominek': self.komin,
               'kolumna L': self.kolumny[1], 'kolumna P': self.kolumny[0]}
        if self.podnozek is not None:
            out['podnóżek'] = self.podnozek
        out['fotelik' if wariant == 'fotelik' else 'pufa'] = self.fotelik if wariant == 'fotelik' else self.pufa
        if choinka:
            out['choinka'] = self.choinka(choinka)

        if swieta:
            stol, kr = self.stol_swieta
            out['stół świąteczny'] = stol
            for i, k in enumerate(kr):
                out[f'krzesło {i+1}'] = k
        return out

    def szerokosc(self, trasa, przeszkody, skip=(), kto=False):
        """Najmniejszy prześwit wzdłuż trasy: podwójna odległość od osi do najbliższej przeszkody lub ściany."""
        line = LineString(trasa)
        obs = {k: g for k, g in przeszkody.items() if k not in skip}
        obs['ściana'] = self.poly.union(self.jad).buffer(0).exterior
        best = (1e9, None, None)
        for i in range(0, int(line.length)+1, 20):
            p = line.interpolate(i)
            for k, g in obs.items():
                d = g.distance(p)
                if d < best[0]:
                    best = (d, k, (round(p.x), round(p.y)))
        return (2*best[0], best[1], best[2]) if kto else 2*best[0]

    def przepust(self, start, cel, przeszkody, skip=()):
        """Najszersza osoba (mm), która przejdzie ze start do celu: wolna podłoga pomniejszona o pół szerokości,
        bisekcja co 10 mm. Zwraca też miejsce zwężenia (punkt wolnej podłogi najbliżej dwóch przeszkód)."""
        wolne = self.poly.union(self.jad).buffer(0).difference(
            unary_union([g for k, g in przeszkody.items() if k not in skip]))
        st, cel = Point(start), Point(cel)

        def ok(w):
            """Osoba o szerokości w dotyka punktu startu i celu, idąc jednym spójnym kawałkiem wolnej podłogi."""
            e = wolne.buffer(-w/2)
            parts = getattr(e, 'geoms', [e])
            return any(g.distance(st) <= w/2 and g.distance(cel) <= w/2 for g in parts if not g.is_empty)
        lo, hi = 0, 2000
        while hi-lo > 10:
            mid = (lo+hi)/2
            lo, hi = (mid, hi) if ok(mid) else (lo, mid)
        return round(lo)

    # start w jadalni; cel: próg drzwi RU, miejsce przed siedziskiem 1, koniec otomany
    DROGI = {
        'jadalnia – drzwi tarasowe': ((10700, -12300), (12360, -17250), 'droga'),
        'jadalnia – miejsce 1 na sofie': ((10300, -12300), (10420, -14380), 'przejscie'),
        'jadalnia – koniec szezlonga': ((10700, -12300), None, 'przejscie'),     # cel z danych: przy podnóżku albo końcu otomany
    }

    TRASY = {
        'jadalnia – drzwi tarasowe': [(10700, -12300), (10950, -13080), (12000, -13250), (12400, -13700), (12400, -16950)],
        'jadalnia – sofa (za fotelikiem)': [(10300, -12300), (10500, -13550)],
    }

    def scenariusze(self, wariant='fotelik'):
        p = self.przeszkody(wariant)
        lim = self.c['progi']
        out = []
        for k, (st, cel, prog) in self.DROGI.items():
            out.append(dict(nazwa=k, mm=self.przepust(st, cel or self.cel_szezlongu, p), prog=lim[prog]))
        prosta, sz, sofa = self.sofa
        out.append(dict(nazwa='sofa – stolik', mm=round(sofa.distance(self.stolik)), prog=lim['sofa_stolik']))
        S, W = self.strefa_kominka()
        x0, y0 = self.kominek['wklad']['rect'][:2]
        szyba = LineString([(x0, y0), (self.kominek['wklad']['rect'][2], y0)])
        mebel = min(g.distance(szyba) for k, g in p.items() if k != 'kominek')
        out.append(dict(nazwa='szyba kominka – najbliższy mebel', mm=round(mebel), prog=self.c['kominek_strefa']))
        return out

    @property
    def cel_szezlongu(self):
        """Miejsce, z którego siada się na szezlong: obok podnóżka (Sofia) albo przy końcu otomany (Saga)."""
        if self.podnozek is not None:
            b = self.podnozek.bounds
            return (b[2]+150, (b[1]+b[3])/2)
        s = self.c['sofa']
        return (s['plecy_x']+s['szezlong']['dl']+75, s['y'][0]+s['szezlong']['szer']/2)

    def kolizje(self, przeszkody):
        k = list(przeszkody.items())
        out = []
        for i, (a, ga) in enumerate(k):
            if a != 'kominek' and not self.poly.union(self.jad).buffer(1).covers(ga):
                out.append(a+' poza pokojem')
            for b, gb in k[i+1:]:
                if ga.intersection(gb).area > 1:
                    out.append(f'{a} × {b}')
        return out

    def drzwi_max_kat(self, g):
        """Największy kąt otwarcia skrzydła RU bez uderzenia w przeszkodę g."""
        z = self.c['drzwi_ru']
        x, y = z['zawias']
        for a in range(0, 181):
            leaf = LineString([(x, y), (x+z['szer']*math.cos(math.radians(a)), y+z['szer']*math.sin(math.radians(a)))]).buffer(30)
            if leaf.intersects(g):
                return a-1
        return 180

    def choinki(self):
        """Choinka A przy przeszkleniu O5; B w narożniku przy SZ4 — fotelik na święta przestawiony pod kominek."""
        out = {}
        for k in ('A', 'B'):
            c = self.c['choinki'][k]
            g = self.choinka(k)
            xy = self.c['fotelik']['xy']
            if k == 'B':
                self.c['fotelik']['xy'] = self.c['fotelik']['swieta_xy']
            p = self.przeszkody('fotelik', k, swieta=True)
            self.c['fotelik']['xy'] = xy
            kol = [x for x in self.kolizje(p) if 'choinka' in x]
            zas = [z for z in (self.zaslona, box(*self.karnisz_jad['rect'][:2], *self.karnisz_jad['rect'][2:])) if g.intersects(z)]
            okno = g.intersects(box(self.okno_jad['rect'][0], self.okno_jad['rect'][1], self.okno_jad['rect'][2], self.okno_jad['rect'][3]+150))
            out[k] = dict(c=c, kolizje=kol, zaslona=bool(zas), drzwi=self.drzwi_max_kat(g), okno_jadalni=okno,
                          od_sofy=g.distance(self.sofa[2]), od_krzesel=min(g.distance(k) for k in self.stol_swieta[1]),
                          drogi={n: self.przepust(st, cel or self.cel_szezlongu, p) for n, (st, cel, _) in self.DROGI.items()})
        return out

    def dopasowanie_sof(self):
        """Każdy model w tym samym miejscu (od strony okna): przejścia, kolizje, kąt, robot."""
        base, pod = dict(self.c['sofa']), self.c.get('podnozek')
        out = []
        for m in self.c['sofy']:
            dl, wys, gl = m['wym']
            y0 = base['y'][0]
            self.c['podnozek'] = pod if m['kod'] == 'SOFIA' else None        # puf Sofia tylko w zestawie Sofia
            self.c['sofa'] = dict(base, y=[y0, y0+dl], glebokosc=gl, otomana=bool(wys),
                                  szezlong={'dl': wys or gl, 'szer': m['otomana'] or 1})
            p = self.przeszkody('fotelik')
            r = {d['nazwa']: d['mm'] for d in self.scenariusze('fotelik')}
            out.append(dict(m, koniec=y0+dl, kolizje=self.kolizje(p), drogi=r,
                            do_choinki_B=round(self.sofa[2].distance(self.choinka('B'))),
                            miejsca=(3 if dl < 3000 else 4)+(0 if wys else 0)))
        self.c['sofa'], self.c['podnozek'] = base, pod
        return out

    def drzwi_wolne(self, wariant='fotelik'):
        return self.drzwi_max_kat(unary_union(list(self.przeszkody(wariant).values())))

    def wiersze(self):
        """Scenariusze etapu 1 dla układu z fotelikiem: (nr, scenariusz, wynik, próg, ustalenie)."""
        sc = {d['nazwa']: d['mm'] for d in self.scenariusze('fotelik')}
        pu = {d['nazwa']: d['mm'] for d in self.scenariusze('pufa')}
        f = {r['miejsce']: r for r in self.film()}
        kat = max(r['kat'] for r in f.values())
        os_ = min(f.values(), key=lambda r: r['kat'])            # miejsce na osi ekranu
        rtv = self.e-self.c['rtv']['gl']
        szuflada = round(rtv-400-self.stolik.bounds[2])
        zas = round(self.sofa[2].bounds[1]-self.karnisz['rect'][3])
        d = self.drzwi_wolne()
        L = self.c['progi']
        return [
            (1, 'Film, 5 osób, ekran 100″', f"{os_['odl']/1000:.2f} m".replace('.', ','), '1,2–1,9 × przekątna',
             f"Pole widzenia {os_['fov']:.0f}° z miejsca na osi ekranu. Największy kąt do osi ekranu {kat:.0f}° (fotelik). Oś ekranu +"
             + f"{self.tv_srodek[2]/1000:.2f}".replace('.', ',')),
            (2, 'Goście: jadalnia → drzwi tarasowe', sc['jadalnia – drzwi tarasowe'], L['droga'], f"Najwęższe między fotelikiem a narożnikiem kominka. Z pufą {pu['jadalnia – drzwi tarasowe']}"),
            (3, 'Dojście do miejsc na sofie', sc['jadalnia – miejsce 1 na sofie'], L['przejscie'], 'Między fotelikiem a stolikiem, bez przestawiania mebli'),
            (4, 'Sofa – stolik', sc['sofa – stolik'], '350–450', 'Stolik owalny, nogi mijają się bez zahaczania'),
            (5, 'Dokładanie drewna, szyba kominka', sc['szyba kominka – najbliższy mebel'], self.c['kominek_strefa'], 'Wolne przed szybą S. Strefę potwierdzić w karcie wkładu'),
            (6, 'Szuflada RTV otwarta 400', szuflada, 750, 'Między otwartą szufladą a stolikiem'),
            (7, 'Zasłony: zasunięcie przy sofie', zas, 40, 'Szezlong nie dotyka zasłony. Pakiet zasłony 520 przy ścianie zach.'),
            (8, 'Drzwi tarasowe RU otwarte', f'{min(d, 90)}°', '90°', 'Skrzydło nie uderza w meble. Kierunek otwierania do potwierdzenia'),
            (9, 'Robot sprzątający', f"{self.c['sofa']['nogi']} pod sofą", 'prześwit 100',
             'Sofia stoi na nóżkach 2,5 cm: robot jej nie podjedzie, sprząta wokół. Wjeżdża pod fotelik. Pod RTV prześwit 120 mm'),
        ]

    def errors(self):
        err = []
        lim = self.c['progi']
        for w in ('fotelik', 'pufa'):
            err += [f'{w}: {k}' for k in self.kolizje(self.przeszkody(w))]
            for s in self.scenariusze(w):
                if s['mm'] < s['prog']:
                    err.append(f"{w}: {s['nazwa']} {s['mm']} < {s['prog']}")
        for r in self.film():
            if r['kat'] > lim['kat_tv']:
                err.append(f"kąt widzenia {r['miejsce']} {r['kat']:.0f}°")
        S, W = self.strefa_kominka()
        for w in ('fotelik', 'pufa'):
            for k, g in self.przeszkody(w).items():
                if k != 'kominek' and (g.intersects(S) or g.intersects(W)):
                    err.append(f'{w}: w strefie kominka: {k}')
        for k, g in (('sofa', self.sofa[2]), ('fikus', self.fikus_korona)):
            if g.intersects(self.zaslona.buffer(40)):
                err.append('zasłona zahacza o '+k)
        if self.drzwi_sektor.intersects(unary_union([g for k, g in self.przeszkody().items()])):
            err.append('skrzydło RU zablokowane')
        dx, dy = self.c['dywan']['x'], self.c['dywan']['y']
        if self.drzwi_sektor.intersection(box(dx[0], dy[0], dx[1], dy[1])).area > 1:
            err.append('dywan w polu otwierania skrzydła RU')               # skrzydło nad dywanem 12 mm może trzeć
        if self.rtv.intersects(unary_union(self.kolumny)):
            err.append('kolumny na szafce')
        t = self.c['tv']
        if t['wym'][0] > self.c['panel_tv']['y'][1]-self.c['panel_tv']['y'][0]-200:
            err.append('panel węższy niż TV + 2 × 100')
        if t['spod'] < self.c['rtv']['h']+80:
            err.append('TV za nisko nad szafką')
        return err

    def scena(self):
        """Dane do wizualizacji (Blender czyta JSON, bez yaml i shapely)."""
        c = self.c
        e = self.wyp['J-STOL']
        return dict(
            salon=list(self.poly.exterior.coords), jadalnia=list(self.jad.exterior.coords), H=self.h, E=self.e, S=self.s,
            W=self.arch['sciany']['SZ5']['rdzen'][0][2]+15, O5=self.okno, O6=self.okno_jad, kominek=self.kominek, karnisz=self.karnisz,
            sofa=c['sofa'], podnozek=c.get('podnozek'), fotelik=dict(c['fotelik'], kat=self.kat_fotela), pufa=c['pufa'], stolik=c['stolik'], dywan=c['dywan'],
            oswietlenie=c['oswietlenie'], tv=c['tv'], panel=c['panel_tv'], rtv=c['rtv'], kolumny=c['kolumny'], fikus=c['fikus'], choinki=c['choinki'],
            drzwi_ru=c['drzwi_ru'], granica_p2=self.arch['posadzki']['P2']['granica_y'],
            stol=dict(xy=e['xy'], wym=self.kat[e['typ']]['wym']), krzesla=[[x, y] for x in (7500, 8250, 9000) for y in (-10880, -12340)],
            krzeslo=self.kat['MEB-KRZ-JENNA']['wym'],
            punkty={**self.punkty(), "J4d": self.punkty("1.10")["J4d"]})

    def punkty(self, pom="1.09"):
        import json
        pk = json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
        return {k: v[2:5] for k, v in pk.items() if v[0] == pom}


if __name__ == '__main__':
    s = Salon()
    print('błędy:', s.errors())
    for r in s.film():
        print(f"{r['miejsce']:<10} odl. {r['odl']:.0f}  kąt {r['kat']:.0f}°  pole widzenia {r['fov']:.0f}°  w pionie {r['pion']:.1f}°")
    for w in ('fotelik', 'pufa'):
        print(w, s.scenariusze(w))

    for k, v in s.choinki().items():
        print('choinka', k, {q: (round(x) if isinstance(x, float) else x) for q, x in v.items() if q != 'c'})
    for m in s.dopasowanie_sof():
        print(m['kod'], m['koniec'], m['kolizje'], m['drogi'], 'choinka B', m['do_choinki_B'])
    print('kąt fotela', round(s.kat_fotela))
    import json
    out = ROOT/'Srodowisko/_build/S1'
    out.mkdir(parents=True, exist_ok=True)
    (out/'scena.json').write_text(json.dumps(s.scena(), ensure_ascii=False, indent=1), 'utf8')
    print('scena.json zapisana')
