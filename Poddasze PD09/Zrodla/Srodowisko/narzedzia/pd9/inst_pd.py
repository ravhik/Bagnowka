from model_pd import *
data=rows(R/'Punkty.csv');P={a[0]:a for a in data[1:] if a[2].startswith('2.0')}
L={};delta=[];pts={};sym={}
def add(k,i,desc,addr,obw,h='sufit',typ='YDYp 3×1,5',cab='RP1'):
 P[k]=[k,'PD09',room(i),desc,h,'','',cab,addr,obw,'otwarte',typ,cab,'pomiar','—','nowy','PD09','','rev3','']
def q(n):return 'RP1-Q%02d'%n
pos={'KL14':[5240,-10947],'KL15':[3930,-8574],'KL16':[7665,-6310],'KL17':[5220,-8304],'KL18':[11200,-8574],'KL19':[12315,-6360],'KL20':[13550,-8068],'KL21':[13655,-11570],'KL22':[13655,-10100],'KL23':[11700,-10947],
'GN36':[2785,-6040,920],'GN39':[17475,-6030,920],'GN41':[17475,-10890,920],'LAN04':[2785,-6360,920],'LAN05':[17475,-6360,920],'LAN06':[17475,-11200,920],
'GN37':[7665,-6090],'GN40':[12315,-6100],'GN42':[13655,-11250],'GN62':[3790,-8304],'GN73':[5210,-4619,970],'GN72':[16240,-4619,945],'GN70':[15810,-8070],'GN69':[16560,-12682],'GN71':[15100,-8898],
'GN35':[10000,-10797],'GN63':[4080,-10797],'GN64':[3600,-8574],'GN47':[5780,-10947],'GN49':[6980,-10947,850],'GN65':[4550,-13035],'GN46':[4050,-10947,1120],
'GN38':[7815,-6770,1040],'GN61':[7815,-5470,1040],'W14':[12165,-6600,440],'W15':[8040,-6950,400],'W16':[9840,-6950,1600],'W13':[7815,-6250,1490],
'GN43':[13100,-17155],'GN44':[14280,-17155],'GN66':[14440,-17155],'HD03':[14000,-17155,1200],'LAN07':[14000,-17155],'GN45':[11120,-10947],'GN67':[10125,-13640,1020],'GN68':[10125,-16400],'W18':[8650,-10947,1200],
'P2':[5600,-8220,2120],'P4':[14300,-8600,2220],'P6':[15900,-8420,2110],
'LN03':[7665,-6400],'LN04':[12315,-6500],'LN05':[13655,-10320],
'PNO03':[7665,-6600],'PNO04':[12315,-6700],'PNO05':[13655,-10120],
'TS12':[5300,-8304],'TS13':[10010,-8304],'TS14':[13550,-8068],'TS15':[13655,-10250],'TS16':[11300,-10947],'TH04':[10840,-10947],'TS11':[6350,-10797],
'MW7':[9590,-6380],'ZA07':[8150,-6250,10],'TP06':[10500,-6400,-12],
'AU06':[8680,-5880],'AU07':[8460,-7600,2010],'AU08':[11300,-15150],'AU09':[15210,-15150],
'P2.02.2':[4330,-4880,412],'P2.04.2':[15700,-4870,410],'Si2a':[16350,-15840,105],'Si2b':[10470,-13330,540],'Si2c':[16450,-15300,105],
'Sa1':[8620,-7650,817],'ŁP2.03.05':[8230,-6300,300],'ŁP2.03.06':[11700,-6150,95],
'KN2b':[10090,-10797],'PIR06':[5370,-9310],'PIR07':[11600,-9130],'DET05':[8150,-10400],'AP03':[9430,-10320],
'PS24-RP1':[7750,-10997,1300],'UP-RP1':[7900,-10997,1350],'ZRZUT-RP1':[8060,-10997,1400],
'HV02':[3985,-11120,925],'LS03':[9180,-11790,830],'CO03':[9180,-12090,610],'C431':[9180,-12230,560]}
for a in rows(E/'E4B_oprawy.csv')[1:]:
 k=a[0]
 if not a[2].startswith('2.0') or not a[5].isdigit():continue
 i=int(a[2][-1]);L[k]=[int(a[5]),float(a[6].replace(',','.')),a[7],a[8],a[10]]
 x,y=[round(float(t.replace(',','.'))*1000) for t in re.findall(r'-?\d+,\d+',a[4])[:2]];pos[k]=[x,y]
 if k not in P:
  adr={'K7':'IO1.DO12','ŁP2.03.08':'IO1.DO06','ŁP2.03.07':'PWM1.CH4'}.get(k)
  if '.3' in k:adr={2:'IO1.DO11',4:'IO2.DO09',5:'IO2.DO10'}[i]
  if k.rstrip('abcdef') in ['P02.1','P3','P5','K6','Si1']:adr={'K6':'IO1.DO01','P02.1':'IO1.DO04','P3':'IO2.DO01','P5':'IO2.DO03','Si1':'IO2.DO05'}[k.rstrip('abcdef')]
  add(k,i,a[3],adr,q(2 if k.endswith('.07') else 1 if i<=3 else 3),typ='2×1,5 DC' if adr.startswith('PWM') else 'YDYp 3×1,5')
