# -*- coding: utf-8 -*-
"""Zbiorczy rzut otworów dla konstruktora: OT-1 strop i ściany, OT-2 tuleje kabli w stropie, OT-3 przejścia przez fundamenty.
Położenia czytane z bazy (budynek, klimatyzacja, wentylacja, trasy, punkty) i z cad_gabinet_inst.TULEJE. Kontrola: kontrola(). Wynik: _build/instalacje/OT-*.dxf."""
import json
import re
import sys

import yaml
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import cad_instalacje_dom as C

Y, BUD = C.Y, C.PD.BUD
INS = BUD["instalacje"]
AR = yaml.safe_load((C.ROOT / "Srodowisko/dane/architektura.yaml").read_text("utf8"))
SC, X, B = 50, 436, 395
KAB_MIN = 2600                                    # od tej wysokości kabel schodzi przez płytę wprost do punktu
STROP = box(2527, -17560, 17880, -3529).difference(box(2527, -13200, 8820, -17560 - 1)).union(box(120, -9680, 2527, -6760))


def belki():
    return {k: box(*v["rect"]) for k, v in {**BUD["belki"], **AR["belki"]}.items()}


def trzpienie():
    out = {}
    for k, v in BUD["trzpienie"]["parter"].items():
        out[k] = unary_union([box(*q) for q in (v if isinstance(v[0], list) else [v])])
    return out


def nosne():
    return unary_union([g for s, g in C.sciany(0) if s.get("klasa") in ("nosna", "zewn")]).difference(unary_union([box(*v["rect"]) for v in C.otwory(0).values()]))


