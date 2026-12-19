# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek i instalacji dla Łazienki rodziców 1.05 — WERSJA 2 (SSOT).

Korzystają z niego jednocześnie:
  - render_lazienka.py  (fotorealistyczne wizualizacje 3D Cycles GPU),
  - cad_lazienka.py     (rysunki wykonawcze 1:20 A2: F-1.05_01, F-1.05_02, IE-1.05, IS-1.05).

Decyzje inwestora wdrożone w W2 (2026-12-19):
  1. Armatura, okucia, profile kabiny, przycisk WC, wieszaki: STAL SZCZOTKOWANA (PVD satin stainless steel).
  2. Miska WC: Geberit Acanto / ONE rimless — idealnie gładka ceramika (ZERO ryflowania).
  3. Podwieszany sufit GK H2 w 1.05 na h = 2660 mm (140 mm pustki na kanały, oprawy wpuszczane, backbox audio
     i klimatyczne wnęki LED: pływająca szczelina LED w suficie nad prysznicem + wnęka LED nad szafką lustrzaną).
  4. Wnęka prysznicowa w SW14 OD ŚCIANY DO ŚCIANY (pełne 1790 mm szerokości × 320 mm wys. × 110 mm gł., LED IP67).
  5. Kabina Radaway Essenza Pro DWJ (drzwi uchylne na zawiasach szkło-szkło na ściance stałej E 99 cm + drzwi W 80 cm
     otwierane na zewnątrz bez kolizji z ręcznikami, WC i drzwiami D-1.05; okucia stal szczotkowana).
  6. Blat Corian Glacier White ZATWIERDZONY (196×52 cm, 2 zintegrowane umywalki, 2×2 szuflady dąb F2).
  7. Szafka lustrzana 196×105 cm: czyste gładkie lustra (ZERO LED na szkle!), LED pod szafką (Ł2d) + LED w zabudowie
     sufitu nad szafką (Ł2g).
  8. Gniazda ukryte: ZERO gniazd na ścianie pod szafką! Pod szafką od spodu po 2 gniazda IP44 z każdej strony
     (GN50a, GN50b) + wewnątrz szafki po 1 gniaździe IP44 z każdej strony (GN89a, GN89b).
  9. Smart Home: rezygnacja z tabletu PN1 → elegancka ramka 2-krotna KL5 (4-klaw. sceny dzień/relaks/noc/audio-boost)
     + KL5-ROL (roleta O3-1.05 góra/dół); dodany szybki czujnik wilgoci RH05 przy wywiewie W-1.05 → automatyczny
     BOOST rekuperacji Zehnder Q600; głośnik sufitowy IP65 AU03 sterowany z telefonu (AirPlay 2 / Spotify Connect).
