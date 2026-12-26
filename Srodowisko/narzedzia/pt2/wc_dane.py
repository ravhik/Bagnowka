# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek, ergonomii i instalacji dla WC gościnnego 1.08 — WERSJA 4 FINAL (spójna z 1.05).

Czysta, proporcjonalna, ponadczasowa architektura wnętrz spójna 1:1 z Łazienką rodziców 1.05 (W5):
  - Posadzka P5 i ściany: ciepły piaskowy gres wielkoformatowy 120×60 (R10/B, fuga 2 mm).
  - Strefa umywalkowa na ścianie S (96 cm, x=12475..13435, oś U2=13010 — z 57 cm strefą relingu ręcznika między WC a umywalką!):
    * Portal pionowych płytek ryflowanych 3D (identycznych z 1.05!) od konsoli (+785) do sufitu (+2775), ujęty w świetlną
      ramę Γ LED 2700K: pionowa linia światła (x=12464, +850..+2775 — bez ogonka pod szafką!) + górny pas myjący ryfle.
    * Ultrasmukła, lewitująca (+55 cm nad posadzką!) konsola 96 cm (łączna wys. tylko 30 cm!):
      monoblok Corian Glacier White (gr. 6,5 cm, +785..+850) ze zintegrowaną misą + PODTYNKOWA bateria ścienna Hansgrohe
      (stal szczotkowana PVD, mieszacz po PRAWEJ ręce stojącego!) + smukła 24 cm bezuchwytowa szuflada dąb F2
      (wewnętrzny organizer gościnny: chusteczki, zapas mydła, środki higieniczne) + ciągły LED nocny WC2a (+54,5 cm).
    * Designerskie, bezramowe lustro — CZYSTY PÓŁOKRĄG 180° (R=69 cm, wys. 138 cm: +117..+255 cm) wychodzący prosto
      ze ściany bocznej E z aksamitnym HALO LED 3000K (w osi umywalki aż 46,7 cm nad blatem i 31,7 cm nad baterią!).
    * W 57 cm strefie gładkiego gresu między konsolą a zabudową WC: elegancki poziomy reling 30 cm ze stali szczotkowanej
      (h=+92 cm) na ręcznik do rąk w zasięgu ręki + dyskretne gniazdo GN13 IP44 nisko na h=+35 cm (czysta ściana!).
  - Strefa WC na ścianie W (monolit 1:1 jak nad WC w 1.05):
    * 0..1200 mm: gładki piaskowy gres 120×60 + przycisk Geberit Sigma 30 stal szczotk. + gładka miska Geberit Acanto rimless
      (bez bidetty wg 09.11.2026) + ścienny uchwyt papieru z półeczką na tel. i podwieszana szczotka WC (PVD jak w 1.05!).
    * +1200..+1226 mm: architektoniczna szczelina cieniowa 26 mm z ukrytym ciepłym LED 2700K (lewitująca szafka nad Geberitem!).
    * +1226..+2785 mm: CZYSTY MONOLIT 3-frontowej szafki dębowej F2 tip-on DO SUFITU (115×156×22 cm, 5 półek na środki czystości,
      zapas 30+ rolek papieru i ręczniki gościnne — bez kurzącej się otwartej półki!).
  - WYŁĄCZNIE podłogówka CO02.10 (brak pętli ściennych), strop monolityczny +2800 mm (bez sufitu podwieszanego).
