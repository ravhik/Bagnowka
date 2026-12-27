# -*- coding: utf-8 -*-
"""Sypialnia 1.07 + przejście + garderoba 1.06 — koncepcja Bramki 1 i 2 (2026-12-18). Jedno źródło geometrii dla rysunków
(cad_sypialnia.py) i wizualizacji (render_sypialnia.py, Blender). Czysty Python — bez zależności, bo czyta go też Python Blendera.

Układ osi 1/A [mm], z od posadzki ±0,00. Lica ścian = budynek.yaml (rdzeń wg PW K) + tynk 15 mm. Wymiary mebli i sprzętu bez karty
producenta oznaczone w opisie jako „założenie” albo „do potwierdzenia”.

Decyzje projektowe (przyjęte przez inwestora 2026-12-26, rev. 6):
  • ściana zachodnia = jedna linia zabudowy: szafa w przejściu (kaszmir F4, skrzydła otwierane — wytyczna inwestora) → płyta drewnopodobna za TV
    dosunięta do szafy (bez wnęki — zasada domu) → stojąca konsola F4 pod TV; wspólna linia LED nocnego przy podłodze (cokół szafy + spód konsoli);
  • łóżko i TV w jednej osi y = −15,40 = oś ściany wschodniej (symetria szafek nocnych);
  • za łóżkiem dębowe lamele h 1,30 z LED w wieńcu (światło na ścianę), bez filcu; ściana z boku łóżka gładka w kolorze ściany (P-239);
  • szafki nocne wiszące z szufladami, pod spodem LED nocny włączany czujnikiem ruchu; nad nimi kinkiety z ruchomą głowicą;
  • garderoba 1.06: ścianki SW16 i odcinek SW15 przy garderobie zastąpione zabudową meblową (jak w wiatrołapie 1.01/1.12),
    drzwi kasetowe chowane w zabudowie; SW14 (łazienka) i odcinek SW15 przy łazience zostają murowane.
"""

H = 2800                    # światło pomieszczeń parteru (strop monolityczny, bez sufitu podwieszanego)
XW = 13655                  # lico ściany zach. SW18 (rdzeń 13460…13640 + 15)
XE = 17625                  # lico ściany wsch. SZ17 (rdzeń 17640…17880 − 15)
XP = 15465                  # lico zach. ściany SW15 od przejścia (rdzeń 15480…15600 − 15)
YNP = -10034                # lico ściany płn. przejścia SW17 (rdzeń −10019 − 15)
YS = -17305                 # lico ściany płd. SZ7/SZ18 (rdzeń −17320 + 15)
YR = -13494                 # płn. lico części sypialnej (dawne lico SW16 od sypialni, rdzeń −13479 − 15)
YG_N = -11134               # lico SW14 od garderoby (rdzeń −11119 − 15)
OS = -15400                 # oś łóżka i TV = środek ściany wschodniej (−13494 … −17305)
K0 = YS + 170               # konsola TV (rev. 4, 2026-12-19 — decyzja inwestora): od zasłon (pakiet do YS + 140, luz 30) …
K1 = YR - 18                # … do boku szafy SZ-P

# --- ściany i otwory potrzebne do rysunku i sceny (z budynek.yaml; tu tylko odczyt)
OKNO_O4 = (14260, 16160, 0, 2300)          # HS sypialni w ścianie płd. (x0, x1, z0, z1)
OKNO_O8 = (-12639, -11839, 0, 2300)        # FIX garderoby w ścianie wsch. (y0, y1, z0, z1)
DRZWI_D107 = (14360, 15280, 0, 2080)       # z komunikacji 1.02 w ścianie płn. przejścia
ZAWIAS_D107_PB = (14415, YNP)              # budynek.yaml: zawias przy ościeżu zach. — otwarte skrzydło blokuje 2 pierwsze skrzydła szafy
ZAWIAS_D107 = (15225, YNP)                 # PROPOZYCJA: zawias przy ościeżu wsch., skrzydło 810 otwierane do przejścia, opiera się przy SW15
BLENDA_N = 100                             # stała blenda szafy przy wejściu (puszka KL8 w blendzie, strona klamki)

# --- garderoba: zabudowa zamiast ścianek SW16 i SW15 (odcinek przy garderobie) + zaoblony narożnik R = 150 mm (rev. 5)
ZG_R = 150                                  # promień zaoblonego narożnika garderoby, w kolorze ściany (rev. 6)
Y_ZGS = YR - 40                             # lico południowe gładkiej ściany garderoby od strony łóżka
PART_W = (XP, XP + 100)                     # ściana meblowa od przejścia: 2 × 18 mm + kieszeń drzwi 64 mm
PART_S = (YR, YR + 60)                      # rdzeń ściany meblowej od sypialni (z okładziną GK 40 mm → łączna grubość 100 mm)
DRZWI_G = (-12554, -11794)                  # otwór drzwi kasetowych w świetle (760 mm), przesunięty 90 mm na N dla łuku R=150
KIESZEN = (-13374, -12554)                  # kieszeń skrzydła 800 mm w ścianie meblowej (10 mm przed początkiem łuku R=150)


def _box(id_, typ, mat, x0, y0, z0, x1, y1, z1, opis="", rzut=True, warstwa="W-ZABUDOWA"):
    return dict(id=id_, typ=typ, mat=mat, b=(min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)),
                opis=opis, rzut=rzut, warstwa=warstwa)


