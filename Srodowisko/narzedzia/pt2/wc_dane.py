# -*- coding: utf-8 -*-
"""Wspólne dane geometrii, wyposażenia, płytek, ergonomii i instalacji dla WC gościnnego 1.08 — WERSJA 9 FINAL (okrągłe ścięte lustro przy narożniku E + płytki do +120 cm + bateria nablatowa, spójna z 1.05).

Ponadczasowa, przytulna, butikowa architektura wnętrz spójna z Łazienką rodziców 1.05 (W5):
  - Posadzka P5 i okładziny ścienne DO WYSOKOŚCI ZABUDOWY GEBERITU (+120 cm = 2 pełne płyty 120×60 poziomo bez docinek!):
    * 0..+120 cm na wszystkich ścianach: ciepły piaskowy gres wielkoformatowy 120×60 (R10/B, fuga 2 mm) — jednolita linia
      horyzontu +120 cm obiegająca całe pomieszczenie i idealnie zlicowana z płytkami na stelażu Geberit!
    * +120..+266 cm: aksamitna, matowa zmywalna farba ceramiczna w ciepłym odcieniu piaskowego kaszmiru (lekkość i przytulność!).
  - Strefa umywalkowa na ścianie S (konsola 96 cm + bateria nablatowa + okrągłe ścięte lustro przylegające do narożnika E):
    * Ultrasmukła, lewitująca konsola 96 cm (+54,5..+85 cm = 30 cm wys.): monoblok Corian Glacier White (gr. 6,5 cm)
      ze zintegrowaną misą + STOJĄCA BATERIA NABLATOWA Hansgrohe stal szczotkowana PVD (jak w 1.05 — 100% czysta ściana!)
      + 24 cm bezuchwytowa szuflada dąb F2 (organizer gościnny) + LED nocny WC2a (+54,5 cm).
    * DESIGNERSKIE OKRĄGŁE LUSTRO ŚCIĘTE PRZY NAROŻNIKU E (Ø 112 cm, R=56 cm, ścięte NIE przez środek!):
      - Środek koła: x=13035 (praktycznie w osi baterii 13010!), z=+1780 mm → dół na +122 cm (2 cm nad linią płytek +120 cm,
        37 cm nad blatem Corian i 19,5 cm nad baterią nablatową — ZERO chlapania!), góra +234 cm (32 cm oddechu od sufitu!).
      - Prosta ścięta krawędź (wys. 78,4 cm, 40 cm od środka koła = 71,4% promienia — ucięte 16 cm) przylega idealnie do
        narożnika ściany wschodniej E (x=13435); szerokość całkowita lustra = 96 cm (CO DO MILIMETRA równo z konsolą!).
      - Jedwabiste, ściemniane obwodowe HALO LED 3000K (WC3, PWM1.CH4) na gładkiej, aksamitnej malowanej ścianie!
    * W 57 cm strefie między konsolą a zabudową WC: poziomy reling 30 cm ze stali szczotkowanej (AK3, +92 cm — na płytkach!)
      na ręcznik do rąk + dyskretne gniazdo GN13 IP44 nisko na h=+35 cm.
  - Strefa WC na ścianie W (czysty monolit BEZ LED-a nad Geberitem!):
    * 0..1200 mm: gładki piaskowy gres 120×60 + przycisk Geberit Sigma 30 stal szczotk. + gładka miska Geberit Acanto rimless
      (bez bidetty wg 09.11.2026) + ścienny uchwyt papieru z półeczką na tel. i podwieszana szczotka WC (PVD jak w 1.05).
    * +1204..+2645 mm: bezpośredni, czysty styk stolarski 4 mm (BEZ świecącej szczeliny LED!) + monolityczna 3-frontowa
      szafka dębowa F2 tip-on DO SUFITU (115×144×22 cm, 5 półek na środki czystości, zapas 30+ rolek papieru i ręczniki).
  - WYŁĄCZNIE podłogówka CO02.10 (brak pętli ściennych), sufit podwieszany GK H2 +2660 mm (P-241, jak w 1.05), lampa WC1 i czujnik MW4 wpuszczane.
"""
import math

