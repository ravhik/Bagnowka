# -*- coding: utf-8 -*-
"""Kontrola przejść instalacji z projektem konstrukcji (P-272…P-276): rury pod posadzką, otwory w stropie, dach, nośność stropu.
Rzędne i zbrojenie z PW K: K-1 (rzut fundamentów), K-5…K-9 (ławy −1,80/−1,40, wieniec WF −0,54/−0,29), K-20 i K-21 (strop, #12 co 24), K-22 (schody), K-4 (krokwie).
To obliczenie sprawdzające, nie zastępuje projektu konstruktora. Uruchomienie: kontrola_konstrukcji.py"""
import math
import sys

from shapely.geometry import LineString, Point, box

import cad_otwory as O

C = O.C
LAWA, WF_D, WF_G = -1400, -540, -290
DNO_WYLOT = -1300                                 # dno rury Ø160 w ścianie osi C; tuleja DN200 kończy się 80 mm nad ławą
SPAD = {40: .025, 50: .025, 110: .02, 160: .015}
SCHODY = box(9752, -9578, 9902, -8559)            # ściana pod pierwszym stopniem do −1,10 (K-22)
SCHODY_D = -1100
KROKWIE = [round((x - 220.7) * 35.278) for x in (313.25, 338.85, 364.35, 389.85, 415.35)]   # osie K-1 z wektorów K-4, zachodnia część dachu
KROKWIE_K4 = [2434, 3266, 4168, 5070, 5967, 6868, 7766, 8668, 9570, 10467, 11115, 11760, 12664, 13566, 14463, 15365, 16262, 17164, 17820]   # wszystkie osie K-1 z wektorów K-4; odstępy 83, 8 × 90, 65, 65, 6 × 90, 66
AS, FYD, FCD, D = 471, 435, 17.9, 0.163           # #12 co 24 cm [mm²/m], B500SP, C25/30, wysokość użyteczna drugiego kierunku [m]


KROKWIE2_K4 = [-9815, -10615, -11415, -11917, -12420, -12925, -13725, -14203, -14684, -15484, -16284, -17084, -17480]   # osie K-2, K-4


def mury():
    return [(s["opis"], g) for s, g in C.sciany(0) if s.get("klasa") in ("nosna", "zewn")]


def siec():
    """{id: (dn, linia, dno na początku, dno na końcu)}; dno liczone od wylotu w górę sieci."""
    R = {q["id"]: (int(q["dn"][1:]), LineString(q["pkt"])) for q in C.trasy()["rury"] if q["w"] == "S-KAN"}
    dno = {}
    dn, g = R["KA-ZB"]
    p = g.intersection(box(-1e5, -4900, 1e5, -4660)).centroid
    dno["KA-ZB"] = (DNO_WYLOT + g.project(p) * SPAD[dn], DNO_WYLOT - (g.length - g.project(p)) * SPAD[dn])

    def w(k, p):                                  # dno rury k w punkcie p
        return dno[k][0] - R[k][1].project(p) * SPAD[R[k][0]]
    while len(dno) < len(R):
        n = len(dno)
        for k, (dn, g) in R.items():
            if k in dno:
                continue
            e = Point(g.coords[-1])
            m = min(dno, key=lambda q: R[q][1].distance(e))
            if R[m][1].distance(e) < 5:
                z = w(m, e)
                dno[k] = (z + g.length * SPAD[dn], z)
        if len(dno) == n:
            raise ValueError("rura bez połączenia: " + ", ".join(set(R) - set(dno)))
    return {k: (R[k][0], R[k][1], *dno[k]) for k in R}


