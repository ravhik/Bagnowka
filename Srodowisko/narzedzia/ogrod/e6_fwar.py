# -*- coding: utf-8 -*-
"""E6-13 — drzewo ozdobne na froncie (rev. H): porównanie 4 wariantów. Obliczenia: gdzie drzewo może stać (odległości od ścian, zbiornika, rur, kabli, płyt, grabów),
widoki z 4 punktów (promienie z oka: jaka część elewacji, okna i nieba jest zasłonięta), proporcje do budynku po 10, 20 i 30 latach, koszenie, serwis szamba.

Model widoku: korona = elipsoida o wymiarach z e6_ros.GROWTH, od wysokości 0,28 H do H; dom wg PB (e6_sun.roof), ogrodzenie frontowe 1,6 m. Korona świdośliwy jest
półotwarta, więc „zasłonięte” oznacza obrys korony, nie pełną nieprzezierność."""
import math

import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import e6 as G
import e6_ros as RO
import e6_sun as SUN

YEARS = (10, 20, 30)
WIN104 = (14600, 15700, G.Y_104)                     # okno pokoju 1.04 od północy
WIN_AX = 15150
FACE = (G.X_WE, G.X_E, G.Y_104)                       # elewacja skrzydła wsch.
ATT, RIDGE = 3.53, 7.18                            # attyka i kalenica skrzydła wsch. [m]
HOSE = LineString([(18800, 7222), (18800, 3600)])  # oś węża wozu asenizacyjnego
HATCH = Point(18800, 3600)
EYES = {  # punkt: (oko [m], kierunek patrzenia — cel, kąt poziomy, opis)
    "furtka": ((10.675, 6.25, 1.66), (13.6, -3.3, 1.8), 86, "od furtki"),
    "ulica": ((17.14, 14.20, 1.25), (16.4, 0.0, 2.4), 66, "z ulicy, na wprost trawnika frontowego"),
    "okno": ((15.15, -4.60, 1.50), (15.15, 5.0, 1.75), 46, "z okna pokoju 1.04 (1,2 m za szybą)"),
    "dojscie": ((10.675, -1.60, 1.66), (16.4, 4.2, 2.0), 84, "z dojścia, przy wyjściu z domu"),
}


# ---------------------------------------------------------------- gdzie drzewo może stać
def limits(code, p):
    """Warunki dla pnia w punkcie p [mm]: (warunek, wymagane [m], jest [m], spełnione)."""
    P = Point(p)
    R = {y: RO.size(code, y)[1] / 2 for y in YEARS}
    nets = {"rura deszczowa": unary_union([LineString(q) for q in [G.RAIN_A]]), "kanalizacja": LineString(G.SEWER)}
    cab = unary_union([LineString(q) for k, q in G.CABLES.items() if "F3" not in k])
    dd = lambda g: P.distance(g) / 1000
    pav = unary_union([G.FPATH, G.LAND, G.BENCH_PAD, G.DRIVE])
    gr = [(q, t) for c, q, t in G.TREES if t[0] == "F"]
    g20 = RO.size("D3", 20)[1] / 2
    L = [("ściana domu ↔ pień (= promień korony po 30 latach)", R[30], dd(G.BLD)),
         ("zbiornik szczelny ↔ pień", 1.5, dd(G.SZ_TANK)),
         ("właz zbiornika ↔ brzeg korony po 30 latach", 0.0, dd(HATCH) - R[30]),
         ("oś węża wozu ↔ pień", 1.5, dd(HOSE)),
         ("kanalizacja ↔ pień", 1.5, dd(nets["kanalizacja"])),
         ("rura deszczowa ↔ pień", 1.5, dd(nets["rura deszczowa"])),
         ("kabel ↔ pień", 0.5, dd(cab)),
         ("płyty dojścia i ławki ↔ brzeg korony po 20 latach (owoce)", 0.0, dd(pav) - R[20]),
         ("grab kolumnowy ↔ korona: prześwit między koronami po 20 latach", 0.0, min(dd(Point(q)) for q, t in gr) - R[20] - g20),
         ("rabata wsch. ↔ brzeg korony po 20 latach (drzewo osobno)", 0.0, dd(G.RE) - R[20]),
         ("granica z ulicą ↔ brzeg korony po 20 latach", 0.0, G.YN / 1000 - p[1] / 1000 - R[20])]
    return [(a, b, c, c >= b - 1e-6) for a, b, c in L]


def allowed(code, zone, step=100):
    """Punkty strefy, w których spełnione są wszystkie warunki."""
    x0, y0, x1, y1 = zone.bounds
    return [(x, y) for x in np.arange(x0, x1 + 1, step) for y in np.arange(y0, y1 + 1, step) if all(q[3] for q in limits(code, (x, y)))]


