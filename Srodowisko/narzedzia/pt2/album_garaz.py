"""G1 • album ekranowy. Generować po obu kontrolach i renderach 15a–15g."""
import json
from pathlib import Path
import pymupdf as pdf
from garaz_g1 import DATA, ROOM, TMP, ROOT, check

folder=ROOM/'02_wnetrze'
pts=json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))['punkty']
now,errors=check(DATA['meble'],pts)
ev,errors2=check(DATA['meble'],pts,True)
if errors or errors2:
    raise ValueError(errors+errors2)
fonts=Path('C:/Windows/Fonts')
doc=pdf.open()
doc.set_metadata({'title':'Garaż dwustanowiskowy • Bagnówka 1.15','subject':'Wnętrze G1 do uzgodnienia'})
dark=(.083,.177,.169)
teal=(.119,.333,.30)
rust=(.61,.285,.13)
paper=(.963,.957,.931)
pages=[
 ('a','Garaż na\ndwa auta','Od podjazdu',
  'Po prawej stoi srebrny Touran, po lewej granatowa Kia Rio sedan. Oba auta parkują przodem do bramy. Za nimi zostaje droga do domu i okna podawczego.',
  '5,50 m','Szerokość otworu bramy. Lakiery i detale nadwozi są propozycją. Przyjęto Tourana I GP z relingami.'),
 ('f','Miejsce na\nprzejście','Widok z góry',
  'Północ jest u góry. Od strony domu można dojść do aut środkiem lub przejść po wschodniej stronie Kii do rowerów i stołu.',
  f"{int(now['srodek'])} mm",'Pomiędzy lusterkami. Założono rozpiętość 2040 mm dla VW i 1960 mm dla Kii. Potrzebny jest pomiar obu aut.'),
 ('b','Cztery\nrowery','Wschód',
  'Każdy rower stoi na tylnym kole na osobnej, blokowanej podstawie. Wybrany zestaw wyjeżdża w bok, potem wzdłuż Kii i przed jej maską do otwartej bramy.',
  f"{int(now['wschod'])} mm",'Pas przy Kii. Dla podstawy z rowerem o głębokości do 870 mm najmniejszy luz z boku wynosi 55 mm. Potrzebna próba w skali 1 do 1.'),
 ('c','Warsztat\ni kosiarka','Przy bramie',
  'Dębowy blat, imadło i tablica na narzędzia. Lampa pod półką korzysta z gniazda GN34. Kosiarka złożona na platformie wyjeżdża w bok i obraca się przed stołem.',
  '140 × 62 cm','Wymiary blatu na wysokości 90 cm. Przyjęta kosiarka ma po złożeniu 49 × 85 cm. Przed zakupem sprawdzić pałąk i kosz.'),
 ('d','Pierwszy\nwallbox','Zachód',
  'W8 obok stanowiska Tourana. Przewód odwieszony na uchwyt pozostawia wolną posadzkę. Przed wyborem auta trzeba sprawdzić zasięg przewodu do portu.',
  '11 kW','Założenie z rev2 z dynamicznym ograniczaniem mocy. Ujęcie 03 pokazuje zaślepioną puszkę W9 na przeciwległej ścianie.'),
 ('e','Zakupy\ni technika','Południe',
  'Pod oknem O11 znajduje się półka na zakupy. Obok są falownik i dwie zamknięte szafy rozdzielcze. Zlew mieści się przy drzwiach do pomieszczenia technicznego.',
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
    text(page,819,499,'G1    /    Do uzgodnienia',9,True,teal)
    text(page,975,499,f'{i:02} / 08',9,True,teal,w=42)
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
    if key in 'bcde':
        text(page,819,461,'Widok bez aut',8,True,rust,h=17)

page=sheet(8)
text(page,819,65,'KOLEJNY ETAP',9,True,rust)
text(page,819,90,'Dwa auta\nelektryczne',23,True,w=195,h=80)
text(page,819,184,'Sprawdzono dwa obrysy po 4550 × 2000 mm z lusterkami. Przed wyborem modeli trzeba pomierzyć drzwi, zasięg przewodów i miejsce do obsługi bagażnika.',11.3,h=150)
line(page,819,337,1004)
text(page,819,351,'W9',19,True,teal)
text(page,819,389,'Puszka oraz peszel Ø50 z pilotem i oddzielny Ø25 z Cat.6. Drugą ładowarkę i jej zabezpieczenia przewidziano na późniejszy etap.',10.15,h=95)
text(page,42,45,'Ile miejsca zostaje po zmianie aut?',26,True,w=735,h=52)
text(page,43,99,'Wymiary w milimetrach przy parkowaniu na osiach obu stanowisk',13,color=teal,w=725)
for x,t in [(43,'PRZEŚWIT'),(475,'TOURAN I RIO'),(661,'DWA EV')]:
    text(page,x,165,t,10,True,rust,w=145)
for j,(key,name) in enumerate([('srodek','Pomiędzy lusterkami'),('wschod','Od prawego lusterka do rowerów'),
                              ('zakupy','Od tyłu auta do półki na zakupy'),('regaly','Od tyłu auta do rozdzielnicy'),
                              ('brama','Mniejszy odstęp od krawędzi bramy'),('wozek','Luz boczny przy wyprowadzaniu roweru')]):
    y=191+43*j
    line(page,43,y,752)
    text(page,43,y+10,name,13,w=405)
    for x,values in [(475,now),(661,ev)]:
        text(page,x,y+9,str(int(values[key])),14,True,teal,w=78)
line(page,43,449,752)
text(page,43,469,'Szczegóły wymiarowe zawiera rysunek F-1.15. Sprawdzenie obrysów nie obejmuje tolerancji parkowania.',10,w=710)
doc.set_toc([[1,t.replace('\n',' '),i] for i,(_,t,*_) in enumerate(pages,1)]+[[1,'Dwa auta elektryczne',8]])
doc.subset_fonts()
doc.save(folder/'Garaz_G1.pdf',deflate=True,garbage=4)
for i,page in enumerate(doc,1):
    page.get_pixmap(matrix=pdf.Matrix(.81,.81)).save(TMP/f'album_{i}.png')
