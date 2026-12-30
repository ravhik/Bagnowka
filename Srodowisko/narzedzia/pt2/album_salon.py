"""Album S1. Sześć ujęć A3 i pięć arkuszy zachowanych w formacie A2."""
from pathlib import Path
import pymupdf as pdf
from salon_s1 import ROOM, ROOT, Salon

folder = ROOM/'S1'
kadry = [
    ('b','Salon S1','Ściana z telewizorem','Matowy panel i wisząca szafka mają wspólne krawędzie. Dąb powtarza się na półce kominka. Po obu stronach ekranu stoją dwie kolumny.','85″','Ekran na początek. Panel mieści też telewizor 100″.'),
    ('a','Od jadalni','Przejście na taras','Szezlong Sofii i podnóżek są przy oknie. Piąte miejsce to fotelik przy podłokietniku. W dzień zasłona lub żaluzja ogranicza odbicie okna w ekranie.','922 mm','Droga do drzwi. Zawias od strony stałego szklenia do potwierdzenia.'),
    ('d','Szafka RTV','Po zdjęciu dwóch ramek','Tkanina w kolorze taupe ukrywa konsolę i amplituner. Sprzęt wysuwa się do przodu. Przed produkcją trzeba sprawdzić wtyki, wentylację oraz mocowanie do ściany.','120 mm','Wolna przestrzeń pod szafką. Skrajne szuflady otwiera się naciskiem.'),
    ('c','Wieczór','Światło na zasłonie','Ukryty profil podkreśla fałdy lnu. Małe białe tuby mają ciemne wnętrze i cofnięte źródło światła. Sufit pozostaje gładki.','1 klawisz','Całe LED salonu. Trzy lampy stoją w jednej linii. Rozwinięcie narożnika na arkuszu F-1.09-01.'),
    ('f','Rozmowa','Ciepłe światło','Wąski snop podkreśla spiek nad kominkiem. Trzy tuby w jednej linii oświetlają stolik i przejście. Przy panelu widać światło odbite od ściany.','45 / 35 / 22%','Nastawy początkowe dla grup S1, S3 i S4. Do regulacji po zmroku.'),
    ('e','Film','Widok z sofy','Oprawy na suficie i podświetlenie zasłony są wyłączone. Zostaje delikatne tło za panelem. Zacząć od minimum i sprawdzić odbicia także z fotelika.','100″','Docelowa rezerwa. Oś obu ekranów na wysokości 1173 mm.'),
]


def album():
    doc=pdf.open()
    toc=[]
    fon=Path('C:/Windows/Fonts')
    ziel=(.15,.22,.20)
    miedz=(.49,.32,.20)
    for i,(k,title,sub,tekst,liczba,opis) in enumerate(kadry,1):
        pg=doc.new_page(width=1191,height=842)
        pg.draw_rect(pg.rect,fill=(.96,.951,.928),width=0)
        pg.insert_image(pdf.Rect(0,0,894,842),filename=str(next((folder/'02_wnetrze').glob('S1_'+k+'_*.png'))))
        for name,tt in [('A','arial'),('B','arialbd'),('G','georgia')]:
            pg.insert_font(fontname=name,fontfile=str(fon/(tt+'.ttf')))
        def txt(y,napis,roz=14,font='A',kol=ziel,h=140):
            rem=pg.insert_textbox((921,y,1163,y+h),napis,fontname=font,fontsize=roz,color=kol,lineheight=1.38)
            if rem<0:
                raise ValueError(napis)
        txt(88,'BAGNÓWKA     /     1.09     +     S1',11,'B',miedz)
        txt(178,title,32,'G')
        txt(242,sub,15,'B')
        txt(289,tekst,14,h=206)
        pg.draw_line((921,511),(1160,511),color=miedz,width=.6)
        txt(536,liczba,21,'G',miedz)
        txt(589,opis,13)
        txt(741,'WNĘTRZE 22.12.2026     /     ŚWIATŁO 29.12.2026',10,'B',miedz,h=40)
        pg.insert_text((32,57),f'W N Ę T R Z A      /      S A L O N                                        0{i}     —     06',fontname='B',fontsize=11,color=ziel)
        pg.insert_text((32,777),'Koncepcja zatwierdzona     /     Wizualizacja poglądowa     /     Dokumentacja wymiarowa na arkuszach 7–10',fontname='A',fontsize=11,color=ziel)
        toc.append([1,title,i])
    for sub in ('01_funkcja','03_instalacje'):
        for p in sorted((folder/sub).glob('*.pdf')):
            with pdf.open(p) as ark:
                assert len(ark)==1 and abs(ark[0].rect.width-1684)<1
                doc.insert_pdf(ark)
                toc.append([1,p.stem.replace('_',' '),len(doc)])
    assert len(doc)==10
    doc.set_toc(toc)
    doc.subset_fonts()
    doc.save(folder/'Salon_S1.pdf',deflate=True,garbage=4)
    with pdf.open(folder/'Salon_S1.pdf') as wynik:
        for i in range(6):
            wynik[i].get_pixmap(dpi=38).save(ROOT/f'Srodowisko/_build/S1/album{i}.png')


if __name__=='__main__':
    album()
