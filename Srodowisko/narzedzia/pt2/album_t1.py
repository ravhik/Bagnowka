"""Przewodnik inwestorski i komplet plansz 1.14 z zakładkami, skład lokalny."""
from pathlib import Path
import os
import pymupdf as pdf
from technika_t1 import TMP,C,CO,ROOT
from bilans_t1 import H,LOADS,secondary,hours,elec,source,verify,transfer

OUT=TMP/'Maszynownia_1.14_T1.pdf'
SHEETS={'F':'Rzut i cztery ściany','IS':'Trasy instalacji i magistrala CO01','IS2':'Przepływy w maszynowni',
        'IE':'Rozdzielnica, alarm i RACK','IE2':'Zasilanie i sterowanie'}
NAMES={'F':'01_Uklad_z_gory','A':'02_Od_wejscia','C':'03_Pompa_i_CWU',
       'E':'04_Grupa_P1_i_bufor','D':'05_Sondy_i_przylacze','B':'06_Rozdzielnica_i_RACK'}
DOC=pdf.open()
TOC=[]
JUMPS=[]
fontdir=Path(os.environ['WINDIR'])/'Fonts'
FONTS={'reg':pdf.Font(fontfile=str(fontdir/'arial.ttf')),'bold':pdf.Font(fontfile=str(fontdir/'arialbd.ttf'))}
W,Y=pdf.paper_size('a3-l')
M=50
N=W-M
width=W-M-M
GAP=30
half=(width-GAP)/2
third=(width-GAP*2)/3
BLUE='173747'
INK='183443'
TEAL='12655C'
SEA='398379'
PALE='ECF4F1'
PAPER='F2F5F6'
SMOKE='526876'
SAND='FAEEE5'
BROWN='964A22'
WHITE='FFFFFF'
LINE='CEDBD9'
GOLD='BA7844'
QA=[]


def col(code):
    return [int(code[i:i+2],16)/255 for i in [0,2,4]]


def rect(x,y,w,h,t):
    page.draw_rect((x,y,x+w,y+h),color=None,fill=col(t))


def text(x,y,t,size=13,color=INK,bold=False,anchor='left',limit=None):
    ft='bold' if bold else 'reg'
    tw=FONTS[ft].text_length(t,fontsize=size)
    if anchor=='right':x-=tw
    elif anchor=='center':x-=tw/2
    if limit and tw>limit+.5:QA.append((len(DOC),'tekst za szeroki',round(tw-limit,1),t))
    if x<0 or x+tw>W or y+size>Y:QA.append((len(DOC),'poza',t))
    for ch in t:
        if not FONTS[ft].has_glyph(ord(ch)):QA.append((len(DOC),'glif',ch))
    page.insert_text((x,y+size),t,fontname=ft,fontsize=size,color=col(color))
    return tw


def wrap(t,w,fs,bold=False):
    a=[]
    for part in t.split('\n'):
        s=''
        for word in part.split():
            test=(s+' '+word).strip()
            if s and FONTS['bold' if bold else 'reg'].text_length(test,fontsize=fs)>w:
                a.append(s)
                s=word
            else:s=test
        a.append(s)
    return a


def para(x,y,t,w,fs=13.2,color=SMOKE,bold=False,spacing=1.42):
    for line in wrap(t,w,fs,bold):
        text(x,y,line,fs,color,bold,limit=w)
        y+=fs*spacing
    return y


def note(x,y,w,h,t,hot=False):
    rect(x,y,w,h,SAND if hot else PALE)
    pos=para(x+14,y+11,t,w-28,12.4,BROWN if hot else TEAL,True,1.37)
    if pos>y+h-2:QA.append((len(DOC),'uwaga',pos-y-h,t))


def start(tag,title,caption):
    global page
    page=DOC.new_page(width=W,height=Y)
    for name,font in FONTS.items():page.insert_font(fontname=name,fontbuffer=font.buffer)
    TOC.append([1,title,len(DOC)])
    rect(M,30,18,8,TEAL)
    text(M+28,28,'BAGNÓWKA     /     1.14     /     '+tag.upper(),10.2,TEAL,True)
    text(N,28,'T1     •     26.12.2026     /     DO UZGODNIENIA',10.2,BROWN,True,'right')
    text(M,56,title,32,INK,True,limit=width)
    text(M,105,caption,14,SMOKE,limit=width)
    rect(M,137,width,1,LINE)
    rect(M,787,width,1,LINE)
    text(M,801,'PROJEKT KOORDYNACYJNY     /     Wstrzymać zamówienia i montaż do uzgodnień branżowych.',10,SMOKE)
    text(N-67,801,'SPIS I ŹRÓDŁA',10,TEAL,True,'right')
    JUMPS.append((len(DOC)-1,(N-160,798,N-55,817),11))
    text(N,798,str(len(DOC)).zfill(2),14,INK,True,'right')


def section(x,y,w,headline,body,fs=13.2,hot=False):
    text(x,y,headline,16,BROWN if hot else TEAL,True,limit=w)
    return para(x,y+25,body,w,fs,INK)+19


def details(x,y,w,items,limit=771,fs=13.2):
    for h,t in items:y=section(x,y,w,h,t,fs)
    if y-19>limit:QA.append((len(DOC),'kolumna',round(y-19-limit,1),items[-1][0]))
    return y


