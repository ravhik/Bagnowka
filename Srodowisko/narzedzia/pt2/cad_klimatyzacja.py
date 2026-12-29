# -*- coding: utf-8 -*-
"""Projekt wykonawczy klimatyzacji: IS-K1 parter, IS-K2 poddasze, IS-K3 podejścia do jednostek wewnętrznych, IS-K4 rozwinięcia tras,
IS-K5 detale przejść i jednostki zewnętrzne, IS-K6 materiały, wykonanie, próby i kontrole.
Dane i kontrole: klimatyzacja.py. Wynik: Srodowisko/_build/instalacje/IS-K*.dxf; druk cadcraft_arkusze.py."""
import math
import sys

from shapely.affinity import translate
from shapely.geometry import LineString, Point, box

import cad_instalacje_dom as C
import cad_pion_s1 as S1
import klimatyzacja as K

D, Z, J, T, SK, POS = K.D, K.Z, K.J, K.T, K.D["skropliny"], K.POS
W, S = "S-KLIMA", "S-SKROPLINY"
L2 = C.L2
KOL = (214, 232, 240)
X, B = 572, 259


def ark(nr, tytul, skala):
    return C.Rys("A1", nr, tytul, f"{skala}   •   osie w mm od osi 1/A, y ujemne na południe   •   rzędne od ±0,00", "Instalacje sanitarne — klimatyzacja", skala, C.model("3" if nr in ("IS-K2", "IS-K4", "IS-K5", "IS-K6") else "2", "2026-12-29"), stadium=C.STADIUM)


def bryla(r, g, w=W, rgb=KOL):
    r.wypelnij(g, rgb)
    r.wielokat(g, w, lineweight=50)


KOLW = {"gaz": W, "ciecz": "S-CO-POW", "sygnal": "T-AUTOMATYKA", "zasilanie": "E-SILA"}
EL = {e["id"]: e for e in K.EL}


def tasma(r, g, i, dx=0, os_=True):
    """Pojedynczy przewód: obrys otuliny i oś w kolorze przewodu."""
    if dx:
        g = translate(g, dx)
    r.wielokat(g.buffer(EL[i]["d"] / 2, cap_style=2, join_style=1), KOLW[i], lineweight=18)
    if os_:
        r.linie(g, KOLW[i], lineweight=35 if "cu" in EL[i] else 18)


def wiazka(r, k):
    for i in EL:
        tasma(r, K.przewod(k, i), i)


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
    for nr, k, tyt, okno, dx, x in (("02", "W3", "W3 i szafka W01 w WC", box(11180, -11620, 12380, -10320), 40000, X), ("03", "W2", "W2 i ściana SW15", box(14400, -10700, 15660, -9500), 60000, X + 131)):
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
        u = T[k]["bruzda"]["xy"]
        for e, c in K.ODS_BR.items():                   # trzy przewody w bruździe; z lewej, patrząc na jednostkę, kabel
            r.m.add_circle((dx + u[0], u[1] + c) if k == "W3" else (dx + u[0] - c, u[1]), EL[e]["d"] / 2, dxfattribs={"layer": KOLW[e], "lineweight": 35})
        if k == "W3":
            r.linia((dx + 11570, u[1] - 45), (dx + 11570, o["xy"][1]), W, lineweight=18, linetype="KRESKOWA")
            t(f"otwór w stropie Ø{o['d']}", 11720, -11090, "K-KOLIZJA", True)
            t(f"X {o['xy'][0]}, Y {o['xy'][1]}", 11720, -11135, "K-KOLIZJA")
            t("rury z lewej, Y −10632", 11720, -10470, W, True)
            t(f"syfon suchy H {z}", 11850, -10585, S, True)
            t("w szafce W01, do podejścia WC", 11850, -10630, S)
            t("1.08 WC", 12000, -11350, "A-POMIESZCZENIE")
        else:
            t(f"otwór w stropie Ø{o['d']}", 14420, -9720, "K-KOLIZJA", True)
            t(f"X {o['xy'][0]}, Y {o['xy'][1]}", 14420, -9765, "K-KOLIZJA")
            r.linia((dx + 15540, -10105), (dx + 15540, -10290), S, lineweight=13)
            t(f"syfon suchy H {z}", 15180, -10350, S, True)
            t("w SW15, DN50 do KA-W", 15180, -10395, S)


