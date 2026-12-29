# 1.05 — Łazienka rodziców

**Status:** ZATWIERDZONY (Wersja 5 — zaakceptowana przez inwestora 2026-12-19; komplet 3 bramek: Funkcja 2D + Wnętrze 3D Cycles + Instalacje IE/IS)  
**Powierzchnia netto:** 6,75 m² (201 × 336 cm w tynku; 199 × 334 cm w płytkach)  
**Wysokość w świetle:** **266 cm** (sufit podwieszany GK H2 wodoodporny — decyzja inwestora dla `1.05`, pustka 14 cm na wnęki LED, kanały wentylacji, oprawy wpuszczane i backbox audio)  
**Źródła nadrzędne:** `budynek.yaml` (PW konstrukcji), `00_Bagnówka (1).pdf`, `09.11.2026_Podsumowanie_spotkania_decyzje_inwestorow.docx.pdf`, decyzje inwestora W2/W3/W4/W5 (`2026-12-19`).

| Bramka | Katalog | Stan | Główne pliki |
|---|---|---|---|
| **1. Funkcja 2D** | `01_funkcja/` | **Zatwierdzone (W5)** | `F-1.05_01_Rzut.{pdf,dwg}`, `F-1.05_02_Rozwiniecia.{pdf,dwg}` (1:20 A2) |
| **2. Wnętrze 3D** | `02_wnetrze/` | **Zatwierdzone (W5)** | `05a_Lazienka_Wejscie_Dzien.png`, `05b_Lazienka_Prysznic_Wneka_Wieczor.png`, `05c_Lazienka_Umywalka_Corian_Wieczor.png`, `05d_Lazienka_Noc_LED.png`, `05e_Lazienka_Sciana_Wieszaki_Dzien.png` |
| **3. Instalacje** | `03_instalacje/` | **Do uzgodnień branżowych** | `CO-1.05_Podlogowka`, `IE-1.05_K1`, `IS-1.05_K1`, `IE-1.05_Elektryka_SmartHome` (strefy ochronne i oprawy), `wyciag_instalacji.md` |

## Zatwierdzone i wdrożone rozwiązania (Wersja 5)
- **Kabina prysznicowa `Radaway Essenza Pro DWJ+S` 3-częściowa (`30 + 74 + 75 cm`) — ZERO kolizji z wieszakami na ręczniki:**
  - Przy ścianie zachodniej `SW15` (z wieszakami kąpielowymi `L05`) wprowadzono **stałą szybę osłonową `300 mm`** (`x = 15625..15925`), która oddziela ręczniki od strefy ruchu drzwi i gwarantuje **stały luz `+20 cm`** przy pełnym otwarciu skrzydła.
  - Skrzydło uchylne wahadłowe `180°` o szerokości **`740 mm`** (`x = 15925..16665`, zawiasy szkło-szkło przy `x = 16665`, pochwyt stal szczotkowana po lewej) otwiera się bezkolizyjnie zarówno na zewnątrz (`90°` → luz `+20 cm` do ręczników, `+22 cm` do WC, `+99 cm` do szafki, `0` kolizji z `D-1.05`), jak i do wnętrza kabiny (`109 cm` głębokości).
  - Po prawej stała ścianka **`750 mm`** (`x = 16665..17415`) oddzielająca prysznic od strefy WC + smukły ukośny wspornik ze stali szczotkowanej.
- **Strefa WC jako czysty monolit bez półki nad Geberitem i BEZ stojaka na podłodze + ścienny uchwyt papieru z półeczką na telefon + dyskretne boczne `GN-WC`:**
  - Usunięto otwartą półkę nad stelażem Geberit — nad geberitem (`h +121,5..+264,5 cm`) biegnie **monolityczna, zlicowana szafka dębowa** (`F2`, push-to-open) tworząca spójną, czystą ścianę bez wnęki i zbierania kurzu.
  - **ZERO stojaka na podłodze** (posadzka pod WC w 100% wolna do sprzątania): na froncie zabudowy Geberitu po lewej stronie miski (`y = -9255, h = +72 cm`) solidny **ścienny uchwyt na papier ze stali szczotkowanej ze zintegrowaną górną półeczką na telefon (`Keuco / Hansgrohe AddStoris`, `144 × 98 mm` z rantem i matową wkładką)**, a po prawej stronie miski pod bidettą **podwieszana ścienna szczotka WC ze stali szczotkowanej** (`h +13,5..43 cm` nad podłogą).
  - Usunięto gniazdo z frontowej płytki zabudowy Geberitu — **dyskretne gniazdo `GN-WC` (`2P+Z + USB-C IP44` z klapką)** ukryto za narożnikiem, na **północnym boku przedścianki `20 cm` (`x = 17515, y = -9169, h = +76 cm`)** — całkowicie niewidoczne z wejścia i na wprost, bezpieczna strefa 3, zaledwie `8 cm` za rogiem od półeczki na telefon w uchwycie papieru!
