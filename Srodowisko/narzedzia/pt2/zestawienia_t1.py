"""Zestawienia do projektu 1.14. Obliczenia w bilans_t1 i technika_t1. Bez makr ani połączeń zewnętrznych."""
from math import ceil, dist
from pathlib import Path
from textwrap import wrap
import re
import csv
import yaml
import openpyxl as xl
from openpyxl.worksheet.hyperlink import Hyperlink
from openpyxl.styles import Alignment, Font, PatternFill, Border, Side
from openpyxl.utils import get_column_letter as col
from openpyxl.worksheet.properties import PageSetupProperties
from technika_t1 import (B, TMP, TECH, C, R, CONFIG, P, SONDY, CABLES, SOURCE, WM, CO, WK, solids,
                         spatial, zones, sat_inputs, magistrale, LineString, rack_gaps)
from elektryka_t1 import channels, contacts, panels, led_budget
from bilans_t1 import (H, PD, LOOPS_PD, WATER, OZC, DIN, PORTS, LOADS, source, hours, secondary,
                       reserve_tanks, elec, transfer, verify, sat_budget, SAT_URLS)

PATH=TMP/'Zestawienia_T1.xlsx'
BOOK=xl.Workbook()
BOOK.remove(BOOK.active)
BOOK.properties.creator='Bagnówka • koordynacja instalacji'
BOOK.properties.title='1.14   /   Maszynownia   •   T1'
DARK='173442'
MINT='E6F3EF'
TEAL='106B63'
PAPER='F2F6F7'
ORANGE='9E4F28'
SAND='FFE9D7'
grey='526974'
white='FFFFFF'
source_links=[]
data=BOOK.create_sheet('00 Spis')
KABLE={r['Kabel']:r for r in CABLES}
KABLE.update({k:{'Kabel':k,'Typ':'U/UTP Cat.6 PE żel','Od':'RACK','Do':n,'Pom.':p,'L [m]':str(m)} for n,(k,p,m) in C['kamery']['kable'].items()})      # P-310
OBWODY=list(csv.DictReader((SOURCE/'Zestawienia/Obwody.csv').read_text('utf-8-sig').splitlines(),delimiter=';'))
PROD=yaml.safe_load((B/'katalog_produktow.yaml').read_text('utf8'))['produkty']
ROLE={k:P[k] for k in P if P[k][0]=='1.14'}
MACHINE={'RG':'szafa RG-E / RG-A / R-AUT 576 M (280×1100×1950)','SATEL':'jedna obudowa stalowa SATEL + KD (400×850×160)','RACK':'szafa IT 22U 600×600×1120 (cokół 60)',
         'PC':'S1156-13, front zachodni pod pionem S1','ZAS':'CWU 400 l, narożnik NE (3230 / −7420)','BUF':'bufor powrotny ścienny UKV 60 l (bez ramy K-19)',
         'ZM':'zmiękczacz Softcab 35 na ścianie płn. (42/43 cm luzu)','SOL':'kolektor trzech sond w narożniku SE (1095 mm od RACK)','WODA':'stacja wodna 76 cm na ścianie płd. (WM + WM-OG + filtry 2×10")'}
MACHINE.update({k:v[-1] for k,v in C['pomocnicze'].items()})


def cell(s,r,c,t,bg=white,fg=DARK,size=10,bold=False,center=False):
    a=s.cell(r,c)
    a.value=t
    a.font=Font(name='Calibri',size=size,bold=bold,color=fg)
    a.alignment=Alignment(horizontal='center' if center else 'left' if isinstance(t,str) else 'right',
                          vertical='center',wrap_text=True,indent=0 if center else 1)
    a.fill=PatternFill('solid',fgColor=bg)
    a.border=Border(bottom=Side(style='hair',color='C4D3D7'))
    if isinstance(t,float):a.number_format='#,##0.000;[Red](#,##0.000);0'
    return a


def sheet(name,title,info,headers,widths,rows,*,color=TEAL):
    s=BOOK.create_sheet(name) if name!='00 Spis' else data
    s.sheet_properties.pageSetUpPr=PageSetupProperties(fitToPage=True)
    s.sheet_properties.tabColor=color
    s.sheet_view.showGridLines=False
    s.sheet_view.zoomScale=85
    s.page_setup.orientation='landscape'
    s.page_setup.paperSize=s.PAPERSIZE_A3
    s.page_setup.fitToWidth=1
    s.page_setup.fitToHeight=0
    s.print_title_rows='1:4'
    s.oddFooter.left.text='BAGNÓWKA   /   1.14   •   T1   /   DO UZGODNIENIA'
    s.oddFooter.right.text='&A    /    &P'
    s.freeze_panes='B5'
    h=headers.split('|')
    assert len(h)==len(widths),(name,h)
    n=len(h)
    for i,w in enumerate(widths,1):s.column_dimensions[col(i)].width=w
    for j,t,fg,bg,b in [(1,'BAGNÓWKA     /     1.14     •     T1     /     '+title,white,DARK,True),
                         (2,info,DARK,MINT,False),(3,'↖    SPIS ARKUSZY         /         DO UZGODNIENIA    •    26.12.2026    /    WYMIARY W MM, JEŚLI NIE PODANO INACZEJ',color,white,True)]:
        s.merge_cells(start_row=j,start_column=1,end_row=j,end_column=n)
        b0=cell(s,j,1,t,bg,fg,14 if j==1 else 10,b)
        if j==3:b0.hyperlink=Hyperlink(ref=b0.coordinate,location="'00 Spis'!A1")
        s.row_dimensions[j].height=34 if j==1 else (48 if j==2 else 24)
    for i,v in enumerate(h,1):cell(s,4,i,v,color,white,10,True,True)
    s.row_dimensions[4].height=36
    for i,row in enumerate(rows,5):
        assert len(row)==n,(name,row)
        height=1
        for j,(w,t) in enumerate(zip(widths,row),1):
            if isinstance(t,str) and t.startswith('='):raise ValueError((name,t))
            bg=MINT if j==1 else PAPER if i%2 else white
            if (isinstance(t,float) and t<0 and name in ('04 Doba','06 Solanka','09 Naczynia')) or t in ('WSTRZYMAĆ','DO PRÓBY','BRAK'):
                bg=SAND
            a=cell(s,i,j,t,bg,color if j==1 else DARK,10,j==1)
            if isinstance(t,str):
                if t.startswith('https://'):
                    a.hyperlink=t
                    a.value='Karta / instrukcja ↗'
                    a.font=Font(name='Calibri',size=10,underline='single',color=TEAL)
                else:
                    height=max(height,sum(max(1,len(wrap(line,max(5,int((w-3)*.84))))) for line in t.split('\n')))
        s.row_dimensions[i].height=max(23,16*height+8)
    s.auto_filter.ref=f'A4:{col(n)}{s.max_row}'
    s.print_area=f'A1:{col(n)}{s.max_row}'
    if name!='00 Spis':source_links.append((name,title,s.max_row-4,info))
    return s


