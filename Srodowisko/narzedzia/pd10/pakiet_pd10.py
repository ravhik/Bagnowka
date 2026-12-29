"""Publikacja kompletu pokoi po druku CADCraft i weryfikacji modelu."""
from sprawdz_pd10 import *
from wyciagi import odswiez,tabela
import shutil,pymupdf as pdf
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font, PatternFill,Alignment
from openpyxl.utils import get_column_letter
from textwrap import wrap

def csv_rev(n):
    return list(csv.reader(open(REV/(n+'.csv'),encoding='utf-8-sig'),delimiter=';'))

def arkusz(t,kol,data,szer):
    ws=wb.create_sheet(t)
    ws.append(kol.split('|'))
    for row in data:ws.append(row)
    for j,w in enumerate(szer,1):ws.column_dimensions[get_column_letter(j)].width=w
    for j,row in enumerate(ws,1):
        h=1
        for c,w in zip(row,szer):
            h=max(h,len(wrap(str(c.value),max(w-4,5))))
            c.font=Font(name='Calibri',size=11,color='FFFFFF' if j==1 else '273831',bold=j==1)
            c.fill=PatternFill('solid',fgColor='2B5046' if j==1 else 'F2EFE8' if j%2==0 else 'FFFFFF')
            c.alignment=Alignment(wrap_text=True,vertical='center')
        ws.row_dimensions[j].height=max(32,h*17+10)
    ws.auto_filter.ref=ws.dimensions
    ws.freeze_panes='C2'
    ws.sheet_view.showGridLines=False
    ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.page_setup.orientation='landscape'
    ws.page_setup.paperSize=ws.PAPERSIZE_A3
    ws.page_setup.fitToWidth=1
    ws.page_setup.fitToHeight=0
    ws.print_title_rows='1:1'

def m_rp1(a):
    """Szacunek długości kabla do szafy RP1 (P-251): trasa prostopadła, zejścia pionowe, 10% i 1 m w szafie. Kable niewchodzące do RP1: „—”."""
    if 'RP1' not in a['obwod']+a['ster'] and not a['ster'].startswith(('IO','PWM')):
        return '—'
    x,y,z=a['xyz']
    return round(((abs(x-6625)+abs(y+11030)+abs(z)+950)*1.1+1000)/1000)

def kanaly():
    for k,a in rekord.items():
        i=pts[k][0]
        if k.startswith('KL') or k.startswith(('PNO','PIR','CZ','MW','W16','ZA')):
            yield [room(i),k,a['ster'],a['funkcja'],pokoje[i]['projekt']['sterowanie']]

def zajete():
    import sys
    sys.path.insert(0,str(ROOT/'Srodowisko/narzedzia/pt2'))
    import adresy
    return {c for a in rekord.values() for c in adresy.kanaly(a['ster'],'RP1') if c[0]=='RP1'}

def bilans():
    for a in csv_rev('Obwody')[1:]:
        if not a[0].startswith('RP1-Q'):continue
        prow=float(a[7].replace(',','.'))
        moc={'RP1-Q03':.4,'RP1-Q21':6}.get(a[0],prow)
        I=moc*1000/(math.sqrt(3)*400 if a[2]=='L1-L3' else 230)
        odb=a[3] if a[0]!='RP1-Q21' else 'Sauna • propozycja SW60E. Aparaty w kolumnach rev2 do ponownego doboru.'
        if a[0]=='RP1-Q10':
            # P-244: centrala z nagrzewnicą wstępną 2620 W, 12,7 A wg instrukcji Zehnder
            a=[*a[:4],'RCBO B16 typ A (rev2: B10)',*a[5:]];moc=2.62;I=12.7
        yield [*a[:3],odb,*a[4:7],prow,moc,round(I,2)]

