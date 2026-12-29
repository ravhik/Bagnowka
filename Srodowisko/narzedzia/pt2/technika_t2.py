# -*- coding: utf-8 -*-
"""Strych techniczny 2.07 i szafa RP1 (P-242…P-252): kontrole i bryły do sceny. Dane: strych_techniczny.yaml.
technika_t2.py wypisuje wyniki kontroli."""
import math
import sys
from itertools import combinations
from pathlib import Path

import yaml
import numpy as np
from shapely.geometry import LineString, Point, box

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "Srodowisko/narzedzia"))
INST = ROOT / "01_Baza_Domu/instalacje"
czytaj = lambda p: yaml.safe_load(Path(p).read_text("utf8"))
T = czytaj(INST / "strych_techniczny.yaml")
POMIESZCZENIA_FLAT = ("E1", "E2", "M04", "M07", "S2")      # rozdzielacze Flat 51 w podłodze strychu (P-326)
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


def jetka_y0(x):
    """Południowy koniec jętki J-1: K-4, na skrzydle do krokwi koszowej."""
    d = BUD["dach"]
    yw = d["kalenica_gl"]["y"] - (d["kalenica_gl"]["z"] - d["kalenica_skrzydla"]["z"]) / d["spadek"]
    return max(T["nad_sufitem"]["jetki"]["y"][0], yw - abs(x - d["kalenica_skrzydla"]["x"]) if x > d["obrys_skrzydla"][0] else -1e5)


def os_galezi(k):
    """Oś gałęzi poddasza w rzucie, do arkuszy."""
    return [q[:2] for q in T["kanaly"]["ETA-P"]["pkt"]] if k == "W-2.03" else [q[:2] for q in T["rury90"][k][0]]


def kontrole_nad_sufitem(dodaj):
    """P-247: kanały w wolnej przestrzeni nad jętkami; żaden nie leży w ociepleniu, belce, ścianie nośnej ani w świetle klapy."""
    N, o = T["nad_sufitem"], wszystkie()
    J, bel = N["jetki"], []
    for x in BUD["dach"]["krokwie"]["K-1"]["x"]:
        bel.append((f"J-1 {x}", (x - J["b"] / 2, jetka_y0(x), J["h"][0], x + J["b"] / 2, J["y"][1], J["h"][1])))
    for k, v in BUD["dach"]["slupki"].items():
        bel += [(f"{k} {x}", (x - 60, y - 60, 0 if k == "Sd-2" else 2600, x + 60, y + 60, 3400)) for x, y in v]
    p = BUD["dach"]["platew"]
    bel.append(("Pł-1", (p["x"][0], p["y"] - p["b"] / 2, 3370, p["x"][1], p["y"] + p["b"] / 2, 3570)))
    for k, s in BUD["sciany"].items():
        if s["kond"] == 1 and s["klasa"] in ("nosna", "zewn"):
            bel += [(k, (*r[:2], 0, *r[2:], N["sciany_h"].get(k, 4000))) for r in s["rdzen"]]
    kom = [(*r[:2], 0, *r[2:], 4000) for r in BUD["dach"]["komin"]["rdzen"]]
    kl = N["klapa"]
    prog = {"ODA": ("PZ2",), "EHA": ()}
    O = [v["rect"] for v in BUD["otwory"].values() if v["kond"] == 1]
    for k, (pkt, r) in o.items():
        q = [a for a in probki(pkt, 25)]
        we = [a for a in q if a[0] > 2790 and a[2] < lico(a[0], a[1]) + (0 if k == "EHA" else 9999)]
        if k == "EHA":                      # końcowe piony przechodzą przez dach
            we = [a for a in we if not (a[2] > 2820)]
        if k != "ODA":
            dodaj("odstęp od skosu", k, min((lico(a[0], a[1]) - a[2]) * math.cos(math.radians(30)) for a in we) - r, 8)
        w_bel = [(min(do_bryly(a, b) for a in q) - r, n) for n, b in bel if n not in prog.get(k, ())]
        dodaj("odstęp od belek, słupów i ścian nośnych", f"{k} / {min(w_bel)[1]}", min(w_bel)[0], 5)
        dodaj("odstęp od komina", k, min(do_bryly(a, b) for a in q for b in kom) - r, 150)
        dodaj("klapa: nad otworem wolno", k, min(do_bryly(a, (kl[0], kl[1], 2500, kl[2], kl[3], 3200)) for a in q) - r, 0)
        # P-250: w holu kanał jest albo w tunelu pod oknem, albo w pionie SP12a
        hol = [a for a in q if -10797 < a[1] < -8574 and a[2] - r < 2500 and a[0] < 13440]
        if hol:
            tu, pi = N["tunel"], N["pion"]
            dodaj("tunel i pion: boki", k, min(min(a[0] for a in hol) - r - tu["x"][0], pi["x"][1] - max(a[0] for a in hol) - r), 5)
            dodaj("tunel: nad posadzką", k, min(a[2] for a in hol) - r + tu.get("bez_paneli", 0), 5)
            gora = [a for a in hol if a[2] + r > tu["wierzch"] - tu["plyta"]]      # to, co wystaje ponad tunel, musi być w pionie
            dodaj("pion SP12a", k, min(min(a[1] for a in gora) - r - pi["y"][0], pi["y"][1] - max(a[1] for a in hol) - r), 5)
    for a, b in combinations(o, 2):
        if {a, b} & W_SZAFIE or {a, b} == {"ETA-P", "W-2.03S"}:
            continue
        A, B = list(probki(o[a][0], 30)), list(probki(o[b][0], 30))
        d_ = min(math.dist(p_, q_) for p_ in A for q_ in B) - o[a][1] - o[b][1]
        if "W-2.07" in (a, b) and d_ > 500:
            continue
        dodaj("kanał / kanał", f"{a} / {b}", d_, 0 if o[a][1] == o[b][1] == 45 else 14)
    ng = T["skrzynki"]["NG"]["box"]
    dodaj("NG: odstęp od skosu", "naroże", (min(lico(ng[0], y) for y in (ng[1], ng[4])) - ng[5]) * .866, 15)
    dodaj("NG: odstęp od Pł-1", "h", 3370 - ng[5], 100)
    dodaj("NG: zasięg z klapy", "do płyty przyłączy ≤ 700", 700 - max(kl[0] - (ng[3] - 259 / 2), (ng[3] - 259 / 2) - kl[2]), 0)
    dodaj("klapa: krótszy bok", "≥ 450", min(kl[2] - kl[0], kl[3] - kl[1]), 450)      # P-318: między jętkami K-4 jest 468
    dodaj("klapa: dłuższy bok", "≥ 600", max(kl[2] - kl[0], kl[3] - kl[1]), 600)
    dodaj("klapa między jętkami", "luz", min(max(kl[0] - x, x - kl[2]) for x in BUD["dach"]["krokwie"]["K-1"]["x"]) - J["b"] / 2, 0)
    g = BUD["dach"]["obrys_gl"]
    for k in ("EHA",):                                # WT 2002 § 152 ust. 12: ≥ 3 m od krawędzi dachu, pod którą są okna
        x, y = o[k][0][-1][:2]
        dodaj("wyrzutnia od krawędzi dachu", k, min(x - g[0], y - g[1], g[3] - y) - 100, 3000)
    x, y, h = o["ODA"][0][-1]
    dodaj("czerpnia od wyrzutni", "EHA", math.dist((x, y, h), o["EHA"][0][-1]), 3000)
    for k, r in T["rury90"].items():
        for i, p in enumerate(r):
            dodaj("rura Ø90 ≤ 15 m", f"{k} {i + 1}", 15 - sum(math.dist(a, b) for a, b in zip(p, p[1:])) / 1000, 0)