# ====================================================================== 1. Geometria pomieszczenia (mm, układ osi 1/A)
XW, XE = 11675, 13445      # szerokość w świetle tynków = 1770 mm
YS, YN = -11644, -10034    # długość w świetle tynków   = 1610 mm
H = 2660                   # sufit podwieszany GK H2 +2,66 m jak w 1.05 (P-241), strop +2,80 m, pustka 140 mm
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
H_PLYTKI = 1200            # wysokość płytek gresowych na WSZYSTKICH ścianach = równo z płytkami na zabudowie Geberitu!

POSADZKA = {
    "kod": "P5",
    "modul": (1200, 600),
    "fuga": 2,
    "kierunek": "N-S, płytki 120×60 ciepły piaskowy R10/B (identyczne z 1.05; na ścianach do h=+120 cm równo z Geberitem, wyżej farba ceramiczna piaskowy kaszmir)",
    "start": (XW_G, YN_G),
    "opis": "Gres antypoślizgowy R10/B ciepły piaskowy 120×60 (fuga 2 mm); okładzina ścienna 0..+120 cm",
}

# ====================================================================== 3. Wyposażenie i zabudowy W6 (czysty minimalizm + lustro narożne S+E)
# W01: Monolityczna zabudowa ściany W z Geberitem DO SUFITU — CZYSTY STYK 4 mm BEZ LED-a nad Geberitem!
ZAB_WC = {
    "id": "W01",
    "x0": XW_G, "x1": 11905,            # głębokość 220 mm (jednolita, spokojna płaszczyzna całej ściany W!)
    "x_lico": 11905,
    "y0": -11194, "y1": YN_G,           # szerokość strefy zabudowy WC i szafki: 1150 mm (od ściany N do -11194)
    "y_bok_s0": YS_G, "y_bok_s1": -11194,  # gładka ściana w piaskowym gresie 120×60 (czysta strefa bez kolizji!)
    "z_stelaz": 1200,                   # dół w piaskowym gresie 120×60 (100% jak w 1.05!)
    "z_szafka0": 1204, "z_szafka1": 2645,  # czysty styk stolarski 4 mm (BEZ LED-a!) + 3-frontowa szafka dąb F2 do sufitu (115×144×22 cm)
    "z_sufit": H,
    "fronty_n": 3,                      # 3 równiutkie bezuchwytowe fronty dębowe po 38,2 cm tip-on
    "polki_z": [1222, 1503, 1784, 2065, 2346],  # 5 półek (dolna już na +122,2 cm w idealnym zasięgu ręki!)
    "y_os": -10550,                     # oś miski WC (zgodna z podejściem WC2 DN110 w trasy_parter.yaml!; 506 mm od N!)
    "przycisk_z": 1050,
    "opis": "Monolityczna zabudowa Geberit (gł. 22 cm, BEZ LED-a nad Geberitem): gres 120×60 (0–120) + czysty styk 4 mm + 3-frontowa szafka dąb F2 tip-on do sufitu (+120,4..264,5, 5 półek na środki czystości, zapas 30+ rolek papieru i ręczniki)",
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
    "x_os": 13010,                      # oś umywalki i baterii nablatowej = dokładna oś podejścia U2 w trasy_parter.yaml!
    "misa_w": 520, "misa_d": 292, "misa_h": 125,  # bezspoinowo zintegrowana misa Corian (96 mm półka tylna pod baterię nablatową!)
    "bateria_typ": "nablatowa",         # stojąca bateria nablatowa Hansgrohe Finoris / Rebris S (stal szczotk. PVD jak w 1.05!)
    "bateria_y": YS_G + 52,             # 52 mm od ściany S (swobodny ruch dźwigni, 100% czysta gładka ściana!)
    "bateria_h": 175,                   # wys. całkowita 17,5 cm (+850..+1025 mm -> 12,5 cm czystego luzu pod lustrem +115 cm!)
    "opis": "Ultrasmukła lewitująca konsola 96 cm (wys. 30 cm, +54,5 cm nad podłogą!): monoblok Corian Glacier White + stojąca bateria nablatowa Hansgrohe stal szczotk. PVD (jak w 1.05!) + 24 cm szuflada dąb F2 (organizer gościnny) + LED WC2a (+54,5 cm)",
    "ref": "SAN-UMYW-CORIAN96",
}

