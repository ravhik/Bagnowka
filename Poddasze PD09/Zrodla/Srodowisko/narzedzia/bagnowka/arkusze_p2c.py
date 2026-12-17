# -*- coding: utf-8 -*-
"""Arkusze rewizji P2 (A2), część 3: P2-14 elektryka, P2-15 sterowanie i oświetlenie, P2-16 wod-kan i wentylacja, P2-17 porównanie W1/W2, P2-18 zmiany P1→P2 i decyzje, P2-19 zestawienie modułów, okuć i materiałów."""
import math

from shapely.geometry import LineString, Point, box

from . import kontrola, rzuty as R, zmiany_el as ZE
from .arkusze import _rozw
from .arkusze_inst import KOLOR, _punkty
from .arkusze_kuchnia import cm, uwagi
from .arkusze_p2 import BR, DEK, L_, NP, OKNO, _opis_lica, _tab_agd, ark, b, miary, plan, w2, wstaw
from .cad import num
from .oswietlenie import Oswietlenie

ZAKRES = ("1.11", "1.13")
# punkty strefy 1.10 należące do zabudowy schodów i miejsc zmienionych w P2
IDS_110 = ("GN17", "GN82", "ZA04", "HA1-R", "KL10", "N8")


def w_zakresie(p):
    return p["pom"] in ZAKRES or p["id"] in IDS_110


