# -*- coding: utf-8 -*-
"""E6-11 — warzywnik i jagodnik (plan 1:50, skrzynia na truskawki 1:20, kwaśna rabata borówek 1:20, zbiory, słońce, dostęp) oraz
E6-12 — przekroje kompozycji 1:50 i 1:75 i analiza sezonowa. Rev. H."""
import math

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import e6 as G
import e6_osw as O
import e6_plan as PL
import e6_ros as RO
import e6_sun as SUN
import e6_syl as Y
import src
import wlib as L
from e6_rab import lab

fz, tc = Y.fz, Y.tc
MON = "I II III IV V VI VII VIII IX X XI XII".split()
HARVEST = [("truskawka 'Honeoye'", (6, 6), (214, 92, 84)), ("truskawka 'Senga Sengana'", (6, 7), (196, 64, 64)), ("truskawka 'Albion'", (6, 10), (226, 120, 108)),
           ("borówka 'Duke'", (7, 7), (120, 136, 190)), ("borówka 'Bluecrop'", (7, 8), (96, 112, 176)), ("borówka 'Chandler'", (8, 9), (80, 92, 160)), ("winorośl 'Solaris'", (9, 9), (176, 182, 84)),
           ("świdośliwy (front)", (6, 7), (150, 90, 130))]


def access():
    """Przejścia i dostęp serwisowy w warzywniku: (opis, wymagane [m], jest [m], OK)."""
    R = G.RAISED
    gap = min(R[1].bounds[0] - R[0].bounds[2], R[2].bounds[0] - R[1].bounds[2]) / 1000
    man = Point(G.ZD_C).buffer(300)
    obst = unary_union(G.RAISED + [G.STRAW, G.GREENH, G.COMPOST, G.FRUIT])
    rows = [("między skrzyniami warzywnymi", .55, gap), ("truskawki ↔ kompostownik (taczka)", .75, G.STRAW.distance(G.COMPOST) / 1000), ("skrzynie ↔ szklarnia", .55, min(r.distance(G.GREENH) for r in R) / 1000),
            ("pas techniczny przy szklarni (wejście, taczka)", 1.2, (G.GREENH.bounds[0] - G.TECH.bounds[0]) / 1000), ("właz zbiornika ZD ↔ najbliższa przeszkoda", .8, man.distance(obst) / 1000),
            ("studzienka zaworów NAW ↔ pas borówek (od zach. i płn. wolna)", .4, Point(G.NAW).buffer(350).distance(obst) / 1000), ("szklarnia ↔ pas borówek", .45, G.GREENH.distance(G.FRUIT) / 1000), ("rozstaw borówek w rzędzie", 1.0, 1.1),
            ("borówki: zasięg ręki od trawnika", .9, .71), ("szpaler winorośli ↔ pas borówek", .3, (min(G.VINE_POSTS) - G.BOR.bounds[3]) / 1000), ("skrzynia na truskawki: zasięg ręki od alejki", .8, .8)]
    return [(a, b, c, (c >= b - 1e-3) if "zasięg" not in a else c <= b + 1e-3) for a, b, c in rows]


def harvest(msp, sh, x, y, w0=44, cw=7.6, rh=5.4):
    sh.t("KIEDY ZBIÓR", x, y, 2.4, "S-OPISY", "OPIS-B")
    y -= 3
    for i, m in enumerate(MON):
        sh.t(m, x + w0 + (i + .5) * cw, y - 3.2, 1.6, "S-OPISY", "OPIS-B", "BOTTOM_CENTER")
    y -= 4
    for nm, (a, b), rgb in HARVEST:
        sh.t(nm, x, y - rh / 2 - .8, 1.8, "S-OPISY")
        for i in range(12):
            p, q = sh.m(x + w0 + i * cw, y - rh + .4), sh.m(x + w0 + (i + 1) * cw, y - .4)
            if a <= i + 1 <= b:
                PL.fill(msp, box(*p, *q), rgb, layer="S-TABELA", raw=True)
            L.rect(msp, *p, *q, "S-TABELA")
        y -= rh
    return y


