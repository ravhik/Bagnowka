# -*- coding: utf-8 -*-
"""Podłogówka całej kondygnacji w jednym modelu: pętle i dojścia w jednej warstwie jastrychu, bez skrzyżowań w rzucie (P-03).

Dane: 01_Baza_Domu/instalacje/podlogowka_{parter,poddasze}.yaml. Parter: import wprost; poddasze: model(1). Geometria pętli: petla_obrys.petla (P-01, P-02); 1.04 bierze zatwierdzone ślimaki z gab_instalacje.
Dojścia: pary 16×2 (osie co 50) po trasach z pliku YAML; pola pętli są pomniejszone o pasy dojść. Ściany nośne tylko w otworach, działowe w tulejach.
Uruchomienie bez argumentów: wypisuje pętle i kontrole. Moduł nie zapisuje niczego w bazie."""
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
POL = 25                                               # połowa rozstawu rur w parze dojścia
PAS = 50                                               # połowa pasa pary, do którego nie wchodzi pole pętli
R = PP.R_GIECIA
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


def ogrzewane():
    """Pokoje z podłogówką; bez niej tylko te, które wyłączył inwestor."""
    return {k: g for k, g in pomieszczenia().items() if k not in D.get("bez_podlogowki", [])}


@lru_cache(None)
def pasy():
    return unary_union([LineString(q).buffer(PAS, cap_style=2, join_style=2) for q in D["trasy"].values()])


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
    g = g.difference(pasy())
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


# ============================================================ dojścia
WEK = {"E": (1, 0), "N": (0, 1), "W": (-1, 0), "S": (0, -1)}
OD = {"N": "S", "S": "N", "E": "W", "W": "E"}


def sciana_dzialowa():
    return unary_union([box(*t[:4]) for t in D["tuleje"]])


def cel(s):
    """Punkt pośrodku wejścia pętli i kierunek wejścia (do wnętrza pola)."""
    return ((s["wz"][0] + s["wp"][0]) / 2, (s["wz"][1] + s["wp"][1]) / 2), OD[s["d"]["bok"]]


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


def _para(s, pts):
    """Dwie rury dojścia wzdłuż osi pary. Ostatni odcinek osi leży na osi wejścia pętli; rury dochodzą prosto do linii pętli i skręcają na nią."""
    m, k = cel(s)
    d = WEK[k]
    n = (-d[1], d[0])
    pts = [tuple(q) for q in pts]
    i = 0 if n[0] else 1                                                # współrzędna poprzeczna do kierunku wejścia
    for j in (-1, -2):
        if len(pts) + j > 0 or len(pts) == 2:
            pts[j] = tuple(m[a] if a == i else pts[j][a] for a in (0, 1))
    pts[-1] = m
    s["dosuniecie"] = max(math.dist(p, q) for p, q in zip(pts[-2:-1], D["trasy"][s["id"]][-2:-1])) if len(pts) > 2 else abs(m[i] - D["trasy"][s["id"]][-1][i])
    os_, r_os = fazuj(pts, R + POL, 10)                                 # rury równoległe do osi: łuk wewnętrzny R80, zewnętrzny R130
    str_z = 1 if (s["wz"][0] - m[0]) * n[0] + (s["wz"][1] - m[1]) * n[1] > 0 else -1
    out, rm, cie = [], r_os - POL, []
    for zn, we, l in ((str_z, s["wz"], s["rura"]), (-str_z, s["wp"], s["rura"].reverse())):
        L = list(os_.offset_curve(POL * zn, join_style=1).coords)
        q = l.interpolate(5).coords[0]
        wzdluz = (q[0] - we[0]) * d[0] + (q[1] - we[1]) * d[1] > 3      # pętla biegnie dalej w kierunku pary: esowate przejście na jej oś
        if wzdluz or s.get("gotowe"):
            b = abs((we[0] - m[0]) * n[0] + (we[1] - m[1]) * n[1]) - POL
            E = _esowanie(L[-1], d, (n[0] * zn, n[1] * zn), b)
            c = (E[-1][0] - L[-1][0]) * d[0] + (E[-1][1] - L[-1][1]) * d[1]
            w = c if s.get("gotowe") else min(c, max(0, math.dist(L[-2], L[-1]) - 1))      # przejście cofnięte przed początek pętli, ile pozwala prosta
            L = L[:-1]
            E = [(x - d[0] * w, y - d[1] * w) for x, y in E]
            c -= w
            out.append(LineString(L + E))
        else:
            c = max(0, R + 2 - (math.dist(s["wz"], s["wp"]) / 2 - POL))
            g, r_ = fazuj([L[-2], L[-1], l.interpolate(c).coords[0]])
            rm = min(rm, r_)
            out.append(LineString(L[:-2] + list(g.coords)))
        cie.append(c)
    s["ciecie"] = tuple(cie)
    return out[0], out[1], rm


