# -*- coding: utf-8 -*-
"""Arkusze rewizji P2 (A2), część 2: P2-08 witryna i kieszeń zasłony, P2-09 kącik kawowy i lodówka, P2-10 ukryte drzwi spiżarni, P2-11 spiżarnia, P2-12 zabudowa pod schodami, P2-13 stacja robota."""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import kinematyka, rzuty as R
from .arkusze import _rozw
from .arkusze_kuchnia import cm, przekroj_k, uwagi
from .arkusze_kuchnia2 import rysuj_poziomy
from .arkusze_p2 import BR, DEK, L_, NP, _tab_agd, _tab_moduly, ark, b, plan, w2, wstaw
from .ksztalt import Obiekt


def tytul(r, t, p, s, h=2.8):
    r.tekst(t + f"   1:{s}", p, h, s, "L", gr=True)


def okno_poz(r, m, z, ok, D, s, x, y, tyt, bez=(), zapas=(0, 0, 0, 0)):
    """Przekrój poziomy na wysokości z w prostokącie ok; D — przesunięcie w modelu; (x, y) — lewy dolny róg rzutni na arkuszu; zapas [mm modelu] L, D, P, G."""
    rysuj_poziomy(r, m, z, ok, D, s, bez=bez)
    a = (ok[0] - zapas[0] + D[0], ok[1] - zapas[1] + D[1], ok[2] + zapas[2] + D[0], ok[3] + zapas[3] + D[1])
    r.rzutnia(x, y, (a[2] - a[0]) / s, (a[3] - a[1]) / s, ((a[0] + a[2]) / 2, (a[1] + a[3]) / 2), s)
    r.pt(tyt + f"   1:{s}", x, y + (a[3] - a[1]) / s + 1.5, 2.8, gr=True)
    return (a[2] - a[0]) / s, (a[3] - a[1]) / s


def przek(r, m, T, s, tyt, p0, rot, L, gl, pion, poz, odn, z=(-290, 3000), bez=(), xo=None, j="cm", wylacz=()):
    """Przekrój pionowy z widokiem w głąb, wymiarami i odnośnikami z prawej strony."""
    przekroj_k(r, m, T, s, p0, rot, L, z, gl, bez=bez, wylacz_tlo=wylacz)
    r.tekst(tyt + f"   1:{s}", (T[0], T[1] + z[1] + 4 * s), 2.6, s, "L", gr=True)
    if pion:
        r.wymiary([T[1] + v for v in pion], T[0] - 6 * s, s, "y", T[0] - 1 * s, j=j)
    if poz:
        r.wymiary([T[0] + v for v in poz], T[1] + z[0] - 6 * s, s, "x", T[1] + z[0], j=j)
    xo = L + 7 * s if xo is None else xo
    for q, yy, t in odn:
        r.odnosnik((T[0] + q[0], T[1] + q[1]), (T[0] + xo, T[1] + yy), t, s)


