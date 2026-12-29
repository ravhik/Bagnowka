"""IS-08 szafa RP1 i rozdzielacz CO03, IS-12 centrala, skrzynki i kanały strychu 2.07, IS-13 kanały nad sufitem poddasza, IS-14 zabudowa kanałów i serwis centrali, IS-15 trasy kabli. Dane: strych_techniczny.yaml."""
from is_pd11 import *
from shapely import MultiPoint
import technika_t2 as T2
T=T2.T
BR=T2.bryly();SV=T2.bryly_serwis()

def rzut2(r,b,sk,off=0):
    """Ściany w wycinku b."""
    for a in B.sciany.values():
        if a['kond']!=1:continue
        for rect in a['rdzen']:
            q=box(*rect).intersection(b)
            if q.area:
                r.wypelnij(translate(q,xoff=off),(150,155,153) if a['klasa'] not in ('nosna','zewn') else (90,98,97))
                r.wielokat(translate(q,xoff=off),A)
def obrys(r,b,war,off=0,kol=None):
    g=translate(T2.rzut(b),xoff=off)
    if kol:r.wypelnij(g,kol)
    r.wielokat(g,war)
    return g
def czlowiek(r,x,z,sk,kier=1,h=1750):
    """Sylwetka z profilu, wysokość h, wzrok w stronę kier."""
    s=h/1750
    r.m.add_circle((x,z+1640*s),105*s,dxfattribs={'layer':N})
    r.lam([(x-60*s,z),(x-70*s,z+850*s),(x-110*s,z+1420*s),(x-40*s,z+1525*s),(x+70*s,z+1430*s),(x+90*s,z+880*s),(x+70*s,z)],N,zam=True)
    r.lam([(x+kier*40*s,z+1400*s),(x+kier*230*s,z+1130*s),(x+kier*480*s,z+1330*s)],N)
def widok(r,k,os_,off,sk,war=W,bez=(),cz=None):
    """Rzut równoległy brył k na płaszczyznę pionową; os_ 0 — od południa (x), 1 — od wschodu (y)."""
    vis=set()
    for c in cz if cz is not None else BR[k]:
        if any(q in c.nazwa for q in bez):continue
        if c.mat=='len' and k in T['skrzynki']:continue
        g=MultiPoint([(q[os_]+off,q[2]) for q in c.V]).convex_hull.simplify(3)
        if g.area<900 or g.bounds in vis:continue
        vis.add(g.bounds);r.wielokat(g,war)
def skos_l(r,off,y0,y1):
    p=[(y+off,min(2500,T2.skos(y))) for y in np.linspace(y0,y1,60)]
    r.lam(p,A)
    return p

