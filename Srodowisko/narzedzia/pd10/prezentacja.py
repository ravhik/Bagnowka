"""Publikacja kart poddasza po druku, walidacji i renderach."""
import shutil
import yaml
import pymupdf as pdf
from openpyxl import load_workbook
from dane_pd10 import POD, DIR, OUT

DECYZJE = {
    1:'Zaakceptowany 27.12.2026, bez kinkietów (P-263). Uzgodnić detal balustrady. O8 ma stałe dolne pole do H 900, nad siedziskiem tylko uchylne. Wykonać pomiar Wi-Fi po zamontowaniu drzwi.',
    2:'Potwierdzić stronę piszącą, zasięg skrzydła O8 i wysokość fotela. Wybrać oprawę do rysowania po próbie na A3.',
    3:'Zaakceptowana 27.12.2026 (P-265). Wstrzymać zamówienie sauny. Uzgodnić dopływ powietrza, strefy mokre, rzędne KS1 i przepust zsypu.',
    4:'Potwierdzić z architektem wariant P-110 bez okna O10c i sprawdzić światło dzienne przed zmianą zamówienia okien.',
    5:'Pomierzyć Sd-2 z okładziną przed produkcją M06 i M04. Sprawdzić dostęp do klamki O8 z zamontowanym monitorem.',
    6:'Zaakceptowana 27.12.2026 (P-264). Wstrzymać zakup T04 ATX-SRX-650 (380 kg) do potwierdzenia nośności stropu przez konstruktora. Sprawdzić dostęp serwisowy do W17 nad lustrem.',
    7:'Sprawdzić szablonem wniesienie Q600. Potwierdzić warstwę pod krokwiami na rury Ø90.',
}
PARY={1:('Okno','Hol'),2:('Nauka','Oparcie'),3:('Lustro','Kapiel'),4:('Tapeta','Szafa'),
      5:('Calosc','Oparcie'),6:('Wejscie','W17'),7:('Zabudowa','Calosc')}
POKOJE={i:yaml.safe_load((r/'pokoj.yaml').read_text('utf8')) for i,r in sorted(DIR.items())}
W=load_workbook(POD/'Zestawienia_PD10.xlsx',data_only=True)
D=pdf.open()
TRESC=[]
def rgb(s):
    return tuple(c/255 for c in bytes.fromhex(s))
tusz=rgb('203E3B')
ochra=rgb('99472D')
tlo=rgb('FAF8F3')
def napis(x,y,w,h,t,s=14,b=False,k=tusz):
    z=a.insert_textbox((x,y,x+w,y+h),t,fontsize=s,fontname='bold' if b else 'reg',color=k,lineheight=1.23)
    if z<0:raise ValueError((t,z))
def strona(nazwa):
    global a
    a=D.new_page(width=1100,height=780)
    TRESC.append([1,nazwa,len(D)])
    a.draw_rect(a.rect,fill=tlo,color=None)
    for k,j in [('reg','arial'),('bold','arialbd')]:
        a.insert_font(fontname=k,fontfile='C:/Windows/Fonts/'+j+'.ttf')
    napis(39,23,730,21,'B A G N Ó W K A     /     P O D D A S Z E                                       P D 1 0     •     2 6 . 1 2 . 2 0 2 6',11,True)
    napis(849,23,242,22,'DO UZGODNIEŃ     /     '+str(len(D)).zfill(2),11,True,ochra)
    a.draw_line((39,48),(1061,48),color=tusz,width=.6)
    a.draw_line((39,736),(1061,736),color=tusz,width=.6)
    napis(39,746,1000,25,'Koncepcja do oceny inwestora   /   Wymiary w mm na arkuszach F, IE i IS   /   Przed realizacją wymagane uzgodnienia branżowe',11)
def obraz(f,x,y,w,h):
    a.insert_image((x,y,x+w,y+h),filename=str(f))
def dane(i):
    return [r for r in list(W['Ergonomia'].values)[1:] if r[0]==f'2.0{i}']

modele=POD/'Modele'
modele.mkdir(exist_ok=True)
wiz=OUT/'Wizualizacje'
for f in [OUT/'IFC/Bagnowka_PD10.ifc',wiz/'Poddasze_PD10.blend',OUT/'Kontrola/IFC.json']:
    shutil.copy2(f,modele/f.name)
shutil.copy2(OUT/'Tapeta/Tapeta_2.04_druk_1-10.pdf',DIR[4]/'02_wnetrze/Tapeta_2.04_druk_1-10.pdf')     # P-255
shutil.copy2(OUT/'Tapeta/Tapeta_2.02_druk_1-10.pdf',DIR[2]/'02_wnetrze/Tapeta_2.02_druk_1-10.pdf')     # P-261
for f in sorted(wiz.glob('*.png')):
    i=int(f.name[:2])
    if i==0:
        shutil.copy2(f,POD/f.name)
        continue
    cel=DIR[6 if i==9 else i]/'02_wnetrze'
    cel.mkdir(exist_ok=True)
    shutil.copy2(f,cel/f.name.replace('09_','06_'))
