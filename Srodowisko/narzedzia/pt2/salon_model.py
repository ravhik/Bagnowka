"""Koordynacja brył S1 z modelem kondygnacji. Układ w mm, obrysy z salon_s1."""
from shapely import affinity
from shapely.geometry import box
from salon_s1 import Salon
from salon_kontrola import baza


def korekta():
    s=Salon()
    c=s.c
    return {
        'S-FOTEL': dict(xy=c['fotelik']['xy'],rot=round(s.kat_fotela,3),wym=c['fotelik']['wym']),
        'S-STOLIK': dict(xy=c['stolik']['xy'],rot=90,wym=[c['stolik']['wym'][i] for i in [1,0,2]]),
        'S1': {k:c[k] for k in ('sofa','podnozek','dywan','rtv','panel_tv','tv','kolumny','fikus','oswietlenie')},
    }


def zastosuj(m):
    from bagnowka.model import Element
    from bagnowka.ksztalt import pudlo, wyciag
    s=Salon()
    c=s.c
    d=baza()
    for grupa in ('punkty','oprawy'):
        for v in m.inst[grupa]:
            if v['pom']!='1.09':
                continue
            k=v['id']
            a=d['punkty'][k]
            v.update(xy=a[2:4],z=a[4],opis=a[8],ster=a[5])
            if k in ('PIR03','KL24'):
                v['rot']=270 if k=='PIR03' else 90
            if grupa=='oprawy':
                v['lm']=d['oprawy'][k][2]
                if k=='S1b':
                    v['cel']=[a[2],s.komin.bounds[1],1400]
    for v in m.inst['led']:
        if v['id']=='S4':
            p=c['panel_tv']
            v.update(linie=[[[s.e-25,p['y'][0]+60],[s.e-25,p['y'][1]-60]]],opis=d['punkty']['S4'][8])
    stare={el.id:el for el in m.elementy if el.pom=='1.09' and el.grupa=='wyposazenie'}
    m.elementy[:]=[e for e in m.elementy if e.id not in stare]

    def dodaj(k,nazwa,g,cz,z=0,rot=0):
        xyz=(*g.centroid.coords[0],z)
        klasa=stare[k].ifc if k in stare else ('IfcFurniture','USERDEFINED')
        m.elementy.append(Element(k,'wyposazenie',nazwa,cz,klasa,'1.09',k+'-S1',
                                  meta=dict(zrodlo='S1/s1.yaml',xy=xyz[:2]),xyz=xyz,rot=rot))

    sofa=c['sofa']
    x0,y0,x1,y1=s.sofa[2].bounds
    cz=[]
    y=y0
    for szer in sofa['moduly']:
        cz.append(pudlo(x0,x1,y+2,y+szer-2,sofa['nogi'],sofa['siedzisko'],'T2',r=65))
        y+=szer
    cz.append(pudlo(x0,x0+250,y0,y1,sofa['siedzisko'],sofa['oparcie'][0],'T2',r=65))
    cz.append(pudlo(x0+250,x1,y1-sofa['podlokietnik'],y1,sofa['siedzisko'],600,'T2',r=60))
    dodaj('S-SOFA','Westwing Sofia 340',s.sofa[2],cz,rot=90)
    dodaj('S-PUF','Podnóżek Sofia',s.podnozek,[wyciag(s.podnozek,25,c['podnozek']['wym'][2],'T2')])
    fx, fy = c['fotelik']['xy']
    oparcie = s.fotelik.difference(s.fotelik.buffer(-85))
    def pas(lo,hi):
        return affinity.rotate(box(fx-400,fy+lo,fx+400,fy+hi),s.kat_fotela,origin=(fx,fy))
    dodaj('S-FOTEL','Fotelik',s.fotelik,[wyciag(s.fotelik,150,430,'T2'),
          wyciag(oparcie.intersection(pas(-245,220)),430,620,'T2'),
          wyciag(oparcie.intersection(pas(220,380)),430,780,'T2')],rot=s.kat_fotela)
    h=c['stolik']['wym'][2]
    dodaj('S-STOLIK','Owal dębowy',s.stolik,[wyciag(s.stolik,h-40,h,'DAB_LITY'),
          wyciag(s.stolik.buffer(-120),c['dywan']['gr'],h-40,'DAB_LITY')],rot=90)
    r,p,t=c['rtv'],c['panel_tv'],c['tv']
    x,y0,xe,y1=s.rtv.bounds
    a,b,w=r['spod'],r['h'],r['plyta']
    szer=(y1-y0)/r['moduly']
    cz=[pudlo(x+20,xe-r['tyl'],y0,y1,z,z+w,'F2') for z in (a,b-w)]
    for i in range(5):
        y=min(y1-w,max(y0,y0+i*szer-w/2))
        cz.append(pudlo(x+20,xe-r['tyl'],y,y+w,a+w,b-w,'F2'))
        if i<4:
            cz.append(pudlo(x,x+r['front'],y0+i*szer+1.5,y0+(i+1)*szer-1.5,a+2,b-w-4,'T3' if i in (1,2) else 'F2'))
    dodaj('S-RTV','Wisząca RTV 2480',s.rtv,cz,a,270)
    dodaj('S-ZABTV','Panel mineralny',box(xe-p['gl'],p['y'][0],xe,p['y'][1]),[pudlo(xe-p['gl'],xe,*p['y'],*p['z'],'Ś1')],p['z'][0],270)
    tx,ty,tz=s.tv_srodek
    tw,th,td=t['wym']
    dodaj('S-TV','TV 100″ obrys maksymalny',box(tx,ty-tw/2,tx+td,ty+tw/2),[pudlo(tx,tx+td,ty-tw/2,ty+tw/2,tz-th/2,tz+th/2,'EKRAN')],t['spod'],270)
    yc=y0+1.5*szer
    dodaj('S-AMPL','Amplituner',box(x+34,yc-217,x+373,yc+217),[pudlo(x+34,x+373,yc-217,yc+217,a+w,a+w+151,'CZARNY')],a+w,270)
    for k,g in zip(('P','L'),s.kolumny):
        dodaj('S-KOL-'+k,'Kolumna '+k,g,[wyciag(g,0,c['kolumny']['wym'][2],'CZARNY')],rot=270)
    dy=c['dywan']
    g=box(dy['x'][0],dy['y'][0],dy['x'][1],dy['y'][1])
    dodaj('S-DYWAN','Dywan',g,[wyciag(g,0,dy['gr'],'T1')])
    dodaj('S-FIKUS','Fikus',s.fikus,[wyciag(s.fikus,0,420,'CERAM'),wyciag(s.fikus_korona,1050,1800,'LISC')])
