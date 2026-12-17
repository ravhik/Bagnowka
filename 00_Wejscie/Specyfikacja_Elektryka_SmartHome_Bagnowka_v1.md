# SPECYFIKACJA WYKONAWCZA — INSTALACJA ELEKTRYCZNA, AUTOMATYKA I TELETECHNIKA
## Dom jednorodzinny Bagnówka, dz. 21/27, obręb 0015, Białystok

| Pole | Wartość |
|---|---|
| Wersja | v1.0 — 2026-12-06 |
| Inwestor | Rafał Dutkiewicz |
| Podstawa | PB Whitehill Architecture (01.08.2026, rys. A01–A04, Z01); PT instalacji sanitarnych Fabryka Projektu (SO-01…SO-03, SV-01, SV-02); Koncepcja Rev. 2 wykonawcy zewnętrznego; zestaw koordynacyjny E01–E11, K00, E09 (baza punktów, kabli, obwodów); projekt referencyjny Konstruktorska (W-04, Light schedule, Obwody rev 4, rozdzielnia rev 2); audyt z 2026-12-06 i decyzje inwestora z tego samego dnia |
| Zakres | Zasilanie, rozdzielnice, oświetlenie, gniazda, siła, napędy, HVAC (strona elektryczna i sterownicza), SATEL, LAN/PoE/CCTV, audio, teren, dach, trasy, zestawienia, procedury odbioru |
| Cel dokumentu | Jednoznaczna baza do narysowania rzutów w CAD (CADCraft) warstwami wymienionymi w rozdz. 3 oraz do wyceny i wykonania. Każdy punkt ma ID, pomieszczenie, wysokość, kabel, obwód, moduł sterujący i uwagę montażową. Współrzędne X/Y w mm względem osi 1/A (układ K01/K02 wykonawcy) pozostają w bazie E09 i obowiązują, chyba że tabela niżej wskazuje korektę |
| Status wpisów | Brak wpisów „wg obliczeń”, „po doborze”, „?”. Pozycje, które zależą od urządzenia jeszcze niewybranego (falownik, pompa ciepła, rekuperator), mają podane **wymagania graniczne**, a nie puste pole |

> Numeracja ID jest kontynuacją systemu wykonawcy (KL, MW, CZ, PIR, KT, ZA, DET, TP, TH, GN, W, N, OG, Cxxx, RG-Qxx). Nowe elementy dostają kolejne numery i są oznaczone **(nowy)**. Elementy usunięte są wymienione w rozdz. 4.6 z uzasadnieniem.

---

## 0. ZAŁOŻENIA, DECYZJE INWESTORA, NORMY

### 0.1 Decyzje inwestora (zamrożone 2026-12-06)

| Nr | Obszar | Decyzja | Skutek projektowy |
|---|---|---|---|
| D1 | Warstwa sterowania | **BoneIO / ESPHome z poprawkami** (bez KNX) | Każdy przycisk i sterowane nim wyjście są na tym samym urządzeniu ESP lub w tej samej rozdzielnicy; przyciski ściemniające LED idą do wejść modułu PWM, przyciski świateł 230 V do wejść modułu I/O; czujniki obecności rozdzielone na oba moduły; logika podstawowa w ESPHome na urządzeniu, HA tylko nadbudowa |
| D2 | LED | **Reguła hybrydowa A/B/C** | A = ściemniane CCT/mono ≤12 m od rozdzielnicy: centralny PWM + zasilacz w przedziale LZ; B = zał/wył lub stały poziom: 230 V z przekaźnika + zasilacz lokalnie w miejscu dostępnym; C = ściemniane, gdy L·P daje Δu > 3 % na 3×2,5 mm² lub brak rewizji: sygnał PWM po Cat.6 do repeatera + zasilacz lokalny w LZ-S (S3, S4 — szafka RTV 1.09) i LZ-J (J2 — pod schodami) |
| D3 | Sieć sterowania | Switch DIN w każdej rozdzielnicy, 2 uplinki do dwóch switchy w RACK (PoE „narażony” i zwykły „automatyka”) | Wariant oszczędnościowy: 1 switch w RACK, 1 uplink; oznaczony w rozdz. 2.9 |
| D4 | Falownik / BESS | Nie wybrany; **dobór z bilansu** (rozdz. 2.3) | Szyna BACKUP zasilana na stałe z wyjścia EPS falownika; QS-B1/QS-B2 jako bypass serwisowy i wejście agregatu; podział B1 / B2 / N |
| D5 | Agregat | Gniazdo agregatu CEE 32 A 5P + przełącznik | Agregat zasila tylko szynę B (odbiory krytyczne) |
| D6 | Osłony | Żaluzje fasadowe N1–N8 + **stacja pogodowa obowiązkowa**; karnisze tylko 1.04 (nowy N10), 1.07 (N4), 1.09 (N6), 1.10 (N8); piętro bez karniszy; PDLC O9 w 2.06 (N9/W18) | Alarm wiatrowy sprzętowy (przekaźnik) do wejść modułów napędów w RPral i R-AUT |
| D7 | Ogrzewanie | Strefy CO **sterowane sprzętowo** (termostaty przewodowe → listwy LS01–LS03 → siłowniki); HA tylko nastawy ECO; **grzejniki elektryczne parteru usunięte**; zostaje W14 (2.03) i maty lustra W1/W13 | Korekta PT sanitarnego: grzejniki 1.03/1.05/1.08 bez grzałek elektrycznych |
| D8 | PC / rekuperator | Modbus RTU (RS-485) + SG-Ready (2 styki) + EVU; modele nieznane | Wymagania w rozdz. 2.11 |
| D9 | Panele | Tablety PoE na kablu (PN1–PN4 + HA1); 230 V w puszce jako rezerwa | Shelly Wall Display / NSPanel wypadają z projektu podstawowego |
| D10 | EV | **Jeden wallbox (W8) zasilony**; W9 tylko peszel Ø50 + miejsce i odpływ w RG | DLB z licznikiem LM01 od dnia pierwszego |
| D11 | Moc przyłącza | Wniosek do OSD na **40 kW** (63 A) | WLZ YKY 5×16 Cu zostaje; zabezpieczenie przedlicznikowe 63 A gG |
| D12 | Łącze | Światłowód w ulicy (HDPE Ø40) + rezerwa LTE/5G na dachu | ONT w RACK |
| D13 | CCTV / domofon | Bez chmury: NVR lokalny ONVIF, domofon IP SIP PoE | VLAN CCTV bez dostępu do internetu |
| D14 | Lokalizacja RG | **Decyzja projektanta**: RG (moc) w garażu 1.15 na ścianie przy falowniku i BESS; w 1.14: R-AUT + RACK + SATEL + LZ2 | Wymaga akceptacji przy zatwierdzaniu rysunku 1:20 pomieszczeń 1.14 i 1.15 |

### 0.2 Założenia techniczne

| Temat | Założenie |
|---|---|
| Układ sieci | TN-C-S: rozdział PEN w RG na szynie GSU (główna szyna uziemiająca), dalej TN-S. Jeśli OSD poda TT, układ N-PE wyspy i agregatu wg rozdz. 2.4 pozostaje identyczny (punkt N-PE na GSU) |
| Napięcie | 230/400 V, 50 Hz; SELV 24 V DC dla przycisków, czujników i siłowników CO; 12 V DC dla SATEL; 24 V AC dla zaworów nawadniania; 48–65 V AC dla PDLC |
| Ochrona przeciwporażeniowa | Samoczynne wyłączenie zasilania + RCD 30 mA na wszystkich obwodach odbiorczych; typ A (bez AC); typ B lub A+RDC-DD dla EV; typ A/B wg DTR dla sprężarki PC i jacuzzi; typ F zalecany dla klimatyzacji i pralki/suszarki |
| Rezerwa | Rozdzielnice ≥30 % wolnych modułów po montażu; moduły I/O ≥30 % wolnych kanałów; każda puszka przycisku z zapasowym peszlem Ø20 do sufitu; RACK ≥25 % wolnych U i portów |
| Materiał przewodów | Cu; wewnątrz YDYp/YDY 450/750 V; w ziemi YKY 0,6/1 kV; LED 24 V DC przewodem 3×2,5 mm² (oznaczonym „24 V DC” na obu końcach); SELV Cat.6 U/UTP; SATEL YTKSY/YTDY; na zewnątrz Cat.6 PE żelowany |
| Wysokości standardowe (cm od posadzki wykończonej) | Przyciski 105; gniazda ogólne 30; gniazda nad blatem 110 (10–15 nad blatem); gniazda przy łóżku wg mebla (60–70); garaż/techniczne 110; panele 145; termostaty i czujniki ścienne 150; TV wg projektu RTV (60–120); czujniki mmWave i AP w suficie; łazienki: poza strefą 0–1, w strefie 2 tylko IP44 i ≥60 cm od krawędzi wanny/brodzika |
| Strefy łazienkowe | PN-HD 60364-7-701; oprawy w strefie 1 IPX4 (IPX5 przy natryskach), w kabinie sauny osprzęt wg producenta (SIHF, T ≥170 °C) |
| Dokument odniesienia dla symboli | Legenda K00 (wg Konstruktorska W-04) rozszerzona w rozdz. 3.0 |

### 0.3 Normy i przepisy

PN-HD 60364 (w tym -4-41, -4-43, -4-44, -5-52, -5-53, -5-54, -7-701, -7-712, -7-722); PN-EN 62305-1…4 (LPS); PN-EN 61439-1/-3 (rozdzielnice); PN-EN 61643-11/-21 (SPD); PN-EN 50575 (CPR kable); PN-EN 50173/50174 (okablowanie strukturalne); PN-EN 62676 (CCTV); PN-EN 50131 (alarm, stopień 2); PN-EN 60335-2-53 (sauna); PN-EN IEC 61851 (EV); Rozporządzenie WT (Dz.U. 2022 poz. 1225) §180–187 (w tym §183 PWP); Prawo budowlane art. 29 ust. 4 pkt 3 lit. c (PV > 6,5 kWp — uzgodnienie z rzeczoznawcą ppoż.); wytyczne OSD (PGE Dystrybucja, Oddział Białystok) dla przyłącza i mikroinstalacji; IEC 60364-5-52 metoda B2/C dla obciążalności.

---

## 1. ARCHITEKTURA SYSTEMU

### 1.1 Schemat blokowy (tekstowy)

```
ZK (granica N) ──YKY 5×16──► RG [garaż 1.15] ── QS-G (wył. gł. 63 A, cewka PWP) ── LM01 (licznik Modbus, CT) ── SPD T1+T2
                                   │
                ┌──────────────────┼──────────────────────────────┐
                │ SZYNA N (sieć)   │ SZYNA B (backup)             │ PV/BESS (garaż)
                │ EV W8, PC grzałka│ ◄── QS-B1 (I: EPS falownika │ falownik hybrydowy 3F
                │ sauna, indukcja  │      II: tor rezerwowy)     │ ◄── PV DC (dach, SPD DC)
                │ jacuzzi, teren N │ tor rezerwowy ◄── QS-B2     │ ◄── BESS
                │ R-AUT-N, RP1-N   │   (I: sieć/bypass, II: AGR) │ ──► EPS out ──► QS-B1.I
                │                  │ B1: zawsze (RCBO)           │ ──► GRID in/out ──► szyna N
                │                  │ B2: przez styczniki K-B2    │ styki: EPS-STATUS, SOC-LOW
                └──────────────────┴──────────────────────────────┘
                                   │
     ┌─────────────┬───────────────┼───────────────────┬──────────────────┐
   RPral (1.03)  R-AUT (1.14)   RACK (1.14)         RP1 (2.07)          SATEL (1.14)
   B1/B2         B1/B2 + N      2 switche, HA,      B1/B2 + N(sauna)    INTEGRA, ETHM-1 Plus
   IO1-3, PWM1-2 IO1-2, PWM1-2  NVR, ONT, UPS       IO1-2, PWM1-2       PIR/KT/ZA/DET/SY/MAN
   DIM1, LZ1     DIM1-2, LZ2    audio parter        LZ3, audio piętro   wyjścia OC → moduły
   SW-RPral      SW-RAUT                            SW-RP1
      ▲ 2×Cat.6     ▲ 2×Cat.6        ▲ ▲               ▲ 2×Cat.6 (PION)
      └─────────────┴────────────────┘ └───────────────┘
                 SW-A (PoE: AP, CAM, FT, HA1, PN, WS01)   SW-B (automatyka: moduły, GW, liczniki, NVR, HA)
```

### 1.2 Warstwy logiczne

| Warstwa | Elementy | Zasada |
|---|---|---|
| L0 — sprzętowa (działa bez niczego) | RCD/MCB, styczniki K-B2 i sygnał ZRZUT, przekaźnik zezwolenia okapu z termostatem spalinowym TK01, termostaty stref CO → listwy → siłowniki, alarm wiatrowy WS01 → wejścia modułów napędów, zawór W7 z wyjścia SATEL, krańcówki bram, termostaty grzejnika W14 i ogrzewania wpustów | Żadna funkcja bezpieczeństwa nie przechodzi przez HA ani przez LAN |
| L1 — lokalna (ESPHome na urządzeniu) | Przycisk → światło / LED / napęd na tym samym module; czujnik obecności → światło dzień/noc na tym samym module; blokada kierunków napędów; czas podtrzymania; tryb nocny po zegarze RTC modułu; ECO stref CO z harmonogramu modułu | Działa bez HA i bez LAN; wymaga 24 V DC z PS24 (DC-UPS) |
| L2 — międzymodułowa (LAN) | Sceny („Wyjście”, „Dobranoc”), CWU po obecności, zrzut B2 wg SOC, DLB, nawadnianie wg pogody, PIR z SATEL do świateł nocnych (przez wyjścia OC — faktycznie L0/L1), panele, audio | Działa bez internetu; wymaga LAN i HA (lub MQTT) |
| L3 — chmura (opcjonalna) | Zdalny dostęp (VPN własny), prognoza pogody, powiadomienia | Brak funkcji zależnych od chmury |

### 1.3 Co działa bez czego — tabela funkcji

| Funkcja | Bez HA | Bez LAN / switcha | Bez sieci OSD (EPS) | Bez EPS i bez agregatu (blackout całkowity) | Wykonanie sprzętowe |
|---|---|---|---|---|---|
| Światło główne z przycisku (K1, K4, Pr1, G1, Ł1, Ga3, SM2/3, WC1, Ku1/2, Śl1, Sp1, PG1, Gr1/2, K6, P02.1, ŁP, P3, P5, Si1, PG2) | TAK | TAK | TAK | NIE | przycisk → DI → DO tego samego IO |
| Światło ściemniane 230 V (S1, S2, J1, SM1) | TAK | TAK | TAK | NIE | przycisk → DI IO → DO-lustro → wejście SW Shelly Pro Dimmer (ta sama rozdzielnica) |
| LED CCT/dim z przycisku (K2, Ł3, SM4, WC2, S3/S4, J2/J3, Ku3, ŁP2.03.05, P2.02.2, P2.04.2, Si2) | TAK | TAK | TAK | NIE | przycisk → DI modułu PWM tego samego kanału |
| LED stałe (szafy, spiżarnia, śluza, nocne, pod łóżkiem, sauna) | TAK | TAK | TAK | NIE | DO IO → 230 V → zasilacz lokalny; kontaktron mebla w szereg po stronie 24 V |
| Światło automatyczne z obecności dzień/noc (MW1, MW3, MW4, MW5, MW7, CZ1–CZ6) | TAK | TAK | TAK | NIE | styk czujnika równolegle do DI modułu IO i DI modułu PWM; tryb nocny z RTC modułu |
| Światło nocne z PIR alarmowych (PIR02, PIR06, PIR07, PIR08) i PNO01–05 | TAK | TAK | TAK | NIE (SATEL z akumulatora widzi ruch, ale brak 230 V dla opraw) | wyjścia OC SATEL → DI IO; PNO → DI IO |
| Żaluzje i karnisze z przycisku, blokada kierunków | TAK | TAK | TAK | NIE | DI → DO ZAŁ + DO KIER (przekaźnik przełączny: jednoczesne ↑↓ niemożliwe sprzętowo) |
| Alarm wiatrowy żaluzji | TAK | TAK | TAK | n/d | styk progowy WS02 → DI „WIATR” w R-AUT (IO2.DI05) i RPral (IO3.DI09) → podniesienie i blokada |
| Ogrzewanie stref CO | TAK | TAK | TAK (PC na B1) | NIE | termostaty TS → listwa LS → siłowniki; HA tylko ECO |
| Pompa ciepła, pompy obiegowe, CWU, rekuperacja | TAK | TAK | TAK | NIE | własna automatyka; zasilanie B1 |
| Zawór wody W7 po zalaniu | TAK | TAK | TAK | TAK (zasilanie z akumulatora SATEL) | ZA01–07 → SATEL → OUT → zawór 12 V |
| Alarm, kontaktrony, dym/CO, sygnalizatory, manipulatory | TAK | TAK | TAK | TAK (≥12 h z akumulatorów) | SATEL autonomiczny |
| Blokada okapu przy gorącym kominku | TAK | TAK | TAK | n/d | termostat spalinowy TK01 w szeregu z cewką przekaźnika zezwolenia okapu |
| Zrzut sauny / B2 przy pracy wyspowej | TAK | TAK | TAK | n/d | sauna na szynie N; B2 przez K-B2 sterowane sygnałem ZRZUT (24 V z RG, styk EPS-STATUS falownika) |
| Bramy (garaż, wjazd, furtka) | TAK | TAK | TAK | NIE (awaryjne odblokowanie ręczne) | przyciski/pilot producenta + DI/DO |
| Domofon, CCTV, Wi-Fi, panele | TAK (SIP lokalny) | NIE | TAK | ≥ 60 min z UPS (RACK); dłużej z BESS | RACK na B1 + UPS |
| Sceny, DLB, CWU po obecności, nawadnianie, powiadomienia | NIE | NIE | TAK | NIE | HA / MQTT |

### 1.4 Jednostki sterujące — typy

| Typ | Opis wymagany | Przykład (dostępny w PL) | Uwagi |
|---|---|---|---|
| **M-IO** | Moduł DIN ESP32 z portem Ethernet (nie Wi-Fi), ESPHome natywnie; ≥24 wejścia 24 V DC (opto) i ≥16 wyjść przekaźnikowych 16 A AC-1 (dla oświetlenia LED 230 V z udarem ≥80 A/20 ms lub przekaźniki pośrednie); zasilanie 24 V DC; złącza rozłączne | boneIO ESP32 (moduły relay 16×16 A / 32×5 A + input 24); równoważny: Kincony KC868-A16/A32 (z ESPHome) | Wyjścia 5 A tylko do styczników, przekaźników i sygnałów 24 V |
| **M-PWM** | Moduł DIN ESP32 Ethernet, ESPHome; ≥8 kanałów PWM 24 V DC ≥5 A/kanał (MOSFET), częstotliwość ≥1 kHz, krzywa gamma; **≥8 wejść 24 V DC** na module (przyciski i czujniki tego samego urządzenia); osobne zasilanie mocy 24 V z zasilacza LZ | boneIO LED/dimmer ESP32 lub równoważny sterownik DIN 8-kan. z ESPHome | Kanały CCT = 2 wyjścia; kanały mono = 1 wyjście |
| **M-DIM** | Ściemniacz 230 V DIN 2-kanałowy, krawędź opadająca/narastająca, port LAN lub Wi-Fi tylko jako serwis, lokalne wejścia przyciskowe, API lokalne (MQTT/HTTP), bez chmury | Shelly Pro Dimmer 2PM (LAN) | Minimalne obciążenie wg opraw; downlighty TE-dimmable |
| **GW-RS485** | Bramka Modbus RTU ↔ TCP, DIN, izolacja galwaniczna, 2 porty RS-485 | Waveshare RS485 TO ETH (B), USR-DR302, Moxa MGate | Liczniki, PC, AHU, czujniki TH, falownik, WS01 |
| **PS24 + DC-UPS** | Zasilacz 24 V DC 10 A DIN + moduł buforowy z akumulatorem 2×12 V 7–12 Ah, sygnalizacja stanu (styk → DI) | Mean Well NDR-240-24 + DR-UPS40 + akumulatory AGM | Jeden komplet na rozdzielnicę; wyjścia 24 V zabezpieczone bezpiecznikami elektronicznymi (np. Mean Well / Phoenix) |
| **SW-DIN** | Switch przemysłowy DIN 5–8 portów 1 GbE, zasilanie 24 V DC, obsługa RSTP, VLAN 802.1Q (managed L2) | Teltonika TSW110/TSW210, Planet, MikroTik (netPower Lite) | 2 uplinki do RACK; moduły ESP na portach lokalnych |
| **LM** | Licznik energii 3F Modbus RTU, klasa 1, pomiar dwukierunkowy, CT 5 A (LM01: CT 100/5 A) | Eastron SDM630-Modbus V2 (+ CT), Shelly Pro 3EM (LAN) jako alternatywa | LM01 źródło DLB |
| **HA-SRV** | Mini-PC fanless x86 (N100/N305), 16 GB RAM, NVMe 500 GB, 2× LAN, HAOS; kopie nocne na NAS/USB; MQTT (Mosquitto), ESPHome, Zigbee2MQTT | Intel NUC-class / ODROID H4 | Zapasowy obraz dysku u inwestora |

### 1.5 Adresowanie logiczne

Format: `<Tablica>/<Jednostka>.<Typ><nn>` — np. `RPral/IO1.DO05`, `R-AUT/PWM1.CH3`, `RPral/DIM1.O1`. Jednostki: `IO1…IO3` (M-IO), `PWM1…PWM2` (M-PWM), `DIM1…DIM2` (M-DIM), `GW` (GW-RS485), `LS` (listwa CO). Typy: `DI` wejście 24 V, `DO` wyjście przekaźnikowe, `CH` kanał PWM, `IN` wejście lokalne ściemniacza/PWM, `1W` magistrala 1-Wire, `RS` port RS-485. Adresy obowiązują w tabelach rozdz. 3 i w opisach zacisków.

---

## 2. ZASILANIE I ROZDZIELNICE

### 2.1 Przyłącze i WLZ

| Element | Parametr |
|---|---|
| Moc przyłączeniowa | 40 kW (wniosek do OSD o zmianę z 22 kW — pilne, przed wykonaniem ZK). Zabezpieczenie przedlicznikowe 63 A gG (3F). Uzasadnienie: bilans zimowy bez EV daje 53–56 A/fazę (rozdz. 2.3); przy 22 kW (32 A) dom nie da się zasilić bez zrzutów |
| ZK | Złącze kablowo-pomiarowe na północnej granicy działki wg Z01; licznik dwukierunkowy OSD (prosument); w ZK rezerwa pola na zabezpieczenie i miejsce na przyszłe 2. pole |
| WLZ | YKY 5×16 mm² Cu, w ziemi 0,7 m, w rurze osłonowej DVK Ø75 pod utwardzeniem, taśma ostrzegawcza; wejście do garażu 1.15 przepustem szczelnym w ścianie fundamentowej (strona północna, przy osi 1); długość ≈ 18–25 m; Δu < 1 % przy 63 A |
| Równolegle z WLZ | HDPE Ø40 (światłowód FO → RACK), 2× DVK Ø50 rezerwa (teren/brama/furtka), prowadzone w osobnym korytarzu ≥10 cm od WLZ |
| Wyłącznik główny QS-G | Rozłącznik izolacyjny 4P 63 A z cewką wybijakową (PWP) w RG; przycisk PWP (żółta obudowa, szybka) przy wejściu głównym Dz1 na elewacji obok ZK lub przy drzwiach garażu — do uzgodnienia z rzeczoznawcą ppoż. (PV > 6,5 kWp). Cewka odłącza także tor EPS (QS-B1) i wysyła stop do falownika (styk) — po PWP w budynku nie ma napięcia z żadnego źródła poza DC PV do rozłącznika DC przy falowniku |
| Pomiar główny | LM01: licznik 3F Modbus RTU z przekładnikami 100/5 A na WLZ za QS-G; źródło DLB i energii całkowitej dla HA |
| SPD | T1+T2 4P (Iimp 12,5 kA/biegun 10/350, Up ≤ 1,5 kV, np. Dehn DV M TNC/TNS 255, Hager SPN801, Eaton SPCT2) za QS-G, przewód PE ≥16 mm² do GSU, długość połączeń ≤ 0,5 m |
| GSU | Szyna wyrównawcza główna w RG (garaż) + lokalna LEP w 1.14; bednarka FeZn 30×4 z uziomu fundamentowego do GSU (2 wyprowadzenia: garaż i 1.14), LgY 16 mm² do falownika, BESS, PC, zasobników, rozdzielaczy CO, rur metalowych, konstrukcji pergoli, jacuzzi (LEP lokalna), RACK |

### 2.2 Struktura szyn

| Szyna | Zasilanie | Odbiory | Zabezpieczenie dodatkowe |
|---|---|---|---|
| **N** (sieć) | Bezpośrednio z QS-G/LM01 | EV W8 (+ rezerwa W9), grzałka PC W6, sauna W15/W16 (przez RP1-N), indukcja, piekarnik, zmywarka, blaty kuchni B i spiżarni, jacuzzi, pergola, pompy ogrodowe, oświetlenie ogrodu OG2/OG3, gniazda zewnętrzne, świąteczne, CEE garaż, ogrzewanie wpustów, nawadnianie, BESS-charge, gniazda N w 1.11/1.12/1.14, R-AUT-N, RP1-N | — |
| **B1** (backup krytyczny) | Z wyjścia EPS falownika przez QS-B1 (poz. I) | RACK/UPS, SATEL, PS24 ×4, moduły, PC sprężarka W5, PC-AUT i pompy, rekuperacja, lodówka, zamrażarka, oświetlenie całego domu, napędy osłon, bramy i furtka, zawór W7, listwy CO, cyrkulacja CWU, blat kuchni A (GN23), gniazda ogólne pokoi, PDLC, maty lustra, OG1, EL, CAM/AP (z RACK) | RCBO na: lodówkach, RACK, SATEL, PC-AUT, rekuperacji, PS24 |
| **B2** (backup komfortowy) | Jak B1, ale przez styczniki K-B2 (po jednym w RPral i RP1) | Pralka, suszarka, klimatyzacja AC-Z (+W2), grzejnik W14, bieżnia GN43 | Stycznik otwiera się po sygnale ZRZUT: EPS-STATUS=wyspa **i** (SOC < 50 % lub falownik < 15 kW). Powrót ręczny z HA lub automatyczny po powrocie sieci |

Sygnał **ZRZUT**: przekaźnik w RG (RG/IO2.DO01) sterowany logiką ESPHome z wejść EPS-STATUS (styk falownika) i SOC-LOW (styk falownika lub Modbus przez GW-RG); dodatkowo twarde sprzężenie: brak 24 V na linii ZRZUT = styczniki K-B2 otwarte (zasada fail-safe: cewki K-B2 zasilane przez linię ZRZUT, stan normalny = linia zasilona). Kabel YTKSY 2×2×0,8 z RG do RPral (C447) i RP1 (C190); w R-AUT brak odbiorów B2.

### 2.3 Bilans mocy i prądów (stan ustalony, 230/400 V)

Współczynniki k: jednoczesność dla sieci (zima, wieczór 17–21) i dla EPS. Prądy fazowe [A] przy cos φ 0,95 (0,85 dla silników). Odbiory 1F rozdzielone na fazy zgodnie z tabelami obwodów w 2.6–2.9.

| Lp | Odbiór | Szyna | Fazy | P zainst. [kW] | k sieć | k EPS | I sieć L1 / L2 / L3 [A] | I EPS L1 / L2 / L3 [A] |
|---|---|---|---|---|---|---|---|---|
| 1 | PC sprężarka W5 (założenie 12 kW th, COP ≥ 3,5) | B1 | 3F | 3,5 | 1,0 | 1,0 | 5,9 / 5,9 / 5,9 | 5,9 / 5,9 / 5,9 |
| 2 | PC grzałka szczytowa W6 | N | 3F | 6,0 | 0,5 | 0 | 4,3 / 4,3 / 4,3 | 0 |
| 3 | PC-AUT + pompy obiegowe | B1 | L1 | 0,3 | 1,0 | 1,0 | 1,4 / – / – | 1,4 / – / – |
| 4 | Rekuperator GN46 | B1 | L1 | 0,25 | 1,0 | 1,0 | 1,1 / – / – | 1,1 / – / – |
| 5 | Lodówka GN18 | B1 | L1 | 0,15 | 1,0 | 1,0 | 0,7 / – / – | 0,7 / – / – |
| 6 | Zamrażarka GN27 | B1 | L2 | 0,15 | 1,0 | 1,0 | – / 0,7 / – | – / 0,7 / – |
| 7 | Oświetlenie RPral (Q01, Q02, Q10) | B1 | L1, L2 | 0,9 | 0,7 | 0,6 | 1,4 / 1,4 / – | 1,2 / 1,2 / – |
| 8 | Oświetlenie R-AUT (Q01, Q02, Q16) | B1 | L1, L2 | 1,0 | 0,7 | 0,6 | 1,5 / 1,5 / – | 1,3 / 1,3 / – |
| 9 | Oświetlenie RP1 (Q01, Q02, Q10) | B1 | L1, L2 | 0,9 | 0,7 | 0,6 | 1,4 / 1,4 / – | 1,2 / 1,2 / – |
| 10 | Oświetlenie garażu, EL, OG1 | B1 | L3 | 0,4 | 0,8 | 0,8 | – / – / 1,4 | – / – / 1,4 |
| 11 | RACK + UPS + SATEL | B1 | L1 | 0,5 | 1,0 | 1,0 | 2,2 / – / – | 2,2 / – / – |
| 12 | PS24 ×4, sterowniki, listwy CO, zawory | B1 | L3 | 0,4 | 1,0 | 1,0 | – / – / 1,7 | – / – / 1,7 |
| 13 | Napędy 8 żaluzji, 4 karniszy, PDLC | B1 | L3 | 2,0 | 0,2 | 0,2 | – / – / 1,7 | – / – / 1,7 |
| 14 | Bramy BW, W11, furtka | B1 | L2 | 0,7 | 0,3 | 0,3 | – / 0,9 / – | – / 0,9 / – |
| 15 | Gniazda ogólne RPral (8 obw.) | B1 | L1–L3 | 2,4 | 0,6 | 0,5 | 2,1 / 2,1 / 2,1 | 1,7 / 1,7 / 1,7 |
| 16 | Gniazda ogólne R-AUT (3 obw.) | B1 | L3 | 0,9 | 0,6 | 0,5 | – / – / 2,3 | – / – / 2,0 |
| 17 | Gniazda ogólne RP1 (7 obw.) | B1 | L1–L3 | 2,1 | 0,6 | 0,5 | 1,8 / 1,8 / 1,8 | 1,5 / 1,5 / 1,5 |
| 18 | Blat kuchni A GN23 (czajnik, mikrofala) | B1 | L3 | 2,5 | 0,5 | 0,5 | – / – / 5,4 | – / – / 5,4 |
| 19 | Cyrkulacja CWU GN30 | B1 | L1 | 0,05 | 1,0 | 1,0 | 0,2 / – / – | 0,2 / – / – |
| 20 | Pralka GN3 | B2 | L2 | 2,3 | 0,6 | 0,6* | – / 6,0 / – | – / 6,0* / – |
| 21 | Suszarka GN4 (kondensacyjna z PC) | B2 | L3 | 1,5 | 0,6 | 0,6* | – / – / 3,9 | – / – / 3,9* |
| 22 | Grzejnik W14 | B2 | L1 | 0,6 | 0,5 | 0,5* | 1,3 / – / – | 1,3* / – / – |
| 23 | Bieżnia GN43 | B2 | L2 | 1,5 | 0,3 | 0,3* | – / 2,0 / – | – / 2,0* / – |
| 24 | Klimatyzacja AC-Z (+W2, W3, W17) | B2 | L3 | 3,0 | 0,6 (lato) / 0 (zima) | 0,6* | – / – / 7,8 (lato) | – / – / 7,8* |
| 25 | Płyta indukcyjna W4 | N | 3F | 7,4 | 0,5 | 0 | 5,4 / 5,4 / 5,4 | 0 |
| 26 | Piekarnik GN21 | N | L1 | 3,5 | 0,5 | 0 | 7,6 / – / – | 0 |
| 27 | Zmywarka GN19 | N | L2 | 2,0 | 0,5 | 0 | – / 4,3 / – | 0 |
| 28 | Okap, GN20, gniazda N 1.12/1.14 | N | L2, L3 | 1,5 | 0,3 | 0 | – / 1,0 / 1,0 | 0 |
| 29 | Blat B, spiżarnia A i B | N | L1, L3 | 6,0 | 0,3 | 0 | 3,9 / – / 3,9 | 0 |
| 30 | Sauna W15 + W16 | N | 3F | 9,0 | 0,5 | 0 | 6,5 / 6,5 / 6,5 | 0 |
| 31 | Wallbox W8 (11 kW) | N | 3F | 11,0 | DLB | 0 | 16 / 16 / 16 (przed DLB) | 0 |
| 32 | Jacuzzi JAC | N | 3F | 4,0 | 0,5 | 0 | 2,9 / 2,9 / 2,9 | 0 |
| 33 | Pompa deszczówki DZ-P, pompownia SZ-R | N | L1, L2 | 2,0 | 0,3 | 0 | 1,3 / 1,3 / – | 0 |
| 34 | Oświetlenie ogrodu OG2/OG3, świąteczne ŚW1/2 | N | L3 | 1,5 | 0,5 | 0 | – / – / 3,3 | 0 |
| 35 | Gniazda zewnętrzne, garaż GN33/34, CEE W12 | N | L1–L3 | 3,0 | 0,3 | 0 | 1,3 / 1,3 / 1,3 | 0 |
| 36 | Pergola W19 | N | 3F | 3,0 | 0,3 | 0 | 1,3 / 1,3 / 1,3 | 0 |
| 37 | Ogrzewanie wpustów RS-D2, TR-NAW | N | L2 | 0,4 | 0,5 | 0 | – / 0,9 / – | 0 |
| 38 | Ładowanie BESS z sieci (taryfa nocna, opcja) | N | 3F | 5,0 | 0,5 | 0 | 3,6 / 3,6 / 3,6 | 0 |

\* B2 tylko gdy falownik ≥ 15 kW i SOC > 50 %; w innym razie 0.

**Sumy (zima, wieczór):**

| Scenariusz | L1 | L2 | L3 | Wniosek |
|---|---|---|---|---|
| Sieć, wszystko z k, bez EV i bez ładowania BESS | 55,5 A | 52,9 A | 56,1 A | Mieści się w 63 A (88–89 %). Przy 32 A (22 kW) niewykonalne |
| Sieć + EV 16 A/fazę + BESS 3,6 A | 75,1 A | 72,5 A | 75,7 A | DLB **musi** ograniczyć EV do (0,9 × 63 − I_reszta); w szczycie wieczornym EV ładuje 0–4 A, w nocy (reszta ≈ 20 A) pełne 16 A |
| EPS B1 (noc zimowa, sprężarka pracuje, czajnik na blacie A) | 18,4 A (4,2 kW) | 14,4 A (3,3 kW) | 21,3 A (4,9 kW) | ≈ 12,4 kW szczyt, ≈ 9 kW bez czajnika, ≈ 4 kW średnio |
| EPS B1 + B2 (lato, wieczór) | 19,7 A | 22,4 A (5,2 kW) | 33,0 A (7,6 kW) | ≈ 17 kW; wymaga falownika ≥ 20 kW z pełną asymetrią albo zrzutu B2 |

**Energia dla BESS:** noc zimowa 12 h: baza (RACK, SATEL, PS24, lodówki, pompy, rekuperator, światło nocne) ≈ 1,2 kW → 14,4 kWh; sprężarka PC przy −15 °C ≈ 2,5 kW średnio → 30 kWh. Wniosek: magazyn 15–20 kWh pokrywa całą noc **bazy** i 2–3 h pracy sprężarki. Tryb **EPS-ECO** (ESPHome w RG): przy SOC < 30 % blokada sprężarki stykiem EVU; bezwładność podłogówki daje 6–10 h bez spadku komfortu poniżej 19 °C. Dłuższy blackout → agregat (2.4).

### 2.4 Źródła, przełączanie, N-PE, agregat

