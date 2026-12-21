# 1.09 · Salon S1, etap 1

**21.12.2026 · Koncepcja do akceptacji, nie do realizacji.** Opiera się na ustaleniach z 21.12.2026 i na wyborze sofy Westwing Sofia przez inwestora. `pokoj.yaml`, baza domu i punkty instalacji pozostają w wersji PT02. Zmienią się dopiero w etapie 3, po akceptacji.

**Arkusze, każdy w PDF i DWG:**
- [01 Rzut 1:20, przejścia i punkty instalacji](01_funkcja/F-1.09_01_S1_Rzut.pdf)
- [02 Ściana TV i narożnik kominka 1:20](01_funkcja/F-1.09_02_S1_Sciana_TV_i_kominek.pdf)
- [03 Warianty i trzy sofy 1:50](01_funkcja/F-1.09_03_S1_Warianty_i_sofy.pdf)

**Wstępne wizualizacje:**
- [a Salon od jadalni, dzień](02_wnetrze/S1_a_Salon_od_jadalni_Dzien.png)
- [b Ściana TV i kominek, dzień](02_wnetrze/S1_b_Sciana_TV_i_kominek_Dzien.png)
- [c Wieczór, zasłona i LED](02_wnetrze/S1_c_Wieczor_Zaslona_LED.png)

Dane: [s1.yaml](s1.yaml). Obliczenia: `Srodowisko/narzedzia/pt2/salon_s1.py`, 15 testów w `Srodowisko/testy/test_salon_s1.py`.

## Układ

Sofa Sofia stoi wzdłuż ściany zachodniej. Szezlong ma od strony okna, a podłokietnik od strony jadalni. Puf Sofia stoi przed szezlongiem jako podnóżek. Telewizor wisi na ścianie nośnej SW18, na płytkim panelu w kolorze ściany. Pod nim jest szafka RTV z dębu na cofniętym cokole, po bokach stoją kolumny. Fikus stoi w narożniku przy oknie. Fotelik jest przy podłokietniku sofy, obrócony do ekranu. Między sofą a szafką stoi owalny stolik na dywanie 200 × 300. Kominek, okno i ściany zostają bez zmian.

| Ustalenie | S1 |
|---|---|
| Karnisz z LED i zasłony zostają | Karnisz K-O5 bez zmian. Szezlong stoi 55 mm od pasa zasłony, więc zasłona zasuwa się bez zahaczania. |
| TV do 100″ | Panel 2480 × 1860 mieści 100″ (2235 × 1286) z zapasem 122 z każdej strony. 85″ na start mieści się bez zmian. |
| Zabudowa TV i RTV | Panel 70 mm malowany na kolor ściany, LED na górnej i dolnej krawędzi. Szafka 2480 × 450 × 450, okleina dąb mat, bez frezów i lameli. Środkowe fronty są perforowane, za nimi wzmacniacz Denon DRA-900H (434 × 339 × 151) i konsola. |
| Dźwięk | Dwie kolumny podłogowe na istniejących wylotach KG1 i KG2. Rezerwa na subwoofer przy kolumnie L. |
| 5 osób | 4 na sofie (2 na szezlongu, środek, miejsce przy podłokietniku) i 1 na foteliku. Puf to podnóżek albo szóste siedzisko. |
| Sofa modułowa, obła | Westwing Sofia z szezlongiem 4-os. 340 × 103 i puf Sofia, wybór inwestora 21.12.2026. |

## Scenariusze

Najwęższe miejsce w mm, liczone z modelu na całej drodze, dla osoby o podanej szerokości.

| Nr | Scenariusz | Wynik | Próg | Uwagi |
|---|---|---|---|---|
| 1 | Film, 5 osób, 100″ | 3,41 m | 1,2–1,9 × przekątna (3,05–4,83 m) | Pole widzenia 33–36° ze wszystkich miejsc. Największy kąt do osi ekranu to 32° (fotelik). Oś ekranu +1,17. |
| 2 | Goście: jadalnia → drzwi tarasowe | 922 | 900 | Najwęższe miejsce jest między fotelikiem a narożnikiem kominka. Z pufą zamiast fotelika 1070. |
| 3 | Dojście do miejsc na sofie | 781 | 600 | Między fotelikiem a stolikiem, bez przestawiania mebli. |
| 4 | Sofa – stolik | 440 | 350–450 | |
| 5 | Dokładanie drewna, wolne przed szybą | 929 | 800 | Strefa 800 to założenie, do potwierdzenia w karcie wkładu. |
| 6 | Szuflada RTV wysunięta o 400 | 1150 | 750 | Wolne do stolika. |
| 7 | Zasunięcie zasłony | 55 | 40 | |
| 8 | Drzwi tarasowe RU | 90° | 90° | Skrzydło nie zahacza o meble ani o dywan. Strona zawiasu do potwierdzenia. |
| 9 | Robot sprzątający | 25 pod sofą | prześwit 100 | **Nie spełnia.** Sofia stoi na nóżkach 2,5 cm i robot jej nie podjedzie, sprząta wokół. Pod fotelik wjeżdża. Szafkę RTV na cokole odkurza tylko od frontu. |

