from dane import *
from bagnowka.scenariusze import skrzydlo,droga,ocena
door=skrzydlo((12765,-10917),810,-90)
gym=(9350,-17200,16900,-10900)
def path(id,mode,b,exc=[]):
 o=high(id,mode);obs=[box(*gym).difference(area(1900)),*o.values(),door,*exc]
 w,n=droga(obs,(12260,-11810),b,obszar=gym,krok=30)
 return [round(float(w),1),str(n),ocena(w)]
def run():
 rr=[]
 for i in v:
  a=v[i]['T01'];x,y=a[:2]
  for mode,j,p in [('bieg','Pas • przed startem',(x+365,-14600)),('gra','Piłkarzyki N',(14250,-13260)),('gra','Piłkarzyki S',(14380,-15070)),('tenis','Gracz 1',(11700,match[i][1]) if i!='A' else (14430,-13210)),('tenis','Gracz 2',(15200,match[i][1]) if i!='A' else (14430,-16690)),('sila','Dojście do wyciągu',{'A':(14100,-14100),'B':(12500,-13570),'C':(12900,-15400),'D':(12470,-14300)}[i])]:
   rr.append([i,mode,j,*p,*path(i,mode,p,[pol(*match[i])] if mode=='tenis' else [])])
 table('Drogi','Wariant|Tryb|Cel|X|Y|cm|Przewężenie|Ocena',rr);print('drogi',[(q[0],q[2],q[5]) for q in rr])
 # Siatka transportowa. Każda połowa jest przewożona pionowo, dłuższą stroną w osi X. Obrót dopiero w sali.
 for id in v:
  o=high(id,'tenis')
  # Pole wymagane przez pionową połówkę 1520 × 500 w trakcie przejazdu oraz wariant obwiedni samej górnej krawędzi.
  obs=unary_union(list(o.values()));w=area(1725)
  a=box(9510,-11570,12680,-11070);b=box(11160,-14250,12680,-11070)
  top=box(9510,-11205,12680,-11054).union(box(11160,-14250,12680,-11054))
  print('transport',id,round(top.difference(w).area),round(a.union(b).intersection(obs).area),low(top))
 # 4 próby kardio, również niezależne od pozycji bramy
 data=[]
 for n,x,u in [('Zachodnia T01',12300,13650),('Zachodni T02',13600,12300),('Oba ku O9',11950,13050),('Bez T02 • D',13290,None)]:
  for code,r in [('T01',k(x)),('T02',orb(u) if u else None)]:
   if not r:continue
   p=rect(r);cx=r[0]+r[2]/2;head=box(cx-250,r[1]+180,cx+250,r[1]+r[3]-160)
   h=round(low(head));req=2300 if code=='T01' else 2250
   data.append([n,code,cx,round(low(p)),h,req,h-req,round(math.degrees(math.atan2(abs(13690-cx),17155+r[1]+r[3]/2))),round(p.intersection(box(11860,-17155,12860,-16155)).area/1e6,3)])
 table('Kardio','Próba|ID|Oś X|Min. bryły|Pas głowy|Cel|Zapas|TV °|RU m²',data);print(data)
 if 'D' in v:
  for k1,st in [('T01',rear(v['D']['T01'])),('T04',rect(D))]:
   print(k1,st.bounds,low(st))
if __name__=='__main__':run()

