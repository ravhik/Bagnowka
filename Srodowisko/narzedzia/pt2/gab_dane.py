# -*- coding: utf-8 -*-
"""Gabinet 1.04 (pokój programisty, gościnny, w przyszłości druga sypialnia) — koncepcja Bramki 1 i 2 z nakładką Smart Home,
rev. 4 (2026-12-19, po uwagach inwestora do rev. 1–3). Jedno źródło geometrii dla rysunków (cad_gabinet.py), wizualizacji
(render_gabinet.py, Blender) i testu (Srodowisko/testy/test_gab_kolizje.py). Czysty Python — czyta go też Python Blendera.

Układ osi 1/A [mm], z od posadzki ±0,00. Lica ścian = budynek.yaml (rdzeń wg PW K) + tynk 15 mm. Wymiary sprzętu z kart
producentów (LEGO, Bambu Lab) albo oznaczone jako „założenie” / „do potwierdzenia”.

Wytyczne inwestora (2026-12-19): gabinet programisty; na ścianie od łazienki kanapa rozkładana dla gości, na starość druga sypialnia
z łóżkiem 140 (szafka nocna z łącznikiem światła górnego, lampka ze światłem nocnym); biurko 180 × 80, monitor panoramiczny + laptop,
fotel ergonomiczny na kółkach; oświetlenie centralne + lampka na monitorze; na ścianie od pralni komoda na dokumenty; drukarka 3D
Bambu Lab P1S; podświetlana witryna na największe auta LEGO; roślina.
Uwagi do rev. 1: kanapa dosunięta do narożnika; przy kanapie stoliczek (nie szafka nocna), bliżej okna; łącznik światła bliżej okna —
w wersji z łóżkiem 140 nad szafką nocną; na ścianie z witryną TV 65″ nad komodami; drukarka na podłodze albo w stabilnej szafie
(podłoże, które nie buja się podczas pracy); najwyższa jakość modeli.

Rozwiązanie rev. 2:
  • kanapa DL w narożniku płd.-wsch.; przy jej wsch. końcu, przy oknie O3, stoliczek Ø 400 — w wariancie S w tym samym miejscu
    szafka nocna 380 × 380, nad nią KL4 (światło górne, lampka), GN8 z USB-C, za nią gniazdo lampki GN8a;
  • ściana zach.: witryna LEGO przy oknie O4 + komody (lowboard 1650 × 450 × 700 na cokole, kotwione do SW11) z TV 65″ na zabudowie
    z płyt z LED na obwodzie (preferencja inwestora z sypialni 1.07); drukarka P1S we wnęce komody M1 przy drzwiach — stoi na płycie
    granitowej na sztywnym dnie korpusu, który stoi na posadzce i jest przykręcony do muru (nie buja się); AMS obok w szufladzie M2;
  • łóżko wariantu S zagłówkiem do ściany wsch., bokiem przy ścianie łazienki — w obrysie rozłożonej kanapy.
Uwagi do rev. 2 (2026-12-19): zabudowa za TV spójna z meblami obok; zamiast zielonego panelu nad kanapą obrazy / zdjęcia; bez panelu
za monitorem; przy biurku coś na ścianie — stopy często dotykają ściany.
Rozwiązanie rev. 3:
  • zabudowa za TV z tej samej płyty F4 kaszmir co komody i witryna, połączona bokiem z witryną (jak zabudowa TV z szafą w 1.07),
    od blatu komód do górnej krawędzi witryny (jedna linia +2,20); halo G6 na krawędzi górnej i płd.; kable w przestrzeni 50 → blat;
  • nad kanapą galeria 3 zdjęć 50 × 70 w osi kanapy (dół 200 nad oparciem); w wariancie S bez szkła (akryl), zawieszki z blokadą;
  • GN7 i LAN01 przy prowadnicy kabli, poza zasięgiem stóp (reguła G-08); ściana za biurkiem farbą klasy 1 (zmywalna) — osłonę ściany
    inwestor odrzucił;
  • okna bez karniszy, maskownic i zasłon — żaluzje fasadowe N1, N2 dają zacienienie, prywatność i zaciemnienie (G3a usunięty);
  • ściana od pralni jako jeden mebel: witryna w narożniku przy O4 (blenda 40), komoda 1800 = 3 × 600 połączona z nią bokiem, szuflady
    M2 i M3 w jednej linii, cokół cofnięty 80 jak w 1.07, wnęka drukarki wyłożona antracytem jak plecy witryny;
  • kwiatek na biurku (prawy tylny narożnik, światło z O3 i O4) zamiast fikusa przy kanapie.
Uwagi do rev. 3 (2026-12-19): przycisk żaluzji zewnętrznych i oświetlenia przy wejściu; gniazda przy biurku w poziomie; przeanalizować
i poprawnie rozmieścić wszystkie gniazda i łączniki z uwzględnieniem Smart Home.
Rozwiązanie rev. 4 (osprzęt — tabela RAMKI jest źródłem położenia punktów, rysunków i modeli):
  • wejście: po stronie klamki dwie ramki poziome ze wspólną krawędzią od drzwi (P-281) — 4× na +1,10: czujniki i klawisze (moduł światła
    KL3 bliżej drzwi, moduł żaluzji KL3-ROL obok: osobno okno O3 i O4), gniazdo ogólne GN53 z oprawą nocną LN01 +0,30;
  • stacja przy biurku usunięta (ściana przy O3 czysta; jej ID KL5 należało do łazienki 1.05); czujniki znad kanapy przeniesione na oś wejścia;
  • biurko: GN7 w ramce poziomej 4× i LAN01 w jednej linii +0,30, na prawo od strefy stóp;
  • przy kanapie / łóżku: jedna ramka pozioma 2× +0,70 (KL4 od okna | GN8 z USB-C), pod nią 2× +0,30 (GN8a sterowane | GN8b stałe) — wspólna oś;
  • wszystkie ramki poziome, cztery wysokości: 0,30 / 0,70 / 1,05 / 1,50 (reguła G-11); ID i kanały bez kolizji z resztą domu (reguła G-10).
"""
import math

H = 2800                    # światło parteru (strop monolityczny, bez sufitu podwieszanego)
XW = 13915                  # lico ściany zach. SW11 / SZ15 (rdzeń 13900 + 15)
XE = 17625                  # lico ściany wsch. SZ17 (rdzeń 17640 − 15)
YN = -3784                  # lico ściany płn. SZ16 (rdzeń −3769 − 15)
YS = -7354                  # lico ściany płd. SW12 (rdzeń −7369 + 15) — od x 15,60 łazienka 1.05 (umywalki U1A/U1B za ścianą)
XC, YC = (XW + XE) / 2, (YN + YS) / 2       # środek pokoju (15770, −5569) — oprawa G1

# --- otwory (budynek.yaml; tu tylko odczyt)
OKNO_O4 = (14600, 15700, 0, 2300)          # RU w ścianie płn. (x0, x1, z0, z1)
OKNO_O3 = (-5669, -4769, 0, 2300)          # RU w ścianie wsch. (y0, y1, z0, z1)
DRZWI = (14020, 14940, 0, 2080)            # D-1.04 z komunikacji 1.02, skrzydło 810 do pokoju
ZAWIAS = (14075, -7384)                    # zawias przy ościeżu zach. (budynek.yaml), otwieranie na płn.
SKRZYDLO = 810
# PROPOZYCJA (stolarka Woodec, do potwierdzenia przy zamówieniu): O4 zawiasy zach. — otwarte skrzydło przy witrynie, nie w biurku;
# O3 zawiasy płd. — otwarte skrzydło poza strefą fotela; przy otwarciu na oścież przesuwa się lekki stoliczek (uchył bez kolizji)
ZAWIAS_O4 = (OKNO_O4[0] + 15, YN)          # skrzydło 1070, po otwarciu wzdłuż x ≈ 14,62…14,70
ZAWIAS_O3 = (XE, OKNO_O3[0] + 15)          # skrzydło 870, po otwarciu wzdłuż y ≈ −5,57…−5,65

