"""Generuje album z oryginalnych renderów W5. Uruchom po oględzinach każdego ujęcia."""
from pathlib import Path
import argparse
import json
import shutil

import pymupdf as pdf
from pralnia_funkcja import Pralnia, ROOM
from pralnia_wiz import OUT

FONT = Path('C:/Windows/Fonts')
PAPER = (0.973, 0.966, 0.943)
INK = (0.15, 0.225, 0.205)
COPPER = (0.53, 0.32, 0.20)
MUTED = (0.30, 0.35, 0.33)
RULE = (0.78, 0.78, 0.72)
BOOK = '1.03_Pralnia_W5.pdf'
DEST = ROOM/'02_wnetrze/W5'

# Kolejność prowadzi od całej ściany przez cykl prania do otwartej szafki.
def pages(p):
    length, height = p.rows['R02'][5:7]
    tech = p.f['technika']['szafka']
    m = p.measures()
    return [
        ('Zabudowa', 'ŚCIANA ZACHODNIA', ('Cała zabudowa',),
         'Przy wejściu stoi szafka gospodarcza. Dalej biegnie dębowy blat nad czterema koszami. Pralka i suszarka zamykają ciąg przy oknie.',
         [(f"{p.rows['R-TECH'][5]} mm", 'szerokość szafki'), (f'{length} mm', 'długość blatu'), ('1270 mm', 'miejsce na oba urządzenia')],
         'Widok przekrojowy. Kamerę ustawiono za przeciwległą ścianą, aby pokazać zabudowę w całości.'),
        ('Wejscie','WIDOK OD WEJŚCIA',('Droga do okna',),
         'Po lewej stronie można odłożyć kosz i odebrać pranie ze zsypu. Po prawej deska do prasowania składa się na ścianie obok okna.',
         [(f"{m['blat']:.0f} mm", 'przejście przy blacie'), (f"{m['agd']:.0f} mm", 'przed zamkniętym AGD'), ('80 mm', 'złożona deska z ramą')],
         'Widok zieleni za szybą jest poglądowy. Okno O3 ma stałe przeszklenie od posadzki.'),
        ('Blat_i_zsyp','SORTOWANIE',('Zsyp i suszenie',),
         'Klapa odbiornika otwiera się do góry. Obok rozsuwa się suszarka na drobne rzeczy. Cztery materiałowe kosze stoją bezpośrednio na posadzce.',
         [(f'{height} mm', 'wysokość blatu'), (f"{p.f['zsyp']['spod']-height} mm", 'od blatu do odbiornika'), ('300 × 400 mm', 'miejsce na jeden kosz')],
         'Podział od strony wejścia obejmuje rzeczy sportowe, białe, czarne i kolorowe. Okucia klapy wymagają doboru.'),
        ('Pralka_i_suszarka','PRANIE I SUSZENIE',('Półki na szynach',),
         'Pralka stoi bliżej koszy, suszarka przy oknie. Na dolnej półce są rzeczy codzienne, na najwyższej lekkie zapasy. Profil LED oświetla urządzenia.',
         [(f"{p.f['agd']['podest']} mm", 'wysokość podestów'), ('1600 / 1920 / 2240', 'poziomy półek w mm'), ('180 mm', 'pas przy pionie kanalizacji')],
         'Przy oknie znajduje się osłona przyłączy i pionu KS1. Dostęp do rewizji oraz mocowanie urządzeń wymagają potwierdzenia.'),
        ('Prasowanie','PRZY OKNIE',('Składana deska',),
         'Po zamknięciu obu bębnów można opuścić deskę. Jej szerszy koniec znajduje się przy gnieździe, a zwężony przy oknie.',
         [('1240 × 400 mm', 'powierzchnia deski'), ('900 mm', 'wysokość pracy'), (f"{m['prasowanie']:.0f} mm", 'przejście przy desce')],
         'Przed otwarciem suszarki złożyć deskę. Przy jednoczesnym otwarciu obu elementów zostałoby tylko 335 mm.'),
        ('Serwis','DOSTĘP SERWISOWY',('Za frontami',),
         'Dolne półki mieszczą suche akcesoria. Nad nimi osobne drzwi prowadzą do rozdzielnicy. Po odstawieniu trzech koszy i zdjęciu panelu można sięgnąć do rozdzielacza ogrzewania.',
         [(f"{tech['glebokosc']} mm", 'głębokość szafki'), ('550 × 1100 mm', 'front obudowy RPral'), ('12 obwodów', 'rozdzielacz CO02')],
         'Rozmieszczenie aparatury jest poglądowe. Wentylacja szafki, dostęp, ochrona przed wilgocią i trasy rur wymagają uzgodnienia z projektantami.'),
    ]


