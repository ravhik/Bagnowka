"""Rozwinięcie ślimaków w polach grzejnych, korekty gałęzi IS."""
from punkty_pd10 import *
SYSTEM=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/poddasze.yaml').read_text('utf8'))
obwody={a['id'].split('.')[-1]:a for a in json.loads((IS/'podlogowka.json').read_text('utf8'))['loops'] if a['man']=='CO03'}

def spiral(pole,s):
    # Jak w cad_pokoje._bifilar_rect. Dwie nitki spotykają się na nawrocie.
    x,y,u,v,rog=pole
    a,b=[(u,v)],[(u,v-s)]
    while min(u-x,v-y)>=3*s:
        a.extend([(x,v),(x,y),(u,y)])
        b.extend([(x+s,v-s),(x+s,y+s),(u-s,y+s)])
        if min(u-x,v-y)<7*s:
            a.extend([(u,y+s),(u-s,y+s)])
            break
        a.append((u,v-2*s))
        b.append((u-s,v-3*s))
        x,y,u,v=x+2*s,y+2*s,u-2*s,v-2*s
    def obroc(q):
        return [(x if 'P' in rog else pole[0]+pole[2]-x,
                 y if 'G' in rog else pole[1]+pole[3]-y) for x,y in q]
    return obroc(a),obroc(b[::-1])

co={}
for nr,pole_co in SYSTEM['pola_co'].items():
    ob=obwody[nr]
    z,powrot=spiral(pole_co,round(ob['T']*1000))
    if nr=='01':
        # Dwa ślimaki połączone w osi dylatacji, oba końce przy SP08.
        x,y,u,v,_=pole_co
        a,b=SYSTEM['dylatacja_holu']
        z1,p1=spiral([x,y,a,v,'PD'],200)
        z2,p2=spiral([b,y,u,v,'LD'],200)
        z=z1+p1[1:]
        powrot=[z[-1]]+p2[::-1]+z2[-2::-1]
    assert z[-1]==powrot[0]
    lin=LineString(z+powrot[1:])
    assert lin.is_simple,nr
    doj=LineString([*SYSTEM['trasy_co'][nr],z[0]])
    co[nr]=(int(ob['room'][-1]),z,powrot,lin,doj)

def trasy():
    import technika_t2 as T2                       # P-247: kanały 3D z jednego pliku
    for k in [*T2.T['rury90'],'W-2.03']:
        yield k,'S-WENT-KANAL',LineString(T2.os_galezi(k))
    for k in ('OKAP','EHA','SUP-P','ETA-P'):
        yield k,'S-WENT-KANAL',LineString([q[:2] for q in T2.T['kanaly'][k]['pkt']])
    for k,xy in SYSTEM['woda'].items():
        l=LineString(xy)
        yield k,'S-WOD-ZW',l
        if k!='WC3':yield k,'S-WOD-CWU',l.offset_curve(40)
        if k=='magistrala':yield k,'S-WOD-CYR',l.offset_curve(80)
    for k,xy in SYSTEM['odpływy'].items():
        yield k,'S-KAN',LineString(xy)
    for k,xy in SYSTEM['skropliny'].items():
        yield k,'S-KAN',LineString(xy)