# ================================================================= P2-14 elektryka
def p14(m):
    s = 25
    r = ark("P2-14", "Instalacja elektryczna — punkty kuchni, spiżarni i zabudowy schodów", "h — oś puszki od posadzki gotowej [cm]; baza: PW rev2 + P1; gwiazdka — punkt nowy, przesunięty lub ze zmienioną funkcją w P2 (propozycja do rev3)", "Elektryka", "1:25", m)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=DEK + ("MEB-",), pom={"1.11": (3905, -12300), "1.13": (4800, -8050)})
    el = [p for p in m.inst["punkty"] if w_zakresie(p) and p.get("mont") != "sufit" and b_w(p["xy"])]
    px = _punkty(r, m, el, s)
    kier = {"GN23": [0], "W4": [0], "GN22": [0, 350], "GN20": [0], "GN19": [0, 340], "GN80": [0, 20], "GN24": [270, 285, 300], "GN21": [270, 300], "GN18": [270], "GN25": [0, 20, 340], "GN81": [90, 80], "KL25": [270, 250, 290], "HA1": [300, 320, 340], "KL26": [60, 45, 80], "TS10": [60, 75, 90], "KT10": [180],
            "ZA05": [0], "KT11": [270, 300], "GN27": [180], "GN28": [180], "GN29": [180], "GN83": [270], "GN17": [0], "GN82": [0], "ZA04": [300, 270]}
    for p in el:
        ob = p["obwod"].replace("RA-", "") if p["obwod"].startswith("RA") else "SATEL" if p["rozdz"] == "SATEL" else "SELV"
        gw = "*" if str(p.get("zrodlo", "")).startswith("P2") else ""
        r.opis([p["id"] + gw, ("podłoga" if p.get("mont") == "posadzka" else f"h {p['z'] / 10:.0f}") + f" • {ob}"], px[p["id"]], s, 1.8, KOLOR[p["br"]], 4.2, None, kier=kier.get(p["id"]), maxr=60)
    W = r.wymiary
    W([-13185, -12890, -12270, -11280, -10970, -9850, -8975], 1850, s, "y", 2160)
    W([2635, 3590, 4230, 5860, 6320], -10300, s, "x", -9600, strona=-1)
    W([-8825, -8250, -8100, -7800, -7015], 6680, s, "y", 6305, strona=-1)
    n8 = next(q for q in m.inst["napedy"] if q["id"] == "N8")
    R.sym_prost(r, n8["xy"], 180, s, "M", "E-STEROWANIE", 4.4, 2.4)
    r.opis(["N8* karnisz", "230 V • Q06"], n8["xy"], s, 1.8, "E-STEROWANIE", 5, None, kier=[250, 270, 230])
    r.opis(["HA1-R* w holu: puszka z zaślepką", "x 11,53; y −10,50; h 145"], (9700, -10300), s, 1.8, "E-OPIS", 1, None, kier=[180], maxr=60)
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    R.legenda(r, 24, 64, ["S-GN1", "S-GN2", "S-GN1-IP44", "S-3F"], krok=5.6, tytul="")
    R.legenda(r, 92, 64, ["S-KL1", "S-PN", "S-T", "S-KT"], krok=5.6, tytul="")
    R.legenda(r, 160, 64, ["S-ZALANIE", "S-NAPED"], krok=5.6, tytul="")
    pod, obw = m.inst["podlaczenia"], {c["id"]: c for c in m.inst["obwody"]}
    wi = []
    for p in sorted([p for p in m.inst["punkty"] if w_zakresie(p) and p.get("mont") != "sufit"], key=lambda p: (p["br"], p["id"])):
        c = obw.get(p["obwod"])
        wi.append([p["id"] + ("*" if str(p.get("zrodlo", "")).startswith("P2") else ""), pod.get(p["id"], {}).get("funkcja", p["opis"])[:86], "podł." if p.get("mont") == "posadzka" else f"{p['z'] / 10:.0f}", p["obwod"].replace("RA-", "") if c else "—", c["prot"] if c else "SELV" if "SELV" in p["obwod"] or "24 V" in p["obwod"] else "SATEL", p["kabel"].replace(" (nowy)", " N"), str(p["dl_m"])])
    x, w = 376, 208
    y = r.tabela(x, 387, [("ID", 14), ("Funkcja", w - 78), ("h", 10), ("Obw.", 11), ("Zab.", 16), ("Kabel", 20), ("m", 7)], wi, 2.0, .8, "PUNKTY (N — kabel nowy)")
    P = kontrola.Kontrola(m).w["moce_typowe"]
    wi = []
    for c in m.inst["obwody"]:
        g = [p["id"] for p in m.inst["punkty"] if p["obwod"] == c["id"] and p["id"] in P]
        if g and any(w_zakresie(p) for p in m.inst["punkty"] if p["id"] in g):
            mo = sum(P[q] for q in g)
            wi.append([c["id"].replace("RA-", ""), " + ".join(g), L_(mo, 1), L_(int("".join(z for z in c["prot"].split("B")[-1].split(" ")[0] if z.isdigit())) * .23 * (1 if "3P" not in c["prot"] else 3), 1)])
    h = (len(wi) + 1) // 2
    k_ = [("Obw.", 12), ("Punkty", 58), ("kW", 14), ("maks.", 18)]
    r.tabela(x, y - 4, k_, wi[:h], 2.0, .8, "MOC JEDNOCZESNA — TYPOWA, ZAŁOŻONA [kW]")
    r.tabela(x + 105, y - 4, k_, wi[h:], 2.0, .8, " ")
    uwagi(r, 24, 34, 340, ["1. Nowy obwód RA-Q29 (półwysep) na fazie L2, wyłącznik B16 pod RCD RA-N1; reszta kuchni i spiżarni zostaje na obwodach rev2. Rozdzielnica R-AUT: 1 moduł więcej.", "2. HA1 korzysta z przewodów dawnego PN4 (C099 + C100). Trasa do półwyspu w rurze pod posadzką — przed wylewką. Rysunek koordynacyjny; projekt podpisuje osoba z uprawnieniami."], 1.9, tytul=None)
    return r


def b_w(p):
    return OKNO[0] < p[0] < OKNO[2] and OKNO[1] < p[1] < OKNO[3]


# ================================================================= P2-15 sterowanie i oświetlenie
KLAW = [("k1", "Główne", "Ku4 — 2 oprawy w osi przejścia", "DIM3.O2", "IO1.DI05 → DIM3.SW2"), ("k2", "Robocze", "Ku1 — 5 opraw nad blatem, światło okapu osobno", "IO1.DO01", "IO1.DI06"), ("k3", "Półwysep", "Ku2; przytrzymanie — ściemnianie", "DIM2.O2", "IO1.DI14 → DIM2.SW2"),
        ("k4", "Dekoracyjne", "Ku5 witryna + Ku6 kącik kawowy", "PWM1.CH6, CH7", "PWM1.IN3"), ("k5", "Nocne", "Ku3 — cokoły, 30 %", "PWM1.CH4–5", "PWM1.IN5"), ("k6", "Wyłącz kuchnię", "wszystkie powyższe", "IO1, PWM1; DIM po LAN", "IO1.DI15 + PWM1.IN6")]


