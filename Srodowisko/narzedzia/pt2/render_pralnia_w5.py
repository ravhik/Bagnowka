"""Blender 5.2 • pralnia W5. Najpierw uruchom pralnia_wiz.py w Pythonie projektu.
blender -b --factory-startup --python-exit-code 1 -P render_pralnia_w5.py -- abcde 1920 144
"""
from pathlib import Path
import sys
import bpy
import math
from math import pi, sin, cos, copysign
from mathutils import Vector, Matrix

sys.path.insert(0,str(Path(__file__).resolve().parent))
import pralnia_materialy as mat
from pralnia_materialy import D, OUT, MM, box, walec, rura_krzywa as pipe

C = {}
W,E,S,N = D.XW,D.XE,D.YS,D.YN


def panel(n, coords, m='kaszmir', b=1.5):
    return box(n, coords, C[m], b)


def rod(n, a, b, radius, m='stal'):
    return pipe(n,[a,b],radius,C[m])


def mesh(n, pts, faces, m, thickness=0, smooth=True):
    geo=bpy.data.meshes.new(n)
    geo.from_pydata([Vector(p)*MM for p in pts], [], faces)
    geo.update()
    obj=bpy.data.objects.new(n,geo)
    bpy.context.collection.objects.link(obj)
    geo.materials.append(C[m])
    if smooth:
        mat._wygladz(obj)
    if thickness:
        mod=obj.modifiers.new('Grubość','SOLIDIFY')
        mod.thickness=thickness*MM
    return obj


def loft(n, rings, m, thick=0, cap=False):
    k=len(rings[0])
    faces=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(rings)-1) for j in range(k)]
    if cap:
        faces.extend([tuple(reversed(range(k))),tuple(range((len(rings)-1)*k,len(rings)*k))])
    return mesh(n,[v for r in rings for v in r],faces,m,thick)


def curve(n, pts, rad, m):
    o=pipe(n,pts,rad,C[m])
    o.data.bevel_resolution=2
    return o


def label(text,x,y,z,size,m='epdm'):
    data=bpy.data.curves.new('Napis','FONT')
    data.body=text
    data.size=size*MM
    data.align_x=data.align_y='CENTER'
    data.extrude=.00012
    ob=bpy.data.objects.new(text,data)
    bpy.context.collection.objects.link(ob)
    ob.location=Vector((x,y,z))*MM
    ob.rotation_euler=(pi/2,0,pi/2)
    data.materials.append(C[m])
    return ob


def rounded(t, e=.27):
    return [copysign(abs(v)**e,v) for v in (cos(t),sin(t))]


def basket(item,i):
    name,x0,y0,x1,y1,h=item
    x,y=(x0+x1)/2,(y0+y1)/2
    def ring(z):
        loop=[]
        for j in range(80):
            a=2*pi*j/80
            u,v=rounded(a,.22)
            ripple=sin(a*8+i+z/60)*2.5+sin(a*14+z/55+i)*2
            q=(z/h-1)*10+ripple-5
            loop.append((x+u*((x1-x0)/2+q),y+v*((y1-y0)/2+q),z+z/h*(3*sin(a*8+i)+5*cos(a*3+2*i))))
        return loop
    ringlist=[ring(4+z*(h-9)/32) for z in range(33)]
    loft('Kosz '+name,ringlist,'canvas',3)
    for k in [0,-1,-3]:
        curve('Obszycie',ringlist[k]+[ringlist[k][0]],3,'lamowka')
    for s in [-1,1]:
        curve('Uchwyt z taśmy',[(x+s*(193+13*sin(t*pi)),y+52*cos(t*pi),h-64-65*sin(t*pi)) for t in (j/24 for j in range(25))],8,'skora')
        for side in (-52,52):
            walec('Nit',(y+side,h-64),5,x+s*192,x+s*204,C['stal'],'x')
    panel('Wszywka',(x1-1,y-55,h-237,x1+1,y+55,h-182),'tk_biala',.5)
    label(('SPORT','BIAŁE','CZARNE','KOLOR')[i],x1+2,y,h-209,16)
    for j in range(3):
        mat.sterta_ubran('Bawełna',x+55*(j-1),y+20*sin(i),h-123+18*j,104,97,88+25*sin(i+j),
                          C[['szalwia','tk_biala','tk_czarna','tk_kolor'][i]],i*3+j)


