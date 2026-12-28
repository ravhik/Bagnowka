# -*- coding: utf-8 -*-
"""E6 — nawadnianie na dwóch arkuszach 1:50 (A0), rev. P (P-314): E6-05 zraszacze, zasięgi i pętle trawnika; E6-13 rury wszystkich sekcji, linie kroplujące w rzeczywistych trasach i detale.
Cała geometria pochodzi z e6_naw (build, mains, kroplowanie, wpiecia, przeguby): rysunek niczego nie dorysowuje „na oko”."""
import math
from collections import Counter

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import e6 as G
import e6_naw as N
import e6_plan as PL
import src
import wlib as L

S, tc, fz, label, table, fill = PL.S, PL.tc, PL.fz, PL.label, PL.table, PL.fill
KOL = PL.SEC_LINE
TLO = PL.SEC_RGB
F, O = "W_OGR_FAKT", "W-OGR-OPIS"
PE = {"S1": "PE 32", "S2": "PE 32", "S3": "PE 32", "S4": "PE 32", "S5": "PE 32", "S6": "PE 25"}


def podklad(num, title, sub):
    PL.MODE[0] = "pale"
    doc, msp, sh = PL.new_sheet(num, title, sub)
    PL.draw_base(msp, sh, textures=False)
    return doc, msp, sh


def nad(msp):
    PL.MODE[0] = "pale"
    PL.draw_structures(msp, under=False)
    PL.draw_fences(msp)
    PL.MODE[0] = "full"


def pie(msp, h, r=150):
    """Symbol zraszacza: kółko z wypełnionym wycinkiem w kierunku pracy."""
    x, y = h["xy"]
    PL.disc_fill(msp, (x, y), r, (255, 255, 255), raw=True)
    a0, a1 = h["face"] - h["arc"] / 2, h["face"] + h["arc"] / 2
    q = [(x, y)] + [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 16)), y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 16))) for i in range(17)]
    fill(msp, Polygon(q), KOL[h["sec"]], layer="W_OGR_ROSL", raw=True)
    msp.add_circle((x, y), r, dxfattribs={"layer": F, "true_color": tc((0, 0, 0)), "lineweight": 25})


def rura(msp, p, rgb, lw=50, **kw):
    L.pline(msp, [(q[0], q[1]) for q in p], F, true_color=tc(rgb), lineweight=lw, **kw)


def placer(msp, sh, hs):
    P = PL.make_placer(sh)
    for h in hs:
        P.add_obstacle(h["xy"][0] - 170, h["xy"][1] - 170, h["xy"][0] + 170, h["xy"][1] + 170)
    return P


def oslony(msp):
    out = {}
    for s, nm, x, y, d in N.przejscia():
        b = N.PASS_OK[nm][1].bounds
        fill(msp, box(b[0] - 200, y - 110, b[2] + 200, y + 110), (255, 255, 255), layer=F, raw=True)
        L.pline(msp, [(b[0] - 200, y - 110), (b[2] + 200, y - 110), (b[2] + 200, y + 110), (b[0] - 200, y + 110)], F, close=True, true_color=tc((60, 60, 60)), lineweight=35)
        out[(nm, y)] = ((b[0] + b[2]) / 2, y)
    return out


def zrodla(msp, P):
    fill(msp, G.NAW_BOX, (0, 70, 130), raw=True)
    PL.disc_fill(msp, G.ST, 250, (90, 160, 230), raw=True)
    msp.add_circle(G.ZD_C, G.ZD_R, dxfattribs={"layer": F, "true_color": tc((40, 120, 170)), "lineweight": 25, "linetype": "DASHED2", "ltscale": S * .15})
    msp.add_circle(G.ZD_C, 300, dxfattribs={"layer": "W-OGR-MALA"})
    label(msp, P, [("NAW", 1.8, "OPIS-WB"), ("6 zaworów, filtry", 1.4, "OPIS-W")], G.NAW, r=.6 * S, prefer=[(1, 0), (1, -1)])
    label(msp, P, [("ZD zbiornik 5 m³", 1.6, "OPIS-WB"), ("pompa DZ-P", 1.4, "OPIS-W")], G.ZD_C, r=.6 * S, prefer=[(1, -1), (0, -1)])
    label(msp, P, [("ST studnia", 1.6, "OPIS-WB")], G.ST, r=.5 * S, prefer=[(1, -1), (1, 0)])


def symbole(sh, msp, x, y, poz, title="OZNACZENIA"):
    """Legenda z rysowanymi symbolami; poz: [(funkcja(msp, x0, y0) w mm modelu, opis)]"""
    sh.t(title, x, y - 3.2, 2.4, "S-OPISY", "OPIS-B")
    y -= 6.4
    for f, txt in poz:
        f(msp, *sh.m(x, y + .7))
        w = L.wrap(txt, 1.45, 70)
        for i, s in enumerate(w):
            sh.t(s, x + 13, y - i * 2.1, 1.45, "S-OPISY")
        y -= 4.1 + 2.1 * (len(w) - 1)
    return y


