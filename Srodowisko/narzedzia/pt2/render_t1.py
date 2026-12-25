"""T1 • Blender Cycles. Uruchom po technika_t1.py. Funkcje materiałów i geometrii wg render_garaz.py."""
from pathlib import Path
from math import sin, cos, pi, atan2, radians, hypot, sqrt
import json
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[3]
TMP=ROOT/'Srodowisko/_build/T1'
data=json.loads((TMP/'scene.json').read_text('utf8'))
C,P,B=data['cfg'],data['points'],data['bounds']
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
width, samples = map(int,args[:2] or (1920,140))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
cp = bpy.context.preferences.addons['cycles'].preferences
cp.compute_device_type = 'CUDA'
cp.get_devices()
for dev in cp.devices:
    dev.use = dev.type == 'CUDA'
sc.cycles.device = 'GPU'
sc.cycles.samples = samples
sc.cycles.time_limit = 0
sc.cycles.adaptive_threshold = .01
sc.cycles.adaptive_min_samples = 6
sc.cycles.sample_clamp_indirect = 5
sc.cycles.max_bounces = 7
sc.cycles.diffuse_bounces = 4
sc.cycles.use_denoising = True
sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_percentage = 100
sc.render.resolution_x = width
sc.render.resolution_y = int(width*.75)
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
TAU = pi*2
materials = {}

def rgb(color):
    return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(color))+(1,)

def mat(name, color, rough=.42, metal=0, coat=0, grain=0, light=0):
    m = materials[name] = bpy.data.materials.new(name)
    m.use_nodes = True
    nodes, link = m.node_tree.nodes, m.node_tree.links.new
    b = nodes.get('Principled BSDF').inputs
    b['Base Color'].default_value = rgb(color)
    b['Metallic'].default_value = metal
    b['Roughness'].default_value = rough
    b['Coat Weight'].default_value = coat
    b['Coat Roughness'].default_value = .095
    if light:
        b['Emission Color'].default_value = rgb(color)
        b['Emission Strength'].default_value = light
    if grain:
        coord = nodes.new('ShaderNodeTexCoord').outputs['Object']
        noise = nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = grain
        noise.inputs['Detail'].default_value = 5
        link(coord,noise.inputs[0])
        bump = nodes.new('ShaderNodeBump')
        bump.inputs['Distance'].default_value = .00055
        bump.inputs['Strength'].default_value = .19
        link(noise.outputs[0],bump.inputs['Height'])
        link(bump.outputs[0],b['Normal'])
        ramp = nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = tuple(v*.68 for v in rgb(color))
        ramp.color_ramp.elements[1].color = rgb(color)
        link(noise.outputs[0],ramp.inputs[0])
        value = nodes.new('ShaderNodeMapRange')
        value.inputs['To Min'].default_value = rough-.08
        value.inputs['To Max'].default_value = rough+.09
        link(noise.outputs[0],value.inputs[0])
        link(value.outputs[0],b['Roughness'])
        ao = nodes.new('ShaderNodeAmbientOcclusion')
        ao.samples = 3
        ao.inputs['Distance'].default_value = .13
        mix = nodes.new('ShaderNodeMixRGB')
        mix.inputs[0].default_value = .18
        link(ramp.outputs[0],ao.inputs['Color'])
        link(ramp.outputs[0],mix.inputs[1])
        link(ao.outputs[0],mix.inputs[2])
        link(mix.outputs[0],b['Base Color'])
    return b

mat('plaster','FAFAFA',.75,grain=85)
mat('pu','AEB5BA',.33,coat=.19,grain=195)
mat('graphite','343D42',.38,.22,grain=92)
mat('sage','8A9B97',.56,grain=55)
mat('tile','A6A7A4',.37,grain=6)
mat('steel','CCD0D1',.24,.95,grain=110)['Anisotropic'].default_value = .35
mat('line','272E32',.32,.48,grain=92)
mat('black','14181C',.36)
mat('tyre','232326',.69,grain=122)
mat('white','EBECEB',.28,.14,.12)
mat('grey','63686A',.52)
mat('silver','D2DBDD',.2,.78,.26)
mat('glass','293641',.115,.46,.88)
mat('red','B5241C',.24,.28,.6)
mat('amber','F09726',.36,.15)
mat('green','2D7972',.32,.3,.3)
mat('blue','264B72',.31,.45,.4)
mat('lamp','FFF6E8',light=7)
mat('on','45FDCA',light=2)
mat('lens','9AAAB8',.16,.65,.95)
mat('rubber','0B0D10',.57)
groups = {}
def group(name):
    global col
    col = groups[name] = bpy.data.collections.new(name)
    sc.collection.children.link(col)

