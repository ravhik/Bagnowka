# 1.06 — Garderoba rodziców

- **Status ogólny:** `D1_PRZYJĘTA — KONCEPCJA_DO_AKCEPTACJI` (2026-12-19). Inwestor przyjął **D1**: ścianki działowe przy garderobie zastąpione zabudową meblową, tak jak w wiatrołapie 1.01/1.12 (P-145). Wprowadzone do modelu domu: `budynek.yaml` (SW16 usunięta, SW15 skrócona do odcinka przy łazience, D-1.06 kasetowe w ścianie meblowej, granice 1.06 | 1.07) i `pokoj.yaml` (G01, G02 na docelowych pozycjach, ściany meblowe ZG-S, ZG-W1, ZG-W2). Obrys garderoby z modelu: 4,73 m².
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI.** Arkusze wspólne z sypialnią 1.07: `F-1.06_1.07_01_Rzut` (1:20) i `F-1.06_1.07_02_Rozwiniecia` (1:25, widoki E, F, G) w parach `.pdf` + `.dwg`.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI.** `06a_Garderoba_Wieczor` — otwarte zabudowy G01/G02 z LED pod półkami.
- **Bramka 3 — Instalacje (`03_instalacje/`):** arkusze K1 niżej, do uzgodnień po akceptacji Bramek 1 i 2. Propozycje: GN55 h 1,10 w G02 (przy h 0,30 byłoby za cokołem), GN56 i Ga2 na ścianie meblowej ZG-S, CZ2 w osi przejścia (dziś nad zabudową G02 — zasłonięty).

## Ściany murowane czy zabudowa? — wybrana zabudowa meblowa (D1 przyjęta 2026-12-19)
| | Ścianki murowane wg PB | Zabudowa meblowa (propozycja) |
|---|---|---|
| Powierzchnia garderoby | 4,44 m² | **4,74 m²** |
| Przejście między szafami | 1008 mm | **1100 mm** (szuflada 500 + osoba) |
| Drzwi kasetowe (wytyczna) | kaseta w murze SW15 przy łazience | **kieszeń w ścianie meblowej ZG-W**, bez kucia |
| Od przejścia sypialni | tynk | **ściana dębowa F2 z lustrem 600 × 1900** — przedłużenie linii dębu |
| Od sypialni | tynk | **boazeria BZ** owinięta z łóżka |
| Wykonawca | murarz + tynkarz + stolarz | jeden stolarz, jak w 1.01/1.12 |
| Akustyka | lepsza | słabsza (wełna 24 mm, uszczelki) — w obrębie apartamentu rodziców akceptowalna |
| Formalności | — | zmiana PB do wiadomości autora; ścianki nienośne — potwierdzić z PW K |

Zostają murowane: SW14 (do łazienki 1.05) i SW15 przy łazience (y −11,12…−9,90).

## Zabudowa
- **ZG-W** (gr. 100: 18 + 64 + 18) od przejścia, dąb F2, kieszeń drzwi kasetowych 800 × 2100 (światło 760), lustro.
- **ZG-S** (gr. 60: 18 + wełna 24 + 18) od sypialni, plecy G01.
- **G01** (płd.) 2060 × 600, otwarta: drążki podwójne | drążek długi | 4 szuflady F4 + półki, LED Ga2.
- **G02** (płn.) 2060 × 600, otwarta: półki na buty | 4 szuflady + półki | drążek długi, LED Ga1.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.06](03_instalacje/CO-1.06_Podlogowka.pdf), pętle CO02.07, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.06 K1](03_instalacje/IS-1.06_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.06 K1](03_instalacje/IE-1.06_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Czujnik TS06 przeniesiony ze ściany meblowej do murowanej ściany SW15 od strony sypialni (P-231).
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234).
