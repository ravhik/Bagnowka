from zalozenia import *
from openpyxl.styles import Font, PatternFill,Alignment
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule
import textwrap
verify(points,circ,cabs)
headers=['ID','Pom.','Rzut','X mm','Y mm','H mm / detal','Funkcja i miejsce','Szafa / źródło','Adres / sterowanie','Obwód / system','Tor','Podstawa','Uwagi']
def route(t):
 w1=[cabs[a] for a in wires(t[10])]
 return [' | '.join(str(v[n]) for v in w1) for n in [1,4,5]]
def sheetrows():
 allrows={}
 def put(n,h,rows):allrows[n]=[h]+list(rows)
 put('Indeks',['Arkusz','Co zawiera'],[])
 put('Punkty',headers+['Od','Przewód','Odcinek m'],[t+route(t) for t in points])
 put('Obwody',['Obwód','Szyna','Faza','Odbiór','Ochrona','RCD lub grupa','Przewód','kW','Źródło','Punkty D01'],[r+[' '.join(t[0] for t in points if r[0] in t[9])] for r in sorted(circ.values())])
 put('Tory',['Tor','Od','Do','Pom.','Przewód','m odcinka','Obwód / funkcja','Źródło długości i opisu','Zakres'],[r+['wnętrza' if r[3] in rooms else 'styk zewnętrzny rev2'] for r in sorted(cabs.values())])
 put('Obliczenia',['Obwód','Faza','kW','cos φ','Ib A','In A','Iz B2 A','Cu mm²','L AC m','ΔU %','Zs Ω','80% Zlim Ω','Ocena wstępna'],calcs())
 put('Obciążenia',['Przypadek • wybrane odbiory','Obwody','kW','L1 A','L2 A','L3 A','Zapas A','Ocena'],loadcase())
 put('24 V',['Tor','W','A','m','mm²','ΔU % PD07','ΔU % D01','Warunek'],[[r[0],r[1],r[2],r[3],r[6],r[5],round(200*.0225*r[3]*r[1]/(24**2*r[6]),2),r[7]] for r in sheet('Spadki 24 V')[1:]])
 put('Wnętrza',['ID wnętrz','Pom.','Rodzaj','X min','Y min','X max','Y max','Z góry / mm','Opis','Podstawa','ΔX mm','ΔY mm'],[r+[r[5]-r[3],r[6]-r[4]] for r in sorted(furn,key=order)])
 put('Światło',['ID','Pom.','Typ','lm lub lm/m','W','K','CRI','IP','Sterowanie','Podstawa położenia'],photo+[[r[0],r[1],r[6],*['DTR']*5,r[8],r[11]] for r in points if r[2]=='L' and r[0] not in {v[0] for v in photo}])
 put('Zbliżenia',['ID','Pom.','Sąsiad','Rzut mm','Próg projektowy mm','Ocena 2D'],distances())
 put('Korekty osi',['ID','Pom.','X było','Y było','X jest','Y jest','Powód'],shifts)
 put('Klawisze',['ID','Pom.','H mm','Funkcja','Szafa','Wejścia','Tor'],[[t[a] for a in [0,1,5,6,7,8,10]] for t in sorted(points,key=lambda x:int(x[0][2:]) if x[0].startswith('KL') else 1000) if t[0].startswith('KL')])
 put('Sceny',['Scena','Wywołanie','Parter','Poddasze','Warunek / powrót'],scenes)
 put('Poziomy',['Grupa / punkt','Pom.','Sterowanie']+list(i['sceny']),[[v['id'],v['pom'],v['ster']]+[int(100*q.get(v['id'],1)) if not q or v['id'] in q else 'bez zmiany' for q in i['sceny'].values()] for v in i['oprawy']+i['led'] if v['pom']!='1.13'])
 io=[]
 for r in tab(rv+'Przydzial_IO.csv')[1:]:
  if r[0] in ['R-AUT','RP1']:continue
  if r[1]=='RPral/PWM2':r[2]+='; CH6-7 SM7 (D01)';r[3]='CH 7 / IN 7';r[5]='CH 1 / IN 1'
  if r[1]=='RPral/IO1':r[2]+='; DO08 G4 (D01)';r[3]='DI 9 / DO 8';r[5]='DI 15 / DO 8'
  io.append(r)
 for v in i['moduly_io']:io.append(['R-AUT']+[v[k] for k in ['module','assign','used','cap','free']])
 put('IO parter',['Szafa','Moduł','Adresy','Zajęte','Pojemność','Wolne'],io)
 for s,n in [('Wejścia i wyjścia','IO RP1'),('Automatyzacje','Funkcje RP1'),('Rozdzielnice','Szafy')]:allrows[n]=sheet(s)
 put('CO',['Pętla IS','Pom.','Typ','TS wg IS','Przydział D01','Sprawdzenie'],[r[:4]+[pts[r[3]][8],{'TS11':'BLOKADA • tylko pomiar w rev2, dwie pętle IS','TS17':'nowy TS17 • uzgodnić','TS08':'zmiana listwy i trasy C074'}.get(r[3],'próba lokalna')] for r in tab('Projekt sanitarny/Obliczenia/Petle_ogrzewania.csv')[1:]])
 put('Wentylacja',['ID','Pom.','N / W','m³/h','X','Y','Źródło osi'],[[k,t['pom'],t['rodzaj'],t['q'],*t['xy'],'PD07' if t['pom'].startswith('2') else 'P4' if t['pom'] in day else 'E4B' if t['pom'] in ('1.04','1.07') else 'IS'] for k,t in vents.items()])
 put('Woda',['ID IS','Pom.','Przybór','X IS','Y IS','h IS cm','Koordynacja'],[[v['id'],v['room'],v['opis'],*v['xy'],v.get('h'),'Porównać aktualne osie mebli, nie tyczyć z IS' if v['room'] in day or v['room'].startswith('2') else 'potwierdzić lokalnie'] for v in san['fix']])
 put('Zmiany',['Nr','Miejsce','Było','Jest','Powód','Adresat','Status'],[[r.get(k,'') for k in ('id','gdzie','bylo','jest','dlaczego','adresat','status')] for r in added])
 put('Zgody P4',['ID','Zakres','Decydent','Stan F','Rekomendacja','Kiedy'],[[r[k] for k in ('id','sprawa','kto','baza','rekomendacja','termin')] for r in y('rejestr_zgod')['zgody']])
 put('Odbiory',['Próba','Działanie','Wynik oczekiwany','Wynik','Data','Wykonał','Protokół / uwagi'],[[*r,'nie wykonano','','',''] for r in tests])
 put('Próby punktów',['ID','Pom.','Tor','Obwód','Weryfikacja osi','Próba funkcji','Protokół / data'],[[r[0],r[1],r[10],r[9],'nie wykonano','nie wykonano',''] for r in points])
 put('Rewizje PD',['Wydanie','Punkty','Oprawy','Zmiany ID od poprzedniego wydania','Plik'],[])
 last=set()
 for n in ['01','02','03','04','05','06','07','07B','08','09']:
  path='Poddasze PD'+n[:2]+('/Wariant B' if n=='07B' else '')+'/Model_PD'+n[:2]+'.json'
  m=load(path)
  a=set(m['punkty']);allrows['Rewizje PD'].append(['PD'+n,len(a),len(m['oprawy']),('dodano '+', '.join(sorted(a-last))+' / pominięto '+', '.join(sorted(last-a))) if last else 'podstawa',path]);last=a
 from polaczenia import extra
 extra(put,io)
 for n,a in list(allrows.items())[1:]:allrows['Indeks'].append([n,str(len(a)-1)+' wierszy    /    '+'  •  '.join(map(str,a[0][:6]))])
 return allrows