def p15(m):
    s = 25
    r = ark("P2-15", "Sterowanie i oświetlenie", "Dwa miejsca przycisków, jeden tablet; funkcje klawiszy, sceny i obliczenia natężenia; działanie podstawowe bez Home Assistant", "Elektryka", "1:25", m)
    _rozw(r, m, "N", (0, 0), s, pomy=(), opis_pkt=False, lancuch_pkt=False, otwieranie=False, piony=[[0, 1100, 1450, 2800]], dol=[q - NP[0] for q in (2635, 5520, 6160, 6320, 6480)], rzedne=[], tytul="Miejsce 1 (zalecane) — panel ZS-0 przy wejściu do kuchni")
    _opis_lica(r, m, (0, 0), s, (("HA1", [60, 75, 45]), ("KL25", [300, 320, 340])))
    xk = 6320 - NP[0]
    e = r.m.add_circle((xk, 1270), 420, dxfattribs={"layer": "K-KOLIZJA", "linetype": "KRESKOWA", "lineweight": 35})
    del e
    r.rzutnia(24, 232, 320, 156, (3250, 1290), s)
    T = (12000, 0)
    WID_K = R.Widok(m, (5658, -10637), 180, 1200, 900)
    r.wypelnij(box(T[0], 0, T[0] + 1200, 2000), (246, 243, 238))
    WID_K.z = (0, 2000)
    WID_K.rysuj(r, T, s, bez=("J-STOL",))
    r.linia((T[0] - 60, 0), (T[0] + 1260, 0), "A-SCIANA-PRZEKROJ", lineweight=70)
    p = next(q for q in m.inst["punkty"] if q["id"] == "KL26")
    xx = 5658 - p["xy"][0]
    r.opis(["KL26 h 80"], (T[0] + xx, p["z"]), s, 1.8, "E-STEROWANIE", 4.4, None, kier=[300, 320])
    r.m.add_circle((T[0] + xx, p["z"]), 260, dxfattribs={"layer": "K-KOLIZJA", "linetype": "KRESKOWA", "lineweight": 35})
    r.wymiary([0, 800, 910], T[0] - 170, s, "y", T[0])
    r.wymiary([T[0] + 100, T[0] + xx, T[0] + 1100], -170, s, "x", 0)
    r.tekst("Miejsce 2 — półwysep   1:25", (T[0] - 190, 2000 + 110), 2.8, s, "L", gr=True)
    r.rzutnia(348, 282, 68, 106, (T[0] + 580, 980), s)
    x, w = 420, 164
    y = wstaw(r, "W1_a_od_jadalni", x, 386, w, "Przy wejściu od jadalni: po prawej tablet i KL25, po lewej KL26 na boku półwyspu")
    wi = [[k, n, o, a, we] for k, n, o, a, we in KLAW]
    y1 = r.tabela(24, 226, [("Klawisz", 14), ("Funkcja", 28), ("Oprawy", 78), ("Wyjście", 40), ("Wejście (z obu stacji)", 46)], wi, 2.1, 1.0, "PRZYCISKI KL25 i KL26 — 24 V, monostabilne, te same funkcje")
    wi = [["Miejsce 1: panel ZS-0, h 110", "na prawo od piekarnika, na drodze z holu i jadalni; 80 cm od krawędzi drzwi spiżarni", "tak — 0 % zasłonięcia", "zalecane jako główne"], ["Miejsce 2: bok półwyspu, h 80", "na lewo przy wchodzeniu, pod krawędzią blatu; niewidoczne od stołu", "tak", "zalecane jako drugie"], ["Filar O7–O6, h 110", "za zasłoną i hokerem", "nie", "odrzucone"], ["Ściana przy O7", "dobre od tarasu, złe od jadalni", "tak", "rezerwa"]]
    y2 = r.tabela(24, y1 - 4, [("Miejsce", 44), ("Dostęp", 88), ("Przy otwartej spiżarni i lodówce", 42), ("Ocena", 32)], wi, 2.0, .9)
    uwagi(r, 24, y2 - 3, 206, ["1. k1–k5 działają lokalnie w modułach boneIO i ściemniaczach, bez sieci i bez Home Assistant. k6 gasi lokalnie Ku1, Ku3, Ku5 i Ku6; Ku2 i Ku4 gasi przez LAN (Shelly), więc przy awarii sieci zostają — wtedy k1 i k3.",
                              "2. Jeden tablet HA1: sceny, osłony, jasność, ogrzewanie. Drugi (PN4) zbędny — ten sam panel widać z kuchni i jadalni. W holu zostaje tylko rezerwa okablowania HA1-R.", "3. W2 nie ma oprawy Ku5: k4 steruje wtedy samym Ku6.", "4. Przyciski mają ramkę jak osprzęt Simon 55; piktogramy grawerowane."], 2.0, odst=.9)
    o = Oswietlenie(m)
    v = w2()
    o2 = Oswietlenie(v)
    pe = "Pełne (Goście / sprzątanie)"
    st = [o.strefy(pe), o.strefy("Gotowanie"), o2.strefy("Gotowanie"), o.strefy("Noc")]
    wi = [[a["strefa"], f"{a['cel'][0]} / {a['cel'][1]}".replace(".", ",") if a["cel"] else "—"] + [f"{q['Em']} / {q['U0']:.2f}".replace(".", ",") for q in (a, c, d, e_)] for a, c, d, e_ in zip(*st) if a["pom"] in ("1.11", "1.10") and "Stół" not in a["strefa"]]
    y3 = r.tabela(236, 226, [("Natężenie Em [lx] / U0", 62), ("Cel", 20), ("Pełne", 22), ("Gotow. W1", 22), ("Gotow. W2", 22), ("Noc", 22)], wi, 2.0, 1.0, "OBLICZENIA   MF 0,8; ρ 0,5")
    sc = [n for n in m.inst["sceny"]]
    wi = []
    for g in ("Ku4a", "Ku1a", "Ku2", "Ku3", "Ku5", "Ku6", "J4a", "J1", "J2", "J3"):
        wi.append([g.rstrip("ab") if g[-1] in "ab" else g] + [f"{round(m.inst['sceny'][n].get(g, 1.0) * 100)}" for n in sc])
    y4 = r.tabela(236, y3 - 4, [("Oprawa", 30)] + [(n.split(" (")[0], 28) for n in sc], wi, 2.0, .8, "SCENY [%] — nowa scena Noc")
    wi = [["Spiżarnia", "Sp1 + LED Sp2 pod półkami; zapala czujnik CZ4 po otwarciu drzwi"], ["Witryna (W1)", "Ku5: 2 profile pionowe, 2700 K"], ["Kącik kawowy", "Ku6: 91 cm, 800 lm/m, 3000 K"], ["Lampa nad półwyspem", "W1 130 cm nad wolną częścią blatu, W2 160 cm nad środkiem blatu"]]
    r.tabela(236, y4 - 4, [("Światło", 34), ("Rozwiązanie", 136)], wi, 2.0, .8)
    wstaw(r, "11b_wieczor_kolacja", x, y - 4, w, "Scena Kolacja")
    wstaw(r, "11a_wieczor_gotowanie", 24, 122, 186, "Scena Gotowanie — cała strefa")
    return r