def otwory():
    """[(nr, do czego, wymiar, x, y, obrys, gdzie, pytanie)]; obrys w rzucie, wymiar jak na budowie."""
    kl, we = Y("klimatyzacja.yaml"), Y("wentylacja_ac.yaml")["wentylacja"]
    o = []

    def a(nr, co, wym, x, y, g, gdzie, pyt):
        o.append((nr, co, wym, round(x), round(y), g, gdzie, pyt))
    kolo = lambda x, y, d: Point(x, y).buffer(d / 2)
    x0, y0, x1, y1 = INS["piony"]["S1"]["obudowa"]
    a("S1", "pion ogrzewania i wody, kable", f"{x1 - x0} × {y1 - y0}", (x0 + x1) / 2, (y0 + y1) / 2, box(x0, y0, x1, y1), "strop", "K-01")
    a("S3", "zsyp prania", "Ø300", 11920, -6760, kolo(11920, -6760, 300), "strop", "K-03")
    for i, k in enumerate(("W3", "W2"), 4):
        s = kl["trasy"][k]["strop"]
        a(f"S{i}", f"klimatyzacja {k}", f"Ø{s['d']}", *s["xy"], kolo(*s["xy"], s["d"]), "strop", "K-04")
    x, y, *_ = INS["piony"]["KS1"]["rury"][0]
    a("S6", "pion kanalizacji KS1, rura Ø110", "Ø160*", x, y, kolo(x, y, 160), "strop", "K-20")
    x0, y0, x1, y1 = BUD["dach"]["komin"]["rdzen"][0]
    a("S7", "komin kominka, wymiar po wyborze systemu", "do ustalenia", (x0 + x1) / 2, (y0 + y1) / 2, box(x0, y0, x1, y1), "strop", "K-21")
    nowe = [k for k in we if k.endswith("b")]                                   # P-327: drugie zawory dostają numery od S23, żeby stare się nie przesunęły
    nr = {k: f"S{i}" for i, k in [*enumerate((k for k in we if k not in nowe), 8), *enumerate(nowe, 23)]}
    for k in sorted(we, key=lambda q: int(nr[q][1:])):
        p = we[k].get("strop", we[k]["xy"])                                      # W-1.14: otwór nad garażem, zawór pod stropem dalej (P-327)
        a(nr[k], f"zawór wentylacji {k}", "Ø150" if k == "N-1.04" else "Ø150*", *p, kolo(*p, 150), "strop", "K-05")
    for i, (k, q) in enumerate(C.OTWORY_RPRAL.items(), 21):
        a(f"S{i}", f"kable z rozdzielnicy RPral, {k}", "100 × 150", (q[0] + q[2]) / 2, (q[1] + q[3]) / 2, box(*q), "strop", "K-23")
    r = AR["otwory"]["O11"]["rect"]
    m = (r[0] + r[2]) / 2
    a("M1", "rury podłogówki pod oknem O11", "700 × 250", m, (r[1] + r[3]) / 2, box(m - 350, r[1], m + 350, r[3]), "SW01, od wieńca fundamentowego", "K-06")
    r = AR["otwory"]["D4"]["rect"]
    a("M2", "drzwi spiżarni D4, wymiar z PB", "800 × 2220", (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, box(*r), "ścianka 12 cm", "K-07")
    for i, (k, v) in enumerate(kl["otwory"].items(), 1):
        x, y = v["xy"]
        a(f"P{i}", f"klimatyzacja {v['dla']}, oś +{v['z'] / 1000:.2f}".replace(".", ","), f"Ø{v['d']}", x, y, box(x - 120, y - v["d"] / 2, x + 120, y + v["d"] / 2) if k != "SP06" else box(x - 90, y - v["d"] / 2, x + 90, y + v["d"] / 2), "ściana poddasza " + k.split("-")[0], "K-13")
    x, y, z = INS["kanaly"]["CZERP"]["pkt"][0]
    a("P5", f"czerpnia rekuperacji, kanał Ø200 z izolacją 50, oś +{z / 1000:.2f}".replace(".", ","), "Ø300", 2650, y, box(2530, y - 150, 2770, y + 150), "ściana zach. poddasza", "K-22")
    return o


def tuleje():
    """[(nr, x, y, średnica, punkty)] — tuleje kabli w stropie. Pokój 1.04 według IE-1.04, pozostałe: punkty stropowe z bazy."""
    import cad_gabinet_inst as G
    P = json.loads((C.BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    t = [(f"1.04 {n}", round(x), round(y), int(re.sub(r"\D", "", d)), op.split("→")[-1].strip()) for n, x, y, d, op in G.TULEJE if n != "O1"]
    bok = {"J3": (0, 60), "GN84": (0, 60), **C.trasy()["kabel_bokiem"]}         # obok kanałów Flat 51 (P-325); J3 i GN84: odsunięte od trzpieni T-0.1/8 i T-0.5
    plyta = STROP.difference(box(*BUD["strop_otwor"]))
    t += [(k, v[2] + bok.get(k, (0, 0))[0], v[3] + bok.get(k, (0, 0))[1], 32, v[0]) for k, v in sorted(P.items(), key=lambda q: (q[1][0], q[0])) if v[4] >= KAB_MIN and v[0] not in ("1.04", "1.15") and k != "RH05" and plyta.contains(Point(v[2], v[3]))]
    # RH05: kabel przez otwór zaworu W-1.05; J2 i kamery na elewacji leżą poza płytą
    return t


def fundamenty():
    """[(nr, rura, średnica, x, y, ława)] — skrzyżowania rur pod posadzką z ławami."""
    lin = [(q["id"], q["dn"], LineString(q["pkt"])) for q in C.trasy()["rury"] if q["w"] == "S-KAN"]
    k = INS["kanaly"]["KOMINEK"]
    lin.append(("powietrze do kominka", f"Ø{k['d']}", LineString([q[:2] for q in k["pkt"]][:-1])))
    lawy = {n: unary_union([box(*q) for q in v]) for n, v in BUD["fundamenty"]["lawy"].items()}
    lawy.update({n: box(*v) for n, v in BUD["fundamenty"]["stopy"].items()})
    out = []
    for n, dn, g in lin:
        for l, b in lawy.items():
            q = g.intersection(b)
            if q.length > 1:
                c = q.interpolate(.5, normalized=True) if q.geom_type == "LineString" else q.representative_point()
                out.append((n, dn, round(c.x), round(c.y), l))
    return [(f"F{i}", *q) for i, q in enumerate(out, 1)], lin


def kontrola():
    """Kolizje otworów stropu z belkami i trzpieniami, otwory nad ścianą nośną, otwory wchodzące na siebie, otwory poza płytą."""
    bl, uw = [], []
    N, S = nosne(), [q for q in otwory() if q[6] == "strop"]
    for nr, co, _, x, y, g, *_ in S:
        for k, b in {**belki(), **trzpienie()}.items():
            if g.intersects(b):
                bl.append(f"{nr} {co} × {k}")
        if g.intersects(N):
            uw.append(f"{nr} {co}: nad ścianą nośną, {g.intersection(N).area / g.area:.0%} otworu")
        if not STROP.covers(g):
            bl.append(f"{nr} {co}: poza płytą")
    for i, a in enumerate(S):
        for b in S[i + 1:]:
            if a[5].distance(b[5]) < 50:
                uw.append(f"{a[0]} {a[1]} i {b[0]} {b[1]}: {a[5].distance(b[5]):.0f} mm")
    for nr, x, y, d, op in tuleje():
        g = Point(x, y).buffer(d / 2)
        for k, b in {**belki(), **trzpienie()}.items():
            if g.intersects(b):
                bl.append(f"tuleja {nr} ({op}) × {k}")
        for q in S:
            if g.intersects(q[5]):
                uw.append(f"tuleja {nr} w otworze {q[0]}")
    return bl, uw


# ============================================================ arkusze
def ark(nr, tytul):
    r = C.Rys("A1", nr, tytul, "1:50   •   osie w mm od osi 1/A, y ujemne na południe   •   rzędne od ±0,00", "Koordynacja — materiał dla konstruktora", "1:50", C.model(*(("9", "2026-12-29") if nr == "OT-1" else ("7", "2026-12-29") if nr == "OT-2" else ("6",))), stadium="KOORDYNACJA — DO UZGODNIENIA")
    r.rzutnia(24, 82, 404, 470, (9050, -8800), SC)
    r.polnoc(412, 538, 6)
    r.podzialka(30, 66, SC, 5)
    return r


def tlo(r, nadproza=True):
    dz = unary_union([box(*v["rect"]).buffer(1) for v in C.otwory(0).values()])
    for s, g in C.sciany(0):
        g = g.difference(dz)
        if g.area > 100:
            r.wypelnij(g, (214, 212, 208) if s.get("klasa") in ("nosna", "zewn") else (238, 236, 232))
            r.wielokat(g, "A-SCIANA-PRZEKROJ", lineweight=25)
    for v in C.otwory(0).values():
        r.wielokat(box(*v["rect"]), "A-STOLARKA", lineweight=9)
    if nadproza:
        for k, b in belki().items():
            r.wielokat(b, "A-NAD", lineweight=35)
        for g in trzpienie().values():
            for q in getattr(g, "geoms", [g]):
                r.wypelnij(q, (150, 150, 150))
        r.wielokat(box(*BUD["strop_otwor"]), "A-NAD", lineweight=35)
        r.tekst("otwór schodów", (7800, -9080), 1.8, SC, w="A-NAD", tlo=True)


def osie_siatki(r):
    r.wymiary([-120, 480, 5980, 7860], 420, SC, "x", odn=120, j="mm")
    r.wymiary([-3529, -4769, -5669, -8329, -9169, -11839, -12639, -17560], 18560, SC, "y", odn=17900, j="mm")


def pokoje(r, prz=None):
    for q, g in C.dom("1.00").pomieszczenia().items():
        c = g.representative_point()
        r.opis([q], (c.x, c.y), SC, h=2.6, promien=0, w="A-POMIESZCZENIE", maxr=40, przeszkody=prz)


def noty(r, y, wiersze, lewo=44, x=X, b=B, dol=72):
    for t, s in wiersze:
        r.pt(t, x, y - 2.4, 2.4, gr=True)
        y = r.pakapit(s, x + lewo, y, b - lewo - 2, 2.4) - 2.6
    if y < dol:
        raise ValueError(f"kolumna wchodzi na tabelkę: {y:.0f}")
    return y


def ot1():
    r = ark("OT-1", "Otwory w stropie nad parterem i w ścianach")
    tlo(r)
    O = otwory()
    prz = unary_union([q[5].buffer(40) for q in O])
    for nr, co, wym, x, y, g, gdzie, pyt in O:
        r.wypelnij(g, (255, 214, 210) if gdzie == "strop" else (206, 226, 250))
        r.wielokat(g, "K-KOLIZJA" if gdzie == "strop" else "S-WOD-ZW", lineweight=50)
        if gdzie == "strop":
            a, b, c, d = g.bounds
            for p in (((a, b), (c, d)), ((a, d), (c, b))):
                r.linia(*p, "K-KOLIZJA", lineweight=13)
    osie_siatki(r)
    for nr, co, wym, x, y, g, gdzie, pyt in O:
        r.opis([nr], (x, y), SC, h=2.6, promien=2.5 + max(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) / 2 / SC, w="K-KOLIZJA" if gdzie == "strop" else "S-WOD-ZW", maxr=30, przeszkody=prz)
    pokoje(r, prz)
    kol = [("Nr", 13), ("Do czego", 138), ("Wymiar", 30), ("Oś X", 24), ("Oś Y", 26), ("Najbliższa belka lub trzpień", 68), ("Gdzie", 56), ("Pytanie", 20), ("Ocena", 20)]
    import kontrola_konstrukcji as KK
    oc = {q[0]: "PW K" if q[0] == "S7" else "B" if q[5] or q[6] else "A" for q in KK.strop()}

    def bl(g):
        k, d = min(((k, g.distance(b)) for k, b in {**belki(), **trzpienie()}.items()), key=lambda q: q[1])
        return f"{k}, {d:.0f} mm"
    yt = r.tabela(X, 556, kol, [(nr, co, wym, x, y, bl(g) if gdzie == "strop" else "—", gdzie, pyt, oc.get(nr, "C")) for nr, co, wym, x, y, g, gdzie, pyt in O], 2.2, .75, "Otwory, osie w mm") - 7
    noty(r, yt, [("Oznaczenia", "Czerwone: otwory w stropie. Zielone: otwory w ścianach, M na parterze, P na poddaszu. Przerywane: belki z PW K. Szare pola: trzpienie."),
                 ("Gwiazdka", "Średnica założona, do potwierdzenia przez projektanta sanitarnego. Dla zaworów przyjęto jak w N-1.04: otwór Ø150 pod zawór Ø125."),
                 ("Kable", "S21 i S22 to wyjście kabli z rozdzielnicy w pralni, pod suchą wnęką A14 łazienki 2.03, poza natryskiem. Tuleje Ø32–Ø50 pokazuje OT-2, przejścia rur przez fundamenty OT-3."),
                 ("Skreślone", "S2 (okap Ø220) i M4 (nawiew przy okapie Ø180): okap pracuje jako pochłaniacz (P-324). Tych otworów nie wykonywać."),
                 ("Ocena A", "Otwór mieści się między prętami #12 co 24 cm (K-20, K-21). Pręty rozsunąć, nie przecinać."),
                 ("Ocena B", "Przy każdej krawędzi 2#12 dołem i górą, 60 cm poza otwór, i 1#12 ukośnie w narożach. Stal zastępuje przecięte pręty."),
                 ("Ocena C", "Otwór w murze lub ściance. Omija trzpienie i wieńce. P5: pas 4–7 cm pod skośnym wieńcem zabetonować razem z wieńcem."),
                 ("Zatwierdzenie", "Ocena według PW konstrukcji. Konstruktor zatwierdza ją przed zbrojeniem stropu.")])
    return r


def ot2():
    r = ark("OT-2", "Tuleje kabli w stropie nad parterem")
    tlo(r)
    T = tuleje()
    for q in otwory():
        if q[6] == "strop":
            r.wielokat(q[5], "K-KOLIZJA", lineweight=13)
    prz = unary_union([Point(q[1], q[2]).buffer(60) for q in T])
    for nr, x, y, d, op in T:
        r.m.add_circle((x, y), 45, dxfattribs={"layer": "E-TRASA", "lineweight": 40})
        r.linia((x - 70, y), (x + 70, y), "E-TRASA", lineweight=9)
        r.linia((x, y - 70), (x, y + 70), "E-TRASA", lineweight=9)
    osie_siatki(r)
    for nr, x, y, d, op in T:
        r.opis([nr.replace("1.04 ", "")], (x, y), SC, h=1.8, promien=2, w="E-OPIS", maxr=26, przeszkody=prz, gr1=False)
    pokoje(r, prz)
    n = -(-len(T) // 3)
    kol, dol = [("Tuleja", 25), ("Punkt", 44), ("Ø", 10), ("X", 23), ("Y", 25)], []
    for i in range(3):
        cz = T[i * n:(i + 1) * n]
        dol.append(r.tabela(X + i * 133, 556, kol, [(nr, op if nr.startswith("1.04") else f"pokój {op}", d, round(x), round(y)) for nr, x, y, d, op in cz], 2.0, .6, ("Tuleje, osie w mm", "ciąg dalszy", "ciąg dalszy")[i]))
    noty(r, min(dol) - 7, [("Zasada", "Kable leżą na stropie w ociepleniu podłogi poddasza. Do lampy, czujki lub głośnika schodzą przez tuleję Ø32 nad punktem. Tam, gdzie wypada kanał wentylacji, tuleja jest obok, a kabel dochodzi po stropie."),
                           ("Lampy", "Lampy i czujniki są natynkowe, bez puszek w betonie (P-229). Potrzebny jest tylko otwór na kabel. Można go wywiercić po betonowaniu, jeśli konstruktor na to pozwoli (K-05)."),
                           ("Gabinet 1.04", "Tuleje T1–T15 według IE-1.04, razem z zejściami do gniazd i łączników."),
                           ("Czego brakuje", "Zejść kabli do gniazd i łączników w pozostałych pokojach jeszcze nie rozmieszczono. Będą przy ścianach. Garaż ma osobny stropodach, bez tych tulei. Kamery na elewacji i lampa schodów J2 dostają kable przez ścianę."),
                           ("WC 1.08", "Dwa punkty według bazy domu.")])
    return r


def ot3():
    r = ark("OT-3", "Rury pod posadzką parteru i fundamenty")
    F, lin = fundamenty()
    for g in [box(*q) for v in BUD["fundamenty"]["lawy"].values() for q in v] + [box(*v) for v in BUD["fundamenty"]["stopy"].values()]:
        r.wypelnij(g, (232, 230, 226))
        r.wielokat(g, "A-SCIANA-PRZEKROJ", lineweight=18)
    tlo(r, False)
    for n, dn, g in lin:
        r.linie(g, "S-KAN" if dn != "Ø120" else "S-WENT-KANAL", lineweight=50)
    prz = unary_union([Point(q[3], q[4]).buffer(120) for q in F])
    for q in F:
        r.m.add_circle((q[3], q[4]), 130, dxfattribs={"layer": "K-KOLIZJA", "lineweight": 50})
    osie_siatki(r)
    for q in F:
        r.opis([q[0]], (q[3], q[4]), SC, h=2.6, promien=4.5, w="K-KOLIZJA", maxr=30, przeszkody=prz)
    pokoje(r, prz)
    import kontrola_konstrukcji as KK
    W = KK.rury()[0]
    y = r.tabela(X, 556, [("Nr", 16), ("Rura", 92), ("Średnica", 36), ("X", 34), ("Y", 36), ("Ława lub stopa", 110)], F, 2.4, 1.0, "Rury nad ławami, środek skrzyżowania w mm") - 8
    y = r.tabela(X, y, [("Rura", 66), ("Średnica", 26), ("X", 26), ("Y", 28), ("Dno", 26), ("Wierzch", 28), ("Przejście przez ścianę", 195)],
                 [(q[0], q[1], q[3], q[4], *(f"{v / 1000:+.2f}".replace(".", ",").replace("-", "−") for v in q[5:7]), q[7]) for q in W], 2.4, 1.0, "Tuleje w ścianach fundamentowych, rzędne w m od ±0,00") - 8
    noty(r, y, [("Ławy", "Wierzch ław i stóp −1,40, spód −1,80 (K-5…K-9). Wszystkie rury leżą wyżej, więc ław się nie przebija."),
                ("Ściany", "Bloczki od −1,40 do −0,54, wieniec WF od −0,54 do −0,29. Tuleje mieszczą się w bloczkach. Wieńca nie przecinać."),
                ("Spadki", "Ø160 1,5 %, Ø110 2 %, Ø40 i Ø50 2,5 %. Dno wylotu Ø160 w ścianie północnej −1,30."),
                ("Woda gruntowa", "Tuleje wykonać jako szczelne, z łańcuchem uszczelniającym."),
                ("Poza arkuszem", "Wejście wody, sondy pompy ciepła, dolewka i wyjście wody do ogrodu przechodzą przez ściany 1.14. Ich przepusty opisuje projekt ogrodu E6."),
                ("Zatwierdzenie", "Rzędne policzono z PW K. Konstruktor i projektant sanitarny zatwierdzają je przed fundamentami.")])
    C.legenda(r, [("S-KAN", None, "kanalizacja pod posadzką"), ("S-WENT-KANAL", "KRESKOWA", "powietrze do kominka Ø120"), ("K-KOLIZJA", None, "skrzyżowanie")])
    return r


def main():
    from kontrola_rysunkow import sprawdz
    C.OUT.mkdir(parents=True, exist_ok=True)
    b, u = kontrola()
    print("BŁĘDY:", b, "\nUWAGI:", *u, sep="\n  ")
    zle = bool(b)
    for f in (ot1, ot2, ot3):
        r = f()
        p = C.OUT / f"{r.nr}.dxf"
        r.d.saveas(p)
        w = sprawdz(p)
        print(r.nr, "OK" if not w[0] else w[0][:6])
        zle |= bool(w[0])
    return zle


if __name__ == "__main__":
    sys.exit(main())