- **Wnęka LED w suficie GK nad prysznicem WYŁĄCZNIE przy ścianie południowej `SW14` (sąsiadującej z garderobą `1.06`):**
  - Usunięto boczne szczeliny LED na ścianach W i E w kabinie — ciągła nisza LED `Ł6-LED` (`179 cm` od ściany do ściany, 2700 K, IP67, 24 V SELV) biegnie wyłącznie wzdłuż ściany `SW14` dokładnie nad wnęką kosmetyczną `179 × 32 cm`, myjąc światłem płytki i tworząc spójną linię z wnęką.
- **Ogrzewanie WYŁĄCZNIE podłogowe `CO02.05` (BRAK ogrzewania ściennego!)**:
  - Usunięto pętlę ścienną `CO02.06` pochodzącą ze starego projektu `PW IS / CO-01` → **pełna swoboda wiercenia na ścianie zachodniej `SW15`** i **1 dodatkowy wolny obwód rezerwy** na rozdzielaczu `CO02` w pralni `1.03`.
  - Pętla podłogowa `CO02.05` obejmuje całą posadzkę, także pod podwieszaną szafką i w kabinie do odpływu Viega. Z dojściem 80 m, 272 W. Przebieg na `CO-1.05`.
- **Zabudowa umywalkowa Corian `199 cm` ZATWIERDZONA + blendy boczne `40 mm` + ręczniki ponad blatem**:
  - Szuflady `2×2` dąb `F2` (`2 × 95,5 cm`) ujęte po obu stronach **blendami bocznymi `40 mm`** (zero tarcia o ściany/ościeżnice).
  - Haczyki na ręczniki do rąk przeniesione **wyżej nad blat (`h = +122 cm`)** → dolna krawędź ręcznika kończy się na `+91 cm` (`6 cm` nad blatem Corian `+85 cm` i `8,6 cm` nad górną szufladą) — **ZERO kolizji przy pełnym wysuwie szuflad!**
- **Gniazda elektryczne (strefa 3, IP44, RCD 30 mA)**:
  - **ZERO gniazd w szafce pod umywalką** (usunięto `GN9`), **ZERO gniazd na płytce ryflowanej** i **ZERO gniazd na froncie zabudowy Geberitu**.
  - **Pod szafką wiszącą z lustrami (od spodu, ukryte):** po `2×2P+Z IP44` z każdej strony (`GN50a` L, `GN50b` P).
  - **Wewnątrz szafki z lustrami (po otwarciu drzwi):** po `1×2P+Z IP44` z każdej strony (`GN89a` L, `GN89b` P).
  - **Przy sedesie na ładowarkę do telefonu (`GN-WC`):** dyskretnie na północnym boku przedścianki Geberitu (`h = +76 cm`, tuż przy półce na telefon na stojaku 3w1). Plus ukryta rezerwa `GN90` (`h +40`) pod deskę myjącą.
- **Armatura stal szczotkowana (PVD), gładki Geberit Acanto, wnęka `SW14` 179 cm od ściany do ściany, sufit GK `+2,66 m` z niszą LED nad lustrem i nad ścianą prysznica `SW14`, Smart Home bez tabletu `PN1` (`KL5` + `KL5-ROL`, `RH05` auto-BOOST, `AU03` IP65 z telefonu).**

## Komplet instalacji · 25.12.2026

- Podłogówka: [CO-1.05](03_instalacje/CO-1.05_Podlogowka.pdf), pętle CO02.05, rewizja 2. Rury w jednej warstwie, żadne się nie krzyżują. Ten arkusz jest nadrzędny dla przebiegu rur ogrzewania.
- Woda, kanalizacja i rekuperacja: [IS-1.05 K1](03_instalacje/IS-1.05_K1_Woda_Kanalizacja_Rekuperacja.pdf). Trasy z tego arkusza są nadrzędne.
- Klimatyzacja: odpływ skroplin W2 Ø50 pod płytą. Arkusze [IS-K1](../../Klimatyzacja/IS-K1_Klimatyzacja_parter.pdf), [IS-K2](../../Klimatyzacja/IS-K2_Klimatyzacja_poddasze.pdf), [IS-K3](../../Klimatyzacja/IS-K3_Klimatyzacja_podejscia.pdf), [IS-K4](../../Klimatyzacja/IS-K4_Klimatyzacja_rozwiniecia.pdf), [IS-K5](../../Klimatyzacja/IS-K5_Klimatyzacja_detale.pdf), [IS-K6](../../Klimatyzacja/IS-K6_Klimatyzacja_materialy_i_proby.pdf).
- Elektryka i Smart Home: [IE-1.05 K1](03_instalacje/IE-1.05_K1_Elektryka_SmartHome.pdf), komplet punktów.
- Moc: podłoga daje 272 W z potrzebnych 484 W przy −22 °C. Inwestor przyjął to 25.12.2026, bez dogrzewania (P-184).
- Wyciąg `wyciag_instalacji.md` pokazuje jeszcze stare długości pętli. Odświeży się przy scaleniu. Zestawienie: [Komplet_instalacji](../../Komplet_instalacji.md).

## Decyzje inwestora · 26.12.2026

- W przedściance płyty pod przyszłe uchwyty w prysznicu i przy WC (P-218): [WZ-1](../../Wzmocnienia/WZ-1_Wzmocnienia_i_bramki.pdf).
- Czujnik obecności mikrofalowy MW3: światło świeci, dopóki ktoś jest w łazience (P-298).
