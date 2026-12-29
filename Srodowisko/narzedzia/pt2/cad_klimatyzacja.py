# -*- coding: utf-8 -*-
"""Arkusze klimatyzacji domu: IS-K1 parter, IS-K2 poddasze, IS-K3 przekroje, jednostki zewnętrzne i bilans.
Dane i kontrole: klimatyzacja.py. Wynik: Srodowisko/_build/instalacje/IS-K*.dxf; druk cadcraft_arkusze.py."""
import sys

from shapely.affinity import translate
from shapely.geometry import LineString, box

import cad_instalacje_dom as C
import cad_pion_s1 as S1
import klimatyzacja as K

D, Z, J, T, SK, POS = K.D, K.Z, K.J, K.T, K.D["skropliny"], K.POS
W, S = "S-KLIMA", "S-SKROPLINY"
L2 = C.L2
KOL = (214, 232, 240)
X, B = 572, 259


def ark(nr, tytul, skala):
    return C.Rys("A1", nr, tytul, f"{skala}   •   osie w mm od osi 1/A, y ujemne na południe   •   rzędne od ±0,00", "Instalacje sanitarne — klimatyzacja", skala, C.model("1", "2026-12-29"), stadium=C.STADIUM)


def bryla(r, g, w=W, rgb=KOL):
    r.wypelnij(g, rgb)
    r.wielokat(g, w, lineweight=50)


def wiazka(r, pkt):
    g = LineString(pkt)
    r.linie(g, W, lineweight=50)
    r.wielokat(g.buffer(45, cap_style=2, join_style=2), W, lineweight=13)


def opisy(r, y, wiersze, x=X, b=B, lewo=40):
    for t, s in wiersze:
        r.pt(t, x, y - 2.6, 2.6, gr=True)
        y = r.pakapit(s, x + lewo, y, b - lewo - 2, 2.5) - 3
    if y < 70:
        raise ValueError(f"kolumna wchodzi na tabelkę: {y:.0f}")
    return y


def jednostki(r, y, lista):
    return r.tabela(X, y, [("Nr", 14), ("Pokój", 44), ("Model", 42), ("Chłód kW", 24), ("Oś X / Y", 40), ("Oś H", 20), ("Spód H", 22), ("Rury m", 22), ("Kabel", 31)],
                    [(k, f"{J[k]['pom']} {C.NAZWY[J[k]['pom']]}", J[k]["model"], L2(J[k]["kW"]), f"{J[k]['xy'][0]} / {J[k]['xy'][1]}", J[k]["h"], round(J[k]["h"] - J[k]["wym"][2] / 2), L2(K.dlugosc(k)), J[k]["kabel"]) for k in lista],
                    2.2, 1.1, "Jednostki wewnętrzne") - 7


def rzut(r, kond, okno, sc):
    pom = f"{kond + 1}.00"
    C.podklad(r, sc, pom, okno)
    for q, g in C.dom(pom).pomieszczenia().items():
        g = g.intersection(okno)
        if g.area > 5e5:
            g = max(getattr(g, "geoms", [g]), key=lambda a: a.area)
            c = g.representative_point()
            r.opis([f"{q} {C.NAZWY[q]}"], (c.x, c.y), sc, h=2.4, promien=0, w="A-POMIESZCZENIE", maxr=70)


def detale(r, y):
    """Dwa narożniki 1:10: wyjście rur w stropie i skropliny."""
    sc = 10
    for nr, k, tyt, okno, dx, x in (("02", "W3", "W3 i szafka W01 w WC", box(11180, -11620, 12380, -10320), 40000, X), ("03", "W2", "W2 i ściana SW15", box(15000, -10700, 16250, -9500), 60000, X + 131)):
        cx, cy = okno.centroid.coords[0]
        r.pt(f"{nr}   {tyt}   1:10", x, y - 8, 3.0, gr=True)
        r.rzutnia(x, y - 143, 126, 131, (dx + cx, cy), sc)
        S1.rzut(r, 0, okno, sc, dx)
        g = K.obrys(k).intersection(okno)
        bryla(r, translate(g, dx))
        r.tekst(k, (dx + g.centroid.x, g.centroid.y), 2.6, sc, w=W, gr=True)
        q, o = SK[k], T[k]["strop"]
        r.linie(translate(LineString(q["pkt"]), dx), S, lineweight=40)
        r.m.add_circle((dx + o["xy"][0], o["xy"][1]), o["d"] / 2, dxfattribs={"layer": "K-KOLIZJA", "lineweight": 40})
        sx, sy, z = q["syfon"]
        r.m.add_circle((dx + sx, sy), 45, dxfattribs={"layer": S, "lineweight": 40})
        t = lambda s, a, b, w, gr=False: r.tekst(s, (dx + a, b), 2.2, sc, al="ML", w=w, gr=gr, tlo=True)
        if k == "W3":
            t(f"otwór w stropie Ø{o['d']}", 11720, -11430, "K-KOLIZJA", True)
            t(f"X {o['xy'][0]}, Y {o['xy'][1]}", 11720, -11475, "K-KOLIZJA")
            t(f"syfon suchy H {z}", 11850, -10640, S, True)
            t("w szafce W01, do podejścia WC", 11850, -10685, S)
            t("1.08 WC", 12000, -11000, "A-POMIESZCZENIE")
        else:
            r.linie(translate(LineString(q["kanal"]), dx), "S-KAN", lineweight=40)
            r.linia((dx + 16150, -9950), (dx + 16150, -10450), "S-KAN", lineweight=40)
            r.linia((dx + 15330, -9910), (dx + 15330, -9800), "K-KOLIZJA", lineweight=13)
            t(f"otwór w stropie Ø{o['d']}", 15050, -9720, "K-KOLIZJA", True)
            t(f"X {o['xy'][0]}, Y {o['xy'][1]}", 15050, -9765, "K-KOLIZJA")
            r.linia((dx + 15540, -10105), (dx + 15540, -10290), S, lineweight=13)
            t(f"syfon suchy H {z}, z dostępem", 15620, -10290, S, True)
            t("DN50 pod płytą", 15680, -10130, "S-KAN")
            t("KA-W", 16020, -10490, "S-KAN")


