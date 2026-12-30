# -*- coding: utf-8 -*-
"""Arkusze instalacji pomieszczeń ze wspólnego modelu domu (A1, 1:20 albo 1:25).

  CO-<pom>  podłogówka: rury pętli, dojścia wszystkich pętli przechodzących przez pokój, wymiary przejść, tabele, kontrole;
  IS-<pom>  woda, kanalizacja i rekuperacja;
  IE-<pom>  punkty elektryczne i Smart Home z trasami do rozdzielnicy, wymiary, kable i obwody.

Dane: podlogowka_dom (geometria i obliczenia CO), 01_Baza_Domu/instalacje/{trasy_parter,wod_kan,wentylacja_ac}.yaml, poddasze.yaml, punkty_parter_baza.json,
syp_dane.PUNKTY (propozycje 1.06/1.07), Obwody.csv i Kable.csv rev2. Uruchomienie: cad_instalacje_dom.py [CO|IS|IE] [pom …]; wynik: Srodowisko/_build/instalacje."""
import copy
import csv
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import yaml
from shapely.geometry import LineString, Point, box
from shapely.ops import substring, unary_union

T_ = Path(__file__).resolve().parent
sys.path[:0] = [str(T_), str(T_.parent)]
import podlogowka_dom as PD
from bagnowka.cad import Rys
from bagnowka.model import Model

ROOT = PD.ROOT
OUT = ROOT / "Srodowisko/_build/instalacje"
BAZA = ROOT / "01_Baza_Domu/instalacje"
DATA = "2026-12-27"
DATA_ARK = {"IE-1.06": "2026-12-28", "IE-1.11": "2026-12-28", "IE-1.02": "2026-12-28", "IE-1.03": "2026-12-28", "IE-1.09": "2026-12-28", "IE-1.10": "2026-12-28", "IE-1.05": "2026-12-28", "IE-1.07": "2026-12-28", "IE-1.15": "2026-12-28"}      # P-281: czujniki w ramkach włączników; P-280: RS-485 bez bramek
REW = {"CO": "2", "IS": "1"}                  # CO rew. 2 i IS rew. 1: rozdzielacz CO01 w garażu pod O11, pion S1 z 1.14 do wnęki SP12a, 1.13 bez pętli
REW_ARK = {**{f"CO-{p}": "3" for p in ("1.01", "1.10", "1.11", "1.12", "1.13", "1.14", "2.01")}, "CO-2.07": "4", **{f"IS-{p}": "2" for p in ("1.01", "1.10", "1.12", "1.14", "1.15")}, "IS-1.13": "3", "IS-1.11": "4", "IS-1.07": "3", "CO-2.03": "3", "IE-1.02": "8", "IE-1.03": "4", "IE-1.05": "2", "IE-1.06": "6", "CO-1.06": "3", "IS-1.06": "2", "CO-1.07": "3", "IE-1.07": "7", "IE-1.09": "4", "IE-1.10": "6", "IE-1.11": "3", "IE-1.15": "4"}                                 # późniejsze rewizje pojedynczych arkuszy: P-202 okap, P-203 otwór D4, D1–D5 + rev. 5
REW_ARK["IS-1.05"], DATA_ARK["IS-1.05"] = "2", "2026-12-29"      # P-322
for _p in ("1.01", "1.03", "1.04", "1.05", "1.06", "1.07", "1.08", "1.09", "1.10", "1.11", "1.12", "1.14"):      # P-244: nowe skrzynki w 2.07, inne długości i początki kanałów
    REW_ARK[f"IS-{_p}"] = str(int(REW_ARK.get(f"IS-{_p}", REW["IS"])) + 1)
for _r in ("IS-1.02", "IS-1.03", "IS-1.08", "IS-1.10", "IS-1.11", *(f"CO-2.0{_i}" for _i in range(1, 8))):      # P-247…P-249: kanał W-1.03, wyrzut okapu, podłogówka poddasza drzwiami
    REW_ARK[_r] = str(int(REW_ARK.get(_r, REW[_r[:2]])) + 1)
for _r in ("CO-2.01", "CO-2.07", *(f"IS-{_i}" for _i in ("1.01", "1.03", "1.04", "1.05", "1.06", "1.07", "1.08", "1.09", "1.10", "1.11", "1.12", "1.14"))):      # P-252: magistrala CO holem, skrzynki przesunięte na zachód
    REW_ARK[_r] = str(int(REW_ARK.get(_r, REW[_r[:2]])) + 1)
for _p in ("1.01", "1.02", "1.03", "1.04", "1.05", "1.06", "1.07", "1.08", "1.10", "1.11", "1.12", "1.13", "1.14", "1.15"):      # P-272: kanalizacja pod płytą omija trzpień i schody
    REW_ARK[f"IS-{_p}"] = str(int(REW_ARK.get(f"IS-{_p}", REW["IS"])) + 1)
for _p in (f"1.{_i:02d}" for _i in range(1, 16)):      # P-324…P-327: Flat 51 w jednej warstwie, nowe zawory, okap bez kanału
    REW_ARK[f"IS-{_p}"] = str(int(REW_ARK.get(f"IS-{_p}", REW["IS"])) + 1)
    DATA_ARK[f"IS-{_p}"] = "2026-12-29"
for _r in ("CO-2.07", "CO-2.01", "IE-1.05", "IE-1.09", "IE-1.11"):      # P-326, P-328: klapy w posadzce strychu; P-324, P-327: okap, TK01, RH05
    REW_ARK[_r] = str(int(REW_ARK.get(_r, REW.get(_r[:2], 1))) + 1)
    DATA_ARK[_r] = "2026-12-29"
for _r in ("IE-1.09", "IE-1.10", "IE-1.11"):      # P-331: klawisze strefy dziennej, P-332: C509, KL26.2, lista R-AUT
    REW_ARK[_r] = str(int(REW_ARK.get(_r, REW.get(_r[:2], 1))) + 2)
    DATA_ARK[_r] = "2026-12-29"
for _r in ("IE-1.09", "IE-1.10", "IE-1.11"):      # P-333: KL11 usunięty, KL24 jeden klawisz, czujniki pod klawiszami, linia lamp, ściana z tabletem
    REW_ARK[_r] = str(int(REW_ARK[_r]) + 1)
for _r in ("IE-1.09", "IE-1.10"):                 # P-334: ściana z tabletem W8, KL10+HA1 obok siebie, zaoblony kominek, pionowy LED S6 (PWM2.CH6)
    REW_ARK[_r] = str(int(REW_ARK[_r]) + 1)
    DATA_ARK[_r] = "2026-12-30"
STADIUM = "BRAMKA 3 — PROJEKT INSTALACJI — DO UZGODNIEŃ BRANŻOWYCH"
RZ = (24, 72, 536, 474)                      # rzutnia: x, y, szer., wys. [mm]
XT, WT = 572, 259                            # kolumna tabel
NAZWY = {"1.01": "Wiatrołap", "1.02": "Komunikacja", "1.03": "Pralnia", "1.04": "Gabinet", "1.05": "Łazienka rodziców", "1.06": "Garderoba rodziców", "1.07": "Sypialnia",
         "1.08": "WC gościnne", "1.09": "Salon", "1.10": "Jadalnia i schody", "1.11": "Kuchnia", "1.12": "Garderoba wejściowa", "1.13": "Spiżarnia", "1.14": "Pomieszczenie techniczne",
         "1.15": "Garaż", "2.01": "Hol", "2.02": "Pokój dziecka 1", "2.03": "Łazienka z sauną", "2.04": "Pokój dziecka 2", "2.05": "Pokój dziecka 3", "2.06": "Siłownia", "2.07": "Strych techniczny"}
L2 = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
Y = lambda f: yaml.safe_load((BAZA / f).read_text("utf8"))


@lru_cache(None)
def model(rew="0", data=DATA):
    m = copy.copy(Model(wariant="F"))
    m.pr = {**m.pr, "projekt": dict(m.pr["projekt"], rewizja=rew, data=data)}
    return m


def dom(pom):
    return PD.model(int(pom[0]) - 1)


@lru_cache(None)
def meble(kond):
    f = ROOT / ("Srodowisko/_build/pd10/Model_PD10.json" if kond else "Srodowisko/_build/parter/Model_PT02.json")
    d = json.loads(f.read_text("utf8"))
    d = d["dane"]["meble"] if kond else d["meble"]
    return {k: box(v[2], v[3], v[2] + v[4], v[3] + v[5]) for k, v in d.items() if v[1] not in ("dywan", "noc", "roslina")}


def sciany(kond):
    return [(s, unary_union([box(*q) for q in s["rdzen"]])) for s in PD.model(kond).bud().sciany.values() if s.get("kond", 0) == kond]