def linen(x,y,z,w,d,m,idx):
    # Zaokrąglony złożony ręcznik z lamówką i lekko pofalowanym brzegiem.
    for layer in (0,1):
        rings=[]
        for k in range(15):
            a=-pi/2+k*pi/14
            f=max(.01,cos(a))**.35
            row=[]
            for j in range(72):
                t=j*pi/36
                u,v=rounded(t,.24)
                row.append((x+u*(d/2-13+13*f)+3*sin(6*t+idx)+2*layer,
                            y+v*(w/2-13+13*f)+3*cos(4*t+idx)+layer*2,
                            z+13+25*layer+12.9*sin(a)+1.4*cos(11*t+idx)))
            rings.append(row)
        loft('Ręcznik',rings,m,cap=True)
        curve('Lamówka',rings[8]+[rings[8][0]],1.3,m)


def bottle(x,y,z,h,m,n):
    rings=[]
    for r,q in [(31,0),(35,3),(36,8),(36,h-55),(34,h-46),(26,h-39),(15,h-33),(15,h-20)]:
        rings.append([(x+r*cos(a*pi/24),y+r*sin(a*pi/24),z+q) for a in range(48)])
    loft('Dozownik',rings,m,cap=True)
    walec('Zakretka',(x,y),17,z+h-26,z+h,C['epdm'])
    walec('Etykieta',(x,y),36.4,z+37,z+109,C['tk_biala'],seg=64)
    label(n,x+37,y,z+75,9)


def szafka(service):
    tech=D.f['technika']
    sc=tech['szafka']
    _,a,_,b,h=D.meble['R-TECH']
    x=W+sc['glebokosc']
    panel('Bok od prania',tech['przegroda'])
    panel('Blenda',(x-19,a,0,x,a+20,h))
    panel('Bok',(W,a+20,0,x-22,a+38,h))
    panel('Cokół',(W,a+38,0,x-50,b-18,80),'stal_c')
    for z in (80,882,h-18,*sc['polki']):
        panel('Półka',(W,a+38,z,x-40,b-18,z+18),'dab_blat' if z in sc['polki'] else 'korpus')
    mid=(a+20+b-18)/2
    for l,r,sign in [(a+23,mid-1.5,1),(mid+1.5,b-21,-1)]:
        for i,(lo,hi) in enumerate([(83,898),(902,2118.5),(2121.5,h-3)]):
            if service and i<2:
                y=l if sign==1 else r
                panel('Front otwarty',(x,min(y,y+19*sign),lo,x+r-l,max(y,y+19*sign),hi))
                for z in [lo+95,hi-95]:
                    panel('Zawias',(x-44,y-6,z-18,x+29,y+7,z+18),'stal')
                rod('Uchwyt',(x+r-l-31,y-13*sign,lo+108),(x+r-l-31,y-13*sign,lo+232),5,'braz')
                continue
            panel('Front',(x-19,l,lo,x,r,hi))
            y=(r-27 if sign==1 else l+27)
            z=lo+170 if i else hi-169
            curve('Uchwyt',[(x,y,z-62),(x+24,y,z-62),(x+24,y,z+62),(x,y,z+62)],5,'braz')
            if i:
                for j in range(5):
                    p=lo+83+j*14 if i==1 else 2530+j*14
                    panel('Szczelina',(x,(l+r)/2-85,p,x+1,(l+r)/2+85,p+4),'stal_c',.4)
    if service:
        for j,z in enumerate([99,379,649]):
            for k in range(2+j%2):
                linen(W+180,a+235,z+51*k,275,238,['tk_bez','szalwia','tk_biala'][(j+k)%3],j+k)
        elektryka()
    else:
        label('RPral',x+1,mid-145,1150,16,'braz')