W_SZAFIE = {"ODA", "SUP", "ETA", "N-S2", "N-M04", "N-M07", "W-E1", "W-E2"}      # kanały tylko w ścianie-szafie, sprawdza je kontrole()


def tlumik(k):
    """Punkty (n × 3) i promień walców wpisanych w obrys tłumika; końce płaskie."""
    v = T["tlumiki"][k]
    a, b = (np.array(q, float) for q in v["os"])
    w, h = v["przekroj"]
    d = (b - a) / np.linalg.norm(b - a)
    bok = np.array([1.0, 0, 0]) if abs(d[0]) < .9 else np.array([0, 1.0, 0])
    gora, r = np.cross(d, bok), 12
    s = np.array(list(probki([a.tolist(), b.tolist()], 14)))
    u, z = np.linspace(-w / 2 + r, w / 2 - r, 14), np.linspace(-h / 2 + r, h / 2 - r, 18)
    return np.vstack([s + bok * i + gora * j for i in u for j in z if i in (u[0], u[-1]) or j in (z[0], z[-1])]), r


def odl(a, b):
    """Najmniejsza odległość dwóch chmur punktów."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    return min(float(np.sqrt(((a[i:i + 300, None] - b[None]) ** 2).sum(-1)).min()) for i in range(0, len(a), 300))


def odl_bryly(p, b):
    p = np.asarray(p, float)
    b = np.asarray(b, float)
    return float(np.sqrt((np.maximum(np.maximum(b[:3] - p, p - b[3:]), 0) ** 2).sum(1)).min())


def kontrole_rozdzielaczy(dodaj):
    """P-324…P-326: tłumiki, przejścia i rozdzielacze Flat 51, klapy rewizyjne, promienie kolan, przepływ na kanał."""
    S, L, C = T["skrzynki"], T["tlumiki"], T["centrala"]
    o = {k: (np.array(list(probki(p, 14))), r) for k, (p, r) in osie(T).items()}
    o["W-2.07"] = (np.array(list(probki(T["rury90"]["W-2.07"][0], 14))), 45)
    o.update({k: tlumik(k) for k in L})
    styk = {frozenset((k, n)) for k, v in T["kanaly"].items() for n in v["laczy"]}
    twarde = {"AHU": C["box"], **{"przejście " + k: S[k]["przejscie"] for k in POMIESZCZENIA_FLAT}}
    x0, x1 = 2785, T["zabudowa"]["front_x"][0]
    for a in L:
        p, r = o[a]
        if a != "TL-EHA":
            dodaj("tłumik pod skosem", a, min((skos(q[1]) - q[2]) for q in p) * .866 - r, 15)
            dodaj("tłumik w ścianie-szafie", a, min(p[:, 0].min() - r - x0, x1 - p[:, 0].max() - r, p[:, 1].min() - r + 13031), 5)
        else:
            dodaj("tłumik nad jętkami", a, p[:, 2].min() - r - T["nad_sufitem"]["jetki"]["h"][1], 5)
        for b in o:
            if b != a and frozenset((a, b)) not in styk and not (b in L and b < a):
                q, r2 = o[b]
                if a == "TL-EHA" or b not in ("SUP-P", "ETA-P", "EHA"):
                    q = q[(q >= p.min(0) - 400).all(1) & (q <= p.max(0) + 400).all(1)]
                else:
                    q = q[q[:, 1] < -11000]
                if len(q):
                    dodaj("tłumik / kanał", f"{a} / {b}", odl(p, q) - r - r2, 8)
        for n, b in twarde.items():
            dodaj("tłumik / urządzenie", f"{a} / {n}", odl_bryly(p, b) - r, 8)
    for k in W_SZAFIE | {"W-2.07"}:
        for n, b in twarde.items():
            if n.split()[-1] not in T["kanaly"].get(k, {}).get("laczy", []) and not (k, n) == ("W-2.07", "przejście E1"):
                dodaj("kanał / przejście", f"{k} / {n}", odl_bryly(o[k][0], b) - o[k][1], 8)
    dol = {}
    for k in POMIESZCZENIA_FLAT:
        v = S[k]
        b = v["box"]
        dol[k] = (b[2], b[5], rzut(b), k)
        dol["przejście " + k] = (v["przejscie"][2], 0, rzut(v["przejscie"]), k)
        if "doplyw" in v:
            dol["dopływ " + k] = (*v["doplyw"]["h"], LineString(v["doplyw"]["os"]).buffer(v["doplyw"]["szer"] / 2, cap_style=2, join_style=2), k)
        sr = ((b[0] + b[3]) / 2, (b[1] + b[4]) / 2)
        pok = box(sr[0] - 131, sr[1] - 131, sr[0] + 131, sr[1] + 131)
        if "klapa" in v:
            dodaj("klapa nad pokrywą rozdzielacza", k, 1 if box(*v["klapa"]).covers(pok) else 0, 1)
            dodaj("klapa: wysokość pod skosem", k, skos(v["klapa"][1]), 850)
            for n, m in czytaj(next((ROOT / "02_Kondygnacje/02_Poddasze").glob("2.07*/pokoj.yaml")))["meble"].items():
                dodaj("klapa wolna od mebli", f"{k} / {n}", box(*v["klapa"]).distance(box(m[1], m[2], m[1] + m[3], m[2] + m[4])), 5)
        else:
            nad = min(odl_bryly(p, (*pok.bounds[:2], b[5], *pok.bounds[2:], 700)) - r for p, r in o.values())
            dodaj("pokrywa pod pokładem: wolne do H 700", k, nad, 0)
            dodaj("pokrywa pod pokładem: zasięg od frontu", k, 700 - (x1 - sr[0]), 0)
        dodaj("rozdzielacz: wolne wyjścia", k, v["wyjsc"] - v["plaskie"], 0)
        dodaj("rozdzielacz ≤ 300 m³/h", k, 300 - v["q"], 0)
        dodaj("rozdzielacz pod jastrychem", k, -88 - b[5], 0)
    for a, b in combinations(dol, 2):
        A, B = dol[a], dol[b]
        if A[3] != B[3] and A[2].intersection(B[2]).area > 1:
            dodaj("rozdzielacze i dopływy", f"{a} / {b}", max(A[0], B[0]) - min(A[1], B[1]), 1)
    ciche = {"M04", "M07"}
    glosne = {k for k in POMIESZCZENIA_FLAT if any(g[:6] in ("N-1.09", "N-1.10") for g in S[k]["obsluguje"])}
    dodaj("ciche pokoje osobno od salonu", "1.04, 1.07 / 1.09", 0 if ciche & glosne or not all(len(S[k]["obsluguje"]) == 1 for k in ciche) else 1, 1)
    for k in ("ODA", "EHA"):
        p, D = T["kanaly"][k]["pkt"], T["kanaly"][k]["d"]
        kat = [0] + [_kat(*p[i:i + 3]) for i in range(len(p) - 2)] + [0]
        for i, (a, b) in enumerate(zip(p, p[1:])):
            dodaj("kolana o promieniu 1D", f"{k} odcinek {i + 1}", math.dist(a, b) - D * (math.tan(kat[i] / 2) + math.tan(kat[i + 1] / 2)), -1)
    w = czytaj(INST / "wentylacja_ac.yaml")
    for k, v in w["wentylacja"].items():
        dodaj("m³/h na kanał płaski", k, (w["na_kanal"]["ciche_max"] if k[2:6] in w["na_kanal"]["ciche"] else w["na_kanal"]["max"]) - v["q"] / v["rury"], 0)


def _kat(a, b, c):
    u, v = np.subtract(b, a), np.subtract(c, b)
    return math.acos(max(-1, min(1, float(u @ v / np.linalg.norm(u) / np.linalg.norm(v)))))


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
        dodaj("odstęp urządzeń", f"{a} / {b}", math.hypot(rzut(bryly[a]).distance(rzut(bryly[b])), max(bryly[a][2] - bryly[b][5], bryly[b][2] - bryly[a][5], 0)), 15)     # E1 leży w podłodze częściowo pod centralą (P-326)
    o = osie(T)
    for k, (pkt, r) in o.items():
        wn = [p for p in probki(pkt) if 2785 < p[0] < 9275 and p[1] < -10947]
        dodaj("skos nad kanałem", k, min(skos(p[1] - r) - p[2] - r for p in wn), 15)
        for n, b in bryly.items():
            if n not in T["kanaly"][k]["laczy"]:
                dodaj("kanał / urządzenie", f"{k} / {n}", min(do_bryly(p, b) for p in probki(pkt)) - r, 15)
        for q, (x0, y0, x1, y1) in (("AHU", C["serwis"]), ("CO03", R["serwis"])):
            wys = [p[2] - r for p in probki(pkt) if box(x0 + r, y0, x1, y1 - r).covers(Point(p[:2]))]
            dodaj("przejście pod kanałem w serwisie", f"{k} / {q}", min(wys, default=2500), 2000 if wys else 0)
    for a, b in combinations(o, 2):
        if b in T["kanaly"][a]["laczy"] or a in T["kanaly"][b]["laczy"] or {a, b} == {"ODA", "EHA"}:       # trójnik; czerpnia i wyrzut: osobna kontrola niżej
            continue
        A, B = list(probki(o[a][0], 30)), list(probki(o[b][0], 30))
        dodaj("kanał / kanał", f"{a} / {b}", min(math.dist(p, q) for p in A for q in B) - o[a][1] - o[b][1], 14)
    q = {k: list(probki(o[k][0], 20)) for k in ("ODA", "EHA")}
    kr = lambda p: [a for a in p if a[2] > C["box"][5] + 200 or a[1] < C["box"][1] - 1 or abs(a[0] - C["krocce"]["ODA"][0]) > 1 and abs(a[0] - C["krocce"]["EHA"][0]) > 1]
    dodaj("kanał / kanał", "ODA / EHA poza blokiem izolacji przy króćcach", odl(kr(q["ODA"]), q["EHA"]) - o["ODA"][1] - o["EHA"][1], -5)
    dodaj("wspólny blok izolacji przy króćcach", "ODA / EHA, mm wełny", math.dist(C["krocce"]["ODA"], C["krocce"]["EHA"]) - 200, 80)
    kontrole_rozdzielaczy(dodaj)
    nogi = [(x, y, 0, x + 40, y + 40, C["box"][2]) for x, y in C["nogi"]]
    for k, (pkt, r) in o.items():
        dodaj("kanał / nogi ramy centrali", k, min(do_bryly(p, b) for p in probki(pkt) for b in nogi) - r, 10)
    kontrole_nad_sufitem(dodaj)
    for k, v in T["kanaly"].items():
        dodaj("prędkość ≤ 5 m/s", k, 5 - v["q"] / 3600 / (math.pi * (v["d"] / 2000) ** 2), 0)
    went = czytaj(INST / "wentylacja_ac.yaml")
    b = went["bilans_domu"]
    dodaj("bilans nawiewu zgodny", "M04 + M07 + S2 + NG", -abs(sum(S[k]["q"] for k in ("M04", "M07", "S2", "NG")) - b["nawiew"]["razem"]), 0)
    dodaj("bilans wywiewu zgodny", "E1 + E2 + ETA-P + W-2.07", -abs(S["E1"]["q"] + S["E2"]["q"] + T["kanaly"]["ETA-P"]["q"] + b["wywiew"]["strych_2.07"] - b["wywiew"]["razem"]), 0)
    for k, v in S.items():
        dodaj("ComfoWell ≤ 400 m³/h", k, 400 - v["q"], 0)
        dodaj("króćce płyt po 10", k, 10 - max(v["plaskie"], v["okragle"]), 0)
    gal = [g for v in S.values() for g in v["obsluguje"]] + ["W-2.03", "W-2.03S", "W-2.07"]
    trasy = set(czytaj(INST / "trasy_parter.yaml")["kanaly"]) | set(T["rury90"]) | {"W-2.03"}
    dodaj("każda gałąź ma skrzynkę", "gałęzie", -len(trasy ^ set(gal)) - (len(gal) - len(set(gal))), 0)
    # RP1
    x0, y0, z0, x1, y1, z1 = E["box"]
    # P-251: szafa natynkowa na pełnej ścianie 120 mm, drzwi muszą się otworzyć pod skosem
    dodaj("RP1: natynkowo, nie wchodzi w ścianę SP08", "tył szafy", -10947 - y1, 0)
    dodaj("RP1: głębokość jak u producenta", "165", y1 - y0, 165)
    dodaj("RP1: róg drzwi pod skosem przy otwieraniu", "pion", skos(y0 - E["drzwi"]) - z1, 60)
    dodaj("RP1: skrzydło = pół szafy", "mm", E["drzwi"] - (x1 - x0) / 2, 0)
    dodaj("RP1: wolne przed szafą", "do regału G03", y0 + 12565, 1000)
    dodaj("RP1: wolne przy otwartych drzwiach", "do regału G03", y0 - E["drzwi"] + 12565, 800)
    dodaj("RP1: wysokość obsługującego", "400 przed szafą", skos(y0 - 400), 1650)
    dodaj("RP1: rzędy w zasięgu", "400 do 1700", min(z0 - 400, 1700 - z1), 0)
    dodaj("RP1 / CO03", "odstęp od wody", rzut(E["box"]).distance(rzut(R["box"])), 1500)
    d = BUD["otwory"]["D-2.07"]["rect"]
    dodaj("RP1 / D-2.07", "odstęp od drzwi", x0 - d[2], 500)
    zaj, poj = zajetosc()
    dodaj("RP1: wolne moduły ≥ 30 %", f"{poj - zaj} z {poj}", (poj - zaj) / poj * 100, 30)
    for k, r in T["rp1_rzedy"].items():
        dodaj("RP1: rząd ≤ 24 M", k, 24 - sum(q[1] for q in r), 0)
    dodaj("RP1-Q10 dla centrali", "B16", 16 - C["prad_A"], 0)
    # Zabudowa techniczna i serwis centrali (P-251)
    for q in panele():
        g = gabaryt(q)
        for k, (pkt, r) in wszystkie().items():
            if k in o or k == "W-2.07":
                p_ = list(probki(pkt))[:-6] if k == "W-2.07" else list(probki(pkt))      # koniec rury wchodzi w zawór w panelu
                dodaj("kanał / panel zabudowy", f"{k} / {q[0]}", min(do_bryly(p, g) for p in p_) - r, 5)
        for k in T["tlumiki"]:
            if k != "TL-EHA":
                p_, r = tlumik(k)
                dodaj("tłumik / panel zabudowy", f"{k} / {q[0]}", odl_bryly(p_, g) - r, 5)
    # P-252: jedna płaszczyzna zabudowy przed drzwiami do strychu, skrzydło otwiera się pod skosem
    Z = T["zabudowa"]
    d0 = BUD["otwory"]["D-2.07"]["rect"]
    dodaj("zabudowa nie wchodzi w otwór D-2.07", "mm", d0[0] - Z["front_x"][1], 15)
    dr = Z["drzwi"]
    dodaj("drzwi centrali pod skosem po otwarciu", "mm", skos(dr["y"][0]) - dr["h"][1], 30)
    dodaj("drzwi centrali: światło na centralę", "mm", min(C["box"][1] - dr["y"][0], dr["y"][1] - C["box"][4] + 1), 0)
    dodaj("drzwi centrali: skrzydło w głębi strychu", "do VAC", 5380 - Z["front_x"][1] - (dr["y"][1] - dr["y"][0]), 400)
    s = T["serwis_centrali"]
    for k in ("filtr", "wymiennik"):
        dodaj("wysuw w strefie serwisu", k, 5380 - C["box"][3] - s[k][0] - 500, 0)     # 500 na osobę, dalej stacja VAC
    dodaj("wysokość osoby przy filtrach", "y −11200", skos(-11200), 1800)
    # CO03
    n = sum("szereg" not in q for q in czytaj(INST / "podlogowka_poddasze.yaml")["petle"].values())
    dodaj("CO03: obwody", f"{n} obwodów", -abs(R["obwody"] - n), 0)
    dodaj("CO03: rozdzielacz w szafce", "długość", R["box"][4] - R["box"][1] - R["dlugosc"], 80)
    dodaj("CO03: LS03 pod skosem", "h", skos(R["box"][1]) - R["LS03"][2] - 60, 100)
    return w


def panele():
    """Ściana-szafa rekuperacji (P-252): [(nazwa, płaszczyzna, wielokąt, a0, a1)], yz → wzdłuż x, xz → wzdłuż y, xy → wzdłuż h."""
    Z = T["zabudowa"]
    lz, (f0, f1), (d0, d1), (h0, h1), m = Z["luz_skosu"], Z["front_x"], Z["drzwi"]["y"], Z["drzwi"]["h"], Z["podzial_y"]
    trap = lambda a, b, h: [(a, h), (b, h), (b, skos(b) - lz), (a, skos(a) - lz)]
    return [("drzwi centrali", "yz", [(d0, h0), (d1, h0), (d1, h1), (d0, h1)], f0, f1),
            ("nad drzwiami", "yz", trap(d0, d1, h1 + 4), f0, f1),
            ("listwa N", "yz", trap(d1 + 4, -10949, h0), f0, f1),
            ("komora N", "yz", trap(m + 2, d0 - 4, h0), f0, f1),
            ("komora S", "yz", trap(-13031, m - 2, h0), f0, f1)]


def gabaryt(p):
    """Prostopadłościan opisany na panelu, układ jak box."""
    _, pl, w, a, b = p
    u, v = [q[0] for q in w], [q[1] for q in w]
    return {"yz": (a, min(u), min(v), b, max(u), max(v)), "xz": (min(u), a, min(v), max(u), b, max(v)), "xy": (min(u), min(v), a, max(u), max(v), b)}[pl]


def zajetosc():
    """Zajęte i dostępne moduły RP1."""
    return sum(q[1] for r in T["rp1_rzedy"].values() for q in r), T["RP1"]["modulow"]


# ============================================================ bryły do sceny (h od posadzki)
def bryly():
    from bagnowka.ksztalt import pudlo, rotm, rura, walec, walec_x, wyciag
    out = {}
    c = []
    p = lambda a, b, d, e, z, v, m, r=2: c.append(pudlo(a, b, d, e, z, v, m, r=r))
    # --- centrala: korpus, pokrywa na 3 śruby, wizjer uchylny, dwie zaślepki filtrów pod skosem
    x0, y0, z0, x1, y1, z1 = T["centrala"]["box"]
    ym, zf = (y0 + y1) / 2, z1 - 118
    p(x0, x1 - 40, y0, y1, z0, z1 - 41, "biel", 14)
    p(x1 - 44, x1 - 6, y0 + 4, y1 - 4, z0 + 6, z1 - 190, "biel", 12)
    c[-1].nazwa = "pokrywa"
    p(x1 - 42, x1 - 34, y0 + 4, y1 - 4, z1 - 186, z1 - 45, "antracyt", 2)
    p(x1 - 34, x1 - 24, ym - 62, ym + 62, z1 - 168, z1 - 58, "ekran", 2)
    for s, kat in ((ym - 200, 32), (ym + 200, -32)):
        c.append(pudlo(-34, -14, -95, 95, -21, 21, "grafit", r=5, nazwa="zaślepka").T(rotm("x", kat), (x1, s, zf)))
        c.append(pudlo(-35, -33, -92, 92, -17, 17, "ekran", r=0, nazwa="szczelina").T(rotm("x", kat), (x1, s, zf)))
    c.append(pudlo(x1 - 10, x1, y0 + 4, y1 - 4, z1 - 184, z1 - 45, "grafit", r=4, nazwa="wizjer"))
    c.append(pudlo(x1 - 1, x1 + 1, ym - 60, ym + 60, z1 - 150, z1 - 85, "ekran", r=0, nazwa="wizjer"))
    for a, b in T["centrala"]["nogi"]:
        p(a, a + 40, b, b + 40, 0, z0 - 1, "metal")
        p(a, a + 40, y0 - 40, y1, z0 - 17, z0 - 1, "metal")
    for a, b in T["centrala"]["krocce"].values():
        c.append(walec(a, b, z1 - 41, z1 + 6, 108, "grafit"))
    out["AHU"], c = c, []
    # --- skrzynki
    for k, v in T["skrzynki"].items():
        x0, y0, z0, x1, y1, z1 = v["box"]
        if v["uklad"] == "flat51":                                      # P-326: rozdzielacz w podłodze, przejście, dopływ, klapa
            p(x0, x1, y0, y1, z0, z1, "ocynk", 6)
            xs, ys = (x0 + x1) / 2, (y0 + y1) / 2
            p(xs - 130, xs + 130, ys - 130, ys + 130, z1, z1 + 4, "len", 1)
            q = v["przejscie"]
            p(q[0], q[3], q[1], q[4], q[2], q[5], "ocynk", 6)
            if "doplyw" in v:
                from shapely.geometry import LineString as _L
                dp = v["doplyw"]
                c.append(wyciag(_L(dp["os"]).buffer(dp["szer"] / 2, cap_style=2, join_style=2), *dp["h"], "ocynk"))
            if "klapa" in v:
                a, b, d, e = v["klapa"]
                p(a, d, b, e, -3, -1, "grafit", 0)                      # szczelina ramki
                p(a + 4, d - 4, b + 4, e - 4, -3, 0, "biel", 0)
        elif v["uklad"] == "kalenica":
            for a, b in ((0, 42), (42, 548), (548, x1 - x0)):
                p(x0 + a + 1, x0 + b - 1, y0, y1, z0, z1, "ocynk", 4)
            p(x0 - 150, x1 + 60, -9000, -8000, z0 - 12, z0 - 1, "dab", 0)
        out[k], c = c, []
    # --- tłumiki: prostopadłościan wzdłuż osi, na spadku równoległy do skosu
    for k, v in T["tlumiki"].items():
        a, b = (np.array(q, float) for q in v["os"])
        d = b - a
        L_ = float(np.linalg.norm(d))
        w, h = v["przekroj"]
        if abs(d[0]) > abs(d[1]):
            c.append(pudlo(0, L_, -w / 2, w / 2, -h / 2, h / 2, "ocynk", r=8, nazwa="tłumik").T(None, tuple(a)))
        else:
            kat = math.degrees(math.atan2(-d[2], -d[1]))
            c.append(pudlo(-w / 2, w / 2, -L_, 0, -h / 2, h / 2, "ocynk", r=8, nazwa="tłumik").T(rotm("x", kat), tuple(a)))
        out["K-" + k], c = c, []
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
    # --- rury Ø90
    for k, r in T["rury90"].items():
        out["K-" + k] = [rura([tuple(q) for q in w], 45, "len", n=16) for w in r]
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
    # front szafki CO03 od posadzki, dwa skrzydła pod nogami rur (P-252)
    x0, y0, z0, x1, y1, z1 = T["rozdzielacz"]["box"]
    for a, b in ((y0, (y0 + y1) / 2 - 1), ((y0 + y1) / 2 + 1, y1)):
        c.append(pudlo(x0 - 18, x0 - 2, a, b, 8, z1, "biel", r=2, nazwa="front CO03"))
    for a, b in ((y0, y0 + 16), (y1 - 16, y1)):
        p(x0, x1, a, b, 8, z0, "biel", 0)
    out["K-FCO"], c = c, []
    # ściana-szafa rekuperacji, drzwi i ich stan otwarty, zawór wywiewu
    out["K-ZAB"] = [wyciag(w, a, b, "biel", plaszcz=pl, nazwa="panel " + n) for n, pl, w, a, b in panele()]
    f1, (d0, d1), (h0, h1) = T["zabudowa"]["front_x"][1], T["zabudowa"]["drzwi"]["y"], T["zabudowa"]["drzwi"]["h"]
    c.append(pudlo(f1 + 1, f1 + 3, d1 - 60, d1 - 34, 960, 1100, "grafit", r=1, nazwa="panel drzwi centrali uchwyt"))
    c += [pudlo(f1 + 2, f1 + 2 + d1 - d0, d0, d0 + 16, h0, h1, "biel", r=2, nazwa="skrzydlo centrali")]
    out["K-DRZ"], c = c, []
    # --- RP1 natynkowa: rysowana licem na północ i obrócona o 180°; y1 to lico drzwi
    x0, y0, z0, x1, y1, z1 = T["RP1"]["box"]
    lico_d, y1 = y1, y1 - 20
    p(x0, x1, y0, y0 + 4, z0, z1, "biel", 1)
    for a, b, d, e in ((x0, x0 + 4, z0, z1), (x1 - 4, x1, z0, z1), (x0, x1, z0, z0 + 4), (x0, x1, z1 - 4, z1), ((x0 + x1) / 2 - 2, (x0 + x1) / 2 + 2, z0, z1)):
        p(a, b, y0, y1, d, e, "biel", 0)
    # osłona kabli od szafy do skosu, dwie płyty zdejmowane
    for a, b in ((x0, (x0 + x1) / 2 - 1), ((x0 + x1) / 2 + 1, x1)):
        c.append(wyciag([(y0, z1 + 3), (lico_d - 2, z1 + 3), (lico_d - 2, skos(y0) - 8), (y0, skos(-10947) - 8)], a, b, "biel", plaszcz="yz", nazwa="osłona kabli RP1"))
    pol, hr = (x1 - x0) / 2, (z1 - z0 - 60) / 7
    for strona, prawy in (("L", x1 - 15), ("P", x0 + pol - 15)):              # przed obrotem lewa połowa leży od wschodu, po obrocie od zachodu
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
        c.append(pudlo(a + 3, a + pol - 3, y1 + 2, y1 + 20, z0 + 3, z1 - 3, "biel", r=3, nazwa="front"))
        s = x0 if i == 0 else x1
        c.append(pudlo(s - 8, s + 8, y1 + 20, y1 + 20 + pol - 3, z0 + 3, z1 - 3, "biel", r=3, nazwa="skrzydlo"))
    c.append(walec_y((x0 + x1) / 2 + 60, z0 + 560, y1 + 20, y1 + 24, 13, "metal", nazwa="front"))
    out["RP1"] = [q.T([[-1, 0, 0], [0, -1, 0], [0, 0, 1]], [x0 + x1, y0 + lico_d, 0]) for q in c]
    return out


def bryly_serwis():
    """Stany serwisowe centrali do kadrów i arkusza IS-14: F — wymiana filtrów, W — wyjęty wymiennik. Wymiary filtra i wymiennika odczytane z rysunków instrukcji."""
    from bagnowka.ksztalt import pudlo, rotm, rura, toczony, wyciag
    x0, y0, z0, x1, y1, z1 = T["centrala"]["box"]
    ym, zf = (y0 + y1) / 2, z1 - 118
    F, W, K = [], [], []
    # wizjer odchylony do przodu na dolnej krawędzi
    wiz = pudlo(-10, 0, y0 + 4, y1 - 4, 0, 139, "grafit", r=4).T(rotm("y", 65), (x1 + 6, 0, z1 - 184))
    F.append(wiz)
    W.append(wiz.kopia())
    dl, sz, gr = T["serwis_centrali"]["filtr"]
    for s, kat, wys in ((ym - 200, 32, 170), (ym + 200, -32, dl - 40)):
        R = rotm("x", kat)
        zes = [pudlo(wys - dl, wys, -sz / 2, sz / 2, -gr / 2, gr / 2, "biel", r=2)]
        zes += [pudlo(wys - 1, wys + 3, -sz / 2, sz / 2, -gr / 2, gr / 2, "len", r=1), pudlo(wys + 2, wys + 26, -22, 22, -1, 1, "terakota", r=0)]
        for i in range(12):
            a = wys - 30 - 36 * i
            if a > 20:
                zes.append(pudlo(a - 4, a, -sz / 2 + 8, sz / 2 - 8, gr / 2 - 1, gr / 2 + 2, "len", r=0))
        F += [q.T(R, (x1, s, zf)) for q in zes]
    # wymiennik wysunięty do przodu, gniazdo w korpusie, pokrywa odstawiona pod ścianę
    dl, sz, wy = T["serwis_centrali"]["wymiennik"]
    zm = z0 + 330
    hx = lambda d=0: [(ym - sz / 2 + d, zm - wy / 4), (ym, zm - wy / 2 + d), (ym + sz / 2 - d, zm - wy / 4), (ym + sz / 2 - d, zm + wy / 4), (ym, zm + wy / 2 - d), (ym - sz / 2 + d, zm + wy / 4)]
    W.append(pudlo(x1 - 41, x1 - 38, y0 + 14, y1 - 14, z0 + 14, z1 - 194, "grafit", r=0))
    W.append(wyciag(hx(-6), x1 - 38, x1 - 36, "ekran", plaszcz="yz"))
    a = x1 + 40
    W.append(wyciag(hx(), a, a + dl, "len", plaszcz="yz"))
    for q in (a - 1, a + dl):
        W.append(wyciag(hx(-4), q, q + 8, "biel", plaszcz="yz"))
    for i in range(24):
        W.append(wyciag(hx(-1), a + 18 + 20 * i, a + 21 + 20 * i, "kaszmir", plaszcz="yz"))
    W.append(pudlo(a + dl + 8, a + dl + 12, ym - 18, ym + 18, zm - 150, zm + 150, "grafit", r=1))
    W.append(pudlo(5130, 5130 + 717, -10991, -10953, 4, 4 + z1 - 196 - z0, "biel", r=12))
    # osoba 170 cm: bryła poglądowa
    X, Y = x1 + 770, -11150
    kap = lambda pk, r: K.append(rura(pk, r, "akcent3", n=20, gladz=6))
    for s in (-1, 1):
        kap([(X + 20, Y + s * 95, 50), (X + 5, Y + s * 95, 480), (X + 20, Y + s * 85, 880)], [48] * 7 + [72] * 7)
        K.append(pudlo(X - 170, X + 70, Y + s * 95 - 45, Y + s * 95 + 45, 0, 75, "grafit", r=26))
        kap([(X + 10, Y + s * 205, 1375), (X - 40, Y + s * 235, 1110), (X - 270, Y + s * 118 + 20, 1075)], 40)
        K.append(toczony(0, 0, [(max(.5, 47 * math.sin(t * math.pi / 12)), -47 * math.cos(t * math.pi / 12)) for t in range(13)], "akcent3", n=20).T(None, (X - 290, Y + s * 112 + 20, 1075)))
    K.append(toczony(0, 0, [(.5, 830), (120, 840), (158, 900), (150, 1060), (182, 1300), (168, 1400), (70, 1450), (52, 1470), (50, 1510), (.5, 1511)], "akcent3", n=32).T([[.68, 0, 0], [0, 1.1, 0], [0, 0, 1]], (X + 15, Y, 0)))
    K.append(toczony(0, 0, [(max(.5, 84 * math.sin(t * math.pi / 16)), -112 * math.cos(t * math.pi / 16)) for t in range(17)], "akcent3", n=28).T(None, (X, Y, 1588)))
    return {"F": F, "W": W, "K": K}


if __name__ == "__main__":
    W = kontrole()
    for q in W:
        if not q[4] or "-v" in sys.argv:
            print("OK  " if q[4] else "BŁĄD", *q[:4])
    print(len(W), "kontroli, błędów", sum(not q[4] for q in W), "• moduły", zajetosc())
    sys.exit(any(not q[4] for q in W))
