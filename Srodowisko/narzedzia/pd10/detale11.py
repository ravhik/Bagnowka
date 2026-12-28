"""Rozwinięcia i plany zbiorcze do rewizji sanitarnej."""
from is_pd11 import *
def wycinek(r,b,off,sk):
    for g in rooms.values():
        r.linie(translate(g.boundary.intersection(b),xoff=off),A)
    for a in B.sciany.values():
        if a['kond']!=1:continue
        for rect in a['rdzen']:
            q=box(*rect).intersection(b)
            if q.area:r.wypelnij(translate(q,xoff=off),(111,120,119))
def sauna():
    r=rys('IS-09','Sauna A01   /   wentylacja i układ kabiny','1:10')
    r.pt('01    /    Rzut A01    •    1:10    •    X, Y w układzie domu',31,548,3.55,gr=True)
    r.rzutnia(28,298,436,240,(8910,-7410),10)
    r.wielokat(box(7860,-8250,9960,-6950),A)
    r.wielokat(box(7960,-8150,9860,-7050),Z)
    for x,s,u,v,n in [(7960,7120,8220,7500,'SW60E'),(7980,7600,9840,8130,'ŁAWA   +900'),(8500,7070,9830,7325,'STOPIEŃ   +220'),(8500,7330,9830,7585,'PODNÓŻEK   +440')]:
        g=box(x,-v,u,-s)
        r.wypelnij(g,(247,217,185) if x==7960 else (233,225,209))
        r.wielokat(g,W)
        et(r,g,n,10,a=2.3)
    r.wielokat(box(8280,-7560,8305,-7090),W)
    r.linia((9770,-6950),(9770,-6260),'A-STOLARKA')
    r.lam([(9770-690*math.cos(t),-6950+690*math.sin(t))for t in np.linspace(0,math.pi/2,36)],'A-OTWIERANIE')
    for x,y,t in [(7960,-7970,'N-SA'),(9550,-8145,'W-SA'),(7960,-7310,'T')]:
        r.m.add_circle((x,y),52,dxfattribs={'layer':'S-WENTYLACJA'})
        r.tekst(t,(x-240,y),2.6,10,gr=True)
    r.wymiary([7860,7960,9860,9960],-8510,10,'x',-8250,j='mm')
    r.wymiary([-8250,-8150,-7050,-6950],10320,10,'y',9960,j='mm')
    r.tekst('Szkło 690    /    otwarcie na zewnątrz',(8940,-6630),2.4,10,gr=True)
    r.pt('02    /    Zachodnia ściana kabiny    •    1:10    •    kierunek widoku na piec',31,280,3.55,gr=True)
    r.rzutnia(28,21,436,250,(30000,1010),10)
    # Na elewacji zachodniej południe znajduje się po lewej.
    r.wielokat(box(29450,0,30550,2020),A)
    for a,b,x,y,t in [(30100,100,30480,710,'6 kW'),(29470,861,30000,900,'')]:
        g=box(a,b,x,y)
        r.wypelnij(g,(239,222,204))
        r.wielokat(g,Z)
        if t:et(r,g,t,10)
    for x,y,n in [(29630,1750,'N-SA    +1750    /    25 m³/h'),(30290,1920,'T    +1920'),(29720,315,'W-SA    +315    /    na tylnej ścianie')]:
        r.m.add_circle((x,y),44,dxfattribs={'layer':'S-WENTYLACJA'})
        q=30750 if x>30000 else 29250
        r.linia((x,y),(q,y),'S-WENT-KANAL')
        r.tekst(n,(q+30 if x>30000 else q-30,y),2.45,10,al='ML' if x>30000 else 'MR',gr=True)
    r.tekst('Ława +900',(29210,890),2.4,10,al='MR')
    r.tekst('Piec • oś w odległości 260 od frontu',(30750,470),2.4,10,al='ML')
    r.wymiary([29630,30290],2190,10,'x',2020,j='mm')
    r.wymiary([0,710,2020],31300,10,'y',30550,j='mm')
    y=tab(r,478,548,'03    /    Proponowane punkty • rezerwy do koordynacji','ID|X|Y|H|m³/h|Wykonanie',[45,41,43,33,40,141],[
        ['T',7960,-7310,1920,'—','Czujnik pieca 100 poniżej sufitu.'],
        ['N-SA',7960,-7970,1750,25,'1 × Ø90, zakończenie kierunkowe.'],
        ['W-SA',9550,-8145,315,30,'Pod ławą. Odcinek gorący stal Ø100.'],
        ['W-2.03',10950,-7410,2500,75,'3 × Ø90. Dobór skrzynki po sprawdzeniu hałasu.']])
    for t,b in [('04    /    Dobór pieca','Kabina olchowa 2100 × 1300 × 2140, wewnątrz 1900 × 1100 × 2020. Kubatura netto 4,22 m³. Szyba 690 × 1880 daje po korekcie 5,78 m³. Harvia The Wall SW60E 6 kW dla 5–8 m³. Przy zwiększeniu przeszklenia ponowić dobór.'),
        ('05    /    Zabezpieczenia','Oś pieca na zachodniej ścianie. Stosować fabryczne mocowanie i odległości z instrukcji zestawu. Obrys 380 × 260 × 610. Rezerwa od kamieni do sufitu ok. 1310. Barierka i oparcie nie mogą naruszyć strefy pieca. Bez zamka na drzwiach. Potwierdzić wysunięcie króćców i montaż czujnika.'),
        ('06    /    Powietrze świeże','Czujnik i wlot na tej samej ścianie. Rozstaw poziomy 660. Nawiew kierunkowy od czujnika przy wymaganym odstępie 500. Zawór 360° niedopuszczalny w tej lokalizacji. Nie kierować na głowę ani na czujnik. Zastępuje niski otwór z W-02 po akceptacji WS.'),
        ('07    /    Bilans proponowany','Nawiew 25 i wyciąg 30 m³/h daje wywiew ok. 7,1 wymiany/h dla kubatury rzeczywistej. Transfer 5 z łazienki. Łazienka 75, łącznie pobiera z holu 80. Cały dom 505/505 m³/h (P-237). Wymaga weryfikacji sprężu centrali i rezerwy króćców.'),
        ('08    /    Materiały i odbiór','Nie podłączać gorącej gałęzi wprost do przewodu z tworzywa. Uzgodnić odcinek stalowy, izolację i dopuszczenie centrali. Test na rozgrzanej kabinie, kontrola temperatury, kierunku strugi i osuszania. W razie braku dopuszczenia wydzielić osobny wyciąg i zbilansować ponownie.'),
        ('09    /    Obsługa','W16 po suchej stronie, autonomiczne zabezpieczenia producenta. Bez startu zdalnego. Po kąpieli przewietrzyć do wyschnięcia, pozostawić otwarte drzwi. Zdejmowane ławy i stopnie, serwis wyciągu pod ławą. Sprawdzić dostęp do Sa1, temperaturę i przydatność AU07.'),
        ('10    /    Źródła','Harvia SW60E, instrukcja The Wall §3.4.2 oraz rys. 5–7. Harvia Support, wentylacja sauny i montaż czujnika. Dokładne odnośniki i warunki uruchomienia w raporcie PD11.')]:
        y=dodaj(r,478,y,t,b,342)
    assert y>60,y
    koniec(r)