def _esowanie(p, d, n, b, k=8):
    """Dwa przeciwne łuki o promieniu R: przesunięcie o b w bok (kierunek n) podczas biegu w kierunku d."""
    if b < 1:
        return [p]
    th = math.acos(1 - b / (2 * R))
    w = [(R * math.sin(th * i / k), R * (1 - math.cos(th * i / k))) for i in range(k + 1)]
    e = 2 * w[-1][0]
    w += [(e - x, b - y) for x, y in w[-2::-1]]
    return [(p[0] + d[0] * x + n[0] * y, p[1] + d[1] * x + n[1] * y) for x, y in w]


@lru_cache(None)
def dojscia():
    """{pętla: (zasilanie, powrót, R_min, węzły)}."""
    S = petle()
    out = {k: (*_para(S[k], D["trasy"][k]), D["trasy"][k]) for k in S}
    for k, s in S.items():
        if s["d"].get("szereg"):                      # dwie pętle na jednym obwodzie: powrót pierwszej skręca w zasilanie drugiej
            n = s["d"]["szereg"]
            (z, p, r, t), (z2, p2, r2, t2) = out[k], out[n]
            x, y = z2.coords[-1][0], p.coords[0][1]
            x = max(q[0] for q in list(z2.coords)[:len(z2.coords) // 2] + [z2.interpolate(.6, normalized=True).coords[0]])
            p = LineString([(x + R, y)] + [q for q in p.coords if q[0] > x + R + 1])
            luk = [(x + R * (1 - math.sin(a)), y - R * (1 - math.cos(a))) for a in (math.pi / 2 * i / 8 for i in range(9))]
            z2 = LineString([*luk, *[q for q in z2.coords if q[1] < y - R - 1 and q[0] > x - 1]])
            out[k], out[n] = (z, p, r, t), (z2, p2, r2, t2)
    return out


def obwody():
    """Liczba wyjść rozdzielaczy: pętle w szeregu zajmują jedno."""
    return len(petle()) - sum("szereg" in s["d"] for s in petle().values())


@lru_cache(None)
def rury():
    """{pętla: cała rura od belki do belki} — do kontroli skrzyżowań i pokrycia posadzki."""
    S, out = petle(), {}
    for k, (z, p, _, _) in dojscia().items():
        s = S[k]
        srodek = substring(s["rura"], s["ciecie"][0], s["rura"].length - s["ciecie"][1])
        c = list(z.coords)
        for q in list(srodek.coords) + list(p.coords)[::-1]:
            if math.dist(q, c[-1]) > 1:
                c.append(q)
        out[k] = LineString(c)
    return out


def skrzyzowania(gr=39.5):
    """Miejsca, w których dwie rury (albo dwa odległe odcinki tej samej) są w rzucie bliżej niż gr mm: [(a, b, odstęp, x, y)]."""
    r, o = rury(), []
    for a, b in itertools.combinations(r, 2):
        x = r[a].distance(r[b])
        sz = {q: d["szereg"] for q, d in D["petle"].items() if "szereg" in d}
        if b == sz.get(a) or a == sz.get(b):                                  # rury jednego obwodu stykają się w miejscu połączenia
            k = b if b in sz else a
            wezel = Point(dojscia()[k][1].coords[0]).buffer(170)
            x = r[a].difference(wezel).distance(r[b].difference(wezel))
        if x < gr:
            c = r[a].intersection(r[b].buffer(gr)).representative_point()
            o.append((a, b, round(x), round(c.x), round(c.y)))
    for k, g in r.items():
        if not g.is_simple:
            o.append((k, k, 0, 0, 0))
        n = int(g.length // 60) + 1
        kaw = [substring(g, i * g.length / n, (i + 1) * g.length / n) for i in range(n)]
        from shapely.strtree import STRtree
        t = STRtree(kaw)
        for i, q in enumerate(kaw):
            for j in t.query(q.buffer(gr)):
                if j > i + 4 and q.distance(kaw[j]) < gr:              # sąsiednie kawałki łuku to ta sama rura
                    c = q.centroid
                    o.append((k, k, round(q.distance(kaw[j])), round(c.x), round(c.y)))
    return o


# ============================================================ obliczenia (metoda PW IS, PN-EN 1264)
ZABUDOWA = 0.0


def obliczenia():
    S, DJ = petle(), dojscia()
    wyn = {}
    for k, s in S.items():
        z, p, rm, _ = DJ[k]
        L_pok, L_doj = s["rura"].length / 1000, (z.length + p.length) / 1000 + 2 * PODEJSCIE
        L_pok -= sum(s["ciecie"]) / 1000
        if s["d"].get("szereg") or k in [q["d"].get("szereg") for q in S.values()]:
            L_doj -= PODEJSCIE                                         # jedna z dwóch rur nie idzie do rozdzielacza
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
    for k, s in S.items():
        if s["d"].get("szereg"):
            a, b = wyn[k], wyn[s["d"]["szereg"]]
            L, G = a["L"] + b["L"], a["G"] + b["G"]
            for o in (a, b):
                o.update(L=L, G=G, lpm=G / 60, dp=PW.dp_pipe(G, L) / 1000 * 1.2)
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
    S, P, out = petle(), ogrzewane(), {}
    for p in P:
        A = sum(s["pole"].intersection(P[p]).area for k, s in S.items() if p in s["pom"]) / 1e6
        ref = pw.get(p, A) if p not in ("1.01", "1.12") else A * min(1, pw["1.01"] / 14.1)
        out[p] = (A, min(1, ref / A))
    return out


def moc_skuteczna():
    """{pokój: (straty W, moc całej posadzki W, moc skuteczna W z grzejnikiem, pole pod zabudową m²)}."""
    S, O, P, out = petle(), obliczenia(), ogrzewane(), {}
    for p in P:
        m = sum(O[k]["moc"] * s["pole"].intersection(P[p]).area / 1e6 / O[k]["A"] for k, s in S.items() if p in s["pom"])
        q = max(O[k]["moc"] / O[k]["A"] for k, s in S.items() if p in s["pom"])
        pas = unary_union([LineString(t).buffer(75, cap_style=2) for t in D["trasy"].values()]).intersection(P[p])
        m += .5 * q * pas.difference(unary_union([s["pole"] for s in S.values()])).area / 1e6      # pas dojść liczony w połowie: rury w osłonie
        A, u = pole_skuteczne()[p]
        out[p] = (OZC[p]["PHI"], m, m * u + D.get("grzejniki", {}).get(p, 0), A * (1 - u))
    return out


# ============================================================ kontrole
def otwory_nosne():
    return unary_union([box(*v["rect"]).buffer(1) for v in itertools.chain(BUD["otwory"].values(), yaml.safe_load((ROOT / "Srodowisko/dane/architektura.yaml").read_text("utf8"))["otwory"].values()) if v.get("kond", 0) == KOND])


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
    P = ogrzewane()
    for p in P:
        d("KOMPLET", f"{p}: pętla podłogowa narysowana", ", ".join(k for k, s in S.items() if p in s["pom"]), any(p in s["pom"] for s in S.values()))
    for k, s in S.items():
        o = O[k]
        d("DŁ", f"{k}: długość z dojściem ≤ 100 m", f"{o['L']:.1f} m", o["L"] <= 100)
        d("R80", f"{k}: promień gięcia ≥ 80 mm", f"{o['R_min']:.0f} mm", o["R_min"] >= 79.5)
        d("OŚ", f"{k}: oś trasy zgodna z wejściem pętli", f"{s['dosuniecie']:.0f} mm", s["dosuniecie"] <= 20)
        zal = [q for g in (s["rura"], *DJ[k][:2]) for q in PO.ostre(g)]
        d("OSTRE", f"{k}: rura bez ostrych załamań", str(zal[:3]) if zal else "", not zal)
        d("TS", f"{k}: posadzka ≤ {33 if o['ti'] == 24 else 29} °C", f"{o['ts']:.1f} °C", o["ts"] <= (33 if o["ti"] == 24 else 29))
        d("PRZEC", f"{k}: rura bez samoprzecięć", "", s["rura"].is_simple)
        w = s["rura"].distance(unary_union([P[q].buffer(1) for q in s["pom"]]).boundary) if s["pom"] != ["1.01", "1.12"] else min(s["rura"].difference(box(7900, -6640, 9000, -6240)).distance(P[q].exterior) for q in s["pom"])
        d("50", f"{k}: ≥ 50 mm od przegród", f"{w:.0f} mm", w >= 48 or s.get("gotowe"))
        d("PRZEJŚCIA", f"{k}: ≥ 40 mm od pionów i podejść", f"{s['rura'].distance(przejscia()):.0f} mm", s["rura"].distance(przejscia()) >= 40)
        wsz = unary_union([P[q] for q in s["pom"]]).buffer(130 if not s.get("gotowe") else 240)
        d("POKÓJ", f"{k}: pętla nie wychodzi poza swój pokój", "", wsz.covers(s["rura"]))
    sk = skrzyzowania()
    for q in sk:
        d("P-03", f"{q[0]} / {q[1]}: rury w rzucie co najmniej 40 mm od siebie", f"{q[2]} mm w ({q[3]}, {q[4]})", False)
    d("P-03", "żadne dwie rury nie krzyżują się w rzucie", f"{len(sk)} miejsc", not sk)
    # dojścia: ściany nośne tylko w otworach, działowe w tulejach
    lin = [(k, t, DJ[k][i]) for k in DJ for i, t in ((0, "Z"), (1, "P"))]
    otw, tul = otwory_nosne(), sciana_dzialowa()
    for s in bud().sciany.values():
        if s.get("kond", 0) != KOND:
            continue
        r = unary_union([box(*q) for q in s["rdzen"]])
        for k, t, g in lin:
            x = g.intersection(r.difference(otw))
            if x.length > 1 and not (s["klasa"] in ("dzialowa", "gk") and tul.buffer(2).covers(x)):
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
        rur = unary_union(list(rury().values())).intersection(g)     # dojścia w tej samej warstwie też grzeją posadzkę
        T = max(150, *(s["Tb"] for s in ks))
        pole_ = g.difference(przejscia(20))
        u = rur.buffer(T, join_style=2).intersection(pole_).area / pole_.area
        d("P-01", f"{p}: posadzka objęta rurami ≥ 93 %", f"{u * 100:.0f} %", u >= .93)
    for k, s in S.items():
        for o, l in s["okna"]:
            b = s["pole"].bounds                               # okno wspólne dla dwóch pętli: każda odpowiada za swoją część
            a0, c0 = (b[0], b[2]) if o[1] in "NS" else (b[1], b[3])
            # przy granicy dwóch pól rury skręcają i biegną wzdłuż niej: skrajne 500 mm pomijamy
            o = (o[0], o[1], a0 + 500 if a0 > o[2] else o[2], c0 - 500 if c0 < o[3] else o[3], *o[4:])
            r, n = PP.rozstaw_przy_oknie([list(s["rura"].coords)], o, l)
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
