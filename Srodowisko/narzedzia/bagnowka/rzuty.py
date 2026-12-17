# -*- coding: utf-8 -*-
"""Wspólne elementy rysunków generowane z modelu: rzut bazowy strefy, widoki ścian i przekroje (rzutowanie brył z zasłanianiem), symbole instalacyjne."""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, MultiLineString, Point, Polygon, box
from shapely.ops import unary_union

from . import obiekty
from .cad import _wiel, rzedna
from .ksztalt import Obiekt, rotm

W_GR = {"agd": "W-AGD", "armatura": "W-AGD", "meble": "W-MEBLE", "rtv": "W-MEBLE", "dekoracje": "W-MEBLE", "oswietlenie": "O-OPRAWA"}


# ================================================================= rzut
def blok_rzutu(r, typ, par=None):
    """Blok 2D obiektu biblioteki: linie z rzutu bryły (encje na warstwie 0 — kolor z wstawienia), białe tło, atrybut NR."""
    naz = f"B_{typ}" + ("" if not par else "_" + "_".join(f"{k}{v}" for k, v in par.items()))
    if naz not in r.d.blocks:
        b = r.d.blocks.new(naz)
        o = obiekty.zbuduj(typ, **(par or {}))
        r.wypelnij(o.obrys("z"), (255, 255, 255), w="0", cel=b)
        for ln, pole, mat, _n in o.widok("z", min_pole=60):
            for q in ln:
                b.add_lwpolyline(list(q.coords), dxfattribs={"layer": "0"})
    return naz


def wstaw(r, e, warstwa=None):
    k = e.meta["kat"]
    return r.m.add_blockref(blok_rzutu(r, e.typ, e.meta.get("par")), e.xyz[:2], dxfattribs={"layer": warstwa or W_GR.get(k["kat"], "W-MEBLE"), "rotation": e.rot})


def obrys_wyposazenia(m, z_max=1100, bez=()):
    """Suma rzutów mebli, zabudów i blatów — do przycinania rysunku posadzki i jako przeszkoda dla opisów."""
    g = []
    for e in m.elementy:
        if e.grupa in ("wyposazenie", "zabudowa") and e.id not in bez and not e.id.startswith(("K-O", "L1", "L2")):
            g.append(unary_union([c.sylwetka("z") for c in e.czesci if c.V[:, 2].min() < z_max]))
    return unary_union([q for q in g if not q.is_empty])


def posadzka(r, m, skala, bez):
    """Podział płyt P1 120 × 60 (mijankowo) i desek P2 18 cm, przycięty do wolnej podłogi."""
    gr = m.ar["posadzki"]["P2"]["granica_y"]
    p1 = unary_union([m.pom[k] for k in ("1.10", "1.11", "1.13")] + [m.pom["1.09"].intersection(box(0, gr, 20000, 0)), box(9005, -13185, 9275, gr)]).buffer(1).difference(bez)
    p2 = m.pom["1.09"].intersection(box(0, -20000, 20000, gr)).difference(bez)
    x0, y0 = m.ar["posadzki"]["P1"]["start"]
    L = []
    a, b, c, d = p1.bounds
    dx, dy = 1200, 600
    j0, j1 = math.floor((b - y0) / dy), math.ceil((d - y0) / dy)
    for j in range(j0, j1 + 1):
        y = y0 + j * dy
        L.append(LineString([(a, y), (c, y)]))
        for i in range(math.floor((a - x0) / dx) - 1, math.ceil((c - x0) / dx) + 1):
            x = x0 + i * dx + (dx / 2 if j % 2 else 0)
            L.append(LineString([(x, y), (x, y + dy)]))
    r.linie(MultiLineString(L).intersection(p1), "A-POSADZKA")
    if p2.is_empty:
        return
    a, b, c, d = p2.bounds
    L = [LineString([(a, y), (c, y)]) for y in np.arange(m.ar["posadzki"]["P2"]["start"][1], d, 180)]
    r.linie(MultiLineString(L).intersection(p2), "A-POSADZKA")
    g = LineString([(9275, gr), (13445, gr)]).difference(bez)
    r.linie(g, "A-POSADZKA-GR")


def trzpienie():
    import yaml
    from . import sciezki as S
    d = yaml.safe_load((S.DANE / "budynek.yaml").read_text(encoding="utf-8"))["trzpienie"]["parter"]
    return unary_union([box(*q) for r in d.values() for q in (r if isinstance(r[0], list) else [r])])


def sciany(r, m, skala, kresk=True):
    z = 1100
    mur, oc = m.mury(z), m.mury(z, "ociep")
    okno = box(*(getattr(r, "okno", None) or r.model.pr["zakres"]["okno"]))
    mur, oc = mur.intersection(okno), oc.intersection(okno)
    wyk = m.obrys_scian(z).intersection(okno)
    r.wypelnij(wyk, (255, 255, 255))
    if kresk:
        kom = box(*m.ar["sciany"]["SW20"]["rdzen"][0])
        tr = trzpienie().intersection(mur)                                    # trzpienie żelbetowe (PW K) — osobne kreskowanie
        r.kreskuj(mur.difference(kom).difference(tr), "SILIKAT", skala)
        r.kreskuj(tr, "ZELBET", skala)
        r.wielokat(tr, "A-SCIANA-PRZEKROJ", lineweight=35)
        weln = unary_union([box(*q) for k in ("SW01a", "SW01b") for q in m.ar["sciany"][k]["ociep"]])
        r.kreskuj(oc.difference(weln), "EPS", skala)
        r.kreskuj(oc.intersection(weln), "WELNA", skala)
        f = Point(13260, -12049).buffer(90)
        r.wielokat(kom.difference(f), "A-SCIANA-PRZEKROJ", lineweight=35)
        r.wypelnij(kom.difference(f), desen="ANSI31", skala=.35 * skala, w="A-SCIANA-KRESK", kat=90)
    else:
        r.wypelnij(mur, (222, 222, 222))
        r.wypelnij(oc, (242, 242, 242))
    r.wielokat(mur, "A-SCIANA-PRZEKROJ")
    r.wielokat(oc, "A-SCIANA-WYKONCZ", lineweight=13)
    br = okno.boundary
    r.linie(wyk.boundary.difference(br.buffer(2)), "A-SCIANA-WYKONCZ")


