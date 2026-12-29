# 1.13 — Spiżarnia

- **Status ogólny:** `ZATWIERDZONY` (wariant **v7b**, zaakceptowany przez inwestora 26.12.2026: usunięta gruba blenda przy lodówce — symetryczne cienkie boczki `19 + 19 mm`; drzwi pivotowe `KB-2` `100 × 220 cm` z frontami `50 + 50 cm`, osią `24 cm` po stronie lodówki — skrzydło chowa się w 100 % w grubości tunelu; po lewej za ogonem 6 płytkich półek dębowych, po prawej od strony piekarnika 6 płytkich półek dębowych `50 × 15 cm` w przejściu za stałym 18 cm panelem `KB-3`; na `KB-3` jedyny włącznik kuchni `KL25` w kolorze kaszmirowym `OSP_KASZMIR` dopasowanym do frontów `F4`, gładki dębowy panel `ZS-0` pod schodami bez włącznika; włącznik `KL-Sp` bezpośrednio wewnątrz spiżarni na ścianie `SW05a` `13,5 cm` od progu; otwór `D4` `80 × 222 cm` zgodny z bazowym PB; blat `U` na wszystkich 3 ścianach, 4 długie ciągłe półki `181 cm` z ciągłym LED-em `Sp2a/b/c` po całości, pusta ściana za lodówką bez półek i bez pionu `S1`; `CZ4` poza podciągiem `Poz-0.5`; stały wywiew `50 m³/h` 2 kanały `P-237`).
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA (v7b)**
  - `F-1.13_01_Rzut.{pdf,dwg}` (rzut wykonawczy `1:20` A2: fronty `45+45 (19+19) | 50+50 pivot L | 18 panel KB-3 z KL25 kaszmir | 60 piekarnik | 24 gładki dąb ZS-0`, oś pivotu `24 cm` przy lodówce + 6 półek L za ogonem + 6 półek P w przejściu przy piekarniku, otwór `D4` `800 × 2220` zgodny z PB, światło przejścia `737 mm`, przejście kuchenne `953 mm`, blat `U` `W: 50 / N: 50 / E: 60 cm` z przejściem `1470 mm`, wolny blat przed `O11`, otwarte narożniki `NW`/`NE`, pusta ściana za lodówką, `0` kolizji w 45 ruchach, `KL25` 0 % zasłonięte, nakładka punktów),
  - `F-1.13_02_Rozwiniecia.{pdf,dwg}` (wszystkie 4 ściany spiżarni `1:20` A2: Widok A wschód `PE` z chłodziarką podblatową SE i 4 półkami `181 cm`, Widok B zachód `PW` z mikrofalówką na blacie `+91` i 4 półkami `181 cm`, Widok C północ `O11` z 2 ciągłymi półkami `U` nad oknem, Widok E pusta ściana za lodówką z `KL-Sp` oraz Widok D elewacja kuchni `KB` `45+45 | 50+50 pivot | 18 KL25 | 60 piekarnik`),
  - `23_rzut_P4_F.png` (fotorealistyczny rzut 3D z góry całej kuchni, jadalni i spiżarni).
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA (v7b)** — 6 fotorealistycznych wizualizacji `Cycles` (`2100 px`, `170` próbek, PBR Poly Haven):
  - `12a_drzwi_zamkniete.png` (kuchnia: czysty rytm frontów `45+45` bez grubej blendy `| 50+50 | 18` z dyskretnym kaszmirowym `KL25` `| 60 | 24` gładki dąb `ZS-0`, białe tuby natynkowe `P-229`, bez `HA1` `P-231`),
  - `12b_drzwi_w_polowie.png` (drzwi pivotowe otwarte na `45°` w stronę lodówki — po lewej za ogonem `24 cm` 6 wąskich półek dębowych, po prawej od strony piekarnika 6 płytkich półek dębowych `50 × 15 cm` w przejściu),
  - `13_przejscie_i_polki.png` (drzwi pivotowe otwarte na `90°` w stronę lodówki — skrzydło chowa się w grubości tunelu, zbliżenie na kaszmirowy `KL25` i widok na pusty blat pod oknem `O11`),
  - `18_spizarnia_blat.png` (blat `U` pod oknem `O11` i po wschodzie, pusto przed oknem, otwarta półka `PB-U` bez przegród, 4 skrzynki na warzywa, długie półki `181 cm` + 2 ciągłe półki `U` nad oknem z LED `Sp2a/Sp2b`),
  - `19_spizarnia_regal.png` (ściana zachodnia `50 cm` z mikrofalówką na blacie, otwartą półką `PB-U`, 4 długimi półkami `181 cm` i ciągłym LED `Sp2c` po całości),
  - `20_spizarnia_strefa_drzwi.png` (widok od wnętrza na wyjście: po lewej 6 półek tunelowych od strony piekarnika, zamknięte skrzydło pivotowe z czarnym pochwytem, po prawej całkowicie pusta, gładka ściana za lodówką z białym włącznikiem `KL-Sp`).
