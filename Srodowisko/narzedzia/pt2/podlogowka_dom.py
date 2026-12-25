# -*- coding: utf-8 -*-
"""Podłogówka całej kondygnacji w jednym modelu: pętle w jastrychu, dojścia w EPS, kontrola kolizji między pokojami.

Dane: 01_Baza_Domu/instalacje/podlogowka_{parter,poddasze}.yaml. Parter: import wprost; poddasze: model(1). Geometria pętli: petla_obrys.petla (P-01, P-02); 1.04 bierze zatwierdzone ślimaki z gab_instalacje.
Dojścia: pary 16×2 (osie co 40) po siatce 100 mm w warstwie EPS, bez krzyżowania; ściany nośne tylko w otworach, działowe w podanych tulejach.
Uruchomienie bez argumentów: wypisuje pętle i kontrole. Moduł nie zapisuje niczego w bazie."""
import hashlib
import heapq
import importlib.util
import itertools
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

sys.dont_write_bytecode = True
import yaml
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union
from shapely.prepared import prep

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
for p in (ROOT / "00_Wejscie" / "Projekt sanitarny" / "_generator", TU.parent, TU):
    sys.path.insert(0, str(p))
import petla_obrys as PO  # noqa: E402
import petle_podlogowe as PP  # noqa: E402
import podlogowka as PW  # noqa: E402  — PW IS, tylko odczyt
from bagnowka.budynek import Budynek  # noqa: E402
from bagnowka.model import Model  # noqa: E402

KOND = globals().get("_KOND", 0)
D = yaml.safe_load((ROOT / f"01_Baza_Domu/instalacje/podlogowka_{('parter', 'poddasze')[KOND]}.yaml").read_text("utf8"))
BUD = yaml.safe_load((ROOT / "01_Baza_Domu/budynek.yaml").read_text("utf8"))
OZC = json.loads((ROOT / "00_Wejscie/Projekt sanitarny/_generator/ozc.json").read_text("utf8"))
SIATKA, POL = 100, 20                                  # siatka par dojść; połowa rozstawu rur w parze
X0 = 20                                                # przesunięcie siatki x (lepsze wykorzystanie światła D-1.03 i D-1.04)
R = PP.R_GIECIA
OTULINA = 25                                           # średnica rury 16 w osłonie
TV = PW.TV
PODEJSCIE = 0.8                                        # m na rurę: z posadzki do belki rozdzielacza


def model(kond):
    """Ten sam moduł dla innej kondygnacji: 0 — parter, 1 — poddasze."""
    if kond == KOND:
        return sys.modules[__name__]
    n = f"podlogowka_dom_{kond}"
    if n not in sys.modules:
        spec = importlib.util.spec_from_file_location(n, __file__)
        m = importlib.util.module_from_spec(spec)
        m._KOND = kond
        sys.modules[n] = m
        spec.loader.exec_module(m)
    return sys.modules[n]


@lru_cache(None)
def bud():
    return Budynek(Model(wariant="F"))


def pomieszczenia():
    return {k: g for k, g in bud().pomieszczenia.items() if k.startswith(f"{KOND + 1}.")}


def przejscia(margines=0):
    return unary_union([box(*v[:4]).buffer(margines, join_style=2) for v in D["przejscia"]])


# ============================================================ pętle w jastrychu
def pole(d):
    P = pomieszczenia()
    g = unary_union([unary_union([P[k].buffer(1, join_style=2) for k in d["pom"]]).buffer(-25, join_style=2)] + [box(*b) for b in d.get("laczniki", [])])
    if d.get("zakres"):
        g = g.intersection(box(*d["zakres"]))
    for b in d.get("wyl", []):
        g = g.difference(box(*b))
    return g.buffer(.5, join_style=2)


def lico(pom, o):
    x0, y0, x1, y1 = pomieszczenia()[pom].bounds
    return {"N": y1, "S": y0, "E": x1, "W": x0}[o[1]]


def pas_okna(o, l, gl=400):
    _, b, a, c, _ = o
    return {"N": box(a, l - gl, c, l), "S": box(a, l, c, l + gl), "E": box(l - gl, a, l, c), "W": box(l, a, l + gl, c)}[b]


