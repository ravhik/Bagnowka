# Wyciąg instalacji — ZEW Teren i ogród — zagospodarowanie działki

> Wygenerowano automatycznie przez `scal_dom.py` (`Srodowisko/narzedzia/ogrod/teren_dom.py`) z `01_Baza_Domu/instalacje/teren_ogrod.yaml`, modelu ogrodu i bazy domu. **Nie edytuj tego pliku ręcznie.**

Opracowanie: E6 — koncepcja ogrodu (architektura krajobrazu, mała architektura, nawadnianie, oświetlenie, sieci w gruncie) rev. P z 2026-12-28 — status: `E6_REV_P_UKLAD_ZAAKCEPTOWANY_W_REV_K`.

## 0. Kontrola połączeń ogród ↔ dom — OK 15, UWAGA 1, NIE 0
| Nr | Kontrola | Wynik | Ustalenie | Adresat |
|---|---|---|---|---|
| KT-01 | Baza instalacji terenu = model ogrodu E6 (położenia ±1 mm, trasy, moc i kanały grup, kable 24 V, zasilacze, kompletność) | **OK** | 44 punkty, 9 tras, 10 grup, 0 kabli 24 V z RG, 6 zasilacze lokalne, 0 zasilacz w RG — zgodne | — |
| KT-02 | Nawadnianie: sekcje bazy = model; największa sekcja w zasięgu pompy DZ-P; odległości studni; rury poza podjazdem, zasięgi poza nawierzchnią | **OK** | 6 sekcji; max 1,43 m³/h przy 3,9 bar ≤ pompa 1,8 m³/h / 4,5 bar | — |
| KT-03 | Obwody terenu istnieją w rejestrze obwodów rev2 (Obwody.csv) albo w obwody_nowe | **OK** | 17 obwodów: RG-Q06, RG-Q07, RG-Q08, RG-Q09, RG-Q10, RG-Q11, RG-Q12, RG-Q13, RG-Q14, RG-Q18, RG-Q40, RG-Q41, RG-Q42, RG-Q43, RPral-Q14, RPral-Q18, RPral-Q19 | — |
| KT-04 | Obwody w obliczeniach PT02 (obliczenia_pt2.py) = rejestr rev2: numer i odbiór, zabezpieczenie, przekrój | **OK** | sprawdzono 9 obwodów z obliczeń PT02 (w tym 9 z zabezpieczeniem i przekrojem) — zgodne z rev2 | — |
| KT-05 | Moc opraw ogrodu na obwodach ≤ moc obwodu przyjęta w rev2 | **OK** | RG-Q12: 93,0 W (rev2 0,4 kW, RCBO B10); RG-Q42: 56,5 W (rev2 0,3 kW, RCBO B10); moc bez strat zasilaczy | — |
| KT-06 | Sondy PC: liczba i głębokość = katalog; odległości S-01 (model ogrodu) | **OK** | 3 × 100 m (katalog HVAC-PC-12: 3 × 100 m); kryteria S-01: 39 odległości + 3 rozstawów — wszystkie spełnione | — |
| KT-07 | Przejście rur solanki trafia w ścianę pomieszczenia kolektora SOL (poza trzpieniem T-0.8, podejście pod płytą do SOL) | **OK** | przejście x 1400 (pom. 1.14); kolektor SOL x 1850…2450 (pom. 1.14, podejście pod płytą 450 mm) | — |
| KT-08 | Linia do kranu ZO2 wychodzi z pomieszczenia z zaworem „wyjście ogród”; zbiornik ZD bez wody z domu (P-308) | **OK** | WYJ-OG — pom. 1.14; wod_kan.yaml: ZS1 (1.14, Zawór czerpalny serwisowy + napełnianie CO + wyjście ogród z podlicznikiem ogrodowym WM-OG (stacja WODA na ścianie płd., przed zmiękczaczem)) | — |
| KT-09 | Kanalizacja do zbiornika szczelnego startuje w osi pionu (budynek.yaml) | **OK** | KS-ZB x 11900, pion KS1 x 11900 (pom. 1.03) | — |
| KT-10 | Przepusty instalacji ogrodu przez ściany parteru: w polu jednej ściany, poza trzpieniami (16 miejsc) | **OK** | wszystkie przepusty w polu jednej ściany | — |
| KT-11 | Obrys budynku wg projektu konstrukcyjnego: lico ocieplenia w modelu domu = PW K K-2 (±10 mm), obrys w modelu ogrodu = model domu + warstwa wykończeniowa (±1 mm) | **OK** | 22 odcinków elewacji parteru zgodnych z liniami ocieplenia PW K K-2; ogród: obrys z modelu domu (src.obrys_domu), średnia odchyłka 0,0 mm; rev. H brała lica z PB A01 (do 13 cm dalej od domu) — decyzja inwestora 2026-12-18: wymiary budynku wg PW K | — |
| KT-12 | Moduły boneIO w RG: rezerwa ≥ 20 % na moduł (standardy.yaml), wyjścia ogrodu = baza terenu = model | **OK** | RG/IO1 DO 20/32 (rezerwa 37,5 %); RG/IO2 DO 20/32 (rezerwa 37,5 %) | — |
| KT-13 | Oświetlenie ogrodu włącz / wyłącz: przekaźniki RG/IO, pary styków i kable w jednym obwodzie, zasilacze dostępne | **OK** | 10 grup na przekaźnikach, 10 kabli 230 V, 6 zasilaczy 24 V przy oprawach; klawisz KL-T na RG/IO1.DI11–DI14 (L1 bez LAN i HA) | — |
| KT-14 | Jednostki zewnętrzne klimatyzacji: obrys i obwód jak w klimatyzacja.yaml, płyta w opasce żwirowej | **OK** | AC-W17, AC-W2, AC-W3; płyta 390 × 3420 mm w opasce, bez styku z domem | — |
| KT-15 | Odwołania bazy do rejestru zmian E6 istnieją; stan wdrożenia zmian w projektach domu | **UWAGA** | rejestr 64 poz. (WE 33, WS 21, WK 10), baza odwołuje się do 46; wdrożone w bazie domu: wyjścia oświetlenia RG/IO1, adresy RG/IO1 i RG/IO2 (P-267), obwody obliczeń PT02 (KT-04); pozostałe zmiany WE/WS/WK do uzgodnień z projektantami (E6 rev. P, zaakceptowany 27.12.2026) | projektanci WE / IS / konstruktor |
| KT-16 | Standardy ogrodu = standardy domu: 12 technicznych, 4 rysunkowych (standardy.yaml, katalog, standard.yaml CAD, skille) | **OK** | wymiary budynku wg projektu konstrukcyjnego — KT-11 OK OK; ±0,00 = 154,00 m n.p.m., osie 1/A — e6.ZERO = 154,00 OK; osie konstrukcyjne 1–6 — 6 osi, odchyłka max 3 mm OK; sterownik oświetlenia ogrodu z katalogu domu — boneIO ESP 32x10A (P-19) OK; barwa 2700–3000 K (dekoracyjne do 1800 K), CRI ≥ 90 — oprawy 2700 K, CRI ≥ 90 OK; spadek napięcia oświetlenia ≤ 3 %, ρ Cu jak w obliczeniach domu — kable 230 V oświetlenia: max 0,05 %, ρ = 0.0185 OK; bez grubych przewodów do opraw, zasilacz 24 V przy LED — 10 kabli, zasilacze: LZ-LB, LZ-LW, LZ-SL2, LZ-SL3, LZ-PG1, LZ-PG3 OK; RCD 30 mA na obwodach gniazd i oświetlenia — 17 obwodów terenu — wszystkie 30 mA OK; kable w gruncie YKY w rurach osłonowych — kable oświetlenia w wykopach: YKY OK; lokalna autonomia L1: klawisz i wyjście w tej samej rozdzielnicy, bez LAN i HA — KL-T na RG/IO1.DI11–DI14, oświetlenie tarasu na RG/IO1 OK; rezerwa wyjść modułów ≥ 20 % — KT-12 OK OK; rewizja karty strefy = model — teren.yaml rev. P, model rev. P OK; pismo Arial / Arial Bold — arial.ttf, arialbd.ttf OK; tabelka: pola INWESTOR … FORMAT, pola podpisów puste — komplet OK; najmniejszy napis ≥ 1,8 mm na papierze — 0 z 3552 napisów w 13 arkuszach mniejsze OK; warstwy wg standardu (branża–element, PN-EN ISO 13567) — wszystkie ze standardu OK | — |

