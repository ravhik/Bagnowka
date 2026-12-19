"""Odświeżane także z pt2/scal_dom.py, bez zależności od katalogu archiwum."""
import json,yaml
from dane_pd10 import ROOT, IS, POD, DIR, OUT, scal

def tabela(kol,wiersze):
    return '\n'.join(['| '+' | '.join(str(v).replace('|','/').replace('\n',' ') for v in r)+' |'
                      for r in [kol,['---']*len(kol),*wiersze]])+'\n'

def odswiez():
    y,pokoje=scal(yaml.safe_load((ROOT/'Srodowisko/dane/poddasze_PD09.yaml').read_text('utf8')))
    inst=json.loads((IS/'inst.json').read_text('utf8'))
    co=json.loads((IS/'podlogowka.json').read_text('utf8'))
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
        s+=tabela(['ID','PD09 XYZ','PD10 XYZ','Powód'],[[k,a['bylo_PD09'],a['xyz'],a['cel']] for k,a in p['punkty'].items() if 'cel' in a])
        s+='\n## Oświetlenie podstawowe i lustro\n\n'
        s+=tabela(['ID','lm','W','Barwa','Ra','IP'],[[k,*a['oprawa']] for k,a in p['punkty'].items() if 'oprawa' in a])
        s+='\n## Sanitarne\n\n'+p['projekt']['koordynacja']+'\n\n'
        if p['wentylacja']:
            s+=tabela(['Terminal','PW XY','PD10 XY','m³/h','Przewody'],[[k,a['xy'],v,a['q'],str(a['rury'])+' × '+a['typ']] for k,v in p['wentylacja'].items() for a in inst['vent'] if a['pom']==k[2:]])
        s+='\nParametry odniesienia CO-02. Po zmianie geometrii pól wymagane obliczenia cieplne i hydrauliczne.\n\n'
        s+=tabela(['Pętla','Strefa PW','Rodzaj','Rozstaw mm','PW m','PW W','PW l/h','Chłodzenie'],[[a['id'],a['zone'],a['kind'],round(a['T']*1000),a['L'],a['Q'],a['flow'],'tak' if a['cool'] else 'nie'] for a in co['loops'] if a['room']==kod])
        if i in (1,7):s+='\nTS11 w rev2 jest pomiarowy. Podział CO03.01 i .14 oraz sterowanie LS03 wymagają uzgodnienia, szczególnie wykluczenie .14 z chłodzenia.\n'
        if i==3:s+='\nWanna W1, WC3, U3 i N2 do KS1. Zsyp WK-01 Ø300 w osi 11920 / −6760 zgodnej z 1.03. Rozdzielić od rur i przepustów. Nie uruchamiać sauny z HA.\n'
        (DIR[i]/'03_instalacje/wyciag_instalacji.md').write_text(s,'utf8')
    print(f"PD10 • {len(pokoje)} pokoi i {len(y['osie'])} punktów")
if __name__=='__main__':odswiez()
