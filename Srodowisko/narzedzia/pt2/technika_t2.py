# -*- coding: utf-8 -*-
"""Strych techniczny 2.07 i szafa RP1 (P-242…P-246): kontrole i bryły do sceny. Dane: strych_techniczny.yaml.
technika_t2.py wypisuje wyniki kontroli."""
import math
import sys
from itertools import combinations
from pathlib import Path

import yaml
from shapely.geometry import LineString, Point, box

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Srodowisko/narzedzia"))
INST = ROOT / "01_Baza_Domu/instalacje"
czytaj = lambda p: yaml.safe_load(Path(p).read_text("utf8"))
T = czytaj(INST / "strych_techniczny.yaml")
BUD = czytaj(ROOT / "01_Baza_Domu/budynek.yaml")
P0 = 3230


def skos(y):
    """Wysokość skosu nad posadzką w połaci południowej, wykończenie GK."""
    d = BUD["dach"]
    return d["kalenica_gl"]["z"] - d["grubosc_pion"] - P0 - d["spadek"] * (d["kalenica_gl"]["y"] - y)


def rzut(b):
    return box(b[0], b[1], b[3], b[4])


def lico(x, y):
    """Wysokość lica GK nad posadzką pod połacią: wyższa z dwóch połaci (dach główny, skrzydło)."""
    d = BUD["dach"]
    g = d["kalenica_gl"]["z"] - d["spadek"] * abs(y - d["kalenica_gl"]["y"])
    s = d["kalenica_skrzydla"]["z"] - d["spadek"] * abs(x - d["kalenica_skrzydla"]["x"]) if x > 9000 and y < d["kalenica_gl"]["y"] + 900 else 0
    return max(g, s) - d["grubosc_pion"] - P0


def osie(co):
    """Kanały jako {nazwa: (punkty, promień zewnętrzny)}."""
    return {k: (v["pkt"], v["d"] / 2 + v["iz"]) for k, v in co["kanaly"].items()}


def wszystkie():
    """Kanały i rury Ø90 jako {nazwa: (punkty, promień)}; druga rura gałęzi z dopiskiem b."""
    o = osie(T)
    for k, r in T["rury90"].items():
        for i, p in enumerate(r):
            o[k + ("b" if i else "")] = (p, 45)
    return o


def os_galezi(k):
    """Oś gałęzi poddasza w rzucie, do arkuszy."""
    return [q[:2] for q in T["kanaly"]["ETA-P"]["pkt"]] if k == "W-2.03" else [q[:2] for q in T["rury90"][k][0]]


