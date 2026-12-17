# -*- coding: utf-8 -*-
"""W-01 / W-02: wentylacja mechaniczna z odzyskiem ciepła — rzuty 1:50 (A1).

System rozdzielaczowy (D4): centrala w 2.07, skrzynki rozdzielcze nawiewu (SN) i wywiewu (SW) przy centrali,
rury elastyczne: do pomieszczeń parteru — płaskie 51 × 132 w warstwie styropianu stropu nad parterem
(przejście przez płytę do zaworu sufitowego), do pomieszczeń piętra — okrągłe Ø90 w przestrzeni nad sufitem
poddasza / za ściankami kolankowymi."""
import json
import math

from shapely.geometry import Point

import base
import co_plans as CP
import inst
import plant
import router
import sanlib as L

S = 50.0
GEN = L.GEN
AHU = dict(r=(2820.0, -11400.0, 3390.0, -10960.0), xy=(3100.0, -11180.0))     # centrala na ścianie zach. 2.07 (rzut 570 × 440 = głęb. × szer.)
BOX_SU = (3700.0, -11300.0)        # skrzynka rozdzielcza nawiewu
BOX_EX = (3700.0, -12500.0)        # skrzynka rozdzielcza wywiewu
CZERPNIA = (2550.0, -12000.0)      # czerpnia ścienna Ø250 — ściana szczytowa zach. 2.07 (PB: elewacja zach.)
WYRZUTNIA = (3030.0, -8190.0)      # wyrzutnia dachowa Ø250 (PB: rzut dachu)
OKAP = dict(hood=(2900.0, -12650.0), riser=(2920.0, -12850.0), roof=(3030.0, -9030.0), komp=(2600.0, -12200.0))
SLAB_CORE = 125.0                  # przepust w stropie pod zawór sufitowy Ø125


