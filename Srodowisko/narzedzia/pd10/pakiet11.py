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
    ark('PD11','Bagnówka  /  29.12.2026|Sanitarne poddasza bez ogrzewania podłogowego • projekt do uzgodnień',[
        ['Zakres','IS-2.xx woda, odpływy i powietrze w pokojach, IS-08 szafa RP1 i CO03, IS-09 sauna, IS-10 WOD-KAN, IS-11 wentylacja, IS-12 strych techniczny, IS-13 kanały nad sufitem, IS-14 serwis centrali, IS-15 trasy kabli.'],
        ['Ogrzewanie','Pętle, dojścia, moc i nastawy są wyłącznie na arkuszach CO-2.01…CO-2.07 rew. 2.'],
        ['Źródła','K-2 i K-18, budynek.yaml, dane pokoi PD10, WK-02, W-02.'],
        ['Osie','X/Y zgodne z 1/A w mm.'],
        ['Ograniczenia','Bez sprawdzenia DTR, przejść, próby wodnej, pełnego sprężu i projektu ochrony elektrycznej nie zwalniać do realizacji.']
        ],[31,115])
    ark('KS1','ID|DN PW|Start X|Start Y|L rzutu mm|Spadek %|Różnica mm|Oś przyboru H mm|Oś koniec H|Z koniec|Spód ponad stropem mm',
        [[k,DN(k),*v[0],LineString(v).length,2,LineString(v).length*.02,C['os_odplywu'][k],
          C['os_odplywu'][k]-LineString(v).length*.02,3230+C['os_odplywu'][k]-LineString(v).length*.02,
          230+C['os_odplywu'][k]-LineString(v).length*.02-DN(k)/2]for k,v in SYSTEM['odpływy'].items()],
        [12,12,15,15,16,14,15,16,15,15,23])
    ark('Osie instalacji','Gałąź|Warstwa|L rzutu m|Współrzędne X,Y w mm • przebiegi wiązek bez pionów i kształtek',
        [[n,w,g.length/1000,' → '.join(f'{round(x)},{round(y)}'for x,y in g.simplify(12).coords)] for n,w,g in sieci()],[23,28,16,92])
    wm=[]
    for k,w,g in sieci():
        if w!='S-WENT-KANAL' or k[:2]not in ('N-','W-'):continue
        q={'N-2.03S':25,'W-2.03':75}.get(k,V.get(k,{}).get('q'))
        n=1 if k=='W-2.03' else math.ceil(q/30)      # W-2.03: jeden kanał ETA-P Ø125
        wm.append([k,*g.coords[-1],V.get(k,{}).get('q',0),q,n,q/n,g.length/1000,g.length*n/1000])
    ark('Powietrze','ID|X|Y|PW m³/h|PD11 m³/h|Tory|m³/h na tor|Oś m|Tory m w rzucie',wm,[20,14,14,14,15,13,16,14,18])
    dest=POD/'Obliczenia_PD11.xlsx'
    x.wb.save(dest)
    print(len(x.wb.sheetnames),'tabel')
    laczny=pdf.open()
    toc=[]
    for n in [*[room(i) for i in range(1,8)],'08','09','10','11','12','13','14','15']:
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
            opis=pokoje[int(n[-1])]['nazwa'] if n.startswith('2.') else {'08':'RP1 i CO03','09':'Sauna','10':'Woda i kanalizacja','11':'Wentylacja i skropliny','12':'Strych techniczny','13':'Kanały nad sufitem','14':'Zabudowa kanałów i serwis centrali','15':'Trasy kabli'}[n]
            toc.append([1,nr+'    /    '+opis,len(laczny)])
    laczny.set_toc(toc)
    laczny.save(POD/'Instalacje_PD11.pdf',garbage=4,deflate=True)
    print(len(toc),'arkuszy IS')
if __name__=='__main__':publ()
