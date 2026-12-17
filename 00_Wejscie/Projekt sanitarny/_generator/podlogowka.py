# -*- coding: utf-8 -*-
"""Dobór ogrzewania/chłodzenia płaszczyznowego wg PN-EN 1264-2 (metoda współczynników):
pętle, rozstawy, długości, przepływy, spadki ciśnienia, nastawy rozdzielaczy; uzupełnienie
łazienek ogrzewaniem ściennym (decyzja D11 — bez drabinek)."""
import csv
import json
import math
from pathlib import Path

from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union

GEN = Path(__file__).parent
OUTD = GEN.parent / "Obliczenia"

TV = 36.0            # temperatura zasilania przy θe = −22 °C (krzywa grzewcza PC)
SIG_MIN, SIG_MAX = 4.0, 8.0   # zakres schłodzenia do wyznaczenia przepływów (nastawialność przepływomierzy)
SIGMA_D = 5.0        # projektowe schłodzenie dla pomieszczenia miarodajnego
LMAX = 100.0         # maks. długość pętli 16×2 [m]
A_MAX = {0.10: 9.0, 0.15: 14.0, 0.20: 18.0, 0.25: 22.0}
PIPE_DI = 0.012      # PE-Xa 16×2
WALL_K = 6.5         # ogrzewanie ścienne w tynku, rura 14×2 co 10 cm [W/m²K]

# rozdzielacze (środek szafki, mm) i strefy (listwy LS) — zgodnie z elektryką rev2, zmiany opisane w wytycznych
MANIFOLD = {
    "CO01": dict(xy=(2400.0, -7120.0), floor=0, room="1.14", ls="LS01"),
    "CO02": dict(xy=(13540.0, -6750.0), floor=0, room="1.03", ls="LS02"),   # ściana wsch. pralni (zach. zajęta: pralka, szafy, RPral)
    "CO03": dict(xy=(9160.0, -12100.0), floor=1, room="2.07", ls="LS03"),
}
# pomieszczenie -> (rozdzielacz, strefa/termostat, rozstaw, chłodzenie)
ASSIGN = {
    "1.01": ("CO02", "TS01", 0.20, True),
    "1.03": ("CO02", "TS03", 0.15, False),
    "1.04": ("CO02", "TS04", 0.10, True),
    "1.05": ("CO02", "TS05", 0.10, False),
    "1.06": ("CO02", "TS06", 0.20, False),
    "1.07": ("CO02", "TS06", 0.15, True),
    "1.08": ("CO02", "TS07", 0.10, False),
    "1.09": ("CO02", "TS08", 0.15, True),
    "1.10": ("CO01", "TS09", 0.15, True),
    "1.11": ("CO01", "TS10", 0.15, True),
    "1.15": ("CO01", "TS17", 0.20, False),
    "2.01": ("CO03", "TS11", 0.20, True),
    "2.02": ("CO03", "TS12", 0.15, True),
    "2.03": ("CO03", "TS13", 0.10, False),
    "2.04": ("CO03", "TS14", 0.15, True),
    "2.05": ("CO03", "TS15", 0.15, True),
    "2.06": ("CO03", "TS16", 0.15, True),
    "2.07": ("CO03", "TS11", 0.20, False),
}
# bez pętli: 1.13 spiżarnia (chłodna), 1.14 maszynownia (zyski od urządzeń)
NO_LOOP = {"1.02": "komunikacja wewnętrzna (Φ = 17 W) — ogrzewana przez doprowadzenia pętli CO02 przechodzące w posadzce; TS02 bez strefy",
           "1.12": "śluza — wspólna pętla z wiatrołapem 1.01 (strefa TS01)",
           "1.13": "spiżarnia — pomieszczenie chłodne, bez pętli",
           "1.14": "maszynownia — zyski od PC, zasobnika i RACK, bez pętli"}
MERGE = {"1.01": ["1.12"]}   # pętle obejmujące kilka pomieszczeń tej samej strefy