def otwory(kond):
    a = yaml.safe_load((ROOT / "Srodowisko/dane/architektura.yaml").read_text("utf8"))["otwory"]
    return {k: v for k, v in {**a, **PD.bud().otwory}.items() if v.get("kond", 0) == kond}


# ============================================================ arkusz i podkład
def arkusz(rodzaj, pom, tytul, branza):
    P = dom(pom).pomieszczenia()[pom]
    x0, y0, x1, y1 = P.bounds
    sc = 20 if (x1 - x0) + 2300 <= RZ[2] * 20 and (y1 - y0) + 2300 <= RZ[3] * 20 else 25
    nr = f"{rodzaj}-{pom}"
    r = Rys("A1", nr, f"{pom} {NAZWY[pom]} — {tytul}", f"1:{sc}   •   osie w mm od osi 1/A, y ujemne na południe   •   rzędne od ±0,00", branza, f"1:{sc}", model(REW_ARK.get(nr, REW.get(rodzaj, "0")), DATA_ARK.get(nr, DATA)), stadium=STADIUM)
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    r.rzutnia(*RZ, c, sc)
    r.polnoc(548, 530, 6)
    r.podzialka(30, 60, sc, 2)
    okno = box(c[0] - RZ[2] * sc / 2, c[1] - RZ[3] * sc / 2, c[0] + RZ[2] * sc / 2, c[1] + RZ[3] * sc / 2).buffer(-40)
    return r, sc, P, okno


def podklad(r, sc, pom, okno):
    k = int(pom[0]) - 1
    otw = otwory(k)
    dziury = unary_union([box(*v["rect"]).buffer(1) for v in otw.values()])
    mur = []
    for s, g in sciany(k):
        g = g.difference(dziury).intersection(okno)
        if g.area > 100:
            mur.append(g)
            r.wypelnij(g, (232, 230, 226))
            r.kreskuj(g, s["mat"][0], sc)
            r.wielokat(g, "A-SCIANA-PRZEKROJ", lineweight=35)
    for n, v in otw.items():
        g = box(*v["rect"]).intersection(okno)
        if g.area < 100:
            continue
        r.wielokat(g, "A-STOLARKA", lineweight=18)
        s = v.get("skrzydlo")
        if s and "kier" in s and s["zawias"]:
            x, y = s["zawias"]
            w, d = s["szer"], PD.WEK[s["kier"]]
            cx, cy = g.centroid.coords[0]
            z = (1 if cx > x else -1, 0) if d[0] == 0 else (0, 1 if cy > y else -1)
            a, b = math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(z[1], z[0]))
            r.linia((x, y), (x + d[0] * w, y + d[1] * w), "A-STOLARKA", lineweight=25)
            p, q = (a, b) if (b - a) % 360 < 180 else (b, a)
            r.m.add_arc((x, y), w, p, q, dxfattribs={"layer": "A-OTWIERANIE"})
    for n, g in meble(k).items():
        g = g.intersection(okno)
        if g.area > 100:
            r.wielokat(g, "W-MEBLE", lineweight=9, color=9)
    return unary_union(mur)


def nazwy(r, sc, pom, okno):
    """Nazwy pokoi sąsiednich, po wymiarach i opisach."""
    for q, g in dom(pom).pomieszczenia().items():
        g = g.intersection(okno.buffer(-45 * sc))
        if q != pom and g.area > 6e5:
            g = max(getattr(g, "geoms", [g]), key=lambda a: a.area)
            c = g.representative_point()
            r.opis([f"{q} {NAZWY[q]}"], (c.x, c.y), sc, h=2.0, promien=0, w="A-POMIESZCZENIE", maxr=60, pole=okno.buffer(-22 * sc))


def linia_tnij(r, g, okno, w, **k):
    r.linie(g.intersection(okno), w, **k)


# ============================================================ CO — podłogówka
def przejscia_wymiar(r, sc, pom, okno, S, DJ, P):
    """Osie par w progach i tulejach przy tym pokoju: [(przejście, {pętla: współrzędna})] i łańcuch wymiarowy od ościeża."""
    M, out = dom(pom), []
    rej = P.buffer(420, join_style=2)
    kand = [(n, box(*v["rect"])) for n, v in otwory(int(pom[0]) - 1).items() if n.startswith("D")] + [("tuleja " + t[4], box(*t[:4])) for t in M.D["tuleje"]]
    kand += [("przejście bez ściany", box(*t[:4])) for t in M.D["bez_sciany"]]
    for n, b in kand:
        if not b.intersects(rej):
            continue
        x0, y0, x1, y1 = b.bounds
        poz = (x1 - x0) > (y1 - y0)
        s = LineString([(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)] if poz else [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)])
        osie = {}
        for k in S:
            z, p = DJ[k][:2]
            a, c = z.intersection(s), p.intersection(s)
            if a.is_empty or c.is_empty:
                continue
            a, c = a.centroid, c.centroid
            osie[k] = round(((a.x + c.x) if poz else (a.y + c.y)) / 2)
        if osie:
            out.append((n, "x" if poz else "y", osie))
            v = sorted(osie.values())
            if not n.startswith("przej"):
                bz = (y0 + y1) / 2 if poz else (x0 + x1) / 2
                kr = [x0, x1] if poz else [y0, y1]
                w = [kr[0]] + v + [kr[1]] if n.startswith("D") else v
                for q in v:                                                  # znacznik osi pary
                    r.linia((q, bz - 90), (q, bz + 90), "S-CO-DYL", lineweight=13) if poz else r.linia((bz - 90, q), (bz + 90, q), "S-CO-DYL", lineweight=13)
                if len(w) > 1:
                    r.wymiary(w, bz, sc, "x" if poz else "y", j="mm")
    return out