## 1. Elektryka i Smart Home — punkty (25)
Rozdzielnica: RG w 1.14 wg propozycji G3 (sekcje RG-E / RG-A, N / B1). Przepusty pozostają w 1.15. Długości E6 od starej RG do przeliczenia po Q-K3.

| ID | Rodzaj | X, Y [mm] | h [mm] | Pom. | Obwód | Sterowanie / kabel | Zastępuje (rev2) | Rejestr | Opis |
|---|---|---|---|---|---|---|---|---|---|
| `GN-W1` | gniazdo na elewacji | 8080, -4000 | 400 | 1.15 | RG-Q14, RG-Q13 | — | GZ01, ŚW1 | WE-E6-19, WE-E6-57 | wnęka wejściowa, ściana boczna (lico garażu), na lewo od doświetla Dz1: podwójne IP44 z klapką; jedno stałe (RG-Q14), drugie sterowane — świąteczne (RG-Q13); rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.3) |
| `GN-W2` | gniazdo na elewacji | 13440, -4000 | 400 | 1.04 | RG-Q14, RG-Q13 | — | GZ01, ŚW1 | WE-E6-19, WE-E6-57 | wnęka wejściowa, ściana boczna skrzydła wsch., naprzeciw GN-W1: jak GN-W1; rev. I: y −3,90 → −4,00 (poza trzpieniem T-0.4) |
| `GN-K1` | gniazdo na elewacji | 8800, -15400 | 450 | 1.09 | RG-Q08 | — | GN48 | WE-E6-20 | taras, ściana zach. salonu, po lewej stronie kanapy: podwójne IP44 z klapką |
| `GN-K2` | gniazdo na elewacji | 8800, -17690 | 450 | 1.09 | RG-Q08 | — | GN48 | WE-E6-20, WE-E6-57 | taras, ściana zach. salonu, po prawej stronie kanapy: podwójne IP44 z klapką; za puszką narożnik ocieplenia — przepust przez mur SZ5 na y −17,25, kabel 0,44 m w warstwie EPS do puszki na bloczku montażowym (rev. I, KT-10) |
| `GN-T` | gniazdo na elewacji | 5080, -13660 | 1100 | 1.11 | RG-Q08 | — | GN48 | WE-E6-20 | filar między drzwiami kuchni O7 i HS jadalni O6, w polu lameli, nad skrzynią-siedziskiem: podwójne IP44 |
| `W19` | zasilanie pergoli 3F | 5080, -13660 | 2500 | 1.11 | RG-Q07, RG-Q12 | — | W19 | WE-E6-27, WE-E6-58 | puszka IP65 3F pod belką pergoli: L1 silniki dachu; L2 rolety ZIP; L3 promiennik 2 kW; czujnik wiatru i deszczu w komplecie z pergolą (P-304). Rev. L: obok W19 puszka LZ-PG — dwa zasilacze 24 V IP67 po 40 W (PG1, PG3) i zaciski 230 V dla PG2 i EL3; z RG przez ten sam przepust YDY 7×1,5 (K23-PG) |
| `GL-P` | głośnik pergoli 1 szt. | 5080, -13660 | 2550 | 1.11 | — | C230 | — | WE-E6-28 | jedyny głośnik na zewnątrz (decyzja inwestora 28.12.2026, P-311): w belce pergoli przy domu, skierowany na taras; w bazie parteru AU04, wzmacniacz w 1.14, sygnał mono |
| `SL1` | słupek ogrodowy | -4150, 150 | — | teren | RG-Q09 | — | ROB | WE-E6-22 | przy drewutni: 2 × 230 V, w tym stacja robota koszącego ROB; bez kranu (P-308) |
| `SL2` | słupek ogrodowy | 4000, -30550 | — | teren | RG-Q14, RG-Q12 | — | GZ04 | WE-E6-23, WE-E6-58 | przy placu zabaw (później palenisko): 2 × 230 V (RG-Q14) + zasilacz 24 V IP67 20 W (żyła łączona RG-Q12): OG3.1–3.3; puste rury do OG2.2, OG2.3, OG5.2, OG5.3 (rev. L) |
| `SL3` | słupek ogrodowy | 100, -13610 | — | teren | RG-Q14, RG-Q06, RG-Q12 | — | GZ03, JAC | WE-E6-24, WE-E6-25, WE-E6-58 | przy grillu: 2 × 230 V (RG-Q14) + osobne gniazdo jacuzzi 16 A (RG-Q06) + zasilacz 24 V IP67 20 W (żyła łączona RG-Q12): OG3.4, OG3.5, OG4.4; puste rury do OG2.1, OG5.1; kran ZO2 (wodociąg) (rev. L) |
| `SL4` | słupek ogrodowy | 15500, -26750 | — | teren | RG-Q14, RG-Q12 | — | ŚW2 | WE-E6-26, WE-E6-58 | przy szklarni: 2 × 230 V + zasilanie szklarni (RG-Q14, kabel ok. 42 m, 4 mm² ze względu na spadek napięcia) + lampa szklarni SZK 230 V na żyle łączonej RG-Q12; puste rury do OG2.4–2.6; kran ZO3 (deszczówka) (rev. L) |
| `JAC` | gniazdo jacuzzi 16 A w słupku SL3 | 100, -13610 | — | teren | RG-Q06 | — | JAC | WE-E6-25 | jacuzzi dmuchane Ø 2,0 m pod pergolą (środek -0,10; -16,76), gniazdo 2,16 m od brzegu; kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); osobny wyłącznik 16 A i RCD 30 mA |
| `KL-T` | klawisz scen oświetlenia ogrodu (4 pola) | 4620, -13660 | 1100 | 1.11 | — | RG/IO1.DI11–DI14 | — | WE-E6-56 | filar między drzwiami kuchni O7 i HS jadalni O6, na lewo od GN-T: Kolacja, Ogród, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta); L1 — bez LAN i HA, wejścia i wyjścia w RG/IO1 |
| `ROB` | stacja robota koszącego | -4211, -650 | — | teren | RG-Q09 | — | ROB | WE-E6-22 | w rabacie zach., zasilana ze słupka SL1 |
| `BW` | napęd bramy przesuwnej | 1600, 6890 | — | teren | RG-Q40 | RG/IO1.DO10 impuls; DI04 krańcówka BW-S • C312, C313 | BW, BW-S | WE-E6-42 | brama przesuwna samonośna 4,00 + fotokomórki |
| `FT/VD` | słupek furtki | 10055, 7270 | — | teren | RG-Q41 | zwolnienie zamka: przekaźnik FT (PoE) lub RG/IO1.DO11 • C309 (PoE z RACK), C310, C434 | FT, FT-Z, LIST | WE-E6-42 | zamek FT-Z, wideodomofon IP SIP PoE z klawiaturą kodową i otwieraniem telefonem (P-233), obraz i rozmowa na panelu HA1, wrzutnik LIST bez czujnika (P-290), podświetlany numer domu |
| `ZK/FO` | złącze OSD i wejście światłowodu | -4910, 6970 | — | teren | WLZ | C308 YKY 5×16 w rurze Ø110; C307 HDPE Ø40 | ZK, FO | WE-E6-42 | złącze kablowo-pomiarowe ZK i wejście światłowodu w słupku narożnym ogrodzenia |
| `SZ` | sonda poziomu szamba | 18800, 3600 | — | teren | — | RG/IO1.DI06 (próg 80 %) + ADC 0–10 V RG/IO1 • C314 | SZ | WE-E6-42 | przetwornik 4–20 mA / 0–10 V, 24 V |
| `SZ-R` | rezerwa pompowni ścieków | 21000, 2500 | — | teren | RG-Q11 | C315 | SZ-R | — | kabel w skrzynce IP65 przy zbiorniku szczelnym — rev2, w E6 bez zmian (położenie robocze rev2) |
| `DZ-P` | pompa zatapialna w zbiorniku deszczówki | 15900, -27900 | — | teren | RG-Q10 | RG/IO1.DO04 podaje zasilanie przez stycznik; start i stop robi elektronika pompy, suchobieg — pływak w pompie • C316 ok. 46 m, 3 × 4 mm² | DZ-P | WE-E6-39 | co najmniej 4,5 bar przy 1,8 m³/h (sekcje trawnika potrzebują 3,9 bar przy 1,4 m³/h), elektroniczna kontrola przepływu; typowe pompy do deszczówki z ok. 45 m podnoszenia są za słabe; filtr 120 mesh, regulator 1,5 bar dla sekcji kroplujących (WS-E6-15) |
| `DZ-S` | pływak najwyższego poziomu dolewki | 15900, -27900 | — | teren | — | RG/IO1.DI07 — otwarty styk zatrzymuje uzupełnianie, także gdy sonda zawiedzie • C317 | DZ-S | WE-E6-39 | NC, 24 V, na poziomie ok. 3,2 m³ |
| `DZ-L` | sonda poziomu wody w zbiorniku | 15900, -27900 | — | teren | — | RG/IO1, drugie wejście ADC 0–10 V • C317 (wolne pary) | — | WE-E6-39 | hydrostatyczna, 0–2,5 m słupa wody, przetwornik 0–10 V, 24 V; poziom w % na tablecie i w telefonie (P-308) |
| `ST-P` | pompa głębinowa w studni | 17300, -29450 | — | teren | RG-Q43 | RG/IO1.DO12 podaje zasilanie przez stycznik (tylko w sezonie); start i stop robi sterownik ciśnieniowy w komorze NAW z ochroną przed suchobiegiem • C501 ok. 53 m, YKY 3×4 | — | WE-E6-63 | 230 V, do 1,1 kW; ok. 2 m³/h przy 3 bar na kranie; wysokość podnoszenia dobrać po wykonaniu studni (założenie: lustro przy pompowaniu do 20 m) |
| `NAW` | komora NAW — elektrozawory nawadniania | 15750, -25750 | — | teren | RG-Q18 | RG/IO2.DO11–DO16 przez TR-NAW 24 V AC; zawór dolewki ZN: RG/IO1.DO03 przez przekaźnik • C318 YKY 12×1,5 ok. 45 m (7 zaworów, wspólna, 4 wolne) | NAW | WE-E6-40 | 6 sekcji (rev2: 8); komora 80 × 120 w żwirze przy szklarni, opis w wod_kan.punkty.NAW |
| `GRUNT` | czujnik wilgotności gruntu | 9900, -20400 | — | teren | — | RG/IO1.DI08 — blokada S1–S5 w ESPHome RG; S6 (szklarnia, skrzynie) bez blokady (P-306) • C319 | GRUNT | WE-E6-41 | środek trawnika głównego, wzdłuż trasy kabli, poza słońcem odbitym od szyb |

