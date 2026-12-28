# 03 — Teren i ogród (strefa zewnętrzna)

- **Status ogólny:** `E6_REV_P` — ogród zaakceptowany przez inwestora 2026-12-27 (P-266, rev. K); oświetlenie zmienione wg decyzji inwestora z 2026-12-28 (P-286).
- **Karta strefy:** [`teren.yaml`](teren.yaml). Geometria i rośliny: model `Srodowisko/narzedzia/ogrod/e6.py`.
- **Instalacje terenu i połączenia z domem:** [`01_Baza_Domu/instalacje/teren_ogrod.yaml`](../../01_Baza_Domu/instalacje/teren_ogrod.yaml) → kontrole KT-01…KT-16 w [`03_instalacje/wyciag_instalacji.md`](03_instalacje/wyciag_instalacji.md) (generuje `scal_dom.py`).
- **Tom:** `03_Projekt_Techniczny_Domu/07_Zagospodarowanie_Terenu_i_Ogrod/19_Projekt_Zagospodarowania_Terenu_i_Ogrodu_E6_revL.pdf` (opis + 12 arkuszy), DWG, PDF arkuszy i zestawienia CSV.

## Bramki
- **Bramka 1 — Funkcja 2D (`01_funkcja/`):** E6-01, E6-07 — zaakceptowana.
- **Bramka 2 — Zieleń, materiały i wizualizacje (`02_zielen/`):** E6-02, E6-04, E6-08…E6-12, 48 wizualizacji — zaakceptowana.
- **Bramka 3 — Instalacje (`03_instalacje/`):** E6-03, E6-05, E6-06, E6-13 — do uzgodnień z projektantami.

## Rev. P (2026-12-28, P-314, uwagi inwestora do E6-05)
| Było (rev. O) | Jest (rev. P) |
|---|---|
| 35 zraszaczy, łuki 90–250°; zasięgi zachodziły na chodnik, żwir i plac zabaw | 46 zraszaczy, łuki tylko 90, 180 i 270° po krawędzi; zasięg na nawierzchni, domu i u sąsiada: 0 |
| linie kroplujące jako zarys strefy, trzy sieci w jednej rabacie | jeden zamknięty ruszt w każdej rabacie, rysowany co do emitera, z pętlą przy drzewie |
| 7 sekcji | 6 sekcji: S1, S2, S5 trawnik; S3, S4 rabaty; S6 jadalne |
| jeden arkusz E6-05 | E6-05 zraszacze i zasięgi, E6-13 rury, linie kroplujące i detale |

## Rev. O (2026-12-28, P-312, P-313)
| Było (rev. N) | Jest (rev. O) |
|---|---|
| pętle S3 i S5 pod podjazdem, część rur pod placem zabaw i przy pniach | po dwie pętle, zachodnia i wschodnia; nic pod podjazdem, tarasem ani placem zabaw; co najmniej 0,5 m od pni |
| 6 sekcji, S2 bierze 2,4 m³/h | 7 sekcji, każda do 1,4 m³/h (studnia założona na 1,5) |
| 32 zraszacze, równomierność DU 78–85 %, jedno suche oczko | 35 zraszaczy, DU 81–91 %, najsłabsze miejsce co najmniej połowa średniej |
| pompa zbiornika 2,5 m³/h | 1,8 m³/h przy 4,5 bar |

Bez stałej rury z domu do zbiornika: awaryjnie wąż z kranu ZO2. Położenia zraszaczy liczy `e6_zraszacze_opt.py`, trasy sprawdza `e6_naw.kontrola_rur()` (KT-02).

## Rev. N (2026-12-28, P-308…P-311, decyzje inwestora)
| Było (rev. M) | Jest (rev. N) |
|---|---|
| zbiornik 6 m³, dolewka z wodociągu | zbiornik 5 m³, uzupełniany ze studni w sezonie, sonda poziomu i pływak |
| kran przy szklarni z deszczówki, kran przy drewutni | kran przy szklarni ze studni; przy drewutni bez kranu |
| sekcje w układzie gałęziowym | każda sekcja w zamkniętej pętli |
| studzienka zaworów na krawędzi zbiornika | komora 80 × 120 obok: zawory, filtry, spusty, przyłącza sprężarki |
| 2 + 2 głośniki | 1 głośnik w belce pergoli |
| dwa okna parteru i dwa okna piętra poza kamerami | CAM08, CAM09, CAM10 |