def blat(mode):
    x,a,u,b,h=D.meble['R02']
    panel('Blat dębowy',(x,a,h-32,u,b,h),'dab_blat',2)
    panel('Bok przy pralce',(x,b-18,0,u,b,868))
    panel('Profil',(u-70,a,828,u-30,b-18,868),'korpus')
    co=D.technika['CO02']
    x0,y0,z0,x1,y1,z1=co
    panel('CO02',(x0,y0,z0,x0+7,y1,z1),'din_szafa')
    if mode=='serwis':
        ogrzewanie()
    else:
        panel('Panel CO02',(x1-14,y0,z0,x1,y1,z1),'korpus')
        walec('Zamek',((y0+y1)/2,z1-64),12,x1,x1+2,C['stal'],'x')
    for i,it in enumerate(D.kosze):
        if mode!='serwis' or i==0:
            basket(it,i)
    ch=D.f['zsyp']
    w,d=ch['odbiornik']
    center=ch['os'][1]
    l,r=center-w/2,center+w/2
    z,q=ch['spod'],ch['gora']
    for y in (l,r-18):
        panel('Bok zsypu',(x,y,z,x+d-18,y+18,D.H))
    panel('Maskownica',(x+d-18,l,q,x+d,r,D.H))
    panel('Dno',(x,l,z,x+d-18,r,z+18),'korpus')
    if mode=='detal':
        panel('Otwarta klapa',(x+d-18,l,q-24,x+d+q-z-20,r,q-6))
        for y in [l+21,r-21]:
            rod('Podnośnik',(x+d-55,y,q-260),(x+d+215,y,q-27),6)
        walec('Wylot zsypu',tuple(ch['os']),152,q-35,q,C['stal'])
        walec('Wnętrze zsypu',tuple(ch['os']),146,q-36,q-35,C['epdm'])
        for i,col in enumerate(('tk_bez','szalwia','tk_biala')):
            mat.sterta_ubran('Odbiór',x+242+i*27,center+60-i*44,z+18+i*24,137,104,75+i*15,C[col],i+4)
    else:
        panel('Klapa',(x+d-18,l+2,z+3,x+d,r-2,q-3))
        curve('Uchwyt',[(x+d,center-80,z+52),(x+d+25,center-80,z+52),(x+d+25,center+80,z+52),(x+d,center+80,z+52)],5,'braz')
    suszenie(mode)
    if mode not in ('detal','serwis'):
        for j,m in enumerate(['tk_bez','tk_biala','szalwia']):
            linen(x+399,a+275,h+j*51,355,276,m,j)


def suszenie(mode):
    rack=D.f['suszenie']
    l,r=rack['y']
    z=rack['z']
    reach=rack['wysieg']-10 if mode=='detal' else 72
    for y in (l+14,r-14):
        panel('Brio',(W,y-14,z-95,W+19,y+14,z+95),'korpus')
        for j in range(5):
            x0=W+18+(reach-18)*j/5
            x1=W+18+(reach-18)*(j+1)/5
            for sign in (-1,1):
                rod('Nożyce',(x0,y+sign*3,z+sign*56),(x1,y+sign*3,z-sign*56),5,'korpus')
            walec('Sworzeń',((x0+x1)/2,z),6,y-9,y+9,C['stal'],'y',16)
    for j in range(6):
        x=W+18+(reach-18)*j/5
        rod('Pręt',(x,l+9,z+56),(x,r-9,z+56),5,'osprzet')
        if mode=='detal' and j in [2,4]:
            rings=[]
            for i in range(42):
                t=2*i/41-1
                rings.append([(x+9*math.tanh(t*20)+t*(6*sin(k*.65)+3*cos(k*.38)),l+(48 if j==2 else 305)+k*6,
                               z+66-abs(t)*(393 if j==2 else 505)+sin(k*.29)*abs(t)*4) for k in range(37)])
            faces=[(i*37+k,i*37+k+1,i*37+k+38,i*37+k+37) for i in range(41) for k in range(36)]
            mesh('Pranie',[v for row in rings for v in row],faces,'szalwia' if j==2 else 'tk_biala',3)