## 2. Oświetlenie ogrodu — grupy sterowane (10)
| Grupa | Nazwa | Moc [W] | Obwód | Zasilanie | Elementy | Wyjście sterujące | Rejestr |
|---|---|---|---|---|---|---|---|
| `LB` | LED nad bramą garażową | 16.5 | RG-Q42 | LZ-LB w garażu | profil 5,5 m w nadprożu | RG/IO1.DO15 | WE-E6-30 |
| `LW` | LED we wnęce wejściowej | 21.0 | RG-Q42 | LZ-LW w garażu | profil 5,2 m w podsufitce +2,30 | RG/IO1.DO16 | WE-E6-31 |
| `DOJ` | dojście i chodnik | 10.0 | RG-Q42 | oprawy 230 V | OG1.1, OG1.2, OG6.1–6.3 (5 opraw) | RG/IO1.DO17 | WE-E6-32, WE-E6-33 |
| `DRF` | graby i świdośliwa od frontu | 9.0 | RG-Q42 | oprawy 230 V | OG3.6–3.8 | RG/IO1.DO18 | WE-E6-35, WE-E6-36 |
| `EL` | kinkiety od ogrodu | 6.0 | RG-Q12 | oprawy 230 V | EL1, EL3 | RG/IO1.DO19 | WE-E6-29 |
| `ELW` | kinkiety na ścianie wsch. | 6.0 | RG-Q12 | oprawy 230 V | EL4, EL5 | RG/IO1.DO20 | WE-E6-29 |
| `DRO` | drzewa w ogrodzie, szklarnia, punkt w chodniku | 27.0 | RG-Q12 | LZ-SL2, LZ-SL3, lampa szklarni 230 V | OG3.1–3.5 (3 brzozy, graby G3, G5), OG4.4, lampa szklarni SZK | RG/IO1.DO05 | WE-E6-35, WE-E6-37 |
| `PG2` | reflektory stołu | 6.0 | RG-Q12 | oprawy 230 V | PG2.1, PG2.2 | RG/IO1.DO06 | — |
| `PG1` | LED pergoli, belka od domu | 24.0 | RG-Q12 | LZ-PG1 | LED w belce płn., 10,0 m | RG/IO1.DO13 | — |
| `PG3` | LED pergoli, belka od ogrodu | 24.0 | RG-Q12 | LZ-PG3 | LED w belce płd., 10,0 m | RG/IO1.DO14 | — |

Kinkiety na elewacji (przepust przez ścianę domu):

| ID | X, Y [mm] | h [mm] | Pom. | Grupa | Opis |
|---|---|---|---|---|---|
| `EL1` | 13250, -17780 | 2150 | 1.09 | EL | lamele między wyjściem z salonu i z sypialni; rev. I: 0,31 m na zach. od osi ściany nośnej SW18 (rev. H: w osi SW18, x 13,56) |
| `EL3` | 5080, -13660 | 2000 | 1.11 | EL | lamele tarasu głównego między drzwiami kuchni a HS jadalni, nad GN-T |
| `EL4` | 18100, -7000 | 2150 | 1.04 | ELW | ściana wsch. między oknami 1.04 i 1.05 |
| `EL5` | 18100, -10500 | 2150 | 1.05 | ELW | ściana wsch. między oknami 1.05 i 1.06; klimatyzacja przeniesiona na południe, światło pada na lamele i opaskę (P-322) |

