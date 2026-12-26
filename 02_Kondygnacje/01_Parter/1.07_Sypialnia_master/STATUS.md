# 1.07 — Sypialnia rodziców

- **Status ogólny:** `KONCEPCJA_DO_AKCEPTACJI` (2026-12-19). Decyzje **D1 i D2 przyjęte przez inwestora** i wprowadzone do modelu domu (P-145, P-146). Ściana TV rev. 4 wg decyzji inwestora: konsola od zasłon do szafy, roślina na konsoli, zabudowa za TV połączona bokiem z szafą (P-147). Wizualizacje rev. 4 — fotorealistyczne.
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **DO AKCEPTACJI.** Arkusze A1 w parach `.pdf` + `.dwg` (wspólne z garderobą 1.06):
  - `F-1.06_1.07_01_Rzut` (1:20): rzut z kreskowaniem murów, zabudowami, łukami otwierania drzwi i skrzydeł szafy, wymiarami w mm, oś TV = oś łóżka, droga nocna, nakładka punktów EL/SH (zmiany oznaczone `*`), zestawienie 19 pozycji, ergonomia (wymiary i 9 scenariuszy z ludźmi), tabela decyzji;
  - `F-1.06_1.07_02_Rozwiniecia` (1:25): widoki A (ściana TV + szafa), A1 (szafa — wnętrze), B (ściana łóżka), C (okno, karnisz), D (ściana płn.), E (przejście — drzwi kasetowe i lustro), F/G (zabudowy garderoby) + detale: S1 krawędź boazerii z LED (1:5), S2 zabudowa TV i konsola (1:10), S3 cokół szafy z LED nocnym (1:5);
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **DO AKCEPTACJI.** Wizualizacje Cycles rev. 4 (fotorealizm: fornir dębu z porami, podłoga z desek P3, tkaniny, roślina z osobnych liści, HDRI CC0 za oknem — tło poglądowe, kamery poziome z przesunięciem obiektywu, balans bieli jak w aparacie), z tej samej geometrii co rysunki (`Srodowisko/narzedzia/pt2/syp_dane.py`):
  - `07a_Sypialnia_Sciana_TV_Wieczor` — ściana TV wieczorem: halo zabudowy dosuniętej do szafy, konsola „lewitująca” od zasłon do szafy, roślina na konsoli;
  - `07f_Sciana_TV_Seans` — seans: włączony TV, halo SM7 jako światło tła, LED nocny w cokole;
  - `07b_Sypialnia_Lozko_Wieczor` — boazeria z LED SM8, kinkiety, wiszące szafki nocne;
  - `07c_Przejscie_LED_nocny` — noc: LED w cokole szafy i pod konsolą (PIR08);
  - `07d_Sypialnia_Dzien`, `07e_Przejscie_Szafa_Dzien` — dzień;
- **Bramka 3 — Instalacje (`03_instalacje/`):** arkusze K1 niżej, do uzgodnień po akceptacji Bramek 1 i 2. Propozycje zmian 29 punktów są w `syp_dane.PUNKTY`, na rzucie i w bazie punktów.

## Rozwiązanie (skrót)
- **Ściana TV (rev. 4, decyzje inwestora 2026-12-19):**
  - mniej drewna — na ścianie TV tylko tynk, F4 kaszmir i akcent sypialni 98A196 z palety projektu (ciemniejsze tło za czarnym ekranem zmniejsza kontrast);
  - **konsola stojąca** 3623 × 350 × 480 od pakietu zasłony (luz 30 mm) do boku szafy, cokół cofnięty 80 z LED nocnym — wygląda na wiszącą; fronty 3 × 575 + 3 × 626 ze złączem w osi TV i łóżka; blat do ściany zakrywa kanał kablowy;
  - **roślina** w doniczce (np. fikus, ok. 0,8 m) stoi na konsoli przy oknie — najlepsze światło, poza pakietem zasłony;
  - **zabudowa z płyt za TV** 3088 × 1700 (MDF lakier supermat 98A196) odsunięta 50 mm od ściany, bokiem płn. dosunięta do szafy w przejściu; uchwyt TV ukryty w wycięciu 900 × 450 za ekranem; styk dwóch płyt za TV (niewidoczny); **LED SM7 na tylnym obwodzie (3 krawędzie)** daje halo na ścianie — światło tła przy oglądaniu; szczelina 35 mm za TV na Ambilight DIY; TV w osi łóżka.
