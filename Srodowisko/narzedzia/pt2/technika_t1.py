"""T1 • Koordynacja maszynowni. Współrzędne 1/A w mm, wysokości od posadzki."""
from itertools import combinations
from math import pi, dist, log
from pathlib import Path
import csv
import json
import re
import yaml
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from garaz_g3 import TECH, SOURCE, ROOT, budget, audit_sources, CONFIG, T, technical, sweep

B = ROOT/'01_Baza_Domu'
IS = ROOT/'00_Wejscie/Projekt sanitarny/_generator'
TMP = ROOT/'Srodowisko/_build/T1'
TMP.mkdir(parents=True, exist_ok=True)
C = T['technika_t1']
R = yaml.safe_load((ROOT/'Srodowisko/dane/wymagania.yaml').read_text('utf8'))['technika_t1']
BUILD = yaml.safe_load((B/'budynek.yaml').read_text('utf8'))
FIX = BUILD['instalacje']['urzadzenia']
P = json.loads((B/'instalacje/punkty_parter_baza.json').read_text('utf8'))['punkty']
CO = yaml.safe_load((B/'instalacje/ogrzewanie_co.yaml').read_text('utf8'))['ogrzewanie']
WK = yaml.safe_load((B/'instalacje/wod_kan.yaml').read_text('utf8'))['sanitarne']
WM = yaml.safe_load((B/'instalacje/wentylacja_ac.yaml').read_text('utf8'))['wentylacja']['W-1.14']
OUTLINE = unary_union([box(135,-9425,2485,-7015),box(2485,-8825,3585,-7015)])
BEAM = yaml.safe_load((ROOT/'Srodowisko/dane/architektura.yaml').read_text('utf8'))['belki']['Poz-0.5']
WALLS = [(-120,-9680,135,-6660),(135,-7015,770,-6660),(1690,-7015,3585,-6660),
         (135,-9680,2485,-9425),(2485,-9680,2620,-8825),(2620,-8960,3585,-8825),(3585,-8960,3720,-6660)]
SONDY = yaml.safe_load((B/'instalacje/teren_ogrod.yaml').read_text('utf8'))['dolne_zrodlo_pc']
# Pas transportowy D3 w świetle po otwarciu, z uwzględnieniem skrzydła.
DOOR = BUILD['otwory']['D-1.15b']['skrzydlo']
HAND = Point(*DOOR['zawias'])
ARC = HAND.buffer(DOOR['szer']).intersection(box(825,-7795,1635,-6985))
STOPS = [(1276,-6540),(1276,-8330),(2430,-8330)]
SLEEVES = [(x,-9330) for x in range(1900,2450,100)]
CABLES = list(csv.DictReader((SOURCE/'Zestawienia/Kable.csv').read_text('utf-8-sig').splitlines(),delimiter=';'))


def solids(plan=None, cfg=C):
    plan = technical() if plan is None else plan
    parts = {}
    for k,g in plan.items():
        if k=='SATEL':
            low,high=1100,1950
        elif 'walec' in FIX[k]:
            _,_,low,_,height=FIX[k]['walec']
            high=low+height
        else:
            low,high=FIX[k]['box'][2::3]
        parts[k]=(g,low,high)
    for k,(x,y,z,X,Y,Z,_) in cfg['pomocnicze'].items():
        parts[k]=(box(x,y,X,Y),z,Z)
    return parts


def zones(plan):
    result={}
    for k,(g,_,_) in plan.items():
        a,b,c,d=g.bounds
        if k in ('RG','RACK','SATEL'):
            result[k]=box(c,b,c+{'RG':1000,'RACK':1050,'SATEL':700}[k],d)
        if k=='ZM':
            result[k]=box(a,b-700,c,b)
        if k in ('PC','BUF'):
            result[k]=box(a-(R['serwis_pc'] if k=='PC' else 700),b,a,d)
        if k=='ZAS':
            result[k]=box(2500,-8120,2950,-7540)
        if k in ('SOL','WODA'):
            result[k]=box(a,d,c,d+700)
    return result


def condensate(cfg=C):
    if 'SKR' not in cfg['trasy']:
        return []
    z,w,path=cfg['trasy']['SKR']
    return [[x,y,z-cfg['spadek_skr']*sum(dist(a,b) for a,b in zip(path,path[1:i+1]))]
            for i,(x,y) in enumerate(path)]


