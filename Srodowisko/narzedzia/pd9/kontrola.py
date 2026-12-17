from dane import *
import numpy as np
from shapely import affinity as af
def check():
 y=yaml.safe_load((S.DANE/'poddasze_PD09.yaml').read_text('utf8'))
 model=json.loads((O/'Model_PD09.json').read_text('utf8'));p=model['punkty']
 assert not {'T18','T02'}&set(y['meble']) and p['W17'][2:5]==[14085,-12832,2240]
 old=json.loads(Path('Poddasze PD07/Wariant B/Model_PD07.json').read_text('utf8'))['punkty']
 assert 'T02' not in model['dane']['meble']
 assert set(p)==set(old) and all(p[k][5:8]==q[5:8] for k,q in old.items())
 table('Mapowanie','ID|XYZ PD07B|XYZ PD09|Adres|Obwód|Kabel|Opis',[[k,str(old[k][2:5]) if k in old else 'nowy',str(q[2:5]),*q[5:9]] for k,q in p.items() if q[0]==6])
 mesh={}
 for k,t,n,V,f in json.loads((O/'_robocze/siatki.json').read_text('utf8')):mesh.setdefault(k,[]).extend(V)
 assert 'T02' not in mesh
 out=[]
 for md in ['Sila','Tenis','Gra','Bieg','Gryf']:
  objs={}
  for k,a in {**y['meble'],**y['tryby'].get(md,{})}.items():
   if a[0]!=6:continue
   key=md+'.'+k if md+'.'+k in mesh else k
   vtx=np.array(mesh[key])*1000
   lo,hi=vtx.min(0),vtx.max(0)
   gap=min(H(x,b)-z for x,b,z in vtx)
   if k!='T17':
    assert gap>=-0.01,(k,gap)
    objs[k]=box(*lo[:2],*hi[:2])
   out.append([md,k,*np.round(lo,1),*np.round(hi,1),round(gap,1)])
  for i,j in combinations(objs,2):
   assert objs[i].intersection(objs[j]).area<1,(md,i,j)
  if md=='Bieg':
   z=rear(v['D']['T01'])
   assert all(not z.intersection(q).area for k,q in objs.items() if k!='T01')
 table('Bryly','Tryb|ID|X0|Y0|Z0|X1|Y1|Z1|Luz do skosu mm',out)
 # Kontrola wyprowadzenia dwóch pionowych połówek, bez korzystania z glifu O10d.
 obs=unary_union(list(high('D','tenis').values()))
 sweeps=[[9510,-11570,12680,-11070],[11160,-14500,12680,-11070],[11160,-14500,14100,-14000]]
 for r in sweeps:assert not box(*r).intersection(obs).area
 rr=[]
 for i,xc in [(1,14135),(2,12560)]:
  for j in range(0,91,3):
   q=af.rotate(box(xc-760,-14870,xc+760,-14370),j,(xc,-14620))
   if i==2:ob=obs.union(box(13450,-15382.5,14820,-13857.5))
   else:ob=obs
   rr.append([i,j,round(q.intersection(ob).area),round(low(q)-1725)])
 table('Obrot','Połowa|Obrót °|Kolizja mm²|Luz mm',rr)
 print('obrót',max(q[2] for q in rr),min(q[3]for q in rr))
 print('okno',rect(v['D']['T01']).distance(box(11860,-17155,12860,-16155)))
 print('check',len(out),len(p))
if __name__=='__main__':check()