def agd():
    x,a,u,b,_=D.meble['R01']
    cfg=D.f['agd']
    zp=cfg['podest']
    panel('Podest',(x,a,0,u-50,b,zp-42),'stal_c')
    panel('Platforma',(x,a,zp-42,u,b,zp),'dab_blat')
    for n,x0,y0,x1,y1,h in D.agd:
        y=(y0+y1)/2
        panel('Szuflada',(u-22,y-314,99,u,y+314,zp-46))
        curve('Uchwyt',[(u,y-80,350),(u+26,y-80,350),(u+26,y+80,350),(u,y+80,350)],5,'braz')
        for px in (x0+43,x1-49):
            for py in (y0+47,y1-47):
                walec('Stopka',(px,py),20,zp,zp+19,C['epdm'])
        top=zp+h
        z=zp+365
        panel(n,(x0,y0,zp+16,x1-219,y1,top-12),'agd_biel',4)
        panel('Pokrywa',(x0,y0,top-11,x1+2,y1,top),'agd_biel',3)
        # Otwór okrągły i rzeczywista wnęka za szkłem.
        def ring(r,d,square=False):
            pts=[]
            for j in range(120):
                t=j*pi/60
                k=r if not square else min((y1-y0)/2/max(.0001,abs(cos(t))), (top-142-z if sin(t)>0 else z-zp-16)/max(.0001,abs(sin(t))))
                pts.append((x1+d,y+k*cos(t),z+k*sin(t)))
            return pts
        loft('Obudowa',[ring(0,-220,True),ring(0,-3,True),ring(0,0,True),ring(210,0)],'agd_biel')
        loft('Rant',[ring(r,d) for r,d in [(230,0),(233,8),(233,24),(227,32),(207,35),(188,34),(175,20),(175,4)]],'agd_czern')
        loft('Obręcz',[ring(233,9),ring(234,17),ring(232,23)],'stal')
        loft('Fartuch gumowy',[ring(180,12),ring(168,-17),ring(158,-41),ring(164,-67)],'guma_beben')
        loft('Bęben',[ring(166,-63),ring(188,-210)],'stal')
        walec('Bęben',(y,z),190,x1-222,x1-211,C['stal'],'x',72)
        for k in range(4):
            for j in range(32):
                t=pi*(j+k*.5)/16
                rr=85+19*k
                walec('Perforacja',(y+rr*cos(t),z+rr*sin(t)),4,x1-212,x1-210,C['stal_c'],'x',8)
        for j in range(3):
            t=pi*(j*2/3+.12)
            walec('Zabierak',(y+155*cos(t),z+155*sin(t)),14,x1-202,x1-66,C['stal_c'],'x')
        walec('Szkło',(y,z),187,x1+15,x1+20,C['szklo_agd'],'x',96)
        panel('Panel',(x1-218,y0,top-141,x1+1,y1,top-13),'agd_biel',3)
        panel('Display',(x1,y+42,top-121,x1+5,y1-16,top-32),'agd_czern')
        panel('Szufladka',(x1,y0+8,top-133,x1+5,y-76,top-21),'agd_biel')
        panel('Podchwyt',(x1+4,y0+33,top-130,x1+7,y-104,top-120),'stal_c')
        walec('Wybierak',(y,top-77),40,x1,x1+28,C['stal'],'x',64)
        walec('Wybierak',(y,top-77),37,x1+28,x1+30,C['agd_czern'],'x',64)
        for j in range(13):
            t=j*pi/12
            rod('Skala',(x1+2,y+44*cos(t),top-77+44*sin(t)),(x1+2,y+49*cos(t),top-77+49*sin(t)),1,'stal_c')
        label('Serie  8',x1+6,y-226,top-49,13)
        label('1:36' if n=='pralka' else '0:48',x1+6,y+194,top-68,24,'oled')
        label('40°    1000    ECO' if n=='pralka' else 'DRY    ECO',x1+6,y+139,top-99,9,'osprzet')
        if n=='suszarka':
            for j in range(6):
                panel('Kratka',(x1,y-248,zp+45+j*10,x1+2,y+90,zp+49+j*10),'stal_c',.4)
        else:
            walec('Filtr',(y+199,zp+105),62,x1,x1+3,C['korpus'],'x',64)
    for k in ('R00','R08','R07'):
        x0,y0,x1,y1,h=D.meble[k]
        panel('Osłona '+k,(x0,y0+2,0,x1-1,y1,h),'kaszmir',2)
        if k=='R07':
            for zl,zh in [(3,673),(676,1347)]:
                panel('Panel rewizyjny',(x0+2,y0,zl,x1-2,y0+14,zh),'korpus')
    for y in cfg['szyny_y']:
        panel('Szyna',(W,y-11,1440,W+15,y+11,2450),'korpus',1)
        for z in range(1460,2440,32):
            panel('Perforacja',(W+15,y-2,z,W+16,y+2,z+13),'stal_c',.3)
        for z in cfg['polki']:
            panel('Podpora',(W+15,y-9,z-15,W+290,y+9,z),'osprzet',1)
            rod('Wspornik',(W+17,y,z-105),(W+250,y,z-10),6,'osprzet')
    for z in cfg['polki']:
        panel('Półka',(x+15,a+10,z,x+350,b-10,z+25),'dab_blat')
    panel('Pr-LED',(x+300,a+25,1594,x+327,b-25,1600),'led_pr',1)
    for j in range(4):
        linen(x+180,a+310,1626+j*51,346-j*6,271,['tk_bez','tk_biala','szalwia','tk_biala'][j],j)
    for j,(col,title) in enumerate([('but_bursz','LINEN'),('but_biala','COTTON'),('but_bursz','WOOL')]):
        bottle(x+214,b-420+j*89,1625,209-j*12,col,title)
    for j in range(3):
        linen(x+192,b-314,1946+j*51,357,267,['tk_biala','tk_bez','tk_bez'][j],j+2)
    for y in [a+292,a+713]:
        for j in range(25):
            z=2266+j*6.4
            pts=[(x+185+u*(126+j*.55),y+v*(173+j*.5),z+1.4*cos(t*6)) for t in (i*pi/40 for i in range(81)) for u,v in [rounded(t,.23)]]
            curve('Plecionka',pts,3.8,'lamowka')
        for t in range(0,80,2):
            u,v=rounded(t*pi/40,.23)
            rod('Osnowa',(x+185+u*126,y+v*173,2266),(x+185+u*140,y+v*186,2420),4,'skora')
    przed=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(mat.POLYHAVEN/'potted_plant_04/potted_plant_04_1k.gltf'))
    plants=list(set(bpy.data.objects)-przed)
    bpy.context.view_layer.update()
    corners=[o.matrix_world@Vector(p) for o in plants if o.type=='MESH' for p in o.bound_box]
    if corners:
        ll,ur=[Vector([op(c[k] for c in corners) for k in range(3)]) for op in (min,max)]
        fac=min(.264/(ur.z-ll.z),.33/(ur.x-ll.x))
        shift=Vector((x+180,a+315,1945))*MM-fac*Vector(((ll.x+ur.x)/2,(ll.y+ur.y)/2,ll.z))
        for o in plants:
            if o.parent is None:
                o.location=o.location*fac+shift
                o.scale*=fac