def szafa():
    r=rys('IS-08','Szafa RP1 na ścianie strychu i rozdzielacz CO03','1:5 do 1:20')
    x0,y0,z0,x1,y1,z1=T['RP1']['box']
    # 01 rzut
    b=box(5250,-13100,9500,-9450)
    r.pt('01   /   Rzut    •    szafa i rozdzielacz obsługiwane ze strychu    •    1:20',32,547,3.5,gr=True)
    r.rzutnia(26,352,232,190,(7375,-11270),20)
    rzut2(r,b,20)
    r.lam([(5722,-9630),(9500,-9630)],W);r.lam([(5722,-9580),(9500,-9580)],W)
    r.tekst('balustrada H04',(8700,-9520),2,20)
    s=obrys(r,[*T['RP1']['serwis'][:2],0,*T['RP1']['serwis'][2:],0],'K-STREFA',kol=(232,241,222))
    et(r,s,'OBSŁUGA RP1',a=2.2)
    s=obrys(r,[*T['rozdzielacz']['serwis'][:2],0,*T['rozdzielacz']['serwis'][2:],0],'K-STREFA',kol=(232,241,222))
    et(r,s,'OBSŁUGA CO03',a=2.2)
    obrys(r,T['RP1']['box'],Z,kol=(247,221,176))
    r.tekst('RP1',((x0+x1)/2,(y0+y1)/2),2.3,20,gr=True)
    et(r,obrys(r,T['rozdzielacz']['box'],Z,kol=(247,221,176)),'CO03',a=1.8)
    for sx,kat in ((x0,1),(x1,-1)):
        r.linia((sx,y0),(sx,y0-525),'A-STOLARKA')
        r.lam([(sx+kat*525*math.sin(t),y0-525*math.cos(t)) for t in np.linspace(0,math.pi/2,24)],'A-OTWIERANIE')
    r.opis('kable od góry',(x0+300,-10975),20,2,'E-TRASA',maxr=40)
    for n in ('G03','G03b','VAC'):
        g=pole(M[n]).intersection(b);r.wielokat(g,N);et(r,g,n[:3],a=1.9)
    for k in ('KL14','TS11','KN1b','GN65','GN49','GN47','LS03'):
        r.opis(k,tuple(pts[k][2:4]),20,2,'E-STEROWANIE',maxr=26)
    r.wymiary([5250,x0,x1,9125,9275],-9330,20,'x',y1,j='mm')
    r.wymiary([-12565,y0-525,y0,-10947],5130,20,'y',5250,j='mm')
    # 02 przekrój
    off=30000
    r.pt('02   /   Przekrój przez RP1, widok na wschód    •    1:20',268,547,3.5,gr=True)
    r.rzutnia(262,352,212,190,(off-11330,1050),20)
    yy=lambda q:off+q
    r.linia((yy(-13035),0),(yy(-9580),0),A);r.linia((yy(-13035),0),(yy(-13035),803),A)
    skos_l(r,off,-13035,-9580)
    r.wielokat(box(yy(-10932),0,yy(-10812),T2.skos(-10872)),A);r.kreskuj(box(yy(-10932),0,yy(-10812),T2.skos(-10932)),'MUR',20)
    r.wypelnij(box(yy(y0),z0,yy(y1),z1),(247,221,176));r.wielokat(box(yy(y0),z0,yy(y1),z1),Z);r.tekst('RP1',(yy((y0+y1)/2),(z0+z1)/2),2.3,20,gr=True,rot=90)
    r.linia((yy(y0-525),z1),(yy(y0),z1),'A-STOLARKA');r.linia((yy(y0-525),z0),(yy(y0-525),z1),'A-STOLARKA');r.linia((yy(y0-525),z0),(yy(y0),z0),'A-STOLARKA')
    r.lam([(yy(y0),z1),(yy(y0),T2.skos(y0)-8)],W)
    r.lam([(yy(-10960),z1),(yy(-10960),T2.skos(-10960)+18),(yy(-10330),T2.skos(-10330)+18)],'E-TRASA');r.opis('kable w ruszcie pod skosem',(yy(-10600),T2.skos(-10600)+18),20,2,'E-TRASA',maxr=40)
    r.wielokat(box(yy(-13015),0,yy(-12565),735),W);r.tekst('G03',(yy(-12790),340),2.2,20)
    czlowiek(r,yy(-11900),0,20,1,h=1440);r.tekst('na stołku',(yy(-11900),-60),2,20)
    r.wielokat(box(yy(-9630),0,yy(-9580),1100),W)
    r.tekst('HOL 2.01',(yy(-10180),1500),2.4,20,gr=True);r.tekst('STRYCH 2.07',(yy(-12050),1560),2.4,20,gr=True)
    r.wymiary([0,z0,z1],yy(-13230),20,'y',yy(-13035),j='mm')
    r.wymiary([yy(-12565),yy(y0-525),yy(y0),yy(-10947),yy(-10797),yy(-9630)],-190,20,'x',0,j='mm',minseg=60)
    r.wymiary([0,round(T2.skos(y0-400))],yy(-9330),20,'y',yy(y0-400),j='mm')
    # 03 widok od holu z rozkładem aparatów
    off=60000
    r.pt('03   /   Widok ze strychu bez drzwi, rozkład rzędów    •    1:5',32,340,3.5,gr=True)
    r.rzutnia(26,60,236,272,(off+545,(z0+z1)/2+90),5)
    X_=lambda q:off+(q-6100)                      # patrząc na północ zachód jest po lewej
    r.wielokat(box(X_(x0),z0,X_(x1),z1),Z)
    rz=T['rp1_rzedy'];hr=(z1-z0-60)/7
    for strona,x_l in (('L',off+15),('P',off+540)):
        for j in range(7):
            zz=z1-30-hr*(j+1);u=x_l
            r.wielokat(box(x_l,zz+6,x_l+495,zz+hr-6),W)
            for n,mod in rz[strona+str(j+1)]:
                g=box(u+3,zz+22,u+mod*20.6-3,zz+hr-22)
                r.wypelnij(g,(252,236,205) if strona=='L' else (217,233,240));r.wielokat(g,F)
                if mod>=12:r.tekst(n,g.centroid.coords[0],2.1,5)
                else:r.tekst(n,g.centroid.coords[0],1.9,5,rot=90)
                u+=mod*20.6
            r.tekst(strona+str(j+1),(x_l+250,zz-1),1.9,5,gr=True,tlo=True)
    r.tekst('230 V',(off+260,z1+25),2.6,5,gr=True);r.tekst('SELV 24 V',(off+790,z1+25),2.6,5,gr=True)
    r.wymiary([z0,z1],off-30,5,'y',off,j='mm');r.wymiary([off,off+525,off+1050],z0-20,5,'x',z0,j='mm')
    # 04 rozdzielacz od zachodu
    off=90000
    r.pt('04   /   Rozdzielacz CO03, widok ze strychu    •    1:10',268,340,3.5,gr=True)
    r.rzutnia(262,140,212,192,(off-11900,700),10)
    r.linia((off-12600,0),(off-11150,0),A);skos_l(r,off,-12600,-11150)
    widok(r,'CO03',1,off,10)
    r.tekst('zasilanie, przepływomierze 0–2,5 l/min',(off-11920,730),2,10,tlo=True)
    r.tekst('powrót, siłowniki NO 24 V',(off-11920,440),2,10,tlo=True)
    r.tekst('LS03',(off-11920,900),2.2,10,gr=True)
    yb=T['rozdzielacz']['box']
    r.wymiary([0,yb[2],yb[5],round(T2.skos(yb[1]))],off-12750,10,'y',off-12600,j='mm')
    r.wymiary([off+yb[1],off+yb[4]],-130,10,'x',0,j='mm')
    zaj,poj=T2.zajetosc()
    y=tab(r,487,548,'05    /    Gdzie szafa RP1 • ocena miejsc','Miejsce|Wysokość 400 przed szafą|Ocena',[92,58,184],[
        ['Na ścianie od holu',str(round(T2.skos(y0-400))),'Przyjęte. Najwyższa ściana strychu, obie połówki drzwi otwierają się do końca.'],
        ['We wnęce tej ściany','1757','Odrzucone. Ściana ma 120 mm, szafa 165. To obudowa natynkowa.'],
        ['W miejscu CO03','1690','Odrzucone. Szafa schodzi do H 260–1360 i trzeba przenieść rozdzielacz, wysokości nie przybywa.'],
        ['Hol 2.01','2330 do 2500','Odrzucone przez inwestora 26.12.2026.']])
    for t,txt in [('06    /    Szafa',f'Hager univers FWB74S, obudowa natynkowa 1050 × 1100, głębokość po zamontowaniu 165, 7 rzędów, 336 modułów, II klasa. Zajęte {zaj}, wolne {round((poj-zaj)/poj*100)} %. Dół H {z0}, góra H {z1}. Lewa połowa 230 V, prawa SELV, przegroda między nimi. Obwód Q10 centrali B16.'),
        ('07    /    Ściana i mocowanie','SP08 to pełny mur z silikatu 120, bez wnęki i bruzd. Nad szafą mur kończy się 60 niżej niż skos, tędy wchodzą kable. Szafa wisi na czterech kotwach do silikatu według karty producenta kotew, na taśmie tłumiącej, żeby styczniki nie przenosiły dźwięku do holu. Dobór kotew sprawdza wykonawca po zważeniu wyposażonej szafy.'),
        ('08    /    Drzwi i skos',f'Dwa skrzydła po 525. Przy otwieraniu róg skrzydła dochodzi do Y {y0-525}, skos ma tam {round(T2.skos(y0-525))}, czyli {round(T2.skos(y0-525)-z1)} nad drzwiami. Szafy nie podnosić.'),
        ('09    /    Kable','Wszystkie wchodzą od góry, za zdejmowaną płytą nad szafą. W podłodze strychu nie ma kabli. Z holu schodzą w ruszcie pod skosem, po ciepłej stronie paroizolacji: 230 V przy X 6100 do 6690, 24 V przy X 6870 do 7150. Trasy i przekroje na IS-15.'),
        ('10    /    Światło','Trzy oprawy natynkowe i czujki CZ6, DET08 w jednej linii na skosie, Y −11420, co 1000, PG2b na osi RP1. Gniazda na H 1050: ramka potrójna przed RP1, GN49 za nią (P-254).'),
        ('11    /    Praca przy szafie',f'Przed szafą {round(y0+12565)} wolnego do regału G03, przy otwartych drzwiach {round(y0-525+12565)}. 400 przed szafą jest {round(T2.skos(y0-400))} wysokości, więc dorosły przy szafie się pochyla. Dłuższe prace na stołku, rzędy są na H {z0} do {z1}. WE sprawdza temperaturę w szafie.'),
        ('12    /    Rozdzielacz CO03','13 obwodów, szafka 1000 × 500 × 150 na SP10, dół H 300, białe drzwiczki od posadzki do H 800. Obwody biorą 0,6 do 1,3 l/min, dlatego skala przepływomierzy 0–2,5 l/min. Zawory kulowe, odpowietrzniki i spusty na obu belkach. Praca na siedząco lub w klęku, przed szafką 1 m wolnego.'),
        ('13    /    Woda i prąd','Od rozdzielacza do szafy RP1 jest 2 m w poziomie. Magistrala CO 2 × 26 × 3 leży w izolacji podłogi: holem, potem tuleją pod SP08 przy X 7520 do 7680 i pod szafkę. Na ścianach strychu nie ma rur (P-252).')]:
        y=dodaj(r,487,y,t,txt,330)
    assert y>62,y
    koniec(r)

