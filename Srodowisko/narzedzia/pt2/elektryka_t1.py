"""Ręczna weryfikacja projektowa T1 wsparta odczytem tabel rev2. Bez nastaw wykonawczych."""
import csv
import re
from technika_t1 import C, SOURCE, CONFIG
import pymupdf

# P-267: jedyny przydział po likwidacji RG/IO3. Pary COM nie łączą 24 V AC (TR-NAW) z 24 V DC.
IO3={('RG/IO3',f'DO{i:02d}'):('RG/IO2',f'DO{i+10}') for i in range(1,7)}
IO3.update({('RG/IO3','DO09'):('RG/IO1','DO03'),('RG/IO3','DO10'):('RG/IO1','DO04'),('RG/IO3','DI01'):('RG/IO1','DI10')})

def channels():
    rows=[]
    io=list(csv.DictReader((SOURCE/'Zestawienia/Przydzial_IO.csv').read_text('utf-8-sig').splitlines(),delimiter=';'))
    changes={
        ('R-AUT/IO1','DO02'):None,('R-AUT/IO1','DO08'):'DIM4.SW1 (S2)',
        ('RG/IO1','DO01'):'Gr1a + Gr1b + Gr3 + Gr4, sprawdzić prąd załączenia',
        ('RG/IO1','DO03'):None,('RG/IO1','DO04'):None,('RG/IO1','DO06'):None,
        ('RG/IO1','DO05'):'zasilanie LZ ogrodu wg E6',('RG/IO3','DO07'):None,('RG/IO3','DO08'):None,
        ('R-AUT/IO2','DI06'):'DC-UPS 24 V R-AUT, styk zbiorczy',
        ('RG/IO2','DI06'):'UPS-OK W20, PowerWalker przez AS400, T1-15',
        ('RG/IO2','DO03'):'EVU z osobnego styku T1-07',('RG/IO2','DO04'):'SG-A, para C418',
        ('RG/IO2','DO05'):'SG-B, para C418',('RG/IO3','DO09'):'DOL przez separację',
        ('R-AUT/IO1','DI09'):'CZ4 i KL-Sp równolegle',('R-AUT/IO1','DI05'):'KL25.1 i KL26.1, również RA PWM1',
        ('R-AUT/IO1','DI06'):'KL26.2, również RA PWM1 przez odseparowany styk',
        ('R-AUT/IO2','DO09'):'GN30 poprzez stopień dopasowany do zabezpieczenia',
    }
    for r in io:
        mod=r['Moduł']
        if not mod.startswith(('R-AUT/IO','RG/IO')):continue
        for line in r['Przydział'].split('; '):
            ch,txt=line.split(' ',1)
            key=mod,ch
            if key in IO3:                      # P-267: moduł RG/IO3 zlikwidowany w T1B
                rows.append([*IO3[key],changes.get(key) or txt,'P-267, dawniej RG/IO3.'+ch])
                continue
            if key in changes:
                if changes[key]:rows.append([mod,ch,changes[key],'T1 / PT02 / E6'])
            else:rows.append([mod,ch,txt,'rev2'])
    rows.extend([['RG/IO2','DI08','DC-UPS 24 V RG-A, styk zbiorczy','T1 wewnątrz sekcji'],
                 ['R-AUT/IO2','DI09','Alarm tacy OC, nad W5','T1-14a • odseparowany styk'],
                 ['R-AUT/IO2','DI10','Alarm tacy TD, przy SOL','T1-14b • odseparowany styk'],
                 ['R-AUT/IO1','DO12','DIM3.SW1 (J4)','T1, dwuklik KL10.1 wg P-158'],
                 ['R-AUT/IO1','DO13','Ku4','PT02'],['R-AUT/IO1','DI13','Stan KN-1.11','PT02'],
                 ['R-AUT/IO1','DI14','KL25.4 wietrzenie','P-231'],['R-AUT/IO1','DI15','KL25.2, ściemnianie J1','P-231'],['R-AUT/IO1','DO15','Wietrzenie HV02, przekaźnik 24 V, C483','P-231'],
                 *[['R-AUT/IO1',f'DO{16+i}',f'Podłogówka LS01.Z{i}, siłowniki 24 V','P-283'] for i in range(1,6)],
                 ['R-AUT/IO2','DI11','KL25.3 osłony jadalni','P-231'],['R-AUT/IO2','DI12','KT09 z INT-ORS, blokada N7','P-231'],
                 ['R-AUT/IO2','DO10','GN84 przez przekaźnik 16 A','P-216'],['R-AUT/IO2','DO11','GN85 przez przekaźnik 16 A','P-216']])
    for name,d in C['pwm_t1'].items():
        for i,k in enumerate(d['kanaly'],1):rows.append([name,'CH%d'%i,k,'T1 do uzgodnienia z 1.09–11'])
        for i,k in d['wejscia'].items():rows.append([name,'IN%d'%i,k,'T1, funkcje lokalne'])
    for name,(pt,ch,do) in C['przydzial_t1'].items():
        rows.append([name,ch,pt+' • '+do+' → SW1','T1, na każdym DIM O2 wolne'])
    for i,groups in enumerate([['LB','LW','DOJ','DRF','ELW'],['PG1 teren','PG2 teren','EL','GIR'],['DRO','TRA','SZK']],1):
        for j,key in enumerate(groups,1):rows.append([f'RG/PWM{i}',f'CH{j}',key,'E6, sprawdzić adres w modelu ogrodu'])
    for i in range(1,5):rows.append(['RG/PWM2','IN%d'%i,'KL-T.%d'%i,'E6'])
    if len(rows)!=len(set(tuple(r[:2]) for r in rows)):raise ValueError("zdublowany kanał")
    return sorted(rows)


