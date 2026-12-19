"""Bramka 1 • W3. DXF do druku przez CADCraft, A2, 1:20, fit=false."""
import sys
from types import SimpleNamespace
from pathlib import Path
from shapely import affinity
from shapely.geometry import box, Point, Polygon

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bagnowka.cad import Rys
from kontrola_rysunkow import sprawdz
from pralnia_w3 import Pralnia, ROOT, DATA, read

OUT = ROOT / 'Srodowisko/_build/W3'
P = Pralnia()
G, F, M = P.shapes, P.f, P.measures()
W, E, S, N = P.w, P.e, P.s, P.n
H = P.height
AG, Z, D = F['agd'], F['zsyp'], F['deska']
WOOD, LINEN, LIGHT = (238,218,188), (242,239,231), (233,240,244)
SEA, JADE, BRICK = (200,229,224), (41,93,90), (169,83,46)
INK, METAL = (55,67,72), (211,220,224)
A, B, C = 116, 301, 486


def sheet(i, title, caption):
    pr = read(DATA/'projekt.yaml')
    pr['projekt'].update(rewizja='W3', data='2026-12-19')
    return Rys('A2', 'F-1.03-0'+str(i), 'Pralnia   /   '+title, caption, 'Wnętrza   /   funkcja',
               '1:20', SimpleNamespace(pr=pr), stadium='Bramka 1 — do uzgodnienia, nie do realizacji')


def label(r,x,y,s,size=2,angle=0,layer='X-OPISY',bold=False):
    r.tekst(s,(x,y),size,20,'MC',layer,rot=angle,gr=bold)


def panel(r,x,y,title,w=168):
    r.pt(title,x,y,3.4,gr=True).rgb = JADE
    r.p.add_line((x,y-4),(x+w,y-4),dxfattribs={'layer':'X-RAMKA','lineweight':35}).rgb = JADE


def fill(r,g,rgb=LINEN,layer='W-ZABUDOWA',lw=25):
    r.wypelnij(g,rgb)
    r.wielokat(g,layer,lineweight=lw)


def line(r,x,y,u,v,layer='W-ZABUDOWA',lw=18):
    r.linia((x,y),(u,v),layer,lineweight=lw)


def circle(r,x,y,radius,layer='W-MEBLE',lw=18):
    r.m.add_circle((x,y),radius,dxfattribs={'layer':layer,'lineweight':lw})


def measure(r,values,base,ref,vertical=False):
    r.wymiary(values,base,20,'y' if vertical else 'x',ref,'mm')


def person(r,x,y,side):
    fill(r,Point(x,y).buffer(P.limits['osoba']/2),SEA,'K-STREFA',13)
    # Obrys ramion i kierunek patrzenia
    fill(r,Point(x,y).buffer(96),JADE,'W-MEBLE',13)
    line(r,x,y-195,x,y-100)
    line(r,x,y+100,x,y+195)
    fill(r,Polygon([(x+side*115,y-47),(x+side*190,y),(x+side*115,y+47)]),JADE,'W-MEBLE',13)