def spatial(plan=None, pts=P, cfg=C):
    plan=solids(plan,cfg)
    err=[]
    def check(ok,s):
        if not ok:err.append(s)
    def clear(g,skip,z0,z1,label):
        for k,(geo,low,high) in plan.items():
            if k not in skip and low<z1 and high>z0 and geo.intersection(g).area>.1:
                err.append(label+' / '+k)
    for k,(g,lo,hi) in plan.items():
        check(OUTLINE.covers(g) and hi <= 2800 and lo>=0,k+' poza wnętrzem')
        check(hi<=BEAM['z'][0] or g.disjoint(box(*BEAM['rect'])),k+' / belka')
        clear(g,[k],lo,hi,k)
    clear(ARC,[],0,2050,'D3')
    door_path=LineString(STOPS).buffer(R['cwu_przewoz']/2)
    check(door_path.disjoint(box(796,-7795,918,-6985)) and door_path.disjoint(box(1635,-7015,1690,-6660)), 'D3 / klamka')
    check(door_path.disjoint(plan['ZM'][0]),'D3 / ZM')
    for k,g in zones(plan).items():
        lo,hi={'PC':(0,1500),'ZM':(0,1450),'BUF':(1650,2550),
               'RACK':(0,2050),'WODA':(0,1500),'SOL':(0,1170)}.get(k,(0,2000))
        check(OUTLINE.covers(g),'pas '+k)
        clear(g,[k],lo,hi,'serwis '+k)
    pc,zas=plan['PC'][0],plan['ZAS'][0]
    a,b,c,d=pc.bounds
    check(b-(-8825)>=R['bok_pc'] and zas.bounds[1]-d>=R['bok_pc'] and c<3585,'boki PC')
    # Przejście przy otwartym skrzydle. Moduły transportowe RG / RACK w częściach.
    clear(LineString(STOPS+[(2640,-7920),(3230,-7420)]).buffer(R['cwu_przewoz']/2),['ZAS'],0,1610,'transport CWU')
    clear(sweep(STOPS+[(3266,-8425)],622,600),['PC'],0,1500,'transport PC')
    check(zas.bounds[2]-zas.bounds[0]<=R['cwu_przewoz']<R['swiatlo_d3'],'D3 / średnica')
    clear(LineString(STOPS[:2]+[(1276,-8800)]).buffer(R['osoba']/2),[],0,1800,'droga do W7')
    check(min(dist(x,(1010,-9340)) for x in SLEEVES)>=R['odstep_woda_sondy'],'woda / sondy')
    clear(Point(*WK['WP2']['xy']).buffer(150),[],0,1200,'WP2')
    for k,v in {'K-OK':'RG','PS24-RA':'RG','PS24-RG':'RG','UP-RG':'RG','SAT01':'SATEL',
                'SAT-AC':'SATEL','SAT-ORS':'SATEL','W5':'RG','W20':'RACK','ISP01':'RACK',
                'GN30':'GN30','GN31':'GN31','PC-AUT':'PC','W6':'RG','HV01':'PC',
                'WM':'WODA','W7':'WODA'}.items():
        check(plan[v][0].covers(Point(*pts[k][2:4])) and pts[k][0]=='1.14',k+' poza '+v)
    # Rozdział wody i energii: w T3 SOL w narożniku SE (≥1000 mm od RACK — bez potrzeby ekranu OD!).
    rack,sol=plan['RACK'][0],plan['SOL'][0]
    if 'OD' in plan:
        shield,l,h=plan['OD']
        check(shield.bounds[0]>rack.bounds[2] and shield.bounds[2]<sol.bounds[0] and
              shield.bounds[1]<=sol.bounds[1] and shield.bounds[3]>=sol.bounds[3] and
              l==0 and h>=plan['DZ-F'][2], 'ekran SOL / RACK')
    else:
        check(sol.bounds[0]-rack.bounds[2]>=1000,'SOL / RACK ≥ 1000 mm')
    check(plan['TD'][0].covers(sol) and all(plan['TD'][0].covers(Point(*p).buffer(43)) for p in SLEEVES),
          'taca SOL')
    # T3b: W5 w RG (z blokadą kłódkową w zasięgu wzroku PC), PC-AUT wprost do PC, GN30/GN31 przy CWU/ZM.
    for k in ('GN30','GN31'):
        if k not in plan: continue
        g,z,Z=plan[k]
        x,y,X,Y=g.bounds
        acc=box(x,y-600,X,y)
        clear(acc,[k],z,Z,'dostęp panel '+k)
    for k in ('PG1','PG2'):
        x,y=pts[k][2:4]
        lamp=box(x-46,y-600,x+46,y+600) if k=='PG1' else box(x-600,y-46,x+600,y+46)
        check(lamp.disjoint(box(*BEAM['rect'])),k+' / belka')
        check(lamp.distance(Point(*WM['xy']))>=R['oprawa_went'],k+' / wentylacja')
        check(lamp.distance(Point(*cfg['trasy']['TR-114'][2][-1]))>=R['oprawa_went'],k+' / transfer')
        for q in ['CZ5','DET02']:
            check(lamp.distance(Point(*pts[q][2:4]))>=R['czujka_lampa'],k+' / '+q)
        for name,(height,dia,route) in cfg['trasy'].items():
            if abs(height-(pts[k][4]-42))<(dia+84)/2:
                check(LineString(route).distance(lamp)>=dia/2,k+' / '+name)
    dry=unary_union([plan[k][0] for k in ('RG','SATEL','RACK')])
    sk=condensate(cfg)
    if sk:
        check(abs(cfg['spadek_skr']-.02)<1e-6 and dist(sk[-1],cfg['podejscia']['SKR-2'][2][0])<1,'SKR / spadek')
    pipes={}
    for k,(z,w,path) in cfg['trasy'].items():
        g=LineString(path).buffer(w/2)
        if k=='SKR':
            drop=z-sk[-1][2]
            z-=drop/2
            w+=drop
        if k in ('DZ1','DZ2'):
            check(g.distance(dry)>=R['solanka_od_szaf'],k+' / odległość od szaf')
        if z>0:
            check(g.disjoint(box(*BEAM['rect'])) or z+w/2<=2600 or (k in ('W-114','TR-114') and z-51/2>=3000),k+' / belka')
            if not k.startswith('T01'):
                check(g.disjoint(dry),k+' / nad szafą')
            clear(g,['T02'] if k.startswith('T01') else [],z-w/2,z+w/2,'trasa '+k)
        pipes[k]=(g,z,w)
    tr=Point(*cfg['trasy']['TR-114'][2][-1])
    check(tr.distance(Point(*pts['DET02'][2:4]))>1000,'DET02 / transfer')
    check(tr.distance(box(*BEAM['rect']))>100,'transfer / belka')
    for k in ['ZG2-Z','ZG2-C']:
        check(900<=cfg['trasy'][k][2][-1][0]<=1600,k+' / poza progiem')
    for k,j in combinations(pipes,2):
        g,z,w=pipes[k]
        other,h,b=pipes[j]
        if abs(z-h)<(w+b)/2 and g.intersection(other).area>.01:err.append(k+' / '+j)
    # Sprawdzamy także podejścia do króćców. Parametr w to pełny pas z izolacją.
    legs=[]
    for tag,(k,dest,path) in cfg['podejscia'].items():
        z,w,trace=cfg['trasy'][k]
        parent=cfg['trojniki'].get(tag)
        if parent:
            base=cfg['podejscia'][parent]
            check(base[0]==k and any(abs(dist(a,path[0])+dist(path[0],b)-dist(a,b))<1e-5
                  for a,b in zip(base[2],base[2][1:])),tag+' / trójnik')
        elif k=='SKR':
            check(min(dist(p,q) for p in path for q in sk)<1,tag+' brak połączenia')
        else:
            check(any(abs(p[2]-z)<1 and LineString(trace).distance(Point(*p[:2]))<1 for p in path),tag+' brak połączenia')
        check(any(plan[dest][0].distance(Point(*p[:2]))<1 and plan[dest][1]<=p[2]<=plan[dest][2] for p in path),tag+' / brak styku '+dest)
        for a,b in zip(path,path[1:]):
            p=Point(*a[:2]) if a[:2]==b[:2] else LineString([a[:2],b[:2]])
            g=p.buffer(w/2)
            lo=min(a[2],b[2])-w/2
            hi=max(a[2],b[2])+w/2
            clear(g,[dest],lo,hi,'podejście '+tag)
            check(OUTLINE.covers(g) and hi<=2800,tag+' / ściana')
            check(hi<=2600 or g.disjoint(box(*BEAM['rect'])),tag+' / belka')
            for other,(q,h,u) in pipes.items():
                if other==k or (tag=='XL2' and other=='ZAS-P'): continue
                if lo<h+u/2 and hi>h-u/2 and g.intersection(q).area>.01:err.append(tag+' / '+other)
            for other,q,h,H in legs:
                if ((other==parent or (tag=='CYR-Z' and other=='W-P')) and a==path[0]
                    and q.distance(Point(*a[:2]))<1 and h<=a[2]<=H):continue
                if tag!=other and lo<H and hi>h and g.intersection(q).area>.01:err.append(tag+' / '+other)
            if lo<1500 and dest!='PC' and zones(plan)['PC'].intersects(g):err.append('przed PC / '+tag)
            if lo<1610 and dest!='ZAS' and g.intersects(LineString(STOPS+[(2640,-7920),(3230,-7420)]).buffer(R['cwu_przewoz']/2)):
                err.append('transport / '+tag)
            legs.append((tag,g,lo,hi))
    # Magistrala CO01 w izolacji podłogi zaczyna się tam, gdzie kończą się oba zejścia (P-193).
    main=magistrale()['CO01']
    for tag,g in zip(('ROZ-Z','ROZ-P'),main):
        check(g.distance(Point(*cfg['podejscia'][tag][2][-1][:2]))<1,tag+' / magistrala')
    return err


