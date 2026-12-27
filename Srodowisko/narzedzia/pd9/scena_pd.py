import os
if os.environ.get('BAG_PD10')=='1':
 from punkty_pd10 import *
else:
 from inst_pd import *
mesh=[]
def put(k,cc,off=0,mt=None):
 for a in cc:
  if a is None:continue
  mat=mt or {'WOODEC':'dab','SZKLO':'szyba','F1':'len','CHROM_CZ':'metal','GRAFIT':'grafit','DREWNO':'dab','GK':'tynk','BIEL':'biel'}.get(a.mat,a.mat)
  mesh.append([k,mat,a.nazwa,((a.V-[0,0,off])/1000).round(6).tolist(),a.F.tolist()])
import ifcopenshell as I,ifcopenshell.geom as geom
f=I.open(str(O/('IFC/Bagnowka_'+Y['rewizja']+'.ifc')));settings=geom.settings();settings.set('use-world-coords',True)
for e in f.by_type('IfcElement'):
 k=e.Tag or ''
 if not (k in B.sciany and B.sciany[k]['kond']==1 or k.startswith('T-1') or (k.startswith('Nw/') and ('-2.' in k or '(O9)' in k))):continue
 g=geom.create_shape(settings,e);a=g.geometry
 if k=='SP11a' and os.environ.get('BAG_PD10')=='1':put('Mur.'+k,L3.sciana_sp11a());continue
 put('Mur.'+k,[Czesc(np.array(a.verts).reshape(-1,3)*1000,np.array(a.faces).reshape(-1,3),'tynk')],3230)
print('Ściany',sum(1 for a in mesh if a[0].startswith('Mur.')))
for k,a in B.otwory.items():
 if a['kond']==1:put('Stol.'+k,B.ramy(k),3230)
for k in B.d['okna_dachowe']:put('Skos.'+k,B.okno_dachowe(k),3230)
for k in B.polacie:put('Skos.'+k,[B.podsufitka(k)],3230)
for k,a in {**B.sufity(),**localpanels}.items():put('Skos.'+k,[a],3230)
for k,a in B.krokwie():put('Drewno.'+k,[a],3230,'dab')
put('Mur.komin',B.komin(),3230,'tynk')
for k,p in rooms.items():
 mat='kamien' if k in (3,7) else ('parkiet' if os.environ.get('BAG_PD10')=='1' else 'guma') if k==6 else 'parkiet'
 for g in wiel(p):put('Posadzka.'+str(k),[wyciag(g,-35,0,mat)])
 for a,b in zip(p.exterior.coords,list(p.exterior.coords)[1:]):
  if math.dist(a,b)>250:
   lin=LineString([a,b]).buffer(11,cap_style=2).difference(unary_union([box(*v['rect']).buffer(45) for v in B.otwory.values() if v['kond']==1]+[hole.buffer(35)]))
   if k==3 and os.environ.get('BAG_PD10')=='1':lin=lin.difference(unary_union([box(7800,-4660,12180,-4590),box(11600,-8320,12180,-6460),box(11140,-8320,12180,-8280)]))
  for w in wiel(lin):put('Listwy.'+str(k),[wyciag(w,0,80,'len')])
for j in range(16):
 x=5722+j*260;z=-190*(j+1)
 put('Schody',[pudlo(x,x+260,-9578,-8578,z-40,z,'dab'),pudlo(x,x+16,-9578,-8578,z,z+190,'len')])
for k,a in parts.items():put(k,a)
if os.environ.get('BAG_PD10')=='1':put('OTW.A06',L3.klapa_otwarta(M['A06']))
for name,changes in Y['tryby'].items():
 for k,ad in changes.items():
  prev=M[k];M[k]=ad;put(name+'.'+k,make(k));M[k]=prev
for k,a in sym.items():
 if k in ('ŁP2.03.04','ŁP2.03.06') and os.environ.get('BAG_PD10')=='1':continue   # lampa i LED są w bryle szafki A09
 put('OS.'+k,a)
for k,a in V.items():
 x,y=a['xy'];z=H(x,y,int(a['pom'][3]));put(k,term[k])
for k,a in eq.items():
 if a['pom']!='2.07' and k!='RP1':continue
 if os.environ.get('BAG_PD10')=='1':put('EQ.'+k,BRYLY[k]);continue
 x,y,z,u,v,w=a['box'];put(k,[pudlo(x,u,y,v,z,w,'len',r=6)],3230)
 if k=='RP1':put('PD-RP-F',rp,3230)
for k,p in B.d['instalacje']['kanaly'].items():
 if p['kond']==1 and os.environ.get('BAG_PD10')!='1':put(k,[rura(p['pkt'],p['d']/2,'ocynk')],3230)
if os.environ.get('BAG_PD10')=='1':
 for k,cc in BRYLY.items():
  if k.startswith('K-'):put('EQ.'+k,cc)
 for k,cc in technika_t2.bryly_serwis().items():put('SERW.'+k,cc)
if os.environ.get('BAG_PD10')=='1':put('Posadzka.prog207',[pudlo(4160,5080,-10947,-10797,-35,0,'kamien')])
put('Mur.2.07',[pudlo(2785,9275,-13034,-13011,0,823,'tynk')])
if os.environ.get('BAG_PD10')=='1':
 # 2.06: ciągłe gładkie lico ściany północnej od narożnika T17 (x=13020) po skos wschodni (likwiduje Z-fighting SP06/SP07 i uskok T17)
 _xs=np.linspace(13020,16791,60)
 put('Mur.2.06N',[wyciag(Polygon([(13020,0),(16791,0),*[(xx,H(xx,-12844,6)-1) for xx in _xs[::-1]]]),-12844,-12832,'tynk','xz')])
if os.environ.get('BAG_PD10')=='1':
 import pokoj_204,tapeta_204,pokoj_202,tapeta_202,pokoj_205
 tapeta_204.zapisz(O/'Tapeta')
 tapeta_202.zapisz(O/'Tapeta')
 put('TAP.204',pokoj_204.tapeta(H));put('LEGO.204',pokoj_204.lego())
 put('TAP.202',pokoj_202.tapeta(H));put('ART.202',pokoj_202.pracownia())
 put('DEK.205',pokoj_205.dodatki())
oryginal=M.copy()
try:
 M.update(Y['wariantA'])
 for k in Y['wariantA']:put('ALT.'+k,make(k))
finally:
 M.clear()
 M.update(oryginal)
js('_robocze/siatki',mesh)
print(len(mesh))

