# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek i instalacji dla Łazienki rodziców 1.05 — WERSJA 3 (SSOT).

Korzystają z niego jednocześnie:
  - render_lazienka.py  (fotorealistyczne wizualizacje 3D Cycles GPU),
  - cad_lazienka.py     (rysunki wykonawcze 1:20 A2: F-1.05_01, F-1.05_02, IE-1.05, IS-1.05).

Decyzje inwestora wdrożone w W3 (2026-12-19):
  1. REZYGNACJA z ogrzewania ściennego CO02.06 — WYŁĄCZNIE ogrzewanie podłogowe CO02.05 (ślimak T=100 na całej
     posadzce ~5,75 m², w tym pod podwieszaną szafką i w kabinie → Q ≈ 430 W > 300 W zapotrzebowania 1.05!).
     Brak stref zakazu wiercenia na ścianie zachodniej SW15.
  2. Szuflady pod umywalką z blendami bocznymi 40 mm po obu stronach (szer. frontów 2×95,5 cm, ZERO kolizji ze
     ścianami) + haczyki na ręczniki do rąk przeniesione WYŻEJ nad blat (h=+122 cm, dół ręcznika +90 cm > +85 cm
     blatu — ZERO kolizji z wysuwanymi szufladami!).
  3. Gniazda umywalkowe:
       - ZERO gniazd w szafce pod umywalką (GN9 usunięte!),
       - ZERO gniazd na ścianie pod szafką lustrzaną,
       - Pod szafką lustrzaną od spodu: po 2×2P+Z IP44 z każdej strony (GN50a, GN50b),
       - Wewnątrz szafki lustrzanej (po otwarciu drzwi): po 1×2P+Z IP44 z każdej strony (GN89a, GN89b).
  4. Nowe gniazdko przy sedesie na ładowarkę do telefonu: GN-WC (2P+Z + USB-C IP44 z klapką, strefa 3,
     na przedściance E po lewej stronie miski na h=+105 cm w osi przycisku Geberit, tuż pod otwartą półką
     odkładczą +120..+136 cm pod szafką nadstelażową!).
