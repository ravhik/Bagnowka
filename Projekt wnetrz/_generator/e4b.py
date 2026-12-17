# -*- coding: utf-8 -*-
"""E4 rev. B — projekt oświetlenia strefy dziennej od podstaw (kuchnia 1.11, jadalnia 1.10, salon 1.09): oprawy wyprowadzone z funkcji
i mebli E2 rev. D (osie, symetria, odległości od ścian), wymiarowanie położeń, obliczenie punkt po punkcie (fotometria cos^m, LED liniowe
jako szereg źródeł, składowa odbita metodą sprawności), mapa izoluks. Arkusz E4-11 (A3 1:50) + raport PDF."""
import json
import math
import subprocess

import numpy as np
from shapely.geometry import Point, box
from shapely.ops import unary_union

import e0_plans as P
import e2c
import e2d
import src
import wlib as L

S = 50.0
H_CEIL = 2800.0
WP = 850.0   # płaszczyzna robocza
# ---------------------------------------------------------------- projekt (mm, osie 1/A). typ: D = downlight (lm, kąt), W = wallwasher asym., LIN = linia LED (lm/m), PEN = lampa wisząca liniowa
LUM = [
    # KUCHNIA: pas GK 80 cm nad ciągiem zach. (spód +2,60) z wpuszczoną linią LED 40 cm od ściany; pas chowa też pion okapu
    ("KU1", "1.11", "LIN", ((3040, -9800), (3040, -12900)), dict(lmm=900, h=2600, cri=95, cct="3000 K"),
     "Linia LED wpuszczona w pas GK nad blatem, 40 cm od ściany = nad przednią połową blatu (dłonie nie rzucają cienia na blat); od kącika kawowego do płyty; pas GK maskuje pion okapu."),
    ("KU2", "1.11", "PEN", ((5060, -11280), (5060, -12680)), dict(lm=2800, h=1710, cri=90, cct="3000 K"),
     "Lampa liniowa 140 cm w osi podłużnej półwyspu (x 5,06), środek w środku długości półwyspu, spód 80 cm nad blatem."),
    ("KU3", "1.11", "D", (3910, -10500), dict(lm=1000, beam=60, h=2800, cri=90, cct="3000 K"),
     "Downlight w osi przejścia między blatem a półwyspem (x 3,91 = środek 1,30 m przejścia), przed słupkiem piekarnika i lodówką."),
    ("KU4", "1.11", "D", (3910, -12500), dict(lm=1000, beam=60, h=2800, cri=90, cct="3000 K"),
     "Drugi downlight w osi przejścia — rozstaw 2,0 m symetrycznie względem środka ciągu blatów."),
    # JADALNIA
    ("J1", "1.10", "PEN", ((7200, -11530), (8700, -11530)), dict(lm=3000, h=1500, cri=90, cct="2700 K"),
     "Lampa liniowa 150 cm w osi stołu 200 × 100 (środek 7,95; −11,53), równolegle do dłuższego boku, spód 75 cm nad blatem; zawieszenie w obniżeniu GK3."),
    ("J5", "1.10", "COVE", ((6830, -12130), (9070, -10930)), dict(lm=4000, h=2600, cri=90, cct="2700 K"),
     "Obniżenie GK 240 × 120 współosiowe ze stołem; szczelina LED na obwodzie — światło wieczorne i obrys strefy jadalni."),
    ("J6a", "1.10", "D", (6830, -10050), dict(lm=900, beam=60, h=2800, cri=90, cct="3000 K"),
     "Oś przejścia wzdłuż schodów (y −10,05 = środek pasa między biegiem a krzesłami), w linii z zachodnią krawędzią obniżenia GK3."),
    ("J6b", "1.10", "D", (9070, -10050), dict(lm=900, beam=60, h=2800, cri=90, cct="3000 K"),
     "Ta sama oś, w linii ze wschodnią krawędzią GK3 — symetria względem stołu."),
    ("J6c", "1.10", "D", (10610, -10050), dict(lm=900, beam=60, h=2800, cri=90, cct="3000 K"),
     "Ta sama oś, w osi otworu do wiatrołapu (x 9,68–11,54) — prowadzi od wejścia do strefy dziennej."),
    ("J4a", "1.10", "WALL", (7110, -8620), dict(lm=350, h=1800, cri=90, cct="2700 K"), "Kinkiet na ścianie biegu w 1/3 długości biegu (x 7,11), 1,80 m nad linią stopni."),
    ("J4b", "1.10", "WALL", (8490, -8620), dict(lm=350, h=1800, cri=90, cct="2700 K"), "Kinkiet w 2/3 długości biegu; z LED pod stopniami (J2) tworzy światło schodów."),
    ("J3", "1.10", "LIN", ((5900, -13220), (8780, -13220)), dict(lmm=500, h=2650, cri=90, cct="2700 K"), "LED w karniszu GK2 — światło na zasłonach przeszklenia HS (likwiduje efekt czarnego lustra wieczorem)."),
    # SALON
    ("S1a", "1.09", "D", (11850, -14060), dict(lm=900, beam=40, h=2800, cri=90, cct="1800–3000 K"),
     "Downlight dim-to-warm między stolikiem a szafką RTV (x 11,85 — poza strefą głów na sofie), symetrycznie do osi TV (y −15,06) ±1,0 m."),
    ("S1b", "1.09", "D", (11850, -16060), dict(lm=900, beam=40, h=2800, cri=90, cct="1800–3000 K"), "Para do S1a — symetria względem osi TV; w scenie Film wyłączone (brak odbić w ekranie)."),
    ("S2a", "1.09", "W", (9560, -13850), dict(lm=700, h=2800, cri=95, cct="2700 K"), "Wallwasher asymetryczny 28 cm od ściany zach. nad oparciem sofy (nie nad głowami) — światło na ścianie ze zdjęciami/obrazem."),
    ("S2b", "1.09", "W", (9560, -15100), dict(lm=700, h=2800, cri=95, cct="2700 K"), "Środkowy wallwasher — w osi sofy; rozstaw 1,25 m."),
    ("S2c", "1.09", "W", (9560, -16350), dict(lm=700, h=2800, cri=95, cct="2700 K"), "Trzeci wallwasher — równomierne oświetlenie ściany na całej długości sofy."),
    ("S3", "1.09", "LIN", ((10200, -17350), (12800, -17350)), dict(lmm=500, h=2650, cri=90, cct="1800–3000 K"), "LED w karniszu GK1 — światło zasłon (ulubione światło wieczorne inwestorów)."),
    ("S4", "1.09", "LIN", ((13300, -13900), (13300, -16200)), dict(lmm=300, h=2000, cri=90, cct="2700 K"), "LED w płytkiej zabudowie TV (Ś8) — tło za ekranem w scenie Film (redukuje kontrast)."),
    ("S5", "1.09", "D", (12100, -13350), dict(lm=500, beam=25, h=2800, cri=95, cct="2700 K"), "Spot kierunkowy na kominek i półkę (akcent), obrót ±30°."),
]


