# -*- coding: utf-8 -*-
"""Klimatyzacja domu: zyski ciepła, długości rur i kontrola kolizji. Dane: 01_Baza_Domu/instalacje/klimatyzacja.yaml."""
import json
import math
import re
from functools import lru_cache

from shapely.geometry import LineString, Point, box

import cad_instalacje_dom as C

PD = C.PD
D = C.Y("klimatyzacja.yaml")
Z, J, T, POS = D["jednostki_zewn"], D["jednostki"], D["trasy"], D["posadowienie"]
ZEWN = {v["dla"]: k for k, v in Z.items()}                  # W2 → AC-W2
POKOJE = {"W2": ["1.07"], "W3": ["1.09", "1.10", "1.11"], "W17": ["2.06"]}
SLONCE = {"S": 450, "W": 600, "E": 600, "N": 120}        # W/m² na pionową szybę w lipcu, założenie
G_SZYBY, ZALUZJA = .5, .15
CHLOD_PODLOGI = 20                                          # W/m², PW IS podaje 16–23


def obrys(k):
    """Rzut jednostki wewnętrznej od lica ściany."""
    (x, y), (w, g, _) = J[k]["xy"], J[k]["wym"]
    return box(x - w / 2, y - g, x + w / 2, y) if J[k]["kier"] == "S" else box(x - g, y - w / 2, x, y + w / 2)


def szyby(poms):
    """[(okno, strona, m² szyby)]; rama 110 mm z każdej strony. O9 liczone jako trapez."""
    out = []
    for kond in {int(p[0]) - 1 for p in poms}:
        for n, o in C.otwory(kond).items():
            if o.get("pom") in poms and o.get("typ") in ("okno", "przeszklenie"):
                x0, y0, x1, y1 = o["rect"]
                b = max(x1 - x0, y1 - y0) / 1000 - .22
                h = (sum(o["trapez"]) / 2 if "trapez" in o else o["z"][1] - o["z"][0]) / 1000 - .22
                out.append((n, o["strona"], b * h))
    return out


@lru_cache(None)
def zyski(k):
    """Zyski jawne w upalne popołudnie [W], szacunek do doboru. Zwraca wiersze i sumy z żaluzjami opuszczonymi oraz podniesionymi."""
    A = sum(PD.model(int(p[0]) - 1).pomieszczenia()[p].area for p in POKOJE[k]) / 1e6
    q = sum(a * SLONCE[s] * G_SZYBY for _, s, a in szyby(POKOJE[k]))
    w = {"W2": [("2 osoby", 150), ("telewizor i drobny sprzęt", 150), ("przegrody", 5 * A), ("powietrze wentylacyjne", 15)],
         "W3": [("5 osób", 375), ("gotowanie z okapem", 800), ("lodówka, TV, sprzęt", 350), ("światło", 100), ("przegrody", 5 * A), ("powietrze wentylacyjne", 40)],
         "W17": [("2 osoby ćwiczące", 400), ("bieżnia", 600), ("telewizor", 80), ("światło", 100), ("dach i ściany", 15 * A), ("okno dachowe O10d z roletą", 1.39 * .7 * 700 * G_SZYBY * .3), ("powietrze wentylacyjne", 15)]}[k]
    s = sum(v for _, v in w)
    podl = CHLOD_PODLOGI * A
    return dict(A=A, wiersze=w, slonce_zal=q * ZALUZJA, slonce=q, razem=s + q * ZALUZJA, bez_zal=s + q, podloga=podl)


def dlugosc(k):
    """Rura w jedną stronę [m]: bruzda, podłoga, elewacja, podejścia po 0,5 m przy jednostkach."""
    t = T[k]
    pion = abs(t["bruzda"]["z"][1] - t["bruzda"]["z"][0]) + (3060 - 2800 if "strop" in t else 0)
    el = D["elewacja"]
    return (pion + LineString(t["podloga"]).length + (el["x"] - t["podloga"][-1][0]) + el["z"][1] - el["z"][0] + 1000) / 1000


def dopelnienie(k):
    """Dodatkowy czynnik [g]: 20 g na każdy metr ponad 7,5 m."""
    lim = D["limity"]
    return max(0, lim["dopelnianie_g_m"] * (dlugosc(k) - lim["bez_dopelniania_m"]))


def poziom(p, lista=None, tryb=0):
    """Poziom dźwięku w punkcie p [m]: L = LwA − 11 + 6 (ściana i grunt) − 20 log r, suma energetyczna; bez ekranowania narożnikiem."""
    s = 0
    for k in lista or Z:
        x0, y0, x1, y1 = Z[k]["box"]
        r = math.dist(p, (x1 / 1000, (y0 + y1) / 2000, sum(Z[k]["z"]) / 2000))
        s += 10 ** ((Z[k]["LwA"] - tryb - 5 - 20 * math.log10(r)) / 10)
    return 10 * math.log10(s)