| Element | Specyfikacja |
|---|---|
| QS-B1 | Przełącznik źródła 4P 63 A, I-0-II, ręczny, z blokadą mechaniczną, styki pomocnicze położenia → RG/IO2.DI04. Poz. I: wyjście EPS/Backup falownika (praca normalna, na stałe). Poz. II: tor rezerwowy z QS-B2. Tor N: styk N zamyka się pierwszy, otwiera ostatni (wersja „N wyprzedzający”) |
| QS-B2 | Przełącznik 4P 63 A, I-0-II, styki pomocnicze → RG/IO2.DI05. Poz. I: sieć (bypass serwisowy falownika — szyna B zasilana wprost z szyny N przez MCB C40 3P). Poz. II: gniazdo agregatu AGR |
| AGR | Gniazdo wtykowe CEE 32 A 5P (wejściowe, męskie w obudowie IP67 z klapką) na elewacji garażu przy bramie, h 120 cm; kabel YKY 5×6 do QS-B2; MCB C32 3P; kontrolka obecności napięcia agregatu; licznik godzin opcjonalnie. Agregat: 3F, 12–15 kVA, AVR lub inwertorowy, N izolowany (bez własnego zwarcia N-PE), uruchamiany ręcznie (opcja: auto-start stykiem RG/IO2.DO02) |
| Punkt N-PE | Jeden, na GSU w RG, trwały w każdym trybie (sieć, wyspa, agregat, bypass). Wymaganie dla falownika: tor N na wyjściu EPS **nieprzełączany** (N wspólny z wejściem GRID) albo przekaźnik N-PE wyspy wyłączony, bo bonding zapewnia instalacja. Agregat podłączony 4P (z N) bez bondingu po stronie agregatu. Dzięki temu RCD na szynie B działają w każdym trybie |
| Ochrona zwarciowa w wyspie | Falownik ogranicza prąd zwarcia do 1,5–2 × In przez kilkadziesiąt ms — MCB typu B mogą nie zadziałać. Wymaganie: wszystkie obwody B z RCD 30 mA (zwarcie do PE wyłącza RCD), MCB B6–B16, kable krótkie, pomiar impedancji pętli; obwody 3F na B (sprężarka) z RCD 4P |
| Przejście sieć → wyspa | Automatyczne przez falownik ≤ 20 ms (preferowane ≤ 10 ms). PS24 z DC-UPS i UPS RACK pokrywają przerwę; styk EPS-STATUS → RG/IO2.DI01 |
| Powrót sieci | Automatyczny, synchronizacja przez falownik; po powrocie ZRZUT znosi się po 60 s (K-B2 zamykają się kolejno co 5 s) |
| Falownik — kable | GRID: YDY 5×10 z RG (MCB C32 3P + RCD 4P A 300 mA selektywny, jeśli DTR wymaga); EPS: YDY 5×10 do QS-B1.I (MCB C40 3P w RG); PE LgY 16 do GSU; Modbus RTU (RS-485) do GW-RG; styki: EPS-STATUS, SOC-LOW, ALARM → RG/IO2.DI01–DI03; styk stop od cewki PWP |
| PV DC | Strefy PV: 3 (dach D1 południe/wschód/zachód wg A03) ×  łańcuchy wg projektu PV; kable solarne 6 mm² H1Z2Z2-K w osobnych trasach, rozłącznik DC przy falowniku, SPD DC T1+T2 (jeśli odstęp s od LPS niezachowany) lub T2; oznakowanie wg wytycznych PSP; uzgodnienie z rzeczoznawcą ppoż. |
| BESS | LFP, 15–20 kWh użytecznych, modułowy (rozbudowa do 30 kWh), w garażu przy falowniku, odległość ≥ 1 m od stanowiska EV, czujka DET01 (ciepło/dym) nad strefą, temperatura garażu ≥ 5 °C (garaż w bryle, ocieplony wg PB) |

### 2.5 Wymagania dla falownika hybrydowego (do karty doboru)

| Parametr | Minimum | Zalecane |
|---|---|---|
| Moc AC ciągła (sieć) | 10 kW | 12–15 kW |
| Moc EPS ciągła | 12 kW, 3F | 15–20 kW |
| Moc EPS na fazę (asymetria) | ≥ 5 kW ciągle, ≥ 7,5 kW / 10 s | 100 % mocy znamionowej na jednej fazie |
| Przeciążalność EPS | 150 % / 10 s (rozruch sprężarki z soft-startem) | 200 % / 3 s |
| Czas przełączenia | ≤ 20 ms | ≤ 10 ms |
| Tor N w EPS | nieprzełączany lub konfigurowalny bonding = OFF | — |
| Styki bezpotencjałowe | EPS-STATUS, ALARM; SOC przez Modbus | + SOC-LOW programowalny, + GEN start |
| Komunikacja | Modbus RTU (RS-485) z udokumentowaną mapą rejestrów, lokalnie, bez chmury | + Modbus TCP, + integracja HA potwierdzona (np. integracja społeczności z ≥ 1 rok historii) |
| Wejście agregatu | Niewymagane (agregat na QS-B2) | Port GEN z ładowaniem BESS z agregatu |
| Moc PV DC | ≥ 1,2 × moc PV (projekt PV: 12–15 kWp, 3 MPPT) | 3–4 MPPT |
| Zgodność | NC RfG, PN-EN 50549-1, certyfikat OSD (PGE), deklaracja do przyłączenia mikroinstalacji ≤ 50 kW | — |
| Przykłady klas spełniających (do weryfikacji DTR w dniu zakupu) | Deye SUN-12K/15K/20K-SG01HP3, Solax X3-Ultra, Fox ESS H3-Pro, Sofar HYD 15–20KTL-3PH, GoodWe ET 15–20 kW, Huawei SUN2000-12/15/20KTL-M5 + Backup Box | — |

### 2.6 RG — rozdzielnica główna (garaż 1.15)

| Obwód | Szyna | Faza | Odbiór | Zabezp. | RCD / grupa | Kabel | P [kW] |
|---|---|---|---|---|---|---|---|
| RG-Q01 | N | L1-L3 | Zasilanie sekcji N rozdzielnicy R-AUT | C40 3P | — (RCD w R-AUT) | YDY 5×10 | 18,00 |
| RG-Q02 | N | L1-L3 | Zasilanie sekcji N RP1 (sauna W15) | C25 3P | — (RCD w RP1) | YDY 5×4 | 9,00 |
| RG-Q03 | N | L1-L3 | Wallbox W8 11 kW | C20 3P | RCD 4P 40 A typ B 30 mA | YDY 5×6 | 11,00 |
| RG-Q04 | N | L1-L3 | Rezerwa wallbox W9 — tylko miejsce 8 modułów + szyna; peszel Ø50 | — (miejsce) | — (miejsce RCD typ B) | Peszel Ø50 | 0,00 |
| RG-Q05 | N | L1-L3 | Grzałka PC W6 (blokada EVU sprzętowo przez stycznik) | B16 3P | RCD 4P 25 A typ A 30 mA | YDY 5×2,5 | 6,00 |
| RG-Q06 | N | L1-L3 | Rezerwa jacuzzi JAC | C20 3P | RCD 4P 40 A typ A 30 mA | YKY 5×4 | 7,00 |
| RG-Q07 | N | L1-L3 | Pergola W19 | B16 3P | RCD 4P 25 A typ A 30 mA | YKY 5×2,5 | 3,00 |
| RG-Q08 | N | L1 | Gniazdo tarasowe GN48 | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 2,00 |
| RG-Q09 | N | L2 | Robot koszący ROB | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 0,20 |
| RG-Q10 | N | L1 | Pompa deszczówki DZ-P | RCBO C16 | RCBO 30 mA A | YKY 3×2,5 | 1,10 |
| RG-Q11 | N | L2 | Rezerwa pompowni SZ-R | RCBO C16 | RCBO 30 mA A | YKY 3×2,5 | 1,10 |
| RG-Q12 | N | L3 | Oświetlenie ogrodu OG2 + OG3 | RCBO B10 | RCBO 30 mA A | YKY 3×2,5 | 0,40 |
| RG-Q13 | N | L3 | Gniazda świąteczne ŚW1, ŚW2 (sterowane) | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 1,00 |
| RG-Q14 | N | L1 | Gniazda elewacyjne GZ01–GZ04 | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 2,00 |
| RG-Q15 | N | L1-L3 | Gniazdo 3F CEE 16 A W12 | B16 3P | RCD 4P 25 A typ A 30 mA | YDYp 5×2,5 | 3,00 |
| RG-Q16 | N | L2 | Gniazda garażu GN33, GN34 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 2,00 |
| RG-Q17 | N | L2 | Grzanie rynien RS-D2 | RCBO B10 | RCBO 30 mA A | YDYp 3×1,5 | 0,60 |
| RG-Q18 | N | L2 | Transformator nawadniania TR-NAW 24 V AC + DOL | RCBO B6 | RCBO 30 mA A | YDYp 3×1,5 | 0,10 |
| RG-Q19 | N | L1-L3 | Falownik W10 — wejście GRID | C32 3P | wg DTR falownika (RCD 4P A 300 mA, jeśli wymagany) | YDY 5×10 | 15,00 |
| RG-Q20 | N | L1-L3 | Bypass serwisowy → QS-B2 poz. I | C40 3P | — | H07V-K 10 mm² (wewn.) | 0,00 |
| RG-Q21 | AGR | L1-L3 | Wejście agregatu AGR → QS-B2 poz. II | C32 3P | — | YKY 5×6 | 0,00 |
| RG-Q22 | EPS | L1-L3 | Wyjście EPS falownika → QS-B1 poz. I | C40 3P | — | YDY 5×10 | 0,00 |
| RG-Q31 | B1 | L1-L3 | Pompa ciepła — sprężarka W5 | C16 3P | RCD 4P 25 A typ B 30 mA (wg DTR PC) | YDY 5×4 | 6,00 |
| RG-Q32 | B1 | L1-L3 | Zasilanie sekcji B1 R-AUT | C32 3P | — (RCD w R-AUT) | YDY 5×10 | 9,00 |
| RG-Q33 | B1 | L1-L3 | Zasilanie RPral (B1 + B2 przez K-B2 w RPral) | C25 3P | — (RCD w RPral) | YDY 5×6 | 10,00 |
| RG-Q34 | B1 | L1-L3 | Zasilanie RP1 (B1 + B2 przez K-B2 w RP1) | C32 3P | — (RCD w RP1) | YDY 5×10 | 10,00 |
| RG-Q35 | B1 | L1 | RACK — UPS W20 | RCBO B16 | RCBO 30 mA A (osobny) | YDYp 3×2,5 | 1,20 |
| RG-Q36 | B1 | L1 | SATEL SAT-AC | RCBO B6 | RCBO 30 mA A (osobny) | YDYp 3×1,5 | 0,05 |
| RG-Q37 | B1 | L3 | PS24-RG + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,30 |
| RG-Q38 | B1 | L3 | Oświetlenie garażu Gr1, Gr2 | RCBO B10 | RCBO 30 mA A | YDYp 3×1,5 | 0,20 |
| RG-Q39 | B1 | L2 | Napęd bramy garażowej W11 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 0,50 |
| RG-Q40 | B1 | L2 | Brama wjazdowa BW | RCBO B16 | RCBO 30 mA A | YKY 3×2,5 | 0,50 |
| RG-Q41 | B1 | L2 | Furtka / zasilacz FT-Z | RCBO B6 | RCBO 30 mA A | YKY 3×1,5 | 0,05 |
| RG-Q42 | B1 | L3 | Oświetlenie OG1 + EL | RCBO B10 | RCBO 30 mA A | YKY 3×2,5 / 3×1,5 | 0,30 |

### 2.7 R-AUT — podrozdzielnica parteru (1.14)

Zasilanie: C449 YDY 5×10 z RG-Q01, L ≈ 4 m; C450 YDY 5×10 z RG-Q32, L ≈ 4 m.

| Obwód | Szyna | Faza | Odbiór | Zabezp. | RCD / grupa | Kabel | P [kW] |
|---|---|---|---|---|---|---|---|
| RA-Q01 | B1 | L1 | Oświetlenie 1.09/1.10: S1, S2, J1, LZ-S, LZ-J, PN3/HA1 (rezerwa) | B10 | RA1 (RCD 4P 40 A A 30 mA) | YDYp 3×1,5 | 0,60 |
| RA-Q02 | B1 | L2 | Oświetlenie 1.11–1.14: Ku1, Ku2, Śl, Sp, PG1, PN4 (rezerwa) | B10 | RA2 | YDYp 3×1,5 | 0,40 |
| RA-Q03 | B1 | L3 | LZ2 — zasilacze LED grupy A (J3, Ku3) w przedziale R-AUT | B6 | RA3 | H07V-K (wewn.) | 0,15 |
| RA-Q04 | B1 | L3 | Gniazda RTV salonu GN14, GN15 | B16 | RA2 | YDYp 3×2,5 | 1,00 |
| RA-Q05 | B1 | L1 | Gniazda salonu GN16, GN59, robot GN17 | B16 | RA2 | YDYp 3×2,5 | 1,00 |
| RA-Q06 | B1 | L2 | Napędy N5–N8 | B10 | RA3 | YDYp 4×1,5 | 0,60 |
| RA-Q07 | B1 | L1 | Lodówka GN18 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 0,20 |
| RA-Q08 | B1 | L2 | Zamrażarka GN27 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 0,20 |
| RA-Q09 | B1 | L3 | Blat kuchni GN23 | B16 | RA1 | YDYp 3×2,5 | 2,00 |
| RA-Q10 | B1 | L1 | Automatyka PC-AUT + listwa LS01 | RCBO B10 | RCBO 30 mA A | YDYp 3×2,5 | 0,50 |
| RA-Q11 | B1 | L2 | Pompka CWU GN30 + zmiękczacz GN31 | B16 | RA3 | YDYp 3×2,5 | 0,20 |
| RA-Q12 | B1 | L3 | Gniazdo serwisowe GN32 | B16 | RA1 | YDYp 3×2,5 | 1,00 |
| RA-Q13 | B1 | L3 | PS24-RA + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,30 |
| RA-Q21 | N | L1-L3 | Płyta indukcyjna W4 | B16 3P | RCD 4P 25 A A 30 mA (własny) | YDYp 5×4 | 7,40 |
| RA-Q22 | N | L1 | Piekarnik GN21 | B16 | RA-N1 (RCD 4P 40 A A 30 mA) | YDYp 3×2,5 | 3,50 |
| RA-Q23 | N | L2 | Zmywarka GN19 | B16 | RA-N1 | YDYp 3×2,5 | 2,20 |
| RA-Q24 | N | L3 | Blat kuchni GN24 + GN25 | B16 | RA-N1 | YDYp 3×2,5 | 2,00 |
| RA-Q25 | N | L2 | Okap GN22 (przez K-OK) + filtr GN20 | B10 | RA-N2 (RCD 4P 40 A A 30 mA) | YDYp 3×2,5 | 0,40 |
| RA-Q26 | N | L1 | Spiżarnia blat A GN28 | B16 | RA-N2 | YDYp 3×2,5 | 2,00 |
| RA-Q27 | N | L3 | Spiżarnia blat B GN29 | B16 | RA-N2 | YDYp 3×2,5 | 2,00 |
| RA-Q28 | N | L2 | Gniazdo śluzy GN26 | B16 | RA-N2 | YDYp 3×2,5 | 1,00 |

### 2.8 RPral — podrozdzielnica strefy prywatnej (1.03)

Zasilanie: C020 YDY 5×6 z RG-Q33, L ≈ 17 m.

| Obwód | Szyna | Faza | Odbiór | Zabezp. | RCD / grupa | Kabel | P [kW] |
|---|---|---|---|---|---|---|---|
| RPral-Q01 | B1 | L1 | Oświetlenie 1.01–1.04 (K1, K3, K4, KN-P, Pr1, G1, G2, LN01) | B10 | P1 (RCD 4P 40 A A 30 mA) | YDYp 3×1,5 | 0,30 |
| RPral-Q02 | B1 | L2 | LZ1 — zasilacze LED grupy A (K2, Ł3, SM4, WC2) | B6 | P2 | H07V-K (wewn.) | 0,20 |
| RPral-Q03 | B1 | L3 | Oświetlenie 1.05–1.08 + PN1/PN2 (rezerwa) | B10 | P3 | YDYp 3×1,5 | 0,40 |
| RPral-Q04 | B1 | L2 | Gniazda GN1, GN2, GN60 | B16 | P2 | YDYp 3×2,5 | 1,00 |
| RPral-Q05 | B2 | L2 | Pralka GN3 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 2,20 |
| RPral-Q06 | B2 | L3 | Suszarka GN4 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 1,00 |
| RPral-Q07 | B1 | L3 | Pralnia GN5, GN6, GN54 | B16 | P3 | YDYp 3×2,5 | 1,00 |
| RPral-Q08 | B1 | L1 | Gabinet 1.04 GN7, GN8, GN51–53 | B16 | P2 | YDYp 3×2,5 | 1,00 |
| RPral-Q09 | B1 | L1 | Napędy N1–N4, N10 | B10 | P3 | YDYp 4×1,5 | 0,60 |
| RPral-Q10 | B1 | L1 | Łazienka 1.05 GN9, GN50 | B16 | P1 | YDYp 3×2,5 | 1,50 |
| RPral-Q11 | B1 | L2 | Sypialnia GN10, GN11, GN57, GN58 | B16 | P1 | YDYp 3×2,5 | 1,00 |
| RPral-Q12 | B1 | L3 | RTV sypialni GN12 | B16 | P2 | YDYp 3×2,5 | 0,50 |
| RPral-Q13 | B1 | L3 | Garderoba GN55, GN56 + WC GN13 | B16 | P1 | YDYp 3×2,5 | 1,50 |
| RPral-Q14 | B2 | L1 | Klimatyzator multi-split AC-Z (W2, W3, W17 z jednostki) | RCBO C16 | RCBO 30 mA A | YKY 3×2,5 | 2,50 |
| RPral-Q15 | B1 | L3 | Listwa CO LS02 | RCBO B6 | RCBO 30 mA A | YDYp 3×1,5 | 0,10 |
| RPral-Q16 | B1 | L2 | PS24-RPral + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,30 |

### 2.9 RP1 — podrozdzielnica piętra (2.07)

Zasilanie: C188 YDY 5×10 z RG-Q34, L ≈ 20 m; C451 YDY 5×4 z RG-Q02, L ≈ 20 m.

| Obwód | Szyna | Faza | Odbiór | Zabezp. | RCD / grupa | Kabel | P [kW] |
|---|---|---|---|---|---|---|---|
| RP1-Q01 | B1 | L1 | Oświetlenie 2.01–2.03 (K6, KN, P02.1, P2, LN03, ŁP, Sa1) | B10 | R1 (RCD 4P 40 A A 30 mA) | YDYp 3×1,5 | 0,40 |
| RP1-Q02 | B1 | L2 | LZ3 — zasilacze LED grupy A (ŁP2.03.05, P2.02.2, P2.04.2, Si2) | B6 | R2 | H07V-K (wewn.) | 0,20 |
| RP1-Q03 | B1 | L3 | Oświetlenie 2.04–2.07 + PDLC W18 | B10 | R3 | YDYp 3×1,5 | 0,30 |
| RP1-Q04 | B1 | L2 | Hol i magazynek GN35, GN63, GN64, GN47, GN49, GN65 | B16 | R2 | YDYp 3×2,5 | 1,50 |
| RP1-Q05 | B1 | L3 | Pokój 2.02 GN36, GN37, GN62, GN73 | B16 | R3 | YDYp 3×2,5 | 1,00 |
| RP1-Q06 | B1 | L1 | Łazienka 2.03 GN38, GN61 | B16 | R3 | YDYp 3×2,5 | 1,50 |
| RP1-Q07 | B1 | L2 | Pokój 2.04 GN39, GN40, GN70, GN72 | B16 | R1 | YDYp 3×2,5 | 1,00 |
| RP1-Q08 | B1 | L3 | Pokój 2.05 GN41, GN42, GN69, GN71 | B16 | R1 | YDYp 3×2,5 | 1,00 |
| RP1-Q09 | B1 | L1 | Siłownia 2.06 GN44, GN45, GN66–68 | B16 | R1 | YDYp 3×2,5 | 1,00 |
| RP1-Q10 | B1 | L2 | Rekuperator GN46 | RCBO B10 | RCBO 30 mA A | YDYp 3×2,5 | 0,30 |
| RP1-Q11 | B1 | L3 | PS24-RP1 + DC-UPS | RCBO B6 | RCBO 30 mA A | H07V-K (wewn.) | 0,30 |
| RP1-Q12 | B1 | L1 | Listwa CO LS03 | RCBO B6 | RCBO 30 mA A | YDYp 3×1,5 | 0,10 |
| RP1-Q13 | B2 | L1 | Grzejnik łazienki W14 | RCBO B10 | RCBO 30 mA A | YDYp 3×2,5 | 0,60 |
| RP1-Q14 | B2 | L2 | Bieżnia GN43 | RCBO B16 | RCBO 30 mA A | YDYp 3×2,5 | 2,00 |
| RP1-Q21 | N | L1-L3 | Sauna W15 9 kW + sterownik W16 | B16 3P | RCD 4P 25 A A 30 mA | YDY 5×4 | 9,00 |

### 2.10 Sieć, RACK, VLAN

**RACK 19″ 22U, głębokość 600 mm, w 1.14** (obok R-AUT i SATEL). Wentylacja: panel wentylatorów z termostatem 35 °C; temperatura pomieszczenia ≤ 30 °C (latem odprowadzenie ciepła przez wywiew rekuperacji z 1.14, min. 30 m³/h).

| U | Urządzenie | Wymaganie |
|---|---|---|
| 1 | Przełącznica światłowodowa + ONT operatora | Wejście FO (HDPE Ø40, C307) |
| 1 | Router / firewall | 2 × WAN (FO + LTE/5G ANT2), VLAN, DHCP z rezerwacjami, DNS lokalny, WireGuard do zdalnego dostępu (bez przekierowania portów do HA). Przykład: MikroTik RB5009, Ubiquiti UCG-Max, OPNsense na mini-PC |
| 1 | **SW-A** — switch PoE | 24 × 1 GbE PoE+ (802.3at), budżet ≥ 400 W, 2–4 × SFP+, L2 zarządzany, RSTP, VLAN, IGMP snooping. Urządzenia: AP01–AP04, CAM01–CAM07, FT, PN1–PN4, HA1, ZB01, ANT2, uplinki A z SW-DIN |
| 1 | **SW-B** — switch automatyki/LAN | 48 × 1 GbE (lub 24 + 24 na patchpanelach), 2 × SFP+, L2 zarządzany, RSTP. Urządzenia: LAN01–LAN08, HA-SRV, NVR, NAS, ETHM-1 Plus, wzmacniacze audio, uplinki B z SW-DIN |
| 2 × 1 | Patchpanele 24 × RJ45 Cat.6 (PP01–PP48) | Opis portu = ID kabla Cxxx |
| 1 | Panel SPD-ETH 8 × RJ45 PoE (np. Dehn DPA M CAT6, Citel MJ8-POE) | Na każdy kabel zewnętrzny: CAM01–CAM06, FT, AP04, ANT2, WS01/WS02 (przez R-AUT), BW-S, SZ, DZ-S, GRUNT, LIST (13 szt.: 8 w RACK + 5 w RG-A/R-AUT na szynie DIN); ekran/PE do LEP w 1.14 |
| 1 | HA-SRV (mini-PC fanless) na półce | Patrz 1.4 |
| 2 | NVR 8–16 kanałów PoE-off (zasilanie kamer z SW-A), ONVIF Profile S/T, 2 × HDD 4 TB RAID1, zapis 30 dni | Bez chmury; dostęp tylko przez VPN |
| 1 | Wzmacniacze strefowe audio (strefy 1–3) — AUDIO-1.14 | 2 × 50 W/strefę, sterowanie IP lokalne; strefy 4–5 w AUDIO-2.07 (szafka w 2.07, zasilanie z GN49) |
| 2 | UPS online 2 kVA / 1,8 kW, karta sieciowa (SNMP / NUT) | Autonomia ≥ 60 min przy 300 W (sieć + HA + NVR + kamery); styk UPS-OK → RG/IO2.DI06 (przez kabel RG–RACK) |
| 1 | Listwa PDU 8 × C13 z UPS | — |

**VLAN**

| VLAN | Nazwa | Członkowie | Dostęp do internetu |
|---|---|---|---|
| 10 | MGMT | Switche, router, UPS, SW-DIN, AP (zarządzanie) | Nie (tylko aktualizacje z listy) |
| 20 | LAN | Komputery, TV, telefony (Wi-Fi SSID główny) | Tak |
| 30 | IoT | Moduły ESP (M-IO, M-PWM, GW), Shelly, ETHM-1, LS01–LS03, PC, AHU, wallbox, falownik, liczniki, ZB01 | **Nie**; dostęp tylko z HA-SRV (reguła firewall) |
| 40 | CCTV | Kamery, NVR, FT (SIP) | **Nie** |
| 50 | GUEST | Wi-Fi gości | Tak, izolacja klientów |
| 60 | SERW | HA-SRV, NAS, MQTT | Tak (aktualizacje), dostęp z 20 przez reguły |

Adresacja statyczna lub rezerwacje DHCP dla wszystkich urządzeń VLAN 30/40; konfiguracje ESPHome w repozytorium (git) z kopią u inwestora; OTA tylko z HA-SRV. Wariant oszczędnościowy (dopuszczalny): jeden switch PoE 48 portów i jeden uplink na rozdzielnicę — traci się redundancję ścieżki, logika lokalna działa bez zmian.

### 2.11 Wymagania interfejsów pompy ciepła (PC) i rekuperatora (AHU)

| Interfejs | Pompa ciepła W5/HV01 | Rekuperator GN46/HV02 |
|---|---|---|
| Modbus RTU (RS-485) | Wymagany, z publiczną mapą rejestrów: tryb, nastawy CO/CWU, temperatury, moc, alarmy, licznik energii | Wymagany: bieg / wydatek, tryby (dom, poza, boost, kominek), temperatury, filtry, by-pass, alarmy |
| SG-Ready | 2 styki (SG1, SG2) ← RG/IO2.DO04/DO05 (kabel C418) | — |
| EVU / blokada OSD | Wejście blokady sprężarki ← RG/IO2.DO03 (EPS-ECO przy SOC < 30 %) | — |
| Zapotrzebowanie CO | Wejście „heat demand” ← styk zbiorczy LS01 (C432): PC pracuje tylko przy otwartej strefie | — |
| STOP pożarowy | — | Wejście STOP ← SATEL OUT5 (C433) przy alarmie DET (sprzętowo, bez HA) |
| Tryb kominek | — | Z HA lub przycisk na panelu AHU; nadciśnienie przy pracy kominka (TK01 informacyjnie) |
| Zasilanie | 3F 400 V; sprężarka na B1 (EPS), grzałka W6 na N; rozruch: soft-start / inwerter, prąd rozruchowy ≤ 1,5 × In | 230 V, B1, ≤ 300 W |
| Praca bez HA | Pełna, własny sterownik i krzywa grzewcza | Pełna, własny harmonogram |

Kryteria doboru: modele dostępne w PL z integracją HA (natywną lub społecznościową, stabilną ≥ 1 rok). Przykłady klas spełniających wymagania (sprawdzić aktualny DTR): PC — Panasonic Aquarea (z CZ-TAW1/Modbus), Viessmann Vitocal 250-A (Modbus przez moduł), NIBE S2125 + SMO S40 (Modbus), Daikin Altherma 3 (Modbus przez adapter); AHU — Zehnder ComfoAir Q (ComfoConnect / Modbus), Brink Flair (Modbus), Komfovent Domekt (Modbus RTU natywnie).

### 2.12 Obudowy, moduły DIN, rozmieszczenie

| Rozdzielnica | Lokalizacja | Moduły zajęte (×1,3 rezerwy) | Obudowa | Zawartość |
|---|---|---|---|---|
| **RG-E** (energia) | Garaż 1.15, ściana zachodnia, h dolnej krawędzi 40 cm | ≈ 160 | Natynkowa IP41, 9 rzędów × 24 mod., klasa II, drzwi pełne, zamek | QS-G + cewka PWP, SPD T1+T2, LM01 + CT, szyny N / B1, QS-B1, QS-B2, obwody RG-Q01–Q42, miejsce RG-Q04 (W9), GSU obok |
| **RG-A** (automatyka) | Garaż 1.15, obok RG-E | ≈ 60 + przedział SPD-ETH | Natynkowa 6 rzędów × 24 mod. | PS24-RG + DC-UPS + akumulator, SW-DIN-RG, IO1–IO3, GW-RG, K-ZRZUT, TR-NAW, przekaźniki SG/EVU, SPD-ETH dla kabli terenowych (5 szt.) |
| **R-AUT** | 1.14, ściana północna | ≈ 145 | 8 × 24 mod., głębokość 120 mm | Sekcja B1 (RA-Q01–Q13), sekcja N (RA-Q21–Q28), K-OK, PS24-RA, SW-DIN-RA, IO1–IO2, PWM1–PWM2, DIM1–DIM2, GW-RA, przedział LZ2 (zasilacze J3, Ku3: 2 × 60 W) |
| **RPral** | Pralnia 1.03, zabudowa, dostęp od przodu | ≈ 134 | 8 × 24 mod. (podtynkowa lub w szafie z wentylacją) | RPral-Q01–Q16, K-B2, PS24, SW-DIN, IO1–IO3, PWM1–PWM2, DIM1, GW, przedział LZ1 (zasilacze K2, Ł3, SM4, WC2: 4 × 60–100 W) |
| **RP1** | 2.07, przy wejściu | ≈ 125 | 7 × 24 mod. | RP1-Q01–Q14, sekcja N (Q21), K-B2, PS24, SW-DIN, IO1–IO2, PWM1–PWM2, GW, przedział LZ3 (zasilacze ŁP2.03.05, P2.02.2, P2.04.2, Si2) |
| **RACK** | 1.14 | 22U | Szafa stojąca 600 × 600 | Patrz 2.10 |
| **SATEL** | 1.14 | — | Obudowa OPU-4 P + zasilacz 40 VA + akumulator 17 Ah | INTEGRA 64 Plus, ETHM-1 Plus, 6 × INT-E, INT-ORS, kontroler zamka Dz1 |
| **LZ-S** | Szafka RTV salonu 1.09 (13400; −15600), od frontu | — | Puszka/obudowa wentylowana w szafce | Repeater PWM 24 V (3 kanały) + zasilacz 24 V 150 W (S3, S4); zasilanie 230 V z RA/IO1.DO10 |
| **LZ-J** | Pod schodami (6800; −8900), rewizja 30 × 30 cm | — | Puszka wentylowana | Repeater PWM 24 V (2 kanały) + zasilacz 24 V 150 W (J2); zasilanie z RA/IO1.DO11 |

**Pomieszczenie 1.14 jest ciasne** (R-AUT, RACK, SATEL, CO01/LS01, PC wewn., zasobnik, zmiękczacz, W7). Wymagany rysunek elewacji ściany 1:20 przed zamówieniem obudów: strefa przed rozdzielnicami ≥ 70 cm wolna, RACK z drzwiami otwieranymi na 90°. Jeśli się nie zmieści: sekcja N z R-AUT (RA-Q21–Q28) przechodzi do RG-E, a do kuchni idą kable z garażu (+ ≈ 8 m na obwód).

Oznaczenia: każdy aparat opisany ID obwodu (np. RA-Q09), każdy kabel na obu końcach ID Cxxx (opaska drukowana), zaciski modułów opisane adresem (np. IO1.DI05 = KL25.k1). Schematy jednokreskowe w drzwiach rozdzielnicy.

---

## 3. WARSTWY CAD

### 3.0 Definicje warstw (CADCraft)

Jednostka: mm. Układ odniesienia: przecięcie osi 1/A (jak W01/W02, K00). Bloki: atrybuty `ID`, `POM`, `H`, `ROZDZ`, `ADRES`, `OBWOD`, `KABEL`, `GR`. Tekst ID 2,5 mm (1:50). Każda tabela poniżej jest gotowa do importu jako atrybuty bloków (kolumny = atrybuty).

| Warstwa | Kolor ACI | Rodzaj linii | Grubość | Symbole (legenda K00 + uzupełnienia) |
|---|---|---|---|---|
| E-OSW-PUNKTY | 30 | Continuous | 0,25 | wypust sufitowy ⊗, kinkiet, taśma LED (linia + punkt zasilania), oznaczenie grupy A/B/C |
| E-OSW-STEROWANIE | 3 | Continuous | 0,25 | KLn (prostokąt z liczbą klawiszy), MW/CZ/PNO (okrąg z literą) |
| E-GNIAZDA | 1 | Continuous | 0,25 | gniazdo pojedyncze/2×/3×/4×, IP44/IP55, USB |
| E-SILA | 6 | Continuous | 0,25 | wypust 3F (3), puszka urządzenia, gniazdo CEE |
| E-NAPEDY | 4 | Continuous | 0,25 | M w kwadracie + strzałki ↑↓ |
| E-HVAC | 140 | Continuous | 0,25 | TS (termostat), LS, CO, PC, AHU |
| E-SATEL | 2 | Continuous | 0,25 | KT, PIR, DET, ZA, SY, MAN wg legendy SATEL |
| E-LAN | 5 | Continuous | 0,25 | RJ45 1×/2×, AP, CAM, PN (tablet), AU |
| E-TRASY | 8 | DASHED (sygnał) / Continuous (energia) | 0,25 | koryto, rura, przepust Pnn |
| E-ROZDZIELNICE | 7 | Continuous | 0,25 | obrys obudowy + etykieta |
| E-TEREN | 94 | Continuous (energia), DASHED (sygnał) | 0,25 | jak warstwy wewnętrzne + rura osłonowa |
| E-DACH | 52 | Continuous | 0,25 | PV, maszt, zwód LPS (linia z kropkami) |
| E-OPISY | 7 | Continuous | 0,18 | opisy tras, numery obwodów, wymiary |
| E-PION | 1 | PHANTOM | 0,35 | oś pionu X 2858; Y −8727 (obie kondygnacje) |

### 3.1 E-OSW-PUNKTY