# wyłączenia z ogrzewania podłogowego (zabudowa stała, przybory) — prostokąty x1,y1,x2,y2 [mm]
EXCL = {
    "1.03": [(11660, -7460, 12300, -4900)],                                   # pralka, suszarka, szafy gospodarcze
    "1.04": [(13900, -4800, 14480, -3700)],                                   # szafa wnękowa
    "1.05": [(16940, -9670, 17620, -9270), (16270, -8230, 17140, -7730)],    # WC, umywalka z szafką
    "1.08": [(11680, -10730, 12400, -10320), (12670, -11560, 13190, -11170)],
    "1.11": [(2440, -12940, 3280, -10240), (4110, -9630, 4740, -9000), (4555, -13000, 5567, -10788)],  # zabudowa, lodówka, wyspa
    "1.15": [],
    "2.03": [(10300, -5340, 11830, -4620), (9410, -5270, 9820, -4600), (7880, -6390, 8370, -5500), (7910, -8210, 9430, -7140)],  # wanna, WC, umywalka, sauna
}
# ogrzewanie ścienne łazienek: pomieszczenie -> (ściana, dostępna powierzchnia [m²], opis)
WALL = {
    "1.05": ("ściana wschodnia (zewnętrzna) obok okna i ściana płn. nad stelażem", 4.5),
    "1.08": ("ściana zachodnia (do 1.10)", 3.0),
    "2.03": ("ściana zachodnia przy umywalce i ściana płd. przy natrysku", 5.0),
}


def a_B(R):
    return (1 / 10.8 + 0.045 / 1.0) / (1 / 10.8 + 0.045 / 1.2 + R)


def a_T(R):
    pts = [(0.0, 1.23), (0.05, 1.188), (0.10, 1.156), (0.15, 1.134)]
    for (r0, a0), (r1, a1) in zip(pts[:-1], pts[1:]):
        if R <= r1:
            return a0 + (a1 - a0) * (R - r0) / (r1 - r0)
    return pts[-1][1]


def K_H(T, R):
    """Charakterystyka grzejnika podłogowego (PN-EN 1264-2, rura 16×2, otulina jastrychu 45 mm, λ_E = 1,2)."""
    mT = 1 - T / 0.075
    mD = 250 * (0.016 - 0.020)
    return 6.7 * a_B(R) * a_T(R) ** mT * 1.04 ** mD


def dth(tv, tr, ti):
    if tr <= ti + 0.05:
        return 0.0
    return (tv - tr) / math.log((tv - ti) / (tr - ti))


def solve_tr(tv, ti, dth_req):
    """θR dla zadanej logarytmicznej różnicy temperatur (bisekcja)."""
    if dth_req >= (tv - ti) * 0.999:
        return None
    lo, hi = ti + 0.01, tv - 0.01
    for _ in range(60):
        mid = (lo + hi) / 2
        if dth(tv, mid, ti) > dth_req:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2


def dp_pipe(q_lh, L, di=PIPE_DI, t=30.0):
    """Spadek ciśnienia w rurze [Pa] (Darcy–Weisbach, Blasius/laminar)."""
    if q_lh <= 0:
        return 0.0
    nu = 0.80e-6 if t < 35 else 0.70e-6
    v = q_lh / 3600 / 1000 / (math.pi * di ** 2 / 4)
    Re = v * di / nu
    lam = 64 / Re if Re < 2300 else 0.3164 / Re ** 0.25
    return lam * L / di * 995 * v ** 2 / 2


def split_poly(poly, n):
    """Podział na n części o równej powierzchni; kierunek cięć wybierany tak, by części były spójne
    (pętla nie może przechodzić nad podciągiem ani przez inne pomieszczenie)."""
    if n <= 1:
        return [poly]
    x1, y1, x2, y2 = poly.bounds
    pref = (x2 - x1) >= (y2 - y1)
    best = None
    for horiz in (pref, not pref):
        parts = _split(poly, n, horiz)
        bad = sum(1 for p in parts if p.geom_type != "Polygon" and
                  sum(1 for g in p.geoms if g.area > 2e5) > 1)
        if best is None or bad < best[0]:
            best = (bad, parts)
        if bad == 0:
            break
    return best[1]


def _split(poly, n, horiz):
    x1, y1, x2, y2 = poly.bounds
    parts = []
    rest = poly
    total = poly.area
    for k in range(n - 1):
        target = total / n
        rx1, ry1, rx2, ry2 = rest.bounds
        lo, hi = (rx1, rx2) if horiz else (ry1, ry2)
        for _ in range(50):
            mid = (lo + hi) / 2
            cut = box(rx1 - 1, ry1 - 1, mid, ry2 + 1) if horiz else box(rx1 - 1, ry1 - 1, rx2 + 1, mid)
            a = rest.intersection(cut).area
            if horiz:
                lo, hi = (mid, hi) if a < target else (lo, mid)
            else:
                lo, hi = (mid, hi) if a < target else (lo, mid)
        cut = box(rx1 - 1, ry1 - 1, mid, ry2 + 1) if horiz else box(rx1 - 1, ry1 - 1, rx2 + 1, mid)
        parts.append(rest.intersection(cut))
        rest = rest.difference(cut)
    parts.append(rest)
    # części od strony najbliższej rozdzielacza numerowane później (kolejność nadawana w design)
    return [p.buffer(0) for p in parts]


