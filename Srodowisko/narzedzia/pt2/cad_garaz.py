"""G3 • Rzut i trzy rozwinięcia. CADCraft MCP, ISO A1 poziomo, layout 1:1, fit=false."""
from types import SimpleNamespace
import json
import sys

import yaml
from shapely.geometry import box, Point, Polygon

from garaz_g3 import TMP, ROOT, DATA, G, BIKES, rect, check, axle, bicycle

sys.path.insert(0,str(ROOT/'Srodowisko/narzedzia'))
from bagnowka.cad import Rys
from kontrola_rysunkow import sprawdz

M=DATA['meble']
P=json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))['punkty']
V,err=check(M,P)
EV,err2=check(M,P,True)
if err or err2:
    raise ValueError(err+err2)
pr=yaml.safe_load((ROOT/'Srodowisko/dane/projekt.yaml').read_text('utf8'))
pr['projekt'].update(rewizja='G3',data='2026-12-25')
r=Rys('A1','F-1.15','Garaż  /  Dwa stanowiska i warsztat',
      'Funkcja, przejścia i wyposażenie   •   wymiary w mm od lic wykończonych   •   PW K, PB, PT02 i rev2',
      'Wnętrza   /   garaż','1:25',SimpleNamespace(pr=pr),'G3 — do uzgodnienia, nie do realizacji')
mint=(208,231,223)
steel=(218,227,233)
wood=(239,220,192)
grey=(235,235,232)
ink=(35,88,84)
blue=(96,149,164)
rust=(171,81,39)
W='W-MEBLE'

def txt(x,y,text,h=2.2,a=0,layer='X-OPISY'):
    r.tekst(text,(x,y),h,25,'MC',layer,rot=a,gr=h>=2.4,tlo=True)

def fill(shape,color=grey,layer=W):
    r.wypelnij(shape,color)
    r.wielokat(shape,layer)

def dim(xx,base,ref,vertical=False):
    r.wymiary(xx,base,25,'y' if vertical else 'x',ref,'mm')

def line(x,y,u,v,layer=W):
    r.linia((x,y),(u,v),layer)

def title(x,y,t,w):
    r.pt(t,x,y,3.8,gr=True).rgb=ink
    r.p.add_line((x,y-4),(x+w,y-4),dxfattribs={'layer':'X-RAMKA','lineweight':35}).rgb=ink

def point(k,layer,dx=0,dy=0):
    x,y=P[k][2:4]
    r.m.add_circle((x,y),47,dxfattribs={'layer':layer}).rgb=rust
    if k in ['Gr2a','Gr2b','Gr4']:
        r.wielokat(box(x-600,y-46,x+600,y+46),layer)
    elif k in ['Gr1a','Gr1b']:
        r.wielokat(box(x-40,y-450,x+40,y+450),layer)
    elif k=='GrW':
        r.wielokat(box(x-395,y-13,x+395,y+13),layer)
    txt(x+dx,y+dy,k,1.9,layer=layer)

