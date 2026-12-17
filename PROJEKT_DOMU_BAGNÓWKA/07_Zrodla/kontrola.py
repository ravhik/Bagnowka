from model import *
def verify(Pt,C,CB):
 assert len(Pt)==len(set(t[0] for t in Pt))
 for id,n,g,x,y,z,d,br,ad,ob,wire,src1,note in Pt:
  assert n in rooms and g in 'LGKTH' and (x or y) and z is not None,id
  assert all(q in C for q in re.findall(r'[A-Za-z0-9]+-Q[0-9]+',ob)),id
  for k in wire.replace('+',' ').split():
   assert k in CB and CB[k][4] and num(CB[k][5])>0,(id,k)
   if '-Q' in str(CB[k][6]):assert CB[k][6]==ob,(id,k)
 assert 'GN-T04' not in [t[0] for t in Pt] and not any('QT' in k for k in C)
 assert next(t for t in Pt if t[0]=='GN43')[9]=='RP1-Q14'
 assert next(t for t in Pt if t[0]=='TS17')[7]=='LS01'
 assert next(t for t in Pt if t[0]=='TS08')[7]==CB['C074'][1]=='LS02'
 assert CB['C088'][4].find('24 V')!=-1 and CB['C098'][6]=='RA-Q29'
 assert not set(['PN4','N10','S2','P02.1','P3','P5']) & {r[0] for r in Pt}
def runs(q):
 edges=[(r[1],r[2],num(r[5])) for r in cabs.values() if q in re.findall(r'[A-Za-z0-9]+-Q[0-9]+',str(r[6])) and re.search(r'YDY|YKY|H07RN',str(r[4])) and '24 V' not in str(r[4])]
 def path(b,seen):
  return max([ln+path(a,seen|{b}) for a,c,ln in edges if c==b and a not in seen and a!=b]+[0])
 return max([path(a,set()) for a,c,l in edges]+[0]+[l+path(a,set()) for a,c,l in edges])
def calcs():
 result=[]
 for q,bus,ph,desc,prot,rcd,cab,pow1,ref in sorted(circ.values()):
  t=3 if '3P' in prot or ph=='L1-L3' else 1
  cf=1 if any(x in desc.lower() for x in ('piec','sauna','płyta','piekarnik','grzał','wallbox',' ev ','sauny')) else .95
  a=re.search(r'([BC])(\d+)',prot);section=re.search(r'×([\d,]+)',cab)
  L=runs(q);v=400 if t==3 else 230
  ib=round(pow1*1000/(v*cf*(3**.5 if t==3 else 1)),2) if pow1 else None
  s=num(section[1]) if section else None
  iz={1.5:(16.5,15),2.5:(23,20),4:(30,27),6:(38,34)}.get(s,(None,None))[int(t==3)]
  amp=int(a[2]) if a else None
  du=round((1 if t==3 else 2)*.0225*L*pow1*1000/(s*v*v)*100,2) if L and s and ib else None
  zs=round(.5+.045*L/s,3) if L and s else None
  lim=round(184/(amp*(5 if a[1]=='B' else 10)),3) if amp else None
  flags=[]
  if ib and amp and ib>amp:flags.append('Ib > In')
  if amp and iz and amp>iz:flags.append('In > Iz')
  if du and du>(2 if 'świetl' in desc else 4):flags.append('spadek')
  if zs and lim and zs>lim:flags.append('Zs')
  if not L:flags.append('brak trasy AC')
  if not iz:flags.append('Iz do obliczenia')
  if not ib or not amp:flags.append('rezerwa / źródło')
  if q in ['RG-Q01','RG-Q02','RG-Q32','RG-Q33','RG-Q34']:flags.append('zasilanie rozdzielnicy • zbadać selektywność')
  if q=='RA-Q21':flags.append('sprawdzić 2N lub 3N')
  result.append([q,ph,pow1,cf,ib,amp,iz,s,L or None,du,zs,lim,' • '.join(flags) or 'bez przekroczeń w modelu'])
 return result
def loadcase():
 res=[]
 cases=[('Kolacja','RA-Q21 RA-Q22 RA-Q23 RA-Q24 RA-Q09'),('Kolacja z sauną','RA-Q21 RA-Q22 RA-Q23 RA-Q24 RA-Q09 RP1-Q21'),('Kolacja i pieczenie w spiżarni','RA-Q21 RA-Q22 RA-Q23 RA-Q24 RA-Q09 RA-Q26 RA-Q27'),('Pranie, EV, pompa i sauna','RPral-Q05 RPral-Q06 RG-Q03 RG-Q31 RP1-Q21'),('Po redukcji EV i sauny','RPral-Q05 RPral-Q06 RG-Q31'),('EPS • wybrane odbiory','RG-Q31 RG-Q35 RG-Q36 RA-Q07 RA-Q08 RP1-Q10 RP1-Q11 RA-Q13 RPral-Q16')]
 for title,qs in cases:
  vals=[0.,0.,0.]
  for q in qs.split():
   r=circ[q]
   if r[2]=='L1-L3':
    for k in range(3):vals[k]+=r[7]*1000/400/3**.5
   else:vals[int(r[2][-1])-1]+=r[7]*1000/230
  res.append([title,qs,round(sum(circ[q][7] for q in qs.split()),2),*[round(v,1) for v in vals],round(32-max(vals),1),'EPS • osobny limit' if 'EPS' in title else 'przekroczenie' if max(vals)>32 else 'tylko podzbiór'])
 return res
def distances():
 a=[]
 for q in points:
  if q[2] not in 'LKTH' or not isinstance(q[5],int) or q[5]<2200:continue
  if q[0].startswith(('KT','OKD','N','CAM','W17','W3','W2')):continue
  xy=q[3:5]
  vent=[(math.dist(xy,v['xy']),k,500 if q[0]=='DET03' else 1000 if q[0].startswith('DET') else 400) for k,v in vents.items() if q[1][0]==v['pom'][0]]
  det=[(math.dist(xy,v[3:5]),v[0],500) for v in points if v[1][0]==q[1][0] and v[0].startswith(('DET','PIR','CZ','MW')) and q[2]=='L' and type(v[5])==int and abs(v[5]-q[5])<=600]
  for d in [vent,det]:
   if d:
    dist,k,lim=min(d)
    a.append([q[0],q[1],k,round(dist),lim,'sprawdzić' if dist<lim else 'odstęp w rzucie'])
 return a
if __name__=='__main__':
 verify(points,circ,cabs)
 print(loadcase());print([r for r in calcs() if '>' in r[-1] or 'spadek' in r[-1] or 'Zs' in r[-1]])
 print([r for r in distances() if r[-1]=='sprawdzić'])

