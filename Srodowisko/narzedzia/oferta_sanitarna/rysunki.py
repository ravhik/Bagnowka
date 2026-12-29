# -*- coding: utf-8 -*-
"""Rysunki poglądowe całych kondygnacji do zapytania ofertowego: A3, rzuty 1:100, teren 1:200. Dane wprost z modelu domu (01_Baza_Domu)."""
import sys
from html import escape
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
sys.path[:0] = [str(ROOT / "Srodowisko/narzedzia/pt2"), str(ROOT / "Srodowisko/narzedzia/ogrod")]
sys.dont_write_bytecode = True
import cad_instalacje_dom as C  # noqa: E402
import rekuperacja_ifc  # noqa: E402
import src  # noqa: E402

PD = C.PD
NAZWY = {**C.NAZWY, "2.06": "Siłownia"}
ZW, CW, CY, KA, NA, WY, ZA, PO, SO = "#1769c2", "#d12c2c", "#c23fb0", "#8a5a1a", "#1769c2", "#e07b00", "#d12c2c", "#2f5fd0", "#1b8f7a"
WENT = C.Y("wentylacja_ac.yaml")["wentylacja"]
SAN = C.Y("wod_kan.yaml")["sanitarne"]
POD = C.Y("poddasze_co_PD11.yaml")
TER = C.Y("teren_ogrod.yaml")
f0 = lambda v: f"{v:.0f}"
f1 = lambda v: f"{v:.1f}".replace(".", ",")


def src_rz():
    import e6
    return e6.CRATES


class Rzut:
    """Płótno w mm papieru; współrzędne modelu w mm, y na północ."""

    def __init__(s, x0, y1, sk, w, h):
        s.x0, s.y1, s.sk, s.w, s.h, s.b, s.zaj = x0, y1, sk, w, h, [], []

    def p(s, x, y):
        return (x - s.x0) / s.sk, (s.y1 - y) / s.sk

    def lin(s, pts, k, g=.35, kr="", zam=False, fill="none"):
        d = " ".join(f"{a:.2f},{b:.2f}" for a, b in (s.p(*q[:2]) for q in pts))
        s.b.append(f'<{"polygon" if zam else "polyline"} points="{d}" fill="{fill}" stroke="{k}" stroke-width="{g}" stroke-linejoin="round"' + (f' stroke-dasharray="{kr}"' if kr else "") + "/>")

    def pole(s, g, fill, k="none", gr=.2, kr=""):
        for q in getattr(g, "geoms", [g]):
            if q.geom_type != "Polygon" or q.is_empty:
                continue
            d = "".join("M" + "L".join("%.2f %.2f" % s.p(*a[:2]) for a in r.coords) + "Z" for r in [q.exterior, *q.interiors])
            s.b.append(f'<path d="{d}" fill="{fill}" fill-rule="evenodd" stroke="{k}" stroke-width="{gr}"' + (f' stroke-dasharray="{kr}"' if kr else "") + "/>")

    def kolo(s, x, y, r, k, fill="#fff", g=.4):
        a, b = s.p(x, y)
        s.b.append(f'<circle cx="{a:.2f}" cy="{b:.2f}" r="{r}" fill="{fill}" stroke="{k}" stroke-width="{g}"/>')

    def _ramka(s, a, b, w, n, h):
        return box(a - w / 2, b - h * .85, a + w / 2, b + h * (1.15 * (n - 1) + .3))

    def txt(s, x, y, linie, h=2.1, k="#222", gr=False, szukaj=True):
        """Napis z białym tłem; przy zajętym miejscu szuka najbliższego wolnego."""
        linie = [linie] if isinstance(linie, str) else linie
        w = max(len(t) for t in linie) * h * (.57 if gr else .53) + .8
        a0, b0 = s.p(x, y)
        naj = (a0, b0)
        if szukaj:
            kand = [(0, 0)] + [(r * dx, r * dy) for r in (3, 5, 7.5, 10, 13, 17) for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0), (.8, -.8), (-.8, -.8), (.8, .8), (-.8, .8))]
            for dx, dy in kand:
                r = s._ramka(a0 + dx, b0 + dy, w, len(linie), h)
                if r.bounds[0] > 0 and r.bounds[2] < s.w and not any(r.intersects(q) for q in s.zaj):
                    naj = (a0 + dx, b0 + dy)
                    break
            else:
                print("  brak miejsca:", linie)
        a, b = naj
        r = s._ramka(a, b, w, len(linie), h)
        s.zaj.append(r)
        if abs(a - a0) + abs(b - b0) > 4:
            s.b.append(f'<line x1="{a0:.2f}" y1="{b0:.2f}" x2="{a:.2f}" y2="{b:.2f}" stroke="{k}" stroke-width=".15"/>')
        q = r.bounds
        s.b.append(f'<rect x="{q[0]:.2f}" y="{q[1]:.2f}" width="{q[2]-q[0]:.2f}" height="{q[3]-q[1]:.2f}" fill="#fff" fill-opacity=".86"/>')
        for i, t in enumerate(linie):
            s.b.append(f'<text x="{a:.2f}" y="{b+i*h*1.15:.2f}" font-size="{h}" text-anchor="middle" fill="{k}"' + (' font-weight="bold"' if gr else "") + f'>{escape(t)}</text>')

    def svg(s):
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" style="width:{s.w}mm;height:{s.h}mm" font-family="Arial">{"".join(s.b)}</svg>'


