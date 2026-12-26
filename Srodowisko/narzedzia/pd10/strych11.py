"""IS-08 szafa RP1 i rozdzielacz CO03, IS-12 centrala, skrzynki i kanały strychu 2.07. Dane: strych_techniczny.yaml."""
from is_pd11 import *
from shapely import MultiPoint
import technika_t2 as T2
T=T2.T
BR=T2.bryly()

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
def widok(r,k,os_,off,sk,war=W):
    """Rzut równoległy brył k na płaszczyznę pionową; os_ 0 — od południa (x), 1 — od wschodu (y)."""
    vis=set()
    for c in BR[k]:
        if c.mat=='len' and k in T['skrzynki']:continue
        g=MultiPoint([(q[os_]+off,q[2]) for q in c.V]).convex_hull.simplify(3)
        if g.area<900 or g.bounds in vis:continue
        vis.add(g.bounds);r.wielokat(g,war)
def skos_l(r,off,y0,y1):
    p=[(y+off,min(2500,T2.skos(y))) for y in np.linspace(y0,y1,60)]
    r.lam(p,A)
    return p

def szafa():
    r=rys('IS-08','Szafa RP1 w ścianie strychu i rozdzielacz CO03','1:5 do 1:20')
    x0,y0,z0,x1,y1,z1=T['RP1']['box']
    # 01 rzut
    b=box(5250,-13100,9500,-9450)
    r.pt('01   /   Rzut    •    drzwi szafy od holu, rozdzielacz od strychu    •    1:20',32,547,3.5,gr=True)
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
        r.linia((sx,y1),(sx,y1+525),'A-STOLARKA')
        r.lam([(sx+kat*525*math.sin(t),y1+525*math.cos(t)) for t in np.linspace(0,math.pi/2,24)],'A-OTWIERANIE')
    for n in ('G03','VAC'):
        g=pole(M[n]).intersection(b);r.wielokat(g,N);et(r,g,n,a=1.9)
    for k in ('KL14','TS11','KN1b','GN65','GN49','GN47','LS03'):
        r.opis(k,tuple(pts[k][2:4]),20,2,'E-STEROWANIE',maxr=26)
    r.wymiary([5250,x0,x1,9125,9275],-9330,20,'x',y1,j='mm')
    r.wymiary([-12420,-11420,-10947,-10797,-9630],5130,20,'y',5250,j='mm')
    # 02 przekrój
    off=30000
    r.pt('02   /   Przekrój przez RP1, widok na wschód    •    1:20',268,547,3.5,gr=True)
    r.rzutnia(262,352,212,190,(off-11330,1050),20)
    yy=lambda q:off+q
    r.linia((yy(-13035),0),(yy(-9580),0),A);r.linia((yy(-13035),0),(yy(-13035),803),A)
    skos_l(r,off,-13035,-9580)
    otw=T['RP1']['otwor']
    for a,c in ((0,z0),(z1,T2.skos(-10872))):
        g=box(yy(-10932),a,yy(-10812),c);r.wielokat(g,A)
        r.wypelnij(g,(228,224,214))
    r.wypelnij(box(yy(y0),z0,yy(y1),z1),(247,221,176));r.wielokat(box(yy(y0),z0,yy(y1),z1),Z)
    r.wielokat(box(yy(-13000),0,yy(-12550),735),W);r.tekst('G03',(yy(-12775),360),2.2,20)
    czlowiek(r,yy(-10250),0,20,-1)
    r.wielokat(box(yy(-9630),0,yy(-9580),1100),W)
    r.tekst('HOL 2.01',(yy(-10220),2330),2.4,20,gr=True);r.tekst('STRYCH 2.07',(yy(-11900),1150),2.4,20,gr=True)
    r.wymiary([0,z0,z1,round(T2.skos(-10947))],yy(-13230),20,'y',yy(-13035),j='mm')
    r.wymiary([yy(-10962),yy(-10797),yy(-9630)],-190,20,'x',0,j='mm')
    r.wymiary([0,min(2500,round(T2.skos(-10397)))],yy(-9330),20,'y',yy(-10397),j='mm')
    # 03 widok od holu z rozkładem aparatów
    off=60000
    r.pt('03   /   Widok od holu bez drzwi, rozkład rzędów    •    1:5',32,340,3.5,gr=True)
    r.rzutnia(26,60,236,272,(off+545,1220),5)
    X_=lambda q:off+(7150-q)                      # patrząc na południe wschód jest po lewej
    r.wielokat(box(X_(x1),z0,X_(x0),z1),Z)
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
    r.wymiary([z0,z1],off-30,5,'y',off,j='mm');r.wymiary([off,off+525,off+1050],655,5,'x',z0,j='mm')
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
    y=tab(r,487,548,'05    /    Gdzie szafa RP1 • ocena trzech miejsc','Miejsce|Wysokość przed szafą|Ocena',[92,58,184],[
        ['Ściana strychu, drzwi od holu','2330 do 2500','Przyjęte. Elektryk stoi w holu, tył od strychu, krótkie kable.'],
        ['Wewnątrz strychu 2.07','1570 do 1980','Odrzucone. Brak miejsca na stojącą osobę.'],
        ['Siłownia 2.06','2235','Zastąpione. Szafa wolnostojąca obok sprzętu do ćwiczeń.']])
    for t,txt in [('06    /    Szafa',f'Wzór gabarytu Hager univers FWB74S 1050 × 1100 × 161, 7 rzędów, 336 modułów, II klasa. Zajęte {zaj}, wolne {round((poj-zaj)/poj*100)} %. Dół H 700, góra H 1800. Dwoje drzwi z zamkiem, w kolorze ściany. Lewa połowa 230 V, prawa SELV, przegroda między nimi. Obwód Q10 centrali B16.'),
        ('07    /    Otwór w ścianie','SP08 to ściana działowa bez obciążeń. Otwór od stropu do skosu, X 6080 do 7170, zostawić przy murowaniu. Bez kucia. Szafę zamocować na ramie stalowej do posadzki i murowanych boków. Resztę zamknąć podwójną płytą GK na profilach 100 z wełną.'),
        ('08    /    Kable','Kable z parteru i pokoi wchodzą od dołu w grubości ściany pod szafą, przed wylewką. Kable poddasza mogą zejść od góry z warstwy pod krokwiami. 230 V i SELV w osobnych połowach. Zapas 1 m na każdym kablu.'),
        ('09    /    Montaż i serwis','Przed szafą 1167 wolnego do balustrady, przy otwartych drzwiach 640 na przejście. Tył w strychu zamyka panel GK na magnesach, przez który ciepło oddaje się do strychu. Na podstawie sumy strat aparatów WE sprawdza temperaturę w szafie.'),
        ('10    /    Rozdzielacz CO03','13 obwodów, szafka 1000 × 500 × 150 na SP10, dół H 300. Pętle biorą 0,5 do 1,1 l/min, dlatego skala przepływomierzy 0–2,5 l/min. Zawory kulowe, odpowietrzniki i spusty na obu belkach. Praca na siedząco lub w klęku, przed szafką 1 m wolnego.'),
        ('11    /    Woda i prąd','Od rozdzielacza do szafy RP1 jest 2 m w poziomie. Rury CO nie przechodzą pod szafą. Nad nadciągiem Poz-0.1 w siłowni bez rur, kotew i zwykłej wylewki.')]:
        y=dodaj(r,487,y,t,txt,330)
    assert y>62,y
    koniec(r)