def _seg(rgb, lw, **kw):
    return lambda m, x, y: rura(m, [(x, y), (x + 1000, y)], rgb, lw, **kw)


def mapa_opadu(sh, msp, px, py, skala):
    """Mapa opadu z symulacji co 0,2 m; klasy co 2 mm/h. px, py — lewy dolny róg w mm papieru."""
    from shapely import affinity
    X, Y, P_, M = N.evaluate(N.build())[2]
    x0, y0 = G.PLOT.bounds[0], G.PLOT.bounds[1]
    k = 100 / skala
    ox, oy = sh.m(px, py)
    T = lambda g: affinity.translate(affinity.scale(g, k, k, origin=(x0, y0)), ox - x0, oy - y0)
    fill(msp, T(G.PLOT), (246, 246, 246), layer="S-TABELA", raw=True)
    kl = [(0, 6, (244, 190, 120)), (6, 8, (250, 226, 150)), (8, 10, (205, 228, 150)), (10, 12, (140, 200, 130)), (12, 14, (90, 170, 150)), (14, 99, (60, 120, 170))]
    lawn = G.surfaces()[3]
    ile = []
    for a, b, rgb in kl:
        m = M & (P_ >= a) & (P_ < b)
        ile.append(m.sum() / M.sum())
        if m.any():
            g = unary_union([box(x - 101, y - 101, x + 101, y + 101) for x, y in zip(X[m], Y[m])]).buffer(3).buffer(-3)
            fill(msp, T(g.intersection(lawn)), rgb, layer="S-TABELA", raw=True)
    for g, c in ((G.BLD, (225, 225, 225)),):
        fill(msp, T(g), c, layer="S-TABELA", raw=True)
        L.pline(msp, list(T(g).exterior.coords)[:-1], "S-TABELA", close=True)
    L.pline(msp, list(T(G.PLOT).exterior.coords)[:-1], "S-TABELA", close=True)
    for h in N.build():
        q = T(Point(h["xy"]))
        PL.disc_fill(msp, (q.x, q.y), 38, (30, 30, 30), layer="S-TABELA", raw=True)
    w = (G.PLOT.bounds[2] - x0) * k / S
    yy = py + (G.PLOT.bounds[3] - y0) * k / S - 4
    sh.t("mm/h: część trawnika", px + w + 4, yy, 1.5, "S-OPISY", "OPIS-B")
    for (a, b, rgb), n in zip(kl, ile):
        yy -= 4.4
        p0, p1 = sh.m(px + w + 4, yy - .4), sh.m(px + w + 11, yy + 2.6)
        fill(msp, box(*p0, *p1), rgb, layer="S-TABELA", raw=True)
        sh.rc(px + w + 4, yy - .4, px + w + 11, yy + 2.6, "S-TABELA")
        sh.t((f"do {b}" if a == 0 else f"ponad {a}" if b == 99 else f"{a}–{b}") + f": {n * 100:.0f} %", px + w + 13, yy + .3, 1.4, "S-OPISY")
    return w


