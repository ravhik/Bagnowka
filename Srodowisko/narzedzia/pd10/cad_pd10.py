"""Arkusze pomieszczeń PD10. Model 1:1, układ A1, wydruk 1:1 bez dopasowania."""
from rys_pd import *
from san_pd10 import *
from shapely import MultiPoint
from shapely.affinity import translate

SK=25
import copy as _cp
m=_cp.copy(m)
m.pr={**m.pr,'projekt':dict(m.pr['projekt'],rewizja='PD10 / 3',data='2026-12-26')}
title={'F':'Funkcja i rozwinięcie','IE':'Elektryka i Smart Home','IS':'Sanitarne i chłodzenie'}
def lab(k):
    if k.startswith(('KT','OKD','PIR','DET','ZA','SY')):return 'T-SSWIN'
    if k.startswith(('AP','LAN','AU','HD','PN5','UP')):return 'T-LAN'
    if k.startswith('KL'):return 'E-STEROWANIE'
    if k.startswith('GN'):return 'E-GNIAZDO'
    if k in glowice:return 'O-OPRAWA'
    if pts[k][1]=='L':return 'O-LED'
    if pts[k][1]=='G':return 'E-SILA'
    return 'T-AUTOMATYKA'

def punkt(r,k,x,y,war,opis=True):
    if war=='S-WENTYLACJA':
        for d in (83,59):r.m.add_circle((x,y),d,dxfattribs={'layer':war})
    elif war=='O-OPRAWA':
        r.m.add_circle((x,y),49,dxfattribs={'layer':war})
        for a in [-1,1]:r.linia((x-35,y-35*a),(x+35,y+35*a),war)
    elif war in ('E-GNIAZDO','E-STEROWANIE'):
        r.wielokat(box(x-38,y-38,x+38,y+38),war)
        if war=='E-GNIAZDO':
            for j in [-15,15]:r.m.add_circle((x+j,y),6,dxfattribs={'layer':war})
        else:r.linia((x-38,y-38),(x+38,y+38),war)
    else:
        r.lam([(x-44,y),(x,y-44),(x+44,y),(x,y+44)],war,zam=True)
    if opis:r.opis(k,(x,y),SK,h=2.15,w=war,promien=4.5,maxr=35)

def pomiar(r,i,typ):
    x,y,u,v=rooms[i].bounds
    for j,l,h in [(0,x,u),(1,y,v)]:
        war=[l,h]
        if typ=='F':
            for k,a in M.items():
                if a[0]==i and a[1] not in ('dywan','noc','fotel','roslina','lustro'):
                    war.extend([a[2+j],a[2+j]+a[4+j]])
        if typ=='IE':war+=[a[2+j] for k,a in pts.items() if a[0]==i]
        if typ=='IS':war+=[a['xy'][j] for a in V.values() if a['pom'][:4]==room(i)]
        if typ=='IS':
            for n,(ii,*_) in co.items():
                if ii==i:war+=SYSTEM['pola_co'][n][j:4:2]
        q=[l]
        for a in sorted(war):
            if a-q[-1]>160 and h-a>160:q.append(a)
        q.append(h)
        for t,od in ((q,570),([l,h],800)):
            r.wymiary(t,(v+od if not j else x-od),SK,'xy'[j],v if not j else x,j='mm')
    ot=[a for a in B.otwory.values() if a['kond']==1 and (a['pom']==room(i) or i==1) and 'skrzydlo' in a]
    if i==1:ot=[a for a in ot if a['rect'][1]<-10000]
    for a in ot:
        l,b,h,d=a['rect']
        if a['strona']=='V':r.wymiary([y,b,d,v],u+570,SK,'y',u,j='mm')
        elif i!=1:r.wymiary([x,l,h,u],y-555,SK,'x',y,j='mm')
    if i==1:r.wymiary([x,*[a['rect'][j] for a in ot for j in (0,2)],u],y-555,SK,'x',y,j='mm')