def elementy():
    E = []
    a = E.append
    # ============================================================ 1. SZAFA W PRZEJŚCIU (SZ-P) — 6 skrzydeł F4 otwieranych
    y0, y1 = YR, YNP - BLENDA_N
    n = 6
    w = (y1 - y0) / n
    a(_box("SZP", "szafa", "biel", XW, YR, 80, XW + 582, YNP, 2780, "Szafa w przejściu: korpus 3460 × 600 × 2780, 6 skrzydeł 560 otwieranych (wytyczna inwestora) + blenda 100 z KL8", rzut=True))
    a(_box("SZP-bl", "blenda", "kaszmir", XW + 582, y1 + 1.5, 82, XW + 600, YNP, 2778, "stała blenda 100 F4 z łącznikiem KL8 (h +1100)", rzut=False))
    a(_box("SZP-cok", "cokol", "cokol", XW, y0, 0, XW + 540, y1, 80, "cokół cofnięty 60 mm", rzut=False, warstwa="W-ZABUDOWA"))
    a(_box("SM5a", "led", "led", XW + 545, y0 + 20, 72, XW + 565, y1 - 20, 80, "SM5a — LED nocny 2700 K pod korpusem szafy, przed cokołem (czujnik PIR08)", rzut=False, warstwa="O-LED"))
    for i in range(n):
        ya, yb = y0 + i * w + 1.5, y0 + (i + 1) * w - 1.5
        a(_box(f"SZP-F{i + 1}", "front", "kaszmir", XW + 582, ya, 82, XW + 600, yb, 2778, f"front F4 kaszmir supermat {w - 3:.0f} × 2696", rzut=False))
        # pionowy frez uchwytowy przy krawędzi otwierania (pary skrzydeł otwierane od środka modułu)
        yf = yb - 8 if i % 2 == 0 else ya
        a(_box(f"SZP-U{i + 1}", "uchwyt", "cokol", XW + 598, yf, 950, XW + 601, yf + 8, 1550, "frez uchwytowy 8 × 600 (czarny)", rzut=False))
    a(_box("SZP-bok", "bok", "kaszmir", XW, YR - 18, 0, XW + 600, YR, H, "bok szafy od sypialni — F4 kaszmir (rev. 2: mniej dębu na ścianie TV)", rzut=True))
    a(_box("SM10", "led", "led4k", XW + 560, y0 + 30, 2740, XW + 570, y1 - 30, 2746, "SM10 — LED wnętrza szafy 3000 K, CRI ≥ 90, kontaktrony skrzydeł", rzut=False, warstwa="O-LED"))

    # ============================================================ 2. ŚCIANA TV (rev. 4, 2026-12-19 — decyzje inwestora): konsola od zasłon do szafy,
    #   roślina na konsoli, zabudowa za TV połączona bokiem z szafą; halo LED na pozostałych trzech krawędziach zabudowy
    KD, KH, CH, CR = 350, 480, 100, 80             # głębokość od tynku, wysokość blatu, wysokość cokołu, cofnięcie cokołu
    dl = K1 - K0
    a(_box("KTV-top", "blat", "kaszmir", XW, K0, KH - 19, XW + KD, K1, KH, f"Konsola stojąca {dl:.0f} × 350 × 480 od zasłon do szafy, cofnięty cokół (efekt lewitacji): korpus i fronty F4 kaszmir"))
    a(_box("KTV", "konsola", "kaszmir", XW + 40, K0, CH, XW + KD - 19, K1, KH - 19, "korpus konsoli (za nim 40 mm na kable)", rzut=False))
    a(_box("KTV-cok", "cokol", "cokol", XW + 40, K0 + 40, 0, XW + KD - CR, K1 - 40, CH, "cokół cofnięty 80, czarny mat, nóżki regulowane", rzut=False))
    kr = [K0 + (OS - K0) * i / 3 for i in range(3)] + [OS + (K1 - OS) * i / 3 for i in range(4)]   # 3 + 3 fronty, złącze w osi TV i łóżka
    for i, (ya, yb) in enumerate(zip(kr[:-1], kr[1:])):
        a(_box(f"KTV-F{i + 1}", "front", "kaszmir", XW + KD - 19, ya + 1.5, CH + 2, XW + KD, yb - 1.5, KH - 21, f"front F4 {yb - ya - 3:.0f} × 357, push-to-open", rzut=False))
    a(_box("SM5c", "led", "led", XW + KD - CR + 5, K0 + 60, CH - 8, XW + KD - CR + 20, K1 - 60, CH, "SM5c — LED nocny we wnęce cokołu konsoli (linia z cokołem szafy, PIR08)", rzut=False, warstwa="O-LED"))
    # zabudowa za TV (rev. 5): płyta drewnopodobna / fornir dąb F2 od krawędzi płd. (halo) do boku szafy; rama ukryta 50 + płyta 19; wycięcie 900 × 450 na uchwyt
    P0, P1, PZ0, PZ1 = OS - 1200, YR - 18, 600, 2300
    a(_box("PTV-ram", "rama", "cokol", XW, P0 + 120, PZ0 + 120, XW + 50, P1 - 10, PZ1 - 120, "rama ukryta z listew 50 × 40 (kotwy do SW18)", rzut=False))
    a(_box("PTV", "panel", "dab", XW + 50, P0, PZ0, XW + 69, P1, PZ1,
           f"Zabudowa za TV {P1 - P0:.0f} × 1700 połączona bokiem z szafą SZ-P, płyta dąb F2 (fornir / Woodec Turner Oak, usłojenie pionowe) na ramie 50; styk płyt za TV (y {(OS + 600) / 1000:.2f}); wycięcie 900 × 450 na uchwyt i puszki".replace(".", ",", 1)))
    for k, (ya, yb, za, zb) in (("G", (P0 + 30, P1 - 30, PZ1 - 32, PZ1 - 26)), ("D", (P0 + 30, P1 - 165, PZ0 + 26, PZ0 + 32)),
                                 ("L", (P0 + 26, P0 + 32, PZ0 + 30, PZ1 - 30))):
        a(_box(f"SM7-{k}", "led", "led", XW + 40, ya, za, XW + 50, yb, zb, "SM7 — LED na tylnym obwodzie zabudowy TV (halo na ścianie, 3 krawędzie; przerwa 15 cm na końcu płn. pod ukryty TH02), 2700 K, ściemniany", rzut=False, warstwa="O-LED"))
    a(_box("TV", "tv", "szklo_cz", XW + 104, OS - 837, 768, XW + 154, OS + 837, 1732,
           "TV Sony BRAVIA 75″ (ok. 1674 × 964 × 50 — do potwierdzenia), uchwyt płaski VESA w wycięciu zabudowy (niewidoczny), szczelina 35 mm na Ambilight DIY, oś h +1250", warstwa="W-AGD"))
    a(_box("SB-TV", "soundbar", "czarny", XW + 140, OS - 575, KH, XW + 250, OS + 575, KH + 65,
           "Soundbar pod TV (np. Sony BRAVIA Theatre Bar 8 / Sonos Arc Ultra, ok. 1150 × 110 × 65, czarny mat) stojący na blacie konsoli F4 w osi TV; zasilanie GN58 + HDMI eARC z HD01", warstwa="W-AGD"))
    # roślina na konsoli przy oknie (najlepsze światło), poza pakietem zasłony; dekoracja na końcu przy szafie
    a(_box("DON-K", "roslina_k", "donica", XW + 60, K0 + 130, KH, XW + 320, K0 + 390, KH + 800, "Roślina doniczkowa na konsoli przy oknie: doniczka ceramiczna Ø ok. 260, wys. z rośliną ok. 0,8 m", warstwa="W-MEBLE"))
    a(_box("DEK-waz", "dekor", "donica", XW + 90, K1 - 260, KH, XW + 210, K1 - 140, KH + 300, "wazon ceramiczny", rzut=False))
    for j, (h_, kol_) in enumerate(((40, "tk2"), (32, "tk3"), (36, "tk1"))):
        z0 = KH + (0, 40, 72)[j]
        a(_box(f"DEK-k{j}", "ksiazka", kol_, XW + 60, K1 - 560 + j * 6, z0, XW + 280, K1 - 330 - j * 8, z0 + h_, "książki", rzut=False))

    # ============================================================ 3. ŚCIANA ZA ŁÓŻKIEM (rev. 6, P-239) — lamele dąb F2 30 × 18 co 45, h 1,30, wieniec z LED SM8; bez filcu
    a(_box("BZ-E", "boazeria", "lam_tlo", XE - 22, YS, 40, XE, Y_ZGS, 1280, "Lamele za łóżkiem: listwy pionowe 30 × 18 co 45 w dekorze F2 na ciemnej płycie 10 i listwach 12 (razem 40), h 1300, bez filcu; gładkie pola pod osprzęt"))
    n_lam = int((Y_ZGS - YS + 15) // 45)
    y_lam = [YS + (Y_ZGS - YS - (n_lam * 45 - 15)) / 2 + 45 * q for q in range(n_lam)]
    wyc = {q: [] for q in range(n_lam)}                 # wycięcia lameli: gładkie pole osprzętu nad szafką i klocek pod kinkiet, zawsze do krawędzi lameli
    for k, yc in (("N", OS + 1493), ("S", OS - 1493)):
        for nm, pol, z0, z1, op in (("pole", 250, 540, 780, "gładkie pole nad szafką: gniazda i łączniki"), ("kk", 50, 1100, 1220, "gładki klocek pod kinkiet")):
            traf = [q for q, y in enumerate(y_lam) if y + 45 > yc - pol and y - 15 < yc + pol]
            a(_box(f"LAM-{nm}{k}", "boazeria", "dab", XE - 40, y_lam[traf[0]], z0, XE - 22, y_lam[traf[-1]] + 30, z1, op, rzut=False))
            for q in traf:
                wyc[q].append((z0, z1))
    for q, y in enumerate(y_lam):
        z = 40
        for z0, z1 in sorted(wyc[q]) + [(1280, 1280)]:
            a(_box(f"LAM{q}-{z}", "lamela", "dab", XE - 40, y, z, XE - 22, y + 30, z0, "lamela 30 × 18", rzut=False))
            z = z1
    a(_box("LAM-w", "boazeria", "dab", XE - 40, YS, 1280, XE, Y_ZGS, 1300, "wieniec 40 × 20 z profilem LED, zamyka lamele od góry (kurz)", rzut=False))
    a(_box("BZ-cok", "cokol", "cokol", XE - 30, YS, 0, XE, Y_ZGS, 40, "cień 40 mm", rzut=False))
    a(_box("SM8-E", "led", "led", XE - 30, YS + 20, 1300, XE - 10, Y_ZGS - 20, 1306, "SM8 — LED w wieńcu lameli za łóżkiem, światło na ścianę (ściemniane)", rzut=False, warstwa="O-LED"))
    # ściana z boku: jeden większy obraz na gładkiej ścianie (dekoracja, do wyboru przez inwestora)
    a(_box("OBR-r", "obraz", "dab", 16250, Y_ZGS - 22, 1000, 16950, Y_ZGS, 1900, "obraz 700 × 900 w ramie dąb", rzut=False))
    a(_box("OBR-p", "obraz", "biel", 16265, Y_ZGS - 24, 1015, 16935, Y_ZGS - 22, 1885, "passe-partout", rzut=False))
    a(_box("OBR", "obraz", "len", 16345, Y_ZGS - 26, 1115, 16855, Y_ZGS - 24, 1785, "grafika", rzut=False))

    # ============================================================ 4. ŁÓŻKO Tapirobek 180 × 200 (posiadane) + szafki nocne wiszące
    xl0, xl1 = XE - 40 - 2120, XE - 40
    yl0, yl1 = OS - 980, OS + 980
    a(_box("LOZ", "lozko", "welur", xl0, yl0, 100, xl1 - 100, yl1, 400, "Łóżko Tapirobek 180×200, Zoya 40266 (posiadane; wymiary zewn. 2120 × 1960 do pomiaru z natury)", warstwa="W-MEBLE"))
    a(_box("LOZ-mat", "materac", "posciel", xl0 + 20, yl0 + 20, 400, xl1 - 110, yl1 - 20, 620, "materac", rzut=False, warstwa="W-MEBLE"))
    a(_box("LOZ-koc", "narzuta", "len", xl0 + 10, yl0 + 10, 600, xl1 - 600, yl1 - 10, 650, "narzuta lniana", rzut=False, warstwa="W-MEBLE"))
    for yp in (OS + 480, OS - 480):
        a(_box(f"LOZ-pod{yp}", "poduszka", "posciel", xl1 - 560, yp - 380, 620, xl1 - 140, yp + 380, 760, "poduszka", rzut=False, warstwa="W-MEBLE"))
    for ya, yb in ((OS + 10, yl1), (yl0, OS - 10)):
        a(_box(f"LOZ-zag{ya}", "zaglowek", "welur", xl1 - 100, ya, 300, xl1, yb, 1150, "zagłówek 2 pola, h 1150", rzut=False, warstwa="W-MEBLE"))
    for xx in (xl0 + 60, xl1 - 160):
        for yy in (yl0 + 60, yl1 - 90):
            a(_box(f"LOZ-n{xx}{yy}", "noga", "czarny", xx, yy, 0, xx + 30, yy + 30, 100, "noga", rzut=False, warstwa="W-MEBLE"))
    for k, (ya, yb) in (("N", (OS + 1243, OS + 1743)), ("S", (OS - 1743, OS - 1243))):
        a(_box(f"SN-{k}", "szafka_noc", "dab", XE - 440, ya, 250, XE - 40, yb, 550, f"Szafka nocna wisząca {k}: 500 × 400 × 300 (h +250…+550), 2 szuflady F4 tip-on, dąb F2", warstwa="W-ZABUDOWA"))
        for zz in ((252, 398), (402, 548)):
            a(_box(f"SN-{k}-S{zz[0]}", "front", "kaszmir", XE - 445, ya + 2, zz[0], XE - 440, yb - 2, zz[1], "szuflada F4", rzut=False))
        a(_box(f"SM9{k}", "led", "led", XE - 420, ya + 20, 244, XE - 70, yb - 20, 250, f"SM9{k} — LED nocny pod szafką, czujnik ruchu PNO-{k} (tylko noc, 2 min)", rzut=False, warstwa="O-LED"))
        a(_box(f"PNO-{k}", "czujnik", "czarny", XE - 440, (ya + yb) / 2 - 15, 236, XE - 420, (ya + yb) / 2 + 15, 250, f"PNO-{k} — czujnik ruchu przypodłogowy pod szafką (wąskie pole)", rzut=False, warstwa="T-AUTOMATYKA"))
        yc = (ya + yb) / 2
        # kinkiet z ruchomą głowicą na klocku w lamelach: płytka + ramię + głowica
        a(_box(f"KK-{k}", "kinkiet", "czarny", XE - 50, yc - 40, 1120, XE - 40, yc + 40, 1200, f"{'SM2' if k == 'N' else 'SM3'} — kinkiet LED z ruchomą głowicą do czytania + rozproszone światło w górę, 2700 K, CRI ≥ 90, ściemniany — model do wyboru", rzut=False, warstwa="O-OPRAWA"))
        a(_box(f"KK-{k}-r", "kinkiet", "czarny", XE - 300, yc - 8, 1180, XE - 50, yc + 8, 1192, "ramię 250", rzut=False, warstwa="O-OPRAWA"))
        a(_box(f"KK-{k}-g", "kinkiet", "mosiadz", XE - 340, yc - 45, 1090, XE - 280, yc + 45, 1190, "głowica", rzut=False, warstwa="O-OPRAWA"))
        a(_box(f"KK-{k}-s", "led", "led", XE - 335, yc - 38, 1086, XE - 285, yc + 38, 1092, "źródło", rzut=False, warstwa="O-OPRAWA"))
    a(_box("DYW", "dywan", "dywan", xl0 - 760, OS - 1475, 0, xl0 + 1640, OS + 1475, 14, "Dywan wełniany 2400 × 2950", warstwa="W-MEBLE"))

    # ============================================================ 5. OKNO PŁD. — maskownica karnisza od ściany do ściany z LED + zasłony zaciemniające
    a(_box("KAR", "maskownica", "sufit", XW, YS, 2650, XE, YS + 160, H, "Maskownica karnisza dwuszynowego od ściany do ściany (zasłony zaciemniające + szyna na firanę), h 150, gł. 160", rzut=False))
    a(_box("SM4", "led", "led", XW + 20, YS + 150, 2644, XE - 20, YS + 158, 2650, "SM4 — LED w maskownicy karnisza (ściemniany), światło po zasłonach", rzut=False, warstwa="O-LED"))
    a(_box("ZAS-L", "zaslona", "zaslona", XW + 20, YS + 40, 20, 14240, YS + 140, 2640, "pakiet zasłony zach. (zaciemniająca, len)", warstwa="W-MEBLE"))
    a(_box("ZAS-P", "zaslona", "zaslona", 16180, YS + 40, 20, 16820, YS + 140, 2640, "pakiet zasłony wsch.", warstwa="W-MEBLE"))

    # ============================================================ 6. GARDEROBA 1.06 — od przejścia dąb, od łóżka gładka ściana w kolorze ściany z narożnikiem R = 150 mm; G01, G02
    a(_box("ZG-W", "sciana_mebl", "dab", PART_W[0], Y_ZGS + ZG_R, 40, PART_W[1], DRZWI_G[0], H, "Ściana meblowa od przejścia: dąb F2 0…2800, kieszeń drzwi 800 (zamiast SW15 przy garderobie)"))
    a(_box("ZG-W-cok", "cokol", "cokol", PART_W[0] + 10, Y_ZGS + ZG_R, 0, PART_W[0] + 18, DRZWI_G[0], 40, "cień cokołowy 40 mm (tylko płyta czołowa, kieszeń drzwi wolna)", rzut=False))
    a(_box("ZG-W2", "sciana_mebl", "dab", PART_W[0], DRZWI_G[1], 40, PART_W[1], -11119, H, "ściana meblowa — odcinek płn. do muru SW15 przy łazience"))
    a(_box("ZG-W2-cok", "cokol", "cokol", PART_W[0] + 10, DRZWI_G[1], 0, PART_W[0] + 18, -11119, 40, "cień cokołowy 40 mm (tylko płyta czołowa)", rzut=False))
    a(_box("ZG-W3", "nadproze", "dab", PART_W[0], DRZWI_G[0], 2120, PART_W[1], DRZWI_G[1], H, "nadstawka nad drzwiami (prowadnica górna)", rzut=False))
    a(_box("ZG-NAROZ", "naroznik_r", "tynk", PART_W[0], Y_ZGS, 0, PART_W[0] + ZG_R, Y_ZGS + ZG_R, H, "Zaoblony narożnik R = 150 mm w kolorze ściany (0…2800 mm), szczelina cienia 3 mm na styku z dębem ZG-W"))
    a(_box("ZG-FR", "frez", "cokol", PART_W[0] - 1, Y_ZGS + ZG_R - 1, 40, PART_W[0] + 4, Y_ZGS + ZG_R + 2, H, "szczelina cienia 3 mm: dąb | ściana", rzut=False))
    a(_box("ZG-S", "sciana_mebl", "tynk", PART_W[0] + ZG_R, Y_ZGS, 40, XE, PART_S[1], H, "Gładka ściana garderoby od strony łóżka (0…2800 mm, gr. 100: płyta GK malowana jak ściany + wełna 24 + plecy G01)"))
    a(_box("ZG-S-cok", "cokol", "cokol", PART_W[0] + ZG_R, Y_ZGS + 10, 0, XE, PART_S[1], 40, "cień cokołowy 40 mm", rzut=False))
    a(_box("DRZ-G", "drzwi", "dab", PART_W[0] + 20, DRZWI_G[0] - 20, 0, PART_W[0] + 60, DRZWI_G[1] + 20, 2100,
           "Drzwi kasetowe do garderoby 800 × 2100, bezprzylgowe dąb F2, chowane w ścianie meblowej (wytyczna inwestora)", warstwa="A-STOLARKA"))
    a(_box("LUS", "lustro", "lustro", PART_W[0] - 6, -13250, 250, PART_W[0], -12650, 2150, "Lustro 600 × 1900 na ścianie dębowej przejścia (naprzeciw szafy, 134 mm od łuku R=150)", rzut=False))
    # G01 — płd. 2060 × 600: szuflady na dole, półki z LED wyżej
    g01 = (PART_W[1], PART_S[1], XE, PART_S[1] + 600)
    a(_box("G01", "szafa_gard", "dab_jasny", g01[0], g01[1], 0, g01[2], g01[3], 2780, "G01 — zabudowa otwarta płd. 2060 × 600, 2 moduły po ok. 1 m: na dole po 4 szerokie szuflady F4, wyżej 4 półki podświetlone LED (Ga2)"))
    _wnetrze(E, "G01", g01, front="N")
    g02 = (PART_W[1], YG_N - 600, XE, YG_N)
    a(_box("G02", "szafa_gard", "dab_jasny", g02[0], g02[1], 0, g02[2], g02[3], 2780, "G02 — zabudowa otwarta płn. 2060 × 600, 2 moduły po ok. 1 m: na dole po 4 szerokie szuflady F4, wyżej 4 półki podświetlone LED (Ga1)"))
    _wnetrze(E, "G02", g02, front="S")
    return E


GARD_SZ = ((90, 330), (334, 574), (578, 818), (822, 1062))      # 4 szuflady w każdym module
GARD_POLKI = (1400, 1750, 2100, 2400)                         # półki nad szufladami, pod każdą LED
GARD_COF = 80                                                 # cofnięcie półek od lica: LED niewidoczny z przejścia, boki osłaniają światło
GARD_LED_W_M = 4.8                                            # taśma 24 V, 3000 K, CRI ≥ 90


def _wnetrze(E, nm, g, front):
    """Wnętrze zabudowy garderoby (inwestor 2026-12-26): 2 równe moduły, na dole po 4 szuflady, wyżej półki z LED pod każdą. Bez drążków (są w szafie SZ-P)."""
    x0, y0, x1, y1 = g
    yf = y1 if front == "N" else y0          # lico frontu (strona przejścia garderoby)
    yb = y0 if front == "N" else y1
    sg = 1 if front == "N" else -1
    n = 2                                    # inwestor 2026-12-26: dwa szerokie segmenty zamiast trzech
    wm = (x1 - 18 - x0) / n                  # przegrody 18, ostatnia przy oknie
    pas = lambda od, do: sorted((yf - sg * od, yf - sg * do))      # odległości od lica w głąb zabudowy
    p0, p1 = sorted((yb + sg * 20, yf - sg * GARD_COF))
    for k in range(n):
        xa, xb = x0 + k * wm, x0 + (k + 1) * wm
        E.append(_box(f"{nm}-p{k}", "przegroda", "dab_jasny", xa, min(yb, yf), 0, xa + 18, max(yb, yf), 2780, "przegroda", rzut=False))
        E.append(_box(f"{nm}-cok{k}", "cokol", "cokol", xa + 18, pas(40, 60)[0], 0, xb, pas(40, 60)[1], 80, "cokół cofnięty 40", rzut=False))
        for i, (za, zb) in enumerate(GARD_SZ):
            E.append(_box(f"{nm}-sz{k}{i}", "front", "kaszmir", xa + 20, pas(0, 18)[0], za, xb - 2, pas(0, 18)[1], zb, "szuflada F4", rzut=False))
        E.append(_box(f"{nm}-bl{k}", "polka", "dab_jasny", xa + 18, min(yb, yf), 1066, xb, max(yb, yf), 1088, "blat nad szufladami", rzut=False))
        for q, zp in enumerate(GARD_POLKI):
            E.append(_box(f"{nm}-po{k}{zp}", "polka", "dab_jasny", xa + 18, p0, zp, xb, p1, zp + 25, "półka 25", rzut=False))
            ya, yb_ = pas(GARD_COF + 20, GARD_COF + 32)
            E.append(_box(f"{nm}-led{k}{q}", "led", "led4k", xa + 30, ya, zp - 8, xb - 12, yb_, zp, f"LED {'Ga2' if nm == 'G01' else 'Ga1'} pod półką", rzut=False, warstwa="O-LED"))
        for q, zp in enumerate((1088, 1425, 1775, 2125)):          # rzeczy na półkach: złożone ubrania, buty, pudełka
            h0 = GARD_POLKI[q] - zp
            los = lambda j: ((j * 37 + k * 23 + q * 17 + (5 if nm == "G01" else 0)) % 10) / 10
            if q == 0 and k == 0:
                continue                                           # wolny blat przy gnieździe
            if q == 1 and k == (0 if nm == "G02" else 1):          # buty
                for j in range(6):
                    xc = xa + 60 + j * 155
                    for m in (0, 1):
                        ys = sorted((yf - sg * (GARD_COF + 40), yf - sg * (GARD_COF + 310)))
                        E.append(_box(f"{nm}-but{k}{j}{m}", "but", ("czarny", "tk1", "welur")[j % 3], xc + m * 66, ys[0], zp, xc + m * 66 + 58, ys[1], zp + 95, "buty", rzut=False))
                continue
            if q == 3 and k == 1:                                  # pudełka na rzeczy sezonowe
                for j in range(3):
                    xc = xa + 65 + j * 312
                    ys = sorted((yf - sg * (GARD_COF + 45), yf - sg * (GARD_COF + 400)))
                    E.append(_box(f"{nm}-pud{k}{j}", "pudelko", ("tk1", "tk3")[(j + k) % 2], xc, ys[0], zp, xc + 275, ys[1], zp + 190, "pudełko", rzut=False))
                continue
            for j in range(3):
                xc, w = xa + 70 + j * 315, 262
                ys = sorted((yf - sg * (GARD_COF + 50), yf - sg * (GARD_COF + 390)))
                for m in range(min(3 + int(los(j) * 4), int((h0 - 70) / 42))):
                    dx = 5 * ((j + m * 3 + k) % 3)
                    E.append(_box(f"{nm}-sw{k}{q}{j}{m}", "zlozone", ("tk1", "tk2", "tk3")[(j + m + k + q) % 3], xc + dx, ys[0] + dx, zp + m * 41, xc + w - dx, ys[1], zp + m * 41 + 38, "złożone", rzut=False))
    E.append(_box(f"{nm}-pe", "przegroda", "dab_jasny", x1 - 18, min(yb, yf), 0, x1, max(yb, yf), 2780, "przegroda", rzut=False))


def garderoba_led():
    """(metry taśmy, moc W) wszystkich półek G01 i G02."""
    m = sum(e["b"][3] - e["b"][0] for e in elementy() if e["typ"] == "led" and e["id"].startswith(("G01-", "G02-"))) / 1000
    return m, m * GARD_LED_W_M


# ============================================================ punkty instalacji — propozycja do Bramki 3 (nie wpisane do punkty_parter_baza.json)
YC_N, YC_S = OS + 1493, OS - 1493          # osie szafek nocnych i kinkietów
PUNKTY = [  # id, pom, rodzaj, x, y, h, opis, zmiana względem punkty_parter_baza.json
    ("SM2", "1.07", "kinkiet", XE - 40, YC_N, 1150, "kinkiet przy łóżku płn.: ruchoma głowica do czytania + światło w górę, 2700 K, CRI ≥ 90", "h 0,75 → 1,15; y −13,98 → oś szafki −13,91"),
    ("SM3", "1.07", "kinkiet", XE - 40, YC_S, 1150, "kinkiet przy łóżku płd.", "h 0,75 → 1,15; y −16,49 → oś szafki −16,89"),
    ("SM4", "1.07", "LED", XE - 20, YS + 155, 2645, "LED w maskownicy karnisza od ściany do ściany (ściemniany)", "maskownica 13,66…17,63 (było 13,86…17,42)"),
    ("SM5", "1.07", "LED", 14238, -10127, 1100, "LED nocny: cokół szafy SM5a + cokół konsoli SM5c (jedna linia), jeden zasilacz, PIR08", "dodany odcinek SM5c we wnęce cokołu konsoli"),
    ("SM7", "1.07", "LED", XW, OS + 1100, 700, "LED halo na obwodzie zabudowy TV, 2700 K, ściemniany; wypust 24 V za zabudową", "1 kanał 2700 K zamiast 2 (CCT); efekt kinowy daje Ambilight DIY z GN12"),
    ("SM8", "1.07", "LED", XE - 40, Y_ZGS - 20, 1250, "LED w wieńcu lameli za łóżkiem (ściana wschodnia), ściemniany", "NOWY — kanał zwolniony przez SM7"),
    ("SM9N", "1.07", "LED", XE - 40, YC_N, 400, "wypust 230 V za szafką płn. → zasilacz 24 V 15 W w szafce → LED pod szafką", "NOWY — zastępuje LN02 (wyjście LN02)"),
    ("SM9S", "1.07", "LED", XE - 40, YC_S, 400, "wypust 230 V za szafką płd. → zasilacz w szafce → LED pod szafką", "NOWY — to samo wyjście co SM9N"),
    ("PNO-N", "1.07", "czujnik", XE - 430, YC_N, 240, "czujnik ruchu 24 V pod szafką płn. (wąskie pole, w dół na podłogę)", "NOWY — zastępuje PNO02 (wejście PNO02)"),
    ("PNO-S", "1.07", "czujnik", XE - 430, YC_S, 240, "czujnik ruchu 24 V pod szafką płd.", "NOWY — nowe wejście DI (rezerwa RPral/IO2)"),
    ("SM10", "1.07", "LED", XW + 300, -12900, 2760, "LED wnętrza szafy 3000 K; zasilacz w górnej blendzie, kontaktrony skrzydeł", "NOWY"),
    ("GN10", "1.07", "gniazdo", XE - 40, YC_N + 170, 650, "2 × 2P+Z + USB-C nad szafką płn., w gładkim polu lameli", "h 0,75 → 0,65; nad szafką"),
    ("GN11", "1.07", "gniazdo", XE - 40, YC_S - 170, 650, "2 × 2P+Z + USB-C nad szafką płd., w gładkim polu lameli", "h 0,75 → 0,65; y −16,51 → nad szafką"),
    ("KL6", "1.07", "łącznik", XE - 40, YC_N - 170, 700, "2 klawisze nad szafką od strony łóżka: SM2, scena Dobranoc", "h 0,70; y −13,73 → −14,08"),
    ("KL7", "1.07", "łącznik", XE - 40, YC_S + 170, 700, "2 klawisze nad szafką od strony łóżka: SM3, scena Dobranoc", "y −16,87 → −16,72"),
    ("KL8", "1.07", "łącznik", XW + 600, YNP - BLENDA_N / 2, 1100, "4 klawisze przy wejściu, w stałej blendzie szafy (strona klamki D-1.07)", "BŁĄD bazy: x 15,15 w świetle drzwi 14,36…15,28"),
    ("GN58", "1.07", "gniazdo", XW, OS - 1100, 300, "2 × 2P+Z w przestrzeni kablowej konsoli (soundbar, ładowarki)", "z narożnika za donicą (zasłonięte) do konsoli"),
    ("GN12", "1.07", "gniazdo", XW, OS - 300, 1250, "RTV 3 × 2P+Z na ścianie w wycięciu zabudowy, obok uchwytu (TV, Ambilight DIY)", "y −15,25 → −15,70; h 1,20 → 1,25"),
    ("HD01", "1.07", "przepust", XW, OS + 300, 1250, "przepust w wycięciu zabudowy → przestrzeń za zabudową → konsola (HDMI, zasilanie)", "y −15,37 → −15,10"),
    ("TH02", "1.07", "czujnik", XW + 60, YR - 126, 600, "czujnik CO₂/RH/T ukryty od spodu płyty TV PTV (skraj płn. przy szafie, 94 cm od TV, niewidoczny z pokoju)", "ukryty od spodu zabudowy TV (rev. 5 — czysty bok szafy SZ-P)"),
    ("N3", "1.07", "napęd", 16260, YS, 2450, "zasilanie żaluzji fasadowej — puszka nad nadprożem przy ościeżu wsch.", "BŁĄD bazy: h 1,10, 20 mm od ościeża O4 (KP-01)"),
    ("N4", "1.07", "napęd", XW + 80, YS + 80, 2700, "zasilanie napędu karnisza w maskownicy (narożnik zach.)", "BŁĄD bazy: h 1,10 w świetle okna O4"),
    ("SM1c", "1.07", "downlight", 14920, OS + 1000, H, "tuba natynkowa 60°, wys. ok. 120 mm", "x 14,86 → 14,92, y −14,28 → −14,40 (oś łóżka + 1,00)"),
    ("SM1d", "1.07", "downlight", 14920, OS - 1000, H, "tuba natynkowa 60°, wys. ok. 120 mm", "x 14,86 → 14,92, y −16,27 → −16,40 (oś łóżka − 1,00)"),
    ("GN55", "1.06", "gniazdo", 16450, YG_N, 1200, "gniazdo w zabudowie G02 (otwarta, nad szufladami)", "h 0,30 → 1,20 — za cokołem byłoby niedostępne"),
    ("GN56", "1.06", "gniazdo", 16450, PART_S[1], 1200, "gniazdo (żelazko parowe) na ścianie meblowej w G01", "SW16 zastąpiona zabudową: y −13,25 → −13,43"),
    ("Ga1", "1.06", "LED", 15910, YG_N, 1200, "LED pod półkami G02, 3000 K; zasilacz 24 V 100 W na górnej półce G02 zasila G02 i G01; załączany razem z Ga3 czujnikiem CZ2", "kontaktrony → CZ2 (zabudowa otwarta), 60 → 100 W"),
    ("Ga2", "1.06", "LED", 15910, PART_S[1], 1200, "LED pod półkami G01, 24 V z zasilacza Ga1", "jw. — na ścianę meblową"),
    ("CZ2", "1.06", "czujnik", 16000, -12284, H, "czujnik obecności garderoby w osi przejścia, natynkowy", "y −11,63 (nad zabudową G02 — zasłonięty) → −12,28"),
    ("TS06", "1.07", "czujnik", XP, -11050, 1480, "Czujnik temperatury w zlicowanej bezramkowej osłonie szczelinowej w kolorze tynku NCS S 1502-Y50R (dyskretny, w przejściu na murowanej SW15, poza skrzydłem D-1.07); strefa LS02.Z3", "dyskretna osłona w kolorze ściany w przejściu SW15 (P-231 / rev. 5)"),
    ("LN02", "1.07", "usunięty", 16450, -13480, 250, "nocna dopuszkowa na SW16", "USUNIĘTA — zastępują ją SM9N/SM9S"),
    ("PNO02", "1.07", "usunięty", 15600, -16175, 200, "czujnik przy nogach łóżka", "USUNIĘTY — zastępują go PNO-N/PNO-S"),
]

ERGONOMIA = [  # kryterium, projekt [mm], wymagane, źródło wymagania
    ("Przejście przy szafie (przód szafy → ściana SW15)", XP - (XW + 600), "≥ 900", "skill ergonomia-wnetrz (ciąg komunikacyjny)"),
    ("Przejście przy otwartym skrzydle szafy 560", XP - (XW + 600) - 560, "≥ 600", "przejście boczne"),
    ("Szafa ↔ otwarte drzwi D-1.07 (zawiasy wsch.)", ZAWIAS_D107[0] - (XW + 600) - 44, "≥ 900", "wejście przy otwartych drzwiach"),
    ("Strona łóżka płn. (łóżko → gładka ściana ZG-S)", (YR - 40) - (OS + 980), "≥ 700", "dojście do łóżka"),
    ("Strona łóżka płd. (łóżko → zasłony)", (OS - 980) - (YS + 140), "≥ 700", "dojście do łóżka i okna"),
    ("Nogi łóżka → konsola TV", (XE - 40 - 2120) - (XW + 350), "≥ 900", "ciąg przed łóżkiem"),
    ("Przejście garderoby (G01 ↔ G02)", (YG_N - 600) - (PART_S[1] + 600), "≥ 1000", "szuflady 500 + osoba"),
    ("Światło drzwi kasetowych do garderoby", DRZWI_G[1] - DRZWI_G[0], "≥ 700", "garderoba prywatna"),
    ("Odległość oczu z łóżka od ekranu 75″", (XE - 40 - 300) - (XW + 154), "2300–3800", "kąt widzenia 27–36°"),
]


def szafa_wnetrze():
    """Wnętrze szafy w przejściu (tylko rysunek „fronty zdjęte”): 3 pary skrzydeł po 1120 mm od strony sypialni:
    para 1 — drążek długi (płaszcze, sukienki); para 2 — półki + 4 szuflady wewnętrzne; para 3 — drążki podwójne (koszule, spodnie)."""
    E = []
    x0, x1 = XW + 18, XW + 564                       # wnętrze korpusu (plecy 18, fronty od 582)
    y = YR
    pary = [("dlugi", 1120), ("polki", 1120), ("podwojny", 1120)]
    for k, (typ, w) in enumerate(pary):
        ya, yb = y + (18 if k == 0 else 9), y + w - (9 if k < 2 else 0)
        E.append(_box(f"SZW-top{k}", "polka", "biel", x0, ya, 2380, x1, yb, 2398, "półka górna h 2380", rzut=False))
        if typ == "dlugi":
            E.append(_box(f"SZW-dr{k}", "drazek", "czarny", x0 + 250, ya, 2270, x0 + 280, yb, 2300, "drążek h 2,28 — odzież długa 1,60", rzut=False))
            E.append(_box(f"SZW-po{k}", "polka", "biel", x0, ya, 600, x1, yb, 618, "półka na buty h 0,60", rzut=False))
        elif typ == "polki":
            for i, (za, zb) in enumerate(((100, 280), (290, 470), (480, 660), (670, 850))):
                E.append(_box(f"SZW-sz{i}", "szuflada", "kaszmir", x0 + 40, ya + 20, za, x1 - 20, yb - 20, zb, "szuflada wewnętrzna 180, pełny wysuw", rzut=False))
            for zp in (1250, 1600, 1950):
                E.append(_box(f"SZW-p{zp}", "polka", "biel", x0, ya, zp, x1, yb, zp + 18, "półka", rzut=False))
            E.append(_box("SZW-p900", "polka", "biel", x0, ya, 900, x1, yb, 918, "półka", rzut=False))
        else:
            for zr in (2270, 1170):
                E.append(_box(f"SZW-dr{k}{zr}", "drazek", "czarny", x0 + 250, ya, zr, x0 + 280, yb, zr + 30, f"drążek h {zr / 1000:.2f}".replace(".", ","), rzut=False))
            E.append(_box(f"SZW-po{k}", "polka", "biel", x0, ya, 1200, x1, yb, 1218, "półka pośrednia", rzut=False))
        if k:
            E.append(_box(f"SZW-prz{k}", "przegroda", "biel", x0, y - 9, 80, x1, y + 9, 2780, "przegroda 18", rzut=False))
        y += w
    E.append(_box("SZW-bl", "przegroda", "biel", x0, YNP - BLENDA_N - 18, 80, x1, YNP - BLENDA_N, 2780, "przegroda za blendą (puszka KL8 + kable LED)", rzut=False))
    return E