def strych():
    r=rys('IS-12','Strych techniczny   /   centrala, skrzynki i kanały','1:10 + 1:20')
    r.pt('01   /   Rzut    •    1:10    •    kanały Ø200, oś i rzędna H',32,547,3.5,gr=True)
    b=box(2350,-13250,6150,-10000)
    r.rzutnia(26,205,345,335,(4420,-11800),10)
    rzut2(r,b,10)
    s=obrys(r,[*T['centrala']['serwis'][:2],0,*T['centrala']['serwis'][2:],0],'K-STREFA',kol=(232,241,222))
    r.tekst('SERWIS CENTRALI 1000',(4500,-11060),2.4,10,gr=True)
    for k in ('WG','NG','WP','NP','AHU'):
        v=T['centrala'] if k=='AHU' else T['skrzynki'][k]
        g=obrys(r,v['box'],Z,kol={'W':(250,226,208),'N':(214,230,243),'A':(236,236,232)}[k[0]])
        r.tekst(k if k!='AHU' else 'Q600 ERV',(g.centroid.x,g.bounds[1]+60),2.8,10,gr=True)
    for k,(a,c) in T['centrala']['krocce'].items():
        r.m.add_circle((a,c),100,dxfattribs={'layer':'S-WENTYLACJA'});r.tekst(k,(a,c),2.1,10,gr=True,tlo=True)
    kol={'ODA':(5),'SUP':(5),'ETA':(30),'EHA':(30),'OKAP':(8)}
    for k,(p,rr) in T2.osie(T).items():
        l=LineString([q[:2] for q in p])
        g=l.buffer(rr,cap_style=2,join_style=1)
        for q in wiel(g):r.wielokat(q,'S-WENT-KANAL')
        r.linie(l,'S-WENT-KANAL',color=kol[k],lineweight=50)
        seg=[(math.dist(u[:2],v[:2]),u,v) for u,v in zip(p,p[1:])]
        _,u,v=max(seg,key=lambda q:q[0])
        r.tekst(k+'  H '+(str(u[2]) if u[2]==v[2] else f'{u[2]} / {v[2]}'),((u[0]+v[0])/2,(u[1]+v[1])/2-(185 if k=='ODA' else 0)),2.1,10,gr=True,tlo=True,rot=90 if abs(u[1]-v[1])>abs(u[0]-v[0]) else 0)
    for k in ('GN46','HV02','VAC'):
        q=tuple(pts[k][2:4]) if k in pts else pole(M[k]).centroid.coords[0]
        r.opis(k,q,10,2.1,'E-GNIAZDO',maxr=30)
    r.wymiary([2785,3200,3770,4770,5657],-13370,10,'x',-13035,j='mm')
    r.wymiary([-13035,-12430,-12110,-11850,-11715,-10990],5960,10,'y',5657,j='mm',minseg=60)
    # widoki
    off=30000
    r.pt('02   /   Widok od wschodu    •    1:20',32,192,3.5,gr=True)
    r.rzutnia(26,40,165,145,(off-11760,1050),20)
    r.linia((off-13035,0),(off-10947,0),A);r.linia((off-13035,0),(off-13035,803),A);skos_l(r,off,-13035,-10070);r.linia((off-10947,0),(off-10947,2009),A)
    for k in ('AHU','WP','WG','K-ODA','K-EHA','K-ETA'):widok(r,k,1,off,20,'S-WENT-KANAL' if k[1]=='-' else W)
    r.wymiary([0,200,1050,round(T2.skos(-11715))],off-13230,20,'y',off-13035,j='mm')
    r.wymiary([off-13035,off-12966,off-12430,off-12110,off-11850,off-11715,off-10990,off-10947],-130,20,'x',0,j='mm',minseg=100)
    off=60000
    r.pt('03   /   Widok od południa    •    1:20',206,192,3.5,gr=True)
    r.rzutnia(200,40,172,145,(off+4350,900),20)
    r.linia((off+2785,0),(off+5900,0),A);r.linia((off+2785,0),(off+2785,1900),A)
    for k in ('NG','WG','WP','NP','AHU','K-SUP','K-ETA','K-ODA'):widok(r,k,0,off,20,'S-WENT-KANAL' if k[1]=='-' else W)
    r.wymiary([0,290,809,1050],off+5850,20,'y',off+5657,j='mm')
    r.wymiary([off+2785,off+3184,off+4250,off+4830,off+5657],-130,20,'x',0,j='mm')
    pl2=lambda q:pl(q,1)
    v=lambda q:q/3600/(math.pi*.01)
    y=tab(r,385,548,'04    /    Skrzynki ComfoWell 520 z tłumikiem','ID|Obsługa|m³/h|Płaskie|Ø90|Gabaryt mm',[26,188,34,38,30,104],
        [[k,a['opis'],a['q'],a['plaskie'],a['okragle'],' × '.join(str(a['box'][j+3]-a['box'][j]) for j in range(3))] for k,a in T['skrzynki'].items()])
    y=tab(r,385,y,'05    /    Kanały Ø200','ID|Przebieg|m³/h|m/s|Izolacja|Długość m',[30,205,36,32,50,67],
        [[k,a['opis'],a['q'],pl2(v(a['q'])),str(a['iz'])+' mm' if a['iz'] else 'bez',pl2(sum(math.dist(p,q) for p,q in zip(a['pkt'],a['pkt'][1:]))/1000)] for k,a in T['kanaly'].items()])
    for t,txt in [('06    /    Centrala','Zehnder ComfoAir Q600 ERV, orientacja L, 725 × 570 × 850, 50 kg. Rama podłogowa H 200 na podkładkach, bez kotew w stropie. Wymiennik entalpiczny nie potrzebuje odpływu skroplin, oba króćce zaślepić. Filtry i wymiennik wychodzą od wschodu, wolny 1 m.'),
        ('07    /    Zasilanie i sterowanie','GN46 na obwodzie RP1-Q10 z RCBO B16 typ A. Nagrzewnica wstępna z centralą bierze 12,7 A, dawne B10 było za małe. Modbus, STOP z SATEL i Wietrzenie doprowadzone do HV02 przy froncie.'),
        ('08    /    Skrzynki','Każda płyta ma najwyżej 10 przyłączy. WP i NP stoją płytą na posadzce, kanały płaskie schodzą wprost w ocieplenie podłogi. WG ma dwie komory: dolną z kanałami płaskimi parteru i górną z Ø90 poddasza. NG ma tylko przyłącza Ø90. Przegląd przez zdejmowaną płytę boczną, wolne 500 od wschodu lub południa.'),
        ('09    /    Rury Ø90 poddasza','Od WG i NG w górę, dalej w warstwie pod krokwiami i nad płaskim sufitem 2500. Warstwa ma około 107 mm. Nie wycinać krokwi ani jętek. Paroizolacja po stronie pokoju nad rurami, szczelne przejścia. Grubość warstwy potwierdzić na budowie.'),
        ('10    /    Czerpnia i wyrzut','Czerpnia w ścianie zachodniej, oś H 920. Wyrzut na dachu przez obudowę SP12b. W obudowie wyrzut Ø250 w izolacji i okap Ø200. Odległość wylotów co najmniej 1,5 m wymaga instrukcja centrali, wyrzut dachowy jest wyżej niż czerpnia o ponad 2 m.'),
        ('11    /    Do sprawdzenia przez WS','Straty ciśnienia sieci przy 505 m³/h, regulacja i hałas. Sposób podparcia skrzynek. Klapy pożarowe nie są przewidziane, dom jest jedną strefą.'),
        ('12    /    Źródła','Instrukcja instalatora ComfoAir Q oraz karta ComfoWell 520 firmy Zehnder. Położenie króćców centrali odczytano z rysunku, dokładność 10 mm.')]:
        y=dodaj(r,385,y,t,txt,430)
    assert y>62,y
    koniec(r)
if __name__=='__main__':
    d=os.getenv('PD_DET','all')
    if d in ('all','08'):szafa()
    if d in ('all','12'):strych()