def sheet_11():
    S = 50.0
    win = box(12700, -32800, 22900, -18700)
    doc, msp, sh = Y.sheet("E6-11", "Warzywnik i jagodnik", "Rev. H • bez malin: na ich miejscu 5 borówek w kwaśnym podłożu; winorośl przy wsch. ogrodzeniu (E6-14); truskawki i 3 skrzynie bez zmian • plan 1:50, detale 1:20",
                           S, win, 24, 384, "1:50, 1:20")
    z = Y.Zone(msp, win)
    z.base()
    z.fill(unary_union([G.VEG, G.TECH, G.VEG2]), PL.C["gravel"])
    z.fill(G.BOR, (176, 140, 108))
    z.out(G.BOR, "W-OGR-NAW")
    z.hedge()
    for r in G.RAISED + [G.STRAW]:
        z.fill(r, PL.C["corten"])
        z.fill(r.buffer(-45, join_style=2), PL.C["soil"])
        z.out(r, "W-OGR-MALA")
    for r in G.RAISED:
        x0, y0, x1, y1 = r.bounds
        for i in range(5):
            for xx in (x0 + 300, x0 + 600, x0 + 900):
                z.fill(Point(xx, y0 + 250 + i * 440).buffer(130), (124, 168, 92))
    z.fill(G.GREENH, PL.C["glass"])
    z.out(G.GREENH, "W-OGR-MALA")
    x0, y0, x1, y1 = G.GREENH.bounds
    z.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], "W-OGR-MALA")
    for x in range(int(x0) + 633, int(x1) - 100, 633):
        z.line([(x, y0), (x, y1)])
    z.fill(box(x0 - 60, (y0 + y1) / 2 - 400, x0 + 60, (y0 + y1) / 2 + 400), (90, 150, 180))
    z.fill(G.COMPOST, (140, 105, 70))
    z.out(G.COMPOST, "W-OGR-MALA")
    x0, y0, x1, y1 = G.COMPOST.bounds
    z.line([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], "W-OGR-MALA")
    z.plants(year=10, crown20=False)
    z.nets()
    z.line(Point(G.ZD_C).buffer(G.ZD_R, 32).exterior.coords, "W_OGR_FAKT", linetype="DASHED", ltscale=S * .25, lineweight=25)
    z.out(Point(G.ZD_C).buffer(300, 20), "W-OGR-MALA")
    z.fill(box(G.NAW[0] - 300, G.NAW[1] - 200, G.NAW[0] + 300, G.NAW[1] + 200), (40, 40, 40))
    z.frame()
    P = L.Placer(bounds=(*sh.m(24, 102), *sh.m(228, 384)), cell=600.0)
    s = G.STRAW.bounds
    PL.dim(msp, P, (s[0], -28650), (s[2], -28650), 0, h=1.6)
    PL.dim(msp, P, (s[2], -28650), (G.COMPOST.bounds[0], -28650), 0, h=1.6)
    PL.dim(msp, P, (13050, s[1]), (13050, s[3]), 0, h=1.6)
    r = G.RAISED
    PL.dim(msp, P, (r[0].bounds[0], -29560), (r[0].bounds[2], -29560), 0, h=1.6)
    PL.dim(msp, P, (r[0].bounds[2], -29560), (r[1].bounds[0], -29560), 0, h=1.6)
    PL.dim(msp, P, (r[1].bounds[0], -29560), (r[1].bounds[2], -29560), 0, h=1.6)
    PL.dim(msp, P, (20250, r[2].bounds[1]), (20250, r[2].bounds[3]), 0, h=1.6)
    PL.dim(msp, P, (G.TECH.bounds[0], -25000), (G.TECH.bounds[2], -25000), 0, h=1.6)
    xs = [p[0] for c, p, b in G.plantings() if c == "O1"]
    for a, b in zip(xs[:-1], xs[1:]):
        PL.dim(msp, P, (a, -26500), (b, -26500), 0, h=1.5)
    bx = G.xE(-22000) - 1900
    PL.dim(msp, P, (bx, G.VINE_POSTS[0]), (bx, G.VINE_POSTS[1]), 0, h=1.6)
    from e6_wej import reg_segments
    reg_segments(P, msp)
    for (c, p, b), v in zip([q for q in G.plantings() if q[0] == "O1"], G.BLUE_VAR):
        lab(msp, P, S, [(f"'{v}'", 1.7, "OPIS-WB")], p, prefer=[(0, 0), (-1, 0)], leader=False)
    for i, v in enumerate(G.STRAW_VAR):
        lab(msp, P, S, [(v, 1.4, "OPIS-WB")], (14000, s[3] - 500 - i * 1000), prefer=[(1, 0), (1, 1)], r=.2 * S)
    for t, xy, pr in ( ("szklarnia 3,8 × 2,5", (19900, -27950), [(0, 0)]), ("kompostownik", (15900, -31200), [(0, 0)]),
                      ("kwaśna rabata 5,8 × 1,4", (20100, -26080), [(0, 0), (0, -1)]), ("winorośl 'Solaris' ×6 na szpalerze (E6-14)", (G.xE(-21800) - 450, -21800), [(-1, 0), (-1, 1)]), ("płyty 60 × 40", (G.xE(-20800) - 1000, -20800), [(-1, 0), (-1, -1)]), ("właz ZD", G.ZD_C, [(-1, -1), (-1, 0), (1, -1)]), ("zawory NAW", G.NAW, [(1, 1), (1, 0)]), ("SL4 + kran z deszczówką", G.SLUPKI["SL4"]["xy"], [(-1, 1), (-1, 0)]),
                      ("drenaż RZ", (13300, -27300), [(0, 1), (1, 1)]), ("koniec żywopłotu: nie zasłania słońca od południa", (12900, -31745), [(1, -1), (1, 1), (0, 1)]),
                      ("sonda SG3 — tylko krzewy, bez drzew", G.PROBES["SG3"], [(-1, 0), (0, 1)])):
        lab(msp, P, S, [(t, 1.6, "OPIS-W")], xy, prefer=pr)
    for i, r_ in enumerate(G.RAISED, 1):                       # numery skrzyń
        c_ = ((r_.bounds[0] + r_.bounds[2]) / 2, (r_.bounds[1] + r_.bounds[3]) / 2)
        PL.disc(msp, c_, i, r=2.4 * S, h=2.2 * S)
    sh.t("PLAN 1:50 — skrzynie: 1 liściowe, 2 korzeniowe, 3 kapustne i strączkowe; co roku zamiana", 24, 387, 1.9, "S-OPISY", "OPIS-B")
    # ---- skrzynia na truskawki 1:20
    xd = 244
    sh.t("SKRZYNIA NA TRUSKAWKI 300 × 80 × 60 — 1:20", xd, 387, 2.4, "S-OPISY", "OPIS-B")
    q = Y.Sec(sh, msp, xd + 10, 336, 20)
    q.ground([(-.25, 0), (3.25, 0)], .18, .02)
    q.rect(0, -.05, 3.0, .60, PL.C["corten"], "W-OGR-MALA")
    for u in (1.0, 2.0):
        q.line((u, 0), (u, .6), "W_OGR_FAKT")
    for i in range(9):
        q.plant("O3", .18 + i * .33, 10, .54, i)
    q.hdim(0, 3.0, -.30, "3,00")
    q.hdim(.18, .51, .88, "0,33")
    q.vdim(-.12, 0, .60, "0,60")
    q = Y.Sec(sh, msp, xd + 22, 274, 20)
    q.ground([(-.4, 0), (1.2, 0)], .30, .02)
    q.rect(0, -.05, .80, .60, (110, 88, 68), None)
    q.rect(.003, -.02, .797, .10, (214, 205, 184), None)
    for u in (0, .797):
        q.rect(u - .004, -.05, u + .004, .60, PL.C["corten"], "W-OGR-MALA", lineweight=35)
    for u in (.22, .58):
        q.plant("O3", u, 10, .52, 3)
        q.disc(u, .50, .012, (150, 30, 130))
    q.hdim(0, .80, -.42, "0,80")
    q.hdim(.22, .58, .86, "0,36")
    Pq = Y.placer(msp, sh, xd - 4, 246, xd + 178, 326)
    for t, u, zz, pr in (("blacha corten 3 mm, wewnątrz folia kubełkowa", .80, .40, [(1, 0)]), ("ziemia z kompostem, pH 5,5–6,5", .45, .28, [(1, 0), (1, -1)]), ("2 linie kroplujące 2,3 l/h co 33 cm (S6)", .58, .50, [(1, 1), (1, 0)]), ("żwir 10 cm na geowłókninie, dno otwarte", .6, .05, [(1, -1), (1, 0)])):
        lab(msp, Pq, S, [(t, 1.6, "OPIS-W")], q.p(u, zz), prefer=pr)
    # ---- borówki 1:20
    sh.t("KWAŚNA RABATA NA BORÓWKI — przekrój 1:20", xd, 240, 2.4, "S-OPISY", "OPIS-B")
    q = Y.Sec(sh, msp, xd + 34, 148, 20)
    q.poly([(-.55, -.05), (1.95, -.05), (1.95, -.80), (-.55, -.80)], (226, 212, 172), None)
    q.poly([(.12, .12), (1.54, .12), (1.54, -.40), (.12, -.40)], (104, 74, 56), "W-OGR-MALA", linetype="DASHED2", ltscale=S * .1)
    q.poly([(.12, .20), (1.54, .20), (1.54, .12), (.12, .12)], (166, 120, 78), None)
    q.poly([(-.55, -.05), (.11, -.05), (.11, -.15), (-.55, -.15)], (214, 205, 184), None)
    for u in (.115, 1.545):
        q.rect(u - .005, -.12, u + .005, .20, (50, 52, 56), "W-OGR-MALA")
    q.poly([(1.55, -.05), (1.95, -.05)], None, "W-OGR-NAW", close=False)
    q.line((-.38, -.05), (-.38, 1.70), "W-OGR-MALA", lineweight=50, true_color=tc((90, 130, 150)))
    q.plant("O1", .83, 10, .16, 2)
    for u in (.63, 1.03):
        q.disc(u, .13, .014, (150, 30, 130))
    q.hdim(.12, 1.54, -.96, "1,42")
    q.hdim(-.38, .12, -.96, "0,50")
    q.vdim(-.32, -.40, .20, "0,60")
    Pq = Y.placer(msp, sh, xd - 4, 96, xd + 178, 238)
    for t, u, zz, pr in (("kora sosnowa 8 cm, wał +15–20 cm nad trawnik", 1.45, .16, [(1, 1), (1, 0)]), ("kwaśny torf z przekompostowaną korą i trocinami, pH 4,0–4,8; 4,1 m³", 1.2, -.20, [(1, 0), (1, -1)]), ("geowłóknina oddziela od ziemi ogrodowej", 1.54, -.38, [(1, -1)]), ("szklarnia", -.38, 1.2, [(-1, 1), (1, 1)]), ("trawnik: zbiór owoców", 1.80, -.05, [(1, 0), (1, 1)]),
                         ("obrzeże stalowe 0,25 m", 1.545, .05, [(1, 0), (1, -1)]), ("krzew po ok. 8 latach: 1,6 × 1,2 m", 1.2, 1.4, [(1, 1), (1, 0)]), ("2 linie kroplujące, własny zawór, tylko deszczówka", 1.10, .13, [(1, 1)])):
        lab(msp, Pq, S, [(t, 1.6, "OPIS-W")], q.p(u, zz), prefer=pr)
    # ---- prawa kolumna
    x = 434
    y = PL.table(sh, x, 388, [("Kod", 9), ("Roślina", 60), ("szt.", 10), ("rozstaw", 18), ("H × S m", 22), ("gleba pH", 31)], [
        ("O3", "truskawki: 'Honeoye' 6, 'Senga Sengana' 6, 'Albion' 6", 18, "0,33 × 0,36", "0,25 × 0,33", "5,5–6,5"),
        ("O1", "borówki: 'Duke' 2, 'Bluecrop' 2, 'Chandler' 1", 5, "1,10", "1,6 × 1,2", "4,0–4,8 (osobno)"), ("V1", "winorośl 'Solaris' (wino białe)", 6, "1,20", "1,95 × 0,5", "6–7")], h=1.95, title="ROŚLINY OWOCOWE")
    y = harvest(msp, sh, x, y - 6) - 2
    vc = SUN.veg_check()
    y = PL.table(sh, x, y, [("Słońce V–VIII [h/dobę]", 62), ("bez nasadzeń", 22), ("po 5", 16), ("po 10", 16), ("po 20 latach", 22), ("", 12)], [(nm, *[fz(a + b, 0) for a, b in zip(v, bb)], "OK" if ok else "NIE") for nm, v, bb, rq, ok in vc[:5]], h=1.95,
                 title="CZY NASADZENIA ZACIENIAJĄ WARZYWNIK")
    y = sh.para("Wymagane ≥ 6 h (winorośl ≥ 7 h). Szpaler winorośli nie zabiera skrzyniom, szklarni ani truskawkom nic, borówkom ok. 0,5 h na dobę (E6-14). Żywopłot kończy się 0,5 m przed skrzynią na truskawki i nie wchodzi od południa przed warzywnik, dlatego zabiera truskawkom tylko ok. 2–3 h popołudniowego słońca.", x, y - 1, 1.95, 150, "S-OPISY") - 2
    y = PL.table(sh, x, y, [("Przejścia i dostęp", 90), ("wym. m", 20), ("jest m", 20), ("", 20)], [(a, ("≤ " if "zasięg" in a else "≥ ") + fz(b), fz(c), "OK" if ok else "NIE") for a, b, c, ok in access()], h=1.95, title="DOSTĘP SERWISOWY I PRACA")
    y = 97
    for t in ["Dlaczego borówki stoją na miejscu malin: pas 5,8 × 1,4 m mieści dokładnie 5 krzewów co 1,10 m, ma ok. 13 h słońca i zbiór wprost z trawnika. Maliny wypadły w całości razem z drutami i ekranem korzeniowym. Przed sadzeniem trzeba wybrać ziemię na 0,5 m i wyłożyć wykop geowłókniną.",
              "Kolejność odmian 'Duke' – 'Bluecrop' – 'Chandler' – 'Bluecrop' – 'Duke': sąsiednie krzewy różnych odmian dobrze się zapylają, a najbardziej wrażliwy na mróz 'Chandler' stoi w środku.",
              "Dlaczego skrzynia na truskawki nie stoi przy samym pasie technicznym: pod trawnikiem wzdłuż x 13,9–14,5 biegną kabel, dolewka i rura deszczowa, a dalej zbiornik. Nowe miejsce jest 1,3 m od rury i 0,9 m od zbiornika.",
              "Nie mieszać podłoży: borówki (kwaśne) mają osobny wykop w geowłókninie; warzyw i truskawek nie podlewać wodą z nawozem do borówek. Pomiar pH wiosną, w razie potrzeby siarczan amonu.",
              "Ptaki: siatka na stelażu nad truskawkami (VI) i borówkami (VII–IX); winorośl ma siatkę do ziemi od VIII (E6-14)."]:
        y = sh.para("• " + t, 24, y, 2.1, 372, "S-OPISY") - 1.2
    PL.S = 100.0
    path = src.OUT / "E6-11.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