def woda():
    r=rys('IS-10','Łazienka   /   woda i kanalizacja','1:20')
    for j in (0,1):
        off=j*30000
        r.pt(['01    /    ZW, CWU i powrót cyrkulacji    •    1:20','02    /    Kanalizacja KS1 i zsyp WK-01    •    1:20'][j],31,546-268*j,3.6,gr=True)
        r.rzutnia(26,288-267*j,477,249,(off+8460,-6790),20)
        wycinek(r,box(3950,-9140,12850,-4410),off,20)
        for k,a in M.items():
            if a[0]==3 and a[1] not in ('roslina','lustro'):
                g=translate(pole(a),xoff=off)
                r.wielokat(g,N)
                if k in ('A01','N2','W1','WC3','U3'):et(r,g,k,20)
        for k,w,l in sieci():
            if (not j and w.startswith('S-WOD-')) or (j and w=='S-KAN' and k in SYSTEM['odpływy']):
                r.linie(translate(l,xoff=off),w,lineweight=40)
        r.m.add_circle((off+11920,-6760),150,dxfattribs={'layer':'K-KOLIZJA'})
        r.opis('WK-01',(off+11920,-6760),20)
        if j==0:
            r.opis('S1',(4410,-8980),20)
            for x in (4410,4340,4270):r.m.add_circle((x,-8460),32,dxfattribs={'layer':'S-WOD-ZW'})
            r.tekst('próg D-2.02',(4670,-8020),2.1,20,tlo=True)
        else:
            for k,v in SYSTEM['odpływy'].items():
                a,b=v[0]
                r.m.add_circle((off+a,b),42,dxfattribs={'layer':'S-KAN'})
            r.opis('KS1',(off+11900,-5000),20)
            wy=B.d['instalacje']['piony']['KS1']['wywiewka']['pkt']
            r.linie(LineString([(off+q[0],q[1]) for q in wy[:3]]),'S-KAN',lineweight=18)
            r.m.add_circle((off+wy[-1][0],wy[-1][1]),55,dxfattribs={'layer':'S-KAN'})
            r.opis('wywiewka',(off+wy[-1][0],wy[-1][1]),20)
            r.tekst('Rezerwa pionu 1.03 / 2.03',(off+6050,-5840),2.6,20,gr=True)
            r.tekst('U3 i WC3 nad posadzką',(off+6050,-6110),2.45,20)
            r.tekst('N2, W1 i WP3 w warstwach podłogi',(off+6050,-6340),2.45,20)
    rows=[]
    for k,v in SYSTEM['odpływy'].items():
        dn=DN(k)
        l=LineString(v).length
        z=C['os_odplywu'][k]
        rows.append([k,dn,round(l),pl(l*.02,1),z,pl(z-l*.02,1),pl(3230+z-l*.02,1)])
    y=tab(r,512,548,'03    /    Spadek roboczy 2% • osie w mm, bez wymiarów kielichów','ID|DN PW|L rzutu|Spad|Start H|Przy KS1|Z budynku',[32,39,45,43,43,47,56],rows)
    y=tab(r,512,y,'04    /    Magistrala S1 • podstawa PW IS','Rura|Wymiar PW|Strumień PW|Uwagi',[47,54,66,138],[
        ['ZW','25 × 2,5','0,36 l/s','Zielony. Odejście do WC tylko ZW.'],
        ['CWU','20 × 2','0,30 l/s','Czerwony. W1, N2, U3.'],
        ['CYR','16 × 2','40,9 l/h','Fioletowy. Powrót z rejonu W1.']])
    for t,b in [('05    /    Przejście przez drzwi','Wiązka S1 z wnęki SP12a przez próg D-2.02 na zachód od Sd-1. Przejście do łazienki przez SP02 przy Y −6590, poza sauną. Unikać kucia SP01. Przewody wody nad podejściami CO w EPS. Sprawdzić izolację cieplną, akustyczną i miejsce nad łukami.'),
        ('06    /    Podejścia','Przewody pokazano osiowo z odsunięciem graficznym. W rejonie U3, WC3 i W1 wyprowadzenia na trójnikach dostępnych od strony zabudowy. W rejonie A14 rozdzielić wodę i odpływ natrysku w pionie. Zawory i rewizje utrzymać poza obrysem zsypu.'),
        ('07    /    KS1 • kontrola wysokości','U3 i WC3 idą za ścianką kolankową SP11a, na Y −4450 (P-253). U3 ma 5,8 m, dlatego DN75 i zawór napowietrzający w szafce. Pion KS1 ma odsadzkę 550 w izolacji podłogi, za ścianką idzie w górę, dalej pod krokwiami, wylot przy kalenicy, X 11960, Y −7350, 0,5 m nad połacią (P-317). Ø110 mieści się w warstwach na styk, kielichy sprawdzić. Rewizja 300 × 300 w ściance nad wanną. Osi z tabeli nie stosować jako gotowych rzędnych trójników.'),
        ('08    /    Natrysk i wanna','Dla N2 przy osi −119 i DN50 teoretyczny spód rury przy pionie wypada ok. 20 mm nad płytą. Rezerwa bez kielicha i maty. Zweryfikować odpływ liniowy, syfon i pion. W1 ze zdejmowaną rewizją, sprawdzić rzędną fabryczną. Nie nacinać stropu.'),
        ('09    /    Wstrzymane do uzgodnienia','Zsyp Ø300 na osi 11920 / −6760 zgodnej z pralnią. Otwór zatwierdza WK. Ustalić konstrukcję przejścia, zabezpieczenie klapy i dojście do koszy. Próba jednoczesnego zrzutu wody i szczelności instalacji przed zabudową. Skropliny na IS-11.')]:
        y=dodaj(r,512,y,t,b,304)
    assert y>60,y
    koniec(r)
