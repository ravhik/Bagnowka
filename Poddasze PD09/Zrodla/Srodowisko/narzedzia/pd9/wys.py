from pathlib import Path
import math,os,json,csv,yaml
os.environ['BAG_PILOT']='Poddasze PD09'
from bagnowka.model import Model
from bagnowka.budynek import Budynek,wiel,T30
from bagnowka import sciezki as S
import shapely as sh
from shapely.geometry import box,Point,Polygon
from shapely.ops import unary_union
S.katalogi();O=S.PILOT
B=Budynek(Model(wariant='F'))
base=yaml.safe_load((S.DANE/'poddasze_PD08.yaml').read_text('utf8'))
ob=base['meble']['T17'];x,y,w,d=ob[2:6]
g=B.pomieszczenia['2.06'].difference(box(x,y,x+w+1,y+d+1)).buffer(0)
suf=base['sufity_lokalne'][6];flat=g.intersection(box(*suf[:4]))
window=box(*B.d['okna_dachowe']['O10d']['rect'])
pane=window.buffer(-60,join_style=2)
def area(h,gain=False):
 def mask(dh):
  if h>3130+dh:return Polygon()
  a=(3130+dh-h)/T30
  main=box(0,-8485-(3430+dh-h)/T30,22000,0)
  return main.union(box(13450-a,-20000,13450+a,0))
 r=g.intersection(mask(0))
 if gain:r=r.union(g.intersection(window).intersection(mask(410))).union(g.intersection(pane).intersection(mask(505)))
 if h>2650:r=r.difference(flat)
 return r
def H(x,y,glif=False):
 z=B.z_dach(x,y)-B.da['grubosc_pion']-3230
 if glif and window.contains(Point(x,y)):z+=505 if pane.contains(Point(x,y)) else 410
 return min(2650,z) if flat.covers(Point(x,y)) else z
def low(p,glif=False):
 return min(H(x,y,glif) for q in wiel(p) for x,y in q.segmentize(15).exterior.coords)
def table(n,h,rows):
 with open(O/'Zestawienia'/(n+'.csv'),'w',encoding='utf-8-sig',newline='')as f:
  a=csv.writer(f,delimiter=';');a.writerow(h.split('|'));a.writerows(rows)
levels=[0,1200,1600,1800,2000,2200,2300,2400,5000]
colors=['#B8806F','#D9A780','#E6C492','#EAD9AB','#DFE4BD','#BFDCC4','#91CBC3','#5EAAA9']
bands=[(area(a,True).difference(area(b,True)),area(a).difference(area(b))) for a,b in zip(levels,levels[1:])]
zones=[[('< 120' if not i else '≥ 240' if i==7 else '%d – %d'%(levels[i]//10,levels[i+1]//10)),round(p.area/1e6,3),round(r.area/1e6,3)] for i,(p,r)in enumerate(bands)]
if __name__=='__main__':
 assert abs(sum(p.area for p,r in bands)-g.area)<.1
 print(g.wkt[:630],g.area/1e6,zones,flat.area/1e6)
 table('H01','Zakres cm|Model z O10d m²|Bez zysku glifu m²',zones)
 dic={'type':'FeatureCollection','features':[dict(type='Feature',geometry=sh.geometry.mapping(v),properties={'warstwa':title,'układ':'lokalny mm'})for title,v in [*[(zones[i][0],p)for i,(p,r)in enumerate(bands)],('O10d',window),('światło O10d',pane),('sufit 2650',flat)]]}
 (O/'Zestawienia/Mapa_Lokalna_mm.json').write_text(json.dumps(dic,ensure_ascii=False),'utf8')
 import pymupdf as pdf
 doc=pdf.open();p=doc.new_page(width=1020,height=740);p.insert_font(fontname='text',fontfile='C:/Windows/Fonts/segoeui.ttf')
 def t(x,y,v,s=13):p.insert_text((x,y),v,fontname='text',fontsize=s,color=(.1,.2,.2))
 def X(x,y):return (50+.08*(x-9424.5),128-.08*(y+10946.5))
 t(50,47,'BAGNÓWKA     /     PD09     /     2.06       •       H01     /     STUDIUM PRZED USTAWIENIEM SPRZĘTU',12)
 t(50,88,'Wysokość pod skosami',27)
 for i,(a,b) in enumerate(bands):
  c=[j/255 for j in bytes.fromhex(colors[i][1:])]
  for poly in wiel(a):
   q=p.new_shape()
   for ring in [poly.exterior,*poly.interiors]:q.draw_polyline([X(*pt) for pt in ring.coords])
   q.finish(color=None,fill=c,even_odd=True);q.commit()
  p.draw_rect((685,180+30*i,703,198+30*i),fill=c,color=None)
  for xx,v in zip([718,814,902],zones[i]):t(xx,194+30*i,str(v))
 for pol in [g,flat,window,pane]:
  for a in wiel(pol):p.draw_polyline([X(*pt)for pt in a.exterior.coords],color=(.1,.25,.25),width=.9,dashes='[4 2] 0' if pol is flat else '[] 0',closePath=True)
 t(685,134,'Powierzchnia netto  %.2f m²'%(g.area/1e6),17)
 t(685,163,'H w cm               O10d m²      baza m²',12)
 for i,line in enumerate(['Kreska przerywana • sufit 265 cm','Podwójny obrys • wyłaz O10d','Baza • bez podwyższenia w glifie','Zysk do spodu modelu szyby 505 mm.','Rama daje 410 mm ponad bazę.','Pionowy glif jest założeniem modelu.','Zmierzyć ościeże przed montażem.','Strefy ruchu liczone bez tego zysku.']):t(685,464+22*i,line)
 t(565,148,'N ↑',18);t(126,650,'O9  /  południe');t(78,116,'Wejście od północy');t(305,420,'265');t(548,423,'O10d',11)
 p.draw_line(X(10105,-17170),X(12860,-17170),color=(.05,.25,.55),width=3)
 p.draw_line((50,693),(210,693),width=3);t(50,715,'0                  1                  2 m');t(445,709,'Model A04/A06 • 30° • rzędne od gotowej posadzki • do uzgodnień',12)
 doc.save(O/'H01_Wysokosci_PD09.pdf');p.get_pixmap().save(O/'_robocze/H01.png')