def co(pom):
    M = dom(pom)
    S, DJ, O = M.petle(), M.dojscia(), M.obliczenia()
    r, sc, P, okno = arkusz("CO", pom, {"1.13": "dojścia pętli, bez podłogówki", "1.14": "magistrale i pion S1, bez podłogówki"}[pom] if pom in M.D.get("bez_podlogowki", []) else "ogrzewanie podłogowe: pętle i dojścia", "Instalacje sanitarne — ogrzewanie")
    mur = podklad(r, sc, pom, okno)
    wlasne = [k for k, s in S.items() if pom in s["pom"]]
    bez = pom in M.D.get("bez_podlogowki", [])
    r.wielokat(P, "A-SCIANA-WYKONCZ", lineweight=35)
    for k, s in S.items():
        mo = k in wlasne
        a, b = s["ciecie"]                                                      # początek i koniec pętli rysuje już dojście
        for g, w in ((substring(s["zas"], a, s["zas"].length), "S-CO-ZAS"), (substring(s["pow"], 0, s["pow"].length - b), "S-CO-POW")):
            linia_tnij(r, g, okno, w, lineweight=35 if mo else 9)
        g = s["pole"].intersection(okno)
        if mo and not g.is_empty:
            r.wielokat(g, "S-CO-DYL", lineweight=13, linetype="KROPKOWA")
    mag = magistrala(r, okno, sc, P, True, int(pom[0]) - 1)
    pion_s1(r, okno, sc)
    tranzyt = []
    for k in S:
        z, p, _, w = DJ[k]
        for g, l in ((z, "S-CO-ZAS"), (p, "S-CO-POW")):
            linia_tnij(r, g, okno, l, lineweight=35 if k in wlasne else 25)
        dl = z.intersection(P).length + p.intersection(P).length
        if dl > 200 or k in wlasne:
            tranzyt.append((k, dl))
    kon = przejscia_wymiar(r, sc, pom, okno, S, DJ, P)
    for v in M.D["przejscia"]:
        b = box(*v[:4]).intersection(okno)
        if b.area > 100:
            r.wielokat(b, "K-KOLIZJA", lineweight=18, linetype="KRESKOWA")
            if b.intersects(P.buffer(60)):
                r.opis([v[4]], b.centroid.coords[0], sc, h=1.8, promien=5, w="K-KOLIZJA", gr1=False, maxr=30)
    # opisy pętli i dojść
    for k in wlasne:
        wol = S[k]["pole"].intersection(P).buffer(-350)
        gest = unary_union([LineString(q).buffer(60) for d in DJ.values() for q in d[:2]])
        c = (wol.difference(gest) if wol.difference(gest).area > 3e5 else S[k]["pole"].intersection(P)).representative_point()
        r.opis([k, f"T {S[k]['d']['T']}   L {L2(O[k]['L'])} m   {L2(O[k]['lpm'], 2)} l/min"], (c.x, c.y), sc, h=2.3, promien=0, w="S-CO-ZAS", maxr=40)
    for k, dl in tranzyt:
        if dl > 200:
            g = LineString(DJ[k][0]).intersection(P)
            g = max(getattr(g, "geoms", [g]), key=lambda a: a.length)
            if g.length > 250:
                i = sorted(q for q, d in tranzyt).index(k)
                c = g.interpolate(.2 + .6 * (i % 5) / 4, normalized=True)
                r.opis([f"→ {k}" if k not in wlasne else k], (c.x, c.y), sc, h=1.8, promien=1.5, w="S-CO-POW", gr1=False, maxr=30)
    for n, (x, y) in M.D["rozdzielacze"].items():
        if okno.contains(Point(x, y)):
            if n in M.D.get("szafki", {}):
                r.wielokat(box(*M.D["szafki"][n]), "S-CO-ZAS", lineweight=35)
            r.opis([n], (x, y), sc, h=2.6, promien=3, w="S-CO-ZAS", maxr=30)
    # łańcuchy: lico ściany → skrajne osie każdej pętli
    x0, y0, x1, y1 = P.bounds
    wx, wy = [x0, x1], [y0, y1]
    for k in wlasne:
        b = S[k]["rura"].bounds
        wx += [b[0], b[2]]
        wy += [b[1], b[3]]
    r.wymiary([v for v in wx if x0 - 5 <= v <= x1 + 5], y1 + 560, sc, "x", odn=y1 + 300, j="mm")
    r.wymiary([v for v in wy if y0 - 5 <= v <= y1 + 5], x0 - 620, sc, "y", odn=x0 - 300, j="mm", **({"minseg": 30} if pom == "2.01" else {}))
    nazwy(r, sc, pom, okno)
    y = 556
    if bez:
        phi, ms = 0, 0
        opis = {"1.13": "Przez posadzkę przechodzi pięć par rur z rozdzielacza CO01 w garażu: kuchnia, jadalnia, salon i komunikacja przy jadalni. Pary w otulinie, żeby nie grzały zapasów.",
                "1.14": "W posadzce nie ma rur pętli. W izolacji leżą tylko magistrale do CO01 i CO02. Pion S1 wychodzi przez strop do wnęki SP12a w holu 2.01."}[pom]
        y = r.pakapit("Pomieszczenie bez ogrzewania podłogowego, decyzja inwestora z 25.12.2026. " + opis +
                      f" Straty ciepła przy −22 °C wynoszą {PD.OZC[pom]['PHI']:.0f} W; czy pokryją je zyski z urządzeń i rur, sprawdzi projektant instalacji sanitarnych.", XT, y, WT, 2.5) - 7
    else:
        y = r.tabela(XT, y, [("Pętla", 19), ("Pole m²", 17), ("T mm", 14), ("Pole m", 17), ("Dojście m", 21), ("Razem m", 19), ("l/min", 14), ("Δp kPa", 17), ("Moc W", 16), ("Straty W", 18), ("ts °C", 15), ("Zas./σ", 20), ("Obejmuje", 52)],
                     [(k, L2(O[k]["A"]), S[k]["d"]["T"], L2(O[k]["L_pok"]), L2(O[k]["L_doj"]), L2(O[k]["L"]), L2(O[k]["lpm"], 2), L2(O[k]["dp"]), f"{O[k]['moc']:.0f}", f"{O[k]['phi']:.0f}", L2(O[k]["ts"]),
                       f"36 / {O[k]['sig']:.0f} K", ", ".join(S[k]["pom"]) + " " + S[k]["d"].get("nazwa", "")) for k in wlasne], 2.2, 1.1, "Pętle w tym pomieszczeniu") - 7
        phi, m, ms, zab = M.moc_skuteczna()[pom]
        gz = M.D.get("grzejniki", {}).get(pom, 0)
        y = r.tabela(XT, y, [("Bilans pomieszczenia przy −22 °C", 150), ("W", 30), ("Wynik", 79)],
                     [("Straty ciepła (OZC z PW IS)", f"{phi:.0f}", ""), ("Moc całej posadzki przy zasilaniu 36 °C", f"{m:.0f}", "rury leżą na całej posadzce, zasada P-01"),
                      (f"Moc bez {L2(zab)} m² pod stałą zabudową" + (f", z grzejnikiem {gz} W" if gz else ""), f"{ms:.0f}", "wystarcza" if ms >= phi else f"mniej o {phi - ms:.0f} W; inwestor przyjął bez dogrzewania ({'P-265' if pom == '2.03' else 'P-184'})" if pom in M.D.get("moc_przyjeta", []) else f"BRAK {phi - ms:.0f} W")], 2.2, 1.1, "Moc") - 7
    if tranzyt:
        obce = [k for k, d in tranzyt if d > 200 and k not in wlasne]
        if obce:
            y = r.tabela(XT, y, [("Przez pokój przechodzą", 45), ("Do pomieszczenia", 107), ("Rury", 107)], [(k, ", ".join(f"{q} {NAZWY[q]}" for q in S[k]["pom"]), "2 × PE-Xa 16 × 2") for k in obce], 2.2, .9, "Dojścia pętli sąsiednich") - 7
    if kon:
        y = r.tabela(XT, y, [("Miejsce", 50), ("Oś", 10), ("Pętla i współrzędna osi pary [mm]", 199)], [(n, o, ";  ".join(f"{k[2:]}: {v}" for k, v in sorted(q.items(), key=lambda a: a[1]))) for n, o, q in kon], 2.2, 1.1, "Przejścia rur") - 7
    par = pom[0] == "1"
    lb = O[wlasne[0]]["R_lb"] if wlasne else .02
    txt = [("Posadzka", ("Parter: płyta, EPS 200 mm, folia, jastrych 65–70 mm z rurą na spodzie. Pętle i dojścia leżą w jednej warstwie. Niżej, w izolacji: magistrale 26 × 3 na −0,15 i woda na −0,205; kanalizacja pod płytą." if par else
                         "Poddasze: strop, EPS 140 mm, folia, jastrych 70 mm z rurą na spodzie. Pętle i dojścia leżą w jednej warstwie, kanalizacja DN50 niżej, w EPS.")),
           ("Rury", f"PE-Xa 16 × 2 z barierą EVOH, jeden odcinek od belki do belki, łuki co najmniej R80, 50 mm od przegród. Czerwona linia to zasilanie, niebieska powrót. Opór posadzki przyjęty do obliczeń {L2(lb, 2)} m²K/W."),
           ("Dojścia", "Rury pary co 50 mm, równolegle, obok pętli, nigdy pod nimi. Żadne dwie rury się nie krzyżują. W wiązkach, progach i tulejach rura w osłonie 25. Ściany nośne tylko w otworach drzwi, działowe w tulejach."
             + (" Wyjątek: mur pod oknem O11. Otwór 700 × 250 od wieńca fundamentowego do wierzchu jastrychu zostawić przy murowaniu, rury w osłonach, uszczelnienie w klasie ogniowej ściany. Wymaga zgody konstruktora." if pom in ("1.13", "1.15") else "")),
           ("Zabudowa", "Rury leżą także pod meblami. Mebli i progów nie kotwić do posadzki. Szary kontur pokazuje meble."),
           ("Odbiór", "Próba 6 bar przez 24 h przed wylaniem, 3 bar podczas wylewania. Zdjęcia z miarką. Wygrzewanie jastrychu według protokołu.")]
    if any(o["pom"] == pom and "O" == n[0] and o["z"][0] < 100 for n, o in otwory(int(pom[0]) - 1).items()):
        txt.insert(2, ("Okno do podłogi", "Przy przeszkleniu rozstaw zmniejszony do połowy albo mniej w pasie co najmniej 0,40 m, zasilanie dochodzi najpierw pod szybę. Zasada P-02."))
    for k in wlasne:
        if "szereg" in S[k]["d"]:
            txt.insert(1, ("Jeden obwód", f"{k} i {S[k]['d']['szereg']} leżą w szeregu: powrót pierwszej pętli przechodzi bez złączki w zasilanie drugiej. Rozdzielacz ma 13 obwodów na 14 pętli. Długość, przepływ i opór w tabeli dotyczą całego obwodu."))
    if pom == "2.06":
        txt.insert(1, ("Nadciąg Poz-0.1", "Nad belką zostaje 30 mm, więc rury jej nie przekraczają. Trzy pary na południe omijają ją od zachodu, w tunelu za ścianką SP11b. Przez północną część siłowni idą też pary do 2.03, 2.04 i 2.05, dalej drzwiami D-2.06."))
    if pom in ("2.01", "2.07"):
        txt.insert(1, ("Przewody główne", "2 × 26 × 3 z pionu S1 idą w izolacji podłogi holem, potem tuleją pod ścianą działową SP08 przy X 7600 i pod szafkę CO03. Bez złączy, nic nie biegnie po ścianach strychu. Otwór 160 × 60 przy stropie zostawić przy murowaniu (P-252)."))
    if phi > ms:
        txt.insert(0, ("Moc podłogi", f"{'Bez grzejnika' if pom == '2.03' else 'Po rezygnacji z ogrzewania ściennego'} podłoga pokrywa {100 * ms / phi:.0f}% strat przy −22 °C i temperaturze 24 °C w pokoju. Inwestor przyjął to {'27.12.2026, zostaje gniazdo W14 (P-265)' if pom == '2.03' else '25.12.2026, bez dogrzewania (P-184)'}."))
    for t, s in txt:
        if y < 84:
            raise ValueError(f"CO-{pom}: brak miejsca na opis")
        r.pt(t, XT, y - 2.6, 2.6, gr=True)
        y = r.pakapit(s, XT + 40, y, WT - 42, 2.5) - 3
    if y < 70:
        raise ValueError(f"CO-{pom}: kolumna wchodzi na tabelkę, y={y:.0f}")
    legenda(r, [("S-CO-ZAS", None, "zasilanie w jastrychu"), ("S-CO-POW", None, "powrót w jastrychu"), ("S-CO-DYL", "KROPKOWA", "granica pola pętli"), ("K-KOLIZJA", "KRESKOWA", "miejsce bez rur")] + ([("A-SCIANA-WYKONCZ", "OSIOWA", "magistrala 26 × 3, niżej w izolacji")] if mag else []))
    return r


