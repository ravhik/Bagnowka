from baza import *
base=idx(tab(rv+'Punkty.csv'))
circ=idx(tab(rv+'Obwody.csv'))
for a in i['obwody']:
 circ[a['id']]=[a[x] for x in 'id bus phase load prot rcd cable p_kw'.split()]+['P4 F']
for r in sheet('Obwody')[1:]:circ[r[0]]=r[:8]+['PD07']
for r in circ.values():r[7]=num(r[7])
cabs={k:[k,v[2],v[3],v[4],v[1],num(v[5]),v[7],'rev2'] for k,v in idx(tab(rv+'Kable.csv')).items()}
for r in sheet('Przewody')[1:]:cabs[r[0]]=r[:6]+[r[7],'PD07 • sprawdzić po PD09']
pts={}
cat={'E-OSW-PUNKTY':'L','E-OSW-STEROWANIE':'K','E-GNIAZDA':'G','E-SILA':'G','E-NAPEDY':'K','E-HVAC':'H','E-LAN':'T','E-SATEL':'T'}
for k,r in base.items():
 if r[2] not in rooms or r[2][0]=='2' or k in ['PN4','S2']:continue
 z=r[4]
 if z.isnumeric():z=int(z)*10
 elif z=='sufit':z=rooms[r[2]]['wys']
 elif z=='posadzka':z=0
 elif re.match(r'^\d+ ',z):z=re.sub(r'\b(\d+)\b',lambda m:str(int(m[1])*10),z)
 pts[k]=[k,r[2],cat[r[1]],coord(r[5]),coord(r[6]),z,r[3],r[7],r[8],r[9],r[10],'rev2',r[16]]
def cable(k,a,src,typ,length):
 r=pts[k];cabs[a]=[a,src,k,r[1],typ,length,r[9],r[11]]
for k,(n,g,x1,y1,z,ad,ob,wire,desc) in j['punkty'].items():
 orig=base.get(k,['']*20)
 if k in ('P2.02.2','P2.04.2'):desc='Akcent w meblu • długość wg detalu mebla'
 if k=='W15':desc='SW60E • 6 kW • tylko sterownik sauny i sprzętowy zrzut'
 if k in ('C431','TH04','W17','HV02','TS11','TS12','TS13','TS14','TS15','TS16','TP06','CO03','LS03'):g='H'
 board=orig[7] or ('RACK' if k=='PN5' else 'RP1')
 pts[k]=[k,'2.0'+str(n),g,x1,y1,z,desc,board,ad,ob,wire,'PD09' if n==6 else 'PD07B',orig[16] if g=='T' else '']
for group in ('punkty','napedy','oprawy','led','wentylacja'):
 for v in i[group]:
  k=v['id']
  if group=='wentylacja' and k!='KN-1.11':continue
  t={**v,**i['podlaczenia'].get(k,{})}
  orig=base.get(k,['']*20)
  x1,y1=v['xy'] if 'xy' in v else v['linie'][0][0]
  z=v.get('z',{'J2':'pod noskami','S4':'detal RTV'}.get(k,'nadproże'))
  g=cat.get(orig[1],{'sterowanie':'K','lan':'T','gniazda':'G','hvac':'H'}.get(v.get('br'),'L'))
  if k=='KN-1.11':g='H'
  if k=='HA1-R':g='T'
  d=t.get('opis',t.get('funkcja',''))
  if k=='S4':d='Podświetlenie zabudowy RTV, ekran bez wnęki. Dwie linie, CCT. Film 6500 K.'
  wire=t.get('kabel',orig[10]).replace(' (nowy)','')
  if k=='S2a':wire='C067'
  pts[k]=[k,v['pom'],g,x1,y1,z,d,t.get('rozdz',orig[7] or 'R-AUT'),t.get('ster','—'),t.get('obwod','—'),wire,'P4 F',t.get('podl',t.get('uwagi',''))]
  if wire in cabs or wire.startswith('C') and len(wire)==4:
   old=cabs.get(wire,[None]*8)
   cable(k,wire,t.get('od') or old[1],t.get('przewod') or old[4],num(t.get('dl_m')) or old[5])
  elif '+' in wire:
   for c in re.findall(r'C\d+',wire):
    ca=cabs[c];ca[2:4]=[k,v['pom']];ca[7]='P4 F'
    if k=='HA1':ca[5]=12
    if 'YDY' in ca[4]:ca[6]=t['obwod']
    elif 'UTP' in ca[4]:ca[6]='LAN / PoE'