def feed_len(mxy, poly):
    p = poly.exterior if isinstance(poly, Polygon) else unary_union([g.exterior for g in poly.geoms])
    from shapely.ops import nearest_points
    a, b = nearest_points(Point(mxy), p)
    return (abs(a.x - b.x) + abs(a.y - b.y)) / 1000.0 * 1.10 + 1.0


def design():
    ozc = json.loads((GEN / "ozc.json").read_text(encoding="utf-8"))
    loops, rooms_out = [], {}
    for name in sorted(ASSIGN):
        r = ozc[name]
        man, zone, T, cool = ASSIGN[name]
        M = MANIFOLD[man]
        poly = Polygon(r["poly"])
        PHI = r["PHI"]
        for mname in MERGE.get(name, []):
            poly = poly.union(Polygon(ozc[mname]["poly"]).buffer(60, join_style=2)).buffer(-60, join_style=2)
            PHI += ozc[mname]["PHI"]
        if name == "2.01":
            poly = poly.difference(box(5722, -9578, 9882, -8578))
        heat = poly.buffer(-100, join_style=2)
        if r["floor"] == 1:   # podciągi wystające ponad płytę — bez rur nad nimi
            import base as _B
            for _o, bx1, by1, bx2, by2, typ in _B.BEAMS:
                if typ == "góra":
                    heat = heat.difference(box(bx1, by1, bx2, by2).buffer(100, join_style=2))
        for ex in EXCL.get(name, []):
            heat = heat.difference(box(*ex).buffer(50, join_style=2))
        heat = heat.buffer(0)
        A = heat.area / 1e6
        ti = r["ti"]
        Rl = r["R_lb"]
        K = K_H(T, Rl)
        q_need = PHI / A
        dth_need = q_need / K
        tr = solve_tr(TV, ti, dth_need)
        wall = None
        if tr is None or (TV - tr) < 2.0:
            # moc podłogi niewystarczająca: podłoga pracuje z σ = 5 K, resztę pokrywa ściana
            tr_f = TV - SIGMA_D
            q_floor = K * dth(TV, tr_f, ti)
            deficit = PHI - q_floor * A
            if name in WALL:
                wq = WALL_K * dth(TV, tr_f, ti)
                aw = min(WALL[name][1], deficit / wq)
                wall = dict(desc=WALL[name][0], A=round(aw, 2), q=round(wq, 1), Q=round(aw * wq),
                            deficit=round(max(0.0, deficit - aw * wq)))
            tr = tr_f
            Q_floor = q_floor * A
        else:
            Q_floor = PHI
        sigma = TV - tr
        sig_f = min(SIG_MAX, max(SIG_MIN, sigma))        # schłodzenie do przepływów
        # liczba pętli
        n = max(1, math.ceil(A / A_MAX[T]))
        while True:
            parts = split_poly(heat, n)
            lens = []
            for p in parts:
                Lf = feed_len(M["xy"], p)
                lens.append((p.area / 1e6 / T + 2 * Lf, Lf))
            if max(l for l, _ in lens) <= LMAX or n > 8:
                break
            n += 1
        # numeracja od najdalszej części
        order = sorted(range(len(parts)), key=lambda i: -lens[i][1])
        tf = (TV + tr) / 2 - ti
        room_loops = []
        for i in order:
            p = parts[i]
            Ai = p.area / 1e6
            Li, Lf = lens[i]
            Qi = Q_floor * Ai / A
            m = Qi * 1.08 / (1.163 * sig_f)            # +8 % na straty w dół i przez doprowadzenia
            geoms = [p] if isinstance(p, Polygon) else list(p.geoms)
            lp = dict(room=name + ("+" + "+".join(MERGE[name]) if name in MERGE else ""), man=man, zone=zone, T=T,
                      A=round(Ai, 2), L=round(Li, 1), Lf=round(Lf, 1),
                      Q=round(Qi), flow=round(m, 1), sigma=round(sig_f, 1), tr=round(TV - sig_f, 1), cool=cool,
                      polys=[[[round(x, 1), round(y, 1)] for x, y in g.exterior.coords] for g in geoms if g.area > 2e5],
                      kind="podłoga")
            lp["dp"] = round(dp_pipe(m, Li) / 1000.0, 2)
            room_loops.append(lp)
        if wall:
            m = wall["Q"] / (1.163 * SIGMA_D)
            Lw = wall["A"] / 0.10 + 2 * feed_len(M["xy"], heat)
            room_loops.append(dict(room=name, man=man, zone=zone, T=0.10, A=wall["A"], L=round(Lw, 1), Lf=0.0, Q=wall["Q"],
                                   flow=round(m, 1), sigma=SIGMA_D, tr=TV - SIGMA_D, cool=False, polys=[], kind="ściana",
                                   dp=round(dp_pipe(m, Lw, di=0.010) / 1000.0, 2)))
        # moc chłodnicza (θV,c = 18 °C, θR,c = 21 °C, θi = 26 °C)
        qc = 0.75 * K * dth(18.0, 21.0, 26.0) if False else 0.75 * K * (3.0 / math.log(8.0 / 5.0))
        rooms_out[name] = dict(A_heat=round(A, 2), q_need=round(q_need, 1), K=round(K, 2), T=T, sigma=round(sig_f, 1),
                               tr=round(tr, 1), n=len(room_loops), PHI=PHI, Q_floor=round(Q_floor), wall=wall,
                               q_cool=round(qc, 1) if cool else 0.0, Q_cool=round(qc * A) if cool else 0,
                               t_floor=round(ti + (min(q_need, K * dth(TV, tr, ti)) / 8.92) ** (1 / 1.1), 1), zone=zone, man=man)
        loops += room_loops
    # numeracja pętli na rozdzielaczach
    for man in MANIFOLD:
        ls = [l for l in loops if l["man"] == man]
        ls.sort(key=lambda l: (l["room"], l["kind"] != "podłoga"))
        for k, l in enumerate(ls, 1):
            l["id"] = f"{man}.{k:02d}"
        dpmax = max(l["dp"] for l in ls)
        for l in ls:
            l["dp_valve"] = round(dpmax - l["dp"] + 3.0, 2)          # nastawa: wyrównanie do pętli miarodajnej + 3 kPa
            l["l_min"] = round(l["flow"] / 60.0, 2)                   # nastawa przepływomierza [l/min]
    return loops, rooms_out