def plan():
    title(30,548,'01   /   Rzut garażu   •   przód obu aut do DG1',388)
    r.rzutnia(25,175,397,363,(3990,-3500),25)
    r.polnoc(398,523)
    r.podzialka(225,185,25,3)
    for coords in [(-120,-6760,135,-4080),(-120,-2060,135,120),(135,-135,480,120),
                   (5980,-135,7860,120),(7605,-4173,7860,-135),(7500,-5000,7860,-4173),
                   (7520,-6060,7860,-5920),(6220,-6400,7860,-6060),(6220,-6760,6560,-6400),
                   (5600,-7000,6220,-6660),(1690,-7000,4680,-6660),(135,-7000,770,-6660)]:
        g=box(*coords)
        r.kreskuj(g,'SILIKAT',25)
        r.wielokat(g,'A-SCIANA-PRZEKROJ')
    for coords in [(-60,-4080,15,-2060),(4680,-6920,5600,-6840),(480,-184,5980,-132)]:
        r.wielokat(box(*coords),'A-STOLARKA')
    for x,y,a,start,end in [(825,-6985,(825,-7795),270,360),(7845,-5055,(8655,-5055),270,360)]:
        line(x,y,*a,'A-STOLARKA')
        r.m.add_arc((x,y),810,start,end,dxfattribs={'layer':'A-OTWIERANIE'})
    r.m.add_arc((4680,-6840),920,0,90,dxfattribs={'layer':'A-OTWIERANIE'})
    line(4680,-6840,4680,-5920,'A-STOLARKA')
    r.wielokat(box(480,-2900,5980,-135),'A-NAD')
    txt(3300,-2810,'DG1 otwarta',1.8)
    for y in [-3920,-3680]:
        line(135,y,7605,y,'A-NAD')
    for k,row in M.items():
        g=rect(row)
        x,y,w,d,h=row[2:7]
        cx,cy=g.centroid.coords[0]
        if k in G['auta']:
            b=G['auta'][k]['szer_nadwozia']/2
            fill(box(cx-b+180,y+180,cx+b-180,y+d-180).buffer(180),steel if k=='AUTO-A' else mint)
            roof=box(cx-b+220,y+(400 if k=='AUTO-A' else 1200),cx+b-220,y+d-1850)
            fill(roof.buffer(80),(246,247,246))
            for s in (-1,1):
                line(cx+s*(b-140),y+d-1770,cx+s*(b-36),y+d-1080)
                fill(box(cx+s*(w/2-130),y+d-1550,cx+s*w/2,y+d-1440),grey)
            line(cx-b+28,y+d-1080,cx+b-28,y+d-1080)
            txt(cx+110,y+d-475,'VW   /   TOURAN' if k=='AUTO-A' else 'KIA   /   RIO  SEDAN',3.3)
            txt(cx+110,y+d-725,f'{int(b*2)} × {d}   /   z lusterkami {w}',2.1)
            r.wielokat(g,'K-STREFA')
            r.m.add_arc((cx-b,y+d-1530),1050,224,270,dxfattribs={'layer':'A-OTWIERANIE'})
            line(cx-b,y+d-1530,cx-b-750,y+d-2265,'W-FRONTY')
        elif k in BIKES:
            fill(bicycle(row),mint)
            u,v=axle(row)
            line(u-58,v,u+58,v)
            line(u,v-58,u,v+58)
            line(u-210,v+280,u+848,v-1131)
            txt(u+173,v-198,'R0'+k[-1],2.2)
        elif k in ('W8-EV','W9-REZ'):
            fill(g,wood,'E-SILA')
        elif k=='KOSIARKA':
            fill(g,wood)
            txt(cx,cy,'Kosiarka',2.2)
        else:
            fill(g,wood if k in ['WARSZTAT','O11-POL'] else grey,'W-ZABUDOWA')
            if k=='ZG2-M':
                r.wielokat(box(x+75,y+39,x+w-40,y+d-39),'W-MEBLE')
                r.m.add_circle((x+122,cy),25,dxfattribs={'layer':'W-MEBLE'})
            t={'W10-INV':'PV','O11-POL':'O11','WARSZTAT':'Stół','SLUPEK':'Regał','ZG2-M':'ZG2'}.get(k,k)
            if k=='W10-INV': continue
            txt(cx,cy+(113 if k=='WARSZTAT' else 0),t,2.1,90 if d>w else 0)
    q=building['instalacje']['urzadzenia']['CO01']['box']
    fill(box(q[0],q[1],q[3],q[4]),steel,'W-ZABUDOWA')
    txt((q[0]+q[3])/2,-6860,'CO01 / LS01',2)
    for x,y in [(3310,-3990),(4140,-5715),(6060,-3410)]:
        fill(Point(x,y).buffer(300),mint,'K-STREFA')
        fill(Point(x,y).buffer(97),ink)
    r.lam([(6590,-1960),(6060,-1210),(6060,-560),(5670,110)],'K-STREFA',lineweight=40).rgb=ink
    r.lam([(5660,-35),(5670,110),(5800,42)],W,lineweight=50).rgb=ink
    txt(2990,-373,'DG1   /   brama segmentowa 5500 × 2300',2.6)
    txt(7240,-5460,'Do domu',2.1)
    txt(1480,-6450,'1.14',2.3)
    txt(382,-3490,'O2',2.2)
    point('Gr1a','O-OPRAWA',190)
    point('Gr1b','O-OPRAWA',-185,117)
    point('GrW','O-LED',-245,-68)
    for k in ['Gr4','Gr2a','Gr2b','Gr3']:
        point(k,'O-OPRAWA',0,133)
    for k in ['W8','W9','W10','W11','GN33','GN34','W12']:
        point(k,'E-GNIAZDO' if k.startswith('GN') else 'E-SILA',-241 if k=='W9' else (0 if k=='GN34' else 245),-158 if k=='GN34' else 0)
    for k in ['PIR05','DET01','KT13','BR01','BR02']:
        point(k,'T-SSWIN',-225 if k=='PIR05' else 50,148)
    point('TS17','T-AUTOMATYKA',-20,140)
    point('KL13','E-STEROWANIE',-198,0)
    point('CAM07','T-LAN',-548,72)
    dim([135,480,5980,7605],365,120)
    dim([135,7605],616,120)
    a,b=rect(M['AUTO-A']).bounds,rect(M['AUTO-B']).bounds
    dim([135,a[0],a[2],b[0],b[2],M['ROWER-1'][2],7605],-2680,-2540)
    dim([135,770,1690,4680,5600,6220,7605],-7230,-7000)
    dim([-6660,-4080,-2060,-135],-353,-120,True)
    dim([-6660,-135],-620,-120,True)
    dim([-6060,-5000,-4173,-3500,-2730,-1960,-1190,-705,-135],8930,7860,True)
    dim([rect(M['BESS']).bounds[3],a[1],a[3],-135],2100,2000,True)
    dim([rect(M['WARSZTAT']).bounds[3],b[1],b[3],-135],3800,3745,True)