def k1():
    r, sc = ark("IS-K1", "Klimatyzacja — parter: salon z jadalnią (W3), sypialnia (W2), jednostki zewnętrzne", "1:25"), 25
    okno = box(7800, -17900, 20400, -7300)
    r.rzutnia(26, 88, 514, 440, (14100, -12600), sc)
    r.polnoc(548, 530, 6)
    r.podzialka(30, 72, sc, 2)
    rzut(r, 0, okno, sc)
    for k in ("W2", "W3"):
        g = K.obrys(k)
        bryla(r, g)
        x, y = J[k]["xy"]
        u, v = (14300, -11560) if k == "W2" else (10050, -11640)
        r.tekst(f"{k}  {J[k]['model']}", (u, v), 2.4, sc, al="ML", w=W, gr=True, tlo=True)
        r.tekst(f"spód +{round(J[k]['h'] - 149.5)}, detal {'03' if k == 'W2' else '02'}", (u, v - 110), 2.2, sc, al="ML", w=W, tlo=True)
        a, b = ((x, y - 300), (x, y - 1000)) if J[k]["kier"] == "S" else ((x - 300, y), (x - 1000, y))
        r.linia(a, b, W, lineweight=25)
        for s in (-1, 1):
            r.linia(b, (b[0] + 60 * s, b[1] + 100) if J[k]["kier"] == "S" else (b[0] + 100, b[1] + 60 * s), W, lineweight=25)
        o = T[k]["strop"]
        r.m.add_circle(o["xy"], o["d"] / 2, dxfattribs={"layer": "K-KOLIZJA", "lineweight": 40})
    for k in ("W2", "W3"):
        q = SK[k]
        r.linie(LineString(q["pkt"]), S, lineweight=40)
        x, y, z = q["syfon"]
        r.m.add_circle((x, y), 45, dxfattribs={"layer": S, "lineweight": 40})
    r.linie(LineString(SK["W2"]["kanal"]), "S-KAN", lineweight=40)
    for q in C.trasy()["rury"]:
        if q["id"] in ("KA-W", "WC2"):
            C.linia_tnij(r, LineString(q["pkt"]), okno, "S-KAN", lineweight=25)
    r.lam([(18130, -12639), (18150, -12639), (18150, -17830), (16140, -17830)], "A-SCIANA-WYKONCZ", lineweight=25)
    r.tekst("lico elewacji", (17900, -17760), 2.0, sc, w="A-POMIESZCZENIE")
    p = POS["plyta"]["box"]
    r.wielokat(box(*p), "A-SCIANA-WYKONCZ", lineweight=25)
    x, y, d = POS["rura_spustowa"]
    r.m.add_circle((x, y), d, dxfattribs={"layer": "S-KAN", "lineweight": 25})
    r.linia((x + d, y), (18960, y), "S-KAN", lineweight=13)
    r.tekst("rura spustowa RS5", (19000, y), 2.2, sc, al="ML", w="S-KAN")
    for k, v in Z.items():
        x0, y0, x1, y1 = v["box"]
        bryla(r, box(*v["box"]))
        r.linia((x0, y1 - v["zawory"]), (x1, y1 - v["zawory"]), W, lineweight=18)
        c = (y0 + y1) / 2
        r.linia((x1 + 30, c - 250), (x1 + 230, c - 250), W, lineweight=25)
        for q in (-1, 1):
            r.linia((x1 + 230, c - 250), (x1 + 170, c - 250 + 35 * q), W, lineweight=25)
        r.tekst(f"{k}  {v['model']}", (19000, c + 110), 2.4, sc, al="ML", w=W, gr=True)
        r.tekst(f"800 × 285 × {v['z'][1] - v['z'][0]}, spód +{v['z'][0]}", (19000, c), 2.2, sc, al="ML", w=W)
        r.tekst(f"{v['masa_kg']} kg, {v['obwod']}".replace(".", ","), (19000, c - 110), 2.2, sc, al="ML", w=W)
        ye = T[v["dla"]]["podloga"][-1][1]
        r.wielokat(box(18000, ye - 45, 18060, ye + 45), W, lineweight=40)
    r.wymiary([-12639, -13300, *(q for v in Z.values() for q in (v["box"][3], v["box"][1]))], 18900, sc, "y", odn=18680, j="mm")
    r.wymiary([13654, 14255, 14461, 15259, 15466], -11350, sc, "x", odn=-10300, j="mm")
    r.wymiary([-11383, -10585, -9884], 11080, sc, "y", odn=11300, j="mm")
    y = jednostki(r, 553, ("W2", "W3"))
    f = lambda q, m=1: L2(q, m)
    y = r.tabela(X, y, [("Jednostki zewnętrzne", 91), *((k, 56) for k in Z)],
                 [("Model", *(v["model"] for v in Z.values())), ("Chłodzi", *(C.NAZWY[J[v["dla"]]["pom"]] if v["dla"] != "W3" else "strefa dzienna" for v in Z.values())),
                  ("Chłód nominalny / najwyższy", *(f"{f(J[v['dla']]['kW'])} / {f(v['chlod_max_kW'])} kW" for v in Z.values())),
                  ("Pobór, prąd największy", *(f"{f(v['pobor_kW'], 2)} kW, {f(v['prad_max_A'])} A" for v in Z.values())),
                  ("Obwód, faza", *(f"{v['obwod']}, {v['faza']}" for v in Z.values())), ("Aparat, kabel", *(f"RCBO {'C16' if v['zabezpieczenie_A'] == 16 else 'C10'} 30 mA, YKY 3×2,5" for v in Z.values())),
                  ("R32: fabryczny + dopełnienie", *(f"{f(v['R32_kg'], 2)} kg + {K.dopelnienie(v['dla']):.0f} g" for v in Z.values())),
                  ("Masa, moc akustyczna", *(f"{f(v['masa_kg'])} kg, {v['LwA']} dB(A)" for v in Z.values()))], 2.0, .9, "Trzy niezależne układy") - 6
    dol = opisy(r, y, [
        ("Zakres", "Trzy jednostki według decyzji inwestora: strefa dzienna, sypialnia, siłownia. Bez rezerw do innych pokoi."),
        ("W3", "Wisi na ścianie WC 1.08, nawiew nad stołem w stronę kuchni i salonu. Łopatki ustawić na południowy zachód, nie na krzesła."),
        ("W2", "Nad drzwiami D-1.07. Przesunięta o 264 mm na wschód, bo poprzednie położenie wchodziło 58 mm w szafę. Powietrze płynie przejściem, obok łóżka."),
        ("Jednostki zewnętrzne", "Stoją na wspólnej płycie w opasce, 1,06 m na południe od okna garderoby, poza lamelami. Między nimi 350 mm na dojście do zaworów."),
        ("Cisza w sypialni", "Płyta i jednostki nie dotykają domu. Nie wieszać ich na elewacji: za ścianą stoi łóżko. Szczegół na IS-K3."),
        ("Rury", "Bruzda do stropu, otwór Ø100, dalej ukosem w ociepleniu podłogi poddasza, arkusz IS-K2. Jeden odcinek miedzi, bez łączeń w ścianie i podłodze."),
        ("Skropliny", "Odpływ grawitacyjny, bez pompek. W2: rura w bruździe, syfon suchy w SW15, DN50 pod płytą do KA-W. W3: przez ścianę do szafki W01 w WC, syfon i podejście WC. Syfony dostępne do czyszczenia."),
        ("Przed betonem", "Odcinek DN50 dla W2 ułożyć przed płytą na gruncie. Dwa otwory Ø100 w stropie zostawić przed betonowaniem, za zgodą konstruktora."),
        ("Bruzdy", "Tylko w ścianach działowych SW19a, SW17 i SW15, głębokość do 50 mm. Ścian nośnych nie kuć."),
        ("Elektryka", "Kabel 4G1,5 biegnie razem z rurami. Trzy obwody z RPral, każdy na innej fazie (P-322), sprawdza elektryk."),
        ("Podstawa", "Wymiary i limity z instrukcji producenta. Modele to propozycja, przy zamianie powtórzyć sprawdzenie.")])
    detale(r, dol)
    C.legenda(r, [(W, None, "jednostki i wiązki rur"), ("A-SCIANA-WYKONCZ", None, "płyta pod jednostki"), (S, "KRESKOWA", "skropliny"), ("S-KAN", None, "kanalizacja pod płytą"), ("K-KOLIZJA", None, "otwór w stropie")])
    return r