def zewn_rzut(r, k, dx=0, dy=0):
    """Pion w ociepleniu, wyjście z elewacji, zwój i podejście do zaworów w rzucie."""
    v = Z[k]
    ye, x0, y1 = T[v["dla"]]["podloga"][-1][1], v["box"][0], v["box"][3]
    yz, m = y1 - v["zawory"] / 2, D["zawory"]
    for i, q in zip(("gaz", "ciecz"), (-13, 13)):
        r.m.add_circle((dx + D["elewacja"]["x"], dy + ye + K.ODS[i]), EL[i]["d"] / 2, dxfattribs={"layer": KOLW[i], "lineweight": 35})
        g = K.luk([(18030, ye + K.ODS[i]), (D["petla"]["x"] + q, ye + K.ODS[i]), (D["petla"]["x"] + q, ye + 200)], 40)
        h = K.luk([(D["petla"]["x"] + q, ye + 200), (D["petla"]["x"] + q, yz + q), (x0 + m["od_tylu"], yz + q)], 40)
        for g_ in (g, h):
            tasma(r, translate(g_, dx, dy), i)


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
        zewn_rzut(r, k)
    r.wymiary([-12639, -13300, *(q for v in Z.values() for q in (v["box"][3], v["box"][1]))], 18900, sc, "y", odn=18680, j="mm")
    r.wymiary([13654, 14255, 14461, 14508, 15259, 15466], -11350, sc, "x", odn=-10300, j="mm")
    r.wymiary([-11383, -11090, -10632, -10585, -9884], 11080, sc, "y", odn=11300, j="mm")
    r.linia((11480, -10632), (11640, -10632), W, lineweight=18)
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
        ("Cisza w sypialni", "Płyta i jednostki nie dotykają domu. Nie wieszać ich na elewacji: za ścianą stoi łóżko. Szczegół na IS-K5."),
        ("Rury", "Dochodzą z lewej strony jednostek, żeby złącza zostały dostępne za obudową. Bruzda do stropu, otwór Ø100, dalej w ociepleniu podłogi poddasza. Podejścia na IS-K3, przebieg na IS-K2 i IS-K4."),
        ("Skropliny", "Odpływ grawitacyjny, bez pompek. W2: rura w bruździe, syfon suchy w SW15, DN50 pod płytą do KA-W. W3: przez ścianę do szafki W01 w WC, syfon i podejście WC. Syfony dostępne do czyszczenia."),
        ("Przed betonem", "Odcinek DN50 dla W2 ułożyć przed płytą na gruncie. Dwa otwory Ø100 w stropie zostawić przed betonowaniem, za zgodą konstruktora."),
        ("Bruzdy", "Tylko w ścianach działowych SW19a, SW17 i SW15, głębokość do 50 mm. Ścian nośnych nie kuć."),
        ("Elektryka", "Kabel 4G1,5 biegnie razem z rurami. YKY 3×2,5 z RPral idzie wiązką kabli 1.07 nad stropem i dołącza do rur na X 15250. Trzy obwody, każdy na innej fazie, sprawdza elektryk."),
        ("Podstawa", "Wymiary i limity z instrukcji producenta. Modele to propozycja, przy zamianie powtórzyć sprawdzenie.")])
    detale(r, dol)
    C.legenda(r, [(W, None, "jednostki, rura gazowa"), ("S-CO-POW", None, "rura cieczowa"), ("A-SCIANA-WYKONCZ", None, "płyta pod jednostki"), (S, "KRESKOWA", "skropliny"), ("S-KAN", None, "kanalizacja pod płytą"), ("K-KOLIZJA", None, "otwór w stropie")])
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
        wiazka(r, k)
    r.linie(LineString(SK["W17"]["pkt"]), S, lineweight=40)
    bryla(r, K.obrys("W17"))
    r.tekst("W17  " + J["W17"]["model"], (13720, -13130), 2.4, sc, al="ML", w=W, gr=True, tlo=True)
    r.tekst(f"spód H {round(J['W17']['h'] - 149.5)}", (13720, -13230), 2.2, sc, al="ML", w=W, tlo=True)
    for k, p in (("W3", (14650, -12036)), ("W2", (15700, -11533)), ("W17", (15700, -14643))):
        r.opis([f"{k}  gaz 9,52, ciecz 6,35, kable"], p, sc, h=2.2, promien=6, w=W, maxr=60)
    q = LineString(C.WIAZKI["1.07"][0]).intersection(box(15000, -13500, 15500, -7300))
    r.linie(q, "E-SILA", lineweight=35, linetype="KRESKOWA")
    r.tekst("3 × YKY 3×2,5 z RPral", (15180, -10450), 2.0, sc, w="E-SILA", rot=90, tlo=True)
    for n in D["przejscia_dzialowe"]:
        a, b = K.otwor_dzialowy(n)
        r.wielokat(box(a, -12817, b, -12697), "K-KOLIZJA", lineweight=30)
        r.opis([f"{n}  {b - a} × {D['przejscia_dzialowe'][n]['h']}"], ((a + b) / 2, -12697), sc, h=2.0, promien=8, w="K-KOLIZJA", maxr=80)
    for k in T:                                          # początek wejścia na kanał i zejścia z niego
        for a, b, h, n in K.przeszkody(k):
            if h > 40:
                c = K.os_podlogi(k).interpolate((a + b) / 2)
                r.m.add_circle((c.x, c.y), 75, dxfattribs={"layer": "X-OPISY", "lineweight": 18})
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
    r.wymiary([13640, 13733, 14416, 17400, 17730], -16700, sc, "x", odn=-16600, j="mm")
    r.wymiary([-10085, *(o["xy"][1] for k, o in D["otwory"].items() if k != "SP06"), -17410], 18900, sc, "y", odn=18650, j="mm")
    r.wymiary([11570, 13460], -11330, sc, "x", odn=-11190, j="mm")
    y = jednostki(r, 553, ("W17",))
    y = r.tabela(X, y, [("Otwór", 28), ("Oś X / Y", 48), ("Oś z", 26), ("Ø mm", 24), ("Ściana", 60), ("Dla", 73)],
                 [(k, f"{o['xy'][0]} / {o['xy'][1]}", f"+{o['z']}", o["d"], "nośna wewnętrzna 18 cm" if k == "SP06" else "zewnętrzna wschodnia", o["dla"]) for k, o in D["otwory"].items()]
                 + [(f"strop {k}", f"{T[k]['strop']['xy'][0]} / {T[k]['strop']['xy'][1]}", "+2800", T[k]["strop"]["d"], "strop żelbetowy 20 cm", k) for k in ("W2", "W3")], 2.2, 1.1, "Otwory do zgody konstruktora") - 7
    y = r.tabela(X, y, [("Trasa w podłodze", 34), ("Naroża osi wiązki X / Y od osi 1/A", 201), ("Rury m", 24)],
                 [(k, "   •   ".join(f"{a} / {b}" for a, b in T[k]["podloga"]), L2(K.dlugosc(k))) for k in ("W2", "W3", "W17")], 2.0, 1.0, "Trasy wiązek") - 7
    opisy(r, y, [
        ("Trasa", "Rury leżą w ociepleniu podłogi, na stropie, pod rurami ogrzewania. Gaz, ciecz, kabel między jednostkami i kabel zasilający leżą płasko obok siebie, pas 100 mm. Narożniki to łuki z ręki R250, przy ścianie wschodniej R150, przy bruździe R60. Rury ciąć z kręgu w jednym kawałku."),
        ("Kanały", "Wiązki krzyżują kanały rekuperacji W-1.08, W-1.06 i N-1.07. Przy SP07 rury W17 idą nad dwoma kanałami naraz i nad otuliną zostaje 10 mm ocieplenia; tam nie dokładać kabli. W miejscach oznaczonych okręgiem rury przechodzą nad kanałem, wejście i zejście łagodne 1:4. Wysokości pokazuje IS-K4."),
        ("Ściana SP06", "Jeden wiercony otwór Ø100 w najniższej warstwie bloczków. Ściana jest nośna, dlatego potrzebna jest zgoda konstruktora. Przejście drzwiami odpada: leżą tam już dwa kanały i wiązka by się nie zmieściła."),
        ("Ściana SP07", "Ściana działowa między 2.05 a siłownią. Dwa przejścia w pierwszej warstwie bloczków, wymiary na rzucie. SP07-2 jest wspólne z kanałem W-1.06."),
        ("W17", "Nad lustrem T16, bruzda rur na X 13733 i skroplin na X 14416. Lustra nie kotwić w pasach 13 660–13 810 i 14 370–14 460."),
        ("Skropliny W17", "Rura PVC 32 obok wiązki, spadek co najmniej 1 %, od +3120 do +3055. Dalej w ociepleniu elewacji, wylot z siatką nad opaską żwirową za AC-W17."),
        ("Wykonanie", "Kolejność, próby i materiały na IS-K6. Zakryć dopiero po próbie szczelności i zdjęciach z miarą."),
        ("Nawiew", "W17 kierować wzdłuż sufitu na wolną część sali, nie na osobę na bieżni.")])
    C.legenda(r, [(W, None, "jednostka, rura gazowa"), ("S-CO-POW", None, "rura cieczowa"), ("T-AUTOMATYKA", None, "kabel między jednostkami"), ("E-SILA", None, "kabel zasilający"), (S, "KRESKOWA", "skropliny W17"), ("S-WENT-KANAL", None, "kanał rekuperacji parteru"), ("K-KOLIZJA", None, "otwór do zgody konstruktora")])
    return r


def mur(r, g, m="SILIKAT", sc=20):
    r.wypelnij(g, (232, 230, 226))
    r.kreskuj(g, m, sc)
    r.wielokat(g, "A-SCIANA-PRZEKROJ", lineweight=35)


def tyt(r, t, x, y):
    r.pt(t, x, y, 3.2, gr=True)


def podejscie(r, k, dx, u, z0, wys_dol):
    """Widok ściany z jednostką w obrysie: płyta montażowa, śruby, rury w bruździe, złącza, skropliny. u — oś pozioma widoku."""
    sc, m = 10, D["montaz"]
    c = u(J[k]["xy"][1] if J[k]["kier"] == "W" else J[k]["xy"][0])
    r.wielokat(box(c - 399, z0, c + 399, z0 + 299), "W-MEBLE", lineweight=35, linetype="KRESKOWA")
    r.wielokat(box(c - m["plyta"], z0 + 4, c + m["plyta"], z0 + 277), "A-KONTUR", lineweight=25)
    for q in (-m["sruby"], m["sruby"]):
        r.m.add_circle((c + q, z0 + m["sruby_nad_spodem"]), 6, dxfattribs={"layer": "A-KONTUR", "lineweight": 50})
    # trzy przewody w bruździe
    b = LineString([(u(a), z) for a, z in K.bruzda(k).coords])
    if k == "W17":
        b = LineString(list(b.coords)[::-1])
    if k != "W17":
        b = LineString([*b.coords, (b.coords[-1][0], 3014)])
    w = K.SZER - EL["zasilanie"]["d"] - 2
    r.wielokat(b.buffer(w / 2 + 10, cap_style=2, join_style=1), "A-SCIANA-WYKONCZ", lineweight=25)
    zl = {"ciecz": c - 112, "gaz": c - 62}                  # końce fabryczne 0,39 i 0,34 m
    zp = z0 + m["nad_spodem"]
    wyz = {"gaz": K.RURY_ZA["gora"], "ciecz": K.RURY_ZA["dol"]} if k != "W17" else {"gaz": K.RURY_ZA["dol"], "ciecz": K.RURY_ZA["gora"]}
    for i in ("sygnal", "ciecz", "gaz"):
        x, R = K.ODS_BR[i], 30 if i == "gaz" else 50
        if k == "W17":                                       # rury schodzą w dół
            X_, zd = b.coords[0][0] - x, min(q[1] for q in b.coords)
            pk = [(X_, z0 + 60), (X_, zd)] if i == "sygnal" else list(K.luk([(zl[i], z0 + wyz[i]), (X_, z0 + wyz[i]), (X_, zd)], R).coords)
        else:
            pk = list(b.offset_curve(x, join_style=1).coords)
            if math.dist(pk[0], b.coords[0]) > math.dist(pk[-1], b.coords[0]):
                pk = pk[::-1]
            if i in zl:
                zz = z0 + wyz[i]
                g = K.luk([(zl[i], zz), (pk[0][0], zz), (pk[0][0], zz + 150)], R)
                pk = list(g.coords)[:-1] + [q for q in pk if q[1] > g.coords[-2][1] + 1]
        tasma(r, LineString(pk), i)
    for i, dz in wyz.items():
        zz = z0 + dz
        r.wypelnij(box(zl[i] - 12, zz - 10, zl[i] + 12, zz + 10), (60, 60, 60))
        r.linie(LineString([(zl[i] + 12, zz), (c + 278, zz)]), KOLW[i], lineweight=50, linetype="KRESKOWA")
    t = lambda s, p, h=2.0, w=W, al="ML", gr=False: r.tekst(s, p, h, sc, al=al, w=w, gr=gr, tlo=True)
    t(k, (c + 330, z0 + 250), 2.8, gr=True, al="MC")
    r.lam([(c - 87, zp + 8), (c - 60, z0 + 150)], "X-OPISY", lineweight=13)
    t("złącza kielichowe", (c - 55, z0 + 165), 2.0, "X-OPISY")
    t("17,7 / 41,2 N·m najwyżej", (c - 55, z0 + 135), 1.9, "X-OPISY")
    t("końcówki fabryczne", (c + 60, z0 + 82), 1.9, "X-OPISY")
    return c


