from dane import *
import csv,math
def rows(n):
 with open(O/'Zestawienia'/(n+'.csv'),encoding='utf-8-sig') as f:return list(csv.reader(f,delimiter=';'))
import pymupdf as pdf
V=O/"Wizualizacje"
fonts={}
for key,name in [('reg','segoeui'),('bold','segoeuib'),('title','georgia')]:
 fonts[key]=pdf.Font(fontfile='C:/Windows/Fonts/'+name+'.ttf')
ink='#213C39';rust='#984629';muted='#465C5B';light='#F3F0EA';white='#FFFFFF'
def start(n):
 global doc,toc,file
 doc=pdf.open();file=O/(n+'.pdf');doc.set_metadata({'title':n.replace('_',' '),'author':'Bagnówka / PD09'})
 toc=[]
def rgb(col):return tuple(q/255 for q in bytes.fromhex(col[1:]))
def rect(x,y,w,h,col):c.draw_rect(pdf.Rect(x,y,x+w,y+h),color=None,fill=rgb(col))
def txt(x,y,s,size=11,font='reg',col=ink):
 c.insert_text((x,y),str(s),fontname='F'+font,fontsize=size,color=rgb(col))
def block(x,y,s,w,size=11,dy=16,font='reg',col=ink):
 line=''
 for a in s.split():
  q=(line+' '+a).strip()
  if fonts[font].text_length(q,fontsize=size)>w and line:
   txt(x,y,line,size,font,col);y+=dy;line=a
  else:line=q
 txt(x,y,line,size,font,col)
 return y+dy
def page(tag,name):
 global c
 c=doc.new_page(width=842,height=595)
 for f in fonts:c.insert_font(fontname='F'+f,fontbuffer=fonts[f].buffer)
 i=len(doc);toc.append([1,name,i])
 rect(0,0,842,595,'#FCFBF8');rect(38,25,24,3,rust)
 txt(72,31,'BAGNÓWKA     /     PODDASZE     +3,230',9,'bold')
 txt(595,31,tag.upper(),9,'bold',rust)
 txt(38,78,name,23,'title')
 rect(38,552,766,1,'#C9D0C9');txt(38,573,'PD09     /     16.12.2026       •       Do uzgodnień branżowych. Wstrzymać wykonanie i zamówienia.',9,'reg',muted)
 txt(782,573,f'{i:02}',10,'bold')
def pic(n,x,y,w):
 h=w*.7
 c.insert_image(pdf.Rect(x,y,x+w,y+h),filename=str(V/(n+'.png')))
def finish():
 doc.set_toc(toc);doc.save(file,garbage=4,deflate=True);doc.close()
def pl(v):return f'{int(v):,}'.replace(',',' ')
def tab_old(x,y,widths,data,h=26):
 for i,row in enumerate(data):
  rect(x,y,sum(widths),h,ink if not i else light if i%2 else white)
  a=x
  for s,w in zip(row,widths):
   sz=min(10,(w-12)/max(1,fonts['bold'].text_length(str(s),fontsize=1)))
   txt(a+6,y+.64*h,s,sz,'bold' if not i else 'reg',white if not i else ink);a+=w
  y+=h
 return y

def notes(x,y,w,items):
 for title,body in items:
  txt(x,y,title,11,'bold',rust)
  y=block(x,y+21,body,w,10.8,15.2)+16
 if y>585:print("NOTES",y,items[0][0])
def hero(tag,title,n,*items):
 page(tag,title);pic(n,38,103,570);notes(628,117,174,items)
def duo(tag,title,n,m,a,b):
 page(tag,title)
 for x,img,pair in [(38,n,a),(428,m,b)]:
  pic(img,x,103,376);notes(x,395,372,[pair])

import sys
files=['','01_Poddasze_Aranzacja_PD09','02_Poddasze_Projekt_Funkcjonalny_PD09','03_Poddasze_Projekt_Instalacji_Elektrycznej_PD09','04_Poddasze_Projekt_SmartHome_PD09','05_Poddasze_Kontrola_PD09','','07_Poddasze_Zmiany_PD05_PD09']
def cad(*nums):
 for n in nums:
  p=pdf.open(O/'PDF'/('PD09-'+n+'.pdf'));doc.insert_pdf(p);toc.append([1,n+'   /   arkusz CAD',len(doc)]);p.close()
def line(x,y,u,v,col=ink,w=.85):
 c.draw_line((x,y),(u,v),color=rgb(col),width=w)
def box(x,y,w,h,body,fill=light,size=10,bold=False):
 rect(x,y,w,h,fill);block(x+7,y+size+6,body,w-12,size,size*1.3,'bold' if bold else 'reg',white if fill==ink else ink)
