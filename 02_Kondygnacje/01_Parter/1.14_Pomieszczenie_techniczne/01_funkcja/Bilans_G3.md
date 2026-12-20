# 1.14 i 1.15 • dobór miejsca na rozdzielnicę i sieć • G3

**Wariant do uzgodnienia Q-K3.** Zestawienie powstaje z danych pokoju 1.14 i rewizji 2 projektu wykonawczego. Wymiary w mm podano jako szerokość × głębokość × wysokość. Widok i rzut zawiera [F-1.14](F-1.14_G3.pdf).

## Dlaczego jedna obudowa

W G2 sprawdzano dostawienie do R-AUT dwóch kolejnych szaf szerokości 1000 i 750. Rozwiązanie E15.2 zwalnia miejsce R-AUT na zachodniej ścianie SZ9. W jego miejsce proponuję głębszą RG 1100 × 500 × 2200 z dostępem od wschodu. W garażu zostają falownik, bateria i ładowanie. Miejsce na rozłączanie i ochronę przy urządzeniach ustali projektant elektryki. Przeniesienie RG nie przesądza o braku lokalnego osprzętu PV.

Wykaz Obwody.csv obejmuje 34 pozycje RG oraz 21 pozycji RA. Wliczono zasilania sekcji. Liczbę modułów wyprowadzono z miejsc zajętych na E14.1–3, ponieważ jedna pozycja wykazu może wymagać kilku aparatów. RG-E, RG-A oraz R-AUT nadal są logicznie rozdzielone. RPral i RP1 pozostają w swoich pomieszczeniach. Zachować pracę lokalną bez HA, podział sekcji, przegrody i rozdzielenie obwodów wg projektu branżowego.

| Zasób | Zajęte z rezerwą celową | Pojemność | Wolne | Udział wolny |
|---|---:|---:|---:|---:|
| DIN | 384 | 624 | 240 | 38,46 % |
| RACK | 22 | 32 | 10 | 31,25 % |
| PP | 46 | 72 | 26 | 36,11 % |
| SW-A | 24 | 48 | 24 | 50,00 % |
| SW-B | 33 | 48 | 15 | 31,25 % |

## Rozdzielnica główna

Źródłowe rzędy 24M mają oznaczenia E (RG-E, 157M), A (RG-A, 63M) i R (R-AUT, 127M). G3 zachowuje R1, pominięty w skróconym bilansie 25 rzędów E15.2. Proponowane połączenie wybranych grup w jednym rzędzie nie dzieli grup RCD. W A07 pozostaje rezerwa celowa 8M na W9. Samo przygotowanie W9 nie obejmuje montażu aparatury.

Dodatkowe 37M obejmuje PWM1–3 ogrodu po 7M według SH-BONEIO-PWM, założone 8M na ZAS-G1, 4M na ochronę i 4M na DIM3 oraz opcjonalny DIM4. Przyjęto szerokości ściemniaczy jak w R9. DIM2 ma oba wyjścia zajęte. Proponuję przenieść S2 na DIM4 po zatwierdzeniu zmian sterowania. Do tego czasu rezerwa kanałów DIM2 wynosi 0%. Adresacji nie zmieniono.