def strych():
    """IS-12: centrala, piony i tłumiki w ścianie-szafie, rozdzielacze Flat 51 w podłodze (P-324…P-327)."""
    import cad_instalacje_dom as CI
    r=rys('IS-12','Strych techniczny   /   centrala, tłumiki i rozdzielacze w podłodze','1:10 + 1:20')
    ce=T['centrala']['box'];SK={k:v for k,v in T['skrzynki'].items() if k!='NG'};KOL=lambda k:(250,226,208) if k[0]=='E' else (214,230,243)
    # 01 ściana-szafa nad posadzką
    b=box(2480,-13100,4850,-10650)
    r.pt('01   /   Ściana-szafa nad posadzką    •    1:10    •    oś kanału i rzędna H',32,547,3.5,gr=True)
    r.rzutnia(26,268,262,274,(3540,-11970),10)
    rzut2(r,b,10)
    s=obrys(r,[*T['centrala']['serwis'][:2],0,4900,T['centrala']['serwis'][3],0],'K-STREFA',kol=(232,241,222));r.tekst('SERWIS 1000',(4480,-11300),2.2,10,gr=True)
    for q in T2.panele():
        g=T2.rzut(T2.gabaryt(q)).intersection(b)
        if g.area:r.wypelnij(g,(60,68,66));r.wielokat(g,W)
    for k,v in T['tlumiki'].items():
        if k=='TL-EHA':continue
        g=box(v['os'][0][0]-v['przekroj'][0]/2,v['os'][1][1],v['os'][0][0]+v['przekroj'][0]/2,v['os'][0][1])
        r.wypelnij(g,(232,232,228));r.wielokat(g,Z,lineweight=35)
        r.tekst(k+'   '+v['model'],(g.centroid.x,g.centroid.y),2.1,10,gr=True,tlo=True,rot=90)
    g=obrys(r,ce,Z);r.tekst('Q600 ERV',(3500,-11350),2.8,10,gr=True)
    for k,(a,c) in T['centrala']['krocce'].items():
        r.m.add_circle((a,c),100,dxfattribs={'layer':'S-WENTYLACJA'});r.tekst(k,(a,c),2.1,10,gr=True,tlo=True)
    kol=lambda k:30 if k[:2] in ('ET','EH','W-') else 5
    for k,(p,rr) in T2.osie(T).items():
        p=([q for q in p if q[1]<-10900]+[next([q[0],-10650,q[2]] for q in p if q[1]>-10900)]) if k in ('EHA','SUP-P','ETA-P') else p
        l=LineString([q[:2] for q in p])
        if l.length<5:continue
        for q in wiel(l.buffer(rr,cap_style=2,join_style=1).intersection(b)):r.wielokat(q,'S-WENT-KANAL')
        r.linie(l,'S-WENT-KANAL',color=kol(k),lineweight=50)
    for k,(x,y_),t in (('ODA',(2600,-11450),'ODA Ø200'),('EHA',(2951,-10760),'EHA Ø200'),('SUP-P',(3400,-10880),'SUP-P Ø160'),('ETA-P',(3612,-10760),'ETA-P Ø125')):r.opis(t,(x,y_),10,2.1,'S-WENT-KANAL',maxr=30)
    for k,v in SK.items():
        q=v['przejscie'];g=T2.rzut(q).intersection(b);r.wielokat(g,'S-WENTYLACJA',lineweight=35)
        r.opis('do '+k,(g.centroid.x,g.centroid.y),10,2.1,'S-WENTYLACJA',maxr=34)
    for k in ('GN46','HV02'):
        if k in pts:r.opis(k,tuple(pts[k][2:4]),10,2.1,'E-GNIAZDO',maxr=30)
    r.wymiary([2785,3215,3785,4120],-13230,10,'x',-13035,j='mm')
    r.wymiary([-13035,-12400,-11790,ce[1],ce[4],-10947],2380,10,'y',2520,j='mm',minseg=60)
    # 02 widok od wschodu: tłumiki pod skosem
    off=30000
    r.pt('02   /   Widok od wschodu, bez paneli    •    1:10',292,547,3.5,gr=True)
    r.rzutnia(294,322,258,220,(off-11800,680),10)
    r.linia((off-13035,0),(off-10500,0),A);r.linia((off-13035,0),(off-13035,803),A);skos_l(r,off,-13035,-10500);r.linia((off-10947,0),(off-10947,2009),A)
    r.lam([(off-13035,-230),(off-10500,-230)],A)
    for k in ('AHU','K-ODA','K-EHA','K-SUP','K-ETA','K-N-S2','K-N-M07','K-N-M04','K-TL-ETA','K-TL-S2','K-TL-M07','K-TL-M04','K-W-E1','K-W-E2'):widok(r,k,1,off,10,W if k=='AHU' or '-TL-' in k else 'S-WENT-KANAL')
    r.tekst('TL-S2, TL-M07, TL-ETA',(off-12230,1010),2.2,10,gr=True,tlo=True);r.tekst('TL-M04',(off-12340,160),2.2,10,gr=True,tlo=True);r.tekst('Q600',(off-11350,500),2.6,10,gr=True,tlo=True)
    r.wymiary([-230,0,ce[2],ce[5],round(T2.skos(-11715))],off-10560,10,'y',off-10880,j='mm')
    r.wymiary([off-13035,off-12400,off-11790,off-11715,off-10990,off-10947],-320,10,'x',-230,j='mm',minseg=70)
    # 03 rozdzielacze w podłodze
    off=60000;b2=box(2350,-13250,9300,-9450)
    r.pt('03   /   Podłoga strychu, H −230 do −88    •    1:20    •    rozdzielacze, dopływy, kanały Flat 51 i klapy 300 × 300',32,256,3.5,gr=True)
    r.rzutnia(26,30,390,220,(off+5980,-11400),20)
    rzut2(r,b2,20,off)
    for k,L in CI.kanaly().items():
        for l in L:
            for q in wiel(translate(l.buffer(69,cap_style=2,join_style=2).intersection(b2),xoff=off)):r.wypelnij(q,(248,236,226) if k[0]=='W' else (228,238,247));r.wielokat(q,'S-WENT-KANAL',lineweight=13)
    for k,v in SK.items():
        for q in ([LineString(v['doplyw']['os']).buffer(v['doplyw']['szer']/2,cap_style=2,join_style=2)] if 'doplyw' in v else [])+[T2.rzut(v['przejscie']),T2.rzut(v['box'])]:
            q=translate(q,xoff=off);r.wypelnij(q,KOL(k));r.wielokat(q,Z,lineweight=35)
        g=T2.rzut(v['box']);r.tekst(k,(off+g.centroid.x,g.centroid.y),3,20,gr=True)
        if 'klapa' in v:
            q=v['klapa'];r.wielokat(box(off+q[0],q[1],off+q[2],q[3]),'K-STREFA',lineweight=50)
    for n in ('G03','G03b'):
        g=translate(pole(M[n]),xoff=off);r.wielokat(g,N);r.tekst('G03',(g.centroid.x,g.centroid.y-60),2,20)
    r.wielokat(translate(T2.rzut(T['rozdzielacz']['box']),xoff=off),W);r.tekst('CO03',(off+9030,-11920),2,20,rot=90)
    r.wymiary([off+q for q in (2785,4160,4460,4660,4960,6220,6520,7369,7669,9275)],-13440,20,'x',-13275,j='mm',minseg=60)
    r.wymiary([-13035,-12920,-12620],off+9480,20,'y',off+9275,j='mm',minseg=60);r.wymiary([-13035,-12560,-12260,-11720,-11420,-10947],off+9700,20,'y',off+9275,j='mm',minseg=60)
    # opisy
    pl2=lambda q:pl(q,1);v_=lambda q,d:q/3600/(math.pi*(d/2000)**2)
    X=560
    y=tab(r,X,548,'04    /    Rozdzielacze ComfoTube Flat 51','ID|Obsługa|m³/h|Kanały|Wyjścia|Klapa',[20,120,26,28,31,30],
        [[k,a['opis'].split(': ')[-1],a['q'],a['plaskie'],a['wyjsc'],'300 × 300' if 'klapa' in a else 'pokład szafy'] for k,a in SK.items()])
    y=tab(r,X,y,'05    /    Kanały','ID|Przebieg|Ø|m³/h|m/s|Izolacja',[26,117,22,28,26,36],
        [[k,a['opis'].split(':')[0].split(',')[0],a['d'],a['q'],pl2(v_(a['q'],a['d'])),str(a['iz'])+' mm' if a['iz'] else 'bez'] for k,a in T['kanaly'].items()])
    y=tab(r,X,y,'06    /    Tłumiki','ID|Model|Przekrój mm|Tłumienie 500 Hz',[30,90,65,70],
        [[k,a['model'],' × '.join(map(str,a['przekroj'])),{'CSI Ø125':'23,6 dB','CSI Ø160':'13,7 dB','CSI Ø200':'19,6 dB'}.get(a['model'],'według karty')] for k,a in T['tlumiki'].items()])
    y2=262
    for t,txt in [('07    /    Zasada','Każdy pokój ma własne kanały od rozdzielacza do zaworu. Kanały leżą na stropie w jednej warstwie i nigdzie się nie krzyżują. Dopływy przechodzą nad kanałami tylko w ścianie-szafie, pod pokładem zamiast jastrychu. Gabinet i sypialnia mają osobne rozdzielacze M04 i M07 z osobnymi tłumikami, więc dźwięk z salonu do nich nie przechodzi.'),
        ('08    /    Klapy','Cztery klapy 300 × 300 równo z posadzką, z ramką i uszczelką, nad pokrywami E2, M04, M07 i S2. Do E1 sięga się od frontu szafy, po podniesieniu pokładu. Regał G03 ma 50 cm przerwy nad klapą S2.'),
        ('09    /    Kształtki na wymiar','Przejścia Ø160 na 320 × 69 i Ø125 na 160 × 69 oraz dopływy 320 × 69 i 160 × 69 z blachy ocynkowanej, klasa szczelności C. Krawędzie zaokrąglić, podeprzeć na taśmie tłumiącej. Zmierzyć po ustawieniu centrali.'),
        ('10    /    Centrala','Rama H 200 na podkładkach, bez kotew w stropie. Nogi 40 × 40 omijają kanały SUP-P i ETA-P. Króćce skroplin zaślepić, wymiennik entalpiczny nie potrzebuje odpływu. Zasilanie GN46, obwód RP1-Q10 B16.'),
        ('11    /    Czerpnia i wyrzutnia','Czerpnia w ścianie zachodniej, oś H 1235, izolacja paroszczelna 50. Wyrzut tunelem i pionem SP12a na dach, izolacja 40. Przy króćcach centrali ODA i EHA dzieli 85 mm: jeden wspólny blok izolacji. Okap kuchenny nie ma kanału (P-324).'),
        ('12    /    Do sprawdzenia przy montażu','Opór sieci oszacowano na ok. 90 Pa nawiew i 130 Pa wywiew bez tłumików. Hałasu w pokojach w dB nie policzono. Regulację przepływów i pomiar hałasu zrobić przy uruchomieniu, przed zamknięciem paneli.')]:
        y2=min(y2,y-4);y2=dodaj(r,X,y2,t,txt,255)
    assert y2>58,y2
    koniec(r)
