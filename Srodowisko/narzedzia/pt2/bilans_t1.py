"""Obliczenia T1, zakres i założenia opisano w arkuszach. Dobór warunkowy."""
from math import hypot, ceil, pi
import json
import yaml
from technika_t1 import (C, IS, ROOT, CO, WK, WM, SONDY, CONFIG, distribution, heat, Point, LineString)
import openpyxl

WATER=json.loads((IS/'inst.json').read_text('utf8'))
OZC=json.loads((IS/'ozc.json').read_text('utf8'))
H=heat()
DIN,PORTS,LOADS=distribution()
PD=H['pipes']
LOOPS_PD=H['upper']


def Darcy(q,L,di,rho=994,mu=.716):
    """Przepływ w l/h, średnica wewnętrzna mm, lepkość mPa·s, rura hydraulicznie gładka."""
    d=di/1000
    v=q/3.6e6/(pi*(d/2)**2)
    re=rho*v*d/(mu/1000)
    # Pokazujemy strefę przejściową jawnie. Od Re 2000 ostrożnie przyjmujemy większy opór.
    lam=64/re if re<2000 else max(64/re,.3164/re**.25)
    return v,re,lam,lam*L/d*rho*v**2/2000


def source(cfg=C):
    f=cfg['doba']
    spec=f['limit_kW']*(1-1/f['cop'])
    vol=spec/(3*1.03*3.8)
    x,y=SONDY['przejscie_do_domu']['xy']
    collectors=[]
    for name,b in SONDY['sondy'].items():
        X,Y=b['xy']
        tail=(abs(X-x)+abs(Y-y))/1000
        length=2*(b['glebokosc_m']+tail)
        collectors.append((name,X,Y,tail,length,pi*(.0326/2)**2*length*1000))
    losses=[]
    for lps in [f['brine_l_s'],vol]:
        for mu in (5,8,12):
            for name,_,_,_,L,_ in collectors:
                v,re,lam,dp=Darcy(lps*3600/3,L,32.6,1030,mu)
                common=Darcy(lps*3600,12,32.6,1030,mu)[3]
                dp_sum=dp+common+18
                losses.append((name,lps,lps*20,mu,v,re,lam,dp,common,18,dp_sum,69-dp_sum if lps==f['brine_l_s'] else None))
    total_m=sum(b['glebokosc_m'] for b in SONDY['sondy'].values())
    return dict(spec=spec,load=1000*spec/total_m,full=13400*(1-1/f['cop'])/total_m,vol=vol,
                delta=spec/(f['brine_l_s']*1.03*3.8),collectors=collectors,losses=losses,
                content=sum(r[5] for r in collectors))


def hours(cfg=C):
    f=cfg['doba']
    pipes=sum(k['Q'] for k in WATER['circ'])/1000
    rows=[]
    for t in (0,4,8,12,24):
        for power in (11,12,13.4):
            q=f['cwu_kWh']+t*pipes
            co_hours=24*H['co']/power
            cwu_hours=q/f['cwu_kW']
            rows.append((t,power,q,24*H['co']+q,co_hours,cwu_hours,24-co_hours-cwu_hours,
                         22-co_hours-cwu_hours,24*H['co']/(22-cwu_hours)))
    return rows


def secondary():
    q1,q2,q3=H['flows']
    traces=[
        ('A','BUF → rozgałęzienie',sum(H['flows']),4,26,4,'T1, magistrala 32×3'),
        ('B','P1 → CO01',q1,PD['CO01'],20,1,'trasy_parter, 26×3'),
        ('C','Odejście do CO02 + 03',q2+q3,PD['wspolny'],26,2,'T1, wspólny 32×3'),
        ('D','Rozgałęzienie → CO02',q2,PD['CO02'],20,1,'trasy_parter, 26×3'),
        ('E','Rozgałęzienie → pion S1',q3,PD['pion'],20,1,'pion_s1, 26×3'),
        ('F','Pion S1 → CO03',q3,PD['CO03'],20,0,'poddasze_co, 26×3'),
        ('C*','Kontrola średnicy',q2+q3,PD['wspolny'],20,2,'Wariant wspólny 26×3')]
    data=[]
    for k,path,q,L,d,local,note in traces:
        v,re,lam,dp=Darcy(q,L,d)
        data.append((k,path,q,L,d,v,re,dp,local,1.25*dp+local,note))
    branches=[]
    for name,route in [('CO01',['A','B']),('CO02',['A','C','D']),('CO03',['A','C','E','F'])]:
        feed=sum(r[-2] for r in data if r[0] in route)
        loop=max(l[6] for l in H['loops']+H['upper'] if l[0].startswith(name))
        extra=9.0
        branches.append((name,' + '.join(route),feed,loop,extra,feed+loop+extra,(feed+loop+extra)/9.75))
    top=max(r[-1] for r in branches)
    return dict(data=data,branches=branches,head=top,criterion=ceil(top*1.15*10)/10)


