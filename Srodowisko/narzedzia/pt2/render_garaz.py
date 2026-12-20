"""G3. Blender 5.2 -b --factory-startup -P render_garaz.py -- [szerokość próbki kadry...].
Wcześniej scal_dom.py --model oraz garaz_g3.py. Wszystkie odległości w mm.
"""
from pathlib import Path
from math import sin, cos, pi, atan2, radians, hypot, sqrt
import json
import sys
import bpy
import bmesh
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[3]
TMP = ROOT / 'Srodowisko/_build/G3'
OUT = ROOT / '02_Kondygnacje/01_Parter/1.15_Garaz/02_wnetrze/G3'
OUT.mkdir(exist_ok=True)
LIB = ROOT / 'Srodowisko/biblioteka/zewnetrzne/polyhaven'
D = json.loads((ROOT/'Srodowisko/_build/parter/Model_PT02.json').read_text('utf8'))
M, P = D['meble'], D['punkty']
G = json.loads((TMP/'garaz.json').read_text('utf8'))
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
sc.cycles.time_limit = 58 if width>=1920 else 12
sc.cycles.adaptive_threshold = .035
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
sc.render.resolution_y = int(width*.67)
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
        if name == 'oak':
            for key,slot in [('diff','Base Color'),('rough','Roughness'),('nor_gl','Normal')]:
                t = nodes.new('ShaderNodeTexImage')
                t.image = bpy.data.images.load(str(LIB/'oak_veneer_01'/f'oak_veneer_01_{key}_2k.jpg'))
                if key != 'diff':
                    t.image.colorspace_settings.name = 'Non-Color'
                t.projection = 'BOX'
                link(coord,t.inputs[0])
                if key == 'nor_gl':
                    nm = nodes.new('ShaderNodeNormalMap')
                    nm.inputs['Strength'].default_value = .18
                    link(t.outputs[0],nm.inputs['Color'])
                    link(nm.outputs[0],b[slot])
                else:
                    link(t.outputs[0],b[slot])
    return b

