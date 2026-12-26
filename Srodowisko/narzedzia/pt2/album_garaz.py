"""G3 • album ekranowy. Generować po obu kontrolach i renderach 15a–15j."""
import json
from pathlib import Path
import pymupdf as pdf
from garaz_g3 import DATA, ROOM, TMP, ROOT, check, technical, budget, CONFIG

folder=ROOM/'02_wnetrze/G3'
pts=json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))['punkty']
now,errors=check(DATA['meble'],pts)
ev,errors2=check(DATA['meble'],pts,True)
if errors or errors2:
    raise ValueError(errors+errors2)
fonts=Path('C:/Windows/Fonts')
doc=pdf.open()
doc.set_metadata({'title':'Garaż dwustanowiskowy • Bagnówka 1.15 (G7)','subject':'Wnętrze G7 zatwierdzone 26.12.2026'})
dark=(.083,.177,.169)
teal=(.119,.333,.30)
rust=(.61,.285,.13)
paper=(.963,.957,.931)
pages=[
 ('a','Garaż na\ndwa auta','Od podjazdu',
  'Po prawej stoi srebrny Touran, po lewej granatowa Kia Rio sedan. Oba auta parkują przodem do bramy. Za nimi zostaje droga do domu i okna podawczego.',
  '5,50 m','Szerokość otworu bramy. Lakiery i detale nadwozi są propozycją. Przyjęto Tourana I GP z relingami.'),
 ('f','Miejsce na\nprzejście','Widok z góry',
  'Północ jest u góry. Od strony domu można dojść do aut środkiem lub przejść po wschodniej stronie Kii do rowerów i kosiarki.',
  f"{int(now['srodek'])} mm",'Pomiędzy lusterkami. Założono rozpiętość 2040 mm dla VW i 1960 mm dla Kii. Potrzebny jest pomiar obu aut.'),
 ('b','Cztery\nrowery','Wschód',
  'Cztery rowery stoją na obu kołach i własnych podpórkach. Tylne koła są od strony przejścia, co ułatwia wycofanie wybranego roweru.',
  f"{int(now['wschod'])} mm",'Pas przy Kii. Manewr wymaga przestawienia roweru w bok. Przy mijaniu kierownic pozostaje ok. 12 mm. Konieczna próba na miejscu.'),
 ('h','Kosiarka\nprzy bramie','Wjazd',
  'Kosiarka stoi luzem na posadzce we wschodnim narożniku. Przy otwartej bramie można wysunąć ją przed maskę Kii. Pałąk rozkłada się na podjeździe.',
  '85 × 49 cm','Przyjęte wymiary po złożeniu uchwytu. Zmierzyć rzeczywistą szerokość po kołach i rozstaw prowadnic bramy.'),
 ('c','Warsztat\ni półki','Ściana południowa',
  'Otwarty warsztat 140 cm bez drzwiczek, tablica narzędziowa i ciągły blat dębowy 2,34 m do okna O11. Jedna ciągła górna półka +2040 z pojemnikami łączy regał, O11, warsztat i wnękę gospodarczą.',
  '140 × 49 cm','Wymiary blatu warsztatu na wysokości 90 cm. Pod O11 wolna przestrzeń na wsuwane skrzynki i szybki dostęp do szafki CO01+LS01. GN34 +1100 i LED GrW.'),
 ('d','Wallbox\ni kranik','Zachód',
  'W8 obok stanowiska Tourana z odwieszonym przewodem. Przy bramie kranik wody surowej ZG-BR (+600) do mycia podjazdu i garażu, a w bezpiecznej odległości 74 cm podniesione gniazdo IP54 GN33b (+1250).',
  '11 kW','Założenie z rev2 z dynamicznym ograniczaniem mocy (DLB). Wszystkie gniazda robocze garażu podniesione (GN33/W12 na +1200). W9 na wschodzie pozostaje rezerwą.'),
 ('e','PV, BESS\ni zaplecze','Południe',
  'Fronius GEN24 12.0 Plus wisi pionowo nad BYD HVM 13.8 kWh na jednej niepalnej płycie 80 cm (zapas +299 mm na 6. moduł 16,6 kWh). Obok wnęka gospodarcza 54 cm na myjkę i drabinę.',
  f"{int(now['zakupy'])} mm",'Od tyłu Kii do krawędzi półki pod O11. Przed magazynem przy Touranie jest 1115 mm + klejony odbojnik kół na posadzce. Połać S: 15–16 paneli (7,2–8,0 kWp).'),
 ('g','Powrót\nwieczorem','Od drzwi domu',
  'Białe ściany na całej wysokości odbijają światło. Na posadzce proponuję jasnoszarą żywicę poliuretanową z kwarcem i warstwą odporną na UV.',
  '4000 K','Założona barwa światła. Cel dla blatu to 500 lx. GrW pod dolną półką ma własny włącznik i świeci bezpośrednio na stół.'),
 ('i','Otwarta\nbrama','Światło przy wjeździe',
  'Kinkiety Gr1a i Gr1b kierują światło w dół od ścian bocznych. Oprawa Gr4 nad przejściem znajduje się za otwartym płatem, przed podciągiem.',
  '200 mm','Zapas nad kinkietami do spodu bramy. Szacunek dla całego garażu to 144–192 lx. Potrzebne pliki fotometryczne i pomiar prowadnic.'),
 ('j','Zlew w rogu\nSW','Narożnik SW',
  'Wodoodporna szafka grafitowa 80 × 50 × 85 cm dosunięta do narożnika SW, z komorą odsuniętą 15 cm od ściany płd., baterią z wyciąganą wylewką i opaską ochronną na obu ścianach.',
  '80 × 50 cm','Krawędź zlewu na wysokości 85 cm. Drzwi do maszynowni 1.14 otwierają się do środka 1.14. Zlew podłączony do ZW, CWU i odpływu DN50 pod płytą.'),
]
def line(page,x,y,x2):
    page.draw_line((x,y),(x2,y),color=(.69,.75,.70),width=.7)