def kontrole_nad_sufitem(dodaj):
    """P-247: kanały w wolnej przestrzeni nad jętkami; żaden nie leży w ociepleniu, belce, ścianie nośnej ani w świetle klapy."""
    N, o = T["nad_sufitem"], wszystkie()
    J, bel = N["jetki"], []
    for x in BUD["dach"]["krokwie"]["K-1"]["x"]:
        if x < 13460:
            bel.append((f"J-1 {x}", (x - J["b"] / 2, J["y"][0], J["h"][0], x + J["b"] / 2, J["y"][1], J["h"][1])))
    for k, v in BUD["dach"]["slupki"].items():
        bel += [(f"{k} {x}", (x - 60, y - 60, 0 if k == "Sd-2" else 2600, x + 60, y + 60, 3400)) for x, y in v]
    p = BUD["dach"]["platew"]
    bel.append(("Pł-1", (p["x"][0], p["y"] - p["b"] / 2, 3370, p["x"][1], p["y"] + p["b"] / 2, 3570)))
    for k, s in BUD["sciany"].items():
        if s["kond"] == 1 and s["klasa"] in ("nosna", "zewn"):
            bel += [(k, (*r[:2], 0, *r[2:], N["sciany_h"].get(k, 4000))) for r in s["rdzen"]]
    kom = [(*r[:2], 0, *r[2:], 4000) for r in BUD["dach"]["komin"]["rdzen"]]
    kl, ob = N["klapa"], N["obudowa"]
    prog = {"ODA": ("PZ2",), "EHA": (), "OKAP": ()}
    O = [v["rect"] for v in BUD["otwory"].values() if v["kond"] == 1]
    for k, (pkt, r) in o.items():
        q = [a for a in probki(pkt, 25)]
        we = [a for a in q if a[0] > 2790 and a[2] < lico(a[0], a[1]) + (0 if k in ("EHA", "OKAP") else 9999)]
        if k in ("EHA", "OKAP"):                      # końcowe piony przechodzą przez dach
            we = [a for a in we if not (a[2] > 2820)]
        if k != "ODA":
            dodaj("odstęp od skosu", k, min((lico(a[0], a[1]) - a[2]) * math.cos(math.radians(30)) for a in we) - r, 8)
        w_bel = [(min(do_bryly(a, b) for a in q) - r, n) for n, b in bel if n not in prog.get(k, ())]
        dodaj("odstęp od belek, słupów i ścian nośnych", f"{k} / {min(w_bel)[1]}", min(w_bel)[0], 5)
        dodaj("odstęp od komina", k, min(do_bryly(a, b) for a in q for b in kom) - r, 150)
        dodaj("klapa: nad otworem wolno", k, min(do_bryly(a, (kl[0], kl[1], 2500, kl[2], kl[3], 3200)) for a in q) - r, 0)
        # widoczny w holu tylko w obudowie nad siedziskiem
        hol = [a for a in q if -10797 < a[1] < -8574 and a[2] - r < 2500 and a[0] < 13440]
        if hol:
            dodaj("obudowa: bok", k, ob["x"][1] - max(a[0] for a in hol) - r, 15)
            dodaj("obudowa: ściana zachodnia", k, min(a[0] for a in hol) - r - ob["x"][0], 3)
            wys = [a for a in hol if a[0] + r > 3128 or a[1] > -10085]
            if wys:
                # całe koło rury, nie sama oś: kolano wyrzutu wystawało przez spód (P-247)
                dodaj("obudowa: spód nad siedziskiem", k, min(a[2] - math.sqrt(r * r - d * d) - spod_obudowy(a[1] + d) - 13 for a in wys for d in (-r, -r * .8, -r * .5, 0, r * .5, r * .8, r)), 0)
            pion = [a for a in hol if a[1] < -10085 and a[2] < 1780]
            if pion:
                dodaj("SP12b", k, min(3113 - max(a[0] for a in pion), -10085 - max(a[1] for a in pion)) - r, 5)
    for a, b in combinations(o, 2):
        if {a[:6], b[:6]} & {"ODA", "SUP", "ETA"} or {a, b} == {"ETA-P", "W-2.03S"}:
            continue
        A, B = list(probki(o[a][0], 30)), list(probki(o[b][0], 30))
        d_ = min(math.dist(p_, q_) for p_ in A for q_ in B) - o[a][1] - o[b][1]
        if "W-2.07" in (a, b) and d_ > 500:
            continue
        dodaj("kanał / kanał", f"{a} / {b}", d_, 0 if o[a][1] == o[b][1] == 45 else 14)
    ng = T["skrzynki"]["NG"]["box"]
    dodaj("NG: odstęp od skosu", "naroże", (min(lico(ng[0], y) for y in (ng[1], ng[4])) - ng[5]) * .866, 15)
    dodaj("NG: odstęp od Pł-1", "h", 3370 - ng[5], 100)
    dodaj("NG: zasięg z klapy", "do płyty przyłączy ≤ 700", 700 - (kl[0] - (ng[3] - 259 / 2)), 0)
    dodaj("klapa: bok", "≥ 600", min(kl[2] - kl[0], kl[3] - kl[1]), 600)
    dodaj("klapa między jętkami", "luz", min(max(kl[0] - x, x - kl[2]) for x in BUD["dach"]["krokwie"]["K-1"]["x"]) - J["b"] / 2, 0)
    g = BUD["dach"]["obrys_gl"]
    for k in ("EHA", "OKAP"):                         # WT 2002 § 152 ust. 12: ≥ 3 m od krawędzi dachu, pod którą są okna
        x, y = o[k][0][-1][:2]
        dodaj("wyrzutnia od krawędzi dachu", k, min(x - g[0], y - g[1], g[3] - y) - 100, 3000)
    x, y, h = o["ODA"][0][-1]
    dodaj("czerpnia od wyrzutni", "EHA", math.dist((x, y, h), o["EHA"][0][-1]), 3000)
    for k, r in T["rury90"].items():
        for i, p in enumerate(r):
            dodaj("rura Ø90 ≤ 15 m", f"{k} {i + 1}", 15 - sum(math.dist(a, b) for a, b in zip(p, p[1:])) / 1000, 0)