def elewacja(r,i,pr,drugi=False):
    off=60000 if drugi==3 else 30000 if drugi else 0
    przed=set(e.dxf.handle for e in r.m)
    x,y,u,v=rooms[i].bounds
    side=pr['widok'].split()[0]
    def proj(a,b):
        if side=='Zachód':return b-y
        if side=='Wschód':return v-b
        return a-x if side=='Północ' else u-a
    dl=v-y if side in ('Zachód','Wschód') else u-x
    def wysok(t):
        a,b={'Zachód':(x,y+t),'Wschód':(u,v-t),'Południe':(u-t,y),'Północ':(x+t,v)}[side]
        return H(X('M06') if i==5 and side=='Wschód' else a,b,i)
    profile=[(t,wysok(t)) for t in np.linspace(0,dl,220)]
    r.lam([(0,0),*profile,(dl,0)],A,zam=True)
    for k,o in B.otwory.items():
        if o['kond']!=1 or o['pom']!=room(i) or o['strona']!={'Zachód':'W','Wschód':'E','Południe':'S','Północ':'N'}[side]:continue
        if side=='Wschód' and o['strona']!='E':continue
        a,b,c,d=o['rect']
        aa=proj(a,b);bb=proj(c,d)
        dol,gora=[z-3230 for z in o['z']]
        w0,w1=o.get('trapez',[gora-dol]*2)
        r.lam([(aa,dol),(bb,dol),(bb,dol+w1),(aa,dol+w0)],'A-STOLARKA',zam=True)
        if 'slemie' in o:
            sl=o['slemie']-3230;q0,q1=aa,bb
            if 'trapez' in o:                                   # stałe pole tylko pod częścią otwieraną
                q0=proj(a+(c-a)*o['podzial'][0],b)
                r.linia((q0,dol),(q0,dol+w0+(w1-w0)*o['podzial'][0]),'A-STOLARKA')
            r.linia((q0,sl),(q1,sl),'A-STOLARKA',lineweight=50)
            r.tekst('pole stałe do H '+str(sl),((q0+q1)/2,(dol+sl)/2),1.9,SK,tlo=True)
            r.tekst('uchylne, klucz' if i==1 else 'otwierane',((q0+q1)/2,sl+150),1.9,SK,tlo=True)
    wys=[0]
    if drugi and i==7:
        import technika_t2
        for key,cz in technika_t2.bryly().items():
            if key not in ('K-FCO','K-ZAB'):continue       # centrala i kanały są za ścianą-szafą (P-252), pokazuje je IS-12
            byly=set()
            for c in cz:
                if c.nazwa=='LED':continue
                pol=MultiPoint([(proj(a,b),z) for a,b,z in c.V]).convex_hull.intersection(box(0,0,dl,2100)).simplify(4)
                if pol.area<1900 or pol.bounds in byly:continue
                byly.add(pol.bounds);r.wielokat(pol,'W-MEBLE' if key[1]=='-' else W)
        for key in ('AHU','CO03'):
            a,b,z,c,d,h=Y['technika'][key]
            r.tekst(key,((a+c)/2-x,(z+h)/2-3230),2,SK,gr=True,tlo=True)
            wys.extend([z-3230,h-3230])
    for k in pr['elementy']:
        drawn=set()
        for c in parts[k]:
            pol=MultiPoint([(proj(a,b),z) for a,b,z in c.V]).convex_hull.simplify(4)
            if pol.area<1900 or pol.bounds in drawn:continue
            drawn.add(pol.bounds)
            r.wielokat(pol,'W-MEBLE')
        wys.append(max(t.bbox()[1][2] for t in parts[k]))
    if i==7 and side=='Północ':                                # P-250: szafa RP1, drzwi w strychu
        a,b,z,c,d,h=Y['technika']['RP1']
        for q in (0,1):r.wielokat(box(proj(a,b)+(c-a)/2*q,z-3230,proj(a,b)+(c-a)/2*(q+1),h-3230),W)
        r.tekst('RP1',(proj((a+c)/2,b),(z+h)/2-3130),2.2,SK,gr=True,tlo=True)
        wys.extend([z-3230,h-3230])
    if i==6 and side=='Północ':                                # W17 nad lustrem T16
        wx,wy,wz=pts['W17'][2:5];wt=proj(wx,wy)
        r.wielokat(box(wt-399,wz-149,wt+399,wz+150),'S-WENTYLACJA')
        r.tekst('W17',(wt,wz),2.0,SK,gr=True,tlo=True);wys.extend([wz-149,wz+150])
    if i==1 and side=='Zachód':                                # P-250: pion SP12a na północ od okna
        import technika_t2
        q_=proj(3728,technika_t2.T['nad_sufitem']['pion']['y'][0]-15);k_=proj(3728,technika_t2.T['nad_sufitem']['pion']['y'][1])
        r.wielokat(box(min(q_,k_),0,max(q_,k_),2500),W)
        r.tekst('pion kanałów',((q_+k_)/2,1250),2,SK,gr=True,tlo=True,rot=90)
    if i in (2,4,5):                                           # P-255 / 2.02 / 2.05: osprzęt na widoku, tapeta w 2.02 i 2.04
        os_h=set()
        for k_,(ii,gr,xx,yy,z_,*_) in sorted(pts.items(),key=lambda q_:(q_[1][4],proj(*q_[1][2:4]))):
            if i==4:
                na={'Zachód':xx<12330,'Wschód':xx>17460,'Południe':yy<-8000 and xx<17400,'Północ':yy>-4640}[side]
            elif i==5:
                na={'Zachód':xx<13670,'Wschód':xx>17460,'Południe':yy<-12665,'Północ':yy>-8920}[side]
            else:
                na={'Zachód':xx<2800,'Wschód':xx>7650,'Południe':yy<-8290 and xx>2800,'Północ':yy>-4640}[side]
            if ii!=i or not na or gr not in 'GKT' and k_[:2] not in ('LN','KC') or k_ in ('KT15','KT16','KT17','P2','P4','P6'):continue
            t_=proj(xx,yy);r.wielokat(box(t_-(75 if k_[:2]=='GN' else 40),z_-40,t_+(75 if k_[:2]=='GN' else 40),z_+40),'E-GNIAZDO' if gr=='G' else 'O-OPRAWA' if gr=='L' else 'E-STEROWANIE')
            r.tekst(k_,(t_,z_+(95 if len(os_h)%2 else -95)),1.8,SK,tlo=True);os_h.add(k_);wys.append(z_)
        if i==4 and side=='Zachód':
            import tapeta_204 as T4
            for kol_,p_ in T4.ksztalty():
                if kol_ in (T4.KOL['lakier'],T4.KOL['felga'],T4.KOL['szyba']):r.lam(p_,'A-SCIANA-KRESK',zam=True)
            r.linia((0,1222),(dl,1222),'A-SCIANA-KRESK')
        if i==2 and side=='Wschód':
            import tapeta_202 as T2
            for kol_,p_ in T2.ksztalty():
                if kol_ in (T2.KOL['sl_ciemny'],T2.KOL['sl_sredni'],T2.KOL['sl_jasny'],T2.KOL['krem'],T2.KOL['ksiezyc']):r.lam(p_,'A-SCIANA-KRESK',zam=True)
            r.linia((0,1222),(dl,1222),'A-SCIANA-KRESK')
    r.wymiary([0,dl],-230,SK,odn=0,j='mm')
    r.wymiary([*wys,round(wysok(0))],-370,SK,'y',0,j='mm',minseg=105)
    r.tekst('±0,00',(-430,-95),2.1,SK)
    if drugi:
        for e in r.m:
            if e.dxf.handle not in przed:e.translate(off,0,0)
    split=i not in (1,6)
    if drugi==3:
        cx=off+dl/2
        if i==6:
            cx=off+(13020-x+dl)/2
        r.rzutnia(510,95,315,151,(cx,1350),SK)
        r.pt(('04    /    ' if i==6 else '05    /    ')+pr['widok']+('    •    osprzęt i obrys grafiki' if i in (2,4) else '' if i==6 else '    •    osprzęt i wysokości'),521,249,3,gr=True)
        return
    if i in (1,7) and drugi:
        r.rzutnia(510,95,315,151,(off+dl/2,1350),SK)
        r.pt('04    /    '+('Północ    •    ściana-szafa, VAC, RP1, CO03' if i==7 else 'Zachód    •    okno O8 nad siedziskiem H03'),521,249,3,gr=True)
        return
    r.rzutnia(275 if drugi else 28,16,(260 if drugi else 235) if split and i!=7 else 480,151,(off+dl/2-(180 if i==1 or i==4 and not drugi else 0),1350),SK)
    r.pt(('04    /    ' if drugi else '02    /    ')+pr['widok']+'    •    wybrane elementy    /    ±0,00 = +3,23 budynku',276 if drugi else 30,172,3,gr=True)