## 3. Kanały modułów boneIO w RG związane z terenem (rev2 → E6)
| Moduł | Kanał | rev2 | E6 rev. P |
|---|---|---|---|
| RG/IO1 | DO03 | OG1 | ZN zawór studnia → zbiornik (P-308, dawniej dolewka DOL z domu) |
| RG/IO1 | DO04 | EL | DZ-P zezwolenie (P-267, dawniej RG/IO3.DO10) |
| RG/IO1 | DO05 | OG2 | DRO |
| RG/IO1 | DO06 | OG3 | PG2 |
| RG/IO1 | DO07 | ŚW1 + ŚW2 | gniazda sterowane w GN-W1 / GN-W2 (RG-Q13) |
| RG/IO1 | DO10 | BW impuls | bez zmian |
| RG/IO1 | DO11 | FT zwolnienie | bez zmian |
| RG/IO1 | DO12 | — | ST-P zezwolenie, stycznik pompy studni (P-308) |
| RG/IO1 | DO15 | — | LB |
| RG/IO1 | DO16 | — | LW |
| RG/IO1 | DO17 | — | DOJ |
| RG/IO1 | DO18 | — | DRF |
| RG/IO1 | DO19 | — | EL |
| RG/IO1 | DO20 | — | ELW |
| RG/IO1 | DO13 | — | PG1 |
| RG/IO1 | DO14 | — | PG3 |
| RG/IO1 | DI04 | BW-S | bez zmian |
| RG/IO1 | DI06 | SZ (próg) | bez zmian |
| RG/IO1 | DI07 | DZ-S | pływak najwyższego poziomu dolewki (P-308) |
| RG/IO1 | ADC2 | — | DZ-L sonda poziomu deszczówki 0–10 V (P-308); ADC1 ma szambo SZ |
| RG/IO1 | DI08 | GRUNT | bez zmian (czujnik przeniesiony) |
| RG/IO1 | DI10 | — | WM wodomierz (P-267, dawniej RG/IO3.DI01) |
| RG/IO1 | DI11 | — | KL-T Kolacja |
| RG/IO1 | DI12 | — | KL-T Ogród (P-302, dawniej Jacuzzi) |
| RG/IO1 | DI13 | — | KL-T Przyjęcie |
| RG/IO1 | DI14 | — | KL-T wyłącz |
| RG/IO1 | DI15 | — | PIR09 z INT-IORS, światło wejścia (P-301) |
| RG/IO2 | DO11 | NAW1 | sekcja S1 (dawniej RG/IO3.DO01) |
| RG/IO2 | DO12 | NAW2 | sekcja S2 (dawniej RG/IO3.DO02) |
| RG/IO2 | DO13 | NAW3 | sekcja S3 (dawniej RG/IO3.DO03) |
| RG/IO2 | DO14 | NAW4 | sekcja S4 (dawniej RG/IO3.DO04) |
| RG/IO2 | DO15 | NAW5 | sekcja S5 (dawniej RG/IO3.DO05) |
| RG/IO2 | DO16 | NAW6 | sekcja S6 (dawniej RG/IO3.DO06) |

Kable 230 V oświetlenia z RG:

| Kabel | Przewód | Dł. [m] | Obwód | Wyjścia | ΔU [%] | Trasa |
|---|---|---|---|---|---|---|
| `K23-F` | YKY 4×1,5 | 40.5 | RG-Q42 | RG/IO1.DO17, RG/IO1.DO18 | 0.03 | RG → przez dom → przepust K-F we wnęce → K-F, K-F2; osobna żyła DOJ i DRF |
| `K23-ZACH` | YKY 3×1,5 | 17.7 | RG-Q42 | RG/IO1.DO17 | 0.01 | RG → przepust K-Z → K-OG6 → grzybki w rabacie zach. |
| `K23-EL1` | YDY 3×1,5 | 31.7 | RG-Q12 | RG/IO1.DO19 | 0.0 | RG → przez dom → kinkiet EL1 |
| `K23-ELW` | YDY 3×1,5 | 30.2 | RG-Q12 | RG/IO1.DO20 | 0.01 | RG → przez dom → kinkiety EL4 i EL5 |
| `K23-LB` | YDY 3×1,5 | 15.5 | RG-Q42 | RG/IO1.DO15 | 0.01 | RG → garaż → zasilacz LZ-LB pod stropem przy bramie |
| `K23-LW` | YDY 3×1,5 | 12.0 | RG-Q42 | RG/IO1.DO16 | 0.01 | RG → garaż → zasilacz LZ-LW na ścianie od wnęki wejściowej |
| `K23-PG` | YDY 7×1,5 | 16.9 | RG-Q12 | RG/IO1.DO19, RG/IO1.DO06, RG/IO1.DO13, RG/IO1.DO14 | 0.05 | RG → przepust W19 → puszka LZ-PG: osobne żyły PG1, PG3, PG2, EL3, wspólne N i PE, 1 rezerwa |
| `K-SL2` | YKY 5×2,5 | 39.3 | RG-Q12 | RG/IO1.DO05 | 0.01 | w kablu słupka: żyła łączona RG-Q12 + gniazda RG-Q14 |
| `K-SL3` | YKY 5×2,5 | 14.1 | RG-Q12 | RG/IO1.DO05 | 0.0 | w kablu słupka: żyła łączona RG-Q12 + gniazda RG-Q14; jacuzzi osobno RG-Q06 |
| `K-SL4` | YKY 5×4 | 47.0 | RG-Q12 | RG/IO1.DO05 | 0.01 | w kablu słupka: żyła łączona RG-Q12 (szklarnia) + RG-Q14 gniazda i zasilanie szklarni |

Zasilacze 24 V przy LED:

| Zasilacz | Miejsce | Dostęp | Moc [W] | Obwód | Obciążenie [W] |
|---|---|---|---|---|---|
| `LZ-LB` | garaż 1.15, pod stropem przy bramie | obudowa natynkowa, dostęp z drabiny w garażu; 24 V przez nadproże | 40 | RG-Q42 | 16.5 |
| `LZ-LW` | garaż 1.15, ściana od wnęki wejściowej | obudowa natynkowa h 2,30; 24 V przez ścianę wprost do podsufitki | 40 | RG-Q42 | 21.0 |
| `LZ-SL2` | słupek SL2 | w komorze słupka nad gniazdami, za drzwiczkami | 20 | RG-Q12 | 12 |
| `LZ-SL3` | słupek SL3 | w komorze słupka nad gniazdami, za drzwiczkami | 20 | RG-Q12 | 7 |
| `LZ-PG1` | puszka przy W19 pod belką pergoli | IP65, h 2,45, dostęp z drabiny | 40 | RG-Q12 | 24.0 |
| `LZ-PG3` | puszka przy W19 pod belką pergoli | w tej samej puszce co LZ-PG1 | 40 | RG-Q12 | 24.0 |

## 4. Trasy kablowe (9)
| Trasa | Start X, Y [mm] | Pom. (przepust) | Dł. [m] | Do | Opis |
|---|---|---|---|---|---|
| `K-Z` | -340, -6500 | 1.15 | 10.5 | SL1, ROB | z RG przez ścianę zach. garażu — przepust zbiorczy na y −6,50 (rev. H: y −7,00 na styku SZ9 i SW01c), wzdłuż rabaty zach. do słupka SL1; w tym samym przepuście K-SL3 i kabel K23-ZACH |
| `K-P` | -2700, -6500 | — (odgałęzienie) | 38.5 | SL3-SL4 korytarz, SL4, NAW, DZ-P, GRUNT | odgałęzienie od K-Z: korytarz zach. (x −2,70) i wzdłuż tarasu (y −20,30) do pasa technicznego przy szklarni |
| `K-ST` | 15500, -26750 | — (odgałęzienie) | 5.4 | ST-P | przedłużenie K-P: obok komory NAW i między zbiornikiem a szklarnią do studni |
| `K-SL2` | 4000, -20300 | — (odgałęzienie) | 10.2 | SL2 | odgałęzienie od K-P do słupka przy placu zabaw |
| `K-SL3` | -340, -6500 | 1.15 | 8.0 | SL3, JAC | rev. I: z RG przez przepust K-Z w garażu (rev. H: przez naroże SZ9/SZ19 w 1.14, za szafą RACK), pod chodnikiem x −0,55 do słupka przy grillu; od y −10,12 w jednym wykopie z wodą |
| `K-F` | 8600, -4440 | 1.01 | 22.3 | OG1, DRF front | oprawy frontu: wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; rev. L: kabel K23-F 230 V |
| `K-F2` | 11700, 5450 | — (odgałęzienie) | 3.1 | OG3.6 | pod dojściem w rurze osłonowej: grab na wyspie |
| `K-OG6` | -2700, -5600 | — (odgałęzienie) | 1.2 | OG6 | odgałęzienie od K-Z do grzybków w rabacie zach. |
| `K-OG6b` | -3900, -2050 | — (odgałęzienie) | 7.0 | OG6.1, OG6.2, OG6.3 | kabel w rabacie zach. x −3,90 |