def deska(otw):
    xa,a,xb,b=D.deska
    z=D.f['deska']['gora']
    for y in (a+172,b-320):
        panel('Mocowanie',(xb+18,y-30,z-50,E,y+30,z+52),'stal_c')
        walec('Oś',(xb,z-16),13,y-36,y+36,C['stal'],'y')
        rod('Ramię',(xb,y,z-16),(E-4,y,z-16),9,'stal_c')
    before=set(bpy.data.objects)
    rings=[]
    for j in range(81):
        f=j/80
        y=a+f*(b-a)
        width=200*(1-.46*f**4)*min(1,(f/.04)**.36,((1-f)/.12)**.48)
        rings.append([((xb+xa)/2+u*max(2,width),y,z-17+v*16) for i in range(48) for u,v in [rounded(i*pi/24,.44)]])
    loft('Pokrowiec',rings,'tk_deska',cap=True)
    for idx in (0,24):
        curve('Wypustka',[r[idx] for r in rings],2.2,'lamowka')
    for y in (a+172,b-320):
        rod('Ramię składane',(xb,y,z-32),(xa+64,y,z-32),8,'stal_c')
    if not otw:
        pivot=Vector((xb,0,z))*MM
        for o in set(bpy.data.objects)-before:
            o.matrix_world=Matrix.Translation(pivot)@Matrix.Rotation(pi/2,4,'Y')@Matrix.Translation(-pivot)
    else:
        x=(xa+xb)/2
        for j,col in enumerate(('tk_bez','szalwia')):
            linen(x,b-410,z+1+51*j,264,238,col,7+j)
        # Żelazko na silikonowej podkładce przy GN6.
        y=a+218
        panel('Mata',(x-89,y-147,z,x+89,y+147,z+7),'stal_c',3)
        for dz,matname,sizes in [(7,'stal',[(1,0),(1,7),(.98,12)]),(19,'osprzet',[(1,0),(.98,9),(.96,12)]),(31,'but_ziel',[(.96,0),(.84,24),(.64,45),(.55,54)]),(85,'osprzet',[(.55,0),(.51,7)])]:
            seq=[]
            for fac,up in sizes:
                seq.append([(x+72*fac*u*(1-.42*v),y-120+fac*130*(1+v),z+dz+up) for i in range(64) for u,v in [rounded(i*pi/32,.72)]])
            loft('Żelazko',seq,matname,cap=True)
        def soft(n,path,rad,col):
            cu=bpy.data.curves.new(n,'CURVE')
            cu.dimensions='3D'
            cu.bevel_depth=rad*MM
            cu.bevel_resolution=4
            sp=cu.splines.new('BEZIER')
            sp.bezier_points.add(len(path)-1)
            for pt,pos in zip(sp.bezier_points,path):
                pt.co=Vector(pos)*MM
                pt.handle_left_type='AUTO'
                pt.handle_right_type='AUTO'
            ob=bpy.data.objects.new(n,cu)
            bpy.context.collection.objects.link(ob)
            cu.materials.append(C[col])
        soft('Uchwyt',[(x,y-93,z+68),(x,y-96,z+135),(x,y-74,z+147),(x,y+41,z+140),(x,y+75,z+66),(x,y+93,z+40)],17,'osprzet')
        soft('Wkład uchwytu',[(x-10,y-73,z+158),(x-10,y-18,z+158),(x-10,y+38,z+151)],7,'stal_c')
        walec('Pokrętło',(x,y-31),29,z+92,z+107,C['stal_c'])
        walec('Pierścień',(x,y-31),30,z+105,z+108,C['stal'])
        for dx in (-9,9):
            walec('Para',(x+dx,y+45),8,z+145,z+162,C['but_ziel'])
        for j in range(6):
            rod('Wlot pary',(x-66,y-80+j*9,z+38),(x-61,y-80+j*9,z+48),1.5,'stal_c')
        gn=D.PUNKTY_EL['GN6']
        g=gn['y']+35
        soft('Przewód',[(x,y-102,z+115),(x+18,y-175,z+118),(E-156,g+82,776),(E-128,g+55,669),(E-80,g+9,710),(E-43,g,1050),(E-36,g,1100)],3.7,'epdm')
        soft('Odgiętka',[(x,y-90,z+113),(x,y-116,z+117),(x+4,y-133,z+119)],8,'stal_c')
        walec('Wtyczka',(g,1100),17,E-46,E-10,C['epdm'],'x')