Wypusty oświetleniowe i grupy LED. Grupa LED: A = centralny PWM + zasilacz w LZ rozdzielnicy; B = 230 V z przekaźnika + zasilacz lokalny w miejscu dostępnym; C = PWM po Cat.6 do repeatera + zasilacz w LZ-S/LZ-J.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **K1** | 1.01 | Oprawa sufitowa główna wiatrołapu 230 V | sufit | 10350; -6030 | RPral | IO1.DO01 | RPral-Q01 | C001 | YDYp 3×1,5 | RPral | 8 | — | zmiana | — |
| **K2** | 1.01 | Taśma LED CCT 2700–4000 K w zabudowie, ≈3 m, ≤45 W | zabudowa | 11120; -5420 | RPral | PWM2.CH1-2 | RPral-Q02 | C002 | YDYp 3×2,5 (24 V DC) | RPral | 7 | A | zmiana | — |
| **K3** | 1.01 | LED szafy wnękowej; zasilacz 24 V 30 W w górnej blendzie szafy, kontaktron drzwi | mebel | 8150; -5190 | RPral | stałe (kontaktron 24 V) | RPral-Q01 | C003 | YDYp 3×1,5 | RPral | 11 | B | zmiana | Szafa wg W01 (ściana zachodnia 1.01); przewód wyprowadzić w górnej części szafy, zapas 1,5 m |
| **KN-P1** | 1.01 | Oprawa przypodłogowa 230 V, 1–2 W, 2700 K | 30 | 10411; -6044 | RPral | IO1.DO03 | RPral-Q01 | C349 | YDYp 3×1,5 | RPral | 7 | — | zmiana | — |
| **K4a** | 1.02 | Oprawa sufitowa korytarza, grupa K4 (1/3), home-run | sufit | 10774; -9120 | RPral | IO1.DO02 | RPral-Q01 | C007 | YDYp 3×1,5 | RPral | 6 | — | zmiana | — |
| **K4b** | 1.02 | Oprawa sufitowa korytarza, grupa K4 (2/3) | sufit | 12724; -9127 | RPral | IO1.DO02 | RPral-Q01 | C346 | YDYp 3×1,5 | K4a | 3 | — | zmiana | Mostek od K4a |
| **K4c** | 1.02 | Oprawa sufitowa korytarza, grupa K4 (3/3) | sufit | 14680; -9140 | RPral | IO1.DO02 | RPral-Q01 | C008 | YDYp 3×1,5 | K4b | 3 | — | zmiana | Mostek od K4b |
| **KN-P2** | 1.02 | Oprawa przypodłogowa 230 V na drodze z 1.04 | 30 | 13900; -8219 | RPral | IO1.DO04 | RPral-Q01 | C352 | YDYp 3×1,5 | RPral | 5 | — | zmiana | — |
| **Pr1b** | 1.03 | Oprawa sufitowa pralni (1/2), home-run | sufit | 12895; -7344 | RPral | IO1.DO05 | RPral-Q01 | C013 | YDYp 3×1,5 | RPral | 5 | — | zmiana | — |
| **Pr1a** | 1.03 | Oprawa sufitowa pralni (2/2) | sufit | 12940; -5511 | RPral | IO1.DO05 | RPral-Q01 | C353 | YDYp 3×1,5 | Pr1b | 3 | — | zmiana | Mostek od Pr1b |
| **G1** | 1.04 | Oprawa główna gabinetu / pokoju gościnnego | sufit | 15400; -5680 | RPral | IO1.DO06 | RPral-Q01 | C023 | YDYp 3×1,5 | RPral | 10 | — | zmiana | — |
| **G2** | 1.04 | LED szafy; zasilacz 24 V 30 W w górnej blendzie, kontaktron | mebel | 14030; -4030 | RPral | stałe (kontaktron 24 V) | RPral-Q01 | C024 | YDYp 3×1,5 | RPral | 10 | B | zmiana | — |
| **LN01** | 1.04 | Światło nocne przy zejściu z łóżka, 2700 K, stały poziom 10–20 %; zasilacz 24 V 20 W w szafce nocnej | cokół | 16355; -6421 | RPral | IO1.DO07 | RPral-Q01 | C387 | YDYp 3×1,5 | RPral | 9 | B | zmiana | — |
| **Ł1** | 1.05 | Oprawy sufitowe łazienki IP44 | sufit | 16500; -9170 | RPral | IO2.DO01 | RPral-Q03 | C031 | YDYp 3×1,5 | RPral | 9 | — | zmiana | — |
| **Ł2** | 1.05 | Lustro LED 230 V (zasilacz w lustrze) + mata W1 na tym samym wyjściu | 200 (puszka za lustrem) | 16221; -7823 | RPral | IO2.DO02 | RPral-Q03 | C343 | YDYp 3×1,5 | RPral | 8 | B | zmiana | — |
| **Ł3** | 1.05 | Taśma LED CCT nocna w zabudowie, ≈2 m, ≤30 W, IP65 | zabudowa | 15710; -10820 | RPral | PWM1.CH1-2 | RPral-Q02 | C033 | YDYp 3×2,5 (24 V DC) | RPral | 10 | A | zmiana | — |
| **Ga1** | 1.06 | LED szaf garderoby; zasilacz 24 V 60 W w górnej blendzie, kontaktrony | mebel | 15910; -11220 | RPral | stałe (kontaktrony 24 V) | RPral-Q03 | C041 | YDYp 3×1,5 | RPral | 11 | B | zmiana | — |
| **Ga2** | 1.06 | LED zabudowy przeciwległej (z zasilacza Ga1) | mebel | 15910; -13250 | RPral | stałe (kontaktrony 24 V) | RPral-Q03 | C042 | YDYp 2×1,5 (24 V lokalnie) | Ga1 | 3 | B | zmiana | — |
| **Ga3** | 1.06 | Oprawa sufitowa garderoby | sufit | 16637; -12327 | RPral | IO2.DO03 | RPral-Q03 | C354 | YDYp 3×1,5 | RPral | 13 | — | zmiana | — |
| **SM1** | 1.07 | Oprawa główna sypialni, ściemniana (TE) | sufit | 15160; -14780 | RPral | DIM1.O1 (SW1 ← IO2.DO09) | RPral-Q03 | C044 | YDYp 3×1,5 | RPral | 14 | — | zmiana | — |
| **SM2** | 1.07 | Kinkiet przy łóżku (strona garderoby) | 75 | 17560; -13975 | RPral | IO2.DO04 | RPral-Q03 | C045 | YDYp 3×1,5 | RPral | 15 | — | zmiana | — |
| **SM3** | 1.07 | Kinkiet przy łóżku (strona okna) | 75 | 17560; -16490 | RPral | IO2.DO05 | RPral-Q03 | C046 | YDYp 3×1,5 | RPral | 18 | — | zmiana | — |
| **SM4** | 1.07 | Taśma LED CCT we wnęce sufitu, ≈4 m, ≤60 W | wnęka sufitu | 13820; -17230 | RPral | PWM2.CH3-4 | RPral-Q02 | C047 | YDYp 3×2,5 (24 V DC) | RPral | 15 | A | zmiana | — |
| **SM5** | 1.07 | Taśma LED nocna w blendzie przypodłogowej, 2700 K, stały poziom; zasilacz 24 V 20 W w zabudowie 1.06 (rewizja) | przy posadzce | 14238; -10127 | RPral | IO2.DO06 | RPral-Q03 | C351 | YDYp 3×1,5 | RPral | 7 | B | zmiana | — |
| **LN02** | 1.07 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W w szafce nocnej | cokół | 15655; -16130 | RPral | IO2.DO07 | RPral-Q03 | C389 | YDYp 3×1,5 | RPral | 15 | B | zmiana | — |
| **WC1** | 1.08 | Oprawa sufitowa WC | sufit | 12460; -10840 | RPral | IO2.DO08 | RPral-Q03 | C060 | YDYp 3×1,5 | RPral | 6 | — | zmiana | — |
| **WC2** | 1.08 | Taśma LED CCT nocna w zabudowie, ≈1,5 m, ≤25 W | zabudowa | 13270; -11460 | RPral | PWM1.CH3-4 | RPral-Q02 | C061 | YDYp 3×2,5 (24 V DC) | RPral | 8 | A | zmiana | — |
| **S1a** | 1.09 | Oprawa strefy wypoczynku, ściemniana, grupa S1 (1/2), home-run | sufit | 10000; -14250 | R-AUT | DIM1.O1 (SW1 ← IO1.DO07) | RA-Q01 | C065 | YDYp 3×1,5 | R-AUT | 21 | — | zmiana | — |
| **S1b** | 1.09 | Oprawa strefy wypoczynku, grupa S1 (2/2) | sufit | 11170; -16230 | R-AUT | DIM1.O1 | RA-Q01 | C066 | YDYp 3×1,5 | S1a | 5 | — | zmiana | Mostek od S1a |
| **S2** | 1.09 | Oprawy strefy RTV, ściemniane | sufit | 12550; -14720 | R-AUT | DIM1.O2 (SW2 ← IO1.DO08) | RA-Q01 | C067 | YDYp 3×1,5 | R-AUT | 25 | — | zmiana | — |
| **S3** | 1.09 | Taśma LED CCT we wnęce sufitu salonu, ≈6 m, ≤90 W; zasilanie z LZ-S | wnęka sufitu | 12430; -16980 | R-AUT | PWM2.CH1-2 → LZ-S | RA-Q01 | C068 | YDYp 3×2,5 (24 V DC z LZ-S) | LZ-S | 6 | C | zmiana | — |
| **S4** | 1.09 | Pionowy odcinek LED w zabudowie salonu, ≈2,5 m, ≤25 W; zasilanie z LZ-S | zabudowa | 13321; -13205 | R-AUT | PWM2.CH3 → LZ-S | RA-Q01 | C347 | YDYp 2×1,5 (24 V DC z LZ-S) | LZ-S | 6 | C | zmiana | — |
| **J1** | 1.10 | Lampa wisząca nad stołem, ściemniana (TE), zaczep sufitowy ≥10 kg | sufit | 7928; -11490 | R-AUT | DIM2.O1 (SW1 ← IO1.DO09) | RA-Q01 | C078 | YDYp 3×1,5 | R-AUT | 16 | — | zmiana | — |
| **J2** | 1.10 | LED stopni CCT, 15 stopni × 0,8 m, ≤120 W; zasilanie z LZ-J | stopnie | 6300; -9210 | R-AUT | PWM1.CH1-2 → LZ-J | RA-Q01 | C079 | YDYp 3×2,5 (24 V DC z LZ-J) | LZ-J | 3 | C | zmiana | — |
| **J3** | 1.10 | Taśma LED od strony tarasu, mono 3000 K, ≈4 m, ≤40 W | zabudowa | 8665; -13125 | R-AUT | PWM1.CH3 | RA-Q03 | C350 | YDYp 3×2,5 (24 V DC) | R-AUT | 19 | A | zmiana | — |
| **Ku1c** | 1.11 | Oprawa główna kuchni (1/3), home-run | sufit | 2965; -10291 | R-AUT | IO1.DO01 | RA-Q02 | C087 | YDYp 3×1,5 | R-AUT | 9 | — | zmiana | — |
| **Ku1b** | 1.11 | Oprawa kuchni przy blacie zachodnim (2/3) | sufit | 2940; -11236 | R-AUT | IO1.DO01 | RA-Q02 | C345 | YDYp 3×1,5 | Ku1c | 2 | — | zmiana | Mostek od Ku1c |
| **Ku1a** | 1.11 | Oprawa kuchni przy blacie zachodnim (3/3) | sufit | 2947; -12535 | R-AUT | IO1.DO01 | RA-Q02 | C344 | YDYp 3×1,5 | Ku1b | 3 | — | zmiana | Mostek od Ku1b |
| **Ku2** | 1.11 | Oprawy nad półwyspem | sufit | 5070; -11980 | R-AUT | IO1.DO02 | RA-Q02 | C088 | YDYp 3×1,5 | R-AUT | 13 | — | zmiana | — |
| **Ku3** | 1.11 | Taśma LED CCT podszafkowa w profilu, ≈3,5 m, ≤50 W | pod szafkami | 5471; -12993 | R-AUT | PWM1.CH4-5 | RA-Q03 | C089 | YDYp 3×2,5 (24 V DC) | R-AUT | 15 | A | zmiana | — |
| **Śl1** | 1.12 | Oprawa sufitowa śluzy | sufit | 8010; -7060 | R-AUT | IO1.DO03 | RA-Q02 | C102 | YDYp 3×1,5 | R-AUT | 13 | — | zmiana | — |
| **Śl2** | 1.12 | LED zabudowy śluzy; zasilacz 24 V 30 W w szafie, kontaktron | mebel | 6900; -8080 | R-AUT | stałe (kontaktron 24 V) | RA-Q02 | C103 | YDYp 3×1,5 | R-AUT | 11 | B | zmiana | — |
| **Sp1** | 1.13 | Oprawa sufitowa spiżarni | sufit | 5090; -7820 | R-AUT | IO1.DO04 | RA-Q02 | C107 | YDYp 3×1,5 | R-AUT | 8 | — | zmiana | — |
| **Sp2a** | 1.13 | LED blatu pomocniczego; zasilacz 24 V 40 W w szafce spiżarni | pod szafkami | 5840; -7250 | R-AUT | IO1.DO06 | RA-Q02 | C108 | YDYp 3×1,5 | R-AUT | 10 | B | zmiana | — |
| **Sp2b** | 1.13 | Drugi odcinek LED spiżarni (z zasilacza Sp2a) | zabudowa | 4130; -7312 | R-AUT | IO1.DO06 | RA-Q02 | C348 | YDYp 2×1,5 (24 V lokalnie) | Sp2a | 3 | B | zmiana | — |
| **PG1** | 1.14 | Oprawa hermetyczna IP65 pomieszczenia technicznego | sufit | 1620; -8050 | R-AUT | IO1.DO05 | RA-Q02 | C113 | YDYp 3×1,5 | R-AUT | 5 | — | zmiana | — |
| **Gr1a** | 1.15 | Oprawa liniowa IP65 garażu, stanowiska (1/2), home-run | sufit | 1760; -2060 | RG | IO1.DO01 | RG-Q38 | C122 | YDYp 3×1,5 | RG | 9 | — | zmiana | — |
| **Gr1b** | 1.15 | Oprawa liniowa IP65 garażu, stanowiska (2/2) | sufit | 5350; -2060 | RG | IO1.DO01 | RG-Q38 | C123 | YDYp 3×1,5 | Gr1a | 5 | — | zmiana | Mostek od Gr1a |
| **Gr2a** | 1.15 | Oprawa liniowa IP65 garażu, robocza (1/2), home-run | sufit | 1750; -4860 | RG | IO1.DO02 | RG-Q38 | C124 | YDYp 3×1,5 | RG | 6 | — | zmiana | — |
| **Gr2b** | 1.15 | Oprawa liniowa IP65 garażu, robocza (2/2) | sufit | 5350; -4860 | RG | IO1.DO02 | RG-Q38 | C125 | YDYp 3×1,5 | Gr2a | 5 | — | zmiana | Mostek od Gr2a |
| **K6a** | 2.01 | Oprawa holu piętra (1/3), home-run | sufit | 4578; -9440 | RP1 | IO1.DO01 | RP1-Q01 | C137 | YDYp 3×1,5 | RP1 | 9 | — | zmiana | — |
| **K6b** | 2.01 | Oprawa holu piętra (2/3) | sufit | 10521; -9463 | RP1 | IO1.DO01 | RP1-Q01 | C365 | YDYp 3×1,5 | K6a | 8 | — | zmiana | Mostek od K6a |
| **K6c** | 2.01 | Oprawa holu piętra (3/3) | sufit | 12373; -9447 | RP1 | IO1.DO01 | RP1-Q01 | C138 | YDYp 3×1,5 | K6b | 3 | — | zmiana | Mostek od K6b |
| **KN1a** | 2.01 | Oprawa przypodłogowa 230 V, grupa KN1 (zachód) | 30 | 5193; -8593 | RP1 | IO1.DO02 | RP1-Q01 | C366 | YDYp 3×1,5 | RP1 | 9 | — | zmiana | — |
| **KN1b** | 2.01 | Oprawa przypodłogowa 230 V, grupa KN1 | 30 | 6704; -10812 | RP1 | IO1.DO02 | RP1-Q01 | C368 | YDYp 3×1,5 | KN1a | 5 | — | zmiana | Mostek od KN1a |
| **KN2a** | 2.01 | Oprawa przypodłogowa 230 V, grupa KN2 (wschód) | 30 | 11689; -8579 | RP1 | IO1.DO03 | RP1-Q01 | C367 | YDYp 3×1,5 | RP1 | 10 | — | zmiana | — |
| **KN2b** | 2.01 | Oprawa przypodłogowa 230 V, grupa KN2 | 30 | 10107; -10812 | RP1 | IO1.DO03 | RP1-Q01 | C369 | YDYp 3×1,5 | KN2a | 6 | — | zmiana | Mostek od KN2a |
| **P02.1** | 2.02 | Oprawa główna pokoju 2.02 | sufit | 4980; -7194 | RP1 | IO1.DO04 | RP1-Q01 | C144 | YDYp 3×1,5 | RP1 | 11 | — | zmiana | — |
| **P2** | 2.02 | LED w szafie; zasilacz 24 V 30 W w szafie, czujnik otwarcia meblowy | mebel | 5450; -8070 | RP1 | stałe (czujnik meblowy) | RP1-Q01 | C145 | YDYp 3×1,5 | RP1 | 10 | B | zmiana | — |
| **P2.02.2** | 2.02 | Taśma LED wzdłuż ściany, mono 3000 K, ≈3,5 m, ≤35 W | zabudowa | 3032; -4724 | RP1 | PWM1.CH3 | RP1-Q02 | C355 | YDYp 3×2,5 (24 V DC) | RP1 | 16 | A | zmiana | — |
| **LN03** | 2.02 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W w szafce nocnej | cokół | 5735; -6015 | RP1 | IO1.DO05 | RP1-Q01 | C391 | YDYp 3×1,5 | RP1 | 11 | B | zmiana | — |
| **ŁP2.03.02** | 2.03 | Oprawa główna łazienki IP44 (1/3), home-run | sufit | 10498; -5950 | RP1 | IO1.DO06 | RP1-Q01 | C150 | YDYp 3×1,5 | RP1 | 12 | — | zmiana | — |
| **ŁP2.03.03** | 2.03 | Oprawa ogólna łazienki IP44 (2/3) | sufit | 8799; -5970 | RP1 | IO1.DO06 | RP1-Q01 | C362 | YDYp 3×1,5 | ŁP2.03.02 | 3 | — | zmiana | Mostek |
| **ŁP2.03.01** | 2.03 | Oprawa ogólna łazienki IP44 (3/3) | sufit | 10531; -7298 | RP1 | IO1.DO06 | RP1-Q01 | C363 | YDYp 3×1,5 | ŁP2.03.03 | 5 | — | zmiana | Mostek |
| **ŁP2.03.04** | 2.03 | Lustro LED 230 V + mata W13 na tym samym wyjściu | 200 (puszka za lustrem) | 7885; -5068 | RP1 | IO1.DO07 | RP1-Q01 | C361 | YDYp 3×1,5 | RP1 | 10 | B | zmiana | — |
| **ŁP2.03.05** | 2.03 | Taśma LED CCT nocna w zabudowie, ≈2 m, ≤30 W, IP65 | zabudowa | 7904; -4728 | RP1 | PWM1.CH1-2 | RP1-Q02 | C152 | YDYp 3×2,5 (24 V DC) | RP1 | 11 | A | zmiana | — |
| **ŁP2.03.06** | 2.03 | Odcinek LED przy zabudowie, stały poziom; zasilacz 24 V 30 W w szafce łazienki (rewizja) | zabudowa | 11431; -8101 | RP1 | IO1.DO08 | RP1-Q01 | C364 | YDYp 3×1,5 | RP1 | 11 | B | zmiana | — |
| **Sa1** | 2.03 | LED pod ławką sauny IP67, ≤90 °C; zasilacz 24 V poza kabiną; w kabinie przewód silikonowy | pod ławką | 8150; -7910 | RP1 | IO1.DO09 | RP1-Q01 | C153 | YDYp 3×1,5 | RP1 | 7 | B | zmiana | Załączanie razem z pracą sterownika sauny (SA-FB) |
| **P3** | 2.04 | Oprawa główna pokoju 2.04 | sufit | 14557; -7295 | RP1 | IO2.DO01 | RP1-Q03 | C164 | YDYp 3×1,5 | RP1 | 15 | — | zmiana | — |
| **P4** | 2.04 | LED w szafie; zasilacz 24 V 30 W, czujnik meblowy | mebel | 13700; -8520 | RP1 | stałe (czujnik meblowy) | RP1-Q03 | C165 | YDYp 3×1,5 | RP1 | 13 | B | zmiana | — |
| **P2.04.2** | 2.04 | Taśma LED wzdłuż ściany, mono 3000 K, ≈3,5 m, ≤35 W | zabudowa | 12522; -4701 | RP1 | PWM2.CH1 | RP1-Q02 | C356 | YDYp 3×2,5 (24 V DC) | RP1 | 16 | A | zmiana | — |
| **LN04** | 2.04 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W | cokół | 12755; -6025 | RP1 | IO2.DO02 | RP1-Q03 | C393 | YDYp 3×1,5 | RP1 | 14 | B | zmiana | — |
| **P5** | 2.05 | Oprawa główna pokoju 2.05 | sufit | 15701; -9569 | RP1 | IO2.DO03 | RP1-Q03 | C170 | YDYp 3×1,5 | RP1 | 14 | — | zmiana | — |
| **P6** | 2.05 | LED w szafie; zasilacz 24 V 30 W, czujnik meblowy | mebel | 15740; -8420 | RP1 | stałe (czujnik meblowy) | RP1-Q03 | C171 | YDYp 3×1,5 | RP1 | 15 | B | zmiana | — |
| **LN05** | 2.05 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W | cokół | 14055; -12616 | RP1 | IO2.DO04 | RP1-Q03 | C395 | YDYp 3×1,5 | RP1 | 11 | B | zmiana | — |
| **Si1a** | 2.06 | Oprawa główna siłowni (1/2), home-run | sufit | 12477; -14556 | RP1 | IO2.DO05 | RP1-Q03 | C176 | YDYp 3×1,5 | RP1 | 12 | — | zmiana | — |
| **Si1b** | 2.06 | Oprawa główna siłowni (2/2) | sufit | 15500; -14600 | RP1 | IO2.DO05 | RP1-Q03 | C177 | YDYp 3×1,5 | Si1a | 5 | — | zmiana | Mostek od Si1a |
| **Si2a** | 2.06 | LED strefy ćwiczeń, mono, 3 odcinki ≈8 m, ≤80 W; zasilanie w punkcie środkowym | zabudowa | 10600; -16990 | RP1 | PWM2.CH2 | RP1-Q02 | C178 | YDYp 3×2,5 (24 V DC) | RP1 | 13 | A | zmiana | — |
| **Si2b** | 2.06 | Boczny odcinek LED siłowni (mostek 24 V od Si2a) | zabudowa | 10248; -15943 | RP1 | PWM2.CH2 | RP1-Q02 | C357 | YDYp 2×2,5 (24 V, mostek) | Si2a | 3 | A | zmiana | — |
| **Si2c** | 2.06 | Boczny odcinek LED siłowni (mostek 24 V od Si2a) | zabudowa | 16617; -15875 | RP1 | PWM2.CH2 | RP1-Q02 | C358 | YDYp 2×2,5 (24 V, mostek) | Si2a | 10 | A | zmiana | — |
| **PG2b** | 2.07 | Oprawa magazynku pod skosem (1/3), home-run | sufit | 6179; -11807 | RP1 | IO2.DO06 | RP1-Q03 | C185 | YDYp 3×1,5 | RP1 | 6 | — | zmiana | — |
| **PG2a** | 2.07 | Oprawa magazynku (2/3) | sufit | 4171; -11807 | RP1 | IO2.DO06 | RP1-Q03 | C359 | YDYp 3×1,5 | PG2b | 3 | — | zmiana | Mostek |
| **PG2c** | 2.07 | Oprawa magazynku (3/3) | sufit | 8034; -11832 | RP1 | IO2.DO06 | RP1-Q03 | C360 | YDYp 3×1,5 | PG2b | 3 | — | zmiana | Mostek |

### 3.2 E-OSW-STEROWANIE

Stacje przycisków KL (24 V DC SELV, Cat.6: para 1 = +24 V/GND, pary 2–4 = klawisze) i czujniki obecności. Każdy klawisz ma własne wejście w module tej samej rozdzielnicy co sterowane wyjście.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **KL1** | 1.01 | Stacja 2-klaw.: k1 K1 (długie: scena Wyjście), k2 K2 | 105 | 11245; -4930 | RPral | k1→IO1.DI01; k2→PWM2.IN1 | — (SELV 24 V z PS24) | C005 | U/UTP Cat.6 | RPral | 7 | — | zmiana | — |
| **KL2** | 1.02 | Stacja 2-klaw.: k1 K4, k2 KN-P2 ręcznie | 105 | 15080; -9870 | RPral | k1→IO1.DI02; k2→IO1.DI03 | — (SELV 24 V z PS24) | C011 | U/UTP Cat.6 | RPral | 8 | — | zmiana | — |
| **KL3** | 1.04 | Stacja 4-klaw. przy wejściu: k1 G1, k2 N1+N2 ↑, k3 N1+N2 ↓, k4 karnisz N10 | 105 | 15100; -7340 | RPral | k1→IO1.DI04; k2→IO3.DI01; k3→IO3.DI02; k4→IO3.DI03 | — (SELV 24 V z PS24) | C025 | U/UTP Cat.6 | RPral | 7 | — | zmiana | — |
| **KL4** | 1.04 | Stacja 2-klaw. przy sofie: k1 G1, k2 karnisz N10 | 70 | 17431; -5809 | RPral | k1→IO1.DI05; k2→IO3.DI04 | — (SELV 24 V z PS24) | C028 | U/UTP Cat.6 | RPral | 11 | — | zmiana | — |
| **KL5** | 1.05 | Stacja 3-klaw.: k1 Ł1, k2 lustro Ł2+W1, k3 Ł3 / tryb dzień-noc-ręczny | 105 | 15630; -9430 | RPral | k1→IO2.DI01; k2→IO2.DI02; k3→PWM1.IN1 | — (SELV 24 V z PS24) | C040 | U/UTP Cat.6 | RPral | 8 | — | zmiana | — |
| **KL6** | 1.07 | Stacja 2-klaw. przy łóżku (garderoba): k1 SM2, k2 scena Dobranoc | 70 | 17620; -13730 | RPral | k1→IO2.DI03; k2→IO2.DI04 + IO3.DI05 + PWM2.IN3 | — (SELV 24 V z PS24) | C049 | U/UTP Cat.6 | RPral | 15 | — | zmiana | — |
| **KL7** | 1.07 | Stacja 2-klaw. przy łóżku (okno): k1 SM3, k2 scena Dobranoc | 70 | 17620; -16870 | RPral | k1→IO2.DI05; k2→IO2.DI06 + IO3.DI06 + PWM2.IN4 | — (SELV 24 V z PS24) | C051 | U/UTP Cat.6 | RPral | 19 | — | zmiana | — |
| **KL8** | 1.07 | Stacja 4-klaw. przy wejściu: k1 SM1, k2 SM4, k3 N3+N4 otwórz, k4 N3+N4 zamknij | 105 | 15150; -10040 | RPral | k1→IO2.DI07; k2→PWM2.IN2; k3→IO3.DI07; k4→IO3.DI08 | — (SELV 24 V z PS24) | C056 | U/UTP Cat.6 | RPral | 8 | — | zmiana | — |
| **KL9** | 1.08 | Stacja 2-klaw.: k1 WC1, k2 WC2 | 105 | 12360; -10040 | RPral | k1→IO2.DI08; k2→PWM1.IN2 | — (SELV 24 V z PS24) | C063 | U/UTP Cat.6 | RPral | 5 | — | zmiana | — |
| **KL10** | 1.10 | Stacja 2-klaw. przy schodach: k1 J1, k2 J2 schody | 105 | 11505; -10100 | R-AUT | k1→IO1.DI01; k2→PWM1.IN1 | — (SELV 24 V z PS24) | C082 | U/UTP Cat.6 | R-AUT | 18 | — | zmiana | — |
| **KL11** | 1.10 | Stacja 4-klaw. przy tarasie: k1 J1, k2 J3, k3 N7+N8 otwórz, k4 N7+N8 zamknij | 105 | 8790; -13150 | R-AUT | k1→IO1.DI02; k2→PWM1.IN2; k3→IO2.DI01; k4→IO2.DI02 | — (SELV 24 V z PS24) | C083 | U/UTP Cat.6 | R-AUT | 18 | — | zmiana | — |
| **KL24** | 1.09 | Stacja 6-klaw. salonu (3×2) obok PN3: k1 S1, k2 S2, k3 S3, k4 S4, k5 N5+N6 otwórz, k6 N5+N6 zamknij | 105 | 13410; -13100 | R-AUT | k1→IO1.DI03; k2→IO1.DI04; k3→PWM2.IN1; k4→PWM2.IN2; k5→IO2.DI03; k6→IO2.DI04 | — (SELV 24 V z PS24) | C416 | U/UTP Cat.6 | R-AUT | 24 | — | nowy | — |
| **KL25** | 1.11 | Stacja 3-klaw. kuchni przy wejściu (obok PN4): k1 Ku1, k2 Ku2, k3 Ku3 | 105 | 5710; -8700 | R-AUT | k1→IO1.DI05; k2→IO1.DI06; k3→PWM1.IN3 | — (SELV 24 V z PS24) | C417 | U/UTP Cat.6 | R-AUT | 10 | — | nowy | — |
| **KL12** | 1.12 | Przycisk 1-klaw.: impuls bramy garażowej W11 | 105 | 8050; -6460 | RG | k1→IO1.DI01 | — (SELV 24 V z PS24) | C105 | U/UTP Cat.6 | RG | 11 | — | zmiana | — |
| **KL13** | 1.15 | Stacja 2-klaw.: k1 Gr1, k2 Gr2 | 105 | 7480; -5860 | RG | k1→IO1.DI02; k2→IO1.DI03 | — (SELV 24 V z PS24) | C126 | U/UTP Cat.6 | RG | 11 | — | zmiana | — |
| **KL14** | 2.07 | Przycisk 1-klaw.: PG2 | 105 | 5155; -11048 | RP1 | k1→IO2.DI01 | — (SELV 24 V z PS24) | C141 | U/UTP Cat.6 | RP1 | 6 | — | zmiana | — |
| **KL15** | 2.01 | Stacja 2-klaw.: k1 K6, k2 KN1+KN2 ręcznie | 105 | 3958; -8695 | RP1 | k1→IO1.DI01; k2→IO1.DI02 | — (SELV 24 V z PS24) | C142 | U/UTP Cat.6 | RP1 | 10 | — | zmiana | — |
| **KL16** | 2.02 | Stacja 2-klaw. przy łóżku: k1 P02.1, k2 P2.02.2 | 70 | 7569; -6394 | RP1 | k1→IO1.DI03; k2→PWM1.IN1 | — (SELV 24 V z PS24) | C148 | U/UTP Cat.6 | RP1 | 9 | — | zmiana | — |
| **KL17** | 2.02 | Stacja 2-klaw. przy wejściu: k1 P02.1, k2 P2.02.2 | 105 | 5115; -8189 | RP1 | k1→IO1.DI04; k2→PWM1.IN2 | — (SELV 24 V z PS24) | C149 | U/UTP Cat.6 | RP1 | 9 | — | zmiana | — |
| **KL18** | 2.03 | Stacja 4-klaw.: k1 ŁP-main, k2 lustro+W13, k3 ŁP2.03.05 / tryb, k4 ŁP2.03.06 | 105 | 11071; -8170 | RP1 | k1→IO1.DI05; k2→IO1.DI06; k3→PWM1.IN3; k4→IO1.DI07 | — (SELV 24 V z PS24) | C160 | U/UTP Cat.6 | RP1 | 10 | — | zmiana | — |
| **KL19** | 2.04 | Stacja 2-klaw. przy łóżku: k1 P3, k2 P2.04.2 | 70 | 12388; -6452 | RP1 | k1→IO2.DI02; k2→PWM2.IN1 | — (SELV 24 V z PS24) | C168 | U/UTP Cat.6 | RP1 | 13 | — | zmiana | — |
| **KL20** | 2.04 | Stacja 2-klaw. przy wejściu: k1 P3, k2 P2.04.2 | 105 | 13366; -8143 | RP1 | k1→IO2.DI03; k2→PWM2.IN2 | — (SELV 24 V z PS24) | C169 | U/UTP Cat.6 | RP1 | 12 | — | zmiana | — |
| **KL21** | 2.05 | Przycisk 1-klaw. przy łóżku: P5 | 70 | 13600; -11220 | RP1 | k1→IO2.DI04 | — (SELV 24 V z PS24) | C174 | U/UTP Cat.6 | RP1 | 9 | — | zmiana | — |
| **KL22** | 2.05 | Przycisk 1-klaw. przy wejściu: P5 | 105 | 13600; -10060 | RP1 | k1→IO2.DI05 | — (SELV 24 V z PS24) | C175 | U/UTP Cat.6 | RP1 | 10 | — | zmiana | — |
| **KL23** | 2.06 | Stacja 3-klaw.: k1 Si1, k2 Si2, k3 PDLC W18 | 105 | 11770; -10970 | RP1 | k1→IO2.DI06; k2→PWM2.IN3; k3→IO2.DI07 | — (SELV 24 V z PS24) | C182 | U/UTP Cat.6 | RP1 | 7 | — | zmiana | — |
| **MW1** | 1.01 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → K1/K2 dzień-noc | sufit | 10350; -6940 | RPral | IO1.DI06 + PWM2.IN5 | — (SELV 24 V z PS24) | C004 | U/UTP Cat.6 | RPral | 6 | — | zmiana | — |
| **CZ1** | 1.03 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Pr1 | sufit | 12944; -6579 | RPral | IO1.DI07 | — (SELV 24 V z PS24) | C014 | U/UTP Cat.6 | RPral | 6 | — | zmiana | — |
| **PNO01** | 1.04 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN01 | 20 | 16300; -6466 | RPral | IO1.DI08 | — (SELV 24 V z PS24) | C386 | U/UTP Cat.6 | RPral | 9 | — | zmiana | — |
| **CZ2** | 1.06 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Ga3 | sufit | 15870; -12240 | RPral | IO2.DI09 | — (SELV 24 V z PS24) | C043 | U/UTP Cat.6 | RPral | 12 | — | zmiana | — |
| **MW3** | 1.05 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → Ł1/Ł3 dzień-noc | sufit | 16200; -8760 | RPral | IO2.DI10 + PWM1.IN3 | — (SELV 24 V z PS24) | C034 | U/UTP Cat.6 | RPral | 8 | — | zmiana | — |
| **MW4** | 1.08 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → WC1/WC2 dzień-noc | sufit | 12200; -10420 | RPral | IO2.DI11 + PWM1.IN4 | — (SELV 24 V z PS24) | C062 | U/UTP Cat.6 | RPral | 6 | — | zmiana | — |
| **PIR08** | 1.07 | PIR kierunkowy (nie-alarmowy) przejścia sypialni 24 V, NO → SM5 | sufit | 14797; -12891 | RPral | IO2.DI12 | — (SELV 24 V z PS24) | C385 | U/UTP Cat.6 | RPral | 11 | — | zmiana | — |
| **PNO02** | 1.07 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN02 | 20 | 15600; -16175 | RPral | IO2.DI13 | — (SELV 24 V z PS24) | C388 | U/UTP Cat.6 | RPral | 15 | — | zmiana | — |
| **MW5** | 1.10 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → J2 schody dzień-noc | sufit | 10870; -9490 | R-AUT | IO1.DI07 + PWM1.IN4 | — (SELV 24 V z PS24) | C080 | U/UTP Cat.6 | R-AUT | 17 | — | zmiana | — |
| **CZ3** | 1.12 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Śl1 | sufit | 8090; -6620 | R-AUT | IO1.DI08 | — (SELV 24 V z PS24) | C104 | U/UTP Cat.6 | R-AUT | 13 | — | zmiana | — |
| **CZ4** | 1.13 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → Sp1, Sp2 | sufit | 5200; -8390 | R-AUT | IO1.DI09 | — (SELV 24 V z PS24) | C109 | U/UTP Cat.6 | R-AUT | 9 | — | zmiana | — |
| **CZ5** | 1.14 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → PG1 | sufit | 2010; -7530 | R-AUT | IO1.DI10 | — (SELV 24 V z PS24) | C114 | U/UTP Cat.6 | R-AUT | 5 | — | zmiana | — |
| **MW7** | 2.03 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → ŁP-main/ŁP2.03.05 dzień-noc | sufit | 9440; -6490 | RP1 | IO1.DI08 + PWM1.IN4 | — (SELV 24 V z PS24) | C154 | U/UTP Cat.6 | RP1 | 10 | — | zmiana | — |
| **PNO03** | 2.02 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN03 | 20 | 5680; -6060 | RP1 | IO1.DI09 | — (SELV 24 V z PS24) | C390 | U/UTP Cat.6 | RP1 | 11 | — | zmiana | — |
| **CZ6** | 2.07 | Czujnik obecności PIR/HF 24 V DC, wyjście NO → PG2 | sufit | 4650; -11580 | RP1 | IO2.DI08 | — (SELV 24 V z PS24) | C186 | U/UTP Cat.6 | RP1 | 7 | — | zmiana | — |
| **PNO04** | 2.04 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN04 | 20 | 12700; -6070 | RP1 | IO2.DI09 | — (SELV 24 V z PS24) | C392 | U/UTP Cat.6 | RP1 | 13 | — | zmiana | — |
| **PNO05** | 2.05 | Czujnik ruchu przypodłogowy 12–24 V, wąskie pole, wyjście NO → LN05 | 20 | 14000; -12661 | RP1 | IO2.DI10 | — (SELV 24 V z PS24) | C394 | U/UTP Cat.6 | RP1 | 11 | — | zmiana | — |

### 3.3 E-GNIAZDA