def main():
    loops, rooms_out = design()
    (GEN / "podlogowka.json").write_text(json.dumps(dict(loops=loops, rooms=rooms_out, manifolds=MANIFOLD, tv=TV),
                                                    ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUTD / "Petle_ogrzewania.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Pętla", "Pom.", "Rodzaj", "Strefa", "Rozstaw [cm]", "A [m²]", "L [m]", "Doprow. [m]", "Q [W]",
                    "Przepływ [l/h]", "Nastawa [l/min]", "σ [K]", "Δp pętli [kPa]", "Chłodzenie"])
        for l in sorted(loops, key=lambda x: x["id"]):
            w.writerow([l["id"], l["room"], l["kind"], l["zone"], int(l["T"] * 100), str(l["A"]).replace(".", ","),
                        str(l["L"]).replace(".", ","), str(l["Lf"]).replace(".", ","), l["Q"], str(l["flow"]).replace(".", ","),
                        str(l["l_min"]).replace(".", ","), str(l["sigma"]).replace(".", ","), str(l["dp"]).replace(".", ","),
                        "tak" if l["cool"] else "nie"])
    for man in MANIFOLD:
        ls = [l for l in loops if l["man"] == man]
        print(f"=== {man}: {len(ls)} pętli, Q={sum(l['Q'] for l in ls)} W, przepływ {sum(l['flow'] for l in ls):.0f} l/h, Δp max {max(l['dp'] for l in ls):.1f} kPa")
        for l in sorted(ls, key=lambda x: x["id"]):
            print(f"  {l['id']} {l['room']} {l['kind'][:3]} {l['zone']} T={l['T']:.2f} A={l['A']:5.2f} L={l['L']:5.1f} (dopr {l['Lf']:4.1f}) Q={l['Q']:4d} m={l['flow']:5.1f} l/h σ={l['sigma']:4.1f} Δp={l['dp']:5.2f}")
    print()
    for k, v in sorted(rooms_out.items()):
        print(k, v)


if __name__ == "__main__":
    main()