def k3():
    r = ark("IS-K3", "Klimatyzacja — podejścia do jednostek wewnętrznych", "1:10, 1:5")
    sc, m = 10, D["montaz"]
    # 01 W3, widok na wschód: północ po lewej
    dx = 20000
    u = lambda y: dx - y - 9900
    tyt(r, "01   W3 na ścianie SW19a, widok od jadalni   1:10", 30, 553)
    r.rzutnia(26, 442, 170, 104, (u(-10940), 2560), sc)
    r.lam([(u(-10200), 2800), (u(-11779), 2800)], "A-KONTUR", lineweight=35)
    mur(r, box(u(-10200), 2800, u(-11779), 3000), "ZELBET", sc)
    z0 = J["W3"]["h"] - 149.5
    c = podejscie(r, "W3", dx, u, z0, 2100)
    o = T["W3"]["strop"]
    r.wypelnij(box(u(o["xy"][1]) - 50, 2800, u(o["xy"][1]) + 50, 3000), (255, 255, 255))
    r.wielokat(box(u(o["xy"][1]) - 50, 2800, u(o["xy"][1]) + 50, 3000), "K-KOLIZJA", lineweight=40)
    zs = z0 + m["skropliny_nad_spodem"]
    r.m.add_circle((u(-10605), zs - 6), 20, dxfattribs={"layer": S, "lineweight": 40})
    r.tekst("skropliny przez ścianę Ø40", (u(-10632), z0 - 45), 2.0, sc, w=S, tlo=True)
    r.tekst("do szafki W01, syfon H 1300", (u(-10632), z0 - 75), 2.0, sc, w=S, tlo=True)
    r.wymiary([u(-10585), u(-10632), c, u(-11090), u(-11383)], 2075, sc, "x", odn=2195, j="mm")
    r.wymiary([z0, 2243, 2500, 2760, 2800], u(-11383) + 230, sc, "y", odn=u(-11383) + 30, j="mm")
    # 02 W2, widok na północ
    dx = 40000
    v = lambda x: dx + x
    tyt(r, "02   W2 nad drzwiami D-1.07, widok na północ   1:10", 212, 553)
    r.rzutnia(208, 442, 170, 104, (v(14950), 2560), sc)
    mur(r, box(v(14200), 2800, v(15760), 3000), "ZELBET", sc)
    z0 = J["W2"]["h"] - 149.5
    r.wielokat(box(v(14240), 2080, v(15400), D["nadproze_D107"]), "K-KOLIZJA", lineweight=30)
    r.tekst("nadproże D-1.07, góra najwyżej +2195", (v(14860), 2138), 2.0, sc, w="K-KOLIZJA", tlo=True)
    mur(r, box(v(15480), 2060, v(15600), 2800), "SILIKAT", sc)
    podejscie(r, "W2", dx, v, z0, 2100)
    r.wypelnij(box(v(14458), 2800, v(14558), 3000), (255, 255, 255))
    for i, a in K.ODS_BR.items():
        r.wielokat(box(v(14508) - a - EL[i]["d"] / 2, 2800, v(14508) - a + EL[i]["d"] / 2, 3000), KOLW[i], lineweight=18)
    r.wielokat(box(v(14458), 2800, v(14558), 3000), "K-KOLIZJA", lineweight=40)
    q = SK["W2"]
    r.wielokat(LineString([(v(15191), q["z"][0]), (v(15540), q["z"][1])]).buffer(16, cap_style=2), S, lineweight=35)
    r.wielokat(box(v(15524), 2060, v(15556), q["z"][1]), S, lineweight=35)
    r.tekst("PVC 32, spadek 2 %", (v(15330), 2280), 2.0, sc, w=S, tlo=True)
    r.wymiary([v(14461), v(14508), v(14860), v(15191), v(15259), v(15480), v(15540)], 2700, sc, "x", odn=2600, j="mm")
    r.wymiary([2080, z0, 2243, 2800], v(15680), sc, "y", odn=v(15610), j="mm")
    # 03 W17
    dx = 60000
    tyt(r, "03   W17 w siłowni, widok na północ, rzędne od posadzki poddasza   1:10", 394, 553)
    r.rzutnia(390, 268, 170, 278, (v(14180), 4310 - 3230 + 80), sc)
    z0 = J["W17"]["h"] - 149.5
    B0 = K.bruzda
    K_ = lambda k: LineString([(a, z - 3230) for a, z in B0(k).coords])
    K.bruzda = K_
    try:
        podejscie(r, "W17", dx, v, z0, 0)
    finally:
        K.bruzda = B0
    dach = lambda x: (6880 - abs(x - 13450) * .57735 - 520) - 3230
    r.linia((v(13460), dach(13460)), (v(15000), dach(15000)), "A-KONTUR", lineweight=35)
    r.lam([(v(13640), 0), (v(15000), 0)], "A-KONTUR", lineweight=35)
    r.lam([(v(13640), -90), (v(15000), -90)], "A-SCIANA-WYKONCZ", lineweight=18)
    mur(r, box(v(13460), -430, v(15000), -230), "ZELBET", sc)
    mur(r, box(v(13460), -230, v(13640), 2700), "SILIKAT", sc)
    r.wielokat(box(v(13700), 120, v(15300), 1950), "W-MEBLE", lineweight=18, linetype="KRESKOWA")
    r.tekst("lustro T16", (v(14100), 1500), 2.4, sc, w="A-POMIESZCZENIE", tlo=True)
    zs = z0 + m["skropliny_nad_spodem"]
    r.wielokat(box(v(14400), -110, v(14432), zs), S, lineweight=35)
    r.wielokat(box(v(14390), -110, v(14442), zs + 6), "A-SCIANA-WYKONCZ", lineweight=18)
    r.tekst("skropliny PVC 32", (v(14470), 900), 2.0, sc, w=S, al="ML", tlo=True)
    r.tekst("rury i kabel w bruździe", (v(13810), 900), 2.0, sc, w=W, al="ML", tlo=True)
    r.tekst("wyjście pod jastrychem", (v(13810), -160), 2.0, sc, w=W, al="ML", tlo=True)
    r.wymiary([v(13640), v(13733), v(14085), v(14416), v(14484)], 400, sc, "x", odn=300, j="mm")
    r.wymiary([-230, 0, z0, z0 + 44, z0 + 299], v(14900), sc, "y", odn=v(14760), j="mm")
    # 04 przekrój bruzdy 1:2
    sc, dx = 5, 80000
    tyt(r, "04   Bruzda, przekrój poziomy   1:5", 30, 432)
    r.rzutnia(26, 330, 150, 94, (dx, 20), sc)
    g = box(dx - 245, -60, dx + 245, 60).difference(box(dx - 45, -60, dx + 45, -15))
    mur(r, g, "SILIKAT", sc)
    r.wielokat(box(dx - 245, -72, dx + 245, -60), "A-SCIANA-WYKONCZ", lineweight=25)
    x = -(K.SZER - 27) / 2
    for i in ("gaz", "ciecz", "sygnal"):
        c = (dx + x + EL[i]["d"] / 2, -17 - EL[i]["d"] / 2)
        for q in {EL[i]["d"], EL[i].get("cu", EL[i]["d"])}:
            r.m.add_circle(c, q / 2, dxfattribs={"layer": KOLW[i], "lineweight": 35})
        x += EL[i]["d"] + 2
    r.lam([(dx - 42, -45), (dx - 42, -47), (dx + 42, -47), (dx + 42, -45)], "A-KONTUR", lineweight=35)
    for s, y, w in (("ściana działowa 120", 25, "A-POMIESZCZENIE"), ("bruzda 90 × 45, frezowana", 120, "X-OPISY"), ("obejma z gumą co 500 mm, potem siatka i tynk", 95, "X-OPISY")):
        r.tekst(s, (dx, y), 2.2, sc, w=w, tlo=True)
    r.wymiary([dx - 45, dx + 45], -130, sc, "x", odn=-72, j="mm")
    r.wymiary([-60, -15, 60], dx + 290, sc, "y", odn=dx + 245, j="mm")
    # 05 przejście przez strop 1:5
    sc, dx = 5, 90000
    tyt(r, "05   Przejście przez strop, W2 i W3   1:5", 184, 432)
    r.rzutnia(180, 330, 100, 94, (dx, 2960), sc)
    for a, b in ((dx - 230, dx - 50), (dx + 50, dx + 230)):
        mur(r, box(a, 2800, b, 3000), "ZELBET", sc)
    mur(r, box(dx - 75, 2740, dx + 45, 2800), "SILIKAT", sc)
    r.wielokat(box(dx - 50, 2800, dx - 47, 3000), "K-KOLIZJA", lineweight=25)
    r.wielokat(box(dx + 47, 2800, dx + 50, 3000), "K-KOLIZJA", lineweight=25)
    r.wielokat(box(dx - 230, 3000, dx + 230, 3140), "A-SCIANA-WYKONCZ", lineweight=18)
    r.wielokat(box(dx - 230, 3140, dx + 230, 3230), "A-SCIANA-WYKONCZ", lineweight=18)
    g = K.luk([(dx - 15, 2740), (dx - 15, 3014), (dx + 230, 3014)], 60)
    tasma(r, g, "gaz")
    r.tekst("jastrych", (dx + 120, 3185), 2.0, sc, w="A-POMIESZCZENIE")
    r.tekst("łuk R60", (dx + 90, 3075), 2.0, sc, w=W)
    r.tekst("strop 200", (dx + 140, 2900), 2.0, sc, w="A-POMIESZCZENIE", tlo=True)
    r.wymiary([dx - 50, dx + 50], 2765, sc, "x", odn=2738, j="mm")
    # 06 przekrój pionowy przez jednostkę 1:5
    sc, dx = 5, 100000
    tyt(r, "06   Miejsce na rury za jednostką   1:5", 290, 432)
    r.rzutnia(286, 330, 94, 94, (dx + 65, 130), sc)
    mur(r, box(dx - 120, -90, dx, 350).difference(box(dx - 45, 20, dx + 1, 351)), "SILIKAT", sc)
    r.wielokat(box(dx, -90, dx + 12, 350), "A-SCIANA-WYKONCZ", lineweight=18)
    r.wielokat(box(dx + 12, 0, dx + 257, 299), "W-MEBLE", lineweight=35)
    r.wielokat(box(dx + 12, 0, dx + 59, 56), "A-KONTUR", lineweight=18, linetype="KRESKOWA")
    for i, h in (("gaz", K.RURY_ZA["gora"]), ("ciecz", K.RURY_ZA["dol"])):
        for q in (EL[i]["d"], EL[i]["cu"]):
            r.m.add_circle((dx + 28, h), q / 2, dxfattribs={"layer": KOLW[i], "lineweight": 35})
    r.wielokat(box(dx - 43, 90, dx - 15, 350), W, lineweight=18)
    r.tekst("jednostka", (dx + 160, 210), 2.2, sc, w="A-POMIESZCZENIE")
    r.tekst("miejsce 56 × 47", (dx + 145, 80), 2.0, sc, tlo=True)
    r.tekst("bruzda", (dx - 78, 330), 2.0, sc, w="X-OPISY", tlo=True)
    r.wymiary([dx - 120, dx - 45, dx, dx + 12, dx + 257], -60, sc, "x", odn=-20, j="mm")
    x, y = 30, 316
    y = r.tabela(x, y, [("Jednostka", 26), ("Oś jednostki", 34), ("Oś rur, 352 w lewo", 42), ("Oś rur nad spodem", 40), ("Skropliny", 60), ("Miejsce nad jednostką", 48)],
                 [("W2", "X 14860", "X 14508", "44 mm, +2243", "331 w prawo, X 15191, +2222", "300 mm"), ("W3", "Y −10984", "Y −10632", "44 mm, +2243", "379 w lewo, Y −10605, +2216", "300 mm"),
                  ("W17", "X 14085", "X 13733", "44 mm, H 2134", "331 w prawo, X 14416, H 2112", f"{K.luz_dach():.0f} mm do skosu")], 2.2, 1.1, "Wymiary do trasowania") - 6
    for t, s in (("Rury z lewej", "Końcówki fabryczne, ciecz 0,39 m i gaz 0,34 m, biegną za jednostką w lewo. Z prawej strony złącza wypadłyby w tynku, czego nie wolno zrobić."),
                 ("Montaż", "Rury wypuścić z bruzdy z zapasem 300 mm i zaślepić. Za jednostką łuk R30 na gazie i R50 na cieczy, giętarką. Jednostkę zawiesić, odchylić dół na podkładce z opakowania, dociąć rury, skręcić dwoma kluczami, zaizolować złącza."),
                 ("Wąż skroplin", "W2 i W17 zostaje fabrycznie z prawej. W3: przełożyć wąż i korek na lewą stronę. Wąż wsunąć w rurę PVC, nie skracać."),
                 ("Płyta", "Wypoziomować, najpierw dwie śruby na ±225 mm. W pasie bruzdy nie wiercić.")):
        r.pt(t, x, y - 2.6, 2.6, gr=True)
        y = r.pakapit(s, x + 34, y, 222, 2.5) - 3
    x, y = 572, 548
    opisy(r, y, [
        ("Bruzdy", "Tylko w ścianach działowych, 90 × 45 mm, frezarką. W3 ma skośny odcinek 0,53 m nad jednostką, bo nad lewym końcem leży kanał W-1.03 i słup więźby. Bruzda omija śruby płyty."),
        ("Nadproże D-1.07", "Belka do ściany 12 cm, wysokość najwyżej 115 mm, góra do +2195. Wyższa zajęłaby miejsce rur i odpływu W2."),
        ("Otwory w stropie", "Rura osłonowa Ø100 osadzona przed betonowaniem. Dla W3 wiązka obraca się w otworze, w podłodze gaz leży od północy. Po montażu wypełnić pianką elastyczną, od dołu kit akustyczny."),
        ("Lustro w siłowni", "Montować po próbach szczelności. Nie kotwić w pasach X 13 660–13 810 i 14 370–14 460."),
        ("Źródło wymiarów", "Mitsubishi Electric OBH932, str. 7. Zasady montażu: instrukcja serii MSZ-AY (modele 15 i 20, ta sama konstrukcja podejść). Instalator sprawdza z instrukcją dostarczoną z urządzeniem.")])
    C.legenda(r, [(W, None, "rura gazowa 9,52"), ("S-CO-POW", None, "rura cieczowa 6,35"), ("T-AUTOMATYKA", None, "kabel 4G1,5"), (S, None, "skropliny"), ("W-MEBLE", "KRESKOWA", "obrys jednostki"), ("K-KOLIZJA", None, "otwór, nadproże")])
    return r