def k2():
    r, sc = ark("IS-K2", "Klimatyzacja — poddasze: siłownia (W17) i trasy rur w podłodze", "1:25"), 25
    okno = box(9300, -17900, 18900, -7300)
    r.rzutnia(26, 88, 514, 440, (14100, -12600), sc)
    r.polnoc(548, 530, 6)
    r.podzialka(30, 72, sc, 2)
    rzut(r, 1, okno, sc)
    for k, l in C.kanaly().items():
        for g in l:
            q = g.buffer(66, cap_style=2, join_style=2).intersection(okno)
            if q.area > 100:
                r.wielokat(q, "S-WENT-KANAL", lineweight=9)
    for k in T:
        wiazka(r, T[k]["podloga"])
    r.linie(LineString(SK["W17"]["pkt"]), S, lineweight=40)
    bryla(r, K.obrys("W17"))
    r.tekst("W17  " + J["W17"]["model"], (13720, -13130), 2.4, sc, al="ML", w=W, gr=True, tlo=True)
    r.tekst(f"spód H {round(J['W17']['h'] - 149.5)}", (13720, -13230), 2.2, sc, al="ML", w=W, tlo=True)
    for k, p in (("W3", (14800, -12263)), ("W2", (16250, -11249)), ("W17", (15250, -13318))):
        r.opis([f"{k}  rury 6,35 + 9,52, kabel"], p, sc, h=2.2, promien=5, w=W, maxr=60)
    r.tekst("skropliny W17, PVC 32, spadek 1 %", (17080, -16560), 2.0, sc, w=S, tlo=True)
    for k in ("W2", "W3"):
        o = T[k]["strop"]
        r.m.add_circle(o["xy"], o["d"] / 2, dxfattribs={"layer": "K-KOLIZJA", "lineweight": 40})
        r.opis([f"z parteru, {k}"], o["xy"], sc, h=2.0, promien=7, w="K-KOLIZJA", maxr=70)
    for k, o in D["otwory"].items():
        x, y = o["xy"]
        h = 90 if k == "SP06" else 120
        r.wielokat(box(x - h, y - o["d"] / 2, x + h, y + o["d"] / 2), "K-KOLIZJA", lineweight=40)
        r.opis([f"{k}  Ø{o['d']}"], (x, y), sc, h=2.2, promien=7, w="K-KOLIZJA", maxr=80)
    for k, v in Z.items():
        r.wielokat(box(*v["box"]), W, lineweight=18)
        r.tekst(k, (18442, (v["box"][1] + v["box"][3]) / 2), 2.2, sc, w=W, rot=90)
    r.wymiary([13640, 14560, 14950, 17440, 17730], -16700, sc, "x", odn=-16600, j="mm")
    r.wymiary([-10085, *(o["xy"][1] for k, o in D["otwory"].items() if k != "SP06"), -17410], 18900, sc, "y", odn=18650, j="mm")
    r.wymiary([11600, 13460], -11330, sc, "x", odn=-11250, j="mm")
    y = jednostki(r, 553, ("W17",))
    y = r.tabela(X, y, [("Otwór", 28), ("Oś X / Y", 48), ("Oś z", 26), ("Ø mm", 24), ("Ściana", 60), ("Dla", 73)],
                 [(k, f"{o['xy'][0]} / {o['xy'][1]}", f"+{o['z']}", o["d"], "nośna wewnętrzna 18 cm" if k == "SP06" else "zewnętrzna wschodnia", o["dla"]) for k, o in D["otwory"].items()]
                 + [(f"strop {k}", f"{T[k]['strop']['xy'][0]} / {T[k]['strop']['xy'][1]}", "+2800", T[k]["strop"]["d"], "strop żelbetowy 20 cm", k) for k in ("W2", "W3")], 2.2, 1.1, "Otwory do zgody konstruktora") - 7
    y = r.tabela(X, y, [("Trasa w podłodze", 34), ("Punkty załamań X / Y od osi 1/A", 201), ("Rury m", 24)],
                 [(k, "   •   ".join(f"{a} / {b}" for a, b in T[k]["podloga"]), L2(K.dlugosc(k))) for k in ("W2", "W3", "W17")], 2.0, 1.0, "Trasy wiązek") - 7
    opisy(r, y, [
        ("Trasa", "Rury leżą w ociepleniu podłogi, na stropie, pod rurami ogrzewania. Idą ukosem, najkrótszą drogą, i się nie krzyżują. Każda wychodzi przez ścianę wschodnią nad swoją jednostką i schodzi pionowo w ociepleniu elewacji. Punkty załamań podaje tabela."),
        ("Kanały", "Wiązki krzyżują kanały rekuperacji W-1.08, W-1.06 i N-1.07, zawsze jeden naraz. Kanał 51 mm i rury 32 mm razem mają 83 mm i mieszczą się w 140 mm ocieplenia."),
        ("Ściana SP06", "Jeden wiercony otwór Ø100 w najniższej warstwie bloczków. Ściana jest nośna, dlatego potrzebna jest zgoda konstruktora. Przejście drzwiami odpada: leżą tam już dwa kanały i wiązka by się nie zmieściła."),
        ("Ściana SP07", "Ściana działowa między 2.05 a siłownią. Dla W2 i W3 dwa przejścia 200 × 60 w pierwszej warstwie bloczków."),
        ("W17", "Nad lustrem T16, zejście rur w bruździe ściany działowej SP07 na X 14560. Lustra nie kotwić w pasie 14 460–14 660."),
        ("Skropliny W17", "Rura PVC 32 obok wiązki, spadek co najmniej 1 %, od +3120 do +3055. Dalej w ociepleniu elewacji, wylot z siatką nad opaską żwirową za AC-W17."),
        ("Wykonanie", "Miedź chłodnicza w izolacji co najmniej 9 mm, łuki od R100, bez łączeń w podłodze. Połączenia lutowane, dostępne przy jednostkach. Próba azotem i próżnia przed zakryciem, zdjęcia z miarą."),
        ("Nawiew", "W17 kierować wzdłuż sufitu na wolną część sali, nie na osobę na bieżni.")])
    C.legenda(r, [(W, None, "jednostka i wiązki rur"), (S, "KRESKOWA", "skropliny W17"), ("S-WENT-KANAL", None, "kanał rekuperacji parteru"), ("K-KOLIZJA", None, "otwór do zgody konstruktora")])
    return r


