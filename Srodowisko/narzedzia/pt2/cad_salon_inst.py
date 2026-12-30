"""Salon 1.09 S1 • branżowe arkusze koordynacyjne A2, CADCraft 1:1, fit=false."""
from types import SimpleNamespace
from shapely.geometry import LineString, box
import petle_podlogowe as pp
import cad_salon_s1 as F
from salon_kontrola import baza, kontrola, nawiew, siatka
from salon_s1 import DATA, read

s = F.SA
dane = baza()


def podklad(kod, tytul):
    pr = read(DATA/'projekt.yaml')
    pr['projekt'].update(rewizja='S1', data='2026-12-29')
    r = F.Rys('A2', kod+'-1.09', 'Salon S1    /    '+tytul, '1.09    /    osie w mm od lic wykończonych    /    1:20',
              'Koordynacja instalacji', '1:20', SimpleNamespace(pr=pr), stadium='S1    /    do uzgodnienia')
    r.rzutnia(20,65,272,320,(11300,-14780),20)
    r.polnoc(40,40)
    r.podzialka(60,30,20,4)
    d = F.D(r)
    widok = box(8620,-17980,13980,-11580)
    F.sciany(d,widok)
    F.okna(d,widok)
    F.kominek(d,False,False)
    for k,g in s.przeszkody().items():
        if k!='kominek':
            d.poly(g,'W-MEBLE',13)
    return r,d