def visual(letter,caption):
    w=669
    y=160
    page.insert_image(pdf.Rect(M,y,M+w,y+w*.75),filename=str(TMP/(letter+'1920.png')))
    para(M,677,caption,w,11.8,SMOKE)
    return M+w+GAP,N-(M+w+GAP)


def metric(x,y,w,value,caption):
    rect(x,y,w,1.6,TEAL)
    text(x,y+10,value,23,TEAL,True,limit=w)
    text(x,y+44,caption,11.2,SMOKE,limit=w)


def table(x,y,ws,heads,rows,fs=12.4):
    for i,cols in enumerate([heads]+rows):
        lines=[wrap(str(c),w-18,fs,i==0 or j==0) for j,(c,w) in enumerate(zip(cols,ws))]
        h=max(1,max(map(len,lines)))*fs*1.35+15
        rect(x,y,sum(ws),h,BLUE if i==0 else PAPER if i%2 else WHITE)
        a=x
        for j,(ls,w) in enumerate(zip(lines,ws)):
            for li,z in enumerate(ls):
                text(a+9,y+6+li*fs*1.35,z,fs,WHITE if i==0 else TEAL if j==0 else INK,i==0 or j==0,limit=w-18)
            a+=w
        y+=h
    rect(x,y,sum(ws),.8,LINE)
    if y>768:QA.append((len(DOC),'tabela',round(y-768,1)))
    return y


def pl(x,p=2):
    return f'{x:.{p}f}'.replace('.',',')


def opening():
    start('Wybór układu','Pomieszczenie techniczne','Na zachodzie szafy, na wschodzie pompa i zasobnik. Środek pozostaje wolny na dojście, wymianę urządzeń i dostęp do wpustu.')
    x,w=visual('F','Przekrój na wysokości ok. 1,62 m. U góry wejście z garażu. Bufor, naczynia i przewody nad płaszczyzną cięcia pokazano na rozwinięciach i kolejnych widokach.')
    for j,(v,lab) in enumerate([('12 kW','klasa przy B0/W35'),('672 M','wspólna rozdzielnica'),('42U','szafa IT z NAS')]):
        metric(x+j*(w+9)/3,167,(w-18)/3,v,lab)
    details(x,257,w,[
        ('Pompa gruntowa','Rekomenduję NIBE S1156-13 w wersji 3×400 V. Dla budynku z garażem wychodzi 9,97 kW. Zostają trzy sondy po 100 m, zbiornik CWU 400 l i bufor 100 l.'),
        ('Elektryka i automatyka','Jedna obudowa 1200 × 500 × 2350 mm z dwiema sekcjami. Zajęte 462 z 672 miejsc. Pomiędzy rozdzielnicą i szafą IT staje oddzielna rama alarmowa.'),
        ('Serwer i nagłośnienie','NAS obok rejestratora. Home Assistant na własnym komputerze z SSD. W szafie mieszczą się trzy wzmacniacze parteru, a dwie strefy poddasza zostają w 2.07.')],limit=680)
    note(M,720,width,49,'Układ T1 przyjęty przez inwestora 25.12.2026   /   Przed zamówieniem potwierdzić transport CWU, dopuszczalny pobór z sond, zasilanie pompy z EPS i odprowadzenie ciepła z szafy.',True)

    start('Funkcja','Dojście i kolejność montażu','Po tynku pozostaje około 7,65 m². Powierzchnia 7,83 m² w PB odnosi się do innego sposobu wymiarowania.')
    x,w=visual('A','Widok z D3 w kierunku południowym. Po lewej wodomierz i odcięcia, na wprost sondy i rezerwa AC-T, po prawej RACK. Fronty serwisowe zdjęto na czas prezentacji.')
    details(x,162,w,[
        ('01    Najpierw zbiornik CWU','Otwór konstrukcyjny 920 mm, światło założone 800 mm. Po otwarciu D3 do 90° model przewiduje 717 mm między klamką a ościeżem. Przy Ø700 mm zostaje tylko 8 i 9 mm po bokach.'),
        ('02    Następnie pompa','Wniesienie pionowo od garażu po sprawdzeniu progu. Zostawić 800 mm na całej szerokości frontu PC, 185 mm od północy, 200 mm do CWU i 63 mm za urządzeniem.'),
        ('03    Szafy w częściach','Ramy składać wewnątrz. Zdejmować osłony od frontu. Przed RG zostaje 1095 mm, przed RACK 1050 mm. Otwarta D3 wchodzi w pas serwisu RG. Podczas pracy drzwi zamknięte, bez ryglowania.'),
        ('04    Codzienna obsługa','W7 i główny zawór osiągalne bez ruszania szaf. Przed SOL i WM po 700 mm, używane kolejno. Bez wolnostojących regałów, koszy czy zapasów soli na posadzce.')],limit=707,fs=12.9)
    note(M,720,width,49,'Próba obowiązkowa   /   Sprawdzić przejście rzeczywistego gabarytu z króćcami, uchwytami i opakowaniem transportowym. Przy zbyt małym świetle uzgodnić demontaż skrzydła z dostawcą EI30 lub inną wersję zasobnika 400 l.',True)
    start('Ogrzewanie','Pompa ciepła i woda użytkowa','Ściana wschodnia. Obie jednostki stoją na równych podestach, poza przebiegiem spadków do wpustu.')
    x,w=visual('C','Od lewej zmiękczacz, nad nim bufor. W głębi pompa i grupa chłodu HX. Z prawej zasobnik z rewizją od strony pomieszczenia. Widok obwiedni, armatura uproszczona.')
    details(x,158,w,[
        ('S1156-13   /   600 × 622 × 1500 mm','D1 przewiduje gruntową pompę modulowaną klasy 12 kW. S1156-13 ma zakres katalogowy 3–13 kW. Wymaga potwierdzenia wydajności dla zimnej solanki, temperatury zasilania wspólnej dla pięter i ładowania CWU.'),
        ('CWU   /   400 l, wężownica 4,5 m²','Punkt odniesienia to Chełchowski INOX. Gabaryt handlowy Ø700 × 1610 mm. Sprawdzić stronę króćców, dostęp do rewizji, izolację i wymagania ochrony antykorozyjnej. Zmiana względem anody tytanowej PW wymaga akceptacji.'),
        ('Dwie deszczownice','Zachować ograniczniki D2 po 10–12 l/min. Idealne mieszanie 400 l przy 55°C z wodą 10°C daje 600 l wody 40°C, do 25 min przy 24 l/min. Rzeczywisty uzysk potwierdzić próbą rozbioru.'),
        ('Cyrkulacja','Powroty CYR-E i CYR-S1 z równoważeniem, razem ok. 87 l/h. Zapewnić ochronę przed poparzeniem i uzgodniony przez IS reżim higieniczny.')],limit=708,fs=12.8)
    note(M,720,width,49,'Oddzielić przepływy   /   XL1 i XL2 obsługują wodę grzewczą, XL9 ładowanie wężownicy. XL6 i XL7 należą do obiegu solanki. Położenie przyłączy i miejsce na izolację sprawdzić na szablonie konkretnej wersji.')

