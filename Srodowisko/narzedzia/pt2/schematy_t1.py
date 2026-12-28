"""Schematy funkcjonalne T1 w przestrzeni modelu, do wydruku A1 z CADCraft."""
from math import hypot
import cad_t1 as d
from bilans_t1 import LOADS, elec
from bagnowka.cad import Rys, szer

S=d.S
dark=d.black
red=(178,67,43)
navy=(23,101,151)
aqua=(29,119,107)
gold=(154,97,26)
violet=(97,72,131)
grey=(94,109,119)
tints={red:(252,234,228),navy:(225,239,250),aqua:(220,242,235),gold:(251,239,212),
       violet:(239,235,248),grey:(235,238,240)}
layer='X-OPISY'
LA,LB,LP=(LOADS[k][0] for k in ('SW-A','SW-B','PP'))


def begin(name,title,branch):
    d.pr['projekt'].update(data=d.DATA.get(name,'2026-12-26'))
    d.r=Rys('A1',name,title,'1.14   /   przepływy i połączenia funkcjonalne   •   identyfikatory wg rev2 i T5   •   wielkości urządzeń wg rzutów',
            branch,'schemat',d.SimpleNamespace(pr=d.pr),'T5 (Opcja A) • zatwierdzony')
    d.r.rzutnia(28,78,795,480,(425.5*S,318*S),S)


def line(a,b,c,arrow=False):
    x,y=[t*S for t in a]
    X,Y=[t*S for t in b]
    d.r.m.add_line((x,y),(X,Y),dxfattribs={'layer':layer,'lineweight':45,'linetype':'Continuous'}).rgb=c
    if arrow:
        u=(X-x)/hypot(X-x,Y-y)*S
        v=(Y-y)/hypot(X-x,Y-y)*S
        d.r.m.add_solid([(X,Y),(X-4*u+1.6*v,Y-4*v-1.6*u),(X-4*u-1.6*v,Y-4*v+1.6*u)],
                        dxfattribs={'layer':layer}).rgb=c


def note(x,y,string,col=dark,h=2.8,strong=False,align='MC'):
    d.r.tekst(string,(x*S,y*S),h,S,align,layer,gr=strong).rgb=col


def group(x,y,width,title,sub,colour):
    g=d.box((x-width/2)*S,(y-12.5)*S,(x+width/2)*S,(y+12.5)*S)
    d.r.wypelnij(g,tints[colour],w=layer)
    p=list(g.exterior.coords)
    for a,b in zip(p,p[1:]):
        d.r.m.add_line(a,b,dxfattribs={'layer':layer,'lineweight':30,'linetype':'Continuous'}).rgb=colour
    h=min(3.35,(width-8)/szer(title,1,True))
    q=min(2.68,(width-8)/szer(sub,1))
    if min(h,q)<2.1:raise ValueError((title,sub,h,q))
    note(x,y+3.4,title,colour,h,True)
    note(x,y-4.1,sub,dark,q)


def row(i,title,items,colour,lay,links='',back=False):
    global layer
    layer=lay
    y=517-i*57.2
    note(32,y+21,f'{i+1:02}    '+title,colour,3.55,True,'ML')
    labels=links.split('|') if links else ['']*(len(items)-1)
    assert len(labels)==len(items)-1,(title,labels)
    gap=34
    n=len(items)
    w=(786-gap*(n-1))/n
    for j,item in enumerate(items):
        x=32+w/2+(w+gap)*j
        a,b=item.split(' / ',1)
        group(x,y,w,a,b,colour)
        if j==n-1 or labels[j]=='x':continue
        X=x+w/2
        k=4.5 if back else 0
        line((X,y+k),(X+gap,y+k),colour,True)
        if back:line((X+gap,y-k),(X,y-k),navy,True)
        if labels[j]:note(X+gap/2,y+k+4.4,labels[j],grey,2.4,True)


def finish(notes):
    for i,(tag,t) in enumerate(notes):
        d.title(32+201*i,89,tag,185)
        d.paragraph(32+201*i,80,t,184,2.65)
    d.end()