def probki(pkt, krok=20):
    for a, b in zip(pkt, pkt[1:]):
        n = max(1, int(math.dist(a, b) / krok))
        for i in range(n + 1):
            yield [a[j] + (b[j] - a[j]) * i / n for j in range(3)]


def do_bryly(p, b):
    return math.sqrt(sum(max(b[j] - p[j], 0, p[j] - b[j + 3]) ** 2 for j in range(3)))


def kontrole():
    w = []
    def dodaj(grupa, co, wartosc, minimum):
        w.append((grupa, co, round(wartosc, 2), minimum, wartosc >= minimum - 1e-6))
    C, S, R, E = T["centrala"], T["skrzynki"], T["rozdzielacz"], T["RP1"]
    bryly = {"AHU": C["box"], **{k: v["box"] for k, v in S.items()}, "CO03": R["box"]}
    for k, b in bryly.items():
        if k == "NG":
            continue
        dodaj("skos nad urządzeniem", k, skos(b[1]) - b[5], 20)
    dodaj("miejsce na króćce nad centralą", "AHU", skos(C["box"][1]) - C["box"][5], 250)
    dodaj("głębokość serwisu centrali", "front", C["serwis"][2] - C["serwis"][0], 1000)
    dodaj("wysokość w osi serwisu centrali", "y −11100", skos(-11100), 1900)
    for a, b in combinations(bryly, 2):
        dodaj("odstęp urządzeń", f"{a} / {b}", rzut(bryly[a]).distance(rzut(bryly[b])), 40)
    wejscia = {"ODA": ["AHU"], "EHA": ["AHU"], "ETA": ["AHU", "WP", "WG"], "SUP": ["AHU", "NP"], "OKAP": [], "SUP-P": ["NG"], "ETA-P": []}
    o = osie(T)
    for k, (pkt, r) in o.items():
        wn = [p for p in probki(pkt) if 2785 < p[0] < 9275 and p[1] < -10947]
        dodaj("skos nad kanałem", k, min(skos(p[1] - r) - p[2] - r for p in wn), 15)
        for n, b in bryly.items():
            if n not in wejscia[k]:
                dodaj("kanał / urządzenie", f"{k} / {n}", min(do_bryly(p, b) for p in probki(pkt)) - r, 15)
        for q, (x0, y0, x1, y1) in (("AHU", C["serwis"]), ("CO03", R["serwis"])):
            wys = [p[2] - r for p in probki(pkt) if box(x0 + r, y0, x1, y1 - r).covers(Point(p[:2]))]
            dodaj("przejście pod kanałem w serwisie", f"{k} / {q}", min(wys, default=2500), 2000 if wys else 0)
    for a, b in combinations(o, 2):
        if {a, b} in ({"ETA", "ETA-P"}, {"SUP", "SUP-P"}):       # trójnik
            continue
        A, B = list(probki(o[a][0], 30)), list(probki(o[b][0], 30))
        dodaj("kanał / kanał", f"{a} / {b}", min(math.dist(p, q) for p in A for q in B) - o[a][1] - o[b][1], 14)
    kontrole_nad_sufitem(dodaj)
    for k, v in T["kanaly"].items():
        dodaj("prędkość ≤ 5 m/s", k, 5 - v["q"] / 3600 / (math.pi * (v["d"] / 2000) ** 2), 0)
    went = czytaj(INST / "wentylacja_ac.yaml")
    b = went["bilans_domu"]
    dodaj("bilans nawiewu zgodny", "NP + NG", -abs(S["NP"]["q"] + S["NG"]["q"] - b["nawiew"]["razem"]), 0)
    dodaj("bilans wywiewu zgodny", "WP + WG + ETA-P", -abs(S["WP"]["q"] + S["WG"]["q"] + T["kanaly"]["ETA-P"]["q"] - b["wywiew"]["razem"]), 0)
    for k, v in S.items():
        dodaj("ComfoWell ≤ 400 m³/h", k, 400 - v["q"], 0)
        dodaj("króćce płyt po 10", k, 10 - max(v["plaskie"], v["okragle"]), 0)
    gal = [g for v in S.values() for g in v["obsluguje"]] + ["W-2.03", "W-2.03S"]
    trasy = set(czytaj(INST / "trasy_parter.yaml")["kanaly"]) | set(T["rury90"]) | {"W-2.03"}
    dodaj("każda gałąź ma skrzynkę", "gałęzie", -len(trasy ^ set(gal)) - (len(gal) - len(set(gal))), 0)
    # RP1
    x0, y0, z0, x1, y1, z1 = E["box"]
    dodaj("RP1: skos nad tyłem szafy", "H", skos(y0) - z1, 100)
    dodaj("RP1: pas obsługi w holu", "do H04", E["serwis"][3] - E["serwis"][1], 1000)
    dodaj("RP1: przejście przy otwartych drzwiach", "2 × 525", E["serwis"][3] - y1 - (x1 - x0) / 2, 600)
    dodaj("RP1: wysokość obsługującego", "400 przed szafą", min(2500, skos(y1 + 400)), 2200)
    dodaj("RP1: najwyższy rząd ≤ 1800", "h", 1800 - z1, 0)
    dodaj("RP1: wystaje w 2.07", "≤ 20", 20 - (-10947 - y0), 0)
    dodaj("RP1 / CO03", "odstęp od wody", rzut(E["box"]).distance(rzut(R["box"])), 1500)
    d = BUD["otwory"]["D-2.07"]["rect"]
    dodaj("RP1 / D-2.07", "odstęp od drzwi", x0 - d[2], 500)
    for pet, tr in czytaj(INST / "podlogowka_poddasze.yaml")["trasy"].items():
        dodaj("RP1 / rury CO", pet, LineString(tr).distance(box(E["otwor"][0], -10947, E["otwor"][2], -10797)), 100)
    zaj, poj = zajetosc()
    dodaj("RP1: wolne moduły ≥ 30 %", f"{poj - zaj} z {poj}", (poj - zaj) / poj * 100, 30)
    for k, r in T["rp1_rzedy"].items():
        dodaj("RP1: rząd ≤ 24 M", k, 24 - sum(q[1] for q in r), 0)
    dodaj("RP1-Q10 dla centrali", "B16", 16 - C["prad_A"], 0)
    # CO03
    n = sum("szereg" not in q for q in czytaj(INST / "podlogowka_poddasze.yaml")["petle"].values())
    dodaj("CO03: obwody", f"{n} obwodów", -abs(R["obwody"] - n), 0)
    dodaj("CO03: rozdzielacz w szafce", "długość", R["box"][4] - R["box"][1] - R["dlugosc"], 80)
    dodaj("CO03: LS03 pod skosem", "h", skos(R["box"][1]) - R["LS03"][2] - 60, 100)
    return w