def rury():
    """(wiersze [rura, Ø, miejsce, x, y, dno, wierzch, ocena], błędy)"""
    out, bl = [], []
    S = siec()
    lin = [(k, dn, g, (lambda s, a=a, dn=dn: a - s * SPAD[dn])) for k, (dn, g, a, b) in S.items()]
    k = O.INS["kanaly"]["KOMINEK"]
    zk = k["pkt"][0][2] - k["d"] / 2
    lin.append(("powietrze kominka", k["d"], LineString([q[:2] for q in k["pkt"]][:-1]), lambda s: zk))
    for n, dn, g, z in lin:
        b = g.buffer(dn / 2)
        for t, q in O.trzpienie().items():
            if b.distance(q) < 50:
                bl.append(f"{n} przy trzpieniu {t}: {b.distance(q):.0f} mm")
        for op, q in mury():
            i = g.intersection(q)
            if i.length < 1:
                if b.intersects(q) and b.intersection(q).area > 2 * dn * 60:
                    bl.append(f"{n} biegnie wzdłuż muru {op}")
                continue
            for h in getattr(i, "geoms", [i]):
                c = h.interpolate(.5, normalized=True)
                d = z(g.project(c))
                w = d + dn
                if h.length > 400:
                    bl.append(f"{n} biegnie w murze {op} na {h.length:.0f} mm")
                poczatek = h.distance(Point(g.coords[0])) < 1
                if d - 20 < LAWA:
                    oc = "BŁĄD: wchodzi w ławę"
                elif w <= WF_D:
                    oc = "ściana z bloczków, tuleja DN%d" % (dn + 40 if dn < 160 else 200)
                elif d >= WF_G:
                    oc = "nad wieńcem, otwór Ø%d w pierwszej warstwie muru" % (dn + 40)
                else:
                    oc = "BŁĄD: przecina wieniec"
                if poczatek:
                    oc += "; zejście z przyboru poza murem"
                if "BŁĄD" in oc:
                    bl.append(f"{n} × {op}: {oc}")
                out.append((n, f"Ø{dn}", op, round(c.x), round(c.y), round(d), round(w), oc))
        i = g.intersection(SCHODY.buffer(dn / 2 + 20))
        if i.length and z(g.project(i.centroid)) + dn > SCHODY_D - 20:
            bl.append(f"{n} pod ścianą schodów")
        for f, q in {**{a: box(*v) for a, v in O.BUD["fundamenty"]["stopy"].items()}}.items():
            i = g.intersection(q)
            if i.length and z(g.project(i.centroid)) - 20 < LAWA:
                bl.append(f"{n} w stopie {f}")
    return out, bl


def strop():
    """[(nr, co, wymiar, x, y, pręty x, pręty y, podpora mm, dyspozycja)] dla siatki #12 co 24 w obu kierunkach."""
    B = {**O.belki(), **{o: g for o, g in mury()}}
    out = []
    for nr, co, wym, x, y, g, gd, _ in O.otwory():
        if gd != "strop":
            continue
        x0, y0, x1, y1 = g.bounds
        a, b = x1 - x0, y1 - y0
        nx, ny = math.ceil((b + 50) / 240) if b > 180 else 0, math.ceil((a + 50) / 240) if a > 180 else 0
        k, p = min(((k, q.distance(g)) for k, q in B.items()), key=lambda t: t[1])
        if nr == "S7":
            d = "Otwór jest w PW K (K-20, K-21) razem z dozbrojeniem"
        elif not nx and not ny:
            d = "Pręty rozsunąć, nie przecinać. Bez dozbrojenia"
        else:
            m = max(1, math.ceil(max(nx, ny) / 2))
            d = f"Przy każdej krawędzi {max(2, m)}#12 dołem i górą, 60 cm poza otwór, i 1#12 ukośnie w narożach"
        out.append((nr, co, wym.replace("*", ""), x, y, nx, ny, round(p), d))
    return out