def text(page,x,y,s,size=11,bold=False,color=dark,w=188,h=36):
    rv=page.insert_textbox((x,y,x+w,y+h),s,fontname='Semibold' if bold else 'Regular',
        fontfile=str(fonts/('segoeuib.ttf' if bold else 'segoeui.ttf')),fontsize=size,
        color=color,lineheight=1.36)
    if rv<0:
        raise ValueError((s,rv))

def sheet(i):
    page=doc.new_page(width=1024,height=536)
    page.draw_rect(page.rect,color=None,fill=paper)
    text(page,819,22,'BAGNÓWKA    /    1.15',10,True,teal)
    line(page,819,48,1004)
    line(page,819,485,1004)
    text(page,819,499,'G7    /    Zatwierdzony',9,True,teal)
    text(page,975,499,f'{i:02} / 11',9,True,teal,w=42)
    return page

for i,(key,title,side,description,number,note) in enumerate(pages,1):
    page=sheet(i)
    img=next(folder.glob(f'15{key}_*.png'))
    page.insert_image((0,0,800,536),filename=str(img))
    text(page,819,65,side.upper(),9,True,rust)
    text(page,819,90,title,25,True,w=195,h=85)
    text(page,819,184,description,11.3,h=151)
    line(page,819,337,1004)
    text(page,819,351,number,19,True,teal)
    text(page,819,389,note,10.15,h=94)
    if key in 'bcdehij':
        text(page,819,461,'Widok bez aut',8,True,rust,h=17)

page=sheet(11)
text(page,819,65,'KOLEJNY ETAP',9,True,rust)
text(page,819,90,'Dwa auta\nelektryczne',23,True,w=195,h=80)
text(page,819,184,'Sprawdzono dwa obrysy po 4500 × 2000 mm z lusterkami. Przed wyborem modeli trzeba pomierzyć drzwi, zasięg przewodów i miejsce do obsługi bagażnika.',11.3,h=150)
line(page,819,337,1004)
text(page,819,351,'W9',19,True,teal)
text(page,819,389,'Puszka oraz peszel Ø50 z pilotem i oddzielny Ø25 z Cat.6. Drugą ładowarkę i jej zabezpieczenia przewidziano na późniejszy etap.',10.15,h=95)
text(page,42,45,'Ile miejsca zostaje po zmianie aut?',26,True,w=735,h=52)
text(page,43,99,'Wymiary w milimetrach przy parkowaniu na osiach obu stanowisk',13,color=teal,w=725)
for x,t in [(43,'PRZEŚWIT'),(475,'TOURAN I RIO'),(661,'DWA EV')]:
    text(page,x,165,t,10,True,rust,w=145)
for j,(key,name) in enumerate([('srodek','Pomiędzy lusterkami'),('wschod','Od prawego lusterka do rowerów'),
                              ('zakupy','Od tyłu auta do półki na zakupy'),('bess','Od tyłu auta A do magazynu energii'),
                              ('brama','Mniejszy odstęp od krawędzi bramy'),('blat','Od tyłu auta do blatu warsztatowego')]):
    y=191+43*j
    line(page,43,y,752)
    text(page,43,y+10,name,13,w=405)
    for x,values in [(475,now),(661,ev)]:
        text(page,x,y+9,str(int(values[key])),14,True,teal,w=78)
line(page,43,449,752)
text(page,43,469,'Szczegóły wymiarowe zawiera rysunek F-1.15. Sprawdzenie obrysów nie obejmuje tolerancji parkowania.',10,w=710)
doc.set_toc([[1,t.replace('\n',' '),i] for i,(_,t,*_) in enumerate(pages,1)]+[[1,'Dwa auta elektryczne',11]])
doc.subset_fonts()
doc.save(folder/'Garaz_G3.pdf',deflate=True,garbage=4)
for i,page in enumerate(doc,1):
    page.get_pixmap(matrix=pdf.Matrix(.81,.81)).save(TMP/f'album_{i}.png')