def san(r,i):
    g=rooms[i].buffer(300,join_style=2)
    for nr,(ii,z,p,l,doj) in co.items():
        if i!=ii:continue
        r.lam(z,'S-CO-ZAS')
        r.lam(p,'S-CO-POW')
        r.opis('CO03.'+nr,z[0],SK,2.2,'S-CO-ZAS')
        r.linie(doj.intersection(g),'S-CO-DYL')
    for k,w,l in trasy():
        if w=='S-WENT-KANAL' and k in V and i not in (1,7,int(k[5])):continue
        r.linie(l.intersection(g),w)
    for a in B.otwory.values():
        if 'skrzydlo' in a and a['kond']==1 and (i==1 or room(i)==a['pom']):
            x,y,u,v=a['rect']
            r.linia((x,(y+v)/2),(u,(y+v)/2),'S-CO-DYL') if u-x>v-y else r.linia(((x+u)/2,y),((x+u)/2,v),'S-CO-DYL')
    if i==3:
        for k,xy in SYSTEM['odpływy'].items():
            punkt(r,k,*xy[0],'S-KAN')
        punkt(r,'KS1',11900,-5000,'S-KAN')
        r.m.add_circle(Y['zsyp']['os'],150,dxfattribs={'layer':'S-KAN'})
        r.opis('WK-01',Y['zsyp']['os'],SK)
    if i==1:
        punkt(r,'S1',2940,-8690,'S-WOD-ZW')
        xx=sum(SYSTEM['dylatacja_holu'])/2
        r.linia((xx,-9630),(xx,-10797),'S-CO-DYL')
        r.opis('DYL / 300',(xx,-10450),SK,2.1,'S-CO-DYL')
    if i==1:
        import technika_t2
        N_=technika_t2.T['nad_sufitem'];q=N_['klapa'];o=N_['tunel']
        r.wielokat(box(*q),'S-WENTYLACJA');r.opis(['Klapa 600 × 600','skrzynka NG'],((q[0]+q[2])/2,(q[1]+q[3])/2),SK,2.1,'S-WENTYLACJA')
        r.wielokat(box(o['x'][0],o['y'][0],o['x'][1],o['y'][1]),'S-WENTYLACJA')
    for k,a in V.items():
        if i==int(k[5]):punkt(r,k,*a['xy'],'S-WENTYLACJA')
    # Korytarze na całej kondygnacji, osobno gałęzie powietrzne i dojścia CO.
    for j in (0,1):
        off=30000*(j+1)
        def mapa(l,w):r.linie(translate(l,xoff=off),w)
        for ii,g0 in rooms.items():
            mapa(g0.boundary,'A-SCIANA-PRZEKROJ')
            a,b=B.d['pomieszczenia'][room(ii)]['punkt']
            r.tekst(room(ii),(a+off,b),1.9,100,tlo=True)
        if j==0:
            for n,(ii,z,p,l,doj) in co.items():
                mapa(doj,'S-CO-ZAS' if ii==i else 'A-NAD')
                mapa(box(*SYSTEM['pola_co'][n][:4]).boundary,'S-CO-DYL')
            r.tekst('CO03',(9100+off,-12100),2.1,100,tlo=True)
        else:
            for k,w,l in trasy():
                mapa(l,w)
                if k in V:r.m.add_circle((V[k]['xy'][0]+off,V[k]['xy'][1]),130,dxfattribs={'layer':'S-WENTYLACJA'})
        r.rzutnia(28+230*j,22,215,145,(off+10100,-10800),100)
        r.pt(('02    /    Dojścia od CO03' if not j else '03    /    Powietrze i woda')+'    •    1:100',30+j*230,173,3,gr=True)

