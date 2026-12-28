# -*- coding: utf-8 -*-
"""Model całego budynku z dane/budynek.yaml + dane/architektura.yaml (strefa dzienna). Bryły w osiach budynku [mm]; używany przez ifc_budynek.py i kontrola_bim.py.
Dach: dwie przecinające się bryły dwuspadowe; wysokość w punkcie = max(dach główny, skrzydło). Ściany „gora: dach” są przycinane do spodu krokwi lub okładziny."""
import math
from functools import cached_property

import numpy as np
import yaml
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

from . import sciezki as S
from .ksztalt import Czesc, pudlo, rura, spaw, wyciag

T30 = 0.57735


def wiel(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    return [p for q in getattr(g, "geoms", []) for p in wiel(q)]


def pryzma(pola, dol, mat, nazwa=""):
    """Bryła zamknięta nad wielokątami `pola` = [(wielokąt, f_góra)], gdzie f to funkcja płaska (x, y) → z; dol — stała albo lista funkcji (po jednej na pole).
    Ściany boczne powstają tylko na obrysie sumy pól (górna powierzchnia musi być ciągła na granicach pól)."""
    from shapely import constrained_delaunay_triangles
    pola = [(q, f, (dol[i] if isinstance(dol, (list, tuple)) else (lambda x, y, d=dol: d))) for i, (p, f) in enumerate(pola) for q in wiel(p) if q.area > 100]
    if not pola:
        return None
    caly = unary_union([p.buffer(.05, join_style="mitre") for p, _, _ in pola]).buffer(-.05, join_style="mitre")
    br = caly.boundary
    V, F = [], []
    for p, g, d in pola:
        p = orient(p)
        for t in constrained_delaunay_triangles(p).geoms:
            q = list(orient(t).exterior.coords)[:3]
            b = len(V)
            V += [(x, y, g(x, y)) for x, y in q] + [(x, y, d(x, y)) for x, y in q]
            F += [(b, b + 1, b + 2), (b + 3, b + 5, b + 4)]
        for r in [p.exterior, *p.interiors]:
            c = list(r.coords)
            for (x1, y1), (x2, y2) in zip(c[:-1], c[1:]):
                if math.dist((x1, y1), (x2, y2)) < .01 or br.distance(Point((x1 + x2) / 2, (y1 + y2) / 2)) > .2:
                    continue
                b = len(V)
                V += [(x1, y1, d(x1, y1)), (x2, y2, d(x2, y2)), (x2, y2, g(x2, y2)), (x1, y1, g(x1, y1))]
                F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
    return spaw(Czesc(V, F, mat, nazwa), .05)


class Budynek:
    def __init__(self, model):
        self.m = model
        self.d = yaml.safe_load((S.DANE / "budynek.yaml").read_text(encoding="utf-8"))
        self.rz, self.da = self.d["rzedne"], self.d["dach"]
        self.tyn = model.tynk
        # ściany i otwory strefy dziennej — z danych pilotażu (jedno źródło)
        self.sciany = {}
        for k, v in model.ar["sciany"].items():
            if v["klasa"] != "trzpien":                                     # trzpienie: budynek.yaml → trzpienie
                self.sciany[k] = {**v, "kond": 0}
        self.sciany.update(self.d["sciany"])
        self.otwory = {k: {**v, "kond": 0} for k, v in model.ar["otwory"].items()}
        self.otwory.update(self.d["otwory"])

    # ------------------------------------------------------------ dach
    def z_gl(self, x, y):
        k = self.da["kalenica_gl"]
        return k["z"] - abs(y - k["y"]) * T30

    def z_skr(self, x, y):
        k = self.da["kalenica_skrzydla"]
        return k["z"] - abs(x - k["x"]) * T30

    def z_dach(self, x, y):
        """Wierzch pokrycia w punkcie."""
        if y >= self.da["kalenica_gl"]["y"] or x < self.da["obrys_skrzydla"][0]:
            return self.z_gl(x, y)
        return max(self.z_gl(x, y), self.z_skr(x, y)) if y > self.da["obrys_gl"][1] else self.z_skr(x, y)

    @cached_property
    def polacie(self):
        """{oznaczenie: (wielokąt w rzucie, funkcja wysokości wierzchu)}"""
        x0, y0, x1, y1 = self.da["obrys_gl"]
        a0, b0, a1, b1 = self.da["obrys_skrzydla"]
        yk, xk = self.da["kalenica_gl"]["y"], self.da["kalenica_skrzydla"]["x"]
        w = (self.da["kalenica_gl"]["z"] - self.da["kalenica_skrzydla"]["z"]) / T30
        yw = yk - w                                                        # wierzchołek koszy na połaci głównej
        gl = box(x0, y0, x1, y1)
        skr = Polygon([(xk, yw), (a0 - 1e4, yw - (xk - a0 + 1e4)), (a0 - 1e4, -4e4), (a1 + 1e4, -4e4), (a1 + 1e4, yw - (a1 + 1e4 - xk))]).intersection(box(a0, b0, a1, yk))
        pld = gl.intersection(box(x0, y0, x1, yk)).difference(skr)
        return {"DN": (gl.intersection(box(x0, yk, x1, y1)), self.z_gl), "DSW": (pld.intersection(box(x0, -4e4, xk, 0)), self.z_gl), "DSE": (pld.intersection(box(xk, -4e4, x1, 0)), self.z_gl),
                "DW": (skr.intersection(box(a0, -4e4, xk, 0)), self.z_skr), "DE": (skr.intersection(box(xk, -4e4, a1, 0)), self.z_skr)}

    def pod_dachem(self, pole, z0, odst, mat, sufit=None, nazwa=""):
        """Bryła nad `pole` od z0 do płaszczyzny równoległej do połaci (odst poniżej wierzchu); opcjonalnie ograniczona sufitem poziomym."""
        out = []
        for k, (g, f) in self.polacie.items():
            p = pole.intersection(g)
            if p.is_empty:
                continue
            fz = (lambda x, y, f=f: f(x, y) - odst)
            if sufit is None:
                out.append((p, fz))
                continue
            if k in ("DN", "DSW", "DSE"):                                    # podział połaci linią sufitu
                yk = self.da["kalenica_gl"]["y"]
                r = (self.da["kalenica_gl"]["z"] - odst - sufit) / T30
                pas = box(-1e5, yk - r, 1e5, yk + r)
            else:
                xk = self.da["kalenica_skrzydla"]["x"]
                r = (self.da["kalenica_skrzydla"]["z"] - odst - sufit) / T30
                pas = box(xk - r, -1e5, xk + r, 1e5)
            a, b = p.intersection(pas), p.difference(pas)
            out += [(a, lambda x, y: sufit)] if not a.is_empty else []
            out += [(b, fz)] if not b.is_empty else []
        return pryzma(out, z0, mat, nazwa)

    # ------------------------------------------------------------ rzut: mury i pomieszczenia
    def mury(self, kond, co="rdzen", klasy=None):
        return unary_union([box(*r) for s in self.sciany.values() if s["kond"] == kond and (klasy is None or s["klasa"] in klasy) for r in s.get(co, [])])

    def otwor_pelny(self, o):
        """Otwór przez całą grubość ściany z tynkiem i ociepleniem."""
        x0, y0, x1, y1 = o["rect"]
        s = o["strona"]
        a, b = 400, 60
        if o["pom"] in ("1.13",) and "D4" not in str(o.get("uwagi")) and s in ("N", "S") and y1 - y0 < 300:
            a = 160
        return {"W": box(x0 - a, y0, x1 + b, y1), "E": box(x0 - b, y0, x1 + a, y1), "S": box(x0, y0 - a, x1, y1 + b), "N": box(x0, y0 - b, x1, y1 + a),
                "H": box(x0, y0 - 160, x1, y1 + 160), "V": box(x0 - 160, y0, x1 + 160, y1)}[s]

    @cached_property
    def pomieszczenia(self):
        """Wielokąty w świetle tynków. Strefa pilotażu — z architektura.yaml, pozostałe liczone ze ścian."""
        out = {}
        for kond in (0, 1):
            p = {k: v for k, v in self.d["pomieszczenia"].items() if int(k[0]) - 1 == kond}
            gk = unary_union([box(*r) for s in self.sciany.values() if s["kond"] == kond and s["klasa"] == "gk" for r in s["rdzen"]])
            mur = self.mury(kond, klasy=("zewn", "nosna", "dzialowa", "komin"))
            mur = unary_union([mur] + [box(*o["rect"]) for o in self.otwory.values() if o["kond"] == kond]).buffer(self.tyn, join_style="mitre")
            if kond:                                                       # komin na piętrze
                mur = unary_union([mur] + [box(*r).buffer(self.tyn, join_style="mitre") for r in self.da["komin"]["rdzen"]])
            zam = unary_union([mur, gk, self.mury(kond, "ociep"), self.mury(kond, "wewn").buffer(20, join_style="mitre")] + ([LineString([(a, b), (c, d)]).buffer(.5, cap_style="flat") for a, b, c, d in self.d["granice"]] if kond == 0 else []))
            wolne = wiel(box(-1000, -18500, 18800, 900).difference(zam))
            for k, v in p.items():
                if k in self.m.pom:
                    out[k] = self.m.pom[k]
                    continue
                q = [g for g in wolne if g.contains(Point(v["punkt"]))]
                if not q or q[0].area > 8e7:
                    raise ValueError(f"pomieszczenie {k}: obszar niezamknięty")
                out[k] = q[0].buffer(.5, join_style="mitre").simplify(1)
        return out

    def bryla_pomieszczenia(self, k):
        v, p = self.d["pomieszczenia"][k], self.pomieszczenia[k]
        if k[0] == "1":
            return wyciag(p, 0, v["wys"], "Ś1", nazwa=k)
        z0 = self.rz["posadzka_pietra"]
        return self.pod_dachem(p, z0, self.da["grubosc_pion"], "Ś1", sufit=z0 + v["wys"] if v["wys"] < 9000 else None, nazwa=k)

    # ------------------------------------------------------------ bryły elementów
    @cached_property
    def rdzenie_zelbetowe(self):
        """Suma trzpieni w rzucie na kondygnację — wycinana z murów, żeby bryły się nie nakładały."""
        return [unary_union([box(*q) for r in self.d["trzpienie"][n].values() for q in (r if isinstance(r[0], list) else [r])]) for n in ("parter", "pietro")]

    def _powloka(self, k):
        """Ocieplenie z wyprawą w rzucie, bez części zajętych przez ściany opisane wcześniej (naroża bez nakładania)."""
        if not hasattr(self, "_pow"):
            self._pow, zaj = {}, {0: Polygon(), 1: Polygon()}
            tz = self.m.ar["warstwy"]["tynk_zewn"]
            for q, s in self.sciany.items():
                if s["klasa"] != "zewn":
                    continue
                otw = [o for o in self.otwory.values() if o["kond"] == s["kond"] and self._w_scianie(o, s)]
                oc = unary_union([box(*r) for r in s.get("ociep", [])] + [self._pas_ociep(o, s) for o in otw if s.get("ociep")])
                g = oc.buffer(tz - s["kond"], join_style="mitre")
                g = g.difference(self._mur_kond(s["kond"])).difference(zaj[s["kond"]])
                g = unary_union([w for w in wiel(g) if w.area > 5e3])
                zaj[s["kond"]] = zaj[s["kond"]].union(g)
                self._pow[q] = g
        return self._pow.get(k, Polygon())

    def _mur_kond(self, kond):
        if not hasattr(self, "_mk"):
            self._mk = {}
        if kond not in self._mk:
            self._mk[kond] = unary_union([self.mury(kond, klasy=("zewn", "nosna", "dzialowa"))] + [box(*o["rect"]) for o in self.otwory.values() if o["kond"] == kond]).buffer(1, join_style="mitre")
        return self._mk[kond]

    def sciana(self, k):
        """(części bryły, dane ilościowe). Rdzeń z tynkiem i ocieplenie z wyprawą jako osobne części; trzpienie i nadproża parteru wycięte."""
        s, R = self.sciany[k], self.rz
        t, tz = self.tyn, self.m.ar["warstwy"]["tynk_zewn"]
        otw = [o for o in self.otwory.values() if o["kond"] == s["kond"] and self._w_scianie(o, s)]
        rd = unary_union([box(*r) for r in s["rdzen"]] + [box(*o["rect"]) for o in otw])
        oc = unary_union([box(*r) for r in s.get("ociep", [])] + [self._pas_ociep(o, s) for o in otw if s.get("ociep")]) if s.get("ociep") else Polygon()
        wn = unary_union([box(*r) for r in s.get("wewn", [])]) if s.get("wewn") else Polygon()
        if s["klasa"] == "gk":
            g = rd
        else:
            zewn = oc.buffer(.5) if not oc.is_empty else Polygon()
            g = rd.buffer(t, join_style="mitre").difference(zewn)
            inne = unary_union([box(*r) for q, v in self.sciany.items() if q != k and v["kond"] == s["kond"] and v["klasa"] != "gk" for r in v["rdzen"]])
            g = g.difference(inne)                                          # tynk nie wchodzi w sąsiedni mur
            g = g.difference(self.rdzenie_zelbetowe[s["kond"]])
            g = unary_union([w for w in wiel(g) if w.area > 800])
        cz = []
        if s["kond"] == 0:
            nd = [o for o in otw if o["z"][1] < R["strop"][0] - 60 and self._nadproze(o)]
            gn = unary_union([box(*o["rect"]) for o in nd])
            cz.append(wyciag(unary_union([w for w in wiel(g.difference(gn)) if w.area > 800]), 0, R["strop"][0], "Ś1" if s["klasa"] != "komin" else "SILIKAT", nazwa="mur z tynkiem"))
            for o in nd:
                if o["z"][0] > 50:
                    cz.append(wyciag(box(*o["rect"]).difference(self.rdzenie_zelbetowe[0]), 0, o["z"][0] + 10, "Ś1", nazwa="mur podokienny"))
            if not oc.is_empty:
                zewn = s["klasa"] == "zewn"
                a, b = (R["cokol_ocieplenia"], R["wierzch_ocieplenia_parteru"]) if zewn else (0, R["strop"][0])
                cz.append(wyciag(self._powloka(k) if zewn else oc, a, b, "TYNK_ZEWN" if zewn else "WELNA", nazwa="ocieplenie"))
            if not wn.is_empty:
                cz.append(wyciag(wn, 0, R["strop"][0], "WELNA", nazwa="ocieplenie od garażu"))
        else:
            z0 = R["strop"][1] if s["klasa"] in ("zewn", "nosna") else R["posadzka_pietra"]
            gr = s.get("gora")
            if k == "PZ6" and otw:
                # IFC: odejmowanie otworów O8 od złożonej siatki pod koszem
                # potrafi zostawić pełną ścianę. Rozdziel bryłę już u źródła.
                for pole, dol, od, mat in (
                    (g, z0, 400, "Ś1"),
                    (self._powloka(k).intersection(box(*self._obrys_dachu())),
                     R["wierzch_ocieplenia_parteru"], self.da["pokrycie_pion"] + 5, "TYNK_ZEWN"),
                ):
                    for o in otw:
                        pas = self.otwor_pelny(o)
                        fragment = pole.intersection(pas)
                        parapet, nad = o["z"]
                        if fragment.area > 1:
                            cz.append(wyciag(fragment, dol, parapet, mat, nazwa="podokiennik"))
                            cz.append(self.pod_dachem(fragment, nad, od, mat, nazwa="nad oknem"))
                        pole = pole.difference(pas)
                    cz.append(self.pod_dachem(pole, dol, od, mat, nazwa="pas międzyokienny"))
            elif gr == "kolanko":
                cz.append(wyciag(g, z0, R["wieniec_W2"][1], "Ś1", nazwa="mur z tynkiem"))
            elif gr == "sufit":
                cz.append(wyciag(g, z0, R["posadzka_pietra"] + R["sufit_pietra"], "GK", nazwa="obudowa GK"))
            elif isinstance(gr, (int, float)):
                cz.append(wyciag(g, z0, gr, "Ś1", nazwa="mur z tynkiem"))
            else:
                cz.append(self.pod_dachem(g, z0, 400 if s["klasa"] in ("zewn", "nosna") else self.da["grubosc_pion"], "GK" if s["klasa"] == "gk" else "Ś1", nazwa="mur z tynkiem"))
            if not oc.is_empty and not (k == "PZ6" and otw):
                cz.append(self.pod_dachem(self._powloka(k).intersection(box(*self._obrys_dachu())), R["wierzch_ocieplenia_parteru"], self.da["pokrycie_pion"] + 5, "TYNK_ZEWN", nazwa="ocieplenie"))
        dl = sum(max(r[2] - r[0], r[3] - r[1]) for r in s["rdzen"])
        gb = min(s["rdzen"][0][2] - s["rdzen"][0][0], s["rdzen"][0][3] - s["rdzen"][0][1])
        return [c for c in cz if c is not None], dict(dlugosc=dl, grubosc=gb, otwory=[o for o in self.otwory if self.otwory[o] in otw])

    def _obrys_dachu(self):
        a, b = self.da["obrys_gl"], self.da["obrys_skrzydla"]
        return min(a[0], b[0]) + 2, min(a[1], b[1]) + 2, max(a[2], b[2]) - 2, max(a[3], b[3]) - 2

    def _w_scianie(self, o, s):
        if s["klasa"] in ("gk", "komin"):
            return False
        b = box(*o["rect"])
        return sum(box(*r).buffer(3).intersection(b).area > 100 for r in s["rdzen"]) > 0 and self._gospodarz(o) is s

    def _gospodarz(self, o):
        """Ściana, do której należy otwór: największy wspólny bok z rdzeniem (grubość zgodna z otworem)."""
        key = id(o)
        if not hasattr(self, "_gk"):
            self._gk = {}
        if key not in self._gk:
            b = box(*o["rect"])
            naj = (0, None)
            for k, s in self.sciany.items():
                if s["kond"] != o["kond"] or s["klasa"] in ("gk", "komin"):
                    continue
                l = sum(box(*r).buffer(3, join_style="mitre").intersection(b).area for r in s["rdzen"])
                if l > naj[0] + 1:
                    naj = (l, s)
            self._gk[key] = naj[1]
        return self._gk[key]

    def _pas_ociep(self, o, s):
        """Ocieplenie ciągłe przez otwór (otwór wycina je później na swojej wysokości)."""
        x0, y0, x1, y1 = o["rect"]
        r = s["ociep"]
        k = o["strona"]
        if k in ("W", "E"):
            q = [a for a in r if (a[2] <= x0 + 5 if k == "W" else a[0] >= x1 - 5) and min(abs(a[1] - y1), abs(a[3] - y0)) < 120]
            return box(min(a[0] for a in q), y0, max(a[2] for a in q), y1) if q else Polygon()
        if k in ("N", "S"):
            q = [a for a in r if (a[3] <= y0 + 5 if k == "S" else a[1] >= y1 - 5) and min(abs(a[0] - x1), abs(a[2] - x0)) < 120]
            q = q or ([[0, y0 - 200, 0, y0]] if k == "S" else [[0, y1, 0, y1 + 200]] if s["klasa"] == "zewn" else [])
            return box(x0, max(a[1] for a in q), x1, min(a[3] for a in q)) if q else Polygon()
        return Polygon()

    def ramy(self, k):
        """Stolarka: rama, kwatery, szyby (okna) albo skrzydło z ościeżnicą (drzwi)."""
        o = self.otwory[k]
        x0, y0, x1, y1 = o["rect"]
        z0, z1 = o["z"]
        pion = o["strona"] in ("W", "E", "V")
        a, b = (y0, y1) if pion else (x0, x1)
        g0, g1 = (x0, x1) if pion else (y0, y1)
        cz = []

        def bx(u0, u1, zz0, zz1, d0, d1, mat, n, **kw):
            cz.append(pudlo(d0, d1, u0, u1, zz0, zz1, mat, nazwa=n, **kw) if pion else pudlo(u0, u1, d0, d1, zz0, zz1, mat, nazwa=n, **kw))
        if o["typ"] == "drzwi":
            zw, sz = o["skrzydlo"]["zawias"], o["skrzydlo"]["szer"]
            u = zw[1] if pion else zw[0]
            zn = 1 if u < (a + b) / 2 else -1
            lic = (zw[0] if pion else zw[1])
            w = 1 if lic > (g0 + g1) / 2 else -1
            for q0, q1 in ((a + 12, a + 52), (b - 52, b - 12)):
                bx(q0, q1, z0, z1 - 12, g0 - 12, g1 + 12, "F1", "ościeżnica")
            bx(a + 12, b - 12, z1 - 45, z1 - 5, g0 - 12, g1 + 12, "F1", "ościeżnica — nadproże")
            bx(a + 53, b - 53, z0 + 5, z1 - 47, lic - (20 if w > 0 else -20) - 20, lic - (20 if w > 0 else -20) + 20, "F1", "skrzydło", r=1)
            q = u + zn * (sz - 60)
            bx(q - 60, q + 60, z0 + 1040, z0 + 1055, lic + w * 12, lic + w * 55, "CHROM_CZ", "klamka", r=3)
            return cz
        if o["typ"] == "brama":
            m = (g0 + g1) / 2
            for i in range(4):
                h = (z1 - z0) / 4
                bx(a - 60, b + 60, z0 + i * h + 2, z0 + (i + 1) * h - 2, g0 - 45, g0 - 5, "GRAFIT", "segment bramy", r=1.5)
            return cz
        zewn = {"W": (g0, 1), "S": (g0, 1), "E": (g1, -1), "N": (g1, -1)}[o["strona"]]
        f0, f1 = sorted((zewn[0], zewn[0] + zewn[1] * 80))
        if o.get("trapez"):
            p = self.obrys_trapezu(o, 12)
            xs = x0 + (x1 - x0) * o["podzial"][0]
            for a1, b1 in ((x0, xs), (xs, x1)):
                sl = o.get("slemie") if a1 == xs else None               # stałe pole tylko pod częścią otwieraną
                for d0, d1 in (((0, sl), (sl, 9999)) if sl else ((0, 9999),)):
                    q = p.intersection(box(a1, d0, b1, d1))
                    cz.append(wyciag(q.difference(q.buffer(-70, join_style="mitre")), f0, f1, "WOODEC", "xz", nazwa="rama"))
                    cz.append(wyciag(q.buffer(-60, join_style="mitre"), (f0 + f1) / 2 - 14, (f0 + f1) / 2 + 14, "SZKLO", "xz", nazwa="pakiet szybowy"))
            return cz
        u, dl = a + 12, b - a - 24
        for i, p in enumerate(o["podzial"]):
            w0, w1 = u, u + dl * p
            u = w1
            r = 70
            pelne = o["typ"] == "drzwi_wej" and i == 1
            for (q0, q1), (zz0, zz1) in (((w0, w0 + r), (z0, z1 - 12)), ((w1 - r, w1), (z0, z1 - 12)), ((w0 + r, w1 - r), (z0, z0 + r)), ((w0 + r, w1 - r), (z1 - 12 - r, z1 - 12))):
                bx(q0, q1, zz0, zz1, f0 + 4 * i, f1 - 4 * i, "WOODEC", "rama", r=2)
            if o.get("slemie"):                                      # stałe pole na dole, skrzydło nad słupkiem poziomym
                bx(w0 + r, w1 - r, o["slemie"] - r, o["slemie"] + r, f0 + 4 * i, f1 - 4 * i, "WOODEC", "ślemię", r=2)
            m = (f0 + f1) / 2
            bx(w0 + r - 12, w1 - r + 12, z0 + r - 12, z1 - r, m - (30 if pelne else 14), m + (30 if pelne else 14), "F2" if pelne else "SZKLO", "skrzydło pełne" if pelne else "pakiet szybowy")
        return cz

    def okno_dachowe(self, k):
        o = self.d["okna_dachowe"][k]
        g, f = self.polacie[o["polac"]]
        p = box(*o["rect"])
        w = p.buffer(-60, join_style="mitre")
        r = pryzma([(p.buffer(-3, join_style="mitre").difference(w), lambda x, y: f(x, y) + 40)], [lambda x, y: f(x, y) - 110], "GRAFIT", "rama okna dachowego")
        s = pryzma([(w, lambda x, y: f(x, y) + 15)], [lambda x, y: f(x, y) - 15], "SZKLO", "pakiet szybowy")
        return [r, s]

    # ------------------------------------------------------------ stropy, dach, fundamenty
    @cached_property
    def obrys_stropu(self):
        mur = self.mury(0, klasy=("zewn", "nosna"))
        p = unary_union([self.pomieszczenia[k].buffer(400, join_style="mitre") for k in self.pomieszczenia if k[0] == "1"])
        rd = unary_union([mur] + [box(*o["rect"]) for o in self.otwory.values() if o["kond"] == 0])
        pelny = unary_union([Polygon(q.exterior) for q in wiel(unary_union([rd, unary_union([self.pomieszczenia[k] for k in self.pomieszczenia if k[0] == "1"]).buffer(130, join_style="mitre").intersection(p)]))])
        zew = unary_union([Polygon(q.exterior) for q in wiel(rd.buffer(5, join_style="mitre").buffer(-5, join_style="mitre"))])
        return unary_union([zew, pelny.intersection(zew), *[box(*r) for r in self.d["strop_wystep"]]]).buffer(1, join_style="mitre").buffer(-1, join_style="mitre").simplify(2)

    def strop(self):
        return [wyciag(self.obrys_stropu.difference(box(*self.d["strop_otwor"])), *self.rz["strop"], "ZELBET", nazwa="płyta 20 cm")]

    def warstwy_pietra(self):
        """Warstwy posadzki piętra (P3) w obrębie pomieszczeń piętra."""
        wn = unary_union([self.pomieszczenia[k] for k in self.pomieszczenia if k[0] == "2"] + [self._za_gk()]).difference(box(*self.d["strop_otwor"])).difference(unary_union([box(*b["rect"]) for b in self.d["belki"].values() if b["z"][1] > 3000]).buffer(5))
        return [wyciag(wn, 3000, 3140, "EPS", nazwa="EPS 14 cm"), wyciag(wn, 3140, 3210, "ZELBET", nazwa="wylewka 7 cm"), wyciag(wn, 3210, 3230, "P3", nazwa="wykończenie 2 cm")]

    def _za_gk(self):
        """Przestrzeń instalacyjna za ściankami kolankowymi."""
        return unary_union([box(2785, -4604, 7665, -3934), box(7815, -4604, 12165, -3934), box(12315, -4604, 17475, -3934), box(9425, -17155, 10110, -12350), box(16806, -17155, 17475, -12832)])

    def plyta_gruntowa(self):
        """Podłoga na gruncie P1/P2 w obrębie parteru (warstwy wg PB)."""
        wn = unary_union([p.buffer(16, join_style="mitre") for k, p in self.pomieszczenia.items() if k[0] == "1"]).buffer(150, join_style="mitre").buffer(-150, join_style="mitre")
        wn = wn.difference(self.mury(0, klasy=("zewn", "nosna")).buffer(1))
        return [wyciag(wn, -391, -291, "ZELBET", nazwa="chudy beton 10 cm"), wyciag(wn, -291, -90, "EPS", nazwa="EPS 100 20 cm"), wyciag(wn, -90, -20, "ZELBET", nazwa="wylewka z ogrzewaniem 7 cm")]

    def posadzki(self):
        """Wykończenie 2 cm na pomieszczenie (strefa dzienna ma własne posadzki w modelu pilotażu)."""
        return {k: wyciag(p, -20, 0, self.d["pomieszczenia"][k]["posadzka"], nazwa="posadzka") for k, p in self.pomieszczenia.items() if k[0] == "1" and k not in self.m.pom}

    def polac(self, k):
        """Pokrycie połaci: od wierzchu blachy do wierzchu krokwi."""
        g, f = self.polacie[k]
        return pryzma([(g, f)], [lambda x, y: f(x, y) - self.da["pokrycie_pion"]], "DACH", f"połać {k}")

    def podsufitka(self, k):
        """Wełna 10 cm + GK pod krokwiami, w świetle ścian zewnętrznych piętra."""
        g, f = self.polacie[k]
        wn = unary_union([box(2785, -13035, 17475, -3934), box(9425, -17155, 17475, -13035)])
        p = g.intersection(wn).difference(unary_union([box(*o["rect"]) for o in self.d["okna_dachowe"].values()])).difference(unary_union([box(*r).buffer(20) for r in self.da["komin"]["rdzen"]]))
        sc = unary_union([box(*r).buffer(self.tyn, join_style="mitre") for s in self.sciany.values() if s["kond"] == 1 and s.get("gora") == "dach" and s["klasa"] in ("nosna",) for r in s["rdzen"]])
        p = p.difference(sc)
        return pryzma([(q, lambda x, y: f(x, y) - 400) for q in wiel(p)], [lambda x, y: f(x, y) - self.da["grubosc_pion"]] * len(wiel(p)), "GK", f"ocieplenie 10 cm + GK, {k}")

    def sufity(self):
        """Sufit podwieszany 2,50 w 2.01–2.05 — tylko tam, gdzie połać jest wyżej."""
        z = self.rz["posadzka_pietra"] + self.rz["sufit_pietra"]
        out = {}
        for k in ("2.01", "2.02", "2.03", "2.04", "2.05"):
            p = self.pomieszczenia[k]
            r = (self.da["kalenica_gl"]["z"] - self.da["grubosc_pion"] - z) / T30
            yk = self.da["kalenica_gl"]["y"]
            rs = (self.da["kalenica_skrzydla"]["z"] - self.da["grubosc_pion"] - z) / T30
            q = unary_union([p.intersection(box(-1e5, yk - r, 1e5, yk + r)), p.intersection(unary_union([self.polacie["DW"][0], self.polacie["DE"][0]])).intersection(box(13450 - rs, -1e5, 13450 + rs, 1e5))])
            q = unary_union([w for w in wiel(q) if w.area > 2e5])
            if not q.is_empty:
                out[k] = wyciag(q, z, z + 13, "GK", nazwa="sufit GK 12,5")
        return out

    def krokwie(self):
        """Więźba wg K-4: [(oznaczenie, typ, część)]."""
        K = self.da["krokwie"]
        yk, xk = self.da["kalenica_gl"]["y"], self.da["kalenica_skrzydla"]["x"]
        x0, y0, x1, y1 = self.da["obrys_gl"]
        a0, b0, a1, b1 = self.da["obrys_skrzydla"]
        yw = yk - (self.da["kalenica_gl"]["z"] - self.da["kalenica_skrzydla"]["z"]) / T30
        pk = self.da["pokrycie_pion"]
        out = []

        def belka(ozn, p, q, b, h, f):
            """Krokiew w rzucie p→q, szerokość b, wysokość h (prostopadle do połaci); wierzch = spód pokrycia."""
            L = math.dist(p, q)
            if L < 250:
                return
            n = ((q[1] - p[1]) / L * -b / 2, (q[0] - p[0]) / L * b / 2)
            dz = h / math.cos(math.radians(30)) if ozn != "KK-1" else h / math.cos(math.atan(T30 / math.sqrt(2)))
            V = []
            for d in (dz, 0):
                for pt, s in ((p, -1), (q, -1), (q, 1), (p, 1)):
                    V.append((pt[0] + s * n[0], pt[1] + s * n[1], f(*pt) - pk - d))
            F = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
            c = Czesc(V, F, "DREWNO", ozn)
            v = c.V[c.F]
            if np.einsum("ij,ij->i", v[:, 0], np.cross(v[:, 1], v[:, 2])).sum() < 0:
                c.F = c.F[:, ::-1]
            out.append((ozn, c))
        ok = [box(*o["rect"]).buffer(45) for o in self.d["okna_dachowe"].values()] + [unary_union([box(*r) for r in self.da["komin"]["rdzen"]]).buffer(60, join_style="mitre")]

        def odcinki(p, q):
            g = LineString([p, q])
            for o in ok:
                g = g.difference(o)
            return [(tuple(s.coords[0]), tuple(s.coords[-1])) for s in getattr(g, "geoms", [g]) if not s.is_empty]
        for x in K["K-1"]["x"]:
            for p, q in odcinki((x, yk + 5), (x, y1 - 20)):
                belka("K-1", p, q, K["K-1"]["b"], K["K-1"]["h"], self.z_gl)
            ye = y0 + 20 if x < a0 else max(y0 + 20, yw - abs(x - xk) + 120)
            for p, q in odcinki((x, yk - 5), (x, ye)):
                belka("K-1", p, q, K["K-1"]["b"], K["K-1"]["h"], self.z_gl)
        for y in K["K-2"]["y"]:
            r = yw - y - 120 if y > y0 else xk - a0 - 20
            for s in (-1, 1):
                for p, q in odcinki((xk + s * 5, y), (xk + s * min(r, xk - a0 - 20), y)):
                    belka("K-2", p, q, K["K-2"]["b"], K["K-2"]["h"], self.z_skr)
        for o in self.d["okna_dachowe"].values():                            # wymiany tam, gdzie okno przecina krokiew (K-4)
            ox0, oy0, ox1, oy1 = o["rect"]
            gl = o["polac"] in ("DN", "DS")
            u0, u1, v0, v1 = (ox0, ox1, oy0, oy1) if gl else (oy0, oy1, ox0, ox1)
            k = K["K-1" if gl else "K-2"]
            L = sorted(k["x" if gl else "y"])
            if any(u0 - k["b"] / 2 < q < u1 + k["b"] / 2 for q in L):
                a, b = max(q for q in L if q <= u0 - k["b"] / 2) + k["b"] / 2, min(q for q in L if q >= u1 + k["b"] / 2) - k["b"] / 2
                for v in (v0 - 45 - k["b"] / 2, v1 + 45 + k["b"] / 2):
                    belka("WM-1", *(((a, v), (b, v)) if gl else ((v, a), (v, b))), k["b"], k["h"], self.z_gl if gl else self.z_skr)
        for s in (-1, 1):
            belka("KK-1", (xk, yw), (xk + s * (yw - y0), y0), K["KK-1"]["b"], K["KK-1"]["h"], self.z_gl)
        for x in K["K-1"]["x"]:                                             # jętki 2 × 5 × 18 (K-4: długość 4,39 m → spód +5,76)
            zd, zg = 5762, 5942
            ykk = yw - abs(x - xk) if x > a0 else -1e6                      # na skrzydle jętka kończy się przy krokwi koszowej (K-4)
            r = lambda z: (self.da["kalenica_gl"]["z"] - pk - z) / T30
            pr = Polygon([(yk - r(zd), zd), (yk + r(zd), zd), (yk + r(zg), zg), (yk - r(zg), zg)])
            pr = pr.intersection(box(ykk, 0, 1e5, 1e5))
            h = K["K-1"]["b"] / 2
            out += [("J-1", wyciag(pr, x + a, x + b, "DREWNO", "yz", nazwa="J-1")) for a, b in ((-h - 50, -h), (h, h + 50))]
        p = self.da["platew"]
        zt = self.da["kalenica_gl"]["z"] - pk - 235
        out.append(("Pł-1", pudlo(*p["x"], p["y"] - p["b"] / 2, p["y"] + p["b"] / 2, zt - p["h"], zt, "DREWNO", nazwa="Pł-1")))
        w = self.da["murlaty"]
        for xa, ya, xb, yb in w["linie"]:
            h, z = w["b"] / 2, self.rz["wieniec_W2"][1]
            out.append(("MR-1", pudlo(min(xa, xb) - (h if xa == xb else 0), max(xa, xb) + (h if xa == xb else 0), min(ya, yb) - (h if ya == yb else 0), max(ya, yb) + (h if ya == yb else 0), z, z + w["h"], "DREWNO", nazwa="MR-1")))
        for oz, L in self.da["slupki"].items():
            b = 70 if oz == "Sd-1" else 60
            for x, y in L:
                z0 = self.rz["wieniec_W2_srodek"][1] if oz == "Sd-1" else self.rz["strop"][1]
                z1 = zt - p["h"] if oz == "Sd-1" else self.z_dach(x, y) - pk - 260
                if z1 - z0 > 80:
                    out.append((oz, pudlo(x - b, x + b, y - b, y + b, z0, z1, "DREWNO", nazwa=oz)))
        return out

    def stropodach(self):
        """Stropodach garażu D2: kliny styropianu + papa, spadki 5 % do krawędzi wsch. i zach."""
        g = self.da["stropodach_garazu"]
        xa, xb = g["x"]
        sr = (xa + xb) / 2
        p = unary_union([box(*r) for r in g["wewn"]])
        f1, f2 = (lambda x, y: g["najnizej"] + (x - xa) * g["spad"]), (lambda x, y: g["najnizej"] + (xb - x) * g["spad"])
        return [pryzma([(p.intersection(box(-1e5, -1e5, sr, 1e5)), f1), (p.intersection(box(sr, -1e5, 1e5, 1e5)), f2)], self.rz["strop"][1], "PAPA", "stropodach D2")]

    def attyka(self):
        g = unary_union([box(*r) for r in self.da["attyka"]["sc"]])
        zew = unary_union([box(-340, -340, 240, 340), box(-340, -9900, 240, 340), box(-340, -240, 8080, 340), box(7500, -3479, 8080, 340), box(-340, -9900, 2330, -9320)])
        return [wyciag(g, self.rz["sciana_Sc"][0], self.rz["sciana_Sc"][1], "ZELBET", nazwa="Sc-0.1"), wyciag(zew, self.rz["sciana_Sc"][1], self.da["attyka"]["wierzch"], "GRAFIT", nazwa="obróbka attyki"),
                wyciag(zew.difference(g.buffer(1, join_style="mitre")).difference(unary_union([box(-345, -9905, -115, 345), box(-345, 115, 8085, 345), box(7855, -3679, 8085, 345), box(-345, -9905, 2335, -9675)])), self.rz["strop"][1], self.rz["sciana_Sc"][1], "EPS", nazwa="ocieplenie attyki od wewn.")]

    def komin(self):
        r = self.da["komin"]["rdzen"]
        g = unary_union([box(*q) for q in r])
        szyb = unary_union([Point(13260, -12009).buffer(100), box(13130, -11760, 13390, -11560)])
        dol = box(*self.m.ar["sciany"]["SW20"]["rdzen"][0])
        return [wyciag(dol.difference(Point(13260, -12049).buffer(100)), 2800, 3000, "SILIKAT", nazwa="komin w stropie"), wyciag(g.difference(szyb), 3000, self.da["komin"]["wierzch"], "SILIKAT", nazwa="komin"),
                wyciag(g.buffer(50, join_style="mitre").difference(szyb), self.da["komin"]["wierzch"], self.da["komin"]["wierzch"] + 60, "GRAFIT", nazwa="czapa")]

    def fundamenty(self):
        """[(oznaczenie, rodzaj, części)]: stopy, ławy (bez części wspólnych ze stopami), ściany fundamentowe z wieńcem."""
        z0, z1 = self.rz["lawa"]
        out, zaj = [], Polygon()
        for k, r in self.d["fundamenty"]["stopy"].items():
            out.append((k, "stopa", [wyciag(box(*r), z0, z1, "ZELBET", nazwa=k)]))
            zaj = zaj.union(box(*r))
        for k, rr in self.d["fundamenty"]["lawy"].items():
            g = unary_union([box(*r) for r in rr]).difference(zaj)
            zaj = zaj.union(g)
            g = unary_union([q for q in wiel(g) if q.area > 1e4])
            out.append((k, "ława", [wyciag(g, z0, z1, "ZELBET", nazwa=k)]))
        mur = unary_union([self.mury(0, klasy=("zewn", "nosna"))] + [box(*o["rect"]) for o in self.otwory.values() if o["kond"] == 0 and self._gospodarz(o) is not None and self._gospodarz(o)["klasa"] in ("zewn", "nosna")]).buffer(2, join_style="mitre").buffer(-2, join_style="mitre").difference(self.rdzenie_zelbetowe[0])
        out.append(("SC2", "ściana fundamentowa", [wyciag(mur, *self.rz["sciana_fund"], "SILIKAT", nazwa="bloczek betonowy 24 cm")]))
        out.append(("WF-1", "wieniec fundamentowy", [wyciag(mur, *self.rz["wieniec_fund"], "ZELBET", nazwa="wieniec WF-1 24 × 25")]))
        out.append(("SC1", "ściana cokołowa", [wyciag(mur, self.rz["wieniec_fund"][1], 0, "SILIKAT", nazwa="bloczek betonowy 24 cm")]))
        return out

    NW = {"O1": "Nw/170/24", "O5": "Nw/276/24", "O6": "Nw/300/24", "O7": "Nw/100/24", "O11": "Nw/92/24"}

    def _nadproze(self, o):
        return o.get("nadproze") or self.NW.get(next(k for k, v in self.otwory.items() if v is o))

    def obrys_trapezu(self, o, d=0):
        """Otwór trapezowy w płaszczyźnie elewacji (x, z); d — odsunięcie do wewnątrz."""
        x0, _, x1, _ = o["rect"]
        z0 = o["z"][0]
        p = Polygon([(x0, z0), (x1, z0), (x1, z0 + o["trapez"][1]), (x0, z0 + o["trapez"][0])])
        return p.buffer(-d, join_style="mitre") if d else p

    def nadproza(self):
        """Nadproża Nw wg K-2/K-3: belka nad otworem; na parterze do spodu stropu, na piętrze 25 cm (wysokość do potwierdzenia z rysunkiem zbrojeniowym)."""
        out = []
        for k, o in self.otwory.items():
            n = self._nadproze(o)
            if not n:
                continue
            x0, y0, x1, y1 = o["rect"]
            if o.get("trapez"):                                              # nadproże skośne nad oknem trapezowym
                p = self.obrys_trapezu(o)
                a, b = o["z"][0] + o["trapez"][0], o["z"][0] + o["trapez"][1]
                out.append((f"{n} ({k})", k, [wyciag(Polygon([(x0, a), (x1, b), (x1, b + 250), (x0, a + 250)]), y0, y1, "ZELBET", "xz", nazwa=n)]))
                continue
            z0 = o["z"][1]
            z1 = self.rz["strop"][0] if o["kond"] == 0 else z0 + 250
            if z1 - z0 < 60:
                continue
            out.append((f"{n} ({k})", k, [pudlo(x0, x1, y0, y1, z0, z1, "ZELBET", nazwa=n)]))
        return out