def k4():
    """Rozwinięcia: oś pozioma to długość wzdłuż trasy w rzucie, pionowa — wysokość; ta sama skala."""
    r, sc = ark("IS-K4", "Klimatyzacja — rozwinięcia tras rur", "1:25"), 25
    for n, k in enumerate(("W3", "W2", "W17")):
        xl, y0, szr = ((26, 548, 400), (26, 372, 400), (440, 312, 391))[n]
        dx = 20000 + 20000 * n
        P = K.profil(k)
        L = P[-1][0]
        s0 = LineString([(q, 0) for q, _ in T[k]["bruzda"]["pkt"]]).length if k == "W3" else 0
        wys = 158 if k != "W17" else 236
        dol, gora = -250, 3700 if k != "W17" else 5650
        tyt(r, f"0{n + 1}   {k} → {K.ZEWN[k]}, rura {L2(K.dlugosc(k))} m   1:25", xl + 4, y0 + 5)
        r.rzutnia(xl, y0 - wys, szr, wys, (dx + 4150, (dol + gora) / 2), sc)
        X0 = lambda s: dx + s
        # przegrody
        we = K.os_podlogi(k)
        zl = X0(L) - 150
        mur(r, box(X0(-880), 2800, zl, 3000), "ZELBET", sc)
        for a, b in ((3140, 3140), (3230, 3230)):
            r.linia((X0(-880 if k != "W17" else 0), a), (X0(L) - 540, b), "A-SCIANA-WYKONCZ", lineweight=18)
        mur(r, box(X0(L) - 540, 3000, X0(L) - 300, gora - 100), "SILIKAT", sc)
        mur(r, box(X0(L) - 390, -100, zl, 2800), "SILIKAT", sc)
        r.wielokat(box(zl, -200, X0(L) + 100, 3530), "A-SCIANA-WYKONCZ", lineweight=18)
        for s_, g in C.sciany(1):
            c = we.intersection(g)
            if c.length > 1 and s_["klasa"] != "zewn":
                a = sorted(we.project(Point(p)) for p in c.coords)
                if s_["klasa"] == "gk":
                    r.wielokat(box(X0(a[0]), 3230, X0(a[-1]), 3700), "A-SCIANA-PRZEKROJ", lineweight=25)
                elif a[0] > 10:
                    h = next((o["h"] for o in D["przejscia_dzialowe"].values() if o["dla"] == k), 110)
                    mur(r, box(X0(a[0]), 3000 + (h if s_["klasa"] == "dzialowa" else 110), X0(a[-1]), 3700), "SILIKAT", sc)
        # przeszkody
        nz = set()
        for a, b, h, q in K.przeszkody(k):
            d = 51 if q.startswith("W-1.06") and k == "W17" and a < 700 else 0
            r.wielokat(box(X0(a), 3000 + d, X0(b), 3000 + h + d), "S-WENT-KANAL" if h > 40 else "E-TRASA", lineweight=25)
            if (q[:6], round(a, -3)) not in nz:
                nz.add((q[:6], round(a, -3)))
                if h > 40 or "1.07" in q:
                    r.lam([(X0((a + b) / 2), 3000), (X0((a + b) / 2), 2700)], "X-OPISY", lineweight=13)
                    r.tekst(q.rsplit(".", 1)[0] if h > 40 else "kable 1.07", (X0((a + b) / 2), 2650 - 90 * (len(nz) % 2)), 1.9, sc, tlo=True)
        # rury: bruzda, podłoga, elewacja
        f = [(X0(s), z) for s, z in P]
        if k == "W3":
            b = [(X0(-abs(a + 11090)), z) for a, z in K.bruzda(k).coords]
        else:
            b = [(X0(0), z) for z in ([2243, 2800] if k == "W2" else [5364])]
        ze = D["petla"]["wyjscie_z"]
        v = Z[K.ZEWN[k]]
        xe = X0(L)
        pk = K.luk([*b, *[f[0]], *f[1:-1:12], f[-1], (xe, ze), (xe + 170, ze)], [60] * (len(b) - 1) + [60] + [400] * (len(f[1:-1:12])) + [60, 60])
        r.linie(pk, W, lineweight=50)
        # jednostka wewnętrzna i zewnętrzna
        zj = (3230 if k == "W17" else 0) + J[k]["h"] - 149.5
        u0 = X0(-458 if k == "W3" else 0)
        g = box(u0 - 290, zj, u0 - 45, zj + 299)
        bryla(r, g)
        r.tekst(k, (g.centroid.x, g.centroid.y), 2.6, sc, w=W, gr=True)
        r.linia((u0 - 45, zj + 44), (u0, zj + 44), W, lineweight=50)
        r.m.add_circle((xe + 170, ze - 100), 100, dxfattribs={"layer": W, "lineweight": 50})
        r.lam([(xe + 170, ze - 200), (xe + 300, v["z"][0] + 260), (xe + 440, v["z"][0] + 132)], W, lineweight=50)
        bryla(r, box(xe + 270, v["z"][0], xe + 555, v["z"][1]))
        r.tekst(K.ZEWN[k], (xe + 412, sum(v["z"]) / 2 + 60), 2.2, sc, w=W, gr=True, rot=90)
        mur(r, box(xe + 220, -130, xe + 610, 20), "ZELBET", sc)
        r.wypelnij(box(xe + 240, 20, xe + 590, 120), (70, 70, 74))
        r.linia((xe + 120, -60), (xe + 900, -60), "A-KONTUR", lineweight=35)
        # opisy i wymiary
        for s, a in (("pion w ociepleniu", 1700), ("obejma z gumą co 1 m", 1600)):
            r.tekst(s, (xe - 480, a), 2.0, sc, al="MR", w=W, tlo=True)
        r.tekst("wyjście +450", (xe - 480, 450), 2.0, sc, al="MR", w=W, tlo=True)
        zas = K.zasilanie_od(k)
        r.lam([(X0(zas), 3014), (X0(zas), 3420)], "E-SILA", lineweight=25)
        r.tekst("tu dołącza YKY 3×2,5", (X0(zas), 3470), 1.9, sc, w="E-SILA", tlo=True)
        for q in T[k]["podloga"][1:-1]:                        # miejsca łuków w rzucie
            q = X0(we.project(Point(q)))
            r.lam([(q, 3300), (q - 35, 3370), (q + 35, 3370)], "X-OPISY", zam=True, lineweight=25)
        r.wymiary([b[-1][0], xe], 2380, sc, "x", odn=2480, j="mm")
    # tabele
    x, y, b = 440, 548, 391
    nz = [n for n, _ in K.odcinki("W3")]
    w = []
    for n in nz:
        w.append((n, *(L2(dict(K.odcinki(k)).get(n, 0), 2) if n in dict(K.odcinki(k)) else "—" for k in ("W2", "W3", "W17"))))
    w.append(("Razem, rura w jedną stronę", *(L2(K.dlugosc(k), 1) for k in ("W2", "W3", "W17"))))
    w.append(("Odcinek z kręgu, gaz i ciecz po", *(L2(K.dlugosc(k) + D["rury"]["naddatek_m"], 1) for k in ("W2", "W3", "W17"))))
    y = r.tabela(x, y, [("Odcinek, m", 190), ("W2", 67), ("W3", 67), ("W17", 67)], w, 2.4, 1.2, "Długości, policzone po osi z łukami i obejściami") - 8
    for k in ("W3", "W2", "W17"):
        we, P = K.os_podlogi(k), K.profil(k)
        zz = lambda s: min(P, key=lambda q: abs(q[0] - s))[1]
        w = []
        pk = [("początek w podłodze", 0)]
        for a, c, h, q in K.przeszkody(k):
            if h > 40:
                pk.append((f"nad kanałem {q.rsplit('.', 1)[0]}", (a + c) / 2))
        for q in T[k]["podloga"][1:-1]:
            pk.append(("łuk", we.project(Point(q))))
        for n, o in D["otwory"].items():
            if o["dla"].split()[0] == k:
                pk.append((f"otwór {n} Ø{o['d']}", we.project(Point(o["xy"]))))
        pk.append(("dołącza kabel zasilający", K.zasilanie_od(k)))
        for n, s_ in sorted(pk, key=lambda q: q[1]):
            c = we.interpolate(s_)
            w.append((n, f"{s_ / 1000:.2f}".replace(".", ","), f"{c.x:.0f} / {c.y:.0f}", f"+{zz(s_):.0f}", f"{zz(s_) - 3000 - 13.75:.0f}"))
        y = r.tabela(x, y, [(f"{k}: punkt na trasie", 130), ("Od początku m", 60), ("X / Y", 85), ("Oś gazu z", 58), ("Spód nad stropem", 58)], w, 2.0, .75, f"{k}: punkty do wytyczenia") - 5
    opisy(r, y, [("Czytanie", "Rozwinięcie prostuje trasę: w poziomie droga wzdłuż rur, w pionie wysokość od ±0,00 parteru. Narysowano oś rury gazowej, reszta przewodów leży obok na tym samym poziomie."),
                 ("Ułożenie", "Tam, gdzie nic nie krzyżuje trasy, rury leżą na stropie. Nad kanałem wejście i zejście 1:4, bez ostrych załamań. Pod rurą na podejściu klin z EPS. Trójkąty nad podłogą pokazują łuki w rzucie.")], x, b, 34)
    return r