Gniazda 230 V. Wysokość [cm] do osi od gotowej posadzki. Gniazda w łazienkach poza strefami 0–2 (PN-HD 60364-7-701).

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **GN1** | 1.01 | Gniazdo 2P+Z 16 A, gospodarcze | 30 | 11490; -6600 | RPral | — | RPral-Q04 | C006 | YDYp 3×2,5 | RPral | 5 | — | bez zmian | — |
| **GN2** | 1.02 | Gniazdo 2P+Z, korytarz (odkurzacz) | 30 | 11880; -8590 | RPral | — | RPral-Q04 | C012 | YDYp 3×2,5 | RPral | 3 | — | bez zmian | — |
| **GN60** | 1.02 | Gniazdo 2P+Z przy wyjściu z 1.04 | 30 | 14019; -8135 | RPral | — | RPral-Q04 | C380 | YDYp 3×2,5 | RPral | 5 | — | zmiana | — |
| **PN1** | 1.05 | Tablet PoE 8–10″ w puszce głębokiej 2×Ø60 (rezerwa 230 V w drugiej komorze, zaślepiona) | 145 | 15630; -9690 | RPral | — | RPral-Q03 | C037 | YDYp 3×1,5 | RPral | 8 | — | zmiana | Zasilanie podstawowe PoE (SW-A); 230 V tylko rezerwa, separacja przegrodą puszki |
| ↳ | | | | | | | | C038 | U/UTP Cat.6 | RACK | 21 | | | |
| **PN2** | 1.07 | Tablet PoE 8–10″ w puszce głębokiej (rezerwa 230 V) | 145 | 15450; -11090 | RPral | — | RPral-Q03 | C053 | YDYp 3×1,5 | RPral | 10 | — | zmiana | — |
| ↳ | | | | | | | | C054 | U/UTP Cat.6 | RACK | 22 | | | |
| **GN3** | 1.03 | Pralka, gniazdo 2P+Z 16 A, obwód wydzielony | 90 | 11685; -5260 | RPral | — | RPral-Q05 | C016 | YDYp 3×2,5 | RPral | 6 | — | bez zmian | Szyna B2: zrzut przy wyspie |
| **GN4** | 1.03 | Suszarka, gniazdo 2P+Z 16 A, obwód wydzielony | 90 | 11685; -5850 | RPral | — | RPral-Q06 | C017 | YDYp 3×2,5 | RPral | 6 | — | bez zmian | Szyna B2: zrzut przy wyspie |
| **GN5** | 1.03 | Ładowarka odkurzacza pionowego w szafie | 120 | 11685; -7100 | RPral | — | RPral-Q07 | C018 | YDYp 3×2,5 | RPral | 4 | — | bez zmian | — |
| **GN6** | 1.03 | Gniazdo podwójne nad blatem pralni | 110 | 13580; -5345 | RPral | — | RPral-Q07 | C019 | YDYp 3×2,5 | RPral | 7 | — | zmiana | — |
| **GN54** | 1.03 | Gniazdo 2P+Z przy zabudowie pralni | 30 | 13553; -7507 | RPral | — | RPral-Q07 | C374 | YDYp 3×2,5 | RPral | 5 | — | zmiana | — |
| **GN7** | 1.04 | Biurko: 4 × 2P+Z (ramka 4×) | 30 | 16550; -3790 | RPral | — | RPral-Q08 | C026 | YDYp 3×2,5 | RPral | 13 | — | bez zmian | — |
| **GN8** | 1.04 | Sofa / łóżko: 2P+Z + USB-C PD 45 W | 75 | 17413; -5680 | RPral | — | RPral-Q08 | C027 | YDYp 3×2,5 | RPral | 11 | — | zmiana | — |
| **GN51** | 1.04 | Podwójne gniazdo przy RTV 1.04 | 30 | 14035; -6312 | RPral | — | RPral-Q08 | C371 | YDYp 3×2,5 | GN53 | 4 | — | zmiana | Pętla od GN53 |
| **GN52** | 1.04 | Podwójne gniazdo, ściana zachodnia 1.04 | 30 | 14035; -3978 | RPral | — | RPral-Q08 | C372 | YDYp 3×2,5 | GN51 | 4 | — | zmiana | Pętla od GN51 |
| **GN53** | 1.04 | Podwójne gniazdo przy wejściu 1.04 | 30 | 15227; -7225 | RPral | — | RPral-Q08 | C373 | YDYp 3×2,5 | RPral | 7 | — | zmiana | — |
| **GN9** | 1.05 | Dwa gniazda 2P+Z w szafce umywalkowej (strefa 3, IP44) | 50 | 15897; -7777 | RPral | — | RPral-Q10 | C035 | YDYp 3×2,5 | RPral | 7 | — | zmiana | — |
| **GN50** | 1.05 | Podwójne gniazdo IP44 przy zabudowie umywalkowej | 110 | 17447; -7738 | RPral | — | RPral-Q10 | C370 | YDYp 3×2,5 | RPral | 9 | — | zmiana | ≥ 60 cm od krawędzi wanny/prysznica (poza strefą 2) |
| **GN10** | 1.07 | Nocne: 2 × 2P+Z + USB-C PD (strona garderoby) | 75 | 17620; -14020 | RPral | — | RPral-Q11 | C048 | YDYp 3×2,5 | RPral | 16 | — | bez zmian | — |
| **GN11** | 1.07 | Nocne: 2 × 2P+Z + USB-C PD (strona okna) | 75 | 17620; -16510 | RPral | — | RPral-Q11 | C050 | YDYp 3×2,5 | RPral | 18 | — | bez zmian | — |
| **GN57** | 1.07 | Podwójne gniazdo, ściana zachodnia sypialni | 30 | 13752; -13895 | RPral | — | RPral-Q11 | C377 | YDYp 3×2,5 | RPral | 11 | — | zmiana | — |
| **GN58** | 1.07 | Podwójne gniazdo, ściana zachodnia sypialni (południe) | 30 | 13740; -16841 | RPral | — | RPral-Q11 | C378 | YDYp 3×2,5 | GN57 | 5 | — | zmiana | Pętla od GN57 |
| **GN12** | 1.07 | RTV: 3 × 2P+Z (ramka 3×) za ekranem | 120 | 13680; -15250 | RPral | — | RPral-Q12 | C052 | YDYp 3×2,5 | RPral | 12 | — | zmiana | Za ekranem; RJ45 LAN02 i przepust HD01 w tej samej osi |
| **GN55** | 1.06 | Gniazdo 2P+Z w garderobie | 30 | 16539; -11299 | RPral | — | RPral-Q13 | C375 | YDYp 3×2,5 | RPral | 11 | — | zmiana | — |
| **GN56** | 1.06 | Drugie gniazdo w garderobie (żelazko parowe) | 110 | 16560; -13251 | RPral | — | RPral-Q13 | C376 | YDYp 3×2,5 | GN55 | 3 | — | zmiana | Pętla od GN55 |
| **GN13** | 1.08 | Gniazdo IP44 przy szafce WC (szczoteczka, golarka) | 110 | 13250; -11600 | RPral | — | RPral-Q13 | C064 | YDYp 3×2,5 | RPral | 8 | — | zmiana | — |
| **GN14** | 1.09 | RTV: 4 × 2P+Z (ramka 4×) w szafce RTV | 30 | 13410; -14670 | R-AUT | — | RA-Q04 | C069 | YDYp 3×2,5 | R-AUT | 25 | — | zmiana | — |
| **GN15** | 1.09 | RTV: 2 × 2P+Z za ekranem | 120 | 13410; -15350 | R-AUT | — | RA-Q04 | C070 | YDYp 3×2,5 | GN14 | 2 | — | zmiana | Pętla od GN14 |
| **PN3** | 1.09 | Tablet PoE 10″ (rezerwa 230 V), obok KL24 | 145 | 13410; -13380 | R-AUT | — | RA-Q01 | C072 | YDYp 3×1,5 | R-AUT | 24 | — | zmiana | — |
| ↳ | | | | | | | | C073 | U/UTP Cat.6 | RACK | 23 | | | |
| **GN16** | 1.09 | Gniazda przy sofie: 2 × 2P+Z | 30 | 9395; -13467 | R-AUT | — | RA-Q05 | C071 | YDYp 3×2,5 | R-AUT | 19 | — | zmiana | — |
| **GN59** | 1.09 | Gniazda przy sofie (południe): 2 × 2P+Z | 30 | 9395; -16700 | R-AUT | — | RA-Q05 | C379 | YDYp 3×2,5 | GN16 | 5 | — | zmiana | Pętla od GN16 |
| **GN17** | 1.10 | Baza robota sprzątającego pod schodami | 15 | 6760; -8580 | R-AUT | — | RA-Q05 | C081 | YDYp 3×2,5 | R-AUT | 11 | — | zmiana | — |
| **HA1** | 1.10 | Tablet główny HA PoE 10–13″ (rezerwa 230 V z RA-Q01) | 145 | 11505; -10500 | R-AUT | — | RA-Q01 | C084 | U/UTP Cat.6 | RACK | 17 | — | zmiana | — |
| ↳ | | | | | | | | C448 | YDYp 3×1,5 | R-AUT | 18 | | | |
| **PN4** | 1.11 | Tablet PoE 8–10″ (rezerwa 230 V), obok KL25 | 145 | 5710; -8990 | R-AUT | — | RA-Q02 | C099 | YDYp 3×1,5 | R-AUT | 10 | — | zmiana | — |
| ↳ | | | | | | | | C100 | U/UTP Cat.6 | RACK | 9 | | | |
| **GN18** | 1.11 | Lodówka, gniazdo 2P+Z za zabudową, obwód krytyczny B1 | 50 | 4570; -9000 | R-AUT | — | RA-Q07 | C090 | YDYp 3×2,5 | R-AUT | 9 | — | zmiana | — |
| **GN19** | 1.11 | Zmywarka, gniazdo w szafce sąsiedniej | 50 | 2650; -10650 | R-AUT | — | RA-Q23 | C091 | YDYp 3×2,5 | R-AUT | 8 | — | zmiana | — |
| **GN20** | 1.11 | Filtr wody / szuflady pod zlewem | 50 | 2650; -11200 | R-AUT | — | RA-Q25 | C092 | YDYp 3×2,5 | R-AUT | 9 | — | zmiana | — |
| **GN21** | 1.11 | Piekarnik, gniazdo 2P+Z 16 A w szafce | 50 | 2650; -12920 | R-AUT | — | RA-Q22 | C094 | YDYp 3×2,5 | R-AUT | 11 | — | zmiana | — |
| **GN22** | 1.11 | Okap, gniazdo za blendą; zasilanie przez stycznik K-OK (blokada kominka) | 200 | 2650; -12330 | R-AUT | K-OK (cewka 24 V przez TK01 NC); stan → IO1.DI12 | RA-Q25 | C095 | YDYp 3×1,5 | R-AUT | 10 | — | zmiana | — |
| **GN23** | 1.11 | Blat: 2 × 2P+Z (pierwszy obwód blatowy) | 110 | 2650; -11820 | R-AUT | — | RA-Q09 | C096 | YDYp 3×2,5 | R-AUT | 10 | — | zmiana | — |
| **GN24** | 1.11 | Blat: 2 × 2P+Z (drugi obwód blatowy) | 110 | 3170; -9000 | R-AUT | — | RA-Q24 | C097 | YDYp 3×2,5 | R-AUT | 7 | — | zmiana | — |
| **GN25** | 1.11 | Podwójne gniazdo w zabudowie (półwysep) | 90 | 4879; -13006 | R-AUT | — | RA-Q24 | C098 | YDYp 3×2,5 | R-AUT | 14 | — | zmiana | — |
| **GN26** | 1.12 | Gniazdo gospodarcze w zabudowie śluzy | 30 | 9310; -8280 | R-AUT | — | RA-Q28 | C106 | YDYp 3×2,5 | R-AUT | 13 | — | zmiana | — |
| **GN27** | 1.13 | Zamrażarka / druga lodówka, obwód krytyczny B1 | 50 | 3740; -7870 | R-AUT | — | RA-Q08 | C110 | YDYp 3×2,5 | R-AUT | 6 | — | zmiana | — |
| **GN28** | 1.13 | Blat A: airfryer, 2 × 2P+Z | 110 | 6290; -7510 | R-AUT | — | RA-Q26 | C111 | YDYp 3×2,5 | R-AUT | 10 | — | zmiana | — |
| **GN29** | 1.13 | Blat B: mikrofala + robot, 2 × 2P+Z | 110 | 6290; -8150 | R-AUT | — | RA-Q27 | C112 | YDYp 3×2,5 | R-AUT | 10 | — | zmiana | — |
| **GN30** | 1.14 | Pompka cyrkulacji CWU, gniazdo sterowane IO2.DO09 | 120 | 2240; -7040 | R-AUT | IO2.DO09 | RA-Q11 | C118 | YDYp 3×2,5 | R-AUT | 5 | — | zmiana | — |
| **GN31** | 1.14 | Zmiękczacz wody: 2 × 2P+Z | 120 | 1870; -7040 | R-AUT | — | RA-Q11 | C119 | YDYp 3×2,5 | R-AUT | 5 | — | zmiana | — |
| **GN32** | 1.14 | Gniazdo serwisowe 2P+Z | 110 | 155; -9250 | R-AUT | — | RA-Q12 | C121 | YDYp 3×2,5 | R-AUT | 5 | — | zmiana | — |
| **GN33** | 1.15 | Gniazda garażu IP44: 2 × 2P+Z (lewa) | 110 | 140; -6070 | RG | — | RG-Q16 | C135 | YDYp 3×2,5 | RG | 4 | — | zmiana | — |
| **GN34** | 1.15 | Gniazda garażu IP44: 2 × 2P+Z (prawa) | 110 | 7600; -3190 | RG | — | RG-Q16 | C136 | YDYp 3×2,5 | GN33 | 13 | — | zmiana | Pętla od GN33 |
| **GN48** | 1.10 | Gniazdo tarasowe IP55 z klapką (P4) = TAR na E01 | 60 | 8710; -13635 | RG | — | RG-Q08 | C195 | YKY 3×2,5 | RG | 21 | — | zmiana | — |
| **GN35** | 2.01 | Baza robota sprzątającego (piętro) | 15 | 11060; -10775 | RP1 | — | RP1-Q04 | C143 | YDYp 3×2,5 | RP1 | 7 | — | zmiana | — |
| **GN63** | 2.01 | Podwójne gniazdo holu (strona 2.07) | 30 | 3669; -10675 | RP1 | — | RP1-Q04 | C400 | YDYp 3×2,5 | GN35 | 10 | — | zmiana | Pętla od GN35 |
| **GN64** | 2.01 | Podwójne gniazdo holu (strona 2.02) | 30 | 3672; -8650 | RP1 | — | RP1-Q04 | C401 | YDYp 3×2,5 | GN63 | 3 | — | zmiana | Pętla od GN63 |
| **GN47** | 2.07 | Odkurzacz pionowy (ładowarka) | 120 | 6430; -10960 | RP1 | — | RP1-Q04 | C192 | YDYp 3×2,5 | RP1 | 5 | — | zmiana | — |
| **GN49** | 2.07 | Gniazdo serwisowe przy RP1 / AHU | 110 | 7688; -12915 | RP1 | — | RP1-Q04 | C197 | YDYp 3×2,5 | RP1 | 5 | — | zmiana | — |
| **GN65** | 2.07 | Gniazdo serwisowe magazynku (zachód) | 30 | 4636; -12802 | RP1 | — | RP1-Q04 | C402 | YDYp 3×2,5 | GN49 | 5 | — | zmiana | Pętla od GN49 |
| **GN36** | 2.02 | Biurko: 4 × 2P+Z | 30 | 2790; -6020 | RP1 | — | RP1-Q05 | C146 | YDYp 3×2,5 | RP1 | 14 | — | zmiana | — |
| **GN37** | 2.02 | Nocne: 2 × 2P+Z + USB-C PD | 75 | 7650; -6260 | RP1 | — | RP1-Q05 | C147 | YDYp 3×2,5 | RP1 | 9 | — | zmiana | — |
| **GN62** | 2.02 | Podwójne przy wejściu | 30 | 3672; -8206 | RP1 | — | RP1-Q05 | C399 | YDYp 3×2,5 | GN36 | 5 | — | zmiana | Pętla od GN36 |
| **GN73** | 2.02 | Podwójne, ściana północna | 30 | 4834; -4712 | RP1 | — | RP1-Q05 | C410 | YDYp 3×2,5 | GN62 | 7 | — | zmiana | Pętla od GN62 |
| **GN38** | 2.03 | Podwójne w zabudowie umywalkowej IP44 | 50 | 7830; -6260 | RP1 | — | RP1-Q06 | C155 | YDYp 3×2,5 | RP1 | 8 | — | zmiana | — |
| **GN61** | 2.03 | Podwójne IP44, ściana zachodnia łazienki | 110 | 7890; -4949 | RP1 | — | RP1-Q06 | C398 | YDYp 3×2,5 | GN38 | 3 | — | zmiana | Poza strefą 2; pętla od GN38 |
| **GN39** | 2.04 | Biurko: 4 × 2P+Z | 30 | 17470; -6200 | RP1 | — | RP1-Q07 | C166 | YDYp 3×2,5 | RP1 | 19 | — | zmiana | — |
| **GN40** | 2.04 | Nocne: 2 × 2P+Z + USB-C PD | 75 | 12340; -6300 | RP1 | — | RP1-Q07 | C167 | YDYp 3×2,5 | RP1 | 13 | — | zmiana | — |
| **GN70** | 2.04 | Podwójne przy zabudowie (wschód) | 30 | 17211; -7948 | RP1 | — | RP1-Q07 | C407 | YDYp 3×2,5 | GN39 | 3 | — | zmiana | Pętla od GN39 |
| **GN72** | 2.04 | Podwójne, ściana północna | 30 | 15059; -4696 | RP1 | — | RP1-Q07 | C409 | YDYp 3×2,5 | GN40 | 6 | — | zmiana | Pętla od GN40 |
| **GN41** | 2.05 | Biurko: 4 × 2P+Z | 30 | 17470; -10850 | RP1 | — | RP1-Q08 | C172 | YDYp 3×2,5 | RP1 | 14 | — | zmiana | — |
| **GN42** | 2.05 | Nocne: 2 × 2P+Z + USB-C PD | 75 | 13600; -10950 | RP1 | — | RP1-Q08 | C173 | YDYp 3×2,5 | RP1 | 9 | — | zmiana | — |
| **GN69** | 2.05 | Podwójne przy łóżku (południe) | 30 | 15937; -12596 | RP1 | — | RP1-Q08 | C406 | YDYp 3×2,5 | GN42 | 6 | — | zmiana | Pętla od GN42 |
| **GN71** | 2.05 | Podwójne, ściana północna | 30 | 14739; -8990 | RP1 | — | RP1-Q08 | C408 | YDYp 3×2,5 | GN41 | 7 | — | zmiana | Pętla od GN41 |
| **GN44** | 2.06 | RTV: 2 × 2P+Z (pierwszy zestaw) | 120 | 16706; -13266 | RP1 | — | RP1-Q09 | C180 | YDYp 3×2,5 | RP1 | 15 | — | zmiana | — |
| **GN66** | 2.06 | RTV: 2 × 2P+Z (drugi zestaw) | 30 | 16717; -16120 | RP1 | — | RP1-Q09 | C403 | YDYp 3×2,5 | GN44 | 4 | — | zmiana | Pętla od GN44 |
| **GN67** | 2.06 | Podwójne naprzeciw RTV | 30 | 10200; -13120 | RP1 | — | RP1-Q09 | C404 | YDYp 3×2,5 | RP1 | 7 | — | zmiana | — |
| **GN68** | 2.06 | Podwójne naprzeciw RTV (południe) | 30 | 10150; -16506 | RP1 | — | RP1-Q09 | C405 | YDYp 3×2,5 | GN67 | 5 | — | zmiana | Pętla od GN67 |
| **GN45** | 2.06 | Baza robota (rezerwa), przy wejściu do siłowni | 15 | 11150; -10970 | RP1 | — | RP1-Q09 | C181 | YDYp 3×2,5 | RP1 | 6 | — | zmiana | — |
| **GN43** | 2.06 | Bieżnia: gniazdo 2P+Z 16 A, obwód wydzielony B2 | 30 | 13000; -17130 | RP1 | — | RP1-Q14 | C179 | YDYp 3×2,5 | RP1 | 15 | — | zmiana | — |
| **GN46** | 2.07 | Rekuperator AHU, gniazdo 2P+Z (B1) | 120 | 2910; -10970 | RP1 | — | RP1-Q10 | C191 | YDYp 3×2,5 | RP1 | 9 | — | zmiana | — |
| **GZ01** | elew. N | Gniazdo elewacyjne IP55 z klapką, przy Dz1 (serwis, odkurzacz) | 60 | 10500; 300 | RG | — | RG-Q14 | C442 | YKY 3×2,5 | RG | 23 | — | nowy | — |
| **GZ02** | elew. E | Gniazdo elewacyjne IP55, przy AC-Z (serwis klimatyzacji) | 60 | 17950; -10500 | RG | — | RG-Q14 | C443 | YKY 3×2,5 | GZ01 | 23 | — | nowy | Pętla od GZ01 w bruździe elewacji/strefie cokołu |
| **GZ03** | elew. W | Gniazdo elewacyjne IP55 przy kuchni (grill) | 60 | -150; -12000 | RG | — | RG-Q14 | C444 | YKY 3×2,5 | RG | 11 | — | nowy | — |
| **GZ04** | elew. S | Gniazdo elewacyjne IP55 przy salonie (ogród) | 60 | 15000; -17900 | RG | — | RG-Q14 | C445 | YKY 3×2,5 | GZ03 | 26 | — | nowy | Pętla od GZ03 |

### 3.4 E-SILA

Odbiorniki siłowe, wypusty urządzeń, zasilacze 24 V.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **W4** | 1.11 | Płyta indukcyjna 3F 7,4 kW, puszka przyłączeniowa | 60 | 2650; -12570 | R-AUT | — | RA-Q21 | C093 | YDYp 5×4 | R-AUT | 11 | — | zmiana | — |
| **W5** | 1.14 | Pompa ciepła — sprężarka 3F (B1, EPS), ≤ 6 kW el. | 120 | 3480; -7390 | RG | — | RG-Q31 | C116 | YDY 5×4 | RG | 6 | — | zmiana | Wyłącznik serwisowy 4P przy jednostce; soft-start wymagany |
| **W6** | 1.14 | Grzałka szczytowa PC / zasobnika 3F 6–9 kW (N, poza EPS) | 120 | 3480; -7720 | RG | — | RG-Q05 | C117 | YDY 5×2,5 | RG | 7 | — | zmiana | — |
| **PC-AUT** | 1.14 | Automatyka PC + pompy obiegowe + LS01 (B1) | 120 | 3360; -7390 | R-AUT | — | RA-Q10 | C335 | YDYp 3×2,5 | R-AUT | 6 | — | zmiana | — |
| **W7** | 1.14 | Zawór główny wody z napędem 12 V DC (2 krańcówki) | 30 (przy zaworze na wejściu wody) | 155; -8190 | SATEL | SATEL OUT1/OUT2; krańcówki → R-AUT IO2.DI07/DI08 i SATEL Z49 | SATEL-OUT1 (bateria SATEL) | C120 | YTKSY 3×2×0,8 | SATEL | 4 | — | zmiana | Zamyka się sprzętowo: ZA01–ZA07 → SATEL → OUT; działa bez HA i bez sieci |
| **W8** | 1.15 | Wallbox 11 kW 3F, OCPP 1.6J lokalnie, RDC-DD 6 mA | 120 | 145; -4460 | RG | Modbus DLB (LM01) + W8-EN ← RG/IO2.DO06 | RG-Q03 | C127 | YDY 5×6 | RG | 6 | — | zmiana | — |
| ↳ | | | | | | | | C302 | U/UTP Cat.6 | RACK | 8 | | | |
| **W9** | 1.15 | Wallbox 2 — rezerwa: peszel Ø50 + pilot + Cat.6 w peszlu Ø25, puszka | 120 | 7500; -4172 | RG | — | RG-Q04 (rezerwa, bez aparatu) | C128 | Peszel Ø50 + pilot (kabel 5×6 w przyszłości) | RG | 13 | — | zmiana | Miejsce 4P+RCD typ B w RG-E zarezerwowane |
| ↳ | | | | | | | | C303 | U/UTP Cat.6 | RACK | 16 | | | |
| **W10** | 1.15 | Falownik hybrydowy 3F + BESS LFP 15–20 kWh | 150 | 2060; -6630 | RG | Modbus → GW-RG; EPS-STATUS/SOC-LOW/ALARM → RG IO2.DI01–03 | RG-Q19 / RG-Q22 | C129 | YDY 5×10 | RG | 4 | — | zmiana | — |
| ↳ | | | | | | | | C130 | YDY 5×10 | RG | 4 | | | |
| ↳ | | | | | | | | C131 | LgY 16 | GSU | 4 | | | |
| ↳ | | | | | | | | C132 | U/UTP Cat.6 | RG | 4 | | | |
| ↳ | | | | | | | | C342 | YTKSY 3×2×0,8 | RG | 4 | | | |
| ↳ | | | | | | | | C304 | U/UTP Cat.6 | RACK | 7 | | | |
| **W11** | 1.15 | Napęd bramy garażowej 230 V (sufit, oś prowadnicy) | sufit | 3300; -2550 | RG | impuls RG/IO1.DO09; stan W11-S → IO1.DI05; KL12 | RG-Q39 | C133 | YDYp 3×2,5 | RG | 10 | — | zmiana | — |
| ↳ | | | | | | | | C422 | U/UTP Cat.6 | RG | 10 | | | |
| **W12** | 1.15 | Gniazdo 3F CEE 16 A 5P IP44 | 110 | 141; -5420 | RG | — | RG-Q15 | C134 | YDYp 5×2,5 | RG | 5 | — | zmiana | — |
| **AGR** | elew. N | Gniazdo wejściowe agregatu CEE 32 A 5P IP67 (męskie), kontrolka | 120 | 1500; 150 | RG | obecność napięcia → RG/IO1.DI09 | RG-Q21 | C420 | YKY 5×6 | RG | 12 | — | nowy | — |
| **W14** | 2.03 | Grzejnik elektryczny łazienki 600 W (B2), termostat własny | 30 | 7840; -6910 | RP1 | zezwolenie RP1/IO2.DO08 | RP1-Q13 | C161 | YDYp 3×2,5 | RP1 | 8 | — | zmiana | — |
| **W15** | 2.03 | Piec sauny 9 kW 3F (N, zrzut przy wyspie: brak zasilania z EPS) | 40 (puszka przy kabinie, strona zimna) | 8030; -7170 | RP1 | — | RP1-Q21 | C162 | YDY 5×4; w kabinie SiHF 5×4 | RP1 | 7 | — | zmiana | Sekcja N RP1 zasilana z RG-Q02 (szyna N); bez wznowienia po zaniku |
| **W16** | 2.03 | Sterownik sauny; SA-FB styk pracy → RP1 IO2.DI11 | 160 | 9600; -7340 | RP1 | — | RP1-Q21 | C163 | Peszel Ø32 + przewód producenta | W15 | 3 | — | zmiana | — |
| ↳ | | | | | | | | C336 | YTKSY 2×2×0,8 | RP1 | 9 | | | |
| **W18** | 2.07 | Transformator PDLC 230/48–65 V AC (folia O9 w 2.06 = N9) | 150 | 8340; -12990 | RP1 | RP1/IO2.DO07; KL23.k3 | RP1-Q03 | C193 | YDYp 3×1,5 | RP1 | 5 | — | zmiana | — |
| ↳ | | | | | | | | C184 | YDYp 2×1,5 w peszlu | W18 | 3 | | | |
| **W19** | 1.10 | Pergola P4 (= PER na E01): puszka IP65 3F | 250 (pod belką pergoli) | 6610; -13630 | RG | — | RG-Q07 | C194 | YKY 5×2,5 | RG | 19 | — | zmiana | — |
| **W1** | 1.05 | Mata antyparowa za lustrem — zasilana z puszki lustra Ł2 | 200 (z puszki lustra) | 16594; -7636 | RPral | IO2.DO02 (z Ł2) | RPral-Q03 | — | — | — | — | — | zmiana | C036 usunięty; mostek w puszce lustra |
| **W13** | 2.03 | Mata antyparowa za lustrem — z puszki lustra ŁP2.03.04 | 200 (z puszki lustra) | 7830; -5700 | RP1 | IO1.DO07 (z ŁP2.03.04) | RP1-Q01 | — | — | — | — | — | zmiana | C156 usunięty |
| **W20** | 1.14 | RACK: UPS online 2 kVA (wejście z RG-Q35) | szafa | 715; -7140 | RG | — | RG-Q35 | C196 | YDYp 3×2,5 | RG | 3 | — | zmiana | — |
| **SAT-AC** | 1.14 | Zasilanie obudowy SATEL (transformator 40 VA + akumulator 17 Ah) | szafa | 730; -7760 | RG | — | RG-Q36 | C341 | YDYp 3×1,5 | RG | 4 | — | zmiana | — |
| **PS24-RG** | 1.14 | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (RG-A) | RG | — | RG | — | RG-Q37 | — | — | — | — | — | zmiana | Wewnątrz obudowy RG-A; C338 zbędny |
| **PS24-RA** | 1.14 | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah (R-AUT) | R-AUT | — | R-AUT | — | RA-Q13 | — | — | — | — | — | nowy | — |
| **PS24-RPral** | 1.03 | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah | RPral | — | RPral | — | RPral-Q16 | — | — | — | — | — | zmiana | C339 zbędny (wewnątrz obudowy) |
| **PS24-RP1** | 2.07 | Zasilacz 24 V DC 10 A + DC-UPS + akumulator 7 Ah | RP1 | — | RP1 | — | RP1-Q11 | — | — | — | — | — | zmiana | C340 zbędny (wewnątrz obudowy) |
| **AC-Z** | elew. E | Jednostka zewn. multi-split (B2), wspornik, wyłącznik serwisowy IP65 | 50 | 18300; -10400 | RPral | — | RPral-Q14 | C328 | YKY 3×2,5 | RPral | 14 | — | zmiana | Przeniesione z RG do RPral (krótszy kabel) |
| **W2** | 1.07 | Jedn. wewn. klimatyzacji (przejście sypialni): puszka + peszel Ø32 do AC-Z (Cu + 4G1,5 + skropliny) | 230 | 14596; -10069 | RPral | — | z AC-Z | C057 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | AC-Z | 6 | — | zmiana | — |
| **W3** | 1.10 | Jedn. wewn. klimatyzacji 1.10: jw. | 230 | 11540; -10984 | RPral | — | z AC-Z | C075 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | AC-Z | 10 | — | zmiana | — |
| **W17** | 2.06 | Jedn. wewn. klimatyzacji siłowni: jw. | 230 | 13420; -11600 | RPral | — | z AC-Z | C183 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | AC-Z | 8 | — | zmiana | — |
| **JAC** | teren | Rezerwa jacuzzi: kabel YKY 5×4 w rurze Ø75, zakończony w skrzynce IP65 z wyłącznikiem 4P | 60 | 9000; -24000 | RG | — | RG-Q06 | C320 | YKY 5×4 | RG | 33 | — | zmiana | — |
| **ZRZUT-RPral** | 1.03 | Linia ZRZUT 24 V (fail-safe) RG → RPral: cewka K-B2 + wejście IO3.DI11 | RPral | 12170; -8140 | RG | RG/IO2.DO01 → K-B2 RPral | — | C447 | YTKSY 2×2×0,8 | RG | 18 | — | nowy | — |
| **ZRZUT-RP1** | 2.07 | Linia ZRZUT 24 V (fail-safe) RG → RP1: cewka K-B2 + wejście IO2.DI13 | RP1 | 7970; -11250 | RG | RG/IO2.DO01 → K-B2 RP1 | — | C190 | YTKSY 2×2×0,8 | RG | 20 | — | zmiana | — |

### 3.5 E-NAPEDY

Napędy osłon, PDLC, zamek. Każdy napęd 230 V: przekaźnik ZAŁ + przekaźnik przełączny KIER (sprzętowa blokada jednoczesnego ↑↓).

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **N1** | 1.04 | Żaluzja fasadowa okno wschodnie, napęd 230 V | nadproże | 17605; -4730 | RPral | IO3.DO01 ZAŁ / DO02 KIER | RPral-Q09 | C029 | YDYp 4×1,5 | RPral | 13 | — | zmiana | WIATR → podnieś i blokuj; przycisk KL3.k2/k3; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N2** | 1.04 | Żaluzja fasadowa okno północne, napęd 230 V | nadproże | 15660; -3800 | RPral | IO3.DO03 ZAŁ / DO04 KIER | RPral-Q09 | C030 | YDYp 4×1,5 | RPral | 12 | — | zmiana | WIATR → podnieś i blokuj; przycisk KL3.k2/k3; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N10** | 1.04 | Karnisz elektryczny okno północne, 230 V | nadproże | 14920; -3800 | RPral | IO3.DO09 ZAŁ / DO10 KIER | RPral-Q09 | C421 | YDYp 4×1,5 | RPral | 11 | — | nowy | karnisz; przycisk KL3.k4, KL4.k2; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N3** | 1.07 | Żaluzja fasadowa okno sypialni, 230 V | nadproże | 16180; -17260 | RPral | IO3.DO05 ZAŁ / DO06 KIER | RPral-Q09 | C058 | YDYp 4×1,5 | RPral | 18 | — | zmiana | WIATR → podnieś i blokuj; przycisk KL8.k3/k4; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N4** | 1.07 | Karnisz elektryczny sypialni, 230 V | nadproże | 14373; -17256 | RPral | IO3.DO07 ZAŁ / DO08 KIER | RPral-Q09 | C059 | YDYp 4×1,5 | RPral | 16 | — | zmiana | karnisz; przycisk KL8.k3/k4; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N5** | 1.09 | Żaluzja fasadowa przeszklenie salonu, 230 V | nadproże | 12880; -17260 | R-AUT | IO2.DO01 ZAŁ / DO02 KIER | RA-Q06 | C076 | YDYp 4×1,5 | R-AUT | 28 | — | zmiana | WIATR → podnieś i blokuj; przycisk KL24.k5/k6; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N6** | 1.09 | Karnisz elektryczny salonu, 230 V | nadproże | 10030; -17060 | R-AUT | IO2.DO03 ZAŁ / DO04 KIER | RA-Q06 | C077 | YDYp 4×1,5 | R-AUT | 25 | — | zmiana | karnisz; przycisk KL24.k5/k6; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N7** | 1.10 | Żaluzja fasadowa przeszklenie jadalni, 230 V | nadproże | 8750; -13140 | R-AUT | IO2.DO05 ZAŁ / DO06 KIER | RA-Q06 | C085 | YDYp 4×1,5 | R-AUT | 19 | — | zmiana | WIATR → podnieś i blokuj; przycisk KL11.k3/k4; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N8** | 1.10 | Karnisz elektryczny jadalni (wnęka), 230 V | nadproże | 5830; -13080 | R-AUT | IO2.DO07 ZAŁ / DO08 KIER | RA-Q06 | C086 | YDYp 4×1,5 | R-AUT | 15 | — | zmiana | karnisz; przycisk KL11.k3/k4; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s |
| **N9** | 2.06 | Folia PDLC w glifie O9 (mleczna po wyłączeniu, przezierna po załączeniu) | glif | 12860; -17135 | RP1 | RP1/IO2.DO07 → W18 | RP1-Q03 | — | — | — | — | — | bez zmian | Zasilanie C184 z W18; KL23.k3 |
| **KD02** | 1.01 | Zamek motoryczny Dz1 12 V + przepust drzwiowy | 105 (przepust w ościeżnicy) | 9300; -4760 | SATEL | kontroler wejścia (SATEL ACCO-KLCDR lub czytnik SIP) w 1.14 | — (12 V z zasilacza buforowego SATEL) | C293 | YTKSY 5×2×0,8 | SATEL | 16 | — | zmiana | — |
| **KD01** | 1.01 | Czytnik RFID/PIN przy Dz1 (zintegrowany z domofonem FT-W) | 120 | 11200; -4580 | SATEL | Wiegand → kontroler w 1.14 | — | C292 | U/UTP Cat.6 | SATEL | 18 | — | zmiana | — |

### 3.6 E-HVAC