def rzut(kond, nazwy=True):
    r = Rzut(-900, 700, 100, 197, 190)
    otw = C.otwory(kond)
    dz = unary_union([box(*v["rect"]).buffer(1) for v in otw.values()])
    for w, g in C.sciany(kond):
        r.pole(g.difference(dz), "#c9c9c9" if w.get("klasa") in ("nosna", "zewn") else "#dedede", "#777", .12)
    for v in otw.values():
        r.pole(box(*v["rect"]), "#fff", "#999", .12)
    for g in C.meble(kond).values():
        r.pole(g, "none", "#d0d0d0", .12)
    if kond:
        r.pole(box(5722, -9578, 9909, -8559), "none", "#999", .2, "1 .6")
        r.txt(7800, -9070, "schody", 1.8, "#777")
    r.pokoje = PD.model(kond).pomieszczenia()
    if nazwy:
        for q, g in r.pokoje.items():
            c = g.representative_point()
            r.txt(c.x, c.y, [q, NAZWY[q]] if g.area > 5e6 else [q], 2.0, "#444", True)
    return r


def tab(glowa, w, kl=""):
    return f'<table class="{kl}"><tr>' + "".join(f"<th>{h}</th>" for h in glowa) + "</tr>" + "".join("<tr>" + "".join(f"<td>{x}</td>" for x in a) + "</tr>" for a in w) + "</table>"


def leg(poz):
    return '<div class="leg">' + "".join(f'<span><svg width="9mm" height="3mm" viewBox="0 0 9 3">' + (f'<circle cx="4.5" cy="1.5" r="1.2" fill="#fff" stroke="{k}" stroke-width=".5"/>' if t == "o" else f'<line x1="0" x2="9" y1="1.5" y2="1.5" stroke="{k}" stroke-width=".7"' + (f' stroke-dasharray="{t}"' if t else "") + "/>") + f"</svg>{o}</span>" for k, t, o in poz) + "</div>"


def strona(nr, tyt, r, prawa, skala="1:100"):
    return (f'<section><header><b>{nr}</b> {tyt}<i>{skala}, druk A3 bez skalowania &nbsp;|&nbsp; północ u góry</i></header><div class="rz">{r.svg()}</div><aside>{prawa}</aside>'
            f'<footer>Bagnówka, dz. 21/27, Białystok. <b>Rysunek poglądowy do oferty, nie do wykonania.</b> Stan 29.12.2026.</footer></section>')