def wall(index,origin,name):
    x0=origin
    y0=406-index*167
    length=[5925,6525,7470][index]
    title(438,y0+142,name,378)
    r.rzutnia(430,y0-13,392,153,(origin+length/2,1350),25)
    def b(x,y,w,h,m=grey):
        fill(box(x+x0,y,x+x0+w,y+h),m)
    b(0,0,length,2800,(251,251,249))
    r.rzedne(x0-450,[(0,'±0,00'),(2110,'+2,11'),(2800,'+2,80')],25)
    if index<2:
        c=1095 if index==0 else 5430
        b(c-450,2060,900,100,wood)
        txt(origin+c,2295,'Gr1b' if index==0 else 'Gr1a',2.2)
    if index==0:
        b(80,90,490,293)
        for xc in [145,502]:
            fill(Point(origin+xc,85).buffer(85),steel)
        txt(origin+353,605,'Kosiarka',2.3)
        chain=[80,570]
        for k in BIKES:
            cx=-axle(M[k])[1]-135
            chain.append(cx)
            for u in [cx,cx+851]:
                r.m.add_ellipse((origin+u,350),major_axis=(0,350),ratio=.8,dxfattribs={'layer':W})
            r.lam([(origin+cx,350),(origin+cx+331,295),(origin+cx+717,738),
                   (origin+cx+252,728),(origin+cx,350)],W)
            line(origin+cx+220,880,origin+cx+331,295)
            line(origin+cx+851,350,origin+cx+680,885)
            txt(origin+cx+310,1050,'R0'+k[-1],2.1)
        b(4565,1120,160,160)
        txt(origin+4645,1420,'W9',2.4)
        b(4865,0,920,2080)
        txt(origin+5325,1100,'1.01',2.5)
        dim([origin+i for i in chain+[4645,4865,5785]],-235,0)
        dim([0,885,1200,2080,2800],origin+length+310,origin+length,True)
    if index==1:
        b(2580,1500,2020,800,steel)
        line(origin+3590,1500,origin+3590,2300)
        txt(origin+3590,1900,'O2',2.5)
        b(15,590,550,260,steel)
        b(258,850,42,235)
        txt(origin+280,1260,'ZG2')
        for radius in (182,200):
            r.m.add_circle((origin+2200,823),radius,dxfattribs={'layer':W})
        chain=[0]
        for k in ['W8','W12','GN33']:
            x=P[k][3]+6660
            chain.append(x)
            b(x-73,P[k][4],146,251 if k=='W8' else 82)
            txt(origin+x,523,k,2.2)
        dim([origin+i for i in sorted(chain+[565,2580,4600,5430,6525])],-235,0)
        dim([0,1200,1500,2300,2800],origin+length+310,origin+length,True)
    if index==2:
        b(4201,1200,529,595,steel)
        txt(origin+4465,1500,'PV / W10',2.1)
        b(5030,0,585,1694,steel)
        for z in range(233,1620,233):
            line(origin+5030,z,origin+5615,z)
        txt(origin+5323,754,'BESS',2.4)
        b(7020,590,450,260,steel)
        txt(origin+7245,1060,'ZG2')
        b(1435,0,550,2240,wood)
        b(1455,45,510,835,steel)
        for z in [900,1200,1500,1800]:
            b(1455,z,510,276)
        b(1995,2174,940,32,wood)
        b(2925,860,976,40,wood)
        b(2930,0,35,860,steel)
        b(3535,0,35,860,steel)
        for z in [60,445]:
            b(2930,z,604,30,wood)
        b(3570,40,320,815,steel)
        for z in [245,420,605,747]:
            line(origin+3570,z,origin+3890,z)
        b(2940,1170,946,665,steel)
        for z in G['polki']:
            b(2925,z,976,32,wood)
        b(3018,1830,790,20,mint)
        txt(origin+3413,1710,'GrW',2)
        txt(origin+3413,1400,'Narzędzia',2.3)
        b(3119,1054,192,92)
        txt(origin+3480,1100,'GN34',1.8)
        b(2005,910,920,1100)
        b(2090,990,750,935,steel)
        b(2005,864,920,36,wood)
        # rozdzielacz CO01 z listwą LS01 we wnęce pod O11 (P-193), odbicie: u = 7605 − x
        q=building['instalacje']['urzadzenia']['CO01']['box']
        b(7605-q[3],q[2],q[3]-q[0],q[5]-q[2],steel)
        txt(origin+7605-(q[0]+q[3])/2,560,'CO01 + LS01',2.3)
        txt(origin+7605-(q[0]+q[3])/2,400,'850 × 700 × 110',1.8)
        txt(origin+2465,1440,'O11',2.6)
        b(5915,0,920,2080)
        txt(origin+6375,1130,'1.14',2.6)
        dim([origin+i for i in [0,1435,2005,2925,3901,4201,4730,5030,5615,5915,6835,7470]],-244,0)
        dim([0,900,1859,2159,2800],origin+length+304,origin+length,True)

