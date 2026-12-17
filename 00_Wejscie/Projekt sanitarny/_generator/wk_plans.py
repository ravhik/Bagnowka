# -*- coding: utf-8 -*-
"""WK-01 / WK-02: instalacja wodociągowa (ZW, CWU, cyrkulacja) i kanalizacja sanitarna — rzuty 1:50 (A1)."""
import json

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polylabel

import base
import co_plans as CP
import plant
import router
import sanlib as L

S = 50.0
GEN = L.GEN
SRC_WATER = (2600.0, -8650.0)      # rozdział wody w 1.14 (za zmiękczaczem / mieszaczem CWU) — patrz T-01

# kanalizacja: kolektory podposadzkowe (łamane, mm) i spadki
KA = [(17250.0, -10450.0), (16150.0, -10450.0), (16150.0, -9450.0), (13100.0, -9450.0), (11800.0, -9450.0),
      (11800.0, -5150.0), (11900.0, -5150.0), (11900.0, -5000.0)]
KB = [(420.0, -5700.0), (420.0, -7000.0), (2000.0, -7000.0), (2000.0, -9150.0), (11800.0, -9150.0)]
EXIT = [(11900.0, -5000.0), (11900.0, -3300.0), (12300.0, -3300.0)]
S1_STUD = (12300.0, -3300.0)
KS1 = (11900.0, -5000.0)
FL2 = [(9610.0, -4800.0), (9610.0, -4400.0), (11900.0, -4400.0), (11900.0, -5000.0)]   # WC3 -> KS1 za ścianką kolankową (przestrzeń instalacyjna)
FL2B = [(11650.0, -8050.0), (12040.0, -8050.0), (12040.0, -5000.0), (11900.0, -5000.0)]   # natrysk N2 -> KS1 (w warstwie posadzki)
FL2C = [(8000.0, -5950.0), (8000.0, -5250.0), (9610.0, -5250.0), (9610.0, -4800.0)]       # umywalka U3 -> podejście WC3
FL2D = [(11060.0, -5000.0), (11060.0, -4400.0)]                                           # wanna -> przewód WC3–KS1


def nearest_on(path, xy):
    ls = LineString(path)
    p = ls.interpolate(ls.project(Point(xy)))
    return (p.x, p.y)


def ortho(a, b, first="x"):
    if first == "x":
        return [a, (b[0], a[1]), b]
    return [a, (a[0], b[1]), b]


