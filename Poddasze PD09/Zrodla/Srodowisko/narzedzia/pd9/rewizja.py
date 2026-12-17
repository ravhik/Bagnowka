from dane import *
import copy
y=copy.deepcopy(base);y['rewizja']='PD09'
a=y['meble'];y['gra']={'tyl_biezni':list(rear(v['D']['T01']).bounds),'gryf_z_obsluga':[11570,-14300,14770,-13700]}
y['gra_T06']=[12080,-15382.5,14820,-13857.5]
y['strefy'][6]=[13500,-15100,15300,-13050]
for k in ('T18','T13','T02'):a.pop(k,None)
q={'T04':('gorilla','Gorilla Sports 2974 • wyciąg górny i dolny, siedzisko na północ'),'T08':('grpark','Corength 2 m Ø28 • pozycja spoczynkowa'),'T12':('b500','Bench 500 składana • ławka ruchoma'),'T20':('talerze','Talerze, maty i rollery pod skosem'),'T16':('lustro','Lustro 1600 × 1830 z osłoną na czas gry')}
for k,z in state('D','sila').items():
 if k in q:t,n=q[k]
 else:t,n=a[k][1],a[k][8]
 a[k]=[6,t,*z,n,None]
y['osie'].update({'W17':[14085,-12832,2240],'GN43':[13900,-17155,300],'GN66':[14440,-17155,300],'GN68':[10125,-16280,800],'Si2a':[10410,-13760,98],'Si2b':[10570,-15490,122]})
y['tryby']={}
for md in ('Bieg','Gra','Tenis','Gryf'):
 tab={}
 for k,z in state('D',md.lower()).items():
  if z==a[k][2:8]:continue
  t={'T01':'foldrun','T08':'wolny','T12':'bpark'}.get(k,a[k][1])
  tab[k]=[6,t,*z,a[k][8],None]
 if md=='Tenis':tab['T06']=[6,'tenis',12080,-15382.5,2740,1525,915,'E','TTT 130.2 • rozłożony',None]
 y['tryby'][md]=tab
y['zrodla'].update(gorilla='https://www.gorillasports.pl/wyciag-atlas-treningowy-do-sciany,3,4590,2974',b500='https://www.decathlon.pl/p/lawka-do-treningu-silowego-domyos-bench-500-skladana/367264/c1m8948872',grpark='https://www.decathlon.pl/p/gryf-do-treningu-silowego-corength-2-m-28-mm/9291/m8289900')
for k in ('szczeble','lawkast'):y['zrodla'].pop(k,None)
(S.DANE/'poddasze_PD09.yaml').write_text(yaml.safe_dump(y,allow_unicode=True,sort_keys=False),'utf8')
p=S.DANE/'projekt.yaml';t=p.read_text('utf8');ids={l['id']for l in yaml.safe_load(t)['rejestr_zmian']}
for i,old,new,why,who in [(144,'P-140 / P-142 / P-143 • stacja elektryczna','T04 Gorilla Sports 2974 mechaniczny. Bez GN-T04 i QT. Składany tylko pas T01, ławka na postoju. Zastępuje wcześniejszy dobór, zachować korekty GN43, GN66, GN68 i Si2','Limit 5000 zł na system siłowy • decyzja inwestora','inwestor / WE / konstruktor'),(140,'PD08 bez bramy','D • wyciągi Speediance, ławka składana i gryf wolny, bez T02','Nowe wytyczne inwestora • próba pełnego T06','WK / inwestor'),(141,'Drabinka i W17 przy wejściu','Bez drabinki. W17 na SP07 nad lustrem','Decyzja inwestora','IS / WE'),(142,'Wspólne gniazda sali','Dedykowana rezerwa QT do T04, zmiany osi GN43, GN66, GN68 i Si2','Wyciąg elektryczny i koordynacja wyposażenia','WE'),(143,'T05 i T06 w PD07B','Tryby treningu, T05 oraz T06 po złożeniu platformy i pasa bez przesuwania','Uwolnienie środka','inwestor')]:
 if 'P-'+str(i) not in ids:t+='\n  - '+json.dumps(dict(id='P-'+str(i),gdzie='PD09 • 2.06',bylo=old,jest=new,dlaczego=why,adresat=who,status='do uzgodnienia',rys='D01 / D02 / E09'),ensure_ascii=False)
yaml.safe_load(t);p.write_text(t.rstrip()+'\n','utf8')