# --- układ
BX0, BX1, BY0, BY1 = 15775, 17575, -4640, -3840     # biurko 1800 × 800 (75 od ościeża O4, 50 od ściany wsch., 43 przed osłoną ściany)
BH, BH_STOJ = 750, 1150                             # blat: siedząco / stojąco (stelaż elektryczny 620…1270)
KRZ = (16675, -5000)                                # oś fotela = oś monitora
BLN = 40                                            # blenda witryny przy ścianie płn. (drzwi witryny otwierane ≥ 90°)
WY0, WY1, WD, WH = -4624, YN - BLN, 450, 2200       # witryna 800 × 450 × 2200 w narożniku przy O4 (rev. 3: bez zasłony — bez pasa 200)
LY0, LY1, LD, LH = -6424, WY0, 450, 700             # komoda 1800 × 450 × 700 (3 × 600), połączona bokiem z witryną; 150 przed otwartym skrzydłem drzwi
M1 = (LY0, LY0 + 600)                               # wnęka drukarki P1S (otwarta, wyłożona antracytem), dno korpusu na cokole pełnym
M2 = (LY0 + 600, LY0 + 1200)                        # szuflada z AMS + szuflada filamentów
M3 = (LY0 + 1200, LY1)                              # dokumenty: szuflada + teczki zawieszkowe A4
ZS = 388                                            # podział szuflad M2 i M3 w jednej linii (fronty 284 / 282, fuga 3, front–blat 4)
CR = 80                                             # cofnięcie cokołu komody i witryny (jak konsola 1.07 — efekt lewitacji)
PY0, PY1 = LY0, WY0                                 # zabudowa za TV (rev. 3): od płd. końca komód do boku witryny — 1670, połączona z witryną
PZ0, PZ1 = LH, WH                                   # od blatu komody (+0,70) do górnej krawędzi witryny (+2,20) — jedna linia zabudowy
PTV_MAT = __import__("os").environ.get("GAB_PTV", "ryflowany")  # zabudowa TV: ryflowany (F4 z frezami — przyjęty) | antracyt (alternatywa D9)
TVY = (PY0 + PY1) / 2                               # oś TV = oś zabudowy = oś komody (y −5524)
TVW, TVH, TVZ = 1446, 832, 1300                     # TV 65″ (ok. 1446 × 832 × 45 — model do wyboru), środek ekranu +1,30
SX0, SX1, SY0, SD = 15560, 17610, YS + 20, 990      # kanapa DL 2050 × 990 w narożniku płd.-wsch.
SY1 = SY0 + SD                                      # przód kanapy −6344
SY1R = SY0 + 1450                                   # przód po rozłożeniu −5884 (spanie ok. 1960 × 1400)
STO = (17405, -5680, 200, 500)                      # stoliczek przy kanapie (x, y, promień, wys.) — przy oknie O3
SNY0, SNY1, SNX0, SNX1, SNH = -5894, -5514, 17225, 17605, 500   # wariant S: szafka nocna 380 × 380 × 500 w tym samym miejscu
LOZ = (15525, YS, XE, -5894)                        # wariant S: łóżko 140 × 200 (rama 2100 × 1460) zagłówkiem do ściany wsch.
LMN_S = (STO[0] + 20, STO[1] + 105)                 # lampka na stoliczku — po stronie okna (abażur Ø 200 nie zasłania KL4)
LMN_N = ((SNX0 + SNX1) / 2, SNY1 - 110)             # lampka na szafce nocnej — po stronie okna (abażur Ø 200 w obrysie szafki)
KWI = (17450, -3990, 70, 430)                       # kwiatek na biurku: x, y, promień doniczki, wysokość z rośliną (prawy tylny narożnik blatu)
GAL_W, GAL_H, GAL_G, GAL_Z0 = 500, 700, 60, 1050     # galeria nad kanapą (rev. 3): 3 zdjęcia 50 × 70 w pionie, odstęp 60, dół +1,05
GAL_X0 = (SX0 + SX1) / 2 - (3 * GAL_W + 2 * GAL_G) / 2   # 15775 — oś galerii = oś kanapy
STOPY = (KRZ[0] - 450, KRZ[0] + 450)                # strefa stóp przy ścianie za biurkiem: oś fotela ± 450 (założenie: stopy wyprostowane, obrót fotela)
NAWIEW = (15150, -4800)                             # N-1.04 — PROPOZYCJA (było 15,60 / −5,81 — 0,30 m od oprawy G1)
DET = (14800, -6250)                                # czujka dymu nad wnęką drukarki (SATEL, nowa strefa)
CZ = (16700, -5600)                                 # czujnik ruchu kierunkowy w stropie (noc) — pole przy boku łóżka / kanapy

# --- samochody LEGO Technic (wymiary modeli wg LEGO: dł. × szer. × wys. [mm]) — półki witryny od dołu
AUTA = [  # id, model, dł, szer, wys, kolor (render) — poziomy od dołu
    ("CAR1", "Bugatti Chiron 42083", 560, 320, 140, "bugatti"),
    ("CAR2", "Lamborghini Sián FKP 37 42115", 600, 250, 130, "lambo"),
    ("CAR3", "Ferrari Daytona SP3 42143", 590, 250, 140, "ferrari"),
    ("CAR4", "McLaren P1 42172", 590, 250, 140, "mclaren"),
    ("CAR5", "Porsche 911 GT3 RS 42056", 570, 250, 170, "porsche"),
    ("CAR6", "Koenigsegg Jesko Absolut 42173", 280, 130, 80, "koenigsegg"),
]
POLKI = [LH + i * 243 for i in range(6)]            # rev. 3: dno ekspozycji (dąb 25, wierzch +0,70 = linia blatu komody) i półki ESG 8 co 243; góra 2160
P1S = (389, 389, 458)                                # karta Bambu Lab
AMS = (368, 283, 224)


def _box(id_, typ, mat, x0, y0, z0, x1, y1, z1, opis="", rzut=True, warstwa="W-ZABUDOWA"):
    return dict(id=id_, typ=typ, mat=mat, b=(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)),
                opis=opis, rzut=rzut, warstwa=warstwa)


