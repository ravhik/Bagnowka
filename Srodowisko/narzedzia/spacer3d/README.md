# Spacer 3D

`bash zbuduj.sh` tworzy `02_Kondygnacje/Spacer_3D/Bagnowka_Spacer_3D.html` i folder `dane/` obok niego. Bez serwera i bez sieci; HTML i `dane/` trzeba przenosić razem.
Po zmianie modeli najpierw `BLENDER=…/blender.exe bash zbuduj_modele.sh`, potem `zbuduj.sh`.

## Smart Home

`smart_home.yaml` to jedyne miejsce, w którym opisane są obwody światła, klawisze ścienne, czujniki obecności, sceny i osłony dla spaceru (źródła w nagłówku pliku, wpisy bez źródła mają znak „zal”).

- **Wypał:** `piecz.py <strefa> lampy` liczy osobną mapę dla każdego obwodu (`<strefa>_ob_<obwód>.npy`); `piecz.py <strefa> lampy K1 K4` tylko wybrane. `lm_koduj.py` zapisuje je jako szare WebP i tworzy `smart.json`.
- **Składanie (`app/obwody.js`):** karta sumuje mapy włączonych obwodów do jednej tekstury pokoju tylko przy zmianie poziomu, więc liczba obwodów nie obciąża rysowania. Mapa obwodu jest dekodowana przy pierwszym włączeniu.
- **Logika (`app/smart.js`):** krótko, przytrzymanie, dwuklik, ściemnianie, sceny, osłony, czujniki. Poziom obwodu: ręczny, potem z czujnika, potem automat (po zmroku, a w pokojach bez okien stale).
- **Położenie klawiszy** jest odczytywane z brył osprzętu, więc zmiana punktu w projekcie wystarczy.
- **Wyspy map:** `blender/wyspy.py` zapisuje obrysy UV; `lm_koduj.py` czyści nimi zaszumione krawędzie. Uruchomić po każdym `scena.py`. `blender/dziury.py` po wypale szuka odkrytych ścian, sufitów i posadzek bez światła; `bl.wywroc` i `bl.podziel` (w `scena.py`) prostują odwrócone bryły i wielokąty z nakładającym się podziałem.
- **Jasność pomieszczeń** wyrównuje tabela `JASNOSC` w `lm_koduj.py`; to dopasowanie do obrazu, nie obliczenie oświetlenia.
- **Próba bez ruszania pliku inwestora:** `SPACER_LM=lm_proba` i `SPACER_CEL=proba` przed `lm_koduj.py`, `paczki.mjs`, `zloz.mjs`.

## Modele z Blendera (cały dom, elewacja z dachem, taras, ogród)

| Krok | Plik | Wynik |
|---|---|---|
| tekstury PBR (barwa, normalna, ORM) z Poly Haven CC0 i własne | `blender/pobierz.py`, `blender/tekstury.py` | `biblioteka/spacer3d/tekstury/` |
| modele, jeden `.blend` na model | `blender/modele_*.py`, wspólne `blender/bl.py` | `biblioteka/spacer3d/modele/<grupa>/` |
| lista zastąpionych brył, obrys tynku, lamele | `blender/dane_sceny.py` | `_build/spacer3d/pilot.json` |
| strefy z własną mapą światła: jeden wpis na pokój | `blender/strefy.py` | czytają to wszystkie dalsze kroki |
| sceny zatwierdzonych wizualizacji bez renderowania | `blender/sceny_pokoi.py` | `_build/spacer3d/sceny/` |
| scena w kolekcjach, UV mapy światła | `blender/scena.py` | `biblioteka/spacer3d/sceny/pilotaz.blend` |
| wypał nieba i lamp (Cycles CUDA, OIDN) | `blender/piecz.py`, `lm_koduj.py` | `_build/spacer3d/lm/` |
| GLB: KTX2 (ETC1S, normalne UASTC), kwantyzacja, meshopt | `blender/eksport_glb.py`, `paczki.mjs`, `ktx.mjs` | `biblioteka/spacer3d/glb/*.glb`; dla przeglądarki `Spacer_3D/dane/*.js` (gzip + base64) |
| wczytanie, materiały, rośliny z 3 poziomami szczegółu | `app/modele.js` | — |

