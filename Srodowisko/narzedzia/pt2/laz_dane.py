# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek i instalacji dla Łazienki rodziców 1.05 — WERSJA 5 (SSOT).

Korzystają z niego jednocześnie:
  - render_lazienka.py  (fotorealistyczne wizualizacje 3D Cycles GPU),
  - cad_lazienka.py     (rysunki wykonawcze 1:20 A2: F-1.05_01, F-1.05_02, IE-1.05, IS-1.05).

Decyzje inwestora wdrożone w W4/W5 (2026-12-19):
  1. ZERO kolizji drzwi kabiny Radaway z wieszakami L05:
       - Kabina 3-elementowa Radaway Essenza Pro (179×200 cm, stal szczotkowana):
         stała tafla W (300 mm, osłania ręczniki!) + drzwi uchylne wahadłowe 180° (740 mm, zawias szkło-szkło
         x=16665 — 30 cm od ściany W i 20 cm od ręczników, 22 cm od WC!) + stała tafla E (750 mm ze wspornikiem).
  2. Czysta monolityczna zabudowa WC + ścienny uchwyt papieru z półeczką na telefon + ukryte GN-WC (BEZ stojaka!):
       - Usunięta otwarta półka nad Geberitem → szafka dębowa zlicowana od +121,5 do +264,5 cm (monolit!).
       - Usunięte gniazdko z frontu zabudowy Geberit → GN-WC (2P+Z + USB-C IP44) schowane na dyskretnym
         PÓŁNOCNYM BOKU przedścianki (y=-9169, x=17515, h=+76 cm — niewidoczne z frontu, strefa 3!).
       - ZERO stojaka na podłodze! Na froncie zabudowy Geberitu (po lewej od miski, y=-9255, h=+72 cm) solidny
         ścienny uchwyt na papier ze stali szczotkowanej ze zintegrowaną górną półeczką na telefon (Keuco /
         Hansgrohe AddStoris, 144×98 mm — 8 cm od ukrytego gniazda GN-WC za narożnikiem!) + podwieszana ścienna
         szczotka WC ze stali szczotkowanej po prawej stronie miski pod bidettą (h=+13,5..43 cm, podłoga czysta!).
  3. Wnęka LED w suficie podwieszanym GK (+2,66 m) nad prysznicem WYŁĄCZNIE przy ścianie południowej SW14
     (sąsiadującej z garderobą 1.06 — 179 cm od ściany do ściany, idealnie w pionie nad wnęką kosmetyczną!).
