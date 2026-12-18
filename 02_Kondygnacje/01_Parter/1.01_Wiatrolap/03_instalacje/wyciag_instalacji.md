# Wyciąg instalacji — 1.01 Wiatrołap

> Wygenerowano automatycznie przez `scal_dom.py` z centralnej bazy domu (`01_Baza_Domu/instalacje/`). **Nie edytuj tego pliku ręcznie.**

## 1. Elektryka, oświetlenie i Smart Home (17 punktów)
| ID | Grupa | X, Y, Z [mm] | Normalna | Szafa | Obwód / Moduł | Funkcja |
|---|---|---|---|---|---|---|
| `GN1` | G | 11490, -6600, 300 | W | RPral | RPral-Q04 / — | Gniazdo 2P+Z 16 A, gospodarcze |
| `GN86` | G | 11520, -5500, 2000 | W | RPral | RPral-Q02 / RPral/PWM2.CH1-2 | Puszka przyłączeniowa 24 V za lustrami K2 (bez 230 V) |
| `K1a` | L | 10680, -5300, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | downlight 60° • Oś drzwi wejściowych x 10,68 (skrzydło 10,16–11,19); 0,64 m za progiem — twarz wchodzącego, zamek; początek rytmu 1,30 m do węzła z korytarzem (K4a) |
| `K1b` | L | 10680, -6600, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | downlight 60° • Oś drzwi; y = środek konsoli podwieszanej (−6,20…−7,10) — blat konsoli, klucze; lustra z własnym LED (K2) |
| `K1c` | L | 10680, -7900, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | downlight 60° • Oś drzwi, rytm 1,30 m; pufa (−7,21…−7,65) i przejście do holu; wywiew 1.01 (−7,40) w osi między K1b i K1c |
| `K1d` | L | 8750, -5460, 2800 | SUFIT | RPral | RPral-Q01 / IO1.DO01 | downlight 60° • Przedsionek do garażu: oś drzwi do garażu y −5,46 (skrzydło −5,06…−5,87), środek pasa 7,80–9,70 |
| `K2` | L | 11488, -5500, 1150 | W | RPral | RPral-Q02 / PWM2.CH1-2 | LED lustra (pionowe pasy) • Dwa pionowe pasy LED na zewnętrznych krawędziach luster pełnej postaci (y −5,10 / −5,90, h 0,30–2,00): twarz i sylwetka oświetlone z boków, bez cieni pod oczami |
| `KD01` | K | 11200, -4580, 1200 | S | SATEL | — / Wiegand → kontroler w 1.14 | Czytnik RFID/PIN przy Dz1 (zintegrowany z domofonem FT-W) |
| `KD02` | K | 9300, -4760, 1050 | S | SATEL | — (12 V z zasilacza buforowego SATEL) / kontroler wejścia (SATEL ACCO-KLCDR lub czytnik SIP) w 1.14 | Zamek motoryczny Dz1 12 V + przepust drzwiowy |
| `KL1` | K | 11245, -4930, 1050 | S | RPral | — (SELV 24 V z PS24) / k1→IO1.DI01; k2→PWM2.IN1 | Stacja 2-klaw.: k1 K1 (długie: scena Wyjście), k2 K2 |
| `KN-P1` | L | 9700, -7300, 300 | E | RPral | RPral-Q01 / IO1.DO03 | nocna dopuszkowa • Ściana zach., h 0,30 — światło nocne na drodze drzwi wejściowe → hol |
| `KT01` | T | 10760, -4760, 1100 | S | SATEL | — (SATEL) / Z01 | Kontaktron, drzwi Dz1. |
| `MAN01` | T | 7900, -5950, 1500 | E | SATEL | — (SATEL) / magistrala KPD | Manipulator w szafie wejściowej. |
| `MW1` | K | 10150, -6850, 2800 | SUFIT | RPral | — (SELV 24 V z PS24) / IO1.DI06 + PWM2.IN5 | Czujnik obecności mmWave/HF 24 V DC, wyjście NO, regulacja zasięgu i progu jasności, puszka sufitowa Ø60 → K1/K2 dzień-noc |
| `PIR01` | T | 11250, -6490, 2400 | W | SATEL | — (SATEL) / Z22 | Czujka alarmowa PIR/dualna. Zweryfikować pole detekcji. |
| `TP01` | H | 10530, -6320, 0 | E | TS01 | — / → TS01 wejście FS | Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny |
| `TS01` | H | 11380, -4920, 1500 | S | LS02 | — (24 V z LS) / → LS02 strefa Z5 (sterujący) | Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę LS02.Z5 (1.01 + 1.02) [rev2] |

## 2. Instalacje sanitarne WOD-KAN (0 przyborów)
_Brak przyborów WOD-KAN w tym pomieszczeniu._

## 3. Ogrzewanie podłogowe / ścienne i chłodzenie (1 pętli)
| Pętla | Rozdzielacz | Typ | Rozstaw | Dł. [m] | Moc [W] | Chłodzenie pasywne | Termostat |
|---|---|---|---|---|---|---|---|
| `CO02.01` | CO02 | podlogowe | 200 mm | 66.5 m | 341 W | TAK | TS01 (LS02.Z5) |

## 4. Wentylacja / Rekuperacja (1 punktów)
| ID | Rodzaj | Wydatek [m³/h] | Kanały 51×132 | X, Y [mm] | Uwaga |
|---|---|---|---|---|---|
| `W-1.01` | Wywiew | 20 | 1 szt. | 10600, -7400 | Wywiew ze strefy wejściowej |

## 5. Połączenia z terenem i ogrodem — E6 rev. I, czeka na akceptację (2 punkty)
> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.

| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |
|---|---|---|---|---|---|---|---|
| `LW` | oświetlenie | grupa LW: LED we wnęce wejściowej (36,7 W) | — | — | RG-Q42 | ZAS-G1 w RG, RG/PWM1.CH2, kabel K24-LW; profil 5,2 m w podsufitce +2,30 | — |
| `K-F` | elektryka | przepust trasy kablowej do ogrodu | 8600, -4440 | w gruncie | — | oprawy frontu: wzdłuż wsch. krawędzi dojścia (x 11,70) i y 5,45 do grabu F3; rev. I: kabel 24 V K24-F z RG/PWM1 (22,3 m) | — |
