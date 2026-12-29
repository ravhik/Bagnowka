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
    text(N,28,'T5 (Opcja A)     •     26.12.2026     /     ZATWIERDZONY',10.2,BROWN,True,'right')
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
    for j,(v,lab) in enumerate([('12 kW','klasa przy B0/W35'),('576 M','wspólna rozdzielnica'),('22U','szafa IT z NAS')]):
        metric(x+j*(w+9)/3,167,(w-18)/3,v,lab)
    details(x,257,w,[
        ('Pompa gruntowa','Rekomenduję NIBE S1156-13 w wersji 3×400 V pod pionem S1 + NIBE PCM S40. Dla budynku z garażem wychodzi 9,97 kW. Zostają trzy sondy po 100 m, zasobnik CWU 400 l i ścienny bufor UKV 60 l (bez ramy K-19).'),
        ('Elektryka i automatyka','Jedna smukła szafa 1100 × 280 × 1950 mm (2 pola × 12 rzędów — bez drabiny, 346/576 M = 39,9% zapasu, W5 w RG). Obok jedna wspólna obudowa stalowa SATEL + KD oraz koryta na 215 kabli.'),
        ('Serwer i nagłośnienie','Szafa IT 22U (600 × 600 × 1120, 15/22U = 31,8% zapasu): krosowanie LAN u góry, zaślepki pośrodku, 3× WiiM Amp na 1 półce 2U, NAS, NVR i UPS (bez BP dzięki BESS EPS) na dole.')],limit=680)
    note(M,720,width,49,'Układ T5 (Opcja A) zatwierdzony przez inwestora 26.12.2026   /   Ściana zach. 100% sucha, stacja WODA 76 cm na płd. (WM + podlicznik WM-OG + filtry 2×10"), SOL w rogu SE, ZM na północy z 42/43 cm luzu.',True)

    start('Funkcja','Dojście i kolejność montażu','Po tynku pozostaje około 7,65 m². Ściana południowa pełna (bez Dz2) mieści przestronną stację wodną i kolektor sond w rogu SE.')
    x,w=visual('A','Widok z D3 w kierunku południowym. Na wprost w rogu SE kolektor SOL i rury w otulinie do PC, pośrodku pozioma stacja WODA 76 cm (WM, WM-OG, filtry 2×10", W7), po prawej RACK 22U w bezpiecznej odległości 1095 mm.')
    details(x,162,w,[
        ('01    Najpierw zbiornik CWU','Otwór konstrukcyjny 920 mm, światło założone 800 mm. Po otwarciu D3 do 90° model przewiduje 717 mm między klamką a ościeżem. Przy Ø700 mm zostaje tylko 8 i 9 mm po bokach.'),
        ('02    Następnie pompa','Wniesienie pionowo od garażu po sprawdzeniu progu. PC stoi bezpośrednio pod pionem S1 z 800 mm pasem serwisu na wprost i dwuwarstwową szyną rurową przy ścianie wschodniej.'),
        ('03    Szafy w częściach','RG 576 M (1950 mm), SATEL+KD i RACK 22U na suchej ścianie zachodniej. Przed RG zostaje 1095 mm, przed RACK 1050 mm. Podczas pracy drzwi D3 zamknięte, bez ryglowania.'),
        ('04    Codzienna obsługa','WM, podlicznik ogrodowy WM-OG, filtry 2×10" i zawór W7 osiągalne wprost bez ruszania szaf. Zmiękczacz ZM stoi sam na ścianie północnej (42/43 cm luzu, pusta ściana do sufitu).')],limit=707,fs=12.9)
    note(M,720,width,49,'Próba obowiązkowa   /   Sprawdzić przejście rzeczywistego gabarytu z króćcami, uchwytami i opakowaniem transportowym. Przy zbyt małym świetle uzgodnić demontaż skrzydła z dostawcą EI30 lub inną wersję zasobnika 400 l.',True)
    start('Ogrzewanie','Pompa ciepła i woda użytkowa','Ściana wschodnia — zero pajęczyny rur, wszystkie piony ułożone w dwuwarstwowej szynie przy ścianie prosto do pionu S1.')
    x,w=visual('C','Widok ściany wschodniej i północnej: w rogu NE zasobnik CWU 400 l z naczyniami NW-CO i NW-W, po prawej PC S1156-13 z NIBE PCM S40 i ściennym buforem UKV 60 l, po lewej czysty zmiękczacz ZM.')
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
    x,w=visual('E','Ściana północna: zmiękczacz ZM stoi sam z 42/43 cm luzu i pustą ścianą nad pokrywą do zasypywania soli, obok syfon, gniazda GN30/GN31 oraz zasobnik CWU 400 l z naczyniami NW-CO i NW-W.')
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
        ('Obieg wtórny P1','CO01 wymaga 516 l/h, CO02 396 l/h, CO03 585 l/h. Suma 1,50 m³/h. Rury CO01 schodzą w szachcie wschodnim pod buforem (ściana północna za ZM pusta!).'),
        ('Bufor UKV 60 l i rozdzielacz','Ścienny bufor powrotny UKV 60 l na ścianie wschodniej eliminuje stalową ramę podłogową K-19. Szafka CO01+LS01 w garażu pod oknem O11 z wolnym dojściem od spodu.'),
        ('Strefy bez chłodu','1.14 i 1.13 nie mają pętli. Fizycznie blokować chłód w garażu. Wspólna strefa sypialni i garderoby wymaga niezależnego zamknięcia CO02.07.')],limit=709,fs=12.65)
    note(M,720,width,49,'Rozruch   /   Porównać wspólną temperaturę zasilania z obliczeniami pętli, które mają spadek 4–8 K. Sprawdzić minimalny przepływ PC oraz zatrzymanie P1 przy braku odbioru.')


