"""PD11. Osie ciągłe w układzie X,S=-Y. Zaokrąglenia w rzucie, poziomy wg detalu."""
from dane_pd10 import ROOT, IS, POD, DIR, OUT
import math, json, yaml, itertools
from shapely.geometry import LineString, box, Point
from shapely.ops import unary_union
from pathlib import Path
C=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/poddasze_co_PD11.yaml').read_text('utf8'))
D={'N':(0,-1),'E':(1,0),'W':(-1,0),'S':(0,1)}
REG=yaml.safe_load((ROOT/'Srodowisko/dane/wymagania.yaml').read_text('utf8'))['poddasze_pd11']
def spirala(x,y,os,pop,L,t,n):
    # Wyrównanie ostatniej nawrotki do średnicy 180 zamiast zaginania rury przy małym T.
    h=(4*n-3)*t+360
    a,b=[(0,0)],[(0,t)]
    for j in range(n):
        k=2*j*t
        a.extend([(L-k,k),(L-k,h-k),(k,h-k)])
        d=k+t
        w=h-d if j<n-1 else h-k-180
        b.extend([(L-d,d),(L-d,w)])
        if j==n-1:
            a.append((k,w))
            break
        a.append((k,k+2*t))
        b.extend([(d,w),(d,d+2*t)])
    def p(i,j):
        return (x+i*D[os][0]+j*D[pop][0],y+i*D[os][1]+j*D[pop][1])
    return [p(i,j) for i,j in a+b[::-1]]

def luk(q,r=82):
    if r<REG['promien_min_mm']:raise ValueError('Za mały promień')
    q=[tuple(a) for a,_ in itertools.groupby(q)]
    out=[q[0]]
    def vec(a,b):return tuple((y-x)/math.dist(a,b) for x,y in zip(a,b))
    def add(a,u,d):return tuple(x+y*d for x,y in zip(a,u))
    for a,b,c in zip(q,q[1:],q[2:]):
        u,v=vec(a,b),vec(b,c)
        if u==v:continue
        cross=u[0]*v[1]-u[1]*v[0]
        if abs(cross)<.01:raise ValueError(('cofnięcie',a,b,c))
        theta=math.atan2(cross,sum(x*y for x,y in zip(u,v)))
        t=r*math.tan(abs(theta)/2)
        start=add(b,u,-t)
        if sum((x-y)*d for x,y,d in zip(start,out[-1],u))<-.01 or t>math.dist(b,c):
            raise ValueError(('za krótko',a,b,c,out[-1]))
        normal=(-u[1],u[0])
        for j in range(13):
            ang=theta*j/12
            out.append(add(add(start,u,abs(r*math.sin(ang))),normal,math.copysign(r*(1-math.cos(ang)),theta)))
    out.append(q[-1])
    return LineString(out)

def zbuduj():
    pola={k:spirala(*v) for k,v in C['pola'].items()}
    tr={}
    for nr,(z,p) in C['dojscia'].items():
        if nr=='01':
            q=pola['01a']+pola['01b'][::-1]
        elif nr=='13':
            q=pola['13a']+[(10605,11060),(12695,11060)]+pola['13b'][::-1]
        else:q=pola[nr]
        tr[nr]=(luk(z+[q[0]]),luk(q),luk(p+[q[-1]]))
    return tr

import importlib.util
spec=importlib.util.spec_from_file_location('metoda_pw',IS/'podlogowka.py')
pw=importlib.util.module_from_spec(spec)
spec.loader.exec_module(pw)
ozc=json.loads((IS/'ozc.json').read_text('utf8'))
ref={q['id'][-2:]:q for q in json.loads((IS/'podlogowka.json').read_text('utf8'))['loops'] if q['man']=='CO03'}
H=C['cieplo']
def numer(k):return int(ref[k]['room'][-1])
def pole(k):
    return [v for a,v in C['pola'].items() if a[:2]==k]
def efektywne(k):
    # Powierzchnia pasów przy rurach. Nie doliczać mostka między polami ani podejść.
    return sum(luk(spirala(*v)).buffer(v[5]/2,cap_style='flat').area for v in pole(k))/1e6
def hydraulika(tr):
    r={}
    for i in range(1,8):
        kk=[k for k in tr if numer(k)==i]
        d=ozc['2.0'+str(i)]
        R={6:H['R_sala'],1:H['R_hol'],7:H['R_strych']}.get(i,d['R_lb'])
        tv=H['zasilanie_C']
        ti=d['ti']
        z,p,t=H['chlodzenie']
        # Konserwatywnie przyjąć większy rozstaw obu pól.
        K={k:pw.K_H(max(v[5] for v in pole(k))/1000,R) for k in kk}
        A={k:efektywne(k) for k in kk}
        obc=d['PHI']
        dty={k:H['dt_wyjatki'].get(k,H['dt']) for k in kk}
        moc=sum(A[k]*K[k]*pw.dth(tv,tv-dty[k],ti) for k in kk)
        fl=min(1.,obc/moc)
        for k in kk:
            a,b,c=tr[k]
            Lz,Ls,Lp=(x.length/1000 for x in (a,b,c))
            L=Lz+Ls+Lp+H['pion_i_podlaczenie_m']
            dt=dty[k]
            q=A[k]*K[k]*pw.dth(tv,tv-dt,ti)
            # Przepływ w stanie otwartym. Przy nadwyżce regulacja czasu grzania.
            G=q*H['dodatek']/(1.163*dt)
            dp=pw.dp_pipe(G,L)/1000
            qc=.75*K[k]*A[k]*(p-z)/math.log((t-z)/(t-p)) if ref[k]['cool'] else 0
            r[k]=dict(i=i,dt=dt,T='/'.join(str(v[5]) for v in pole(k)),A=A[k],R=R,K=K[k],Lz=Lz,Lp=Lp,Ls=Ls,L=L,
                      phi=obc,cap=q,Q=q*fl,Qc=qc,G=G,lpm=G/60.,v=G/3600000/(math.pi*.006**2),
                      dp=dp,op=dp*(1+H['straty_miejscowe']),czas=fl*100,ts=ti+(q/A[k]/8.92)**(1/1.1))
    cel=max(a['op'] for a in r.values())+H['autorytet_kPa']
    for a in r.values():
        a['zawor']=cel-a['op']
        a['kv']=a['G']/1000/math.sqrt(a['zawor']/100)
    return r