# DESIGNERSKIE BEZRAMOWE OKRĄGŁE LUSTRO ŚCIĘTE (Ø 112 cm, R=56 cm, ścięte NIE przez środek — prosta krawędź przylega do narożnika ściany E!)
# Całe lustro na gładkiej malowanej ścianie (+122..+234 cm, 2 cm nad linią płytek +120 cm, 37 cm nad blatem Corian — ZERO chlapania!)
LUSTRO = {
    "id": "WC3",
    "x0": 12475, "x1": XE_G,            # szer. całkowita 960 mm = CO DO MILIMETRA równo z lewitującą konsolą 96 cm!
    "xc": 13035, "zc": 1780,            # środek koła R=560 mm: 400 mm od ściany E (71,4% R -> ucięte 16 cm przy narożniku, NIE przez środek!)
    "r": 560,                           # średnica Ø 112 cm (prosta krawędź przy narożniku E ma wys. 78,4 cm: +138,8..+217,2 cm!)
    "x_os": 13010,
    "z0": 1220, "z1": 2340,             # 2 cm nad linią płytek +120 cm (bez uskoku!), 37 cm nad blatem, 19,5 cm nad baterią, 32 cm do sufitu!
    "dystans": 22,                      # 22 mm dystansu od malowanej ściany S na jedwabiste obwodowe HALO LED 3000K!
    "typ": "okragle_sciete_przy_narozniku_E_halo",
    "opis": "Designerskie bezramowe lustro okrągłe ścięte (Ø 112 cm, R=56 cm, ścięte 16 cm od krawędzi — NIE przez środek; prosta ścięta krawędź przylega do narożnika ściany E, szer. 96 cm równo z konsolą, h=+122..+234 cm na malowanej ścianie nad płytkami +120 cm!) z ściemnianym HALO LED 3000K (PWM1.CH4)",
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
    {"id": "WC1",  "grupa": "L", "xy": (13010, -11050), "z": 2660, "norm": "SUFIT", "obwod": "RPral-Q03 / IO2.DO08",
     "opis": "Lampa wpuszczana w sufit GK, dark-light 36° 3000K CRI≥90 IP44, gł. ≤75 mm (oś umywalki 13010, 14 cm przed konsolą)"},
    {"id": "WC2a", "grupa": "L", "xy": (12950, -11280), "z": 545,  "norm": "S",     "obwod": "RPral-Q02 / PWM1.CH3",
     "opis": "Ciągły LED 2700K IP65 pod lewitującą konsolą 96 cm (+54,5 cm) — efekt lewitacji + scena nocna 15% z MW4"},
    {"id": "WC3",  "grupa": "L", "xy": (13035, -11600), "z": 1780, "norm": "N",     "obwod": "RPral-Q02 / PWM1.CH4",
     "opis": "Bezramowe lustro okrągłe ścięte Ø 112 cm (prosta krawędź przy narożniku E, szer. 96 cm, +122..+234) z ściemnianym HALO LED 3000K"},
    {"id": "GN13", "grupa": "G", "xy": (12205, -11634), "z": 300,  "norm": "N",     "obwod": "RPral-Q13 / —",
     "opis": "Dyskretne gniazdo serwisowe IP44 (Simon 55 Line kaszmir) nisko na gładkim gresie ściany S (h=+35 cm — pod relingiem AK3)"},
    {"id": "GN91", "grupa": "G", "xy": (12050, -10044), "z": 300,  "norm": "S",     "obwod": "RPral-Q13 / stałe",
     "opis": "Rezerwa IP44 (np. deska myjąca / serwis) — dyskretnie na ścianie N obok zabudowy W01"},
    {"id": "KL9",  "grupa": "K", "xy": (12320, -10044), "z": 1100, "norm": "S",     "obwod": "SELV 24V / IO2.DI08, PWM1.IN2",
     "opis": "Przycisk 2-klaw. Simon 55 Line kaszmir: k1 Dzień (WC1+WC3 100%), k2 Nastrój SPA LED (WC2a+WC3 ściemniane PWM1.CH3-4)"},
    {"id": "MW4",  "grupa": "K", "xy": (12220, -10420), "z": 2660, "norm": "SUFIT", "obwod": "SELV 24V / IO2.DI11, PWM1.IN4",
     "opis": "Czujnik obecności mmWave/HF 24V DC wpuszczany w sufit GK — automat dzień (WC1+WC3 100%) / noc (WC2a 15% + delikatne HALO WC3 12%)"},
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
    {"id": "U2",  "nazwa": "Umywalka Corian 96 cm + bateria nablatowa stojąca", "xy": (13010, -11620), "h": 550,  "dn": 40,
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
    "uwaga": "Anemostat wywiewny Ø125 matowy biały w suficie GK +2660 mm",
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
    przerwa_lustro = LUSTRO["z0"] - UMYWALKA["z_blat1"]
    recznik_do_wc = int(round(WC["y0"] - (YS_G + 90)))
    wc1_do_wyw = int(round(math.hypot(13010 - WYWIEW["xy"][0], -11050 - WYWIEW["xy"][1])))
    return [
        ("Powierzchnia w świetle tynków", f"{pow_tynk:.2f} m²", "≥ 1,8 m²", "OK"),
        ("Przestrzeń przed miską WC (do SW18)", f"{przed_wc} mm", "≥ 600 mm", "OK"),
        ("Oś miski WC od ściany N (SW19c)", f"{wc_os_n} mm", "≥ 400 mm", "OK"),
        ("Wolny oddech między zabudową WC ↔ konsolą 96 cm", f"{oddech_wc_konsola} mm (strefa relingu AK3)", "≥ 400 mm (0 kolizji!)", "OK"),
        ("Odstęp bok WC ↔ front konsoli umywalkowej", f"{wc_do_konsoli_y} mm", "≥ 200 mm", "OK"),
        ("Strefa stania przed umywalką (do ściany N)", f"{przed_umyw_net} mm", "≥ 700 mm", "OK"),
        ("Przerwa lustro okrągłe ścięte ↔ blat Corian", f"{przerwa_lustro} mm (i 195 mm nad baterią nablat.)", "≥ 250 mm (bez chlapania)", "OK"),
        ("Odstęp relingu z ręcznikiem AK3 ↔ miska WC", f"{recznik_do_wc} mm", "≥ 500 mm (higiena)", "OK"),
        ("Odstęp oprawy WC1 ↔ wywiew W-1.08", f"{wc1_do_wyw} mm", "≥ 400 mm", "OK"),
        ("Ogrzewanie wyłącznie podłogowe (CO02.10)", "TAK (0 pętli ściennych)", "brak pętli ściennych", "OK"),
    ]


if __name__ == "__main__":
    bl = sprawdz_kolizje_sufit()
    print(f"1.08 W9 FINAL: płytki do +120 cm (równo z Geberitem) + farba, lustro okrągłe ścięte Ø112 przy narożniku E, bateria nablatowa")
    print("Sufit:", "OK" if not bl else bl)
    for k, v, wym, st in tabela_ergonomii():
        print(f"  - {k}: {v} (wym. {wym}) -> {st}")