def przekroj_dachu(r,off,x,y0,y1,h0=2300):
    """Skos, sufit, jętka i płatew w przekroju pionowym wzdłuż y."""
    ys=np.linspace(y0,y1,120)
    r.lam([(off+y,min(2500,T2.lico(x,y))) for y in ys if min(2500,T2.lico(x,y))>h0-1],A)
    r.lam([(off+y,T2.lico(x,y)) for y in ys if T2.lico(x,y)>=2500],A)
    J=T['nad_sufitem']['jetki']
    g=box(off+J['y'][0],J['h'][0],off+J['y'][1],J['h'][1]);r.wielokat(g,N)
    g=box(off-8556,3370,off-8416,3570);r.wielokat(g,A);r.wypelnij(g,(233,214,186));r.wielokat(g,A)
def przetnij(r,off,os_,v,sk,opis=True,co=None):
    """Przekroje kanałów płaszczyzną os_ = v (0 — x, 1 — y)."""
    for k,(p,rr) in T2.wszystkie().items():
        for a,b in zip(p,p[1:]):
            if (a[os_]-v)*(b[os_]-v)<0:
                t=(v-a[os_])/(b[os_]-a[os_]);q=[a[i]+(b[i]-a[i])*t for i in range(3)]
                if co and not co(q):continue
                c=(off+q[0],q[1]) if os_==2 else (off+q[1-os_],q[2])
                r.wypelnij(Point(c).buffer(rr),(214,230,243) if k[:2] in ('SU','N-') else (250,226,208) if k[:2] in ('ET','W-','EH') else (228,228,224))
                r.m.add_circle(c,rr,dxfattribs={'layer':'S-WENT-KANAL','lineweight':35})
                if opis and rr>46:r.tekst(k,c,2,sk,gr=True)