def ie():
    r,d = podklad('IE','oświetlenie, zasilanie i sterowanie')
    F.etykiety_punktow(d,F.punkty(d))
    F.karnisz(d,False)
    p=s.punkty()
    for k in ['N5','N6','GN85','KT08','CAM05','AP04','S3','S4']:
        x,y,_=p[k]
        lay = {'N':'E-STEROWANIE','S':'O-LED','G':'E-GNIAZDO'}.get(k[0],'T-SSWIN')
        d.circ(x,y,38,lay,30)
        dx,dy={'GN85':(160,105),'KT08':(0,-95),'CAM05':(-10,110),'AP04':(-10,110),'N5':(220,-40),'S4':(-160,0),'S3':(190,100)}.get(k,(0,100))
        d.t(x+dx,y+dy,k,1.9,lay=lay,tlo=True)
    d.dim([F.WL,p['S1a'][0],p['S1b'][0],s.e],-17870)
    d.dim([s.s,p['S1d'][1],p['DET06'][1],p['S1a'][1],p['S1c'][1],p['S1b'][1],s.komin.bounds[1]],13800,'y')
    d.dim([s.s,p['GN59'][1],p['KL24'][1],-13185],8730,'y')
    d.line((F.WL,-13185),(F.WL,-13335),'E-STEROWANIE',45)
    d.t(9820,-12700,'KL24   /   150 od rogu',2.2,b=True)
    d.t(9820,-12810,'od strony salonu',1.9)
    x0,y0,_=p['PIR03']
    d.line((x0,y0),(x0-2300,y0-2300),'T-SSWIN',25,linetype='KRESKOWA')
    d.t(12250,-13960,'PIR03   /   oś 45° na O5',1.8,rot=45,tlo=True)
    d.t(10280,-15800,'Sofia',2.1,rot=90)
    d.t(11450,-16520,'S3  /  maskownica',1.9)
    q0,q1,q2,q3=s.kominek['zabudowa'];g=s.kominek['wneka']['gl']
    d.line((q0+g,q1+g),(q2,q1+g),'O-LED',35);d.line((q0+g,q1+g),(q0+g,q3),'O-LED',35)
    d.t(13120,-15680,'S4  /  panel',1.9,rot=90)
    rows=[]
    for k in sorted(p):
        _,_,x,y,z,ster,obw,kabel,*_=dane['punkty'][k]
        if k=='KL24':
            ster='LED salonu, tabela poniżej'
        elif k=='TS08':
            ster='LS01.Z1, pętle CO01.07 i CO01.08'
        elif k=='CAM05':
            ster='SW-A PoE + SPD-ETH / VLAN 40'
        elif k=='LAN03':
            ster='SW-B, 2 porty / VLAN 20'
        rows.append((k,round(x-F.WL),round(y-s.s),z,kabel,obw,ster))
    y=r.tabela(298,385,[('ID',22),('Od W',20),('Od S',20),('Z',19),('Przewód',39),('Obwód',62),('Kanał / strefa / port',99)],
               rows,2.0,1.25,'OSIE    /    W = 9275, S = −17305, Z od ±0,00. Wartości ujemne poza licem. S4 oznacza zasilanie.')
    y=r.tabela(298,y-6,[('Klawisz',21),('Wejście lokalne',47),('Funkcja',85),('Dobór i sterowanie',128)],[
        ('KL24.1','PWM2.IN1 + IO1.DI04','S3 + S4 + S5  /  PWM2.CH1–5','Krótko całe LED salonu, długo ściemnianie, dwuklik Film. Równolegle z KL10.4'),
        ('KL10.3','IO1.DI03','S1a–S1d  /  DIM1.O1','3 × 1000 lm 36° i S1b 500 lm 20°. Długo ściemnianie, dwuklik Relaks'),
        ('LED','z tabletu osobno','S3 z S5  /  CH1–2, CH5','Karnisz 4050, 700 lm/m, 1800–4000 K'),
        ('LED','z tabletu osobno','S4  /  CH3–4','2 × 2360 za panelem, po 300 lm/m, 2700–6500 K'),
        ('KL10.5 / 6','IO1.DI18 / DI19','N5 + N6  /  otwórz i zamknij','Długo N5–N8. N5 nie zjeżdża przy otwartych drzwiach (KT08) i wietrze')],
        2.0,1.3,'KLAWISZE    /    KL24: TP1.01/142 w TR1/142, Cat.6 C416, TS08 w puszce pod klawiszem (P-333). KL10 przy wejściu z holu.')
    sceny=[]
    for nazwa,wart in s.c['oswietlenie']['sceny'].items():
        sceny.append([nazwa,*[str(round(v*100)) for v in wart],
                      *[f'{em:.0f} lx / {u:.2f}' if u is not None else 'wył.' for _,em,u,*_ in siatka(s,dane,nazwa)]])
    y=r.tabela(298,y-6,[('Scena',50),('S1 %',28),('S3 %',24),('S4 %',24),('Owal  /  Em, U0',76),('Przejście  /  Em, U0',79)],
               sceny,2.0,1.3,'NASTAWY STARTOWE    /    S1a, S1c, S1d liczone wprost, MF 0,8. S3 i S4: 25 % strumienia po odbiciu (założenie, sprawdzić w DIALux).')
    for line in [
        'S1a, S1c, S1d w jednej linii X 11120, rytm 1350 razem z J4d; natynkowe, obudowa biała, matowy czarny raster wewnątrz. CRI ≥ 95, 2700 K, przy ściemnianiu do 1800 K poza S1b. Dobór do TE po próbie migotania. Profile LED 24 V, CRI ≥ 90, diody niewidoczne z fotela i sofy.',
        'Otwór Ø36, źródło Ø12 cofnięte 40. Granica widoczności 31° od osi. Wymaga potwierdzenia na próbce i z pliku IES. Film przy zasłoniętym O5. S4 ustawić od minimum, do 10%, bez jasnego odbicia na blacie.',
        'PIR03 GREY Plus przy kominku, 300 od obudowy, patrzy na okno O5, wkład poza polem widzenia. DET06 tylko dym (TSD-1), DET14 czad (DG-1 CO) w osi KL24, H 1500 (P-291, P-299). Bez tabletu przy TV, główny panel HA1 jest na ścianie WC. TS08 pod klawiszem KL24, średnia z TS09. TH03 (CO₂) w wywiewie W-1.11. Bez kucia SW18.',
        'S5 we wnęce pod kominkiem, 2 boki, PWM2.CH5, w scenach z nastawą S3 (P-287). Zasilacz LZ-S 150 W w szafce RTV zasila S3, S4 i S5, obciążenie 95 W.']:
        y=r.pakapit(line,298,y-5,278,2.05,inter=1.5)
    print('IE koniec tekstu',y)
    r.tabela(298,126,[('Układ',43),('Czynność odbiorowa',238)],[
        ('S1','Z każdego miejsca sprawdzić brak widoku diod oraz ich odbić na wyłączonym TV. Powtórzyć na najniższej stabilnej nastawie.'),
        ('S3 / S4','Zasłona otwarta i zamknięta. Sprawdzić ciągłość światła i możliwość wymiany zasilacza.'),
        ('PIR03 / Z24','Przejść od O5 i jadalni przy odkrytym oknie, z ruchem zasłon i z rozgrzanym wkładem. Zweryfikować maskę wg DTR.'),
        ('KL24','Sprawdzić wszystkie pary wejście–wyjście przy odłączonym LAN i HA oraz po powrocie napięcia.'),
        ('RTV','Potwierdzić miejsce na wtyki za amplitunerem. Przewody sygnałowe i 230 V prowadzić oddzielnie.'),
        ('Zasilanie','Przed odbiorem pomiary ochronne, potwierdzenie obciążeń, kompatybilności ściemniaczy oraz zapasu kanałów.')],
        2.0,1.25,'ODBIÓR NA MIEJSCU    /    do wykonania po doborze sprzętu')
    return r


def petle():
    wynik={}
    for nr,x,y0,y1,strefy in [('12',9650,12690,15200,{}),('13',9350,15350,17250,{'N':(75,6),'E':(105,6)})]:
        wynik[nr]=pp.slimak(x,y0,13370,y1,150,[(x,12580)],[(x+150,12580)],strefy,mapa=lambda p:(p[0],-p[1]))
    return wynik


def osie(q):
    return q['zas']+q['zawrot'][1:]+q['pow'][::-1][1:]


def zasady():
    pet=petle()
    rury=[osie(q) for q in pet.values()]
    okna=[(o,s.s) for o in pp.okna_do_podlogi('1.09')]
    meble={k:g.bounds for k,g in s.przeszkody().items() if k!='kominek'}
    err=[t[1] for t in pp.kontrola_zasad(rury,150,meble,okna) if not t[3]]
    if any(not LineString(r).is_simple for r in rury) or LineString(rury[0]).intersects(LineString(rury[1])):
        err.append('Przecięcie rur')
    if min(q['R_min'] for q in pet.values()) < 80:
        err.append('Promień gięcia')
    return err


