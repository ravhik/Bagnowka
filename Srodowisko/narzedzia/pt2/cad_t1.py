"""Rysunki T1 • CADCraft MCP, ISO A1 poziomo, layout 1:1, fit=false."""
from types import SimpleNamespace
import sys
from shapely.affinity import translate
from technika_t1 import (ROOT, TMP, C, R, P, WK, WM, BUILD, WALLS, SLEEVES, solids, zones, magistrale,
                         distribution, heat, spatial, audit_sources, box, Point, yaml)

sys.path.insert(0,str(ROOT/'Srodowisko/narzedzia'))
from bagnowka.cad import Rys
from kontrola_rysunkow import sprawdz

S=20
pr=yaml.safe_load((ROOT/'Srodowisko/dane/projekt.yaml').read_text('utf8'))
pr['projekt'].update(rewizja='T1',data='2026-12-25')
S1=yaml.safe_load((ROOT/'01_Baza_Domu/instalacje/pion_s1.yaml').read_text('utf8'))['podejscia']
PION=BUILD['instalacje']['piony']['S1']['rury']
GARAZ=('CO01','LS01')   # rozdzielacz i listwa CO01 są w 1.15 pod O11 (P-193)
obj=solids()
din,ports,loads=distribution()
h=heat()
ink=(24,80,78)
black=(39,54,67)
rust=(170,77,30)
wood=(245,223,197)
mint=(204,231,222)
blue=(214,229,240)
grey=(236,236,231)
white=(255,255,255)
W='W-MEBLE'
dry=('RG','RACK','SATEL')
labels={'ZAS':'CWU','WODA':'WM','SATEL':'SAT'}
aux={'GN30','GN31','PC-AUT','OC','OD','TD','M1','NW-CO','NW-W','NW-DZ','P1','CYR','HX','DZ-F','AC-T','QS-PC','T02'}
layers={'DZ1':'S-SOL','DZ2':'S-SOL','CWU':'S-WOD-CWU','CYR':'S-WOD-CYR','ZG2-C':'S-WOD-CWU',
        'TR-114':'S-WENTYLACJA','W-114':'S-WENT-KANAL','SKR':'S-KAN','KB':'S-KAN','T01-E':'E-TRASA','T01-T':'T-LAN'}
colors={'S-WOD-ZW':(28,114,186),'S-WOD-CWU':(206,65,56),'S-WOD-CYR':(155,57,132),'S-SOL':(12,132,107),
        'S-CO-ZAS':(186,47,19),'S-CO-POW':(38,93,176),'S-KAN':(120,72,37),'S-WENT-KANAL':(81,132,42),'S-WENTYLACJA':(58,126,126)}
issues=[]

def start(nr,title,branch):
    global r
    r=Rys('A1',nr,title,'Pomieszczenie 1.14   /   parter   •   osie 1/A, mm od ±0,00   •   lica po tynku 15 mm   •   druk 100%',
          branch,'1:20',SimpleNamespace(pr=pr),'T1   /   do uzgodnienia, wstrzymać montaż')

def end():
    path=TMP/(r.nr+'.dxf')
    r.d.saveas(path)
    errors,n,m=sprawdz(path)
    print(r.nr,n,m,errors)
    issues.extend(errors)

def title(x,y,t,w=248):
    r.pt(t,x,y,3.8,gr=True).rgb=ink
    r.p.add_line((x,y-4),(x+w,y-4),dxfattribs={'layer':'X-RAMKA','lineweight':35}).rgb=ink

def paragraph(x,y,t,w=246,h=2.92):
    r.pakapit(t,x,y,w,h,inter=1.6)

def table(x,y,cols,rows,sz=2.65,pad=2.35):
    return r.tabela(x,y,cols,rows,sz,pad)

def text(x,y,t,h=2.05,a=0,w='X-OPISY',offset=0):
    r.tekst(t,(x+offset,y),h,S,'MC',w,rot=a,gr=h>=2.2,tlo=True)

def line(x,y,X,Y,w=W,col=None):
    e=r.linia((x,y),(X,Y),w)
    if col:e.rgb=col