def v(p):
    return Vector(p)*.001

def add(name,data,material):
    obj = bpy.data.objects.new(name,data)
    col.objects.link(obj)
    if material:
        data.materials.append(materials[material])
    return obj

def mesh(name,points,faces,material,smooth=False):
    data = bpy.data.meshes.new(name)
    data.from_pydata([v(p) for p in points],[],faces)
    data.update()
    if smooth:
        data.polygons.foreach_set('use_smooth',[True]*len(faces))
    return add(name,data,material)

def box(c,d,m='line',r=1.5,ang=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm,size=1)
    bmesh.ops.scale(bm,vec=v(d),verts=bm.verts[:])
    if r:
        bmesh.ops.bevel(bm,geom=bm.edges[:],offset=min(r,min(d)*.49)*.001,
                        segments=4 if r>5 else 2,affect='EDGES')
    data = bpy.data.meshes.new(m)
    bm.to_mesh(data)
    bm.free()
    o = add(m,data,m)
    o.location = v(c)
    o.rotation_euler.z = ang
    if r>4:
        for f in data.polygons:
            f.use_smooth=True
        o.modifiers.new('Normale','WEIGHTED_NORMAL')
    return o

def pipe(pts,r,m='steel',cycle=False):
    data = bpy.data.curves.new(m,'CURVE')
    data.dimensions = '3D'
    data.bevel_depth = r*.001
    data.bevel_resolution = 5 if r>35 else (2 if r>6 else 1)
    data.use_fill_caps = True
    s = data.splines.new('POLY')
    s.points.add(len(pts)-1)
    for a,p in zip(s.points,pts):
        a.co = (*v(p),1)
    s.use_cyclic_u=cycle
    return add(m,data,m)

def ring(c,r,t,m,axis=0,n=48):
    pts=[]
    for i in range(n):
        a=TAU*i/n
        q=list(c)
        q[(axis+1)%3]+=r*cos(a)
        q[(axis+2)%3]+=r*sin(a)
        pts.append(q)
    return pipe(pts,t,m,True)

def rod(a,b,r,m='steel'):
    return pipe([a,b],r,m)

def disc(c,r,d,m,axis=0):
    a,b=list(c),list(c)
    a[axis]-=d/2
    b[axis]+=d/2
    return rod(a,b,r,m)

def oval(c,d,m):
    bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=.5)
    bmesh.ops.scale(bm,vec=v(d),verts=bm.verts[:])
    me=bpy.data.meshes.new(m)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth=True
    o=add(m,me,m)
    o.location=v(c)
    return o

def label(c,txt,size,m='white',rot=0):
    t=bpy.data.curves.new(txt,'FONT')
    t.body=txt
    t.align_x=t.align_y='CENTER'
    t.size=size*.001
    t.extrude=.0004
    o=add(txt,t,m)
    o.location=v(c)
    o.rotation_euler=(pi/2,0,rot)
    return o


mat('brass','BF935A',.28,.8)
mat('warm','FAF7EF',.47,.05,grain=85)
mat('tile','B9B8B2',.55,grain=72)
mat('dark','23272B',.45,grain=220)
mat('foam','35383C',.71,grain=290)
mat('duct','C6CAC7',.56,grain=38)
mat('plum','805056')
mat('grid','80807E')
mat('sky','7AA6C5')
mat('white','F4F4EF',.30,.12,.17,grain=175)

def block(a,b,z,c,d,Z,m='white',r=1):
    return box(((a+c)/2,(b+d)/2,(z+Z)/2),(c-a,d-b,Z-z),m,r)

def tag(x,y,z,t,h=26,m='white',side=0):
    label((x,y,z),t,h,m,side*pi/2)

