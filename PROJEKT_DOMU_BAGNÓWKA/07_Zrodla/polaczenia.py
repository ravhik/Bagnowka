from model import *
def path(k,seen=()):
 assert k not in seen,k
 _,a,z,_,_,l,q,_=cabs[k]
 more=[x for x,v in cabs.items() if v[2]==a and v[6]==q and x!=k] if a in pts and a!=z and pts[a][2] in 'GLK' and not a.startswith(('W','TS')) else []
 if len(more)==1:
  u,L,h=path(more[0],seen+(k,))
  return u+' → '+k+' → '+z,L+l,h
 return a+' → '+k+' → '+z,l,k
def paths_d01():
 pdw=idx(sheet('Przewody'));en=idx(sheet('Smart Home'))
 for r in points:
  k,n=r[:2]
  for a in wires(r[10]):
   t,L,h=path(a)
   note=''
   if k not in cabs[a][2].split():
    if k in ['GN87','GN86','W1','W13','C431']:note='Wspólny punkt lub przyłącze • '+str(r[6])
    else:
     assert k.startswith(('P02.1','P3','P5')),k
     note='Wspólny tor szyny • oprawa na szynie'
   if cabs[a][1]==cabs[a][2]:note='Przepust lokalny • oba końce pod jednym ID'
   data=pdw.get(h)
   if data:assert data[1:3]==cabs[h][1:3]
   yield [k,n,a,h,t,round(L,1),cabs[a][6],r[8],data[9] if data else 'do ustalenia',pdw[a][11] if a in pdw else 'do koordynacji',en[k][12] if k in en else 'wg integratora',note or 'Długość modelowa, potwierdzić trasę']
def reserve(io):
 def row(name,t,cap,v,src):
  assert 0<=v<=cap
  fr=cap-v
  return [name,t,cap,v,fr,round(100*fr/cap,1),max(0,math.ceil(.3*cap)-fr),'poniżej celu' if 10*fr<3*cap else 'spełnia w modelu',src]
 def split(t):return {a:int(b) for a,b in re.findall(r'([A-Z]+) (\d+)',t)}
 for _,name,_,v,cap,fr in io:
  for t,c in split(cap).items():
   assert split(v)[t]+split(fr)[t]==c
   yield row(name,t,c,split(v)[t],'IO parter • wg deklaracji modułów')
 counter=Counter()
 for a in sheet('Wejścia i wyjścia')[1:]:
  m=re.fullmatch(r'(\w+)\.([A-Z]+)(\d+)(?:-(\d+))?',a[0])
  mod,t,x,z=m.groups()
  counter[mod,t]+=int(z or x)-int(x)+1
  d=re.search('dm([123])_',str(a[2]))
  if d:counter['DM'+d[1],'O']+=1
 for a in tab(rv+'Przydzial_IO.csv')[1:]:
  if a[0]=='RP1':
   for t,c in split(a[4]).items():
    yield row(a[1],t,c,counter[a[1].split('/')[1],t],'Pojemność rev2 • zajętość PD07 z CZ-PD6')
 for m in ['DM1','DM2','DM3']:yield row('RP1/'+m,'O',2,counter[m,'O'],'Założenie 2 wyjść • potwierdzić DTR, logika PD07')
 din=sheet('Moduły DIN')[1:]
 assert sum(r[4] for r in din)==264
 yield row('RP1','M',264,sum(r[4] for r in din if r[3]!='rezerwa'),'PD07 • Moduły DIN, bez weryfikacji termicznej i miejsca na listwy')
def extra(put,io):
 put('Połączenia',['ID','Pom.','Tor końcowy','Tor pierwszy','Kolejność logiczna od źródła','Suma odcinków m','Obwód lub funkcja','Sterowanie D01','Grupa źródłowa PD07','Trasa wg PD07 • sprawdzić','Encja wg PD07 • propozycja','Uwagi'],paths_d01())
 put('Rezerwa 30 proc',['Moduł','Rodzaj','Pojemność','Zajęte','Wolne','Wolne %','Brak do 30% przy tej pojemności','Ocena wg v1 §4.4','Dane i warunki'],reserve(io))
 put('Rozmieszczenie RP1',sheet('Moduły DIN')[0],sheet('Moduły DIN')[1:])

