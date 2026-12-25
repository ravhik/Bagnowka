# Bagnówka · Poddasze PD11

[Instalacje sanitarne · 12 arkuszy A1](Instalacje_PD11.pdf) · [Obliczenia · 11 tabel](Obliczenia_PD11.xlsx) · [Porównanie wariantów i warunki realizacji](Uzgodnienia_PD11.md)

## Rejestr zmian PD11 · 19.12.2026

Przeprojektowano ogrzewanie podłogowe 2.01–2.07 wraz z dojściami do CO03 i obejściem nadciągu Poz-0.1. Rzuty pokojowe IS w skali 1:20 lub 1:25 i wyciągi uwzględniają PD11. W katalogu [Detale_PD11](Detale_PD11/) są wspólne arkusze PDF i DWG. IS-00 obejmuje podłączenia CO, [IS-08](Detale_PD11/IS-08.pdf) rozdzielnice i nadciąg, [IS-09](Detale_PD11/IS-09.pdf) saunę, IS-10 wodę i kanalizację, a IS-11 wentylację i skropliny.

W sprawach sanitarnych pierwszeństwo ma PD11, a dla pętli, dojść i rozdzielaczy podłogówki arkusze `CO-2.xx` w pokojach i [IS-S1](2.01_Komunikacja/03_instalacje/IS-S1_Pion_S1.pdf) z 25.12.2026. Zbiorczy komplet poniżej zawiera F i IE z PD10 oraz siedem wymienionych arkuszy IS. Materiały wnętrz, BIM i punkty elektryczne PD10 przedstawiają stan przed decyzją o RP1, T04 i saunie. Audyt Smart Home po dopracowaniu pomieszczeń.

## Wnętrza i elektryka PD10

19 grudnia 2026 · Wydanie do oceny inwestora. **Bramka 1 otwarta w siedmiu pomieszczeniach.** Wizualizacje i koordynacja instalacji pomagają ocenić skutki decyzji przestrzennych. Wydanie nie upoważnia do prefabrykacji, wierceń, zakupu wyposażenia ani montażu.

[Przegląd wnętrz i decyzji · 9 stron](Poddasze_PD10.pdf) · [Rzuty, rozwinięcia i instalacje · 21 arkuszy A1](Arkusze_PD10.pdf) · [Zestawienia i obliczenia · 15 tabel](Zestawienia_PD10.xlsx) · [Uzgodnienia i próby odbiorowe](Koordynacja_PD10.md)

![Widok poddasza od góry](00_Rzut.png)

## Rejestr zmian PD10

Wprowadzono numerację z PB A02 i bazy domu. Poprzednie nazwy katalogów przypisywały łazienkę do 2.05, a pokój wielofunkcyjny do 2.06. Zawartość opracowano według funkcji ustalonych w dokumentach i późniejszych decyzjach. W tabeli podano strony zbiorczego pliku arkuszy w kolejności F, IE i IS. Szczegóły 47 zmian osi i funkcji względem PD09 zawiera zakładka „Rejestr do rev3”. Każdy punkt ma przypisanie do pomieszczenia w zakładce „Punkty”.

| Wpis | Pokój i status | Arkusze | Punkty IE | Wyposażenie | Najważniejsza decyzja PD10 |
|---|---|---:|---:|---:|---|
| PD10-01 | [2.01 Hol i schody](2.01_Komunikacja/STATUS.md) | 1–3 | 21 | 5 | Oś oświetlenia po stronie przejścia, AP03 nad posadzką i nocna droga do łazienki |
| PD10-02 | [2.02 Rysunek](2.02_Pokoj_dziecka_1/STATUS.md) | 4–6 | 19 | 8 | Blaty w L, praca na A3 i dostęp do zasilania z boku monitora |
| PD10-03 | [2.03 Łazienka z sauną](2.03_Lazienka_sauna/STATUS.md) | 7–9 | 24 | 12 | Oddzielne wywiewy, zsyp do pralni i sterowanie po stronie holu |
| PD10-04 | [2.04 Konstrukcje](2.04_Pokoj_dziecka_2/STATUS.md) | 10–12 | 19 | 8 | Pracownia modeli, dostęp do półek obok zajętego fotela, bez O10c według P-110 |
| PD10-05 | [2.05 Zabawa](2.05_Pokoj_dziecka_3/STATUS.md) | 13–15 | 18 | 7 | Słup pozostaje według K-4, skorygowana zabudowa i nawiew poza skosem |
| PD10-06 | [2.06 Siłownia i gry](2.06_Silownia/STATUS.md) | 16–18 | 23 | 13 | Wariant P-144, wyciąg mechaniczny, wolna strefa za pasem i klimatyzator nad lustrem |
| PD10-07 | [2.07 Strych](2.07_Strych_techniczny/STATUS.md) | 19–21 | 19 | 2 | Regał G03 i dostęp do filtrów od wschodu. Warunek obsługi RP1 niespełniony |

