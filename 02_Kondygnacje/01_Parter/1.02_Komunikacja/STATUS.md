# 1.02 — Komunikacja

- **Status ogólny:** `ZATWIERDZONY` (2026-12-26 — wszystkie 3 bramki zatwierdzone przez inwestora, w tym P-232: sufit podwieszany GK `+2,70 m` kryjący podciąg `Poz-0.2` oraz łączniki `12–15,5 cm` od ościeża/narożnika).
- **Bramka 1 — Funkcja 2D:** [F-1.02_01_K1](01_funkcja/F-1.02_01_K1_Rzut.pdf) z parą DWG — **ZATWIERDZONA**.
- **Drzwi WC:** zwykłe rozwierne do holu, zawiasy 180° (P-206, 25.12.2026).
- **Bramka 2 — Wnętrze 3D:** **komplet 4 wizualizacji Cycles GPU 1920×1440 px (`26.12.2026`, rewizja z sufitem GK +2,70 m)**, spójny materiałowo z zatwierdzonym parterem (`1.01`, `1.05`, `1.08`, `1.10`) i wszystkimi decyzjami `P-206`, `P-215`, `P-227`, `P-228`, `P-230`, `P-232` — **ZATWIERDZONA**:
  - [01_Hol_Widok_Od_Salonu_Dzien.png](02_wnetrze/01_Hol_Widok_Od_Salonu_Dzien.png) — główna oś holu na wschód (gładki sufit podwieszany GK `+2,70 m` ukrywający całkowicie podciąg `Poz-0.2`, podtynkowe oprawy dark-light `K4b`/`K4c`, ścianka loftowa `E06`, `KL27` 15 cm od narożnika wejścia, drzwi kaszmir + stal PVD, odbojnik `D-WC` 180°),
  - [02_Hol_Widok_Na_Wiatrolap_i_Schody_Dzien.png](02_wnetrze/02_Hol_Widok_Na_Wiatrolap_i_Schody_Dzien.png) — widok zwrotny z czystym uskokiem `10 cm` sufitu GK na portalu (`+2,70 → +2,80 m`), dębowe schody `ZS` i przeszklenie loftowe `E06` do wiatrołapu `1.01`,
  - [03_Hol_Wneka_Gabinet_Wieczor.png](02_wnetrze/03_Hol_Wneka_Gabinet_Wieczor.png) — wieczorne światło `3000 K` (podtynkowa `K4d` w gładkim suficie GK `+2,70 m`), wnęka przy gabinecie `1.04`, relief Japandi w dębowej ramie nad `KN-P2` i `GN60`, puszka `PR28` przysunięta na standardowe `15,5 cm` od ościeża `D-1.04`,
  - [04_Hol_Scena_Nocna_KNP2.png](02_wnetrze/04_Hol_Scena_Nocna_KNP2.png) — scena nocna ruchu (`P-230`): oprawy sufitowe wyłączone, aktywna wyłącznie lampka nocna `KN-P2` (`2700 K`, +30 cm) + podświetlenie stopni `J2`.
  - Generator 3D: `Srodowisko/narzedzia/pt2/render_komunikacja.py`.