@lru_cache(None)
def petle():
    out = {}
    for k, d in D["petle"].items():
        p = pole(d)
        okna = [(o, lico(q, o)) for q in d["pom"] for o in PP.okna_do_podlogi(q)]
        okna = [(o, l) for o, l in okna if pas_okna(o, l).intersects(p)]
        gr = unary_union([LineString([g[:2], g[2:]]) for g in d["granice"]]) if d.get("granice") else None
        s, bl = None, None
        for f in (1, .95, 1.06, .9, 1.12, .85):             # drobna korekta rozstawu, gdy środek ślimaka wychodzi za ciasny
            try:
                n = PO.petla(p, d["wx"], d["wy"], d["T"] * f, d["wej"], d["bok"], okna=tuple(pas_okna(o, l) for o, l in okna), przeszkody=przejscia(40), granice=gr)
            except ValueError as e:
                bl = e
                continue
            if s is None or n["ocena"] < s["ocena"] - 20:
                s = n
            if s["R_min"] >= 79.5 and not s["pominiete"] and s["rura"].is_simple:
                break
        if s is None:
            raise ValueError((k, bl))
        s["ciecie"] = max(0, R + 2 - (math.dist(s["wz"], s["wp"]) / 2 - POL))
        s.update(id=k, d=d, okna=okna, pom=d["pom"], Tb=d["T"], pole_all=p)
        out[k] = s
    if KOND:
        return dict(sorted(out.items()))
    import gab_instalacje as G
    for q in G.petle():
        ciecie = lambda l: LineString([(l[0][0], -7560)] + [v for v in l if v[1] > -7560])          # wyjście z EPS w progu D-1.04
        q["zas"], q["pow"] = list(ciecie(q["zas"]).coords), list(ciecie(q["pow"]).coords)
        zas, pw = LineString(q["zas"]), LineString(q["pow"])
        out[q["id"]] = dict(id=q["id"], d=dict(nazwa=q["nazwa"], bok="S", pom=["1.04"], T=100), pom=["1.04"], Tb=100, rura=LineString(list(q["zas"]) + list(q["zawrot"]) + list(q["pow"])[::-1]),
                            zas=zas, pow=LineString(list(q["zawrot"]) + list(q["pow"])[::-1]), wz=q["zas"][0], wp=q["pow"][0], R_min=q["R_min"], T=(50, 100), pole=q["pole"], pominiete=0,
                            pole_all=q["pole"], okna=[(o, lico("1.04", o)) for o in PP.okna_do_podlogi("1.04") if (o[1] == "N") == (q["id"] == "CO02.03")], gotowe=True)
    return dict(sorted(out.items()))


# ============================================================ dojścia w EPS
WEK = {"E": (1, 0), "N": (0, 1), "W": (-1, 0), "S": (0, -1)}
OD = {"N": "S", "S": "N", "E": "W", "W": "E"}


@lru_cache(None)
def obszar_dojsc():
    """Gdzie może leżeć oś pary: pokoje 60 mm od przegród, światło otworów, pasy tulei w ścianach działowych."""
    P = pomieszczenia()
    m = POL + OTULINA / 2 + 10
    cz = [g.buffer(-m, join_style=2) for g in P.values()]
    otw = []
    zr = [BUD["otwory"], yaml.safe_load((ROOT / "Srodowisko/dane/architektura.yaml").read_text("utf8"))["otwory"]]
    for o in itertools.chain(*[z.items() for z in zr]):
        k, v = o
        if v.get("kond", 0) != KOND or not k.startswith("D") or v["typ"] not in ("drzwi", "otwor") or k == "D-1.15a":
            continue
        x0, y0, x1, y1 = v["rect"]
        otw.append(box(x0 + m, y0 - 90, x1 - m, y1 + 90) if x1 - x0 > y1 - y0 else box(x0 - 90, y0 + m, x1 + 90, y1 - m))
    tul = [box(*t[:4]) for t in D["tuleje"]]
    wolne = [box(*t[:4]) for t in D["bez_sciany"]]
    g = unary_union(cz + otw + tul + wolne)
    g = g.difference(przejscia(45))
    kan = [LineString(q).buffer(25 + POL + OTULINA / 2 + 10) for q in D.get("kanalizacja", {}).values()]      # DN50 w EPS
    return g.difference(unary_union(kan)) if kan else g


def wezel(i, j):
    return (X0 + SIATKA * i, SIATKA * j)


@lru_cache(None)
def siatka():
    g = prep(obszar_dojsc())
    return {(i, j) for i in range(0, 178) for j in range(-175, 0) if g.contains(Point(*wezel(i, j)))}


