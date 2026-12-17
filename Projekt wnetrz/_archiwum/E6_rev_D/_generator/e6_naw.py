# -*- coding: utf-8 -*-
"""E6 — nawadnianie: 8 sekcji, zraszacze z dyszami rotacyjnymi (wartości katalogowe Hunter MP Rotator przy 2,8 bar / 40 psi,
karta HUN-58-0014), symulacja opadu na siatce 0,2 m (równomierność CU, DU), hydraulika i czas pracy. Układ osi 1/A [mm]."""
import math

import numpy as np
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union
from shapely.prepared import prep

import e6 as G

GPM = 0.2271            # m³/h na 1 gpm
FT = 0.3048
# model: zakres promienia [m], promień nominalny przy 2,8 bar [m], przepływ [gpm] dla łuków 90/180/210/270/360
MP = {"MP1000": ((2.44, 4.57), 14 * FT, {90: .21, 180: .42, 210: .49, 270: .63, 360: .84}),
      "MP2000": ((3.96, 6.40), 19 * FT, {90: .43, 180: .77, 210: .86, 270: 1.10, 360: 1.48}),
      "MP3000": ((6.71, 9.14), 30 * FT, {90: .86, 180: 1.82, 210: 2.12, 270: 2.73, 360: 3.64})}


def flow(model, arc, R):
    """Przepływ [m³/h]; po zmniejszeniu promienia opad zostaje ten sam, więc q ~ R² (dysze o stałym opadzie)."""
    (rmin, rmax), rn, q = MP[model]
    g = np.interp(arc, list(q), list(q.values()))
    return float(g) * GPM * (R / rn) ** 2


def H(sec, x, y, face, arc, R, model=None):
    """Zraszacz: sekcja, położenie [mm], azymut środka łuku [°, 0 = wschód], łuk [°], promień [m]."""
    if model is None:
        model = "MP1000" if R <= 4.4 else ("MP2000" if R <= 6.4 else "MP3000")
    return dict(sec=sec, xy=(float(x), float(y)), face=face, arc=arc, R=R, model=model)


def build():
    hs = []
    xw = lambda y: G.xW(y) + 1550 + 60            # krawędź rabaty zach.
    xe = lambda y: G.xE(y) - 1650 - 60            # krawędź rabaty wsch.
    E_, N_, W_, S_ = 0, 90, 180, 270
    # --- S1: pas zachodni 2,45 m (dwa rzędy) + trawnik przed placem zabaw
    n = 8
    ys = [320 - i * 2640 for i in range(n)]
    for i, y in enumerate(ys):
        a, fw, fe = (90, -45, 225) if i == 0 else (180, E_, W_)
        hs += [H("S1", xw(y), y, fw, a, 2.6), H("S1", -1480, y, fe, a, 2.7)]
    hs += [H("S1", xw(-21400), -21400, E_, 180, 2.5), H("S1", xw(-23340), -23340, 45, 90, 5.1),
           H("S1", -1480, -19460, 270, 180, 2.5), H("S1", 800, -23340, N_, 180, 4.2), H("S1", 1800, -19460, S_, 180, 4.1)]
    # --- S2: trawnik główny przed tarasem (położenia i promienie po optymalizacji z zakazem wody na tarasie i za ogrodzeniem)
    hs += [H("S2", 4560, -23340, 45, 270, 3.5), H("S2", 5900, -19460, S_, 180, 4.2), H("S2", 10200, -19460, S_, 180, 6.4),
           H("S2", 10000, -25100, 0, 360, 5.8), H("S2", 4560, -26800, E_, 180, 5.5), H("S2", 4560, -29340, 45, 90, 2.5),
           H("S2", 7660, -30700, 45, 90, 2.5), H("S2", 9600, -30700, N_, 180, 5.6), H("S2", 15140, -30700, 135, 90, 4.4),
           H("S2", 15140, -26400, 135, 270, 5.9)]
    # --- S3: trawnik płd.-wsch. + pas wschodni + trawnik frontowy
    hs += [H("S3", 15900, -19460, S_, 180, 6.2), H("S3", 18250, -19460, -50, 260, 4.2),
           H("S3", xe(-26400), -26400, 135, 90, 2.5), H("S3", xe(-22800), -22800, W_, 180, 3.3), H("S3", 17900, -26400, N_, 180, 4.6)]
    for i, y in enumerate([-17500, -14650, -11800, -8950, -6100, -3250]):
        hs += [H("S3", xe(y), y, W_, 180, 2.5), H("S3", 18760, y, E_, 180, 2.7)]
    hs += [H("S3", 12660, 5340, -45, 90, 8.2), H("S3", 12660, -2770, 45, 90, 8.2), H("S3", xe(5000), 5340, 225, 90, 8.2), H("S3", xe(-2770), -2770, 135, 90, 8.2)]
    cnt = {}
    for h in hs:
        cnt[h["sec"]] = cnt.get(h["sec"], 0) + 1
        h["id"] = f"{h['sec'][1]}.{cnt[h['sec']]:02d}"
        h["q"] = flow(h["model"], h["arc"], h["R"])
    return hs