strona('Poddasze  /  Przegląd')
napis(39,76,1020,68,'Poddasze domu w Bagnówce',42,True)
napis(41,143,1020,43,'Wnętrza, oświetlenie, elektryka, automatyka i instalacje sanitarne',21,False,ochra)
obraz(POD/'00_Rzut.png',39,196,689,484)
napis(756,200,300,30,'UKŁAD POMIESZCZEŃ',13,True,ochra)
for i,p in POKOJE.items():
    napis(756,226+34*i,307,31,p['pomieszczenie']+'    '+p['nazwa'],15,True)
napis(756,523,302,26,'JAK CZYTAĆ PROJEKT',13,True,ochra)
napis(756,557,302,154,'Najpierw oceń układ i sposób korzystania z każdego pokoju. Na końcu zebrano decyzje przed realizacją. Rysunki branżowe i tabele uzupełniają karty wnętrz. Widoki 3D pokazują proponowane wyposażenie.',15)
for i,p in POKOJE.items():
    n=p['pomieszczenie']
    t=p['projekt']
    r=DIR[i]
    nazwa=n+'   /   '+p['nazwa']
    strona(nazwa)
    napis(39,63,1020,46,nazwa,29,True)
    napis(40,109,1020,30,t['temat'],17,False,ochra)
    for j,k in enumerate(PARY[i]):
        obraz(r/'02_wnetrze'/f'{i:02}_{k}.png',39+521*j,152,501,352)
    for j,(ty,kl) in enumerate([('MATERIAŁY I ZABUDOWY','wykonczenie'),('CODZIENNE UŻYTKOWANIE','scenariusz'),
                                 ('STEROWANIE LOKALNE','sterowanie'),('INSTALACJE I DOSTĘP','koordynacja')]):
        x=39+(j%2)*521
        y=519+(j//2)*103
        napis(x,y,496,21,ty,11,True,ochra)
        napis(x,y+20,500,82,t[kl],13.3)
    # STATUS prowadzony ręcznie po PD10: nie nadpisywać.
    if (r/'STATUS.md').exists():
        continue
    (r/'STATUS.md').write_text(f"""# {n} · {p['nazwa']}

PD10 · 19.12.2026 · do oceny inwestora. Brak zgody na realizację.

| Bramka | Zakres | Status |
|---|---|---|
| 1 · Funkcja | [Rzut i rozwinięcia](01_funkcja/F-{n}.pdf) oraz [DWG](01_funkcja/F-{n}.dwg) | Do akceptacji |
| 2 · Wnętrze | [Wizualizacje](02_wnetrze/) i [karta pokoju](../Poddasze_PD10.pdf#page={i+1}) | Propozycja zależna od bramki 1 |
| 3 · Instalacje | [IE](03_instalacje/IE-{n}.pdf), [IS](03_instalacje/IS-{n}.pdf), pary DWG i [wyciąg](03_instalacje/wyciag_instalacji.md) | Koordynacja przed zamrożeniem wnętrza |

## Przed akceptacją

{DECYZJE[i]}

## Rejestr PD10

{t['temat']}. {t['koordynacja']}

[Szczegóły i odpowiedzialność](../Koordynacja_PD10.md) · [Punkty, zmiany osi i kontrole](../Zestawienia_PD10.xlsx).
""",encoding='utf8')
strona('Przed realizacją')
napis(39,65,1020,60,'Wymiary i decyzje przed realizacją',30,True)
for i,p in POKOJE.items():
    y=133+(i-1)*84
    d=dane(i)
    napis(39,y,75,30,p['pomieszczenie'],18,True,ochra)
    napis(118,y,388,76,'\n'.join(str(r[1])+'   /   '+r[2] for r in d[:3]),14,True)
    napis(525,y,536,77,DECYZJE[i],15)
    a.draw_line((39,y+71),(1061,y+71),color=rgb('CCD4D0'),width=.6)
for i in POKOJE:
    D[0].insert_link({'kind':pdf.LINK_GOTO,'from':pdf.Rect(756,226+34*i,1061,257+34*i),'page':i})
D.set_toc(TRESC)
D.set_metadata({'title':'Bagnówka  /  Poddasze PD10','subject':'Karty pomieszczeń do uzgodnień'})
D.subset_fonts()
D.save(POD/'Poddasze_PD10.pdf',garbage=4,deflate=True)
print('Wydano',len(D),'stron kart PD10.')
