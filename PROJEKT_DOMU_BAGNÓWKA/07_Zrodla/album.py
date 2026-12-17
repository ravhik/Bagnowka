from publikuj import *
paths={'P4 F':'Pilotaz P4 projekt docelowy','PD06':'Poddasze PD06','PD07':'Poddasze PD07','PD07B':'Poddasze PD07/Wariant B','PD09':'Poddasze PD09'}
shots=[
('P4 F','01_kuchnia_od_jadalni','1.11   /   Kuchnia od jadalni'),
('P4 F','05_polwysep_bok_kamienny','1.11   /   Półwysep z kamiennym bokiem'),
('P4 F','11_lodowka_bez_zgody','1.11   /   Lodówka bez wnęki'),
('P4 F','14_panel_tablet_wlacznik','1.10   /   HA1 i KL25 przy schodach'),
('P4 F','18_spizarnia_blat','1.13   /   Blat w spiżarni'),
('P4 F','21_wieczor_gotowanie','1.11   /   Gotowanie'),
('P4 F','22_wieczor_kolacja','1.10   /   Kolacja'),
('PD06','01_Hol_Noc','2.01   /   Komunikacja nocą'),
('PD06','02_Lozko','2.02   /   Strefa snu'),
('PD06','02_Nauka','2.02   /   Biurko i przechowywanie'),
('PD07','03_Wejscie','2.03   /   Łazienka z sauną'),
('PD06','03_Sauna','2.03   /   Kabina sauny'),
('PD06','04_Wejscie','2.04   /   Widok od drzwi'),
('PD06','04_Nauka','2.04   /   Miejsce do nauki'),
('PD07B','05_Wejscie','2.05   /   Układ z warunkową podporą'),
('PD07B','05_Detal','2.05   /   Biurko i obudowa'),
('PD09','09_Wejscie','2.06   /   Wejście do siłowni'),
('PD09','09_Sila','2.06   /   Trening siłowy'),
('PD09','09_Bieg','2.06   /   Widok z bieżni na ekran i O9'),
('PD09','09_W17','2.06   /   W17 i lustro'),
('PD07','07_Filtry','2.07   /   Serwis rekuperatora'),
('PD07','07_RP1','2.07   /   Rezerwa miejsca na RP1')]
def album():
 r=PDF()
 for f in range(2):
  p=r.page('D01   /   Blender Cycles',('Parter','Poddasze')[f]+'    /    aksonometria','Uproszczone bryły z odciętymi ścianami. Umowna kolorystyka i oświetlenie studyjne. Widok bez dachu, sufitów i warstw instalacji.')
  pic(p,out/('04_Wizualizacje/Aksonometria_'+str(f)+'.png'),(30,115,814,788))
  y1=152
  for n,a in rooms.items():
   if n[0]==str(f+1):
    text1(p,848,y1,n,13,1,accent);text1(p,900,y1,a['nazwa'],13);y1+=33
  paragraph(p,848,690,290,'Podstawa układu    /    '+('P4 F i E2. Pod schodami obowiązuje rzut A01. Widok pokazuje bieg.' if not f else 'PD07B i PD09. Przesunięcie podpory wymaga zgody konstruktora.'),12,slate)
 for f,title in [('Wejscie','1.01, 1.03, 1.12   /   Wejście, pralnia i śluza'),('Gabinet','1.04   /   Gabinet i pokój gościnny'),('Lazienka','1.05, 1.08   /   Łazienka i WC'),('Sypialnia','1.06, 1.07   /   Garderoba i sypialnia'),('Technika','1.14   /   Strefa techniczna')]:
  if not (out/'04_Wizualizacje'/(f+'.png')).exists():continue
  p=r.page('D01   /   Parter   /   Blender Cycles',title,'Widok przestrzenny z obrysów projektu. Wysokie meble i ściany przycięte dla czytelności. Uproszczone wyposażenie bez osprzętu i instalacji.')
  pic(p,out/'04_Wizualizacje'/(f+'.png'),(38,113,1153,788))
 for m,(rev,k,title) in enumerate(shots,1):
  f=P(paths[rev])/'Wizualizacje'/(k+'.png');used.add(f)
  p=r.page('Kadr '+str(m).zfill(2)+'    /    '+rev,title,'Kadr źródłowy z rewizji '+rev+'. Geometria instalacji i osie po korektach według rzutów D01. Widok za oknem poglądowy.')
  pic(p,f,(38,113,1153,788))
 r.finish('04_Album_wnetrz')
def details():
 r=PDF()
 for n in ('E08_','E10-2_','E12-1_','E12-2_','E13-1_','E13-2_'):
  f=next(P('Projekt wykonawczy rev2/PDF').glob(n+'*.pdf'))
  if n=='E08_':
   r.prose('Źródła   /   Porównanie','Załączniki archiwalne','Wybrane arkusze poprzednich opracowań. Zachowano oryginalną treść oraz skale.',[
   ('Czytanie kompletu','Arkusze źródłowe pokazują układ tras głównych i rozwiązania wcześniejszych etapów. Nie wolno ich używać samodzielnie do tyczenia, prefabrykacji ani podłączania. Obowiązujące propozycje D01 znajdują się w dokumentach 00–03.'),
   ('Schematy rev2','E08, E10.2, E12.1–2, E13.1–2 podają założenia źródłowe. Późniejsze wydania zmieniają m.in. saunę na 6 kW, panel główny na HA1 przy schodach i przydziały sterowników. Sprawdzić bilans D01 i zgodność aparatury.'),
   ('E5   /   parter','W szafce 1.05 stare GN81 oznacza teraz GN89, przy WC GN82 przechodzi na GN90. W 1.08 dawne GN83 ma numer GN91. Nie dublować punktów P4. Zasilanie K2 z C002 w puszce GN86.'),
   ('PD07 i PD09','PD07B dotyczy pokoju 2.05, a siłownię pokazuje wyłącznie PD09 D. Przesunięcie słupa oraz lokalne płaszczyzny sufitów wymagają decyzji projektantów. Zakres zmian w rejestrze projektu.')])
   r.toc.append([1,'rev2   /   E08',len(r.d)+1])
   with fitz.open(f) as a:r.d.insert_pdf(a,from_page=0,to_page=0)
  else:r.add(f,'rev2    /    '+n[:-1])
 for n in ['05','06','10','11']:
  f=next(P('Projekt wnetrz/PDF').glob('E5-'+n+'*.pdf'));r.add(f,'Parter    /    E5-'+n)
 for n in ['W01','W02','W03','W04','B02','W07','D01','D02','E09']:
  rev='PD09' if n[0] in 'DE' else 'PD07'
  f=P(paths['PD07B' if n=='B02' else rev])/'PDF'/(rev+'-'+n+'.pdf')
  r.add(f,rev+'    /    '+n)
 r.finish('05_Zalaczniki_zrodlowe_do_porownania')
if __name__=='__main__':album();details()