# ------------------------------------------------------------ ogrzewanie
def grzanie(kond, nr):
    r, m = rzut(kond, False), PD.model(kond)
    O, S = m.obliczenia(), m.petle()
    for k, g in m.rury().items():
        r.lin(g.coords, "#d86a5a" if hash(k) and int(k[-2:]) % 2 else "#5a7fd8", .16)
    for n, v in C.magistrale(kond):
        for w, g in v.items():
            r.lin(g.coords, ZA if w.endswith("ZAS") else PO, .55, "2 .8")
    U = PD.BUD["instalacje"]["urzadzenia"]
    for n in (("CO01", "CO02", "PC") if not kond else ("CO03",)):
        b = box(*(U[n]["box"][:2] + U[n]["box"][3:5]))
        r.pole(b, "#ffd76a", "#333", .3)
        r.txt(*b.centroid.coords[0], {"PC": "pompa ciepła"}.get(n, n), 2.3, "#000", True)
    for q, g in r.pokoje.items():
        c = g.representative_point()
        r.txt(c.x, c.y, [q, NAZWY[q]] if g.area > 5e6 else [q], 2.0, "#444", True)
    szer = [a for a, s in S.items() if s["d"].get("szereg")]
    w = [(k, "/".join(s["pom"]), f0(s["Tb"]), f1(O[k]["A"]), "w szeregu" if k in szer else f0(O[k]["L"]), "tak" if tak(k, s) else "–") for k, s in S.items()]
    L, A = sum(o["L"] for k, o in O.items() if k not in szer), sum(o["A"] for o in O.values())
    p = leg([(ZA, "", "pętla"), (PO, "", "sąsiednia pętla"), (ZA, "2 .8", "przewody główne 26 × 3")])
    p += tab(["Pętla", "Pom.", "Rozstaw mm", "Pole m²", "Długość m", "Chłodzenie"], w, "g")
    p += f"<p><b>Razem: {m.obwody()} obwodów, ok. {L:.0f} m rury 16 × 2, {A:.0f} m² pól.</b> Długość z dojściami.</p>"
    p += ("<ul><li>Rury na całej posadzce, także pod meblami" + ("." if kond else ". Przy oknach do podłogi gęściej.") + "</li><li>Rury nie krzyżują się w rzucie.</li>"
          + ("<li>Garaż tylko temperowany, 8–12 °C.</li><li>1.13 i 1.14 bez pętli.</li><li>CO01 jest w garażu pod oknem, CO02 w pralni.</li>" if not kond else "<li>CO03 na strychu technicznym 2.07.</li><li>Przewody z kotłowni idą pionem S1 przez strop.</li>")
          + "<li>Bez grzejników i bez ogrzewania ściennego.</li></ul>")
    return strona(nr, f"Ogrzewanie podłogowe, {'poddasze' if kond else 'parter'}", r, p), dict(L=L, A=A, n=m.obwody())


CHL = {k: v.get("chlodz") for k, v in C.Y("ogrzewanie_co.yaml")["ogrzewanie"].items()}


def tak(k, s):
    return CHL[k] if k in CHL else not {"2.03", "2.07"} & set(s["pom"])