def build(floor):
    data = json.loads((GEN / "inst.json").read_text(encoding="utf-8"))
    code = "WK-01" if floor == 0 else "WK-02"
    title = ("Instalacja wodociągowa i kanalizacja sanitarna — rzut parteru" if floor == 0 else
             "Instalacja wodociągowa i kanalizacja sanitarna — rzut piętra")
    doc, msp, rooms = base.load_base(floor)
    X0, Y0 = -1300.0 - 25.0 * S, -18300.0 - 196.0 * S
    sh = L.Sheet(msp, "A1", S, (X0, Y0), code, title,
                 subtitle="Woda zimna (zmiękczona), CWU 55 °C z cyrkulacją, kanalizacja podposadzkowa i podejścia; wymiary w mm",
                 scale_txt="1:50")
    placer = L.Placer(bounds=(X0 + 22 * S, Y0 + 92 * S, X0 + 432 * S, Y0 + 584 * S))
    for a, b in base.base_segments(msp):
        placer.add_segment(a, b)
    base.draw_axes(msp, S, floor)
    grid = router.Grid(floor, allow_rects=plant.PASSAGES[floor],
                       extra_block=[(1900.0, -6600.0, 7550.0, -100.0), (100.0, -5300.0, 1900.0, -100.0)] if floor == 0 else [])
    later = []
    fixes = [f for f in data["fix"] if (f["room"].startswith("2.")) == (floor == 1)]
    # ---------------- kanalizacja
    if floor == 0:
        for path, lab in ((KA, "KA Ø110 PVC-U, i = 2 %"), (KB, "KB Ø110 PVC-U, i = 2 % (kuchnia, 1.14, garaż)"),
                          (EXIT, "Ø160 PVC-U, i = 1,5 % → studzienka S1 Ø425 (S-01)")):
            L.pline(msp, path, "S-KAN-POD", lineweight=50)
            placer.add_polyline(path, pad=60)
            m = path[len(path) // 2]
            later.append(lambda m=m, lab=lab: L.put_lines(msp, placer, [lab], m[0], m[1], 100, S, h=1.9, bold_first=False))
        for f in fixes:
            if not f["du"]:
                continue
            if f["id"] in ("PR1", "ZG1", "WP1"):
                tgt = (11800.0, f["xy"][1])
                pts = [tuple(f["xy"]), tgt]
            elif f["id"] in ("Z1", "ZM1", "WP2", "ZG2"):
                tgt = nearest_on(KB, f["xy"])
                pts = ortho(tuple(f["xy"]), tgt, "y" if f["id"] in ("Z1", "ZM1") else "x")
            else:
                tgt = nearest_on(KA, f["xy"])
                pts = ortho(tuple(f["xy"]), tgt, "x")
            L.pline(msp, pts, "S-KAN-POD", lineweight=35)
        # studzienka S1 (zewn.)
        msp.add_circle(S1_STUD, 212.0, dxfattribs={"layer": "S-KAN"})
        later.append(lambda: L.put_lines(msp, placer, ["S1 studzienka Ø425 PP", "→ zbiornik szczelny 10 m³ (S-01)"],
                                         S1_STUD[0], S1_STUD[1], 260, S, h=1.9, prefer=[(1, 0), (0, 1)]))
    else:
        for path in (FL2, FL2B, FL2C, FL2D):
            L.pline(msp, path, "S-KAN", lineweight=35)
            placer.add_polyline(path, pad=50)
        later.append(lambda: L.put_lines(msp, placer, ["WC3 → KS1: Ø110, i = 2 %, w przestrzeni instalacyjnej", "za ścianką kolankową (na płycie stropu)"],
                                         10300.0, -4400.0, 100, S, h=1.8, prefer=[(0, 1)]))
        later.append(lambda: L.put_lines(msp, placer, ["N2 → KS1: Ø50, i = 2 %, w warstwie posadzki", "(styropian 14 cm — wycięcie pod rurę)"],
                                         12000.0, -6500.0, 100, S, h=1.8, prefer=[(1, 0)]))
    # pion KS1
    msp.add_circle(KS1, 90.0, dxfattribs={"layer": "S-KAN", "lineweight": 50})
    msp.add_circle(KS1, 40.0, dxfattribs={"layer": "S-KAN"})
    placer.add_obstacle(KS1[0] - 120, KS1[1] - 120, KS1[0] + 120, KS1[1] + 120)
    later.append(lambda: L.put_lines(msp, placer, ["KS1 Ø110", "wywiewka Ø110 ponad dach" if floor == 1 else "rewizja h 30 cm, obudowa GK"],
                                     KS1[0], KS1[1], 150, S, h=2.0, prefer=[(-1, 0), (-1, -1)]))
    # ---------------- woda: trasy od rozdziału w 1.14 (parter) lub od pionu S1 (piętro)
    src = SRC_WATER if floor == 0 else plant.PION_S1["xy"]
    order = sorted([f for f in fixes if f["zw"]], key=lambda f: -abs(f["xy"][0] - src[0]) - abs(f["xy"][1] - src[1]))
    paths = {}
    for f in order:
        tgt = grid.mask_poly(Point(*f["xy"]).buffer(160))
        p = grid.route(src, tgt, turn=8.0, cong=5.0, width=1)
        if not p:
            print("  !! brak trasy wody do", f["id"])
            continue
        paths[f["id"]] = p
        L.pline(msp, router.offset_polyline(p, 25.0), "S-WZ")
        if f["cw"]:
            L.pline(msp, router.offset_polyline(p, -25.0), "S-CWU")
        placer.add_polyline(p, pad=40)
    # cyrkulacja: do najdalszych punktów gałęzi
    for fid in (("N1", "U2") if floor == 0 else ("N2", "U3")):
        if fid in paths:
            L.pline(msp, router.offset_polyline(paths[fid], -65.0), "S-CYR")
    # ---------------- przybory
    for f in fixes:
        x, y = f["xy"]
        msp.add_circle((x, y), 110.0, dxfattribs={"layer": "S-ARMATURA", "lineweight": 35})
        placer.add_obstacle(x - 130, y - 130, x + 130, y + 130)
        media = "+".join([m for m, on in (("ZW", f["zw"]), ("CWU", f["cw"])) if on]) or "—"
        kan = f"kan. Ø{f['dn']}" if f["dn"] else ""
        later.append(lambda f=f, x=x, y=y, media=media, kan=kan: L.put_lines(
            msp, placer, [f"{f['id']} {f['opis'][:44]}", f"{media}  {kan}  h {f['h']} cm"], x, y, 140, S, h=1.8))
    # ---------------- elementy parteru
    if floor == 0:
        # rozdział wody i zestaw wodomierzowy
        L.rect(msp, 2330.0, -9400.0, 2480.0, -8840.0, "S-URZ", lineweight=35)
        later.append(lambda: L.put_lines(msp, placer, ["WODA — zestaw wodomierzowy (T-01)", "przyłącze PE 40 wg odrębnego opracowania"],
                                         2400.0, -9100.0, 150, S, h=1.8, prefer=[(1, -1), (1, 0)]))
        msp.add_circle(SRC_WATER, 80.0, dxfattribs={"layer": "S-WZ"})
        later.append(lambda: L.put_lines(msp, placer, ["R-W rozdział ZW / CWU / CYR", "za zmiękczaczem i mieszaczem 55 °C"],
                                         SRC_WATER[0], SRC_WATER[1], 120, S, h=1.8, prefer=[(1, 1), (1, 0)]))
        # linia ogrodowa (niezmiękczona, sezonowa) i dolewka deszczówki
        g = [(2250.0, -9350.0), (2250.0, -10300.0)]
        L.pline(msp, g, "S-WZ-OGR", lineweight=35)
        later.append(lambda: L.put_lines(msp, placer, ["ZO linia ogrodowa PE 32 (niezmiękczona), zawór + spust w 1.14,",
                                                       "wyjście przez fundament → ZO1–ZO3 (S-01); DOL → zbiornik deszczówki"],
                                         2250.0, -10200.0, 100, S, h=1.8, prefer=[(-1, -1), (0, -1)]))
        # pion S1
        x1, y1, x2, y2 = plant.PION_S1["box"]
        L.rect(msp, x1, y1, x2, y2, "S-URZ", lineweight=35)
        later.append(lambda: L.put_lines(msp, placer, ["PION S1: ZW 25, CWU 20, CYR 16 → 2.03", "(+ c.o. 2×26 → CO03)"],
                                         plant.PION_S1["xy"][0], plant.PION_S1["xy"][1], 200, S, h=1.8, prefer=[(0, 1), (-1, 1)]))
    else:
        x1, y1, x2, y2 = plant.PION_S1["box"]
        L.rect(msp, x1, y1, x2, y2, "S-URZ", lineweight=35)
        later.append(lambda: L.put_lines(msp, placer, ["PION S1 (z 1.14): ZW 25, CWU 20, CYR 16"],
                                         plant.PION_S1["xy"][0], plant.PION_S1["xy"][1], 200, S, h=1.8, prefer=[(0, 1), (-1, 1)]))
    for f in later:
        f()
    # ---------------- panel boczny
    x0, y = 440.0, sh.H - 32.0
    if floor == 0:
        sh.t("Obliczenie przepływów (PN-92/B-01706, budynek mieszkalny)", x0, y, 2.5, "S-OPISY", "OPIS-B")
        y -= 3
        cols = [("Odcinek", 92), ("Σqn ZW", 16), ("Σqn CWU", 17), ("q ZW [l/s]", 18), ("ZW", 16), ("v", 11),
                ("q CWU", 15), ("CWU", 16), ("v", 11)]
        rows = [[w["odcinek"][:52], L.fmt(w["sqn_zw"], 2), L.fmt(w["sqn_cw"], 2), L.fmt(w["q_zw"], 2), w["dn_zw"],
                 L.fmt(w["v_zw"], 2), L.fmt(w["q_cw"], 2), w["dn_cw"], L.fmt(w["v_cw"], 2)] for w in data["water"]]
        y = CP.table(sh, x0, y, cols, rows, h=2.0) - 4
        p = data["water_sum"]["p_req"]
        y = sh.para(f"Wymagane ciśnienie za przyłączem: geodezyjne {L.fmt(p['geod'], 2)} + straty w przewodach {L.fmt(p['straty_rur'], 2)} + wodomierz "
                    f"{L.fmt(p['wodomierz'], 2)} + filtr {L.fmt(p['filtr'], 2)} + zmiękczacz {L.fmt(p['zmiekczacz'], 2)} + zawór EA {L.fmt(p['zawor_EA'], 2)} + "
                    f"wypływ {L.fmt(p['wyplyw'], 2)} = {L.fmt(p['suma'], 2)} bar. Reduktor ciśnienia za wodomierzem — nastawa 4,0 bar "
                    f"(przy ciśnieniu w sieci > 5 bar); przy ciśnieniu < 3,2 bar — zestaw hydroforowy (uzgodnić z dostawcą wody).",
                    x0, y, 2.0, 380, "S-OPISY") - 4
        sh.t("Cyrkulacja CWU", x0, y, 2.5, "S-OPISY", "OPIS-B")
        y -= 3
        rows = [[c["galaz"], f"{c['L']:.0f}", c["Q"], L.fmt(c["m"], 1), c["dn"], c["zawor"]] for c in data["circ"]]
        y = CP.table(sh, x0, y, [("Gałąź", 70), ("L [m]", 14), ("Q [W]", 14), ("[l/h]", 14), ("DN", 14), ("Armatura", 110)], rows, h=2.0) - 4
        k = data["sewer"]
        y = sh.para(f"Kanalizacja (PN-EN 12056-2, system I, K = 0,5): ΣDU = {L.fmt(k['sdu'], 1)} l/s, Qww = {L.fmt(k['q'], 2)} l/s "
                    f"(nie mniej niż DU miski WC) → kolektory {k['dn_inside']}; poza budynkiem {k['dn_outside']}. Ścieki 0,75 m³/d; "
                    f"zbiornik szczelny 10 m³ — wywóz co ok. {L.fmt(k['days'], 0)} dni (sonda SZ, alarm 80 %).", x0, y, 2.0, 380, "S-OPISY") - 4
    sh.t("Uwagi", x0, y, 3.0, "S-OPISY", "OPIS-B")
    y -= 5.5
    notes = [
        "Przewody wody: rury wielowarstwowe PE-RT/Al/PE z kształtkami zaprasowywanymi (system jednego producenta), w warstwie izolacji podłogi; "
        "ZW w otulinie 6 mm (kondensacja), CWU i CYR w otulinie 9 mm (WT 2021, przewody w podłodze); połączenia tylko w rozdziale R-W, puszkach przyłączeniowych i stelażach.",
        "Podejścia do przyborów od dołu w bruzdach ścian; baterie natryskowe podtynkowe z termostatem; wanna z baterią ścienną. Ograniczniki przepływu deszczownic 10–12 l/min (D2).",
        "Kanalizacja podposadzkowa: PVC-U lite SN8 (KG) Ø110/160 na podsypce piaskowej 10 cm, pod warstwą EPS; podejścia PP-HT Ø40/50/110, spadek ≥ 2 %. "
        "Przejścia pod ławami fundamentowymi i przez ściany fundamentowe w tulejach ochronnych — wg uzgodnienia z konstruktorem (U14).",
        "Odpowietrzenie: pion KS1 wyprowadzony nad dach (wywiewka Ø110 w miejscu wietrzaka z PB). Przybory parteru z zaworami napowietrzającymi (AAV) w stelażach i szafkach: "
        + ", ".join(data.get("aav", ["WC1", "WC2", "Z1", "ZG2"])) + ".",
        "Rewizje: u podstawy KS1, na końcach kolektorów KA i KB (rewizja w posadzce z pokrywą pod płytki) oraz w studzience S1.",
        "Odpływy liniowe natrysków: syfon o niskiej zabudowie (≤ 70 mm na piętrze), uszczelnienie zespolone z hydroizolacją podpłytkową; wpusty WP1, WP2 z syfonem suchym (zabezpieczenie przed wyschnięciem).",
        "Próby: woda — 1,5 × p robocze, min. 10 bar (PN-EN 806-4, zeszyt 7 COBRTI), CWU dodatkowo przy 60 °C; kanalizacja — próba szczelności wodą przed zasypaniem.",
        "Czujniki zalania ZA01–ZA08 (SATEL, PW elektryki) zamykają zawór W7 na wejściu wody.",
    ]
    for n in notes:
        y = sh.para("• " + n, x0, y, 2.0, 380, "S-OPISY") - 1.0
    # legenda pod rzutem
    xl, yl = 24.0, 186.0
    sh.t("Legenda", xl, yl, 3.0, "S-OPISY", "OPIS-B")
    yl -= 6
    for lay, txt in (("S-WZ", "woda zimna zmiękczona (ZW)"), ("S-CWU", "ciepła woda użytkowa (CWU)"), ("S-CYR", "cyrkulacja CWU (CYR)"),
                     ("S-WZ-OGR", "woda niezmiękczona — linia ogrodowa / dolewka deszczówki"), ("S-KAN", "kanalizacja w warstwie posadzki / przestrzeni instalacyjnej"),
                     ("S-KAN-POD", "kanalizacja podposadzkowa (w gruncie pod płytą)")):
        sh.ln((xl, yl + 1.0), (xl + 14, yl + 1.0), lay)
        sh.t(txt, xl + 17, yl, 2.1, "S-OPISY")
        yl -= 4.8
    sh.t("○ ID  przybór / punkt czerpalny (tabela Przybory_i_punkty.csv)", xl, yl, 2.1, "S-OPISY")
    for e in msp:
        if e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            e.dxf.ltscale = S
    out = L.OUT / f"{code}.dxf"
    doc.saveas(out)
    print("zapisano", out)


if __name__ == "__main__":
    import sys
    for fl in ([int(a) for a in sys.argv[1:]] or [0, 1]):
        build(fl)