def fill(g,col=grey,w=W):
    r.wypelnij(g,col)
    r.wielokat(g,w)

def dim(v,base,ref,vertical=False):
    r.wymiary(v,base,S,'y' if vertical else 'x',ref,'mm')

def circ(x,y,size,w=W,col=black):
    r.m.add_circle((x,y),size,dxfattribs={'layer':w}).rgb=col

def layer(k):
    if k in ('PG1','PG2'):return 'O-OPRAWA'
    if k in ('CZ5','Ł-T1'):return 'E-STEROWANIE'
    if k.startswith('GN'):return 'E-GNIAZDO'
    if k.startswith(('ZA','SAT','DET','MAN','KD')) or k=='W7':return 'T-SSWIN'
    if k in ('ISP01','UP-RG','TH-R'):return 'T-LAN'
    return 'E-SILA' if k in ('W5','W6','W20','PC-AUT','AU-AC','AC-T') else 'T-AUTOMATYKA'

def point(k,off,dx=0,dy=0):
    x,y=P[k][2:4]
    x+=off
    w=layer(k)
    if k in ('PG1','PG2'):
        a,b=(46,600) if k=='PG1' else (600,46)
        r.wielokat(box(x-a,y-b,x+a,y+b),w)
    circ(x,y,33,w,rust)
    if dx or dy:
        line(x,y,x+dx,y+dy,w)
        text(x+dx,y+dy,k,1.9,w=w)

