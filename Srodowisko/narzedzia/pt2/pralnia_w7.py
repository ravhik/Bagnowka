"""1.03 W7 • geometria słupka AGD, suszarek, półek i przyłączy oraz 12 scenariuszy. Wymiary w mm.

Układ W7 w 1.03_Pralnia/pokoj.yaml → funkcja_pralni.w7 (zatwierdzony 2026-12-21), elementy bez zmian i punkty sprzed W7 z archiwum W6."""
import math
from itertools import combinations

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from pralnia_funkcja import ROOM, Pralnia, read



def styk(p, q):
    """Wspólna objętość dwóch prostopadłościanów."""
    return all(p[i] < q[i+3]-.01 and q[i] < p[i+3]-.01 for i in range(3))


class PralniaW7(Pralnia):
    def __init__(self):
        super().__init__()
        self.c = read(ROOM/'pokoj.yaml')['funkcja_pralni']['w7']
        s = self.c['slupek']
        g = super().shapes
        self.g = {k: g[k] for k in ('R-TECH', 'R02', 'R00')}
        z = self.f['zsyp']
        self.y0 = z['os'][1]+self.c['zsyp']['bok_od_osi']        # lewy bok słupka, wspólny z zsypem
        self.nl = self.y0+s['bok']
        self.np = self.nl+s['nisza']
        self.yp = self.np+s['bok_prawy']                          # początek strefy suszenia
        self.yk = g['R00'].bounds[1]                              # osłona KS1
        self.os = (self.nl+self.np)/2
        self.lico = self.w+s['glebokosc']
        self.zsyp = (z['os'][1]-z['odbiornik'][0]/2, self.y0)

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
        w, d, h = self.c['blat']['kosz']
        a = self.g['R02'].bounds[1]
        luz = (self.y0-a-4*w)/5
        x = self.g['R02'].bounds[2]-cfg['cofniecie']
        for i, n in enumerate(cfg['kosze']):
            y = a+luz+i*(w+luz)
            yield n, (x-d, y, 0, x, y+w, h), luz

    @property
    def co02(self):
        x0, y0, z0, x1, y1, z1 = self.equipment['CO02']['box']
        dy = self.c['blat']['co02_przesuniecie']
        return (x0, y0+dy, z0, x1, y1+dy, z1)

    @property
    def pr1(self):
        q = self.c['przylacze']
        return (self.w, q['y'][0], q['z'][0], self.w+q['glebokosc'], q['y'][1], q['z'][1])

    def oslona(self, y0, y1):
        q = self.c['przylacze']
        x = self.w+q['glebokosc']
        return (x, y0, q['oslona']['z'][0], x+q['oslona']['gr'], y1, q['oslona']['z'][1])

    @property
    def stale(self):
        """Zabudowa i urządzenia w pozycji codziennej, wszystko złożone."""
        s, w, h = self.c['slupek'], self.w, self.height
        a, top = self.g['R02'].bounds[1], self.rows['R02'][6]
        blat = self.f['blat']
        zs, cb = self.f['zsyp'], self.f['wiszaca']
        sz, bl = s['szafka'], s['blenda']
        lw = s['lacznik']['wym']
        out = {
            'szafa RPral': (w, self.s, 0, w+self.f['technika']['szafka']['glebokosc'], a, h),
            'blat': (w, a, top-blat['gr'], self.g['R02'].bounds[2], self.y0, top),
            'CO02': self.co02,
            'przyłącze PR1': self.pr1,
            'osłona CO02': self.oslona(a+2, self.pr1[1]-6),
            'osłona PR1': self.oslona(self.pr1[1]-4, self.y0-2),
            'szafka otwarta': (w, cb['y'][0], cb['z'][0], w+cb['glebokosc'], cb['y'][1], h),
            'zsyp': (w, self.zsyp[0], zs['spod'], w+zs['odbiornik'][1], self.zsyp[1], h),
            'lewy bok': (w, self.y0, 0, self.lico, self.nl, h),
            'prawy bok': (w, self.np, 0, self.lico, self.yp, h),
            'łącznik': (self.lico-lw[1], self.os-lw[0]/2, self.agd['pralka']['h'], self.lico, self.os+lw[0]/2, self.agd['suszarka']['box'][2]),
            'blenda': (self.lico-19, self.nl, bl['spod'], self.lico, self.np, bl['gora']),
            'szafka górna': (w+s['odpowietrzenie_tyl'], self.nl, sz['spod'], self.lico, self.np, h),
            'półka nad suszarkami': (w, self.yp, self.c['polka_nad']['z'], w+self.c['polka_nad']['glebokosc'], self.yk,
                                     self.c['polka_nad']['z']+self.c['polka_nad']['grubosc']),
            'osłona KS1': (*self.g['R00'].bounds[:2], 0, *self.g['R00'].bounds[2:], h),
            'deska złożona': self.deska_zlozona,
        }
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

    @property
    def blat_dl(self):
        return self.y0-self.g['R02'].bounds[1]

    def przejscie(self, y0, y1, zachod, wschod, glowa=1800):
        """Najmniejsza szerokość wolna między przeszkodami zachodnimi i wschodnimi w pasie y0–y1."""
        pas = lambda b: b[1] < y1 and b[4] > y0 and b[2] < glowa
        return min([b[0] for b in wschod if pas(b)]+[self.e])-max([b[3] for b in zachod if pas(b)]+[self.w])

    def najwezej(self, y0, y1, zachod, wschod, krok=10):
        """Najmniejszy prześwit na tej samej wysokości ściany, licząc co 10 mm."""
        return min(self.przejscie(y, min(y+krok, y1), zachod, wschod) for y in range(round(y0), round(y1), krok))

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
        return dict(masa=m, srodek=h, kat=math.degrees(math.atan(min(px, py)/h)), sila=m*9.81*px/r['uchwyt_z'],
                    sila_bok=m*9.81*py/r['uchwyt_z'], toczenie=m*9.81*.05)

    @property
    def drzwi_swiatlo(self):
        hx = self.door['skrzydlo']['zawias'][0]
        return hx-44-(hx-self.door['skrzydlo']['szer'])

    @property
    def drzwi_koniec(self):
        d = self.door['skrzydlo']
        return d['zawias'][1]+d['szer']

    def scenariusze(self):
        s, c, lim = self.stale, self.c, self.c['progi']
        a = self.agd
        top = self.g['R02'].bounds[2]
        nazwa = 'deska złożona'
        sciana_z = [b for k, b in s.items() if k != nazwa]
        wsch = [s[nazwa]]
        czolo = max(v['drzwi'] for v in a.values())
        zach = sciana_z+[(self.lico, self.nl, 0, czolo, self.np, 1700)]
        # Pas stania przed suszarkami kończy się na licu najszerszej półki przy oknie.
        kraniec = self.n-c['polki_ks1']['szersza']['glebokosc']
        lewa, strefa = (self.g['R02'].bounds[1], self.y0), (self.yp, kraniec)
        slup = (self.y0, self.yp)
        deska = [self.deska_otwarta]
        agd90 = zach+[(self.lico, self.nl, 0, max(v['otwarte'] for v in a.values()), self.np, 1700)]
        susz = list(self.suszarki)
        # Pranie wisi pod rozłożonymi prętami, do głębokości ich wysięgu.
        mokre = zach+[(*r['otwarta'][:2], 100, *r['otwarta'][3:5], r['z']) for r in susz]
        T = c['rama']['wysuw']
        wys = sciana_z+[(a['pralka']['box'][0]+T, self.nl, 0, czolo+T, self.np, 1750)]
        z = self.f['zsyp']
        klapa = self.w+z['odbiornik'][1]+z['gora']-z['spod']
        dx = self.f['blat']['wyjecie']
        P = self.przejscie
        row = lambda nr, n, mm, prog, opis: dict(nr=nr, nazwa=n, mm=round(mm), prog=prog, ok=mm >= prog, opis=opis)
        return [
            row(1, 'Wszystko złożone', self.najwezej(self.s+800, kraniec, zach, wsch), lim['droga'],
                f"Przy blacie {P(*lewa, zach, wsch):.0f}, przy słupku {P(*slup, zach, wsch):.0f}, przy suszarkach {P(*strefa, zach, wsch):.0f}. Deska stoi obok okna i go nie zasłania."),
            row(2, 'Otwarta klapa zsypu', P(*self.zsyp, zach, wsch), lim['droga'],
                f"Klapa w górę, dolna krawędź na +{z['gora']}, wystaje {klapa-top:.0f} przed blat. Osoba do 1,80 m przechodzi pod nią."),
            row(3, 'Otwarte drzwi pralki i suszarki', P(*slup, agd90, wsch), lim['osoba'],
                'Oba do 90°. Pralka otwiera się w lewo, suszarka w prawo, na różnych wysokościach.'),
            row(4, 'Przekładanie prania', P(*slup, zach, wsch), lim['droga'],
                f"Jedna osoba przed słupkiem, kosz na wysuniętej półce +{a['pralka']['h']}. Środek bębna suszarki ok. +1250."),
            row(5, 'Oba poziomy suszarek z praniem', P(*strefa, mokre, wsch), lim['droga'],
                'Najpierw wieszać na górze przy złożonym dole, potem rozłożyć dolną.'),
            row(6, 'Długie ubrania', P(*strefa, mokre, wsch), lim['droga'],
                f"Dolna złożona. Pod górnymi prętami {susz[1]['z']-c['suszarki']['ramka']:.0f} do posadzki."),
            row(7, 'Rozłożona deska', P(*strefa, zach, deska), lim['prasowanie'],
                f"Suszarki złożone. Przy słupku {P(*slup, zach, deska):.0f}, tylko przejście."),
            row(8, 'Prasowanie i suszenie razem', P(*strefa, mokre, deska), lim['prasowanie'],
                f"Osoba między praniem a deską. Drzwi AGD muszą być zamknięte: przy otwartych zostaje {P(*slup, agd90, deska):.0f}."),
            row(9, 'Słupek wysunięty do serwisu', P(*slup, wys, wsch), lim['osoba'],
                f"Wysuw {T}, deska złożona. Za urządzeniami {a['pralka']['box'][0]-self.w+T:.0f}, wejście od strony suszarek {self.strefa[0]:.0f} po zdjęciu boku."),
            row(10, 'Rewizja KS1', self.strefa[0], lim['osoba'],
                f"Drzwiczki 220 × 300 w osłonie pionu, naprzeciw czyszczaka +300. Dolna suszarka złożona kończy się na +{susz[0]['z']-c['suszarki']['zwis']}."),
            row(11, 'RPral, CO02 i przyłącza pralki', P(*lewa, zach, wsch), lim['droga'],
                f"Do wody i gniazd wyjąć kosz 4, do CO02 wszystkie kosze. Przy jednym wysuniętym o {dx} zostaje {P(*lewa, zach, wsch)-dx+self.f['blat']['cofniecie']:.0f}."),
            row(12, 'Wyniesienie AGD', self.drzwi_swiatlo, 598+100,
                'Światło drzwi D-1.03 przy skrzydle 90°. Urządzenia osobno, pionowo. Najpierw zdjąć suszarkę z pralki.'),
        ]

    def errors(self):
        c, lim, err = self.c, self.c['progi'], []
        s = self.stale
        pokoj = (self.w, self.s, 0, self.e, self.n, self.height)
        for k, b in s.items():
            if any(b[i] < pokoj[i]-.01 for i in range(3)) or any(b[i] > pokoj[i]+.01 for i in (3, 4, 5)):
                err.append('poza pokojem: '+k)
        for (k, p), (j, q) in combinations(s.items(), 2):
            if styk(p, q):
                err.append(f'{k} × {j}')
        # Suszarki rozłożone i wiszące pranie wobec zabudowy, półek i deski w użyciu.
        for r in self.suszarki:
            zaj = (*r['otwarta'][:2], 100, *r['otwarta'][3:5], r['otwarta'][5])
            for k, b in s.items():
                if not k.startswith('suszarka ścienna') and styk(zaj, b):
                    err.append('pranie × '+k)
            if styk(zaj, self.deska_otwarta):
                err.append('pranie × deska')
        if self.strefa[0]-c['suszarki']['szerokosc'] < 2*lim['luz_suszarki']:
            err.append('suszarka nie mieści się w strefie')
        a, b = c['suszarki']['poziomy']
        if b-c['suszarki']['zwis'] < a+c['suszarki']['ramka']:
            err.append('złożona górna suszarka zachodzi na dolną')
        sl, rama, pr = c['slupek'], c['rama'], c['przylacze']
        if sl['nisza']-598 < 2*lim['luz_nisza'] or rama['plyta'][0] > sl['nisza']-2*lim['luz_nisza']:
            err.append('luz słupka')
        if self.wysokosc_slupka+rama['plyta'][2]+rama['mata']+rama['podnies'] >= sl['blenda']['spod']:
            err.append('blenda nie przepuszcza podniesionego słupka')
        z = self.f['zsyp']
        if c['zsyp']['bok_od_osi'] < z['fi']/2+30:
            err.append('wspólny bok za blisko rury zsypu')
        # Kosze, rozdzielacz i przyłącza pod blatem.
        kosze = list(self.kosze)
        pod = self.rows['R02'][6]-self.f['blat']['gr']
        if any(v[2] < lim['kosze_luz'] for v in kosze) or pod-self.f['blat']['wzmocnienie'][1]-kosze[0][1][5] < lim['kosze_nad']:
            err.append('luz koszy')
        if self.co02[1] < self.g['R02'].bounds[1]+10 or self.co02[4] > self.pr1[1] or self.pr1[4] > self.y0:
            err.append('CO02 i PR1 nie mieszczą się obok siebie')
        if self.pr1[5] >= pod or self.pr1[1] < kosze[3][1][1]-.01 or self.pr1[4] > kosze[3][1][4]+3:
            err.append('PR1 poza koszem 4')
        if not pr['zawor_z'] < pr['syfon_z'] < pr['polka_z'] < pr['gniazda_z'] < pr['z'][1]:
            err.append('gniazda pod wodą')
        if not pr['petla_zakres'][0] <= pr['petla_z'] <= pr['petla_zakres'][1] or pr['petla_z'] <= pr['syfon_z']:
            err.append('pętla odpływu niezgodna z kartą')
        pt = c['punkty']
        for k in ('GN3', 'GN4', 'PR1'):
            if not (self.pr1[1] < pt[k][1] < self.pr1[4] and self.pr1[2] < pt[k][2] < self.pr1[5]):
                err.append(k+' poza przyłączem')
        for k in ('CO02', 'LS02', 'C430'):
            if not all(self.co02[i] <= pt[k][i] <= self.co02[i+3] for i in range(3)):
                err.append(k+' poza rozdzielaczem')
        if pt['GN5'][1]+45 > self.y0 or pt['GN6'][1]+80 > self.deska_zlozona[1]:
            err.append('gniazdo zasłonięte')
        if self.blat_dl < lim['blat_min']:
            err.append('za krótki blat')
        p = c['polki_ks1']
        kx0, kx1, kz0, kz1 = p['rewizja_ks1']
        ks = self.b['instalacje']['piony']['KS1']['rury'][0]
        if not (kx0 < ks[0]-ks[4]/2 and kx1 > ks[0]+ks[4]/2-.01 and kz0 < self.f['ks1']['rewizja_z'] < kz1
                and kz1 <= a-c['suszarki']['zwis'] and kx0 >= self.w+c['suszarki']['zlozona']):
            err.append('rewizja KS1 zasłonięta')
        if p['x'][1] > self.window['rect'][0] or p['szersza']['x0'] < self.w+c['suszarki']['wysieg']:
            err.append('półki KS1 w świetle okna lub w wysięgu suszarek')
        if p['x'][1]-p['szersza']['x0'] < p['stacja']['wym'][0] or p['szersza']['glebokosc'] < p['stacja']['wym'][1]:
            err.append('stacja parowa nie mieści się na półce')
        if p['poziomy'][1]-p['poziomy'][0]-p['grubosc'] < p['stacja']['wym'][2]:
            err.append('stacja parowa za wysoka')
        if self.deska_zlozona[0] < self.window['rect'][2]:
            err.append('deska zasłania okno')
        wp = Point(self.water['WP1']['xy'])
        tor = [LineString([(self.lico+25-rama['rozstaw_kol'][0], y), (self.lico+25+rama['wysuw'], y)]).buffer(rama['kolo'][1]/2)
               for y in (self.os-rama['rozstaw_kol'][1]/2, self.os+rama['rozstaw_kol'][1]/2)]
        if any(t.distance(wp.buffer(68)) < 10 for t in tor):
            err.append('koło ramy na wpuście WP1')
        if wp.x-68 < self.lico:
            err.append('słupek na wpuście')
        st = self.stabilnosc()
        if st['kat'] < lim['wywrocenie_stopnie'] or st['sila'] < lim['sila_zapas']*st['toczenie']:
            err.append('stateczność wysuwanego słupka')
        if self.deska_otwarta[1]-self.drzwi_koniec < 100:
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

    def bilans(self):
        """Przechowywanie, blaty i suszenie w W6 i W7."""
        w6, s = self.f['agd'], self.c['slupek']
        g6 = super().shapes
        l6 = g6['R01'].bounds[3]-g6['R01'].bounds[1]-20
        h = self.height
        z = [*w6['polki'], h]
        gr = w6['grubosc']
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
        w, d, hk = self.c['blat']['kosz']
        return dict(polki6=l6*w6['glebokosc_polek']*3/1e6, polki7=(sum(pola)+nad)/1e6, v6=v6+szuf, szuflady6=szuf,
                    v7=v_ks+nad*(h-q['z']-q['grubosc'])/1e9+szafka, szafka7=szafka,
                    blat6=(top[2]-top[0])*(g6['R02'].bounds[3]-18-top[1])/1e6, blat6_agd=1270*730/1e6,
                    blat7=(top[2]-top[0])*self.blat_dl/1e6, kosz6=300*400*500/1e6, kosz7=w*d*hk/1e6,
                    suszenie6=6*.582, suszenie7=2*self.c['suszarki']['metry'])


if __name__ == '__main__':
    p = PralniaW7()
    print(f'strefa suszenia {p.strefa[0]:.0f} / {p.strefa[1]:.0f}, blat {p.blat_dl:.0f}, luz koszy {next(p.kosze)[2]:.1f}, słupek od {p.y0:.0f} do {p.yp:.0f}, oś {p.os:.0f}')
    print('błędy:', p.errors())
    for q in p.scenariusze():
        print(f"{q['nr']:>2} {q['nazwa']:<34}{q['mm']:>6} mm  próg {q['prog']}  {'OK' if q['ok'] else 'NIE'}  {q['opis']}")
    print({k: round(v, 3) for k, v in p.bilans().items()})
    for r in (True, False):
        print('rama' if r else 'bez ramy', {k: round(v, 1) for k, v in p.stabilnosc(r).items()})
    raise SystemExit(bool(p.errors()))