def plan(r,i,xc,title):
    dx = i*5000
    panel(r,xc-83,376,title)
    r.rzutnia(xc-89,115,178,252,(12660+dx,-6600),20)
    shift = lambda g: affinity.translate(g,dx)
    def write(x,y,s,h=2,rot=0,layer='X-OPISY'):
        label(r,x+dx,y,s,h,rot,layer,True)
    for k in ('SZ14','SZ15','SW09','SW10','SW11'):
        for rect in P.walls[k]['rdzen']:
            g = shift(box(*rect).intersection(box(11540,-8559,13900,-4660)))
            if not g.area:
                continue
            fill(r,g,(224,224,220),'A-SCIANA-PRZEKROJ',40)
            r.kreskuj(g,'SILIKAT',20)
    r.wielokat(shift(box(W,S,E,N)),'A-SCIANA-WYKONCZ')
    x0,y0,x1,y1=P.window['rect']
    fill(r,shift(box(x0,y0,x1,y1)),LIGHT,'A-STOLARKA')
    for y in [y0+90,y0+140]:
        line(r,x0+dx,y,x1+dx,y,'A-STOLARKA')
    write((x0+x1)/2,y0+45,'O3   /   FIX',1.8)
    door = P.door['skrzydlo']
    hx,hy=door['zawias']
    rad=door['szer']
    fill(r,shift(box(hx-44,hy,hx,hy+rad)),LINEN,'A-STOLARKA')
    r.m.add_arc((hx+dx,hy),rad,90,180,dxfattribs={'layer':'A-OTWIERANIE'})
    write(13060,-8460,'D-1.03   /   80',1.9)
    for key,color in [('R-TECH',METAL),('R00',METAL),('R07',WOOD),('R02',WOOD),('R01',LINEN),('R06',JADE)]:
        fill(r,shift(G[key]),color)
    a=G['R01'].bounds[2]
    bx,by,ex,ey=G['R02'].bounds
    write(11815,-7829,'CO02   /   RPral',1.9,90)
    write(12100,-5025,'KS1',1.8)
    circle(r,11900+dx,-5000,55,'S-KAN')
    for name,g,h,pivot,tip in P.machines:
        x,y=g.centroid.coords[0]
        fill(r,shift(g),LIGHT,'W-MEBLE')
        fill(r,shift(box(g.bounds[2],y-205,a,y+205)),METAL,'W-MEBLE',15)
        if i!=2:
            write(x,y,name.upper(),2.1)
        if i==0:
            start = 0 if pivot < y else 270
            r.m.add_arc((a,pivot),tip-a,start,start+90,dxfattribs={'layer':'A-OTWIERANIE'})
            fill(r,box(a,pivot-19,tip,pivot+19),JADE,'W-MEBLE')
    x,y=Z['os']
    u,v=Z['odbiornik']
    r.wielokat(shift(box(x-u/2,y-v/2,x+u/2,y+v/2)),'W-FRONTY')
    circle(r,x+dx,y,Z['fi']/2,'K-STREFA')
    write(x,y,'WK-01',1.8)
    if i!=2:
        write(12000,-7180,'BLAT  +900')
        write(12520,-5025,'PR1',1.8)
    if i==0:
        person(r,12760,-5775,-1)
        drawer=box(ex,by+10,ex+F['blat']['wysuw'],(by+ey)/2-10)
        r.wielokat(drawer,'W-FRONTY')
        write(drawer.centroid.x,drawer.centroid.y,'450')
        write(13160,-6870,'880',2.4)
        write(13200,-5240,f"{M['otwarte']:.0f}",2.5)
        measure(r,[W,a,G['R06'].bounds[0],E],-4420,-4660)
        measure(r,[W,E],-4210,-4660)
        measure(r,[S,by,ey,G['R01'].bounds[3],N],11360,11540,True)
        measure(r,[S,N],11160,11540,True)
        measure(r,[W,*P.door['rect'][::2],E],-8760,-8559)
    elif i==1:
        x0,y0,x1,y1=P.ironing.bounds
        mid=(x0+x1)/2
        top=Polygon([(x0,y0),(x1,y0),(x1,y1-210),(mid+110,y1-44),(mid,y1),(mid-110,y1-44),(x0,y1-210)])
        fill(r,shift(top),SEA,'W-MEBLE')
        write(mid,(y0+y1)/2,'1240 × 400',2.2,90)
        person(r,12800+dx,-5600,1)
        write(12790,-6070,f"{M['prasowanie']:.0f}",2.5)
        write(12980,-6930,f"{M['blat']:.0f}",2.5)
        measure(r,[W+dx,a+dx,x0+dx,x1+dx],-4420,-4660)
        measure(r,[S,y0,y1,N],dx+14080,13900+dx,True)
        measure(r,[W+dx,ex+dx,E+dx],-8780,-8559)
    else:
        overlay(r,dx)
        measure(r,[W+dx,x+dx,P.window['rect'][0]+dx,P.window['rect'][2]+dx,E+dx],-4420,-4660)
        measure(r,[S,*[P.points[k][3] for k in ['GN5','GN3','GN4']],N],11360+dx,11540+dx,True)
        measure(r,[S,P.points['GN54'][3],P.points['GN6'][3],N],14070+dx,13900+dx,True)


