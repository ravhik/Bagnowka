"""Blender 5.2 • pralnia W6. Najpierw uruchom pralnia_wiz.py w Pythonie projektu.
blender -b --factory-startup --python-exit-code 1 -P render_pralnia_w6.py -- abcdefgh 1920 144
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


def loft(n, rings, m, thick=0, cap=False, flat=False):
    k=len(rings[0])
    faces=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(rings)-1) for j in range(k)]
    if cap:
        faces.extend([tuple(reversed(range(k))),tuple(range((len(rings)-1)*k,len(rings)*k))])
    return mesh(n,[v for r in rings for v in r],faces,m,thick,not flat)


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
    bl,t=sc['blenda'],sc['bok']
    panel('Bok od prania',tech['przegroda'])
    panel('Blenda',(x-19,a,0,x,a+bl,h))
    panel('Bok',(W,a+bl,0,x-22,a+bl+t,h))
    panel('Cokół',(W,a+bl+t,0,x-50,b-t,sc['cokol']),'stal_c')
    for z in (sc['cokol'],sc['wieniec']-t,h-t,*sc['polki']):
        panel('Półka',(W,a+bl+t,z,x-40,b-t,z+t),'dab_blat' if z in sc['polki'] else 'korpus')
    # Pozioma przegroda oddziela pole RPral od pola LZ1 i baterii.
    panel('Przegroda pozioma',(W,a+bl+t,sc['podzial']-9,x-22,b-t,sc['podzial']+9),'korpus')
    wys=sc['uchwyt']-5
    y0,y1=a+bl+3,b-t-3
    span=(y1-y0-3)/2
    for pivot,sign,kat in zip((y0,y1),(1,-1),sc['kat_otwarcia']):
        l,r=sorted((pivot,pivot+sign*span))
        for i,(lo,hi) in enumerate([(sc['cokol']+3,sc['wieniec']-2),(sc['wieniec']+2,sc['podzial']-1.5),(sc['podzial']+1.5,h-3)]):
            przed=set(bpy.data.objects)
            panel('Front',(x-19,l,lo,x,r,hi))
            y=(r-27 if sign==1 else l+27)
            z=lo+170 if i else hi-169
            curve('Uchwyt',[(x,y,z-62),(x+wys,y,z-62),(x+wys,y,z+62),(x,y,z+62)],5,'braz')
            if i:
                for j in range(5):
                    p=lo+83+j*14 if i==1 else 2530+j*14
                    panel('Szczelina',(x,(l+r)/2-85,p,x+1,(l+r)/2+85,p+4),'stal_c',.4)
                    panel('Szczelina',(x-20,(l+r)/2-85,p,x-19,(l+r)/2+85,p+4),'stal_c',.4)
            if i==1 and sign==1:
                label('RPral',x+1,r-145,1150,16,'braz')
            if service and i<2:
                for zz in [lo+95,(lo+hi)/2,hi-95]:
                    walec('Puszka zawiasu',(pivot+sign*23,zz),17,x-21,x-19,C['stal'],'x',28)
                    panel('Ramię zawiasu',(x-62,pivot+sign*3,zz-9,x-20,pivot+sign*14,zz+9),'stal')
                obrot(przed,(x,pivot),-sign*kat)
    if service:
        for j,z in enumerate([sc['cokol'],*sc['polki']]):
            for k in range(2+j%2):
                linen(W+342,a+245,z+t+1+51*k,275,290,['tk_bez','szalwia','tk_biala'][(j+k)%3],j+k)
            pojemnik(W+342,b-150,z+t+1,160,92,188)
        elektryka()


def blat(mode):
    x,a,u,b,h=D.meble['R02']
    wt=D.f['agd']['blat']
    panel('Blat dębowy',(x,a,h-32,u,b-18,h),'dab_blat',2)
    panel('Bok przy pralce',(x,b-18,0,x+wt['glebokosc_boku'],b,wt['gora']-wt['gr']))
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
    panel('Dno',(x,l+18,z,x+d-18,r-18,z+18),'korpus')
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
    szafka_otwarta(mode)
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



def obrot(przed, pivot, kat):
    """Obrót nowych obiektów wokół pionowej osi zawiasu. Układ XY w mm, kąt w stopniach."""
    p=Vector((*pivot,0))*MM
    M=Matrix.Translation(p)@Matrix.Rotation(math.radians(kat),4,'Z')@Matrix.Translation(-p)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-przed:
        if o.parent is None:
            o.matrix_world=M@o.matrix_world


def splot(x,y,z,dx,dy,h):
    """Pleciony kosz na półkę, wymiary połówkowe."""
    for j in range(int(h/6.4)+1):
        zz=z+j*6.4
        pts=[(x+u*(dx+j*.55),y+v*(dy+j*.5),zz+1.4*cos(t*6)) for t in (i*pi/40 for i in range(81)) for u,v in [rounded(t,.23)]]
        curve('Plecionka',pts,3.8,'wiklina')
    for t in range(0,80,2):
        u,v=rounded(t*pi/40,.23)
        rod('Osnowa',(x+u*dx,y+v*dy,z),(x+u*(dx+13),y+v*(dy+12),z+h),3.6,'lamowka')


def pojemnik(x,y,z,dx,dy,h,m='canvas'):
    """Materiałowy pojemnik bez pokrywy z uchwytem od frontu."""
    rings=[]
    for j in range(13):
        zz=z+h*j/12
        rings.append([(x+u*(dx+1.5*sin(j*.8+k*.3)),y+v*(dy+1.5*cos(j*.6+k*.2)),zz+(1.8*sin(k*.5) if j==12 else 0))
                      for k in range(64) for u,v in [rounded(k*pi/32,.2)]])
    loft('Pojemnik',rings,m,3)
    curve('Obszycie',rings[-1]+[rings[-1][0]],2.6,'lamowka')
    mat.sterta_ubran('Zapas',x,y,z+h*.45,dx*.8,dy*.8,h*.62,C['tk_biala'],int(x+y)%7)
    curve('Uchwyt',[(x+dx+3+9*sin(t*pi),y+34*cos(t*pi),z+h*.62-28*sin(t*pi)) for t in (j/16 for j in range(17))],5,'skora')


def szafka_otwarta(mode):
    cb=D.f['wiszaca']
    (a,b),(z0,z1)=cb['y'],cb['z']
    t,u=cb['plyta'],W+cb['glebokosc']
    for y in (a,b-t):
        panel('Bok szafki',(W,y,z0,u,y+t,z1))
    for z in (z0,z1-t):
        panel('Wieniec szafki',(W,a+t,z,u,b-t,z+t))
    panel('Plecy szafki',(W,a+t,z0+t,W+cb['plecy'],b-t,z1-t),'kaszmir',.4)
    for z in cb['polki']:
        panel('Półka szafki',(W+cb['plecy'],a+t,z,u-5,b-t,z+cb['polka_gr']),'dab_blat')
    # Poziom dolny na rzeczy codzienne, wyżej zapasy.
    z=z0+t+1
    for j in range(4):
        linen(W+182,a+178,z+j*51,262-j*4,262,['tk_bez','tk_biala','szalwia','tk_biala'][j],j+3)
    sloik(W+205,a+402,z)
    for j in range(2):
        bottle(W+190,a+500+j*88,z,203-j*14,('but_biala','but_ziel')[j],('STAIN','SOFT')[j])
    z=cb['polki'][0]+cb['polka_gr']+1
    pojemnik(W+180,a+186,z,132,143,188)
    pojemnik(W+180,a+489,z,132,143,188)
    z=cb['polki'][1]+cb['polka_gr']+1
    splot(W+178,a+190,z,126,142,185)
    for j in range(5):
        linen(W+182,a+486,z+j*51,268-j*3,262,['tk_biala','tk_bez'][j%2],j+11)


def sloik(x,y,z):
    ring=lambda r,q:[(x+r*cos(k*pi/24),y+r*sin(k*pi/24),z+q) for k in range(48)]
    loft('Słój',[ring(r,q) for r,q in [(1,2),(48,2),(52,8),(52,128),(45,142),(45,150)]],'szklo_o',2)
    walec('Pokrywka',(x,y),47,z+149,z+163,C['dab_blat'],seg=48)
    for j in range(26):
        t=j*2.4
        r=12+26*((j*7)%10)/10
        q=z+12+(j%9)*12
        rod('Klamerka',(x+r*cos(t)-9,y+r*sin(t)-22*cos(j),q),(x+r*cos(t)+9,y+r*sin(t)+22*cos(j),q+10),4.5,'dab_blat')


def prowadnica(y,travel):
    """Trzy człony prowadnicy w osi y. Przy wysunięciu 660 człon środkowy w połowie drogi."""
    z=398
    L=D.wysuw['prowadnica'][0]
    x=W+40
    for n,(dx,h,g) in enumerate([(0,76,19),(travel/2,56,13),(travel,36,7)]):
        panel('Prowadnica',(x+dx,y-g/2,z-h/2,x+dx+L,y+g/2,z+h/2),'stal' if n!=1 else 'chrom',1.2)
        for j in range(8):
            walec('Śruba',(x+dx+45+j*80,z),4.5,y-g/2-.8,y+g/2+.8,C['stal_c'],'y',10)


def maszyna(n,x0,y0,x1,y1,h,zp):
    y=(y0+y1)/2
    for px in (x0+43,x1-49):
        for py in (y0+47,y1-47):
            walec('Stopka',(px,py),20,zp,zp+19,C['epdm'])
    top=zp+h
    z=zp+365
    panel('Pokrywa',(x0,y0,top-13,x1+2,y1,top),'agd_biel',3)
    # Jednolity płaszcz, otwór okrągły i rzeczywista wnęka za szkłem.
    def ring(r,d,square=False):
        kat=[j*pi/60 for j in range(120)]
        if not square:
            return [(x1+d,y+r*cos(t),z+r*sin(t)) for t in kat]
        w2,gora,dol=(y1-y0)/2,top-142-z,z-zp-16
        pts=[]
        for t in kat:
            k=min(w2/max(.0001,abs(cos(t))), (gora if sin(t)>0 else dol)/max(.0001,abs(sin(t))))
            pts.append([x1+d,y+k*cos(t),z+k*sin(t)])
        # Najbliższy punkt przesunięty dokładnie w narożnik, bez ścięcia frontu.
        for sy in (-1,1):
            for zz in (gora,-dol):
                naroznik=(y+sy*w2,z+zz)
                i=min(range(120),key=lambda i:math.dist(pts[i][1:],naroznik))
                pts[i][1:]=naroznik
        return pts
    for lo,hi in ((y0,y0+5),(y1-5,y1)):
        panel('Bok '+n,(x0,lo,zp+16,x1-1,hi,top-143),'agd_biel',.6)
        panel('Bok '+n,(x0,lo,top-143,x1-9,hi,top-13),'agd_biel',.6)
    for lo,hi in ((y0-1.2,y0+2),(y1-2,y1+1.2)):
        panel('Przetłoczenie',(x0+58,lo,zp+92,x1-96,hi,top-186),'agd_biel',1)
    panel('Dno '+n,(x0,y0+4,zp+16,x1-4,y1-4,zp+24),'stal_c')
    loft('Front',[ring(0,0,True),ring(212,0)],'agd_biel',flat=True)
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
    panel('Panel',(x1-9,y0,top-142,x1+2,y1,top-14),'agd_biel',2)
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
    # Tył z pokrywą serwisową i króćcami.
    panel('Tył '+n,(x0-1,y0+4,zp+16,x0+4,y1-4,top-13),'din_szafa',1)
    panel('Pokrywa serwisowa',(x0-5,y0+70,zp+120,x0,y1-70,zp+610),'din_szafa',4)
    for py in (y0+85,y1-85):
        for pz in (zp+140,zp+365,zp+590):
            walec('Wkręt',(py,pz),6,x0-8,x0-4,C['stal_c'],'x',12)
    walec('Króciec',(y+170,zp+690),17,x0-30,x0,C['osprzet'],'x',20)
    walec('Spust',(y-150,zp+650),14,x0-26,x0,C['stal_c'],'x',20)


def agd(mode):
    x,a,u,b,_=D.meble['R01']
    cfg=D.f['agd']
    zp=cfg['podest']
    wt=cfg['blat']
    cz=cfg['wysuw']['czolo']
    sh=cfg['polki']
    mid=(a+b)/2
    # Stelaż podestu. Wierzch otwarty, urządzenia stoją na osobnych tacach.
    for y0 in (a,b-18):
        panel('Bok podestu',(x,y0,0,u-cz-1,y0+18,zp-44))
    panel('Środek stelaża',(x,mid-10,0,u-62,mid+10,zp-44),'stal_c')
    panel('Środek stelaża',(u-62,mid-10,99,u-cz-1,mid+10,zp-44),'stal_c')
    panel('Cokół podestu',(u-62,a+18,0,u-44,b-18,97),'stal_c')
    panel('Przekrycie szuflad',(x,a+18,334,u-cz-2,b-18,340),'stal_c')
    panel('Rygiel',(u-cz-32,a+18,300,u-cz-3,b-18,332),'stal_c')
    # Ten sam blat dębowy co nad rozdzielaczem.
    panel('Blat nad AGD',(x,a,wt['gora']-wt['gr'],u,b,wt['gora']),'dab_blat',2)
    panel('Podpora blatu',(x,b-wt['bok'],zp,x+wt['glebokosc_boku'],b,wt['gora']-wt['gr']))
    for k,(n,x0,y0,x1,y1,h) in enumerate(D.agd):
        y=(y0+y1)/2
        l,r=(a,mid) if k==0 else (mid,b)
        panel('Szuflada',(u-22,l+3,99,u,r-3,zp-46))
        curve('Uchwyt',[(u,y-80,350),(u+26,y-80,350),(u+26,y+80,350),(u,y+80,350)],5,'braz')
        dx=D.wysuw['droga'] if n==mode else 0
        for yy in (l+34 if k==0 else l+24,r-24 if k==0 else r-34):
            prowadnica(yy,dx)
        panel('Taca',(x+46+dx,l+46,zp-9,u-cz+dx,r-46,zp-3),'stal')
        for yy in (l+46,r-50):
            panel('Ceownik tacy',(x+46+dx,yy,zp-44,u-cz+dx,yy+4,zp-9),'stal',.6)
        panel('Wierzch tacy',(x+46+dx,l+(20 if k==0 else 3),zp-3,u-76+dx,r-(3 if k==0 else 20),zp),'stal_c',.5)
        panel('Czoło tacy',(u-75+dx,l+1.5,zp-42,u+dx,r-1.5,zp),'dab_blat',2)
        maszyna(n,x0+dx,y0,x1+dx,y1,h,zp)
        if dx:
            leg=u+dx-cfg['wysuw']['podpora_od_krawedzi']
            for yy in (y0+60,y1-60):
                panel('Gniazdo podpory',(leg-24,yy-24,zp-58,leg+24,yy+24,zp-42),'stal_c')
                walec('Podpora',(leg,yy),14,38,zp-58,C['stal'],seg=28)
                walec('Regulacja',(leg,yy),8,12,40,C['stal_c'],seg=20)
                walec('Nakrętka',(leg,yy),15,34,44,C['stal_c'],seg=6)
                walec('Stopa',(leg,yy),30,0,13,C['epdm'],seg=36)
            rod('Stężenie podpór',(leg,y0+60,120),(leg,y1-60,120),7,'stal')
            # Węże i przewód z zapasem na drogę tacy.
            xr=x0+dx
            def luk(name,p0,p1,nizej,rad,col,m=26):
                pts=[]
                for j in range(m+1):
                    t=j/m
                    pts.append(tuple((1-t)*p+t*q for p,q in zip(p0,p1)))
                pts=[(px,py,pz-nizej*4*(j/m)*(1-j/m)) for j,(px,py,pz) in enumerate(pts)]
                curve(name,pts,rad,col)
            if n=='pralka':
                luk('Wąż wody',(xr-28,y+170,zp+690),(W+45,y+238,1080),250,9,'osprzet')
            luk('Odpływ',(xr-24,y-150,zp+650),(W+42,y+215,1010),330,12,'din_kanal')
            luk('Przewód',(xr-4,y+60,zp+110),(W+60,y+20,zp+40),70,4,'epdm')
    for k in ('R00','R08','R07'):
        x0,y0,x1,y1,h=D.meble[k]
        panel('Osłona '+k,(x0,y0+2,0,x1-1,y1,h),'kaszmir',2)
        if k=='R07':
            for zl,zh in [(3,673),(676,1347)]:
                panel('Panel rewizyjny',(x0+2,y0,zl,x1-2,y0+14,zh),'korpus')
    lo,hi=sh[0]-130,sh[-1]+165
    for y in cfg['szyny_y']:
        panel('Szyna',(W,y-11,lo,W+15,y+11,hi),'korpus',1)
        for z in range(lo+16,hi-14,32):
            panel('Perforacja',(W+15,y-2,z,W+16,y+2,z+13),'stal_c',.3)
        for z in sh:
            panel('Podpora',(W+15,y-9,z-15,W+290,y+9,z),'osprzet',1)
            rod('Wspornik',(W+17,y,z-105),(W+250,y,z-10),6,'osprzet')
    for z in sh:
        panel('Półka',(x+15,a+10,z,x+350,b-10,z+25),'dab_blat')
    panel('Pr-LED',(x+300,a+25,sh[0]-6,x+327,b-25,sh[0]),'led_pr',1)
    s1,s2,s3=(z+26 for z in sh)
    for j in range(4):
        linen(x+180,a+310,s1+j*51,346-j*6,271,['tk_bez','tk_biala','szalwia','tk_biala'][j],j)
    pojemnik(x+180,b-330,s1,130,205,178)
    # Środki codzienne na nowym blacie, poza drogą wysuwu.
    for j,(col,title) in enumerate([('but_bursz','LINEN'),('but_biala','COTTON'),('but_bursz','WOOL')]):
        bottle(x+150,b-390+j*89,wt['gora']+1,209-j*12,col,title)
    for j in range(3):
        linen(x+192,b-314,s2+j*51,357,267,['tk_biala','tk_bez','tk_bez'][j],j+2)
    for y in [a+292,a+713]:
        splot(x+185,y,s3,126,173,154)
    przed=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(mat.POLYHAVEN/'potted_plant_04/potted_plant_04_1k.gltf'))
    plants=list(set(bpy.data.objects)-przed)
    bpy.context.view_layer.update()
    corners=[o.matrix_world@Vector(p) for o in plants if o.type=='MESH' for p in o.bound_box]
    if corners:
        ll,ur=[Vector([op(c[k] for c in corners) for k in range(3)]) for op in (min,max)]
        fac=min(.246/(ur.z-ll.z),.31/(ur.x-ll.x))
        shift=Vector((x+180,a+315,s2-1))*MM-fac*Vector(((ll.x+ur.x)/2,(ll.y+ur.y)/2,ll.z))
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
    # Maskownica wokół obudowy zamyka szczeliny do wnętrza szafy.
    sc=D.f['technika']['szafka']
    ya,yb=S+sc['blenda']+sc['bok'],D.f['technika']['przegroda'][1]
    for box4 in [(ya,sc['wieniec'],yb,z-3),(ya,h+3,yb,sc['podzial']-9),(ya,z-3,a-2,h+3),(b+2,z-3,yb,h+3)]:
        panel('Maskownica RPral',(u-40,box4[0],box4[1],u-24,box4[2],box4[3]),'korpus',.8)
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
    'c':('Szafka_i_suszarka',(13560,-6330,1330),(12000,-7080,1190),18.5,'wieczor','detal',-.12,1.01),
    'd':('Serwis_techniki',(13580,-7440,1290),(11920,-7560,1110),18,'dzien','serwis',.12,.93),
    'f':('Pralka_i_suszarka',(13555,-6760,1340),(12050,-5660,1190),20,'wieczor','agd',-.25,.82),
    'g':('Serwis_pralki',(13500,-7560,1500),(12420,-6120,860),19,'dzien','pralka',.30,1.02),
    'h':('Serwis_suszarki',(13500,-7360,1500),(12430,-5700,860),19,'dzien','suszarka',.30,1.02),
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
    if not day or mode in ('serwis','przekroj','wejscie','prasowanie','pralka','suszarka'):
        for i in ('Pr1a','Pr1b'):
            p=D.PUNKTY_EL[i]
            area(i,(p['x'],p['y'],D.H-41),(p['x'],p['y'],0),204,204,(13 if mode=='serwis' else 10 if mode in ('pralka','suszarka') else 6) if day else 21,3550 if day else 3000)
    if mode in ('pralka','suszarka'):
        # Lampa serwisanta we wnęce za wysuniętym urządzeniem, poza projektem oświetlenia.
        y=next((i[2]+i[4])/2 for i in D.agd if i[0]==mode)
        area('Lampa serwisowa',(W+330,y,1290),(W+330,y,450),300,420,3,3600)
    if p:=D.PUNKTY_EL.get('Pr-LED'):          # od P-284 pralnia bez LED
        area('Pr-LED',(p['x'],p['y'],p['z']-11),(p['x']+150,p['y'],p['z']-440),1190,24,3.4 if day else 7,3200)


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
             braz=mat.metal_szczotk('Brąz','866951',.29),wiklina=mat.tkanina_pbr('Wiklina','A98A63',90))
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
    agd(mode)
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
    vs.white_balance_tint=-5 if day else -13
    folder=OUT/str(width)
    folder.mkdir(exist_ok=True,parents=True)
    r.image_settings.file_format='PNG'
    r.filepath=str(folder/f'W6_{key}_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('WYNIK',r.filepath,flush=True)


if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    for key in args[0]:
        render(key,int(args[1]),int(args[2]))