def hydraulic():
    begin('IS2-1.14','Technologia maszynowni   /   przepływy','Sanitarne')
    row(0,'Dolne źródło   /   każdy odwiert rozdzielony do SOL, napełnianie i kontrola przepływów w 1.14',[
        'SG1 • SG2 • SG3 / 3 × U PE100-RC 40×3,7 • E6',
        'SOL-IN / 6 szczelnych przejść, bez łączeń',
        'SOL / każda para odcinana i regulowana',
        'DZ-F / płukanie, filtr, odpowietrzanie',
        'Grupa bezpieczeństwa / NW-DZ 50 l, manometr, ZB 3 bar',
        'S1156-13 / XL6 wejście • XL7 wyjście'],aqua,'S-SOL','3 × 100 m|6 × PE40|0,67 l/s|T i p|DZ1 / DZ2',True)
    row(1,'Ogrzewanie   /   sprzęgło czterokróćcowe, własna pompa jednostki i pompa instalacji rozdzielone hydraulicznie',[
        'PC • XL1 / zasilanie obiegu grzewczego',
        'Ochrona CO / ZB 2,5 bar, T, p, powietrze',
        'BUF • UKV 60 l / ścienny bufor powrotny (bez K-19)',
        'P1 / Δp-c • 1,6 m³/h przy 3,8 m',
        'Rozdział / równoważenie, odcięcia, pomiar',
        'CO01 + CO02 + CO03 / 8 + 9 + 13 czynnych pętli'],red,'S-CO-ZAS','CO-Z|pierwotny|wtórny|32×3|26×3')
    row(2,'Powrót CO   /   ochrona wymiennika i wspólny powrót wężownicy, ciśnienia sprawdzić przed rozruchem',[
        'CO01, CO02, CO03 / powrót z pomieszczeń',
        'Zbiór powrotów / pomiar, spust, wyrównanie',
        'BUF • UKV 60 l / szeregowy na powrocie CO',
        'Powrót pierwotny / NW-CO 25 l przy obiegu PC',
        'Węzeł XL2 / powrót CWU, filtr magnetyczny',
        'PC • XL2 / obieg zamknięty wody'],navy,'S-CO-POW','26×3|32×3|CO-P|trójnik|28')
    row(3,'Priorytet wody użytkowej   /   obieg ładowania, bez mieszania wody grzewczej i użytkowej',[
        'PC • XL9 / zawór przełączający PC',
        'Przewód ładowania / zawory serwisowe i odgazowanie',
        'ZAS • wężownica / 400 l INOX, wężownica 4,5 m²',
        'Powrót ładowania / czujnik zasobnika do sterownika PC',
        'Węzeł XL2 / wpięcie zgodnie z DTR'],red,'S-CO-ZAS','28|ZAS-Z|ZAS-P|XL2')
    row(4,'Chłodzenie pasywne   /   dwa obiegi rozdzielone wymiennikiem, kierunki i armatura przełączająca według DTR modułu',[
        'SOL • gałąź chłodu / przepływ przez sondy',
        'NIBE PCM S40 / moduł chłodu pasywnego nad PC',
        'HX • wymiennik / w module PCM S40, izolacja paroszcz.',
        'Obieg CO / mieszanie, pompa, zawór przełącz.',
        'Obieg chłodu / czujnik zasilania i kontrola rosy',
        'Tylko uprawnione pętle / blokady stref bez chłodu'],aqua,'S-CO-POW','solanka|solanka|woda|T min.|RH',True)
    row(5,'Woda zimna   /   dostęp do wodomierza, ręczne odcięcie, zamknięcie W7 niezależne od HA i Internetu',[
        'Wejście WM / szczelna osłona, zawór główny',
        'Konsola / wodomierz z impulsem, odcięcie',
        'Ochrona zwrotna / EA wg PW, sprawdzić kategorię',
        'W7 / napęd, dwie krańcówki, ręczny',
        'WM-OG + 2×10" / podlicznik ogrodu, filtry 20µm+CARBON',
        'ZM • obejście / zasilanie ZW domu i ZAS'],navy,'S-WOD-ZW','ZW|impuls|Z49|0,92 l/s|do ZM')
    row(6,'Woda ciepła   /   rozbiór oraz dwa powroty cyrkulacji z równoważeniem, higiena i ochrona przed poparzeniem do uzgodnienia',[
        'ZW za ZM / zawory serwisowe i zwrotny',
        'Grupa CWU / NW-W 25 l, ZB 6 bar, odpływ',
        'ZAS • woda pitna / czujniki, króciec CYR, rewizja',
        'Ochrona temperatury / mieszanie i kontrola higieny',
        'Punkty poboru / CYR-E i CYR-S1 z regulacją',
        'Powrót CYR do ZAS / pompa GN30 i zwrotny'],red,'S-WOD-CWU','ZW|bez odcięcia|CWU|sieć|CYR')
    row(7,'Rozdział odbiorów i odpływów   /   te pola opisują odrębne instalacje',[
        'OGR • ZS1 / linia sezonowa z odwodnieniem',
        'DOL • ZD / przerwa powietrzna przy zbiorniku',
        'Odprowadzenia / widoczne przerwy, syfon i rewizja',
        'WP2 • DN50 / posadzka 1%, KB w gruncie 2%',
        'Solanka / osobna retencja, bez zrzutu do KB'],grey,'S-KAN','x|x|x|x')
    finish([('01    Zasady odczytu','Schemat funkcjonalny. Strzałki pokazują przepływ. W wierszu 05 przez przegrodę HX przepływa tylko energia.'),
            ('02    Bezpieczeństwo','Między zabezpieczanym zładem a jego zaworem bezpieczeństwa nie instalować odcięcia. Ustalić parametry zabezpieczeń z WS.'),
            ('03    Chłód','Zasilanie co najmniej 18°C i 2 K powyżej najwyższego punktu rosy. Zanik RH lub zasilania blokuje chłód sprzętowo.'),
            ('04    Kontrola','EED, TRT i dobór HX z WS. Parametry i obwiednie są w zestawieniach T1. Detale przyłączy według DTR konkretnej dostawy.')])


