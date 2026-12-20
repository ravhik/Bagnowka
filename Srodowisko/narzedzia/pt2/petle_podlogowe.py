# -*- coding: utf-8 -*-
"""Pętle ogrzewania podłogowego — wspólny moduł dla wszystkich pomieszczeń (zasady inwestora z 2026-12-20, skill instalacje-sanitarne).

Zasady:
  P-01  rury NIE omijają mebli ani zabudów — pętla obejmuje całą posadzkę pomieszczenia;
  P-02  przy oknach i drzwiach tarasowych do podłogi jest strefa brzegowa z rurami zagęszczonymi (co najmniej 2 × gęściej niż w polu, gdy
        pozwala na to rozstaw: 100 → 50, 150 → 75, 200 → 100), na całej szerokości okna, pas co najmniej 0,40 m; zasilanie dochodzi tam pierwsze.

Ślimak dwunitkowy w prostokącie: zasilanie i powrót na przemian, promień gięcia 5 × d, dowolny rozstaw przy każdym boku (strefa brzegowa).
Układ lokalny: start w lewym dolnym narożu w górę, obieg zgodny z ruchem wskazówek zegara; inne położenie wejścia — parametr `mapa`.
Wszystkie wymiary w mm. Moduł niczego nie zapisuje. Sprawdzenie zasad: kontrola_zasad(); okna do podłogi z modelu domu: okna_do_podlogi()."""
import math
from pathlib import Path

import yaml
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[3]
R_GIECIA = 80                                          # PE-Xa 16×2: 5 × d


def odleglosci(T, strefa=None):
    """Funkcja odsunięcia j-tej rury od boku. strefa = (rozstaw zagęszczony, liczba rur) albo None."""
    if not strefa:
        return lambda j: T * j
    tb, nb = strefa
    return lambda j: tb * j if j < nb else tb * (nb - 1) + T * (j - nb + 1)


def zaokraglij(pts, R=R_GIECIA, n=6):
    """Łamana prostokątna z łukami R w narożach (mniejszy promień, gdy odcinek jest krótki — wykrywa to min_promien)."""
    out = [pts[0]]
    for a, b, c in zip(pts[:-2], pts[1:-1], pts[2:]):
        d1, d2 = math.dist(a, b), math.dist(b, c)
        r = min(R, d1 / 2, d2 / 2)
        u, v = ((a[0] - b[0]) / d1, (a[1] - b[1]) / d1), ((c[0] - b[0]) / d2, (c[1] - b[1]) / d2)
        p, q = (b[0] + u[0] * r, b[1] + u[1] * r), (b[0] + v[0] * r, b[1] + v[1] * r)
        s = (p[0] + v[0] * r, p[1] + v[1] * r)
        a0, a1 = math.atan2(p[1] - s[1], p[0] - s[0]), math.atan2(q[1] - s[1], q[0] - s[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(s[0] + r * math.cos(a0 + da * i / n), s[1] + r * math.sin(a0 + da * i / n)) for i in range(n + 1)]
    return out + [pts[-1]]


def min_promien(pts, R=R_GIECIA):
    """Najmniejszy promień możliwy na łamanej: pół długości odcinka między dwoma skrętami (w dowolną stronę)."""
    r = R
    for a, b, c, d in zip(pts[:-3], pts[1:-2], pts[2:-1], pts[3:]):
        r = min(r, math.dist(b, c) / 2)
    return r


def slimak(x0, y0, x1, y1, T, wej_zas, wej_pow, strefy=None, mapa=lambda p: p, R=R_GIECIA):
    """Ślimak w prostokącie osi rur skrajnych (x0, y0, x1, y1).
    wej_zas, wej_pow — łamane od progu do rury j = 0 i j = 1; ostatni punkt musi mieć x lewego ramienia tej rury (x0 i x0 + T).
    strefy — {'N' | 'E' | 'S': (rozstaw, liczba rur)} dla boków z oknami do podłogi. mapa — przekształcenie punktu do układu budynku.
    Zwraca słownik: zas, pow, zawrot (łamane z łukami), R_min, n (liczba rur), strefy (prostokąty pasów zagęszczonych), obrys."""
    strefy = strefy or {}
    if "W" in strefy:
        raise ValueError("bok W jest bokiem wejścia — obróć układ parametrem mapa")
    w, n_, e, s = odleglosci(T), odleglosci(T, strefy.get("N")), odleglosci(T, strefy.get("E")), odleglosci(T, strefy.get("S"))
    L, G, P, D = (lambda j: x0 + w(j)), (lambda j: y1 - n_(j)), (lambda j: x1 - e(j)), (lambda j: y0 + s(j))
    n = 2
    while P(n + 1) - L(n + 1) >= 150 and G(n + 1) - D(n + 1) >= 150:
        n += 2
    pion = G(n - 1) - D(n - 1) >= P(n - 1) - L(n - 1)                    # środek wyższy niż szerszy: koniec na prawym ramieniu
    if pion:
        yk = D(max(n - 3, 0)) + T + R
        kon = [(P(n - 2), yk), (P(n - 1), yk)]
    else:
        xk = L(n - 1) + T + R
        kon = [(xk, D(n - 2)), (xk, D(n - 1))]

    def rura(j0, wej):
        pts = list(wej)
        for j in range(j0, n, 2):
            pts += [(L(j), G(j)), (P(j), G(j))]
            if j + 2 < n:
                pts += [(P(j), D(j)), (L(j + 2), D(j))]
        if not pion:
            pts.append((P(n - 2 + j0), D(n - 2 + j0)))
        return pts + [kon[j0]]
    z, p = rura(0, wej_zas), rura(1, wej_pow)
    # zawrót: powrót odsunięty o 2R − T na odcinku 250 mm i łuk 180° o promieniu R
    (ax, ay), (bx, by) = kon
    cx, cy = (ax + bx) / 2, (ay + by) / 2
    u = (0, -1) if pion else (-1, 0)
    m = (-u[1], u[0])                                                    # strona zasilania
    g = math.dist(*kon) / 2
    q = lambda a, b: (cx + u[0] * a + m[0] * b, cy + u[1] * a + m[1] * b)
    zw = [q(R * math.sin(math.pi * i / 12), g - R + R * math.cos(math.pi * i / 12)) for i in range(13)] + [q(-250, -g)]
    rm = min(min_promien(z, R), min_promien(p, R))
    p = p[:-1] + [zw[-1]]
    pasy = {}
    for b, (tb, nb) in strefy.items():
        gl = tb * (nb - 1) + (tb + T) / 2
        pasy[b] = {"N": (x0 - T / 2, y1 - gl, x1 + T / 2, y1 + tb / 2), "E": (x1 - gl, y0 - T / 2, x1 + tb / 2, y1 + T / 2), "S": (x0 - T / 2, y0 - tb / 2, x1 + T / 2, y0 + gl)}[b]
    M = lambda l: [mapa(t) for t in l]

    def pr(b):
        (a0, b0), (a1, b1) = mapa(b[:2]), mapa(b[2:])
        return (min(a0, a1), min(b0, b1), max(a0, a1), max(b0, b1))
    return dict(zas=M(zaokraglij(z, R)), pow=M(zaokraglij(p, R)), zawrot=M(zw), R_min=rm, n=n, strefy={k: pr(v) for k, v in pasy.items()},
                obrys=pr((x0 - T / 2, y0 - T / 2, x1 + T / 2, y1 + T / 2)))


def dl(pts):
    return sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])) / 1000