Termostaty, listwy stref, rozdzielacze CO, pompa ciepła, rekuperator, czujniki klimatu.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **TS01** | 1.01 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 11245; -5230 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C423 | YTKSY 2×2×0,8 | LS02 | 6 | — | nowy | Czujnik podłogowy TP01 → wejście NTC termostatu |
| **TS02** | 1.02 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 15080; -9570 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C424 | YTKSY 2×2×0,8 | LS02 | 8 | — | nowy | — |
| **TS03** | 1.03 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 13580; -6600 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C425 | YTKSY 2×2×0,8 | LS02 | 6 | — | nowy | — |
| **TS04** | 1.04 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 15100; -7040 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C426 | YTKSY 2×2×0,8 | LS02 | 7 | — | nowy | — |
| **TS05** | 1.05 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny T1) | 150 | 15630; -10150 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C039 | YTKSY 2×2×0,8 | LS02 | 10 | — | zmiana | Czujnik podłogowy TP02 → wejście NTC termostatu |
| **TS06** | 1.07 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny T2) | 150 | 15450; -11510 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C055 | YTKSY 2×2×0,8 | LS02 | 11 | — | zmiana | — |
| **TS07** | 1.08 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 12360; -9740 | LS02 | → LS02 wejście strefy | — (24 V z LS) | C427 | YTKSY 2×2×0,8 | LS02 | 5 | — | nowy | Czujnik podłogowy TP03 → wejście NTC termostatu |
| **TS08** | 1.09 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny T3) | 150 | 13410; -13850 | LS01 | → LS01 wejście strefy | — (24 V z LS) | C074 | YTKSY 2×2×0,8 | LS01 | 24 | — | zmiana | — |
| **TS09** | 1.10 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 11505; -10300 | LS01 | → LS01 wejście strefy | — (24 V z LS) | C428 | YTKSY 2×2×0,8 | LS01 | 18 | — | nowy | Czujnik podłogowy TP04 → wejście NTC termostatu |
| **TS10** | 1.11 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny T4) | 150 | 6160; -8990 | LS01 | → LS01 wejście strefy | — (24 V z LS) | C101 | YTKSY 2×2×0,8 | LS01 | 10 | — | zmiana | Czujnik podłogowy TP05 → wejście NTC termostatu |
| **TS11** | 2.01 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS | 150 | 6500; -10800 | LS03 | → LS03 wejście strefy | — (24 V z LS) | C429 | YTKSY 2×2×0,8 | LS03 | 7 | — | nowy | — |
| **TS12** | 2.02 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny TH05) | 150 | 4944; -8212 | LS03 | → LS03 wejście strefy | — (24 V z LS) | C287 | YTKSY 2×2×0,8 | LS03 | 12 | — | zmiana | — |
| **TS13** | 2.03 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS + RH (dawny T5) | 150 | 10851; -8170 | LS03 | → LS03 wejście strefy | — (24 V z LS) | C159 | YTKSY 2×2×0,8 | LS03 | 9 | — | zmiana | Czujnik podłogowy TP06 → wejście NTC termostatu |
| **TS14** | 2.04 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny TH06) | 150 | 13449; -7797 | LS03 | → LS03 wejście strefy | — (24 V z LS) | C288 | YTKSY 2×2×0,8 | LS03 | 12 | — | zmiana | — |
| **TS15** | 2.05 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny TH07) | 150 | 13884; -10288 | LS03 | → LS03 wejście strefy | — (24 V z LS) | C289 | YTKSY 2×2×0,8 | LS03 | 10 | — | zmiana | — |
| **TS16** | 2.06 | Termostat przewodowy 24 V (magistrala LS), nastawa ręczna, wejście ECO z LS (dawny T6) | 150 | 11673; -11241 | LS03 | → LS03 wejście strefy | — (24 V z LS) | C411 | YTKSY 2×2×0,8 | LS03 | 6 | — | zmiana | — |
| **TP01** | 1.01 | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny | posadzka | 10530; -6320 | TS01 | → TS01 wejście FS | — | — | — | — | — | — | zmiana | Rurka Ø16 od puszki TS01 do pętli; C277–C282 usunięte |
| **TP02** | 1.05 | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny | posadzka | 16340; -9500 | TS05 | → TS05 wejście FS | — | — | — | — | — | — | zmiana | Rurka Ø16 od puszki TS05 do pętli; C277–C282 usunięte |
| **TP03** | 1.08 | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny | posadzka | 12300; -11030 | TS07 | → TS07 wejście FS | — | — | — | — | — | — | zmiana | Rurka Ø16 od puszki TS07 do pętli; C277–C282 usunięte |
| **TP04** | 1.10 | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny | posadzka | 10700; -11630 | TS09 | → TS09 wejście FS | — | — | — | — | — | — | zmiana | Rurka Ø16 od puszki TS09 do pętli; C277–C282 usunięte |
| **TP05** | 1.11 | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny | posadzka | 4010; -11170 | TS10 | → TS10 wejście FS | — | — | — | — | — | — | zmiana | Rurka Ø16 od puszki TS10 do pętli; C277–C282 usunięte |
| **TP06** | 2.03 | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny | posadzka | 9950; -6220 | TS13 | → TS13 wejście FS | — | — | — | — | — | — | zmiana | Rurka Ø16 od puszki TS13 do pętli; C277–C282 usunięte |
| **LS01** | 1.14 | Listwa strefowa 230/24 V (8 stref, siłowniki NO 24 V) przy rozdzielaczu CO01 | szafka CO | 920; -7730 | R-AUT | Modbus/API → GW-RA; ECO ← RA lokalnie; zapotrzebowanie → C432 do PC | RA-Q10 | C297 | YDYp 3×1,5 | R-AUT | 3 | — | nowy | Działa samodzielnie: termostat → listwa → siłownik; HA tylko nastawy/ECO |
| **LS02** | 1.03 | Listwa strefowa 230/24 V (8 stref, siłowniki NO 24 V) przy rozdzielaczu CO02 | szafka CO | 11830; -7720 | RPral | Modbus → GW-RPral (C430) | RPral-Q15 | C298 | YDYp 3×1,5 | RPral | 3 | — | nowy | Działa samodzielnie: termostat → listwa → siłownik; HA tylko nastawy/ECO |
| **LS03** | 2.07 | Listwa strefowa 230/24 V (8 stref, siłowniki NO 24 V) przy rozdzielaczu CO03 | szafka CO | 9080; -12090 | RP1 | Modbus → GW-RP1 (C431) | RP1-Q12 | C299 | YDYp 3×1,5 | RP1 | 5 | — | nowy | Działa samodzielnie: termostat → listwa → siłownik; HA tylko nastawy/ECO |
| **CO01** | 1.14 | Rozdzielacz CO podłogówki, siłowniki NO 24 V na każdej pętli strefy | szafka CO | 920; -7730 | LS01 | siłowniki ← LS01 | — | — | — | — | — | — | zmiana | Wiązka siłowników w szafce (przewody fabryczne siłowników) |
| **CO02** | 1.03 | Rozdzielacz CO podłogówki, siłowniki NO 24 V na każdej pętli strefy | szafka CO | 11830; -7720 | LS02 | siłowniki ← LS02 | — | — | — | — | — | — | zmiana | Wiązka siłowników w szafce (przewody fabryczne siłowników) |
| **CO03** | 2.07 | Rozdzielacz CO podłogówki, siłowniki NO 24 V na każdej pętli strefy | szafka CO | 9080; -12090 | LS03 | siłowniki ← LS03 | — | — | — | — | — | — | zmiana | Wiązka siłowników w szafce (przewody fabryczne siłowników) |
| **C430** | 1.03 | Magistrala RS-485 LS02 ↔ GW-RPral | — | 11830; -7720 | RPral | GW-RPral | — | C430 | U/UTP Cat.6 | RPral | 3 | — | nowy | — |
| **C431** | 2.07 | Magistrala RS-485 LS03 ↔ GW-RP1 | — | 9080; -12090 | RP1 | GW-RP1 | — | C431 | U/UTP Cat.6 | RP1 | 5 | — | nowy | — |
| **HV01** | 1.14 | Pompa ciepła: Modbus RTU + SG-Ready (2 styki) + EVU + zapotrzebowanie CO | przy urządzeniu | 3360; -7290 | R-AUT | GW-RA (RS-485); SG1/SG2/EVU ← RG/IO2.DO03–05 | — | C300 | U/UTP Cat.6 | R-AUT | 6 | — | zmiana | — |
| ↳ | | | | | | | | C418 | YTKSY 2×2×0,8 | RG | 6 | | | |
| ↳ | | | | | | | | C432 | YTKSY 2×2×0,8 | LS01 | 6 | | | |
| **HV02** | 2.07 | Rekuperator AHU: Modbus RTU + wejście STOP (pożar/kominek) | przy urządzeniu | 3280; -11600 | RP1 | GW-RP1 (RS-485); STOP ← SATEL OUT5 (C433) | — | C301 | U/UTP Cat.6 | RP1 | 8 | — | zmiana | — |
| ↳ | | | | | | | | C433 | YTKSY 2×2×0,8 | SATEL | 13 | | | |
| **TH01** | 1.03 | Czujnik RH/T Modbus RTU 24 V | 150 | 13580; -6830 | RPral | GW-RPral (RS-485) | — | C283 | U/UTP Cat.6 | RPral | 6 | — | zmiana | — |
| **TH02** | 1.07 | Czujnik CO₂/RH/T (NDIR) Modbus RTU 24 V | 150 | 14650; -13560 | RPral | GW-RPral (RS-485) | — | C284 | U/UTP Cat.6 | RPral | 12 | — | zmiana | — |
| **TH03** | 1.09 | Czujnik CO₂/RH/T (NDIR) Modbus RTU 24 V | 150 | 13410; -12950 | R-AUT | GW-R-AUT (RS-485) | — | C285 | U/UTP Cat.6 | R-AUT | 23 | — | zmiana | — |
| **TH04** | 2.06 | Czujnik CO₂/RH/T (NDIR) Modbus RTU 24 V | 150 | 13210; -11330 | RP1 | GW-RP1 (RS-485) | — | C286 | U/UTP Cat.6 | RP1 | 9 | — | zmiana | — |
| **TK01** | 1.09 | Termostat bimetaliczny NC 24 V przy czopuchu kominka (próg 60 °C): rozwiera cewkę K-OK okapu | 20 cm nad czopuchem, w osłonie | 13250; -11930 | R-AUT | w szereg z cewką K-OK; stan → IO1.DI11 | — (24 V PS24-RA) | C296 | SiHF 2×1,0 w peszlu stalowym | R-AUT | 22 | — | zmiana | — |
| **K-OK** | 1.14 | Stycznik okapu 20 A, cewka 24 V DC (w R-AUT) | R-AUT | 430; -7780 | R-AUT | styk pomocniczy → IO1.DI12 | RA-Q25 | — | — | — | — | — | nowy | — |

### 3.7 E-SATEL

System alarmowy INTEGRA 64 Plus. Strefa Z = wejście centrali/ekspandera INT-E.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **KT01** | 1.01 | Kontaktron, drzwi Dz1. | glif | 10760; -4760 | SATEL | Z01 | — (SATEL) | C236 | YTKSY 2×2×0,5 | SATEL | 17 | — | bez zmian | — |
| **KT02** | 1.03 | Kontaktron, okno północne. | glif | 12940; -4770 | SATEL | Z02 | — (SATEL) | C237 | YTKSY 2×2×0,5 | SATEL | 20 | — | bez zmian | — |
| **KT03** | 1.04 | Kontaktron, okno północne. | glif | 14920; -3540 | SATEL | Z03 | — (SATEL) | C238 | YTKSY 2×2×0,5 | SATEL | 24 | — | bez zmian | — |
| **KT04** | 1.04 | Kontaktron, okno wschodnie. | glif | 17760; -5200 | SATEL | Z04 | — (SATEL) | C239 | YTKSY 2×2×0,5 | SATEL | 25 | — | bez zmian | — |
| **KT05** | 1.05 | Kontaktron, okno łazienki. | glif | 17760; -8670 | SATEL | Z05 | — (SATEL) | C240 | YTKSY 2×2×0,5 | SATEL | 23 | — | bez zmian | — |
| **KT06** | 1.06 | Kontaktron, okno garderoby. | glif | 17760; -12240 | SATEL | Z06 | — (SATEL) | C241 | YTKSY 2×2×0,5 | SATEL | 27 | — | bez zmian | — |
| **KT07** | 1.07 | Kontaktron, okno sypialni. | glif | 15340; -17450 | SATEL | Z07 | — (SATEL) | C242 | YTKSY 2×2×0,5 | SATEL | 30 | — | bez zmian | — |
| **KT08** | 1.09 | Kontaktron, okno salonu. | glif | 11370; -17450 | SATEL | Z08 | — (SATEL) | C243 | YTKSY 2×2×0,5 | SATEL | 26 | — | bez zmian | — |
| **KT09** | 1.10 | Kontaktron, przeszklenie tarasowe. | glif | 7240; -13340 | SATEL | Z09 | — (SATEL) | C244 | YTKSY 2×2×0,5 | SATEL | 16 | — | bez zmian | — |
| **KT10** | 1.11 | Kontaktron, okno kuchni zachodnie. | glif | 2430; -10970 | SATEL | Z10 | — (SATEL) | C245 | YTKSY 2×2×0,5 | SATEL | 8 | — | bez zmian | — |
| **KT11** | 1.11 | Kontaktron, okno kuchni południowe. | glif | 3800; -13400 | SATEL | Z11 | — (SATEL) | C246 | YTKSY 2×2×0,5 | SATEL | 13 | — | bez zmian | — |
| **KT12** | 1.14 | Kontaktron, drzwi techniczne. | glif | 1230; -9630 | SATEL | Z12 | — (SATEL) | C247 | YTKSY 2×2×0,5 | SATEL | 5 | — | bez zmian | — |
| **KT13** | 1.15 | Kontaktron, okno garażu. | glif | -80; -3060 | SATEL | Z13 | — (SATEL) | C248 | YTKSY 2×2×0,5 | SATEL | 9 | — | bez zmian | — |
| **KT14** | 1.12 | Kontaktron, przejście garaż/dom. | glif | 7750; -5510 | SATEL | Z14 | — (SATEL) | C249 | YTKSY 2×2×0,5 | SATEL | 13 | — | bez zmian | — |
| **KT15** | 2.02 | Kontaktron, okno ścienne. | glif | 2590; -7410 | SATEL | Z15 | — (SATEL) | C250 | YTKSY 2×2×0,5 | SATEL | 11 | — | bez zmian | — |
| **KT16** | 2.04 | Kontaktron, okno ścienne. | glif | 17750; -7390 | SATEL | Z16 | — (SATEL) | C251 | YTKSY 2×2×0,5 | SATEL | 28 | — | bez zmian | — |
| **KT17** | 2.05 | Kontaktron, okno ścienne. | glif | 17750; -9450 | SATEL | Z17 | — (SATEL) | C252 | YTKSY 2×2×0,5 | SATEL | 28 | — | bez zmian | — |
| **OKD01** | 2.03 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. | glif dachu | 9105; -5445 | SATEL | Z18 | — (SATEL) | C253 | YTKSY 2×2×0,5 | SATEL | 21 | — | bez zmian | — |
| **OKD02** | 2.03 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. | glif dachu | 11145; -5445 | SATEL | Z19 | — (SATEL) | C254 | YTKSY 2×2×0,5 | SATEL | 23 | — | bez zmian | — |
| **OKD04** | 2.06 | Kontakt okna dachowego O10, zobacz widok dachu A03 na E07. | glif dachu | 16195; -14190 | SATEL | Z20 | — (SATEL) | C256 | YTKSY 2×2×0,5 | SATEL | 31 | — | bez zmian | OKD03 usunięty przez inwestora; przy wymianie stolarki O10 dodać Z50 |
| **BR01** | 1.15 | Niezależna krańcówka bramy garażowej, pełne zamknięcie. | prowadnica | 540; -570 | SATEL | Z21 | — (SATEL) | C257 | YTKSY 4×2×0,5 | SATEL | 11 | — | bez zmian | Para BR01+BR02 jednym kablem; Z21 = zamknięta, Z51 = otwarta (2 wejścia INT-E) |
| **BR02** | 1.15 | Niezależna krańcówka bramy garażowej, pełne otwarcie. | prowadnica | 5900; -570 | SATEL | Z51 | — (SATEL) | C257 | YTKSY 4×2×0,5 | SATEL | 17 | — | zmiana | — |
| **PIR01** | 1.01 | Czujka alarmowa PIR/dualna. Zweryfikować pole detekcji. | 240 | 11250; -6490 | SATEL | Z22 | — (SATEL) | C258 | YTDY 6×0,5 | SATEL | 16 | — | bez zmian | — |
| **PIR02** | 1.02 | Mini PIR alarmowy wpuszczany w sufit. Pole ruchu w poprzek wyjścia z 1.04. | sufit | 14614; -8922 | SATEL | Z23 | — (SATEL) | C259 | YTDY 6×0,5 | SATEL | 20 | — | bez zmian | — |
| **PIR03** | 1.09 | Czujka alarmowa PIR/dualna. Zweryfikować pole detekcji. | 240 | 10150; -13670 | SATEL | Z24 | — (SATEL) | C260 | YTDY 6×0,5 | SATEL | 20 | — | bez zmian | — |
| **PIR04** | 1.10 | Czujka alarmowa PIR/dualna. Zweryfikować pole detekcji. | 240 | 10050; -10120 | SATEL | Z25 | — (SATEL) | C261 | YTDY 6×0,5 | SATEL | 16 | — | bez zmian | — |
| **PIR05** | 1.15 | Czujka alarmowa PIR/dualna. Zweryfikować pole detekcji. | 240 | 7150; -6030 | SATEL | Z26 | — (SATEL) | C262 | YTDY 6×0,5 | SATEL | 12 | — | bez zmian | — |
| **PIR06** | 2.01 | Mini PIR alarmowy wpuszczany w sufit. Zachodni odcinek holu. | sufit | 5550; -9450 | SATEL | Z27 | — (SATEL) | C263 | YTDY 6×0,5 | SATEL | 13 | — | bez zmian | — |
| **PIR07** | 2.01 | Mini PIR alarmowy wpuszczany, wschodni odcinek holu. Niezależne wejście SATEL. | sufit | 11170; -9480 | SATEL | Z45 | — (SATEL) | C384 | YTDY 6×0,5 | SATEL | 20 | — | bez zmian | — |
| **DET01** | 1.15 | Czujka ciepła (klasa A2) w garażu, sufit, ≥ 50 cm od ścian | sufit | 3200; -3630 | SATEL | Z28 | — (SATEL) | C264 | YTDY 6×0,5 | SATEL | 10 | — | bez zmian | Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h |
| **DET02** | 1.14 | Czujka dymu optyczna, pom. techniczne, sufit | sufit | 1720; -7770 | SATEL | Z29 | — (SATEL) | C265 | YTDY 6×0,5 | SATEL | 4 | — | bez zmian | Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h |
| **DET03** | 1.13 | Czujka ciepła, spiżarnia, sufit | sufit | 4990; -7910 | SATEL | Z30 | — (SATEL) | C266 | YTDY 6×0,5 | SATEL | 8 | — | bez zmian | Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h |
| **DET04** | 1.11 | Czujka ciepła (A2R) w kuchni, ≥ 1,5 m od płyty, sufit | sufit | 4410; -10200 | SATEL | Z31 | — (SATEL) | C267 | YTDY 6×0,5 | SATEL | 10 | — | bez zmian | Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h |
| **DET05** | 2.01 | Czujka dymu optyczna, hol piętra, sufit | sufit | 8280; -10150 | SATEL | Z32 | — (SATEL) | C268 | YTDY 6×0,5 | SATEL | 17 | — | bez zmian | Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h |
| **DET06** | 1.09 | Czujka dymu + CO przy strefie kominka, sufit ≥ 1,5 m od paleniska | sufit | 11600; -13690 | SATEL | Z33 | — (SATEL) | C269 | YTDY 6×0,5 | SATEL | 22 | — | bez zmian | Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h |
| **DET07** | — | — | sufit | 12700; -9127 | SATEL | Z47 | — (SATEL) | C438 | YTDY 6×0,5 | SATEL | 18 | — | nowy | Czujka dymu korytarz 1.02 (droga ewakuacji parteru) |
| **DET08** | — | — | sufit | 7000; -11800 | SATEL | Z48 | — (SATEL) | C439 | YTDY 6×0,5 | SATEL | 14 | — | nowy | Czujka ciepła 2.07 (AHU, RP1, PDLC) |
| **ZA01** | 1.03 | Czujnik zalania, pralka; sygnał do odcięcia wody. | posadzka | 12200; -5410 | SATEL | Z34 | — (SATEL) | C270 | YTDY 6×0,5 | SATEL | 18 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **ZA02** | 1.05 | Czujnik zalania, umywalka; sygnał do odcięcia wody. | posadzka | 16900; -8210 | SATEL | Z35 | — (SATEL) | C271 | YTDY 6×0,5 | SATEL | 22 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **ZA03** | 1.08 | Czujnik zalania, umywalka; sygnał do odcięcia wody. | posadzka | 13000; -11430 | SATEL | Z36 | — (SATEL) | C272 | YTDY 6×0,5 | SATEL | 21 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **ZA04** | 1.10 | Czujnik zalania, pod schodami; sygnał do odcięcia wody. | posadzka | 7400; -8870 | SATEL | Z37 | — (SATEL) | C273 | YTDY 6×0,5 | SATEL | 11 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **ZA05** | 1.11 | Czujnik zalania, pod zlewem; sygnał do odcięcia wody. | posadzka | 2960; -11200 | SATEL | Z38 | — (SATEL) | C274 | YTDY 6×0,5 | SATEL | 9 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **ZA06** | 1.14 | Czujnik zalania, technologia wody; sygnał do odcięcia wody. | posadzka | 3160; -7980 | SATEL | Z39 | — (SATEL) | C275 | YTDY 6×0,5 | SATEL | 6 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **ZA07** | 2.03 | Czujnik zalania, szafka umywalkowa; sygnał do odcięcia wody. | posadzka | 8100; -6240 | SATEL | Z40 | — (SATEL) | C276 | YTDY 6×0,5 | SATEL | 18 | — | bez zmian | Zalanie → SATEL → W7 zamknięcie (sprzętowo) |
| **MAN01** | 1.01 | Manipulator w szafie wejściowej. | 150 | 8240; -5300 | SATEL | magistrala KPD | — (SATEL) | C290 | YTKSY 2×2×0,8 | SATEL | 14 | — | zmiana | INT-KSG2R w szafie 1.01 |
| **MAN02** | 1.14 | Manipulator serwisowy. | 150 | 610; -7950 | SATEL | magistrala KPD | — (SATEL) | C291 | YTKSY 2×2×0,8 | SATEL | 3 | — | zmiana | Manipulator serwisowy w 1.14 |
| **SY01** | 1.15 | Sygnalizator zewnętrzny. Lokalizacja do uzgodnienia. | elewacja | 7890; -700 | SATEL | OUT1/OUT2 | — (SATEL) | C294 | YTDY 6×0,5 | SATEL | 19 | — | zmiana | SP-4003 na elewacji N nad bramą garażową |
| **SY02** | 2.01 | Sygnalizator wewnętrzny. Lokalizacja do uzgodnienia. | sufit | 5820; -10780 | SATEL | OUT3 | — (SATEL) | C295 | YTDY 6×0,5 | SATEL | 15 | — | zmiana | Sygnalizator wewn. SPW-220 w holu 2.01 |
| **SAT01** | 1.14 | Centrala INTEGRA, akumulator, ETHM-1 Plus oraz INT-RS Plus. | szafa | 730; -7760 | SATEL | centrala | — (SATEL) | C305 | U/UTP Cat.6 | RACK | 4 | — | zmiana | INTEGRA 64 Plus + ETHM-1 Plus (integracja HA); INT-RS Plus usunięty (C306) |
| **SAT-ORS** | 1.14 | INT-ORS: wyjścia przekaźnikowe SATEL → wejścia rozdzielnic (PIR-LOG, ZRZUT alarm, STOP AHU) | szafa | 730; -7760 | SATEL | OUT4 → RPral IO1.DI09 (PIR02); OUT6 → RP1 IO1.DI10/11 (PIR06/07); OUT5 → HV02 STOP | — | C396 | YTKSY 4×2×0,8 | SATEL | 2 | — | zmiana | — |
| ↳ | | | | | | | | C397 | YTKSY 4×2×0,8 | SATEL | 2 | | | |

### 3.8 E-LAN

Okablowanie strukturalne Cat.6 U/UTP (zewnętrzne: żelowane, ze SPD-ETH), audio, przepusty.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **AP01** | 1.10 | Punkt dostępowy Wi-Fi PoE, jadalnia. | sufit | 10640; -11100 | RACK | SW-A PoE+; VLAN 10/20/30/50 (trunk) | — | C198 | U/UTP Cat.6 | RACK | 17 | — | bez zmian | — |
| **AP02** | 1.02 | Punkt dostępowy Wi-Fi PoE, korytarz. | sufit | 14230; -8960 | RACK | SW-A PoE+; VLAN 10/20/30/50 (trunk) | — | C199 | U/UTP Cat.6 | RACK | 18 | — | bez zmian | — |
| **AP03** | 2.01 | Punkt dostępowy Wi-Fi PoE, hol piętra. | sufit | 9000; -10120 | RACK | SW-A PoE+; VLAN 10/20/30/50 (trunk) | — | C200 | U/UTP Cat.6 | RACK | 18 | — | bez zmian | — |
| **AP04** | 1.10 | Punkt dostępowy Wi-Fi PoE, elewacja południowa nad P4. | elewacja | 7720; -13610 | RACK | SW-A PoE+ + SPD-ETH; VLAN 10/20/30/50 (trunk) | — | C201 | U/UTP Cat.6 PE żel | RACK | 16 | — | zmiana | — |
| **ZB01** | 1.10 | Koordynator Zigbee/Thread PoE obok AP01. | sufit | 11080; -11100 | RACK | SW-A PoE; VLAN 30 | — | C202 | U/UTP Cat.6 | RACK | 17 | — | bez zmian | — |
| **LAN01** | 1.04 | Biurko, dwa niezależne porty. | 30 | 16200; -3790 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C203 | U/UTP Cat.6 | RACK | 26 | — | bez zmian | — |
| ↳ | | | | | | | | C204 | U/UTP Cat.6 | RACK | 26 | | | |
| **LAN02** | 1.07 | RTV, dwa niezależne porty. | 30 | 13680; -15000 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C205 | U/UTP Cat.6 | RACK | 25 | — | bez zmian | — |
| ↳ | | | | | | | | C206 | U/UTP Cat.6 | RACK | 25 | | | |
| **LAN03** | 1.09 | RTV, dwa niezależne porty. | 30 | 13410; -15000 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C208 | U/UTP Cat.6 | RACK | 24 | — | bez zmian | — |
| ↳ | | | | | | | | C209 | U/UTP Cat.6 | RACK | 24 | | | |
| **LAN04** | 2.02 | Biurko, dwa niezależne porty. | 30 | 2790; -5840 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C211 | U/UTP Cat.6 | RACK | 12 | — | bez zmian | — |
| ↳ | | | | | | | | C212 | U/UTP Cat.6 | RACK | 12 | | | |
| **LAN05** | 2.04 | Biurko, dwa niezależne porty. | 30 | 17470; -6420 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C213 | U/UTP Cat.6 | RACK | 28 | — | bez zmian | — |
| ↳ | | | | | | | | C214 | U/UTP Cat.6 | RACK | 28 | | | |
| **LAN06** | 2.05 | Biurko, dwa niezależne porty. | 30 | 17470; -10990 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C215 | U/UTP Cat.6 | RACK | 28 | — | bez zmian | — |
| ↳ | | | | | | | | C216 | U/UTP Cat.6 | RACK | 28 | | | |
| **LAN07** | 2.06 | RTV, dwa niezależne porty. | 30 | 13648; -17052 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C217 | U/UTP Cat.6 | RACK | 31 | — | bez zmian | — |
| ↳ | | | | | | | | C218 | U/UTP Cat.6 | RACK | 31 | | | |
| **LAN08** | 1.04 | Dwa niezależne porty RJ45 przy nowej lokalizacji RTV. | 30 | 14035; -5644 | RACK | SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby) | — | C381 | U/UTP Cat.6 | RACK | 22 | — | bez zmian | — |
| ↳ | | | | | | | | C382 | U/UTP Cat.6 | RACK | 22 | | | |
| **HD01** | 1.07 | Przepust HDMI między ekranem a szafką RTV. | 120 / 30 (ekran / szafka) | 13710; -15370 | lokalnie | przepust ekran ↔ szafka RTV | — | C207 | Peszel Ø50 z pilotem | HD01 | 3 | — | zmiana | — |
| **HD02** | 1.09 | Przepust HDMI między ekranem a szafką RTV. | 120 / 30 (ekran / szafka) | 13440; -15370 | lokalnie | przepust ekran ↔ szafka RTV | — | C210 | Peszel Ø50 z pilotem | HD02 | 3 | — | zmiana | — |
| **HD03** | 2.06 | Przepust HDMI między ekranem a szafką RTV. | 120 / 30 (ekran / szafka) | 13678; -16820 | lokalnie | przepust ekran ↔ szafka RTV | — | C219 | Peszel Ø50 z pilotem | HD03 | 3 | — | zmiana | — |
| **HD04** | 1.04 | Lokalny przepust HDMI między ekranem i szafką w 1.04. | 120 / 30 | 14024; -5878 | lokalnie | przepust ekran ↔ szafka RTV | — | C383 | Peszel Ø50 z pilotem | HD04 | 3 | — | zmiana | — |
| **CAM01** | 1.15 | Kamera IP PoE, podjazd i brama. | 280 (pod okapem) | 50; 220 | RACK | SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | — | C220 | U/UTP Cat.6 PE żel | RACK | 13 | — | zmiana | ONVIF Profile S/T → NVR w RACK; zapis lokalny |
| **CAM02** | 1.04 | Kamera IP PoE, strefa wejścia. | 280 (pod okapem) | 17820; -3400 | RACK | SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | — | C221 | U/UTP Cat.6 PE żel | RACK | 29 | — | zmiana | ONVIF Profile S/T → NVR w RACK; zapis lokalny |
| **CAM03** | 1.05 | Kamera IP PoE, bok wschodni. | 280 (pod okapem) | 17910; -9970 | RACK | SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | — | C222 | U/UTP Cat.6 PE żel | RACK | 24 | — | zmiana | ONVIF Profile S/T → NVR w RACK; zapis lokalny |
| **CAM04** | 1.07 | Kamera IP PoE, ogród południowy. | 280 (pod okapem) | 17910; -17660 | RACK | SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | — | C223 | U/UTP Cat.6 PE żel | RACK | 33 | — | zmiana | ONVIF Profile S/T → NVR w RACK; zapis lokalny |
| **CAM05** | 1.09 | Kamera IP PoE, taras i ogród. | 280 (pod okapem) | 9030; -17660 | RACK | SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | — | C224 | U/UTP Cat.6 PE żel | RACK | 22 | — | zmiana | ONVIF Profile S/T → NVR w RACK; zapis lokalny |
| **CAM06** | 1.14 | Kamera IP PoE, dojście zachodnie. | 280 (pod okapem) | -210; -9550 | RACK | SW-A PoE + SPD-ETH przy RACK; VLAN 40 (bez internetu) | — | C225 | U/UTP Cat.6 PE żel | RACK | 4 | — | zmiana | ONVIF Profile S/T → NVR w RACK; zapis lokalny |
| **CAM07** | 1.15 | Kamera IP PoE, wnętrze garażu. | sufit | 7270; -750 | RACK | SW-A PoE; VLAN 40 | — | C226 | U/UTP Cat.6 | RACK | 20 | — | zmiana | — |
| **FT** | teren | Stacja bramowa IP SIP PoE w słupku furtki | 140 | 9000; 11600 | RACK | SW-A PoE+ + SPD-ETH po obu stronach; VLAN 40 + SIP | — | C309 | U/UTP Cat.6 PE żel | RACK | 37 | — | zmiana | Przekaźnik furtki 12 V, zasilanie zamka z FT-Z |
| **ISP01** | 1.14 | Wejście światłowodu z granicy działki do ONT w RACK. | przepust | 830; -9130 | RACK | ONT → router/firewall | — | C307 | HDPE Ø40 z pilotem / światłowód | RACK | 3 | — | zmiana | HDPE Ø40 + światłowód operatora; przepust szczelny |
| **UP-RPral** | 1.03 | Uplinki switcha DIN RPral | RPral | 12170; -8140 | RACK | SW-DIN-RPral port 7 → SW-A, port 8 → SW-B (RSTP); VLAN 10/30 | — | C021 | U/UTP Cat.6 | RACK | 17 | — | zmiana | — |
| ↳ | | | | | | | | C022 | U/UTP Cat.6 | RACK | 17 | | | |
| **UP-RP1** | 2.07 | Uplinki switcha DIN RP1 | RP1 | 7970; -11250 | RACK | SW-DIN-RP1 → SW-A / SW-B (RSTP); VLAN 10/30 | — | C189 | U/UTP Cat.6 | RACK | 18 | — | nowy | — |
| ↳ | | | | | | | | C437 | U/UTP Cat.6 | RACK | 18 | | | |
| **UP-RG** | 1.15 | Uplinki switcha DIN RG (RG-A) | RG | 900; -6550 | RACK | SW-DIN-RG → SW-A / SW-B (RSTP); VLAN 10/30 | — | C440 | U/UTP Cat.6 | RACK | 6 | — | nowy | — |
| ↳ | | | | | | | | C441 | U/UTP Cat.6 | RACK | 6 | | | |
| **AU01** | 1.11 | Głośnik, strefa 1, lewy. | sufit (głośnik wpuszczany Ø200, puszka akustyczna) | 3710; -10350 | AUDIO-1.14 | wzmacniacz strefowy AUDIO-1.14 | — | C227 | OFC 2×1,5 | AUDIO-1.14 | 8 | — | bez zmian | — |
| **AU02** | 1.11 | Głośnik, strefa 1, prawy. | sufit (głośnik wpuszczany Ø200, puszka akustyczna) | 3910; -12560 | AUDIO-1.14 | wzmacniacz strefowy AUDIO-1.14 | — | C228 | OFC 2×1,5 | AUDIO-1.14 | 11 | — | bez zmian | — |
| **AU03** | 1.05 | Głośnik, strefa 2, sufit. | sufit (głośnik wpuszczany Ø200, puszka akustyczna) | 17110; -9090 | AUDIO-1.14 | wzmacniacz strefowy AUDIO-1.14 | — | C229 | OFC 2×1,5 | AUDIO-1.14 | 22 | — | bez zmian | — |
| **AU04** | 1.10 | Głośnik, strefa 3, taras L. | elewacja 250 (pod okapem) | 6180; -13630 | AUDIO-1.14 | wzmacniacz strefowy AUDIO-1.14 | — | C230 | OFC 2×1,5 | AUDIO-1.14 | 15 | — | bez zmian | — |
| **AU05** | 1.10 | Głośnik, strefa 3, taras P. | elewacja 250 (pod okapem) | 8410; -13630 | AUDIO-1.14 | wzmacniacz strefowy AUDIO-1.14 | — | C231 | OFC 2×1,5 | AUDIO-1.14 | 18 | — | bez zmian | — |
| **AU06** | 2.03 | Głośnik, strefa 4, łazienka. | sufit (głośnik wpuszczany Ø200, puszka akustyczna) | 9610; -5870 | AUDIO-2.07 | wzmacniacz strefowy AUDIO-2.07 | — | C232 | OFC 2×1,5 | AUDIO-2.07 | 11 | — | bez zmian | — |
| **AU07** | 2.03 | Głośnik, strefa 4, sauna. | sufit sauny — głośnik ≥ 120 °C | 8490; -7600 | AUDIO-2.07 | wzmacniacz strefowy AUDIO-2.07 | — | C233 | OFC 2×1,5 | AUDIO-2.07 | 8 | — | bez zmian | — |
| **AU08** | 2.06 | Głośnik, strefa 5, lewy. | sufit (głośnik wpuszczany Ø200, puszka akustyczna) | 11300; -15150 | AUDIO-2.07 | wzmacniacz strefowy AUDIO-2.07 | — | C234 | OFC 2×1,5 | AUDIO-2.07 | 11 | — | bez zmian | — |
| **AU09** | 2.06 | Głośnik, strefa 5, prawy. | sufit (głośnik wpuszczany Ø200, puszka akustyczna) | 16200; -15000 | AUDIO-2.07 | wzmacniacz strefowy AUDIO-2.07 | — | C235 | OFC 2×1,5 | AUDIO-2.07 | 17 | — | bez zmian | — |


### 3.9 E-TRASY

Zasady: energia 230/400 V i sygnał (Cat.6, SATEL, 24 V, audio) w osobnych korytach/peszlach; odstęp ≥ 5 cm przy biegu równoległym (Cat.6 nieekranowany, PN-EN 50174-2) lub przegroda; skrzyżowania pod kątem 90°. Przewody w ścianach w strefach instalacyjnych (pion 15 cm od narożników / ościeżnic, poziom 30 cm od sufitu i 30 cm od posadzki); na suficie parteru i piętra w peszlach w warstwie sufitu podwieszanego / izolacji; w posadzce tylko w rurach osłonowych, nigdy w wylewce grzejnej nad pętlami.