if __name__=='__main__' and os.getenv('PD_DET','all') in ('all','ws'):
    sauna()
    woda()

def wm():
    m.pr['projekt']['data']='2026-12-28'      # P-318
    r=rys('IS-11','Wentylacja i odpływy skroplin','1:25')
    r.rzutnia(26,22,614,534,(10100,-10850),25)
    structure(r,25)
    belka(r,25)
    for k,w,l in sieci():
        if w=='S-KAN' and k in SYSTEM['skropliny']:
            r.linie(l,w,lineweight=50)
            r.opis(k+' / skropliny',l.interpolate(.62,normalized=True).coords[0] if k=='W17' else l.coords[-1],25,2.2,w)
        if w!='S-WENT-KANAL':continue
        if not k.startswith(('W-','N-')):
            r.linie(l,w,color=5 if k=='SUP-P' else 30 if k!='OKAP' else 8,lineweight=35)
            r.opis(k,l.coords[0],25,2.1,w)
            continue
        col=5 if k.startswith('N-') else 30
        r.linie(l,w,color=col,lineweight=35)
        a,b=l.coords[-1]
        r.m.add_circle((a,b),92,dxfattribs={'layer':'S-WENTYLACJA','color':col,'lineweight':35})
        r.m.add_circle((a,b),59,dxfattribs={'layer':'S-WENTYLACJA','color':col})
        q={'N-2.03S':25,'W-2.03':75}.get(k,V.get(k,{}).get('q'))
        r.opis(k+'  /  '+str(q)+' m³/h',(a,b),25,2.45,'S-WENTYLACJA',kolor=col)
    for k,a in M.items():
        if a[1] in ('sen','biurko','sauna','bieg','szafa','gk','prysznic','lustro'):
            r.wielokat(pole(a),N)
    r.pt('NAWIEW   /   Ø90',649,547,3.8,gr=True,kolor=5)
    r.pt('WYWIEW   /   Ø90 i stal',649,536,3.8,gr=True,kolor=30)
    rows=[]
    for k,w,g in sieci():
        if w!='S-WENT-KANAL' or k[:2] not in ('W-','N-'):continue
        q={'N-2.03S':25,'W-2.03':75}.get(k,V.get(k,{}).get('q'))
        rows.append([k,q,'Ø125' if k=='W-2.03' else f'{math.ceil(q/30)} × Ø90',pl(g.length/1000)])
    y=tab(r,649,520,'01     /     Osie w rzucie bez pionów','ID|m³/h|Rury|L osi m',[55,39,33,45],rows)
    for t,b in [('02    /    Zmiana W-02','Wariant A01 z osobnym nawiewem świeżym 25 i wyciągiem 30 m³/h w saunie. Wyciąg łazienki 75 m³/h. Pozostałe wartości z PW. Z 2.01 do parteru schodami nadal 70 m³/h.'),
        ('03    /    Przestrzeń techniczna','Kanały leżą w wolnej przestrzeni nad jętkami, pod kalenicą. Nie ma ich w skosie ani w wełnie. Droga ze strychu, przekroje i klapa na IS-13. Przejścia przez dach uzgodnić z WK. Nie ciąć elementów więźby.'),
        ('04    /    Centrala','Q600 ERV w 2.07, bez odpływu skroplin. Wywiew sauny w stali do miejsca o potwierdzonej temperaturze. Wymaga zgody producenta centrali. Zweryfikować 505 m³/h przy rzeczywistych oporach, tłumiki, czerpnię i wyrzutnię.'),
        ('05    /    Skrzynki','Cztery zestawy ComfoWell 520 z tłumikami. W strychu WP, NP i WG dla parteru, IS-12. Nad sufitem holu NG dla poddasza, IS-13.'),
        ('06    /    Split W17','W bruździe SP07 do podłogi 2.05, dalej w ociepleniu do ściany wschodniej przy Y −10025. PVC 32, spadek co najmniej 1 %, wylot nad opaską żwirową. Szczegóły na IS-K2 i IS-K3.'),
        ('07    /    Odbiór','Próba wodna odpływu W17, regulacja anemostatów przy zamkniętych drzwiach, odczyt na każdej gałęzi, pomiar hałasu i temperatury pod ławą. Odbiornik skroplin W17 potwierdzić przed montażem.')]:
        y=dodaj(r,649,y,t,b,172)
    assert y>60,y
    koniec(r)
if __name__=='__main__' and os.getenv('PD_DET','all') in ('all','wm'):wm()