def zajetosc():
    """Zajęte i dostępne moduły RP1."""
    return sum(q[1] for r in T["rp1_rzedy"].values() for q in r), T["RP1"]["modulow"]


def spod_obudowy(y):
    """Wysokość spodu obudowy nad siedziskiem w osi y."""
    O = T["nad_sufitem"]["obudowa"]
    return min(O["spod"], lico(3000, y) - O["nizej"]) if y < O["skos_do"] else O["spod"]


def obudowa_siedziska():
    """GK nad siedziskiem H03: przy SP08 spód równolegle do skosu, od Y skos_do poziomo na 2205; lico X 3680."""
    from bagnowka.ksztalt import wyciag
    from shapely.geometry import Polygon
    O = T["nad_sufitem"]["obudowa"]
    x0, x1 = O["x"]
    ya, yb = O["y"]
    zal = O["skos_do"]
    g = lambda y: min(2500, skos(y))
    dol = [(ya, spod_obudowy(ya)), (zal - .1, spod_obudowy(zal - .1)), (zal, O["spod"]), (yb, O["spod"])]
    gora = [(y, g(y) - 1) for y in (yb, -10096, ya)]
    out = []
    # czoło 12,5 mm i spód jako dwie płaszczyzny; wyciag w płaszczyźnie yz
    cz = wyciag(Polygon(dol + gora), x1 - 13, x1, "tynk", "yz", nazwa="obudowa")
    pas = Polygon([dol[0], dol[1], (zal + 13, dol[1][1]), (zal + 13, O["spod"]), dol[3], (yb, O["spod"] + 13), (zal, O["spod"] + 13), (zal, dol[1][1] + 13), (ya, dol[0][1] + 13)])
    out += [cz, wyciag(pas, x0 + 1, x1 - 13, "tynk", "yz", nazwa="obudowa")]
    return out