def arkusz(i,typ):
    p=pokoje[i];pr=p['projekt']
    nr=typ+'-'+room(i)
    r=Rys('A1',nr,p['nazwa']+'   /   '+title[typ],
          'PD10    /    '+pr['temat']+'    •    wymiary w mm od lica wykończonego    /    góra rysunku zgodna z K-3',
          'Wnętrza i koordynacja','1:25 + 1:100' if typ=='IS' else '1:25',m,'Do akceptacji — nie do realizacji')
    kat=math.radians(m.pr['uklad']['polnoc_deg'])
    r.p.add_circle((484,546),7,dxfattribs={'layer':'X-OPISY'})
    r.p.add_lwpolyline([(484+a*math.cos(kat)-b*math.sin(kat),546+a*math.sin(kat)+b*math.cos(kat)) for a,b in [(0,7),(-2,-5),(0,-2),(2,-5),(0,7),(0,-2)]],dxfattribs={'layer':'X-OPISY'})
    r.pt('N',482,556,3,gr=True)
    r.podzialka(32,548,SK,3)
    x,y,u,v=rooms[i].bounds
    r.rzutnia(23,180,495,350,((x+u)/2-(180 if i==1 else 0),(y+v)/2-(440 if i==3 else 0)),SK)
    if i==3 and typ!='IS':
        r.wielokat(box(9410,-10932,11900,-10812),A)
        r.tekst('SP09   /   od strony holu',(10800,-11080),2,SK)
    structure(r,SK,i)
    for a in B.sciany.values():
        if a['kond']==1:
            for rect in a['rdzen']:
                g=box(*rect).intersection(rooms[i].buffer(320,join_style=2))
                if g.area:r.kreskuj(g,'MUR',SK)
    furnish(r,SK,i,'D' if typ=='F' else 'X')
    pomiar(r,i,typ)
    if typ=='F':
        r.linie(contour(2000).boundary.intersection(rooms[i]),'K-STREFA')
        r.wielokat(box(*Y['strefy'][i]),K)
        if i==5:
            a,b=Y['slup']
            r.wielokat(box(a-60,b-60,a+60,b+60),A)
        if i==3:
            r.lam([(9770+700*math.cos(t),-6950+700*math.sin(t)) for t in np.linspace(math.pi/2,math.pi,28)],'A-OTWIERANIE')
        elewacja(r,i,pr)
        dodatkowe={1:('Zachód • O8',['H03']),2:('Południe • D02',['D02']),3:('Wschód • A06 i N2',['W1','A18','A06','A14','N2']),4:('Południe • szafa C02',['C02']),5:('Północ • M02',['M02']),7:('Północ • VAC',['VAC'])}
        if i in dodatkowe:
            nazwa,lista=dodatkowe[i]
            elewacja(r,i,dict(widok=nazwa,elementy=lista),True)
        if i==4:elewacja(r,i,dict(widok='Zachód • tapeta, oparcie, łóżko',elementy=['C01','C07','C10']),3)
        if i==2:elewacja(r,i,dict(widok='Wschód • tapeta, oparcie, łóżko',elementy=['D01','D07','D10']),3)
        if i==3:elewacja(r,i,dict(widok='Północ • WC, wanna i wnęka',elementy=['A16','A02','WC3','W1']),3)
        if i==5:elewacja(r,i,dict(widok='Zachód • łóżko, oparcie M10, szafka M07',elementy=['M01','M07','M10']),3)
        if i==6:elewacja(r,i,dict(widok='Północ • lustro T16 od narożnika, W17 i wolna strefa ćwiczeń',elementy=['T16','T12','T03']),3)
    if typ=='IS':san(r,i)
    if typ=='IS' and i==3:
        for xx,yy,a,b in [(7860,-6900,7860,-6450),(11400,-8140,12100,-8140)]:
            r.linia((xx,yy),(a,b),'K-KOLIZJA',lineweight=70)
        r.pt('CO03.06   /   wstrzymać odcinki ścienne z PW przy GN38 i N2. Uzgodnić nowe pole z WS.',32,193,2.45,gr=True)
    if typ!='IS':
        # Symbole zajmują miejsce, zanim powstaną opisy
        for k,a in pts.items():
            if (a[0]==i or i==1 and k in ('KL14','KL18','PN5','W16')) and not k.endswith('-RP1'):
                r.zajete+=[box(q[0]-52,q[1]-52,q[0]+52,q[1]+52) for q in glowice.get(k,[a[2:4]])]
        for k,a in pts.items():
            if a[0]!=i and not (i==1 and k in ('KL14','KL18','PN5','W16')):continue
            if k.endswith('-RP1'):continue   # wewnątrz szafy, w tabeli
            for j,(xx,yy) in enumerate(glowice.get(k,[a[2:4]])):
                punkt(r,k,xx,yy,lab(k),typ=='IE' and j==0)
            if k in Y['szyny_sala']:
                xx,l,h,_=Y['szyny_sala'][k]
                r.linia((xx,l),(xx,h),'O-OPRAWA')
        for k,(ii,l,h,yy,*_) in Y['szyny'].items():
            if ii==i:r.linia((l,yy),(h,yy),'O-OPRAWA')
        for k,a in V.items():
            if int(k[5])==i:punkt(r,k,*a['xy'],'S-WENTYLACJA',typ=='IE')
    x0=521
    def tabelka(y0,kol,data,tyt):
        return r.tabela(x0,y0,kol,data,h=2.25,pad=1.45,tytul=tyt)-10
    def blok(xx,yy,s,t,w=293):
        r.pt(s,xx,yy,3.2,gr=True)
        return r.pakapit(t,xx,yy-6,w,h=2.6,inter=1.65)-12
    y0=544
    if typ=='F':
        rows=[]
        for k,a in M.items():
            if a[0]!=i:continue
            rows.append([k,a[2],a[3],fmt(a[4:6]),a[6] or 'skos',a[8]])
        y0=tabelka(y0,[('ID',22),('X min',25),('Y min',25),('X × Y',43),('H',22),('Wyposażenie i założenia',158)],rows,'01    /    Wykaz wyposażenia    •    gabaryt w rzucie, osie domu')
        y0=tabelka(y0,[('Próba',76),('Wynik',48),('Warunek użytkowania',171)],miary[i],'03    /    Ergonomia    •    założenia PD10')
        for k,h in [('wykonczenie','Materiały i podziały'),('scenariusz','Codzienne użytkowanie'),('koordynacja','Koordynacja z instalacjami')]:
            y0=blok(x0,y0,h,pr[k])
        y0=blok(x0,y0,'Jak czytać rysunek','Przerywany obrys K-STREFA oznacza pole użytkowe i linię H 2000, jeśli występuje. Łuki oznaczają skrzydła, obrysy przy frontach pokazują wysuw. Nakładka punktów według IE i IS. Przed produkcją zmierzyć wnęki i skosy.')
    if typ=='IE':
        rows=[]
        for k,a in p['punkty'].items():
            xx,yy,z=a['xyz']
            ad=a['ster'].replace('RP1/','').split(' — ')[0]
            rows.append([k,xx,yy,z,round(xx-x),round(v-yy),a['obwod'].replace('RP1-','').split(' (')[0],ad,a['kabel'][0]])
        y0=tabelka(y0,[('ID',30),('X',23),('Y',23),('H',20),('ΔX',21),('ΔY',21),('Tor',27),('Kanał / powiązanie',96),('Trasa',35)],rows,'01    /    Osie punktów    •    ΔX od lewej i ΔY od góry prostokąta pomieszczenia')
        y0=blok(x0,y0,'Sterowanie miejscowe',pr['sterowanie'])
        y0=blok(x0,y0,'Osie i wyposażenie',pr['koordynacja'])
        funkcje=[[k,a['funkcja'],a['kabel'][1],a['kabel'][2]] for k,a in p['punkty'].items() if k not in glowice or k.endswith('a')]
        y0=tabelka(y0,[('Punkt',31),('Przeznaczenie wg PD10 / rev2 • osie wg tabeli 01',168),('Przewód odniesienia',68),('PW m',27)],funkcje,'05    /    Funkcje i okablowanie    •    długości do ponownego pomiaru')
        blok(32,147,'02    /    Oznaczenia i przewody','Okrąg z krzyżem • oprawa. Podwójny okrąg • wentylacja. Kwadrat • gniazdo lub klawisz. Romb • czujnik, wyprowadzenie lub urządzenie. Wspólna oś na różnych wysokościach oznacza osobne punkty. H od posadzki. X i Y od 1/A. Ujemny wymiar lokalny oznacza punkt poza obwiednią pokoju. Identyfikatory poddasza czytać z prefiksem PD/.',445)
        blok(32,111,'03    /    Przed montażem','Obwody Q w RP1. Odrębne puszki i trasy dla 230 V oraz SELV i LAN. Osprzęt na nośnych bez bruzd. Wysokości styków i strefy czujek sprawdzić z kartą urządzenia. Obciążenia, zabezpieczenia i przejścia uzgodnić z WE. Tabela przewodów, funkcji i zmian w wyciągu instalacji.',445)
        blok(32,75,'04    /    Odbiór','Sprawdzić reakcję każdego klawisza bez LAN i HA, powrót po zaniku napięcia, brak samoczynnego uruchomienia pieca i grzania. Potwierdzić ciągłość PE, izolację, ochronę przez wyłączenie i RCD pomiarami. Nie zasilać urządzeń z niepotwierdzonych obwodów.',445)
    if typ=='IS':
        rows=[]
        for n,b in obwody.items():
            if b['room']!=room(i):continue
            rows.append([b['id'],b['zone'],b['kind'],round(b['T']*1000),b['L'],round(co[n][3].length/1000,1) if n in co else 'do WS',b['flow'],b['Q'],'tak' if b['cool'] else 'nie'])
        y0=tabelka(y0,[('Pętla',37),('Strefa',30),('Typ',37),('T mm',27),('PW m',31),('Pole m',35),('PW l/h',31),('PW W',30),('Chł.',28)],rows,'01    /    CO03 • długość samego ślimaka bez podejść a założenia PW IS')
        vv=[[k,*a['xy'],a['q'],a['rury'],a['rodzaj']] for k,a in V.items() if int(k[5])==i]
        if vv:y0=tabelka(y0,[('Terminal',47),('X',40),('Y',40),('m³/h',40),('Liczba Ø90',48),('Funkcja',76)],vv,'04    /    Wentylacja • strumienie PW IS, przesunięcia PD10')
        if i==3:
            rows=[[k,*q[0],next(a['dn'] for a in ins['fix'] if a['id']==k),round(LineString(q).length),round(LineString(q).length*.02,1)] for k,q in SYSTEM['odpływy'].items()]
            y0=tabelka(y0,[('ID',34),('X',45),('Y',45),('DN',36),('L rzutu mm',59),('Spadek 2% mm',71)],rows,'05    /    Odpływy do KS1 • strefę wokół WK-01 pozostawić wolną')
        osie=[]
        for nr,(ii,z,powr,l,doj) in co.items():
            if ii==i:osie.append([nr,*SYSTEM['pola_co'][nr][:4],round(doj.length/1000,1),round((l.length+2*doj.length)/1000,1)])
        y0=tabelka(y0,[('CO03',29),('X min',37),('Y min',37),('X max',37),('Y max',37),('Dojście m',49),('Razem ok. m',61)],osie,'06    /    Osie skrajne i długości geometryczne bez łuków i zapasu')
        for t,opis in [('Warunki lokalne',pr['koordynacja']),('Ogrzewanie i chłodzenie','Czerwone zasilanie i niebieski powrót. Oś dojścia pary rur w izolacji do rozdzielacza na schemacie 02. Obrysy spiral bez promieni gięcia. Próg oznacza dylatację i konieczność osłony. Przed wykonaniem WS przeliczy moc po odjęciu zabudów, hydraulikę, przejścia i punkt rosy.'),('Powietrze i woda','Na 03 osie wiązek wentylacji i gałęzie wody. ZW zielona, CWU czerwona, CYR fioletowa, odpływy brązowe. Przebiegi w rzucie do sprawdzenia w przekroju. Rewizje i dostęp do serwisu mają pozostać wolne. Bez podwieszeń i bez otworów w konstrukcji bez WK.'),('Podstawy','PW K K-3/K-4, PB A02, Projekt sanitarny WK-02 / CO-02 / W-02. Tabela PW podaje stan odniesienia przed korektą wnętrz. Porównać zmienione pola z OZC. Projekty izolacji, przejść i nastaw pozostają do uzgodnienia z WS.')]:
            y0=blok(x0,y0,t,opis)
    assert y0>65,(nr,y0)
    print(r.nr,round(y0),r.zapisz(),flush=True)

from sprawdz_pd10 import miary, X
for i in pokoje:
    for typ0 in title:
        if typ0=='IS':continue  # Nowy rysunek w is_pd11.py
        if os.getenv('PD_ARKUSZE') and (typ0+'-'+room(i)) not in os.environ['PD_ARKUSZE'].split(','):continue
        if i in (1,2,3,4,5,6) or typ0=='IE' and i==7:m.pr['projekt']['data']='2026-12-28'      # P-280, P-281, P-291
        else:m.pr['projekt']['data']='2026-12-29'      # P-330: F-2.07
        arkusz(i,typ0)