# ================================================================= P2-08 witryna i kieszeń zasłony
def p08(m):
    r = ark("P2-08", "Wariant W1: witryna i kieszeń na zasłonę", "Kolejność od ściany: zasłona – ścianka-ekran – witryna – blat – małe AGD; przekroje przez model 3D; wymiary w cm", BR, "1:10, 1:20", m)
    s = 10
    ok = (4450, -13460, 6080, -11980)
    D = (0, 0)
    okno_poz(r, m, 1500, ok, D, s, 24, 226, "Rzut +1,50", bez=("K-HOKER1", "K-HOKER2", "K-HOKER3"), zapas=(290, 110, 10, 20))
    for c in m.el("K-O6").czesci:                                              # zasłona w kieszeni — fala z modelu
        if c.mat == "T1":
            r.lam([tuple(q[:2]) for q in c.V[np.abs(c.V[:, 2] - c.V[:, 2].min()) < 1]], "W-MEBLE", lineweight=25)
    r.linie(m.el("B-KC").czesci[0].sylwetka("z").intersection(box(*ok)).boundary.difference(box(*ok).boundary.buffer(2)), "A-NAD", lineweight=30)
    W = r.wymiary
    W([-13185, -13015, -12955, -12055], 4370, s, "y", 4558)
    W([4558, 4980, 5200, 5558], -12020, s, "x", -12060, strona=-1)
    W([4576, 5558], -13500, s, "x", -13200, strona=-1)
    for t, p, kk in ((["zasłona zsunięta:", "pakiet 85 × 12 cm"], (5050, -13103), [60, 75, 90]), (["blenda EKR-2", "na magnesach"], (4567, -13100), [160, 170, 180]), (["GN81 h 110"], (4770, -12950), [80, 90]), (["plecy F2 pełne"], (4990, -12700), [180]), (["2 szyby przesuwne", "6 mm ESG"], (5195, -12700), [0]),
                     (["blat 36 cm", "przed hokerem"], (5380, -12250), [0, 20]), (["światło O6 od x 5,82"], (5820, -13220), [60, 80])):
        r.opis(t, p, s, 1.9, "X-OPISY", 5, None, kier=kk, maxr=60)
    r.linia((4600, -13103), (6075, -13103), "A-OSIE")
    # przekroje 1:20
    s = 20
    T = (6000, 0)
    przek(r, m, T, s, "1–1  Wzdłuż półwyspu: ściana – zasłona – ekran – witryna", (5090, -13500), 90, 2050, 700, [0, 890, 910, 2200, 2650, 2800], [60, 300, 315, 485, 545, 1445, 2050],
          [((400, 2450), 2700, "zasłona do posadzki, fala 12 cm"), ((515, 2500), 2560, "ścianka-ekran 6 cm do stropu"), ((1000, 2190), 2330, "wieniec F2, góra +2,20"), ((1000, 1774), 1850, "półki szklane 8 mm"), ((1440, 1500), 1500, "bok szklany 8 mm"), ((1200, 900), 1050, "blat B1 240 × 100"), ((494, 600), 640, "panel płd. F2 na całą szerokość"), ((900, 400), 420, "szafka KC-3, szuflady od kuchni")], bez=("K-HOKER1", "K-HOKER2", "K-HOKER3"), z=(-110, 2850))
    r.rzutnia(216, 225, 190, 163, (T[0] + 1480, 1370), s)
    T = (12000, 0)
    przek(r, m, T, s, "2–2  W poprzek: kuchnia – AGD – witryna – hoker", (4300, -12606), 0, 1950, 650, [0, 890, 910, 1560, 2200, 2800], [258, 680, 900, 1258, 1300, 1950],
          [((690, 2000), 2350, "plecy F2 w kolorze frontów — zasłaniają AGD"), ((870, 1900), 2050, "szkło od jadalni, LED Ku5 przy plecach"), ((560, 1050), 1330, "opiekacz, blender: 42 cm blatu"), ((1150, 905), 1080, "36 cm blatu dla hokera"), ((1500, 650), 700, "hoker 65"), ((1050, 450), 420, "na kolana 38 × 89 cm")], z=(-110, 2850))
    r.rzutnia(216, 60, 190, 163, (T[0] + 1480, 1370), s)
    x, w = 410, 174
    y = wstaw(r, "W1_d_zaslona_zsunieta", x, 386, 86, "Zasłona zsunięta")
    wstaw(r, "W1_e_zaslona_rozsunieta", x + 88, 386, 86, "Zasłona rozsunięta")
    zs = m.ar["karnisze"]["K-O6"]["zaslona"]
    wi = [["Szyna", f"od x 4,65 do 8,96 m — {(zs['do'] - zs['od']) / 1000:.2f} m, zasłania okno od x 5,50".replace(".", ",")], ["Pakiet", "23 cm na 1 m zasłoniętej szyny (3,46 m) + 5 cm = 85 cm (Silent Gliss, rozstaw 60 mm)"], ["Głębokość fali", "10–12 cm; oś szyny 8,2 cm od ściany (min. 8)"], ["Kieszeń", "17 × 98 cm w świetle; luz 2–3 cm z każdej strony fali"], ["Wjazd", "od strony okna, bez drzwiczek — zasłona nie ociera"],
          ["Czyszczenie", "zasłonę wysunąć na okno, odkurzacz od wschodu; panel EKR-2 od kuchni zdejmowany"], ["Demontaż", "wypinanie ślizgów przy oknie, gdy zasłona jest rozsunięta"], ["Napęd N8", "w kieszeni pod stropem, dostęp po zdjęciu EKR-2"], ["Okno O6", "całe światło 300 cm wolne; klamka i skrzydło HS bez przeszkód"]]
    y = r.tabela(x, y - 4, [("Element", 28), ("Rozwiązanie", w - 28)], wi, 2.0, .9, "KIESZEŃ ZASŁONY")
    wi = [["Gabaryt", "90 × 22 × 129 cm, góra +2,20"], ["Od jadalni", "2 szyby przesuwne bez ram, 2 półki szklane, cienka krawędź F2 18 mm"], ["Od kuchni", "pełna płyta F2 — tło dla AGD"], ["Światło Ku5", "2 profile pionowe w narożach, 2700 K, ściemniane; można pominąć"], ["Mocowanie", "śruby przez blat do KC-3 i do ścianki-ekranu"], ["Masa", "ok. 45–55 kg ze szkłem (szacunek)"]]
    y = r.tabela(x, y - 4, [("Witryna", 28), ("Rozwiązanie", w - 28)], wi, 2.0, .9, "WITRYNA KW-1")
    uwagi(r, 24, 214, 176, ["1. Ścianka-ekran: ruszt stalowy 40 mm, płyta 10 mm z obu stron, szpachla i farba jak ściana. Dołem oparta na blacie nad panelem płd., górą do stropu; przenosi witrynę w poziomie.",
                            "2. Kieszeń leży poza obrysem blatu 240 × 100 — o tyle (17 cm) węższe jest wejście do kuchni niż w W2.",
                            "3. Zasłona musi być jednoczęściowa; przy dwuczęściowej kieszeń mieści tylko zachodnią połowę (ok. 43 cm), a druga stoi przy filarze wschodnim jak w W2.",
                            "4. Mniejsza witryna zamiast dotychczasowej: głębokość 22 zamiast 35 cm, stoi w głębi blatu, nie kończy półwyspu jak szafa. Widok na kuchnię zasłania na 90 z 240 cm.",
                            "5. Parametry zasłony policzone dla systemu wzorcowego — po wyborze tkaniny i szyny sprawdzić pakiet próbką."], 2.1, odst=1.0)
    wstaw(r, "W1_b_od_stolu", 24, 150, 176, "Witryna od jadalni")
    wstaw(r, "W1_c_od_zlewu", 410, y - 4, 96, "Plecy witryny od kuchni")
    return r


