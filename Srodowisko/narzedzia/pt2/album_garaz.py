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
doc.set_metadata({'title':'Garaż dwustanowiskowy • Bagnówka 1.15','subject':'Wnętrze G3 do uzgodnienia'})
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
 ('c','Warsztat\ni półki','Wnęka przy spiżarni',
  'Dębowy blat z imadłem znajduje się obok okna O11. Nad nim są dwie półki i tablica na narzędzia. Na drugiej stronie okna staną regał i pojemniki.',
  '97,6 × 49 cm','Wymiary blatu na wysokości 90 cm. Za Kią zostaje 98 cm do jego krawędzi. Lampę pod półką zasila gniazdo GN34.'),
 ('d','Pierwszy\nwallbox','Zachód',
  'W8 obok stanowiska Tourana. Przewód odwieszony na uchwyt pozostawia wolną posadzkę. Przed wyborem auta trzeba sprawdzić zasięg przewodu do portu.',
  '11 kW','Założenie z rev2 z dynamicznym ograniczaniem mocy. W10 obok magazynu energii. W9 na wschodzie pozostaje rezerwą.'),
 ('e','Zakupy\ni technika','Południe',
  'Pod oknem O11 znajduje się półka na zakupy. Obok warsztatu stoi magazyn energii. Falownik zawieszony jest w odstępie 30 cm od obu stref.',
  f"{int(now['zakupy'])} mm",'Od tyłu Kii do krawędzi półki. Przed magazynem przy Touranie jest 1115 mm. Sprawdzić ochronę przed uderzeniem.'),
 ('g','Powrót\nwieczorem','Od drzwi domu',
  'Białe ściany na całej wysokości odbijają światło. Na posadzce proponuję jasnoszarą żywicę poliuretanową z kwarcem i warstwą odporną na UV.',
  '4000 K','Założona barwa światła. Cel dla blatu to 500 lx. GrW pod dolną półką ma własny włącznik i świeci bezpośrednio na stół.'),
 ('i','Otwarta\nbrama','Światło przy wjeździe',
  'Kinkiety Gr1a i Gr1b kierują światło w dół od ścian bocznych. Oprawa Gr4 nad przejściem znajduje się za otwartym płatem, przed podciągiem.',
  '200 mm','Zapas nad kinkietami do spodu bramy. Szacunek dla całego garażu to 144–192 lx. Potrzebne pliki fotometryczne i pomiar prowadnic.'),
 ('j','Zlew przy\ndrzwiach','Narożnik SW',
  'Komora ze stali przy zachodniej ścianie dosunięta do narożnika. Otwarty spód ułatwi mycie posadzki. Drzwi do 1.14 otwierają się w głąb maszynowni.',
  '55 × 45 cm','Krawędź zlewu na wysokości 85 cm. Odpływ i podejścia wody wymagają ponownego wytyczenia po przeniesieniu zlewu.'),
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
    text(page,819,22,'BAGNÓWKA    /    1.14 + 1.15',10,True,teal)
    line(page,819,48,1004)
    line(page,819,485,1004)
    text(page,819,499,'G3    /    Do uzgodnienia',9,True,teal)
    text(page,975,499,f'{i:02} / 14',9,True,teal,w=42)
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
page=sheet(12)
obs=technical()
text(page,819,65,'WSPÓLNA LOKALIZACJA',9,True,rust)
text(page,819,90,'Szafy poza\ngarażem',23,True,w=195,h=80)
text(page,819,184,'Proponuję zastąpić trzy obudowy jedną wspólną rozdzielnicą RG. Zachowujemy osobne sekcje zasilania i automatyki. RACK i centrala SATEL pozostają oddzielnie.',11.2,h=150)
line(page,819,337,1004)
text(page,819,351,'1095 mm',19,True,teal)
text(page,819,389,'Od frontu RG do zmiękczacza. Proponuję zdejmowane osłony. Kolektor sond przesunięty o 38 cm dla dostępu do wodomierza.',10.1,h=95)
text(page,38,28,'Pomieszczenie techniczne 1.14',23,True,w=740,h=44)
text(page,40,74,'Propozycja E15.2 z rozbudowaną szafą sieciową',12,color=teal,w=755)
def xy(x,y):
    return 40+(x-135)*.126,138+(-7015-y)*.126
