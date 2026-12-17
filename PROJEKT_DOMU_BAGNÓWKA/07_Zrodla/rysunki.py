from model import *
import ezdxf, textwrap
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf import colors
from itertools import product
import pymupdf as fitz
ft=fitz.Font(fontfile='C:/Windows/Fonts/arial.ttf')
dircad=out/'05_CAD'
for n in ['PDF','DWG','_robocze/dxf']:(dircad/n).mkdir(exist_ok=True,parents=True)
ink='183246';slate='567080';pale='ACBCC2';teal='00796A';amber='AB481B';vio='714085'
modes=[('A','Meble i obudowy',''),('L','Światło i klawisze','LK'),('G','Gniazda i zasilanie','G'),('T','LAN, audio i SATEL','T'),('H','HVAC i automatyka','H')]
inks={'L':amber,'G':'9C341F','T':vio,'H':'175794','K':teal,'A':ink,'V':'236392'}
def draw(f,mode,title,groups):
 id=mode+str(f+1).zfill(2)
 doc=ezdxf.new('R2013',setup=True,units=4)
 doc.styles.new('BAG',dxfattribs={'font':'arial.ttf'})
 doc.styles.new('BOLD',dxfattribs={'font':'arialbd.ttf'})
 ms=doc.modelspace()
 doc.layouts.rename('Layout1',id);ps=doc.layouts.get(id)
 ps.page_setup(size=(594,420),margins=(0,0,0,0),units='mm')
 doc.layers.new('VPORT',dxfattribs={'plot':0})
 ps.add_viewport(center=(201,210),size=(394,384),view_center_point=(8950,-8800),view_height=19200,dxfattribs={'layer':'VPORT'})
 def attr(layer,c,lw=18):
  if layer not in doc.layers:doc.layers.new(layer)
  return dict(layer=layer,true_color=int(c,16),lineweight=lw)
 def line(a,b,c=ink,l='OPIS',lw=18,s=ms):s.add_line(a,b,dxfattribs=attr(l,c,lw))
 def rect(box,c=slate,l='A-MUR',fill=False,s=ms):
  x,y,X,Y=box
  if fill:s.add_solid([(x,y),(X,y),(x,Y),(X,Y)],dxfattribs=attr(l,c))
  else:s.add_lwpolyline([(x,y),(X,y),(X,Y),(x,Y)],close=True,dxfattribs=attr(l,c))
 def tx(x,y,st,h=2.6,c=ink,bold=False,s=ps,l='ARKUSZ'):
  s.add_text(str(st),dxfattribs=dict(**attr(l,c),height=h,style='BOLD' if bold else 'BAG')).set_placement((x,y),align=TA.MIDDLE_LEFT)
 def ln(x,y,X,Y,c=pale):line((x,y),(X,Y),c,'ARKUSZ',18,ps)
 for n in range(0,18001,2000):
  tx(22+n/50-3,395,n,2.1,slate);ln(22+n/50,390,22+n/50,393)
  tx(5,386-n/50,-n,2,slate);ln(16,386-n/50,19,386-n/50)
 for R in wall[f]:rect(R,ink if not groups else slate,'A-MUR',True)
 for k,R in opening[f]:
  if k.startswith('O'):rect(R,'75A6B0','A-OKNA')
  elif k.startswith('D'):rect(R,'D6DDE0','A-DRZWI')
 for a in range(16):rect([5722+260*a,-9578,5982+a*260,-8578],pale,'A-SCHODY')
 obj=[]
 for k,n,t,x,y,X,Y,h,d,src1 in furn:
  if n[0]!=str(f+1):continue
  if t=='gk' or k in ['S1-OB','S1-OG','A06','H07','H09','A14']:
   rect([x,y,X,Y],'F2C5A3','A-GK',True)
  elif not groups:rect([x,y,X,Y],'F2EEE6' if t!='technika' else 'D0E6DF','A-MEBLE',True)
  rect([x,y,X,Y],pale if groups else '8A8376','A-MEBLE')
  if not groups and not k.endswith(('COK','-KR')):obj.append((k,(x+X)/2,(y+Y)/2,'A'))
 if f:
  rect(pd['sufity_lokalne']['7'][:4],amber,'A-GK')
  ext=load('Poddasze PD09/Zestawienia/Mapa_Lokalna_mm.json')
  poly=next(q['geometry']['coordinates'][0] for q in ext['features'] if q['properties']['warstwa']=='sufit 2650')
  ms.add_lwpolyline(poly,close=True,dxfattribs=attr('A-GK',amber,25))
  x,y=pd['slup']
  rect([x-90,y-90,x+90,y+90],amber,'A-WK',True)
 if mode in 'HL':
  for k,v in vents.items():
   if v['pom'][0]!=str(f+1):continue
   x,y=v['xy'];obj.append((k,x,y,'V'))
 if mode=='L':
  if f:
   for n,x,X,y,*_ in pd['szyny'].values():line((x,y),(X,y),amber,'E-SZYNA',50)
   for x,y,Y,_ in pd['szyny_sala'].values():line((x,y),(x,Y),amber,'E-SZYNA',50)
  else:
   for v in i['led']:
    for a,z in v['linie']:line(a,z,amber,'E-LED',40)
   for a in ['G3a','G3b','SM4','SM7']:
    if len(geo[a])==2:line(*geo[a],amber,'E-LED',40)
 if not groups:
  for n,v in rooms.items():
   if n[0]==str(f+1):obj.append((n,*v['punkt'],'R'))
 else:
  for k,n,g,x,y,*_ in points:
   if n[0]==str(f+1) and g in groups:obj.append((k,x,y,g))
 def overlap(a,b):return a[0]<b[2] and a[1]<b[3] and a[2]>b[0] and a[3]>b[1]
 occupied=[(x-95,y-95,x+95,y+95) for k,x,y,g in obj]
 placed=[]
 for k,x,y,g in sorted(obj,key=lambda r: (r[3]!='R',-len(r[0]))):
  c=inks.get(g,teal);layer='A-ID' if g in 'AR' else 'E-'+g
  h=151 if g=='R' else (103 if g=='A' else 114)
  wid=ft.text_length(k,fontsize=h*1.48)+70
  if g not in 'AR':
   if g in 'GK':rect([x-57,y-57,x+57,y+57],c,layer)
   else:ms.add_circle((x,y),69,dxfattribs=attr(layer,c,30))
   if g in 'LVK':
    line((x-48,y-48),(x+48,y+48),c,layer);line((x-48,y+48),(x+48,y-48),c,layer)
   if g=='G':line((x-54,y),(x+54,y),c,layer,30)
   if g in 'HT':ms.add_circle((x,y),25,dxfattribs=attr(layer,c,30))
  candidates=[]
  if g in 'AR':candidates.append((x-wid/2,y))
  for step in range(12):
   for j1 in [0,1,-1,2,-2,3,-3,4,-4,5,-5]:
    if abs(j1)>step+1:continue
    for lr in (1,-1):
     xx=x+lr*(135+max(0,step-abs(j1))*170)-(wid if lr<0 else 0)
     candidates.append((xx,y+j1*207))
    if j1:candidates.append((x-wid/2,y+j1*239))
  for xx,yy in candidates:
   box=(xx-8,yy-h*.92,xx+wid+8,yy+h*.92)
   if xx<-280 or xx+wid>18500 or yy<-18100 or yy>450:continue
   if any(overlap(box,bx) for bx in occupied if not (g in 'AR' and bx[0]==x-95 and bx[1]==y-95)):continue
   break
  else:raise ValueError((k,x,y))
  occupied.append(box);placed.append(box)
  if not (xx<=x<=xx+wid and abs(y-yy)<115):line((x,y),(min(max(x,xx),xx+wid),yy),c,layer,13)
  rect(box,'FFFFFF',layer,True)
  tx(xx+35,yy,k,h,c,True,ms,layer)
 assert not any(overlap(q,r) for l,q in enumerate(placed) for r in placed[l+1:])
 ln(402,12,402,408);tx(413,400,'BAGNÓWKA     /     D01     +     16.12.2026',3,teal,True)
 tx(413,381,title,6.1,ink,True);tx(413,367,('PARTER' if f==0 else 'PODDASZE')+'     /     '+id+'     /     1:50     /     A2',3.3,slate,True)
 ln(413,355,580,355)
 tx(413,345,{'A':'ID mebla lub obudowy   /   nr pomieszczenia','L':'Okrąg + krzyż   /   oprawa lub anemostat','G':'Kwadrat z kreską   /   odbiór lub zasilanie','T':'Okrąg z punktem   /   media lub czujka','H':'Okrąg z punktem   /   instalacje sanitarne'}[mode],2.65,inks[mode],True)
 tx(413,335,{'A':'Pomarańcz   /   obudowy i lokalne pola GK','L':'Zieleń   /   sterowanie     •     niebieski   /   wentylacja','G':'Zestaw gniazd może mieć wspólne ID.','T':'Adresy i funkcje podano w kartach pomieszczeń.','H':'N   /   nawiew     •     W   /   wywiew     •     TS   /   termostat'}[mode],2.45,slate)
 ln(413,325,580,325)
 for z,(n,v) in enumerate([(a,x) for a,x in rooms.items() if a[0]==str(f+1)]):
  yy=315-z*8.6
  tx(413,yy,n,2.55,teal,True);tx(433,yy,v['nazwa'],2.55)
  tx(562,yy,str(sum(t[1]==n and (not groups or t[2] in groups) for t in (points if groups else furn)))+' ID',2.45,slate)
 tx(413,176,'KOORDYNACJA     /     DO SPRAWDZENIA',2.85,amber,True)
 notes=[('P4 F. Zachować ścianę za lodówką. Pion S1 przy D4 wymaga decyzji IS. Dostęp z torbami ma 699 mm wobec celu 750 mm.' if not f else 'PD07B + PD09. Podpora przy M06 wymaga decyzji WK. T17 osłania pion. Nie przenosić obciążeń W17 na poszycie GK.'),
 {'A':'Obrysy gabarytowe. Otwory wg modelu surowego. Pełne wymiary mebli w arkuszu Wnętrza. Numerację czytać w obrębie branży.', 'G':'Punkty szafowe oznaczono w osi szafy. Przed montażem sprawdzić dostęp po wykonaniu wszystkich frontów. Strefy mokre wymagają odrębnej weryfikacji.', 'L':'Linie wskazują profile lub szyny. Przed betonowaniem uzgodnić oprawy, puszki, osie kanałów, belki i strefy czujek.','T':'Trasy logiczne w tabeli Torów. Położenie kamer i czujek potwierdzić z kartą urządzenia. Zachować rozdział tras od sieci 230 V.', 'H':'Obowiązuje lokalna regulacja CO. Osie anemostatów wg PW IS z korektami P4 i PD07. Uzgodnić trasy i rewizje przed zabudową.'}[mode],
 'Osie 1/A w mm. X na wschód, Y na północ. Wysokości od gotowej posadzki. Liczby w tabeli obejmują identyfikatory danej branży.']
 yy=164
 for t in notes:
  for s1 in textwrap.wrap(t,73):tx(413,yy,s1,2.45);yy-=6
  yy-=4
 ln(413,73,580,73)
 tx(413,63,'DRUK 100%     /     ODCINEK 5 m = 100 mm',2.65,slate,True)
 for a in range(5):rect([413+20*a,52,433+20*a,55],ink if a%2==0 else pale,'ARKUSZ',True,ps)
 tx(413,46,'0',2.2);tx(510,46,'5 m',2.2)
 tx(561,60,'N',3,teal,True);ln(563,44,563,56,teal);ln(560,51,563,56,teal);ln(566,51,563,56,teal)
 tx(413,32,'Projektant  _____________________      Sprawdzający  _____________________',2.25)
 tx(413,18,'DO UZGODNIEŃ BRANŻOWYCH    /    WSTRZYMANE DO REALIZACJI',2.45,amber,True)
 doc.set_modelspace_vport(20500,(8900,-8800))
 doc.saveas(dircad/'_robocze/dxf'/(id+'.dxf'))
 print(id,len(obj))
if __name__=='__main__':
 for f in [0,1]:
  for mode,title,groups in modes:draw(f,mode,title,groups)