# ---------------------------------------------------------------- co widać
def crowns(var, year):
    """[(x, y, promień, dół, góra, rodzaj)] [m]: drzewa wariantu (A) i graby (F)."""
    out = []
    for code, p, t in G.FRONT[var][1]:
        h, w = RO.size(code, year)
        out.append((p[0] / 1000, p[1] / 1000, w / 2, min(1.6, .28 * h), h, "A"))
    h, w = RO.size("D3", year)
    for c, p, t in G.TREES:
        if t[0] == "F":
            out.append((p[0] / 1000, p[1] / 1000, w / 2, .4, h, "F"))
    return out


def rays(eye, n_h=120, n_v=70):
    """Kierunki promieni w kadrze punktu widokowego: pion ±."""
    e, t, fov, _ = EYES[eye]
    az0 = math.atan2(t[0] - e[0], t[1] - e[1])
    u = np.linspace(-math.tan(math.radians(fov / 2)), math.tan(math.radians(fov / 2)), n_h)
    v = np.linspace(-.25, .62, n_v)
    U, V = np.meshgrid(u, v)
    D = np.stack([math.sin(az0) + math.cos(az0) * U, math.cos(az0) - math.sin(az0) * U, V], -1)
    return D / np.linalg.norm(D, axis=-1, keepdims=True), az0, U, V


def hit_ell(e, D, c):
    """Odległość do elipsoidy korony wzdłuż promieni (nan = nie trafia)."""
    x, y, r, z0, z1, _ = c
    o = np.array([(e[0] - x) / r, (e[1] - y) / r, (e[2] - (z0 + z1) / 2) / ((z1 - z0) / 2)])
    d = D / np.array([r, r, (z1 - z0) / 2])
    a, b, k = (d * d).sum(-1), (d * o).sum(-1), (o * o).sum() - 1
    q = b * b - a * k
    s = np.where(q > 0, (-b - np.sqrt(np.maximum(q, 0))) / a, np.nan)
    return np.where(s > 0, s, np.nan)


def view(var, eye, year):
    """Udziały w kadrze: elewacja zasłonięta koroną drzewa, wysokość i położenie drzewa, zachodzenie na graby."""
    e = np.array(EYES[eye][0])
    D, az0, U, V = rays(eye)
    T = np.arange(.4, 40, .1)
    P = e + D[..., None, :] * T[:, None]
    roof = SUN.roof(P[..., 0], P[..., 1])
    if eye == "okno":                                # oko jest w domu: patrzymy przez otwór okienny na zewnątrz
        k = (WIN104[2] / 1000 - e[1]) / D[..., 1]
        hx, hz = e[0] + D[..., 0] * k, e[2] + D[..., 2] * k
        inside = (D[..., 1] > 0) & (hx > WIN104[0] / 1000) & (hx < WIN104[1] / 1000) & (hz > .0) & (hz < 2.30)
        house = ~inside
    else:
        bad = (roof > P[..., 2]) & (P[..., 2] > 0)
        house = bad.any(-1)
        inside = np.ones(house.shape, bool)
    th = np.where(house, np.where(eye == "okno", 0.0, T[np.argmax((roof > P[..., 2]) & (P[..., 2] > 0), -1)]), 999.0)
    ta = np.full(house.shape, np.inf)
    tf = np.full(house.shape, np.inf)
    for c in crowns(var, year):
        t = np.nan_to_num(hit_ell(e, D, c), nan=np.inf)
        if c[5] == "A":
            ta = np.minimum(ta, t)
        else:
            tf = np.minimum(tf, t)
    W = (1 / (1 + U ** 2 + V ** 2) ** 1.5)           # waga: kąt bryłowy
    S = lambda m: float((W * m).sum())
    if eye == "okno":
        see = inside & (D[..., 2] > -.12)
        sky = see & (D[..., 2] > .08)
        a = np.isfinite(ta)
        return dict(okno=S(a & see) / S(see), niebo=S(a & sky) / S(sky), graby=S(np.isfinite(ta) & np.isfinite(tf) & see) / max(1e-9, S(np.isfinite(tf) & see)))
    vis = house & (tf > th)
    hid = vis & (ta < th)
    return dict(elew=S(hid) / S(vis) if vis.any() else 0.0, graby=S(np.isfinite(ta) & np.isfinite(tf)) / max(1e-9, S(np.isfinite(tf))))


