# -*- coding: utf-8 -*-
"""CO-01 / CO-02: ogrzewanie i chłodzenie płaszczyznowe — rzut parteru i piętra 1:50 (A1)."""
import json
import math

from shapely.geometry import Polygon, box
from shapely.ops import polylabel

import base
import plant
import podlogowka as PD
import router
import sanlib as L

S = 50.0
GEN = L.GEN


def ring_polys(poly, T):
    """Pierścienie (spirala dwunitkowa) co T [m] — naprzemiennie zasilanie / powrót."""
    out = []
    k = 0
    step = T * 1000.0
    while True:
        g = poly.buffer(-(k + 0.5) * step, join_style=2)
        if g.is_empty or g.area < (step * 1.2) ** 2:
            break
        geoms = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for gg in geoms:
            if gg.area > (step * 1.2) ** 2:
                out.append((k, list(gg.exterior.coords)))
        k += 1
    return out


def table(sh, x, y, cols, rows, h=1.8, head_h=2.0, lead=1.55, layer="S-TABELA"):
    """Tabela na arkuszu (mm papieru); zwraca y dolnej krawędzi."""
    W = sum(w for _, w in cols)
    rh = h * lead + 0.8
    yy = y
    sh.rc(x, yy - rh, x + W, yy, layer)
    xx = x
    for name, w in cols:
        sh.t(name, xx + 0.8, yy - rh + 0.9, head_h * 0.85, layer, "OPIS-WB")
        xx += w
        sh.ln((xx, yy - rh), (xx, yy), layer)
    yy -= rh
    for row in rows:
        sh.rc(x, yy - rh, x + W, yy, layer)
        xx = x
        for (name, w), v in zip(cols, row):
            sh.t(str(v), xx + 0.8, yy - rh + 0.9, h * 0.9, layer, "OPIS-W")
            xx += w
            sh.ln((xx, yy - rh), (xx, yy), layer)
        yy -= rh
    return yy


LEG = [
    ("S-PETLE-Z", "pętla ogrzewania/chłodzenia — zasilanie (PE-Xa 16×2 z barierą EVOH)"),
    ("S-PETLE-P", "pętla — powrót"),
    ("S-CO-Z", "przewód rozdzielczy c.o. — zasilanie (PE-RT/Al/PE 32×3 lub 26×3, izolacja 9 mm)"),
    ("S-CO-P", "przewód rozdzielczy c.o. — powrót"),
    ("S-KONSTR", "podciąg wystający ponad płytę stropu (kolizja z warstwą posadzki) — tylko CO-02"),
]

NOTES = [
    "Ogrzewanie płaszczyznowe mokre: jastrych cementowy CT-C25-F4 grubości 45 mm nad rurą, rura PE-Xa 16×2 z barierą EVOH na płycie systemowej z wypustkami (np. Uponor Minitec/Tecce) lub mocowana takerem do EPS z folią rastrową.",
    "Pętle prowadzone ślimakowo (bifilarnie), zasilanie od strony ścian zewnętrznych i okien; min. 100 mm od ścian, 200 mm od pionów kanalizacyjnych i przewodów kominka.",
    "Dylatacje jastrychu: obwodowo taśma brzegowa 8 mm; pola ≤ 30 m² i bok ≤ 8 m; w progach drzwi; rura w osłonie peszel 0,3 m w miejscu dylatacji. Plan dylatacji uzgodnić z wykonawcą posadzek.",
    "Doprowadzenia pętli przez obce pomieszczenia w otulinie 6 mm (pas zbiorczy przy rozdzielaczu w otulinie 9 mm), nie bliżej niż 50 mm między przewodami.",
    "Pętla bez połączeń w jastrychu. Próba szczelności przed zalaniem: 6 bar / 24 h, w czasie wylewania jastrychu ciśnienie robocze 3 bar. Wygrzewanie jastrychu wg PN-EN 1264-4 (protokół) przed układaniem posadzek.",
    "Posadzki (decyzja D10): salon deska warstwowa klejona całą powierzchnią, R ≤ 0,10 m²K/W; pokoje panele laminowane dopuszczone do ogrzewania i chłodzenia, z podkładem R ≤ 0,03 m²K/W (łącznie ≤ 0,10); pozostałe gres.",
    "Chłodzenie pasywne (D3): tylko pętle oznaczone „ch.”; temp. zasilania ≥ punkt rosy + 2 K (czujniki RH w strefach chłodzonych); łazienki, WC, garaż, 1.03, 1.06 i 2.07 wyłączone z chłodzenia na listwach LS.",
    "Nastawy przepływu: przepływomierze rozdzielacza 0–2 l/min (CO01: 0–4 l/min); wartości w tabeli przy θz = 36 °C, θe = −22 °C. Regulacja jakościowa — krzywa grzewcza PC.",
]


