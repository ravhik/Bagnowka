# -*- coding: utf-8 -*-
"""Obliczenia oświetlenia strefy z danych nadrzędnych: metoda punktowa (rozsył cos^m z kąta połówkowego, lampy liniowe jako szereg źródeł)
+ składowa odbita metodą sfery całkującej osobno dla każdego pomieszczenia. Ten sam model co w zaakceptowanym E4B — wynik ma być zgodny."""
import math

import numpy as np
import yaml
from shapely.geometry import Point

from . import sciezki as S


class Oswietlenie:
    def __init__(self, m):
        self.m = m
        self.w = yaml.safe_load((S.DANE / "wymagania.yaml").read_text(encoding="utf-8"))["oswietlenie"]
        self.MF, self.RHO, self.H = self.w["wsp_utrzymania"], self.w["wsp_odbicia"], m.H
        pl = m.el("K-PLYTA").xyz
        self.okap = [dict(id="okap", xy=[pl[0] + 55, pl[1] + d], z=1560, lm=250, rozsyl=90) for d in (150, -150)]       # LED okapu 2 × 250 lm

    @staticmethod
    def _m(kat):
        return math.log(.5) / math.log(math.cos(math.radians(kat / 2)))

    def zrodla(self, o, p=1.0):
        x, y = o["xy"]
        if o["id"] == "okap" or o["typ"].startswith(("OSW-DL", "OSW-SPOT")):
            m = self._m(o["rozsyl"])
            ax = (0, 0, -1)
            if o.get("cel"):
                d = np.array(o["cel"], float) - np.array([x, y, o["z"]], float)
                ax = tuple(d / np.linalg.norm(d))
            return [(x, y, o["z"] - (0 if o["id"] == "okap" else 72), p * o["lm"] * (m + 1) / (2 * math.pi), m, ax)]
        dl = {"OSW-LIN-160": 1600, "OSW-LIN-150": 1500, "OSW-LIN-130": 1300, "OSW-TUBA-140": 1400, "OSW-TUBA-130": 1300, "OSW-KLOSZ-60": 470, "OSW-NAT-56": 560}[o["typ"]]
        m = {"OSW-LIN-160": 1.2, "OSW-LIN-150": 2.0, "OSW-LIN-130": 1.2, "OSW-TUBA-140": 1.2, "OSW-TUBA-130": 1.2, "OSW-KLOSZ-60": 1.1, "OSW-NAT-56": 1.0}[o["typ"]]
        a = math.radians(o["rot"])
        n = 12
        I0 = p * o["lm"] * (m + 1) / (2 * math.pi) / n
        return [(x + (k + .5 - n / 2) * dl / n * math.cos(a), y + (k + .5 - n / 2) * dl / n * math.sin(a), o["z"], I0, m, (0, 0, -1)) for k in range(n)]

    def strumien(self, pom, poz):
        f = sum((o["lm"] + o.get("gora", 0)) * poz.get(o["id"], 1.0) for o in self.m.inst["oprawy"] if o["pom"] == pom)
        for l in self.m.inst["led"]:
            if l["pom"] == pom:
                f += sum(math.dist(a, b) for a, b in l["linie"]) / 1000 * l["lm_m"] * poz.get(l["id"], 1.0) * .7
        return f

    def odbita(self, pom, poz):
        p = self.m.pom[pom]
        A = 2 * p.area / 1e6 + p.length / 1000 * self.H / 1000
        return self.MF * self.RHO * self.strumien(pom, poz) / (A * (1 - self.RHO))

    def pozioma(self, X, Y, z, poz):
        E = np.zeros_like(X, dtype=float)
        op = self.m.inst["oprawy"] + (self.okap if poz.get("Ku1b", 1.0) > 0 else [])
        for o in op:
            p = poz.get(o["id"], 1.0)
            if p <= 0:
                continue
            for x, y, zs, I0, m, ax in self.zrodla(o, p):
                h = (zs - z) / 1000
                if h <= 0:
                    continue
                dx, dy = (X - x) / 1000, (Y - y) / 1000
                d = np.sqrt(dx * dx + dy * dy + h * h)
                cg = np.clip((dx * ax[0] + dy * ax[1] - h * ax[2]) / d, 0, None)
                E += self.MF * I0 * cg ** m * h / d ** 3
        return E

    def strefy(self, scena):
        poz = self.m.inst["sceny"][scena]
        cele = self.w["sceny_cele"].get(scena) if scena in self.w["sceny_cele"] else {}
        out = []
        for n, pom, r, z, Em, U0 in self.w["strefy"]:
            if r == "polwysep":                                              # wolna część blatu zależy od wariantu
                r = self.m.polwysep_wolny
            X, Y = np.meshgrid(np.arange(r[0] + 50, r[2], 100.), np.arange(r[1] + 50, r[3], 100.))
            E = self.pozioma(X, Y, z, poz) + self.odbita(pom, poz)
            c = (Em, U0) if cele is None else (cele or {}).get(n)
            em, u = float(E.mean()), float(E.min() / E.mean())
            out.append(dict(strefa=n, pom=pom, z=z, Em=round(em), U0=round(u, 2), cel=c, ok=None if c is None else em >= c[0] * .97 and u >= c[1] - .005))
        return out

    def izoluksy(self, scena, z=750, krok=100, poziomy=(50, 100, 200, 300, 500)):
        """Linie równego natężenia [(poziom, [(x, y)…])] na płaszczyźnie z."""
        from matplotlib import pyplot as plt
        poz = self.m.inst["sceny"][scena]
        xs, ys = np.arange(2650, 13450, krok), np.arange(-17300, -8560, krok)
        X, Y = np.meshgrid(xs, ys)
        E = self.pozioma(X, Y, z, poz)
        for p, g in self.m.pom.items():
            if p == "1.13":
                continue
            M = np.array([[g.contains(Point(x, y)) for x in xs] for y in ys])
            E[M] += self.odbita(p, poz)
        W = np.array([[any(self.m.pom[p].buffer(5).contains(Point(x, y)) for p in ("1.09", "1.10", "1.11")) for x in xs] for y in ys])
        E = np.where(W, E, np.nan)
        c = plt.figure().gca().contour(X, Y, E, levels=list(poziomy))
        out = [(lv, seg) for lv, ss in zip(c.levels, c.allsegs) for seg in ss if len(seg) > 5]
        plt.close("all")
        return out