## 5. WOD-KAN, deszczówka i nawadnianie (10 punktów)
| ID | Rodzaj | X, Y [mm] | Pom. | Rejestr | Opis |
|---|---|---|---|---|---|
| `WYJ-OG` | wyjście linii ogrodowej z domu | 400, -9900 | 1.14 | WS-E6-07 | przez ścianę płd. 1.14 (PW IS: x 2,20 — pod ścianą kuchni); z zaworu ZS1 / zestawu wodomierzowego WODA |
| `SO` | studzienka z zaworem odcinającym i spustem | 400, -10120 | teren | WS-E6-07 | odcięcie i spust linii do ZO2 (pod chodnikiem x −0,80) |
| `ZO2` | kran ogrodowy — wodociąg | 100, -13610 | teren | WS-E6-09 | w słupku SL3 przy grillu; także napełnianie jacuzzi; za podlicznikiem ogrodowym WM-OG, tak jak kran ZG-BR w garażu |
| `ZO3` | kran ogrodowy — studnia (pompa ST-P) | 15500, -26750 | teren | WS-E6-10 | w słupku SL4 przy szklarni; tabliczka „woda nie do picia” |
| `NAW` | komora wody ogrodowej | 15750, -25750 | teren | WS-E6-11 | 80 × 120 cm, gł. 90, dno ze żwiru (woda ze spustów wsiąka), pokrywa dwuczęściowa. Nawadnianie: filtr dyskowy 120 mesh z manometrem przed i za, naczynie 24 l, belka 6 zaworów 24 V AC, regulator 1,5 bar dla S3, S4 i S6. Studnia: filtr osadnikowy z płukaniem, sterownik ciśnieniowy, naczynie 24 l, zawór dolewki ZN 24 V AC z zaworem dławiącym, wyjście na ZO3. Dwa przyłącza sprężarki i spusty na zimę |
| `ST` | studnia wiercona | 17300, -29450 | teren | WS-E6-62 | w żwirowej ścieżce warzywnika, właz Ø 60 w poziomie terenu; głębokość i wydajność ustala hydrogeolog (założenie: do 30 m, co najmniej 1,5 m³/h); 7 m od najbliższej sondy pompy ciepła, 31 m od szamba. Wiercić przed zbiornikiem i szklarnią |
| `ZD` | zbiornik deszczówki 5 m³ | 15900, -27900 | teren | WS-E6-03 | Ø 2,2 m, właz w pasie żwirowym przy szklarni; pompa DZ-P, sonda DZ-L, pływak DZ-S; filtr koszowy na wlocie deszczówki; dolewka ze studni przez ZN z wylotem w szyjce nad P153,40; przelew do RZ |
| `RZ` | skrzynki rozsączające 9,0 × 2,0 × 0,42 m | 9100, -27500 | teren | WS-E6-05 | pod trawnikiem, pojemność 7,2 m³ (P-305, dawniej ok. 1,2 m³); dno P152,81 = 0,41 m nad wysoką wodą gruntową, wierzch P153,23; odpowietrzenie; nadmiar wypływa kratką w trawniku przy zbiorniku ZD, nie przy domu |
| `KS-ZB` | kanalizacja sanitarna do zbiornika szczelnego | 11900, -4280 | 1.03 | WS-E6-16 | z pionu KS1 (1.03) prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba; 1,5 m od naroża ławy skrzydła wsch. |
| `SZAMBO` | zbiornik szczelny | 18800, 3600 | teren | — | 3,2 × 2,8 m wg PW IS; sonda poziomu SZ |

Kanalizacja deszczowa: 2 × Ø160, spadek 1 %, ok. 100.2 m, rury spustowe RS1, RS2, RS3, RS4, RS5, RS6, RS7, RS8, RS9, RS10 — wschodni (RS2, RS10, RS4, RS5, RS6) i zachodni (RS1, RS3, RS7–RS9, pergola); start P153,45, wlot do ZD P152,98; PE zgrzewana przy drzewach bliżej niż 2,5 m. Linia ogrodowa z 1.14: 5.8 m. Pompa DZ-P: 1.8 m³/h przy 4.5 bar.

| Sekcja | Zakres | Rodzaj | q [m³/h] | p [bar] | Uwagi |
|---|---|---|---|---|---|
| S1 | trawnik: pas przy garażu i zachodnia połowa ogrodu | 20 zraszaczy | 1.43 | 3.9 | — |
| S2 | trawnik: wschodnia połowa ogrodu | 9 zraszaczy | 1.06 | 3.9 | — |
| S3 | rabaty wschodnie i frontowe | linia kroplująca | 0.81 | 2.5 | — |
| S4 | rabaty zachodnie, południowe i przy kuchni, żywopłot | linia kroplująca | 0.88 | 2.5 | — |
| S5 | trawnik: front i pas przy sypialni | 17 zraszaczy | 1.2 | 3.9 | — |
| S6 | jadalne | linia kroplująca | 0.37 | 2.5 | poniżej 0,4 m³/h: naczynie przeponowe 24 l przy pompie; bez blokady GRUNT i deszczu |

## 6. Dolne źródło pompy ciepła (HVAC-PC-12)
| ID | X, Y [mm] | Głębokość [m] | PW IS (było) | Rejestr |
|---|---|---|---|---|
| `SG1` | 2500, -22600 | 100 | 1800, -27200 | WS-E6-01 |
| `SG2` | 10500, -22600 | 100 | 10000, -28300 | WS-E6-01 |
| `SG3` | 18500, -22600 | 100 | 17800, -27200 | WS-E6-01 |

Kolektor w gruncie (1400, -22600) — pień solanki x 1,40 — rowy 29,8 m (PW IS 45,9 m); przejście do domu (1400, -9900, pom. 1.14) → SOL; rowy 29.8 m.

## 7. Klimatyzacja
- `AC-W2` obrys [18300, -14569, 18585, -13700] (pom. 1.07), obwód RPral-Q18 — sypialnia, MUZ-AY25VG; na płycie w opasce, bez styku z elewacją (P-322).
- `AC-W3` obrys [18300, -15800, 18585, -14919] (pom. 1.07), obwód RPral-Q14 — strefa dzienna, MUZ-AY50VG; na płycie w opasce (P-322).
- `AC-W17` obrys [18300, -17019, 18585, -16150] (pom. 1.07), obwód RPral-Q19 — siłownia, MUZ-AY35VG; na płycie w opasce (P-322).