| ID trasy | Przebieg | Zawartość | Konstrukcja | Uwagi |
|---|---|---|---|---|
| T01 | RG-E/RG-A (1.15) → 1.14 (R-AUT, RACK, SATEL) | Zasilania R-AUT (C449, C450), RP1 (C188, C451), RPral (C020), RACK (C196), SATEL (C341), uplinki C440/C441, ZRZUT C447/C190 | Koryto kablowe 200 × 60 pod stropem garażu + przepust ścienny 2 × Ø110 | Przepust w ścianie oddzielenia pożarowego garaż/dom uszczelnić masą EI 60 |
| T02 | 1.14 → PION (2858; −8727) → 2.07 (RP1) | Zasilania RP1, uplinki RP1 (C189, C437), Cat.6 piętra (AP03, LAN04–07, PN), SATEL piętra, OFC audio, HV02 (C301) | Szacht/pion 2 × rura Ø75 (energia) + 2 × rura Ø75 (sygnał) przez strop | Rezerwa 50 % miejsca w każdej rurze; ogniochronne przepusty stropowe EI 60 |
| T03 | 1.14 → korytarz 1.02 → RPral (1.03) | Zasilanie RPral (C020), uplinki C021/C022, ZRZUT C447, WIATR C436 | Peszle w suficie podwieszanym 1.02 | — |
| T04 | RPral → pokoje 1.01–1.08 | Obwody RPral-Q01–Q16, KL/MW/CZ, napędy N1–N4, N10, termostaty TS01–TS07 | Peszle Ø20–Ø28 w suficie | Promieniście od RPral |
| T05 | R-AUT → 1.09–1.13 | Obwody RA-Q01–Q28, KL10/11/24/25, N5–N8, TS08–TS10, LZ-S, LZ-J | Peszle w suficie 1.10/1.11 | Kable kuchni (W4, GN19–GN29) w ścianie zachodniej |
| T06 | RP1 → 2.01–2.07 | Obwody RP1-Q01–Q21, KL14–KL23, TS11–TS16 | Peszle w izolacji stropu / skosach | Przy oknach dachowych O10 omijać glify |
| T07 | RACK → AP, CAM, PN, LAN | Cat.6 | Osobne peszle sygnałowe | Kamery elewacyjne: przepust w ościeżnicy/okapie, pętla kapilarna |
| T08 | 1.14 → dach (maszt WS01/WS02, ANT2) | C329, C330, C435 | Rura Ø32 przez PION do poddasza, przepust dachowy z kołnierzem | Kabel w strefie chronionej LPS |
| T09 | PV dach → falownik W10 (1.15) | C332 | Oddzielny kanał DC (kanał metalowy lub rura RL), oznaczenie „PV DC” co 5 m | Odstęp od tras AC ≥ 10 cm; rozłącznik DC przy falowniku |
| T10 | RG → teren (północ: ZK, FO, BW, FT, LIST, SZ) | C308, C307, C312, C313, C309, C310, C311, C314, C315 | Rury DVK Ø110 (WLZ), Ø50 (energia), Ø40 (sygnał), głębokość 0,7 m (pod podjazdem 1,0 m) | Przepusty fundamentowe P01–P03 |
| T11 | RG → teren (zachód, południe: DZ, NAW, GRUNT, ROB, OG2, OG3, JAC, ŚW2, GZ03/04) | C316–C321, C323, C324, C327, C320, C444, C445 | Jak T10 | Przepusty P04–P06 |
| T12 | RPral → AC-Z (wschód) | C328 + linie chłodnicze W2, W3, W17 | Rura Ø50 + peszle Ø40 dla Cu | Przepust P07 |

**Przepusty przez ściany fundamentowe / cokołowe (rury PE z kołnierzem uszczelniającym, wykonać przed izolacją)**

| ID | Miejsce | X; Y [mm] | Rury | Kable |
|---|---|---|---|---|
| P01 | Garaż 1.15, ściana północna przy osi 1 | 900; 0 | Ø110 + Ø50 + Ø40 | WLZ C308, AGR C420, FO C307 |
| P02 | Garaż 1.15, ściana północna przy bramie | 4000; 0 | 2 × Ø50 + 2 × Ø40 | BW C312/C313, FT C309/C310, LIST C311, OG1 C322 |
| P03 | Garaż 1.15, ściana wschodnia | 7800; −2000 | Ø50 + Ø40 | SZ, SZ-R C314/C315, EL C325, ŚW1 C326 |
| P04 | 1.14, ściana zachodnia | 0; −8500 | 2 × Ø50 + 2 × Ø40 | DZ-P/DZ-S C316/C317, NAW C318, GRUNT C319, ROB C321 |
| P05 | 1.11, ściana zachodnia | 0; −12000 | Ø50 | GZ03/GZ04 C444/C445 |
| P06 | 1.10 / taras P4 | 6600; −13700 | 2 × Ø50 + Ø40 | W19 C194, GN48 C195, OG2/OG3 C323/C324, JAC C320, ŚW2 C327 |
| P07 | 1.05/1.06, ściana wschodnia | 18000; −10300 | Ø50 + 2 × Ø40 | AC-Z C328, linie Cu |

### 3.10 E-ROZDZIELNICE

| ID | Pom. | X; Y [mm] | Kondygnacja | Wymiary (szer. × wys. × gł.) | h dolnej krawędzi [cm] | Zasilanie | Uwagi |
|---|---|---|---|---|---|---|---|
| RG-E | 1.15 | 900; −6550 | 0 | 1000 × 1650 × 250 | 40 | WLZ C308 | Strefa przed: 100 cm |
| RG-A | 1.15 | 1950; −6550 | 0 | 750 × 1100 × 200 | 80 | RG-Q37 | Obok RG-E; W10/BESS ≥ 1 m dalej na wschód |
| GSU | 1.15 | 700; −6300 | 0 | szyna 10 zacisków | 30 | — | Bednarka z uziomu (2 wyprowadzenia) |
| AGR | elew. N | 1500; 150 | 0 | gniazdo CEE 32 A w obudowie | 120 | RG-Q21 | Przy bramie garażowej |
| R-AUT | 1.14 | 430; −7780 | 0 | 900 × 1450 × 250 | 40 | C449 (N), C450 (B1) | Elewacja 1:20 wymagana |
| RACK | 1.14 | 490; −8840 | 0 | 600 × 1100 × 600 (22U) | 0 | RG-Q35 | Drzwi przednie z perforacją |
| SATEL | 1.14 | 730; −7760 | 0 | 400 × 400 × 120 | 150 | RG-Q36 | Nad lub obok R-AUT; dostęp serwisowy |
| RPral | 1.03 | 12170; −8140 | 0 | 900 × 1450 × 120 | 40 | C020 | W zabudowie pralni, drzwi szafy ≥ 90° |
| RP1 | 2.07 | 7970; −11250 | 1 | 900 × 1300 × 120 | 40 | C188 (B), C451 (N sauna) | Dostęp przy wejściu do 2.07, nie pod skosem < 180 cm |
| LZ-S | 1.09 | 13400; −15600 | 0 | 400 × 200 × 100 | 10 | RA/IO1.DO10 (C412) | Wentylacja szafki RTV |
| LZ-J | 1.10 | 6800; −8900 | 0 | 300 × 200 × 100 | 30 | RA/IO1.DO11 (C414) | Rewizja pod schodami |
| LS01 | 1.14 | 920; −7730 | 0 | przy CO01 | wg szafki CO | RA-Q10 | — |
| LS02 | 1.03 | 11830; −7720 | 0 | przy CO02 | szafka CO | RPral-Q15 | — |
| LS03 | 2.07 | 9080; −12090 | 1 | przy CO03 | szafka CO | RP1-Q12 | — |
| AUDIO-2.07 | 2.07 | 7700; −12900 | 1 | półka 19″ 4U | 100 | GN49 | Strefy 4–5 |

Kable zasilające podrozdzielnice, nadane w tej wersji: C449 (RG-Q01 → R-AUT N, YDY 5×10), C450 (RG-Q32 → R-AUT B1, YDY 5×10), C451 (RG-Q02 → RP1 N, YDY 5×4); zachowane: C020 (RPral), C188 (RP1 B1). Kable LZ-S/LZ-J: C412 (230 V do LZ-S, YDYp 3×1,5), C413 (Cat.6 PWM do LZ-S), C414 (230 V do LZ-J), C415 (Cat.6 PWM do LZ-J).

### 3.11 E-TEREN

Instalacje doziemne. Kable YKY w rurach osłonowych (energia Ø50–Ø110 czerwone, sygnał Ø40 niebieskie) na głębokości 0,7 m (pod podjazdem 1,0 m), taśma ostrzegawcza 0,3 m nad.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **ZK** | teren | Złącze kablowo-pomiarowe ZK (OSD) na granicy, licznik OSD | teren | -1500; 12000 | RG | — | WLZ | C308 | YKY 5×16 w rurze Ø110 | RG | 28 | — | zmiana | Przekrój WLZ potwierdzić po warunkach OSD 40 kW (min. 5×16 Cu) |
| **FO** | teren | Studnia/miejsce wejścia światłowodu operatora (kabel C307 — patrz ISP01) | teren | -1000; 12000 | RACK | — | — | — | — | — | — | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **BW** | teren | Brama wjazdowa przesuwna, napęd 230 V z fotokomórkami | teren | 3500; 11000 | RG | impuls RG/IO1.DO10; stan BW-S → IO1.DI04; FT → otwarcie przez RG | RG-Q40 | C312 | YKY 3×2,5 | RG | 27 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| ↳ | | | | | | | | C313 | U/UTP Cat.6 PE żel | RG | 27 | | | |
| **BW-S** | teren | Krańcówka stanu bramy (w napędzie BW) | teren | 3500; 11000 | RG | IO1.DI04 (C313 wspólny z BW) | — | — | — | — | — | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **FT-Z** | teren | Zasilacz furtki 12 V (zamek elektromagnetyczny) w słupku | teren | 9000; 11500 | RG | zwolnienie zamka: przekaźnik FT (PoE) lub RG/IO1.DO11 | RG-Q41 | C310 | YKY 3×1,5 | RG | 34 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| ↳ | | | | | | | | C434 | U/UTP Cat.6 PE żel | BW | 8 | | | |
| **LIST** | teren | Styk wrzutnika listów (SATEL Z46) | teren | 9500; 11500 | SATEL | SATEL Z46 | — | C311 | U/UTP Cat.6 PE żel | SATEL | 36 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **SZ** | teren | Sonda poziomu szamba 4–20 mA / 0–10 V (przetwornik 24 V) | teren | 21000; 3000 | RG | IO1.DI06 (próg 80 %) + AI przez GW-RG | — | C314 | U/UTP Cat.6 PE żel | RG | 38 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **SZ-R** | teren | Rezerwa przyszłej pompowni: kabel w skrzynce IP65 | teren | 21000; 2500 | RG | — | RG-Q11 | C315 | YKY 3×2,5 | RG | 38 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **DZ-P** | teren | Pompa zatapialna w zbiorniku deszczówki, 230 V | teren | -4000; -16000 | RG | zezwolenie RG/IO3.DO10; suchobieg sprzętowo (pływak w pompie) | RG-Q10 | C316 | YKY 3×2,5 | RG | 21 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **DZ-S** | teren | Pływak poziomu deszczówki (NO, 24 V) | teren | -4000; -16000 | RG | IO1.DI07 (minimum → DOL) | — | C317 | U/UTP Cat.6 PE żel | RG | 21 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **NAW** | teren | Studzienka zaworów nawadniania 8 sekcji 24 V AC | teren | -3000; -19000 | RG | RG/IO3.DO01–DO08 (przez TR-NAW 24 V AC) | RG-Q18 | C318 | YKY 12×1,5 | RG | 23 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **GRUNT** | teren | Czujnik opadu/wilgotności gruntu (styk NC) | teren | -3000; -21000 | RG | IO1.DI08 (blokada nawadniania sprzętowo w ESPHome RG) | — | C319 | U/UTP Cat.6 PE żel | RG | 25 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **ROB** | teren | Stacja robota koszącego, gniazdo IP55 w skrzynce | teren | -2000; -22000 | RG | — | RG-Q09 | C321 | YKY 3×2,5 | RG | 25 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **OG1** | teren | Oświetlenie podjazdu/dojścia: 6 słupków LED 230 V IP65 (pętla) | teren | 1500; 3000 | RG | IO1.DO03 (zmierzch z WS01 + harmonogram lokalny) | RG-Q42 | C322 | YKY 3×2,5 | RG | 16 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **OG2** | teren | Oświetlenie rabat/tarasu: 8 opraw LED IP67 230 V | teren | 7500; -16000 | RG | IO1.DO05 | RG-Q12 | C323 | YKY 3×2,5 | RG | 22 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **OG3** | teren | Iluminacja drzew: 6 reflektorów IP67 230 V | teren | 12000; -24000 | RG | IO1.DO06 | RG-Q12 | C324 | YKY 3×2,5 | RG | 37 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **EL** | teren | Kinkiety elewacji 6 szt. IP54 230 V (wejście, garaż, taras, ogród) | teren | 10500; 300 | RG | IO1.DO04 | RG-Q42 | C325 | YKY 3×1,5 | RG | 23 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **ŚW1** | teren | Gniazdo świąteczne frontowe IP55 h 250 cm (pod okapem) | teren | 9000; 300 | RG | IO1.DO07 | RG-Q13 | C326 | YKY 3×2,5 | RG | 21 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **ŚW2** | teren | Gniazdo świąteczne ogrodowe IP55 w słupku | teren | 14000; -21000 | RG | IO1.DO07 | RG-Q13 | C327 | YKY 3×2,5 | RG | 36 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |
| **UZIOM** | teren | Uziom fundamentowy otokowy FeZn 30×4 + 4 złącza kontrolne | teren | 0; 0 | GSU | — | — | C333 | FeZn Ø10 / LgY 25 | GSU | 13 | — | zmiana | Rezystancja ≤ 10 Ω; połączenie z LPS wg PN-EN 62305 |
| **DOL** | teren | Elektrozawór dolewki wody do deszczówki 24 V AC (NC) w 1.14 | teren | 3160; -7980 | RG | IO3.DO09 | RG-Q18 | C334 | YDYp 3×1,5 | RG | 8 | — | zmiana | Położenie robocze wg E01; wytyczyć na Z01 przed wykopem |

### 3.12 E-DACH

Urządzenia dachowe, PV, LPS.

| ID | Pom. | Opis | h [cm] | X; Y [mm] | Rozdz. | Sterowanie / adres | Obwód | Kabel | Typ | Od | L [m] | Gr. LED | Status | Uwagi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **WS01** | dach | Stacja pogodowa RS-485 (wiatr, deszcz, T, RH, lux) na maszcie h ≥ 1,5 m nad kalenicą, w strefie ochronnej LPS | dach | 8000; -9000 | R-AUT | GW-RA (Modbus RTU, 24 V z PS24-RA) | — | C329 | U/UTP Cat.6 PE żel | R-AUT | 23 | — | zmiana | — |
| **WS02** | dach | Anemometr progowy + czujnik deszczu z wyjściem przekaźnikowym NO (niezależny od WS01) | dach | 8000; -9000 | R-AUT | WIATR → R-AUT IO2.DI05 i RPral/IO3.DI09 (C436) | — | C435 | U/UTP Cat.6 PE żel | R-AUT | 23 | — | nowy | — |
| ↳ | | | | | | | | C436 | U/UTP Cat.6 | R-AUT | 23 | | | |
| **ANT2** | dach | Router LTE/5G zewnętrzny PoE na maszcie (rezerwa WAN, failover) | dach | 8000; -9000 | RACK | SW-A PoE + SPD-ETH; VLAN WAN2 | — | C330 | U/UTP Cat.6 PE żel | RACK | 22 | — | zmiana | — |
| **RS-D2** | dach | Kabel grzejny rynien/wpustów dachu garażu 30 W/m, ≈ 20 m | dach | 4000; -500 | RG | IO1.DO08 (T < +3 °C i opad z WS01; termostat oblodzeniowy sprzętowo) | RG-Q17 | C331 | YDYp 3×1,5 | RG | 24 | — | zmiana | — |
| **PV-DC** | dach | Pole PV 12–15 kWp, 3 łańcuchy (D1 S/E/W), H1Z2Z2-K 6 mm², przepust dachowy, SPD DC przy falowniku | dach | 10000; -8000 | W10 | — | — | C332 | H1Z2Z2-K 2×(1×6) / łańcuch | W10 | 24 | — | zmiana | Odstęp separacyjny s od LPS; oznakowanie PSP; wyłącznik ppoż. DC zgodnie z uzgodnieniem rzeczoznawcy |
| **LPS** | dach | Instalacja odgromowa klasy III: zwody na kalenicy, 6 przewodów odprowadzających, złącza kontrolne h 50 cm | dach | 9000; -9000 | GSU | — | — | — | — | — | — | — | nowy | Projekt LPS wg PN-EN 62305-3; SPD T1+T2 w RG; SPD-ETH na kablach zewnętrznych |

---

## 4. ZESTAWIENIA

### 4.1 Zestawienie kabli

Długość szacowana z rzutu: 1,15 × odległość prostokątna + zapasy pionowe (sufit 3 m, ściana 2,5 m, posadzka 2 m, mebel 3 m, zewnątrz 4 m); między kondygnacjami przez PION + 3,5 m; dach + 9 m. Przed zamówieniem doliczyć 10 % zapasu (kolumna „Zamówić”).