def heating():
    start('Bilans mocy','Ile czasu zostaje na CWU','Podstawą jest suma strat 22 pomieszczeń przy −22°C. W bilansie zostaje garaż utrzymywany przy 12°C.')
    for j,(v,t) in enumerate([('9,97 kW','obciążenie cieplne domu'),('1,96 kW','w tym garaż'),('254,31 kWh','doba z 15 kWh na CWU'),('2,56 h','zapas przed przerwami')]):
        metric(M+j*(width+22)/4,166,(width-66)/4,v,t)
    text(M,261,'Doba obliczeniowa przy mocy grzewczej 12 kW',16,TEAL,True)
    y=300
    bar=width-305
    for v in [q for q in hours() if q[1]==12 and q[0] in (0,8,24)]:
        t,_,cwu,energy,coh,wh,rest,left,_=v
        text(M,y+5,'CYR +%d h'%t,12.4,INK,True)
        x=M+105
        for dur,c in [(coh,TEAL),(wh,GOLD),(rest,'DCE6E7')]:
            rect(x,y,bar*dur/24,29,c)
            x+=bar*dur/24
        text(N,y+5,pl(left)+' h po blokadzie 2 h',12.6,BROWN if left<0 else INK,True,'right')
        y+=43
    for j,(color,lab) in enumerate([(TEAL,'Ogrzewanie domu'),(GOLD,'Ładowanie CWU'),('DCE6E7','Czas wolny przed blokadą')]):
        rect(M+105+j*212,438,13,13,color)
        text(M+125+j*212,438,lab,11.8,SMOKE)
    details(M,482,half,[
        ('Założenia doby','CO wymaga 9,9711 × 24 = 239,31 kWh. Sprawdzam osobno 15 kWh na wodę użytkową. Przy mocy ładowania 10 kW zajmuje to 1,50 h. Na CO potrzeba 19,94 h pracy.'),
        ('Wrażliwość na cyrkulację','Obie gałęzie tracą razem 504 W w warunkach PW IS. Jeśli 15 kWh nie zawiera tych strat, pełna doba obiegu dodaje 12,10 kWh. Wyjaśnić zakres bilansu przed doborem.')],limit=708)
    details(M+half+GAP,482,half,[
        ('Wymagany punkt pracy','Przy 2 h przerwy i 1,5 h na CWU potrzeba co najmniej 11,67 kW rzeczywistej mocy CO. Sprawdzić również wariant ładowania po większym rozbiorze i tryb bez grzałki.'),
        ('Moc a odwierty','Przy COP 4,5 pobór z gruntu wynosi 9,33 kW, czyli 31,1 W/m. Dla 13,4 kW byłoby 34,7 W/m. Wiertnik powinien potwierdzić obie wartości i obciążenie roczne w symulacji wieloletniej.')],limit=708)
    note(M,720,width,49,'Wniosek   /   Pozostaję przy klasie 12 kW. Zdolność do pokrycia doby zależy od warunków B/W, przerw i CWU. Przed zakupem potrzebne są charakterystyka pracy PC, dane o gruncie i potwierdzony limit poboru z sond.',True)
    start('Rozdział CO','Grupa P1 w kotłowni, rozdzielacz CO01 w garażu','CO01 i LS01 stoją w garażu pod oknem spiżarni. Zasilają salon, jadalnię, kuchnię, wiatrołap, garderobę i garaż.')
    x,w=visual('E','Ściana północna. Z lewej miejsce dosypywania soli do ZM. Na ścianie grupa P1, para rur CO01 schodzi w posadzkę. Strefa przed pompą pozostaje wolna.')
    q=H['loops']
    st={}
    for l in q:
        if l[0].startswith('CO01'):
            r=st.setdefault(l[4].split('.')[-1],[[],0,0,CO[l[0]]['ts']])
            r[0].append(l[0][-2:]);r[1]+=l[3];r[2]+=l[5]*60
    razem=[sum(v[i] for v in st.values()) for i in (1,2)]
    table(x,159,[77,105,66,63,w-311],['Strefa','Pętle','W','l/h','TS'],[
        *([k,', '.join(v[0]),'%.0f'%v[1],'%.0f'%v[2],str(v[3]).replace('TS','')] for k,v in sorted(st.items())),
        ['Suma','%d pętli'%sum(len(v[0]) for v in st.values()),'%.0f'%razem[0],'%.0f'%razem[1],'—']],11.9)
    details(x,394,w,[
        ('Obieg wtórny P1','CO01 wymaga 516 l/h, CO02 396 l/h, CO03 585 l/h. Suma 1,50 m³/h. Wstępny dobór 1,6 m³/h przy 3,8 m. Wilo Stratos PICO 25/0,5-6 BT po sprawdzeniu wykresu.'),
        ('Bufor 100 l i rozdzielacz','Atlantic BT 100 nad zmiękczaczem, mocowanie z obliczeniem podpory. Pozostaje 505 mm do pokrywy ZM. Szafka CO01 w garażu, 8 obwodów z siłownikami NO 24 V, typ do potwierdzenia.'),
        ('Strefy bez chłodu','1.14 i 1.13 nie mają pętli. Fizycznie blokować chłód w garażu. Wspólna strefa sypialni i garderoby wymaga niezależnego zamknięcia CO02.07.')],limit=709,fs=12.65)
    note(M,720,width,49,'Rozruch   /   Porównać wspólną temperaturę zasilania z obliczeniami pętli, które mają spadek 4–8 K. Sprawdzić minimalny przepływ PC oraz zatrzymanie P1 przy braku odbioru.')