def electric():
    begin('IE2-1.14','Sterowanie i zasilanie   /   zależności','Elektryka i Smart Home')
    row(0,'Rozdzielnica na zachodzie   /   A i B to pola obudowy, N i B1/B2 to nazwy szyn zasilania z rev2',[
        'RG • 576 M / 2 × 12 × 24, zajęte 346 M (39,9% wolne)',
        'RG-E / źródła, pomiary, ochrona i zrzut',
        'RG-A / 2 IO, DC-UPS',
        'R-AUT / 1 IO, 2 PWM, 3 DIM, DC-UPS',
        'SATEL + KD / jedna obudowa stalowa przy RG'],grey,'E-SILA','x|x|x|x')
    row(1,'Tor pompy   /   B1 z EPS, bez dopuszczenia grzałki oporowej na zasilaniu awaryjnym',[
        'RG-E • B1 / RG-Q31, C16 wg rev2 do oceny',
        'W5 • C116 / 5×4, 3×400 V wg rev2',
        'W5 • DIN w RG / rozłącznik blokowany w RG',
        'NIBE S1156-13 / zgodność z EPS po próbie',
        'W6 • C117 / rezerwa N, na razie bez napięcia'],gold,'E-SILA','WE|1170|DTR|x')
    row(2,'Sygnały do PC   /   styki SG i EVU bezpotencjałowe i odseparowane, zakres interfejsu do potwierdzenia przez NIBE',[
        'RG IO2.DO03 / blokada EVU, osobna para',
        'DO04 i DO05 / SG-A i SG-B, dwie pary C418',
        'DO08 • K-ZN2 / zrzut odbioru W6 po stronie N',
        'C432 / rezerwa, nie podłączać (P-283)',
        'C300 • LAN / Modbus TCP z sieci automatyki'],violet,'T-AUTOMATYKA','x|x|x|x')
    row(3,'Zasilanie urządzeń IT   /   UPS za B1, audio i klimatyzator techniczny oddzielnie poza EPS',[
        'RG-Q35 • L2 / B1, limit obliczeniowy 1200 W',
        'W20 • C196 / UPS 2 kVA, 1600 W (BESS EPS ≤20ms)',
        'PDU1 • 22U / 13 min bufora przed EPS',
        f"IT • {elec()['out']:.0f} W /"
        ' LAN, HA, NVR, NAS, alarm T/RH',
        'T1-QA • PDU 0U / 3× WiiM Amp (półka 2U)',
        'T1-QT • N / rezerwa chłodzenia techn.'],gold,'E-SILA','230 V|UPS|230 V|x|x')
    row(4,'Sieć strukturalna   /   zdalny dostęp po VPN, reguły między sieciami oraz kopie bezpieczeństwa pod kontrolą właściciela',[
        'P04 • C307 / światłowód w rewizji cokołu',
        'FO + ONT / półka U22 + HA mini-PC',
        'Router / zapora, VLAN, lokalne DNS i NTP',
        f'SW-B • 48 / {LB} portów, NAS, NVR, HA, audio',
        f'SW-A • PoE 24 / {LA} portów, budżet 400 W',
        f'PP01–72 / {LP} torów, ochrona 9 zewnętrznych'],navy,'T-LAN','FO|WAN|trunk|SFP+|PoE')
    row(5,'Odcięcie wody   /   próba każdego wejścia z baterii przy działającej syrenie, bez HA i LAN',[
        'ZA01–08 / 1.14 • ZA06 i ZA08 przy wodzie',
        'Z34–41 / przewodowe, alarm niezależny',
        'INTEGRA 128 Plus / OUT7 zamknij, OUT8 otwórz',
        'Sterownik W7 / zabezpieczony bufor i blokady',
        'W7 / do 15 s, ręczne odcięcie',
        'Dwie krańcówki / Z49 i RG IO2.DI12/13'],aqua,'T-SSWIN','linie|SAT|styk|T1-06|C120')
    row(6,'Alarm, pożar i kontrola dostępu   /   osobne funkcje, niezależne przekaźniki INT-ORS, wyjścia logiczne wg tabeli 20',[
        'RG-Q36 • B1 / SAT-AC, C341, trafo 75 VA',
        'Zasilanie SAT / 17 Ah po bilansie, test 12 h',
        'SY01, SY02 i SY03 / OUT1–3, bez napędu W7',
        'PIR02, PIR06, PIR07 / ORS 1, 3 i 4 do RPral i RP1; KT09 / ORS 6 do RA IO1',
        'DET01–13 • 24 h / ORS 2 do HV02 przez C433, czad DET14 bez STOP',
        'T1-KD / osobny bufor, C292 i C293'],violet,'T-SSWIN','20 V AC|x|x|x|x')
    row(7,'Autonomia   /   test z odłączonym serwerem, Internetem i siecią LAN',[
        'L0 • PG2 / Ł-T1 bez sterownika, RA-Q02',
        'L1 • PG1 / CZ5 → RA IO1.DI10 → DO05',
        'LS01 w 1.15 / czujniki → RG IO2 → 8 × NO',
        'Blokada chłodu / punkt rosy i zawór NC',
        'Rejestracja / kamery i NVR w VLAN 40',
        'HA i MQTT / osobny host SSD, kopia na NAS'],aqua,'T-AUTOMATYKA','x|x|x|x|x')
    finish([('01    Interpretacja','Strzałka oznacza zależność funkcjonalną. Osobne pola bez strzałek to niezależne tory. Schemat jednokreskowy opracuje WE.'),
            ('02    Zasilanie','Oddzielić źródła, oznaczyć UPS, PV i EPS. PC-AUT na RA-Q10. Nie uruchamiać W6 bez zatwierdzonego rozwiązania.'),
            ('03    Sieć','VLAN 10 zarządzanie, 20 dom, 30 automatyka, 40 kamery, 60 serwery. Sprawdzić RSTP przed podłączeniem drugiego uplinku.'),
            ('04    Kontrola','E13.1–2, E14.1–3, E15.2 i T1. Proponowane zmiany w tabelach. Wymagane próby zaniku i powrotu zasilania.')])

if __name__=='__main__':
    hydraulic()
    electric()
    if d.issues:raise SystemExit(1)
