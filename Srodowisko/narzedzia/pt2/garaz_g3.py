"""Garaż G3. Model pomocniczy, obwiednie ruchu i test porównawczy dwóch EV."""
from itertools import combinations
from math import atan2, cos, sin, ceil
from shapely.affinity import affine_transform
from pathlib import Path
import json
import csv
import re

import yaml
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
ROOM = ROOT/'02_Kondygnacje/01_Parter/1.15_Garaz'
TMP = ROOT/'Srodowisko/_build/G3'
DATA = yaml.safe_load((ROOM/'pokoj.yaml').read_text('utf8'))
G = DATA['garaz_g3']
RULE = yaml.safe_load((ROOT/'Srodowisko/dane/wymagania.yaml').read_text('utf8'))['garaz_g3']
TECH=ROOM.parent/'1.14_Pomieszczenie_techniczne'
T=yaml.safe_load((TECH/'pokoj.yaml').read_text('utf8'))
CONFIG=T['technika_g3']
SOURCE=ROOT/'00_Wejscie/Projekt wykonawczy rev2'
BIKES = [f'ROWER-{i}' for i in range(1,5)]


def rect(row):
    x,y,w,d = row[2:6]
    return box(x,y,x+w,y+d)


def sweep(path,w,d):
    """Suma obwiedni przesunięć bez obrotu, w tym odcinki pomiędzy pozycjami."""
    def at(x,y):
        return box(x-w/2,y-d/2,x+w/2,y+d/2)
    return unary_union([at(*a).union(at(*b)).convex_hull for a,b in zip(path,path[1:])])


def axle(row):
    x,y,w,d=row[2:6]
    u,v=G['rower']['tyl']
    return x+u,y+d+v


def bike_parts(level=None):
    """Rzut wzdłuż osi ramy. Kierownica, pedały, podpórka i siodło mają różne szerokości."""
    spec=G['rower']
    r,L,b=spec['promien'],spec['osie'],spec['kierownica']/2
    parts=[box(-r,-22,L+r,22),box(-30,-75,L+30,75),
                        box(235,-130,330,130),box(208,-145,615,145),
                        box(890,-b,933,b),box(931,-185,951,185),box(931,-265,1006,265)]
    if level=='koła':
        return parts[:4]
    if level=='góra':
        return [box(185,-75,1010,75),*parts[4:]]
    return parts


def pose(x,y,a,level=None):
    return affine_transform(unary_union(bike_parts(level)),[cos(a),-sin(a),sin(a),cos(a),x,y])


def bicycle(row,level=None):
    return pose(*axle(row),atan2(*reversed(G['rower']['kierunek'])),level)


def path_bike(row):
    x,y=axle(row)
    start=atan2(*reversed(G['rower']['kierunek']))
    down=atan2(-1,0)
    # Położenia tylnej osi i obrót całego roweru. Dopuszczone przestawienie w bok.
    gate=[(x,y,down+ang) for x,y,ang in [(6060,-590,0),(6020,-590,.075),
              (5980,-500,.1),(5960,-320,.125),(5940,-280,.15),(5900,-200,.2),(5870,-100,.225),
              (5830,-80,.25),(5790,-80,.325),(5770,-30,.325),(5750,10,.35),(5730,50,.375),
              (5700,80,.4),(5670,110,.425),(5640,140,.45),(5610,160,.5),(5580,190,.525),
              (5550,230,.525),(5540,290,.525),(5520,340,.525),(5520,410,.525),(5490,450,.525),
              (5460,460,.45),(5450,480,.35),(5450,520,.275),(5450,580,.25),(5450,640,.225),
              (5440,700,.225),(5440,1260,.225),(5360,1700,.1)]]
    if y>-1500:
        return [(x,y,start),(6140,-690,start),(5850,-440,start),(5800,-120,down+.38)]+gate[10:]
    return [(x,y,start),(x-480,y+400,start-.09),(5980,y+900,start),(6060,y+995,down)]+gate