def zawor(r, dx, k, sc):
    """Bok jednostki zewnętrznej od strony zaworów, x–z."""
    v, m = Z[k], D["zawory"]
    z0, z1 = v["z"]
    bryla(r, box(dx + 18300, z0 + 8, dx + 18585, z1))
    r.wielokat(box(dx + 18270, z0, dx + 18615, z0 + 8), W, lineweight=25)
    for i in ("gaz", "ciecz"):
        x, z, a = dx + 18300 + m["od_tylu"], z0 + m[i], math.radians(m["kat_" + i])
        e = (x - 95 * math.cos(a), z + 95 * math.sin(a))
        q = D["petla"]["x"] + dx + (13 if i == "ciecz" else -13)
        g = K.luk([(x, z), e, (q + 10, e[1] + 25), (q, D["petla"]["wyjscie_z"] - 90)], [60, 50])
        tasma(r, g, i)
        r.m.add_circle((x, z), 11, dxfattribs={"layer": KOLW[i], "lineweight": 50})


def k5():
    r = ark("IS-K5", "Klimatyzacja — przejścia, podłoga, elewacja, jednostki zewnętrzne", "1:5, 1:10, 1:25")
    P, e = POS["plyta"], D["elewacja"]
    a0, _, a1, _ = P["box"]
    # 01 podłoga na stropie i nad kanałem 1:5
    for n, (h, t, x) in enumerate(((0, "01   Podłoga, rury na stropie   1:5", 30), (51, "02   Podłoga, rury nad kanałem   1:5", 172))):
        dx = 20000 + 5000 * n
        tyt(r, t, x, 553)
        r.rzutnia(x - 4, 466, 134, 80, (dx + 15, 3068), 5)
        mur(r, box(dx - 260, 2900, dx + 260, 3000), "ZELBET", 5)
        for a, b in ((3000, 3140), (3140, 3230)):
            r.wielokat(box(dx - 260, a, dx + 260, b), "A-SCIANA-WYKONCZ", lineweight=25)
        r.linia((dx - 260, 3050), (dx + 260, 3050), "A-SCIANA-WYKONCZ", lineweight=13)
        if h:
            r.wypelnij(box(dx - 260, 3000, dx + 260, 3051), (250, 226, 190))
            r.wielokat(box(dx - 260, 3000, dx + 260, 3051), "S-WENT-KANAL", lineweight=35)
            r.tekst("kanał 51 × 138, przebieg w poprzek", (dx, 3025), 2.0, 5, w="S-WENT-KANAL")
        r.wielokat(box(dx - 50, 3000 + h, dx + 50, 3000 + h + 32), "A-KONTUR", lineweight=18, linetype="KRESKOWA")
        for i in EL:
            c = (dx - K.ODS[i], 3000 + h + EL[i]["d"] / 2)
            for q in {EL[i]["d"], EL[i].get("cu", EL[i]["d"])}:
                r.m.add_circle(c, q / 2, dxfattribs={"layer": KOLW[i], "lineweight": 35})
        for i in (-200, 0, 200):
            r.m.add_circle((dx + i, 3149), 8, dxfattribs={"layer": "S-CO-ZAS", "lineweight": 35})
        r.tekst("jastrych, rury ogrzewania", (dx, 3195), 2.0, 5, w="A-POMIESZCZENIE")
        r.tekst("EPS", (dx - 190, 3095), 2.0, 5, w="A-POMIESZCZENIE")
        r.tekst("strop", (dx - 190, 2950), 2.0, 5, w="A-POMIESZCZENIE", tlo=True)
        r.wymiary([3000, 3000 + h, 3000 + h + 28, 3140, 3230], dx + 285, 5, "y", odn=dx + 262, j="mm")
        r.wymiary([dx - 50, dx + 50], 2925, 5, "x", odn=2998, j="mm")
    # 03 wyjście przez PZ6 1:5
    dx = 40000
    tyt(r, "03   Wyjście przez ścianę PZ6 i zejście w ociepleniu, przekrój   1:5", 30, 456)
    r.rzutnia(26, 330, 186, 119, (dx + 17790, 3050), 5)
    t = lambda a, b, c, d: box(dx + a, b, dx + c, d)
    mur(r, t(17300, 2800, 17880, 3000), "ZELBET", 5)
    for a, b in ((3000, 3015), (3105, 3400)):
        mur(r, t(17490, a, 17730, b), "SILIKAT", 5)
    r.wielokat(t(17490, 3015, 17730, 3105), "K-KOLIZJA", lineweight=30)
    r.wielokat(t(17300, 3000, 17490, 3140), "A-SCIANA-WYKONCZ", lineweight=18)
    r.wielokat(t(17300, 3140, 17490, 3230), "A-SCIANA-WYKONCZ", lineweight=18)
    g = t(17730, 3000, 18130, 3400).union(t(17880, 2700, 18130, 3001))
    r.wielokat(g, "A-SCIANA-WYKONCZ", lineweight=25)
    r.linia((dx + 18150, 2700), (dx + 18150, 3400), "A-SCIANA-WYKONCZ", lineweight=25)
    pf = K.profil("W3")
    L = pf[-1][0]
    p = [(dx + 18030 - (L - s), z) for s, z in pf if L - s < 740][::12]
    tasma(r, K.luk([*p[:-1], (dx + 18030, 3055), (dx + 18030, 2700)], [400] * (len(p) - 2) + [60]), "gaz")
    for s, x, z in (("jastrych", 17395, 3185), ("EPS", 17365, 3115), ("strop", 17600, 2900), ("ściana PZ6", 17610, 3300), ("EPS elewacji", 17920, 3300), ("120", 17955, 2850)):
        if s != "120":
            r.tekst(s, (dx + x, z), 2.0, 5, w="A-POMIESZCZENIE", tlo=True)
    r.tekst("rura osłonowa DN75, spadek 1 %", (dx + 17610, 3135), 2.0, 5, w="K-KOLIZJA", tlo=True)
    r.wymiary([dx + q for q in (17490, 17730, 17880, 18030, 18130, 18150)], 2778, 5, "x", odn=2798, j="mm")
    r.wymiary([3000, 3105], dx + 17460, 5, "y", odn=dx + 17486, j="mm")
    # 04 pion w ociepleniu, przekrój poziomy 1:5
    dx = 50000
    tyt(r, "04   Pion w ociepleniu, przekrój poziomy   1:5", 222, 456)
    r.rzutnia(218, 330, 116, 119, (dx + 17975, 0), 5)
    mur(r, t(17720, -260, 17880, 260), "SILIKAT", 5)
    r.wielokat(t(17880, -260, 18130, 260), "A-SCIANA-WYKONCZ", lineweight=25)
    r.linia((dx + 18150, -260), (dx + 18150, 260), "A-SCIANA-WYKONCZ", lineweight=25)
    r.wielokat(t(18012, -55, 18130, 55), "A-KONTUR", lineweight=18, linetype="KRESKOWA")
    for i in EL:
        c = (dx + 18030, K.ODS[i])
        for q in {EL[i]["d"], EL[i].get("cu", EL[i]["d"])}:
            r.m.add_circle(c, q / 2, dxfattribs={"layer": KOLW[i], "lineweight": 35})
    r.tekst("EPS od muru 130", (dx + 17950, 150), 2.0, 5, w="A-POMIESZCZENIE", tlo=True, rot=90)
    r.tekst("mur", (dx + 17800, 0), 2.0, 5, w="A-POMIESZCZENIE", tlo=True, rot=90)
    r.wymiary([dx + q for q in (17880, 18030, 18130, 18150)], -215, 5, "x", odn=-110, j="mm")
    r.wymiary([-55, 55], dx + 18190, 5, "y", odn=dx + 18152, j="mm")
    # 05 jednostka zewnętrzna od strony zaworów 1:10
    dx = 60000
    tyt(r, "05   Jednostka zewnętrzna od strony zaworów, przekrój   1:10", 30, 318)
    r.rzutnia(26, 150, 162, 160, (dx + 18530, 200), 10)
    mur(r, t(17740, -80, 17880, 1000), "SILIKAT", 10)
    r.wielokat(t(17880, -600, 18130, 1000), "A-SCIANA-WYKONCZ", lineweight=25)
    r.linia((dx + 18150, -600), (dx + 18150, 1000), "A-SCIANA-WYKONCZ", lineweight=25)
    mur(r, t(a0, P["z"][0], a1, P["z"][1]), "ZELBET", 10)
    r.wielokat(t(a0 - 50, P["z"][0] - 400, a1 + 50, P["z"][0]), "A-SCIANA-WYKONCZ", lineweight=18)
    r.tekst("kruszywo zagęszczone 400", (dx + (a0 + a1) / 2, -330), 2.0, 10, w="A-POMIESZCZENIE")
    r.wypelnij(t(a0 + 20, 20, a1 - 20, 120), (70, 70, 74))
    zawor(r, dx, "AC-W3", 10)
    ze = D["petla"]["wyjscie_z"]
    for i, q in (("gaz", -13), ("ciecz", 13)):
        tasma(r, K.luk([(dx + 18030, 1000), (dx + 18030, ze + (0 if i == "gaz" else 30)), (dx + 18200 + q, ze + (0 if i == "gaz" else 30)), (dx + 18200 + q, ze - 90)], [40, 40]), i)
    r.lam([(dx + 18150, -60), (dx + a0, -60)], "A-KONTUR", lineweight=50)
    r.lam([(dx + a1, -60), (dx + 18950, -60)], "A-KONTUR", lineweight=50)
    for s, (a, b), z in (("zwój Ø200, widok 06", (18200, 330), 940), ("wejście w zawory z tyłu, 43° i 35°", (18420, 270), 900), ("belka z gumy 100 mm", (18600, 70), -150), ("płyta 390 × 150, bez styku z domem", (18600, -60), -200)):
        r.lam([(dx + a, b), (dx + 18810, z)], "X-OPISY", lineweight=13)
        r.tekst(s, (dx + 18820, z), 2.0, 10, al="ML", tlo=True)
    z0, z1 = Z["AC-W3"]["z"]
    r.wymiary([-130, 20, z0, z0 + 99.5, z0 + 164.5, z1], dx + 18760, 10, "y", odn=dx + 18650, j="mm")
    r.wymiary([dx + q for q in (17880, 18130, 18150, a0, 18300, 18470.5, 18585, a1)], -590, 10, "x", odn=-545, j="mm")
    # 06 widok od ogrodu 1:25: trzy jednostki, piony i zwoje
    dx = 70000
    u = lambda y: dx - y - 13000                              # północ po prawej: patrzymy na zachód
    u = lambda y: dx + y + 18000
    tyt(r, "06   Widok od wschodu: jednostki, piony w ociepleniu, zwoje   1:25", 202, 318)
    r.rzutnia(198, 150, 240, 160, (u(-15150), 1500), 25)
    r.linia((u(-17830), -60), (u(-12300), -60), "A-KONTUR", lineweight=50)
    mur(r, box(u(P["box"][1]), P["z"][0], u(P["box"][3]), P["z"][1]), "ZELBET", 25)
    r.linia((u(-17830), -60), (u(-17830), 3500), "A-SCIANA-WYKONCZ", lineweight=25)
    r.wielokat(box(u(-12639), 0, u(-11839), 2300), "A-STOLARKA", lineweight=25)
    r.tekst("O8", (u(-12470), 1200), 2.2, 25, w="A-POMIESZCZENIE")
    r.wielokat(box(u(-13350), -60, u(-13250), 3500), "S-KAN", lineweight=25)
    r.linia((u(-13300), -60), (u(-13300), 3500), "S-KAN", lineweight=13)
    r.tekst("RS5", (u(-13300), 2600), 2.0, 25, w="S-KAN", tlo=True)
    for k, v in Z.items():
        ye = T[v["dla"]]["podloga"][-1][1]
        y00, y1 = v["box"][1], v["box"][3]
        z0, z1 = v["z"]
        bryla(r, box(u(y00), z0, u(y1 - v["zawory"]), z1))
        r.wielokat(box(u(y1 - v["zawory"]), z0 + 40, u(y1), z0 + 260), W, lineweight=25)
        r.m.add_circle((u(y00 + 302.5), z0 + (365 if v["zawory"] == 81 else 280)), 205, dxfattribs={"layer": W, "lineweight": 18})
        for f in D["zawory"]["stopy"]:
            r.wypelnij(box(u(y00 + f) - 50, 20, u(y00 + f) + 50, z0), (70, 70, 74))
        r.tekst(k, (u((y00 + y1) / 2), z1 + 90), 2.6, 25, w=W, gr=True, tlo=True)
        for i in EL:
            c = u(ye + K.ODS[i])
            r.linia((c, 3055), (c, ze), KOLW[i], lineweight=35, linetype="KRESKOWA")
        r.m.add_circle((u(ye + 100), ze - 100), 100, dxfattribs={"layer": W, "lineweight": 50})
        o = next(o for n, o in D["otwory"].items() if o["dla"].split()[0] == v["dla"] and n.startswith("PZ6"))
        r.m.add_circle((u(o["xy"][1]), o["z"]), o["d"] / 2, dxfattribs={"layer": "K-KOLIZJA", "lineweight": 40})
        for q in (1000, 1950, 2900):
            r.lam([(u(ye) - 60, q), (u(ye) + 60, q)], "A-KONTUR", lineweight=50)
    ys = SK["W17"]["pkt"][-1][1]
    r.linia((u(ys), 3055), (u(ys), 200), S, lineweight=40, linetype="KRESKOWA")
    r.tekst("skropliny W17, wylot +200", (u(ys) - 90, 1500), 2.0, 25, w=S, rot=90, tlo=True)
    r.linia((u(-17830), 3000), (u(-12300), 3000), "A-SCIANA-WYKONCZ", lineweight=13)
    r.wymiary([u(q) for q in (-12639, -13300, *(q for v in Z.values() for q in (v["box"][3], v["box"][1])), -17830)], -330, 25, "x", odn=-160, j="mm")
    r.wymiary([-60, ze, 1000, 1950, 2900, 3060], u(-17830) - 200, 25, "y", odn=u(-17830) - 30, j="mm")
    # opisy
    opisy(r, 548, [
        ("Podłoga", "Dolna warstwa EPS 50 mm z wyciętym pasem 100 mm na rury, górna 90 mm. Nad kanałem pas wycina się w górnej warstwie. Szczeliny wypełnić pianką, potem folia i jastrych."),
        ("Mocowanie", "Taśma perforowana z gumą: na stropie co 0,8 m i 0,3 m od łuku, w bruździe co 0,5 m, w pionie elewacji co 1 m. Obejmy nie zgniatają otuliny."),
        ("Ściana PZ6", "Otwory wiercić po zgodzie konstruktora albo zostawić tuleje przy murowaniu. Rura osłonowa ze spadkiem 1 % na zewnątrz. Szczelność powietrzna: kołnierz lub taśma rozprężna od wewnątrz i od zewnątrz."),
        ("Elewacja", "Bruzda w EPS 110 × 118 mm od zewnątrz. Rury przylegają do styropianu, za nimi zostaje 130 mm. Zakryć docinkiem EPS, dopiero potem siatka i tynk. Przebieg oznaczyć na zdjęciach."),
        ("Wyjście z elewacji", "Na +450. Mankiet z EPDM i kit trwale elastyczny, przepust lekko w dół na zewnątrz. Otulina na zewnątrz w osłonie odpornej na słońce."),
        ("Zwój", "Każda rura robi jeden zwój Ø200 na północ od korpusu. Miękka pętla nie przenosi drgań sprężarki na dom. Pierwsza sztywna obejma dopiero w elewacji."),
        ("Płyta", f"{P['beton']}, spadek 1 % od domu. Podbudowa: {P['podbudowa']}. Wykonać przed żwirem opaski, szczelina 100 mm od elewacji wypełniona żwirem."),
        ("Jednostki", "Cztery śruby M10 ze stali A2 w rozstawie 500 × 304–325 mm przez belki gumowe. Belki poprzecznie pod stopami. Wypoziomować."),
        ("Dostęp", "Od strony zaworów 350 mm, z przodu wolne 200 mm. Nie sadzić roślin i nie stawiać osłon przed wylotem powietrza."),
        ("Źródło wymiarów", "Mitsubishi Electric OBH931B, str. 10–11: zawory, śruby, odstępy.")])
    C.legenda(r, [(W, None, "rura gazowa 9,52"), ("S-CO-POW", None, "rura cieczowa 6,35"), ("T-AUTOMATYKA", None, "kabel 4G1,5"), ("E-SILA", None, "zasilanie YKY 3×2,5"), ("S-WENT-KANAL", None, "kanał rekuperacji"), ("K-KOLIZJA", None, "otwór")])
    return r


