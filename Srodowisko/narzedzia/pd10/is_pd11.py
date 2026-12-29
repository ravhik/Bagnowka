"""Wydanie sanitarne PD11. Uruchom przez buduj.py is_pd11."""
from rys_pd import *
from san_pd10 import trasy,SYSTEM
from shapely.affinity import scale,translate
from copy import copy
from pathlib import Path
C=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/poddasze_co_PD11.yaml').read_text('utf8'))
m=copy(m)
m.pr={**m.pr,'projekt':dict(m.pr['projekt'],rewizja='PD11 / 3',data='2026-12-26')}
DYL='S-CO-DYL'
def xy(g,off=0):return translate(scale(g,1,-1,origin=(0,0)),xoff=off)
def DN(k):return C['dn_dodatkowe'].get(k) or next(a['dn'] for a in ins['fix'] if a['id']==k)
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
    et(r,b,'POZ-0.1    /    +3,20    •    BEZ RUR W PODŁODZE',sk)
    r.wielokat(xy(box(*C['obwiednia_K18']).buffer(100,join_style=2),off),DYL)
def opis_pom(r,i,g,sk):
    for k,a in M.items():
        if a[0]!=i or a[1] in ('dywan','noc','roslina'):continue
        b=pole(a)
        if k=='T04':b=translate(b,xoff=C['T04_dx'])
        r.wielokat(b,N)
    if i==6:
        b=translate(pole(M['T04']),xoff=120)
        et(r,b,'T04*',sk)
        belka(r,sk)
    if i==3:
        for k,pos in [('TP06*',C['TP06_propozycja']),('WK-01',[11920,6760])]:
            x,s=pos
            r.m.add_circle((x,-s),150 if k=='WK-01' else 24,dxfattribs={'layer':'K-KOLIZJA'})
            r.opis(k,(x,-s),sk,2.1,'K-KOLIZJA')
        r.tekst('A01  /  IS-09',(8860,-7500),2.6,sk,gr=True,tlo=True)
def sieci():
    for k,w,l in trasy():
        if w.startswith('S-WOD-'):continue
        yield k,w,l
    for k,points in C['woda'].items():
        l=xy(LineString(points))
        yield k,'S-WOD-ZW',l
        if k!='WC3':
            cw=l.offset_curve(70)
            if k=='U3':cw=LineString([(7910,-6230),*cw.coords])
            if k=='W1':cw=LineString([(10400,-4860),*cw.coords])
            yield k,'S-WOD-CWU',cw
        if k=='magistrala':yield k,'S-WOD-CYR',l.offset_curve(140)

def mini(r,off,x0,tyt):
    for j,b in rooms.items():
        r.linie(translate(b.boundary,xoff=off),'A-SCIANA-PRZEKROJ')
    for k,w,l in sieci():
        r.linie(translate(l,xoff=off),w)
        if w=='S-WENT-KANAL' and k.startswith(('N-','W-')):
            a,b=l.coords[-1]
            r.m.add_circle((off+a,b),112,dxfattribs={'layer':'S-WENTYLACJA'})
    r.rzutnia(x0,23,458,158,(off+10100,-10800),100)
    r.pt(tyt,x0,190,3.1,gr=True)