# ================================================================= P2-16 wod-kan i wentylacja
def p16(m):
    s = 25
    r = ark("P2-16", "Koordynacja wod-kan i wentylacji", "Zmiany proponowane do PW IS: przesunięcie pionu S1, woda i odpływ stacji robota; pozostałe podejścia bez zmian; do potwierdzenia przez projektanta instalacji", "Instalacje sanitarne", "1:25", m)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=DEK + ("MEB-",), pom={"1.11": (3905, -12300), "1.13": (4950, -8050)})
    for p in m.inst["wodkan"]:
        R.sym_okrag(r, (p["xy"][0] + (45 if p["rot"] == 90 else 0), p["xy"][1] - (45 if p["rot"] == 0 else 0)), s, {"ZW": "Z", "CW": "C", "K": "K"}[p["medium"]], "S-WODKAN", 1.6, 1.4)
    kb = [(2000, -9150), (10100, -9150)]
    r.m.add_lwpolyline(kb, dxfattribs={"layer": "S-WODKAN", "linetype": "KRESKOWA", "lineweight": 50})
    r.m.add_lwpolyline([(7780, -8620), (7780, -9150)], dxfattribs={"layer": "S-WODKAN", "lineweight": 50})
    r.m.add_lwpolyline([(4545, -8760), (4545, -8650), (4900, -8650), (4900, -9050), (7620, -9050), (7620, -8620)], dxfattribs={"layer": "S-WODKAN", "lineweight": 25})
    r.lam([(5300, -8825), (5650, -8825), (5650, -8600), (5300, -8600)], "K-KOLIZJA", True, linetype="KRESKOWA", lineweight=35)
    r.m.add_lwpolyline([(5300, -8712), (4710, -8712)], dxfattribs={"layer": "K-KOLIZJA", "lineweight": 25})
    r.lam([(4770, -8690), (4710, -8712), (4770, -8734)], "K-KOLIZJA")
    for w in m.inst["wentylacja"]:
        if w["pom"] in ZAKRES and w["typ"] != "TE-KN-160":
            R.sym_went(r, w["xy"], s, w["rodzaj"])
            r.opis([w["id"], f"{w['rodzaj']} {w['q']} m³/h"], w["xy"], s, 1.8, "S-WENTYLACJA", 3.6, None, kier=[0, 180, 270])
    r.m.add_circle((2870, -12270), 75, dxfattribs={"layer": "S-WENTYLACJA"})
    for t, p, w_, k in ((["S1 wg PW IS", "22 cm w świetle drzwi"], (5475, -8712), "K-KOLIZJA", [0, 20]), (["S1 po przesunięciu", "31,5 × 13 cm"], (4540, -8760), "S-WODKAN", [100, 110, 90]), (["KB Ø110 pod posadzką (PW IS)"], (9300, -9150), "S-WODKAN", [270, 290]), (["RB-K DN 50 h 35"], (7780, -8640), "S-WODKAN", [0]), (["RB-ZW 1/2″ h 50"], (7620, -8640), "S-WODKAN", [250, 270, 230]),
                        (["ZW 16 × 2 w warstwie EPS"], (6700, -9050), "S-WODKAN", [90, 80, 100]), (["Z1: ZW, CW, K — bez zmian"], (2700, -10970), "S-WODKAN", [0]), (["filtr RO w KA-6"], (2890, -9802), "S-WODKAN", [0]), (["okap Ø150, strop Ø220", "(P-34)"], (2910, -12270), "S-WENTYLACJA", [0]), (["KN-1.11 Ø160"], (2640, -12830), "S-WENTYLACJA", [0])):
        r.opis(t, p, s, 1.8, w_, 4, None, kier=k, maxr=60)
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    x, w = 376, 208
    wi = [["Pion S1", "PW IS: obudowa x 5,30–5,65 przy ścianie płd. spiżarni. Otwór drzwi D4 to x 4,72–5,52 — zostaje 58 cm przejścia", "pion 5 rur w jednym rzędzie na zach. od drzwi (x 4,39–4,70), odsadzka pod stropem nad drzwiami do tego samego przepustu (5,45; −8,73)"], ["Woda do robota", "brak w PW IS", "PE-RT 16 × 2 z S1, zawór 1/2″ i filtr, h 50; 0,1–0,4 MPa — za reduktorem"], ["Odpływ robota", "brak w PW IS", "DN 50, syfon, h 35; trójnik na kolektorze KB Ø110, który biegnie 45 cm za frontami, dokładnie pod wnęką"], ["Odpowietrzenie", "—", "zawór napowietrzający lub podejście < 4 m bez wentylacji — decyzja projektanta"], ["Wywiew 1.13", "20 m³/h", "bez zmian; przy AirFryerze proponowane 50 m³/h"],
          ["Dopływ do 1.13", "—", "szczelina 10 mm pod drzwiami: 79 cm²"], ["Okap, kompensacja", "P-33, P-34", "bez zmian — nadal do zgody konstruktora"]]
    y = r.tabela(x, 386, [("Element", 28), ("Jest w PW IS", 72), ("Propozycja P2", w - 100)], wi, 2.3, 1.3, "ZMIANY")
    uwagi(r, x, y - 3, w, ["1. Podejścia S1, woda i odpływ robota leżą w warstwach podłogi: zatwierdzić przed ułożeniem kanalizacji i styropianu.", "2. Pętle ogrzewania podłogowego pod garażem robota i szafą gospodarczą pominąć (ok. 1,7 m²) — projektant c.o.", "3. Trójnik na KB: spadek i rzędną kolektora sprawdzić z WK-01; podejście nie może się cofać do stacji.",
                           "4. Konstrukcja: żadnego nowego przebicia ścian ani stropu. Rura ZW idzie pod posadzką w świetle drzwi D4 i wzdłuż zabudowy, omija ściany.", "5. Trzpienie T-0.2 i T-0.8, przepust okapu Ø220 i otwór Ø180 — bez zmian od P1, do uzgodnienia z konstruktorem."], 2.4, odst=1.4)
    return r