def overlay(r,dx):
    for ids,layer in [('Pr1a Pr1b','O-OPRAWA'),('GN3 GN4 GN5 GN6 GN54','E-GNIAZDO'),
                      ('CZ1 TP07','T-AUTOMATYKA'),('KT02 ZA01','T-SSWIN'),('KL-1.03','E-STEROWANIE')]:
        for k in ids.split():
            x,y=P.points[k][2:4]
            x+=dx
            if k=='GN5':
                circle(r,x,y,48,layer,25)
                label(r,x+155,y+87,k,1.8,layer=layer)
                continue
            if k=='KT02':
                circle(r,x,y+58,30,layer)
                label(r,x+235,y+58,'KT02',1.8,layer=layer)
                continue
            circle(r,x,y,48,layer,25)
            if k.startswith('Pr'):
                for j in [-1,1]:
                    line(r,x-34,y+j*34,x+34,y-j*34,layer)
            if k=='KL-1.03':
                label(r,x,y+140,'KL  /  TS03  /  TH01',1.8,layer=layer)
            else:
                sx = -1 if k in ['GN6','GN54'] else 1
                label(r,x+sx*168,y,k,1.8,layer=layer)
    x,y=P.points['Pr-LED'][2:4]
    line(r,x+dx,-6350,x+dx,-5190,'O-LED',40)
    label(r,x+dx+95,-5710,'Pr-LED',1.8,90,'O-LED')
    for k,p in [('W-1.03',P.vent),('PR1',P.water['PR1']),('WP1',P.water['WP1'])]:
        x,y=p['xy']
        layer='S-WENTYLACJA' if k=='W-1.03' else 'S-WODKAN'
        circle(r,x+dx,y,65,layer,30)
        label(r,x+dx+(195 if k=='PR1' else -210),y,k,1.8,layer=layer)


def plans():
    r=sheet(1,'Rozkład i ergonomia','1.03    /    1970 × 3389 mm w tynku    /    wys. 2800    /    wymiary w mm    /    trzy stany tej samej pralni')
    for i,(xc,t) in enumerate([(A,'01    Pranie i przeładunek'),(B,'02    Prasowanie przy oknie'),(C,'03    Punkty instalacyjne')]):
        plan(r,i,xc,t)
    r.polnoc(563,391,6)
    r.podzialka(32,24,20,2)
    r.tabela(32,116,[('Czynność',62),('Wolne [mm]',30),('Sposób użycia',82)],[
        ('Wejście z koszem',f"{M['blat']:.0f}",'Odłożyć kosz na blacie +900.'),
        ('Sortowanie',f"{M['kosz']:.0f}",'Jeden wysuw 450, osoba Ø600.'),
        ('Przed bębnami',f"{M['agd']:.0f}",'Deska złożona, oba bębny zamknięte.'),
        ('Przeładunek',f"{M['otwarte']:.0f}",'Oba otwarte do 90°, zawiasy na zewnątrz.'),
        ('Prasowanie',f"{M['prasowanie']:.0f}",'Zamknąć bębny, opuścić deskę.'),
        ('Podejście do R-TECH',f"{M['serwis']:.0f}",'Drzwi pokoju zamknięte, panele zdjęte.')],2.25,2,'ERGONOMIA    /    założenia projektowe dla jednej osoby')
    panel(r,218,112,'Kolejność pracy')
    r.pakapit('Kosz z holu lub wsad z WK-01 trafia na wolny blat. Wkłady wyjmuje się pojedynczo. Zamknąć wysuw przed przejściem do pralki. Mokre rzeczy przełożyć wprost do suszarki lub rozwiesić nad lewą częścią blatu.',218,101,166,2.45,inter=1.8)
    r.pakapit('Przed prasowaniem wyjąć całą partię i zamknąć oba bębny. Przewód prowadzić po stronie GN6. Po ostygnięciu żelazka schować je w szufladzie pod suszarką. Blat pozostaje wolny na złożone rzeczy.',218,72,166,2.45,inter=1.8)
    tight=P.ironing.bounds[0]-max(m[-1] for m in P.machines)
    r.pt(f'Przy otwartej suszarce i opuszczonej desce zostaje tylko {tight:.0f} mm.',218,39,2.3,gr=True).rgb=BRICK
    r.pt('Tych dwóch trybów nie łączyć. Zieleń oznacza pole pracy osoby.',218,31,2.3)
    r.pt('Pomiary dotyczą wnętrza. Nominalne drzwi 80 cm są węższe od przejścia.',218,23,2.1)
    r.tabela(403,116,[('Warstwy CAD',68),('Punkty do uzgodnienia',102)],[
        ('O-OPRAWA  /  O-LED','Pr1a, Pr1b, Pr-LED pod szafkami'),
        ('E-GNIAZDO  /  E-STEROWANIE','GN3–6, GN54, KL-1.03 z TS03 i TH01'),
        ('T-AUTOMATYKA  /  T-SSWIN','CZ1, TP07, ZA01, KT02 w ramie FIX do weryfikacji'),
        ('S-WENTYLACJA  /  S-WODKAN','W-1.03, PR1, WP1. Trasy po uzgodnieniu branż.')],2.05,1.9,'KOORDYNACJA    /    aktualne osie W3')
    r.pt('PW K K-2, W01, PB O3 i D2. Sprawdzić SW09 i otwór WK-01 przed realizacją.',32,39,2.05)
    return r