def services():
    start('Woda i grunt','Przyłącze wody i rozdział solanki','Każda sonda ma osobne odcięcie, regulację i możliwość płukania. Przepusty w fundamencie wymagają odrębnego detalu konstrukcyjnego.')
    x,w=visual('D','Ściana południowa: kolektor trzech sond SOL z naczyniem NW-DZ 50 l w rogu SE (1095 mm od RACK) oraz pozioma stacja wodna 76 cm z wodomierzem WM, podlicznikiem ogrodowym WM-OG, filtrami 2×10" i siłownikiem W7.')
    details(x,158,w,[
        ('SG1–SG3   /   3 × U po 100 m','Sześć rur PE40: przepust zewnętrzny SOL-IN X=1400 (poza słupem T-0.8), dalej pod płytą na −1,5 m do narożnika SE (1095 mm od RACK — bez ekranu OD). Dobór 0,67 l/s, 33–49 kPa wobec 69 kPa.'),
        ('Naczynia i szczelność','Przy 650 l i rozszerzeniu 2% potrzeba 39 l nominalnie. Rezerwuję NW-DZ 50 l w narożniku SE nad SOL. Dla CO i CWU po 25 l nad CWU 400 l. Glikol zbierać oddzielnie.'),
        ('Chłodzenie pasywne','Fabryczny moduł NIBE PCM S40 na ścianie nad PC S1156-13. Izolacja paroszczelna. Woda co najmniej 18°C i 2 K powyżej punktu rosy. Zanik pomiaru lub zasilania odcina chłód sprzętowo.'),
        ('Stacja wodna 76 cm (płd.)','Poziomy wodomierz główny WM na konsoli U (PN-EN ISO 4064), EA, siłownik W7, poziomy podlicznik ogrodowy WM-OG przed zmiękczaczem (kran ZO2 przy grillu i ZG-BR w garażu) i podwójny filtr 2×10" (20 µm + CARBON).')],limit=708,fs=12.65)
    note(M,720,width,49,'Softcab 35   /   Zasilanie ze stacji WODA idzie pod posadzką w otulinie (−195 mm) prosto za ZM, a woda miękka nisko za CWU do pionu w rogu NE. Syfon popłuczyn z przerwą powietrzną tuż obok ZM.',True)

    start('Rozdzielnica','Jedna smukła rozdzielnica 576 M i wspólna obudowa SATEL+KD','Na suchej ścianie zachodniej stoją RACK 22U, jedna obudowa SATEL+KD i smukła szafa RG 576 M z pełnymi korytami kablowymi na 215 przewodów.')
    x,w=visual('B','Ściana zachodnia 100% sucha: RG 576 M (1100×280×1950, bez drabiny), wspólna obudowa SATEL+KD (400×850×160, lico na +1950) i RACK 22U (600×600×1120) pod korytami T01-E (180×60) i T01-T (140×60).')
    details(x,158,w,[
        ('576 M   /   dwa pola po 12 rzędów','Zajęte 346 z 576 M = 39,9% zapasu, dwa rzędy wolne (trzy moduły IO w całej szafie, jeden SW-DIN, bez bramek GW, rozłącznik W5 na szynie DIN). Wysokość 1950 mm — obsługa bez drabiny. Oś rozłącznika głównego +1440 mm.'),
        ('Podział i koryta na 215 kabli','Zachować rozdział sekcji RG-E, RG-A i R-AUT, torów N, B1 i B2 oraz SELV/230 V. Dwa pionowe kanały stalowe 260×95 nad RG (110 kabli), 125×65 nad SATEL (54 kable) i 165×80 nad RACK (51 kabli).'),
        ('Jedna obudowa SATEL + KD','Stalowa szafka 400 × 850 × 160 mm (+1100…+1950, wyrównana górą z RG) mieści INTEGRA 128 Plus, 8× INT-E, INT-IORS, ETHM-1 Plus i bufor KD. Bez wnęk w ścianach nośnych i REI 60.'),
        ('Sterowanie lokalne','LED kuchni na R-AUT/PWM1, bez dodatkowego modułu. S2 na drugim wyjściu DIM2. Przy awarii sterownika: łącznik RĘKA dla Ku4, przycisk dla J4 i zapasowy boneIO. Działa lokalnie L0/L1 bez Home Assistant.')],limit=708,fs=12.65)
    note(M,720,width,49,'Warunek prefabrykacji   /   Przeliczyć szerokości aparatów z konkretnej serii, nagrzewanie, IP, zwarcia, zabezpieczenia i listwy rozdzielcze. Zostawić dostęp do górnych rzędów ze stabilnego podestu. Zapas 39,9% dotyczy całej rozdzielnicy.',True)