# ================================================================= P2-09 kącik kawowy i lodówka
def p09(m):
    r = ark("P2-09", "Kącik kawowy i lodówka", "Rzut i przekroje przez model 3D; odstępy lodówki wg instrukcji Haier HTW7720DNGB (model zastępczy do potwierdzenia); wymiary w cm", BR, "1:10, 1:20", m)
    s = 10
    ok = (2560, -10480, 4800, -8850)
    okno_poz(r, m, 1000, ok, (0, 0), s, 24, 206, "Rzut +1,00", zapas=(40, 120, 10, 10))
    g = m.el("B-KA").czesci[0].sylwetka("z").intersection(box(*ok))
    r.linie(g.boundary.difference(box(*ok).boundary.buffer(2)), "W-ZABUDOWA", lineweight=18)
    for i in ("KK-1", "KK-2"):
        r.linie(unary_union([c.sylwetka("z") for c in m.el(i).czesci]).envelope.boundary, "A-NAD", lineweight=30)
    W = r.wymiary
    W([2803, 3060, 3200, 3236.5, 3423.5, 3761], -9790, s, "x", -9637, strona=-1)
    W([3780, 3880, 4580, 4680], -9900, s, "x", -9750, strona=-1)
    W([-9750, -9615, -9075, -8975], 4755, s, "y", 4680, strona=-1)
    W([-9637, -9375, -8975], 3700, s, "y")
    W([-10120, -9455], 2740, s, "y", strona=-1)
    r.m.add_arc((3884, -9687), 700, 180 + 75, 360, dxfattribs={"layer": "A-OTWIERANIE"})
    for t, p, kk in ((["ekspres Solis"], (3330, -9200), [80, 90, 60]), (["młynek"], (3130, -9120), [100, 120]), (["czajnik, GN80"], (2760, -9850), [0, 340]), (["GN24: 4 gniazda h 110"], (3590, -9000), [270, 260, 280]), (["tacka, kubki"], (2950, -9300), [270, 250]), (["T-0.2 w okładzinie Ś7"], (2720, -9300), [100, 90, 120]),
                     (["drzwi lodówki, zawias lewy"], (4230, -9720), [270]), (["szafki górne (linia przer.)"], (3500, -9375), [290, 270])):
        r.opis(t, p, s, 1.9, "X-OPISY", 4, None, kier=kk, maxr=60)
    s = 20
    T = (6000, 0)
    przek(r, m, T, s, "1–1  Kącik kawowy", (3330, -9950), 90, 1250, 420, [0, 910, 1231, 1560, 2200, 2780, 2800], [313, 575, 975, 1110],
          [((620, 2500), 2600, "nadstawka, klapa"), ((700, 1900), 2100, "kubki, kawa; drzwi"), ((590, 1556), 1760, "LED Ku6 w spodzie, 91 cm"), ((960, 1300), 1500, "Ś7, gniazda GN24"), ((800, 1150), 1260, "Solis h 32; 33 cm wolne na zbiornik wody"), ((700, 900), 1020, "blat 66 cm, 26 cm przed szafką górną"), ((500, 500), 520, "KD-1: 3 szuflady NL 50")], z=(-110, 2900))
    r.rzutnia(264, 222, 148, 166, (T[0] + 1140, 1385), s)
    T = (12000, 0)
    przek(r, m, T, s, "2–2  Lodówka", (4230, -10050), 90, 1350, 420, [0, 2006, 2200, 2780, 2800], [300, 435, 975, 1075, 1210],
          [((700, 2500), 2600, "nadstawka, GN18 h 240"), ((600, 2100), 2260, "wylot powietrza 19 cm, otwarty od frontu"), ((1020, 1500), 1760, "10 cm od ściany"), ((350, 1300), 1300, "drzwi 13,5 cm przed licem frontów"), ((700, 700), 800, "Haier 70 × 67,5 × 200,6"), ((400, 60), 320, "brak cokołu — wlot powietrza dołem")], z=(-110, 2900))
    r.rzutnia(414, 222, 170, 166, (T[0] + 1310, 1385), s)
    wi = [["Boki", "≥ 10 cm", "10,0 cm", "wnęka 90 cm, wyłożenie ciemnym laminatem"], ["Góra", "≥ 10 cm", "19,4 cm", "szczelina otwarta do kuchni"], ["Tył", "10 cm (D4)", "10,0 cm", "drzwi wystają 13,5 cm przed fronty"], ["Drzwi otwarte", "119,9 cm szer. (W3)", "wolne", "zawias lewy; sprawdzone do 105°"], ["Głęb. z otwartymi drzwiami", "132,2 cm (D3)", "wolne", "przejście przy półwyspie: W1 71, W2 78 cm przy 90°"],
          ["Szuflady zamrażarki", "pełny wysuw", "48 cm", "do półwyspu 38 cm (W1), 56 cm (W2)"], ["Serwis", "wysunięcie całości", "tak", "bez demontażu zabudowy; próg brak"], ["Zabudowa", "„nie do zabudowy”", "wnęka otwarta", "żadnego frontu na urządzeniu"]]
    x = 264
    y = r.tabela(x, 212, [("Lodówka", 44), ("Wymóg producenta", 44), ("W projekcie", 30), ("Uwagi", 202)], wi, 2.1, .9, "LODÓWKA — ODSTĘPY I DOSTĘP")
    wi = [["Ekspres: zbiornik wody", "33 cm nad ekspresem — wyjęcie do góry bez przesuwania"], ["Młynek: dosypanie ziarna", "24 cm nad pokrywą"], ["Miejsce robocze", "34 cm obok ekspresu + 23 cm przed nim + 67 cm przy czajniku"], ["Kilka osób naraz", "ekspres na ścianie płn., czajnik na ciągu zach.; lodówka otwiera się od kącika"], ["Prąd", "GN24 sam na RA-Q24 (ok. 1,9 kW), czajnik na RA-Q09 (2,2 kW) — można włączyć razem"], ["Światło", "Ku6 800 lm/m + oprawa Ku1e"]]
    y = r.tabela(x, y - 4, [("Kącik kawowy", 44), ("Sprawdzenie", 130)], wi, 2.0, .9)
    uwagi(r, 24, 198, 232, ["1. Trzpień T-0.2 zostaje: nad blatem w okładzinie Ś7, wyżej w fornirze. Kącik traci przez niego tylko 14,8 × 48 cm w samym narożniku.", "2. Przy drzwiach lodówki otwartych szerzej niż 90° górna szuflada kawowa KD-1 nie wysunie się w całości.",
                            "3. Lodówka: numer HTW7720DNGB odpowiada opisowi (70 cm, czarne szkło, jedne drzwi). Potwierdzić z tabliczki znamionowej — od modelu zależą odstępy i podział frontów."], 2.1, odst=1.0)
    wstaw(r, "04_kacik_kawowy", 24, 164, 128, "Kącik kawowy")
    wstaw(r, "05_lodowka_otwarta", 155, 164, 104, "Lodówka otwarta, zawias lewy")
    wstaw(r, "03_wysoka_zabudowa", 264, y - 4, 134, "Kolejność: kącik – lodówka – drzwi – piekarnik")
    return r