def elevations():
    r=sheet(2,'Rozwinięcia ścian','1.03    /    poziom ±0,00 = gotowa posadzka    /    wymiary w mm    /    przed zamówieniem sprawdzić wnęki, okucia i karty urządzeń')
    L=N-S
    dz=F['blat']['gr']
    start=G['R02'].bounds[1]-S
    end=G['R01'].bounds[1]-S
    last=G['R01'].bounds[3]-S
    top=P.rows['R02'][6]
    for xc,width,x,length,t in [(138,222,0,L,'A    Zachód   /   od wejścia do okna'),
                              (357,210,6000,L,'B    Wschód   /   od okna do wejścia'),
                              (523,118,12000,E-W,'C    Północ   /   okno')]:
        panel(r,xc-width/2+5,376,t,width-10)
        r.rzutnia(xc-width/2,153,width,211,(x+length/2,1410),20)
        r.wielokat(box(x,0,x+length,H),'A-SCIANA-WYKONCZ')
        line(r,x-80,0,x+length+80,0,'A-SCIANA-PRZEKROJ',50)
        label(r,x+length/2,-80,'±0,00',1.9)
    # A • dwie wyjmowane osłony szafy technicznej, fronty, wkłady, otwarte wnęki.
    fill(r,box(0,0,start,H),METAL)
    for k in ['RPral','CO02']:
        _,y0,z0,_,y1,z1=P.b['instalacje']['urzadzenia'][k]['box']
        fill(r,box(y0-S,z0,y1-S,z1),LIGHT)
        mid=(y1+y0)/2-S
        label(r,mid,(z0+z1)/2,k,2.7,bold=True)
        for z in [z0+60,z1-60]:
            for x in [y0-S+60,y1-S-60]:
                circle(r,x,z,12)
    fill(r,box(0,900,start,960),INK)
    for z in [2500,2530,2560,2590]:
        line(r,120,z,start-120,z)
    fill(r,box(start,0,end,top-dz),LINEN)
    fill(r,box(start,top-dz,end,top),WOOD)
    for i,group in enumerate(F['blat']['kosze']):
        for j,k in enumerate(group):
            x=start+(end-start)*(j+.5)/2
            y=100+(top-dz-100)*(1.5-i)/2
            fill(r,box(x-233,y-187,x+233,y+187),LINEN,'W-MEBLE',15)
            line(r,x-72,y+142,x+72,y+142,'W-MEBLE',35)
            label(r,x,y,k,1.9)
    x=Z['os'][1]-S
    w=Z['odbiornik'][0]/2
    fill(r,box(x-Z['fi']/2,Z['gora'],x+Z['fi']/2,H),LINEN)
    label(r,x,2340,'WK-01',2.2,90)
    fill(r,box(x-w,Z['spod'],x+w,Z['gora']),SEA)
    line(r,x-w+40,Z['spod']+64,x+w-40,Z['spod']+64)
    label(r,x,1670,'Odbiór',2.1,bold=True)
    s=F['suszenie']
    a,b=[y-S for y in s['y']]
    fill(r,box(a,s['z']-25,b,s['z']+25),METAL)
    for j in range(s['prety']):
        circle(r,a+20+j*(b-a-40)/(s['prety']-1),s['z'],9)
    label(r,(a+b)/2,s['z']+100,'Suszenie',1.8)
    for k in ['GN3','GN4','GN5']:
        _,y,z=P.points[k][2:5]
        if k=='GN5':
            circle(r,y-S,z,38,'E-GNIAZDO')
            label(r,y-S+130,z,k,1.8,layer='E-GNIAZDO')
    label(r,(start+end)/2,990,'950 × 640',1.8,bold=True)
    # Obwiednie z kart AGD. Panele i bębny poglądowo.
    pl=AG['podest']
    fill(r,box(end,0,last,pl),WOOD)
    for name,g,h,pivot,tip in P.machines:
        x=g.centroid.y-S
        w=g.bounds[3]-g.bounds[1]
        fill(r,box(x-w/2,pl,x+w/2,pl+h),(250,250,247))
        fill(r,box(x-w/2,pl+h-150,x+w/2,pl+h-50),INK)
        circle(r,x-18,pl+h-100,32,'W-MEBLE',15)
        fill(r,box(x-w/2+10,100,x+w/2-10,pl-46),LINEN,'W-MEBLE',18)
        line(r,x-80,363,x+80,363,'W-MEBLE',35)
        label(r,x,230,'Chemia' if name=='pralka' else 'Żelazko',2)
        fill(r,Point(x,pl+365).buffer(222),INK)
        fill(r,Point(x,pl+365).buffer(180),METAL)
        label(r,x,pl+365,name.capitalize(),1.94,bold=True)
        fill(r,box(pivot-S-14,pl+314,pivot-S+14,pl+416),JADE)
    fill(r,box(end,AG['polka']-30,last,AG['polka']),WOOD)
    label(r,(end+last)/2,1590,'Odkładanie  +1370',2.1)
    for j in range(4):
        x=end+j*(last-end)/4
        fill(r,box(x+2,AG['szafki'],x+(last-end)/4-2,H-15),LINEN)
        line(r,x+40,2010,x+110,2010)
    line(r,end+25,AG['szafki']-15,last-25,AG['szafki']-15,'O-LED',45)
    fill(r,box(last,0,L,H),METAL)
    label(r,(last+L)/2,1710,'KS1  /  R07',1.9,90)
    measure(r,[0,start,end,last,L],2990,H)
    measure(r,[0,L],3170,H)
    measure(r,[0,top,Z['spod'],Z['gora'],H],-180,0,True)
    measure(r,[0,pl,AG['polka'],AG['szafki'],H],L+200,L,True)
    # B • deska podnoszona, okucia w obwiedni 80 mm, bez przedścianki.
    x0=6000+N-G['R06'].bounds[3]
    x1=6000+N-G['R06'].bounds[1]
    z=D['gora']
    fill(r,Polygon([(x0,z+200),(x0+60,z+80),(x0+210,z),(x1,z),(x1,z+400),(x0+210,z+400),(x0+60,z+320)]),SEA)
    line(r,x0+215,z,x1,z,'W-MEBLE',40)
    label(r,(x0+x1)/2+45,z+200,'Deska złożona',2.4,bold=True)
    label(r,(x0+x1)/2,z-120,'Oś  +900',2)
    for k in ['GN6','GN54']:
        _,y,zg=P.points[k][2:5]
        xx=6000+N-y
        circle(r,xx,zg,42,'E-GNIAZDO')
        label(r,xx+225,zg,k+'  +'+str(zg),1.9,layer='E-GNIAZDO')
    dd=P.door['skrzydlo']
    r.wielokat(box(6000+N-dd['zawias'][1]-dd['szer'],0,6000+L,2050),'A-OTWIERANIE')
    label(r,6000+L-340,1450,'D-1.03',2.2,90)
    label(r,6000+L-235,1450,'otwarte 90°',1.9,90)
    measure(r,[6000,x0,x1,6000+L],2990,H)
    measure(r,[0,z,z+D['szerokosc'],H],5800,6000,True)
    measure(r,[6000,6000+N-P.points['GN6'][3],6000+N-P.points['GN54'][3],6000+L],-260,0)
    # C • widok rzeczywisty z zachodnim bokiem zabudowy
    ox=12000-W
    window=P.window['rect']
    gx,gx1=ox+window[0],ox+window[2]
    fill(r,box(gx,0,gx1,P.window['z'][1]),LIGHT,'A-STOLARKA')
    r.wielokat(box(gx+55,55,gx1-55,P.window['z'][1]-55),'A-STOLARKA')
    label(r,(gx+gx1)/2,1500,'O3   /   FIX',2.3,bold=True)
    label(r,(gx+gx1)/2,1400,'800 × 2300',1.9)
    left,right=G['R07'].bounds[0]+ox,G['R07'].bounds[2]+ox
    fill(r,box(12000,0,left,H),LINEN)
    label(r,(12000+left)/2,930,'Bok AGD')
    fill(r,box(left,0,right,1350),METAL)
    label(r,(left+right)/2,1090,'PR1',1.9)
    for z1 in [1350,1650,1950,2280]:
        fill(r,box(left,z1,right,z1+20),WOOD)
    fill(r,box(ox+G['R06'].bounds[0],z,ox+E,z+D['szerokosc']),JADE)
    r.wielokat(box(P.ironing.bounds[0]+ox,z-32,P.ironing.bounds[2]+ox,z),'W-FRONTY')
    r.m.add_arc((P.ironing.bounds[2]+ox,z),D['szerokosc'],90,180,dxfattribs={'layer':'A-OTWIERANIE'})
    measure(r,[12000,left,gx,gx1,12000+E-W],2990,H)
    measure(r,[0,1350,2300,H],11860,12000,True)
    panel(r,32,144,'Zabudowa zachodnia',212)
    r.tabela(32,134,[('Moduł',31),('Szer. × gł.',34),('Funkcja i dostęp',150)],[
        ('R-TECH','950 × 280','CO02 od +200 do +900. Przegroda 60. RPral od +980 do +2380. Zdejmowane panele, oddzielna wentylacja do sprawdzenia.'),
        ('R02','950 × 640','Blat +900. Cztery niezależne wysuwy 450. Wkład 380 × 420 × 290, założono ok. 40 l użytkowo. Po dwa w każdym rzędzie.'),
        ('WK-01','450 × 450','Odbiornik z klapą tekstylną od przodu. Spód +1450, prześwit nad blatem 550. Nie podnosić pełnego pojemnika.'),
        ('R01','1270 × 730','Stałe podesty +450, szuflady wypinane. Półka +1370. Zabudowa górna gł. 360 od +1950, wyłącznie zapas.'),
        ('R00 / R07','730 + 230','Pas gł. 219. Rewizja od strony okna, klamerki i szczotki powyżej +1350. Zachować 25 do krawędzi otworu.')],2.25,2.4)
    r.pt('Fronty matowe w kolorze lnu, blat i półki w odcieniu dębu. Gres P1.',32,35,2.35)
    r.pt('Źródła wymiarów AGD    /    Bosch WGB2440EPL oraz WQB245ASPL, modele referencyjne.',32,23,2.15)
    panel(r,260,144,'Pranie, suszenie i odkładanie',132)
    r.pakapit('Kosz odbiorczy opróżniać przez przód do wyjmowanego wkładu. Uzgodnić blokowanie wrzutni na piętrze na czas odbioru i dostęp do zatoru. Oś WK-01 bez zmian.',260,133,130,2.4,inter=1.8)
    r.pakapit('Na drobiazgi przewidziano pięć wysuwanych prętów po 480 mm na +1750. GN5 po stronie pralki, poza prętami. Przed składaniem schować pręty.',260,98,130,2.4,inter=1.8)
    r.pakapit('Pod pralką zamykana szuflada na środki piorące. Pod suszarką schowek na żelazko i akcesoria. GN3 i GN4 na +320 dostępne po wypięciu szuflad.',260,65,130,2.4,inter=1.8)
    r.pt('Rezerwa za urządzeniami 70 mm. Zweryfikować węże i przewody.',260,24,2.05)
    panel(r,408,144,'Deska, armatura i montaż',164)
    r.pakapit('Deska 1240 × 400 podnoszona na długiej krawędzi. Oś 60 od SW11, obwiednia po złożeniu 80. Uzgodnić blokadę, mocowanie bez bruzd i wygodną wysokość na próbie 1:1.',408,133,163,2.4,inter=1.8)
    r.pakapit('PR1 na +1100 za panelem R07. Potwierdzić dostęp do syfonu, zaworu i KS1 oraz dopuszczalny odpływ względem +450. Wymagane potwierdzenie podestów i zabezpieczenia AGD przez producenta i konstruktora.',408,100,163,2.4,inter=1.8)
    return r


def build():
    if P.errors():
        raise ValueError(P.errors())
    OUT.mkdir(exist_ok=True,parents=True)
    for r in (plans(),elevations()):
        path=OUT/(r.nr+'.dxf')
        r.d.saveas(path)
        errors, texts, dims=sprawdz(path)
        print(path, texts, dims, errors)
        if errors:
            raise ValueError(errors)


if __name__=='__main__':
    build()
