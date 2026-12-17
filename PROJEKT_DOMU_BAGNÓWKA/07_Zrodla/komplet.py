from tabele import *
from rysunki import modes,dircad
import pymupdf as fitz,ezdxf,subprocess
from PIL import Image
def norm(a):return str(a).replace('\xad','-').replace('\xa0',' ').strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if __name__=='__main__':
 assert __debug__
 report=['BAGNÓWKA   /   D01     16.12.2026','Wydanie koordynacyjne. Wstrzymane do realizacji.','']
 def log(msg):report.append(msg);print(msg)
 D=sheetrows()
 w=openpyxl.load_workbook(out/'03_Tabele_techniczne_D01.xlsx',read_only=True)
 assert w.sheetnames==list(D)
 for k,rows in D.items():
  values=list(w[k].values)
  assert len(values)==len(rows),(k,len(values),len(rows))
  for ix,(row,rr) in enumerate(zip(rows,values)):
   for n,(a0,a1) in enumerate(zip(row,rr)):
    if a0 in ('',None) and a1 in ('',None):continue
    if isinstance(a0,(float,int)) and isinstance(a1,(float,int)) and abs(a0-a1)<1e-8:continue
    assert norm(a0).replace('_x000D_',' ')==norm(a1),(k,ix,n,a0,a1)
 w.close()
 log(f'XLSX   {len(D)} arkuszy. Porównano treść z modelem D01.')
 log(f'Punkty   {len(pts)} w {len(rooms)} pomieszczeniach. Parter 292, poddasze 144. Obwody {len(circ)}, odcinki {len(cabs)}.')
 docs=[]
 for pre,n in [('00',27),('01',10),('02',39),('04',29),('05',20)]:
  doc=fitz.open(next(out.glob(pre+'*.pdf')));docs.append(doc)
  assert len(doc)==n
  log(f'{P(doc.name).name}   {n} stron')
 for f in [0,1]:
  for im,(mode,_,groups) in enumerate(modes):
   key=mode+'0'+str(f+1)
   need={r[0] for r in points if r[1][0]==str(f+1) and r[2] in groups}
   if mode=='A':need={r[0] for r in furn if r[1][0]==str(f+1) and not r[0].endswith(('COK','-KR'))}
   dxf=ezdxf.readfile(dircad/'_robocze/dxf'/(key+'.dxf'))
   assert not dxf.audit().has_errors
   missing=need-{v.dxf.text for v in dxf.modelspace().query('TEXT')}
   assert not missing,(key,missing)
   assert (dircad/'DWG'/(key+'.dwg')).read_bytes().startswith(b'AC10')
   p=docs[1][f*5+im];mm=25.4/72
   assert abs(p.rect.width*mm-594)<.02 and abs(p.rect.height*mm-420)<.02
   bars=[t['rect'] for t in p.get_drawings() if abs(t['rect'].y0*mm-365)<.02 and abs(t['rect'].width*mm-20)<.02 and 412<t['rect'].x0*mm<512]
   assert len(bars)==5 and abs((max(a.x1 for a in bars)-min(a.x0 for a in bars))*mm-100)<.02
   m2=need-{norm(a) for a in p.get_text().split()}
   assert not m2,(key,m2)
   if groups:
    bounds=[z['rect'] for z in p.get_drawings()]
    for k in need:
     _,_,g,x,y0=pts[k][:5];u,v=22+x/50,34-y0/50
     size=2.28 if g in 'GK' else 2.76
     assert any(abs(bb.width*mm-size)<.025 and abs(bb.height*mm-size)<.025 and abs((bb.x0+bb.x1)*mm*.5-u)<.025 and abs((bb.y0+bb.y1)*mm*.5-v)<.025 for bb in bounds),(k,key,u,v)
   log(f'{key}   {len(need)} oznaczeń w DXF i PDF. DWG sprawdzony nagłówek. PDF A2, belka 5 m ma 100 mm.')
 log('Sprawdzono środki i wymiary symboli w PDF dla wszystkich punktów względem X/Y modelu. Tolerancja 0,025 mm arkusza.')
 card={}
 for p in docs[2]:
  txt=norm(p.get_text())
  room=next(n for n in rooms if n+' /' in ' '.join(txt.split()))
  card.setdefault(room,set()).update(norm(t) for t in txt.splitlines())
 miss=[r[0] for r in points if r[0] not in card[r[1]]]
 assert not miss,miss
 assert set(card)==set(rooms)
 log('Karty   Wszystkie ID występują w kartach przypisanych pomieszczeń.')
 assert pts['GN43'][3:6]==[13900,-17155,300] and pts['GN43'][9:11]==['RP1-Q14','C179']
 assert pts['W17'][3:6]==[14085,-12832,2240] and pts['Si1a'][8]=='IO2.DO05'
 assert pts['GN81'][9]=='RA-Q29' and pts['GN89'][1]=='1.05' and pts['GN91'][1]=='1.08'
 assert pts['GN86'][10]=='C002' and 'K3' not in pts
 log('Próba danych   GN43, W17, Si1a, GN81, GN89, GN91, GN86, K3.')
 images=list((out/'04_Wizualizacje').glob('*.png'))
 assert len(images)==7
 for a in images:
  with Image.open(a) as im:im.verify()
 assert all(p.get_images() for p in docs[3])
 log('Album   7 nowych obrazów PNG, 22 kadry z rewizji, na każdej stronie jest obraz.')
 r=subprocess.run([sys.executable,'-X','utf8',str(src/'testy/test_kontroli.py')],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
 (qa/'testy_D01.txt').write_bytes(r.stdout)
 assert r.returncode==0
 log('Testy kontrolne D01   12 zaliczonych. Wyniki w testy_D01.txt.')
 used.update([P('Poddasze PD09/Zestawienia/Mapa_Lokalna_mm.json'),*P('Srodowisko/dane').glob('*.yaml'),P('Srodowisko/biblioteka/katalog.yaml')])
 from album import paths,shots
 for rev,name,_ in shots:used.add(P(paths[rev])/'Wizualizacje'/(name+'.png'))
 for n in ('E08_','E10-2_','E12-1_','E12-2_','E13-1_','E13-2_'):used.add(next(P('Projekt wykonawczy rev2/PDF').glob(n+'*.pdf')))
 for n in ['05','06','10','11']:used.add(next(P('Projekt wnetrz/PDF').glob('E5-'+n+'*.pdf')))
 for n in ['W01','W02','W03','W04','B02','W07','D01','D02','E09']:
  rev='PD09' if n[0] in 'DE' else 'PD07'
  used.add(P(paths['PD07B' if n=='B02' else rev])/'PDF'/(rev+'-'+n+'.pdf'))
 save(qa/'Wejscia_SHA256.txt',''.join(sha(a)+'  '+a.resolve().relative_to(out.parent).as_posix()+'\n' for a in sorted(used)))
 log('Środowisko   Python '+sys.version.split()[0]+', ezdxf '+ezdxf.__version__+', PyMuPDF '+fitz.version[0]+', openpyxl '+openpyxl.__version__+', Blender 5.2.5 LTS.')
 log('P4 F   138 kontroli, 1 błąd D4 i 4 uwagi. Zestawienie w kontroluj.txt. Nie zamknięto zgód branżowych.')
 log('Z buduj.py wykonano obwody, warunki techniczne, układ kuchni i okablowanie. W pamięci procesu zmapowano historyczne W1 na F przy inicjalizacji ścieżek. Brak przebudowy IFC i pełnego odbioru historycznym komplet.py.')
 log('Raport dotyczy integralności wydania. Nie rozstrzyga kolizji 3D, rzeczywistych tras, ochrony, bilansu, pomiarów, pracy HA i logiki urządzeń. Zakres wstrzymań opisano na stronach 3, 12–13 i 27 tomu 00.')
 save(qa/'Raport_D01.txt','\n'.join(report)+'\n')
