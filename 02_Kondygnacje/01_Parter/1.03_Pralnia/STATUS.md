# 1.03 — Pralnia

**Status:** DO_AKCEPTACJI (Wersja 1 — komplet 3 bramek: Funkcja 2D + Wnętrze 3D Cycles + Instalacje IE/IS)  
**Powierzchnia netto:** 6,68 m² (197 × 339 cm w tynku; 184,5 × 339 cm po ciągłej przedściance GK H2 125 mm na nośnej `SW11`)  
**Wysokość w świetle:** **280 cm** (BEZ sufitu podwieszanego — zgodnie z zasadą parteru)  
**Źródła nadrzędne:** `budynek.yaml` (PW konstrukcji), `architektura.yaml`, `Koordynacja_PD10.md` (oś zsypu `WK-01`), `PW IS`, `Projekt wykonawczy rev2`.

| Bramka | Katalog | Stan | Główne pliki |
|---|---|---|---|
| **1. Funkcja 2D** | `01_funkcja/` | **Gotowe do akceptacji (W1)** | `F-1.03_01_Rzut.{pdf,dwg}`, `F-1.03_02_Rozwiniecia.{pdf,dwg}` (1:20 A2) |
| **2. Wnętrze 3D** | `02_wnetrze/` | **Gotowe do akceptacji (W1)** | `03a_Pralnia_Widok_Ogolny_Dzien.png`, `03b_Pralnia_Otwarte_Szafy_Zsyp_Dzien.png`, `03c_Pralnia_Otwarta_CO02_Blat_Wieczor.png`, `03d_Pralnia_Otwarta_RPral_Serwis.png`, `03e_Pralnia_Strefa_Zlewu_Detal_Wieczor.png` |
| **3. Instalacje** | `03_instalacje/` | **Gotowe do akceptacji (W1)** | `IE-1.03_Elektryka_SmartHome.{pdf,dwg}`, `IS-1.03_Sanitarne_CO_Wentylacja.{pdf,dwg}`, `wyciag_instalacji.md` |

## Zaprojektowane i wdrożone rozwiązania (Wersja 1)
- **Ergonomia przejścia `120,5 cm` + 100% odsłonięte okno `O3-1.03` (`80×230` FIX):**
  - Zrezygnowano z zastawiania okna `O3-1.03` szafką zlewowo-roboczą na ścianie E (co wcześniej zwężało przejście do `64,7 cm`!).
  - Cały ciąg funkcjonalny (`R00/R04` zlew + `R01` słupek pralka/suszarka + `R02` zsyp `WK-01` + `R03` szafa gospodarcza) zintegrowano w jednej estetycznej zabudowie kaszmirowo-dębowej (`gł. 64 cm`, do sufitu `+280 cm`) wzdłuż ściany zachodniej `SW09`.
  - W przejściu `120,5 cm` można swobodnie otwierać pralkę, stawiać kosze, rozłożyć pełnowymiarową deskę do prasowania i suszarkę na delikatne ubrania, a całe okno `O3-1.03` wpuszcza dzienne światło do posadzki.
- **Zlew gospodarczy `ZG1` (`BLANCO LEMIS 50×40` stal szczotk.) + słupek `Bosch Serie 8` na północy przy pionie `KS1`:**
  - Najkrótsze możliwe podejścia kanalizacyjne DN50 (`ZG1` `0,6 m`, `PR1` `0,9 m`, `WP1` `1,5 m`) prosto do pionu `KS1 Ø110` (`11900, -5000`, z rewizją wewnątrz szafki `R04`).
  - Wydzielone gniazda `GN3` (pralka `RPral-Q05`) i `GN4` (suszarka `RPral-Q06`) + zawór odcinający `PR1` umieszczone w bocznej strefie szafki zlewowej `R04` obok słupka AGD — **natychmiastowy dostęp bez wysuwania 130 kg słupka**!
  - Nad zlewem: blat dębowy `92 cm`, bateria z wyciąganą wylewką, gniazdo podwójne IP44 `GN6`, reling ociekowy, szafka wisząca do `+280 cm` i oświetlenie robocze `Pr-LED`.
- **Stacja odbioru zsypu prania `WK-01 Ø300` (`R02`, `y = -6475..-7035`, zsynchronizowana z poddaszem `PD10`):**
  - Twarda oś zrzutu z łazienki `2.03` (`x = 11920, y = -6760`) wypada w środku modułu `R02` (`-6755`): na dole wysuwany wózek cargo z **2 koszami segregacyjnymi (jasne/ciemne)** prosto pod wylotem wyciszonej rury `Ø300`, a powyżej płytsza szafka `24 cm` przed rurą na detergenty z dostępem rewizyjnym.
- **Wysoka szafa gospodarcza `R03` (`52×64×280 cm`):**
  - Wewnątrz podział pionowy: odkurzacz pionowy na stacji ładowania przy gnieździe `GN5`, mop/wiadro, składana deska do prasowania, rozkładana suszarka i 3 górne półki na zapasy.
- **Ściana wschodnia `SW11` (nośna — ZAKAZ KUCIA!) — zlicowana `CO02` + składany blat `R06`:**
  - Ciągła przedścianka techniczna GK H2 `125 mm` (`R05`, `+6 cm` luzu od otworu okna `O3-1.03`) ze zlicowaną, lakierowaną pod kolor ściany szafką rozdzielacza **`CO02` (KAN-therm InoxFlow 13 obw.: 12 czynnych + 1 wolny po rezygnacji z CO ściennego w `1.05`!) + listwą strefową `LS02`** (`120,5 cm` wolnego dostępu serwisowego!).
  - Obok w świetle okna: **składany ścienny blat dębowy `R06` (`95×45 cm`, złożony odstaje tylko `4 cm`)** do składania/prasowania + gniazdo żelazka `GN54` (`h +108`) + reling ze stali szczotkowanej na wyprasowane koszule (`h +175`) + czujniki `TS03` i `TH01` (auto-BOOST rekuperacji `W-1.03` przy suszeniu!).
- **Rozdzielnica `RPral` (`Hager Univers 900×2000×250`) na nośnej `SW10` (bez kucia!) — bezpieczna i serwisowalna:**
  - Zlicowana obudowa meblowa do sufitu (`+280 cm`, gł. `26 cm`), szafa na cokole `+30 cm` z dolną i górną kratką wentylacji grawitacyjnej, **`+49 cm` wolnego odstępu do boku szafy `R03`** → podwójne skrzydła (`43 cm`) otwierają się na ponad `100°`!
  - Odległość `220–290 cm` od zlewu i pralki + czujnik zalania `ZA01` (sprzętowe odcięcie `W7`) + wpust podłogowy `WP1` (`HL510NPr` suchy syfon) w strefie mokrej.

## Wymagane uzgodnienia branżowe (do potwierdzenia przed realizacją)
1. **Konstruktor (`WK-01`):** pisemna zgoda na otwór w stropie żelbetowym pod zsyp `WK-01 Ø300` w osi `X=11920, Y=-6760` (wspólnie z łazienką `2.03` z `PD10`).
2. **Konstruktor (`Q-K2 / R-B02`):** formalne potwierdzenie grubości ściany działowej `SW09` (`1.01 | 1.03`) = `12 cm` zgodnie z `PW K` i `W01` (zapas na szafę `RPral 900 mm` na `SW10`).
