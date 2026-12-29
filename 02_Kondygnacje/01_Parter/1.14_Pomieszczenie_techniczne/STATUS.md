# 1.14 • Pomieszczenie techniczne • T5 (Opcja A) • 26.12.2026

**STATUS: ZATWIERDZONY — wariant T5 (Opcja A) zaakceptowany przez inwestora 26.12.2026.** Zasada układu: 100% sucha ściana zachodnia (RG 576 M + SATEL+KD + RACK 22U), przestronna pozioma stacja wodna na pełnej ścianie południowej (bez Dz2), kolektor sond w narożniku SE (1095 mm od RACK), czysty zmiękczacz na północy, pompa ciepła i CWU na wschodzie bez pajęczyny rur.

| Bramka | Zakres | Pliki |
|---|---|---|
| 1. Funkcja | Rzut i cztery ściany, przejścia, kolejność wnoszenia | [F-1.14](01_funkcja/F-1.14_T1.pdf) · [DWG](01_funkcja/F-1.14_T1.dwg) |
| 2. Wnętrze | 6 widoków 3D (1920 px Cycles GPU) i przewodnik inwestorski | [Album T5](Maszynownia_1.14_T1.pdf) |
| 3. Elektryka i sieć | Rozdzielnica 576 M (bez drabiny), jedna obudowa SATEL+KD, RACK 22U, koryta na 215 kabli, schematy | [IE-1.14](03_instalacje/IE-1.14_T1.pdf) · [IE2-1.14](03_instalacje/IE2-1.14_T1.pdf) · [Zestawienia](Zestawienia_T1.xlsx) |
| 3. Sanitarne | PC NIBE S1156-13 + PCM S40, CWU 400 l, UKV 60 l, stacja WODA (WM + WM-OG + filtry 2×10"), SOL w SE, magistrale, pion S1 | [IS-1.14](03_instalacje/IS-1.14_T1.pdf) · [IS2-1.14](03_instalacje/IS2-1.14_T1.pdf) · [IS-1.14 K1](03_instalacje/IS-1.14_K1_Woda_Kanalizacja_Rekuperacja.pdf) · [CO-1.14](03_instalacje/CO-1.14_Magistrale_i_pion.pdf) · [IS-S1](03_instalacje/IS-S1_Pion_S1.pdf) |

## Zatwierdzone decyzje inwestora (T5 / Opcja A · 26.12.2026)

- **Ściana zachodnia (100% sucha):**
  - **RG 576 M** (`1100 × 280 × 1950 mm`, 2 pola × 12 rzędów × 24 M, obsługa bez drabiny, `346/576 M` = `39,9%` zapasu, trzy moduły IO: `RG/IO1`, `RG/IO2`, `R-AUT/IO1` (P-285), jeden wspólny `SW-DIN`, bez bramek `GW` i modułu `PWM3` w R-AUT (P-279, P-280), rozłącznik `W5` na szynie DIN w `RG`).
  - **SATEL + KD**: jedna wspólna stalowa obudowa (`400 × 850 × 160 mm`, `+1100…+1950`, wyrównana górą z `RG`).
  - **RACK 22U** (`600 × 600 × 1120 mm`, cokół `60 mm`, `15/22U` = `31,8%` zapasu; krosowanie LAN u góry `U16–22`, perforowane zaślepki `U9–15`, `3× WiiM Amp` na 1 półce `2U`, `NAS`, `NVR`, `PDU`, `UPS` bez BP dzięki domowemu `BESS EPS`).
  - **Trasy kablowe dla 215 przewodów** (`Kable.csv`): koryta sufitowe `T01-E (180×60)` i `T01-T (140×60)` + 4 stalowe kanały pionowe (`2 × 260×95` nad `RG`, `125×65` nad `SATEL`, `165×80` nad `RACK`).
- **Ściana południowa (pełna bez Dz2 — Opcja A):**
  - **Stacja wodna `WODA` (szer. `76 cm`, `x = 960..1720`)**: izolowany pion PE40 + zawór główny → **poziomy wodomierz główny `WM`** na konsoli U (PN-EN ISO 4064 / Wodociągi Białostockie) → `EA` + siłownik `W7` → rozgałęzienie na **poziomy podlicznik wody ogrodowej `WM-OG`** (przed zmiękczaczem: `WYJ-OG`, `ZG-BR`) → podwójny filtr `2×10"` (`20 µm` + `CARBON`) → zaizolowane zejście `ZW (−195 mm)` w izolacji posadzki do `ZM`.
  - **Kolektor sond `SOL` w narożniku SE (`x = 1850..2450`)**: przepust zewnętrzny `SOL-IN` zostaje na `x = 1400` (poza słupem `T-0.8`), obejście pod płytą na `−1,5 m` do narożnika SE (`1095 mm` od `RACK` — zbędna ściana `OD` usunięta), krótkie izolowane podejścia (`+540/+780`) wokół narożnika prosto do `PC`.
- **Ściana północna:** wyłącznie zmiękczacz **`ZM` (`Softcab 35`)** z **`42/43 cm`** luzu po bokach, czystą ścianą do sufitu nad pokrywą do dosypywania soli, dyskretnym syfonem z przerwą powietrzną oraz gniazdami IP54 `GN30/GN31` obok `CWU`.
- **Ściana wschodnia (bez pajęczyny rur):** `CWU 400 l` w narożniku NE z naczyniami `NW-CO`/`NW-W`, `PC NIBE S1156-13` bezpośrednio pod pionem `S1` + fabryczny `NIBE PCM S40` nad `PC`, **ścienny bufor powrotny `UKV 60 l`** (zamyka pytanie konstrukcyjne `K-19` — brak stalowej ramy podłogowej!), dwuwarstwowa szyna rurowa przy ścianie prosto do `S1` i symetryczne zejście `CO01` w szachcie wschodnim.
- **Dodatkowe decyzje z 26.12.2026:** brak podłogówki w 1.14; gniazdo agregatu `AGR` na elewacji zachodniej za `RG` (P-217); `IO1.DO15` → wietrzenie `HV02` (`C483`, P-231); kontroler KD w maszynowni (P-233); łącznik `RĘKA` dla kuchni i przejścia przy schodach + zapasowy `boneIO` (P-235); przed betonowaniem konstruktor potwierdza otwór `S1` `475 × 150` (`K-01`).

## Alarm i czujniki · 28.12.2026

- Jeden manipulator w domu: MAN02 usunięty (P-293). Centrala: 8 INT-E, 3 INT-IORS, moduł LTE, 72 ze 104 linii (P-294, P-298). SW-A 24 porty (P-290).

## Zmiana · 29.12.2026 (P-324, P-327, P-328)

- Wywiew W-1.14 w ścianie od spiżarni, H 2690. Dopływ kratką pęczniejącą EI 30 H 300 zamiast kanału z holu. Model kratki z klasyfikacją do potwierdzenia przed zamówieniem.
- Drzwi EI 30 bez podcięcia. Stycznika okapu K-OK nie ma.
