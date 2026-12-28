# -*- coding: utf-8 -*-
"""Arkusz IS-S1: pion S1 z 1.14 do wnęki SP12a w holu 2.01 i rozprowadzenie po poddaszu. Wynik: _build/instalacje/IS-S1.dxf.

Dane: budynek.yaml (piony.S1, urządzenia, ściany), pion_s1.yaml, poddasze_co_PD11.yaml. Kontrola kolizji podejść: kontrola()."""
import sys

import cad_instalacje_dom as C
from shapely.affinity import translate
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

PD, Y = C.PD, C.Y
D, S1, URZ = Y("pion_s1.yaml"), PD.BUD["instalacje"]["piony"]["S1"], PD.BUD["instalacje"]["urzadzenia"]
W = {"CO-Z": "S-CO-ZAS", "CO-P": "S-CO-POW", "ZW": "S-WOD-ZW", "CWU": "S-WOD-CWU", "CYR": "S-WOD-CYR"}
OTW = box(*S1["obudowa"])


def bryly():
    """{nazwa: (rzut, z0, z1)} urządzeń 1.14 z bazy oraz naczyń i osprzętu z projektu T1."""
    out = {}
    for k, u in URZ.items():
        if u["pom"] == "1.14":
            if "box" in u:
                x0, y0, z0, x1, y1, z1 = u["box"]
                out[k] = (box(x0, y0, x1, y1), z0, z1)
            else:
                x, y, z, d, h = u["walec"]
                out[k] = (Point(x, y).buffer(d / 2), z, z + h)
    import yaml
    p = yaml.safe_load((C.ROOT / "02_Kondygnacje/01_Parter/1.14_Pomieszczenie_techniczne/pokoj.yaml").read_text("utf8"))
    for k, v in p.get("technika_t1", {}).get("pomocnicze", {}).items():
        if k != "T02":
            out[k] = (box(v[0], v[1], v[3], v[4]), v[2], v[5])
    return out


def kontrola():
    bl, L = [], {k: (z, d, LineString(p)) for k, (z, d, p) in D["podejscia"].items()}
    for i, (k, (x, y, z0, _, d)) in enumerate(zip(W, S1["rury"])):
        z, dp, g = L[k]
        if (x, y) != tuple(g.coords[-1]) or z != z0 or d != dp:
            bl.append(f"{k}: podejście nie trafia w pion")
        for q, (b, a, c) in bryly().items():
            if a < z + d / 2 and c > z - d / 2 and g.buffer(d / 2).intersects(b):
                bl.append(f"{k} × {q}")
    n = list(L)
    for i, a in enumerate(n):
        for b in n[i + 1:]:
            (za, da, ga), (zb, db, gb) = L[a], L[b]
            if abs(za - zb) < (da + db) / 2 and ga.distance(gb) < (da + db) / 2:
                bl.append(f"{a} × {b}")
            for u, v in ((a, b), (b, a)):                       # pionowy odcinek u przechodzi przez poziom v
                x, y = L[u][2].coords[-1]
                if L[v][0] > L[u][0] and L[v][2].distance(Point(x, y)) < (L[u][1] + L[v][1]) / 2:
                    bl.append(f"pion {u} × podejście {v}")
    return bl


def rzut(r, kond, okno, sc, dx, meble=False):
    t = lambda g: translate(g, dx)
    dz = unary_union([box(*v["rect"]).buffer(1) for v in C.otwory(kond).values()])
    for s, g in C.sciany(kond):
        g = g.difference(dz).intersection(okno)
        if g.area > 100:
            r.wypelnij(t(g), (232, 230, 226))
            r.kreskuj(t(g), s["mat"][0], sc)
            r.wielokat(t(g), "A-SCIANA-PRZEKROJ", lineweight=35)
    for v in C.otwory(kond).values():
        g = box(*v["rect"]).intersection(okno)
        if g.area > 100:
            r.wielokat(t(g), "A-STOLARKA", lineweight=18)


def przekroje(r, sc, dx, opis=True, otulina=True):
    r.wielokat(translate(OTW, dx), "K-KOLIZJA", lineweight=35, linetype="KRESKOWA")
    x0, y0, x1, y1 = D["kable_T02"]
    r.wielokat(translate(box(x0, y0, x1, y1), dx), "E-TRASA", lineweight=35)
    for k, (x, y, _, _, d) in zip(W, S1["rury"]):
        r.m.add_circle((x + dx, y), d / 2, dxfattribs={"layer": W[k], "lineweight": 35})
        r.m.add_circle((x + dx, y), {"ZW": 12.5, "CWU": 10, "CYR": 8}.get(k, 13), dxfattribs={"layer": W[k], "lineweight": 18})