def common():
    sec=secondary()
    dz=source()
    it=elec()
    tr=transfer()
    q=H['flows']
    f=C['doba']
    sheet('01 Dobór','Decyzje i wartości obliczeniowe',
          'Wartości z PW IS i z obliczeń T1. Rozmiary urządzeń zapisano jako obwiednie projektowe do potwierdzenia po wyborze wersji dostawy.',
          'Zagadnienie|Wartość|Jednostka|Podstawa i sposób obliczenia|Do sprawdzenia przed zamówieniem',[28,18,17,56,60],[
        ('Obciążenie CO',H['co'],'kW','Suma 22 pozycji OZC z garażem 12°C. Temperatura zewnętrzna −22°C.','Dane powykonawcze przegród, wentylacja i rzeczywista temperatura garażu.'),
        ('Z tego garaż',OZC['1.15']['PHI'],'W','OZC 1.15. Nie pomijać przy obliczaniu doby.','Termostat TS17, wariant ochrony BESS 8–12°C.'),
        ('Pomieszczenie 1.14',OZC['1.14']['PHI'],'W','Strata zimą. PW IS 4.4 bez własnej pętli CO ze względu na zyski urządzeń.','Monitorować przy wyłączonym IT. Posadzka tylko z podejściami do stref.'),
        ('Pompa gruntowa',12,'kW','D1, klasa przy B0/W35. NIBE S1156-13 3×400 V. Katalog 3–13 kW, maks. B0/W35 13,4 kW.','Sprawdzić obwiednię przy najniższej solance i W36 oraz CWU. Potwierdzić możliwość ograniczenia, dopuszczenie wiertnika, warunki gwarancji.'),
        ('Doba z CWU',H['daily'],'kWh/d','24 × OZC + 15 kWh wg PW IS. Średnia %.2f kW.'%(H['daily']/24),'Ustalić straty zasobnika i czas cyrkulacji. Analiza w arkuszu 04.'),
        ('Czas pracy',H['hours'],'h/d','24 × CO / 12 + 15 / 10. Uproszczona moc ładowania 10 kW.','Bez rezerwy na straty dodatkowe i blokadę EVU zostaje %.2f h.'%(24-H['hours'])),
        ('Pobór z gruntu',H['source'],'kW','12 × (1 − 1/4,5). COP roboczy założony.','Dla 13,4 kW sprawdzić także pełną moc.'),
        ('Obciążenie sond',dz['load'],'W/m','300 m odwiertów. Przy pełnej mocy %.2f W/m.'%dz['full'],'TRT, EED wieloletnie, grunt, regeneracja, sąsiednie odwierty, wpływ chłodzenia.'),
        ('P1 suma przepływów',sum(q),'l/h','CO01, CO02 i CO03 z obliczeń podłogówki. Spadek 4–8 K zależnie od pętli. Wymaga wspólnej krzywej grzewczej i regulacji.','Powtórzyć dla wspólnej temperatury zasilania i rzeczywistych przepływów.'),
        ('P1 kryterium',sec['criterion'],'m H₂O','Największa strata gałęzi / 9,75 × 1,15, w górę do 0,1 m.','Dla 1,6 m³/h, potwierdzić punkt na wykresie, stabilność Δp-c i pracę przy zamknięciu stref.'),
        ('Zasobnik CWU',400,'l','D2. INOX 4,5 m², Ø700 × 1610 wg informacji handlowej.','Rzeczywista średnica z króćcami, okładzina, serwis grzałki, ochrona antykorozyjna względem anody tytanowej PW.'),
        ('Użytkowa ilość wody',400*(55-10)/(40-10),'l przy 40°C','Idealne mieszanie 55/10°C, bez odzysku i strat. Tylko porównanie pojemności.','Przy dwóch deszczownicach 12 l/min każda to ok. 25 min teoretycznie. Odbiór po próbie.'),
        ('Odtworzenie zapasu',400*4.186*(55-10)/3600,'kWh','400 l od 10 do 55°C przy 10 kW to ok. 2,09 h.','Pełne odtworzenie przewyższa 15 kWh/d. Sprawdzić rozbiór, jakość wody, higienę i moc wężownicy.'),
        ('Cyrkulacja',sum(r['Q'] for r in WATER['circ']),'W','CYR-E i CYR-S1. Razem %.1f l/h przy 5 K.'%sum(r['m'] for r in WATER['circ']),'Równoważenie i ochrona higieniczna po stronie IS.'),
        ('Przepływ wody',WATER['water_sum']['q']*3.6,'m³/h','Dane PW inst.json, 0,92 l/s. CWU szczyt %.2f m³/h.'%(WATER['water_sum']['q_cwu']*3.6),'Softcab 35 referencyjny. Sprawdzić pracę dłuższą ponad 1,8 m³/h oraz spadek ciśnienia.'),
        ('Ciśnienie wejściowe',WATER['water_sum']['p_req']['suma'],'bar','Minimum wg PW IS z przyjętą stratą 0,60 bar na ZM.','Pomiar dynamiczny przy obliczeniowym poborze. Przeliczyć armaturę T1 i WK.'),
        ('IT na wyjściu UPS',it['out'],'W','Bez audio i chłodzenia. Budżet konserwatywny.','Krzywa podtrzymania, czas załączenia i test zaniku.'),
        ('Ciepło w 1.14',it['total'],'W','Scenariusz jednoczesny. Nie liczymy odbiorników PoE poza szafą.','AC-T całoroczne. Moc jawna przy rzeczywistych temperaturach, praca zimą i zrzut awaryjny.'),
        ('Wywiew przy ΔT 5 K',it['vent'],'W','0,34 × 30 × 5 K, powietrze transferowe chłodniejsze od wnętrza.','Bez gwarancji takiej różnicy latem.'),
        ('TR-114',tr['speed'],'m/s','Kratka pęczniejąca EI 30 w ścianie 1.13 | 1.14, 110 cm² czynnej powierzchni, szacunek %.1f Pa.'%tr['loss'],'ζ 2,5 to założenie. Dobrać kratkę z klasyfikacją EI 30, sprawdzić powierzchnię czynną w karcie.'),
    ],color=DARK)
    sheet('02 Urządzenia','Obwiednie urządzeń w 1.14',
          'Osie 1/A, Y ujemne na południe. X0/Y0 to minimum obwiedni. Z od posadzki. Walce opisane prostokątem. Pełne strefy obsługi na F-1.14.',
          'ID|Opis i ograniczenia|X0|Y0|X1|Y1|Z dół|Z góra|X mm|Y mm|H mm',[16,45,13,13,13,13,13,13,12,12,12],
          [(key,MACHINE[key],*g.bounds,z,Z,g.bounds[2]-g.bounds[0],g.bounds[3]-g.bounds[1],Z-z) for key,(g,z,Z) in solids().items()])
    sheet('03 OZC','Źródłowe obciążenie zimowe',
          'PW IS, _generator/ozc.json. Odtworzenie sumy obciążeń, bez odliczania zysków IT i bez powtórnego dodawania mocy W14.',
          'Pokój|Nazwa|Temperatura °C|Pole m²|Objętość m³|Obciążenie W|W/m²',[16,48,20,19,19,22,18],
          [(k,v['name'],v['ti'],v['A'],v['V'],v['PHI'],v['PHI']/v['A']) for k,v in OZC.items()])
    sheet('04 Doba','Pompa ciepła w dobie obliczeniowej',
          '15 kWh/d + czas CYR × 0,504 kW. Gdy straty są już w 15 kWh, obowiązuje pierwszy wariant. Praca CO i CWU kolejno. Wartość ujemna oznacza niedobór. 11 i 13,4 kW to próby czułości.',
          'CYR dodatkowo h|CO kW|CWU kWh|Razem kWh|CO h|CWU h|Zapas h|Zapas h po EVU 2 h|Min. CO kW po EVU',[20,15,17,18,16,16,16,27,24],hours())