# ================================================================= P2-10 drzwi ukryte
def p10(m):
    r = ark("P2-10", "Ukryte wejście do spiżarni", "Skrzydło w licu zabudowy, otwierane do kuchni; zawiasy po stronie piekarnika; zdjęcie referencyjne inwestora nie dotarło — rozwiązanie wg opisu słownego", BR, "1:1, 1:5, 1:20", m)
    s = 20
    ok = (3680, -11000, 6680, -8780)
    plan(r, m, s, posadzki=False, bez=DEK, x=24, y=270, okno=ok, osie=False)
    R_ = {(i, n): f for i, n, _r, _o, f in kinematyka.ruchy(m)}
    kat = next(q for q in m.zb["ciagi"]["KB"]["moduly"] if q["id"] == "KB-2")["drzwi"]["kat"]
    for a in (45, 90, kat):
        g = unary_union([c.sylwetka("z") for c in R_["KB-2", 0](a / kat)])
        r.wypelnij(g, {45: (246, 232, 214), 90: (240, 214, 184), kat: (222, 182, 138)}[a])
        r.linie(g.boundary, "A-OTWIERANIE", lineweight=35)
        c = g.centroid
        r.tekst(f"{a}°", (5520 + 900 * math.cos(math.radians(180 + a)), -9618 + 900 * math.sin(math.radians(180 + a))), 2.2, s, "MC", "X-OPISY", gr=True, tlo=True)
    r.wymiary([4720, 5520], -9180, s, "x")
    r.wymiary([b(m, "B-KC")[3], -9615], 4640, s, "y", strona=1)
    for t, p, kk in ((["lodówka"], (4230, -9330), [90]), (["piekarnik"], (5860, -9330), [90]), (["tablet i KL25", "dostępne"], (6320, -9640), [270, 300])):
        r.opis(t, p, s, 1.9, "X-OPISY", 2, None, kier=kk, maxr=60, gr1=False)
    # detale poziome 1:1
    s = 1
    D = (20000, 0)
    ok = (5462, -9640, 5592, -9558)
    okno_poz(r, m, 1500, ok, D, s, 192, 290, "A  Zawias — rzut", zapas=(0, 10, 4, 4))
    xz, yz = D[0] + 5517, -9618
    r.m.add_circle((xz, yz), 2.4, dxfattribs={"layer": "A-OTWIERANIE"})
    for q, yy, t in (((5490, -9606), -9632, "front F2 19"), ((5490, -9585), -9563, "rdzeń 21"), ((5540, -9600), -9563, "ościeże 40, F2")):
        r.linia((D[0] + q[0], q[1]), (D[0] + q[0], yy), "X-OPISY", lineweight=9)
        r.tekst(t, (D[0] + q[0], yy + (2.6 if yy > -9600 else -2.6)), 1.9, s, "MC", tlo=True)
    r.wymiary([D[0] + v for v in (5517, 5520, 5560)], -9645, s, "x", -9616, j="mm", strona=-1)
    ok = (4652, -9640, 4782, -9558)
    D2 = (20400, 0)
    okno_poz(r, m, 1500, ok, D2, s, 330, 290, "B  Zamek i pochwyt — rzut", zapas=(0, 10, 4, 4))
    for q, yy, t in (((4700, -9600), -9563, "ościeże 40 = bok wnęki lodówki"), ((4722, -9606), -9632, "pochwyt w krawędzi skrzydła"), ((4760, -9585), -9571, "uszczelka, odbój")):
        r.linia((D2[0] + q[0], q[1]), (D2[0] + q[0], yy), "X-OPISY", lineweight=9)
        r.tekst(t, (D2[0] + q[0] + (12 if "bok" in t else 8 if "pochwyt" in t else 0), yy + (2.6 if yy > -9600 else -2.6)), 1.9, s, "MC", tlo=True)
    # detale pionowe 1:5
    s = 5
    T = (24000, 0)
    przek(r, m, T, s, "C  Góra skrzydła", (5120, -9760), 90, 420, 300, [], [145, 164, 185], [((154, 2200), 2230, "szczelina 3 mm"), ((155, 2150), 2110, "front 19 + rdzeń 21"), ((154, 2250), 2275, "panel stały F2"), ((250, 2208), 2190, "podsufitka ościeża 18")], z=(2080, 2300), j="mm", xo=470)
    r.rzutnia(192, 206, 150, 66, (T[0] + 330, 2190), s)
    T = (26000, 0)
    przek(r, m, T, s, "D  Dół skrzydła", (5120, -9760), 90, 420, 300, [10, 101.5], [145, 164, 185], [((154, 140), 170, "linia cokołu +10 cm"), ((170, 60), 100, "rdzeń cofnięty 19 mm"), ((175, 5), 30, "szczelina 10 mm: dopływ powietrza do 1.13")], z=(-60, 190), j="mm", xo=470)
    r.rzutnia(344, 206, 160, 66, (T[0] + 350, 60), s)
    x, w = 480, 104
    wi = [["Skrzydło", "79,4 × 218,8 × 4,0; front F2 19 mm na rdzeniu drzwiowym 21 mm; ok. 35–40 kg"], ["Zawiasy", "3 × ukryte 3D, min. 80 kg, np. Simonswerk TECTUS TE 540 3D A8 (100 kg, 180°, okładzina do 8 mm) — dobór z producentem drzwi"], ["Ościeże", "płyty 40 mm po obu stronach, kotwione do ściany i słupka"], ["Zamek", "magnetyczny, bez klamki; pochwyt na całej wysokości dłoni w wolnej krawędzi"], ["Ogranicznik", "górny z hamulcem, 150°"],
          ["Szczeliny", "3 mm boki i góra, 10 mm dół"], ["Wentylacja", "79 cm² pod skrzydłem przy wywiewie 20 m³/h (0,7 m/s)"], ["Próg", "brak"]]
    y = r.tabela(x, 386, [("Element", 20), ("Opis", w - 20)], wi, 2.0, .9, "BUDOWA I OKUCIA")
    wi = [["Na zewnątrz, zawias wsch.", "wybrane", "skrzydło odkłada się przed piekarnik; wejście od strony kuchni wolne; lodówka bez kolizji"], ["Na zewnątrz, zawias zach.", "odrzucone", "skrzydło uderza w drzwi lodówki wysunięte 13,5 cm; otwiera się tylko do ok. 90° i dzieli kuchnię"], ["Do środka (P1)", "rezerwa", "zabiera 0,6 m² podłogi spiżarni i zasłania regał albo blat; w kuchni nic nie blokuje"], ["Przesuwne w ścianie", "odrzucone", "ściana 12 cm, obok trzpienie i wnęka lodówki"], ["Dwa skrzydła po 40", "możliwe", "wystają tylko 40 cm, ale lewe blokuje lodówka; widoczny dodatkowy podział"]]
    y2 = r.tabela(24, 196, [("Sposób otwierania", 42), ("Ocena", 20), ("Dlaczego", 218)], wi, 2.1, .9, "ANALIZA OTWIERANIA")
    pr = {k: dict(kinematyka.przejscia(v)) for k, v in (("W1", m), ("W2", w2()))}
    n90, n150 = "drzwi spiżarni otwarte 90°", f"drzwi spiżarni odstawione {kat}°"
    uwagi(r, 24, y2 - 3, 280, [f"1. Wejście do kuchni przy skrzydle 90°: W1 {L_(pr['W1'][n90])} cm, W2 {L_(pr['W2'][n90])} cm — na chwilę zablokowane. Odstawione na 150°: W1 {L_(pr['W1'][n150])} cm, W2 {L_(pr['W2'][n150])} cm.",
                              "2. Skrzydło zatrzymuje ogranicznik na 150°, 3 cm przed frontem i uchwytem piekarnika. Nie odstawiać przy gorącym piekarniku.",
                              "3. Front skrzydła: ten sam arkusz forniru co panel nad drzwiami. Górna krawędź na +2,20, dolne 10 cm cofnięte — linia cokołu biegnie przez drzwi bez przerwy.",
                              "4. Z przodu nie widać klamki ani zawiasów. Widoczna różnica: ościeża 4 cm po bokach.",
                              "5. Po otrzymaniu zdjęcia referencyjnego sprawdzić sposób otwierania, podział frontu i pochwyt."], 2.1, odst=1.0)
    for j, (n, t) in enumerate((("06a_spizarnia_zamknieta", "Zamknięte"), ("06b_spizarnia_uchylona", "45°"), ("07_spizarnia_otwarta", "Otwarte, odstawione na 150°"))):
        wstaw(r, n, 24 + j * 113, 114, 110, t)
    return r