| Pole | Źródło / dodatek | Funkcja | Zajęte M | Wolne M |
|---|---|---|---:|---:|
| A01 | E1 | Rozłącznik, pomiar, SPD | 17 | 7 |
| A02 | E2 | Sieć, W10, bypass | 16 | 8 |
| A03 | E3 | EPS, agregat, pomiar B1 | 17 | 7 |
| A04 | E4 | B1 • PC i odpływy | 16 | 8 |
| A05 | E5 | B1 • RACK, SATEL, garaż | 16 | 8 |
| A06 | E6 | N • odpływy, W8 | 15 | 9 |
| A07 | E7 | N • W9 (8M), W6 | 17 | 7 |
| A08 | E8 | N • teren i pergola | 16 | 8 |
| A09 | E9 | N • CEE, ogród | 17 | 7 |
| A10 | E10 | N • gniazda, rynny | 10 | 14 |
| A11 | R6 R7 | W4 i RA-N1 | 14 | 10 |
| A12 | R8 | RA-N2, K-OK | 10 | 14 |
| A13 | R1 ZAS | QS-RA i ZAS-G1 osobno | 16 | 8 |
| B01 | R2 R3 | RA1 i RA2 | 14 | 10 |
| B02 | R4 R5 | RA3 i RCBO | 15 | 9 |
| B03 | R9 | RA IO1, DIM1–2 | 16 | 8 |
| B04 | R10 DIM34 | RA IO2, DIM3–4 | 16 | 8 |
| B05 | A1 | RG IO1, TR-NAW | 16 | 8 |
| B06 | R11 | RA PWM1, PS24, GW | 19 | 5 |
| B07 | R12 | RA PWM2, UPS, SW, SPD | 19 | 5 |
| B08 | A2 | RG PS24, UPS, GW | 14 | 10 |
| B09 | A3 | RG IO2, SW-DIN | 16 | 8 |
| B10 | A4 | RG IO3, SPD sygnałów | 17 | 7 |
| B11 | OG1 OCHR | RG PWM1 i ochrona 24 V | 11 | 13 |
| B12 | OG2 | RG PWM2 | 7 | 17 |
| B13 | OG3 | RG PWM3 | 7 | 17 |

Przy 384M i wymaganiu 30% wolnych potrzeba co najmniej 549 miejsc. Dwa pola po 12 rzędów dałyby 576M, lecz dla obecnego podziału grup i dodatków wybrano 2 × 13 × 24. W każdym rzędzie pozostaje co najmniej 20% według rev2. Rezerwa 30% odnosi się do całej RG.

