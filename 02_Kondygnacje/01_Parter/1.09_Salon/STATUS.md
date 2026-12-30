# 1.09 — Salon S1

**22.12.2026 · Inwestor zaakceptował wariant S1, etap 2. Bramki 1 i 2 zamknięte.** [Album 10 stron](S1/Salon_S1.pdf) · [Raport i rejestr zmian](S1/RAPORT_S1_etap_2.md)

| Etap | Bieżące opracowanie | Stan |
|---|---|---|
| Funkcja | [Rzut i klawisze](S1/01_funkcja/F-1.09_01_S1_Rzut.pdf), [ściana TV](S1/01_funkcja/F-1.09_02_S1_Sciana_TV_i_kominek.pdf), [warianty](S1/01_funkcja/F-1.09_03_S1_Warianty_i_sofy.pdf) | Zatwierdzono układ z sofą Sofia, podnóżkiem i fotelikiem przy podłokietniku. Zawias O5 od FIX do potwierdzenia. |
| Wnętrze | [6 widoków](S1/02_wnetrze) | Zatwierdzono wiszącą szafkę RTV, matowy panel TV i koncepcję oświetlenia z czterema scenami. |
| Instalacje | [Oświetlenie i sterowanie S1](S1/03_instalacje/IE-1.09_S1_Oswietlenie_i_sterowanie.pdf), [punkty K1](03_instalacje/IE-1.09_K1_Elektryka_SmartHome.pdf), [podłogówka](03_instalacje/CO-1.09_Podlogowka.pdf), [woda i rekuperacja K1](03_instalacje/IS-1.09_K1_Woda_Kanalizacja_Rekuperacja.pdf) | Uzgodniono położenie PIR03 i KL24. Bramka 3 otwarta do zakończenia koordynacji branżowej. Bez zgody na montaż. |

Każdy arkusz ma obok plik DWG.

## Ustalenia inwestora

- 21.12.2026 — pięć miejsc, nowe meble, Sofia 340 × 103 z szezlongiem od strony okna i podnóżkiem, TV 85″ na start z rezerwą na 100″, stereo, rezerwa subwoofera, karnisz LED z zasłoną i żaluzja.
- 22.12.2026 — wariant S1, PIR przy styku kominka i ściany TV, klawisze przy jadalni. Prosta zabudowa, dyskretne światło bez olśnienia.
- 22.12.2026 — akceptacja koncepcji S1 z albumu w wersji Git `65bf459`. Oznaczenie „do akceptacji” na arkuszach S1 pochodzi sprzed tej decyzji.

- 25.12.2026 — klimatyzator W3 w jadalni, na ścianie WC, chłodzi salon i całą strefę dzienną (P-198). Kominek bez rozprowadzania gorącego powietrza, szczelny wkład z powietrzem z zewnątrz (P-199).

## Do koordynacji