# ================================================================= P2-11 spiżarnia
def p11(m):
    s = 25
    r = ark("P2-11", "Spiżarnia 1.13 — rzut, cztery ściany, przekroje", "Widoki z modelu 3D; zapasy pokazane przykładowo; wymiary w cm", BR, "1:25", m)
    kon = [("Q1", dict(dol=[0, 10, 608, 1207, 1805], piony=[[0, 380, 730, 1080, 1430, 1780, 2130, 2480, 2800]], numery=[("31", (300, 1250)), ("31", (900, 1250))])),
           ("Q2", dict(dol=[0, 405, 925, 945, 1865, 1885, 2270, 2570], piony=[[0, 470, 890, 910, 1560, 1900, 2240, 2800]], numery=[("32", (790, 700)), ("32", (1560, 700))])),
           ("Q3", dict(dol=[0, 625, 1190, 1225, 1775, 1810], piony=[[0, 320, 600, 890, 910, 1560, 1900, 2240, 2800]], numery=[("33", (910, 480)), ("34", (1500, 480)), ("35", (1500, 1080)), ("37", (1015, 1500)), ("36", (585, 1400))])),
           ("Q4", dict(dol=[0, 785, 1585, 1605, 1920, 2570], piony=[[0, 2220, 2350, 2800]], numery=[]))]
    x = 24
    for i, (k, kw) in enumerate(kon):
        T = (i * 5000, 0)
        _rozw(r, m, k, T, s, pomy=("1.13",), lancuch_pkt=False, rzedne=[], **kw)
        if k == "Q4":                                                         # otwór drzwi D4 w ścianie (s liczone od ściany wsch.)
            r.lam([(T[0] + 785, 0), (T[0] + 785, 2220), (T[0] + 1585, 2220), (T[0] + 1585, 0)], "A-STOLARKA", True, lineweight=35)
            r.opis(["D4 80 × 222", "skrzydło otwiera się", "do kuchni"], (T[0] + 1185, 1300), s, 1.8, "X-OPISY", 1, None, kier=[90])
            r.opis(["pion S1", "rewizja"], (T[0] + 1762, 1500), s, 1.8, "X-OPISY", 1, None, kier=[90])
        L = (1810, 2570, 1810, 2570)[i]
        w = (L + 360) / s + 22
        r.rzutnia(x, 230, w, 158, (T[0] + L / 2 + (60 if i < 2 else -60) - 180, 1300), s)
        x += w + 3
    # rzut
    ok = (3500, -9000, 6520, -6640)
    D = (0, -20000)
    rysuj_poziomy(r, m, 1100, ok, D, s)
    for i in ("B-P",):
        r.linie(affinity.translate(m.el(i).ob.obrys("z").boundary, *D), "W-ZABUDOWA", lineweight=18)
    for i in ("PN1", "PN2", "PE1"):
        r.linie(affinity.translate(m.el(i).ob.obrys("z").boundary, *D), "A-NAD")
    W = r.wymiary
    W([D[0] + v for v in (3735, 4135, 5685, 6305)], D[1] - 8205, s, "x")
    W([D[1] + v for v in (-8825, -7615, -7015)], 5500, s, "y", strona=-1)
    W([D[0] + v for v in (3735, 4385, 4700, 4720, 5520, 6305)], D[1] - 9080, s, "x", D[1] - 8960, strona=-1)
    for n, p in (("31", (3940, -7900)), ("32", (4500, -7400)), ("35", (6080, -8510)), ("37", (6000, -8030)), ("36", (6000, -7560)), ("34", (5790, -8730))):
        r.numer(n, (p[0] + D[0], p[1] + D[1]), s, 2.4, 2.0)
    r.opis(["pion S1"], (4540, -8760 + D[1]), s, 1.8, "X-OPISY", 4, None, kier=[60, 45, 30])
    r.rzutnia(24, 78, 136, 122, (5010, D[1] - 7930), s)
    r.pt("Rzut +1,10   1:25", 24, 202, 2.8, gr=True)
    T = (22000, 0)
    przek(r, m, T, s, "1–1  Przez urządzenia, widok na północ", (5600, -8510), 0, 850, 700, [0, 850, 910, 1200, 1560, 1900, 2240, 2376, 2800], [85, 405, 705], [((550, 2300), 2600, "bieg schodów w narożu od +2,38 (P-18)"), ((550, 1560), 1720, "półka +1,56; 36 cm nad mikrofalówką"), ((400, 1050), 1300, "mikrofalówka"), ((300, 900), 950, "blat 62 cm"), ((300, 500), 560, "lodówka podblatowa 85")], z=(-110, 2900))
    r.rzutnia(164, 64, 118, 142, (T[0] + 1020, 1350), s)
    x, w = 288, 296
    wi = []
    tot = 0
    for n, ids, gl in (("Regał zachodni PW, 7 poziomów", ("PW-1", "PW-2", "PW-3"), 393), ("Półki nad blatem (3 poziomy)", ("PE1", "PN1", "PN2"), 300), ("Pod blatem: półki, narożnik", ("PN-1", "PN-2", "PN-3", "PE-1"), 550)):
        mb = 0
        for c in m.zb["ciagi"].values():
            for q in c["moduly"]:
                if q["id"] in ids:
                    mb += (q["szer"] - 36) / 1000 * (len(q["polki"]) + 1)
        for k, p in m.zb["polki"].items():
            if k in ids:
                a = p["rect"]
                mb += max(a[2] - a[0], a[3] - a[1]) / 1000 * len(p["z"])
        tot += mb
        wi.append([n, f"{L_(mb, 1)} m", f"{gl / 10:.0f} cm", f"{L_(mb * gl / 1000, 1)} m²"])
    wi.append(["Razem półki", f"{L_(tot, 1)} m", "", ""])
    y = r.tabela(x, 206, [("Pojemność", 70), ("Długość", 22), ("Głęb.", 18), ("Powierzchnia", 24)], wi, 2.1, .9, "POJEMNOŚĆ")
    wi = [["AirFryer", "2,0 kW, GN28 / Q26", "65 cm nad blatem, 14 cm z tyłu"], ["Mikrofalówka", "1,3 kW, GN29 / Q27", "36 cm nad obudową"], ["Robot planetarny", "1,0 kW, GN29 / Q27", "dostęp od góry: 65 cm od blatu do półki"], ["Rezerwa", "GN83 / Q26", "blat 54 cm na zach. od okna"], ["Mała lodówka", "0,2 kW, GN27 / Q08", "drzwi do środka pomieszczenia, 155 cm wolnej podłogi"]]
    r.tabela(x + 138, 206, [("Urządzenie", 32), ("Zasilanie", 42), ("Dostęp", w - 138 - 74)], wi, 2.0, .9, "URZĄDZENIA")
    uwagi(r, x, y - 12, 112, ["1. Wejście na wprost okna O11: zakupy z garażu od razu na blat; po lewej zapasy, po prawej urządzenia.", "2. O11 oddziela garaż: wymagane EI 30 i szczelność na spaliny (P-57) — klasa wyrobu do potwierdzenia.", "3. AirFryer przy narożu blatu; wywiew W-1.13 20 m³/h, na czas pracy proponowane 50 m³/h (P-60) lub otwarte drzwi.",
                              "4. Pion S1 na zach. od drzwi (P-47): w PW IS stał w świetle otworu.", "5. Światło: Sp1 i LED Sp2 pod półkami, zapalane czujnikiem CZ4."], 2.0, odst=.8)
    wstaw(r, "08a_spizarnia_blat", x + 116, 160, 88, "Blat L, okno O11")
    wstaw(r, "08b_spizarnia_regaly", x + 207, 160, 88, "Regał zachodni")
    return r