outline=[(1690,-7015),(3585,-7015),(3585,-8825),(2485,-8825),(2485,-9425),
         (135,-9425),(135,-7015),(770,-7015)]
page.draw_polyline([xy(*p) for p in outline],color=dark,width=3,closePath=False)
page.draw_line(xy(825,-7015),xy(825,-7795),color=rust,width=1.5)
page.draw_sector(xy(825,-7015),xy(825,-7795),90,fullSector=False,color=rust,width=.6)
text(page,xy(770,-7015)[0],117,'Do garażu',10,True,rust,w=100)
for name,shape in obs.items():
    label={'SATEL':'SAT','RG':'RG','WODA':'ZW','CO01':'CO01'}.get(name,name)
    c=shape.centroid
    face=(.91,.8,.65) if name in ['SATEL','RG','RACK'] else (.78,.87,.85)
    page.draw_polyline([xy(*p) for p in shape.exterior.coords],color=teal,fill=face,width=.9)
    xx,yy=xy(c.x,c.y)
    if name in ['SATEL','WODA']:
        page.insert_text((xx+3,yy+len(label)*3),label,fontsize=9,fontname='Semibold',color=dark,rotate=90)
    else:
        text(page,xx-len(label)*2.8,yy-6,label,9,True,w=56,h=18)

a,b=xy(635,-7220),xy(1730,-7220)
page.draw_line(a,b,color=rust,width=1.6)
text(page,a[0]+54,a[1]+3,'1095 mm',10,True,rust,w=75)
text(page,500,118,'Ściana zachodnia',14,True,w=297)
for i,(k,label) in enumerate([('RG','1100 × 500 × 2200'),('SATEL','400 × 120 × 400'),('RACK','600 × 600 × 1600'),('Cokół pod RACK','400'),('Pas przed RG','1000'),('Pas przed RACK','700')]):
    y=160+i*33
    line(page,500,y-5,766)
    text(page,500,y,k,11,w=140)
    text(page,628,y,label,11,True,teal,w=149)
text(page,500,367,'Szerokość × głębokość × wysokość w mm. Dostęp od wschodu. Przy serwisie RG zamknąć drzwi D3, które po otwarciu zajmują część przejścia.',10.6,w=258,h=86)
text(page,40,469,'Rzut wg modelu domu. Brąz oznacza szafy i centralę alarmową, zieleń urządzenia sanitarne. Zobacz F-1.14.',10,w=753)
rows,loads,cables,power=budget()
page=sheet(13)
text(page,819,65,'BILANS APARATURY',9,True,rust)
text(page,819,90,'Dwa pola\npo 312M',23,True,w=195,h=80)
text(page,819,184,'W trzech sekcjach rev2 zajęto 347 miejsc. Doliczam 37 na sterowanie ogrodem, zasilanie, ochronę i ściemniacze. Rezerwa na W9 mieści się już w rev2.',11.2,h=150)
line(page,819,337,1004)
text(page,819,351,'38,5% wolne',19,True,teal)
text(page,819,389,'To zapas dla całej szafy. Przed zamówieniem potrzebny jest rysunek prefabrykatora z listwami, prowadzeniem kabli i chłodzeniem.',10.1,h=95)
text(page,38,28,'Rozdzielnica wspólna dla domu i garażu',23,True,w=750,h=50)
text(page,40,77,'Każdy wiersz to 24 miejsca modułowe. Kolorem oznaczono zajętość z rezerwami celowymi.',11.6,color=teal,w=740)
for index,title in enumerate(['A   /   Zasilanie i odpływy','B   /   Automatyka i zasilacze']):
    x=40+index*386
    text(page,x,117,title,13,True,w=340)
    for j,(k,_,desc,v) in enumerate(rows[13*index:13*index+13]):
        y=157+23*j
        text(page,x,y,k,9.5,True,rust)
        text(page,x+32,y,desc,9.5,w=164)
        for z in range(24):
            u=x+193+z*5
            page.draw_rect((u,y+2,u+4,y+12),fill=(teal if index else rust) if z<v else (.82,.85,.82),color=None)
        text(page,x+323,y,str(v),9.5,True,w=27)