def stolarka(r, m, skala, opisy=True):
    for k, o in m.ar["otwory"].items():
        x0, y0, x1, y1 = o["rect"]
        if o["typ"] == "otwor" or getattr(r, "okno", None) and not box(*r.okno).intersects(box(x0, y0, x1, y1)):
            continue
        if o["typ"] == "drzwi":
            h = o["skrzydlo"]
            (hx, hy), w = h["zawias"], h["szer"]
            r.lam([(hx, hy), (hx - 40, hy), (hx - 40, hy + w), (hx, hy + w)], "A-STOLARKA", True)
            r.m.add_arc((hx, hy), w, 90, 180, dxfattribs={"layer": "A-OTWIERANIE"})
            continue
        f0, f1 = o["rama"]
        pion = o["strona"] == "W"
        P = (lambda u, d: (d, u)) if pion else (lambda u, d: (u, d))
        a, b = (y0, y1) if pion else (x0, x1)
        sw = [(f0, f1)]
        r.lam([P(a, f0), P(b, f0), P(b, f1), P(a, f1)], "A-STOLARKA", True)
        u = a
        for i, p in enumerate(o["podzial"]):
            w = u + (b - a) * p
            mid = (f0 + f1) / 2
            for q0, q1 in ((u, u + 70), (w - 70, w)):
                r.lam([P(q0, f0), P(q1, f0), P(q1, f1), P(q0, f1)], "A-STOLARKA", True)
            r.linia(P(u + 70, mid - 8), P(w - 70, mid - 8), "A-STOLARKA")
            r.linia(P(u + 70, mid + 8), P(w - 70, mid + 8), "A-STOLARKA")
            u = w
        # ościeże zewnętrzne (parapet/próg) i kierunki otwierania
        if k == "O7":
            if o.get("zawias") == "E":
                r.linia((x1, f1), (x1, f1 + 1000), "A-OTWIERANIE")
                r.m.add_arc((x1, f1), 1000, 90, 180, dxfattribs={"layer": "A-OTWIERANIE"})
            else:
                r.linia((x0, f1), (x0, f1 + 1000), "A-OTWIERANIE")
                r.m.add_arc((x0, f1), 1000, 0, 90, dxfattribs={"layer": "A-OTWIERANIE"})
        if k == "O11":
            r.linia((x1 - 20, f1), (x1 - 20, f1 + 860), "A-OTWIERANIE")
            r.m.add_arc((x1 - 20, f1), 860, 90, 180, dxfattribs={"layer": "A-OTWIERANIE"})
        if k == "O5":
            xs = x0 + (x1 - x0) * o["podzial"][0]
            r.linia((x1, f1), (x1, f1 + (x1 - xs)), "A-OTWIERANIE")
            r.m.add_arc((x1, f1), x1 - xs, 90, 180, dxfattribs={"layer": "A-OTWIERANIE"})
        if k == "O6":
            y = f0 - 130
            r.linia((x0 + 300, y), (x0 + 1250, y), "A-STOLARKA")
            for s, xx in ((1, x0 + 1250), (-1, x0 + 300)):
                r.lam([(xx - s * 110, y + 45), (xx, y), (xx - s * 110, y - 45)], "A-STOLARKA")


def schody(r, m, skala):
    s = m.ar["schody"]
    x0, y0, x1, y1 = s["rect"]
    ciecie = x1 - 1100 / s["wys"] * s["gl"]                                  # płaszczyzna +1,10
    r.wypelnij(box(ciecie - 200, y0, x1, y1), (255, 255, 255))
    for i in range(s["stopnie"]):
        x = x1 - i * s["gl"]
        if x > ciecie + 60:
            r.linia((x, y0), (x, y1), "A-SCHODY")
        elif x >= x0:
            r.linia((x, y0), (x, y1), "A-NAD")
    for y in (y0, y1):
        r.linia((ciecie, y), (x1, y), "A-SCHODY")
        r.linia((x0, y), (ciecie, y), "A-NAD")
    for d in (0, 60):
        r.lam([(ciecie + 130 + d, y0 - 60), (ciecie + 40 + d, (y0 + y1) / 2 - 80), (ciecie + 110 + d, (y0 + y1) / 2 - 20), (ciecie - 30 + d, (y0 + y1) / 2 + 40), (ciecie + 40 + d, (y0 + y1) / 2 + 90), (ciecie - 40 + d, y1)], "A-SCHODY", lineweight=18)
    ym = (y0 + y1) / 2 + 230
    r.m.add_circle((x1 - 130, ym), 35, dxfattribs={"layer": "A-SCHODY"})
    r.linia((x1 - 165, ym), (ciecie + 260, ym), "A-SCHODY")
    r.lam([(ciecie + 350, ym + 45), (ciecie + 260, ym), (ciecie + 350, ym - 45)], "A-SCHODY")
    r.tekst(f"{s['stopnie']} × {s['wys'] / 10:.1f}/{s['gl'] / 10:.0f}".replace(".", ","), ((ciecie + x1) / 2 + 120, ym + 110), 2.0, skala, "MC", "A-SCHODY", tlo=True)


