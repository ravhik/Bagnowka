from pathlib import Path as P
import json,csv,yaml,os,re,sys,math,hashlib,openpyxl
out=P(__file__).resolve().parents[1]
src=out/'07_Zrodla'
qa=out/'06_Kontrola'
os.chdir(out.parent)
used=set()
def read(p):
 used.add(P(p))
 return P(p).read_text(encoding="utf-8-sig")
def load(p):return json.loads(read(p))
def y(k):return yaml.safe_load(read("Srodowisko/dane/"+k+".yaml"))
def write(p,x):P(p).write_text(json.dumps(x,ensure_ascii=False,indent=1,default=str),encoding="utf8")
from collections import Counter
def tab(p):return list(csv.reader(read(p).splitlines(),delimiter=';'))
rv='Projekt wykonawczy rev2/Zestawienia/'
e='Projekt wnetrz/CSV/'
p=tab(rv+'Punkty.csv')[1:]
j=load('Poddasze PD09/Model_PD09.json')
i=y('instalacje')
b=y('budynek')

rooms=b['pomieszczenia']
pd=j['dane']
san=load("Projekt sanitarny/_generator/inst.json")
pr=y('projekt')
changes=pr['rejestr_zmian']
spec=read("Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md")
xls=next(P('Poddasze PD07').glob('06*xlsx'))
used.add(xls)
w=openpyxl.load_workbook(xls,read_only=True,data_only=True)
def sheet(n):return [list(r) for r in w[n].values]
def num(v):
 try:return float(str(v).replace(',','.'))
 except:return 0
def coord(v):return round(num(v))
def idx(rows):return {r[0]:list(r) for r in rows[1:]}
def save(p,t): P(p).write_text(t,encoding="utf8")
def geom():
 from bagnowka.model import Model
 m=Model(wariant="F")
 print("P4",m.wariant,flush=True)
 g=[]
 for v in m.elementy:
  if v.pom in rooms and (v.grupa in ['zabudowa','kominek','schody'] or v.id in [r['id'] for r in m.wy if not r['typ'].startswith(('DEK','ARM-BAT'))]):
   g.append([v.id,v.pom,v.grupa,*[round(x) for x in __import__("numpy").array(v.bbox()).flatten()],v.nazwa])
 write(qa/'model_F.json',g)
if __name__=='__main__':geom()