for k in ['J4a','J4b','J4c','J4d','S2b']:
 a='D-'+k
 pts[k][10]=a
 prev={'J4a':'R-AUT','J4b':'J4a','J4c':'J4b','J4d':'J4c','S2b':'S2a'}[k]
 cable(k,a,prev,'YDYp 3×1,5',{'J4a':15,'J4b':2,'J4c':2,'J4d':4,'S2b':4}[k])
 cabs[a][-1]='D01 założenie'
t=i['podlaczenia']['W-OK']
pts['W-OK']=['W-OK','2.07','H',2910,-10265,'przejście na dach',t['funkcja'],'R-AUT',t['ster'],t['obwod'],'C463','P4 / PD09',t['podl']+' • oś z kanału OKAP, sprawdzić na budowie']
cable('W-OK','C463',t['od'],t['przewod'],14)
cabs['C347'][4]='3×2,5 Cu 24 V DC • CCT, 3 żyły robocze'
cabs['C347'][7]='D01 założenie • sprawdzić z LZ-S'
for k in ['N5','N6','N7','N8']:pts[k][2]='K'
pts['SM4'][5]='maskownica karnisza'
pts['SM4'][6]='LED CCT w karniszu, bez sufitu podwieszanego'
pts['KL3'][6]+='. D01 propozycja • k1 długo → G4'
pts['KL8'][6]+='. D01 propozycja • k2 dwuklik → SM7'
new={'K1a':'K1','K1b':'K1','K1c':'K1','K1d':'K1','G1a':'G1','G1b':'G1','G4':'G1','Ł1a':'Ł1','Ł1b':'Ł1','Ł1c':'Ł1','Ł6':'Ł1','Ga3a':'Ga3','Ga3b':'Ga3','SM1a':'SM1','SM1b':'SM1','SM1c':'SM1','SM1d':'SM1','SM7':'SM4','WC3':'WC1','Gr3':'Gr1a'}
geo={}
day=['1.09','1.10','1.11','1.13']
photo=[]
prev={}
for r in tab(e+'E4B_oprawy.csv')[1:]:
 k=r[0]
 if r[1]!='parter' or r[2] in day:continue
 if k not in pts and k not in new:continue
 old=new.get(k,k)
 v=pts[old].copy()
 xy=[tuple(round(num(a)*1000) for a in pair) for pair in re.findall(r'\(([\d,.-]+); *([\d,.-]+)\)',r[4])]
 if xy and r[3]!='rev2':
  v[3:5]=xy[0];geo[k]=xy
  v[6]=r[3]+' • '+r[4];v[11]='E4B / D01'
 if k=='SM4':v[6]+=' • maskownica karnisza'
 if k=='WC3':v[5]=1500
 if k=='Ł2':v[3:5]=[16594,-7636]
 if k=='SM7':v[5]='zabudowa RTV'
 if k=='G4':v[8]='IO1.DO08 • KL3.k1 długo'
 if k=='SM7':v[8]='PWM2.CH6-7 • KL8.k2 dwuklik'
 v[0]=k
 pts[k]=v
 if k in new:
  if k in ['K1a','G1a','Ł1a','Ga3a','SM1a']:
   cabs[v[10]][2]=k
  else:
   v[10]='D-'+k
   a={'G4':'RPral','SM7':'RPral','Gr3':'Gr1a','WC3':'WC1'}.get(k,prev.get(old,old))
   ln=math.ceil(1+(math.dist(v[3:5],pts[a][3:5])/1000)) if a in pts else 13
   cable(k,v[10],a,'3×2,5 Cu 24 V DC' if k=='SM7' else 'YDYp 3×1,5',ln)
   cabs[v[10]][-1]='D01 założenie'
  if k not in ['G4','SM7']:prev[old]=k
 if len(r)<18:r=[*r[:3],r[5],r[4],*['DTR']*7]
 photo.append([k,v[1],r[3],r[5],r[6],r[7],r[8],r[10],v[8],r[-1]])