def services():
    start('Woda i grunt','Przyłącze wody i rozdział solanki','Każda sonda ma osobne odcięcie, regulację i możliwość płukania. Przepusty w fundamencie wymagają odrębnego detalu konstrukcyjnego.')
    x,w=visual('D','Widok w stronę sond. Wodomierz po lewej, kolektor i grupa napełniania na wprost. Przy szafie IT pełny ekran OD. Wszystkie odczyty i zawory dostępne od środka.')
    details(x,158,w,[
        ('SG1–SG3   /   3 × U po 100 m','Sześć rur PE40. Dobór próbny 0,67 l/s, po 13,4 l/min na odwiert. Dla najdłuższej drogi szacuję 33–49 kPa wobec dostępnych 69 kPa. Konieczne potwierdzenie lepkości roztworu, równoważenia i pracy przy małych przepływach.'),
        ('Naczynia i szczelność','Przy 650 l i rozszerzeniu 2% potrzeba 39 l nominalnie. Rezerwuję NW-DZ 50 l, zamiast 25 l w PW. Dla CO i CWU po 25 l. Sprawdzić nastawy i nośność wsporników. Glikol zbierać oddzielnie.'),
        ('Chłodzenie pasywne','Układ PCS 44 z osobnym wymiennikiem HX. Izolacja paroszczelna. Woda co najmniej 18°C i 2 K powyżej najwyższego punktu rosy. Zanik pomiaru lub zasilania ma odciąć chłód sprzętowo.'),
        ('Woda pitna i ogród','WM, zabezpieczenie EA, W7, filtr i reduktor. Odebrać twardą wodę do ogrodu przed ZM. Dolewka z przerwą przy ZD. Sprawdzić klasę zabezpieczeń, wydajność i ciśnienie.')],limit=708,fs=12.65)
    note(M,720,width,49,'Softcab 35   /   Przepływ obliczeniowy budynku 3,31 m³/h zbliża się do szczytowych 3,6 m³/h. Zalecane 1,8 m³/h. Po analizie wody sprawdzić wydajność przy wymaganej twardości, stratę na filtrze i odpływ około 160 l na regenerację.',True)

    start('Rozdzielnica','Jedna rozdzielnica i osobna rama alarmowa','Na zachodzie pomieszczenia od lewej stoją RACK, SATEL i rozdzielnica z polami A i B. Do wszystkich jest dostęp od frontu.')
    x,w=visual('B','Widok serwisowy ze zdjętymi frontami i osłonami. Aparaty pokazane umownie. Wiążące dla koncepcji są pojemności i grupy z rysunku IE oraz arkuszy 15–25.')
    details(x,158,w,[
        ('672 M   /   dwa pola po 600 mm','Każde pole ma 14 rzędów po 24 moduły. Bilans obejmuje 347 M z E14, 37 M z G3 i 78 M z T1. Wolne 210 M, czyli 31,3%. W każdym rzędzie co najmniej 5 M. Wysokość osi głównego rozłącznika 1400 mm.'),
        ('Podział i montaż','Zachować rozdział sekcji RG-E, RG-A i R-AUT, torów N, B1 i B2 oraz przewodów neutralnych. Odseparować SELV od 230/400 V. Zapewnić miejsce na listwy zaciskowe, promienie gięcia i odprowadzenie ciepła.'),
        ('Rama 330 × 150 × 2360 mm','Od dołu ekspandery, panel serwisowy, centrala i KD. OMI-4 z transformatorem 75 VA dla centrali. Kaseta ekspanderów osobno, bez transformatora. Rewizja P04 pod ramą. Bez wnęk w ścianach nośnych i REI 60.'),
        ('Sterowanie lokalne','Przyjmuję dodatkowy R-AUT/PWM3 dla kuchni oraz DIM4 dla S2. Przed zmianą 1.09–11 uzgodnić porty i firmware. Przy awarii sterownika: łącznik RĘKA dla Ku4, przycisk dla J4 i zapasowy boneIO w szafie IT.')],limit=708,fs=12.65)
    note(M,720,width,49,'Warunek prefabrykacji   /   Przeliczyć szerokości aparatów z konkretnej serii, nagrzewanie, IP, zwarcia, zabezpieczenia i listwy rozdzielcze. Zostawić dostęp do górnych rzędów ze stabilnego podestu. Zapas 31,3% dotyczy całej rozdzielnicy.',True)


