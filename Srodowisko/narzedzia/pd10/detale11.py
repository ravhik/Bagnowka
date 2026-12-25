"""Rozwinięcia i plany zbiorcze do rewizji sanitarnej."""
from is_pd11 import *
def tranzyt():
    r=rys('IS-00','CO03   /   zasilanie i powrót w EPS','1:25')
    r.rzutnia(26,22,614,534,(10100,-10850),25)
    structure(r,25)
    belka(r,25)
    for k,color in [('Z',30),('P',155)]:
        r.lam([(x,-s) for x,s in C['magistrale_co'][k]],ZAS if k=='Z' else POW,color=color,lineweight=60)
    r.tekst('S1',(3010,-8560),2.3,25,gr=True,tlo=True)
    r.tekst('2 × 26 × 3',(6820,-11170),2.2,25,gr=True,tlo=True)
    for k,(a,f,b) in tr.items():
        for v in co.pole(k):
            g=xy(LineString(co.spirala(*v))).envelope
            r.wielokat(g,N)
            et(r,g,'.'+k,25)
        for g,w,t in [(a,ZAS,'Z'),(b,POW,'P')]:
            lin(r,g,w,lw=30)
            x,s=g.coords[-1]
            r.m.add_circle((x,-s),31,dxfattribs={'layer':w})
            r.opis(k+t,(x,-s),25,2.1,w)
    r.pt('Z   /   od rozdzielacza',649,547,3.8,gr=True,kolor=1)
    r.pt('P   /   do rozdzielacza',649,536,3.8,gr=True,kolor=5)
    y=tab(r,649,520,'01     /     Podejścia PE-Xa 16 × 2','Nr|Pokój|Z m|P m|S Z|S P',[19,31,26,26,36,36],
          [[k,room(a['i']),pl(a['Lz']),pl(a['Lp']),int(tr[k][0].coords[0][1]),int(tr[k][2].coords[0][1])]for k,a in h.items()])
    for t,b in [('02    /    Oznaczenia','S = odległość od A na południe, Y = −S. W tabeli osie wyjść z szafki od strony EPS. Zachód X 9160, wschód X 9275. Rzuty pokojów IS-2.01–07 pokazują ślimaki w wyższej warstwie.'),
                ('03    /    Rozdzielacz','CO03 na SP10 od strychu. 13 pętli aktywnych, .06 jako rezerwa bez rury. Rozstaw w EPS od 35. Rozwinięcie z króćców na dwa rzędy wg szablonu dostawcy. Pozostawić dostęp do spustów.'),
                ('04    /    Przepusty','SP08 • 18 rur do holu. SP10 • 6 rur do sali. Zaprojektować przejścia systemowe wraz z podparciem przegród przed murowaniem. Szczegóły IS-08. Ściany nośne poza trasą.'),
                ('05    /    Rozdział poziomów','Rury w izolacji poniżej jastrychu. Krzyżowania ze ślimakiem dopuszczalne tylko po rozdzieleniu wysokościowym. W strefie zmiany wysokości utrzymać promienie gięcia. Nie łączyć rur w podłodze.'),
                ('06    /    Obowiązuje zakaz','Poz-0.1 i Poz-0.3 pozostają bez instalacji w posadzce. Pomarańczowy pas w sali pokazuje Poz-0.1. Obejście końca od wschodu. Zatrzymać prace przy rozbieżności z geodezją.')]:
        y=dodaj(r,649,y,t,b,172)
    y=dodaj(r,649,y,'07    /    Odcinek od S1','Grube linie, pomarańczowa i turkusowa • para 26 × 3 w górnym pasie izolacji. Odcinek pod D-2.07. Pion S1 z 1.14 we wnęce SP12a, pięć rur, otwór 320 × 250 do zgody WK. Osie łamane do rozwinięcia z kształtkami i gięciami.',172)
    assert y>63,y
    koniec(r)

def wycinek(r,b,off,sk):
    for g in rooms.values():
        r.linie(translate(g.boundary.intersection(b),xoff=off),A)
    for a in B.sciany.values():
        if a['kond']!=1:continue
        for rect in a['rdzen']:
            q=box(*rect).intersection(b)
            if q.area:r.wypelnij(translate(q,xoff=off),(111,120,119))
