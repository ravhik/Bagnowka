# -*- coding: utf-8 -*-
"""Arkusze E0 (DXF → CADCraft): E0-01 inwentaryzacja parteru, E0-02 piętra (A2 1:50), E0-03 teren (A2 1:150).
Podkład: K01/K02 (kopie W01/W02) w szarości, bez mebli W01; klasyfikacja ścian, otwory, elementy stałe, analizy E0."""
import json
import math

import ezdxf
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

import src
import wlib as L

S = 50.0
E0 = json.loads((src.DATA / "e0.json").read_text(encoding="utf-8"))
A = E0["analyses"]
TAN30 = math.tan(math.radians(30))

BASE_STYLE = {"A_Sciany_PB": ((90, 90, 90), 25), "A_Kreskowanie": ((215, 215, 215), 9), "A_Stolarka": ((120, 120, 120), 13),
              "A_Schody": ((150, 150, 150), 13), "A_Osie": ((200, 200, 200), 9)}
DROP = {"W_Tabele", "W_Numer_wyposazenia", "W_Numer_pomieszczenia", "TR-PION", "A_Wymiary", "REF-PION-W02", "K_Infrastruktura", "A_Osie",
        "W_Meble", "W_Sanitarne_AGD", "W_Rezerwy"}
DOOR_114 = (770.0, -9880.0, 1790.0, -9420.0)
CLS_COL = {"NOŚNA": (235, 120, 120), "DZIAŁOWA": (250, 215, 110), "NIEJASNA": (245, 160, 60), "STAŁY": (120, 120, 120), "LEKKA": (170, 215, 160)}


def load_base(floor):
    doc = ezdxf.readfile(str(src.PODKLAD[floor]))
    msp = doc.modelspace()
    labels = []
    for e in list(msp):
        lay = e.dxf.layer
        if lay == "W_Numer_pomieszczenia" and e.dxftype() == "TEXT":
            labels.append((e.dxf.text.strip(), (e.dxf.insert.x, e.dxf.insert.y)))
        if floor == 0 and lay == "A_Stolarka":       # drzwi zewn. 1.14 zlikwidowane (rev2 U1.3) — jak w PW IS
            t = e.dxftype()
            pts = ([(e.dxf.center.x, e.dxf.center.y)] if t == "ARC" else
                   [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)] if t == "LINE" else
                   [(p[0], p[1]) for p in e.get_points()] if t == "LWPOLYLINE" else [])
            if pts and all(DOOR_114[0] - 80 <= px <= DOOR_114[2] + 80 and -10600 <= py <= DOOR_114[3] + 120 for px, py in pts):
                msp.delete_entity(e)
                continue
        if lay in DROP:
            msp.delete_entity(e)
            continue
        if lay in BASE_STYLE:
            e.dxf.color = 256
            if e.dxf.hasattr("true_color"):
                e.dxf.discard("true_color")
            e.dxf.lineweight = -1
    for name, (rgb, lw) in BASE_STYLE.items():
        if name in doc.layers:
            lay = doc.layers.get(name)
            lay.rgb = rgb
            lay.dxf.lineweight = lw
    if floor == 0:
        x1, y1, x2, y2 = DOOR_114
        L.line(msp, (790.0, -9420.0), (1770.0, -9420.0), "A_Sciany_PB")
        L.rect(msp, x1, -9680.0, x2, -9440.0, "A_Sciany_PB")
    L.setup_doc(doc)
    return doc, msp, labels


def hatch_poly(msp, geom_, layer, rgb):
    gs = [geom_] if geom_.geom_type == "Polygon" else list(getattr(geom_, "geoms", []))
    for g in gs:
        if g.is_empty or g.area < 2000:
            continue
        h = msp.add_hatch(dxfattribs={"layer": layer})
        h.set_solid_fill(color=7, rgb=rgb)
        h.paths.add_polyline_path(list(g.exterior.coords)[:-1], is_closed=True)
        for i in g.interiors:
            h.paths.add_polyline_path(list(i.coords)[:-1], is_closed=True)


def base_obstacles(msp, placer):
    for e in msp:
        if e.dxf.layer not in ("A_Sciany_PB", "A_Stolarka", "A_Schody"):
            continue
        t = e.dxftype()
        if t == "LINE":
            placer.add_segment((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y))
        elif t == "LWPOLYLINE":
            pts = [(p[0], p[1]) for p in e.get_points()]
            if e.closed and pts:
                pts.append(pts[0])
            placer.add_polyline(pts)


