# Podłogówka — dane domu i pułapki

## Okna do podłogi (zasada P-02)
Źródło: `petle_podlogowe.okna_do_podlogi(pom)`, stan modelu 2026-12-20. Po zmianie otworów uruchomić ponownie.

| Pomieszczenie | Przeszklenie | Ściana | Szerokość |
|---|---|---|---|
| 1.01 | Dz1, drzwi wejściowe z doświetlem | płn. | 1,98 m |
| 1.03 | O3-1.03 | płn. | 0,80 m |
| 1.04 | O4-1.04 | płn. | 1,10 m |
| 1.04 | O3-1.04 | wsch. | 0,90 m |
| 1.05 | O3-1.05 | wsch. | 0,84 m |
| 1.06 | O8-1.06 | wsch. | 0,80 m |
| 1.07 | O4-1.07 (HS) | płd. | 1,90 m |
| 1.09 | O5 | płd. | 2,75 m |
| 1.10 | O6 (HS) | płd. | 3,00 m |
| 1.11 | O7, drzwi tarasowe | płd. | 1,00 m |

Okna poddasza (O8, O9) zaczynają się 0,30 m nad posadzką, więc P-02 ich nie obejmuje. Przy projekcie pokoju zapytać inwestora, czy też zagęścić.

## Pomieszczenia do przerobienia (wyłączenia sprzeczne z P-01 albo brak strefy przy oknie)
| Pomieszczenie | Stan w `ogrzewanie_co.yaml` / PW IS |
|---|---|
| 1.01 / 1.12 | CO02.01 „bez pętli pod E10–E12” |
| 1.03 | CO02.02: pola pod pralką, suszarką i szafą wyłączone w PW IS; brak strefy przy O3-1.03 |
| 1.05 | CO02.05 obejmuje całą posadzkę; brak strefy przy O3-1.05 (pokój zatwierdzony — zmiana za zgodą inwestora) |
| 1.06 | CO02.07 „pas wolny między G01 a G02” |
| 1.07 | CO02.08 „bez B01”; brak strefy przy O4-1.07 |
| 1.08 | CO02.10: w PW IS wyłączone pola przyborów |
| 1.09 | CO02.12, CO02.13: brak strefy przy O5; przy kominku obowiązują odległości od paleniska |
| 1.10 | CO01.01 „bez pętli pod ZS”; brak strefy przy O6 |
| 1.11 | CO01.03 „bez pętli pod KA / KB / KC”; brak strefy przy O7 |
| poddasze | PD11: pola zmniejszone po wyłączeniu zabudów |

1.04 jest zrobione (IS-1.04, 2026-12-20) i służy za wzór. Bez pętli zostają według PW IS: 1.02 (grzeją dojścia), 1.13 (spiżarnia chłodna) i 1.14.

## Parametry z PW IS
PE-Xa 16×2 z EVOH, promień gięcia 80 mm, zasilanie 36 °C przy −22 °C, schłodzenie 4–8 K, jastrych min. 45 mm nad rurą, pętla ≤ 100 m. Opór okładziny: gres 0,02, panele z podkładem 0,10, deska 0,10–0,11 m²K/W. PN-EN 1264 dopuszcza w strefie brzegowej do 35 °C, ale panele i drewno zwykle 27–29 °C — decyduje karta okładziny.

## Pułapki
- Pętla kończąca się na krawędzi okna: rury zawracają w głąb pokoju i przy ościeżu zostają 1–2 rury zamiast 8. Mierzyć przy 5, 50 i 95 % szerokości okna — robi to `rozstaw_przy_oknie`.
- W modelu domu przeszklenia mają typy `okno`, `przeszklenie`, `drzwi_tarasowe`; filtr po samym `okno` pomija salon, jadalnię i kuchnię.
- Rozstaw 50 mm przy promieniu 80 mm jest możliwy tylko w ślimaku. Meander wymaga zawrotów szerszych niż rozstaw.
- Na poddaszu nie prowadzić rur nad podciągami Poz-0.1 i Poz-0.3 (wystają ponad płytę, PW IS §5.3).
- Dojścia prowadzić otworami drzwiowymi w osłonach na dylatacji, nie przez ściany nośne.
- Położenie rozdzielacza czytać z `budynek.yaml`, nie wpisywać na stałe — zmienia się razem z pralnią.
- Rury pod meblami nie oznaczają mocy pod meblami: bez redukcji bilans wychodzi zbyt optymistyczny.
