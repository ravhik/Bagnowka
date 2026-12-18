# 1.07 — Sypialnia rodziców

- **Status ogólny:** `KONCEPCJA_DO_AKCEPTACJI` (2026-12-18). Ściana TV i szafa w przejściu w jednej linii dębu, TV Sony 75″ naprzeciw łóżka, boazeria dębowa z LED za łóżkiem, kinkiety z ruchomą głowicą, LED nocny z czujnikami ruchu. Pięć decyzji D1–D5 czeka na inwestora.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI.** Arkusze A1 w parach `.pdf` + `.dwg` (wspólne z garderobą 1.06):
  - `F-1.06_1.07_01_Rzut` (1:20): rzut z kreskowaniem murów, zabudowami, łukami otwierania drzwi i skrzydeł szafy, wymiarami w mm, oś TV = oś łóżka, droga nocna, nakładka punktów EL/SH (zmiany oznaczone `*`), zestawienie 19 pozycji, ergonomia (wymiary i 9 scenariuszy z ludźmi), tabela decyzji;
  - `F-1.06_1.07_02_Rozwiniecia` (1:25): widoki A (ściana TV + szafa), A1 (szafa — wnętrze), B (ściana łóżka), C (okno, karnisz), D (ściana płn.), E (przejście — drzwi kasetowe i lustro), F/G (zabudowy garderoby) + detale 1:5: S1 krawędź boazerii z LED, S2 konsola i panel TV, S3 cokół szafy z LED nocnym;
  - `PT02-W05.pdf` — poprzedni szkic, zostaje do czasu akceptacji.
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI.** Wizualizacje Cycles z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/syp_dane.py`):
  - `07a_Sypialnia_Sciana_TV_Wieczor` — widok z łóżka na ścianę TV, LED SM7/SM5c, szafa w linii dębu;
  - `07b_Sypialnia_Lozko_Wieczor` — boazeria z LED SM8, kinkiety, wiszące szafki nocne;
  - `07c_Przejscie_LED_nocny` — noc: LED w cokole szafy i pod konsolą (PIR08);
  - `07d_Sypialnia_Dzien`, `07e_Przejscie_Szafa_Dzien` — dzień;
  - `02_Sypialnia_Dzien`, `02b_Sypialnia_TV_Wieczor` — poprzedni szkic PT02.
- **Bramka 3 — Instalacje (`03_instalacje/`):** czeka na zamrożenie Bramek 1 i 2. Propozycje zmian 29 punktów są w `syp_dane.PUNKTY` i na rzucie; `punkty_parter_baza.json` bez zmian.

## Rozwiązanie (skrót)
- **Ściana zachodnia jako jedna linia:** szafa SZ-P w przejściu (6 skrzydeł 560 F4 otwieranych + stała blenda 100 z łącznikiem KL8). Dębowy bok szafy przechodzi w panel TV od podłogi do stropu (frezy co 632 symetrycznie do osi TV), dalej wisząca konsola F4 pod TV. LED nocny biegnie jedną linią: cokół szafy (SM5a) + spód konsoli (SM5c).
- **TV Sony BRAVIA 75″** na płaskim panelu, bez wnęki, oś ekranu +1,25. Odległość oczu z łóżka 3,49 m, kąt 27°. Gniazdo GN12 za TV, także do Ambilight DIY.
- **Za łóżkiem boazeria dębowa h 1,30 z LED SM8** w górnej krawędzi (światło na ścianę), owinięta na ścianę płn. Wybrana zamiast tapety: zagłówek jej nie przetrze, łączy się z panelem TV, mieści gniazda, łączniki i kable kinkietów bez kucia.
- **Szafki nocne wiszące** (h +0,25…+0,55) z LED nocnym SM9 i czujnikiem ruchu PNO pod spodem, działają tylko nocą. Nad nimi **kinkiety** z ruchomą głowicą do czytania i światłem w górę, h 1,15.
- **Karnisz** w maskownicy od ściany do ściany, LED SM4 ściemniany, zasłony zaciemniające, napęd N4.

## Decyzje dla inwestora (rekomendacja w nawiasie)
- **D1** — garderoba 1.06 w zabudowie meblowej zamiast ścianek SW16 i SW15 (TAK) — zob. `1.06/STATUS.md`.
- **D2** — drzwi D-1.07 z zawiasami po stronie wsch. (TAK). W wariancie PB otwarte skrzydło blokuje 2 pierwsze skrzydła szafy; drugie otwiera się tylko na ok. 34°. `budynek.yaml` zmieniony dopiero po akceptacji.
- **D3** — boazeria z LED zamiast tapety (TAK).
- **D4** — TV na płaskim panelu + konsola wisząca zamiast komody (TAK).
- **D5** — kinkiety z ruchomą głowicą + LED nocny pod szafkami z czujnikami ruchu; zastępują LN02 i PNO02 bez nowych wyjść boneIO (TAK).

## Błędy w bazie punktów wykryte przy projekcie (do poprawy w Bramce 3)
- KL8 w świetle drzwi D-1.07; N4 i N3 w świetle / przy ościeżu okna O4; TH02 nie leży na ścianie. Nowa reguła KP-01/KP-02 (`Srodowisko/narzedzia/pt2/kontrola_punktow.py`, test `Srodowisko/testy/test_kontrola_punktow.py`) wykrywa ten typ błędu. W innych pomieszczeniach znalazła także KL2 (1.02, w świetle D-1.07) oraz N1 i N2 (1.04, w świetle okien).
- Niespójność kanałów RPral/PWM2: w `punkty_parter_baza.json` SM4 ma CH3-4, SM7 CH6-7, a w `elektryka_sh.yaml` SM4 CH1, SM7 CH4-5. Do uzgodnienia w Bramce 3. Propozycja: SM7 na jednym kanale 2700 K, SM8 na zwolnionym kanale — liczba kanałów bez zmian.

## Do potwierdzenia przed produkcją
- Wymiary posiadanego łóżka Tapirobek (pomiar z natury) i prześwit pod łóżkiem dla robota sprzątającego.
- Model TV Sony (BRAVIA 7 / 8), wymiary i rozstaw VESA z karty producenta.
- Nośność kotew konsoli i szafek nocnych w SW18 / SZ17.

## Uwagi inwestora (do wpisania / doprecyzowania)
- _(Wpisz tutaj decyzje i poprawki dla tego pomieszczenia)_