def electrical():
    right=M+half+GAP
    start('Zasilanie i alarm','Co ma działać bez serwera','Próby zaczynamy bez Home Assistant, Internetu i połączenia między szafami. Następnie odłączamy zasilanie podstawowe.')
    details(M,159,half,[
        ('W5   /   sprężarka i automatyka pompy',
         'Wariant zasilania B1 przez RG-Q31, C116 do rozłącznika QS-PC. W projekcie rev2 zapisano C16 3P i RCD typu B 30 mA. Trzeba zweryfikować je dla S1156-13, źródła rezerwowego i rzeczywistych przewodów. PC-AUT i listwa LS01 pozostają na RA-Q10.'),
        ('W6   /   blokada grzałki',
         'Zostawić C117 z RG-Q05 jako opisaną rezerwę bez napięcia. Nie wprowadzać dwóch zasilań do pompy. Na EPS wymagana sprzętowa blokada dogrzewania, skuteczna także w trybie awaryjnym. Gdy nie da się tego wykazać, wstrzymać pracę pompy z EPS.'),
        ('Sterowanie pompy ciepła',
         'C300 to Ethernet i Modbus TCP. Z RG IO2 trzy izolowane styki dla EVU oraz obu wejść SG. Dwie pary C418 do SG i osobna para T1-07 do EVU. Funkcja C432 z LS01 wymaga potwierdzenia wolnego wejścia AUX i logiki minimalnego przepływu.'),
        ('Światło i cyrkulacja',
         'CZ5 uruchamia PG1 przez R-AUT IO1. Druga oprawa PG2 ma ręczny łącznik Ł-T1. Obydwie są na RA-Q02. Przyjęto około 221 lx na oprawę i 441 lx łącznie. GN30 przez przekaźnik, GN31 zasilane stale. Pompa cyrkulacji pracuje według lokalnego harmonogramu.')],limit=707,fs=12.8)
    details(right,159,half,[
        ('SATEL   /   50 z 72 wejść',
         'INTEGRA 128 Plus z siedmioma INT-E. 46 linii z E13.2 i cztery dodatkowe sygnały sabotażu lub awarii. Wolne 22 wejścia. Przy 64 wejściach nawet 46 zajętych pozostawiłoby tylko 28,1% zapasu. INT-ORS, ETHM-1 Plus i bufor kontroli dostępu osobno.'),
        ('Zalanie   /   zamknięcie do 15 sekund',
         'Z34–Z41 wyzwalają zamknięcie W7. OUT1 i OUT2 zachować dla sygnalizatora, OUT7 i OUT8 dla interfejsu napędu z podtrzymaniem. Sprawdzić ręczne sterowanie, równoczesny alarm i obie krańcówki. Ponowne otwarcie dopiero po usunięciu przyczyny.'),
        ('C120 i rezerwa energii',
         'C120 przewidzieć na sygnały. Osobno doprowadzić zasilanie napędu T1-06. Przy 17 Ah, 80% pojemności i 15 min alarmu 2 A zostaje ok. 612 mA na pozostałe odbiory w dozorze. Warunkiem odbioru jest próba 12 h z późniejszym alarmem i zamknięciem W7.'),
        ('Awaria w pomieszczeniu',
         'Niezależne sondy w tacy OC pod naczyniem CO i TD przy przejściach solanki. Styki alarmowe do R-AUT IO2.DI09 i DI10. W7 odcina wodę pitną. Detekcja glikolu wymaga oddzielnej reakcji układu pompy i lokalnego alarmu.')],limit=707,fs=12.8)
    note(M,720,width,49,'Odbiór   /   Wykazać skuteczność ochrony dla każdego źródła, sprawdzić zrzut obciążeń, kolejność powrotu po awarii i stan po restarcie sterowników. Sam sygnał programowy nie wystarcza do blokowania grzałki.',True)

    e=elec()
    start('Szafa sieciowa','Rozmieszczenie sprzętu IT','Szafa 19″, 600 × 700 × 2250 mm z cokołem 200 mm. Rewizja od przodu. Od dołu pracują ciężkie urządzenia, u góry jest miejsce na rozbudowę.')
    table(M,162,[92,half-92],['Zakres U','Wyposażenie i obsługa'],[
        ['32–42','11U wolne, zaślepki i swobodny wyrzut powietrza górą.'],
        ['29–31','Router, przełącznica światłowodu z ONT, pomiar T/RH i wentylatory. Punkt P04 dostępny pod ramą SAT.'],
        ['21–28','16 torów ochrony LAN, trzy panele po 24 porty, przełączniki A i B oraz dwa organizatory przewodów.'],
        ['18–20','Wentylacja półek audio i 2U wolne.'],
        ['12–17','Trzy półki po 2U dla WiiM Amp z Ethernetem. Wzmacniacze na zasilaniu sieciowym z PDU2.'],
        ['07–11','NVR 2U, NAS 1U, komputer automatyki 1U i 1U wolne.'],
        ['05–06','PDU1 za UPS, 12 gniazd. PDU2 tylko audio, niezależne zasilanie i wyraźne oznakowanie źródeł.'],
        ['01–04','UPS online 19 kg i bateria 29 kg. Osobne szyny. Próbne cofnięcie o 50 mm, a wyżej 100 mm. Z tyłu odpowiednio 240 i 140 mm do obrysu szafy.']],12.15)
    note(M,648,half,103,'Pojemność   /   28U zajętych z 42U. Przy urządzeniach głębszych niż 470 mm konieczny inny rozstaw mocowań. Zmierzyć głębokość użyteczną z drzwiami i wtykami, nośność półek oraz wysuw baterii przy 1050 mm wolnego miejsca.',True)
    details(right,161,half,[
        (f'{LOADS["PP"][0]} linii na 72 miejsca',
         f'SW-A ma {LOADS["SW-A"][0]} przydziałów na 48 portów. SW-B ma {LOADS["SW-B"][0]} na 48. Łącze między nimi przez SFP+. Dwa przełączniki DIN po 11 z 16 portów. Drugą drogę do każdego z nich uaktywnić dopiero po teście ochrony przed pętlą. Przy awarii LAN sterowanie lokalne ma działać nadal.'),
        ('Sieci i dostęp',
         '10 zarządzanie, 20 dom, 30 automatyka, 40 kamery i wideodomofon, 60 serwery. Oddzielić gości. Zezwolić jedynie na wymagane połączenia. Bez bezpośredniego dostępu z Internetu do kamer, NAS i Home Assistant. Dostęp zdalny przez VPN.'),
        (f'PoE   /   {-(-LOADS["PoE W"][0]*5//4)} W na 600 W',
         '15 urządzeń z zasilaniem PoE. Wśród odbiorników cztery punkty Wi-Fi, siedem kamer, furtka, panel i bramki. Dla dziewięciu torów wychodzących poza budynek sprawdzić ochronę przepięciową, uziemienie, ekran i koordynację na obu końcach.'),
        ('Oświetlenie   /   cyfry z arkuszy 24, 25 i 31',
         'Pięć modułów boneIO ESP 32×10 A ma 80 wspólnych zacisków. Każda para wyjść ma jedno źródło. Dla siłowników, bram, gniazd i wejść różnych urządzeń potrzebne są odpowiednie stopnie pośrednie. Przekaźnikami sterują lokalne wejścia i reguły.')],limit=750,fs=13.05)

    start('Dane, dźwięk i UPS','NAS w szafie, cisza przy biurku','Kopie danych, monitoring i automatyka działają niezależnie. Utrata jednego urządzenia nie powinna zatrzymać pozostałych usług.')
    for j,(v,lab) in enumerate([(f"{e['out']:.0f} W",'wyjście UPS z PoE'),(f"{e['heat']:.0f} W",'ciepło z szafy IT'),(f"{e['total']:.0f} W",'ciepło w całym 1.14'),('1,75 kW','cel mocy jawnej AC-T')]):
        metric(M+j*(width+22)/4,163,(width-66)/4,v,lab)
    details(M,245,half,[
        ('Synology RS422+   /   U9',
         'Krótka obudowa 1U z czterema kieszeniami, zasilana z UPS. Przewody C203 i C204 do biurka w 1.04. Dwa kolejne są przy TV. Osobny komputer na SSD dla HA i MQTT. Kopię danych oraz konfiguracji trzymać także offline poza domem i próbnie ją odtworzyć.'),
        ('Monitoring   /   U7–8',
         'CAM01–06 na zewnątrz i CAM07 w garażu. NVR z ONVIF S/T i dwoma dyskami, np. 2 × 16 TB w RAID 1. Przy 4 Mbit/s na kamerę przez 30 dni potrzeba 9,07 TB. Z narzutem 10,89 TB. Zapewnić przynajmniej 12 TB użytecznie i zmierzyć zapis po zmroku.'),
        ('Multiroom   /   U12–17',
         'AU01–02 kuchnia stereo, AU03 łazienka z sygnałem mono na jednym kanale, AU04–05 taras stereo. Nie łączyć końcówek mocy. Strefy 4 i 5 zostają w 2.07. Amplituner kina w salonie pracuje lokalnie, niezależnie od tych pięciu stref.')],limit=709,fs=12.85)
    details(right,245,half,[
        ('W20   /   PowerWalker 2 kVA, 1600 W',
         'VFI 2000 CRM LCD z jednym BP A48R. Według tabeli przy 300 W czas rośnie z 37 do 151,6 min. Przy 750 W z baterią wynosi 55,55 min. Wymagam dwóch prób, 60 min przy 300 W oraz 15 min przy rzeczywistym obciążeniu. Zmierzyć też czas doładowania.'),
        ('Rezerwa mocy i wyłączenie',
         f'Przy 89% sprawności i 150 W na ładowanie przewiduję ok. {elec()["grid"]+150:.0f} W z budżetu 1200 W. AS400 zgłasza stan UPS do RG IO2.DI06. Przećwiczyć bezpieczne wyłączenie NAS przez lokalny interfejs. Audio i AC-T z osobnych obwodów poza EPS.'),
        ('Chłodzenie techniczne',
         'Przy wzroście o 7 K szafa potrzebuje około 200 m³/h przez urządzenia. Wywiew budynku 30 m³/h odbierze przy 5 K tylko 51 W. Potrzebny niezależny układ chłodzenia z pracą zimą i alarmem temperatury. Przy zaniku sieci odłączać obciążenia przed przegrzaniem.')],limit=709,fs=12.85)
    note(M,720,width,49,'Ochrona danych   /   Dyski lustrzane nie zastąpią kopii poza szafą. Uzależniam umieszczenie NAS w 1.14 od próby chłodzenia, alarmu przecieku, odtworzenia danych i kontrolowanego wyłączenia przy zaniku zasilania.',True)


