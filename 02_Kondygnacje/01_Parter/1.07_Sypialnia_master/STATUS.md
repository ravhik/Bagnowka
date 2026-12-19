# 1.07 — Sypialnia rodziców

- **Status ogólny:** `KONCEPCJA_DO_AKCEPTACJI` (2026-12-19). Decyzje **D1 i D2 przyjęte przez inwestora** i wprowadzone do modelu domu (P-145, P-146). Ściana TV rev. 3: TV Sony 75″ na zabudowie z płyt z halo LED, konsola stojąca z cofniętym cokołem od rośliny do szafy (witryna odrzucona), boazeria dębowa z LED za łóżkiem, kinkiety z ruchomą głowicą, LED nocny z czujnikami ruchu.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI.** Arkusze A1 w parach `.pdf` + `.dwg` (wspólne z garderobą 1.06):
  - `F-1.06_1.07_01_Rzut` (1:20): rzut z kreskowaniem murów, zabudowami, łukami otwierania drzwi i skrzydeł szafy, wymiarami w mm, oś TV = oś łóżka, droga nocna, nakładka punktów EL/SH (zmiany oznaczone `*`), zestawienie 19 pozycji, ergonomia (wymiary i 9 scenariuszy z ludźmi), tabela decyzji;
  - `F-1.06_1.07_02_Rozwiniecia` (1:25): widoki A (ściana TV + szafa), A1 (szafa — wnętrze), B (ściana łóżka), C (okno, karnisz), D (ściana płn.), E (przejście — drzwi kasetowe i lustro), F/G (zabudowy garderoby) + detale 1:5: S1 krawędź boazerii z LED, S2 konsola i panel TV, S3 cokół szafy z LED nocnym;
  - `PT02-W05.pdf` — poprzedni szkic, zostaje do czasu akceptacji.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI.** Wizualizacje Cycles z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/syp_dane.py`):
  - `07a_Sypialnia_Sciana_TV_Wieczor` — ściana TV wieczorem: halo zabudowy TV, konsola „lewitująca” od rośliny do szafy;
  - `07a_Sypialnia_Sciana_TV_Wieczor_wariant_slupek`, `…_wariant_roslina` — warianty porównawcze narożnika przy szafie (zamknięty słupek F4, druga roślina);
  - `07f_Sciana_TV_Seans` — seans: włączony TV, halo SM7 jako światło tła, LED nocny w cokole;
  - `07b_Sypialnia_Lozko_Wieczor` — boazeria z LED SM8, kinkiety, wiszące szafki nocne;
  - `07c_Przejscie_LED_nocny` — noc: LED w cokole szafy i pod konsolą (PIR08);
  - `07d_Sypialnia_Dzien`, `07e_Przejscie_Szafa_Dzien` — dzień;
  - `02_Sypialnia_Dzien`, `02b_Sypialnia_TV_Wieczor` — poprzedni szkic PT02.
- **Bramka 3 — Instalacje (`03_instalacje/`):** czeka na zamrożenie Bramek 1 i 2. Propozycje zmian 29 punktów są w `syp_dane.PUNKTY` i na rzucie; `punkty_parter_baza.json` bez zmian.

## Rozwiązanie (skrót)
- **Ściana TV (rev. 3, po uwagach inwestora 2026-12-18 i 2026-12-19):**
  - mniej drewna — na ścianie TV tylko tynk, F4 kaszmir i akcent sypialni 98A196 z palety projektu (ciemniejsze tło za czarnym ekranem zmniejsza kontrast);
  - TV i zabudowa w osi łóżka; konsola od rośliny przy oknie do boku szafy — jeden poziomy mebel domyka narożnik bez dodatkowej bryły;
  - **zabudowa z płyt za TV** 2400 × 1700 (MDF lakier supermat 98A196) odsunięta 50 mm od ściany; uchwyt TV ukryty w wycięciu 900 × 450 za ekranem; **LED SM7 na tylnym obwodzie** daje halo na ścianie — przy wieczornym oglądaniu działa jak światło tła (mniej męczy oczy, ekran wizualnie większy); szczelina 35 mm za TV zostawia miejsce na Ambilight DIY;
  - **konsola stojąca** 3188 × 350 × 480 (było: wisząca, głęboka 465) z cokołem cofniętym 80 i LED nocnym we wnęce — wygląda na wiszącą; fronty 4 × 650 + 588 ze złączem w osi TV; blat do ściany zakrywa kanał kablowy;
  - **narożnik przy szafach:** witryna z rev. 2 odrzucona — narożnik domyka koniec konsoli (wazon / książki na blacie), bok szafy w kaszmirze; do porównania wyrenderowane: zamknięty słupek F4 i druga roślina (w narożniku daleko od okna — tylko gatunek cieniolubny).
- **Szafa SZ-P** w przejściu: 6 skrzydeł 560 F4 otwieranych + stała blenda 100 z łącznikiem KL8. LED nocny biegnie jedną linią przez cokoły szafy i konsoli (SM5a/c, PIR08).
- **TV Sony BRAVIA 75″**, oś ekranu +1,25. Odległość oczu z łóżka 3,48 m, kąt 27°; nogi łóżka → konsola 1460.
- **Za łóżkiem boazeria dębowa h 1,30 z LED SM8** w górnej krawędzi (światło na ścianę), owinięta na ścianę płn. Wybrana zamiast tapety: zagłówek jej nie przetrze, łączy się z panelem TV, mieści gniazda, łączniki i kable kinkietów bez kucia.
- **Szafki nocne wiszące** (h +0,25…+0,55) z LED nocnym SM9 i czujnikiem ruchu PNO pod spodem, działają tylko nocą. Nad nimi **kinkiety** z ruchomą głowicą do czytania i światłem w górę, h 1,15.
- **Karnisz** w maskownicy od ściany do ściany, LED SM4 ściemniany, zasłony zaciemniające, napęd N4.

## Decyzje dla inwestora (rekomendacja w nawiasie)
- **D1 — PRZYJĘTA 2026-12-19 (P-145):** garderoba 1.06 w zabudowie meblowej zamiast ścianek SW16 i SW15; `budynek.yaml`: SW16 usunięta, SW15 skrócona, D-1.06 kasetowe w ścianie meblowej, granice 1.06 | 1.07 — zob. `1.06/STATUS.md`.
- **D2 — PRZYJĘTA 2026-12-19 (P-146):** drzwi D-1.07 z zawiasami po stronie wsch.; `budynek.yaml` zmieniony (zawias x 15,225). KL8 do przeniesienia w Bramce 3.
- **D3** — boazeria z LED zamiast tapety (TAK).
- **D4** — ściana TV rev. 3: zabudowa z płyt z halo LED, konsola stojąca z cofniętym cokołem od rośliny do szafy (TAK; P-147 do akceptacji).
- **D5** — kinkiety z ruchomą głowicą + LED nocny pod szafkami z czujnikami ruchu; zastępują LN02 i PNO02 bez nowych wyjść boneIO (TAK).

## Błędy w bazie punktów wykryte przy projekcie (do poprawy w Bramce 3)
- KL8 w świetle drzwi D-1.07; N4 i N3 w świetle / przy ościeżu okna O4; TH02 nie leży na ścianie. Nowa reguła KP-01/KP-02 (`Srodowisko/narzedzia/pt2/kontrola_punktow.py`, test `Srodowisko/testy/test_kontrola_punktow.py`) wykrywa ten typ błędu. W innych pomieszczeniach znalazła także KL2 (1.02, w świetle D-1.07) oraz N1 i N2 (1.04, w świetle okien).
- Niespójność kanałów RPral/PWM2: w `punkty_parter_baza.json` SM4 ma CH3-4, SM7 CH6-7, a w `elektryka_sh.yaml` SM4 CH1, SM7 CH4-5. Do uzgodnienia w Bramce 3. Propozycja: SM7 na jednym kanale 2700 K, SM8 na zwolnionym kanale — liczba kanałów bez zmian.

## Do potwierdzenia przed produkcją
- Wymiary posiadanego łóżka Tapirobek (pomiar z natury) i prześwit pod łóżkiem dla robota sprzątającego.
- Model TV Sony (BRAVIA 7 / 8), wymiary i rozstaw VESA z karty producenta.
- Nośność kotew szafek nocnych (SZ17) oraz ramy zabudowy TV i uchwytu TV (SW18); regał kotwiony przeciw wywróceniu.

## Uwagi inwestora (do wpisania / doprecyzowania)
- _(Wpisz tutaj decyzje i poprawki dla tego pomieszczenia)_
