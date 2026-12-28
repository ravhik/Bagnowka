# 1.06 — Garderoba rodziców

- **Status ogólny:** `ZATWIERDZONY` przez inwestora 26.12.2026 (rev. 8, P-240: na jego prośbę dwa szerokie segmenty na stronę zamiast trzech): zabudowa przerobiona według uwag inwestora, na dole szuflady, wyżej półki z LED, bez drążków. Wieszaki są w szafie `SZ-P` w przejściu. Ścianki działowe przy garderobie zastąpione zabudową meblową jak w `1.01/1.12` (P-145): `budynek.yaml` (`SW16` usunięta, `SW15` skrócona do odcinka przy łazience, `D-1.06` kasetowe w ścianie meblowej) i `pokoj.yaml` (`G01`, `G02`, `ZG-S`, `ZG-W1`, `ZG-W2`). Obrys garderoby z modelu: `4,73 m²`.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA** (arkusze rev. 9). Arkusze wspólne z sypialnią `1.07`: `F-1.06_1.07_01_Rzut` (1:20) i `F-1.06_1.07_02_Rozwiniecia` (1:25, widoki E, F, G) w parach `.pdf` + `.dwg`.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA.** [06a_Garderoba_Wieczor.png](02_wnetrze/06a_Garderoba_Wieczor.png) (1920 px Cycles GPU, odświeżony 26.12.2026 — otwarte zabudowy `G01/G02` z LED pod półkami, natynkowe oprawy `Ga3a/Ga3b` P-229, czyste narożniki okna `O8`).
- **Bramka 3 — Instalacje (`03_instalacje/`):** **ZATWIERDZONE** (do podpisu branżowego). Komplet punktów w `punkty_parter_baza.json` (bez gwiazdek propozycji): `GN55` i `GN56` h `1,20` nad blatem, `Ga1` w `G02`, `Ga2` na `ZG-S`; LED pod półkami ok. 75 W, zasilacz 24 V 100 W na górnej półce `G02`, załączany z lampami `Ga3` czujnikiem `CZ2`, `CZ2` i `Ga3a/Ga3b` natynkowe pod stropem `+2,80 m` (P-229).

## Ściany murowane czy zabudowa? — wybrana zabudowa meblowa (D1 przyjęta 2026-12-19)
| | Ścianki murowane wg PB | Zabudowa meblowa (propozycja) |
|---|---|---|
| Powierzchnia garderoby | 4,44 m² | **4,74 m²** |
| Przejście między szafami | 1008 mm | **1100 mm** (szuflada 500 + osoba) |
| Drzwi kasetowe (wytyczna) | kaseta w murze SW15 przy łazience | **kieszeń w ścianie meblowej ZG-W**, bez kucia |
| Od przejścia sypialni | tynk | **ściana dębowa F2 z lustrem 600 × 1900** — przedłużenie linii dębu |
| Od sypialni | tynk | **gładka ściana w kolorze ściany** (P-239) |
| Wykonawca | murarz + tynkarz + stolarz | jeden stolarz, jak w 1.01/1.12 |
| Akustyka | lepsza | słabsza (wełna 24 mm, uszczelki) — w obrębie apartamentu rodziców akceptowalna |
| Formalności | — | zmiana PB do wiadomości autora; ścianki nienośne — potwierdzić z PW K |

Zostają murowane: SW14 (do łazienki 1.05) i SW15 przy łazience (y −11,12…−9,90).

## Zabudowa (rev. 8 — 26.12.2026)
- **ZG-W** (gr. `100`: `18 + 64 + 18`) od przejścia dąb `F2` `0…2800`, kieszeń drzwi kasetowych `800 × 2100` (światło `760`), lustro `600 × 1900`. Narożnik `R = 150 mm` w kolorze ściany, na styku z dębem szczelina cienia 3 mm.
- **ZG-S** (gr. `100`: `40` okładzina GK malowana jak ściany + `60` rdzeń z wełną `24`) od sypialni gładka `0…2800`, od garderoby plecy `G01`.
- **G01** (płd.) `2060 × 600`, otwarta, 2 równe moduły po ok. 1 m: na dole po 4 szerokie szuflady F4, blat +1,09, wyżej półki 25 mm na 1,40 / 1,75 / 2,10 / 2,40 cofnięte 80 mm, LED pod każdą (`Ga2`).
- **G02** (płn.) `2060 × 600`, otwarta, 2 równe moduły po ok. 1 m: na dole po 4 szerokie szuflady F4, blat +1,09, wyżej półki 25 mm na 1,40 / 1,75 / 2,10 / 2,40 cofnięte 80 mm, LED pod każdą (`Ga1`).

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.06](03_instalacje/CO-1.06_Podlogowka.pdf), pętle CO02.07, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.06 K1](03_instalacje/IS-1.06_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.06 K1](03_instalacje/IE-1.06_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Czujnik TS06 przeniesiony ze ściany meblowej do murowanej ściany SW15 od strony sypialni (P-231).
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234).

## Alarm i czujniki · 28.12.2026

- Okno stałe: zamiast kontaktronu KT06 czujka zbicia szkła (P-289).
