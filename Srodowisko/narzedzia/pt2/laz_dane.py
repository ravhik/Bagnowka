# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek i instalacji dla Łazienki rodziców 1.05 (SSOT).

Korzystają z niego jednocześnie:
  - render_lazienka.py  (fotorealistyczne wizualizacje 3D Cycles GPU),
  - cad_lazienka.py     (rysunki wykonawcze 1:20 A2: F-1.05_01, F-1.05_02, IE-1.05, IS-1.05).

Źródła:
  - 01_Baza_Domu/budynek.yaml (PW konstrukcji — ostateczne wymiary murowane i otwory),
  - 00_Wejscie/Projekt funkcjonalny/00_Bagnówka (1).pdf (kabina 180×110 na całą szerokość ściany S),
  - 00_Wejscie/Projekt funkcjonalny/09.11.2026_Podsumowanie_spotkania_decyzje_inwestorow.docx.pdf:
      * kabina prysznicowa zamknięta (NIE walk-in),
      * długa podświetlana wnęka kosmetyczna na bocznej ścianie SW14 + spójny LED w suficie (profil wtynkowy 10 mm, bez sufitu podwieszanego),
      * usunięty słupek przy umywalce, blat po obu stronach 2 umywalek Corian (196 cm od ściany do ściany),
      * 2×2 szuflady pod umywalką (bez otwartych półek),
      * strefa wieszaków na ścianie zachodniej skoordynowana z pętlą ścienną CO02.06,
      * oświetlenie główne + nocne LED (Ł3 pod szafką + delikatna poświata wnęki).
