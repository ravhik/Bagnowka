"""Publikacja po CADCraft. Nie zmienia stanowiska inwestora ani rysunków IE/F."""
from is_pd11 import *
import pakiet_pd10 as x
from openpyxl import Workbook,load_workbook
import pymupdf as pdf
import shutil,itertools
from shapely.geometry import LineString
x.wb=Workbook()
x.wb.remove(x.wb.active)
def ark(n,k,wiersze,w):
    x.arkusz(n,k,[[round(a,3)if isinstance(a,float) else a for a in row] for row in wiersze],w)
def publ():
    dane=list(co.bilans(h))
    refs=json.loads((co.IS/'podlogowka.json').read_text('utf8'))['loops']
    parter=sum(q['flow'] for q in refs if q['man']!='CO03')
    G=sum(a['G'] for a in h.values())
    trasy=[LineString(v).length/1000 for v in C['magistrale_co'].values()]
    dp=co.pw.dp_pipe(G,sum(trasy),.020)/1000
    cel=max(a['op']+a['zawor'] for a in h.values())
    ark('PD11','Bagnówka  /  19.12.2026|Sanitarne poddasza • projekt do uzgodnień przed wykonaniem',[
        ['Zakres','Pierwszeństwo nad sanitarnymi tabelami PD10. IS-00 dojścia, IS-2.xx pola i punkty, IS-08 nadciąg i RP1, IS-09 sauna, IS-10 WOD-KAN, IS-11 wentylacja.'],
        ['Źródła','K-2 i K-18, budynek.yaml, dane pokoi PD10, WK-02, W-02, CO-02 i ozc.json. Metody K_H, dth i dp_pipe z podlogowka.py opracowania sanitarnego.'],
        ['Osie','X/Y zgodne z 1/A w mm. Węzły dojść i ślimaków są wirtualnymi narożnikami przed zaokrągleniem R82. Przy połączeniu pól b kolejność odwrócona. DWG zawiera osie po zaokrągleniu.'],
        ['Pętle','Długości na podstawie osi w rzucie, łącznie z 1,60 m na pion i wejścia do szafki. Bez zapasu zamówieniowego. Przy podejściach założono osobną warstwę EPS. Nie wykonywać połączeń w posadzce.'],
        ['Moc','A czynna = suma powierzchni buforów ±T/2 wokół ślimaków. Bez tranzytów i mostków. R podano dla wykończenia z podkładem. Wymaga sprawdzenia kart materiałowych.'],
        ['Hydraulika','Obliczenie dla otwartych obiegów. 36°C na zasilaniu. Przepływ w l/h = Q × 1,08 / (1,163 × ΔT). Δp rury z Darcy’ego i Weisbacha, dodatkowo 20% miejscowo i 3 kPa rezerwy nastawy. Kv dla wody.'],
        ['Chłodzenie','Wstępnie 18/21°C dla 26°C powietrza, jak w PW. Bez 2.03 i 2.07. Wyłącznie po sprawdzeniu punktu rosy, wilgotności i izolacji. Moc jawna nie jest bilansem zysków.'],
        ['Ograniczenia','OZC z PW wymaga aktualizacji po zmianach architektonicznych. Zapas uwzględnia warunkowe 600 W W14. Nie uwzględniono mocy sauny. Bez sprawdzenia DTR, przejść, próby wodnej, pełnego sprężu i projektu ochrony elektrycznej nie zwalniać do realizacji.']
        ],[31,115])
    ark('Bilans','Pokój|OZC W|A m²|Moc otwarta W|Brak W|l/h|Chłód W|L m|Czas otwarcia % model|W14 W|Rezerwa W',
        [[room(i),phi,A,q,br,G0,c,L,t,600 if i==3 else 0,q-phi+(600 if i==3 else 0)]for i,phi,A,q,br,G0,c,L,t in dane]+
        [['RAZEM',*[sum(row[j] for row in dane)for j in range(1,8)],None,600,sum(row[3]-row[1] for row in dane)+600]],[14,14,12,16,14,14,15,14,21,13,16])
    ark('Obiegi','CO03|Pokój|T mm|A m²|R m²K/W|K W/m²K|Z m|Pole m|P m|Przyłącza m|Łącznie m|Moc W|Chłód W|T podłogi °C|L PW m|Zmiana m',
        [[k,room(a['i']),*[a[j] for j in ('T','A','R','K','Lz','Ls','Lp')],co.H['pion_i_podlaczenie_m'],a['L'],a['cap'],a['Qc'],a['ts'],co.ref[k]['L'],a['L']-co.ref[k]['L']] for k,a in h.items()]+
        [['06','2.03','POLE ŚCIENNE WSTRZYMANE',*([None]*11),co.ref['06']['L'],None]],[12,12,17,11,13,13,11,11,11,13,13,13,12,13,12,13])
    ark('Nastawy','CO03|Strefa PW|Z °C|P °C|ΔT K|l/h|l/min|m/s|Rura kPa|Z dodatkiem kPa|Na zawór kPa|Kv m³/h|Wymagany przepływ chł. l/h',
        [[k,co.ref[k]['zone'],36,36-a['dt'],*[a[j] for j in ('dt','G','lpm','v','dp','op','zawor','kv')],a['Qc']/1.163/3]for k,a in h.items()],
        [11,14,11,11,11,13,12,12,13,17,15,13,20])
    ark('Zasilanie CO','Pozycja|Wartość|Jednostka|Uwagi',[
        ['CO03',G,'l/h','Wszystkie czynne obiegi otwarte'],
        ['CO01 i CO02',parter,'l/h','Porównanie z wersją PW IS. Uwzględnić wszystkie późniejsze zmiany parteru przed zamówieniem P1.'],
        ['Razem',(G+parter)/1000,'m³/h','Nominalnie 1,3 m³/h i 3,5 m w PW IS. Konieczna rzeczywista charakterystyka pompy i pełnej instalacji.'],
        ['Rozdzielacz',cel,'kPa','Równoważenie wstępne, bez oporów korpusu i zaworów odcinających.'],
        ['S1-G do CO03 i z powrotem',sum(trasy),'m','26×3, długości osiowe bez pionu i dolnej trasy od pompy.'],
        ['Spadek na odcinku prostym',dp,'kPa','Średnica wewnętrzna 20 mm. Doliczyć pozostałe odcinki i opory miejscowe.'],
        ['Suma częściowa',cel+dp,'kPa','Do modelu sieci po stronie WS, nie jest wysokością podnoszenia dobranej pompy.']
        ],[38,18,18,77])
    pola=[]
    for n,v in C['pola'].items():
        for j,(xx,ss) in enumerate(co.spirala(*v),1):pola.append([n,j,xx,-ss,v[5],82,'odwrócić' if n.endswith('b') else 'wprost'])
    ark('Pola XY','Pole|Węzeł|X|Y|Rozstaw T|R plan|Kolejność',pola,[15,16,17,17,20,17,29])
    osie=[]
    for k,v in C['dojscia'].items():
        for g,lit,l in zip(v,'ZP',[tr[k][0],tr[k][2]]):
            for j,(xx,ss) in enumerate([*g,l.coords[-1]],1):osie.append([k,lit,j,xx,-ss])
    for n,v in C['magistrale_co'].items():
        for j,(xx,ss) in enumerate(v,1):osie.append(['S1-G',n,j,xx,-ss])
    ark('Dojścia XY','Pętla|Od CO03 do pola lub S1-G do CO03|Nr|X mm|Y mm',osie,[17,39,14,19,19])
    ark('KS1','ID|DN PW|Start X|Start Y|L rzutu mm|Spadek %|Różnica mm|Oś przyboru H mm|Oś koniec H|Z koniec|Spód ponad stropem mm',
        [[k,next(a['dn'] for a in ins['fix'] if a['id']==k),*v[0],LineString(v).length,2,LineString(v).length*.02,C['os_odplywu'][k],
          C['os_odplywu'][k]-LineString(v).length*.02,3230+C['os_odplywu'][k]-LineString(v).length*.02,
          230+C['os_odplywu'][k]-LineString(v).length*.02-next(a['dn']for a in ins['fix']if a['id']==k)/2]for k,v in SYSTEM['odpływy'].items()],
        [12,12,15,15,16,14,15,16,15,15,23])
    ark('Osie instalacji','Gałąź|Warstwa|L rzutu m|Współrzędne X,Y w mm • przebiegi wiązek bez pionów i kształtek',
        [[n,w,g.length/1000,' → '.join(f'{round(x)},{round(y)}'for x,y in g.simplify(12).coords)] for n,w,g in sieci()],[23,28,16,92])
    wm=[]
    for k,w,g in sieci():
        if w!='S-WENT-KANAL' or k[:2]not in ('N-','W-'):continue
        q={'N-2.03S':25,'W-2.03':75}.get(k,V.get(k,{}).get('q'))
        n=math.ceil(q/30)
        wm.append([k,*g.coords[-1],V.get(k,{}).get('q',0),q,n,q/n,g.length/1000,g.length*n/1000])
    ark('Powietrze','ID|X|Y|PW m³/h|PD11 m³/h|Tory|m³/h na tor|Oś m|Tory m w rzucie',wm,[20,14,14,14,15,13,16,14,18])
    ark('Kontrola','Warunek|Element|Wynik|Minimum|Ocena',qa,[46,26,20,18,18])
    dest=POD/'Obliczenia_PD11.xlsx'
    x.wb.save(dest)
    assert load_workbook(dest)['Nastawy'].max_row==14
    print(len(qa),'kontroli i',len(x.wb.sheetnames),'tabel')
    laczny=pdf.open()
    toc=[]
    for n in ['00',*[room(i) for i in range(1,8)],'08','09','10','11']:
        nr='IS-'+n
        folder=(DIR[int(n[-1])]/'03_instalacje' if n.startswith('2.') else POD/'Detale_PD11')
        folder.mkdir(exist_ok=True)
        for ext in ['pdf','dwg']:
            src=OUT/ext.upper()/'druk'/(nr+'_p11.'+ext)
            assert src.stat().st_mtime>=(OUT/'_robocze/dxf'/(nr+'.dxf')).stat().st_mtime
            if ext=='dwg':assert src.read_bytes()[:6]==b'AC1032'
            shutil.copy2(src,folder/(nr+'.'+ext))
        with pdf.open(folder/(nr+'.pdf')) as doc:
            pg=doc[0]
            assert len(doc)==1 and abs(pg.rect.width*25.4/72-841)<.5 and 'PD11' in pg.get_text()
            txt=[(s['text'],pdf.Rect(s['bbox'])) for b in pg.get_text('dict')['blocks'] if b['type']==0 for l in b['lines'] for s in l['spans'] if s['text'].strip()]
            for (i,u),(j,v) in itertools.combinations(txt,2):
                if u.intersects(v):
                    assert (u&v).get_area()<=min(u.get_area(),v.get_area())*.32,(nr,i,j)
            laczny.insert_pdf(doc)
            opis=pokoje[int(n[-1])]['nazwa'] if n.startswith('2.') else {'00':'Trasy i zasilanie CO03','08':'RP1, CO03 i nadciąg','09':'Sauna','10':'Woda i kanalizacja','11':'Wentylacja i skropliny'}[n]
            toc.append([1,nr+'    /    '+opis,len(laczny)])
    laczny.set_toc(toc)
    laczny.save(POD/'Instalacje_PD11.pdf',garbage=4,deflate=True)
    print(len(toc),'arkuszy IS')
if __name__=='__main__':publ()