- **Bramka 3 — Instalacje:** arkusze niżej — **ZATWIERDZONE** (do końcowego podpisu branżowego).

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.02](03_instalacje/CO-1.02_Podlogowka.pdf), pętle CO02.06, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.02 K1](03_instalacje/IS-1.02_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.02 K1](03_instalacje/IE-1.02_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Puszka rezerwowa PR2 i czujnik TS02 są na ścianie między drzwiami WC a drzwiami sypialni, po stronie klamki (P-215).
- Oświetlenie i gniazda rozdzielone (P-227): oświetlenie stropem, gniazda GN2 i GN60 kablem w podłodze pralni. Oświetlenie ma własną ochronę różnicowoprądową.
- Światło włącza się samo na ruch: czujnik MW2 w korytarzu i czujka alarmowa PIR02 we wnęce przy gabinecie (zamiast MW6, P-290). W dzień lampy sufitowe, w nocy lampka KN-P2 (P-230).
- Jeden klawisz KL27 przy wejściu od wiatrołapu: krótko włącza lub wyłącza, przytrzymany daje stałe świecenie do 4 godzin (P-230).
- Przy sypialni i gabinecie puszki z zaślepką i przewodem, PR2 i PR28, na przyszłe klawisze (P-230).
- Program holu: [rpral-io1_1.02.yaml](03_instalacje/SmartHome_ESPHome/rpral-io1_1.02.yaml), działa bez sieci i bez Home Assistant.
- Lampy sufitowe na środkach pól po obu stronach podciągu, dodatkowa we wnęce przy gabinecie (P-228).
- ~~Bez sufitu podwieszanego. Podciąg Poz-0.2 wystaje 5 cm i zostaje widoczny (P-229)~~ → **Zmiana decyzji inwestora (`P-232`, 26.12.2026):** **sufit podwieszany GK na `+2,70 m`** w strefie korytarza i wnęki (`x = 11525…15465`, pustka `100 mm`) ukrywający całkowicie podciąg `Poz-0.2` (`+2,75 m`) bez wiercenia w belce; czysty uskok `10 cm` na portalu wejściowym `x = 11525` do stropu `+2,80 m` przy ściance loftowej `E06`. Oprawy `K4b–K4d` i czujnik `MW2` podtynkowe w GK; `K4a` (węzeł wejścia `+2,80 m`) natynkowa.
- **Odległość łączników od drzwi (`P-232`, standard polski 12–15,5 cm od ościeża / ~10 cm od opaski):** `PR28` przysunięta na `x = 15095` (`15,5 cm` od otworu `D-1.04`), `KL27` na `x = 11675` (`15,0 cm` od narożnika wejścia z wiatrołapu `E06`), `PR2/TS02` na `x = 14240` (`12,0 cm` od otworu `D-1.07` z zapasem od odłożonego skrzydła `D-WC` 180°).

## Podłoga z paneli · 28.12.2026 (P-316)

- Decyzja inwestora: w holu te same panele P3 co w 1.04, 1.06 i 1.07, dłuższą krawędzią do płytek. Zastępuje deskę dębową z P-315.
- Zakres: cały hol 1.02, 7,04 m² z ościeżami. Granica z gresem w portalu, x = 11525, w linii uskoku sufitu i na dylatacji jastrychu, której nie przecina żadna rura.
- Panele 1380 × 190 w poprzek korytarza. Przy płytkach pełny panel, przy ścianie łazienki 126 mm. Styki z innymi posadzkami pod zamkniętymi skrzydłami drzwi, bez progów.
- Podłogówka: opór posadzki 0,10 m²K/W, moc 144 W przy stratach 17 W. Rury bez zmian.
- Pliki: [F-1.02](01_funkcja/F-1.02_01_K1_Rzut.pdf) z podziałem paneli i detalem portalu, [CO-1.02](03_instalacje/CO-1.02_Podlogowka.pdf), cztery wizualizacje.
- Do potwierdzenia: wyrób odporny na wodę i dopuszczony na ogrzewanie podłogowe, model profilu T, dylatacja jastrychu z wykonawcą.

## Alarm i czujniki · 28.12.2026

- Syrena SY03 schowana nad sufitem, widać tylko białą płytkę perforowaną 180 × 180 (P-292). Autonomiczna czujka dymu na baterię SDA-250 (P-291).
- Wizualizacje pokazują jeszcze dwa czujniki MW2 i MW6.
- Światło korytarza trzyma czujnik obecności mikrofalowy MW2; sygnał idzie przez SATEL (P-298).

## Zmiana · 30.12.2026 (P-334)

- **Wejście i południowa ściana holu `1.02` (`SW19c` + `SW17`):**
  - Zaoblony narożnik muru `SW19a/SW19c` **`R = 80 mm`** na wejściu ze strefy dziennej.
  - **Tapeta winylowa obiektowa `Vinylpex Henry`** (`450 g/m²`, `B-s1, d0`, odcień ciepły beż/piasek — do potwierdzenia z próbki) w ciągłym pasie wysokości `0,08…2,70 m`: od ściany z tabletem przez zaoblenie `R = 80 mm` i całą południową ścianę holu (wokół drzwi `D-WC` i `D-1.07`) aż do wewnętrznego narożnika przy łazience `1.05` (`X = 15465`).
  - **Listwa przypodłogowa `Mardom Decor MD018` + giętka `MD018F Flex` (`80 × 13 mm`, $R_{\min} = 80\text{ mm}$)** malowana w ciepłym kaszmirze opasek drzwi i tła tapety — przykrywa `10 mm` dylatacji paneli `P3`, płynnie zawija po łuku `R = 80 mm`; pozostałe listwy holu ujednolicone do wys. `80 mm`.
  - **Sufit podwieszany GK `+2,70 m`** pozostaje zlicowany z płaszczyzną ściany `X = 11525`, spięty od strony jadalni ciągłą listwą sufitową `100 mm` od zlicowanej ścianki loftowej `E06` (`Y = -8574`) do skrzydełka GK kominka.
- Odświeżono wizualizację [01_Hol_Widok_Od_Salonu_Dzien.png](02_wnetrze/01_Hol_Widok_Od_Salonu_Dzien.png) oraz rzut [F-1.02](01_funkcja/F-1.02_01_K1_Rzut.pdf) (PDF + DWG).