def intensity_points(l):
    """Lista (x, y, z, I0, m) — źródła punktowe; linie LED dzielone co 0,25 m."""
    fid, room, typ, geo, p = l[0], l[1], l[2], l[3], l[4]
    if typ == "D":
        m = math.log(0.5) / math.log(math.cos(math.radians(p["beam"] / 2)))
        return [(geo[0], geo[1], p["h"], p["lm"] * (m + 1) / (2 * math.pi), m)]
    if typ == "W":
        return [(geo[0] + 250, geo[1], p["h"], p["lm"] * 0.4 * 2 / (2 * math.pi), 1.0)]   # część na posadzkę, reszta na ścianę
    if typ == "WALL":
        return [(geo[0], geo[1] - 150, p["h"] + 3230 * 0.0, p["lm"] * 0.3 * 2 / (2 * math.pi), 1.0)]
    if typ in ("LIN", "PEN"):
        (x1, y1), (x2, y2) = geo
        Lm = math.dist((x1, y1), (x2, y2)) / 1000
        flux = p.get("lmm", 0) * Lm if typ == "LIN" else p["lm"]
        n = max(2, int(Lm / 0.25))
        frac = 1.0 if typ == "PEN" else (1.0 if fid == "KU1" else 0.2)   # LED w karniszach/zabudowie świeci na zasłony/ścianę — 20 % bezpośrednio
        return [(x1 + (x2 - x1) * (i + 0.5) / n, y1 + (y2 - y1) * (i + 0.5) / n, p["h"], flux * frac / n * 2 / (2 * math.pi), 1.0) for i in range(n)]
    return []


