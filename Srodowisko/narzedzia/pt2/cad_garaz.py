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
pr['projekt'].update(rewizja='G7',data='2026-12-26')
r=Rys('A1','F-1.15','Garaż  /  Wariant G7 — dwa auta, otwarta zabudowa płd., PV/BESS, zlew SW i kranik',
      'Funkcja, przejścia i wyposażenie   •   wymiary w mm od lic wykończonych   •   PW K, PB, PT02 i G7',
      'Wnętrza   /   garaż','1:25',SimpleNamespace(pr=pr),'G7 — projekt zatwierdzony przez inwestora 26.12.2026')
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
    for k in ['W8','W9','W10','W11','GN33','GN33b','GN34','W12']:
        if k not in P: continue
        point(k,'E-GNIAZDO' if k.startswith('GN') else 'E-SILA',-241 if k=='W9' else (0 if k=='GN34' else 245),-158 if k=='GN34' else 0)
    if 'kranik_brama' in G:
        kx,ky=G['kranik_brama']['xy']
        r.m.add_circle((kx+45,ky),38,dxfattribs={'layer':'S-WOD-ZW'}).rgb=blue
        txt(kx+245,ky,'ZG-BR',1.9,layer='S-WOD-ZW')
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
        # Szafka zlewu ZG2-M dosunięta do narożnika SW (800×500×850, y=-6645..-5845 -> x_wall=15..815)
        b(15,0,800,850,steel)
        b(15,850,800,400,grey)
        b(495,850,42,360)
        txt(origin+415,1340,'ZG2 (80×50 w narożniku SW)')
        # Kranik wody surowej ZG-BR przy bramie (y=-980 -> x=5680, h=+600)
        b(5640,560,80,80,mint)
        txt(origin+5680,450,'ZG-BR +600',1.9)
        for radius in (182,200):
            r.m.add_circle((origin+2200,823),radius,dxfattribs={'layer':W})
        chain=[0]
        for k in ['W8','W12','GN33','GN33b']:
            if k not in P: continue
            x=P[k][3]+6660
            chain.append(x)
            b(x-73,P[k][4],146,251 if k=='W8' else 82)
            txt(origin+x,P[k][4]+(180 if k!='W8' else -220),k,2.0)
        dim([origin+i for i in sorted(chain+[15,815,2580,4600,5680,6525])],-235,0)
        dim([0,600,850,1200,1500,2300,2800],origin+length+310,origin+length,True)
    if index==2:
        # G7: Jedna ciągła półka +2040 z pojemnikami, otwarte regały bez drzwiczek, wnęka gosp. 54 cm, PV nad BESS na płycie 80 cm
        # Płyta niepalna 800 mm (x=1860..2660 -> x_wall=4945..5745): BYD na dole, Fronius PIONOWO nad BYD (+299 mm rezerwy)
        b(4945,0,800,2420,grey)
        b(5052,0,585,1461,steel)
        for z in range(233,1380,233):
            line(origin+5052,z,origin+5637,z)
        txt(origin+5345,720,'BYD HVM 13.8',2.1)
        b(5080,1760,529,595,steel)
        txt(origin+5345,2058,'Fronius 12kW',2.0)
        # Wnęka gospodarcza 54 cm (x=2720..3260 -> x_wall=4345..4885): myjka + drabina/szczotka
        b(4420,0,360,820,steel)
        txt(origin+4600,410,'Myjka',1.9)
        b(4390,1050,450,820,grey)
        txt(origin+4615,1460,'Drabina',1.9)
        # Otwarty regał SLUPEK bez drzwiczek (x=5620..6200 -> x_wall=1405..1985, pełna głębokość 490)
        b(1405,0,35,2080,steel)
        b(1950,0,35,2080,steel)
        for z in [135,500,886,1280,1660]:
            b(1440,z,510,30,wood)
        txt(origin+1695,1090,'Regał otwarty',1.9)
        # Otwarty warsztat 140 cm bez drzwiczek (x=3280..4680 -> x_wall=2925..4325)
        b(2925,860,1400,40,wood)
        b(2925,0,35,860,steel)
        b(4290,0,35,860,steel)
        for z in [135,500]:
            b(2960,z,1330,30,wood)
        b(2945,1050,1360,580,steel)
        b(2925,1660,1400,30,wood)
        b(3230,1640,790,20,mint)
        txt(origin+3625,1550,'GrW',1.9)
        txt(origin+3625,1340,'Tablica narzędzi 140 cm',2.1)
        b(3530,1054,192,92)
        txt(origin+3625,990,'GN34 +1100',1.8)
        # Jedna ciągła górna półka na +2040 mm (x=2720..6200 -> x_wall=1405..4885) z zamykanymi pojemnikami
        b(1405,2040,3480,35,wood)
        for px in range(1450,4700,440):
            b(px,2075,380,260,steel)
        txt(origin+3145,2205,'Ciągła górna półka +2040 z zamykanymi pojemnikami',2.0)
        # O11 + ciągły blat 2,34 m + wolny dół na skrzynki i dostęp 1 s do CO01+LS01
        b(1985,910,940,1100)
        b(2070,990,770,935,steel)
        b(1985,860,940,40,wood)
        q=building['instalacje']['urzadzenia']['CO01']['box']
        b(7605-q[3],q[2],q[3]-q[0],q[5]-q[2],steel)
        txt(origin+7605-(q[0]+q[3])/2,560,'CO01 + LS01',2.1)
        txt(origin+7605-(q[0]+q[3])/2,390,'(wolny dół / skrzynki)',1.8)
        txt(origin+2465,1440,'O11',2.5)
        b(5915,0,920,2080)
        txt(origin+6375,1130,'1.14',2.5)
        dim([origin+i for i in [0,1405,1985,2925,4325,4885,4945,5745,5915,6835,7470]],-244,0)
        dim([0,900,1461,1760,2040,2355,2800],origin+length+304,origin+length,True)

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
    title(227,166,'06   /   Obsługa i etapy (G7)',189)
    for y,t in [(152,'R01–R04   /   Podpórki własne. Osie tylnych kół X = 6620 co 770 wzdłuż ściany. Wycofać ukośnie, przestawić w bok i wyprowadzić tyłem. Kosiarka luzem przy DG1, pałąk złożony.'),
                (121,'Zabudowa płd. 3,48 m   /   Otwarte półki bez drzwiczek + jedna ciągła półka +2040 z pojemnikami. Regał 580 × 490, blat 2,34 m (O11 940 + warsztat 1400), wolny dół pod O11 (skrzynki + dostęp CO01+LS01), wnęka gosp. 54 cm (myjka, drabina).'),
                (91,'W8, ZG-BR i gniazda   /   W8 zachód 11 kW z DLB; W9 wschód rezerwa. Zlew ZG2-M 80×50 w narożniku SW. Kranik ZG-BR przy bramie (y=-980, h+600), gniazdo IP54 GN33b (y=-1720, h+1250; ≥74 cm od kranika). GN33/W12 na +1200.'),
                (60,'PV i BESS   /   Połać S: 15–16 pan. (7,2–8,0 kWp) + rez. W 8 pan. (+3,6–4,0 kWp). Fronius GEN24 12.0 Plus pionowo nad BYD HVM 13.8 (zapas +299 mm na 16.6) na płycie niepalnej 80 cm + klejony odbojnik kół. W 1.14 RG 576 M i RACK 22U.'),
                (31,'Nakładka punktów wg modelu PT02. Wymiary wyposażenia referencyjne. Układ G7 zatwierdzony przez inwestora 26.12.2026.')]:
        r.pakapit(t,227,y,186,2.48,inter=1.7)
    r.pakapit('PU-G   /   Szara posadzka poliuretanowa z kwarcem. Ściany białe na pełną wysokość, dąb i grafit w zabudowie. O11 i jego otwarcie sprawdzić z dostawcą stolarki EI30.',440,57,191,2.6,inter=1.8)
    r.pakapit('Gr1a i Gr1b na +2110 poniżej DG1. Gr4 poza płatem. Zlew ZG2-M 80×50 w narożniku SW. Podejścia do koordynacji IS. Zakaz wiercenia w posadzce.',440,32,191,2.5,inter=1.7)

building=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))
assert building['otwory']['DG1']['rect']==[480,-120,5980,120]
plan()
for i,t in enumerate(['02   /   Wschód   •   kosiarka i cztery rowery','03   /   Zachód   •   zlew SW, ładowanie i kranik','04   /   Południe   •   otwarta zabudowa 3,48 m, O11 i PV/BESS']):
    wall(i,14000+i*12000,t)
report()
path=TMP/(r.nr+'.dxf')
r.d.saveas(path)
issues,n,dimensions=sprawdz(path)
print(n,dimensions,issues)
if issues:
    raise SystemExit(1)
# Arkusz F-1.14 generowany jest wyłącznie przez cad_t1.py (T5 / Opcja A).