def zabudowy(r, m, skala, wyp=True):
    """Blaty, szafki pod blatem (kreskowane), zabudowa wysoka (przekątne), półki i okładziny."""
    for k, b in m.zb["blaty"].items():
        g = m.el(k).czesci[0].sylwetka("z")
        if wyp:
            r.wypelnij(Polygon(_wiel(g)[0].exterior), (252, 250, 246))
        r.linie(_wiel(g)[0].exterior, "W-ZABUDOWA")
    for e in m.elementy:
        if e.grupa != "zabudowa" or "ciag" not in e.meta or "uklad" not in e.meta:
            continue
        g = unary_union([c.sylwetka("z") for c in e.czesci if c.nazwa != "uchwyt krawędziowy"]).envelope
        u = e.meta["uklad"]
        if u in ("S2", "S3", "DD", "D", "ZM", "SEG", "SLEPA", "WISZ") or u == "REG" and e.bbox()[1][2] < 1000:
            r.linie(g.boundary, "A-NAD")
        elif u in ("PAN", "SD", "SR", "SW", "SK"):                           # zabudowa pod biegiem: część wyższa niż płaszczyzna cięcia — pełna linia, niższa — cienka
            g = unary_union([c.sylwetka("z") for c in e.czesci if c.nazwa.startswith(("front", "panel", "przegroda"))])
            if wyp:
                r.wypelnij(g, (236, 219, 196))
            r.linie(g.boundary, "W-ZABUDOWA", lineweight=35 if e.bbox()[1][2] > 1100 else 18)
        elif u in ("SL", "WITR", "WITR2", "REG"):
            if wyp:
                r.wypelnij(g, (255, 255, 255))
            r.linie(g.boundary, "W-ZABUDOWA")
            a, b, c, d = g.bounds
            r.linia((a, b), (c, d), "W-ZABUDOWA", lineweight=13)
            r.linia((a, d), (c, b), "W-ZABUDOWA", lineweight=13)
        elif u in ("OTW", "PANEL"):
            for c in e.czesci:
                if c.V[:, 2].min() < 1100 < c.V[:, 2].max():
                    r.wypelnij(c.sylwetka("z"), (200, 170, 130))
                    r.linie(c.sylwetka("z").boundary, "W-ZABUDOWA")
        elif u == "DRZWI":
            c = next(c for c in e.czesci if c.nazwa.startswith("skrzydło"))
            a, b, cc, d = unary_union([q.sylwetka("z") for q in e.czesci if q.nazwa.startswith("skrzydło")]).bounds
            w = cc - a
            dr = e.meta.get("drzwi", {})
            if not dr.get("do_srodka", True):                                # otwierane do pomieszczenia przed frontem: skrzydło zamknięte + położenie 90° i łuk do kąta ogranicznika
                r.wypelnij(box(a, b, cc, d), (236, 219, 196))
                r.lam([(a, b), (cc, b), (cc, d), (a, d)], "A-STOLARKA", True)
                kt = dr.get("kat", 90)
                P = dr.get("zawias", "L") == "P"
                ox = cc if P else a
                r.lam([(ox, b), (ox, b - w), (ox + (40 if P else -40), b - w), (ox + (40 if P else -40), b)], "A-OTWIERANIE", True)
                r.m.add_arc((ox, b), w, *((180, 180 + kt) if P else (360 - kt, 360)), dxfattribs={"layer": "A-OTWIERANIE"})
                continue
            r.lam([(a, b), (a + 40, b), (a + 40, b + w), (a, b + w)], "A-STOLARKA", True)
            r.m.add_arc((a, b), w, 0, 90, dxfattribs={"layer": "A-OTWIERANIE"})
    for p in [e.id for e in m.elementy if e.id in ("EKR-1", "EKR-2", "S1-OB")]:
        g = m.el(p).czesci[0].sylwetka("z")
        r.wypelnij(g, (214, 214, 212))
        r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
    for p in [e.id for e in m.elementy if e.id in ("KC-P1", "KC-P2", "KC-P3", "KS-P1", "KK-P1")]:
        g = m.el(p).czesci[0].sylwetka("z")
        r.linie(g.boundary, "A-NAD")
    for k in m.zb["polki"]:
        r.linie(m.el(k).czesci[-1].sylwetka("z").boundary, "A-NAD")


def kominek(r, m, skala):
    k = m.ar["kominek"]
    x0, y0, x1, y1 = k["zabudowa"]
    r.wypelnij(box(x0, y0, x1, y1).difference(box(13065, -12314, 13455, -11784)), (250, 248, 243))
    r.lam([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], "W-ZABUDOWA")
    a, b, c, d = k["wklad"]["rect"]
    r.lam([(a, b), (c, b), (c, d), (a, d)], "W-ZABUDOWA", True)
    r.lam([(a + 14, d), (a + 14, b + 14), (c, b + 14)], "W-ZABUDOWA", lineweight=13)
    for s in ((a + 90, b + 90, c - 90, d - 90),):
        r.lam([(s[0], s[1]), (s[2], s[3])], "W-ZABUDOWA", lineweight=13)
        r.lam([(s[0], s[3]), (s[2], s[1])], "W-ZABUDOWA", lineweight=13)
    a, b, c, d = k["drewno"]["rect"]
    r.lam([(a, b), (c, b), (c, d), (a, d)], "W-ZABUDOWA", True, lineweight=18)
    for i in range(6):
        r.m.add_circle((a + 55 + i * 98, b + 70), 42, dxfattribs={"layer": "W-MEBLE", "lineweight": 9})
        r.m.add_circle((a + 55 + i * 98, b + 165), 42, dxfattribs={"layer": "W-MEBLE", "lineweight": 9})
    p = k["polka"]["wysuniecie"]
    r.lam([(x0 - p, y1), (x0 - p, y0 - p), (x1, y0 - p)], "A-NAD")


def karnisze(r, m, skala):
    for k, v in m.ar["karnisze"].items():
        if getattr(r, "okno", None) and not box(*r.okno).intersects(box(*v["rect"])):
            continue
        e = m.el(k)
        x0, y0, x1, y1 = v["rect"]
        r.linia((x0, y1), (x1, y1), "A-NAD")
        for c in e.czesci:
            if c.mat == "T1":
                P = c.V[np.abs(c.V[:, 2] - c.V[:, 2].min()) < 1]
                r.lam([tuple(p[:2]) for p in P], "W-MEBLE", lineweight=13)


