# PD10 · Odtworzenie opracowania poddasza

Praca z katalogu głównego projektu na Windows. Dane wyposażenia, terminali i współrzędnych pochodzą z siedmiu plików `pokoj.yaml`. Geometria branżowa jest w `01_Baza_Domu/instalacje/poddasze.yaml`. Moduł `dane_pd10.py` wprowadza je do bazowego modelu PD09, zachowując istniejące profile, kamery i parametry sprzętu. Źródłowe dokumenty i archiwum pozostają bez zmian. Do odtworzenia nie trzeba czytać archiwum.

## Model, kontrola i rysunki

```powershell
$python = 'Srodowisko/.venv/Scripts/python.exe'
& $python -X utf8 Srodowisko/narzedzia/pt2/scal_dom.py --model
& $python -X utf8 Srodowisko/narzedzia/pd10/buduj.py sprawdz_pd10 bim scena cad
& $python -X utf8 Srodowisko/testy/test_pd10.py
```

W tej sesji uruchomiono interpreter Python 3.13 z bibliotekami środowiska projektu. Polecenia powyżej podają standardową ścieżkę projektu. Uruchamiać bez optymalizacji Python, ponieważ walidacja korzysta z asercji. W `Srodowisko/_build/pd10` powstają modele, raport IFC i DXF. Skrypt `wyciagi.py` działa również bez przebudowy grafiki, z poziomu `scal_dom.py`. W trakcie kontroli funkcji nie uruchamiać publikacji całego domu.

1. W CADCraft przez MCP otworzyć każdy z 21 plików z `_robocze/dxf`. Zapisać jako DWG w `DWG/druk`. Wydrukować układ A1 poziomo do `PDF/druk` pod tym samym rdzeniem nazwy. Papier 841 × 594 mm, skala wydruku 1:1, `fit: false`. Przejrzeć rastry w całości i powiększenia punktów. Główne widoki 1:25 i pomocnicze 1:100 są ustawione w układzie.
2. Przygotować folder `Wizualizacje` i wyrenderować w Blenderze 5.2 LTS z Cycles. Ścieżka instalacji według BLENDER_PATH projektu. Poniższe argumenty po nazwie programu odtwarzają listę kamer. Grupa 09 pochodzi z numeracji PD09 i oznacza siłownię 2.06.

```text
--background --python Srodowisko/narzedzia/pd9/render_pd.py -- 00_Rzut,01_Hol,01_Okno,01_Hol_Noc,02_Lozko,02_Nauka,03_Wejscie,03_Sauna,03_Blat,03_Natrysk,04_Lozko,04_Nauka,04_Wejscie,05_Lozko,05_Nauka,05_Wejscie,09_Sila,09_W17,09_Wejscie,07_RP1,07_Filtry,07_Polki pd10 final save
```

3. Obejrzeć widoki, porównać okna PZ6, położenie opraw i terminali z rzutami. Następnie wykonać poniższe polecenia. Drugie odtwarza również opisy STATUS dla otwartych bramek PD10. Po zmianie etapu najpierw zaktualizować w generatorze treść decyzji i status odbioru.

```powershell
& $python -X utf8 Srodowisko/narzedzia/pd10/buduj.py pakiet
& $python -X utf8 Srodowisko/narzedzia/pd10/prezentacja.py
```

4. Sprawdzić zestawienie zmian osi względem PW i PD09, pary arkuszy, zakładki, dziewięć stron przeglądu, odnośniki i rejestr decyzji. Dokumenty opisowe w katalogu poddasza są prowadzone ręcznie. Przy następnej rewizji aktualizować je razem z wynikami liczbowymi.

## Zakres kontroli

`sprawdz_pd10.py` bada obręby, skosy, punkty i ślimaki. `proby_pd10.py` oblicza przejścia i oświetlenie. Testy obejmują również celowe wprowadzenie błędów położenia gniazda i nawiewnika, geometrię okien PZ6 z IFC, zachowanie danych W-02, sondę posadzki oraz rezerwę między ramkami. Wynik nie zastępuje badań odbiorowych ani weryfikacji wykonawczej. Ograniczenia i zadania do decyzji znajdują się w [uzgodnieniach](../../../02_Kondygnacje/02_Poddasze/Koordynacja_PD10.md).

## Aktualizacja sanitarna PD11

Polecenie `buduj.py cad` generuje również nowe IS. Samą część sanitarną przelicza `buduj.py is_pd11 detale11` z katalogu narzędzi pd10. Zostawić pustą zmienną PD_DET przy pełnej generacji. Dane uzupełniające zawiera `01_Baza_Domu/instalacje/poddasze_co_PD11.yaml`. Używane są też funkcje obliczeniowe projektu sanitarnego w 00_Wejscie.

W CADCraft MCP otworzyć każdy DXF IS-00, IS-2.01…IS-2.07 i IS-08…IS-11 z bufora PD10. Zapisać w DWG/druk i wydrukować do PDF/druk z przyrostkiem `_p11` przed rozszerzeniem. Nazwa układu bez przyrostka. A1 poziomo, papier 1:1, fit false. Sprawdzić rastry wydruków i ich daty.

Po wydruku `buduj.py pakiet` składa oba komplety. Samą publikację poddasza PD11 wykonuje `buduj.py pakiet11`, bez odświeżenia zbiorczych 21 arkuszy. Po aktualizacji uruchomić też `scal_dom.py --model` dla wyciągów i testy `Srodowisko/testy/test_pd11.py` oraz `test_pd10.py`. Rozdział poziomów w rzucie wymaga osobnego sprawdzenia na przekrojach. [Rejestr warunków](../../../02_Kondygnacje/02_Poddasze/Uzgodnienia_PD11.md).