lok={
1:'Hol nie ma nawiewnika. Powietrze z pokoi płynie przez hol do łazienki i schodami na parter. Wnęka SP12a mieści pion S1 z kotłowni, szczegóły na IS-S1. Kanały ze strychu idą tunelem w siedzisku H03, pod oknem O8, i pionem SP12a w rogu holu nad sufit, pod kalenicę. W suficie holu jest klapa 450 × 680 do skrzynki NG. Szczegóły na IS-13.',
2:'Wiązka wody od pionu S1 idzie przez zachodnią część progu D-2.02, w izolacji, poniżej rur ogrzewania. Sprawdzić przekrój nad skrzyżowaniem i miejsce przy stopie słupa Sd-1.',
3:'Sonda TP06* do korekty na X 10480, Y −6660 w rurce wymiennej. Bez grzejnika, W14 to samo gniazdo (P-265). Stelaż WC, podejścia U3, WC3 i W1 idą za ścianką SP11a. Rewizja 300 × 300 pod gresem nad wanną, X 11900, do KS1. Bez chłodzenia podłogi. Sauna na IS-09, przybory i odpływy na IS-10. WP3 to wpust podłogowy DN50 przy kabinie, z zamknięciem mechanicznym przeciw wysychaniu. Włączony do rury natrysku. Posadzka kabiny ze spadkiem do drzwi, posadzka przed kabiną ze spadkiem do wpustu. Woda do natrysku leży na płycie, pod odpływem.',
4:'W pokoju jest tylko nawiew. Strugę skierować wzdłuż sufitu ku wolnej podłodze, poza twarzą przy biurku C03.',
5:'W pokoju jest tylko nawiew, na poziomym pasie sufitu obok M02. Strugę skierować do otwartej strefy, nie w stronę poduszki. Nad sufitem biegną dwie rury nawiewu siłowni. Pod posadzką biegną rury klimatyzacji W2 i W3, trasa na IS-K2. W ich pasie nie kotwić w stropie.',
6:'Rury nawiewu idą nad sufitem 2.05 i nad pasem sufitu na H 2650. Nawiew poza osią głowy biegacza. Skropliny W17 w podłodze siłowni do elewacji wschodniej, trasa na IS-K2. T04* to propozycja przesunięcia o 120 mm na wschód.',
7:'Centrala Q600 ERV stoi na ramie przy ścianie zachodniej, przed nią 1 m wolnego. Całą rekuperację zamyka jedna ściana-szafa z drzwiami, serwis na IS-14. Trzy skrzynki ComfoWell 520 z tłumikami i kanały pokazuje IS-12, a drogę kanałów na poddasze IS-13. Rozdzielacz CO03 na SP10 i szafę RP1 pokazuje IS-08. Kanał okapu Ø200 wchodzi z kuchni przez przepust Ø220 i przechodzi pod centralą do tunelu w siedzisku holu. Magistrala CO leży tylko w izolacji podłogi: holem i tuleją pod SP08 przy X 7600. Kanały płaskie parteru schodzą przez posadzkę pod skrzynkami.'}
def pokoj(i):
    sk=25 if i in (1,6) else 20
    r=rys('IS-'+room(i),pokoje[i]['nazwa']+'   /   Woda, kanalizacja, wentylacja',f'1:{sk} + 1:100')
    x,y,u,v=rooms[i].bounds
    g=rooms[i].buffer(300,join_style=2)
    r.pt('01     /     Woda, odpływy i powietrze     •     1:'+str(sk),30,548,3.5,gr=True)
    r.podzialka(394,545,sk,2)
    r.rzutnia(26,202,496,333,((x+u)/2,(y+v)/2),sk)
    structure(r,sk,i)
    for a in B.sciany.values():
        if a['kond']==1:
            for rect in a['rdzen']:
                b=box(*rect).intersection(g)
                if b.area:r.kreskuj(b,'MUR',sk)
    opis_pom(r,i,g,sk)
    for k,w,l in sieci():
        q=l.intersection(box(x-300,y-300,u+300,v+300) if i==1 else g)
        if q.is_empty:continue
        r.linie(q,w,lineweight=30)
        a,b=l.coords[-1]
        if w=='S-WENT-KANAL' and k.startswith(('N-','W-')) and rooms[i].covers(Point(a,b)):
            for d in (83,59):r.m.add_circle((a,b),d,dxfattribs={'layer':'S-WENTYLACJA'})
            r.opis(k,(a,b),sk,2.3,'S-WENTYLACJA')
        elif w in ('S-KAN','S-WOD-ZW') and k in ('U3','WC3','W1','N2','WP3','W17','AHU') and rooms[i].covers(Point(l.coords[0] if w=='S-KAN' else (a,b))):
            r.opis(k+(' / odpływ' if w=='S-KAN' else ' / woda'),l.coords[0] if w=='S-KAN' else (a,b),sk,2.2,w)
    if i==7:
        r.opis('OKAP Ø200',(2910,-12270),sk,2.3,'S-WENT-KANAL')
        import technika_t2 as T2
        for kk,vv in T2.T['kanaly'].items():
            l=LineString([q[:2] for q in vv['pkt']]).intersection(box(2785,-13035,9275,-10947))
            r.linie(l,'S-WENT-KANAL',lineweight=60)
    for mm,dist in [([x,u],400)]:r.wymiary(mm,v+dist,sk,'x',v,j='mm')
    r.wymiary([y,v],x-400,sk,'y',x,j='mm')
    vs=[[k,*a['xy'],a['q'],a['rury']]for k,a in V.items() if int(k[5])==i]
    if i==3:
        vs=[]
        for k,key,cnt in [('N-2.03S*','doplyw',1),('W-2.03S*','wyciag',1),('W-2.03*','lazienka',3)]:
            a=C['sauna'][key]
            vs.append([k,a[0],-a[1],a[3],cnt])
    for j,t in enumerate('xy'):
        w=sorted({q[1+j] for q in vs}); l0,h0=((x,u),(y,v))[j]
        w=[q for q in w if q-l0>sk*7 and h0-q>sk*7]
        if w:r.wymiary([l0,*[q for n,q in enumerate(w) if n==0 or q-w[n-1]>sk*7],h0],(y-400) if j==0 else u+400,sk,t,y if j==0 else u,j='mm')
    mini(r,60000,31,'02    /    Woda, odpływy i powietrze na całym poddaszu    •    1:100')
    xx=527
    z=548
    if vs:z=tab(r,xx,z,'03    /    Wentylacja • zawory i gałęzie','ID|X|Y|m³/h|Liczba Ø90',[68,57,57,45,65],vs)
    if i==3:
        rows=[[k,DN(k),*q[0],round(LineString(q).length)] for k,q in SYSTEM['odpływy'].items()]
        z=tab(r,xx,z,'04    /    Odpływy do pionu KS1','ID|DN PW|X|Y|L rzutu mm',[68,57,57,57,60],rows)
    z=dodaj(r,xx,z,'Warunki lokalne',lok[i])
    for t,b in [('Ogrzewanie podłogowe','Przebieg pętli, dojścia, długości i moc pokazuje wyłącznie arkusz CO-'+room(i)+'. Tu nie ma rur ogrzewania.'),
                ('Odczyt','ZW zielona, CWU czerwona, CYR fioletowa, odpływy brązowe. Linie wentylacji to osie wiązek. Wymiary w mm od osi 1/A, H od gotowej posadzki.'),
                ('Przed wykonaniem','Sprawdzić w przekroju skrzyżowania wody, kanałów i rur ogrzewania. Bez otworów w konstrukcji bez zgody konstruktora i bez sufitów podwieszanych. Dostęp do rewizji i zaworów ma zostać wolny.'),
                ('Przed zakryciem','Próba szczelności wody, próba odpływów i zdjęcia z miarą. Regulacja przepływów powietrza przy zamkniętych drzwiach. Podstawa PW K-3, K-4, WK-02, W-02 i arkusze PD11.')]:
        z=dodaj(r,xx,z,t,b)
    assert z>62,z
    koniec(r)
if __name__=='__main__':
    for i in range(1,8):
        m.pr['projekt']['data']='2026-12-28' if i<4 else '2026-12-29' if i in (5,6) else '2026-12-26'      # P-318, P-323
        if os.getenv('PD_DET','all') in ('all',str(i)):pokoj(i)