# ================================================================= P2-17 porównanie
def ocena(m, v):
    a, c = miary(m), miary(v)
    f = lambda k, j, d=0: (f"{L_(a[k], d)} {j}", f"{L_(c[k], d)} {j}")
    return [["Estetyka od jadalni", "szkło, porcelana i światło; AGD i zasłona schowane; jeden mocny akcent", "lekko i otwarcie, widok na okno O1; na blacie widać opiekacz i blender, na ścianie gniazda", "W1"],
            ["Estetyka od kuchni", "pełna płyta dębowa na 90 cm blatu, ogranicza widok na stół", "pełny widok na jadalnię i taras", "W2"],
            ["Wejście do kuchni", f("przejscie", "cm")[0] + " (80 przy odstawionych drzwiach spiżarni, 44 przy otwartym piekarniku)", f("przejscie", "cm")[1] + " (95 i 61)", "W2"],
            ["Miejsce przy hokerach", "78 cm na osobę; pierwsza osoba ma przed sobą 36 cm blatu i szkło", "64 cm na osobę, pełna głębokość blatu", "różnie"],
            ["Blat wolny na całej głębokości", f("blat", "cm")[0] + " z 240 cm", f("blat", "cm")[1] + " z 240 cm", "W2"],
            ["Pojemność", f"{a['szuflady']} szuflad, {L_(a['dno'], 1)} m² den + witryna 2,6 m półek", f"{c['szuflady']} szuflad, {L_(c['dno'], 1)} m² den, w tym 3 małe od jadalni", "W1"],
            ["Zasłona", "cała zsunięta znika; okno odsłonięte w 100 %", "dwa pakiety po 42 cm widoczne; zachodni zasłania 24 cm szyby", "W1"],
            ["Wykonanie", "trudniejsze: ścianka-ekran, witryna ze szkłem, kieszeń, dłuższa szyna, koordynacja 4 branż", "proste: jedna szafka więcej", "W2"],
            ["Instalacje", "Ku5, GN81 w ściance, napęd N8 w kieszeni", "bez Ku5; N8 i LED jak w P1", "W2"],
            ["Sprzątanie", "szyby od strony hokerów, kieszeń 17 cm", "AGD na widoku wymaga porządku", "W2"]]


