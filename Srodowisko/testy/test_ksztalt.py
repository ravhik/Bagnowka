import sys,time; sys.path.insert(0,r'C:\Projects\Bagnowka\Srodowisko\narzedzia')
from bagnowka.ksztalt import *
t=time.time()
def vol(c):
    v=c.V[c.F]; return np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
def zamknieta(c):
    e={}
    for a,b,d in c.F:
        for p,q in ((a,b),(b,d),(d,a)): e[(p,q)]=e.get((p,q),0)+1
    return all(e.get((q,p),0)==n for (p,q),n in e.items())
cz=[pudlo(-300,300,-600,0,0,800,'F1',r=3), rura([(0,-100,800),(0,-100,1100),(0,-300,1150),(0,-350,1000)],12,'stal',gladz=6), poducha(-200,200,-500,-100,800,950,'tk',r=50,puch=20), walec(0,0,0,100,50,'x'), wyciag([(0,0),(100,0),(100,50),(0,50)],0,20,'a','xz'),wyciag([(0,0),(100,0),(100,50),(0,50)],0,20,'a','yz'), walec_y(0,500,-650,-600,20,'stal'), walec_x(0,500,0,50,20,'s'), walec(0,0,0,100,50,'x',faza=5)]
ok=True
for c in cz:
    v=vol(c); z=zamknieta(c); ok&=v>0 and z
    print(c.mat,len(c.V),len(c.F),'obj',round(v),'zamkn.',z,'plan',round(c.sylwetka('z').area),'front',round(c.sylwetka('y').area))
o=Obiekt(cz); print([x.round(1).tolist() for x in o.bbox()])
for os in 'zyx': print(os,[(len(l),round(p.area),m) for l,p,m,n in o.widok(os)])
print('czas',round(time.time()-t,2),'s; wynik:', 'OK' if ok else 'BŁĄD'); sys.exit(0 if ok else 1)