def magistrale(kond):
    """[(nazwa, oś pary, półrozstaw)] przewodów 26 × 3 w izolacji podłogi."""
    if kond:
        m = Y("poddasze_co_PD11.yaml")["magistrale_co"]
        return [("CO03", {w: LineString([(x, -s) for x, s in m[k]]) for k, w in (("Z", "S-CO-ZAS"), ("P", "S-CO-POW"))})]
    return [(n, {w: LineString(trasy()[k]).offset_curve(d, join_style=2) for d, w in ((40, "S-CO-ZAS"), (-40, "S-CO-POW"))}) for n, k in (("CO02", "magistrala"), ("CO01", "magistrala_co01"))]


def magistrala(r, okno, sc, P, tlo=False, kond=0):
    jest = False
    for n, rury in magistrale(kond):
        for w, o in rury.items():                            # na arkuszach CO tylko tło: leży głębiej, w izolacji pod rurami pętli
            jest |= o.intersects(okno)
            linia_tnij(r, o, okno, *(("A-SCIANA-WYKONCZ",) if tlo else (w,)), linetype="OSIOWA", **(dict(lineweight=13, color=9) if tlo else dict(lineweight=50)))
        q = rury["S-CO-ZAS"].intersection(P)
        if q.length > 900:
            q = max(getattr(q, "geoms", [q]), key=lambda a: a.length)
            c = q.interpolate(.62 if kond and P.bounds[1] < -12000 else .35, normalized=True)
            r.opis([f"magistrala {n} 2 × 26 × 3" + (" w izolacji podłogi" if kond else " w izolacji, oś −0,15" if tlo else ", oś −0,15")], (c.x, c.y), sc, h=1.8, promien=6, w="A-POMIESZCZENIE" if tlo else "S-CO-ZAS", gr1=False, maxr=40)
    return jest


def pion_s1(r, okno, sc):
    """Pion S1 (P-192): pięć rur w otworze stropu nad 1.14, na poddaszu we wnęce SP12a holu."""
    s = PD.BUD["instalacje"]["piony"]["S1"]
    b = box(*s["obudowa"])
    if not okno.contains(b):
        return
    r.wielokat(b, "K-KOLIZJA", lineweight=25, linetype="KRESKOWA")
    for (x, y, _, _, d), w in zip(s["rury"], ("S-CO-ZAS", "S-CO-POW", "S-WOD-ZW", "S-WOD-CWU", "S-WOD-CYR")):
        r.m.add_circle((x, y), d / 2, dxfattribs={"layer": w, "lineweight": 35})
    r.opis(["Pion S1", "2 × 26 × 3, ZW 25, CWU 20, CYR 16"], b.centroid.coords[0], sc, h=2.0, promien=8, w="S-CO-ZAS", maxr=60)