def elementy(tryb="dzien"):
    """Elementy pokoju. tryb: 'dzien' (kanapa złożona) | 'goscie' (kanapa rozłożona z pościelą) | 'sypialnia' (wariant S — łóżko 140 × 200)."""
    E = []
    a = E.append
    # ============================================================ 1. BIURKO — stelaż elektryczny, blat dąb 1800 × 800 × 25
    a(_box("BRK", "blat", "dab_blat", BX0, BY0, BH - 25, BX1, BY1, BH,
           "Biurko 1800 × 800, stelaż elektryczny 2-silnikowy (620…1270, pamięć pozycji), blat dąb F2 25 mm", warstwa="W-MEBLE"))
    for k, x in (("L", BX0 + 90), ("P", BX1 - 160)):
        a(_box(f"BRK-n{k}", "noga", "czarny", x, (BY0 + BY1) / 2 - 35, 40, x + 70, (BY0 + BY1) / 2 + 35, BH - 25, "kolumna stelaża", rzut=False, warstwa="W-MEBLE"))
        a(_box(f"BRK-s{k}", "noga", "czarny", x - 5, BY0 + 40, 0, x + 75, BY1 - 40, 40, "stopa stelaża 720", rzut=False, warstwa="W-MEBLE"))
    a(_box("BRK-b", "noga", "czarny", BX0 + 160, (BY0 + BY1) / 2 - 30, BH - 85, BX1 - 160, (BY0 + BY1) / 2 + 30, BH - 25, "rama stelaża", rzut=False, warstwa="W-MEBLE"))
    a(_box("BRK-kosz", "kosz", "czarny", BX0 + 300, BY1 - 200, BH - 145, BX1 - 300, BY1 - 40, BH - 30, "kosz kablowy: listwa 6 × 230 V, stacja dokująca", rzut=False, warstwa="W-MEBLE"))
    a(_box("BRK-sp", "kabel", "czarny", BX1 - 346, BY1 - 70, 0, BX1 - 306, BY1 - 30, BH - 145, "prowadnica kabli kosz → GN7 / LAN01", rzut=False, warstwa="W-MEBLE"))
    a(_box("MON", "monitor", "ekran", KRZ[0] - 570, -4110, 830, KRZ[0] + 570, -3970, 1215,
           "Monitor 49″ 32:9 zakrzywiony (np. Dell U4924DW: 1137 × 366 × 200 bez podstawy — do potwierdzenia), ramię VESA 100", warstwa="W-AGD"))
    a(_box("MON-r", "noga", "czarny", KRZ[0] - 30, -3930, BH, KRZ[0] + 30, -3870, 1060, "ramię gazowe monitora", rzut=False, warstwa="W-AGD"))
    a(_box("LMP", "lampka_mon", "czarny", KRZ[0] - 250, -4080, 1215, KRZ[0] + 250, -3990, 1245,
           "Lampka monitorowa do ekranów zakrzywionych (np. BenQ ScreenBar Halo 2), USB-C z monitora", warstwa="O-OPRAWA"))
    a(_box("LAP", "laptop", "alu", BX0 + 15, -4230, BH + 110, BX0 + 320, -4000, BH + 330, "Laptop 14–16″ na podstawce z lewej", rzut=False, warstwa="W-AGD"))
    a(_box("LAP-p", "noga", "alu", BX0 + 50, -4200, BH, BX0 + 290, -4010, BH + 110, "podstawka laptopa", rzut=False, warstwa="W-AGD"))
    a(_box("KLW", "klawiatura", "czarny", KRZ[0] - 220, -4470, BH + 3, KRZ[0] + 220, -4330, BH + 28, "klawiatura", rzut=False, warstwa="W-AGD"))
    a(_box("MYS", "mysz", "czarny", KRZ[0] + 330, -4440, BH + 3, KRZ[0] + 395, -4320, BH + 41, "mysz", rzut=False, warstwa="W-AGD"))
    a(_box("PDK", "podkladka", "filc_ciemny", KRZ[0] - 450, -4540, BH, KRZ[0] + 450, -4240, BH + 3, "podkładka filcowa 900 × 300", rzut=False, warstwa="W-AGD"))
    a(_box("KRZ", "fotel", "siatka", KRZ[0] - 350, KRZ[1] - 350, 0, KRZ[0] + 350, KRZ[1] + 350, 1270,
           "Fotel ergonomiczny na kółkach (siatka, regulacja lędźwi, podłokietniki 4D, zagłówek), kółka miękkie do paneli", warstwa="W-MEBLE"))
    a(_box("KWI", "kwiatek", "donica", KWI[0] - 110, KWI[1] - 110, BH, KWI[0] + 110, KWI[1] + 110, BH + KWI[3],
           "Kwiatek na biurku (np. pilea lub zamiokulkas) w doniczce ceramicznej Ø 140, wys. z rośliną ok. 0,43 m — prawy tylny narożnik blatu, "
           "światło z O3 i O4; poza polem monitora i myszy", warstwa="W-MEBLE"))

    # ============================================================ 2. ŚCIANA ZACH. (pralnia): witryna LEGO + komody z TV 65″, drukarka we wnęce M1
    xf = XW + WD                                   # lico frontów zabudowy 14365
    a(_box("WIT", "witryna", "kaszmir", XW, WY0, 100, xf, WY1, WH,
           "Witryna LEGO 800 × 450 × 2200: korpus F4, plecy antracyt, 6 poziomów co 270, półki ESG 8, drzwi VSG 33.1 (filtr UV) w ramie alu czarnej, zamek, uszczelka, LED G5 pod półkami"))
    a(_box("WIT-cok", "cokol", "cokol", XW, WY0 + 20, 0, xf - CR, WY1 - 20, 100, "cokół cofnięty 80 (wspólna linia z komodą)", rzut=False))
    a(_box("WIT-bl", "blenda", "kaszmir", XW, WY1, 100, xf, YN, WH, f"blenda {BLN} F4 do ściany płn. (drzwi witryny otwierane ≥ 90°, bez pasa przy ścianie)", rzut=True))
    a(_box("WIT-bN", "bok", "kaszmir", XW, WY1 - 18, 100, xf - 22, WY1, WH, "bok płn. F4, fronty i drzwi nakładane", rzut=False))
    a(_box("WIT-bS", "bok", "kaszmir", XW, WY0, 100, xf - 22, WY0 + 18, WH, "bok płd. F4", rzut=False))
    a(_box("WIT-g", "polka", "kaszmir", XW, WY0 + 18, WH - 40, xf - 22, WY1 - 18, WH, "wieniec górny 40 (zasilanie LED, wentylacja)", rzut=False))
    a(_box("WIT-pl", "plecy", "antracyt", XW, WY0 + 18, POLKI[0], XW + 18, WY1 - 18, WH - 40, "plecy ekspozycji — antracyt supermat", rzut=False))
    for i, (z0, z1) in enumerate(((102, ZS - 1.5), (ZS + 1.5, LH - 29))):
        a(_box(f"WIT-s{i}", "front", "kaszmir", xf - 19, WY0 + 1.5, z0, xf, WY1 - 1.5, z1, "szuflada F4 push-to-open (instrukcje, części) — w linii szuflad komody", rzut=False))
    a(_box("WIT-p0", "polka", "dab_blat", XW + 18, WY0 + 18, LH - 25, xf, WY1 - 18, LH, "dno ekspozycji dąb F2 25 — w linii blatu komody +0,70", rzut=False))
    for i, z in enumerate(POLKI[1:], 1):
        a(_box(f"WIT-p{i}", "polka_szklo", "szklo", XW + 18, WY0 + 18, z, xf - 30, WY1 - 18, z + 8, f"półka ESG 8 mm, h {z}", rzut=False))
    for i, z in enumerate(POLKI[1:] + [WH - 40]):
        a(_box(f"G5-{i}", "led", "led4k", xf - 60, WY0 + 30, z - 10, xf - 45, WY1 - 30, z, "G5 — profil LED pod półką, 4000 K, CRI ≥ 95, ściemniany", rzut=False, warstwa="O-LED"))
    a(_box("WIT-d", "drzwi_szkl", "szyba_rama", xf - 22, WY0 + 2, LH + 2, xf - 2, WY1 - 2, WH - 42, "drzwi VSG 33.1 w ramie alu 20 czarnej, zawiasy przy boku płn., zamek", rzut=False))
    for i, (nm, model, L, W, Hc, kol) in enumerate(AUTA):
        yc = (WY0 + WY1) / 2 + (-150 if nm == "CAR6" else 0)
        xc = XW + 18 + (xf - 30 - XW - 18) / 2
        zb = POLKI[i] + (0 if i == 0 else 8)
        a(_box(nm, "auto", kol, xc - W / 2, yc - L / 2, zb, xc + W / 2, yc + L / 2, zb + Hc, f"LEGO Technic {model}: {L} × {W} × {Hc}", rzut=False, warstwa="W-MEBLE"))
    a(_box("SMN-W", "led", "led", xf - CR + 5, WY0 + 40, 85, xf - CR + 20, WY1 - 40, 100, "LN — LED nocny we wnęce cokołu witryny (ciąg z komodą)", rzut=False, warstwa="O-LED"))

    # --- komoda (rev. 3: 3 × 600, połączona bokiem z witryną): korpus i fronty F4, blat dąb, cokół pełny cofnięty 80 z LED nocnym; kotwiona do SW11
    a(_box("KOM", "komoda", "kaszmir", XW, LY0, 100, xf, LY1, LH,
           f"Komoda pod TV {LY1 - LY0} × 450 × 700 = 3 moduły po 600, połączona bokiem z witryną: M1 wnęka drukarki P1S wyłożona antracytem (stabilne dno na cokole "
           "pełnym, kotwienie do SW11), M2 szuflada z AMS + szuflada filamentów, M3 dokumenty (szuflada + teczki A4); szuflady M2 i M3 w jednej linii, "
           "push-to-open; blat dąb F2 25"))
    a(_box("KOM-cok", "cokol", "cokol", XW, LY0 + 20, 0, xf - CR, LY1 - 20, 100, "cokół pełny 100 cofnięty 80, nóżki regulowane co 300 (pod drukarką — 4 nóżki stalowe)", rzut=False))
    a(_box("KOM-bl", "blat", "dab_blat", XW, LY0, LH - 25, xf, LY1, LH, "blat dąb F2 25 — jedyny akcent drewna ściany", rzut=False))
    a(_box("KOM-M1-dno", "polka", "kaszmir", XW, M1[0] + 18, 100, xf - 2, M1[1] - 9, 136, "dno wnęki 36 (2 × 18 klejone) na cokole pełnym", rzut=False))
    for nm, (ya, yb) in (("M2", M2), ("M3", M3)):
        for j, (z0, z1) in enumerate(((102, ZS - 1.5), (ZS + 1.5, LH - 29))):
            a(_box(f"KOM-{nm}-{j}", "front", "kaszmir", xf - 19, ya + 1.5, z0, xf, yb - 1.5, z1, f"front szuflady {nm} {yb - ya - 3:.0f} × {z1 - z0:.0f}", rzut=False))
    a(_box("KOM-M1-p", "przegroda", "antracyt", XW, M1[1] - 9, 136, xf - 19, M1[1] + 9, LH - 25, "przegroda 18 (przepust rur PTFE do AMS), od strony wnęki antracyt", rzut=False))
    for k, bb in (("pl", (XW + 18, M1[0] + 18, 136, XW + 20, M1[1] - 9, LH - 25)), ("bk", (XW + 20, M1[0] + 18, 136, xf - 2, M1[0] + 20, LH - 25)),
                  ("g", (XW + 20, M1[0] + 20, LH - 27, xf - 2, M1[1] - 9, LH - 25))):
        a(_box(f"KOM-M1-w{k}", "plecy", "antracyt", *bb, "wyłożenie wnęki drukarki — antracyt supermat jak plecy witryny", rzut=False))
    a(_box("SMN-K", "led", "led", xf - CR + 5, LY0 + 40, 85, xf - CR + 20, LY1 - 40, 100, "LN — LED nocny we wnęce cokołu komody (zasilacz 24 V za rewizją w cokole)", rzut=False, warstwa="O-LED"))
    yp = (M1[0] + M1[1]) / 2
    a(_box("DRK-pl", "plyta", "kamien", XW + 30, yp - 215, 136, XW + 450, yp + 215, 166, "płyta granitowa 420 × 430 × 30 na 4 podkładkach tłumiących", rzut=False, warstwa="W-AGD"))
    a(_box("DRK", "drukarka", "drukarka", XW + 61, yp - P1S[1] / 2, 166, XW + 61 + P1S[0], yp + P1S[1] / 2, 166 + P1S[2],
           "Drukarka 3D Bambu Lab P1S 389 × 389 × 458 (12,95 kg) we wnęce M1 na płycie granitowej; wylot wentylatora 60 mm od ściany", warstwa="W-AGD"))
    ya = (M2[0] + M2[1]) / 2
    a(_box("AMS", "ams", "ams", XW + 70, ya - AMS[0] / 2, ZS + 22, XW + 70 + AMS[1], ya + AMS[0] / 2, ZS + 22 + AMS[2],
           "AMS 368 × 283 × 224 w górnej szufladzie M2 (pełny wysuw, ładowanie z góry), rury PTFE przez przegrodę do drukarki", rzut=False, warstwa="W-AGD"))
    # zabudowa za TV (rev. 3 — uwagi inwestora: spójna z meblami obok, poprawić design): połączona bokiem z witryną, stoi na blacie komody,
    # góra w linii witryny +2,20; rama ukryta 50 + MDF 19; halo G6 na krawędzi górnej i płd.
    a(_box("PTV-ram", "rama", "cokol", XW, PY0 + 120, PZ0 + 120, XW + 50, PY1 - 120, PZ1 - 120, "rama ukryta z listew 50 × 40 kotwiona do SW11 (bez kucia)", rzut=False))
    if PTV_MAT == "ryflowany":
        a(_box("PTV", "panel", "kaszmir", XW + 50, PY0, PZ0, XW + 69, PY1, PZ1,
               f"Zabudowa za TV {PY1 - PY0} × {PZ1 - PZ0}: MDF 19 ryflowany (frezy pionowe co 50) lakier supermat F4 kaszmir na ramie 50"))
        for i in range(1, int((PY1 - PY0) / 50)):
            a(_box(f"PTV-f{i}", "frez", "kaszmir_c", XW + 66, PY0 + i * 50 - 4, PZ0, XW + 70, PY0 + i * 50 + 4, PZ1, "frez 8 × 4", rzut=False))
    else:
        a(_box("PTV", "panel", "antracyt", XW + 50, PY0, PZ0, XW + 69, PY1, PZ1,
               f"Zabudowa za TV {PY1 - PY0} × {PZ1 - PZ0}: MDF 19 lakier supermat antracyt 282A2E — ten sam co plecy witryny i wyłożenie wnęki "
               "drukarki (TV wyłączony znika w tle, halo LED najlepiej widoczne na ciemnym polu), obrzeże F4; połączona bokiem z witryną, stoi na blacie "
               "komody, góra w linii witryny +2,20; wycięcie 900 × 450 na uchwyt i puszki; kable w przestrzeni 50 → przepust 80 × 40 w blacie → M3"))
    for k, (yy0, yy1, za, zb) in (("G", (PY0 + 30, PY1 - 30, PZ1 - 32, PZ1 - 26)), ("L", (PY0 + 26, PY0 + 32, PZ0 + 30, PZ1 - 30))):
        a(_box(f"G6-{k}", "led", "led", XW + 40, yy0, za, XW + 50, yy1, zb, "G6 — LED na tylnym obwodzie zabudowy TV (halo na ścianie: krawędź górna i płd.), 2700 K",
               rzut=False, warstwa="O-LED"))
    a(_box("TV", "tv", "ekran", XW + 104, TVY - TVW / 2, TVZ - TVH / 2, XW + 149, TVY + TVW / 2, TVZ + TVH / 2,
           "TV 65″ (ok. 1446 × 832 × 45 — model do wyboru), uchwyt płaski VESA w wycięciu zabudowy, środek ekranu +1,30", warstwa="W-AGD"))

    # ============================================================ 3. ŚCIANA PŁD. (łazienka): kanapa w narożniku, galeria zdjęć; stoliczek przy oknie
    if tryb in ("dzien", "goscie"):
        a(_box("SOF", "kanapa", "boucle", SX0, SY0, 0, SX1, SY1, 850,
               "Kanapa 3-osobowa rozkładana DL 2050 × 990 w narożniku płd.-wsch., siedzisko h 450, oparcie h 850, spanie ok. 1960 × 1400, pojemnik na pościel; bouclé"))
        if tryb == "goscie":
            a(_box("SOF-R", "kanapa_roz", "boucle", SX0 + 20, SY1, 0, SX1 - 20, SY1R, 450, "część wysuwana DL (tryb gościnny)", rzut=False))
        a(_box("STO", "stoliczek", "trawertyn", STO[0] - STO[2], STO[1] - STO[2], 0, STO[0] + STO[2], STO[1] + STO[2], STO[3],
               "Stoliczek przy kanapie Ø 400 × 500: blat trawertyn Ś9 na czarnej kolumnie stalowej — w wariancie S miejsce szafki nocnej", warstwa="W-MEBLE"))
        a(_box("LMN", "lampka", "len", LMN_S[0] - 100, LMN_S[1] - 100, STO[3], LMN_S[0] + 100, LMN_S[1] + 100, STO[3] + 420,
               "Lampka z abażurem lnianym i trybem nocnym w gnieździe sterowanym GN8a (KL4.k2) — po stronie okna, nie zasłania KL4", warstwa="O-OPRAWA"))
    else:
        a(_box("LOZ", "lozko", "len_tap", LOZ[0], LOZ[1], 0, LOZ[2] - 80, LOZ[3], 550,
               "WARIANT S: łóżko 140 × 200 (rama 2100 × 1460, materac h 0,50…0,55) zagłówkiem do ściany wsch., bokiem przy ścianie łazienki"))
        a(_box("LOZ-z", "zaglowek", "len_tap", LOZ[2] - 80, LOZ[1], 0, LOZ[2], LOZ[3], 1000, "zagłówek tapicerowany h 1,00", rzut=False))
        a(_box("SZN", "szafka_noc", "kaszmir", SNX0, SNY0, 150, SNX1, SNY1, SNH,
               "WARIANT S: szafka nocna 380 × 380 × 500 przy oknie O3 (szuflada + półka, nóżki h 150), nad nią KL4, GN8", warstwa="W-MEBLE"))
        a(_box("LMN", "lampka", "len", LMN_N[0] - 100, LMN_N[1] - 100, SNH, LMN_N[0] + 100, LMN_N[1] + 100, SNH + 420,
               "Lampka nocna w gnieździe sterowanym GN8a — po stronie okna, łącznik KL4 od strony łóżka", warstwa="O-OPRAWA"))
    for i in range(3):                                     # galeria zdjęć (rev. 3) zamiast panelu akustycznego
        x0 = GAL_X0 + i * (GAL_W + GAL_G)
        a(_box(f"OBR{i + 1}", "obraz", "obraz", x0, YS, GAL_Z0, x0 + GAL_W, YS + 25, GAL_Z0 + GAL_H,
               "Galeria nad kanapą: 3 zdjęcia 50 × 70 (tryptyk) w ramach alu czarnych 20 × 25 z passe-partout 80, szkło akrylowe antyrefleksyjne "
               "(nad łóżkiem bez szkła), zawieszki z blokadą przeciw zsunięciu; oś galerii = oś kanapy" if i == 0 else f"zdjęcie {i + 1} z 3", warstwa="W-MEBLE"))
    a(_box("DYW", "dywan", "dywan", 15100, -6650, 0, 17100, -5450, 12, "Dywan wełniany 2000 × 1200 przed kanapą (poza strefą kółek fotela)", warstwa="W-MEBLE"))

    # ============================================================ 4. OKNA O3, O4 bez karniszy i zasłon (żaluzje fasadowe N1, N2); oprawa centralna
    a(_box("G1", "plafon", "len", XC - 300, YC - 300, H - 140, XC + 300, YC + 300, H,
           "G1 — oprawa centralna natynkowa Ø 600 × 140, klosz lniany + dyfuzor opal, 3000 K, CRI ≥ 90, ≥ 5000 lm, UGR ≤ 19, ściemniana", rzut=False, warstwa="O-OPRAWA"))
    return E