# ================================================================ E6-12
GR, DG, BR, GO, WH, VI, LI, RE, BA, GY = (150, 186, 120), (74, 108, 80), (196, 168, 130), (226, 204, 136), (248, 248, 242), (150, 122, 200), (222, 232, 170), (214, 112, 84), (236, 234, 226), (228, 226, 222)
SEASON = [  # roślina, {miesiąc: (kolor, podpis)}
    ("żywopłot świerkowy, kosodrzewiny", {m: (DG, "zielone") for m in range(1, 13)}),
    ("brzozy 'Doorenbos'", {**{m: (BA, "białe pnie") for m in (1, 2, 3, 11, 12)}, **{m: (GR, "liść") for m in range(4, 10)}, 10: (GO, "żółte")}),
    ("świdośliwy", {1: (GY, ""), 2: (GY, ""), 3: (GY, ""), 4: (WH, "kwiat"), 5: (WH, "kwiat"), 6: ((206, 150, 176), "owoce"), 7: ((206, 150, 176), "owoce"), 8: (GR, "liść"), 9: (GR, "liść"), 10: (RE, "czerwone"), 11: (GY, ""), 12: (GY, "")}),
    ("graby 'Frans Fontaine'", {**{m: (BR, "suchy liść") for m in (1, 2, 3, 12)}, **{m: (GR, "liść") for m in range(4, 10)}, 10: (GO, "żółte"), 11: (BR, "suchy liść")}),
    ("krokusy, kamasja (opcja)", {3: (VI, "krokus"), 5: ((176, 190, 226), "kamasja"), 6: ((176, 190, 226), "kamasja")}),
    ("lilaki 'Palibin'", {4: (GR, "liść"), 5: ((206, 176, 222), "kwiat"), 6: ((206, 176, 222), "kwiat"), **{m: (GR, "liść") for m in range(7, 11)}}),
    ("szałwia 'Caradonna'", {4: (GR, "liść"), 5: (VI, "kwiat"), 6: (VI, "kwiat"), 7: (VI, "kwiat"), 8: (VI, "powtórka"), 9: (VI, "powtórka"), 10: (GR, "liść")}),
    ("kocimiętka, lawenda", {4: (GR, "liść"), 5: ((176, 172, 220), "kwiat"), 6: (VI, "kwiat"), 7: (VI, "kwiat"), 8: ((176, 172, 220), "kwiat"), 9: ((176, 172, 220), "kwiat"), 10: (GR, "szary liść"), 11: (GR, "szary liść")}),
    ("'Strong Annabelle'", {5: (GR, "liść"), 6: (LI, "kwiat"), 7: (WH, "kwiat"), 8: (WH, "kwiat"), 9: (LI, "kwiat"), 10: (BR, "suche kule"), 11: (BR, "suche kule"), 12: (BR, "suche kule"), 1: (BR, "suche kule"), 2: (BR, "suche kule")}),
    ("'Limelight'", {5: (GR, "liść"), 6: (GR, "liść"), 7: (LI, "kwiat"), 8: (WH, "kwiat"), 9: (WH, "kwiat"), 10: ((232, 204, 196), "różowe"), 11: (BR, "suche"), 12: (BR, "suche"), 1: (BR, "suche"), 2: (BR, "suche")}),
    ("sesleria jesienna", {1: ((200, 204, 150), "półzielona"), 2: ((200, 204, 150), "półzielona"), **{m: ((190, 212, 124), "limonkowa") for m in range(3, 8)}, 8: ((222, 220, 170), "kłosy"), 9: ((222, 220, 170), "kłosy"), 10: ((222, 220, 170), "kłosy"), 11: ((200, 204, 150), "półzielona"), 12: ((200, 204, 150), "półzielona")}),
    ("ostnica 'Pony Tails'", {4: (GR, "odrasta"), 5: ((200, 206, 150), "zielona"), 6: (GO, "pióra"), 7: (GO, "pióra"), 8: (GO, "pióra"), 9: (GO, "jasna"), 10: (GO, "jasna"), 11: (BR, "okrycie"), 12: (BR, "okrycie"), 1: (BR, "okrycie"), 2: (BR, "okrycie"), 3: (BR, "okrycie")}),
    ("miskant, śmiałek", {4: (GR, "odrasta"), 5: (GR, "liść"), 6: (GO, "śmiałek"), 7: (GO, "śmiałek"), 8: (GO, "kłosy"), 9: (GO, "kłosy"), 10: (GO, "kłosy"), 11: (BR, "złote"), 12: (BR, "złote"), 1: (BR, "złote"), 2: (BR, "do cięcia")}),
]


