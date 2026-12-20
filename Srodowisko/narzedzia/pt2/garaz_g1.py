"""Garaż G1. Model pomocniczy, obwiednie ruchu i test porównawczy dwóch EV."""
from itertools import combinations
from math import hypot
from pathlib import Path
import json

import yaml
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
ROOM = ROOT/'02_Kondygnacje/01_Parter/1.15_Garaz'
TMP = ROOT/'Srodowisko/_build/G1'
DATA = yaml.safe_load((ROOM/'pokoj.yaml').read_text('utf8'))
G = DATA['garaz_g1']
RULE = yaml.safe_load((ROOT/'Srodowisko/dane/wymagania.yaml').read_text('utf8'))['garaz_g1']
BIKES = [f'ROWER-{i}' for i in range(1,5)]


def rect(row):
    x,y,w,d = row[2:6]
    return box(x,y,x+w,y+d)


def sweep(path,w,d):
    """Suma obwiedni przesunięć bez obrotu, w tym odcinki pomiędzy pozycjami."""
    def at(x,y):
        return box(x-w/2,y-d/2,x+w/2,y+d/2)
    return unary_union([at(*a).union(at(*b)).convex_hull for a,b in zip(path,path[1:])])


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
            items[k] = box(x-w/2,-870-d,x+w/2,-870)
    a,b = (items[k].bounds for k in G['auta'])
    values = dict(srodek=b[0]-a[2], wschod=min(items[k].bounds[0] for k in BIKES)-b[2],
                  regaly=a[1]-items['RG-E'].bounds[3]-20, zakupy=b[1]-items['O11-POL'].bounds[3],
                  brama=min(a[0]-480,5980-b[2]), bess=a[0]-items['BESS'].bounds[2])
    for key in ['srodek','wschod','regaly','zakupy']:
        require(values[key]>=RULE['droga'],key)
    require(min(values['brama'],values['bess'])>=RULE['wjazd'],'wjazd')
    for k,j in combinations(items,2):
        if {k,j} != {'KOSIARKA','WARSZTAT'}:
            require(items[k].intersection(items[j]).area<1,f'{k} / {j}')
    for k,j in [('W8','W8-EV'),('W9','W9-REZ')]:
        require(items[j].covers(Point(*pts[k][2:4])),f'{k} poza obudową')
    for k in ['GN33','GN34','W8','W9','W12','KT13','CAM01']:
        x,y=pts[k][2:4]
        require(-320<=x<=7860 and -7000<=y<=320,f'{k} skala')
    wbench=items['WARSZTAT']
    require(wbench.bounds[1]<pts['GN34'][3]<wbench.bounds[3] and pts['GN34'][4]>meble['WARSZTAT'][6],'GN34 nad blatem')
    # Wózek wychodzi w bok, jedzie prosto na północ, po czym w lewo przed maską.
    # Boki i nadproże DG1 uwzględnione także na końcowym odcinku.
    lane,cross,exit_x=G['trasa_roweru']
    walls=unary_union([box(5980,-135,8000,320),box(0,-135,480,320)])
    for key in BIKES:
        q=items[key].centroid
        w,d,h=meble[key][4:7]
        path=[(q.x,q.y),(lane,q.y),(lane,cross),(exit_x,cross),(exit_x,900)]
        g=sweep(path,w,d)
        clear(g,[key],key+' wyjazd')
        require(g.disjoint(walls) and h<2300,key+' brama')
        require(min(lane-w/2-b[2],values['wschod']+b[2]-lane-w/2)>=RULE['luz_wozka'],key+' luz')
        # Osoba prowadząca z tyłu na odcinku wzdłuż auta.
        clear(LineString([(lane,q.y-620),(lane,cross-620)]).buffer(RULE['osoba']/2),[key],key+' osoba')
    values['wozek'] = min(lane-w/2-b[2],values['wschod']+b[2]-lane-w/2)
    # Platforma kosiarki. Koło opisane na narożach przy obrocie o 90°.
    q=items['KOSIARKA'].centroid
    u,v=508,860
    turn=(6350,-730)
    route=sweep([(q.x,q.y),(turn[0],q.y),turn],u,v)
    route=route.union(Point(*turn).buffer(hypot(u,v)/2+1))
    route=route.union(sweep([turn,(6350,-480),(exit_x,-480),(exit_x,900)],v,u))
    clear(route,['KOSIARKA','WARSZTAT'],'kosiarka')
    require(route.disjoint(walls) and q.y-v/2>=-1118 and q.y+v/2<=-235 and
            meble['KOSIARKA'][6]<meble['WARSZTAT'][6]-40,'wnęka / wyjazd kosiarki')
    # Osoba z zakupami za autami, dostęp z obu stanowisk do drzwi.
    walk=LineString([(3300,-2680),(3300,-5860),(5700,-5860),(6400,-5460),(7500,-5460)])
    clear(walk.buffer(RULE['osoba']/2),[],'droga do domu')
    clear(Point(6540,-1240).buffer(RULE['osoba']/2),[],'osoba przy warsztacie')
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


def scenarios(meble,pts):
    rows=[]
    for ev in (False,True):
        v,bad=check(meble,pts,ev)
        rows.append(['SC-24E' if ev else 'SC-24','1.15','Dwa EV referencyjne' if ev else 'Touran i Rio sedan',
                     min(v[k] for k in ('srodek','wschod','regaly','zakupy')),RULE['droga'],
                     'BŁĄD' if bad else 'OK',', '.join(bad) if bad else str(v)])
    return rows


if __name__=='__main__':
    data=json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))
    if DATA['meble']!={k:v for k,v in data['meble'].items() if v[0]=='1.15'}:
        raise ValueError('Przebuduj model PT02')
    rows=scenarios(data['meble'],data['punkty'])
    for row in rows:
        print(row)
    if any(row[5]!='OK' for row in rows):
        raise SystemExit(1)
    TMP.mkdir(parents=True,exist_ok=True)
    (TMP/'garaz.json').write_text(json.dumps(G,ensure_ascii=False,indent=2),'utf8')