@lru_cache(None)
def _brzeg():
    w = siatka()
    return frozenset((i + a, j + b) for i, j in w for a, b in WEK.values() if (i + a, j + b) not in w)


def sciana_dzialowa():
    return unary_union([box(*t[:4]) for t in D["tuleje"]])


def cel(s):
    """Punkt pośrodku wejścia pętli i kierunek wejścia (do wnętrza pola)."""
    m = ((s["wz"][0] + s["wp"][0]) / 2, (s["wz"][1] + s["wp"][1]) / 2)
    return m, (s["d"]["bok"] if s["d"].get("od_wnetrza") else OD[s["d"]["bok"]])


def trasa(start, koniec, kier_k, zajete, wolne, scian):
    """A* po (węzeł, kierunek, długość prostej ≤ 2). Skręt dopiero po 2 oczkach; w tulei tylko prosto."""
    KK = "ENWS"
    zz = zajete | _brzeg()                             # taniej tuż przy ścianie albo sąsiedniej parze, żeby wiązka była zwarta
    q, best, poprz = [], {}, {}
    kon = set(koniec)
    kx = [c[0] for c in kon]
    ky = [c[1] for c in kon]
    bx = (min(kx), max(kx), min(ky), max(ky))

    def h(c):
        return max(bx[0] - c[0], 0, c[0] - bx[1]) + max(bx[2] - c[1], 0, c[1] - bx[3])
    for c, k, n0 in start:
        if c in wolne and c not in zajete:
            st = (c, KK.index(k), n0)
            best[st] = 0
            heapq.heappush(q, (h(c), 0, st))
    while q:
        f, g, st = heapq.heappop(q)
        if g > best[st]:
            continue
        c, k, n = st
        if c in kon and KK[k] == kier_k and (n >= 2 or st not in poprz):
            dr = [st]
            while dr[-1] in poprz:
                dr.append(poprz[dr[-1]])
            return [x[0] for x in dr[::-1]], g
        for dk in (0, 1, -1):
            if dk and (n < 2 or c in scian):
                continue
            k2 = (k + dk) % 4
            w = WEK[KK[k2]]
            c2 = (c[0] + w[0], c[1] + w[1])
            if c2 not in wolne or c2 in zajete:
                continue
            if dk and c in scian:
                continue
            st2 = (c2, k2, 1 if dk else min(2, n + 1))
            g2 = g + 1 + (1.5 if dk else 0) + (0 if (c2[0] + 1, c2[1]) in zz or (c2[0] - 1, c2[1]) in zz or (c2[0], c2[1] + 1) in zz or (c2[0], c2[1] - 1) in zz else .35)
            if g2 < best.get(st2, 1e9):
                best[st2] = g2
                poprz[st2] = st
                heapq.heappush(q, (g2 + h(c2), g2, st2))
    return None, None


def fazuj(pts, r=R, n=6):
    """Łamana o dowolnych kątach zaokrąglona promieniem r. Zwraca (LineString, najmniejszy promień)."""
    p = [pts[0]]
    for q in pts[1:]:
        if math.dist(q, p[-1]) > 1:
            p.append(q)
    out, rm, zuz = [p[0]], r, 0
    for i in range(1, len(p) - 1):
        a, b, c = p[i - 1], p[i], p[i + 1]
        d1, d2 = math.dist(a, b), math.dist(b, c)
        u, v = ((b[0] - a[0]) / d1, (b[1] - a[1]) / d1), ((c[0] - b[0]) / d2, (c[1] - b[1]) / d2)
        th = math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
        if abs(th) < .01:
            zuz = 0 if d1 > 1 else zuz
            continue
        t = r * math.tan(abs(th) / 2)
        lim = min(d1 - zuz, d2 if i == len(p) - 2 else d2 / 2)
        rr = r
        if t > lim:
            t = max(lim, 1)
            rr = t / math.tan(abs(th) / 2)
        rm = min(rm, rr)
        zuz = t
        s = (b[0] - u[0] * t, b[1] - u[1] * t)
        nn = (-u[1], u[0]) if th > 0 else (u[1], -u[0])
        for j in range(n + 1):
            f = abs(th) * j / n
            out.append((s[0] + u[0] * rr * math.sin(f) + nn[0] * rr * (1 - math.cos(f)), s[1] + u[1] * rr * math.sin(f) + nn[1] * rr * (1 - math.cos(f))))
    out.append(p[-1])
    return LineString(out), rm