pos.update({'K7':[3300,-10797,1470],'ŁP2.03.04':[7860,-6350,1430],'ŁP2.03.07':[10650,-5320,540],'P02.1a':[4690,-6970],'P3a':[13410,-6940],'P2.05.3a':[17030,-10520],'P2.05.3b':[17030,-11340],'Si1c':[12420,-13720],'Si1b':[14400,-15300],'PG2b':[6310,-11550],'PG2c':[8050,-11550]})
for k,i,x,y,n in [('KL17',2,5220,-8304,'IO1.DI12'),('KL20',4,13550,-8068,'IO2.DI14'),('KL22',5,13655,-10100,'IO2.DI15')]:
 a=P[k];a[8]+=('; k2' if i==5 else '; k3')+'→'+n
for k,i,x,y,h,c in [('GN88',1,3150,-9780,300,4),('GN87',7,5640,-10947,1050,4),('PN5',3,9940,-8574,1450,0),('OKD03',4,14915,-5420,1630,0),('CZ-PD6',6,12000,-12600,0,0)]:
 add(k,i,{'GN88':'Czytanie','GN87':'Rezerwa ładowania obok VAC','PN5':'Panel PoE po suchej stronie','OKD03':'O10c • sprawdzić strefę SATEL','CZ-PD6':'Obecność trening' }[k],{'PN5':'SW-A port otwarty','OKD03':'SATEL wejście otwarte','CZ-PD6':'IO2.DI16'}.get(k,'stałe'),q(c) if c else 'otwarte',str(h//10) if h else 'sufit','YDYp 3×2,5' if c else {'PN5':'U/UTP kat.6','OKD03':'YTDY 6×0,5','CZ-PD6':'24 V do doboru'}[k],'RACK' if k=='PN5' else 'SATEL' if k=='OKD03' else 'RP1')
 pos[k]=[x,y] + ([h] if h else [])
pos['GN88']=[3130,-10220,840]
pos['PG2a']=[5270,-11520]
pos.update({'GN69':[16560,-12682,930],'K6a':[4100,-9900],'GN37':[7665,-6360,745],'GN40':[12315,-6370,745],'GN42':[13655,-11250,730],'P2.02.2':[4330,-5165,93],'P2.04.2':[15700,-5165,93]})
for k,(i,x,u,y,a,b,r) in Y['szyny'].items():
 P[k+'c']=P[k+'a'].copy();P[k+'c'][0]=k+'c'
 for j,xx in zip('abc',[a,b,r]):
  L[k+j]=[1500 if i==5 else 1800,16 if i==5 else 19,'3000 K','≥ 90','IP20']
  n=k+j;pos[n]=[xx,y];P[n][3]=f'Szyna {k} • reflektor {j}';P[n][10:14]=P[k][10:14]

# Położenie na dolnej krawędzi bocznego profilu, wymaga potwierdzenia z dostawcą okna.
for j,win in enumerate(('O10a','O10b','O10c','O10d'),1):
 if win not in B.d['okna_dachowe']:continue
 o=B.d['okna_dachowe'][win];x,y,u,v=o['rect']
 x,y=((x+30,(y+v)//2) if o['polac']=='DN' else ((x+u)//2,y+30))
 pos['OKD%02d'%j]=[x,y,round(B.polacie[o['polac']][1](x,y)-3230-110)]
pos.update({'LN03':[7665,-6810],'PNO03':[7665,-7030],'LN04':[12315,-6810],'PNO04':[12315,-7030],'GN37':[7665,-6150,915],'GN40':[12315,-6150,915]})
P['GN87'][10]=P['GN47'][10]
P['HD03'][3]='Przepust TV do wylotu serwisowego przy GN66'
P['W16'][8]='SA-FB → IO2.DI11'
for k,c in [('TP06','PD6-NTC'),('PS24-RP1','PD6-PS'),('CO03','PD6-CO')]:P[k][10]=c
pos.update(Y['osie'])
for k in Y['pomin_punkty']:
 P.pop(k,None);L.pop(k,None);pos.pop(k,None)
for k in ('KL17','KL20','KL22'):P[k][8]=P[k][8].split('; k3' if k!='KL22' else '; k2')[0]
for k,(i,x,u,y,a,b,r) in Y['szyny'].items():
 for j,xx in zip('abcdef',np.linspace(x+135,u-135,6)):
  P[k+j]=P[k+'a'].copy();P[k+j][0]=k+j;P[k+j][3]='SLV PURI • GU10 TE 3000 K • '+j
  pos[k+j]=[round(xx),y];L[k+j]=[620,7,'3000 K','≥ 90','IP20']
for k in ('KT15','KT16','KT17'):P[k][3]='Kontaktron O8 • górny profil'
P['W15'][11]='5×4 do sterowania • odcinek pieca wg DTR'
P['N9'][10]='C184';P['W18'][10]='C193';P['W13'][10]='C361'
P['GN87'][9]=q(4)

def plaski(o,x,y,i,z=None):
 # Wspólny lokalny układ dla sufitu, połaci i osprzętu wewnątrz kabiny
 a=H(x,y,i)
 dx=(H(x+1,y,i)-H(x-1,y,i))/2 if z is None else 0
 dy=(H(x,y+1,i)-H(x,y-1,i))/2 if z is None else 0
 R=np.array(rotm('y',-math.degrees(math.atan(dx))))@np.array(rotm('x',math.degrees(math.atan(dy))))
 return [q.T(R,[x,y,a if z is None else z]) for q in o]
term={}
for n,a in V.items():
 x,y=a['xy'];i=int(a['pom'][3])
 if n.endswith('S'):term[n]=[walec_y(x,315,-8154,-8136,73,'metal')]
 else:term[n]=plaski([walec(0,0,-6,0,83,'len'),walec(0,0,-7,-6,70,'metal'),walec(0,0,-9,-7,63,'len')],x,y,i)
suf={}

for k,a in P.items():
 if a[10]=='otwarte':a[10]='PD2-'+k
 if k=='CZ-PD6':a[9]='PS24 • rezerwa'
 if k=='OKD03':a[9]='SATEL'
 if k=='PN5':a[9]='PoE'
 if k.startswith('K6') or k[:-1] in Y['szyny'] or k in ['ŁP2.03.01','ŁP2.03.02','ŁP2.03.03','ŁP2.03.08']:
  a[8]+=' → '+('DM1.1' if k.startswith('K6') else 'DM1.2' if k.startswith('P02') else 'DM2.1' if k.startswith('P3') else 'DM2.2' if k.startswith('P5') else 'DM3.1')

 if k in ['P02.1','P3','P5']:continue
 i=int(a[2][3]);x,y,*z=pos.get(k,[]) or [int(float(r)) for r in a[5:7]]
 h=a[4];z=z[0] if z else int(h.split()[0])*10 if h.split()[0].isdigit() else round(H(x,y,i)) if 'sufit' in h or 'glif' in h else 1000
 if k in ('KL17','KL20','KL22'):
  a[3]={'KL17':'Stacja 2-klaw. • szyna i akcent','KL20':'Stacja 2-klaw. • szyna i akcent','KL22':'Stacja 1-klaw. • szyna'}[k]
 if k=='W15':a[3]='SW60E • 6 kW • Q21 do korekty'
 if k=='W17':a[3]='Daikin FTXF25F • SP07 • przyłącze i zgodność AC-Z do zatwierdzenia'
 if k=='W18':a[3]='PDLC • serwis na ścianie północnej'
 if k in ('P2.02.2','P2.04.2','Si2a','Si2b','Si2c'):a[3]='Akcent w meblu • długość wg PD09'
 if k=='GN87':a[3]='Druga pozycja w zestawie GN47 • bez dodatkowej trasy'
 gr='L' if k in L or k.startswith(('LN','KN','Si2','P2.','ŁP','Sa1')) or k in ['P2','P4','P6'] else 'G' if k.startswith(('GN','W1','HD')) else 'K' if k.startswith(('KL','TS','PN','CZ','MW','TP','TH')) else 'T'
 if k.startswith('K6'):a[3]='Hol • oś K6, punkt '+str(ord(k[-1])-96)+' z 6'
 if k.startswith('Si1'):a[3]='Siłownia • '+('wejście' if k=='Si1a' else 'linia na skosie')
 if k=='GN35':a[3]='Rezerwa w holu poza siedziskiem • bez robota'
 if k in ('P2','P4','P6'):a[3]='Szafa • kontaktron lokalny i zasilacz 30 W'
 if k in ('PIR06','PIR07'):a[8]+=' → INT-ORS • '+('IO1.DI10' if k=='PIR06' else 'IO1.DI11')
 if k=='GN69':a[3]='Przy szufladach • na ścianie wschodniej'
 if k in Y['szyny_sala']:
  n=Y['szyny_sala'][k][3];a[3]=f'SLV 1F • {n} × GU10 7 W';L[k]=[620*n,7*n,'3000 K','≥ 90','IP20']
 pts[k]=[i,gr,x,y,z,a[8],a[9],a[10],a[3]]
 old='/'.join(a[5:7]+[a[4]])
 if k in pos or k in ['KL17','KL20','KL22']:delta.append([k,old if a[5] else 'nowy',f'{x} / {y} / {z}',a[8],a[9],{'L':'E4B i korekta osi do wyposażenia','K':'Dojście i dostęp po otwarciu drzwi','G':'Obsługa odbiornika lub mebla','T':'Koordynacja z urządzeniem i sufitem'}[gr],'WE • wniosek'])
 if k in ['CO03','C431','PS24-RP1','UP-RP1','ZRZUT-RP1','TP06']:continue
 if k in Y['szyny_sala']:
  X,lo,hi,num=Y['szyny_sala'][k]
  cc=[pudlo(X-17,X+17,lo,hi,z-29,z,'grafit')]
  for Y0 in np.linspace(lo+135,hi-135,num):
   cc.extend([walec(x,Y0,z-85,z-28,10,'metal'),walec(x,Y0,z-178,z-80,46,'grafit'),walec(x,Y0,z-181,z-178,34,'swiatlo')])
  sym[k]=cc;suf[k]=cc
 elif k[:-1] in Y['szyny']:
  _,l,r,_,*_=Y['szyny'][k[:-1]]
  sym[k]=[pudlo(x-55,x+55,y-16,y+16,z-51,z-29,'grafit',r=3),walec(x,y,z-86,z-50,10,'metal'),walec(x,y,z-185,z-83,47,'len'),walec(x,y,z-187,z-185,42,'grafit'),walec(x,y,z-189,z-187,34,'swiatlo')]
  if k.endswith('a'):sym[k].extend([pudlo(l,r,y-18,y+18,z-29,z,'len',r=2),pudlo(l+6,r-6,y-8,y+8,z-30,z-29,'grafit'),pudlo(l,l+57,y-18,y+18,z-40,z-29,'metal')])
 elif k.startswith(('KT','OKD','PNO','ZA','SY','W18','N9')):
  sym[k]=[pudlo(x-14,x+14,y-14,y+14,z-14,z+14,'len',r=2)]
 elif k=='K7':
  sym[k]=[walec_y(x,z,y,y+27,62,'mosiadz'),rura([(x,y+27,z),(x,y+123,z)],10,'mosiadz'),toczony(x,y+145,[(0,z-78),(38,z-67),(68,z-38),(78,z),(68,z+38),(38,z+67),(0,z+78)],'swiatlo',n=40)]
 elif k.startswith(('LN','KN')):
  sym[k]=[pudlo(x-33,x+33,y-25,y+25,z-32,z+32,'len',r=5),pudlo(x-34,x+34,y-26,y+26,z-21,z-11,'swiatlo',r=1)]
 elif k in ('P2','P4','P6'):continue
 elif k in L and (z>=1700 or i==7) or k.startswith(('PIR','DET','AU','AP','CZ','MW')):
  if k in ['Si1b','Si1c']:
   cc=[pudlo(-34,34,-1080,1080,-5,0,'len',r=2),pudlo(-23,23,-1070,1070,-6,-5,'swiatlo')]
  else:
   r=52 if k in L else 78 if k.startswith(('AU','AP')) else 34
   cc=[walec(0,0,-4,0,r,'len'),walec(0,0,-5,-4,r-7,'swiatlo' if k in L else 'kaszmir'),walec(0,0,-6,-5,r-12,'swiatlo' if k in L else 'len')]
  sym[k]=plaski(cc,x,y,i,2020 if k=='AU07' else None);suf[k]=sym[k]
 elif k.startswith(('GN','KL','LAN','TH','TS','HD','PN5','W16')):
  wx=k in ['GN69','GN38','GN61','GN36','GN37','GN39','GN40','GN41','GN42','GN45','GN67','GN68','LAN04','LAN05','LAN06','KL16','KL19','KL21','KL22','TS15']
  dx,dy=(9,35) if wx else (35,9)
  sym[k]=[pudlo(x-dx,x+dx,y-dy,y+dy,z-35,z+35,'len',r=3)]
 elif k=='W17':
  sym[k]=[pudlo(x-385,x+385,y-225,y,z-143,z+143,'len',r=20),pudlo(x-320,x+320,y-226,y-221,z-116,z-81,'metal')]
 else:
  # Sygnały, przepusty i zintegrowane LED nie są dodatkowymi oprawami.
  continue
for k in ('P02.1','P3','P5'):
 delta.append([k,'1 oprawa',k+'a – f',P[k][8],P[k][9],'PD09 • 6 głowic, wspólny regulator i zasilanie','WE'])
if __name__=='__main__':
 osie=[]
 for k,c in {**suf,**term}.items():
  kabina=k in ('AU07','W-2.03S')
  i=pts[k][0] if k in pts else int(V[k]['pom'][3])
  x,y=pts[k][2:4] if k in pts else V[k]['xy']
  z=(315 if k=='W-2.03S' else pts[k][4]) if kabina else H(x,y,i)
  od=[H(u,v,i)-w for q in c for u,v,w in q.V] if not kabina else []
  osie.append([k,'kabina' if kabina else 'wpuszczany',round(x),round(y),round(z),
               round(min(od),3) if od else 'kabina',round(max(od),2) if od else 'kabina'])
 table('Sufity','ID|Rodzaj|X|Y|Z osi|Odchyłka styku mm|Głębokość widoczna pionowo mm',osie)
 js('Model_PD09',{'dane':Y,'punkty':pts,'wentylacja':V,'oprawy':L})
 table('Punkty_PD09','ID|Pokój nr|Grupa|X|Y|Z|Sterowanie|Obwód|Kabel rev2|Funkcja PD09|Typ rev2|L rev2 [m]|Stan',[[k,*a,*[P[k][j] for j in (11,13)],'sprawdzić trasę i przyłącze'] for k,a in pts.items()])
 table('Zmiany_rev3_PD09','ID|Rev2 XY mm i h cm lub lokalizacja|PD09 XYZ mm|Adres|Obwód|Powód|Status',delta)
 table('Oprawy_PD09','ID|lm|W|K|CRI|IP|Adres|Obwód',[[k,*v,*pts[k][5:7]] for k,v in L.items()])
 print(len(P),len(pts),len(L),[k for k,a in pts.items() if not a[5]])