def magistrale():
    """Pary 26 × 3 na −0,15 w izolacji podłogi: {rozdzielacz: (zasilanie, powrót)}. Dane wspólne z arkuszem CO-1.14."""
    t=yaml.safe_load((B/'instalacje/trasy_parter.yaml').read_text('utf8'))
    return {k:tuple(LineString(t[n]).offset_curve(d,join_style=2) for d in (40,-40))
            for k,n in (('CO01','magistrala_co01'),('CO02','magistrala'))}


def sat_inputs(cfg=C):
    """E13.2 ma luki w numeracji. Zliczamy konkretne używane linie na rysunku."""
    import pymupdf
    with pymupdf.open(next((SOURCE/'PDF').glob('E13-2*'))) as pdf:
        raw='\n'.join(p.get_text() for p in pdf)
    base=re.findall(r'^(Z\d\d)\n([^\n]+)\n([^\n]+)\n([^\n]+)',raw,re.M)
    if len(base)!=46 or len({z for z,*_ in base})!=46:raise ValueError('sprawdź E13.2')
    s=cfg['satel']
    if set(s['usuniete'])-{z for z,*_ in base} or set(s['zmienione'])-{z for z,*_ in base}:raise ValueError('SAT zmiany')
    rows=[(z,k,w,s['zmienione'].get(z,t)) for z,k,w,t in base if z not in s['usuniete']]+[(z,*v) for z,v in s['dodatkowe'].items()]
    if len(set(r[0] for r in rows))!=len(rows): raise ValueError('SAT powtórzona linia')
    if not all(('Z%d'%n,'ZA%02d'%(n-33)) in [r[:2] for r in rows] for n in range(34,42)):
        raise ValueError('SAT woda')
    return rows