def angle(var, eye):
    """Kąt pnia od osi patrzenia (dla okna: od osi okna; dla dojścia i furtki: od osi dojścia)."""
    e = EYES[eye][0]
    r = []
    for code, p, t in G.FRONT[var][1]:
        a = math.degrees(math.atan2(p[0] / 1000 - e[0], abs(p[1] / 1000 - e[1])))
        r.append(a)
    return r


def mowing(var):
    """Koszenie: powierzchnia trawnika frontowego, długość krawędzi rabat, najwęższy pas i liczba zakamarków < 1,2 m."""
    lawn = box(G.X_WE, G.Y_104 + 500, 20830, 5400)
    beds = unary_union([b for b in G.FRONT[var][2]] + ([G.FRONT[var][3]] if G.FRONT[var][3] is not None else []))
    g = lawn.difference(beds) if not beds.is_empty else lawn
    op = g.buffer(-600, join_style=2).buffer(600, join_style=2)
    ring = g.boundary.length / 1000
    return dict(area=g.area / 1e6, edge=ring, tight=max(0.0, (g.area - op.intersection(g).area) / 1e6),
                min_strip=min([(b.bounds[0] - G.X_WE) / 1000 for b in G.FRONT[var][2]] + [(20830 - b.bounds[2]) / 1000 for b in G.FRONT[var][2]]) if G.FRONT[var][2] else None)


def shade104(var, year):
    """Ubytek światła nieba na środku okna 1.04 [%]: część półsfery przed oknem zasłonięta koroną, ważona cosinusem (bez przezierności)."""
    e = np.array([WIN_AX / 1000, WIN104[2] / 1000 + .02, 1.35])
    az = np.radians(np.arange(-89, 90, 2.0))
    al = np.radians(np.arange(1, 90, 2.0))
    A, B = np.meshgrid(az, al)
    D = np.stack([np.sin(A) * np.cos(B), np.cos(A) * np.cos(B), np.sin(B)], -1)
    w = np.cos(B) * (np.cos(A) * np.cos(B))          # kąt bryłowy × cos padania na szybę
    hit = np.zeros(A.shape, bool)
    for c in crowns(var, year):
        if c[5] == "A":
            hit |= np.isfinite(np.nan_to_num(hit_ell(e, D, c), nan=np.inf))
    return float((w * hit).sum() / w.sum())


SPECIES = [  # nazwa, H, S, strefa, pokrój, front, ocena
    ("Świdośliwa Lamarcka", "6–8 (do 10)", "5–8", "4", "parasol na kilku pniach, półotwarty", "biały kwiat IV/V, owoce, czerwień w X", "WYBRANA (W1): najszersza korona, najmocniejszy kontrast z grabami"),
    ("Świdośliwa 'Robin Hill'", "5–8", "3–4", "5a", "owalny, wzniesiony", "pąki różowe, potem białe; jesień czerwona", "dobra rezerwa i jedyna do pary (W3); sama jest wąska, więc bliższa kolumnom grabów"),
    ("Dereń kousa chiński", "do 7", "5–7", "5–8", "talerzowe piętra", "białe podsadki w VI, owoce", "ładny, ale młody marznie w zimnej kotlinie i chce kwaśnej, wilgotnej ziemi"),
    ("Siedmiopęd (Heptacodium)", "5,5–7,5", "3–4,5", "5–8", "wielopniowy, łuszcząca się kora", "biały w IX, czerwone działki w X", "kwitnie za późno na krótką jesień; w mroźne lata traci pędy"),
    ("Klon ginnala", "4–8", "4–8", "3", "szeroki, gęsty", "szkarłat w X, brak ozdoby wiosną", "najodporniejszy, ale gęsta korona zabiera światło 1.04; mocno się rozsiewa"),
    ("Magnolia 'Merrill'", "6–9", "6–8", "4–9", "szerokostożkowa", "białe kwiaty IV, przymrozki je niszczą", "za duża i za gęsta na 7,4 m trawnika"),
]


def summary():
    R = {}
    for v in G.FRONT:
        R[v] = dict(mow=mowing(v), lim={t: limits(c, p) for c, p, t in G.FRONT[v][1]},
                    view={e: {y: view(v, e, y) for y in YEARS} for e in EYES}, sky={y: shade104(v, y) for y in YEARS}, ang={e: angle(v, e) for e in EYES})
    return R


# ---------------------------------------------------------------- arkusz E6-13
pc = lambda v: f"{100 * v:.0f} %"
VERDICT = {"W1": "WYBRANY", "W2": "odrzucony", "W3": "możliwy, słabszy", "W4": "punkt odniesienia"}


