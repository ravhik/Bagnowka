# 1.02 — Komunikacja

- **Status ogólny:** `K1_DO_AKCEPTACJI`
- **Bramka 1 — Funkcja 2D:** [F-1.02_01_K1](01_funkcja/F-1.02_01_K1_Rzut.pdf) z parą DWG, do akceptacji.
- **Drzwi WC:** zwykłe rozwierne do holu, zawiasy 180° (P-206, 25.12.2026).
- **Bramka 2 — Wnętrze 3D:** wizualizacji nie wykonano.
- **Bramka 3 — Instalacje:** arkusze niżej, do uzgodnień branżowych.

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.02](03_instalacje/CO-1.02_Podlogowka.pdf), pętle CO02.06, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.02 K1](03_instalacje/IS-1.02_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.02 K1](03_instalacje/IE-1.02_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Puszka rezerwowa PR2 i czujnik TS02 są na ścianie między drzwiami WC a drzwiami sypialni, po stronie klamki (P-215).
- Oświetlenie i gniazda rozdzielone (P-227): oświetlenie stropem, gniazda GN2 i GN60 kablem w podłodze pralni. Oświetlenie ma własną ochronę różnicowoprądową.
- Światło włącza się samo na ruch: czujnik MW2 w korytarzu i MW6 we wnęce przy gabinecie. W dzień lampy sufitowe, w nocy lampka KN-P2 (P-230).
- Jeden klawisz KL27 przy wejściu od wiatrołapu: krótko włącza lub wyłącza, przytrzymany daje stałe świecenie do 4 godzin (P-230).
- Przy sypialni i gabinecie puszki z zaślepką i przewodem, PR2 i PR28, na przyszłe klawisze (P-230).
- Program holu: [rpral-io1_1.02.yaml](03_instalacje/SmartHome_ESPHome/rpral-io1_1.02.yaml), działa bez sieci i bez Home Assistant.
- Lampy sufitowe na środkach pól po obu stronach podciągu, dodatkowa we wnęce przy gabinecie (P-228).
- Bez sufitu podwieszanego. Podciąg Poz-0.2 wystaje 5 cm i zostaje widoczny. Lampy i czujniki natynkowe, bez puszek w betonie (P-229).