for k in ['K1','G1','Ł1','Ga3','SM1']:del pts[k]
for v in i['led']+i['oprawy']:
 photo.append([v['id'],v['pom'],v.get('typ',v.get('rodzaj')),v.get('lm',str(v.get('lm_m'))+' /m'),'DTR',v['cct'],v['cri'],'DTR',v['ster'],v['opis'] if v['id']!='S4' else pts['S4'][6]])
for k,v in j['oprawy'].items():photo.append([k,pts[k][1],'PD09',*v,pts[k][8],pts[k][6]])
def wires(t):return [k for k in str(t).replace('+',' ').split() if k in cabs]
def order(t):return (t[1],t[2],t[0])
points=sorted(pts.values(),key=order)
pts['W1'][10]='C343'
for t in points:
 if t[10]=='—':
  k=t[0]; a='D-'+k
  tp=k.startswith('TP')
  typ='NTC w osłonie Ø16, wg termostatu' if tp else ('wiązka 24 V wg pętli' if k.startswith('CO') else 'wewnętrzny wg prefabrykatora')
  ln=round(2.5+math.dist(t[3:5],pts[t[7]][3:5])/1000,1) if tp else 1
  t[10]=a;cable(k,a,t[7],typ,ln);cabs[a][-1]='D01 założenie'
 if not wires(t[10]):print('Sprawdź tor',t[0],t[10])
 assert all(q in circ for q in re.findall(r'[A-Za-z0-9]+-Q[0-9]+',t[9]))
vents={v['rodzaj'][0].upper()+'-'+v['pom']:v for v in san['vent'] if v['pom'].startswith('1.') and v['pom'] not in day}
vents.update({v['id']:v for v in i['wentylacja'] if v['id']!='KN-1.11'})
vents.update(j['wentylacja'])
furn=[]
for r in tab(e+'E2_meble.csv')[1:]:
 if r[1]!='0' or r[2] in day or r[0]=='O04':continue
 furn.append([r[0],r[2],r[9],*map(coord,r[3:7]),coord(r[7]),r[8],'E2'])
for k,n,g,x1,y1,z1,x2,y2,z2,d in load(qa/'model_F.json'):
 if k.startswith(('O-S','B-','KA-BL','KC-BL','KS-BL','KD-BL')) or k.endswith(('COK','-KR')):continue
 furn.append([k,n,g,x1,y1,x2,y2,z2,d,'P4 F'])
for k,(n,g,x1,y1,dx,dy,h,rot,d,*_) in pd['meble'].items():
 furn.append([k,'2.0'+str(n),g,x1,y1,x1+dx,y1+dy,h or 'do skosu',d,'PD09' if n==6 else 'PD07B'])
for k,(x1,y1,z1,x2,y2,z2) in pd['technika'].items():furn.append([k,'2.07','technika',x1,y1,x2,y2,z2-3430,'osłona i dostęp serwisowy','PD07'])


fixed=tab(e+'E0_elementy_stale.csv')
for k,ref in [('PS24-RA','R-AUT'),('PS24-RG','RG-E'),('PS24-RPral','RPral')]:
 t=next(r for r in fixed if r[0].startswith(ref))
 pts[k][1]=t[2];pts[k][3:5]=list(map(int,t[3:5]));pts[k][11]='E0 • szafa';cabs['D-'+k][3]=t[2]