def compare(R=None):
    """Wiersze tabeli porównawczej: (kryterium, W1, W2, W3, W4)."""
    R = R or summary()
    V = list(G.FRONT)
    yy = lambda f: " / ".join(f(y) for y in YEARS)
    hs = lambda v: "—" if not G.FRONT[v][1] else yy(lambda y: "{} × {}".format(*[f"{q:.1f}".replace(".", ",") for q in RO.size(G.FRONT[v][1][0][0], y)]))

    def lim(v):
        L_ = [q for t in R[v]["lim"].values() for q in t]
        bad = [q for q in L_ if not q[3]]
        if not L_:
            return "—"
        nm = {"kabel ↔ pień": "kabel do przełożenia", "grab kolumnowy": "korona wchodzi w grab F2", "granica z ulicą": "korona nad ulicą"}
        return f"wszystkie {len(L_) // len(R[v]['lim'])} spełnione" if not bad else "; ".join(next(b for a, b in nm.items() if q[0].startswith(a)) for q in bad)
    vw = lambda v, e, k: "—" if not G.FRONT[v][1] else yy(lambda y: f"{100 * R[v]['view'][e][y][k]:.0f}") + " %"
    sk = lambda v: "0" if not G.FRONT[v][1] else yy(lambda y: f"{100 * R[v]['sky'][y]:.0f}") + " %"
    mw = lambda v: (f"{R[v]['mow']['area']:.0f} m², " + {"W1": "dwa równe pasy po 2,2 m, 4 naroża", "W2": "jedna płaszczyzna, bez wysp", "W3": f"dwie wyspy, pasy po {R['W3']['mow']['min_strip']:.1f} m".replace(".", ","), "W4": "jedna płaszczyzna, bez wysp"}[v])
    sp = {"W1": "świdośliwa Lamarcka", "W2": "świdośliwa Lamarcka", "W3": "2 × świdośliwa 'Robin Hill'", "W4": "—"}
    return [("Drzewo", *[sp[v] for v in V]), ("H × S po 10 / 20 / 30 latach [m]", *[hs(v) for v in V]), ("Odległości (11 warunków)", *[lim(v) for v in V]),
            ("Z ulicy: korona zasłania z widocznej elewacji po 10 / 20 / 30 latach", *[vw(v, "ulica", "elew") for v in V]),
            ("Z ulicy: korona nakłada się na graby", *[vw(v, "ulica", "graby") for v in V]),
            ("Z dojścia: korona nakłada się na graby", *[vw(v, "dojscie", "graby") for v in V]),
            ("Od furtki", "po lewej ręce, dom i drzwi odsłonięte (do 5 %)", "z boku, na skraju widoku; nie wiąże się z domem", "dwa wąskie drzewa przed skrzydłem (7–9 %)", "pusty trawnik, ściana bez oprawy"),
            ("Z okna 1.04: część widoku za koroną", *[vw(v, "okno", "okno") for v in V]), ("Okno 1.04: ubytek światła nieba", *[sk(v) for v in V]),
            ("Koszenie", *[mw(v) for v in V]),
            ("Serwis szamba", "właz 3,6 m od pnia, oś węża wolna", "właz i oś węża 3 m od pnia, wolne", "właz 2,8 m od korony, oś wolna", "bez ograniczeń"),
            ("Wynik", *[VERDICT[v] for v in V])]


class Mini:
    """Plan frontu w skali 1:den na arkuszu o skali S."""

    def __init__(self, msp, sh, px, py, win, den):
        self.msp, self.sh, self.win = msp, sh, win
        self.k = sh.S / den
        o = sh.m(px, py)
        self.dx, self.dy = o[0] - win.bounds[0] * self.k, o[1] - win.bounds[3] * self.k
        self.segs = []

    def T(self, p):
        return (p[0] * self.k + self.dx, p[1] * self.k + self.dy)

    def g(self, g):
        from shapely import affinity
        return affinity.affine_transform(g.intersection(self.win), [self.k, 0, 0, self.k, self.dx, self.dy])

    def fill(self, g, rgb, layer="W_OGR_WYP"):
        import e6_plan as PL
        q = self.g(g)
        if not q.is_empty:
            PL.fill(self.msp, q, rgb, layer=layer, raw=True)

    def out(self, g, layer="W_OGR_FAKT", **kw):
        import wlib as L
        q = self.g(g)
        for s in (q.geoms if hasattr(q, "geoms") else [q]):
            if s.is_empty:
                continue
            c = list(s.exterior.coords) if s.geom_type == "Polygon" else (list(s.coords) if s.geom_type == "LineString" else [])
            if layer != "W_OGR_FAKT" and layer != "W_OGR_ROSL":
                self.segs += list(zip(c[:-1], c[1:]))
            if s.geom_type == "Polygon":
                L.pline(self.msp, list(s.exterior.coords)[:-1], layer, close=True, **kw)
            elif s.geom_type == "LineString":
                L.pline(self.msp, list(s.coords), layer, **kw)


