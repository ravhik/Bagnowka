# -*- coding: utf-8 -*-
"""Arkusz WZ-1: wzmocnienia ścian pod uchwyty (1.05, 1.08) i mocowania bramek na schodach (P-218). Dane: 01_Baza_Domu/wzmocnienia.yaml."""
import json
import sys

import yaml
from shapely.affinity import translate
from shapely.geometry import LineString, Point, box

import cad_instalacje_dom as C
import cad_pion_s1 as S1

D = yaml.safe_load((C.ROOT / "01_Baza_Domu/wzmocnienia.yaml").read_text("utf8"))
SC = 20


def kontrola():
    """Punkty elektryczne w pasie wzmocnienia lub mocowania, płyta na stelażu WC."""
    P = json.loads((C.BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    b = []
    pasy = {k: (LineString([(v["x"], v["y"][0]), (v["x"], v["y"][1])]).buffer(40, cap_style=2), v["z"], v["pom"]) for k, v in D["plyty"].items()}
    pasy.update({k: (LineString([v["linia"][:2], v["linia"][2:]]).buffer(40, cap_style=2), v["z"], v["pom"]) for k, v in D["mur"].items()})
    g = D["bramki"]["BR-D"]
    pasy["BR-D"] = (Point(g["os_x"], g["y"][1]).buffer(80), g["z"], g["pom"])
    for k, (s, z, pom) in pasy.items():
        for n, v in P.items():
            if v[0] == pom and s.intersects(Point(v[2], v[3])) and z[0] - 40 < v[4] < z[1] + 40:
                b.append(f"{k}: punkt {n} na {v[2]} / {v[3]}, h {v[4]}")
    for k, v in D["plyty"].items():
        s = D["stelaz"][float(v["pom"])]
        if v["y"][0] < s[1] and v["y"][1] > s[0]:
            b.append(f"{k}: na stelażu WC")
    for k, v in D["bramki"].items():
        if not 700 <= v["y"][1] - v["y"][0] <= 1100:
            b.append(f"{k}: szerokość")
    return b


def widok(r, kond, okno, dx, x, y, tyt):
    a, b, c, d = okno.bounds
    r.pt(tyt, x, y + (d - b) / SC + 3, 2.8, gr=True)
    r.rzutnia(x, y, (c - a) / SC, (d - b) / SC, (dx + (a + c) / 2, (b + d) / 2), SC)
    S1.rzut(r, kond, okno, SC, dx)
    for k, g in C.meble(kond).items():
        g = g.intersection(okno)
        if g.area > 100:
            r.wielokat(translate(g, dx), "W-MEBLE", lineweight=13)


def plyta(r, k, dx):
    v = D["plyty"][k]
    s = 1 if v["pom"] == "1.05" else -1                       # płyta w głąb przedścianki
    g = box(*sorted((v["x"], v["x"] + s * 30))[:1], v["y"][0], max(v["x"], v["x"] + s * 30), v["y"][1])
    r.wypelnij(translate(g, dx), (240, 200, 140))
    r.wielokat(translate(g, dx), "K-KOLIZJA", lineweight=50)
    r.opis([k], (dx + v["x"], sum(v["y"]) / 2), SC, h=2.5, promien=5, w="K-KOLIZJA", maxr=30, kier=[180, 150, 210] if s > 0 else [0, 30, 330])


def rozwiniecie(r, pom, y0, y1, dx, x, y, tyt):
    """Widok przedścianki od przodu 1:20: oś pozioma y budynku, pionowa z."""
    f = (lambda q: dx - q) if pom == "1.05" else (lambda q: dx + q)      # 1.05 patrzymy na wschód, 1.08 na zachód
    k = sorted((f(y0), f(y1)))
    r.pt(tyt, x, y + 105 + 3, 2.8, gr=True)
    r.rzutnia(x, y, (k[1] - k[0] + 700) / SC, 105, (sum(k) / 2 - 100, 1000), SC)
    r.linia((k[0] - 100, 0), (k[1] + 100, 0), "A-KONTUR", lineweight=50)
    r.wielokat(box(k[0], 0, k[1], 1990), "A-SCIANA-WYKONCZ", lineweight=25)
    s = sorted(f(q) for q in D["stelaz"][float(pom)])
    r.wielokat(box(s[0], 0, s[1], 1120), "W-MEBLE", lineweight=18)
    r.tekst("stelaż WC", (sum(s) / 2, 1190), 1.9, SC)
    m = sum(s) / 2
    r.wielokat(box(m - 180, 80, m + 180, 415), "W-MEBLE", lineweight=25)
    z = {0}
    for n, v in D["plyty"].items():
        if v["pom"] != pom:
            continue
        a, b = sorted(f(q) for q in v["y"])
        g = box(a, v["z"][0], b, v["z"][1])
        r.wypelnij(g, (240, 200, 140))
        r.wielokat(g, "K-KOLIZJA", lineweight=50)
        r.tekst(n, ((a + b) / 2, sum(v["z"]) / 2), 2.4, SC, w="K-KOLIZJA", gr=True, rot=0 if b - a > 200 else 90)
        z |= set(v["z"])
    r.wymiary(sorted(z), k[0] - 260, SC, "y", odn=k[0], j="mm")


def arkusz():
    r = C.Rys("A1", "WZ-1", "Wzmocnienia pod uchwyty i mocowania bramek na schodach", "1:20   •   osie w mm od osi 1/A, y ujemne na południe   •   wysokości od posadzki kondygnacji", "Wnętrza / wykończenie", "1:20", C.model("0"), stadium="PRZYGOTOWANIE — DO UZGODNIENIA")
    widok(r, 0, box(15450, -11250, 17950, -9000), 0, 30, 420, "01   Łazienka 1.05, prysznic i WC")
    for k in ("WZ1", "WZ2", "WZ3"):
        plyta(r, k, 0)
    widok(r, 0, box(11450, -11800, 13600, -9800), 20000, 175, 420, "02   WC 1.08")
    plyta(r, "WZ4", 20000)
    for k, dx in (("WM1", 0), ("WM2", 20000)):
        a, b, c, d = D["mur"][k]["linia"]
        r.linia((a + dx, b), (c + dx, d), "S-WOD-ZW", lineweight=70)
        r.opis([k], (dx + (a + c) / 2, (b + d) / 2), SC, h=2.5, promien=5, w="S-WOD-ZW", maxr=30, kier=[0, 30, 330] if k == "WM1" else [270, 240, 300])
    for k, kond, okno, dx, x, tyt in (("BR-D", 0, box(8900, -10000, 10700, -8150), 40000, 30, "03   Schody, dół"), ("BR-G", 1, box(4700, -10000, 6700, -8150), 60000, 175, "04   Schody, góra")):
        widok(r, kond, okno, dx, x, 270, tyt)
        g = D["bramki"][k]
        y0, y1, o = *g["y"], g["os_x"]
        if kond == 0:
            for i in range(4):
                q = 9882 - 260 * i
                if q > 8900:
                    r.linia((dx + q, -9578), (dx + q, -8578), "A-KONTUR", lineweight=18)
            r.tekst("stopień 1", (dx + 9752 - 180, -9250), 1.9, SC, rot=90)
        else:
            r.linia((dx + 5722, -9578), (dx + 5722, -8574), "A-KONTUR", lineweight=35)
            r.tekst("schody w dół", (dx + 6200, -9000), 1.9, SC)
            r.tekst("hol 2.01", (dx + 5380, -9380), 1.9, SC)
        r.wielokat(box(dx + o - 20, y0 - 40, dx + o + 20, y0), "K-KOLIZJA", lineweight=50)
        r.linia((dx + o, y0), (dx + o, y1), "K-KOLIZJA", lineweight=70)
        r.opis([k], (dx + o, (y0 + y1) / 2), SC, h=2.5, promien=5, w="K-KOLIZJA", maxr=30, kier=[0, 30] if kond == 0 else [180, 210])
        r.opis(["słupek balustrady"], (dx + o, y0 - 20), SC, h=1.9, promien=5, w="X-OPISY", maxr=30, kier=[270, 300, 240])
        r.wymiary([y0, y1], dx + (o + 480 if kond == 0 else o - 620), SC, "y", odn=dx + o, j="mm")
    rozwiniecie(r, "1.05", -10974, -9169, 90000, 30, 130, "05   Przedścianka 1.05 od przodu")
    rozwiniecie(r, "1.08", -11194, -10044, 120000, 175, 130, "06   Przedścianka 1.08 od przodu")
    X, B = 330, 500
    y = r.tabela(X, 552, [("Nr", 18), ("Pokój", 18), ("Y od – do", 52), ("Wysokość", 42), ("Pod co", 150), ("Jak wykonać", 220)],
                 [(k, v["pom"], f"{v['y'][0]} … {v['y'][1]}", f"{v['z'][0]}–{v['z'][1]}", v["do"], "sklejka wodoodporna 18–21 mm albo element montażowy systemu stelaża, skręcone z profilami przedścianki") for k, v in D["plyty"].items()]
                 + [(k, v["pom"], f"{v['linia'][1]} … {v['linia'][3]}" if v["linia"][1] != v["linia"][3] else f"{v['linia'][1]}, x {v['linia'][0]}–{v['linia'][2]}", f"{v['z'][0]}–{v['z'][1]}", v["do"], "mur z bloczka silikatowego: bez płyty, tylko pas bez kabli i rur") for k, v in D["mur"].items()],
                 2.4, 1.1, "Miejsca pod uchwyty, wymiary w mm") - 8
    y = r.tabela(X, y, [("Nr", 18), ("Pokój", 18), ("Oś X", 24), ("Światło", 28), ("Wysokość", 42), ("Opis", 370)],
                 [(k, v["pom"], v["os_x"], v["y"][1] - v["y"][0], f"{v['z'][0]}–{v['z'][1]}", v["opis"]) for k, v in D["bramki"].items()], 2.4, 1.1, "Bramki dla dziecka, wymiary w mm") - 9
    for t, s in (("Przedścianki", "Sama płyta gipsowa z płytkami nie utrzyma uchwytu. Wzmocnienie zamontować przed zamknięciem przedścianki, zrobić zdjęcie z miarką i zachować w dokumentacji domu."),
                 ("Stelaż WC", "Przy WC w 1.05 obok stelaża zostaje tylko 90–110 mm. Dlatego sprawdzić element pod uchwyt przewidziany przez producenta stelaża."),
                 ("Nośność", "Uchwyt i jego mocowanie dobrać do obciążenia podanego przez producenta. Wykonawca potwierdza nośność podłoża."),
                 ("Hydroizolacja", "W prysznicu otwory pod uchwyt wiercić dopiero po wyborze uchwytu, każdy uszczelnić."),
                 ("Bramka dolna", "Mocowanie w ścianie przy trzpieniu T-0.1/5 i w słupku balustrady na pierwszym stopniu. Położenie prętów trzpienia sprawdzić przed wierceniem."),
                 ("Bramka górna", "Nie może otwierać się nad schodami. Zalecana zwijana: nie zasłania oprawy nocnej KN1a i nie zwęża holu."),
                 ("Balustrada", "Słupki przy bramkach wykonać z podkładką lub gwintami pod obejmę. Ujmuje to warsztat balustrady. Położenie słupków ustala projekt balustrady."),
                 ("Wybór bramki", "Bramka zgodna z PN-EN 1930. Demontaż bez śladu: zaślepki w kolorze słupka i ściany."),
                 ("WC 1.08", "Miejsca zgodne z układem miski na osi y −10550. Projekt pokoju jest jeszcze w toku.")):
        r.pt(t, X, y - 2.6, 2.6, gr=True)
        y = r.pakapit(s, X + 46, y, B - 60, 2.6) - 3.5
    if y < 72:
        raise ValueError(f"kolumna wchodzi na tabelkę: {y:.0f}")
    C.legenda(r, [("K-KOLIZJA", None, "wzmocnienie lub bramka"), ("S-WOD-ZW", None, "pas muru bez instalacji")])
    return r


if __name__ == "__main__":
    from kontrola_rysunkow import sprawdz
    b = kontrola()
    print("kontrola:", b)
    f = C.OUT / "WZ-1.dxf"
    arkusz().d.saveas(f)
    w = sprawdz(f)
    print("WZ-1", "OK" if not w[0] else w[0][:8])
    sys.exit(bool(b or w[0]))