for k,ref,xw,yw in [('RG','RG-E',1750,250),('R-AUT','R-AUT',250,1100),('RACK','RACK',600,600),('SAT','SATEL',120,400),('RPral','RPral',900,250),('PC','Pompa ciepła',620,600),('CWU','Zasobnik CWU',700,700),('BUF','Bufor 100',450,450),('CO01','Rozdzielacz CO01',550,110)]:
 r=next(r for r in fixed if r[0].startswith(ref))
 x0,y0=map(int,r[3:5])
 furn.append([k,r[2],'technika',x0-xw//2,y0-yw//2,x0+xw//2,y0+yw//2,'wg E0',r[0]+' • obrys orientacyjny, sprawdzić osie i serwis','E0'])
ar=y('architektura')
wall=[[],[]];opening=[[],[]]
for k,v in {**b['sciany'],**ar['sciany']}.items():
 for box in v['rdzen']:
  if k=='SZ1':wall[0].extend([[2380,-13440,2620,-11820],[2380,-10120,2620,-9440]])
  else:wall[v.get('kond',0)].append(box)
for k,v in {**b['otwory'],**ar['otwory']}.items():opening[v.get('kond',0)].append([k,v['rect']])
pts['TS08'][6]='Pomiar przy PN3 • strefa salonu CO02.12–13. Sprawdzić wpływ kominka'
pts['TS08'][7:9]=['LS02','LS02.Z7 • propozycja WE/IS']
pts['TS08'][11]='D01 • zmiana C074'
cabs['C074'][1]='LS02';cabs['C074'][7]='D01 • długość rev2 do pomiaru'
pts['TS17']=['TS17','1.15','H',7600,-4950,1500,'Garaż • pętle CO01.04–06, miejsce do potwierdzenia','LS01','LS01.Z4 • propozycja WE/IS','24 V LS','D-TS17','D01 • PW IS','Sprawdzić wpływ bramy i temperaturę graniczną']
cable('TS17','D-TS17','LS01','YTKSY 2×2×0,8',12)
cabs['D-TS17'][-1]='D01 założenie'
points.append(pts['TS17'])
shifts=[]
for k,x,y0 in [('MW1',10150,-6850),('MW5',11180,-9490),('K4c',15170,-9210),('CZ1',13110,-6510),('CZ2',16000,-11630),('CZ3',8730,-6770)]:
 t=pts[k];shifts.append([k,t[1],t[3],t[4],x,y0,'Odstęp oprawa / czujka, sprawdzić strefę pokrycia i kartę'])
 t[3:5]=[x,y0];t[11]='D01 • warunkowo'
 if k.startswith('K4'):t[6]='Downlight 60° • korekta osi dla odstępu od czujki'
from korekty import correct
correct(pts,cabs,furn,shifts,vents,circ,load,tab,e)
points=sorted(pts.values(),key=order)
for v in photo:
 if v[0] in ('K4c','K4b'):v[-1]='Korytarz, odstęp od czujki. '+pts[v[0]][11]
circ['RPral-Q01'][3]+=' + G4'
circ['RPral-Q02'][3]+=' + SM7, sprawdzić LZ1'
circ['RPral-Q03'][3]+=' + Ł6 i WC3'
circ['RG-Q38'][3]+=' + Gr3'
for a in furn:
 if a[-1]=='PD07' and a[2]=='technika':a[7]=pd['technika'][a[0]][5]-b['rzedne']['posadzka_pietra']
if __name__=='__main__':write(qa/'geometria.json',dict(wall=wall,opening=opening,furn=furn))

if __name__=='__main__':
 print('Liczby',Counter(t[2] for t in points),len(circ),len(cabs))
 print('niewiązane',[(k,v[2]) for k,v in cabs.items() if v[3] in rooms and not any(k in wires(t[10]) for t in points)])
 print('rozbieżne',[(t[0],k,cabs[k][6],t[9]) for t in points for k in wires(t[10]) if '-Q' in str(cabs[k][6]) and cabs[k][6]!=t[9]])
 print('went',[(k,v['xy']) for k,v in vents.items()])
 print('z',[(k,v[5]) for k,v in pts.items() if v[5] is None])
 print('poza',[(t[0],t[3:5]) for t in points if t[3]<-600 or t[3]>19000 or t[4]>600 or t[4]<-18100])
