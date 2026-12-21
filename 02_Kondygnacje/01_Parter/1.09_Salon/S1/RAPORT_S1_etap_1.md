# 1.09 · Salon S1, etap 1

**21.12.2026 · Koncepcja do akceptacji, nie do realizacji.** Opiera się na ustaleniach z 21.12.2026. `pokoj.yaml`, baza domu i punkty instalacji pozostają w wersji PT02. Zmienią się dopiero w etapie 3, po akceptacji.

**Arkusze, każdy w PDF i DWG:**
- [01 Rzut 1:20, przejścia i punkty instalacji](01_funkcja/F-1.09_01_S1_Rzut.pdf)
- [02 Ściana TV i narożnik kominka 1:20](01_funkcja/F-1.09_02_S1_Sciana_TV_i_kominek.pdf)
- [03 Warianty i trzy sofy 1:50](01_funkcja/F-1.09_03_S1_Warianty_i_sofy.pdf)

**Wstępne wizualizacje:**
- [a Salon od jadalni, dzień](02_wnetrze/S1_a_Salon_od_jadalni_Dzien.png)
- [b Ściana TV i kominek, dzień](02_wnetrze/S1_b_Sciana_TV_i_kominek_Dzien.png)
- [c Wieczór, zasłona i LED](02_wnetrze/S1_c_Wieczor_Zaslona_LED.png)

Dane: [s1.yaml](s1.yaml). Obliczenia: `Srodowisko/narzedzia/pt2/salon_s1.py`, 13 testów w `Srodowisko/testy/test_salon_s1.py`.

## Układ

Sofa stoi wzdłuż ściany zachodniej, z otomaną od strony okna. Telewizor jest na ścianie nośnej SW18, na płytkim panelu w kolorze ściany. Pod nim szafka RTV z dębu na cofniętym cokole, po bokach kolumny. Fikus stoi w narożniku przy oknie. Fotelik jest przy północnym końcu sofy, obrócony do ekranu. Między sofą a szafką stoi owalny stolik na dywanie 200 × 300. Kominek, okno i ściany zostają bez zmian.

| Ustalenie | S1 |
|---|---|
| Karnisz z LED i zasłony zostają | Karnisz K-O5 bez zmian. Otomana stoi 105 mm od zasłony, więc zasłona zasuwa się bez zahaczania. |
| TV do 100″ | Panel 2480 × 1860 mieści 100″ (2235 × 1286) z zapasem 122 z każdej strony. 85″ na start mieści się bez zmian. |
| Zabudowa TV i RTV | Panel 70 mm malowany na kolor ściany, LED na górnej i dolnej krawędzi. Szafka 2480 × 450 × 450, okleina dąb mat, bez frezów i lameli. Środkowe fronty perforowane na wzmacniacz Denon DRA-900H (434 × 339 × 151) i konsolę. |
| Dźwięk | Dwie kolumny podłogowe na istniejących wylotach KG1 i KG2. Rezerwa na subwoofer przy kolumnie L. |
| 5 osób | 3 na sofie, 1 na otomanie, 1 na foteliku. |
| Sofa modułowa, obła | Rekomendacja: Saga, 3 siedziska + otomana, 317 × 167. |

## Scenariusze

Najwęższe miejsce w mm, liczone z modelu na całej drodze, dla osoby o podanej szerokości.

| Nr | Scenariusz | Wynik | Próg | Uwagi |
|---|---|---|---|---|
| 1 | Film, 5 osób, 100″ | 3,44 m | 1,2–1,9 × przekątna (3,05–4,83 m) | Ze środka sofy pole widzenia 36°. Największy kąt do osi ekranu to 30° (fotelik). Oś ekranu +1,17. |
| 2 | Goście: jadalnia → drzwi tarasowe | 1055 | 900 | Najwęższe między fotelikiem a narożnikiem kominka. Z pufą 1203. |
| 3 | Dojście do miejsc na sofie | 898 | 600 | Między fotelikiem a stolikiem, bez przestawiania mebli. |
| 4 | Sofa – stolik | 451 | 350–450 | |
| 5 | Dokładanie drewna, wolne przed szybą | 1060 | 800 | Strefa 800 to założenie, do potwierdzenia w karcie wkładu. |
| 6 | Szuflada RTV wysunięta o 400 | 1190 | 750 | Wolne do stolika. |
| 7 | Zasunięcie zasłony | 105 | 40 | |
| 8 | Drzwi tarasowe RU | 90° | 90° | Skrzydło nie zahacza o meble ani o dywan. Strona zawiasu do potwierdzenia. |
| 9 | Robot sprzątający | — | prześwit 100 | Wjeżdża pod sofę Saga i fotelik na nóżkach. Szafkę RTV na cokole odkurza tylko od frontu. |

Pierwsze położenie fotelika (przy stoliku) zostawiało do sofy 430 mm. Pierwsza wersja dywanu wchodziła w pole skrzydła RU. Oba błędy pilnuje teraz kontrola w `salon_s1.py` i testy.

## Sofa: trzy modele