def halas():
    """Najgorszy punkt granicy wschodniej (1,5 m nad terenem) i okno pokoju 2.05: wszystkie na pełnej mocy oraz noc."""
    import sys
    sys.path.insert(0, str(PD.ROOT / "Srodowisko/narzedzia/ogrod"))
    import e6
    gr = [(e6.xE(y) / 1000, y / 1000, 1.5) for y in range(-20000, -10000, 100)]
    ok = (17.93, -9.485, 4.5)
    n = D["noc"]
    noc = (n["czynna"], n["tryb_nocny_dB"])
    return dict(r_granica=(gr[50][0] - 18.585), L_dzien=max(poziom(p) for p in gr), L_noc=max(poziom(p, *noc) for p in gr), L_noc_wszystkie=max(poziom(p) for p in gr), okno_dzien=poziom(ok), okno_noc=poziom(ok, *noc))


def kontrole_zewn():
    """Ustawienie jednostek zewnętrznych: odstępy producenta, lamele, okna, brak styku z domem."""
    out = []
    a = lambda n, ok, w: out.append((n, bool(ok), w))
    o, P = D["odstepy"], POS["plyta"]["box"]
    B = {k: box(*v["box"]) for k, v in Z.items()}
    tyl = min(v["box"][0] for v in Z.values()) - POS["lico"]
    a("Jednostki zewnętrzne: odstęp od elewacji", tyl >= o["tyl"], f"{tyl} mm, wymagane {o['tyl']}")
    ks = sorted(Z, key=lambda k: -Z[k]["box"][3])
    odst = [Z[u]["box"][1] - Z[v]["box"][3] for u, v in zip(ks, ks[1:])]
    x, y, d = POS["rura_spustowa"]
    rs = y - d - Z[ks[0]]["box"][3]
    a("Dojście do zaworów", min(odst + [rs]) >= o["bok_zawory"], f"{min(odst + [rs])} mm, wymagane {o['bok_zawory']}; od rury RS5 {rs} mm")
    lam = [q for q in PD.BUD["elewacja_lamele"]["pola"].values() if q["os"] == "y"]
    m = min(max(q["zakres"][0] - v["box"][3], v["box"][1] - q["zakres"][1]) for q in lam for v in Z.values())
    a("Jednostki poza lamelami", m >= 300, f"najbliżej {m} mm")
    okna = [v["rect"] for v in C.otwory(0).values() if v.get("strona") == "E"]
    m = min(max(q[1] - v["box"][3], v["box"][1] - q[3]) for q in okna for v in Z.values())
    a("Jednostki poza oknami parteru", m >= 1000, f"najbliżej {m} mm")
    a("Płyta bez styku z domem", P[0] - POS["lico"] >= POS["dylatacja_od_lica"], f"szczelina {P[0] - POS['lico']} mm ze żwirem")
    a("Jednostki w całości na płycie", all(box(*P).covers(g) for g in B.values()), f"płyta {P[2] - P[0]} × {P[3] - P[1]} mm")
    m = min(POS["lico"] + 500 - P[2], 999)
    a("Płyta mieści się w opasce 500 mm", m >= 0, f"zapas {m} mm")
    zej = {k: abs(T[k]["podloga"][-1][1] - Z[ZEWN[k]]["box"][3]) for k in J}
    a("Wiązka schodzi wprost do swojej jednostki", max(zej.values()) <= 100, f"najwyżej {max(zej.values())} mm od zaworów")
    a("Moc i zabezpieczenie", all(v["prad_max_A"] <= v["zabezpieczenie_A"] for v in Z.values()), ", ".join(f"{k} {v['prad_max_A']} A / {v['zabezpieczenie_A']} A" for k, v in Z.items()))
    h = halas()
    a("Hałas przy granicy, dzień, trzy na pełnej mocy", h["L_dzien"] <= 50, f"{h['L_dzien']:.1f} dB(A), dopuszczalne 50")
    a("Hałas przy granicy, noc, tylko sypialnia w trybie nocnym", h["L_noc"] <= 40, f"{h['L_noc']:.1f} dB(A), dopuszczalne 40")
    return out


