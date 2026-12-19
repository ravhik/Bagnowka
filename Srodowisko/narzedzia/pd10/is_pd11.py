"""Wydanie sanitarne PD11. Uruchom przez buduj.py is_pd11."""
from rys_pd import *
from san_pd10 import trasy,SYSTEM
import obieg as co
from shapely.ops import substring
from shapely.affinity import scale,translate
from copy import copy
from pathlib import Path
C=co.C
tr=co.zbuduj()
h=co.hydraulika(tr)
qa=co.kontrole(tr,h)
assert all(row[-1]=='OK' for row in qa)
m=copy(m)
m.pr={**m.pr,'projekt':dict(m.pr['projekt'],rewizja='PD11')}
ZAS,POW,DYL='S-CO-ZAS','S-CO-POW','S-CO-DYL'
def xy(g,off=0):return translate(scale(g,1,-1,origin=(0,0)),xoff=off)
def pl(v,d=2):return f'{v:.{d}f}'.replace('.',',')
def rys(n,t,s):
    return Rys('A1',n,t,'PODDASZE     /     PD11     •     od 1/A w mm     /     rzędne od ±0,00 domu     /     góra rzutu wg PW K-3','Instalacje sanitarne',s,m,'Uzgodnienia — nie do montażu')
def dodaj(r,x,y,title,txt,w=286):
    r.pt(title,x,y,3.55,gr=True)
    return r.pakapit(txt,x,y-5,w,h=2.85,inter=1.68)-13
def tab(r,x,y,title,kol,widths,rows):
    return r.tabela(x,y,list(zip(kol.split('|'),widths)),rows,h=2.60,pad=2.,tytul=title)-15
def koniec(r):
    print(r.zapisz(),flush=True)
def et(r,g,s,k=20,w='X-OPISY',a=2.4):
    r.tekst(s,g.centroid.coords[0],a,k,w=w,gr=True,tlo=True)
def lin(r,g,w,off=0,lw=30):
    if not g.is_empty:r.linie(xy(g,off),w,lineweight=lw)
def belka(r,sk=20,off=0):
    b=xy(box(*C['nadciag']),off)
    r.wypelnij(b,(255,220,186))
    r.wielokat(b,'K-KOLIZJA')
    et(r,b,'POZ-0.1    /    +3,20    •    BEZ RUR',sk)
    r.wielokat(xy(box(*C['obwiednia_K18']).buffer(100,join_style=2),off),DYL)
def granice(r,i):
    if i==1:r.linia((8160,-9630),(8160,-10797),DYL,lineweight=50)
    if i==6:
        r.linia((10125,-13200),(16790,-13200),DYL,lineweight=50)
        r.linia((10125,-13440),(16790,-13440),DYL,lineweight=50)
    for o in B.otwory.values():
        if o['kond']!=1 or 'skrzydlo' not in o or (i!=1 and o['pom']!=room(i)):continue
        x,y,u,v=o['rect']
        r.linia((x,(y+v)/2),(u,(y+v)/2),DYL) if u-x>v-y else r.linia(((x+u)/2,y),((x+u)/2,v),DYL)
def opis_pom(r,i,g,sk):
    for k,a in M.items():
        if a[0]!=i or a[1] in ('dywan','noc','roslina'):continue
        b=pole(a)
        if k=='T04':b=translate(b,xoff=C['T04_dx'])
        r.wielokat(b,N)
    if i==6:
        for key,label in [('RP1_propozycja','RP1*'),('serwis','SERWIS')]:
            b=xy(box(*C[key]))
            r.wielokat(b,'K-STREFA')
            et(r,b,label,sk,a=1.9)
        b=translate(pole(M['T04']),xoff=120)
        et(r,b,'T04*',sk)
        belka(r,sk)
    if i==3:
        for k,pos in [('TP06*',C['TP06_propozycja']),('WK-01',[11920,6760])]:
            x,s=pos
            r.m.add_circle((x,-s),150 if k=='WK-01' else 24,dxfattribs={'layer':'K-KOLIZJA'})
            r.opis(k,(x,-s),sk,2.1,'K-KOLIZJA')
        r.tekst('A01  /  IS-09',(8860,-7500),2.6,sk,gr=True,tlo=True)
    granice(r,i)
def pole_grz(r,k,sk):
    z,a,p=tr[k]
    cut=a.length/2
    if k=='01':cut=a.project(Point(8160,10540))
    if k=='13':cut=a.project(Point(11600,11060))
    for j,l in enumerate([substring(a,0,cut),substring(a,cut,a.length)]):lin(r,l,[ZAS,POW][j],lw=32)
    for j,b in enumerate([z,p]):
        x,s=b.coords[-1]
        r.m.add_circle((x,-s),29,dxfattribs={'layer':[ZAS,POW][j]})
    for n,v in C['pola'].items():
        if n[:2]==k:
            g=xy(LineString(co.spirala(*v))).envelope
            et(r,g,'CO03.'+n,sk,a=2.55)