"""
import math

# ====================================================================== 1. Geometria pokoju (mm, układ budynku)
XW, XE = 15615, 17625      # światło w tynku: szerokość 2010 mm (w płytkach 10 mm: 15625..17615 = 1990 mm)
YS, YN = -10984, -7624     # światło w tynku: długość 3360 mm (w płytkach 10 mm: -10974..-7634 = 3340 mm)
H = 2800                   # brak sufitu podwieszanego!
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
    "opis": "O3-1.05 84×230 RU, szkło mleczne do +160 cm, Woodec Turner Oak",
}

# ====================================================================== 2. Przedścianka instalacyjna E (prysznic + WC)
# Ciągła przedścianka gł. 200 mm od SW14 do ościeża O3-1.05 (ZERO kucia ściany nośnej SZ!)
ZAB_E = {
    "x0": 17425, "x1": XE,          # grubość 200 mm (lico płytek x = 17415)
    "x_lico": 17415,
    "y0": YS, "y1": -9169,          # długość 1815 mm
    "y_split": -9884,               # linia szkła kabiny
    "z_prysznic": H,                # pełna wysokość w kabinie (iBox + Raindance)
    "z_wc_polka": 1200,             # półka nad Geberit Duofix Sigma 112
    "z_szafka0": 1220,              # wisząca/zlicowana szafka nadstelażowa dąb (gł. 200 mm)
    "z_szafka1": 2650,
}

# ====================================================================== 3. Kabina prysznicowa zamknięta 181×110 (L02)
KABINA = {
    "id": "L02",
    "x0": XW_G, "x1": ZAB_E["x_lico"],  # 15625..17415 = 1790 mm netto w płytkach (1810 mm w tynku)
    "y0": YS_G, "y1": -9884,            # -10974..-9884 = 1090 mm netto (1100 mm w tynku)
    "z0": 0, "z1": 2050,                # szkło hartowane 8 mm h=2050 mm
    "y_szklo": -9884,
    "x_stala0": 16490, "x_stala1": ZAB_E["x_lico"],  # stała tafla E: 925 mm (chroni strefę WC)
    "x_drzwi0": XW_G, "x_drzwi1": 16520,             # drzwi przesuwne W: 895 mm (zakład 30 mm, wejście ~795 mm!)
    "odplyw": {
        "x0": 17290, "x1": 17350, "y0": -10834, "y1": -10034,  # Viega Advantix Vario 800 mm
        "spadek": "1,5% w kier. E (Δh ≈ 25 mm)",
    },
    "deszczownica": {"x": 16850, "y": -10430, "z": 2160, "r": 150},
    "bateria": {"x": ZAB_E["x_lico"], "y": -10430, "z": 1150},
    "sluchawka": {"x": ZAB_E["x_lico"], "y": -10160, "z0": 950, "z1": 1620},
    # Długa podświetlana wnęka kosmetyczna w ścianie działowej SW14 (od boku, z nadprożem murowanym!)
    "wneka": {
        "x0": 15920, "x1": 17120,       # 1200 mm szerokości!
        "y0": -11084, "y1": YS_G,       # głębokość 110 mm (w murze SW14 + płyta wedi 20 mm od str. 1.06)
        "z0": 1150, "z1": 1470,         # wys. 320 mm w świetle (wysokie szampony)
        "led_z": 1462,                  # profil IP67 w górnej krawędzi wnęki
    },
    # Spójna linia LED w suficie (profil wtynkowy 10 mm Klus GIZA, BEZ sufitu podwieszanego!)
    "led_sufit": {
        "x0": 15820, "x1": 17220,       # 1400 mm, równolegle do wnęki SW14
        "y0": -10720, "y1": -10690,     # 260 mm od ściany S — efekt mycia światłem ściany płytkowej!
        "z0": H - 10, "z1": H,
    },
}

# ====================================================================== 4. Strefa WC + Bidetta (L03, L04)
WC = {
    "id": "L04",
    "x_sciana": ZAB_E["x_lico"],        # 17415
    "x_front": ZAB_E["x_lico"] - 560,   # 16855 (V&B Subway 2.0 gł. 560 mm)
    "y_os": -9525,                      # środek między szkłem -9884 a oknem -9169 (po 358 mm!)
    "szer": 370,
    "z_siedzisko": 415,
    "przycisk_z": 1050,
    "bidetta": {"x": ZAB_E["x_lico"], "y": -9760, "z": 680},
    "papier": {"x": ZAB_E["x_lico"], "y": -9280, "z": 680},
}

# ====================================================================== 5. Zabudowa umywalkowa 196 cm (L01 — ściana N)
UMYWALKA = {
    "id": "L01",
    "x0": 15640, "x1": 17600,           # 1960 mm (+ 2×15 mm blenda boczna do 1990 mm w płytkach = 0 szczelin!)
    "y0": -8154, "y1": YN_G,            # głębokość 520 mm (do otworu D-1.05 i O3-1.05 zostaje po 175 mm!)
    "z0": 250, "z1": 850,               # podwieszana 25 cm nad podłogą (LED nocny Ł3 pod spodem!)
    "blat_gr": 26,                      # Corian Glacier White 26 mm zintegrowany
    "osie_x": (16170, 17070),           # rozstaw 900 mm (zgodny z U1A/U1B i Ł1a/Ł1b!)
    "misa_w": 520, "misa_d": 340, "misa_h": 125,  # wolne blaty: L=270 mm, Ś=380 mm, P=270 mm!
    "szuflady_kol": 2,                  # 2 kolumny × 980 mm × 2 szuflady (wg decyzji: po 2 szuflady, bez półek!)
    "szuflady_rz": 2,
    "lustro": {
        "x0": 15640, "x1": 17600,       # 1960 mm na całą szerokość blatu!
        "y0": YN_G - 140, "y1": YN_G,   # szafka lustrzana gł. 140 mm (3 skrzydła lustrzane)
        "z0": 1150, "z1": 2200,         # h = 1050 mm
        "led_pasy_x": (15690, 16620, 17550),  # 3 pionowe pasy LED Ł2 (L/Ś/P — równomierne światło twarzy!)
    },
}

# ====================================================================== 6. Strefa wieszaków (L05) + osprzęt ściany W
WIESZAKI = {
    "id": "L05",
    "x": XW_G,
    # Główna listwa na ręczniki kąpielowe i szlafroki obok wyjścia z kabiny (bezpieczna strefa wiercenia nad CO02.06!)
    "y0": -9845, "y1": -9555,           # szer. 290 mm (3 solidne haczyki z mosiądzu/stali szczotk. + dębowa listwa)
    "z_listwa": 1680,                   # +168 cm (13 cm nad górną rurką pętli ściennej CO02.06 na +155 cm!)
    "haczyki_y": (-9805, -9700, -9595),
    # Dodatkowe 2 haczyki na ręczniki do rąk po obu stronach umywalki (pasy 175 mm między blatem a ościeżnicą/oknem)
    "recznik_rece_W": (XW_G, -8235, 960),
    "recznik_rece_E": (XE_G, -8235, 960),
}

# ====================================================================== 7. Układ płytek 120×60 cm (P5, fuga 2 mm)
PLYTKI = {
    "modul_l": 1200, "modul_s": 600, "fuga": 2,
    # Posadzka: płytki 120×60 wzdłuż osi E–W (krótszy bok 60 cm wzdłuż Y) — minimalizacja docinek
    "pos_x_fugi": [16815],                         # 1190 mm od W + 800 mm do E (duże kawałki, bez wąskich pasków!)
    "pos_y_fugi": [-10374, -9774, -9174, -8574, -7974],  # równe pasy 600 mm od ściany S (góra N = 340 mm pod szafką!)
    # Ściany: poziomy układ 120×60 (4 pełne rzędy + 40 cm góra = 280 cm), wyrównane z półką WC +120 cm!
    "sciana_z_fugi": [600, 1200, 1800, 2400],
}

# ====================================================================== 8. Punkty instalacyjne 1.05 (zgodne ze SSOT po korekcie)
PUNKTY_EL = {
    # Oświetlenie (RPral-Q03 / PWM1)
    "Ł1a":    {"typ": "L", "x": 16170, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",  "opis": "Oprawa sufitowa IP44 36° (oś umywalki W)"},
    "Ł1b":    {"typ": "L", "x": 17070, "y": -8100,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",  "opis": "Oprawa sufitowa IP44 36° (oś umywalki E)"},
    "Ł1c":    {"typ": "L", "x": 16550, "y": -9150,  "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",  "opis": "Oprawa sufitowa IP44 60° (strefa centralna)"},
    "Ł6":     {"typ": "L", "x": 16170, "y": -10430, "z": H,    "obw": "RPral-Q03", "kan": "IO2.DO01",  "opis": "Oprawa sufitowa IP65 24V SELV 60° (kabina W)"},
    "Ł6-LED": {"typ": "LED", "x": 16520, "y": -10705, "z": H,  "obw": "RPral-Q02", "kan": "PWM1.CH3",  "opis": "LED wtynkowy sufit 1,4 m + wnęka SW14 1,2 m (24V IP67)"},
    "Ł2":     {"typ": "LED", "x": 16620, "y": -7640,  "z": 1650, "obw": "RPral-Q03", "kan": "IO2.DO02", "opis": "LED lustra (3 pionowe pasy L/Ś/P, szafka 196 cm)"},
    "Ł3":     {"typ": "LED", "x": 16620, "y": -8120,  "z": 250,  "obw": "RPral-Q02", "kan": "PWM1.CH1-2", "opis": "LED nocny CCT pod szafką umywalkową 1,9 m IP65"},
    # Sterowanie i czujniki (ściana W i sufit)
    "KL5":    {"typ": "K", "x": XW_G,  "y": -9385,  "z": 1050, "obw": "SELV 24V",  "kan": "IO2.DI01-02/PWM1", "opis": "Łącznik 3-klaw. (k1 Ł1/Ł6, k2 Ł2+W1, k3 Ł3/noc)"},
    "PN1":    {"typ": "G", "x": XW_G,  "y": -9410,  "z": 1460, "obw": "PoE/Q03",   "kan": "SW-A PoE",  "opis": "Tablet PoE 8″ (opcjonalny — do potw. inwestora)"},
    "TS05":   {"typ": "H", "x": XW_G,  "y": -8235,  "z": 1480, "obw": "24V LS02",  "kan": "LS02.Z2",   "opis": "Czujnik temp. podtynkowy (przeniesiony poza kabinę!)"},
    "MW3":    {"typ": "K", "x": 16150, "y": -8760,  "z": H,    "obw": "SELV 24V",  "kan": "IO2.DI10+PWM1", "opis": "Czujnik obecności mmWave sufit (dzień/noc)"},
    "AU03":   {"typ": "T", "x": 17110, "y": -9090,  "z": H,    "obw": "AUDIO",     "kan": "Strefa 2",  "opis": "Głośnik sufitowy wilgocioodporny IP65"},
    # Gniazda i zasilanie (strefa 3, IP44)
    "GN50":   {"typ": "G", "x": 17495, "y": YN_G,   "z": 1010, "obw": "RPral-Q10", "kan": "stałe",     "opis": "Podwójne gniazdo IP44 nad blatem (strefa 3)"},
    "GN89":   {"typ": "G", "x": 16620, "y": YN_G,   "z": 1500, "obw": "RPral-Q10", "kan": "stałe",     "opis": "2×2P+Z IP44 wewnątrz szafki lustrzanej"},
    "GN9":    {"typ": "G", "x": 15880, "y": YN_G,   "z": 500,  "obw": "RPral-Q10", "kan": "stałe",     "opis": "2×2P+Z IP44 wewnątrz szafki podumywalkowej"},
    "GN90":   {"typ": "G", "x": 17430, "y": -9320,  "z": 400,  "obw": "RPral-Q10", "kan": "stałe",     "opis": "Rezerwa IP44 pod deskę myjącą (w przedściance WC)"},
    "W1":     {"typ": "G", "x": 16620, "y": YN_G,   "z": 1850, "obw": "RPral-Q03", "kan": "IO2.DO10",  "opis": "Mata antyparowa za lustrem (z puszki Ł2)"},
    # Bezpieczeństwo i czujniki
    "KT05":   {"typ": "T", "x": XE,    "y": -8750,  "z": 1150, "obw": "SATEL",     "kan": "Z05",       "opis": "Kontaktron okna O3-1.05"},
    "ZA02":   {"typ": "T", "x": 16900, "y": -8060,  "z": 0,    "obw": "SATEL",     "kan": "Z35",       "opis": "Czujnik zalania pod szafką → zamknięcie W7"},
    "TP02":   {"typ": "H", "x": 16340, "y": -9450,  "z": 0,    "obw": "LS02.Z2",   "kan": "TS05.FS",   "opis": "Czujnik podłogowy NTC w rurce Ø16"},
}

WENT = {
    "id": "W-1.05",
    "x": 16150, "y": -9480, "z": H,
    "strumien": 60,                     # m3/h wywiew
    "kanal": "2×51×132 (Zehnder ComfoTube Flat 51)",
    "opis": "Wywiew W-1.05 60 m³/h przed wyjściem z kabiny",
}

# ====================================================================== 9. Ogrzewanie podłogowe CO02.05 (ślimak T=100) i ścienne CO02.06
# Strefy bezwzględnego zakazu wiercenia na ścianie W (CO02.06)
CO_SCIANA = {
    "id": "CO02.06",
    "rozstaw": 100,
    "strefy_zakazu": [
        # (y0, y1, z0, z1, opis)
        (-10930, -9930, 300, 2000, "Strefa A (wewnątrz kabiny W, 1,70 m²) — ZAKAZ WIERCENIA"),
        (-9850, -9550, 300, 1550, "Strefa B (suszenie ręczników, 0,38 m²) — ZAKAZ WIERCENIA"),
    ],
    "strefa_bezpieczna": (-9850, -9550, 1600, 2050, "BEZPIECZNE WIERCENIE: listwa wieszaków h=+168 cm"),
}


def slimak_podlogowki(x0, y0, x1, y1, T=100):
    """Generuje rzeczywisty ciągły układ dwunitkowy (ślimakowy) zasilania i powrotu dla prostokąta [x0..x1, y0..y1].

    Zwraca (zasilanie_pts, powrot_pts) — dwie nieprzecinające się spirale połączone pętlą nawrotną w środku.
    """
    zas = []
    powr = []
    ax0, ay0, ax1, ay1 = x0, y0, x1, y1
    # Zasilanie kręci się do środka co 2*T, powrót wraca równolegle przesunięty o T
    krok = 2 * T
    # Punkt startu od strony rozdzielacza CO02 (NW, w przejściu z 1.02 przy drzwiach D-1.05)
    while (ax1 - ax0) > 2 * T and (ay1 - ay0) > 2 * T:
        zas.extend([(ax0, ay1), (ax0, ay0), (ax1, ay0), (ax1, ay1 - T)])
        # Powrót idzie pomiędzy zwojami zasilania (offset T do wewnątrz)
        bx0, by0, bx1, by1 = ax0 + T, ay0 + T, ax1 - T, ay1 - T
        if (bx1 - bx0) > T and (by1 - by0) > T:
            powr.append([(bx1, by1), (bx1, by0), (bx0, by0), (bx0, by1 - T)])
        ax0 += krok
        ay0 += krok
        ax1 -= krok
        ay1 -= krok
        if (ax1 - ax0) > T and (ay1 - ay0) > T:
            zas.append((ax0, ay1 + T))
    # Zamknięcie pętli w centrum
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    zas.append((cx, cy))
    # Powrót w odwrotnej kolejności od środka na zewnątrz
    pow_flat = [(cx, cy)]
    for seg in reversed(powr):
        pow_flat.extend(reversed(seg))
    return zas, pow_flat


def sprawdz_kolizje_sufit():
    """Kontrola odstępów opraw od nawiewu/wywiewu (≥ 400 mm) i czujnika MW3 (≥ 500 mm)."""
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
    print(f"1.05 Łazienka: {(XE - XW)/1000:.3f} × {(YN - YS)/1000:.3f} m = {(XE-XW)*(YN-YS)/1e6:.2f} m2")
    print(f"Kabina netto: {KABINA['x1']-KABINA['x0']} × {KABINA['y1']-KABINA['y0']} mm")
    print(f"Umywalka Corian: {UMYWALKA['x1']-UMYWALKA['x0']} × {UMYWALKA['y1']-UMYWALKA['y0']} mm")
    print(f"Kontrola sufitu: {'OK (0 kolizji)' if not bledy else bledy}")