def _para(s, w, ident):
    """Dwie rury dojścia od rozdzielacza do pętli z węzłów trasy w; ostatni odcinek schodzi na osie wejścia pętli."""
    m, k = cel(s)
    d = WEK[k]
    pts = [wezel(*c) for c in w]
    h = WEK[next(q[1][2] for q in D["trasy"] if q[0] == ident)]
    pts = [(pts[0][0] - h[0] * 30, pts[0][1] - h[1] * 30)] + pts       # pion przy belce rozdzielacza
    pts = PO.prosto(pts)
    a = pts[-1]
    # boczne przesunięcie z osi siatki na oś wejścia
    n = (-d[1], d[0])
    b = (m[0] - d[0] * 110, m[1] - d[1] * 110) if not s.get("gotowe") else m
    osie = {}
    for zn in (1, -1):
        o = LineString(pts).offset_curve(POL * zn, join_style=2)
        L = list(o.coords)
        osie[zn] = L
    # strona zasilania: ta, po której leży wz
    str_z = 1 if (s["wz"][0] - m[0]) * n[0] + (s["wz"][1] - m[1]) * n[1] > 0 else -1
    out, rm = {}, R
    for co, zn in (("z", str_z), ("p", -str_z)):
        L = osie[zn]
        we = s["wz"] if co == "z" else s["wp"]
        if s.get("gotowe"):
            K = L[:-1] + [(L[-1][0] - d[0] * 140, L[-1][1] - d[1] * 140), we]
        else:
            x = (m[0] + n[0] * POL * zn, m[1] + n[1] * POL * zn)
            l = s["rura"] if co == "z" else s["rura"].reverse()
            K = L[:-1] + [L[-1], (b[0] + n[0] * POL * zn, b[1] + n[1] * POL * zn), x, l.interpolate(s["ciecie"]).coords[0]]
        g, r_ = fazuj(K)
        out[co], rm = g, min(rm, r_)
    return out["z"], out["p"], rm


def _wez(x, y):
    return round((x - X0) / SIATKA), round(y / SIATKA)


def _prowadz():
    """Trasy z bufora _build/podlogowka, gdy dane i kod się nie zmieniły."""
    zr = ["Srodowisko/narzedzia/pt2/" + q for q in ("podlogowka_dom.py", "petla_obrys.py", "gab_instalacje.py", "gab_dane.py")]
    zr += [str(p.relative_to(ROOT)) for p in sorted((ROOT / "01_Baza_Domu/instalacje").glob("podlogowka_*.yaml"))]
    zr += ["01_Baza_Domu/budynek.yaml", "Srodowisko/dane/budynek.yaml", "Srodowisko/dane/architektura.yaml", "Srodowisko/narzedzia/bagnowka/model.py"]
    h = hashlib.sha256(b"".join((ROOT / q).read_bytes() for q in zr)).hexdigest()[:20]
    f = ROOT / f"Srodowisko/_build/podlogowka/trasy_{KOND}.json"
    if f.exists():
        d = json.loads(f.read_text("utf8"))
        if d["h"] == h:
            return {k: [tuple(c) for c in v] for k, v in d["W"].items()}, d["brak"]
    W, brak = _szukaj_tras()
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(dict(h=h, W=W, brak=brak)), "utf8")
    return W, brak


def _szukaj_tras():
    """Trasy wszystkich par po kolei z listy `trasy`: wyjście z rozdzielacza → punkty pośrednie (progi, tuleje) → wejście pętli."""
    S = petle()
    wolne, tul = siatka(), sciana_dzialowa().buffer(1)
    scian = {c for c in wolne if tul.contains(Point(*wezel(*c)))}
    zaj, W, brak = set(), {}, []
    for k, *pkt in D["trasy"]:
        s = S[k]
        m, kk = cel(s)
        d = WEK[kk]
        kon = set()
        for c in wolne:
            x, y = wezel(*c)
            if (225 if not s.get('gotowe') else 190) <= (m[0] - x) * d[0] + (m[1] - y) * d[1] <= 330 and abs((m[0] - x) * d[1] - (m[1] - y) * d[0]) <= 51:
                kon.add(c)
        droga, start, wlasne = [], [(_wez(*pkt[0][:2]), pkt[0][2], 1)], set()
        for cele, h in [({_wez(*q[:2])}, q[2]) for q in pkt[1:]] + [(kon, kk)]:
            w = trasa(start, cele, h, zaj | wlasne, wolne, scian)[0] if cele else None
            if w is None:
                brak.append(f"{k}: brak trasy do {sorted(wezel(*c) for c in cele)[:2]} {h}, wejście {tuple(round(v) for v in m)}")
                break
            droga += w[1:] if droga else w
            start, wlasne = [(droga[-1], h, 2)], set(droga[:-1])
        else:
            W[k] = droga
        zaj |= set(droga)
    return W, brak


