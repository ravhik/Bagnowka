# Wyciąg instalacji — 1.01 Wiatrołap

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (17 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `GN1` | G | 11525, -5805, 300 | W | RPral | RPral-Q04 / — | Gniazdo 2P+Z 16 A gospodarcze na panelu dębowym SW09 (420 mm) pod konsolą wiszącą E01 (h +300, poza obrysem luster!) |
| `GN86` | L | 11520, -6565, 2000 | W | RPral | RPral-Q02 / RPral/PWM2.CH1-2 | Wypust kablowy 24 V DC ukryty za lustrem 2 (BEZ gniazda 230 V!) — zasilanie profili LED K2 z zasilacza 24 V w rozdzielnicy RPral |
| `K1a` | L | 10700, -5400, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | tuba natynkowa 60°, wys. ok. 120 mm • Oś sufitu wiatrołapu x 10,70 (między E12a a SW09); 0,49 m od ściany Dz1 — próg, konsola E01 i twarz wchodzącego |
| `K1b` | L | 10700, -6600, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | tuba natynkowa 60°, wys. ok. 120 mm • Oś sufitu x 10,70, y −6,60 — naprzeciw dużego lustra 1100 mm i frontu szafy E12a (rytm 1200 mm) |
| `K1c` | L | 10700, -7625, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | tuba natynkowa 60°, wys. ok. 120 mm • Oś sufitu x 10,70, y −7,625: poza łukiem drzwi loftowych E06 (R 950, wys. 2760) i 0,40 m od wywiewu W-1.01 |
| `K1d` | L | 8750, -5620, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | tuba natynkowa 60°, wys. ok. 120 mm • Środek przedsionka do garażu D-1.15a (między SW02, Dz1 i szafką na buty E12b z łukiem R240) |
| `K2` | L | 11504, -6565, 2000 | W | RPral | RPral-Q02 / PWM2.CH1-2 | LED luster (pionowe i górne profile 24 V w wnękach obu luster 380 mm i 1100 mm na SW09, 2700–3000 K, CRI≥95, ściemniane PWM2) |
| `KD01` | K | 9130, -4460, 1200 | S | SATEL | — / kontroler KD-T | Czytnik linii papilarnych z klawiaturą i przyciskiem dzwonka przy Dz1; model do doboru razem z drzwiami |
| `KD02` | K | 10165, -4760, 1050 | S | SATEL | — (12 V z zasilacza buforowego SATEL) / kontroler KD-T | Zamek motoryczny Dz1 12 V + przepust drzwiowy; sam rygluje po zamknięciu, od środka zawsze otwiera klamka, z zewnątrz klucz |
| `KL1` | K | 11380, -4915, 1100 | S | RPral | — (SELV 24 V z PS24) / k1→IO1.DI01; k2→PWM2.IN1 | Stacja 2-klawiszowa na ścianie płn. przy Dz1 (oś x 11,38, h +1100 = 190 mm nad konsolą E01): k1 K1 (długie: Wyjście), k2 K2 |
| `KN-P1` | L | 11525, -7412, 300 | W | RPral | RPral-Q01 / IO1.DO03 | nocna dopuszkowa 230 V • Panel dębowy strefy bezpiecznej SW09 (h +300, środek panelu 595 mm), oświetla próg drzwi loftowych E06 |
| `KT01` | T | 10760, -4760, 1100 | S | SATEL | — (SATEL) / Z01 | Kontaktron, drzwi Dz1. |
| `MAN01` | T | 9860, -6880, 1450 | E | SATEL | — (SATEL) / magistrala KPD | Manipulator alarmowy SATEL w płn. skrzydle zamkniętej szafy E12a (h +1450, dostęp przy wejściu Dz1 i przejściu z garażu) |
| `MW1` | K | 10700, -6000, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO1.DI06 + PWM2.IN5 | Czujnik obecności mmWave/HF 24 V DC, natynkowy sufitowy na osi x 10,70 w połowie między K1a i K1b (600 mm odstępu) → K1/K2 dzień-noc |
| `PIR01` | T | 11460, -4960, 2600 | S | SATEL | — (SATEL) / Z22 | Czujka alarmowa PIR/dualna SATEL Z22 w narożniku płn.-wsch. nad Dz1 i konsolą (h +2600, poza lustrami, pole na Dz1/D-1.15a/E06) |
| `TP01` | H | 10700, -6300, 0 | W | TS01 | — / → TS01 wejście FS | Czujnik podłogowy NTC w rurce osłonowej Ø16 zaślepionej od puszki TS01 do wolnej posadzki 1.01 |
| `TS01` | H | 11525, -7234, 1500 | W | LS01 | — (24 V z LS) / → LS01 strefa Z5 (sterujący) | Czujnik temperatury w puszce pod zaślepką ze szczelinami, bez pokrętła i nastawy na miejscu, w polu dębowej okładziny SW09, między lustrem a otwartymi drzwiami E06; strefa LS01.Z5 (1.01 + 1.12) |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO01.06` | CO01 | podlogowe | 200 mm | 99.8 m | 341 W | TAK | TS01 (LS01.Z5) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.01` | Wywiew | 20 | 1 szt. | 10700, -7225 | Wywiew ze strefy wejściowej — na osi sufitu x=10700, 0,40 m od K1c |

## 5. Połączenia z terenem i ogrodem — E6 rev. K, czeka na akceptację (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `LW` | oświetlenie | grupa LW: LED we wnęce wejściowej (36,7 W) | — | — | RG-Q42 | ZAS-G1 w RG (A), RG/PWM1.CH2, kabel K24-LW; profil 5,2 m w podsufitce +2,30 | — |
| `K-F` | elektryka | przepust trasy kablowej do ogrodu | 8600, -4440 | w gruncie | — | oprawy frontu: wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; rev. I: kabel 24 V K24-F z RG/PWM1 (22,3 m) | — |