| Kabel | Typ | Od | Do | Pom. | L [m] | Obwód |
|---|---|---|---|---|---|---|
| C001 | YDYp 3×1,5 | RPral | K1 | 1.01 | 8 | RPral-Q01 |
| C002 | YDYp 3×2,5 (24 V DC) | RPral | K2 | 1.01 | 7 | RPral-Q02 |
| C003 | YDYp 3×1,5 | RPral | K3 | 1.01 | 11 | RPral-Q01 |
| C004 | U/UTP Cat.6 | RPral | MW1 | 1.01 | 6 | — (SELV 24 V z PS24) |
| C005 | U/UTP Cat.6 | RPral | KL1 | 1.01 | 7 | — (SELV 24 V z PS24) |
| C006 | YDYp 3×2,5 | RPral | GN1 | 1.01 | 5 | RPral-Q04 |
| C007 | YDYp 3×1,5 | RPral | K4a | 1.02 | 6 | RPral-Q01 |
| C008 | YDYp 3×1,5 | K4b | K4c | 1.02 | 3 | RPral-Q01 |
| C011 | U/UTP Cat.6 | RPral | KL2 | 1.02 | 8 | — (SELV 24 V z PS24) |
| C012 | YDYp 3×2,5 | RPral | GN2 | 1.02 | 3 | RPral-Q04 |
| C013 | YDYp 3×1,5 | RPral | Pr1b | 1.03 | 5 | RPral-Q01 |
| C014 | U/UTP Cat.6 | RPral | CZ1 | 1.03 | 6 | — (SELV 24 V z PS24) |
| C016 | YDYp 3×2,5 | RPral | GN3 | 1.03 | 6 | RPral-Q05 |
| C017 | YDYp 3×2,5 | RPral | GN4 | 1.03 | 6 | RPral-Q06 |
| C018 | YDYp 3×2,5 | RPral | GN5 | 1.03 | 4 | RPral-Q07 |
| C019 | YDYp 3×2,5 | RPral | GN6 | 1.03 | 7 | RPral-Q07 |
| C020 | YDY 5×6 | RG | RPral | 1.03 | 18 | RG-Q33 |
| C021 | U/UTP Cat.6 | RACK | UP-RPral | 1.03 | 17 | — |
| C022 | U/UTP Cat.6 | RACK | UP-RPral | 1.03 | 17 | — |
| C023 | YDYp 3×1,5 | RPral | G1 | 1.04 | 10 | RPral-Q01 |
| C024 | YDYp 3×1,5 | RPral | G2 | 1.04 | 10 | RPral-Q01 |
| C025 | U/UTP Cat.6 | RPral | KL3 | 1.04 | 7 | — (SELV 24 V z PS24) |
| C026 | YDYp 3×2,5 | RPral | GN7 | 1.04 | 13 | RPral-Q08 |
| C027 | YDYp 3×2,5 | RPral | GN8 | 1.04 | 11 | RPral-Q08 |
| C028 | U/UTP Cat.6 | RPral | KL4 | 1.04 | 11 | — (SELV 24 V z PS24) |
| C029 | YDYp 4×1,5 | RPral | N1 | 1.04 | 13 | RPral-Q09 |
| C030 | YDYp 4×1,5 | RPral | N2 | 1.04 | 12 | RPral-Q09 |
| C031 | YDYp 3×1,5 | RPral | Ł1 | 1.05 | 9 | RPral-Q03 |
| C033 | YDYp 3×2,5 (24 V DC) | RPral | Ł3 | 1.05 | 10 | RPral-Q02 |
| C034 | U/UTP Cat.6 | RPral | MW3 | 1.05 | 8 | — (SELV 24 V z PS24) |
| C035 | YDYp 3×2,5 | RPral | GN9 | 1.05 | 7 | RPral-Q10 |
| C037 | YDYp 3×1,5 | RPral | PN1 | 1.05 | 8 | RPral-Q03 |
| C038 | U/UTP Cat.6 | RACK | PN1 | 1.05 | 21 | RPral-Q03 |
| C039 | YTKSY 2×2×0,8 | LS02 | TS05 | 1.05 | 10 | — (24 V z LS) |
| C040 | U/UTP Cat.6 | RPral | KL5 | 1.05 | 8 | — (SELV 24 V z PS24) |
| C041 | YDYp 3×1,5 | RPral | Ga1 | 1.06 | 11 | RPral-Q03 |
| C042 | YDYp 2×1,5 (24 V lokalnie) | Ga1 | Ga2 | 1.06 | 3 | RPral-Q03 |
| C043 | U/UTP Cat.6 | RPral | CZ2 | 1.06 | 12 | — (SELV 24 V z PS24) |
| C044 | YDYp 3×1,5 | RPral | SM1 | 1.07 | 14 | RPral-Q03 |
| C045 | YDYp 3×1,5 | RPral | SM2 | 1.07 | 15 | RPral-Q03 |
| C046 | YDYp 3×1,5 | RPral | SM3 | 1.07 | 18 | RPral-Q03 |
| C047 | YDYp 3×2,5 (24 V DC) | RPral | SM4 | 1.07 | 15 | RPral-Q02 |
| C048 | YDYp 3×2,5 | RPral | GN10 | 1.07 | 16 | RPral-Q11 |
| C049 | U/UTP Cat.6 | RPral | KL6 | 1.07 | 15 | — (SELV 24 V z PS24) |
| C050 | YDYp 3×2,5 | RPral | GN11 | 1.07 | 18 | RPral-Q11 |
| C051 | U/UTP Cat.6 | RPral | KL7 | 1.07 | 19 | — (SELV 24 V z PS24) |
| C052 | YDYp 3×2,5 | RPral | GN12 | 1.07 | 12 | RPral-Q12 |
| C053 | YDYp 3×1,5 | RPral | PN2 | 1.07 | 10 | RPral-Q03 |
| C054 | U/UTP Cat.6 | RACK | PN2 | 1.07 | 22 | RPral-Q03 |
| C055 | YTKSY 2×2×0,8 | LS02 | TS06 | 1.07 | 11 | — (24 V z LS) |
| C056 | U/UTP Cat.6 | RPral | KL8 | 1.07 | 8 | — (SELV 24 V z PS24) |
| C057 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | AC-Z | W2 | 1.07 | 6 | z AC-Z |
| C058 | YDYp 4×1,5 | RPral | N3 | 1.07 | 18 | RPral-Q09 |
| C059 | YDYp 4×1,5 | RPral | N4 | 1.07 | 16 | RPral-Q09 |
| C060 | YDYp 3×1,5 | RPral | WC1 | 1.08 | 6 | RPral-Q03 |
| C061 | YDYp 3×2,5 (24 V DC) | RPral | WC2 | 1.08 | 8 | RPral-Q02 |
| C062 | U/UTP Cat.6 | RPral | MW4 | 1.08 | 6 | — (SELV 24 V z PS24) |
| C063 | U/UTP Cat.6 | RPral | KL9 | 1.08 | 5 | — (SELV 24 V z PS24) |
| C064 | YDYp 3×2,5 | RPral | GN13 | 1.08 | 8 | RPral-Q13 |
| C065 | YDYp 3×1,5 | R-AUT | S1a | 1.09 | 21 | RA-Q01 |
| C066 | YDYp 3×1,5 | S1a | S1b | 1.09 | 5 | RA-Q01 |
| C067 | YDYp 3×1,5 | R-AUT | S2 | 1.09 | 25 | RA-Q01 |
| C068 | YDYp 3×2,5 (24 V DC z LZ-S) | LZ-S | S3 | 1.09 | 6 | RA-Q01 |
| C069 | YDYp 3×2,5 | R-AUT | GN14 | 1.09 | 25 | RA-Q04 |
| C070 | YDYp 3×2,5 | GN14 | GN15 | 1.09 | 2 | RA-Q04 |
| C071 | YDYp 3×2,5 | R-AUT | GN16 | 1.09 | 19 | RA-Q05 |
| C072 | YDYp 3×1,5 | R-AUT | PN3 | 1.09 | 24 | RA-Q01 |
| C073 | U/UTP Cat.6 | RACK | PN3 | 1.09 | 23 | RA-Q01 |
| C074 | YTKSY 2×2×0,8 | LS01 | TS08 | 1.09 | 24 | — (24 V z LS) |
| C075 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | AC-Z | W3 | 1.10 | 10 | z AC-Z |
| C076 | YDYp 4×1,5 | R-AUT | N5 | 1.09 | 28 | RA-Q06 |
| C077 | YDYp 4×1,5 | R-AUT | N6 | 1.09 | 25 | RA-Q06 |
| C078 | YDYp 3×1,5 | R-AUT | J1 | 1.10 | 16 | RA-Q01 |
| C079 | YDYp 3×2,5 (24 V DC z LZ-J) | LZ-J | J2 | 1.10 | 3 | RA-Q01 |
| C080 | U/UTP Cat.6 | R-AUT | MW5 | 1.10 | 17 | — (SELV 24 V z PS24) |
| C081 | YDYp 3×2,5 | R-AUT | GN17 | 1.10 | 11 | RA-Q05 |
| C082 | U/UTP Cat.6 | R-AUT | KL10 | 1.10 | 18 | — (SELV 24 V z PS24) |
| C083 | U/UTP Cat.6 | R-AUT | KL11 | 1.10 | 18 | — (SELV 24 V z PS24) |
| C084 | U/UTP Cat.6 | RACK | HA1 | 1.10 | 17 | RA-Q01 |
| C085 | YDYp 4×1,5 | R-AUT | N7 | 1.10 | 19 | RA-Q06 |
| C086 | YDYp 4×1,5 | R-AUT | N8 | 1.10 | 15 | RA-Q06 |
| C087 | YDYp 3×1,5 | R-AUT | Ku1c | 1.11 | 9 | RA-Q02 |
| C088 | YDYp 3×1,5 | R-AUT | Ku2 | 1.11 | 13 | RA-Q02 |
| C089 | YDYp 3×2,5 (24 V DC) | R-AUT | Ku3 | 1.11 | 15 | RA-Q03 |
| C090 | YDYp 3×2,5 | R-AUT | GN18 | 1.11 | 9 | RA-Q07 |
| C091 | YDYp 3×2,5 | R-AUT | GN19 | 1.11 | 8 | RA-Q23 |
| C092 | YDYp 3×2,5 | R-AUT | GN20 | 1.11 | 9 | RA-Q25 |
| C093 | YDYp 5×4 | R-AUT | W4 | 1.11 | 11 | RA-Q21 |
| C094 | YDYp 3×2,5 | R-AUT | GN21 | 1.11 | 11 | RA-Q22 |
| C095 | YDYp 3×1,5 | R-AUT | GN22 | 1.11 | 10 | RA-Q25 |
| C096 | YDYp 3×2,5 | R-AUT | GN23 | 1.11 | 10 | RA-Q09 |
| C097 | YDYp 3×2,5 | R-AUT | GN24 | 1.11 | 7 | RA-Q24 |
| C098 | YDYp 3×2,5 | R-AUT | GN25 | 1.11 | 14 | RA-Q24 |
| C099 | YDYp 3×1,5 | R-AUT | PN4 | 1.11 | 10 | RA-Q02 |
| C100 | U/UTP Cat.6 | RACK | PN4 | 1.11 | 9 | RA-Q02 |
| C101 | YTKSY 2×2×0,8 | LS01 | TS10 | 1.11 | 10 | — (24 V z LS) |
| C102 | YDYp 3×1,5 | R-AUT | Śl1 | 1.12 | 13 | RA-Q02 |
| C103 | YDYp 3×1,5 | R-AUT | Śl2 | 1.12 | 11 | RA-Q02 |
| C104 | U/UTP Cat.6 | R-AUT | CZ3 | 1.12 | 13 | — (SELV 24 V z PS24) |
| C105 | U/UTP Cat.6 | RG | KL12 | 1.12 | 11 | — (SELV 24 V z PS24) |
| C106 | YDYp 3×2,5 | R-AUT | GN26 | 1.12 | 13 | RA-Q28 |
| C107 | YDYp 3×1,5 | R-AUT | Sp1 | 1.13 | 8 | RA-Q02 |
| C108 | YDYp 3×1,5 | R-AUT | Sp2a | 1.13 | 10 | RA-Q02 |
| C109 | U/UTP Cat.6 | R-AUT | CZ4 | 1.13 | 9 | — (SELV 24 V z PS24) |
| C110 | YDYp 3×2,5 | R-AUT | GN27 | 1.13 | 6 | RA-Q08 |
| C111 | YDYp 3×2,5 | R-AUT | GN28 | 1.13 | 10 | RA-Q26 |
| C112 | YDYp 3×2,5 | R-AUT | GN29 | 1.13 | 10 | RA-Q27 |
| C113 | YDYp 3×1,5 | R-AUT | PG1 | 1.14 | 5 | RA-Q02 |
| C114 | U/UTP Cat.6 | R-AUT | CZ5 | 1.14 | 5 | — (SELV 24 V z PS24) |
| C116 | YDY 5×4 | RG | W5 | 1.14 | 6 | RG-Q31 |
| C117 | YDY 5×2,5 | RG | W6 | 1.14 | 7 | RG-Q05 |
| C118 | YDYp 3×2,5 | R-AUT | GN30 | 1.14 | 5 | RA-Q11 |
| C119 | YDYp 3×2,5 | R-AUT | GN31 | 1.14 | 5 | RA-Q11 |
| C120 | YTKSY 3×2×0,8 | SATEL | W7 | 1.14 | 4 | SATEL-OUT1 (bateria SATEL) |
| C121 | YDYp 3×2,5 | R-AUT | GN32 | 1.14 | 5 | RA-Q12 |
| C122 | YDYp 3×1,5 | RG | Gr1a | 1.15 | 9 | RG-Q38 |
| C123 | YDYp 3×1,5 | Gr1a | Gr1b | 1.15 | 5 | RG-Q38 |
| C124 | YDYp 3×1,5 | RG | Gr2a | 1.15 | 6 | RG-Q38 |
| C125 | YDYp 3×1,5 | Gr2a | Gr2b | 1.15 | 5 | RG-Q38 |
| C126 | U/UTP Cat.6 | RG | KL13 | 1.15 | 11 | — (SELV 24 V z PS24) |
| C127 | YDY 5×6 | RG | W8 | 1.15 | 6 | RG-Q03 |
| C128 | Peszel Ø50 + pilot (kabel 5×6 w przyszłości) | RG | W9 | 1.15 | 13 | RG-Q04 (rezerwa, bez aparatu) |
| C129 | YDY 5×10 | RG | W10 | 1.15 | 4 | RG-Q19 / RG-Q22 |
| C130 | YDY 5×10 | RG | W10 | 1.15 | 4 | RG-Q19 / RG-Q22 |
| C131 | LgY 16 | GSU | W10 | 1.15 | 4 | RG-Q19 / RG-Q22 |
| C132 | U/UTP Cat.6 | RG | W10 | 1.15 | 4 | RG-Q19 / RG-Q22 |
| C133 | YDYp 3×2,5 | RG | W11 | 1.15 | 10 | RG-Q39 |
| C134 | YDYp 5×2,5 | RG | W12 | 1.15 | 5 | RG-Q15 |
| C135 | YDYp 3×2,5 | RG | GN33 | 1.15 | 4 | RG-Q16 |
| C136 | YDYp 3×2,5 | GN33 | GN34 | 1.15 | 13 | RG-Q16 |
| C137 | YDYp 3×1,5 | RP1 | K6a | 2.01 | 9 | RP1-Q01 |
| C138 | YDYp 3×1,5 | K6b | K6c | 2.01 | 3 | RP1-Q01 |
| C141 | U/UTP Cat.6 | RP1 | KL14 | 2.07 | 6 | — (SELV 24 V z PS24) |
| C142 | U/UTP Cat.6 | RP1 | KL15 | 2.01 | 10 | — (SELV 24 V z PS24) |
| C143 | YDYp 3×2,5 | RP1 | GN35 | 2.01 | 7 | RP1-Q04 |
| C144 | YDYp 3×1,5 | RP1 | P02.1 | 2.02 | 11 | RP1-Q01 |
| C145 | YDYp 3×1,5 | RP1 | P2 | 2.02 | 10 | RP1-Q01 |
| C146 | YDYp 3×2,5 | RP1 | GN36 | 2.02 | 14 | RP1-Q05 |
| C147 | YDYp 3×2,5 | RP1 | GN37 | 2.02 | 9 | RP1-Q05 |
| C148 | U/UTP Cat.6 | RP1 | KL16 | 2.02 | 9 | — (SELV 24 V z PS24) |
| C149 | U/UTP Cat.6 | RP1 | KL17 | 2.02 | 9 | — (SELV 24 V z PS24) |
| C150 | YDYp 3×1,5 | RP1 | ŁP2.03.02 | 2.03 | 12 | RP1-Q01 |
| C152 | YDYp 3×2,5 (24 V DC) | RP1 | ŁP2.03.05 | 2.03 | 11 | RP1-Q02 |
| C153 | YDYp 3×1,5 | RP1 | Sa1 | 2.03 | 7 | RP1-Q01 |
| C154 | U/UTP Cat.6 | RP1 | MW7 | 2.03 | 10 | — (SELV 24 V z PS24) |
| C155 | YDYp 3×2,5 | RP1 | GN38 | 2.03 | 8 | RP1-Q06 |
| C159 | YTKSY 2×2×0,8 | LS03 | TS13 | 2.03 | 9 | — (24 V z LS) |
| C160 | U/UTP Cat.6 | RP1 | KL18 | 2.03 | 10 | — (SELV 24 V z PS24) |
| C161 | YDYp 3×2,5 | RP1 | W14 | 2.03 | 8 | RP1-Q13 |
| C162 | YDY 5×4; w kabinie SiHF 5×4 | RP1 | W15 | 2.03 | 7 | RP1-Q21 |
| C163 | Peszel Ø32 + przewód producenta | W15 | W16 | 2.03 | 3 | RP1-Q21 |
| C164 | YDYp 3×1,5 | RP1 | P3 | 2.04 | 15 | RP1-Q03 |
| C165 | YDYp 3×1,5 | RP1 | P4 | 2.04 | 13 | RP1-Q03 |
| C166 | YDYp 3×2,5 | RP1 | GN39 | 2.04 | 19 | RP1-Q07 |
| C167 | YDYp 3×2,5 | RP1 | GN40 | 2.04 | 13 | RP1-Q07 |
| C168 | U/UTP Cat.6 | RP1 | KL19 | 2.04 | 13 | — (SELV 24 V z PS24) |
| C169 | U/UTP Cat.6 | RP1 | KL20 | 2.04 | 12 | — (SELV 24 V z PS24) |
| C170 | YDYp 3×1,5 | RP1 | P5 | 2.05 | 14 | RP1-Q03 |
| C171 | YDYp 3×1,5 | RP1 | P6 | 2.05 | 15 | RP1-Q03 |
| C172 | YDYp 3×2,5 | RP1 | GN41 | 2.05 | 14 | RP1-Q08 |
| C173 | YDYp 3×2,5 | RP1 | GN42 | 2.05 | 9 | RP1-Q08 |
| C174 | U/UTP Cat.6 | RP1 | KL21 | 2.05 | 9 | — (SELV 24 V z PS24) |
| C175 | U/UTP Cat.6 | RP1 | KL22 | 2.05 | 10 | — (SELV 24 V z PS24) |
| C176 | YDYp 3×1,5 | RP1 | Si1a | 2.06 | 12 | RP1-Q03 |
| C177 | YDYp 3×1,5 | Si1a | Si1b | 2.06 | 5 | RP1-Q03 |
| C178 | YDYp 3×2,5 (24 V DC) | RP1 | Si2a | 2.06 | 13 | RP1-Q02 |
| C179 | YDYp 3×2,5 | RP1 | GN43 | 2.06 | 15 | RP1-Q14 |
| C180 | YDYp 3×2,5 | RP1 | GN44 | 2.06 | 15 | RP1-Q09 |
| C181 | YDYp 3×2,5 | RP1 | GN45 | 2.06 | 6 | RP1-Q09 |
| C182 | U/UTP Cat.6 | RP1 | KL23 | 2.06 | 7 | — (SELV 24 V z PS24) |
| C183 | H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | AC-Z | W17 | 2.06 | 8 | z AC-Z |
| C184 | YDYp 2×1,5 w peszlu | W18 | W18 | 2.07 | 3 | RP1-Q03 |
| C185 | YDYp 3×1,5 | RP1 | PG2b | 2.07 | 6 | RP1-Q03 |
| C186 | U/UTP Cat.6 | RP1 | CZ6 | 2.07 | 7 | — (SELV 24 V z PS24) |
| C188 | YDY 5×10 | RG | RP1 | 2.07 | 20 | RG-Q34 / RG-Q02 |
| C189 | U/UTP Cat.6 | RACK | UP-RP1 | 2.07 | 18 | — |
| C190 | YTKSY 2×2×0,8 | RG | ZRZUT-RP1 | 2.07 | 20 | — |
| C191 | YDYp 3×2,5 | RP1 | GN46 | 2.07 | 9 | RP1-Q10 |
| C192 | YDYp 3×2,5 | RP1 | GN47 | 2.07 | 5 | RP1-Q04 |
| C193 | YDYp 3×1,5 | RP1 | W18 | 2.07 | 5 | RP1-Q03 |
| C194 | YKY 5×2,5 | RG | W19 | 1.10 | 19 | RG-Q07 |
| C195 | YKY 3×2,5 | RG | GN48 | 1.10 | 21 | RG-Q08 |
| C196 | YDYp 3×2,5 | RG | W20 | 1.14 | 3 | RG-Q35 |
| C197 | YDYp 3×2,5 | RP1 | GN49 | 2.07 | 5 | RP1-Q04 |
| C198 | U/UTP Cat.6 | RACK | AP01 | 1.10 | 17 | — |
| C199 | U/UTP Cat.6 | RACK | AP02 | 1.02 | 18 | — |
| C200 | U/UTP Cat.6 | RACK | AP03 | 2.01 | 18 | — |
| C201 | U/UTP Cat.6 PE żel | RACK | AP04 | 1.10 | 16 | — |
| C202 | U/UTP Cat.6 | RACK | ZB01 | 1.10 | 17 | — |
| C203 | U/UTP Cat.6 | RACK | LAN01 | 1.04 | 26 | — |
| C204 | U/UTP Cat.6 | RACK | LAN01 | 1.04 | 26 | — |
| C205 | U/UTP Cat.6 | RACK | LAN02 | 1.07 | 25 | — |
| C206 | U/UTP Cat.6 | RACK | LAN02 | 1.07 | 25 | — |
| C207 | Peszel Ø50 z pilotem | HD01 | HD01 | 1.07 | 3 | — |
| C208 | U/UTP Cat.6 | RACK | LAN03 | 1.09 | 24 | — |
| C209 | U/UTP Cat.6 | RACK | LAN03 | 1.09 | 24 | — |
| C210 | Peszel Ø50 z pilotem | HD02 | HD02 | 1.09 | 3 | — |
| C211 | U/UTP Cat.6 | RACK | LAN04 | 2.02 | 12 | — |
| C212 | U/UTP Cat.6 | RACK | LAN04 | 2.02 | 12 | — |
| C213 | U/UTP Cat.6 | RACK | LAN05 | 2.04 | 28 | — |
| C214 | U/UTP Cat.6 | RACK | LAN05 | 2.04 | 28 | — |
| C215 | U/UTP Cat.6 | RACK | LAN06 | 2.05 | 28 | — |
| C216 | U/UTP Cat.6 | RACK | LAN06 | 2.05 | 28 | — |
| C217 | U/UTP Cat.6 | RACK | LAN07 | 2.06 | 31 | — |
| C218 | U/UTP Cat.6 | RACK | LAN07 | 2.06 | 31 | — |
| C219 | Peszel Ø50 z pilotem | HD03 | HD03 | 2.06 | 3 | — |
| C220 | U/UTP Cat.6 PE żel | RACK | CAM01 | 1.15 | 13 | — |
| C221 | U/UTP Cat.6 PE żel | RACK | CAM02 | 1.04 | 29 | — |
| C222 | U/UTP Cat.6 PE żel | RACK | CAM03 | 1.05 | 24 | — |
| C223 | U/UTP Cat.6 PE żel | RACK | CAM04 | 1.07 | 33 | — |
| C224 | U/UTP Cat.6 PE żel | RACK | CAM05 | 1.09 | 22 | — |
| C225 | U/UTP Cat.6 PE żel | RACK | CAM06 | 1.14 | 4 | — |
| C226 | U/UTP Cat.6 | RACK | CAM07 | 1.15 | 20 | — |
| C227 | OFC 2×1,5 | AUDIO-1.14 | AU01 | 1.11 | 8 | — |
| C228 | OFC 2×1,5 | AUDIO-1.14 | AU02 | 1.11 | 11 | — |
| C229 | OFC 2×1,5 | AUDIO-1.14 | AU03 | 1.05 | 22 | — |
| C230 | OFC 2×1,5 | AUDIO-1.14 | AU04 | 1.10 | 15 | — |
| C231 | OFC 2×1,5 | AUDIO-1.14 | AU05 | 1.10 | 18 | — |
| C232 | OFC 2×1,5 | AUDIO-2.07 | AU06 | 2.03 | 11 | — |
| C233 | OFC 2×1,5 | AUDIO-2.07 | AU07 | 2.03 | 8 | — |
| C234 | OFC 2×1,5 | AUDIO-2.07 | AU08 | 2.06 | 11 | — |
| C235 | OFC 2×1,5 | AUDIO-2.07 | AU09 | 2.06 | 17 | — |
| C236 | YTKSY 2×2×0,5 | SATEL | KT01 | 1.01 | 17 | — (SATEL) |
| C237 | YTKSY 2×2×0,5 | SATEL | KT02 | 1.03 | 20 | — (SATEL) |
| C238 | YTKSY 2×2×0,5 | SATEL | KT03 | 1.04 | 24 | — (SATEL) |
| C239 | YTKSY 2×2×0,5 | SATEL | KT04 | 1.04 | 25 | — (SATEL) |
| C240 | YTKSY 2×2×0,5 | SATEL | KT05 | 1.05 | 23 | — (SATEL) |
| C241 | YTKSY 2×2×0,5 | SATEL | KT06 | 1.06 | 27 | — (SATEL) |
| C242 | YTKSY 2×2×0,5 | SATEL | KT07 | 1.07 | 30 | — (SATEL) |
| C243 | YTKSY 2×2×0,5 | SATEL | KT08 | 1.09 | 26 | — (SATEL) |
| C244 | YTKSY 2×2×0,5 | SATEL | KT09 | 1.10 | 16 | — (SATEL) |
| C245 | YTKSY 2×2×0,5 | SATEL | KT10 | 1.11 | 8 | — (SATEL) |
| C246 | YTKSY 2×2×0,5 | SATEL | KT11 | 1.11 | 13 | — (SATEL) |
| C247 | YTKSY 2×2×0,5 | SATEL | KT12 | 1.14 | 5 | — (SATEL) |
| C248 | YTKSY 2×2×0,5 | SATEL | KT13 | 1.15 | 9 | — (SATEL) |
| C249 | YTKSY 2×2×0,5 | SATEL | KT14 | 1.12 | 13 | — (SATEL) |
| C250 | YTKSY 2×2×0,5 | SATEL | KT15 | 2.02 | 11 | — (SATEL) |
| C251 | YTKSY 2×2×0,5 | SATEL | KT16 | 2.04 | 28 | — (SATEL) |
| C252 | YTKSY 2×2×0,5 | SATEL | KT17 | 2.05 | 28 | — (SATEL) |
| C253 | YTKSY 2×2×0,5 | SATEL | OKD01 | 2.03 | 21 | — (SATEL) |
| C254 | YTKSY 2×2×0,5 | SATEL | OKD02 | 2.03 | 23 | — (SATEL) |
| C256 | YTKSY 2×2×0,5 | SATEL | OKD04 | 2.06 | 31 | — (SATEL) |
| C257 | YTKSY 4×2×0,5 | SATEL | BR01 | 1.15 | 11 | — (SATEL) |
| C257 | YTKSY 4×2×0,5 | SATEL | BR02 | 1.15 | 17 | — (SATEL) |
| C258 | YTDY 6×0,5 | SATEL | PIR01 | 1.01 | 16 | — (SATEL) |
| C259 | YTDY 6×0,5 | SATEL | PIR02 | 1.02 | 20 | — (SATEL) |
| C260 | YTDY 6×0,5 | SATEL | PIR03 | 1.09 | 20 | — (SATEL) |
| C261 | YTDY 6×0,5 | SATEL | PIR04 | 1.10 | 16 | — (SATEL) |
| C262 | YTDY 6×0,5 | SATEL | PIR05 | 1.15 | 12 | — (SATEL) |
| C263 | YTDY 6×0,5 | SATEL | PIR06 | 2.01 | 13 | — (SATEL) |
| C264 | YTDY 6×0,5 | SATEL | DET01 | 1.15 | 10 | — (SATEL) |
| C265 | YTDY 6×0,5 | SATEL | DET02 | 1.14 | 4 | — (SATEL) |
| C266 | YTDY 6×0,5 | SATEL | DET03 | 1.13 | 8 | — (SATEL) |
| C267 | YTDY 6×0,5 | SATEL | DET04 | 1.11 | 10 | — (SATEL) |
| C268 | YTDY 6×0,5 | SATEL | DET05 | 2.01 | 17 | — (SATEL) |
| C269 | YTDY 6×0,5 | SATEL | DET06 | 1.09 | 22 | — (SATEL) |
| C270 | YTDY 6×0,5 | SATEL | ZA01 | 1.03 | 18 | — (SATEL) |
| C271 | YTDY 6×0,5 | SATEL | ZA02 | 1.05 | 22 | — (SATEL) |
| C272 | YTDY 6×0,5 | SATEL | ZA03 | 1.08 | 21 | — (SATEL) |
| C273 | YTDY 6×0,5 | SATEL | ZA04 | 1.10 | 11 | — (SATEL) |
| C274 | YTDY 6×0,5 | SATEL | ZA05 | 1.11 | 9 | — (SATEL) |
| C275 | YTDY 6×0,5 | SATEL | ZA06 | 1.14 | 6 | — (SATEL) |
| C276 | YTDY 6×0,5 | SATEL | ZA07 | 2.03 | 18 | — (SATEL) |
| C283 | U/UTP Cat.6 | RPral | TH01 | 1.03 | 6 | — |
| C284 | U/UTP Cat.6 | RPral | TH02 | 1.07 | 12 | — |
| C285 | U/UTP Cat.6 | R-AUT | TH03 | 1.09 | 23 | — |
| C286 | U/UTP Cat.6 | RP1 | TH04 | 2.06 | 9 | — |
| C287 | YTKSY 2×2×0,8 | LS03 | TS12 | 2.02 | 12 | — (24 V z LS) |
| C288 | YTKSY 2×2×0,8 | LS03 | TS14 | 2.04 | 12 | — (24 V z LS) |
| C289 | YTKSY 2×2×0,8 | LS03 | TS15 | 2.05 | 10 | — (24 V z LS) |
| C290 | YTKSY 2×2×0,8 | SATEL | MAN01 | 1.01 | 14 | — (SATEL) |
| C291 | YTKSY 2×2×0,8 | SATEL | MAN02 | 1.14 | 3 | — (SATEL) |
| C292 | U/UTP Cat.6 | SATEL | KD01 | 1.01 | 18 | — |
| C293 | YTKSY 5×2×0,8 | SATEL | KD02 | 1.01 | 16 | — (12 V z zasilacza buforowego SATEL) |
| C294 | YTDY 6×0,5 | SATEL | SY01 | 1.15 | 19 | — (SATEL) |
| C295 | YTDY 6×0,5 | SATEL | SY02 | 2.01 | 15 | — (SATEL) |
| C296 | SiHF 2×1,0 w peszlu stalowym | R-AUT | TK01 | 1.09 | 22 | — (24 V PS24-RA) |
| C297 | YDYp 3×1,5 | R-AUT | LS01 | 1.14 | 3 | RA-Q10 |
| C298 | YDYp 3×1,5 | RPral | LS02 | 1.03 | 3 | RPral-Q15 |
| C299 | YDYp 3×1,5 | RP1 | LS03 | 2.07 | 5 | RP1-Q12 |
| C300 | U/UTP Cat.6 | R-AUT | HV01 | 1.14 | 6 | — |
| C301 | U/UTP Cat.6 | RP1 | HV02 | 2.07 | 8 | — |
| C302 | U/UTP Cat.6 | RACK | W8 | 1.15 | 8 | RG-Q03 |
| C303 | U/UTP Cat.6 | RACK | W9 | 1.15 | 16 | RG-Q04 (rezerwa, bez aparatu) |
| C304 | U/UTP Cat.6 | RACK | W10 | 1.15 | 7 | RG-Q19 / RG-Q22 |
| C305 | U/UTP Cat.6 | RACK | SAT01 | 1.14 | 4 | — (SATEL) |
| C307 | HDPE Ø40 z pilotem / światłowód | RACK | ISP01 | 1.14 | 3 | — |
| C308 | YKY 5×16 w rurze Ø110 | RG | ZK | teren | 28 | WLZ |
| C309 | U/UTP Cat.6 PE żel | RACK | FT | teren | 37 | — |
| C310 | YKY 3×1,5 | RG | FT-Z | teren | 34 | RG-Q41 |
| C311 | U/UTP Cat.6 PE żel | SATEL | LIST | teren | 36 | — |
| C312 | YKY 3×2,5 | RG | BW | teren | 27 | RG-Q40 |
| C313 | U/UTP Cat.6 PE żel | RG | BW | teren | 27 | RG-Q40 |
| C314 | U/UTP Cat.6 PE żel | RG | SZ | teren | 38 | — |
| C315 | YKY 3×2,5 | RG | SZ-R | teren | 38 | RG-Q11 |
| C316 | YKY 3×2,5 | RG | DZ-P | teren | 21 | RG-Q10 |
| C317 | U/UTP Cat.6 PE żel | RG | DZ-S | teren | 21 | — |
| C318 | YKY 12×1,5 | RG | NAW | teren | 23 | RG-Q18 |
| C319 | U/UTP Cat.6 PE żel | RG | GRUNT | teren | 25 | — |
| C320 | YKY 5×4 | RG | JAC | teren | 33 | RG-Q06 |
| C321 | YKY 3×2,5 | RG | ROB | teren | 25 | RG-Q09 |
| C322 | YKY 3×2,5 | RG | OG1 | teren | 16 | RG-Q42 |
| C323 | YKY 3×2,5 | RG | OG2 | teren | 22 | RG-Q12 |
| C324 | YKY 3×2,5 | RG | OG3 | teren | 37 | RG-Q12 |
| C325 | YKY 3×1,5 | RG | EL | teren | 23 | RG-Q42 |
| C326 | YKY 3×2,5 | RG | ŚW1 | teren | 21 | RG-Q13 |
| C327 | YKY 3×2,5 | RG | ŚW2 | teren | 36 | RG-Q13 |
| C328 | YKY 3×2,5 | RPral | AC-Z | elew. E | 14 | RPral-Q14 |
| C329 | U/UTP Cat.6 PE żel | R-AUT | WS01 | dach | 23 | — |
| C330 | U/UTP Cat.6 PE żel | RACK | ANT2 | dach | 22 | — |
| C331 | YDYp 3×1,5 | RG | RS-D2 | dach | 24 | RG-Q17 |
| C332 | H1Z2Z2-K 2×(1×6) / łańcuch | W10 | PV-DC | dach | 24 | — |
| C333 | FeZn Ø10 / LgY 25 | GSU | UZIOM | teren | 13 | — |
| C334 | YDYp 3×1,5 | RG | DOL | teren | 8 | RG-Q18 |
| C335 | YDYp 3×2,5 | R-AUT | PC-AUT | 1.14 | 6 | RA-Q10 |
| C336 | YTKSY 2×2×0,8 | RP1 | W16 | 2.03 | 9 | RP1-Q21 |
| C341 | YDYp 3×1,5 | RG | SAT-AC | 1.14 | 4 | RG-Q36 |
| C342 | YTKSY 3×2×0,8 | RG | W10 | 1.15 | 4 | RG-Q19 / RG-Q22 |
| C343 | YDYp 3×1,5 | RPral | Ł2 | 1.05 | 8 | RPral-Q03 |
| C344 | YDYp 3×1,5 | Ku1b | Ku1a | 1.11 | 3 | RA-Q02 |
| C345 | YDYp 3×1,5 | Ku1c | Ku1b | 1.11 | 2 | RA-Q02 |
| C346 | YDYp 3×1,5 | K4a | K4b | 1.02 | 3 | RPral-Q01 |
| C347 | YDYp 2×1,5 (24 V DC z LZ-S) | LZ-S | S4 | 1.09 | 6 | RA-Q01 |
| C348 | YDYp 2×1,5 (24 V lokalnie) | Sp2a | Sp2b | 1.13 | 3 | RA-Q02 |
| C349 | YDYp 3×1,5 | RPral | KN-P1 | 1.01 | 7 | RPral-Q01 |
| C350 | YDYp 3×2,5 (24 V DC) | R-AUT | J3 | 1.10 | 19 | RA-Q03 |
| C351 | YDYp 3×1,5 | RPral | SM5 | 1.07 | 7 | RPral-Q03 |
| C352 | YDYp 3×1,5 | RPral | KN-P2 | 1.02 | 5 | RPral-Q01 |
| C353 | YDYp 3×1,5 | Pr1b | Pr1a | 1.03 | 3 | RPral-Q01 |
| C354 | YDYp 3×1,5 | RPral | Ga3 | 1.06 | 13 | RPral-Q03 |
| C355 | YDYp 3×2,5 (24 V DC) | RP1 | P2.02.2 | 2.02 | 16 | RP1-Q02 |
| C356 | YDYp 3×2,5 (24 V DC) | RP1 | P2.04.2 | 2.04 | 16 | RP1-Q02 |
| C357 | YDYp 2×2,5 (24 V, mostek) | Si2a | Si2b | 2.06 | 3 | RP1-Q02 |
| C358 | YDYp 2×2,5 (24 V, mostek) | Si2a | Si2c | 2.06 | 10 | RP1-Q02 |
| C359 | YDYp 3×1,5 | PG2b | PG2a | 2.07 | 3 | RP1-Q03 |
| C360 | YDYp 3×1,5 | PG2b | PG2c | 2.07 | 3 | RP1-Q03 |
| C361 | YDYp 3×1,5 | RP1 | ŁP2.03.04 | 2.03 | 10 | RP1-Q01 |
| C362 | YDYp 3×1,5 | ŁP2.03.02 | ŁP2.03.03 | 2.03 | 3 | RP1-Q01 |
| C363 | YDYp 3×1,5 | ŁP2.03.03 | ŁP2.03.01 | 2.03 | 5 | RP1-Q01 |
| C364 | YDYp 3×1,5 | RP1 | ŁP2.03.06 | 2.03 | 11 | RP1-Q01 |
| C365 | YDYp 3×1,5 | K6a | K6b | 2.01 | 8 | RP1-Q01 |
| C366 | YDYp 3×1,5 | RP1 | KN1a | 2.01 | 9 | RP1-Q01 |
| C367 | YDYp 3×1,5 | RP1 | KN2a | 2.01 | 10 | RP1-Q01 |
| C368 | YDYp 3×1,5 | KN1a | KN1b | 2.01 | 5 | RP1-Q01 |
| C369 | YDYp 3×1,5 | KN2a | KN2b | 2.01 | 6 | RP1-Q01 |
| C370 | YDYp 3×2,5 | RPral | GN50 | 1.05 | 9 | RPral-Q10 |
| C371 | YDYp 3×2,5 | GN53 | GN51 | 1.04 | 4 | RPral-Q08 |
| C372 | YDYp 3×2,5 | GN51 | GN52 | 1.04 | 4 | RPral-Q08 |
| C373 | YDYp 3×2,5 | RPral | GN53 | 1.04 | 7 | RPral-Q08 |
| C374 | YDYp 3×2,5 | RPral | GN54 | 1.03 | 5 | RPral-Q07 |
| C375 | YDYp 3×2,5 | RPral | GN55 | 1.06 | 11 | RPral-Q13 |
| C376 | YDYp 3×2,5 | GN55 | GN56 | 1.06 | 3 | RPral-Q13 |
| C377 | YDYp 3×2,5 | RPral | GN57 | 1.07 | 11 | RPral-Q11 |
| C378 | YDYp 3×2,5 | GN57 | GN58 | 1.07 | 5 | RPral-Q11 |
| C379 | YDYp 3×2,5 | GN16 | GN59 | 1.09 | 5 | RA-Q05 |
| C380 | YDYp 3×2,5 | RPral | GN60 | 1.02 | 5 | RPral-Q04 |
| C381 | U/UTP Cat.6 | RACK | LAN08 | 1.04 | 22 | — |
| C382 | U/UTP Cat.6 | RACK | LAN08 | 1.04 | 22 | — |
| C383 | Peszel Ø50 z pilotem | HD04 | HD04 | 1.04 | 3 | — |
| C384 | YTDY 6×0,5 | SATEL | PIR07 | 2.01 | 20 | — (SATEL) |
| C385 | U/UTP Cat.6 | RPral | PIR08 | 1.07 | 11 | — (SELV 24 V z PS24) |
| C386 | U/UTP Cat.6 | RPral | PNO01 | 1.04 | 9 | — (SELV 24 V z PS24) |
| C387 | YDYp 3×1,5 | RPral | LN01 | 1.04 | 9 | RPral-Q01 |
| C388 | U/UTP Cat.6 | RPral | PNO02 | 1.07 | 15 | — (SELV 24 V z PS24) |
| C389 | YDYp 3×1,5 | RPral | LN02 | 1.07 | 15 | RPral-Q03 |
| C390 | U/UTP Cat.6 | RP1 | PNO03 | 2.02 | 11 | — (SELV 24 V z PS24) |
| C391 | YDYp 3×1,5 | RP1 | LN03 | 2.02 | 11 | RP1-Q01 |
| C392 | U/UTP Cat.6 | RP1 | PNO04 | 2.04 | 13 | — (SELV 24 V z PS24) |
| C393 | YDYp 3×1,5 | RP1 | LN04 | 2.04 | 14 | RP1-Q03 |
| C394 | U/UTP Cat.6 | RP1 | PNO05 | 2.05 | 11 | — (SELV 24 V z PS24) |
| C395 | YDYp 3×1,5 | RP1 | LN05 | 2.05 | 11 | RP1-Q03 |
| C396 | YTKSY 4×2×0,8 | SATEL | SAT-ORS | 1.14 | 2 | — |
| C397 | YTKSY 4×2×0,8 | SATEL | SAT-ORS | 1.14 | 2 | — |
| C398 | YDYp 3×2,5 | GN38 | GN61 | 2.03 | 3 | RP1-Q06 |
| C399 | YDYp 3×2,5 | GN36 | GN62 | 2.02 | 5 | RP1-Q05 |
| C400 | YDYp 3×2,5 | GN35 | GN63 | 2.01 | 10 | RP1-Q04 |
| C401 | YDYp 3×2,5 | GN63 | GN64 | 2.01 | 3 | RP1-Q04 |
| C402 | YDYp 3×2,5 | GN49 | GN65 | 2.07 | 5 | RP1-Q04 |
| C403 | YDYp 3×2,5 | GN44 | GN66 | 2.06 | 4 | RP1-Q09 |
| C404 | YDYp 3×2,5 | RP1 | GN67 | 2.06 | 7 | RP1-Q09 |
| C405 | YDYp 3×2,5 | GN67 | GN68 | 2.06 | 5 | RP1-Q09 |
| C406 | YDYp 3×2,5 | GN42 | GN69 | 2.05 | 6 | RP1-Q08 |
| C407 | YDYp 3×2,5 | GN39 | GN70 | 2.04 | 3 | RP1-Q07 |
| C408 | YDYp 3×2,5 | GN41 | GN71 | 2.05 | 7 | RP1-Q08 |
| C409 | YDYp 3×2,5 | GN40 | GN72 | 2.04 | 6 | RP1-Q07 |
| C410 | YDYp 3×2,5 | GN62 | GN73 | 2.02 | 7 | RP1-Q05 |
| C411 | YTKSY 2×2×0,8 | LS03 | TS16 | 2.06 | 6 | — (24 V z LS) |
| C412 | YDYp 3×1,5 | R-AUT | LZ-S | 1.09 | 27 | RA-Q01 |
| C413 | U/UTP Cat.6 | R-AUT | LZ-S | 1.09 | 27 | RA-Q01 |
| C414 | YDYp 3×1,5 | R-AUT | LZ-J | 1.10 | 12 | RA-Q01 |
| C415 | U/UTP Cat.6 | R-AUT | LZ-J | 1.10 | 12 | RA-Q01 |
| C416 | U/UTP Cat.6 | R-AUT | KL24 | 1.09 | 24 | — (SELV 24 V z PS24) |
| C417 | U/UTP Cat.6 | R-AUT | KL25 | 1.11 | 10 | — (SELV 24 V z PS24) |
| C418 | YTKSY 2×2×0,8 | RG | HV01 | 1.14 | 6 | — |
| C420 | YKY 5×6 | RG | AGR | elew. N | 12 | RG-Q21 |
| C421 | YDYp 4×1,5 | RPral | N10 | 1.04 | 11 | RPral-Q09 |
| C422 | U/UTP Cat.6 | RG | W11 | 1.15 | 10 | RG-Q39 |
| C423 | YTKSY 2×2×0,8 | LS02 | TS01 | 1.01 | 6 | — (24 V z LS) |
| C424 | YTKSY 2×2×0,8 | LS02 | TS02 | 1.02 | 8 | — (24 V z LS) |
| C425 | YTKSY 2×2×0,8 | LS02 | TS03 | 1.03 | 6 | — (24 V z LS) |
| C426 | YTKSY 2×2×0,8 | LS02 | TS04 | 1.04 | 7 | — (24 V z LS) |
| C427 | YTKSY 2×2×0,8 | LS02 | TS07 | 1.08 | 5 | — (24 V z LS) |
| C428 | YTKSY 2×2×0,8 | LS01 | TS09 | 1.10 | 18 | — (24 V z LS) |
| C429 | YTKSY 2×2×0,8 | LS03 | TS11 | 2.01 | 7 | — (24 V z LS) |
| C430 | U/UTP Cat.6 | RPral | C430 | 1.03 | 3 | — |
| C431 | U/UTP Cat.6 | RP1 | C431 | 2.07 | 5 | — |
| C432 | YTKSY 2×2×0,8 | LS01 | HV01 | 1.14 | 6 | — |
| C433 | YTKSY 2×2×0,8 | SATEL | HV02 | 2.07 | 13 | — |
| C434 | U/UTP Cat.6 PE żel | BW | FT-Z | teren | 8 | RG-Q41 |
| C435 | U/UTP Cat.6 PE żel | R-AUT | WS02 | dach | 23 | — |
| C436 | U/UTP Cat.6 | R-AUT | WS02 | dach | 23 | — |
| C437 | U/UTP Cat.6 | RACK | UP-RP1 | 2.07 | 18 | — |
| C438 | YTDY 6×0,5 | SATEL | DET07 | — | 18 | — (SATEL) |
| C439 | YTDY 6×0,5 | SATEL | DET08 | — | 14 | — (SATEL) |
| C440 | U/UTP Cat.6 | RACK | UP-RG | 1.15 | 6 | — |
| C441 | U/UTP Cat.6 | RACK | UP-RG | 1.15 | 6 | — |
| C442 | YKY 3×2,5 | RG | GZ01 | elew. N | 23 | RG-Q14 |
| C443 | YKY 3×2,5 | GZ01 | GZ02 | elew. E | 23 | RG-Q14 |
| C444 | YKY 3×2,5 | RG | GZ03 | elew. W | 11 | RG-Q14 |
| C445 | YKY 3×2,5 | GZ03 | GZ04 | elew. S | 26 | RG-Q14 |
| C447 | YTKSY 2×2×0,8 | RG | ZRZUT-RPral | 1.03 | 18 | — |
| C448 | YDYp 3×1,5 | R-AUT | HA1 | 1.10 | 18 | RA-Q01 |
| C449 | YDY 5×10 | RG | R-AUT | 1.14 | 5 | RG-Q01 / RG-Q32 |
| C450 | YDY 5×10 | RG | R-AUT | 1.14 | 5 | RG-Q01 / RG-Q32 |
| C451 | YDY 5×4 | RG | RP1 | 2.07 | 20 | RG-Q34 / RG-Q02 |

**Sumy według typu**

| Typ | Suma L [m] | Zamówić (+10 %, zaokr. do 50 m dla bębnów ≥ 100 m) |
|---|---|---|
| U/UTP Cat.6 | 1301 | 1450 |
| YDYp 3×1,5 | 774 | 900 |
| YDYp 3×2,5 | 627 | 700 |
| U/UTP Cat.6 PE żel | 401 | 450 |
| YTKSY 2×2×0,5 | 398 | 450 |
| YKY 3×2,5 | 361 | 400 |
| YTDY 6×0,5 | 359 | 400 |
| YTKSY 2×2×0,8 | 250 | 300 |
| YDYp 4×1,5 | 157 | 200 |
| YDYp 3×2,5 (24 V DC) | 130 | 150 |
| OFC 2×1,5 | 121 | 150 |
| YKY 3×1,5 | 57 | 63 |
| YDY 5×10 | 38 | 42 |
| YKY 5×4 | 33 | 37 |
| YTKSY 4×2×0,5 | 28 | 31 |
| YKY 5×16 w rurze Ø110 | 28 | 31 |
| YDY 5×4 | 26 | 29 |
| YDY 5×6 | 24 | 27 |
| H07RN-F 4G1,5 od AC-Z + rury Cu w otulinie | 24 | 27 |
| H1Z2Z2-K 2×(1×6) / łańcuch | 24 | 27 |
| YKY 12×1,5 | 23 | 26 |
| SiHF 2×1,0 w peszlu stalowym | 22 | 25 |
| YKY 5×2,5 | 19 | 21 |
| YTKSY 5×2×0,8 | 16 | 18 |
| YDYp 2×2,5 (24 V, mostek) | 13 | 15 |
| Peszel Ø50 + pilot (kabel 5×6 w przyszłości) | 13 | 15 |
| FeZn Ø10 / LgY 25 | 13 | 15 |
| YKY 5×6 | 12 | 14 |
| Peszel Ø50 z pilotem | 12 | 14 |
| YDYp 5×4 | 11 | 13 |
| YTKSY 3×2×0,8 | 8 | 9 |
| YDY 5×2,5 | 7 | 8 |
| YDY 5×4; w kabinie SiHF 5×4 | 7 | 8 |
| YDYp 2×1,5 (24 V lokalnie) | 6 | 7 |
| YDYp 3×2,5 (24 V DC z LZ-S) | 6 | 7 |
| YDYp 2×1,5 (24 V DC z LZ-S) | 6 | 7 |
| YDYp 5×2,5 | 5 | 6 |
| LgY 16 | 4 | 5 |
| YTKSY 4×2×0,8 | 4 | 5 |
| YDYp 3×2,5 (24 V DC z LZ-J) | 3 | 4 |
| Peszel Ø32 + przewód producenta | 3 | 4 |
| YDYp 2×1,5 w peszlu | 3 | 4 |
| HDPE Ø40 z pilotem / światłowód | 3 | 4 |

**Kable usunięte z rejestru E09**

| Kabel | Powód |
|---|---|
| C015 | szafka D1 zlikwidowana |
| C115 | szafka D2 zlikwidowana |
| C187 | szafka D3 zlikwidowana |
| C036 | mata W1 z puszki lustra |
| C156 | mata W13 z puszki lustra |
| C306 | INT-RS Plus usunięty |
| C277 | TP01 na termostacie (rurka Ø16) |
| C278 | TP02 jw. |
| C279 | TP03 jw. |
| C280 | TP04 jw. |
| C281 | TP05 jw. |
| C282 | TP06 jw. |
| C338 | PS24-RG wewnątrz obudowy |
| C339 | PS24-RPral wewnątrz obudowy |
| C340 | PS24-RP1 wewnątrz obudowy |
| C337 | TR-NAW wewnątrz RG-A |

### 4.2 Aparatura i urządzenia (ilości z tabel rozdz. 2–3)

Wszystkie urządzenia dostępne w PL, działające lokalnie, bez wymaganej chmury. Podane modele są przykładami klasy; zamiennik musi spełniać wszystkie wymagania z kolumny „Wymaganie”.

| Poz. | Urządzenie | Ilość | Wymaganie | Przykład |
|---|---|---|---|---|
| 1 | M-IO (24 DI / 16 DO 16 A, ESP32 + Ethernet) | 10 (RPral 3, R-AUT 2, RG 3, RP1 2) | Patrz 1.4 | boneIO ESP 24×16 |
| 2 | M-PWM (8 CH 24 V, 8 IN) | 6 (RPral 2, R-AUT 2, RP1 2) | Patrz 1.4 | boneIO LED / Kincony |
| 3 | M-DIM 2 × 200 W TE | 3 (RPral 1, R-AUT 2) | Wejścia SW z lustra DO | Shelly Pro Dimmer 2PM |
| 4 | GW-RS485 ↔ Ethernet | 4 | Izolacja galwaniczna, 2 porty | Waveshare RS485 TO POE ETH (B) |
| 5 | SW-DIN 8 × 1 GbE, RSTP, VLAN | 4 | Zasilanie 24 V DC | Teltonika TSW210 |
| 6 | PS24 10 A + DC-UPS + 2 × 12 V 7 Ah | 4 | Styk UPS-OK | Mean Well NDR-240-24 + DR-UPS40 |
| 7 | Repeater PWM 24 V (LZ-S, LZ-J) | 2 | Wejście PWM 24 V, wyjście ≥ 5 A/kanał | Mean Well / Sunricher DIN lub puszkowy |
| 8 | Zasilacze LED 24 V | LZ1: 4, LZ2: 2, LZ3: 4, LZ-S: 1 × 150 W, LZ-J: 1 × 150 W, lokalne grupy B: 20 × 20–60 W | Klasa II, ≥ 20 % zapasu, PF > 0,9 (≥ 75 W) | Mean Well LPV/HLG/XLG |
| 9 | Stacje przycisków 24 V | 25 szt.: 1-klaw. 4, 2-klaw. 13, 3-klaw. 3, 4-klaw. 4, 6-klaw. 1 | Styki NO bezpotencjałowe, podświetlenie 24 V LED (orientacyjne), jedna seria w całym domu | Seria łączników z modułem przycisku zwiernego 24 V (np. Berker / Gira / Kontakt-Simon z wkładem przyciskowym) |
| 10 | Czujniki obecności mmWave/HF 24 V NO | 5 (MW1, MW3, MW4, MW5, MW7) | Wyjście przekaźnikowe, próg luksów | Steinel HF 360 / B.E.G. PD4 / Theben |
| 11 | Czujniki obecności PIR/HF 24 V NO | 7 (CZ1–CZ6, PIR08) | jw. | jw. |
| 12 | Czujniki ruchu przypodłogowe | 5 (PNO01–PNO05) | Wąskie pole, 12–24 V | Kanlux / Steinel / Theben LUXA |
| 13 | Napęd żaluzji fasadowej 230 V | 5 (N1, N2, N3, N5, N7) | Krańcówki elektroniczne, sterowanie 4-żyłowe ↑/↓ | Somfy J4 / Becker / Elero |
| 14 | Napęd karnisza 230 V | 4 (N4, N6, N8, N10) | Sterowanie ↑/↓ (2 fazy), ciche < 35 dB | Somfy Glydea / Forest Shuttle |
| 15 | Stacja pogodowa RS-485 + anemometr progowy | 1 + 1 (WS01, WS02) | Wiatr, deszcz, T, RH, lux; WS02 z wyjściem przekaźnikowym | Elsner P03/3-Modbus + Eltako/Somfy anemometr |
| 16 | Termostaty przewodowe + listwy stref | 16 TS + 3 LS (8 stref) | 24 V NO, wejście ECO, lokalne API/Modbus | Uponor Smatrix Pulse (X-245 + R-208) / Salus / Danfoss Icon2 |
| 17 | Siłowniki CO 24 V NO | wg liczby pętli z projektu IS (ok. 30) | NO, wskaźnik położenia | Uponor / Danfoss TWA-A NO |
| 18 | Czujniki klimatu Modbus | 4 (TH01–TH04) | CO₂ NDIR (TH02–TH04), RH/T | Eastron/Sensirion SCD4x na RS-485 |
| 19 | Liczniki energii | LM01 (CT 100/5), LM-B (szyna B), licznik W8 wbudowany | Modbus RTU, MID | Eastron SDM630 MCT |
| 20 | Tablety PoE | 5 (PN1–PN4 8–10″, HA1 10–13″) | PoE 802.3af/at, montaż w puszce, wyświetlacz IPS | Tablet z adapterem PoE→USB-C w puszce wpuszczanej |
| 21 | Punkty dostępowe Wi-Fi 6/7 PoE | 4 (AP01–AP04, AP04 zewnętrzny IP67) | Kontroler lokalny | Ubiquiti U7 / TP-Link Omada |
| 22 | Kamery IP PoE ONVIF | 7 (CAM01–CAM07) | 4–8 Mpx, IR 30 m, IP67, ONVIF S/T, bez chmury | Hikvision / Dahua / Reolink PoE (P2P wyłączone) |
| 23 | Stacja bramowa IP SIP | 1 (FT) + czytnik KD01 | SIP, ONVIF, przekaźnik, PoE | 2N IP Verso / Akuvox E16 |
| 24 | SATEL | INTEGRA 64 Plus, ETHM-1 Plus, 6 × INT-E, INT-ORS, 2 × INT-KSG2R, SP-4003, SPW-220, 17 × kontaktron, 3 × OKD, 7 × PIR, 8 × DET, 7 × ZA | Linie pożarowe 24 h z pamięcią | SATEL |
| 25 | Zawór główny wody z napędem 12 V | 1 (W7) | Czas zamknięcia ≤ 15 s, krańcówki | Bonega / Sferaco z napędem 12 V |
| 26 | Wallbox 11 kW | 1 (W8) | OCPP 1.6J lokalnie, Modbus, RDC-DD 6 mA, wejście enable | Pod uwagę: Wallbox Pulsar Pro (OCPP) / Keba P30 / go-e Gemini |
| 27 | RCD/RCBO, MCB, SPD | wg tabel 2.6–2.9 | RCD typ A (gniazda, oświetlenie), typ B (W5 wg DTR, W8), selektywne 300 mA na wejściu falownika wg DTR | Hager / Eaton / Schneider |
| 28 | Styczniki K-B2 (2), K-OK (1), przekaźniki pośrednie | wg tabel 2.6–2.9 | K-B2 40 A 4P, cewka 24 V DC; K-OK 20 A 2P | Hager ESC / Finder 22 |
| 29 | SPD-ETH | 13 | PoE-pass, Cat.6 | Dehn DPA / Citel MJ8 |


