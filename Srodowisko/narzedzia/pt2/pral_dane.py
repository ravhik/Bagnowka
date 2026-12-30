# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek i instalacji dla Pralni 1.03 — WERSJA 2 (SSOT).

100% zgodnie z wizją i decyzjami inwestora (2026-12-19):
  1. ZERO zlewu gospodarczego w pralni (usunięty ZG1).
  2. Ściana wschodnia (prawa, SW11) CZYSTA — brak przedścianki (pełne 197 cm szerokości!),
     na ścianie wschodniej WYŁĄCZNIE 2 gniazdka: GN54 (bliżej drzwi) i GN6 (bliżej okna przy desce!).
  3. Ściana zachodnia (lewa, SW09 — dł. 338,9 cm od wejścia S do ściany z oknem N):
       - R-TECH (95 cm, y=-8304..-7354, gł. 28 cm): pionowa szafa techniczna zlicowana przy wejściu
         (bez przebijania działówki SW09 12 cm do wiatrołapu!):
           * dół (+20..+90 cm): rozdzielacz CO02 (12 obw. KAN-therm InoxFlow + listwa LS02),
           * +90..+96 cm: szczelna wodoodporna przegroda rozdzielająca + wlot wentylacyjny,
           * góra (+98..+238 cm): rozdzielnica RPral (Hager Univers 800×1400×250, 5 szyn DIN,
             aparaty Q01–Q16 na ergonomicznej wysokości +115..+185 cm, 3×BoneIO IO, 2×PWM, DIM1,
             SW-DIN, PS24 + DC-UPS + Aku 7Ah, rezerwy ≥37,5%!) + górna kratka wentylacji do +280 cm.
       - R02 (95 cm, y=-7354..-6404, gł. 64 cm): blat roboczy do składania rzeczy (h=+90 cm):
           * w osi zsypu WK-01 Ø300 (PD10: X=11920, Y=-6760) wyciszona rura zsypowa z sufitu do h=+145 cm,
             a bezpośrednio NA BLACIE kosz odbiorczy na spadające pranie z łazienki 2.03!
           * w strefie blatu bez zsypu (y=-7354..-6920) rozkładana ścienna suszarka harmonijkowa (h+145..+210 cm),
           * POD BLATEM 4 wysuwane kosze segregacyjne (KOLOROWE, BIAŁE, CZARNE, SPORTOWE)!
       - R01 (127 cm, y=-6404..-5134, gł. 66 cm): PRALKA i SUSZARKA OBOK SIEBIE na podwyższeniu +45 cm!
           * pod urządzeniami (0..+45 cm): 2 głębokie szuflady + 2 niezależne wysuwane stelaże serwisowe
             na szynach heavy-duty 150 kg (wysuw 60 cm w razie awarii!),
           * urządzenia Bosch Serie 8 na wysokości +45..+130 cm (bębny ergonomicznie na ~+85 cm),
           * nad urządzeniami ciągły blat dębowy (+132 cm) + szafki wiszące do sufitu (+195..+280 cm) z LED!
       - R00 + R07 (22 cm przy KS1 + 33,5 cm na ścianie N między zabudową a oknem O3-1.03):
           * obudowa pionu KS1 Ø110 z rewizją + otwarte półki dębowe (32×30×230 cm) przy oknie!
  4. Strefa okna O3-1.03 (wysokie FIX 80×230 od posadzki):
       - Wiecznie rozłożona deska do prasowania (125×40 cm, h+90) wzdłuż prawej ściany E przy oknie i GN6!
       - Wpust podłogowy WP1 (HL510NPr suchy syfon) + czujnik zalania ZA01 pod pralką.
  5. Brak sufitu podwieszanego (pełna wysokość 2800 mm).
