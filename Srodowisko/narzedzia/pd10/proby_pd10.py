"""Przejście osoby po podłodze i wstępna fotometria w strefach."""
from punkty_pd10 import *
reg=yaml.safe_load((ROOT/'Srodowisko/dane/wymagania.yaml').read_text('utf8'))['poddasze_pd10']

def proby():
    # Test spójności pola konfiguracji środka osoby. Punkty już po przekroczeniu progu.
    # Użytkownik przy szafce lub biurku reprezentowany przez zajęty mebel / koło.
    przypadki=[
        (1,'Noc z 2.02 do łazienki przy otwartych drzwiach',(4620,-8960),(10700,-8960),[box(10132,-9354,10178,-8574)]),
        (7,'Strych przy otwartych drzwiach szafy RP1',(4630,-11380),(8700,-11870),[box(6097,-11637,6103,-11112),box(7147,-11637,7153,-11112)]),
        (1,'Z siedziska do 2.05, osoba na podeście',(4000,-9620),(13000,-9470),[Point(5200,-9030).buffer(300)]),
        (2,'Od drzwi do łóżka z zajętym biurkiem',(4640,-7900),(6700,-6810),[Point(3980,-6085).buffer(300)]),
        (2,'Po papier przy otwartych szufladach',(4640,-7900),(4740,-5990),[box(3540,-5590,5170,-5170)]),
        (3,'Do wrzutu, gdy ktoś wychodzi z wanny',(10560,-7890),(11200,-6660),[Point(11155,-5760).buffer(260)]),
        (3,'Poranek przy zajętej umywalce do WC',(10560,-7890),(9120,-5850),[Point(8760,-6390).buffer(300)]),
        (3,'Do wrzutu gdy ktoś wychodzi z sauny',(10560,-7890),(11200,-6660),[Point(9400,-6520).buffer(300)]),
        (4,'Do łóżka przy zajętym biurku',(12980,-7880),(13200,-6810),[Point(16335,-6115).buffer(300)]),
        (4,'Do modeli przy otwartej szafie',(12980,-7880),(15520,-5970),[box(13720,-8120,15400,-7560)]),
        (5,'Do M02 obok otwartego skrzydła',(14100,-9500),(16110,-9330),[box(13655,-9060,14435,-9016)]),
        (5,'Od drzwi do poduszki, fotel zajęty',(14100,-9500),(14500,-10700),[Point(16345,-10785).buffer(300)]),
        (6,'Do pasa za bieżnią T01',(12300,-11350),(12865,-14650),[]),
        (6,'Do strefy ćwiczeń przed lustrem i ATX',(12300,-11350),(14350,-13800),[]),
        (6,'Do piłkarzyków T05 (strona południowa)',(12300,-11350),(11565,-15250),[]),
        (7,'Filtry Q600, dostęp od wschodu',(4630,-11380),(4500,-11420),[]),
        (6,'Do W17 od wejścia',(12300,-11350),(12300,-12300),[]),
        (7,'Do CO03, przed regałem',(4630,-11380),(8700,-11870),[])]
    for i,opis,start,end,przeszkody in przypadki:
        g=rooms[i].difference(unary_union(przeszkody+[pole(a) for a in M.values() if a[0]==i and a[1] not in ('dywan','mata','lustro','ekran')]))
        g=g.difference(unary_union([box(x,y,u,v) for k,(x,y,z,u,v,h) in Y['technika'].items() if i==7]+[box(2785,-13035,4136,-10947)]*(i==7)))      # P-252: ściana-szafa rekuperacji
        def test(r):
            return any(a.covers(Point(*start)) and a.covers(Point(*end)) for a in wiel(g.buffer(-r)))
        szer=max([w for w in range(400,1301,10) if test(w/2)],default=0)
        yield [room(i),opis,str(start),str(end),szer,'OK' if szer>=reg['promien_osoby']*2 else 'BŁĄD']

def swiatlo():
    # Model punktowy cos^n (pełny kąt w połowie światłości), bez odbić, MF=0.8.
    # Kolumna z lampą zadaniową służy wyłącznie do doboru wymaganego strumienia.
    for i in rooms:
        testy=[('pole użytkowe',Y['strefy'][i],0)]
        if i in (2,4,5):
            k={2:'D03',4:'C03',5:'M04'}[i]
            x,y,u,v=pole(M[k]).bounds
            xx=(x+u)/2
            yy=y+720 if i==2 else v-720
            testy.append(('nauka',[xx-260,yy-390,xx+260,yy+390],740))
        if i==3:testy.append(('U3',[7900,-6550,8290,-6050],870))
        for naz,(x,y,u,v),h in testy:
            xx,yy=np.meshgrid(np.linspace(x,u,11),np.linspace(y,v,11))
            e=np.zeros_like(xx)
            def dodaj(flux,angle,px,py,H):
                n=-math.log(2)/math.log(math.cos(math.radians(angle/2)))
                dist=((xx-px)**2+(yy-py)**2+H**2)**.5
                return .8*(n+1)*flux/(2*math.pi)*(H/dist)**(n+1)/(dist/1000)**2
            for k,gl in glowice.items():
                if pts[k][0]!=i:continue
                for px,py in gl:
                    e+=dodaj(L[k][0]/len(gl),60 if i in (2,4,5,6) else 100,px,py,pts[k][4]-h-(180 if i in (2,4,5,6) else 30))
            zad=e.copy()
            if naz=='nauka':zad+=dodaj(1100,100,(x+u)/2,(y+v)/2,500)
            row=[room(i),naz,h,round(e.mean()),round(e.min()),round(e.min()/e.mean(),2)]
            if naz=='nauka':
                wysoko=e+dodaj(1100,100,(x+u)/2,(y+v)/2,750)
                for wariant in (zad,wysoko):
                    row.extend([round(wariant.mean()),round(wariant.min()),round(wariant.min()/wariant.mean(),2)])
            else:
                row.extend([None]*6)
            yield row