Do potwierdzenia: studnia (miejsce, głębokość, wydajność, żelazo i twardość wody). Wizualizacje bez zmian.

## Rev. M (2026-12-28, P-301…P-307)
| Było (rev. L) | Jest (rev. M) |
|---|---|
| sceny „na ruch” bez żadnej czujki | czujka PIR09 przy wejściu, brama wjazdowa jako drugi sygnał |
| brak ustalonego sposobu włączania | tabela `oswietlenie_sterowanie` w `teren_ogrod.yaml` |
| klawisz „Jacuzzi” | „Ogród” (świecą drzewa) |
| drenaż ok. 1,2 m³ | skrzynki 9,0 × 2,0 × 0,42 m, 7,2 m³ |
| pompa 4,2 bar, zapas 0,06 bar | co najmniej 4,8 bar, naczynie 24 l |
| blokada gruntu na wszystkie sekcje, dolewka bez limitu | S6 bez blokady, dolewka po 45 min z przerwą |

Zmienione arkusze: E6-03, E6-05, E6-06. Pozostałe różnią się tylko literą rewizji. Kamery, punkt Wi-Fi i czujka PIR09 są na E6-06. Tom ogrodu w `03_Projekt_Techniczny_Domu` jest nadal rev. L.

## Rev. L (2026-12-28, P-286)
| Było (rev. K) | Jest (rev. L) |
|---|---|
| 12 grup ściemnianych, 3 moduły PWM w RG, wzmacniacze przy zasilaczach, sygnał Cat.6 | 10 grup włącz / wyłącz na przekaźnikach RG/IO1; klawisz KL-T na wejściach tego samego modułu |
| zasilacz 240 W w RG i lokalne 60/40/40/240 W | oprawy 230 V z zasilaczem w środku; 6 małych zasilaczy 24 V (20–40 W) przy taśmach i drzewach: garaż, SL2, SL3, puszka przy W19 |
| girlanda, 6 reflektorów i 3 grzybki w rabatach | bez girlandy; w 9 miejscach rabat tylko puste rury z pilotem |
| taśma 24 V w kalenicy szklarni | zwykła oprawa IP65 230 V, włączana z drzewami |
| dwie belki pergoli razem | PG1 od domu i PG3 od ogrodu osobno |

Nie zrobiono: wizualizacje wieczorne pokazują jeszcze światło rev. K. Modele opraw do wyboru.

## Rev. K (2026-12-27)
| Było (rev. J) | Jest (rev. K) | Dlaczego |
|---|---|---|
| 6 winorośli na szpalerze przy wsch. ogrodzeniu | miskant i hortensje w tej samej rabacie | trująca dla psa (P-224) |
| świdośliwa Lamarcka przed oknem gabinetu 1.04, reflektor OG3.9 | wolny trawnik | pełne światło w gabinecie (P-224) |
| ostnica 'Pony Tails' | preriowiec różnołuskowy, 19 szt. | ostnica w Białymstoku może wymarznąć, jej ości ranią psa (P-266) |
| arkusze A2, większość napisów poniżej 1,8 mm | plany i detale na A0, wszystkie napisy ≥ 1,8 mm | standard rysunków domu (KT-16) |
| wizualizacje z rev. H, dom wg PB | nowe wizualizacje, dom wg PW K | aktualny układ |

## Do uzgodnień (projektanci)
Lista w `teren.yaml` → `do_potwierdzenia`: zgoda projektanta PB na podniesienie terenu, fundamenty pergoli, płyta pod jacuzzi i podmurówka oporowa, badanie gleby, dobór zasilaczy 24 V.

## Wcześniej: polecenie inwestora 2026-12-18 i co zrobiono (rev. I)
„Popraw te błędy. Jeśli chodzi o budynek, jako ostateczne wymiary przyjmij projekt konstrukcyjny, bo to on będzie stanowił podstawę dla wykonawcy. Upewnij się również, że do wykonania projektu ogrodu przyjęte są te same standardy co do budynku.”