def _bezposrednio(s):
    """Pętla zaczynająca się tuż przy rozdzielaczu: rury schodzą z belki prosto do jastrychu, bez trasy w EPS."""
    m, k = cel(s)
    d = WEK[k]
    n = (-d[1], d[0])
    zn = 1 if (s["wz"][0] - m[0]) * n[0] + (s["wz"][1] - m[1]) * n[1] > 0 else -1
    x = s["d"]["pion"]
    s["ciecie"] = max(s["ciecie"], 40)
    out, rm = [], R
    for z, we, l in ((zn, s["wz"], s["rura"]), (-zn, s["wp"], s["rura"].reverse())):
        a = (x + n[0] * POL * z, m[1] + n[1] * POL * z) if d[0] else (m[0] + n[0] * POL * z, x)
        g, r_ = fazuj([a, we, l.interpolate(s["ciecie"]).coords[0]])       # łuk w pionie przy belce, dalej skosem na oś pętli
        out.append(g)
        rm = min(rm, r_)
    return (*out, rm, [])


@lru_cache(None)
def dojscia():
    """{pętla: (zasilanie, powrót, R_min, węzły)}."""
    S = petle()
    W, brak = _prowadz()
    if brak:
        raise ValueError(brak)
    return {k: _bezposrednio(S[k]) if "pion" in S[k]["d"] else (*_para(S[k], W[k], k), W[k]) for k in S}


# ============================================================ obliczenia (metoda PW IS, PN-EN 1264)
ZABUDOWA = 0.0


def obliczenia():
    S, DJ = petle(), dojscia()
    wyn = {}
    for k, s in S.items():
        z, p, rm, _ = DJ[k]
        L_pok, L_doj = s["rura"].length / 1000, (z.length + p.length) / 1000 + 2 * PODEJSCIE
        L_pok -= 2 * s.get("ciecie", 0) / 1000
        A = s["pole"].area / 1e6
        o = OZC[s["pom"][0]]
        T = s["Tb"] / 1000
        R_lb = D.get("opor", {}).get(s["pom"][0], o["R_lb"])
        KH = PW.K_H(T, R_lb)
        P = pomieszczenia()
        phi = 0
        for q in s["pom"]:
            razem = sum(v["pole"].intersection(P[q]).area for v in S.values() if q in v["pom"])
            phi += OZC[q]["PHI"] * s["pole"].intersection(P[q]).area / razem
        # schłodzenie z zakresu PW IS 4–8 K: największe, przy którym moc pola pokrywa straty
        for sig in (8, 7, 6, 5, 4):
            q = KH * PW.dth(TV, TV - sig, o["ti"])
            if q * A * min(pole_skuteczne()[p][1] for p in s["pom"]) >= phi:
                break
        moc = q * A
        ts = o["ti"] + (min(phi / A, q) / 8.92) ** (1 / 1.1)
        ts_max = o["ti"] + (q / 8.92) ** (1 / 1.1)
        Q = min(moc, max(phi, 1))
        G = max(Q * 1.08 / (1.163 * sig), 36.)         # kg/h; dodatek 8 % na dół jak w PD11, minimum nastawy 0,6 l/min
        wyn[k] = dict(R_lb=R_lb, L_pok=L_pok, L_doj=L_doj, L=L_pok + L_doj, A=A, T=s["Tb"], ti=o["ti"], phi=phi, moc=moc, sig=sig, ts=ts, ts_max=ts_max, G=G, lpm=G / 60, dp=PW.dp_pipe(G, L_pok + L_doj) / 1000 * 1.2, R_min=min(rm, s["R_min"]))
    return wyn


