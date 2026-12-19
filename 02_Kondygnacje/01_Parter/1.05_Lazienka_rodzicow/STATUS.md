# 1.05 — Łazienka rodziców

**Status:** DO_AKCEPTACJI (Wersja 1 — komplet 3 bramek: Funkcja 2D + Wnętrze 3D Cycles + Instalacje IE/IS)  
**Powierzchnia netto:** 6,75 m² (201 × 336 cm w tynku; 199 × 334 cm w płytkach; h = 280 cm, bez sufitu podwieszanego)  
**Źródła nadrzędne:** `budynek.yaml` (PW konstrukcji), `00_Bagnówka (1).pdf`, `09.11.2026_Podsumowanie_spotkania_decyzje_inwestorow.docx.pdf`, kierunek K1 (Ciepły Minimalizm Japandi).

| Bramka | Katalog | Stan | Główne pliki |
|---|---|---|---|
| **1. Funkcja 2D** | `01_funkcja/` | **Gotowe do akceptacji** | `F-1.05_01_Rzut.{pdf,dwg}`, `F-1.05_02_Rozwiniecia.{pdf,dwg}` (1:20 A2) |
| **2. Wnętrze 3D** | `02_wnetrze/` | **Gotowe do akceptacji** | `05a_Lazienka_Wejscie_Dzien.png`, `05b_Lazienka_Prysznic_Wneka_Wieczor.png`, `05c_Lazienka_Umywalka_Corian_Wieczor.png`, `05d_Lazienka_Noc_LED.png`, `05e_Lazienka_Sciana_Wieszaki_Dzien.png` |
| **3. Instalacje** | `03_instalacje/` | **Gotowe do akceptacji** | `IE-1.05_Elektryka_SmartHome.{pdf,dwg}`, `IS-1.05_Sanitarne_CO_Wentylacja.{pdf,dwg}`, `wyciag_instalacji.md` |

## Zrealizowane wymagania inwestora (spotkanie 09.11.2026 + 00_Bagnówka (1).pdf)
- **Kabina prysznicowa zamknięta 181×110 (179×109 netto) na całą szerokość ściany S (`SW14`)**: szkło hartowane 8 mm, stała tafla E (92,5 cm, chroni strefę WC) + drzwi przesuwne W (89,5 cm, wejście 79,5 cm, 0 kolizji z WC/wieszakami/drzwiami), odpływ liniowy Viega Advantix Vario 800, deszczownica Hansgrohe Raindance S 300.
- **Długa podświetlana wnęka kosmetyczna od boku na ścianie `SW14` (`120×32×11 cm`, `h +115..+147 cm`, LED IP67)** + **spójny profil LED wtynkowy 10 mm w suficie** (BEZ sufitu podwieszanego!). Nadproże wnęki do wykonania na etapie SSO w ścianie działowej silikat 12 cm + płyta wedi 20 mm od strony garderoby `1.06` (za nią stoi tył szafy `G02`).
- **Zabudowa umywalkowa 196 cm od ściany do ściany (bez słupka!)**: blat Corian Glacier White z 2 zintegrowanymi umywalkami (wolny blat 27 / 38 / 27 cm, rozstaw osi 90 cm), **2×2 pełne szuflady** w fornirze dąb F2 (bez otwartych półek!), szafka lustrzana 196×105 z 3 pionowymi pasami LED `Ł2` + mata `W1` + `GN89` na płytce ryflowanej 3D.
- **Oświetlenie główne + nocne LED**: oprawy natynkowe IP44/IP65 (`Ł1a`, `Ł1b`, `Ł1c`, `Ł6` 24V SELV) oraz tryb nocny uruchamiany przez `MW3` (wyłącznie `Ł3` pod szafką + przygaszona poświata wnęki `Ł6-LED`, lokalnie na `PWM1` bez Home Assistant).
- **Strefa WC + przedścianka E (20 cm, ZERO kucia ściany nośnej `SZ`!)**: Geberit Duofix Sigma 112 (półka +120 cm), miska V&B Subway 2.0, bidetta Hansgrohe `BD1`, zlicowana szafka dębowa nadstelażowa (`h +122..+265 cm`), rezerwa `GN90`.
- **Strefa wieszaków `L05` + mapa ogrzewania ściennego `CO02.06`**: 3 haczyki na ręczniki kąpielowe na ścianie W przy wyjściu z kabiny (`h +168 cm` — bezpieczna strefa wiercenia nad pętlą ścienną `CO02.06` `h +30..+155 cm`, która dogrzewa ręczniki!) + 2 haczyki na ręczniki do rąk przy umywalce.
- **Krytyczna koordynacja**: czujnik temperatury `TS05` przeniesiony ze strefy nowej kabiny (`y=-10150`) na ścianę W między umywalką a drzwiami (`y=-8235`, `h+148 cm`); `Ł1c` przeniesiona na środek wolnej posadzki (`x=16550, y=-9150`); wywiew `W-1.05` (`60 m³/h`) tuż przed wyjściem z kabiny (`≥ 50 cm` od opraw i `MW3`).

## Decyzje do potwierdzenia przez inwestora
1. **Blat Corian zintegrowany vs konglomerat + 2 umywalki nablatowe/podblatowe** (zestawienie kosztów w odpowiedzi).
2. **Tablet `PN1` (PoE 8″) na ścianie W przy drzwiach**: zachowany jako opcja — rezygnacja da szerszą strefę wieszaków i prostszą ścianę wejściową.
3. **Wykonanie wnęki `SW14` (120×32 cm) na etapie murowania (SSO)** z nadprożem i płytą wedi 20 mm od strony `1.06`.