# ============================================================ bryły do sceny (h od posadzki)
def bryly():
    from bagnowka.ksztalt import pudlo, rura, walec, walec_x
    out = {}
    c = []
    p = lambda a, b, d, e, z, v, m, r=2: c.append(pudlo(a, b, d, e, z, v, m, r=r))
    # --- centrala
    x0, y0, z0, x1, y1, z1 = T["centrala"]["box"]
    p(x0, x1 - 40, y0, y1, z0, z1 - 41, "biel", 14)
    p(x1 - 44, x1 - 6, y0 + 4, y1 - 4, z0 + 6, z1 - 190, "biel", 12)
    p(x1 - 44, x1, y0 + 4, y1 - 4, z1 - 184, z1 - 45, "grafit", 14)
    p(x1 - 2, x1 + 2, (y0 + y1) / 2 - 60, (y0 + y1) / 2 + 60, z1 - 150, z1 - 85, "ekran", 2)
    for s in (y0 + 175, y1 - 175):
        p(x1 - 8, x1 - 1, s - 125, s + 125, z0 + 560, z0 + 612, "len", 5)
    for a in (x0 + 30, x1 - 80):
        for b in (y0 + 30, y1 - 60):
            p(a, a + 30, b, b + 30, 0, z0, "metal")
    for b in (y0 + 30, y1 - 60):
        p(x0 + 20, x1 - 40, b, b + 30, z0 - 30, z0, "metal")
    for a, b in T["centrala"]["krocce"].values():
        c.append(walec(a, b, z1 - 41, z1 + 6, 108, "grafit"))
    out["AHU"], c = c, []
    # --- skrzynki
    for k, v in T["skrzynki"].items():
        x0, y0, z0, x1, y1, z1 = v["box"]
        if v["uklad"] == "kalenica":
            for a, b in ((0, 42), (42, 548), (548, x1 - x0)):
                p(x0 + a + 1, x0 + b - 1, y0, y1, z0, z1, "ocynk", 4)
            p(x0 - 150, x1 + 60, -9000, -8000, z0 - 12, z0 - 1, "dab", 0)
        elif v["uklad"] == "pion":
            for a, b in ((0, 28), (28, 261), (261, 767), (767, 809)):
                p(x0, x1, y0, y1, a + 1, b - 1, "ocynk", 4)
            for h in (28, 261, 767):
                p(x0 - 7, x1 + 7, y0 - 7, y1 + 7, h - 9, h + 9, "ocynk", 2)
        else:
            kier = 1 if k == "NG" else -1
            s0 = x0 if kier > 0 else x1
            m = 42
            czesci = [(0, 42), (42, 548)] + [(548 + 259 * j, 807 + 259 * j) for j in range(2 if v["plaskie"] else 1)]
            for a, b in czesci:
                p(*sorted((s0 + kier * (a + 1), s0 + kier * (b - 1))), y0, y1, 57, 290, "ocynk", 4)
                p(*sorted((s0 + kier * (b - 9), s0 + kier * (b + 9))), y0 - 7, y1 + 7, 50, 297, "ocynk", 2)
            a, b = (548, 807)
            xs = sorted((s0 + kier * a, s0 + kier * b))
            for q in (x0 + 60, x1 - 60):
                p(q - 15, q + 15, y0 + 30, y1 - 30, 0, 57, "metal")
        out[k], c = c, []
    # --- kanały
    for k, v in T["kanaly"].items():
        r = v["d"] / 2 + v["iz"]
        for a, b in zip(v["pkt"], v["pkt"][1:]):
            c.append(rura([a, b], r, "antracyt" if v["iz"] else "ocynk", n=28))
        for q in v["pkt"][1:-1]:
            from bagnowka.ksztalt import toczony
            pr = [(max(.5, r * math.sin(t * math.pi / 14)), -r * math.cos(t * math.pi / 14)) for t in range(15)]
            c.append(toczony(0, 0, pr, "antracyt" if v["iz"] else "ocynk", n=28).T(None, q))
        out["K-" + k], c = c, []
    # --- rury Ø90, magistrala na ścianach strychu, obudowa nad siedziskiem
    for k, r in T["rury90"].items():
        out["K-" + k] = [rura([tuple(q) for q in w], 45, "len", n=16) for w in r]
    mg = czytaj(INST / "poddasze_co_PD11.yaml")
    r = 13 + mg["magistrala_natynkowa"]["otulina"]
    for (x, y), h, kol, yk in (((4988, -11045), mg["magistrala_natynkowa"]["h"][0], "terakota", -11530), ((5048, -10985), mg["magistrala_natynkowa"]["h"][1], "akcent5", -11470)):
        c.append(rura([(5110, y, -120), (5110, y, h), (5150, -10947 - r - 8, h), (9275 - r - 8, -10947 - r - 8, h), (9275 - r - 8, yk, h)], r, "antracyt", n=16))
    out["K-CO"], c = c, []
    out["K-OBUD"], c = obudowa_siedziska(), []
    kx0, ky0, kx1, ky1 = T["nad_sufitem"]["klapa"]
    p(kx0, kx1, ky0, ky1, 2497, 2499, "grafit", 0)                     # szczelina klapy w suficie holu
    p(kx0 + 4, kx1 - 4, ky0 + 4, ky1 - 4, 2494, 2498, "tynk", 0)
    out["K-KLAPA"], c = c, []
    # --- rozdzielacz w otwartej szafce, siłowniki, przepływomierze, rury
    x0, y0, z0, x1, y1, z1 = T["rozdzielacz"]["box"]
    p(x1 - 4, x1, y0, y1, z0, z1, "biel")
    for a, b in ((y0, y0 + 3), (y1 - 3, y1)):
        p(x0, x1, a, b, z0, z1, "biel", 0)
    p(x0, x1, y0, y1, z1 - 3, z1, "biel", 0)
    n = T["rozdzielacz"]["obwody"]
    from bagnowka.ksztalt import walec_y
    ys = [y0 + 130 + 50 * i for i in range(n)]
    for h, m in ((z0 + 190, "K"), (z0 + 385, "Z")):
        gl = 75 if m == "Z" else 95
        c.append(walec_y(x1 - gl, h, ys[0] - 40, ys[-1] + 60, 19, "metal"))
        c.append(walec_y(x1 - gl, h, ys[-1] + 60, ys[-1] + 130, 24, "mosiadz"))
        p(x1 - gl - 48, x1 - gl - 20, ys[-1] + 85, ys[-1] + 101, h - 6, h + 6, "terakota" if m == "Z" else "akcent5")
        for s in ys:
            if m == "Z":
                c.append(walec(x1 - gl, s, h + 18, h + 78, 11, "szklo"))
                c.append(walec(x1 - gl, s, h + 78, h + 88, 13, "terakota"))
            else:
                c.append(walec(x1 - gl, s, h + 18, h + 84, 20, "biel"))
            c.append(walec(x1 - gl, s, h - 46, h - 16, 13, "mosiadz"))
            c.append(rura([(x1 - gl, s, h - 44), (x1 - gl, s, 0)], 8, "terakota" if m == "Z" else "akcent5"))
    for s, h, kol in ((ys[-1] + 130, z0 + 385, "terakota"), (ys[-1] + 130, z0 + 190, "akcent5")):
        gl = 75 if kol == "terakota" else 95
        c.append(rura([(x1 - gl, s, h), (x1 - gl, s + 20, h), (x1 - gl, s + 20, 0)], 13, kol))
    a, b, h = T["rozdzielacz"]["LS03"]
    p(x1 - 70, x1, b - 160, b + 160, h - 45, h + 45, "len", 6)
    for i in range(8):
        p(x1 - 72, x1 - 69, b - 130 + 34 * i, b - 124 + 34 * i, h + 18, h + 24, "zielony", 0)
    out["CO03"], c = c, []
    # --- RP1: ramka i drzwi licem w holu, korpus w ścianie
    x0, y0, z0, x1, y1, z1 = T["RP1"]["box"]
    p(x0, x1, y0, y0 + 4, z0, z1, "biel", 1)
    for a, b, d, e in ((x0, x0 + 4, z0, z1), (x1 - 4, x1, z0, z1), (x0, x1, z0, z0 + 4), (x0, x1, z1 - 4, z1), ((x0 + x1) / 2 - 2, (x0 + x1) / 2 + 2, z0, z1)):
        p(a, b, y0, y1 - 2, d, e, "biel", 0)
    for a, b, d, e in ((x0 - 20, x1 + 20, z1, z1 + 20), (x0 - 20, x1 + 20, z0 - 20, z0), (x0 - 20, x0, z0, z1), (x1, x1 + 20, z0, z1)):
        p(a, b, y1 - 2, y1 + 6, d, e, "len", 2)
    pol, hr = (x1 - x0) / 2, (z1 - z0 - 60) / 7
    for strona, prawy in (("L", x1 - 15), ("P", x0 + pol - 15)):              # od holu lewa połowa leży od wschodu
        for r in range(7):
            zz = z1 - 30 - hr * (r + 1)
            p(prawy - 495, prawy, y1 - 62, y1 - 58, zz + 3, zz + hr - 3, "len", 1)
            q = prawy
            for n, mod in T["rp1_rzedy"][strona + str(r + 1)]:
                duzy = mod >= 9 or "zaciski" in n
                krok = 1 if n.startswith("zaciski") else mod if duzy else 1
                for m in range(0, mod, krok):
                    b = q - 20.6 * m
                    kol = "grafit" if n.startswith(("IO", "PWM", "akum")) else "zielony" if n.startswith("zaciski") else "biel"
                    p(b - 20.6 * krok + 1, b - 1, y1 - 58, y1 - 22, zz + hr / 2 - 42, zz + hr / 2 + 42, kol, 2)
                    if kol == "biel" and not duzy:
                        p(b - 14, b - 7, y1 - 24, y1 - 12, zz + hr / 2 - 9, zz + hr / 2 + 9, "grafit", 1)
                q -= 20.6 * mod
    for i in range(2):
        a = x0 + i * pol
        c.append(pudlo(a + 3, a + pol - 3, y1 + 4, y1 + 20, z0 + 3, z1 - 3, "len", r=3, nazwa="front"))
        s = x0 if i == 0 else x1
        c.append(pudlo(s - 8, s + 8, y1 + 8, y1 + 8 + pol, z0 + 3, z1 - 3, "len", r=3, nazwa="skrzydlo"))
    c.append(walec_y((x0 + x1) / 2 + 60, z0 + 560, y1 + 20, y1 + 24, 13, "metal", nazwa="front"))
    out["RP1"] = c
    return out


if __name__ == "__main__":
    W = kontrole()
    for q in W:
        if not q[4] or "-v" in sys.argv:
            print("OK  " if q[4] else "BŁĄD", *q[:4])
    print(len(W), "kontroli, błędów", sum(not q[4] for q in W), "• moduły", zajetosc())
    sys.exit(any(not q[4] for q in W))
