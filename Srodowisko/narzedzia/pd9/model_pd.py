import os
variantB=True
pd10=os.environ.get('BAG_PD10')=='1'
os.environ['BAG_PILOT']='Srodowisko/_build/pd10' if pd10 else 'Poddasze PD09'
from bagnowka import sciezki as S
from bagnowka.model import Model
from bagnowka.budynek import Budynek,wiel
from bagnowka.ksztalt import *
from pathlib import Path
import yaml,json,csv,math,re
from shapely.geometry import Point
from shapely import affinity
S.katalogi()
O=S.PILOT
R=S.PROJEKT/'Projekt wykonawczy rev2/Zestawienia'
E=S.PROJEKT/'Projekt wnetrz/CSV'
IS=S.PROJEKT/('00_Wejscie/Projekt sanitarny' if pd10 else 'Projekt sanitarny')
def rows(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.reader(f,delimiter=';'))
def table(n,h,data):
 with open(O/'Zestawienia'/(n+'.csv'),'w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,delimiter=';');w.writerow(h.split('|') if type(h)==str else h);w.writerows(data)
def js(n,x): (O/(n+'.json')).write_text(json.dumps(x,ensure_ascii=False,indent=1,default=str),'utf8')
Y=yaml.safe_load((S.DANE/'poddasze_PD09.yaml').read_text('utf8'))
if pd10:
 from dane_pd10 import scal
 Y,pokoje=scal(Y)
m=Model(wariant='F')
m.pr['projekt'].update(rewizja=Y['rewizja'],data=Y['data'],faza='Poddasze • koordynacja')
B=Budynek(m)
if pd10:
 assert B.d==yaml.safe_load((S.PROJEKT/'01_Baza_Domu/budynek.yaml').read_text('utf8')), 'Niezgodność modelu i bazy'
B.da['slupki']['Sd-2'][2]=Y['slup']
for win in Y["pomin_okna"]:del B.d["okna_dachowe"][win]
rooms={int(k[-1]):p for k,p in B.pomieszczenia.items() if k.startswith('2.')}
hole=box(*B.d['strop_otwor'])
rooms[1]=rooms[1].difference(hole)
M=Y['meble'];eq=B.d['instalacje']['urzadzenia']
ins=json.loads((IS/'_generator/inst.json').read_text('utf8'))
V={('N-' if a['rodzaj']=='nawiew' else 'W-')+a['pom']:a.copy() for a in ins['vent'] if a['pom'].startswith('2')}
V['W-2.03']['xy']=[10560,-7120]
V['W-2.03S']['xy']=[8700,-8145]
for k,xy in Y['wentylacja'].items():V[k]['xy']=xy
flat={}
for i,(x,b,u,v,h) in Y['sufity_lokalne'].items():
 g=rooms[i].intersection(box(x,b,u,v))
 if i==6 and variantB:g=g.difference(box(13020,-12842,13445,-10947))
 if i==6:
  for a in B.da['komin']['rdzen']:g=g.difference(box(*a).buffer(15,join_style=2))
 flat[i]=g
localpanels={str(i)+'-'+str(n):wyciag(g,Y['sufity_lokalne'][i][4]+3230,Y['sufity_lokalne'][i][4]+3243,'GK')for i,pol in flat.items()for n,g in enumerate(wiel(pol))}
def room(i):return '2.0'+str(i)
def H(x,y,i):
 lim=2500 if i<=5 else Y['sufity_lokalne'][i][4] if flat[i].covers(Point(x,y)) else 9999
 return min(lim,B.z_dach(x,y)-B.da['grubosc_pion']-3230)
def pole(a):
 x,y,w,d=a[2:6];g=box(x,y,x+w,y+d)
 return g
def minH(g,i):
 return min(H(x,y,i) for p in wiel(g) for x,y in p.segmentize(30).exterior.coords)
def fmt(a):return ' × '.join(str(round(t)) for t in a)
SKRZ={'C02':[(20,497),(497,1137),(1137,1777)],'M02':[(20,530),(530,1190),(1190,1850)]} if pd10 else {}      # P-259 / 2.05: skrzydła od zachodu, odcinki od lewej krawędzi szafy
def nmod(k):
 a=M[k];return {'D02':4,'C02':3,'M02':3,'C04':3,'G02':3,'H03':3,'H06':1,'H07':1,'A06':1,'U3':3,'M05':1,**({'C07':1,'C04':2,'D02':5,'D07':1,'M07':1} if pd10 else {})}.get(k,2)
def typ(k):
 a=M[k];return a[1] in ('siedzisko','oslona','komoda','szafa','powrot','niska','umywalka','zrzut','noc') 
cuts=[]
def make(k):
 i,t,x,y,w,d,h,f,name,cost=M[k]
 col='akcent'+str(i);o=[]
 syn4=pd10 and i==4                                 # P-256: jasny dąb i stalowe uchwyty w 2.04
 corka=pd10 and i==2                                # pokój córki 2.02: jasny dąb, biały mat, fiolet/lawenda, szampański mosiądz
 syn5=pd10 and i==5                                 # pokój dziecka 3 (2.05): ciepły beż, biały mat, jasny dąb, czarne uchwyty jak w 2.04
 def p(a,b,c,e,z,v,mat='dab',r=1,n=''):
  if syn4:mat='dab_j' if mat=='dab' else 'uchwyt_s' if mat=='metal' and ('uchwyt' in n or 'chwyt' in n) else mat
  elif corka:mat='dab_j2' if mat=='dab' else 'uchwyt_2' if mat=='metal' and ('uchwyt' in n or 'chwyt' in n) else mat
  elif syn5:mat='dab_j5' if mat=='dab' else 'uchwyt_5' if mat=='metal' and ('uchwyt' in n or 'chwyt' in n) else mat
  o.append(pudlo(a,b,c,e,z,v,mat,r=r,nazwa=n))
 def u(a,b,c,e,z,v,mat,r):o.append(poducha(a,b,c,e,z,v,mat,r=r,puch=4))
 def cyl(a,b,c,e,r,mat='metal'):o.append(walec(a,b,c,e,r,mat,n=20))
 def pipe(pts,r=10,mat='metal'):o.append(rura(pts,r,mat))
 def ring(a,b,c,e,z,v,l,mat='biel',rad=50):
  g=box(a+rad,c+rad,b-rad,e-rad).buffer(rad,quad_segs=6)
  o.append(wyciag(g.difference(g.buffer(-l)),z,v,mat))
 # Lokalnie front w stronę -Y. Dla łóżka wezgłowie od zachodu.
 rot={'S':0,'N':180,'E':90,'W':270}[f] if typ(k) or t in ('fotel','biurko','lustro') else 0
 if t=='sen':rot={'W':0,'E':180,'S':90}[f]
 if t=='bieg':rot=180 if f=='N' else 0
 if t=='orbitrek':rot=90 if f=='N' else 270
 if t in ('ekran','otwarte','witryna') and f=='N':rot=180
 if t in ('hantle','talerze','grpark'):rot=180 if f=='W' else 0
 if t=='b500':rot={'N':0,'S':180,'E':90,'W':270}[f]
 syn=pd10 and i==4                                  # P-256: pokój 2.04, biel, granat i jasny dąb jak podłoga
 if rot%180:w,d=d,w
 def des(a,b,c,e,z,v,mat,label):
  p(a,b,c,e,z,v,mat,1,label);cuts.append([k,1,label,b-a,e-c,v-z,mat])
 def soft(a,b,c,e,r):
  return box(a+r,c+r,b-r,e-r).buffer(r,quad_segs=12)
 def fluted(a,b,y0,z,h,step=22,mat='dab'):
  for l in range(a,b-step+1,step):p(l,l+step-4,y0-7,y0,z,h,mat,2)
 if k=='U3':
  # Umywalka od strony wschodniej, oś lokalna w stronę północy.
  for a in [0,1181,1200,1651,1670,w-19]:des(a,a+19,30,d,299,841,'dab','bok')
  for a,b in [(19,1181),(1219,1651),(1689,w-19)]:des(a,b,32,d,299,318,'dab','wieniec')
  for z in [322,579]:
   des(1203,1667,9,28,z,z+244,'dab','front')
   p(1340,1530,0,9,z+215,z+225,'mosiadz',3,'uchwyt')
   des(1234,1636,40,440,z+19,z+31,'len','dno')
   for a in [1234,1624]:des(a,a+12,40,440,z+31,z+175,'len','bok wysuwu')
   for b in [40,428]:des(1246,1624,b,b+12,z+31,z+175,'len','czoło skrzynki')
  des(1689,w-19,32,d-28,560,579,"dab","półka")
  # Ostatni fragment stanowi nieruchomą blendę za powrotem WC.
  for a in [1290,1480]:u(a,a+153,112,413,870,933,'len',24)
  p(1715,2140,84,446,870,887,'dab',7)
  for j in range(3):cyl(1810+j*101,234,887,1035-j*29,40,['len','mech','glina'][j])
  for l,z in enumerate([322,579]):
   des(3,1197,9,28,z,z+244,'dab','front')

   p(494,706,0,9,z+215,z+225,'mosiadz',3,'uchwyt')
   if l:
    for a,b in [(39,254),(946,1161)]:
     des(a,b,39,427,z+20,z+32,'len','dno')
     for u0 in [a,b-12]:des(u0,u0+12,39,427,z+32,z+182,'len','bok wysuwu')
     for v0 in [39,198,415]:des(a+12,b-12,v0,v0+12,z+32,z+148,'len','czoło skrzynki')
   else:
    des(39,1161,39,366,z+16,z+28,'len','dno')
    for l0 in [39,490,810,1149]:des(l0,l0+12,39,366,z+28,z+195,'len','bok wysuwu')
    for a,b in [(51,490),(502,810),(822,1149)]:des(a,b,354,366,z+28,z+195,'len','czoło skrzynki')
  # Oddzielna wnęka techniczna i misa z promieniami zamiast pełnej płyty za frontem.
  p(19,w-19,30,45,566,579,'antracyt')
  p(19,w-19,30,45,823,841,'antracyt')
  opening=soft(309,891,62,440,64)
  o.append(wyciag(soft(-3,w+3,-6,d,15).difference(opening),841,870,'kamien'))
  o.append(wyciag(opening.buffer(12).difference(opening),706,841,'biel'))
  o.append(wyciag(opening.buffer(12),697,710,'biel'))
  cyl(600,313,710,715,29,'mosiadz')
  pipe([(600,313,697),(600,313,626),(600,488,626),(600,488,550),(600,530,550)],20,'metal')
  cyl(600,483,870,1090,17,'mosiadz');pipe([(600,483,1080),(600,316,1080),(600,316,1054)],14,'mosiadz')
  cyl(662,484,870,915,21,'mosiadz')
  for a,h0 in [(123,1015),(209,975)]:
   cyl(a,395,870,h0,32,'mech');cyl(a,395,h0,h0+24,15,'mosiadz');p(a-6,a+39,389,401,h0+24,h0+31,'mosiadz')

  p(65,w-65,66,79,293,299,'swiatlo')
 elif k=='A06':
  # Oś pionu w układzie mebla skierowanego na zachód. Wrzut ponad cokołem.
  cx=y+w-Y['zsyp']['os'][1];cy=Y['zsyp']['os'][0]-x
  # przerwa w cokole na przejście DN300
  o.append(wyciag(box(10,32,w-10,d-8).difference(Point(cx,cy).buffer(173)),0,85,'kamien'))
  for a in [0,w-18]:des(a,a+18,26,d,85,h,'dab','bok')
  for z in [1015,1308,1670,h-19]:des(18,w-18,29,d-12,z,z+18,'dab','półka')
  des(18,w-18,d-12,d,85,h,'dab','plecy')
  for z,v in [(89,575),(579,977),(981,1012),(1329,h-3)]:
   des(3,w-3,7,26,z,v,'dab','front')
   if z!=579:fluted(7,w-7,7,z+1,v-1,24)
  for a in [74,315]:
   for j in range(3):u(a,a+196,53,393,1035+j*78,1108+j*78,'len' if a==74 else 'akcent1',26)
  p(45,w-45,49,60,1300,1308,'swiatlo')
  p(185,415,0,7,883,895,'mosiadz',3,'uchwyt');o.append(walec_y(516,912,-1,7,11,'metal'))
  ring(cx-154,cx+154,cy-154,cy+154,0,540,4,'metal',153)
  o.append(wyciag([(29,600),(29,610),(cy-148,540),(cy-148,530)],cx-150,cx+150,'metal','yz'))
  for xx in (cx-154,cx+150):p(xx,xx+4,30,cy+154,540,955,'metal')
  p(cx-150,cx+150,cy+150,cy+154,540,955,'metal')
  for a in [-6,w]:p(a,a+6,3,d,85,h,'kamien')
 elif t=='przegroda':
  # Bez drewna od strony natrysku. Krawędź wnęki otwarta na łazienkę.
  for a,b in [(0,770),(1070,1100),(1410,1440),(1740,h)]:p(0,w,0,d,a,b,'kamien',2)
  p(0,w,-20,0,0,2000,'kamien');p(0,w,0,24,770,1740,'kamien');p(0,w,d-24,d,770,1740,'kamien');p(w-32,w,24,d-24,770,1740,'kamien')
  for j in range(3):
   for l in range(2):
    a=119+124*l;z=[770,1100,1440][j]
    cyl(a,95,z,z+159+l*40,34,['mech','len','glina'][(l+j)%3]);cyl(a,95,z+159+l*40,z+185+l*40,17,'mosiadz')
 elif t=='siedzisko':
  # H03 (P-250, P-251): siedzisko nad tunelem kanałów, od ściany strychu do pionu SP12a. Lokalnie x wzdłuż ściany (0 = południe), y od lica w głąb.
  # Blat na H 340 to przedłużenie parapetu O8; za materacem zostaje półka 200.
  mt=d-206
  p(4,w-4,48,66,0,80,'grafit')
  p(20,w-20,40,48,58,70,'swiatlo')
  p(0,w,22,d,318,336,'kaszmir');p(0,w,0,30,336,344,'dab');p(0,w,30,d,336,340,'kaszmir')
  des(2,w-2,3,22,84,316,'kaszmir','płyta czołowa')     # P-251: stała zabudowa, jedna płyta bez podziału
  # P-263: jeden materac, miękkie poduszki i pled w kolorach holu.
  from hol_201 import poduszka,pled
  u(3,w-3,6,mt,344,432,'akcent_h_owies',26)
  for q,yy,s,hh,t,m0,st,poch,kat in ((142,372,600,500,190,'akcent_h_szalwia',1,10,0),(300,300,480,440,170,'akcent_h_krem',1,17,7),
    (w-142,372,600,500,190,'akcent_h_szalwia',-1,10,0),(w-305,440,460,330,150,'akcent_h_piasek',-1,20,-8)):
   o.append(poduszka(q,yy,s,hh,t,m0,st,poch,kat))
  o.append(pled(w/2+90,w/2+430,'akcent_h_pled'))
  q=w/2-250
  for j,(m0,s) in enumerate((('akcent_h_szalwia',0),('len',9),('akcent_h_piasek',-6))):p(q+s,q+210+s,d-180+s/2,d-40+s/2,341+j*17,356+j*17,m0,1)
  o.append(toczony(q+330,d-105,[(0,341),(34,341),(39,365),(39,419),(35,419),(35,347),(0,347)],'kaszmir',n=36))
 elif t=='oslona':
  des(0,w,0,d,420,450,'dab','blat')
  for a in [0,w-18]:des(a,a+18,30,d-24,0,420,'dab','bok')
  des(2,w-2,8,27,6,416,'dab','front')
  if k=='H09':
   for j in range(3):p(388,664,39,192,450+23*j,472+23*j,['len','glina','akcent1'][j],3)
   o.append(toczony(254,129,[(0,450),(50,450),(73,513),(66,577),(38,622),(38,650),(0,650)],'glina',n=36))
   for j in range(9):
    a=244+109*math.cos(j);b=116+47*math.sin(j)
    pipe([(254,129,633),(a,b,812+j*18)],2,'mech')
    g=affinity.scale(Point(0,0).buffer(1,quad_segs=10),21,58)
    o.append(wyciag(g,-2,2,'mech').T(np.array(rotm('z',j*47))@np.array(rotm('x',55)),[a,b,812+j*18]))
  else:
   for j in range(4):p(45+j*47,84+j*47,55,195,451,614+26*(j%3),['glina','len','mech','akcent1'][j],3)
 elif t=='komoda':
  for j in range(1):
   a=0;b=w
   des(a,b,50,d-25,0,85,'grafit','cokół')
   for l in (a,b-18):des(l,l+18,25,d-20,85,h-30,'len','bok')
   for z in (85,h-48):des(a+18,b-18,25,d-29,z,z+18,'len','wieniec')
   des(a+18,b-18,d-29,d-20,85,h-30,'len','plecy')
   for z in (88,458):
    des(a+2,b-2,2,21,z,z+366,'kaszmir','front')
    p(a+161,b-161,-11,2,z+310,z+323,'dab',3,'uchwyt')
    for l in (a+31,b-47):des(l,l+16,27,477,z+30,z+312,'dab','bok wysuwu')
    for l in (27,461):des(a+47,b-47,l,l+16,z+30,z+312,'dab','czoło skrzynki')
    des(a+47,b-47,43,461,z+30,z+42,'len','dno')
  des(0,w,0,d,h-30,h,'dab','blat')
  for j in range(3):p(71,338,96,274,h+23*j,h+22+23*j,['akcent5','len','glina'][j],4)
 elif t=='regal':
  for a in [0,d-18,d/2-9]:des(0,w,a,a+18,50,h-20,'dab','bok')
  for z in [50,385,720]:des(0,w,18,d/2-9,z,z+18,'dab','półka') if z!=720 else des(0,w,0,d,z,z+20,'dab','blat')
  for z in [50,385]:des(0,w,d/2+9,d-18,z,z+18,'dab','półka')
  p(10,w-20,12,d-12,0,50,'grafit')
  for j in range(5):cyl(158,123+j*121,403,619,39,'mech');cyl(158,123+j*121,619,655,22,'metal')
  for j in range(3):u(33,264,911,1330,405+85*j,486+85*j,'len',23)
 elif syn and t=='szafa':
  # P-259: szafa od ściany do ściany wnęki, trzy segmenty. Dwa szersze: pojedyncze drzwi nad dwiema szufladami (wieszak, półki).
  # Trzeci, węższy, przy wejściu: półki od góry do dołu za jednymi drzwiami. Lokalne x=0 to wschód. Czoło 10 mm za licem ściany.
  p(0,w,55,73,0,80,'fronty',0,'cokół')
  for a in (0,w-20):p(a,a+19,1,40,0,h,'fronty',0,'listwa przyścienna')
  p(20,w-20,1,20,2432,h,'fronty',0,'listwa sufitowa')
  for (g0,g1),rodz in zip(SKRZ[k][::-1],('wieszak','półki','wąski')):
   a,c=w-g1,w-g0;m=c-a;sz=rodz!='wąski'
   for q in (a,c-18):des(q,q+18,21,d-10,80,2430,'front_j','bok')
   for z in ((80,664,2412) if sz else (80,2412)):des(a+18,c-18,21,d-18,z,z+18,'front_j','wieniec')
   des(a+18,c-18,d-18,d-10,80,2430,'front_j','plecy')
   if sz:
    for z in (84,376):
     des(a+1.5,c-1.5,1,20,z,z+289,'fronty','czoło szuflady');p(a+m/2-90,a+m/2+90,-13,1,z+240,z+250,'metal',3,'chwyt szuflady')
     for q in (a+31,c-47):des(q,q+16,24,545,z+25,z+225,'len','bok wysuwu')
     for q in (24,529):des(a+47,c-47,q,q+16,z+25,z+225,'len','czoło skrzynki')
     des(a+47,c-47,40,529,z+25,z+37,'len','dno')
   des(a+1.5,c-1.5,1,20,668 if sz else 84,2428,'fronty','front drzwi')
   x0=c-42 if rodz=='wieszak' else a+32;p(x0,x0+10,-15,1,1000,1240,'metal',3,'uchwyt')
   if rodz=='wieszak':                               # drążek przestawny 1500 / 1750 / 2000
    des(a+18,c-18,40,d-20,2060,2078,'front_j','półka')
    pipe([(a+18,d/2,1750),(c-18,d/2,1750)],13)
    for q in range(8):
     x0=a+68+q*64;p(x0,x0+34,120,560,1080+q%3*70,1690,['len','akcent4','granat_m','lego_k','biel'][q%5],12)
     pipe([(x0+17,d/2,1690),(x0+17,d/2,1765)],3)
   else:
    P=(1010,1330,1650,1970) if sz else (400,720,1040,1360,1680,2000);n=2 if sz else 1
    for z in P:des(a+18,c-18,40,d-20,z,z+18,'front_j','półka')
    L=(m-36-60)/n
    for q,z in enumerate(((684,)+tuple(v+20 for v in P[:3])) if sz else (100,)+tuple(v+20 for v in P[:4])):
     for r0 in range(n):
      if not sz and q in (0,3):p(a+48,c-48,95,500,z,z+215,'len' if q else 'akcent4',14);continue      # pudełka w wąskim segmencie
      for s0 in range(3-(q+r0)%2):p(a+48+r0*L,a+36+(r0+1)*L,110,500,z+s0*52,z+s0*52+46,['akcent4','len','granat_m','biel','lego_k'][(q+r0+s0)%5],14)
 elif corka and t=='szafa':
  # 2.02: szafa 3-modułowa do sufitu: 2×840 (półki + 2 szuflady, wieszak + 2 szuflady) + 580 na długie sukienki (bez szuflad).
  # Uwaga: rot=180 -> lokalne x=0 to Wschód (przy łóżku), x=w to Zachód (przy drzwiach).
  p(0,w,55,73,0,80,'fronty2',0,'cokół')
  for a in (0,w-20):p(a,a+20,1,40,0,h,'fronty2',0,'listwa przyścienna')
  p(20,w-20,1,20,2432,h,'fronty2',0,'listwa sufitowa')
  moduly=[(20,600,'sukienki'),(600,1440,'wieszak'),(1440,2280,'polki')]
  for a,c,rodz in moduly:
   mw=c-a
   for q in (a,c-18):des(q,q+18,21,d-10,80,2430,'front_j2','bok')
   for z in ((80,2412) if rodz=='sukienki' else (80,664,2412)):des(a+18,c-18,21,d-18,z,z+18,'front_j2','wieniec')
   des(a+18,c-18,d-18,d-10,80,2430,'front_j2','plecy')
   if rodz=='sukienki':
    # Węższy moduł 580 pełnej wysokości na długie sukienki (prześwit ~1900 mm) + górna półka na torebki/pudełka
    des(a+18,c-18,40,d-20,2110,2128,'front_j2','półka')
    pipe([(a+18,d/2,2005),(c-18,d/2,2005)],13,'uchwyt_2')
    des(a+1.5,c-1.5,1,20,84,2428,'fronty2','front drzwi')
    p(c-42,c-32,-15,1,1000,1240,'metal',3,'uchwyt')
    for q in range(6):
     x0=a+62+q*78;dol_s=330+(q%3)*75
     p(x0,x0+42,115,525,dol_s,1945,['fiolet_c','wrzos','lawenda','krem_2','akcent2','fiolet_c'][q],16)
     pipe([(x0+21,d/2,1945),(x0+21,d/2,2018)],3,'uchwyt_2')
    # Pudełka/torebki na górnej półce
    p(a+45,a+255,95,430,2128,2290,'lawenda',8);p(a+295,c-50,115,410,2128,2315,'fiolet_c',8)
   else:
    # Dwa szersze moduły po 840 mm: każdy z dwiema szufladami na dole + podwójne drzwi nad szufladami
    for z in (84,376):
     des(a+1.5,c-1.5,1,20,z,z+289,'fronty2','czoło szuflady');p(a+mw/2-90,a+mw/2+90,-13,1,z+240,z+250,'metal',3,'chwyt szuflady')
     for q in (a+31,c-47):des(q,q+16,24,525,z+25,z+225,'len','bok wysuwu')
     for q in (24,509):des(a+47,c-47,q,q+16,z+25,z+225,'len','czoło skrzynki')
     des(a+47,c-47,40,509,z+25,z+37,'len','dno')
    for q in (0,1):
     des(a+q*mw/2+1.5,a+(q+1)*mw/2-1.5,1,20,668,2428,'fronty2','front drzwi')
     x0=a+mw/2+(26 if q else -36);p(x0,x0+10,-15,1,1000,1240,'metal',3,'uchwyt')
    if rodz=='wieszak':
     des(a+18,c-18,40,d-20,2070,2088,'front_j2','półka')
     pipe([(a+18,d/2,1840),(c-18,d/2,1840)],13,'uchwyt_2')
     for q in range(10):
      x0=a+65+q*72;p(x0,x0+36,120,520,1080+(q%3)*75,1780,['krem_2','lawenda','akcent2','wrzos','fiolet_c','lila_j'][q%6],12)
      pipe([(x0+18,d/2,1780),(x0+18,d/2,1853)],3,'uchwyt_2')
     p(a+60,a+380,100,450,2088,2275,'lila_j',10);p(a+430,c-60,100,450,2088,2260,'lawenda',10)
    else:
     for z in (1010,1330,1650,1970):des(a+18,c-18,40,d-20,z,z+18,'front_j2','półka')
     for q,z in enumerate((684,1030,1350,1670)):
      for r0 in range(3):
       for s0 in range(3-(q+r0)%2):p(a+42+r0*255,a+255+r0*255,110,485,z+s0*52,z+s0*52+46,['lawenda','krem_2','akcent2','wrzos','fiolet_c'][(q+r0+s0)%5],14)
     # Kosze na przybory plastyczne na najwyższej półce
     p(a+55,a+395,90,460,1988,2220,'akcent2',10);p(a+435,c-55,90,460,1988,2220,'lila_j',10)
 elif syn5 and t=='szafa':
  # 2.05: biała szafa na całą wnękę do sufitu, 3 segmenty jak C02 w 2.04.
  # f='S' (rot=0): lokalne x=0 to zachód (przy wejściu: wąski 510 same półki), x=w to wschód (przy oknie: 660 wieszak + 2 szuflady).
  p(0,w,55,73,0,80,'fronty5',0,'cokół')
  for a in (0,w-20):p(a,a+20,1,40,0,h,'fronty5',0,'listwa przyścienna')
  p(20,w-20,1,20,2432,h,'fronty5',0,'listwa sufitowa')
  for (a,c),rodz in zip(SKRZ[k],('wąski','półki','wieszak')):
   mw=c-a;sz=rodz!='wąski'
   for q in (a,c-18):des(q,q+18,21,d-10,80,2430,'front_j5','bok')
   for z in ((80,664,2412) if sz else (80,2412)):des(a+18,c-18,21,d-18,z,z+18,'front_j5','wieniec')
   des(a+18,c-18,d-18,d-10,80,2430,'front_j5','plecy')
   if sz:
    for z in (84,376):
     des(a+1.5,c-1.5,1,20,z,z+289,'fronty5','czoło szuflady');p(a+mw/2-90,a+mw/2+90,-13,1,z+240,z+250,'metal',3,'chwyt szuflady')
     for q in (a+31,c-47):des(q,q+16,24,535,z+25,z+225,'len','bok wysuwu')
     for q in (24,519):des(a+47,c-47,q,q+16,z+25,z+225,'len','czoło skrzynki')
     des(a+47,c-47,40,519,z+25,z+37,'len','dno')
   des(a+1.5,c-1.5,1,20,668 if sz else 84,2428,'fronty5','front drzwi')
   x0=a+32 if rodz=='wieszak' else c-42;p(x0,x0+10,-15,1,1000,1240,'metal',3,'uchwyt')
   if rodz=='wieszak':
    des(a+18,c-18,40,d-20,2060,2078,'front_j5','półka')
    pipe([(a+18,d/2,1750),(c-18,d/2,1750)],13,'uchwyt_5')
    for q in range(8):
     x0=a+68+q*66;p(x0,x0+34,120,545,1080+q%3*70,1690,['krem_5','akcent5','bez_c','bez_j','terak_5'][q%5],12)
     pipe([(x0+17,d/2,1690),(x0+17,d/2,1765)],3,'uchwyt_5')
    p(a+65,c-65,100,450,2078,2260,'bez_j',10)
   else:
    P=(1010,1330,1650,1970) if sz else (400,720,1040,1360,1680,2000);n=2 if sz else 1
    for z in P:des(a+18,c-18,40,d-20,z,z+18,'front_j5','półka')
    L=(mw-36-60)/n
    for q,z in enumerate(((684,)+tuple(v+20 for v in P[:3])) if sz else (100,)+tuple(v+20 for v in P[:4])):
     for r0 in range(n):
      if not sz and q in (0,3):p(a+48,c-48,95,490,z,z+215,'bez_j' if q else 'bez_c',14);continue
      for s0 in range(3-(q+r0)%2):p(a+48+r0*L,a+36+(r0+1)*L,110,490,z+s0*52,z+s0*52+46,['akcent5','krem_5','bez_c','bez_j','terak_5'][(q+r0+s0)%5],14)
 elif t=='oparcie':
  # Tapicerowane panele przy łóżku, pionowe pola na płycie z listwą do zdejmowania.
  wzd=w>d;L=max(w,d);n=round(L/255);tmat='tapicer2' if corka else 'tapicer5' if syn5 else 'tapicer';pmat='front_j2' if corka else 'front_j5' if syn5 else 'front_j'
  for j in range(n):
   a,c=j*L/n+1,(j+1)*L/n-1
   if wzd and f=='N':p(a,c,0,18,290,h-6,pmat,0,'płyta');u(a,c,18,d,284,h,tmat,20)
   elif wzd:p(a,c,d-18,d,290,h-6,pmat,0,'płyta');u(a,c,0,d-18,284,h,tmat,20)
   elif f=='E':p(w-18,w,a,c,290,h-6,pmat,0,'płyta');u(0,w-18,a,c,284,h,tmat,20)
   else:p(0,18,a,c,290,h-6,pmat,0,'płyta');u(18,w,a,c,284,h,tmat,20)
 elif t=='kacik':
  # 2.02: kącik chillout pod oknem O8 (x=0..680 w głąb pokoju, y=0..1400 od ściany południowej ku biurku).
  # Ażurowa ława na nogach H=175 (swobodny przepływ ciepła z CO03.02), materac na H=315 (równo z dolnym ramiakiem O8), oparcie na południu.
  for lx in (24,w-70):
   for ly in (24,d-70):p(lx,lx+46,ly,ly+46,0,182,'dab_j2',6,'noga')
  for a0,b0,c0,e0 in [(18,w-18,18,52),(18,w-18,d-52,d-18),(18,52,52,d-52),(w-52,w-18,52,d-52)]:p(a0,b0,c0,e0,152,200,'dab_j2',4,'rama')
  for sy in range(80,int(d-60),95):p(48,w-48,sy,sy+58,182,198,'dab_j2',2,'szczebel')
  # Gruby miękki materac wrzosowy z lamówką
  u(6,w-6,6,d-6,198,314,'tapicer2',30)
  # Wysokie miękkie oparcie przy ścianie południowej (y=0..170)
  u(14,w-14,10,168,312,828,'tapicer2',52)
  # Wałek podłokietnikowy przy północnym końcu (od strony biurka)
  o.append(walec_x(d-92,386,48,w-48,72,'lawenda',n=32))
  # Cztery warstwowe poduszki dekoracyjne (śliwka, lawenda, krem i poduszka z kocimi uszkami!)
  for px,py,sz,ang,pm in [(w*0.30,225,380,14,'fiolet_c'),(w*0.70,225,365,-14,'lawenda'),(w*0.48,300,320,6,'krem_2'),(175,355,290,46,'lila_j')]:
   c0=poducha(-sz/2,sz/2,-58,58,0,sz,pm,r=54,puch=16)
   o.append(c0.T(np.array(rotm('z',ang))@np.array(rotm('x',-16)),[px,py,316]))
  # Mała ozdobna poduszka z kocimi uszkami na froncie oparcia
  c_kot=poducha(-115,115,-42,42,0,210,'wrzos',r=42,puch=14)
  o.append(c_kot.T(np.array(rotm('z',-8))@np.array(rotm('x',-18)),[w*0.56,385,316]))
  for ux in (-76,76):
   ear=pudlo(ux-26,ux+26,-16,16,188,244,'wrzos',r=8)
   o.append(ear.T(np.array(rotm('z',-8))@np.array(rotm('x',-18)),[w*0.56,385,316]))
  # Miękki śliwkowy pled przewieszony przez przednią krawędź ławy
  p(w-210,w+6,620,960,312,324,'fiolet_c',5);p(w-4,w+10,620,960,105,322,'fiolet_c',5)
  for j in range(10):p(w-1,w+7,632+j*34,642+j*34,76,108,'lawenda',1)
  # Drewniana tacka chillout z kubkiem herbaty i książką na północnej części ławy
  p(150,470,1010,1245,314,328,'dab_j2',8)
  p(178,350,1045,1210,328,348,'lawenda',3);p(184,344,1052,1204,348,364,'krem_2',2)
  o.append(toczony(408,1130,[(0,328),(34,328),(39,356),(39,408),(35,408),(35,335),(0,335)],'fiolet_c',n=30))
 elif typ(k):
  n=nmod(k);L=w/n;z0=300 if t=='umywalka' else 100
  def board(a,b,c,e,z,v,mat,label):
   p(a,b,c,e,z,v,mat,1,label);cuts.append([k,j+1,label,round(b-a,2),round(e-c,2),round(v-z,2),mat])
  for j in range(n):
   a=j*L;b=a+L;top=h-30 if t=='powrot' else h-(20 if t in ('umywalka','zrzut') else 0)
   if z0==100:board(a,b,50,d-25,0,z0,'fronty5' if syn5 else 'grafit','cokół')
   for q in (a,b-18):board(q,q+18,20,d-25,z0,top,'fronty2' if corka else 'fronty5' if syn5 else 'fronty' if syn else 'len','bok')
   for q in (z0,top-18):
    if t not in ('zrzut','umywalka'):board(a+18,b-18,20,d-33,q,q+18,'front_j2' if corka else 'front_j5' if syn5 else 'len','wieniec')
   board(a+18,b-18,d-33,d-25,z0,top,'front_j2' if corka else 'front_j5' if syn5 else 'len','plecy')
   if t=='szafa':
    for v in ([520,min(1900,h-285)] if j%2==0 else [380,710,1040,1370,1700,2010]):
     if v+36<h:board(a+18,b-18,44,d-33,v,v+18,'dab','półka')
    if not j%2:pipe([(a+18,d/2,min(1790,h-385)),(b-18,d/2,min(1790,h-385))],13)
    for q in range(5):p(a+24+q*45,a+64+q*45,95,d-60,545,579,['len',col,'glina'][q%3])
   if t=='biblioteka' or (t=='niska' and j==0 and k not in ('A10','G02')):
    board(a+18,b-18,24,d-33,410,428,'dab','półka')
    for q in range(8):p(a+25+q*37,a+57+q*37,35,248,430,635+q%3*26,['len',col,'glina','grafit'][q%4])
   else:
    heights=[z0+1.5,top-4]
    if t in ('niska','noc','umywalka','powrot'):heights.insert(1,(z0+top)/2)
    for q,(z,v) in enumerate(zip(heights,heights[1:])):
     board(a+1.5,b-1.5,0,19,z+(1.5 if q else 0),v-(1.5 if q<len(heights)-2 else 0),'fronty2' if corka else 'fronty5' if syn5 else 'fronty' if syn else 'dab' if t=='zrzut' or (t=='szafa' and j==0) else 'kaszmir','front')
     if t=='powrot' or k=='A10':
      lo=z+30;hi=v-27;r=Y['wysuw'][k]+24
      for l in [a+31,b-47]:board(l,l+16,24,r,lo,hi,'dab','bok wysuwu')
      for l in [24,r-16]:board(a+47,b-47,l,l+16,lo,hi,'dab','czoło skrzynki')
      board(a+47,b-47,40,r-16,lo,lo+12,'len','dno')
      p(a+L/2-72,a+L/2+72,-13,0,v-41,v-31,'metal' if (syn or corka) else 'dab',3,'uchwyt')
     if t=='szafa':p(b-42,b-28,-17,0,840,1200,'metal',3,'uchwyt')
   if t=='powrot' and j==0:
    board(0,w,0,d,710,740,'dab_j2' if corka else 'dab_j' if syn else 'dab','blat')
    if i!=5 and not syn:p(65,w-65,31,42,87,98,'swiatlo')
    for l in range(0 if (syn or corka) else 3):p(w/2-145,w/2+125,198,d-89,h+26*l,h+25+26*l,[col,'len','glina'][l],4)
    for l in range(0 if k=='M03' or syn or corka else 6):
     a=w/2+187+30*l
     p(a,a+27,d-253,d-55,h,h+190+l%3*32,[col,'len','dab','glina'][l%4],2)
     p(a+3,a+24,d-255,d-253,h+32,h+45,'len')
   if t=='noc':
    if syn:p(70,230,60,280,h,h+22,'lego_k',0);p(82,222,72,262,h+22,h+36,'len',0);p(w/2-60,w/2+60,-13,0,h-60,h-50,'metal',3,'uchwyt')
    if syn:         # P-256: lampka stojąca, nic na ścianie
     cyl(268,250,h,h+16,62,'biel');cyl(268,250,h+16,h+250,6,'metal');o.append(toczony(268,250,[(0,h+338),(34,h+334),(70,h+300),(88,h+240),(85,h+240),(66,h+296),(0,h+326)],'biel',n=40));cyl(268,250,h+256,h+300,26,'swiatlo')
    if corka:       # 2.02: lampka ceramiczna lawendowa ze szampańskim mosiądzem i ciepłym abażurem, bez wiercenia tapety
     p(w/2-60,w/2+60,-13,0,h-60,h-50,'metal',3,'uchwyt');p(w/2-60,w/2+60,-13,0,h-232,h-222,'metal',3,'uchwyt')
     p(46,190,62,250,h,h+18,'fiolet_c',2);p(54,182,70,240,h+18,h+32,'lawenda',2)
     o.append(toczony(245,225,[(0,h),(52,h),(66,h+55),(58,h+118),(28,h+152),(0,h+156)],'lawenda',n=36))
     cyl(245,225,h+154,h+215,7,'uchwyt_2')
     o.append(toczony(245,225,[(0,h+335),(76,h+332),(96,h+192),(92,h+192),(73,h+326),(0,h+328)],'krem_2',n=40))
     cyl(245,225,h+218,h+272,26,'swiatlo')
    if syn5:        # 2.05: biała szafka nocna z czarnymi uchwytami i beżowo-kremową lampką stojącą (bez kinkietu)
     p(w/2-60,w/2+60,-13,0,h-60,h-50,'metal',3,'uchwyt');p(w/2-60,w/2+60,-13,0,h-232,h-222,'metal',3,'uchwyt')
     p(46,195,62,255,h,h+18,'bez_c',2);p(54,187,70,245,h+18,h+32,'bez_j',2)
     o.append(toczony(245,230,[(0,h),(52,h),(64,h+52),(56,h+116),(28,h+150),(0,h+154)],'akcent5',n=36))
     cyl(245,230,h+152,h+212,7,'uchwyt_5')
     o.append(toczony(245,230,[(0,h+332),(76,h+329),(96,h+190),(92,h+190),(73,h+323),(0,h+325)],'krem_5',n=40))
     cyl(245,230,h+216,h+270,26,'swiatlo')
    for v in range(0 if (syn or corka or syn5) else 3):p(56,269,51,294,h+v*26,h+v*26+25,[col,'len','glina'][v])
    if not syn and not corka and not syn5:cyl(160,170,h+78,h+88,45,'metal');cyl(160,170,h+88,h+246,9);cyl(160,170,h+221,h+339,77,'len')
 elif t=='sen':
  # wymienne poduszki, oprawa z klipsem i tekstylia
  for l in [60,d/2+10]:
   u(98,470,l,l+660,460,641,'biel',72)
   u(327,590,l+88,l+560,505,748,(('fiolet_c' if l==60 else 'lawenda') if corka else ('bez_c' if l==60 else 'bez_j') if syn5 else (col if l==60 else 'len')),76)
  for l in range(110,2000,85):p(l,l+68,33,d-33,241,266,'dab')
  p(55,w-32,d/2-26,d/2+26,185,241,'metal')
  if not syn and not corka and not syn5:
   pipe([(60,91,883),(186,92,898),(305,169,803)],9)
   cyl(306,171,712,809,58,'metal');cyl(306,171,709,714,49,'swiatlo')
  # Grafiki na ścianie przy wezgłowiu. Lokalna oś X biegnie w stronę nóg.
  if i!=5 and not syn and not corka:
   for j in range(2):
    b=320+420*j
    p(-75 if i==2 else -45,20,b,b+369,995,1370,'dab',3)
    p(20,22,b+12,b+357,1007,1358,'len')
    g=Point(1180,b+188).buffer(120,quad_segs=18)
    o.append(wyciag(g,-24,-22,col if not j else 'korek').T(rotm('y',-90),[0,0,0]))
    for l in range(4):p(24,26,b+74+l*59,b+94+l*59,1085,1162+l*25,'glina' if j else 'dab')
  bez_zagl=syn or corka or syn5
  for a in [0,w-55]:
   for b in [0,d-55]:p(a,a+55,b,b+55,0,920 if a==0 and not bez_zagl else 320)
  for b in (0,d-32):p(55,w-55,b,b+32,200,320)
  for v in () if bez_zagl else (475,655,840):p(0,34,55,d-55,v,v+78)
  if bez_zagl:p(0,30,55,d-55,200,320)
  p(w-30,w,55,d-55,200,320)
  u(53,w-37,40,d-40,267,466,'biel',55);u(550,w-25,10,d-10,440,555,'lila_j' if corka else 'krem_5' if syn5 else 'len',50)
  u(1480,1930,1,d-1,541,585,'fiolet_c' if corka else 'bez_c' if syn5 else col,18)
  for v in range(1510,1900,36):p(v,v+4,18,d-18,584,586,'lawenda' if corka else 'bez_j' if syn5 else 'len')
 elif t=='gk':
  # Dwa lica obudowy do przecięcia obu połaci, słup w pustce.
  panels=[box(x,y,x+25,y+d-25),box(x,y+d-25,x+w,y+d),box(x+25,y,x+w-25,y+25),box(x+w-25,y,x+w,y+d-25)]
  if k=='T17':panels=[box(x,y,x+25,y+d),box(x+25,y,x+w,y+25),box(x+w-25,y,x+w,y+40)]
  if k=='M06' and variantB:panels=panels[:2]
  for g in panels:
   for n,(po,func) in B.polacie.items():
    for poly in wiel(g.intersection(po)):
     if poly.area>1:
      q=wyciag(poly,0,1,'tynk')
      for v0 in q.V:
       if v0[2]>.5:v0[2]=(min(H(v0[0],v0[1],i),2650) if k=='T17' else H(v0[0],v0[1],i))-1
      o.append(q.T(None,[-x,-y,0]))
  if k!='T17':p(0,w,d-4,d,0,70,'len')
 elif t=='stolik':
  cyl(w/2,d/2,0,19,141,'grafit');cyl(w/2,d/2,19,h-28,32,'dab')
  cyl(w/2,d/2,h-28,h,167,'dab');p(68,254,60,293,h,h+28,col)
 elif t in ('biurko','naroznik'):
  def slab(a,b,c,e,z,v,label):
   p(a,b,c,e,z,v,'dab_j' if syn else 'dab',3,label);cuts.append([k,1,label,b-a,e-c,v-z,'dab_j' if syn else 'dab'])
  slab(0,w,0,d,710,740,'blat')
  if t=='naroznik':
   slab(27,w-27,45,63,0,710,'podpora')
  else:
   pass
 if t=='biurko':
  if k=='M04':
   if syn5:
    # 2.05: zgrabny biały matowy kontener 3 szuflad (szer. 480 mm) na południowym końcu blatu + biały cokół + czarne matowe uchwyty
    for a in (w-480,w-18):des(a,a+18,22,d-25,80,710,'fronty5','bok')
    for b in (80,692):des(w-462,w-18,22,d-25,b,b+18,'front_j5','wieniec')
    des(w-462,w-18,d-33,d-25,80,710,'front_j5','plecy')
    for j in range(3):
     b=84+208*j
     des(w-478,w-2,3,22,b,b+204,'fronty5','front')
     for a in (w-448,w-44):des(a,a+14,26,520,b+28,b+162,'len','bok wysuwu')
     for q in (26,506):des(w-434,w-44,q,q+14,b+28,b+162,'len','czoło skrzynki')
     des(w-434,w-44,40,506,b+28,b+40,'len','dno')
     p(w-310,w-170,-12,3,b+156,b+166,'metal',3,'uchwyt')
    p(w-476,w-4,55,d-40,0,80,'fronty5',0,'cokół')
   else:
    for a in (w-426,w-44):des(a,a+18,59,623,82,710,'kaszmir','bok')
    for b in (82,692):des(w-408,w-44,59,623,b,b+18,'kaszmir','wieniec')
    for j in range(3):
     b=102+196*j
     des(w-424,w-28,37,56,b,b+190,'kaszmir','front')
     for a in (w-395,w-70):des(a,a+12,63,505,b+30,b+146,'len','bok wysuwu')
     des(w-383,w-70,63,505,b+30,b+42,'len','dno')
     p(w-273,w-178,25,37,b+142,b+152,'metal',1,'uchwyt')
    p(w-403,w-50,90,600,0,82,'grafit')
  for a in ((36,) if k=='M04' else (36,w-86)):
   for b in (42,d-112):p(a,a+50,b,b+50,0,710,'fronty5' if syn5 else 'len')
  if syn5:
   p(100,w-500,d-110,d-45,626,696,'fronty5')
  else:
   p(100,w-(440 if k=="M04" else 100),d-130,d-45,616,696,'grafit');p(55,156,20,490,604,705,'kaszmir')
  cyl(720,520,740,1060,17);p(430,1010,480,512,868,1210,'grafit',9);p(442,998,476,480,882,1194,'ekran')
  p(525,910,187,317,740,756,'krem_5' if syn5 else 'len');p(920,1240,210,420,741,763,col)
  cyl(198,466,740,755,87);pipe([(198,466,750),(171,507,1195),(359,378,1230)],9)
  cyl(359,378,1130,1230,70,col)
  if syn:des(140,w-140,d-190,d,1350,1374,'dab_j','półka na modele')
  elif corka:
   des(140,w-140,d-190,d,1350,1374,'dab_j2','półka galeryjna')
   p(180,w-180,d-10,d,1220,1232,'uchwyt_2',2)
   for px_,pm_ in [(230,'lawenda'),(400,'wrzos'),(1160,'lila_j')]:p(px_,px_+125,d-14,d-10,1065,1215,'krem_2',1);p(px_+16,px_+109,d-16,d-14,1088,1192,pm_,0)
  elif syn5:
   # 2.05: dębowa półka nad biurkiem dopasowana pod skos (lokalne x=140..1440 -> y=-10280..-11580, H_skosu>=1640)
   des(140,1440,d-190,d,1350,1374,'dab_j5','półka nad biurkiem')
  else:p(140,w-140,d-18,d,1025,1350,'korek',9)
  for j in range(0 if (syn or corka or syn5) else 3):p(183,w-183,d-21,d-18,1270+18*j,1274+18*j,'dab')
  for j in range(4):cyl(1080+j*28,d-76,740,870+23*j,11,'metal' if j==0 else col)
  # Uchwyty na notatki
  for a in [] if (syn or corka or syn5) else [210,360,1070]:p(a,a+117,d-22,d-18,1050,1210,'len')
  for j in range(4):
   for l in range(13):p(535+28*l,559+28*l,196+29*j,220+29*j,756,762,'bez_j' if syn5 else 'kaszmir',2)
  u(1008,1079,256,364,762,803,'krem_5' if syn5 else 'len',16)
  for l in [] if (syn or corka or syn5) else [210,360,1070]:o.append(walec_y(l+62,1197,d-35,d-22,7,col))
  for j in range(5):cyl(1150+j*14,461+j%2*20,800,920+j*9,5,['fiolet_c','lawenda','wrzos'][j%3] if corka else ['bez_c','terak_5','oliwka_5'][j%3] if syn5 else ['glina',col,'dab'][j%3])
  cyl(1180,471,740,846,57,'lawenda' if corka else 'dab_j5' if syn5 else 'dab')
  for l in [] if (syn or corka or syn5) else [155,1160]:p(l,l+180,d-39,d-28,1072,1080,'metal')
 elif t=='fotel':
  fmat='fotel2' if corka else 'fotel5' if syn5 else col
  cyl(w/2,d/2,60,440,35);u(25,w-25,15,d-40,391,503,fmat,50);u(30,w-30,d-100,d,470,920,fmat,45)
  for l in [24,w-24]:
   pipe([(w/2,d/2,360),(l,d/2,354),(l,d/2,622)],13,'grafit')
   p(l-23,l+23,160,397,618,656,'metal',11)
  for v in np.arange(5)*math.pi*.4:
   a,b=w/2+237*math.cos(v),d/2+237*math.sin(v);pipe([(w/2,d/2,102),(a,b,65)],17);cyl(a,b,32,63,11);o.append(walec_y(a,31,b-22,b+22,31,'grafit'))
 elif t in ('dywan','mata'):
  if t=='mata' and pd10:
   # 2.06: sportowe płyty gumowe 12 mm (moduły ok. 87 × 100 cm) z fazowanym obrzeżem wyłącznie pod strefą wolnych ciężarów
   p(0,w,0,d,0,h-2,'antracyt',2)
   nx=max(1,round(w/870));ny=max(1,round(d/1000))
   dx=w/nx;dy=d/ny
   for ix in range(nx):
    for iy in range(ny):p(ix*dx+3,ix*dx+dx-3,iy*dy+3,iy*dy+dy-3,h-4,h,'guma',1)
  else:
   p(0,w,0,d,-h,1,'antracyt',1) if t=='mata' else p(0,w,0,d,0,h,col,5)
   if t=='dywan':
    for j in range(3):ring(90+j*23,w-90-j*23,90+j*23,d-90-j*23,h,h+1,7,'len',135-j*25)
   for a in ([35,55] if t=='dywan' else []):ring(a,w-a,a,d-a,h,h+1,4,'len',40)
 elif t=='zamkniecie':
  p(0,w,0,d,1045,h);p(10,40,0,d,43,68,'grafit')
  for b in np.linspace(10,d-10,10):p(15,35,b-8,b+8,0,1045,'grafit')
 elif t=='balustrada':
  p(0,w,0,d,1045,h);p(0,w,10,40,43,68,'grafit')
  for a in np.linspace(10,w-10,38):p(a-8,a+8,15,35,0,1045,'grafit')
 elif t=='lustro':
  z=1050 if i==3 else 120
  if i==3:
   o.append(wyciag(soft(0,w,z,z+h,118),0,d,'mosiadz','xz'))
   o.append(wyciag(soft(5,w-5,z+5,z+h-5,113),-5,0,'lustro','xz'))
   for a in (32,w-46):p(a,a+14,-7,-5,z+100,z+h-100,'swiatlo',4)
  elif pd10 and k=='T16':
   # 2.06: lustro od narożnika T17, przycięte u góry równolegle do połaci dachu (45 mm pod skosem), czarna podkładka 30 mm + tafla 8 mm
   top=[(lx,min(h,H(x+lx,y,6)-45)) for lx in np.linspace(w,0,48)]
   poly=Polygon([(0,z),(w,z),*top])
   o.append(wyciag(poly,8,d,'antracyt','xz'))
   o.append(wyciag(poly.buffer(-6,join_style=2),0,8,'lustro','xz'))
  else:
   o.append(wyciag(Polygon([(0,z),(w,z),(w,h),(0,h)]),0,d,'lustro','xz'))
 elif t=='sauna':
  # Cień 12 mm i zdejmowane lamele nad wentylowaną kabiną.
  p(-44,0,d-75,d,0,2140,'dab')
  p(w-75,w, -53,0,0,2140,'dab')
  for a in range(-43,w-22,35):p(a,a+21,d-45,d,2152,2493,'olcha',2)
  for b in range(-45,d-48,35):p(w-22,w,b,b+21,2152,2493,'olcha',2)
  for a in [0,w-100]:p(a,a+100,0,d,0,h,'dab')
  p(100,w-100,0,100,0,2020);p(100,w-100,100,d-100,2020,h)
  for a in range(101,1990,95):p(a,a+92,100,110,110,2000,'olcha')
  for a,b in [(100,1210),(1910,2000)]:
   p(a,b,d-100,d-14,0,h)
   for q in range(a,b-25,45):p(q,q+23,d-14,d,0,h,'olcha',2)
  p(1210,1910,d-100,d,1950,h,'olcha');p(1215,1905,d-42,d-34,65,1945,'szklo');cyl(1300,d-12,860,1190,16,'dab')
  for q in range(9):p(115,1985,115+q*61,171+q*61,861,900,'olcha',4)
  for a in (135,1020,1900):p(a,a+40,155,618,0,861)
  for q in range(5):p(735,1860,700+q*67,762+q*67,400,440,'olcha')
  for a in [752,1770]:p(a,a+42,730,995,0,400)
  p(100,360,750,1130,100,710,'metal',10)
  for a in range(128,357,47):
   for b in range(778,1110,49):cyl(a,b,705,730+a%13,22,'grafit')
  for b in (692,1170):p(416,445,b,b+26,0,790)
  for z in [410,600,760]:p(416,445,690,1195,z,z+28)
  p(230,1890,595,609,807,821,'swiatlo')
 elif t=='stelaz':
  p(0,w,0,d,0,h,'kamien')
  p(300,520,-10,0,620,766,'mosiadz',6)
  for a,r in [(366,39),(460,27)]:o.append(walec_y(a,693,-17,-10,r,'metal',n=40))
 elif t=='otwarte':
  pola=max(1,round(w/775))
  for j in range(pola+1):
   a=(w-19)*j/pola
   des(a,a+19,0,d,0,h,'len','bok')
   if j<pola:
    for z in [55,369,h-25]:des(a+19,a+(w-19)/pola,0,d,z,z+25,'dab','półka')
    for l in [60,400]:
     p(a+l,a+l+300,14,414,81,302,'kaszmir',9)
     p(a+l+99,a+l+201,9,15,212,237,'grafit',4)
 elif t=='witryna':
  # P-257: IKEA RUDSTA 80 × 37 × 120, antracyt. Metalowa rama i plecy, dwoje szklanych drzwi, trzy poziomy na modele. Podział wnętrza przybliżony.
  g=20
  for a in (0,w-g):
   for q in (0,d-g):p(a,a+g,q,q+g,0,h,'witr',1,'rama')
  for z in (118,h-g):
   for q in (0,d-g):p(g,w-g,q,q+g,z,z+g,'witr',1,'rama')
   for a in (0,w-g):p(a,a+g,g,d-g,z,z+g,'witr',1,'rama')
  p(g,w-g,g,d-g,h-14,h-8,'witr',0,'wieniec');p(g,w-g,g,d-g,124,132,'witr',0,'półka stała');p(g,w-g,d-8,d-3,138,h-g,'witr',0,'plecy')
  for z in (478,826):p(g+2,w-g-2,26,d-14,z,z+6,'szyba',0,'półka szklana')
  for a in (4,w-9):p(a,a+5,g,d-g,138,h-g,'szyba',0,'bok szklany')
  for j in (0,1):
   a,q=(g+2+j*(w/2-g),w/2-1+j*(w/2-g))
   for x0 in (a,q-12):p(x0,x0+12,2,14,140,h-g-2,'witr',0,'rama drzwi')
   for z in (140,h-g-14):p(a+12,q-12,2,14,z,z+12,'witr',0,'rama drzwi')
   p(a+12,q-12,6,10,152,h-g-14,'szyba',0,'drzwi szklane')
  p(w/2-22,w/2-12,-14,2,600,680,'witr',2,'gałka')
  p(g+10,w-g-10,24,34,h-g-7,h-g,'swiatlo')
 elif t=='poducha':
  # Okrągła poducha podłogowa (P-258 w 2.04: Ø500 × 170; w 2.02: Ø920 × 260; w 2.05: Ø500 × 170 karmelowy beż z kremową lamówką)
  R=w/2;H_=h
  if corka:
   o.append(toczony(R,R,[(0,0),(R*.76,0),(R*.90,H_*.08),(R*.98,H_*.28),(R,H_*.50),(R*.97,H_*.72),(R*.88,H_*.89),(R*.68,H_*.98),(R*.38,H_*1.00),(R*.12,H_*.95),(0,H_*.90)],'fiolet_c',n=72))
   o.append(toczony(R,R,[(R-6,H_*.47),(R+5,H_*.49),(R+5,H_*.53),(R-6,H_*.55)],'lawenda',n=72))
   o.append(toczony(R,R,[(0,H_*.88),(24,H_*.88),(28,H_*.93),(18,H_*.96),(0,H_*.96)],'lawenda',n=28))
  elif syn5:
   o.append(toczony(R,R,[(0,0),(R-55,0),(R-22,14),(R-5,45),(R,84),(R-5,122),(R-26,150),(R-75,163),(R-150,168),(0,170)],'bez_c',n=64))
   o.append(toczony(R,R,[(R-4,80),(R+3,82),(R+3,88),(R-4,90)],'krem_5',n=64))
  else:
   o.append(toczony(R,R,[(0,0),(R-55,0),(R-22,14),(R-5,45),(R,84),(R-5,122),(R-26,150),(R-75,163),(R-150,168),(0,170)],'granat_m',n=64))
   o.append(toczony(R,R,[(R-4,80),(R+3,82),(R+3,88),(R-4,90)],'akcent4',n=64))
 elif t=='roslina':
  o.append(toczony(150,150,[(0,0),(90,0),(110,222),(0,222)],'glina',n=40))
  for j in range(12):
   a=150+95*math.cos(j*2.4);b=150+95*math.sin(j*2.4);z=345+j*17
   pipe([(150,150,206),(a,b,z)],3,'mech')
   g=affinity.scale(Point(0,0).buffer(1),36,85)
   o.append(wyciag(g,-1,1,'mech').T(np.array(rotm('z',j*137))@np.array(rotm('x',60)),[a,b,z]))
 elif t=='wc':
  g=soft(1,w-1,1,d,175)
  o.append(wyciag(g,176,377,'biel'))
  o.append(wyciag(g.difference(g.buffer(-55)),377,398,'biel'))
  o.append(wyciag(g.buffer(-3),400,420,'len'))
  p(41,w-41,310,d,122,390,'biel',23)
 elif t=='wanna':
  za=150 if w==1700 else 180
  g=soft(0,w,0,d,355).union(box(0,d/2,w,d)) if w==1700 else box(0,0,w,d)
  inner=soft(85,w-85,66,d-99,295 if w==1700 else 195)
  o.append(wyciag(g.difference(inner),h-45,h,'biel'))
  o.append(wyciag(inner.buffer(20).difference(inner),za,h-45,'biel'))
  o.append(wyciag(inner.buffer(12),za-25,za,'biel'))
  o.append(wyciag(g.difference(g.buffer(-18)),6,h-45,'biel' if w==1700 else 'kamien'))
  cyl(w/2 if w==1700 else w-250,d/2,za,za+6,35,'metal')
  pipe([(1250,d+80,h),(1250,d+80,h+198),(1250,d-155,h+198),(1250,d-155,h+171)],14,'mosiadz')
 elif t=='polka':
  p(0,w,0,d,0,h-24,'kamien');p(0,w,0,d,h-24,h,'kamien',3)
  for j in range(3):
   a=173+j*107;v=h+156+j*29
   cyl(a,104,h,v,34,['len','glina','mech'][j]);cyl(a,104,v,v+22,17,'mosiadz')
 elif t=='prysznic':
  p(0,w,d-8,d,10,2000,'szklo')
  for q in range(3):p(0,8,q*333+3,(q+1)*333-3,10,2000,'szklo')
  p(82,920,42,106,0,4,'metal');pipe([(505,28,990),(505,28,2130),(505,440,2130)],12)
  cyl(505,440,2105,2130,150);p(350,660,10,88,995,1050,'metal')
 elif t=='grzejnik':
  for a in [12,d-42]:p(25,65,a,a+30,300,1500,'grafit')
  for z in range(300,1490,70):p(0,25,0,d,z,z+28,'metal')
 elif t=='bieg':
  p(0,w,0,d,32,144,'grafit',24);p(126,w-126,383,d-17,144,150,'guma')
  p(12,w-12,0,369,140,231,'grafit',28)
  for a in [52,w-52]:
   pipe([(a,155,130),(a,372,1155),(a,786,1030)],32);p(a-32,a+32,410,d,144,164,'grafit')
  for a in (96,w-96):
   p(a-16,a+16,388,d-18,162,165,'guma')
   p(a-11,a+11,391,497,165,168,'terakota')
  p(22,w-22,310,507,1030,h,'grafit',30);p(170,w-170,507,513,1110,1240,'ekran')
 elif t=='lawka':
  for b in [100,1000]:p(0,w,b,b+55,0,55,'grafit');p(235,325,b,b+55,55,396,'metal')
  p(237,323,85,1110,250,316,'grafit')
  for a,b in [(0,420),(450,d)]:u(114,w-114,a,b,370,h,'grafit',30)
 elif t=='hantle':
  for b in (22,d-77):
   p(0,w,b,b+55,0,45,'antracyt');p(125,181,b,b+55,0,780,'metal')
  for z in [99,409,698]:
   p(7,w-7,20,d-20,z,z+22,'antracyt')
   p(w-14,w-4,20,d-20,z,z+34,'metal')
   if z<690:
    for j in range(6):
     b=196+j*222;rr=72+4*j
     o.append(walec_x(b,z+rr+22,58,w-58,15,'metal'))
     for a in [52,307]:
      o.append(walec_x(b,z+rr+22,a,a+85,rr,'grafit',n=10));o.append(walec_x(b,z+rr+22,a-3,a+89,23,'antracyt'))
   else:
    for j in range(5):
     b=206+j*275
     o.append(toczony(232,b,[(0,720),(54,720),(89,769),(88,818),(56,867),(0,867)],'grafit',n=26))
     pipe([(232,b-56,846),(232,b-60,938),(232,b+60,938),(232,b+56,846)],14,'mosiadz' if j%2 else 'antracyt')
 elif t=='skrzynia':
  p(0,w,0,d,0,h,'dab',13)
  p(11,w-11,11,d-11,h-6,h+1,'guma')
  p(w-4,w+1,216,384,262,308,'antracyt',2)
 elif t=='pingpong':
  # Dwie połówki i wsuwane w siebie podwozia.
  for j in range(2):
   b=365+130*j
   p(0,w,b,b+20,355,h,'granat',4)
   for a in (9,w/2,w-18):p(a,a+9,b-2,b,361,h-8,'len')
   for z in [368,h-21]:p(6,w-6,b-2,b,z,z+9,'len')
   for a in [108+j*110,w-140-j*110]:
    p(a,a+36,25+j*62,d-20,77,112,'metal')
    p(a,a+36,b-52,b-14,99,1510,'metal')
    pipe([(a+18,75+62*j,100),(a+18,b-32,680)],12,'metal')
    for l in [58+62*j,d-52]:o.append(walec_x(l,43,a,a+36,43,'antracyt'))
   p(75,w-75,b-35,b,340,371,'antracyt')
 elif t=='futbol':
  p(0,w,170,780,557,674,'dab',10)
  p(30,w-30,199,751,674,678,'zielony')
  for a in [0,w-32]:p(a,a+32,170,780,674,800,'antracyt')
  for b in [170,751]:p(32,w-32,b,b+29,674,800,'dab')
  for a in [80,w-155]:
   for b in [204,670]:p(a,a+75,b,b+75,0,557,'antracyt',5)
  for a in [43,604,w-50]:p(a,a+6,200,750,678,679,'len')
  ring(w/2-79,w/2+79,396,554,678,680,4,'len',78)
  for j,n in enumerate([1,3,4,3,3,4,3,1]):
   a=93+j*146;left=j in (0,1,3,5)
   o.append(walec_y(a,742,18 if left else 164,786 if left else 932,8,'metal'))
   o.append(walec_y(a,742,0 if left else 814,136 if left else 950,18,'antracyt'))
   for b in np.linspace(475-47*(n-1),475+47*(n-1),n):
    p(a-12,a+12,b-13,b+13,685,763,'len' if left else 'terakota',5);cyl(a,b,763,783,11,'metal')
 elif t=='gorilla':
  # Uproszczony model kontrolny. Pozycje rolek i przekroje do obmiaru.
  for j in (20,1045):
   p(0,w,j,j+65,0,56,'grafit',4)
   for i in [0,w-55]:p(i,i+55,j-10,j+75,0,63,'guma',3)
  p(250,310,0,d,17,78,'antracyt',4)
  p(249,311,130,200,45,1902,'metal',4)
  p(249,311,377,442,56,1910,'grafit',4)
  p(247,313,72,886,1877,1950,'grafit',5)
  for yy,zz in [(117,1882),(843,1882),(463,121)]:
   o.append(walec_x(yy,zz,240,320,53,'antracyt'))
   o.append(walec_x(yy,zz,236,324,15,'metal'))
  p(232,328,113,220,319,523,'grafit',5)
  o.append(walec_x(164,390,0,w,15,'metal'))
  for i in [45,82,443,480]:o.append(walec_x(164,390,i,i+35,146,'antracyt'))
  p(249,311,836,889,42,421,'grafit',3)
  p(137,423,671,1044,405,468,'guma',23)
  p(243,317,574,644,56,668,'grafit',4)
  o.append(walec_x(611,625,45,515,65,'guma'))
  p(150,410,461,558,732,1169,'guma',25)
  for i in (38,336):p(i,i+186,1047,1190,66,79,'grafit',3)
  pipe([(280,164,520),(280,63,1882),(280,117,1932),(280,843,1932),(280,894,1882),(280,894,1695)],4,'antracyt')
  pipe([(45,894,1656),(138,894,1695),(422,894,1695),(515,894,1656)],14,'guma')
  pipe([(280,395,1184),(280,470,162),(280,1114,140)],4,'antracyt')
  o.append(walec_x(1114,140,110,450,14,'guma'))
 elif t in ('b500','bpark'):
  if t=='b500':
   for b in (81,d-135):p(0,w,b,b+55,0,55,'grafit',5)
   for a,b in [(100,337),(1175,910)]:pipe([(175,a,37),(175,b,353)],30,'antracyt')
   p(145,205,23,d-37,315,375,'grafit')
   for l,r in [(0,810),(843,1150)]:
    p(31,319,l,r,362,388,'terakota',4);u(35,315,l,r,388,438,'grafit',22)
   o.append(walec_x(1245,445,0,350,55,'antracyt'))
  else:
   p(5,w-5,25,d-25,10,110,'grafit',5)
   for l,r in [(30,830),(862,1150)]:u(l,r,35,315,113,188,'antracyt',15)
   o.append(walec_y(1300,95,0,d,48,'antracyt'))
 elif t=='foldrun':
  p(0,w,0,420,32,144,'grafit',14)
  for a in [52,w-52]:pipe([(a,155,130),(a,372,1155),(a,615,1030)],32)
  p(22,w-22,310,507,1030,1380,'grafit',30);p(170,w-170,507,513,1110,1240,'ekran')
  for a in (50,w-50):pipe([(a,382,146),(a,919,1410)],47,'grafit')
  o.append(wyciag([(365,142),(452,141),(970,1438),(878,1458)],76,w-76,'guma','yz'))
 elif t=='tenis':
  for j in [0,1]:
   a=j*1370
   p(a+2,a+1368,0,1525,733,760,'granat',3)
   for b in (3,758,1511):p(a+4,a+1366,b,b+10,760,761,'len')
   for x0 in [a+4,a+1355]:p(x0,x0+10,10,1515,760,761,'len')
   for b in (47,1430):
    p(a+30,a+1340,b,b+30,687,733,'antracyt')
    for x0 in (a+140,a+1190):
     p(x0,x0+40,b,b+40,65,688,'grafit')
     o.append(walec_y(x0+20,42,b,b+41,42,'guma'))
    pipe([(a+140,b+20,200),(a+900,b+20,685)],11,'metal')
  for b in [-150,1675]:cyl(1370,b,716,915,10,'grafit')
  for b in range(-150,1676,20):cyl(1370,b,760,912,1.3,'len')
  for zn in range(766,911,18):o.append(walec_y(1370,zn,-150,1675,1.2,'len',n=6))
  p(1364,1376,-150,1675,900,913,'len')
 elif t=='grpark':
  for j in [130,1810]:
   p(0,w,j,j+56,0,338,'grafit');p(100,130,j,j+56,332,390,'grafit')
  o.append(walec_y(66,354,0,d,14,'metal'))
  for j in [0,1630]:o.append(walec_y(66,354,j,j+370,16,'metal'))
 elif t=='wolny':
  o.append(walec_x(200,206,0,2000,14,'metal'))
  for a in (265,1665):
   o.append(walec_x(200,200,a,a+70,200,'guma'))
   o.append(walec_x(200,200,a-4,a+74,48,'metal'))
 elif t=='talerze':
  p(0,w,0,d,0,58,'grafit',6)
  for a in range(60,540,62):o.append(walec_y(223,241,a,a+46,180,'guma'))
  for a in [640,798,938]:cyl(213,a,58,546,66,'grafit')
 elif t=='orbitrek':
  for a in [67,w-128]:p(a,a+61,0,d,0,72,'antracyt',6)
  p(50,w-50,265,365,45,119,'metal',6)
  o.append(walec_y(976,365,208,422,301,'grafit',n=48))
  for j,b in enumerate((119,511)):
   z=230+162*j
   o.append(walec_y(976,365,b-16,b+16,169,'antracyt'))
   pipe([(1005,b,z),(178,b,z),(1197,b,693)],18,'metal')
   pipe([(1244,b,1232),(1110,b,1500)],23,'antracyt')
   pipe([(1005,b,z),(1180,b,755),(1327,b,1010),(1110,b,1500)],18,'metal')
   p(232,642,b-73,b+73,z-30,z+12,'antracyt',11)
   p(268,585,b-55,b+55,z+12,z+16,'guma')
  pipe([(976,315,267),(1337,315,799),(1224,315,1452)],39,'metal')
  p(1148,1260,170,460,1365,1590,'antracyt',17);p(1141,1149,200,430,1421,1562,'ekran')
  o.append(walec_y(1213,730,111,519,18,'metal'))
 elif t=='ekran':
  p(280,w-280,44,d,1410,1710,'metal')
  p(0,w,2,44,1268,h,'antracyt',8)
  p(9,w-9,0,2,1280,h-9,'ekran')
  p(w/2-13,w/2+13,-1,1,1271,1274,'mosiadz')
 elif t=='atx':
  # 2.06: ATX Cable Smith Rack 2×90 kg (ATX-SRX-650) wg megafitness.shop:
  # rama 1200 (sztanga Smitha 1990) × 1575 × 2200 mm, masa 380 kg. Front na +Y (na północ, ku lustru T16).
  # 1. Rama dolna i główna (profile 60×60 antracyt)
  for sx in (0,w-60):
   p(sx,sx+60,0,d,0,60,'antracyt',3)                                          # płozy boczne
   p(sx,sx+60,d-120,d-60,60,h,'antracyt',3)                                   # przednie słupki wyciągowe + Half Rack
   p(sx,sx+60,60,120,60,h-40,'antracyt',3)                                    # tylne słupki nośne ze stosami
   p(sx,sx+60,60,d-60,h-100,h-40,'antracyt',3)                                # górne belki boczne
   p(sx,sx+60,d-460,d-400,60,h-100,'antracyt',3)                              # słupki asekuracyjne suwnicy Smitha
   # Chromowane prowadnice suwnicy Smitha (Ø25) + 2 prowadnice każdego stosu 90 kg
   cyl(sx+90 if sx==0 else sx-30,d-430,60,h-100,13,'metal')
   for py_ in (170,290):cyl(sx+120 if sx==0 else sx-60,py_,60,h-100,11,'metal')
   # Stosy 2 × 90 kg (po 18 sztabek z selektorem)
   st_x0=sx+60 if sx==0 else sx-260
   for q in range(18):p(st_x0,st_x0+200,130,330,110+q*64,166+q*64,'grafit',2)
   p(st_x0+80,st_x0+120,330,348,540,564,'terakota',2)                         # zawleczka/selektor
   # Regulowany wózek wyciągu bramowego na przednim słupku + rolka + uchwyt jednoręczny
   p(sx-10,sx+70,d-60,d+15,1360,1520,'grafit',3)
   p(sx+10,sx+50,d+15,d+55,1415,1465,'terakota',2)
   o.append(walec_x(d+35,1440,sx+16,sx+44,36,'antracyt',n=20))
   pipe([(sx+30,d+45,1420),(sx+30,d+45,1270)],3,'metal')
   p(sx+15,sx+45,d+30,d+60,1235,1270,'grafit',3)
   # Przednie haki J-hooks i krótkie ramiona asekuracyjne Half Rack na frontowych słupkach
   p(sx+6,sx+54,d-60,d+65,900,940,'terakota',2);p(sx+6,sx+54,d+45,d+65,940,980,'terakota',2)
   p(sx+5,sx+55,d-60,d+380,695,740,'grafit',3);p(sx+7,sx+53,d-60,d+380,740,748,'terakota',1)
   # Trzpienie boczne na talerze z tyłu ramy (po 3 z każdej strony)
   for tz in (360,760,1160):o.append(walec_x(90,tz,sx-190 if sx==0 else sx+60,sx if sx==0 else sx+250,18,'metal',n=16))
  # Tylna dolna i górna belka poprzeczna + przednia belka górna z drążkiem do podciągania multi-grip (H 2200)
  p(60,w-60,60,120,0,60,'antracyt',3);p(60,w-60,60,120,h-100,h-40,'antracyt',3)
  p(60,w-60,d-120,d-60,h-100,h-40,'antracyt',3)
  o.append(walec_x(d+25,h-20,160,w-160,17,'grafit',n=20))                     # główny drążek do podciągania na H 2180
  for gx in (160,w-160,w/2-220,w/2+220):p(gx-16,gx+16,d-60,d+35,h-40,h-8,'grafit',4)
  # Sztanga suwnicy Smitha (długość całkowita 1990 mm -> x=-395..w+395, na H 1120) z parą talerzy olimpijskich
  o.append(walec_x(d-430,1120,-395,w+395,16,'metal',n=20))
  for sx0,sx1 in [(-380,-40),(w+40,w+380)]:o.append(walec_x(d-430,1120,sx0,sx1,25,'metal',n=20))
  for tx in (-170,-115,w+115,w+170):
   o.append(walec_x(d-430,1120,tx-18,tx+18,195,'guma',n=28))
   o.append(walec_x(d-430,1120,tx-20,tx+20,42,'metal',n=18))
  # Linki wyciągów biegnące górą do stosów 2 × 90 kg
  for sx in (30,w-30):pipe([(sx,d-30,h-70),(sx,230,h-70),(sx,230,1300)],3,'metal')
 elif t=='brama':
  # 2.06: Half Rack (półklatka treningowa) z wysokim portalem pod płaskim sufitem (x_loc=0..70), drążkiem do podciągania H 2130,
  # ramionami asekuracyjnymi (spotter arms), hakami J-hooks i odłożoną sztangą Corength 2 m Ø28 z talerzami.
  # Lokalnie: x_loc=0..w (głębokość na wschód), y_loc=0..d (szerokość między słupkami 1220 mm w osi N-S).
  for sy in (0,d-60):
   p(0,w,sy,sy+60,0,60,'antracyt',3)                                          # dolne płozy nośne
   p(0,65,sy,sy+60,60,h,'antracyt',3)                                         # główne pionowe słupki 65×60
   p(w-65,w,sy,sy+60,60,1240,'antracyt',3)                                    # tylne niskie słupki stabilizujące pod skosem
   pipe([(32,sy+30,1920),(w-32,sy+30,1180)],22,'antracyt')                    # skośny zastrzał pod kątem połaci
   # Ramiona asekuracyjne (spotter arms) na H 730 (pod wyciskanie na ławeczce T12)
   p(65,565,sy+5,sy+55,700,745,'grafit',3)
   p(65,565,sy+7,sy+53,745,753,'terakota',1)
   # Haki J-hooks na H 930 pod sztangę
   p(65,155,sy+6,sy+54,900,940,'terakota',2);p(135,155,sy+6,sy+54,940,978,'terakota',2)
   # Dwa trzpienie na talerze na tylnym słupku
   for tz in (420,860):o.append(walec_y(w-32,tz,sy-180 if sy==0 else sy+60,sy if sy==0 else sy+240,14,'metal',n=16))
  # Tylna dolna belka łącząca płozy (z wolnym środkiem na wjazd ławeczki T12!)
  p(w-65,w,60,d-60,0,60,'antracyt',3)
  # Górna belka łącząca słupki + drążek do podciągania multi-grip na H 2130 (pod płaskim sufitem H 2650!)
  p(0,65,60,d-60,h-60,h,'antracyt',3)
  o.append(walec_y(32,h-30,60,d-60,16,'grafit',n=20))
  for gy in (d/2-260,d/2+260):
   p(0,140,gy-16,gy+16,h-45,h-15,'grafit',4)                                  # uchwyty neutralne multi-grip
  # Sztanga Corength 2 m Ø28 spoczywająca na hakach J-hooks (H 954) z parą talerzy po bokach
  o.append(walec_y(108,954,-390,d+390,14,'metal',n=20))
  for ty in (-195,-145,d+145,d+195):
   o.append(walec_y(108,954,ty-18,ty+18,175,'guma',n=28))
   o.append(walec_y(108,954,ty-20,ty+20,38,'metal',n=18))
 elif t=='odkurzacz':p(0,w,0,d,0,80,'grafit');pipe([(130,100,68),(130,230,1100)],24);cyl(130,170,910,1210,82)
 dz=12 if (pd10 and k in ('T03','T04','T08','T12','T20','T22')) else 0
 return [a.T(rotm('z',rot),[x+M[k][4]/2,y+M[k][5]/2,dz]) for a in przesun(o,(-w/2,-d/2,0))]
for k,bb in Y['technika'].items():
 eq[k]['box']=bb;eq[k]['opis']={'AHU':'Q600 • rezerwa 725 × 570 × 850','RP1':'RP1 • natynkowa na ścianie SP08 w strychu, univers 336 M' if pd10 else 'RP1 • wyłącznie od 2.07 przy pełnej SP08'}.get(k,eq[k]['opis'])+' • PD09 do uzgodnienia'
for k,pts_ in Y['kanaly'].items():
 B.d['instalacje']['kanaly'][k].update(pkt=pts_,opis=k+' • korekta PD09 warunkowa')
for k,t_ in [(3,'P5'),(7,'P4')]: B.d['pomieszczenia'][room(k)]['posadzka']=t_
for t_ in sorted({str(p_['posadzka']) for p_ in B.d['pomieszczenia'].values()}):m.mat.setdefault(t_,{**m.mat['P1'],'nazwa':'Posadzka '+t_+' wg budynek.yaml'})
parts={k:make(k) for k in M}
if pd10:                                            # P-265: łazienka 2.03
 import lazienka_203 as L3
 for k in M:
  if M[k][0]==3:parts[k]=L3.element(k,M[k],H,cuts) or L3.wykonczenie(parts[k])
 parts['N2']+=L3.okladzina_natrysku()

for code,col in Y['paleta'].items():m.mat[code]=dict(rgb=list(bytes.fromhex(str(col))),nazwa=code,szklo=code in ('szklo','szyba'))

rp=[]
for j in range(2):
 l=7350+550*j
 rp.extend([pudlo(l,l+548,-11216,-11197,3480,4780,'len',r=3),pudlo(l+480-430*j,l+501-430*j,-11228,-11216,4050,4170,'metal')])
 for z in [3570,3590,4680,4700]:rp.append(pudlo(l+114,l+424,-11218,-11216,z,z+6,'grafit'))
if pd10:
 import sys as _s;_s.path.insert(0,str(Path(__file__).resolve().parents[1]/'pt2'))
 import technika_t2
 BRYLY=technika_t2.bryly();rp=przesun([q for q in BRYLY['RP1'] if q.nazwa!='skrzydlo'],(0,0,3230))
