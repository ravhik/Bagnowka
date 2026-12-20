"""G2 • Rzut i trzy rozwinięcia. CADCraft MCP, ISO A1 poziomo, layout 1:1, fit=false."""
from types import SimpleNamespace
import json
import sys

import yaml
from shapely.geometry import box, Point, Polygon

from garaz_g2 import TMP, ROOT, DATA, G, BIKES, rect, check, axle, bicycle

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
pr['projekt'].update(rewizja='G2',data='2026-12-20')
r=Rys('A1','F-1.15','Garaż  /  Dwa stanowiska i warsztat',
      'Funkcja, przejścia i wyposażenie   •   wymiary w mm od lic wykończonych   •   PW K, PB, PT02 i rev2',
      'Wnętrza   /   garaż','1:25',SimpleNamespace(pr=pr),'G2 — do uzgodnienia, nie do realizacji')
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
    if k.startswith('Gr') and k!='Gr3':
        r.wielokat(box(x-600,y-36,x+600,y+36),layer)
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
            if k in ('RG-E','RG-A'):
                fill(box(cx-50,y+d+20,cx-22,y+d+42),ink)
                for j in [0,1]:
                    fill(box(x+j*w/2+20,y+d,x+(j+1)*w/2-20,y+d+20),steel)
            t={'W10-INV':'PV','O11-POL':'O11','WARSZTAT':'Blat','ZG2-M':'ZG2'}.get(k,k)
            txt(cx,cy,t,2.1,90 if d>w else 0)
    for x,y in [(3310,-3990),(4140,-5715),(6060,-3410)]:
        fill(Point(x,y).buffer(300),mint,'K-STREFA')
        fill(Point(x,y).buffer(97),ink)
    r.lam([(6590,-1960),(6060,-1210),(6060,-560),(5670,110)],'K-STREFA',lineweight=40).rgb=ink
    r.lam([(5660,-35),(5670,110),(5800,42)],W,lineweight=50).rgb=ink
    txt(2990,-373,'DG1   /   brama segmentowa 5500 × 2300',2.6)
    txt(7240,-5460,'Do domu',2.1)
    txt(1480,-6450,'1.14',2.3)
    txt(382,-3490,'O2',2.2)
    for k in ['Gr1a','Gr1b','Gr2a','Gr2b','Gr3']:
        point(k,'O-OPRAWA',0,133)
    for k in ['W8','W9','W10','W11','GN33','GN34','W12']:
        point(k,'E-GNIAZDO' if k.startswith('GN') else 'E-SILA',-241 if k=='W9' else (0 if k=='GN34' else 245),137 if k=='GN34' else 0)
    for k in ['PIR05','DET01','KT13','BR01','BR02']:
        point(k,'T-SSWIN',-225 if k=='PIR05' else 50,148)
    point('TS17','T-AUTOMATYKA',-204,83)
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
    dim([rect(M['RG-E']).bounds[3]+42,a[1],a[3],-135],1260,990,True)
    dim([rect(M['WARSZTAT']).bounds[3],b[1],b[3],-135],3890,3790,True)

def wall(index,origin,name):
    x0=origin
    y0=406-index*167
    length=[5925,6525,7470][index]
    title(438,y0+142,name,378)
    r.rzutnia(430,y0-13,392,153,(origin+length/2,1350),25)
    def b(x,y,w,h,m=grey):
        fill(box(x+x0,y,x+x0+w,y+h),m)
    b(0,0,length,2800,(251,251,249))
    b(0,0,length,1150,mint)
    b(0,0,length,120,steel)
    r.rzedne(x0-450,[(0,'±0,00'),(1150,'+1,15'),(2800,'+2,80')],25)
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
        b(810,640,550,210)
        for radius in (182,200):
            r.m.add_circle((origin+2200,823),radius,dxfattribs={'layer':W})
        txt(origin+1085,1035,'ZG2')
        b(4612,1150,528,594,steel)
        txt(origin+4876,1450,'PV / W10',2.15)
        b(5440,0,585,1411)
        for z in range(200,1401,200):
            line(origin+5440,z,origin+6025,z)
        txt(origin+5732,685,'BESS',2.5)
        chain=[0]
        for k in ['W8','W12','GN33']:
            x=P[k][3]+6660
            chain.append(x)
            b(x-73,P[k][4],146,251 if k=='W8' else 82)
            txt(origin+x,523,k,2.2)
        dim([origin+i for i in chain+[4612,5140,5440,6025,6525]],-235,0)
        dim([0,1200,1500,2300,2800],origin+length+310,origin+length,True)
    if index==2:
        for k,z,t in [('RG-E',350,'RG-E'),('RG-A',500,'RG-A')]:
            _,_,x,y,w,d,h=M[k][:7]
            b(7605-x-w,z,w,h-z,steel)
            txt(origin+7605-x-w/2,(h+z)/2,t,2.3)
            if k.startswith('RG'):
                mid=origin+7605-x-w/2
                line(mid,z+35,mid,h-35)
                b(mid-origin-55,z+180,22,125,grey)
        b(2975,860,1000,40,wood)
        b(2980,0,35,860,steel)
        b(3585,0,35,860,steel)
        b(2980,60,604,30,wood)
        b(2980,445,604,30,wood)
        b(3620,40,320,815,steel)
        for z in [245,420,605,747]:
            line(origin+3620,z,origin+3940,z)
        b(2990,1170,970,665,steel)
        for z in G['polki']:
            b(2975,z,1000,32,wood)
        txt(origin+3475,1500,'Narzędzia',2.3)
        b(3174,1054,192,92)
        txt(origin+3480,1100,'GN34',1.8)
        b(2005,910,920,1100)
        b(2090,990,750,935,steel)
        b(2005,864,920,36,wood)
        txt(origin+2465,1440,'O11',2.6)
        b(5915,0,920,2080)
        txt(origin+6375,1130,'1.14',2.6)
        dim([origin+i for i in [0,2005,2975,3975,4775,4825,5825,5915,6835,7470]],-244,0)
        dim([0,900,1859,2159,2800],origin+length+304,origin+length,True)