def sweep_bike(row,level=None):
    # Obwiednia każdego członu osobno. Obrót co maks. 2°, z zapasem na strzałkę łuku.
    from shapely import multipoints, convex_hull
    import numpy as np
    path=path_bike(row)
    states=[]
    for a,b in zip(path,path[1:]):
        states.extend(np.linspace(a,b,max(1,ceil(abs(b[2]-a[2])/.034)),endpoint=False))
    states.append(path[-1])
    x,y,ang=np.array(states).T
    blocks=[]
    for part in bike_parts(level):
        p,q=np.asarray(part.exterior.coords).T
        xx=x[:,None]+np.outer(np.cos(ang),p)-np.outer(np.sin(ang),q)
        yy=y[:,None]+np.outer(np.sin(ang),p)+np.outer(np.cos(ang),q)
        pairs=np.stack((xx,yy),axis=2)
        blocks.extend(convex_hull(multipoints(np.concatenate((pairs[:-1],pairs[1:]),axis=1))))
    return unary_union(blocks).buffer(.4)


def check(meble, pts, ev=False):
    items = {k:rect(v) for k,v in meble.items() if v[0]=='1.15'}
    errors = []
    def require(ok,label):
        if not ok:
            errors.append(label)
    def clear(shape,skip,reason):
        for k,r in items.items():
            if k not in skip and shape.intersection(r).area>0.1:
                errors.append(f'{reason} / {k}')

    if ev:
        w,d,_ = G['ev_mm']
        for k in G['auta']:
            x = items[k].centroid.x
            items[k] = box(x-w/2,G["przod_ev"]-d,x+w/2,G["przod_ev"])
    for k in BIKES:
        items[k]=bicycle(meble[k])
    a,b = (items[k].bounds for k in G['auta'])
    values = dict(srodek=b[0]-a[2], wschod=min(meble[k][2] for k in BIKES)-b[2],
                  blat=b[1]-items['WARSZTAT'].bounds[3],
                  zakupy=b[1]-items['O11-POL'].bounds[3],
                  brama=min(a[0]-480,5980-b[2]), bess=items['AUTO-A'].distance(items['BESS']))
    for key in ['srodek','blat','zakupy']:
        require(values[key]>=RULE['droga'],key)
    require(min(values['brama'],values['bess'])>=RULE['wjazd'],'wjazd')
    for k,j in combinations(items,2):
        if k in BIKES and j in BIKES:
            continue
        require(items[k].intersection(items[j]).area<1,f'{k} / {j}')
    for k,j in [('W8','W8-EV'),('W9','W9-REZ')]:
        require(items[j].covers(Point(*pts[k][2:4])),f'{k} poza obudową')
    for k in ['GN33','GN34','W8','W9','W12','KT13','CAM01']:
        x,y=pts[k][2:4]
        require(-320<=x<=7860 and -7000<=y<=320,f'{k} skala')
    x,y,z=pts['GN34'][2:5]
    bench=items['WARSZTAT']
    require(bench.bounds[0]+96<=x<=bench.bounds[2]-96 and y==bench.bounds[1] and
            meble['WARSZTAT'][6]<z<1170,'GN34 nad blatem')
    require(3704<=bench.bounds[0]<bench.bounds[2]<=4680 and bench.bounds[1]==-6645,'wnęka')
    require(items['W10-INV'].covers(Point(*pts['W10'][2:4])),'W10 poza falownikiem')
    require(items['W10-INV'].distance(items['BESS'])>=RULE['luz_bess_pv'],'PV / BESS')
    require(items['W10-INV'].distance(bench)>=300,'W10 przy blacie')
    require(items['ZG2-M'].bounds[:2]==(135,-6645),'zlew SW')
    require(not {'RG-E','RG-A','RG'}.intersection(items),'rozdzielnica w garażu')
    for k in ['BESS','W10-INV']:
        left,back,right,front=items[k].bounds
        require(back<=-6560 and meble[k][7]=='N','ściana południowa '+k)
        clear(box(left,front,right,front+RULE['obsluga_pv']),[k],'serwis '+k)
    require(min(items['BESS'].distance(items[k]) for k in G['auta'])>=1000,'BESS / auto')
    for k,x in [('Gr1a',135),('Gr1b',7605)]:
        px,py,pz=pts[k][2:5]
        require(px==x and -1610<=py<=-615 and pz+50<G['brama']['spod'],k+' kinkiet')
    require(pts['Gr4'][3]+46<G['brama']['do_y'] and pts['Gr4'][3]-46>-3680,'Gr4 / brama lub belka')
    require(bench.covers(Point(*pts['GrW'][2:4])) and pts['GrW'][4]<min(G['polki']),'lampa warsztatu')
    require(values['wschod']>=RULE['pas_rowery'],'pas rowerów')
    walls=unary_union([box(5980,-135,8000,320),box(0,-135,480,320),
                       Point(6036,-190).buffer(26),box(7500,-5000,8000,-4173),
                       box(7605,-4173,8000,-135)])
    luz=[]
    for key in BIKES:
        row=meble[key]
        require(rect(row).covers(items[key]) and row[7]=='SE' and 900<=row[6]<=1100,key+' obrys')
        for level in ('koła','góra'):
            g=sweep_bike(row,level)
            luz.extend([g.distance(walls),g.distance(items["AUTO-B"]),g.distance(items["KOSIARKA"])])
            clear(g,BIKES,key+' '+level)
            require(g.disjoint(walls),key+' '+level+' ściana')
            for other in BIKES:
                if key!=other:
                    luz.append(g.distance(bicycle(meble[other],level)))
                    require(luz[-1]>0,key+' '+level+' / '+other)
    values['luz']=min(luz)
    require(min(luz)>=RULE['min_luz_modelu'],'luz rowerów')
    q=items['KOSIARKA'].centroid
    u,v=meble['KOSIARKA'][4:6]
    route=sweep([(q.x,q.y),(q.x,-480),(5400,-480),(5400,850)],u,v)
    clear(route,['KOSIARKA'],'kosiarka')
    require(meble['KOSIARKA'][6]<=520 and q.x>5980 and q.y>-600 and route.disjoint(walls),'kosiarka przy DG1')
    # Dostęp pieszy od drzwi i miejsce osoby przy stole.
    walk=LineString([(3280,-2680),(3280,-5660),(5700,-5660),(6400,-5460),(7500,-5460)])
    clear(walk.buffer(RULE['osoba']/2),[],'droga do domu')
    clear(LineString([(1230,-6620),(1230,-5715),(3280,-5715)]).buffer(RULE['osoba']/2),[],'droga do 1.14')
    clear(Point(4140,-5720).buffer(RULE['osoba']/2),[],'osoba przy warsztacie')
    clear(LineString([(6060,-5420),(6060,-900)]).buffer(RULE['osoba']/2),[],'pieszy przy rowerach')
    if not ev:
        # Otwarcie lewych drzwi pojedynczo. Pole od zawiasu do krawędzi drzwi.
        for k,car in zip(G['auta'],[a,b]):
            left=items[k].centroid.x-G['auta'][k]['szer_nadwozia']/2
            y=car[3]-1530
            opening=box(left-RULE['drzwi'],y-1050,left,y)
            clear(opening,[k],k+' drzwi kierowcy')
            for point,depth,half in [('GN33',61,96),('W12',122,51)]:
                px,py=pts[point][2:4]
                require(opening.disjoint(box(px,py-half,px+depth,py+half)),point+' / drzwi')
    return values,errors