def rzut(r, m, skala, tlo=False, posadzki=True, kresk=True, bez_typow=()):
    """Rzut bazowy na poziomie +1,10. tlo=True — podkład dla branż (szary, bez posadzek)."""
    ob = obrys_wyposazenia(m)
    if posadzki:
        posadzka(r, m, skala, ob.buffer(1))
    schody(r, m, skala)
    sciany(r, m, skala, kresk)
    stolarka(r, m, skala)
    kominek(r, m, skala)
    zabudowy(r, m, skala)
    karnisze(r, m, skala)
    for e in m.elementy:
        if e.grupa == "wyposazenie" and e.typ and not e.typ.startswith(bez_typow or ("~",)):
            if e.id in ("K-FILTR", "K-SORT", "K-SYFON", "K-WITR-Z", "Z-ROBOT", "Z-WORKI", "Z-KOSZE", "Z-SRODKI", "S-AMPL", "S-ZABTV", "S-TV", "J-MISA", "J-WAZON", "K-OKAP"):
                continue
            if e.id == "S-RTV":
                wstaw(r, e)
                for q in ("S-ZABTV", "S-TV"):
                    wstaw(r, m.el(q))
                continue
            if e.id in ("K-ZMYW", "K-PIEK"):
                continue
            wstaw(r, e)
    r.linie(m.el("K-OKAP").czesci[0].sylwetka("z").boundary, "A-NAD")
    j = m.el("J-STOL")
    r.lam([(8950, -12030), (10350, -12030), (10350, -11030), (8950, -11030)], "A-NAD")
    for k, b in m.ar["belki"].items():
        a0, b0, a1, b1 = b["rect"]
        g = box(a0, b0, a1, b1).intersection(m.strefa_poly)
        r.linie(g.boundary, "A-NAD")
    if tlo:
        for w in r.d.layers:
            if w.dxf.name.startswith(("A-", "W-")) and w.dxf.name not in ("A-OSIE", "A-POMIESZCZENIE"):
                w.rgb = (150, 150, 150)
    return ob


def rzut_okna(r, m, skala, okno, tlo=False, posadzki=True, kresk=True, bez=()):
    """Rzut bazowy przycięty do prostokąta `okno` (arkusze jednego pomieszczenia); bez — przedrostki pomijanych obiektów."""
    r.okno = okno
    O = box(*okno)
    ob = obrys_wyposazenia(m)
    if posadzki:
        posadzka(r, m, skala, ob.buffer(1).union(box(-1e5, -1e5, 1e5, 1e5).difference(O)))
    s = m.ar["schody"]
    x0, y0, x1, y1 = s["rect"]
    if box(x0, y0, x1, y1).intersects(O):                                    # bieg nad płaszczyzną cięcia
        for i in range(s["stopnie"]):
            x = x1 - i * s["gl"]
            if okno[0] < x < min(okno[2], x1 - 1100 / s["wys"] * s["gl"]) and x >= x0:
                r.linia((x, y0), (x, y1), "A-NAD")
        for y in (y0, y1):
            r.linia((x0, y), (min(x1, okno[2]), y), "A-NAD")
    sciany(r, m, skala, kresk)
    stolarka(r, m, skala)
    zabudowy(r, m, skala)
    karnisze(r, m, skala)
    for e in m.elementy:
        if e.grupa == "wyposazenie" and e.typ and e.ob.obrys("z").intersects(O) and not e.typ.startswith(tuple(bez) or ("~",)) and e.id not in ("K-FILTR", "K-SORT", "K-SYFON", "K-WITR-Z", "Z-ROBOT", "Z-WORKI", "Z-KOSZE", "Z-SRODKI", "J-MISA", "J-WAZON", "K-OKAP", "K-ZMYW", "K-PIEK"):
            wstaw(r, e)
    r.linie(m.el("K-OKAP").czesci[0].sylwetka("z").boundary, "A-NAD")
    if tlo:
        for w in r.d.layers:
            if w.dxf.name.startswith(("A-", "W-")) and w.dxf.name not in ("A-OSIE", "A-POMIESZCZENIE"):
                w.rgb = (150, 150, 150)
    return ob


def pomieszczenia(r, m, skala, poz, pelne=True):
    for k, (x, y) in poz.items():
        p = m.ar["pomieszczenia"][k]
        w = 15 * skala / 2
        r.wypelnij(box(x - w, y - 3.2 * skala, x + w, y + 3.2 * skala), (255, 255, 255))
        r.lam([(x - w, y - 3.2 * skala), (x + w, y - 3.2 * skala), (x + w, y + 3.2 * skala), (x - w, y + 3.2 * skala)], "A-POMIESZCZENIE", True, lineweight=35)
        r.tekst(k, (x, y), 3.5, skala, "MC", "A-POMIESZCZENIE", gr=True)
        r.zajete.append(box(x - w, y - 3.2 * skala, x + w, y + 3.2 * skala))
        if pelne:
            fin = {"1.09": "P2", "1.10": "P1", "1.11": "P1", "1.13": "P1"}[k]
            for i, t in enumerate((p["nazwa"], f"{p['pow_pb']:.2f} m² (PB)".replace(".", ","), f"posadzka {fin}, h {p['wys'] / 1000:.2f} m".replace(".", ","))):
                r.tekst(t, (x, y - (5.4 + i * 3.0) * skala), 2.0, skala, "MC", "A-POMIESZCZENIE", gr=i == 0, tlo=True)


def osie(r, m, skala, dol=-18900, gora=-6000, lewo=900, prawo=14600, R=4.0):
    u = m.pr["uklad"]
    for k, x in u["osie_x"].items():
        if lewo < x < prawo - 400:
            r.linia((x, dol), (x, gora), "A-OSIE")
            for y in (dol - R * skala, gora + R * skala):
                r.m.add_circle((x, y), R * skala, dxfattribs={"layer": "A-OSIE", "linetype": "Continuous", "lineweight": 25})
                r.tekst(str(k), (x, y), 3.5, skala, "MC", "A-OSIE", gr=True)
    for k, y in u["osie_y"].items():
        if dol < y < gora:
            r.linia((lewo, y), (prawo, y), "A-OSIE")
            for x in (lewo - R * skala, prawo + R * skala):
                r.m.add_circle((x, y), R * skala, dxfattribs={"layer": "A-OSIE", "linetype": "Continuous", "lineweight": 25})
                r.tekst(str(k), (x, y), 3.5, skala, "MC", "A-OSIE", gr=True)


# ================================================================= widoki ścian i przekroje
def _utnij(V, F, d):
    """Trójkąty siatki przycięte do y ≤ d (Sutherland–Hodgman); obie orientacje, żeby sylwetka nie wymagała bryły zamkniętej."""
    out = []
    for t in V[F]:
        p = []
        for a, b in zip(t, np.roll(t, -1, 0)):
            if a[1] <= d:
                p.append(a)
            if (a[1] <= d) != (b[1] <= d):
                p.append(a + (b - a) * (d - a[1]) / (b[1] - a[1]))
        out += [(p[0], p[i], p[i + 1]) for i in range(1, len(p) - 1)]
    W = np.array(out).reshape(-1, 3)
    G = np.arange(len(W)).reshape(-1, 3)
    return W, np.vstack([G, G[:, ::-1]])