mat('plaster','FAFAFA',.75,grain=85)
mat('pu','AEB5BA',.33,coat=.19,grain=195)
mat('graphite','343D42',.38,.22,grain=92)
mat('sage','8A9B97',.56,grain=55)
mat('tile','A6A7A4',.37,grain=6)
mat('oak','B59869',grain=8)
mat('steel','CCD0D1',.24,.95,grain=110)['Anisotropic'].default_value = .35
mat('line','272E32',.32,.48,grain=92)
mat('black','14181C',.36)
mat('tyre','232326',.69,grain=122)
mat('white','EBECEB',.28,.14,.12)
mat('grey','63686A',.52)
mat('silver','D2DBDD',.2,.78,.26)
mat('glass','293641',.115,.46,.88)
mat('auto_szklo','344354',.15,.22,.52)
nt=materials['auto_szklo'].node_tree
mix=nt.nodes.new('ShaderNodeMixShader')
mix.inputs[0].default_value=.50
nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mix.inputs[1])
nt.links.new(nt.nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
nt.links.new(mix.outputs[0],nt.nodes['Material Output'].inputs[0])
mat('pane','E9F6FF',.035)['Transmission Weight'].default_value = .96
mat('red','B5241C',.24,.28,.6)
mat('amber','F09726',.36,.15)
mat('green','2D7972',.32,.3,.3)
mat('blue','264B72',.31,.45,.4)
mat('lamp','FFF6E8',light=7)
mat('on','45FDCA',light=2)
mat('lens','9AAAB8',.16,.65,.95)
mat('rubber','0B0D10',.57)
mat('grass','46613E',grain=100)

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

def loft(rows,m,smooth=True):
    n=len(rows[0])
    faces=[]
    for i in range(len(rows)-1):
        for j in range(n):
            a=i*n+j
            b=i*n+(j+1)%n
            faces.append((a,a+n,b+n,b))
    faces.extend([tuple(range(n)),tuple(reversed(range(n*(len(rows)-1),n*len(rows))))])
    return mesh(m,sum(rows,[]),faces,m,smooth)

def patch(points,m,edge=0):
    mesh(m,points,[(0,i,i+1) for i in range(1,len(points)-1)],m)
    if edge:
        pipe(points,edge,'black',True)

def wheel(x,y,z,sign,r):
    for d,rad in [(-53,r-48),(0,r-42),(53,r-48)]:
        ring((x+d,y,z),rad,43,'tyre',n=72)
    disc((x,y,z),r-46,175,'rubber')
    x+=sign*92
    for radius,t,m in [(r-17,2,'black'),(r-40,2,'tyre'),(207,9,'silver'),(193,7,'line')]:
        ring((x,y,z),radius,t,m,n=72)
    disc((x,y,z),175,5,'line')
    disc((x+sign*3,y,z),142,5,'steel')
    box((x+sign*7,y+117,z),(20,58,120),'grey',8)
    for i in range(5):
        a=i*TAU/5
        for s in [-1,1]:
            q=box((x+sign*15,y+118*cos(a+s*.13),z+118*sin(a+s*.13)),(22,182,32),'silver',8)
            q.rotation_euler.x=a+s*.23
        disc((x+sign*31,y+38*cos(a),z+38*sin(a)),7,6,'black')
    disc((x+sign*12,y,z),56,34,'silver')
    disc((x+sign*31,y,z),26,5,'line')

def car(key):
    vw=key=='AUTO-A'
    group(key)
    a=M[key]
    spec=G['auta'][key]
    mat(key,spec['kolor'],.235,.60,.68)
    cx,fy=a[2]+a[4]/2,a[3]+a[5]
    w,L=spec['szer_nadwozia']/2,a[5]
    radius=315 if vw else 300
    ax=885 if vw else 815
    rear=ax+spec['rozstaw_osi']
    def p(x,y,z):
        return (cx+x,fy-y,z)
    # Przekroje karoserii od przedniego do tylnego zderzaka.
    belt=955 if vw else 880
    roof=a[6]-(40 if vw else 0)
    sections=[(0,.60,736),(28,.825,755),(85,.93,786),(145,.975,801),
              (310,.996,821),(900,1,belt-30),(1220,1,belt),(2700,1,belt+35),
              (rear,1,belt+62),(L-350,.997,belt+70),(L-130,.986,belt+55),
              (L-45,.94,belt+35),(L-8,.85,belt+14),(L,.76,belt-20)]
    def interp(y):
        for (u,l,h),(b,k,g) in zip(sections,sections[1:]):
            if u<=y<=b:
                f=(y-u)/(b-u)
                return (w*(l+(k-l)*f),h+f*(g-h))
    cuts=set(q[0] for q in sections)
    for center in (ax,rear):
        for j in range(-18,19):
            cuts.add(center+(radius+42)*sin(j*pi/36))
    rows=[]
    for y in sorted(cuts):
        b,h=interp(y)
        dist=min(abs(y-ax),abs(y-rear))
        arch=radius+42
        base=radius+sqrt(max(0,arch**2-dist**2)) if dist<=arch+.01 else 154
        side=[(0,h+32),(.55*b,h+22),(.84*b,h+6),(.958*b,h-20),
              (.99*b,h-68),(b,h-96),(.994*b,max(base+18,h-128)),
              (b,base+12),(.968*b,base),(.76*b,base-3)]
        rows.append([p(x,y,z) for x,z in side]+[p(-x,y,z) for x,z in side[:0:-1]])
    loft(rows,key)
    box(p(0,L/2,372),(2*w-480,L-200,402),'black',80)
    for s in (-1,1):
        for y in (ax,rear):
            wheel(*p(s*(w-110),y,radius),s,radius)
            pts=[p(s*(w-8),y+(radius+42)*cos(j*pi/48),radius+(radius+42)*sin(j*pi/48)) for j in range(49)]
            pipe(pts,6,'black')
        box(p(s*(w-18),(ax+rear)/2,168),(45,rear-ax-560,64),key,20)
    # Przeszklona kabina, bark, słupki, relingi i rozdzielenie drzwi.
    front=1090 if vw else 1180
    top=1910 if vw else 2070
    back=L-75 if vw else L-630
    end=L-325 if vw else L-1420
    def roofz(y):
        if y<top:
            return belt+35+(roof-belt-95)*(y-front)/(top-front)
        if y>end:
            return roof-54-(roof-belt-149)*(y-end)/(back-end)
        return roof-60+6*(y-top)/(end-top)+25*sin(pi*(y-top)/(end-top))
    def sill(y):
        return belt+(y-1200)*.023
    def side_x(y,z):
        return w-41-(z-sill(y))*.196
    rows=[]
    for y in (front,front+65,top-110,top,top+180,(top+end)/2,end-140,end,end+100,back-80,back):
        z=roofz(y)
        b=side_x(y,z)
        rows.append([p(x,y,h) for x,h in [(-w+35,sill(y)-48),(-b,z),(-b+55,z+31),
                   (0,z+43),(b-55,z+31),(b,z),(w-35,sill(y)-48)]])
    loft(rows,'auto_szklo')
    # Wnętrze widoczne przez szyby
    box(p(0,2270,belt+36),(w*1.77,2100,61),'black',28)
    box(p(0,top+45,roof-155),(240,58,87),'line',21)
    rod(p(0,top+45,roof-135),p(0,top+65,roof-29),18,'black')
    ring(p(-420,1740,belt+62),180,19,'tyre',1)
    for s in (-1,1):
        for yy in (2160,3070):
            box(p(s*417,yy,belt+103),(464,174,327),'tyre',80).rotation_euler.x=.2
            box(p(s*417,yy+40,belt+346),(247,144,177),'grey',62)
            for u in (-64,64):
                rod(p(s*417+u,yy,belt+220),p(s*417+u,yy+40,belt+330),9)
    pipe([p(x,front+115,belt+147-abs(x)*.04) for x in (-744,-500,0,500,744)],25,'black')
    box(p(0,(top+end)/2,roof-11),(2*w-375,end-top+100,58),key,24)
    for s in (-1,1):
        def side(y,z,off=0):
            return p(s*(side_x(y,z)+off),y,z)
        contour=[(front,sill(front)),(top-112,roofz(top-112)),(top,roofz(top)),(top+220,roof-46),
                 (end-140,roof-42),(end,roofz(end)),(back,sill(back)+36)]
        pipe([side(y,z) for y,z in contour],33,key)
        pipe([side(y,sill(y)+12,9) for y in [front,top,end,back]],12,'silver')
        for y,t,m in [(2420,48,'black'),(3420 if vw else 3210,52 if vw else 88,key)]:
            pipe([side(y,sill(y)),side(y,roofz(y))],t,m)
        for y in [1240,2420,3450]:
            pipe([p(s*(w-2),y,680 if y>3300 else 214),p(s*w,y,730),p(s*(w-28),y,sill(y))],2.7,'black')
        for y in [2220,3210]:
            oval(p(s*w,y,sill(y)-102),(10,195,46),'line')
            box(p(s*(w+7),y,sill(y)-98),(28,164,29),key,13)
        rod(side(1450,belt+62),p(s*(w+36),1500,belt+98),26,'black')
        oval(p(s*(a[4]/2-91),1490,belt+136),(182,136,106),key)
        oval(p(s*(a[4]/2-92),1540,belt+132),(163,50,87),'glass')
        if vw:
            pipe([p(s*631,y,z) for y,z in [(2030,1620),(2230,1661),(3750,1661),(4010,1610)]],13,'silver')
        else:
            pipe([p(s*(w-82),y,sill(y)+80) for y in (3220,3430,3690)],48,key)
        pipe([p(s*x,y,h) for x,y,h in [(464,38,777),(525,284,837),(620,840,belt),(674,1100,belt+17)]],3,'line')
        patch([p(s*x,y,z) for x,y,z in [(445,-5,747),(678,0,760),(818,64,762),(859,147,721),(792,43,614),(473,-8,613)]],'lens',9)
        for x,y,r in [(545,-6,57),(691,0,46)]:
            disc(p(s*x,y,685),r,17,'silver',1)
            disc(p(s*x,y-10,685),r*.78,10,'glass',1)
            ring(p(s*x,y-18,685),r*.70,5,'white',1)
        box(p(s*663,2,329),(260,69,101),'black',34)
        disc(p(s*690,-32,333),35,20,'lens',1)
        # Klosz poprowadzony po narożniku nadwozia.
        tail=[(390,L+7,68),(480,L+13,81),(.75*w,L+15,84),(.869*w,L+1,85),
              (.956*w,L-39,86),(w+7,L-121,78),(w+11,L-214,63),(w+8,L-312,28)]
        for dz,thick,material,extra in [(0,1.06,'line',0),(0,1,'red',4),(-16,.18,'lens',10)]:
            lamp=[]
            for x1,y1,h1 in tail:
                weight=max(0,min(1,(L+1-y1)/95))
                xx=x1+extra*weight
                yy=y1+extra*(1-weight)
                z=belt-36+dz
                lamp.append([p(s*(xx-t*weight),yy-t*(1-weight),z+u*h1*thick)
                             for t,u in [(0,1),(0,-1),(27,-1),(27,1)]])
            loft(lamp,material)
        pipe([p(s*x1,y1,belt-36+hh) for x1,y1,hh in tail],3,'black')
        pipe([p(s*x1,y1,belt-36-hh) for x1,y1,hh in tail],3,'black')
        # Zintegrowane reflektory i wloty
        patch([p(s*x,y,z) for x,y,z in [(448,-28,751),(648,-21,766),(791,29,770),(826,55,689),(757,17,609),(480,-21,603)]],'glass',6)
        for x,y,r in [(550,-30,54),(686,-20,45)]:
            disc(p(s*x,y,685),r,18,'lens',1)
            disc(p(s*x,y-10,685),r*.69,10,'glass',1)
            ring(p(s*x,y-18,685),r*.86,5,'silver',1)
        pipe([p(s*x,y,z) for x,y,z in [(467,-39,626),(606,-39,629),(752,-13,638),(808,34,674)]],7,'white')
        pipe([p(s*x,y,z) for x,y,z in [(0,-23,568),(430,-22,565),(685,-12,542),(823,104,544),(w-8,312,553)]],12,key)
        pipe([p(s*x,y,z) for x,y,z in [(0,-21,191),(438,-18,193),(702,13,212),(811,86,215)]],19,'line')
        pipe([p(s*x,y,z) for x,y,z in [(500,-39,283),(641,-39,276),(768,-31,295)]],5,'silver')
        oval(p(s*692,-41,335),(82,26,69),'lens')
        ring(p(s*692,-55,335),34,4,'silver',1)
    for y in [front+38,front+72]:
        rod(p(-640,y,roofz(y)+12),p(640,y+8,roofz(y)+16),9,'black')
    box(p(0,3,677),(900,55,164),'black',35)
    if vw:
        for z in [611,670,738]:
            box(p(0,-29,z),(902,11,11),'silver',4)
    else:
        for s in [-1,1]:
            pipe([p(s*x,-29,z) for x,z in [(0,732),(216,755),(407,744),(451,702),(389,609),(244,601),(0,625)]],10,'silver')
    box(p(0,0,326),(992 if vw else 1080,66,182),'black',57)
    for z in [267,313,359,399]:
        box(p(0,-35,z),(920,12,10),'line',4)
    for y,rot in [(-38,pi),(L+12,0)]:
        box(p(0,y,511),(550,36,132),'black',8)
        box(p(0,y+19*cos(rot),511),(520,9,108),'white',4)
        label(p(0,y+25*cos(rot),510),'T O U R A N' if vw else 'R I O',70,'line',rot)
        z=677 if vw else 791
        if vw:
            disc(p(0,y,z),78,36,'black',1)
            ring(p(0,y+21*cos(rot),z),71,6,'silver',1)
            for s in [-1,1]:
                for pts in [[(0,6),(26,60)],[(0,-9),(23,-52),(57,30)]]:
                    pipe([p(s*x,y+22*cos(rot),z+h) for x,h in pts],6,'silver')
        else:
            oval(p(0,y,z),(150,40,74),'silver')
            oval(p(0,y+9*cos(rot),z),(138,39,62),'black')
            label(p(0,y+32*cos(rot),z),'KIA',46,'white',rot)

def bike(i,color):
    key=f'ROWER-{i}'
    group(key)
    x,y,w,d,h=M[key][2:7]
    spec=G['rower']
    dx,dy=spec['kierunek']
    origin=(x+spec['tyl'][0],y+d+spec['tyl'][1],spec['promien'])
    def p(u,v,t=0):
        return u,t,v
    # Podpórka dwunożna przy suporcie, oba koła na posadzce.
    for sign in (-1,1):
        rod(p(386,-66),p(274,-343,sign*112),10,'line')
        box(p(274,-344,sign*112),(42,31,12),'tyre',5)
    for u in [0,spec["osie"]]:
        ring(p(u,0),329,21,'tyre',1,72)
        ring(p(u,0),309,9,'silver',1,72)
        ring(p(u,0),320,3,'grey',1,72)
        disc(p(u,0),26,116,'black',1)
        for j in range(32):
            a=j*TAU/32
            rod(p(u+23*cos(a+.5),23*sin(a+.5),(-1)**j*36),p(u+307*cos(a),307*sin(a)),1.4)
        ring(p(u,0,62),73,8,'steel',1)
        box(p(u+200,208),(38,54,10),'amber',4)
    for s in (-1,1):
        rod(p(0,0,s*63),p(414,-55,s*29),13,color)
        rod(p(0,0,s*63),p(315,378,s*9),12,color)
        rod(p(1064,0,s*64),p(968,251,s*67),20,'black')
        rod(p(968,251,s*67),p(912,371,s*67),16,'steel')
        rod(p(912,371,s*67),p(912,371),15,'black')
    for a,b,r in [((414,-55),(897,388),30),((414,-55),(309,396),21),
                  ((310,363),(851,501),18),((909,363),(849,522),28)]:
        rod(p(*a),p(*b),r,color)
    rod(p(310,381),p(264,529),15,'steel')
    oval(p(263,523),(146,142,62),'black')
    oval(p(334,517),(163,48,47),'black')
    pipe([p(848,499),p(841,535),p(918,536)],16,'line')
    pipe([p(910,536,-290),p(937,502,-120),p(918,536,0),p(937,502,120),p(910,536,290)],12,'line')
    for s in [-1,1]:
        rod(p(912,536,183*s),p(912,536,299*s),19,'black')
        rod(p(932,502,166*s),p(999,522,258*s),7,'steel')
        pipe([p(933,502,166*s),p(1045,486,106*s),p(1045,380,48*s),p(930,219,s*68)],3,'tyre')
        rod(p(414,-55,74*s),p(414+157*s,-55,74*s),15,'line')
        box(p(414+157*s,-55,105*s),(74,77,25),'black',6)
    for u,z,r in [(414,-55,88),(0,0,48)]:
        ring(p(u,z,71),r,8,'line',1)
    for s in (-1,1):
        rod(p(0,48*s,71),p(414,-55+88*s,71),5,'steel')
    transform(Matrix.Translation(v(origin)) @ Matrix.Rotation(atan2(dy,dx),4,'Z'))

def transform(matrix):
    bpy.context.view_layer.update()
    root=add('Układ lokalny',None,None)
    for o in list(col.objects):
        if o!=root:
            o.parent=root
    root.matrix_world=matrix

def bench():
    group('Warsztat')
    X,Y,W,D,h=M['WARSZTAT'][2:7]
    x,y,w,d=6985,-1585,620,1400
    box((x+w/2,y+d/2,h-20),(w,d,40),'oak',4)
    for yc in (y+25,y+d-25):
        for xc in (x+38,x+w-40):
            box((xc,yc,449),(42,42,822),'line',4)
            disc((xc,yc,20),26,40,'black',2)
    for yc in [-1568,-202]:
        box((7468,yc,1570),(257,28,1330),'oak',2)
    box((7588,-885,1038),(28,1340,268),'oak',2)
    box((7305,-1340,455),(535,443,790),'line',6)
    for z,b in [(161,173),(340,175),(516,170),(670,130),(795,114)]:
        box((7025,-1340,z),(26,435,b),'graphite',4)
        box((7003,-1340,z+b/2-22),(28,387,19),'steel',4)
        box((7009,-1203,z),(7,75,27),'white',2)
    box((7575,-884,1502),(35,1350,665),'line',6)
    for i in range(33):
        for j in range(16):
            disc((7556,-1525+i*40,1206+j*40),5,4,'rubber')
    for i in range(7):
        yc=-1450+i*72
        r=21-i
        ring((7526,yc,1680),r,6,'steel',0,20)
        rod((7526,yc,1664),(7526,yc,1410+i*16),9)
        ring((7526,yc,1400+i*16),r,6,'steel',0,16)
        disc((7542,yc,1689),6,70,'black')
    for i in range(6):
        yc=-890+i*55
        disc((7492,yc,1555),5,262,'steel',2)
        disc((7492,yc,1360),17,137,'amber' if i%2 else 'red',2)
        disc((7492,yc,1320),18,39,'line',2)
    box((7522,-753,1470),(92,360,24),'black',4)
    for yc in [-458,-320]:
        disc((7510,yc,1490),18,362,'oak',2)
        box((7510,yc,1660),(59,130,54),'steel',8)
        disc((7510,yc,1358),21,120,'black',2)
    for yc in [-1420,-346]:
        box((7510,yc,1816),(180,27,84),'line')
    box((7475,-884,1875),(255,1397,32),'oak',3)
    box((7475,-884,2175),(255,1397,32),'oak',3)
    for yc in [-1420,-346]:
        box((7571,yc,2030),(31,28,260),'line')
        box((7480,yc,2140),(186,28,33),'line')
    for i in range(5):
        yc=-1390+i*234
        box((7474,yc,1987),(211,218,191),'line',14)
        box((7474,yc,2075),(219,222,21),'black',5)
        box((7366,yc,1996),(12,104,37),'grey',6)
        label((7356,yc,1995),f'G / 0{i+1}',22,'white',-pi/2)
    for j in range(3):
        yc=-1250+j*367
        box((7489,yc,2280),(197,330,173),'grey',12)
        box((7489,yc,2368),(204,338,22),'line',5)
        box((7388,yc,2286),(11,118,35),'white',3)
    for z in [111,475]:
        box((7305,-659,z),(510,778,27),'oak',2)
        for j in range(3):
            yc=-919+j*258
            box((7303,yc,z+104),(452,235,177),'graphite',11)
            box((7303,yc,z+197),(462,240,20),'black',6)
            box((7074,yc,z+133),(22,116,29),'line',7)
    # Imadło i wkrętarka.
    disc((7115,-1380,927),91,54,'blue',2)
    box((7115,-1380,991),(139,219,92),'blue',15)
    for yy in [-1461,-1310]:
        box((7115,yy,1036),(150,53,84),'blue',8)
        box((7115,yy,1076),(156,53,17),'steel')
    rod((7008,-1520,992),(7233,-1520,992),9)
    for xc in (7008,7233):
        oval((xc,-1520,992),(28,28,28),'steel')
    box((7355,-388,928),(118,155,56),'black',9)
    box((7355,-408,1025),(72,62,165),'green',16).rotation_euler.x=-.19
    disc((7355,-414,1105),50,174,'green',1)
    disc((7355,-530,1105),36,60,'black',1)
    disc((7355,-591,1105),6,70,'steel',1)
    # Lokalna oprawa wtyczkowa na spodzie półki.
    box((7387,-886,1844),(33,1130,21),'line',4)
    box((7387,-886,1832),(26,1110,4),'lamp')
    task=bpy.data.lights.new('GN34 / blat','AREA')
    task.shape='RECTANGLE'
    task.size=.03
    task.size_y=1.1
    task.energy=18
    task.color=(1,.875,.72)
    add('GN34 / blat',task,None).location=v((7387,-886,1826))
    pipe([(7400,-1430,1844),(7540,-1549,1815),(7540,-1549,1165),(7520,-677,1147)],4,'black')
    disc((7519,-677,1147),28,60,'black')
    box((7358,-1395,1840),(24,49,20),'black',4)
    transform(Matrix.Translation(v((X,Y,0))) @ Matrix.Rotation(-pi/2,4,'Z') @
              Matrix.Diagonal((D/w,W/d,1.,1.)) @ Matrix.Translation(v((-7605,1585,0))))
    group('Kosiarka')
    X,Y,d,w,h=M['KOSIARKA'][2:7]
    x=y=0
    cx=x+w/2
    for s in (-1,1):
        for yy,r in [(y+140,87),(y+693,106)]:
            xc=cx+s*207
            disc((xc,yy,r),r,70,'tyre')
            disc((xc+s*36,yy,r),r*.68,9,'grey')
            disc((xc+s*42,yy,r),r*.29,8,'amber')
        pipe([(cx+s*184,y+663,182),(cx+s*187,y+719,375),(cx+s*175,y+136,489)],14,'steel')
        disc((cx+s*193,y+717,374),39,40,'amber')
    rod((cx-175,y+136,489),(cx+175,y+136,489),23,'black')
    box((cx,y+340,151),(398,591,133),'red',64)
    box((cx,y+350,257),(318,401,161),'line',62)
    box((cx,y+337,337),(242,238,53),'red',24)
    box((cx,y+664,243),(332,360,296),'black',36)
    for i in range(10):
        box((cx-166,y+679,135+i*21),(9,245,8),'grey')
    pipe([(cx,y+605,390),(cx,y+605,437),(cx,y+753,437),(cx,y+753,390)],14,'line')

    transform(Matrix.Translation(v((X,Y+w,0))) @ Matrix.Rotation(-pi/2,4,'Z'))

def shell():
    group('Architektura')
    box((3900,-3460,-48),(7700,6750,76),'grey',0)
    box((3870,-3410,-6),(7500,6550,12),'pu',0)
    def wall(x,y,X,Y,b=0,h=2800):
        def layer(z,Z,m,pad):
            if min(Z,h)>max(b,z):
                box(((x+X)/2,(y+Y)/2,(max(b,z)+min(h,Z))/2),
                    (X-x+pad,Y-y+pad,min(Z,h)-max(b,z)),m,.8)
        layer(0,2800,'plaster',0)
    wall(-320,-6660,135,-4080)
    wall(-320,-2060,135,-135)
    wall(-320,-4080,135,-2060,h=1500)
    wall(-320,-4080,135,-2060,2300)
    wall(-320,-135,480,260)
    wall(5980,-135,7900,260)
    group('Nadproże')
    wall(480,-135,5980,260,2300)
    group('Ściany')
    wall(7605,-4173,7900,-135)
    wall(7500,-5000,7900,-4173)
    wall(7520,-6060,7900,-5920)
    wall(6220,-6300,7520,-6060)
    wall(6220,-6660,6470,-6300)
    for left,right in [(135,770),(1690,4680),(5600,6470)]:
        wall(left,-7000,right,-6660)
    wall(4680,-7000,5600,-6660,h=910)
    wall(4680,-7000,5600,-6660,2010)
    wall(770,-7000,1690,-6660,2080)
    wall(7500,-5920,7900,-5000,2080)
    for i in (-1,1):
        c=-3070+i*499
        for w,h,x,m in [(1003,795,-56,'oak'),(900,690,-11,'black'),(878,668,0,'oak'),(806,596,13,'black')]:
            for s in (-1,1):
                box((x,c+s*(w/2-13),1900),(55,26,h),m)
                box((x,c,1900+s*(h/2-13)),(55,w,26),m)
        box((0,c,1900),(6,985,759),'pane')
        box((51,c,1595),(34,21,111),'steel',7)
    box((0,-3070,1503),(340,2020,28),'white')
    box((5140,-6775,1460),(916,74,1094),'line')
    box((5140,-6731,1460),(865,19,1040),'white')
    box((5140,-6717,1460),(727,13,908),'glass')
    box((5480,-6690,1460),(21,45,165),'silver',6)
    for xx,yy,ang in [(1230,-6710,0),(7560,-5460,-pi/2)]:
        def door(u,t,z,w,d,h,m,r=2):
            box((xx+u*cos(ang)-t*sin(ang),yy+u*sin(ang)+t*cos(ang),z),(w,d,h),m,r,ang)
        door(0,0,1040,920,110,2080,'line')
        door(0,54,1025,823,36,2040,'white')
        door(-333,88,1020,44,47,85,'steel',12)
        door(-280,115,1038,143,23,22,'steel',8)
        for z in [245,1030,1840]:
            door(412,75,z,14,24,110,'steel')
    group('Sufit')
    box((3830,-3400,2900),(7800,7000,200),'plaster')
    box((3870,-3800,2600),(7480,240,400),'plaster')
    for x in [424,6036]:
        pipe([(x,-190,20),(x,-190,2160),(x,-236,2330),(x,-395,2440),(x,-2850,2440)],26,'steel')
        for y in [-590,-2680]:
            box((x,y,2620),(34,34,360),'steel')
    box((3300,-2550,2520),(278,491,155),'line',36)
    box((3300,-2550,2445),(222,358,16),'white')
    box((3300,-1500,2590),(50,2580,42),'steel')
    for opened in [True,False]:
        group('Otwarta' if opened else 'Zamknięta')
        for i in range(5):
            y,z=(-465-i*460,2405) if opened else (-158,230+i*460)
            box((3230,y,z),(5500,457,48) if opened else (5500,48,457),'white',3)
            for x in range(650,5900,1040):
                box((x,y,z-26) if opened else (x,y-26,z),(66,105,14) if opened else (66,14,105),'steel')
    group('Podjazd')
    box((3300,4300,-66),(9500,8800,115),'tile')
    box((-4200,-3000,-180),(8500,11000,135),'grass')
    for tree,loc,scale in [('tree_small_02',(-4000,-2100,-130),1.2),('shrub_04',(-1700,-3400,-120),6)]:
        before=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(LIB/tree/(tree+'_1k.gltf')))
        for o in set(bpy.data.objects)-before:
            if o.parent is None:
                o.location=v(loc)
                o.scale=(scale,)*3