def elbow(path,r,m):
    pts=[Vector(path[0])]
    for a,b,c in zip(path,path[1:],path[2:]):
        p,q,t=map(Vector,(a,b,c))
        radius=min(1.7*r,(p-q).length*.42,(t-q).length*.42)
        s=q+(p-q).normalized()*radius
        u=q+(t-q).normalized()*radius
        pts.extend([s*(1-i/8)**2+2*q*(i/8)*(1-i/8)+u*(i/8)**2 for i in range(9)])
    pipe([*pts,path[-1]],r,m)

def shell():
    group('01  Konstrukcja i podłoga')
    block(100,-9425,-60,3585,-7000,-4,'grid')
    for i in range(6):
        for j in range(5):
            x=135+600*i
            y=-9425+600*j
            if x<2485 or j:
                block(x+1.5,y+1.5,-4,min(3585,x+598.5),min(-7015,y+598.5),0,'tile',1)
    for x,y,X,Y in data['walls']:
        block(x,y,0,X,Y,2800,'plaster')
        block(x-7,y-7,0,X+7,Y+7,100,'tile')
    block(770,-7015,2080,1690,-6660,2800,'plaster')
    block(2500,-8560,2600,3585,-8320,2800,'plaster')
    for x in [799,1661]:
        box((x,-6980,1036),(74,116,2072),'grey',5)
        box((x,-7032,1036),(91,20,2072),'white',3)
    box((1230,-7000,2061),(975,90,64),'white')
    block(135,-9425,2800,3585,-7015,2900,'plaster')
    x,y=data['wp']['xy']
    box((x,y,1),(148,148,4),'steel')
    for i in range(11):box((x-55+i*11,y,3),(4,115,2),'black')
    for k in ('PG1','PG2'):
        x,y,z=P[k][2:5]
        a=pi/2 if k=='PG1' else 0
        box((x,y,z-26),(1200,91,52),'grey',12,a)
        box((x,y,z-62),(1185,83,42),'lamp',16,a)
        for t in [-551,-322,322,551]:
            box((x+t*cos(a),y+t*sin(a),z-45),(11,97,48),'steel',1,a)
        light=bpy.data.lights.new(k,'AREA')
        light.energy=48
        light.shape='RECTANGLE'
        light.size=1.18
        light.size_y=.083
        light.color=(1,.90,.80)
        o=add(k,light,None)
        o.location=v((x,y,z-92))
        o.rotation_euler.z=a
    for k in ('DET02','CZ5','W-114','TR-114'):
        x,y=data['ventilation']['xy'] if k=='W-114' else C['trasy']['TR-114'][2][-1] if k=='TR-114' else P[k][2:4]
        r={'CZ5':43,'DET02':57,'W-114':97,'TR-114':68}[k]
        for j,m in enumerate(['white','dark','white']):
            disc((x,y,2793-j*10),r-4*j,10,m,2)
        if k=='CZ5':oval((x,y,2774),(54,54,43),'white')
    group('D3')
    box((1230,-6980,1025),(810,60,2050),'warm',5)
    box((1230,-7012,1025),(754,4,1980),'white',2)
    for z in [270,990,1790]:disc((835,-7020,z),13,110,'steel',2)
    for z in [959,1050]:disc((1540,-7023,z),27,21,'steel',1)
    elbow([(1540,-7020,1050),(1540,-7090,1050),(1420,-7090,1050)],11,'steel')
    box((1440,-7070,1980),(250,62,47),'steel')
    group('Drzwi otwarte')
    box((825,-7390,1025),(56,810,2050),'warm',5)
    disc((853,-7690,1050),24,21,'steel')
    elbow([(860,-7690,1050),(907,-7690,1050),(907,-7580,1050)],11,'steel')

