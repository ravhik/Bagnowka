# -*- coding: utf-8 -*-
"""Zabudowy stolarskie z dane/zabudowy.yaml → części 3D + lista formatek (rozkrój). Układ lokalny ciągu: x w prawo, tył y = 0, fronty w −y."""
import collections
import math

from shapely.geometry import Polygon, box

from .ksztalt import obroc, pudlo, walec, wyciag

UKL = {"S3": [100, 411, 722, 890], "S2": [100, 495, 890], "ZM": [100, 890], "DD": [100, 890], "D": [100, 890], "SEG": [100, 890], "SLEPA": [100, 890]}      # S3: niska szuflada u góry (P-27)
PRZESUW = 450                  # pełny wysuw szuflady pokazywany w stanie otwartym [mm]
LEGRA = [(120, "N", 66.5), (200, "M", 90.5), (330, "C", 177.0), (999, "F", 241.0)]       # wysokość frontu ≤ → wysokość boku szuflady Blum LEGRABOX


class Ciag:
    """Buduje ciąg szafek; self.czesci — {id modułu: [części]}, self.formatki — wiersze rozkroju."""

    def __init__(self, cid, c, std, stan=None):
        self.id, self.c, self.s, self.stan = cid, c, std, stan or {}
        self.czesci, self.formatki, self.okucia = {}, [], []
        self.t, self.pl, self.fr, self.fu = std["plyta"], std["plecy"], std["front"], std["fuga"]
        self.gl = c["korpus"]["gl"]
        self.nl = c.get("nl", std["szuflady"]["nl"])
        self.z0, self.z1 = c["korpus"]["z"]
        for m in c["moduly"]:
            self.modul(m)
        self.dodatki()
        self.otworz()

    # ------------------------------------------------------------ pomocnicze
    def plyta(self, mid, nazwa, x, y, z, mat, obrz="", r=0.6, rozkroj=True, **kw):
        """Płyta o zakresach x, y, z; dopisywana do rozkroju (największy wymiar = długość)."""
        cz = pudlo(*x, *y, *z, mat, r=r, nazwa=nazwa, **kw)
        self.czesci.setdefault(mid, []).append(cz)
        if rozkroj:
            d = sorted((abs(x[1] - x[0]), abs(y[1] - y[0]), abs(z[1] - z[0])))
            self.formatki.append(dict(ciag=self.id, modul=mid, element=nazwa, dl=round(d[2], 1), szer=round(d[1], 1), grub=round(d[0], 1), szt=1, mat=mat, obrzeze=obrz))
        return cz

    def formatka(self, mid, element, dl, szer, grub, mat, obrz=""):
        """Wiersz rozkroju dla płyty, której nie tworzy `plyta` (skosy, płyty złożone z kilku brył)."""
        self.formatki.append(dict(ciag=self.id, modul=mid, element=element, dl=round(dl, 1), szer=round(szer, 1), grub=round(grub, 1), szt=1, mat=mat, obrzeze=obrz))

    def otworz(self):
        """Stan otwarcia: stan = {id modułu: {nr: wysuw mm (szuflada) | kąt ° (drzwi, klapa)}}; części z atrybutem `ruch` = (rodzaj, nr, oś) zmieniają położenie."""
        for mid, ust in self.stan.items():
            if mid not in self.czesci:
                continue
            out = []
            for c in self.czesci[mid]:
                r = getattr(c, "ruch", None)
                if r is None or r[1] not in ust:
                    out.append(c)
                    continue
                q = ust[r[1]]
                if r[0] in ("szuflada", "wysuw"):
                    k = c.T(None, (0, -q, 0))
                elif r[0] == "przesuw":                                       # szyba przesuwna wzdłuż ciągu
                    k = c.T(None, (q, 0, 0))
                else:                                                        # drzwi: oś pionowa (x, y); klapa: oś pozioma (y, z)
                    o = r[2]
                    k = obroc([c], "z", q * r[3], (o[0], o[1], 0))[0] if r[0] == "drzwi" else obroc([c], "x", q, (0, o[0], o[1]))[0]
                k.ruch = r
                out.append(k)
            self.czesci[mid] = out

    def oznacz(self, mid, od, ruch):
        for c in self.czesci[mid][od:]:
            c.ruch = ruch

    def fronty(self, mid, x0, x1, podz, mat, uchwyt=True, y=None, ruch=None, nr0=0):
        """ruch: None | "szuflada" | ("drzwi", "L"/"P") | "klapa"; nr0 — numer pierwszego frontu (od dołu)."""
        f = self.fu / 2
        y = -self.gl if y is None else y
        for i, (a, b) in enumerate(zip(podz[:-1], podz[1:])):
            n = len(self.czesci.get(mid, []))
            self._front(mid, x0, x1, a, b, mat, uchwyt, y, f)
            if ruch:
                nr = nr0 + i
                if ruch == "szuflada":
                    r = ("szuflada", nr)
                elif ruch == "klapa":
                    r = ("klapa", nr, (y, b - f))
                else:
                    r = ("drzwi", nr, (x0 + f, y - self.fr) if ruch[1] == "L" else (x1 - f, y - self.fr), -1 if ruch[1] == "L" else 1)      # oś w licu frontu (zawias nakładany)
                self.oznacz(mid, n, r)

    def _front(self, mid, x0, x1, a, b, mat, uchwyt, y, f):
        if True:
            g = self.s["fuga_pod_blatem"] if b == self.z1 and self.z1 < 1000 else f
            self.plyta(mid, "front", (x0 + f, x1 - f), (y - self.fr, y), (a + f, b - g), mat, "4 × ABS / lakier", r=1.2)
            if uchwyt:
                self.uchwyt(mid, (x0 + x1) / 2, y - self.fr, b - g)

    def uchwyt(self, mid, xc, y, z):
        """Uchwyt krawędziowy U1 (aluminium szampan) na górnej krawędzi frontu."""
        self.czesci.setdefault(mid, []).append(pudlo(xc - 80, xc + 80, y - 14, y, z - 2.5, z - 0.5, "ALU", nazwa="uchwyt krawędziowy", plan=False))
        self.czesci[mid].append(pudlo(xc - 80, xc + 80, y - 14, y - 12.5, z - 12, z - 0.5, "ALU", nazwa="uchwyt krawędziowy", plan=False))

    def szuflada(self, mid, x0, x1, za, zb, nr=0, wklad=None):
        n0 = len(self.czesci.get(mid, []))
        self._szuflada(mid, x0, x1, za, zb)
        if wklad and wklad != "brak" and nr in self.stan.get(mid, {}):      # zawartość tylko w otwartej szufladzie
            from .zawartosc import wklad as zbuduj_wklad
            nl = self.nl
            g = [c.T(None, ((x0 + x1) / 2, -self.gl + 12, za + 38)) for c in zbuduj_wklad(wklad, x1 - x0 - 2 * self.t - 40, nl - 36, zb - za - 60)]
            for c in g:
                c.plan = False
            self.czesci[mid] += g
        self.oznacz(mid, n0, ("szuflada", nr))

    def _szuflada(self, mid, x0, x1, za, zb):
        nl = self.nl
        lw = x1 - x0 - 2 * self.t
        typ, hb = next((t, h) for lim, t, h in LEGRA if zb - za <= lim)
        zd = za + 22
        a, b, y0, y1 = x0 + self.t + 6, x1 - self.t - 6, -self.gl, -self.gl + nl
        for q in ((a, a + 13), (b - 13, b)):
            self.plyta(mid, f"bok szuflady LEGRABOX {typ}", q, (y0, y1), (zd, zd + hb), "GRAFIT", rozkroj=False, plan=False, widok=False)
        self.plyta(mid, "dno szuflady", (a + 13, b - 13), (y0, y1 - 10), (zd, zd + 16), "F3", plan=False, widok=False, rozkroj=False)
        self.plyta(mid, "tył szuflady", (a + 13, b - 13), (y1 - 26, y1 - 10), (zd + 16, zd + hb - 8), "F3", plan=False, widok=False, rozkroj=False)
        self.formatki += [dict(ciag=self.id, modul=mid, element=f"dno szuflady {typ}", dl=lw - 35, szer=nl - 10, grub=16, szt=1, mat="F3", obrzeze="—"),
                          dict(ciag=self.id, modul=mid, element=f"tył szuflady {typ}", dl=lw - 38, szer="wg karty Blum", grub=16, szt=1, mat="F3", obrzeze="—")]
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie=f"LEGRABOX {typ}, NL {nl}, {self.s['szuflady']['nosnosc']} kg", szt=1))

    # ------------------------------------------------------------ moduły
    def modul(self, m):
        u = m["uklad"]
        mid, x0, x1 = m["id"], m["x"], m["x"] + m["szer"]
        {"S3": self.dolna, "S2": self.dolna, "DD": self.dolna, "D": self.dolna, "ZM": self.zmyw, "SL": self.slupek, "OTW": self.wneka, "PANEL": self.panel,
         "DRZWI": self.drzwi, "WITR": self.witryna, "SEG": self.dolna, "SLEPA": self.slepa, "WISZ": self.wiszaca,
         "WITR2": self.witryna2, "REG": self.regal, "PAN": self.skosny, "SD": self.skosny, "SR": self.skosny, "SW": self.skosny, "SK": self.skosny, "PANT": self.panel_tunel, "PANT_KB": self.panel_tunel_kb, "SP": self.slupek_skosny, "SCH": self.schowek_boczny, "PANI": self.panel_instalacyjny, "UNI": self.uniwersalny}[u](m, mid, x0, x1)

    def dolna(self, m, mid, x0, x1):
        t, g, (z0, z1) = self.t, self.gl, (self.z0, self.z1)
        for a, b, n in ((x0, x0 + t, "bok L"), (x1 - t, x1, "bok P")):
            self.plyta(mid, n, (a, b), (-g, 0), (z0, z1), "F3", "przód ABS 1")
        self.plyta(mid, "dno", (x0 + t, x1 - t), (-g, 0), (z0, z0 + t), "F3", "przód ABS 1")
        if not m.get("bez_wienca"):
            self.plyta(mid, "wieniec — listwa przednia", (x0 + t, x1 - t), (-g, -g + 80), (z1 - t, z1), "F3", "przód ABS 1")
            self.plyta(mid, "wieniec — listwa tylna", (x0 + t, x1 - t), (-90, -10), (z1 - t, z1), "F3")
        if m.get("plecy", True):
            self.plyta(mid, "plecy HDF", (x0 + 9, x1 - 9), (-10, -10 + self.pl), (z0 + 9, m.get("plecy_do", z1 - 9)), "F3", plan=False)      # plecy_do: otwór wentylacyjny płyty indukcyjnej
        mat = self.c["front"]
        if m["uklad"] in ("S3", "S2"):
            p = UKL[m["uklad"]]
            self.fronty(mid, x0, x1, p, mat, ruch="szuflada")
            for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
                self.szuflada(mid, x0, x1, a, b, i, self.wkl(m, i))
        elif m["uklad"] == "SEG":                                           # front wysuwny na całą wysokość, pod nim szuflada z koszami (obiekt ARM-SORT… w wyposazenie.yaml)
            self.fronty(mid, x0, x1, UKL["SEG"], mat, ruch="szuflada")
            n0 = len(self.czesci[mid])
            self._szuflada(mid, x0, x1, 100, 420)
            self.oznacz(mid, n0, ("szuflada", 0))
        elif m["uklad"] == "DD":
            s = (x0 + x1) / 2
            self.fronty(mid, x0, s, UKL["DD"], mat, ruch=("drzwi", "L"))
            self.fronty(mid, s, x1, UKL["DD"], mat, ruch=("drzwi", "P"), nr0=1)
            self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=4))
        else:
            self.fronty(mid, x0, x1, UKL["D"], mat, ruch=("drzwi", m.get("zawias", "L")))
            self.plyta(mid, "półka", (x0 + t + 1, x1 - t - 1), (-g + 30, -12), (480, 480 + t), "F3", "przód ABS 1", plan=False)
            self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=2))

    def wkl(self, m, i):
        z = m.get("zawartosc") or []
        return z[i].get("wklad") if i < len(z) else None

    def zmyw(self, m, mid, x0, x1):
        self.fronty(mid, x0, x1, UKL["ZM"], self.c["front"])
        for c in self.czesci[mid]:                                           # klapa zmywarki: oś przy podłodze
            c.ruch = ("klapa", 0, (-self.gl, 120))

    def slepa(self, m, mid, x0, x1):
        """Szafka narożna ślepa: front tylko na x0…x1, korpus do x0 + glab (schowek za sąsiednim słupkiem); slup = {x, y} — od tego x korpus płytszy (trzpień)."""
        t, g, (z0, z1) = self.t, self.gl, (self.z0, self.z1)
        xk, xs, ys = x0 + m["glab"], m["slup"]["x"], m["slup"]["y"]
        self.plyta(mid, "bok L", (x0, x0 + t), (-g, 0), (z0, z1), "F3", "przód ABS 1")
        self.plyta(mid, "bok P (w narożu)", (xk - t, xk), (-g, ys), (z0, z1), "F3", "przód ABS 1")
        self.plyta(mid, "przegroda przy trzpieniu", (xs - t, xs), (ys, 0), (z0, z1), "F3", "—")
        self.plyta(mid, "ścianka czołowa ślepa", (x1 + 3, xk - t), (-g, -g + t), (z0 + t, z1 - t), "F3", "lewa ABS 1")
        for n, z in [("dno", z0), ("wieniec", z1 - t)] + [("półka", q) for q in m["polki"]]:
            d = 30 if n == "półka" else t if n != "dno" else 0
            yf = -g + (30 if n == "półka" else 0)
            self.plyta(mid, n, (x0 + t, xs - t), (yf if n == "półka" else -g + t, 0), (z, z + t), "F3", "przód ABS 1", plan=False)
            self.plyta(mid, n + " — część narożna", (xs - t, xk - t), (-g + t + 1, ys), (z, z + t), "F3", "—", plan=False)
        self.fronty(mid, x0, x1, UKL["SLEPA"], self.c["front"], ruch=("drzwi", m.get("zawias", "L")))
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=2))

    def wiszaca(self, m, mid, x0, x1):
        """Szafka nad blatem: korpus F2, drzwi + klapa, profil LED w spodzie przy froncie."""
        t, g, (z0, z1) = self.t, self.gl, (self.z0, self.z1)
        for a, b, n in ((x0, x0 + t, "bok L"), (x1 - t, x1, "bok P")):
            self.plyta(mid, n, (a, b), (-g, 0), (z0, z1), self.c["front"] if m.get("otwarta") else "F3", "przód ABS 1")
        self.plyta(mid, "spód widoczny", (x0 + t, x1 - t), (-g, 0), (z0, z0 + t), "F2", "przód ABS 1")
        for z in [p for p in m["polki"]] + [(m["otwarta"][1] if m.get("otwarta") else m["fronty"][0][1]) - t, z1 - t]:
            ow = m.get("otwarta") and z in m["polki"] and z < m["otwarta"][1]           # półka w otwartej wnęce mieści się między wyłożeniem
            self.plyta(mid, "półka / wieniec", (x0 + t + (9 if ow else 0), x1 - t - (9 if ow else 0)), (-g + (30 if z in m["polki"] else 0), -18 if ow else -10), (z, z + t), "F2" if m.get("otwarta") and z < m["otwarta"][1] else "F3", "przód ABS 1", plan=False)
        self.plyta(mid, "plecy HDF", (x0 + 9, x1 - 9), (-10, -10 + self.pl), (z0 + t, z1 - 9), "F3", plan=False)
        if m.get("otwarta"):                                                 # P3: otwarta wnęka na filiżanki, wyłożona dębem, z profilem LED u góry
            za, zb = m["otwarta"]
            for a, b in ((x0 + t, x0 + t + 9), (x1 - t - 9, x1 - t)):
                self.plyta(mid, "wyłożenie wnęki", (a, b), (-g + 2, -12), (za + t, zb - t), "F2", "—", plan=False)
            self.plyta(mid, "wyłożenie wnęki — plecy", (x0 + t + 9, x1 - t - 9), (-18, -12), (za + t, zb - t), "F2", "—", plan=False)
            self.plyta(mid, "wyłożenie wnęki — góra", (x0 + t + 9, x1 - t - 9), (-g + 2, -18), (zb - t - 9, zb - t), "F2", "—", plan=False)
            self.czesci[mid].append(pudlo(x0 + t + 30, x1 - t - 30, -34, -24, zb - t - 14, zb - t - 8, "LED", nazwa="LED " + self.c.get("led_wneka", "Ku5"), plan=False, widok=False))
        for i, (a, b, rodz) in enumerate(m["fronty"]):
            self.fronty(mid, x0, x1, [a, b], self.c["front"], uchwyt=False, ruch=("drzwi", m.get("zawias", "L")) if rodz == "drzwi" else "klapa", nr0=i)
        self.okucia += [dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=2), dict(ciag=self.id, modul=mid, okucie="podnośnik klapy (np. Blum AVENTOS HK)", szt=1), dict(ciag=self.id, modul=mid, okucie="zawieszka regulowana", szt=2)]
        led = self.c.get("led", {"id": "Ku6", "x": [x0 + 27, x1 - 23]})
        a, b = max(led["x"][0], x0), min(led["x"][1], x1)
        self.czesci[mid].append(pudlo(a, b, -g + 10, -g + 24, z0 - 1, z0 + 8, "LED", nazwa="LED " + led["id"], plan=False, widok=False))

    def slupek(self, m, mid, x0, x1):
        t, g, (z0, z1) = self.t, self.gl, (self.z0, self.z1)
        z1 = m.get("korpus_do", z1)                                          # korpus niższy niż front (np. pod biegiem schodów)
        if m.get("cokol_ciagly"):                                            # P4: boki cofnięte przy posadzce, cokół biegnie bez przerwy
            self._bok_prosty(mid, "bok L (widoczny)", x0, x0 + t, 0, z1, m.get("bok_L", "F3"))
            self._bok_prosty(mid, "bok P", x1 - t, x1, 0, z1, m.get("bok_P", "F3"))
        else:
            self.plyta(mid, "bok L (widoczny)", (x0, x0 + t), (-g, 0), (0, z1), m.get("bok_L", "F3"), "przód ABS 1")
            self.plyta(mid, "bok P", (x1 - t, x1), (-g, 0), (0, z1), m.get("bok_P", "F3"), "przód ABS 1")
        for z in [z0] + [p - t for p in m["polki"] if p > z0] + [z1 - t]:
            self.plyta(mid, "wieniec / półka", (x0 + t, x1 - t), (-g + (2 if self.c.get("frez") else 0), -10), (z, z + t), "F3", "przód ABS 1", plan=False)
        self.plyta(mid, "plecy HDF", (x0 + 9, x1 - 9), (-10, -10 + self.pl), (1500, z1 - 9), "F3", plan=False)
        if self.c.get("frez"):
            self._dno_frezu(mid, x0, x1)
        for i, (a, b, rodz) in enumerate(m["fronty"]):
            if rodz == "panel":                                              # P4: stała blenda do sufitu (za nią bieg schodów)
                self.fronty(mid, x0, x1, [a, b], self.c["front"], uchwyt=False)
                continue
            self.fronty(mid, x0, x1, [a, b], self.c["front"], uchwyt=rodz == "szuflada" and not self.c.get("frez"), ruch="szuflada" if rodz == "szuflada" else "klapa", nr0=i)
            if rodz == "szuflada":
                self.szuflada(mid, x0, x1, a, b, i, self.wkl(m, i))
            else:
                self.okucia.append(dict(ciag=self.id, modul=mid, okucie="podnośnik klapy (np. Blum AVENTOS HK)", szt=1))

    def wneka(self, m, mid, x0, x1):
        g, f, t = self.gl, self.fr, self.t
        fp = m.get("boczek_P", f)                                            # prawy bok może być ościeżem sąsiednich drzwi
        for a, b, d in ((x0, x0 + f, 0), (x1 - fp, x1, 40 if fp > 25 else 0)):
            self.plyta(mid, "boczek wnęki" if fp == f or a == x0 else "boczek wnęki / ościeże 40 mm", (a, b), (-g - f, d), (0, self.z1), m["boczki"], "przód ABS 1")
        if m.get("wylozenie"):
            za = m["nadstawka"][0]
            for a, b in ((x0 + f, x0 + f + 3), (x1 - fp - 3, x1 - fp)):
                self.plyta(mid, "wyłożenie wnęki — laminat ciemny 3 mm", (a, b), (-g - f + 2, 0), (0, za), m["wylozenie"], "—", r=0, plan=False)
        a, b = m["nadstawka"]
        for z in (a, b - t):
            self.plyta(mid, "wieniec nadstawki", (x0 + f, x1 - fp), (-g, -10), (z, z + t), "F3", "przód ABS 1", plan=False)
        self.plyta(mid, "plecy HDF", (x0 + f, x1 - fp), (-10, -10 + self.pl), (a, b), "F3", plan=False)
        if m["fronty"][0][2] == "drzwi2":
            s = (x0 + f + x1 - fp) / 2
            self.fronty(mid, x0 + f, s, [a, b], self.c["front"], uchwyt=False, ruch=("drzwi", "L"))
            self.fronty(mid, s, x1 - fp, [a, b], self.c["front"], uchwyt=False, ruch=("drzwi", "P"), nr0=1)
            self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=4))
        else:
            self.fronty(mid, x0 + f, x1 - fp, [a, b], self.c["front"], uchwyt=False, ruch="klapa")
            self.okucia.append(dict(ciag=self.id, modul=mid, okucie="podnośnik klapy (np. Blum AVENTOS HK)", szt=1))

    def panel(self, m, mid, x0, x1):
        g, f = self.gl, self.fr
        if x1 - x0 > 25:
            self.plyta(mid, "panel czołowy", (x0, x1), (-g - f, -g), (0, self.z1), "F2", "4 × ABS")
            self.plyta(mid, "okładzina ościeża", (x1 - f, x1), (-g, 40), (0, self.z1), "F2", "2 × ABS")
        else:
            self.plyta(mid, "panel boczny", (x0, x1), (-g - f, 40), (0, self.z1), "F2", "4 × ABS")

    def panel_tunel_kb(self, m, mid, x0, x1):
        """P4v7: stały panel instalacyjny przy piekarniku (od kuchni jedyny włącznik kuchni KL25 w licu F4); w tunelu gładkie dębowe ościeże (lub półki jeśli podano)."""
        t, g, f, zc, fm = self.t, self.gl, self.fr, self.s["cokol"]["wys"], self.c["front"]
        a, b = m["panel"]
        k = m.get("kanal", 68)
        self.plyta(mid, "panel stały (osprzęt)", (x0 + 1.5, x1 - 1.5), (-g - f, -g), (zc + 1.5, a - 1.5), fm, "4 × ABS", r=1.2)
        self.plyta(mid, "panel nadstawki", (x0 + 1.5, x1 - 1.5), (-g - f, -g), (a + 1.5, b - 1.5), fm, "4 × ABS", r=1.2)
        self.plyta(mid, "podsufitka wnęki przejścia", (x0, x1), (-g, 60), (a, a + 22), "F2", "przód ABS 1", plan=False)
        if m.get("polki"):
            self.plyta(mid, "ościeże przylgowe tunelu", (x0, x0 + 26), (-g, -g + k), (zc - t, a), "F2", "3 × fornir")
            self.plyta(mid, "przegroda kanału KL", (x0, x1 - t), (-g + k, -g + k + t), (zc - t, a), "F2", "lewa ABS 1")
            self.plyta(mid, "plecy wnęki przejścia", (x1 - t, x1), (-g + k, 0), (zc - t, a), "F2", "—")
            self.plyta(mid, "dno wnęki przejścia", (x0, x1 - t), (-g + k + t, -2), (zc - t, zc), "F2", "lewa ABS 1", plan=False)
            self.plyta(mid, "cokolik wnęki przejścia", (x0 + 24, x1 - t), (-g, -2), (0, zc - t), self.c["cokol"], "—", plan=False)
            for zp in m["polki"]:
                self.plyta(mid, "półka w przejściu", (x0 + 4, x1 - t), (-g + k + t, -4), (zp, zp + t), "F2", "lewa ABS 1", plan=False)
        else:
            self.plyta(mid, "ościeże dębowe P (rewizja LED/KL25)", (x0, x0 + t), (-g, 0), (0, a), "F2", "przód ABS 1")
            self.plyta(mid, "plecy kanału KL25", (x0 + t, x1), (-t, 0), (0, a), "F3", "—", plan=False)

    def drzwi(self, m, mid, x0, x1):
        g, f, d = self.gl, self.fr, m["drzwi"]
        n0 = len(self.czesci.get(mid, []))
        if d.get("w_licu"):                                                  # P3/P4v3: zawieszone w licu frontów, otwierane w głąb tunelu; obsługuje zawias pivotowy (cofnięta oś `pivot`) i podział wizualny `fuga_pion`
            zc, ob, fm = self.s["cokol"]["wys"], d.get("zawias", "L") == "L", self.c["front"]
            piv = d.get("pivot", 0)
            xa, xb = (x0 + 1.5, x1 - 1.5) if piv else ((x0 + 3, x1 - 1.5) if ob else (x0 + 1.5, x1 - 3))
            if piv:
                x_osi = (xa + piv) if ob else (xb - piv)
                y_osi = -g - f + d["grub"] / 2
            else:
                x_osi = xa if ob else xb
                y_osi = -g - f + d["grub"]
            os_ = ("drzwi", 0, (x_osi, y_osi), 1 if ob else -1)
            fo = d.get("okladzina", f)                                         # grubość okładziny frontowej skrzydła; niżej (linia cokołu) widać cofnięty rdzeń
            fp = d.get("fuga_pion")
            pasy = ((xa, x0 + fp - 1.5), (x0 + fp + 1.5, xb)) if fp else ((xa, xb),)
            for pa, pb in pasy:
                self.plyta(mid, f"skrzydło — front {fo}", (pa, pb), (-g - f, -g - f + fo), (zc + 1.5, d["z"][1] - 1.5), fm, "4 × fornir" if fm == "F2" else "lakier", r=1.2)
            if d.get("dol"):
                self.plyta(mid, "skrzydło — rdzeń drzwiowy", (xa, xb), (-g - f + fo, -g - f + d["grub"]), (d["z"][0], d["z"][1] - 1.5), fm, "lakier", r=0.8)
                self.czesci[mid].append(pudlo(xa, xb, -g - f + fo - 1.5, -g - f + fo + .4, d["z"][0], zc - 1.5, d["dol"], r=0, nazwa="skrzydło — pas w kolorze cokołu", plan=False))
            else:
                self.plyta(mid, "skrzydło — rdzeń drzwiowy", (xa, xb), (-g - f + fo, -g - f + d["grub"]), (d["z"][0], d["z"][1] - 1.5), "F2", "4 × fornir", r=0.8)
            xk = xb if ob else xa
            a_, b_ = (xk - 90, xk - 62) if ob else (xk + 62, xk + 90)
            self.czesci[mid].append(pudlo(a_, b_, -g - f + d["grub"] - 1, -g - f + d["grub"] + 1.5, 900, 1200, "GRAFIT", r=0.2, nazwa="pochwyt wpuszczany od strony spiżarni", plan=False, widok=False))
            self.oznacz(mid, n0, os_)
            a, b = m["panel"]
            for pa, pb in (((x0 + 1.5, x0 + fp - 1.5), (x0 + fp + 1.5, x1 - 1.5)) if fp else ((x0 + 1.5, x1 - 1.5),)):
                self.plyta(mid, "panel nad drzwiami", (pa, pb), (-g - f, -g), (a + 1.5, b - 1.5), fm, "4 × ABS")
            self.plyta(mid, "podsufitka ościeża", (x0, x1), (-g, 60), (a, a + 22), "F2", "przód ABS 1", plan=False)
            if piv:
                # Okładzina dębowa ościeża tunelu + 6 wąskich półeczek dębowych za ogonem pivotu (po lewej gdy zawias L, po prawej gdy P — 0 kolizji z torem skrzydła!)
                if ob:
                    self.plyta(mid, "okładzina ościeża L", (x0, x0 + self.t), (-g + 60, 0), (0, a), "F2", "przód ABS 1", plan=False)
                    xp1 = x_osi - 46
                    self.plyta(mid, "przegroda półek tunelu", (xp1 - self.t, xp1), (-g + 60, 0), (0, a), "F2", "przód ABS 1", plan=False)
                    self.plyta(mid, "plecy półek tunelu", (x0 + self.t, xp1 - self.t), (-self.t, 0), (0, a), "F2", "—", plan=False)
                    for zp in (300, 600, 900, 1200, 1500, 1850):
                        self.plyta(mid, "półka tunelu pivot", (x0 + self.t, xp1 - self.t), (-g + 65, -self.t), (zp, zp + self.t), "F2", "przód ABS 1", plan=False)
                else:
                    self.plyta(mid, "okładzina ościeża P", (x1 - self.t, x1), (-g + 60, 0), (0, a), "F2", "przód ABS 1", plan=False)
                    xp0 = x_osi + 46
                    self.plyta(mid, "przegroda półek tunelu", (xp0, xp0 + self.t), (-g + 60, 0), (0, a), "F2", "przód ABS 1", plan=False)
                    for zp in (300, 600, 900, 1200, 1500, 1850):
                        self.plyta(mid, "półka tunelu pivot", (xp0 + self.t, x1 - self.t), (-g + 65, -8), (zp, zp + self.t), "F2", "przód ABS 1", plan=False)
                self.okucia += [dict(ciag=self.id, modul=mid, okucie="zawias pivotowy podłogowo-sufitowy z samozamykaczem i blokadą 90° (ref. FritsJurgens System M+)", szt=1),
                                dict(ciag=self.id, modul=mid, okucie="zatrzask magnetyczny, uszczelka w ościeżu", szt=1)]
            else:
                self.okucia += [dict(ciag=self.id, modul=mid, okucie="zawias ukryty 3D, skrzydło od 40 mm, do 100 kg (ref. Simonswerk TECTUS TE 540 3D A8)", szt=3), dict(ciag=self.id, modul=mid, okucie="samozamykacz wpuszczany w skrzydło od 40 mm z blokadą otwarcia (ref. dormakaba ITS 96 / GEZE Boxer)", szt=1),
                                dict(ciag=self.id, modul=mid, okucie="zatrzask magnetyczny, uszczelka w wrębie", szt=1)]
            return
        if d.get("do_srodka", True):
            self.plyta(mid, "skrzydło D4 (płyta stolarska + fornir dąb)", (x0 + 3, x1 - 3), (-g - f, -g - f + d["grub"]), (d["z"][0], d["z"][1] - 1.5), "F2", "4 × fornir", r=1.2)
        else:                                                                # front 19 mm kończy się na linii cokołu (10 cm), niżej widać cofnięty rdzeń — skrzydło wygląda jak front szafy
            zc = self.s["cokol"]["wys"]
            self.plyta(mid, "skrzydło — front okleinowany 19", (x0 + 3, x1 - 3), (-g - f, -g), (zc + 1.5, d["z"][1] - 1.5), "F2", "4 × fornir", r=1.2)
            self.plyta(mid, "skrzydło — rdzeń drzwiowy", (x0 + 3, x1 - 3), (-g, -g - f + d["grub"]), (d["z"][0], d["z"][1] - 1.5), "F2", "4 × fornir", r=0.8)
        sk = self.czesci[mid][-1]
        ob = d.get("zawias", "L") == "L"
        if d.get("do_srodka", True):
            sk.ruch = ("drzwi", 0, (x0 + 3 if ob else x1 - 3, -g - f + d["grub"]), 1 if ob else -1)
        else:                                                                # do kuchni: oś obrotu zawiasu ukrytego przyjęta w licu skrzydła, 6 mm od krawędzi ościeża
            sk.ruch = ("drzwi", 0, (x0 + 3 if ob else x1 - 3, -g - f - 3), -1 if ob else 1)
            self.oznacz(mid, n0, sk.ruch)
            z0 = d["z"][0]
            for q in ((x0 - 0.5, x0 + 2.5), (x1 - 2.5, x1 + 0.5)):
                self.czesci[mid].append(pudlo(*q, -g - f + 12, -g - f + 22, z0, d["z"][1] - 8, "GUMA", nazwa="uszczelka", plan=False, widok=False))
            for z in (230, 1105, 1980):
                xh = x0 if ob else x1
                self.czesci[mid].append(pudlo(xh - 3 if ob else xh - 3.2, xh + 3.2 if ob else xh + 3, -g - f + 8, -g - f + 32, z - 100, z + 100, "ALU", nazwa="zawias ukryty 3D", plan=False, widok=False))
            xk = x1 - 3 if ob else x0 + 3                                    # pochwyt: listwa frezowana w wolnej krawędzi skrzydła — z przodu niewidoczna
            n0 = len(self.czesci[mid])
            self.czesci[mid].append(pudlo(xk - 0.6, xk + 0.6, -g - f + 8, -g - f + 30, 900, 1250, "ALU", r=0.2, nazwa="pochwyt w krawędzi", plan=False))
            self.oznacz(mid, n0, sk.ruch)
        a, b = m["panel"]
        self.plyta(mid, "panel nad drzwiami", (x0 + 1.5, x1 - 1.5), (-g - f, -g), (a + 1.5, b - 1.5), "F2", "4 × ABS")
        self.plyta(mid, "podsufitka ościeża", (x0, x1), (-g, 40), (a, a + self.t), "F2", "przód ABS 1", plan=False)
        self.okucia += [dict(ciag=self.id, modul=mid, okucie="zawias ukryty 3D, skrzydło 40 mm, do 100 kg (ref. Simonswerk TECTUS TE 540 3D A8)", szt=3), dict(ciag=self.id, modul=mid, okucie="zamek magnetyczny + odbój", szt=1),
                        dict(ciag=self.id, modul=mid, okucie="ogranicznik otwarcia z hamulcem, górny", szt=1)]

    def witryna(self, m, mid, x0, x1):
        t, f, g, (z0, z1) = self.t, self.fr, self.gl - self.fr, (self.z0, self.z1)
        for a, b in ((x0, x0 + t), (x1 - t, x1)):
            self.plyta(mid, "bok", (a, b), (-g, 0), (z0, z1), "F2", "4 × ABS")
        for z in (z0, z1 - t):
            self.plyta(mid, "wieniec", (x0 + t, x1 - t), (-g, -10), (z, z + t), "F2", "przód ABS 1")
        self.plyta(mid, "plecy", (x0 + t, x1 - t), (-10, 0), (z0, z1), "F2", plan=False)
        for z in m["polki"]:
            self.plyta(mid, "półka szklana 8 mm", (x0 + t + 2, x1 - t - 2), (-g + 25, -14), (z, z + 8), "SZKLO", "szlif", plan=False)
        s, r, q = (x0 + x1) / 2, 45, self.fu / 2
        for nr, (a, b) in enumerate(((x0 + q, s - q), (s + q, x1 - q))):
            n0 = len(self.czesci[mid])
            za, zb = z0 + q, z1 - q
            for X, Z in (((a, a + r), (za, zb)), ((b - r, b), (za, zb)), ((a + r, b - r), (za, za + r)), ((a + r, b - r), (zb - r, zb))):
                self.plyta(mid, "ramiak drzwi", X, (-g - f, -g), Z, "F2", "ABS", r=0.8)
            self.plyta(mid, "szyba drzwi 4 mm", (a + r - 8, b - r + 8), (-g - 12, -g - 8), (za + r - 8, zb - r + 8), "SZKLO", "szlif", plan=False)
            self.oznacz(mid, n0, ("drzwi", nr, (a, -g - f), -1) if nr == 0 else ("drzwi", nr, (b, -g - f), 1))
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias do ramki 110°", szt=6))
        for x in (x0 + t + 3, x1 - t - 11):
            self.czesci[mid].append(pudlo(x, x + 8, -g + 3, -g + 11, z0 + 30, z1 - 30, "LED", nazwa="LED Ku5", plan=False, widok=False))

    def witryna2(self, m, mid, x0, x1):
        """Smukła witryna: od frontu 2 przesuwne szyby w prowadnicach, bok P szklany, plecy pełne F2 w licu (widoczne z drugiej strony)."""
        t, g, (z0, z1) = self.t, self.gl, (self.z0, self.z1)
        self.plyta(mid, "plecy pełne F2 (widoczne od kuchni)", (x0, x1), (-t, 0), (z0, z1), "F2", "4 × ABS")
        self.plyta(mid, "bok przy ścianie", (x0, x0 + t), (-g, -t), (z0, z1), "F2", "przód ABS 1")
        self.plyta(mid, "dno", (x0 + t, x1), (-g, -t), (z0, z0 + 30), "F2", "przód ABS 1")
        self.plyta(mid, "wieniec górny", (x0 + t, x1), (-g, -t), (z1 - t, z1), "F2", "przód ABS 1")
        self.plyta(mid, "bok szklany 8 mm", (x1 - 8, x1), (-g + 2, -t), (z0 + 30, z1 - t), "SZKLO", "szlif", r=0.4, plan=True)
        for z in m["polki"]:
            self.plyta(mid, "półka szklana 8 mm", (x0 + t + 2, x1 - 10), (-g + 26, -t - 2), (z, z + 8), "SZKLO", "szlif", r=0.4, plan=False)
        for za, zb in ((z0 + 30, z0 + 36), (z1 - t - 10, z1 - t)):
            self.czesci[mid].append(pudlo(x0 + t, x1 - 8, -g + 1, -g + 21, za, zb, "ALU", nazwa="prowadnica szyb", plan=False))
        s = (x0 + t + x1 - 8) / 2
        for nr, (a, b, y) in enumerate(((x0 + t + 1, s + 15, -g + 12), (s - 15, x1 - 9, -g + 3))):
            n0 = len(self.czesci[mid])
            self.plyta(mid, "szyba przesuwna 6 mm ESG", (a, b), (y, y + 6), (z0 + 34, z1 - t - 6), "SZKLO", "szlif, pochwyt frezowany", r=0.4, plan=True)
            self.oznacz(mid, n0, ("przesuw", nr))
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie="prowadnica 2-torowa do szyb 6 mm, komplet 90 cm", szt=1))
        for x in (x0 + t + 2, x1 - 18):
            self.czesci[mid].append(pudlo(x, x + 8, -t - 10, -t - 2, z0 + 40, z1 - 30, "LED", nazwa="LED " + m.get("led", "Ku5"), plan=False, widok=False))

    def regal(self, m, mid, x0, x1):
        """Regał otwarty: boki (opcjonalnie boki_z0 = {L/P: z0} dla otwartego narożnika pod blatem), półki."""
        t, g, (z0, z1) = self.t, self.gl, (self.z0, self.z1)
        bz0 = m.get("boki_z0", {})
        for a, b, n in ((x0, x0 + t, "L"), (x1 - t, x1, "P")):
            if m.get("bez_bokow") != n:
                za = bz0.get(n, z0)
                self.plyta(mid, "bok " + n, (a, b), (-g, 0), (za, z1), "F3", "przód ABS 1")
        w = [x0 + (t if m.get("bez_bokow") != "L" else 0), x1 - (t if m.get("bez_bokow") != "P" else 0)]
        for z in m["polki"] + ([z1 - t] if z1 > 1000 else []):
            self.plyta(mid, "półka regału", w, (-g + 2, 0), (z, z + t), "F3", "przód ABS 1", plan=False)
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie="podpórka półki z blokadą", szt=4 * len(m["polki"])))

    # ------------------------------------------------------------ zabudowa pod biegiem schodów (górna krawędź skośna)
    def zgora(self, x):
        s = self.c["skos"]
        return min(s.get("z_max", 1e9), s["z0"] - s["spadek"] * x)

    def _skos_front(self, mid, x0, x1, z0, otw=None, nazwa="front", mat=None, r=None, zd=None):
        """Front, którego górna krawędź biegnie po skosie (od x0, gdzie może być jeszcze pozioma — skos.z_max); otw = (x0, x1, z) — wycięcie od dołu na robota;
        zd — górna granica frontu pod poziomym podziałem. Ciąg z polem `frez: [z0, z1]` ma poziomy frez chwytowy 11 mm w każdym froncie, który przez niego przechodzi."""
        f, y, s = self.fu / 2, -self.gl, self.c["skos"]
        a, b = x0 + f, x1 - f
        xk = (s["z0"] - s.get("z_max", 1e9)) / s["spadek"]                    # koniec odcinka poziomego
        xs = [a] + ([xk] if a < xk < b else []) + [b]
        gora = [(x, max(min(self.zgora(x), zd if zd else 1e9), z0 + 2)) for x in xs]
        if zd and self.zgora(a) > zd > self.zgora(b):
            x_ = (s["z0"] - zd) / s["spadek"]
            gora = [(a, zd), (x_, zd), (b, self.zgora(b))]
        zb, za = gora[-1][1], gora[0][1]
        p = Polygon([(a, z0 + f), (b, z0 + f)] + gora[::-1])
        if otw:
            p = p.difference(box(otw[0], -1, otw[1], otw[2]))
        fr = self.c.get("frez")
        if fr and z0 < fr[0] and p.bounds[3] > fr[1] + 15:
            pas = box(a - 1, fr[0], b + 1, fr[1])
            dno = p.intersection(pas)
            kaw = [g for g in getattr(p.difference(pas), "geoms", [p.difference(pas)])]
            kaw.sort(key=lambda g: g.bounds[1])
            c = wyciag(kaw[0], y - self.fr, y, mat or self.c["front"], "xz", nazwa=nazwa)
            self.czesci.setdefault(mid, []).append(c)
            for g in kaw[1:]:
                self.czesci[mid].append(wyciag(g, y - self.fr, y, mat or self.c["front"], "xz", nazwa="front — część nad frezem"))
            self.czesci[mid].append(wyciag(dno, y - self.fr + 11, y, mat or self.c["front"], "xz", nazwa="front — dno frezu", plan=False))
        else:
            c = wyciag(p, y - self.fr, y, mat or self.c["front"], "xz", nazwa=nazwa)
            self.czesci.setdefault(mid, []).append(c)
        self.formatki.append(dict(ciag=self.id, modul=mid, element=nazwa + " skośny", dl=round(za - z0 - f, 1), szer=round(b - a, 1), grub=self.fr, szt=1, mat=mat or self.c["front"], obrzeze=f"4 × ABS; dł. P {zb - z0 - f:.0f}"))
        return c

    def _bok_prosty(self, mid, n, a, b, yt, zg, mat):
        """Bok korpusu do wysokości zg, przy posadzce cofnięty za ciągły cokół."""
        g, zc = self.gl, self.s["cokol"]["wys"]
        wc = self.s["cokol"]["cofniecie"] - self.fr + 18
        self.plyta(mid, n, (a, b), (-g, yt), (zc, zg), mat, rozkroj=False)
        self.plyta(mid, n + " — dół za cokołem", (a, b), (-g + wc, yt), (0, zc), mat, "—", plan=False, rozkroj=False)
        self.formatka(mid, n, zg, yt + g, b - a, mat, f"przód ABS 1; podcięcie pod cokół {wc:.0f} × {zc:.0f}")

    def _bok_skosny(self, mid, n, a, b, yt, zd=0):
        """Bok korpusu pod skosem, cofnięty przy posadzce za cokół."""
        g, zc = self.gl, self.s["cokol"]["wys"]
        wc = self.s["cokol"]["cofniecie"] - self.fr + 18
        self.plyta(mid, n, (a, b), (-g, yt), (zc, self.zgora(b) - 20), "F3", rozkroj=False)
        self.plyta(mid, n + " — dół za cokołem", (a, b), (-g + wc, yt), (0, zc), "F3", "—", plan=False, rozkroj=False)
        self.formatka(mid, n, self.zgora(b) - 20, yt + g, b - a, "F3", f"przód ABS 1; podcięcie pod cokół {wc:.0f} × {zc:.0f}")

    def panel_tunel(self, m, mid, x0, x1):
        """P3: stały panel z tabletem i przyciskami (czoło) oraz płytki schowek dostępny z tunelu drzwi spiżarni (bok L otwarty); nad schowkiem przestrzeń na zasilacz."""
        t, g, gk = self.t, self.gl, m.get("gl", self.gl)
        yt, zc, zs = -g + gk, self.s["cokol"]["wys"], m["schowek_do"]
        self._skos_front(mid, x0, x1, zc, nazwa="panel stały (osprzęt)")
        self.plyta(mid, "ościeże zamkowe 40 mm", (x0, x0 + 40), (-g, -g + 60), (0, zs), "F2", "3 × fornir")
        self._bok_skosny(mid, "bok P", x1 - t, x1, yt)
        self.plyta(mid, "plecy schowka", (x0, x1 - t), (yt - t, yt), (0, zs), "F2", "—", plan=True)
        self.plyta(mid, "strop schowka", (x0, x1 - t), (-g, yt), (zs, zs + t), "F2", "lewa ABS 1", plan=False)
        self.plyta(mid, "panel rewizyjny nad schowkiem", (x0, x0 + t), (-g + 2, yt), (zs + t + 2, self.zgora(x0) - 14), "F2", "4 × ABS", plan=False)
        for z in m["polki"]:
            self.plyta(mid, "półka schowka", (x0 + 2, x1 - t), (-g + 60, yt - t), (z, z + t), "F2", "lewa ABS 1", plan=False)
        for i in range(m.get("przegrodki", 0)):                              # pionowe przegródki na tace i deski, na samym dole
            y = -g + 60 + (gk - 60 - t) * (i + 1) / (m["przegrodki"] + 1)
            self.plyta(mid, "przegródka na tace 8 mm", (x0 + 2, x1 - t), (y - 4, y + 4), (0, m["polki"][0] - 1), "F2", "lewa ABS 1", plan=False)
        self._listwa_skosna(mid, x0, x1)

    def slupek_skosny(self, m, mid, x0, x1):
        """P3: słupek piekarnika pod biegiem schodów: 2 szuflady, wnęka, nad nią szafka z drzwiami o skośnej krawędzi. `wneka`: [dół, góra]."""
        t, g, gk = self.t, self.gl, m["gl"]
        yt, zc, (wa, wb) = -g + gk, self.s["cokol"]["wys"], m["wneka"]
        self._bok_skosny(mid, "bok L", x0, x0 + t, yt)
        self._bok_skosny(mid, "bok P", x1 - t, x1, yt)
        zg = self.zgora(x1) - 20
        for z in (zc, wa - t, wb, *m.get("polki", []), zg - t):
            self.plyta(mid, "wieniec / półka", (x0 + t, x1 - t), (-g + (2 if z == wa - t else 0), yt), (z, z + t), "F2" if z == wa - t else "F3", "przód ABS 1", plan=False)
        d = m["szuflady"]
        for i, (a, b) in enumerate(zip(d[:-1], d[1:])):
            self.fronty(mid, x0, x1, [a, b], self.c["front"], uchwyt=False, ruch="szuflada", nr0=i)
            self.szuflada_pod(mid, x0, x1, a, b, i, self.wkl(m, i), yt)
        self._dno_frezu(mid, x0, x1)
        n1 = len(self.czesci[mid])
        self._skos_front(mid, x0, x1, wb)
        self.oznacz(mid, n1, ("drzwi", len(d) - 1, (x0 + self.fu / 2, -g - self.fr), -1))
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=3))
        self._listwa_skosna(mid, x0, x1)

    def _dno_frezu(self, mid, x0, x1):
        """Tam, gdzie linia frezu jest prawdziwą szczeliną między frontami, zamyka ją stała listwa — linia wygląda tak samo na całej długości."""
        a, b = self.c["frez"]
        self.czesci[mid].append(pudlo(x0 + self.fu / 2, x1 - self.fu / 2, -self.gl - self.fr + 11, -self.gl, a, b, self.c["front"], r=0, nazwa="front — dno frezu", plan=False))

    def szuflada_pod(self, mid, x0, x1, a, b, nr, wkl, yt):
        """Szuflada standardowa w ciągu głębszym niż jej korpus."""
        self.szuflada(mid, x0, x1, a, b, nr, wkl)

    def schowek_boczny(self, m, mid, x0, x1):
        """P4: wąski stały front obok drzwi spiżarni; za nim płytkie półki otwarte na przejście (bok L). Front wystaje 15 mm przed bok — tworzy wrąb dla skrzydła."""
        t, g, f, zs, w = self.t, self.gl, self.fr, m["schowek_do"], m.get("wrab", 15)
        q, fr = self.fu / 2, self.c.get("frez")
        zc = self.s["cokol"]["wys"]
        kon = [(zc + q, fr[0]), (fr[1], zs - q)] if fr else [(zc + q, zs - q)]
        for k, (a, b) in enumerate(kon):
            self.czesci.setdefault(mid, []).append(pudlo(x0 + q, x1 - q, -g - f, -g, a, b, self.c["front"], r=.6, nazwa="panel stały" if k == 0 else "front — część nad frezem"))
        self.formatka(mid, "panel stały", zs - zc - 2 * q, x1 - x0 - 2 * q, f, self.c["front"], "4 × ABS; frez 20 × 11")
        self.plyta(mid, "panel stały górny", (x0 + q, x1 - q), (-g - f, -g), (zs + q, self.z1 - q), self.c["front"], "4 × ABS")
        if fr:
            self._dno_frezu(mid, x0, x1)
        yt = m.get("yt", 40)
        mp = m.get("wnetrze", "F2")
        zk = m.get("korpus_do", self.z1 - 20)
        self._bok_prosty(mid, "bok P", x1 - t, x1, yt, zk, "F3")
        self.plyta(mid, "plecy schowka", (x0 + w, x1 - t), (yt - t, yt), (0, zs), mp, "lewa ABS 1")
        self.plyta(mid, "słupek zamkowy", (x0 + w, x0 + w + 40), (-g, -g + 40), (zc, zs), self.c["front"], "2 × ABS")
        self.plyta(mid, "panel nad schowkiem", (x0 + w, x0 + w + t), (-g + 2, yt), (zs + t, zk), self.c["front"], "ABS", plan=False)
        for z in [0] + m["polki"] + [zs]:
            self.plyta(mid, "półka schowka" if 0 < z < zs else "dno / strop schowka", (x0 + w + 1, x1 - t), (-g + (49 if z == 0 else 41), yt - t), (z, z + t), mp, "lewa ABS 1", plan=False)
        self.okucia.append(dict(ciag=self.id, modul=mid, okucie="podpórka półki z blokadą", szt=4 * len(m["polki"])))

    def panel_instalacyjny(self, m, mid, x0, x1):
        """P4: stały panel pod skosem z tabletem i włącznikiem. Za nim kanał instalacyjny gł. 12 cm, dalej schowek dostępny z szafki nad garażem robota."""
        t, g, k = self.t, self.gl, m.get("kanal", 120)
        zc, pb = self.s["cokol"]["wys"], m["polka_z"]
        self._skos_front(mid, x0, x1, zc, nazwa="panel stały (osprzęt)")
        wc = self.s["cokol"]["cofniecie"] - self.fr + 18
        zg = self.zgora(x1) - 20
        self.plyta(mid, "przegroda garażu robota", (x1 - t, x1), (-g + wc, 0), (0, pb - t), m.get("wnetrze", "F3"), "przód ABS 1")
        self.plyta(mid, "ścianka kanału", (x0, x1 - t), (-g + k, -g + k + t), (0, zg), "F3", "—")
        self.plyta(mid, "bok kanału", (x1 - t, x1), (-g, -g + k + t), (pb - t, zg), "F3", "przód ABS 1")
        self.plyta(mid, "dno schowka bocznego", (x0, x1), (-g + k + t, 0), (pb - t, pb), "F3", "—", plan=False)
        self._listwa_skosna(mid, x0, x1)

    def uniwersalny(self, m, mid, x0, x1):
        """P4: moduł uniwersalny pod niską częścią schodów. Dziś: szafka z dwojgiem drzwi, przegrodą i półkami. stan {"pies": 1}: po zdjęciu drzwi, przegrody, półek i cokołu — wnęka z ramą w licu."""
        t, g, zc, h = self.t, self.gl, self.s["cokol"]["wys"], m.get("hpl", 12)
        pies = self.stan.get(mid, {}).get("pies")
        xs = x0 + m["przegroda"]
        wc = self.s["cokol"]["cofniecie"] - self.fr + 18
        W = "HPL"
        for n, a, b in (("bok L", x0, x0 + t), ("bok P", x1 - t, x1)):
            self._bok_prosty(mid, n, a, b, 0, self.zgora(b) - 20, W)
        self.plyta(mid, "posadzka wnęki — kompakt", (x0 + t, x1 - t), (-g + wc, 0), (0, h), W, "przód faza", plan=False)
        self.plyta(mid, "plecy — kompakt", (x0 + t, x1 - t), (-8, 0), (h, self.zgora(x1 - t) - 20), W, "—", plan=False, rozkroj=False)
        a, b = x0 + t, x1 - t                                                  # plecy i podsufitka idą za skosem
        pl = Polygon([(a + .5, self.zgora(x1 - t) - 19.5), (b, self.zgora(x1 - t) - 19.5), (a + .5, self.zgora(a) - 30.5)])
        self.czesci[mid].append(wyciag(pl, -8, 0, W, "xz", nazwa="plecy — kompakt, część skośna", plan=False, widok=False))
        self.formatka(mid, "plecy — kompakt", self.zgora(a) - 30 - h, b - a, 8, W, "góra po skosie")
        a, b = a + .5, b - .5
        su = Polygon([(a, self.zgora(a) - 30), (b, self.zgora(b) - 30), (b, self.zgora(b) - 22), (a, self.zgora(a) - 22)])
        self.czesci[mid].append(wyciag(su, -g + 2, -9, W, "xz", nazwa="podsufitka — kompakt", plan=False))
        self.formatka(mid, "podsufitka — kompakt", math.hypot(b - a, self.zgora(a) - self.zgora(b)), g - 11, 8, W, "przód faza")
        if not pies:
            self.plyta(mid, "przegroda zdejmowana", (xs - t / 2, xs + t / 2), (-g, -g + m["gl_polki"]), (zc, self.zgora(xs + t / 2) - 32), "F3", rozkroj=False)
            self.plyta(mid, "przegroda zdejmowana — dół za cokołem", (xs - t / 2, xs + t / 2), (-g + wc, -g + m["gl_polki"]), (h, zc), "F3", "—", plan=False, rozkroj=False)
            self.formatka(mid, "przegroda zdejmowana", self.zgora(xs + t / 2) - 32 - h, m["gl_polki"], t, "F3", f"przód ABS 1; podcięcie pod cokół {wc:.0f} × {zc - h:.0f}")
            for z in m.get("polki", []):
                self.plyta(mid, "półka zdejmowana", (x0 + t + 1, xs - t / 2 - 1), (-g + 22, -g + m["gl_polki"]), (z, z + t), "F3", "przód ABS 1", plan=False)
            for nr, (p, q) in enumerate(((x0, xs), (xs, x1))):
                n1 = len(self.czesci[mid])
                self._skos_front(mid, p, q, zc)
                self.oznacz(mid, n1, ("drzwi", nr, (p + self.fu / 2, -g - self.fr), -1))
            self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=5))
            self._listwa_skosna(mid, x0, x1)
        else:                                                                 # rama w licu frontów zakrywa krawędzie korpusu; niski koniec zostaje zamknięty
            r_, xe = m["rama"]["szer"], m["rama"]["koniec"]
            q = self.fu / 2
            zew = Polygon([(x0 + q, 0), (x1 - q, 0), (x1 - q, self.zgora(x1 - q)), (x0 + q, self.zgora(x0 + q))])
            wew = Polygon([(x0 + r_, -10), (x0 + xe, -10), (x0 + xe, self.zgora(x0 + xe) - r_ * 1.24), (x0 + r_, self.zgora(x0 + r_) - r_ * 1.24)])
            self.czesci[mid].append(wyciag(zew.difference(wew), -g - self.fr, -g, self.c["front"], "xz", nazwa="rama wnęki", plan=False))
            self._listwa_skosna(mid, x0, x1)

    def skosny(self, m, mid, x0, x1):
        t, g, u = self.t, self.gl, m["uklad"]
        gk = m.get("gl", g)                                                  # głębokość korpusu od lica
        yt = -g + gk
        zd = self.s["cokol"]["wys"]
        n0 = len(self.czesci.get(mid, []))
        if u == "SK":
            self._skos_front(mid, x0, x1, zd, nazwa="panel stały — klin")
            xk = self.c["skos"]["z0"] / self.c["skos"]["spadek"]              # tu skos dochodzi do posadzki
            self._listwa_skosna(mid, x0, min(xk - 12, (self.c["skos"]["z0"] - zd - 20) / self.c["skos"]["spadek"]))      # niżej krawędź zamyka sam cokół
            yc = -g - self.fr + self.s["cokol"]["cofniecie"]
            xs = self._koniec_cokolu()
            self.czesci[mid].append(wyciag(Polygon([(xs, 0), (xk - 12, 0), (xs, zd - 2)]), yc, yc + 16, self.c["cokol"], "xz", nazwa="cokół — zakończenie skośne", plan=False))
            self.formatka(mid, "cokół — zakończenie skośne", xk - 12 - xs, zd - 2, 16, self.c["cokol"], "cięcie po skosie biegu; dół uszczelka")
            return
        wc = self.s["cokol"]["cofniecie"] - self.fr + 18                     # dół przegrody cofnięty za cokół

        def bok(n, a, b):
            mw = m.get("wnetrze", "F3")
            self.plyta(mid, n, (a, b), (-g, yt), (zd, self.zgora(b) - 20), mw, rozkroj=False)
            self.plyta(mid, n + " — dół za cokołem", (a, b), (-g + wc, yt), (0, zd), mw, "—", plan=False, rozkroj=False)
            self.formatka(mid, n, self.zgora(b) - 20, yt + g, b - a, mw, f"przód ABS 1; podcięcie pod cokół {wc:.0f} × {zd:.0f}")   # jedna płyta od posadzki
        if u in ("PAN", "SD", "SR"):
            if u == "PAN":                                                   # przegroda między słupkiem a szafą: zdejmowana płyta rewizyjna od strony szafy
                bok("przegroda / rewizja LZ-J", x1 - t, x1)
                self._skos_front(mid, x0, x1, zd, nazwa="panel stały (osprzęt)")
            else:
                if m["id"] != self.c["moduly"][1]["id"]:
                    bok("przegroda L", x0, x0 + t)
                if u == "SR":
                    bok("przegroda P", x1 - t, x1)
                otw = None
                if m.get("otwor"):
                    xc = (x0 + x1) / 2
                    otw = (xc - m["otwor"][0] / 2, xc + m["otwor"][0] / 2, m["otwor"][1])
                    n1 = len(self.czesci[mid])
                n1 = len(self.czesci.get(mid, []))
                if m.get("podzial"):                                          # P3: dół — garaż robota (front zaczyna się nad otworem), góra — szafka z osobnymi drzwiami
                    pa, pb = m["podzial"]
                    self.plyta(mid, "dno szafki nad garażem", (x0 + t, x1 - t), (-g + 2, -g + m["gl_polki"]), (pb - t, pb), "F2", "przód ABS 1", plan=False)
                    self._dno_frezu(mid, x0, x1)
                    zw_ = m.get("zawias", "L")
                    ns = len(self.czesci[mid])
                    self._skos_front(mid, x0, x1, pb)
                    self.oznacz(mid, ns, ("drzwi", 1, (x0 + self.fu / 2 if zw_ == "L" else x1 - self.fu / 2, -g - self.fr), -1 if zw_ == "L" else 1))
                    n1 = len(self.czesci[mid])
                    self._skos_front(mid, x0, x1, m["otwor"][1], None, zd=pa)
                    self.czesci[mid].append(pudlo(x0 + self.fu / 2, x1 - self.fu / 2, -g - self.fr + 1, -g, m["otwor"][1] - 1, m["otwor"][1] + 1.6, "GRAFIT", nazwa="opaska otworu", plan=False))
                    otw = None
                else:
                    self._skos_front(mid, x0, x1, zd, otw)
                zw = m.get("zawias", "L")
                r = ("drzwi", 0, (x0 + self.fu / 2 if zw == "L" else x1 - self.fu / 2, -g - self.fr), -1 if zw == "L" else 1)
                if otw:                                                      # opaska otworu w grubości frontu (górna — na drzwiach)
                    self.czesci[mid].append(pudlo(otw[0], otw[1], -g - self.fr - .5, -g, otw[2] - 2, otw[2], "GRAFIT", nazwa="opaska otworu", plan=False))
                    for q in ((otw[0], otw[0] + 2), (otw[1] - 2, otw[1])):
                        self.czesci[mid].append(pudlo(*q, -g - self.fr - .5, -g, zd + 2, otw[2], "GRAFIT", nazwa="opaska otworu", plan=False))
                zg = self.zgora(x0 if zw == "L" else x1)
                self.oznacz(mid, n1, r)
                for z in m.get("polki", []):
                    gp = m.get("gl_polki", gk)
                    z2 = self.zgora(x1) - 30
                    if z < z2:
                        self.plyta(mid, "półka", (x0 + (m["polki_x"][0] if m.get("polki_x") else t + 1), x1 - t - 1), (-g + 30, -g + 30 + gp), (z, z + t), "F3", "przód ABS 1", plan=False)
                if u == "SD" and m.get("polki"):
                    bok("przegroda P", x1 - t, x1)
                self.okucia.append(dict(ciag=self.id, modul=mid, okucie="zawias 110° z domykiem", szt=2 + int(zg / 600)))
        elif u == "SW":                                                      # moduł wysuwny: front + skrzynia na prowadnicach ciężkich
            bok("przegroda P", x1 - t, x1)
            n1 = len(self.czesci[mid])
            self._skos_front(mid, x0, x1, zd)
            a, b, h = x0 + t + 16, x1 - t - 16, max(self.zgora(x1) - 60, 150)
            h = min(h, 620)
            gl = m["wysuw"]
            zs = zd + 12
            for q in ((a, a + 16), (b - 16, b)):
                self.plyta(mid, "bok skrzyni", q, (-g, -g + gl), (zs, h), "F3", "góra ABS 1", plan=False)
            self.plyta(mid, "dno skrzyni", (a + 16, b - 16), (-g, -g + gl), (zs, zs + 16), "F3", "—", plan=False)
            self.plyta(mid, "tył skrzyni", (a + 16, b - 16), (-g + gl - 16, -g + gl), (zs + 16, h), "F3", "góra ABS 1", plan=False)
            self.oznacz(mid, n1, ("wysuw", 0))
            self.okucia.append(dict(ciag=self.id, modul=mid, okucie=f"prowadnica ciężka, pełny wysuw {gl}, ≥ 80 kg (para)", szt=1))
        # listwa skośna zamykająca szczelinę między frontami a płytą biegu
        self._listwa_skosna(mid, x0, x1)

    def _koniec_cokolu(self):
        """x, w którym cokół (z zapasem na listwę skośną) dochodzi do skosu."""
        return (self.c["skos"]["z0"] - (self.s["cokol"]["wys"] - 2) - 9) / self.c["skos"]["spadek"]

    def _listwa_skosna(self, mid, x0, x1):
        s = self.c["skos"]
        x0, x1 = max(x0 + .3, (s["z0"] - s.get("z_max", 1e9)) / s["spadek"]), x1 - .3      # styk listew sąsiednich modułów; na odcinku poziomym listwy nie ma
        if x1 <= x0:
            return
        ml = s.get("listwa", "F2")
        za, zb = self.zgora(x0), self.zgora(x1)
        self.czesci.setdefault(mid, []).append(wyciag(Polygon([(x0, za - 18), (x1, zb - 18), (x1, zb - .5), (x0, za - .5)] if "z_max" in s else [(x0, za - 8), (x1, zb - 8), (x1, zb + 10), (x0, za + 10)]), -self.gl, -self.gl + 60, ml, "xz", nazwa="listwa skośna", plan=False))
        self.formatka(mid, "listwa skośna", math.hypot(x1 - x0, zb - za), 60, 18, ml, "przód ABS 1; końce cięte pionowo")

    # ------------------------------------------------------------ cokół, blendy, panele
    def dodatki(self):
        c, f = self.c, self.fr
        M = c["moduly"]
        for i, b in enumerate(c.get("blendy", [])):
            self.plyta(f"{self.id}-BL{i + 1}", "blenda", tuple(b["x"]), (-self.gl - f, -self.gl), (0 if c["front"] in ("F2", "F4") else self.z0, self.z1), c["front"], "4 × ABS")
        for p in c.get("panele", []):
            self.plyta(p["id"], p["opis"], tuple(p["x"]), tuple(p["y"]), tuple(p["z"]), p["mat"], "4 × ABS")
        if c.get("cokol"):
            cof = self.s["cokol"]["cofniecie"]
            kon = [m for m in M if m["uklad"] not in ("OTW", "PANEL", "DRZWI", "WISZ")]
            otw = next((m for m in M if m.get("otwor")), None)
            a = min([m["x"] for m in kon] + [b["x"][0] for b in c.get("blendy", [])])
            b = max([m["x"] + m["szer"] for m in kon] + [q["x"][1] for q in c.get("blendy", [])])
            h = self.s["cokol"]["wys"] - 2
            if any(m["uklad"] == "SL" and not m.get("cokol_ciagly") for m in kon):                         # boki słupka stoją na posadzce — cokół między bokami
                a, b = a + self.t, b - self.t
            if "skos" in c:                                                  # cokół do miejsca, w którym skos schodzi do posadzki
                b = int(self._koniec_cokolu())                               # pełny mm; szczelina < 1 mm do klina, żeby płyty się nie przenikały
            odc = [(a, b)]
            if otw:
                xc = otw["x"] + otw["szer"] / 2
                odc = [(a, xc - otw["otwor"][0] / 2), (xc + otw["otwor"][0] / 2, b)]
            uni = next((m for m in M if m["uklad"] == "UNI"), None)
            if uni:                                                          # P4: cokół przed modułem uniwersalnym jest osobnym, zdejmowanym odcinkiem
                u0, u1 = uni["x"], uni["x"] + uni["szer"]
                odc = [q for a1, b1 in odc for q in ([(a1, u0 - 1), (u0 + 1, u1 - 1), (u1 + 1, b1)] if a1 < u0 < b1 else [(a1, b1)])]
                if self.stan.get(uni["id"], {}).get("pies"):
                    odc = [q for q in odc if not (q[0] < (u0 + u1) / 2 < q[1])]
            for a1, b1 in odc:
                self.plyta(f"{self.id}-COK", "cokół", (a1, b1), (-self.gl - self.fr + cof, -self.gl - self.fr + cof + 16), (0, h), c["cokol"], "dół uszczelka")
            if c.get("led_cokol"):
                self.czesci[f"{self.id}-COK"].append(pudlo(a + 20, b - 20, -self.gl - 12, -self.gl - 2, h - 2, h, "LED", nazwa=f"LED {c['led_cokol']}", plan=False, widok=False))