def matrix(msp, sh, x, y, w0=58, cw=25.6, rh=7.4):
    sh.t("ANALIZA SEZONOWA — co widać w kolejnych miesiącach", x, y, 2.4, "S-OPISY", "OPIS-B")
    y -= 3
    for i, m in enumerate(MON):
        sh.t(m, x + w0 + (i + .5) * cw, y - 3.4, 1.9, "S-OPISY", "OPIS-B", "BOTTOM_CENTER")
    y -= 4.4
    for nm, d in SEASON:
        sh.t(nm, x, y - rh / 2 - .9, 1.9, "S-OPISY", "OPIS-B")
        for i in range(12):
            p, q = sh.m(x + w0 + i * cw, y - rh + .4), sh.m(x + w0 + (i + 1) * cw, y - .4)
            if i + 1 in d:
                rgb, t = d[i + 1]
                PL.fill(msp, box(*p, *q), rgb, layer="S-TABELA", raw=True)
                if t:
                    sh.t(t, x + w0 + (i + .5) * cw, y - rh / 2, 1.6, "S-OPISY", "OPIS", "MIDDLE_CENTER")
            L.rect(msp, *p, *q, "S-TABELA")
        y -= rh
    return y


def winter_months():
    """Ile pozycji kompozycji jest atrakcyjnych zimą (XII–II): liczba wierszy z barwą inną niż pusta."""
    return sum(all(m in d and d[m][1] for m in (12, 1, 2)) for nm, d in SEASON)