def is_salon():
    r,d=podklad('IS','podłoga grzewcza i nawiew')
    pet=petle()
    r.wypelnij(box(10105,-17290,12860,-16855),(255,237,211))
    wiersze=[]
    for nr,q in pet.items():
        d.pline(q['zas']+q['zawrot'][1:7],'S-CO-ZAS',30)
        d.pline(q['pow']+q['zawrot'][-2:5:-1],'S-CO-POW',30)
        for k,tag in [('zas','Z'),('pow','P')]:
            d.t(q[k][0][0],-12470,tag+nr,1.8,b=True)
        l=pp.dl(osie(q))
        wiersze.append((f'CO02.{nr}',f'{l:.2f}',f'{100-l:.2f}','150' if nr=='12' else '150 / 75 przy O5','358','LS02.Z7'))
    x,y=nawiew()['xy']
    for i in (-1,0,1):
        a,b=10600+i*150,y+i*150
        d.poly(LineString([(a,-11640),(a,b),(x-220,b)]).buffer(66,cap_style=2,join_style=2),'S-WENT-KANAL',18)
    d.poly(box(x-220,y-235,x+190,y+235),'S-WENTYLACJA',25)
    d.circ(x,y,110,'S-WENTYLACJA',35)
    d.t(x,y-340,'N-1.09   /   90 m³/h',2.1,b=True,tlo=True)
    d.t(10750,-11900,'3 × 51 × 132 nad stropem',1.9,tlo=True)
    for i,yy in enumerate([-13950,-16200]):
        d.t(11450,yy,f'CO02.{12+i}',2.5,b=True,tlo=True)
    d.t(11250,-16730,'O5    /    6 osi co 75',2.1,b=True,tlo=True)
    d.dim([F.WL,9350,9500,9650,9800],-12150)
    d.dim([F.WL,x,s.e],-17860)
    d.dim([s.s,-17250,-16875,-15350,-15200,y,-12690,-12613],13800,'y')
    y=r.tabela(298,385,[('Pętla',38),('W pokoju [m]',46),('Na oba dojścia [m]',57),('Rozstaw [mm]',57),('Cel [W]',33),('TS08',49)],
             wiersze,2.1,1.5,'PODŁOGA    /    długość od granicy z 1.10 i z powrotem. Rezerwa długości do limitu 100 m.')
    for t,txt in [
        ('01    /    Strefa O5', 'PE-Xa 16 × 2, łuki R80. Zasilanie Z13 biegnie najpierw pod okno. Sześć osi od 55 do 430 mm co 75. Przy wschodnim nawrocie rozstaw 105. Pole co 150 pod sofą, dywanem i RTV. Nie wiercić w posadzce.'),
        ('02    /    Połączenie z pralnią', 'Obie pary kończą się na rysunku przy y = −12580. Dalszy odcinek do CO02 należy uzgodnić z 1.10, 1.02 i 1.03. Do czasu ustalenia tras nie przenosić długości z PT02 na zamówienie.'),
        ('03    /    Moc i regulacja', 'OZC PW IS dla salonu 715,6 W przy −22 °C. Podział 2 × 358 W z bazy jest celem. Przy założeniu różnicy 5 K i 8% strat w dół przepływ wstępny po 1,11 l/min. Sprawdzić temperaturę drewna i opór dywanu przed zatwierdzeniem nastaw.'),
        ('04    /    Nawiew N-1.09', 'Nad stropem od strony 1.10. Trzy kanały po 30 m³/h do skrzynki z zaworem Ø125. Gabaryt skrzynki jest rezerwą. Sprawdzić przejście przy nadciągu, łuki i przebicie przed betonowaniem. Bez sufitu podwieszanego.'),
        ('05    /    Koordynacja', 'Nawiewy na X 12300, linia lamp na X 11120, odstęp ponad 1,1 m. Brak przyborów WOD-KAN. Chłodzenie pasywne tylko z kontrolą punktu rosy. Doprowadzenie powietrza do kominka Ø120 pod posadzką wymaga odrębnego detalu.'),
        ('06    /    Zakres', 'Geometria z architektura.yaml, cele i nawiew z bazy instalacji. Zmiana względem prostokątów PT02 uwzględnia pełne pole pod meblami i zagęszczenie pod przeszkleniem. Układ do sprawdzenia przez projektanta IS.')]:
        y-=13
        F.panel(r,298,y,t,278)
        y=r.pakapit(txt,298,y-10,275,2.2,inter=1.65)
    return r


if __name__=='__main__':
    err=kontrola(s,dane)+zasady()
    if err:
        raise ValueError(err)
    for r in (ie(),is_salon()):
        path=F.OUT/(r.nr+'.dxf')
        r.d.saveas(path)
        res=F.sprawdz(path)
        print(path.name,res)
        if res[0]:
            raise ValueError(res[0])