def sanitary():
    s=source()
    p=secondary()
    sheet('05 Sondy','Dolne źródło   /   trzy niezależne obiegi U',
          'E6. Każdy odcinek liczony w obie strony do SOL-IN, bez pionu przy budynku. Średnica wewnętrzna 32,6. Pojemność rur %.1f l. Zład 650 l do sprawdzenia wraz z armaturą.'%s['content'],
          'Sonda|X|Y|Od SOL-IN w jedną stronę m|PE40 razem m|Objętość l',[18,22,22,36,26,26],s['collectors'])
    sheet('06 Solanka','Weryfikacja oporów i czułości na lepkość',
          'Darcy–Weisbach. ρ 1030 kg/m³, cp 3,8 kJ/(kg·K). Opór dodatkowy założony 18 kPa i 12 m wspólnego przewodu ID 32,6. Przy 0,67 l/s producent podaje 69 kPa, dla drugiego punktu wymagana osobna krzywa. Re < 2300 sprawdzić w EED.',
          'Sonda|Suma l/s|Na U l/min|μ mPa·s|v m/s|Re|λ|U kPa|Wspólne kPa|Inne kPa|Razem kPa|Zapas kPa',[12,13,16,13,12,16,12,13,16,13,16,14],s['losses'])
    sheet('07 Pętle','Ogrzewanie parteru   /   CO01 i CO02',
          'Rury 16×2. Długości z dojściami, przepływy i opory z podlogowka_dom, te same co na arkuszach CO. Garderoba 1.06 ma własną strefę LS02.Z5, zamkniętą w chłodzeniu (P-283).',
          'Pętla|Pom.|L m|Q W|Listwa|Termostat|l/min|l/h|Δp kPa|Chłodzenie|Wyrównanie kPa',[16,18,14,12,18,16,14,15,14,20,19],
          [(k,a,L,W,ls,CO[k]['ts'],f,f*60,dp,'dopuszczone' if CO[k]['chlodz'] else 'wyłączone',
            max(x[6] for x in H['loops'] if x[0][:4]==k[:4])-dp) for k,a,L,W,ls,f,dp,*_ in H['loops']])
    sheet('08 P1','P1   /   odcinki zasilania i powrotu',
          'Długości T1 w obie strony. F z trasy magistrali na strych 2.07. ρ 994 kg/m³, μ 0,716 mPa·s. Razem = 1,25 × liniowe + miejscowe. Gałęzie łącznie z 9 kPa na armaturę i rozdzielacz w arkuszu 10. C* jest alternatywą kontrolną.',
          'Odc.|Przebieg|l/h|L m|ID mm|v m/s|Re|Lin. kPa|Miejsc. kPa|Razem kPa|Podstawa',[10,33,16,12,12,12,16,13,15,16,29],p['data'])
    sheet('09 Naczynia','Próba pojemności naczyń',
          'Założenia T1, ciśnienia w bar względnych. Użyteczna objętość = Vn × (p0+1) × [1/(pi+1) − 1/(pe+1)]. pi po napełnieniu na zimno. pe przed otwarciem zaworu. Zweryfikować złady, rezerwę, temperatury, nastawy i roztwór.',
          'Układ|Zład l|e|p0|pi|pe|Zawór|Przyrost l|Vn l|Użyteczne l|Zapas l|Minimum l',[17,12,12,12,12,12,12,15,12,17,14,16],reserve_tanks())
    sheet('10 Gałęzie','Punkt pracy wtórnego obiegu CO',
          'Opory gałęzi równoległych porównujemy osobno. W pionie zamkniętym nie dodajemy do podnoszenia różnicy poziomów. Nastawy po pomiarze i odpowietrzeniu.',
          'Obieg|Odcinki|l/h|Rury kPa|Pętla kPa|Armatura kPa|Suma kPa|H m|Różnica kPa',[20,28,18,16,16,20,16,15,19],
          [(k,rt,H['flows'][i],d,l,e,r,h,max(a[-2] for a in p['branches'])-r) for i,(k,rt,d,l,e,r,h) in enumerate(p['branches'])])
    sheet('11 CO03','Poddasze   /   podstawa bilansu CO03',
          'Te same obliczenia co na arkuszach CO-2.xx (podlogowka_dom). Bez ogrzewania ściennego. Długości z dojściami.',
          'Pętla|Pokój|Rozstaw mm|Pole m²|L m|Q W|l/h|Δp kPa|Podłoga °C',[16,18,18,16,16,16,16,16,18],
          [(v[0],v[1],v[8],v[9],v[2],v[3],v[5]*60,v[6],v[11]) for v in LOOPS_PD])
    sheet('12 Trasy','Przewody poziome   /   osie',
          'Odcinki w rzucie, bez zapasów. Pas obejmuje rezerwę na izolację. Z nominalne, dla KB rzędne do sprawdzenia. SKR ze spadkiem 2% od +2150 do +2134. T01 na korytach pod stropem, wentylacja w EPS piętra.',
          'ID|Z mm|Pas mm|L osi m|Kolejność X, Y|System lub przejście',[17,13,14,14,77,39],
          [(k,z,w,LineString(path).length/1000,'  →  '.join('%d, %d'%tuple(q) for q in path),{
              'T01-E':'energia do T02','T01-T':'teletechnika do T02','DZ1':'SOL → XL6','DZ2':'XL7 → SOL',
              'BUF-Z':'BUF → grupa P1','BUF-P':'grupa P1 → BUF','CO-Z':'XL1 → BUF','CO-P':'BUF → XL2','P1-Z':'wtórny do CO02/03','P1-P':'wtórny z CO02/03',
              'ZG2-Z':'ZW pod progiem D3','ZG2-C':'CWU pod progiem D3','SKR':'AC-T z boku, przerwa nad odwodnieniem',
              'KB':'DN110, 2% wg WK-01','WM':'wejście z zachodu pod posadzką',
              'OGR':'sezonowa z ZS1','TR-114':'kratka EI 30 od spiżarni 1.13',
              'W-114':'zawór w ścianie od 1.13, rura pod jej sufitem','ZAS-Z':'XL9 do wężownicy','ZAS-P':'z wężownicy do trójnika XL2',
              'ZW':'do zmiękczacza','ZM-W':'za zmiękczaczem','CYR':'powrót z instalacji','CWU':'woda ciepła'
          }.get(k,'magistrala CO01 z grupy P1 do przejścia M1')) for k,(z,w,path) in C['trasy'].items()])

    sheet('13 Podejścia','Piony i podłączenia głównych urządzeń',
          'Współrzędne montażowe do weryfikacji z szablonami. Widok PC od zachodu. Osie króćców wg rysunku S1156 s. 15, położenie X jest założeniem. Nie docinać przewodów z tych długości.',
          'ID|Gałąź|Odbiornik|L osi m|Węzły po kolei, X Y Z',[18,18,18,16,102],
          [(k,n,d,sum(dist(a,b) for a,b in zip(p,p[1:]))/1000,'  →  '.join('%d, %d, %d'%tuple(q) for q in p)) for k,(n,d,p) in C['podejscia'].items()])
    para=magistrale()['CO01']
    doj=yaml.safe_load((B/'instalacje/podlogowka_parter.yaml').read_text('utf8'))['trasy']
    sheet('14 CO01','Rozdzielacz w garażu pod oknem O11   /   osiem pętli',
          'CO01 i LS01 stoją w garażu, nie w 1.14 (P-193). Z 1.14 wychodzi tylko para 26×3 w izolacji podłogi, przez tuleję w SW03. Osie pierwszych i ostatnich punktów, dokładny przebieg na arkuszach CO-1.13, CO-1.14 i CO-1.15.',
          'Tor|Dokąd|X początku|Y początku|X końca|Y końca|L rzutu m|Uwagi',[16,18,16,16,16,16,17,52],
          [('magistrala '+n,'CO01',*map(round,g.coords[0]),*map(round,g.coords[-1]),g.length/1000,'26×3, oś −0,15 w izolacji podłogi') for n,g in zip(('Z','P'),para)]+
          [(k,CO[k]['pom'] if isinstance(CO[k]['pom'],str) else '/'.join(CO[k]['pom']),*p[0],*p[-1],LineString(p).length/1000,'oś pary 16×2 od szafki do wejścia pętli') for k,p in sorted(doj.items()) if k.startswith('CO01')])

