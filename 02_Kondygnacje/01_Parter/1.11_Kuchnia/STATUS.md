# 1.11 — Kuchnia

- **Status ogólny:** `ZATWIERDZONE_BRAMKA_1_I_2` (opracowanie `P4 F` zintegrowane do projektu domu 18.12.2026)
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** **ZATWIERDZONA** (`P4-02`, `P4-03`, `P4-04`, `P4-08`, `P4-11` w parach `.pdf` + `.dwg` + `23_rzut_P4_F.png`; spiżarnię pokazuje `F-1.13`) — układ `P4 F`: ciąg okienny ze zlewem `BLANCO ETAGON 700-U` + filtr `Aquaphor Morion` + zmywarka + indukcja + okap pochłaniacz, półwysep z blatem kamiennym `B1` (`Technistone Noble Ivory White`) i 3 hokerami, wysoka zabudowa kaszmirowa z piekarnikiem `NEFF Slide&Hide`, lodówką `Haier 70` bez blendy, kącikiem kawowym i ukrytymi drzwiami do spiżarni (otwierane do wewnątrz).
- **Bramka 2 — Wnętrze 3D (`02_wnetrze/`):** **ZATWIERDZONA** (komplet 12 ujęć z `P4 F`: `01_kuchnia_od_jadalni.png`, `03_wysoka_zabudowa.png`, `04_wejscie_do_kuchni.png`, `05_polwysep_bok_kamienny.png`, `06_polwysep_od_stolu.png`, `07_polwysep_od_zlewu.png`, `08_zaslona_zsunieta.png`, `09_zaslona_rozsunieta.png`, `10_kacik_kawowy.png`, `12c_spizarnia_i_piekarnik_otwarte.png`, `20_szuflady.png`, `21_wieczor_gotowanie.png`).
- **Bramka 3 — Instalacje (`03_instalacje/`):** arkusze K1 niżej. Obwody i sceny oświetlenia: [P4-13](03_instalacje/P4-13_Oswietlenie_Sterowanie.pdf). Okap jest pochłaniaczem, bez otworów w stropie i ścianie (P-324). Do potwierdzenia przy scalaniu: bateria `BLANCO CATRIS-S` i `Aquaphor`.
- **Źródło geometrii SSOT:** `Srodowisko/dane/zabudowy.yaml`, `wyposazenie.yaml` (wariant `F`).

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.11](03_instalacje/CO-1.11_Podlogowka.pdf), pętle CO01.01, CO01.03, rewizja 3. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.11 K1](03_instalacje/IS-1.11_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Elektryka i Smart Home: [IE-1.11 K1](03_instalacje/IE-1.11_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- Podłoga: płytki (P-220). Zawory i trasy: [IS-1.11 K1](03_instalacje/IS-1.11_K1_Woda_Kanalizacja_Rekuperacja.pdf).
- Włącznik KL25 przy schodach steruje kuchnią i jadalnią, KL26 przy drzwiach tarasowych ma dwa klawisze: Gotowanie i wyłączenie kuchni (P-231).
- Klawisz Wietrzenie włącza 3. bieg rekuperatora na 30 minut (P-231).
- W kuchni nie ma czujnika temperatury w ścianie, tylko czujnik podłogowy TP05 (P-231).
- Dzwonek furtki i drzwi słychać w głośnikach kuchni i tarasu, w nocy tylko na panelu i telefonach. Godziny 22–7 to założenie (P-233).
- Lampy i czujniki pod sufitem natynkowe, tuby ok. 12 cm. W stropie tylko otwory na kable (P-234). Lampa nad kącikiem kawowym usunięta, bo zahaczała o klapę szafki. Blat ma obliczeniowo ok. 780 lx, równomierność 0,61.
- Rekuperacja: wywiew 80 m³/h, dwa zawory po 40 (P-327). Klawisz „Wietrzenie 30 min” przy kuchni bez zmian.
- Lampy Ku4 można zapalić łącznikiem RĘKA w R-AUT, gdy zawiedzie sterownik (P-235).

## Zmiana · 29.12.2026 (P-331)

- KL25: ramka pionowa 90 × 161 w panelu KB-3, dwa TP4.01, puszki +1100 i +1171, kable C417 i C508. Układ czterech klawiszy z P-231 nieaktualny.
- Druga kołyska KL25 to Wietrzenie 30 min / koniec: decyzja inwestora (P-332).
- KL26.2 długo: taras i ogród, scena Kolacja albo wyłącz. Program jest w R-AUT/IO1, Home Assistant i RG/IO1. Bez sieci działa KL-T na tarasie (P-332).
- Pełna tabela klawiszy, zamówienie i bilans żył: [Sterowanie strefy dziennej](../1.10_Jadalnia_schody/03_instalacje/Sterowanie_strefy_dziennej.md). Działanie na prawdziwych modułach niesprawdzone.
- P4-02 i P4-03 rew. P4.1 oraz wizualizacje: spiżarnia 100 cm, panel KB-3 18 cm z KL25 (P-332).
- Do zrobienia: P4-11 (26.12) ma jeszcze dawne drzwi spiżarni i tabelę dróg z tamtego układu. Aktualne drzwi: F-1.13.

## Zmiana · 30.12.2026 (P-333)

- Czujnik jakości powietrza i wilgotności **`TH03` (CO₂/RH/T)** przeniesiony jako niewidoczna sonda w skrzynce rozprężnej wywiewu `W-1.11` (`[4740, -11100, 2800]`, dostęp po wyjęciu anemostatu — mierzy powietrze zebrane z całej strefy dziennej 1.09–1.11).
- Odświeżono arkusze [P4-13](03_instalacje/P4-13_Oswietlenie_Sterowanie.pdf) (rew. `P4.3`) oraz [IE-1.11_K1](03_instalacje/IE-1.11_K1_Elektryka_SmartHome.pdf) (PDF + DWG).
