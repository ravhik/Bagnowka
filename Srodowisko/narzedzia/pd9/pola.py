from wys import *
from shapely import affinity as af
import numpy as np
def pol(x,y,t,k=0):
 u=box(-1370,-762.5,1370,762.5).union(box(-12,-915,12,915))
 return af.translate(af.rotate(u,t,(0,0)),x,y)
def player(x,y,t,d=900,side=850,h=1950):
 return [af.translate(af.rotate(box(1370,-side,1370+d,side),t+i,(0,0)),x,y) for i in [0,180]]
def trial():
 # obwiednia głowy ±130 mm licząc od osi, podejście do krawędzi i ruch boczny
 for h in (1900,1950,2000):
  a=area(h);sh.prepare(a);sh.prepare(g)
  for t in (0,90,15,-15,30,-30,45,-45,60,-60,75,-75):
   X,Y=np.meshgrid(np.arange(11500,15501,50),np.arange(-16300,-11799,50))
   x,y=X.ravel(),Y.ravel()
   def inside(arr,k):
    good=np.ones(x.size,bool)
    for p,q in arr:
     c=math.cos(math.radians(t));s=math.sin(math.radians(t))
     good &= sh.contains_xy(k,x+c*p-s*q,y+s*p+c*q)
    return good
   ok=inside([(a,b)for a in (-1370,1370)for b in (-762.5,762.5)]+[(0,-915),(0,915)],g)
   for e in range(250,1601,50):
    ok &=inside([(a*(1370+e),b)for a in [-1,1]for b in (-850,0,850)],a)
    if not ok.any():break
    j=np.where(ok)[0];r=j[len(j)//2];row=[h,t,e,x[r],y[r],len(j)]
   if e>250:yield row
if __name__=='__main__':
 data=list(trial());print(data)
 table('Osie','Cel H|Obrót od E|Pas za krawędzią mm|X przykład|Y przykład|Pozycje w siatce',data)
 print('szerokości pól bez glifu')
 for h in (1900,1950,2050,2100,2150,2200,2300,2400):
  print(h,area(h).intersection(box(9500,-17155,16900,-13520)).bounds)