def total_flux(l):
    p = l[4]
    if l[2] in ("LIN",):
        return p["lmm"] * math.dist(*l[3]) / 1000
    if l[2] == "COVE":
        (x1, y1), (x2, y2) = l[3]
        return p["lm"]
    return p["lm"]


def calc():
    xs, ys = np.arange(2700, 13450, 100.0), np.arange(-17400, -8650, 100.0)
    X, Y = np.meshgrid(xs, ys)
    E = np.zeros_like(X)
    for l in LUM:
        for x, y, z, I0, m in intensity_points(l):
            h = (z - WP) / 1000.0
            if h <= 0:
                continue
            dx, dy = (X - x) / 1000.0, (Y - y) / 1000.0
            d2 = dx * dx + dy * dy + h * h
            c = h / np.sqrt(d2)
            E += I0 * c ** m * c / d2
    # składowa odbita (metoda sprawności dla otwartej strefy): E_ind = Φ·ρ / (A_pow · (1 − ρ))
    zone = unary_union([src.room_polys(0)[r] for r in ("1.09", "1.10", "1.11")])
    A_floor = zone.area / 1e6
    A_surf = 2 * A_floor + zone.length / 1000 * H_CEIL / 1000
    rho = 0.55
    phi = sum(total_flux(l) for l in LUM)
    e_ind = phi * rho / (A_surf * (1 - rho))
    E += e_ind
    inside = np.vectorize(lambda x, y: zone.contains(Point(x, y)))(X, Y)
    E = np.where(inside, E, np.nan)
    zones = {"Blat zach. (1.11)": box(2700, -12900, 3260, -9800), "Półwysep (1.11)": box(4560, -13180, 5560, -10780), "Stół (1.10)": box(6950, -12030, 8950, -11030),
             "Przejście przy schodach (1.10)": box(6500, -10450, 11500, -9650), "Strefa sofy i stolika (1.09)": box(9400, -16600, 12800, -13600),
             "Przejście kuchnia (1.11)": box(3260, -13180, 4560, -9620)}
    stats = []
    for name, b in zones.items():
        m = np.vectorize(lambda x, y: b.contains(Point(x, y)))(X, Y) & inside
        v = E[m]
        stats.append((name, round(float(np.nanmean(v))), round(float(np.nanmin(v))), round(float(np.nanmin(v) / np.nanmean(v)), 2)))
    return X, Y, E, stats, dict(phi=round(phi), e_ind=round(e_ind), A=round(A_floor, 1))