def build(floor):
    v, vs = inst.vent()
    code = "W-01" if floor == 0 else "W-02"
    title = ("Wentylacja mechaniczna z odzyskiem ciepła — rzut parteru" if floor == 0 else
             "Wentylacja mechaniczna z odzyskiem ciepła — rzut piętra, centrala, czerpnia, wyrzutnia")
    doc, msp, rooms = base.load_base(floor)
    X0, Y0 = -1300.0 - 25.0 * S, -18300.0 - 196.0 * S
    sh = L.Sheet(msp, "A1", S, (X0, Y0), code, title,
                 subtitle=f"Bilans {vs['su']}/{vs['ex']} m³/h; rury: nawiew {vs['n_su']} szt., wywiew {vs['n_ex']} szt.; wymiary w mm",
                 scale_txt="1:50")
    placer = L.Placer(bounds=(X0 + 22 * S, Y0 + 92 * S, X0 + 432 * S, Y0 + 584 * S))
    for a, b in base.base_segments(msp):
        placer.add_segment(a, b)
    base.draw_axes(msp, S, floor)
    later = []
    # trasowanie na siatce piętra (warstwa stropu nad parterem i poddasze); podciągi wystające — przeszkoda dla rur płaskich
    grid = router.Grid(1)
    for opis, x1, y1, x2, y2, typ in base.BEAMS:
        if typ == "góra":
            r1, c1 = grid.rc(x1 - 60, y2 + 60)
            r2, c2 = grid.rc(x2 + 60, y1 - 60)
            grid.free[r1:r2 + 1, c1:c2 + 1] = False
            grid.passable[r1:r2 + 1, c1:c2 + 1] = False
    # zawory i rury
    items = sorted(v, key=lambda o: -abs(o["xy"][0] - BOX_SU[0]) - abs(o["xy"][1] - BOX_SU[1]))
    for o in items:
        is_gf = not o["pom"].startswith("2.")
        x, y = o["xy"]
        su = o["rodzaj"] == "nawiew"
        lay = "S-WENT-N" if su else "S-WENT-W"
        box = BOX_SU if su else BOX_EX
        draw_here = (floor == 0 and is_gf) or floor == 1
        if not draw_here:
            continue
        if (floor == 0) == is_gf or floor == 1:
            tgt = grid.mask_poly(Point(x, y).buffer(150))
            p = grid.route(box, tgt, turn=8.0, cong=4.0, width=1, wall_cost=10.0)
            if p:
                n = o["rury"]
                for k in range(n):
                    off = (k - (n - 1) / 2) * 60.0
                    pts = router.offset_polyline(p, off)
                    e = msp.add_lwpolyline(pts, dxfattribs={"layer": lay, "lineweight": 25})
                    if is_gf and floor == 1:
                        e.dxf.linetype = "DASHED2"
                    if not is_gf and floor == 1:
                        pass
                if floor == 1 or is_gf:
                    placer.add_polyline(p, pad=40)
        # zawór (tylko na rzucie kondygnacji, w której jest)
        if (floor == 0) == is_gf:
            msp.add_circle((x, y), 160.0, dxfattribs={"layer": lay, "lineweight": 35})
            L.line(msp, (x - 113, y - 113), (x + 113, y + 113), lay)
            L.line(msp, (x - 113, y + 113), (x + 113, y - 113), lay)
            placer.add_obstacle(x - 180, y - 180, x + 180, y + 180)
            typ = ("zawór nawiewny sufitowy" if su else "zawór wywiewny sufitowy")
            if o["pom"] == "2.03S":
                typ = "wywiew z sauny — zawór stalowy Ø100 przy podłodze kabiny"
            later.append(lambda o=o, x=x, y=y, typ=typ, su=su: L.put_lines(
                msp, placer, [f"{'N' if su else 'W'} {o['pom']}: {o['q']} m³/h", f"{typ} Ø125, {o['rury']} × " +
                              ("płaska 51" if not o['pom'].startswith('2.') else "Ø90")], x, y, 190, S, h=1.9))
    # centrala, skrzynki, czerpnia, wyrzutnia, okap — rzut piętra
    if floor == 1:
        x1, y1, x2, y2 = AHU["r"]
        L.rect(msp, x1, y1, x2, y2, "S-URZ", lineweight=50)
        placer.add_obstacle(x1 - 50, y1 - 50, x2 + 50, y2 + 50)
        later.append(lambda: L.put_lines(msp, placer, ["AHU centrala z odzyskiem ciepła 600 m³/h", "(Zehnder ComfoAir Q600 ST lub równoważna),",
                                                        "wisząca, odpływ skroplin → syfon kulowy → KS (WK)"],
                                         AHU["xy"][0], AHU["xy"][1], 300, S, h=2.0, prefer=[(1, 1), (0, 1)]))
        for bxy, nm in ((BOX_SU, "SN skrzynka rozdzielcza nawiewu (tłumik)"), (BOX_EX, "SW skrzynka rozdzielcza wywiewu (tłumik, filtr)")):
            L.rect(msp, bxy[0] - 250, bxy[1] - 200, bxy[0] + 250, bxy[1] + 200, "S-URZ", lineweight=35)
            placer.add_obstacle(bxy[0] - 260, bxy[1] - 210, bxy[0] + 260, bxy[1] + 210)
            later.append(lambda bxy=bxy, nm=nm: L.put_lines(msp, placer, [nm], bxy[0], bxy[1], 280, S, h=1.9))
        L.pline(msp, [AHU["xy"], (BOX_SU[0], AHU["xy"][1]), BOX_SU], "S-WENT-N", lineweight=70)
        L.pline(msp, [AHU["xy"], (3500.0, AHU["xy"][1]), (3500.0, BOX_EX[1]), BOX_EX], "S-WENT-W", lineweight=70)
        L.pline(msp, [CZERPNIA, (CZERPNIA[0] + 450, CZERPNIA[1]), (CZERPNIA[0] + 450, AHU["r"][1]), (3000.0, AHU["r"][1])], "S-WENT-CZ", lineweight=70)
        L.pline(msp, [(3200.0, AHU["r"][3]), (3200.0, -9800.0), (WYRZUTNIA[0], -9800.0), WYRZUTNIA], "S-WENT-WY", lineweight=70)
        msp.add_circle(WYRZUTNIA, 125.0, dxfattribs={"layer": "S-WENT-WY"})
        later.append(lambda: L.put_lines(msp, placer, ["CZ czerpnia ścienna Ø250 z siatką, elewacja zach.", "przewód Ø250 izolowany paroszczelnie 50 mm",
                                                        "nagrzewnica wstępna PTC 1,5 kW (ochrona wymiennika)"],
                                         CZERPNIA[0], CZERPNIA[1], 200, S, h=1.9, prefer=[(-1, 0), (0, -1)]))
        later.append(lambda: L.put_lines(msp, placer, ["WY wyrzutnia dachowa Ø250 (PB)", "przewód Ø250 izolowany 50 mm w poddaszu"],
                                         WYRZUTNIA[0], WYRZUTNIA[1], 200, S, h=1.9, prefer=[(0, 1), (-1, 1)]))
        # okap: pion z kuchni do poddasza i wyrzut dachowy
        L.pline(msp, [OKAP["riser"], (OKAP["riser"][0], -10000.0), (OKAP["roof"][0], -10000.0), OKAP["roof"]], "S-WENT-OK", lineweight=70)
        msp.add_circle(OKAP["roof"], 100.0, dxfattribs={"layer": "S-WENT-OK"})
        later.append(lambda: L.put_lines(msp, placer, ["OK wywiew okapu Ø200 (od okapu Ø150) do wentylatora dachowego,",
                                                        "klapa zwrotna szczelna, tłumik; obudowa w narożniku 2.07"],
                                         OKAP["riser"][0], OKAP["riser"][1], 150, S, h=1.9, prefer=[(1, -1), (1, 0)]))
    else:
        # okap i nawiew kompensacyjny w kuchni
        hx, hy = 2950.0, -12650.0
        L.rect(msp, hx - 300, hy - 450, hx + 300, hy + 450, "S-WENT-OK", lineweight=35)
        later.append(lambda: L.put_lines(msp, placer, ["OK okap wyciągowy z silnikiem zewnętrznym (D5),", "wydajność 400–600 m³/h, pion Ø200 w zabudowie → dach (W-02)"],
                                         hx, hy, 300, S, h=1.9, prefer=[(1, 0), (1, -1)]))
        kx, ky = 2560.0, -12000.0
        msp.add_circle((kx, ky), 100.0, dxfattribs={"layer": "S-WENT-OK"})
        later.append(lambda: L.put_lines(msp, placer, ["KN nawiew kompensacyjny Ø160 w ścianie zach., przepustnica z napędem",
                                                        "otwierana przez okap (styk), wylot przy cokole szafek"],
                                         kx, ky, 150, S, h=1.9, prefer=[(1, -1), (1, 1)]))
        # garaż — wentylacja grawitacyjna
        later.append(lambda: L.put_lines(msp, placer, ["Garaż 1.15: wentylacja grawitacyjna wg PB — nawiew szczelinami w bramie,",
                                                        "wywiew kanałem Ø150 ponad dach; bez połączenia z rekuperacją"],
                                         3800.0, -3000.0, 50, S, h=1.9, leader=False))
    for f in later:
        f()
    # panel boczny: bilans
    x0, y = 440.0, sh.H - 32.0
    sh.t("Bilans powietrza wentylacyjnego (PN-B-03430/Az3, WT 2021)", x0, y, 2.5, "S-OPISY", "OPIS-B")
    y -= 3
    rows = [[o["pom"], o["rodzaj"], o["q"], o["rury"], o["typ"]] for o in v]
    y = CP.table(sh, x0, y, [("Pom.", 16), ("Rodzaj", 20), ("V [m³/h]", 18), ("rury", 12), ("Przewód", 90)], rows, h=2.0) - 3
    sh.t(f"Razem: nawiew {vs['su']} m³/h, wywiew {vs['ex']} m³/h (krotność ≈ {vs['su'] / 786:.2f} 1/h; tryb „boost” 600 m³/h)".replace(".", ","),
         x0, y, 2.2, "S-OPISY", "OPIS-B")
    y -= 7
    sh.t("Uwagi", x0, y, 3.0, "S-OPISY", "OPIS-B")
    y -= 5.5
    notes = [
        "Centrala: przeciwprądowy wymiennik ciepła η ≥ 85 %, wentylatory EC, SFP ≤ 0,30 W/(m³/h) przy 480 m³/h i 150 Pa, filtry ISO ePM1 55 % (nawiew) / ISO Coarse (wywiew), by-pass 100 %, "
        "Modbus RTU (PW elektryki 2.11), wejście STOP (SATEL OUT5), tryb kominek (nadciśnienie). Zasilanie GN46 (B1); nagrzewnica wstępna 1,5 kW — nowy obwód (wytyczne dla elektryki).",
        "Rury rozprowadzające: system rozdzielaczowy z tworzywa z powłoką antystatyczną i antybakteryjną (np. Zehnder ComfoTube / Pro-Vent / Rehau), "
        "max 30 m³/h na rurę; w stropie nad parterem rury płaskie 51 × 132 w warstwie styropianu 14 cm (krzyżowanie dwóch rur = 102 mm — dopuszczalne); nad podciągami Poz-0.1 i Poz-0.3 nie prowadzić.",
        "Przepusty w płycie stropu pod zawory sufitowe parteru: Ø125 (wiercone — uzgodnić z konstruktorem lokalizacje względem zbrojenia i podciągów, U14); zawory w odległości ≥ 0,5 m od ścian, nawiew z dala od drzwi.",
        "Przepływ powietrza między pomieszczeniami: podcięcia drzwi 15–20 mm lub kratki transferowe ≥ 100 cm² (łazienki, WC, kuchnia, pralnia, garderoby).",
        "Sauna 2.03: nawiew pod piecem z łazienki (otwór 100 × 100 przy podłodze), wywiew z kabiny Ø100 ze stali przy podłodze po stronie przeciwnej → SW; zawór z regulacją, temp. powietrza ≤ 50 °C na wejściu do centrali.",
        "Okap (D5): wentylator zewnętrzny (dachowy lub kanałowy w poddaszu), przewód Ø200 stalowy, izolowany 30 mm w poddaszu, spadek do okapu; blokada przy kominku: przekaźnik K-OK / TK01 (PW elektryki). "
        "Nawiew kompensacyjny otwierany sygnałem z okapu; kominek z doprowadzeniem powietrza Ø120 pod posadzką (PB).",
        "Kanały czerpny i wyrzutowy: izolacja paroszczelna 50 mm (kauczuk / wełna z płaszczem Al); odpływ skroplin centrali przez syfon kulowy do kanalizacji.",
        "Regulacja: pomiar strumieni anemometrem na każdym zaworze, protokół; tryby: nieobecność 0,3 · V, normalny V, „boost” (łazienki, kuchnia) 1,25 · V.",
    ]
    for n in notes:
        y = sh.para("• " + n, x0, y, 2.0, 380, "S-OPISY") - 1.0
    xl, yl = 24.0, 186.0
    sh.t("Legenda", xl, yl, 3.0, "S-OPISY", "OPIS-B")
    yl -= 6
    for lay, txt in (("S-WENT-N", "nawiew — rura płaska 51 (parter: w warstwie stropu; linia przerywana na W-02) / Ø90 (piętro)"),
                     ("S-WENT-W", "wywiew"), ("S-WENT-CZ", "powietrze zewnętrzne (czerpnia → centrala)"),
                     ("S-WENT-WY", "wyrzut (centrala → wyrzutnia)"), ("S-WENT-OK", "okap: wywiew i nawiew kompensacyjny")):
        sh.ln((xl, yl + 1.0), (xl + 14, yl + 1.0), lay)
        sh.t(txt, xl + 17, yl, 2.1, "S-OPISY")
        yl -= 4.8
    sh.t("⊗  zawór sufitowy nawiewny / wywiewny Ø125 z regulacją (strumień w m³/h)", xl, yl, 2.1, "S-OPISY")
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