def sector(h, n=24):
    x, y = h["xy"]
    R = h["R"] * 1000
    if h["arc"] >= 359:
        return Point(x, y).buffer(R, 32)
    a0 = math.radians(h["face"] - h["arc"] / 2)
    a = [a0 + math.radians(h["arc"]) * i / n for i in range(n + 1)]
    return Polygon([(x, y)] + [(x + R * math.cos(t), y + R * math.sin(t)) for t in a])


def allowed(h):
    """Zakaz: woda za ogrodzeniem (granica − 0,10 m) i na tarasie (tolerancja 0,30 m od krawędzi) oraz na ścianach domu."""
    g = sector(h)
    return (g.difference(G.PLOT.buffer(-100)).area < 2e4 and g.intersection(G.TERR.buffer(-300, join_style=2)).area < 1e4
            and g.intersection(G.BLD.buffer(50)).area < 1e4)


ZONES = {  # strefy oceny równomierności
    "pas zachodni przy garażu": box(-6000, -19400, 0, 1000), "trawnik przed placem zabaw": box(-6000, -23500, 4500, -19400),
    "trawnik główny przed tarasem": box(4500, -33000, 15200, -19400), "trawnik płd.-wsch.": box(15200, -26500, 23000, -19400),
    "pas wschodni": box(18200, -19400, 23000, -2840), "trawnik frontowy": box(12000, -2840, 23000, 7000)}


def simulate(hs, step=200):
    """Opad [mm/h] na siatce; profil dyszy trójkątny (maksimum przy zraszaczu, zero na końcu promienia) — ostrożniej niż w katalogu."""
    x0, y0, x1, y1 = G.PLOT.bounds
    xs, ys = np.arange(x0, x1, step), np.arange(y0, y1, step)
    X, Y = np.meshgrid(xs, ys)
    P = np.zeros_like(X)
    for h in hs:
        dx, dy = (X - h["xy"][0]) / 1000, (Y - h["xy"][1]) / 1000
        r = np.hypot(dx, dy)
        d = (np.degrees(np.arctan2(dy, dx)) - h["face"] + 180) % 360 - 180
        m = (r < h["R"]) & (np.abs(d) <= h["arc"] / 2 + 1e-6)
        p0 = 6 * h["q"] / (math.radians(h["arc"]) * h["R"] ** 2)          # m/h
        P += np.where(m, p0 * (1 - r / h["R"]), 0) * 1000
    return X, Y, P


def mask(X, Y, g):
    g = prep(g)
    return np.array([[g.contains(Point(x, y)) for x, y in zip(rx, ry)] for rx, ry in zip(X, Y)])


