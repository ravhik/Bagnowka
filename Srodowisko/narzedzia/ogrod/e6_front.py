# -*- coding: utf-8 -*-
"""E6-08 — rośliny na froncie (rev. H): uproszczona, grupowa kompozycja z listy inwestora. A2 poziomo: plan frontu 1:50, ocena gatunków (miejsce, godziny słońca
z e6_sun.py, warunek), widok od domu 1:75 po posadzeniu i po ok. 10 latach, kalendarz, co zeszło z planu."""
import math

from shapely.geometry import Point, box, Polygon

import e6 as G
import e6_osw as O
import e6_plan as PL
import e6_ros as RO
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
    return [p for c, p, b in G.plantings() if c == code and p[1] > -3000 and p[0] > 6000 and (b in beds or (b == "drzewa" and "drzewa" in beds))]


def sunrow(code, beds, z=0.5):
    ps = where(code, beds)
    a, b, c, d = SUN.season(ps[:: max(1, len(ps) // 30)], z, None if code[0] == "D" else 10)      # drzewo nie zacienia samo siebie
    return f"{fz(a)}–{fz(b)} h" if round(a) != round(b) else f"{fz(a)} h", f"{fz(c)}–{fz(d)} h" if round(c) != round(d) else f"{fz(c)} h"


def assess():
    """Ocena listy inwestora: (roślina, gdzie, szt. na froncie, słońce V–VIII, słońce 21 IX, wynik, warunek)."""
    F = ("RF1", "RF2", "RISL", "RISL2", "RE", "SOL", "drzewa")
    n = lambda c, beds=F: len(where(c, beds))
    L_ = [
        ("Grab kolumnowy 'Frans Fontaine'", "po obu stronach furtki i w narożniku wsch.", "D3", F, 2.0, "tak, bez cięcia",
         "Zamiast 'Fastigiata'. Katalogi: 'Frans Fontaine' 8–10 × 2–3 m, 'Fastigiata' z wiekiem 5–6 m szerokości i więcej — w rabacie 1,8 m wymagałaby cięcia co roku. Ta sama odmiana rośnie przy tarasie."),
        ("Kosodrzewina 'Pumilio'", "para w rabacie wsch., z miejscem na rozrost", "K3", F, 0.4, "tak",
         "Tylko tam, gdzie ma 1,5 m szerokości i może rosnąć bez skracania świec."),
        ("Kosodrzewina 'Mops'", "pary przy furtce (3 + 2 szt.)", "K4", F, 0.3, "tak, zamiast 'Pumilio' przy dojściu",
         "Ta sama roślina w zwartej odmianie: 0,5 × 0,75 m po 10 latach, nie wchodzi na płyty."),
        ("Hortensja 'Limelight'", "grupa 2 szt. przy ogrodzeniu i 3 szt. w rabacie wsch.", "KR1", F, 0.8, "tak", "Białe tło widoczne od furtki i z pokoju 1.04. Linia kroplująca, cięcie w marcu."),
        ("Hortensja 'Strong Annabelle'", "jednolite grupy 4 i 3 szt. po obu stronach dojścia", "KR2", ("RF2", "RISL"), 0.6, "tak", "Pędy nie kładą się na dojście po deszczu."),
        ("Lilak 'Palibin'", "2 za ławką przy wejściu", "KR3", F, 0.8, "tak", "Cięcie zaraz po kwitnieniu. Pachnie w V/VI przy samej ławce."),
        ("Świdośliwa Lamarcka", "w osi trawnika i w linii elewacji garażu, rabata 3,0 × 3,0 m ze śmiałkiem", "D6", F, 2.5, "tak, na trawniku",
         "Korona ok. 4 m po 10, 5 m po 20 i 6 m po 30 latach. Cztery warianty porównuje arkusz E6-13. Na dziedzińcu zostaje wąska 'Obelisk'."),
        ("Lawenda 'Hidcote'", "zwarty pas wzdłuż podjazdu", "L1", ("RISL",), 0.2, "tak, tylko w tym miejscu",
         "Żwirowy wał +15 cm, bez podlewania, bez soli, z dala od hortensji."),
        ("Śmiałek darniowy 'Goldtau'", "brzeg dojścia, dziedziniec, pod świdośliwą, oś włazu szamba", "T5", F, 0.3, "tak", "Jedyna trawa na froncie. Ścinać w lutym."),
    ]
    out = []
    for nm, gdzie, c, beds, z, ok, war in L_:
        s1, s2 = sunrow(c, beds, z)
        out.append((nm, gdzie, n(c, beds), s1, s2, ok, war))
    return out


OUT_PLAN_F = [("graby 'Fastigiata' (4 szt., cięte co roku)", "'Frans Fontaine' (3 szt.)", "docelowa szerokość mieści się w rabacie bez cięcia; jedna odmiana w całym ogrodzie"),
            ("hortensje i kosodrzewina na przemian", "grupy jednogatunkowe, lustrzane po obu stronach dojścia", "spokojniejszy, bardziej formalny front"),
            ("'Pumilio' przy dojściu (4 szt.)", "'Mops' (5 szt.); 'Pumilio' tylko w rabacie wsch.", "'Pumilio' rośnie do 3 m średnicy i wymagałaby skracania"),
            ("krąg ściółki Ø 1,4 pod świdośliwą", "kwadratowa rabata 2,4 × 2,4 m ze śmiałkiem i krokusami", "ta sama geometria co reszta ogrodu; wymiar zgodny na planie i w opisie"),
            ("trzcinnik w rabacie wsch. przy froncie", "śmiałek", "na froncie jedna trawa")]
OUT_PLAN = [("świdośliwa Lamarcka (17,00; −0,30), 1,85 m od osi okna, bez związku z osiami", "(17,14; 0,38): przecięcie osi trawnika z linią elewacji garażu", "drzewo ma czytelny powód, żeby stać właśnie tu; po obu stronach zostają równe pasy trawnika 2,2 m"),
            ("rabata pod drzewem 2,4 × 2,4 m", "3,0 × 3,0 m", "większy kwadrat pasuje skalą do korony; pnie są dalej od kosiarki"),
            ("korona po 30 latach do 0,1 m od ściany", "0,6 m od ściany", "3,71 m od pnia do ściany zamiast 3,03 m"),
            ("—", "pozostałe rośliny frontu bez zmian", "graby, hortensje, 'Obelisk', lilaki i lawenda zostają z rev. G")]
W_, G_ = (246, 246, 240), (110, 156, 84)
CAL = [  # nazwa, {miesiąc: (kolor, podpis)}, opis
    ("świdośliwy", {4: (W_, "kwiat"), 5: (W_, "kwiat"), 6: ((206, 150, 176), "owoce"), 7: ((206, 150, 176), "owoce"), 9: ((236, 170, 96), "jesień"), 10: ((226, 120, 90), "jesień")}, "biały kwiat, jadalne owoce, czerwona jesień"),
    ("lilak 'Palibin'", {5: ((206, 176, 222), "kwiat"), 6: ((206, 176, 222), "kwiat")}, "fioletowy, mocno pachnie"),
    ("lawenda 'Hidcote'", {6: ((176, 160, 222), "kwiat"), 7: ((176, 160, 222), "kwiat"), 8: ((204, 194, 226), "kwiat")}, "fioletowa, przyciąga pszczoły"),
    ("'Strong Annabelle'", {6: ((226, 236, 206), "kwiat"), 7: (W_, "kwiat"), 8: (W_, "kwiat"), 9: ((222, 230, 190), "kwiat")}, "duże białe kule"),
    ("'Limelight'", {7: ((224, 234, 176), "kwiat"), 8: ((236, 242, 206), "kwiat"), 9: ((240, 236, 226), "kwiat"), 10: ((232, 204, 196), "kwiat")}, "limonkowa, biała, jesienią różowa"),
    ("śmiałek 'Goldtau'", {m: ((226, 212, 146), "kłosy") for m in range(6, 12)}, "złote kłosy, chmura nad rabatą"),
    ("grab 'Frans Fontaine'", {**{m: ((158, 192, 132), "liść") for m in range(4, 10)}, 10: ((232, 202, 100), "jesień"), 11: ((206, 166, 120), "jesień")}, "część suchych liści zostaje na zimę"),
    ("kosodrzewina", {m: ((140, 172, 146), "zielona") for m in range(1, 13)}, "zielona przez całą zimę"),
]


def annotate(msp, sh):
    P = L.Placer(bounds=(*sh.m(PX0, PY0 - 252), *sh.m(PX0 + 316, PY0)), cell=600.0)
    PL.S = S
    PL.dim(msp, P, (14350, 7250), (21300, 7250), 0, h=1.6)
    PL.dim(msp, P, (G.X_WE, -2350), (G.SOL.bounds[0], -2350), 0, h=1.6)
    PL.dim(msp, P, (G.SOL.bounds[0], -2350), (G.SOL.bounds[2], -2350), 0, h=1.6)
    PL.dim(msp, P, (G.SOL.bounds[2], -2350), (20830, -2350), 0, h=1.6)
    L.line(msp, (G.X_GE, G.Y_GN), (19900, G.Y_GN), "W_OGR_FAKT", linetype="CENTER", ltscale=S * .2, true_color=tc((200, 30, 30)))
    L.line(msp, (G.LAWN_AX, -3000), (G.LAWN_AX, 5400), "W_OGR_FAKT", linetype="CENTER", ltscale=S * .2, true_color=tc((200, 30, 30)))
    PL.dim(msp, P, (12700, 5400), (12700, 7222), 0, h=1.6) if False else None
    PL.dim(msp, P, (19350, G.Y_104), (19350, G.Y_GN), 0, h=1.6)
    W.reg_segments(P, msp)
    lab = lambda lines, xy, **kw: PL.label(msp, P, lines, xy, r=kw.pop("r", 0.6 * S), **kw)
    b = 1.6
    for code, p, tid in G.TREES:
        if WIN.contains(Point(p)):
            nm = {"D3": f"grab 'Frans Fontaine' {tid}", "D4": "świdośliwa 'Obelisk'", "D6": "świdośliwa Lamarcka"}[code]
            lab([(nm, b, "OPIS-WB")], p, r=0.3 * S, prefer=[(0, 0), (0, 1), (0, -1)], leader=False)
    nm = {"KR1": "'Limelight'", "KR2": "'Strong Annabelle'", "KR3": "'Palibin'", "K3": "'Pumilio'", "K4": "'Mops'"}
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
    lab([("rabata 3,0 × 3,0 m: śmiałek + krokusy", 1.4, "OPIS-WB")], (18500, 1500), prefer=[(1, 1), (1, 0)])
    lab([("oś trawnika", 1.35, "OPIS-W")], (G.LAWN_AX, 3600), prefer=[(1, 1), (-1, 1)], color=1)
    lab([("linia elewacji garażu", 1.35, "OPIS-W")], (14600, G.Y_GN), prefer=[(0, 1), (1, 1)], color=1)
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
        if tid[0] == "F":
            (h10, w10), (h0, w0) = RO.size("D3", 10), RO.size("D3", 0)
            pts = [pt(p[0] + a * 1000, z) for a, z in W.column_pts(w10, h10)]
            PL.fill(msp, Polygon(pts).buffer(0), (120, 156, 92), raw=True)
            L.pline(msp, pts, "W_OGR_ROSL", close=True, true_color=tc((70, 100, 56)))
            q = [pt(p[0] + a * 1000, z) for a, z in W.column_pts(w0, h0)]
            L.pline(msp, q, "W_OGR_FAKT", close=True, linetype="DASHED2", ltscale=S * 0.1, true_color=tc((40, 60, 30)))
    for code, p, bed in sorted(G.plantings(), key=lambda q: -q[1][1]):
        x, y = p
        if bed not in ("RF1", "RF2", "RISL", "RE") or y < -300:
            continue
        if code[0] in "KTL" and bed != "SOL":
            h_, w_ = RO.size(code, 10)
            blob(x, w_, h_, {"KR1": (214, 226, 178), "KR2": (226, 232, 214), "K3": (70, 104, 76), "K4": (74, 112, 84), "KR3": (190, 160, 206), "T5": (200, 190, 130), "L1": (150, 132, 204)}.get(code, (190, 190, 150)))
    x, y = G.LAMB                                              # soliter bliżej domu: tylko pnie i obrys korony, żeby było widać ogrodzenie
    for d in (-0.5, -0.2, 0.15, 0.5):
        L.line(msp, pt(x + d * 150, 0), pt(x + d * 1600, 2.6), "W_OGR_ROSL", lineweight=35, true_color=tc((96, 78, 60)))
    crown = [pt(x + 1950 * math.cos(t) * (1 + 0.05 * math.sin(9 * t)), 3.2 + 1.75 * math.sin(t) * (1 + 0.05 * math.cos(7 * t))) for t in [i * math.pi / 40 for i in range(80)]]
    L.pline(msp, crown, "W_OGR_ROSL", close=True, lineweight=35, true_color=tc((60, 100, 50)))
    L.line(msp, sh.m(X(7200), py), sh.m(X(22320), py), "W-OGR-BUD")
    for nm, x, z in (("grab F1", 7950, 6.0), ("grab F2", 14350, 6.0), ("grab F3", 21300, 6.0)):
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
                 "Rev. H • świdośliwa w osi trawnika i w linii elewacji garażu (warianty: E6-13), reszta kompozycji bez zmian • plan 1:50, widok 1:75", scale_txt="1:50, 1:75")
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
    y = PL.table(sh, x, PY0, [("Roślina", 36), ("Gdzie", 40), ("szt.", 8), ("słońce V–VIII", 21), ("słońce 21 IX", 20), ("Pasuje?", 23), ("Warunek / dlaczego tak", 90)], rows, h=1.95,
                 title="ROŚLINY NA FRONCIE — MIEJSCE, SŁOŃCE, WARUNKI")
    y = sh.para("Słońce: godziny bezpośredniego słońca na dobę policzone z bryły domu wg PB i drzew po 10 latach, bez chmur i domów sąsiadów, przy wolnym horyzoncie. Front leży od północy, ale dom jest niski, więc od maja do sierpnia "
                "ma prawie pełne słońce. Wyjątek to dziedziniec przy ścianie garażu: średnio ok. 3–5 h w lecie, jesienią prawie nic — dlatego tam rośnie śmiałek, a nie lawenda.", x, y - 1.5, 1.9, 236, "S-OPISY") - 1.5
    y = PL.table(sh, x, y - 1, [("W rev. G", 70), ("Teraz", 78), ("Dlaczego", 90)], OUT_PLAN, h=1.95, title="CO SIĘ ZMIENIŁO OD REV. G")
    y = PL.table(sh, x, y - 3, [("Dwie strefy wody", 238)], [
        ("Wilgotna (linia kroplująca S3): hortensje, śmiałek, lilaki; przy kosodrzewinach co drugi emiter zaślepiony. Drzewa: osobne pętle S5, rzadko i długo.",),
        ("Sucha (bez podlewania): lawenda wzdłuż podjazdu. Te dwie grupy są rozdzielone — to najczęstszy błąd przy łączeniu lawendy z hortensjami.",)], h=1.95, title="PODLEWANIE")
    y = PL.table(sh, x, y - 3, [("Dalej od rur i zbiornika", 238)], [
        ("Graby F2 i F3: 1,12 m od granicy, F3 1,54 m od zbiornika szczelnego (zbiornik monolityczny, bez bariery). Między hortensjami a grabem F3 zostaje 2,0 m na wąż wozu asenizacyjnego.",),
        ("Świdośliwa Lamarcka: 1,8 m od zbiornika (3,6 m od włazu), 3,0 m od rury deszczowej, 3,1 m od kanalizacji, 3,7 m od ściany domu. Lilaki: 1,0 m od kanalizacji.",),
        ("Pies: żadna z tych roślin nie jest silnie trująca. Lawenda i hortensje w większej ilości mogą podrażnić żołądek.",)], h=1.95, title="ODLEGŁOŚCI I BEZPIECZEŃSTWO")
    calendar(msp, sh, 24, 124)
    elevation(msp, sh, 352, 106)
    path = src.OUT / "E6-08.dxf"
    import wlib as _wl
    _wl.zapisz(doc, path)                # warstwy wg Srodowisko/szablony/standard.yaml
    return path, sh.window


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for r in assess():
        print(r[:6])
    print(sheet_08())
