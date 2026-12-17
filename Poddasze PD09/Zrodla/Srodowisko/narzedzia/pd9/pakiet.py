from dane import *
import zipfile,shutil,hashlib,sys
from PIL import Image
import pymupdf as pdf
from wydanie import rows,album,plans,power,excel,links
from kontrola import check
from openpyxl import load_workbook
source=Path(__file__).resolve().parent
def regresja():
 # Przecinanie strefy za bieżnią i kolizja samego blatu muszą wykluczać układ.
 assert pol(*match['A']).intersection(rect(v['A']['T01'])).area>900000
 assert not any(pol(*match['D']).intersection(q).area for q in high('D','tenis').values())
 assert rear(v['D']['T01']).intersects(rect(freebar))
 assert not any(rear(v['D']['T01']).intersection(q).area for k,q in high('D','bieg').items() if k!='T01')
 assert low(rect(k(11950)))<2300
 assert low(rect(D))<1950 and H(11492,-15950)>1999 and H(11400,-15950)<1950
 assert math.isclose(rect(D).distance(box(11860,-17155,12860,-16155)),55)
 assert D==state('D','tenis')['T04'] and round(sum(l[3]for l in links if l[3] and l[0] in ('T04 • D','T08 • D','T12')),2)==2999.97<=5000
 assert min(float(z[5]) for z in rows('Drogi')[1:] if z[0]=='D' and z[1]=='tenis')>=73
 assert max(float(z[2]) for z in rows('Obrot')[1:])==0
 assert len(rows('Bryly'))==66 and all(float(z[-1])>=0 for z in rows('Bryly')[1:] if z[1]!='T17')
 assert all(abs(float(z[-1])-51.7)<1 for z in rows('Bryly')[1:]if z[1]=='T04')
 assert len(rows('Mapowanie'))==24 and not any('GN-T04'in z for z in rows('Mapowanie'))
 print('PD09 • próby układu, wysokości, dojść, okna, ceny i obwodów OK')
def komplet():
 regresja()
 for n in ('A01','A02','B01','B02','C01','C02','D01','D02','D03','D04','D05','E09'):
  for d,t in [('_robocze/dxf','dxf'),('DWG','dwg'),('PDF','pdf')]:
   f=O/d/('PD09-'+n+'.'+t);assert f.stat().st_size>10000,f
  with pdf.open(f)as p:assert abs(p[0].rect.width*25.4/72-594)<.5
 with open(O/'Kontrola/kontrola_rysunkow.csv',encoding='utf-8-sig')as f:
  q=list(csv.reader(f,delimiter=';'))[1:];assert len(q)==12 and all(z[3]=='0' for z in q)
 a=json.loads((O/'Kontrola/IFC.json').read_text('utf8'))
 assert a['EXPRESS']==0 and not a['bledy'] and not a['braki'] and all(a['IDS'].values()) and a['elementy']==916
 print('IFC',len(a['IDS']),'IDS')
 for n in ('IFC/Bagnowka_PD09.ifc','IFC/Bagnowka_Bonsai_PD09.blend','Wizualizacje/Poddasze_PD09.blend'):assert (O/n).stat().st_size>1e6
 for f in (O/'Automatyka').iterdir():
  assert f.read_bytes()==(Path('Poddasze PD07/Automatyka')/f.name).read_bytes()
  if f.name.startswith('ha_'):assert isinstance(yaml.safe_load(f.read_text('utf-8-sig')),list)
 assert len(list((O/'Wizualizacje').glob('09*.png')))==13
 for f in (O/'Wizualizacje').glob('09*.png'):
  assert f.stat().st_mtime>(O/'_robocze/siatki.json').stat().st_mtime
  with Image.open(f)as im:assert im.size==(1200,840);im.verify()
 for i,nn in enumerate([15,24,9],1):
  with pdf.open(next(O.glob('0%d*.pdf'%i)))as a:
   assert len(a)==nn,(i,len(a))
   for pg in a:
    t=pg.get_text();assert 'Gym Monster' not in t and 'GN-T04' not in t and 'Speediance' not in t
    for z in pg.get_text('words'):
     assert z[0]>=-1 and z[2]<=pg.rect.width+1 and z[3]<=pg.rect.height+1,(i,pg.number,z)
 w=load_workbook(O/'04_Zestawienia_PD09.xlsx');assert all(q.auto_filter.ref for q in w)
 print('PD09 • komplet lokalny 2.06, 12 arkuszy, 13 ujęć, 48 stron,',len(w.sheetnames),'arkuszy danych. Bez dopuszczenia wykonawczego.')