def nad_sufitem():
    r=rys('IS-13','Kanały nad sufitem poddasza   /   tunel pod oknem holu, pion i skrzynka NG','1:10 do 1:40')
    r.pt('01   /   Rzut nad sufitem    •    1:40    •    rury leżą na jętkach, pod kalenicą, po ciepłej stronie wełny',32,547,3.5,gr=True)
    b=box(2350,-14300,16000,-7000)
    r.rzutnia(26,355,345,184,(9180,-10650),40)
    rzut2(r,b,40)
    for x in B.d['dach']['krokwie']['K-1']['x']:
        for d in (-90,40):r.wielokat(box(x+d,T2.jetka_y0(x),x+d+50,-6282),'A-OTWIERANIE')
    for n,v in B.d['dach']['slupki'].items():
        for x,y_ in v:
            g=box(x-60,y_-60,x+60,y_+60)
            if b.contains(g):r.wypelnij(g,(90,98,97))
    kol=lambda k:5 if k[:2] in ('SU','N-') else 30
    for k,(p,rr) in T2.wszystkie().items():
        if k in T2.W_SZAFIE or k=='W-2.07':continue
        l=LineString([q[:2] for q in p])
        for q in wiel(l.buffer(rr,cap_style=2,join_style=1)):r.wielokat(q,'S-WENT-KANAL')
        r.linie(l,'S-WENT-KANAL',color=kol(k),lineweight=35)
    N_=T['nad_sufitem'];kl=N_['klapa'];ng=T['skrzynki']['NG']['box']
    obrys(r,[*kl[:2],0,*kl[2:],0],'K-STREFA',kol=(232,241,222));r.opis(['Klapa 450 × 680','w suficie holu'],((kl[0]+kl[2])/2,kl[1]+80),40,2.1,'K-STREFA',maxr=40)
    g=obrys(r,ng,Z,kol=(214,230,243));r.tekst('NG',g.centroid.coords[0],2.4,40,gr=True)
    o=N_['tunel'];r.wielokat(box(o['x'][0],o['y'][0],o['x'][1],o['y'][1]),Z);o=N_['pion'];r.wielokat(box(o['x'][0],o['y'][0],o['x'][1],o['y'][1]),Z)
    r.opis(['Pion SP12a'],(3100,-8640),40,2.1,Z,maxr=40);r.opis(['Tunel w siedzisku'],(3100,-10000),40,2.1,Z,maxr=40)
    for k,t in (('EHA','EHA na dach'),):
        x,y_=T['kanaly'][k]['pkt'][-1][:2];r.m.add_circle((x,y_),160,dxfattribs={'layer':'S-WENTYLACJA','lineweight':50});r.opis(t,(x,y_),40,2.1,'S-WENTYLACJA',maxr=40)
    for k in ('N-2.02','N-2.04','N-2.05','N-2.06','W-2.03','W-2.03S','N-2.03S'):
        x,y_=T2.os_galezi(k)[-1];r.m.add_circle((x,y_),83,dxfattribs={'layer':'S-WENTYLACJA'});r.opis(k,(x,y_),40,2.1,'S-WENTYLACJA',maxr=40)
    r.opis(['SUP-P Ø160'],(6900,-8080),40,2,'S-WENT-KANAL');r.opis(['ETA-P Ø125'],(8300,-7880),40,2,'S-WENT-KANAL')
    r.wymiary([2310,6418],-10560,40,'x',-9165,j='mm');v=T['tlumiki']['TL-EHA'];g=box(v['os'][0][0],v['os'][0][1]-150,v['os'][1][0],v['os'][0][1]+150);r.wielokat(g,Z,lineweight=35);r.opis('TL-EHA Ø200/300',(4800,-8900),40,2.1,Z,maxr=40)
    r.wymiary([*[kl[0]],kl[2]],-9420,40,'x',kl[1],j='mm')
    # A–A: tunel w siedzisku, patrząc na północ
    off=30000;v=-9600
    r.pt('02   /   A–A przez okno holu, Y −9600    •    1:10',32,342,3.5,gr=True)
    r.rzutnia(26,265,130,72,(off+3260,300),10)
    r.linia((off+2770,0),(off+3985,0),A);r.lam([(off+2785,0),(off+2785,300)],A)
    r.wielokat(box(off+2540,-20,off+2770,300),A);r.wielokat(box(off+2620,300,off+2700,640),'A-STOLARKA');r.tekst('O8',(off+2585,480),2.4,10,gr=True)
    r.wielokat(box(off+2785,322,off+3706,340),Z);r.wielokat(box(off+3706,84,off+3725,316),Z);r.wielokat(box(off+2991,344,off+3722,432),W);r.tekst('materac 90',(off+3340,388),2,10)
    przetnij(r,off,1,v,10,co=lambda q:q[2]<330 and q[0]<3700)
    r.wymiary([0,340,430],off+3825,10,'y',off+3725,j='mm',minseg=20);r.wymiary([off+2785,off+3728],560,10,'x',432,j='mm')
    # E–E: pion w rzucie
    off=45000
    r.pt('02a   /   Pion SP12a w rzucie, H 1500    •    1:10',32,258,3.5,gr=True)
    r.rzutnia(26,190,130,64,(off+3260,-8740),10)
    P_=T['nad_sufitem']['pion']
    r.wielokat(box(off+2785,-8900,off+3728,-8885),Z);r.wielokat(box(off+3713,-8885,off+3728,-8574),Z)
    r.linia((off+2785,-8574),(off+3985,-8574),A);r.linia((off+2785,-9050),(off+2785,-8574),A)
    przetnij(r,off,2,1500,10,co=lambda q:q[1]>-9000)
    r.wymiary([off+2785,off+3728],-9020,10,'x',-8900,j='mm');r.wymiary([-8900,-8574],off+3825,10,'y',off+3728,j='mm')
    # B–B: wzdłuż holu przez tunel, patrząc na zachód
    off=60000
    r.pt('03   /   B–B wzdłuż tunelu, patrząc na zachód    •    1:20',166,342,3.5,gr=True)
    r.rzutnia(160,190,211,145,(off-9850,1450),20)
    przekroj_dachu(r,off,3000,-11900,-7800,0);r.linia((off-11900,0),(off-7900,0),A)
    r.wielokat(box(off-10932,0,off-10812,T2.skos(-10872)),A);r.wypelnij(box(off-8559,0,off-8319,2600),(233,233,229));r.wielokat(box(off-8559,0,off-8319,2600),A)
    r.wielokat(box(off-10085,300,off-8885,2200),'A-STOLARKA');r.wielokat(box(off-10797,0,off-8885,340),Z);r.wielokat(box(off-10790,344,off-8905,432),W);r.wielokat(box(off-8900,0,off-8574,2500),Z)
    for k,(p,rr) in T2.osie(T).items():
        if k in T2.W_SZAFIE:continue
        q=[(off+a[1],a[2]) for a in p if a[0]<3700 and -11900<a[1]<-7800]
        q=[a for i,a in enumerate(q) if i==0 or math.dist(a,q[i-1])>1]
        if len(q)>1:
            r.wielokat(LineString(q).buffer(rr,cap_style=2,join_style=1),'S-WENT-KANAL')
            r.linie(LineString(q),'S-WENT-KANAL',color=kol(k),lineweight=35)
    for k,y_,h in (('EHA',-11125,900),('SUP-P',-8659,1500),('ETA-P',-8642,900)):r.opis(k,(off+y_,h),20,2.1,'S-WENT-KANAL',maxr=40)
    r.tekst('STRYCH 2.07',(off-11150,1700),2.4,20,gr=True);r.tekst('HOL',(off-9400,1200),2.4,20,gr=True);r.tekst('2.02',(off-8050,1200),2.4,20,gr=True)
    r.wymiary([0,340,2500],off-7830,20,'y',off-8574,j='mm')
    # C–C: klapa i skrzynka NG
    off=90000;x=10530
    r.pt('04   /   C–C przez skrzynkę NG i klapę, patrząc na zachód    •    1:20',32,180,3.5,gr=True)
    r.rzutnia(26,40,172,133,(off-8850,2180),20)
    przekroj_dachu(r,off,x,-10550,-7150,900)
    r.wypelnij(box(off-8559,900,off-8319,2600),(233,233,229));r.wielokat(box(off-8559,900,off-8319,2600),A)
    g=box(off+ng[1],ng[2],off+ng[4],ng[5]);r.wypelnij(g,(214,230,243));r.wielokat(g,Z);r.tekst('NG',(off-8485,2970),2.4,20,gr=True)
    r.wielokat(box(off+kl[1],2485,off+kl[3],2512),Z);r.lam([(off+kl[1],2485),(off+kl[1],1890)],'A-OTWIERANIE')
    przetnij(r,off,0,10900,20,co=lambda q:q[1]>-9600 and q[2]>2500)
    czlowiek(r,off-8960,1330,20,1);r.lam([(off-9250,900),(off-9080,1330),(off-8860,1330),(off-8700,900)],W)
    r.wymiary([1330,2500,3370],off-10250,20,'y',off-9700,j='mm');r.wymiary([off+kl[1],off+kl[3]],2300,20,'x',2485,j='mm')
    # D–D: przekrój bez skrzynki
    off=120000;x=5000
    r.pt('05   /   D–D przez hol, X 5000    •    1:20',206,180,3.5,gr=True)
    r.rzutnia(200,40,171,133,(off-8485,2600),20)
    przekroj_dachu(r,off,x,-10300,-6670,1500)
    r.wypelnij(box(off-8559,1500,off-8319,2600),(233,233,229));r.wielokat(box(off-8559,1500,off-8319,2600),A)
    przetnij(r,off,0,x,20,co=lambda q:q[2]>2500)
    r.wymiary([2500,2690,3370],off-10050,20,'y',off-9700,j='mm')
    pl2=lambda q:pl(q,1);dl=lambda p:sum(math.dist(a,c) for a,c in zip(p,p[1:]))/1000
    y=tab(r,385,548,'06    /    Rury','ID|Skąd, dokąd|m³/h|Ø|m/s|Długość m',[34,190,36,34,32,56],
        [[k,a['opis'].split(':')[0].split(',')[0],a['q'],a['d'],pl2(a['q']/3600/(math.pi*(a['d']/2000)**2)),pl2(dl(a['pkt']))] for k,a in T['kanaly'].items() if k in ('SUP-P','ETA-P','EHA')]+
        [[k,'skrzynka NG' if k!='W-2.03S' else 'trójnik na ETA-P, stal',{'N-2.03S':25,'W-2.03S':30}.get(k) or V[k]['q'],f'{len(p)} × 90' if len(p)>1 else 90,pl2(({'N-2.03S':25,'W-2.03S':30}.get(k) or V[k]['q'])/len(p)/3600/(math.pi*.0375**2)),' / '.join(pl2(dl(q)) for q in p)] for k,p in T['rury90'].items() if k!='W-2.07'])
    for t,txt in [('07    /    Droga kanałów','Ze strychu 2.07 przez ścianę SP08 na H 5 do 305, tunelem w siedzisku pod oknem O8, potem w górę pionem SP12a w rogu holu i między jętkami do wolnej przestrzeni pod kalenicą. Wierzch jętek H 2690, spód płatwi 3370. Wełna i paroizolacja biegną po połaci nad rurami, więc przestrzeń jest ciepła.'),
        ('08    /    Tunel i pion','Tunel 930 × 340, blat na H 340 jest przedłużeniem parapetu O8, H03 to stała zabudowa z jednym gładkim frontem. Awaryjnie odkręca się blat pod materacem. Pion 943 × 326 od posadzki do sufitu, nie zasłania okna. Płyta GK na ruszcie CW 15 i wełna 30 w wolnych polach, dwie rewizje 300 × 300 na H 400. Skropliny z wyrzutu Ø25 otworem S1 do 1.14, oś 3060 / −8705.'),
        ('09    /    Skrzynka NG i klapa','ComfoWell 520 z tłumikiem, 807 × 233 × 536, stoi bokiem na podeście z OSB 22 na jętkach. Płyta przyłączy od północy. Klapa 450 × 680 w suficie holu między jętkami X 10467 i 11115, które według K-4 zostawiają 468. Skrzynka przechodzi przez klapę dłuższym bokiem pionowo. Z drabiny sięga się do przepustnic, pokrywy i rur.'),
        ('10    /    Przejście przez dach','Tylko jedno: wyrzut EHA na połaci północnej, oś X 6418, między krokwiami, z kołnierzem na membranie i paroizolacji. Co najmniej 3 m od każdej krawędzi dachu, pod którą są okna. Dach montuje się z tym przejściem, bez cięcia krokwi. Rury w izolacji do końca. Wyrzut ma w tunelu spadek 1 % do odskraplacza pod pionem.'),
        ('11    /    Wymagania','Nie ciąć jętek, krokwi ani wieńca. Przejścia przez ściany działowe w tulejach z wełną. Przez SP01 rury idą nad wieńcem, H od 2600. Rury Ø90 z atestem do nawiewu, łuki co najmniej R 150, opaski i taśma. Od sauny do ETA-P stal.'),
        ('12    /    Do potwierdzenia','Podest i ok. 60 kg na jętkach oraz przejście przez dach oceniono według PW konstrukcji, bez podpisu konstruktora. Przy uruchomieniu: opory przy 505 m³/h, regulacja, hałas. Osie jętek według K-4, sprawdzić na budowie przed zamówieniem kształtek.')]:
        y=dodaj(r,385,y,t,txt,430)
    assert y>62,y
    koniec(r)