"""
import math

# ====================================================================== 1. Geometria pokoju (mm, układ budynku)
XW, XE = 15615, 17625      # światło w tynku: szerokość 2010 mm (w płytkach 10 mm: 15625..17615 = 1990 mm)
YS, YN = -10984, -7624     # światło w tynku: długość 3360 mm (w płytkach 10 mm: -10974..-7634 = 3340 mm)
H_STROP = 2800             # spód stropu żelbetowego
H = 2660                   # sufit podwieszany GK H2 (pustka 140 mm na LED, wentylację i audio!)
T_PL = 10                  # grubość płytki + kleju (mm)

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

# ====================================================================== 2. Przedścianka instalacyjna E (prysznic + WC)
ZAB_E = {
    "x0": 17425, "x1": XE,          # grubość 200 mm (lico płytek x = 17415)
    "x_lico": 17415,
    "y0": YS, "y1": -9169,
    "y_split": -9884,
    "z_prysznic": H,
    "z_wc_polka": 1200,             # półka odkładcza (na telefon przy GN-WC!)
    "z_szafka0": 1360,              # otwarta nisza/półka 16 cm (+120..+136) pod szafką dębową!
    "z_szafka1": H - 15,            # szafka dębowa dociągnięta pod sufit GK (2645 mm)
}

# ====================================================================== 3. Kabina Radaway Essenza Pro DWJ (stal szczotkowana!)
KABINA = {
    "id": "L02",
    "model": "Radaway Essenza Pro DWJ 179×200 (stal szczotkowana, szkło 8 mm)",
    "x0": XW_G, "x1": ZAB_E["x_lico"],
    "y0": YS_G, "y1": -9884,
    "z0": 0, "z1": 2000,
    "y_szklo": -9884,
    "x_zawias": 16425,
    "x_stala0": 16425, "x_stala1": ZAB_E["x_lico"],
    "x_drzwi0": XW_G, "x_drzwi1": 16425,
    "odplyw": {
        "x0": 17290, "x1": 17350, "y0": -10834, "y1": -10034,
        "spadek": "1,5% w kier. E (Δh ≈ 25 mm)",
    },
    "deszczownica": {"x": 16850, "y": -10430, "z": 2160, "r": 150},
    "bateria": {"x": ZAB_E["x_lico"], "y": -10430, "z": 1150},
    "sluchawka": {"x": ZAB_E["x_lico"], "y": -10160, "z0": 950, "z1": 1620},
    "wneka": {
        "x0": XW_G, "x1": ZAB_E["x_lico"],  # OD ŚCIANY DO ŚCIANY (1790 mm!)
        "y0": -11084, "y1": YS_G,
        "z0": 1150, "z1": 1470,
        "led_z": 1462,
    },
    "sufit_nisza": {
        "szer_szczeliny": 95,
        "z_sufit": H,
        "z_wnetrze": H + 110,
        "y_start": -9920,
    },
}

# ====================================================================== 4. Strefa WC + Bidetta + gniazdo ładowarki GN-WC
WC = {
    "id": "L04",
    "model": "Geberit Acanto rimless (gładka ceramika) + Duofix Sigma 112",
    "x_sciana": ZAB_E["x_lico"],
    "x_front": ZAB_E["x_lico"] - 530,   # 16885 (126 cm wolnej przestrzeni przed WC)
    "y_os": -9525,
    "szer": 360,
    "z_siedzisko": 415,
    "przycisk_z": 1050,
    "bidetta": {"x": ZAB_E["x_lico"], "y": -9760, "z": 680},
    "papier": {"x": ZAB_E["x_lico"], "y": -9275, "z": 680},
}

# ====================================================================== 5. Zabudowa umywalkowa 199 cm (Corian ZATW. + blendy 40 mm!)
UMYWALKA = {
    "id": "L01",
    "blenda_w": 40,                     # 40 mm dębowa blenda dystansowa po obu stronach szuflad (ZERO kolizji!)
    "x0": XW_G + 40, "x1": XE_G - 40,   # 15665..17575 = 1910 mm (2 kolumny szuflad po 955 mm + 2×40 mm blendy = 1990 mm!)
    "y0": -8154, "y1": YN_G,            # gł. 520 mm
    "z0": 250, "z1": 850,
    "blat_gr": 26,                      # Corian Glacier White ZATWIERDZONY (na pełne 1990 mm od ściany do ściany)
    "osie_x": (16170, 17070),
    "misa_w": 520, "misa_d": 340, "misa_h": 125,
    "szuflady_kol": 2,
    "szuflady_rz": 2,
    "lustro": {
        "x0": 15640, "x1": 17600,       # 1960 mm — 3 gładkie tafle lustrzane (ZERO LED na szkle!)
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
    # 4 haczyki na ręczniki kąpielowe (BRAK ogrzewania ściennego CO02.06 → pełna swoboda montażu!)
    "y0": -9845, "y1": -9485,
    "z_listwa": 1680,
    "haczyki_y": (-9800, -9705, -9610, -9515),
    # Ręczniki do rąk przeniesione WYŻEJ nad blat (h=+122 cm, dół ręcznika +90 cm > +85 cm blatu = ZERO kolizji z szufladami!)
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

# ====================================================================== 8. Punkty instalacyjne 1.05 (W3 — SSOT)
PUNKTY_EL = {
    # Oświetlenie (sufit GK H2 h=2660)
    "Ł1a":    {"typ": "L",   "x": 16170, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP44 36° (oś umywalki W)"},
    "Ł1b":    {"typ": "L",   "x": 17070, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP44 36° (oś umywalki E)"},
    "Ł1c":    {"typ": "L",   "x": 16550, "y": -9150,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP44 60° (strefa centralna)"},
    "Ł6":     {"typ": "L",   "x": 16170, "y": -10430, "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",    "opis": "Oprawa wpuszczana GK IP65 24V SELV 60° (kabina W)"},
    "Ł2d":    {"typ": "LED", "x": 16620, "y": -7755,  "z": 1150, "obw": "RPral-Q02", "kan": "PWM1.CH4",    "opis": "LED 3000K CRI≥95 POD szafką lustrzaną 196 cm"},
    "Ł2g":    {"typ": "LED", "x": 16620, "y": -7720,  "z": H,    "obw": "RPral-Q02", "kan": "PWM1.CH4",    "opis": "LED 3000K w niszy sufitu GK NAD szafką lustrzaną"},
    "Ł3":     {"typ": "LED", "x": 16620, "y": -8120,  "z": 250,  "obw": "RPral-Q02", "kan": "PWM1.CH1-2",  "opis": "LED nocny CCT pod szafką umywalkową 196 cm IP65"},
    "Ł6-LED": {"typ": "LED", "x": 16520, "y": -10900, "z": H,    "obw": "RPral-Q02", "kan": "PWM1.CH3",    "opis": "LED 2700K: pływający sufit GK w kabinie (W+S+E) + wnęka SW14 179 cm IP67 (24V SELV)"},
    # Sterowanie i czujniki (BEZ PN1! KL5 + KL5-ROL, RH05 auto-BOOST, AU03 IP65)
    "KL5":    {"typ": "K",   "x": XW_G,  "y": -9370,  "z": 1050, "obw": "SELV 24V",  "kan": "IO2.DI01-04", "opis": "Przycisk 4-klaw.: k1 Dzień, k2 Relaks (+dł. mata W1), k3 Noc LED, k4 Audio/BOOST"},
    "KL5-ROL":{"typ": "K",   "x": XW_G,  "y": -9370,  "z": 1121, "obw": "SELV 24V",  "kan": "IO2.DI05-06", "opis": "Przycisk 2-klaw. (góra/dół w 1 ramce z KL5): roleta okna O3-1.05"},
    "TS05":   {"typ": "H",   "x": XW_G,  "y": -8235,  "z": 1480, "obw": "24V LS02",  "kan": "LS02.Z2",     "opis": "Czujnik temp. podtynkowy na pasie W między umywalką a D-1.05"},
    "RH05":   {"typ": "H",   "x": 16150, "y": -9480,  "z": H,    "obw": "24V/RS485", "kan": "MODBUS/Q600", "opis": "Szybki czujnik wilgoci RH+T przy wywiewie W-1.05 → auto-BOOST rekuperacji"},
    "MW3":    {"typ": "K",   "x": 16150, "y": -8760,  "z": H,    "obw": "SELV 24V",  "kan": "IO2.DI10+PWM1","opis": "Czujnik obecności mmWave sufit GK (automat dzień/noc + auto-off audio)"},
    "AU03":   {"typ": "T",   "x": 16980, "y": -10250, "z": H,    "obw": "AUDIO 1.14","kan": "Strefa 2",    "opis": "Głośnik sufitowy stereo-single IP65 z backboxem (AirPlay 2 / Spotify z telefonu)"},
    # Gniazda — ZERO w szafce pod umywalką (GN9 usunięte!) + ZERO na ścianie pod lustrem!
    "GN50a":  {"typ": "G",   "x": 15820, "y": -7740,  "z": 1150, "obw": "RPral-Q10", "kan": "stałe",       "opis": "2×2P+Z IP44 UKRYTE od spodu szafki lustrzanej — strona LEWA (strefa 3)"},
    "GN50b":  {"typ": "G",   "x": 17420, "y": -7740,  "z": 1150, "obw": "RPral-Q10", "kan": "stałe",       "opis": "2×2P+Z IP44 UKRYTE od spodu szafki lustrzanej — strona PRAWA (strefa 3)"},
    "GN89a":  {"typ": "G",   "x": 15880, "y": YN_G,   "z": 1350, "obw": "RPral-Q10", "kan": "stałe",       "opis": "1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej (po otwarciu drzwi) — strona LEWA"},
    "GN89b":  {"typ": "G",   "x": 17360, "y": YN_G,   "z": 1350, "obw": "RPral-Q10", "kan": "stałe",       "opis": "1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej (po otwarciu drzwi) — strona PRAWA"},
    "GN-WC":  {"typ": "G",   "x": ZAB_E["x_lico"], "y": -9265, "z": 1050, "obw": "RPral-Q10", "kan": "stałe", "opis": "Gniazdo 2P+Z + USB-C IP44 z klapką przy sedesie (ładowarka tel., pod półką +120, strefa 3)"},
    "GN90":   {"typ": "G",   "x": 17430, "y": -9320,  "z": 400,  "obw": "RPral-Q10", "kan": "stałe",       "opis": "Rezerwa IP44 pod deskę myjącą (ukryta w przedściance WC)"},
    "W1":     {"typ": "G",   "x": 16620, "y": YN_G,   "z": 1850, "obw": "RPral-Q03", "kan": "IO2.DO10",    "opis": "Mata antyparowa za lustrem (długie naciśnięcie KL5 k2 — 30 min)"},
    # Bezpieczeństwo i czujniki
    "KT05":   {"typ": "T",   "x": XE,    "y": -8750,  "z": 1150, "obw": "SATEL",     "kan": "Z05",         "opis": "Kontaktron okna O3-1.05"},
    "ZA02":   {"typ": "T",   "x": 16900, "y": -8060,  "z": 0,    "obw": "SATEL",     "kan": "Z35",         "opis": "Czujnik zalania pod szafką → sprzętowe zamknięcie W7"},
    "TP02":   {"typ": "H",   "x": 16340, "y": -9450,  "z": 0,    "obw": "LS02.Z2",   "kan": "TS05.FS",     "opis": "Czujnik podłogowy NTC w rurce Ø16 (CO02.05)"},
}

WENT = {
    "id": "W-1.05",
    "x": 16150, "y": -9480, "z": H,
    "strumien": 60,
    "kanal": "2×51×132 w pustce sufitu GK (Zehnder ComfoTube Flat 51)",
    "opis": "Wywiew W-1.05 60 m³/h (BOOST auto z RH05) przed wejściem do kabiny",
}

# ====================================================================== 9. Ogrzewanie: WYŁĄCZNIE PODŁOGOWE CO02.05 (BRAK ściennego!)
CO_PODLOGOWE = {
    "id": "CO02.05",
    "rozstaw": 100,
    "pow_m2": 5.75,                     # pełna posadzka (również pod podwieszaną szafką h+25 i w kabinie do odpływu!)
    "dl_m": 64.0,
    "q_w": 430,                         # > 300 W zapotrzebowania projektowego 1.05 (z dużym zapasem!)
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
    print(f"1.05 W3: CO wyłącznie podłogowe ({CO_PODLOGOWE['pow_m2']} m2, {CO_PODLOGOWE['q_w']} W), blendy {UMYWALKA['blenda_w']} mm")
    print(f"Kontrola sufitu: {'OK (0 kolizji)' if not bledy else bledy}")
