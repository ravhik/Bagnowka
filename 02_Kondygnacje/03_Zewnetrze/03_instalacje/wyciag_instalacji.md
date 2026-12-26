# Wyciąg instalacji — ZEW Teren i ogród — zagospodarowanie działki

> Wygenerowano automatycznie przez `scal_dom.py` (`Srodowisko/narzedzia/ogrod/teren_dom.py`) z `01_Baza_Domu/instalacje/teren_ogrod.yaml`, modelu ogrodu i bazy domu. **Nie edytuj tego pliku ręcznie.**

Opracowanie: E6 — koncepcja ogrodu (architektura krajobrazu, mała architektura, nawadnianie, oświetlenie, sieci w gruncie) rev. J z 2026-12-18 — status: `E6_REV_J_CZEKA_NA_AKCEPTACJE`.

## 0. Kontrola połączeń ogród ↔ dom — OK 14, UWAGA 2, NIE 0
| Nr | Kontrola | Wynik | Ustalenie | Adresat |
|---|---|---|---|---|
| KT-01 | Baza instalacji terenu = model ogrodu E6 (położenia ±1 mm, trasy, moc i kanały grup, kable 24 V, zasilacze, kompletność) | **OK** | 43 punkty, 9 tras, 12 grup, 6 kabli 24 V z RG, 4 zasilacze lokalne, 1 zasilacz w RG — zgodne | — |
| KT-02 | Nawadnianie: sekcje bazy = model; największa sekcja w zasięgu pompy DZ-P | **OK** | 6 sekcji; max 2,41 m³/h przy 4,1 bar ≤ pompa 2,5 m³/h / 4,2 bar | — |
| KT-03 | Obwody terenu istnieją w rejestrze obwodów rev2 (Obwody.csv) | **OK** | 14 obwodów: RG-Q06, RG-Q07, RG-Q08, RG-Q09, RG-Q10, RG-Q11, RG-Q12, RG-Q13, RG-Q14, RG-Q18, RG-Q40, RG-Q41, RG-Q42, RPral-Q14 | — |
| KT-04 | Obwody w obliczeniach PT02 (obliczenia_pt2.py) = rejestr rev2: numer i odbiór, zabezpieczenie, przekrój | **OK** | sprawdzono 9 obwodów z obliczeń PT02 (w tym 9 z zabezpieczeniem i przekrojem) — zgodne z rev2 | — |
| KT-05 | Moc opraw ogrodu na obwodach ≤ moc obwodu przyjęta w rev2 | **OK** | RG-Q12: 190,0 W (rev2 0,4 kW, RCBO B10); RG-Q42: 148,5 W (rev2 0,3 kW, RCBO B10); moc bez strat zasilaczy 24 V | — |
| KT-06 | Sondy PC: liczba i głębokość = katalog; odległości S-01 (model ogrodu) | **OK** | 3 × 100 m (katalog HVAC-PC-12: 3 × 100 m); kryteria S-01: 39 odległości + 3 rozstawów — wszystkie spełnione | — |
| KT-07 | Przejście rur solanki trafia w ścianę pomieszczenia kolektora SOL (poza trzpieniem T-0.8, podejście pod płytą do SOL) | **OK** | przejście x 1400 (pom. 1.14); kolektor SOL x 1850…2450 (pom. 1.14, podejście pod płytą 450 mm) | — |
| KT-08 | Linia ogrodowa i dolewka ZD wychodzą z pomieszczenia, w którym wod_kan.yaml ma zawór „wyjście ogród” | **OK** | WYJ-OG i DOL — pom. 1.14; wod_kan.yaml: ZS1 (1.14, Zawór czerpalny serwisowy + napełnianie CO + wyjście ogród z podlicznikiem ogrodowym WM-OG (stacja WODA na ścianie płd., przed zmiękczaczem)) | — |
| KT-09 | Kanalizacja do zbiornika szczelnego startuje w osi pionu (budynek.yaml) | **OK** | KS-ZB x 11900, pion KS1 x 11900 (pom. 1.03) | — |
| KT-10 | Przepusty instalacji ogrodu przez ściany parteru: w polu jednej ściany, poza trzpieniami (17 miejsc) | **OK** | wszystkie przepusty w polu jednej ściany | — |
| KT-11 | Obrys budynku wg projektu konstrukcyjnego: lico ocieplenia w modelu domu = PW K K-2 (±10 mm), obrys w modelu ogrodu = model domu + warstwa wykończeniowa (±1 mm) | **OK** | 22 odcinków elewacji parteru zgodnych z liniami ocieplenia PW K K-2; ogród: obrys z modelu domu (src.obrys_domu), średnia odchyłka 0,0 mm; rev. H brała lica z PB A01 (do 13 cm dalej od domu) — decyzja inwestora 2026-12-18: wymiary budynku wg PW K | — |
| KT-12 | Moduły boneIO w RG: rezerwa ≥ 30 % na moduł (standardy.yaml), kanały PWM ogrodu = elektryka_sh.yaml = model | **OK** | RG/IO1 DO 10/32 (rezerwa 68,8 %); RG/IO2 DO 15/32 (rezerwa 53,1 %); RG/PWM1 CH 5/8 (rezerwa 37,5 %); RG/PWM2 CH 4/8 (rezerwa 50,0 %); RG/PWM3 CH 3/8 (rezerwa 62,5 %); zwolnione przez E6: RG/IO1.DO03, RG/IO1.DO04, RG/IO1.DO06, RG/IO3.DO07, RG/IO3.DO08 | — |
| KT-13 | Grupy oświetlenia ogrodu ściemniane w scenach E6 mają sprzęt do ściemniania zgodny ze standardem domu (24 V → PWM boneIO, 230 V → Shelly TE) | **OK** | 11 z 12 grup ściemnianych w scenach (5–60 %) — wszystkie na kanałach PWM: RG/PWM1 5/8 kan., strony 5,3 / 0,4 A ≤ 10 A; RG/PWM2 4/8 kan., strony 0,2 / 0,0 A ≤ 10 A; RG/PWM3 3/8 kan., strony 0,0 / 0,0 A ≤ 10 A; klawisz KL-T na RG/PWM2.IN1–IN4 (L1 bez LAN i HA) | — |
| KT-14 | Jednostka AC-Z: położenie rev2 mieści się w obrysie z modelu ogrodu | **OK** | rev2 (18300, -10400), obrys ogrodu [18100, -10850, 18450, -9950]; nad jednostką kinkiet EL5 (WE-E6-29) | — |
| KT-15 | Odwołania bazy do rejestru zmian E6 istnieją; stan wdrożenia zmian w projektach domu | **UWAGA** | rejestr 58 poz. (WE 30, WS 18, WK 10), baza odwołuje się do 48; wdrożone w bazie domu: moduły RG/PWM1–3, zwolnione wyjścia RG/IO1 i RG/IO3 (elektryka_sh.yaml), obwody obliczeń PT02 (KT-04); pozostałe zmiany WE/WS/WK nie są jeszcze w tomach PT02 — czekają na akceptację E6 rev. J | inwestor (akceptacja E6) → projektanci WE / IS / konstruktor |
| KT-16 | Standardy ogrodu = standardy domu: 12 technicznych, 4 rysunkowych (standardy.yaml, katalog, standard.yaml CAD, skille) | **UWAGA** | wymiary budynku wg projektu konstrukcyjnego — KT-11 OK OK; ±0,00 = 154,00 m n.p.m., osie 1/A — e6.ZERO = 154,00 OK; osie konstrukcyjne 1–6 — 6 osi, odchyłka max 3 mm OK; sterowniki z katalogu domu: LED 24 V → boneIO ESP Dimmer LED gen2, 230 V → Shelly Pro Dimmer 2PM — RG/PWM1–3: boneIO Dimmer LED 8CH; w katalogu: SH-BONEIO-PWM OK; barwa 2700–3000 K (dekoracyjne do 1800 K), CRI ≥ 90 — oprawy 2200, 2700 K, CRI ≥ 90 OK; spadek napięcia oświetlenia ≤ 3 %, ρ Cu jak w obliczeniach domu — od zasilacza do najdalszej oprawy: max 2,80 %, ρ = 0.0185 OK; reguła D2 zasilania LED: z rozdzielnicy kabel ≤ 3×2,5 mm² i ΔU ≤ 3 %, dalej zasilacz lokalny + wzmacniacz PWM (bez grubych przewodów do opraw) — A: 6 kabli, max 1.5 mm²; C: LZ-SL2, LZ-SL3, LZ-SL4, LZ-PG OK; RCD 30 mA na obwodach gniazd i oświetlenia — 14 obwodów terenu — wszystkie 30 mA OK; kable w gruncie YKY w rurach osłonowych — kable 24 V w wykopach: YKY OK; lokalna autonomia L1: klawisz i wyjście w tej samej rozdzielnicy, bez LAN i HA — KL-T na RG/PWM2.IN1–IN4, oświetlenie tarasu na RG/PWM2 OK; rezerwy modułów ≥ 30 % — KT-12 OK OK; rewizja karty strefy = model — teren.yaml rev. J, model rev. J OK; pismo Arial / Arial Bold — arial.ttf, arialbd.ttf OK; tabelka: pola INWESTOR … FORMAT, pola podpisów puste — komplet OK; najmniejszy napis ≥ 1,8 mm na papierze — 2170 z 3723 napisów w 14 arkuszach mniejsze NIEZGODNE; warstwy wg standardu (branża–element, PN-EN ISO 13567) — wszystkie ze standardu OK | projektant ogrodu (arkusze E6) |