def draw_manifolds(sh, msp, placer, floor):
    for mid, (r, front) in plant.CABINETS.items():
        if PD.MANIFOLD[mid]["floor"] != floor:
            continue
        x1, y1, x2, y2 = r
        L.rect(msp, x1, y1, x2, y2, "S-URZ", lineweight=50)
        L.line(msp, (x1, y1), (x2, y2), "S-URZ")
        placer.add_obstacle(x1 - 40, y1 - 40, x2 + 40, y2 + 40)
        n = len([l for l in LOOPS if l["man"] == mid])
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        LATER.append(lambda mid=mid, n=n, cx=cx, cy=cy: L.put_lines(
            msp, placer, [f"{mid} ({PD.MANIFOLD[mid]['ls']})", f"rozdzielacz {n} obw.", "szafka h 350–1050"],
            cx, cy, 300, S, h=2.2, prefer=[(-1, 0), (0, 1), (0, -1)]))


def draw_loops(sh, msp, placer, floor, grid):
    mloops = [l for l in LOOPS if PD.MANIFOLD[l["man"]]["floor"] == floor]
    # trasowanie doprowadzeń: najpierw pętle najdalsze
    order = sorted(mloops, key=lambda l: -l["Lf"])
    for l in order:
        if l["kind"] != "podłoga" or not l["polys"]:
            continue
        polys = [Polygon(p) for p in l["polys"]]
        main = max(polys, key=lambda p: p.area)
        target = grid.mask_poly(main)
        path = grid.route(PD.MANIFOLD[l["man"]]["xy"], target, turn=8.0, cong=6.0, width=1)
        l["_path"] = path
    for l in mloops:
        if l["kind"] == "podłoga":
            T = l["T"]
            for p in l["polys"]:
                poly = Polygon(p)
                L.pline(msp, list(poly.exterior.coords), "S-PETLE", lineweight=9)
                for k, pts in ring_polys(poly, T):
                    L.pline(msp, pts, "S-PETLE-Z" if k % 2 == 0 else "S-PETLE-P", close=True)
            path = l.get("_path")
            if path and len(path) > 1:
                a = router.offset_polyline(path, 30.0)
                b = router.offset_polyline(path, -30.0)
                L.pline(msp, a, "S-PETLE-Z")
                L.pline(msp, b, "S-PETLE-P")
                placer.add_polyline(path, pad=40)
        else:
            pass


def loop_labels(sh, msp, placer, floor):
    for l in LOOPS:
        if PD.MANIFOLD[l["man"]]["floor"] != floor or l["kind"] != "podłoga":
            continue
        main = max((Polygon(p) for p in l["polys"]), key=lambda p: p.area)
        c = polylabel(main, 50.0)
        lines = [f"{l['id']}  {l['zone']}{'  ch.' if l['cool'] else ''}",
                 f"T={int(l['T'] * 100)} cm  A={L.fmt(l['A'])} m²  L={l['L']:.0f} m",
                 f"Q={l['Q']} W  {l['flow']:.0f} l/h"]
        L.put_lines(msp, placer, lines, c.x, c.y, 50, S, h=1.9, prefer=[(0, 1), (1, 0), (-1, 0), (0, -1)])