def mur(r, g, m="SILIKAT", sc=20):
    r.wypelnij(g, (232, 230, 226))
    r.kreskuj(g, m, sc)
    r.wielokat(g, "A-SCIANA-PRZEKROJ", lineweight=35)


def k3():
    r = ark("IS-K3", "Klimatyzacja — widoki ścian, jednostki zewnętrzne, przekrój podłogi, bilans", "1:5, 1:20, 1:25")
    sc = 20
    tyt = lambda t, x, y: r.pt(t, x, y, 3.2, gr=True)
    # 01 W3, widok na wschód: oś pozioma = −y (północ po lewej)
    dx = 20000
    u = lambda y: dx - y - 9900
    tyt("01   W3 na ścianie WC, widok od jadalni   1:20", 30, 553)
    r.rzutnia(26, 398, 124, 150, (u(-10900), 1420), sc)
    r.lam([(u(-9899), 0), (u(-11779), 0), (u(-11779), 2800), (u(-9899), 2800)], "A-KONTUR", zam=True, lineweight=35)
    mur(r, box(u(-9899), 2800, u(-11779), 3000), "ZELBET")
    x0, z0 = u(-10585), J["W3"]["h"] - 149.5
    bryla(r, box(x0, z0, x0 + 798, z0 + 299))
    r.linia((x0 + 30, z0 + 45), (x0 + 768, z0 + 45), W, lineweight=18)
    r.tekst("W3", (x0 + 399, z0 + 170), 2.6, sc, w=W, gr=True)
    xs = u(-11450)
    r.wielokat(box(xs - 45, 2350, xs + 45, 3000), W, lineweight=25)
    r.linia((x0 + 798, 2400), (xs, 2400), W, lineweight=35)
    xk = u(-10640)
    r.lam([(xk, z0 + 30), (xk, 1300)], S, lineweight=40)
    r.m.add_circle((xk, 1300), 45, dxfattribs={"layer": S, "lineweight": 40})
    r.opis(["w szafce W01 po stronie WC", "syfon suchy H 1300"], (xk, 1300), sc, h=1.9, promien=6, w=S, maxr=60)
    r.tekst("rury do stropu", (xs - 70, 2700), 1.9, sc, al="MR", w=W)
    r.wymiary([0, z0, z0 + 299, 2800], u(-11779) + 200, sc, "y", odn=u(-11779), j="mm")
    r.wymiary([u(-9899), x0, x0 + 798, xs, u(-11779)], 700, sc, "x", odn=900, j="mm")
    # 02 W2, widok na północ
    dx = 40000
    tyt("02   W2 nad drzwiami sypialni, widok na północ   1:20", 158, 553)
    r.rzutnia(154, 398, 136, 150, (dx + 14800, 1420), sc)
    t = lambda a, b, c, d: box(dx + a, b, dx + c, d)
    r.wielokat(t(13654, 0, 15466, 2800), "A-KONTUR", lineweight=35)
    mur(r, t(13654, 2800, 15466, 3000), "ZELBET")
    r.wielokat(t(14360, 0, 15280, 2080), "A-STOLARKA", lineweight=25)
    r.wielokat(t(13654, 80, 14255, 2780), "W-MEBLE", lineweight=25)
    r.tekst("szafa", (dx + 13950, 1300), 2.2, sc, w="A-POMIESZCZENIE")
    r.tekst("D-1.07", (dx + 14820, 1100), 2.2, sc, w="A-POMIESZCZENIE")
    z0 = J["W2"]["h"] - 149.5
    bryla(r, t(14461, z0, 15259, z0 + 299))
    r.linia((dx + 14491, z0 + 45), (dx + 15229, z0 + 45), W, lineweight=18)
    r.tekst("W2", (dx + 14860, z0 + 170), 2.6, sc, w=W, gr=True)
    r.wielokat(t(15285, 2350, 15375, 3000), W, lineweight=25)
    mur(r, t(15466, 0, 15615, 2800))
    r.lam([(dx + 15259, 2190), (dx + 15540, 2175), (dx + 15540, 0)], S, lineweight=40)
    r.m.add_circle((dx + 15540, 500), 45, dxfattribs={"layer": S, "lineweight": 40})
    r.tekst("syfon suchy", (dx + 15640, 520), 1.9, sc, al="ML", w=S, gr=True)
    r.tekst("H 500, w SW15", (dx + 15640, 460), 1.9, sc, al="ML", w=S)
    r.wymiary([0, 2080, z0, z0 + 299, 2800], dx + 15800, sc, "y", odn=dx + 15640, j="mm")
    r.wymiary([dx + v for v in (13654, 14255, 14461, 15259, 15466)], 1750, sc, "x", odn=1950, j="mm")
    # 03 W17, widok na północ, rzędne od posadzki poddasza
    dx = 60000
    tyt("03   W17 nad lustrem w siłowni, widok na północ   1:20", 302, 553)
    r.rzutnia(298, 398, 136, 150, (dx + 14520, 1250), sc)
    dach = lambda x: (6880 - abs(x - 13450) * .57735 - 520) - 3230
    r.linia((dx + 13460, 0), (dx + 15700, 0), "A-KONTUR", lineweight=35)
    r.linia((dx + 13460, dach(13460)), (dx + 15700, dach(15700)), "A-KONTUR", lineweight=35)
    r.tekst("skos dachu", (dx + 15150, 2020), 1.9, sc, w="A-POMIESZCZENIE", rot=-30)
    r.wielokat(t(13700, 120, 15300, 1950), "W-MEBLE", lineweight=25)
    r.tekst("lustro T16", (dx + 14100, 1100), 2.2, sc, w="A-POMIESZCZENIE")
    z0 = J["W17"]["h"] - 149.5
    bryla(r, t(13686, z0, 14484, z0 + 299))
    r.linia((dx + 13716, z0 + 45), (dx + 14454, z0 + 45), W, lineweight=18)
    r.tekst("W17", (dx + 14085, z0 + 170), 2.6, sc, w=W, gr=True)
    r.wielokat(t(14515, -170, 14605, z0 + 150), W, lineweight=25)
    r.lam([(dx + 14484, z0 + 25), (dx + 14640, z0 + 20), (dx + 14640, -110)], S, lineweight=40)
    r.opis(["bruzda w SP07", "rury i skropliny"], (dx + 14600, 700), sc, h=1.9, promien=7, w=W, maxr=60)
    r.wymiary([0, z0, z0 + 299], dx + 13580, sc, "y", odn=dx + 13680, j="mm")
    # 04 jednostka zewnętrzna: przekrój x–z w osi AC-W3, za ścianą sypialnia
    dx = 80000
    tyt("04   Jednostki zewnętrzne przy sypialni, przekrój   1:25", 30, 384)
    r.rzutnia(26, 150, 150, 228, (dx + 17900, 1950), 25)
    mur(r, t(17640, 0, 17880, 2750), sc=25)
    mur(r, t(16500, 2800, 17880, 3000), "ZELBET", 25)
    mur(r, t(17640, 2750, 17880, 2800), "ZELBET", 25)
    mur(r, t(17490, 3000, 17730, 3950), sc=25)
    for g in (t(17880, -470, 18130, 3000), t(17730, 3000, 18130, 3530), t(17730, 3530, 17930, 3950)):
        r.wielokat(g, "A-SCIANA-WYKONCZ", lineweight=25)
    r.linia((dx + 18150, -470), (dx + 18150, 3530), "A-SCIANA-WYKONCZ", lineweight=13)
    for z in (3140, 3230):
        r.linia((dx + 16500, z), (dx + 17490, z), "A-SCIANA-WYKONCZ", lineweight=18)
    e, v = D["elewacja"], Z["AC-W3"]
    z0, z1 = v["z"]
    r.linia((dx + 16500, 3063), (dx + e["x"], 3055), W, lineweight=50)
    r.lam([(dx + e["x"], 3055), (dx + e["x"], 400), (dx + 18230, 400), (dx + 18230, 250), (dx + 18320, 250)], W, lineweight=50)
    P = POS["plyta"]
    a0, _, a1, _ = P["box"]
    mur(r, t(a0, P["z"][0], a1, P["z"][1]), "ZELBET", 25)
    r.wielokat(t(a0 - 50, P["z"][0] - 400, a1 + 50, P["z"][0]), "A-SCIANA-WYKONCZ", lineweight=18)
    r.tekst("kruszywo 400", (dx + (a0 + a1) / 2, P["z"][0] - 200), 1.9, 25, w="A-POMIESZCZENIE")
    r.wypelnij(t(a0 + 20, P["z"][1], a1 - 20, z0), (70, 70, 74))
    bryla(r, t(18300, z0, 18585, z1))
    r.tekst("AC-W3", (dx + 18442, (z0 + z1) / 2), 2.4, 25, w=W, gr=True, rot=90)
    r.linia((dx + 18660, -60), (dx + 19500, -60), "A-KONTUR", lineweight=50)
    r.linia((dx + 18150, -60), (dx + a0, -60), "A-KONTUR", lineweight=50)
    r.wielokat(t(17145, 250, 17600, 1150), "W-MEBLE", lineweight=18)
    r.tekst("łóżko", (dx + 17370, 700), 2.0, 25, w="A-POMIESZCZENIE")
    r.tekst("1.07", (dx + 17000, 1900), 2.2, 25, w="A-POMIESZCZENIE")
    r.tekst("2.06", (dx + 17000, 3600), 2.2, 25, w="A-POMIESZCZENIE")
    for q, (a, b), zt in (("rury w ociepleniu, uchwyty z gumą", (e["x"], 2200), 2200), ("pętla rur przed ścianą", (18230, 400), 1350), ("guma 100 mm", (18600, 70), 1150)):
        r.lam([(dx + a, b), (dx + 18650, zt)], W, lineweight=13)
        r.tekst(q, (dx + 18680, zt), 2.0, 25, al="ML", w=W, tlo=True)
    r.wymiary([P["z"][0], P["z"][1], z0, z1], dx + 18900, 25, "y", odn=dx + 18660, j="mm")
    r.wymiary([dx + q for q in (17880, 18150, a0, a1)], -800, 25, "x", odn=-560, j="mm")
    # 05 przekrój podłogi 1:5 w miejscu skrzyżowania z kanałem
    dx = 100000
    tyt("05   Podłoga poddasza, wiązka nad kanałem   1:5", 196, 384)
    r.rzutnia(192, 300, 150, 78, (dx + 330, 3085), 5)
    mur(r, box(dx, 2900, dx + 600, 3000), "ZELBET", 5)
    for a, b in ((3000, 3140), (3140, 3210), (3210, 3230)):
        r.wielokat(box(dx, a, dx + 600, b), "A-SCIANA-WYKONCZ", lineweight=25)
    r.wielokat(box(dx + 60, 3000, dx + 540, 3051), "S-WENT-KANAL", lineweight=35)
    r.tekst("kanał 51 × 132", (dx + 170, 3025), 2.0, 5, w="S-WENT-KANAL")
    for x_, d, i in ((270, 6.35, 24.4), (302, 9.52, 27.5)):
        for q in (d, i):
            r.m.add_circle((dx + x_, 3051 + i / 2), q / 2, dxfattribs={"layer": W, "lineweight": 35})
    r.m.add_circle((dx + 330, 3057), 5.5, dxfattribs={"layer": "E-TRASA", "lineweight": 35})
    for i in (90, 290, 490):
        r.m.add_circle((dx + i, 3149), 8, dxfattribs={"layer": "S-CO-ZAS", "lineweight": 35})
    for z, s in ((3108, "EPS 140"), (3182, "jastrych z rurą ogrzewania"), (2950, "strop")):
        r.tekst(s, (dx + 460, z), 2.0, 5, w="A-POMIESZCZENIE")
    r.wymiary([3000, 3051, 3079, 3140, 3230], dx + 640, 5, "y", odn=dx + 600, j="mm")
    # 06 schemat
    dx = 120000
    tyt("06   Schemat połączeń", 196, 286)
    r.rzutnia(192, 150, 240, 130, (dx + 2400, 1300), 20)
    for i, k in enumerate(("W2", "W3", "W17")):
        z, v = 2150 - i * 850, Z[K.ZEWN[k]]
        bryla(r, t(100, z - 150, 1300, z + 250))
        r.tekst(f"{k}  {L2(J[k]['kW'])} kW", (dx + 700, z + 110), 2.8, 20, w=W, gr=True)
        r.tekst(J[k]["model"], (dx + 700, z - 60), 2.0, 20, w=W)
        bryla(r, t(2950, z - 150, 4150, z + 250))
        r.tekst(K.ZEWN[k], (dx + 3550, z + 110), 2.8, 20, w=W, gr=True)
        r.tekst(v["model"], (dx + 3550, z - 60), 2.0, 20, w=W)
        r.linia((dx + 1300, z + 90), (dx + 2950, z + 90), W, lineweight=50)
        r.linia((dx + 1300, z + 30), (dx + 2950, z + 30), W, lineweight=25)
        r.tekst(f"6,35 + 9,52, {L2(K.dlugosc(k))} m, 4G1,5", (dx + 2125, z + 170), 2.0, 20, w=W)
        r.linia((dx + 700, z - 150), (dx + 700, z - 330), S, lineweight=40)
        r.tekst({"W17": "skropliny na opaskę żwirową", "W2": "skropliny do KA-W", "W3": "skropliny do podejścia WC"}[k], (dx + 760, z - 270), 2.0, 20, w=S, al="ML")
        r.linia((dx + 3550, z - 150), (dx + 3550, z - 330), "E-SILA", lineweight=50)
        r.tekst(f"{v['obwod']}, RCBO C{v['zabezpieczenie_A']}, {v['faza']}", (dx + 3500, z - 270), 2.0, 20, w="E-SILA", al="MR")
    # tabele
    x, y = 446, 548
    z = {k: K.zyski(k) for k in J}
    W0 = lambda v: f"{v:.0f}"
    y = r.tabela(x, y, [("Bilans w upalne popołudnie, W", 145), ("W2 sypialnia", 60), ("W3 strefa dzienna", 65), ("W17 siłownia", 60), ("Razem", 55)],
                 [("Ludzie, sprzęt, przegrody, powietrze", *(W0(sum(v for _, v in z[k]["wiersze"])) for k in ("W2", "W3", "W17")), W0(sum(v for q in z.values() for _, v in q["wiersze"]))),
                  ("Słońce przez okna, żaluzje opuszczone", *(W0(z[k]["slonce_zal"]) for k in ("W2", "W3", "W17")), W0(sum(q["slonce_zal"] for q in z.values()))),
                  ("Razem z żaluzjami", *(W0(z[k]["razem"]) for k in ("W2", "W3", "W17")), W0(sum(q["razem"] for q in z.values()))),
                  ("Razem bez żaluzji", *(W0(z[k]["bez_zal"]) for k in ("W2", "W3", "W17")), W0(sum(q["bez_zal"] for q in z.values()))),
                  ("Moc jednostki", *(W0(J[k]["kW"] * 1000) for k in ("W2", "W3", "W17")), W0(sum(q["kW"] for q in J.values()) * 1000))], 2.4, 1.3, "Dobór mocy") - 8
    ko = K.kontrole()
    y = r.tabela(x, y, [("Sprawdzenie", 170), ("Wynik", 185), ("Ocena", 30)], [(a, c, "OK" if b else "NIE") for a, b, c in ko], 2.2, .9, "Kontrole z modelu domu") - 8
    y = r.tabela(x, y, [("Warunek", 120), ("Szacunek", 145), ("Co zrobić", 120)], K.warunki(), 2.2, 1.0, "Do pilnowania") - 8
    opisy(r, y, [("Założenia bilansu", "Szacunek do doboru, nie projektowe obliczenie zysków. Słońce 450 W/m² od południa i 600 W/m² od zachodu, g szyb 0,5, żaluzje przepuszczają 15 %. Chłodzenia podłogą nie odliczono. Każda jednostka wystarcza także przy podniesionych żaluzjach, W3 bez zapasu.")], x, 385, 45)
    return r


def main():
    from kontrola_rysunkow import sprawdz
    zle = [q for q in K.kontrole() if not q[1]]
    print("kontrole:", len(K.kontrole()), "niespełnione:", zle)
    C.OUT.mkdir(parents=True, exist_ok=True)
    for f in (k1, k2, k3):
        r = f()
        p = C.OUT / f"IS-{f.__name__.upper()}.dxf"
        r.d.saveas(p)
        w = sprawdz(p)[0]
        print(p.stem, "OK" if not w else f"{len(w)}: {w[:6]}")
        zle += w
    return zle


if __name__ == "__main__":
    sys.exit(bool(main()))
