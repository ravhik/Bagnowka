from tabele import *
import pymupdf as fitz
import io,shutil
from PIL import Image,ImageOps
D=sheetrows()
fontdir=P('C:/Windows/Fonts')
ff=[fitz.Font(fontfile=str(fontdir/f)) for f in ('arial.ttf','arialbd.ttf')]
ink='183246';slate='496576';white='FFFFFF';accent='007363';pale='E8F2EF';muted='F2F5F5';warn='A94322'
def col(h):return tuple(bytes.fromhex(h)[k]/255 for k in range(3))
def text1(p,x,y,s,size=11,bold=0,c=ink):
 p.insert_text((x,y),str(s),fontname='Fa'+str(bold),fontsize=size,color=col(c))
def rect(p,x,y,w,h,c):p.draw_rect((x,y,x+w,y+h),fill=col(c),color=None)
def lines(s,width,size,bold=0):
 L=['']
 for word in str(s if s!=None else '—').replace('\n',' ').split():
  if ff[bold].text_length((L[-1]+' '+word).strip(),fontsize=size)>width:
   if L[-1]:L.append('')
   while ff[bold].text_length(word,fontsize=size)>width:
    m=1
    while ff[bold].text_length(word[:m+1],fontsize=size)<=width:m+=1
    L[-1]=word[:m];L.append('');word=word[m:]
  L[-1]=(L[-1]+' '+word).strip()
 return L
def paragraph(p,x,y,w,s,size=12,c=ink,bold=0):
 for line in lines(s,w,size,bold):text1(p,x,y,line,size,bold,c);y+=size*1.36
 return y
def pic(p,f,box):
 im=Image.open(f).convert('RGB');im.thumbnail((2160,1800))
 stream=io.BytesIO();im.save(stream,'JPEG',quality=92,subsampling=0)
 p.insert_image(fitz.Rect(box),stream=stream.getvalue())
class PDF:
 def __init__(self):self.d=fitz.open();self.toc=[]
 def page(self,sec,title,note='',toc=True,wh=(1191,842)):
  W,H=wh
  p=self.d.new_page(width=W,height=H)
  for n,a in enumerate(ff):p.insert_font(fontname='Fa'+str(n),fontbuffer=a.buffer)
  if toc:self.toc.append([1,title,len(self.d)])
  text1(p,38,34,'BAGNÓWKA     /     D01     +     '+sec.upper(),11,1,accent)
  text1(p,W-275,34,'16.12.2026    /    DO UZGODNIEŃ',10,1,warn)
  text1(p,38,73,title,25,1)
  if note:text1(p,38,96,note,11,0,slate)
  rect(p,38,H-41,W-76,1,'CBDADA')
  text1(p,38,H-20,'BIAŁYSTOK    /    DZ. 21/27      •      P4 F     /     PD07B + PD09      •      WYMAGA SPRAWDZENIA BRANŻOWEGO',9,1,slate)
  text1(p,W-90,H-20,f'{len(self.d):03}',10,1,accent)
  return p
 def table(self,sec,title,note,headers,rows,weights,fs=10.4):
  widths=[v*1115/sum(weights) for v in weights]
  def start(first):
   p=self.page(sec,title+('' if first else '   /   ciąg dalszy'),note,first)
   x=38;h=15+max(len(lines(a,l-12,fs,1))*fs*1.36 for a,l in zip(headers,widths))
   rect(p,x,113,1115,h,ink)
   for a,l in zip(headers,widths):paragraph(p,x+6,123+fs,l-12,a,fs,white,1);x+=l
   return p,113+h
  p,y0=start(True)
  for z,row in enumerate(rows):
   assert len(row)==len(headers)==len(widths),(title,row)
   h=12+max(len(lines(a,l-12,fs,int(n==0)))*fs*1.36 for n,(a,l) in enumerate(zip(row,widths)))
   if y0+h>791:p,y0=start(False)
   assert y0+h<=798
   if z%2==0:rect(p,38,y0,1115,h,muted)
   x=38
   for n,(a,l) in enumerate(zip(row,widths)):
    paragraph(p,x+6,y0+6+fs,l-12,a,fs,accent if not n else ink,int(n==0));x+=l
   rect(p,38,y0+h-.4,1115,.4,'CDDDDB');y0+=h
 def prose(self,sec,title,note,blocks):
  p=self.page(sec,title,note);yy=[128,128]
  for z,(h,st) in enumerate(blocks):
   c=z//math.ceil(len(blocks)/2);x=38+c*574
   yy[c]=paragraph(p,x,yy[c],520,h,16,accent,1)+5
   yy[c]=paragraph(p,x,yy[c],525,st,13,ink)+28
  if max(yy)>829:raise ValueError((title,yy))
 def add(self,path,title):
  used.add(path)
  with fitz.open(path) as a:
   self.toc.append([1,title,len(self.d)+1]);self.d.insert_pdf(a)
 def finish(self,name):
  self.d.set_toc(self.toc);self.d.set_metadata({'title':name.replace('_',' '),'subject':'Dokumentacja koordynacyjna D01 • bez dopuszczenia do realizacji'})
  self.d.save(out/(name+'.pdf'),deflate=True,garbage=4);print(name,len(self.d),flush=True);self.d.close()