def zbuduj(zab, stan=None):
    return {k: Ciag(k, c, zab["standard"], stan) for k, c in zab["ciagi"].items()}


def rozkroj_a_model(ciagi):
    """Każda płyta w modelu musi mieć wiersz w rozkroju i odwrotnie; dla płyt prostokątnych także te same wymiary (±1 mm)."""
    bl = []
    dol = " — dół za cokołem"
    for k, c in ciagi.items():
        R, B = collections.defaultdict(list), collections.defaultdict(list)
        for f in c.formatki:
            if f["element"].startswith(("kratka", "wyłożenie wnęki — laminat", "plecy — kompakt", "podsufitka — kompakt")) or f["mat"] in ("LED", "ALU", "GRAFIT", "GUMA"):
                continue                                                     # okładziny i kratki nie są płytami w bryle
            n = f["element"].removesuffix(" skośny")
            if n.startswith(("dno szuflady", "tył szuflady")):
                n = " ".join(n.split()[:2])
            R[f["modul"], n] += [f] * f["szt"]
        for mid, cz in c.czesci.items():
            gora = {}
            for q in cz:
                if q.mat in ("LED", "ALU", "GRAFIT", "GUMA") or q.nazwa.startswith(("front — ", "plecy — kompakt", "podsufitka — kompakt", "rama wnęki", "skrzydło — pas", "kratka")):
                    continue
                lo, hi = (list(map(float, v)) for v in q.bbox())
                if q.nazwa.endswith(dol):                                    # dolna część tej samej płyty
                    gora[q.nazwa.removesuffix(dol)][0][2] = lo[2]
                    continue
                gora[q.nazwa] = [lo, hi]
                B[mid, q.nazwa].append(gora[q.nazwa])
        for w in sorted(set(R) | set(B)):
            r, b = R.get(w, []), B.get(w, [])
            if len(r) != len(b):
                bl.append(f"{k} {w[0]}: „{w[1]}” — rozkrój {len(r)} szt., model {len(b)} szt.")
            elif "szuflady" not in w[1] and "skośn" not in w[1] and not (w[1] in ("front", "panel stały (osprzęt)", "panel stały") and "frez" in c.c):
                wr = sorted(sorted((f["dl"], f["szer"], f["grub"])) for f in r)
                wb = sorted(sorted(h - l for l, h in zip(*q)) for q in b)
                if any(abs(x - y) > 1 for p, q in zip(wr, wb) for x, y in zip(p, q)):
                    bl.append(f"{k} {w[0]}: „{w[1]}” — wymiary rozkroju {wr} ≠ model {[[round(v, 1) for v in q] for q in wb]}")
    return bl


def kontrola(zab):
    """Spójność wymiarowa ciągów: moduły przylegają, szuflady mieszczą się w korpusie, fronty ≥ 100 mm."""
    bl = []
    s = zab["standard"]
    for k, c in zab["ciagi"].items():
        M = c["moduly"]
        for a, b in zip(M[:-1], M[1:]):
            if abs(a["x"] + a["szer"] - b["x"]) > 0.5:
                bl.append(f"{k}: przerwa/nakładka między {a['id']} i {b['id']} ({a['x'] + a['szer']} ≠ {b['x']})")
        nl = c.get("nl", s["szuflady"]["nl"])
        if any(m["uklad"] in ("S2", "S3") for m in M) and c["korpus"]["gl"] - 10 < nl + 3:
            bl.append(f"{k}: głębokość wewnętrzna < {nl + 3} mm (szuflady NL {nl})")
    return bl