"""
import math

# ====================================================================== 1. Geometria pokoju (mm, układ budynku)
XW, XE = 15615, 17625
YS, YN = -10984, -7624
H_STROP = 2800
H = 2660                   # sufit podwieszany GK H2 (pustka 140 mm)
T_PL = 10

XW_G = XW + T_PL           # 15625
XE_G = XE - T_PL           # 17615
YS_G = YS + T_PL           # -10974
YN_G = YN - T_PL           # -7634

SCIANY_MUR = [
    ("SW12_N",  15480, -7609, 17880, -7369, "SILIKAT", 240),
    ("SW14_S",  15480, -11119, 17880, -10999, "SILIKAT", 120),
    ("SW13_WN", 15480, -8329, 15600, -7609, "SILIKAT", 120),
    ("SW15_WS", 15480, -10999, 15600, -9249, "SILIKAT", 120),
    ("SZ_EN",   17640, -8329, 17880, -7609, "SILIKAT", 240),
    ("SZ_ES",   17640, -10999, 17880, -9169, "SILIKAT", 240),
]

DRZWI = {
    "id": "D-1.05",
    "y0": -9249, "y1": -8329,
    "z0": 0, "z1": 2080,
    "x_mur0": 15480, "x_mur1": 15600,
    "kier": "W",
    "zawias": (15495, -8384),
    "skrzydlo_w": 840,
}

OKNO = {
    "id": "O3-1.05",
    "y0": -9169, "y1": -8329,
    "z0": 0, "z1": 2300,
    "z_mleczne": 1600,
    "x_mur0": 17640, "x_mur1": 17880,
    "opis": "O3-1.05 84×230 RU, szkło mleczne do +160 cm, Woodec Turner Oak, roleta na KL5-ROL",
}

# ====================================================================== 2. Przedścianka instalacyjna E — MONOLIT bez otwartej półki!
ZAB_E = {
    "x0": 17425, "x1": XE,          # grubość 200 mm (lico płytek x = 17415)
    "x_lico": 17415,
    "y0": YS, "y1": -9169,
    "y_split": -9884,
    "z_prysznic": H,
    "z_wc_polka": 1200,             # czysta linia podziału między gresem a zlicowaną szafką dębową (BEZ otwartej półki!)
    "z_szafka0": 1215,              # zlicowana szafka dębowa od razu nad Geberitem (+121,5..+264,5 cm!)
    "z_szafka1": H - 15,
}

# ====================================================================== 3. Kabina Radaway Essenza Pro (3-elementowa: 30 + 74 drzwi + 75 cm!)
# Stała tafla W (300 mm) odsuwa drzwi uchylne o 30 cm od ściany W → +20 cm czystego luzu od wiszących ręczników!
KABINA = {
    "id": "L02",
    "model": "Radaway Essenza Pro DWJ+S 179×200 (stal szczotkowana, szkło 8 mm: stała W 30 + drzwi 74 + stała E 75 cm)",
    "x0": XW_G, "x1": ZAB_E["x_lico"],  # 15625..17415 = 1790 mm netto
    "y0": YS_G, "y1": -9884,            # 1090 mm netto
    "z0": 0, "z1": 2000,
    "y_szklo": -9884,
    "x_stalaW0": XW_G, "x_stalaW1": 15925,            # 300 mm stała tafla W (osłania ręczniki i eliminuje kolizję!)
    "x_drzwi0": 15925, "x_drzwi1": 16665,             # 740 mm drzwi uchylne wahadłowe 180° (zewn./wewn.)
    "x_zawias": 16665,                                # zawiasy szkło-szkło na ściance stałej E (22 cm od nosa WC!)
    "x_stala0": 16665, "x_stala1": ZAB_E["x_lico"],   # 750 mm stała tafla E (chroni strefę WC)
    "odplyw": {
        "x0": 17290, "x1": 17350, "y0": -10834, "y1": -10034,
        "spadek": "1,5% w kier. E (Δh ≈ 25 mm)",
    },
    "deszczownica": {"x": 16850, "y": -10430, "z": 2160, "r": 150},
    "bateria": {"x": ZAB_E["x_lico"], "y": -10430, "z": 1150},
    "sluchawka": {"x": ZAB_E["x_lico"], "y": -10160, "z0": 950, "z1": 1620},
    # Wnęka kosmetyczna OD ŚCIANY DO ŚCIANY w SW14 (1790 mm)
    "wneka": {
        "x0": XW_G, "x1": ZAB_E["x_lico"],
        "y0": -11084, "y1": YS_G,
        "z0": 1150, "z1": 1470,
        "led_z": 1462,
    },
    # Wnęka LED w suficie GK H2 (+2,66 m) TYLKO wzdłuż ściany południowej SW14 (nad wnęką kosmetyczną, 179 cm!)
    "sufit_nisza": {
        "szer_szczeliny": 100,              # szczelina 100 mm WYŁĄCZNIE przy ścianie S (SW14, od garderoby 1.06!)
        "z_sufit": H,                       # 2660 mm
        "z_wnetrze": H + 110,               # 2770 mm
        "y_krawedz": YS_G + 100,            # -10874 (płyta GK dochodzi do ścian W i E bez szczelin bocznych!)
    },
}

# ====================================================================== 4. Strefa WC + Bidetta + ścienny uchwyt papieru z półeczką + podwieszana szczotka + ukryte GN-WC!
WC = {
    "id": "L04",
    "model": "Geberit Acanto rimless (gładka ceramika) + Duofix Sigma 112 (monolit bez półki)",
    "x_sciana": ZAB_E["x_lico"],
    "x_front": ZAB_E["x_lico"] - 530,   # 16885 (126 cm wolnej przestrzeni przed WC)
    "y_os": -9525,
    "szer": 360,
    "z_siedzisko": 415,
    "przycisk_z": 1050,
    "bidetta": {"x": ZAB_E["x_lico"], "y": -9760, "z": 680},
    # Ścienny uchwyt na papier ze stali szczotkowanej z górną półeczką na telefon (Keuco / Hansgrohe AddStoris)
    # na froncie zabudowy Geberitu (po lewej od miski, 8 cm za rogiem od ukrytego gniazda GN-WC — BEZ stojaka na podłodze!)
    "papier": {"x": ZAB_E["x_lico"], "y": -9255, "z_polka": 720, "z_papier": 645, "szer": 144, "gleb": 98},
    # Podwieszana ścienna szczotka WC ze stali szczotkowanej (po prawej od miski pod bidettą, 13,5 cm nad posadzką!)
    "szczotka": {"x": ZAB_E["x_lico"], "y": -9795, "z0": 135, "z1": 430},
}

# ====================================================================== 5. Zabudowa umywalkowa 199 cm (Corian ZATW. + blendy 40 mm!)
UMYWALKA = {
    "id": "L01",
    "blenda_w": 40,
    "x0": XW_G + 40, "x1": XE_G - 40,   # 15665..17575 = 1910 mm (2×95,5 cm szuflady + 2×40 mm blendy = 1990 mm!)
    "y0": -8154, "y1": YN_G,
    "z0": 250, "z1": 850,
    "blat_gr": 26,
    "osie_x": (16170, 17070),
    "misa_w": 520, "misa_d": 340, "misa_h": 125,
    "szuflady_kol": 2,
    "szuflady_rz": 2,
    "lustro": {
        "x0": 15640, "x1": 17600,
        "y0": YN_G - 155, "y1": YN_G,
        "z0": 1150, "z1": 2200,
        "led_dol_y": YN_G - 120,
        "led_sufit_y0": YN_G - 155, "led_sufit_y1": YN_G,
    },
}

# ====================================================================== 6. Strefa wieszaków (L05) + ręczniki do rąk NAD BLATEM!
WIESZAKI = {
    "id": "L05",
    "x": XW_G,
    "y0": -9845, "y1": -9485,
    "z_listwa": 1680,
    "haczyki_y": (-9800, -9705, -9610, -9515),
    "recznik_rece_W": (XW_G, -8235, 1220),
    "recznik_rece_E": (XE_G, -8235, 1220),
}

# ====================================================================== 7. Układ płytek 120×60 cm (P5, fuga 2 mm)
PLYTKI = {
    "modul_l": 1200, "modul_s": 600, "fuga": 2,
    "pos_x_fugi": [16815],
    "pos_y_fugi": [-10374, -9774, -9174, -8574, -7974],
    "sciana_z_fugi": [600, 1200, 1800, 2400],
}

# ====================================================================== 8. Punkty instalacyjne 1.05 (W4 — SSOT)
PUNKTY_EL = {
    "Ł1a":    {"typ": "L",   "x": 16170, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP44 36° (oś umywalki W)"},
    "Ł1b":    {"typ": "L",   "x": 17070, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP44 36° (oś umywalki E)"},
    "Ł1c":    {"typ": "L",   "x": 16550, "y": -9150,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP44 60° (strefa centralna)"},
    "Ł6":     {"typ": "L",   "x": 16170, "y": -10430, "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP65 24V SELV 60° (kabina W)"},
    "Ł2d":    {"typ": "LED", "x": 16620, "y": -7755,  "z": 1150, "obw": "RPral-Q02", "kan": "PWM2.CH3",    "opis": "LED 3000K CRI≥95 POD szafką lustrzaną 196 cm"},
    "Ł2g":    {"typ": "LED", "x": 16620, "y": -7720,  "z": H,    "obw": "RPral-Q02", "kan": "PWM2.CH3",    "opis": "LED 3000K w niszy sufitu GK NAD szafką lustrzaną"},
    "Ł3":     {"typ": "LED", "x": 16620, "y": -8120,  "z": 250,  "obw": "RPral-Q02", "kan": "PWM1.CH1-2",  "opis": "LED nocny CCT pod szafką umywalkową 196 cm IP65"},
    "Ł6-LED": {"typ": "LED", "x": 16520, "y": -10920, "z": H,    "obw": "RPral-Q02", "kan": "PWM1.CH5",    "opis": "LED 2700K TYLKO przy ścianie S (SW14): nisza sufitu GK 179 cm + wnęka kosmetyczna 179 cm IP67 (24V SELV)"},
    "KL5":    {"typ": "K",   "x": XW_G,  "y": -9370,  "z": 1100, "obw": "SELV 24V",  "kan": "IO2.DI01-04", "opis": "Przycisk 4-klaw.: k1 Dzień, k2 Relaks (+dł. mata W1), k3 Noc LED, k4 Audio/BOOST"},
    "KL5-ROL":{"typ": "K",   "x": XW_G,  "y": -9370,  "z": 1171, "obw": "SELV 24V",  "kan": "IO2.DI05-06", "opis": "Przycisk 2-klaw. (góra/dół w 1 ramce z KL5): roleta okna O3-1.05"},
    "TS05":   {"typ": "H",   "x": XW_G,  "y": -8235,  "z": 1480, "obw": "24V LS02",  "kan": "LS02.Z2",     "opis": "Czujnik temp. podtynkowy na pasie W między umywalką a D-1.05"},
    "RH05":   {"typ": "H",   "x": 16150, "y": -9602,  "z": H,    "obw": "24V/RS485", "kan": "RPral/IO3 RS-485", "opis": "Szybki czujnik wilgoci RH+T przy wywiewie W-1.05 → HA: Wietrzenie rekuperatora (P-280)"},
    "MW3":    {"typ": "K",   "x": 16150, "y": -8760,  "z": H,    "obw": "SELV 24V",  "kan": "IO2.DI10+PWM1","opis": "Czujnik obecności mmWave sufit GK (automat dzień/noc + auto-off audio)"},
    "AU03":   {"typ": "T",   "x": 16980, "y": -10250, "z": H,    "obw": "AUDIO 1.14","kan": "Strefa 2",    "opis": "Głośnik sufitowy stereo-single IP65 z backboxem (AirPlay 2 / Spotify z telefonu)"},
    # Gniazda — ZERO pod umywalką, ZERO na płytce ryflowanej, ZERO na froncie Geberitu!
    "GN50a":  {"typ": "G",   "x": 15820, "y": -7740,  "z": 1150, "obw": "RPral-Q10", "kan": "stałe",       "opis": "2×2P+Z IP44 UKRYTE od spodu szafki lustrzanej — strona LEWA (strefa 3)"},
    "GN50b":  {"typ": "G",   "x": 17420, "y": -7740,  "z": 1150, "obw": "RPral-Q10", "kan": "stałe",       "opis": "2×2P+Z IP44 UKRYTE od spodu szafki lustrzanej — strona PRAWA (strefa 3)"},
    "GN89a":  {"typ": "G",   "x": 15880, "y": YN_G,   "z": 1350, "obw": "RPral-Q10", "kan": "stałe",       "opis": "1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej (po otwarciu drzwi) — strona LEWA"},
    "GN89b":  {"typ": "G",   "x": 17360, "y": YN_G,   "z": 1350, "obw": "RPral-Q10", "kan": "stałe",       "opis": "1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej (po otwarciu drzwi) — strona PRAWA"},
    "GN-WC":  {"typ": "G",   "x": 17515, "y": -9169,  "z": 760,  "obw": "RPral-Q10", "kan": "stałe",       "opis": "Dyskretne gniazdo 2P+Z + USB-C IP44 NA BOKU N przedścianki WC (h+76, niewidoczne z frontu, tuż za rogiem przy półeczce tel. uchwytu papieru!)"},
    "GN90":   {"typ": "G",   "x": 17430, "y": -9320,  "z": 400,  "obw": "RPral-Q10", "kan": "stałe",       "opis": "Rezerwa IP44 pod deskę myjącą (ukryta w przedściance WC)"},
    "W1":     {"typ": "G",   "x": 16620, "y": YN_G,   "z": 1850, "obw": "RPral-Q03", "kan": "IO2.DO10",    "opis": "Mata antyparowa za lustrem (długie naciśnięcie KL5 k2 — 30 min)"},
    "KT05":   {"typ": "T",   "x": XE,    "y": -8750,  "z": 1150, "obw": "SATEL",     "kan": "Z05",         "opis": "Kontaktron okna O3-1.05"},
    "ZA02":   {"typ": "T",   "x": 16900, "y": -8060,  "z": 0,    "obw": "SATEL",     "kan": "Z35",         "opis": "Czujnik zalania pod szafką → sprzętowe zamknięcie W7"},
    "TP02":   {"typ": "H",   "x": 16340, "y": -9450,  "z": 0,    "obw": "LS02.Z2",   "kan": "TS05.FS",     "opis": "Czujnik podłogowy NTC w rurce Ø16 (CO02.05)"},
}

WENT = {
    "id": "W-1.05",
    "x": 16150, "y": -9602, "z": H,
    "strumien": 60,
    "kanal": "2 × ComfoTube Flat 51 (138 × 51) nad stropem, przejście Ø150 do zaworu w suficie GK",
    "opis": "Wywiew W-1.05 60 m³/h (BOOST auto z RH05) przed wejściem do kabiny",
}

CO_PODLOGOWE = {
    "id": "CO02.05",
    "rozstaw": 100,
    "pow_m2": 5.75,
    "dl_m": 64.0,
    "q_w": 430,
    "strefa_rect": (15725, -10870, 17180, -7740),
}


def sprawdz_kolizje_sufit():
    oprawy = ["Ł1a", "Ł1b", "Ł1c", "Ł6"]
    ble = []
    for oid in oprawy:
        ox, oy = PUNKTY_EL[oid]["x"], PUNKTY_EL[oid]["y"]
        d_w = math.hypot(ox - WENT["x"], oy - WENT["y"])
        d_m = math.hypot(ox - PUNKTY_EL["MW3"]["x"], oy - PUNKTY_EL["MW3"]["y"])
        if d_w < 400:
            ble.append(f"{oid} za blisko W-1.05: {d_w:.0f} mm (<400)")
        if d_m < 500:
            ble.append(f"{oid} za blisko MW3: {d_m:.0f} mm (<500)")
    return ble


if __name__ == "__main__":
    bledy = sprawdz_kolizje_sufit()
    print(f"1.05 W5: Radaway 3-cz. ({KABINA['x_stalaW1']-KABINA['x_stalaW0']}+{KABINA['x_drzwi1']-KABINA['x_drzwi0']}+{KABINA['x_stala1']-KABINA['x_stala0']} mm), luz od ręczników = 200 mm, BEZ stojaka WC!")
    print(f"Kontrola sufitu: {'OK (0 kolizji)' if not bledy else bledy}")