def designs():
 r=PDF()
 for a in range(1,3):
  for m,t in [('A','Meble i obudowy'),('L','Światło i klawisze'),('G','Gniazda i zasilanie'),('T','LAN, audio i SATEL'),('H','HVAC i automatyka')]:
   k=m+'0'+str(a);r.add(out/'05_CAD/PDF'/(k+'.pdf'),k+'   /   '+t)
 r.finish('01_Rzuty_A2_1-50')
def catalog():
 r=PDF()
 for n,v in rooms.items():
  rr=[t for t in points if t[1]==n]
  note='Osie 1/A    /    X, Y i H od posadzki w mm    /    długość odcinka w m    /    D- oznacza przyjęcie do sprawdzenia    /    '+str(len(rr))+' ID'
  rows=[]
  for t in rr:
   a,b1,l=route(t)
   desc=t[6] if not t[12] or t[12]=='—' else t[6]+' • '+t[12]
   rows.append([t[0],('L' if t[2]=='K' else t[2])+'0'+n[0],t[3],t[4],t[5],desc,t[7]+' • '+t[8],t[9],t[10]+' / '+a,b1,l])
  r.table('Karty pomieszczeń',n+'    /    '+v['nazwa'],note,['ID','Rzut','X','Y','H / detal','Funkcja i dostęp','Źródło i sterowanie','Obwód','Tor / od','Przewód','m'],rows,[78,40,52,55,78,246,177,88,102,126,52],10.1)
 r.finish('02_Karty_22_pomieszczen')
def mono(r):
 for pref,location in [('RG','Garaż 1.15'),('RA','R-AUT 1.14'),('RPral','Pralnia 1.03'),('RP1','Poddasze 2.07')]:
  data=[x for x in sorted(circ.values()) if x[0].split('-')[0]==pref]
  for chunk in range(0,len(data),17):
   p=r.page('E   /   Rozdział energii',location+'    /    '+pref+'    •    '+data[chunk][0].split('-')[-1]+' – '+data[min(chunk+16,len(data)-1)][0].split('-')[-1],
   'Schemat funkcjonalny odpływów    /    numer grupy RCD jak w rev2    /    kW wg obwodu    /    szyna N oznacza sekcję sieciową')
   for x,t in zip((40,116,227,312,478,609,720,1083),('Szyna','Odpływ','Faza','Zabezpieczenie','RCD / grupa','Przewód','Funkcja','kW')):text1(p,x,128,t,10,1,slate)
   for a,t in enumerate(data[chunk:chunk+17]):
    k,bus,ph,desc,prot,rcd,cab,pw,rev=t;Y=152+37*a
    if a%2==0:rect(p,38,Y-14,1115,36,muted)
    rect(p,40,Y-10,46,22,accent if bus=='B1' else ink if bus=='N' else warn)
    text1(p,48,Y+5,bus,10,1,white)
    rect(p,86,Y,25,1.3,slate);text1(p,116,Y+5,k,10,1);text1(p,227,Y+5,ph,10)
    p.draw_line((268,Y),(279,Y),color=col(ink));p.draw_line((279,Y),(296,Y-7),color=col(ink));p.draw_line((296,Y),(308,Y),color=col(ink))
    for x,wid,st in [(312,161,prot),(478,124,rcd),(609,108,cab),(720,352,desc)]:
     sz=10
     while len(lines(st,wid,sz))>2 and sz>8:sz-=.4
     paragraph(p,x,Y-1,wid,st,sz)
    text1(p,1083,Y+5,str(pw).replace('.',','),10,1,accent)
   text1(p,40,788,'Kolejność funkcjonalna. Połączenia aparatów, tory N/PE, SPD, prądy zwarciowe i selektywność wymagają sprawdzenia przez WE przed prefabrykacją.',10,1,warn)