def elektryka():
    x,a,z,u,b,h=D.technika['RPral']
    panel('Obudowa Hager',(x,a,z,u-40,b,h),'din_szafa',3)
    panel('Rama',(u-41,a+5,z+4,u-15,b-5,h-4),'osprzet',2)
    panel('Drzwi stalowe',(u-14,a,z,u+b-a-15,a+14,h),'korpus')
    panel('Wkład',(u+7,a+14,z+23,u+b-a-36,a+21,h-23),'din_szafa')
    for j in range(3):
        walec('Zawias',(u-8,a+10),8,z+68+j*465,z+112+j*465,C['stal'])
    label('RPral   /   1.03',u-14,(a+b)/2,h-37,17)
    for i,total in enumerate(D.din):
        zz=h-139-i*137
        panel('Szyna',(u-15,a+39,zz-35,u-12,b-39,zz+35),'stal_c')
        for q in range(26):
            yy=a+41+q*18
            used=q<total
            io=i in (2,3,4) and q<12
            if io and q:
                continue
            if io:
                panel('IO',(u-18,yy,zz-41,u-5,yy+215,zz+41),'boneio')
                panel('Panel',(u-4,yy+25,zz-12,u-3,yy+72,zz+12),'stal_c')
                label('IO '+str(i-1),u-2,yy+49,zz,10,'oled')
                label('boneIO',u-3,yy+140,zz,14,'osprzet')
                for k in range(14):
                    panel('Status',(u-5,yy+10+k*15,zz+28,u-3,yy+13+k*15,zz+31),'led_ziel' if k%4==0 else 'stal_c',.1)
            else:
                panel('Moduł',(u-14,yy+.3,zz-36,u-8,yy+17.7,zz+36),'mcb_bialy' if used else 'korpus',.6)
                if used:
                    panel('Dźwignia',(u-8,yy+2,zz-7,u,yy+16,zz+4),'mcb_czerw' if i==q==0 else 'mcb_nieb' if q%5==1 else 'stal_c',.8)
                    label(str(q+1),u-7,yy+9,zz+19,6)
        label(['WEJŚCIE    /    P1    /    P2','P3    /    B1    /    B2','IO 1    /    DIM','IO 2','IO 3','SELV','PWM'][i],u-13,a+163,zz-53,9)


