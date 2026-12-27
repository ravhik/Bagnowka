import bpy as b, sys, json, math
from mathutils import Vector
from pathlib import Path
R=Path(__file__).resolve().parents[3]; O=R/('Srodowisko/_build/pd10' if 'pd10' in sys.argv else 'Poddasze PD09'); V=O/'Wizualizacje'
import os

args=sys.argv[sys.argv.index('--')+1:]; final='final' in args
Y=json.loads((O/('Model_PD10.json' if 'pd10' in args else 'Model_PD09.json')).read_text('utf8'))
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.render.engine='CYCLES';s.cycles.samples=28 if final else 6;s.cycles.use_denoising=True
s.cycles.max_bounces=6;s.cycles.transparent_max_bounces=10;s.cycles.sample_clamp_indirect=7
s.render.resolution_x=1200 if final else 560;s.render.resolution_y=840 if final else 392;s.render.resolution_percentage=100
if 'pd10' in args and final:
 s.render.resolution_x=1600;s.render.resolution_y=1120;s.cycles.samples=24
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
try:
 pref=b.context.preferences.addons['cycles'].preferences;pref.compute_device_type='CUDA';pref.get_devices()
 for d in pref.devices:d.use=d.type=='CUDA'
 if any(d.use for d in pref.devices):s.cycles.device='GPU'
except Exception as e:print(e)
s.world=b.data.worlds.new('Dzień');s.world.use_nodes=True;sky=s.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.82,.9,1,1)
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.35
pal=Y['dane']['paleta'];mats={};coll={}
def mat(k):
 if k in mats:return mats[k]
 m=mats[k]=b.data.materials.new(k);m.use_nodes=True;nodes=m.node_tree.nodes;link=m.node_tree.links.new
 c=tuple((v/255)**2.2 for v in bytes.fromhex(str(pal.get(k,'e1dad0'))))+(1,)
 m.diffuse_color=c;bs=nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=c;bs.inputs['Roughness'].default_value=.53
 if k in ('szyba','szklo'):
  trans=nodes.new('ShaderNodeBsdfTransparent');mix=nodes.new('ShaderNodeMixShader')
  bs.inputs['Metallic'].default_value=.9;bs.inputs['Roughness'].default_value=.045;mix.inputs[0].default_value=.93 if k=='szyba' else .8
  link(bs.outputs[0],mix.inputs[1]);link(trans.outputs[0],mix.inputs[2]);link(mix.outputs[0],nodes.get('Material Output').inputs[0])
 if k in ('TAPETA204','TAPETA202'):
  co=nodes.new('ShaderNodeTexCoord');sx=nodes.new('ShaderNodeSeparateXYZ');cx=nodes.new('ShaderNodeCombineXYZ');im=nodes.new('ShaderNodeTexImage')
  im.image=b.data.images.load(str(O/('Tapeta/Tapeta_2.04.png' if k=='TAPETA204' else 'Tapeta/Tapeta_2.02.png')));link(co.outputs['Object'],sx.inputs[0])
  for j,(p0,dl) in enumerate([(-8.304,3.686),(0,2.5)]):
   q=nodes.new('ShaderNodeMapRange');q.inputs['From Min'].default_value=p0;q.inputs['From Max'].default_value=p0+dl
   if k=='TAPETA202' and j==0:q.inputs['To Min'].default_value=1.0;q.inputs['To Max'].default_value=0.0
   link(sx.outputs[j+1],q.inputs['Value']);link(q.outputs[0],cx.inputs[j])
  link(cx.outputs[0],im.inputs[0]);link(im.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.8
 if k=='swiatlo':bs.inputs['Emission Color'].default_value=(1,.72,.44,1);bs.inputs['Emission Strength'].default_value=4
 if k in ('metal','ocynk','lustro','ekran','mosiadz','uchwyt_2'):
  bs.inputs['Metallic'].default_value=1 if k=='lustro' else .72 if k=='uchwyt_2' else .56;bs.inputs['Roughness'].default_value=.04 if k=='lustro' else .28 if k=='uchwyt_2' else .29
 if k in ('dab','olcha','parkiet','kamien','tynk','korek','len','guma','dab_j','dab_j2','dab_j5','tapicer','tapicer2','tapicer5','fiolet_c','lawenda','wrzos','lila_j','krem_2','krem_5','fotel2','fotel5','bez_c','bez_j') or k.startswith('akcent'):
  co=nodes.new('ShaderNodeTexCoord');vec=co.outputs['Object'];tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=9 if k=='kamien' else 170;link(vec,tex.inputs[0]);f=tex.outputs[0]
  if k in ('dab','olcha','parkiet','dab_j','dab_j2','dab_j5'):
   im=nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(R/'Srodowisko/biblioteka/zewnetrzne/polyhaven/oak_veneer_01/oak_veneer_01_diff_2k.jpg'),check_existing=True);im.projection='BOX'
   sc=nodes.new('ShaderNodeVectorMath');sc.operation='SCALE';sc.inputs['Scale'].default_value=.58;link(vec,sc.inputs[0]);link(sc.outputs[0],im.inputs[0]);f=im.outputs[0]
  mix=nodes.new('ShaderNodeMixRGB');mix.inputs[0].default_value=.2 if k in ('dab_j','dab_j2','dab_j5') else .43 if k in ('dab','olcha','parkiet') else .09;mix.inputs[1].default_value=c;link(f,mix.inputs[2]);color=mix.outputs[0]
  if k in ('parkiet','kamien'):
   br=nodes.new('ShaderNodeTexBrick');link(vec,br.inputs[0]);br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=1.292 if k=='parkiet' else 1.2;br.inputs['Row Height'].default_value=.193 if k=='parkiet' else .6;br.inputs['Mortar Size'].default_value=.001
   if k=='kamien':br.offset=0
   link(color,br.inputs['Color1']);link(color,br.inputs['Color2']);color=br.outputs[0]
  link(color,bs.inputs[0]);bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.001;link(f,bump.inputs['Height']);link(bump.outputs[0],bs.inputs['Normal'])
 return m