def report():
 r=PDF()
 p=r.page('Wnętrza   /   elektryka   /   automatyka','Dom jednorodzinny w Białymstoku','Dokumentacja techniczna do koordynacji    •    parter i poddasze    /    wydanie D01')
 pic(p,out/'04_Wizualizacje/Aksonometria_1.png',(560,119,1150,741))
 text1(p,38,162,'Zakres wydania',18,1,accent)
 y0=205
 for a,info in [('22 pomieszczenia','Rzuty mebli, obudów i instalacji w skali 1:50. Karty pomieszczeń łączą położenie z obwodem i torem.'),('436 punktów   /   87 obwodów','Obwody obejmują też odpływy wspólne i zewnętrzne rev2. Teren i dach pozostają w zakresie powiązań z budynkiem.'),('13 scen   /   26 stacji klawiszowych','Sterowanie miejscowe, praca bez sieci, reakcje na utratę zasilania oraz wymagania dla uruchomienia.'),('Status wydania','Inwestor przyjął układ P4 F oraz PD07B z siłownią PD09. Układ wymaga uzgodnień branżowych. Nie rozpoczynać robót na podstawie tego wydania.')]:
  y0=paragraph(p,38,y0,470,a,15,ink,1)+6;y0=paragraph(p,38,y0,466,info,13,slate)+34
 rect(p,38,685,460,1,slate);text1(p,38,711,'Projektant',11,0,slate);text1(p,280,711,'Sprawdzający',11,0,slate)
 text1(p,38,767,'DZ. 21/27    /    OBRĘB 0015    /    BAGNÓWKA',11,1,accent)
 r.prose('01   /   Podstawy','Jak korzystać z dokumentacji','Decyzje o układzie przestrzennym są oddzielone od zgód branżowych.',[
 ('01   Rzuty i karty','Na arkuszu A znajdź mebel, na L oświetlenie, klawisze i napędy, na G zasilanie, na T teletechnikę, na H automatykę sanitarną. Końcówka 01 oznacza parter, 02 poddasze. W karcie odszukaj ID i tor. Arkusze Obwody, Tory i IO w skoroszycie pokazują dalszy przebieg.'),
 ('02   Współrzędne','Początek w przecięciu osi 1/A, X na wschód, Y na północ. Poziom gotowej posadzki poddasza +3230 mm. Ściany pokazano w rdzeniu, wyposażenie wg obrysów. H oznacza oś osprzętu, płaszczyznę oprawy lub opis detalu. Dla linii LED wskazano początek profilu. Pozycje opisowe wymagają domiaru.'),
 ('03   Podstawa parteru','P4 F i brief P4 mają pierwszeństwo w strefie dziennej i spiżarni. W pozostałych pomieszczeniach przyjęto E0, E2, E4B i E5 z Projekt wnetrz. P4 zachowuje półwysep 2400 × 1000, trzy hokery i kamienny bok. Kominek narożny v3. TV na płytkiej zabudowie bez wnęki.'),
 ('04   Podstawa poddasza','PD01–PD06 określają rozwój programu. Zastosowano model PD07B i funkcje RP1 z PD07. PD08 i PD09 dotyczą 2.06. P-144 zastępuje dobór elektrycznego wyciągu. Pozostaje wyciąg mechaniczny T04. Nie przewidziano GN-T04 ani QT. Wydanie zawiera indeks zmian ID wszystkich rewizji.'),
 ('05   Źródła instalacji','Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md, rozdziały 0–5, ze zmianami wg zlecenia rev2 A1–A6 i projektu wykonawczego rev2. Obwody P4 oraz PD07 zastępują odpowiednie rekordy. Korekty D01 oznaczają propozycje. Zachować identyfikatory źródłowe z wyjątkiem jawnie opisanych podziałów grup.'),
 ('06   Branże sanitarne','Użyto obliczeń pętli, bilansu wentylacji i osi przyborów z Projekt sanitarny. Współrzędne przyborów IS służą do porównania. Po zmianach mebli wymagają korekty projektu IS. Łącznie 480 m³/h nawiewu i 480 m³/h wywiewu w trybie podstawowym. Okap i kompensacja osobno.')])
 r.prose('02   /   Wstrzymania','Decyzje przed wytyczeniem','Czerwone pola w dokumentacji źródłowej i otwarte zgody zachowują swój status.',[
 ('D4 i S1   /   architekt, IS','W P4 F przejście dla osoby z torbami ma 699 mm wobec wymogu 750 mm. Jest to błąd scenariusza 2. Rekomendacja Z-1 to otwór 950 zamiast 800 mm, po uzgodnieniu nadproża. Przesunięcie S1 poza otwór wymaga Z-3. Bez decyzji wstrzymać podejścia i zabudowę. Nie wykonano wnęki Z-2.'),
 ('Podpora i W17   /   konstruktor','Wariant B wymaga decyzji w sprawie osi podpory X 16840, Y −12335. Nie naruszać słupa ani ściany. Niezależne podparcie W17 na SP07 nad lustrem, odprowadzenie skroplin i dostęp do filtrów uzgodnić z IS. Sprawdzić zgodność jednostki ze wspólnym AC-Z.'),
 ('RP1 i GN43   /   elektryk','Obrys RP1 1100 × 1300 × 250 mm z polem 11 × 24 moduły jest rezerwą przestrzenną. Potwierdzić miejsce na zaciski, odprowadzenie ciepła i bezpieczną obsługę pod skosem. GN43 na B2 grozi nagłym zatrzymaniem bieżni. Warunek uruchomienia to ocena DTR i uzgodnienie bezpiecznego zatrzymania lub zmiana zasilania po przeliczeniu.'),
 ('Moc i zabezpieczenia   /   WE','Nie przenosić wyniku bilansu rev2 na nowe obwody. Przed prefabrykacją uzgodnić podział faz, dane OSD, wyłączenie przy zasilaniu z EPS i agregatu, projekt ochrony przepięciowej, parametry zrzutów i rezerwę mocy. Rozdział E podaje przypadki krytyczne.'),
 ('Strefy mokre i sauna   /   WE, IS','Zamrozić obrysy pryszniców, wanny, stałych przegród i wyprowadzeń wody. Wyznaczyć strefy w planie i przekroju, potwierdzić dopuszczenie punktów, stopień ochrony i połączenia wyrównawcze. W 2.03 sprawdzić kubaturę sauny z przeszkleniem, DTR pieca, temperatury przewodów i AU07.'),
 ('CO i okap   /   WE, IS','Rozstrzygnąć TS08, TS11, TS17 i stronę CO02 przed trasowaniem. Przepusty okapu i wlot powietrza tylko po Z-7 i sprawdzeniu konstrukcji. Lokalizacja KN-1.11 wg P4 różni się od nawiewu przy podłodze w IS. Zachować sprzętową blokadę K-OK. Zgody Z-1–11 w skoroszycie.')])

 gk=[
 ['1.09–11','Strefa dzienna','Bez sufitu podwieszanego. Oświetlenie w stropie tylko po akceptacji puszek. LED w maskownicach, meblach i stopniach.','Zapewnić dostęp do LZ-S, LZ-J oraz złącz za RTV. Kominek wyłącznie w systemie dopuszczonym przez producenta wkładu.'],
 ['1.10','Pod schodami','HA1 i KL25 na stałym panelu X 6600, Y −9615, H 1440 i 1100. Podział ZS wg A01.','Przed zamknięciem sprawdzić przejście PoE, rezerwy i trasy J2 oraz obsługę robota GN17.'],
 ['1.11 / 13','S1-OB i ukryte D4','Zdejmowana osłona pionu. Z-3 przed montażem. Przejście przez KB-2 pozostaje wolne.','Nie prowadzić przewodów przez ruchomy front. Gniazda do obsługi z sąsiednich modułów.'],
 ['1.05 / 08','Lustra i stelaże','Rewizje do armatury i zasilacza WC3. Nie zamykać połączeń wymagających obsługi.','Przed płytkami uzgodnić hydroizolację, mocowania i wyprowadzenie maty. Sprawdzić ogrzewanie ścienne CO02.06 i .11.'],
 ['2.01','H07 i H09','Osłony przy siedzisku i kanałach. Zachować demontaż bez naruszenia balustrady.','Nie zasłaniać światła KN1 i KN2 ani dostępu do kanału.'],
 ['2.03','A06 i A14','Zsyp i przegroda przy natrysku. H 2080 i 2100 mm, obrysy wg arkusza Wnętrza.','Sprawdzić otwarcie, strefy mokre i rewizję. Nie wkładać zasilaczy w niedostępne pole.'],
 ['2.05','M06','X 16710–17475, Y −12682…−12205 mm. Narożnik do skosu wg PD07B.','Najpierw pomiar i zgoda WK. Skontrolować GN69, blat oraz obrys słupa przed profilem.'],
 ['2.06','T17 i pole Si1','Osłona X 13020–13445, Y −12842…−10947 mm. Lokalna płaszczyzna H 2650 ma uskok wg PD09.','Pole warunkowe P-129. Mocowania trzech szyn do niezależnego podłoża. Rewizja pionu, bez wiercenia w instalacje.'],
 ['2.07','Pole wywiewu','Lokalne pole H 1640, X 5325–5675, Y −11270…−10947. AHU na zachodzie z serwisem od wschodu.','Nie zawężać pola wymiany filtrów, obsługi RP1 ani dostępu do rozdzielacza CO03.']]
 r.table('A   /   Wnętrza','Zabudowy GK i dostęp serwisowy','Wytyczne koordynacyjne. Układ profili, klasy przegród, rewizje, warstwy i nośność systemu wymagają projektu detali.', ['Strefa','Element','Geometria i rozwiązanie','Przed zakryciem'],gk,[94,152,408,461],12)
 r.prose('E   /   Zasilanie','Rozdział zasilania i trasy','Założenia źródłowe rev2, arkusze E08, E10–E14. Potwierdzić z warunkami OSD i kartami urządzeń.',[
 ('Przyłącze i źródła','Wg E10-2 przyłącze 22 kW, 3 × 32 A gG, 230/400 V, WLZ C308 YKY 5×16 Cu. Zlecenie rev2 A1 zastępuje v1 D11. Weryfikacji wymagają sieć i impedancja w złączu, GSU, rozdział PEN, parametry zwarciowe i warunki wyłączenia dla każdej konfiguracji źródeł.'),
 ('Garaż i rezerwa','RG-E i RG-A w 1.15. N oznacza sekcję sieciową. B1 podtrzymuje wybrane odbiory, B2 jest odrzucana przez K-B2. Projekt rev2 zakłada EPS W10, bypass i wejście agregatu tylko do sekcji rezerwowej. Przed zakupem sprawdzić moc na fazę, prąd rozruchowy, czas przełączenia, blokady źródeł i sposób pracy przewodu neutralnego.'),
 ('Rozdział do szaf','R-AUT 1.14 z RG-Q01 przez C449 i z RG-Q32 przez C450. RPral 1.03 z RG-Q33 przez C020. RP1 2.07 z RG-Q34 przez C188 i osobny tor sauny z RG-Q02 przez C451. Osobne grupy RCD według E11. Nie łączyć szyn neutralnych za różnymi RCD.'),
 ('Trasy i przepusty','E08 rev2 jest podkładem dla tras głównych. Rezerwa pionu przy 1.14 wg E0 X 2920, Y −8800. Tory mocy, sygnały, SELV i LAN prowadzić rozdzielnie. Przecięcia planować prostopadle. Sprawdzić osie stropowe z kanałami, pętlami i zbrojeniem. Bez zgody WK nie wykonywać przewiertów.'),
 ('Ochrona','Wymaganie projektu dla odbiorów końcowych to ochrona 30 mA, dobór typu wg odbiornika i DTR. W8 ma w rev2 typ B oraz wymaganie kontroli składowej stałej. W9 wyłącznie rezerwa. Dla falownika, pompy, napędów i sauny sprawdzić kompatybilność. Dobór SPD i układ uziemienia zweryfikować łącznie z LPS i PV.'),
 ('Odcinki i długości','Tory podają relację od–do. Długości wg źródeł albo założeń D01 wymagają pomiaru po wytrasowaniu. Dla panelu pierwszeństwo ma rozdzielony zapis z arkusza Tory. Wspólny ID zasilania szyny, podwójnego zestawu lub maty nie oznacza kolejnego kabla. Zasilanie 230 V oraz PoE wymagają oddzielnej przestrzeni montażowej.')])
 mono(r)
 r.table('E   /   Obciążenie','Co obciąża każdą fazę','Próba skrajna. Jednoczesność 1, cos φ = 1, 3F symetryczne, tylko wskazane obwody. W kolumnie zapasu odniesienie do 32 A.',* [D['Obciążenia'][0],D['Obciążenia'][1:]],[200,358,67,70,70,70,82,140],12)
 r.prose('E   /   Ocena techniczna','Wnioski z obliczeń','Do sprawdzenia na rzeczywistych danych sieci, odbiorników i tras. Obliczenia orientacyjne nie zwalniają obwodów do realizacji.',[
 ('Fazy i jednoczesność','Przy W4 rozłożonej symetrycznie, GN21, GN19, GN24 i obwodzie blatu RA-Q09 włączonych z pełną mocą L3 osiąga 32,4 A. Z sauną 41,1 A. Po odłączeniu sauny nadal pozostaje 32,4 A. Wariant do obliczeń WE to przeniesienie RA-Q24 na L2. W pierwszej próbie prąd L2 wzrasta do 28,9 A, L3 maleje do 23,7 A. Nie zmieniono faz w dokumentacji.'),
 ('Ograniczenia modelu','Wiele płyt pobiera moc niesymetrycznie. Potwierdzić konfigurację W4 i ograniczenie mocy w DTR. Pełny bilans wymaga pozostałych odbiorów, scenariuszy zimowych, rozruchów oraz dostępnej mocy EPS na fazę. Suma odpływów obejmuje też obwody nadrzędne i nie stanowi mocy domu.'),
 ('PMS   /   bez Home Assistant','Wg rev2 LM01 → GW-RG → RG/IO2. Ograniczać kolejno ładowanie BESS, W8 przez DLB, odbiory terenowe, jacuzzi, W6, W15, B2 i sprężarkę przez EVU. Wartości źródłowe 30 A przez 5 s i 32 A przez 2 s wymagają potwierdzenia z wkładką, zwłokami i bezpiecznym zachowaniem przy utracie LM01.'),
 ('Model obwodów','Arkusz Obliczenia stosuje B2, Cu PVC przy 30°C, ρ = 0,0225 Ω·mm²/m, bez korekt grupowania. Ib = P / (U × cos φ), dla 3F także dzielenie przez √3. Cos φ wg tabeli. Dla odcinka ΔU% = 100 kρLP / (SU²), k = 2 dla 1F i 1 dla 3F. L to najdłuższy rozpoznany ciąg AC. Bez części zasilającej.'),
 ('Pętla i selektywność','Przesiewowo Zs = 0,5 + 2ρL/S, próg roboczy 0,8 × 230/Ia, Ia = 5 In dla B i 10 In dla C. RG-Q01, Q11, Q22 i Q34 przekraczają próg modelowy. Nie stanowi to wyniku pomiaru. Sprawdzić też C40 za gG 32 A, czasy, zdolność zwarciową, PE i pracę wyspową. Puste pole oznacza brak podstaw do obliczeń.'),
 ('LED 24 V','C178 z C358, 23 m, całe 80 W na końcu. Dla 2,5 mm² spadek przy przyjętej rezystywności wynosi 5,75%, dla 4 mm² 3,59%. Zmierzyć rzeczywisty podział Si2 i zweryfikować krótsze zasilanie. Potwierdzić J3, Ku3 i Ku2 powyżej granicy 12 m z D2 v1. Nie przyjmować rezerwy kanałów ani mocy zasilaczy bez kontroli.')])
 r.prose('SH   /   Sterowanie','Co działa po utracie sieci','Założenia v1 D1–D14 z późniejszymi zmianami. Zachować niezależność zabezpieczeń i sterowania lokalnego.',[
 ('L0   /   funkcje sprzętowe','SATEL steruje zaworem W7 i sygnalizacją. Wymaga potwierdzania położenia. STOP AHU, zrzuty, praca kominka i okapu oraz zezwolenie sauny mają pierwszeństwo nad scenami. Czujniki dymu, ciepła i CO dobrać do funkcji i DTR. HA nie kasuje alarmów i nie odtwarza grzania po restarcie.'),
 ('L1   /   klawisze i czujniki','Przewodowe przyciski chwilowe do wejść 24 V. Krótkie naciśnięcie przełącza grupę, przytrzymanie reguluje DIM/PWM, o ile tabela nie wskazuje innej funkcji. Sterowanie podstawowe pozostaje w szafie. Wyjście DO sterujące SW ściemniacza przekazuje impuls. Sam przekaźnik nie reguluje jasności.'),
 ('L2   /   Home Assistant','HA1 to panel centralny przy schodach. PN3 obsługuje salon, PN1 i PN2 strefę prywatną. PN5 wymaga portu PoE. Tablet zajmuje miejsce dawnego PN4, HA1-R jest rezerwą. Gdy LAN nie działa, sceny między szafami, aplikacja, harmonogramy i podgląd zdalny mogą nie działać. Pilotować lokalnie.'),
 ('Sieć i alarm','RACK w 1.14. Stałe punkty w gwiazdę, dwa tory przy RTV, uplinki szaf z RSTP do SW-A i SW-B. Sterowanie, goście, CCTV i pozostałe sieci rozdzielone wg E13. Lokalny NVR, kamery bez internetu. Zmierzyć każdy tor, policzyć budżet PoE z 25% zapasu, potwierdzić porty i rzeczywiste czasy UPS.'),
 ('Wyjątki do zaprogramowania','J4 ma DIM3.O1, lecz P4 nie wiąże go bezpośrednio z klawiszem. Proponowany dwuklik KL10.k1 wymaga rozróżnienia kliknięcia i przytrzymania J1. W RPral długie KL3.k1 steruje G4, dwuklik KL8.k2 wywołuje SM7. To propozycje D01 do sprawdzenia na sterowniku.'),
 ('Rezerwy','Poniżej celu 30% z v1 są RPral/PWM2 i R-AUT/PWM1 (po 1 z 8 kanałów wolnych) oraz R-AUT/DIM1 i warunkowo RP1/DM1–2 (po 0 z 2). Arkusz Rezerwa 30 proc rozdziela wejścia i wyjścia. Potwierdzić DTR, rozszerzyć obsadę lub uzgodnić odstępstwo. Zachować sterowanie lokalne.')])
 for n,weights,fs,note in [('Sceny',[114,148,314,245,294],11.5,'Zachować wyższy priorytet ochrony i obsługi miejscowej. Opisy odnoszą się do funkcji projektowanych.'),('Poziomy',[125,65,191,177,128,128,105,95],11,'Strefa dzienna    /    wartości procentowe z P4    /    0 = wył.    /    100 = pełny poziom'),('Klawisze',[64,60,54,480,88,296,73],10.6,'k oznacza numer klawisza. W 2.06 k3 steruje prywatnością szyby O9.'),('Funkcje RP1',[45,79,115,98,90,116,216,83,83,85,105],9.5,'F01–F35 według PD07. P-144 wycofuje QT. P-153 ma pierwszeństwo dla TS11. F33 nie gasi aktywnej strefy treningu.'),('CO',[116,124,96,98,340,341],11,'Powiązanie pętli z listwami    /    przypisania warunkowe wyróżniono w ostatniej kolumnie.'),('Zmiany',[68,135,187,264,181,125,155],10.7,'Uzupełnienie rejestru projektu. Zmiany dotyczą tylko wydania D01.'),('Odbiory',[160,300,480,175],11,'Protokół do wypełnienia w skoroszycie. Każdy punkt ma osobny wiersz próby.')]:
  r.table('D01   /   Tabele',n,note,D[n][0][:len(weights)],[a[:len(weights)] for a in D[n][1:]],weights,fs)
 r.prose('QA   /   Zakres kontroli','Granice wydania D01','Pola podpisów pozostają puste. Projektant i sprawdzający zatwierdzają dokumentację we własnym zakresie.',[
 ('Sprawdzenia lokalne','Przyjęte pliki źródłowe pozostawiono bez zmian. Skrypty obwody, okablowanie, obliczenia światła i automatyka bez ESPHome dotyczą P4. Zaliczyły swoje testy. Kontroluj dla F wykazał 1 błąd i 4 uwagi na 138 kontroli. Raporty zapisano w 06_Kontrola. Dane o wariancie Z w logach są porównaniem.'),
 ('Pozostałe uwagi P4','Hokery 19 cm między siedziskami, za krzesłami 71 cm, szezlong i stolik 20 cm, blat między zlewem i płytą 63,9 cm. Mieszczą się w minimach pilotażu, poniżej zaleceń. Zalecana próba z użytkownikami w skali 1:1 przed zamówieniem. Błąd drogi D4 pozostaje otwarty.'),
 ('Narzędzia i standard','D01 ma własny generator i testy. Buduj.py oraz komplet.py dla historycznych wydań nie obejmują tego zestawu. Nie wykonano pełnego potoku odbiorowego całego domu, nowego IFC ani kompletnego testu ruchu osób poza pilotażem. Kontrola odległości 2D nie jest koordynacją kolizji 3D.'),
 ('Do wykonania przed budową','Domiar, obliczenia ostateczne, trasy fizyczne i przekroje przepustów, rysunki prefabrykacyjne ze schematami zaciskowymi i numeracją żył, ochrona wyspowa, strefy mokre, bilans termiczny szaf, fotometria z IES/LDT oraz weryfikacja producentów. Brak wdrożenia i prób sprzętowych. Kodów z kontroli nie wgrywać.'),
 ('Odniesienia techniczne','Katalog PKN potwierdza zakresy PN-HD 60364-4-41:2017-09, PN-HD 60364-6:2016-07 i PN-HD 60364-7-701:2025-02 z A11:2025-05. Dostępne opisy katalogowe, bez pełnych tekstów PN. Projektant ustali właściwe wydania, w tym odniesienie do 7-701:2010 oraz reżim WT na podstawie daty i akt inwestycji.'),
 ('Wizualizacje','Nowe aksonometrie Blender pokazują uproszczone bryły z odciętymi ścianami i umowną kolorystyką. Kadry wnętrz pochodzą z archiwum odpowiednich etapów. Nie są symulacją natężenia. Brak nowych perspektyw wszystkich pomieszczeń. Zestawienia zakupowe i wycena poza zakresem.')])
 r.finish('00_Opis_techniczny_i_Smart_Home')
if __name__=='__main__':designs();report();catalog()