def okna_do_podlogi(pom, prog=150):
    """Przeszklenia zewnętrzne pomieszczenia z dolną krawędzią ≤ prog nad posadzką kondygnacji, z modelu domu (budynek.yaml,
    architektura.yaml): okna, przeszklenia HS / FIX, drzwi tarasowe, drzwi wejściowe z doświetlem.
    [(id, bok, od, do, linia)] — bok N/E/S/W, zakres wzdłuż ściany i położenie osi ściany."""
    SZKLO = ("okno", "przeszklenie", "drzwi_tarasowe")
    out = []
    for f in (ROOT / "01_Baza_Domu" / "budynek.yaml", ROOT / "Srodowisko" / "dane" / "architektura.yaml"):
        for k, o in (yaml.safe_load(f.read_text(encoding="utf-8")).get("otwory") or {}).items():
            if not isinstance(o, dict) or str(o.get("pom")) != pom or not o.get("rect"):
                continue
            if o.get("typ") not in SZKLO and "doświetle" not in str(o.get("podtyp", "")):
                continue
            if (o.get("z") or [0])[0] - (3230 if o.get("kond") == 1 else 0) > prog or o.get("strona") not in ("N", "E", "S", "W"):
                continue
            x0, y0, x1, y1 = o["rect"]
            out.append((k, o["strona"], *((x0, x1, (y0 + y1) / 2) if o["strona"] in "NS" else (y0, y1, (x0 + x1) / 2))))
    return out


def rozstaw_przy_oknie(rury, okno, lico, glebokosc=400):
    """Rozstaw i liczba rur w pasie przed oknem — najgorszy z przekrojów prostopadłych do okna (5, 50 i 95 % szerokości).
    Przekroje skrajne wykrywają pętlę kończącą się na krawędzi okna: rury zawracają tam w głąb pokoju i zagęszczenie zanika."""
    _, bok, a, b, _ = okno
    g = unary_union([LineString(r) for r in rury])
    roz, ile = [], []
    for t in (.05, .5, .95):
        s = a + (b - a) * t
        p, q = {"N": ((s, lico), (s, lico - glebokosc)), "S": ((s, lico), (s, lico + glebokosc)), "E": ((lico, s), (lico - glebokosc, s)), "W": ((lico, s), (lico + glebokosc, s))}[bok]
        x = LineString([p, q]).intersection(g)
        pkt = [v for v in (x.geoms if hasattr(x, "geoms") else [x]) if v.geom_type == "Point"]
        d = sorted(Point(p).distance(v) for v in pkt)
        ile.append(len(d))
        roz.append((d[-1] - d[0]) / (len(d) - 1) if len(d) >= 2 else 9999)
    return max(roz), min(ile)


def pokrycie(rury, prostokat, T):
    """Udział powierzchni prostokąta (mebla) leżący nie dalej niż T od osi rury."""
    g = unary_union([LineString(r) for r in rury]).buffer(T)
    b = box(*prostokat)
    return g.intersection(b).area / b.area


def kontrola_zasad(rury, T, meble, okna, min_pokrycie=.70, min_rur=5):
    """Zasady P-01 i P-02 dla pomieszczenia. rury — wszystkie łamane; meble — {nazwa: prostokąt}; okna — [(okno, lico ściany)].
    Zwraca [(reguła, opis, wartość, wynik)]."""
    out = []
    for n, b in meble.items():
        p = pokrycie(rury, b, T)
        out.append(("P-01", f"rury także pod: {n} (pokrycie ≥ {min_pokrycie:.0%})".replace("%", " %"), f"{p:.0%}".replace("%", " %"), p >= min_pokrycie))
    for o, lico in okna:
        r, k = rozstaw_przy_oknie(rury, o, lico)
        out.append(("P-02", f"okno do podłogi {o[0]}: w pasie 0,4 m na całej szerokości ≥ {min_rur} rur co ≤ {T / 2:.0f} mm", f"≥ {k} rur, {r:.0f} mm", r <= T / 2 * 1.15 and k >= min_rur))
    return out