LATER = []
PL = [None]


def tag(msp, placer, lines, xy, r=120, prefer=None, h=1.6, color=None, leader=True, rings=60, prio=1):
    sc = S
    LATER.append((prio, len(LATER), lambda: L.put_lines(msp, placer, lines, xy[0], xy[1], r, sc, h=h, prefer=prefer, color=color,
                                                         leader=leader, rings=rings)))


def flush():
    for _, _, fn in sorted(LATER, key=lambda t: (t[0], t[1])):
        fn()
    LATER.clear()


def reg_entity(e):
    """Rejestruje narysowaną geometrię jako przeszkodę dla etykiet."""
    pl = PL[0]
    t = e.dxftype()
    if t == "LINE":
        pl.add_segment((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y))
    elif t == "LWPOLYLINE":
        pts = [(p[0], p[1]) for p in e.get_points()]
        if e.closed and pts:
            pts.append(pts[0])
        pl.add_polyline(pts)
    elif t in ("CIRCLE", "ARC"):
        c, r = e.dxf.center, e.dxf.radius
        if r <= 400:
            pl.add_obstacle(c.x - r, c.y - r, c.x + r, c.y + r)
        else:
            n = 36
            pts = [(c.x + r * math.cos(2 * math.pi * i / n), c.y + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
            pl.add_polyline(pts)
    return e


def legend(sh, msp, floor, px0, py0):
    """Legenda i uwagi w prawej kolumnie (współrzędne papieru)."""
    y = py0
    sh.t("LEGENDA", px0, y, 3.2, "S-OPISY", "OPIS-B")
    y -= 7
    items = [(CLS_COL["NOŚNA"], "ściana nośna (SN1 24 cm / SN2 18 cm / żelbet) — nie przesuwać"),
             (CLS_COL["DZIAŁOWA"], "ściana działowa SD 12 cm — przesunięcie ≤ 30 cm"),
             (CLS_COL["NIEJASNA"], "ściana sprzeczna w źródłach (traktować jak nośną)"),
             (CLS_COL["LEKKA"], "ścianka lekka / GK / obudowa (W02, kolankowe)"),
             (CLS_COL["STAŁY"], "komin")]
    for rgb, txt in items:
        x1, y1 = sh.m(px0, y - 1.0)
        x2, y2 = sh.m(px0 + 7, y + 2.6)
        hatch_poly(msp, box(x1, y1, x2, y2), "S-OPISY", rgb)
        sh.t(txt, px0 + 9, y, 1.9, "S-OPISY")
        y -= 5.2
    sym = [("○ N60 / ○ W110", "nawiewnik / wywiewnik PW IS [m³/h]"), ("□ Z1, WC1…", "przybory PW IS (inst.json)"),
           ("•", "punkt elektryki rev2 (oprawy, sterowanie) — bez opisu"), ("▭ - - -", "podciąg (PW konstrukcji), spód / wierzch"),
           ("O1 1,70×1,40 hp 0,90", "okno: ID PB, szer. × wys., parapet od ±0,00 / posadzki"),
           ("D2 80 →1.02", "drzwi: typ PB, szer. w świetle, strona otwierania")]
    for a, b in sym:
        sh.t(a, px0, y, 1.9, "S-OPISY", "OPIS-B")
        sh.t(b, px0 + 38, y, 1.9, "S-OPISY")
        y -= 4.6
    if floor == 1:
        sh.t("- - - h = 1,20 / 1,90 / 2,10 / 2,50 m", px0, y, 1.9, "S-OPISY", "OPIS-B")
        sh.t("linie wysokości pod skosem 30°", px0 + 62, y, 1.9, "S-OPISY")
        y -= 4.6
    return y


NOTES = {
    0: ["UWAGI E0 — PARTER",
        "1. Podkład: W01 (K01.dxf); powierzchnie wg PB A01; ±0,00 = 154,00 m n.p.m.; spód stropu +2,80, nadproża +2,30.",
        "2. Klasyfikacja ścian: PB A01 (SN1/SN2/SD) + PW konstrukcji K-2; tabela E0_sciany.csv.",
        "3. Zrzut prania: pas wspólny x 11,70–12,14 (0,44 m); kandydat Ø300 w osi (11,92; −6,10) — WK-01, WS.",
        "4. Okno O1 kuchni: parapet +0,90 (pomiar A08) — K14: rekomendacja +1,05 (uzgodnienie z autorem PB).",
        "5. Ściana TV salonu (lico x 13,46): 4,88 m brutto, ≈3,07 m netto po kominku i miejscu na fikusa;",
        "   odległość oglądania ≈3,4 m: 85\" (zalec. 2,6–3,2 m) — dopuszczalna, 98\" (3,0–3,7 m) — optymalna.",
        "6. Pod schodami (bieg 37,8°): h ≥ 1,0 m dla x ≤ 8,27; h ≥ 1,5 m dla x ≤ 7,62; h ≥ 2,0 m dla x ≤ 6,98.",
        "7. Drzwi 1.14 zewn. zlikwidowane (rev2 U1.3) — rysowane jako zamurowanie.",
        "8. J1 (rev2) ≈0,14 m na płn. od osi stołu v1 — oś stołu w E2.",
        "9. Brak drzwi 1.06 → 1.05 (ścieżka master) i drzwi spiżarni — do E2 (R-16, R-17)."],
    1: ["UWAGI E0 — PIĘTRO",
        "1. Podkład: W02 (K02.dxf); posadzka piętra +3,23; sufit podwieszany 2,50 (PB A04); skosy 30°.",
        "2. Linie wysokości: płn. wg przekroju A-A (wektor), płd. wg rzędnych h= na A02, 2.06 wg A02 i C-C.",
        "3. Sauna 2.03: 210 × 130 mieści się w rezerwie W02 (h nad kabiną 2,50; przy łuku drzwi 2,20 m);",
        "   maks. obrys przy h ≥ 2,20 nad kabiną: ≈2,31 (x) × 2,00 (y), drzwi w ścianie płn. kabiny.",
        "4. Okna dachowe O10: 2 × w 2.03, 1 × w 2.04, 1 × w 2.06 (połać wsch.); 2.02 bez okna dachowego.",
        "5. RP1 stoi na ścianie płn. 2.07 (x 7,42–8,52), a nie na ścianie 2.06/2.07 — korekta faktu z briefu (R-12).",
        "6. 2.07 i 2.05 pod połacią płd. (symetria do płn. względem osi E, ±0,15 m): h 1,90 przy y −11,10, 1,20 przy y −12,31;",
        "   2.07: h ≥ 1,90 tylko w pasie y −11,0…−11,1 — wnęka ping-ponga wzdłuż ściany płn., kolizja z RP1 i CO03.",
        "   Płd. część holu 2.01 (y < −10,06) pod skosem lub obniżony sufit — weryfikacja przekrojem w E2.",
        "7. Parapety O8 = 0,30 m w pokojach dzieci — zabezpieczenie do 1,1 m (K25)."],
}


def floor_sheet(floor):
    doc, msp, labels = load_base(floor)
    num = "E0-01" if floor == 0 else "E0-02"
    title = "Inwentaryzacja — parter" if floor == 0 else "Inwentaryzacja — piętro"
    X0, Y0 = -2300.0, -19200.0
    sh = L.Sheet(msp, "A2", S, (X0, Y0), num, title,
                 "Stan istniejący dokumentacji (PB, PW konstrukcji, W01/W02, PW IS wyd. 0, PW elektryki rev2) — bez projektowania")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(418, 402)), cell=400.0)
    tb = sh.tb
    placer.add_obstacle(*sh.m(tb[0] - 2, tb[1] - 2), *sh.m(tb[2] + 2, tb[3] + 2))
    placer.add_obstacle(*sh.m(418, 10), *sh.m(590, 410))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))       # nagłówek arkusza
    base_obstacles(msp, placer)
    PL[0] = placer
    rooms = src.room_polys(floor)
    union_rooms = unary_union(list(rooms.values()))
    # --- ściany: klasyfikacja
    for w in E0["walls"]:
        if w[1] != floor:
            continue
        g = box(*w[3]).difference(union_rooms.buffer(-5))
        hatch_poly(msp, g, "W-SCIANY-NOSNE" if w[7] == "NOŚNA" else "W-SCIANY-DZIAL", CLS_COL[w[7]])
    # --- podciągi (parter)
    if floor == 0:
        for b in src.BEAMS:
            e = L.rect(msp, b[1], b[2], b[3], b[4], "W-PODCIAGI")
            e.dxf.ltscale = S * 0.5
            xm, ym = (b[1] + b[3]) / 2, (b[2] + b[4]) / 2
            tag(msp, placer, [b[0].split(",")[0], b[0].split(", ", 1)[1] if ", " in b[0] else ""], (xm, ym), r=150, h=1.5)
    # --- pomieszczenia
    for name, (x, y) in labels:
        if name not in src.OZC:
            continue
        row = next(r for r in E0["rooms"] if r[0] == name)
        h_txt = {"2.06": "h: skos 1,20–3,1", "2.07": "h: skos ≈1,9→0,9", "2.05": "h 2,50 / skos płd."}.get(name, "h " + row[6].split(";")[0].split(" ")[0])
        lines = [(f"{name} {row[1]}", 2.4, "OPIS-B"), (f"{row[4]:.2f} m² (PB)".replace(".", ","), 1.8, "OPIS"), (h_txt, 1.6, "OPIS")]
        tag(msp, placer, lines, (x, y), r=50, prefer=[(0, 0), (0, -1), (0, 1), (1, 0), (-1, 0)], leader=False, prio=0)
    # --- otwory
    ext = union_rooms.buffer(500, join_style=2)
    for o in E0["openings"]:
        if o["kond"] != floor or "zlikw" in o["typ"]:
            continue
        x, y = o["xy"]
        if " → " in o["room"]:
            to = o["room"].split(" → ")[1]
            txt = [(f"{o['id']} {o['w'] * 100:.0f} → {to}", 1.5, "OPIS-W")]
            tag(msp, placer, txt, (x, y), r=80, h=1.5, rings=40)
        else:
            dims = f"{o['w']:.2f}".replace(".", ",") + ("×" + f"{o['h']:.2f}".replace(".", ",") if o["h"] else "")
            hp = f" hp {o['hp']:.2f}".replace(".", ",") if o["hp"] else ""
            if o["typ"] == "okno dachowe":
                L.rect(msp, x - 390, y - 690, x + 390, y + 690, "W-OTWORY")
            out = (0, 1) if o["orient"] == "N" else (0, -1) if o["orient"] == "S" else (1, 0) if o["orient"] == "E" else (-1, 0)
            tag(msp, placer, [(f"{o['id']} {dims}{hp}", 1.6, "OPIS-WB")], (x, y), r=150,
                prefer=[out] if o["orient"] in "NSEW" else None, h=1.6)
    # --- elementy stałe
    for fe in E0["fixed"]:
        if fe[1] != floor or fe[0].startswith("Poz-") or "Schody" in fe[0]:
            continue
        x, y = fe[3], fe[4]
        msp.add_circle((x, y), 70, dxfattribs={"layer": "W-STALE"})
        short = fe[0].split(" (")[0].split(" —")[0]
        tag(msp, placer, [(short[:42], 1.5, "OPIS-W")], (x, y), r=90, h=1.5, color=6)
    # --- przybory i wentylacja PW IS
    for f in src.INST["fix"]:
        fl = 1 if f["room"].startswith("2.") else 0
        if fl != floor:
            continue
        x, y = f["xy"]
        L.rect(msp, x - 90, y - 90, x + 90, y + 90, "W-PRZYBORY")
        tag(msp, placer, [(f["id"], 1.5, "OPIS-W")], (x, y), r=110, h=1.5, color=3)
    for v in src.INST["vent"]:
        fl = 1 if v["pom"].startswith("2.") else 0
        if fl != floor:
            continue
        x, y = v["xy"]
        msp.add_circle((x, y), 110, dxfattribs={"layer": "W-WENT"})
        tag(msp, placer, [(f"{'N' if v['rodzaj'] == 'nawiew' else 'W'}{v['q']}", 1.5, "OPIS-W")], (x, y), r=130, h=1.5, color=4)
    # --- punkty rev2 (kropki)
    for p in src.rev2_points(floor=floor):
        if p["layer"] in ("E-OSW-PUNKTY", "E-OSW-STEROWANIE", "E-GNIAZDA", "E-LAN"):
            msp.add_circle(p["xy"], 35, dxfattribs={"layer": "W-ELEKTR"})
    # --- analizy
    an = "W-ANALIZA"
    if floor == 0:
        z = A["zrzut"]
        L.rect(msp, z["pas_x"][0], -8380, z["pas_x"][1], -4740, an).dxf.ltscale = S * 0.3
        L.rect(msp, *z["kandydat"], an)
        tag(msp, placer, [("ZRZUT 2.03 → 1.03 (kandydat E0)", 1.7, "OPIS-WB"), ("Ø300 w osi (11,92; −6,10), pas x 11,70–12,14", 1.5, "OPIS-W")],
            z["os"], r=260, prefer=[(-1, 0), (-1, 1)])
        t = A["tv"]
        xl = t["lico_x"] - 250
        L.line(msp, (xl, t["y_od"]), (xl, t["y_do"]), an)
        for yy in (t["y_od"], t["y_do"], t["y_od"] - (t["kominek"] + t["odstep"]) * 1000, t["y_do"] + t["roslina"] * 1000):
            L.line(msp, (xl - 120, yy), (xl + 120, yy), an)
        tag(msp, placer, [("ŚCIANA TV 1.09", 1.7, "OPIS-WB"), ("4,88 brutto / 3,07 netto", 1.5, "OPIS-W"),
                          ("98\" = 2,17 m + kolumny 2 × 0,35", 1.5, "OPIS-W"), ("odległość oglądania ≈3,4 m", 1.5, "OPIS-W")],
            (xl, (t["y_od"] + t["y_do"]) / 2), r=150, prefer=[(-1, 0)])
        sc = A["schody"]
        for xx, lab in ((sc["x_h1"], "h 1,0"), (sc["x_h15"], "h 1,5"), (sc["x_h2"], "h 2,0")):
            L.line(msp, (xx, -9578), (xx, -9850), an)
            tag(msp, placer, [(f"pod biegiem {lab}", 1.4, "OPIS-W")], (xx, -9850), r=60, prefer=[(0, -1)], h=1.4)
        j = A["j1"]
        L.line(msp, (j["stol_v1"][0] - 300, j["stol_v1"][1]), (j["stol_v1"][0] + 300, j["stol_v1"][1]), an)
        L.line(msp, (j["stol_v1"][0], j["stol_v1"][1] - 300), (j["stol_v1"][0], j["stol_v1"][1] + 300), an)
        tag(msp, placer, [("oś stołu v1 ≈(7,93; −11,63)", 1.5, "OPIS-W"), ("J1 rev2 (7,93; −11,49): Δ 0,14 m", 1.5, "OPIS-W")],
            j["stol_v1"], r=200, prefer=[(0, -1), (1, -1)])
        tag(msp, placer, [("K14: parapet O1 +0,90", 1.6, "OPIS-WB"), ("blat 90–91 → zalec. parapet +1,05", 1.5, "OPIS-W")],
            (2600, -11070), r=200, prefer=[(1, 0), (1, 1)])
    else:
        # linie wysokości pod skosem
        north = {1.20: -4570.0, 1.90: -5784.0, 2.10: -6130.0, 2.50: -6820.0}
        south = {h: 2 * -8440.0 - y for h, y in north.items()}      # połać płd. symetryczna względem kalenicy w osi E (A03)
        for h, y in north.items():
            e = L.line(msp, (2750, y), (17450, y), "W-SKOS")
            e.dxf.ltscale = S * 0.4
            tag(msp, placer, [(f"h {h:.2f}".replace(".", ","), 1.4, "OPIS-W")], (17300, y), r=40, prefer=[(1, 0), (-1, 1)], h=1.4, leader=False)
        for h, y in south.items():
            segs = [(13600, 17450)] + ([(2750, 9250)] if y < -10950 else [])
            for xa, xb in segs:
                e = L.line(msp, (xa, y), (xb, y), "W-SKOS")
                e.dxf.ltscale = S * 0.4
            tag(msp, placer, [(f"h {h:.2f}".replace(".", ","), 1.4, "OPIS-W")], (17300, y), r=40, prefer=[(1, 0), (-1, -1)], h=1.4, leader=False)
        for h, (xa, xb) in {1.20: (10206, 16692), 1.90: (11452, 15457), 2.10: (11799, 15110)}.items():
            for xx in (xa, xb):
                e = L.line(msp, (xx, -12950), (xx, -17150), "W-SKOS")
                e.dxf.ltscale = S * 0.4
            tag(msp, placer, [(f"h {h:.2f}".replace(".", ","), 1.4, "OPIS-W")], (xb, -16900), r=40, prefer=[(1, 0)], h=1.4, leader=False)
        L.line(msp, (13449, -12950), (13449, -17150), "W-SKOS")
        tag(msp, placer, [("kalenica 2.06 — h ≈3,05–3,13", 1.5, "OPIS-W")], (13449, -15000), r=60, prefer=[(1, 0)], h=1.5)
        s = A["sauna"]
        r130 = s["test_210x130"]["rect"]
        L.rect(msp, *r130, an)
        msp.add_arc((r130[0] + 1500, r130[3]), 650, 0, 90, dxfattribs={"layer": an})
        e = L.rect(msp, s["lico_zach"], s["lico_pld"], s["lico_zach"] + s["max_dlugosc"] * 1000, s["y_lim"], an)
        e.dxf.ltscale = S * 0.3
        tag(msp, placer, [("SAUNA 210 × 130 — mieści się", 1.7, "OPIS-WB"), ("drzwi od płn.: h przy łuku 2,20 m", 1.5, "OPIS-W"),
                          ("maks. obrys (h ≥ 2,20 nad kabiną): 2,31 × 2,00", 1.5, "OPIS-W")], ((r130[0] + r130[2]) / 2, (r130[1] + r130[3]) / 2),
            r=300, prefer=[(0, 1), (1, 1)])
        z = A["zrzut"]
        L.rect(msp, *z["kandydat"], an)
        tag(msp, placer, [("ZRZUT Ø300 → 1.03", 1.6, "OPIS-WB"), ("h sufitu 2,08 m", 1.5, "OPIS-W")], z["os"], r=260, prefer=[(1, 0), (1, 1)])
        d = A["207"]
        e = L.rect(msp, 7600, -11750, 9250, -11000, an)
        e.dxf.ltscale = S * 0.3
        tag(msp, placer, [("2.07: wnęka ping-ponga (E2)", 1.6, "OPIS-WB"), ("koliduje z RP1 i CO03 — WE/WS", 1.5, "OPIS-W")],
            (8400, -11400), r=250, prefer=[(0, -1), (-1, -1)])
        L.rect(msp, *d["rp1"], "W-STALE")
        L.rect(msp, *d["co03"], "W-STALE")
    for e in list(msp):
        if e.dxf.layer.startswith("W-") and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            reg_entity(e)
    flush()
    # --- legenda i uwagi
    y = legend(sh, msp, floor, 424, 398)
    y -= 4
    for i, ln in enumerate(NOTES[floor]):
        sh.t(ln, 424, y, 2.0 if i == 0 else 1.75, "S-OPISY", "OPIS-B" if i == 0 else "OPIS")
        y -= 4.8 if i == 0 else 3.9
    sh.t("Źródła: PB 26.08.2026 (A01–A08), PW K WL-26-001 (K-1…K-3), W01/W02, PW IS wyd. 0 (2026-12-09), PW elektryki rev2.", 424, y - 2, 1.6, "S-OPISY")
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path, sh.window