- Wybrać model wkładu i komin przed betonowaniem.
- Przy stole rozłożonym do 3400 mm sprawdzić dostęp do KL24 z zajętym skrajnym krzesłem. Wąską choinkę zaleca się ustawić przy O5. Przy O6 blokowałaby obsługę KL24.
- Potwierdzić mocowanie RTV i wentylację sprzętu, dobrać oprawy i sprawdzić olśnienie. Wykonać próbę PIR03 przy rozpalonym kominku i odsuniętej zasłonie. Uzgodnić rezerwę DIM2 oraz pełne trasy i obliczenia ogrzewania zgodnie z raportem S1.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.09](03_instalacje/CO-1.09_Podlogowka.pdf), pętle CO01.07, CO01.08, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.09 K1](03_instalacje/IS-1.09_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Klimatyzacja: salon chłodzi W3 w jadalni. Arkusze [IS-K1](../../Klimatyzacja/IS-K1_Klimatyzacja_parter.pdf), [IS-K2](../../Klimatyzacja/IS-K2_Klimatyzacja_poddasze.pdf), [IS-K3](../../Klimatyzacja/IS-K3_Klimatyzacja_podejscia.pdf), [IS-K4](../../Klimatyzacja/IS-K4_Klimatyzacja_rozwiniecia.pdf), [IS-K5](../../Klimatyzacja/IS-K5_Klimatyzacja_detale.pdf), [IS-K6](../../Klimatyzacja/IS-K6_Klimatyzacja_materialy_i_proby.pdf).
- Elektryka i Smart Home: [IE-1.09 K1](03_instalacje/IE-1.09_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Podłoga: deska (P-220). Gniazdo GN85 na lampki świąteczne włącza scena (P-216).
- Legowisko psa odłożone, psa na razie nie ma (P-221).
- Tablet PN3 przy telewizorze usunięty razem z przewodem, bez zaślepki. Główny panel domu wisi na ścianie WC od jadalni (P-231).
- Czujnik temperatury ukryty w puszce za zaślepką ze szczelinami, bez pokrętła (P-231): TS08 i TH03 w ramce KL24 na wysokości 110 cm (P-281), ściana zachodnia, ponad 2 m od wkładu kominka. Ściana jest zewnętrzna, więc puszkę trzeba uszczelnić i ocieplić od tyłu.

## Zmiana · 28.12.2026 (P-283)

- Czujnik `TH03` wpięty do `RG/IO1` zamiast `R-AUT/IO1`, bo magistrala przekraczała 30 m. Zmienione arkusze: `IE-1.09_K1`, `IE-1.09_S1`.

## Zmiana · 28.12.2026 (P-284, P-285, P-287)

- Kominek: przy posadzce wnęka 12 × 12 cm od południa i zachodu, z LED `S5` ściemnianym razem ze scenami salonu (`R-AUT/PWM2.CH5`, zasilacz LZ-S w szafce RTV). Zabudowa stoi na cofniętej stalowej ramie.
- Powietrze regulowane ręczną dźwignią wkładu, bez automatycznej przepustnicy (28.12.2026). Rura Ø120 z powietrzem z zewnątrz zostaje. Dźwignia ma zamykać dopływ do końca, potwierdza dostawca.
- Bez wentylatora spalin i bez rury na dach (decyzja inwestora 28.12.2026).
- Klawisze `KL24` k5 i k6 oraz napędy N5 i N6 przeszły na `R-AUT/IO1`.
- Do potwierdzenia: wymiary i podstawa wkładu, temperatura we wnęce, dźwignia powietrza (dostawca), dobór komina i ciągu (kominiarz).

## Alarm i czujniki · 28.12.2026

- PIR03 na ścianie przy kominku, 300 mm od obudowy, patrzy na okno tarasowe O5; wkład poza polem widzenia (P-299).
- DET06 tylko dym, 2,7 m od wkładu. Czad: DET14 nad klawiszami KL24, H 1500 (P-291).
- Wizualizacje pokazują jeszcze czujkę przy kominku.

## Zmiana · 29.12.2026 (P-327)

- Dwa nawiewy po 45 m³/h: 12300 / −15060 i 12300 / −16650, ponad 1 m od czujki dymu i 1,5 m od miejsc na kanapie.

## Zmiana · 29.12.2026 (P-331)

- KL24: ramka 4-krotna kaszmir, od lewej TH03, TS08, TP4.01 (światło), TP2.01 (osłony). Oś i wysokość całego zestawu bez zmian.
- Żaluzja N5 nie zjeżdża przy otwartych drzwiach salonu: KT08 → INT-IORS → IO1.DI21.
- Dwuklik k1 daje scenę Relaks, k2 scenę Film (przez Home Assistant).
- KL24 ma dwa przewody Cat.6: C416 (światło) i C509 (osłony, 5 wolnych żył). Podświetlenia klawiszy nie ma (P-332).
- Pełna tabela klawiszy, zamówienie i bilans żył: [Sterowanie strefy dziennej](../1.10_Jadalnia_schody/03_instalacje/Sterowanie_strefy_dziennej.md). Działanie na prawdziwych modułach niesprawdzone.

## Zmiana · 30.12.2026 (P-333)

- **Usunięto `KL11`** (przewód `C083` w `kable_usuniete`) — sterowanie salonu i osłon przeniesione na ścianę WC (`KL10`) i do kuchni (`KL25`).
- **`KL24` zredukowany do pojedynczego klawisza** `TP1.01/142` w ramce `TR1/142` (ściana zachodnia, oś `Y = -13335`, `H +1100`): obsługuje wyłącznie LED salonu (`S3, S4, S5` — krótko zał./wył., długo ściemnianie, dwuklik scena Film). Czujnik temperatury `TS08` schowany **w puszce pod mechanizmem klawisza `KL24`** (niewidoczny).
- **`TH03` (CO₂/RH/T)** przeniesiony z ramki `KL24` jako niewidoczna sonda w skrzynce rozprężnej wywiewu `W-1.11` (dostęp po wyjęciu anemostatu). Na wizualizacjach i w Spacerze 3D usunięto widoczne puszki/zaślepki dla wszystkich czujników ukrytych.
- **Nowy układ lamp sufitowych salonu (`S1`)**: usunięto rozdzielenie `S2a`/`S2b` — wszystkie 4 oprawy ogólne `S1a–S1d` w jednej spójnej osi `X = 11120` (z rytmem 1350 mm wspólnym z `J4d` w jadalni) + kierunkowy akcent `S1b` na kominek pracują na jednym obwodzie ściemnianym `DIM1.O1 (S1)`.
- **Gniazdo `GN59`** przeniesione na normalną wysokość: **30 cm od rogu SW salonu i 30 cm od podłogi** (`[9275, -17005, 300]`); gniazdo `GN16` wyrównane w osi `KL24`/`DET14` (`Y = -13335`).
- Odświeżono wszystkie 7 wizualizacji `S1` (`S1/02_wnetrze/`), album [Salon_S1.pdf](S1/Salon_S1.pdf), arkusze [F-1.09_01](S1/01_funkcja/F-1.09_01_S1_Rzut.pdf), [IE-1.09_S1](S1/03_instalacje/IE-1.09_S1_Oswietlenie_i_sterowanie.pdf), [IE-1.09_K1](03_instalacje/IE-1.09_K1_Elektryka_SmartHome.pdf) (w parach PDF + DWG) oraz model IFC i Spacer 3D.

## Zmiana · 30.12.2026 (P-334)

- **Kominek narożny zaoblony (`R = 80 mm`) i zagłębiony (`80 mm`) + pionowy LED `S6`:**
  - Obudowa cofnięta o `65 mm` w stronę ściany TV (`X = 11590…13445`) za skrzydełko GK ściany WC z ukrytym pionowym LED `S6` (`2,70 m`, `18 W`, `3000 K`, `R-AUT/PWM2.CH6`, zasilacz `LZ-S` — obciążenie `113/150 W = 75,3 % ≤ 80 %`, kabel `C510`; sterowany lokalnie z `S3–S5` klawiszami `KL24.k1` i `KL10.k4` oraz z `HA1`).
  - Narożnik SW kominka zaoblony **`R = 80 mm`** w pionowych szkliwionych płytkach *zellige/kit-kat* (`~24 × 250 mm`) aż do sufitu `+2,80 m`; wkład `BeF Home Feel 7 CL` (`657 × 460 mm`) zagłębiony `80 mm` w czarnej stalowej wnęce (zostaje `93 mm` izolowanego słupka do wnęki na drewno); pod paleniskiem niepalna ława/parapet ze spieku trawertynowego `Ś9` (`+0,395…+0,425 m`, `R = 90 mm`, nawis `10 mm`, usunięta zdublowana półka dębowa na `+1,05 m`); pod spodem ciągłe płytki `P1` i `LED S5`.
- Odświeżono arkusze [F-1.09_01](S1/01_funkcja/F-1.09_01_S1_Rzut.pdf), [F-1.09_02](S1/01_funkcja/F-1.09_02_S1_Sciana_TV_i_kominek.pdf), [IE-1.09_S1](S1/03_instalacje/IE-1.09_S1_Oswietlenie_i_sterowanie.pdf), [IE-1.09_K1](03_instalacje/IE-1.09_K1_Elektryka_SmartHome.pdf) (PDF + DWG) oraz `PT03` i IFC. Widok 3/4 zaoblonego kominka: [25_kominek_zaoblony_zellige.png](../1.10_Jadalnia_schody/02_wnetrze/25_kominek_zaoblony_zellige.png).