# ------------------------------------------------------------ woda i kanalizacja
def wodkan(kond, nr):
    r = rzut(kond, False)
    kol = {"S-KAN": KA, "S-WOD-ZW": ZW, "S-WOD-CWU": CW, "S-WOD-CYR": CY}
    if not kond:
        for q in C.trasy()["rury"]:
            r.lin(q["pkt"], kol[q["w"]], {"Ø160": 1.1, "Ø110": .8}.get(q["dn"], .5) if q["w"] == "S-KAN" else .3, "" if q["w"] != "S-WOD-CYR" else "1.4 .7")
        pkt = [(k, *v["xy"]) for k, v in SAN.items()]
        U = PD.BUD["instalacje"]["urzadzenia"]
        for n, o in (("WODA", "wodomierz"), ("ZM", "zmiękczacz")):
            b = box(*(U[n]["box"][:2] + U[n]["box"][3:5]))
            r.pole(b, "#ffd76a", "#333", .3)
            r.txt(*b.centroid.coords[0], o, 1.8, "#000", True)
        x, y, _, d, _ = U["ZAS"]["walec"]
        r.pole(Point(x, y).buffer(d / 2), "#ffd76a", "#333", .3)
        r.txt(x, y, "CWU 400 l", 1.8, "#000", True)
        opis = [(k, v["pom"], {"Z1": "zlewozmywak, filtr", "ZM1": "zmywarka", "RB1": "stacja robota", "PR1": "pralka, skropliny suszarki", "WP1": "wpust suchy", "U1A": "umywalka", "U1B": "umywalka", "WC1": "WC, stelaż",
                                "BD1": "bidetta podtynkowa", "N1": "natrysk", "WC2": "WC, stelaż", "U2": "umywalka", "WP2": "wpust suchy", "ZS1": "zawór serwisowy, wyjście na ogród", "ZG2": "zlew gospodarczy", "ZG-BR": "kran przy bramie"}[k],
                 f"DN{v['dn']}" if v["dn"] else "–", ", ".join(t for t, b in (("ZW", v["zw"]), ("CWU", v["cw"]), ("cyrk.", v["cyrk"])) if b) or "–") for k, v in SAN.items()]
    else:
        for n, v in POD["woda"].items():
            for c, d in ((ZW, 0), (CW, 60), (CY, 120)):
                if n != "magistrala" and c == CY or n == "WC3" and c == CW:
                    continue
                r.lin(LineString([(x, -s) for x, s in v]).offset_curve(d, join_style=2).coords, c, .3, "1.4 .7" if c == CY else "")
        for q in C.Y("poddasze.yaml")["odpływy"].values():
            r.lin(q, KA, .6)
        pkt = [("U3", 8060, -6300), ("WC3", 9110, -4540), ("W1", 11245, -4560), ("N2", 11640, -7780), ("WP3", 9990, -6700)]
        opis = [("U3", "2.03", "umywalka 80 cm", "DN75", "ZW, CWU"), ("WC3", "2.03", "WC, stelaż", "DN110", "ZW"), ("W1", "2.03", "wanna narożna", "DN50", "ZW, CWU"),
                ("N2", "2.03", "natrysk", "DN50", "ZW, CWU"), ("WP3", "2.03", "wpust suchy przy saunie", "DN50", "–")]
    for k, x, y in pkt:
        r.kolo(x, y, .9, "#000", "#fff")
        r.txt(x, y + 260, k, 2.0, "#000", True)
    r.kolo(11900, -5000, 1.2, KA, KA)
    r.txt(11900, -4350, "pion KS1", 2.1, KA, True)
    s1 = PD.BUD["instalacje"]["piony"]["S1"]["obudowa"]
    r.pole(box(*s1), "none", "#000", .3)
    r.txt(*box(*s1).centroid.coords[0], "pion S1", 2.1, "#000", True)
    for q, g in r.pokoje.items():
        c = g.representative_point()
        r.txt(c.x, c.y, [q, NAZWY[q]] if g.area > 5e6 else [q], 2.0, "#444", True)
    p = leg([(ZW, "", "woda zimna"), (CW, "", "ciepła woda"), (CY, "1.4 .7", "cyrkulacja"), (KA, "", "kanalizacja")])
    p += tab(["Punkt", "Pom.", "Co", "Odpływ", "Woda"], opis, "g")
    p += "<ul>" + ("<li>Kanalizacja parteru pod płytą, spadek co najmniej 2 %.</li><li>Ścieki wychodzą na północ do zbiornika szczelnego 10 m³.</li><li>Woda w izolacji podłogi, w otulinie.</li><li>Krany ogrodowe sprzed zmiękczacza.</li><li>Kotłownia 1.14 nie ma drzwi na ogród. Wejście tylko z garażu.</li><li>Zawór odcinający z napędem przy wodomierzu, zamykany przez alarm.</li>" if not kond else
                   "<li>Woda i cyrkulacja z kotłowni pionem S1.</li><li>Jedna łazienka na poddaszu.</li><li>Kanalizacja do pionu KS1, wywiewka na dachu.</li><li>Sauna sucha, bez wody.</li>") + "</ul>"
    return strona(nr, f"Woda i kanalizacja, {'poddasze' if kond else 'parter'}", r, p), dict(n=len(opis))


