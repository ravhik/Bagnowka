"""1.03 • obwiednie funkcji z danych domu i pomieszczenia. Wszystkie miary w mm."""
import json
from pathlib import Path

import yaml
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
        room = read(ROOM / 'pokoj.yaml')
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
        return self.shapes['R-TECH'].union(self.shapes['R02'])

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
                    kosz=self.e-top-self.f['blat']['wysuw'], serwis=self.e-max(top,self.equipment['RPral']['box'][3]))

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
        a, b = z['odbiornik']
        catcher = box(x-a/2, y-b/2, x+a/2, y+b/2)
        if not g['R02'].covers(catcher) or min(a,b) < z['fi'] or f['suszenie']['y'][1] >= catcher.bounds[1]:
            err.append('WK-01 poza R02 lub przy suszarce')
        if any(v < minimum for v, minimum in zip([self.top.bounds[3]-self.s, self.rows['R02'][4],
                z['spod']-self.rows['R02'][6]], lim['czynny_blat'])):
            err.append('zajęty blat')
        if (self.top.area != self.top.envelope.area or self.top.bounds[1] != self.s
                or self.top.bounds[3] != g['R01'].bounds[1] or self.rows['R02'][6]!=self.rows['R-TECH'][6]):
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
        if co[5]>=self.rows['R02'][6]-f['blat']['gr'] or not g['R-TECH'].covers(box(*co[:2],*co[3:5])):
            err.append('CO02 poza rewizją')
        dryer=f['suszenie']
        sy,ey=dryer['y']
        sep=tech['przegroda']
        if not (self.s<ry<yy<sep[1]<sep[4]<sy<ey<catcher.bounds[1] and sep[3]>=self.w+dryer['wysieg']
                and sep[2]<=dryer['z']<sep[5] and rz>self.rows['R02'][6] and zz<tech['nadstawka'][2]):
            err.append('separacja suszarki i RPral')
        if xx+yy-ry>=self.e or dryer['wysieg']>self.rows['R02'][4]:
            err.append('wysięg nad przejściem')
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
        # Otwarcie drzwi RPral w stronę SW10. Panel nad blatem, modelowana strefa serwisanta.
        service = box(xx,ry,xx+yy-ry,ry+30)
        route('serwis RPral',[(12680,-7570),(12680,-7170)], [service])
        route('żelazko', entry+[(12800,-6640),(12800,-5600)], [self.ironing])
        for offset in (0, 1):
            x0,y0,x1,y1 = g['R02'].bounds
            yc = y0+(y1-y0)*(offset+.5)/2
            drawer = box(x1, yc-230, x1+f['blat']['wysuw'], yc+230)
            route('sortowanie', [(13120,-7070),(13120,yc)], [drawer])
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
    p = Pralnia()
    if any(meble[k] != v for k,v in p.rows.items()):
        raise ValueError('1.03 wymaga ponownego scalenia modelu')
    m, lim = p.measures(), p.limits
    issues = p.errors()
    if issues:
        raise ValueError('1.03 W4: '+', '.join(issues))
    return [
        ['SC-05','1.03','Przeładunek, oba bębny otwarte do 90°',m['otwarte'],lim['osoba'],'OK',f"Deska złożona. Zamknięte AGD {m['agd']} mm, prasowanie {m['prasowanie']} mm."],
        ['SC-06','1.03','Odbiór WK-01 i sortowanie przy jednym wysuwie',m['kosz'],lim['osoba'],'OK',f"Zamknięte kosze {m['blat']} mm."],
        ['SC-07','1.03','Obsługa CO02 i RPral na SW09',m['serwis'],lim['droga'],'OK','Przed blatem. RPral warunkowo po ocenie WE.']]


if __name__ == '__main__':
    p = Pralnia()
    print(p.measures(), p.errors())
    raise SystemExit(bool(p.errors()))