def electric():
    group('Energia')
    x,y,w,d,h=M['W10-INV'][2:7]
    c=x+w/2
    z=h-595
    for off in [-44,44]:
        rod((c+off,y+45,h),(c+off,y+45,2800),16,'white')
    box((c,y+28,z+290),(415,65,521),'line',12)
    box((c,y+d/2,(h+z)/2),(w,d,h-z),'graphite',42)
    for i in range(17):
        box((c,y+d-5,h-65-i*14),(401,24,7),'black')
    box((c,y+d,h-390),(344,6,104),'black')
    disc((c,y+d+6,h-390),9,7,'on',1)
    label((c,y+d+5,h-501),'FRONIUS',31,'white',pi)
    for i in range(4):
        pipe([(c-133+i*66,y+103,z),(c-133+i*66,y+103,z-125),(c-133+i*66,y,z-190)],11,'line')
    x,y,w,d,h=M['BESS'][2:7]
    for i in range(6):
        box((x+w/2,y+d/2,179+i*233),(w,d,230),'white',8)
        box((x+w/2,y+d,170+i*233),(145,5,14),'grey',2)
    box((x+w/2,y+d/2,31),(w-44,d-33,62),'line',6)
    box((x+w/2,y+d/2,1578),(w,d,232),'graphite',9)
    label((x+w/2,y+d+2,1590),'BYD',46,'white',pi)
    disc((x+505,y+d,1590),10,8,'on',1)
    group('Narzędzia i okno podawcze')
    x,y,w,d,h=M['SLUPEK'][2:7]
    box((x+w/2,y+18,h/2),(w,28,h),'graphite')
    for s in (x+10,x+w-10):
        box((s,y+d/2,h/2),(20,d,h),'oak')
    for z in [87,880,1220,1550,1880,2228]:
        box((x+w/2,y+d/2,z),(w-40,d,24),'oak')
    for i in range(2):
        xx=x+148+i*254
        box((xx,y+d-9,485),(251,19,765),'graphite',2)
        box((xx+(1-i*2)*102,y+d+9,765),(10,22,144),'steel',3)
    for z in [895,1235,1565,1895]:
        for i in range(2):
            xx=x+150+i*250
            box((xx,y+160,z+100),(220,258,198),'grey' if z>1400 else 'line',16)
            box((xx,y+160,z+200),(229,264,16),'graphite',5)
            box((xx,y+290,z+121),(107,8,42),'white',4)
            label((xx,y+296,z+121),f'T / {1+i+2*((z-895)//330):02}',24,'line',pi)
    box((5140,-6635,2115),(940,38,190),'oak')
    box((5140,-6530,2190),(946,236,32),'oak',3)
    for xx in (4730,5550):
        box((xx,-6540,2104),(20,177,146),'graphite',3)
    for i in range(3):
        box((4870+i*266,-6540,2290),(235,175,155),'line',8)
        box((4870+i*266,-6540,2367),(237,178,14),'grey',4)
    x,y,w,d,h=M['O11-POL'][2:7]
    box((x+w/2,y+d/2,h-18),(w,d,36),'oak',3)
    for xc in [x+77,x+w-77]:
        pipe([(xc,y+10,600),(xc,y+272,854),(xc,y+8,854)],14,'line')
    x,y,w,d,h=M['ZG2-M'][2:7]
    box((x+220,y+275,614),(408,518,53),'steel',24)
    for s in [-1,1]:
        box((x+225+s*209,y+275,725),(30,550,238),'steel',12)
        box((x+225,y+275+s*260,725),(446,30,238),'steel',12)
    disc((380,-6370,643),48,8,'grey',2)
    ring((380,-6370,650),36,4,'steel',2)
    pipe([(380,-6370,601),(380,-6370,380),(297,-6370,350),(270,-6370,500),(135,-6370,500)],24,'white')
    for yy in [-6540,-6200]:
        pipe([(140,yy,615),(475,yy,581),(140,yy,343),(140,yy,613)],14,'steel')
        disc((154,yy,495),23,35,'steel')
        pipe([(192,yy,495),(192,yy,604),(185,yy,746)],8,'steel')
    disc((182,-6370,866),30,43,'steel',2)
    rod((175,-6370,1081),(175,-6450,1081),14,'steel')
    pipe([(175,-6370,835),(175,-6370,1090),(196,-6370,1138),(268,-6370,1151),(344,-6370,1110),(344,-6370,1050)],15)
    for key in ['GN33','GN34','W12','W8','W9','TS17','KL13']:
        x,y,z=P[key][2:5]
        if key=='W8':
            box((183,y,1325),(96,146,251),'line',28)
            disc((229,y,1284),57,15,'black')
            ring((240,y,1284),48,4,'on')
            for j in range(7):
                disc((241,y+26*sin(j*TAU/7),1284+26*cos(j*TAU/7)),6,6,'grey')
            label((233,y,1402),'W8',29,'white',pi/2)
            for j in range(4):
                ring((185+j*20,y,823),191,10,'black',0,72)
            box((201,y,1018),(123,105,24),'line')
            pipe([(217,y-159,708),(285,y-237,804),(278,y-243,1039)],10,'black')
            rod((278,y-243,1039),(218,y-243,1166),31,'black')
            disc((206,y-243,1166),39,96,'grey')
        elif key=='GN34':
            for j in [-49,49]:
                box((x+j,y+21,z),(93,54,93),'line',7)
                box((x+j,y+53,z),(80,16,74),'grey',6)
        elif key=='W9':
            box((7470,y,z),(60,160,160),'line',10)
            box((7437,y,z),(10,145,145),'white',6)
            label((7429,y,z),'W9',36,'line',-pi/2)
            for s in [-1,1]:
                disc((7470,y+32*s,2040),21 if s==1 else 12,1520,'grey',2)
        elif key in ('KL13','TS17'):
            box((7480,y,z),(42,92,92),'white')
        else:
            s=1 if x<1000 else -1
            if key=='W12':
                disc((x+45,y,z),49,105,'red')
                disc((x+105,y,z),51,34,'black')
            else:
                for j in [-49,49]:
                    box((x+21*s,y+j,z),(54,93,93),'line',7)
                    box((x+53*s,y+j,z),(16,80,74),'grey',6)

