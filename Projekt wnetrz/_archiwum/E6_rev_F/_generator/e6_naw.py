# -*- coding: utf-8 -*-
"""E6 — nawadnianie rev. F: 4 sekcje (2 trawnikowe, rabaty z drzewami, warzywnik), zraszacze z dyszami rotacyjnymi (wartości katalogowe Hunter MP Rotator przy 2,8 bar / 40 psi,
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
        model = "MP1000" if R <= 4.5 else ("MP2000" if R <= 6.4 else "MP3000")
    return dict(sec=sec, xy=(float(x), float(y)), face=face, arc=arc, R=R, model=model)


def build():
    """Rev. E — trawnik z prostokątów: zraszacze tylko na krawędziach i w narożnikach (położenia, łuki i promienie po optymalizacji
    z twardym zakazem wody na taras, ściany i za ogrodzenie). Wąskie pasy 2,2–2,4 m: dwa rzędy na mijankę.
    S1 — pas zachodni + zachodnia część trawnika ogrodowego; S2 — wschodnia część, pas wschodni, trawnik frontowy."""
    hs = [
        # S1
        H("S1", -1480, 320, 225, 90, 3.1), H("S1", -1480, -3900, 180, 180, 2.7), H("S1", -1480, -7950, 180, 180, 3.1),
        H("S1", -1480, -13050, 180, 180, 3.4), H("S1", -1480, -17850, 175, 180, 3.8), H("S1", -3772, -1800, 0, 180, 3.0),
        H("S1", -3759, -5850, 0, 180, 2.8), H("S1", -3747, -10500, 0, 180, 3.3), H("S1", -3734, -15300, 0, 180, 2.6),
        H("S1", -1480, -19460, 295, 120, 6.9), H("S1", 5300, -19460, 270, 180, 9.1), H("S1", -3702, -24720, 45, 120, 6.2),
        H("S1", 3810, -24720, 45, 270, 3.1), H("S1", 3810, -30720, 45, 90, 8.8), H("S1", 8900, -30720, 90, 200, 8.2),
        # S2
        H("S2", 11100, -19460, 270, 180, 9.1), H("S2", 18310, -19460, 295, 230, 4.2), H("S2", 15140, -24720, 135, 270, 5.6),
        H("S2", 20892, -24720, 135, 90, 5.4), H("S2", 15140, -30720, 135, 90, 6.5), H("S2", 18760, -18000, 5, 170, 3.7),
        H("S2", 18760, -13050, 0, 180, 2.9), H("S2", 18760, -8550, 0, 180, 3.4), H("S2", 18760, -3900, 355, 170, 3.2),
        H("S2", 20851, -15150, 180, 180, 2.6), H("S2", 20833, -10950, 180, 180, 2.6), H("S2", 20815, -6150, 180, 180, 2.5),
        H("S2", 13490, 5340, -45, 110, 8.6), H("S2", 20762, 5190, 225, 110, 8.1), H("S2", 13490, -2770, 45, 90, 7.9),
        H("S2", 20762, -3220, 135, 90, 7.9),
    ]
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
    "pas zachodni przy garażu": box(-6000, -19400, -1400, 1000), "trawnik ogrodowy — część zach.": box(-6000, -33000, 9200, -19400),
    "trawnik ogrodowy — część wsch.": box(9200, -33000, 23000, -19400), "pas wschodni": box(18200, -19400, 23000, -2840),
    "trawnik frontowy": box(12000, -2840, 23000, 7000)}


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
Q_DRIP = 8.0            # l/h/m² — rabaty: linia z kompensacją ciśnienia 1,6 l/h co 40 cm, rzędy co 50 cm (3 rzędy w pasie 1,5 m)
Q_VEG = 17.0            # l/h/m² — warzywnik i szklarnia: 2,3 l/h co 33 cm, rzędy co 40 cm
Q_TREE = 12.0           # l/h na drzewo — dodatkowa pętla tej samej linii wokół bryły korzeniowej (ta sama sekcja co rabaty)
PUMP_Q, PUMP_H = 2.5, 4.2           # wymagany punkt pracy pompy DZ-P: m³/h przy bar (na tłoczeniu)
ET_LAWN, ET_BED = 3.6, 3.0          # mm/d — szczyt lata, Białystok (ET0 ok. 4,2 × Kc)
DRIP_BEDS = ("RW", "GAJ", "GAJ2", "RS", "RE", "RF1", "RF2", "RISL", "RISL2", "KBED")   # lawenda (G.DRY) bez linii


def mains():
    """Trasy rur PE 32/25 od studzienki NAW do sekcji (gł. 0,3 m) — do rysunku i długości. Rurociągi biegną krawędziami trawnika."""
    nx, ny = G.NAW
    yN, yR, yS_ = -19460, G.Y_ROOM + 60, G.Y_SBED + 60
    xw = lambda y: G.xW(y) + 1650 + 60
    xe = lambda y: G.xE(y) - 1650 - 60
    hub = (nx, yR + 300)
    return {
        "S1": [[G.NAW, hub, (15140, yR + 300), (15140, yS_ - 200), (3810, yS_ - 200), (3810, yR), (-1480, yR), (-1480, 320)],
               [(-1480, yN), (5300, yN)], [(-1480, yR), (xw(G.Y_ROOM), yR)], [(3810, yS_ - 200), (8900, yS_ - 200)],
               [(-1480, -900), (xw(-900), -900), (xw(-15300), -15300)]],
        "S2": [[G.NAW, hub, (18760, yR + 300), (18760, -2770), (xe(-2770), -2770), (xe(5190), 5190), (13490, 5340), (13490, -2770)],
               [(18760, yN), (11100, yN)], [(18760, yR + 300), (xe(G.Y_ROOM), yR)], [(15140, yR + 300), (15140, yS_)],
               [(18760, -4500), (xe(-4500), -4500), (xe(-15150), -15150)]],
        "S3": [[G.NAW, hub, (15050, yS_ - 300), (15050, -31100), (xw(-31100) - 1100, -31100), (xw(0) - 700, 0)],
               [G.NAW, hub, (xe(G.Y_ROOM) + 700, yR + 300), (xe(5200) + 700, 5200), (12900, 5600), (12900, 600)],
               [(12900, 4400), (11700, 4400), (8300, 4400), (8300, 2100)], [(11700, 4400), (11700, -1800), (9000, -1800)]],
        "S4": [[G.NAW, (17400, ny), (17400, -29500), (21200, -29500)], [(17400, -25600), (21900, -25600)]],
    }


def plen(paths):
    return sum(LineString(p).length for p in paths) / 1000


def hw_loss(q, L, d=26.0):
    """Strata [bar] w rurze PE (Hazen–Williams, C = 145); q m³/h, L m, d mm (PE 32 × 3,0)."""
    qs = q / 3600
    return 10.67 * L * qs ** 1.852 / (145 ** 1.852 * (d / 1000) ** 4.87) * 0.0981


def sections(hs=None):
    hs = hs or build()
    ev, w, _ = evaluate(hs)
    pr = {r[0]: r for r in ev}
    ar = lambda *ks: sum(G.BEDS[k].difference(unary_union([G.BLD, G.DRY])).area for k in ks) / 1e6
    veg = sum(r.area for r in G.RAISED) / 1e6 + G.GREENH.area / 1e6 * 0.5 + G.FRUIT.area / 1e6 * 0.5
    nt = len(G.TREES) + len(G.CONIF)
    M = mains()
    zn = {"S1": ("pas zachodni przy garażu", "trawnik ogrodowy — część zach."),
          "S2": ("trawnik ogrodowy — część wsch.", "pas wschodni", "trawnik frontowy")}
    nm = {"S1": "trawnik zachodni: pas przy garażu i zachodnia połowa trawnika ogrodowego",
          "S2": "trawnik wschodni: wschodnia połowa ogrodu, pas przy sypialni, trawnik frontowy"}
    out = []
    for s in ("S1", "S2"):
        q = sum(h["q"] for h in hs if h["sec"] == s)
        a = sum(pr[z][1] for z in zn[s])
        rate = sum(pr[z][1] * pr[z][2] for z in zn[s]) / a
        out.append(dict(sec=s, name=nm[s], kind=f"{sum(h['sec'] == s for h in hs)} zraszaczy", area=f"{a:.0f} m²", q=q, rate=rate,
                        minutes=2 * ET_LAWN / rate * 60 / 0.9, every="co 2. dzień", L=plen(M[s][:1])))
    a = ar(*DRIP_BEDS)
    out.append(dict(sec="S3", name=f"wszystkie rabaty i zioła (bez lawendy przy podjeździe) + {nt - 1} drzew (dodatkowa pętla przy pniu)", kind="linia kroplująca",
                    area=f"{a:.0f} m²", q=a * Q_DRIP / 1000 + nt * Q_TREE / 1000, rate=Q_DRIP, minutes=2 * ET_BED / Q_DRIP * 60, every="co 2. dzień",
                    L=max(plen(M["S3"][:1]), plen(M["S3"][1:2]))))
    out.append(dict(sec="S4", name="warzywnik: 3 skrzynie, szklarnia, pas malin", kind="linia kroplująca", area=f"{veg:.0f} m²", q=veg * Q_VEG / 1000,
                    rate=Q_VEG, minutes=15, every="codziennie", L=plen(M["S4"])))
    for r in out:
        r["loss"] = hw_loss(r["q"], r["L"])
        head = 2.8 if r["sec"] in ("S1", "S2") else 1.5
        r["need"] = head + (0.35 if head > 2 else 0.2) + r["loss"] + 0.2 + 0.3 + 0.25      # dysza + regulator + rura + zawór + filtr + podnoszenie
        r["ok"] = r["q"] <= PUMP_Q and r["need"] <= PUMP_H
        f = {"co 2. dzień": 0.5, "2 × w tygodniu": 2 / 7, "codziennie": 1.0}[r["every"]]
        r["day"] = r["q"] * r["minutes"] / 60 * f
    return out, ev, w


def water_day(secs):
    d = sum(r["day"] for r in secs)
    return d, 6.0 / d, sum(r["minutes"] for r in secs if r["every"] != "codziennie") / 2


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    hs = build()
    ev, w, (X, Y, P, M) = evaluate(hs)
    for s in ("S1", "S2"):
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