# ================================================================= P2-12 zabudowa schodów
def p12(m):
    s = 25
    r = ark("P2-12", "Zabudowa pod schodami", "Rzut na +0,60 i cztery przekroje poprzeczne (widok na wschód); fronty i wnętrza na wspólnym rozwinięciu P2-05; wymiary w cm", BR, "1:25", m)
    ok = (6080, -9800, 9960, -8480)
    D = (0, -20000)
    okno_poz(r, m, 600, ok, D, s, 24, 312, "Rzut +0,60", zapas=(260, 330, 60, 10))
    W = r.wymiary
    W([D[0] + v for v in (6160, 6480, 6980, 7480, 8080, 8680, 9173)], D[1] - 9900, s, "x", D[1] - 9615, strona=-1)
    W([D[1] + v for v in (-9615, -8574)], 6040, s, "y", 6160)
    for n, p in (("15", (6320, -9300)), ("16", (6800, -9420)), ("16", (7360, -8800)), ("17", (7930, -9450)), ("18", (8500, -9100)), ("18", (8930, -9100))):
        r.numer(n, (p[0], p[1] + D[1]), s, 2.4, 2.0)
    for t, a in (("1", 6730), ("2", 7230), ("3", 7780), ("4", 8380)):
        r.linia((a, D[1] - 9790), (a, D[1] - 8500), "X-PRZEKROJ", lineweight=25)
        r.tekst(t, (a + 45, D[1] - 9745), 2.4, s, "ML", "X-PRZEKROJ", gr=True)
    poj = [("1–1  Szafa — część wysoka", 6730, [0, 100, 2065], [((300, 900), 1700, "odkurzacz przy froncie, GN82"), ((1150, 1000), 1250, "deska do prasowania, mop"), ((250, 2010), 2150, "listwa skośna pod biegiem")]), ("2–2  Szafa — półki", 7230, [0, 100, 438, 818, 1198, 1700], [((500, 1190), 1450, "worki, filtry robota"), ((500, 810), 1050, "kosze, ściereczki"), ((500, 430), 650, "środki czystości"), ((400, 100), 250, "wiadro")]),
           ("3–3  Garaż robota", 7780, [0, 160, 571, 1270], [((870, 350), 900, "stacja na płycie wysuwnej"), ((500, 60), 620, "robot"), ((190, 80), 340, "otwór 48 × 16")]), ("4–4  Moduł wysuwny", 8380, [0, 100, 830], [((600, 300), 620, "skrzynia 52 × 90, prowadnice ≥ 80 kg"), ((1000, 150), 330, "za skrzynią 10 cm na przewody")])]
    for i, (t, xx, pion, odn) in enumerate(poj):
        T = (14000 + i * 4000, 0)
        przek(r, m, T, s, t, (xx, -9800), 90, 1400, 700, pion, [185, 1226, 1400], odn, z=(-290, 2450), bez=("J-STOL", "J-KRZ1", "J-KRZ2", "J-KRZ3"), xo=1400 + 5 * s)
        r.rzutnia(24 + i * 140, 160, 138, 140, (T[0] + 1400, 1060), s)
    wi = []
    for q in m.zb["ciagi"]["ZS"]["moduly"]:
        za = m.ciagi["ZS"].zgora(q["x"]) / 10
        zb = max(0, m.ciagi["ZS"].zgora(q["x"] + q["szer"]) / 10)
        wi.append([q.get("nr", "—"), q["id"], cm(q["szer"]), f"{za:.0f} → {zb:.0f}", {"PAN": "panel stały, zdejmowany", "SD": "drzwi, tip-on", "SR": "drzwi z otworem robota", "SW": "wysuw 90 cm", "SK": "panel stały"}[q["uklad"]], "; ".join(z["co"] for z in q.get("zawartosc", [])) or "—"])
    y = r.tabela(24, 152, [("Nr", 9), ("Moduł", 14), ("Szer.", 12), ("Wys. frontu", 22), ("Otwieranie", 42), ("Zawartość", 170)], wi, 2.2, 1.1, "MODUŁY")
    uwagi(r, 24, y - 3, 269, ["1. Głębokość 104 cm (za x 6,46) wykorzystują moduły wysuwne i szafa; najniższy odcinek nie ma drzwi, do których trzeba się czołgać.", "2. LZ-J i puszki są za panelem ZS-0, oddzielone przegrodą od robota i wody (110 cm). Dostęp: płyta rewizyjna w szafie ZS-1; powietrze: kratka w cokole i szczelina pod biegiem.",
                              "3. Nic nie mocować do spodu biegu bez zgody konstruktora; zabudowa stoi na posadzce i jest kotwiona do ściany SW06.", "4. Za krzesłami zostaje 88 cm; moduł ZS-4 wysunięty na 90 cm wymaga dosunięcia krzesła."], 2.0, odst=.8)
    wstaw(r, "09_schody_zamkniete", 198, 386, 126, "Zamknięta")
    wstaw(r, "10b_schody_otwarte_na_wprost", 327, 386, 126, "Otwarta")
    wstaw(r, "02_kuchnia_i_schody", 456, 386, 126, "Kuchnia i schody jako jeden mebel")
    wstaw(r, "E2_elewacja_otwarta", 380, 152, 204, "Elewacja — fronty otwarte")
    return r


