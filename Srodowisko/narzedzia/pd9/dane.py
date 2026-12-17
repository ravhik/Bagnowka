from wys import *
from pola import pol,player
from itertools import combinations
# X, Y, szerokość w rzucie, głębokość w rzucie, wysokość, kierunek pracy
A=[11900,-14830,1660,1210,2160,'E']
BB=[11900,-16520,1210,1660,2160,'N']
C=[11670,-16045,800,620,2000,'E']
D=[11245,-16735,560,1200,1950,'N']
def k(x):return [x-365,-16700,730,1630,1380,'S']
def orb(x):return [x-315,-16800,630,1460,1590,'S']
v={
'A':dict(T04=A,T01=k(14550),T02=orb(12280),T12=[12600,-14400,1300,350,500,'E'],T08=[12930,-15225,400,2000,400,'N']),
'B':dict(T04=BB,T01=k(14160),T12=[12330,-15400,350,1300,500,'N'],T08=[11505,-15300,2000,400,400,'E']),
'C':dict(T04=C,T01=k(13580),T19=[12740,-14400,1275,770,1745,'N'],T08=[12377,-14420,2000,400,400,'E'],T12=[13202,-14500,350,1300,500,'N']),
'D':dict(T04=D,T01=k(13290),T12=[11680,-14790,350,1300,500,'N'])}
# Podczas używania wolnej sztangi ławka wraca do pozycji transportowej.
common={'T03':[10160,-15910,450,1540,952,'E'],'T14':[10155,-13800,300,1440,740,'E'],'T07':[9480,-12220,500,600,400,'E'],'T15':[13200,-17155,980,90,1830,'N'],'T16':[13700,-12880,1600,38,1950,'S'],'T06':[9510,-11570,1520,600,1725,'S'],'T05':[15470,-16940,1210,950,800,'N'],'T20':[10165,-17060,450,1020,560,'E']}
park={'T12':[15270,-15910,1400,350,190,'E'],'T08':[10670,-16150,130,2000,390,'N'],'T19':[15950,-15270,770,450,1020,'N']}
play5=[13700,-14625,1210,950,800,'N']
freebar=[12170,-14200,2000,400,400,'E']
match={'A':(14430,-14980,90),'B':(13450,-13860,0),'C':(13450,-14030,0),'D':(13450,-14620,0)}
def rect(a):
 x,y,w,d=a[:4];return box(x,y,x+w,y+d)
def rear(a):
 x,y,w,d=a[:4];return box(x-500,y+d,x+w+500,y+d+2000)
def state(id,mode):
 a={**common,**v[id]}
 if id=='D':a['T08']=park['T08']
 if mode!='sila':
  for k,z in park.items():
   if k in a:a[k]=z
 if mode=='tenis':
  del a['T06']
  if id=='D':a['T01']=[*a['T01'][:3],980,1460,'S']
 if mode=='gra':a['T05']=play5
 if mode=='gryf':a['T08']=freebar
 return a
def high(id,mode):
 return {k:rect(a) for k,a in state(id,mode).items() if k not in ('T16','T15')}
def tests():
 rows=[]
 for id in v:
  for mode in ('sila','bieg','gra','tenis'):
   a=state(id,mode);b=high(id,mode)
   for i,j in combinations(b,2):
    if b[i].intersection(b[j]).area and not {i,j}<={'T04','T08','T12','T19'}:print('kolizja',id,mode,i,j)
   for k,p in b.items():
    if not g.covers(p):print('obrys',id,k)
    if mode=='bieg' and k!='T01' and rear(a['T01']).intersection(p).area:print('STOP',id,k)
    if mode=='sila':
     h=low(p);rows.append([id,k,*a[k][:5],round(h),round(h-a[k][4])])
   if mode=='tenis':
    p=pol(*match[id]);players=player(*match[id],1200)
    print(id,'stół',[(k,int(p.intersection(r).area))for k,r in b.items() if p.intersection(r).area],'gracze',[[k for k,r in b.items() if w.intersection(r).area]for w in players])
    print('Hgraczy', [round(low(w))for w in players])
  for k in ('T01','T02'):
   if k not in a:continue
   x,y,w,d,h,f=a[k];r=box(x+w/2-250,y+200,x+w/2+250,y+d-180)
   print(id,k,'R250',round(low(r)),'obrys',round(low(rect(a[k]))),'TV',round(math.degrees(math.atan2(abs(13690-x-w/2),-y*-1+17155+d/2))))
  print(id,'brama',round(low(rect(a['T04']))))
 table('Gabaryty','Układ|ID|X|Y|Szer.|Gł.|H gabaryt|H min|Różnica',rows)
if __name__=='__main__':tests()