# ============================================================ osprzęt — ramki Simon 55 Line (katalog_produktow.yaml EL-SIMON55), rev. 4
MODUL, RAMKA_SZER, RAMKA_H, RAMKA_GL = 71, {1: 90, 2: 161, 3: 232, 4: 303}, 90, 7.5
RZEDY = {"gniazda": 300, "przy łóżku": 700, "klawisze": 1100}      # trzy wysokości osi w całym pokoju (ramki widoczne)
OSW = DRZWI[1] + 190                                 # oś ramek przy wejściu (strona klamki): x 15130, puszki 155 i 226 od ościeża
KLY = -5805                                          # oś ramek przy stoliczku / szafce nocnej (pas między kanapą / łóżkiem a oknem O3)
RAMKI = [  # id, ściana, oś wzdłuż ściany, h, moduły od lewej (patrząc na ścianę), widoczna, opis
    ("RM2", "S", OSW + MODUL, 1100, ("TH08", "TS04", "KL3-ROL", "KL3"), True, "jedna ramka przy wejściu (P-281): CO2 / wilgotność, temperatura, żaluzje fasadowe (okno O3, okno O4), światło"),
    ("RM3", "S", OSW, 300, ("GN53", "LN01"), True, "gniazdo ogólne (odkurzacz) i oprawa nocna przy wejściu"),
    ("RM4", "E", KLY, 700, ("KL4", "GN8"), True, "przy kanapie / łóżku: klawisze (od okna, poza zagłówkiem) i gniazdo z USB-C"),
    ("RM5", "E", KLY, 300, ("GN8a", "GN8b"), True, "za stoliczkiem / szafką nocną: gniazdo sterowane (lampka) i stałe"),
    ("RM6", "N", 17180, 300, ("LAN01",), True, "biurko: 2 × RJ45"),
    ("RM7", "N", 17425, 300, ("GN7",) * 4, True, "biurko: 4 × 2P+Z w ramce poziomej, w jednej linii z LAN01"),
    ("RM8", "W", TVY - 300, 1350, ("GN51",) * 3, False, "za TV: 3 × 2P+Z w ramce poziomej (wycięcie zabudowy)"),
    ("RM9", "W", TVY + 300, 1350, ("LAN08",), False, "za TV: 2 × RJ45 (wycięcie zabudowy)"),
    ("RM10", "W", M1[1] - 57, 300, ("GN3D",), False, "wnęka drukarki M1: gniazdo obok drukarki, między nią a przegrodą"),
]
SCIANA = {"S": ("x", YS, 1), "N": ("x", YN, -1), "E": ("y", XE, 1), "W": ("y", XW, -1)}   # oś, lico, kierunek „w lewo” dla patrzącego