class Widok:
    """Widok na ścianę (rzut równoległy z zasłanianiem) albo przekrój z widokiem w głąb.
    pocz — lewy koniec widoku w planie [x, y]; rot — kierunek, w który patrzą fronty (zwrócony do widza); szer; gl — zasięg w stronę widza."""

    def __init__(self, m, pocz, rot, szer, gl, z=(0, 2800), za=300):
        self.m, self.o, self.rot, self.L, self.gl, self.z, self.za = m, pocz, rot, szer, gl, z, za
        self.M = np.array(rotm("z", -rot))

    def lok(self, V):
        return (V - np.array([self.o[0], self.o[1], 0.0])) @ self.M.T

    def zbierz(self, bez=(), tylko=None):
        out = []
        for e in self.m.elementy:
            if e.id in bez or (tylko and e.id not in tylko) or e.id in ("PLYTA-GRUNT", "STROP", "PODLOGA-P1", "PODLOGA-P2"):
                continue
            if self.gl and e.grupa == "wyposazenie" and e.id not in ("K-O5", "K-O6"):                             # sprzęt, którego środek leży przed płaszczyzną widoku — w całości poza widokiem
                q = np.concatenate([self.lok(c.V)[:, 1] for c in e.czesci])
                if (q.min() + q.max()) / 2 < -self.gl:
                    continue
            for c in e.czesci:
                if not c.widok or getattr(c, "symbol", False):
                    continue
                V = self.lok(c.V)
                lo, hi = V.min(0), V.max(0)
                if self.gl and e.id.startswith(("B-", "K-O")) and lo[1] < -self.gl < hi[1]:    # blat lub maskownica przecięte płaszczyzną widoku — prostopadłościan skrócony do płaszczyzny
                    V = V.copy()
                    V[:, 1] = np.maximum(V[:, 1], -self.gl)
                    lo = V.min(0)
                if hi[0] < 1 or lo[0] > self.L - 1 or lo[1] < -self.gl or lo[1] > self.za or hi[2] < self.z[0] or lo[2] > self.z[1]:
                    continue
                if self.gl and lo[1] > 2 and e.grupa != "stolarka":          # widok ściany: za licem tylko okna i drzwi
                    continue
                F = c.F
                if self.gl and hi[1] > self.za + 1:                              # część za ścianą widoku nie może zasłaniać (np. bieg schodów zza ściany spiżarni)
                    V, F = _utnij(V, F, self.za)
                    if not len(V):
                        continue
                k = c.kopia(V=V, F=F, _sil={})
                k.el = e
                out.append(k)
        if not self.gl:                                                      # przekrój: ściany w głębi jako osobne bryły
            for c in self.m.sciany_kawalki:
                V = self.lok(c.V)
                lo, hi = V.min(0), V.max(0)
                if hi[0] < 1 or lo[0] > self.L - 1 or lo[1] > self.za or hi[1] < 1:
                    continue
                k = c.kopia(V=V, _sil={})
                k.el = None
                out.append(k)
        return out

    def rysuj(self, r, T, skala, bez=(), kolory=True, war=None, tylko=None, uprosc=0.6):
        """T — przesunięcie widoku w modelu (położenie punktu s = 0, z = 0). Zwraca listę (element, widoczne pole)."""
        okno = box(0, self.z[0], self.L, self.z[1])
        cz = sorted(self.zbierz(bez, tylko), key=lambda c: -c.V[:, 1].min())
        zas, rys = Polygon(), []
        for c in reversed(cz):
            s = c.sylwetka("y").intersection(okno)
            if s.is_empty or s.area < 15:
                continue
            pole = s.difference(zas)
            if pole.is_empty or pole.area < 15:
                continue
            gr = s.boundary.difference(okno.boundary.buffer(.5))
            ln = gr.difference(zas.buffer(-.4)) if not zas.is_empty else gr
            rys.append((c, ln, pole))
            if not self.m.mat[c.mat].get("szklo"):
                zas = unary_union([zas, s]).simplify(.3)
        mv = lambda g: affinity.translate(g, *T)
        wid, sc = [], {}
        for c, ln, pole in reversed(rys):
            if c.el is None:                                                 # ściany w widoku: scalane wg głębokości lica
                sc.setdefault(round(max(c.V[:, 1].min(), 0) / 12), []).append(pole)
        for k in sorted(sc, reverse=True):
            g = unary_union([q.buffer(.6, join_style="mitre") for q in sc[k]]).buffer(-.6, join_style="mitre")
            r.wypelnij(mv(g), (246, 243, 238))
            r.linie(mv(g.boundary.difference(okno.boundary.buffer(1))), "A-SCIANA-WYKONCZ", lineweight=13)
        for c, ln, pole in reversed(rys):
            if c.el is None:
                continue
            d = self.m.mat[c.mat]
            if kolory:
                rgb = np.array(d["rgb"], float)
                if d.get("szklo"):
                    rgb = np.array([214, 228, 233.])
                rgb = rgb * .88 + 255 * .12
                r.wypelnij(mv(pole), tuple(int(v) for v in rgb))
                if d.get("wzor") == "fornir":
                    self._sloje(r, pole, T, skala, rgb)
            g = c.el.grupa
            w = war(c) if war else ("W-AGD" if c.el.meta.get("kat", {}) and isinstance(c.el.meta.get("kat"), dict) and c.el.meta["kat"]["kat"] in ("agd", "armatura") else "A-STOLARKA" if g == "stolarka" else
                                    "W-ZABUDOWA" if g == "zabudowa" else "W-MEBLE" if g == "wyposazenie" else "A-KONTUR" if g == "architektura" else "E-GNIAZDO" if g == "instalacja" else "O-OPRAWA")
            kw = dict(true_color=0x3C3C3C) if w == "W-AGD" else {}
            r.linie(mv(ln.simplify(uprosc)), w, lineweight={"W-ZABUDOWA": 25, "A-KONTUR": 25}.get(w, 18), **kw)
            wid.append((c.el, pole))
        return wid

    def _sloje(self, r, pole, T, skala, rgb):
        """Dyskretne usłojenie pionowe frontów dębowych."""
        a, b, c, d = pole.bounds
        L = []
        x = a + 28
        k = 0
        while x < c:
            L.append(LineString([(x + 5 * math.sin(k), b), (x - 5 * math.sin(k * 1.7), d)]))
            x += 62 + 22 * math.sin(k * 2.1)
            k += 1
        g = MultiLineString(L).intersection(pole.buffer(-3)) if L else None
        if g is not None and not g.is_empty:
            t = tuple(int(v * .90) for v in rgb)
            for q in getattr(g, "geoms", [g]):
                if q.geom_type == "LineString" and q.length > 30:
                    e = r.m.add_lwpolyline([(x + T[0], y + T[1]) for x, y in q.coords], dxfattribs={"layer": "W-WYPELNIENIE", "lineweight": 0})
                    e.rgb = t

    def obwiednia(self, r, T, skala, lewa=240, prawa=240, strop=True, podl=True):
        """Przecięte przegrody na krawędziach widoku: posadzka, strop, ściany boczne (grubość muru; 0 = brak ściany)."""
        x0, x1 = -lewa, self.L + prawa
        H = self.z[1]
        mv = lambda g: affinity.translate(g, *T)
        if podl:
            for a, b, mt in ((-20, 0, None), (-90, -20, "ZELBET"), (-290, -90, "EPS")):
                g = box(x0, a, x1, b)
                if mt:
                    r.kreskuj(mv(g), mt, skala)
                r.linie(mv(g.boundary), "A-SCIANA-PRZEKROJ", lineweight=13)
            r.linia((T[0] + x0, T[1]), (T[0] + x1, T[1]), "A-SCIANA-PRZEKROJ", lineweight=70)
        if strop:
            g = box(x0, H, x1, H + 200)
            r.kreskuj(mv(g), "ZELBET", skala)
            r.linie(mv(g.boundary), "A-SCIANA-PRZEKROJ", lineweight=50)
        for g in ([box(-lewa, 0, 0, H)] if lewa else []) + ([box(self.L, 0, self.L + prawa, H)] if prawa else []):
            a, b, c, d = g.bounds
            mur = box(a, b, c - 15, d) if a < 0 else box(a + 15, b, c, d)
            r.kreskuj(mv(mur), "SILIKAT", skala)
            r.linie(mv(mur.boundary), "A-SCIANA-PRZEKROJ", lineweight=50)
            x = 0 if a < 0 else self.L
            r.linia((T[0] + x, T[1]), (T[0] + x, T[1] + H), "A-SCIANA-WYKONCZ")