### 4.3 Zestawienie opraw i grup LED (light schedule)

Wymagania wspólne: CRI ≥ 90 (łazienki, kuchnia, garderoba), ≥ 80 (pozostałe); UGR < 19 nad biurkami; oprawy sufitowe 2700–3000 K (strefy dzienne), 3000 K (pomocnicze), 4000 K (garaż, technika); taśmy 24 V w profilu aluminiowym z kloszem mlecznym; IP44 w łazienkach (strefa 2), IP65 w strefie 1 i na zewnątrz; zasilacze LED Mean Well lub równoważne klasy (HLG/LPV/XLG, ≥ 20 % zapasu mocy). Oprawy 230 V ściemniane: kompatybilne z trailing edge (TE).

| ID | Pom. | Oprawa / taśma | Gr. | Sterowanie | Rozdz. | Obwód |
|---|---|---|---|---|---|---|
| K1 | 1.01 | Oprawa sufitowa główna wiatrołapu 230 V | 230 V | IO1.DO01 | RPral | RPral-Q01 |
| K2 | 1.01 | Taśma LED CCT 2700–4000 K w zabudowie, ≈3 m, ≤45 W | A | PWM2.CH1-2 | RPral | RPral-Q02 |
| K3 | 1.01 | LED szafy wnękowej; zasilacz 24 V 30 W w górnej blendzie szafy, kontaktron drzwi | B | stałe (kontaktron 24 V) | RPral | RPral-Q01 |
| KN-P1 | 1.01 | Oprawa przypodłogowa 230 V, 1–2 W, 2700 K | 230 V | IO1.DO03 | RPral | RPral-Q01 |
| K4a | 1.02 | Oprawa sufitowa korytarza, grupa K4 (1/3), home-run | 230 V | IO1.DO02 | RPral | RPral-Q01 |
| K4b | 1.02 | Oprawa sufitowa korytarza, grupa K4 (2/3) | 230 V | IO1.DO02 | RPral | RPral-Q01 |
| K4c | 1.02 | Oprawa sufitowa korytarza, grupa K4 (3/3) | 230 V | IO1.DO02 | RPral | RPral-Q01 |
| KN-P2 | 1.02 | Oprawa przypodłogowa 230 V na drodze z 1.04 | 230 V | IO1.DO04 | RPral | RPral-Q01 |
| Pr1b | 1.03 | Oprawa sufitowa pralni (1/2), home-run | 230 V | IO1.DO05 | RPral | RPral-Q01 |
| Pr1a | 1.03 | Oprawa sufitowa pralni (2/2) | 230 V | IO1.DO05 | RPral | RPral-Q01 |
| G1 | 1.04 | Oprawa główna gabinetu / pokoju gościnnego | 230 V | IO1.DO06 | RPral | RPral-Q01 |
| G2 | 1.04 | LED szafy; zasilacz 24 V 30 W w górnej blendzie, kontaktron | B | stałe (kontaktron 24 V) | RPral | RPral-Q01 |
| LN01 | 1.04 | Światło nocne przy zejściu z łóżka, 2700 K, stały poziom 10–20 %; zasilacz 24 V 20 W w szafce nocnej | B | IO1.DO07 | RPral | RPral-Q01 |
| Ł1 | 1.05 | Oprawy sufitowe łazienki IP44 | 230 V | IO2.DO01 | RPral | RPral-Q03 |
| Ł2 | 1.05 | Lustro LED 230 V (zasilacz w lustrze) + mata W1 na tym samym wyjściu | B | IO2.DO02 | RPral | RPral-Q03 |
| Ł3 | 1.05 | Taśma LED CCT nocna w zabudowie, ≈2 m, ≤30 W, IP65 | A | PWM1.CH1-2 | RPral | RPral-Q02 |
| Ga1 | 1.06 | LED szaf garderoby; zasilacz 24 V 60 W w górnej blendzie, kontaktrony | B | stałe (kontaktrony 24 V) | RPral | RPral-Q03 |
| Ga2 | 1.06 | LED zabudowy przeciwległej (z zasilacza Ga1) | B | stałe (kontaktrony 24 V) | RPral | RPral-Q03 |
| Ga3 | 1.06 | Oprawa sufitowa garderoby | 230 V | IO2.DO03 | RPral | RPral-Q03 |
| SM1 | 1.07 | Oprawa główna sypialni, ściemniana (TE) | 230 V | DIM1.O1 (SW1 ← IO2.DO09) | RPral | RPral-Q03 |
| SM2 | 1.07 | Kinkiet przy łóżku (strona garderoby) | 230 V | IO2.DO04 | RPral | RPral-Q03 |
| SM3 | 1.07 | Kinkiet przy łóżku (strona okna) | 230 V | IO2.DO05 | RPral | RPral-Q03 |
| SM4 | 1.07 | Taśma LED CCT we wnęce sufitu, ≈4 m, ≤60 W | A | PWM2.CH3-4 | RPral | RPral-Q02 |
| SM5 | 1.07 | Taśma LED nocna w blendzie przypodłogowej, 2700 K, stały poziom; zasilacz 24 V 20 W w zabudowie 1.06 (rewizja) | B | IO2.DO06 | RPral | RPral-Q03 |
| LN02 | 1.07 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W w szafce nocnej | B | IO2.DO07 | RPral | RPral-Q03 |
| WC1 | 1.08 | Oprawa sufitowa WC | 230 V | IO2.DO08 | RPral | RPral-Q03 |
| WC2 | 1.08 | Taśma LED CCT nocna w zabudowie, ≈1,5 m, ≤25 W | A | PWM1.CH3-4 | RPral | RPral-Q02 |
| S1a | 1.09 | Oprawa strefy wypoczynku, ściemniana, grupa S1 (1/2), home-run | 230 V | DIM1.O1 (SW1 ← IO1.DO07) | R-AUT | RA-Q01 |
| S1b | 1.09 | Oprawa strefy wypoczynku, grupa S1 (2/2) | 230 V | DIM1.O1 | R-AUT | RA-Q01 |
| S2 | 1.09 | Oprawy strefy RTV, ściemniane | 230 V | DIM1.O2 (SW2 ← IO1.DO08) | R-AUT | RA-Q01 |
| S3 | 1.09 | Taśma LED CCT we wnęce sufitu salonu, ≈6 m, ≤90 W; zasilanie z LZ-S | C | PWM2.CH1-2 → LZ-S | R-AUT | RA-Q01 |
| S4 | 1.09 | Pionowy odcinek LED w zabudowie salonu, ≈2,5 m, ≤25 W; zasilanie z LZ-S | C | PWM2.CH3 → LZ-S | R-AUT | RA-Q01 |
| J1 | 1.10 | Lampa wisząca nad stołem, ściemniana (TE), zaczep sufitowy ≥10 kg | 230 V | DIM2.O1 (SW1 ← IO1.DO09) | R-AUT | RA-Q01 |
| J2 | 1.10 | LED stopni CCT, 15 stopni × 0,8 m, ≤120 W; zasilanie z LZ-J | C | PWM1.CH1-2 → LZ-J | R-AUT | RA-Q01 |
| J3 | 1.10 | Taśma LED od strony tarasu, mono 3000 K, ≈4 m, ≤40 W | A | PWM1.CH3 | R-AUT | RA-Q03 |
| Ku1c | 1.11 | Oprawa główna kuchni (1/3), home-run | 230 V | IO1.DO01 | R-AUT | RA-Q02 |
| Ku1b | 1.11 | Oprawa kuchni przy blacie zachodnim (2/3) | 230 V | IO1.DO01 | R-AUT | RA-Q02 |
| Ku1a | 1.11 | Oprawa kuchni przy blacie zachodnim (3/3) | 230 V | IO1.DO01 | R-AUT | RA-Q02 |
| Ku2 | 1.11 | Oprawy nad półwyspem | 230 V | IO1.DO02 | R-AUT | RA-Q02 |
| Ku3 | 1.11 | Taśma LED CCT podszafkowa w profilu, ≈3,5 m, ≤50 W | A | PWM1.CH4-5 | R-AUT | RA-Q03 |
| Śl1 | 1.12 | Oprawa sufitowa śluzy | 230 V | IO1.DO03 | R-AUT | RA-Q02 |
| Śl2 | 1.12 | LED zabudowy śluzy; zasilacz 24 V 30 W w szafie, kontaktron | B | stałe (kontaktron 24 V) | R-AUT | RA-Q02 |
| Sp1 | 1.13 | Oprawa sufitowa spiżarni | 230 V | IO1.DO04 | R-AUT | RA-Q02 |
| Sp2a | 1.13 | LED blatu pomocniczego; zasilacz 24 V 40 W w szafce spiżarni | B | IO1.DO06 | R-AUT | RA-Q02 |
| Sp2b | 1.13 | Drugi odcinek LED spiżarni (z zasilacza Sp2a) | B | IO1.DO06 | R-AUT | RA-Q02 |
| PG1 | 1.14 | Oprawa hermetyczna IP65 pomieszczenia technicznego | 230 V | IO1.DO05 | R-AUT | RA-Q02 |
| Gr1a | 1.15 | Oprawa liniowa IP65 garażu, stanowiska (1/2), home-run | 230 V | IO1.DO01 | RG | RG-Q38 |
| Gr1b | 1.15 | Oprawa liniowa IP65 garażu, stanowiska (2/2) | 230 V | IO1.DO01 | RG | RG-Q38 |
| Gr2a | 1.15 | Oprawa liniowa IP65 garażu, robocza (1/2), home-run | 230 V | IO1.DO02 | RG | RG-Q38 |
| Gr2b | 1.15 | Oprawa liniowa IP65 garażu, robocza (2/2) | 230 V | IO1.DO02 | RG | RG-Q38 |
| K6a | 2.01 | Oprawa holu piętra (1/3), home-run | 230 V | IO1.DO01 | RP1 | RP1-Q01 |
| K6b | 2.01 | Oprawa holu piętra (2/3) | 230 V | IO1.DO01 | RP1 | RP1-Q01 |
| K6c | 2.01 | Oprawa holu piętra (3/3) | 230 V | IO1.DO01 | RP1 | RP1-Q01 |
| KN1a | 2.01 | Oprawa przypodłogowa 230 V, grupa KN1 (zachód) | 230 V | IO1.DO02 | RP1 | RP1-Q01 |
| KN1b | 2.01 | Oprawa przypodłogowa 230 V, grupa KN1 | 230 V | IO1.DO02 | RP1 | RP1-Q01 |
| KN2a | 2.01 | Oprawa przypodłogowa 230 V, grupa KN2 (wschód) | 230 V | IO1.DO03 | RP1 | RP1-Q01 |
| KN2b | 2.01 | Oprawa przypodłogowa 230 V, grupa KN2 | 230 V | IO1.DO03 | RP1 | RP1-Q01 |
| P02.1 | 2.02 | Oprawa główna pokoju 2.02 | 230 V | IO1.DO04 | RP1 | RP1-Q01 |
| P2 | 2.02 | LED w szafie; zasilacz 24 V 30 W w szafie, czujnik otwarcia meblowy | B | stałe (czujnik meblowy) | RP1 | RP1-Q01 |
| P2.02.2 | 2.02 | Taśma LED wzdłuż ściany, mono 3000 K, ≈3,5 m, ≤35 W | A | PWM1.CH3 | RP1 | RP1-Q02 |
| LN03 | 2.02 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W w szafce nocnej | B | IO1.DO05 | RP1 | RP1-Q01 |
| ŁP2.03.02 | 2.03 | Oprawa główna łazienki IP44 (1/3), home-run | 230 V | IO1.DO06 | RP1 | RP1-Q01 |
| ŁP2.03.03 | 2.03 | Oprawa ogólna łazienki IP44 (2/3) | 230 V | IO1.DO06 | RP1 | RP1-Q01 |
| ŁP2.03.01 | 2.03 | Oprawa ogólna łazienki IP44 (3/3) | 230 V | IO1.DO06 | RP1 | RP1-Q01 |
| ŁP2.03.04 | 2.03 | Lustro LED 230 V + mata W13 na tym samym wyjściu | B | IO1.DO07 | RP1 | RP1-Q01 |
| ŁP2.03.05 | 2.03 | Taśma LED CCT nocna w zabudowie, ≈2 m, ≤30 W, IP65 | A | PWM1.CH1-2 | RP1 | RP1-Q02 |
| ŁP2.03.06 | 2.03 | Odcinek LED przy zabudowie, stały poziom; zasilacz 24 V 30 W w szafce łazienki (rewizja) | B | IO1.DO08 | RP1 | RP1-Q01 |
| Sa1 | 2.03 | LED pod ławką sauny IP67, ≤90 °C; zasilacz 24 V poza kabiną; w kabinie przewód silikonowy | B | IO1.DO09 | RP1 | RP1-Q01 |
| P3 | 2.04 | Oprawa główna pokoju 2.04 | 230 V | IO2.DO01 | RP1 | RP1-Q03 |
| P4 | 2.04 | LED w szafie; zasilacz 24 V 30 W, czujnik meblowy | B | stałe (czujnik meblowy) | RP1 | RP1-Q03 |
| P2.04.2 | 2.04 | Taśma LED wzdłuż ściany, mono 3000 K, ≈3,5 m, ≤35 W | A | PWM2.CH1 | RP1 | RP1-Q02 |
| LN04 | 2.04 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W | B | IO2.DO02 | RP1 | RP1-Q03 |
| P5 | 2.05 | Oprawa główna pokoju 2.05 | 230 V | IO2.DO03 | RP1 | RP1-Q03 |
| P6 | 2.05 | LED w szafie; zasilacz 24 V 30 W, czujnik meblowy | B | stałe (czujnik meblowy) | RP1 | RP1-Q03 |
| LN05 | 2.05 | Światło nocne przy zejściu z łóżka; zasilacz 24 V 20 W | B | IO2.DO04 | RP1 | RP1-Q03 |
| Si1a | 2.06 | Oprawa główna siłowni (1/2), home-run | 230 V | IO2.DO05 | RP1 | RP1-Q03 |
| Si1b | 2.06 | Oprawa główna siłowni (2/2) | 230 V | IO2.DO05 | RP1 | RP1-Q03 |
| Si2a | 2.06 | LED strefy ćwiczeń, mono, 3 odcinki ≈8 m, ≤80 W; zasilanie w punkcie środkowym | A | PWM2.CH2 | RP1 | RP1-Q02 |
| Si2b | 2.06 | Boczny odcinek LED siłowni (mostek 24 V od Si2a) | A | PWM2.CH2 | RP1 | RP1-Q02 |
| Si2c | 2.06 | Boczny odcinek LED siłowni (mostek 24 V od Si2a) | A | PWM2.CH2 | RP1 | RP1-Q02 |
| PG2b | 2.07 | Oprawa magazynku pod skosem (1/3), home-run | 230 V | IO2.DO06 | RP1 | RP1-Q03 |
| PG2a | 2.07 | Oprawa magazynku (2/3) | 230 V | IO2.DO06 | RP1 | RP1-Q03 |
| PG2c | 2.07 | Oprawa magazynku (3/3) | 230 V | IO2.DO06 | RP1 | RP1-Q03 |

### 4.4 Przydział wejść/wyjść modułów (rezerwa ≥ 30 %)

Pojemności: M-IO = 24 DI 24 V / 16 DO 16 A (BoneIO ESP 24×16 lub równoważny ESP32-Ethernet); M-PWM = 8 CH 24 V PWM / 8 IN; M-DIM = Shelly Pro Dimmer 2PM (2 × 200 W TE, wejścia SW1/SW2 z lustra DO modułu IO); GW = bramka RS-485 (Modbus RTU) ESP32-Ethernet.


**RPral**

| Moduł | Przydział | Zajęte | Pojemność | Rezerwa |
|---|---|---|---|---|
| RPral/IO1 | DO01 K1; DO02 K4; DO03 KN-P1; DO04 KN-P2; DO05 Pr1; DO06 G1; DO07 LN01; DI01 KL1.k1; DI02 KL2.k1; DI03 KL2.k2; DI04 KL3.k1; DI05 KL4.k1; DI06 MW1; DI07 CZ1; DI08 PNO01; DI09 PIR02 (SATEL OUT4) | DI 9 / DO 7 | DI 24 / DO 16 | DI 15 / DO 9 |
| RPral/IO2 | DO01 Ł1; DO02 Ł2+W1; DO03 Ga3; DO04 SM2; DO05 SM3; DO06 SM5; DO07 LN02; DO08 WC1; DO09 DIM1.SW1 (lustro SM1); DI01 KL5.k1; DI02 KL5.k2; DI03 KL6.k1; DI04 KL6.k2; DI05 KL7.k1; DI06 KL7.k2; DI07 KL8.k1; DI08 KL9.k1; DI09 CZ2; DI10 MW3; DI11 MW4; DI12 PIR08; DI13 PNO02 | DI 13 / DO 9 | DI 24 / DO 16 | DI 11 / DO 7 |
| RPral/IO3 | DO01 N1 ZAŁ; DO02 N1 KIER; DO03 N2 ZAŁ; DO04 N2 KIER; DO05 N3 ZAŁ; DO06 N3 KIER; DO07 N4 ZAŁ; DO08 N4 KIER; DO09 N10 ZAŁ; DO10 N10 KIER; DI01 KL3.k2; DI02 KL3.k3; DI03 KL3.k4; DI04 KL4.k2; DI05 KL6.k2; DI06 KL7.k2; DI07 KL8.k3; DI08 KL8.k4; DI09 WIATR (WS02 via C436); DI10 UPS-OK (DC-UPS); DI11 ZRZUT (C447) | DI 11 / DO 10 | DI 24 / DO 16 | DI 13 / DO 6 |
| RPral/PWM1 | CH1-2 Ł3; CH3-4 WC2; IN1 KL5.k3; IN2 KL9.k2; IN3 MW3; IN4 MW4 | CH 4 / IN 4 | CH 8 / IN 8 | CH 4 / IN 4 |
| RPral/PWM2 | CH1-2 K2; CH3-4 SM4; IN1 KL1.k2; IN2 KL8.k2; IN3 KL6.k2; IN4 KL7.k2; IN5 MW1 | CH 4 / IN 5 | CH 8 / IN 8 | CH 4 / IN 3 |
| RPral/DIM1 | O1 SM1 | O 1 | O 2 | O 1 |
| RPral/GW | RS485 TH01; RS485 TH02; RS485 LS02 | 3 urządzeń | magistrala 32 adresy | 29 |

**R-AUT**

| Moduł | Przydział | Zajęte | Pojemność | Rezerwa |
|---|---|---|---|---|
| R-AUT/IO1 | DO01 Ku1; DO02 Ku2; DO03 Śl1; DO04 Sp1; DO05 PG1; DO06 Sp2; DO07 DIM1.SW1 (S1); DO08 DIM1.SW2 (S2); DO09 DIM2.SW1 (J1); DO10 LZ-S 230 V; DO11 LZ-J 230 V; DI01 KL10.k1; DI02 KL11.k1; DI03 KL24.k1; DI04 KL24.k2; DI05 KL25.k1; DI06 KL25.k2; DI07 MW5; DI08 CZ3; DI09 CZ4; DI10 CZ5; DI11 TK01; DI12 K-OK | DI 12 / DO 11 | DI 24 / DO 16 | DI 12 / DO 5 |
| R-AUT/IO2 | DO01 N5 ZAŁ; DO02 N5 KIER; DO03 N6 ZAŁ; DO04 N6 KIER; DO05 N7 ZAŁ; DO06 N7 KIER; DO07 N8 ZAŁ; DO08 N8 KIER; DO09 GN30 pompka CWU; DI01 KL11.k3; DI02 KL11.k4; DI03 KL24.k5; DI04 KL24.k6; DI05 WIATR (WS02); DI06 UPS-OK; DI07 W7 zamknięty; DI08 W7 otwarty | DI 8 / DO 9 | DI 24 / DO 16 | DI 16 / DO 7 |
| R-AUT/PWM1 | CH1-2 J2 → LZ-J; CH3 J3; CH4-5 Ku3; IN1 KL10.k2; IN2 KL11.k2; IN3 KL25.k3; IN4 MW5 | CH 5 / IN 4 | CH 8 / IN 8 | CH 3 / IN 4 |
| R-AUT/PWM2 | CH1-2 S3 → LZ-S; CH3 S4 → LZ-S; IN1 KL24.k3; IN2 KL24.k4 | CH 3 / IN 2 | CH 8 / IN 8 | CH 5 / IN 6 |
| R-AUT/DIM1 | O1 S1; O2 S2 | O 2 | O 2 | O 0 |
| R-AUT/DIM2 | O1 J1 | O 1 | O 2 | O 1 |
| R-AUT/GW | RS485 HV01; RS485 WS01; RS485 TH03; RS485 LS01 | 4 urządzeń | magistrala 32 adresy | 28 |

**RG**

| Moduł | Przydział | Zajęte | Pojemność | Rezerwa |
|---|---|---|---|---|
| RG/IO1 | DO01 Gr1; DO02 Gr2; DO03 OG1; DO04 EL; DO05 OG2; DO06 OG3; DO07 ŚW1+ŚW2; DO08 RS-D2; DO09 W11 impuls; DO10 BW impuls; DO11 FT zwolnienie; DI01 KL12.k1; DI02 KL13.k1; DI03 KL13.k2; DI04 BW-S; DI05 W11-S; DI06 SZ (próg); DI07 DZ-S; DI08 GRUNT; DI09 AGR obecność napięcia | DI 9 / DO 11 | DI 24 / DO 16 | DI 15 / DO 5 |
| RG/IO2 | DO01 ZRZUT (linia 24 V K-B2, fail-safe); DO02 AGR-START; DO03 EVU (blokada PC); DO04 SG1; DO05 SG2; DO06 W8-EN; DI01 EPS-STATUS; DI02 SOC-LOW; DI03 INV-ALARM; DI04 QS-B1 poz.; DI05 QS-B2 poz.; DI06 UPS-OK; DI07 PWP (styk pomocniczy) | DI 7 / DO 6 | DI 24 / DO 16 | DI 17 / DO 10 |
| RG/IO3 | DO01 NAW1; DO02 NAW2; DO03 NAW3; DO04 NAW4; DO05 NAW5; DO06 NAW6; DO07 NAW7; DO08 NAW8; DO09 DOL; DO10 DZ-P zezwolenie; DI01 wodomierz impuls | DI 1 / DO 10 | DI 24 / DO 16 | DI 23 / DO 6 |
| RG/GW | RS485 LM01 (licznik główny); RS485 W10 falownik; RS485 W8 wallbox / DLB; RS485 LM-B (licznik szyny B) | 4 urządzeń | magistrala 32 adresy | 28 |

**RP1**

| Moduł | Przydział | Zajęte | Pojemność | Rezerwa |
|---|---|---|---|---|
| RP1/IO1 | DO01 K6; DO02 KN1; DO03 KN2; DO04 P02.1; DO05 LN03; DO06 ŁP-main; DO07 ŁP2.03.04+W13; DO08 ŁP2.03.06; DO09 Sa1; DI01 KL15.k1; DI02 KL15.k2; DI03 KL16.k1; DI04 KL17.k1; DI05 KL18.k1; DI06 KL18.k2; DI07 KL18.k4; DI08 MW7; DI09 PNO03; DI10 PIR06 (SATEL OUT6); DI11 PIR07 (SATEL OUT6) | DI 11 / DO 9 | DI 24 / DO 16 | DI 13 / DO 7 |
| RP1/IO2 | DO01 P3; DO02 LN04; DO03 P5; DO04 LN05; DO05 Si1; DO06 PG2; DO07 W18 PDLC; DO08 W14 zezwolenie; DI01 KL14; DI02 KL19.k1; DI03 KL20.k1; DI04 KL21; DI05 KL22; DI06 KL23.k1; DI07 KL23.k3; DI08 CZ6; DI09 PNO04; DI10 PNO05; DI11 SA-FB; DI12 UPS-OK; DI13 ZRZUT (C190) | DI 13 / DO 8 | DI 24 / DO 16 | DI 11 / DO 8 |
| RP1/PWM1 | CH1-2 ŁP2.03.05; CH3 P2.02.2; IN1 KL16.k2; IN2 KL17.k2; IN3 KL18.k3; IN4 MW7 | CH 3 / IN 4 | CH 8 / IN 8 | CH 5 / IN 4 |
| RP1/PWM2 | CH1 P2.04.2; CH2 Si2; IN1 KL19.k2; IN2 KL20.k2; IN3 KL23.k2 | CH 2 / IN 3 | CH 8 / IN 8 | CH 6 / IN 5 |
| RP1/GW | RS485 HV02; RS485 TH04; RS485 LS03 | 3 urządzeń | magistrala 32 adresy | 29 |

### 4.5 Zmiany względem E09 i koncepcji Rev. 2

| Zakres | Było (E09 / Rev. 2) | Jest (ta specyfikacja) | Powód |
|---|---|---|---|
| Lokalizacja RG | RG w 1.14 | RG-E + RG-A w garażu 1.15; w 1.14 R-AUT, RACK, SATEL | Falownik, BESS, EV i WLZ w garażu; brak miejsca w 1.14 (D14) |
| Szafki LED D1–D3 (LZ1–LZ3) | Osobne szafki zasilaczy, kable C015, C115, C187 | Przedziały LZ w obudowach RPral, R-AUT, RP1; LZ-S i LZ-J dla grupy C | Reguła hybrydowa D2 |
| Grupy LED „mono” z LZ (KN-P, KN1/2, SM5, LN01–LN05, Ł2, ŁP2.03.04, ŁP2.03.06, Sp2, S4, J3) | Kanały PWM z LZ | Grupa B (230 V + zasilacz lokalny) lub A | Brak potrzeby ściemniania; mniej kanałów i spadków napięcia |
| Oświetlenie — okablowanie | Każda oprawa osobno do rozdzielnicy | Jedna linia do grupy + mostki lokalne między oprawami tej samej grupy | Mniej kabli bez utraty funkcji |
| K3, G2, Ga1/Ga2, Śl2, P2, P4, P6 | Wyjścia sterowane | Zasilanie stałe + kontaktron/czujnik meblowy przy zasilaczu | Światło szafy nie wymaga automatyki |
| Termostaty | T1–T6, TH05–TH07 jako czujniki dla HA; TP01–TP06 1-Wire do rozdzielnic | TS01–TS16 przewodowe do listew LS01–LS03; TP jako czujniki NTC termostatów (rurka Ø16) | D7: CO działa bez HA |
| Grzejniki elektryczne parteru | W koncepcji | Usunięte (pozostaje W14 w 2.03 i maty W1, W13) | D7 |
| Wallbox | W8 + W9 zasilone | W8 zasilony; W9 = peszel Ø50 + Cat.6 + miejsce w RG-E | D10 |
| Karnisze | — | N4, N6, N8 + nowy N10 (1.04) | D6 |
| Stacja pogodowa | Rezerwa ANT1 | WS01 (Modbus) + WS02 (wiatr sprzętowo) | D6: alarm wiatrowy działa bez HA |
| Panele | PN1–PN4 z 230 V | Tablety PoE, 230 V tylko jako rezerwa | D9 |
| SATEL ↔ HA | INT-RS Plus (C306) | ETHM-1 Plus (natywna integracja), INT-ORS dla sygnałów do rozdzielnic | Jeden, testowany interfejs |
| Odcięcie wody W7 | Sterowanie z RG/HA | Wyjście SATEL zasilane z akumulatora SATEL | Działa bez HA i bez sieci |
| Okap / kominek | TK01 PT1000 do RG, blokada w HA | TK01 bimetal NC w szereg z cewką K-OK | Blokada sprzętowa |
| HV01, HV02 | Cat.6 z RACK (Modbus TCP / LAN) | RS-485 do GW w R-AUT i RP1 | Lokalny Modbus RTU (D8) |
| AC-Z | RG-Q47 | RPral-Q14 (szyna B2) | Krótszy kabel, zrzut przy wyspie |
| Nowe punkty | — | KL24, KL25, N10, TS01–TS16, LS01–LS03, DET07, DET08, GZ01–GZ04, AGR, WS02, LZ-S, LZ-J, K-OK, ZRZUT, LPS, UZIOM | Braki audytu |
| Nowe kable | — | C412–C451 (bez C446) | Patrz 4.1 |
| ID z E09 nieujęte jako punkt | D1, D2, D3, IP01–IP03, TAR, PER, T1–T6, TH05–TH07, RG, RACK | Patrz kolumna obok | D1–D3 → przedziały LZ; IP01–IP03 → kable C302–C304 przy W8–W10; TAR = GN48; PER = W19; T/TH → TS; RG, RACK → 3.10 |


---

## 5. ODBIORY, TESTY I UZGODNIENIA

### 5.1 Pomiary (PN-HD 60364-6, osoba z uprawnieniami SEP E+D)

| Pomiar | Kryterium | Zakres |
|---|---|---|
| Ciągłość PE i połączeń wyrównawczych | R ≤ 0,2 Ω od GSU/LEP | Wszystkie obwody, LEP 1.14, łazienki, sauna, pergola, jacuzzi |
| Rezystancja izolacji | ≥ 1 MΩ (500 V DC); obwody SELV ≥ 0,5 MΩ (250 V) | Wszystkie obwody przed podłączeniem elektroniki |
| Impedancja pętli zwarcia | Zs ≤ U₀/Ia dla MCB; **dodatkowo w trybie wyspy (EPS)** | Każdy obwód B1/B2; pomiar w obu trybach |
| RCD / RCBO | IΔn, t ≤ 300 ms (typ A, B), test w trybie wyspy | 100 % aparatów |
| Uziom | ≤ 10 Ω | Złącza kontrolne LPS + GSU |
| SPD | Wskaźniki stanu, długość połączeń ≤ 0,5 m | RG-E, RG-A, RACK |
| Okablowanie Cat.6 | Certyfikacja klasy E (permanent link) | 100 % torów, protokół z ID kabli |
| PV | Uoc, Isc, Riso łańcuchów (PN-EN 62446-1) | Każdy łańcuch |

### 5.2 Testy funkcjonalne — „HA-off”, „LAN-off”, „EPS”

Każdy test wykonuje się dla każdej strefy (pomieszczenia) i wpisuje do protokołu z ID punktów.

| Test | Warunek | Oczekiwany wynik |
|---|---|---|
| **HA-off** | Wyłączony HA-SRV | Każdy KL steruje swoimi wyjściami (wł./wył., ściemnianie długim przytrzymaniem, sceny lokalne); MW/CZ/PNO włączają światło wg progów; napędy reagują na klawisze; WIATR podnosi żaluzje; CO grzeje wg termostatów; okap blokowany przez TK01; W7 zamyka się po zalaniu; brama i furtka działają z przycisku/stacji |
| **LAN-off** | Wyłączone SW-A i SW-B | Jak HA-off (moduły nie potrzebują sieci do logiki tej samej rozdzielnicy); lustra wejść: KL6.k2 / KL7.k2 (scena Dobranoc) działają w RPral bez sieci |
| **Switch-DIN-off** | Wyłączony SW-DIN jednej rozdzielnicy | Moduły tej rozdzielnicy działają lokalnie; po włączeniu wracają do HA w ≤ 60 s |
| **EPS** | Wyłączenie QS-G (symulacja zaniku sieci) | Przejście na wyspę ≤ 20 ms; RACK, moduły i SATEL bez restartu; ZRZUT otwiera K-B2 w RPral i RP1 (GN3, GN4, AC-Z, W14, GN43 bez napięcia); sauna W15 bez zasilania; sprężarka PC pracuje, EVU blokuje ją przy SOC < 30 %; po powrocie sieci K-B2 zamykają się po 60 s |
| **Bypass / agregat** | QS-B1 → II, QS-B2 → II, agregat 3F na AGR | Szyna B zasilona z agregatu; RCD działają (pomiar IΔn); N-PE tylko na GSU (sprawdzić brak prądu w PE przy obciążeniu) |
| **PWP** | Naciśnięcie przycisku PWP | QS-G wyłącza się; falownik zatrzymany; brak napięcia AC na wszystkich szynach |
| **Alarm pożarowy** | Pobudzenie DET (test gazem) | SATEL: alarm 24 h, SY01/SY02, STOP AHU (HV02), powiadomienie lokalne przez ETHM |
| **Zalanie** | Zwarcie ZA01–ZA07 kolejno | W7 zamyka się ≤ 15 s; krańcówka W7 → R-AUT IO2.DI07 |
| **Wiatr** | Zwarcie styku WS02 | Wszystkie żaluzje N1, N2, N3, N5, N7 do góry w ≤ 90 s, klawisze zablokowane do zwolnienia styku + 10 min |
| **Blokada kierunków** | Jednoczesne ↑ i ↓ na KL | Napęd wykonuje tylko jeden kierunek (przekaźnik przełączny) |
| **ZRZUT fail-safe** | Odłączenie przewodu ZRZUT (C447/C190) | K-B2 otwiera się (stan bezpieczny) |
| **UPS** | Odłączenie zasilania RACK | Autonomia ≥ 60 min, UPS-OK zmienia stan |

### 5.3 Dokumentacja powykonawcza

Rysunki warstw z naniesionymi rzeczywistymi trasami i przepustami (zdjęcia przed zakryciem z miarką i ID), schematy rozdzielnic, tabela portów patchpaneli, eksport konfiguracji ESPHome/HA/routera/switchy, hasła w kopercie u inwestora, protokoły pomiarów, DTR i karty gwarancyjne.

### 5.4 Uzgodnienia do zamknięcia (przed rozpoczęciem robót)

| # | Temat | Z kim | Termin | Wpływ na specyfikację |
|---|---|---|---|---|
| U1 | Zwiększenie mocy przyłączeniowej do 40 kW (63 A), lokalizacja ZK, przekrój WLZ | OSD (PGE Dystrybucja) | Przed wykonaniem przyłącza | Przy odmowie: zrzuty N (W6, W8, JAC) sterowane z LM01 i limit EV 6 kW |
| U2 | Grzejniki elektryczne parteru usunięte, liczba pętli i stref w CO01–CO03, siłowniki NO | Projektant IS | Przed wylewkami | Liczba siłowników (poz. 17) |
| U3 | Wybór PC i AHU spełniających 2.11 | Inwestor + instalator HVAC | Przed zamówieniem | Mapa rejestrów GW-RA/GW-RP1 |
| U4 | Wybór falownika/BESS spełniającego 2.5 | Inwestor + instalator PV | Przed zamówieniem RG-E | Aparaty RG-Q19/Q22, QS-B1 |
| U5 | Sufit podwieszany parteru (trasy T03–T05) i rewizje LZ-J | Architekt | Przed stanem surowym zamkniętym | Trasy |
| U6 | Stolarka O10 (OKD03) i 3 strefy PV | Architekt / dostawca okien | Przed glifami | Z50 SATEL |
| U7 | PWP i oznakowanie PV, odległości BESS | Rzeczoznawca ppoż. | Przed montażem PV | Lokalizacja przycisku PWP |
| U8 | Projekt LPS (klasa III) i uziom | Projektant LPS | Przed fundamentami (uziom!) | UZIOM, przepusty |
| U9 | Elewacja 1:20 pomieszczenia 1.14 | Projektant + inwestor | Przed zamówieniem obudów | Ewentualne przeniesienie sekcji N R-AUT do RG |
| U10 | Położenia punktów terenowych (E01) | Inwestor / projektant ogrodu | Przed wykopami | Długości T10, T11 |
| U11 | Wysokości przy meblach (szafki nocne, RTV, zabudowa kuchni) | Projektant wnętrz | Przed tynkami | Kolumna h |