## 8. Konstrukcja i architektura (WK)
| Nr | Temat | Adresat |
|---|---|---|
| WK-E6-43 | teren ogrodu nawieziony do P153,88–153,95 (ok. 315 m³ + 69 m³ ziemi urodzajnej) | autor PB |
| WK-E6-44 | cokół — izolacja przeciwwodna i XPS min. +0,30 nad nowym terenem | autor PB |
| WK-E6-45 | podmurówka oporowa przy ogrodzeniu zach., płd., wsch. (ok. 107 m) | konstruktor |
| WK-E6-46 | pergola 10,25 × 4,11: belka na ścianie kuchni i jadalni, 4 słupy, konsole termoizolacyjne | konstruktor |
| WK-E6-47 | płyta C20/25 12 cm pod jacuzzi (≈ 4 kN/m²) | konstruktor |
| WK-E6-48 | bruzda na profil LED nad bramą i w podsufitce wnęki + przepust kabla, przed tynkowaniem | konstruktor |
| WK-E6-50 | posadowienie ZG (wkręty) i szklarni (cokół) | konstruktor |
| WK-E6-51 | kotwy huśtawki i wieży ≥ 4,0 m od sondy SG1 | konstruktor |
| WK-E6-52 | obrys budynku w ogrodzie wg PW K (lico = rdzeń + EPS 20/25 cm + 2 cm); rev. H brała lica z PB A01 (do 13 cm dalej) | autor PB + konstruktor (informacyjnie) |