def uniformity(v):
    v = np.sort(v)
    m = v.mean()
    return m, 1 - np.abs(v - m).mean() / m, v[:max(1, len(v) // 4)].mean() / m, v.min()


def evaluate(hs):
    hard, beds, hedges, lawn = G.surfaces()
    X, Y, P = simulate(hs)
    M = mask(X, Y, lawn.buffer(-120, join_style=2))
    out = []
    for nm, z in ZONES.items():
        mz = M & mask(X, Y, z)
        v = P[mz]
        m, cu, du, mn = uniformity(v)
        out.append((nm, mz.sum() * 0.04, m, cu, du, mn))
    cell = 0.04
    total = P.sum() * cell
    ol = (P * M).sum() * cell
    bld = (P * mask(X, Y, G.BLD.buffer(50))).sum() * cell
    hd = (P * mask(X, Y, unary_union([G.TERR, G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.WPATH]))).sum() * cell
    return out, dict(total=total, lawn=ol, beds=(P * mask(X, Y, beds)).sum() * cell, building=bld, hard=hd), (X, Y, P, M)


# ---------------------------------------------------------------- linie kroplujące, drzewa, hydraulika
Q_DRIP = 17.0           # l/h/m² — linia z kompensacją ciśnienia 2,3 l/h co 33 cm, rzędy co 40 cm
Q_TREE = 60.0           # l/h na drzewo — pierścień linii kroplującej Ø 1,2 m
PUMP_Q, PUMP_H = 2.5, 4.2           # wymagany punkt pracy pompy DZ-P: m³/h przy bar (na tłoczeniu)
ET_LAWN, ET_BED = 3.6, 3.0          # mm/d — szczyt lata, Białystok (ET0 ok. 4,2 × Kc)


def mains():
    """Trasy rur PE 32/25 od studzienki NAW do sekcji (gł. 0,3 m) — do rysunku i długości."""
    xw = lambda y: G.xW(y) + 1550 + 60
    xe = lambda y: G.xE(y) - 1650 - 60
    nx, ny = G.NAW
    hub = (nx, -26330)
    W = (15050, -26330)
    return {
        "S1": [[G.NAW, hub, W, (15050, -24000), (4750, -24000), (4750, -23250), (xw(-23250), -23250), (xw(320), 320), (-1480, 320), (-1480, -19460), (1800, -19460)]],
        "S2": [[G.NAW, hub, W, (15050, -30700), (7660, -30700), (7660, -29340), (4560, -29340), (4560, -23340)], [(15050, -25100), (10000, -25100), (10000, -19460)], [(10200, -19460), (5900, -19460)]],
        "S3": [[G.NAW, hub, (xe(-26330), -26330), (xe(-19460), -19460), (xe(-2770), -2770), (xe(5340), 5340), (12660, 5340), (12660, -2770)],
               [(xe(-19460), -19460), (15900, -19460)], [(18760, -19460), (18760, -3250)]],
        "S4": [[G.NAW, hub, W, (15050, -30850), (7900, -30850), (7900, -30000), (-3000, -30700), (-3700, -24000), (xw(-23000) - 300, -23000), (xw(0) - 300, 0)]],
        "S5": [[G.NAW, hub, (xe(-26300) + 350, -26300), (xe(5200) + 350, 5200)], [(15050, -30850), (15050, -31100), (7700, -31100)]],
        "S6": [[(xe(5200) + 350, 5200), (xe(5500), 5600), (12000, 5600), (12000, -2600)], [(12000, 4300), (9800, 4300), (9300, 4300)], [(9800, 4300), (9500, -200)]],
        "S8": [[G.NAW, (17400, -26850), (17400, -29500), (21200, -29500)]],
    }


def plen(paths):
    return sum(LineString(p).length for p in paths) / 1000


def hw_loss(q, L, d=26.0):
    """Strata [bar] w rurze PE (Hazen–Williams, C = 145); q m³/h, L m, d mm (PE 32 × 3,0)."""
    qs = q / 3600
    return 10.67 * L * qs ** 1.852 / (145 ** 1.852 * (d / 1000) ** 4.87) * 0.0981


def sections(hs=None):
    hs = hs or build()
    hard, beds, hedges, lawn = G.surfaces()
    ev, w, _ = evaluate(hs)
    pr = {r[0]: r for r in ev}
    ar = lambda *ks: sum(G.BEDS[k].difference(G.BLD).area for k in ks) / 1e6
    veg = sum(r.area for r in G.RAISED) / 1e6 + G.GREENH.area / 1e6 * 0.5
    nt = len(G.TREES) + len(G.CONIF)
    M = mains()
    zn = {"S1": ("pas zachodni przy garażu", "trawnik przed placem zabaw"), "S2": ("trawnik główny przed tarasem",),
          "S3": ("trawnik płd.-wsch.", "pas wschodni", "trawnik frontowy")}
    nm = {"S1": "trawnik zachodni: pas przy garażu i trawnik przed placem zabaw", "S2": "trawnik główny przed tarasem",
          "S3": "trawnik płd.-wsch., pas wschodni i trawnik frontowy"}
    out = []
    for s in ("S1", "S2", "S3"):
        q = sum(h["q"] for h in hs if h["sec"] == s)
        a = sum(pr[z][1] for z in zn[s])
        rate = sum(pr[z][1] * pr[z][2] for z in zn[s]) / a
        low = min(pr[z][4] for z in zn[s])
        out.append(dict(sec=s, name=nm[s], kind=f"{sum(h['sec'] == s for h in hs)} zraszaczy", area=f"{a:.0f} m²", q=q, rate=rate,
                        minutes=2 * ET_LAWN / rate * 60 / 0.9, every="co 2. dzień", L=plen(M[s][:1]), vol2=0))
    drip = [("S4", "rabata zachodnia i gaj brzozowy", ar("RW", "GAJ")), ("S5", "rabata południowa i wschodnia", ar("RS", "RE")),
            ("S6", "rabaty frontowe, wyspa, pas przy wejściu, zioła", ar("RF1", "RF2", "RISL", "RISL2", "KBED"))]
    for s, n, a in drip:
        L = plen(M[s][:1]) if s != "S6" else plen(M["S5"][:1]) + plen(M["S6"][:1])
        out.append(dict(sec=s, name=n, kind="linia kroplująca", area=f"{a:.0f} m²", q=a * Q_DRIP / 1000, rate=Q_DRIP, minutes=2 * ET_BED / Q_DRIP * 60, every="co 2. dzień", L=L))
    out.append(dict(sec="S7", name=f"{nt} drzew i sosen — osobne pierścienie, rzadko i głęboko", kind="pierścienie kroplujące", area=f"{nt} szt.", q=nt * Q_TREE / 1000, rate=None,
                    minutes=45, every="2 × w tygodniu", L=plen(M["S5"][:1])))
    out.append(dict(sec="S8", name="warzywnik: 3 skrzynie i szklarnia", kind="linia kroplująca", area=f"{veg:.0f} m²", q=veg * Q_DRIP / 1000, rate=Q_DRIP, minutes=15, every="codziennie", L=plen(M["S8"])))
    for r in out:
        r["loss"] = hw_loss(r["q"], r["L"])
        head = 2.8 if r["sec"] in ("S1", "S2", "S3") else 1.5
        r["need"] = head + (0.35 if head > 2 else 0.2) + r["loss"] + 0.2 + 0.3 + 0.25      # dysza + regulator + rura + zawór + filtr + podnoszenie
        r["ok"] = r["q"] <= PUMP_Q and r["need"] <= PUMP_H
        f = {"co 2. dzień": 0.5, "2 × w tygodniu": 2 / 7, "codziennie": 1.0}[r["every"]]
        r["day"] = r["q"] * r["minutes"] / 60 * f
    return out, ev, w


def water_day(secs):
    d = sum(r["day"] for r in secs)
    return d, 6.0 / d, sum(r["minutes"] for r in secs if r["every"] != "codziennie" and r["sec"] != "S7") / 2


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    hs = build()
    ev, w, (X, Y, P, M) = evaluate(hs)
    for s in ("S1", "S2", "S3"):
        q = [h for h in hs if h["sec"] == s]
        print(s, len(q), "szt.", round(sum(h["q"] for h in q), 2), "m³/h")
    secs, _, _ = sections(hs)
    for r in secs:
        print(r["sec"], r["name"], r["kind"], r["area"], "q %.2f" % r["q"], "min %.0f" % r["minutes"], r["every"], "L %.0f" % r["L"], "strata %.2f" % r["loss"], "potrzeba %.2f bar" % r["need"], r["ok"], "%.2f m³/d" % r["day"])
    print("doba m³, dni z ZD, min/dobę", [round(v, 2) for v in water_day(secs)])
    for r in ev:
        print("%-32s %6.1f m²  śr %.1f mm/h  CU %.0f %%  DU %.0f %%  min %.1f" % (r[0], r[1], r[2], r[3] * 100, r[4] * 100, r[5]))
    print({k: round(v / w["total"] * 100, 1) for k, v in w.items()}, round(w["total"] / 1000, 2))
    if len(sys.argv) > 1:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(11, 15))
        pm = ax.pcolormesh(X, Y, np.where(M, P, np.nan), vmin=0, vmax=25, cmap="turbo_r")
        plt.colorbar(pm)
        bx, by = G.BLD.exterior.xy
        ax.plot(bx, by, "k")
        for h in hs:
            sx, sy = sector(h).exterior.xy
            ax.plot(sx, sy, lw=0.4, color="gray")
            ax.plot(*h["xy"], "r.")
            ax.text(*h["xy"], h["id"], fontsize=6)
        ax.set_aspect("equal")
        fig.savefig(sys.argv[1], dpi=80, bbox_inches="tight")