| Model | Wymiar na rzucie | Cena | Nóżki | Zagłówki | Uwagi |
|---|---|---|---|---|---|
| [Meble Wanat Saga](https://meble-wanat.pl/saga-nowoczesna-sofa-z-funkcja-regulacji/) | 317 × 167, gł. 97 ([karta układów](https://meble-wanat.pl/wp-content/uploads/2025/08/Saga.pdf)) | od 8 250 zł za układ 276 × 167. Układ 317 × 167 do wyceny. | metalowe, wysokie | tak | Zaokrąglone boki. Polski producent, szyje na zamówienie z wyborem tkaniny. Salony firmowe. |
| [Westwing Sofia](https://www.westwing.pl/narozna-sofa-moduowa-sofia-4-osobowa-153741.html) | ok. 319 × 160 (założenie) | ok. 10 800 zł za zestaw narożny 319 × 298 | niskie, 2,5 cm | nie | Organiczne, obłe moduły, szezlong 160 × 103. Sklep internetowy. |
| [Westwing Wolke](https://www.westwing.pl/wolke/) | 343 × 118 | ok. 11 400 zł za wersję 4-os. | niskie, 2 cm | nie | Bardzo głębokie siedzisko (84 cm), bez otomany. Sklep internetowy. |

Rekomenduję Sagę. Jako jedyna z trzech ma regulowane zagłówki i nóżki, o które prosiła ankieta, i robot wjedzie pod nią. Sofia mieści się, ale stoi prawie na podłodze i zostawia 400 mm do stolika. Wolke ma 343 cm, więc fotelik nie mieści się przy końcu sofy i zostaje tylko 250 mm do stolika (arkusz 03).

## Piąte miejsce i choinka

| Wariant | Wynik | Ocena |
|---|---|---|
| Fotelik (rekomendacja) | Przejście na taras 1055, do sofy 898 | Pełne oparcie. Siedzący patrzy na ekran pod kątem 30°. |
| Pufa Ø700 ze schowkiem | Przejście na taras 1203, do sofy 898 | Lżejsza i schowa koce, ale siedzi się bez oparcia. Na film dla piątej osoby gorsza. |
| Choinka przy przeszkleniu (rekomendacja) | Drzwi otwierają się do 90°, do drzwi 1055 | Zasłona się zasuwa, fikus zostaje. Choinka zajmuje miejsce przy końcu otomany (zostaje 125), więc siada się na nią od strony stolika. |
| Choinka przy oknie jadalni | Do drzwi 1031, do sofy 750 | Na święta fotelik przechodzi pod kominek, przy stoliku. Gdy stół jest rozłożony, ostatnie krzesło ma do choinki tylko 85 mm. |

## Instalacje: co trzeba zmienić w etapie 3

- S1a: oprawa nad środek stolika, nowa oś x 11 080, y −15 000 (dziś 11 250, −15 060).
- GN-SUB: nowy punkt przy kolumnie L. Gniazdo 2P+Z i przewód RCA w peszlu Ø25 do szafki RTV.
- S4: LED na górnej i dolnej krawędzi panelu 2480 × 1860.
- GN14, LAN03, HD02, GN15, KG1, KG2: bez zmian. Wyloty KG różnią się od osi kolumn o 45 i 35 mm, czyli mieszczą się w podstawie kolumny.
- GN16, TH03, PIR03: zostają za fotelikiem i końcem sofy. Pole czujki PIR03 trzeba sprawdzić przy wyższym oparciu fotelika.

## Do decyzji

1. Sofa: rekomenduję Sagę w układzie 3 siedziska + otomana. Warto ją obejrzeć w salonie Wanat i wycenić układ 317 × 167.
2. Piąte miejsce: rekomenduję fotelik. Pufę można dokupić jako dodatkowe siedzisko dla gości.
3. Choinka: rekomenduję miejsce przy przeszkleniu.
4. Strona zawiasu skrzydła RU (przyjęto zawias od strony FIX).

## Czego nie zrobiono i czego nie sprawdzono

- To etap 1. Nie powstały rendery etapu 2 ani arkusze IE/IS. Nie zmieniono `pokoj.yaml`, bazy domu ani punktów, nie uruchomiono `scal_dom.py`.
- Wymiary Sagi pochodzą z karty układów producenta. Ceny dla układu 317 × 167 brak, wysokości nóżek nie podano. Że robot się pod nią zmieści, to założenie. Nie sprawdziłem, gdzie jest najbliższy salon Wanat.
- Wymiar układu Sofii z szezlongiem nie jest podany w ofercie, przyjąłem 319 × 160. Ceny z ofert z 21.12.2026.
- Za wymiar 100″ przyjęto Hisense 100U7K (2235 × 1286 × 90, [displayspecifications.com](https://www.displayspecifications.com/en/model/77633522)). Konkretnego modelu nie wybrano.
- Strefy 800 przed szybą kominka nie ma jeszcze w dokumentacji wkładu, potwierdzić w jego karcie.
- Nie liczyłem akustyki (pogłos, odbicia od przeszklenia) ani oświetlenia (luksy). Nie sprawdziłem też odblasku okna na ekranie. Na wizualizacji a ekran odbija przeszklenie, w dzień pomogą żaluzja fasadowa albo zasłona.
- Wizualizacje są wstępne, meble to uproszczone bryły w wymiarach z koncepcji. Nie modelowano kuchni i schodów, tło za oknem jest poglądowe.