@lru_cache(None)
def pole_skuteczne():
    """{pokój: (pole pętli m², udział nie zasłonięty stałą zabudową)}. Pole pod zabudową bierzemy z PW IS: tam rury ją omijały,
    więc różnica pól to powierzchnia, pod którą rury leżą, ale mocy nie liczymy."""
    pw = {}
    for q in json.loads((ROOT / "00_Wejscie/Projekt sanitarny/_generator/podlogowka.json").read_text("utf8"))["loops"]:
        if q.get("kind", "podłoga") == "podłoga":
            for r in q["room"].split("+"):
                pw[r] = pw.get(r, 0) + q["A"]
    S, P, out = petle(), pomieszczenia(), {}
    for p in P:
        A = sum(s["pole"].intersection(P[p]).area for k, s in S.items() if p in s["pom"]) / 1e6
        ref = pw.get(p, A) if p not in ("1.01", "1.12") else A * min(1, pw["1.01"] / 14.1)
        out[p] = (A, min(1, ref / A))
    return out


def moc_skuteczna():
    """{pokój: (straty W, moc całej posadzki W, moc skuteczna W z grzejnikiem, pole pod zabudową m²)}."""
    S, O, P, out = petle(), obliczenia(), pomieszczenia(), {}
    for p in P:
        m = sum(O[k]["moc"] * s["pole"].intersection(P[p]).area / 1e6 / O[k]["A"] for k, s in S.items() if p in s["pom"])
        A, u = pole_skuteczne()[p]
        out[p] = (OZC[p]["PHI"], m, m * u + D.get("grzejniki", {}).get(p, 0), A * (1 - u))
    return out


# ============================================================ kontrole
def otwory_nosne():
    return unary_union([box(*v["rect"]).buffer(1) for v in itertools.chain(BUD["otwory"].values(), yaml.safe_load((ROOT / "Srodowisko/dane/architektura.yaml").read_text("utf8"))["otwory"].values()) if v.get("kond", 0) == KOND])


def eps(g):
    """Część dojścia leżąca w EPS — bez ostatnich 220 mm, gdzie rura wychodzi do jastrychu."""
    return substring(g, 0, max(g.length - 220, 10))


def naroznik(o, P):
    """Krawędź okna bliżej niż 250 mm od prostopadłej ściany: piąta rura musi już skręcić (R 80), wystarczają 4 w pasie i zagęszczone rury boczne."""
    x0, y0, x1, y1 = min((g for g in P.values()), key=lambda g: g.distance(pas_okna(o, 0).centroid) if False else g.exterior.distance(Point(*((o[2], o[4]) if o[1] in "NS" else (o[4], o[2]))))).bounds
    a, b = (x0, x1) if o[1] in "NS" else (y0, y1)
    return min(o[2] - a, b - o[3]) < 250