def report():
    title(30,166,'05   /   Kontrola przejść',184)
    rows=[(label,int(V[k]),int(EV[k])) for k,label in [
        ('srodek','Pomiędzy lusterkami'),('wschod','Od prawego lusterka do rowerów'),
        ('zakupy','Do półki pod O11'),
        ('brama','Mniejszy luz w otworze DG1'),('bess','Od obrysu A do BESS'),
        ('blat','Od tyłu auta do blatu')]]
    r.tabela(30,155,[('Odległość w mm',100),('Dzisiaj',40),('Dwa EV',44)],rows,2.45,2.25)
    r.pakapit('EV referencyjny ma 4500 × 2000 mm z lusterkami. Przód obu aut na Y = −750. Osie X = 1810 i 4720. Sprawdzić drzwi i porty wybranych modeli.',30,87,182,2.55,inter=1.65)
    r.pakapit('Zakładana osoba Ø600. Drzwi kierowców otwierane pojedynczo na 750. Rowery na obu kołach. Przy mijaniu kierownic luz ok. 12 mm. Przed akceptacją wykonać próbę 1 do 1 z własnymi rowerami.',30,56,182,2.55,inter=1.65)
    title(227,166,'06   /   Obsługa i etapy',189)
    for y,t in [(152,'R01–R04   /   Podpórki własne. Osie tylnych kół X = 6620 co 770 wzdłuż ściany. Wycofać ukośnie, przestawić w bok i wyprowadzić tyłem. Kosiarka luzem przy DG1, pałąk złożony.'),
                (121,'Warsztat   /   Blat 976 × 490 na +900. Dwie półki nad tablicą, GrW pod dolną. GN34 na +1100. Pod półką O11 szafka CO01 z LS01, przed nią 700 wolne do obsługi. Regał 550 × 315. RG i RACK w 1.14 wg F-1.14.'),
                (91,'W8   /   Zachód, jedno urządzenie 11 kW z DLB. W9 na wschodzie to wyłącznie puszka, rura Ø50 z pilotem i Cat.6 w Ø25. Dobór osprzętu i trasy wymagają uzgodnienia WE.'),
                (60,'BESS i PV   /   Ściana południowa. Ochrona od uderzeń, mocowanie, odstępy i przewody do falownika do sprawdzenia wg DTR. Do pełnego serwisu zwolnić stanowisko A.'),
                (31,'Nakładka punktów wg modelu PT02. Wymiary wyposażenia referencyjne. Dokument do akceptacji układu.')]:
        r.pakapit(t,227,y,186,2.48,inter=1.7)
    r.pakapit('PU-G   /   Szara posadzka poliuretanowa z kwarcem. Ściany białe na pełną wysokość, dąb i grafit w zabudowie. O11 i jego otwarcie sprawdzić z dostawcą stolarki EI30.',440,57,191,2.6,inter=1.8)
    r.pakapit('Gr1a i Gr1b na +2110 poniżej DG1. Gr4 poza płatem. Zlew ZG2 w narożniku SW. Podejścia do koordynacji IS. Zakaz wiercenia w posadzce.',440,32,191,2.5,inter=1.7)