for k,t,n,v,f in json.loads((O/'_robocze/siatki.json').read_text('utf8')):
 
 if k not in coll:
  coll[k]=b.data.collections.new(k);s.collection.children.link(coll[k])
 me=b.data.meshes.new(k);me.from_pydata(v,[],f);me.update()
 if n.startswith('miękki'):me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 ob=b.data.objects.new(k+' '+n,me);coll[k].objects.link(ob);me.materials.append(mat(t))
 if len(f)<60:
  be=ob.modifiers.new('Krawędź','BEVEL');be.width=.0018;be.segments=2
def add(obj):s.collection.objects.link(obj);return obj
lights=[]
for k,v in Y['oprawy'].items():
 i,g,x,y,z,*_=Y['punkty'][k]
 if z<1700 and i!=7 and k!='K7':continue
 a=b.data.lights.new(k,'AREA');a.shape='DISK';a.size=.15;a.energy=v[0]/85;a.color=(1,.775,.55);lights.append((a,a.energy))
 o=add(b.data.objects.new(k,a));o.location=(x/1000,y/1000,z/1000-(.222 if k[:-1] in Y['dane']['szyny'] else .125))
 if k=='K7':o.location=(3.53,-10.61,1.41);a.color=(1,.61,.32)
 if k in Y['dane']['szyny_sala']:
  xx,lo,hi,num=Y['dane']['szyny_sala'][k]
  lights.pop();a.energy=620/85;lights.append((a,a.energy))
  for j in range(num):
   ob=o if not j else add(b.data.objects.new(k+'-'+str(j+1),a))
   ob.location=(xx/1000,(lo+135+j*(hi-lo-270)/(num-1))/1000,2.452)
   ob.rotation_euler.x=.20*(-1)**j;ob.rotation_euler.y=.28*(-1)**j
 if i in (6,7):a.color=(1,.87,.72)
for k,(i,g,x,y,z,*_) in Y['punkty'].items():
 if not k.startswith(('KN','LN','KC')):continue
 a=b.data.lights.new(k,'AREA');a.shape='DISK';a.size=.07;a.color=(1,.55,.19);lights.append((a,.68))
 o=add(b.data.objects.new(k,a));dx=(-.07 if i==2 else .07) if i!=1 else 0
 o.location=(x/1000+dx,y/1000+(.08 if y<-9500 else -.08) if i==1 else y/1000,z/1000-.04)