- **Szafa SZ-P** w przejściu: 6 skrzydeł 560 F4 otwieranych + stała blenda 100 z łącznikiem KL8. LED nocny biegnie jedną linią przez cokoły szafy i konsoli (SM5a/c, PIR08).
- **TV Sony BRAVIA 75″**, oś ekranu +1,25. Odległość oczu z łóżka 3,48 m, kąt 27°; nogi łóżka → konsola 1460.
- **Za łóżkiem boazeria dębowa h 1,30 z LED SM8** w górnej krawędzi (światło na ścianę), owinięta na ścianę płn. Wybrana zamiast tapety: zagłówek jej nie przetrze, łączy się z panelem TV, mieści gniazda, łączniki i kable kinkietów bez kucia.
- **Szafki nocne wiszące** (h +0,25…+0,55) z LED nocnym SM9 i czujnikiem ruchu PNO pod spodem, działają tylko nocą. Nad nimi **kinkiety** z ruchomą głowicą do czytania i światłem w górę, h 1,15.
- **Karnisz** w maskownicy od ściany do ściany, LED SM4 ściemniany, zasłony zaciemniające, napęd N4.

## Decyzje dla inwestora (rekomendacja w nawiasie)
- **D1 — PRZYJĘTA 2026-12-19 (P-145):** garderoba 1.06 w zabudowie meblowej zamiast ścianek SW16 i SW15; `budynek.yaml`: SW16 usunięta, SW15 skrócona, D-1.06 kasetowe w ścianie meblowej, granice 1.06 | 1.07 — zob. `1.06/STATUS.md`.
- **D2 — PRZYJĘTA 2026-12-19 (P-146):** drzwi D-1.07 z zawiasami po stronie wsch.; `budynek.yaml` zmieniony (zawias x 15,225). KL8 do przeniesienia w Bramce 3.
- **D3** — boazeria z LED zamiast tapety (TAK).
- **D4** — ściana TV rev. 4: konsola od zasłon do szafy, roślina na konsoli, zabudowa z płyt z halo LED połączona bokiem z szafą (TAK; P-147 do akceptacji).
- **D5** — kinkiety z ruchomą głowicą + LED nocny pod szafkami z czujnikami ruchu; zastępują LN02 i PNO02 bez nowych wyjść boneIO (TAK).

## Błędy w bazie punktów wykryte przy projekcie (do poprawy w Bramce 3)
- KL8 w świetle drzwi D-1.07; N4 i N3 w świetle / przy ościeżu okna O4; TH02 nie leży na ścianie. Nowa reguła KP-01/KP-02 (`Srodowisko/narzedzia/pt2/kontrola_punktow.py`, test `Srodowisko/testy/test_kontrola_punktow.py`) wykrywa ten typ błędu. Klawisz w holu 1.02 przy sypialni zastąpiła puszka rezerwowa PR2 (P-230).
- Kanały (P-211): moduł RPral/PWM3, SM4 CH1–2, SM7 CH3, SM8 CH4; KL6 IO2.DI14–15, KL7 IO2.DI16, PNO-S IO2.DI17. Punkty są w bazie jako propozycja do D3–D5 (P-213).

## Do potwierdzenia przed produkcją
- Wymiary posiadanego łóżka Tapirobek (pomiar z natury) i prześwit pod łóżkiem dla robota sprzątającego.
- Model TV Sony (BRAVIA 7 / 8), wymiary i rozstaw VESA z karty producenta.
- Nośność kotew szafek nocnych (SZ17) oraz ramy zabudowy TV i uchwytu TV (SW18); regał kotwiony przeciw wywróceniu.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.07](03_instalacje/CO-1.07_Podlogowka.pdf), pętle CO02.08, CO02.09, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.07 K1](03_instalacje/IS-1.07_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Klimatyzacja: jednostka W2 nad drzwiami D-1.07. Arkusze [IS-K1](../../Klimatyzacja/IS-K1_Klimatyzacja_parter.pdf), [IS-K2](../../Klimatyzacja/IS-K2_Klimatyzacja_poddasze.pdf), [IS-K3](../../Klimatyzacja/IS-K3_Klimatyzacja_detale.pdf).
- Elektryka i Smart Home: [IE-1.07 K1](03_instalacje/IE-1.07_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Tablet PN2 usunięty razem z przewodem, bez zaślepki (P-231).
- Czujnik temperatury ukryty w puszce za zaślepką ze szczelinami, bez pokrętła (P-231): TS06 w murowanej ścianie SW15.
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234). Rząd lamp odsunięty od skrzydeł szafy na X 14920. Nawiew N-1.07 w tej samej linii.