def keyplan(msp, sh, px, py, den=250):
    """Mały plan z liniami przekrojów 1:250 (lewy górny róg działki w px, py)."""
    from shapely import affinity
    S = sh.S
    k = S / den
    o = sh.m(px, py)
    T = lambda g: affinity.translate(affinity.scale(g, k, k, origin=(G.NW[0], G.NW[1])), o[0] - G.NW[0], o[1] - G.NW[1])
    q = lambda p: (o[0] + (p[0] - G.NW[0]) * k, o[1] + (p[1] - G.NW[1]) * k)
    hard, beds, hedges, lawn = G.surfaces()
    for g, c in ((G.PLOT, (228, 226, 220)), (lawn, (206, 224, 176)), (beds, (190, 172, 150)), (G.PLAY, (196, 160, 120)), (G.TERR, (224, 216, 202)), (unary_union([G.VEG, G.TECH, G.VEG2]), (216, 210, 197)), (G.BLD, (190, 190, 190)), (hedges, (70, 106, 74)), (G.GREENH, (200, 226, 236))):
        PL.fill(msp, T(g), c, raw=True)
    L.pline(msp, [q(p) for p in G.PLOT_PTS], "W-OGR-OGRODZ", close=True)
    for c, p, t in G.TREES:
        msp.add_circle(q(p), RO.size(c, 10)[1] * 500 * k, dxfattribs={"layer": "W_OGR_ROSL", "true_color": tc((70, 110, 60))})
    for nm, a, b in (("P", (10450, -17000), (10450, -33800)), ("Q", (-6600, -26250), (4600, -26250)), ("R", (-6600, -17200), (1900, -17200)), ("T", (17600, -8400), (23600, -8400))):
        L.line(msp, q(a), q(b), "W_OGR_FAKT", true_color=tc((200, 30, 30)), lineweight=50, linetype="PHANTOM", ltscale=S * .12)
        for e, al in ((a, (0, 1.2) if nm == "P" else (-2.2, -.9)), (b, (0, -3.2) if nm == "P" else (2.2, -.9))):
            u = q(e)
            L.text(msp, nm, (u[0] + al[0] * S, u[1] + al[1] * S), 2.2 * S, "W-OGR-OPIS", "OPIS-B", "BOTTOM_CENTER")
    sh.t(f"GDZIE SĄ PRZEKROJE 1:{den}", 404, py + 4, 2.4, "S-OPISY", "OPIS-B")