a=b.data.lights.new('KC204','AREA');a.shape='DISK';a.size=.1;a.color=(1,.62,.3);lights.append((a,2.2));add(b.data.objects.new('KC204',a)).location=(12.6,-6.292,.69)     # P-256: lampka stojąca na C07
a=b.data.lights.new('KC202','AREA');a.shape='DISK';a.size=.12;a.color=(1,.66,.38);lights.append((a,2.4));add(b.data.objects.new('KC202',a)).location=(7.53,-6.315,.70)    # 2.02: lampka ceramiczna na D07
a=b.data.lights.new('KC205','AREA');a.shape='DISK';a.size=.12;a.color=(1,.66,.38);lights.append((a,2.4));add(b.data.objects.new('KC205',a)).location=(13.809,-10.855,.69)  # 2.05: lampka stojąca na M07
sa=b.data.lights.new('Sa1','AREA');sa.shape='RECTANGLE';sa.size=1.5;sa.size_y=.03;sa.energy=10;sa.color=(1,.6,.32);so=add(b.data.objects.new('Sa1',sa));so.location=(8.9,-7.59,.8);so.rotation_euler.x=1.15
for name,loc,aim,w,z in [('Lustro',(7.90,-6.44,1.55),(8.64,-6.44,1.45),.9,6),('Półka',(11.245,-4.56,1.05),(11.245,-4.66,.7),.8,1),('Cokół',(8.23,-6.31,.27),(8.37,-6.31,.05),.86,2)]:
 a=b.data.lights.new(name,'AREA');a.shape='RECTANGLE';a.size=w;a.size_y=.04;a.energy=z;a.color=(1,.76,.53);lights.append((a,z))
 ob=add(b.data.objects.new(name,a));ob.location=loc;ob.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