def acceptance():
    start('Koordynacja','Kolejność uzgodnień przed wykonaniem','T1 porządkuje rozmieszczenie i połączenia. Każdy punkt poniżej wymaga zamknięcia przez właściwą branżę i odnotowania w protokole.')
    table(M,161,[196,319,width-515],['Etap i uczestnicy','Przyjęte w T1','Warunek przejścia dalej'],[
        ['01   Inwestor','Układ ścian bez zmian. Zgoda na dwie sekcje RG, 42U, SAT i niezależne chłodzenie.','T1 przyjęty 25.12.2026. Potwierdzić pojemność CWU, lokalizację NAS, liczbę stref i okres zapisu. Nie zmieniano zatwierdzonych kart innych pokoi.'],
        ['02   Konstrukcja','Otwór D3, podparcie bufora nad ZM, platforma naczynia NW-DZ, obciążenia posadzki.','Sprawdzić przejście rzeczywistej obwiedni CWU i pompy, mocowania i wszystkie przepusty przed betonowaniem. Bez kucia ścian nośnych i REI 60. Uzgodnić uszczelnienia i klasę ogniową.'],
        ['03   Sanitarne','Trzy sondy, CO01 w garażu pod O11, osobny wymiennik HX, dwie gałęzie cyrkulacji.','Zweryfikować dobór w temperaturach obliczeniowych, obciążenie odwiertów, opory P1 i HX, ciśnienia, armaturę bezpieczeństwa i odpływy. Potwierdzić ochronę wody użytkowej i zgodność ZM z jakością wody.'],
        ['04   Wentylacja','Wywiew i transfer po 30 m³/h, skropliny po stronie mokrej. Brak podwieszanego sufitu.','TR-114 przez H03 z 2.01 w ramach istniejącego strumienia. Sprawdzić profil w izolacji podłogi piętra, ochronę ppoż., akustykę oraz bezpieczeństwo czynników PC i AC-T. Nie podcinać D3.'],
        ['05   Elektryka','RG-E, RG-A i R-AUT w jednej obudowie. N, B1 i B2 zachowują własne funkcje.','Obliczyć selektywność, zabezpieczenia i bilans każdej fazy dla układu 3×32 A oraz każdego trybu rezerwowego. Wykonać schemat jednokreskowy, potwierdzić podział obwodów i blokadę grzałki.'],
        ['06   Integrator','Sterowanie lokalne L0/L1. Oddzielny NAS, NVR, HA oraz nagłośnienie.','Uzgodnić mapę PWM3 i DIM4 z pokojami, zweryfikować działanie po zaniku LAN, alarm, krańcówki, awarie baterii, a także przepusty i ograniczniki przepięć na połączeniach z ogrodem.'],
        ['07   Przekazanie','Rejestr prób w arkuszu 28. Wykonywać przy normalnym i awaryjnym zasilaniu.','Wypełnić wyniki, nastawy i pomiary. Dołączyć dokumentację powykonawczą, kopie konfiguracji, terminy czynności serwisowych i protokoły. Podpisy składają osoby z uprawnieniami.']],12.15)
    note(M,711,width,57,'Posadzka   /   Gres R11 600 × 600, fuga 3 mm, cokół 100 mm. Spadek do WP2 około 1%, oddzielne płaskie pola pod urządzeniami. Hydroizolacja i mankiety przy każdym przejściu. Odpływ po próbie zalewowej, bez odprowadzania glikolu do kanalizacji.')

    start('Nawigacja','Spis rysunków i źródła','Kliknij w nazwę rozdziału lub rysunku. Zestawienia T1 zawierają obliczenia, przydziały, przewody, odsyłacze do kart oraz protokół odbioru.')
    right=M+half+GAP
    for j,(x,lab) in enumerate([(M,'01    Przewodnik   /   A3'),(right,'02    Rysunki   /   A1')]):
        text(x,160,lab,16,TEAL,True)
        rows=[(str(n).zfill(2),t,n-1) for _,t,n in TOC[:-1]] if j==0 else [(tag+'-1.14',t,12+i) for i,(tag,t) in enumerate(SHEETS.items())]
        for i,(tag,heading,n) in enumerate(rows):
            y=195+i*35
            if i%2==0:rect(x,y,half,35,PAPER)
            text(x+10,y+9,tag,12,TEAL,True)
            text(x+(94 if j else 53),y+9,heading,12.2,INK,False,limit=half-(147 if j else 107))
            text(x+half-10,y+9,'›' if not j else str(n+1),12.2,TEAL,True,'right')
            JUMPS.append((11,(x,y,x+half,y+34),n))
    text(right,391,'03    Karty producentów   /   wybrane odsyłacze',16,TEAL,True)
    sources=[
        ('NIBE    •    katalog, s. 17 i 19, zakres mocy i wersja PC','https://www.nibe.eu/download/18.7194123619c274ca2cd4ee/1770634577872/NIBE_Katalog%20system%C3%B3w%20z%20pompami%20ciep%C5%82a%20NIBE-09.02.2026.pdf#page=17'),
        ('NIBE    •    S1156, montaż, zasilanie i hydraulika','https://installer.nibe.eu/download/18.63a538118cfe56782c3454/1707469367835/S1156%20Installer%20Manual.pdf'),
        ('boneIO    •    ESP 32×10 A, zasady łączenia par','https://boneio.eu/pl/docs/esp/products/esp_32_10/hardware-installation'),
        ('PowerWalker    •    czasy VFI 2000 CRM LCD z baterią','https://powerwalker.com/product-backup-time/'),
        ('Synology    •    RS422+ i parametry serwisowe','https://www.synology.com/en-eu/products/RS422%2B'),
        ('SATEL    •    INTEGRA 128 Plus, wejścia i zasilanie','https://www.satel.pl/produkty/sswin/integra/plyty-glowne-integra/integra-128-plus/')]
    for i,(label,uri) in enumerate(sources):
        y=426+i*26
        text(right,y,label,12.3,TEAL,True,limit=half)
        page.insert_link({'kind':pdf.LINK_URI,'from':pdf.Rect(right,y-2,N,y+17),'uri':uri})
    details(M,602,half,[
        ('Dokumenty bazowe','PW konstrukcji, PB, PW IS i obliczenia OZC. Projekt wykonawczy rev2, E12–15, wykazy kabli i aparatów. Model domu PT02, poddasze PD11, decyzje garażu G3, pralni W7 i ogrodu E6. Pozostałe źródła i rozbieżności w rejestrze T1.')],limit=713,fs=12.3)
    details(right,602,half,[
        ('Jak czytać dokumentację','Rysunki F, IS i IE drukować na A1 przy 100% w skali 1:20. Schematy IS2 i IE2 są bez skali. Widoki 3D pokazują rozmieszczenie i dostęp. Wymiary oraz kolejność podłączeń sprawdzać na arkuszach i w instrukcjach aktualnych wersji urządzeń.')],limit=713,fs=12.3)
    note(M,720,width,49,'Wersja do uzgodnienia   /   Założenia i wymagania odbiorowe nie stanowią wyników pomiarów. Lokalizacje końcowych króćców, przewody wykonawcze i warunki uruchomienia wymagają potwierdzenia.')