def przekroj_plaski(m, pocz, rot, szer, bez=()):
    """Ślady cięcia płaszczyzną pionową przechodzącą przez `pocz` równolegle do widoku: {(id elementu, materiał): wielokąt (s, z)}."""
    import trimesh
    M = np.array(rotm("z", -rot))
    out = {}
    for e in m.elementy:
        if e.id in bez or e.grupa in ("instalacja",):
            continue
        for c in e.czesci:
            if c.mat in ("T1", "LISC", "ZIOLA") or getattr(c, "symbol", False):
                continue
            V = (c.V - np.array([pocz[0], pocz[1], 0.])) @ M.T
            if V[:, 1].min() > -0.5 or V[:, 1].max() < 0.5 or V[:, 0].max() < 0 or V[:, 0].min() > szer:
                continue
            t = trimesh.Trimesh(V, c.F, process=False)
            s = trimesh.intersections.mesh_plane(t, (0, 1, 0), (0, 0.137, 0))
            if len(s) == 0:
                continue
            from shapely.ops import polygonize
            q = np.round(s[:, :, (0, 2)], 2)
            seg = [LineString(k) for k in q if not np.array_equal(k[0], k[1])]
            pg = list(polygonize(unary_union(seg))) if seg else []
            if pg:
                g = unary_union(pg)
                out[(e.id, c.mat)] = unary_union([out[(e.id, c.mat)], g]) if (e.id, c.mat) in out else g
    return out


# ================================================================= symbole instalacyjne (PN-EN 60617), rysowane w modelu; rozmiar w mm papieru
def _obr(pts, p, rot, s):
    a = math.radians(rot)
    c, d = math.cos(a), math.sin(a)
    return [(p[0] + (x * c - y * d) * s, p[1] + (x * d + y * c) * s) for x, y in pts]


def sym_gniazdo(r, p, rot, skala, n=1, w="E-GNIAZDO", ip44=False):
    """Gniazdo 2P+Z: półokrąg na ścianie, otwarty do ściany, z kreską PE; n > 1 — liczba gniazd w zestawie."""
    R = 1.7
    luk = [(R * math.cos(t / 12 * math.pi), -R * math.sin(t / 12 * math.pi) - .9) for t in range(13)]
    if ip44:                                                              # bryzgoszczelne — symbol wypełniony
        r.wypelnij(Polygon(_obr(luk, p, rot, skala)), (235, 120, 120), w=w, min_pole=.5)
    r.lam(_obr(luk, p, rot, skala), w)
    r.linia(*_obr([(-R, -.9), (R, -.9)], p, rot, skala), w)
    r.linia(*_obr([(0, 0), (0, -.9)], p, rot, skala), w)
    r.linia(*_obr([(-1.0, -.9 - R - .55), (1.0, -.9 - R - .55)], p, rot, skala), w)
    r.linia(*_obr([(0, -.9 - R), (0, -.9 - R - .55)], p, rot, skala), w)
    if n > 1:
        c = _obr([(0, -1.75)], p, rot, skala)[0]
        r.tekst(str(n), c, 1.1, skala, "MC", w, gr=True, rejestruj=False)
    q = _obr([(0, -1.9)], p, rot, skala)[0]
    r.zajete.append(Point(q).buffer(2.3 * skala).envelope)