def reserve_tanks():
    # Wykorzystanie izotermiczne przy przyjętych ciśnieniach manometrycznych w bar.
    # Dla DZ i CWU straty ciśnienia i zakres temperatur musi potwierdzić projektant IS.
    def row(id,V,e,p0,pi,pe,psv,vessel):
        use=(p0+1)*(1/(pi+1)-1/(pe+1))
        return (id,V,e,p0,pi,pe,psv,V*e,vessel,vessel*use,vessel*use-V*e,V*e/use)
    return [row('NW-CO',430,.012,1,1.3,2.2,2.5,25),
            row('NW-W',400,.020,2.8,3,5.5,6,25),
            row('DZ-PW',650,.015,1,1.25,2.6,3,25),
            row('NW-DZ',650,.015,1,1.25,2.6,3,50),
            row('NW-DZ+',650,.020,1,1.25,2.6,3,50)]


def elec(cfg=C,loads=LOADS):
    f=cfg['energia']
    poe=loads['PoE W'][0]
    own=sum(f['IT_W'].values())
    out=own+poe/f['sprawnosc_PoE']
    grid=out/f['sprawnosc_UPS']
    # Urządzenia PoE pobierają energię poza pomieszczeniem. Straty konwersji zostają przy szafie.
    heat=grid-poe
    total=heat+sum(f['cieplo_W'].values())
    vent=.34*WM['q']*5
    cam=cfg['kamery']
    raw=(cam['liczba']+cam['domofon'])*cam['Mbps']*cam['dni']*86400/8e6
    if sum(t.startswith('CAM') for _,t,*_ in PORTS)!=cam['liczba']:raise ValueError('NVR')
    if out>.7*f['UPS_W'] or grid+f['ladowanie_W']>f['W20_W']:raise ValueError('UPS / W20')
    def curve(w):
        for row in f['UPS_tabela']:
            if row[0]>=w:return row[0],row[1+f['BP']]
        raise ValueError('UPS • poza tabelą')
    test,minutes=curve(out)
    ref,tref=curve(f['UPS_E13'][0])
    if ref!=300 or tref<f['UPS_E13'][1] or minutes<f['UPS_min']:raise ValueError('UPS • czas')
    if f['chlodzenie_jawne_W']<total-vent:raise ValueError('ciepło IT')
    return dict(own=own,out=out,grid=grid,heat=heat,total=total,vent=vent,raw=raw,usable=raw*cam['narzut'],
                air=heat/(.34*7),reserve=f['W20_W']-grid-f['ladowanie_W'],
                wh=out*f['UPS_min']/60,poe=poe,test=test,minutes=minutes,tref=tref)


if __name__=='__main__':
    s=source()
    print({k:v for k,v in s.items() if k!='losses'})
    print(s['losses'][2::3])
    print(secondary()['branches'],secondary()['criterion'])
    print(elec(),reserve_tanks())
    print(LOOPS_PD[:2],PD)

def transfer(cfg=C):
    """Próba TR-114 w styropianie. Poza zakresem są łączniki, zbrojenie i akustyka."""
    from shapely.geometry import box
    import re
    z,d,path=cfg['trasy']['TR-114']
    trial=LineString(path).buffer(d/2)
    if not box(2800,-10060,3370,-8910).contains(Point(path[0])): raise ValueError('H03')
    measures=[]
    wb=openpyxl.load_workbook(ROOT/'02_Kondygnacje/02_Poddasze/Obliczenia_PD11.xlsx',read_only=True,data_only=True)
    # Pętle CO03 leżą wyżej, w jastrychu od +3140. W ociepleniu obok kanału są tylko magistrale CO03, woda i kanały.
    if z+25.5>3140-30:raise ValueError('transfer / jastrych')
    gora=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/poddasze_co_PD11.yaml').read_text('utf8'))['magistrale_co']
    for k,line in gora.items():
        measures.append((trial.distance(LineString([(x,-y) for x,y in line])),'magistrala CO03',k))
    for k,w,_,s in list(wb['Osie instalacji'].values)[1:]:
        if w=='S-WENT-KANAL':continue                    # P-247: kanały poddasza biegną w obudowie i nad sufitem, nie w podłodze
        pts=[list(map(int,p)) for p in re.findall(r'(\d+),(-?\d+)',s)]
        if len(pts)>1:measures.append((trial.distance(LineString(pts)),'osie',k))
    wb.close()
    if min(measures)[0]<70 or z-25.5<3000:raise ValueError('transfer / ocieplenie')
    area=.051*d/1000
    speed=WM['q']/3600/area
    dh=2*.051*(d/1000)/(.051+d/1000)
    L=LineString(path).length/1000
    return dict(speed=speed,loss=(.04*L/dh+4)*1.2*speed**2/2,near=min(measures),L=L)