cams={
'00_Rzut':((10,-10.65,27),(10,-10.65,0),20.8),
'01_Rzut':((8.1,-9.6,15),(8.1,-9.6,0),11.5),
'01_Okno':((5.62,-9.98,1.45),(3.05,-9.62,.82)),
'01_Czytanie':((4.55,-10.45,1.38),(3.15,-9.1,.72)),
'07_RP1':((5.1,-12.1,1.12),(6.75,-10.95,1.0)),
'07_RP1_Otwarte':((5.95,-12.45,.98),(6.62,-11.05,.93)),
'01_Detal':((4.49,-8.71,1.21),(3.13,-9.87,.76)),
'01_Hol':((12.9,-9.5,1.56),(6.1,-9.48,1.36)),
'01_Wejscie':((5.3,-9.1,1.52),(10,-9.9,1.32)),
'02_Wejscie':((4.61,-8.25,1.55),(5.4,-5.65,1.09)),
'02_Lozko':((3.41,-7.42,1.55),(6.9,-5.94,1.09)),
'02_Nauka':((5.34,-7.25,1.52),(3.47,-5.84,1.04)),
'02_Detal':((4.54,-6.59,1.32),(3.21,-5.61,.91)),
'02_Rzut':((5.22,-6.46,15),(5.22,-6.46,0),5.86),
'04_Wejscie':((12.87,-8.29,1.56),(15.3,-5.44,1.15)),
'04_Lozko':((16.68,-7.37,1.55),(13.17,-5.9,1.04)),
'04_Nauka':((14.61,-7.42,1.51),(16.68,-5.75,1.05)),
'04_Detal':((15.74,-6.72,1.3),(17.16,-5.62,.92)),
'04_Rzut':((14.89,-6.69,15),(14.89,-6.69,0),6.48),
'05_Rzut':((15.57,-10.46,15),(15.57,-10.46,0),6.98),
'05_Wejscie':((13.89,-9.53,1.53),(15.59,-11.95,1.11)),
'05_Nauka':((14.95,-9.68,1.53),(17.13,-10.9,1.02)),
'05_Detal':((15.51,-10.21,1.36),(16.85,-11.99,1.01)),
'05_Lozko':((16.32,-9.66,1.50),(14.43,-11.94,.97)),
'03_Rzut':((9.99,-6.46,12),(9.99,-6.46,0),5.86),
'03_Wejscie':((10.61,-8.29,1.55),(10.48,-5.41,1.13)),
'03_WC':((9.55,-6.79,1.45),(9.09,-5.05,.86)),
'03_Sauna':((11.23,-6.22,1.51),(8.36,-7.59,1.23)),
'03_Blat':((9.86,-6.27,1.53),(7.98,-5.85,1.04)),
'03_Zsyp':((10.03,-6.89,1.46),(11.83,-6.19,1.04)),
'03_Natrysk':((10.08,-6.18,1.54),(11.64,-7.85,1.14)),
'03_Wanna':((9.61,-6.89,1.54),(10.87,-5.35,1.09)),
'06_Rzut':((13.1,-14.05,15),(13.1,-14.05,0),9.65),
'06_Wejscie':((12.20,-12.20,1.56),(13.65,-15.80,1.12)),
'06_Lustro':((12.65,-14.80,1.52),(15.25,-13.15,1.12)),
'06_Ciezary':((13.65,-13.00,1.54),(14.65,-15.90,1.12)),
'06_Pilkarzyki':((13.55,-13.15,1.54),(11.55,-14.35,.92)),
'06_W17':((12.35,-15.05,1.54),(14.70,-12.90,1.38)),
'06_Kardio':((14.37,-13.18,1.58),(13.98,-16.97,1.22)),
'06_Brama':((14.78,-13.15,1.57),(12.47,-14.73,1.19)),
'06_TV':((14.57,-15.04,1.78),(14.3,-17,1.33)),
'06_Hantle':((11.92,-16.44,1.55),(10.63,-14.72,.87)),
'07_Rzut':((6,-12,12),(6,-12,0),7.2),
'07_Wejscie':((4.62,-10.93,1.55),(6.55,-12,.93)),
'07_CO03':((7.35,-11.55,1.3),(9.2,-11.95,.62)),
'07_Polki':((4.4,-11.28,1.45),(6.71,-12.86,.52)),
'07_Filtry':((5.95,-11.68,1.4),(3.95,-11.38,1.0)),
'07_Filtry_Detal':((4.6,-11.52,1.36),(3.8,-11.34,1.03)),
'07_Zabudowa':((6.55,-11.75,1.38),(4.1,-11.85,1.02)),
'07_Calosc':((8.75,-11.5,1.52),(4.3,-11.72,1.0)),
'07_Wymiennik':((5.3,-11.75,1.25),(3.9,-11.3,.78)),
'07_Skrzynki':((6.75,-11.5,1.38),(3.9,-12.35,.55))}
cams['06_Szyny']=((13.45,-16.95,1.82),(13.45,-11.80,2.05))
cams['06_Gra']=((12.64,-13.44,1.63),(11.48,-12.1,.88))
cams['06_Widok']=((14.295,-15.92,1.85),(13.53,-17.16,1.62))
cams['05_Szuflady']=((15.33,-10.65,1.24),(16.98,-11.28,.8))
cams['02_Szyna']=((3.11,-5.52,1.31),(5.63,-7.12,2.1))
cams['02_Szafa']=((6.10,-5.35,1.45),(6.45,-8.10,1.22))
cams['02_Szafa_Otwarte']=cams['02_Szafa']
cams['02_Calosc']=((7.30,-5.75,1.46),(3.85,-7.65,.95))
cams['02_Oparcie']=((5.05,-7.45,1.44),(7.35,-5.25,.95))
cams['02_Tapeta']=((4.25,-6.65,1.46),(7.66,-6.50,1.32))
cams['02_Kacik']=((5.40,-6.20,1.38),(3.05,-7.75,.62))
cams['02_Wieczor']=((4.15,-7.15,1.48),(7.25,-6.15,1.10))
cams['04_Szyna']=((17.05,-5.59,1.27),(14.43,-7.17,2.07))
cams['04_Szafa']=((14.75,-5.35,1.45),(14.5,-8.0,1.2))
cams['04_Szafa_Otwarte']=cams['04_Szafa']
cams['04_Witryna']=((14.35,-7.75,1.5),(15.25,-4.9,.95))
cams['04_Okno']=((14.6,-6.35,1.5),(17.2,-7.6,.75))
cams['04_Calosc']=((12.75,-5.35,1.6),(16.2,-7.9,1.0))
cams['04_Oparcie']=((14.75,-7.35,1.45),(12.6,-5.2,.95))
cams['04_Wieczor']=((15.9,-7.1,1.5),(12.9,-6.2,1.1))
cams['04_Tapeta']=((15.75,-6.55,1.45),(12.3,-6.5,1.3))
cams['05_Szyna']=((17.0,-11.08,1.32),(14.66,-9.62,2.04))
cams['05_Calosc']=((14.10,-12.15,1.52),(16.55,-9.25,1.05))
cams['05_Szafa']=((16.35,-11.45,1.44),(16.45,-8.55,1.24))
cams['05_Szafa_Otwarte']=cams['05_Szafa']
cams['05_Oparcie']=((15.95,-9.75,1.44),(14.15,-12.15,.95))
cams['05_Wieczor']=((16.05,-9.85,1.46),(14.15,-11.65,1.02))
cams['01_OknoB']=cams['01_Okno']
cams['03_Wnetrze']=((10.62,-8.0,1.55),(10.25,-4.9,1.0))
cams['03_Szafka']=cams['03_Mycie']=((9.35,-6.55,1.55),(7.95,-6.25,1.25))
cams['03_Zsyp_Otwarty']=cams['03_Fotel']=((9.55,-6.75,1.5),(12.0,-6.0,.95))
cams['03_Zrzut']=((10.15,-7.0,1.6),(11.75,-6.62,.95))
cams['03_Kapiel']=((9.75,-6.85,1.55),(11.25,-5.0,.85))
cams['03_Lustro_Wieczor']=cams['03_Mycie']
cams['03_Lustro']=((10.15,-6.75,1.55),(7.95,-6.05,1.12))
cams['03_Wschod']=((9.0,-6.35,1.5),(12.0,-6.55,1.18))
cams['01_Hol_Noc']=cams['01_Hol']
cams['01_AP']=((6.82,-9.41,1.53),(8.64,-9.82,2.4))
cams['03_Audio']=((11.21,-6.11,1.57),(10.25,-7.84,2.43))
cams['05_Temperatura']=((15.25,-10.28,1.54),(13.65,-10.44,1.28))
cams['06_Audio']=((13.69,-16.87,1.48),(13.43,-14.8,2.61))
cams.update({
'09_Sila':((13.48,-13.18,1.57),(11.81,-15.45,1.12)),
'09_Wejscie':((12.07,-11.24,1.58),(12.71,-15.66,1.21)),
'09_Tenis':((12.01,-11.36,1.56),(13.38,-14.92,1.12)),
'09_TenisBok':((15.39,-15.41,1.57),(12.73,-14.13,1.13)),
'09_Gra':((12.35,-13.25,1.53),(14.45,-14.47,1.02)),
'09_Gryf':((14.89,-15.14,1.57),(12.31,-14.24,.82)),
'09_W17':((12.08,-15.08,1.57),(14.21,-12.94,1.36)),
'09_Bieg':((13.29,-15.75,1.83),(13.03,-17.16,1.51)),
'09_Sila_Rzut':cams['06_Rzut'],'09_Tenis_Rzut':cams['06_Rzut'],'09_Gra_Rzut':cams['06_Rzut'],'09_Bieg_Rzut':cams['06_Rzut'],'09_Gryf_Rzut':cams['06_Rzut']})
def camera(k,data):
 pos,aim,*scale=data;d=b.data.cameras.new(k);ob=add(b.data.objects.new(k,d));ob.location=pos;d.lens=17 if k in ("07_CO03","07_Skrzynki","07_Filtry_Detal","07_Zabudowa","07_Calosc","07_Wymiennik","07_RP1","07_RP1_Otwarte","01_RP1","01_RP1_Otwarte") else 21;d.clip_start=.035
 if k in ('03_WC','03_Reczniki','06_Gra','06_Ciezary','06_Lustro','06_Pilkarzyki','06_Szyny','06_Wejscie','06_W17','06_Orbitrek','06_Calosc','09_Tenis','09_Wejscie','09_Gra','09_Sila','09_W17','09_TenisBok','05_Wejscie'):d.lens=18
 if scale:d.type='ORTHO';d.ortho_scale=scale[0]
 else:
  d.shift_y=max(-.24,(aim[2]-pos[2])/(Vector(aim)-Vector(pos)).length*.58);aim=(*aim[:2],pos[2])
 ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 return ob
