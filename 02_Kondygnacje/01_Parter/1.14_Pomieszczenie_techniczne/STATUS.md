# 1.14 • Pomieszczenie techniczne • T1 • 25.12.2026

**Układ T1 przyjęty przez inwestora 25.12.2026 (P-201). Do uzgodnienia z branżami.** Zasada układu: technika elektryczna i sieć na ścianie zachodniej, pompa i woda na wschodzie i południu.

| Bramka | Zakres | Pliki |
|---|---|---|
| 1. Funkcja | Rzut i cztery ściany, przejścia, kolejność wnoszenia | [F-1.14](01_funkcja/F-1.14_T1.pdf) |
| 2. Wnętrze | Wizualizacji nie wykonano | – |
| 3. Elektryka i sieć | Rozdzielnica 672M, RACK 42U, SATEL, schematy | [IE-1.14](03_instalacje/IE-1.14_T1.pdf) · [IE2-1.14](03_instalacje/IE2-1.14_T1.pdf) |
| 3. Sanitarne | Pompa ciepła, sondy, CWU, magistrale, pion S1, schematy | [IS-1.14](03_instalacje/IS-1.14_T1.pdf) · [IS2-1.14](03_instalacje/IS2-1.14_T1.pdf) · [IS-S1](03_instalacje/IS-S1_Pion_S1.pdf) |

## Warunki

- Dane T1 są w `pokoj.yaml`. Każdy PDF ma obok DWG.
- Pompa P1: 1,6 m³/h przy 3,8 m. Obliczeniowo 1,51 m³/h: CO01 516, CO02 396, CO03 596 l/h (P-214, P-249; na IS-1.14_T1 jeszcze 585, dobór bez zmian). Punkt pracy potwierdza projektant sanitarny.
- Przed betonowaniem konstruktor potwierdza otwór pionu S1 320 × 250 w stropie.

## Komplet instalacji · 25.12.2026

- Podłogówka: brak, decyzja inwestora z 25.12.2026. [CO-1.14](03_instalacje/CO-1.14_Magistrale_i_pion.pdf) pokazuje magistrale do CO01 i CO02 oraz pion S1.
- Zmiana P-192 i P-193: rozdzielacz CO01 przechodzi do garażu pod O11, pion S1 wychodzi z 1.14 do wnęki SP12a w holu 2.01, [IS-S1](03_instalacje/IS-S1_Pion_S1.pdf). Arkusze T1 z 25.12.2026 uwzględniają obie zmiany.
- Woda, kanalizacja i rekuperacja: [IS-1.14 K1](03_instalacje/IS-1.14_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Gniazdo agregatu na elewacji zachodniej za RG, sam przewód i gniazdo (P-217). Miejsce potwierdza elektryk, pokazuje je [IE-1.15 K1](../1.15_Garaz/03_instalacje/IE-1.15_K1_Elektryka_SmartHome.pdf).
- Album i zestawienia: [Album T1](Maszynownia_1.14_T1.pdf), [Zestawienia T1](Zestawienia_T1.xlsx).
- Wyjście IO1.DO15 z przekaźnikiem pośrednim podaje sygnał wietrzenia do rekuperatora, przewód C483 (P-231).
- Przekaźnik otwierania drzwi domu i sterownik czytnika są w maszynowni, nie na zewnątrz (P-233).
- W R-AUT łącznik RĘKA dla kuchni i przycisk dla przejścia przy schodach. W szafie IT leży zapasowy boneIO ESP 32x10A z kopią programów (P-235).