def wydaj():
 check()
 album();plans();power();excel()
 komplet()
 for f in [*source.glob('*.py'),*(source.parent/'bagnowka').glob('*.py'),source.parent/'buduj.py',Path('Srodowisko/testy/test_kontroli.py'),Path('Srodowisko/biblioteka/katalog.yaml'),*[Path('Srodowisko/dane')/(k+'.yaml')for k in ['poddasze_PD08','poddasze_PD09','budynek','projekt','architektura','materialy','instalacje','wyposazenie','zabudowy','sprzet_automatyki','wymagania']]]:
  dst=O/'Zrodla'/f.resolve().relative_to(Path.cwd());dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,dst)
 (O/'Czytaj.txt').write_text("""BAGNÓWKA • PD09 • 2.06 • aktualizacja po limicie 5000 zł
Zakres wydania obejmuje siłownię. Inne pomieszczenia stanowią podkład. Wydanie koncepcyjne do sprawdzenia na budowie.
01 zawiera decyzję i ceny. 02 zawiera rzuty A2 1:25 i przekroje A4 1:25, druk w rzeczywistej wielkości. 03 zawiera E09, instalacje i obciążenia. 04 zawiera arkusz kalkulacyjny z filtrowaniem.
Wariant D, wyciąg mechaniczny. P-144 zastępuje kosztowną próbę P-140 i wycofuje dodatkowy obwód z P-142. GRIP 1700 mm w wycenie zastępuje kontrolny gryf 2000 mm z modelu. Pełny stół ogranicza grę do pozycji przy blacie. Rezerwa montażowa nad głowicą, mocowanie T04, sposób otwarcia O9 i masa zestawu do sprawdzenia przed zamówieniem.
Model BIM przedstawia trening, tryby dodatkowe zawiera Blender. Do renderów wykorzystano modele gabarytowe. Tryby 09_Sila, 09_Bieg, 09_Gryf, 09_Gra, 09_Tenis przełącza render_pd.py. Automatyka zachowuje pliki wcześniejszego opracowania, bez sekretów i bez wdrożenia. Nie używać do wgrywania.
Zrodla to wyciąg z repozytorium. Do ponownego zbudowania w środowisku domu potrzeba także PD07/Wariant B, biblioteki i narzędzi nadrzędnych. Kolejność w narzedzia/pd9 to wys.py, pola.py, dane.py, proby.py, rewizja.py, buduj.py, kontrola.py, arkusze.py, CADCraft, pdf_obraz.py, kontrola_rysunkow.py oraz render_pd.py w Blenderze. Złożenie dokumentów i kontrola przez Srodowisko/narzedzia/buduj.py --pd09. Sprawdzenie przez test_kontroli.py --pd09 i komplet.py --pd09. Te kontrole dotyczą wydania lokalnego. Nie obejmują wdrożenia, pomiarów i akceptacji branżowej.
""",'utf8')
 files=[p for p in O.rglob('*') if p.is_file() and p.suffix not in ['.zip','.blend1'] and p.name!='SHA256.txt' and ('_robocze' not in p.parts or p.suffix=='.dxf' or p.name=='siatki.json')]
 (O/'SHA256.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.relative_to(O).as_posix()+'\n' for f in files),'utf8')
 dst=O/'Bagnowka_PD09_206.zip'
 with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED,compresslevel=3)as z:
  for f in files+[O/'SHA256.txt']:z.write(f,f.relative_to(O))
 with zipfile.ZipFile(dst)as z:assert not z.testzip();print(len(z.namelist()),'plików')