if any('04_' in a_ for a_ in args) or args[0]=='all':
 # P-255: modele aut LEGO z gabinetu, w witrynie C06, na C04 i na półce
 sys.path.insert(0,str(R/'Srodowisko/narzedzia/pt2'))
 import render_sypialnia as RS, render_modele as RM
 Mm=RM.materialy_modeli();LK={n_:RS.lakier('Lakier '+n_,c_,.28,powl=.4) for n_,c_ in [('porsche','E0683C'),('bugatti','1E4E9C'),('bugatti2','0F2347'),('koenigsegg','F1F1EC'),('mclaren','F2B705')]}
 for nm,kol,pos,kat,L_ in [('A1','porsche',(14.90,-4.84,.132),90,.46),('A3','koenigsegg',(15.10,-4.84,.484),90,.46),('A2','bugatti',(14.90,-4.84,.832),90,.46),('A4','mclaren',(16.45,-4.87,.74),70,.36),('A5','porsche',(17.375,-6.4,1.374),180,.27),('A6','koenigsegg',(17.375,-5.98,1.374),180,.27),('A7','bugatti',(17.375,-5.56,1.374),180,.27)]:
  przed=set(b.data.objects);w_=L_*430;RM.auto_lego(LK,Mm,nm,(-w_/2,-L_*500,0,w_/2,L_*500,L_*262),kol)
  em=add(b.data.objects.new('LEGO '+nm,None));em.location=pos;em.rotation_euler.z=math.radians(kat)
  for ob in set(b.data.objects)-przed-{em}:
   if ob.parent is None:ob.parent=em
