# -*- coding: utf-8 -*-
"""Scenariusze użytkowania: najszersza droga między dwoma miejscami przy zadanych otwartych drzwiach i stojących osobach.
Droga = ścieżka, której najwęższe miejsce jest możliwie szerokie (siatka 25 mm, odległość do najbliższej przeszkody). Wynik w cm — szerokość w najwęższym miejscu i jego położenie.

Progi (szerokość barków P95 mężczyzny ok. 53 cm; ergonomia-wnetrz/references): ≥ 90 wygodnie, 75–90 z tacą lub zakupami, 60–75 jedna osoba z wolnymi rękami, 45–60 bokiem, < 45 zablokowane."""
import math

import numpy as np
import shapely
from shapely import affinity
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

KROK = 25
OBSZAR = (2600, -13200, 10600, -6980)
PROGI = [(90, "wygodnie"), (75, "z tacą lub zakupami"), (60, "jedna osoba"), (45, "tylko bokiem"), (0, "zablokowane")]


def ocena(w):
    return next(n for p, n in PROGI if w >= p)


def osoba(x, y, rot=0, szer=520, gl=300):
    """Stojąca osoba z góry (elipsa 52 × 30 cm); rot jak w wyposażeniu: 0 — twarzą na płd."""
    return affinity.rotate(affinity.scale(Point(x, y).buffer(1, 24), szer / 2, gl / 2), rot, origin=(x, y))


def siedzi(x, y, rot=0):
    """Osoba siedząca na hokerze albo krześle: tułów + nogi pod blatem — obrys 50 × 55 cm."""
    return affinity.rotate(box(x - 250, y - 275, x + 250, y + 275), rot, origin=(x, y))


def droga(przeszkody, a, b, obszar=OBSZAR, krok=KROK):
    """(szerokość najwęższego miejsca [cm], punkt [mm]) najszerszej drogi a → b."""
    g = unary_union(przeszkody).simplify(3)
    x = np.arange(obszar[0] + krok / 2, obszar[2], krok)
    y = np.arange(obszar[1] + krok / 2, obszar[3], krok)
    X, Y = np.meshgrid(x, y)
    P = shapely.points(X.ravel(), Y.ravel())
    shapely.prepare(g)
    w = ~shapely.contains(g, P)
    D = np.zeros(len(P))
    D[w] = shapely.distance(P[w], g)
    nx, ny = len(x), len(y)

    def idx(p):
        return int(np.clip((p[1] - obszar[1]) / krok, 0, ny - 1)) * nx + int(np.clip((p[0] - obszar[0]) / krok, 0, nx - 1))
    ia, ib = idx(a), idx(b)
    # punkt startu i celu mogą stać blisko przeszkody — liczy się droga, więc ich otoczenie (20 cm) dostaje co najmniej własny prześwit
    r = np.full(len(P), -1, dtype=np.int64)

    def korzen(i):
        while r[i] != i:
            r[i] = r[r[i]]
            i = r[i]
        return i
    for i in np.argsort(-D, kind="stable"):
        if D[i] <= 0:
            return 0.0, None
        r[i] = i
        c = i % nx
        for j in ((i - 1) if c else -1, (i + 1) if c < nx - 1 else -1, i - nx, i + nx):
            if 0 <= j < len(P) and r[j] >= 0:
                q, s = korzen(i), korzen(j)
                if q != s:
                    r[s] = q
        if r[ia] >= 0 and r[ib] >= 0 and korzen(ia) == korzen(ib):
            return round(2 * D[i] / 10, 1), (float(X.ravel()[i]), float(Y.ravel()[i]))
    return 0.0, None


def skrzydlo(os, dl, kat, grub=40, strona=1):
    """Skrzydło drzwi w rzucie: oś (x, y), długość, kąt kierunku skrzydła [° od +x], grubość po stronie `strona` (±1)."""
    a = math.radians(kat)
    u, n = (math.cos(a), math.sin(a)), (-math.sin(a) * strona, math.cos(a) * strona)
    p = [(os[0] + u[0] * s + n[0] * t, os[1] + u[1] * s + n[1] * t) for s, t in ((0, 0), (dl, 0), (dl, grub), (0, grub))]
    return Polygon(p)


# ---------------------------------------------------------------- katalog scenariuszy rodziny pięcioosobowej
HOL, HOL_N, KUCHNIA, SPIZ, TARAS, SALON = (10250, -10700), (10900, -9300), (3900, -11500), (4950, -8150), (6480, -12850), (10900, -13350)
OB_DUZY = (2600, -14000, 11500, -6980)