- **Ręczne poprawki:** otwórz model `.blend` w Blenderze, popraw, zapisz. Skrypt rozpoznaje zmienioną sumę MD5 i nie nadpisuje pliku (wymusza to dopiero `--nadpisz`). Potem `zbuduj_modele.sh scena <strefa> glb` (np. `scena gabinet glb`) i `zbuduj.sh`.
- **Dlaczego `.js`, a nie `.glb` obok HTML:** przeglądarka nie pozwala stronie otwartej z dysku czytać plików przez fetch, a skrypt z base64 działa. Pliki GLB do Blendera i innych programów leżą w `biblioteka/spacer3d/glb/`, aplikacja ich nie czyta.
- **Światło powierzchni z mapą:** niebo i lampy z mapy, słońce na żywo z cieniem, jego odbicie z sond. Reszta domu nadal używa samych sond.
- **Założenia (brak w projekcie):** rynny Ø 125, rury Ø 90, profile okien 82 mm, progi, modele mebli tarasowych, książki, wazon i grafiki.
- **Etap 2, architektura (`modele_elewacja.py`, `modele_stolarka.py`):** okna, Dz1, brama DG1, okna dachowe i 12 kompletów drzwi wewnętrznych powstają z gabarytów IFC i `budynek.yaml`. Nad wnęką wejścia jest pas tynku i podsufitka +2,30 (PB A07, `e6.NICHE`). Drzwi wewnętrzne wg zatwierdzonego holu 1.02. Założenia: profile, okucia, strona klamek okien, pochwyt Dz1, prowadnice bramy, czapy wylotów dachowych, wielkość kratek.
- **Etap 3, wnętrza:** strefa dzienna (`modele_dzienna.py`) i sypialnia z garderobą (`modele_sypialnia.py`) mają modele własne. Gabinet, łazienka 1.05, WC, hol, pralnia, garaż i kotłownia biorą meble wprost ze scen zatwierdzonych wizualizacji (`pt2/render_*.py`), więc po zmianie tych skryptów trzeba powtórzyć `sceny_pokoi.py` i `modele_pokoje.py`. Wiatrołap, spiżarnia i poddasze powstają z brył IFC z nowymi materiałami. Limit 170 tys. trójkątów na pokój.
- **Etap 4, ogród (`modele_rabata.py`, `modele_ogrod.py`):** rośliny wszystkich 20 pozycji planu z generatorów zatwierdzonych wizualizacji (`ogrod/e6_flora.py`), drzewa i duże krzewy z osobnym modelem dla kilku lat, trzy poziomy szczegółu, rozmiary wg `e6_ros.GROWTH`. Poza planem: żywopłot, warzywa i pas drzew na horyzoncie (`ogrod.json: dodatki`, poglądowe, bez zabudowy sąsiadów). Mała architektura, ogrodzenie frontowe, szklarnia, plac zabaw, jednostki AC, słupki, włazy i oprawy: obrysy z `ogrod.json: bryly`, budowa wg detali F i G z `e6_det.py`. Założenia: strona drzwi i okno dachowe szklarni, robot i stacja, osprzęt bramy i furtki, chwyty ścianki, kształt opraw. Obiekty ogrodu mają `lm=0`: nie wchodzą do atlasu mapy światła, więc po ich zmianie wystarczy `scena.py`, `eksport_glb.py pilot zewn` i paczki, bez wypalania.
- **Etap 5, światło (`app/swiatlo.js`, `app/app.js: celEksp`):** mapy światła z Cycles bez zmian od etapu 3. Widok za oknem ma własną ekspozycję (`uOkno`, tylko punkty poza `wDomu`; ramy okien liczone jako wnętrze), przysłona otwiera się w cieniu na zewnątrz (`cienKadru`) i o złotej godzinie w pokojach, niebo ma zmierzch cywilny, zorzę i gwiazdy. Niebo jest liczone wzorem, nie z HDRI, żeby zgadzało się ze słońcem o każdej godzinie. Po zmianie bryły dachu poprawić `wDomu` w shaderze i sprawdzić pokoje z `uOkno = 0`: czarne mogą być tylko szyby. Przezroczystość szyb z GLB: `krycie`.
- **Osprzęt parteru (`modele_osprzet.py`):** ramki, gniazda, klawisze, czujki i oprawy w miejscu punktów z projektu. Punkty bez własnej widocznej części pokazuje tylko X-Ray.
- **Lampy w mapach światła:** położenia z projektu. Moc opraw w pokojach poza strefą dzienną i sypialnią jest przyjęta wg typu oprawy (założenie), to nie obliczenie oświetlenia. W pomieszczeniach bez okien lampy świecą także w dzień.
- **Kierunek paneli na poddaszu** (wschód–zachód) to założenie, projekt go nie podaje.
- **Etap 6, płynność (`app/app.js`):** przebieg głębi scalony do jednej siatki na paczkę (`scalGlebie`; siatka ruchoma, np. zasłona, musi się z niego wyłączyć przez `userData.glebia`). Parametry lamp w jednej tablicy `uL`. W Średniej i Szybkiej rzadszy pas drzew na horyzoncie. Gdy w Średniej brakuje klatek, najpierw wyłącza się cieniowanie kontaktowe i wygładzanie, potem spada rozdzielczość.
- **Wysokość oczu na poddaszu:** pod skosem kamera się obniża (`oczy()`), żeby nie wchodziła w dach. Płaszczyzny skosów wpisane w `app/app.js`: po zmianie dachu poprawić razem z `wDomu`.
- **Po zmianie instalacji lub IFC:** trasy i punkty odświeża sam `zbuduj.sh`. Bryły zastąpione modelami Blendera (osprzęt parteru, strych) wymagają też `modele_osprzet.py`, `modele_pokoje.py <paczka>`, `scena.py`, `wyspy.py`, `piecz.py <paczka>` i `eksport_glb.py`. Nowe bryły IFC, które mają już model w Blenderze, trzeba dopisać do `ZAST` w `dane_sceny.py`, inaczej pokażą się podwójnie.
- **Widoczność:** z zewnątrz rysowane są pokoje, których okna są zwrócone do kamery, wewnątrz bieżący pokój i to, co widać przez otwarte drzwi (`pakiety()` w `app/app.js`; `POK_PAK`, `RAZEM`). Porównanie z pełnym rysowaniem: `SPACER.stan.wszystko = true`. Tekstury użyte w kilku pokojach leżą raz, w `dane/tekstury.js`.
- **Próba bez karty graficznej:** `piecz.py <strefa> niebo|lampy 10 512 --cpu` daje w kilkanaście sekund mapę do sprawdzenia układu, nie do wydania.
- **Zawiasy:** `pakuj.mjs` zapisuje listę `zawiasy` ze wszystkich brył ruchomych IFC, także zastąpionych; aplikacja tworzy z niej grupy drzwi, a skrzydła z GLB trafiają do nich po polu `dyn`.
- **Elewacja z lamelami:** pola, ościeża i grubości ocieplenia są w `01_Baza_Domu/budynek.yaml`, sekcja `elewacja_lamele` (P-319, P-320). Tynk ma jedno lico, cieńsze ocieplenie jest tylko pod lamelami. Lamele glifów 50 × 20 to założenie.
- **Więźba** stoi w osiach z K-4 (P-318). Skrajne jętki mieszczą się w ociepleniu.
- **Szkło mleczne** do +1,60 mają okna 1.03 (P-321, wysokość to założenie) i 1.05.
- **Decyzja inwestora 2026-12-28:** murek z jasnej cegły z PB (A07, A08) przy narożniku salonu to donica architekta; nie modelujemy, obowiązuje własny projekt ogrodu.