# ------------------------------------------------------------ wentylacja
def went(kond, nr):
    r = rzut(kond, False)
    K = PD.BUD["instalacje"]["kanaly"]
    U = PD.BUD["instalacje"]["urzadzenia"]
    zaw = [(k, x, y, q) for k, (x, y, _, q, _) in rekuperacja_ifc.zawory().items() if k[2] == "12"[kond]]
    for _, x, y, _ in zaw:                                      # podpisy nie mogą zasłonić zaworów
        r.zaj.append(Point(r.p(x, y)).buffer(1.4))
    if kond:
        r.zaj.append(Point(r.p(*K["WYRZ"]["pkt"][-1][:2])).buffer(1.5))
    if not kond:
        for k, L in C.kanaly().items():
            for g in L:
                r.lin(g.coords, NA if k[0] == "N" else WY, .5)
        for k, L in C.trasy()["pod_stropem"].items():
            r.lin(L, WY, .9)
    else:
        for k, v in K.items():
            if k != "KOMINEK":
                c = SO if k == "CZERP" else "#777" if k in ("WYRZ", "TL-EHA") else NA if k.startswith(("NAW", "R-N", "N-", "SUP", "TL-S2", "TL-M")) else WY
                r.lin(v["pkt"], c, .45 if v["d"] < 100 else 1.0)
        for n, o in (("AHU", "rekuperator"), ("NG", "skrzynka nawiewu")):
            b = box(*(U[n]["box"][:2] + U[n]["box"][3:5]))
            r.pole(b, "#ffd76a", "#333", .3)
            r.txt(*b.centroid.coords[0], o, 2.1, "#000", True)
        x, y = K["WYRZ"]["pkt"][-1][:2]
        r.kolo(x, y, 1.2, "#333")
        r.txt(x, y, "wyrzutnia, dach", 1.9, "#333", True)
        r.txt(K["CZERP"]["pkt"][0][0], K["CZERP"]["pkt"][0][1] - 300, "czerpnia", 1.9, SO, True)
    for n in ("E1", "E2", "M04", "M07", "S2"):                  # rozdzielacze w podłodze strychu, na obu rzutach
        b = box(*(U[n]["box"][:2] + U[n]["box"][3:5]))
        r.pole(b, "#ffd76a", "#333", .3)
        r.txt(*b.centroid.coords[0], n, 1.9, "#000", True)
    for k, x, y, q in zaw:
        r.kolo(x, y, 1.1, NA if k[0] == "N" else WY)
        r.txt(x, y - 330, f"{k}  {q}", 2.0, NA if k[0] == "N" else WY, True)
    for q, g in r.pokoje.items():
        c = g.representative_point()
        r.txt(c.x, c.y, [q, NAZWY[q]] if g.area > 5e6 else [q], 2.0, "#444", True)
    p = leg([(NA, "", "nawiew"), (WY, "", "wywiew"), (NA, "o", "zawór, m³/h")] + ([(SO, "", "czerpnia"), ("#777", "", "wyrzut")] if kond else []))
    p += tab(["Zawór", "Pomieszczenie", "m³/h"], [(k, NAZWY[k[2:6]] + (", sauna" if k.endswith("S") else ""), q) for k, _, _, q in zaw], "g")
    n, w = sum(z[3] for z in zaw if z[0][0] == "N"), sum(z[3] for z in zaw if z[0][0] == "W")
    p += f"<p><b>Nawiew {n} m³/h, wywiew {w} m³/h na tej kondygnacji.</b> Cały dom 505/505 m³/h.</p>"
    p += "<ul>" + ("<li>Kanały płaskie 51 × 138 leżą na stropie, w izolacji podłogi poddasza, w jednej warstwie i bez krzyżowania.</li><li>Najwyżej 30 m³/h na kanał w 1.04 i 1.07, 45 m³/h w pozostałych.</li><li>Żółte pola: rozdzielacze w podłodze strychu. E1 i E2 wywiew, M04 gabinet, M07 sypialnia, S2 salon i jadalnia.</li><li>Zawór W-1.14 jest w ścianie kotłowni, rura Ø100 pod sufitem spiżarni.</li><li>Zawory przez strop. <b>Otwory przed betonowaniem.</b></li><li>Bez sufitów podwieszanych.</li><li>Okap kuchenny jest pochłaniaczem, bez kanału i otworu.</li><li>Garaż ma wentylację grawitacyjną.</li>" if not kond else
                   "<li>Centrala 600 m³/h, model referencyjny Zehnder ComfoAir Q600 ERV.</li><li>Kanały nad sufitem, po ciepłej stronie izolacji. Nie w skosach.</li><li>Centrala, tłumiki i piony za jedną ścianą-szafą na strychu 2.07.</li><li>Rozdzielacze parteru w podłodze strychu: E2, M04, M07 i S2 pod klapami 30 × 30 cm, E1 w ścianie-szafie.</li><li>Jedna wyrzutnia, na połaci północnej.</li><li>Dostęp do filtrów i wymiennika musi zostać.</li>") + "</ul>"
    assert (n, w) == ((205, 135) if kond else (300, 370)), (n, w)
    return strona(nr, f"Rekuperacja, {'poddasze' if kond else 'parter'}", r, p), dict(z=len(zaw))