def isolux_png(X, Y, E, path):
    import ezdxf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap
    fig, ax = plt.subplots(figsize=(11.5, 9.5), dpi=130)
    levels = [0, 50, 100, 150, 200, 300, 500, 750, 1000, 2000]
    cmap = ListedColormap(["#1b1b6b", "#2c4fa3", "#2f86c8", "#3fb6a8", "#7cc96b", "#d8d84a", "#f2a33a", "#e8603c", "#b5172e"])
    norm = BoundaryNorm(levels, cmap.N)
    cs = ax.contourf(X, Y, E, levels=levels, cmap=cmap, norm=norm, extend="max")
    ax.contour(X, Y, E, levels=[100, 200, 300, 500], colors="k", linewidths=0.4)
    msp = ezdxf.readfile(str(src.PODKLAD[0])).modelspace()
    for e in msp:
        if e.dxf.layer in ("A_Sciany_PB",) and e.dxftype() in ("LINE", "LWPOLYLINE"):
            pts = [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)] if e.dxftype() == "LINE" else [(p[0], p[1]) for p in e.get_points()] + ([e.get_points()[0][:2]] if e.closed else [])
            ax.plot([p[0] for p in pts], [p[1] for p in pts], color="#333", lw=0.6)
    d = json.loads((src.DATA / "e2c.json").read_text(encoding="utf-8"))
    for it in d["E2-01"]["items"]:
        x1, y1, x2, y2 = it["rect"]
        if 2600 < x1 < 13500 and -17500 < y1 < -8500:
            ax.add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec="white", lw=0.5))
    for l in LUM:
        if l[2] in ("LIN", "PEN", "COVE"):
            (x1, y1), (x2, y2) = l[3]
            if l[2] == "COVE":
                ax.add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec="yellow", lw=1.0, ls="--"))
            else:
                ax.plot([x1, x2], [y1, y2], color="yellow", lw=2)
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 120, l[0], color="yellow", fontsize=7, ha="center")
        else:
            ax.plot(*l[3], marker="o", ms=5, mfc="yellow", mec="k")
            ax.text(l[3][0] + 120, l[3][1] + 80, l[0], color="yellow", fontsize=7)
    ax.set_xlim(2500, 13600); ax.set_ylim(-17600, -8500); ax.set_aspect("equal"); ax.axis("off")
    cb = fig.colorbar(cs, ax=ax, shrink=0.7, ticks=levels)
    cb.set_label("natężenie na wys. 0,85 m [lx]")
    ax.set_title("Strefa dzienna — rozkład natężenia (wszystkie obwody 100 %), izolinie 100/200/300/500 lx", fontsize=10)
    plt.tight_layout(); plt.savefig(path); plt.close(fig)


def dim_chain(msp, axis, fixed, pts, layer="E4-WYMIARY"):
    """Łańcuch wymiarowy: axis 'x' (punkty na osi x przy y=fixed) lub 'y'."""
    pts = sorted(pts)
    for a, b in zip(pts[:-1], pts[1:]):
        if axis == "x":
            L.line(msp, (a, fixed), (b, fixed), layer)
            for v in (a, b):
                L.line(msp, (v - 60, fixed - 60), (v + 60, fixed + 60), layer)
            L.text(msp, f"{(b - a) / 10:.0f}", ((a + b) / 2, fixed + 60), 1.6 * S, layer, "OPIS", "BOTTOM_CENTER")
        else:
            L.line(msp, (fixed, a), (fixed, b), layer)
            for v in (a, b):
                L.line(msp, (fixed - 60, v - 60), (fixed + 60, v + 60), layer)
            L.text(msp, f"{(b - a) / 10:.0f}", (fixed - 60, (a + b) / 2), 1.6 * S, layer, "OPIS", "BOTTOM_CENTER", rot=90)


