"""G2 • album ekranowy. Generować po obu kontrolach i renderach 15a–15h."""
import json
from pathlib import Path
import pymupdf as pdf
from garaz_g2 import DATA, ROOM, TMP, ROOT, check, technical

folder=ROOM/'02_wnetrze/G2'
pts=json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))['punkty']
now,errors=check(DATA['meble'],pts)
ev,errors2=check(DATA['meble'],pts,True)
if errors or errors2:
    raise ValueError(errors+errors2)
fonts=Path('C:/Windows/Fonts')
doc=pdf.open()
doc.set_metadata({'title':'Garaż dwustanowiskowy • Bagnówka 1.15','subject':'Wnętrze G2 do uzgodnienia'})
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
  'Dębowy blat z imadłem znajduje się między RG-A a oknem O11. Nad nim są dwie półki i tablica na narzędzia. Poniżej mieszczą się szuflady i sześć pojemników.',
  '100 × 49 cm','Wymiary blatu na wysokości 90 cm. Za Kią zostaje 98 cm do jego krawędzi. Lampę pod półką zasila gniazdo GN34.'),
 ('d','Pierwszy\nwallbox','Zachód',
  'W8 obok stanowiska Tourana. Przewód odwieszony na uchwyt pozostawia wolną posadzkę. Przed wyborem auta trzeba sprawdzić zasięg przewodu do portu.',
  '11 kW','Założenie z rev2 z dynamicznym ograniczaniem mocy. W10 obok magazynu energii. W9 na wschodzie pozostaje rezerwą.'),
 ('e','Zakupy\ni technika','Południe',
  'Pod oknem O11 znajduje się półka na zakupy. Obie rozdzielnice są zgrupowane pomiędzy warsztatem a wejściem do pomieszczenia technicznego.',
  f"{int(now['zakupy'])} mm",'Od tyłu Kii do krawędzi półki. Magazyn energii przy wjeździe wymaga zatwierdzenia lokalizacji i sposobu ochrony przed uderzeniem.'),
 ('g','Powrót\nwieczorem','Od drzwi domu',
  'Przy zamkniętej bramie widać prowadnice, napęd i podciąg. Szarozielona lamperia sięga 115 cm. Na posadzce i cokole zaproponowano szary gres techniczny.',
  '4000 K','Barwa opraw sufitowych. Zależnie od strumienia wybranych opraw szacunek wynosi 125 lub 165 lx. Potrzebne są obliczenia fotometryczne.'),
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
    text(page,819,22,'BAGNÓWKA     /     1.15',10,True,teal)
    line(page,819,48,1004)
    line(page,819,485,1004)
    text(page,819,499,'G2    /    Do uzgodnienia',9,True,teal)
    text(page,975,499,f'{i:02} / 10',9,True,teal,w=42)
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
    if key in 'bcdeh':
        text(page,819,461,'Widok bez aut',8,True,rust,h=17)

page=sheet(9)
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
                              ('zakupy','Od tyłu auta do półki na zakupy'),('regaly','Od tyłu auta do uchwytu RG-E'),
                              ('brama','Mniejszy odstęp od krawędzi bramy'),('blat','Od tyłu auta do blatu warsztatowego')]):
    y=191+43*j
    line(page,43,y,752)
    text(page,43,y+10,name,13,w=405)
    for x,values in [(475,now),(661,ev)]:
        text(page,x,y+9,str(int(values[key])),14,True,teal,w=78)
line(page,43,449,752)
text(page,43,469,'Szczegóły wymiarowe zawiera rysunek F-1.15. Sprawdzenie obrysów nie obejmuje tolerancji parkowania.',10,w=710)
page=sheet(10)
obs,gaps=technical()
text(page,819,65,'PORÓWNANIE WARIANTÓW',9,True,rust)
text(page,819,90,'Gdzie ustawić\nszafy?',23,True,w=195,h=80)
text(page,819,184,'Proponuję pozostawić RG-E i RG-A w garażu. W pomieszczeniu 1.14 przeniesienie nawet jednej szafy wymagałoby zmiany układu urządzeń lub ich obsługi.',11.2,h=150)
line(page,819,337,1004)
text(page,819,351,f"{max(gaps.values())} mm",19,True,teal)
text(page,819,389,'Tyle jest między RACK a kolektorem sond. RG-A ma 750 mm szerokości, a RG-E 1000 mm. Obie szafy razem wymagają co najmniej 1750 mm.',10.1,h=95)
text(page,38,28,'Pomieszczenie techniczne 1.14',23,True,w=740,h=44)
text(page,40,74,'Wolne odcinki ścian przy obecnym ustawieniu urządzeń',12,color=teal,w=755)
def xy(x,y):
    return 40+(x-135)*.126,138+(-7015-y)*.126
outline=[(1690,-7015),(3585,-7015),(3585,-8825),(2485,-8825),(2485,-9425),
         (135,-9425),(135,-7015),(770,-7015)]
page.draw_polyline([xy(*p) for p in outline],color=dark,width=3,closePath=False)
page.draw_line(xy(825,-7015),xy(825,-7795),color=rust,width=1.5)
page.draw_sector(xy(825,-7015),xy(825,-7795),90,fullSector=False,color=rust,width=.6)
text(page,xy(770,-7015)[0],117,'Do garażu',10,True,rust,w=100)
for name,shape in obs.items():
    label={'SATEL':'SAT','RAUT':'R-AUT','WODA':'ZW','CO01':'CO01'}.get(name,name)
    c=shape.centroid
    face=(.91,.8,.65) if name in ['SATEL','RAUT','RACK'] else (.78,.87,.85)
    page.draw_polyline([xy(*p) for p in shape.exterior.coords],color=teal,fill=face,width=.9)
    xx,yy=xy(c.x,c.y)
    if name in ['SATEL','RAUT','WODA']:
        page.insert_text((xx+3,yy+len(label)*3),label,fontsize=9,fontname='Semibold',color=dark,rotate=90)
    else:
        text(page,xx-len(label)*2.8,yy-6,label,9,True,w=56,h=18)
a,b=xy(740,-9310),xy(1380,-9310)
page.draw_line(a,b,color=rust,width=1.6)
text(page,a[0]+16,a[1]-21,'640 mm',10,True,rust,w=75)
text(page,500,118,'Maksymalny wolny odcinek',14,True,w=297)
for i,(k,label) in enumerate(zip(gaps,['Zachód','Przy drzwiach po lewej','Przy drzwiach po prawej','Od spiżarni','Od kuchni','Przy uskoku','Między RACK a SOL'])):
    y=160+i*33
    line(page,500,y-5,766)
    text(page,500,y,label,11,w=199)
    text(page,704,y,str(gaps[k])+' mm',11,True,teal,w=78)
text(page,499,402,'Pas ściany o głębokości 200 mm. Bez nakładania szaf na inne urządzenia i bez dodatkowych luzów montażowych.',10,w=258,h=68)
text(page,40,469,'Schemat rzutu wg modelu domu. Brąz oznacza szafy elektryczne i teletechnikę, zieleń urządzenia sanitarne.',10,w=753)
doc.set_toc([[1,t.replace('\n',' '),i] for i,(_,t,*_) in enumerate(pages,1)]+[[1,'Dwa auta elektryczne',9],[1,'Analiza 1.14',10]])
doc.subset_fonts()
doc.save(folder/'Garaz_G2.pdf',deflate=True,garbage=4)
for i,page in enumerate(doc,1):
    page.get_pixmap(matrix=pdf.Matrix(.81,.81)).save(TMP/f'album_{i}.png')
