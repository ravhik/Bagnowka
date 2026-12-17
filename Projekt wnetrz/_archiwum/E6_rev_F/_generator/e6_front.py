# -*- coding: utf-8 -*-
"""E6-08 — rośliny na froncie (rev. F): odpowiedź na listę inwestora. A2 poziomo: plan frontu 1:50, ocena 8 gatunków (miejsce, godziny słońca
z e6_sun.py, warunek), widok od domu 1:75 po posadzeniu i po ok. 10 latach, kalendarz, co zeszło z planu."""
import math

from shapely.geometry import Point, box, Polygon

import e6 as G
import e6_osw as O
import e6_plan as PL
import e6_sun as SUN
import e6_wej as W
import src
import wlib as L

S = 50.0
WIN = box(6900, -4700, 22700, 7900)
PX0, PY0 = 24.0, 390.0
tc = W.tc
fz = lambda v, n=0: f"{v:.{n}f}".replace(".", ",")


def where(code, beds):
    return [p for c, p, b in G.plantings() if c == code and (b in beds or (b == "drzewa" and "drzewa" in beds))]


def sunrow(code, beds, z=0.5):
    ps = where(code, beds)
    a, b, c, d = SUN.season(ps[:: max(1, len(ps) // 30)], z)
    return f"{fz(a)}–{fz(b)} h" if round(a) != round(b) else f"{fz(a)} h", f"{fz(c)}–{fz(d)} h" if round(c) != round(d) else f"{fz(c)} h"


def assess():
    """Ocena listy inwestora: (roślina, gdzie, szt. na froncie, słońce V–VIII, słońce 21 IX, wynik, warunek)."""
    F = ("RF1", "RF2", "RISL", "RISL2", "RE", "drzewa")
    n = lambda c, beds=F: len(where(c, beds))
    L_ = [
        ("Grab kolumnowy 'Fastigiata'", "3 przy ogrodzeniu, 1 na wyspie przy furtce", "D5", F, 2.0, "tak, z cięciem",
         "Bez cięcia robi się szeroki (katalogi: 5–6 m i więcej), a rabata ma 1,8 m. Cięcie raz w roku w sierpniu do 1,6 m szerokości. Jeśli nie chcesz go ciąć, kup 'Frans Fontaine': wygląda bardzo podobnie, a ma 2–3 m."),
        ("Kosodrzewina 'Pumilio'", "aleja po obu stronach dojścia", "K3", F, 0.4, "tak, ze skracaniem świec",
         "Po 10 latach ok. 0,5 × 1 m, po wielu latach do 3 m średnicy. W maju skracać młode świece o połowę, wtedy zostaje przy 1,1 m."),
        ("Hortensja 'Limelight'", "2 przy ogrodzeniu, 3 na początku rabaty wsch.", "KR1", F, 0.8, "tak", "Lubi wilgoć — linia kroplująca. Cięcie w marcu."),
        ("Lilak 'Palibin'", "2 za ławką przy wejściu (i 1 na pniu przed kuchnią)", "KR3", F, 0.8, "tak", "Cięcie zaraz po kwitnieniu, nie wiosną. Pachnie w V/VI przy samej ławce."),
        ("Lawenda 'Hidcote'", "pas wzdłuż podjazdu", "L1", ("RISL",), 0.2, "tak, tylko w tym miejscu",
         "Nie znosi mokrej zimy: wał ziemi ze żwirem +15 cm, bez podlewania, bez soli. Nie sadzić obok hortensji — potrzebują odwrotnych warunków."),
        ("Świdośliwa Lamarcka", "soliter na trawniku frontowym", "D6", F, 2.5, "tak, na trawniku",
         "Korona 4–5 m. Na dziedziniec (0,9 m do ściany) i do alei za duża, a owoce w VI/VII brudziłyby płyty i auto. Na dziedzińcu zostaje wąska 'Obelisk'."),
        ("Hortensja 'Strong Annabelle'", "aleja, na zmianę z kosodrzewiną", "KR2", ("RF2", "RISL"), 0.6, "tak", "Zastępuje zwykłą 'Annabelle': sztywniejsze pędy, po deszczu nie kładzie się na dojście."),
        ("Śmiałek darniowy", "między krzewami, dziedziniec, oś włazu szamba", "T5", ("RF1", "RF2", "RISL", "RISL2"), 0.3, "tak", "Z tej listy najlepiej znosi cień i wilgoć. Ścinać w lutym lub marcu."),
    ]
    out = []
    for nm, gdzie, c, beds, z, ok, war in L_:
        s1, s2 = sunrow(c, beds, z)
        out.append((nm, gdzie, n(c, beds), s1, s2, ok, war))
    return out


OUT_PLAN = [("sosna kolumnowa 'Fastigiata' (6 szt.)", "grab kolumnowy 'Fastigiata' (4 szt.)"), ("sosna górska 'Mops' (5)", "kosodrzewina 'Pumilio'"),
            ("hortensja 'Annabelle'", "'Strong Annabelle' — w całym ogrodzie"), ("rozplenica, hakonechloa, przywrotnik", "śmiałek darniowy i lawenda"),
            ("grab formowany przy rowerach", "lilaki 'Palibin' za ławką")]
W_, G_ = (246, 246, 240), (110, 156, 84)
CAL = [  # nazwa, {miesiąc: (kolor, podpis)}, opis
    ("świdośliwy", {4: (W_, "kwiat"), 5: (W_, "kwiat"), 6: ((206, 150, 176), "owoce"), 7: ((206, 150, 176), "owoce"), 9: ((236, 170, 96), "jesień"), 10: ((226, 120, 90), "jesień")}, "biały kwiat, jadalne owoce, czerwona jesień"),
    ("lilak 'Palibin'", {5: ((206, 176, 222), "kwiat"), 6: ((206, 176, 222), "kwiat")}, "fioletowy, mocno pachnie"),
    ("lawenda 'Hidcote'", {6: ((176, 160, 222), "kwiat"), 7: ((176, 160, 222), "kwiat"), 8: ((204, 194, 226), "kwiat")}, "fioletowa, przyciąga pszczoły"),
    ("'Strong Annabelle'", {6: ((226, 236, 206), "kwiat"), 7: (W_, "kwiat"), 8: (W_, "kwiat"), 9: ((222, 230, 190), "kwiat")}, "duże białe kule"),
    ("'Limelight'", {7: ((224, 234, 176), "kwiat"), 8: ((236, 242, 206), "kwiat"), 9: ((240, 236, 226), "kwiat"), 10: ((232, 204, 196), "kwiat")}, "limonkowa, biała, jesienią różowa"),
    ("śmiałek 'Goldtau'", {m: ((226, 212, 146), "kłosy") for m in range(6, 12)}, "złote kłosy, chmura nad rabatą"),
    ("grab 'Fastigiata'", {**{m: ((158, 192, 132), "liść") for m in range(4, 10)}, 10: ((232, 202, 100), "jesień"), 11: ((206, 166, 120), "jesień")}, "część suchych liści zostaje na zimę"),
    ("kosodrzewina", {m: ((140, 172, 146), "zielona") for m in range(1, 13)}, "jedyna zielona zimą"),
]


def annotate(msp, sh):
    P = L.Placer(bounds=(*sh.m(PX0, PY0 - 252), *sh.m(PX0 + 316, PY0)), cell=600.0)
    PL.S = S
    PL.dim(msp, P, (14300, 7250), (17000, 7250), 0, h=1.6)
    PL.dim(msp, P, (17000, 7250), (20600, 7250), 0, h=1.6)
    PL.dim(msp, P, (12700, 5400), (12700, 7222), 0, h=1.6) if False else None
    PL.dim(msp, P, (18900, -3330), (18900, -300), 0, h=1.6)
    W.reg_segments(P, msp)
    lab = lambda lines, xy, **kw: PL.label(msp, P, lines, xy, r=kw.pop("r", 0.6 * S), **kw)
    b = 1.6
    for code, p, tid in G.TREES:
        if WIN.contains(Point(p)):
            nm = {"D5": f"grab 'Fastigiata' {tid}", "D4": "świdośliwa 'Obelisk'", "D6": "świdośliwa Lamarcka"}[code]
            lab([(nm, b, "OPIS-WB")], p, r=0.3 * S, prefer=[(0, 0), (0, 1), (0, -1)], leader=False)
    nm = {"KR1": "'Limelight'", "KR2": "'Strong Annabelle'", "KR3": "'Palibin'", "K3": "'Pumilio'"}
    for code, p, bed in G.plantings():
        if code in nm and WIN.contains(Point(p)) and bed != "KBED":
            lab([(nm[code], 1.4, "OPIS-W")], p, r=0.2 * S, prefer=[(0, 0), (0, 1), (0, -1)], leader=False)
    lab([("lawenda 'Hidcote' na żwirowym wale", b, "OPIS-WB"), ("bez podlewania", 1.35, "OPIS-W")], (7900, 2300), prefer=[(0, -1), (1, -1)])
    lab([("śmiałek: oś włazu szamba", b, "OPIS-W"), ("wąż wozu nad ogrodzeniem", 1.35, "OPIS-W")], (18800, 5950), prefer=[(0, -1), (1, -1)])
    lab([("właz szamba", 1.4, "OPIS-W")], (18800, 3600), prefer=[(1, 0), (0, -1)], color=8)
    lab([("śmiałek darniowy", 1.4, "OPIS-W")], (8700, -1850), prefer=[(1, -1), (1, 0)])
    lab([("ławka", 1.4, "OPIS-WB")], (12600, -825), prefer=[(0, 0), (1, 0)], r=0.1 * S)
    lab([("pokój 1.04", 1.6, "OPIS-W")], (16600, -4000), prefer=[(0, 0)], r=0.1 * S)
    lab([("garaż", 1.6, "OPIS-W")], (7450, -1200), prefer=[(0, 0)], r=0.1 * S)
    lab([("trzcinnik", 1.4, "OPIS-W")], (22000, 2650), prefer=[(-1, 0), (-1, 1)])
    lab([("krąg ściółki Ø 1,4", 1.35, "OPIS-W")], (17600, -700), prefer=[(1, -1), (1, 0)])
    for l in O.PTS:
        if WIN.contains(Point(l["xy"])):
            lab([(l["id"], 1.3, "OPIS-WB")], l["xy"], r=0.35 * S, color=30)
    PL.S = 100.0


def elevation(msp, sh, px, py):
    """Widok od domu na ogrodzenie frontowe 1:75 (na północ; zachód po lewej): stan po ok. 10 latach, linią przerywaną wysokość po posadzeniu."""
    k = 1000 / 75.0
    X = lambda x: px + (x - 7200) / 1000 * k
    pt = lambda x, z: sh.m(X(x), py + z * k)
    R = lambda x0, z0, x1, z1, rgb: PL.fill(msp, Polygon([pt(x0, z0), pt(x1, z0), pt(x1, z1), pt(x0, z1)]), rgb, raw=True)
    R(7200, 0, 22320, 1.6, (72, 74, 78))
    for i in range(1, 9):
        L.line(msp, pt(7200, i * 0.18), pt(22320, i * 0.18), "W_OGR_FAKT", true_color=tc((110, 112, 116)))
    R(G.WICKET[0], 0, G.WICKET[1], 1.6, (46, 48, 52))
    for x in (7200, 9900, 11180, 13400, 15650, 17900, 20100, 22100):
        R(x, 0, x + 240, 1.7, (110, 112, 114))

    def blob(x, w, h, rgb, z0=0.0):
        pts = [pt(x + w / 2 * 1000 * math.cos(t), z0 + (h - z0) * (0.5 + 0.5 * math.sin(t))) for t in [i * math.pi / 18 for i in range(36)]]
        pts = [(a, max(b, pt(0, 0)[1])) for a, b in pts]
        PL.fill(msp, Polygon(pts).buffer(0), rgb, raw=True)
        L.pline(msp, pts, "W_OGR_ROSL", close=True, true_color=tc(tuple(int(c * 0.7) for c in rgb)))
    for code, p, tid in G.TREES:
        if code == "D5":
            pts = [pt(p[0] + a * 1000, z) for a, z in W.column_pts(1.6, 6.5)]
            PL.fill(msp, Polygon(pts).buffer(0), (120, 156, 92), raw=True)
            L.pline(msp, pts, "W_OGR_ROSL", close=True, true_color=tc((70, 100, 56)))
            q = [pt(p[0] + a * 1000, z) for a, z in W.column_pts(0.8, 2.8)]
            L.pline(msp, q, "W_OGR_FAKT", close=True, linetype="DASHED2", ltscale=S * 0.1, true_color=tc((40, 60, 30)))
    for code, p, bed in sorted(G.plantings(), key=lambda q: -q[1][1]):
        x, y = p
        if bed not in ("RF1", "RF2", "RISL", "RE") or y < -300:
            continue
        if code == "KR1":
            blob(x, 1.5, 1.8, (214, 226, 178))
        elif code == "KR2":
            blob(x, 1.3, 1.3, (226, 232, 214))
        elif code == "K3":
            blob(x, 1.1, 0.8, (70, 104, 76))
        elif code == "KR3":
            blob(x, 1.2, 1.35, (190, 160, 206))
        elif code == "T5":
            blob(x, 0.5, 0.6, (200, 190, 130))
        elif code == "L1":
            blob(x, 0.38, 0.4, (150, 132, 204))
    x, y = G.LAMB                                              # soliter bliżej domu: tylko pnie i obrys korony, żeby było widać ogrodzenie
    for d in (-0.5, -0.2, 0.15, 0.5):
        L.line(msp, pt(x + d * 150, 0), pt(x + d * 1600, 2.6), "W_OGR_ROSL", lineweight=35, true_color=tc((96, 78, 60)))
    crown = [pt(x + 2250 * math.cos(t) * (1 + 0.05 * math.sin(9 * t)), 3.9 + 2.0 * math.sin(t) * (1 + 0.05 * math.cos(7 * t))) for t in [i * math.pi / 40 for i in range(80)]]
    L.pline(msp, crown, "W_OGR_ROSL", close=True, lineweight=35, true_color=tc((60, 100, 50)))
    L.line(msp, sh.m(X(7200), py), sh.m(X(22320), py), "W-OGR-BUD")
    for nm, x, z in (("grab F4", 7950, 6.9), ("grab F1", 14300, 6.9), ("grab F2", 17000, 6.9), ("grab F3", 20600, 6.9)):
        L.text(msp, nm, pt(x, z), 1.4 * S, "W-OGR-OPIS", "OPIS", "BOTTOM_CENTER")
    L.text(msp, "furtka", pt(10675, 1.95), 1.4 * S, "W-OGR-OPIS", "OPIS", "BOTTOM_CENTER")
    sh.t("WIDOK OD DOMU NA OGRODZENIE 1:75 — po ok. 10 latach (przerywana: graby po posadzeniu 2,8 m)", px, py - 5, 2.2, "S-OPISY", "OPIS-B")
    sh.t("Zielony obrys: korona świdośliwy Lamarcka, która stoi bliżej domu, na trawniku.", px, py - 9, 1.8, "S-OPISY")


def calendar(msp, sh, px, py):
    sh.t("CO WIDAĆ W KOLEJNYCH MIESIĄCACH", px, py, 2.4, "S-OPISY", "OPIS-B")
    w0, cw, rh = 36.0, 16.2, 9.6
    y = py - 3.5
    for i, m in enumerate("I II III IV V VI VII VIII IX X XI XII".split()):
        sh.t(m, px + w0 + (i + 0.5) * cw, y - 3.6, 1.9, "S-OPISY", "OPIS-B", "BOTTOM_CENTER")
    y -= 4.8
    for nm, mm, d in CAL:
        sh.t(nm, px, y - rh / 2 - 0.9, 1.9, "S-OPISY", "OPIS-B")
        for i in range(12):
            a, b = sh.m(px + w0 + i * cw, y - rh + 0.5), sh.m(px + w0 + (i + 1) * cw, y - 0.5)
            if i + 1 in mm:
                PL.fill(msp, box(a[0], a[1], b[0], b[1]), mm[i + 1][0], layer="S-TABELA", raw=True)
                sh.t(mm[i + 1][1], px + w0 + (i + 0.5) * cw, y - rh / 2, 1.6, "S-OPISY", "OPIS", "MIDDLE_CENTER")
            L.rect(msp, *a, *b, "S-TABELA")
        sh.t(d, px + w0 + 12 * cw + 2.0, y - rh / 2 - 0.9, 1.8, "S-OPISY")
        y -= rh
    return y


def sheet_08():
    PL.SEGS.clear()
    W.WIN, W.X0, W.Y0 = WIN, WIN.bounds[0] - PX0 * S, WIN.bounds[3] - PY0 * S
    X0, Y0 = W.X0, W.Y0
    doc = L.new_doc()
    PL.setup(doc)
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (X0, Y0), "E6-08", "Rośliny na froncie",
                 "Rev. F • odpowiedź na listę inwestora: wszystkie 8 gatunków mieści się na froncie, trzy z warunkiem • plan 1:50, widok 1:75", scale_txt="1:50, 1:75")
    PL.MODE[0] = "full"
    W.plan(msp, sh, marks=False)
    L.pline(msp, list(G.SZ_TANK.exterior.coords), "W_OGR_FAKT", linetype="DASHED", ltscale=S * 0.4)
    msp.add_circle((18800, 3600), 300, dxfattribs={"layer": "W-OGR-MALA"})
    L.pline(msp, [(18800, 7250), (18800, 3900)], "W_OGR_FAKT", linetype="CENTER", ltscale=S * 0.2)
    L.rect(msp, *WIN.bounds, "W-OGR-NUM")
    annotate(msp, sh)
    PL.S = S
    PL.north(msp, sh, 298, 246)
    PL.S = 100.0
    x = 346
    rows = [(a, b, c, d, e, f, g) for a, b, c, d, e, f, g in assess()]
    y = PL.table(sh, x, PY0, [("Twoja lista", 36), ("Gdzie", 40), ("szt.", 8), ("słońce V–VIII", 21), ("słońce 21 IX", 20), ("Pasuje?", 23), ("Warunek / dlaczego tak", 90)], rows, h=1.95,
                 title="TWOJA LISTA ROŚLIN — CZY PASUJE NA FRONT")
    y = sh.para("Słońce: godziny bezpośredniego słońca na dobę policzone z bryły domu wg PB (dach 30°, kalenica ok. +7,2 m), bez chmur, drzew i domów sąsiadów, przy wolnym horyzoncie. Front leży od północy, ale dom jest niski, więc od maja do sierpnia "
                "ma prawie pełne słońce. Wyjątek to dziedziniec przy ścianie garażu: 4–9 h w lecie i poniżej 1 h jesienią — dlatego tam rośnie śmiałek, a nie lawenda.", x, y - 1.5, 1.9, 236, "S-OPISY") - 1.5
    y = PL.table(sh, x, y - 1, [("Zeszło z planu", 70), ("Zamiast tego", 72), ("Dlaczego", 96)], [
        (OUT_PLAN[0][0], OUT_PLAN[0][1], "zmienia Twoją wcześniejszą decyzję o sosnach; iglaki i graby w jednym rzędzie gryzłyby się — do potwierdzenia"),
        (OUT_PLAN[1][0], OUT_PLAN[1][1], "ta sama rola: zielony punkt zimą"),
        (OUT_PLAN[2][0], OUT_PLAN[2][1], "jedna odmiana, jedno cięcie"),
        (OUT_PLAN[3][0], OUT_PLAN[3][1], "mniej gatunków, spokojniejszy front"),
        (OUT_PLAN[4][0], OUT_PLAN[4][1], "nie ma już czego zasłaniać")], h=1.95, title="CO ZMIENIA TA LISTA")
    y = PL.table(sh, x, y - 3, [("Dwie strefy wody", 238)], [
        ("Wilgotna (linia kroplująca S3): hortensje, śmiałek, graby, lilaki, świdośliwa 'Obelisk'. Kosodrzewina zniesie ją na lekkim podłożu.",),
        ("Sucha (bez podlewania): lawenda wzdłuż podjazdu. Te dwie grupy są rozdzielone — to najczęstszy błąd przy łączeniu lawendy z hortensjami.",)], h=1.95, title="PODLEWANIE")
    y = PL.table(sh, x, y - 3, [("Dalej od rur i zbiornika", 238)], [
        ("Graby F2 i F3: 1,51 m od zbiornika szczelnego — bariera korzeniowa 0,6 m. Między nimi 2,0 m wolnej przerwy na wąż wozu asenizacyjnego.",),
        ("Świdośliwa Lamarcka: 3,0 m od kanalizacji, 2,5 m od zbiornika, 2,3 m od rury deszczowej (bariera), 3,0 m od ściany domu. Lilaki: 1,0 m od kanalizacji.",),
        ("Pies: żadna z tych roślin nie jest silnie trująca. Lawenda i hortensje w większej ilości mogą podrażnić żołądek.",)], h=1.95, title="ODLEGŁOŚCI I BEZPIECZEŃSTWO")
    calendar(msp, sh, 24, 124)
    elevation(msp, sh, 352, 106)
    path = src.GEN / "out" / "E6-08.dxf"
    doc.saveas(str(path))
    return path, sh.window


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for r in assess():
        print(r[:6])
    print(sheet_08())