def serwis():
    r=rys('IS-14','Ściana-szafa rekuperacji i serwis centrali','1:20')
    ce=T['centrala']['box'];x0,y0,z0,x1,y1,z1=ce;P={q[0]:q for q in T2.panele()}
    r.pt('01   /   Rzut zabudowy    •    1:20',32,547,3.5,gr=True)
    b=box(2350,-13250,6300,-10650)
    r.rzutnia(26,405,205,136,(4350,-11900),20)
    rzut2(r,b,20)
    g=obrys(r,[*T['centrala']['serwis'][:2],0,*T['centrala']['serwis'][2:],0],'K-STREFA',kol=(232,241,222));r.tekst('WOLNE 1000',(4470,-11500),2.3,20,gr=True)
    for k in ('AHU','E1','E2','M04'):
        g=obrys(r,(T['centrala'] if k=='AHU' else T['skrzynki'][k])['box'],N);r.tekst('Q600' if k=='AHU' else k,(g.centroid.x,g.centroid.y+{'AHU':120,'M04':-110}.get(k,0)),2.3,20,gr=True)
        if k in ('E2','M04'):obrys(r,[*T['skrzynki'][k]['klapa'][:2],0,*T['skrzynki'][k]['klapa'][2:],0],'K-STREFA')
    for q in P.values():
        g=T2.rzut(T2.gabaryt(q)).intersection(b);r.wypelnij(g,(60,68,66));r.wielokat(g,Z)
    f1=T['zabudowa']['front_x'][1];(d0,d1),(h0,h1)=T['zabudowa']['drzwi']['y'],T['zabudowa']['drzwi']['h']
    r.linia((f1,d0),(f1+d1-d0,d0),'A-STOLARKA');r.lam([(f1+(d1-d0)*math.sin(q),d0+(d1-d0)*math.cos(q)) for q in np.linspace(0,math.pi/2,24)],'A-OTWIERANIE')
    for n,p_ in (('D1',(4128,-11200)),('P2',(4128,-12100)),('P3',(4128,-12800))):r.opis(n,p_,20,2.3,Z,maxr=30)
    r.wymiary([2785,3785,4136],-13370,20,'x',-13035,j='mm');r.wymiary([-13035,-12400,-11790,-10990,-10947],6150,20,'y',4940,j='mm',minseg=60)
    # 02 widok od wschodu z panelami
    off=30000
    r.pt('02   /   Widok zabudowy od wschodu    •    1:20',240,547,3.5,gr=True)
    r.rzutnia(236,405,142,136,(off-11900,1050),20)
    r.linia((off-13035,0),(off-10947,0),A);r.linia((off-13035,0),(off-13035,803),A);skos_l(r,off,-13035,-10947);r.linia((off-10947,0),(off-10947,2009),A)
    widok(r,'K-ZAB',1,off,20,Z);r.m.add_circle((off-12300,540),72,dxfattribs={'layer':'S-WENTYLACJA'})
    for n,(yy_,h) in {'D1':(-11390,750),'P1':(-11300,1610),'P2':(-12100,650),'P3':(-12800,420)}.items():r.tekst(n,(off+yy_,h),2.4,20,gr=True,tlo=True)
    r.wymiary([0,h1,round(T2.skos(-10947))],off-10760,20,'y',off-10947,j='mm');r.wymiary([off-13035,off-12400,off-11790,off-10990],-130,20,'x',0,j='mm')
    # 03 wymiana filtrów
    def przekroj(off):
        r.linia((off+2785,0),(off+5700,0),A);r.linia((off+2785,0),(off+2785,1850),A)
        r.linia((off+2785,round(T2.skos(-11200))),(off+5700,round(T2.skos(-11200))),A)
        widok(r,'AHU',0,off,20,W,bez=('wizjer','zaślepka','szczelina'))
        q=P['nad drzwiami'];r.wielokat(box(off+q[3],h1+4,off+q[4],T2.skos(-11200)-10),Z);r.lam([(off+f1,h0),(off+f1+d1-d0,h0),(off+f1+d1-d0,h1),(off+f1,h1),(off+f1,h0)],'A-OTWIERANIE')
    off=60000
    r.pt('03   /   Wymiana filtrów, przekrój Y −11200    •    1:20',32,392,3.5,gr=True)
    r.rzutnia(26,262,170,122,(off+4300,1010),20);przekroj(off)
    widok(r,'AHU',0,off,20,Z,cz=SV['F']);czlowiek(r,off+x1+770,0,20,-1,h=1700)
    r.wymiary([off+x1,off+x1+T['serwis_centrali']['filtr'][0],off+x1+1000],-130,20,'x',0,j='mm')
    r.wymiary([0,z1-118,round(T2.skos(-11200))],off+5400,20,'y',off+4900,j='mm')
    r.tekst('filtr ok. 500',(off+4020,z1-10),2,20,tlo=True)
    # 04 wymiennik
    off=90000
    r.pt('04   /   Wyjęcie wymiennika, przekrój Y −11200    •    1:20',206,392,3.5,gr=True)
    r.rzutnia(200,262,178,122,(off+4300,1010),20);przekroj(off)
    widok(r,'AHU',0,off,20,Z,cz=SV['W'][1:-1]);czlowiek(r,off+x1+950,0,20,-1,h=1150);r.tekst('w klęku',(off+x1+950,-60),2,20)
    dl=T['serwis_centrali']['wymiennik'][0]
    r.wymiary([off+x1,off+x1+40+dl],-150,20,'x',0,j='mm')
    r.wymiary([0,z0+330,round(T2.skos(-11200))],off+5550,20,'y',off+4900,j='mm')
    y=tab(r,32,240,'05    /    Panele, płyta wodoodporna 16 mm, biały mat','Nr|Co zakrywa|Wymiar mm|Kiedy zdjąć',[20,132,72,120],[
        ['D1','centrala, GN46, HV02','800 × 1470','drzwi na zawiasach, filtry co 6 miesięcy'],
        ['P1','kanały nad centralą','800 × 41 do 495','dostęp do kanałów'],
        ['P2','tłumiki, E1 pod pokładem, przepustnice, zawór W-2.07','606 × do '+str(round(T2.skos(-11794)-20)),'regulacja i czyszczenie'],
        ['P3','tłumiki, piony do M07 i S2','629 × do '+str(round(T2.skos(-12402)-20)),'regulacja i czyszczenie']])
    r.pt('06   /   Zasada',32,y-2,2.8,gr=True)
    y=dodaj(r,32,y-8,'','Jedna płaszczyzna od ściany do ściany i od posadzki do skosu, 24 mm przed otworem drzwi do strychu. Do filtrów otwiera się tylko drzwi D1. Panele P1 do P3 na zamkach ćwierćobrotowych. Od środka mata akustyczna 20, styki z posadzką i skosem 10 mm wpuszczają powietrze.',335)
    y=548
    for t,txt in [('07    /    Wymiana filtrów • co 6 miesięcy • samodzielnie','1. Otworzyć drzwi D1 i przyciemniony wizjer na froncie centrali. 2. Na wyświetlaczu wybrać CHANGE, centrala sama zatrzyma wentylację. Nie odłączać zasilania. 3. Wyjąć dwie zaślepki. 4. Wysunąć stare filtry prosto do siebie. 5. Wsunąć nowe, strzałką do góry, nawiewny i wywiewny na swoje miejsca. 6. Założyć zaślepki do kliknięcia. 7. Potwierdzić CONFIRM i zamknąć wizjer.'),
        ('08    /    Miejsce przy filtrach',f'Filtry są na H {z1-118}, na wysokości rąk. Osoba stoi w miejscu, gdzie skos ma {round(T2.skos(-11200))} mm. Front centrali jest {4136-x1} mm za licem szafy. Filtr wysuwa się na ok. 500 mm, przed centralą wolne jest 1610 mm, producent wymaga 1000. Drzwi D-2.07 są obok, stare filtry od razu do worka.'),
        ('09    /    Wymiennik • przegląd co 4 lata • serwisant','1. Wizjer, tryb serwisowy, wyłączyć zasilanie wtyczką GN46. 2. Odkręcić 3 śruby i zdjąć pokrywę, odstawić pod ścianę SP08. 3. Wyciągnąć wymiennik za taśmę, nie ciąć jej. 4. Kąpiel i płukanie wodą do 40 °C, bez detergentów, łazienka 2.03 jest na tym samym piętrze. 5. Przy okazji obejrzeć wentylatory.'),
        ('10    /    Kanały i rozdzielacze','Za P2 i P3 są trzy tłumiki pod skosem i jeden przy posadzce oraz piony do rozdzielaczy w podłodze. Do E1 dochodzi się po zdjęciu P2 i podniesieniu pokładu, do pozostałych klapami w posadzce strychu (IS-12). Przepustnice wyregulować przed zamknięciem zabudowy.'),
        ('11    /    Wywiew strychu','Zawór W-2.07, 30 m³/h, jest w panelu P2 na H 540. Rura Ø90 ma poniżej 1 m i cała leży za szafą.'),
        ('12    /    Wniesienie centrali','Kolejność: rama, centrala, kanały, próba szczelności i regulacja, na końcu panele. Zabudowa nie opiera się o centralę ani o kanały, między nimi 5 mm lub więcej, żeby nie przenosić drgań.'),
        ('13    /    Źródła i dokładność','Zehnder ComfoAir Q: instrukcja użytkownika p. 5 i 5.5.3, instrukcja instalatora p. 8.3. Wymiary filtra i wymiennika oraz układ zaślepek odczytano z rysunków, są przybliżone. Przed wykonaniem paneli zmierzyć zamontowaną centralę.')]:
        y=dodaj(r,400,y,t,txt,415)
    assert y>62,y
    koniec(r)
