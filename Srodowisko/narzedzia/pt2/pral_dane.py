# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek i instalacji dla Pralni 1.03 — WERSJA 1 (SSOT).

Korzystają z niego jednocześnie:
  - render_pralnia.py  (fotorealistyczne wizualizacje 3D Cycles GPU — widok zamknięty, otwarte szafy, otwarte CO02 i RPral),
  - cad_pralnia.py     (rysunki wykonawcze 1:20 A2: F-1.03_01, F-1.03_02, IE-1.03, IS-1.03).

Kluczowe założenia projektowe (1.03 Pralnia W1 — 2026-12-19):
  1. Pełna ergonomia komunikacji (120,5 cm przejścia!) i 100% odsłonięte okno FIX O3-1.03 (80×230 cm):
       - Cały ciąg użytkowy (R00/KS1 + R04 zlew + R01 słupek pralka/suszarka + R02 zsyp WK-01/kosze + R03 szafa gosp.)
         uporządkowany w JEDNEJ zintegrowanej zabudowie gł. 64 cm wzdłuż ściany zachodniej SW09 (y = -4915..-7555).
       - Na ścianie wschodniej (nośnej SW11 — ZAKAZ KUCIA!) ciągła przedścianka techniczna GK H2 gr. 125 mm (x=13520..13645)
         z idealnie zlicowaną, lakierowaną szafką rozdzielacza CO02 (13 obw.) + LS02 (y = -7300..-6150, 100% dostępu!).
       - Na północ od CO02 (w świetle okna O3-1.03): składany ścienny blat dębowy do składania/prasowania (95×45 cm,
         złożony odstaje 4 cm) + gniazdo żelazka GN54 + reling ze stali szczotkowanej na koszule (h = +175 cm).
  2. Synchronizacja z poddaszem PD10 (zsyp WK-01 Ø300):
       - Twarda oś zrzutu z łazienki 2.03: x = 11920, y = -6760 — wypada dokładnie w centrum modułu R02 (y = -6475..-7035,
         środek -6755)! Rura Ø300 schodzi w wyciszonej zabudowie prosto do 2 wysuwanych koszy segregacyjnych.
  3. Rozdzielnica RPral (Hager Univers 900×2000×250) na nośnej SW10 (bez kucia!):
       - Zlicowana zabudowa techniczna do sufitu (+280 cm, x=11700..12600, y=-8304..-8044) z kratkami wentylacji
         grawitacyjnej (dół + góra) i +49 cm czystego odstępu do boku R03 → lewe skrzydło (43 cm) otwiera się na >100°!
  4. Bezpieczeństwo elektryka ↔ woda + najkrótsze trasy WOD-KAN:
       - Zlew ZG1 i pralka PR1 zlokalizowane na północy przy pionie KS1 (11900, -5000) — aż 220–290 cm od RPral!
       - Gniazda GN3 (pralka) i GN4 (suszarka) + zawór pralki w bocznej strefie szafki zlewowej R04 (dostęp bez wysuwania AGD!).
       - Wpust podłogowy HL510NPr WP1 (suchy syfon) w strefie mokrej (x=12820, y=-6150) + czujnik zalania ZA01 pod pralką.
  5. Brak sufitu podwieszanego (wysokość netto H = 2800 mm, zgodnie z zasadą parteru).