def materialy():
    """Zestawienie materiału: (pozycja, W2, W3, W17, razem, jednostka)."""
    ks = ("W2", "W3", "W17")
    n = D["rury"]["naddatek_m"]
    L = {k: K.dlugosc(k) + n for k in ks}
    pod = {k: K.os_podlogi(k).length / 1000 for k in ks}
    w = []

    def d(t, f, j, m=1):
        q = [f(k) for k in ks]
        w.append((t, *(L2(v, m) if m else (f"{v:.0f}" if v else "—") for v in q), L2(sum(q), m) if m else f"{sum(q):.0f}", j))
    d("Rura Cu miękka 9,52 × 0,8, PN-EN 12735-1, w izolacji 9 mm", lambda k: L[k], "m")
    d("Rura Cu miękka 6,35 × 0,8, PN-EN 12735-1, w izolacji 9 mm", lambda k: L[k], "m")
    d("Kabel H07RN-F 4G1,5", lambda k: K.dlugosc(k) + 1.5, "m")
    d("Kabel YKY 3×2,5 z RPral", lambda k: K.kabel_zasilajacy(k), "m")
    d("Peszel Ø25 na YKY w podłodze i elewacji", lambda k: pod[k] - K.zasilanie_od(k) / 1000 + 2.8, "m")
    sk = {"W2": .43 + 2.3 + .7, "W3": .3 + 1.0, "W17": 2.3 + LineString(SK["W17"]["pkt"]).length / 1000 + .3 + 2.9}
    d("Rura PVC 32 na skropliny z kształtkami", lambda k: sk[k], "m")
    d("Syfon suchy podtynkowy do klimatyzacji, DN32", lambda k: int(k != "W17"), "szt.", 0)
    d("Siatka na wylot skroplin Ø32", lambda k: int(k == "W17"), "szt.", 0)
    d("Obejmy z gumą: bruzda co 0,5 m, podłoga co 0,8 m, elewacja co 1 m", lambda k: math.ceil(K.bruzda(k).length / 500) + 1 + math.ceil(pod[k] / .8) + 3, "szt.", 0)
    d("Rura osłonowa DN100 w stropie, dł. 200", lambda k: int(k != "W17"), "szt.", 0)
    d("Rura osłonowa DN75 w ścianach PZ6 i SP06", lambda k: 1 + int(k == "W3"), "szt.", 0)
    d("Rura osłonowa DN32 na przejście skroplin", lambda k: int(k == "W17"), "szt.", 0)
    d("Belka gumowa pod jednostkę, wys. 100, dł. 350", lambda k: 2, "szt.", 0)
    d("Śruba M10 A2 z podkładką gumową", lambda k: 4, "szt.", 0)
    d("R32 do uzupełnienia", lambda k: K.dopelnienie(k), "g", 0)
    p = POS["plyta"]["box"]
    v = (p[2] - p[0]) * (p[3] - p[1]) / 1e6
    w += [("Beton C25/30 na płytę", "", "", "", L2(v * .15, 2), "m³"), ("Siatka Ø8 co 150", "", "", "", L2(v, 1), "m²"),
          ("Kruszywo niewysadzinowe pod płytę", "", "", "", L2((p[2] - p[0] + 100) * (p[3] - p[1] + 100) / 1e6 * .4, 2), "m³")]
    return w


