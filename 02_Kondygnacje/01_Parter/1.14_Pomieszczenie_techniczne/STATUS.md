# 1.14 • Pomieszczenie techniczne • G3 • 20.12.2026

**Propozycja E15.2 do decyzji Q-K3.** Wspólnie z [garażem](../1.15_Garaz/STATUS.md). Przyjęto zachodnią ścianę SZ9 dla części elektrycznej i sieciowej.

| Bramka | Zakres | Pliki |
|---|---|---|
| 1. Funkcja | Rzut, ściana zachodnia, strefy obsługi i bilans na A1 1:25 | [PDF](01_funkcja/F-1.14_G3.pdf) · [DWG](01_funkcja/F-1.14_G3.dwg) |
| 2. Wnętrze | Układ szaf w albumie, strony 12–14. Osobna wizualizacja wnętrza pozostaje do opracowania | [Album](../1.15_Garaz/02_wnetrze/G3/Garaz_G3.pdf#page=12) |
| 3. Instalacje | Koncepcja podziału, bez prefabrykacji i nowych schematów | [Bilans DIN, U, PoE i torów](01_funkcja/Bilans_G3.md) · [Wyciąg](03_instalacje/wyciag_instalacji.md) · [Wspólny rejestr](../1.15_Garaz/Rejestr_G3.md) |

## Zmiany i warunki

- Od drzwi D3 w kierunku południowym proponuję wspólną RG szerokości 1100, osobną centralę SATEL szerokości 400 na ramie i szafę RACK 32U szerokości 600 z routerem, switchami, patchpanelami i NVR. Bez kucia. Głębokość RG 500, RACK 600. Rozwiązanie pozwala zwolnić ścianę warsztatową w garażu.
- Przed RG zostaje 1095 do zmiękczacza. Proponuję zdejmowane osłony. Skrzydło D3 otwarte do 90° mija korpus o 190, ale wchodzi w strefę serwisową. Podczas serwisu zamknąć D3 i zapewnić możliwość wyjścia. RACK ma drzwi z zawiasem od północy, otwarcie 90° i 700 na obsługę. Sprawdzić rzeczywiste wymiary, zdejmowanie osłon, dostęp do tyłu UPS i dojście światłowodu P04. Punkt ISP01 w rzucie jest tylko 95 przed RACK. Zakończenie nie może blokować drzwi ani pracy serwisanta.
- Od strony wodomierza poprzedni kolektor SOL ograniczał dostęp do 350. Przesunięto obrys o 380 na zachód, X = 1000…1600. Do zestawu wodomierzowego pozostaje 730. Przepust SOL-IN pozostaje na X = 1400. Strefy obsługi mogą być używane kolejno. Sprawdzić przebieg sześciu rur sond, armaturę, dostęp do WP2, ochronę od wycieku i prowadzenie wody poza szafami.
- CO01 wchodzi w północny skraj pasa przed pompą. Przyjęto stanowisko serwisanta 700 × 600 przesunięte o 130 na południe. Sprawdzono miejsce również dla wysunięcia frontu PC do X = 2830 według E15.2. Pełny dostęp na całej szerokości frontu wymaga potwierdzenia po wyborze PC. Jeśli producent go wymaga, przesunąć CO01 w koordynacji z IS.
- PG1 ma 4000 lm i pozostaje na dotychczasowym obwodzie. Sprawdzić światło pionowe i zacienienie wnętrza szafy przez serwisanta. Nie przewidywać rur nad urządzeniami elektrycznymi. Uzgodnić wentylację i temperaturę pracy szaf, ochronę przeciwpożarową i wymagania producentów przed zamówieniem.

## Komplet instalacji · 25.12.2026

- Podłogówka: brak, decyzja inwestora z 25.12.2026. [CO-1.14](03_instalacje/CO-1.14_Magistrale_i_pion.pdf) pokazuje magistrale do CO01 i CO02 oraz pion S1.
- Zmiana P-192 i P-193: rozdzielacz CO01 przechodzi do garażu pod O11, pion S1 wychodzi z 1.14 do wnęki SP12a w holu 2.01, [IS-S1](03_instalacje/IS-S1_Pion_S1.pdf). Projekt T1 pokazuje jeszcze CO01 w 1.14 i trzeba go zaktualizować.
- Woda, kanalizacja i rekuperacja: [IS-1.14 K1](03_instalacje/IS-1.14_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).