def lighting():
    group('Sufit - oprawy')
    for k in ['Gr2a','Gr2b','Gr3','Gr4']:
        x,y,z=P[k][2:5]
        if k=='Gr3':
            disc((x,y,z-55),68,110,'white',2)
            disc((x,y,z-112),55,5,'lamp',2)
        else:
            box((x,y,z-32),(1200,91,64),'grey',16)
            box((x,y,z-66),(1185,83,36),'lamp',16)
            for t in [-551,-322,322,551]:
                box((x+t,y,z-43),(14,99,44),'steel')
        light=bpy.data.lights.new(k,'AREA')
        light.energy=54 if k!='Gr3' else 11
        light.shape='RECTANGLE'
        light.size=1.18 if k!='Gr3' else .11
        light.size_y=.083
        light.color=(1,.875,.72)
        o=add(k,light,None)
        o.location=v((x,y,z-124))
    group('Kinkiety')
    for k,s in [('Gr1a',1),('Gr1b',-1)]:
        x,y,z=P[k][2:5]
        box((x+s*28,y,z),(56,900,100),'graphite',9)
        box((x+s*64,y,z+22),(68,892,45),'white',6)
        o=box((x+s*66,y,z-18),(54,872,28),'lamp',4)
        o.rotation_euler.y=-s*pi/4
        for t in [-431,431]:
            box((x+s*50,y+t,z),(100,36,100),'graphite',7)
        lamp=bpy.data.lights.new(k,'AREA')
        lamp.shape='RECTANGLE'
        lamp.size=.052
        lamp.size_y=.86
        lamp.energy=43
        lamp.spread=radians(112)
        lamp.color=(1,.875,.72)
        o=add(k,lamp,None)
        o.location=v((x+s*108,y,z-57))
        o.rotation_euler.y=-s*pi/4
    group('Sufit - czujki')
    for k in ('DET01','CAM07'):
        x,y,z=P[k][2:5]
        disc((x,y,z-23),64,46,'white',2)
        oval((x,y,z-53),(99,99,72),'glass' if k=='CAM07' else 'white')
    sc.world=bpy.data.worlds.new('Dzień')
    sc.world.use_nodes=True
    nt=sc.world.node_tree
    hdr=nt.nodes.new('ShaderNodeTexEnvironment')
    hdr.image=bpy.data.images.load(str(Path(bpy.utils.system_resource('DATAFILES'))/'studiolights/world/forest.exr'))
    bg=nt.nodes['Background']
    nt.links.new(hdr.outputs[0],bg.inputs[0])
    sun=bpy.data.lights.new('Słońce','SUN')
    sun.energy=1.35
    sun.angle=.12
    ob=add('Słońce',sun,None)
    ob.rotation_euler=(.5,-.88,0)
    return bg.inputs[1],ob