# ================================================================ E6-05
def sheet_05():
    hs = N.build()
    secs, ev, w = N.sections(hs)
    doc, msp, sh = podklad("E6-05", f"Nawadnianie: {len(hs)} zraszaczy i ich zasięgi",
                           "Łuki 90, 180 i 270° równoległe do krawędzi • zasięg żadnego zraszacza nie zachodzi na dom, taras, chodnik, podjazd, żwir ani plac zabaw • linie kroplujące: E6-13")
    lawn = G.surfaces()[3]
    pol = {"S1": box(-6000, -33000, N.X_S12, 2000), "S2": box(N.X_S12, -33000, 23000, -19400), "S5": box(13000, -19400, 23000, 7000)}
    PL.MODE[0] = "full"
    for s, b in pol.items():
        fill(msp, lawn.intersection(b), PL.pale(TLO[s], .42))
    nad(msp)
    for h in hs:
        rura(msp, list(N.sector(h, 60).exterior.coords), KOL[h["sec"]], 18)
    M = N.mains()
    for s in pol:
        rura(msp, M[s][0], KOL[s], 50)
        rura(msp, M[s][1], KOL[s], 50)
    for k, g in N.przeguby(hs).items():
        rura(msp, g.coords, KOL["S" + k[0]], 30)
    P = placer(msp, sh, hs)
    for s in pol:
        for p in M[s]:
            P.add_polyline(p, pad=0)
    zrodla(msp, P)
    for h in hs:
        pie(msp, h)
    for h in hs:
        a = math.radians(h["face"])
        c, s_ = round(math.cos(a)), round(math.sin(a))
        poza = [(-c, -s_), (-c, 0), (0, -s_), (c, s_), (c, 0), (0, s_)]
        label(msp, P, [(h["id"], 1.45, "OPIS-WB"), (f"{h['model']} {fz(h['R'], 1)} m", 1.2, "OPIS-W")], h["xy"], r=.24 * S, prefer=[q for q in poza if q != (0, 0)])
    for s, xy in (("S1", (-2560, -4300)), ("S1", (5400, -22300)), ("S2", (13000, -23600)), ("S5", (17000, 700)), ("S5", (19800, -8600))):
        label(msp, P, [(s, 3.4, "OPIS-WB")], xy, r=.1 * S, leader=False)
    PL.north(msp, sh, 306, 572)
    # --- kolumna opisów
    x = 322
    y = table(sh, x, 583, [("", 6), ("Trawnik", 36), ("szt.", 8), ("m³/h", 9), ("bar", 8), ("min", 8), ("", 9)],
              [(r["sec"], r["name"].replace("trawnik: ", ""), r["kind"].split()[0], fz(r["q"], 2), fz(r["need"], 1), fz(r["minutes"]), "co 2 dni") for r in secs if "straty" in r], h=1.35, title="SEKCJE ZRASZACZY (szczyt lata)")
    cn = Counter((h["model"], h["arc"]) for h in hs)
    rr = lambda m, a: [h["R"] for h in hs if (h["model"], h["arc"]) == (m, a)]
    y = table(sh, x, y - 3, [("Dysza (Hunter MP Rotator lub równoważna)", 46), ("łuk", 12), ("szt.", 10), ("zasięg m", 16)],
              [(m, f"{a}°", n, fz(min(rr(m, a)), 1) if min(rr(m, a)) == max(rr(m, a)) else f"{fz(min(rr(m, a)), 1)}–{fz(max(rr(m, a)), 1)}") for (m, a), n in sorted(cn.items())], h=1.35, title="DYSZE I ŁUKI")
    kd = lambda s, r=150: (lambda m, X, Y: pie(m, dict(xy=(X + 500, Y), face=90, arc=s, sec="S1"), r))
    y = symbole(sh, msp, x, y - 3, [
        (kd(90), "zraszacz wynurzalny, łuk 90° (wypełniona część = kierunek pracy)"), (kd(180), "zraszacz, łuk 180°"), (kd(270), "zraszacz, łuk 270°"),
        (_seg(KOL["S1"], 18), "granica zasięgu"), (_seg(KOL["S1"], 50), "pętla sekcji PE 32, 25 cm od krawędzi trawnika, gł. 0,30 m"),
        (_seg(KOL["S1"], 30), "przegub: rura elastyczna 16 mm z dwoma kolankami")])
    y = table(sh, x, y - 1, [("Równomierność opadu", 36), ("mm/h", 12), ("CU", 12), ("DU", 12), ("min", 12)],
              [(r[0], fz(r[2], 1), f"{r[3] * 100:.0f} %", f"{r[4] * 100:.0f} %", fz(r[5], 1)) for r in ev], h=1.35)
    bed = sum(h["xy"][0] in (-3950.0, 21230.0, 21100.0) for h in hs)
    rz = {r["sec"]: r["rozrzut"] for r in secs if r["rozrzut"] is not None}
    for t in ["CU ≥ 80 % i DU ≥ 70 % uchodzą za dobry wynik. Obliczenie co 0,2 m, bez wiatru: opad maleje liniowo od zraszacza do końca zasięgu. Po montażu sprawdzić kubeczkami.",
              "Poza trawnik trafia tylko woda na rabaty (" + fz(w["beds"] / w["total"] * 100) + " %). Na nawierzchniach, domu i za ogrodzeniem: 0. Przy wietrze powyżej ok. 3 m/s krople mogą dolecieć na chodnik, dlatego podlewanie jest o 3:30. Robot kosi poza godzinami podlewania.",
              f"{len(hs) - bed} zraszaczy stoi w trawniku 6 cm od krawędzi, wysunięcie 10 cm. {bed} przy wąskich pasach stoi w rabacie, 15–40 cm za obrzeżem, wysunięcie 30 cm: dysza sięga najmniej 2,5 m, a pasy mają 2,2–2,4 m. Rośliny sadzić co najmniej 30 cm od nich.",
              f"Różnica ciśnienia w pętli najwyżej {fz(max(rz.values()), 2)} bar. Głowice z regulatorem 2,8 bar i zaworem zwrotnym.",
              "Ustawienie: najpierw łuk (lewy brzeg stały), potem zasięg śrubą. Łuk ma iść dokładnie po krawędzi trawnika."]:
        y = sh.para("• " + t, x, y - 1.2, 1.4, 84, "S-OPISY")
    # --- mapa opadu
    sh.t("SPRAWDZENIE: MAPA OPADU 1:350", 24, 143.5, 2.4, "S-OPISY", "OPIS-B")
    mapa_opadu(sh, msp, 24, 24, 350)
    # współrzędne i nastawy
    rows = [(h["id"], h["model"], f"{h['arc']}°", fz(h["R"], 1), fz(h["xy"][0] / 1000, 2), fz(h["xy"][1] / 1000, 2)) for h in hs]
    k = 23
    for j in range(2):
        yt = table(sh, 136 + j * 49.5, 146, [("Nr", 7), ("dysza", 12), ("łuk", 7.5), ("m", 5.5), ("x", 7.5), ("y", 8.5)], rows[j * k:(j + 1) * k], h=1.3, title="WSPÓŁRZĘDNE I NASTAWY" if j == 0 else " ")
    sh.para("x, y [m] od osi 1/A domu; położenie można zmienić o ±10 cm wzdłuż krawędzi.", 136, yt - 3, 1.3, 98, "S-OPISY")
    path = src.OUT / "E6-05.dxf"
    L.zapisz(doc, path)
    return path


