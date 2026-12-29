# 2.07 · Strych techniczny

**Zaakceptowany przez inwestora 26.12.2026 (P-254). Brak zgody na realizację przed uzgodnieniami branżowymi.** Funkcja, wnętrze i elektryka z PD10, instalacje sanitarne z PD11, podłogówka z 25.12.2026.

| Bramka | Zakres | Status |
|---|---|---|
| 1 · Funkcja | [Rzut i rozwinięcia](01_funkcja/F-2.07.pdf) oraz [DWG](01_funkcja/F-2.07.dwg) | Zaakceptowana 26.12.2026 |
| 2 · Wnętrze | [Wizualizacje](02_wnetrze/) i [karta pokoju](../Poddasze_PD10.pdf#page=8) | Zaakceptowana 26.12.2026 |
| 3 · Instalacje | [IE](03_instalacje/IE-2.07.pdf), [IS](03_instalacje/IS-2.07.pdf), pary DWG i [wyciąg](03_instalacje/wyciag_instalacji.md) | Koordynacja przed zamrożeniem wnętrza |

## Przed realizacją

Sprawdzić szablonem wniesienie Q600. Potwierdzić z konstruktorem kanały na jętkach i przejście wyrzutu przez dach (K-24, K-25).

## Ustalenia

Pętla CO03.14 omija cztery klapy 300 × 300 i pas pod centralą (P-326, P-328). Centrala Q600 ERV na ramie H 200, cztery tłumiki w szafie i pięć rozdzielaczy Flat 51 w podłodze (P-324…P-326): [IS-12](../Detale_PD11/IS-12.pdf). Skrzynka NG dla poddasza jest nad sufitem holu (P-247): [IS-13](../Detale_PD11/IS-13.pdf). Rozdzielnica RP1 natynkowa na ścianie SP08, H 430–1530, kable od góry, trasy na [IS-15](../Detale_PD11/IS-15.pdf) (P-253), przed nią stale 1 m wolnego (P-251). Cała rekuperacja za jedną białą ścianą-szafą od podłogi do skosu, zawór wywiewu w panelu, magistrala CO w podłodze (P-252): [IS-14](../Detale_PD11/IS-14.pdf). Filtry wymienia się co 6 miesięcy po otwarciu jednych drzwi. Dostęp serwisowy pod niską połacią. Wywiew przy wejściu na polu technicznym. Filtry od wschodu. Centrala nie ma odpływu skroplin. Bez chłodzenia posadzki.

Instalacje sanitarne: CO03 na 13 obwodów w szafce 1000 × 500 × 150 na SP10 (P-245): [IS-08](../Detale_PD11/IS-08.pdf). Strefa LS03.Z7 z czujnikiem TS18, tylko grzanie (P-246). Bez chłodzenia posadzki.

[Uzgodnienia sanitarne](../Uzgodnienia_PD11.md) · [Koordynacja wnętrz i elektryki](../Koordynacja_PD10.md) · [Punkty i kontrole](../Zestawienia_PD10.xlsx) · [Obliczenia](../Obliczenia_PD11.xlsx)

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-2.07](03_instalacje/CO-2.07_Podlogowka.pdf), pętle CO03.14, rewizja 5. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i wentylacja: [IS-2.07](03_instalacje/IS-2.07.pdf), rewizja 2, bez rur ogrzewania.
- Zestawienie pokoi: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Miejsce na walizki i rzeczy sezonowe, bez zastawiania dojścia do centrali (P-223).
- Klawisz Wietrzenie z kuchni steruje centralą przewodem C483. Do Zehnder ComfoAir Q600 trzeba dokupić puszkę Option Box, wejście „bathroom switch”, przewód do 30 m (P-231).
- Bilans domu 505/505 m³/h, centrala Q600 wykorzystana w 84 % (P-237).
- Strych zaakceptowany. Lampy PG2a–c i czujki CZ6, DET08 są w jednej linii na skosie, co 1 m, środek na osi RP1. Gniazda na H 1050: ramka potrójna między VAC a RP1 i GN49 po drugiej stronie szafy. Czujnik TS18 przy drzwiach, na osi KL14. Zasilacz W18 w RP1 (P-254).

## Zmiana · 28.12.2026 (P-283)

- Zestaw strefowy `LS03` nad szafką `CO03`: moduł NTC, zasilacz 24 V i zaciski. Strefami steruje `RP1/IO2.DO17–23`, kabel `C299-S`. Zmieniony arkusz: `IE-2.07`.
- W RP1 moduł SATEL INT-IORS dla czujników poddasza (P-298).

## Zmiana · 29.12.2026 (P-324…P-330)

- Klapy rewizyjne w posadzce i przesunięte trzecie pole regału G03 zaakceptował inwestor. Klap nie zastawiać.
- Hałasu w pokojach w dB nie policzono, zmierzyć przy uruchomieniu.