shots={
    '15j_Naroznik':((2820,-4210,1350),(575,-6340,992),26),
    '15i_Brama':((3870,-6060,1470),(3870,-280,1350),19),
    '15a_Wjazd':((3190,2660,1320),(3220,-3050,1150),21),
    '15b_Rowery':((3380,-3750,1510),(7020,-2450,826),23),
    '15c_Warsztat':((3670,-2880,1390),(4880,-6540,1170),28),
    '15d_Wallbox':((3650,-3670,1450),(152,-3910,1240),19),
    '15e_Zaplecze':((3610,-1410,1440),(3340,-6580,1230),24),
    '15h_Kosiarka':((4420,-1440,1250),(6800,-670,655),27),
    '15f_Uklad':((3870,-3400,11600),(3870,-3400,0),33),
    '15g_Wieczor':((7380,-5880,1550),(3400,-1970,1140),20),
}
shell()
bench()
for i,color in enumerate(['amber','green','red','blue'],1):
    bike(i,color)
electric()
for key in G['auta']:
    car(key)
bg,sun=lighting()
group('Kamery')
for name,(eye,aim,lens) in shots.items():
    cam=bpy.data.cameras.new(name)
    cam.lens=lens
    obj=add(name,cam,None)
    obj.location=v(eye)
    delta=Vector(aim)-Vector(eye)
    if name.startswith('15f'):
        cam.type='ORTHO'
        cam.ortho_scale=10600*.001
    else:
        obj.rotation_euler=Vector((delta.x,delta.y,0)).to_track_quat('-Z','Y').to_euler()
        cam.shift_y=delta.z/hypot(delta.x,delta.y)*lens/36