def electrical():
    right=M+half+GAP
    start('Zasilanie i alarm','Co ma działać bez serwera','Próby zaczynamy bez Home Assistant, Internetu i połączenia między szafami. Następnie odłączamy zasilanie podstawowe.')
    details(M,159,half,[
        ('W5   /   sprężarka i automatyka pompy',
         'Wariant zasilania B1 przez RG-Q31, C116 do rozłącznika QS-PC. W projekcie rev2 zapisano C16 3P i RCD typu B 30 mA. Trzeba zweryfikować je dla S1156-13, źródła rezerwowego i rzeczywistych przewodów. PC-AUT i zestaw strefowy LS01 pozostają na RA-Q10.'),
        ('W6   /   blokada grzałki',
         'Zostawić C117 z RG-Q05 jako opisaną rezerwę bez napięcia. Nie wprowadzać dwóch zasilań do pompy. Na EPS wymagana sprzętowa blokada dogrzewania, skuteczna także w trybie awaryjnym. Gdy nie da się tego wykazać, wstrzymać pracę pompy z EPS.'),
        ('Sterowanie pompy ciepła',
         'C300 to Ethernet i Modbus TCP. Z RG IO2 trzy izolowane styki dla EVU oraz obu wejść SG. Dwie pary C418 do SG i osobna para T1-07 do EVU. C432 zostaje jako rezerwa. Strefami podłogówki steruje boneIO (P-283).'),
        ('Światło i cyrkulacja',
         'CZ5 uruchamia PG1 przez R-AUT IO1. Druga oprawa PG2 ma ręczny łącznik Ł-T1. Obydwie są na RA-Q02. Przyjęto około 221 lx na oprawę i 441 lx łącznie. GN30 przez przekaźnik, GN31 zasilane stale. Pompa cyrkulacji pracuje według lokalnego harmonogramu.')],limit=707,fs=12.8)
    details(right,159,half,[
        ('SATEL   /   72 z 104 wejść',
         'INTEGRA 128 Plus z ośmioma INT-E. Trzy INT-IORS (kaseta, RPral, RP1) dają 24 wejścia i 24 przekaźniki dla świateł. Zajęte 72 ze 104 linii, wolne 32. ETHM-1 Plus i bufor kontroli dostępu osobno.'),
        ('Zalanie   /   zamknięcie do 15 sekund',
         'Z34–Z41 wyzwalają zamknięcie W7. OUT1 i OUT2 zachować dla sygnalizatora, OUT7 i OUT8 dla interfejsu napędu z podtrzymaniem. Sprawdzić ręczne sterowanie, równoczesny alarm i obie krańcówki. Ponowne otwarcie dopiero po usunięciu przyczyny.'),
        ('C120 i rezerwa energii',
         'C120 przewidzieć na sygnały. Osobno doprowadzić zasilanie napędu T1-06. Przy 17 Ah, 80% pojemności i 15 min alarmu 2 A zostaje ok. 612 mA na pozostałe odbiory w dozorze. Warunkiem odbioru jest próba 12 h z późniejszym alarmem i zamknięciem W7.'),
        ('Awaria w pomieszczeniu',
         'Niezależne sondy w tacy OC pod naczyniem CO i TD przy przejściach solanki. Styki alarmowe do RG IO2.DI09 i DI10. W7 odcina wodę pitną. Detekcja glikolu wymaga oddzielnej reakcji układu pompy i lokalnego alarmu.')],limit=707,fs=12.8)
    note(M,720,width,49,'Odbiór   /   Wykazać skuteczność ochrony dla każdego źródła, sprawdzić zrzut obciążeń, kolejność powrotu po awarii i stan po restarcie sterowników. Sam sygnał programowy nie wystarcza do blokowania grzałki.',True)

    e=elec()
    start('Szafa sieciowa','Rozmieszczenie sprzętu IT (22U)','Szafa 19″, 600 × 600 × 1120 mm z cokołem 60 mm. Krosowanie LAN u góry pod korytem, w środku czyste zaślepki wentylacyjne, na dole ciężki sprzęt.')
    table(M,162,[92,half-92],['Zakres U','Wyposażenie i obsługa'],[
        ['22','Półka Router / firewall + mini-PC Home Assistant + FO/ONT.'],
        ['16–21','SPD LAN 16 torów, trzy panele PP (72 porty), SW-A PoE+ 24 i SW-B LAN 48 — krótki dostęp z koryta T01-T.'],
        ['09–15','7U wolne (31,8% zapasu) — perforowane czarne zaślepki wentylacyjne i swobodny przepływ powietrza.'],
        ['07–08','Jedna wspólna półka 2U dla 3 × WiiM Amp obok siebie (strefy parteru 1–3, zasilanie z pionowego PDU 0U).'],
        ['06','NAS Synology RS422+ (1U, krótka obudowa).'],
        ['04–05','NVR ONVIF RAID1 (2U, 7 kamer).'],
        ['03','PDU1 za UPS (12 gniazd).'],
        ['01–02','UPS online 2 kVA (podtrzymanie na przełączenie BESS EPS ≤20 ms; bez zewnętrznej baterii BP).']],12.15)
    note(M,648,half,103,'Pojemność   /   15U zajętych z 22U (31,8% zapasu). Głębokość 600 mm z zapasem na wtyki; brak zewnętrznego BP skraca obciążenie i gabaryt, ponieważ cały dom ma BESS 13,8/16,6 kWh z EPS.',True)
    details(right,161,half,[
        (f'{LOADS["PP"][0]} linii na 72 miejsca',
         f'SW-A ma {LOADS["SW-A"][0]} przydziałów na 24 porty. SW-B ma {LOADS["SW-B"][0]} na 48. Łącze między nimi przez SFP+. Dwa przełączniki DIN po 11 z 16 portów. Drugą drogę do każdego z nich uaktywnić dopiero po teście ochrony przed pętlą. Przy awarii LAN sterowanie lokalne ma działać nadal.'),
        ('Sieci i dostęp',
         '10 zarządzanie, 20 dom, 30 automatyka, 40 kamery i wideodomofon, 60 serwery. Oddzielić gości. Zezwolić jedynie na wymagane połączenia. Bez bezpośredniego dostępu z Internetu do kamer, NAS i Home Assistant. Dostęp zdalny przez VPN.'),
        (f'PoE   /   {-(-LOADS["PoE W"][0]*5//4)} W na 600 W',
         '15 urządzeń z zasilaniem PoE. Wśród odbiorników cztery punkty Wi-Fi, siedem kamer, furtka, panel i bramki. Dla dziewięciu torów wychodzących poza budynek sprawdzić ochronę przepięciową, uziemienie, ekran i koordynację na obu końcach.'),
        ('Oświetlenie   /   cyfry z arkuszy 24, 25 i 31',
         'Trzy moduły boneIO ESP 32×10 A mają 48 wspólnych zacisków. Każda para wyjść ma jedno źródło. Dla siłowników, bram, gniazd i wejść różnych urządzeń potrzebne są odpowiednie stopnie pośrednie. Przekaźnikami sterują lokalne wejścia i reguły.')],limit=750,fs=13.05)

    start('Dane, dźwięk i UPS','NAS w szafie, cisza przy biurku','Kopie danych, monitoring i automatyka działają niezależnie. Utrata jednego urządzenia nie powinna zatrzymać pozostałych usług.')
    for j,(v,lab) in enumerate([(f"{e['out']:.0f} W",'wyjście UPS z PoE'),(f"{e['heat']:.0f} W",'ciepło z szafy IT'),(f"{e['total']:.0f} W",'ciepło w całym 1.14'),('1,75 kW','cel mocy jawnej AC-T')]):
        metric(M+j*(width+22)/4,163,(width-66)/4,v,lab)
    details(M,245,half,[
        ('Synology RS422+   /   U9',
         'Krótka obudowa 1U z czterema kieszeniami, zasilana z UPS. Przewody C203 i C204 do biurka w 1.04. Dwa kolejne są przy TV. Osobny komputer na SSD dla HA i MQTT. Kopię danych oraz konfiguracji trzymać także offline poza domem i próbnie ją odtworzyć.'),
        ('Monitoring   /   U7–8',
         'CAM01–06 i CAM08–10 na zewnątrz, CAM07 w garażu. NVR z ONVIF S/T i dwoma dyskami, np. 2 × 8 TB w RAID 1. Dziesięć kamer i domofon, 4 Mbit/s przez 14 dni: 6,65 TB, z narzutem 7,98 TB. Rejestrator 16-kanałowy, 8 TB użytecznie i zmierzyć zapis po zmroku.'),
        ('Multiroom   /   U12–17',
         'AU01–02 kuchnia stereo, AU03 łazienka z sygnałem mono na jednym kanale, AU04 jeden głośnik na tarasie, też mono. Nie łączyć końcówek mocy. Strefy 4 i 5 zostają w 2.07. Amplituner kina w salonie pracuje lokalnie, niezależnie od tych pięciu stref.')],limit=709,fs=12.85)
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
        ['04   Wentylacja','Wywiew i transfer po 30 m³/h, skropliny po stronie mokrej. Brak podwieszanego sufitu.','TR-114 to kratka pęczniejąca EI 30 w ścianie od spiżarni, 110 cm² czynnej powierzchni, H 300. Zawór W-1.14 w tej samej ścianie, H 2690. Sprawdzić bezpieczeństwo czynników PC i AC-T. Nie podcinać D3.'],
        ['05   Elektryka','RG-E, RG-A i R-AUT w jednej obudowie. N, B1 i B2 zachowują własne funkcje.','Obliczyć selektywność, zabezpieczenia i bilans każdej fazy dla układu 3×32 A oraz każdego trybu rezerwowego. Wykonać schemat jednokreskowy, potwierdzić podział obwodów i blokadę grzałki.'],
        ['06   Integrator','Sterowanie lokalne L0/L1. Oddzielny NAS, NVR, HA oraz nagłośnienie.','Uzgodnić mapę kanałów z pokojami, zweryfikować działanie po zaniku LAN, alarm, krańcówki, awarie baterii, a także przepusty i ograniczniki przepięć na połączeniach z ogrodem.'],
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