def kontrole():
    S, DJ, O = petle(), dojscia(), obliczenia()
    out = []

    def d(regula, co, w, ok):
        out.append((regula, co, w, bool(ok)))
    P = pomieszczenia()
    for p in P:
        d("KOMPLET", f"{p}: pętla podłogowa narysowana", ", ".join(k for k, s in S.items() if p in s["pom"]), any(p in s["pom"] for s in S.values()))
    for k, s in S.items():
        o = O[k]
        d("DŁ", f"{k}: długość z dojściem ≤ 100 m", f"{o['L']:.1f} m", o["L"] <= 100)
        d("R80", f"{k}: promień gięcia ≥ 80 mm", f"{o['R_min']:.0f} mm", o["R_min"] >= 79.5)
        zal = [q for g in (s["rura"], *DJ[k][:2]) for q in PO.ostre(g)]
        d("OSTRE", f"{k}: rura bez ostrych załamań", str(zal[:3]) if zal else "", not zal)
        d("TS", f"{k}: posadzka ≤ {33 if o['ti'] == 24 else 29} °C", f"{o['ts']:.1f} °C", o["ts"] <= (33 if o["ti"] == 24 else 29))
        d("PRZEC", f"{k}: rura bez samoprzecięć", "", s["rura"].is_simple)
        w = s["rura"].distance(unary_union([P[q].buffer(1) for q in s["pom"]]).boundary) if s["pom"] != ["1.01", "1.12"] else min(s["rura"].difference(box(7900, -6640, 9000, -6240)).distance(P[q].exterior) for q in s["pom"])
        d("50", f"{k}: ≥ 50 mm od przegród", f"{w:.0f} mm", w >= 48 or s.get("gotowe"))
        d("PRZEJŚCIA", f"{k}: ≥ 40 mm od pionów i podejść", f"{s['rura'].distance(przejscia()):.0f} mm", s["rura"].distance(przejscia()) >= 40)
        wsz = unary_union([P[q] for q in s["pom"]]).buffer(130 if not s.get("gotowe") else 240)
        d("POKÓJ", f"{k}: pętla nie wychodzi poza swój pokój", "", wsz.covers(s["rura"]))
    for a, b in itertools.combinations(S, 2):
        x = S[a]["rura"].distance(S[b]["rura"])
        if x < 400:
            d("JASTRYCH", f"{a} / {b}: odstęp pól ≥ 90 mm", f"{x:.0f} mm", x >= 90)
    # dojścia: jedna warstwa, brak krzyżowania, ściany nośne tylko w otworach
    lin = [(k, t, eps(DJ[k][i])) for k in DJ if "pion" not in S[k]["d"] for i, t in ((0, "Z"), (1, "P"))]
    for (a, t, g), (b, u, h) in itertools.combinations(lin, 2):
        x = g.distance(h)
        if x < 34.5:
            d("EPS", f"dojścia {a}{t} / {b}{u}: odstęp osi ≥ 35 mm", f"{x:.0f} mm", False)
    d("EPS", "dojścia: najmniejszy odstęp osi", f"{min(g.distance(h) for (_, _, g), (_, _, h) in itertools.combinations(lin, 2)):.0f} mm", True)
    otw, tul = otwory_nosne(), sciana_dzialowa()
    for s in bud().sciany.values():
        if s.get("kond", 0) != KOND:
            continue
        r = unary_union([box(*q) for q in s["rdzen"]])
        for k, t, g in lin:
            x = g.intersection(r.difference(otw))
            if x.length > 1 and not (s["klasa"] == "dzialowa" and tul.buffer(2).covers(x)):
                d("ŚCIANA", f"dojście {k}{t} przez {s.get('opis', '')} ({s['klasa']})", f"{x.length:.0f} mm", False)
    for k, t, g in lin:
        x = g.distance(przejscia())
        if x < 30:
            d("PRZEJŚCIA", f"dojście {k}{t} od pionów i podejść", f"{x:.0f} mm", False)
    for p, (phi, m, ms, _) in moc_skuteczna().items():
        d("MOC", f"{p}: moc skuteczna ≥ straty przy −22 °C", f"{ms:.0f} / {phi:.0f} W", ms >= phi)
    # P-01 / P-02
    for p, g in P.items():
        ks = [s for s in S.values() if p in s["pom"]]
        rur = unary_union([s["rura"] for s in ks])
        T = max(s["Tb"] for s in ks)
        pole_ = g.difference(przejscia(20))
        u = rur.buffer(T, join_style=2).intersection(pole_).area / pole_.area
        d("P-01", f"{p}: posadzka objęta rurami ≥ 93 %", f"{u * 100:.0f} %", u >= .93)
    for k, s in S.items():
        for o, l in s["okna"]:
            r, n = PP.rozstaw_przy_oknie([list(v["rura"].coords) for v in S.values()], o, l)
            d("P-02", f"{k}: okno {o[0]}, ≥ 5 rur co ≤ {s['Tb'] / 2:.0f} mm", f"{n} rur, {r:.0f} mm", n >= (4 if naroznik(o, P) else 5) and r <= s["Tb"] / 2 * 1.15)
    okna = {o[0] for s in S.values() for o, _ in s["okna"]}
    wszystkie = {o[0] for p in P for o in PP.okna_do_podlogi(p)}
    d("P-02", "wszystkie okna do podłogi mają strefę", ", ".join(sorted(wszystkie - okna)), wszystkie <= okna)
    return out


if __name__ == "__main__" and "1" in sys.argv[1:]:
    M = model(1)
    obliczenia, petle, kontrole = M.obliczenia, M.petle, M.kontrole
if __name__ == "__main__":
    for k, o in obliczenia().items():
        print(k, petle()[k]["d"]["nazwa"], {a: round(b, 1) for a, b in o.items()})
    zle = [w for w in kontrole() if not w[3]]
    print(len(kontrole()), "kontroli, błędów", len(zle))
    for w in zle:
        print("BŁĄD", *w[:3])