"""
import math

# ====================================================================== 1. Geometria pokoju (mm, układ budynku)
XW, XE = 15615, 17625      # światło w tynku: szerokość 2010 mm (w płytkach 10 mm: 15625..17615 = 1990 mm)
YS, YN = -10984, -7624     # światło w tynku: długość 3360 mm (w płytkach 10 mm: -10974..-7634 = 3340 mm)
H_STROP = 2800             # spód stropu żelbetowego
H = 2660                   # sufit podwieszany GK H2 (decyzja inwestora dla 1.05: pustka 140 mm na LED, went. i audio!)
T_PL = 10                  # grubość płytki + kleju (mm)

XW_G = XW + T_PL           # 15625 (lico gotowe płytek ściany W)
XE_G = XE - T_PL           # 17615 (lico gotowe płytek ściany E)
YS_G = YS + T_PL           # -10974 (lico gotowe płytek ściany S)
YN_G = YN - T_PL           # -7634 (lico gotowe płytek ściany N)

# Ściany konstrukcyjne / działowe (rdzeń muru wg budynek.yaml)
SCIANY_MUR = [
    ("SW12_N",  15480, -7609, 17880, -7369, "SILIKAT", 240),  # nośna N (do gabinetu 1.04)
    ("SW14_S",  15480, -11119, 17880, -10999, "SILIKAT", 120),  # działowa S (do garderoby 1.06, za nią G02)
    ("SW13_WN", 15480, -8329, 15600, -7609, "SILIKAT", 120),  # zach. nad drzwiami
    ("SW15_WS", 15480, -10999, 15600, -9249, "SILIKAT", 120),  # zach. pod drzwiami
    ("SZ_EN",   17640, -8329, 17880, -7609, "SILIKAT", 240),  # nośna zewn. E nad oknem
    ("SZ_ES",   17640, -10999, 17880, -9169, "SILIKAT", 240),  # nośna zewn. E pod oknem
]

# Otwory
DRZWI = {
    "id": "D-1.05",
    "y0": -9249, "y1": -8329,       # światło otworu 920 mm (skrzydło 80×205)
    "z0": 0, "z1": 2080,
    "x_mur0": 15480, "x_mur1": 15600,
    "kier": "W",                    # otwierane NA ZEWNĄTRZ na korytarz 1.02
    "zawias": (15495, -8384),
    "skrzydlo_w": 840,
}

OKNO = {
    "id": "O3-1.05",
    "y0": -9169, "y1": -8329,       # światło 840 mm
    "z0": 0, "z1": 2300,            # okno do posadzki!
    "z_mleczne": 1600,              # szkło mleczne od 0 do +1600 mm (prywatność)
    "x_mur0": 17640, "x_mur1": 17880,
    "opis": "O3-1.05 84×230 RU, szkło mleczne do +160 cm, Woodec Turner Oak, roleta/żaluzja na KL5-ROL",
}

# ====================================================================== 2. Przedścianka instalacyjna E (prysznic + WC)
ZAB_E = {
    "x0": 17425, "x1": XE,          # grubość 200 mm (lico płytek x = 17415)
    "x_lico": 17415,
    "y0": YS, "y1": -9169,          # długość 1815 mm
    "y_split": -9884,               # linia szkła kabiny
    "z_prysznic": H,                # do sufitu podwieszanego 2660 mm (w niszy LED do 2760)
    "z_wc_polka": 1200,             # półka nad Geberit Duofix Sigma 112
    "z_szafka0": 1220,              # zlicowana szafka dębowa nadstelażowa (gł. 200 mm)
    "z_szafka1": H - 15,            # dociągnięta pod sam sufit podwieszany (2645 mm — czysta bryła!)
}

# ====================================================================== 3. Kabina Radaway Essenza Pro DWJ (drzwi uchylne, stal szczotkowana!)
KABINA = {
    "id": "L02",
    "model": "Radaway Essenza Pro DWJ 179×200 (stal szczotkowana, szkło 8 mm)",
    "x0": XW_G, "x1": ZAB_E["x_lico"],  # 15625..17415 = 1790 mm netto (1810 mm w tynku)
    "y0": YS_G, "y1": -9884,            # -10974..-9884 = 1090 mm netto (1100 mm w tynku)
    "z0": 0, "z1": 2000,                # wysokość katalogowa Radaway Essenza Pro = 2000 mm
    "y_szklo": -9884,
    # Ścianka stała po stronie E (990 mm — chroni strefę WC) + drzwi uchylne po stronie W (800 mm, zawias szkło-szkło przy x=16425!)
    "x_zawias": 16425,
    "x_stala0": 16425, "x_stala1": ZAB_E["x_lico"],  # 990 mm stała tafla E
    "x_drzwi0": XW_G, "x_drzwi1": 16425,             # 800 mm drzwi uchylne na zewnątrz (otwierane od W w stronę środka: 0 kolizji z ręcznikami i WC!)
    "odplyw": {
        "x0": 17290, "x1": 17350, "y0": -10834, "y1": -10034,  # Viega Advantix Vario 800 stal szczotkowana
        "spadek": "1,5% w kier. E (Δh ≈ 25 mm)",
    },
    "deszczownica": {"x": 16850, "y": -10430, "z": 2160, "r": 150},
    "bateria": {"x": ZAB_E["x_lico"], "y": -10430, "z": 1150},
    "sluchawka": {"x": ZAB_E["x_lico"], "y": -10160, "z0": 950, "z1": 1620},
    # WNĘKA KOSMETYCZNA OD ŚCIANY DO ŚCIANY w SW14 (pełne 1790 mm szerokości!)
    "wneka": {
        "x0": XW_G, "x1": ZAB_E["x_lico"],  # 15625..17415 = 1790 mm (OD ŚCIANY DO ŚCIANY!)
        "y0": -11084, "y1": YS_G,           # głębokość 110 mm (w murze SW14 + płyta wedi 20 mm od str. 1.06)
        "z0": 1150, "z1": 1470,             # wys. 320 mm w świetle
        "led_z": 1462,                      # profil LED 24V IP67 177 cm na całej szerokości
    },
    # Klimatyczne oświetlenie LED w suficie podwieszanym nad prysznicem:
    # Cofnięty "pływający" sufit GK H2 nad prysznicem — obwodowa szczelina świetlna 90 mm przy ścianach W, S i E (pośrednie światło 2700K!)
    "sufit_nisza": {
        "szer_szczeliny": 95,               # szczelina 95 mm przy ścianach S, W i E wewnątrz kabiny
        "z_sufit": H,                       # 2660 mm (spód płyty GK)
        "z_wnetrze": H + 110,               # 2770 mm (głębokość cofniętej niszy GK)
        "y_start": -9920,                   # zaczyna się nad kabiną (tuż za linią szkła)
    },
}

# ====================================================================== 4. Strefa WC + Bidetta (Geberit Acanto — gładka ceramika!)
WC = {
    "id": "L04",
    "model": "Geberit Acanto rimless (gładka ceramika, bez ryflowania) + stelaż Duofix Sigma 112",
    "x_sciana": ZAB_E["x_lico"],        # 17415
    "x_front": ZAB_E["x_lico"] - 530,   # 16885 (Geberit Acanto gł. 530 mm — jeszcze więcej miejsca przed WC: 126 cm!)
    "y_os": -9525,                      # środek między szkłem -9884 a oknem -9169 (po 358 mm!)
    "szer": 360,
    "z_siedzisko": 415,
    "przycisk_z": 1050,
    "bidetta": {"x": ZAB_E["x_lico"], "y": -9760, "z": 680},
    "papier": {"x": ZAB_E["x_lico"], "y": -9275, "z": 680},  # minimalistyczny uchwyt ze stali szczotkowanej
}

# ====================================================================== 5. Zabudowa umywalkowa 196 cm (Corian ZATWIERDZONY!)
UMYWALKA = {
    "id": "L01",
    "x0": 15640, "x1": 17600,           # 1960 mm (+ 2×15 mm blenda boczna do 1990 mm w płytkach)
    "y0": -8154, "y1": YN_G,            # głębokość 520 mm (do otworu D-1.05 i O3-1.05 zostaje po 175 mm!)
    "z0": 250, "z1": 850,               # podwieszana 25 cm nad podłogą (LED nocny Ł3 pod spodem!)
    "blat_gr": 26,                      # Corian Glacier White ZATWIERDZONY
    "osie_x": (16170, 17070),           # rozstaw 900 mm (zgodny z U1A/U1B i Ł1a/Ł1b!)
    "misa_w": 520, "misa_d": 340, "misa_h": 125,  # wolne blaty: L=270 mm, Ś=380 mm, P=270 mm
    "szuflady_kol": 2,                  # 2 kolumny × 980 mm × 2 pełne szuflady (dąb F2)
    "szuflady_rz": 2,
    "lustro": {
        "x0": 15640, "x1": 17600,       # 1960 mm — CZYSTE gładkie 3 tafle lustrzane (ZERO LED na lustrze!)
        "y0": YN_G - 155, "y1": YN_G,   # gł. 155 mm (mieści ukryte gniazda pod spodem i w środku!)
        "z0": 1150, "z1": 2200,         # h = 1050 mm
        # LED pod szafką lustrzaną (Ł2d) + LED w zabudowie sufitu nad szafką (Ł2g)!
        "led_dol_y": YN_G - 120,
        "led_sufit_y0": YN_G - 155, "led_sufit_y1": YN_G,
    },
}

# ====================================================================== 6. Strefa wieszaków (L05) — rozszerzona po rezygnacji z tabletu PN1!
WIESZAKI = {
    "id": "L05",
    "x": XW_G,
    # Po usunięciu PN1 mamy 4 przestronne haczyki na ręczniki kąpielowe (y = -9845..-9485 = 360 mm) nad CO02.06!
    "y0": -9845, "y1": -9485,
    "z_listwa": 1680,                   # +168 cm (13 cm nad górną rurką pętli ściennej CO02.06 na +155 cm!)
    "haczyki_y": (-9800, -9705, -9610, -9515),
    # 2 haczyki na ręczniki do rąk po obu stronach umywalki
    "recznik_rece_W": (XW_G, -8235, 960),
    "recznik_rece_E": (XE_G, -8235, 960),
}

# ====================================================================== 7. Układ płytek 120×60 cm (P5, fuga 2 mm)
PLYTKI = {
    "modul_l": 1200, "modul_s": 600, "fuga": 2,
    "pos_x_fugi": [16815],
    "pos_y_fugi": [-10374, -9774, -9174, -8574, -7974],
    "sciana_z_fugi": [600, 1200, 1800, 2400],
}

# ====================================================================== 8. Punkty instalacyjne 1.05 (W2 — SSOT)
PUNKTY_EL = {
    # Oświetlenie w suficie podwieszanym GK H2 (h=2660) i zabudowach
    "Ł1a":    {"typ": "L",   "x": 16170, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",   "opis": "Oprawa wpuszczana GK IP44 36° (oś umywalki W)"},
    "Ł1b":    {"typ": "L",   "x": 17070, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",   "opis": "Oprawa wpuszczana GK IP44 36° (oś umywalki E)"},
    "Ł1c":    {"typ": "L",   "x": 16550, "y": -9150,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",   "opis": "Oprawa wpuszczana GK IP44 60° (strefa centralna)"},
    "Ł6":     {"typ": "L",   "x": 16170, "y": -10430, "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",   "opis": "Oprawa wpuszczana GK IP65 24V SELV 60° (kabina W)"},
    "Ł2d":    {"typ": "LED", "x": 16620, "y": -7755,  "z": 1150, "obw": "RPral-Q02", "kan": "PWM1.CH4",   "opis": "LED 3000K CRI≥95 POD szafką lustrzaną 196 cm (blat)"},
    "Ł2g":    {"typ": "LED", "x": 16620, "y": -7720,  "z": H,    "obw": "RPral-Q02", "kan": "PWM1.CH4",   "opis": "LED 3000K w niszy sufitu GK NAD szafką lustrzaną 196 cm"},
    "Ł3":     {"typ": "LED", "x": 16620, "y": -8120,  "z": 250,  "obw": "RPral-Q02", "kan": "PWM1.CH1-2", "opis": "LED nocny CCT pod szafką umywalkową 196 cm IP65"},
    "Ł6-LED": {"typ": "LED", "x": 16520, "y": -10900, "z": H,    "obw": "RPral-Q02", "kan": "PWM1.CH3",   "opis": "Klimatyczny LED 2700K: pływający sufit GK w kabinie (W+S+E) + wnęka SW14 179 cm IP67 (24V SELV)"},
    # Sterowanie i czujniki (BEZ tabletu PN1! Elegancka 2-krotna ramka KL5 + KL5-ROL, czujnik wilgoci RH05!)
    "KL5":    {"typ": "K",   "x": XW_G,  "y": -9370,  "z": 1050, "obw": "SELV 24V",  "kan": "IO2.DI01-04", "opis": "Przycisk 4-klaw.: k1 Dzień, k2 Relaks (+dł. mata W1), k3 Noc LED, k4 Audio/BOOST"},
    "KL5-ROL":{"typ": "K",   "x": XW_G,  "y": -9370,  "z": 1121, "obw": "SELV 24V",  "kan": "IO2.DI05-06", "opis": "Przycisk 2-klaw. (góra/dół w 1 ramce z KL5): roleta/żaluzja okna O3-1.05"},
    "TS05":   {"typ": "H",   "x": XW_G,  "y": -8235,  "z": 1480, "obw": "24V LS02",  "kan": "LS02.Z2",    "opis": "Czujnik temp. podtynkowy na pasie W między umywalką a D-1.05"},
    "RH05":   {"typ": "H",   "x": 16150, "y": -9480,  "z": H,    "obw": "24V/RS485", "kan": "MODBUS/Q600","opis": "Szybki czujnik wilgoci RH+T przy wywiewie W-1.05 → automatyczny BOOST rekuperacji!"},
    "MW3":    {"typ": "K",   "x": 16150, "y": -8760,  "z": H,    "obw": "SELV 24V",  "kan": "IO2.DI10+PWM1", "opis": "Czujnik obecności mmWave sufit GK (automat dzień/noc + auto-off audio)"},
    "AU03":   {"typ": "T",   "x": 16980, "y": -10250, "z": H,    "obw": "AUDIO 1.14","kan": "Strefa 2",   "opis": "Głośnik sufitowy stereo-single IP65 z backboxem (AirPlay 2 / Spotify z telefonu)"},
    # Gniazda UKRYTE (ZERO widocznych gniazd na ścianie pod szafką!)
    "GN50a":  {"typ": "G",   "x": 15820, "y": -7740,  "z": 1150, "obw": "RPral-Q10", "kan": "stałe",      "opis": "2×2P+Z IP44 UKRYTE pod spodem szafki lustrzanej — strona LEWA (strefa 3)"},
    "GN50b":  {"typ": "G",   "x": 17420, "y": -7740,  "z": 1150, "obw": "RPral-Q10", "kan": "stałe",      "opis": "2×2P+Z IP44 UKRYTE pod spodem szafki lustrzanej — strona PRAWA (strefa 3)"},
    "GN89a":  {"typ": "G",   "x": 15880, "y": YN_G,   "z": 1350, "obw": "RPral-Q10", "kan": "stałe",      "opis": "1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej — strona LEWA (szczoteczka/golarka)"},
    "GN89b":  {"typ": "G",   "x": 17360, "y": YN_G,   "z": 1350, "obw": "RPral-Q10", "kan": "stałe",      "opis": "1×2P+Z IP44 WEWNĄTRZ szafki lustrzanej — strona PRAWA (szczoteczka/golarka)"},
    "GN9":    {"typ": "G",   "x": 15880, "y": YN_G,   "z": 500,  "obw": "RPral-Q10", "kan": "stałe",      "opis": "2×2P+Z IP44 wewnątrz szafki podumywalkowej"},
    "GN90":   {"typ": "G",   "x": 17430, "y": -9320,  "z": 400,  "obw": "RPral-Q10", "kan": "stałe",      "opis": "Rezerwa IP44 pod deskę myjącą w przedściance WC"},
    "W1":     {"typ": "G",   "x": 16620, "y": YN_G,   "z": 1850, "obw": "RPral-Q03", "kan": "IO2.DO10",   "opis": "Mata antyparowa za lustrem (długie naciśnięcie KL5 k2 — 30 min)"},
    # Bezpieczeństwo i czujniki
    "KT05":   {"typ": "T",   "x": XE,    "y": -8750,  "z": 1150, "obw": "SATEL",     "kan": "Z05",        "opis": "Kontaktron okna O3-1.05"},
    "ZA02":   {"typ": "T",   "x": 16900, "y": -8060,  "z": 0,    "obw": "SATEL",     "kan": "Z35",        "opis": "Czujnik zalania pod szafką → sprzętowe zamknięcie W7"},
    "TP02":   {"typ": "H",   "x": 16340, "y": -9450,  "z": 0,    "obw": "LS02.Z2",   "kan": "TS05.FS",    "opis": "Czujnik podłogowy NTC w rurce Ø16"},
}

WENT = {
    "id": "W-1.05",
    "x": 16150, "y": -9480, "z": H,
    "strumien": 60,                     # m3/h nom. (BOOST do 100 m3/h sterowany przez RH05!)
    "kanal": "2×51×132 w pustce sufitu GK (Zehnder ComfoTube Flat 51)",
    "opis": "Wywiew W-1.05 60 m³/h (BOOST auto z RH05) przed wejściem do kabiny",
}

# ====================================================================== 9. Ogrzewanie ścienne CO02.06 (mapa bezpiecznego wiercenia)
CO_SCIANA = {
    "id": "CO02.06",
    "rozstaw": 100,
    "strefy_zakazu": [
        (-10930, -9930, 300, 2000, "Strefa A (wewnątrz kabiny W, 1,70 m²) — ZAKAZ WIERCENIA"),
        (-9850, -9480, 300, 1550, "Strefa B (suszenie ręczników, 0,46 m²) — ZAKAZ WIERCENIA"),
    ],
    "strefa_bezpieczna": (-9850, -9480, 1600, 2050, "BEZPIECZNE WIERCENIE: listwa 4 haczyków h=+168 cm"),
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
    print(f"1.05 W2: {(XE-XW)/1000:.3f} × {(YN-YS)/1000:.3f} m, sufit GK h={H} mm")
    print(f"Wnęka SW14 od ściany do ściany: {KABINA['wneka']['x1']-KABINA['wneka']['x0']} × {KABINA['wneka']['z1']-KABINA['wneka']['z0']} mm")
    print(f"Kabina Radaway drzwi uchylne: stała {KABINA['x_stala1']-KABINA['x_stala0']} + drzwi {KABINA['x_drzwi1']-KABINA['x_drzwi0']} mm")
    print(f"Kontrola sufitu: {'OK (0 kolizji)' if not bledy else bledy}")