cameras={k:camera(k,v) for k,v in cams.items()}
def state(k):
 s.view_settings.exposure=.35; s.camera=cameras[k];night='Wieczor' in k;over=k.endswith('_Rzut');sky.inputs[1].default_value=.035 if night else 1.35 if over else 3.8
 if night:s.view_settings.exposure=1.12
 if k.endswith('_Noc'):sky.inputs[1].default_value=.032; s.view_settings.exposure=2.2
 for a,e in lights:
  n=a.name;low=n.startswith(('KN','LN','KC'))
  mult=(1 if low else 0) if k.endswith('_Noc') else 0 if low else (.8 if n=='K7' else .2 if n.startswith(('K6','ŁP','P5','P02.1','P3')) else .54 if 'Nauka' in k else 0) if night else .70
  if n in ('KC204','KC202','KC205'):mult=1.6 if night else .5
  a.energy=e*mult
 sa.energy=0 if k.endswith('_Noc') else 9
 mats['swiatlo'].node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value=.06 if k.endswith('_Noc') else 3.5
 for name,c in coll.items():
  c.hide_render=(name.startswith('Skos.') and over or name.startswith('Drewno.') and 'Wiezba' not in k and 'Sd-2' not in name or over and name.startswith(('OS.','W-','N-')))
  md=next((x for x in Y['dane']['tryby'] if x in k),'Sila')
  if name in Y['dane']['tryby'].get(md,{}):c.hide_render=True
  if name.split('.')[0] in Y['dane']['tryby']:c.hide_render=not name.startswith(md+'.')
  c.hide_viewport=c.hide_render
  if name=='T01' and os.getenv('BAG_PD09B')=='1':
   for ob in c.objects:ob.location.x=-1.05 if k=='06C_Rzut' else 0
  if name in ('H07','H09'):
   for ob in c.objects:
    if 'oryginal' not in ob:ob['oryginal']=ob.data.materials[0].name
    m0=ob['oryginal']
    ob.hide_render=k=='01_OknoB' and name=='H09' and max(v.co.z for v in ob.data.vertices)>.525
    mat0=('kaszmir' if 'front' in ob.name else 'len' if name=='H03' and m0 in ('glina','akcent4') else m0)
    ob.data.materials[0]=mat(mat0 if k=='01_OknoB' else m0)
  if name.startswith('ALT.'):c.hide_render=True
  if name.startswith('OTW.'):c.hide_render=k!='03_Zrzut'
  if name in ('A06','U3','A09'):
   for ob in c.objects:
    if 'front' in ob.name or 'uchwyt' in ob.name:ob.hide_render=(name=='U3' and k=='03_Szuflady') or (name=='A06' and k=='03_Zsyp_Otwarty') or (name=='A09' and k=='03_Szafka') or (name=='A06' and k=='03_Zrzut' and 'klapa' in ob.name)
    if name=='U3' and min(v.co.x for v in ob.data.vertices)>8.322 and max(v.co.z for v in ob.data.vertices)<.84:ob.hide_render=k=='03_Szuflady'
    if name=='U3' and any(t in ob.name for t in ['wysuwu','skrzynki','dno']):ob.location.x=.26 if k=='03_Szuflady' else 0
  if name.startswith('SERW.'):c.hide_render=not (k.startswith('07_Filtry') and name[-1]=='F' or k=='07_Filtry' and name[-1]=='K' or k=='07_Wymiennik' and name[-1]=='W')
  if name=='EQ.K-ZAB':
   for ob in c.objects:ob.hide_render=k=='07_Skrzynki' or k.startswith(('07_Filtry','07_Wymiennik')) and 'panel drzwi' in ob.name
  if name=='EQ.K-DRZ':
   for ob in c.objects:ob.hide_render=k=='07_Skrzynki' or ('skrzydlo' in ob.name)!=k.startswith(('07_Filtry','07_Wymiennik'))
  if name=='EQ.K-FCO':c.hide_render=k=='07_CO03'
  if name=='W-2.07':c.hide_render=k=='07_Skrzynki'
  if name in ('VAC','OS.VAC'):c.hide_render=k in ('07_RP1','07_RP1_Otwarte','07_Filtry','07_Skrzynki','07_Zabudowa')
  if name=='EQ.AHU':
   for ob in c.objects:
    ob.hide_render=k.startswith(('07_Filtry','07_Wymiennik')) and 'wizjer' in ob.name or k.startswith('07_Filtry') and 'zaślepka' in ob.name or k=='07_Wymiennik' and 'pokrywa' in ob.name
  if name=='EQ.RP1':
   for ob in c.objects:
    if 'front' in ob.name:ob.hide_render='Otwarte' in k
    if 'skrzydlo' in ob.name:ob.hide_render='Otwarte' not in k
  if name=='M04':
   for ob in c.objects:
    if 'wysuwu' in ob.name or 'front' in ob.name or 'dno' in ob.name or 'uchwyt' in ob.name:
     ob.location.x=-.36 if k=='05_Szuflady' and max(v.co.z for v in ob.data.vertices)>.51 else 0
  if name=='D04':
   for ob in c.objects:
    if any(w in ob.name for w in ['wysuwu','skrzynki','dno','front','uchwyt']) and min(v.co.x for v in ob.data.vertices)<4.435 and min(v.co.z for v in ob.data.vertices)>.40:ob.location.y=-.45 if 'Wysuw' in k else 0
  if name in ('C02','D02','M02','G02'):
   for ob in c.objects:
    if 'front' in ob.name or 'uchwyt' in ob.name:ob.hide_render='Otwarte' in k
state('09_Sila')
if 'save' in args:
 b.context.preferences.filepaths.save_version=0;b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=str(V/('Poddasze_'+Y['dane']['rewizja']+'.blend')))
folder=V if final else O/'_robocze/proby';folder.mkdir(exist_ok=True)
for k in sorted(cams,key=lambda n: (not n.startswith(('06','03_Wanna','03_WC','03_Mycie','01_Okno','05_Lozko')),n)):
 if len(args[0]) and args[0]!='all' and k not in args[0].split(','):continue
 state(k);s.render.filepath=str(folder/(k+'.png'));b.ops.render.render(write_still=True)
