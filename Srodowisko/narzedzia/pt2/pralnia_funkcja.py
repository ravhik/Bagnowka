"""1.03 • obwiednie funkcji W6 z migawki Srodowisko/dane/pralnia_W6.yaml (W6 zastąpiona przez W7 2026-12-21). Wszystkie miary w mm.

Archiwum zawiera migawkę punktów i wody pralni sprzed wpisania W7 do bazy domu, więc kontrole W6 i porównania W6/W7
liczą się na danych W6. Obowiązujący układ (W7) jest w pokoj.yaml → funkcja_pralni.w7 i w bazie instalacji."""
import json
from pathlib import Path

import yaml
from shapely import affinity
from shapely.geometry import LineString, Point, box

ROOT = Path(__file__).resolve().parents[3]
ROOM = ROOT / '02_Kondygnacje/01_Parter/1.03_Pralnia'
BASE = ROOT / '01_Baza_Domu'
DATA = ROOT / 'Srodowisko/dane'


def read(path):
    return yaml.safe_load(path.read_text('utf8'))


def bounds(row):
    x, y, w, d = row[2:6]
    return box(x, y, x + w, y + d)


class Pralnia:
    def __init__(self):
        room = read(DATA / 'pralnia_W6.yaml')
        self.rows = room['meble']
        self.f = room['funkcja_pralni']
        self.limits = read(DATA / 'wymagania.yaml')['pralnia']
        self.catalog = read(BASE / 'katalog_produktow.yaml')['produkty']
        self.b = read(BASE / 'budynek.yaml')
        arch = read(DATA / 'architektura.yaml')
        t = arch['warstwy']['tynk_wewn']
        self.walls = self.b['sciany'] | arch['sciany']
        first = lambda k: self.walls[k]['rdzen'][0]
        self.w, self.e = first('SW09')[2]+t, first('SW11')[0]-t
        self.s, self.n = first('SW10')[3]+t, first('SZ14')[1]-t
        self.height = self.b['rzedne']['strop'][0]
        self.door = self.b['otwory']['D-1.03']
        self.window = self.b['otwory']['O3-1.03']
        self.points = json.loads((BASE / 'instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
        self.water = read(BASE / 'instalacje/wod_kan.yaml')['sanitarne']
        snap = room['migawka_bazy_w6']                          # punkty i woda 1.03 w stanie W6
        self.points = {k: v for k, v in self.points.items() if v[0] != '1.03'} | snap['punkty']
        self.water = self.water | snap['woda']
        self.vent = read(BASE / 'instalacje/wentylacja_ac.yaml')['wentylacja']['W-1.03']

    @property
    def shapes(self):
        return {k: bounds(row) for k, row in self.rows.items()}

    @property
    def ironing(self):
        cfg = self.f['deska']
        x = self.e - cfg['odsuniecie_osi']
        _, a, _, b = self.shapes['R06'].bounds
        return box(x-cfg['szerokosc'], a, x, b)

    @property
    def machines(self):
        cfg = self.f['agd']
        for name, sign in [('pralka', -1), ('suszarka', 1)]:
            obj = cfg[name]
            p = self.catalog[obj['produkt']]
            width, depth, height = map(int, p['wym'].split('×'))
            x, y = self.w + cfg['rezerwa_tyl'], obj['os']
            pivot = y + sign*self.limits['zawias_od_osi']
            yield name, box(x, y-width/2, x+depth, y+width/2), height, pivot, x+p['glebokosc_otwarte']

    @property
    def top(self):
        return self.shapes['R02']

    @property
    def baskets(self):
        cfg = self.f['blat']
        w, d, h = map(int, self.catalog[cfg['kosz']]['wym'].split('×'))
        x = self.top.bounds[2]-cfg['cofniecie']
        for i, name in enumerate(cfg['kosze']):
            y = self.top.bounds[1]+cfg['odstep']+i*(w+cfg['odstep'])
            yield name, box(x-d,y,x,y+w), h

    @property
    def fronts(self):
        cfg = self.f['technika']['szafka']
        x = self.w+cfg['glebokosc']
        y0 = self.s+cfg['blenda']+3
        y1 = self.top.bounds[1]-cfg['bok']-3
        span = (y1-y0-3)/2
        t = cfg['front']
        # Lewy front otwiera się do ściany SW10, prawy szerzej, przed wnękę nad blatem.
        out = []
        for pivot, sign, kat in zip((y0,y1),(1,-1),cfg['kat_otwarcia']):
            closed = box(x-t, min(pivot,pivot+sign*span), x, max(pivot,pivot+sign*span))
            out.append(affinity.rotate(closed, -sign*kat, origin=(x,pivot)))
        return out

    @property
    def slides(self):
        return self.catalog[self.f['agd']['wysuw']['prowadnica']]

    @property
    def pulled(self):
        """Nazwa, korpus po wysunięciu, lico drzwi po wysunięciu, para nóżek przy czole tacy."""
        cfg = self.f['agd']
        travel = self.slides['wysuw']
        front = self.shapes['R01'].bounds[2]+travel
        for name, body, *_ in self.machines:
            spec = self.catalog[cfg[name]['produkt']]
            x0,y0,x1,y1 = body.bounds
            leg = front-cfg['wysuw']['podpora_od_krawedzi']
            yield (name, box(x0+travel,y0,x1+travel,y1), x0+travel+spec['glebokosc_z_drzwiami'],
                   [Point(leg,y0+60),Point(leg,y1-60)])

    def statecznosc(self, name):
        """Moment trzymający do wywracającego bez nóżek i kotwy, obrót wokół przedniej krawędzi stelaża."""
        cfg = self.f['agd']
        w = cfg['wysuw']
        depth = self.shapes['R01'].bounds[2]-self.w
        edge = depth-w['czolo']
        mass = {n:(self.catalog[cfg[n]['produkt']]['masa_kg'], b.centroid.x-self.w) for n,b,*_ in self.machines}
        other = next(v for k,v in mass.items() if k!=name)
        m, x = mass[name]
        travel = self.slides['wysuw']
        over = m*(x+travel-edge)+w['taca_kg']*(depth/2+travel-edge)
        return (other[0]*(edge-other[1])+w['stelaz_kg']*(edge-depth/2)+w['taca_kg']*(edge-depth/2))/over

    @property
    def cabinet(self):
        cfg = self.f['wiszaca']
        return box(self.w, cfg['y'][0], self.w+cfg['glebokosc'], cfg['y'][1])

    @property
    def equipment(self):
        return self.b['instalacje']['urzadzenia']

    @property
    def din(self):
        tech = self.f['technika']
        panel = self.catalog[tech['rpral']]
        rows = [sum(tech['grupy_din'][k] for k in row) for row in tech['rzedy']]
        capacity = panel['rzedy'] * panel['miejsca']
        return rows, capacity, 100*(capacity-sum(rows))/capacity

    def measures(self):
        g = self.shapes
        front = g['R01'].bounds[2]
        folded = g['R06'].bounds[0]
        top = g['R02'].bounds[2]
        return dict(agd=folded-front, otwarte=folded-max(m[-1] for m in self.machines),
                    prasowanie=self.ironing.bounds[0]-front, blat=self.e-top,
                    kosz=self.e-max(v.bounds[2] for _,v,_ in self.baskets)-self.f['blat']['wyjecie'],
                    serwis=self.e-top,
                    wysuw=folded-max(v[2] for v in self.pulled),
                    tyl=next(self.pulled)[1].bounds[0]-top)

    def errors(self):
        g, f, lim = self.shapes, self.f, self.limits
        err = []
        room = box(self.w, self.s, self.e, self.n)
        for k, shape in g.items():
            if not room.covers(shape):
                err.append(k+' poza pokojem')
            for j in g:
                if j < k and shape.intersection(g[j]).area:
                    err.append(k+' × '+j)
        m = self.measures()
        for key, threshold in [('agd','droga'), ('blat','droga'), ('serwis','droga'),
                               ('otwarte','osoba'), ('kosz','osoba'), ('prasowanie','prasowanie')]:
            if m[key] < lim[threshold]:
                err.append('prześwit '+key)
        if g['R07'].bounds[2] > self.window['rect'][0]:
            err.append('R07 w świetle O3')
        z = f['zsyp']
        x, y = z['os']
        a, b = z['odbiornik']       # szerokość wzdłuż ściany, głębokość
        catcher = box(x-b/2, y-a/2, x+b/2, y+a/2)
        if not g['R02'].covers(catcher) or min(a,b) < z['fi'] or f['suszenie']['y'][1] >= catcher.bounds[1]:
            err.append('WK-01 poza R02 lub przy suszarce')
        if any(v < minimum for v, minimum in zip([self.top.bounds[3]-self.top.bounds[1]-f['blat']['bok'], self.rows['R02'][4],
                z['spod']-self.rows['R02'][6]], lim['czynny_blat'])):
            err.append('zajęty blat')
        if (self.top.area != self.top.envelope.area or self.top.bounds[1] != g['R-TECH'].bounds[3]
                or self.top.bounds[3] != g['R01'].bounds[1] or self.top.bounds[2]!=g['R-TECH'].bounds[2]):
            err.append('przerwany blat')
        ks = self.b['instalacje']['piony']['KS1']['rury'][0]
        if not g['R00'].covers(Point(ks[:2]).buffer(ks[4]/2)) or ks[1]-ks[4]/2-g['R00'].bounds[1]<lim['ks_otulina_i_plyta']:
            err.append('kolizja z KS1')
        tech=f['technika']
        panel=self.catalog[tech['rpral']]
        rows, _, reserve=self.din
        if sorted(k for row in tech['rzedy'] for k in row)!=sorted(tech['grupy_din']):
            err.append('brak grupy DIN lub duplikat')
        if len(rows)>panel['rzedy'] or max(rows)>panel['miejsca'] or reserve<lim['rezerwa_din_proc']:
            err.append('pojemność DIN')
        rx,ry,rz,xx,yy,zz=self.equipment['RPral']['box']
        if [yy-ry,xx-rx,zz-rz]!=list(map(int,panel['wym'].split('×'))):
            err.append('wymiar RPral')
        co=self.equipment['CO02']['box']
        cfg=f['blat']
        service=box(co[0],co[1],self.top.bounds[2],co[4])
        zlim=self.rows['R02'][6]-cfg['gr']
        if (co[5]>=zlim or not self.top.covers(service)
                or co[4]>self.top.bounds[3]-cfg['bok'] or co[1]<=yy
                or co[3]>=self.top.bounds[2]-cfg['wzmocnienie'][0]):
            err.append('CO02 poza rewizją')
        for k in ('CO02','LS02','C430'):
            px,py,pz=self.points[k][2:5]
            if not (co[0]<=px<=co[3] and co[1]<=py<=co[4] and co[2]<=pz<=co[5]):
                err.append(k+' poza CO02')
        baskets=list(self.baskets)
        prev=self.top.bounds[1]
        for j,(_,basket,bh) in enumerate(baskets):
            x0,y0,x1,y1=basket.bounds
            if (not self.top.covers(basket) or y0-prev<lim['kosze_luz']
                    or self.top.bounds[3]-cfg['bok']-y1<lim['kosze_luz']
                    or x0-co[3]<lim['kosze_od_co'] or zlim-cfg['wzmocnienie'][1]-bh<lim['kosze_nad']):
                err.append('luz kosza '+str(j+1))
            prev=y1
        if len(baskets)!=4 or baskets[0][1].intersects(service):
            err.append('dostęp do CO02')
        sc=tech['szafka']
        if (ry<self.s+sc['blenda']+sc['bok'] or xx>=self.w+sc['glebokosc']-sc['front']
                or rz<=sc['wieniec'] or zz>=sc['podzial'] or not g['R-TECH'].covers(box(rx,ry,xx,yy))):
            err.append('RPral poza szafką')
        if not (g['R00'].touches(g['R08']) and g['R08'].touches(g['R07'])
                and g['R07'].bounds[1]<ks[1]<g['R07'].bounds[3]
                and f['ks1']['rewizja_z']<self.water['PR1']['h']<self.rows['R07'][6]):
            err.append('brak miejsca na rewizję KS1')
        dryer=f['suszenie']
        sy,ey=dryer['y']
        sep=tech['przegroda']
        if not (self.s<ry<yy<sep[1]<sep[4]<sy<ey<catcher.bounds[1] and sep[3]>=self.w+dryer['wysieg']
                and sep[2]<=dryer['z']<sep[5] and rz>self.rows['R02'][6] and zz<tech['nadstawka'][2]):
            err.append('separacja suszarki i RPral')
        if xx+yy-ry>=self.e or dryer['wysieg']>self.rows['R02'][4]:
            err.append('wysięg nad przejściem')
        # Otwarta szafka między boczną ścianą szafy a obudową zsypu, suszarka ścienna pod nią.
        cab=f['wiszaca']
        cy,cy1=cab['y']
        cz,cz1=cab['z']
        if not (sep[4]<=cy<=sy<ey<=cy1<=catcher.bounds[1]):
            err.append('suszarka poza szafką wiszącą')
        if cz-dryer['z']-dryer['wysokosc']/2<lim['nad_pretami'] or cz1>self.height or cab['glebokosc']>=self.rows['R02'][4]:
            err.append('szafka wisząca')
        if [cz,*cab['polki']]!=f['agd']['polki']:
            err.append('linia półek')
        # Blat nad AGD i wysuw serwisowy.
        ag=f['agd']
        wt=ag['blat']
        under=wt['gora']-wt['gr']
        if any(under-ag['podest']-h<lim['nad_agd'] for _,_,h,*_ in self.machines):
            err.append('blat za nisko nad AGD')
        if min(ag['polki'])-wt['gora']<lim['nad_blatem_agd']:
            err.append('półka za nisko nad blatem AGD')
        ys=sorted(v for _,b,*_ in self.machines for v in b.bounds[1::2])
        left, right = g['R01'].bounds[1], g['R01'].bounds[3]-wt['bok']
        if min(ys[0]-left, ys[2]-ys[1], right-ys[3])<lim['luz_agd']:
            err.append('luz boczny AGD')
        sl=self.slides
        ln=int(sl['wym'].split('×')[0])
        depth=g['R01'].bounds[2]-self.w
        if ln+ag['wysuw']['czolo']+30>depth or wt['glebokosc_boku']>self.rows['R02'][4]:
            err.append('prowadnice w podeście')
        for name,body,tip,legs in self.pulled:
            spec=self.catalog[ag[name]['produkt']]
            if self.w+ag['rezerwa_tyl']+spec['glebokosc_z_drzwiami']>g['R01'].bounds[2]:
                err.append('drzwi przed blatem '+name)
            if sl['nosnosc_kg']<lim['zapas_prowadnic']*(spec['masa_kg']+ag['wysuw']['taca_kg']):
                err.append('nośność prowadnic '+name)
            if tip>=g['R06'].bounds[0] or any(body.intersects(g[k]) for k in ('R02','R07','R08','R06')):
                err.append('wysuw zablokowany '+name)
            wp=Point(self.water['WP1']['xy'])
            if any(p.distance(wp)<120 for p in legs):
                err.append('podpora na wpuście '+name)
            if body.centroid.x>=legs[0].x:
                err.append('podpora nie trzyma '+name)
        if m['tyl']<lim['tyl_po_wysunieciu']:
            err.append('brak dostępu za pralkę')
        if sc['blenda']+3-sc['uchwyt']<lim['luz_uchwytu']:
            err.append('uchwyt uderza w ścianę')
        if self.points['KL-1.03'][2]-40-g['R-TECH'].bounds[2]<lim['klawisz_od_frontu']:
            err.append('klawisz przy szafie')
        if not g['R07'].contains(Point(self.water['PR1']['xy'])):
            err.append('PR1 poza rewizją')
        r = lim['osoba']/2
        hx, hy = self.door['skrzydlo']['zawias']
        end = hy + self.door['skrzydlo']['szer']
        leaf = box(hx-44, hy, hx, end)
        obstacles = [*g.values(), leaf]
        def route(label, coords, extra=()):
            path = LineString(coords).buffer(r)
            if not room.covers(path) or any(path.intersects(o) for o in obstacles+list(extra)):
                err.append('droga '+label)
        # Sprawdzenie przejścia przez otwór z otwartym skrzydłem, bez okuć i klamki.
        mid = sum(self.door['rect'][::2])/2
        if mid-r < self.door['rect'][0] or mid+r > hx-44:
            err.append('wejście z koszem')
        entry = [(mid, self.s+r+1), (mid, end+400)]
        route('kosz do blatu', entry+[(12660,-6860)])
        route('rozwieszanie', entry+[(12670,-7000),(12670,-7630)])
        # Serwis po otwarciu meblowych frontów i drzwiczek RPral.
        steel=box(xx,ry,xx+yy-ry,ry+25)
        left,right=self.fronts
        if left.intersects(steel) or right.intersects(steel) or right.intersects(g['R02']):
            err.append('kolizja drzwi szafki')
        # Obwiednia skrzydła D z rezerwą na grubość.
        if min(Point(hx,hy).distance(v) for v in [left,right,steel]) < self.door['skrzydlo']['szer']+44:
            err.append('front w ruchu wejścia')
        route('szafka i RPral',[(12900,-7850),(12650,-7850)], [left,right,steel])
        route('CO02',[(12700,co[1]),(12700,co[4])], [baskets[0][1]])
        # Przy wysuniętej pralce technik pracuje od strony wejścia.
        out=next(self.pulled)
        route('serwis AGD',entry+[(12900,-6700),(12600,-6700)],[box(*out[1].bounds[:2],out[2],out[1].bounds[3])])
        route('żelazko', entry+[(12800,-6640),(12800,-5600)], [self.ironing])
        for _,basket,_ in baskets:
            x0,y0,x1,y1=basket.bounds
            yc = (y0+y1)/2
            shift=cfg['wyjecie']
            if x0+shift<self.top.bounds[2]:
                err.append('kosz pod blatem po wyjęciu')
            route('sortowanie', [(13120,-7070),(13120,yc)], [box(x0,y0,x1+shift,y1)])
        doors = []
        swing = []
        bodies = []
        for name, body, h, pivot, tip in self.machines:
            spec = self.catalog[f['agd'][name]['produkt']]
            if spec['zawias'] != ('L' if name == 'pralka' else 'P'):
                err.append('zawias '+name)
            if not g['R01'].covers(body) or f['agd']['podest']+h+30 >= min(f['agd']['polki']):
                err.append('gabaryt '+name)
            if any(body.intersects(b) for b in bodies):
                err.append('kolizja korpusów')
            bodies.append(body)
            # Konserwatywna obwiednia skrzydła do 90° i odrębna pozycja końcowa.
            front = g['R01'].bounds[2]
            dy = (tip-front)*(1 if name == 'pralka' else -1)
            swing.append(box(front,min(pivot,pivot+dy)-20,tip,max(pivot,pivot+dy)+20))
            doors.append(box(g['R01'].bounds[2],pivot-20,tip,pivot+20))
            if not body.contains(Point(self.points['ZA01'][2:4])) and name=='pralka':
                err.append('ZA01 poza pralką')
            k = 'GN3' if name == 'pralka' else 'GN4'
            if abs(body.centroid.y - self.points[k][3]) > 50:
                err.append(k+' poza osią komory')
        if doors[0].bounds[1] >= doors[1].bounds[1]:
            err.append('kolejność AGD')
        if swing[0].intersects(swing[1]):
            err.append('kolizja drzwi bębnów')
        route('otwieranie', [(13220,body.centroid.y) for body in bodies], swing)
        route('przeładunek', entry+[(13220,-6450),(13220,-5736),(12760,-5736)], doors)
        route('okno', entry+[(13000,-5250)])
        if f['suszenie']['y'][0]-100 <= self.points['GN5'][3] <= f['suszenie']['y'][1]+100:
            err.append('GN5 pod prętami')
        if {k for k,v in self.points.items() if v[0]=='1.03' and v[2]==self.e} != {'GN6','GN54'}:
            err.append('punkty na SW11')
        if self.rows['R06'][6] != f['deska']['gora']+f['deska']['szerokosc']:
            err.append('wysokość złożonej deski')
        for k in ('GN6','GN54'):
            p = Point(self.points[k][2:4])
            if p.distance(g['R06']) < lim['luz_gniazda'] or p.y < end+lim['luz_gniazda']:
                err.append(k+' za deską lub drzwiami')
        return err


def scenariusze_pralni(meble):
    """Scenariusze 1.03 do zestawienia ergonomii domu — układ W7 z pokoj.yaml (zatwierdzony 2026-12-21)."""
    from pralnia_w7 import PralniaW7
    room = read(ROOM / 'pokoj.yaml')
    if any(meble.get(k) != v for k, v in room['meble'].items()):
        raise ValueError('1.03 wymaga ponownego scalenia modelu')
    p = PralniaW7()
    if issues := p.errors():
        raise ValueError('1.03 W7: '+', '.join(issues))
    sc = {q['nr']: q for q in p.scenariusze()}
    row = lambda i, nr, txt: [i, '1.03', sc[nr]['nazwa'], sc[nr]['mm'], sc[nr]['prog'], 'OK', txt or sc[nr]['opis']]
    return [row('SC-05', 3, 'Słupek W7: drzwi pralki i suszarki otwarte do 90°, deska złożona.'),
            row('SC-06', 2, 'Odbiór z klapy WK-01 i kosze 256 × 400 × 525 pod blatem.'),
            row('SC-07', 11, 'RPral, CO02 przy szafie i PR1 z gniazdami za koszem 4. Serwis słupka: ' + f"{sc[9]['mm']} mm przy wysuniętym słupku.")]


if __name__ == '__main__':
    p = Pralnia()
    print(p.measures(), p.errors())
    raise SystemExit(bool(p.errors()))
