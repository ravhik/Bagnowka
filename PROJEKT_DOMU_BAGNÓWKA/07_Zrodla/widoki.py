import bpy,json,sys
from pathlib import Path
from mathutils import Vector
o=Path(__file__).resolve().parents[1]
g=json.loads((o/'06_Kontrola/geometria.json').read_text('utf8'))
for f in ((0,) if '--parter' in sys.argv else (0,1)):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=True
 s.render.resolution_x=2000;s.render.resolution_y=1880;s.render.resolution_percentage=100
 s.world=bpy.data.worlds.new("Niebo");s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.85,.89,1,1)
 s.view_settings.view_transform='AgX'
 mats={}
 for a,h in zip('wtbcsgxprv','F5EFE1 BA895B 273844 D7C9B6 779C92 516C7B A08C76 E8E4DA BA694C 8AAFB8'.split()):
  mat=bpy.data.materials.new(a);mat.diffuse_color=tuple((int(h[t:t+2],16)/255)**2.2 for t in (0,2,4))+(1,);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color;mats[a]=mat
 def box(x,y,X,Y,z,Z,m='w',r=10):
  if min(X-x,Y-y,Z-z)<=0:return
  bpy.ops.mesh.primitive_cube_add(size=1,location=((X+x)/2000,(Y+y)/2000,(Z+z)/2000))
  obj=bpy.context.object;obj.dimensions=((X-x)/1000,(Y-y)/1000,(Z-z)/1000)
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  obj.data.materials.append(mats[m])
  if r:
   b=obj.modifiers.new('R','BEVEL');b.width=min(r,(X-x)*.43,(Y-y)*.43,(Z-z)*.43)/1000;b.segments=4
 box(-40000,-50000,50000,30000,-400,-225,'p')
 slabs=[(-120,-9680,7860,120),(7860,-13440,13900,-4660),(13900,-17560,17880,-3529),(2380,-13440,7860,-9680),(9020,-17560,13900,-13440)] if not f else [(2530,-13290,17730,-3679),(9170,-17410,17730,-13290)]
 for idx,R in enumerate(slabs):box(*R,-210,0,'p' if not f and idx==0 else 'c',0)
 for R in g['wall'][f]:
  box(*R,0,1080,'w',3);box(*R,1080,1100,'b',2)
 for k,R in g['opening'][f]:
  if k.startswith('O'):box(*R,0,90,'v')
 for a in range(16):
  x=5722+a*260;box(x,-9570,x+258,-8560,0,(16-a)*70,'t',6)
 for k,n,t,x,y,X,Y,H,d,rev in g['furn']:
  if not n.startswith(str(f+1)+'.') or k.startswith(('O-S','KB-2','ZS-','KA-K','S1-OG','KK-','P-','K-OKAP','K-FILTR','K-SORT','K-SYFON','K-ZMYW','K-PIEK','K-LOD','S-ZABTV')):continue
  if isinstance(H,str):H=1350
  z=min(1370,H)
  if t=='sen' or k=='B02':
   box(x,y,X,Y,0,330,'t',42);box(x+20,y+20,X-20,Y-20,330,530,'w',80)
   l=k in ('B02','D01')
   box(x+30+450*(not l),y+15,X-30-450*l,Y-15,510,635,'s' if k!='M01' else 'g',58)
   for yy in (y+70,(y+Y)/2+15):
    a=X-460 if l else x+50;box(a,yy,a+395,yy+(Y-y)/2-85,535,685,'w',70)
  elif k=='L01':
   box(x,y,X,Y,350,830,'t');box(x,y,X,Y,830,860,'w')
   for u in (16170,17070):
    box(u-260,y+100,u+260,y+405,860,878,'v',10)
    box(u-24,Y-98,u+24,Y-50,860,1010,'b')
   box(x,Y-120,X,Y,1100,1350,'v')
  elif k=='O02':
   box(x,y,X,Y,330,450,'g',55);box(x,y,X,y+90,410,850,'s',35)
  elif k=='R04':
   box(x,y,X,Y,0,880,'t');box(x,y,X,Y,880,900,'w');box(x+80,y+425,X-80,Y-205,900,930,'v')
  elif k in ('G01','G02','B01','O05','E10','E11','E12','R03','R05'):
   box(x,y,X,Y,0,z,'t',6)
   if X-x>Y-y:
    for a in range(x,X-1,600):box(a+3,y+1,min(X,a+598),Y-1,z,z+20,'w',2)
   else:
    for a in range(y,Y-1,600):box(x+2,a+3,X-2,min(Y,a+598),z,z+20,'w',2)
  elif k=='O03':
   box(x,y,X,Y,60,395,'g',50);box(x,y,X,y+150,380,850,'g',45)
   for a in (x,x+980):box(a+8,y+160,a+970,Y,385,470,'s',38)
  elif k in ('S-SOFA','S-FOTEL') or t=='fotel':
   box(x,y,X,Y,0,410,'g',70)
   box(x,y,x+185,Y,365,820,'g',60)
   for l in range(3):box(x+150,y+l*(Y-y)/3+10,X,y+(l+1)*(Y-y)/3-10,395,500,'s',40)
  elif k in ('J-STOL','S-STOLIK','O01','T12') or t in ('biurko','powrot','naroznik') or 'KRZ' in k or 'HOKER' in k:
   if 'KRZ' in k:z=460
   if 'HOKER' in k:z=650
   for a in (x+50,X-95):
    for c in (y+50,Y-95):box(a,c,a+45,c+45,0,z-55,'b')
   box(x,y,X,Y,z-60,z,'t' if 'KRZ' not in k else 's',26)
  elif t in ('wanna','wc','umywalka') or k in ('L01','L04','W02','W03','K-ZLEW'):
   box(x,y,X,Y,0,z,'w',65);box(x+75,y+75,X-75,Y-75,z,z+8,'v',55)
  elif t=='sauna':
   box(x,y,X,Y,0,330,'t')
   for m in range(7):box(x+30,y+m*80,X-30,y+m*80+65,330,560,'t')
  elif t in ('prysznic','dywan') or k=='L02':box(x,y,X,Y,0,24,'v' if t!='dywan' else 'x')
  elif t=='bieg':
   box(x,y,X,Y,0,140,'b');box(x+80,y+60,X-80,Y-80,140,165,'g')
   for a in (x,X-55):box(a,y,a+55,y+65,130,1080,'b')
   box(x,y,X,y+250,1080,1180,'b')
  elif t=='gk':box(x,y,X,Y,0,z,'r')
  elif k.startswith('K-'):box(x,y,X,Y,910,max(970,H),'b',18)
  else:
   box(x+2,y+2,X-2,Y-2,0,z,'b' if k in ['S-TV','B05','KOMINEK','T15'] else 'g' if t=='technika' or k.startswith('T') else 't' if t in ['szafa','otwarte'] or k.startswith(('KB','PW')) else 'p',12)
 bpy.ops.object.light_add(type='AREA',location=(7,-4,18));a=bpy.context.object;a.data.energy=3600;a.data.shape='DISK';a.data.size=12
 c=Vector((9.0,-8.7,0.5) if not f else (10.13,-10.5,0.5))
 bpy.ops.object.camera_add(location=c+Vector((3,-8,24)));cam=bpy.context.object;cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO';cam.data.ortho_scale=25.3 if not f else 21.3;s.camera=cam
 s.render.filepath=str(o/'04_Wizualizacje'/('Aksonometria_'+str(f)+'.png'))
 bpy.ops.render.render(write_still=True)
 if not f:
  s.render.resolution_x=1440;s.render.resolution_y=1000;s.cycles.samples=10
  for n,a,b,w in [('Gabinet',15.8,-5.5,6.6),('Sypialnia',15.8,-14.0,10.7),('Wejscie',10,-6.5,8.5),('Lazienka',15.2,-9.6,6.8),('Technika',2,-8.1,5.9)]:
   c=Vector((a,b,.45));cam.location=c+Vector((2,-5,18));cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
   cam.data.ortho_scale=w;s.render.filepath=str(o/'04_Wizualizacje'/(n+'.png'));bpy.ops.render.render(write_still=True)