def arkusz():
    r = C.Rys("A1", "IS-S1", "Pion S1 — z kotłowni 1.14 do wnęki w holu 2.01 i po poddaszu", "1:5, 1:20, 1:50   •   osie w mm od osi 1/A, y ujemne na południe   •   rzędne od ±0,00", "Instalacje sanitarne", "1:5–1:50", C.model("0"), stadium=C.STADIUM)
    # 01 — poddasze 1:50, współrzędne rzeczywiste
    okno = box(2000, -13400, 12900, -3400)
    r.pt("01   Poddasze: od pionu do CO03 i łazienki 2.03   1:50", 30, 553, 3.4, gr=True)
    r.rzutnia(26, 345, 236, 202, (7300, -8420), 50)
    rzut(r, 1, okno, 50, 0)
    for b in ("CO-Z", "CO-P"):
        q = Y("poddasze_co_PD11.yaml")["magistrale_co"][b[-1]]
        r.linie(LineString([(x, -s) for x, s in q]), W[b], lineweight=40)
    WO = Y("poddasze_co_PD11.yaml")["woda"]
    for k, q in WO.items():
        g = LineString([(x, -s) for x, s in q])
        r.linie(g, "S-WOD-ZW", lineweight=35)
        if k != "WC3":
            r.linie(g.offset_curve(70), "S-WOD-CWU", lineweight=30)
        if k == "magistrala":
            r.linie(g.offset_curve(140), "S-WOD-CYR", lineweight=30)
    for t, p in (("2.01 Hol", (7300, -10300)), ("2.07 Strych techniczny", (6800, -12300)), ("2.02 Pokój dziecka 1", (5900, -5400)), ("2.03 Łazienka", (10000, -7300))):
        r.opis([t], p, 50, h=2.0, promien=0, w="A-POMIESZCZENIE", maxr=20)
    r.opis(["CO03"], (9160, -11400), 50, h=2.2, promien=3, w="S-CO-ZAS", maxr=30)
    r.opis(["Pion S1", "wnęka SP12a"], (2945, -8700), 50, h=2.2, promien=6, w="S-CO-ZAS", maxr=40)
    r.opis(["ZW, CWU, CYR"], (4300, -7400), 50, h=2.0, promien=3, w="S-WOD-ZW", maxr=30)
    r.opis(["2 × 26 × 3"], (4870, -9900), 50, h=2.0, promien=3, w="S-CO-ZAS", maxr=30)
    # 02 — kotłownia 1:20
    dx = 30000
    okno = box(1900, -9500, 4100, -6700)
    r.pt("02   Kotłownia 1.14, podejścia pod stropem   1:20", 290, 553, 3.4, gr=True)
    r.rzutnia(286, 402, 132, 145, (dx + 2960, -8130), 20)
    rzut(r, 0, okno, 20, dx)
    for k, (g, z0, z1) in bryly().items():
        if k in ("PC", "ZAS", "NW-W", "WODA", "CYR", "ZM"):
            r.wielokat(translate(g, dx), "W-MEBLE", lineweight=18)
            if k in ("PC", "ZAS", "ZM"):
                c = translate(g, dx).centroid
                r.tekst({"PC": "Pompa ciepła", "ZAS": "CWU 400 l", "ZM": "Zmiękczacz"}[k], (c.x, c.y + (170 if k == "ZAS" else 0)), 1.8, 20, w="A-POMIESZCZENIE", rot=90 if k == "ZM" else 0)
    for k, (z, d, p) in D["podejscia"].items():
        r.linie(translate(LineString(p), dx), W[k], lineweight=40)
    przekroje(r, 20, dx)
    r.opis(["Otwór w stropie", "475 × 150"], (dx + 2800, -8800), 20, h=2.0, promien=6, w="K-KOLIZJA", maxr=60)
    # 03 — wnęka 1:5
    dx = 60000
    okno = box(2560, -9010, 3330, -8420)
    r.pt("03   Wnęka SP12a w holu 2.01, otwór w stropie   1:5", 30, 326, 3.4, gr=True)
    r.rzutnia(26, 170, 180, 150, (dx + 2945, -8740), 5)
    rzut(r, 1, okno, 5, dx)
    przekroje(r, 5, dx)
    for k, (x, y, *_), o in zip(W, S1["rury"], ((-22, -14), (0, 0), (0, 0), (0, 0), (0, 0))):
        r.tekst(k, (dx + x, y), 1.8, 5, w="X-OPISY", gr=True, tlo=True)
    r.tekst("kable poddasza (P-253)", (dx + 3219, -8755), 1.9, 5, w="E-TRASA", tlo=True)
    r.m.add_circle((dx + 3060, -8705), 12.5, dxfattribs={"layer": "S-KAN", "lineweight": 25})
    r.tekst("SKR", (dx + 3060, -8728), 1.8, 5, w="X-OPISY", tlo=True)
    xs, ys = [q[0] for q in S1["rury"]], sorted({q[1] for q in S1["rury"]})
    r.wymiary([dx + v for v in [2770, 2785, *xs, 3260, 3113]][1:-1], -8480, 5, "x", odn=-8575, j="mm")
    r.wymiary([-8725, *ys, -8575], dx + 2640, 5, "y", odn=dx + 2785, j="mm")
    # 04 — przekrój 1:20, x–z w miejscu pionu
    dx = 90000
    r.pt("04   Przekrój przez pion, widok na północ   1:20", 222, 326, 3.4, gr=True)
    r.rzutnia(218, 118, 200, 202, (dx + 3100, 1900), 20)
    for g, m in ((box(3600, 0, 3720, 2800), "SILIKAT"), (box(2300, 2800, 4300, 3000), "ZELBET"), (box(2530, 3000, 2770, 3880), "SILIKAT")):
        for h in ([g.difference(box(2785, 2790, 3260, 3010))] if m == "ZELBET" else [g]):
            for h in getattr(h, "geoms", [h]):
                r.wypelnij(translate(h, dx), (232, 230, 226))
                r.wielokat(translate(h, dx), "A-SCIANA-PRZEKROJ", lineweight=35)
    for z, w in ((3140, "A-SCIANA-WYKONCZ"), (3215, "A-SCIANA-WYKONCZ"), (3230, "A-KONTUR")):
        r.linia((dx + 3728, z), (dx + 4300, z), w, lineweight=18)
    r.linia((dx + 2300, 0), (dx + 3600, 0), "A-KONTUR", lineweight=35)
    r.wielokat(box(dx + 3713, 3000, dx + 3728, 3880), "A-SCIANA-PRZEKROJ", lineweight=25)
    r.wielokat(box(dx + 2830, 0, dx + 3530, 1610), "W-MEBLE", lineweight=18)
    r.tekst("CWU 400 l", (dx + 3180, 800), 2.0, 20, w="A-POMIESZCZENIE")
    for k, (x, y, z0, z1, d) in zip(W, S1["rury"]):
        p = D["podejscia"][k][2]
        r.lam([(dx + p[0][0], z0), (dx + x, z0), (dx + x, z1), (dx + 4300, z1)], W[k], lineweight=35)
        r.tekst(f"{k} +{z0}", (dx + 3860, z0), 1.8, 20, w=W[k], tlo=True)
    r.tekst("hol 2.01", (dx + 4000, 3550), 2.0, 20, w="A-POMIESZCZENIE")
    for x_, r_, t_ in ((2915, 125, "EHA"), (3108, 62.5, "ETA-P"), (3441, 80, "SUP-P"), (3603, 105, "OKAP")):        # kanały pionu P-250
        r.wielokat(box(dx + x_ - r_, 3245, dx + x_ + r_, 3880), "S-WENT-KANAL", lineweight=18)
        r.tekst(t_, (dx + x_, 3650), 1.8, 20, w="A-POMIESZCZENIE", rot=90)
    r.tekst("pion SP12a", (dx + 3900, 3700), 2.0, 20, w="A-POMIESZCZENIE")
    r.tekst("1.14", (dx + 2560, 1300), 2.0, 20, w="A-POMIESZCZENIE")
    r.tekst("1.13 bez pionu", (dx + 4010, 800), 2.0, 20, w="A-POMIESZCZENIE")
    r.wymiary([0, 2800, 3000, 3230], dx + 2130, 20, "y", odn=dx + 2300, j="mm")
    # tabele
    X, B = 444, 387
    y = r.tabela(X, 548, [("Rura", 22), ("Wymiar", 62), ("Ø z otuliną", 32), ("X", 28), ("Y", 28), ("Poziom w 1.14", 40), ("Prowadzi do", 175)],
                 [(k, D["rury"][k], d, x, y_, f"+{z0}", D["cel"][k]) for k, (x, y_, z0, _, d) in zip(W, S1["rury"])], 2.4, 1.3, "Rury w pionie, osie w mm") - 9
    L = {n: sum(abs(b[0] - a[0]) + abs(b[1] - a[1]) for a, b in zip(q, q[1:])) / 1000 for n, q in Y("poddasze_co_PD11.yaml")["magistrale_co"].items()}
    for t, s in (("Przebieg", "Rury wychodzą z kotłowni 1.14 pionowo przez strop i wchodzą do obudowanej wnęki SP12a w holu 2.01. Od wnęki biegną w izolacji podłogi: para 26 × 3 dalej w podłodze holu i tuleją pod SP08 do rozdzielacza CO03 (P-252), woda przez drzwi D-2.02 i ściankę SP02 do łazienki 2.03."),
                 ("Spiżarnia", "Pion, obudowa i odsadzka nad drzwiami znikają z 1.13. Otwór 300 × 250 przy (5450; −8730) z PW IS nie jest potrzebny."),
                 ("Otwór w stropie", "Prostokąt X 2785…3260, Y −8725…−8575, wspólny z kablami. Leży poza belkami Poz-0.3 i Poz-0.5 oraz trzpieniem T-0.2. Zostawić przed betonowaniem. Zbrojenie krawędzi i zgodę określa konstruktor."),
                 ("Kable i woda", "Kable idą na wschód od rur, X 3115 do 3255, i dalej w górę szczeliną 80 w jętce X 3266 (P-253, IS-15). Poprzednie miejsce zasłaniało pięć rur i kanał wyrzutu. Rozdzielić płytą. Pod stropem 1.14 kable skręcają na północ, nad podejściami rur (najwyższe ma wierzch na +2492). W projekcie T1 przesunąć osłony T02."),
                 ("Podejścia w 1.14", "Odgałęzienia od przewodów projektu T1. Para CO dochodzi od północy nad rurami wody, na +2450 i +2380. Trasy trzeba wpisać do projektu T1."),
                 ("Kanały", "Kanał W-1.14 skręca przed otworem, na Y −8792, W-1.01 za nim, na Y −8640. Krzyżują się dwa razy. Rury poddasza leżą nad kanałami: kanał 51 mm, nad nim rura w otulinie, razem do 115 mm w izolacji 140 mm."),
                 ("Kanał TR-114", "Wariant transferu z projektu T1 krzyżuje rury w holu. Załamanie kanału przesunąć z Y −9070 na −9310, wtedy odstęp w rzucie wynosi co najmniej 70 mm."),
                 ("Rewizja", "W pionie SP12a biegną też cztery kanały wentylacji (P-250, IS-13). Zostawić dwie rewizje 300 × 300 na H 400. Skropliny wyrzutu SKR Ø25 schodzą przez otwór do syfonu w 1.14. Dać zawory odcinające każdej rury w 1.14."),
                 ("Uszczelnienie", "Po montażu przejście przez strop uszczelnić akustycznie. Otulina bez przerw. Rur nie zalewać na sztywno."),
                 ("Długość", f"Para CO na poddaszu: zasilanie {C.L2(L['Z'])} m, powrót {C.L2(L['P'])} m w rzucie.")):
        r.pt(t, X, y - 2.8, 2.7, gr=True)
        y = r.pakapit(s, X + 46, y, B - 50, 2.7) - 4
    if y < 75:
        raise ValueError(f"IS-S1: opis wchodzi na tabelkę, y={y:.0f}")
    C.legenda(r, [("S-CO-ZAS", None, "zasilanie CO"), ("S-CO-POW", None, "powrót CO"), ("K-KOLIZJA", "KRESKOWA", "otwór w stropie"), ("S-WOD-ZW", None, "woda zimna"), ("S-WOD-CWU", None, "ciepła woda"), ("S-WOD-CYR", None, "cyrkulacja")])
    return r


if __name__ == "__main__":
    from kontrola_rysunkow import sprawdz
    b = kontrola()
    print("kolizje:", b)
    f = C.OUT / "IS-S1.dxf"
    arkusz().d.saveas(f)
    w = sprawdz(f)
    print("IS-S1", "OK" if not w[0] else w[0][:8])
    sys.exit(bool(b or w[0]))