for name in shots:
    render_frame=not args[2:] or name[:3] in args[2:]
    if not render_frame and not name.startswith('15a'):
        continue
    sc.camera=bpy.data.objects[name]
    top=name.startswith('15f')
    night=name.startswith('15g')
    dusk=night or name.startswith('15i')
    for key in ('Sufit','Sufit - oprawy','Sufit - czujki','Nadproże'):
        groups[key].hide_render=top
    groups['Zamknięta'].hide_render=not night
    groups['Otwarta'].hide_render=night or top
    for key in G['auta']:
        groups[key].hide_render=name[:3] in ['15b','15c','15d','15e','15h','15i','15j']
    sun.hide_render=dusk or top
    bg.default_value=.02 if dusk else (1.3 if top else 1.6)
    sc.view_settings.exposure=.35 if dusk else (-.55 if top else .0)
    sc.render.filepath=str((OUT if width>=1920 else TMP)/(name+'.png'))
    if width>=1920 and name.startswith('15a'):
        groups['Zamknięta'].hide_viewport=True
        for area in bpy.context.screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.shading.color_type='MATERIAL'
        for m in materials.values():
            if m.node_tree.nodes.get('Principled BSDF'):
                m.diffuse_color=m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value
        bpy.ops.file.pack_all()
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Garaz_G3.blend'),compress=True)
    if render_frame:
        bpy.ops.render.render(write_still=True)
