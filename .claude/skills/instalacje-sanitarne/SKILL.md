---
name: instalacje-sanitarne
description: Instalacje sanitarne domu — ogrzewanie i chłodzenie podłogowe (pętle, rozstaw rur, strefy przy oknach do podłogi, rozdzielacze), wentylacja mechaniczna, wod-kan, bilans ciepła i chłodu. Używaj przy każdym arkuszu IS, pętli podłogówki, nawiewniku, podejściu wody lub kanalizacji, a także gdy zmienia się układ mebli, zabudowa albo okno do podłogi w pomieszczeniu z podłogówką.
---

# Instalacje sanitarne

Projekt podpisuje projektant z uprawnieniami. Przygotuj rozwiązanie policzone i narysowane tak, żeby mógł je sprawdzić.

## Zasady inwestora dla podłogówki (2026-12-20, obowiązują w każdym pomieszczeniu)
1. **P-01: nie omijaj mebli.** Rury leżą na całej posadzce: pod szafami, zabudową na cokole, kanapą, łóżkiem, biurkiem, zabudową kuchenną. Nie wyłączaj pól „pod meble”, nawet gdy robi to PW IS albo `ogrzewanie_co.yaml`.
2. **P-02: przy oknach do podłogi zagęść rury.** Dotyczy okien, przeszkleń HS / FIX i drzwi tarasowych od posadzki. Rozstaw co najmniej o połowę mniejszy niż w polu (200 → 100, 150 → 75, 100 → 50), pas min. 0,40 m, na **całej szerokości** okna. Zasilanie dochodzi do okna pierwszym zwojem.

**P-03: jedna warstwa, zero skrzyżowań (uwaga inwestora 2026-12-25).** Pętle i dojścia do innych pokoi leżą obok siebie w jastrychu; żadne dwie rury nie krzyżują się w rzucie, także na różnych poziomach. Najpierw poprowadź pary dojść (`trasy` w YAML), potem pętle w wolnym polu. Kontrola: `podlogowka_dom.skrzyzowania()`.

**Pion S1 i CO01 (decyzje inwestora 2026-12-25, P-192…P-194).** Pion S1 idzie z kotłowni 1.14 do wnęki SP12a w holu 2.01; nigdy przez spiżarnię 1.13. Rozdzielacz CO01 stoi w garażu pod oknem O11, rury idą przez mur podokienny i spiżarnię (D4) do kuchni, jadalni i salonu oraz przez D-1.15a do wiatrołapu i garderoby. Dane: `pion_s1.yaml`, `podlogowka_parter.yaml`; arkusz `cad_pion_s1.py`.

**Poddasze (polecenie inwestora 2026-12-26, P-247…P-250).** Kanały nigdy w skosie ani w wełnie: z 2.07 przy podłodze tunelem w siedzisku pod oknem holu (wierzch w linii parapetu), pionem SP12a i nad jętkami pod kalenicą; żadnych obudów nad oknem ani siedziskiem. Rozdzielnica RP1 otwiera się w 2.07, nigdy od holu (P-250); jest natynkowa, bo ściana działowa ma 120 mm — przed wpuszczeniem czegokolwiek w ścianę porównaj głębokość z murem, a przed skosem sprawdź łuk drzwi (P-251). Rekuperację w 2.07 zamyka jedna płaska ściana-szafa z drzwiami do filtrów (IS-14); magistrala CO tylko w podłodze, bez listew i zabudów przy ziemi (P-252). Gdy instalacja wymusza brzydką obudowę, najpierw zmień trasę. Podłogówka do pokoi drzwiami D-2.07 i D-2.06, na południe siłowni tunelem za SP11b obok nadciągu. Każdy kanał sprawdź w 3D (`technika_t2.py`), a izolację podłogi 140 mm skryptem `warstwa_podlogi.py`. Wyrzutnie ≥ 3 m od krawędzi dachu nad oknami.

**Rekuperacja (decyzje inwestora 2026-12-29, P-324…P-330).** Okap to pochłaniacz, bez otworów. Kanały parteru Flat 51 leżą w jednej warstwie i nie krzyżują się z niczym; do 30 m³/h na kanał w sypialniach i gabinecie, 45 w pozostałych. Gabinet i sypialnia mają własne rozdzielacze i tłumiki. Klap 300 × 300 w podłodze strychu nie zastawiać. Zawór nawiewny co najmniej 1 m od czujki dymu, 1,5 m od miejsc na kanapie (`test_rekuperacja.py`). Podcięcia drzwi: `wentylacja_ac.yaml: podciecia_drzwi`.

