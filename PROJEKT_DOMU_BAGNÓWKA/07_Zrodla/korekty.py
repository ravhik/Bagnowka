# Nakładka D01 na rozbieżności E2 sprzed rewizji D i E4B/E5 z P4
def correct(pts,cabs,furn,shifts,vents,circ,load,tab,e):
 t=load('Projekt wnetrz/_generator/data/e2c.json')['E2-01']['items']
 tab(e+'E4B_rejestr_zmian.csv');tab(e+'E5_rejestr_zmian.csv');tab(e+'E5_elementy.csv')
 ref={r[0]:r for r in furn}
 for k,code in [('O01','Biurko_gabinetu'),('O02','Krzeslo_biurowe'),('O03','Sofa_goscinna'),('O05','Szafa_goscinna'),('B02','Lozko_180'),('B03','Szafka_nocna_A'),('B04','Szafka_nocna_B'),('R01','Pralka'),('R02','Kosz_zrzutu'),('R03','Szafa_gospodarcza'),('L01','Blat_2_umywalki'),('L02','Kabina_100'),('L04','WC_podwieszane'),('W01','Stelaz_WC'),('W02','WC_podwieszane'),('W03','Umywalka_blat_86')]:
  r=ref[k];a=next(v for v in t if v['room']==r[1] and code in v['name'])
  r[3:7]=list(map(round,a['rect']));r[9]='E2 D'
 ref['O01'][8]='Biurko 1500 × 650 wg obrysu D, sprawdzić istniejące'
 ref['L01'][8]='Blat 1800, dwie umywalki • E5 poz. 53'
 ref['L02'][8]='Kabina 1000 × 1000';ref['L02'][7]=2000
 ref['W03'][8]='Blat 860 mm'
 ref['L04'][8]='WC ze stelażem'
 ref['O03'][8]='Sofa rozkładana'
 for k in ['E03','L03','L05','E10','E11','E12']:furn.remove(ref[k])
 for v in t:
  name=v['name']
  for code,k,h in [('Regal_na_ksiazki','O06',2100),('Komoda_RTV','B07',750),('Bidetta','BID',900),('Szafa_gospodarcza','R05',2200)]:
   if code in name and (k!='R05' or v['rect'][1]<-7000):
    furn.append([k,v['room'],'mebel',*map(round,v['rect']),h,code.replace('_',' '),'E2 D • H założenie' if k!='B07' else 'E5'])
 for k,x,y,xx,yy,desc in [('E10',6580,-8300,9540,-7670,'południe, drążki'),('E11',6580,-7670,7340,-6530,'zachód, półki'),('E12',8880,-7670,9540,-6520,'wschód, odkurzacz')]:
  furn.append([k,'1.12','szafa',x,y,xx,yy,2780,desc,'E5 poz. 100–102 • dopasować lica'])
 for k,x,y,h in [('DET07',11820,-9210,2800),('DET01',3470,-4930,2800),('CZ5',1250,-7550,2800),('GN8',17620,-6600,750),('GN50',17450,-7620,970),('TS01',11380,-4920,1500),('KL12',7950,-6530,1050),('Ł3',16620,-8120,350),('LN01',17620,-6900,250),('GN3',11685,-5640,1150),('GN52',13920,-6040,300)]:
  r=pts[k];shifts.append([k,r[1],r[3],r[4],x,y,'D01 • dostęp obok urządzenia lub poza szafą' if k in ['GN3','GN52'] else 'wg E4B / E5, sprawdzić po tynku'])
  r[3:6]=[x,y,h];r[11]='D01 • położenie warunkowe' if k in ['GN3','GN52'] else 'E4B / E5'
 pts['GN3'][12]='Na boku pola przy koszu zrzutu, dostęp bez odsuwania pralki. Sprawdzić klapę i kabel urządzenia.'
 pts['GN9'][6]='2 × 2P+Z w szafce umywalkowej IP44. Sprawdzić zasięg szuflad i strefy.'
 pts['GN50'][12]='Położenie wg E5. Sprawdzić strefy, szafkę i armaturę.'
 pts['Ł3'][6]='LED nocny pod szafką umywalkową, zasilacz dostępny w szafce.'
 pts['Ł3'][12]='E5 poz. 51, oś profilu orientacyjna.'
 pts['WC3'][12]='Oświetlenie z WC1. Mata lustra z E5 poz. 62 bez przydziału w rev2. Wstrzymać grzanie do decyzji WE.'
 del pts['K3'];del cabs['C003']
 circ['RPral-Q01'][3]=circ['RPral-Q01'][3].replace('K1, K3,','K1,')
 for k,alias,n,x,y,h,ob,d,src,l in [
 ('GN89','GN81','1.05',16620,-7620,1500,'RPral-Q10','Szafka lustrzana, 2 × 2P+Z, skoordynować z Ł2','GN50',2),
 ('GN90','GN82','1.05',17610,-9220,400,'RPral-Q10','Rezerwa WC, obok bidetty. Blokada do sprawdzenia stref natrysku','GN50',4),
 ('GN91','GN83','1.08',11700,-10150,500,'RPral-Q13','Rezerwa przy WC. Sprawdzić ścienne ogrzewanie','GN13',5)]:
  pts[k]=[k,n,'G',x,y,h,d,'RPral','stałe',ob,'D-'+k,'E4B / E5','Dawniej '+alias+' w E4B. IP i dostęp do sprawdzenia.']
  cabs['D-'+k]=['D-'+k,src,k,n,'YDYp 3×2,5',l,ob,'D01 założenie']
  circ[ob][3]+=' + '+k
 pts['GN86']=['GN86','1.01','G',11520,-5500,2000,'Puszka za lustrem K2. Tylko przyłącze 24 V, bez gniazda 230 V','RPral','PWM2.CH1-2','RPral-Q02','C002','E4B / D01','Wspólny tor K2. Potwierdzić DTR luster.']
 for k,xy in [('N-1.04',[15600,-5810]),('N-1.07',[14860,-15280])]:vents[k]['xy']=xy
 cabs['C449'][6]='RG-Q01';cabs['C450'][6]='RG-Q32'

 for k,n,g,x,y,h,d,br,ad,ob,wire,orig,ln in [
 ('GN84','1.10','G',8820,-13190,2700,'Dekoracje okresowe • maskownica J3, sprawdzić dostęp przy szynie','R-AUT','stałe','RA-Q05','YDYp 3×2,5','R-AUT',22),
 ('GN85','1.09','G',12860,-17150,2700,'Dekoracje okresowe • maskownica S3, sprawdzić dostęp przy szynie','R-AUT','stałe','RA-Q05','YDYp 3×2,5','R-AUT',27),
 ('KG1','1.09','T',13175,-13625,0,'Kolumna lewa, wylot w posadzce','RTV','stereo L','audio','OFC 2×2,5 w osłonie Ø25','RTV',4),
 ('KG2','1.09','T',13175,-16485,0,'Kolumna prawa, wylot w posadzce','RTV','stereo P','audio','OFC 2×2,5 w osłonie Ø25','RTV',4),
 ('WD1','1.10','T',11525,-10900,1450,'Rezerwa monitora SIP obok HA1-R • sprawdzić obsługę na głównym HA1','RACK','PoE • port do przydziału','LAN','U/UTP Cat.6','RACK',20)]:
  pts[k]=[k,n,g,x,y,h,d,br,ad,ob,'D-'+k,'E4B / D01','Rezerwa D01 • przed montażem sprawdzić z P4']
  cabs['D-'+k]=['D-'+k,orig,k,n,wire,ln,ob,'D01 założenie']
 circ['RA-Q05'][3]+=' + rezerwy GN84/85'