## 1. Elektryka i Smart Home — punkty (23)
Rozdzielnica: RG w 1.14 wg propozycji G3 (sekcje RG-E / RG-A, N / B1). Przepusty pozostają w 1.15. Długości E6 od starej RG do przeliczenia po Q-K3.

| ID | Rodzaj | X, Y [mm] | h [mm] | Pom. | Obwód | Sterowanie / kabel | Zastępuje (rev2) | Rejestr | Opis |
|---|---|---|---|---|---|---|---|---|---|
| `GN-W1` | gniazdo na elewacji | 8080, -4000 | 400 | 1.15 | RG-Q14, RG-Q13 | — | GZ01, ŚW1 | WE-E6-19, WE-E6-57 | wnęka wejściowa, ściana boczna (lico garażu), na lewo od doświetla Dz1: podwójne IP44 z klapką; jedno stałe (RG-Q14), drugie sterowane — świąteczne (RG-Q13); rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.3) |
| `GN-W2` | gniazdo na elewacji | 13440, -4000 | 400 | 1.04 | RG-Q14, RG-Q13 | — | GZ01, ŚW1 | WE-E6-19, WE-E6-57 | wnęka wejściowa, ściana boczna skrzydła wsch., naprzeciw GN-W1: jak GN-W1; rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.4) |
| `GN-K1` | gniazdo na elewacji | 8800, -15400 | 450 | 1.09 | RG-Q08 | — | GN48 | WE-E6-20 | taras, ściana zach. salonu, po lewej stronie kanapy: podwójne IP44 z klapką |
| `GN-K2` | gniazdo na elewacji | 8800, -17690 | 450 | 1.09 | RG-Q08 | — | GN48 | WE-E6-20, WE-E6-57 | taras, ściana zach. salonu, po prawej stronie kanapy: podwójne IP44 z klapką; za puszką narożnik ocieplenia — przepust przez mur SZ5 na y −17,25, kabel 0,44 m w warstwie EPS do puszki na bloczku montażowym (rev. I, KT-10) |
| `GN-T` | gniazdo na elewacji | 5080, -13660 | 1100 | 1.11 | RG-Q08 | — | GN48 | WE-E6-20 | filar między drzwiami kuchni O7 i HS jadalni O6, w polu lameli, nad skrzynią-siedziskiem: podwójne IP44 |
| `W19` | zasilanie pergoli 3F | 5080, -13660 | 2500 | 1.11 | RG-Q07, RG-Q12 | — | W19 | WE-E6-27, WE-E6-58 | puszka IP65 3F pod belką pergoli: L1 silniki dachu; L2 rolety ZIP; L3 promiennik 2 kW; przewód wiatru/deszczu z WS01/WS02. Rev. J: obok W19 puszka LZ-PG — zasilacz 24 V IP67 240 W + wzmacniacz PWM 4 kan. dla PG1, PG2, girlandy i EL3; z RG przez ten sam przepust YDY 3×1,5 (RG-Q12 przez przekaźnik) i Cat.6 (sygnał PWM2) |
| `GL-P` | głośniki pergoli 2 szt. | 5080, -13660 | 2550 | 1.11 | — | — | — | WE-E6-28 | 2 głośniki w belce pergoli przy domu, skierowane na taras; kabel głośnikowy 2 × 2,5 mm² do salonu 1.09 przez przepust przy W19 (decyzja inwestora) |
| `SL1` | słupek ogrodowy | -4150, 150 | — | teren | RG-Q09 | — | ROB | WE-E6-22 | przy drewutni: 2 × 230 V, w tym stacja robota koszącego ROB; kran ZO1 (wodociąg) |
| `SL2` | słupek ogrodowy | 4000, -30550 | — | teren | RG-Q14, RG-Q12 | — | GZ04 | WE-E6-23, WE-E6-58 | przy placu zabaw (później palenisko): 2 × 230 V (RG-Q14) + zasilacz 24 V IP67 60 W i wzmacniacz PWM (sygnał Cat.6 z RG/PWM3; 230 V z RG-Q12): OG3.1–3.3, OG2.2, OG2.3, OG5.2, OG5.3 (rev. J, reguła D2) |
| `SL3` | słupek ogrodowy | 100, -13610 | — | teren | RG-Q14, RG-Q06, RG-Q12 | — | GZ03, JAC | WE-E6-24, WE-E6-25, WE-E6-58 | przy grillu: 2 × 230 V (RG-Q14) + osobne gniazdo jacuzzi 16 A (RG-Q06) + zasilacz 24 V IP67 40 W i wzmacniacz PWM 3 kan. (RG/PWM1, PWM3): OG3.4, OG3.5, OG2.1, OG5.1, OG4.4; kran ZO2 (wodociąg) (rev. J) |
| `SL4` | słupek ogrodowy | 15500, -26750 | — | teren | RG-Q14, RG-Q12 | — | ŚW2 | WE-E6-26, WE-E6-58 | przy szklarni: 2 × 230 V + zasilanie szklarni (RG-Q14, kabel ok. 42 m, 4 mm² ze względu na spadek napięcia) + zasilacz 24 V IP67 40 W i wzmacniacz PWM (RG/PWM3): OG2.4–2.6, LED SZK; kran ZO3 (deszczówka) (rev. J) |
| `JAC` | gniazdo jacuzzi 16 A w słupku SL3 | 100, -13610 | — | teren | RG-Q06 | — | JAC | WE-E6-25 | jacuzzi dmuchane Ø 2,0 m pod pergolą (środek -0,10; -16,76), gniazdo 2,16 m od brzegu; kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); osobny wyłącznik 16 A i RCD 30 mA |
| `KL-T` | klawisz scen oświetlenia ogrodu (4 pola) | 4620, -13660 | 1100 | 1.11 | — | RG/PWM2.IN1–IN4 | — | WE-E6-56 | filar między drzwiami kuchni O7 i HS jadalni O6, na lewo od GN-T: Kolacja, Jacuzzi, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta); L1 — bez LAN i HA steruje kanałami RG/PWM2 |
| `ROB` | stacja robota koszącego | -4211, -650 | — | teren | RG-Q09 | — | ROB | WE-E6-22 | w rabacie zach., zasilana ze słupka SL1 |
| `BW` | napęd bramy przesuwnej | 1600, 6890 | — | teren | RG-Q40 | RG/IO1.DO10 impuls; DI04 krańcówka BW-S • C312, C313 | BW, BW-S | WE-E6-42 | brama przesuwna samonośna 4,00 + fotokomórki |
| `FT/VD` | słupek furtki | 10055, 7270 | — | teren | RG-Q41 | zwolnienie zamka: przekaźnik FT (PoE) lub RG/IO1.DO11 • C309 (PoE z RACK), C310, C434 | FT, FT-Z, LIST | WE-E6-42 | zamek FT-Z, wideodomofon IP SIP PoE z klawiaturą kodową i otwieraniem telefonem (P-233), obraz i rozmowa na panelu HA1, wrzutnik LIST (SATEL Z46), podświetlany numer domu |
| `ZK/FO` | złącze OSD i wejście światłowodu | -4910, 6970 | — | teren | WLZ | C308 YKY 5×16 w rurze Ø110; C307 HDPE Ø40 | ZK, FO | WE-E6-42 | złącze kablowo-pomiarowe ZK i wejście światłowodu w słupku narożnym ogrodzenia |
| `SZ` | sonda poziomu szamba | 18800, 3600 | — | teren | — | RG/IO1.DI06 (próg 80 %) + AI przez GW-RG • C314 | SZ | WE-E6-42 | przetwornik 4–20 mA / 0–10 V, 24 V |
| `SZ-R` | rezerwa pompowni ścieków | 21000, 2500 | — | teren | RG-Q11 | C315 | SZ-R | — | kabel w skrzynce IP65 przy zbiorniku szczelnym — rev2, w E6 bez zmian (położenie robocze rev2) |
| `DZ-P` | pompa zatapialna w zbiorniku deszczówki | 15900, -27900 | — | teren | RG-Q10 | zezwolenie RG/IO3.DO10; suchobieg — pływak w pompie • C316 ok. 46 m, 3 × 4 mm² | DZ-P | WE-E6-39 | punkt pracy 2,5 m³/h przy 4,2 bar, filtr 120 mesh, regulator 1,5 bar dla sekcji kroplujących (WS-E6-15) |
| `DZ-S` | pływak poziomu deszczówki | 15900, -27900 | — | teren | — | RG/IO1.DI07 (minimum → dolewka DOL) • C317 | DZ-S | WE-E6-39 | NO, 24 V |
| `NAW` | studzienka elektrozaworów nawadniania | 16200, -26850 | — | teren | RG-Q18 | RG/IO3.DO01–DO06 przez TR-NAW 24 V AC • C318 ok. 45 m, 8 żył (6 zaworów, wspólna, rezerwa) | NAW | WE-E6-40 | 6 sekcji (rev2: 8); pokrywa 60 × 40 w pasie technicznym przy szklarni; przyłącze sprężarki na zimę |
| `GRUNT` | czujnik wilgotności gruntu | 9900, -20400 | — | teren | — | RG/IO1.DI08 — blokada nawadniania sprzętowo w ESPHome RG • C319 | GRUNT | WE-E6-41 | środek trawnika głównego, wzdłuż trasy kabli, poza słońcem odbitym od szyb |