def variant_plan(msp, sh, px, py, v, ok=None):
    import e6_plan as PL
    import e6_syl as Y
    import wlib as L
    tc = Y.tc
    win = box(7000, -5200, 22700, 7700)
    m = Mini(msp, sh, px, py, win, 100)
    C = PL.C
    S = sh.S
    nm, trees, beds, ext = G.FRONT[v]
    base = unary_union([G.RF2, G.RISL, G.RISL2, G.RE, box(G.X_WE, 5400, G.xE(6000) - 150, 7222)])
    m.fill(win, C["street"])
    m.fill(G.PLOT, (200, 221, 168))
    m.fill(unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(G.PLOT), C["drive"])
    m.fill(unary_union([G.FPATH, G.LAND, G.BENCH_PAD]).intersection(G.PLOT), C["path"])
    m.fill(G.opaska(), C["gravel"])
    m.fill(base, (186, 168, 146))
    for b in beds + ([ext] if ext is not None else []):
        m.fill(b, (186, 168, 146))
        m.out(b, "W-OGR-NAW", lineweight=35)
    m.out(base, "W-OGR-NAW", lineweight=18)
    m.fill(G.BLD, C["bld"])
    m.out(G.BLD, "W-OGR-BUD")
    for oid, a, b, kind in G.OPENINGS:
        m.fill(LineString([a, b]).buffer(110, cap_style=2), (120, 170, 200))
    m.out(LineString([(7000, G.YN), (22700, G.YN)]), "W-OGR-OGRODZ", lineweight=50)
    for c, p, b in G.plantings():
        if b in ("RF2", "RISL", "RE", "RF1") and c in ("KR1", "KR2", "KR3", "K3", "K4"):
            if v == "W2" and b == "RF1":
                p = {15950: (16600, 6450), 17300: (17600, 6450)}[p[0]]
            m.fill(Point(p).buffer(PL.plant_r(c)), G.PLANTS[c][10], "W_OGR_ROSL")
    m.out(G.SZ_TANK, "W_OGR_FAKT", linetype="DASHED", ltscale=S * .2, true_color=tc((120, 70, 30)))
    m.out(HATCH.buffer(300), "W_OGR_FAKT", true_color=tc((120, 70, 30)))
    m.out(HOSE, "W_OGR_FAKT", linetype="CENTER", ltscale=S * .15, true_color=tc((120, 70, 30)))
    m.out(LineString(G.SEWER), "W_OGR_FAKT", linetype="DASHED", ltscale=S * .2, true_color=tc((150, 90, 40)), lineweight=25)
    m.out(LineString(G.RAIN_A), "W_OGR_FAKT", linetype="DASHED", ltscale=S * .2, true_color=tc((60, 150, 60)), lineweight=25)
    m.out(LineString(G.CABLES["K-F"]), "W_OGR_FAKT", linetype="DASHDOT", ltscale=S * .15, true_color=tc((200, 30, 30)))
    for c, p, t in [q for q in G.TREES if q[2][0] == "F" or q[2] == "A1"] + trees:
        if t[0] == "F" or t == "A1":
            m.fill(Point(p).buffer(RO.size(c, 10)[1] * 500), G.PLANTS[c][10], "W_OGR_ROSL")
        for y, kw in ((10, dict(lineweight=50)), (20, dict(linetype="DASHED", ltscale=S * .15)), (30, dict(linetype="DASHED2", ltscale=S * .08))):
            if y == 30 and t[0] == "F":
                continue
            m.out(Point(p).buffer(RO.size(c, y)[1] * 500, 32), "W_OGR_ROSL", true_color=tc((60, 100, 50)), **kw)
        m.fill(Point(p).buffer(100), (90, 70, 50))
    red = tc((200, 30, 30))
    if ok:
        m.out(unary_union([Point(p).buffer(76, cap_style=3) for p in ok]).simplify(40), "W_OGR_ROSL", true_color=tc((235, 120, 0)), lineweight=70)
    m.out(LineString([(WIN_AX, G.Y_104), (WIN_AX, 5400)]), "W_OGR_FAKT", linetype="CENTER", ltscale=S * .15, true_color=tc((60, 90, 200)))
    if v in ("W1", "W3"):
        m.out(LineString([(G.LAWN_AX, -3000), (G.LAWN_AX, 5400)]), "W_OGR_FAKT", linetype="CENTER", ltscale=S * .15, true_color=red)
    if v == "W1":
        m.out(LineString([(G.X_GE, G.Y_GN), (20830, G.Y_GN)]), "W_OGR_FAKT", linetype="CENTER", ltscale=S * .15, true_color=red)
    L.rect(msp, *m.T(win.bounds[:2]), *m.T(win.bounds[2:]), "W-OGR-NUM")
    sh.t(f"{v}  {nm}", px, py + 1.6, 2.4, "S-OPISY", "OPIS-B")
    sh.t(VERDICT[v], px + 157, py + 1.6, 2.2, "S-OPISY", "OPIS-B", "RIGHT")
    P = L.Placer(bounds=(*sh.m(px, py - 129), *sh.m(px + 157, py)), cell=500.0)
    for a, b in m.segs:
        P.add_segment(a, b, pad=0)
    lab = lambda s, p, pr, h=1.5, st="OPIS-W", **kw: PL.label(msp, P, [(s, h, st)], m.T(p), r=.35 * S, prefer=pr, **kw)
    for c, p, t in trees:
        lab({"D6": "świdośliwa Lamarcka", "D7": "'Robin Hill'"}[c], (p[0], p[1] + 250), [(0, 1), (1, 1), (1, 0)], 1.6, "OPIS-WB", leader=False)
    for c, p, t in G.TREES:
        if t[0] == "F":
            lab(f"grab {t}", (p[0], p[1] - 100), [(0, -1), (1, -1), (-1, -1)], leader=False)
    lab("oś okna 1.04", (WIN_AX, 2900 if v != "W2" else 2200), [(-1, 0), (-1, 1)], color=5)
    lab("zbiornik i właz szamba", (20100, 2300), [(0, -1), (1, -1)], color=8)
    lab("pokój 1.04", (16200, -4400), [(0, 0)], leader=False)
    if v == "W1":
        lab("oś trawnika", (G.LAWN_AX, 4700), [(1, 0), (1, 1)], color=1)
        lab("linia elewacji garażu", (12300, G.Y_GN), [(0, 1), (1, 1)], color=1)
        p = trees[0][1]
        PL.dim(msp, P, m.T((p[0] + 1900, G.Y_104)), m.T((p[0] + 1900, p[1])), 0, txt=f"{(p[1] - G.Y_104) / 1000:.2f}".replace(".", ","), h=1.5)
        PL.dim(msp, P, m.T((G.X_WE, -900)), m.T((beds[0].bounds[0], -900)), 0, txt=f"{(beds[0].bounds[0] - G.X_WE) / 1000:.2f}".replace(".", ","), h=1.5)
        PL.dim(msp, P, m.T((beds[0].bounds[2], -900)), m.T((20830, -900)), 0, txt=f"{(20830 - beds[0].bounds[2]) / 1000:.2f}".replace(".", ","), h=1.5)
    if v == "W1":
        lab("obrys: 11 warunków spełnione", (15500, -1650), [(0, 0)], 1.5, "OPIS-WB", color=30, leader=False)
    if v == "W2":
        lab("poszerzenie rabaty 3,6 × 1,5 m", (14300, 4100), [(0, -1), (-1, -1)])
        lab("korona i grab F2 rosną w siebie", (14600, 5750), [(-1, -1), (-1, 0)], 1.5, "OPIS-WB")
    if v == "W3":
        a, b = trees[0][1], trees[1][1]
        PL.dim(msp, P, m.T((a[0], -1250)), m.T((b[0], -1250)), 0, txt="3,20", h=1.5)
        lab("po ok. 17 latach korony się stykają", (G.LAWN_AX, 1500), [(0, 1), (1, 1)], 1.5, "OPIS-WB")