def plan(x,y,off=0,mode='f'):
    def tx(u,v,t,*args):text(u+off,v,t,*args)
    r.rzutnia(x,y,250,195,(off+1810,-8200),20)
    r.polnoc(x+237,y+167)
    r.podzialka(x+45,y+5,20,2)
    for coords in WALLS:
        g=translate(box(*coords),xoff=off)
        r.kreskuj(g,'SILIKAT',S)
        r.wielokat(g,'A-SCIANA-PRZEKROJ')
    fill(box(off+802,-7795,off+845,-6985),grey,'A-STOLARKA')
    for u in [770,1635]:fill(box(u+off,-7015,u+55+off,-6815),grey,'A-STOLARKA')
    r.m.add_arc((off+825,-6985),810,270,360,dxfattribs={'layer':'A-OTWIERANIE'})
    if mode=='tails':tx(946,-6850,'D3',1.9)
    else:tx(1270,-6850,'D3 / 1.15',2.2)
    if mode=='f':
        for k,g in zones(obj).items():
            if k!='BUF':r.wielokat(g,'K-STREFA')
    for k,(g,z,Z) in obj.items():
        if k in aux or k=='BUF':continue
        shp=translate(g,xoff=off)
        if mode in ('f','e'):fill(shp,wood if k in dry else blue if k in ('ZAS','PC') else mint)
        else:r.wielokat(shp,'K-STREFA')
        a,b,c,d=shp.bounds
        if (mode=='f' and k not in ('SATEL','RACK')) or (mode=='e' and k in ('PC','ZAS','ZM','SOL')):
            text((a+c)/2,(b+d)/2,labels.get(k,k),2.3,90 if k in ('SATEL','WODA') else 0)
        if k in dry:line(c,b,c,d,'W-FRONTY')
    for part in ('OD','OC','TD'):
        outline=translate(obj[part][0],xoff=off)
        if part=='OD':fill(outline,wood)
        elif mode in ('e','f','s'): r.wielokat(outline,'K-STREFA')
    xw,yw=WK['WP2']['xy']
    fill(box(xw+off-70,yw-70,xw+off+70,yw+70),grey,'S-KAN')
    for u in range(-50,51,25):line(xw+off+u,yw-60,xw+off+u,yw+60,'S-KAN')
    if mode!='e':tx(xw-180,yw+110,'WP2')
    if mode=='f':
        tx(1180,-7900,'Serwis RG',2.1)
        tx(331,-8430,'SAT',2,90)
        tx(487,-8790,'RACK',2.2)
        tx(2480,-7600,'800 / PC')
        tx(2030,-8810,'700 / WM')
        tx(1270,-8400,'1050 / IT')
        r.wielokat(obj['BUF'][0],'K-STREFA')
        u,v=C['trasy']['TR-114'][2][-1]
        circ(off+u,v,63,'S-WENTYLACJA',ink)
        for k,dx,dy in [('CZ5',140,140),('DET02',150,-120),('PG1',170,-60),('PG2',-155,138),
                        ('GN32',235,150),('ZA06',115,130),('ZA08',-156,100),('W20',-110,210),
                        ('UP-RG',-70,-140),('MAN02',160,-130),('HV01',-100,-127)]:
            point(k,off,dx,dy)
        for k,p in P.items():
            if p[0]=='1.14' and k!='CAM06' and k not in (*GARAZ,'CZ5','DET02','PG1','PG2','GN32','ZA06','ZA08','W20','UP-RG','MAN02','HV01'):point(k,off)
    if mode in ('f','e','s'):
        u,v=WM['xy']
        circ(u+off,v,82,'S-WENTYLACJA')
        tx(u+317 if mode=='s' else u-35,v-216 if mode=='s' else v-190,'W / 30',1.9)
    if mode=='e':
        for k,p in P.items():
            if p[0]=='1.14' and k!='CAM06' and k not in GARAZ:point(k,off)
        for k,dx,dy in [('CZ5',170,90),('DET02',-30,-150),('PG1',170,-100),('PG2',-170,-130),
            ('HV01',176,89),('PC-AUT',146,-115),('GN30',-55,-226),('GN31',-155,-200),('W5',-46,-253),('W6',-83,-95),('ZA08',-140,-90),
            ('ZA06',-65,145),('W7',-130,-25),('DOL',-160,-72),('WM',-110,100),
            ('AC-T',-152,144),('GN32',225,130),('MAN02',225,-80),('W20',-80,113),('ISP01',165,-146)]:
            point(k,off,dx,dy)
        dim([135,P['CZ5'][2],P['DET02'][2],P['PG1'][2],3585],-6460,-6660)
        dim([135,P['PG2'][2],2485,3585],-9870,-9680)
        dim([-9425,*[P[k][3] for k in ('PG1','CZ5')],-7015],-340,-120,True)
        dim([-9425,*[P[k][3] for k in ('PG2','DET02')],-7015],3940,3720,True)
    else:
        dim([off+i for i in [135,770,1690,3585]],-6460,-6660)
        dim([off+i for i in [135,835,1600,2300,2485,3585]],-9860,-9680)
        dim([-9425,-9190,-8590,-8230,-7030],off-325,off-120,True)
        dim([-9425,-7015],off-525,off-120,True)
        dim([-9425,-8825,-7015],off+3930,off+3720,True)
    if mode=='f':dim([635,1730],-7200,-7080)
    if mode in ('s','water','e'):
        for k,(zz,diam,path) in C['trasy'].items():
            is_heat=k.startswith(('CO','P1','BUF','ZAS','DZ','W-','TR-'))
            if (mode=='e')!=k.startswith('T01') or mode=='s' and not is_heat or mode=='water' and is_heat:continue
            w=layers.get(k,'S-CO-ZAS' if is_heat and k.endswith('Z') else 'S-CO-POW' if is_heat else 'S-WOD-ZW')
            e=r.lam([(off+a,b) for a,b in path],w,lineweight=40)
            e.rgb=colors.get(w,rust if k=='T01-E' else ink)
        if mode in ('s','water'):
            for tag,(k,dest,path) in C['podejscia'].items():
                is_heat=k.startswith(('CO','P1','BUF','ZAS','DZ'))
                if (mode=='s')!=is_heat:continue
                w=layers.get(k,'S-CO-ZAS' if is_heat and k.endswith('Z') else 'S-CO-POW' if is_heat else 'S-WOD-ZW')
                for a,b in zip(path,path[1:]):
                    if a[:2]!=b[:2]:
                        line(a[0]+off,a[1],b[0]+off,b[1],w,colors[w])
                    else:
                        circ(a[0]+off,a[1],18,w,colors[w])
        if mode=='s':
            ut,vt=C['trasy']['TR-114'][2][-1]
            circ(ut+off,vt,63,'S-WENTYLACJA',ink)
            tx(ut-145,vt-122,'TR',1.8)
            for k,(u,v) in enumerate(SLEEVES):circ(off+u,v,24,'S-SOL')
            for k,g in [('T02',obj['T02'][0]),('HX',obj['HX'][0]),('BUF',obj['BUF'][0])]:
                r.wielokat(translate(g,xoff=off),W)
                tx(g.centroid.x,g.centroid.y,k)
            for u,v,t in [(1300,-9050,'SOL'),(2990,-7122,'P1'),(1740,-8800,'DZ'),(2380,-8010,'P1-Z / P'),(2440,-6920,'do CO01'),(3090,-8940,'S1')]:tx(u,v,t)
        if mode in ('s','water'):
            for (k,(zz,diam,path)),(px,py,*_) in zip(S1.items(),PION):
                if (mode=='s')!=k.startswith('CO'):continue
                w={'CO-Z':'S-CO-ZAS','CO-P':'S-CO-POW','CWU':'S-WOD-CWU','CYR':'S-WOD-CYR'}.get(k,'S-WOD-ZW')
                r.lam([(off+a,b) for a,b in path],w,lineweight=40).rgb=colors[w]
                circ(off+px,py,diam/2,w,colors[w])
            if mode=='water':tx(3090,-8940,'S1')
        if mode=='water':
            for u,v,t in [(1690,-8980,'SKR'),(2020,-7870,'ZM'),(3150,-8200,'CWU'),(2200,-9300,'W7'),(1040,-8910,'PE40'),(1210,-7150,'KB')]:tx(u,v,t)
    if mode=='tails':
        for pary in magistrale().values():
            for g,w in zip(pary,('S-CO-ZAS','S-CO-POW')):
                g=g.intersection(box(0,-9000,4000,-6700))
                r.lam([(off+a,b) for a,b in g.coords],w,lineweight=40).rgb=colors[w]
        for x,y in ((2160,-7070),(2240,-7150)):circ(off+x,y,30,'S-CO-ZAS' if x==2160 else 'S-CO-POW',colors['S-CO-ZAS' if x==2160 else 'S-CO-POW'])
        for u,v,t in [(2700,-7300,'CO01 / 1.15, O11'),(2200,-7330,'zejście'),(3300,-8700,'CO02 / 1.03')]:tx(u,v,t)
        dim([-7150,-7070],off+4160,off+3720,True)

