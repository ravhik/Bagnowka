# 1.14 i 1.15 • rejestr G3 • 20.12.2026

Wspólna propozycja na podstawie uwag inwestora. [Album, 14 stron](02_wnetrze/G3/Garaz_G3.pdf) obejmuje widoki garażu, wariant dwóch EV oraz układ i wyposażenie szaf w maszynowni. Wymiary w mm. Północ od strony bramy DG1. Podstawa geometryczna to PW konstrukcji, model budynku, otwory PB i wykończone lica z architektura.yaml. Przyjęto 15 tynku. Wyposażenie i przejścia do potwierdzenia po pomiarach.

## 1.15 • materiały i obsługa

- Ściany białe od posadzki do sufitu, bez lamperii. Propozycja RAL 9016 w zmywalnym wykończeniu. Sufit pozostaje na +2800 poza belkami. Bez podwieszenia.
- Proponuję parkingową posadzkę poliuretanową z kwarcem i powłoką odporną na UV. Po otwarciu bramy światło dociera na pas wjazdu, a mokre opony wnoszą wodę. Istotna jest przyczepność na mokro i zdolność przekrywania rys. [Sikafloor Traffic-2211 UV](https://pol.sika.com/dms/getdocument.get/605e4208-a2b4-40aa-bfb3-81e7d0398d2e/sikafloor-traffic-2211uv.pdf) jest odniesieniem systemowym do stref parkingowych. Wstępnie ok. 6 mm, kolor jasnoszary zbliżony do RAL 7035. System epoksydowy z odpowiednim zamknięciem UV pozostaje możliwy po porównaniu próbek, deklarowanych właściwości i kosztu całego układu. Uzgodnić fakturę ułatwiającą mycie, podłoże ogrzewane, wilgotność, przyczepność, obciążenie kołami, progi, spadki i dylatacje. 49,02 m² to powierzchnia PB. Obmiar przed zamówieniem.
- Przy O11 blat dębowy 976 × 490 na +900. Pod nim grafitowe szuflady i pojemniki. Nad blatem perforowana tablica, półki głębokości 240 od +1859 i +2159 oraz oprawa GrW pod dolną półką. Pod O11 wolna półka 920 × 320 na zakupy. Nad oknem ciąg półek, od wschodu regał 550 × 315 × 2240 z zamykanym dołem. Zmierzyć zawias i klamkę O11, zweryfikować pełne otwarcie i montaż przy EI30. Żadnych mocowań do ramy. Sprawdzić nośność stołu pod imadło. Bez wiercenia w posadzce i kucia przegród nośnych i REI 60.
- Zlew ZG2 w narożniku SW przy zachodniej ścianie. Komora stalowa 550 × 450, górna krawędź +850. ZW, CWU i odpływ DN50 do K1 przyjęto w osi Y = −6370, odpływ +500. Długość 3,92 m jest oszacowaniem dawnej trasy 3,10 m i przesunięcia punktu 0,82 m. Wytyczyć ze spadkiem i sprawdzić rzędne, połączenie z K1, dostęp do syfonu oraz przejścia obok RG po drugiej stronie przegrody.
- Cztery rowery stoją na kołach i podpórkach na wschodzie. Przyjęto kierownice 640. Model wyprowadzenia uwzględnia przełożenie roweru w bok, luz minimalny 11,6. Obowiązuje próba z rzeczywistymi rowerami i dłońmi na kierownicy. Kosiarka na kołach przy DG1, pałąk złożony, przejazd przed Kią. Przy obu autach zachowano korytarz dla osoby Ø600 do domu, drzwi D3, stołu i rowerów. Przy rozłożonej pracy warsztatowej lub wysuniętych szufladach droga za Kią będzie ograniczona.

| Sprawdzenie | Touran I GP i Rio sedan 2013 | Dwa EV po 4500 × 2000 |
|---|---:|---:|
| Między lusterkami | 910 | 910 |
| Od prawego lusterka do pasa rowerów | 690 | 670 |
| Od auta B do krawędzi blatu | 980 | 905 |
| Od auta B do półki podawczej | 1150 | 1075 |
| Od auta A do magazynu | 1115 | 1012 |
| Mniejszy odstęp w otworze DG1 | 280 | 260 |

Osie X = 1810 i 4720, przód Y = −750. Przyjęto nadwozia według źródeł w pokoj.yaml. Generacja VW, kolory oraz szerokości z lusterkami wymagają potwierdzenia. Otwieranie drzwi kierowców badano pojedynczo dla obecnych aut. Nie sprawdzono jednoczesnego wysiadania pasażerów, klap, promieni skrętu i zasięgu przewodów do przyszłych portów. Przy EV długości 4550 przejście przy blacie spada do 855. Zalecam znaczniki parkowania i sprawdzenie ograniczników bez naruszania ogrzewanej płyty.

## Światło

| Grupa | Propozycja | Sterowanie |
|---|---|---|
| Gr1a, Gr1b | Kinkiety 2 × 3400 lm, 4000 K, oś +2110 i Y = −1230, kierunek 45° w dół | RG-Q38, IO1.DO01 |
| Gr4, Gr3 | Środek przejścia 4000 lm i wejście do domu 800 lm | RG-Q38, IO1.DO01 |
| Gr2a, Gr2b | Tył obu stanowisk, 2 × 4000 lm | RG-Q38, IO1.DO02 |
| GrW | Listwa 790, 1400 lm, 4000 K, CRI ≥ 90 na +1832 | RG-Q16 z GN34, lokalny włącznik |
| PG1 w 1.14 | Oprawa 4000 lm, 4000 K, wzdłuż osi N–S, położenie bez zmian | RA-Q02, IO1.DO05 |

G2 zakładał krótszy zasięg bramy niż oś dawnego Gr1, więc model nie rozstrzygał przesłonięcia w rzeczywistej instalacji. W G3 górna krawędź kinkietów +2160 jest 200 poniżej przyjętego spodu +2360. Gr4 ma 254 do założonej tylnej granicy płata Y = −2900 i 434 do belki. Sprawdzić rzeczywisty płat, prowadnice i napęd w ruchu, cienie aut i olśnienie przy wjeździe.

Wstępny wynik dla garażu to 19 600 lm × (0,45…0,60) × 0,80 / 49,02 ≈ 144–192 lx. Przy mniej korzystnym rozsyłaniu wynik jest poniżej celu 150 lx. Dla blatu cel 500 lx, szacunek 1400 × 0,25 × 0,80 / (0,976 × 0,490) ≈ 585 lx. W 1.14 obliczenie 4000 × 0,54 × 0,80 / 7,83 daje 221 lx zamiast 138 lx. Współczynniki są założeniami. Potrzebne obliczenia IES/LDT, równomierność na posadzce i pionowe natężenie przy szafach. Rendery przedstawiają wygląd wnętrza.

## Energia i lokalizacja szaf

W8 na zachodzie jest jedynym wallboxem, 11 kW z ograniczaniem dynamicznym. Na wschodzie W9 oznacza zaślepienie z rurą Ø50 z pilotem i oddzielną Ø25 pod Cat.6. Bez drugiej ładowarki i aparatu.

Przy południowej ścianie przewidziano stojący [BYD HVM 16.6 z BCU 2.0](https://www.bydbatterybox.com/uploads/downloads/BCU2.0_BBOX_HVM_Datasheet_EN_V1.0_250328-67ee3a426f6ce.pdf) oraz ścienny [Fronius Symo GEN24 12.0 Plus SC](https://www.fronius.com/en/help-center/solar-energy/products/solar-inverters/gen24/symo-gen24-plus/fronius-symo-gen24-12-0-plus-sc). Obrysy referencyjne o wymiarach szer. × gł. × wys. odpowiednio 585 × 298 × 1694 i 529 × 180 × 595. Bateria przewidziana na drugi etap. Od D3 do baterii, między urządzeniami oraz do warsztatu po 300. Przyjęto pas obsługi 1000 oraz 500 nad i pod falownikiem wg założeń E15.2. Dla EV zapas ponad przyjęte 1000 wynosi zaledwie 12. Przed montażem sprawdzić zgodność urządzeń i oprogramowania, moc i tryb EPS, ochronę od uderzenia, dostęp, temperaturę, obciążenie podłoża, odległości od drewna i drzwi, detekcję, ochronę pożarową, trasę DC, rozłączanie i połączenia wyrównawcze. W razie wymagań większych od założeń zmienić układ.

[Bilans i wykaz portów](../1.14_Pomieszczenie_techniczne/01_funkcja/Bilans_G3.md) uzasadnia wspólną RG i osobną szafę sieciową w 1.14. Decyzja Q-K3 pozostaje otwarta. [Status 1.14](../1.14_Pomieszczenie_techniczne/STATUS.md) opisuje przesunięcie SOL i ograniczenia serwisu.

## Kontrola i zakres wydania

Zaktualizowano pokoje, bazę domu, punkty i wyciągi przez scal_dom.py --model. Punktowe testy G3, obliczenia przejść SC-23, SC-24 i SC-24E oraz bilans szaf przeszły. Na parterze 24 z 25 scenariuszy spełniają założenia, warunkowa pozostaje spiżarnia SC-22. Kontrole terenu wykazały 14 OK i dwie uwagi. Po decyzji o lokalizacji RG przeliczyć trasy domu i ogrodu, zabezpieczenia i spadki. Bazowe 17 kontroli spadków korzysta z poprzednich długości.

Dwa arkusze A1 w skali 1:25 z CADCraft przy wyłączonym dopasowaniu, kontrola napisów i wymiarów, przegląd rastrów, dziesięciu ujęć oraz 14 stron albumu. Sprawdzono ponowne otwarcie sceny Blender. Wnętrza aparatury rozrysowano funkcjonalnie. Nie przygotowano osobnej sceny 3D maszynowni, prefabrykacji, nowego wydania IE/IS, tras zbiorczych, schematów jednokreskowych, IFC ani publikacji całego domu. Starsze rysunki PT02, w tym G01 i D01, nadal pokazują poprzednie rozwiązanie. G3 jest materiałem do decyzji przed etapem wykonawczym.
