# 1.15 • Garaż dwustanowiskowy • G7 • 26.12.2026

**STATUS: ZATWIERDZONY — wariant G7 zaakceptowany przez inwestora 26.12.2026 (zamyka parter 15/15).**

| Bramka | Zakres | Pliki |
|---|---|---|
| 1. Funkcja | Rzut i trzy rozwinięcia 1:25 na A1 (G7) | [PDF](01_funkcja/F-1.15_G3.pdf) · [DWG](01_funkcja/F-1.15_G3.dwg) |
| 2. Wnętrze | Dziesięć widoków 1920 px (Cycles GPU) i sprawdzenie dwóch EV | [Album G7](02_wnetrze/G3/Garaz_G3.pdf) · [Blender](02_wnetrze/G3/Garaz_G3.blend) |
| 3. Instalacje | Podłogówka, woda/kanalizacja, elektryka i Smart Home | [CO-1.15](03_instalacje/CO-1.15_Podlogowka.pdf) · [IS-1.15 K1](03_instalacje/IS-1.15_K1_Woda_Kanalizacja_Rekuperacja.pdf) · [IE-1.15 K1](03_instalacje/IE-1.15_K1_Elektryka_SmartHome.pdf) · [Wyciąg](03_instalacje/wyciag_instalacji.md) |

## Zatwierdzone decyzje inwestora (G7 · 26.12.2026)

1. **PV i magazyn energii (BESS):** połać południowa mieści `15–16` paneli (`7,2–8,0 kWp`) + opcjonalnie `8` paneli na zachodniej (`+3,6–4,0 kWp`). Falownik **`Fronius Symo GEN24 12.0 Plus SC`** zawieszony **pionowo nad `BYD Battery-Box Premium HVM 13.8 kWh`** na jednej kompaktowej niepalnej płycie grafitowej `80 cm` (`+299 mm` wolnego miejsca na ewentualny 6. moduł `16,6 kWh`) + klejony odbojnik kół na posadzce.
2. **Spójna ściana południowa (`3,48 m`) z jedną ciągłą górną półką `+2040 mm` z zamykanymi pojemnikami:**
   - **Otwarty regał `SLUPEK`** (`58 × 49 cm`, pełna głębokość równa z blatem, bez drzwiczek, półki z pojemnikami),
   - **Strefa `O11-POL`** (`94 cm`): ciągły dębowy blat `2,34 m` z **wolną przestrzenią pod blatem** na wsuwane skrzynki narzędziowe i błyskawiczny dostęp do szafki **`CO01 + LS01`** w ścianie,
   - **Otwarty warsztat `WARSZTAT` (`140 cm`)**: otwarte dębowe półki dolne i górne bez drzwiczek, grafitowa tablica narzędziowa, `LED GrW`, `GN34 +1100`, imadło,
   - **Wnęka gospodarcza (`54 cm`, odstęp `≥ 30 cm` od PV/BESS)**: myjka ciśnieniowa na posadzce + listwa ścienna ze złożoną drabiną i szczotką.
3. **Zlew narożny `ZG2-M`, kranik przy bramie `ZG-BR` i podniesione gniazda IP54:**
   - Wodoodporna szafka grafitowa `80 × 50 × 85 cm` dosunięta do narożnika SW (komora odsunięta `15 cm` od ściany płd., bateria z wyciąganą wylewką do mycia łap psa P-221, grafitowa opaska ochronna na obu ścianach).
   - Kranik wody surowej **`ZG-BR`** na zachodniej ścianie przy bramie (`y = −980, h +600`, za podlicznikiem ogrodowym `WM-OG` przed zmiękczaczem).
   - Wszystkie gniazda robocze podniesione wg praktyki N SEP-E-002: `GN33` i `W12` na `+1200`, nowe gniazdo IP54 **`GN33b`** (`y = −1720, h +1250`, czyli `74 cm` w poziomie i `+65 cm` w pionie od `ZG-BR`).
4. **Auta, rowery i rozdzielnice:** `VW Touran` + `Kia Rio 2012 sedan` + 4 stojące rowery po wschodniej stronie + kosiarka przy bramie (zweryfikowano również wariant dwóch EV `4500 × 2000 mm`). `W8` (`11 kW` z DLB) na zachodzie, `W9` rezerwa na wschodzie, `AGR` na elewacji zachodniej za `RG` (P-217), `TS17` podtynkowy w puszce bez pokrętła (P-231). Rozdzielnica `RG 576 M`, `SATEL+KD` i `RACK 22U` w sąsiednim [1.14](../1.14_Pomieszczenie_techniczne/STATUS.md).

## Komplet instalacji · 26.12.2026

- Podłogówka: [CO-1.15](03_instalacje/CO-1.15_Podlogowka.pdf) (`CO01.04`, `CO01.05`, bez krzyżowania rur). Rozdzielacz `CO01 + LS01` pod oknem `O11` (P-193, otwór technologiczny `K-06` do zgody konstruktora).
- Woda, kanalizacja i wentylacja grawitacyjna: [IS-1.15 K1](03_instalacje/IS-1.15_K1_Woda_Kanalizacja_Rekuperacja.pdf) (uwzględnia narożny `ZG2` oraz kranik `ZG-BR`).
- Elektryka i Smart Home: [IE-1.15 K1](03_instalacje/IE-1.15_K1_Elektryka_SmartHome.pdf) (komplet punktów G7 w tym `GN33b`).
- Zestawienie całego domu: [Komplet_instalacji](../../Komplet_instalacji.md), [Rejestr zmian i źródła](Rejestr_G3.md).

## Zmiana · 28.12.2026 (P-283)

- Zestaw strefowy `LS01` w szafce `CO01`: moduł NTC, zasilacz 24 V i zaciski. Strefami steruje `R-AUT/IO1.DO17–21`, kable `C297`, `C297-M` i `C297-S` po ok. 11 m. Potwierdzić miejsce 800 × 200 × 100 w szafce. Zmieniony arkusz: `IE-1.15_K1`.

## Alarm i czujniki · 28.12.2026

- PIR05 w narożniku nad drzwiami do domu, widzi bramę, okno i oboje drzwi (P-288). Jedna krańcówka bramy BR01 (P-290).