| Plik | Rola |
|---|---|
| `ifc_siatki.py` | siatki z `Parter.ifc` i `Poddasze.ifc`, pamięć podręczna w `_build/spacer3d` |
| `eksport_ogrod.py` | teren, ogród, rośliny i instalacje terenu z `narzedzia/ogrod/e6*.py` |
| `eksport_dom.py` | bryły domu, trasy instalacji z `01_Baza_Domu`, siatka chodzenia; `--chod` liczy samo chodzenie |
| `zamienniki.py` | proste modele zamiast brył zastępczych z IFC (auta, rowery, WC, kanapa w gabinecie) |
| `kontrola.py` | przejezdność drzwi, osiągalność pomieszczeń, główne trasy; błąd przerywa budowanie |
| `pakuj.mjs`, `fazuj.mjs` | upraszczanie siatek, fazy 2–5 mm na wypukłych krawędziach, klasy wykończenia (tkanina, stal, ceramika, gres, lustro) |
| `pieczenie.mjs`, `bvh.mjs` | globalne oświetlenie: śledzenie promieni, 5 odbić, sondy co 0,3 m dla nieba, 9 położeń słońca i lamp (ok. 1 min, 8 wątków) |
| `paczki.mjs` | GLB do przeglądarki i mapy światła |
| `zloz.mjs` | złożenie HTML |
| `app/app.js` | scena, spacer, X-Ray, rury, panel, utrzymanie płynności |
| `app/smart.js`, `app/obwody.js`, `smart_home.yaml` | Smart Home: klawisze, sceny, osłony, czujniki; mapy światła osobno dla obwodów |
| `app/swiatlo.js`, `app/silnik.js`, `app/lampy.js` | niebo Rayleigha i Mie, sondy, odbicia pokojowe PMREM, lampy; N8AO → Bloom → ACES/sRGB → SMAA |
| `app/piksele.js`, `app/tekstury.js`, `app/tekstury_w.js` | proceduralne tekstury PBR liczone w wątkach roboczych i przypisanie materiałów |
| `app/rosliny.js` | trawnik z kafli źdźbeł (3 poziomy gęstości, tylko w polu widzenia) i kamyki |

Jakość: Wysoka (szkło z transmisją, RectAreaLight w oknach, reflektory z cieniem, MSAA 4×), Średnia (MSAA 2×), Szybka. Wybór automatyczny wg karty, potem wg płynności.
Shadery three.js są zmieniane przez podstawienie fragmentów: po aktualizacji biblioteki aplikacja zgłosi błąd „brak fragmentu shadera”.
Pomiar 2026-12-29, 1600 × 900: GTX 1660 Ti, Wysoka, południe: 58–61 kl./s w 8 widokach domu i ogrodu; o złotej godzinie, rano i wieczorem 42–60. Intel UHD 630, dobór automatyczny: 31–34 kl./s przy 66–76 % rozdzielczości.
Test w konsoli: `await SPACER.fps()`, `SPACER.plynnosc`.

Uproszczenia: trasy kabli parteru wyznacza algorytm (projekt podaje tylko punkt, obwód i rozdzielnicę); poziomy kanalizacji i nawadniania są orientacyjne; sondy 100 m pokazano jako 12 m.
Po zmianie IFC, YAML albo modelu ogrodu uruchom `zbuduj.sh` ponownie.