def sieci():
    for k,w,l in trasy():
        if w.startswith('S-WOD-') or k in C['wentylacja']:continue
        yield k,w,l
    for k,points in C['wentylacja'].items():
        yield k,'S-WENT-KANAL',xy(LineString(points))
    for k,points in C['woda'].items():
        l=xy(LineString(points))
        yield k,'S-WOD-ZW',l
        if k!='WC3':
            cw=l.offset_curve(70)
            if k=='U3':cw=LineString([(7910,-6230),*cw.coords])
            if k=='W1':cw=LineString([(10400,-4860),*cw.coords])
            yield k,'S-WOD-CWU',cw
        if k=='magistrala':yield k,'S-WOD-CYR',l.offset_curve(140)

def mini(r,off,x0,tyt,i,san=False):
    for j,b in rooms.items():
        r.linie(translate(b.boundary,xoff=off),'A-SCIANA-PRZEKROJ')
    if not san:
        for k,(z,a,p) in tr.items():
            for g,w in [(z,ZAS),(p,POW)]:lin(r,g,w if co.numer(k)==i else N,off,30 if co.numer(k)==i else 9)
            if co.numer(k)==i:
                for v in co.pole(k):r.wielokat(xy(LineString(co.spirala(*v)).envelope,off),DYL)
        r.wielokat(xy(box(*C['nadciag']),off),'K-KOLIZJA')
        r.tekst('CO03',(off+8100,-12300),2.3,100,tlo=True)
    else:
        for k,w,l in sieci():
            r.linie(translate(l,xoff=off),w)
            if w=='S-WENT-KANAL' and k.startswith(('N-','W-')):
                a,b=l.coords[-1]
                r.m.add_circle((off+a,b),112,dxfattribs={'layer':'S-WENTYLACJA'})
    r.rzutnia(x0,23,214,158,(off+10100,-10800),100)
    r.pt(tyt,x0,190,3.1,gr=True)