- **Bramka 3 — Instalacje (`03_instalacje/`):** **ZATWIERDZONA POKOJOWO (v7b)**
  - `IE-1.13_Elektryka_SmartHome.{pdf,dwg}` (`Sp1`/`CZ4`/`DET03` natynkowe na stropie `+2,80 m` `P-229`, `CZ4` na `y = -8120` poza podciągiem `Poz-0.5`, 3 ciągłe profile LED `Sp2a + Sp2b + Sp2c` po całości nad blatem `U`, `KL-Sp` wewnątrz spiżarni na `SW05a` `13,5 cm` od `D4` skrętką U/UTP Cat.6 `C484` `P-234`, `KL25` kaszmirowy na panelu `KB-3` — skoordynowane również na `IE-1.10` i `IE-1.11`, `GN29` nad blatem zach. `+1100` `RA-Q27`, `GN27` za otwartą półką przy chłodziarce SE `+460` `RA-Q08`, `GN28`/`GN83` `RA-Q26`),
  - `CO-1.13_Dojscia_petli.{pdf,dwg}` (rew. 3: pomieszczenie chłodne bez podłogówki — decyzja z 25.12.2026; 5 par rur tranzytowych w otulinie z `CO01` w garażu przez mur pod `O11` i czysto przez światło otworu `D4` `4900..5700`, `x = 4980/5180/5280/5380/5480`, `0` kolizji ze ścianami; skoordynowane również na `CO-1.11`),
  - `IS-1.13_K1_Woda_Kanalizacja_Rekuperacja.{pdf,dwg}` (rew. 3: jedyny, nadrzędny arkusz sanitarny — bez pionu `S1` `P-192`, pełne trasy tranzytowe wody i rekuperacji, stały wywiew `W-1.13` `50 m³/h` 2 kanały płaskie Flat 51 nad stropem w osi `5880 / -7380` przed licem górnych półek `P-237`; przestarzały duplikat `IS-1.13_Sanitarne_Wentylacja` usunięty),
  - `wyciag_instalacji.md` (odświeżony automatycznie przez `scal_dom.py --model`).

## Decyzje inwestora obowiązujące dla 1.13
- **P-192:** brak pionu `S1` w spiżarni (przeniesiony do kotłowni `1.14` → `2.01`).
- **25.12.2026:** pomieszczenie chłodne bez pętli ogrzewania podłogowego.
- **P-229 / P-231 (26.12.2026):** brak sufitu podwieszanego (osprzęt natynkowy na `+2,80 m`); w kuchni obok spiżarni tylko `KL25` (bez `HA1`).
- **P-234 (26.12.2026):** włącznik `KL-Sp` na skrętce `U/UTP Cat.6` kabel `C484`.
- **P-237 (26.12.2026):** wywiew `W-1.13` stałe `50 m³/h`, 2 kanały płaskie Flat 51 nad stropem.
- **v7b (26.12.2026, ZATWIERDZONY):** usunięcie grubej blendy przy lodówce (`19+19 mm`), drzwi pivotowe `100 cm` (`50+50`, oś `24 cm` po stronie lodówki, otwór `D4` `80 cm` zgodny z PB) z 6 półeczkami L za ogonem + 6 półeczkami P w przejściu przy piekarniku za panelem `KB-3` `18 cm`, jedyny włącznik kuchni `KL25` kaszmirowy na `KB-3` (`ZS-0` gładki dąb), `KL-Sp` wewnątrz spiżarni, blat `U` na 3 ścianach, 4 długie półki `181 cm` z LED-em po całości nad blatem, pusta ściana za lodówką.

## Zmiana · 29.12.2026 (P-327…P-329)

- Pod sufitem biegnie rura Ø100 do zaworu W-1.14 w ścianie kotłowni. W tej samej ścianie kratka pęczniejąca EI 30, H 300.
- Drzwi z podcięciem 15 mm i kratką 110 cm².

## Zmiana · 29.12.2026 (P-331)

- Panel KB-3: KL25 w ramce pionowej 90 × 161, dwie puszki głębokości 60 (+1100 i +1171), kable w kanale panelu od strony drzwi, min. 100 mm od korpusu piekarnika. Do sprawdzenia ze stolarzem przed wierceniem.