def sym_klawisz(r, p, rot, skala, n=1, w="E-STEROWANIE"):
    c = _obr([(0, -1.6)], p, rot, skala)[0]
    r.m.add_circle(c, 1.3 * skala, dxfattribs={"layer": w})
    r.linia(p, _obr([(0, -.3)], p, rot, skala)[0], w)
    r.tekst(str(n), c, 1.4, skala, "MC", w, gr=True, rejestruj=False)
    r.zajete.append(Point(c).buffer(1.6 * skala).envelope)


def sym_prost(r, p, rot, skala, t, w, sz=4.6, h=2.6, od=.3):
    g = _obr([(-sz / 2, -od), (sz / 2, -od), (sz / 2, -od - h), (-sz / 2, -od - h)], p, rot, skala)
    r.wypelnij(Polygon(g), (255, 255, 255))
    r.lam(g, w, True)
    c = _obr([(0, -od - h / 2)], p, rot, skala)[0]
    r.tekst(t, c, 1.3, skala, "MC", w, gr=True, rejestruj=False)
    r.zajete.append(Polygon(g).envelope)


def sym_okrag(r, p, skala, t, w, R=1.9, h=1.3, pelny=False):
    r.wypelnij(Point(p).buffer(R * skala), (255, 255, 255))
    r.m.add_circle(p, R * skala, dxfattribs={"layer": w})
    if t:
        r.tekst(t, p, h, skala, "MC", w, gr=True, rejestruj=False)
    r.zajete.append(Point(p).buffer(R * skala).envelope)