def bilans(r):
    for i in range(1,8):
        v=[a for a in r.values() if a['i']==i]
        s=lambda k:sum(a[k] for a in v)
        yield [i,v[0]['phi'],s('A'),s('cap'),max(0.,v[0]['phi']-s('cap')),s('G'),s('Qc'),s('L'),v[0]['czas']]
if __name__=='__main__':
    r=hydraulika(zbuduj())
    for w in bilans(r):print([round(x,2)for x in w])
    for k,a in r.items():print(k,*[round(a[n],2)for n in ('L','lpm','op','ts')])

def kontrole(tr,r):
    """Sprawdzenie rozłączne dla EPS i jastrychu oraz wspólne dla stref wyłączonych."""
    w=[]
    def dodaj(op,k,v,minim):
        w.append([op,k,round(v,3),minim,'OK' if v>=minim-1e-5 else 'BŁĄD'])
    if set(tr)!=set(ref)-{'06'}:raise ValueError('Niezgodne pętle CO03')
    baza=yaml.safe_load((ROOT/'01_Baza_Domu/budynek.yaml').read_text('utf8'))
    tech=box(*C['RP1_propozycja'])
    meble={i:yaml.safe_load((p/'pokoj.yaml').read_text('utf8'))['meble'] for i,p in DIR.items()}
    for k,(z,s,p) in tr.items():
        i=numer(k)
        dodaj('Rezerwa do limitu 100 m',k,REG['limit_petli_m']-r[k]['L'],0)
        dodaj('Przepływ w l/min',k,r[k]['lpm'],.50)
        for t,g in zip(('Z','F','P'),(z,s,p)):
            dodaj('Linia prosta topologicznie',k+t,int(g.is_simple),1)
            for belka in ('obwiednia_K18','drugi'):
                dodaj('Oś / '+belka,k+t,g.distance(box(*C[belka])),REG['odstep_belki_mm'])
            dodaj('Otwór schodowy',k+t,g.distance(box(5722,8578,9909,9578)),100)
            dodaj('RP1 rezerwa',k+t,g.distance(tech),60)
            dodaj('Zsyp WK-01',k+t,g.distance(Point(11920,6760)),250)
            for punkty in baza['dach']['slupki'].values():
                for x,y in punkty:
                    dodaj('Słup / '+str(x),k+t,g.distance(box(x-60,-y-60,x+60,-y+60)),30)
            for n,a in baza['sciany'].items():
                if a['kond']!=1 or (t!='F' and n in ['SP08','SP10']):continue
                dist=min(g.distance(box(x,-v,u,-y)) for x,y,u,v in a['rdzen'])
                if dist<400:dodaj('Rdzeń '+n,k+t,dist,80 if t=='F' else 30)
            for n,(typ,x,y,dx,dy,*_) in meble[i].items():
                if typ not in ('szafa','sauna','zrzut','gk','prysznic','wanna','otwarte','stelaz','powrot','naroznik','gorilla','siedzisko','umywalka','wc','regal','odkurzacz','przegroda'):continue
                if t!='F' and n not in ['T04','M06','T17','A01','A06','N2']:continue
                dodaj('Zabudowa / '+n,k+t,g.distance(box(x,-y-dy,x+dx+(C['T04_dx'] if n=='T04' else 0),-y)),50)
        for lit,l,b in [('Z',z,s),('P',p,s.reverse())]:
            u,v,j=l.coords[-2],l.coords[-1],b.coords[1]
            dodaj('Wejście styczne',k+lit,int(abs(math.dist(u,j)-math.dist(u,v)-math.dist(v,j))<.001),1)
    for (n,a),(m,b) in itertools.combinations([(k+w,x)for k,v in tr.items()for w,x in zip('ZFP',v)],2):
        if (n[-1]=='F')!=(m[-1]=='F'):continue
        dodaj('Odstęp w tej samej warstwie',n+' / '+m,a.distance(b),100 if n[-1]=='F' else REG['rozdzial_EPS_mm'])
    dodaj('TP06 między osiami','04',tr['04'][1].distance(Point(*C['TP06_propozycja'])),50)
    for i,phi,A,cap,*_ in bilans(r):
        dodaj('Rezerwa mocy z W14 warunkowo [W]',f'2.0{i}',cap-phi+(H['W14'] if i==3 else 0),0)
    return w