def sheet_12():
    S = 50.0
    win = box(0, 0, 1000, 1000)
    doc, msp, sh = Y.sheet("E6-12", "Przekroje kompozycji i analiza sezonowa", "Bez zmian od rev. G • przekrój P–P od salonu do żywopłotu 1:50, przekroje Q–Q, R–R, T–T 1:75 (rośliny po 10 latach, przerywana: po 20) • kalendarz atrakcyjności", S, win, 0, 0, "1:50, 1:75")
    # ---- P–P: x = 10,45; u = od ściany salonu na południe
    sh.t("P–P  Salon → tarasik → trawnik → rabata płd. i żywopłot (x 10,45) 1:50", 24, 388, 2.4, "S-OPISY", "OPIS-B")
    p = Y.Sec(sh, msp, 44, 318, 50)
    U = lambda y: (G.Y_S - y) / 1000
    uS, uT, uB = U(G.yS(10450)), U(-19400), U(G.Y_SB)
    zT, zL, zB = -.02, -.05, -.10
    p.poly([(uS, -.60), (uS + 1.2, -.60), (uS + 1.2, -1.05), (uS, -1.05)], (196, 180, 150), None)
    p.poly([(uS, -.60), (uS + 1.2, -.60)], None, "W-OGR-NAW", close=False)
    p.ground([(0, zT), (uT, zT), (uT, zL), (uB, zB), (uS - .12, zB)], .95, .25)
    p.rect(0, zT - .05, uT, zT, PL.C["terr"], "W-OGR-NAW")
    p.rect(-.95, -.95, 0, 0, (206, 206, 206), "W-OGR-BUD")
    p.rect(-.95, 0, 0, .0, None, "W-OGR-BUD")
    p.rect(-.30, 2.30, 0, 3.0, (236, 236, 232), "W-OGR-BUD")
    p.rect(-.16, 0, -.10, 2.30, (170, 200, 220), "W-OGR-MALA")
    p.rect(uS - .12, -1.05, uS, .0, (196, 196, 196), "W-OGR-MALA")
    p.rect(uS - .09, 0, uS - .03, 1.48, (50, 52, 54), None)
    rz = G.CRATES.bounds
    p.rect(U(rz[3]), -1.19, U(rz[1]), -1.02, (214, 205, 184), "W_OGR_FAKT", linetype="DASHED2", ltscale=S * .1)
    hu = uS - .675
    p.plant("Z1", hu, 10, zB)
    p.plant("KR1", U(G.yS(10450) + 1920), 10, zB, 4)
    for d in (2.62, 2.88):
        p.plant("B2", U(G.yS(10450) + d * 1000), 10, zB, 5)
    for u in [uT + .1 + i * .25 for i in range(int((uB - uT) / .25))]:
        z_ = zL + (zB - zL) * (u - uT) / (uB - uT)
        p.line((u, z_), (u + .02, z_ + .05), "W_OGR_ROSL", true_color=tc((90, 150, 60)))
    eye = (-1.0 + .12, 1.55)
    p.disc(*eye, .05, (40, 40, 40))
    p.line(eye, (hu, zB + 2.1), "W_OGR_FAKT", true_color=tc((200, 60, 40)), linetype="DASHED", ltscale=S * .15)
    ne = (uS + 1.1, -.60 + 1.6)
    p.disc(*ne, .05, (40, 40, 40))
    p.line(ne, (-.1, 1.2), "W_OGR_FAKT", true_color=tc((60, 90, 200)), linetype="DASHED", ltscale=S * .15)
    for h_, t_, c_ in ((60.3, "VI", (230, 150, 0)), (51.0, "VIII", (230, 150, 0)), (36.9, "III / IX", (230, 150, 0))):
        L_ = 2.1 / math.tan(math.radians(h_))
        p.line((hu, zB + 2.1), (hu - L_, zB), "W_OGR_FAKT", true_color=tc(c_), linetype="DASHED2", ltscale=S * .12)
        p.txt(t_, hu - L_ - .02, zB - .20, 1.5, style="OPIS-WB")
    p.hdim(0, uT, -1.42, fz(uT))
    p.hdim(uT, uB, -1.42, fz(uB - uT))
    p.hdim(uB, uS, -1.42, fz(uS - uB))
    p.vdim(uS + .28, -.60, zB + 2.1, fz(2.1 - .1 + .6))
    P = Y.placer(msp, sh, 24, 284, 392, 386)
    for t, u, zz, pr in (("salon, oczy 1,55 m", eye[0], eye[1], [(1, 1), (0, 1)]), ("wzrok z salonu: kwiaty, szałwia, ciemne tło", 7.0, 1.72, [(0, 1)]), ("oczy sąsiada na parterze — żywopłot zasłania", ne[0], ne[1], [(-1, 1), (0, 1)]), ("drenaż RZ, 2,8 m od żywopłotu", U(rz[3]) + .6, -1.1, [(-1, 0), (0, -1)]),
                         ("trawnik, spadek 0,5 %", 6.0, -.06, [(0, -1), (1, -1)]), ("koniec cienia żywopłotu w południe", hu - 3.2, zB - .12, [(-1, -1), (-1, 0)]), ("tarasik 1,5 m", .8, -.02, [(1, 1), (0, -1)])):
        lab(msp, P, S, [(t, 1.6, "OPIS-W")], p.p(u, zz), prefer=pr)
    # ---- Q–Q: y = −26,25 / gaj zach.–wsch.
    k = 75
    sh.t("Q–Q  Gaj: żywopłot, brzoza, plac zabaw (y −26,3) 1:75", 24, 280, 2.4, "S-OPISY", "OPIS-B")
    q = Y.Sec(sh, msp, 34, 134, k, -6.4)
    xw = G.xW(-26250) / 1000
    q.poly([(-6.4, -.6), (xw, -.6), (xw, -1.1), (-6.4, -1.1)], (196, 180, 150), None)
    q.ground([(xw + .12, -.1), (4.4, -.1)], .9, .25)
    q.rect(-2.75, -.40, 3.75, -.1, (186, 142, 100), None)
    q.rect(xw, -1.1, xw + .12, -.04, (196, 196, 196), "W-OGR-MALA")
    q.rect(xw + .03, -.04, xw + .09, 1.48, (50, 52, 54), None)
    b1 = next(pp for c, pp, t in G.TREES if t == "B1")[0] / 1000
    h20, w20 = RO.size("D1", 20)
    for c_, yr_ in (("D1", 20),):
        zb = 2.2
        pts = [(b1 + w20 / 2 * math.sin(t), -.1 + (zb + h20) / 2 + (h20 - zb) / 2 * math.cos(t)) for t in [i * math.pi / 30 for i in range(61)]]
        q.poly(pts, None, "W_OGR_ROSL", close=False, linetype="DASHED", ltscale=S * .2, true_color=tc((90, 130, 70)))
    q.plant("D1", b1, 10, -.1, 3)
    q.plant("Z1", xw + .675, 10, -.1)
    for i, u in enumerate((-3.75, -3.42, -2.95)):
        q.plant("T6", u, 10, -.1, i)
    x0, y0, x1, y1 = [v / 1000 for v in G.EQUIP[0][1].bounds]
    for u in (x0 + .05, x1 - .05):
        q.line((u, -.1), (u, 2.4), "W-OGR-MALA", lineweight=50, true_color=tc((150, 110, 70)))
    q.rect(x0, 1.05, x1, 1.12, PL.C["wood"], "W-OGR-MALA")
    for zz in (1.4, 1.65, 1.88):
        q.line((x0, zz), (x1, zz), "W-OGR-MALA")
    q.poly([(x0 - .15, 2.35), ((x0 + x1) / 2, 2.95), (x1 + .15, 2.35)], (110, 120, 116), "W-OGR-MALA")
    for l in G.LOGS[:1]:
        q.rect(l[0] / 1000 - .17, -.1, l[0] / 1000 + .17, .22, (190, 150, 104), "W-OGR-MALA")
    q.hdim(xw, b1, -1.45, fz(b1 - xw))
    q.vdim(-6.1, -.1, -.1 + RO.size("D1", 10)[0], fz(RO.size("D1", 10)[0], 1) + " po 10 latach")
    P = Y.placer(msp, sh, 24, 112, 176, 274)
    for t, u, zz, pr in (("po 20 latach 10,5 × 6,2 m", b1 + 2.4, 8.2, [(1, 1), (1, 0)]), ("podkrzesane do 2,2 m", b1 + 1.2, 2.6, [(1, 0), (1, -1)]), ("granica", xw, 1.5, [(-1, 1), (-1, 0)]), ("żywopłot 2,1 m", xw + .7, 1.9, [(1, 1), (0, 1)]), ("sesleria", -3.4, .3, [(1, 1), (1, 0)]), ("wieża ażurowa od góry", x1, 1.8, [(1, 0), (1, 1)])):
        lab(msp, P, S, [(t, 1.6, "OPIS-W")], q.p(u, zz), prefer=pr)
    # ---- R–R: y = −17,2, graby – trawnik – jacuzzi
    sh.t("R–R  Graby i jacuzzi (y −17,2) 1:75", 186, 280, 2.4, "S-OPISY", "OPIS-B")
    r = Y.Sec(sh, msp, 192, 134, k, -6.4)
    xw = G.xW(-17200) / 1000
    r.poly([(-6.4, -.6), (xw, -.6), (xw, -1.1), (-6.4, -1.1)], (196, 180, 150), None)
    r.ground([(xw + .12, -.07), (-1.42, -.05), (-1.42, -.02), (1.6, -.02)], .9, .25)
    r.rect(-1.42, -.07, 1.6, -.02, PL.C["terr"], "W-OGR-NAW")
    r.rect(xw, -1.1, xw + .12, -.04, (196, 196, 196), "W-OGR-MALA")
    r.rect(xw + .03, -.04, xw + .09, 1.48, (50, 52, 54), None)
    g5 = next(pp for c, pp, t in G.TREES if t == "G5")[0] / 1000
    from e6_wej import column_pts
    h20, w20 = RO.size("D3", 20)
    r.poly([(g5 + a, b - .07) for a, b in column_pts(w20, h20)], None, "W_OGR_ROSL", linetype="DASHED", ltscale=S * .2, true_color=tc((90, 130, 70)))
    r.plant("D3", g5, 10, -.07, 2)
    for i, d in enumerate((.35, .80, 1.50)):
        r.plant("T6", xw + d, 10, -.07, i)
    zb_, zt_ = G.PERG_H[0] / 1000, G.PERG_H[1] / 1000
    r.rect(-1.42, zb_, 1.6, zt_, (80, 82, 88), "W-OGR-MALA")
    r.rect(-1.42, -.02, -1.30, zb_, (80, 82, 88), "W-OGR-MALA")
    cx = G.TUB_C[0] / 1000
    r.rect(cx - 1, -.02, cx + 1, .68, (228, 226, 220), "W-OGR-MEBLE")
    r.rect(cx - .8, .1, cx + .8, .58, PL.C["water"], "W_OGR_FAKT")
    r.disc(cx, .95, .06, (40, 40, 40))
    r.hdim(xw, g5, -1.45, fz(g5 - xw))
    r.hdim(xw + 1.65, -1.42, -1.45, fz(-1.42 - xw - 1.65))
    P = Y.placer(msp, sh, 182, 112, 296, 274)
    pw10 = SUN.privacy_west(10)
    for t, u, zz, pr in ((f"po 20 latach {fz(h20, 1)} × {fz(w20, 1)} m", g5 + 1.0, 7.0, [(1, 1), (1, 0)]), ("po 10 latach 5,8 × 1,7 m", g5 + .7, 4.6, [(1, 0), (1, 1)]), (f"po 10 latach graby zasłaniają {fz(pw10 * 100, 0)} % widoku sąsiada", cx, 1.0, [(0, 1), (-1, 1)]), ("sesleria pod grabami", xw + 1.45, .3, [(1, 1), (1, 0)]), ("sąsiad zach.", -6.0, -.55, [(0, 1), (1, 1)])):
        lab(msp, P, S, [(t, 1.6, "OPIS-W")], r.p(u, zz), prefer=pr)
    # ---- T–T: y = −8,4, rabata wsch.
    sh.t("T–T  Rabata wsch. (y −8,4) 1:75", 306, 280, 2.4, "S-OPISY", "OPIS-B")
    t_ = Y.Sec(sh, msp, 312, 214, k, 17.8)
    xe = G.xE(-8400) / 1000
    t_.ground([(18.2, -.10), (xe - .12, -.10)], .75, .25)
    t_.rect(17.8, -.85, 18.2, 2.9, (206, 206, 206), "W-OGR-BUD")
    t_.rect(18.2, -.22, 18.7, -.10, (214, 205, 184), None)
    t_.poly([(xe, -.6), (xe + .7, -.6), (xe + .7, -.85), (xe, -.85)], (196, 180, 150), None)
    t_.rect(xe - .12, -.85, xe, -.04, (196, 196, 196), "W-OGR-MALA")
    t_.rect(xe - .09, -.04, xe - .03, 1.48, (50, 52, 54), None)
    t_.plant("T2", xe - .70, 10, -.10, 2)
    t_.plant("KR2", xe - .95, 10, -.10, 4)
    t_.plant("T6", xe - 1.5, 10, -.10, 1)
    t_.hdim(18.7, xe - 1.65, -1.2, fz(xe - 1.65 - 18.7))
    t_.hdim(xe - 1.65, xe, -1.2, "1,65")
    P = Y.placer(msp, sh, 302, 190, 392, 274)
    for t, u, zz, pr in (("trawnik", 19.6, -.08, [(0, 1)]), ("hortensje", xe - 1.0, 1.1, [(-1, 1), (-1, 0)]), ("miskant na wprost okien", xe - .6, 1.5, [(0, 1), (-1, 1)])):
        lab(msp, P, S, [(t, 1.6, "OPIS-W")], t_.p(u, zz), prefer=pr)
    # ---- tabele
    x = 404
    y = PL.table(sh, x, 388, [("Pora roku", 22), ("Główne wrażenie", 158)], [
        ("Wiosna", "Krokusy w trawach i pod świdośliwą (III), biały kwiat świdośliw (IV/V), pachnące lilaki przy ławce i oknie kuchni (V/VI). Trawy i hortensje są świeżo ścięte, więc kompozycję trzyma żywopłot, kosodrzewiny i białe pnie."),
        ("Lato", "Fioletowa wstęga szałwii na tle ciemnego żywopłotu (V–VII), lawenda przy podjeździe, kocimiętka od sypialni; od VI białe kule 'Strong Annabelle', od VII stożki 'Limelight' w osi salonu. Ostnica faluje przed placem."),
        ("Jesień", "Kłosy seslerii i miskanta, hortensje różowieją, świdośliwy i borówki czerwienieją, brzozy, graby i winorośl żółkną."),
        ("Zima", f"Zielony szkielet: żywopłot i kosodrzewiny, razem {fz(G.evergreen_share()[0] * 100, 0)} % rabat ozdobnych; białe pnie brzóz na ciemnym tle, suche kwiatostany hortensji i złoty miskant do drugiej połowy lutego, półzielona sesleria, suche liście grabów."),
    ], h=1.95, title="CZTERY PORY ROKU")
    y = PL.table(sh, x, y - 4, [("Piętro", 40), ("Wysokość", 24), ("Rośliny", 116)], [
        ("1. korony", "5–10 m", "brzozy, graby, świdośliwy — poza osią salonu, żeby nie zasłaniały nieba nad rabatą"), ("2. tło", "2,1 m", "żywopłot świerkowy"), ("3. krzewy i wysokie trawy", "1,3–1,8 m", "'Limelight', 'Strong Annabelle', miskant, lilaki"),
        ("4. zielone akcenty", "0,5–0,9 m", "kosodrzewiny — zawsze na końcu lub narożniku grupy"), ("5. dywan", "0,4–0,6 m", "sesleria (ogród) albo śmiałek (front), w nim szałwia, ostnica, kocimiętka")], h=1.95, title="PIĘTRA KOMPOZYCJI")
    y = PL.table(sh, x, y - 4, [("Kiedy ciąć — jeden termin dla całej rabaty", 180)], [
        ("Druga połowa II: miskant, śmiałek, sesleria (grabiami), potem żywopłot — dostęp jest wtedy wolny, a ptaki jeszcze nie gniazdują.",), ("III: hortensje. V: ewentualnie świece 'Pumilio'. VI: lilaki. VII: szałwia i kocimiętka. VIII: lawenda, korekta żywopłotu, brzozy.",)], h=1.95, title="CIĘCIE A WYGLĄD ZIMĄ")
    keyplan(msp, sh, 430, 262)
    matrix(msp, sh, 24, 109.5, rh=6.9)
    PL.S = 100.0
    path = src.OUT / "E6-12.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for r_ in access():
        print(r_)
    for f in (sheet_11, sheet_12):
        print(f())