## 2. Oświetlenie ogrodu — grupy sterowane (12)
| Grupa | Nazwa | Moc [W] | Obwód | Zasilanie | Elementy | Wyjście sterujące | Rejestr |
|---|---|---|---|---|---|---|---|
| `LB` | LED nad bramą garażową | 52.8 | RG-Q42 | ZAS-G1 w RG (A) | profil 5,5 m w nadprożu | RG/PWM1.CH1 | WE-E6-30 |
| `LW` | LED we wnęce wejściowej | 36.7 | RG-Q42 | ZAS-G1 w RG (A) | profil 5,2 m w podsufitce +2,30 | RG/PWM1.CH2 | WE-E6-31 |
| `DOJ` | dojście i chodnik | 21.0 | RG-Q42 | ZAS-G1 w RG (A) + LZ-SL3 (OG4.4) | OG1.1, OG1.2, OG4.4, OG6.1–6.3 (6 opraw) | RG/PWM1.CH3 | WE-E6-32, WE-E6-33 |
| `DRF` | graby i świdośliwy od frontu | 18.0 | RG-Q42 | ZAS-G1 w RG (A) | OG3.6–3.9 | RG/PWM1.CH4 | WE-E6-35, WE-E6-36 |
| `ELW` | kinkiety na ścianie wsch. | 10.0 | RG-Q42 | ZAS-G1 w RG (A) | EL4, EL5 | RG/PWM1.CH5 | WE-E6-29 |
| `PG1` | LED pergoli | 100.1 | RG-Q12 | LZ-PG przy W19 (C) | LED w belkach płn. i płd., 20,0 m | RG/PWM2.CH1 | — |
| `PG2` | reflektory stołu | 12.0 | RG-Q12 | LZ-PG przy W19 (C) | PG2.1, PG2.2 | RG/PWM2.CH2 | — |
| `EL` | kinkiety od ogrodu | 10.0 | RG-Q42 | ZAS-G1 w RG (A | EL1, EL3 | RG/PWM2.CH3 | WE-E6-29 |
| `GIR` | girlanda | 12.1 | RG-Q12 | LZ-PG przy W19 (C) | girlanda 24 V 2200 K, 10,1 m | RG/PWM2.CH4 | — |
| `DRO` | drzewa w ogrodzie | 26.0 | RG-Q12 | LZ-SL2 | OG3.1–3.5 (3 brzozy, graby G3, G5) | RG/PWM3.CH1 | WE-E6-35 |
| `TRA` | hortensje | 27.0 | RG-Q12 | LZ-SL2 | OG2.1–2.6, OG5.1–5.3 (9 opraw) | RG/PWM3.CH2 | WE-E6-34 |
| `SZK` | szklarnia | 12.8 | RG-Q12 | LZ-SL4 (C) | LED w kalenicy szklarni 3,2 m | RG/PWM3.CH3 | WE-E6-37 |

Kinkiety na elewacji (przepust przez ścianę domu):

| ID | X, Y [mm] | h [mm] | Pom. | Grupa | Opis |
|---|---|---|---|---|---|
| `EL1` | 13250, -17780 | 2150 | 1.09 | EL | lamele między wyjściem z salonu i z sypialni; rev. I: 0,31 m na zach. od osi ściany nośnej SW18 (rev. H: w osi SW18, x 13,56) |
| `EL3` | 5080, -13660 | 2000 | 1.11 | EL | lamele tarasu głównego między drzwiami kuchni a HS jadalni, nad GN-T |
| `EL4` | 18100, -7000 | 2150 | 1.04 | ELW | ściana wsch. między oknami 1.04 i 1.05 |
| `EL5` | 18100, -10500 | 2150 | 1.05 | ELW | ściana wsch. między oknami 1.05 i 1.06, nad jednostką AC-Z — stożek światła pada na jej wierzch |

## 3. Kanały modułów boneIO w RG związane z terenem (rev2 → E6)
| Moduł | Kanał | rev2 | E6 rev. J |
|---|---|---|---|
| RG/IO1 | DO03 | OG1 | wolne (rev. I: DOJ na RG/PWM1.CH3) |
| RG/IO1 | DO04 | EL | wolne (rev. I: EL na RG/PWM2.CH3) |
| RG/IO1 | DO05 | OG2 | 230 V RG-Q12 do zasilaczy lokalnych LZ-SL2…SL4, LZ-PG (rev. J, reguła D2) |
| RG/IO1 | DO06 | OG3 | wolne (rev. I: DRO na RG/PWM3.CH1) |
| RG/IO1 | DO07 | ŚW1 + ŚW2 | gniazda sterowane w GN-W1 / GN-W2 (RG-Q13) |
| RG/IO1 | DO10 | BW impuls | bez zmian |
| RG/IO1 | DO11 | FT zwolnienie | bez zmian |
| RG/IO1 | DI04 | BW-S | bez zmian |
| RG/IO1 | DI06 | SZ (próg) | bez zmian |
| RG/IO1 | DI07 | DZ-S | bez zmian (pływak przeniesiony z ZD) |
| RG/IO1 | DI08 | GRUNT | bez zmian (czujnik przeniesiony) |
| RG/IO3 | DO01 | NAW1 | sekcja S1 |
| RG/IO3 | DO02 | NAW2 | sekcja S2 |
| RG/IO3 | DO03 | NAW3 | sekcja S3 |
| RG/IO3 | DO04 | NAW4 | sekcja S4 |
| RG/IO3 | DO05 | NAW5 | sekcja S5 |
| RG/IO3 | DO06 | NAW6 | sekcja S6 |
| RG/IO3 | DO07 | NAW7 | wolne |
| RG/IO3 | DO08 | NAW8 | wolne |
| RG/IO3 | DO09 | DOL | bez zmian |
| RG/IO3 | DO10 | DZ-P zezwolenie | bez zmian |
| RG/IO3 | DI01 | WM wodomierz | bez zmian |
| RG/PWM1 | CH1 | — (nowy moduł) | LB |
| RG/PWM1 | CH2 | — (nowy moduł) | LW |
| RG/PWM1 | CH3 | — (nowy moduł) | DOJ |
| RG/PWM1 | CH4 | — (nowy moduł) | DRF |
| RG/PWM1 | CH5 | — (nowy moduł) | ELW |
| RG/PWM2 | CH1 | — (nowy moduł) | PG1 |
| RG/PWM2 | CH2 | — (nowy moduł) | PG2 |
| RG/PWM2 | CH3 | — (nowy moduł) | EL |
| RG/PWM2 | CH4 | — (nowy moduł) | GIR |
| RG/PWM2 | IN1 | — (nowy moduł) | KL-T Kolacja |
| RG/PWM2 | IN2 | — (nowy moduł) | KL-T Jacuzzi |
| RG/PWM2 | IN3 | — (nowy moduł) | KL-T Przyjęcie |
| RG/PWM2 | IN4 | — (nowy moduł) | KL-T wyłącz |
| RG/PWM3 | CH1 | — (nowy moduł) | DRO |
| RG/PWM3 | CH2 | — (nowy moduł) | TRA |
| RG/PWM3 | CH3 | — (nowy moduł) | SZK |

Kable 24 V z RG (ΔU od zasilacza do najdalszej oprawy):

| Kabel | Przewód | Dł. [m] | Do | Kanały | ΔU [%] | Trasa |
|---|---|---|---|---|---|---|
| `K24-ZACH` | YKY 3×1,5 | 10.6 | OG6 | RG/PWM1.CH3 | 0.62 | przepust K-Z → K-OG6, K-OG6b |
| `K24-F` | YKY 4×1,5 | 20.7 | OG1, OG3.6–3.9 | RG/PWM1.CH3, RG/PWM1.CH4 | 2.49 | przez dom → przepust K-F → K-F, K-F2, K-F3 |
| `K24-EL1` | YDY 3×1,5 | 31.7 | EL1 | RG/PWM2.CH3 | 0.68 | przez dom → przepust EL1 |
| `K24-ELW` | YDY 3×1,5 | 26.7 | EL4, EL5 | RG/PWM1.CH5 | 1.19 | przez dom → przepusty EL4, EL5 |
| `K24-LB` | YDY 3×1,5 | 12.3 | LB | RG/PWM1.CH1 | 2.78 | garaż → nadproże bramy |
| `K24-LW` | YDY 3×1,5 | 17.8 | LW | RG/PWM1.CH2 | 2.8 | przez dom → podsufitka wnęki |

Zasilacze 24 V DC w RG:

| Zasilacz | Moc [W] | Obwód 230 V | Moduł | Obciążenie [W] |
|---|---|---|---|---|
| `ZAS-G1` | 240 | RG-Q42 | RG/PWM1–3 (wejścia zasilania) | 142.5 |

## 4. Trasy kablowe (9)
| Trasa | Start X, Y [mm] | Pom. (przepust) | Dł. [m] | Do | Opis |
|---|---|---|---|---|---|
| `K-Z` | -340, -6500 | 1.15 | 10.5 | SL1, ROB | z RG przez ścianę zach. garażu — przepust zbiorczy na y −6,50 (rev. H: y −7,00 na styku SZ9 i SW01c), wzdłuż rabaty zach. do słupka SL1; w tym samym przepuście K-SL3 i kable 24 V K24-SL2, K24-SL4, K24-ZACH |
| `K-P` | -2700, -6500 | — (odgałęzienie) | 38.5 | SL3-SL4 korytarz, SL4, NAW, DZ-P, GRUNT | odgałęzienie od K-Z: korytarz zach. (x −2,70) i wzdłuż tarasu (y −20,30) do pasa technicznego przy szklarni |
| `K-SL2` | 4000, -20300 | — (odgałęzienie) | 10.2 | SL2 | odgałęzienie od K-P do słupka przy placu zabaw |
| `K-SL3` | -340, -6500 | 1.15 | 8.0 | SL3, JAC | rev. I: z RG przez przepust K-Z w garażu (rev. H: przez naroże SZ9/SZ19 w 1.14, za szafą RACK), pod chodnikiem x −0,55 do słupka przy grillu; od y −10,12 w jednym wykopie z wodą |
| `K-F` | 8600, -4440 | 1.01 | 22.3 | OG1, DRF front | oprawy frontu: wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; rev. I: kabel 24 V K24-F z RG/PWM1 |
| `K-F2` | 11700, 5450 | — (odgałęzienie) | 3.1 | OG3.6 | pod dojściem w rurze osłonowej: grab na wyspie |
| `K-F3` | 11700, -1900 | — (odgałęzienie) | 7.1 | OG3.9 | do świdośliwy na trawniku frontowym |
| `K-OG6` | -2700, -5600 | — (odgałęzienie) | 1.2 | OG6 | odgałęzienie od K-Z do grzybków w rabacie zach. |
| `K-OG6b` | -3900, -2050 | — (odgałęzienie) | 7.0 | OG6.1, OG6.2, OG6.3 | kabel w rabacie zach. x −3,90 |

## 5. WOD-KAN, deszczówka i nawadnianie (11 punktów)
| ID | Rodzaj | X, Y [mm] | Pom. | Rejestr | Opis |
|---|---|---|---|---|---|
| `WYJ-OG` | wyjście linii ogrodowej z domu | 400, -9900 | 1.14 | WS-E6-07 | przez ścianę płd. 1.14 (PW IS: x 2,20 — pod ścianą kuchni); z zaworu ZS1 / zestawu wodomierzowego WODA |
| `SO` | studzienka z zaworem odcinającym i spustem | 400, -10120 | teren | WS-E6-07 | rozdział na ZO2 (pod chodnikiem x −0,80) i ZO1 (x −1,75) |
| `ZO1` | kran ogrodowy — wodociąg | -4150, 150 | teren | WS-E6-08 | w słupku SL1 przy drewutni |
| `ZO2` | kran ogrodowy — wodociąg | 100, -13610 | teren | WS-E6-09 | w słupku SL3 przy grillu; także napełnianie jacuzzi |
| `ZO3` | kran ogrodowy — deszczówka (pompa DZ-P) | 15500, -26750 | teren | WS-E6-10 | w słupku SL4 przy szklarni; tabliczka „woda nie do picia” |
| `NAW` | studzienka zaworów nawadniania | 16200, -26850 | teren | WS-E6-11 | 6 elektrozaworów 24 V AC, zasilanie z DZ-P (deszczówka) |
| `ZD` | zbiornik deszczówki 6 m³ | 15900, -27900 | teren | WS-E6-03 | Ø 2,2 m, właz w pasie żwirowym przy szklarni; pompa DZ-P i pływak DZ-S; przelew do RZ |
| `DOL` | dolewka wody z sieci do ZD | 700, -9900 | 1.14 | WS-E6-06 | PE 25 z elektrozaworu DOL w 1.14 (rev2: 2,25; −8,95, RG/IO3.DO09), korytarz zach. i płd. do ZD, ok. 38 m; rev. I: wyjście x 0,00 → 0,70 (x 0,00 biegło wzdłuż muru SZ9) |
| `RZ` | płaski drenaż rozsączający 5 | 11000, -27500 | teren | WS-E6-05 | w żwirze pod trawnikiem; dno P152,81 = 0,41 m nad wysoką wodą gruntową |
| `KS-ZB` | kanalizacja sanitarna do zbiornika szczelnego | 11900, -4280 | 1.03 | WS-E6-16 | z pionu KS1 (1.03) prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba; 1,5 m od naroża ławy skrzydła wsch. |
| `SZAMBO` | zbiornik szczelny | 18800, 3600 | teren | — | 3,2 × 2,8 m wg PW IS; sonda poziomu SZ |

Kanalizacja deszczowa: 2 × Ø160, spadek 1 %, ok. 100.2 m, rury spustowe RS1, RS2, RS3, RS4, RS5, RS6, RS7, RS8, RS9, RS10 — wschodni (RS2, RS10, RS4, RS5, RS6) i zachodni (RS1, RS3, RS7–RS9, pergola); start P153,45, wlot do ZD P152,98; PE zgrzewana przy drzewach bliżej niż 2,5 m. Linia ogrodowa z 1.14: 19.4 m. Pompa DZ-P: 2.5 m³/h przy 4.2 bar.

| Sekcja | Zakres | Rodzaj | q [m³/h] | p [bar] | Uwagi |
|---|---|---|---|---|---|
| S1 | trawnik zachodni | 15 zraszaczy | 1.41 | 4.1 | — |
| S2 | trawnik wschodni i frontowy | 17 zraszaczy | 2.41 | 4.1 | — |
| S3 | rabaty | linia kroplująca | 1.0 | 2.5 | — |
| S4 | rośliny sucholubne | linia kroplująca | 0.07 | 2.5 | otwierać razem z S5 albo zbiornik przeponowy (mały przepływ) |
| S5 | drzewa i żywopłot | pętle i linie kroplujące | 0.53 | 2.5 | — |
| S6 | jadalne i winorośl | linia kroplująca | 0.42 | 2.5 | — |

## 6. Dolne źródło pompy ciepła (HVAC-PC-12)
| ID | X, Y [mm] | Głębokość [m] | PW IS (było) | Rejestr |
|---|---|---|---|---|
| `SG1` | 2500, -22600 | 100 | 1800, -27200 | WS-E6-01 |
| `SG2` | 10500, -22600 | 100 | 10000, -28300 | WS-E6-01 |
| `SG3` | 18500, -22600 | 100 | 17800, -27200 | WS-E6-01 |

Kolektor w gruncie (1400, -22600) — pień solanki x 1,40 — rowy 29,8 m (PW IS 45,9 m); przejście do domu (1400, -9900, pom. 1.14) → SOL; rowy 29.8 m.

## 7. Klimatyzacja
`AC-Z` obrys [18100, -10850, 18450, -9950] (pom. 1.05), obwód RPral-Q14 — jednostka zewn. multi-split na wsporniku, ściana wsch.; nad nią kinkiet EL5 (WE-E6-29); w E6 bez gniazda serwisowego GZ02 (WE-E6-21: inwestor nie chce gniazd na elewacji).

## 8. Konstrukcja i architektura (WK)
| Nr | Temat | Adresat |
|---|---|---|
| WK-E6-43 | teren ogrodu nawieziony do P153,88–153,95 (ok. 315 m³ + 69 m³ ziemi urodzajnej) | autor PB |
| WK-E6-44 | cokół — izolacja przeciwwodna i XPS min. +0,30 nad nowym terenem | autor PB |
| WK-E6-45 | podmurówka oporowa przy ogrodzeniu zach., płd., wsch. (ok. 107 m) | konstruktor |
| WK-E6-46 | pergola 10,25 × 4,11: belka na ścianie kuchni i jadalni, 4 słupy, konsole termoizolacyjne | konstruktor |
| WK-E6-47 | płyta C20/25 12 cm pod jacuzzi (≈ 4 kN/m²) | konstruktor |
| WK-E6-48 | bruzda na profil LED nad bramą i w podsufitce wnęki + przepust kabla, przed tynkowaniem | konstruktor |
| WK-E6-49 | słupki szpaleru winorośli wbijane max 0,80 m (stopa podmurówki −0,95), po sondach PC | konstruktor |
| WK-E6-50 | posadowienie ZG (wkręty) i szklarni (cokół) | konstruktor |
| WK-E6-51 | kotwy huśtawki i wieży ≥ 4,0 m od sondy SG1 | konstruktor |
| WK-E6-52 | obrys budynku w ogrodzie wg PW K (lico = rdzeń + EPS 20/25 cm + 2 cm); rev. H brała lica z PB A01 (do 13 cm dalej) | autor PB + konstruktor (informacyjnie) |

## 9. Rejestr zmian międzybranżowych E6 rev. J (58 pozycji, z `E6_rejestr_zmian.csv`)
| Rejestr | Nr | ID | Element | Zmiana | Uzasadnienie |
|---|---|---|---|---|---|
| WS | WS-E6-01 | SG1–SG3 | sondy PC (S-01, site.py) | (1,80; -27,20) / (10,00; -28,30) / (17,80; -27,20) → (2,50; -22,60) / (10,50; -22,60) / (18,50; -22,60) | bliżej budynku; wszystkie kryteria S-01 spełnione (bez zmian od rev. C) |
| WS | WS-E6-02 | COLL, SOL_IN | rowy i przejście rur solanki | pień x = 1,40; przejście (1,70; -9,88) → (1,40; -9,90); rowy 45,9 → 29,8 m | krótsze trasy |
| WS | WS-E6-03 | ZD | zbiornik deszczówki 6 m³ | (-2,90; -19,30) → (15,90; -27,90), właz w pasie żwirowym przy szklarni | uwaga inwestora: deszczówka bliżej szklarni |
| WS | WS-E6-04 | kanalizacja deszczowa | dwa kolektory Ø160, spadek 1 % | wschodni 45 m (RS2, RS10, RS4, RS5, RS6) i zachodni 47 m (RS1, RS3, RS7–RS9, pergola); razem z odgałęzieniami 80 → 101 m | start P153,45, wlot do ZD P152,98; rev. E: rura z naroża garażu (RS2) pod połączeniem z podjazdem i pod dojściem (x 10,50), ≥ 1,5 m od świdośliwy |
| WS | WS-E6-05 | RZ | skrzynki rozsączające → płaski drenaż 3 × 5,2 m w żwirze | (-2,90; -23,00) → (11,00; -27,50) (rev. F: (11,40; -29,30)) | dno P152,81, czyli 0,41 m nad wysoką wodą gruntową (wymagane 0,40); skrzynki h 0,42 nie zachowałyby zapasu; rev. G: 1,8 m na płn., ≥ 2,8 m od korzeni żywopłotu |
| WS | WS-E6-06 | DOL | dolewka z sieci PE 25 | trasa 38 m: korytarz zachodni i południowy do ZD; rev. I: wyjście z 1.14 x 0,00 → 0,70 | skutek przeniesienia ZD; rev. I: x 0,00 biegło wzdłuż muru SZ9 (KT-10) |
| WS | WS-E6-07 | linia ogrodowa, SO | wyjście z 1.14 i studzienka | x = 2,20 → x = 0,40; SO (2,20; -10,80) → (0,40; -10,12); rev. F: odcinek do SL3 pod chodnikiem (x −0,80) | w PW IS linia x = 2,20 biegła pod ścianą kuchni (lico x = 2,16 wg PW K); rabata kuchenna zostaje wolna dla lilaka |
| WS | WS-E6-08 | ZO1 | kran przy drewutni (słupek SL1) | (5,20; 2,60) → (-4,15; 0,15) | miejsce wskazane przez inwestora |
| WS | WS-E6-09 | ZO2 | kran przy grillu (słupek SL3) | (8,20; -19,30) → (0,10; -13,61) | miejsce wskazane przez inwestora; także napełnianie jacuzzi |
| WS | WS-E6-10 | ZO3 | kran przy szklarni (słupek SL4), deszczówka z pompy DZ-P | (-3,20; -11,50) → (15,50; -26,75) | miejsce wskazane przez inwestora; tabliczka „woda nie do picia” |
| WS | WS-E6-11 | NAW | studzienka 6 zaworów (rev. F: 4) | (0,86; -19,92) → (16,20; -26,85), pokrywa 60 × 40 | rev. G: dwie nowe sekcje kroplujące (S4 sucholubne, S5 drzewa i żywopłot); przyłącze sprężarki na zimę |
| WS | WS-E6-12 | kanalizacja deszczowa przy drzewach | rura Ø160 na odcinkach bliżej niż 2,5 m od pni (graby G1–G6, świdośliwy A1 i A2) | PVC kielichowa → PE zgrzewana doczołowo, ok. 15 m | rev. G: zamiast ekranów korzeniowych |
| WS | WS-E6-13 | S6, borówki | osobny zawór ręczny | podlewanie deszczówką; wodą z sieci tylko awaryjnie (twarda woda podnosi pH); rev. H: linia 5,5 m na miejscu malin | kwaśne podłoże |
| WS | WS-E6-14 | S6, winorośl | linia rozruchowa 2 × 7,4 m z zaworem ręcznym (nowa) | rura PE 25 od końca linii borówek; S3 w rabacie wsch. skrócona do y −17,0 | rev. H: winorośl podlewana tylko 2 pierwsze lata i w suszy |
| WS | WS-E6-15 | DZ-P | pompa w zbiorniku | punkt pracy 2,5 m³/h przy 4,2 bar, filtr 120 mesh, regulator 1,5 bar dla sekcji kroplujących | dysze rotacyjne potrzebują 2,8 bar |
| WS | WS-E6-16 | kanalizacja sanitarna | odcinek do zbiornika szczelnego | PW IS x = 12,30 → wyjście x 11,90 prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba | 1,5 m od naroża ławy skrzydła wsch.; rev. F: x 13,80 → 14,00, żeby lilaki miały 1,0 m od rury |
| WS | WS-E6-17 | JAC | jacuzzi | (9,00; -24,00) → (-0,10; -16,76): dmuchane Ø 2,0 pod pergolą | bez stałych rur; spust na trawnik po odstaniu (bez chloru) |
| WS | WS-E6-18 | nasyp | wszystkie sieci w ogrodzie | ok. 0,45 m więcej przykrycia; włazy i rewizje do nowego terenu | ogród w poziomie tarasów |
| WE | WE-E6-19 | GZ01, ŚW1 | gniazda elewacyjne front → GN-W1 i GN-W2 | (8,08; -4,00) i (13,44; -4,00): obie ściany boczne wnęki, naprzeciw siebie, h 0,40, podwójne IP44 | rev. F: GN-W2 z tylnej ściany na boczną (uwaga inwestora); w każdym jedno stałe (RG-Q14), drugie sterowane (RG-Q13) |
| WE | WE-E6-20 | GN48 | gniazdo tarasowe → GN-K1, GN-K2, GN-T | (8,80; -15,40) i (8,80; -17,69) h 0,45; (5,08; -13,66) h 1,10 | po obu stronach kanapy i między oknami kuchni i jadalni; RG-Q08 |
| WE | WE-E6-21 | GZ02–GZ04, ŚW2 | gniazda elewacyjne wsch., zach., płd. i świąteczne ogrodowe | usunięte | inwestor nie chce gniazd na elewacji; zastępują je słupki |
| WE | WE-E6-22 | SL1 | słupek przy drewutni | nowy (-4,15; 0,15): 2 gniazda; zasila też stację robota ROB (-4,21; -0,65) (rev. F: w rabacie) | RG-Q09 (było: ROB) |
| WE | WE-E6-23 | SL2 | słupek przy placu zabaw | nowy (4,00; -30,55) (rev. F: (3,90; −31,35)): 2 gniazda + zasilacz 24 V IP67 i wzmacniacz PWM | rev. G: przed żywopłotem; RG-Q14 (było: GZ04); rev. J: zasilacz lokalny LZ-SL2 (230 V RG-Q12, sygnał PWM3 po Cat.6) — reguła D2 domu |
| WE | WE-E6-24 | SL3 | słupek przy grillu | nowy (0,10; -13,61): 2 gniazda + zasilacz 24 V IP67 i wzmacniacz PWM | RG-Q14 (było: GZ03); rev. J: zasilacz lokalny LZ-SL3 (sygnał PWM1, PWM3 po Cat.6) — reguła D2 domu |
| WE | WE-E6-25 | JAC | zasilanie jacuzzi | (9,00; −24,00) → gniazdo 16 A w słupku SL3, 2,16 m od brzegu | kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); gniazdo przez osobny wyłącznik 16 A i RCD 30 mA |
| WE | WE-E6-26 | SL4 | słupek przy szklarni | nowy (15,50; -26,75): 2 gniazda, zasilanie szklarni, zasilacz 24 V IP67 i wzmacniacz PWM | RG-Q14; kabel ok. 42 m — przekrój 4 mm² (spadek napięcia); rev. J: zasilacz lokalny LZ-SL4 (sygnał PWM3 po Cat.6) |
| WE | WE-E6-27 | W19 | pergola | (6,61; -13,63) → (5,08; -13,66), h 2,50: L1 silniki dachu, LED, girlanda; L2 rolety ZIP; L3 promiennik 2 kW | RG-Q07 B16 3P wystarcza; przewód wiatru/deszczu z WS01/WS02 |
| WE | WE-E6-28 | głośniki | 2 głośniki w belce pergoli (nowe) | kabel 2 × 2,5 z salonu przez przepust przy W19 | decyzja inwestora |
| WE | WE-E6-29 | EL | kinkiety elewacji 6 szt. | → 4 małe kinkiety w dół: EL1 (13,25; -17,78), EL3 (5,08; -13,66), EL4 (18,10; -7,00), EL5 (18,10; -10,50); EL3 h 2,00, pozostałe h 2,15; EL2 usunięty | rev. F (uwaga inwestora); EL5 wypada nad jednostką AC-Z — stożek światła pada na jej wierzch; przepusty kabli przed ociepleniem; rev. I: EL1 o 0,31 m na zach. od osi ściany nośnej SW18 (KT-10), EL z RG/PWM2, ELW z RG/PWM1 |
| WE | WE-E6-30 | LB | LED nad bramą garażową (nowy) | profil 5,5 m w nadprożu, 24 V, ściemniany | RG-Q42; rev. I: zasilacz ZAS-G1 i kanał RG/PWM1.CH1 w RG |
| WE | WE-E6-31 | LW | LED we wnęce wejściowej (nowy) | profil 5,3 m w podsufitce +2,30, 12 cm od lameli, 24 V | RG-Q42; rev. I: zasilacz ZAS-G1 i kanał RG/PWM1.CH2 w RG |
| WE | WE-E6-32 | OG1 | słupki 6 szt. | → 2 niskie słupki h 0,60 przy dojściu + 1 punkt OG4.4 w płycie na końcu chodnika | żadnych słupków na trawniku; RG-Q42 |
| WE | WE-E6-33 | OG6 | oświetlenie chodnika przy garażu | 3 punkty w płytach (OG4.1–3) → 3 grzybki h 0,50 w rabacie zach.: (-4,03; -2,05), (-4,02; -5,60), (-4,01; -9,10) | rev. F (uwaga inwestora); RG-Q42, kabel w rabacie x −3,90 |
| WE | WE-E6-34 | OG2 | oprawy rabat 8 szt. | → 6 małych reflektorów grup: OG2.1 (-2,94; -21,75), OG2.2 (5,70; -30,38), OG2.3 (8,42; -30,54), OG2.4 (12,42; -30,29), OG2.5 (21,22; -17,98), OG2.6 (21,58; -20,42); 3 grzybki OG5, 24 V | rev. H: OG2.5 i OG2.6 przy winorośli; rev. I: RG/PWM3.CH2 kablami 24 V do SL2–SL4 |
| WE | WE-E6-35 | OG3 | reflektory drzew 6 szt. | → 9 reflektorów na szpilkach 24 V: 3 brzozy, 2 graby przy tarasie, 2 graby przy furtce, 2 świdośliwy | rev. G: −1 (grab F3 ciemny); rev. H: OG3.9 przy świdośliwie (16,59; 0,49); rev. I: ogród RG/PWM3.CH1 przez SL2–SL3, front RG/PWM1.CH4 kablem K24-F |
| WE | WE-E6-36 | K-F | kabel opraw frontu | wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; pod dojściem do wyspy (K-F2) i do świdośliwy (K-F3) w rurach osłonowych | rev. H: koniec K-F3 (16,45; 0,48) |
| WE | WE-E6-37 | SZK | LED w kalenicy szklarni (nowy) | 3,2 m, 24 V ze słupka SL4 | szklarnia jako lampion |
| WE | WE-E6-38 | sterowanie | 12 grup, 7 scen | rev. I: 3 moduły boneIO ESP Dimmer LED gen2 w RG — PWM1: LB, LW, DOJ, DRF, ELW; PWM2: PG1, PG2, EL, GIR; PWM3: DRO, TRA, SZK (12 z 24 kanałów, rezerwa 37,5–62,5 %); RG/IO1.DO03–DO06 zwolnione | rev. H: przekaźniki DO03–DO06 nie ściemniały, a sceny mają 5–60 % (KT-13); standard domu: LED 24 V na PWM boneIO, 230 V na Shelly |
| WE | WE-E6-39 | DZ-P, DZ-S | pompa i pływak | (−4,00; −16,00) → (15,90; -27,90) | kable C316, C317: 21 → ok. 46 m, pompa 3×4 mm² |
| WE | WE-E6-40 | NAW | elektrozawory 24 V AC | (−3,00; −19,00) → (16,20; -26,85) | kabel C318: 23 → ok. 45 m, 8 żył (6 zaworów, wspólna, rezerwa) |
| WE | WE-E6-41 | GRUNT | czujnik wilgotności | (−3,00; −21,00) → (9,90; -20,40) | środek trawnika głównego, wzdłuż trasy kabli |
| WE | WE-E6-42 | BW, FT, ZK/FO, SZ | brama, furtka, złącza, sonda szamba | położenia wg E6-06 / CSV (bez zmian od rev. C) | w rev2 położenia robocze |
| WK | WK-E6-43 | teren ogrodu | rzędne PZT | ogród nawieziony do P153,88–153,95 (ok. 316 m³ nasypu + 69 m³ ziemi urodzajnej) | PB: „bez zmian rzędnych terenu na granicy” — uzgodnić z projektantem PB; woda nie może spływać na działki sąsiednie (art. 234 Prawa wodnego) |
| WK | WK-E6-44 | cokół budynku | izolacja przeciwwodna i XPS | do min. +0,30 ponad nowy teren | teren przy ścianach podniesiony o ok. 0,37 m względem PB |
| WK | WK-E6-45 | podmurówka oporowa | ogrodzenie zach., płd., wsch. (ok. 107 m) | prefabrykaty L h ok. 1,15; 0,5–0,6 m nad terenem sąsiada; stopa 0,70 m w głąb działki, wierzch ≥ 0,95 m pod terenem | sprawdzenie konstruktora; rev. G: nad stopą rośnie żywopłot (korzeń płytki) |
| WK | WK-E6-46 | pergola 10,22 × 4,12 | belka na ścianie kuchni i jadalni nad nadprożami +2,30, naroże salonu, 4 słupy | konsole termoizolacyjne; stopy 40 × 40 × 90 | w rev. C było 8,05 m; nośność, mostki termiczne, obciążenie śniegiem |
| WK | WK-E6-47 | pole pod jacuzzi | płyta C20/25 12 cm pod wspornikami | obciążenie ≈ 4 kN/m² | sprawdzenie konstruktora |
| WK | WK-E6-48 | nadproże bramy i podsufitka wnęki | bruzda na profil LED 3 × 3 cm + przepust kabla | przed tynkowaniem | bez osłabienia nadproża: bruzda tylko w ociepleniu |
| WK | WK-E6-49 | szpaler winorośli | 3 słupki 60 × 40 × 3 (nowe) | wbijane 0,80 m, 0,45 m od granicy, nad stopą podmurówki oporowej (wierzch stopy −0,95 m) | nie wbijać głębiej; wykonać po sondach PC (4,06 m od SG3) |
| WK | WK-E6-50 | ZG, szklarnia | posadowienie | ZG 6,25 m przy granicy na wkrętach gruntowych (0,65 m od przyłącza wody): domek gospodarczy 2,05, drewutnia 2,20, wiata śmietnika 2,00; szklarnia na cokole, 1,0 m od ZD | rev. F: nowy podział długości |
| WK | WK-E6-51 | huśtawka i wieża | zestaw ogrodowy na kotwach | podpory ≥ 4,0 m od sondy SG1; belka h 2,10 | kotwy wg producenta, po wykonaniu sond i nasypu |
| WK | WK-E6-52 | obrys budynku | lico elewacji w modelu ogrodu | PB A01 → model domu wg PW K K-2: rdzeń 24 cm + EPS 20 / 25 cm + 2 cm warstwy wykończeniowej (PB SZ1/SZ2); różnica do 130 mm | decyzja inwestora 2026-12-18: wymiary budynku wg projektu konstrukcyjnego (podstawa dla wykonawcy); tarasy, chodnik, podest, pergola, grill, skrzynia, rury spustowe i punkty na elewacji przeliczone od nowego lica |
| WE | WE-E6-53 | RG/PWM1–PWM3 | moduły ściemniania oświetlenia ogrodu (nowe) | 3 × boneIO ESP Dimmer LED gen2 (7 DIN) w RG-A: PWM1: LB, LW, DOJ, DRF, ELW (5/8); PWM2: PG1, PG2, EL, GIR (4/8); PWM3: DRO, TRA, SZK (3/8) | KT-13: przekaźnik nie ściemnia; standard domu — LED 24 V na PWM boneIO (katalog SH-BONEIO-PWM), rezerwa ≥ 30 % na moduł; miejsce 3 × 7 DIN + zasilacze sprawdzić na schemacie RG-A |
| WE | WE-E6-54 | ZAS-G1 | zasilacz 24 V DC na szynie DIN w RG (nowy) | ZAS-G1 240 W z RG-Q42 (142 W, 59 %) | parametry wymagane (24 V DC, DIN, obciążenie ≤ 80 %), model do wyboru; rev. J: zasilacze ogrodu w słupkach i przy pergoli — WE-E6-58 |
| WE | WE-E6-55 | kable 24 V | zasilanie opraw przy domu, frontu i rabaty zach. z RG (nowe) | K24-ZACH YKY 3×1,5 ok. 11 m; K24-F YKY 4×1,5 ok. 21 m; K24-EL1 YDY 3×1,5 ok. 32 m; K24-ELW YDY 3×1,5 ok. 27 m; K24-LB YDY 3×1,5 ok. 12 m; K24-LW YDY 3×1,5 ok. 18 m | spadek napięcia od zasilacza do najdalszej oprawy ≤ 3 % (jak oświetlenie domu, ρ = 0,0185); najwięcej 2,80 %; przekrój ≤ 2,5 mm² (reguła D2); kable 24 V w osobnych rurach od kabli 230 V |
| WE | WE-E6-56 | KL-T | klawisz scen na tarasie (nowy) | (4,62; -13,66) h 1,10: Kolacja, Jacuzzi, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta) | RG/PWM2.IN1–IN4 — L1: bez LAN i bez HA steruje kanałami PWM2 (pergola, stół, kinkiety EL, girlanda), pełne sceny przez LAN (ESPHome) |
| WE | WE-E6-57 | przepusty elewacji | GN-W1, GN-W2, GN-K2, EL1, K-Z, K-SL3 | GN-W1/W2 y −3,90 → -4,00 (poza trzpieniami T-0.3, T-0.4); GN-K2 bez zmian, przepust przez SZ5 na y −17,25, kabel w ociepleniu; EL1 0,31 m od osi SW18; K-Z y −7,00 → −6,50, K-SL3 przez ten sam przepust (było: naroże SZ9/SZ19 w 1.14) | KT-10: przepust w polu jednej ściany, poza trzpieniami i stykami ścian; wszystkie przepusty przed ociepleniem, uszczelnione (WK-E6-44) |
| WE | WE-E6-58 | LZ-SL2…LZ-PG | zasilacze lokalne LED ogrodu — reguła D2 domu (rev. J) | LZ-SL2 (słupek SL2) IP67 60 W, 30 W, wzmacniacz PWM 2 kan.; LZ-SL3 (słupek SL3) IP67 40 W, 15 W, wzmacniacz PWM 3 kan.; LZ-SL4 (słupek SL4) IP67 40 W, 22 W, wzmacniacz PWM 2 kan.; LZ-PG (puszka przy W19 pod belką pergoli) IP67 240 W, 129 W, wzmacniacz PWM 4 kan.; 230 V z RG-Q12 przez RG/IO1.DO05; sygnał PWM z RG po Cat.6 do ziemi (żelowany) w rurze DVK | decyzja inwestora 2026-12-18: bez grubych przewodów do opraw; rev. I miała 24 V z RG do 47 m (YDY 3×6, YKY 4×4). Z RG kablem 3×2,5 spadek: LZ-SL2 3,19 %, LZ-SL3 0,63 %, LZ-SL4 2,76 %, LZ-PG 6,27 %; przy zasilaczu lokalnym ≤ 1,09 %. Prąd rozruchu zasilaczy ≤ zdolność styku przekaźnika (ogranicznik ICL albo stycznik — do sprawdzenia WE) |