"""
import math

# ====================================================================== 1. Geometria pokoju (mm, układ budynku)
XW, XE = 11675, 13645        # światło w tynku: SW09 (11660+15) .. SW11 (13660-15) = 1970 mm
YS, YN = -8304, -4915        # światło w tynku: SW10 (-8319+15) .. SZ14 (-4900-15) = 3389 mm
H = 2800                     # brak sufitu podwieszanego! (strop żelbetowy tynkowany +2,80 m)

# Ciągła przedścianka techniczna GK H2 gr. 125 mm na nośnej SW11 (ZAKAZ KUCIA SW11 — chowa CO02 + LS02!)
# Zostawia +60 mm węgarka od krawędzi otworu okna O3-1.03 (x1 = 13460) i licuje się z filarkiem przy D-1.03!
PRZEDSCIANKA_E = {
    "id": "R05",
    "x0": 13520, "x1": XE,   # grubość 125 mm; lico w pokoju x = 13520
    "y0": YS, "y1": YN,
    "z0": 0, "z1": H,
}
XE_G = PRZEDSCIANKA_E["x0"]  # 13520 — efektywne lico ściany wschodniej (szer. użytkowa 1845 mm!)
XW_G = XW                    # 11675
YS_G = YS                    # -8304
YN_G = YN                    # -4915

SCIANY_MUR = [
    ("SZ14_N",  11540, -4900, 12660, -4660, "SILIKAT", 240),   # zewn. na zachód od O3-1.03
    ("SZ14_NE", 13460, -4900, 13900, -4660, "SILIKAT", 240),   # węgarek wsch. okna O3-1.03
    ("SW09_W",  11540, -8319, 11660, -4900, "SILIKAT", 120),   # działowa 12 cm (wg PWK/W01; Q-K2)
    ("SW11_E",  13660, -8559, 13900, -4900, "SILIKAT", 240),   # nośna 24 cm (oś 5 — ZAKAZ KUCIA!)
    ("SW11_F",  13540, -8559, 13660, -8319, "SILIKAT", 120),   # filarek przy D-1.03
    ("SW10_S",  11540, -8559, 12620, -8319, "SILIKAT", 240),   # nośna 24 cm (oś E — ZAKAZ KUCIA!)
]

DRZWI = {
    "id": "D-1.03",
    "x0": 12620, "x1": 13540,
    "y_mur0": -8559, "y_mur1": -8319,
    "z0": 0, "z1": 2080,
    "zawias": (13485, -8334),
    "skrzydlo_w": 810,        # otwierane do wewnątrz (N) na ścianę wschodnią SW11!
    "podciecie": 10,          # 10 mm (80 cm²) dla dopływu powietrza do W-1.03
}

OKNO = {
    "id": "O3-1.03",
    "x0": 12660, "x1": 13460,
    "y_mur0": -4900, "y_mur1": -4660,
    "z0": 0, "z1": 2300,
    "opis": "O3-1.03 80×230 FIX od posadzki (Woodec Turner Oak, 100% odsłonięte!)",
}

# ====================================================================== 2. Zabudowa zachodnia (1 spójny ciąg gł. 640 mm!)
ZAB_W_X0 = XW_G              # 11675
ZAB_W_X1 = 12315             # głębokość 640 mm → czyste przejście 13520 - 12315 = 1205 mm!

# Pion KS1 Ø110 (budynek.yaml: x=11900, y=-5000) zintegrowany w narożniku zabudowy zlewowej
PION_KS1 = {
    "id": "KS1",
    "x": 11900, "y": -5000, "d": 110,
    "obudowa": (XW_G, -5135, 12030, YN_G),  # 355×220 mm w narożniku N-W (rewizja dostępna z R04!)
}

# Oś zrzutu prania WK-01 Ø300 z łazienki 2.03 na piętrze (zsynchronizowana z PD10!)
ZSYP_WK01 = {
    "id": "WK-01",
    "x": 11920, "y": -6760, "d": 300,
    "z_wlot": H,             # otwór w stropie żelbetowym (wymaga zgody konstruktora WK-01)
    "z_wylot": 920,          # wylot z klapą wyciszającą prosto nad 2 wysuwanymi koszami w R02!
}

MODULY_W = {
    # R00+R04: Strefa mokra ze zlewem gospodarczym ZG1 i ciągłym blatem 92 cm (w tym nad narożnikiem KS1)
    "R04": {
        "id": "R04",
        "y0": -5835, "y1": YN_G,            # 920 mm łącznej szerokości blatu (-5835..-4915)!
        "y_komora_os": -5500,               # środek komory zlewu BLANCO 50×40 (y=-5750..-5250)
        "x_komora_os": 12015,
        "z_blat": 900, "blat_gr": 32,
        "z_szafka_g0": 1520, "z_szafka_g1": H,  # górna szafka do sufitu + LED podszafkowy + reling ociekowy
        "opis": "Zlew gospodarczy BLANCO LEMIS 50×40 (stal szczotk.) + blat 92 cm + szafka z rewizją KS1 i przyłączami PR1/GN3/GN4 + szafka górna do +280 z LED",
    },
    # R01: Słupek AGD Bosch Serie 8 (pralka + wysuwny łącznik + suszarka + szafka górna do +280)
    "R01": {
        "id": "R01",
        "y0": -6475, "y1": -5835,           # 640 mm szerokości (wnęka netto 604 mm na AGD 598 mm + boki 18 mm)
        "z_cokol": 60,                      # niski cokół wentylowany / podest z czujnikiem zalania ZA01!
        "z_pralka0": 60, "z_pralka1": 908,
        "z_lacznik0": 908, "z_lacznik1": 968,
        "z_suszarka0": 968, "z_suszarka1": 1816,
        "z_szafka_g0": 1836, "z_szafka_g1": H,
        "opis": "Słupek Bosch Serie 8: pralka WGB244A0PL + łącznik z wysuwaną półką na kosz + suszarka bębnowa + szafka górna do +280 cm",
    },
    # R02: Stacja zsypu WK-01 Ø300 (centrum y=-6755 vs oś WK-01 -6760!) + 2 wysuwane kosze segregacyjne
    "R02": {
        "id": "R02",
        "y0": -7035, "y1": -6475,           # 560 mm szerokości — dokładnie w osi zrzutu WK-01!
        "z_kosze1": 900,                    # wysuwany wózek na 2 kosze segregacyjne (jasne/ciemne) pod wylotem zsypu!
        "z_szafka_g0": 920, "z_szafka_g1": H,  # płytsza szafka 24 cm przed wyciszoną rurą WK-01 (detergenty + rewizja zsypu!)
        "opis": "Stacja odbioru zsypu WK-01 Ø300 (PD10: 11920, -6760): 2 wysuwane kosze segregacyjne na dole + szafka na detergenty przed wyciszoną rurą",
    },
    # R03: Wysoka szafa gospodarcza 52 cm (odkurzacz pionowy z GN5, mop, składana deska do prasowania, suszarka)
    "R03": {
        "id": "R03",
        "y0": -7555, "y1": -7035,           # 520 mm szerokości → +489 mm czystego odstępu od frontu RPral (-8044)!
        "z0": 0, "z1": H,
        "opis": "Wysoka szafa gospodarcza 52×64×280 cm: ładowarka odkurzacza GN5, mop/wiadro, składana deska do prasowania, rozkładana suszarka, górne półki",
    },
}

# ====================================================================== 3. Zabudowa techniczna RPral (SW10) + CO02 (SW11) + składany blat E
RPRAL = {
    "id": "RPral",
    "x0": 11700, "x1": 12600,        # szer. 900 mm (zapas 25 mm od SW09 i 20 mm od ościeżnicy D-1.03!)
    "y0": YS_G, "y1": -8044,         # gł. 260 mm (obudowa meblowa zlicowana do sufitu kryjąca Hager Univers 900×2000×250)
    "z_szafa0": 300, "z_szafa1": 2300,  # szafa Hager na cokole +30 cm (bezpieczna przy zalaniu!)
    "z_zab1": H,                     # nadstawka rewizyjna do sufitu +280 cm z kratką wentylacyjną
    "skrzydlo_w": 430,               # 2 skrzydła rewizyjne po 430 mm (489 mm luzu do R03 → pełne otwarcie >100°!)
    "opis": "Rozdzielnica RPral (Hager Univers 900×2000×250, 3×BoneIO IO + 2×PWM + DIM1 + PS24/UPS + SW-DIN) w zlicowanej szafie z wentylacją",
}

CO02_SZAFKA = {
    "id": "CO02",
    "x0": XE_G, "x1": XE,            # wpuszczona 125 mm w przedściankę GK H2 R05 (ZAKAZ KUCIA nośnej SW11!)
    "y0": -7300, "y1": -6150,        # szer. 1150 mm (13 obw. InoxFlow + listwa LS02 w górnej strefie szafki!)
    "z0": 350, "z1": 1100,           # wys. 750 mm — idealna strefa na gięcie rur PEX od dołu + siłowniki + LS02!
    "obwody": 13,                    # 12 czynnych (po rezygnacji z CO ściennego w 1.05!) + 1 wolny obwód rezerwy!
    "opis": "Szafka zlicowana w przedściance GK 125 mm: rozdzielacz KAN-therm InoxFlow 13-obw. + listwa LS02 (8 stref NO 24 V)",
}

BLAT_SKLADANY = {
    "id": "R06",
    "x0": XE_G - 450, "x1": XE_G,    # po rozłożeniu 450 mm (złożony tylko 40 mm od ściany E!)
    "y0": -6000, "y1": -5050,        # szer. 950 mm — na północ od CO02, w pełnym świetle okna O3-1.03!
    "z": 900, "gr": 28,
    "reling_z": 1750,                # reling stal szczotkowana 90 cm nad blatem na koszule na wieszakach!
    "opis": "Składany ścienny blat dębowy 95×45 cm do prasowania i składania prania (złożony gr. 4 cm) + reling na koszule (h+175) + gniazdo żelazka GN54",
}

# ====================================================================== 4. Posadzka P1 (gres 120×60) i wpust WP1
PLYTKI = {
    "modul_l": 1200, "modul_s": 600, "fuga": 2,
    "pos_x_fugi": [12275, 12875, 13475],
    "pos_y_fugi": [-7704, -7104, -6504, -5904, -5304],
}

WPUST_WP1 = {
    "id": "WP1",
    "x": 12820, "y": -6150, "r": 75,  # strefa mokra przed pralką/zlewem (z dala od RPral i drzwi!)
    "opis": "Wpust podłogowy HL510NPr Ø50 z suchym syfonem i kratką ze stali szczotkowanej (spadek lokalny 1%)",
}

# ====================================================================== 5. Punkty elektryczne, oświetlenie i Smart Home (SSOT — wszystkie ID z rev2!)
PUNKTY_EL = {
    "Pr1a":        {"typ": "L",   "x": 12880, "y": -5550, "z": H,    "obw": "RPral-Q01", "kan": "IO1.DO05",        "opis": "Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa zlewu, pralki i blatu)"},
    "Pr1b":        {"typ": "L",   "x": 12880, "y": -7000, "z": H,    "obw": "RPral-Q01", "kan": "IO1.DO05",        "opis": "Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa zsypu, szafy i RPral/CO02)"},
    "Pr-LED":      {"typ": "LED", "x": 11990, "y": -5480, "z": 1520, "obw": "RPral-Q01", "kan": "IO1.DO05/lok.",   "opis": "LED podszafkowy 3000K CRI≥95 IP65 pod szafką nad zlewem gospodarczym ZG1 (90 cm)"},
    "CZ1":         {"typ": "K",   "x": 12880, "y": -6280, "z": H,    "obw": "SELV 24V",  "kan": "IO1.DI07",        "opis": "Czujnik obecności PIR/HF 24V DC na suficie (automatyczne światło przy wejściu z koszem)"},
    "KL-1.03":     {"typ": "K",   "x": 12615, "y": -8044, "z": 1050, "obw": "SELV 24V",  "kan": "IO1.DI08",        "opis": "Przycisk 2-klaw. przy drzwiach (bok/ramka przy RPral): k1 ręczne Pr1/LED, k2 BOOST wentylacji"},
    "GN3":         {"typ": "G",   "x": 11685, "y": -5780, "z": 500,  "obw": "RPral-Q05", "kan": "stałe 16A",       "opis": "Pralka Bosch Serie 8 (obwód wydzielony, IP44 w szafce R04 obok słupka — dostęp bez wysuwania AGD!)"},
    "GN4":         {"typ": "G",   "x": 11685, "y": -5780, "z": 620,  "obw": "RPral-Q06", "kan": "stałe 16A",       "opis": "Suszarka Bosch Serie 8 (obwód wydzielony, IP44 w szafce R04 obok słupka — dostęp bez wysuwania AGD!)"},
    "GN5":         {"typ": "G",   "x": 11685, "y": -7280, "z": 1200, "obw": "RPral-Q07", "kan": "stałe",           "opis": "Ładowarka odkurzacza pionowego wewnątrz szafy gospodarczej R03"},
    "GN6":         {"typ": "G",   "x": 11685, "y": -5100, "z": 1120, "obw": "RPral-Q07", "kan": "stałe",           "opis": "Gniazdo podwójne 2×2P+Z IP44 nad blatem pralni (strefa N nad KS1, ≥60 cm od baterii ZG1)"},
    "GN54":        {"typ": "G",   "x": XE_G,  "y": -5550, "z": 1080, "obw": "RPral-Q07", "kan": "stałe",           "opis": "Gniazdo 2P+Z 16A nad składanym blatem R06 (żelazko / stacja parowa)"},
    "TS03":        {"typ": "H",   "x": XE_G,  "y": -6050, "z": 1500, "obw": "24V LS02",  "kan": "LS02.Z6",         "opis": "Czujnik temp. podtynkowy (sterujący pętlą podłogową CO02.02 pralni)"},
    "TH01":        {"typ": "H",   "x": XE_G,  "y": -6050, "z": 1580, "obw": "24V/RS485", "kan": "GW-RPral",        "opis": "Czujnik RH/T Modbus RTU (auto-BOOST rekuperacji W-1.03 przy suszeniu prania!)"},
    "TP07":        {"typ": "H",   "x": 12880, "y": -6350, "z": 0,    "obw": "LS02.Z6",   "kan": "TS03.FS",         "opis": "Czujnik podłogowy NTC w rurce Ø16 (pętla CO02.02)"},
    "CO02":        {"typ": "H",   "x": XE_G,  "y": -6725, "z": 725,  "obw": "LS02",      "kan": "13 obw. NO 24V",  "opis": "Rozdzielacz CO podłogówki (12 czynnych + 1 wolny po 1.05!) w przedściance GK 125 mm"},
    "LS02":        {"typ": "H",   "x": XE_G,  "y": -6725, "z": 1020, "obw": "RPral-Q15", "kan": "Modbus C430",     "opis": "Listwa strefowa 230/24 V (8 stref) w górnej strefie szafki CO02"},
    "PS24-RPral":  {"typ": "G",   "x": 12150, "y": -8170, "z": 1200, "obw": "RPral-Q16", "kan": "DC-UPS 7Ah",      "opis": "Zasilacz 24V DC 10A + DC-UPS + akumulator 7Ah wewnątrz RPral"},
    "UP-RPral":    {"typ": "T",   "x": 12150, "y": -8170, "z": 1550, "obw": "RACK",      "kan": "SW-DIN p7/8",     "opis": "Uplinki switcha DIN RPral (2×Cat.6A RSTP → SW-A/SW-B w 1.14)"},
    "ZRZUT-RPral": {"typ": "G",   "x": 12150, "y": -8170, "z": 900,  "obw": "RG",        "kan": "K-B2 / IO3.DI11", "opis": "Linia ZRZUT 24V fail-safe RG → RPral (zarządzanie mocą 22 kW / EPS)"},
    "C430":        {"typ": "H",   "x": 11850, "y": -8170, "z": 1050, "obw": "RS-485",    "kan": "GW-RPral↔LS02",   "opis": "Magistrala Modbus RTU RS-485 między RPral a szafką CO02/LS02"},
    "KT02":        {"typ": "T",   "x": 13060, "y": -4780, "z": 1100, "obw": "SATEL",     "kan": "Z02",             "opis": "Kontaktron okna północnego O3-1.03"},
    "ZA01":        {"typ": "T",   "x": 12150, "y": -6150, "z": 0,    "obw": "SATEL",     "kan": "Z34",             "opis": "Czujnik zalania pod cokołem pralki/zlewu → sprzętowe zamknięcie elektrozaworu W7"},
}

WENT = {
    "id": "W-1.03",
    "x": 12880, "y": -7600, "z": H,
    "strumien": 50,
    "kanal": "2×51×132 w stropie/warstwie izolacji → Zehnder Q600",
    "opis": "Wywiew W-1.03 50 m³/h (BOOST 90 m³/h z czujnika wilgoci TH01)",
}

CO_PODLOGOWE = {
    "id": "CO02.02",
    "rozstaw": 150,
    "pow_m2": 3.45,
    "dl_m": 28.5,
    "q_w": 155,
    "strefa_rect": (12415, -7920, 13420, -5020),  # cała otwarta posadzka komunikacji aż do okna O3 (0 rur pod R01–R04 i RPral!)
}


def sprawdz_kolizje():
    bledy = []
    # 1. Kontrola sufitu (oprawy vs CZ1 vs W-1.03)
    for oid in ("Pr1a", "Pr1b"):
        ox, oy = PUNKTY_EL[oid]["x"], PUNKTY_EL[oid]["y"]
        d_w = math.hypot(ox - WENT["x"], oy - WENT["y"])
        d_c = math.hypot(ox - PUNKTY_EL["CZ1"]["x"], oy - PUNKTY_EL["CZ1"]["y"])
        if d_w < 400:
            bledy.append(f"{oid} za blisko W-1.03: {d_w:.0f} mm")
        if d_c < 500:
            bledy.append(f"{oid} za blisko CZ1: {d_c:.0f} mm")
    # 2. Kontrola otwierania lewych drzwi RPral vs bok szafy R03
    luz_rpral = MODULY_W["R03"]["y0"] - RPRAL["y1"]  # -7555 - (-8044) = +489 mm
    if luz_rpral < RPRAL["skrzydlo_w"] + 30:
        bledy.append(f"Za mały luz przed RPral: {luz_rpral} mm (< {RPRAL['skrzydlo_w'] + 30})")
    # 3. Kontrola osi zsypu WK-01 wewnątrz R02
    r02 = MODULY_W["R02"]
    if not (r02["y0"] + 150 <= ZSYP_WK01["y"] <= r02["y1"] - 150):
        bledy.append("Oś zsypu WK-01 poza bezpiecznym środkiem R02!")
    # 4. Kontrola okna O3-1.03 vs przedścianka E
    if XE_G <= OKNO["x1"]:
        bledy.append(f"Przedścianka E ({XE_G}) zasłania okno O3-1.03 ({OKNO['x1']})!")
    # 5. Kontrola przejścia komunikacyjnego
    przejscie = XE_G - ZAB_W_X1
    if przejscie < 1000:
        bledy.append(f"Przejście za wąskie: {przejscie} mm")
    return bledy


if __name__ == "__main__":
    bl = sprawdz_kolizje()
    print(f"1.03 Pralnia W1: przejście = {XE_G - ZAB_W_X1} mm, luz RPral = {MODULY_W['R03']['y0'] - RPRAL['y1']} mm, okno O3-1.03 = 100% odsłonięte!")
    print(f"Kontrola koordynacji: {'OK (0 kolizji)' if not bl else bl}")