def west():
    group('02  Strefa sucha')
    a,b,c,d,z,Z=B['RG']
    block(a,b,z,c-58,d,Z,'duct',4)
    for y in [b+18,(b+d)/2,d-18]:
        box((c-37,y,1220),(61,28,2240),'white',3)
    for y in [b+299,d-299]:
        box((c-23,y,138),(47,569,250),'white')
        tag(c+2,y,141,'PE   /   GSU' if y<b+600 else '24 V   /   DC UPS',21,'line',1)
    for i,(tagid,codes,name,n,free) in enumerate(data['din']):
        y=b+84+600*(i//14)
        z=C['osie_od_dolu'][tagid[0]][13-i%14]
        box((c-36,y+216,z),(45,551,122),'white',2)
        box((c-13,y+216,z),(8,436,61),'black')
        tag(c-7,y-28,z,tagid,15,'line',1)
        if tagid.startswith('B') and tagid not in ('B01','B02'):
            n1=12 if 'IO' in name else 7
            box((c-4,y+n1*9,z),(23,18*n1-2,102),'graphite',3)
            for s in [-39,39]:
                box((c+8,y+n1*9,z+s),(12,18*n1-6,17),'green')
                for t in range(n1*2):
                    disc((c+15,y+4.5+9*t,z+s),2.6,3,'steel')
            tag(c+10,y+n1*9,z,'boneIO' if 'IO' in name or 'PWM' in name else 'LZ2' if tagid=='B14' else 'SELV',19,'white',1)
            for t in range(5):disc((c+10,y+8,z-17+t*8),1.6,3,'on')
        else:n1=0
        for j in range(n1,n):
            u=y+9+18*j
            box((c-5,u,z),(22,17.4,64),'warm',.9)
            box((c+7,u,z+1),(11,14,14),'line',1)
            box((c+14,u,z+7),(12,13,6),'blue' if j%5 else 'red')
            box((c+6.6,u,z-19),(2,13,4),'grey')
        for j in range(free):
            box((c-5,y+9+18*(j+n),z),(20,17.5,64),'duct')
        box((c-11,y+210,z-46),(7,415,19),'white')
        tag(c-6,y+210,z-46,codes,13,'line',1)
    a,b,c,d,z,Z=B['SATEL']
    for y in [b+15,d-15]:
        box((c-120,y,1175),(36,24,2350),'steel')
    for z,t in [(380,'I/O    |    INT-E'),(1500,'SATEL    |    INTEGRA'),(1930,'KD    |    ENTRY')]:
        block(c-124,b,z,c-12,d,z+405,'white',4)
        block(c-12,b+3,z+3,c,d-3,z+402,'warm',3)
        tag(c+1,-8405,z+318,t,18,'grey',1)
        disc((c+3,b+32,z+182),10,8,'steel')
    box((c-70,-8405,1130),(128,320,660),'pu')
    for k in ['GN32','MAN02','Ł-T1']:
        x,y,z=P[k][2:5]
        box((x,y,z),(46,162 if k=='MAN02' else 85,91),'white',6)
        if k=='MAN02':
            box((x+24,y,z),(5,151,78),'glass',4)
            tag(x+28,y,z,'SATEL',19,'on',1)
        if k=='GN32':disc((x+23,y,z),26,5,'grey')
    a,b,c,d,z,Z=B['RACK']
    block(a,b,0,c,d,z,'dark')
    block(a,b,z,c-88,d,Z,'line',5)
    for y in [b+28,d-28]:box((c-45,y,(z+Z)/2),(90,56,Z-z),'graphite',2)
    for u,n,t,depth in C['rack_u']:
        y=(b+d)/2
        q=290+(u-1+n/2)*44.45
        c=B['RACK'][2]-(12 if u<=4 else 62)
        box((c-63,y,q),(50,481,n*44.45-2),'silver' if u in (7,23,26) else 'graphite',2)
        tag(c-36,y+150,q,t.split(' ')[0],10,'black' if u in (7,23,26) else 'white',1)
        if u in (22,23,25,26,28):
            for i in range(24):
                for v0 in ([q+8,q-8] if u in (23,26) else [q]):
                    yy=y-205+i*14
                    box((c-36,yy,v0),(6,12,12),'black')
                    if (i+u)%5:disc((c-32,yy,v0+5),1.25,2,'on')
            if u in (22,25):
                for i in range(21):
                    yy=y-205+i*14
                    elbow([(c-34,yy,q),(c+12,yy,q),(c+12,yy,q+39),(c-34,yy,q+39)],2.5,'sky' if i%4 else 'amber')
        elif u in (7,9):
            for i in (range(4) if u==9 else (0,1)):
                yy=y-172+114*i
                box((c-31,yy,q),(13,110,37),'dark',2)
                box((c-23,yy,q-5),(7,88,10),'grey')
                disc((c-21,yy+48,q+9),2.2,2,'on')
        elif u in (12,14,16):
            box((c-37,y,q),(56,217,64),'silver',6)
            disc((c-8,y+65,q),20,12,'steel')
            disc((c+1,y-79,q),2,3,'on')
            tag(c-7,y-10,q,'STREFA '+str((u-10)//2),14,'dark',1)
        else:
            for i in range(27):box((c-36,y-191+i*6,q),(3,3,22),'black')
            disc((c-36,y+189,q),3,3,'on')
    for y in [-7390,-7650,-8050,-8770]:
        for i in range(10):
            elbow([(295+18*i,y,2700),(295+18*i,y,2560),(390+18*i,y,2470),(390+18*i,y,2210)],7,'grey' if i%2 else 'dark')

def hydro():
    group('03  Zrodlo ciepla')
    a,b,c,d,z,Z=B['PC']
    y=(b+d)/2
    for xx in (a+66,c-66):
        for yy in (b+70,d-70):disc((xx,yy,35),25,70,'black',2)
    block(a+27,b+20,50,c,d-20,155,'dark',4)
    block(a+26,b,98,c,d,Z,'duct',8)
    block(a,b,100,a+33,d,Z-202,'white',5)
    block(a+1,b,Z-201,a+33,d,Z,'glass',5)
    block(a-2,y-87,Z-159,a+5,y+87,Z-41,'black',3)
    tag(a-4,y,1424,'21.0   /   52.0',20,'on',-1)
    tag(a-4,y,1375,'HEAT       DHW',11,'white',-1)
    tag(a-3,y,1220,'NIBE',30,'grey',-1)
    for k in ['BUF','ZAS']:
        a,b,c,d,z,Z=B[k]
        x=(a+c)*.5
        y=(b+d)*.5
        r=(c-a)*.5
        disc((x,y,(z+Z)/2),r-1,Z-z-40,'warm',2)
        for q in (z+20,Z-20):
            disc((x,y,q),r-6,32,'graphite',2)
            ring((x,y,q),r-9,9,'steel',2)
        for q in (z+108,Z-108):ring((x,y,q),r-1,4,'silver',2)
        if k=='ZAS':
            ring((a+2,y,430),103,16,'steel',0)
            disc((a,y,430),95,19,'white')
            box((a-5,y,1280),(20,169,66),'graphite',6)
            tag(a-16,y,1280,'CWU    400 l',19,'white',-1)
            for i in range(6):
                u=2*pi*i/6
                disc((a-5,y+103*cos(u),430+103*sin(u)),6,11,'black')
            for n in ('ZAS-1','ZAS-2','W-C','CW-Z','CYR-Z'):
                u,v,h=C['podejscia'][n][2][-1]
                disc((u,v,h+13),28,32,'brass',2)
        else:
            box((x,b-2,2190),(150,18,55),'line',3)
            tag(x,b-13,2190,'BT    100 L',18)
            for xx in [1770,2250]:
                box((xx,-7055,2150),(30,70,1140),'steel')
                for zz in (1680,2610):box((xx,-7210,zz),(35,333,27),'steel')
    a,b,c,d,z,Z=B['ZM']
    x=(a+c)/2
    block(a,b,8,c,d,Z-105,'white',19)
    block(a,b,Z-105,c,d,Z-69,'dark',7)
    block(a,b,Z-68,c,d,Z,'graphite',8)
    box((x,b-2,Z-140),(226,39,86),'glass',7)
    tag(x,b-24,Z-140,'SOFT   /   35',23,'on')
    a,b,c,d,z,Z=B['CO01']
    block(a,d-22,z,c,d,Z,'duct')
    for xx in [a+8,c-8]:box((xx,b+50,(z+Z)/2),(16,100,Z-z),'white')
    for zz in [z+7,Z-7]:box(((a+c)/2,b+50,zz),(648,100,14),'white')
    for zz,m in [(532,'blue'),(764,'red')]:
        rod((a+51,b+53,zz),(c-36,b+53,zz),19,'steel')
        disc((a+52,b+53,zz),27,58,'brass')
        box((a+50,b+20,zz+18),(67,18,17),m)
        disc((c-49,b+53,zz+20),12,84,'brass',2)
    for i in range(6):
        x=2300+55*i
        for j in [0,1]:
            q=532+232*j
            xx=x+j*23
            yy=b+20+j*38
            rod((xx,yy,0),(xx,yy,q),9,'white')
            disc((xx,yy,188),14,346,'blue' if not j else 'red',2)
            disc((xx,yy,q-34),14,31,'brass',2)
            disc((xx,b+56,q+49),16 if j else 19,60,'red' if j else 'white',2)
            if j:disc((xx,b+56,q+77),10,42,'silver',2)
            else:disc((xx,b+56,q+72),20,7,'blue',2)
    for k in ['LS01','P1','HX','CYR']:
        a,b,c,d,z,Z=B[k]
        if k in ('LS01','P1'):
            block(a,b+35,z,c,d,Z,'white' if k=='LS01' else 'duct',9)
            if k=='LS01':
                tag((a+c)/2,b+32,Z-62,'LS01    /    24 V',26,'black')
                for i in range(8):
                    disc((a+48+i*46,b+30,z+57),5,12,'on',1)
                for i in range(6):
                    elbow([(a+25+27*i,b+60,z),(a+28+27*i,b+60,956),(2320+i*55,b+56,910)],4,'grey')
            else:
                for i in range(2):
                    xx=a+88+i*161
                    disc((xx,b+80,(z+Z)/2),29,Z-z,'foam',2)
                    disc((xx,b+45,(z+Z)/2),64,122,'red' if i else 'graphite',1)
                    disc((xx,b-22,(z+Z)/2),48,18,'black',1)
                    tag(xx,b-33,1978,'AUTO',16,'on')
        else:
            block(a+38,b,z,c,d,Z,'foam',22)
            box((a+26,(b+d)/2,(Z+z)/2),(36,195,132),'line',7)
            tag(a+5,(b+d)/2,(Z+z)/2,k,32,'white',-1)
            for yy in (b+62,d-62):
                disc((a+100,yy,z-77),21,170,'brass',2)
                disc((a+100,yy,z-86),31,56,'steel',2)
                box((a+64,yy,z-82),(20,17,80),'red' if yy==b+62 else 'blue')
    for k,col in [('NW-W','white'),('NW-CO','red'),('NW-DZ','green')]:
        a,b,c,d,z,Z=B[k]
        x=(a+c)*.5
        y=(b+d)*.5
        if k=='NW-DZ':
            block(a,b,z,c,d,z+28,'steel',5)
            for u in (-129,129):
                for v0 in (-89,89):box((x+u,y+v0,z+106),(21,33,155),'steel')
                box((x+u,-9402,z+210),(31,16,400),'steel')
                rod((x+u,-9360,z+38),(x+u,y,z+38),14)
            disc((x,y,z+302),206,159,'duct',2)
            for z0 in (z+211,z+390):oval((x,y,z0),(414,414,212),'duct')
            ring((x,y,z+302),206,5,'silver',2)
            box((x,d+3,z+292),(146,19,64),'line',3)
            tag(x,d+14,z+292,'S    /    50 L',18,'white',2)

            continue
        disc((x,y,z+280),139,319,col,2)
        for q in (z+120,Z-120):oval((x,y,q),(278,278,162),col)
        ring((x,y,z+280),139,6,'steel',2)
        disc((x,y,z+20),19,70,'brass',2)
        back=(x,-7015,z+280) if k=='NW-CO' else (x,-9425,z+280) if k=='NW-DZ' else (3585,y,z+280)
        rod((x,y,z+280),back,18,'steel')



    for k,(z,w,path) in C['trasy'].items():
        if z>2800 or z<0:continue
        if k.startswith('T01'):
            for (x,y),(X,Y) in zip(path,path[1:]):
                box(((x+X)/2,(y+Y)/2,z),(abs(x-X)+w,abs(y-Y)+w,78),'steel',2)
        else:
            m='foam' if k.startswith(('DZ','P1','CO','BUF')) else 'duct'
            elbow(data['skr'] if k=='SKR' else [(x,y,z) for x,y in path],w/2,m)
    group('Piony i podparcia')
    for link_id,(k,dest,path) in C['podejscia'].items():
        w=C['trasy'][k][1]*.5
        m='foam' if k.startswith(('CO','P1','DZ','BUF')) else 'duct'
        elbow(path,w,m)
        if link_id.startswith('XL'):
            x,y,_=path[0]
            disc((x,y,1545),w+2,24,'steel',2)
        for a,b in zip(path,path[1:]):
            if a[:2]!=b[:2] or abs(a[2]-b[2])<540:continue
            x,y=a[:2]
            for z in range(min(a[2],b[2])+234,max(a[2],b[2])-70,745):
                pts=[(x,-7015,z),(x,-9425,z),(3585,y,z),(2485,y,z)]
                q=min(pts[:3+(y<-8825)],key=lambda p:(p[0]-x)**2+(p[1]-y)**2)
                if (q[0]-x)**2+(q[1]-y)**2<630**2:
                    rod(q,(x,y,z),7,'steel')
                    disc((x,y,z),w+2,17,'steel',2)
    for k in ('DZ1','DZ2','CO-Z','CO-P','BUF-Z','P1-Z','P1-P','ZW','ZM-W','SKR'):
        z,w,trace=C['trasy'][k]
        for (x,y),(X,Y) in zip(trace,trace[1:]):
            if hypot(x-X,y-Y)<600:continue
            u,t=(x+X)/2,(y+Y)/2
            rod((u,t,z),(u,t,2800),5,'steel')
            disc((u,t,z),w*.5+3,19,'steel',0 if y==Y else 1)

def south():
    group('04  Kolektor i przylacze')
    for i,(x,y) in enumerate(data['sleeves']):
        z=540+(i%2)*237
        disc((x,y,z/2),30,z,'foam',2)
        disc((x,y,39),43,75,'black',2)
        for q in (277,z-95):disc((x,y,q),33,49,'brass',2)
        disc((x,y+40,z-110),16,52,'steel',1)
        box((x,y+68,z-115),(64,19,19),'red' if i%2 else 'blue',4)
        tag(x,y+34,172,'S'+str(1+i//2),21,'white',2)
    for z in (540,777):
        disc((1300,-9330,z),44,597,'foam')
        for x in (1030,1290,1560):disc((x,-9330,z),48,22,'steel')
    for x in (1310,1560):
        for z in (540,777,1200,1600):
            rod((x,-9420,z),(x,-9330,z),14,'steel')
        if x==1310:elbow([(x,-9330,1200),(x,-9330,1170),(x,-9240,1170),(x,-9240,1130)],15,'brass')
    for x in (1170,1350,1510):
        disc((x,-9330,1400),23,408,'brass',2)
        disc((x,-9266,1440),50,73,'steel',1)
        disc((x,-9225,1440),44,12,'white',1)
        rod((x,-9217,1440),(x-14,-9217,1463),3,'black')
        box((x,-9270,1240),(77,24,17),'red')
    for z in (1200,1600):disc((1350,-9330,z),19,458,'steel')
    a,b,c,d,z,Z=B['AC-T']
    block(a,b,z,c,d,Z,'white',26)
    block(a+40,d-6,z+30,c-40,d+5,z+90,'grey',5)
    for h in (47,67):box(((a+c)/2,d+15,z+h),(760,30,4),'white')
    tag(a+154,d+3,z+229,'AC   /   TECH',23,'grey',2)
    disc((2390,-8900,284),23,568,'steel',2)
    elbow([(2390,-8900,545),(2390,-9340,545),(2390,-9340,1330),(2390,-9070,1330),(2390,-9070,1460),
           (2380,-8900,1460)],21,'brass')
    for z,m in [(302,'red'),(755,'blue'),(1004,'grey'),(1280,'black')]:
        x,y=2390,-9340 if z>302 else -8900
        disc((x,y,z),39,96,'steel',2)
        box((x-56,y,z),(48,104,54),m,7)
    for y in (-9020,-9180):
        disc((2350,y,545),65,98,'steel')
        disc((2299,y,545),56,13,'white')
        tag(2291,y,545,'01352',22,'black',-1)
    disc((2380,-9180,358),44,245,'blue',2)
    tag(2333,-9180,345,'FILTER',16,'white',-1)
    for k in ['ZA06','ZA08']:
        x,y=P[k][2:4]
        disc((x,y,10),34,20,'warm',2)
    group('Osłony i sygnalizacja tac')
    a,b,c,d,z,Z=B['OD']
    block(a,b,z,c,d,Z,'duct',8)
    block(a+2,d-9,z+38,c-2,d+1,Z-38,'line',4)
    for k in ['TD','OC']:
        a,b,c,d,z,Z=B[k]
        block(a,b,z,c,d,z+7,'steel',3)
        for xx in (a+3,c-3):block(xx-3,b,z+5,xx+3,d,Z,'steel',2)
        for yy in (b+3,d-3):block(a,yy-3,z+5,c,yy+3,Z,'steel',2)
        if k=='OC':
            box(((a+c)/2,b,z+13),(c-a-10,15,20),'line',7)
            box(((a+c)/2,b-7,z+13),(c-a-32,3,7),'amber',1)
        disc((a+32,b+29,z+12),17,10,'black',2)
    for k in ['GN30','GN31','W5','PC-AUT']:
        x,y,z=P[k][2:5]
        if k=='W5':
            box((x,-7065,z),(160,100,210),'white',6)
            box((x,-7115,z),(123,9,123),'amber',4)
            disc((x,-7130,z),42,25,'red',1)
            box((x,-7151,z),(17,18,81),'red',5)
            tag(x,-7117,z+81,'W5    /    PC',17,'line')
            continue
        n=2 if k=='GN31' else 1
        box((x,-7045,z),(85*n,58,120 if k=='PC-AUT' else 93),'white',3)
        for ix in range(n):
            u=x+85*(ix-(n-1)/2)
            box((u,-7082,z),(76,26,76),'grey',5)
            tag(u,-7097,z,k,13,'white')

shell()
west()
hydro()
south()
group('Przekroj')
mat('cut_wall','627072',light=.85)
mat('cut_dark','263845',light=.85)
mat('cut_pale','9DBBB4',light=.78)
mat('cut_ink','123335',light=.74)
mat('cut_paper','E7EDE9',light=1.15)
for x,y,X,Y in data['walls']:
    block(x,y,1620,X,Y,1623,'cut_wall',0)
for k,name in [('RACK','RACK   /   42 U'),('RG','RG   /   672 M'),('SATEL','SAT')]:
    a,b,c,d,_,_=B[k]
    block(a,b,1620,c,d,1622,'cut_dark',0)
    for i in range(2 if k=='RG' else 1):
        cy=b+300+i*600 if k=='RG' else .5*(b+d)
        box(((a+c)/2,cy,1622.5),(c-a-16,584 if k=='RG' else d-b-16,1),'cut_pale' if k!='RACK' else 'cut_ink',0)
        t=label(((a+c)/2,cy,1624),('A' if not i else 'B')+'   /   336 M' if k=='RG' else name,59 if k!='SATEL' else 48,'cut_ink' if k!='RACK' else 'cut_paper')
        t.rotation_euler=(0,0,pi/2)
block(798,-7795,1620,854,-6985,1622,'cut_pale',0)
sc.world=bpy.data.worlds.new('Wnetrze')
sc.world.color=(.02,.02,.02)
sc.view_settings.exposure=-.25
cam=bpy.data.cameras.new('T1')
sc.camera=o=add('Punkt obserwacji',cam,None)
cam.clip_start=.025
views={'A':((1250,-7160,1510),(1780,-8850,1510),18,-.12),
       'B':((2670,-8180,1460),(425,-8120,1460),19,-.059),
       'C':((1080,-8550,1450),(3090,-7660,1450),19,-.08),
       'D':((1560,-7290,1400),(1700,-9430,1400),19,-.038),
       'E':((2290,-8700,1270),(2220,-7050,1270),21,-.055),
       'F':((1800,-8170,7500),(1800,-8170,0),25,0)}
for key in args[2:] or views:
    eye,target,cam.lens,cam.shift_y=views[key]
    groups['D3'].hide_render=key in ('A','F')
    groups['Drzwi otwarte'].hide_render=key not in ('A','F')
    groups['Przekroj'].hide_render=key!='F'
    cam.type='ORTHO' if key=='F' else 'PERSP'
    cam.ortho_scale=4.5
    cam.clip_start=5.875 if key=='F' else .025
    sc.render.film_transparent=key=='F'
    sc.render.image_settings.color_mode='RGBA' if key=='F' else 'RGB'
    o.location=v(eye)
    o.rotation_euler=(v(target)-v(eye)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(TMP/(key+str(width)+'.png'))
    bpy.ops.render.render(write_still=True)