building=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))
assert building['otwory']['DG1']['rect']==[480,-120,5980,120]
plan()
for i,t in enumerate(['02   /   Wschód   •   kosiarka i cztery rowery','03   /   Zachód   •   zlew i ładowanie','04   /   Południe   •   warsztat, O11 i PV']):
    wall(i,14000+i*12000,t)
report()
path=TMP/(r.nr+'.dxf')
r.d.saveas(path)
issues,n,dimensions=sprawdz(path)
print(n,dimensions,issues)
if issues:
    raise SystemExit(1)

# Drugi arkusz • ten sam układ współrzędnych domu i arkusz A1.
from garaz_g3 import technical, technical_scenario, budget, CONFIG, audit_sources
audit_sources()
assert technical_scenario(pts=P)[5]=='OK'
rows,loads,cables,power=budget()
r=Rys('A1','F-1.14','Maszynownia  /  Rozdzielnica i RACK',
      'Wspólny wariant z F-1.15   •   wymiary w mm od lic wykończonych   •   PW K, PB, PT02 i rev2',
      'Koordynacja   /   technika','1:25',SimpleNamespace(pr=pr),'G3 — do uzgodnienia, nie do realizacji')
title(30,548,'01   /   Pomieszczenie 1.14 i wejście z garażu',229)
r.rzutnia(28,370,230,167,(1800,-8120),25)
r.polnoc(244,521)
r.podzialka(61,365,25,2)
for coords in [(-120,-9680,135,-6660),(135,-7015,770,-6660),(1690,-7015,3585,-6660),
               (135,-9680,2485,-9425),(2485,-9680,2620,-8825),(2620,-8960,3585,-8825),
               (3585,-8960,3720,-6660)]:
    g=box(*coords)
    r.kreskuj(g,'SILIKAT',25)
    r.wielokat(g,'A-SCIANA-PRZEKROJ')
txt(1230,-6850,'D3 / 1.15',2.4)
for k,g in technical().items():
    x,y=g.centroid.coords[0]
    fill(g,wood if k in ['RG','SATEL','RACK'] else steel)
    txt(x,y+(126 if k=="RACK" else 0),k,2.4,90 if k in ['SATEL','WODA'] else 0)
    if k in ['RG','RACK','SATEL']:
        a,b,c,d=g.bounds
        extent=1000 if k=='RG' else 700
        r.wielokat(box(c,b,c+extent,d),'K-STREFA')
        line(c,b,c,d,'W-FRONTY')
        if k!='SATEL':
            dim([c,c+extent],b+100,b+25)