# ================================================================= P2-13 stacja robota
def p13(m):
    r = ark("P2-13", "Garaż i stacja robota sprzątającego", "Rzut i przekrój przez wnękę, szczegół otworu, przyłącza, analiza lokalizacji; gabaryty urządzeń od producentów; wymiary w cm, detal w mm", BR, "1:5, 1:10", m)
    s = 10
    ok = (7380, -10260, 8180, -8480)
    okno_poz(r, m, 200, ok, (0, 0), s, 24, 196, "Rzut +0,20", zapas=(250, 40, 380, 10))
    W = r.wymiary
    W([7480, 7498, 8062, 8080], -9740, s, "x", -9615, strona=-1)
    W([7540, 8020], -9830, s, "x", -9600, strona=-1)
    for q in (7540, 8020):
        r.linia((q, -9615), (q, -9549), "W-ZABUDOWA", lineweight=25)
    W([-9615, -9137, -8650, -8574], 7200, s, "y", 7480)
    r.linie(box(7570, -10250, 7990, -9137).boundary, "K-STREFA", linetype="KRESKOWA")
    r.m.add_circle((7780, -9130), 175, dxfattribs={"layer": "W-AGD"})
    r.tekst("wolny tor robota ≥ 42 cm", (7780, -10080), 1.9, s, "MC", "K-STREFA", tlo=True)
    for p in m.inst["wodkan"]:
        if p["id"].startswith("RB"):
            R.sym_okrag(r, (p["xy"][0], p["xy"][1] - 45), s, {"ZW": "Z", "K": "K"}[p["medium"]], "S-WODKAN", 2.0, 1.8)
    for t, x in (("RB-ZW 1/2″, h 50", 7620), ("RB-K DN 50, h 35", 7780)):             # opisy pod symbolami, żeby nie pomylić wody z odpływem
        a, b = t.split(", ")
        r.tekst(a, (x, -8690), 1.8, s, "MC", "S-WODKAN", tlo=True)
        r.tekst(b, (x, -8715), 1.8, s, "MC", "S-WODKAN", tlo=True)
    for t, p, w_, kk in ((["GN17 h 75 IP44"], (7510, -9250), "E-GNIAZDO", [0]), (["ZA04"], (7960, -8600), "T-SSWIN", [0, 350]), (["stacja 34 × 49"], (7960, -8900), "X-OPISY", [0]), (["płyta wysuwna HPL 10 mm"], (8040, -9350), "X-OPISY", [0])):
        r.opis(t, p, s, 1.9, w_, 4, None, kier=kk, maxr=60)
    T = (12000, 0)
    przek(r, m, T, s, "1–1  Przekrój przez wnękę", (7780, -10000), 90, 1500, 500, [10, 160, 571, 1270], [385, 863, 1350, 1426], [((1000, 1225), 1330, "listwa F2, spód biegu wyżej 1,2 cm"), ((1100, 900), 1130, "miejsce na otwarcie pokryw stacji"), ((1200, 480), 900, "stacja 56 cm: worek, dwa zbiorniki"), ((1426, 500), 740, "zawór i odpływ dostępne po wysunięciu"), ((820, 70), 560, "robot Ø35, h 9,7"), ((395, 400), 410, "front ZS-3, drzwi 105°"), ((395, 150), 250, "otwór 48 × 16, opaska grafit"), ((900, 5), 90, "płyta na ślizgach, próg 1 cm (≤ 2 cm)")], z=(-120, 1400), bez=("J-STOL", "J-KRZ1", "J-KRZ2", "J-KRZ3"), xo=1560)
    r.linia((T[0] + 260, 0), (T[0] + 260, 97), "K-STREFA")
    r.rzutnia(170, 190, 224, 198, (T[0] + 1000, 620), s)
    s = 5
    T = (18000, 0)
    przek(r, m, T, s, "A  Otwór wyjazdowy", (7600, -9760), 90, 420, 300, [10, 158], [145, 164, 195, 211], [((155, 200), 210, "front F2 19"), ((155, 160), 170, "opaska grafit 2 mm"), ((190, 12), 60, "płyta HPL, krawędź 1:5"), ((203, 60), 110, "cokół cofnięty 5 cm, przerwany na 48 cm")], z=(-60, 230), j="mm", xo=470)
    r.rzutnia(24, 104, 170, 78, (T[0] + 380, 80), s)
    wi = [["Roborock Qrevo (model rysunkowy)", "34 × 48,7 × 56,1", "35 × 35,3 × 9,7", "tak"], ["Dreame X50 Ultra", "34 × 45,7 × 59", "Ø 35", "tak"], ["Roborock S8 MaxV Ultra", "ok. 41 × 42 × 47", "35 × 35,3 × 10,3", "tak"], ["Wnęka ZS-3", "56,4 × 104 × 105–148", "otwór 48 × 16", "zapas 15 cm szer., ≥ 45 cm wys."]]
    y = r.tabela(398, 386, [("Urządzenie / wnęka [cm]", 62), ("Stacja S × G × W", 44), ("Robot", 38), ("Mieści się w ZS-3", 42)], wi, 2.0, .9, "GABARYTY — WYMIENNOŚĆ")
    wi = [["Zasilanie", "GN17, obwód RA-Q05 (razem ok. 2,4 kW na B16), pętla przewodu 1,2 m"], ["Woda", "zawór 1/2″, 0,1–0,4 MPa; odgałęzienie PE-RT 16 × 2 z S1 w posadzce, ok. 4 m; filtr; wąż 1,2 m"], ["Odpływ", "DN 50 z syfonem, wylot h 35 (instrukcja: do 100, zalecane ≤ 50 cm); do kolektora Ø110 KB pod posadzką (y −9,15) — trójnik przed wylewką"], ["Zalanie", "ZA04 za stacją → SATEL odcina wodę; powiadomienie w Home Assistant"], ["Wi-Fi", "front drewniany, AP01 4 m dalej; zmierzyć sygnał po zabudowie"],
          ["Wilgoć", "powietrze: otwór 768 cm² dołem, szczelina 3–10 mm górą; boki wnęki z HPL lub lakierowane, dół uszczelniony silikonem"], ["Hałas", "opróżnianie ok. 70 dB przez kilkanaście sekund — blokada nocna w aplikacji"]]
    y = r.tabela(398, y - 4, [("Przyłącza i warunki", 28), ("Rozwiązanie", 158)], wi, 1.9, .8)
    wi = [["Pod schodami, za frontem", "zalecane", "ukryta, przy najdłuższej wolnej podłodze 1.10 i 1.11, woda i odpływ realne, 4,2 m od misek psa"], ["Pod schodami, wnęka otwarta", "możliwe", "tańsza i lepiej wentylowana, ale stacja widoczna z jadalni"], ["Pralnia 1.03", "rezerwa", "najłatwiejsza woda i odpływ; drzwi muszą być stale otwarte, dalej do kuchni"], ["Spiżarnia 1.13", "odrzucone", "ukryte drzwi zamknięte; wilgoć przy żywności"], ["Garderoba 1.12", "odrzucone", "drzwi i próg do wiatrołapu, brud z butów"]]
    y2 = r.tabela(196, 184, [("Lokalizacja", 50), ("Ocena", 20), ("Dlaczego", 126)], wi, 1.9, .8, "ANALIZA LOKALIZACJI")
    wi = [["Worek, zbiorniki, detergent", "otworzyć front ZS-3, pokrywy stacji od góry (49 cm wolne)"], ["Filtr, tacka mycia", "wysunąć płytę 75 cm — stacja staje przed frontem"], ["Odłączenie wody", "zawór RB-ZW dostępny po wysunięciu stacji"], ["Wymiana na inny model", "stacja do 46 × 70 × 90 cm (przerwa w cokole 48); robot do 14 cm wysokości"]]
    y3 = r.tabela(196, y2 - 4, [("Serwis", 50), ("Jak", 146)], wi, 1.9, .8)
    uwagi(r, 24, 98, 166, ["1. Robot wyjeżdża bez otwierania drzwi. Przed otworem zostaje 88 cm do krzeseł; instrukcja Roborock wymaga toru 42 × 100 cm — krzesło J-KRZ2 trzeba dosuwać do stołu.", "2. Stacja oddzielona od zasilacza LZ-J i tabletu szafą gospodarczą (100 cm) i dwiema przegrodami.", "3. Woda i odpływ: zmiana w PW IS — potwierdza projektant instalacji (P-50). Stacja działa też bez przyłączy, ze zbiornikami.",
                           "4. Miski i legowisko psa: 4,2 m i 3,9 m od otworu garażu."], 1.9, odst=.7)
    for j, (n, t) in enumerate((("13a_robot_zamkniety", "Zamknięta"), ("13b_robot_serwis", "Front otwarty"), ("13c_robot_wyjezdza", "Robot wyjeżdża"))):
        wstaw(r, n, (398, 493, 398)[j], (286, 286, 202)[j], 91, t)
    return r


REJ = {"P2-08": p08, "P2-09": p09, "P2-10": p10, "P2-11": p11, "P2-12": p12, "P2-13": p13}