def contacts(rows=None):
    """Każdy z 16 wspólnych COM ma tylko jedno źródło. Ścieżki wykonawcze są rozdzielone."""
    io = {(mod,int(ch[2:])):txt for mod,ch,txt,_ in (channels() if rows is None else rows)
           if ch.startswith('DO')}
    occupied=set()
    out=[]
    ref={
        'R-AUT/IO1': {1:('RA-Q02','L2 • B10 / RA2','Ku1. Drugi styk tej pary wyłączony po przeniesieniu Ku2 na PWM.'),
                      3:('RA-Q02','L2 • B10 / RA2','Śluza i spiżarnia. Sprawdzić udar zasilaczy LED.'),
                      5:('RA-Q02','L2 • B10 / RA2','PG1 i Sp2. PG2 ręcznie z tego samego obwodu, poza IO.'),
                      7:('RA-Q01','L1 • B10 / RA1','SW1 z tej samej fazy co L danego Shelly. Potwierdzić wersję 2PM.'),
                      9:('RA-Q01','L1 • B10 / RA1','DIM2.SW1 i LZ-S. Potwierdzić prąd załączenia LZ-S.'),
                      11:('RA-Q01','L1 • B10 / RA1','LZ-J i DIM3.SW1. Do DIM3.SW1 równolegle przycisk RĘKA. Potwierdzić prąd załączenia LZ-J.'),
                      13:('RA-Q01','L1 • B10 / RA1','Ku4, równolegle łącznik RĘKA. Sprawdzić rzeczywistą fazę RA1.'),
                      15:('PS24-RA','24 V DC','Przekaźnik pośredni wietrzenia, styk bez napięcia do Option Box HV02 (C483, P-231).'),
                      **{i:('Zasilacz LS01','24 V DC','Siłowniki NO stref LS01, C297-S. Osobne źródło, nie łączyć z PS24-RA.') for i in (17,19,21)}},
        'R-AUT/IO2':{**{i:('PS24-RA','24 V DC','Sterowanie K-N%d. RA-Q06 poprzez blokadę sprzętową i ograniczenie czasu. Odwrócenie po zatrzymaniu.'%(5+i//2)) for i in [1,3,5,7]},
                     9:('PS24-RA','24 V DC','Przekaźniki do GN30 z RA-Q11 i GN84 z RA-Q05. GN31 stale, bez przekaźnika.'),
                     11:('PS24-RA','24 V DC','Przekaźnik do GN85 z RA-Q05, lampki świąteczne.')},
        'RG/IO1':{1:('PS24-RG','24 V DC','K-Gr1 i K-Gr2 przełączają RG-Q38. Sprawdzić prądy udarowe.'),
                  3:('PS24-RG','24 V DC','Dwa oddzielne styki DOL oraz DZ-P. Bez obcego zasilania na IO.'),
                  5:('PS24-RG','24 V DC','K-OG załącza LZ poza domem z RG-Q12. PWM według E6.'),
                  7:('PS24-RG','24 V DC','Oddzielne styczniki. ŚW z RG-Q13, RS-D2 z RG-Q17. Różne RCD.'),
                  9:('PS24-RG','24 V DC','Dwa niezależne styki impulsowe, bez potencjału zewnętrznego na COM.'),
                  11:('PS24-RG','24 V DC','Impuls do kontrolera KD. Zasilanie zamka z bufora.')},
        'RG/IO2':{1:('PS24-RG','24 V DC','Zrzut bezpieczny przy awarii. AGR wyłącznie przez osobny interfejs.'),
                  3:('PS24-RG','24 V DC','Dwa izolowane styki B12. EVU i SG-A osobno.'),
                  5:('PS24-RG','24 V DC','SG-B na B12 i osobny izolowany W8-EN, DLB niezależne.'),
                  7:('PS24-RG','24 V DC','Sterowanie K-ZN1 oraz K-ZN2. W6 pozostaje odłączone.'),
                  9:('PS24-RG','24 V DC','Rezerwa K-ZN3. Cewka lub przekaźnik wg aparatu.'),
                  **{i:('TR-NAW','24 V AC','Zabezpieczenie wtórne. Oddzielić od 24 V DC. Potwierdzić prąd cewek i styków.') for i in [11,13,15]}}
    }
    for mod,groups in ref.items():
        for i in range(1,33,2):
            lines=[(mod,i),(mod,i+1)]
            used=set(lines)&io.keys()
            if bool(used)!=(i in groups):raise ValueError('COM / brak dyspozycji '+mod+' '+str(i))
            src,volts,detail=groups.get(i,('—','—','Zacisk wolny, bez zasilania.'))
            occupied.update(used)
            out.append((mod, f'DO{i:02d} / {i+1:02d}',src,volts,*(io.get(k,'—') for k in lines),detail))
    if occupied!=io.keys():raise ValueError('COM poza zakresem')
    for nr in range(5,9):
        j=1+2*(nr-5)
        if any(io.get(('R-AUT/IO2',i))!=f'N{nr} {typ}' for i,typ in [(j,'ZAŁ'),(j+1,'KIER')]):
            raise ValueError('para napędu')
    if not all(name in io.get(('R-AUT/IO1',int(ctl[-2:])), '') for name,(_,_,ctl) in C['przydzial_t1'].items()
               for name in [name.split('/')[1]]):
        raise ValueError('wyzwolenie DIM')
    return out


def panels(din):
    """Odtworzenie etykiet E14.1–3 wraz z kontrolą zgłoszonych szerokości grup."""
    refs={k:tag for tag,groups,*_ in din for k in groups.split() if k!='T1'}
    rows=[]
    for i,code in enumerate('EAR',1):
        widths=CONFIG['rev2'][code]
        with pymupdf.open(next((SOURCE/'PDF').glob(f'E14-{i}*'))) as docs:
            original=docs[0].get_text().split('Rząd ')[1:]
        if len(original)<len(widths):raise ValueError('brak rzędu E14')
        for n,(block,width) in enumerate(zip(original,widths),1):
            key=code+str(n)
            m=re.search(r'rezerwa (\d+) mod',block)
            if not m or 24-int(m[1])!=width:raise ValueError('zmiana E14 '+key)
            linked=re.findall(r'(?m)^(\d+\.\d+)\n([^\n]+)',block[:m.start()])
            if not linked:raise ValueError('E14 brak pozycji '+key)
            for order,desc in linked:
                tag=refs[key]
                notice='Zweryfikować wymiar, obciążenie i opis przed prefabrykacją.'
                if code=='E' and n==4:notice='W5, RCD i C16 wg rev2 do ponownego doboru. WLZ skoordynować z EPS.'
                if code=='E' and n==7:notice='W6 odłączone. W9 jest rezerwą celową.'
                if key=='R12' and 'SW-DIN' in desc:tag,notice='B12','Przeniesiono z B07. Zwiększenie do 6 M.'
                if key=='A3' and 'SW-DIN' in desc:notice='Zwiększenie do 6 M.'
                if desc.startswith('M-IO'):notice='P-19 • 32×10 A, 12 M. Patrz wspólne zaciski COM.'
                if 'SPD-ETH' in desc:notice='Uzgodnić koordynację i liczbę zabezpieczeń ze stroną RACK.'
                rows.append((f'E14.{i}',key,order,desc,tag,notice))
    if len(set((a,c) for a,b,c,*_ in rows))!=len(rows):raise ValueError('identyfikator E14')
    return rows


def led_budget():
    names={'J3':(34,16,4,'C350'),'Ku2':(28,15,2.5,'C088'),
           'Ku3a':(15,15,2.5,'C089a'),'Ku3b':(15,15,2.5,'C089b'),'Ku6':(12,15,2.5,'C461')}
    out=[]
    for k,(w,m,s,cable) in names.items():
        addr=[f'{p} CH{q}' for p,v in C['pwm_t1'].items() for q,name in enumerate(v['kanaly'],1) if name==k]
        if len(addr)!=1:raise ValueError('PWM '+k)
        current=w/24
        drop=2*.0185*m*current/s
        if drop>.03*24:raise ValueError('spadek LED '+k)
        out.append((k,addr[0],cable,w,current,m,s,drop,drop/24*100,'PT02 • ΔU' if k in ('J3','Ku2') else 'Założenie mocy i trasy T1'))
    if sum(r[3] for r in out)>150*.7:raise ValueError('LZ2')
    return out