def moduly(ramka):
    """[(id punktu, x, y, h)] — środki modułów ramki, od lewej dla patrzącego na ścianę."""
    _, sc, os_, h, mod, *_ = ramka
    ax, lico, s = SCIANA[sc]
    u = [os_ + s * ((len(mod) - 1) / 2 - i) * MODUL for i in range(len(mod))]
    return [(m, v, lico, h) if ax == "x" else (m, lico, v, h) for m, v in zip(mod, u)]


def ramka(rid):
    return next(r for r in RAMKI if r[0] == rid)


def ramka_punktu(pid):
    return next((r for r in RAMKI if pid in r[4]), None)


def poz(pid):
    """Położenie punktu = środek jego modułów w ramce (x, y, h) — jedno źródło dla tabeli, rysunków i modeli."""
    q = [m[1:] for m in moduly(ramka_punktu(pid)) if m[0] == pid]
    return tuple(sum(v[i] for v in q) / len(q) for i in range(3))


KLAWISZE = {  # moduł: układ (kolumny, wiersze), klawisze [(nr, symbol, napis, krótko, przytrzymanie, wejście)] — od lewej, wierszami od góry
    "KL3": ((2, 1), [
        ("k1", "swiatlo", "", "G1 zał. / wył.", "ściemnianie G1", "IO1.DI04 → IO1.DO06 → DIM2.O1"),
        ("k2", "wieczor", "", "scena Wieczór: G5 40 %, G6, lampka (G1 30 % — z HA)", "wyłącz wszystko w pokoju (G1 — z HA)", "IO1.DI10 + PWM2.IN6 (styk równolegle)")]),
    "KL3-ROL": ((2, 2), [
        ("k1", "gora", "wsch.", "okno O3 — N1 w górę; ponownie: stop", "lamele — obrót krokowy", "IO3.DI01"),
        ("k2", "gora", "płn.", "okno O4 — N2 w górę; ponownie: stop", "lamele — obrót krokowy", "IO3.DI03"),
        ("k3", "dol", "", "okno O3 — N1 w dół; ponownie: stop", "lamele — obrót krokowy", "IO3.DI02"),
        ("k4", "dol", "", "okno O4 — N2 w dół; ponownie: stop", "lamele — obrót krokowy", "IO3.DI04")]),
    "KL4": ((2, 1), [
        ("k1", "swiatlo", "", "G1 zał. / wył.", "ściemnianie G1 (światło nocne)", "IO1.DI05 → IO1.DO06 → DIM2.O1"),
        ("k2", "lampka", "", "lampka w gnieździe GN8a", "Dobranoc: wszystko wył., żaluzje w dół", "IO1.DI11 + IO3.DI10 + PWM2.IN7 (styk równolegle)")]),
}