def sym_oprawa(r, o, skala, w="O-OPRAWA"):
    """Symbol oprawy wg typu: downlight, spot kierunkowy, lampa liniowa."""
    p, t = o["xy"], o["typ"]
    if t.startswith("OSW-DL"):
        R = 2.0 * skala
        r.wypelnij(Point(p).buffer(R), (255, 255, 255))
        r.m.add_circle(p, R, dxfattribs={"layer": w})
        for a in (45, 135, 225, 315):
            r.linia(p, (p[0] + R * math.cos(math.radians(a)), p[1] + R * math.sin(math.radians(a))), w, lineweight=18)
        if o["rozsyl"] <= 36:
            r.m.add_circle(p, R * .5, dxfattribs={"layer": w, "lineweight": 18})
        r.zajete.append(Point(p).buffer(R * 1.1).envelope)
    elif t.startswith("OSW-SPOT"):
        R = 2.0 * skala
        r.wypelnij(Point(p).buffer(R), (255, 255, 255))
        r.m.add_circle(p, R, dxfattribs={"layer": w})
        d = (o["cel"][0] - p[0], o["cel"][1] - p[1])
        L = math.hypot(*d)
        u = (d[0] / L, d[1] / L)
        e = (p[0] + u[0] * R * 2.1, p[1] + u[1] * R * 2.1)
        r.linia(p, e, w)
        r.wypelnij(Polygon([e, (e[0] - u[0] * R * .7 + u[1] * R * .3, e[1] - u[1] * R * .7 - u[0] * R * .3), (e[0] - u[0] * R * .7 - u[1] * R * .3, e[1] - u[1] * R * .7 + u[0] * R * .3)]), (220, 0, 0), w=w)
        r.zajete.append(Point(p).buffer(R * 1.1).envelope)
    else:
        if "KLOSZ" in t:
            r.wypelnij(Point(p).buffer(300), (255, 255, 255))
            r.m.add_circle(p, 300, dxfattribs={"layer": w})
            r.m.add_circle(p, 30, dxfattribs={"layer": w})
            return
        dl = {"OSW-LIN-160": 1600, "OSW-LIN-150": 1500, "OSW-LIN-130": 1300, "OSW-TUBA-140": 1400, "OSW-TUBA-130": 1300, "OSW-NAT-56": 560}[t]
        a = math.radians(o["rot"])
        u, n = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        b = .9 * skala
        g = [(p[0] + s * dl / 2 * u[0] + q * b * n[0], p[1] + s * dl / 2 * u[1] + q * b * n[1]) for s, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        r.wypelnij(Polygon(g), (255, 255, 255))
        r.lam(g, w, True)
        r.linia((p[0] - dl / 2 * u[0], p[1] - dl / 2 * u[1]), (p[0] + dl / 2 * u[0], p[1] + dl / 2 * u[1]), w, lineweight=50)
        r.zajete.append(Polygon(g).envelope)


def sym_went(r, p, skala, rodzaj, w="S-WENTYLACJA"):
    s = 2.2 * skala
    g = box(p[0] - s, p[1] - s, p[0] + s, p[1] + s)
    r.wypelnij(g, (255, 255, 255))
    r.linie(g.boundary, w)
    r.linia((p[0] - s, p[1] - s), (p[0] + s, p[1] + s), w)
    if rodzaj == "nawiew":
        r.linia((p[0] - s, p[1] + s), (p[0] + s, p[1] - s), w)
    r.zajete.append(g)


SUF = {"TT-AP": "AP", "TT-ZIGBEE": "ZB", "TT-GLOSNIK-200": "♪", "TT-OBECNOSC": "MW", "TT-CZUJKA-SUF": "D"}


def punkt(r, m, p, skala):
    """Symbol punktu instalacyjnego z dane/instalacje.yaml na rzucie."""
    t, xy, rot = p["typ"], p["xy"], p.get("rot", 0)
    if t.startswith("EL-GN"):
        sym_gniazdo(r, xy, rot, skala, int(t[-1]), ip44="IP44" in p["opis"])
    elif t == "EL-KL":
        sym_klawisz(r, xy, rot, skala, p["par"]["klaw"])
    elif t == "TE-KN-160":
        sym_prost(r, xy, rot, skala, "KN", "S-WENTYLACJA", 4.4, 2.4)
    elif t == "EL-PUSZKA-3F":
        sym_prost(r, xy, rot, skala, "3~", "E-SILA", 4, 2.8)
    elif t == "EL-PANEL-10":
        sym_prost(r, xy, rot, skala, p["id"][:2], "E-STEROWANIE", 5, 2.4)
    elif t == "EL-LAN2":
        sym_prost(r, xy, rot, skala, "2×L", "T-LAN", 4.6, 2.4)
    elif t == "EL-CZUJNIK":
        sym_prost(r, xy, rot, skala, "T" if p["id"].startswith(("TS", "TK")) else "CO₂", "T-AUTOMATYKA", 3.4, 2.4)
    elif t == "EL-PIR":
        sym_prost(r, xy, rot, skala, "PIR", "T-SSWIN", 4.4, 2.4)
    elif t == "EL-KONTAKTRON":
        sym_prost(r, xy, 0 if abs(xy[0] - 2430) > 60 else 90, skala, "K", "T-SSWIN", 2.6, 2.2)
    elif t == "EL-ZALANIE":
        sym_okrag(r, xy, skala, "≈", "T-SSWIN", 1.7, 1.8)
    else:
        sym_okrag(r, xy, skala, "C" if t == "TT-CZUJKA-SUF" and "ciep" in p["opis"].lower() else {"TT-GLOSNIK-200": "G"}.get(t, SUF.get(t, "?")), {"TT-CZUJKA-SUF": "T-SSWIN", "TT-OBECNOSC": "T-AUTOMATYKA"}.get(t, "T-LAN"))


def opis_h(p):
    return f"h {p['z'] / 10:.0f}" if p.get("mont") == "sciana" else {"sufit": "sufit", "posadzka": "posadzka", "czopuch": "czopuch"}.get(p.get("mont"), "")


def rz(z):
    return rzedna(z)


# ================================================================= biblioteka symboli i legenda (1 jednostka bloku = 1 mm papieru)
SYM = [("S-GN1", "gniazdo 1 × 2P+Z 16 A", lambda r: sym_gniazdo(r, (0, 0), 0, 1, 1)), ("S-GN2", "gniazdo 2 × 2P+Z 16 A", lambda r: sym_gniazdo(r, (0, 0), 0, 1, 2)), ("S-GN1-IP44", "gniazdo bryzgoszczelne IP44", lambda r: sym_gniazdo(r, (0, 0), 0, 1, 1, ip44=True)),
       ("S-KL1", "przycisk 1-klawiszowy 24 V", lambda r: sym_klawisz(r, (0, 0), 0, 1, 1)), ("S-KL2", "przycisk 2-klawiszowy 24 V", lambda r: sym_klawisz(r, (0, 0), 0, 1, 2)), ("S-KL4", "przycisk 4-klawiszowy 24 V", lambda r: sym_klawisz(r, (0, 0), 0, 1, 4)),
       ("S-PN", "panel sterujący PoE", lambda r: sym_prost(r, (0, 0), 0, 1, "PN", "E-STEROWANIE")), ("S-LAN2", "gniazdo 2 × RJ45 kat. 6", lambda r: sym_prost(r, (0, 0), 0, 1, "LAN", "T-LAN")), ("S-AP", "punkt dostępowy Wi-Fi", lambda r: sym_okrag(r, (0, 0), 1, "AP", "T-LAN")),
       ("S-ZB", "koordynator Zigbee / Thread", lambda r: sym_okrag(r, (0, 0), 1, "ZB", "T-LAN")), ("S-MW", "czujnik obecności", lambda r: sym_okrag(r, (0, 0), 1, "MW", "T-AUTOMATYKA")), ("S-DYM", "czujka pożarowa (D – dym, C – ciepło)", lambda r: sym_okrag(r, (0, 0), 1, "D", "T-SSWIN")), ("S-PIR", "czujka ruchu SSWiN", lambda r: sym_prost(r, (0, 0), 0, 1, "PIR", "T-SSWIN")),
       ("S-3F", "puszka przyłączeniowa 400 V", lambda r: sym_prost(r, (0, 0), 0, 1, "3~", "E-SILA", 4, 2.8)), ("S-NAPED", "napęd żaluzji lub karnisza", lambda r: sym_prost(r, (0, 0), 0, 1, "M", "E-SILA", 3.4, 2.4)),
       ("S-DL", "oprawa wpuszczana", lambda r: sym_oprawa(r, dict(xy=(0, 0), typ="OSW-DL-60", rozsyl=60), 1)), ("S-DL-W", "oprawa wpuszczana, wąski rozsył (≤ 36°)", lambda r: sym_oprawa(r, dict(xy=(0, 0), typ="OSW-DL-36", rozsyl=36), 1)),
       ("S-SPOT", "oprawa kierunkowa (strzałka — cel)", lambda r: sym_oprawa(r, dict(xy=(0, 0), typ="OSW-SPOT-20", cel=(10, 0)), 1)), ("S-T", "czujnik temperatury", lambda r: sym_prost(r, (0, 0), 0, 1, "T", "T-AUTOMATYKA", 3.4, 2.4)),
       ("S-CO2", "czujnik CO₂ / wilgotności", lambda r: sym_prost(r, (0, 0), 0, 1, "CO₂", "T-AUTOMATYKA", 3.4, 2.4)), ("S-ZALANIE", "czujnik zalania", lambda r: sym_okrag(r, (0, 0), 1, "≈", "T-SSWIN", 1.7, 1.8)),
       ("S-KT", "kontaktron", lambda r: sym_prost(r, (0, 0), 0, 1, "K", "T-SSWIN", 2.6, 2.2)), ("S-GL", "głośnik sufitowy", lambda r: sym_okrag(r, (0, 0), 1, "G", "T-LAN")),
       ("S-NAWIEW", "nawiewnik", lambda r: sym_went(r, (0, 0), 1, "nawiew")), ("S-WYWIEW", "wywiewnik", lambda r: sym_went(r, (0, 0), 1, "wywiew"))]


def legenda(r, x, y, ids, krok=6.2, tytul="LEGENDA"):
    """Legenda w papierze z bloków symboli; zwraca y dolnej krawędzi."""
    m = r.m
    if tytul:
        r.pt(tytul, x, y, 2.5, gr=True)
    y -= krok
    for n, op, f in SYM:
        if n not in ids:
            continue
        if n not in r.d.blocks:
            zaj, r.m = list(r.zajete), r.d.blocks.new(n)
            f(r)
            r.m, r.zajete = m, zaj
        r.p.add_blockref(n, (x + 5, y + 1.2), dxfattribs={"layer": "X-OPISY"})
        r.pt(op + (f"  [{n}]" if tytul == "LEGENDA" and krok > 7 else ""), x + 12, y - .4, 2.0)
        y -= krok
    return y