def sheet(doc, no, row, img):
    _, title, heading, body, facts, note = row
    ph = 760
    iw = round(ph * img.width/img.height)
    pw = iw+346
    pg = doc.new_page(width=pw, height=ph)
    pg.draw_rect(pg.rect, color=None, fill=PAPER)
    pg.insert_image(pdf.Rect(0,0,iw,ph), pixmap=img)
    for k,file in [('reg','segoeui.ttf'),('bold','segoeuib.ttf'),('serif','georgia.ttf')]:
        pg.insert_font(fontname=k, fontfile=str(FONT/file))
    x=iw+34
    def text(y,s,size=14,font='reg',color=INK,space=30):
        rect=pdf.Rect(x,y,pw-30,y+space)
        left=pg.insert_textbox(rect,s,fontsize=size,fontname=font,color=color,lineheight=1.38)
        if left<0:
            raise ValueError((s,left))
    def rule(y):
        pg.draw_line((x,y),(pw-34,y),color=RULE,width=.8)
    text(32,'BAGNÓWKA     /     1.03    PRALNIA',11,'bold',INK)
    rule(66)
    text(106,f'{no:02d}     /     {title}',11,'bold',COPPER)
    text(133,heading[0],29,'serif',INK,60)
    text(204,body,14,'reg',MUTED,150)
    for i,(v,k) in enumerate(facts):
        y=361+69*i
        rule(y)
        text(y+6,v,17,'bold',INK)
        text(y+33,k,12,'reg',MUTED)
    text(584,note,12,'reg',MUTED,99)
    rule(692)
    text(708,f'W5     /     DO AKCEPTACJI                         {no:02d}   —   06',10,'bold',COPPER)


def sprawdz_zestaw(src, rows, width):
    files=[]
    for key in 'abcdef':
        found=list(src.glob(f'W5_{key}_*.png'))
        if len(found)!=1:
            raise ValueError(f'Kadr {key} niejednoznaczny lub nieobecny')
        files.append(found[0])
    expected={row[0] for row in rows}
    if {f.stem[5:] for f in files}!=expected or len(list(src.glob('W5_*.png')))!=6:
        raise ValueError('Niespójne nazwy kadrów W5')
    for f in files:
        img=pdf.Pixmap(str(f))
        if max(img.width,img.height)!=width or img.colorspace.n!=3:
            raise ValueError(f'Błędny format {f.name}')


def album(width=1920, publish=False):
    p=Pralnia()
    if p.errors():
        raise ValueError(p.errors())
    cfg=json.loads((OUT/'scena.json').read_text('utf8'))
    if (p.f!=cfg['f'] or cfg['meble']!={k:[*v.bounds, p.rows[k][6]] for k,v in p.shapes.items()}
            or any(p.equipment[k]['box']!=bounds for k,bounds in cfg['technika'].items())):
        raise ValueError('Zmieniono układ od eksportu do Blendera')
    src=OUT/str(width)
    if width==1920:
        sprawdz_zestaw(src,pages(p),width)
    doc=pdf.open()
    files=[]
    for i,row in enumerate(pages(p),1):
        (f,)=src.glob('W5_*_'+row[0]+'.png')
        pix=pdf.Pixmap(str(f))
        assert max(pix.width,pix.height)==width and pix.colorspace.n==3
        sheet(doc,i,row,pix)
        files.append(f)
    doc.set_metadata({'title':'Bagnówka   /   1.03 Pralnia   /   W5'})
    doc.subset_fonts()
    doc.save(src/BOOK,garbage=4,deflate=True)
    doc.close()
    with pdf.open(src/BOOK) as doc:
        assert len(doc)==6
        for i,page in enumerate(doc,1):
            assert len(page.get_images())==1 and 'DO AKCEPTACJI' in page.get_text()
            page.get_pixmap(matrix=pdf.Matrix(.64,.64)).save(src/f'album_{i}.png')
    if publish:
        assert width==1920
        DEST.mkdir(parents=True,exist_ok=True)
        for f in [*files,src/BOOK]:
            dest=DEST/f.name
            shutil.copyfile(f,dest)
            assert dest.read_bytes()==f.read_bytes()
            print(dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--width',type=int,default=1920)
    cli.add_argument('--publikuj',action='store_true')
    args=cli.parse_args()
    album(args.width,args.publikuj)
