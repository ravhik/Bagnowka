"""Kontrola poddasza. Rezerwy ergonomiczne są założeniami, nie normą."""
from san_pd10 import *
from itertools import combinations
from proby_pd10 import reg,proby,swiatlo

miary={i:[] for i in rooms}
def proba(i,n,v,opis):
    miary[i].append([n,f'{round(v)} mm',opis])
def X(k):return pole(M[k]).bounds[0]
def Y0(k):return pole(M[k]).bounds[1]
def U(k):return pole(M[k]).bounds[2]
def V0(k):return pole(M[k]).bounds[3]
proba(1,'Przejście za balustradą',Y0('H04')-rooms[1].bounds[1],'Przy poręczy bez półek. Dwie osoby idą kolejno.')
proba(1,'D-2.03 przy 90°',-8544-810-rooms[1].bounds[1],'Dojście po stronie SP09 przy otwartej łazience.')
for i,prefix in [(2,'D'),(4,'C'),(5,'M')]:
    lozko=prefix+'01'
    szafa=prefix+'02'
    krzeslo=prefix+'08'
    luz=pole(M[lozko]).distance(pole(M[szafa]))
    proba(i,'Łóżko / szafa',luz,'Najkrótszy odstęp między obrysami przy zamkniętym froncie.')
    proba(i,'Przy otwartym skrzydle',luz-max([b-a for a,b in SKRZ.get(szafa,[])] or [M[szafa][4]/nmod(szafa)]),'Pełen wysięg jednego frontu 90°. Ciąg główny omija skraj łóżka.')
    if i!=5:
        g=box(X(lozko)+450,Y0(lozko)-600,U(lozko)-500,Y0(lozko))
        proba(i,'Wysokość przy wstawaniu',minH(g,i),'Pas 600 przy dłuższym boku. Wstawać w stronę środka pokoju.')
        proba(i,'Za fotelem do ramy',X(lozko)-U(krzeslo) if i==2 else X(krzeslo)-U(lozko),'Fotel w pozycji roboczej. Zachować wolną strefę za oparciem.')
    else:
        proba(i,'Blat / osłona M06',Y0('M04')-V0('M06'),'Luz po pozostawieniu Sd-2 na miejscu.')
        proba(i,'Za fotelem do ściany',X(krzeslo)-rooms[i].bounds[0],'Pas na północ od łóżka. Nie dostawiać kontenera.')
proba(3,'Wejście między A01 i N2',X('N2')-U('A01'),'Skrzydła prysznica składane do środka, brak kolizji z wejściem.')
proba(3,'Dwie osoby • pas U3 / A06',X('A06')-U('U3')-400-600-600-600,'Po otwarciu obu mebli i odjęciu dwóch osób po 600. W osi wspólnego odcinka.')
proba(3,'Dostęp do wrzutu',X('A06')-U('A01')-600,'Po otwarciu A06. Wrzut zabezpieczony, kosz w pralni 1.03.')
proba(6,'Pole za bieżnią',box(*Y['gra']['tyl_biezni']).bounds[3]-V0('T01'),'Całą szerokość 1330 pozostawić pustą przed uruchomieniem (EN ISO 20957-6).')
proba(6,'Odstęp ATX / ściana TV',Y0('T04')-rooms[6].bounds[1],'Odsunięcie ramy ATX od ściany TV (sztanga Smitha 2100 mm od TV, czysty widok z wejścia i bieżni).')
proba(6,'Nad ATX (skos)',min(H(x,y,6)-z for c in parts['T04'] for x,y,z in c.V),'Sprawdzić montaż ATX-SRX-650 pod skosem i obciążenie stropu (380 kg).')
proba(6,'Nad drążkiem ATX',H(14400,-14600,6)-2212,'Prześwit nad drążkiem do podciągania ATX pod sufitem.')
proba(6,'Wolne przed lustrem T16',Y0('T16')-V0('T04'),'Otwarta głębokość strefy ćwiczeń między ATX a lustrem T16 (+ 2600 mm w strefie hantli).')
proba(6,'Dostęp do piłkarzyków T05',min(Y0('T05')-rooms[6].bounds[1],-12842-V0('T05')),'Swobodny dostęp graczy w strefie NW (858 mm od północy, 2505 mm od okna O9).')
RP=box(*[Y['technika']['RP1'][j] for j in (0,1,3,4)])
proba(7,'Wolne przed RP1',RP.bounds[1]-V0('G03'),'Obsługa ze strychu, do regału G03.')
proba(7,'Wysokość przed RP1',H(6625,RP.bounds[1]-400,7),'W osi 400 przed szafą. Dalej na południe niżej, dłuższa praca na siedząco.')
proba(7,'Przy otwartych drzwiach RP1',RP.bounds[1]-V0('G03')-525,'Dwa skrzydła po 525 otwarte pod kątem 90°.')
proba(7,'Wolne przed CO03',Y['technika']['CO03'][0]-U('G03'),'Praca w klęku, G03 nie zasłania szafki.')
proba(7,'Wysokość przy centrali',H(4200,-11100,7),'W osi serwisu 1000 przed frontem.')
proba(7,'Od ściany-szafy do VAC',X('VAC')-4136,'Drzwi centrali 800 otwierają się do końca, zostaje przejście.')
proba(7,'Q600 • od frontu do VAC',X('VAC')-Y['technika']['AHU'][3],'Sprawdzić wysuw filtrów i transport urządzenia z kartą producenta.')