W każdym katalogu znajdują się źródłowy `pokoj.yaml`, arkusz funkcji z nakładką instalacji, widoki wnętrza, dwa arkusze branżowe i wyciąg instalacji. Otwierając PDF zbiorczy, korzystaj z zakładek. Do wydruku A1 wybierz rozmiar rzeczywisty 100%. Główne rzuty i rozwinięcia mają skalę 1:25. Pomocnicze schematy tras czytaj według oznaczenia przy widoku. Do koordynacji używaj wymiarów i współrzędnych z tabel.

## Modele

[Model IFC](Modele/Bagnowka_PD10.ifc) · [Scena Blender](Modele/Poddasze_PD10.blend) · [Wynik walidacji IFC](Modele/IFC.json)

Model pokazuje poddasze w odniesieniu do starszego parteru P4 F. Aktualny parter pozostaje w PT02. IFC zawiera obudowy i położenia urządzeń, bez kompletnej sieci rur i przewodów 3D. Scena ma również obiekty wariantowe. Wymiary montażowe czytać z aktualnych źródeł. Bryły techniczne i widoki materiałów są poglądowe.

## Podstawa i kontrola

- PW konstrukcji K-3/K-4 i [baza budynku](../../01_Baza_Domu/budynek.yaml) mają pierwszeństwo dla konstrukcji. PB A02/A03 i W02 uzupełniają działówki i stolarkę. Rejestr P-92–P-144 i opracowania PD09 określają wyposażenie. Archiwalna publikacja PD09 dotyczyła siłowni. W pozostałych pokojach wykorzystano dane robocze, bez przypisywania im statusu zatwierdzonych.
- PW IS WK-02, W-02, CO-02 i projekt wykonawczy rev2 stanowią podstawę branżową. [Trasy i pola PD10](../../01_Baza_Domu/instalacje/poddasze.yaml) oraz pliki pokoi opisują proponowane zmiany. Wydanie nie zastępuje źródeł w 00_Wejscie ani zatwierdzonego projektu całego domu.
- Współrzędne w mm od 1/A. X rośnie w prawo, Y do góry. H lokalnie od posadzki poddasza +3,23 m. Wysokości okuć i urządzeń odnoszą się do osi wskazanej w opisie. Przy zabudowach sprawdzić pełny gabaryt, cokół, zasilacze, dostęp i tolerancje po tynkach.
- Sprawdzono 667 warunków geometrii oraz 14 przejść z przeszkodami. Dysk Ø600 odwzorowuje zajętość w rzucie po przekroczeniu progu. Próby nie obejmują pełnej dynamiki ruchu, dostępności dla wózka, wniesienia dużych urządzeń ani wymaganego prześwitu głowy. Wymiary krytyczne podano osobno w „Ergonomii”. Pozytywny wynik w rzucie przy RP1 nie usuwa problemu skosu.
- Model IFC obejmuje 22 przestrzenie i 913 elementów. Walidacja EXPRESS bez błędów, 12 kontroli IDS spełnionych. Podczas generacji wystąpiło ostrzeżenie numeryczne biblioteki trimesh. Nie przeprowadzono kontroli wszystkich brył w niezależnej przeglądarce BIM. Obejrzano rastry arkuszy i 22 widoki. Sprawdzono format A1 i nagłówek AC1032 plików DWG.
- [Odtworzenie wydania](../../Srodowisko/narzedzia/pd10/README.md). Podpisy i zatwierdzenie pozostają po stronie osób uprawnionych. Do czasu zamknięcia bramek nie scalono wydania z projektem technicznym.