def p17(m):
    r = ark("P2-17", "Porównanie wariantów półwyspu W1 i W2", "Te same kamery, światło, materiały i model; liczby z brył obu wariantów", BR, "—", m)
    v = w2()
    w = 136
    for i, (n, t) in enumerate((("a_od_jadalni", "od jadalni"), ("b_od_stolu", "od stołu"), ("c_od_zlewu", "od zlewu"))):
        for j, k in enumerate(("W1", "W2")):
            wstaw(r, f"{k}_{n}", 24 + i * (w + 3), 386 - j * (w / 1.6 + 7), w, f"{k} — {t}")
    for j, (n, t) in enumerate((("W1_d_zaslona_zsunieta", "W1, zasłona zsunięta"), ("W2_d_zaslona_zsunieta", "W2, zasłona zsunięta"))):
        wstaw(r, n, 24 + 3 * (w + 3), 386 - j * (w / 1.6 + 7), 106, t)
    y = 386 - 2 * (w / 1.6 + 7) - 2
    y1 = r.tabela(24, y, [("Kryterium", 44), ("W1 — witryna z kieszenią na zasłonę", 148), ("W2 — bez witryny", 138), ("Lepszy", 18)], ocena(m, v), 2.5, 1.8, "PORÓWNANIE")
    uwagi(r, 380, y - 1, 204, ["Rekomendacja: W1, jeżeli ważniejsza jest strona reprezentacyjna i porządek na blacie. Spełnia trzy funkcje z opisu inwestora: dekoracja od jadalni, schowana zasłona, osłonięte małe AGD.",
                              "Cena W1: wejście do kuchni 100 zamiast 117 cm i 90 cm blatu zajęte przez witrynę. Przejście mieści się w minimum (90 cm), ale otwarty piekarnik na chwilę je zamyka.",
                              "W2 wybrać, jeżeli kuchnia ma być jak najbardziej otwarta, gotują zwykle dwie osoby albo budżet stolarki ma być niższy. Drobne AGD najlepiej wtedy przenieść do spiżarni (GN83).",
                              "Wybór wariantu nie zmienia ściany z zabudową, spiżarni ani schodów. Przed wylewką różni się tylko położenie rury do GN25 i GN81 oraz kotew półwyspu (17 cm).",
                              "Kosztów nie podano: brak ofert. Rząd różnicy wyceni stolarz na podstawie P2-19."], 2.6, odst=2.2, tytul="WNIOSKI")
    return r