**Bez ogrzewania ściennego (decyzja inwestora 2026-12-25).** Każdy pokój poza 1.13 i 1.14 ma pętlę podłogową i arkusz `CO-x.xx`; garaż rzadziej, co 300 mm. Dane całego domu: `01_Baza_Domu/instalacje/podlogowka_{parter,poddasze}.yaml` i `trasy_parter.yaml`; obliczenia i kontrole: `podlogowka_dom.py`; arkusze: `cad_instalacje_dom.py`, druk `cadcraft_arkusze.py`; test: `test_podlogowka_dom.py`. Zmiana jednej pętli lub ściany wymaga ponownej kontroli całej kondygnacji.

Rury omijają tylko to, co przechodzi przez posadzkę: piony, podejścia i wpusty kanalizacji, odpływ liniowy, komin, fundament kominka, a na poddaszu podciągi wystające ponad płytę. Każde inne wyłączenie wymaga zgody inwestora i wpisu w rejestrze.

## Dane wejściowe
- `01_Baza_Domu/instalacje/{ogrzewanie_co,wentylacja_ac,wod_kan}.yaml`; `budynek.yaml` (otwory, rozdzielacze CO, piony); `pokoj.yaml` (meble, posadzka).
- PW IS `00_Wejscie/Projekt sanitarny` — tylko do odczytu. Straty ciepła: `_generator/ozc.json`; metoda PN-EN 1264-2: `_generator/podlogowka.py`.

## Procedura
1. Wypisz okna do podłogi: `petle_podlogowe.okna_do_podlogi('1.07')`. Wykaz całego domu i pomieszczenia do przerobienia: [references/podlogowka.md](references/podlogowka.md).
2. Ułóż pętle funkcją `petle_podlogowe.slimak(...)` z parametrem `strefy`. Granicę między pętlami odsuń od krawędzi okna o ok. 0,4 m, bo przy granicy rury zawracają i zagęszczenie zanika.
3. Policz moc osobno dla pola i strefy przy oknie. Rury są pod meblami, ale **moc pod nimi licz z redukcją**: zabudowa na cokole 0, meble na nóżkach 50 %, dywan przez opór R. Pokaż moc skuteczną i temperaturę pustego pokoju przy −22 °C.
4. Sprawdź skutki P-01: posadzka pod zabudową na cokole nagrzewa się mocniej (w 1.04 ok. 32 °C przy −22 °C). Przy panelach i drewnie daj cokół z kratkami wentylacyjnymi i porównaj z kartą posadzki. Na arkuszu wpisz zakaz wiercenia w całej posadzce; zabudowę kotwić do ścian.
5. Uruchom `petle_podlogowe.kontrola_zasad(...)` i dopisz ją do testu pokoju. Wzór: `gab_instalacje.zasady()` i `Srodowisko/testy/test_gab_instalacje.py`.
6. Wpisz wynik do bazy, uruchom `scal_dom.py --model`, narysuj arkusz IS (wzór: `cad_gabinet_inst.arkusz_is`), zmiany względem PW IS dodaj do rejestru z adresatem IS.

## Kryteria odbioru
- P-01 i P-02 spełnione dla każdego mebla i każdego okna do podłogi; na arkuszu zaznaczona strefa przy oknie z liczbą rur i rozstawem.
- Pętla z dojściem ≤ 100 m, promień gięcia ≥ 5 × d, rura ≥ 50 mm od przegród, brak przecięć; rury nie przechodzą przez ściany nośne poza otworami.
- Temperatura posadzki ≤ 29 °C (łazienka 33 °C) i zgodna z kartą okładziny; przepływy i nastawy w tabeli.
- Nawiew ≥ 0,5 m od ścian, ≥ 0,4 m od opraw, ≥ 1,0 m od czujek dymu.

## Dokumentacja
- [references/podlogowka.md](references/podlogowka.md) — okna do podłogi w domu, pomieszczenia do przerobienia, parametry i pułapki.

## Kontrola przewodów (P-253)
Kable zajmują miejsce tak jak rury i kanały. Przed słowem „bez kolizji” uruchom `technika_t2.py`, `warstwa_podlogi.py` (stos w izolacji 140 mm, odpływy ze spadkiem) i `kable_poddasza.py` (przekroje, wypełnienie koryt, zejście do RP1). Trasy kabli: `01_Baza_Domu/instalacje/kable_poddasza.yaml`, arkusz IS-15. Kształtek, kielichów i ostatniego odcinka kabla skrypty nie sprawdzają; napisz to w raporcie.