def rack_gaps(u,cfg=C):
    r=cfg['rack']
    # Gniazda z tyłu. Front urządzeń dolnych na osobnych wspornikach bliżej lica perforowanego.
    return (r['front_U1_4'] if u<=4 else r['front'],max(r['tyl'],r['tyl_UPS']) if u==1 else r['tyl'])


def distribution(cfg=C):
    rows,_,wires,power=budget()
    zb=CONFIG['poe_zalozenia_W']['ZB'];power-=zb[0]*zb[1]                             # P-290: ZB01 niekupowany, sam kabel
    din=[]
    if 'rg_t1b' in cfg:
        for field in ('A','B'):
            for tag,group,desc,n in cfg['rg_t1b'][field]:
                if n>19:raise ValueError('rezerwa rzędu '+tag)
                din.append([tag,group,desc,n,24-n])
    else:
        rows.extend([('A14','T1','',0),('B14','T1','',0)])
        for tag,group,desc,n in rows:
            if tag=='B07':desc='RA PWM2, UPS, SPD'
            incr,note=cfg['din'].get(tag,(0,''))
            n+=incr
            if n>19:raise ValueError('rezerwa rzędu '+tag)
            din.append([tag,group,' + '.join(filter(None,[desc,note])),n,24-n])
    rack=cfg['rack']
    max_h=T['meble']['RACK'][6]
    slots=set()
    for start,n,label,depth in cfg['rack_u']:
        occ=set(range(start,start+n))
        if occ & slots or start<1 or max(occ)>rack['U']: raise ValueError('U '+label)
        if depth+sum(rack_gaps(start,cfg))>T['meble']['RACK'][4]:raise ValueError('głębokość '+label)
        slots.update(occ)
    if rack['U']*44.45+80>max_h-rack['cokół']:raise ValueError('wysokość RACK')
    n_rows=len(din)//2
    for prefix,z in cfg['osie_od_dolu'].items():
        if len(z)!=n_rows or z[0]<300 or z[-1]>T['meble']['RG'][6] or min(b-a for a,b in zip(z,z[1:]))<125:raise ValueError('rozstaw '+prefix)
    if not any(('Amp ' in item[2] or 'WiiM' in item[2]) for item in cfg['rack_u']):raise ValueError('audio')
    if cfg['din'].get('B13',[0])[0]<10:raise ValueError('ochrona tac')
    if len({k for k,t in wires})!=len(wires):raise ValueError('powielony tor')
    if any(float(r['L [m]'].replace(',','.'))>90 for r in CABLES if r['Kabel'] in {q[0] for q in wires}):
        raise ValueError('długość LAN')
    ports=[]
    counts={'A':0,'B':0}
    def add(cable,target,vlan,side,poe=''):
        if side:counts[side]+=1
        ports.append((cable,target,vlan,(side+str(counts[side]).zfill(2)) if side else 'park',poe))
    for k,t in wires:
        if t in ('W9','ZB01'):add(k,t,'—','')                # ZB01: sam kabel, bez portu (P-290)
        elif t.startswith('UP-'):add(k,t,'trunk','A' if k in ('C021','C189','C440') else 'B')
        elif t.startswith('LAN'):add(k,t,'60' if k=='C204' else '20','B')
        elif t in ('SAT01','W8','W10'):add(k,t,'30','B')
        else:
            vlan='40' if t.startswith(('CAM','FT')) else 'AP' if t.startswith('AP') else 'WAN2' if t=='ANT2' else '30'
            add(k,t,vlan,'A','PoE')
    add('lok.','UP-RA A','trunk','A')
    add('lok.','UP-RA B','trunk','B')
    for target,vlan in [('router','trunk'),('HA','60'),('NVR','40'),('NAS','60'),('UPS • rezerwa','10'),
                        ('Amp1','30'),('Amp2','30'),('Amp3','30'),('serwis','10'),('T/RH','10')]:
        add('lok.',target,vlan,'B')
    sat=cfg['satel']
    used=sat_inputs(cfg)
    if max(int(v[0][1:]) for v in used)>16+8*(sat['ekspandery']+sat['iors']):raise ValueError('SAT numeracja')
    if len(set(sat['wyjscia_w7']))!=2:raise ValueError('W7 / OUT')
    if set(sat['wyjscia_w7']) & set(sat['syrena']+sat['pir']+[3,5]):raise ValueError('W7 / OUT')
    loads={'RG':(sum(a[3] for a in din),len(din)*R['pojemnosc_rzedu']),
           'RACK':(len(slots),rack['U']),'PP':(len(wires),rack['pp']*rack['porty_pp']),
           'SW-A':(counts['A'],rack['sw_a']),'SW-B':(counts['B'],rack['sw_b']),
           'PoE W':(power,rack['poe_W']),'SAT Z':(len(used),min(sat['centrala'],16+8*(sat['ekspandery']+sat['iors'])))}
    for k,(n,m) in loads.items():
        if 100*(m-n)<({'SW-A':10,'SAT Z':20}.get(k,R['wolne_proc']))*m:raise ValueError('rezerwa '+k)      # SW-A 24 porty: 10 % od P-310 (3 wolne; kolejne urządzenie PoE może dostać zasilacz przy SW-B); SAT Z 20 % od P-301
    if power*(100+R['zapas_poe_proc'])>100*rack['poe_W']:raise ValueError('PoE')
    for group,ends in cfg['sw_din'].items():
        if len(set(ends))!=len(ends) or len(ends)>.7*16:raise ValueError('SW DIN '+group)
    pwm=cfg['pwm_t1']                                     # P-279: rezerwa liczona dla szafy, moduł najwyżej 8
    for pole in ('kanaly','wejscia'):
        n=[sum(k is not None for k in i[pole]) for i in pwm.values()]
        if max(n)>8 or 100*(8*len(n)-sum(n))<8*len(n)*R['wolne_proc']:raise ValueError('PWM '+pole)
    domains=[v for d in cfg['przydzial_t1'].values() for v in d]
    if len(set(v[2] for v in domains))!=4 or set(v[0] for v in domains)!={'S1','S2','J1','J4'}:
        raise ValueError('DIM')
    order=cfg['montaz_od_gory']['A']+cfg['montaz_od_gory']['B']
    if sorted(order)!=sorted(d[0] for d in din): raise ValueError('kolejność DIN')
    din.sort(key=lambda d:order.index(d[0]))
    return din,ports,loads