def kable():
    """IS-15: trasy kabli nad sufitem, przekrój koryt i zejście do RP1 (P-253)."""
    import kable_poddasza as KP
    K=KP.K;L=K['koryto'];E=K['wejscie'];Zs=K['zejscie_RP1']
    r=rys('IS-15','Trasy kabli poddasza   /   z kotłowni do sufitu holu i do szafy RP1','1:5 do 1:40')
    r.pt('01   /   Rzut nad sufitem    •    1:40    •    kable czerwone 230 V, niebieskie 24 V i sygnały, szare kanały powietrza',32,547,3.5,gr=True)
    b=box(2350,-14300,16000,-7000)
    r.rzutnia(26,355,345,184,(9180,-10650),40)
    rzut2(r,b,40)
    for k,(p,rr) in T2.wszystkie().items():
        if k in T2.W_SZAFIE or k=='W-2.07':continue
        for q in wiel(LineString([q[:2] for q in p]).buffer(rr,cap_style=2,join_style=1)):r.wielokat(q,N)
    for x in B.d['dach']['krokwie']['K-1']['x']:
        for d in (-90,40):r.wielokat(box(x+d,T2.jetka_y0(x),x+d+50,-6282),'A-OTWIERANIE')
    for v in L['odcinki'].values():
        for t,kol in (('230',1),('selv',5)):
            r.wielokat(box(v['x'][0],v[t][0],v['x'][1],v[t][1]),'E-TRASA' if t=='230' else 'T-LAN',color=kol,lineweight=50)
    for k,v in K['galezie'].items():
        w=v['wym'][0]/4
        for d,kol in ((w,1),(-w,5)):r.linie(LineString([q[:2] for q in v['pkt']]).offset_curve(d),'E-TRASA' if kol==1 else 'T-LAN',color=kol,lineweight=50)
        x,y,_=v['pkt'][-1];r.opis(['do '+k,f'{len(KP.przez(k))} kabli'],(x,y),40,2.1,Z,maxr=45)
    for t,kol in (('230',1),('selv',5)):
        g=box(Zs[t][0],-10932,Zs[t][1],-9450);r.wielokat(g,'E-TRASA' if kol==1 else 'T-LAN',color=kol,lineweight=35)
    obrys(r,T['RP1']['box'],Z,kol=(247,221,176));r.opis('RP1',(6625,-11030),40,2.3,Z,maxr=45)
    o=E['otwor'];r.wielokat(box(*o),'K-KOLIZJA');r.opis(['kable z kotłowni','otwór S1'],(3185,-8650),40,2.1,'K-KOLIZJA',maxr=45)
    # 02 wnęka SP12a
    off=60000
    r.pt('02   /   Pion SP12a, przekrój na H 1500    •    1:5',32,340,3.5,gr=True)
    r.rzutnia(26,232,210,96,(off+3225,-8735),5)
    rzut2(r,box(2650,-9000,3900,-8400),5,off)
    przetnij(r,off,2,1500,5)
    s=E['szczelina'];g=box(off+s[0],s[1],off+s[2],s[3]);r.wypelnij(g,(255,214,170));r.wielokat(g,'E-TRASA',lineweight=35);r.opis([f"kable, {len(KP.przez('wejscie'))+1} szt."],(off+3220,-8690),5,2.1,'E-TRASA',maxr=45)
    for x0 in (3176,3306):r.wielokat(box(off+x0,-8885,off+x0+50,-8574),'A-OTWIERANIE')
    r.wymiary([off+q for q in (2785,s[0],s[2],3713)],-8940,5,'x',-8885,j='mm')
    # 03 koryta
    off=90000
    r.pt('03   /   Koryta nad sufitem, przekrój przy X 5000    •    1:5',250,340,3.5,gr=True)
    r.rzutnia(244,232,150,96,(off-9330,2720),5)
    przekroj_dachu(r,off,5000,-9800,-8800)
    przetnij(r,off,0,5000,5)
    v=L['odcinki']['zach']
    for t,kol,n in (('230',1,'230 V'),('selv',5,'24 V')):
        a,c=v[t];r.wielokat(box(off+a,L['h'][0],off+c,L['h'][1]),'E-TRASA' if kol==1 else 'T-LAN',color=kol,lineweight=50);r.tekst(n,(off+(a+c)/2,sum(L['h'])/2),2.1,5,gr=True)
    r.wymiary([off+q for q in (*v['230'],v['selv'][1])],2600,5,'x',2690,j='mm')
    # 04 zejście do szafy
    off=30000
    r.pt('04   /   Zejście do RP1, przekrój przy X 6400    •    1:20',32,217,3.5,gr=True)
    r.rzutnia(26,40,215,166,(off-10650,1500),20)
    yy=lambda q:off+q;x0,y0,z0,x1,y1,z1=T['RP1']['box']
    r.linia((yy(-12600),0),(yy(-9000),0),A);skos_l(r,off,-12600,-9000)
    g=box(yy(-10932),0,yy(-10812),T2.skos(-10932)-60);r.wielokat(g,A);r.kreskuj(g,'MUR',20)
    r.wypelnij(box(yy(y0),z0,yy(y1),z1),(247,221,176));r.wielokat(box(yy(y0),z0,yy(y1),z1),Z);r.tekst('RP1',(yy(y0/2+y1/2),1000),2.3,20,gr=True,rot=90)
    r.lam([(yy(y0),z1),(yy(y0),T2.skos(y0)-8)],W)
    k_=lambda y_:T2.skos(y_)+16
    ye=-9820
    r.lam([(yy(-9500),2722),(yy(-9560),2722),(yy(ye),k_(ye)),(yy(-10960),k_(-10960)),(yy(-10975),1900),(yy(-10975),z1)],'E-TRASA',lineweight=50)
    r.wielokat(box(yy(-9550),2692,yy(-9345),2752),Z);r.opis('koryta',(yy(-9450),2752),20,2.1,Z,maxr=40)
    r.opis(['mur kończy się 60 niżej','wełna i masa akustyczna'],(yy(-10870),T2.skos(-10932)-30),20,2.1,'K-KOLIZJA',maxr=50)
    r.tekst('HOL 2.01',(yy(-9900),1300),2.4,20,gr=True);r.tekst('STRYCH 2.07',(yy(-11900),900),2.4,20,gr=True)
    r.wymiary([0,z0,z1,round(T2.skos(y0))],yy(-12400),20,'y',yy(y0),j='mm')
    q_=[]
    for k in K['galezie']:
        z=KP.przez(k);q_.append([k,str(len(z)),str(sum(c[5]=='230' for c in z)),str(sum(c[5]=='selv' for c in z))])
    y=tab(r,410,548,'05    /    Ile kabli','Pokój|Razem|230 V|24 V, LAN, SATEL',[60,60,60,100],q_)
    w=KP.kontrole();f=lambda t:min(q[2] for q in w if t in q[1])
    y=tab(r,410,y,'06    /    Czy się mieszczą','Miejsce|Kabli|Wypełnienie albo zapas',[130,60,150],[
        ['Otwór S1, 140 × 130',str(len(KP.przez('wejscie'))+1),f"{40-f('otwór S1'):.0f} % z dopuszczonych 40 %"],
        ['Koryto 230 V, 100 × 60',str(len(KP.przekroje()['wsch','230'])),f"{50-f('koryto 230 wsch'):.0f} % z dopuszczonych 50 %"],
        ['Koryto 24 V, 150 × 60',str(len(KP.przekroje()['wsch','selv'])),f"{50-f('koryto selv wsch'):.0f} % z dopuszczonych 50 %"],
        ['Zejście 230 V, pas 590',str(len(KP.przez('230'))),f"dwie warstwy, zapas {f('230: '):.0f} mm"],
        ['Zejście 24 V, pas 190',str(len(KP.przez('selv'))),f"trzy warstwy, zapas {f('selv: '):.0f} mm"]])
    for t,txt in [('07    /    Zasada','W podłodze poddasza nie ma kabli zasilających ani sterowniczych, poza rurką sondy TP06 i czujnikiem zalania. Wszystkie idą nad sufitem holu i schodzą w ścianach działowych, pionowo nad gniazdem lub łącznikiem. Ścian nośnych nie kuć.'),
        ('08    /    Z kotłowni','Kable wychodzą z 1.14 wschodnią częścią otworu S1, X 3115 do 3255. We wnęce SP12a stoją między wywiewem i nawiewem poddasza. Pod sufitem odchodzą 53 na wschód i idą odstępem 80 między deskami jętki X 3266, pod kanałem wyrzutu, do koryt. W tym odstępie nie dawać przewiązki między Y −9550 a −8645.'),
        ('09    /    Koryta','Dwa koryta metalowe na jętkach, osobno 230 V i sygnały, połączone z PE. Koryto sygnałowe za kanałem wyrzutu, od X 5600, ma 150. Dostęp przez klapę w holu. Odejścia do pokoi idą wzdłuż jętek, pod rurami powietrza, nad ścianą SP01. Do 2.05 nad ścianką działową SP05, bez wiercenia ściany nośnej SP06.'),
        ('10    /    Zejście do RP1','Kable leżą w ruszcie CD 60 × 27 pod skosem, płasko, 230 V w dwóch warstwach, 24 V w trzech, po ciepłej stronie paroizolacji. Nie przebijać folii. Przy X 6868 jest jętka, dlatego 230 V i 24 V schodzą po jej dwóch stronach. Rusztu w tym pasie nie skręcać wkrętami dłuższymi niż 25.'),
        ('11    /    Do sprawdzenia przez WE','Obciążalność kabli ułożonych w grupie i przy wełnie. Obwody sauny Q21 i gniazda W14 ułożyć przy brzegu pasa. Przekrój WLZ 5 × 10 według rev2. Klasa reakcji na ogień według projektu. Długości do zamówienia z pomiaru na budowie.'),
        ('12    /    Założenia','Średnice kabli według typowych wartości katalogowych, zaokrąglone w górę. Wypełnienie 40 i 50 % to założenie projektowe z miejscem na dołożenie kabli. Ostatni odcinek od wiązki do punktu prowadzi elektryk, nie był sprawdzany w 3D.')]:
        y=dodaj(r,410,y,t,txt,405)
    assert y>62,y
    koniec(r)
if __name__=='__main__':
    d=os.getenv('PD_DET','all')
    m.pr['projekt']['data']='2026-12-29'      # P-324…P-330
    if d in ('all','08'):szafa()
    if d in ('all','12'):strych()
    m.pr['projekt']['data']='2026-12-29'      # P-324: jeden kanał przez dach, bez okapu
    if d in ('all','13'):nad_sufitem()
    if d in ('all','14'):serwis()
    m.pr['projekt']['data']='2026-12-29'      # P-324: bez kanału okapu
    if d in ('all','15'):kable()