def wall_loops(sh, msp, placer, floor):
    WALLPOS = {  # odcinek ściany z ogrzewaniem ściennym (x1,y1,x2,y2) — zygzak przy licu
        "1.05": [(17780.0, -9200.0, 17780.0, -8250.0), (16100.0, -7660.0, 17500.0, -7660.0)],
        "1.08": [(11720.0, -11500.0, 11720.0, -10800.0), (11720.0, -10250.0, 11720.0, -9950.0)],
        "2.03": [(7860.0, -6900.0, 7860.0, -6450.0), (11400.0, -8140.0, 12100.0, -8140.0)],
    }
    for l in LOOPS:
        if PD.MANIFOLD[l["man"]]["floor"] != floor or l["kind"] != "ściana":
            continue
        room = l["room"].split("+")[0]
        for x1, y1, x2, y2 in WALLPOS.get(room, []):
            n = int(max(abs(x2 - x1), abs(y2 - y1)) / 100)
            pts = []
            for i in range(n + 1):
                t = i / n
                x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                off = 60.0 if i % 2 else -60.0
                if abs(x2 - x1) < 1:
                    pts.append((x + off, y))
                else:
                    pts.append((x, y + off))
            L.pline(msp, pts, "S-PETLE-Z", lineweight=25)
        x1, y1, x2, y2 = WALLPOS[room][0]
        L.put_lines(msp, placer, [f"{l['id']} ogrzewanie ścienne", f"{L.fmt(l['A'])} m², rura 14×2 co 10 cm",
                                  f"h 0,3–2,0 m, Q={l['Q']} W, {l['flow']:.0f} l/h"],
                    (x1 + x2) / 2, (y1 + y2) / 2, 80, S, h=1.8, prefer=[(-1, 0), (1, 0), (0, 1)])