lok={
1:'Rozdzielenie jastrychu przy X 8160. Dwa ślimaki szeregowe, jedno przejście mostka Y −10540 w tulei. Obejście otworu schodowego od południa. Nie kotwić balustrady po stronie rur. W holu przyjęto zachowawczo R = 0,10.',
2:'Szafa D02 i powrót blatu D04 wyłączone. Podejścia na wschód od słupa przy drzwiach. Przed wylewką potwierdzić rozstaw ościeży i położenie stopy słupa. Nie mocować ogranicznika drzwi w polu grzejnym.',
3:'W1, WC3, U3, sauna, N2 i zsyp poza polem. TP06* do korekty na X 10480, Y −6660 w rurce wymiennej. CO03.06 ścienna wstrzymana. W14 ma pokryć brakującą moc po zatwierdzeniu położenia. Bez chłodzenia. Sauna na IS-09, przybory na IS-10.',
4:'Trasy przez D-2.04. Para .08 w dolnej warstwie pod polem .07. Omijać SP06 i kotwy C02. Przeliczyć straty po ostatecznej decyzji o oknie O10c. Zachować wolną strefę pod montaż regału.',
5:'Rury wchodzą przez D-2.05, bez przebić przez SP06. Zostawić całe pole M06 przy Sd-2 i wnękę M02 bez rury grzejnej. Nie prowadzić odgałęzienia pod słupem.',
6:'Pętle .11 i .12 tylko od wschodu za Poz-0.1. .13a i .13b połączone wzdłuż SP09. Bez trasy pod T04 w obu położeniach. RP1* i T04* to warianty do zgody, szczegóły na IS-08. Wymaga posadzki o łącznym R do 0,08 m²K/W.',
7:'CO03 po stronie technicznej, zachowana ściana SP10. Rezerwa G03 i Q600. Zdemontowanie kolizyjnych elementów nie może być warunkiem serwisu. Obecne RP1 tylko jako odniesienie, wariant na IS-08. .14 wyłącznie ogrzewanie.'}
def pokoj(i):
    sk=25 if i in (1,6) else 20
    r=rys('IS-'+room(i),pokoje[i]['nazwa']+'   /   CO03 i instalacje',f'1:{sk} + 1:100')
    x,y,u,v=rooms[i].bounds
    g=rooms[i].buffer(300,join_style=2)
    r.pt('01     /     Pole grzejne i podejścia     •     1:'+str(sk),30,548,3.5,gr=True)
    r.podzialka(394,545,sk,2)
    r.rzutnia(26,202,496,333,((x+u)/2,(y+v)/2),sk)
    structure(r,sk,i)
    for a in B.sciany.values():
        if a['kond']==1:
            for rect in a['rdzen']:
                b=box(*rect).intersection(g)
                if b.area:r.kreskuj(b,'MUR',sk)
    opis_pom(r,i,g,sk)
    kl=[k for k in tr if co.numer(k)==i]
    for k in kl:
        z,a,p=tr[k]
        for b,w in [(z,ZAS),(p,POW)]:r.linie(xy(b).intersection(g),w,lineweight=18)
        pole_grz(r,k,sk)
    for j,(b,c) in enumerate([(x,u),(y,v)]):
        q=[b,c]
        for k in kl:
            for t in co.pole(k):
                bb=xy(LineString(co.spirala(*t))).bounds
                q.extend([bb[j],bb[j+2]])
        cuts=[b]
        for vv in sorted(q):
            if vv-cuts[-1]>sk*7 and c-vv>sk*7:cuts.append(vv)
        for mm,dist in [(cuts+[c],400),([b,c],610)]:
            r.wymiary(mm,v+dist if j==0 else x-dist,sk,'xy'[j],v if not j else x,j='mm')
    mini(r,30000,31,'02    /    Trasy do rozdzielacza    •    1:100',i)
    mini(r,60000,275,'03    /    Woda i powietrze    •    1:100',i,True)
    xx=527
    z=tab(r,xx,548,'04    /    Długości geometryczne i przepływy w stanie otwartym','CO03|T mm|Z m|Pole m|P m|Razem m|ΔT K|l/min|Δp kPa',[27,40,30,34,30,39,26,28,38],
        [[k,h[k]['T'],*[pl(h[k][n]) for n in ('Lz','Ls','Lp','L')],h[k]['dt'],pl(h[k]['lpm']),pl(h[k]['op'])]for k in kl])
    z=tab(r,xx,z,'05    /    Osie skrajne i wejścia do pól w mm','Pole|X min|Y min|X maks.|Y maks.|Z • X / Y|P • X / Y',[26,33,33,35,34,65,66],
        [[n,*map(int,xy(LineString(co.spirala(*t))).bounds),*[f'{int(a)} / {int(-b)}' for a,b in (co.spirala(*t)[0],co.spirala(*t)[-1])]]for n,t in C['pola'].items() if n[:2] in kl])
    if i in (1,6):z=dodaj(r,xx,z,'Układ szeregowy','W polu b kierunek przepływu jest odwrotny względem tabeli osi. Odcinek od końca a do końca b łączy oba ślimaki. Wspólna regulacja jednym przepływomierzem.')
    bil=list(co.bilans(h))[i-1]
    z=tab(r,xx,z,'06    /    Bilans obliczeniowy • parametry robocze, przyjęte obciążenie wg OZC PW','OZC W|Pole m²|Moc W|Brak W|l/h|Chłód W|Razem m',[41,41,41,40,42,44,43],[[pl(v,1 if j!=1 else 2) for j,v in enumerate(bil[1:8])]])
    z=dodaj(r,xx,z,'Warunki lokalne',lok[i])
    vs=[[k,*a['xy'],a['q'],a['rury']]for k,a in V.items() if int(k[5])==i]
    if i==3:
        vs=[]
        for k,key,cnt in [('N-2.03S*','doplyw',1),('W-2.03S*','wyciag',1),('W-2.03*','lazienka',3)]:
            a=C['sauna'][key]
            vs.append([k,a[0],-a[1],a[3],cnt])
    if vs:
        z=tab(r,xx,z,'07    /    Wentylacja • zawory i gałęzie zgodnie z W-02 po korekcie osi','ID|X|Y|m³/h|Liczba Ø90',[68,57,57,45,65],vs)
    for t,b in [('Odczyt','Czerwona linia przedstawia część od zasilania, niebieska od powrotu. Obie tworzą jeden ciąg bez złącz w posadzce. Cienkie dojścia w EPS, grubsza spirala w jastrychu. Inne pary tranzytowe na IS-00. Wymiary od osi 1/A.'),
                ('Wykonanie po uzgodnieniu','PE-Xa 16 × 2. Łuki osi R82, rozstaw bazowy T z korektą na nawrotach. Długość całkowita zawiera 1,60 m na pion i podłączenie. Przejścia przez dylatacje i progi w osłonach. Sprawdzić warstwy, oznaczyć strefy bez wiercenia.'),
                ('Nastawy','Zasilanie 36°C. Δp obejmuje rurę z założonym dodatkiem miejscowym 20%. Nastawy zaworów i rozdzielacza w tabelach PD11. Ogrzewanie oraz chłodzenie wymagają oddzielnych nastaw i blokady kondensacji.'),
                ('Przed zakryciem','Uzgodnić przepusty w SP08 i SP10, poziomy krzyżowania oraz rozkład szczelin z wykonawcą jastrychu. Próba szczelności i zdjęcia z miarą przed wylaniem. Podstawa PW K-2, K-18, CO-02 i pomieszczenia PD10.')]:
        z=dodaj(r,xx,z,t,b)
    assert z>62,z
    koniec(r)
if __name__=='__main__':
    for i in range(1,8):
        if os.getenv('PD_DET','all') in ('all',str(i)):pokoj(i)