def ogrzewanie():
    x,a,z,u,b,h=D.technika['CO02']
    for y in [a,b-12]:
        panel('Ościeże',(x,y,z,u,y+12,h),'din_szafa')
    panel('Rama',(x,a,h-14,u,b,h),'din_szafa')
    panel('Listwa',(x+12,a+130,h-108,x+86,b-128,h-23),'osprzet')
    label('LS02',x+87,a+186,h-64,16)
    for i in range(12):
        y=a+122+i*55
        panel('Lampka',(x+86,a+235+i*41,h-77,x+87,a+247+i*41,h-72),'led_ziel' if i%3 else 'rura_pex_c',.4)
        curve('Przewód',[(x+25,y,510),(x+18,y+12,640),(x+30,a+235+41*i,h-106)],2,'stal_c')
    for j,(zz,m) in enumerate([(579,'rura_pex_c'),(355,'rura_pex_n')]):
        xx=x+52+44*j
        walec('Belka',(xx,zz),19,a+82,b-50,C['stal'],'y',28)
        walec('Zawór',(xx,zz),24,a+26,a+101,C['braz'],'y',12)
        rod('Rączka',(xx+17,a+51,zz),(xx+17,a+51,zz+79),9,m)
        walec('Odpowietrznik',(xx,b-49),13,zz-20,zz+59,C['braz'])
        for i in range(12):
            y=a+122+i*55
            walec('Nakrętka',(xx,y),16,zz-53,zz-14,C['braz'],seg=6)
            walec('Złączka',(xx,y),14,zz+15,zz+39,C['stal'],seg=8)
            if j:
                walec('Siłownik',(xx,y),19,zz+34,zz+110,C['silownik'])
                walec('Głowica',(xx,y),16,zz+110,zz+116,C[m])
            else:
                walec('Rotametr',(xx,y),10,zz+36,zz+99,C['szklo_o'])
                walec('Wskaźnik',(xx,y),6,zz+38,zz+78,C[m])
                walec('Ogranicznik',(xx,y),12,zz+96,zz+104,C['stal_c'])
            curve('PEX',[(xx,y,zz-50),(xx,y,zz-117),(xx,y,180),(xx,y+4,112),(xx,y+10,73),(xx,y+14,0)],8,m)


# Widok B jest przekrojem perspektywicznym przez SW11.
KADRY = {
    'a':('Wejscie',(13361,-8245,1440),(12455,-5900,1240),19,'dzien','wejscie',.41,.83),
    'b':('Zabudowa',(14480,-6610,1400),(11900,-6610,1400),19.6,'dzien','przekroj',.48,1.31),
    'c':('Blat_i_zsyp',(13543,-6100,1280),(12050,-7060,1060),20,'wieczor','detal',-.12,1.01),
    'd':('Serwis',(13540,-7740,1260),(11920,-7420,1090),18,'dzien','serwis',.12,.93),
    'f':('Pralka_i_suszarka',(13555,-6760,1340),(12050,-5660,1190),20,'wieczor','agd',-.25,.82),
    'e':('Prasowanie',(12566,-7210,1420),(13266,-5420,1150),21,'dzien','prasowanie',.25,.83),
}


def lighting(day,mode):
    def area(n,loc,to,w,h,power,kelvin,portal=False):
        ld=bpy.data.lights.new(n,'AREA')
        ld.shape='RECTANGLE'
        ld.size=w*MM
        ld.size_y=h*MM
        ld.color=mat.temp(kelvin)
        ld.energy=power
        if portal:
            ld.cycles.is_portal=True
        ob=bpy.data.objects.new(n,ld)
        bpy.context.collection.objects.link(ob)
        ob.location=Vector(loc)*MM
        ob.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    if day:
        ld=bpy.data.lights.new('Słońce','SUN')
        ld.energy=2.2
        ld.angle=.095
        ob=bpy.data.objects.new('Słońce',ld)
        bpy.context.collection.objects.link(ob)
        ob.rotation_euler=Vector((.56,.84,.42)).to_track_quat('Z','Y').to_euler()
        area('Portal',(13060,N+203,1150),(13060,S,1150),750,2200,1,5500,True)
    if not day or mode in ('serwis','przekroj','wejscie','prasowanie'):
        for i in ('Pr1a','Pr1b'):
            p=D.PUNKTY_EL[i]
            area(i,(p['x'],p['y'],D.H-41),(p['x'],p['y'],0),204,204,(13 if mode=='serwis' else 6) if day else 21,3550 if day else 3000)
    area('Pr-LED',(11990,-5730,1589),(12140,-5730,1160),24,1190,3.4 if day else 7,3200)