class Scenariusze:
    """Buduje przeszkody z modelu (meble, zabudowa, ściany) i liczy drogi w stanach z życia: ludzie przy urządzeniach, otwarte drzwi, zajęte krzesła."""

    def __init__(self, m):
        from . import kinematyka
        self.m = m
        self.R = {(i, n): f for i, n, _r, _o, f in kinematyka.ruchy(m)}
        ruchome = ("K-HOKER", "J-KRZ", "J-STOL", "K-O6", "D-", "Z-ROBOT")
        cz = []
        for e in m.elementy:
            if e.grupa not in ("zabudowa", "wyposazenie", "stolarka") or e.pom not in ("1.09", "1.10", "1.11", "1.13") or e.id.startswith(ruchome) or e.id == "KB-2":
                continue
            for c in e.czesci:
                lo, hi = c.bbox()
                if lo[2] < 1900 and hi[2] > 120 and max(hi[0] - lo[0], hi[1] - lo[1]) > 15:
                    cz.append(c.sylwetka("z"))
        self.baza = [unary_union(cz).buffer(0), m.obrys_scian(1100)]
        ob = lambda i: m.el(i).ob.obrys("z")
        self.hok = [(ob(f"K-HOKER{i}"), m.el(f"K-HOKER{i}").xyz) for i in (1, 2, 3)]
        self.krz = [ob(f"J-KRZ{i}") for i in range(1, 7)]
        self.stol = ob("J-STOL")
        self.swieta = next(w for w in m.wy if w["id"] == "J-STOL").get("rozlozenie", {}).get("przesun", 0)
        self.klapa = m.el("K-PIEK").typ == "AGD-PIEK-60"
        self.drzwi_kat = next(q for q in m.zb["ciagi"]["KB"]["moduly"] if q["id"] == "KB-2")["drzwi"]["kat"]

    def rzut(self, k, t=1.0):
        return unary_union([c.sylwetka("z") for c in self.R[k](t)])

    def stan(self, drzwi=None, piekarnik=False, lodowka=False, zmywarka=False, osoby=(), hokery=True, jedza=False, siedza_hok=0, rozlozony=False, szczyt=False, szafy=()):
        """drzwi: None (zamknięte) | "90" | "max"."""
        o = list(self.baza)
        o.append(self.rzut(("KB-2", 0), 0 if drzwi is None else 90 / self.drzwi_kat if drzwi == "90" else 1.0))
        if piekarnik:
            o.append(self.rzut(("K-PIEK", "drzwi")))
        if lodowka:
            o.append(self.rzut(("K-LOD", "drzwi"), 90 / 105))
        if zmywarka:
            o.append(self.rzut(("KA-5", 0)))
        for i, (g, xyz) in enumerate(self.hok):
            o.append(g)
            if i >= 3 - siedza_hok:
                o.append(siedzi(xyz[0] - 20, xyz[1], 270))
        ds = self.swieta if rozlozony else 0                                  # na święta stół przesuwany (P4: 40 cm na zach., robot wtedy nie jeździ)
        o.append(affinity.translate(self.stol, ds, 0))
        for i, g in enumerate(self.krz):
            o.append(affinity.translate(g, ds, (120 if i < 3 else -120) if jedza else 0))
        if rozlozony:
            o.append(affinity.translate(self.stol, 1400 + ds, 0))
            o += [affinity.translate(self.krz[i], 1400 - d + ds, 120 if i < 3 else -120) for i in (2, 5) for d in (0, 700)]
        if szczyt:                                                            # ktoś siedzi u wschodniego szczytu
            x = self.stol.bounds[2] + (1400 + ds if rozlozony else 0)
            o.append(siedzi(x + 230, (self.stol.bounds[1] + self.stol.bounds[3]) / 2, 270))
        o += [self.rzut(k) for k in szafy if k in self.R]
        return o + list(osoby)

    def osoby(self):
        x, y = self.m.el("K-PIEK").xyz[:2]
        return dict(gotuje=osoba(3490, self.m.el("K-PLYTA").xyz[1], 270), zmywa=osoba(3490, self.m.el("K-ZLEW").xyz[1], 270), piecze=osoba(x, -10175 - 190 if self.klapa else -9615 - 360, 180),
                    kawa=osoba(self.m.el("K-EKSPRES").xyz[0] + 60, -9637 - 230, 180), lodowka=osoba(4230, self.m.el("K-LOD").bbox()[0][1] - 310, 180))

    def pas_robota(self):
        """Wolny pas 42 cm przed otworem garażu przy normalnie dosuniętych krzesłach [cm] (instrukcja: ≥ 100)."""
        mod = next(q for q in self.m.zb["ciagi"]["ZS"]["moduly"] if q.get("otwor"))
        x = self.m.zb["ciagi"]["ZS"]["pocz"][0] + mod["x"] + mod["szer"] / 2
        g = unary_union(self.krz + [self.stol] + [h for h, _ in self.hok]).intersection(box(x - 210, -13100, x + 210, -9616))
        return round((-9615 - (g.bounds[3] if not g.is_empty else -13100)) / 10)

    def wszystkie(self):
        """[dict(nr, sytuacja, jak_czesto, droga, cm, wymog, wynik, gdzie)]"""
        p = self.osoby()
        S = [
            (1, "Ktoś piecze, drugi domownik wchodzi do kuchni", "codziennie", "hol → kuchnia", dict(piekarnik=True, osoby=[p["piecze"], p["gotuje"]]), HOL, KUCHNIA, 60),
            (2, "Zakupy do spiżarni, gdy ktoś gotuje", "kilka razy w tygodniu", "hol → spiżarnia (z torbami)", dict(drzwi="max", osoby=[p["gotuje"]]), HOL, SPIZ, 75),
            (3, "Drzwi spiżarni zostawione na wpół otwarte (90°)", "codziennie", "hol → kuchnia", dict(drzwi="90"), HOL, KUCHNIA, 60),
            (4, "Piekarnik stygnie otwarty, spiżarnia w użyciu", "kilka razy w tygodniu", "kuchnia → spiżarnia", dict(drzwi="max", piekarnik=True), KUCHNIA, SPIZ, 60),
            (5, "Poranek: kawa, lodówka, śniadanie na hokerach", "codziennie", "hol → kuchnia", dict(osoby=[p["kawa"], p["lodowka"]], lodowka=True, siedza_hok=2), HOL, KUCHNIA, 60),
            (6, "Wszyscy naraz: gotowanie, piekarnik, kawa, spiżarnia, hoker", "weekend", "hol → spiżarnia", dict(drzwi="max", piekarnik=True, osoby=[p["gotuje"], p["piecze"], p["kawa"]], siedza_hok=1), HOL, SPIZ, 60),
            (7, "Obiad dla 6 osób, donoszenie potraw", "codziennie", "kuchnia → hol wzdłuż zabudowy", dict(jedza=True), KUCHNIA, HOL, 75),
            (8, "Obiad dla 6 osób, wyjście na taras", "latem codziennie", "kuchnia → taras", dict(jedza=True, siedza_hok=3), KUCHNIA, TARAS, 75),
            (9, "Zmywarka otwarta, ktoś przy zlewie", "codziennie", "hol → spiżarnia", dict(zmywarka=True, drzwi="max", osoby=[p["zmywa"]]), HOL, SPIZ, 60),
            (10, "Stół rozłożony do 340 cm, 10 osób", "święta", "kuchnia → hol", dict(jedza=True, rozlozony=True), KUCHNIA, HOL_N, 60),
        ]
        zs1 = next((q for q in self.m.zb["ciagi"]["ZS"]["moduly"] if q["id"] == "ZS-1"), None)
        xz = self.m.zb["ciagi"]["ZS"]["pocz"][0] + zs1["x"] + zs1["szer"] * (.35 if zs1.get("zawias") == "P" else .65)
        S += [
            (12, "Święta: stół 340 cm, ktoś siedzi u szczytu", "święta", "hol → salon", dict(jedza=True, rozlozony=True, szczyt=True), HOL_N, SALON, 60),
            (13, "Ktoś wyjmuje odkurzacz z szafy pod schodami", "codziennie", "hol → kuchnia", dict(szafy=[("ZS-1", 0)], osoby=[osoba(xz, -9615 - 330, 180)]), HOL, KUCHNIA, 45),
        ]
        out = []
        for nr, syt, cz, dr, st, a, b, wym in S:
            w, g = droga(self.stan(**st), a, b, OB_DUZY)
            out.append(dict(nr=nr, sytuacja=syt, jak_czesto=cz, droga=dr, cm=float(w), wymog=wym, wynik="OK" if w >= wym else "BŁĄD", ocena=ocena(w), gdzie=g))
        r = self.pas_robota()
        out.insert(10, dict(nr=11, sytuacja="Robot wyjeżdża i dokuje bez przestawiania krzeseł", jak_czesto="codziennie", droga="wolny pas 42 cm przed otworem", cm=float(r), wymog=100, wynik="OK" if r >= 100 else "BŁĄD", ocena="wolny" if r >= 100 else "wymaga dosuwania krzeseł", gdzie=None))
        return out
