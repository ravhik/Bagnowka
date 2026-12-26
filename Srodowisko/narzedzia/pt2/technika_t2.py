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


def okap():
    k = BUD["instalacje"]["kanaly"]["OKAP"]
    return [[x, y, z - P0] for x, y, z in k["pkt"]], k["d"] / 2 + 25


def osie(co):
    """Kanały jako {nazwa: (punkty, promień zewnętrzny)}."""
    o = {k: (v["pkt"], v["d"] / 2 + v["iz"]) for k, v in co["kanaly"].items()}
    o["OKAP"] = okap()
    return o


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
        dodaj("skos nad urządzeniem", k, skos(b[1]) - b[5], 20)
    dodaj("miejsce na króćce nad centralą", "AHU", skos(C["box"][1]) - C["box"][5], 250)
    dodaj("głębokość serwisu centrali", "front", C["serwis"][2] - C["serwis"][0], 1000)
    dodaj("wysokość w osi serwisu centrali", "y −11100", skos(-11100), 1900)
    for a, b in combinations(bryly, 2):
        dodaj("odstęp urządzeń", f"{a} / {b}", rzut(bryly[a]).distance(rzut(bryly[b])), 40)
    wejscia = {"ODA": ["AHU"], "EHA": ["AHU"], "ETA": ["AHU", "WP", "WG"], "SUP": ["AHU", "NP", "NG"], "OKAP": []}
    o = osie(T)
    for k, (pkt, r) in o.items():
        if k != "OKAP":
            wn = [p for p in probki(pkt) if 2785 < p[0] < 9275 and p[1] < -10947]
            dodaj("skos nad kanałem", k, min(skos(p[1] - r) - p[2] - r for p in wn), 15)
        for n, b in bryly.items():
            if n not in wejscia[k]:
                dodaj("kanał / urządzenie", f"{k} / {n}", min(do_bryly(p, b) for p in probki(pkt)) - r, 15)
        for q, (x0, y0, x1, y1) in (("AHU", C["serwis"]), ("CO03", R["serwis"])):
            wys = [p[2] - r for p in probki(pkt) if box(x0 + r, y0, x1, y1 - r).covers(Point(p[:2]))]
            dodaj("przejście pod kanałem w serwisie", f"{k} / {q}", min(wys, default=2500), 2000 if wys else 0)
    for a, b in combinations(o, 2):
        A, B = list(probki(o[a][0], 30)), list(probki(o[b][0], 30))
        dodaj("kanał / kanał", f"{a} / {b}", min(math.dist(p, q) for p in A for q in B) - o[a][1] - o[b][1], 15)
    # obudowa SP12b: x 2785…3113
    for k in ("EHA", "OKAP"):
        x = o[k][0][-1][0]
        dodaj("obudowa SP12b", k, min(x - 2785, 3113 - x) - o[k][1], 0)
    for k, v in T["kanaly"].items():
        dodaj("prędkość ≤ 5 m/s", k, 5 - v["q"] / 3600 / (math.pi * (v["d"] / 2000) ** 2), 0)
    went = czytaj(INST / "wentylacja_ac.yaml")
    b = went["bilans_domu"]
    dodaj("bilans nawiewu zgodny", "NP + NG", -abs(S["NP"]["q"] + S["NG"]["q"] - b["nawiew"]["razem"]), 0)
    dodaj("bilans wywiewu zgodny", "WP + WG", -abs(S["WP"]["q"] + S["WG"]["q"] - b["wywiew"]["razem"]), 0)
    for k, v in S.items():
        dodaj("ComfoWell ≤ 400 m³/h", k, 400 - v["q"], 0)
        dodaj("króćce płyt po 10", k, 10 - max(v["plaskie"], v["okragle"]), 0)
    gal = [g for v in S.values() for g in v["obsluguje"]]
    trasy = set(czytaj(INST / "trasy_parter.yaml")["kanaly"]) | set(czytaj(INST / "poddasze.yaml")["wentylacja"]) | {"N-2.03S"}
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
    n = len(czytaj(INST / "podlogowka_poddasze.yaml")["petle"])
    dodaj("CO03: obwody", f"{n} pętli", -abs(R["obwody"] - n), 0)
    dodaj("CO03: rozdzielacz w szafce", "długość", R["box"][4] - R["box"][1] - R["dlugosc"], 80)
    dodaj("CO03: LS03 pod skosem", "h", skos(R["box"][1]) - R["LS03"][2] - 60, 100)
    return w


def zajetosc():
    """Zajęte i dostępne moduły RP1."""
    return sum(q[1] for r in T["rp1_rzedy"].values() for q in r), T["RP1"]["modulow"]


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
        if v["uklad"] == "pion":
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
            for i in range(v["okragle"]):
                u = xs[0] + 72 + 115 * (i % 2)
                w = y0 + 65 + 101 * (i // 2)
                g = skos(w)
                c.append(rura([(u, w, 290), (u, w, g - 200), (u, w + 60, g - 60), (u, w + 330, skos(w + 330) + 40)], 45, "len", n=18, gladz=5))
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