def ikona(typ):
    """Piktogram klawisza: lista wielokątów [(u, z), …] w mm względem środka piktogramu (pole ok. 11 × 11) — wspólny dla rysunków i modeli."""
    pr = lambda x0, z0, x1, z1: [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    kol = lambda cx, cz, r, n=28: [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    if typ == "swiatlo":
        out = [kol(0, 0, 2.5)]
        for i in range(8):
            k = math.pi * i / 4
            e, n = (math.cos(k), math.sin(k)), (-math.sin(k), math.cos(k))
            out.append([(e[0] * r + n[0] * s, e[1] * r + n[1] * s) for r, s in ((3.7, -.4), (5.4, -.4), (5.4, .4), (3.7, .4))])
        return out
    if typ == "wieczor":                                                   # półksiężyc: okrąg R 4,8 bez okręgu r 4,0 przesuniętego w prawo
        R, r, d = 4.8, 4.0, 2.6
        xp = (d * d + R * R - r * r) / (2 * d)
        zp = math.sqrt(R * R - xp * xp)
        a0, b0 = math.atan2(zp, xp), math.atan2(zp, xp - d)
        zew = [(R * math.cos(q), R * math.sin(q)) for q in (a0 + (2 * math.pi - 2 * a0) * i / 28 for i in range(29))]
        wew = [(d + r * math.cos(q), r * math.sin(q)) for q in (-b0 - (2 * math.pi - 2 * b0) * i / 24 for i in range(1, 24))]
        return [[(x + .8, z) for x, z in zew + wew]]
    if typ == "lampka":
        return [[(-4.0, .4), (4.0, .4), (2.4, 5.0), (-2.4, 5.0)], pr(-.4, -4.0, .4, .4), pr(-2.4, -4.9, 2.4, -4.0)]
    z = 1 if typ == "gora" else -1                                         # żaluzja w górę / w dół: strzałka i dwie lamele
    return [[(-3.0 * z, 0.2 * z), (3.0 * z, 0.2 * z), (0, 4.2 * z)], pr(-3.8, -2.1 if z > 0 else 1.3, 3.8, -1.3 if z > 0 else 2.1),
            pr(-3.8, -4.1 if z > 0 else 3.3, 3.8, -3.3 if z > 0 else 4.1)]


# ============================================================ punkty instalacji — PROPOZYCJA do Bramki 3 (punkty_parter_baza.json bez zmian)
PUNKTY = [  # id, pom, rodzaj, x, y, h, opis, zmiana względem bazy, sterowanie (propozycja)
    ("G1", "1.04", "oprawa", XC, YC, H, "oprawa centralna Ø 600, ściemniana, 3000 K, ≥ 5000 lm (puszka w stropie przed betonowaniem)",
     "NOWA w środku pokoju — zastępuje G1a, G1b i G4 (wytyczna inwestora)", "DIM2.O1 (nowy Shelly Pro Dimmer 2PM; O2 rezerwa) ← IO1.DO06 — lustro klawisza (L1)"),
    ("G5", "1.04", "LED", XW, (WY0 + WY1) / 2, 2180, "wypust 24 V za wieńcem witryny → 6 profili LED pod półkami (≈ 35 W)",
     "NOWY — kanał CH8 wolny w bazie punktów i w elektryka_sh.yaml (rev. 4: CH3 zajęty przez SM4)", "PWM2.CH8 (reguła D2-A: ΔU < 1 %)"),
    ("G6", "1.04", "LED", XW, M3[1] - 150, 400, "wypust 230 V w komodzie M3 → zasilacz 24 V 30 W za rewizją → LED halo zabudowy TV",
     "NOWY (preferencja: zabudowa TV z LED)", "IO1.DO11 (nowe), wł./wył. — reguła D2-B, jasność stała"),
    ("GN51", "1.04", "gniazdo", *poz("GN51"), "RTV 3 × 2P+Z (ramka pozioma) w wycięciu zabudowy, obok uchwytu TV",
     "14,04 / −6,31 h 0,30 → za TV h 1,35 (TV 65″ na ścianie zach.)", "RPral-Q08"),
    ("LAN08", "1.04", "LAN", *poz("LAN08"), "2 × RJ45 za TV (TV, konsola / komputer), w linii z GN51", "14,04 / −5,64 h 0,30 → za TV h 1,35", "SW-B"),
    ("HD04", "1.04", "przepust", XW, TVY, 1150, "przepust w wycięciu zabudowy → przestrzeń 50 za zabudową → przepust 80 × 40 w blacie → komoda M3 (HDMI, zasilanie)",
     "y −5,88 h 1,20 → −5,52 h 1,15", "lokalnie"),
    ("TS04", "1.04", "czujnik", *poz("TS04"), "czujnik temperatury strefy LS02.Z1 w ramce RM2 obok KL3-ROL (P-281; ściana wewn. od komunikacji 1.02, z dala od drukarki, komputera i słońca)",
     "BŁĄD bazy: 15,10 / −7,04 nie leży na ścianie (KP-02) → ściana płd., oś wejścia (rev. 3: nad kanapą przy zdjęciach)", "LS02.Z1"),
    ("TH08", "1.04", "czujnik", *poz("TH08"), "czujnik CO2/RH/T (NDIR) Modbus RTU 24 V w ramce RM2, skrajne pole od kanapy (P-281) — kilka godzin pracy, wideorozmowy",
     "NOWY (jak TH02 w sypialni); ID TH04 z rev. 3 należy do 2.06", "RPral/IO2 RS-485 → HA: wzmożona wentylacja"),
    ("KL3", "1.04", "łącznik", *poz("KL3"), "moduł ŚWIATŁA przy wejściu, 2 duże klawisze, bliżej drzwi: k1 G1 (przytrzymanie — ściemnianie), k2 Wieczór (przytrzymanie — wyłącz wszystko)",
     "4 klawisze światło + żaluzje razem → dwa moduły w jednej ramce poziomej (uwaga inwestora)", "k1 IO1.DI04 • k2 IO1.DI10 + PWM2.IN6"),
    ("KL3-ROL", "1.04", "łącznik", *poz("KL3-ROL"), "moduł ŻALUZJI FASADOWYCH przy wejściu, 4 klawisze: lewa kolumna okno O3 (N1) ↑/↓, prawa okno O4 (N2) ↑/↓ — jedna ramka z KL3",
     "NOWY moduł (jak KL5-ROL w 1.05): było N1 + N2 razem, jest każde okno osobno", "O3: IO3.DI01/02 • O4: IO3.DI03/04 (wolne po karniszu N10)"),
    ("GN53", "1.04", "gniazdo", *poz("GN53"), "2P+Z ogólne przy wejściu (odkurzacz, sprzątanie, dodatkowy odbiornik) — jedyne gniazdo bez mebla przed sobą",
     "BŁĄD bazy: 15,23 / −7,23 nie leży na ścianie → oś wejścia; w rev. 3 usunięte — przywrócone", "RPral-Q08"),
    ("LN01", "1.04", "nocna", *poz("LN01"), "oprawa nocna dopuszkowa w jednej ramce z GN53 — podłoga przy drzwiach (puszka z przegrodą, opis dwóch obwodów)",
     "ściana wsch. y −6,90 h 0,25 → oś wejścia h 0,30", "IO1.DO07 (bez zmian) + CZ11, tylko noc"),
    ("LN01b", "1.04", "LED", XW, -5600, 150, "wypust 230 V w cokole komód → zasilacz 24 V 30 W → LED nocny w cokołach komód i witryny",
     "NOWY — przedłużenie grupy LN01 (droga nocna do drzwi), reguła D2-B", "IO1.DO07 (to samo wyjście co LN01)"),
    ("CZ11", "1.04", "czujnik", CZ[0], CZ[1], H, "czujnik ruchu kierunkowy 24 V w stropie (nie-alarmowy), pole na podłogę przy boku łóżka / kanapy",
     "NOWY — zastępuje PNO01 (przypodłogowy byłby za szafką nocną)", "IO1.DI12 (nowe; DI08 zajęła pralnia — KL-1.03)"),
    ("GN8", "1.04", "gniazdo", *poz("GN8"), "2P+Z z USB-C (≥ 20 W) w jednym module, ramka pozioma z KL4 nad stoliczkiem / szafką nocną (puszka z przegrodą SELV / 230 V)",
     "ściana wsch. y −6,60 h 0,75 → y −5,84 h 0,70", "RPral-Q08"),
    ("KL4", "1.04", "łącznik", *poz("KL4"), "2 klawisze nad stoliczkiem / szafką nocną, od strony okna (97 mm wolnego od zagłówka wariantu S): k1 G1 (przytrzymanie — ściemnianie), k2 lampka GN8a (przytrzymanie — Dobranoc)",
     "17,43 / −5,81 → 17,62 / −5,77, h 0,70 bez zmian (nad szafką nocną wariantu S — uwaga inwestora)", "k1 IO1.DI05 • k2 IO1.DI11 + IO3.DI10 + PWM2.IN7"),
    ("GN8a", "1.04", "gniazdo", *poz("GN8a"), "2P+Z sterowane — lampka (oznaczone), za stoliczkiem / szafką, ramka pozioma z GN8b", "NOWE — „lampka ze światłem nocnym” z KL4 i w scenach",
     "IO1.DO09 (nowe), obwód RPral-Q01 B10 ≤ styk 10 A"),
    ("GN8b", "1.04", "gniazdo", *poz("GN8b"), "2P+Z stałe za stoliczkiem / szafką: ładowarka gościa, napęd łóżka regulowanego w wariancie S",
     "NOWE — w ramce z GN8a, bez dodatkowej puszki na ścianie", "RPral-Q08"),
    ("LAN01", "1.04", "LAN", *poz("LAN01"), "2 × RJ45 na ścianie za biurkiem, w jednej linii z GN7 (VLAN 20; port 2 — VLAN 60 serwer/laboratorium)",
     "x 16,20 → 17,18 (poza strefą stóp)", "SW-B"),
    ("GN7", "1.04", "gniazdo", *poz("GN7"), "4 × 2P+Z w ramce POZIOMEJ 303 × 90 na ścianie za biurkiem → listwa w koszu kablowym, napęd biurka, 2 wolne",
     "x 16,55 → 17,43 (poza strefą stóp); ramka pozioma (uwaga inwestora, rev. 3: pionowa)", "RPral-Q08"),
    ("GN3D", "1.04", "gniazdo", *poz("GN3D"), "2P+Z sterowane — drukarka 3D, we wnęce M1 obok drukarki (nie za nią), oznaczone",
     "NOWE", "IO1.DO10 (nowe), obwód RPral-Q.. B10 + RCD 30 mA; L0: DET09 → SATEL → odcięcie"),
    ("DET09", "1.04", "czujka", DET[0], DET[1], H, "czujka dymu optyczna nad wnęką drukarki (≥ 1 m od nawiewu, ≥ 0,5 m od ścian i oprawy)",
     "NOWA strefa SATEL; ID DET08 i Z48 z rev. 3 należą do 2.07", "SATEL Z42 (wolna — do potw.) → wyjście → odcięcie GN3D (L0)"),
    ("N1", "1.04", "napęd", XE, -4700, 2450, "zasilanie żaluzji fasadowej O3 — puszka nad nadprożem przy ościeżu płn.",
     "BŁĄD bazy: h 1,10, 39 mm od ościeża O3 (KP-01)", "IO3.DO01/02 (bez zmian)"),
    ("N2", "1.04", "napęd", 14540, YN, 2450, "zasilanie żaluzji fasadowej O4 — puszka nad nadprożem przy ościeżu zach. (nad blendą witryny)",
     "BŁĄD bazy: h 1,10 w świetle okna O4 (KP-01)", "IO3.DO03/04 (bez zmian)"),
    ("N-1.04", "1.04", "nawiew", NAWIEW[0], NAWIEW[1], H, "nawiew 60 m³/h przed oknem O4 (strumień na zimną szybę, nie na biurko ani kanapę)",
     "15,60 / −5,81 → 15,15 / −4,80 — 0,30 m od G1 (wymóg ≥ 0,40); zmiana dla projektanta wentylacji", "WM (rekuperacja)"),
    ("KT03", "1.04", "czujka", 15150, -3540, 1100, "kontaktron okna O4", "bez zmian", "SATEL Z03"),
    ("KT04", "1.04", "czujka", 17760, -5200, 1100, "kontaktron okna O3", "bez zmian", "SATEL Z04"),
]
USUNIETE = [  # id, dlaczego
    ("G1a", "zastąpiony oprawą centralną G1"), ("G1b", "zastąpiony oprawą centralną G1"), ("G4", "zastąpiona lampką monitorową (USB z monitora); IO1.DO08 wolne"),
    ("G2", "brak szafy gościnnej — komoda i pojemnik kanapy"), ("G3b", "O3 bez karnisza — żaluzja fasadowa N1; kanał PWM → G5"),
    ("G3a", "karnisz z LED i zasłona O4 usunięte — żaluzje fasadowe N1, N2 (uwaga inwestora rev. 3); PWM2.CH2 wolny"),
    ("PNO01", "za szafką nocną nie widziałby podłogi — zastąpiony czujnikiem w stropie CZ11 (IO1.DI12)"),
    ("GN52", "za komodami i zabudową TV — gniazda w GN8, GN51, GN53 i we wnęce M1"),
]


def ramka_gran(r):
    """Granice ramki wzdłuż ściany (od, do) i w pionie (dół, góra) [mm]."""
    w = RAMKA_SZER[len(r[4])] / 2
    return r[2] - w, r[2] + w, r[3] - RAMKA_H / 2, r[3] + RAMKA_H / 2


def kontrola_ramek(ramki=None):
    """Reguła G-11 (rev. 4, uwaga inwestora: gniazda w poziomie, łączniki przy wejściu, osprzęt uporządkowany). Zwraca listę ustaleń:
    a) ramka poza światłem otworów (≥ 40 od ościeża) i narożników (≥ 40); b) ramki nie zachodzą na siebie (odstęp ≥ 40 w linii);
    c) ramki widoczne tylko na wysokościach z RZEDY; d) przy drzwiach, po stronie klamki, w 100…300 mm od ościeża (osie puszek) jest
    ramka +1,10 z klawiszem światła (KL3) i żaluzji (KL3-ROL); e) ramki na jednej osi: odchyłka 0 na ścianie wejścia i przy łóżku."""
    ramki = RAMKI if ramki is None else ramki
    otw = {"N": [OKNO_O4[:2]], "E": [OKNO_O3[:2]], "S": [DRZWI[:2]], "W": []}
    kon = {"N": (XW, XE), "S": (XW, XE), "E": (YS, YN), "W": (YS, YN)}
    out = []
    for r in ramki:
        a, b, za, zb = ramka_gran(r)
        for p, q in otw[r[1]]:
            if max(a - q, p - b) < 40:
                out.append((r[0], f"{max(a - q, p - b):.0f} mm od ościeża (≥ 40)"))
        k0, k1 = kon[r[1]]
        if min(a - k0, k1 - b) < 40:
            out.append((r[0], f"{min(a - k0, k1 - b):.0f} mm od narożnika (≥ 40)"))
        if r[5] and r[3] not in RZEDY.values():
            out.append((r[0], f"h {r[3]} spoza rzędów {sorted(RZEDY.values())}"))
        for s in ramki:
            if s[0] > r[0] and s[1] == r[1]:
                c, d, zc, zd = ramka_gran(s)
                if max(c - b, a - d) < 40 and max(zc - zb, za - zd) < 40:
                    out.append((r[0], f"nachodzi na {s[0]} lub odstęp < 40"))
        if r[1] in ("S", "E"):
            osie = {s[2] for s in ramki if s[1] == r[1]}
            kraw = {ramka_gran(s)[0] for s in ramki if s[1] == r[1]}      # P-281: ramka 4× i 2× przy drzwiach — wspólna krawędź i raster 71
            if len(osie) > 1 and not (r[1] == "S" and len(kraw) == 1):
                out.append((r[0], f"ramki ściany {r[1]} nie leżą na jednej osi: {sorted(osie)}"))
    wej = [m for r in ramki if r[1] == "S" and r[3] == RZEDY["klawisze"] for m in moduly(r)]
    for pid in ("KL3", "KL3-ROL"):
        d = [m[1] - DRZWI[1] for m in wej if m[0] == pid]
        if not d or not 100 <= d[0] <= 300:
            out.append((pid, f"nie ma przy wejściu po stronie klamki (oś 100–300 od ościeża): {d}"))
    return out


def strefa_stop(punkty=None):
    """Reguła G-08 (rev. 3, uwaga inwestora: stopy dotykają ściany za biurkiem). Zwraca (najmniejszy odstęp ramki gniazda od strefy
    stóp [mm], [punkty w strefie stóp]). Strefa: ściana płn. za biurkiem, x w STOPY, h < 600 — wtyczka nie może być kopana."""
    punkty = PUNKTY if punkty is None else punkty
    za = [p for p in punkty if abs(p[4] - YN) < 5 and BX0 <= p[3] <= BX1 and p[5] < 600 and p[2] in ("gniazdo", "LAN", "przepust")]
    pol = lambda pid: RAMKA_SZER[len(ramka_punktu(pid)[4])] / 2 if ramka_punktu(pid) else 45      # połowa szerokości ramki
    odst = [max(STOPY[0] - p[3], p[3] - STOPY[1]) - pol(p[0]) for p in za]
    return (min(odst) if odst else 9999), [p[0] for p, d in zip(za, odst) if d < 0]


# ============================================================ Smart Home — logika (L0 sprzęt, L1 boneIO bez HA i LAN, L2 Home Assistant)
LOGIKA = [
    ("L0", "Czujka dymu DET09 → SATEL (strefa 24 h) → wyjście przekaźnikowe w RPral odcina obwód GN3D (drukarka) niezależnie od boneIO i HA; alarm i powiadomienie"),
    ("L0", "Wiatr (IO3.DI09) → żaluzje N1, N2 w górę i blokada — ma pierwszeństwo przed klawiszami (bez zmian)"),
    ("L1", "KL3 przy wejściu: k1 G1 — krótko zał./wył., przytrzymanie ściemnia (lustro IO1.DO06 → wejście SW ściemniacza); k2 Wieczór: G5 40 % + G6 + lampka; przytrzymanie: G5, G6, lampka wył."),
    ("L1", "KL3-ROL przy wejściu: każde okno osobno — krótko pełny przejazd, ponownie stop, przytrzymanie obraca lamele; blokada kierunku 0,3 s; klawisz i napęd w tym samym module IO3"),
    ("L1", "KL4 przy kanapie / łóżku: k1 G1 (przytrzymanie ściemnia); k2 lampka GN8a; przytrzymanie k2 — Dobranoc: G5, G6, lampka wył., żaluzje w dół"),
    ("L1", "CZ11 + zmierzch (czas z SNTP lub zegar boneIO): LN01 i LED nocny w cokołach (LN01b) na 2 min — droga z łóżka do drzwi"),
    ("L2", "Poziom G1 w scenach (30 %, 10 %) i gaszenie G1 w „wyłącz wszystko” / Dobranoc ustawia HA — ściemniacz jest w sieci; bez HA G1 obsługuje k1 przy drzwiach i przy łóżku"),
    ("L2", "Praca przy biurku bez klawisza na ścianie: obecność przy komputerze → żaluzja N1 śledzi słońce (lamele), G1 60 % gdy za ciemno; ręcznie — skrót klawiaturowy lub aplikacja HA na komputerze"),
    ("L2", "CO2 > 1000 ppm (TH08) → wentylacja +; Wideorozmowa: G1 70 %, G5 30 %"),
    ("L2", "Drukarka P1S (integracja Bambu Lab, tryb LAN, VLAN 30): postęp i kamera w HA; druk ABS/ASA → rekuperacja bieg 2 i powiadomienie „uchyl O4”; "
           "po wydruku i dyszy < 50 °C — GN3D wył. po 15 min"),
    ("L2", "TV: włączenie TV (HDMI-CEC / integracja) → halo G6 wł., G1 ≤ 30 %, żaluzja N1 w dół przy słońcu (odbicie O3 w ekranie)"),
    ("L2", "Goście: GN3D zablokowane, G5 i G6 wył. o 23:00; Sypialnia (wariant S): te same punkty — zmiana tylko w konfiguracji"),
]
SCENY = [  # scena, wyzwalacz, G1, G5, G6 TV, lampka GN8a, LN01 + cokoły, żaluzje fasadowe N1/N2, GN3D, wentylacja
    ("Praca", "KL3.k1 / obecność przy komputerze", "60–100 %", "—", "—", "—", "—", "N1 śledzi słońce", "bez zmian", "CO2 > 1000 → bieg +"),
    ("Wideorozmowa", "z komputera (HA)", "70 %", "30 %", "—", "—", "—", "lamele 45°", "bez zmian", "bez zmian"),
    ("Wieczór", "KL3.k2 / zmierzch", "30 %", "40 %", "wł.", "wł.", "—", "w dół po zmierzchu", "bez zmian", "bez zmian"),
    ("TV / film", "włączenie TV (CEC)", "≤ 30 %", "20 %", "wł.", "—", "—", "w dół, lamele zamknięte", "bez zmian", "bez zmian"),
    ("Druk ABS/ASA", "start wydruku (Bambu, LAN)", "—", "—", "—", "—", "—", "bez zmian", "wł.", "bieg 2 + „uchyl O4”"),
    ("Goście / noc", "tryb gościnny (HA)", "KL4.k1", "wył. 23:00", "wył. 23:00", "KL4.k2", "CZ11 → 2 min", "w dół, lamele zamknięte (zaciemnienie)", "zablokowane", "nocny cichy"),
    ("Dobranoc", "KL4.k2 — przytrzymanie", "wył.", "wył.", "wył.", "wył.", "auto (CZ11)", "w dół, lamele zamknięte", "wył. po wydruku", "nocny cichy"),
    ("Wyjście z pokoju", "KL3.k2 — przytrzymanie", "wył.", "wył.", "wył.", "wył.", "—", "bez zmian", "bez zmian (druk trwa)", "bez zmian"),
    ("Nikogo w domu", "SATEL uzbrojony", "wył.", "wył.", "wył.", "wył.", "—", "ochrona przed słońcem", "wył. (gdy nie drukuje)", "ekonomiczny"),
]

# ============================================================ ergonomia — wymiary (projekt, wymaganie, źródło)
OKO_Y, OKO_Z, EKRAN_Y = KRZ[1] + 50, 1240, -4110          # oko siedzącego (180 cm, siedzisko 470) i lico ekranu w osi
OKO_LOZ = (XE - 420, -6650, 900)                           # oko osoby w łóżku (wariant S), pół-siedząco na poduszkach
ERGONOMIA = [
    ("Biurko → kanapa (strefa fotela: siadanie, odjazd, obrót)", BY0 - SY1, "≥ 1000", "miary.md: za krzesłem 60–75 + fotel"),
    ("Biurko → rozłożona kanapa / łóżko wariantu S", BY0 - SY1R, "≥ 1000", "dojście do łóżka przy dosuniętym fotelu"),
    ("Komody → zach. koniec kanapy (droga do drzwi)", SX0 - (XW + LD), "≥ 900", "przejście główne przez pokój"),
    ("Przed szufladą komody (wysuw 450 + osoba)", SX0 - (XW + LD) - 450, "≥ 450", "osoba przy wysuniętej szufladzie"),
    ("Skrzydło drzwi otwarte 90° → koniec komód", LY0 - (ZAWIAS[1] + SKRZYDLO), "≥ 100", "skrzydło nie uderza w komody (odbojnik klejony — w posadzce są rury)"),
    ("Skrzydło O4 otwarte (zawiasy zach.) → front witryny", ZAWIAS_O4[0] - (XW + WD), "≥ 200", "okno otwierane bez zdejmowania rzeczy"),
    ("Biurko → ościeże O4", BX0 - OKNO_O4[1], "≥ 50", "tynk ościeża nie styka się z blatem"),
    ("Witryna — blenda przy ścianie płn. (drzwi otwierane ≥ 90°)", BLN, "≥ 30", "zawiasy przy boku płn., rama drzwi nie uderza w ścianę"),
    ("Stoliczek → przód kanapy (w zasięgu ręki z siedziska)", (STO[1] - STO[2]) - SY1, "300–500", "miary.md: sofa – stolik 30–45"),
    ("Stoliczek → rozłożona kanapa (zostaje na miejscu)", (STO[1] - STO[2]) - SY1R, "≥ 0", "stoliczek = stolik nocny gościa"),
    ("KL4 nad szafką nocną wariantu S (oś łącznika w obrysie szafki)", poz("KL4")[1] - SNY0, "40–340", "uwaga inwestora: łącznik nad szafką nocną"),
    ("Klawisze KL4 → bok zagłówka wariantu S (gł. 80)", poz("KL4")[1] - 27.5 - LOZ[3], "≥ 80", "palec trafia w klawisz z łóżka, po ciemku — obok zagłówka h 1,00"),
    ("Ramki przy łóżku → zagłówek wariantu S", (KLY - RAMKA_SZER[2] / 2) - LOZ[3], "≥ 5", "ramka dostępna obok zagłówka h 1,00"),
    ("Ramki przy łóżku → ościeże O3 (osie puszek ≥ 100)", OKNO_O3[0] - (KLY + RAMKA_SZER[2] / 2), "≥ 50", "ramka na pełnym tynku; przewody pionowe 10–30 cm od otworu"),
    ("Wejście: oś klawiszy światła KL3 → ościeże drzwi (strona klamki)", poz("KL3")[0] - DRZWI[1], "100–300", "w zasięgu ręki bez wchodzenia w głąb pokoju; strefa przewodów przy drzwiach"),
    ("Wejście: klawisze względem klamki (h 1,10 − 1,03)", RZEDY["klawisze"] - 1030, "0–100", "wymiary.md: przyciski 90–120, w Bagnówce 110 (P-260)"),
    ("Wejście: ramki → bok kanapy", SX0 - (OSW + MODUL + RAMKA_SZER[4] / 2), "≥ 200", "gniazdo i klawisze nie zasłonięte kanapą"),
    ("Biurko: najniższe położenie kosza (blat +0,62) → ramka GN7", (620 - 145) - (RZEDY["gniazda"] + RAMKA_H / 2), "≥ 100", "wtyczki poza ruchem biurka"),
    ("Abażur lampki → ramka KL4 (szafka nocna, widok z łóżka)", (LMN_N[1] - 100) - (poz("KL4")[1] + MODUL / 2), "≥ 0", "lampka nie zasłania łącznika"),
    ("Abażur lampki → ramka KL4 (stoliczek)", (LMN_S[1] - 100) - (poz("KL4")[1] + MODUL / 2), "≥ 0", "lampka nie zasłania łącznika"),
    ("Oko → ekran 49″ (siedząc)", abs(OKO_Y - EKRAN_Y), "700–1000", "karta monitora: 32:9, krzywizna 3800R"),
    ("Oko siedzącego (+1,24) − górna krawędź ekranu", OKO_Z - 1215, "0–100", "ekran na wysokości oczu lub nieco niżej"),
    ("Oko w łóżku → TV 65″ (wariant S / goście)", round(math.hypot(OKO_LOZ[0] - (XW + 149), OKO_LOZ[1] - TVY)), "2000–3500", "1,2–2,1 × przekątna 1,65 m"),
    ("Nawiew N-1.04 → oprawa G1", round(math.hypot(NAWIEW[0] - XC, NAWIEW[1] - YC)), "≥ 400", "standard oświetlenia E4B"),
    ("Czujka DET09 → nawiew", round(math.hypot(NAWIEW[0] - DET[0], NAWIEW[1] - DET[1])), "≥ 1000", "PN-EN 54 / karta czujki"),
    ("Wnęka M1 — luz nad drukarką (pokrywa szklana)", (LH - 25) - (166 + P1S[2]), "≥ 40", "wentylacja wnęki; serwis pokrywy po wysunięciu drukarki"),
    ("Witryna — światło półki (półka − szkło − LED)", min(b - a for a, b in zip(POLKI, POLKI[1:] + [WH - 40])) - 8 - 10, "≥ 220", "najwyższy model 170 (Porsche) + 50"),
    ("Witryna — głębokość wewnętrzna", WD - 18 - 25 - 30, "≥ 350", "najszerszy model 320 (Bugatti z lusterkami) + 30"),
    ("Dół ekranu TV nad blatem komody", TVZ - TVH / 2 - LH, "≥ 120", "miejsce na soundbar ok. 80 + odstęp"),
    ("Zabudowa TV — pole panelu z boku TV", (PY1 - PY0 - TVW) / 2, "≥ 150", "proporcja: TV ok. 80 % szerokości komody"),
    ("Gniazda za biurkiem → strefa stóp (krawędź ramki)", strefa_stop()[0], "≥ 0", "wtyczki poza zasięgiem stóp (reguła G-08)"),
    ("Dół zdjęć nad oparciem kanapy", GAL_Z0 - 850, "150–300", "kompozycja: 15–25 cm nad oparciem"),
    ("Galeria → najbliższa ramka osprzętu", GAL_X0 - (OSW + MODUL + RAMKA_SZER[4] / 2), "≥ 300", "ściana nad kanapą bez osprzętu — czysta kompozycja i tło wideorozmów"),
]


def swiatlo_punkt(x, y, z, zrodla, rho=.5, mf=.8, A=None):
    """Natężenie w punkcie (metoda standardu E4B): E = I(γ)·cosθ/d² (rozsył cos^n), + składowa odbita ρ·Φ/((1 − ρ)·A), MF 0,8.
    zrodla: [(x, y, z, Φ [lm], n)] — n = 1 lambertowski plafon. A — pole powierzchni pomieszczenia [m²]."""
    A = A or (2 * (XE - XW) * (YN - YS) / 1e6 + 2 * H / 1000 * ((XE - XW) + (YN - YS)) / 1000)
    e = 0.0
    for xs, ys, zs, F, n in zrodla:
        dx, dy, dz = (x - xs) / 1000, (y - ys) / 1000, (zs - z) / 1000
        d2 = dx * dx + dy * dy + dz * dz
        c = dz / math.sqrt(d2)
        I0 = F * (n + 1) / (2 * math.pi)
        e += I0 * c ** n * c / d2
    odb = sum(F for *_, F, _ in zrodla) * rho / ((1 - rho) * A)
    return mf * (e + odb), mf * e


OBLICZENIA = [  # strefa, punkt (x, y, h), wymaganie (zalecenie), źródła
    ("Biurko — klawiatura (G1 100 % + lampka monitorowa)", (KRZ[0], -4400, BH), "≥ 500 (PN-EN 12464-1, zalecenie)", "G1+LMP"),
    ("Biurko — notatki obok klawiatury", (KRZ[0] + 450, -4400, BH), "≥ 300", "G1+LMP"),
    ("Biurko — otoczenie (lewy koniec, sam G1)", (BX0 + 200, -4300, BH), "≥ 200 (dom; norma biurowa 300)", "G1"),
    ("Środek pokoju (G1 100 %)", (XC, YC, 750), "≥ 200", "G1"),
    ("Przód komód, wnęka drukarki (G1)", (XW + 600, -6150, 500), "≥ 200", "G1"),
    ("Kanapa — siedzisko (G1 100 %; czytanie — lampka)", (16600, -6800, 650), "≥ 150", "G1"),
]
G1_LM = 5500                 # założenie doboru: plafon Ø 600, ≥ 5000 lm (ściemniany)
LMP_E0, LMP_H, LMP_Y = 500, 1230, -4300     # lampka monitorowa wg karty: 500 lx pod osią przy 45 cm; optyka asymetryczna celuje 0,19 m przed ekran


def oblicz():
    """[(strefa, Em łącznie, Em bezpośrednie, wymaganie)]. G1 — lambertowski (n = 1), MF 0,8, odbicia ρ 0,5;
    lampka monitorowa — listwa 500 mm = 5 źródeł cos⁴, skalibrowana do karty producenta (bez MF — wartość katalogowa)."""
    g1 = (XC, YC, H - 140, G1_LM, 1)
    out = []
    for nazwa, (x, y, z), wym, zr in OBLICZENIA:
        e, ed = swiatlo_punkt(x, y, z, [g1])
        if "LMP" in zr:
            h = (LMP_H - z) / 1000
            f = lambda px, py: sum((h / math.sqrt(((px - KRZ[0] - dx) / 1000) ** 2 + ((py - LMP_Y) / 1000) ** 2 + h * h)) ** 7 for dx in (-200, -100, 0, 100, 200))
            el = LMP_E0 * f(x, y) / f(KRZ[0], LMP_Y)
            e, ed = e + el, ed + el
        out.append((nazwa, round(e), round(ed), wym))
    return out


if __name__ == "__main__":
    for r in oblicz():
        print(r)
    for k, v, w, z in ERGONOMIA:
        print(f"{k}: {v} ({w})")