def nosnosc():
    """Siłownia 2.06 i otwór zsypu. Górne oszacowania: płyta wolnopodparta, bez współpracy sąsiednich przęseł."""
    x = AS * FYD / (0.8 * FCD * 1e6) * 1e0
    mrd = AS * FYD * (D - 0.4 * x) / 1000
    q = 1.35 * 7.65 + 1.5 * 3.20
    lx, ly = 3.88, 4.20                            # pole 2.06 między Poz-0.1 i osią H oraz osiami 4 i 5, w świetle
    m1 = 0.045 * q * lx ** 2
    p = 6.5 * 1.5 * 1.5                            # 650 kg, współczynnik obciążenia 1,5 i dynamiczny 1,5
    m2 = p / 4 * .9                                # siła skupiona w środku płyty dwukierunkowej
    m3 = q * 3.42 ** 2 / 8                         # pralnia, pasmo jednokierunkowe między osiami C i E
    return dict(MRd=mrd, q=q, sil_m=m1 + m2, sil=(m1 + m2) / mrd, zsyp_m=m3, zsyp=m3 / mrd)


def dach():
    out = []
    for n, x, d in (("wyrzut Ø250", C.Y("strych_techniczny.yaml")["kanaly"]["EHA"]["pkt"][-1][0], 250),):       # okap bez kanału (P-324)
        l = max(k for k in KROKWIE if k < x)
        r = min(k for k in KROKWIE if k > x)
        out.append((n, x, l, r, round(min(x - d / 2 - l - 40, r - 40 - x - d / 2))))
    return out


def wywiewka():
    """P-317: [(co, wartość, od, do)] dla wywiewki KS1. WT 2002 § 125: wylot ponad oknami bliższymi niż 4 m; praktyka: 0,5–1,0 m nad dachem stromym."""
    B, w = O.BUD, []
    v, d = B["instalacje"]["piony"]["KS1"]["wywiewka"], B["dach"]
    zd = lambda y: d["kalenica_gl"]["z"] - d["spadek"] * abs(y - d["kalenica_gl"]["y"])
    x, y, z = v["pkt"][-1]
    r = v["d"] / 2
    w.append(("wylot nad połacią", round(z - zd(y)), 500, 1000))
    for k, o in B["okna_dachowe"].items():
        a, b, c, e = o["rect"]
        if o["polac"] == "DN" and math.hypot(max(a - x, 0, x - c), max(b - y, 0, y - e)) < 4000:
            w.append((f"wylot nad górą okna {k}", round(z - zd(b)), 0, 9999))
    sk = v["pkt"][1:3]
    w.append(("odstęp od krokwi K-1 i jętek 2 × 5", round(min(abs(x - k) for k in KROKWIE_K4 for x in (sk[0][0], sk[1][0])) - 90 - r), 20, 9999))
    for p in sk:
        gl = (zd(p[1]) - p[2]) * math.cos(math.radians(30))          # oś pod licem pokrycia, prostopadle
        w.append((f"wełna nad rurą przy y {p[1]}", round(gl - r - d["pokrycie_pion"] * math.cos(math.radians(30))), 150, 9999))
        w.append((f"rura nad płytą i rusztem CD przy y {p[1]}", round(d["grubosc_pion"] * math.cos(math.radians(30)) - 39.5 - gl - r), 0, 9999))
    import technika_t2 as T2
    q = [(a, b, c - T2.P0) for a, b, c in v["pkt"]]
    m = min((min(math.dist(s, t) for s in T2.probki(q, 60) for t in T2.probki(pk, 60)) - r - rr, k) for k, (pk, rr) in T2.wszystkie().items())
    w.append((f"odstęp od kanału {m[1]}", round(m[0]), 50, 99999))
    sp = B["sciany"]["SP03"]["rdzen"][0]
    w.append(("odstęp od ściany SP03", round(sp[0] - sk[1][0] - r), 20, 9999))
    return w


def jetki():
    """Podest skrzynki NG i kanały 60 kg oraz osoba 100 kg na jednej parze jętek 2 × 50 × 180, C24, rozpiętość 4,6 m. Zwraca wykorzystanie zginania."""
    m = 1.5 * (0.6 + 1.0) * 4.6 / 4
    return m * 1e6 / (2 * 50 * 180 ** 2 / 6) / (24 * 0.8 / 1.3)


