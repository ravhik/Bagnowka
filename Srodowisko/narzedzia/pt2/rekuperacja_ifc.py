# -*- coding: utf-8 -*-
"""Rekuperacja w obu modelach IFC (P-324…P-330): kanały Flat 51 w podłodze poddasza, przejścia przez strop i komplet zaworów domu.
Dane: trasy_parter.yaml, wentylacja_ac.yaml, strych_techniczny.yaml, pokoj.yaml poddasza. Kanały okrągłe, tłumiki i rozdzielacze ma już budynek.yaml."""
from pathlib import Path

import yaml
from shapely.geometry import LineString, box

from bagnowka.ksztalt import pudlo, rura, walec, wyciag

ROOT = Path(__file__).resolve().parents[3]
INST = ROOT / "01_Baza_Domu/instalacje"
Y = lambda p: yaml.safe_load(Path(p).read_text("utf8"))
# Strumienie poddasza, m³/h; suma pilnowana przez bilans_domu w wentylacja_ac.yaml
Q_POD = {"N-2.02": 40, "N-2.03S": 25, "N-2.04": 40, "N-2.05": 40, "N-2.06": 60, "W-2.03": 75, "W-2.03S": 30, "W-2.07": 30}
STROP, GORA, SZER, H = 2800, 3000, 138, 51      # spód i wierzch stropu; kanał Flat 51 na płasko


def kanaly():
    """{id: (zawór, nr kanału, oś, rozdzielacz)}"""
    S = Y(INST / "strych_techniczny.yaml")["skrzynki"]
    skad = {z: k for k, v in S.items() if v["uklad"] == "flat51" for z in v["obsluguje"]}
    return {f"FL-{k}.{i}": (k, i, LineString(p), skad[k]) for k, v in Y(INST / "trasy_parter.yaml")["kanaly"].items() for i, p in enumerate(v, 1)}


def zawory():
    """Zawory całego domu: {id: (x, y, z sufitu, m³/h, pomieszczenie)}"""
    out = {k: (*v["xy"], v.get("h", STROP), v["q"], k[2:6]) for k, v in Y(INST / "wentylacja_ac.yaml")["wentylacja"].items()}
    T = Y(INST / "strych_techniczny.yaml")
    for p in sorted((ROOT / "02_Kondygnacje/02_Poddasze").glob("2.0*/pokoj.yaml")):
        for k, xy in (Y(p).get("wentylacja") or {}).items():
            konce = [r[-1] for r in T["rury90"].get(k, [])] or [T["kanaly"]["ETA-P"]["pkt"][-1]]
            out[k] = (*xy, 3230 + min(q[2] for q in konce), Q_POD[k], k[2:6])
    x, y, h = T["rury90"]["N-2.03S"][0][-1]
    out["N-2.03S"] = (x, y, 3230 + h, Q_POD["N-2.03S"], "2.03")
    B = Y(INST / "wentylacja_ac.yaml")["bilans_domu"]
    for lit, s in (("N", "nawiew"), ("W", "wywiew")):
        assert sum(v[3] for k, v in out.items() if k[0] == lit) == B[s]["razem"], s
    return out


def dodaj(f):
    """Dopisuje kanały płaskie i brakujące zawory do modelu IfcBudynek; zwraca elementy do systemu wentylacji."""
    ma, out = {e.Tag for e in f.f.by_type("IfcElement") if e.Tag}, []
    S = {k: v["box"] for k, v in Y(INST / "strych_techniczny.yaml")["skrzynki"].items()}
    TR, W = Y(INST / "trasy_parter.yaml"), Y(INST / "wentylacja_ac.yaml")["wentylacja"]
    for t, (k, i, g, r) in kanaly().items():
        pas, z, cz = g.buffer(SZER / 2, cap_style=2, join_style=2), 3230 + S[r][2], []
        if z > GORA:                                  # M04 leży wyżej: przy nim kanał idzie w górze, potem schodzi na strop
            b = S[r]
            przy, sch = (box(b[0] - q, b[1] - q, b[3] + q, b[4] + q) for q in (150, 210))
            cz += [wyciag(a, z, z + H, "SZARY", nazwa=t) for a in cale(pas.intersection(przy))]
            cz += [wyciag(a, GORA, z + H, "SZARY", nazwa=t) for a in cale(pas.intersection(sch.difference(przy)))]
            pas = pas.difference(sch)
        cz += [wyciag(a, GORA, GORA + H, "SZARY", nazwa=t) for a in cale(pas)]
        x, y = W[k].get("strop", W[k]["xy"])
        if i == 1:
            cz.append(walec(x, y, STROP if k not in TR["pod_stropem"] else W[k]["h"], GORA + H, 62, "SZARY", nazwa=t))
        out.append(f.element("IfcDuctSegment", "RIGIDSEGMENT", t, f"{k}: kanał płaski {i} z {W[k]['rury']}, od rozdzielacza {r}", f.rep(cz), pom=k[2:6],
                             dane=dict(Zrodlo="P-325, trasy_parter.yaml", Przekroj="138 × 51", Strumien_m3h=float(W[k]["q"] / W[k]["rury"]), Dlugosc_osi_m=round(g.length / 1000, 2), Rewizja="PT03"), kontener=f.kon["1"]))
    for k, v in Y(INST / "strych_techniczny.yaml")["skrzynki"].items():
        if "przejscie" in v:
            q = v["przejscie"]
            cz = [pudlo(q[0], q[3], q[1], q[4], 3230 + q[2], 3230 + q[5], "SZARY", nazwa=k)]
            if "doplyw" in v:
                d = v["doplyw"]
                cz += [wyciag(a, 3230 + d["h"][0], 3230 + d["h"][1], "SZARY", nazwa=k) for a in cale(LineString(d["os"]).buffer(d["szer"] / 2, cap_style=2, join_style=2))]
            out.append(f.element("IfcDuctFitting", "TRANSITION", "PRZ-" + k, f"Kształtka i dopływ do rozdzielacza {k}, na wymiar", f.rep(cz), pom="2.07", dane=dict(Zrodlo="P-326, strych_techniczny.yaml", Rewizja="PT03"), kontener=f.kon["1"]))
    for k, v in TR["pod_stropem"].items():
        out.append(f.element("IfcDuctSegment", "RIGIDSEGMENT", "RU-" + k, f"{k}: rura Ø100 pod sufitem spiżarni", f.rep([rura([(*q, W[k]["h"]) for q in v], 50, "SZARY", n=20, nazwa=k)]), pom="1.13",
                                 dane=dict(Zrodlo="P-325", Rewizja="PT03"), kontener=f.kon["0"]))
    for k, (x, y, z, q, pom) in zawory().items():
        if k not in ma:
            out.append(f.element("IfcAirTerminal", "DIFFUSER", k, f"{'nawiew' if k[0] == 'N' else 'wywiew'} {q} m³/h", f.rep([walec(x, y, z - 30, z, 82, "BIEL", nazwa=k)]), pom=pom,
                                 dane=dict(Zrodlo="wentylacja_ac.yaml, pokoj.yaml", Strumien_m3h=int(q), Rewizja="PT03")))
    return out


def cale(g):
    return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 100]


if __name__ == "__main__":
    print(len(kanaly()), "kanałów;", len(zawory()), "zaworów")
    for k, v in zawory().items():
        print(k, v)