"""
import math

# ====================================================================== 1. Geometria pokoju (mm, układ budynku)
XW, XE = 11675, 13645        # światło w tynku: SW09 (11660+15) .. SW11 (13660-15) = 1970 mm (BEZ przedścianki E!)
YS, YN = -8304, -4915        # światło w tynku: SW10 (-8319+15) .. SZ14 (-4900-15) = 3389 mm
H = 2800                     # brak sufitu podwieszanego!

XW_G, XE_G = XW, XE          # 11675 .. 13645 (pełne 1970 mm szerokości!)
YS_G, YN_G = YS, YN          # -8304 .. -4915 (3389 mm długości!)

SCIANY_MUR = [
    ("SZ14_N",  11540, -4900, 12660, -4660, "SILIKAT", 240),
    ("SZ14_NE", 13460, -4900, 13900, -4660, "SILIKAT", 240),
    ("SW09_W",  11540, -8319, 11660, -4900, "SILIKAT", 120),   # działowa 12 cm (wg PWK/W01; Q-K2)
    ("SW11_E",  13660, -8559, 13900, -4900, "SILIKAT", 240),   # nośna 24 cm (oś 5 — ZAKAZ KUCIA!)
    ("SW11_F",  13540, -8559, 13660, -8319, "SILIKAT", 120),
    ("SW10_S",  11540, -8559, 12620, -8319, "SILIKAT", 240),   # nośna 24 cm (oś E — ZAKAZ KUCIA!)
]

DRZWI = {
    "id": "D-1.03",
    "x0": 12620, "x1": 13540,
    "y_mur0": -8559, "y_mur1": -8319,
    "z0": 0, "z1": 2080,
    "zawias": (13485, -8334),
    "skrzydlo_w": 810,
    "podciecie": 10,
}

OKNO = {
    "id": "O3-1.03",
    "x0": 12660, "x1": 13460,
    "y_mur0": -4900, "y_mur1": -4660,
    "z0": 0, "z1": 2300,
    "opis": "O3-1.03 80×230 FIX od posadzki (Woodec Turner Oak, 100% odsłonięte!)",
}

# ====================================================================== 2. Zabudowa zachodnia (od wejścia S do okna N!)
ZAB_W_X0 = XW_G              # 11675
ZAB_W_X1 = 12335             # głębokość 660 mm (pralka/suszarka 60 cm + przyłącza/stelaż wysuwny!)

# Pion KS1 Ø110 (budynek.yaml: x=11900, y=-5000) w narożniku N-W
PION_KS1 = {
    "id": "KS1",
    "x": 11900, "y": -5000, "d": 110,
    "obudowa": (XW_G, -5134, 12030, YN_G),  # 355×219 mm w rogu N-W
}

# Oś zrzutu prania WK-01 Ø300 z łazienki 2.03 na piętrze (zsynchronizowana 1:1 z PD10!)
ZSYP_WK01 = {
    "id": "WK-01",
    "x": 11920, "y": -6760, "d": 300,
    "z_wlot": H,
    "z_wylot": 1460,         # wyciszony kanał schodzi z sufitu do +146 cm nad koszem odbiorczym na blacie!
}

# 1) Szafa techniczna przy wejściu na ścianie W (SW09): CO02 na dole + szczelna przegroda + RPral u góry!
# Wbudowana w zabudowę techniczną gr. 280 mm (x=11675..11955) — ZERO przebicia działówki SW09 12 cm do wiatrołapu!
RTECH = {
    "id": "R-TECH",
    "x0": XW_G, "x1": 11955,           # głębokość 280 mm (zlicowana z wnęką przy wejściu — 169 cm światła od ściany E!)
    "y0": YS_G, "y1": -7354,           # szerokość 950 mm (-8304..-7354)
    "z_co0": 200, "z_co1": 900,        # szafka podtynkowa CO02 (850×700×125 mm: 12 obw. InoxFlow + LS02!)
    "z_przegroda0": 900, "z_przegroda1": 960,  # szczelna przegroda wodoodporna + wlot powietrza dla RPral
    "z_rp0": 980, "z_rp1": 2380,       # rozdzielnica RPral (Hager Univers 800×1400×250, 5 szyn DIN!)
    "z_zab1": H,                       # nadstawka do sufitu +280 cm z górną kratką wentylacji
    "obwody_co": 12,                   # 12 obw. czynnych (po rezygnacji z CO ściennego w 1.05!)
    "opis": "Szafa techniczna przy wejściu (SW09, 95×28×280 cm): CO02 (12 obw.+LS02) na dole + przegroda wodoodporna + RPral (Hager 80×140×25) u góry z wentylacją",
}

# 2) Blat do składania + zsyp WK-01 + kosz na blacie + 4 kosze segregacyjne pod blatem + rozkładana suszarka!
R02_BLAT = {
    "id": "R02",
    "x0": XW_G, "x1": 12315,           # gł. 640 mm
    "y0": -7354, "y1": -6404,          # szer. 950 mm!
    "z_blat": 900, "blat_gr": 32,
    # 4 kosze pod blatem: 2× wysuwane wózki cargo (po 2 wysokie kosze w każdym = 4 kosze: kolorowe, białe, czarne, sportowe!)
    "kosze": ("Kolorowe", "Białe", "Czarne", "Sportowe"),
    # Rozkładana suszarka ścienna nad południową częścią blatu (gdzie NIE MA zsypu: y=-7330..-6930!)
    "suszarka_scienna": {"y0": -7330, "y1": -6930, "z0": 1520, "z1": 2120},
    "opis": "Blat roboczy 95×64 (h+90): kosz na blacie pod zsypem WK-01 Ø300 (y=-6760), 4 wysuwane kosze pod blatem (kolorowe/białe/czarne/sportowe), rozkładana suszarka ścienna nad lewą częścią blatu",
}

# 3) Pralka i suszarka OBOK SIEBIE na podwyższeniu +45 cm z wysuwanym stelażem serwisowym (150 kg) + szafki wiszące!
R01_AGD = {
    "id": "R01",
    "x0": XW_G, "x1": ZAB_W_X1,        # gł. 660 mm (60 cm AGD + 6 cm przestrzeń przyłączy za wysuwnym stelażem)
    "y0": -6404, "y1": -5134,          # szer. 1270 mm (2×60 cm AGD + 3 przegrody/stelaż!)
    "z_podw": 450,                     # podwyższenie +45 cm (pod spodem 2 szuflady + 2 niezależne wysuwne stelaże 150 kg!)
    "z_agd0": 450, "z_agd1": 1298,     # Bosch Serie 8 wys. 848 mm → bębny na ergonomicznej wys. ~+85 cm!
    "z_blat_g": 1335,                  # ciągły blat dębowy nad pralką i suszarką (+133,5 cm)
    "z_szafka_g0": 1950, "z_szafka_g1": H,  # szafki wiszące do sufitu (+195..+280 cm) z LED podszafkowym!
    "y_pralka_os": -5460,              # Pralka bliżej pionu KS1 (najkrótszy odpływ 0,6 m!)
    "y_suszarka_os": -6090,            # Suszarka bliżej blatu do składania i koszy!
    "opis": "Pralka + Suszarka Bosch Serie 8 OBOK SIEBIE na podwyższeniu +45 cm (2 niezależne wysuwane stelaże serwisowe 150 kg + 2 szuflady pod spodem) + blat nad AGD + szafki wiszące do +280 z LED",
}

# 4) Otwarte półki na końcu między pralką a oknem O3-1.03 (pas 31,5 cm na ścianie północnej SZ14, zlicowane z frontem KS1/R01!)
R07_POLKI = {
    "id": "R07",
    "x0": ZAB_W_X1, "x1": 12650,       # szer. 315 mm (między bokiem zabudowy W a ramą okna O3-1.03 12660!)
    "y0": -5134, "y1": YN_G,           # gł. 219 mm (zlicowane z frontem R01/KS1 — 0 kolizji przy wysuwie pralki!)
    "z0": 0, "z1": 2300,               # równe z nadprożem okna O3-1.03 (+230 cm)!
    "opis": "Otwarte półki dębowe 31,5×22×230 cm między pralką a oknem O3-1.03 (zlicowane z R01 — bezkolizyjny wysuw pralki)",
}

# 5) Wiecznie rozłożona deska do prasowania wzdłuż prawej ściany (E) przy oknie O3-1.03 i gniazdku GN6!
DESKA = {
    "id": "R06",
    "x0": 13200, "x1": 13600,          # szer. 400 mm (86,5 cm czystego przejścia przed pralką/suszarką!)
    "y0": -6220, "y1": -4980,          # dł. 1240 mm (w pełnym świetle okna O3-1.03, tuż przy gniazdku GN6!)
    "z": 900,
    "opis": "Wiecznie rozłożona deska do prasowania (124×40 cm, h+90) wzdłuż ściany E w świetle okna O3-1.03 przy gniazdku GN6",
}

# ====================================================================== 3. Posadzka P1 (gres 120×60) i wpust WP1
PLYTKI = {
    "modul_l": 1200, "modul_s": 600, "fuga": 2,
    "pos_x_fugi": [12275, 12875, 13475],
    "pos_y_fugi": [-7704, -7104, -6504, -5904, -5304],
}

WPUST_WP1 = {
    "id": "WP1",
    "x": 12780, "y": -6150, "r": 75,   # strefa mokra przed pralką/suszarką
    "opis": "Wpust podłogowy HL510NPr Ø50 z suchym syfonem i kratką ze stali szczotkowanej (spadek lokalny 1%)",
}

# ====================================================================== 4. Punkty elektryczne i Smart Home (W2 — NA ŚCIANIE E TYLKO 2 GNIAZDKA!)
PUNKTY_EL = {
    "Pr1a":        {"typ": "L",   "x": 12950, "y": -5650, "z": H,    "obw": "RPral-Q01", "kan": "IO1.DO05",        "opis": "Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa pralki, suszarki i deski)"},
    "Pr1b":        {"typ": "L",   "x": 12950, "y": -7150, "z": H,    "obw": "RPral-Q01", "kan": "IO1.DO05",        "opis": "Oprawa sufitowa natynkowa LED IP44 1200 lm 3000K (strefa blatu, zsypu i szafy CO02/RPral)"},
    "Pr-LED":      {"typ": "LED", "x": 11990, "y": -5770, "z": 1950, "obw": "RPral-Q01", "kan": "IO1.DO05/lok.",   "opis": "LED podszafkowy 3000K CRI≥95 pod szafkami wiszącymi nad pralką i suszarką (125 cm)"},
    "CZ1":         {"typ": "K",   "x": 12950, "y": -6400, "z": H,    "obw": "SELV 24V",  "kan": "IO1.DI07",        "opis": "Czujnik obecności PIR/HF 24V DC na suficie (automatyczne światło przy wejściu z koszem)"},
    "KL-1.03":     {"typ": "K",   "x": 12460, "y": YS_G,  "z": 1050, "obw": "SELV 24V",  "kan": "IO1.DI08",        "opis": "Przycisk 2-klaw. przy drzwiach po lewej (SW10): k1 ręczne Pr1/LED, k2 BOOST wentylacji"},
    # NA ŚCIANIE WSCHODNIEJ (PRAWEJ, SW11) WYŁĄCZNIE 2 GNIAZDKA (decyzja inwestora 2026-12-19!):
    "GN54":        {"typ": "G",   "x": XE_G,  "y": -7550, "z": 300,  "obw": "RPral-Q07", "kan": "stałe 16A",       "opis": "Gniazdo 2P+Z na ścianie E BLIŻEJ DRZWI (odkurzacz / gospodarcze)"},
    "GN6":         {"typ": "G",   "x": XE_G,  "y": -5550, "z": 1050, "obw": "RPral-Q07", "kan": "stałe 16A",       "opis": "Gniazdo podwójne 2×2P+Z na ścianie E BLIŻEJ OKNA (żelazko / stacja parowa przy desce!)"},
    # Gniazda na ścianie zachodniej (w zabudowie AGD i przy blacie):
    "GN3":         {"typ": "G",   "x": XW_G,  "y": -5460, "z": 320,  "obw": "RPral-Q05", "kan": "stałe 16A",       "opis": "Pralka Bosch Serie 8 (obwód wydzielony, w komorze pod podwyższeniem — dostęp po wysunięciu szuflady!)"},
    "GN4":         {"typ": "G",   "x": XW_G,  "y": -6090, "z": 320,  "obw": "RPral-Q06", "kan": "stałe 16A",       "opis": "Suszarka Bosch Serie 8 (obwód wydzielony, w komorze pod podwyższeniem — dostęp po wysunięciu szuflady!)"},
    "GN5":         {"typ": "G",   "x": XW_G,  "y": -7120, "z": 1100, "obw": "RPral-Q07", "kan": "stałe",           "opis": "Gniazdo 2P+Z nad blatem do składania (ładowarka / drobne AGD)"},
    # Czujniki przeniesione z E na ścianę S przy wejściu (żeby na ścianie E były WYŁĄCZNIE 2 gniazdka!):
    "TS03":        {"typ": "H",   "x": 12460, "y": YS_G,  "z": 1480, "obw": "24V LS02",  "kan": "LS02.Z6",         "opis": "Czujnik temp. podtynkowy na ścianie S (sterujący pętlą podłogową CO02.02 pralni)"},
    "TH01":        {"typ": "H",   "x": 12460, "y": YS_G,  "z": 1560, "obw": "24V/RS485", "kan": "GW-RPral",        "opis": "Czujnik RH/T Modbus RTU (auto-BOOST rekuperacji W-1.03 przy suszeniu prania!)"},
    "TP07":        {"typ": "H",   "x": 12850, "y": -6650, "z": 0,    "obw": "LS02.Z6",   "kan": "TS03.FS",         "opis": "Czujnik podłogowy NTC w rurce Ø16 (pętla CO02.02)"},
    # Strefa techniczna R-TECH (CO02 pod RPral na ścianie W przy wejściu!):
    "CO02":        {"typ": "H",   "x": 11810, "y": -7830, "z": 550,  "obw": "LS02",      "kan": "12 obw. NO 24V",  "opis": "Rozdzielacz CO02 (12 obw. InoxFlow) na dole szafy technicznej R-TECH (SW09, pod szczelną przegrodą!)"},
    "LS02":        {"typ": "H",   "x": 11810, "y": -7830, "z": 820,  "obw": "RPral-Q15", "kan": "Modbus C430",     "opis": "Listwa strefowa 230/24 V (8 stref) w górnej części komory CO02"},
    "PS24-RPral":  {"typ": "G",   "x": 11810, "y": -7830, "z": 1200, "obw": "RPral-Q16", "kan": "DC-UPS 7Ah",      "opis": "Zasilacz 24V DC 10A + DC-UPS + akumulator 7Ah wewnątrz RPral (nad CO02)"},
    "UP-RPral":    {"typ": "T",   "x": 11810, "y": -7830, "z": 1850, "obw": "RACK",      "kan": "SW-DIN p7/8",     "opis": "Uplinki switcha DIN RPral (2×Cat.6A RSTP → SW-A/SW-B w 1.14)"},
    "ZRZUT-RPral": {"typ": "G",   "x": 11810, "y": -7830, "z": 1550, "obw": "RG",        "kan": "K-B2 / IO3.DI11", "opis": "Linia ZRZUT 24V fail-safe RG → RPral (zarządzanie mocą 22 kW / EPS)"},
    "C430":        {"typ": "H",   "x": 11810, "y": -7830, "z": 1000, "obw": "RS-485",    "kan": "GW-RPral↔LS02",   "opis": "Krótka pionowa magistrala RS-485 między RPral a LS02 (wewnątrz R-TECH!)"},
    "KT02":        {"typ": "T",   "x": 13060, "y": -4780, "z": 1100, "obw": "SATEL",     "kan": "Z02",             "opis": "Kontaktron okna północnego O3-1.03"},
    "ZA01":        {"typ": "T",   "x": 12050, "y": -5500, "z": 0,    "obw": "SATEL",     "kan": "Z34",             "opis": "Czujnik zalania pod podwyższeniem pralki → sprzętowe zamknięcie elektrozaworu W7"},
}

WENT = {
    "id": "W-1.03",
    "x": 12950, "y": -7750, "z": H,
    "strumien": 50,
    "kanal": "2×51×132 w stropie/warstwie izolacji → Zehnder Q600",
    "opis": "Wywiew W-1.03 50 m³/h (BOOST 90 m³/h z czujnika wilgoci TH01)",
}

CO_PODLOGOWE = {
    "id": "CO02.02",
    "rozstaw": 150,
    "pow_m2": 3.65,
    "dl_m": 29.8,
    "q_w": 162,
    "strefa_rect": (12420, -7920, 13520, -5020),  # cała otwarta posadzka (bez rur pod R-TECH, R02 i R01!)
}


def sprawdz_kolizje():
    bledy = []
    # 1. Kontrola sufitu
    for oid in ("Pr1a", "Pr1b"):
        ox, oy = PUNKTY_EL[oid]["x"], PUNKTY_EL[oid]["y"]
        if math.hypot(ox - WENT["x"], oy - WENT["y"]) < 400:
            bledy.append(f"{oid} za blisko W-1.03")
        if math.hypot(ox - PUNKTY_EL["CZ1"]["x"], oy - PUNKTY_EL["CZ1"]["y"]) < 500:
            bledy.append(f"{oid} za blisko CZ1")
    # 2. Kontrola osi zsypu WK-01 wewnątrz blatu R02
    if not (R02_BLAT["y0"] + 150 <= ZSYP_WK01["y"] <= R02_BLAT["y1"] - 150):
        bledy.append("Oś zsypu WK-01 poza blatem R02!")
    # 3. Kontrola przejścia między pralką/suszarką a wiecznie rozłożoną deską do prasowania
    luz_deska = DESKA["x0"] - R01_AGD["x1"]  # 13200 - 12335 = 865 mm!
    if luz_deska < 800:
        bledy.append(f"Za mało miejsca między AGD a rozłożoną deską: {luz_deska} mm (<800)")
    # 4. Kontrola otwartych półek R07 vs okno O3-1.03
    if R07_POLKI["x1"] > OKNO["x0"]:
        bledy.append("Półki R07 wchodzą w światło okna O3-1.03!")
    # 5. Kontrola: na ścianie wschodniej WYŁĄCZNIE 2 gniazdka (GN54 i GN6)!
    pkt_e = [k for k, v in PUNKTY_EL.items() if v["x"] >= XE_G - 5 and v["z"] < H]
    if set(pkt_e) != {"GN54", "GN6"}:
        bledy.append(f"Na ścianie E miały być TYLKO GN54 i GN6, a wykryto: {pkt_e}")
    # 6. Kontrola bezkolizyjnego wysuwu pralki na stelażu względem półek R07
    if R07_POLKI["y0"] < R01_AGD["y1"]:
        bledy.append(f"Półki R07 (y0={R07_POLKI['y0']}) wystają przed front R01 (y1={R01_AGD['y1']}) i kolidują przy wysuwie pralki!")
    return bledy


if __name__ == "__main__":
    bl = sprawdz_kolizje()
    print(f"1.03 Pralnia W2: światło={XE_G - XW_G} mm, przejście przy desce={DESKA['x0'] - R01_AGD['x1']} mm, przy blacie={XE_G - R02_BLAT['x1']} mm")
    print(f"Kontrola koordynacji: {'OK (0 kolizji)' if not bl else bl}")