def zasilanie_rpral():
    """(In zabezpieczenia w RG, największe In za nim, 0,8·Iz kabla C020). Iz wg PN-HD 60364-5-52, B2, Cu, 3 żyły obciążone."""
    k, o = C.rev2()
    n = lambda q: int("".join(ch for ch in o[q]["Zabezp."].split()[-2 if "3P" in o[q]["Zabezp."] else -1] if ch.isdigit()))
    return n("RG-Q33"), max(n(q) for q in o if q.startswith("RPral-Q")), 0.8 * {"YDY 5×6": 34, "YDY 5×10": 46}[k["C020"]["Typ"]]


def powietrze():
    """Szacunek oporu najdłuższej drogi rekuperacji [Pa] bez centrali. Tarcie λ 0,02 (rury) i 0,035 (kanał Flat 51), kolana ζ 0,3, elementy końcowe z założenia."""
    def rura(q, d, L, kol, lam=.02, z=.3):
        v = q / 3600 / (math.pi * d * d / 4)
        return 0.6 * v * v * (lam * L / d + z * kol)

    def plaski(q, L, kol):
        a, dh = .051 * .138, 2 * .051 * .138 / .189
        v = q / 3600 / a
        return 0.6 * v * v * (.035 * L / dh + .9 * kol)
    dl = lambda k: sum(math.dist(a, b) for a, b in zip(T[k]["pkt"], T[k]["pkt"][1:])) / 1000
    T = C.Y("strych_techniczny.yaml")["kanaly"]
    f = lambda k: rura(T[k]["q"], T[k]["d"] / 1000, dl(k), len(T[k]["pkt"]) - 2)
    naw = 15 + f("ODA") + f("SUP") + 15 + 20 + plaski(30, 18.3, 10)          # czerpnia 15, skrzynka 15, zawór 20
    wyw = 20 + plaski(30, 18.3, 10) + 15 + f("ETA") + f("EHA") + 20          # dachówka wyrzutu 20
    return round(naw), round(wyw)


def krokwie_k4():
    """P-318: osie krokwi w modelu domu = osie z wektorów K-4 (±5 mm)."""
    import technika_t2 as T2
    m = T2.BUD["dach"]["krokwie"]
    return [f"krokwie {k}: osie różne od K-4" for k, a, w in (("K-1", "x", KROKWIE_K4), ("K-2", "y", KROKWIE2_K4)) if sorted(m[k][a]) != sorted(w)]


def bledy():
    b = rury()[1] + krokwie_k4()
    i, j, iz = zasilanie_rpral()
    if not j < i <= iz:
        b.append(f"zasilanie RPral: {i} A, największe za nim {j} A, dopuszczalne {iz:.0f} A")
    if jetki() > .6:
        b.append(f"jętki {jetki():.2f}")
    n = nosnosc()
    b += [f"{k} {n[k]:.2f}" for k in ("sil", "zsyp") if n[k] > .85]
    b += [f"KS1, {n}: {q}" for n, q, a, c in wywiewka() if not a <= q <= c]
    b += [f"{q[0]} przy krokwi" for q in dach() if q[4] < 50]
    return b


if __name__ == "__main__":
    for q in rury()[0]:
        print(*q, sep=" | ")
    for q in strop():
        print(*q, sep=" | ")
    print({k: round(v, 2) for k, v in nosnosc().items()}, dach())
    print("wywiewka KS1", wywiewka())
    print("jętki", round(jetki(), 2), "RPral", zasilanie_rpral(), "powietrze Pa", powietrze())
    print({k: (round(v[2]), round(v[3])) for k, v in siec().items()})
    b = bledy()
    print("BŁĘDY:", b or "brak")
    sys.exit(bool(b))