def render(key,width,spp):
    name,eye,aim,lens,hour,mode,ev,ratio=KADRY[key]
    print('KADR',name,width,spp,flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    cp=bpy.context.preferences.addons['cycles'].preferences
    cp.compute_device_type='CUDA'
    cp.get_devices()
    for dev in cp.devices:
        dev.use=dev.type=='CUDA'
    assert any(d.use for d in cp.devices)
    sc.cycles.device='GPU'
    day=hour=='dzien'
    C.clear()
    C.update(mat.materialy(hour))
    C.update(canvas=mat.tkanina_pbr('Płótno','C6B8A0',84),szalwia=mat.tkanina_pbr('Szałwia','748D86',132),
             lamowka=mat.tkanina_pbr('Obrzeże','9D8061',100),skora=mat.prosty('Skóra','875237',.56),
             braz=mat.metal_szczotk('Brąz','866951',.29))
    if day:
        C['led_op']=mat.emisja_pbr('Oprawy',3550,3)
    mat.powloka(C)
    mat.osprzet_i_sufit(C)
    for gniazdo in ['GN5','GN6','GN54']:
        pt=D.PUNKTY_EL[gniazdo]
        side=1 if gniazdo=='GN5' else -1
        for offset in ([-35,35] if gniazdo=='GN6' else [0]):
            yy=pt['y']+offset
            xx=pt['x']+side*13
            walec('Gniazdo',(yy,pt['z']),21,xx-side*4,xx,C['kaszmir'],'x')
            for dz in [-10,10]:
                walec('Styk',(yy+dz,pt['z']),2.8,xx,xx+side,C['epdm'],'x')
    if day:
        mat.wstaw_zielen_za_oknem(C)
    agd()
    szafka(mode=='serwis')
    blat(mode)
    deska(mode=='prasowanie')
    mat.swiat(hour)
    lighting(day,mode)
    for o in bpy.data.objects:
        if o.name.startswith('Okno_szyba'):
            o.visible_shadow=False
    cam=bpy.data.cameras.new(name)
    cam.lens=lens
    cam.sensor_width=36
    cam.clip_start=1.02 if mode=='przekroj' else .022
    ob=bpy.data.objects.new(name,cam)
    sc.collection.objects.link(ob)
    sc.camera=ob
    ob.location=Vector(eye)*MM
    delta=Vector(aim)-Vector(eye)
    ob.rotation_euler=Vector((delta.x,delta.y,0)).to_track_quat('-Z','Y').to_euler()
    cam.shift_y=delta.z/math.hypot(delta.x,delta.y)*lens/36
    r=sc.render
    r.resolution_x=round(width*min(1,ratio))
    r.resolution_y=round(width*min(1,1/ratio))
    r.resolution_percentage=100
    cy=sc.cycles
    cy.samples=spp
    cy.use_adaptive_sampling=True
    cy.adaptive_threshold=.010 if spp>=128 else .045
    cy.use_denoising=True
    cy.denoiser='OPENIMAGEDENOISE'
    cy.max_bounces=9
    cy.diffuse_bounces=4
    cy.glossy_bounces=3
    cy.transmission_bounces=6
    cy.transparent_max_bounces=12
    cy.sample_clamp_indirect=5.
    vs=sc.view_settings
    vs.view_transform='AgX'
    vs.look='AgX - Medium High Contrast'
    vs.exposure=ev
    vs.use_white_balance=True
    vs.white_balance_temperature=4200 if day else 3300
    vs.white_balance_tint=4
    folder=OUT/str(width)
    folder.mkdir(exist_ok=True,parents=True)
    r.image_settings.file_format='PNG'
    r.filepath=str(folder/f'W5_{key}_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('WYNIK',r.filepath,flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for key in args[0]:
        render(key,int(args[1]),int(args[2]))