line(page,40,461,765)
text(page,40,473,'384 z 624M   /   Identyfikatory grup i podział na sekcje na arkuszu F-1.14. Obudowa projektowa 110 × 50 × 220 cm.',10,w=750)
page=sheet(14)
text(page,819,65,'SIEĆ DOMOWA',9,True,rust)
text(page,819,90,'RACK 19″\n32U',23,True,w=195,h=80)
text(page,819,184,'Szafa obok centrali SATEL. Ciężki UPS na dole, rejestrator i serwer pośrodku, sieć u góry. Trzy panele po 24 porty pozwolą zakończyć 46 torów i rozbudować instalację.',11.2,h=150)
line(page,819,337,1004)
text(page,819,351,'10U wolne',19,True,teal)
text(page,819,389,'Wentylacja w dachu szafy. Przed zakupem sprawdzić głębokość urządzeń wraz z wtykami, masę UPS i dostęp serwisowy.',10.1,h=95)
text(page,38,28,'Od światłowodu do rejestratora',23,True,w=750,h=45)
text(page,40,76,'Numeracja od dołu. Jasne pola pozostają wolne.',11.5,color=teal,w=740)
for u in range(1,33):
    y=485-u*11.4
    page.draw_rect((40,y,355,y+11),fill=(.88,.89,.86),color=None)
    text(page,46,y-1,f'{u:02}',7.9,True,w=28,h=13)
for u,n,t in CONFIG['rack_u']:
    y=485-(u+n-1)*11.4
    page.draw_rect((73,y,355,y+n*11.4-1),fill=(.74,.84,.8) if u>=19 else (.92,.81,.68),color=None)
    text(page,82,y-1+(n-1)*5.7,t,8.35,True,w=268,h=15)
for i,(name,desc) in enumerate([
    ('01    /    Router i przełączniki','Światłowód i ONT w U28, router w U27. SW-A przeznaczony głównie dla PoE+, SW-B dla LAN. Każdy po 48 portów RJ45.'),
    ('02    /    Kamery i zasilanie','NVR zajmuje U07–08. Budżet 20 odbiorników PoE oszacowano na 312 W. Założenie dla SW-A to 480 W, do weryfikacji po wyborze urządzeń.'),
    ('03    /    Rozbudowa','Wolne U06, U14–18, U29–32. Przy 48 gniazdach paneli zostałyby tylko dwa wolne. Przy 72 zostaje 26. Lista torów w Bilans_G3.md.')]):
    y=122+i*126
    line(page,398,y-9,760)
    text(page,398,y,name,13,True,teal,w=374)
    text(page,398,y+30,desc,11.3,w=350,h=83)
doc.set_toc([[1,t.replace('\n',' '),i] for i,(_,t,*_) in enumerate(pages,1)]+[[1,'Dwa auta elektryczne',11],[1,'Analiza 1.14',12],[1,'Rozdzielnica',13],[1,'RACK',14]])
doc.subset_fonts()
doc.save(folder/'Garaz_G3.pdf',deflate=True,garbage=4)
for i,page in enumerate(doc,1):
    page.get_pixmap(matrix=pdf.Matrix(.81,.81)).save(TMP/f'album_{i}.png')