def serwis():
    r=rys('IS-08','Rozdzielacze i obejście nadciągu','1:20 / 1:10')
    r.pt('01   /   Zachowana SP10, szafa RP1* dostępna od wschodu    •    1:20',32,547,3.6,gr=True)
    b=box(7190,-13850,15190,-9760)
    wycinek(r,b,0,20)
    r.rzutnia(30,311,443,229,(11200,-11800),20)
    for key,id in [('CO03','CO03'),('RP1_propozycja','RP1*'),('serwis','SERWIS')]:
        g=xy(box(*C[key]))
        r.wypelnij(g,(232,241,222) if key=='serwis' else (247,221,176))
        r.wielokat(g,Z)
        r.tekst(id,g.centroid.coords[0],2.35,20,rot=90,gr=True)
    for n in ('T06','T07','T14','T17','G03'):
        q=pole(M[n]).intersection(b)
        r.wielokat(q,N)
        et(r,q,n)
    for a in (0,1000):
        x=9350-a
        r.linia((x,-10947),(x,-13035),DYL)
        r.tekst('SP10' if not a else 'wariant −1 m',(x-310,-11850),2.15,20,rot=90,tlo=True)
    r.lam([(12765-810*math.cos(j),-10917-810*math.sin(j))for j in np.linspace(0,math.pi/2,36)],'A-OTWIERANIE')
    r.linia((12765,-10917),(12765,-11727),'A-STOLARKA')
    for x in [11493,11666]:
        r.linia((x,-12920),(x,-13120),DYL)
    r.tekst('H 2100',(11666,-13040),2.15,20,rot=0,tlo=True)
    r.wymiary([11450,11700,12600,13020],-11590,20,'x',-11750,j='mm')
    r.wymiary([8350,9350],-10630,20,'x',-10932,j='mm')
    belka(r)
    r.pt('02   /   Obejście G od wschodu w warstwie technicznej    •    1:10',32,298,3.6,gr=True)
    off=30000
    r.rzutnia(29,125,441,165,(off+13850,-13220),10)
    b=box(11700,-13950,16000,-12500)
    wycinek(r,b,off,10)
    for k in ('11','12'):
        for lab,g,w in [('Z',tr[k][0],ZAS),('P',tr[k][2],POW)]:
            r.linie(translate(xy(g).intersection(b),xoff=off),w,lineweight=40)
            y=next(y for x,y in C['dojscia'][k][int(lab=='P')] if 12900<=y<=13100)
            r.tekst(k+lab,(off+12250,-y),2.1,10,w=w,tlo=True)
    beam=box(off+11800,-13440,off+13780,-13200)
    r.wypelnij(beam,(255,223,191))
    r.wielokat(beam,'K-KOLIZJA')
    et(r,beam,'24 × 40   /   +3,20',10)
    r.wielokat(box(off+13780,-13440,off+13960,-13200),DYL)
    r.wymiary([off+13780,off+13960,off+14150,off+14200],-13780,10,'x',-13440,j='mm')
    r.wymiary([-13440,-13200,-13080,-12930,-12832],off+15300,10,'y',off+14600,j='mm')
    r.tekst('11 P     X 14150',(off+14150,-13560),2,10,rot=90,tlo=True)
    r.tekst('11 Z     X 14200',(off+14200,-13560),2,10,rot=90,tlo=True)
    r.tekst('12 Z i P dalej na wschód',(off+15100,-12720),2.15,10,gr=True,tlo=True)
    y=tab(r,487,548,'03    /    Porównanie lokalizacji • H w osi obsługi','Rozwiązanie|H mm|Wniosek',[107,40,187],[
        ['RP1 w PD10','1574','2.07 przy Y −11700. Brak miejsca do pracy stojącej.'],
        ['RP1 zamiast CO03','1476','Przy Y −11870. Wzdłuż szafki na południe wysokość spada do 1158.'],
        ['SP10 o metr na zachód','1476','Ta sama połać. Przyrost powierzchni ok. 2,1 m² kosztem regału.'],
        ['RP1* przy wejściu','2235','Od X 11900, szafa boczna dostępna od wschodu. Przy licu X 11700 wysokość 2120.']])
    for t,txt in [('04    /    Zalecany wariant do decyzji','Zachować ścianę. CO03 na SP10 po stronie 2.07. RP1* w niezależnej zamykanej obudowie 1100 × 250 × 1300, dół H300, góra H1600. X 11450–11700, Y −12850…−11750. Brak wycięcia w SP08. Wariant zmienia decyzję P-93 dopiero po zgodzie inwestora i WE.'),
        ('05    /    Obsługa i bezpieczeństwo','Od czoła do osłony pionu 1320. Początek pola 23 mm za zasięgiem skrzydła. Pole próby 700 × 1100 od X 11900. Panele zdejmowane, dostęp na klucz. Bez skrzydła w przejściu, bez wiercenia w rurach. Do uzgodnienia z WE szerokość pracy, utrzymanie wyjścia, zabezpieczenie od uderzeń, chłodzenie i doprowadzenie kabli od góry.'),
        ('06    /    SP08 i SP10','SP08 na poziomie EPS w trzech grupach, osie X 7720–7870, 8100–8200 i 8500–9050. SP10 w osi Y −12060…−12260. Zakresy podają skrajne osie. Dodać obrysy osłon. Zaprojektować lokalne nadproża lub niezależny ruszt działówki nad przejściami z WK. Nie podcinać gotowych ścian.'),
        ('07    /    Poziomy wg K-2 i K-18','Strop +3,00. EPS 140, jastrych 70, wykończenie 20. Nad Poz-0.1 zostaje 30 do podłogi i tylko 10 pod okładziną. Wykluczyć tam rury i tradycyjny jastrych. Zaprojektować mostek wykończeniowy i dylatacje krawędzi z WK oraz dostawcą posadzki sportowej.'),
        ('08    /    Trasy przy osi G','Pas między SP07 i nadciągiem ma ok. 368. Cztery rury osiowo co 50, oś najbliższa nadciągu Y −13080. Przy obwiedni 32 mm na rurę zostaje 104 od betonu. Pętle .11 i .12 przechodzą przez granice pól w elastycznych osłonach. Uzgodnić położenie po pomiarze końców belki.'),
        ('09    /    T04 • przyrząd treningowy','Proponowane +120 w kierunku kalenicy. Obrys X 11365–11925, Y −16735…−15535. Do bieżni 1000. Zapas nad głowicą modelu ok. 121 zamiast 52. Sprawdzić cały skok i dobór kotew na miejscu. Bez rur w sumie obu obrysów.')]:
        y=dodaj(r,487,y,t,txt,330)
    assert y>62,y
    dodaj(r,31,109,'10    /    Osie przeprawy przez pas nadciągu','Południowe pola zasilane przez obejście wschodnie. Oś .11P X 14150 i .11Z X 14200. .12P X 16620 i .12Z X 16670. Linia kreskowa od X 13780 do X 13960 to dodatkowa rezerwa związana z długością całkowitą belki 4820 na K-18. Jej rzeczywisty zasięg sprawdzić w naturze.',436)
    dodaj(r,31,63,'11    /    Przed przykryciem','Wykonać zdjęcie z miarą oraz odnotować osie rur i krawędzie nadciągu względem 1/A. Na podstawie pomiaru uaktualnić strefy zakazu wiercenia w sali i położenie szczelin przed układaniem wykładziny.',436)
    koniec(r)