def street_view(msp, sh, px, py):
    """Widok od ulicy 1:100 (zachód po prawej): dom, graby i wybrane drzewo po 10, 20 i 30 latach. Bez perspektywy."""
    import e6_plan as PL
    import e6_syl as Y
    from e6_wej import column_pts
    tc = Y.tc
    q = Y.Sec(sh, msp, px, py, 75)
    X = lambda x: (22.6 - x / 1000)
    q.rect(X(17920), 4.28, X(6500), 7.18, (148, 152, 158), "W-OGR-BUD")
    q.rect(X(17920), 3.53, X(6500), 4.28, (120, 124, 130), "W-OGR-BUD")
    q.rect(X(G.X_E), -.1, X(6500), 3.53, (240, 239, 234), "W-OGR-BUD")
    q.rect(X(G.X_WE), -.1, X(G.X_GE), 2.30, (196, 160, 118), "W_OGR_FAKT")
    q.rect(X(13400), 0, X(12630), 2.30, (90, 120, 140), "W_OGR_FAKT")
    q.rect(X(11192), 0, X(10158), 2.30, (150, 110, 74), "W_OGR_FAKT")
    q.rect(X(15700), 0, X(14600), 2.30, (90, 120, 140), "W_OGR_FAKT")
    x = G.LAMB[0] / 1000
    for y, kw in ((10, dict(lineweight=40)), (20, dict(linetype="DASHED", ltscale=sh.S * .15, lineweight=25)), (30, dict(linetype="DASHED2", ltscale=sh.S * .08, lineweight=25))):
        h, w = RO.size("D6", y)
        zb = .28 * h
        pts = [(X(x * 1000) + w / 2 * math.sin(t) * (1 + .05 * math.sin(8 * t)), -.07 + (zb + h) / 2 + (h - zb) / 2 * math.cos(t)) for t in [i * math.pi / 28 for i in range(56)]]
        q.poly(pts, (186, 204, 150) if y == 10 else None, "W_OGR_ROSL", true_color=tc((60, 100, 50)), **kw)
        if y == 10:
            for s in (-1, -.5, 0, .5, 1):
                q.line((X(x * 1000) + s * .06 * w, -.07), (X(x * 1000) + s * .30 * w, h * .62), "W_OGR_ROSL", lineweight=35, true_color=tc((110, 92, 76)))
        q.line((X(x * 1000) + w * .16, h - .22), (9.35, h - .22), "W-OGR-WYM")
        q.txt(f"po {y} latach {h:.1f} × {w:.1f} m".replace(".", ","), 9.45, h - .30, 1.8, align="LEFT")
    for c, p, t in G.TREES:
        if t[0] == "F" and p[0] > 7000:
            h, w = RO.size("D3", 10)
            q.poly([(X(p[0]) + a, b) for a, b in column_pts(w, h)], (120, 156, 92), "W_OGR_ROSL", true_color=tc((70, 100, 56)))
    q.rect(X(22320), -.3, X(6500), 1.4, (72, 74, 78), "W-OGR-MALA")
    for x_ in (9900, 11180, 13400, 15650, 17900, 20100, 22100):
        q.rect(X(x_ + 240), -.3, X(x_), 1.5, (120, 122, 124), "W_OGR_FAKT")
    q.vdim(16.45, 0, 3.53, "3,53")
    q.vdim(16.85, 0, 7.18, "7,18")
    sh.t("WIDOK OD ULICY 1:75 — W1 po 10 (pełna), 20 i 30 latach (przerywane); zachód po prawej", px, py + 106, 2.4, "S-OPISY", "OPIS-B")


