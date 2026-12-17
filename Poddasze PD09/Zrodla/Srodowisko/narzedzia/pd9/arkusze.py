from rys_pd import *
import dane as d
s=25
def openplan(n,t):
 r=sheet(n,'2.06   '+t,'PD09    /    współrzędne w mm od osi 1/A    •    Z od gotowej posadzki   •   D rekomendowany warunkowo','1:25')
 r.rzutnia(26,22,351,355,(13108,-14051),s);r.polnoc(365,362);r.podzialka(32,19,s,2)
 return r
def text(r,t,x,y,h=2):r.tekst(t,(x,y),h,s,tlo=True)
def dims(r,i,p):
 x,y,w,h=a=p[:4]
 r.wymiary([x,x+w],-17530,s,odn=y,j='mm')
 r.wymiary([y,y+h],9800,s,'y',x,'mm')
def tab(r,a):
 r.tabela(388,368,[('ID',22),('X min',32),('Y min',32),('X × Y',60),('H',28)],[(k,str(q[0]),str(q[1]),fmt(q[2:4]),str(q[4]))for k,q in sorted(a.items())],h=2.15,pad=1.1,tytul='Pozycje od osi 1/A • narożnik SW')
def desc(r,*lines):
 for j,msg in enumerate(lines):r.pakapit(msg,388,226-43*j,178,2.38)
def draw(r,a,style):
 for k,b in a.items():
  p=d.rect(b);x,y=p.centroid.coords[0]
  if k not in ('T12','T08','T19') and style=='gra':r.wypelnij(p,(232,226,217))
  r.wielokat(p,Z if k in ['T01','T02','T04','T05','T06'] else W)
  if k=='T08' and style=='sila':continue
  if k=='T19':continue
  if k=='T12' and style=='sila':x,y=b[0]+b[2]*.74,b[1]+b[3]*.71
  if k=='T04' and style=='sila':x,y=b[0]+b[2]*.36,b[1]+b[3]*.25
  text(r,k,x,y,1.9)
def swept(r,id):
 a=d.v[id]
 pas=d.rear(a['T01']);r.wielokat(pas,K)
 for k in ('T01','T02'):
  if k not in a:continue
  x,y,w,h=a[k][:4];r.wielokat(box(x+w/2-250,y+180,x+w/2+250,y+h-160),F)
  r.linia((x+w/2,y+h*.32),(x+w/2,y+40),Z)
  r.lam([(x+w/2-70,y+130),(x+w/2,y+40),(x+w/2+70,y+130)],Z)
 if 'T08' in a:
  q=a['T08'];x,y,w,h=q[:4];r.wielokat(box(x-(600 if w>h else 0),y-(600 if h>w else 0),x+w+(600 if w>h else 0),y+h+(600 if h>w else 0)),K)
  r.linia((x+w/2,y)if w<h else(x,y+h/2),(x+w/2,y+h)if w<h else(x+w,y+h/2),A)
 z={'A':[13560,-14900,15200,-13350],'B':[11800,-14860,13200,-13200],'C':[12470,-16140,13970,-14830],'D':[11025,-15535,12025,-13735]}[id]
 r.wielokat(box(*z),F)
 r.wielokat(box(11860,-17155,12860,-16155),N)
 if id=='D':r.wielokat(box(11570,-14300,14770,-13700),K)
def view(i):
 a=d.state(i,'sila')
 r=openplan(i+'01',i+'   /   trening i wysokości')
 for j,(p,_) in enumerate(d.bands):r.wypelnij(p,tuple(bytes.fromhex(d.colors[j][1:])))
 structure(r,s,6);draw(r,a,'sila');swept(r,i);dims(r,i,a['T04']);tab(r,a)
 r.wymiary([a['T01'][0],a['T01'][0]+730],-17760,s,odn=-16700,j='mm')
 r.wielokat(flat[6],N)
 text(r,'O9  /  FIX + RU',11140,-17335)
 r.tabela(388,244,[('Strefa H01 od W ku osi',104),('m² z glifem',71)],[(q[0]+' cm',str(q[1]))for q in d.zones],h=2,pad=.8,tytul='Kolory według H01 • od brązu do zieleni')
 r.pakapit('Obwiednie przerywane dotyczą różnych ćwiczeń. Za bieżnią wolne pole 1730 × 2000, po bokach osi pas głowy ±250. T05 pokazano na postoju. Gryf poza stanowiskiem składować w T08. Przebieg O9 sprawdzić próbą.',388,143,177,2.3)
 save(r)
 r=openplan(i+'02',i+'   /   pełny stół i pola graczy')
 a=d.state(i,'tenis');structure(r,s,6);draw(r,a,'gra')
 c=d.match[i];p=d.pol(*c);ps=d.player(*c,1200)
 for z in ps:
  r.wypelnij(z,(198,225,222));r.wielokat(z,K)
  low=z.difference(d.area(1950))
  if not low.is_empty:r.wypelnij(low,(242,204,163))
 for z in d.player(*c,540):r.wielokat(z,F)
 r.wypelnij(p,(176,198,219));r.wielokat(p,Z)
 for q in (p,*ps):
  for b in a.values():
   t=q.intersection(d.rect(b))
   if t.area:r.wypelnij(t,(231,130,114))
 x,y,t=c
 if t:r.linia((x-915,y),(x+915,y),A)
 else:r.linia((x,y-915),(x,y+915),A)
 text(r,'T06',x+(530 if not t else 0),y+(530 if t else 0),2.6)
 w,h=(1525,2740) if t else (2740,1525)
 dims(r,i,[x-w/2,y-h/2,w,h]);tab(r,a)
 desc(r,'T06 • środek X '+str(x)+', Y '+str(y)+'. Oś '+('N–S' if t else 'E–W')+'. Blat 2740 × 1525 mm. Szerokość z siatką 1830. Linią pomocniczą zaznaczono 540 mm przy stole.',
 'Zielony pas gracza 1200 × 1700 mm. Beż oznacza H poniżej 1950. Czerwone fragmenty wskazują zajęcie przez wyposażenie. Analiza bez zysku glifu.',
 {'A':'Blat przecina T01. Południowy gracz bez dojścia. Układ wykluczony.','B':'Za mało miejsca na przejście. Sprawdzić dostęp do O9 za klatką.','C':'Stanowisko sztangi składane. Po stronie wschodniej konflikt z jego postojem.','D':'Stały wyciąg T04, złożyć pas T01. Przejście od północy. Gra blisko stołu, bez swobodnego wycofania.'}[i])
 save(r)