if __name__=='__main__':
    if os.getenv('PD_DET','all') in ('all','co'):tranzyt()
    if os.getenv('PD_DET','all') in ('all','co','08'):serwis()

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
        ['W-2.03',11050,-7410,2500,75,'3 × Ø90. Dobór skrzynki po sprawdzeniu hałasu.']])
    for t,b in [('04    /    Dobór pieca','Kabina olchowa 2100 × 1300 × 2140, wewnątrz 1900 × 1100 × 2020. Kubatura netto 4,22 m³. Szyba 690 × 1880 daje po korekcie 5,78 m³. Harvia The Wall SW60E 6 kW dla 5–8 m³. Przy zwiększeniu przeszklenia ponowić dobór.'),
        ('05    /    Zabezpieczenia','Oś pieca na zachodniej ścianie. Stosować fabryczne mocowanie i odległości z instrukcji zestawu. Obrys 380 × 260 × 610. Rezerwa od kamieni do sufitu ok. 1310. Barierka i oparcie nie mogą naruszyć strefy pieca. Bez zamka na drzwiach. Potwierdzić wysunięcie króćców i montaż czujnika.'),
        ('06    /    Powietrze świeże','Czujnik i wlot na tej samej ścianie. Rozstaw poziomy 660. Nawiew kierunkowy od czujnika przy wymaganym odstępie 500. Zawór 360° niedopuszczalny w tej lokalizacji. Nie kierować na głowę ani na czujnik. Zastępuje niski otwór z W-02 po akceptacji WS.'),
        ('07    /    Bilans proponowany','Nawiew 25 i wyciąg 30 m³/h daje wywiew ok. 7,1 wymiany/h dla kubatury rzeczywistej. Transfer 5 z łazienki. Łazienka 75, łącznie pobiera z holu 80. Cały dom 505/505 zamiast 480/480 m³/h. Wymaga weryfikacji sprężu centrali i rezerwy króćców.'),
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
            r.opis('S1',(4370,-8980),20)
            for x in (4370,4300,4230):r.m.add_circle((x,-8460),32,dxfattribs={'layer':'S-WOD-ZW'})
            r.tekst('próg D-2.02',(4670,-8020),2.1,20,tlo=True)
        else:
            for k,v in SYSTEM['odpływy'].items():
                a,b=v[0]
                r.m.add_circle((off+a,b),42,dxfattribs={'layer':'S-KAN'})
            r.opis('KS1',(off+11900,-5000),20)
            r.tekst('Rezerwa pionu 1.03 / 2.03',(off+6050,-5840),2.6,20,gr=True)
            r.tekst('U3 i WC3 nad posadzką',(off+6050,-6110),2.45,20)
            r.tekst('N2 i W1 w warstwach podłogi',(off+6050,-6340),2.45,20)
    rows=[]
    for k,v in SYSTEM['odpływy'].items():
        dn=next(a['dn']for a in ins['fix']if a['id']==k)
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
        ('07    /    KS1 • kontrola wysokości','U3 ma ponad 5 m do pionu. Przewidzieć DN50 po sprawdzeniu napowietrzenia i miejsca w przedściance. Oś początkowa za szufladą poniżej syfonu. WC3 za stelażem. Osi z tabeli nie stosować jako gotowych rzędnych trójników. Zestawić rzeczywiste wysokości korpusów.'),
        ('08    /    Natrysk i wanna','Dla N2 przy osi −105 i DN50 teoretyczny spód rury przy pionie wypada ok. 34 mm nad płytą. Rezerwa bez kielicha i maty. Zweryfikować odpływ liniowy, syfon i pion. W1 ze zdejmowaną rewizją, sprawdzić rzędną fabryczną. Nie nacinać stropu.'),
        ('09    /    Wstrzymane do uzgodnienia','Zsyp Ø300 na osi 11920 / −6760 zgodnej z pralnią. Otwór zatwierdza WK. Ustalić konstrukcję przejścia, zabezpieczenie klapy i dojście do koszy. Próba jednoczesnego zrzutu wody i szczelności instalacji przed zabudową. Skropliny na IS-11.')]:
        y=dodaj(r,512,y,t,b,304)
    assert y>60,y
    koniec(r)