def kontrole():
    out = []
    a = lambda n, ok, w: out.append((n, bool(ok), w))
    lim = D["limity"]
    L = {k: dlugosc(k) for k in J}
    a("Najdłuższa rura", max(L.values()) <= lim["jednostka_m"], ", ".join(f"{k} {v:.1f} m" for k, v in L.items()) + f"; najwyżej {lim['jednostka_m']} m, razem {sum(L.values()):.1f} m")
    dz = 3230 + J["W17"]["h"] - Z[ZEWN["W17"]]["z"][0]
    a("Różnica wysokości", dz <= lim["wysokosc_m"] * 1000, f"{dz / 1000:.1f} m z {lim['wysokosc_m']} m")
    for k in J:
        z = zyski(k)
        a(f"Moc {k} w upał, żaluzje opuszczone", J[k]["kW"] * 1000 >= z["razem"], f"{z['razem']:.0f} W, jednostka {J[k]['kW'] * 1000:.0f} W")
        a(f"Moc {k}, żaluzje podniesione", J[k]["kW"] * 1000 >= z["bez_zal"], f"{z['bez_zal']:.0f} W, jednostka {J[k]['kW'] * 1000:.0f} W")
    amin = ((max(v["R32_kg"] + dopelnienie(v["dla"]) / 1000 for v in Z.values())) / (2.5 * .307 ** 1.25 * 1.8)) ** 2        # PN-EN IEC 60335-2-40, jednostka ścienna h0 = 1,8 m
    pow_ = min(PD.model(j["kond"]).pomieszczenia()[j["pom"]].area for j in J.values()) / 1e6
    a("Najmniejszy pokój a ilość R32", pow_ >= amin, f"{pow_:.1f} m², potrzeba {amin:.1f} m²")
    sk = PD.BUD["dach"]
    x17 = J["W17"]["xy"][0] + 399
    luz = sk["kalenica_skrzydla"]["z"] - abs(x17 - sk["kalenica_skrzydla"]["x"]) * sk["spadek"] - sk["grubosc_pion"] - 3230 - J["W17"]["h"] - 149.5
    a("W17: do skosu dachu", luz >= 39, f"{luz:.0f} mm, wymagane 39")
    # jednostki wewnętrzne: meble wysokie, drzwi, sufit
    for k, j in J.items():
        g, wys = obrys(k), {}
        for n, m in C.meble(j["kond"]).items():
            if n in ("B01",):                              # szafa do +2780
                wys[n] = m.distance(g)
        if wys:
            a(f"{k}: odstęp od szafy", min(wys.values()) >= 40, f"{min(wys.values()):.0f} mm, wymagane 40")
        if j["kond"] == 0:
            a(f"{k}: do sufitu", 2800 - j["h"] - j["wym"][2] / 2 >= 39, f"{2800 - j['h'] - j['wym'][2] / 2:.0f} mm, wymagane 39")
    a("W2: nad drzwiami D-1.07", J["W2"]["h"] - 150 >= 2080 + 90, f"spód +{J['W2']['h'] - 150}, otwór drzwi +2080")
    # trasy w podłodze poddasza
    P = {k: LineString(t["podloga"]) for k, t in T.items()}
    b = D["rury"]["wiazka"]
    n = list(P)
    d = min(P[u].distance(P[v]) for i, u in enumerate(n) for v in n[i + 1:])
    a("Wiązki się nie krzyżują", d >= b, f"najmniej {d:.0f} mm między osiami")
    kan = [(k, q.buffer(66, cap_style=2, join_style=2)) for k, l in C.kanaly().items() for q in l]
    import warstwa_podlogi as WP                            # wszystkie przewody w ociepleniu: kanały, woda, CO, kable
    n = [q for q in WP.nalozenia() if any(v in J for v in q[1])]
    a("Skrzyżowania w ociepleniu podłogi", all(q[0] <= WP.EPS for q in n), f"najwięcej {max(q[0] for q in n)} mm: {' + '.join(max(n)[1])}, dostępne {WP.EPS}")
    otw = {k: Point(t["strop"]["xy"]).buffer(t["strop"]["d"] / 2) for k, t in T.items() if "strop" in t}
    zle = [f"{k} × {m}" for k, g in otw.items() for m, q in kan if q.intersects(g)]
    zle += [f"{k} × {m}" for k, g in otw.items() for m, v in PD.BUD["belki"].items() if box(*v["rect"]).distance(g) < 50]
    pt = json.loads((C.BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    zle += [f"{k} × {i}" for k, g in otw.items() for i, v in pt.items() if v[4] >= 2750 and g.distance(Point(v[2:4])) < 60]
    a("Otwory w stropie poza belkami, kanałami i puszkami", not zle, ", ".join(zle) or "2 otwory Ø100")
    # rury ogrzewania leżą wyżej, w jastrychu; przecina je tylko zejście W17 w ścianie SP07 i pion skroplin W2
    R1, R0 = PD.model(1).rury(), PD.model(0).rury()
    m = min(q.distance(Point(T["W17"]["podloga"][0])) for q in R1.values())
    a("Zejście W17 z dala od rur CO poddasza", m >= 60, f"{m:.0f} mm")
    x, y, _ = D["skropliny"]["W2"]["syfon"]
    m = min(q.distance(Point(x, y)) for q in R0.values())
    a("Skropliny W2 z dala od rur CO parteru", m >= 60, f"{m:.0f} mm")
    st = [v for v in PD.model(1).D["przejscia"] if "słup" in v[4] or "nadciąg" in v[4]]
    m = min(box(*v[:4]).distance(g) for v in st for g in P.values()) - b / 2
    a("Trasy poza słupami i nadciągiem", m >= 50, f"najmniej {m:.0f} mm")
    # ściany nośne tylko w zapisanych otworach
    prz = []
    for s, g in C.sciany(1):
        if s["klasa"] == "nosna":
            for k, q in P.items():
                c = q.intersection(g)
                if c.length > 1 and not any(c.distance(Point(o["xy"])) < 60 for o in D["otwory"].values()):
                    prz.append(k)
    a("Ściany nośne tylko w uzgadnianych otworach", not prz, ", ".join(prz) or "SP06 i PZ6")
    tr = [v for r in PD.BUD["trzpienie"]["pietro"].values() for v in (r if isinstance(r[0], list) else [r])]
    m = min(box(*v).distance(Point(o["xy"])) - o["d"] / 2 for v in tr for o in D["otwory"].values())
    m0 = min(o["z"] - o["d"] / 2 for o in D["otwory"].values())
    a("Otwory nad stropem", m0 >= 3000, f"najniższa krawędź +{m0:.0f}, wierzch stropu +3000")
    a("Otwory poza trzpieniami", m >= 50, f"najmniej {m:.0f} mm")
    zle = []
    for n_, o in D["otwory"].items():                        # przekrój wiązki i skroplin na osi ściany musi zmieścić się w otworze
        for k, g, b_ in [(k, P[k], 45) for k in P] + [("skropliny W17", LineString(D["skropliny"]["W17"]["pkt"]), 16)]:
            x = g.intersection(LineString([(o["xy"][0], o["xy"][1] - 200), (o["xy"][0], o["xy"][1] + 200)]))
            if not x.is_empty and abs(x.centroid.y - o["xy"][1]) + b_ > o["d"] / 2 + 1:
                zle.append(f"{k} w {n_}")
    a("Wiązki mieszczą się w otworach", not zle, ", ".join(zle) or f"{len(D['otwory'])} otwory")
    # skropliny
    s17 = D["skropliny"]["W17"]
    i = 100 * (s17["z"][0] - s17["z"][1]) / LineString(s17["pkt"]).length
    a("Spadek skroplin W17 w podłodze", i >= 1, f"{i:.1f} %, długość {LineString(s17['pkt']).length / 1000:.1f} m")
    g = LineString(s17["pkt"])
    m = g.distance(P["W17"].intersection(box(14600, -20000, 17730, 0))) - 45 - 16
    a("Skropliny W17 obok wiązki, bez krzyżowania", m >= 10, f"odstęp {m:.0f} mm")
    zc, zle = s17["z"], []
    for n_, q in kan:                                           # kanał ma 51 mm od stropu, spód rury skroplin musi być wyżej
        x = q.intersection(g)
        if x.length > 1:
            z_ = zc[0] - (zc[0] - zc[1]) * max(g.project(Point(c)) for h in getattr(x, "geoms", [x]) for c in h.coords) / g.length - 16
            zle += [f"{n_}: {z_:.0f}"] if z_ < 3051 else []
    a("Skropliny W17 nad kanałami", not zle, ", ".join(zle) or "spód rury nad +3051")
    out += kontrole_zewn()
    return [(n, ok, re.sub(r"(?<![-\d])(\d+)\.(\d)", r"\1,\2", w)) for n, ok, w in out]


def warunki():
    """Sprawdzenia, których geometria nie rozstrzyga: spełnione tylko przy podanym warunku."""
    h = {k: C.L2(v) for k, v in halas().items()}
    return [("Hałas nocą, trzy na pełnej mocy", f"{h['L_noc_wszystkie']} dB(A) przy granicy, dopuszczalne 40", "W3 i W17 blokada 22–6, W2 tryb nocny"),
            ("Hałas przy oknie pokoju 2.05", f"na zewnątrz w dzień {h['okno_dzien']}, nocą {h['okno_noc']} dB(A)", "pomiar po montażu"),
            ("Drgania w sypialni", "brak styku jednostek i płyty z domem", "rury w uchwytach z gumą, pętla przed ścianą")]


if __name__ == "__main__":
    for k in J:
        z = zyski(k)
        print(k, {a: round(v) for a, v in z.items() if a != "wiersze"}, "L", round(dlugosc(k), 1), [(n, s, round(a, 1)) for n, s, a in szyby(POKOJE[k])])
    print(halas())
    for q in kontrole():
        print("OK " if q[1] else "NIE", *q[::2], sep=" | ")