def prose(tag,title,*pairs):
 page(tag,title)
 for l,(a,b) in enumerate(pairs):
  n=math.ceil(len(pairs)/2);x=38+392*(l//n);t=107+435/n*(l%n)
  rect(x,t,364,.8,'#C9D0C9');txt(x,t+24,a,12,'bold',rust)
  v=block(x,t+45,b,360,10.6,14.4)
  if v>t+435/n+9:print('tekst',title,a,v)
def grid(tag,title,data,widths=None,cols=None,sz=9):
 if cols!=None:data=[[a[i] for i in cols]for a in data]
 if not widths:widths=[1]*len(data[0])
 widths=[766*q/sum(widths) for q in widths]
 def wrap(ss,w):
  u=[]
  for word in str(ss).split():
   if not u or fonts['bold'].text_length(u[-1]+' '+word,fontsize=sz)>w-9:u.append('')
   while fonts['bold'].text_length(word,fontsize=sz)>w-9:
    x=1
    while fonts['bold'].text_length(word[:x+1],fontsize=sz)<w-9:x+=1
    u[-1]=word[:x];word=word[x:];u.append('')
   u[-1]=(u[-1]+' '+word).strip()
  return u
 def row(a,t,no,draw=True):
  ls=[wrap(q,w)for q,w in zip(a,widths)];h=max(19,max(map(len,ls))*(sz+2.2)+8)
  if draw:
   rect(38,t,766,h,ink if not no else light if no%2 else white);x=38
   for w,u in zip(widths,ls):
    for l,q in enumerate(u):txt(x+4,t+sz+3+l*(sz+2.2),q,sz,'bold' if not no or x==38 else 'reg',white if not no else ink)
    x+=w
  return h
 t=900;part=0
 for no,a in enumerate(data[1:],1):
  if t+row(a,t,no,False)>540:
   part+=1;page(tag,title+('   /   '+str(part) if part>1 else ''));t=99+row(data[0],99,0)
  t+=row(a,t,no)
def lead(n,title,desc,heroimg,bullets):
 start(files[n]);page('Tom 0'+str(n)+'    /    rewizja 09',title)
 pic(heroimg,38,103,459)
 block(38,455,desc,450,12,17)
 notes(521,119,276,bullets)


links=[
('T01','Domyos T520B','730 × 1630 × 1380 • 62 kg',2199,'https://www.decathlon.pl/p/bieznia-do-biegania-domyos-t520b-13-km-h/160872/m8529877'),
('T02 • A','Domyos EL520','630 × 1460 × 1590',None,'https://rent.decathlon.pl/l/5fb54461-e978-4879-80ba-0e2a25ac3531'),
('T04 • A/B','Domyos Power Rack 900','1210 × 1660 × 2160',1599,'https://www.decathlon.pl/p/stojak-do-treningu-silowego-domyos-power-rack-900/357176/c1m8902450'),
('T04 • C','ATX WZS-520','620 × 800 × 2000',2199,'https://specialfitness.pl/wyciagi-do-cwiczen/10174-wyciag-montowany-do-sciany-na-wolne-obciazenia-atx-wzs-520'),
('T19 • C','Domyos 120 kg składany','1275 × 770 × 1745',599.99,'https://www.decathlon.pl/p/stojak-do-treningu-silowego-domyos-120-kg-skladany-kompaktowy/351775/m8861148'),
('T04 • D','Gorilla Sports 2974','560 × 1200 × 1950 • 29/35 kg',799.99,'https://www.mediaexpert.pl/sport-i-rekreacja/silownia/wyciagi-do-cwiczen/wyciag-gorny-i-dolny-gorilla-sports-2974'),
('T04 • D','Gorilla • karta producenta','potwierdzić głowicę i mocowanie',None,'https://www.gorillasports.pl/wyciag-atlas-treningowy-do-sciany,3,4590,2974'),
('T08 • D','Gorilla GRIP • 4818','gryf 1700, EZ 1200, hantle i talerze',1799.99,'https://www.gorillasports.pl/gryfy-i-obciazenia-gumowane-gripper-gwint-108kg,3,2529,4818'),
('T05','Garlando F-1','1210 × 950 × 800 • 28 kg',None,'https://www.garlando.com/products/the-games/indoor-games/football-tables/f-1/'),
('T05 • cena','F-1 • porównanie cen','potwierdzić odmianę drążków',651.7,'https://www.ceneo.pl/28650192'),
('T06','TTT 130.2 Indoor','2740 × 1525 × 760 • 95 kg',1499,'https://www.decathlon.pl/p/stol-do-tenisa-stolowego-ttt-130-2-indoor-kompaktowy-z-siatka/342265/c3m8883577'),
('T08 • A–C','Corength 28 mm','dł. 2000',149.99,'https://www.decathlon.pl/p/gryf-do-treningu-silowego-corength-2-m-28-mm/9291/m8289900'),
('T12','Domyos Bench 500','1300 × 350 × 500 • 15 kg',399.99,'https://www.decathlon.pl/p/lawka-do-treningu-silowego-domyos-bench-500-skladana/367264/c1m8948872'),
('W17','Daikin FTXF25F • gabaryt','770 × 225 × 286',None,'https://www.daikin.pl/pl_pl/products/product.table.html/FTXF-F.html'),
('W17 • IS','Daikin FTXF-F • montaż','odstępy i strefa serwisu',None,'https://my.daikin.eu/content/dam/global-assets/b2c/b2c/south-africa/dasa-pdf/new/FTXF-F_Data%20books_EEDEN25A_English.pdf/_jcr_content/renditions/original./FTXF-F_Data%20books_EEDEN25A_English.pdf#page=10')]
def sources():
 page('Dobór   /   odnośniki','Sprzęt i koszt porównawczy')
 a=[['ID','Karta lub oferta   ↗','Obrys w mm / informacja','PLN za szt.']]+[[k,n,z,str(v).replace('.',',') if v else '—'] for k,n,z,v,u in links]
 tab_old(38,101,[102,255,299,110],a,24)
 for j,(_,_,_,_,u) in enumerate(links):
  c.insert_link({"kind":pdf.LINK_URI,"from":pdf.Rect(38,125+j*24,804,149+j*24),"uri":u})
 block(38,501,'Kliknij wiersz, aby otworzyć źródło. Ceny orientacyjne z ofert internetowych, do ponownego sprawdzenia. Suma obejmuje po jednej pozycji T01, T05, T06, T08, T12 oraz właściwy system siłowy. Bez EL520, talerzy, akcesoriów, mebli, AV, instalacji, dostawy i montażu. W D zamiast samego gryfu policzono zestaw GRIP wraz z talerzami. Dostępność i zgodność otworów do potwierdzenia.',756,10,14)
def addh():
 p=pdf.open(O/'H01_Wysokosci_PD09.pdf');doc.insert_pdf(p);toc.append([1,'H01   /   wysokości',len(doc)]);p.close()
def album():
 start('01_Silownia_PD09')
 hero('2.06    /    decyzja','Siłownia z miejscem na grę','09_Sila',('Wariant D','Wyciągi i bieżnia zostają na swoich miejscach. Po złożeniu pasa bieżni można rozłożyć pełny stół. Bez orbitreka.'),('Granica użytkowa','Dwie osoby mogą podejść do stołu. Przy wzroście 190 cm cofnięcie się od krawędzi o więcej niż ok. 54 cm wykracza poza przyjęty zapas nad głową. Nie ma miejsca na swobodną grę z głębi pola.'),('Decyzja przed zakupem','Najpierw próba ruchu w skali 1:1, sprawdzenie stropu i zgodności osprzętu.'))
 addh()
 prose('H01    /    przed wyborem urządzeń','Co wynika z przekroju dachu',
 ('Podłoga i kierunki','35,254 m² po odjęciu T17. Północ ku górze rzutu, X rośnie na wschód, Y na północ. O9 leży na południu, SP07 po stronie północnej głównej sali. Wnęka wejścia od północnego zachodu. Podstawą są budynek.yaml i obrys sufitu PD08.'),
 ('Środek sali','Pod połaciami 30° pas H ≥ 1950 bez glifu rozciąga się od X 11406 do 15494. Sufit płaski na wysokości 2650, pod nim miejscowo oprawy. Wysoka brama wymaga odsunięcia od ściany. Sprzęt o H 2160 potrzebuje X ≥ 11770 jeszcze przed dodaniem luzu.'),
 ('Światło i glify','O10d uwzględniono na mapie z modelowym podniesieniem o 410 mm na ramie i 505 mm w świetle. Rzeczywiste wykończenie do pomiaru. Żaden wynik użytkowy nie zależy od tego zysku. Na wschodzie gracz nie może przekraczać granicy tylko pod oknem.'),
 ('Próba pustej sali','Dla stołu 2740 × 1525 badano położenia w siatce 50 mm oraz kąty co 15°. Pas gracza ma 1700 mm w poprzek osi gry. Przy H ≥ 1950 na wschód i zachód zostaje po 650 mm, na północ i południe po 750 mm. To wynik próbkowania przed wstawieniem sprzętu.'),
 ('Kryterium gry','Przyjęto do porównań po 1200 mm za blatem i ruch boczny ±850 mm. Daje to długość 5140 mm. W osi E–W brakuje 1052 mm do pasa wymaganej wysokości, jeszcze bez promienia głowy. W osi N–S końce ograniczają SP07 i ściana O9.'),
 ('Strefy niskie','Poniżej 1800 mm przewidziano odkładanie sprzętu, bez stanowisk stojących. Między 1800 a 2200 mieszczą się niskie urządzenia i część wyciągu. Bieg i ruch w górę wymagają wysokiego środka oraz sprawdzenia położenia reflektorów.'))
 page('A – D    /    wybór','Które układy dają dostęp obu graczom')
 tab_old(38,107,[48,207,82,92,88,121,128],[['Układ','Strefa siłowa','T02','Siła¹','Bieg¹','T06 • gracze¹','Część ceny PLN'],*[[i,desc,'tak' if i=='A' else 'nie',r[-1][5],r[0][5],r[3][5]+'   /   '+r[4][5],cost]for i,desc,cost in zip('ABCD',['Rack 900 w poprzek','Rack 900 obrócony o 90°','ATX + składane stojaki','Gorilla 2974 + GRIP'],['6 498,68 + T02','6 498,68','7 698,67','7 349,67²']) for r in [[a for a in rows('Drogi') if a[0]==i]]]],28)
 block(38,272,'¹ Szerokość dostępnej drogi w cm od punktu wewnątrz wejścia do pozycji, w oddzielnych trybach. Próg H 1900 mm, krok 30 mm. Nie obejmuje przejścia przez ościeżnicę. ² W D strefa siłowa kosztuje 2 999,97 zł, pozostałe 4 349,70 zł to bieżnia i dwa stoły.',754,10,14)
 notes(38,335,360,[('A   /   odrzucić','Najwięcej sprzętu i pełna klatka. T01 przecina blat N–S na 0,934 m². Brak dojścia do południowego gracza. Orbitrek wchodzi w pole O9. Widok od wejścia zasłonięty.'),('B   /   odrzucić','Mniej sprzętu i dobry dostęp do klatki. Obrót zwalnia środek, lecz pozostawia klatkę przed O9. Do drugiego gracza tylko 43 cm. Zaledwie 75 mm nad ramą. Brak potwierdzenia podciągania.')])
 notes(430,335,360,[('C   /   rezerwa','Regulowana kolumna z osobnymi stojakami. Lżejsza wizualnie. Po złożeniu stojak koliduje z pasem gracza. W osi kolumny brak ściany do kotwienia. Potrzebna konstrukcja wsporcza.'),('D   /   warunkowo','Wyciąg mechaniczny przy stałej części O9. Dobre dojście do siły i bieżni. Dwa dojścia do gry z ograniczonym cofnięciem. Gryf wolny na posadzce, bez klatki do ciężkiego wyciskania.')])
 grid('T01 + T02    /    próby','Kardio bliżej południowego okna',rows('Kardio'),[2,1,1,1,1,1,1,1,1])
 notes(38,315,355,[('Przesunięcie na zachód','Przy X 12300 zostają 22 mm rezerwy dla biegu, a urządzenie zajmuje 0,398 m² w polu otwarcia. Zamiana stron przenosi konflikt na orbitrek. Jeszcze dalej w lewo brakuje 180 mm wysokości.'),('Orbitrek','Cel 2250 to założenie 1850 mm wzrostu i 400 mm na pedał z ruchem. Bez potwierdzenia wysokości pedału i pełnej pracy uchwytów urządzenie pozostaje wyłącznie w próbie A.')])
 notes(430,315,360,[('D   /   oś X 13290','Do założonej obwiedni RU pozostaje 65 mm. Od osi biegu do środka TV jest 400 mm w bok, czyli około 17° w poziomie. Obrót ekranu na uchwycie po sprawdzeniu kąta. Na wprost widać przede wszystkim ścianę i ekran, okno jest po prawej.'),('Ochrona od słońca','Pozostawić PDLC. Przed zakupem sprawdzić olśnienie przy słońcu z południa i możliwość dodania osłony przeciwsłonecznej w obrysie O9. Ostrożnie z odbiciem ekranu w lustrze.')])


 duo('D01   /   strefa siłowa','Od wejścia do stanowiska wyciągów','09_Wejscie','09_Sila_Rzut',('Wejście pozostaje wolne','Gumowa podłoga, jasny skos, grafit i naturalny dąb na niskich półkach. Stół stoi pionowo we wnęce na północnym zachodzie. Pod skosem T07 na skrzynię i maty, T14 na ręczniki, gumy i uchwyty.'),('Oś wyciągu X 11525','Stacja z własnym siedziskiem, bez prądu. Do boku bieżni 1120 mm. Górna belka pod skosem wymaga obmiaru. Ławka służy do ćwiczeń z hantlami. Do wiosłowania na dolnym wyciągu odłożyć ją jak na D03.'))
 duo('D05   /   trening','Gryf wolny i ćwiczenia z oporem linowym','09_Gryf','09_Gryf_Rzut',('Podział pracy','T04 do wiosłowania, ściągania z góry w siadzie i pracy ramion. Dwa stałe poziomy prowadzenia, regulacja obciążenia talerzami. Do klatki i barków ławka z hantlami. Brak płynnej regulacji wysokości bloczka.'),('Wolny gryf','Do ćwiczeń z podłogi ławka na postoju. Rezerwa na gryf 2000 mm z miejscem po 600 mm na zakładanie talerzy. T03 na hantle i kettle, T08 w poziomym gnieździe z blokadą toczenia, T20 na talerze i rollery. Ciężary odkładać bez zrzutów.'))
 duo('D03   /   bieżnia','Bieg w kierunku południowym','09_Bieg','09_Bieg_Rzut',('Linia widzenia','Wysokość pasa z przodu wymaga pomiaru. Próbnie przyjęto użytkownika 1900 mm, podest 200 mm, wznios 121 mm przy 10% na długości 1210 mm oraz ruch 79 mm. Cel 2300 mm. Nad pasem H 2650, lokalnie odjąć zwis opraw.'),('Pole wyłączone z ruchu','Przed startem usunąć ławkę, piłkarzyki i sprzęt z pasa 1730 × 2000 mm za T01. To rezerwa projektowa do uzgodnienia z instrukcją dostarczonego egzemplarza. Zakaz równoczesnej gry, pracy przy gryfie i przechodzenia za bieżnią.'))
 duo('D04   /   dwie osoby','Piłkarzyki po stronie północno-wschodniej','09_Gra','09_Gra_Rzut',('Stół T05','Postój na południowym wschodzie. Przenoszenie w dwie osoby, bez ciągnięcia po gumie. Ustawić i wypoziomować na stabilnych stopach. Model 28 kg bez założenia kółek. Wersję drążków i faktyczny wysuw potwierdzić przed wyborem.'),('Gracze po obu stronach','Do północnej pozycji 84 cm, do południowej 67 cm. Od drążków do lustra ok. 795 mm w obrysie katalogowym. Bez wyminięcia za plecami. Sprawdzić kontrolę drążków, osłonę lustra i dojście do O10d przy zajętych obu pozycjach.'))
 hero('D02   /   tenis','Pełny blat w osi wschód–zachód','09_TenisBok',('Konfiguracja','Złożyć i zablokować T01. T04 zostaje w miejscu. T05 pozostaje w rogu, T12 leży pod skosem. Nakryć lustro i zabezpieczyć przeszklenie. Przy grze nie wolno włączać sprzętu treningowego.'),('Ograniczenia','Obie osoby wchodzą od północy. Południowa szczelina przy bieżni nie jest przejściem. Nie przewidziano publiczności ani gry deblowej. Przed użyciem sprawdzić dostęp do wyłazu.'))
 duo('D02   /   ruch','Przejście i przestrzeń za blatem','09_Tenis','09_Tenis_Rzut',('Blisko stołu','Osie graczy X 11700 i 15200, po 380 mm od krawędzi. Przy ruchu głowy ±130 mm wysokość spada do ok. 2045 mm. Cofnięcie o kolejne 165 mm wyczerpuje zapas. Szerokie wymachy, wysokie zagrania i odskoki są ograniczone.'),('Jeżeli priorytetem jest swoboda ruchu','Nawet po zabraniu sprzętu skosy pozostają. Na tej samej osi krótszy blat 1800 × 900 dałby po ok. 1014 mm do granicy H 1950 z promieniem głowy. To opcja do akceptacji. W dokumentacji zachowano pełny stół.'))
 hero('SP07    /    detal','Klimatyzacja nad lustrem treningowym','09_W17',('W17 na SP07','Ściana po drabince. Oś X 14085, Y −12832, Z 2240. Nawiew skierować wzdłuż sufitu ku wolnej części sali. Sprawdzić przepływ przy położeniu biegacza i graczy.'),('Lustro T16','Szerokość 1600 mm. Najlepszy widok przy gryfie i ćwiczeniach na macie twarzą na północ. Przy X 13170 oś ciała jest poza taflą. Do kontroli ustawienia przesunąć pozycję bez gryfu ku wschodowi. Bez skręcania szyi przy obciążeniu.'))
 prose('Logistyka   /   próba przed zakupem','Jak zmienia się funkcja sali',
 ('1    Odstawienie osprzętu','Ławka po złożeniu 1400 × 350 × 190. Odstawić na wschód przed rozłożeniem stołu. Gryf do uchwytów. Złożyć i zabezpieczyć pas bieżni. Wzajemne położenia podaje zestawienie Bryły.'),
 ('2    Wyjazd spod skosu','Dwie połówki T06 łącznie 1520 × 600 × 1725. Pełny prostopadłościan przecina skos o 76 mm. W modelu pochylonej bryły górna krawędź ku północy ma 136 mm zapasu. Po obróceniu na postoju ten wynik przestaje obowiązywać.'),
 ('3    Wyprowadzenie pojedynczo','Każda połowa ma podstawę transportową 1520 × 500. Najpierw przesunąć na wschód do pasa X 11160–12680, potem na południe. Założona górna krawędź podczas wyjazdu ma ok. 83 mm zapasu. Pomiar profilu obu złożonych połówek jest konieczny.'),
 ('4    Obrót i rozstawienie','W sali najpierw połowa wschodnia, potem zachodnia. Próba co 3° na wysokości 1725 mm dała minimum 429 mm nad obrysem w obrocie. Nie sprawdzono toru każdej rolki, rozkładania podpór, uchwytu ani dłoni operatora. Sprawdzić hamulce i blokady.'),
 ('5    Sprawdzenie z użytkownikami','Wyznaczyć na podłodze obrys T06 i krawędź ruchu. Powoli sprawdzić krok w tył i ruch boczny, następnie zasięg rakietki, również przy oprawach. Sprawdzić drogę do wyłazu. Jeśli którykolwiek ruch prowadzi do uderzenia, wstrzymać grę.'),
 ('6    Serwis okna','Przy zamkniętym sprzęcie zbadać zawias, klamkę, mycie FIX za T04 oraz naroże przy T20. T20 wchodzi przed część stałą przeszklenia na ok. 260 mm ponad dolną krawędź. Przewidzieć niezależny demontaż półki i dostęp z boku.'))
 prose('D   /   limit inwestora','Strefa siłowa do 5 000 zł',
 ('799,99 zł  •  T04','Gorilla Sports 2974, wyciąg górny i dolny z siedziskiem. Bez silnika, dodatkowego obwodu i abonamentu. Limit odnoszę do sprzętu siłowego. Zamiast drogiego układu cyfrowego dwa poziomy ciągnięcia. Sprawdzić wymóg mocowania w instrukcji konkretnej partii.'),
 ('399,99 zł  •  T12','Domyos Bench 500 do ćwiczeń z hantlami. Złożona ławka parkuje przy wschodniej ściance. Stacja ma niezależne siedzisko i oparcie. Przed zakupem sprawdzić, czy układ odpowiada użytkownikom. Producent T04 podaje maksymalny wzrost 190 cm.'),
 ('1 799,99 zł  •  T08 i ciężary','GRIP 4818 z gryfem prostym 1700, łamanym 1200, dwoma krótkimi i 18 talerzami. W opisie sprzedawcy rozbieżność 100/108 kg. Zestaw chwilowo niedostępny. Sprawdzić otwory i zaciski. W modelu pozostaje większa rezerwa geometryczna 2000 mm.'),
 ('Razem 2 999,97 zł','Z limitu zostaje 2 000,03 zł na brakujące akcesoria, kettle i koszty dostawy. Warunkiem zamówienia jest łączna wycena do 5000 zł. Bez stojaków do wyciskania i bez dodatkowego zestawu Ø28 w wariancie D.'),
 ('Warunek pod skosem','Pełny prostopadłościan stacji koliduje ze skosem o 93 mm. Podstawa jest szersza od górnej belki. Dla górnego profilu 66 mm zostaje ok. 50 mm. Przymiar na budowie i karta szerokości głowicy są warunkiem zakupu. Uchwyt krótki w modelu jest założeniem.'),
 ('Jeśli próba nie wyjdzie','Jeżeli stacja wymaga kotwienia do ściany, odpada przy O9. Przy niedoborze wysokości sprawdzić pozycję X 11590–12150, Y −16060 do −14860. Zapas wysokości 106 mm, ale tylko 240 mm do osi gracza. Gra w tej pozycji wymaga ponownego rozplanowania.'))
 sources()
 finish()


def sections():
 u=72/25.4/25
 def section(n,title,y,description):
  page(n+'   /   1:25   •   A4',title)
  block(38,109,description,759,10.5,15)
  X=lambda x:42+(x-10125)*u
  Z=lambda z:487-z*u
  def L(a,b,d,e,col=ink,w=1):line(X(a),Z(b),X(d),Z(e),col,w)
  def R(x,z,w,h,col):rect(X(x),Z(z+h),u*w,u*h,col)
  def label(x,z,t,col=ink):txt(X(x),Z(z),t,9,'bold',col)
  def person(x,base=0,h=1900,sign=1):
   def A(dx,z,d,b,w):L(x+sign*dx,base+z,x+sign*d,base+b,muted,w)
   A(-145,0,-25,855,9);A(145,0,-25,855,9)
   A(-25,855,0,h-323,16);A(0,h-400,sign*127,h-730,6);A(sign*127,h-730,sign*305,h-610,5)
   c.draw_circle((X(x),Z(base+h-130)),125*u,fill=rgb(muted),color=None)
  R(10125,-64,6666,64,ink)
  for x in [10125,16791]:L(x,0,x,H(x,y),ink,2)
  for x0,x1 in zip([10125,12645,14255],[12645,14255,16791]):
   if x0==12645:L(x0,2650,x1,2650,ink,2)
   else:
    last=None
    for xx in list(range(x0,x1,10))+[x1]:
     yy=H(min(x1-1,max(x0+1,xx)),y,True)
     if last:L(*last,xx,yy,ink,1.3)
     last=(xx,yy)
    xx=x1 if x0==10125 else x0;L(xx,H(xx+(1 if x0!=10125 else -1),y),xx,2650)
  label(12890,2735,'H 2650    /    pas płaski')
  label(10125,-237,'W     X 10125');label(15740,-237,'X 16791     E')
  for x in [11406,15494]:
   for z in range(0,1950,90):L(x,z,x,z+46,rust,.5)
  label(12500,-240,'linie pionowe   •   H 1950 bez glifu',rust)
  txt(38,539,'Y '+str(y)+' mm     /     Widok ku północy • zachód po lewej na przekroju zgodnie z osią X. Druk 100%.',8.5,'reg',muted)
  return R,L,label,person
 f='#A1BAB5';e='#CF9477'
 R,L,t,p=section('S01','Stół i skrajne pozycje graczy',-14400,'Przekrój przez O10d z rzutem siatki. Przy głowie o promieniu 130 mm zostaje po 544 mm od blatu do granicy H 1950. Pomarańczowe odcinki pokazują próbę cofnięcia na 1200 mm. Prawy glif daje zysk wyłącznie lokalnie.')
 for x,sig in [(12080,-1),(14820,1)]:
  R(x-1200 if sig<0 else x,0,1200,55,e);L(x+sig*1200,0,x+sig*1200,1900,rust,1.4)
  R(x-490 if sig<0 else x+430,0,60,55,ink)
  p(x+sig*380,0,1900,-sig)
  R(x-sig*350,0,45,740,ink)
 R(12080,722,2740,38,ink);L(13450,760,13450,913,rust,2)
 t(12990,1040,'2740 × 1525');t(12730,440,'blat +760     /     siatka +913')
 t(10370,770,'1200',rust);t(16145,770,'1200',rust);t(15500,2430,'O10d',rust)
 R,L,t,p=section('S02','Wyciąg, pas i połać zachodnia',-15950,'Rzut profilu poprzecznego T04 na przekrój sali. Beżowy prostokąt jest obwiednią transportową. Sprawdzenie belki dotyczy założonego profilu 66 mm. Biegacz w najwyższym położeniu kontrolnym pasa. Zarys szyn pokazano w rzucie.')
 R(11245,0,560,1950,'#F5E3D7');R(11245,0,560,60,ink);R(11492,0,66,1950,ink)
 R(11290,1645,470,40,muted);R(11380,400,290,65,muted)
 R(12925,0,730,321,f);p(13290,321,1900);R(13040,2290,500,10,rust)
 for x in [12850,14050]:R(x-35,2469,70,181,ink)
 t(11080,2200,'T04   •   +1950',rust);t(12000,1040,'1120');t(13720,2200,'cel +2300',rust)
 t(13065,120,'T01');t(14630,940,'T12   /   postój');R(15270,0,1400,190,muted)
 R(10165,0,450,560,f);t(10250,210,"T20")
 R,L,t,p=section('S03','Ściana SP07 od strony sali',-12833,'Rozwinięcie na tle profilu dachu z rzutem przyległej części wejściowej. Lustro od +120 do +1950. Od tafli do dolnej krawędzi klimatyzatora 147 mm. Otwieranie klapy, filtry i osłonę tafli sprawdzić w układzie rzeczywistym.')
 R(13700,120,1600,1830,'#D6E4E2');R(13700,2097,770,286,muted);R(13745,2120,680,38,f)
 t(13830,2230,'W17',white);t(13910,950,'T16   /   1600 × 1830');t(13690,2440,'+2383',rust)
 t(11640,760,'przejście od wejścia');t(12740,2097,'+2097',rust)
 p(12500)
def plans():
 start('02_Rysunki_PD09')
 addh()
 page('D   /   obmiar','Wyciąg przy O9 i droga złożonego stołu')
 def xy(x,y):return 42+(x-9300)*.061,117+(-10900-y)*.061
 def polygon(q,col,fill=None):
  points=[xy(x,y) for x,y in q.exterior.coords]
  c.draw_polyline(points,color=rgb(col),fill=rgb(fill)if fill else None,width=.8)
 polygon(g,ink,light)
 for k,q in high('D','tenis').items():
  polygon(q,ink,'#D6E4E2')
  if k in ['T01','T04','T05','T12']:txt(*xy(q.centroid.x-160,q.centroid.y),k,8,'bold')
 import dane as geo
 polygon(geo.rect(common['T06']),ink,'#CF9477')
 polygon(pol(*match['D']),muted)
 for x,y in [(14135,-14620),(12560,-14620)]:
  c.draw_circle(xy(x,y),800*.061,color=rgb(rust),dashes='[4 3]',width=.8)
 for i,(x,y) in enumerate([(10270,-11320),(11920,-11320),(11920,-14250),(14135,-14620),(12560,-14620)]):
  a,b=xy(x,y)
  if i and i!=4:line(last[0],last[1],a,b,rust,2)
  c.draw_circle((a,b),7,fill=rgb(ink),color=None);txt(a-2.5,b+3,str(i+1),8,'bold',white);last=(a,b)
 txt(42,526,'Północ u góry  •  schemat bez skali  •  koła obrotu R 800 mm',9,'reg')
 notes(525,122,275,[('1–3   /   złożone połówki','Najwyższa krawędź ku północy. Przesunąć osobno w prawo, potem na południe. Sprawdzić możliwość wyjęcia pierwszej połówki z drugiej. Pole manewru operatora do próby na miejscu.'),
 ('4–5   /   kolejność','Obrócić wschodnią połowę w punkcie 4, następnie zachodnią w 5. Kółka i ustawienie podpór do sprawdzenia. Rozłożyć dopiero przy zatrzymanym sprzęcie.'),
 ('T04   /   obmiar','Oś X 11525. Przy H 1950 zachodni brzeg głowicy musi mieć X co najmniej 11406. Dla zapasu 50 mm potrzeba X około 11493. Zmierzyć głowicę, osie rolek i poprzeczkę. Do sektora RU pozostaje 55 mm.'),
 ('T08   /   wymiar kontrolny','Na D05, w modelu i w tabeli brył jest obwiednia próbna gryfu Ø28 długości 2000 mm. W kosztach D zastępuje go GRIP 1700 mm z talerzami 30/31. Nie łączyć obu systemów.')])
 cad('D01','D02','D03','D04','D05')
 sections()
 cad('A01','A02','B01','B02','C01','C02','E09')
 grid('A–D   /   scenariusze','Przejścia w poszczególnych trybach',rows('Drogi'),[1,1,2.1,1,1,.75,2,2],sz=8)
 grid('A–D   /   obrysy','Prostopadłościany kontrolne w mm',rows('Gabaryty'),sz=8)
 grid('D   /   siatki modelu','Pozycje i rzeczywisty obrys modelowanych brył',rows('Bryly'),sz=8)
 finish()


def power():
 start('03_Instalacje_i_kontrola_PD09')
 page('2.06   /   E09','Instalacje po zmianie wyposażenia')
 block(38,113,'Zmiana lokalna PD09 do dokumentacji elektrycznej całego domu. Wariant D. Utrzymane identyfikatory, sterowanie i obwody 143 punktów PD07B. Poniżej zależności funkcjonalne. Dokładne osie podają E09 i tabela punktów.',750,11,16)
 for i,(l,m,r) in enumerate([
 ('KL23 • k1  /  C182','IO2.DI06  →  DO05   /   RP1-Q03','Si1a + b + c   /   12 × 7 W'),
 ('KL23 • k2  /  C182','PWM2.IN3  →  CH2   /   RP1-Q02','Si2a + b + c   /   meble 24 V'),
 ('KL23 • k3  /  C182','IO2.DI07  →  DO07   /   RP1-Q03','W18 w 2.07  →  N9 w O9'),
 ('RP1-Q14   /   bieżnia','C179   /   GN43    •    Z 300','T01   /   sterowanie lokalne'),
 ('AC-Z   /   do uzgodnienia','C183   /   rury i sygnał wg DTR','W17   /   SP07    •    Z 2240'),
 ('T04   /   mechaniczny','Regulacja talerzami','Bez podejścia w posadzce')]):
  y=165+i*53
  for x,w,q in [(38,193,l),(265,251,m),(550,254,r)]:box(x,y,w,37,q,ink if x==38 else light,10,True)
  for a in [231,516]:txt(a+7,y+23,'→',13,'bold',rust)
 block(38,509,'Rewizja P-144 wycofuje rezerwę QT z wcześniejszej próby. Bez zmian aparatury rozdzielnicy. Schemat funkcjonalny nie upoważnia do wykonywania połączeń. Typy i długości rev2 pozostają danymi referencyjnymi do ponownego pomiaru.',760,10,14)
 cad('E09')
 grid('E09    /    2.06','Zmiany osi i przypisania punktów',rows('Mapowanie'),[.9,1.58,1.58,1.7,1.45,1.1,2.7],sz=7.6)
 a=rows('Punkty_PD09')
 grid('E09   /   połączenia','Przewody w zakresie sali i sterownika W18',[a[0]]+[q for q in a[1:]if q[1]=='6' or q[0]=='W18'],[1,1.35,1.1,1.9,2,1.7,.8],[0,7,8,6,9,10,11],sz=8)
 prose('IS   /   koordynacja','Klimatyzacja i wentylacja',
 ('Ściana po drabince','W17, Daikin FTXF25F jako wzorzec obudowy. X 13700–14470, front Y −13057, spód Z 2097, wierzch 2383. Min. wysokość skosu nad bryłą ok. 2541. Zapas 158 mm przy założeniu 30 mm nad obudową i 50 mm po bokach. Źródło w albumie, karta Daikin.'),
 ('Dostęp serwisowy','Zostawić od przodu pole obsługi. Przed rozstawieniem drabiny złożyć T06 i odsunąć T05. Zabezpieczyć lustro. Przed montażem sprawdzić klapę i wyjmowanie filtrów oraz nośność SP07. Nie przebijać ściany przy łóżku 2.05 bez projektu akustycznego i konstrukcyjnego.'),
 ('Skropliny','Proponowany wariant grawitacyjny po prawej stronie W17, zejście w demontowalnej osłonie przed X 14900, dalej na wschód poniżej Z 1100. Uzgodnić przepust i rzędną odbiornika, rewizję i próbę wodną. Przy braku spadku osobno uzgodnić pompkę, zasilanie i alarm przepełnienia.'),
 ('Zasilanie i chłodzenie','Nie potwierdzono pary FTXF25F i AC-Z. Sprawdzić tabelę jednostek, obliczeniowe zyski ciepła, średnice rur, długości, różnice poziomów i zaciski. 8 m z rev2 nie jest nowym obmiarem. Ustawić nawiew poza głowami użytkowników i potwierdzić próbą przepływu.'),
 ('Sufit płaski','N-2.06 w osi X 13450, Y −14830, Z 2650. Nawiew 60 m³/h do weryfikacji dla osób ćwiczących. Pozostawić izolację skosów bez anemostatów. Sprawdzić izolowane kanały, przejście nad sufitem, transfer przy zamkniętych drzwiach i odczyt CO₂ w czasie wysiłku.'),
 ('Hałas i drgania','Podłoga sportowa o parametrach uzgodnionych z producentami. Stopy muszą mieć stabilne podparcie. Unikać sztywnego mostka przez listwy i instalację. Wykonać próbę podczas biegu w pokoju 2.05 i na parterze. Nie potwierdzono izolacyjności ani braku rezonansu stropu.'))
 prose('SH   /   testy odbiorowe','Powiązania z automatyką domu',
 ('Światło i obecność','Trzy odcinki SLV 1F na płaskiej części, 84 W samych GU10 w Q03. Sprawdzić sumę Q03, obciążenie styku, rozruch i polaryzację zasilania LED. Oś reflektorów poza oczami biegacza i lustrem. Test równomierności po doborze fotometrii.'),
 ('CZ-PD6 i KL23','DI16 pozostaje rezerwą detekcji. Sprawdzić wejście, nieruchomą osobę przy T04, pozycję leżącą i stół. Test z zamkniętymi drzwiami i bez HA. Nie dopuścić do wygaszenia światła podczas treningu. Sterowanie z KL23 przetestować także po utracie LAN.'),
 ('Powietrze i ogrzewanie','TS16 steruje LS03.Z5. TH04 przez RS-485 do GW-RP1. Porównać wskazania przy wejściu i w strefie ćwiczeń. Bez nowych progów i dodatkowej automatyzacji. Sprawdzić czy nawiew W17 nie zakłóca odczytów oraz czy ogrzewanie nie pracuje równocześnie z chłodzeniem.'),
 ('Okna i alarm','W18 w 2.07 i N9 w O9 sterowane trzecim klawiszem. Przetestować utratę zasilania PDLC i działanie po powrocie napięcia. OKD04 wyłazu O10d na Z20 systemu SATEL. Osobno sprawdzić reakcję centrali i dojście z każdego trybu użytkowania sali.'),
 ('LAN i audio','LAN07 do SW-B, HD03 w kierunku GN66. Dwa porty do sprawdzenia miernikiem. AU08 i AU09 do AUDIO-2.07, strefa 5. Zmierzyć pokrycie z AP03 w korytarzu. Nie dodano nowego AP, kanału sterującego sprzętem ani zależności od chmury.'),
 ('Zakres zmian','W folderze Automatyka zachowano pliki PD07 jako odniesienie, bez zmian logiki. Sprawdzono nazwy i pola punktów modelu. Bez ponownej kompilacji, wgrywania i prób sprzętowych. Po zaniku napięcia wykluczyć samoczynny start bieżni. Sprawdzić ręczną obsługę i awarię modułów.'))
 prose('Konstrukcja   /   brak dopuszczenia','Obciążenia i warunki dalszego projektu',
 ('T04 • przy O9','Przyjmując niekorzystne 35 kg dla stacji, 80 kg talerzy i użytkownika 100 kg otrzymujemy 215 kg, czyli ok. 2,11 kN statycznie. 80 kg to scenariusz do obliczeń, nie dopuszczalny udźwig. Sprawdzić DTR. W źródłach masa urządzenia 29 lub 35 kg.'),
 ('T01 • południe','62 kg i przykładowy użytkownik 100 kg dają 1,59 kN statycznie. Konstruktor ustala reakcje na podporach przy biegu, współczynnik dynamiczny i ugięcie. Bez potwierdzenia nie przenosić wyniku 595 kg dla poprzedniego atlasu.'),
 ('T06 • postój i gra','95 kg, czyli 0,93 kN na zestaw kół i podpór. Postój w obszarze 1520 × 600. W grze dodatkowe 1,96 kN od dwóch osób po 100 kg bez dynamiki. Przejazd przez wnękę weryfikować dla nacisku pojedynczej rolki.'),
 ('Cała sala','Przykład 35 + 62 + 95 + 28 + 15 + 108 + 2 × 100 = 543 kg, czyli 5,33 kN. Talerze policzone raz. Doliczyć rzeczywistą masę wyposażenia, posadzki, dodatkowych hantli, regałów, lustra i osób. Nie rozkładać siły równomiernie na całe pomieszczenie.'),
 ('Próby elektryczne','Dla GN43 sprawdzić tabliczkę bieżni, wymagania obwodu, długość i sposób ułożenia przewodów, zwarcie, ochronę przeciwporażeniową, rozruch i spadek napięcia. Q21 sauny poza zakresem zmiany. Projektant zatwierdza obwody po ponownym bilansie całego RP1.'),
 ('Zakres kontroli','Sprawdzono bryły modelu w pięciu konfiguracjach, pole za pasem i próbki obrotu połówek stołu. Nie wykonano pomiaru stanu budowy, testu ruchu realnym sprzętem ani obliczeń statycznych i fotometrycznych. Wariant D wymaga akceptacji ograniczeń oraz uzgodnień branżowych.'))
 finish()
def excel():
 import openpyxl as xl
 from openpyxl.styles import Font,PatternFill,Alignment
 from openpyxl.utils import get_column_letter
 w=xl.Workbook();w.remove(w.active)
 def sheet(name,data):
  sh=w.create_sheet(name);sh.freeze_panes='B2';sh.sheet_view.showGridLines=False
  for r in data:sh.append(r)
  for j,cc in enumerate(sh.columns,1):
   width=max(14,min(52,max(len(str(z.value))for z in cc)+4))
   if cc[0].value=='URL':width=44
   sh.column_dimensions[get_column_letter(j)].width=width
   for z in cc:
    i=z.row
    z.fill=PatternFill('solid',fgColor='213C39' if i==1 else ('F4F1EA' if i%2 else 'E4EEEA'))
    z.font=Font(name='Calibri',size=11,bold=i==1,color='FFFFFF' if i==1 else '213C39')
    z.alignment=Alignment(wrap_text=True,vertical='center')
    if str(z.value).startswith('https:'):z.hyperlink=z.value;z.value='Otwórz kartę lub ofertę ↗'
    if isinstance(z.value,str) and j>1 and z.value.lstrip('-').replace('.','',1).isdigit() and name not in ['Mapowanie','Punkty_PD09']:z.value=float(z.value)
    rd=sh.row_dimensions[i];rd.height=max(rd.height or 30,18*(1+len(str(z.value))//max(1,width-6))+10)
  sh.auto_filter.ref=sh.dimensions;sh.sheet_properties.pageSetUpPr.fitToPage=True;sh.page_setup.orientation='landscape';sh.page_setup.paperSize=sh.PAPERSIZE_A3;sh.page_setup.fitToWidth=1;sh.page_setup.fitToHeight=0;sh.print_title_rows='1:1'
  return sh
 sh=sheet('Limit D',[['Pozycja','PLN','Zakres'],['Limit',5000,'Strefa siłowa, do akceptacji'],['T04',799.99,'Gorilla 2974'],['T08',1799.99,'GRIP, cena katalogowa, chwilowo niedostępny'],['T12',399.99,'Bench 500'],['Razem','=SUM(B3:B5)','2 999,97 przed dodatkami'],['Pozostaje','=B2-B6','Przed wysyłką i akcesoriami'],['T01 + T05 + T06','=2199+651.70+1499','Poza limitem strefy siłowej'],['Suma częściowa','=B6+B8','Bez wyposażenia dodatkowego, instalacji i montażu']])
 for z in sh['B'][1:]:z.number_format='#,##0.00'
 sheet('Produkty',[['Kod','Produkt','Wymiary mm / opis','Cena PLN','URL'],*links])
 for f in sorted((O/'Zestawienia').glob('*.csv')):sheet(f.stem,rows(f.stem))
 w.save(O/'04_Zestawienia_PD09.xlsx')
if __name__=='__main__':album();plans();power();excel()