def pipes_p1():
    """Rury 26 × 3 od szyny CO do rozdzielaczy, zasilanie i powrót razem [m]. Rzuty z baz tras, piony z rzędnych."""
    def m(*paths): return sum(LineString(p).length for p in paths)/1000
    tr=C['trasy']; pod=C['podejscia']
    para=yaml.safe_load((B/'instalacje/trasy_parter.yaml').read_text('utf8'))
    pion=yaml.safe_load((B/'instalacje/pion_s1.yaml').read_text('utf8'))['podejscia']
    gora=yaml.safe_load((B/'instalacje/poddasze_co_PD11.yaml').read_text('utf8'))['magistrale_co']
    z=lambda p: sum(dist(a,b) for a,b in zip(p,p[1:]))/1000
    podl=3.23                                            # wierzch stropu; rury w izolacji podłogi poddasza
    co_z=tr.get('CO01-Z',tr['CO-Z'])[2]; co_p=tr.get('CO01-P',tr['CO-P'])[2]
    wsp_z=tr.get('P1-Z',tr['CO-Z']); wsp_p=tr.get('P1-P',tr['CO-P'])
    return dict(CO01=m(co_z,co_p)+z(pod['ROZ-Z'][2])+z(pod['ROZ-P'][2])+2*m(para['magistrala_co01'])+2*.5,
                wspolny=m(wsp_z[2],wsp_p[2]),
                CO02=2*(wsp_z[0]+150)/1000+2*m(para['magistrala'])+2*.5,
                pion=sum(m(pion[k][2])+podl-pion[k][0]/1000 for k in ('CO-Z','CO-P')),
                CO03=sum(m(gora[k]) for k in ('Z','P'))+2*.5)