**Warunek prefabrykacji.** Przy skoku 125 na rząd pozostaje 575 wysokości brutto na cokół z GSU, listwy, kanały i osprzęt poza szynami. Dwa rzędy urządzeń ze złączami o wysokości 123 zostawiłyby tylko 2 luzu. Wymagany warsztatowy rysunek zmiennego rozstawu, separacji, akumulatorów DC-UPS, przewodów i wentylacji. Potwierdzić rzeczywiste szerokości, straty ciepła oraz dostawę szafy w częściach przez D3. Przed zamówieniem sprawdzić [boneIO ESP 32×10 A](https://boneio.eu/pl/docs/esp/products/esp_32_10/overview) i generację PWM z katalogu domu.

## Szafa 19″

Punkt wyjścia E13.1 to 15 z 22U. Po uwzględnieniu dodatkowych paneli, NAS, organizacji kabli i baterii potrzeba 22U. Przy 30% wolnych minimum wynosi 32U. Projektowy korpus 600 × 600 × 1600 na cokole 400. Wentylacja dachowa poza szynami. Do potwierdzenia użytkowa głębokość, dojście do tylnej listwy, wtyki, promienie gięcia, nośność, serwis baterii, temperatura i wilgotność. Preferowane krótkie urządzenia z obsługą od frontu. Głębokość 800 wymagałaby przebudowy dojścia do P04.

| Jednostki od dołu | Liczba U | Urządzenie |
|---|---:|---|
| U28 | 1 | Przełącznica FO i ONT |
| U27 | 1 | Router / firewall |
| U26 | 1 | PP01–24 |
| U25 | 1 | Organizator |
| U24 | 1 | SW-A PoE+ 48 |
| U23 | 1 | PP25–48 |
| U22 | 1 | Organizator |
| U21 | 1 | SW-B LAN 48 |
| U20 | 1 | PP49–72 |
| U19 | 1 | SPD-ETH zewnętrzne |
| U12–13 | 2 | Audio 1–3 |
| U11 | 1 | HA-SRV |
| U09–10 | 2 | NAS |
| U07–08 | 2 | NVR lokalny |
| U05 | 1 | PDU |
| U03–04 | 2 | Bateria UPS • rezerwa celowa |
| U01–02 | 2 | UPS online 2 kVA |

Wolne U06, U14–18 i U29–32. Wentylator zajmujący dodatkowe 1U obniżyłby zapas poniżej 30%. Sprawdzić głębokość UPS 2 kVA, liczbę dysków NVR, czas podtrzymania oraz straty ciepła. Do czasu wyboru modeli są to limity miejsca.

### Porty i zasilanie

Wykaz Kable.csv zawiera 45 torów Cat.6 od RACK. Doliczono rezerwę WD1 z bazy punktów. Dla 46 torów i 30% wolnych potrzeba 66 portów, czyli trzech paneli 24-portowych. Poniżej zaproponowano numerację w kolejności wykazu, bez zmian identyfikatorów źródłowych.

SW-A obejmuje 20 urządzeń z założonym PoE oraz cztery uplinki. SW-B obejmuje 20 pozostałych torów, cztery uplinki i dziewięć połączeń lokalnych (router, HA, NVR, NAS, UPS, trzy audio, serwis). Po dwie linie z RG, RPral i RP1 ujęto w panelach. Dwa uplinki sekcji RA w 1.14 przyjęto lokalnie poza panelem. Łącze między switchami wymaga niezależnych gniazd SFP. Tory rezerwowe W9 i WD1 pozostają nieaktywne. Typ interfejsu urządzenia, PoE, VLAN, RSTP i zabezpieczenia zewnętrzne potwierdzić przed krosowaniem.

| Odbiornik | Liczba | Założenie W/szt. | Razem W |
|---|---:|---:|---:|
| AP | 4 | 25 | 100 |
| CAM | 7 | 15 | 105 |
| FT | 1 | 12 | 12 |
| PN | 4 | 12 | 48 |
| HA1 | 1 | 15 | 15 |
| ZB | 1 | 5 | 5 |
| ANT2 | 1 | 12 | 12 |
| WD1 | 1 | 15 | 15 |

Suma wynosi 312 W. Z narzutem 25% potrzeba 390 W. Wstępny wybór to switch PoE+ 480 W. Zweryfikować klasy zasilania, rozruch i obciążenie UPS.

| Panel | Kabel | Cel |
|---|---|---|
| PP01 | C021 | UP-RPral |
| PP02 | C022 | UP-RPral |
| PP03 | C038 | PN1 |
| PP04 | C054 | PN2 |
| PP05 | C073 | PN3 |
| PP06 | C084 | HA1 |
| PP07 | C100 | PN4 |
| PP08 | C189 | UP-RP1 |
| PP09 | C198 | AP01 |
| PP10 | C199 | AP02 |
| PP11 | C200 | AP03 |
| PP12 | C201 | AP04 |
| PP13 | C202 | ZB01 |
| PP14 | C203 | LAN01 |
| PP15 | C204 | LAN01 |
| PP16 | C205 | LAN02 |
| PP17 | C206 | LAN02 |
| PP18 | C208 | LAN03 |
| PP19 | C209 | LAN03 |
| PP20 | C211 | LAN04 |
| PP21 | C212 | LAN04 |
| PP22 | C213 | LAN05 |
| PP23 | C214 | LAN05 |
| PP24 | C215 | LAN06 |
| PP25 | C216 | LAN06 |
| PP26 | C217 | LAN07 |
| PP27 | C218 | LAN07 |
| PP28 | C220 | CAM01 |
| PP29 | C221 | CAM02 |
| PP30 | C222 | CAM03 |
| PP31 | C223 | CAM04 |
| PP32 | C224 | CAM05 |
| PP33 | C225 | CAM06 |
| PP34 | C226 | CAM07 |
| PP35 | C302 | W8 |
| PP36 | C303 | W9 |
| PP37 | C304 | W10 |
| PP38 | C305 | SAT01 |
| PP39 | C309 | FT |
| PP40 | C330 | ANT2 |
| PP41 | C381 | LAN08 |
| PP42 | C382 | LAN08 |
| PP43 | C437 | UP-RP1 |
| PP44 | C440 | UP-RG |
| PP45 | C441 | UP-RG |
| PP46 | D-WD1 | WD1 |
| PP47–72 | — | wolne |