line(825,-6985,825,-7795,'A-STOLARKA')
r.m.add_arc((825,-6985),810,270,360,dxfattribs={'layer':'A-OTWIERANIE'})
dim([135,770,1690,3585],-6470,-6660)
dim([135,735,1000,1600,2485,3585],-9890,-9680)
dim([-9425,-9180,-8580,-8130,-7030],-345,-120,True)
dim([-9425,-7015],-580,-120,True)
dim([-9425,-8825,-7015],3980,3720,True)
dim([635,1730],-7260,-7180)
r.wielokat(box(2130,-7750,2960,-7150),'K-STREFA')
r.wielokat(box(1630,-9400,2330,-8840),'K-STREFA')
r.wielokat(box(1000,-9220,1600,-8520),'K-STREFA')
dim([1630,2330],-9010,-8900)
r.wielokat(box(1930,-8670,2070,-8530),'W-MEBLE')
txt(2000,-8440,'WP2',1.9)
r.m.add_arc((735,-8580),600,270,360,dxfattribs={'layer':'A-OTWIERANIE'})
line(735,-8580,1335,-8580,'A-STOLARKA')
point('PG1','O-OPRAWA',180)
r.wielokat(box(2184,-8450,2276,-7250),'O-OPRAWA')
point('CZ5','E-STEROWANIE',-198)
point('W20','E-SILA',105,-97)
point('DET02','T-SSWIN',16,112)
point('ISP01','T-LAN',179,211)
line(830,-9090,934,-8970,'T-LAN')
point('GN32','E-GNIAZDO',202)
point('MAN02','T-SSWIN',256,60)
point('K-OK','T-AUTOMATYKA',-133,-90)
title(287,548,'02   /   Ściana zachodnia • widok od wschodu',206)
xo=12000
r.rzutnia(290,368,202,166,(xo+1205,1275),25)
fill(box(xo,0,xo+2410,2800),(252,252,250))
r.rzedne(xo-475,[(0,'±0,00'),(400,'+0,40'),(2000,'+2,00'),(2200,'+2,20'),(2800,'+2,80')],25)
fill(box(xo+245,0,xo+845,400),steel)
fill(box(xo+245,400,xo+845,2000),grey)
for u,n,t in CONFIG['rack_u']:
    bottom=488+(u-1)*44.45
    fill(box(xo+302,bottom,xo+788,bottom+n*44.45),mint if u>=19 else wood)
txt(xo+545,205,'RACK 32U',2.2)
fill(box(xo+875,1500,xo+1275,1900),steel)
txt(xo+1075,1700,'SATEL')
for key in ['GN32','MAN02']:
    cy=P[key][4]
    fill(box(xo+1000,cy-45,xo+1150,cy+45))
    txt(xo+1075,cy,key,1.8)