# ------------------------------------------------------------ teren
def teren(nr):
    r = Rzut(-8500, 9500, 200, 172, 214)
    WK, DZ = TER["wod_kan"]["punkty"], TER["dolne_zrodlo_pc"]
    r.lin(src.SITE["PLOT"], "#c22", .5, "4 1 1 1", True)
    dom = src.obrys_domu()[0]
    r.pole(dom, "#e4e4e4", "#444", .4)
    r.txt(9500, -8000, ["DOM", "±0,00 = 154,00 m n.p.m."], 2.8, "#333", True)
    kol, prz = DZ["kolektor_w_gruncie"]["xy"], DZ["przejscie_do_domu"]["xy"]
    r.lin([kol, prz], SO, .8)
    for k, v in DZ["sondy"].items():
        r.lin([kol, v["xy"]], SO, .8)
        r.kolo(*v["xy"], 1.8, SO, "#dff3ee", .6)
        r.txt(v["xy"][0], v["xy"][1] - 1300, [k, "100 m"], 2.4, SO, True)
    ks, sz, zd = WK["KS-ZB"]["xy"], WK["SZAMBO"]["xy"], WK["ZD"]["xy"]
    r.lin([ks, (11900, -2700), (14000, -600), (14000, 3600), (17200, 3600)], KA, .9)
    r.pole(box(sz[0] - 1600, sz[1] - 1400, sz[0] + 1600, sz[1] + 1400), "#f2e4cf", KA, .6)
    r.txt(sz[0], sz[1] - 2300, ["zbiornik szczelny", "10 m³"], 2.2, KA, True)
    r.pole(Point(zd).buffer(1100), "#f3f3f3", "#888", .4, "1.5 .8")
    r.txt(zd[0] + 600, zd[1] + 1900, ["zbiornik deszczówki", "poza zakresem"], 2.0, "#777")
    rz = WK["RZ"]["xy"]
    st = WK["ST"]["xy"]
    r.kolo(*st, 1.4, "#888", "#f3f3f3", .4)
    r.txt(st[0], st[1] - 1200, ["studnia ogrodowa", "poza zakresem"], 2.0, "#777")
    r.pole(src_rz(), "#f3f3f3", "#888", .4, "1.5 .8")
    r.txt(rz[0], rz[1], ["rozsączanie", "poza zakresem"], 2.0, "#777")
    for t in ([(400, -9900), (400, -10120), (-800, -10120), (-800, -13610), (100, -13610)],):
        r.lin(t, ZW, .5)
    for k in ("ZO2",):
        r.kolo(*WK[k]["xy"], 1.1, ZW, "#fff", .6)
        r.txt(WK[k]["xy"][0], WK[k]["xy"][1] + 900, f"kran {k}", 2.2, ZW, True)
    for ac in (k["box"] for k in TER["klimatyzacja"].values()):      # P-322: trzy jednostki
        r.pole(box(*ac), "#ddd", "#333", .3)
    r.txt(ac[2] + 1500, ac[1] - 700, "klimatyzacja", 2.0, "#333")
    r.txt(8000, 8300, "ULICA, WJAZD", 2.6, "#333", True)
    p = leg([(SO, "", "solanka, sondy"), (KA, "", "kanalizacja sanitarna"), (ZW, "", "woda do kranów ogrodowych"), ("#888", "1.5 .8", "poza zakresem"), ("#c22", "4 1 1 1", "granica działki")])
    p += tab(["Element", "Założenie"], [
        ("Dolne źródło", "3 sondy pionowe po 100 m, odstęp 8 m. Rowy ok. 30 m. Kolektor w pom. 1.14, bez studzienki w ogrodzie"),
        ("Woda gruntowa", "1,0–1,4 m pod terenem. Zbiornik na ścieki sprawdzić na wypór"),
        ("Ścieki", "zbiornik szczelny 10 m³, sonda poziomu, rezerwa pod przyszłą sieć. Wykonanie: opcja"),
        ("Krany ogrodowe", "za podlicznikiem w kotłowni: ZO2 przy grillu i kran w garażu, oba ze spustem na zimę"),
        ("Klimatyzacja", "opcja: trzy osobne zestawy, jednostki zewnętrzne na płycie w opasce przy ścianie wschodniej"),
        ("Przyłącze wody", "PE32, osobne opracowanie")])
    p += "<ul><li>Położenie sond zmieniono względem projektu architekta. Potwierdza je projektant i wiertnik.</li><li>Trasy solanki, wody i kanalizacji pokazano schematycznie.</li><li>Zbiornik deszczówki, studnię ogrodową i rozsączanie pokazano tylko po to, żeby zachować odstęp od sond.</li></ul>"
    return strona(nr, "Teren: sondy i ścieki", r, p, "1:200")