SAT_URLS=["https://www.satel.pl/produkty/sswin/integra/plyty-glowne-integra/integra-128-plus/","https://www.satel.pl/produkty/sswin/integra/moduly-rozbudowy-wejsc-i-wyjsc-integra/int-e/","https://www.satel.pl/api/download/manuals/10624#page=3","https://www.satel.pl/produkty/komunikacja-i-powiadamianie/komunikacja-tcp-ip/ethm-1-plus/","https://www.satel.pl/produkty/sswin/obudowy/metalowe-z-transformatorem/omi-4/"]
def sat_budget(cfg=C):
    """Próba pakowania bez szyn mocujących i sprawdzenie limitu przed doborem odbiorów polowych."""
    from shapely.geometry import box
    s=cfg['satel']
    layout=s['kaseta']
    if sum(name.startswith('E0') for name in layout)!=s['ekspandery'] or not all(k in layout for k in ('ETHM','ORS')):
        raise ValueError('kaseta SAT')
    g=[]
    for name,(u,v,w,h) in layout.items():
        area=box(u,v,u+w,v+h)
        if not box(15,15,315,390).covers(area) or any(area.distance(q)<20 for q in g):
            raise ValueError('luz SAT '+name)
        g.append(area)
    p=s['zasilanie']
    q=[('INTEGRA 128 Plus',1,130,200),('INT-E',s['ekspandery'],35,80),
        ('INT-IORS',s['iors']-s['iors_lokalne'],35,350),('ETHM-1 Plus',1,70,80)]
    fixed,peak=[sum(n*row[idx] for _,n,*row in q) for idx in (0,1)]
    allowance=(p['bateria_Ah']*p['udzial']-p['alarm_A']*p['alarm_h'])*1000/p['h']
    headroom=min(p['limit_A']*1000,p['alarm_A']*1000)-peak
    if allowance<=fixed or headroom<=0 or p['h']<12:raise ValueError('zasilanie SAT')
    # P-294: odbiory z wybranych modeli; w alarmie komplet syren i po jednej czujce dymu, czadu i zalania w stanie maksymalnym
    o=s['odbiory']
    dozor=sum(n*g for n,g,*_ in o.values())
    alarm=dozor+sum((m-g)*(1 if k in ('TSD-1','FD-1') else n) for k,(n,g,m,_) in o.items())
    if dozor>.8*(allowance-fixed) or alarm>p['limit_A']*1000-fixed:raise ValueError('odbiory SAT')
    return dict(odbiory=o,dozor=dozor,odb_alarm=alarm,items=q,base=fixed,max=peak,limit=allowance,available=allowance-fixed,alarm=headroom)


def verify():
    from elektryka_t1 import contacts, panels, led_budget
    e=elec()
    if len(contacts())!=48 or len(panels(DIN))!=105 or len(led_budget())!=4:raise ValueError('T1 / IE')
    p=secondary()
    s=source()
    tr=transfer()
    if any(v[-2]<0 for v in reserve_tanks() if v[0]!='DZ-PW'):raise ValueError('naczynie')
    if any(v[-1]<0 for v in s['losses'] if v[-1] is not None):raise ValueError('solanka')
    if min(k[-2] for k in hours() if k[0]==0 and k[1]==12)<0:raise ValueError('doba')
    return dict(SAT_dozor_reszta_mA=round(sat_budget()['available']),P1_m=p['criterion'],RACK_W=round(e['heat']),ICT_UPS_W=round(e['out']),
                pomieszczenie_W=round(e['total']),TR_os_CO_mm=round(tr['near'][0]),
                NW_DZ_min_l=round(reserve_tanks()[-1][-1],2),NVR_TB=round(e['usable'],3))