def legenda(r, poz):
    x = 150
    for i, (w, lt, t) in enumerate(poz):
        a, b = x + (i % 3) * 128, 64 - (i // 3) * 8
        k = {"layer": w, "lineweight": 35}
        if lt:
            k["linetype"] = lt
        if t == "kabel gniazd w podłodze pralni":
            k["color"] = 94
        r.p.add_line((a, b), (a + 14, b), dxfattribs=k)
        r.pt(t, a + 17, b - 1, 2.0)


# ============================================================ IS — woda, kanalizacja, rekuperacja
@lru_cache(None)
def trasy():
    return Y("trasy_parter.yaml")


@lru_cache(None)
def kanaly():
    """{zawór: [oś każdego kanału]} — kanały ComfoTube Flat 51, 138 × 51 na płasko (P-325)."""
    return {k: [LineString(q) for q in v] for k, v in trasy()["kanaly"].items()}


KAN = 138                                       # szerokość kanału Flat 51
SKRZYNKI = [box(2785, -13035, 4120, -11200)]     # za ścianą-szafą rekuperacji dopływy przechodzą nad kanałami (P-326)


def kontrola_kanalow():
    """Kanały leżą na stropie poddasza: nie przez nadciąg, otwór schodów i ściany nośne poza drzwiami; poza ścianą-szafą żadne dwa się nie krzyżują (P-325)."""
    M, bl = PD.model(1), []
    pas = [(k, l.buffer(KAN / 2, cap_style=2, join_style=2)) for k, L in kanaly().items() for l in L]
    for v in M.D["przejscia"]:
        b = box(*v[:4]).buffer(-50 if "Poz-0.1" in v[4] else 0, join_style=2)          # w podłogówce obwiednia belki ma zapas 50
        for k, g in pas:
            if not any(t in v[4] for t in ("ściana-szafa", "klapa", "pod centralą")) and g.intersection(b).area > 50 and not (k[:6] == "N-1.09" and "Poz-0.1" in v[4]):
                bl.append(f"{k} × {v[4]}")
    drzwi = unary_union([box(*v["rect"]).buffer(15) for n, v in otwory(1).items() if n.startswith("D")])
    for s, g in sciany(1):
        nr = s.get("id") or next((q for q, z in M.bud().sciany.items() if z is s), "?")
        if nr in ("SP01", "SP06"):
            for k, q in pas:
                if q.intersection(g.difference(drzwi)).area > 50:
                    bl.append(f"{k} przez ścianę nośną {nr}")
    for i, (a, g) in enumerate(pas):
        for j in range(i + 1, len(pas)):
            q = g.intersection(pas[j][1])
            if q.area > 1 and {a, pas[j][0]} not in [{x, y} for x, y in trasy()["trojniki"].items()]:
                bl.append(f"kanał na kanale {a} / {pas[j][0]} przy {q.centroid.x:.0f}, {q.centroid.y:.0f}")
    return sorted(set(bl))


def kontrola_tras():
    """Końce tras przy przyborach i nawiewnikach, komplet kanałów, odstęp kanałów od puszek w stropie."""
    T, SAN, WEN = trasy(), Y("wod_kan.yaml")["sanitarne"], Y("wentylacja_ac.yaml")["wentylacja"]
    pt = json.loads((BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    bl = []
    for q in T["rury"]:
        if q["do"] in SAN:
            d = min(math.dist(SAN[q["do"]]["xy"], q["pkt"][0]), math.dist(SAN[q["do"]]["xy"], q["pkt"][-1]))
            if d > 130:
                bl.append(f"{q['id']}: koniec {d:.0f} mm od {q['do']}")
    for k, s in SAN.items():
        w = {q["w"] for q in T["rury"] if k == q.get("przez") or q["do"] in (k, {"U1B": "U1A", "BD1": "WC1", "ZS1": "-", "WP2": "-"}.get(k))}
        for pole, wa in (("zw", "S-WOD-ZW"), ("cw", "S-WOD-CWU")):
            if s[pole] and wa not in w and k not in ("ZS1", "BD1"):
                bl.append(f"{k}: brak {wa}")
    for k, v in WEN.items():
        if k.startswith("KN"):
            continue
        if k not in T["kanaly"]:
            bl.append(f"{k}: brak trasy")
            continue
        if len(T["kanaly"][k]) != v["rury"]:
            bl.append(f"{k}: {len(T['kanaly'][k])} tras, {v['rury']} kanały")
        for q in T["kanaly"][k]:
            cel_ = v.get("strop", v["xy"])
            if math.dist(q[-1], cel_) > 80:
                bl.append(f"{k}: koniec {math.dist(q[-1], cel_):.0f} mm od zaworu")
        if k in T["pod_stropem"] and (T["pod_stropem"][k][0] != v["strop"] or T["pod_stropem"][k][-1] != v["xy"]):
            bl.append(f"{k}: odcinek pod stropem nie łączy otworu z zaworem")
        for i, p in pt.items():
            d = min(l.distance(Point(p[2], p[3])) for l in kanaly()[k])
            if p[4] >= 2790:
                dx, dy = T["kabel_bokiem"].get(i, (0, 0))
                d = min(l.distance(Point(p[2] + dx, p[3] + dy)) for l in kanaly()[k])
                if d < KAN / 2 + 30:
                    bl.append(f"{k}: kanał nad wyjściem kabla {i} ({d:.0f} mm od osi)")
    g = unary_union([LineString(T[k]).buffer(75, cap_style=2, join_style=2) for k in ("magistrala", "magistrala_co01")])
    otw11 = box(*otwory(0)["O11"]["rect"])
    dr = unary_union([box(*v["rect"]).buffer(15) for n, v in otwory(0).items() if n.startswith("D")])
    M = PD.model(0)
    for q in T["rury"]:
        if q["w"] != "S-KAN":
            for s_, w in sciany(0):
                if s_["klasa"] != "dzialowa" and LineString(q["pkt"]).buffer(15).intersection(w).difference(dr).area > 50:
                    bl.append(f"{q['id']} przez ścianę nośną {s_.get('opis')}")
    for v in M.D["przejscia"]:
        if box(*v[:4]).intersection(g).area > 50:
            bl.append(f"magistrala × {v[4]}")
    for sc_, q in sciany(0):
        if q.intersection(g).difference(dr).difference(otw11).area > 50:
            nr = sc_.get("id") or next((a for a, z in M.bud().sciany.items() if z is sc_), "?")
            if nr not in T.get("magistrala_dzialowki", []):
                bl.append(f"magistrala przez ścianę {nr}")
    return bl + kontrola_kanalow()


def is_(pom):
    T, SAN, WEN = trasy(), Y("wod_kan.yaml")["sanitarne"], Y("wentylacja_ac.yaml")["wentylacja"]
    r, sc, P, okno = arkusz("IS", pom, "woda, kanalizacja i rekuperacja", "Instalacje sanitarne i wentylacja")
    podklad(r, sc, pom, okno)
    mag = magistrala(r, okno, sc, P)
    pion_s1(r, okno, sc)
    r.wielokat(P, "A-SCIANA-WYKONCZ", lineweight=35)
    rury, kan = [], []
    for q in T["rury"]:
        g = LineString(q["pkt"])
        linia_tnij(r, g, okno, q["w"], lineweight=30)
        if g.intersection(P).length > 60:
            rury.append((q, g.intersection(P)))
    for k, L in kanaly().items():
        for i, g in enumerate(L):
            pas = g.buffer(KAN / 2, cap_style=2, join_style=2).intersection(okno)
            if pas.area > 100:
                r.wielokat(pas, "S-WENT-KANAL", lineweight=13)
            if i == 0 and g.intersection(P).length > 60:
                kan.append((k, g.intersection(P)))
        for q in T["pod_stropem"].get(k, []) and [LineString(T["pod_stropem"][k])]:           # odcinek Ø100 pod stropem (P-327)
            pas = q.buffer(50, cap_style=2).intersection(okno)
            if pas.area > 100:
                r.wielokat(pas, "S-WENTYLACJA", lineweight=25)
                r.opis([f"{k}  rura Ø100 pod stropem"], tuple(pas.centroid.coords[0]), sc, h=1.8, promien=2, w="S-WENTYLACJA", gr1=False)
    y = 556
    zaw = [(k, v) for k, v in WEN.items() if P.buffer(50).contains(Point(v["xy"]))]
    for k, v in zaw:
        r.m.add_circle(v["xy"], 62.5, dxfattribs={"layer": "S-WENTYLACJA", "lineweight": 40})
        r.m.add_circle(v["xy"], 25, dxfattribs={"layer": "S-WENTYLACJA", "lineweight": 25})
        r.opis([k, f"{v['q']} m³/h  Ø125"], v["xy"], sc, h=2.2, promien=5, w="S-WENTYLACJA")
    if zaw:      # jeden łańcuch na wszystkie zawory pokoju, bez powtórzonych wymiarów (P-327)
        x0, y0, x1, y1 = P.bounds
        r.wymiary(sorted({x0, x1, *(v["xy"][0] for _, v in zaw)}), y1 + 560, sc, "x", odn=y1 + 300, j="mm")
        r.wymiary(sorted({y0, y1, *(v["xy"][1] for _, v in zaw)}), x0 - 620, sc, "y", odn=x0 - 300, j="mm")
    prz = [(k, s) for k, s in SAN.items() if s["pom"] == pom]
    for k, s in prz:
        r.m.add_circle(s["xy"], 45, dxfattribs={"layer": "S-WODKAN", "lineweight": 40})
        r.opis([k, f"h {s['h']}" + (f"  DN{s['dn']}" if s["dn"] else "")], s["xy"], sc, h=2.2, promien=5, w="S-WODKAN")
    for q, g in rury:
        g = max(getattr(g, "geoms", [g]), key=lambda a: a.length)
        c = g.interpolate(.5, normalized=True)
        r.opis([f"{q['id']} {q['dn']}"], (c.x, c.y), sc, h=1.8, promien=1.5, w=q["w"], gr1=False)
    for k, g in kan:
        g = max(getattr(g, "geoms", [g]), key=lambda a: a.length)
        c = g.interpolate(.4, normalized=True)
        r.opis([f"{k}  {WEN[k]['rury']} × Flat 51"], (c.x, c.y), sc, h=1.8, promien=2, w="S-WENT-KANAL", gr1=False)
    nazwy(r, sc, pom, okno)
    if zaw or prz:
        y = r.tabela(XT, y, [("Punkt", 20), ("X / Y mm", 38), ("h mm", 16), ("Dane", 45), ("Opis", 140)],
                     [(k, f"{v['xy'][0]} / {v['xy'][1]}", str(v.get("h", 2800)), f"{v['q']} m³/h, {v['rury']} kan.", v["uwaga"]) for k, v in zaw] +
                     [(k, f"{s['xy'][0]} / {s['xy'][1]}", s["h"], " + ".join(t for t, b in ((f"DN{s['dn']}", s["dn"]), ("ZW", s["zw"]), ("CWU", s["cw"]), ("cyrk.", s["cyrk"])) if b), s["opis"]) for k, s in prz], 2.2, 1.1, "Punkty w pomieszczeniu") - 7
    if rury:
        y = r.tabela(XT, y, [("Przewód", 30), ("Rodzaj", 36), ("Średnica", 24), ("Prowadzi do", 40), ("Długość w pokoju m", 45), ("Poziom", 84)],
                     [(q["id"], {"S-KAN": "kanalizacja", "S-WOD-ZW": "woda zimna", "S-WOD-CWU": "ciepła woda", "S-WOD-CYR": "cyrkulacja"}[q["w"]], q["dn"], q["do"], L2(g.length / 1000),
                       "pod płytą, spadek 2%" if q["w"] == "S-KAN" else "w EPS na −0,205, otulina") for q, g in rury], 2.2, .9, "Rury przechodzące przez pomieszczenie") - 7
    if kan:
        y = r.tabela(XT, y, [("Kanał", 30), ("Liczba", 24), ("Przepływ m³/h", 36), ("Na kanał m³/h", 36), ("Długość całej trasy m", 48), ("Obsługuje", 85)],
                     [(k, WEN[k]["rury"], WEN[k]["q"], L2(WEN[k]["q"] / WEN[k]["rury"], 0), L2(kanaly()[k][0].length / 1000), f"{k[2:6]} {NAZWY.get(k[2:6], '')}") for k, _ in kan], 2.2, .9, "Kanały rekuperacji nad pomieszczeniem") - 7
    txt = [("Kanały", "ComfoTube Flat 51 (138 × 51) w ociepleniu nad stropem parteru, w jednej warstwie, bez skrzyżowań. Do sypialni i gabinetu najwyżej 30 m³/h na kanał, w pozostałych pokojach 45. Każdy kanał ma własną trasę od rozdzielacza na strychu. Zawór Ø125 przez płytę, otwór wykonać przed betonowaniem. Bez sufitu podwieszanego."),
           ("Woda", "PE-RT/Al/PE w otulinie, w ociepleniu podłogi pod dojściami ogrzewania. Rury wody krzyżują dojścia pętli niżej o 95 mm. Gdzie krzyżują się dwie rury wody, jedna schodzi na −0,245. Woda nie przechodzi przez ściany nośne poza drzwiami. Próba 10 bar przed zakryciem."),
           ("Kanalizacja", "PVC-U pod płytą, spadek co najmniej 2%. Przejścia przez płytę szczelne. Próba przed zasypaniem."),
           ("Ogrzewanie", f"Pętle i dojścia pokazuje arkusz CO-{pom}.")]
    klima = {"1.05": "Odpływ skroplin W2, Ø50 pod płytą do KA-W, ułożyć przed betonowaniem.",
             "1.07": "Jednostka W2 nad drzwiami. Syfon suchy skroplin w ścianie SW15, H 500, z dostępem.",
             "1.08": "Skropliny W3 wchodzą przez ścianę do szafki W01, syfon suchy H 1300, dalej do podejścia WC.",
             "1.09": "Salon chłodzi jednostka W3 w jadalni.", "1.10": "Jednostka W3 na ścianie WC, chłodzi całą strefę dzienną."}
    if pom in klima:
        txt.insert(0, ("Klimatyzacja", klima[pom] + " Rury, otwory i detale: arkusze IS-K1, IS-K2 i IS-K3."))
    if pom == "1.11":
        txt.insert(0, ("Okap", "Pochłaniacz z filtrem tłuszczowym i węglowym lub plazmowym, bez kanału na dach (P-324). Otworu Ø220 w stropie i nawiewu Ø180 w ścianie nie wykonywać. Wilgoć i resztę zapachów usuwają zawory W-1.11 i W-1.11b; na czas gotowania klawisz KL25.5 włącza trzeci bieg rekuperacji na 30 minut. Okap nie wytwarza podciśnienia, więc blokada przy kominku jest zbędna."))
    if not zaw:
        txt.insert(0, ("Wymiana powietrza", {"1.02": "Pokój przepływowy bez zaworu. Powietrze z nawiewów 1.04, 1.07, 1.09 i 1.10 przechodzi do wywiewów pralni, łazienki i WC przez podcięcia drzwi: 1.04 i 1.05 21 mm, 1.03 17 mm, 1.07 14 mm, 1.08 14 mm.",
                                         "1.12": "Bez zaworu w tym pomieszczeniu.", "1.15": "Garaż ma wentylację grawitacyjną według PW IS: nawiew szczelinami w bramie, wywiew Ø150 ponad dach. Nie jest połączony z rekuperacją domu. Drzwi do domu szczelne EI30."}.get(pom, "Bez zaworu w tym pomieszczeniu.")))
    for t, s in txt:
        r.pt(t, XT, y - 2.6, 2.6, gr=True)
        y = r.pakapit(s, XT + 40, y, WT - 42, 2.5) - 3
    if y < 70:
        raise ValueError(f"IS-{pom}: kolumna wchodzi na tabelkę, y={y:.0f}")
    legenda(r, [("S-WOD-ZW", None, "woda zimna"), ("S-WOD-CWU", None, "ciepła woda"), ("S-WOD-CYR", None, "cyrkulacja"), ("S-KAN", None, "kanalizacja pod płytą"), ("S-WENT-KANAL", None, "kanał Flat 51 nad stropem"), ("S-WENTYLACJA", None, "zawór Ø125")] + ([("S-CO-ZAS", "OSIOWA", "magistrala CO 2 × 26 × 3")] if mag else []))
    return r


# ============================================================ IE — elektryka i Smart Home
# Wyjście kabli z RPral przez strop: dwa otwory pod suchą wnęką A14 łazienki 2.03, dalej podłogą 2.04 i progami D-2.04, D-2.05 (P-227).
OTWORY_RPRAL = {"230 V": (11690, -7240, 11790, -7090), "24 V, LAN i alarm": (11840, -7240, 11940, -7090)}
GORA = [(12560, -9330), (12560, -7075), (11740, -7075), (11740, -7970), (11940, -7970)]
# Gniazda holu: kabel w pralni na podkładzie pod EPS parteru (oś −0,28), pod rurami; przez ścianę na wprost gniazda, Ø25.
DOL = {"1.02": [[(11940, -7970), (11940, -8260), (13610, -8260), (13610, -7900), (13915, -7900)], [(12470, -8260), (12470, -8590)]]}
ODNOGI = {"1.02": [[(12560, -9330), (10680, -9330)]]}
WIAZKI = {"1.02": ([(15400, -9330), *GORA], "RPral w 1.03"),
          "1.03": ([(12560, -4980), *GORA[1:]], "RPral, szafa SW09"),
          "1.06": ([(17500, -12500), (15250, -12500), (15250, -9330), *GORA], "RPral w 1.03"),
          "1.07": ([(15250, -17050), (15250, -9330), *GORA], "RPral w 1.03"),
          "1.09": ([(10250, -17150), (10250, -11600)], "RG i RACK w 1.14, DIN dawnej R-AUT"),
          "1.05": ([(16340, -10500), (16340, -9330), *GORA], "RPral w 1.03"),
          "1.10": ([(11200, -10600), (3500, -10600), (3500, -8650), (3250, -8650)], "RG i RACK w 1.14"),
          "1.11": ([(6300, -10600), (3500, -10600), (3500, -8650), (3250, -8650)], "RG i RACK w 1.14"),
          "1.15": ([(6900, -5250), (700, -5250), (700, -7300)], "RG i RACK w 1.14")}


@lru_cache(None)
def rev2():
    b = ROOT / "00_Wejscie/Projekt wykonawczy rev2/Zestawienia"
    c = lambda f: list(csv.DictReader((b / f).open(encoding="utf-8-sig"), delimiter=";"))
    k, o, zm = {q["Kabel"]: q for q in c("Kable.csv")}, {q["Obwód"]: q for q in c("Obwody.csv")}, Y("elektryka_sh.yaml")
    k.update({n: {"Typ": t} for n, t in zm["kable_nowe"].items()})
    for n, v in zm.get("kable_zmiany", {}).items():
        k[n].update(v)
    for n, v in zm["obwody_zmiany"].items():
        o[n].update(v)
    return k, o


def punkty(pom):
    pt = json.loads((BAZA / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    return {k: dict(id=k, g=v[1], x=v[2], y=v[3], h=v[4], ster=v[5], obw=v[6], kab=v[7], opis=v[8], nowy=False) for k, v in pt.items() if v[0] == pom}


def symbol(r, sc, p, P):
    import cad_pokoje as CP
    x, y, i, g = p["x"], p["y"], p["id"], p["g"]
    a = kier(p, P)
    if g == "LED" or (g == "L" and "LED" in p["opis"] and "downlight" not in p["opis"] and p["h"] < 2790):
        CP._sym_wypust24(r, x, y, sc)
    elif g == "L":
        CP._sym_oprawa(r, x, y, sc, night=p["h"] < 2700)
    elif i.startswith("KL"):
        CP._sym_lacznik(r, x, y, sc, 1 if "1-klaw" in p["opis"] else 2, a)
    elif i.startswith("GN"):
        CP._sym_gniazdo(r, x, y, sc, a)
    elif g == "T":
        w = "T-LAN" if i.startswith(("LAN", "HD", "CAM", "AP", "UP", "KG", "PR")) else "T-SSWIN"
        r.wypelnij(box(x - 38, y - 38, x + 38, y + 38), (255, 255, 255))
        r.wielokat(box(x - 38, y - 38, x + 38, y + 38), w, lineweight=30)
        r.linia((x - 38, y - 38), (x + 38, y + 38), w, lineweight=18)
    elif g in ("K", "H"):
        r.wypelnij(Point(x, y).buffer(40), (236, 248, 238))
        r.m.add_circle((x, y), 40, dxfattribs={"layer": "E-STEROWANIE" if i[0] == "N" else "T-AUTOMATYKA", "lineweight": 30})
    else:
        r.wypelnij(box(x - 80, y - 50, x + 80, y + 50), (255, 255, 255))
        r.wielokat(box(x - 80, y - 50, x + 80, y + 50), "E-SILA", lineweight=35)


def kier(p, P):
    """Kierunek w głąb pokoju dla punktu na ścianie; None w stropie."""
    x0, y0, x1, y1 = P.bounds
    best = (9e9, 0)
    K = list(P.exterior.coords)
    ccw = P.exterior.is_ccw
    for a, b in zip(K, K[1:]):
        d = LineString([a, b]).distance(Point(p["x"], p["y"]))
        if d < best[0]:
            t = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + (90 if ccw else -90)
            best = (d, round(t) % 360)
    return best[1]


def ie(pom):
    KAB, OBW = rev2()
    r, sc, P, okno = arkusz("IE", pom, "elektryka i Smart Home", "Instalacje elektryczne, teletechnika i Smart Home")
    podklad(r, sc, pom, okno)
    r.wielokat(P, "A-SCIANA-WYKONCZ", lineweight=35)
    for n, v in PD.BUD["belki"].items():
        b = box(*v["rect"])
        if pom[0] == "1" and b.intersects(P):
            bi = b.intersection(okno)
            r.wielokat(bi, "A-NAD", lineweight=25)
            bp = b.intersection(P)
            cy = bp.centroid.y if not bp.is_empty else bi.centroid.y
            r.tekst(f"{n}, {v['rodzaj'].split(', ')[-1]}", (bi.centroid.x, cy), 1.8, sc, w="A-NAD", rot=90, tlo=True)
    L = punkty(pom)
    wia, dokad = WIAZKI[pom]
    W = LineString(wia)
    WE = [W] + [LineString(q) for q in ODNOGI.get(pom, [])]
    WS = [q.offset_curve(120) for q in WE]
    for q in WE:
        r.linie(q.intersection(okno), "E-TRASA", lineweight=60)
    for q in WS:
        r.linie(q.intersection(okno), "T-LAN", lineweight=50, linetype="KRESKOWA")
    for q in DOL.get(pom, []):
        r.linie(LineString(q).intersection(okno), "E-GNIAZDO", lineweight=50, linetype="KRESKOWA", color=94)
    if "RPral" in dokad:
        for q in OTWORY_RPRAL.values():
            r.wielokat(box(*q).intersection(okno), "K-KOLIZJA", lineweight=35)
    ob = [Point(p["x"], p["y"]).buffer(60) for p in L.values()]
    for p in L.values():
        if p["h"] == 0 or p["kab"] in ("—",) or not okno.contains(Point(p["x"], p["y"])) or (pom in DOL and p["g"] == "G"):
            continue
        sel = p["g"] in ("T", "H") or p["id"].startswith(("KL", "CZ", "MW", "PIR", "PNO"))
        w = min(WS if sel else WE, key=lambda q: q.distance(Point(p["x"], p["y"])))
        q = w.interpolate(w.project(Point(p["x"], p["y"])))
        g = LineString([(p["x"], p["y"]), (p["x"], q.y), (q.x, q.y)] if abs(q.x - p["x"]) > 1 and abs(q.y - p["y"]) > 1 else [(p["x"], p["y"]), (q.x, q.y)])
        r.linie(g, "T-LAN" if sel else "E-TRASA", lineweight=13, linetype="KRESKOWA")
    for p in L.values():
        symbol(r, sc, p, P)
    x0, y0, x1, y1 = P.bounds
    sc_ = lambda p: p["h"] < 2650
    lic = {0: [], 90: [], 180: [], 270: []}
    for p in L.values():
        if sc_(p) and P.exterior.distance(Point(p["x"], p["y"])) < 160 and x0 - 160 < p["x"] < x1 + 160 and y0 - 160 < p["y"] < y1 + 160:
            lic.setdefault(kier(p, P), []).append(p)
    su = [p for p in L.values() if not sc_(p) and P.contains(Point(p["x"], p["y"]))]
    for a, base, odn, os_ in ((270, y1 + 480, y1 + 260, "x"), (90, y0 - 480, y0 - 260, "x"), (0, x0 - 480, x0 - 260, "y"), (180, x1 + 480, x1 + 260, "y")):
        v = [p[os_] for p in lic[a]]
        if v:
            kr = [x0, x1] if os_ == "x" else [y0, y1]
            r.wymiary(kr + [q for q in v if kr[0] < q < kr[1]], base, sc, os_, odn=odn, j="mm", strona=-1 if a in (90,) else 1, minseg=20)
    if su:
        r.wymiary([x0, x1] + [p["x"] for p in su], y1 + 820, sc, "x", odn=y1 + 640, j="mm", minseg=20)
        r.wymiary([y0, y1] + [p["y"] for p in su], x0 - 820, sc, "y", odn=x0 - 640, j="mm", minseg=20)
    prz = unary_union(ob)
    for p in sorted(L.values(), key=lambda a: a["id"]):
        t = p["id"] + ("*" if p["nowy"] else "")
        r.opis([t if p["h"] >= 2790 else f"{t}  h{p['h']}"], (p["x"], p["y"]), sc, h=1.8, promien=4, w="E-OPIS" if p["g"] in "LG" or p["g"] == "LED" else "T-OPIS", gr1=False, przeszkody=prz, maxr=45)
    r.opis([f"→ {dokad}"], W.interpolate(min(W.length * .55, W.length)).coords[0], sc, h=2.2, promien=3, w="E-TRASA")
    nazwy(r, sc, pom, okno)
    y = 556
    h = 1.8
    wi = []
    for p in sorted(L.values(), key=lambda a: ("LED,L,K,G,H,T".split(",").index(a["g"]), a["id"])):
        typ = "; ".join(dict.fromkeys(KAB[c]["Typ"] for c in p["kab"].replace("+", " ").split() if c in KAB))
        op = p["opis"].split(" • ")[0]
        op = op if len(op) < 105 else op[:op.rfind(" ", 0, 100)] + "…"
        wi.append((p["id"] + ("*" if p["nowy"] else ""), f"{p['x']:.0f} / {p['y']:.0f}", f"{p['h']:.0f}", p["obw"].replace("RPral-", "").replace("— (SELV 24 V z PS24)", "24 V").replace("— (SATEL)", "SATEL") if "—" in p["obw"] or "RPral" in p["obw"] else p["obw"],
                   (p["kab"].split(" / ")[0] + (" " + typ if typ else ""))[:46], p["ster"] if len(p["ster"]) < 58 else p["ster"][:55] + "…", op))
    y = r.tabela(XT, y, [("ID", 19), ("X / Y mm", 28), ("h", 10), ("Obwód", 19), ("Kabel", 39), ("Sterowanie", 48), ("Opis", 96)], wi, h, .55, f"Punkty, {len(wi)} szt.") - 6
    if pom in ("1.09", "1.10", "1.11"):
        import sterowanie_dzienna as SD
        ST = SD.wczytaj()[0]
        kl = [n for n, q in ST["punkty"].items() if q["pom"] == pom]
        y = r.tabela(XT, y, [("Klawisz", 17), ("Krótko", 71), ("Długo", 47), ("Dwuklik", 50), ("Wejście", 74)], [(f"{w[0]}.{w[1][1:]}", *w[3:7]) for w in SD.wiersze(ST, kl)], h, .45, "Klawisze (P-331…P-333), Simon 55 kaszmir: " + "; ".join(f"{q[0]} {q[2].replace(' (zaślepka ze szczelinami)', '')}, {q[3]}" for q in SD.osprzet(ST) if q[0] in kl)) - 5
    ob = sorted({p["obw"].split()[0] for p in L.values() if p["obw"].split()[0] in OBW} | {q for p in L.values() for q in p["obw"].replace("/", " ").split() if q in OBW})
    if ob:
        y = r.tabela(XT, y, [("Obwód", 26), ("Odbiór", 96), ("Zabezpieczenie", 30), ("Ochrona RCD", 48), ("Przewód", 34), ("P kW", 25)], [(q, OBW[q]["Odbiór"].replace(" [rev2]", ""), OBW[q]["Zabezp."], OBW[q]["RCD / grupa"], OBW[q]["Kabel"], OBW[q]["P [kW]"]) for q in ob], h, .55, "Obwody, rev2 ze zmianami P-227") - 5
    uw = {"1.03": "Podłogówka (P-283): z zestawu LS02 do RPral/IO3 kabel C298-S, YKSLY 14×0,75, ok. 3 m; na DO17–22 tylko 24 V z zasilacza LS02. GN3 i GN4 wymagają IP44 i dostępu po wyjęciu kosza 4. Pralnia bez taśm LED (P-284). PS24 z wentylacją szafy. W RPral dwa łączniki RĘKA, po 1 M: hol K4 równolegle do IO1.DO02 i łazienka Ł1 równolegle do IO2.DO01, na wypadek awarii sterownika (P-235).",
          "1.06": "Komplet punktów wg rev. 8 (26.12.2026, P-240): LED pod wszystkimi półkami G01 i G02, 16 taśm, ok. 75 W, zasilacz 24 V 100 W na górnej półce G02. Zasilacz i lampy Ga3a/Ga3b załącza to samo wyjście IO2.DO03 od czujnika CZ2. Oprawy i CZ2 natynkowe pod stropem +2,80 m. Gniazda GN55 (G02) i GN56 (G01) h +1,20 nad blatem szuflad; GN56 i Ga2 na ścianie meblowej ZG-S.", "1.07": "Komplet punktów wg zatwierdzonej koncepcji rev. 6 (26.12.2026), P-211, P-229 i P-231: oprawy SM1a–SM1d natynkowe pod stropem +2,80 m, PWM3 w RPral (SM4, SM7 2700 K, SM8), TH02 ukryty od spodu płyty TV PTV (+0,60 m), TS06 dyskretny w kolorze tynku na SW15, PN2 usunięty.",
          "1.09": "GN85 na lampki świąteczne włącza scena przez przekaźnik 16 A (P-216). N5 nie zjeżdża przy otwartych drzwiach (KT08, P-331). KL24: jeden klawisz LED salonu, C416, TS08 w puszce pod klawiszem; lampy S1a, S1c, S1d w jednej linii z J4d; GN59 30 cm od rogu, za sofą, wtyczka płaska (P-333). Przed zamknięciem R-AUT wykonać cztery próby z P4-13. Arkusz uzupełnia IE-1.09 S1 o gniazda, sieć, napędy i trasy. Oprawy i sceny według S1.", "1.05": "Arkusz pokazuje komplet punktów z bazy razem z sondą podłogową TP02 i kamerą CAM03. Strefy ochronne i szczegóły opraw według IE-1.05. Adresy RPral według P-211.",
          "1.10": "GN84 na lampki świąteczne włącza scena przez przekaźnik 16 A (P-216). HA1 to główny panel domu, także domofon furtki (P-233). Pod HA1 bez klawiszy. KL10 w ramce pionowej, puszki +1100 i +1171, TS09 w dolnej puszce pod klawiszem, przewody C082 i C507; PIR04 w tej samej osi. HA1 i GN92 w osi klimatyzatora W3 (P-333). N7 nie zjeżdża przy otwartych drzwiach tarasowych (KT09), po ich otwarciu Home Assistant podnosi ją sam. Przed zamknięciem R-AUT wykonać cztery próby z P4-13 (P-332). Komplet punktów z bazy. Obwody i sceny oświetlenia oraz obliczenia światła według P4-13.", "1.11": "Komplet punktów z bazy. TH03: sonda CO₂/RH/T w skrzynce wywiewu W-1.11, dostęp po wyjęciu anemostatu; typ sondy do doboru (P-333). KL25 w panelu KB-3: ramka pionowa, puszki +1100 i +1171, głębokość 60, kable C417 i C508 w kanale panelu od strony spiżarni, min. 100 mm od korpusu piekarnika (P-331). W kuchni nie ma napędu osłony. KL26.2 długo: taras i ogród przez Home Assistant i RG/IO1; bez sieci działa KL-T na tarasie (P-332). Przed zamknięciem R-AUT wykonać cztery próby z P4-13. Temperaturę strefy dziennej mierzą TS08 i TS09, tu tylko czujnik podłogowy TP05. Obwody i sceny oświetlenia oraz obliczenia światła według P4-13.",
          "1.15": "Podłogówka (P-283): z zestawu LS01 do RG/IO2 kabel C297-S, YKSLY 14×0,75, i C297-M, po ok. 11 m; na DO17–21 tylko 24 V z zasilacza LS01. Wariant G7 zatwierdzony 26.12.2026: Fronius GEN24 12.0 Plus pionowo nad BYD HVM 13.8 (płyta 80 cm). Gniazda robocze podniesione (GN33/W12 +1200, GN33b +1250 IP54 ≥74 cm od ZG-BR). AGR na elewacji zach. za RG (QS-B2, P-217). W8 11 kW z DLB, W9 rezerwa.", "1.02": "Ruch (MW2 lub PIR02 z SATEL): w dzień K4, w nocy KN-P2. KL27 krótko: K4 zał./wył., automat wraca, gdy hol jest pusty. KL27 przytrzymany: stałe świecenie do kolejnego naciśnięcia, najwyżej 4 h. Tablet: to samo, wyłączenie czujników, godziny nocy, czas świecenia. PR2 i PR28: puszki z zaślepką i przewodem na przyszłe klawisze. Próg jasności czujników ustawić przy odbiorze. DET07 i PIR02 na SATEL, działają bez sieci domowej. Dobór ochrony potwierdza projektant elektryk."}[pom]
    if pom in DOL:
        for t, s in (("Górą", "Oświetlenie, łączniki, czujniki: z RPral przez dwa otwory w stropie pod wnęką A14 łazienki 2.03, dalej w styropianie podłogi 2.04 i holu 2.01. Ściana 2.03 / 2.04 w tulejach, ściany nośne tylko progami drzwi. Kanały wentylacji omijać z wierzchu."),
                     ("Sufit", "Sufit podwieszany GK na +2,70 m w strefie korytarza i wnęki (x 11,525…15,465; pustka 100 mm kryje podciąg Poz-0.2 spód +2,75 bez wiercenia w belce — P-232). Oprawy K4b–K4d i czujnik MW2 wpuszczany w GK, czujka PIR02 natynkowa Ø97 × 29, syrena SY03 nad sufitem za białą płytką perforowaną; K4a (węzeł wejścia +2,80) natynkowa. Okablowanie w pustce GK; łączniki 12–15,5 cm od ościeża/narożnika."),
                     ("Dołem", "Gniazda GN2 i GN60: w pralni na podkładzie pod styropianem, oś −0,28, w peszlu Ø25, pod rurami wody i ogrzewania. Potem pionowo do +0,30 i przez ścianę na wprost gniazda, wiercenie Ø25 bez bruzdy poziomej. GN2 i GN60 osobnymi kablami, puszki po obu stronach ściany przesunąć.")):
            r.pt(t, XT, y - 2.2, 2.2, gr=True)
            y = r.pakapit(s, XT + 26, y, WT - 28, 1.9) - 1.6
    for t, s in (("Trasy", "Przewody na płycie stropu w ociepleniu, wiązki 230 V i słaboprądowe rozdzielone o 120 mm, zejścia pionowo do puszek. Bez poziomych bruzd w ścianach nośnych."), ("Działanie", "Klawisze 24 V i logika lokalna boneIO działają bez Home Assistant."), ("Uwagi", uw)):
        r.pt(t, XT, y - 2.2, 2.2, gr=True)
        y = r.pakapit(s, XT + 26, y, WT - 28, 1.9) - 1.6
    if pom in ("1.09", "1.10", "1.11"):
        r.pt("Ramki od frontu 1:4, oś pozioma puszek H 1100" + ("; KL25 pionowo, H 1100 i H 1171" if pom == "1.11" else ""), XT, y - 6, 2.4, gr=True)
        y = SD.rysuj_ramki(r, XT, y - 11, 4, kl) - 3
    if y < 69:
        raise ValueError(f"IE-{pom}: kolumna wchodzi na tabelkę, y={y:.0f}")
    legenda(r, [("E-TRASA", None, "wiązka 230 V na stropie" if pom not in DOL else "oświetlenie 230 V, na stropie"), ("T-LAN", "KRESKOWA", "wiązka 24 V, LAN, SATEL"), ("O-OPRAWA", None, "oprawa"), ("O-LED", None, "wypust LED"), ("E-GNIAZDO", None, "gniazdo"), ("T-SSWIN", None, "alarm")] + ([("K-KOLIZJA", None, "otwór w stropie nad RPral")] if "RPral" in dokad else []) + ([("E-GNIAZDO", "KRESKOWA", "kabel gniazd w podłodze pralni")] if pom in DOL else []))
    return r


IS_POM, IE_POM = tuple(k for k in NAZWY if k[0] == "1"), ("1.02", "1.03", "1.05", "1.06", "1.07", "1.09", "1.10", "1.11", "1.15")


def main(a):
    from kontrola_rysunkow import sprawdz
    OUT.mkdir(parents=True, exist_ok=True)
    rodz = [q for q in a if q in ("CO", "IS", "IE")] or ["CO", "IS", "IE"]
    pom = [q for q in a if q[0].isdigit()]
    b = kontrola_tras()
    print("trasy:", len(b), "uwag", *b, sep="\n  ")
    zle = 0
    for t, f, lista in (("CO", co, NAZWY), ("IS", is_, IS_POM), ("IE", ie, IE_POM)):
        for p in lista if t in rodz else ():
            if pom and p not in pom:
                continue
            try:
                r = f(p)
            except ValueError as e:
                print("BŁĄD", e)
                zle += 1
                continue
            q = OUT / f"{t}-{p}.dxf"
            r.d.saveas(q)
            w = sprawdz(q)
            print(q.stem, "OK" if not w[0] else f"{len(w[0])}: {w[0][:4]}", flush=True)
            zle += bool(w[0])
    return zle


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
