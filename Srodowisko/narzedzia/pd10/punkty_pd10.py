"""Symbole na modelu PD09 w nowych osiach PD10."""
from model_pd import *
from dane_pd10 import *
from shapely.ops import unary_union
from shapely.geometry import LineString

pts, sym, L, term, suf, rekord = {}, {}, {}, {}, {}, {}
BOCZNE = yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/strych_techniczny.yaml').read_text('utf8'))['zawory_boczne']

def przyleganie(x,y,z,i,cc):
    dx=(H(x+1,y,i)-H(x-1,y,i))/2
    dy=(H(x,y+1,i)-H(x,y-1,i))/2
    R=np.array(rotm('y',-math.degrees(math.atan(dx))))@np.array(rotm('x',math.degrees(math.atan(dy))))
    return [q.T(R,[x,y,z]) for q in cc]

for k,a in V.items():
    i=int(a['pom'][3])
    x,y=a['xy']
    if k in BOCZNE:
        term[k]=[walec_x(y,BOCZNE[k][2],x,x+12,72,'len'),walec_x(y,BOCZNE[k][2],x+12,x+16,52,'metal'),walec_x(y,BOCZNE[k][2],x+16,x+20,44,'len')]     # P-252: w ścianie-szafie, licem na wschód
    elif k.endswith('S'):
        term[k]=[walec_y(x,315,y-9,y+9,73,'metal')]
    else:
        term[k]=przyleganie(x,y,H(x,y,i),i,[walec(0,0,-12,0,83,'len'),walec(0,0,-14,-12,72,'metal'),walec(0,0,-16,-14,64,'len')])

