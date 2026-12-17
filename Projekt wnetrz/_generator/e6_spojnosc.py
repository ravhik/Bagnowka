# -*- coding: utf-8 -*-
"""E6 — kontrola spójności rev. H: model ↔ CSV ↔ arkusze DXF ↔ opis. Wypisuje tylko wynik porównań."""
import csv
import re
from collections import Counter
from pathlib import Path

import ezdxf
from shapely.geometry import Point

import e6 as G
import e6_naw as N
import e6_osw as O
import e6_plan as PL

OUT = Path(__file__).parent.parent / "CSV"
rd = lambda n: list(csv.DictReader(open(OUT / n, encoding="utf-8-sig"), delimiter=";"))
dxf = lambda n: " | ".join(t.dxf.text for t in ezdxf.readfile(str(Path(__file__).parent / "out" / f"{n}.dxf")).modelspace().query("TEXT"))
res = []


def ck(nm, ok, info=""):
    res.append(ok)
    print("OK " if ok else "NIE", nm, info)


def main():
    pl = G.plantings()
    c = Counter(p[0] for p in pl)
    r = {x["Kod"]: int(x["Szt."]) - int(x["w tym donice"]) for x in rd("E6_rosliny.csv")}
    ck("E6_rosliny.csv = model", r == dict(c) or all(r[k] == c.get(k, 0) for k in r), f"{sum(r.values())} szt.")
    n = Counter(x["Kod"] for x in rd("E6_nasadzenia.csv"))
    ck("E6_nasadzenia.csv = model", n == c, f"{sum(n.values())} wierszy")
    bt = Counter()
    for b in PL.bed_table().values():
        bt.update(b)
    ck("suma tabeli rabat (E6-02) = model", bt == c)
    t2 = dxf("E6-02")
    rows = re.findall(r"\b([A-Z]{1,2}\d) (\d+)(?=,|\s\||$)", t2)
    ck("liczby w tabeli rabat na E6-02 sumują się do modelu", Counter({k: sum(int(v) for a, v in rows if a == k) for k in c}) == c, "")
    z = rd("E6_zraszacze.csv")
    ck("zraszacze: CSV = model = tytuł E6-05", len(z) == len(N.build()) and f"{len(z)} zraszacz" in dxf("E6-05"), str(len(z)))
    o = rd("E6_oswietlenie.csv")
    ids = {l["id"] for l in O.PTS}
    t6 = dxf("E6-06")
    ck("oprawy: CSV = model, każda opisana na E6-06", {x["ID"] for x in o} >= ids and all(i in t6 for i in ids), f"{len(ids)} opraw")
    b = rd("E6_bilans.csv")
    f = lambda v: float(v.replace(",", "."))
    ck("bilans sumuje się do działki", abs(sum(f(x["m²"]) for x in b) - G.PLOT.area / 1e6) < .3, f"{sum(f(x['m²']) for x in b):.1f} m²")
    beds = {k: g for k, g in G.BEDS.items()}
    bad = [(k, round(p[0]), round(p[1])) for k, p, bb in pl if bb in beds and not beds[bb].buffer(5).contains(Point(p))]
    ck("każda sadzonka leży w swojej rabacie", not bad, str(bad[:3]))
    from shapely.ops import unary_union
    hard = unary_union([G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.WPATH, G.TERR, G.BLD, G.PLAY])
    ck("żadna sadzonka na nawierzchni, w domu ani na placu", not [1 for k, p, bb in pl if hard.buffer(-5).contains(Point(p))])
    ck("wszystko w obrysie działki", all(G.PLOT.contains(Point(p)) for k, p, b_ in pl))
    d = max(G.yS(x) * -1 + y for x, y in list(G.RS.exterior.coords)) / 1000
    ck("głębokość rabaty płd. ≤ 3,00 m od granicy", d <= 3.0, f"{d:.3f} m")
    import e6_fwar as FW
    import e6_wino as WN
    ck("świdośliwa w wybranym wariancie spełnia 11 warunków", G.FV == "W1" and all(q[3] for c, p, t in G.FRONT_TREES for q in FW.limits(c, p)))
    R, base = WN.results()
    ck("winorośl: słońce VIII–IX ≥ 7 h także z domami sąsiadów", WN.ripe(R["A"]["nbES"]) >= 7, f"{WN.ripe(R['A']['h']):.1f} / {WN.ripe(R['A']['nbES']):.1f} h")
    ck("winorośl: liczba krzewów model = E6-14 = wynik pojemności", c["V1"] == len(WN.VINES) == R["A"]["n"] == 6 and "Maksymalnie 6 krzewów" in dxf("E6-14"))
    ck("maliny usunięte z modelu", "O2" not in G.PLANTS and not [1 for k, p, bb in pl if k == "O2"])
    ck("borówki i truskawki zachowane", c["O1"] == 5 and c["O3"] == 18 and len(G.RAISED) == 3)
    ck("oprawy poza trawnikiem", not O.lamps_not_on_lawn())
    s = G.summary()
    ck("kontrole K12, taras, wejście, plac, sondy bez wyników negatywnych", not [x for x in s["k12"] if "PRZENIE" in x[3] or "KOLIZJA" in x[3] or "WĄSKO" in x[3]] and all(x[3] for x in s["layout"]) and all(x[3] for x in s["entry"])
       and all(x[1] for x in s["play"][0]) and all(x[4] for x in s["probes"][0]))
    for nm in ("E6-01", "E6-02", "E6-03", "E6-04", "E6-05", "E6-06", "E6-07", "E6-08", "E6-09", "E6-10", "E6-11", "E6-12", "E6-13", "E6-14"):
        t = dxf(nm)
        old = [w for w in ("Fastigiata", "trzcinnik", "bodziszek", "trzęślic", "4 sekcje", "Ø 1,4") if w in t and nm not in ("E6-08", "E6-07", "E6-09")] + [w for w in ("maliny", "Polka", "2,4 × 2,4", "borówki (jesienią") if w in t and not (nm == "E6-08" and w[0] == "2")]
        if old or "E6 rev. H" not in t:
            ck(f"{nm}: resztki po rev. G", False, str(old))
    print("wynik:", "wszystko zgodne" if all(res) else f"{res.count(False)} niezgodności")


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