def k6():
    r = ark("IS-K6", "Klimatyzacja — materiały, wykonanie, próby, bilans i kontrole", "bez skali")
    x = 30
    y = r.tabela(x, 548, [("Materiał", 172), ("W2", 38), ("W3", 38), ("W17", 38), ("Razem", 40), ("Jedn.", 30)], materialy(), 2.3, 1.1, "Zestawienie materiału, bez zapasu na odpady") - 8
    y = r.tabela(x, y, [("Nr", 12), ("Etap", 74), ("Co zrobić", 270)], [
        (1, "Przed płytą na gruncie", "Odcinek DN50 dla skroplin W2 do KA-W. Płyta i podbudowa pod jednostki nie zależą od domu, można je zrobić później."),
        (2, "Przed betonem stropu", "Dwie rury osłonowe Ø100 wg IS-K1. Konstruktor zatwierdza położenie."),
        (3, "Murowanie", "Nadproże D-1.07 do +2195. Otwory SP07-1 i SP07-2 w pierwszej warstwie. Otwory SP06 i PZ6 po zgodzie konstruktora."),
        (4, "Kanały i kable na stropie", "Najpierw kanały rekuperacji i kable parteru. Rury klimatyzacji układa się na nich, nie odwrotnie."),
        (5, "Rury", "Jeden odcinek z kręgu od jednostki do jednostki, bez połączeń po drodze. Końce stale zaślepione. Giętarka przy R60, łuki R150 i R250 z ręki na sprężynie."),
        (6, "Próba azotem", "Połączyć tymczasowo oba końce i napełnić suchym azotem stopniowo: 0,5 MPa, 1,5 MPa, ciśnienie próbne. Trzymać 24 h z korektą na temperaturę. Protokół."),
        (7, "Zakrycie", "Dopiero po próbie. Zdjęcia z miarą każdej ściany, podłogi i elewacji. W czasie jastrychu rury zostają pod azotem ok. 0,5 MPa, manometr widoczny."),
        (8, "Jednostki", "Zawiesić wewnętrzne, ustawić zewnętrzne, zrobić kielichy i skręcić kluczem dynamometrycznym. Złącza zaizolować po próbie."),
        (9, "Próżnia", "Pompa próżniowa do 500 mikronów (67 Pa) lub niżej, odciąć i obserwować. Wzrost oznacza wilgoć albo nieszczelność."),
        (10, "Czynnik", "Otworzyć oba zawory do oporu, uzupełnić R32 wagowo według tabeli, ciecz powoli. Naklejka z ilością."),
        (11, "Skropliny", "Wlać 1 l wody do tacy każdej jednostki. Sprawdzić odpływ, syfony i wylot przy AC-W17."),
        (12, "Odbiór", "Wykrywacz R32 na wszystkich złączach, pomiar prądu i temperatur, blokada nocna W3 i W17 od 22 do 6, tryb nocny W2, pomiar hałasu w sypialni.")], 2.2, 1.0, "Kolejność wykonania") - 8
    y = r.tabela(x, y, [("Parametr", 130), ("Wartość", 100), ("Źródło", 126)], [
        ("Nakrętka 6,35 (1/4\")", "13,7–17,7 N·m, klucz 17", "instrukcja montażu serii AY"), ("Nakrętka 9,52 (3/8\")", "34,3–41,2 N·m, klucz 22", "instrukcja montażu serii AY"),
        ("Korki zaworów", "19,6–29,4 N·m", "instrukcja montażu serii AY"), ("Korek przyłącza serwisowego", "13,7–17,7 N·m", "instrukcja montażu serii AY"),
        ("Próżnia", "500 mikronów, 67 Pa", "instrukcja montażu serii AY"), ("Ciśnienie próbne azotu", "największe ciśnienie z tabliczki jednostki zewnętrznej", "ustala instalator wg PN-EN 378-2"),
        ("Największa długość i wysokość", "20 m i 12 m", "OBH931B, str. 19"), ("Uzupełnienie R32", "20 g na każdy metr ponad 7,5 m", "OBH931B, str. 19")], 2.2, 1.0, "Wartości do ustawienia") - 6
    if y < 70:
        raise ValueError(f"IS-K6 lewa kolumna: {y:.0f}")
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
    for f in (k1, k2, k3, k4, k5, k6):
        r = f()
        p = C.OUT / f"IS-{f.__name__.upper()}.dxf"
        r.d.saveas(p)
        w = sprawdz(p)[0]
        print(p.stem, "OK" if not w else f"{len(w)}: {w[:6]}")
        zle += w
    return zle


if __name__ == "__main__":
    sys.exit(bool(main()))