def kontrola():
    wyniki=[]
    def dodaj(gr,id,v,minim):
        wyniki.append([gr,id,round(float(v),1),minim,'OK' if v>=minim else 'BŁĄD'])
    for k,cc in parts.items():
        i=M[k][0]
        dodaj('skos',k,min(H(x,y,i)-z for c in cc for x,y,z in c.V),0)
    for k,v in glowice.items():
        i=pts[k][0]
        for j,(x,y) in enumerate(v):
            id=k+'-'+str(j+1)
            dodaj('oprawa / sufit',id,H(x,y,i)-pts[k][4],-1)
            for k1,a in V.items():
                if a['pom']==room(i):dodaj('oprawa / wentylacja',id+' '+k1,math.dist([x,y],a['xy']),reg["oprawa_nawiew"])
            for k1,(ii,u,v,h) in suf.items():
                if i==ii and not k1.startswith('AU'):dodaj('oprawa / czujka i AP',id+' '+k1,math.dist([x,y],[u,v]),reg["oprawa_czujka"])
            for k1,a in M.items():
                if i==a[0] and a[1]=='fotel':dodaj('oprawa / fotel',id,Point(x,y).distance(pole(a).centroid),reg["oprawa_fotel"])
    R=reg['promien_anemostatu']
    for k,v in V.items():
        if k.endswith('S') or k in BOCZNE:continue
        i=int(k[5])
        x,y=v['xy']
        dodaj('anemostat / płaszczyzna',k,min(H(x+dx,y+dy,i) for dx in [-R,R] for dy in [-R,R]),Y['sufity_lokalne'][i][4] if i>5 else 2500)
        for k1,(ii,u,t,h) in suf.items():
            if k1.startswith('DET'):dodaj('dym / wentylacja',k1+' '+k,math.dist([x,y],[u,t]),reg["dym_wentylacja"])
    for k,(i,g,x,y,z,*_) in pts.items():
        if k.startswith(('GN','KL','TS','LAN','TH','PN5','W16','KN')):
            p=Point(x,y)
            ii=1 if k in ('KL14','KL18','PN5','W16') else i
            dodaj('lico ±2',k,reg['tolerancja_lica']-rooms[ii].boundary.distance(p),0)
            for n,a in M.items():
                if a[0]==ii and a[1] in ('szafa','sen','otwarte','gk','sauna','zrzut','pingpong') and z<(a[6] or 3000):
                    dodaj('osprzęt / mebel',k+' '+n,p.distance(pole(a)),40)
    for i,biurko,gn in [(2,'D03','GN36'),(4,'C03','GN39'),(5,'M04','GN41')]:
        monitor=next(c for c in parts[biurko] if c.mat=='grafit' and c.bbox()[1][2]==1210)
        a,b=monitor.bbox()
        for k,cc in sym.items():
            if pts[k][0]!=i or not (k.startswith('LAN') or k in (gn,'GN69')):continue
            u,v=cc[0].bbox()
            if pts[k][4]>700:dodaj('ramka poza ekranem',k,max(u[1]-b[1],a[1]-v[1]),50)
    for k,(i,g,x,y,z,*_) in pts.items():
        # P-256, decyzja inwestora: gniazda H 300, włączniki H 1100. Wyjątki: IP44 przy umywalce i wannie, zestaw za TV, strych techniczny
        if k.startswith('KL') or i!=7 and k.startswith(('GN','LAN','LN','PNO')) and k not in ('GN38','GN61','GN44','LAN07'):
            dodaj('wysokość osprzętu',k,-abs(z-(1100 if k.startswith('KL') else 300)),0)
        if i!=7 and k.startswith(('GN','LAN')) and z==300:
            for n,a in M.items():                           # gniazdo nie może wypaść za korpusem mebla
                if a[0]==i and a[1] in ('szafa','powrot','witryna','noc','regal','sen','hantle','talerze','siedzisko','oparcie'):dodaj('gniazdo / mebel',k+' '+n,Point(x,y).distance(pole(a)),35)
    dodaj('witryna między łóżkiem a biurkiem','C06',min(X('C06')-U('C01'),X('C03')-U('C06')),60)
    for k,n in combinations(M,2):
        if M[k][0]!=M[n][0] or {'dywan','mata'} & {M[k][1],M[n][1]} or {k,n} in ({'U3','A09'},{'T12','T22'}):continue
        dodaj('obrysy',k+' '+n,-pole(M[k]).intersection(pole(M[n])).area,0)
    import technika_t2
    for gr,co_,v,minim,ok in technika_t2.kontrole():
        wyniki.append(['strych • '+gr,co_,v,minim,'OK' if ok else 'BŁĄD'])
    for k,(x,y,z0,u,v,z1) in Y['technika'].items():
        for n,a in M.items():
            if a[0]==7 and k!='RP1':dodaj('strych • urządzenie / wyposażenie',k+' '+n,box(x,y,u,v).distance(pole(a)),100)
    for k,(i,g,x,y,z,*_) in pts.items():
        if i==7 and k not in ('PS24-RP1','ZRZUT-RP1','UP-RP1') and y>-11000:
            dodaj('RP1 / osprzęt na ścianie',k,box(6100,0,7150,1530).distance(Point(x,z)),100)
    dodaj('H03 / przejście do drzwi 2.02',"D-2.02",4160-U('H03'),400)
    dodaj('H03 / okno O8','stałe pole ponad siedziskiem',900-M['H03'][6],400)
    for k,a in M.items():
        if k!='T01' and a[1]!='mata':dodaj('pole za bieżnią',k,-pole(a).intersection(box(*Y['gra']['tyl_biezni'])).area,0)
    for n,(i,z,p,l,doj) in co.items():
        dodaj('ślimak w pokoju',n,int(rooms[i].covers(l)),1)
        for k,a in M.items():
            if i==a[0] and a[1] in ('szafa','sauna','zrzut','gk','prysznic','wanna','otwarte','stelaz','powrot','naroznik'):
                dodaj('rura / stała zabudowa',n+' '+k,l.distance(pole(a)),50)
        for nr,(ii,_,_,ll,_) in co.items():
            if nr>n and ii==i:dodaj('pola CO',n+' '+nr,l.distance(ll),100)
    for k,xy in SYSTEM['odpływy'].items():
        dodaj('odstęp osi od WK-01',k,LineString(xy).distance(Point(Y['zsyp']['os'])),250)
    return wyniki
if __name__=='__main__':
    q=kontrola()
    print(len(q),[w for w in q if w[-1]!='OK'])
    print(list(proby()))
    print(list(swiatlo()))
