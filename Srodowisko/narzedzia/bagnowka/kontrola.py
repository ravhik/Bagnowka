# -*- coding: utf-8 -*-
"""Kontrola koordynacyjna modelu: kolizje 3D, strefy użytkowe i serwisowe, odstępy, ergonomia, dostępność osprzętu, źródła danych.
Wynik: lista dict(kat, id, opis, wartosc, wymog, zrodlo, wynik) — wynik: OK | UWAGA | BŁĄD."""
import hashlib
import json
import math

import yaml
from shapely.geometry import Point, box
from shapely.ops import unary_union

from . import sciezki as S, zabudowa

TOL = 3.0                      # dopuszczalne zagłębienie brył [mm]


def cz(e):
    """Części do kontroli: dla brył skośnych (bieg schodów) — plastry o właściwej wysokości."""
    return e.meta.get("kolizja") or e.czesci


class Kontrola:
    def __init__(self, m):
        self.m = m
        self.w = yaml.safe_load((S.DANE / "wymagania.yaml").read_text(encoding="utf-8"))
        self.wyn = []

    def dodaj(self, kat, id, opis, wartosc="", wymog="", zrodlo="", wynik="OK"):
        self.wyn.append(dict(kat=kat, id=id, opis=opis, wartosc=wartosc, wymog=wymog, zrodlo=zrodlo, wynik=wynik))

    def wszystko(self):
        for f in (self.zrodla, self.zabudowy, self.kolizje, self.strefy, self.odstepy, self.ergonomia, self.glowy, self.osprzet, self.gniazda, self.natezenie, self.moce, self.szczeliny, self.wiszace, self.wlot_plyty, self.swiatlo_drzwi, self.robot, self.scenariusze):
            f()
        return self.wyn

    # ------------------------------------------------------------
    def zrodla(self):
        lock = json.loads((S.DANE / "zrodla.lock.json").read_text(encoding="utf-8"))
        zm = [k for k, v in lock.items() if hashlib.sha256((S.PROJEKT / v["plik"]).read_bytes()).hexdigest() != v["sha256"]]
        self.dodaj("źródła", "lock", "Dokumenty wejściowe niezmienione od migracji" if not zm else f"Zmienione dokumenty: {', '.join(zm)} — sprawdzić dane", f"{len(lock) - len(zm)}/{len(lock)}", "wszystkie", "dane/zrodla.lock.json", "OK" if not zm else "BŁĄD")

    def zabudowy(self):
        bl = zabudowa.kontrola(self.m.zb)
        self.dodaj("zabudowy", "moduły", "Moduły przylegają, szuflady mieszczą się w korpusach" if not bl else "; ".join(bl), f"{len(bl)} błędów", "0", "dane/zabudowy.yaml", "OK" if not bl else "BŁĄD")

    def _rodzina(self, e):
        """Zbiory, w których styk/przenikanie jest zamierzone (urządzenie w zabudowie, blat na szafkach, osprzęt w ścianie)."""
        r = {e.id}
        w = e.meta.get("w") if isinstance(e.meta, dict) else None
        if w:
            r |= set(w)
        if e.meta.get("ciag"):
            r.add(e.meta["ciag"])
        return r

    def kolizje(self):
        m = self.m
        el = [e for e in m.elementy if e.id not in ("SCIANY", "PLYTA-GRUNT", "STROP", "PODLOGA-P1", "PODLOGA-P2") and not e.id.startswith(("L1-", "L2-"))]
        bb = {e.id: e.bbox() for e in el}
        ozn = {"B-KA": "KA", "B-KC": "KC", "B-P": "PE", "O-S7a": "KA", "O-S7b": "KA", "O-S7c": "KA", "KW-1": "KC", "EKR-1": "KC", "KD-1": "KA", "KD-BL1": "KA", "KS-1": "KC"}
        par, n = [], 0
        for i, a in enumerate(el):
            for b in el[i + 1:]:
                (la, ha), (lb, hb) = bb[a.id], bb[b.id]
                if (la + TOL > hb).any() or (lb + TOL > ha).any():
                    continue
                ra, rb = self._rodzina(a) | {ozn.get(a.id, a.id)}, self._rodzina(b) | {ozn.get(b.id, b.id)}
                if ra & rb:
                    continue
                if {a.typ, b.typ} & {"EL-KONTAKTRON"} and "stolarka" in (a.grupa, b.grupa):
                    continue                                                # czujnik montowany na ramie
                n += 1
                naj = 0
                for p in cz(a):
                    lp, hp = p.bbox()
                    for q in cz(b):
                        lq, hq = q.bbox()
                        if (lp + TOL > hq).any() or (lq + TOL > hp).any() or getattr(p, "symbol", False) or getattr(q, "symbol", False):
                            continue
                        dz = min(hp[2], hq[2]) - max(lp[2], lq[2])
                        g = p.sylwetka("z").buffer(-TOL / 2).intersection(q.sylwetka("z").buffer(-TOL / 2))
                        if g.is_empty or dz <= TOL:
                            continue
                        gx = p.sylwetka("y").buffer(-TOL / 2).intersection(q.sylwetka("y").buffer(-TOL / 2))
                        if gx.is_empty:
                            continue
                        x0, y0, x1, y1 = g.bounds
                        naj = max(naj, min(dz, x1 - x0, y1 - y0))
                if naj > TOL:
                    par.append((a, b, naj))
        dop = {("osprzet", "w meblu")}
        for a, b, g in par:
            inst = next((e for e in (a, b) if e.grupa == "instalacja"), None)
            mebl = b if inst is a else a
            if inst is not None and (mebl.meta.get("ciag") or mebl.id in ("S-RTV", "S-ZABTV", "S-TV", "K-OKAP", "K-LOD", "K-PIEK", "K-ZMYW", "S-AMPL", "P-CHLOD") or mebl.grupa == "zabudowa"):
                self.dodaj("kolizje", f"{inst.id} × {mebl.id}", "osprzęt za meblem/urządzeniem — zamierzone, wymaga wycięcia lub wnęki", f"{g:.0f} mm", "wycięcie", "model 3D", "OK")
            else:
                dk = {"DEK-FIKUS"}
                miek = any(e.typ in dk or any(c.mat == "T1" for c in e.czesci) for e in (a, b))
                self.dodaj("kolizje", f"{a.id} × {b.id}", f"{a.nazwa[:40]} / {b.nazwa[:40]}", f"{g:.0f} mm", "≤ 3 mm", "model 3D", "UWAGA" if miek else "BŁĄD")
        # elementy w ścianach
        sc = m.obrys_scian(1100)
        for e in el:
            if e.grupa in ("wyposazenie", "zabudowa") and e.id not in ("SCHODY",) and not e.id.startswith(("K-O", "B-K", "B-P")):
                for c in e.czesci:
                    lo, hi = c.bbox()
                    if hi[2] > 2810:
                        self.dodaj("kolizje", f"{e.id} × STROP", f"{e.nazwa[:50]} powyżej stropu", f"+{hi[2]:.0f}", "≤ +2800", "model 3D", "BŁĄD")
                        break
                    z = (max(lo[2], 0) + min(hi[2], 2800)) / 2
                    g = c.sylwetka("z").buffer(-TOL).intersection(m.obrys_scian(z) if abs(z - 1100) > 800 or e.id.startswith("KB") else sc)
                    if g.area > 400:
                        self.dodaj("kolizje", f"{e.id} × ściana", f"{e.nazwa[:50]}: {c.nazwa}", f"{g.area / 100:.0f} cm²", "0", "model 3D", "BŁĄD")
                        break
        self.dodaj("kolizje", "podsumowanie", f"Sprawdzono {len(el)} elementów, {n} par bliskich", f"{len(par)} przenikań", "", "model 3D", "OK")

    def strefy(self):
        """Strefa użytkowa ma być wolna (tolerowane: krzesła, hokery); strefa serwisowa — dostępna po odsunięciu mebli ruchomych."""
        m = self.m
        stale = [e for e in m.elementy if e.grupa in ("zabudowa", "architektura", "wyposazenie", "stolarka") and e.id not in ("STROP", "PODLOGA-P1", "PODLOGA-P2", "PLYTA-GRUNT", "SCIANY") and not e.id.startswith(("L1-", "L2-"))]
        ruch = ("MEB-KRZ", "MEB-HOKER", "MEB-FOTEL", "MEB-STOLIK", "DEK-", "OSW-LAMPA")
        for rodz in ("uzyt", "serw"):
            for e in m.elementy:
                k = e.meta.get("kat")
                if not isinstance(k, dict) or not k.get(rodz) or e.grupa == "oswietlenie":
                    continue
                if rodz == "serw" and (k["kat"] in ("meble", "dekoracje") or k["mont"] == "blat" and e.typ.startswith("AGD-") and e.typ != "AGD-PLYTA-60"):
                    continue
                if k["kat"] == "dekoracje":                                   # aranżacja — nie ma własnej strefy użytkowania
                    continue
                if rodz == "uzyt" and e.grupa == "instalacja":                # gniazda za urządzeniami są zamierzone; przyciski i panele sprawdza osprzet()
                    continue
                for b in k[rodz]:
                    from .model import strefa
                    pl, z0, z1 = strefa(b, e.xyz, e.rot)
                    ob = e.ob.obrys("z")
                    pl = pl.difference(ob.buffer(5))
                    if pl.is_empty:
                        continue
                    zaj, kto = [], []
                    for q in stale:
                        if q.id == e.id or self._rodzina(e) & self._rodzina(q) or (e.meta.get("w") and q.meta.get("ciag") in e.meta["w"]):
                            continue
                        if q.typ.startswith(ruch) if q.typ else False:
                            continue
                        lo, hi = q.bbox()
                        if hi[2] <= z0 + 20 or lo[2] >= z1 - 20 or not box(lo[0], lo[1], hi[0], hi[1]).intersects(pl):
                            continue
                        for c in cz(q):
                            l2, h2 = c.bbox()
                            if h2[2] > z0 + 20 and l2[2] < z1 - 20 and not getattr(c, "symbol", False):
                                g = c.sylwetka("z").intersection(pl)
                                if g.area > 300:
                                    zaj.append(g)
                                    kto.append(q.id)
                    sc = m.obrys_scian(min(max((z0 + z1) / 2, 50), 2700)).intersection(pl)
                    if sc.area > 300 and e.grupa != "instalacja":
                        zaj.append(sc)
                        kto.append("ściana")
                    ud = unary_union(zaj).area / pl.area if zaj else 0
                    if ud > .02:
                        nz = {"uzyt": "strefa użytkowa", "serw": "strefa serwisowa"}[rodz]
                        ukr = e.grupa == "instalacja"
                        self.dodaj("strefy", e.id, f"{nz} częściowo zajęta przez {', '.join(sorted(set(kto))[:4])}", f"{ud * 100:.0f} %", "≤ 2 %" if rodz == "uzyt" else "dostęp po demontażu", "biblioteka: " + k["nazwa"][:40],
                                   "OK" if rodz == "serw" and (ukr or ud < .5) else "UWAGA")

    def moce(self):
        """Typowe jednoczesne moce odbiorników na obwodach gniazd (wymagania.yaml → moce_typowe) wobec prądu zabezpieczenia 1-fazowego."""
        P = self.w.get("moce_typowe", {})
        zl = {}
        for p in self.m.inst["punkty"]:
            if p["id"] in P:
                zl.setdefault(p["obwod"], []).append(p["id"])
        for c in self.m.inst["obwody"]:
            if c["id"] in zl and "3P" not in c["prot"]:
                w, i = sum(P[q] for q in zl[c["id"]]), int("".join(x for x in c["prot"].split("B")[-1] if x.isdigit()))
                gr = i * .23
                self.dodaj("elektryka", c["id"], f"jednoczesna moc odbiorników: {', '.join(zl[c['id']])}", f"{w:.1f} kW".replace(".", ","), f"≤ {gr:.1f} kW ({c['prot']})".replace(".", ","), "wymagania.yaml: moce_typowe", "OK" if w <= gr else "BŁĄD")

    def wiszace(self):
        """Każdy panel, blenda i kratka musi przylegać (≤ 1,5 mm) do innej części zabudowy, ściany lub posadzki."""
        m = self.m
        cz_ = [(e.id, *c.bbox()) for e in m.elementy if e.grupa == "zabudowa" for c in e.czesci]
        zle = []
        for k, c in m.zb["ciagi"].items():
            for q in c.get("panele", []):
                lo, hi = m.el(q["id"]).bbox()
                if lo[2] > 1.5 and not any(i != q["id"] and (a - 1.5 <= hi).all() and (lo - 1.5 <= b).all() for i, a, b in cz_):
                    zle.append(q["id"])
        self.dodaj("zabudowy", "panele", "Panele, blendy i kratki przylegają do zabudowy" + (f": wiszą {', '.join(zle)}" if zle else ""), f"{len(zle)}", "0", "P-42", "OK" if not zle else "BŁĄD")

    def wlot_plyty(self):
        kr = [q for c in self.m.zb["ciagi"].values() for q in c.get("panele", []) if q["id"] == "KA-KR"]
        s = sum((q["x"][1] - q["x"][0]) * (q["z"][1] - q["z"][0]) for q in kr) / 100 * .6                  # 60 % prześwitu kratki
        self.dodaj("zabudowy", "wlot płyty", "Wlot powietrza do płyty indukcyjnej (kratka, 60 % prześwitu)", f"{s:.0f} cm²", "≥ 100 cm²", "Bosch: wentylacja płyt indukcyjnych", "OK" if s >= 100 else "BŁĄD")

    def swiatlo_drzwi(self):
        """Pas 60 cm po obu stronach otworu drzwiowego wolny od obudów pionów i stałej zabudowy (P-47: pion S1 stał w świetle D4)."""
        b = yaml.safe_load((S.DANE / "budynek.yaml").read_text(encoding="utf-8"))
        pio = [(k, box(*p["obudowa"]), p.get("obudowa_z", [0, 2800])) for k, p in b["instalacje"]["piony"].items() if p.get("obudowa") and p["kond"] == 0]
        drz = {k: o for k, o in {**{i: q for i, q in b["otwory"].items() if q.get("kond") == 0}, **self.m.ar["otwory"]}.items() if o["z"][0] == 0 and o["typ"] in ("drzwi", "otwor", "drzwi_wej") and not o.get("zamkniety")}
        zle = []
        for k, o in drz.items():
            x0, y0, x1, y1 = o["rect"]
            pas = box(x0, y0 - 600, x1, y1 + 600) if x1 - x0 > y1 - y0 else box(x0 - 600, y0, x1 + 600, y1)
            zle += [f"{n} w świetle {k} ({g.intersection(pas).bounds[2] - g.intersection(pas).bounds[0]:.0f} mm)" for n, g, z in pio if z[0] < o["z"][1] - 50 and g.intersection(pas).area > 400]
        self.dodaj("koordynacja", "światło drzwi", "Otwory drzwiowe wolne od pionów i obudów" + (": " + "; ".join(zle) if zle else ""), f"{len(drz)} otworów, {len(zle)} naruszeń", "0", "P-47", "OK" if not zle else "BŁĄD")

    def scenariusze(self):
        """Codzienne sytuacje rodziny (P3 §9): droga węższa niż wymagana albo konieczność przestawiania mebli to BŁĄD projektu, nie uwaga."""
        from .scenariusze import Scenariusze
        if "K-PIEK" not in {e.id for e in self.m.elementy} or "ZS" not in self.m.zb["ciagi"]:
            return
        for s in Scenariusze(self.m).wszystkie():
            self.dodaj("scenariusze", f"{s['nr']}", f"{s['sytuacja']} — {s['droga']} ({s['jak_czesto']}): {s['ocena']}", f"{s['cm']:.1f} cm".replace(".", ","), f"≥ {s['wymog']} cm", "brief_P3.md §9", s["wynik"])

    def robot(self):
        """Garaż robota: otwór wyjazdowy i wnęka mieszczą urządzenia klasy 42 × 49 × 60 cm (stacja) i Ø36 × 11 cm (robot), próg ≤ 20 mm."""
        c = self.m.zb["ciagi"].get("ZS")
        if not c:
            return
        q = next(x for x in c["moduly"] if x.get("otwor"))
        pl = next(x for x in c["panele"] if x["id"] == "ZS-PL")
        wys = self.m.ciagi["ZS"].zgora(q["x"] + q["szer"]) - 14
        pw = pl["x"][1] - pl["x"][0]
        ok = pw <= q["otwor"][0] - 2 and q["otwor"][0] >= 420 and q["otwor"][1] >= 130 and q["szer"] - 36 >= 500 and wys >= 900 and pl["z"][1] <= 20
        self.dodaj("koordynacja", "garaż robota", "Otwór, wnęka i próg dla robota", f"otwór {q['otwor'][0]} × {q['otwor'][1]}, wnęka {q['szer'] - 36} × {wys:.0f}, próg {pl['z'][1]}, płyta {pw} mm", "≥ 420 × 130; ≥ 500 × 900; ≤ 20; płyta < otwór", "Roborock B2, karty stacji", "OK" if ok else "BŁĄD")

    def szczeliny(self, z=500, szer=28):
        """Otwarte pionowe szczeliny 8–28 mm między zabudowami kuchni, widoczne z pomieszczenia (przekrój poziomy na wysokości z)."""
        m = self.m
        U = unary_union([c.sylwetka("z") for e in m.elementy if e.pom == "1.11" and (e.grupa == "zabudowa" or e.id in ("K-LOD", "K-ZMYW")) for c in e.czesci if c.V[:, 2].min() < z < c.V[:, 2].max() and "uchwyt" not in c.nazwa] + [m.obrys_scian(z)]).buffer(4, join_style="mitre").buffer(-4, join_style="mitre")      # fugi do 8 mm są zamierzone
        W = box(*m.pom["1.11"].bounds).difference(U).difference(box(*m.el("KB-1").ob.obrys("z").bounds))      # wnęka lodówki ma zamierzone szczeliny wentylacyjne

        def dostep(r):                                                       # część rzutu osiągalna z pomieszczenia przez prześwity szersze niż 2r
            g = W.buffer(-r)
            return max(getattr(g, "geoms", [g]), key=lambda q: q.area).buffer(r)
        zle = [g for g in getattr(dostep(4).difference(dostep(szer / 2).buffer(1)), "geoms", []) if g.geom_type == "Polygon" and g.area > 1500 and not g.buffer(-4).is_empty]
        self.dodaj("zabudowy", "szczeliny", "Otwarte szczeliny 8–28 mm w licach zabudowy" + ("" if not zle else ": " + "; ".join(f"({g.centroid.x:.0f}; {g.centroid.y:.0f})" for g in zle)), f"{len(zle)}", "0", "P-40", "OK" if not zle else "BŁĄD")

    def _pol(self, id):
        if id == "KOMINEK-OBRYS":
            b = self.m.ar["kominek"]["zabudowa"]
            return box(*b), (0, 2800)
        e = self.m.el(id)
        lo, hi = e.bbox()
        return e.ob.obrys("z"), (lo[2], hi[2])

    def _war(self, v, os):
        if isinstance(v, str) and "|" in v:                                   # "el:X:min|-8975" — element, a gdy go nie ma w wariancie: liczba
            a_, b_ = v.split("|")
            try:
                return self._war(a_, os)
            except StopIteration:
                return float(b_)
        if not isinstance(v, str):
            return float(v)
        _, id, st = v.split(":")
        g, z = self._pol(id)
        b = g.bounds
        if st == "szer":
            return b[2] - b[0]
        return {"x": (b[0], b[2]), "y": (b[1], b[3]), "z": z}[os][0 if st == "min" else 1]

    def ergonomia(self):
        for op, a, b, os, mn, zal, zr in self.w["ergonomia"]:
            try:
                d = abs(self._war(b, os) - self._war(a, os))
            except StopIteration:                                            # element nie występuje w tym wariancie
                continue
            self.dodaj("ergonomia", op, op, f"{d / 10:.1f} cm".replace(".", ","), f"min {mn / 10:.0f}, zalec. {zal / 10:.0f} cm", zr, "OK" if d >= zal - 1 else "UWAGA" if d >= mn - 1 else "BŁĄD")

    def _punkty(self, prefiksy):
        out = []
        for e in self.m.elementy:
            if e.id.startswith(tuple(prefiksy)) and e.grupa != "zabudowa" or e.id in prefiksy:
                out.append(e)
        return out

    def odstepy(self):
        for A, B, mn, zr in self.w["odstepy"]:
            for a in self._punkty(A):
                pa = Point(a.xyz[:2])
                for b in self._punkty(B):
                    if b.id == a.id or (a.pom == "1.13") != (b.pom == "1.13"):
                        continue
                    g = Point(b.xyz[:2]) if b.grupa in ("instalacja", "oswietlenie") else b.ob.obrys("z")
                    d = pa.distance(g)
                    if d < mn * 1.6 or b.grupa == "wyposazenie" and d < mn * 2:
                        self.dodaj("odstępy", f"{a.id} – {b.id}", zr, f"{d / 10:.0f} cm", f"≥ {mn / 10:.0f} cm", zr, "OK" if d >= mn - 2 else "BŁĄD")

    def glowy(self):
        g = self.w["glowy"]
        bl = 0
        for o in self.m.inst["oprawy"]:
            if o["typ"].startswith(("OSW-DL", "OSW-SPOT")):
                d = min(math.dist(o["xy"], q) for q in g["miejsca"])
                if d < g["promien"] - 2:
                    bl += 1
                    self.dodaj("oświetlenie", o["id"], "oprawa punktowa nad głową siedzącego", f"{d / 10:.0f} cm", f"≥ {g['promien'] / 10:.0f} cm", g["zrodlo"], "BŁĄD")
        self.dodaj("oświetlenie", "głowy", "Oprawy punktowe poza strefą głów siedzących", f"{bl} naruszeń", "0", g["zrodlo"], "OK" if not bl else "BŁĄD")
        bel = [box(*b["rect"]).buffer(60) for k, b in self.m.ar["belki"].items() if k == "Poz-0.1"]
        zle = [o["id"] for o in self.m.inst["oprawy"] if o["typ"].startswith(("OSW-DL", "OSW-SPOT")) and any(b.contains(Point(o["xy"])) for b in bel)]
        self.dodaj("konstrukcja", "Poz-0.1", "Puszki wtapiane poza obrysem nadciągu" if not zle else f"w obrysie: {zle}", f"{len(zle)}", "0", "PW K", "OK" if not zle else "BŁĄD")

    def osprzet(self):
        """Dostępność: przyciski i panele nie mogą być zasłonięte, gniazda w świetle otworów, wysokości w zakresach."""
        w = self.w["wysokosci"]
        otw = [(k, box(*o["rect"]).buffer(30), o["z"]) for k, o in self.m.ar["otwory"].items()]
        prz = [e for e in self.m.elementy if e.grupa in ("wyposazenie", "zabudowa", "architektura") and e.id not in ("SCIANY", "STROP", "PODLOGA-P1", "PODLOGA-P2", "PLYTA-GRUNT", "Poz-0.5") and not e.id.startswith(("L1", "L2"))]
        for p in self.m.inst["punkty"]:
            if p.get("mont") != "sciana" or p["typ"] == "EL-KONTAKTRON":
                continue
            for k, g, z in otw:
                if g.contains(Point(p["xy"])) and z[0] <= p["z"] <= z[1]:
                    self.dodaj("osprzęt", p["id"], f"punkt w świetle otworu {k}", "", "poza otworem", "architektura.yaml", "BŁĄD")
            if p["typ"] in ("EL-KL", "EL-PANEL-10", "EL-CZUJNIK", "EL-PIR"):
                r = math.radians(p["rot"])
                n = (math.sin(r), -math.cos(r))
                t = (n[1], -n[0])
                sz = 60
                q = unary_union([Point(p["xy"][0] + n[0] * d + t[0] * s, p["xy"][1] + n[1] * d + t[1] * s) for d in (40, 600) for s in (-sz, sz)]).convex_hull
                kto = [e.id for e in prz if any(c.bbox()[0][2] < p["z"] + 40 and c.bbox()[1][2] > p["z"] - 40 and not getattr(c, "symbol", False) and c.sylwetka("z").intersection(q).area > 400 for c in cz(e))]
                self.dodaj("osprzęt", p["id"], "swobodny dostęp / pole działania" if not kto else f"zasłonięty przez {', '.join(kto)}", "", "wolne 60 cm przed punktem", "kontrola", "OK" if not kto else "BŁĄD")
            lim = w.get(p["typ"])
            if lim and not lim[0] <= p["z"] <= lim[1]:
                uz = p.get("wys_uzas")                                       # świadome odstępstwo z uzasadnieniem w danych
                self.dodaj("osprzęt", p["id"], "wysokość poza zakresem" + (f" — {uz}" if uz else ""), f"{p['z'] / 10:.0f} cm", f"{lim[0] / 10:.0f}–{lim[1] / 10:.0f} cm", "standard projektu", "OK" if uz else "UWAGA")

    def gniazda(self):
        for pom, g in self.w["gniazda"].items():
            n = len([p for p in self.m.inst["punkty"] if p["pom"] == pom and p["typ"].startswith("EL-GN")])
            self.dodaj("elektryka", pom, "Liczba zestawów gniazd", str(n), f"≥ {g['min']}", g["zrodlo"], "OK" if n >= g["min"] else "UWAGA")
        ob = {c["id"]: c for c in self.m.inst["obwody"]}
        br = sorted({p["obwod"] for p in self.m.inst["punkty"] if p["obwod"].startswith(("RA-Q", "RG-Q")) and p["obwod"] not in ob})
        self.dodaj("elektryka", "obwody", "Każdy punkt ma obwód w tabeli obwodów" if not br else f"brak obwodów: {br}", f"{len(ob)} obwodów", "komplet", "instalacje.yaml", "OK" if not br else "BŁĄD")
        bez = [c["id"] for c in ob.values() if not str(c["rcd"]).strip() or str(c["rcd"]).startswith("—")]
        self.dodaj("elektryka", "RCD", "Obwody odbiorcze z ochroną RCD 30 mA", f"{len(ob) - len(bez)}/{len(ob)}", "wszystkie", "PN-HD 60364-4-41: gniazda ≤ 32 A i oświetlenie w domach — RCD ≤ 30 mA", "OK" if not bez else "BŁĄD")


def _natezenie(self):
    """Natężenie i równomierność w strefach wobec celów scen (wymagania.yaml)."""
    from .oswietlenie import Oswietlenie
    o = Oswietlenie(self.m)
    for sc in o.w["sceny_cele"]:
        for q in o.strefy(sc):
            if q["cel"]:
                self.dodaj("oświetlenie", f"{sc[:9]} — {q['strefa']}", f"scena {sc}", f"Em {q['Em']} lx, U0 {q['U0']:.2f}", f"≥ {q['cel'][0]} lx, ≥ {q['cel'][1]}", "E4B / PN-EN 12464-1", "OK" if q["ok"] else "BŁĄD")


Kontrola.natezenie = _natezenie


def podsumowanie(wyn):
    out = {}
    for w in wyn:
        out.setdefault(w["kat"], {"OK": 0, "UWAGA": 0, "BŁĄD": 0})[w["wynik"]] += 1
    return out