fill(box(xo+1295,0,xo+2395,2200))
for j,(code,ids,t,n) in enumerate(rows):
    a=xo+1354+546*(j//13)
    b=1790-125*(j%13)
    fill(box(a,b,a+432,b+95),(255,255,255))
    fill(box(a,b,a+n*18,b+95),wood if j<13 else mint)
    txt(a+216,b+47,code,1.85)
txt(xo+1845,2045,'RG   /   LZ',2.35)
txt(xo+1845,145,'Rezerwa tras',2.05)
dim([xo+i for i in [0,245,845,1295,2395]],-245,0)
dim([0,1100,1500,1900,2200,2800],xo+2670,xo+2410,True)

title(515,548,'03   /   Bilans miejsca   •   zapas liczony od pojemności',299)
r.tabela(515,534,[('Zasób',72),('Zajęte',52),('Razem',56),('Wolne',56),('Wolne %',63)],
         [(k,a,b,b-a,f'{100*(b-a)/b:.1f}'.replace('.',',')) for k,(a,b) in loads.items()],3,3)
for y,t in [(463,'RG  /  Propozycja E15.2 zamiast trzech osobnych obudów. Wydzielone sekcje RG-E, RG-A i R-AUT. Wymiary zewnętrzne 1100 × 500 × 2200 mm. Bez wnęki i kucia SZ9.'),
            (433,'SATEL  /  Centrala osobno na ramie, lico w osi RG. Pomiędzy szafami 450 mm na obudowę 400. RACK na cokole 400. Wymiar projektowy 600 × 600 × 1600 mm.'),
            (403,'Obsługa od wschodu. Linia przerywana oznacza pas dla serwisanta. D3 otwierają się do środka. Przed serwisem RG zamknąć D3. Prześwit skrzydło – korpus 190 mm. Pole przy PC odsunięte o 130 od narożnika ze względu na CO01.'),
            (373,'Weryfikacja obudów przed zamówieniem obejmuje przewody, dostęp do tyłu urządzeń, temperaturę, wilgotność i ochronę przed zalaniem. Źródła i założenia w Bilans_G3.md.')]:
    r.pakapit(t,515,y,293,3.05,inter=1.65)
title(30,332,'04   /   Pole A   •   zasilanie i odpływy',230)
title(287,332,'05   /   Pole B   •   automatyka i zasilacze',230)
for j,x in enumerate([30,287]):
    r.tabela(x,318,[('Rząd',22),('Źródło',42),('Grupa funkcjonalna',112),('M',24),('Luz',30)],
             [(k,ids,t,n,24-n) for k,ids,t,n in rows[13*j:13*j+13]],2.95,3.7)
title(546,332,'06   /   RACK   •   19 cali, numeracja od dołu',268)
r.tabela(546,318,[('Pozycja',46),('Liczba U',41),('Urządzenie lub rezerwa celowa',181)],
         [(f'U{u:02}'+(f'–{u+n-1:02}' if n>1 else ''),n,t) for u,n,t in CONFIG['rack_u'][::-1]],2.85,3.25)
r.pakapit('Wolne 10U   /   U06, U14–18 i U29–32. Wentylacja dachowa poza szynami. PDU oraz miejsce na baterię wliczone do zajętości.',546,128,265,3,inter=1.62)
r.pakapit('PoE+   /   20 odbiorników, szacunkowo 312 W. Założenie dla SW-A wynosi 480 W. Oba przełączniki mają po 48 portów RJ45 i osobny tor SFP.',546,99,265,3,inter=1.62)
for x,t,notes in [(30,'07   /   Podstawa bilansu',[
    'Rewizja 2   /   E14.1 (E) 157M, E14.2 (A) 63M, E14.3 (R) 127M. Razem 347M. Oznaczenia E1…R12 odnoszą się do rzędów źródłowych. W9 ma 8M na przyszłą ładowarkę.',
    'Dodatki   /   3 × 7M PWM ogrodu, 8M na zasilacz, 4M na ochronę i 4M na DIM3 oraz rezerwę DIM4. Razem 37M. Zapas 30% dotyczy całej szafy.',
    'Podział funkcjonalny do uzgodnienia z projektantem WE. Nie zmieniono połączeń, selektywności ani adresacji. Nie zamawiać wg tego arkusza.']),
    (287,'08   /   Warunki przyjęcia wariantu',[
    'Dwa pola po 13 rzędów 24M. Skok 125 mm jest założeniem. Dla automatyki zweryfikować wtyki, promienie gięcia, kanały kablowe i odstępy. Dopuścić zmienny rozstaw rzędów.',
    'Wolne 575 mm wysokości brutto na cokół, listwy, GSU, prowadzenie przewodów i osprzęt poza DIN. Potwierdzić miejsce na zasilanie buforowe i separację obwodów.',
    'RACK   /   Wymagane płytkie urządzenia, obsługa od frontu i weryfikacja dojścia do światłowodu. Kontrola pionów i tras wodnych przed montażem.'])]:
    title(x,150,t,230)
    for i,note in enumerate(notes):
        r.pakapit(note,x,135-i*38,225,3.05,inter=1.68)
r.pakapit('PG1   /   4000 lm, 4000 K. Kierunek N–S. Sprawdzić oświetlenie pionowe na frontach szaf. SOL przesunięty o 380 na zachód. Woda ma 700 na obsługę. Zakaz wiercenia w posadzce.',546,61,99,2.8,inter=1.6)
path=TMP/(r.nr+'.dxf')
r.d.saveas(path)
issues,n,dimensions=sprawdz(path)
print(n,dimensions,issues)
if issues:
    raise SystemExit(1)