## Sofa Sofia i co z niej wynika

| Element | Wymiar | Cena (21.12.2026) |
|---|---|---|
| [Sofa modułowa z szezlongiem Sofia, 4-os.](https://www.westwing.pl/szezlong-moduowy-sofia-151019.html) | 340 × 103 × 72, siedzisko 78 gł., 44 wys. | 8 449 zł |
| [Puf Sofia](https://www.westwing.pl/puf-sofia-153746.html) | 96 × 75 × 45 | 2 479 zł |

Szezlong Sofii nie wystaje przed sofę jak otomana. Jest w linii sofy, moduł ma 160 cm i siedzisko na całej szerokości. Dlatego głębszy wypoczynek przy oknie daje puf jako podnóżek. Względem rekomendowanej wcześniej Sagi:
- sofa jest o 23 cm dłuższa, więc fotelik przesunąłem z boku sofy do jej podłokietnika. Przejście z jadalni na taras zmalało z 1055 do 922 mm, czyli nadal powyżej progu 900;
- Sofia nie ma regulowanych zagłówków, o które prosiła ankieta. Oparcie ma stałą wysokość 72 cm;
- na nóżkach 2,5 cm robot nie wjedzie pod sofę.

Saga i Wolke zostały na arkuszu 03 do porównania.

## Piąte miejsce i choinka

| Wariant | Wynik | Ocena |
|---|---|---|
| Fotelik (rekomendacja) | Przejście na taras 922, do sofy 781 | Ma pełne oparcie, ekran widać pod kątem 32°. |
| Pufa Ø700 w tym samym miejscu | Przejście na taras 1070, do sofy 781 | Jest lżejsza, ale nie ma oparcia na film. |
| Choinka przy przeszkleniu (rekomendacja), wąska Ø720 | Drzwi otwierają się do 90°, do drzwi 922 | Zasłona się zasuwa, fikus zostaje. Choinka stoi przy pufie, więc na szezlong siada się od strony stolika. |
| Choinka przy oknie jadalni | Do drzwi 836, do sofy 781 | Na święta fotelik przechodzi pod kominek, przy stoliku. Wtedy przejście na taras ma 836 mm, poniżej 900, ale powyżej minimum 800. Przy rozłożonym stole ostatnie krzesło ma do choinki 85 mm. |

## Instalacje: co trzeba zmienić w etapie 3

- S1a: oprawa nad środek stolika, nowa oś x 11 120, y −15 000 (dziś 11 250, −15 060).
- GN-SUB: nowy punkt przy kolumnie L, gniazdo 2P+Z i przewód RCA w peszlu Ø25 do szafki RTV.
- S4: LED na górnej i dolnej krawędzi panelu 2480 × 1860.
- GN14, LAN03, HD02, GN15, KG1 i KG2 zostają bez zmian. Wyloty KG różnią się od osi kolumn o 45 i 35 mm, czyli mieszczą się w podstawie kolumny.
- GN16, TH03 i PIR03 wypadają między podłokietnikiem sofy a fotelikiem. GN16 zostaje dostępne. Pole czujki PIR03 trzeba sprawdzić przy oparciu fotelika.

## Do decyzji

1. Piąte miejsce: rekomenduję fotelik.
2. Choinka: rekomenduję miejsce przy przeszkleniu, choinkę wąską.
3. Strona zawiasu skrzydła RU. Przyjąłem zawias od strony FIX.
4. Czy przy Sofii bez regulacji zagłówków i bez przejazdu dla robota zostajemy przy niej? Tak zakłada S1.

## Czego nie zrobiono i czego nie sprawdzono

- To etap 1. Nie powstały rendery etapu 2 ani arkusze IE/IS. Nie zmieniono `pokoj.yaml`, bazy domu ani punktów i nie uruchomiono dla salonu `scal_dom.py`.
- Wymiary modułów Sofii pochodzą z kart Westwing (moduł z podłokietnikiem 95, środkowy 87, szezlong 160, głębokość 103). Długość 340 cm przyjąłem z oferty, podział na moduły z kart pojedynczych modułów.
- Za wymiar 100″ przyjęto Hisense 100U7K (2235 × 1286 × 90, [displayspecifications.com](https://www.displayspecifications.com/en/model/77633522)). Konkretnego modelu nie wybrano.
- Strefa 800 przed szybą kominka to założenie, do potwierdzenia w karcie wkładu.
- Nie liczyłem akustyki (pogłos, odbicia od przeszklenia) ani oświetlenia (luksy). Nie sprawdziłem też odblasku okna na ekranie. Na wizualizacji a ekran odbija przeszklenie, w dzień pomogą żaluzja fasadowa albo zasłona.
- Wizualizacje są wstępne, meble to uproszczone bryły w wymiarach z koncepcji. Nie modelowano kuchni i schodów, tło za oknem jest poglądowe.