# ================================================================= P2-18 zmiany i decyzje
def p18(m):
    r = ark("P2-18", "Zestawienie zmian P1 → P2", "Wyciąg z rejestru zmian (dane/projekt.yaml); decyzje inwestora: P2-19; pełny rejestr: Zestawienia/rejestr_zmian.csv; zmiany do rev3: Zestawienia/zmiany_el_*.csv", BR, "—", m)
    R2 = [z for z in m.pr["rejestr_zmian"] if int(z["id"][2:]) >= 43]
    wi = [[z["id"], z["gdzie"], z["bylo"], z["jest"], z["dlaczego"], z["status"]] for z in R2]
    r.tabela(24, 386, [("Nr", 11), ("Gdzie", 50), ("Było (P1 / rev2 / PB)", 118), ("Jest w P2", 184), ("Dlaczego", 137), ("Status", 60)], wi, 2.4, 1.3, "ZMIANY P1 → P2")
    return r


DECYZJE = [  # numery i nazwy takie same jak w raport_p2.DECYZJE — raport to sprawdza
    ("D1", "Wariant półwyspu", "W1 albo W2", "W1 (P2-17)"),
    ("D2", "Układ ściany i ukryte drzwi spiżarni", "kolejność wg zlecenia, skrzydło do kuchni, odstawiane na 150°", "przyjąć; przysłać zdjęcie referencyjne drzwi"),
    ("D3", "Model lodówki", "model z tabliczki znamionowej; zawias lewy", "potwierdzić HTW7720DNGB"),
    ("D4", "Pion S1 w świetle drzwi spiżarni", "przesunąć na zach. od drzwi spiżarni", "przesunąć — inaczej drzwi mają 58 cm"),
    ("D5", "Woda i odpływ stacji robota", "wykonać teraz pod posadzką albo zrezygnować na stałe", "wykonać — potem wymaga kucia podłogi"),
    ("D6", "Okno O11 do garażu", "wyrób EI 30, szczelny", "zlecić projektantowi PB"),
    ("D7", "Jeden tablet i dwie stacje przycisków", "jeden tablet w ZS-0, KL25 + KL26", "przyjąć"),
    ("D8", "Miejsce psa", "miski przy ścianie WC, legowisko w salonie", "przyjąć; alternatywa: pralnia 1.03"),
    ("D9", "Wejście do garderoby 1.12", "drzwi są w wiatrołapie, nie przy kuchni", "potwierdzić, o który otwór chodziło"),
]