## 9. Rejestr zmian międzybranżowych E6 rev. P (64 pozycji, z `E6_rejestr_zmian.csv`)
| Rejestr | Nr | ID | Element | Zmiana | Uzasadnienie |
|---|---|---|---|---|---|
| WS | WS-E6-01 | SG1–SG3 | sondy PC (S-01, site.py) | (1,80; -27,20) / (10,00; -28,30) / (17,80; -27,20) → (2,50; -22,60) / (10,50; -22,60) / (18,50; -22,60) | bliżej budynku; wszystkie kryteria S-01 spełnione (bez zmian od rev. C) |
| WS | WS-E6-02 | COLL, SOL_IN | rowy i przejście rur solanki | pień x = 1,40; przejście (1,70; -9,88) → (1,40; -9,90); rowy 45,9 → 29,8 m | krótsze trasy |
| WS | WS-E6-03 | ZD | zbiornik deszczówki 6 → 5 m³ (rev. N) | (-2,90; -19,30) → (15,90; -27,90), właz w pasie żwirowym przy szklarni | uwaga inwestora: deszczówka bliżej szklarni; rev. N: uzupełniany ze studni, sonda poziomu |
| WS | WS-E6-04 | kanalizacja deszczowa | dwa kolektory Ø160, spadek 1 % | wschodni 45 m (RS2, RS10, RS4, RS5, RS6) i zachodni 47 m (RS1, RS3, RS7–RS9, pergola); razem z odgałęzieniami 80 → 101 m | start P153,45, wlot do ZD P152,98; rev. E: rura z naroża garażu (RS2) pod połączeniem z podjazdem i pod dojściem (x 10,50), ≥ 1,5 m od świdośliwy |
| WS | WS-E6-05 | RZ | skrzynki rozsączające 3,6 m³ → 9,0 × 2,0 × 0,42 m, 7,2 m³ (rev. M) | (-2,90; -23,00) → (9,10; -27,50) (rev. F: (11,40; -29,30)) | dno P152,81, czyli 0,41 m nad wysoką wodą gruntową (wymagane 0,40); wierzch nad poziomem przelewu, przy ulewie woda cofa się do zbiornika; rev. G: 1,8 m na płn., ≥ 2,8 m od korzeni żywopłotu |
| WS | WS-E6-06 | DOL | dolewka z sieci PE 25 | usunięta razem z przepustem i zaworem w 1.14 | rev. N: decyzja inwestora 28.12.2026 (P-308), zbiornik uzupełnia studnia |
| WS | WS-E6-07 | linia ogrodowa, SO | wyjście z 1.14 i studzienka | x = 2,20 → x = 0,40; SO (2,20; -10,80) → (0,40; -10,12); rev. F: odcinek do SL3 pod chodnikiem (x −0,80) | w PW IS linia x = 2,20 biegła pod ścianą kuchni (lico x = 2,16 wg PW K); rabata kuchenna zostaje wolna dla lilaka |
| WS | WS-E6-08 | ZO1 | kran przy drewutni (słupek SL1) | usunięty | rev. N: decyzja inwestora 28.12.2026 (P-308); słupek zostaje z gniazdami |
| WS | WS-E6-09 | ZO2 | kran przy grillu (słupek SL3) | (8,20; -19,30) → (0,10; -13,61) | miejsce wskazane przez inwestora; także napełnianie jacuzzi |
| WS | WS-E6-10 | ZO3 | kran przy szklarni (słupek SL4), woda ze studni (rev. N) | (-3,20; -11,50) → (15,50; -26,75) | miejsce wskazane przez inwestora; tabliczka „woda nie do picia” |
| WS | WS-E6-11 | NAW | komora wody ogrodowej (do rev. M studzienka 60 × 40) | (0,86; -19,92) → (15,75; -25,75), 80 × 120, gł. 90 | rev. N: zawory 6 sekcji, filtry, naczynia, spusty i przyłącza sprężarki w jednym miejscu, obok zbiornika |
| WS | WS-E6-12 | kanalizacja deszczowa przy drzewach | rura Ø160 na odcinkach bliżej niż 2,5 m od pni (graby G1–G6, świdośliwa A1) | PVC kielichowa → PE zgrzewana doczołowo, ok. 15 m | rev. G: zamiast ekranów korzeniowych |
| WS | WS-E6-13 | S6, borówki | osobny zawór ręczny | deszczówka z domieszką wody ze studni; twarda woda podnosi pH, sprawdzać raz w roku; rev. H: linia 5,5 m na miejscu malin | kwaśne podłoże |
| WS | WS-E6-14 | S6, winorośl | linia rozruchowa (rev. H–J) | usunięta; S3 podlewa całą rabatę wsch. | rev. K: bez winorośli, decyzja inwestora 26.12.2026 (P-224) |
| WS | WS-E6-15 | DZ-P | pompa w zbiorniku | punkt pracy 1,8 m³/h przy 4,5 bar, filtr 120 mesh, regulator 1,5 bar dla sekcji kroplujących | dysze rotacyjne potrzebują 2,8 bar; rev. N: pętle zmniejszyły straty |
| WS | WS-E6-16 | kanalizacja sanitarna | odcinek do zbiornika szczelnego | PW IS x = 12,30 → wyjście x 11,90 prosto do y −2,70, skos 45° pod miejscem na ławkę, x 14,00 do szamba | 1,5 m od naroża ławy skrzydła wsch.; rev. F: x 13,80 → 14,00, żeby lilaki miały 1,0 m od rury |
| WS | WS-E6-17 | JAC | jacuzzi | (9,00; -24,00) → (-0,10; -16,76): dmuchane Ø 2,0 pod pergolą | bez stałych rur; spust na trawnik po odstaniu (bez chloru) |
| WS | WS-E6-18 | nasyp | wszystkie sieci w ogrodzie | ok. 0,45 m więcej przykrycia; włazy i rewizje do nowego terenu | ogród w poziomie tarasów |
| WE | WE-E6-19 | GZ01, ŚW1 | gniazda elewacyjne front → GN-W1 i GN-W2 | (8,08; -4,00) i (13,44; -4,00): obie ściany boczne wnęki, naprzeciw siebie, h 0,40, podwójne IP44 | rev. F: GN-W2 z tylnej ściany na boczną (uwaga inwestora); w każdym jedno stałe (RG-Q14), drugie sterowane (RG-Q13) |
| WE | WE-E6-20 | GN48 | gniazdo tarasowe → GN-K1, GN-K2, GN-T | (8,80; -15,40) i (8,80; -17,69) h 0,45; (5,08; -13,66) h 1,10 | po obu stronach kanapy i między oknami kuchni i jadalni; RG-Q08 |
| WE | WE-E6-21 | GZ02–GZ04, ŚW2 | gniazda elewacyjne wsch., zach., płd. i świąteczne ogrodowe | usunięte | inwestor nie chce gniazd na elewacji; zastępują je słupki |
| WE | WE-E6-22 | SL1 | słupek przy drewutni | nowy (-4,15; 0,15): 2 gniazda; zasila też stację robota ROB (-4,21; -0,65) (rev. F: w rabacie) | RG-Q09 (było: ROB) |
| WE | WE-E6-23 | SL2 | słupek przy placu zabaw | nowy (4,00; -30,55) (rev. F: (3,90; −31,35)): 2 gniazda + zasilacz 24 V IP67 | rev. G: przed żywopłotem; RG-Q14 (było: GZ04); rev. L: LZ-SL2 20 W na żyle łączonej RG-Q12 |
| WE | WE-E6-24 | SL3 | słupek przy grillu | nowy (0,10; -13,61): 2 gniazda + zasilacz 24 V IP67 | RG-Q14 (było: GZ03); rev. L: LZ-SL3 20 W na żyle łączonej RG-Q12 |
| WE | WE-E6-25 | JAC | zasilanie jacuzzi | (9,00; −24,00) → gniazdo 16 A w słupku SL3, 2,16 m od brzegu | kabel YKY 5×4 i zrzut K-ZN3 bez zmian (rezerwa na jacuzzi stałe); gniazdo przez osobny wyłącznik 16 A i RCD 30 mA |
| WE | WE-E6-26 | SL4 | słupek przy szklarni | nowy (15,50; -26,75): 2 gniazda, zasilanie i lampa szklarni | RG-Q14; kabel ok. 42 m — przekrój 4 mm² (spadek napięcia); rev. L: lampa na żyle łączonej RG-Q12 |
| WE | WE-E6-27 | W19 | pergola | (6,61; -13,63) → (5,08; -13,66), h 2,50: L1 silniki dachu, LED; L2 rolety ZIP; L3 promiennik 2 kW | RG-Q07 B16 3P wystarcza; rev. M: czujnik wiatru i deszczu w komplecie z pergolą (P-304) |
| WE | WE-E6-28 | głośniki | 1 głośnik w belce pergoli | kabel C230 ze wzmacniacza w 1.14 przez przepust przy W19 | rev. N: decyzja inwestora 28.12.2026 (P-311), bez głośników AU04 i AU05 na elewacji |
| WE | WE-E6-29 | EL | kinkiety elewacji 6 szt. | → 4 małe kinkiety w dół: EL1 (13,25; -17,78), EL3 (5,08; -13,66), EL4 (18,10; -7,00), EL5 (18,10; -10,50); EL3 h 2,00, pozostałe h 2,15; EL2 usunięty | rev. F (uwaga inwestora); klimatyzacja AC-W2, AC-W3 i AC-W17 stoi dalej na południe (P-322), EL5 oświetla lamele; przepusty kabli przed ociepleniem; rev. I: EL1 o 0,31 m na zach. od osi ściany nośnej SW18 (KT-10); rev. L: 230 V z RG-Q12 |
| WE | WE-E6-30 | LB | LED nad bramą garażową (nowy) | profil 5,5 m w nadprożu, 24 V, zasilacz w garażu | RG-Q42; rev. L: RG/IO1.DO15 |
| WE | WE-E6-31 | LW | LED we wnęce wejściowej (nowy) | profil 5,3 m w podsufitce +2,30, 12 cm od lameli, 24 V, zasilacz w garażu | RG-Q42; rev. L: RG/IO1.DO16 |
| WE | WE-E6-32 | OG1 | słupki 6 szt. | → 2 niskie słupki h 0,60 przy dojściu + 1 punkt OG4.4 w płycie na końcu chodnika | żadnych słupków na trawniku; RG-Q42 |
| WE | WE-E6-33 | OG6 | oświetlenie chodnika przy garażu | 3 punkty w płytach (OG4.1–3) → 3 grzybki h 0,50 w rabacie zach.: (-4,03; -2,05), (-4,02; -5,60), (-4,01; -9,10) | rev. F (uwaga inwestora); RG-Q42, kabel w rabacie x −3,90 |
| WE | WE-E6-34 | OG2, OG5 | oprawy rabat 8 szt. | bez opraw; puste rury z pilotem do 9 miejsc: OG2.1 (-2,94; -21,75), OG2.2 (5,70; -30,38), OG2.3 (8,42; -30,54), OG2.4 (12,42; -30,29), OG2.5 (21,22; -17,98), OG2.6 (21,58; -20,42), OG5.1 (-0,15; -11,50), OG5.2 (-2,95; -27,65), OG5.3 (3,56; -29,99) | rev. L: decyzja inwestora 28.12.2026 (P-286) |
| WE | WE-E6-35 | OG3 | reflektory drzew 6 szt. | → 8 reflektorów na szpilkach 24 V: 3 brzozy, 2 graby przy tarasie, 2 graby przy furtce, świdośliwa na dziedzińcu | rev. G: −1 (grab F3 ciemny); rev. K: OG3.9 usunięty razem z drzewem przed oknem 1.04; rev. L: ogród 24 V z zasilaczy w SL2 i SL3 (DO05), front 230 V kablem K23-F (DO18) |
| WE | WE-E6-36 | K-F | kabel opraw frontu | wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; pod dojściem do wyspy (K-F2) w rurze osłonowej | rev. K: odcinek K-F3 usunięty |
| WE | WE-E6-37 | SZK | lampa szklarni (nowa) | oprawa liniowa IP65 230 V 1,2 m ze słupka SL4 | rev. L: włączana razem z drzewami |
| WE | WE-E6-38 | sterowanie | 10 grup, 7 scen | rev. L: przekaźniki RG/IO1: LB DO15, LW DO16, DOJ DO17, DRF DO18, EL DO19, ELW DO20, DRO DO05, PG2 DO06, PG1 DO13, PG3 DO14 | decyzja inwestora 28.12.2026 (P-286): bez ściemniania i bez modułów PWM; pary styków w jednym obwodzie |
| WE | WE-E6-39 | DZ-P, DZ-S | pompa, sonda poziomu, pływak | (−4,00; −16,00) → (15,90; -27,90) | kable C316, C317: 21 → ok. 46 m, pompa 3×4 mm² |
| WE | WE-E6-40 | NAW | elektrozawory 24 V AC | (−3,00; −19,00) → (15,75; -25,75) | kabel C318: 23 → ok. 45 m, 12 żył (7 zaworów, wspólna, 4 wolne) |
| WE | WE-E6-41 | GRUNT | czujnik wilgotności | (−3,00; −21,00) → (9,90; -20,40) | środek trawnika głównego, wzdłuż trasy kabli |
| WE | WE-E6-42 | BW, FT, ZK/FO, SZ | brama, furtka, złącza, sonda szamba | położenia wg E6-06 / CSV (bez zmian od rev. C) | w rev2 położenia robocze |
| WK | WK-E6-43 | teren ogrodu | rzędne PZT | ogród nawieziony do P153,88–153,95 (ok. 316 m³ nasypu + 69 m³ ziemi urodzajnej) | PB: „bez zmian rzędnych terenu na granicy” — uzgodnić z projektantem PB; woda nie może spływać na działki sąsiednie (art. 234 Prawa wodnego) |
| WK | WK-E6-44 | cokół budynku | izolacja przeciwwodna i XPS | do min. +0,30 ponad nowy teren | teren przy ścianach podniesiony o ok. 0,37 m względem PB |
| WK | WK-E6-45 | podmurówka oporowa | ogrodzenie zach., płd., wsch. (ok. 107 m) | prefabrykaty L h ok. 1,15; 0,5–0,6 m nad terenem sąsiada; stopa 0,70 m w głąb działki, wierzch ≥ 0,95 m pod terenem | sprawdzenie konstruktora; rev. G: nad stopą rośnie żywopłot (korzeń płytki) |
| WK | WK-E6-46 | pergola 10,22 × 4,12 | belka na ścianie kuchni i jadalni nad nadprożami +2,30, naroże salonu, 4 słupy | konsole termoizolacyjne; stopy 40 × 40 × 90 | w rev. C było 8,05 m; nośność, mostki termiczne, obciążenie śniegiem |
| WK | WK-E6-47 | pole pod jacuzzi | płyta C20/25 12 cm pod wspornikami | obciążenie ≈ 4 kN/m² | sprawdzenie konstruktora |
| WK | WK-E6-48 | nadproże bramy i podsufitka wnęki | bruzda na profil LED 3 × 3 cm + przepust kabla | przed tynkowaniem | bez osłabienia nadproża: bruzda tylko w ociepleniu |
| WK | WK-E6-49 | szpaler winorośli | 3 słupki 60 × 40 × 3 (rev. H–J) | usunięty | rev. K: bez winorośli, decyzja inwestora 26.12.2026 (P-224) |
| WK | WK-E6-50 | ZG, szklarnia | posadowienie | ZG 6,25 m przy granicy na wkrętach gruntowych (0,65 m od przyłącza wody): domek gospodarczy 2,05, drewutnia 2,20, wiata śmietnika 2,00; szklarnia na cokole, 1,0 m od ZD | rev. F: nowy podział długości |
| WK | WK-E6-51 | huśtawka i wieża | zestaw ogrodowy na kotwach | podpory ≥ 4,0 m od sondy SG1; belka h 2,10 | kotwy wg producenta, po wykonaniu sond i nasypu |
| WK | WK-E6-52 | obrys budynku | lico elewacji w modelu ogrodu | PB A01 → model domu wg PW K K-2: rdzeń 24 cm + EPS 20 / 25 cm + 2 cm warstwy wykończeniowej (PB SZ1/SZ2); różnica do 130 mm | decyzja inwestora 2026-12-18: wymiary budynku wg projektu konstrukcyjnego (podstawa dla wykonawcy); tarasy, chodnik, podest, pergola, grill, skrzynia, rury spustowe i punkty na elewacji przeliczone od nowego lica |
| WE | WE-E6-53 | RG/IO1 | wyjścia oświetlenia ogrodu (rev. L zamiast RG/PWM1–PWM3) | DO05, DO06, DO13–DO20; moduły PWM i wzmacniacze usunięte | P-286; rezerwa wyjść ≥ 20 % (P-285) |
| WE | WE-E6-54 | zasilacze LB i LW | zasilacze 24 V w garażu (rev. L zamiast ZAS-G1) | LZ-LB 40 W: garaż 1.15, pod stropem przy bramie; LZ-LW 40 W: garaż 1.15, ściana od wnęki wejściowej | obciążenie ≤ 80 %, obudowa natynkowa, dostęp z garażu |
| WE | WE-E6-55 | kable 230 V | zasilanie opraw z RG (rev. L zamiast kabli 24 V) | K23-F YKY 4×1,5 ok. 41 m; K23-ZACH YKY 3×1,5 ok. 18 m; K23-EL1 YDY 3×1,5 ok. 32 m; K23-ELW YDY 3×1,5 ok. 30 m; K23-LB YDY 3×1,5 ok. 15 m; K23-LW YDY 3×1,5 ok. 12 m; K23-PG YDY 7×1,5 ok. 17 m | spadek napięcia ≤ 0,05 % (3 % dopuszczalne); w jednym kablu tylko jeden obwód oświetlenia; RCD 30 mA |
| WE | WE-E6-56 | KL-T | klawisz scen na tarasie (nowy) | (4,62; -13,66) h 1,10: Kolacja, Ogród, Przyjęcie, wyłącz; Simon 55 Line w wersji zewnętrznej IP44 (do potwierdzenia u producenta) | RG/IO1.DI11–DI14 — L1: bez LAN i bez HA, wejścia i wyjścia w tym samym module |
| WE | WE-E6-57 | przepusty elewacji | GN-W1, GN-W2, GN-K2, EL1, K-Z, K-SL3 | GN-W1/W2 y −3,90 → -4,00 (poza trzpieniami T-0.3, T-0.4); GN-K2 bez zmian, przepust przez SZ5 na y −17,25, kabel w ociepleniu; EL1 0,31 m od osi SW18; K-Z y −7,00 → −6,50, K-SL3 przez ten sam przepust (było: naroże SZ9/SZ19 w 1.14) | KT-10: przepust w polu jednej ściany, poza trzpieniami i stykami ścian; wszystkie przepusty przed ociepleniem, uszczelnione (WK-E6-44) |
| WE | WE-E6-58 | LZ-SL2, LZ-SL3, LZ-PG | zasilacze lokalne LED ogrodu | LZ-SL2 (słupek SL2) IP67 20 W, 12 W; LZ-SL3 (słupek SL3) IP67 20 W, 7 W; LZ-PG1 (puszka przy W19 pod belką pergoli) IP67 40 W, 24 W; LZ-PG3 (puszka przy W19 pod belką pergoli) IP67 40 W, 24 W | rev. L: bez wzmacniaczy PWM i bez Cat.6; obciążenie ≤ 60 %. Prąd rozruchu zasilaczy ≤ zdolność styku przekaźnika — do sprawdzenia WE |
| WE | WE-E6-59 | FT/VD | stacja furtki | słupek z zamkiem i LIST → wideodomofon IP SIP PoE z klawiaturą kodową (P-233), kabel C309 bez zmian | rev. K: domownik otwiera kodem lub telefonem, gościom otwiera się z panelu HA1 albo telefonu |
| WS | WS-E6-60 | S3 + S4 | linie kroplujące | trzy sieci (wilgociolubne, sucholubne, drzewa) → jeden zamknięty ruszt w każdej rabacie, S3 od wschodu, S4 od zachodu | rev. P (P-314): dawne S4 i S5 zniesione; rośliny sucholubne na kroplownikach wpinanych przez 2 sezony |
| WE | WE-E6-61 | PIR09 | czujka światła wejścia (nowa) | (14,15; -3,31) h 2,40, SATEL OPAL Plus, kabel C500 | rev. M (P-301): po 22:30 światło wejścia na ruch; sygnał przez SATEL do RG/IO1.DI15 |
| WS | WS-E6-62 | ST | studnia wiercona (nowa) | (17,30; -29,45), do 30 m, co najmniej 1,5 m³/h (założenia) | rev. N (P-308): uzupełnia zbiornik i zasila kran ZO3; miejsce, głębokość i jakość wody ustala hydrogeolog |
| WE | WE-E6-63 | ST-P | pompa w studni (nowa) | RG-Q43, kabel C501 YKY 3×4 ok. 52 m | rev. N (P-308): zezwolenie RG/IO1.DO12, start i stop ze sterownika ciśnieniowego w NAW |
| WS | WS-E6-64 | S1–S6 | układ rur i zraszacze | 32 → 46 zraszaczy, łuki tylko 90, 180 i 270°, zasięgi poza nawierzchnią, domem i placem zabaw; pętle trawnika S1, S2, S5 | rev. P (P-314): uwagi inwestora 28.12.2026; każda sekcja do 1,5 m³/h; trzy przejścia pod dojściem i chodnikiem w rurach Ø 50, nic pod podjazdem; arkusze E6-05 i E6-13 |