def publikuj():
    odswiez()
    wyniki=kontrola()
    ruch=list(proby())
    assert all(a[-1]=='OK' for a in wyniki+ruch)
    ifc=json.loads((OUT/'Kontrola/IFC.json').read_text('utf8'))
    assert not ifc['EXPRESS'] and all(ifc['IDS'].values()) and not ifc['braki'] and not ifc['powtorzone']
    arkusz('Założenia','PD10  •  26.12.2026|Koordynacja, bez zgody na realizację',[
        ['Ważne','Podłogówka wyłącznie na arkuszach CO-2.xx. Woda i wentylacja: Obliczenia_PD11.xlsx oraz Instalacje_PD11.pdf.'],
        *SYSTEM['zrodla'].items(),
        ['Układ','X w prawo, Y do góry od 1/A. H od wykończonej posadzki piętra +3,23. Współrzędne w mm. Przy meblach podano narożnik min X i min Y.'],
        ['RP1','Moce bazowe według rev2. Zmiany P-124 i P-144. Prąd orientacyjny dla cos φ = 1. Bez współczynnika jednoczesności. Dobór po DTR, pomiarach i weryfikacji ochrony.'],
        ['Punkty','PD/ przed identyfikatorem poddasza. Nie sumować powtórzonych kabli grup i szyn. Pomiar trasy po wytyczeniu przepustów. Strefy i porty bez numeru pozostają do przypisania.'],
        ['Fazy RP1','Suma arytmetyczna przy równym podziale Q21. '+', '.join(f'{f} = {sum(r[-2]*(1/3 if r[2]=="L1-L3" else 1) for r in bilans() if r[2] in (f,"L1-L3")):.2f} kW' for f in ('L1','L2','L3'))+'. Przed zamknięciem WE sprawdzić jednoczesność i całą RG.'],
        ['Światło','Model cos^n 100° i szyny 60°, MF 0,80, bez odbić, przeszkód i światła dziennego. Siatka 11 × 11 w lokalnym polu. Przy nauce lampa 1100 lm / 100° na wysokości 500 lub 750 mm nad środkiem zadania. U3 bez wkładu lustra. Wymaga LDT/IES i pomiaru.'],
        ['Wstrzymano','Prefabrykację RP1 do oceny WE, wentylację i zasilanie sauny, osprzęt stref mokrych i zamówienie T04. Przed realizacją przeczytać Koordynacja_PD10.md.'],
        ['Ruch','Największa średnica w teście 400–1300 mm co 10 mm obejmuje ograniczenie od punktów startu i końca. Model dysku, wejście po przekroczeniu progu. Nie jest to zmierzona szerokość drzwi ani test wysokości.'],
        ['Geometria','Odległości mm, przy obrysach ujemne pole przenikania w mm². Dla lica podano niewykorzystaną tolerancję, dla testu zawierania 1 = spełniony.'],
        ['IFC','Koordynacyjny P4 F z poddaszem PD10. Tylko branżowe punkty i gabaryty, bez pełnego trasowania w 3D. Parter odniesienia nie zastępuje PT02.'],
    ],[24,113])
    arkusz('Punkty','Pokój|ID PD|X|Y|H|Obwód|Sterowanie|Kabel|Typ|m rev2|m do RP1|Funkcja|Uzasadnienie zmiany',[
         [room(pts[k][0]),k,*a['xyz'],a['obwod'],a['ster'],*a['kabel'],m_rp1(a),a['funkcja'],a.get('cel','Zachowana oś PD09')] for k,a in rekord.items()],
         [13,20,12,12,12,23,42,19,25,12,12,55,43])
    arkusz('Rejestr do rev3','Pokój|ID|PD09 X|Y|Z|PD10 X|Y|Z|Powód • wniosek do WE i automatyki',[
         [room(pts[k][0]),k,*a['bylo_PD09'],*a['xyz'],a['cel']] for k,a in rekord.items() if 'cel' in a and 'bylo_PD09' in a],[13,19,12,12,12,12,12,12,75])
    arkusz('Obwody RP1','Obwód|Szyna|Faza|Odbiór|Aparat rev2|RCD rev2|Kabel rev2|kW rev2|kW PD10|A orient.',list(bilans()),[18,12,13,48,20,27,24,14,14,15])
    arkusz('Sterowanie','Pokój|Wejście|Kanały|Funkcja|Logika lokalna',kanaly(),[12,16,42,56,70])
    arkusz('Rezerwa','Moduł|Rodzaj|Zajęte|Razem|Wolne|Wolne %|Wniosek PD10',
            [[k,t,n,m,m-n,round(100*(m-n)/m,1),uw] for k,t,n,m,uw in [
            *[(m,r,sum(c[1:3]==(m,r) for c in zajete()),32,'boneIO ESP 32×10 A') for m in ('IO1','IO2') for r in ('DI','DO')],
            *[('PWM1',r,sum(c[1:3]==('PWM1',r) for c in zajete()),8,'bez PWM2 (P-284)') for r in ('IN','CH')],
            ('DM1–4','DIM',5,8,'Cztery moduły dwukanałowe, DM3.2 i DM4 wolne (P-212). Miejsce i ciepło w szafie sprawdza elektryk.')]],
            [19,16,16,16,16,17,68])
    arkusz('Oprawy','Pokój|ID|lm|W|K|Ra|IP|Sterowanie|Obwód',[[room(pts[k][0]),k,*a,*pts[k][5:7]] for k,a in L.items()],[12,21,12,12,15,12,12,36,19])
    arkusz('Światło','Pokój|Strefa|H mm|Em lx|Emin lx|U0|Em lx / 500 mm|Emin lx / 500 mm|U0 / 500 mm|Em lx / 750 mm|Emin lx / 750 mm|U0 / 750 mm',list(swiatlo()),[13,22,12,12,12,11,16,16,15,16,16,15])
    arkusz('Wyposażenie','Pokój|ID|Typ|X|Y|Szer. X|Gł. Y|H|Orientacja|Nazwa|Szacunek PD09 zł|Odniesienie',[
        [room(a[0]),k,*a[1:],Y['zrodla'].get(a[1],'PD09 / założenie')] for k,a in M.items()],[12,13,19,12,12,14,14,12,16,63,22,55])
    arkusz('Ruch','Pokój|Sytuacja|Start|Koniec|Dysk mm|Próba 600',ruch,[11,62,23,23,16,18])
    arkusz('Ergonomia','Pokój|Próba|Wynik|Uwagi',[[room(i),*a] for i,r in miary.items() for a in r],[15,45,20,85])
    arkusz('Powietrze','ID|Rodzaj|m³/h|Ø90|X PW|Y PW|X PD10|Y PD10|H|Oś trasy m',[
        [k,a['rodzaj'],a['q'],a['rury'],*next(v['xy'] for v in ins['vent'] if v['pom']==a['pom']),*a['xy'],315 if k.endswith('S') else BOCZNE[k][2] if k in BOCZNE else round(H(*a['xy'],int(k[5]))),round(LineString(next(l for n,_,l in trasy() if n==k)).length/1000,2)] for k,a in V.items()],[21,18,14,12,14,14,14,14,14,20])
    arkusz('Podejścia KS1','ID|X PW|Y PW|X PD10|Y PD10|DN PW|mm trasy|mm przy 2%|Oś w rzucie PD10',[
        [k,*a['xy'],*q[0],a['dn'],round(LineString(q).length),round(LineString(q).length*.02,1),str(q)] for k,q in SYSTEM['odpływy'].items() for a in ins['fix'] if a['id']==k],[16,14,14,14,14,14,18,20,72])
    arkusz('Geometria','Kontrola|ID|Wynik|Minimum|Ocena',wyniki,[40,35,20,21,17])
    wb.save(POD/'Zestawienia_PD10.xlsx')
    assert load_workbook(POD/'Zestawienia_PD10.xlsx')['Punkty'].max_row==len(pts)+1
    zb=pdf.open()
    for i,r in sorted(DIR.items()):
        for typ in ('F','IE','IS'):
            folder=r/('01_funkcja' if typ=='F' else '03_instalacje')
            n=typ+'-'+room(i)
            for ext in ('dwg','pdf'):
                f=OUT/ext.upper()/'druk'/(n+('_p11' if typ=='IS' else '')+'.'+ext)
                assert f.stat().st_size>5000 and f.stat().st_mtime>=(OUT/'_robocze/dxf'/(n+'.dxf')).stat().st_mtime
                shutil.copy2(f,folder/(n+'.'+ext))
            with pdf.open(folder/(n+'.pdf')) as doc:
                assert len(doc)==1 and abs(doc[0].rect.width*25.4/72-841)<1
                zb.insert_pdf(doc)
    zb.set_toc([[1,typ+'-'+room(i)+'   '+p['nazwa'],(i-1)*3+j] for i,p in pokoje.items() for j,typ in enumerate(['F','IE','IS'],1)])
    zb.save(POD/'Arkusze_PD10.pdf',deflate=True,garbage=3)
    print('Opublikowano',len(zb),'arkuszy,',len(wb.sheetnames),'tabel,',len(wyniki),'kontroli i',len(ruch),'prób przejścia.')
    print(list(swiatlo()))
    print('Obciążenie RP1 kW',sum(a[-2] for a in bilans()))

if __name__=='__main__':
    wb=Workbook()
    wb.remove(wb.active)
    publikuj()