def site_sheet():
    doc = L.new_doc()
    msp = doc.modelspace()
    S3 = 150.0
    X0, Y0 = -5500.0 - 28 * S3, -32600.0 - 40 * S3
    sh = L.Sheet(msp, "A2", S3, (X0, Y0), "E0-03", "Inwentaryzacja — teren i infrastruktura ogrodu",
                 "Stan PW IS wyd. 0 i rev2 (położenia robocze) + decyzje inwestora z 2026-12-10 (bez projektowania)")
    global S
    S_old, S = S, S3
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(330, 402)), cell=1500.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))
    placer.add_obstacle(*sh.m(250, 90), *sh.m(590, 410))
    PL[0] = placer
    plot = src.SITE["PLOT"]
    L.pline(msp, plot, "S-TEREN", close=True, lineweight=50)
    fp = unary_union([P.buffer(260, join_style=2) for P in src.room_polys(0).values()]).buffer(190, join_style=2).buffer(-0.1)
    for g in ([fp] if fp.geom_type == "Polygon" else list(fp.geoms)):
        L.pline(msp, list(g.exterior.coords)[:-1], "S-TEREN", close=True, lineweight=50)
    tag(msp, placer, [("BUDYNEK (obrys zewn. ścian parteru)", 1.8, "OPIS-WB")], (9000, -8000), r=100, leader=False, prefer=[(0, 0)], prio=0)
    # narożniki 6 × 6 (decyzja 2026-12-10)
    sw = box(plot[3][0], plot[3][1], plot[3][0] + 6000, plot[3][1] + 6000)
    se = box(plot[2][0] - 6000, plot[2][1], plot[2][0], plot[2][1] + 6000)
    for g, lab in ((sw, "plac zabaw 6 × 6 (płd.-zach.)"), (se, "warzywnik + szklarnia 6 × 6 (płd.-wsch.)")):
        e = L.pline(msp, list(g.exterior.coords)[:-1], "W-ANALIZA", close=True)
        e.dxf.ltscale = S3 * 0.3
        c = g.centroid
        tag(msp, placer, [(lab, 1.8, "OPIS-WB")], (c.x, c.y), r=300, leader=False, prefer=[(0, 0)], prio=0)
    rows = []
    for k, xy in src.SITE["SONDY"].items():
        msp.add_circle(xy, 4000, dxfattribs={"layer": "S-URZ-ZAKR"}).dxf.ltscale = S3 * 0.3
        msp.add_circle(xy, 150, dxfattribs={"layer": "W-STALE"})
        circ = Point(xy).buffer(4000)
        ov = circ.intersection(sw).area / 1e6 + circ.intersection(se).area / 1e6
        rows.append((k, xy, ov))
        tag(msp, placer, [(f"{k} (obecnie)", 1.8, "OPIS-WB"), (f"strefa r 4 m; w narożniku 6×6: {ov:.1f} m²".replace(".", ","), 1.6, "OPIS-W")],
            xy, r=250, prefer=[(0, 1), (1, 1)])
    prop = {"SG1": (2000.0, -19000.0), "SG2": (10000.0, -22000.0), "SG3": (18000.0, -22000.0)}
    for k, xy in prop.items():
        msp.add_circle(xy, 4000, dxfattribs={"layer": "W-ANALIZA"}).dxf.ltscale = S3 * 0.2
        tag(msp, placer, [(f"{k}' wstępny test 2026-12-10", 1.6, "OPIS-W")], xy, r=200, prefer=[(0, -1), (-1, -1)])
    st = src.SITE
    msp.add_circle(st["RAIN_TANK"]["c"], st["RAIN_TANK"]["d"] / 2, dxfattribs={"layer": "W-STALE"})
    L.rect(msp, *st["CRATES"], "W-STALE")
    msp.add_circle(st["JAC"], 1100, dxfattribs={"layer": "W-ANALIZA"})
    t = st["TANK"]
    L.rect(msp, t["c"][0] - t["w"] / 2, t["c"][1] - t["h"] / 2, t["c"][0] + t["w"] / 2, t["c"][1] + t["h"] / 2, "W-STALE")
    L.pline(msp, [st["COLL"], st["SOL_IN"]], "S-SOL")
    L.line(msp, (st["WATER_X"], plot[0][1]), (st["WATER_X"], -8900), "S-WZ")
    for k, xy, txt in (("ZD", st["RAIN_TANK"]["c"], "ZD zbiornik deszczówki Ø2,2"), ("RZ", ((st["CRATES"][0] + st["CRATES"][2]) / 2, st["CRATES"][1]), "RZ skrzynki rozsączające"),
                       ("NAW", st["NAW"], "NAW studzienka 8 sekcji (PW IS)"), ("SO", st["SO"], "SO studzienka linii ogrodowej"),
                       ("JAC", st["JAC"], "jacuzzi — punkt roboczy PW IS (K13)"), ("SZ", t["c"], "zbiornik szczelny 10 m³"),
                       ("COLL", st["COLL"], "punkt zbiorczy rur solanki"), ("W", (st["WATER_X"], -2000), "przyłącze wody x = −3,5")):
        msp.add_circle(xy, 120, dxfattribs={"layer": "W-STALE"})
        tag(msp, placer, [(txt, 1.7, "OPIS-W")], xy, r=200)
    for f in src.INST["garden"]:
        msp.add_circle(f["xy"], 120, dxfattribs={"layer": "W-PRZYBORY"})
        tag(msp, placer, [(f"{f['id']} kran na słupku", 1.6, "OPIS-W")], f["xy"], r=200)
    for p in src.rev2_points("E-TEREN"):
        if p["id"] in ("UZIOM", "BW-S", "DZ-S", "SZ-R", "FO", "LIST", "DOL"):
            continue
        msp.add_circle(p["xy"], 90, dxfattribs={"layer": "W-ELEKTR"})
        tag(msp, placer, [(f"{p['id']} (rev2)", 1.5, "OPIS-W")], p["xy"], r=150, color=142)
    # kontrola wstępnego rzędu sond (kryteria PW IS S-01)
    tank = Point(st["RAIN_TANK"]["c"]).buffer(st["RAIN_TANK"]["d"] / 2)
    plotP = Polygon(plot)
    chk = []
    ks = list(prop)
    for k in ks:
        p = Point(prop[k])
        chk.append((k, p.distance(fp) / 1000, plotP.exterior.distance(p) / 1000, p.distance(tank) / 1000,
                    Point(prop[k]).buffer(4000).intersection(sw.union(se)).area / 1e6))
    spac = [math.dist(prop[ks[i]], prop[ks[i + 1]]) / 1000 for i in range(2)]
    naw_d = Point(prop["SG1"]).distance(Point(st["NAW"])) / 1000
    for e in list(msp):
        if e.dxf.layer.startswith(("W-", "S-TEREN", "S-SOL", "S-WZ", "S-URZ")) and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            reg_entity(e)
    flush()
    S = S_old
    y = 398
    sh.t("BILANS TERENU (PB Z01)", 255, y, 3.0, "S-OPISY", "OPIS-B"); y -= 6
    for ln in ["działka 1123 m² (≈28 × 40 m); zabudowa 252 m² (22,5 % < 30 %)", "utwardzenia ≈99 m² (8,8 %); pow. biologicznie czynna 771,8 m² (68,7 % > 40 %)",
               "zapas na nowe utwardzenia przy PBC ≥ 40 %: 771,8 − 449,2 = 322,6 m²", "woda gruntowa 1,0–1,4 m p.p.t.; piaski drobne/średnie, gliny (PW K)",
               "tarasy P153,98 / teren przy domu P153,53 (różnica ≈0,45 m)"]:
        sh.t(ln, 255, y, 1.9, "S-OPISY"); y -= 4.4
    y -= 3
    sh.t("SONDY PC — STAN OBECNY (PW IS S-01)", 255, y, 3.0, "S-OPISY", "OPIS-B"); y -= 6
    for k, xy, ov in rows:
        sh.t(f"{k} ({xy[0] / 1000:.1f}; {xy[1] / 1000:.1f}) — strefa r = 4 m w narożniku 6 × 6: {ov:.1f} m²".replace(".", ","), 255, y, 1.9, "S-OPISY"); y -= 4.4
    sh.t(f"rozstaw SG2–SG3 = {math.dist(src.SITE['SONDY']['SG2'], src.SITE['SONDY']['SG3']) / 1000:.2f} m (< 8 m wg S-01)".replace(".", ","), 255, y, 1.9, "S-OPISY"); y -= 7
    sh.t("WSTĘPNY RZĄD SOND BLIŻEJ BUDYNKU (test 2026-12-10, do E6)", 255, y, 3.0, "S-OPISY", "OPIS-B"); y -= 6
    for k, db, dg, dt, ov in chk:
        sh.t(f"{k}': od budynku {db:.1f} m, od granicy {dg:.1f} m, od ZD {dt:.1f} m, w narożnikach 6×6: {ov:.1f} m²".replace(".", ","), 255, y, 1.9, "S-OPISY"); y -= 4.4
    sh.t(f"rozstawy: {spac[0]:.2f} m i {spac[1]:.2f} m (kryterium ≥ 8 m); NAW 1,5 m od SG1' → przeniesienie NAW".replace(".", ","), 255, y, 1.9, "S-OPISY"); y -= 4.4
    sh.t("Strefy r = 4 m sięgają pasa tarasu — pergola i jacuzzi do sprawdzenia w E6.", 255, y, 1.9, "S-OPISY"); y -= 7
    sh.t("ROZBIEŻNOŚCI PW IS ↔ rev2 (położenia robocze)", 255, y, 3.0, "S-OPISY", "OPIS-B"); y -= 6
    for ln in ["NAW: PW IS (0,86; −19,92) — rev2 (−3,0; −19,0)", "DZ-P/ZD: PW IS (−2,9; −19,3) — rev2 (−4,0; −16,0)",
               "jacuzzi: PW IS (9,0; −24,0) — życzenie: przy tarasie salonu (K13)", "OG1–OG3, EL, ŚW1/2, ROB, GRUNT, BW, FT — położenia robocze rev2 (E01)"]:
        sh.t(ln, 255, y, 1.9, "S-OPISY"); y -= 4.4
    path = L.OUT / "E0-03.dxf"
    doc.saveas(str(path))
    return path, sh.window, dict(sondy_obecne=rows, test=chk, rozstawy=spac, naw=naw_d)


def main():
    res = {}
    for fl in (0, 1):
        p, w = floor_sheet(fl)
        res[p.stem] = dict(path=str(p), window=w, scale="1:50")
    p, w, chk = site_sheet()
    res[p.stem] = dict(path=str(p), window=w, scale="1:150", check=chk)
    (src.DATA / "e0_sheets.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in res.items():
        print(k, v["path"], [[round(a) for a in pt] for pt in v["window"]])
    print("teren:", json.dumps(chk, ensure_ascii=False, default=str)[:600])


if __name__ == "__main__":
    main()