def report():
    title(30,166,'05   /   Kontrola przejść',184)
    rows=[(label,int(V[k]),int(EV[k])) for k,label in [
        ('srodek','Pomiędzy lusterkami'),('wschod','Od prawego lusterka do rowerów'),
        ('regaly','Do frontu RG-E'),('zakupy','Do półki pod O11'),
        ('brama','Mniejszy luz w otworze DG1'),('bess','Od obrysu A do BESS'),
        ('blat','Od tyłu auta do blatu')]]
    r.tabela(30,155,[('Odległość w mm',100),('Dzisiaj',40),('Dwa EV',44)],rows,2.45,2.25)
    r.pakapit('EV referencyjny ma 4500 × 2000 mm z lusterkami. Przód obu aut na Y = −750. Osie X = 1810 i 4720. Sprawdzić drzwi i porty wybranych modeli.',30,87,182,2.55,inter=1.65)
    r.pakapit('Zakładana osoba Ø600. Drzwi kierowców otwierane pojedynczo na 750. Rowery na obu kołach. Przy mijaniu kierownic luz ok. 12 mm. Przed akceptacją wykonać próbę 1 do 1 z własnymi rowerami.',30,56,182,2.55,inter=1.65)
    title(227,166,'06   /   Obsługa i etapy',189)
    for y,t in [(152,'R01–R04   /   Podpórki własne. Osie tylnych kół X = 6620 co 770 wzdłuż ściany. Wycofać ukośnie, przestawić w bok i wyprowadzić tyłem. Kosiarka luzem przy DG1, pałąk złożony.'),
                (121,'Warsztat   /   Wnęka przy O11. Blat 1000 × 490, h 900. Dwie półki nad tablicą i GN34 przy blacie. Odstęp od RG-A i od O11 po 50. Szafy natynkowe pozostają w garażu.'),
                (91,'W8   /   Zachód, jedno urządzenie 11 kW z DLB. W9 na wschodzie to wyłącznie puszka, rura Ø50 z pilotem i Cat.6 w Ø25. Dobór osprzętu i trasy wymagają uzgodnienia WE.'),
                (60,'BESS i PV   /   Propozycja na ścianie zachodniej. Ochrona od uderzeń, mocowanie, odstępy i przewody do falownika do sprawdzenia wg DTR. Do pełnego serwisu zwolnić stanowisko A.'),
                (31,'Nakładka punktów wg modelu PT02. Wymiary wyposażenia referencyjne. Dokument do akceptacji układu.')]:
        r.pakapit(t,227,y,186,2.48,inter=1.7)
    r.pakapit('P4   /   Gres techniczny R11 600 × 600, fuga 3. Cokół 120. Lamperia szarozielona do +1150. Tynk powyżej, grafit i dąb przy stole. Bez sufitu podwieszanego.',440,57,191,2.6,inter=1.8)
    r.pakapit('W8 i W9 mają wysokość wyprowadzenia +1200. Lokalizacje warsztatu i przesunięcia GN33, GN34, W12 oraz W9 i W10 czekają na zatwierdzenie.',440,32,191,2.5,inter=1.7)

building=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))
assert building['otwory']['DG1']['rect']==[480,-120,5980,120]
plan()
for i,t in enumerate(['02   /   Wschód   •   kosiarka i cztery rowery','03   /   Zachód   •   zlew i ładowanie','04   /   Południe   •   warsztat, O11 i rozdzielnice']):
    wall(i,14000+i*12000,t)
report()
path=TMP/(r.nr+'.dxf')
r.d.saveas(path)
issues,n,dimensions=sprawdz(path)
print(n,dimensions,issues)
if issues:
    raise SystemExit(1)