for i in 'ABCD':view(i)
for n,mode in [('D03','bieg'),('D04','gra'),('D05','gryf')]:
 r=openplan(n,'D   /   '+dict(bieg='kardio',gra='piłkarzyki',gryf='sztanga wolna')[mode]);a=d.state('D',mode)
 structure(r,s,6)
 pas=d.rear(a['T01'])
 r.wypelnij(pas,(231,239,237));r.wielokat(pas,K)
 draw(r,a,'gra')
 tab(r,a)
 if mode=='bieg':
  text(r,'STOP • 1730 × 2000',13290,-14230)
  dims(r,'D',a['T01'])
  r.wielokat(box(11860,-17155,12860,-16155),N)
  desc(r,'Strefa za pasem wolna od wyposażenia. Ławka złożona. T04, T05 i T06 nieużywane.','Luz pomiędzy obrysem otwierania O9 a bokiem bieżni 65 mm. Zmierzyć zawias i klamkę.','Dojście do pasa przed startem 93 cm. Nie organizować w rezerwie za pasem dodatkowych ćwiczeń.')
 if mode=='gra':
  dims(r,'D',a['T05'])
  for b in [-13260,-15070]:
   r.wielokat(box(13830,b-265,14790,b+265),K);r.wielokat(Point(14380,b).buffer(260),W)
  desc(r,'T05 z postoju na południowym wschodzie do pozycji gry. Wymaga przeniesienia przez dwie osoby i ponownego wypoziomowania.','Prostokąty • rezerwa ruchu graczy. T01 wyłączona. Nie opierać drążków o lustro.','O10d nie zastawiać. Przed rozstawieniem sprawdzić dojście do wyłazu i kierunek otwarcia.')
 if mode=='gryf':
  r.wielokat(box(11570,-14300,14770,-13700),K);dims(r,'D',a['T08'])
  desc(r,'T08 • gryf 2 m z zapasem po 600 mm. Po obu stronach koniec gryfu jest w pasie H większej od 2200.','T01 wyłączona. Odkładanie kontrolowane na posadzkę sportową. Bez rzutów i opuszczania z wysokości.','Osobny tryb ćwiczeń wolnych. Do wyciskania na ławce przewidziano system linowy, bez podpór dla wolnej sztangi.')
 save(r)
r=openplan('E09','D   /   zasilanie, automatyka i wentylacja')
structure(r,s,6);furnish(r,s,6,'S')
r.wielokat(flat[6],K)
for k,(x,y,u,z0)in Y['szyny_sala'].items():
 r.wielokat(box(x-17,y,x+17,u),Z)
 for yy in np.linspace(y+135,u-135,z0):r.wielokat(Point(x,yy).buffer(46),F)
r.wypelnij(box(13700,-13057,14470,-12832),(162,201,218))
picks=[k for k,q in pts.items() if q[0]==6]
for k in picks:
 x,b=pts[k][2:4];r.wielokat(Point(x,b).buffer(25),Z)
 dx,dy={'W17':(0,-143),'Si1a':(-280,-340),'KL23':(100,-270),'TS16':(-200,-180),'TH04':(10,-430),'GN43':(45,470),'GN66':(-20,230),'GN44':(-90,170),'LAN07':(5,410),'HD03':(80,185),'AU08':(0,168),'AU09':(0,168),'Si1b':(230,0),'Si1c':(-230,0),'N9':(-120,365),'W18':(0,0),'GN67':(-240,150),'GN68':(-250,0),'Si2a':(160,115)}.get(k,(0,170))
 text(r,k,x+dx,b+dy)
x,b=V['N-2.06']['xy'];r.wielokat(Point(x,b).buffer(83),K);text(r,'N-2.06',x,b+205)
r.tabela(388,370,[('Punkt',40),('X',33),('Y',34),('Z',27),('Kabel',47)],[(k,*map(str,pts[k][2:5]),pts[k][7]) for k in picks]+[('N-2.06',str(x),str(b),'2650','60 m³/h')],h=2,pad=.86,tytul='Osie od posadzki • Z wewnątrz pomieszczenia')
r.pakapit('W17 na SP07. Skropliny odprowadzić po potwierdzeniu odbiornika i trasy. T04 mechaniczny. Bez zasilania w podłodze. Zmierzyć prześwit górnego profilu przy skosie.',388,150,178,2.3)
save(r)

