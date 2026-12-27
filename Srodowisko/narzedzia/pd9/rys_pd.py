import os
if os.environ.get('BAG_PD10')=='1':
 from punkty_pd10 import *
else:
 from inst_pd import *
from bagnowka.cad import Rys
import sys
A='A-SCIANA-PRZEKROJ';W='W-MEBLE';N='A-NAD';F='W-FRONTY';Z='W-ZABUDOWA';K='K-STREFA'
def sheet(n,title,sub,sc='1:50',fmt='A2'):
 return Rys(fmt,'PD09-'+n,title,sub,'Wnętrza / koordynacja',sc,m,'PD09 — do uzgodnień, nie do realizacji')
def save(r):print(r.zapisz().name,flush=True)
def contour(h):
 # Zasięg przekroczenia progu w każdym z pięciu pól
 g=[]
 for k,(p,_) in B.polacie.items():
  if k in ['DE','DW']:
   d=(3130-h)/.57735;mask=box(13450-d,-20000,13450+d,0)
  else:
   d=(3430-h)/.57735;mask=box(0,-8485-d,20000,-8485+d)
  g.append(p.intersection(mask))
 p0=unary_union(g).buffer(.01).buffer(-.01)
 for i,a in flat.items():
  if h>Y['sufity_lokalne'][i][4]:p0=p0.difference(a)
 return p0
allroom=unary_union(list(rooms.values()))
levels=[800,1000,1200,1400,1600,1800,2000,2100,2200,2400,2500]
import technika_t2
def structure(r,sc,i=0):
 region=rooms[i].buffer(320,join_style=2) if i else box(2000,-18100,18400,-3400)
 for k,s in B.sciany.items():
  if s['kond']!=1:continue
  for rect in s['rdzen']:
   p=box(*rect).intersection(region)
   if p.area:r.wypelnij(p,(67,76,76) if s['klasa'] in ('nosna','zewn') else (130,135,133));r.wielokat(p,A)
 for k,o in B.otwory.items():
  if i and i!=1 and o['pom']!=room(i):continue
  if o['kond']!=1 or not region.intersects(box(*o['rect'])):continue
  x,y,u,v=o['rect']
  if 'skrzydlo' in o:
   x,y=o['skrzydlo']['zawias'];a={'N':90,'S':-90,'E':0}[o['skrzydlo']['kier']];b=-90 if a==0 else 180 if k=='D-2.06' else 0
   arc=[(x+810*math.cos(t),y+810*math.sin(t)) for t in np.linspace(math.radians(a),math.radians(b),23)]
   r.lam(arc,'A-OTWIERANIE');r.linia((x,y),arc[0],'A-STOLARKA')
  else:
   r.wielokat(box(x,y,u,v),'A-STOLARKA');r.linia(((x+u)/2,y),((x+u)/2,v),'A-STOLARKA') if v-y>u-x else r.linia((x,(y+v)/2),(u,(y+v)/2),'A-STOLARKA')
 for k,o in B.d['okna_dachowe'].items():
  p=box(*o['rect'])
  if region.intersects(p):r.wielokat(p,N);r.wielokat(p.buffer(-65,join_style=2),N)
 if i==7 and pd10:                                             # P-252: ściana-szafa rekuperacji
  for q in technika_t2.panele():
   g=technika_t2.rzut(technika_t2.gabaryt(q));r.wypelnij(g,(196,201,199));r.wielokat(g,'W-MEBLE')
 for x,y in B.da['slupki']['Sd-2']:
  if region.contains(Point(x,y)):r.wypelnij(box(x-60,y-60,x+60,y+60),(66,47,38))
 for a in B.da['komin']['rdzen']:
  if region.intersects(box(*a)):r.wypelnij(box(*a),(86,72,61))
 if i in (0,1):
  r.wielokat(hole,'A-SCHODY')
  for j in range(16):r.linia((5722+260*j,-9578),(5722+260*j,-8578),'A-SCHODY')
  r.lam([(9550,-9100),(6010,-9100),(6220,-9000)],'A-SCHODY')
 if i in (0,1,6,7):
  for k,o in eq.items():
   if k=='NG' and os.environ.get('BAG_PD10')=='1':continue      # nad sufitem holu, IS-13
   if o['kond']==1 and (i==0 or o['pom']==room(i)):
    x,y,z,u,v,h=o['box'];p=box(x,y,u,v);r.wielokat(p,Z);r.tekst(k, p.centroid.coords[0],1.9,sc,gr=True,tlo=True)