def smart():
    sheet('15 Rezerwy','Pojemność i zapas po montażu',
          'W pojemności RG uwzględniono rezerwy celowe, łącznie z drugim wallboxem. 30% wolne w całej obudowie, 20% wyjść na każdym sterowniku (P-285). Minimum 20% w pojedynczym rzędzie DIN wg G3.',
          'Zasób|Zajęte|Pojemność|Wolne|Wolne %|Wymagane %|Uwagi',[19,16,16,16,18,18,66],
          [(k,n,m,m-n,100*(m-n)/m,30,v) for (k,(n,m)),v in zip(LOADS.items(),[
              'E14.1–3 + korekty G3 i T1. Osobno pole zacisków, listwy PE i N, kanały kablowe i przegrody.',
              '22U (600×600×1120, cokół 60), 3× WiiM Amp na 1 półce 2U (U7–8), krosowanie U16–22, wolne U9–15.',
              '3 panele po 24 tory. Porty lokalne bez PP.',
              f"{sum(q[4]=='PoE' for q in PORTS)} aktywnych przewodów PoE i 4 łącza do szaf.",
              'Bez portów SFP+ na połączenia między switchami.',
              f"Warunek dodatkowy +25% daje {ceil(LOADS['PoE W'][0]*1.25)} W.",
              'E13.2 bez Z46 i Z51, dodane Z42 i Z56–Z62 (P-288…P-291), cztery sygnały pomocnicze.'])]+[
              ('SPD LAN',9,16,7,43.75,30,'U21. Zewnętrzne C201, C220–225, C309, C330. Skuteczna ochrona przy wprowadzeniu, ocena odległości do GSU.'),
              ('INT-IORS przekaźniki',22,24,2,8.3,None,'Trzy moduły: kaseta 8/8, RPral 8/8, RP1 6/8 (P-298, P-301). W7 na płycie przez odrębny interfejs.'),
              ('SAT OUT płyta',6,16,10,62.5,30,'SY01 dwa, SY02 i SY03 wspólnie jeden, W7 dwa, reset DET jeden. Obciążalność wg toru.')],color=DARK)
    n_r=len(C['osie_od_dolu']['A'])
    sheet('16 RG','Rozdzielnica wspólna 576 M   /   1100 × 280 × 1950',
          'Kolejność od góry (12 rzędów × 24 M, osie +360…+1845 — bez drabiny). A po południowej stronie, B bliżej D3. E / A / R oznaczają grupy E14.1 / E14.2 / E14.3. RG/IO3 (A4) scalone w RG/IO1+IO2.',
          'Rząd|Oś Z|Grupy|Przeznaczenie|G3 M|T1 dod. M|Razem M|Wolne M|Wolne %',[13,14,24,64,13,14,14,14,15],
          [(id,C['osie_od_dolu'][id[0]][n_r-1-i%n_r],group,desc,n-C['din'].get(id,[0])[0],C['din'].get(id,[0])[0],n,free,free*100/24)
           for i,(id,group,desc,n,free) in enumerate(DIN)])
    sheet('17 Szafa IT','Szafa sieciowa 22U   /   600 × 600 × 1120',
          'U od dołu. Cokół 60 mm, U1–4 mocowania 40 od frontu, wyżej 50. Tył min. 100, UPS 140. Krosowanie LAN/SW na górze (U16–22), 7U zaślepek wentylacyjnych (U9–15), audio/serwery/UPS na dole.',
          'Od U|Do U|Wys. U|Funkcja|Gł. mm|Dodatkowy luz mm|Z dolne|Z górne|Tor zasilania',[12,12,12,40,13,21,16,16,31],
          [(u,u+n-1,n,t,d,600-sum(rack_gaps(u))-d if d else None,110+(u-1)*44.45,110+(u+n-1)*44.45,
            'T1-QA • N (PDU 0U)' if u==7 else 'W20 • B1' if u==1 else 'UPS • PDU1' if u in (3,4,6,18,20,22) else '—')
           for u,n,t,d in sorted(C['rack_u']+[[9,7,'Wolne (zaślepki wentylacyjne)',0]],reverse=True)])
    lines=[]
    ext={'C201','C309','C330',*(f'C{i}' for i in range(220,226)),'C502','C503','C504'}
    kspd=0
    for i,(k,t,v,sw,poe) in enumerate(PORTS,1):
        wire=KABLE.get(k,{})
        pp=f'PP{1+(i-1)//24} / {(i-1)%24+1:02}' if k!='lok.' else '—'
        if k in ext:kspd+=1
        g=next((group for group in CONFIG['poe_zalozenia_W'] if t.startswith(group)),None)
        load=CONFIG['poe_zalozenia_W'][g][1] if g and poe else 0
        lines.append((pp,k,t,wire.get('Pom.','1.14'),sw,v,
                      'SPD-%02d'%kspd if k in ext else '—',load,float(wire['L [m]']) if wire else None,
                      'pilot W9, bez aktywnego portu' if t=='W9' else 'laboratorium w gabinecie' if k=='C204' else wire.get('Typ','lokalny')))
    assert sum(r[7] for r in lines)==LOADS['PoE W'][0]
    sheet('18 Porty','PP i przełączniki   /   przydział logiczny',
          'Długości źródłowe rev2, bez patchcordów. Poza tabelą łącze SFP+ A ↔ B i ONT → WAN routera. RSTP dopiero po teście zgodności. Nie łączyć obu dróg do jednego switcha DIN bez ochrony przed pętlą.',
          'Panel / nr|Kabel|Cel|Pokój|Switch|VLAN|Ochrona|PoE W|rev2 m|Opis',[18,13,24,13,12,13,16,14,14,49],lines)
    sheet('19 Wejścia SAT','SATEL   /   linie przewodowe',
          'Odczyt E13.2 rev2. Z12, Z46 i Z51 wolne. Z52–55 są propozycją T1. Numerację, rezystory, sabotaż i podział zasilania potwierdzić przy identyfikacji urządzeń.',
          'Linia|Symbol|Przewód|Funkcja|Płyta / ekspander|Źródło',[13,15,34,72,23,14],
          [(z,k,w,t,'centrala' if int(z[1:])<=16 else 'INT-E %02d'%((int(z[1:])-17)//8+1) if int(z[1:])<=80 else 'INT-IORS '+('RPral','kaseta','RP1')[(int(z[1:])-81)//8],'E13.2' if z not in C['satel']['dodatkowe'] else 'P-298' if int(z[1:])>80 else 'P-289 / P-291' if z>'Z55' else 'T1')
           for i,(z,k,w,t) in enumerate(sat_inputs())])

    sheet('20 Wyjścia SAT','Sygnalizatory i wyjścia niezależne od HA',
          'Oznaczenia OUT są funkcjonalne. Rzeczywiste adresy wyjść ekspandera po identyfikacji na magistrali. Styki obwodów różnych zasilaczy izolować. W7 otwierać wyłącznie po świadomym resecie.',
          'Funkcja|Urządzenie|Cel|Tor|Warunek odbioru',[25,28,31,24,76],[
              ('OUT1, OUT2','Płyta','SY01 optyka / dźwięk','C294','Test syreny przy zamykaniu W7 z baterii. Zasilanie i sabotaż wg DTR.'),
              ('OUT3','Płyta','SY02 i SY03 wewnętrzne','C295, C496','Dwie syreny SPW-100, razem 640 mA. Próba bez LAN i pomiar głośności przy poduszkach.'),
              ('OUT4','INT-IORS kaseta 1','PIR02 → RPral.DI09','C396','Światło wnęki przy gabinecie, zamiast czujnika MW6 (P-290). Powtarza stan czujki także przy wyłączonym alarmie.'),
              ('OUT5','INT-IORS kaseta 2','STOP HV02','C433','Tylko czujki dymu i ciepła. Czad (DET14, Z60) nie zatrzymuje rekuperatora (P-291).'),
              ('OUT6','INT-IORS w RP1, 5','PIR06 → RP1.DI10','w szafie','Rozdzielić od PIR07. Światło nocne wg PD10.'),
              ('OUT7','Płyta + interfejs','W7 zamknij','T1-06','Z34–41 → odcięcie do 15 s, Z49, brak otwarcia po restarcie.'),
              ('OUT8','Płyta + interfejs','W7 otwórz','T1-06','Wzajemna blokada kierunków, czas i krańcówki wg napędu. Ręczne obejście mechaniczne.'),
              ('OUT9','INT-IORS w RP1, 6','PIR07 → RP1.DI11','w szafie','Oddzielny styk.'),
              ('Światło 1–8','INT-IORS w RPral','MW1–MW4, CZ1, CZ2, CZ11, PIR08 → RPral','w szafie','Przekaźnik zwarty tak długo, jak czujnik widzi osobę. Działa także przy wyłączonym alarmie (P-298).'),
              ('Światło 9–12','INT-IORS kaseta 3, 4, 5, 7','MW5, CZ3, CZ4, CZ5 → R-AUT IO1','w 1.14','Jak wyżej.'),
              ('Światło 13–16','INT-IORS w RP1, 1–4','MW7, CZ6, PNO03, PNO05 → RP1','w szafie','Jak wyżej.'),
              ('Światło 17','INT-IORS kaseta 8','PIR09 → RG/IO1.DI15','w 1.14','Światło wejścia i dojścia po 22:30 (P-301). Nie wywołuje alarmu.'),
              ('OUT11','INT-IORS kaseta 6','KT09 → R-AUT IO1.DI22','w szafie','Drzwi tarasowe jadalni zamknięte = styk zwarty. Otwarte: żaluzja N7 nie zjeżdża (P-231).'),
              ('OUT12','Płyta + przekaźnik DIN, styk NC','Dym DET09 → K-3D, drukarka 3D w 1.04','C477','Osobne wyjście, niezależne od W7 (P-271). Alarm dymu odcina gniazdo GN3D bez boneIO i HA.'),
              ('OUT10','Płyta + interfejs','Reset DET','lokalny','Wyłącznie po rozpoznaniu alarmu, zgodnie z DTR czujek 4-przewodowych.'),
              ('W7 stan','Odrębne tory','Z49 oraz RG IO2.DI12/13','C120','Krańcówki przez styki separowane. Rozbieżność stanów i brak domknięcia zgłaszane lokalnie.')])
    sheet('21 Osie IE','Osie punktów i interfejsów w 1.14',
          'Współrzędne w mm wg bazy. CAM06 jest na elewacji. Niektóre punkty współdzielą rzut przy różnych Z. W6 jest rezerwą. Wyprowadzenia z szafy i styki według tabeli połączeń.',
          'ID|Typ|X|Y|Z|Sekcja|Sygnał / lokalnie|Obwód|Kabel|Opis',[15,8,11,12,10,14,39,26,21,56],
          [(k,p[1],*p[2:5],p[9],p[5],p[6],p[7],p[8]) for k,p in sorted(ROLE.items())],color=DARK)
    sheet('22 Obwody','Punkt wyjścia do weryfikacji WE',
          'Odczyt Obwody.csv rev2 dla odbiorników w 1.14 i linii do sekcji R-AUT. Wskazane zabezpieczenia z rev2 wymagają sprawdzenia z DTR urządzeń, układem zasilania oraz pracą wyspową.',
          'Obwód|Szyna|Faza|Odbiór|Rev2 aparat|Rev2 RCD|Rev2 kabel|PW kW|Dyspozycja T1',[15,12,13,39,21,26,21,12,49],
          [(*list(r.values())[:7],float(r['P [kW]'].replace(',','.')),{
            'RG-Q31':'C16 z rev2 nie jest zatwierdzonym zabezpieczeniem S1156. Zbadać prąd, RCD i EPS.',
            'RG-Q05':'Tylko rezerwa. Nie podawać drugiego zasilania do S1156 bez schematu NIBE.',
            'RG-Q01':'Zasilanie sekcji wewnętrznej. Ochrona i selektywność z 3×32 A.',
            'RG-Q32':'Tor B1 oddzielnie od N.',
            'RG-Q35':'W20. Sprawdzić prąd ładowania, obejście UPS, RCD, PE.',
            'RG-Q36':'Zamiast 40 VA rozważyć 75 VA dla 128 Plus. Oddzielny bilans KD.',
            'RA-Q11':'GN30 przez stopień dostosowany do obwodu, GN31 stale.',
            'RA-Q02':'Dodatkowe PG2 za ręcznym klawiszem.',
            'RA-Q10':'LS01, P1 i sterowanie dodatkowe. Obliczyć obciążenie oraz separację AUX.'
          }.get(r['Obwód'],'Do przeliczenia po trasowaniu')) for r in OBWODY
          if r['Obwód'] in {v[6] for v in ROLE.values()}|{'RG-Q01','RG-Q32'}]+[
            ('T1-QT','N','WE','AC-T całoroczne','wg DTR','WE','T1-03',None,'Wstępna rezerwa 3 M, poza EPS.'),
            ('T1-QA','N','WE','PDU2 audio','WE','WE','T1-02',None,'Wstępna rezerwa 3 M, bez UPS i EPS.'),
            ('T1-KD','N + bufor','WE','KD, zasilacz i rygiel','WE','WE','T1-11',None,'Wstępna rezerwa 4 M. Oddzielny bufor, pomiar przy zwolnieniu zamka.')])

def cabling():
    origins={'RG':(460,-7880,1400),'R-AUT':(460,-7410,1250),'SATEL':(575,-8400,1700),
             'RACK':(460,-8890,1450),'LS01':tuple(P['LS01'][2:5])}
    def route(src,end):
        a,b,z=origins[src]
        x,y,h=P[end][2:5]
        if end=='ISP01':return None
        if x<835 and src in ('RG','R-AUT','SATEL','RACK') and end not in ('W20','SAT-AC','SAT01'):
            return round((abs(x-a)+abs(y-b)+abs(z-h))/1000+1,2)
        return round((abs(a-x)+abs(b-y)+abs(2700-z)+abs(2700-h))/1000+1.5,2)
    comments={
       'C088':'Ku2 po PT02 jako 24 V z PWM1, przewidzieć 2,5 mm² i 15 m, nie zasilać z 230 V.',
       'C350':'J3 po PT02 24 V, przewidzieć 4 mm² i 16 m z kontrolą zacisków.',
       'C089':'Ku3 pod ladą barową, jeden kanał PWM1.CH4 (P-284).',
       'C188':'Potwierdzić WLZ RP1 B1 i oddzielny N dla sauny wg PD11. Nazwy źródeł z rev2 wymagają rozdzielenia.',
       'C451':'Propozycja wydzielonego N dla sauny za K-ZN1. Zweryfikować z PD11 i elektrykiem.',
       'C308':'Kierunek zasilania od ZK do RG. W tabeli kierunek ewidencji kabla wg PW.',
       'C098':'GN25 przechodzi z RA-Q24 do RA-Q29, zgodnie z PT02.',
       'C113':'PG1 przez IO1.DO05. PG2 ręcznie po osobnej trasie.',
       'C116':'Do QS-PC. Dalej przewód fabryczny lub typ i długość wg DTR.',
       'C117':'Rezerwa opisana i zabezpieczona od strony źródła, bez przyłączenia.',
       'C120':'Zamiast wspólnego z syreną toru zasilania przewidzieć potwierdzenia stanu i interfejs. Napęd osobno.',
       'C118':'GN30 przez właściwy przekaźnik, obciążenie i prąd rozruchowy wg DTR.',
       'C225':'Linia zewnętrzna CAM06, objąć ochroną.',
       'C300':'Propozycja TCP do portu SW-DIN-RA. Nie podawać RS485 na Ethernet.',
       'C305':'Tylko ETHM-1 Plus. Nie przywracać C306.',
       'C307':'P04 do rewizji, odcinek operatora, łuk i zapas wg wymagań operatora.',
       'C334':'Do panelu wody, sprawdzić przejście 230 / 24 V, stosować przewód właściwy dla napięcia.',
       'C396':'Magistrala SATEL do INT-IORS w RPral, dwie pary, i styk PIR02 na czwartej (P-298).',
       'C397':'Magistrala SATEL do INT-IORS w RP1, dwie pary, dwie wolne (P-298).',
       'C418':'Dwie pary na SG A i B. EVU osobno T1-07. Nie zakładać wspólnego przewodu powrotnego.',
       'C432':'Rezerwa, nie podłączać. Pompa pracuje według własnej krzywej (P-283).',
       'C449':'Połączenie wewnętrzne sekcji N. Zweryfikować przypisanie obu WLZ.',
       'C450':'Połączenie wewnętrzne sekcji B1. Nie mostkować szyn neutralnych.',
       'C074':'LS01 w garażu, strefa Z1, TS08 salon, ściana zachodnia (P-214, P-231).',
       'C433':'STOP rekuperacji z dedykowanego styku SATEL po uzgodnieniu scenariusza.'}
    wires=[]
    for k,r in KABLE.items():
        src,end=r['Od'],r['Do']
        if r['Pom.']!='1.14' and src not in ('SATEL','RACK','LS01','AUDIO-1.14','RG','R-AUT','GSU') and k not in ('C334','C433','C088','C089'):continue
        L=None
        if end in ROLE and src in origins and k not in ('C396','C397','C225'):L=route(src,end)
        dest={'C396':'RPral / INT-IORS i IO1.DI09','C397':'RP1 / INT-IORS'}.get(k,end)
        wires.append([k,'LS02' if k=='C074' else src,dest,r['Typ'],r['L [m]'],L,ceil(L*1.12) if L else None,
                      comments.get(k,'Zaktualizować przebieg poza 1.14.' if not L else 'Sprawdzić po ostatecznym trasowaniu.')])
    for id,src,dest,t,l,detail in [
        ('T1-01a','R-AUT','Ł-T1','3×1,5, do WE',2,'RA-Q02 w niezależnej puszce.'),
        ('T1-01b','Ł-T1','PG2','3×1,5, do WE',5,'Łącznik działa bez ESP, LAN i HA.'),
        ('T1-02','RG','AU-AC','3×2,5, do WE',5,'PDU2 N, rozdzielić od PDU1 UPS.'),
        ('T1-03','RG','AC-T','wg DTR',7,'Trasa do jednostki wg miejsca zasilania klimatyzatora. Oddzielny sygnał awarii.'),
        ('T1-04','RACK','TH-R','czujniki wg DTR',3,'Wlot i wyrzut, alarm niezależny od HA.'),
        ('T1-05a–d','SATEL','Z52–55','4 tory nadzorowane',None,'Sabotaż i awaria zasilania. Przekroje, rezystory i separacja wg instrukcji.'),
        ('T1-06','bufor W7','napęd','liczba żył i mm² wg DTR',9,'Policzyć napięcie na zaciskach przy minimalnym napięciu akumulatora i rozruchu.'),
        ('T1-07','RG IO2','HV01','osobna para EVU',8,'DO03, izolowany styk ze stanem bezpiecznym.'),
        ('T1-08','PC-AUT','P1 / PCS / HX','wg automatyki producenta',None,'Zasilanie i sygnały osobnymi odcinkami. Sprawdzić AUX, czujniki, ewentualny moduł rozszerzeń.'),
        ('T1-09','ochrona chłodu','LS01–03','styki, czujniki i awaria',None,'Sprzętowy tor RH i detekcji kondensacji. Wymaga koordynacji z każdą strefą.'),
        ('T1-10','RG IO2','LS01','RS-485 C297-M i YKSLY 14×0,75 C297-S',11,'Strefy podłogówki DO17–21 i styk SK1. 24 V z zasilacza LS01 (P-283).'),
        ('T1-11','RG','KD-T','wg WE',4,'Dedykowany bufor kontroli dostępu.'),
        ('T1-12','GSU','metal i IT','wg ochrony WE',None,'Połączenia ochronne i wyrównawcze, ocena LPS i SPD.'),
        ('T1-13','R-AUT','RACK','2 × Cat.6',5,'UP-RA A i B, długość na każdy tor. Port B pozostawić bez połączenia do testu RSTP.'),
        ('T1-14a','B13','OC • 2375 / −7365 / +1612','sonda 24 V wg DTR',8,'Niezależna sygnalizacja i kontrola przerwy, styk do RG IO2.DI09.'),
        ('T1-14b','B13','TD • 1032 / −9391 / +12','sonda glikolu wg DTR',7,'Niezależna sygnalizacja i kontrola przerwy, styk do RG IO2.DI10. Przetestować na roztworze DZ.'),
        ('T1-15','UPS AS400','RG IO2.DI06','para SELV, wg DTR',5,'UPS-OK wg E13.1. Interfejs separowany, sprawdzić logikę zaniku i przerwy. Karta AS400 w jedynym slocie.'),
        ('T1-16','UPS','host IT','USB lub RS232',2,'Nadzór lokalny i zamknięcie NAS. Test współpracy sterownika, karty AS400 i zainstalowanych wersji. Ethernet UPS rezerwowy.'),
        ('C461','R-AUT PWM1','Ku6','24 V wg D2',None,'Uzupełnienie PT02, sprawdzić spadek i długość.'),
        ('D-TS17','LS01','TS17','24 V LS, wg DTR',None,'Garaż G3, osobna strefa Z4. Trasa przez uzgodnione uszczelnienie.')]:
        wires.append([id,src,dest,t,None,l,ceil(l*1.12) if l else None,detail])
    listed={q[0] for q in wires}
    for target,r in P.items():
        code=r[7]
        if r[9] not in ('RG','R-AUT') or r[0]=='1.14' or code in listed or not re.fullmatch(r'(?:C\d{3}.*|D-\S+)',code) or ' ' in code:continue
        wires.append([code,r[9],target,'PT02 • do WE',None,None,None,r[6]+' • uzupełnienie punktów spoza rev2. Ustalić zasilanie z szafy lub odgałęzienie.'])
    if len(set(r[0] for r in wires))!=len(wires):raise ValueError('kable')
    sheet('23 Przewody','Połączenia w 1.14 i wyprowadzenia z szaf wg rev2 z uwagami T1',
          'Wartości orientacyjne. Dla lokalnych połączeń liczono odcinki prostokątne przez +2700 i 1,5 m łącznie na końcach, wewnątrz ramy dodano 1 m. Długości T1-xx założono. Brak liczby oznacza konieczność wytyczenia. Nie zamawiać wg tej kolumny.',
          'Kabel|Od T1|Do T1|Typ rev2 lub propozycja|PW m|T1 m|+12% m|Zmiana / kontrola',[18,17,28,37,11,12,13,64],wires)

def controls():
    rows=channels()
    sheet('24 Sterowanie','Przydział roboczy RG-A i R-AUT',
          'Wariant do akceptacji. Zestawienie uzupełnia rev2. Od P-285 jeden moduł IO w R-AUT, bez DIM4 i stacji WS01. C300 Ethernet, LS01 na RS-485 modułu RG/IO2, TH03 na RG/IO1, bez bramki (P-280).',
          'Sterownik|Kanał|Funkcja|Podstawa',[30,18,78,56],sorted(rows))
    occ=[]
    for name in sorted(set(r[0] for r in rows)):
        specs=[('O',2)] if 'DIM' in name else [('CH',8),('IN',8)] if 'PWM' in name else [('DI',32),('DO',32)]
        for typ,n in specs:
            count=sum(r[0]==name and r[1].startswith(typ) for r in rows)
            assert count<=(1 if name.startswith(('R-AUT/PWM','R-AUT/DIM')) else .8)*n,(name,typ,count)
            occ.append([name,typ,count,n,n-count,100*(n-count)/n,'Konserwatywnie 32 użyteczne DI' if typ=='DI' else 'kanały fizyczne'])
    sheet('25 Kanały','Sprawdzenie zapasu na modułach',
          'Pojemności wg P-19 i G3, obliczone z przydziałów z arkusza 24. Minimum 20% dotyczy każdego rodzaju kanału modułów IO (P-285), dla PWM w R-AUT liczone razem dla szafy (P-279). Ściemniacze DIM bez rezerwy. Zweryfikować łączny prąd, obciążenie styków i budżet zasilaczy po doborze elementów.',
          'Moduł|Typ|Zajęte|Pojemność|Wolne|Wolne %|Uwaga',[26,15,16,19,15,17,50],occ)
    return occ

def energy():
    e=elec()
    p=C['energia']
    sheet('26 Bilans IT','Moc, temperatura i zapisy kamer',
          'Założenia do pomiaru, równoczesna praca. Wartości użytkowe na wyjściu UPS i wydzielanie ciepła w pomieszczeniu są liczone osobno. Sprawdzić również ładowanie baterii po powrocie sieci.',
          'Zagadnienie|Wielkość|Jedn.|Jak liczono lub jak zweryfikować',[40,18,16,101],
          [('PoE • '+k,n*w,'W',f'{n} szt. × {w} W.') for k,(n,w) in CONFIG['poe_zalozenia_W'].items()]+
          [('RACK • '+k,w,'W','Założona moc własna. Sprawdzić w konfiguracji końcowej.') for k,w in p['IT_W'].items()]+[
           ('PoE po stronie odbiorów',e['poe'],'W','Na zewnątrz 1.14. Limit sprzętowy 600 W nie jest mocą gwarantowaną w trybie UPS.'),
           ('UPS wyjście',e['out'],'W','Własne IT + PoE / 0,90. W20 bez wzmacniaczy.'),
           ('UPS obciążenie',100*e['out']/p['UPS_W'],'%','1600 W mocy czynnej, sprawdzić również VA i prąd rozruchowy dysków.'),
           ('UPS wejście',e['grid'],'W','Założenie 89% z pełnego obciążenia, przed ładowaniem. Pomiar przy rzeczywistym obciążeniu.'),
           ('Rezerwa W20',e['reserve'],'W','1200 W budżetu wejściowego minus wejście UPS i przyjęte 150 W ładowania.'),
           ('Energia użyteczna AC',e['wh'],'Wh','Cel 15 min na wyjściu. Odbiór na krzywej producenta i test. Przeliczyć baterie na koniec żywotności.'),
           ('Sam UPS przy 300 W',p['UPS_tabela'][0][1],'min','Wg PowerWalker VFI 2000 CRM LCD bez BP. Nie spełnia E13.1.'),
           ('UPS i 1 × BP przy 300 W',e['tref'],'min','Wymagane ≥60 min wg E13.1. https://powerwalker.com/product-backup-time/'),
           ('UPS z BP • sprawdzenie',e['test'],'W','Pierwszy wyższy próg z tabeli, bez interpolacji. Odbiór przy docelowym obciążeniu.'),
           ('UPS z BP • krzywa',e['minutes'],'min','Test T1 ≥15 min. Sprawdzić starzenie, temperaturę i czas ponownego naładowania. Niezależnie obowiązuje test E13.1.'),
           ('Ładowarka CRM',1,'A','Wyliczenie teoretyczne 27 Ah / 1 A = 27 h od pełnego rozładowania, rzeczywisty czas dłuższy. Zweryfikować wymaganą gotowość na drugi zanik.'),
           ('Straty w RACK',e['heat'],'W','Wejście minus moc wysłana na odległe urządzenia.'),
           ('Obieg przez szafę',e['air'],'m³/h','Przy ΔT 7 K. Zmierzyć przepływ przy zamkniętym froncie i oporze wkładów.')]+
          [('Zysk • '+k,w,'W','Przyjęte ciepło w pomieszczeniu.') for k,w in p['cieplo_W'].items()]+[
           ('Suma ciepła',e['total'],'W','Próba pracy ciągłej. Osobno +150 W podczas ładowania. Nie jest pełną symulacją cieplną budynku.'),
           ('AC-T',p['chlodzenie_jawne_W'],'W','Cel jawnej mocy w projekcie. Uwzględnić zyski od przegród, minimalną modulację oraz wyłączenie AC-T przy zaniku sieci.'),
           ('Kamery',10,'szt.','CAM01–06 i CAM08–10 na zewnątrz, CAM07 w garażu. NVR własny, 24/7, założono 4 Mbit/s na strumień.'),
           ('Strumień łączny',28,'Mbit/s','Zmiana kodeka, rozdzielczości lub VBR wymaga powtórzenia bilansu.'),
           ('Zapis 30 dni',e['raw'],'TB','7 × 4 × 86400 × 30 / 8 / 10⁶, dziesiętnie. Okres do decyzji inwestora.'),
           ('Z narzutem 20%',e['usable'],'TB','Cel co najmniej 12 TB faktycznie dostępne po redundancji, przykładowo 2 × 16 TB w RAID 1 wg E13.1. Sprawdzić limit jednego dysku, ONVIF S/T i nagranie przy utracie WAN.'),
           ('SATEL z 17 Ah',17*.8/12,'A','Górna granica średnia przy redukcji do 80% pojemności, jeszcze bez rezerwy na alarm i ruch W7.'),
           ('SAT bez czujek',sat_budget()['base']/1000,'A','Płyta na baterii, ETHM-1 Plus, 8 × INT-E oraz INT-IORS w kasecie, w gotowości. INT-IORS w RPral i RP1 z PS24. Doliczyć manipulatory i obciążenia.'),
           ('SAT budżet przykładowy',sat_budget()['limit']/1000,'A','Na dozór przy 2 A przez dodatkowe 15 min w alarmie. Obliczyć każdy bufor oddzielnie.'),
           ('24 V DC w każdej sekcji',24*7,'Wh','Założenie 24 V, 7 Ah na RG-A i osobno na R-AUT. Sprawdzić dwa akumulatory 12 V na gałąź lub zgodny moduł i dostęp do bezpiecznika.'),
           ('PG1 + PG2',8000*.54*.8/7.83,'lx','Uśrednione E przy UF 0,54 i MF 0,8. Zmierzyć pion szaf i cień osoby. Bez obliczenia IES.')])
    sheet('27 Produkty','Urządzenia referencyjne   /   bez cen',
          'Oznaczenia z katalogu domu. Łącza prowadzą do kart odniesienia. Sprawdzić rewizję polskiej DTR, zgodność serwisową, ciężar, króćce, wymiary, router, nośność półek i inne warunki zamówienia.',
          'ID|Producent|Model / wymaganie|Gabaryt|Status|Źródło',[24,23,54,30,36,32],
          [(k,v['prod'],v['model'],v['wym'],v['status'],v['zrodlo'].split()[-1] if 'https://' in v['zrodlo'] else v['zrodlo'])
           for k,v in PROD.items() if v['kat']=='Technika T1'])

CHECKS=[
 ('K01','WK','Otwór D3 po tynku','Szablon rzeczywistej obwiedni CWU i PC przechodzi od bramy do stanowiska. Sprawdzić zawiasy, klamkę, samozamykacz, próg i możliwość ewakuacji.'),
 ('K02','WK','Podparcia i podłoże','Potwierdzić SW01a, stalową ramę BUF, platformę NW-DZ, mocowanie RG bez kucia, obciążenie i wypoziomowanie CWU oraz PC.'),
 ('K03','WK','Przepusty przed betonowaniem','Dz2 wg U1.3, T02, P04, SOL-IN, WM, OGR, piony odpływowe i wentylacja wpisane na przekroje z uszczelnieniem i ochroną pożarową.'),
 ('K04','WS','Odwierty','Obliczenie EED z testem TRT i pracą przy mocy maksymalnej. Potwierdzone przejście sześciu rur, warunki gruntowe, dane geologiczne i odtworzenie powierzchni.'),
 ('K05','WS','Solanka','Protokoły prób ciśnieniowych i przepływu dla każdego U. Temperatura krzepnięcia, lepkość, napełnienie, odgazowanie i bilans pompy.'),
 ('K06','WS','Obieg pierwotny','DTR danej PC i PCS, wężownica, przepływy min./maks., bezpieczeństwo bez możliwości odcięcia, kierunek pracy i dostęp serwisowy.'),
 ('K07','WS','Rozdzielacze i P1','Pomiar CO01…03 z otwartymi oraz przymkniętymi strefami. Praca przy braku odbioru z buforem. Dokumentacja łuków, zasilania i powrotu przed wylewką.'),
 ('K08','WS / SH','Punkt rosy','Symulacja wzrostu RH, zerwania przewodu i braku zasilania. Fizyczne zatrzymanie chłodu i odcięcie stref wyłączonych, w tym 1.15 oraz CO02.07.'),
 ('K09','WS','CWU','Próba wydatku dwóch deszczownic, czasu dogrzania i cyrkulacji. Uzgodnić ochronę przeciwoparzeniową, higienę, temperatury i reżim okresowy.'),
 ('K10','WS','WM / W7','Próba ciśnienia dynamicznego z filtrem i ZM, dobór zabezpieczenia przed przepływem zwrotnym i dostęp do plomb oraz obejścia serwisowego.'),
 ('K11','WS','Odpływy','Zalać posadzkę próbnie. Kontrola spadków i szczelności, próba popłuczyn, skroplin i odwodnienia ZS1. Brak drogi glikolu do kanalizacji.'),
 ('K12','WS','Wentylacja','30 m³/h do wywiewu z zamkniętymi D3. Transfer czysty, brak przepływu z garażu. Test dźwięku i bilansu 505/505, bez kabiny sauny 480/480.'),
 ('K13','WE','Projekt ochrony','Schemat jednokreskowy, zwarcia, selektywność, PE, GSU, rozdział neutralnych, RCD, SPD, obciążalność, spadki i warunki wyłączenia dla sieci i EPS.'),
 ('K14','WE / WS','W5, W6 i RA-Q10','Potwierdzić schemat z NIBE. Na EPS brak grzania oporowego również po restarcie i w trybie awaryjnym. Obwody oznaczone i odłączalne.'),
 ('K15','WE','Prefabrykacja','Rysunek aparatów i zacisków, zapas, straty cieplne, dostęp do baterii, opis rozłączników, próby producenta szafy i pomiary odbiorcze.'),
 ('K16','WE / SH','PG1 i PG2','Sprawdzić pracę ręczną bez sterownika. Pomiar luksów na stanowisku i pionowo przy szafach z obecnością człowieka.'),
 ('K17','SSWiN','W7 i alarm','Każda z ośmiu czujek zamyka W7 do 15 s. Z49, DI07/08, alarm niedomknięcia, odrębna syrena. Próba jednoczesna z baterii bez LAN.'),
 ('K18','SSWiN','Autonomia','Bilans rzeczywisty i co najmniej 12 h z akumulatora wg E13.2, potem alarm i zamknięcie W7. Oddzielny test bufora KD, sabotaży i awarii zasilaczy.'),
 ('K19','SSWiN / SH','DET, KD, PIR','Sprawdzić pamięć alarmu DET, STOP układu wentylacji, prawidłowe działanie rygla i rozdzielenie PIR06/PIR07.'),
 ('K20','IT','Tory i ochrona','Certyfikacja torów, opis obu końców, połączenia wyrównawcze, ochrona dziewięciu torów zewnętrznych. RSTP z odłączeniem uplinków po kolei.'),
 ('K21','IT','Kopie i odtworzenie','UPS z BP ≥60 min przy 300 W oraz ≥15 min w konfiguracji końcowej. Sprawdzić ładowanie i UPS-OK. Zamknąć NAS, odtworzyć plik i HA. NVR nagrywa bez NAS.'),
 ('K22','IT','Monitoring','Weryfikacja pola kamer w nocy, masek prywatności, braku ruchu kamer do Internetu, eksportu nagrania i rzeczywistej retencji.'),
 ('K23','IT / audio','Nagłośnienie','Polaryzacja, impedancja, tryb mono AU03 bez mostkowania. Niezależne próby stref i grupowania również po zaniku Internetu.'),
 ('K24','SH','L0 i L1','Odciąć HA, potem LAN. Sprawdzić przyciski, blokady napędów, światło, alarm, ogrzewanie, limit poboru i powrót zasilania bez samoczynnego otwarcia W7.'),
 ('K27','WE / SH','Awaria sterownika','Wyłączyć kolejno RPral/IO1, RPral/IO2 i R-AUT/IO1. Zapalić ręcznie hol, łazienkę, kuchnię i przejście przy schodach. Wgrać program do zapasowego boneIO i sprawdzić zamianę.'),
 ('K26','WS / WE','OC, TD i OD','Sprawdzić szczelność obu tac, próbę z właściwym medium, alarm oraz przerwę czujnika, osłonę pełną i odprowadzenie kontrolowane przy ściągniętym napięciu. Ocena IP w stanie pracy.'),
 ('K25','IT / WS','Ciepło','Obciążenie równoczesne, pomiar T/RH na wlocie i wylocie, zabrudzenie filtra, awaria AC-T, zrzut poza EPS, skropliny i alarm lokalny.')
]


def alarm():
    a=sat_budget()
    sheet('29 Autonomia','Rama SATEL   /   prąd i rezerwa',
          'Dozór 12 h według E13.2. T1 zakłada 80% pojemności nominalnej i dodatkowe 15 min w alarmie przy 2 A. Podane limity to suma dla pól nieobsadzonych poniżej. Pomierzyć rzeczywisty prąd i spadki oraz sprawdzić ładowanie i zadziałanie zabezpieczeń.',
          'Element|szt.|Got. mA/szt.|Maks. mA/szt.|Suma got. mA|Suma maks. mA|Podstawa|Do sprawdzenia',[30,8,17,17,19,19,27,54],
          [(t,n,l,h,l*n,h*n,SAT_URLS[i],'Praca bateryjna. Uwzględnić prąd płyty osobno, w szczególności do obliczeń akumulatora.' if i==0 else 'Według karty producenta. Zweryfikować wersję i funkcje.') for i,(t,n,l,h) in enumerate(a['items'])]+[
           ('Stałe razem',None,None,None,a['base'],a['max'],'T1','Bez obciążeń wymienionych poniżej.'),
           ('Limit całkowity',None,None,None,a['limit'],2000,'Założenie T1','17 Ah × 0,8 minus 0,5 Ah, podzielone na 12 h. Maks. 2 A na urządzenia, prąd ładowania osobno.'),
           ('Pozostaje w puli',None,None,None,a['available'],a['alarm'],'T1','Kryterium konserwatywne uwzględniające również pobór płyty. Sprawdzić zapas wymagany przez instalatora.'),
           ('Obudowa OMI-4',1,None,None,None,None,SAT_URLS[4],'Tylko centrala, 75 VA i 17 Ah, bez transformatora w kasecie ekspanderów.'),
           *[(k,n,g,m,n*g,n*m,'karta SATEL',w) for k,(n,g,m,w) in a['odbiory'].items()],
           ('Odbiory razem',None,None,None,a['dozor'],a['odb_alarm'],'P-294','W alarmie liczone obie syreny i po jednej czujce dymu i zalania.'),
           ('Interfejsy i linie',None,None,None,None,None,'T1','Kontakty, EOL, separacja, reset i przekazywanie sygnałów.'),
           ('W7 i KD',None,None,None,None,None,'Bufory pomocnicze','Obydwa niezależne od płyty, oddzielne obliczenia także dla napędu oraz rygla. Nadzór Z55.'),
           ('Decyzja o 17 Ah',None,None,None,None,None,'WSTRZYMAĆ','Przy przekroczeniu budżetu przenieść wybrane obwody na własny zasilacz buforowy i ponowić próbę z baterii.')])
    sheet('30 Kaseta','SATEL   /   rozmieszczenie w oddzielnej kasecie',
          'Obudowa niskoprądowa bez transformatora i baterii, +380…785. Wymiary zewnętrzne 330 × 405 × 110, luz do obrysu ≥15, pomiędzy płytkami ≥20. U w prawo, V w dół od lewego górnego rogu. Położenie do próby montażu z listwami, szyną i przewodami.',
          'Element|U|V|Szer.|Wys.|Z od|Z do|Przydział|Kontrola',[18,11,11,12,12,13,13,33,57],
          [(k,u,v,w,h,785-v-h,785-v,'1–4 przekaźniki' if k=='ORS' else 'C305 • Ethernet' if k=='ETHM' else 'Z%02d–Z%02d'%(9+int(k[1:])*8,16+int(k[1:])*8),
            'DIN 35, głębokość 58 mm plus szyna.' if k=='ORS' else 'Obrócony w rzucie. Sprawdzić taśmę, magistralę i RS-232 do centrali.' if k=='ETHM' else 'Przydział po identyfikacji. Zachować dostęp do zacisków i zapas przewodów.') for k,(u,v,w,h) in C['satel']['kaseta'].items()])

def electric():
    sheet('31 Pary COM','32×10 A   /   zaciski wspólne',
          'Wariant P-19. Jedno zasilanie na parę, ochrona do 10 A na COM lub mniejsza wg odbiornika. Bez wspólnych N za różnymi RCD. Rozdzielić 24 V, 230 V oraz różne źródła. Sprawdzić łączne prądy, wytrzymałość izolacji, oznakować i zapewnić jednoczesne odłączenie faz R-AUT IO1.',
          'Moduł|Para|Źródło COM|Potencjał|Pierwsze wyjście|Drugie wyjście|Wykonanie do sprawdzenia',
          [18,16,19,19,34,32,55],contacts(),color=DARK)
    lan=[]
    for group,ports in C['sw_din'].items():
        for i in range(1,17):
            t=ports[i-1] if i<=len(ports) else '—'
            vlan='—' if t=='—' else 'trunk' if t in ('C440','C441','UP-RA-A','UP-RA-B') else '30'
            lane={'C440':'C440','C441':'C441','UP-RA-A':'UP-RA A','UP-RA-B':'UP-RA B'}.get(t)
            goal=next((v[3] for v in PORTS if lane in v[:2]),'lokalnie' if t!='—' else '—')
            note=('Pozostaje rozłączony do próby ochrony przed pętlą.' if goal.startswith('B') else
                  'Przewód do RACK.' if lane else 'Modbus TCP menu 7.5.9, bez mostka na RTU.' if t=='C300' else
                  'Sterowanie przyciskiem SW1 z R-AUT IO1 także bez sieci.' if 'DIM' in t else 'Brak PoE, lokalny zasilacz w swojej sekcji.' if t!='—' else 'Wolne')
            lan.append((group,'B09' if group=='RG' else 'B12',i,t,vlan,goal,note))
    sheet('32 LAN DIN','Sieć technologiczna   /   dwa zarządzalne przełączniki DIN',
          '11 z 16 portów w każdej sekcji, 31,25% wolne. RA-DIM3 i 4 w tej samej szafie na przełączniku RG, sterowanie sprzętowe lokalne. Nadzór RSTP z dwoma uplinkami po próbie. Wymagań VLAN nie przenosić na niezarządzalny switch.',
          'Sekcja|Rząd|Port|Koniec|VLAN|Port RACK|Podłączenie lub warunek',[18,15,12,25,15,20,78],lan)
    sheet('33 Aparaty E14','Pozycje projektu bazowego w nowym układzie pól',
          'E14.1–3 rev2. Zestawienie nazw źródłowych. Nowe elementy T1 i ich miejsce w arkuszu 16. Parametry wyłączników pozostają do sprawdzenia przez WE. Numery pozycji z E14 nie określają kolejności zacisków.',
          'Źródło|Grupa|Pozycja|Aparat bazowy|Rząd T1|Uwaga',[19,16,15,37,18,80],panels(DIN))
    notes={'RG-Q01':'Zasilanie wewnętrzne, wymagane sprawdzenie stopniowania z 3×32 A.',
           'RG-Q02':'Sauna przez K-ZN1. Oddzielny tor N do RP1.',
           'RG-Q05':'Wyłącznie rezerwa. W6 bez napięcia i bez połączenia z pompą.',
           'RG-Q12':'Ogród wg E6 rev. L: oprawy i zasilacze 230 V z RG/IO1.',
           'RG-Q18':'Uzwojenie wtórne TR-NAW 24 V AC. DO07 i DO08 wolne.',
           'RG-Q31':'Zweryfikować wg DTR, EPS, prądu zwarcia i toru blokady grzałki.',
           'RG-Q35':'W20 tylko IT. Do 1,2 kW z ładowaniem.',
           'RG-Q36':'Przeliczyć SAT-AC z transformatorem 75 VA i ładowaniem.',
           'RG-Q38':'Gr1a,b oraz Gr3 i Gr4 razem, druga grupa Gr2a,b, przekaźniki pośrednie.',
           'RG-Q42':'Światło frontu i dojścia wg E6 rev. L, z RG/IO1.DO15–18.',
           'RA-Q01':'P4 • dodać J4 i Ku4. Trzy ściemniacze dwukanałowe.',
           'RA-Q02':'Usunąć Ku2, dodać PG2 ręcznie. Sprawdzić PN4 po zmianach.',
           'RA-Q03':'J3, Ku2, Ku3, Ku6. Sala techniczna zasila 24 V, bez 230 V w Ku2.',
           'RA-Q10':'Sprawdzić P1 i moduły chłodu z LS01.',
           'RA-Q11':'GN30 przez przekaźnik, GN31 zasilane stale.',
           'RA-Q25':'Okap jest pochłaniaczem, bez stycznika K-OK (P-324).',
           'RA-Q24':'Tylko GN24. Scenariusz PT02 3,2 kW. GN25 na RA-Q29.'}
    from_rev2=[(*list(r.values())[:7],float(r['P [kW]'].replace(',','.')),notes.get(r['Obwód'],'Sprawdzić odbiorniki, przewody i pomiary.')) for r in OBWODY if r['Obwód'].startswith(('RA-','RG-'))]
    sheet('34 RG i RA','Pełny wykaz obwodów wyjściowych obu sekcji wg rev2 z uwagami',
          'Obwody.csv rev2 z dopisanym RA-Q29 i osobnymi T1. Nie sumować mocy rozdzielnic z obwodami za WLZ ani źródeł i rezerw z odbiornikami. N w kolumnie szyna to domena sieciowa. Zmiany po uzgodnieniu branżowym.',
          'Obwód|Szyna|Faza|Odbiór bazowy|Zabezp.|RCD / grupa|Kabel|kW|Uwaga T1',
          [17,11,12,44,19,28,21,10,49],from_rev2+[
              ('RA-Q29','N','WE','GN25 + GN81','B16 wg PT02','RCBO do WE','C098, C466',2.8,'Półwysep 1.11, 3×2,5 mm² wg próby PT02, przeliczyć pełną trasę.'),
              *((k,v['Szyna'],v['Faza'],v['Odbiór'],v['Zabezp.'],v['RCD / grupa'],v['Kabel'],float(v['P [kW]'].replace(',','.')),'Nowy obwód, '+v['zmiana']+'.') for k,v in yaml.safe_load((B/'instalacje/elektryka_sh.yaml').read_text('utf8'))['obwody_nowe'].items() if k.startswith(('RG-','RA-'))),
              ('T1-QT','N','WE','AC-T całoroczne','DTR','WE','T1-03',None,'Moc elektryczna po wyborze urządzenia.'),
              ('T1-QA','N','WE','PDU2 wzmacniacze','WE','WE','T1-02',None,'Trzy strefy, zmierzyć udar przy jednoczesnym włączeniu.'),
              ('T1-KD','N + bufor','WE','Kontrola dostępu','WE','WE','T1-11',None,'Osobny obwód i bufor KD do oceny względem RG-Q41. Bez dublowania zasilania FT.')])
    lines=led_budget()
    w=sum(v[3] for v in lines)
    sheet('35 Zasilanie LED','LZ2   /   zasilanie taśm z R-AUT',
          f'24 V. Użyto ρ = 0,0185 Ω·mm²/m, obie żyły i pełne obciążenie. {w} W, zapas {100*(150-w)/150:.1f}% ze 150 W przed poborem sterowników i redukcją mocy. Powyżej 12 m sprawdzić D2 i zatwierdzić trasę lub przyjąć wzmacniacz oraz zasilanie lokalne.',
          'Odbiornik|Kanał|Kabel|W|A|m|mm²|ΔU V|ΔU %|Źródło',[19,31,20,13,12,12,13,16,16,46],lines)
    sheet('36 Podstawy IE','Źródła i ograniczenia',
          'Dokumenty odniesienia do wariantu T1. Wiążąca będzie DTR kupowanej rewizji, odczyt oznaczeń urządzenia i projekt zatwierdzony przez WE.',
          'Temat|Zastosowanie|Sprawdzić|Odsyłacz',[30,57,79,22],[
              ('boneIO ESP 32×10 A','Pary wspólnego COM, tab. 31.','Zabezpieczenia i ograniczenia dla rzeczywistego rodzaju obciążenia.','https://boneio.eu/pl/docs/esp/products/esp_32_10/hardware-installation'),
              ('boneIO ESP','L1 i L2 w IO1 R-AUT wyłącznie na oddzielnych parach.','Potwierdzić wariant sprzętowy i warunki izolacji, w razie braku potwierdzenia pośredniczyć wszystkie sygnały i ponownie przeliczyć M.','https://cdn.boneio.eu/manuals/esp32_cover_cover_mix_EN.pdf#page=6'),
              ('Dimmer LED gen2','Sterowanie 24 V, lokalne wpusty PWM.','Separować zasilacze lokalne LZ-J/S od LZ2 przez odpowiednie izolowane interfejsy przy odbiorach. Sprawdzić sumy grup i wyjść.','https://boneio.eu/pl/docs/esp/products/dimmer/gen2/hardware_installation'),
              ('Pro Dimmer 2PM','Trzy moduły 230 V. SW1 i SW2 jako wejścia łącznika.','Sprawdzić minimalną moc, zgodność źródeł, kalibrację, ograniczenie przy montażu obok siebie.','https://kb.shelly.cloud/knowledge-base/shelly-pro-dimmer-2pm'),
              ('AS400','Styk UPS-OK na RG/IO2.DI06.','Dopasowanie sygnału, zanik i współpraca z obsługą NAS.','https://powerwalker.com/product/10120515/'),
              ('VFI 2000 CRM LCD','Zewnętrzna bateria 10134014, jedna sztuka.','Krzywa dla dwóch punktów, czas ładowania i próba pod obciążeniem.','https://powerwalker.com/product-backup-time/')])

def finish():
    sheet('28 Odbiór','Protokół prób do wypełnienia',
          'Wszystkie pozycje są otwarte. Tabela nie poświadcza przeprowadzenia próby. Dołączyć pomiary i protokoły branżowe.',
          'ID|Branża|Próba / uzgodnienie|Kryterium|Wynik|Data|Protokół',[10,17,29,79,16,15,19],
          [(*r,None,None,None) for r in sorted(CHECKS)],color=ORANGE)
    alarm()
    electric()
    index=sheet('00 Spis','Pomieszczenie techniczne   /   obliczenia i koordynacja',
          'Kliknij nazwę arkusza. Dane są migawką obliczeń T1, wartości liczbowe bez aktywnych formuł. Aktualizacja z bazy domu przez skrypty technika_t1.py, bilans_t1.py i zestawienia_t1.py.',
          'Arkusz|Zakres|Pozycje|Podstawa i ograniczenia',[26,53,13,94],source_links,color=DARK)
    for i,(name,*_) in enumerate(source_links,5):index.cell(i,1).hyperlink=Hyperlink(ref=f'A{i}',location=f"'{name}'!A1")
    BOOK.active=0
    BOOK.save(PATH)
    check=xl.load_workbook(PATH)
    assert len(check.sheetnames)==37
    assert check['23 Przewody'].max_row>100
    assert check['27 Produkty'].max_row>=19
    assert all(v.freeze_panes=='B5' and v.auto_filter.ref for v in check)
    assert not any(c.data_type in ('e','f') for v in check for row in v for c in row)
    print(PATH.name,len(check.sheetnames),sum(v.max_row-4 for v in check))
    check.close()


if __name__=='__main__':
    if spatial():raise ValueError(spatial())
    print(verify())
    common()
    sanitary()
    smart()
    cabling()
    controls()
    energy()
    finish()
