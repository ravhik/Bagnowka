import os
if os.environ.get('BAG_PD10')=='1':
 from punkty_pd10 import *
else:
 from inst_pd import *
from bagnowka.ifc_budynek import IfcBudynek
from bagnowka.ifc import guid
import sys
import ifcopenshell as I
B.migracja_instalacji=[room(i) for i in rooms]
if os.environ.get('BAG_PD10')=='1':
 import rekuperacja_ifc
 B.zawory_aktualne=True   # P-325: zawory z bazy, nie z PW IS
 Q_IFC=rekuperacja_ifc.Q_POD
else:Q_IFC={}
def build():
 f=IfcBudynek(m,B)
 for e in f.f.by_type('IfcElement'):
  if (e.Tag or '').startswith('SUF-'):e.Name=e.Tag+' Okładzina bezpośrednia jętek • H2500 do sprawdzenia'
 f.element('IfcPlate','USERDEFINED','PD-RP-F','Szafa RP1 natynkowa z osłoną kabli',f.rep(rp),pom=eq['RP1']['pom'],dane=dict(Zrodlo='P-251'))
 for k,v in localpanels.items():
  f.element('IfcCovering','CEILING','SUF-'+Y['rewizja']+'-'+k,'Płaskie pole instalacyjne',f.rep([v]),pom=room(int(k[0])),dane=dict(Zrodlo=Y["rewizja"]))
 if os.environ.get('BAG_PD10')=='1':
  for t_,n_,kk in (('OB-2.07','Ściana-szafa rekuperacji, drzwi i panele zdejmowane','K-ZAB'),('FCO-2.07','Front szafki rozdzielacza CO03','K-FCO')):
   f.element('IfcCovering','CLADDING',t_,n_,f.rep(przesun([q for q in BRYLY[kk] if q.nazwa!='LED'],(0,0,3230))),pom=room(7),dane=dict(Zrodlo='P-252'))
 from collections import defaultdict
 systems=defaultdict(list)
 for k,cc in parts.items():
  i,t,*_=M[k]
  cl,pr={'WC3':('IfcSanitaryTerminal','TOILETPAN'),'W1':('IfcSanitaryTerminal','BATH'),'U3':('IfcSanitaryTerminal','WASHHANDBASIN'),'N2':('IfcSanitaryTerminal','SHOWER'),'H04':('IfcRailing','GUARDRAIL'),'H05':('IfcRailing','GUARDRAIL'),'A11':('IfcSpaceHeater','RADIATOR')}.get(k,('IfcFurniture','USERDEFINED'))
  if k in ('M06','T17'):cl,pr='IfcCovering','CLADDING'
  a=f.element(cl,pr,k,M[k][-2],f.rep(przesun(cc,(0,0,3230))),pom=room(i),dane=dict(Zrodlo=Y['zrodla'].get(t,'PD09 • projekt indywidualny / referencja'),Status='koordynacja',Model=t))
  if cl=='IfcSanitaryTerminal':systems['KS'].append(a)
 for k,o in V.items():
  i=int(o['pom'][3]);x,y=o['xy'];z=3230+H(x,y,i)
  a=f.element('IfcAirTerminal','DIFFUSER',k,o['rodzaj'],f.rep(przesun(term[k],(0,0,3230))),pom=room(i),dane=dict(Strumien_m3h=Q_IFC.get(k,o['q']),Zrodlo='IS + '+Y['rewizja']))
  systems['WM'].append(a)
 for k,a in pts.items():
  if k=='CO03':
   el=next(q for q in f.f.by_type('IfcElement') if q.Tag==k)
   pp=f.run('pset.add_pset',f.f,product=el,name='BAG_Podlaczenie')
   f.run('pset.edit_pset',f.f,pset=pp,properties={'Kabel':a[7],'Adres':a[5]})
   continue
  i,g,x,y,z,addr,c,kab,opis=a
  cl={'L':'IfcLightFixture','K':'IfcSensor','G':'IfcOutlet','T':'IfcCommunicationsAppliance'}[g]
  if k.startswith('KL'):cl='IfcSwitchingDevice'
  if k.startswith(('W1','HD')):cl='IfcJunctionBox'
  if k.startswith(('PIR','DET','OKD','ZA')):cl='IfcSensor'
  cc=sym.get(k,[walec(x,y,z-8,z+8,8,'SZARY')])
  meta=dict(Zrodlo='rev2 + E4B/E5 + '+Y['rewizja'],Adres=addr,Obwod=c,Kabel=kab,Model='symbol koordynacyjny')
  if cl=='IfcOutlet':meta['Rozdzielnica']=c.split('-Q')[0]
  if cl=='IfcLightFixture':meta['Sterowanie']=addr
  e=f.element(cl,'USERDEFINED',k,opis,f.rep(przesun(cc,(0,0,3230))),pom=room(i),dane=meta)
  systems[g].append(e)
 if os.environ.get('BAG_PD10')=='1':systems['WM']+=rekuperacja_ifc.dodaj(f)
 for g,v in systems.items():
  s=f.run('system.add_system',f.f,ifc_class='IfcDistributionSystem');s.Name=Y['rewizja']+' / '+g;s.GlobalId=guid('sys',s.Name)
  f.run('system.assign_system',f.f,products=v,system=s)
 f.zapisz(O/('IFC/Bagnowka_'+Y['rewizja']+'.ifc'))
def check():
 import ifcopenshell.validate as va

 from collections import Counter
 f=I.open(str(O/('IFC/Bagnowka_'+Y['rewizja']+'.ifc')))
 tags=[e.Tag for e in f.by_type('IfcElement')]
 print(len(tags),Counter(tags).most_common(8),flush=True)
 a=va.json_logger();va.validate(f,a,express_rules=True)
 err=[str(b['message'])[:360] for b in a.statements]
 print(len(err),err[:3])
 result={}
 js('Kontrola/IFC',dict(EXPRESS=len(err),bledy=err[:10],elementy=len(tags),pomieszczenia=len(f.by_type('IfcSpace')),braki=sorted((set(M)|set(pts)|set(V))-set(tags)),powtorzone=[k for k,n in Counter(tags).items() if k and n>1]))
 import urllib.request as ur
 op=ur.OpenerDirector()
 for h in (ur.FileHandler(),ur.UnknownHandler()):op.add_handler(h)
 ur.install_opener(op)
 from ifctester import ids
 spec=ids.open(str(S.SZABL/'bagnowka.ids'));spec.validate(f)
 js('Kontrola/IFC',dict(EXPRESS=len(err),bledy=err[:10],IDS={s.name:bool(s.status) for s in spec.specifications},elementy=len(tags),pomieszczenia=len(f.by_type('IfcSpace')),braki=sorted((set(M)|set(pts)|set(V))-set(tags)),powtorzone=[k for k,n in Counter(tags).items() if k and n>1]))
if __name__=='__main__':
 if 'check' not in sys.argv:build()
 check()