def p19(m):
    r = ark("P2-19", "Decyzje, urządzenia, okucia i materiały", "Ilości netto z modelu i rozkroju, wariant W1; różnica dla W2 w uwagach; ceny nie są podane — brak ofert", BR, "—", m)
    y = r.tabela(24, 386, [("Nr", 10), ("Decyzja", 62), ("O co chodzi", 112), ("Rekomendacja", 88)], [list(d) for d in DECYZJE], 2.4, 1.5, "DECYZJE DLA INWESTORA")
    q, ok_ = {}, {}
    grupy = {"kuchnia": ("KA", "KB", "KC", "KD", "KK", "KW"), "spiżarnia": ("PW", "PN", "PE"), "schody": ("ZS",)}
    for g, cs in grupy.items():
        for k in cs:
            c = m.ciagi[k]
            for f in c.formatki:
                if isinstance(f["szer"], (int, float)):
                    q.setdefault(f["mat"], {}).setdefault(g, 0)
                    q[f["mat"]][g] += f["dl"] * f["szer"] * f["szt"] / 1e6
            for o in c.okucia:
                ok_.setdefault(o["okucie"], {}).setdefault(g, 0)
                ok_[o["okucie"]][g] += o["szt"]
    bl = {g: sum(m.el(k).ob.obrys("z").area for k, z in m.zb["blaty"].items() if z["pom"] == p) / 1e6 for g, p in (("kuchnia", "1.11"), ("spiżarnia", "1.13"))}
    q["B1"] = bl
    q["Ś7"] = {"kuchnia": sum(max(z["rect"][2] - z["rect"][0], z["rect"][3] - z["rect"][1]) * (z["z"][1] - z["z"][0]) / 1e6 for z in m.zb["okladziny"].values() if z["mat"] == "Ś7")}
    q.setdefault("F2", {}).setdefault("spiżarnia", 0)
    q["F2"]["spiżarnia"] += sum((p["rect"][2] - p["rect"][0]) * (p["rect"][3] - p["rect"][1]) * len(p["z"]) for p in m.zb["polki"].values()) / 1e6
    n = lambda d, g: L_(d[g], 1) if d.get(g) else "—"
    wi = [[k, m.mat[k]["nazwa"] + (", " + m.mat[k]["ncs"] if m.mat[k]["ncs"] != "—" else "")] + [n(q[k], g) for g in grupy] for k in ("F1", "F2", "F3", "COK", "B1", "Ś7", "SZKLO", "GRAFIT", "SZARY") if k in q]
    y = r.tabela(24, y - 5, [("Kod", 14), ("Materiał [m²]", 186), ("Kuchnia", 24), ("Spiżarnia", 24), ("Schody", 24)], wi, 2.3, 1.3, "MATERIAŁY (netto)")
    y = _tab_agd(r, m, 24, y - 5, 272, ("K-LOD", "K-PIEK", "K-PLYTA", "K-OKAP", "K-ZMYW", "K-ZLEW", "K-BATERIA", "K-FILTR", "K-EKSPRES", "K-MLYNEK", "K-CZAJNIK", "K-OPIEKACZ", "K-BLENDER", "P-CHLOD", "P-MIKRO", "P-AIRF", "P-ROBOT", "Z-STACJA", "Z-ROBOT", "Z-ODKURZ", "K-HOKER1", "D-MISKI", "D-LEGOWISKO"), "URZĄDZENIA I MEBLE RUCHOME — MODEL RZECZYWISTY CZY ZASTĘPCZY")
    wi = [[k] + [str(d.get(g, "—")) for g in grupy] for k, d in ok_.items()]
    y2 = r.tabela(304, 386, [("Okucia", 208), ("Kuchnia", 24), ("Spiżarnia", 24), ("Schody", 24)], wi, 2.4, 1.5, "OKUCIA [szt.]")
    led = {l["id"]: sum(math.dist(a, c) for a, c in l["linie"]) / 1000 for l in m.inst["led"] if l["id"] in ("Ku3", "Ku6", "Sp2a", "Sp2b")}
    led["Ku5 (W1)"] = 2.5

    def wit(mat):
        return sum(f["dl"] * f["szer"] * f["szt"] / 1e6 for f in m.ciagi["KW"].formatki if f["mat"] == mat)
    uwagi(r, 304, y2 - 4, 280, ["1. Profile LED: " + ", ".join(f"{k} {L_(x_, 1)} m" for k, x_ in led.items()) + ".", f"2. W2 zamiast W1: odpada witryna (szkło {L_(wit('SZKLO'), 1)} m², F2 {L_(wit('F2'), 1)} m²), ścianka-ekran i 1 m szyny; dochodzi szafka KS-1 z 3 szufladami NL 30.",
                               "3. ZASTĘPCZY — bryła o wymiarach urządzenia wzorcowego albo typowym gabarycie; przed zamówieniem zabudowy podać modele. PRODUKT — wymiary wybranego modelu.", "4. Naddatki (fornir ok. 15 % na ciągłość usłojenia) przyjmuje stolarz. Pełny rozkrój: Zestawienia/rozkroj.csv, bryły: Stolarka CAD.",
                               "5. Do wyceny w dwóch wariantach wystarczą arkusze P2-02…P2-13 i ten."], 2.5, odst=1.8)
    wstaw(r, "01_kuchnia_od_jadalni", 304, 206, 280 * .86, "Wariant W1 — kuchnia od jadalni")
    return r


REJ = {"P2-14": p14, "P2-15": p15, "P2-16": p16, "P2-17": p17, "P2-18": p18, "P2-19": p19}