| Nr | Było (rev. H) | Jest (rev. I) | Kontrola |
|---|---|---|---|
| KT-11 | Obrys domu w ogrodzie z PB A01 — lico 40–130 mm dalej od domu niż w PW K | Obrys z modelu domu: rdzeń i ocieplenie parteru wg PW K K-2 (EPS 20 cm, przy narożach skrzydła wsch. i salonu 25 cm) + 2 cm warstwy wykończeniowej wg PB. Od nowego lica liczone: tarasy, chodnik (1,08 m), tarasik (1,57 m), podest (5,36 m), pergola (10,22 × 4,12), grill, skrzynia, kanapa, rury spustowe, AC-Z i punkty na elewacji. Podkład ścian na arkuszach z modelu domu zamiast K01 | OK: 22 odcinki elewacji = linie ocieplenia PW K K-2 (±10 mm), ogród = model domu |
| KT-13 | 11 z 12 grup ściemnianych w scenach na przekaźnikach RG/IO1.DO03–DO06 albo bez przydziału | Standard domu dla LED 24 V: 3 moduły boneIO ESP Dimmer LED gen2 w RG-A (PWM1: LB, LW, DOJ, DRF, ELW; PWM2: PG1, PG2, EL, GIR; PWM3: DRO, TRA, SZK; rezerwa 37,5–62,5 %), klawisz KL-T na tarasie (wejścia PWM2, L1). Moduły dopisane do `elektryka_sh.yaml` | OK |
| D2 (rev. J) | Rev. I: wszystkie zasilacze w RG, kable 24 V do 47 m (YDY 3×6 do pergoli, YKY 4×4 do SL2) | Reguła D2 domu: w słupkach SL2–SL4 i przy pergoli zasilacz lokalny IP67 (60/40/40/240 W, obciążenie ≤ 60 %) ze wzmacniaczem PWM — z RG tylko sygnał po Cat.6 i 230 V z RG-Q12 przez RG/IO1.DO05; z RG (ZAS-G1 240 W) tylko oprawy przy domu, front i rabata zach., kable ≤ 4×1,5 mm², ΔU ≤ 2,80 %. Z RG kablem 3×2,5 pergola miałaby 6,27 %, SL2 3,19 % | KT-16 OK (punkt D2) |
| KT-04 | Obliczenia PT02: RG-Q07 „Wallbox”, RG-Q04 „RPral”, RG-Q05 „PC”; RG-Q01 C25/6 mm²; RA-Q21 2,5 mm²; RP-Q10 | `obliczenia_pt2.py` wg rev2: RG-Q03 wallbox C20 YDY 5×6, RG-Q33 RPral C25 5×6, RG-Q31 sprężarka PC C16 5×4, RG-Q01 C40 5×10, RA-Q21 5×4, RPral-Q10. Kontrola sprawdza teraz także zabezpieczenie i przekrój | OK (9 obwodów zgodnych z rev2) |
| KT-10 | GN-W1/W2 w trzpieniach, GN-K2 bez muru, EL1 w osi SW18, DOL w murze SZ9, K-Z i K-SL3 na stykach ścian | GN-W1/W2 y −4,00; GN-K2 przepust przez SZ5 na y −17,25 (kabel 0,44 m w EPS); EL1 x 13,25; DOL x 0,70; K-Z y −6,50; K-SL3 przez przepust K-Z z garażu; nowy KL-T | OK (17 przepustów w polu jednej ściany) |
| KT-15 | 51 zmian E6 poza tomami domu | Rejestr 57 pozycji (rev. I: WK-E6-52, WE-E6-53…57); w bazie domu wdrożone moduły RG/PWM, zwolnione wyjścia, obwody PT02. Reszta czeka na akceptację E6 | UWAGA (stan wdrożenia) |
| KT-16 (nowa) | — | Standardy ogrodu = standardy domu: wymiary wg PW K, ±0,00 i osie, katalog (boneIO PWM / Shelly), 2700 K i CRI ≥ 90, ΔU ≤ 3 % i ρ = 0,0185, RCD 30 mA, YKY w gruncie, L1, rezerwy ≥ 30 %; rysunki: Arial, tabelka z polami Adres i Format, warstwy wg `szablony/standard.yaml` (dodana gałąź Z — teren i zieleń) | UWAGA: pismo < 1,8 mm |

## Decyzje inwestora · 26.12.2026 (P-224)

- Bez winorośli.
- Podniesienie terenu o 0,4–0,6 m po zgodzie projektanta.
- Bez drzewa przed oknem gabinetu (wariant W4).
- Furtkę domownik otwiera kodem lub telefonem, gościom otwiera się z panelu albo telefonu, można nadać kod czasowy. Stacja w słupku potrzebuje klawiatury kodowej (P-233).