def technical(meble=None):
    fixed=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))['instalacje']['urzadzenia']
    meble=T['meble'] if meble is None else meble
    obstacles={k:rect(v) for k,v in meble.items() if v[0]=='1.14'}
    for key in ('PC','ZAS','BUF','ZM','SOL','WODA','CO01'):
        e=fixed[key]
        if 'walec' in e:
            x,y,z,d,h=e['walec']
            shape=Point(x,y).buffer(d/2)
        else:
            x,y,z,X,Y,Z=e['box']
            shape=box(x,y,X,Y)
        obstacles[key]=shape.union(obstacles[key]) if key in obstacles else shape
    return obstacles


def technical_scenario(meble=None,pts=None):
    # Lica z PW K i architektura.yaml po 15 mm tynku. Dostęp do RG przy zamkniętym D3.
    obj=technical(meble)
    pts=pts or json.loads((ROOT/'01_Baza_Domu/instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
    faults=[]
    sweep_d3=Point(825,-6985).buffer(810).intersection(box(825,-7795,1635,-6985))
    for k,j in combinations(obj,2):
        if obj[k].intersection(obj[j]).area>0:
            faults.append(k+' / '+j)
    for k in ('RG','RACK','SATEL'):
        a,b,c,d=obj[k].bounds
        if a<135 or b<-9425 or d>-7015 or sweep_d3.intersects(obj[k]):
            faults.append(k+' / ściana lub D3')
        service=box(c,b,c+(RULE['obsluga_rg'] if k=='RG' else 700),d)
        for j,g in obj.items():
            if k!=j and service.intersection(g).area>.1:
                faults.append('serwis '+k+' / '+j)
    # Pasy serwisowe wg E15.2 mogą się pokrywać, ale muszą być wolne od urządzeń.
    for k in ('PC','ZAS','BUF','SOL','CO01','WODA','ZM'):
        a,b,c,d=obj[k].bounds
        if k in ('ZM','CO01'):
            zone=box(a,b-700,c,b)
        elif k=='SOL':
            zone=box(a,d,c,d+700)
        elif k=='PC':
            # CO01 przed północną krawędzią. Stanowisko 700 × 600 przesunięte
            # 130 na południe. Sprawdzić również głębszy wariant PC wg E15.2.
            zone=box(2830-700,b-130,a,d-130)
        else:
            zone=box(a-700,b,a,d)
        for j,g in obj.items():
            if k!=j and zone.intersection(g).area>.1:
                faults.append('serwis '+k+' / '+j)
    hinge=Point(obj['RACK'].bounds[2],obj['RACK'].bounds[3])
    rack_door=hinge.buffer(600).intersection(box(hinge.x,hinge.y-600,hinge.x+600,hinge.y))
    for k,g in obj.items():
        if k!='RACK' and rack_door.intersection(g).area>.1:
            faults.append('skrzydło RACK / '+k)
    for key,target in [('UP-RG','RG'),('PS24-RG','RG'),('W20','RACK'),('SAT01','SATEL'),('SAT-AC','SATEL'),('SAT-ORS','SATEL'),('K-OK','RG'),('PS24-RA','RG')]:
        if pts[key][0]!='1.14' or not obj[target].covers(Point(*pts[key][2:4])):
            faults.append(key+' poza '+target)
    gap=obj['ZM'].bounds[0]-obj['RG'].bounds[2]
    return ['SC-23','1.14','Obsługa RG i RACK, D3 zamknięte',gap,RULE['obsluga_rg'],
            'BŁĄD' if faults or gap<RULE['obsluga_rg'] else 'OK',
            ', '.join(faults) or 'D3 nie uderza w RG, lecz wchodzi w jej pas obsługi. Fronty zdejmowane. Obsługa PC przesunięta o 130 mm z uwagi na CO01, do sprawdzenia z DTR.']


def budget(cfg=CONFIG):
    sizes={k+str(i):u for k,values in cfg['rev2'].items() for i,u in enumerate(values,1)}
    sizes.update(cfg['dodatki'])
    rows=[]
    used=[]
    for field,items in cfg['pola'].items():
        if len(items)!=cfg['rg']['rzedy']:
            raise ValueError('liczba rzędów')
        for i,(ids,desc) in enumerate(items,1):
            used.extend(ids.split())
            count=sum(sizes[k] for k in ids.split())
            if count>cfg['rg']['moduly']:
                raise ValueError('przepełnienie DIN')
            if 100*(cfg['rg']['moduly']-count)<RULE['rezerwa_rzad']*cfg['rg']['moduly']:
                raise ValueError('rezerwa rzędu DIN')
            rows.append((f'{field}{i:02}',ids,desc,count))
    if sorted(used)!=sorted(sizes) or len(cfg['pola'])!=cfg['rg']['pola']:
        raise ValueError('brak lub powielenie grupy')
    slots=[n for u,c,_ in cfg['rack_u'] for n in range(u,u+c)]
    rack=cfg['rack']
    if min(slots)<1 or max(slots)>rack['U'] or len(slots)!=len(set(slots)):
        raise ValueError('kolizja U')
    with (SOURCE/'Zestawienia/Kable.csv').open(encoding='utf-8-sig') as f:
        cables=[(r['Kabel'],r['Do']) for r in csv.DictReader(f,delimiter=';') if 'RACK' in r['Od'] and 'Cat' in r['Typ']]
    cables.append(('D-WD1','WD1'))
    n=sum(v[0] for v in cfg['poe_zalozenia_W'].values())
    power=sum(q*w for q,w in cfg['poe_zalozenia_W'].values())
    # Dwa lokalne uplinki RA nie zajmują patchpanelu. Uplinki A i B dla czterech szaf logicznych.
    loads={'DIN':(sum(r[-1] for r in rows),len(rows)*cfg['rg']['moduly']),
           'RACK':(len(slots),rack['U']),'PP':(len(cables),rack['pp']*rack['porty_pp']),
           'SW-A':(n+4,rack['sw_a']),'SW-B':(len(cables)-n-6+4+9,rack['sw_b'])}
    for key,(a,b) in loads.items():
        if 100*(b-a)<RULE['rezerwa']*b:
            raise ValueError('rezerwa '+key)
    if 100*rack['poe_W']<power*(100+RULE['zapas_poe']):
        raise ValueError('moc PoE')
    return rows,loads,cables,power


def audit_sources():
    import pymupdf as pdf
    for i,k in enumerate('EAR',1):
        with pdf.open(next((SOURCE/'PDF').glob(f'E14-{i}*'))) as doc:
            sizes=[24-int(v) for v in re.findall(r'rezerwa (\d+) mod',doc[0].get_text())]
            if sizes!=CONFIG['rev2'][k]:
                raise ValueError('zmiana E14 / '+k)


def scenarios(meble,pts):
    rows=[]
    for ev in (False,True):
        v,bad=check(meble,pts,ev)
        rows.append(['SC-24E' if ev else 'SC-24','1.15','Dwa EV referencyjne' if ev else 'Touran i Rio sedan',
                     min(v[k] for k in ('srodek','blat','zakupy')),RULE['droga'],
                     'BŁĄD' if bad else 'OK',', '.join(bad) if bad else f'Geometria {v}. Manewr rowerami warunkowy, próba 1:1.'])
    return rows


if __name__=='__main__':
    data=json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))
    if DATA['meble']!={k:v for k,v in data['meble'].items() if v[0]=='1.15'}:
        raise ValueError('Przebuduj model PT02')
    audit_sources()
    print(budget()[1],budget()[3])
    print(technical_scenario(data['meble'],data['punkty']))
    if technical_scenario(data['meble'],data['punkty'])[5]!='OK': raise ValueError('1.14')
    rows=scenarios(data['meble'],data['punkty'])
    for row in rows:
        print(row)
    if any(row[5]!='OK' for row in rows):
        raise SystemExit(1)
    TMP.mkdir(parents=True,exist_ok=True)
    (TMP/'garaz.json').write_text(json.dumps(G,ensure_ascii=False,indent=2),'utf8')