def sheet():
    P.LATER.clear()
    L.REV, L.STADIUM = "E4-B", "Stadium: KONCEPCJA • E4 rev. B — projekt oświetlenia strefy dziennej (pilotaż) • 2026-12-10"
    doc, msp = e2c.load(0)
    e2d.apply(0, doc, msp)
    for lay in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy", "W_Numer_wyposazenia", "A_Posadzki"):
        if lay in doc.layers:
            doc.layers.get(lay).rgb = (205, 205, 205)
    for nm, col in (("E4-OPRAWY", 1), ("E4-GK", 8), ("E4-WYMIARY", 7)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=25 if nm == "E4-OPRAWY" else 13)
    X0, Y0 = 2300.0 - 22 * S, -17700.0 - 22 * S
    sh = L.Sheet(msp, "A3", S, (X0, Y0), "E4-11", "Oświetlenie strefy dziennej — plan sufitu z wymiarami (rev. B)",
                 "Kuchnia 1.11, jadalnia 1.10, salon 1.09 — oprawy wyprowadzone z układu mebli E2 rev. D; wymiary w cm od lic ścian")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(300, 285)), cell=300.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(300, 10), *sh.m(410, 287))
    P.PL[0] = placer
    P.base_obstacles(msp, placer)
    for gid, rc, opis in (("GK pas nad blatem 80 cm, spód +2,60", (2640, -12900, 3440, -9800), ""), ("GK3 240 × 120, spód +2,60", (6830, -12130, 9070, -10930), ""),
                          ("karnisz GK2", (5820, -13340, 8820, -13090), ""), ("karnisz GK1", (10105, -17480, 12860, -17230), "")):
        e = L.rect(msp, *rc, "E4-GK")
        e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        P.tag(msp, placer, [(gid, 1.5, "OPIS-W")], ((rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2), r=80, color=8, rings=40)
    for l in LUM:
        if l[2] in ("LIN", "PEN"):
            (x1, y1), (x2, y2) = l[3]
            e = L.line(msp, (x1, y1), (x2, y2), "E4-OPRAWY")
            e.dxf.lineweight = 70 if l[2] == "PEN" else 50
            c = ((x1 + x2) / 2, (y1 + y2) / 2)
        elif l[2] == "COVE":
            (x1, y1), (x2, y2) = l[3]
            L.rect(msp, x1 + 60, y1 + 60, x2 - 60, y2 - 60, "E4-OPRAWY")
            c = (x1, (y1 + y2) / 2)
        elif l[2] == "WALL":
            msp.add_arc(l[3], 100, 180, 360, dxfattribs={"layer": "E4-OPRAWY"})
            c = l[3]
        else:
            x, y = l[3]
            msp.add_circle((x, y), 80, dxfattribs={"layer": "E4-OPRAWY"})
            if l[2] == "W":
                L.line(msp, (x - 80, y), (x + 80, y), "E4-OPRAWY")
                L.line(msp, (x, y), (x - 160, y), "E4-OPRAWY")
            else:
                L.line(msp, (x - 110, y), (x + 110, y), "E4-OPRAWY")
                L.line(msp, (x, y - 110), (x, y + 110), "E4-OPRAWY")
            c = (x, y)
        P.tag(msp, placer, [(l[0], 1.7, "OPIS-WB")], c, r=130, color=1, rings=50)
    # łańcuchy wymiarowe (od lic ścian)
    dim_chain(msp, "y", 2400, [-8980, -9800, -10500, -12500, -12900, -13180])           # kuchnia wzdłuż ciągu
    dim_chain(msp, "x", -8800, [2640, 3040, 3910, 4560, 5060, 5560])                    # kuchnia w poprzek
    dim_chain(msp, "x", -9250, [6460, 6830, 9070, 10610, 11540])                       # oś przejścia przy schodach
    dim_chain(msp, "y", 6300, [-9578, -10050, -11030, -11530, -12030, -13340])          # jadalnia w poprzek
    dim_chain(msp, "x", -17700, [9280, 9560, 11850, 13460])                             # salon w poprzek
    dim_chain(msp, "y", 13700, [-12580, -13350, -14060, -15060, -16060, -17460])        # salon wzdłuż ściany TV
    for e in list(msp):
        if e.dxf.layer in ("E4-OPRAWY", "E4-GK", "E4-WYMIARY") and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
    P.flush()
    path = L.OUT / "E4-11.dxf"
    doc.saveas(str(path))
    return path, sh.window


def main():
    p, win = sheet()
    X, Y, E, stats, glob = calc()
    isolux_png(X, Y, E, str(src.OUTP / "Podglad" / "E4-11_izoluks.png"))
    (src.DATA / "e4b.json").write_text(json.dumps(dict(window=win, stats=stats, glob=glob), ensure_ascii=False, indent=1), encoding="utf-8")
    print(p, [[round(a) for a in w] for w in win])
    for s in stats:
        print("  ", s)
    print("  ", glob)


if __name__ == "__main__":
    main()
