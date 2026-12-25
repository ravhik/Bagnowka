"""Zestawienie dla inwestora i prefabrykatora na podstawie E14, wykazu kabli i danych G3."""
from collections import Counter
import csv
from garaz_g3 import TECH, SOURCE, CONFIG, audit_sources, budget


def build():
    audit_sources()
    rows,loads,cables,power=budget()
    with (SOURCE/'Zestawienia/Obwody.csv').open(encoding='utf-8-sig') as source:
        counts=Counter(r['Obwód'].split('-')[0] for r in csv.DictReader(source,delimiter=';'))
    result=[]
    add=result.append
    add(f"""# 1.14 i 1.15 • dobór miejsca na rozdzielnicę i sieć • G3

**Wariant do uzgodnienia Q-K3.** Zestawienie powstaje z danych pokoju 1.14 i rewizji 2 projektu wykonawczego. Wymiary w mm podano jako szerokość × głębokość × wysokość. Widok i rzut zawiera [F-1.14](F-1.14_G3.pdf).

## Dlaczego jedna obudowa

W G2 sprawdzano dostawienie do R-AUT dwóch kolejnych szaf szerokości 1000 i 750. Rozwiązanie E15.2 zwalnia miejsce R-AUT na zachodniej ścianie SZ9. W jego miejsce proponuję głębszą RG 1100 × 500 × 2200 z dostępem od wschodu. W garażu zostają falownik, bateria i ładowanie. Miejsce na rozłączanie i ochronę przy urządzeniach ustali projektant elektryki. Przeniesienie RG nie przesądza o braku lokalnego osprzętu PV.

Wykaz Obwody.csv obejmuje {counts['RG']} pozycje RG oraz {counts['RA']} pozycji RA. Wliczono zasilania sekcji. Liczbę modułów wyprowadzono z miejsc zajętych na E14.1–3, ponieważ jedna pozycja wykazu może wymagać kilku aparatów. RG-E, RG-A oraz R-AUT nadal są logicznie rozdzielone. RPral i RP1 pozostają w swoich pomieszczeniach. Zachować pracę lokalną bez HA, podział sekcji, przegrody i rozdzielenie obwodów wg projektu branżowego.

| Zasób | Zajęte z rezerwą celową | Pojemność | Wolne | Udział wolny |
|---|---:|---:|---:|---:|""")
    for k,(a,b) in loads.items():
        add(f'| {k} | {a} | {b} | {b-a} | {100*(b-a)/b:.2f} % |'.replace('.',','))
    add("""
## Rozdzielnica główna

Źródłowe rzędy 24M mają oznaczenia E (RG-E, 157M), A (RG-A, 63M) i R (R-AUT, 127M). G3 zachowuje R1, pominięty w skróconym bilansie 25 rzędów E15.2. Proponowane połączenie wybranych grup w jednym rzędzie nie dzieli grup RCD. W A07 pozostaje rezerwa celowa 8M na W9. Samo przygotowanie W9 nie obejmuje montażu aparatury.

Dodatkowe 37M obejmuje PWM1–3 ogrodu po 7M według SH-BONEIO-PWM, założone 8M na ZAS-G1, 4M na ochronę i 4M na DIM3 oraz opcjonalny DIM4. Przyjęto szerokości ściemniaczy jak w R9. DIM2 ma oba wyjścia zajęte. Proponuję przenieść S2 na DIM4 po zatwierdzeniu zmian sterowania. Do tego czasu rezerwa kanałów DIM2 wynosi 0%. Adresacji nie zmieniono.

| Pole | Źródło / dodatek | Funkcja | Zajęte M | Wolne M |
|---|---|---|---:|---:|""")
    for label,ids,desc,n in rows:
        add(f'| {label} | {ids} | {desc} | {n} | {24-n} |')
    add("""
Przy 384M i wymaganiu 30% wolnych potrzeba co najmniej 549 miejsc. Dwa pola po 12 rzędów dałyby 576M, lecz dla obecnego podziału grup i dodatków wybrano 2 × 13 × 24. W każdym rzędzie pozostaje co najmniej 20% według rev2. Rezerwa 30% odnosi się do całej RG.

**Warunek prefabrykacji.** Przy skoku 125 na rząd pozostaje 575 wysokości brutto na cokół z GSU, listwy, kanały i osprzęt poza szynami. Dwa rzędy urządzeń ze złączami o wysokości 123 zostawiłyby tylko 2 luzu. Wymagany warsztatowy rysunek zmiennego rozstawu, separacji, akumulatorów DC-UPS, przewodów i wentylacji. Potwierdzić rzeczywiste szerokości, straty ciepła oraz dostawę szafy w częściach przez D3. Przed zamówieniem sprawdzić [boneIO ESP 32×10 A](https://boneio.eu/pl/docs/esp/products/esp_32_10/overview) i generację PWM z katalogu domu.

## Szafa 19″

Punkt wyjścia E13.1 to 15 z 22U. Po uwzględnieniu dodatkowych paneli, NAS, organizacji kabli i baterii potrzeba 22U. Przy 30% wolnych minimum wynosi 32U. Projektowy korpus 600 × 600 × 1600 na cokole 400. Wentylacja dachowa poza szynami. Do potwierdzenia użytkowa głębokość, dojście do tylnej listwy, wtyki, promienie gięcia, nośność, serwis baterii, temperatura i wilgotność. Preferowane krótkie urządzenia z obsługą od frontu. Głębokość 800 wymagałaby przebudowy dojścia do P04.

| Jednostki od dołu | Liczba U | Urządzenie |
|---|---:|---|""")
    for u,n,t in CONFIG['rack_u'][::-1]:
        name=f'U{u:02}'+(f'–{u+n-1:02}' if n>1 else '')
        add(f'| {name} | {n} | {t} |')
    add(f"""
Wolne U06, U14–18 i U29–32. Wentylator zajmujący dodatkowe 1U obniżyłby zapas poniżej 30%. Sprawdzić głębokość UPS 2 kVA, liczbę dysków NVR, czas podtrzymania oraz straty ciepła. Do czasu wyboru modeli są to limity miejsca.

### Porty i zasilanie

Wykaz Kable.csv zawiera 45 torów Cat.6 od RACK. Doliczono rezerwę WD1 z bazy punktów. Dla 46 torów i 30% wolnych potrzeba 66 portów, czyli trzech paneli 24-portowych. Poniżej zaproponowano numerację w kolejności wykazu, bez zmian identyfikatorów źródłowych.

SW-A obejmuje 20 urządzeń z założonym PoE oraz cztery uplinki. SW-B obejmuje 20 pozostałych torów, cztery uplinki i dziewięć połączeń lokalnych (router, HA, NVR, NAS, UPS, trzy audio, serwis). Po dwie linie z RG, RPral i RP1 ujęto w panelach. Dwa uplinki sekcji RA w 1.14 przyjęto lokalnie poza panelem. Łącze między switchami wymaga niezależnych gniazd SFP. Tory rezerwowe W9 i WD1 pozostają nieaktywne. Typ interfejsu urządzenia, PoE, VLAN, RSTP i zabezpieczenia zewnętrzne potwierdzić przed krosowaniem.

| Odbiornik | Liczba | Założenie W/szt. | Razem W |
|---|---:|---:|---:|""")
    for k,(q,w) in CONFIG['poe_zalozenia_W'].items():
        add(f'| {k} | {q} | {w} | {q*w} |')
    add(f"""
Suma wynosi {power} W. Z narzutem 25% potrzeba {power*5//4} W. Wstępny wybór to switch PoE+ 480 W. Zweryfikować klasy zasilania, rozruch i obciążenie UPS.

| Panel | Kabel | Cel |
|---|---|---|""")
    for i,(tag,to) in enumerate(cables,1):
        add(f'| PP{i:02} | {tag} | {to} |')
    add('| PP47–72 | — | wolne |')
    (TECH.parents[2]/'Srodowisko/_build/Bilans_G3.md').write_text('\n'.join(result)+'\n','utf8')


if __name__=='__main__':
    build()