def mains(sh, msp, placer, floor, grid):
    """Przewody rozdzielcze c.o. z maszynowni do CO02 (parter) i CO03 (przez pion S1)."""
    from shapely.geometry import Point
    res = []
    if floor == 0:
        tgt = grid.mask_poly(Point(*PD.MANIFOLD["CO02"]["xy"]).buffer(250))
        p1 = grid.route(plant.EXIT_114, tgt, turn=10.0, cong=1.0, width=2)
        tgt2 = grid.mask_poly(Point(*plant.PION_S1["xy"]).buffer(200))
        p2 = grid.route((3300.0, -8700.0), tgt2, turn=10.0, cong=1.0, width=2)
        res = [("CO02", p1, "2 × PE-RT/Al/PE 26×3 (zas./pow.), izol. 9 mm"), ("pion S1", p2, "2 × 26×3 do CO03 (pion S1)")]
    else:
        tgt = grid.mask_poly(Point(*PD.MANIFOLD["CO03"]["xy"]).buffer(250))
        p = grid.route(plant.PION_S1["xy"], tgt, turn=10.0, cong=1.0, width=2)
        res = [("CO03", p, "2 × PE-RT/Al/PE 26×3, izol. 9 mm")]
    for name, path, opis in res:
        if not path:
            print("  !! brak trasy", name)
            continue
        a = router.offset_polyline(path, 45.0)
        b = router.offset_polyline(path, -45.0)
        L.pline(msp, a, "S-CO-Z")
        L.pline(msp, b, "S-CO-P")
        placer.add_polyline(path, pad=60)
        mid = path[len(path) // 2]
        LATER.append(lambda name=name, opis=opis, mid=mid: L.put_lines(msp, placer, [f"→ {name}", opis], mid[0], mid[1], 100, S, h=1.9))
    # pion S1
    x1, y1, x2, y2 = plant.PION_S1["box"]
    L.rect(msp, x1, y1, x2, y2, "S-URZ", lineweight=35)
    msp.add_circle(plant.PION_S1["xy"], 70, dxfattribs={"layer": "S-CO-Z"})
    placer.add_obstacle(x1, y1, x2, y2)
    LATER.append(lambda: L.put_lines(msp, placer, ["PION S1 (obudowa 350 × 260)", "c.o. 2×26, ZW 25, CWU 25, CYR 16",
                              "przepust w stropie 300 × 250 (uzgodnić z konstruktorem)"],
                plant.PION_S1["xy"][0], plant.PION_S1["xy"][1], 250, S, h=1.8, prefer=[(-1, 1), (-1, 0)]))


def room_tags(sh, msp, placer, floor):
    ozc = json.loads((GEN / "ozc.json").read_text(encoding="utf-8"))
    for name, r in ozc.items():
        if r["floor"] != floor:
            continue
        poly = Polygon(r["poly"])
        c = polylabel(poly, 50.0)
        rr = ROOMS_PD.get(name)
        extra = ""
        if name in PD.NO_LOOP:
            extra = "bez pętli"
        fin = {"gres": "gres", "panele": "panele", "deska": "deska warstw."}[r["fin"]]
        lines = [f"{name} {r['name']}", f"θi={r['ti']} °C  Φ={r['PHI']:.0f} W  {fin}"]
        if extra:
            lines.append(extra)
        L.put_lines(msp, placer, lines, c.x, c.y, 50, S, h=2.0, prefer=[(0, -1), (0, 1), (1, 0), (-1, 0)], leader=False)


def thermostats(msp, placer, floor):
    for k, (x, y) in plant.TS.items():
        if (floor == 0) != (k in ("TS01", "TS02", "TS03", "TS04", "TS05", "TS06", "TS07", "TS08", "TS09", "TS10", "TS17")):
            continue
        msp.add_circle((x, y), 90, dxfattribs={"layer": "S-ELEKTR"})
        L.text(msp, "T", (x, y), 110, "S-ELEKTR", "OPIS", "MIDDLE_CENTER")
        placer.add_obstacle(x - 100, y - 100, x + 100, y + 100)
        LATER.append(lambda k=k, x=x, y=y: L.put_lines(msp, placer, [k + (" [nowy]" if k == "TS17" else "")], x, y, 110, S, h=1.6, bold_first=False))


def side_panel(sh, floor, code):
    # tabele rozdzielaczy — prawa kolumna
    x0 = 440.0
    y = sh.H - 32.0
    mans = [m for m in PD.MANIFOLD if PD.MANIFOLD[m]["floor"] == floor]
    cols = [("Pętla", 22), ("Pom.", 24), ("Strefa", 16), ("Rodzaj", 16), ("T [cm]", 13), ("A [m²]", 15), ("L [m]", 13),
            ("Q [W]", 13), ("[l/h]", 13), ("[l/min]", 15), ("Δp [kPa]", 17), ("ch.", 9)]
    for m in mans:
        ls = sorted([l for l in LOOPS if l["man"] == m], key=lambda l: l["id"])
        sh.t(f"Rozdzielacz {m} ({PD.MANIFOLD[m]['room']}, {PD.MANIFOLD[m]['ls']}) — {len(ls)} obwodów, "
             f"Q = {sum(l['Q'] for l in ls)} W, V = {sum(l['flow'] for l in ls):.0f} l/h", x0, y, 2.5, "S-OPISY", "OPIS-B")
        y -= 3
        rows = [[l["id"], l["room"], l["zone"], l["kind"], int(l["T"] * 100), L.fmt(l["A"], 2), f"{l['L']:.0f}", l["Q"],
                 f"{l['flow']:.0f}", L.fmt(l["l_min"], 2), L.fmt(l["dp"], 1), "tak" if l["cool"] else "—"] for l in ls]
        y = table(sh, x0, y, cols, rows, h=2.0) - 7
    # bilans pomieszczeń
    ozc = json.loads((GEN / "ozc.json").read_text(encoding="utf-8"))
    sh.t("Bilans pomieszczeń (OZC wg PN-EN 12831, θe = −22 °C) i dobór płaszczyzn", x0, y, 2.5, "S-OPISY", "OPIS-B")
    y -= 3
    cols2 = [("Pom.", 14), ("Nazwa", 58), ("θi", 10), ("A [m²]", 15), ("Φ [W]", 14), ("q [W/m²]", 17), ("posadzka", 22),
             ("T [cm]", 13), ("θpow [°C]", 18), ("Qch [W]", 15)]
    rows = []
    for k in sorted(ozc):
        r = ozc[k]
        if r["floor"] != floor:
            continue
        pd = ROOMS_PD.get(k)
        rows.append([k, r["name"][:30], r["ti"], L.fmt(r["A"], 2), f"{r['PHI']:.0f}", L.fmt(r["q"], 1), r["fin"],
                     int(pd["T"] * 100) if pd else "—", L.fmt(pd["t_floor"], 1) if pd else "—", pd["Q_cool"] if pd and pd["Q_cool"] else "—"])
    y = table(sh, x0, y, cols2, rows, h=2.0) - 4
    tot = [r for r in ozc.values() if r["floor"] == floor]
    sh.t(f"Razem kondygnacja: Φ = {sum(r['PHI'] for r in tot):.0f} W" + (" (w tym garaż 12 °C)" if floor == 0 else ""),
         x0, y, 2.2, "S-OPISY", "OPIS-B")
    # legenda i uwagi — pod rzutem
    xl, yl = 24.0, 186.0
    sh.t("Legenda", xl, yl, 3.0, "S-OPISY", "OPIS-B")
    yl -= 6
    for lay, txt in LEG:
        if lay == "S-KONSTR" and floor == 0:
            continue
        sh.ln((xl, yl + 1.0), (xl + 14, yl + 1.0), lay)
        sh.t(txt, xl + 17, yl, 2.1, "S-OPISY")
        yl -= 4.8
    sh.t("T", xl + 6, yl, 2.1, "S-OPISY")
    sh.t("termostat strefy (PW elektryki rev2; TS17 — nowy, garaż)", xl + 17, yl, 2.1, "S-OPISY")
    yl -= 4.8
    sh.t("„ch.” — pętla w strefie chłodzonej (free-cooling)", xl + 17, yl, 2.1, "S-OPISY")
    xn, yn = 150.0, 186.0
    sh.t("Uwagi", xn, yn, 3.0, "S-OPISY", "OPIS-B")
    yn -= 5.5
    notes = list(NOTES)
    if floor == 0:
        notes += [f"{k}: {v}" for k, v in PD.NO_LOOP.items()]
    for n in notes:
        yn = sh.para("• " + n, xn, yn, 2.0, 280, "S-OPISY") - 1.0
    return y


ROOMS_PD = {}
LOOPS = []
LATER = []


def build(floor):
    global LOOPS, ROOMS_PD
    data = json.loads((GEN / "podlogowka.json").read_text(encoding="utf-8"))
    LOOPS, ROOMS_PD = data["loops"], data["rooms"]
    code = "CO-01" if floor == 0 else "CO-02"
    title = ("Ogrzewanie i chłodzenie płaszczyznowe — rzut parteru" if floor == 0 else
             "Ogrzewanie i chłodzenie płaszczyznowe — rzut piętra")
    doc, msp, rooms = base.load_base(floor)
    X0, Y0 = -1300.0 - 25.0 * S, -18300.0 - 196.0 * S
    sh = L.Sheet(msp, "A1", S, (X0, Y0), code, title,
                 subtitle="Pętle, doprowadzenia, rozdzielacze CO01–CO03, strefy LS; θz/θp = 36/≥28 °C przy θe = −22 °C; wymiary w mm",
                 scale_txt="1:50")
    plan_box = (X0 + 22 * S, Y0 + 92 * S, X0 + 432 * S, Y0 + 584 * S)
    placer = L.Placer(bounds=plan_box)
    for a, b in base.base_segments(msp):
        placer.add_segment(a, b)
    base.draw_axes(msp, S, floor)
    if floor == 1:
        base.draw_beams(msp, S, floor, which=("góra",))
        for opis, x1, y1, x2, y2, typ in base.BEAMS:
            if typ == "góra":
                placer.add_obstacle(x1, y1, x2, y2)
    grid = router.Grid(floor, allow_rects=plant.PASSAGES[floor])
    if floor == 1:
        for opis, x1, y1, x2, y2, typ in base.BEAMS:
            if typ == "góra":
                r1, c1 = grid.rc(x1 - 60, y2 + 60)
                r2, c2 = grid.rc(x2 + 60, y1 - 60)
                grid.free[r1:r2 + 1, c1:c2 + 1] = False
                grid.passable[r1:r2 + 1, c1:c2 + 1] = False
    LATER.clear()
    draw_manifolds(sh, msp, placer, floor)
    mains(sh, msp, placer, floor, grid)
    draw_loops(sh, msp, placer, floor, grid)
    wall_loops(sh, msp, placer, floor)
    thermostats(msp, placer, floor)
    for f in LATER:
        f()
    room_tags(sh, msp, placer, floor)
    loop_labels(sh, msp, placer, floor)
    if floor == 1:
        for opis, x1, y1, x2, y2, typ in base.BEAMS:
            if typ == "góra":
                L.put_lines(msp, placer, [opis.split(",")[0], "rury nie przechodzą nad podciągiem"], (x1 + x2) / 2, (y1 + y2) / 2, 150, S, h=1.8)
    side_panel(sh, floor, code)
    for e in msp:
        if e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            e.dxf.ltscale = S
    out = L.OUT / f"{code}.dxf"
    doc.saveas(out)
    print("zapisano", out, "okno", sh.window)
    return sh.window


if __name__ == "__main__":
    import sys
    for fl in ([int(a) for a in sys.argv[1:]] or [0, 1]):
        build(fl)