def sheet_13():
    import e6_plan as PL
    import e6_syl as Y
    import src
    S = 50.0
    doc, msp, sh = Y.sheet("E6-13", "Front: warianty drzewa ozdobnego", "Rev. H • cztery warianty na tych samych zasadach: odległości, widoki z 4 punktów, korona po 10, 20 i 30 latach, koszenie, serwis • plany 1:100, widok 1:75",
                           S, box(0, 0, 1000, 1000), 24, 384, "1:100, 1:75")
    R = summary()
    ok = allowed("D6", box(G.X_WE, G.Y_104 + 500, 20830, 5400), 150)
    for i, v in enumerate(G.FRONT):
        variant_plan(msp, sh, 24 + (i % 2) * 161, 384 - (i // 2) * 135, v, ok if v == "W1" else None)
    sh.t("Linia pełna: korona po 10 latach, przerywana: po 20, kropkowana: po 30. Brązowa: szambo i kanalizacja, zielona: rura deszczowa, czerwona kreska-kropka: kabel.", 24, 114.5, 1.8, "S-OPISY")
    lm = {v: [min((q[i] for q in R[v]["lim"].values()), key=lambda a: a[2] - a[1]) for i in range(11)] for v in ("W1", "W2", "W3")}
    f2 = lambda q: f"{q[2]:.2f}".replace(".", ",") + ("" if q[3] else "  NIE")
    PL.table(sh, 24, 110, [("Warunek dla pnia i korony [m]", 112), ("wymagane", 22), ("W1", 24), ("W2", 24), ("W3 (gorsze z pary)", 34)],
             [(a[0], ("≥ " + f"{a[1]:.2f}".replace(".", ",") if abs(a[1] - b[1]) < .01 and abs(a[1] - c[1]) < .01 else f"≥ {a[1]:.2f} (W3: {c[1]:.2f})".replace(".", ",")), f2(a), f2(b), f2(c)) for a, b, c in zip(lm["W1"], lm["W2"], lm["W3"])], h=1.95,
             title="11 WARUNKÓW ODLEGŁOŚCI")
    x = 352
    y = PL.table(sh, x, 388, [("Kryterium", 45), ("W1: jedno, na trawniku", 48), ("W2: jedno, w rabacie", 48), ("W3: para", 48), ("W4: bez drzewa", 39)], compare(R), h=2.0, title="PORÓWNANIE WARIANTÓW (OBLICZENIA Z MODELU)")
    y = sh.para("Widoki liczone promieniami z oka na 1,6 m do brył korony i domu. Korona świdośliwy jest półotwarta, więc „zasłania” oznacza obrys, a nie ścianę. Ubytek światła: część nieba za koroną, widziana ze środka okna.", x, y - 1, 1.95, 228, "S-OPISY") - 1.5
    y = PL.table(sh, x, y, [("Gatunek", 34), ("H [m]", 17), ("S [m]", 13), ("strefa", 12), ("pokrój", 43), ("ozdoba", 46), ("ocena na tym froncie", 63)], SPECIES, h=1.95, title="DOBÓR GATUNKU (WYMIARY WG KATALOGÓW)")
    y -= 2
    for t in ["Dlaczego W1: to jedyny wariant z drzewem, w którym z ulicy widać osobno trzy kolumny grabów i osobno szeroką koronę — do ok. 30. roku. Pień stoi na przecięciu osi trawnika (x 17,14) z linią elewacji garażu (y 0,38), 2,0 m w bok od osi okna 1.04. "
              "Z okna widać więc pnie z boku kadru, a na wprost pozostaje trawnik i rabata.",
              "Kompozycja jest celowo niesymetryczna: po zachodniej stronie wejścia stoi wysuwany garaż, po wschodniej niskie skrzydło. Drzewo równoważy garaż.",
              "Cena W1: pokój 1.04 traci część światła od północy (tabela). Pokój ma drugie okno od wschodu. Koronę co 3–4 lata prześwietlać i podkrzesać do 2 m.",
              "W2 odpada: w rabacie od ulicy nie ma ani jednego miejsca, w którym Lamarcka spełnia wszystkie warunki — blokują je grab F2, zbiornik, kanalizacja i ulica.",
              "W3 mieści się na styk: para jest czytelna przez kilkanaście lat, potem korony łączą się przed oknem 1.04, a lewe drzewo stoi prawie w jego osi."]:
        y = sh.para("• " + t, x, y, 2.05, 228, "S-OPISY") - 1.0
    street_view(msp, sh, 354, 98)
    print("E6-13: dolna krawędź kolumny", round(y, 1))
    PL.S = 100.0
    path = src.OUT / "E6-13.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for zone, nm in ((box(G.X_WE, G.Y_104 + 500, 20830, 5400), "trawnik"), (box(G.X_WE, 3900, 22300, 7222), "rabata od ulicy")):
        ok = allowed("D6", zone)
        print(nm, "D6 — punktów spełniających wszystko:", len(ok), (min(q[0] for q in ok), max(q[0] for q in ok), min(q[1] for q in ok), max(q[1] for q in ok)) if ok else "")
    best = max(((x, y) for x in range(13600, 20100, 100) for y in range(4300, 6900, 100)), key=lambda p: (sum(q[3] for q in limits("D6", p)), min(q[2] - q[1] for q in limits("D6", p))))
    print("najlepszy punkt w rabacie od ulicy", best, [(a[:40], round(c - b, 2)) for a, b, c, ok in limits("D6", best) if not ok])
    print("stare miejsce", [(a[:45], round(c - b, 2)) for a, b, c, ok in limits("D6", G.FRONT_OLD) if not ok], "oś", WIN_AX - G.FRONT_OLD[0])
    for v, r in summary().items():
        print("==", v, G.FRONT[v][0], {k: (round(q, 2) if q is not None else None) for k, q in r["mow"].items()})
        for t, l in r["lim"].items():
            print("  ", t, [(a[:34], f"{c:.2f}/{b:.2f}") for a, b, c, ok in l], "NIE:", [a[:40] for a, b, c, ok in l if not ok])
        print("   niebo w oknie 1.04 zasłonięte", {y: f"{100 * q:.0f}%" for y, q in r["sky"].items()})
        for e in EYES:
            print("  ", e, "kąt", [round(a) for a in r["ang"][e]], {y: {k: f"{100 * q:.0f}%" for k, q in d.items()} for y, d in r["view"][e].items()})
