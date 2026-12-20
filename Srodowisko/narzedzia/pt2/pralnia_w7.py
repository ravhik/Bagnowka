"""1.03 W7 • geometria słupka AGD, suszarek i półek oraz 12 scenariuszy. Wymiary w mm.

Dane w 1.03_Pralnia/W7/w7.yaml, elementy bez zmian z pokoj.yaml (W6). Nie zapisuje do bazy domu."""
import math
from itertools import combinations

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from pralnia_funkcja import ROOM, Pralnia, read

W7 = ROOM/'W7'


class PralniaW7(Pralnia):
    def __init__(self, wariant=None):
        super().__init__()
        self.c = read(W7/'w7.yaml')
        self.wariant = wariant or self.c['wybrany']
        self.v = self.c['warianty'][self.wariant]
        s = self.c['slupek']
        g = super().shapes
        self.g = {k: g[k] for k in ('R-TECH', 'R02', 'R00')}
        self.y0 = g['R02'].bounds[3]-s['bok']-self.v['przesuniecie']    # lewy bok słupka
        self.nl = self.y0+s['bok']
        self.np = self.nl+s['nisza']
        self.yp = self.np+s['bok']                                       # początek strefy suszenia
        self.yk = g['R00'].bounds[1]                                     # osłona KS1
        self.os = (self.nl+self.np)/2
        self.lico = self.w+s['glebokosc']
        z = self.f['zsyp']
        self.zsyp = (z['os'][1]-z['odbiornik'][0]/2, z['os'][1]+z['odbiornik'][0]/2)

    # --- elementy stałe, każdy jako (x0, y0, z0, x1, y1, z1) ---
    @property
    def agd(self):
        s = self.c['slupek']
        out, z = {}, 0
        for k in ('pralka', 'suszarka'):
            p = self.catalog[s[k]]
            w, d, h = map(int, p['wym'].split('×'))
            if k == 'suszarka':
                z += s['lacznik']['wym'][2]
            out[k] = dict(box=(self.lico-d, self.os-w/2, z, self.lico, self.os+w/2, z+h),
                          drzwi=self.lico-d+p['glebokosc_z_drzwiami'], otwarte=self.lico-d+p['glebokosc_otwarte'],
                          zawias=p['zawias'], masa=p['masa_kg'], h=h)
            z += h
        return out

    @property
    def wysokosc_slupka(self):
        return self.agd['suszarka']['box'][5]

    @property
    def suszarki(self):
        s = self.c['suszarki']
        y = (self.yp+self.yk)/2
        a, b = y-s['szerokosc']/2, y+s['szerokosc']/2
        for z in s['poziomy']:
            yield dict(z=z, y=(a, b), otwarta=(self.w, a, z-s['ramka'], self.w+s['wysieg'], b, z+s['ramka']/2),
                       zlozona=(self.w, a, z-s['zwis'], self.w+s['zlozona'], b, z+s['ramka']/2))

    @property
    def polki(self):
        p = self.c['polki_ks1']
        x0, x1 = p['x']
        for z in p['poziomy']:
            yield (x0, self.n-p['glebokosc'], z, x1, self.n, z+p['grubosc'])
        q = p['szersza']
        yield (q['x0'], self.n-q['glebokosc'], q['z'], x1, self.n-p['glebokosc'], q['z']+p['grubosc'])

    @property
    def kosze(self):
        cfg = self.f['blat']
        _, d, h = map(int, self.catalog[cfg['kosz']]['wym'].split('×'))
        w, a = self.v['kosz'], self.g['R02'].bounds[1]
        luz = (self.y0-a-4*w)/5
        x = self.g['R02'].bounds[2]-cfg['cofniecie']
        for i, n in enumerate(cfg['kosze']):
            y = a+luz+i*(w+luz)
            yield n, (x-d, y, 0, x, y+w, h), luz

    @property
    def co02(self):
        x0, y0, z0, x1, y1, z1 = self.equipment['CO02']['box']
        return (x0, y0+self.v['co02'], z0, x1, y1+self.v['co02'], z1)

    @property
    def stale(self):
        """Zabudowa i urządzenia w pozycji codziennej, wszystko złożone."""
        s, w, h = self.c['slupek'], self.w, self.height
        a, top = self.g['R02'].bounds[1], self.rows['R02'][6]
        blat = self.f['blat']
        zs, cb = self.f['zsyp'], self.f['wiszaca']
        sr, sz, bl = self.c['serwis'], s['szafka'], s['blenda']
        d = self.deska_zlozona
        out = {
            'szafa RPral': (w, self.s, 0, w+self.f['technika']['szafka']['glebokosc'], a, h),
            'blat': (w, a, top-blat['gr'], self.g['R02'].bounds[2], self.y0, top),
            'CO02': self.co02,
            'szafka otwarta': (w, cb['y'][0], cb['z'][0], w+cb['glebokosc'], cb['y'][1], h),
            'zsyp': (w, self.zsyp[0], zs['spod'], w+zs['odbiornik'][1], self.zsyp[1], h),
            'lewy bok': (w, self.y0, 0, self.lico, self.nl, h),
            'prawy bok': (w, self.np, 0, self.lico, self.yp, h),
            'łącznik': (self.lico-s['lacznik']['wym'][1], self.os-s['lacznik']['wym'][0]/2, self.agd['pralka']['h'],
                        self.lico, self.os+s['lacznik']['wym'][0]/2, self.agd['suszarka']['box'][2]),
            'blenda': (self.lico-19, self.nl, bl['spod'], self.lico, self.np, bl['gora']),
            'szafka górna': (w+s['odpowietrzenie_tyl'], self.nl, sz['spod'], self.lico, self.np, h),
            'półka nad suszarkami': (w, self.yp, self.c['polka_nad']['z'], w+self.c['polka_nad']['glebokosc'], self.yk,
                                     self.c['polka_nad']['z']+self.c['polka_nad']['grubosc']),
            'osłona KS1': (*self.g['R00'].bounds[:2], 0, *self.g['R00'].bounds[2:], h),
            'deska na wieszaku': d,
        }
        if self.y0-self.zsyp[1] > 100:
            out['szafka serwisowa, dół'] = (w, self.zsyp[1], sr['dol']['z'][0], w+sr['dol']['glebokosc'], self.y0, sr['dol']['z'][1])
            out['szafka serwisowa, góra'] = (w, self.zsyp[1], sr['gora']['z'][0], w+zs['odbiornik'][1], self.y0, h)
        for k, v in self.agd.items():
            out[k] = v['box']
        for n, b, _ in self.kosze:
            out['kosz '+n] = b
        for i, r in enumerate(self.suszarki, 1):
            out[f'suszarka ścienna {i}'] = r['zlozona']
        for i, b in enumerate(self.polki, 1):
            out[f'półka KS1 {i}'] = b
        return out

    @property
    def deska_zlozona(self):
        d = self.c['deska']
        q = d['przechowanie']
        return (self.e-q['glebokosc'], q['y0'], q['z'], self.e, q['y0']+d['zlozona'][0], q['z']+d['zlozona'][1])

    @property
    def deska_otwarta(self):
        d = self.c['deska']
        x1 = self.e-d['od_sciany']
        return (x1-d['blat'][1], d['y'][0], 0, x1, d['stacja_y'][1], d['gora'])

    # --- miary ---
    @property
    def strefa(self):
        """Szerokość między słupkiem a osłoną KS1 oraz do ściany z oknem."""
        return self.yk-self.yp, self.n-self.yp

    def przejscie(self, y0, y1, zachod, wschod, glowa=1800):
        """Najmniejsza szerokość wolna między przeszkodami zachodnimi i wschodnimi w pasie y0–y1."""
        pas = lambda b: b[1] < y1 and b[4] > y0 and b[2] < glowa
        return min([b[0] for b in wschod if pas(b)]+[self.e])-max([b[3] for b in zachod if pas(b)]+[self.w])

    def zasieg(self, z):
        """Poziomy zasięg chwytu od barku na wysokości z, stojąc prosto."""
        o = self.c['osoba']
        r, dz = o['chwyt']*o['wzrost'], z-o['bark']*o['wzrost']
        return math.sqrt(r*r-dz*dz) if abs(dz) < r else 0

    def stabilnosc(self, rama=True):
        r, s, a = self.c['rama'], self.c['slupek'], self.agd
        up = r['plyta'][2]+r['mata']+r['podnies'] if rama else 0
        rows = [(a['pralka']['masa'], a['pralka']['box'][2]+r['srodek_pralki']+up),
                (s['lacznik']['masa_kg'], a['pralka']['h']+21+up),
                (a['suszarka']['masa'], a['suszarka']['box'][2]+r['srodek_suszarki']+up)]
        if rama:
            rows.append((r['masa_kg'], 30))
        m = sum(v for v, _ in rows)
        h = sum(v*z for v, z in rows)/m
        px, py = (q/2 for q in r['rozstaw_kol'])
        arm = min(px, py)
        return dict(masa=m, srodek=h, kat=math.degrees(math.atan(arm/h)), sila=m*9.81*px/r['uchwyt_z'],
                    sila_bok=m*9.81*py/r['uchwyt_z'], toczenie=m*9.81*.05,
                    prog=math.sqrt(px*px+h*h)-h)     # podniesienie środka ciężkości potrzebne do wywrócenia

    @property
    def drzwi_swiatlo(self):
        hx = self.door['skrzydlo']['zawias'][0]
        return hx-44-(hx-self.door['skrzydlo']['szer'])

    def scenariusze(self):
        s, c = self.stale, self.c
        w, e, lim = self.w, self.e, c['progi']
        a = self.agd
        top = self.g['R02'].bounds[2]
        sciana_z = [b for k, b in s.items() if k != 'deska na wieszaku']
        wsch = [s['deska na wieszaku']]
        drzwi = [(self.lico, self.nl, 0, max(v['drzwi'] for v in a.values()), self.np, 1700)]
        zach = sciana_z+drzwi
        # Pas stania przed suszarkami kończy się na licu najszerszej półki przy oknie.
        kraniec = self.n-c['polki_ks1']['szersza']['glebokosc']
        lewa, strefa = (self.g['R02'].bounds[1], self.y0), (self.yp, kraniec)
        slup = (self.y0, self.yp)
        deska = [self.deska_otwarta]
        ot = max(v['otwarte'] for v in a.values())
        agd90 = zach+[(self.lico, self.nl, 0, ot, self.np, 1700)]
        susz = list(self.suszarki)
        # Pranie wisi pod rozłożonymi prętami, do głębokości ich wysięgu.
        mokre = zach+[(*r['otwarta'][:2], 100, *r['otwarta'][3:5], r['z']) for r in susz]
        T = c['rama']['wysuw']
        wys = sciana_z+[(self.lico+T-600, self.nl, 0, drzwi[0][3]+T, self.np, 1750)]
        z = self.f['zsyp']
        klapa = w+z['odbiornik'][1]+z['gora']-z['spod']
        kosz_dx = self.f['blat']['wyjecie']
        gora = susz[1]['z']
        P = self.przejscie
        row = lambda nr, n, mm, prog, opis: dict(nr=nr, nazwa=n, mm=round(mm), prog=prog, ok=mm >= prog, opis=opis)
        return [
            row(1, 'Wszystko złożone', P(self.s+800, kraniec, zach, wsch), lim['droga'],
                f"Przy blacie {P(*lewa, zach, wsch):.0f}, przy słupku {P(*slup, zach, wsch):.0f}, przy suszarkach {P(*strefa, zach, wsch):.0f}, przy półkach i oknie {P(kraniec, self.n, zach, wsch):.0f}."),
            row(2, 'Otwarta klapa zsypu', P(*self.zsyp, zach, wsch), lim['droga'],
                f"Klapa w górę, dolna krawędź na +{z['gora']}, wystaje {klapa-top:.0f} przed blat. Osoba do 1,80 m przechodzi pod nią."),
            row(3, 'Otwarte drzwi pralki i suszarki', P(*slup, agd90, wsch), lim['osoba'],
                'Oba do 90°. Pralka otwiera się w lewo, suszarka w prawo, na różnych wysokościach.'),
            row(4, 'Przekładanie prania', P(*slup, zach, wsch), lim['droga'],
                f"Jedna osoba przed słupkiem, kosz na wysuniętej półce +{a['pralka']['h']}. Drzwi suszarki na +{a['suszarka']['box'][2]}, środek bębna ok. +1250."),
            row(5, 'Oba poziomy suszarek z praniem', P(*strefa, mokre, wsch), lim['droga'],
                'Najpierw wieszać na górze przy złożonym dole, potem rozłożyć dolną.'),
            row(6, 'Długie ubrania', P(*strefa, mokre, wsch), lim['droga'],
                f"Dolna złożona. Pod górnymi prętami {gora-c['suszarki']['ramka']:.0f} do posadzki."),
            row(7, 'Rozłożona deska', P(*strefa, zach, deska), lim['prasowanie'],
                f"Suszarki złożone. Przy słupku {P(*slup, zach, deska):.0f}, tylko przejście."),
            row(8, 'Prasowanie i suszenie razem', P(*strefa, mokre, deska), lim['prasowanie'],
                f"Osoba między praniem a deską. Drzwi AGD muszą być zamknięte: przy otwartych zostaje {P(*slup, agd90, deska):.0f}."),
            row(9, 'Słupek wysunięty do serwisu', P(*slup, wys, wsch), lim['osoba'],
                f"Wysuw {T}, deska na wieszaku. Za urządzeniami {s['pralka'][0]-w+T:.0f}, wejście od strony suszarek {self.strefa[0]:.0f} po zdjęciu boku."),
            row(10, 'Rewizja KS1', self.strefa[0], lim['osoba'],
                f"Drzwiczki {c['polki_ks1']['rewizja_ks1'][1]-c['polki_ks1']['rewizja_ks1'][0]} × 300 w osłonie pionu, naprzeciw czyszczaka +300. Dolna suszarka złożona kończy się na +{susz[0]['z']-c['suszarki']['zwis']}."),
            row(11, 'RPral i rozdzielacz CO02', P(*lewa, zach, wsch), lim['droga'],
                f"Jak w W6. Przy koszu wysuniętym o {kosz_dx} zostaje {P(*lewa, zach, wsch)-kosz_dx+self.f['blat']['cofniecie']:.0f}."),
            row(12, 'Wyniesienie AGD', self.drzwi_swiatlo, 598+100,
                'Światło drzwi D-1.03 przy skrzydle 90°. Urządzenia osobno, pionowo. Przed wyniesieniem zdjąć suszarkę z pralki.'),
        ]

    def errors(self):
        c, lim, err = self.c, self.c['progi'], []
        s = self.stale
        pokoj = (self.w, self.s, 0, self.e, self.n, self.height)
        for k, b in s.items():
            if any(b[i] < pokoj[i]-.01 for i in range(3)) or any(b[i] > pokoj[i]+.01 for i in (3, 4, 5)):
                err.append('poza pokojem: '+k)
        kol = lambda p, q: all(p[i] < q[i+3]-.01 and q[i] < p[i+3]-.01 for i in range(3))
        for (k, p), (j, q) in combinations(s.items(), 2):
            if kol(p, q):
                err.append(f'{k} × {j}')
        # Suszarki rozłożone i wiszące pranie wobec zabudowy, półek i deski w użyciu.
        for r in self.suszarki:
            zaj = (*r['otwarta'][:2], 100, *r['otwarta'][3:5], r['otwarta'][5])
            for k, b in s.items():
                if not k.startswith('suszarka ścienna') and kol(zaj, b):
                    err.append('pranie × '+k)
            if kol(zaj, self.deska_otwarta):
                err.append('pranie × deska')
        netto = self.strefa[0]
        if netto-c['suszarki']['szerokosc_max'] < 2*lim['luz_suszarki']:
            err.append('suszarka nie mieści się w strefie')
        a, b = c['suszarki']['poziomy']
        if b-c['suszarki']['zwis'] < a+c['suszarki']['ramka']:
            err.append('złożona górna suszarka zachodzi na dolną')
        if min(self.nl-self.y0, self.np-self.nl-598) < 2*lim['luz_nisza']-4:
            err.append('luz słupka')
        rama = c['rama']
        if self.wysokosc_slupka+rama['plyta'][2]+rama['mata']+rama['podnies'] >= c['slupek']['blenda']['spod']:
            err.append('blenda nie przepuszcza podniesionego słupka')
        if self.co02[4] > self.y0 or self.zsyp[1] > self.y0:
            err.append('słupek zasłania CO02 lub zsyp')
        if any(v[2] < lim['kosze_luz'] for v in self.kosze):
            err.append('luz koszy')
        if self.y0-self.g['R02'].bounds[1] < lim['blat_min']:
            err.append('za krótki blat')
        if self.serwis_syfon > c['serwis']['odplyw_max']:
            err.append('syfon za wysoko')
        kx0, kx1, kz0, kz1 = c['polki_ks1']['rewizja_ks1']
        ks = self.b['instalacje']['piony']['KS1']['rury'][0]
        if not (kx0 < ks[0]-ks[4]/2 and kx1 > ks[0]+ks[4]/2-.01 and kz0 < self.f['ks1']['rewizja_z'] < kz1
                and kz1 <= a-c['suszarki']['zwis']+20 and kx0 >= self.w+c['suszarki']['zlozona']):
            err.append('rewizja KS1 zasłonięta')
        p = c['polki_ks1']
        if p['x'][1] > self.window['rect'][0] or p['szersza']['x0'] < self.w+c['suszarki']['wysieg']:
            err.append('półki KS1 w świetle okna lub w wysięgu suszarek')
        if p['x'][1]-p['szersza']['x0'] < p['stacja']['wym'][0] or p['szersza']['glebokosc'] < p['stacja']['wym'][1]:
            err.append('stacja parowa nie mieści się na półce')
        if p['poziomy'][1]-p['poziomy'][0]-p['grubosc'] < p['stacja']['wym'][2]:
            err.append('stacja parowa za wysoka')
        wp = Point(self.water['WP1']['xy'])
        tor = [LineString([(self.lico+40-rama['rozstaw_kol'][0], y), (self.lico+40+rama['wysuw'], y)]).buffer(rama['kolo'][1]/2)
               for y in (self.os-rama['rozstaw_kol'][1]/2, self.os+rama['rozstaw_kol'][1]/2)]
        if any(t.distance(wp.buffer(68)) < 10 for t in tor):
            err.append('koło ramy na wpuście WP1')
        if wp.x-68 < self.lico:
            err.append('słupek na wpuście')
        st = self.stabilnosc()
        if st['kat'] < lim['wywrocenie_stopnie'] or st['sila'] < lim['sila_zapas']*st['toczenie']:
            err.append('stateczność wysuwanego słupka')
        if self.deska_otwarta[1]-self.drzwi_koniec < 100 or self.deska_zlozona[1]-self.drzwi_koniec < 100:
            err.append('deska w łuku drzwi')
        for q in self.scenariusze():
            if not q['ok']:
                err.append(f"scenariusz {q['nr']}: {q['mm']} < {q['prog']}")
        # Droga do okna i do suszarek, osoba Ø600.
        r = self.limits['osoba']/2
        plan = unary_union([box(b[0], b[1], b[3], b[4]) for b in s.values() if b[2] < 1800])
        mid = sum(self.door['rect'][::2])/2
        tr = LineString([(mid, self.s+r+1), (mid, -7200), (12950, -6900), (13000, -5300)]).buffer(r)
        if tr.intersects(plan) or not box(self.w, self.s, self.e, self.n).covers(tr):
            err.append('droga do okna')
        return err

    @property
    def serwis_syfon(self):
        return 950

    @property
    def drzwi_koniec(self):
        d = self.door['skrzydlo']
        return d['zawias'][1]+d['szer']

    def bilans(self):
        """Przechowywanie, blaty i suszenie w W6 i W7."""
        w6, s = self.f['agd'], self.c['slupek']
        g6 = super().shapes
        l6 = g6['R01'].bounds[3]-g6['R01'].bounds[1]-20
        h = self.height
        z = [*w6['polki'], h]
        gr = w6['grubosc']
        polki6 = l6*w6['glebokosc_polek']*3/1e6
        v6 = sum(l6*w6['glebokosc_polek']*(b-a-gr) for a, b in zip(z, z[1:]))/1e9
        szuf = 2*590*550*210/1e9
        q, p = self.c['polka_nad'], self.c['polki_ks1']
        pola = [(b[3]-b[0])*(b[4]-b[1]) for b in self.polki]
        pola[0] += pola.pop()
        lv = [*p['poziomy'], h]
        v_ks = sum(a*(b-c-p['grubosc']) for a, c, b in zip(pola, lv, lv[1:]))/1e9
        nad = self.strefa[0]*q['glebokosc']
        sz = s['szafka']
        szafka = (s['nisza']-2*sz['plyta'])*(s['glebokosc']-s['odpowietrzenie_tyl']-sz['front']-8)*(h-sz['spod']-2*sz['plyta'])/1e9
        top = self.g['R02'].bounds
        blat7 = (top[2]-top[0])*(self.y0-top[1])
        if self.y0-self.zsyp[1] > 100:
            blat7 -= (self.y0-self.zsyp[1])*self.c['serwis']['dol']['glebokosc']
        return dict(polki6=polki6, polki7=(sum(pola)+nad)/1e6, v6=v6+szuf, szuflady6=szuf,
                    v7=v_ks+nad*(h-q['z']-q['grubosc'])/1e9+szafka, szafka7=szafka,
                    blat6=(top[2]-top[0])*(g6['R02'].bounds[3]-18-top[1])/1e6, blat6_agd=1270*730/1e6, blat7=blat7/1e6,
                    suszenie6=6*.582, suszenie7=2*self.c['suszarki']['metry'])


if __name__ == '__main__':
    bad = False
    for k in 'ABC':
        p = PralniaW7(k)
        print(f'\nWariant {k}: strefa suszenia {p.strefa[0]:.0f} / {p.strefa[1]:.0f}, blat {p.y0-p.g["R02"].bounds[1]:.0f}, luz koszy {next(p.kosze)[2]:.1f}')
        print('  błędy:', p.errors())
    p = PralniaW7()
    for q in p.scenariusze():
        print(f"{q['nr']:>2} {q['nazwa']:<34}{q['mm']:>6} mm  próg {q['prog']}  {'OK' if q['ok'] else 'NIE'}  {q['opis']}")
    print({k: round(v, 2) for k, v in p.bilans().items()})
    for r in (True, False):
        print('rama' if r else 'bez ramy', {k: round(v, 1) for k, v in p.stabilnosc(r).items()})
    for z in (1000, 1700, 1850, 1950):
        print('zasięg', z, round(p.zasieg(z)))
    print('słupek', p.wysokosc_slupka, 'drzwi', p.drzwi_swiatlo)
    raise SystemExit(bool(p.errors()))