# ================================================================ E6-13
def linia_kropl(msp, l, rgb, co=400, r=26):
    rura(msp, l.coords, rgb, 18)
    n = int(l.length // co)
    for i in range(n + 1):
        q = l.interpolate(min(l.length, co / 2 + i * co))
        PL.disc_fill(msp, (q.x, q.y), r, rgb, layer=F, raw=True)


def slepa(msp, l, rgb, a=170, b=110, lw=25):
    """Rura bez emiterów: kreski rysowane jako odcinki, żeby były czytelne w każdej skali druku."""
    s = 0
    while s < l.length:
        q = [l.interpolate(s), l.interpolate(min(l.length, s + a))]
        L.line(msp, (q[0].x, q[0].y), (q[1].x, q[1].y), F, true_color=tc(rgb), lineweight=lw)
        s += a + b


def plukania():
    """Zawór płukania: w narożu rusztu najdalszym od wpięć."""
    out = []
    wp = {}
    for s, n, g in N.wpiecia():
        r = next(k for k in N.kroplowanie() if k["nazwa"] == n)
        wp.setdefault(n, [s, r, []])[2].append(Point(g.coords[-1]) if g is not None else Point(N.WPIECIA[n][0]))
    for n, (s, r, ps) in wp.items():
        g = unary_union(r["linie"] + r["slepe"])
        c = [p for o in r["obwody"] for p in o.coords if g.distance(Point(p)) < 5]
        if c:
            out.append((s, max(c, key=lambda p: min(Point(p).distance(q) for q in ps))))
    return out


def zawor_pl(msp, p, rgb, r=85):
    fill(msp, box(p[0] - r, p[1] - r, p[0] + r, p[1] + r), (255, 255, 255), layer=F, raw=True)
    L.pline(msp, [(p[0] - r, p[1] - r), (p[0] + r, p[1] - r), (p[0] + r, p[1] + r), (p[0] - r, p[1] + r)], F, close=True, true_color=tc(rgb), lineweight=35)
    L.line(msp, (p[0] - r, p[1] - r), (p[0] + r, p[1] + r), F, true_color=tc(rgb), lineweight=35)


def sheet_13():
    hs = N.build()
    secs, ev, w = N.sections(hs)
    R = {r["sec"]: r for r in secs}
    doc, msp, sh = podklad("E6-13", "Nawadnianie: rury i linie kroplujące",
                           "Rzeczywiste trasy: 6 sekcji od komory NAW • każda kropka to emiter • pod podjazdem, tarasem i placem zabaw nie ma żadnej rury • zasięgi zraszaczy: E6-05")
    PL.MODE[0] = "full"
    KR = N.kroplowanie()
    for r in KR:
        fill(msp, r["pole"].intersection(G.PLOT), PL.pale(TLO[r["sec"]], .30))
    nad(msp)
    M = N.mains()
    osl = oslony(msp)
    for r in KR:
        for l in r["linie"]:
            linia_kropl(msp, l, KOL[r["sec"]], 400 if r["sec"] != "S6" else 330)
        for l in r["slepe"]:
            slepa(msp, l, KOL[r["sec"]])
        for p, _ in r["drzewa"]:
            PL.disc_fill(msp, p, 110, (120, 85, 55), layer=F, raw=True)
    for s in ("S1", "S2", "S5", "S3", "S4", "S6"):
        for p in M[s]:
            rura(msp, p, KOL[s], 60)
    for s, n, g in N.wpiecia():
        if g is not None:
            rura(msp, g.coords, KOL[s], 40)
            PL.disc_fill(msp, g.coords[0], 62, KOL[s], layer=F, raw=True)
    for k, g in N.przeguby(hs).items():
        rura(msp, g.coords, KOL["S" + k[0]], 25)
    for s, p in plukania():
        zawor_pl(msp, p, KOL[s])
    P = placer(msp, sh, hs)
    for ps in M.values():
        for p in ps:
            P.add_polyline(p, pad=0)
    zrodla(msp, P)
    for h in hs:
        PL.disc_fill(msp, h["xy"], 80, (90, 90, 90), layer=F, raw=True)
    # opisy rur: (sekcja, punkt, kierunki)
    for s, xy, pr in (("S1", (-3550, -6900), [(1, 0)]), ("S1", (6500, -19660), [(0, -1)]), ("S2", (12500, -19660), [(0, -1)]), ("S2", (9230, -26200), [(1, 0)]), ("S5", (13690, -900), [(1, 0)]),
                      ("S5", (18950, -11000), [(1, 0)]), ("S3", (20830, -7700), [(-1, 0)]), ("S3", (16500, 5280), [(0, -1)]), ("S3", (12500, 2150), [(0, -1), (0, 1)]), ("S4", (1000, -31180), [(0, 1), (0, -1)]),
                      ("S4", (8600, -29330), [(0, 1)]), ("S4", (-2700, -11210), [(0, 1)]), ("S6", (21900, -27900), [(1, 0), (-1, 0)]), ("S1", (11600, -29060), [(0, 1)])):
        dn = "PE 20" if s == "S4" and xy[1] == -11210 else PE[s]
        label(msp, P, [(f"{s} • {dn}", 1.5, "OPIS-WB")], xy, r=.15 * S, prefer=pr)
    for (nm, _), xy in osl.items():
        label(msp, P, [("rura osłonowa Ø 50", 1.3, "OPIS-W")], xy, r=1.3 * S, prefer=[(0, -1), (0, 1)])
    ile = lambda n: fz(sum(l.length for r in KR if r["nazwa"] == n for l in r["linie"]) / 1000)
    for n, xy, nz in (("RE", (21450, -12300), "rabata wschodnia"), ("RF1", (18000, 6250), "rabata frontowa"), ("RF2", (12400, 3500), "rabata przy dojściu"), ("RISL", (9000, 3900), "wyspa"), ("RISL2", (8950, -900), "przy wejściu"),
                      ("RW", (-4900, -6200), "rabata zachodnia"), ("GAJ", (-3400, -27900), "gaj"), ("GAJ2", (-900, -30600), "gaj płd."), ("RS", (8600, -30500), "rabata południowa"), ("KBED", (700, -12500), "rabata przy kuchni"),
                      ("Ż1", (6000, -31750), "żywopłot"), ("truskawki", (14000, -30800), "truskawki"), ("borówki", (19500, -25490), "borówki")):
        label(msp, P, [(f"{nz}: {ile(n)} m", 1.35, "OPIS-W")], xy, r=.3 * S, prefer=[(-1, 0)] if n == "RE" else None)
    PL.north(msp, sh, 306, 572)
    # --- kolumna opisów
    x = 322
    y = table(sh, x, 583, [("", 6), ("Co podlewa", 38), ("m³/h", 9), ("bar", 7), ("min", 7), ("Kiedy", 17)],
              [(r["sec"], f"{r['name']} — {r['kind']}" + (f", {r['area']}" if "straty" not in r else ""), fz(r["q"], 2), fz(r["need"], 1), fz(r["minutes"]), r["every"]) for r in secs], h=1.35, title="SEKCJE (szczyt lata)")
    kol = KOL["S3"]
    y = symbole(sh, msp, x, y - 3, [
        (_seg(KOL["S1"], 60), "S1 pętla trawnika zachodniego, PE 32"), (_seg(KOL["S2"], 60), "S2 pętla trawnika wschodniego, PE 32"), (_seg(KOL["S5"], 60), "S5 pętla trawnika frontowego, PE 32"),
        (_seg(KOL["S3"], 60), "S3 zasilanie rabat wschodnich i frontowych, PE 32"), (_seg(KOL["S4"], 60), "S4 zasilanie rabat zachodnich i południowych, PE 32"), (_seg(KOL["S6"], 60), "S6 uprawy jadalne, PE 25"),
        (lambda m, X, Y: linia_kropl(m, LineString([(X, Y), (X + 1000, Y)]), kol, 330), "linia kroplująca 16 mm na ziemi pod korą; kropka = emiter"),
        (lambda m, X, Y: slepa(m, LineString([(X, Y), (X + 1000, Y)]), KOL["S4"]), "ta sama rura bez emiterów przy roślinach sucholubnych"),
        (lambda m, X, Y: (rura(m, [(X + 200, Y), (X + 800, Y)], kol, 40), PL.disc_fill(m, (X + 200, Y), 62, kol, layer=F, raw=True)), "wpięcie: trójnik i odcinek PE 20"),
        (lambda m, X, Y: zawor_pl(m, (X + 500, Y), kol), "zawór płukania w skrzynce Ø 16 cm"),
        (lambda m, X, Y: L.pline(m, [(X, Y - 90), (X + 1000, Y - 90), (X + 1000, Y + 90), (X, Y + 90)], F, close=True, true_color=tc((60, 60, 60)), lineweight=35), "rura osłonowa pod nawierzchnią"),
        (lambda m, X, Y: PL.disc_fill(m, (X + 500, Y), 80, (90, 90, 90), layer=F, raw=True), "zraszacz (opis na E6-05)")])
    st = {q: N.bilans_zrodla(secs, q) for q in (0.5, 1.0, N.WELL_Q)}
    y = table(sh, x, y - 1, [("Wydajność studni", 26), ("najniżej w zbiorniku", 32), ("pompa studni na dobę", 26)],
              [(f"{fz(q, 1)} m³/h", f"{fz(v[0], 1)} m³", f"do {fz(v[2], 1)} h") for q, v in st.items()], h=1.35, title="ŹRÓDŁO WODY: 3 TYGODNIE SUSZY")
    d, days, mins = N.water_day(secs)
    pe = {"PE 32": sum(R[s]["L"] for s in ("S1", "S2", "S3", "S4", "S5")) - 4.0, "PE 25": R["S6"]["L"], "PE 20": sum(g.length for *_, g in N.wpiecia() if g is not None) / 1000 + 4.0}
    y = table(sh, x, y - 3, [("Materiał", 60), ("ilość", 24)],
              [("rura PE 32 PN 10", f"{fz(pe['PE 32'])} m"), ("rura PE 25 PN 10", f"{fz(pe['PE 25'])} m"), ("rura PE 20, wpięcia rusztów", f"{fz(pe['PE 20'])} m"),
               ("linia kroplująca 16 mm, 1,6 l/h co 40 cm, z kompensacją", f"{fz(N.dl_kropl('S3') + N.dl_kropl('S4'))} m"), ("linia kroplująca 16 mm, 2,3 l/h co 33 cm, z kompensacją", f"{fz(N.dl_kropl('S6'))} m"),
               ("rura 16 mm bez emiterów", f"{fz(N.dl_kropl(None, True))} m"), ("zawory płukania", f"{len(plukania())} szt."), ("rura osłonowa Ø 50", f"3 szt., {fz(sum(q[4] + .4 for q in N.przejscia()), 1)} m")], h=1.35, title="MATERIAŁ (z rysunku, bez zapasu)")
    for t in [f"Woda: w szczycie lata średnio {fz(d, 1)} m³ na dobę, najwięcej {fz(st[1.0][1], 1)} m³. Największa sekcja {fz(max(r['q'] for r in secs), 2)} m³/h przy studni założonej na {fz(N.WELL_Q, 1)} m³/h.",
              f"Start 3:30, ok. {fz(mins)} min: jednego dnia S1 i S3, drugiego S2, S4 i S5; S6 codziennie. Czujnik GRUNT i prognoza deszczu wstrzymują S1–S5.",
              f"Pompa DZ-P {fz(N.PUMP_Q, 1)} m³/h przy {fz(N.PUMP_H, 1)} bar lub więcej.",
              "Trawnik: trzy zamknięte pętle. Rabaty: każdy ruszt jest zamknięty (obwód i rzędy wpięte z obu stron), więc woda dochodzi do emitera z dwóch kierunków.",
              "Przy pniu linia rozchodzi się w pętlę: przez pierwsze 3 lata drzewo dostaje z niej ok. 60 l tygodniowo.",
              "Szałwia, preriowiec, kosodrzewina: przez dwa pierwsze sezony kroplownik wpinany 2 l/h przy każdej, potem zaślepka.",
              "Studnia zawiedzie: wąż z kranu ZO2 do szyjki zbiornika, wylot nad wodą. Stałej rury z domu nie ma.",
              "Rury układać w jednym wykopie wzdłuż krawędzi trawnika, przed obrzeżem i nasadzeniami, co najmniej 0,5 m od pni. Zima: przedmuchać 2–3 bar, zawory płukania zostawić otwarte."]:
        y = sh.para("• " + t, x, y - 1.2, 1.4, 84, "S-OPISY")
    detale(sh, msp)
    path = src.OUT / "E6-13.dxf"
    L.zapisz(doc, path)
    return path


# ---------------------------------------------------------------- detale E6-13 (mm papieru A2, arkusz drukowany 2 ×)
class D:
    """Rysowanie detalu we współrzędnych rzeczywistych [mm]: początek w (px, py) papieru, skala druku 1:k (papier A2 = 1:2k)."""

    def __init__(self, sh, msp, px, py, k, title, w=101, h=59):
        self.sh, self.msp, self.k, self.o = sh, msp, 2 * k, (px, py)
        sh.t(title, px - w * 0, py + h - 2.6, 2.0, "S-OPISY", "OPIS-B")

    def p(self, x, y):
        return self.sh.m(self.o[0] + x / self.k, self.o[1] + y / self.k)

    def wyp(self, pts, rgb):
        fill(self.msp, Polygon([self.p(*q) for q in pts]), rgb, layer="W_OGR_WYP", raw=True)

    def pr(self, x0, y0, x1, y1, rgb, ob=True, lw=18):
        q = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        self.wyp(q, rgb)
        if ob:
            L.pline(self.msp, [self.p(*v) for v in q], F, close=True, true_color=tc((60, 60, 60)), lineweight=lw)

    def li(self, pts, rgb=(40, 40, 40), lw=25, **kw):
        L.pline(self.msp, [self.p(*q) for q in pts], F, true_color=tc(rgb), lineweight=lw, **kw)

    def ko(self, x, y, r, rgb, ob=True):
        PL.disc_fill(self.msp, self.p(x, y), r / self.k * S, rgb, layer="W_OGR_ROSL", raw=True)
        if ob:
            self.msp.add_circle(self.p(x, y), r / self.k * S, dxfattribs={"layer": F, "true_color": tc((40, 40, 40)), "lineweight": 18})

    def op(self, s, x, y, h=1.3, st="OPIS", al="LEFT", do=None):
        """Opis; do — punkt, do którego prowadzi odnośnik."""
        q = self.p(x, y)
        if do:
            w = L.text_width(s, L.hmin(h), st) * S
            d = self.p(*do)
            e = (q[0] - .5 * S, q[1] + .55 * S) if d[0] < q[0] else ((q[0] + w + .5 * S, q[1] + .55 * S) if d[0] > q[0] + w else (d[0], q[1] - .4 * S if d[1] < q[1] else q[1] + 1.8 * S))
            L.line(self.msp, d, e, F, true_color=tc((60, 60, 60)), lineweight=13)
        L.text(self.msp, s, q, L.hmin(h) * S, "S-OPISY", st, al)

    def wy(self, x0, x1, y, txt):
        a, b = self.p(x0, y), self.p(x1, y)
        L.line(self.msp, a, b, F, true_color=tc((0, 0, 0)), lineweight=13)
        for q in (a, b):
            L.line(self.msp, (q[0] - 35, q[1] - 35), (q[0] + 35, q[1] + 35), F, true_color=tc((0, 0, 0)), lineweight=25)
        L.text(self.msp, txt, ((a[0] + b[0]) / 2, a[1] + .4 * S), 1.3 * S, "S-OPISY", "OPIS", "BOTTOM_CENTER")


ZIEMIA, TRAWA, KORA, PIACH = (222, 206, 184), (140, 185, 95), (165, 120, 80), (240, 228, 196)


def _zraszacz(d, x, y0, hb, wys, rgb=(50, 50, 50)):
    d.pr(x - 28, y0 - hb, x + 28, y0, (90, 90, 90))
    d.pr(x - 9, y0, x + 9, y0 + wys, (200, 200, 200))
    d.pr(x - 14, y0 + wys, x + 14, y0 + wys + 22, rgb)


def detale(sh, msp):
    for a in ((22, 86, 125, 147), (127, 86, 230, 147), (22, 22, 125, 84), (127, 22, 230, 84)):
        sh.rc(*a, "S-TABELA")
    b, k3, k1 = (0, 70, 160), KOL["S3"], KOL["S1"]
    # D1 zraszacz przy nawierzchni 1:5
    d = D(sh, msp, 24, 87, 5, "D1  ZRASZACZ PRZY CHODNIKU 1:10")
    d.pr(0, 40, 300, 390, ZIEMIA, False); d.pr(300, 40, 970, 390, ZIEMIA, False)
    d.pr(0, 330, 235, 390, (190, 190, 190)); d.pr(0, 250, 235, 330, PIACH)
    d.pr(235, 190, 295, 385, (170, 170, 170))
    d.pr(295, 365, 970, 390, TRAWA, False)
    d.li([(295, 390), (970, 390)], (70, 120, 40), 25)
    _zraszacz(d, 355, 390, 180, 100)
    d.li([(355, 210), (355, 150), (420, 110), (530, 98)], (60, 60, 60), 80)
    d.ko(545, 98, 16, k1)
    for i in range(3):
        d.li([(372, 502 - i * 4), (560, 520 - i * 26), (760, 500 - i * 46)], (90, 160, 230), 13)
    d.wy(295, 355, 405, "6 cm"); d.wy(295, 545, 52, "25 cm")
    d.op("chodnik lub taras", 6, 300 + 100, 1.3)
    d.op("głowica z regulatorem 2,8 bar", 560, 540, 1.3)
    d.op("korpus Ø 57, wysunięcie 10 cm", 600, 300, 1.3, do=(383, 330))
    d.op("przegub: rura 16 mm, dwa kolanka", 600, 215, 1.3, do=(400, 122))
    d.op("pętla PE 32, gł. 30 cm", 600, 130, 1.3, do=(561, 100))
    # D2 rabata przy wąskim pasie 1:10
    d = D(sh, msp, 129, 87, 10, "D2  WĄSKI PAS: ZRASZACZ I LINIE W RABACIE 1:20")
    d.pr(0, 60, 1960, 640, ZIEMIA, False)
    d.pr(0, 615, 700, 640, TRAWA, False); d.pr(700, 480, 740, 645, (120, 120, 120)); d.pr(740, 590, 1960, 640, KORA, False)
    d.li([(580, 252), (580, 440), (1040, 440), (1040, 565)], KOL["S4"], 35)
    _zraszacz(d, 890, 640, 420, 300)
    d.li([(890, 220), (890, 170), (700, 150), (475, 150)], (60, 60, 60), 60)
    d.ko(450, 150, 22, k1); d.ko(580, 230, 22, KOL["S4"])
    for X in (1040, 1490, 1900):
        d.ko(X, 582, 20, KOL["S4"])
        d.li([(X - 60, 540), (X, 470), (X + 60, 540)], (90, 160, 230), 13)
    for i in range(3):
        d.li([(870, 965 - i * 10), (500, 985 - i * 50), (60, 890 - i * 80)], (90, 160, 230), 13)
    d.wy(740, 890, 700, "15"); d.wy(1040, 1490, 700, "do 50 cm")
    d.op("wysunięcie 30 cm, ponad rośliny", 1010, 900, 1.3, do=(905, 900))
    d.op("kora 5 cm na liniach kroplujących", 1010, 810, 1.3)
    d.op("trawnik", 30, 665, 1.3)
    d.op("wpięcie PE 20", 1120, 330, 1.3, do=(1040, 460))
    d.op("pętla S1", 30, 135, 1.3, do=(415, 150)); d.op("zasilanie S4", 30, 270, 1.3, do=(545, 235))
    # D3 schemat rusztu
    d = D(sh, msp, 24, 23, 25, "D3  RUSZT KROPLUJĄCY W RABACIE 1:50", h=61)
    X0, X1, Y0, Y1 = 250, 4700, 500, 2000
    d.pr(X0 - 200, Y0 - 200, X1 + 200, Y1 + 200, PL.pale(TLO["S3"], .3))
    c, r = (1700, 1250), 550
    ob = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, Y0)]
    def lk(pts):
        l = LineString(pts)
        d.li(pts, k3, 25)
        for i in range(int(l.length // 400) + 1):
            q = l.interpolate(min(l.length, 200 + 400 * i))
            d.ko(q.x, q.y, 34, k3, False)
    lk(ob)
    for yy in (1000, 1500):
        dx = math.sqrt(r * r - (yy - c[1]) ** 2)
        lk([(X0, yy), (c[0] - dx, yy)]); lk([(c[0] + dx, yy), (3100, yy)]); lk([(4300, yy), (X1, yy)])
        for i in range(8):
            d.li([(3130 + 150 * i, yy), (3220 + 150 * i, yy)], k3, 25)
    lk(list(Point(c).buffer(r, 24).exterior.coords))
    d.ko(*c, 110, (120, 85, 55))
    for q in ((3400, 1000), (3900, 1000), (3600, 1500), (4100, 1500)):
        d.li([q, (q[0] + 60, q[1] + 170)], (90, 90, 90), 18); d.ko(q[0] + 60, q[1] + 190, 45, (225, 120, 20))
    d.li([(X0 - 220, 230), (X1 + 200, 230)], k3, 80)
    d.li([(700, 230), (700, Y0)], k3, 50); d.ko(700, 230, 60, k3); d.ko(700, Y0, 50, k3)
    zawor_pl(msp, d.p(X1, Y1), k3, 60)
    d.op("obwód 20 cm od krawędzi, rzędy najwyżej co 50 cm", 250, 2330, 1.3)
    d.op("zawór płukania", 3750, 2330, 1.3, do=(X1 - 40, Y1 + 90))
    d.op("przewód sekcji PE 32, trójnik i wpięcie PE 20", 850, 320, 1.3)
    d.op("kroplowniki wpinane", 3080, 730, 1.3)
    # D4 schemat komory NAW
    d = D(sh, msp, 129, 23, 10, "D4  KOMORA NAW: SCHEMAT (bez skali)", h=61)
    def zaw(x, y, rgb, txt):
        d.wyp([(x - 40, y - 28), (x, y), (x - 40, y + 28)], rgb); d.wyp([(x + 40, y - 28), (x, y), (x + 40, y + 28)], rgb)
        d.li([(x - 40, y - 28), (x + 40, y + 28), (x + 40, y - 28), (x - 40, y + 28), (x - 40, y - 28)], (30, 30, 30), 18)
        d.li([(x, y), (x, y + 38)], (30, 30, 30), 18); d.pr(x - 18, y + 38, x + 18, y + 66, (255, 255, 255))
    d.li([(60, 330), (60, 620), (700, 620)], b, 50)
    d.ko(60, 270, 60, (255, 255, 255)); d.wyp([(25, 235), (95, 235), (60, 325)], b)
    d.op("DZ-P w zbiorniku", 0, 150, 1.3)
    d.pr(150, 580, 250, 660, (255, 255, 255)); d.li([(150, 580), (250, 660)], b, 18)
    d.op("filtr 120 mesh", 110, 520, 1.3)
    for X in (120, 285):
        d.li([(X, 620), (X, 690)], b, 18); d.ko(X, 720, 30, (255, 255, 255))
    d.op("manometry", 110, 780, 1.3)
    d.li([(400, 620), (400, 690)], b, 25); d.ko(400, 760, 70, (190, 215, 240)); d.op("24 l", 365, 850, 1.3)
    d.li([(500, 620), (500, 540)], b, 25); zawor_pl(msp, d.p(500, 520), b, 50); d.op("spust i sprężarka", 330, 430, 1.3)
    d.li([(700, 160), (700, 1020)], b, 70)
    n = 0
    for s, t in (("S1", "trawnik zach."), ("S2", "trawnik wsch."), ("S5", "trawnik front"), ("S3", "rabaty wsch."), ("S4", "rabaty zach."), ("S6", "jadalne")):
        yy = 980 - n * 150
        d.li([(700, yy), (1560, yy)], KOL[s], 60)
        zaw(830, yy, KOL[s], s)
        if s in ("S3", "S4", "S6"):
            d.pr(950, yy - 32, 1090, yy + 32, (255, 255, 255)); d.op("1,5 bar", 962, yy - 11, 1.2)
        d.op(f"{s} {t}", 1590, yy - 13, 1.3, "OPIS-B")
        n += 1
    d.op("zawory 24 V AC", 760, 1075, 1.3)


def main():
    for f in (sheet_05, sheet_13):
        print(f())


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