def heat():
    """Pętle, przepływy i opory z tych samych obliczeń co arkusze CO (podlogowka_dom)."""
    import podlogowka_dom as M
    ozc=json.loads((IS/'ozc.json').read_text('utf8'))
    co=sum(v['PHI'] for v in ozc.values())/1000
    f=C['doba']
    daily=co*24+f['cwu_kWh']
    hours=co*24/f['limit_kW']+f['cwu_kWh']/f['cwu_kW']
    def tab(m,listwa):
        o,s=m.obliczenia(),m.petle()
        szereg={}                                        # pętle w szeregu to jeden obwód: L, przepływ i opór są już wspólne
        for k in s:
            if 'szereg' in s[k]['d']:szereg.setdefault(s[k]['d']['szereg'],[]).append(k)
        obce={b for v in szereg.values() for b in v}
        suma=lambda k,c:o[k][c]+sum(o[b][c] for b in szereg.get(k,[]))
        return [(k,'/'.join(s[k]['pom']),o[k]['L'],suma(k,'phi'),listwa(k),o[k]['G']/.994/60,o[k]['dp'],o[k]['sig'],o[k]['T'],suma(k,'A'),suma(k,'moc'),o[k]['ts'])
                for k in sorted(o) if k not in obce]
    loops=tab(M.model(0),lambda k:CO[k]['listwa'])
    upper=tab(M.model(1),lambda k:'LS03')
    flows=[sum(l[5]*60 for l in loops+upper if l[0].startswith(k)) for k in ('CO01','CO02','CO03')]
    source=f['limit_kW']*(1-1/f['cop'])
    if len(SONDY['sondy'])!=3 or any(v['glebokosc_m']!=100 for v in SONDY['sondy'].values()):
        raise ValueError('E6 / D1')
    if hours>24:raise ValueError('czas pracy')
    return dict(co=co,daily=daily,hours=hours,source=source,flows=flows,loops=loops,upper=upper,pipes=pipes_p1())


if __name__=='__main__':
    audit_sources()
    print(distribution()[2])
    h=heat()
    print(h['co'],h['flows'],h['hours'],h['loops'][:6])
    print(spatial())
    if spatial():raise SystemExit(1)
    scene=dict(skr=condensate(),bounds={k:[*g.bounds,z,Z] for k,(g,z,Z) in solids().items()},
               door=DOOR, walls=WALLS, cfg=C, points=P, ventilation=WM, wp=WK['WP2'],
               din=distribution()[0], sleeves=SLEEVES)
    (TMP/'scene.json').write_text(json.dumps(scene,ensure_ascii=False,indent=2),'utf8')