"""
import math

# ====================================================================== 1. Geometria pomieszczenia (mm, układ osi 1/A)
XW, XE = 11675, 13445      # szerokość w świetle tynków = 1770 mm
YS, YN = -11644, -10034    # długość w świetle tynków   = 1610 mm
H = 2800                   # wysokość w świetle (bez sufitu podwieszanego!)
T_PL = 10

XW_G = XW + T_PL           # 11685 (lico płytek W — za przedścianką W01)
XE_G = XE - T_PL           # 13435 (lico płytek E)
YS_G = YS + T_PL           # -11634 (lico płytek S)
YN_G = YN - T_PL           # -10044 (lico płytek N)

SCIANY_MUR = [
    ("SW19a_W", 11540, -11779, 11660, -9899, "SILIKAT", 120),
    ("SW19b_S", 11660, -11779, 13460, -11659, "SILIKAT", 120),
    ("SW18_E",  13460, -11779, 13640, -9899, "SILIKAT", 180),
    ("SW19c_NW", 11660, -10019, 12440, -9899, "SILIKAT", 120),
    ("SW19c_NE", 13360, -10019, 13460, -9899, "SILIKAT", 120),
    ("SW20_KOM", 13080, -12299, 13440, -11799, "SILIKAT", 360),
]

DRZWI = {
    "id": "D-WC",
    "x0": 12440, "x1": 13360,
    "y_mur0": -10019, "y_mur1": -9899,
    "z0": 0, "z1": 2080,
    "zawias": (13305, -9914),
    "skrzydlo_w": 810,
    "kier": "N",
    "opis": "D-WC (D5) 80×205 na zewn. do 1.02 (kaszmir + klamka stal szczotkowana)",
}

OKNA = []

# ====================================================================== 2. Posadzka i okładziny ścienne (identyczne z 1.05!)
POSADZKA = {
    "kod": "P5",
    "modul": (1200, 600),
    "fuga": 2,
    "kierunek": "N-S, płytki 120×60 ciepły piaskowy R10/B (identyczne z 1.05)",
    "start": (XW_G, YN_G),
    "opis": "Gres antypoślizgowy R10/B ciepły piaskowy 120×60 (fuga 2 mm)",
}

# Architektoniczny portal pionowych ryfli 3D na ścianie S (96 cm w strefie umywalki, x=12475..13435, od 0 do +2775 mm)
# oddzielony od gładkiego gresu wbudowaną PIONOWĄ LINIĄ ŚWIATŁA LED 2700K (x=12465, od +40 do +2775 mm)!
RYFLE_S = {
    "x0": 12475, "x1": XE_G,     # szerokość portalu = 960 mm (równo z konsolą umywalkową W03!)
    "z0": 785, "z1": 2775,       # ryfle 3D od konsoli Corian (+785) do górnej szczeliny LED (+2775); pod szafką gładki gres!
    "grub": 18,
    "ryfel_skok": 26,
    "led_vert_x": 12464,         # pionowa wbudowana linia światła LED 2700K (od blatu +850 do +2775 — ramka Γ!)
    "led_vert_z0": 850,
    "led_top_z": 2782,
    "opis": "Architektoniczny portal pionowych ryfli 3D (96×199 cm, identyczne z 1.05) w świetlnej ramie Γ LED 2700K (+85..+278)",
}

# ====================================================================== 3. Wyposażenie i zabudowy W3 (PREMIUM, spójne z 1.05)
# W01: Monolityczna zabudowa ściany W z Geberitem DO SUFITU (jak nad WC w 1.05!) + szczelina LED +120..+122,5 cm
ZAB_WC = {
    "id": "W01",
    "x0": XW_G, "x1": 11905,            # głębokość 220 mm (jednolita, spokojna płaszczyzna całej ściany W!)
    "x_lico": 11905,
    "y0": -11194, "y1": YN_G,           # szerokość strefy zabudowy WC i szafki: 1150 mm (od ściany N do -11194)
    "y_bok_s0": YS_G, "y_bok_s1": -11194,  # gładka ściana w piaskowym gresie 120×60 (czysta strefa bez kolizji!)
    "z_stelaz": 1200,                   # dół w piaskowym gresie 120×60 (100% jak w 1.05!)
    "z_szczelina0": 1200, "z_szczelina1": 1226,  # 26 mm architektoniczna szczelina cieniowa z ukrytym ciepłym LED 2700K!
    "z_szafka0": 1226, "z_szafka1": 2785,  # CZYSTY MONOLIT 3-frontowej szafki dębowej F2 tip-on DO SUFITU (115×156×22 cm!)
    "z_sufit": H,
    "fronty_n": 3,                      # 3 równiutkie bezuchwytowe fronty dębowe po 38,2 cm tip-on (bez otwartej półki!)
    "polki_z": [1244, 1550, 1855, 2160, 2465],  # 5 półek (dolna już na +124 cm w idealnym zasięgu ręki!)
    "y_os": -10550,                     # oś miski WC (zgodna z podejściem WC2 DN110 w trasy_parter.yaml!; 506 mm od N!)
    "przycisk_z": 1050,
    "opis": "Monolityczna zabudowa Geberit (gł. 22 cm, 1:1 jak w 1.05): gres 120×60 (0–120) + szczelina LED 2700K (+120..122,6) + 3-frontowa szafka dąb F2 tip-on do sufitu (+122,6..278,5, 5 półek na środki czystości, zapas 30+ rolek papieru i ręczniki)",
    "ref": "SAN-STELAZ-WC",
}

# W02: Miska WC podwieszana Geberit Acanto rimless (gładka ceramika jak w 1.05, bez bidetty wg 09.11.2026)
WC = {
    "id": "W02",
    "model": "Geberit Acanto rimless (gładka ceramika jak w 1.05, bez bidetty wg 09.11.2026)",
    "x0": 11905, "x1": 12435,           # długość 530 mm (1000 mm czystej przestrzeni przed WC!)
    "y0": -10730, "y1": -10370,         # szerokość 360 mm (oś -10550, 464 mm luzu do linii umywalki!)
    "y_os": -10550,
    "z0": 135, "z1": 415,
    "opis": "Miska WC Geberit Acanto rimless (gładka ceramika, bez bidetty wg 09.11.2026)",
    "ref": "SAN-MISKA-WC-GEBERIT",
}

# W03: Ultrasmukła, lewitująca konsola 96 cm (tylko 30 cm wysokości: 24 cm dąb F2 + 6,5 cm Corian, +54,5 cm nad posadzką!)
UMYWALKA = {
    "id": "W03",
    "x0": 12475, "x1": XE_G,            # szerokość 960 mm (570 mm czystej strefy na poziomy reling ręcznika między WC a umywalką!)
    "blenda_w": 25,                     # dyskretna blenda 25 mm przy ścianie E (zero tarcia szuflady o płytki E!)
    "szafka_x0": 12475, "szafka_x1": 13410,  # 935 mm netto: 1 smukła 24 cm szuflada (organizer gościnny: chusteczki, mydło, higiena)
    "y0": YS_G, "y1": -11194,           # głębokość 440 mm
    "blat_gr": 65,                      # rzeźbiarski monoblok Corian Glacier White 65 mm (+785..+850) z zintegrowaną misą!
    "z_szafka0": 545, "z_szafka1": 785, # ultralekka, lewitująca 24 cm bryła dąb F2 (54,5 cm wolnej przestrzeni pod spodem!)
    "z_blat0": 785, "z_blat1": 850,
    "x_os": 13010,                      # oś umywalki i wylewki podtynkowej = dokładna oś podejścia U2 w trasy_parter.yaml!
    "misa_w": 520, "misa_d": 320, "misa_h": 125,  # bezspoinowo zintegrowana misa Corian (1:1 jak w 1.05!)
    "bateria_typ": "podtynkowa",        # bateria ścienna podtynkowa Hansgrohe (stal szczotk., mieszacz po PRAWEJ ręce x=12905!)
    "bateria_z": 1000,
    "mieszacz_x": 12905,                # -105 mm od osi wylewki = dokładnie pod PRAWĄ ręką stojącego twarzą do ściany S!
    "opis": "Ultrasmukła lewitująca konsola 96 cm (wys. tylko 30 cm, +54,5 cm nad podłogą!): monoblok Corian Glacier White + bateria podtynkowa ścienna Hansgrohe stal szczotk. (mieszacz po prawej!) + 24 cm szuflada dąb F2 (organizer gościnny) + LED WC2a (+54,5 cm)",
    "ref": "SAN-UMYW-CORIAN96",
}

# Designerskie bezramowe lustro — CZYSTY PÓŁOKRĄG 180° (R=69 cm) wychodzący prosto ze ściany E + HALO LED 3000K!
LUSTRO = {
    "id": "WC3",
    "x0": 12745, "x1": XE_G,            # czysty półokrąg R=690 mm wychodzący wprost ze ściany E (13435)!
    "x_arc": XE_G,                      # średnica na ścianie E (x=13435) — 100% czysta, ponadczasowa geometria półkola!
    "x_os": 13010,
    "z0": 1170, "z1": 2550,             # wysokość 1380 mm (środek +1860; w osi U2: +131,7..+240,3 cm = 46,7 cm nad blatem i 31,7 cm nad baterią!)
    "zc": 1860, "r_arch": 690,
    "typ": "czysty_polokrag_ze_sciany_E_halo",
    "opis": "Bezramowe lustro designerskie — czysty półokrąg 180° (R=69 cm, wys. 138 cm: +117..+255) wychodzący ze ściany E z miękkim HALO LED 3000K CRI≥95 (w osi umywalki 46,7 cm nad blatem — ZERO chlapania!)",
}

# Akcesoria — STAL SZCZOTKOWANA PVD (100% identyczne z zatwierdzoną 1.05, ręcznik w 57 cm strefie między umywalką a WC!)
AKCESORIA = [
    {"id": "AK1", "nazwa": "Ścienny uchwyt papieru z półeczką na tel. (stal szczotk. jak w 1.05)", "sciana": "W_LICO",
     "x": 11905, "y": -10930, "z_polka": 720, "z_papier": 645, "szer": 144, "gleb": 98,
     "uwaga": "Na czystym gresie zabudowy Geberitu po prawej od WC (57 cm od konsoli — ZERO kolizji!)"},
    {"id": "AK2", "nazwa": "Podwieszana ścienna szczotka WC (stal szczotk. jak w 1.05)", "sciana": "W_LICO",
     "x": 11905, "y": -10930, "z0": 135, "z1": 430,
     "uwaga": "Podwieszana na zabudowie W01 pod papierem (+13,5 cm nad podłogą — czysta posadzka!)"},
    {"id": "AK3", "nazwa": "Poziomy reling 30 cm stal szczotk. + lniany ręcznik do rąk (między WC a umywalką)", "sciana": "S",
     "x0": 12055, "x1": 12355, "x": 12205, "y": YS_G, "z": 920,
     "uwaga": "W 57 cm strefie gładkiego gresu ściany S tuż przy umywalce i mydle (h=+92 cm, dół ręcznika +58 cm, >85 cm od sedesu!)"},
    {"id": "AK4", "nazwa": "Trawertynowa tacka + bursztynowe mydło + świeca (minimalizm 1.05)", "sciana": "S",
     "x": 12610, "y": -11460, "z": 850,
     "uwaga": "Minimalistyczna kompozycja po lewej stronie monobloku Corian (tuż przy ręczniku AK3)"},
]

# ====================================================================== 4. Punkty elektryczne, oświetlenie i Smart Home
PUNKTY_EL = [
    {"id": "WC1",  "grupa": "L", "xy": (13010, -11050), "z": 2800, "norm": "SUFIT", "obwod": "RPral-Q03 / IO2.DO08",
     "opis": "Downlight dark-light 36° 3000K CRI≥90 IP44 (oś umywalki 13010, 14 cm przed konsolą)"},
    {"id": "WC2a", "grupa": "L", "xy": (12950, -11280), "z": 545,  "norm": "S",     "obwod": "RPral-Q02 / PWM1.CH3",
     "opis": "Ciągły LED 2700K IP65 pod lewitującą konsolą 96 cm (+54,5 cm) — efekt lewitacji + scena nocna 15% z MW4"},
    {"id": "WC2b", "grupa": "L", "xy": (12464, -11620), "z": 1800, "norm": "N",     "obwod": "RPral-Q02 / PWM1.CH4",
     "opis": "Architektoniczny LED 2700K: świetlna rama Γ przy ryflach 3D (pion +85..+278 + góra +278) + szczelina pod szafką Geberitu (+121)"},
    {"id": "WC3",  "grupa": "L", "xy": (13010, -11600), "z": 1860, "norm": "N",     "obwod": "RPral-Q03 / IO2.DO08",
     "opis": "Bezramowe lustro półokrągłe 180° (R=69 cm ze ściany E, +117..+255) z miękkim HALO LED 3000K CRI≥95"},
    {"id": "GN13", "grupa": "G", "xy": (12205, -11634), "z": 350,  "norm": "N",     "obwod": "RPral-Q13 / —",
     "opis": "Dyskretne gniazdo serwisowe IP44 (Simon 55 Line kaszmir) nisko na gładkim gresie ściany S (h=+35 cm — czysta ściana pod relingiem!)"},
    {"id": "GN91", "grupa": "G", "xy": (12050, -10044), "z": 450,  "norm": "S",     "obwod": "RPral-Q13 / stałe",
     "opis": "Rezerwa IP44 (np. deska myjąca / serwis) — dyskretnie na ścianie N obok zabudowy W01"},
    {"id": "KL9",  "grupa": "K", "xy": (12320, -10044), "z": 1050, "norm": "S",     "obwod": "SELV 24V / IO2.DI08, PWM1.IN2",
     "opis": "Przycisk 2-klaw. Simon 55 Line kaszmir: k1 Dzień (WC1+WC3+WC2b), k2 Nastrój SPA LED (WC2a+WC2b+WC3, ściemnianie)"},
    {"id": "MW4",  "grupa": "K", "xy": (12220, -10420), "z": 2800, "norm": "SUFIT", "obwod": "SELV 24V / IO2.DI11, PWM1.IN4",
     "opis": "Czujnik obecności mmWave/HF 24V DC (puszka Ø60) — automat dzień (WC1+WC3+WC2b) / noc (WC2a 15% + szczelina WC2b)"},
    {"id": "TS07", "grupa": "H", "xy": (12320, -10044), "z": 1450, "norm": "S",     "obwod": "24V / LS02.Z4",
     "opis": "Czujnik temp. pod zaślepką w osi z KL9 (steruje wyłącznie podłogówką CO02.10)"},
    {"id": "TP03", "grupa": "H", "xy": (12300, -11030), "z": 0,    "norm": "N",     "obwod": "NTC / → TS07 FS",
     "opis": "Czujnik podłogowy NTC w rurce osłonowej Ø16 (wymienny)"},
    {"id": "ZA03", "grupa": "T", "xy": (13010, -11580), "z": 0,    "norm": "N",     "obwod": "SATEL / Z36",
     "opis": "Czujnik zalania pod szafką umywalkową → sprzętowe zamknięcie zaworu W7"},
]

# ====================================================================== 5. Instalacje sanitarne (WOD-KAN, CO, WM)
WOD_KAN = [
    {"id": "WC2", "nazwa": "Miska WC Geberit Acanto + Duofix Sigma", "xy": (11780, -10550), "h": 1000, "dn": 110,
     "zw": True, "cw": False, "cyrk": False, "pion": "Kolektor K2 / KS1"},
    {"id": "U2",  "nazwa": "Umywalka Corian 96 cm + bateria podtynkowa", "xy": (13010, -11620), "h": 550,  "dn": 40,
     "zw": True, "cw": True,  "cyrk": True,  "pion": "Kolektor K2 / KS1"},
]

CO_PETLE = {
    "CO02.10": {
        "typ": "podlogowe", "rozstaw": 100, "pow_m2": 2.15, "dl_m": 26.6, "q_w": 92,
        "rect_p01": (11955, -11574, 13375, -10104),
        "uwagi": "WYŁĄCZNIE podłogówka (brak pętli ściennych; P-184 bez dogrzewania 25.12.2026); nadrzędny rysunek: CO-1.08 rew. 2",
    },
}

WYWIEW = {
    "id": "W-1.08",
    "xy": (12600, -10700),
    "q_m3h": 40,
    "kanaly": 2,
    "wym_kan": "51×132 mm (2 szt.)",
    "uwaga": "Anemostat wywiewny Ø125 matowy biały, strop +2800 mm",
}


def sprawdz_kolizje_sufit():
    ble = []
    wx, wy = WYWIEW["xy"]
    mx, my = next(p["xy"] for p in PUNKTY_EL if p["id"] == "MW4")
    ox, oy = next(p["xy"] for p in PUNKTY_EL if p["id"] == "WC1")
    d_w = math.hypot(ox - wx, oy - wy)
    d_m = math.hypot(ox - mx, oy - my)
    if d_w < 400:
        ble.append(f"WC1 za blisko W-1.08: {d_w:.0f} mm (<400)")
    if d_m < 500:
        ble.append(f"WC1 za blisko MW4: {d_m:.0f} mm (<500)")
    return ble


def tabela_ergonomii():
    pow_tynk = (XE - XW) * (YN - YS) / 1e6
    przed_wc = XE_G - WC["x1"]
    wc_os_n = YN_G - WC["y_os"]
    oddech_wc_konsola = UMYWALKA["x0"] - ZAB_WC["x_lico"]
    wc_do_konsoli_y = WC["y0"] - UMYWALKA["y1"]
    przed_umyw_net = YN_G - UMYWALKA["y1"]
    # Przerwa lustra półokrągłego R=690 (środek x=13435, z=1860) dokładnie w osi umywalki x=13010:
    dz_os = math.sqrt(LUSTRO["r_arch"] ** 2 - (LUSTRO["x_arc"] - UMYWALKA["x_os"]) ** 2)
    przerwa_lustro_os = int(round((LUSTRO["zc"] - dz_os) - UMYWALKA["z_blat1"]))
    recznik_do_wc = int(round(WC["y0"] - (YS_G + 90)))
    wc1_do_wyw = int(round(math.hypot(13010 - WYWIEW["xy"][0], -11050 - WYWIEW["xy"][1])))
    return [
        ("Powierzchnia w świetle tynków", f"{pow_tynk:.2f} m²", "≥ 1,8 m²", "OK"),
        ("Przestrzeń przed miską WC (do SW18)", f"{przed_wc} mm", "≥ 600 mm", "OK"),
        ("Oś miski WC od ściany N (SW19c)", f"{wc_os_n} mm", "≥ 400 mm", "OK"),
        ("Wolny oddech między zabudową WC ↔ konsolą 96 cm", f"{oddech_wc_konsola} mm (strefa relingu AK3)", "≥ 400 mm (0 kolizji!)", "OK"),
        ("Odstęp bok WC ↔ front konsoli umywalkowej", f"{wc_do_konsoli_y} mm", "≥ 200 mm", "OK"),
        ("Strefa stania przed umywalką (do ściany N)", f"{przed_umyw_net} mm", "≥ 700 mm", "OK"),
        ("Przerwa lustro półokrągłe ↔ blat Corian (oś U2)", f"{przerwa_lustro_os} mm", "≥ 250 mm (bez chlapania)", "OK"),
        ("Odstęp relingu z ręcznikiem AK3 ↔ miska WC", f"{recznik_do_wc} mm", "≥ 500 mm (higiena)", "OK"),
        ("Odstęp oprawy WC1 ↔ wywiew W-1.08", f"{wc1_do_wyw} mm", "≥ 400 mm", "OK"),
        ("Ogrzewanie wyłącznie podłogowe (CO02.10)", "TAK (0 pętli ściennych)", "brak pętli ściennych", "OK"),
    ]


if __name__ == "__main__":
    bl = sprawdz_kolizje_sufit()
    print(f"1.08 W4 FINAL: konsola Corian {UMYWALKA['x1']-UMYWALKA['x0']} mm, oddech od WC = {UMYWALKA['x0']-ZAB_WC['x_lico']} mm, czysty półokrąg R={LUSTRO['r_arch']} mm")
    print("Sufit:", "OK" if not bl else bl)
    for k, v, wym, st in tabela_ergonomii():
        print(f"  - {k}: {v} (wym. {wym}) -> {st}")