if __name__=='__main__' and os.getenv('PD_DET','all') in ('all','ws'):
    sauna()
    woda()

def wm():
    r=rys('IS-11','Wentylacja i odpływy skroplin','1:25')
    r.rzutnia(26,22,614,534,(10100,-10850),25)
    structure(r,25)
    belka(r,25)
    for k,w,l in sieci():
        if w=='S-KAN' and k in SYSTEM['skropliny']:
            r.linie(l,w,lineweight=50)
            r.opis(k+' / skropliny',l.coords[-1],25,2.2,w)
        if w!='S-WENT-KANAL':continue
        if not k.startswith(('W-','N-')):
            r.linie(l,w,lineweight=35)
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
        rows.append([k,q,math.ceil(q/30),pl(g.length/1000)])
    y=tab(r,649,520,'01     /     Osie w rzucie bez pionów','ID|m³/h|Tory|L osi m',[55,39,33,45],rows)
    for t,b in [('02    /    Zmiana W-02','Wariant A01 z osobnym nawiewem świeżym 25 i wyciągiem 30 m³/h w saunie. Wyciąg łazienki 75 m³/h. Pozostałe wartości z PW. Z 2.01 do parteru schodami nadal 70 m³/h.'),
        ('03    /    Przestrzeń techniczna','Osie wiązek do uzgodnienia z więźbą. Rozdzielić wysokości przy skrzyżowaniach. Nie umieszczać kanałów w stropie ani pod nadciągiem. Uzgodnić przejścia przez SP01 i dach z WK. Bez podwieszeń. Nie ciąć elementów więźby.'),
        ('04    /    Centrala','Q600 w 2.07. Wywiew sauny w stali do miejsca o potwierdzonej temperaturze. Wymaga zgody producenta centrali. Zweryfikować 505 m³/h przy rzeczywistych oporach, tłumiki, czerpnię i wyrzutnię.'),
        ('05    /    Skropliny centrali','Z AHU do punktu przy X 4080 i Y −11810. Przewidzieć syfon kulowy, dostęp od strony filtrów i odbiór z przerwą powietrzną. Potwierdzić pion lub trasę do kanalizacji. Bez odpływu na posadzkę.'),
        ('06    /    Split W17','Od X 14085, Y −12832 do szachtu przy X 13100, Y −12370. Sprawdzić trasę obok komina, spadek, czyszczenie, odbiornik i dostęp do filtrów od przodu. Nie włączać do komina.'),
        ('07    /    Odbiór','Próba wodna obu odpływów, regulacja anemostatów przy zamkniętych drzwiach, odczyt na każdej gałęzi, pomiar hałasu i temperatury pod ławą. Odbiorniki skroplin wymagają potwierdzenia przed montażem.')]:
        y=dodaj(r,649,y,t,b,172)
    assert y>60,y
    koniec(r)
if __name__=='__main__' and os.getenv('PD_DET','all') in ('all','wm'):wm()
