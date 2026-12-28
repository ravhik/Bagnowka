"""Odświeżane także z pt2/scal_dom.py, bez zależności od katalogu archiwum."""
import json,yaml
from dane_pd10 import ROOT, IS, POD, DIR, OUT, scal

def tabela(kol,wiersze):
    return '\n'.join(['| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in r)+' |'
                      for r in [kol,['---']*len(kol),*wiersze]])+'\n'

def odswiez():
    import sys
    sys.path.insert(0,str(ROOT/'Srodowisko/narzedzia/pt2'))
    import podlogowka_dom
    PO=podlogowka_dom.model(1)
    r,gdzie,moc=PO.obliczenia(),PO.petle(),PO.moc_skuteczna()
    y,pokoje=scal(yaml.safe_load((ROOT/'Srodowisko/dane/poddasze_PD09.yaml').read_text('utf8')))
    inst=json.loads((IS/'inst.json').read_text('utf8'))
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'Pokoje_PD10.json').write_text(json.dumps(pokoje,indent=2,ensure_ascii=False),'utf8')
    for i,p in pokoje.items():
        kod=p['pomieszczenie']
        s=f"# {kod}  /  {p['nazwa']}  /  PD10\n\n"
        s+='Wygenerowano z danych pokoju i PW IS. Propozycja do uzgodnień. X/Y w mm od osi 1/A, H od posadzki +3,23. Wysokości ujemne dotyczą warstw podłogi. Długości i kable z rev2/PD09 wymagają aktualnego pomiaru. Wspólne oznaczenia trasy przy reflektorach oznaczają jedno zasilanie szyny.\n\n'
        s+='## Elektryka, automatyka i teletechnika\n\n'+p['projekt']['sterowanie']+'\n\n'
        s+=tabela(['ID','X','Y','H','Obwód','Sterowanie','Kabel','Typ','Baza m','Funkcja'],
                  [[k,*a['xyz'],a['obwod'],a['ster'],*a['kabel'],a['funkcja']] for k,a in p['punkty'].items()])
        s+='\n## Zmiany położenia wobec PD09\n\n'
        s+=tabela(['ID','PD09 XYZ','PD10 XYZ','Powód'],[[k,a.get('bylo_PD09','nowy'),a['xyz'],a['cel']] for k,a in p['punkty'].items() if 'cel' in a])
        s+='\n## Oświetlenie podstawowe i lustro\n\n'
        s+=tabela(['ID','lm','W','Barwa','Ra','IP'],[[k,*a['oprawa']] for k,a in p['punkty'].items() if 'oprawa' in a])
        s+='\n## Ogrzewanie podłogowe\n\nObowiązuje arkusz CO-'+kod+'. Wartości z tego samego modelu.\n\n'
        s+=tabela(['Pętla','T mm','Długość m','Przepływ l/min','ΔT K','Δp kPa','Moc pola W'],[[n,a['T'],round(a['L'],1),round(a['lpm'],2),a['sig'],round(a['dp'],1),round(a['moc'])] for n,a in r.items() if kod in gdzie[n]['pom']])
        s+=f'\nMoc całej posadzki z dojściami {moc[kod][1]:.0f} W, straty pokoju {moc[kod][0]:.0f} W.\n'
        s+='\n## Woda, kanalizacja i wentylacja PD11\n\n[Arkusze](../../Instalacje_PD11.pdf) · [Osie i podejścia](../../Obliczenia_PD11.xlsx). Warianty urządzeń wymagają uzgodnienia.\n'
        if i==3:s+='\nPowietrze (P-237): N-SA 25 i W-SA 30 m³/h, łazienka 75 m³/h; tabela podaje wartości PW. Wpust WP3 przy kabinie X 9990, Y −6700, DN50 (P-236). W-SA X 9550, Y −8145, H315. TP06 na X 10480, Y −6660. Bez grzejnika, W14 to samo gniazdo (P-265).\n'
        if i==6:s+='\nBez rur, kotew i zwykłej wylewki nad Poz-0.1.\n'
        if i==7:s+='\nSzafa RP1 natynkowa na ścianie SP08 w strychu (P-251), kable wchodzą od góry, trasy IS-15 (P-253), IS-08.\n'
        if i==7:s+='\nCO03 obsługiwany od strony strychu, IS-08. Centrala, skrzynki i kanały IS-12, serwis i zabudowa IS-14.\n'
        s+='\n'+p['projekt']['koordynacja']+'\n\n'
        if p['wentylacja']:
            s+=tabela(['Terminal','PW XY','PD10 XY','m³/h','Przewody'],[[k,a['xy'],v,a['q'],str(a['rury'])+' × '+a['typ']] for k,v in p['wentylacja'].items() for a in inst['vent'] if a['pom']==k[2:]])
        if i in (1,7):s+='\nTS11 steruje strefą Z6 holu (CO03.01), TS18 strefą Z7 strychu (CO03.14) bez chłodzenia (P-246). Strefami steruje RP1/IO2.DO17–23, wolne DO24 (P-283).\n'
        if i==3:s+='\nWanna W1, WC3, U3 i N2 do KS1. U3, WC3 i podejście wody W1 za ścianką kolankową (P-253, P-265). Zsyp WK-01 Ø300 w osi 11920 / −6760 zgodnej z 1.03. Rozdzielić od rur i przepustów. Nie uruchamiać sauny z HA.\n'
        (DIR[i]/'03_instalacje/wyciag_instalacji.md').write_text(s,'utf8')
    print(f"PD10 • {len(pokoje)} pokoi i {len(y['osie'])} punktów")
if __name__=='__main__':odswiez()