glowice={}
for i,p in pokoje.items():
    for k,a in p['punkty'].items():
        x,y,z=a['xyz']
        rekord[k]=a
        pts[k]=[i,a['grupa'],x,y,z,a['ster'],a['obwod'],a['kabel'][0],a['funkcja']]
        if 'oprawa' in a:L[k]=a['oprawa']
        if k in Y['szyny_sala'] or k[:-1] in Y['szyny']:
            if i==6:
                X,lo,hi,n=Y['szyny_sala'][k]
                cc=[pudlo(X-17,X+17,lo,hi,z-29,z,'grafit')]
                g=[(X,round(j)) for j in np.linspace(lo+135,hi-135,n)]
            else:
                _,lo,hi,_,*_=Y['szyny'][k[:-1]]
                cc=[pudlo(lo,hi,y-17,y+17,z-29,z,'len')] if k.endswith('a') else []
                g=[(x,y)]
            for u,v in g:
                cc.extend([walec(u,v,z-85,z-28,10,'metal'),walec(u,v,z-178,z-80,46,'grafit'),walec(u,v,z-181,z-178,34,'swiatlo')])
            sym[k]=cc
            glowice[k]=g
        elif k.startswith(('K6','PG2','AP','PIR','DET','AU','MW','CZ')) or k in L and z>=1700:
            r=90 if k.startswith(('AP','AU')) else 58 if k in L else 43
            mat='swiatlo' if k in L else 'kaszmir'
            cc=[walec(0,0,-28,0,r,'len'),walec(0,0,-30,-28,r-7,mat)]
            sym[k]=przyleganie(x,y,z,i,cc) if k!='AU07' else przesun(cc,(x,y,z))
            if k in L:glowice[k]=[(x,y)]
            else:suf[k]=(i,x,y,z)
        elif k=='W17':
            sym[k]=[pudlo(x-399,x+399,y-219,y,z-149,z+150,'len',r=20),pudlo(x-330,x+330,y-220,y-215,z-122,z-87,'metal')]
        elif k=='KC04':
            # P-255: kinkiet przy łóżku. Rozeta na osi włączników, giętkie ramię, mała głowica nad poduszką.
            sym[k]=[walec_x(y,z,x,x+24,42,'len'),walec_x(y,z,x+24,x+30,14,'metal'),
                    rura([(x+20,y,z),(x+90,y+6,z+30),(x+170,y+40,z+130),(x+240,y+90,z+180),(x+290,y+130,z+165)],6,'metal',gladz=6),
                    walec(x+296,y+134,z+70,z+165,36,'granat',r2=20),walec(x+296,y+134,z+66,z+72,31,'swiatlo')]
        elif k.startswith('KC'):
            # Kinkiet do czytania: rozeta na ścianie, ramię i kierowana głowica
            s=-1 if y>-9500 else 1
            sym[k]=[walec_y(x,z,*sorted((y,y+s*22)),42,'len'),rura([(x,y+s*20,z),(x,y+s*95,z+10),(x,y+s*130,z-20)],6,'mosiadz'),
                    walec(x,y+s*132,z-105,z-18,24,'len',r2=20),walec(x,y+s*132,z-108,z-104,20,'swiatlo')]
        elif k.startswith(('GN','KL','LAN','TH','TS','HD','PN5','W16','LN','KN','PNO')):
            dx,dy=(9,35) if x in (2785,17475,7665,12315,13655,7815,10125) else (35,9)
            sym[k]=[pudlo(x-dx,x+dx,y-dy,y+dy,z-35,z+35,'len',r=3)]
            if k in ('GN36','GN39','GN41','GN69','LAN04','LAN05','LAN06'):
                cnt=4 if k in ('GN36','GN39','GN41') else 2
                d=cnt*36+4
                sym[k]=[pudlo(x-10,x+10,y-d,y+d,z-42,z+42,'kaszmir',r=4)]
                for jy in np.linspace(y-36*(cnt-1),y+36*(cnt-1),cnt):
                    if k.startswith('LAN'):sym[k].append(pudlo(x-12,x+12,jy-14,jy+14,z-12,z+12,'grafit'))
                    else:
                        sym[k].append(walec_x(jy,z,x-12,x+12,23,'len'))
                        for j in [-9,9]:sym[k].append(walec_x(jy+j,z,x-13,x+13,3,'grafit'))
            if i==7 and k.startswith('GN'):     # P-254: moduły 71 w jednej ramce, płasko przy ścianie
                sym[k]=[pudlo(x-35.5,x+35.5,y-9,y,z-40,z+40,'len',r=1),walec_y(x,z,y-10,y-8,22,'len'),walec_y(x,z,y-10.5,y-9,19,'metal')]+[walec_y(x+j,z,y-11,y-10,3,'grafit') for j in (-9,9)]
            elif i==7 and k.startswith('TS'):sym[k]=[pudlo(x-40,x+40,y-6,y,z-40,z+40,'len',r=2)]
            if i==4 and k.startswith('GN') and k!='GN39':     # P-255: ramki podwójne z modułami 71
                pion=dx<dy;sym[k]=[pudlo(x-9,x+9,y-75,y+75,z-40,z+40,'len',r=2) if pion else pudlo(x-75,x+75,y-9,y+9,z-40,z+40,'len',r=2)]
                for j in (-35.5,35.5):
                    if pion:sym[k]+=[walec_x(y+j,z,x-10,x+10,21,'len'),*[walec_x(y+j+q_,z,x-10.5,x+10.5,3,'grafit') for q_ in (-9,9)]]
                    else:sym[k]+=[walec_y(x+j,z,y-10,y+10,21,'len'),*[walec_y(x+j+q_,z,y-10.5,y+10.5,3,'grafit') for q_ in (-9,9)]]
            if k.startswith(('LN','KN')):sym[k].append(pudlo(x-dx-1,x+dx+1,y-dy-1,y+dy+1,z-19,z-10,'swiatlo'))
        elif k.startswith(('KT','OKD','ZA','SY','N9')):
            sym[k]=[pudlo(x-14,x+14,y-14,y+14,z-14,z+14,'len',r=2)]
js('Model_PD10',dict(dane=Y,punkty=pts,wentylacja=V,oprawy=L))