def furnish(r,sc,i,style):
 for k,a in sorted(M.items(),key=lambda z:z[1][1] not in ('mata','dywan')):
  if i and i!=a[0]:continue
  p=pole(a);x,y,u,v=p.bounds
  if style in ('X','L','G','K','T','S','H','P'):
   if style not in ('H','P') and a[1]!='dywan':r.wielokat(p,N)
   continue
  rug=a[1] in ('dywan','mata')
  r.wypelnij(p,(241,236,227) if rug else (220,230,224) if typ(k) else (235,220,201))
  r.wielokat(p,N if rug else Z if typ(k) else W)
  if i or style=='A':
   vis=set()
   for c in parts[k]:
    lo,hi=c.bbox()
    if hi[2]<30 or min((hi-lo)[:2])<12:continue
    q=MultiPolygon([]) if False else shapely.MultiPoint(c.V[:,:2]).convex_hull.simplify(7)
    if q.area<11500 or q.bounds in vis:continue
    vis.add(q.bounds);r.wielokat(q,'A-SCIANA-KRESK')
  if typ(k) and a[1] not in ('siedzisko','oslona','umywalka') and style in ('D','U'):
   f=a[7];n=nmod(k);dep=round((u-x)/n-3) if a[1]=='szafa' else Y['wysuw'][k]+13 if k in Y['wysuw'] else (a[5] if f in 'NS' else a[4])-85
   for q0,q1 in SKRZ.get(k,[]):r.wielokat(box(x+q0,y-(q1-q0-3),x+q1,y) if f=='S' else box(x+q0,v,x+q1,v+q1-q0-3),F)
   for j in range(0 if k in SKRZ else n):
    l=(u-x)/n;z=(v-y)/n
    q={'N':(x+l*j,v,x+l*(j+1),v+dep),'S':(x+l*j,y-dep,x+l*(j+1),y),'W':(x-dep,y+z*j,x,y+z*(j+1)),'E':(u,y+z*j,u+dep,y+z*(j+1))}[f]
    r.wielokat(box(*q),F)
  if k=='H03' and style in ('U','D') and os.environ.get('BAG_PD10')!='1':
   x1,y1,_,x2,y2,_=Y['hol']['rezerwa']
   r.wielokat(box(x1,y1,x2,y2),K)
   for key in ('OKAP','WYRZ'):
    duct=B.d['instalacje']['kanaly'][key]
    r.wielokat(Point(*duct['pkt'][-1][:2]).buffer(duct['d']/2),Z)
  if k=='T01' and style in ('D','U'):
   for name,g in Y['gra'].items():
    r.wielokat(box(*g),K)
    r.tekst({'tyl_biezni':'STOP • 1730 × 2000','gryf_z_obsluga':'GRYF','linki':'LINKI'}[name],((g[0]+g[2])/2,(g[1]+g[3])/2),1.85,sc,gr=True,tlo=True)
  if k=='U3' and style in ('D','U'):
   for dy,dy2 in [(0,1200),(1200,1670)]:r.wielokat(box(u,y+dy,u+412,y+dy2),F)
  if k=='A06' and style in ('U','D'):r.wielokat(Point(*Y['zsyp']['os']).buffer(150),Z)
  if not rug:r.tekst(k,((11180,-13895) if k=='T12' else (11940,-14650) if k=='T08' else p.centroid.coords[0]),1.9 if sc==50 else 2.2,sc,gr=True,tlo=True)