def xlsx(D):
 wb=openpyxl.Workbook();wb.remove(wb.active)
 for n,data in D.items():
  ws=wb.create_sheet(n);ws.freeze_panes='B2';ws.sheet_view.showGridLines=False
  ws.sheet_properties.pageSetUpPr.fitToPage=True;ws.page_setup.orientation='landscape';ws.page_setup.paperSize=ws.PAPERSIZE_A3;ws.page_setup.fitToWidth=1;ws.page_setup.fitToHeight=0;ws.print_title_rows='1:1'
  ws.oddFooter.center.text='BAGNÓWKA   /   D01     •     DO UZGODNIEŃ     •     &P / &N'
  ws.sheet_properties.tabColor='19776D' if n not in ['Odbiory','Zmiany','Zgody P4'] else 'B2572C'
  widths=[max(12,min(62,max(len(str(a)) for a in vals)+4)) for vals in zip(*data)]
  if n=='Indeks':widths=[27,105]
  for j1,l in enumerate(widths,1):ws.column_dimensions[get_column_letter(j1)].width=l
  for a,row in enumerate(data,1):
   lines=1
   for z,v in enumerate(row,1):
    if isinstance(v,str):v=v.replace('_x000D_',' ')
    c=ws.cell(a,z,v)
    if isinstance(v,str) and v.startswith('='):c.data_type='s'
    lines=max(lines,len(textwrap.wrap(str(v),int(widths[z-1]*.83))))
    c.font=Font(name='Calibri',size=10,bold=a==1 or z==1,color='FFFFFF' if a==1 else '13746B' if z==1 else '203B48')
    c.fill=PatternFill('solid',fgColor='183246' if a==1 else 'ECF4F3' if a%2==0 else 'FAFBFA')
    c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='left')
    if n=='Indeks' and a>1 and z==1:c.hyperlink=f"#'{v}'!A1"
   ws.row_dimensions[a].height=max(27,min(407,lines*16+8))
  if n in ['Odbiory','Próby punktów']:
   dv=DataValidation(type='list',formula1='"nie wykonano,OK,błąd,nie dotyczy"');ws.add_data_validation(dv);dv.add(('D2:D' if n=='Odbiory' else 'E2:F')+str(len(data)))
  ws.auto_filter.ref=ws.dimensions
 wb.save(out/'03_Tabele_techniczne_D01.xlsx')
if __name__=='__main__':
 D=sheetrows();xlsx(D);savereg();write(qa/'dane_D01.json',D)
 print([(k,len(v)-1) for k,v in D.items()])

