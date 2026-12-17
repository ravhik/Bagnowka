# Lista kontrolna

**Arkusz:** tytuł, numer, skala, data, rewizja, stadium · podziałka i północ · nic nie wychodzi poza ramkę · napisy nie nachodzą i są czytelne w druku · wymiary sumują się · oznaczenia widoków i przekrojów zgodne na obu arkuszach · liczba sztuk w tabeli = liczba na rysunku · tabele pełne · symbole są w legendzie · element widoczny na rzucie jest też w widoku.

**Dane:** nowy wpis ma źródło · identyfikatory z rev2 bez zmian · decyzje inwestora nienaruszone · status „do decyzji” tam, gdzie decyzja nie zapadła.

**Raport:** pierwsze zdanie mówi, co z tego wynika · co zrobione, co nie, dlaczego · ograniczenia bez pomniejszania · decyzje potrzebne od inwestora z rekomendacją.

**Błędy, które już wystąpiły — szukaj ich ponownie**

| Błąd | Jak wykryto |
|---|---|
| blat niewidoczny w dwóch rozwinięciach | wymiar bez krawędzi |
| schody zza ściany zasłaniały szafkę | wymiar bez krawędzi |
| wymiary detalu wpisane z pamięci | porównanie wymiaru z geometrią |
| szafka z AGD liczona jako 2 szt. | oglądanie tabeli |
| sceny niewykonalne na przypisanych kanałach | `automatyka.py` |
| taśmy LED przypisane do złego obwodu | przegląd schematu, potem reguła w skrypcie |
| drugi kabel panelu zgubiony przy migracji | `obwody.py` |
| moduł wycofany ze sprzedaży | sprawdzenie u producenta |
| zły paragraf WT | odczyt tekstu aktu |
| render z różową dominantą | `ocena_renderu.py` |