# ------------------------------------------------------------ schemat
def schemat(nr):
    b = ['<defs><marker id="s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#333"/></marker></defs>']

    def bx(x, y, w, h, t, l=(), f="#fff"):
        b.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.5" fill="{f}" stroke="#333" stroke-width=".4"/><text x="{x+w/2}" y="{y+h/2-len(l)*1.9+1.2}" font-size="3.6" font-weight="bold" text-anchor="middle">{t}</text>')
        for i, q in enumerate(l):
            b.append(f'<text x="{x+w/2}" y="{y+h/2-len(l)*1.9+5.4+i*3.9}" font-size="2.9" text-anchor="middle">{q}</text>')

    def st(pts, k, t="", xy=None):
        b.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{k}" stroke-width=".9" marker-end="url(#s)"/>')
        if t:
            b.append(f'<text x="{xy[0]}" y="{xy[1]}" font-size="2.8" fill="{k}">{t}</text>')
    N = lambda y, t: b.append(f'<text x="5" y="{y}" font-size="4.2" font-weight="bold">{t}</text>')
    N(8, "Ogrzewanie, ciepła woda i chłodzenie")
    bx(5, 32, 48, 26, "Dolne źródło", ["3 sondy × 100 m", "glikol, kolektor w 1.14"], "#dff3ee")
    bx(82, 28, 56, 34, "Pompa ciepła", ["gruntowa, klasa 12 kW", "modulowana, 3 × 400 V", "ref. NIBE S1156-13"], "#ffe9ad")
    bx(82, 78, 56, 22, "Chłodzenie pasywne", ["moduł z wymiennikiem", "ref. NIBE PCM S40"], "#e3ecfb")
    bx(174, 12, 56, 26, "Zasobnik CWU 400 l", ["wężownica co najmniej 4 m²", "INOX, mieszacz, cyrkulacja"], "#fbe3e0")
    bx(174, 52, 56, 26, "Bufor", ["szeregowy, 60 l", "wielkość i miejsce do sprawdzenia"], "#fff")
    bx(256, 52, 46, 26, "Pompa obiegowa P1", ["ok. 1,5 m³/h", "separator, filtr"], "#fff")
    for i, (n, o) in enumerate((("CO01, garaż", f"{OBW['CO01']} obwodów"), ("CO02, pralnia", f"{OBW['CO02']} obwodów"), ("CO03, strych", f"{OBW['CO03']} obwodów"))):
        bx(330, 28 + i * 26, 54, 20, n, [o], "#ffd76a")
        st([(302, 65), (316, 65), (316, 38 + i * 26), (330, 38 + i * 26)], ZA)
    st([(53, 45), (82, 45)], SO)
    st([(29, 58), (29, 89), (82, 89)], SO, "chłód z gruntu latem", (32, 87))
    st([(138, 38), (156, 38), (156, 25), (174, 25)], ZA, "priorytet CWU", (140, 22))
    st([(138, 54), (156, 54), (156, 65), (174, 65)], ZA)
    st([(138, 89), (160, 89), (160, 71), (174, 71)], PO, "tylko pokoje, bez łazienek", (141, 96))
    st([(230, 65), (256, 65)], ZA)
    N(126, "Woda")
    x = 5
    for i, (t, l, f) in enumerate((("Przyłącze", ["PE32, osobny projekt"], "#fff"), ("Wodomierz", ["zawór antyskażeniowy", "zawór z napędem (alarm)"], "#dbe9fb"), ("Filtr, reduktor", ["ciśnienie do sprawdzenia"], "#dbe9fb"), ("Zmiękczacz", ["obejście, po badaniu wody"], "#dbe9fb"), ("Zimna woda w domu", ["CWU 400 l, punkty poboru"], "#dbe9fb"))):
        bx(x, 133, 58, 22, t, l, f)
        if i:
            st([(x - 22, 144), (x, 144)], ZW)
        x += 80
    bx(165, 166, 58, 18, "Ogród", ["podlicznik, kran ZO2", "i kran w garażu"], "#e6f3dd")
    st([(194, 155), (194, 166)], ZW, "przed zmiękczaczem", (197, 162))
    N(200, "Rekuperacja")
    x = 5
    for i, (t, l) in enumerate((("Czerpnia", ["ściana zachodnia"]), ("Centrala 600 m³/h", ["wymiennik entalpiczny", "nagrzewnica wstępna"]), ("Rozdzielacze i tłumiki", ["5 w podłodze strychu", "skrzynka nad holem"]), ("Pokoje", ["nawiew 505 m³/h"]), ("Kuchnia, łazienki", ["wywiew 505 m³/h", "wyrzutnia na dachu"]))):
        bx(x, 206, 58, 22, t, l, "#eef0f3")
        if i:
            st([(x - 22, 217), (x, 217)], NA if i < 4 else WY)
        x += 80
    s = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 396 238" style="width:396mm;height:238mm" font-family="Arial">{"".join(b)}</svg>'
    return (f'<section><header><b>{nr}</b> Schemat kotłowni 1.14, wody i rekuperacji<i>bez skali</i></header><div class="rz">{s}</div>'
            '<footer>Bagnówka, dz. 21/27, Białystok. <b>Schemat poglądowy do oferty.</b> Armatura, zabezpieczenia i średnice do projektu wykonawczego. Modele są referencyjne, równoważne dopuszczone. Stan 29.12.2026.</footer></section>')


OBW = {}
CSS = """
@page { size: 420mm 297mm; margin: 0; } * { box-sizing:border-box; }
body { margin:0; font:9.6pt/1.35 Arial; color:#1a1a1a; }
section { position:relative; width:420mm; height:296.5mm; padding:10mm 12mm; break-after:page; overflow:hidden; }
section:last-child { break-after:auto; }
header { font-size:16pt; border-bottom:.5mm solid #333; padding-bottom:2mm; } header i { float:right; font-size:9pt; margin-top:2mm; }
.rz { position:absolute; left:12mm; top:25mm; } aside { position:absolute; left:219mm; top:27mm; width:189mm; }
footer { position:absolute; left:12mm; bottom:7mm; right:12mm; font-size:8.5pt; border-top:.2mm solid #888; padding-top:1.5mm; }
table { border-collapse:collapse; width:100%; margin:3mm 0; } th,td { border:.2mm solid #aaa; padding:1mm 1.8mm; text-align:left; vertical-align:top; } th { background:#e9ecef; }
.leg span { display:inline-block; margin:0 6mm 1.5mm 0; } .leg svg { vertical-align:middle; margin-right:1.5mm; } ul { padding-left:5mm; } li { margin:1mm 0; }
"""


def html():
    """(HTML całego zeszytu, liczby do opisu)."""
    a, qa = grzanie(0, "P-2")
    b, qb = grzanie(1, "P-3")
    OBW.update({k: sum(n.startswith(k) for n in PD.petle()) for k in ("CO01", "CO02")}, CO03=qb["n"])
    w0, w1 = went(0, "P-6"), went(1, "P-7")
    str_ = [teren("P-1"), a, b, wodkan(0, "P-4")[0], wodkan(1, "P-5")[0], w0[0], w1[0], schemat("P-8")]
    assert sum(OBW.values()) == qa["n"] + qb["n"], OBW
    q = dict(L=qa["L"] + qb["L"], A=qa["A"] + qb["A"], n=qa["n"] + qb["n"], z=w0[1]["z"] + w1[1]["z"], **OBW)
    return f'<!doctype html><html lang="pl"><meta charset="utf-8"><title>Rysunki poglądowe</title><style>{CSS}</style><body>{"".join(str_)}</body></html>', q