def build():
    if len(DOC):raise ValueError('Ponowne składanie w tej samej sesji')
    print(verify())
    opening()
    heating()
    services()
    electrical()
    acceptance()
    if QA:raise ValueError(QA)
    for k,title in SHEETS.items():
        with pdf.open(TMP/f'{k}-1.14.pdf') as part:
            assert len(part)==1
            DOC.insert_pdf(part)
        TOC.append([1,k+'-1.14  /  '+title,len(DOC)])
    assert len(DOC)==len(TOC)==17
    for i,area,target in JUMPS:
        DOC[i].insert_link({'kind':pdf.LINK_GOTO,'from':pdf.Rect(area),'page':target,'to':pdf.Point(0,0)})
    DOC.set_toc(TOC)
    DOC.set_metadata({'title':'Pomieszczenie techniczne 1.14 • T1','subject':'Wariant koordynacyjny do uzgodnienia','author':'Bagnówka'})
    DOC.subset_fonts()
    DOC.save(OUT,garbage=4,deflate=True)
    with pdf.open(OUT) as check:
        assert len(check.get_toc())==17
        assert sum(len(p.get_links()) for p in check)==len(JUMPS)+6
        for num,p in enumerate(check,1):
            if num<=12:p.get_pixmap(matrix=pdf.Matrix(.86,.86)).save(TMP/f'album{num}.png')
    print(OUT.name,OUT.stat().st_size)

if __name__=='__main__':build()