def view(x,y,off,face):
    span={'N':3450,'E':1810,'S':2350,'W':2410}[face]
    r.rzutnia(x,y,250,184,(off+span/2,1350),S)
    fill(box(off,0,off+span,2800),(251,251,249))
    r.rzedne(off-380,[(0,'±0,00'),(2800,'+2,80')],20)
    def tx(u,v,t,*args):text(u+off,v,t,*args)
    if face=='N':
        fill(box(off+635,0,off+1555,2080),grey,'A-STOLARKA')
        r.wielokat(box(off+692,0,off+1500,2050),'A-STOLARKA')
        tx(1095,1080,'D3 • EI30')
        line(off+1400,1020,off+1490,1020)
    if face=='E':
        fill(box(off+1305,2600,off+1545,2800),grey)
        tx(1425,2495,'Poz-0.5')
    keys={'N':['ZM','BUF','QS-PC','NW-CO','P1','OC','GN30','GN31','PC-AUT'],'E':['PC','ZAS','HX','CYR','NW-W'],
          'S':['SOL','DZ-F','NW-DZ','AC-T','WODA','OD','TD'],'W':['RG','RACK','SATEL']}[face]
    for k in keys:
        g,z,Z=obj[k]
        a,b,c,d=g.bounds
        u,v={'N':(a-135,c-135),'S':(2485-c,2485-a),'E':(-d-7015,-b-7015),'W':(b+9425,d+9425)}[face]
        u+=off;v+=off
        m=(u+v)/2
        if k=='WODA':v=off+240;m=off+120
        if k.startswith('NW-'):
            fill(box(u,z,v,Z).buffer(-94).buffer(94),blue)
            line(u,z+240,v,z+240)
            line(m,z,m,z-90)
        else:fill(box(u,z,v,Z),wood if k in dry else blue if k in ('PC','ZAS') else mint)
        if k=='QS-PC':
            text(m,1470,'W5',1.9)
        elif k in ('OC','OD','TD'):
            yy={'OC':z+53,'OD':z+2133,'TD':z+125}[k]
            xx=m+129 if k=='OC' else (m-100 if k=='TD' else m)
            text(xx,yy,k,2)
            line(u,z+6,v,z+6,'W-FRONTY',rust)
        elif k in ('GN30','GN31','PC-AUT'):
            if k=='GN31':line(m,z,m,Z)
            if k=='PC-AUT':text(v+109,(z+Z)/2,'AUT',1.8)
        elif k=='SATEL':
            for j,t in [(380,'INT-E'),(1500,'SAT'),(1930,'KD')]:
                fill(box(u,j,v,j+405),grey)
                text(m,j+200,t)
            for tag in ['GN32','MAN02','Ł-T1']:text(m,P[tag][4],tag,1.9)
        elif k=='RG':
            for i,(tag,ids,desc,n,free) in enumerate(din):
                l=u+84+600*(i//14)
                q=C['osie_od_dolu'][tag[0]][13-i%14]
                fill(box(l,q-45,l+432,q+45),white)
                fill(box(l,q-45,l+n*18,q+45),grey if tag[0]=='A' else mint)
                text(l+140,q,tag,1.86)
            text(u+295,2230,'RG-E / RA',2.45)
            text(m,146,'GSU / listwy',2.15)
        elif k=='RACK':
            fill(box(u,0,v,200),grey)
            for start,n,label,depth in C['rack_u']:
                lo=290+(start-1)*44.45
                fill(box(u+55,lo,v-55,lo+n*44.45),mint if start>18 else blue)
            text(m,1900,'42U',2.8)
            text(m,105,'FO')
        elif k=='SOL':
            for i,_ in enumerate(SLEEVES):
                p=v-50-i*100
                line(p,0,p,500+(i%2)*240,'S-SOL')
                circ(p,410,19)
            for q in [500,740]:fill(box(u+18,q-16,v-18,q+16),grey)
            text(m,620,'SOL  3 × U')
        else:
            text(m,(z+Z)/2,labels.get(k,k),2.2)
            if k in ('PC','ZM'):
                fill(box(u+28,Z-150,v-28,Z-50),grey)
                fill(box(m-68,Z-140,m+68,Z-60),blue)
                line(u,120,v,120)
            if k in ('BUF','ZAS'):
                for q in (z+84,Z-84):line(u,q,v,q)
                text(m,(z+Z)/2-110,'100 l' if k=='BUF' else '400 l')
            if k=='AC-T':line(u+45,z+65,v-45,z+65)
    horizontal={'W':[0,235,835,1195,2395],'E':[0,185,785,985,1685,1810],
                'S':[0,885,1485,2350],'N':[0,635,1555,1915,3450]}
    vertical={'W':[0,200,1500,2250,2800],'E':[0,1500,1790,2340,2600,2800],
              'N':[0,1145,1650,2080,2644,2800],'S':[0,350,900,1190,1660,2170,2540,2800]}
    dim([off+j for j in horizontal[face]],-224,0)
    dim(vertical[face],off+span+238,off+span,True)

def function():
    start('F-1.14','Maszynownia   /   funkcja i ściany','Wnętrza   /   technika')
    title(31,549,'01    Rzut   /   wejście z garażu')
    plan(30,341)
    title(301,549,'02    Zachód   /   strefa sucha')
    view(300,344,12000,'W')
    title(571,549,'03    Północ   /   bufor i pompa obiegowa')
    view(570,344,22000,'N')
    title(31,315,'04    Wschód   /   pompa i CWU')
    view(30,111,32000,'E')
    title(301,315,'05    Południe   /   sondy i woda')
    view(300,111,42000,'S')
    title(571,315,'06    Przejścia i kolejność prac')
    table(571,302,[('Próba',54),('mm',28),('Warunek',166)],[
      ('D3','800','Otwór 920. Sprawdzić światło po montażu, klamkę, próg i samozamykacz.'),
      ('RG','1095','Do ZM. Serwis z D3 zamkniętymi, bez ryglowania i bez blokowania wyjścia.'),
      ('RACK','1050','Front zdejmowany. UPS na prowadnicach. Rewizja FO w cokole, P04 pod ramą SAT.'),
      ('PC','800','Pełna szerokość do +1500. Tył 63, od północy 185, od zasobnika 200.'),
      ('WM / SOL','700','Dostęp kolejny. Przed kolektorem zostawić posadzkę bez wyposażenia.'),
      ('ZM / BUF','505','Luka nad ZM do spodu bufora. Sól od przodu. Sprawdzić wyjęcie głowicy.'),
      ('CWU','Ø700','Transport pionowo bez opakowania. Pierwszy wchodzi zbiornik, następnie PC.'),
      ('Serwis','600','Jedna osoba. Nie ustawiać regałów, koszy ani zapasów soli na drodze dojścia.')],2.96,3.8)
    paragraph(571,162,'Pola przerywane pokazują przestrzeń roboczą. Wysokie wyposażenie oznaczono na rozwinięciach. Widok południowy obejmuje także boczne lico WM. Widok wschodni pokazuje rezerwę nad zasobnikiem.')
    paragraph(571,118,'Dz2 wg U1.3, SW01a pod buforem i T02 do WK. Bez bruzd w konstrukcji i REI 60. Bez wiercenia w posadzce. OD ekran przy RACK. TD i OC tace z alarmem.')
    title(31,95,'07    Wykończenie   /   poziom ±0,00',515)
    paragraph(31,81,'P4   /   szary gres techniczny R11, moduł 600 × 600, fuga 3, cokół 100. Spadek 1% do WP2, hydroizolacja i szczelne przejścia. Równe pola pod PC, CWU i cokołami szaf. Sprawdzić obciążenie posadzki oraz akustykę podpór PC.',500)
    paragraph(31,57,'Powierzchnia wg PB 7,83 m². Wielobok po tynku 7,65 m². Strop +2800, lokalnie belka +2600. Źródła K-2, PB A01, U1.1–4, G3, T-01. Warstwy urządzeń i punktów wg IE i IS. Żadnych instalacji wodnych nad szafami.',500)
    end()

def electric():
    start('IE-1.14','Rozdzielnica, alarm i RACK','Elektryka   /   Smart Home')
    title(31,549,'01    Punkty i koryta   /   poziom sufitu')
    plan(30,341,mode='e')
    title(31,316,'02    Osie punktów   /   mm od 1 i A')
    rows=[]
    for k,v in P.items():
        if v[0]!='1.14' or k=='CAM06' or k in GARAZ:continue
        code=v[6].split(' ')[0]
        if code=='—' or k in ('SAT-ORS','W7'):code=v[5].split(' ')[0]
        if k=='W7':code='OUT7/8'
        if k=='SAT-ORS':code='INT-ORS'
        if k=='HV01':code='SG / TCP'
        rows.append((k,*v[2:5],code,v[7]))
    y=table(31,304,[('ID',37),('X',29),('Y',32),('Z',27),('Obwód / I/O',57),('Kabel',66)],sorted(rows),2.4,1.86)
    print('IE punkty',y)
    title(302,549,'03    RG   /   dwa pola po 14 × 24 M')
    for i,tag in enumerate(['A','B']):
        y=table(302,535-i*156,[('Pole '+tag,30),('Grupa E14',43),('Funkcja i rezerwa celowa',131),('M',19),('Luz',25)],din[14*i:14*i+14],2.46,2.7)
        print('IE DIN',y)
    title(302,222,'04    Zasilanie i sterowanie')
    for j,t in enumerate([
      'W5 • B1 / RG-Q31, C116 5×4. W6 • N / RG-Q05, C117 5×2,5. PC-AUT i LS01 (w garażu) • B1 / RA-Q10. W6 zostawić bez napięcia w RG. Wymagana blokada grzałki PC na EPS.',
      'GN30 • RA IO2.DO09 przez odpowiedni stopień. GN31 stałe. GN32 serwis. PG1 • CZ5 / RA IO1.DI10 → DO05. PG2 • Ł-T1 ręcznie. Bez zależności od HA i sieci LAN.',
      'T1-QT i T1-QA • osobne odpływy N dla chłodu i audio. W20 • tylko IT na UPS. Oznakować wszystkie źródła i odłączenia, także zasilanie z baterii. Zasilanie i SELV oddzielnie.',
      'SAT • 128 Plus + 7 INT-E, osobno INT-ORS, KD, ETHM-1 Plus. Z29 dym, Z39 i Z41 woda. W7 sprzętowo przez interfejs. Alarm bez HA. Wymagany test W7 i syreny równocześnie.',
      'T01 • energia i sygnały osobno na +2700 do T02 po WK. OC i TD • B13 do RA IO2.DI09/10, alarm niezależny. Osprzęt na północy pod osłoną, IP do potwierdzenia po montażu.']):
        paragraph(302,208-38*j,t)
    title(572,549,'05    RACK   /   42U, szyny od dołu')
    table(572,535,[('Zakres U',42),('Przeznaczenie',154),('Gł. mm',46)],
          [(str(u) if n==1 else f'{u}–{u+n-1}',name,d) for u,n,name,d in reversed(C['rack_u'])],2.7,2.95)
    title(572,305,'06    Pojemność   /   cel min. 30% wolne')
    table(572,292,[('Zasób',53),('Zajęte',47),('Razem',49),('Wolne',45),('%',48)],
          [(k,n,m,m-n,f'{100*(m-n)/m:.1f}') for k,(n,m) in loads.items()],2.8,3.05)
    paragraph(572,203,'Pierwszy U od +290. Puste U11, U19–20 i U32–42. U1–4 szyny 50 od frontu, reszta 100. Tył min. 130, UPS min. 200. Wyrzut górą. Sprawdzić złącza BP.')
    paragraph(572,164,'A / B oznaczają pola wspólnej RG, E / A / R pozycje E14.1–3. Aparaty grupować wg szyn N, B1 i B2 z osobnymi neutralnymi. Wysokości i dojścia wg F-1.14. GSU za osłoną.')
    paragraph(572,124,'Jedno urządzenie zasilane z wielu źródeł wymaga weryfikacji odłączenia. Przekroje z rev2 do przeliczenia po trasowaniu. Weryfikacja WE i prefabrykatora przed zamówieniem.')
    end()

def sanitary():
    start('IS-1.14','Pompa gruntowa, woda i magistrale','Instalacje sanitarne')
    for i,(tag,mode) in enumerate([('01    CO i solanka   /   pod stropem','s'),('02    Woda, ścieki i odpływy','water'),('03    Magistrale CO01 i CO02   /   w EPS, oś −0,15','tails')]):
        title(31+270*i,549,tag)
        plan(30+270*i,341,12000*i,mode)
    title(31,316,'04    Technologia   /   weryfikacja IS')
    table(31,303,[('ID',42),('Urządzenie',127),('Zakres Z',79)],[
        (k,desc,f'{int(obj[k][1])} … {int(obj[k][2])}') for k,desc in [
        ('PC','S1156-13 • 3×400 V'),('ZAS','INOX 400 l • 4,5 m²'),('BUF','BT 100 l • sprzęgło'),
        ('HX','PCS + osobny wymiennik'),('P1','Obieg wtórny CO01–03'),('NW-CO','CO • 25 l'),('NW-DZ','Glikol • 50 l'),
        ('NW-W','CWU • przepływowe 25 l'),('CYR','Mieszanie i cyrkulacja'),('SOL','3 sondy • 6 × PE40'),
        ('DZ-F','Napełnianie i filtr'),('WODA','WM, EA, filtr, reduktor, W7'),('ZM','Softcab 35 • do sprawdzenia'),
        ('M1','Zejście magistrali CO01'),('AC-T','Rezerwa chłodzenia urządzeń')]],2.72,2.7)
    paragraph(31,154,'D1–D3   /   9,97 kW z garażem przy −22°C. PC klasy 12 kW. Do potwierdzenia obwiednia mocy i ograniczenie po TRT / EED. Sprawdzenie rocznego poboru i ciśnień przed odwiertami.')
    paragraph(31,117,'Chłodzenie przez wymiennik, izolacja paroszczelna. Minimum 18°C i 2 K powyżej najwyższego punktu rosy. Zanik RH lub zasilania odcina chłód sprzętowo. Z4 garażu bez chłodu.')
    paragraph(31,80,'W-114   /   wywiew 30 m³/h, 51×132 w EPS piętra do 2.07. TR-114 • osobny transfer z H03 w 2.01, po akceptacji WK i IS. Bez zmian D3. Wywiew nie pokrywa zysków IT.')
    title(301,316,'05    Rzędne osi   /   poziome odcinki')
    rows=[]
    for k,(z,d,path) in C['trasy'].items():
        if k.startswith('T01'):continue
        from shapely.geometry import LineString
        rows.append((k,z,d,f'{LineString(path).length/1000:.2f}'))
    y=table(301,303,[('Trasa',65),('Oś Z mm',56),('Pas mm',58),('Rzut m',69)],rows,2.55,2.05)
    print('IS trasy',y)
    paragraph(301,126,'Z / P • zasilanie i powrót, czerwony i niebieski. DZ • solanka. ZM-W • woda za zmiękczaczem. SKR • 2% od +2150 do +2134. KB • kolektor WK-01. Zieleń • W-114. TR • wariant 30 m³/h. Kółka oznaczają piony. Długości tabeli tylko w poziomie.')
    paragraph(301,91,'WP2 DN50 • oś 2000 / −8600. KB DN110 ze spadkiem 2%, oś podana na wejściu orientacyjnie. Skropliny i popłuczyny przez widoczne przerwy. ZS1 na panelu przy +500. DOL z przerwą przy ZD.')
    title(571,316,'06    Rozdzielacze i pion S1')
    table(571,303,[('Obieg',34),('Przewód',62),('Oś Z mm',36),('Dokąd',116)],
        [('CO01','2 × 26×3','−150','1.15, szafka pod oknem O11. Osiem pętli'),
         ('CO02','2 × 26×3','−150','1.03, przez 1.13 i komunikację. Dziewięć pętli'),
         ('CO03','2 × 26×3','+'+str(S1['CO-P'][0])+' / +'+str(S1['CO-Z'][0]),'2.07, pionem S1 przez wnękę SP12a w 2.01'),
         ('S1 ZW','25×2,5','+'+str(S1['ZW'][0]),'2.03, pionem S1'),
         ('S1 CWU','20×2','+'+str(S1['CWU'][0]),'2.03, pionem S1'),
         ('S1 CYR','16×2','+'+str(S1['CYR'][0]),'2.03, pionem S1')],2.72,3.1)
    for j,t in enumerate([
        'Magistrala CO01 schodzi przy ścianie północnej za ZM i biegnie w izolacji podłogi pod PC, dalej przez SW03 i mur podokienny O11. Pętle, długości i nastawy na arkuszach CO. W 1.14 nie ma rur pętli.',
        'Pion S1: pięć rur w jednym otworze stropowym 320 × 250 z osłonami kablowymi T02. Zgoda konstruktora przed betonowaniem. Przekrój i podejścia na arkuszu IS-S1.',
        'P1   /   1,6 m³/h przy 3,8 m. Obliczeniowo CO01 516, CO02 396, CO03 585 l/h, razem 1,50 m³/h. Potwierdzić punkt na wykresie producenta przed zamówieniem pompy.',
        'U1   /   SOL na ścianie S, przepusty szczelne, każda sonda z regulacją. Wodomierz po stronie wschodniej wnęki. Wyjścia OGR i DOL w gruncie. Nie wiercić w ławach ani w T-0.2.']):
        paragraph(571,226-j*38,t)
    end()


if __name__=='__main__':
    audit_sources()
    if spatial():raise ValueError(spatial())
    function()
    electric()
    sanitary()
    if issues:raise SystemExit(1)
