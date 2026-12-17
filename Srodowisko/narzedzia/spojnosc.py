# -*- coding: utf-8 -*-
"""Kontrola zgodności reprezentacji: dane nadrzędne ↔ IFC (odczyt niezależny) ↔ Bonsai ↔ DXF ↔ scena renderów ↔ zestawienia. Kod 1 przy rozbieżności."""
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ezdxf
import ifcopenshell
import ifcopenshell.geom
import numpy as np

from bagnowka import sciezki as S
from bagnowka.ifc import LED_W, bez_led
from bagnowka.model import Model

TOL = 2.0


def main(war="W1"):
    m, wy = Model(wariant=war), []
    el = {e.id: e for e in m.elementy if e.id != "SCIANY"}
    bb = {}
    for i, e in el.items():
        cz = [c for c in e.czesci if not getattr(c, "symbol", False)]
        lo, hi = np.min([c.bbox()[0] for c in cz], 0), np.max([c.bbox()[1] for c in cz], 0)
        bb[i] = (lo, hi)

    bb2 = {i: b if i not in LED_W else (np.min([c.bbox()[0] for c in bez_led(i, el[i].czesci)], 0), np.max([c.bbox()[1] for c in bez_led(i, el[i].czesci)], 0)) for i, b in bb.items()}

    ZAST = {"STROP": "STROP-0", "PLYTA-GRUNT": "P1-WARSTWY"}                  # w modelu budynku strop i podłoga na gruncie obejmują cały dom
    bb2 = {i: b for i, b in bb2.items() if i not in ZAST}

    def por(nazwa, inne, miano, bb=bb):
        brak = [i for i in bb if i not in inne]
        zle = [(i, max(np.abs(bb[i][0] - inne[i][0]).max(), np.abs(bb[i][1] - inne[i][1]).max())) for i in bb if i in inne]
        naj = max((z for _, z in zle), default=0)
        zle = [(i, z) for i, z in zle if z > TOL]
        wy.append([nazwa, f"{len(bb) - len(brak)}/{len(bb)} {miano}", f"największa odchyłka {naj:.2f} mm", f"braki: {brak[:6]}" if brak else "", f"niezgodne: {zle[:6]}" if zle else "", "OK" if not brak and not zle else "BŁĄD"])
    # IFC — niezależny odczyt geometrii silnikiem IfcOpenShell
    f = ifcopenshell.open(str(S.WYJ["ifc"] / S.IFC[war]))
    st = ifcopenshell.geom.settings()
    st.set("use-world-coords", True)
    ifc = {}
    for e in f.by_type("IfcElement"):
        if e.is_a("IfcOpeningElement") or e.is_a("IfcWall") or not e.Tag:
            continue
        if not e.Representation or e.Tag not in el:                              # elementy zbiorcze i elementy budynku spoza strefy sprawdza kontrola_bim.py
            continue
        g = ifcopenshell.geom.create_shape(st, e).geometry
        V = np.array(g.verts).reshape(-1, 3) * 1000
        ifc[e.Tag] = (V.min(0), V.max(0))
    por("IFC ↔ dane", ifc, "elementów", bb2)
    wsz = [x["id"] for g in ("punkty", "oprawy", "led", "napedy", "wentylacja", "wodkan") for x in m.inst[g]]
    tagi = {e.Tag for e in f.by_type("IfcElement") if e.Tag and e.Representation}
    br = [i for i in wsz + list(ZAST.values()) if i not in tagi]
    wy.append(["IFC ↔ instalacje.yaml (komplet)", f"{len(wsz) - len(br)}/{len(wsz)} obiektów", "każdy punkt, oprawa, LED, napęd, nawiewnik i podejście", f"braki: {br}" if br else "", "", "OK" if not br else "BŁĄD"])
    # Bonsai
    p = S.WYJ["rob"] / "bonsai.json"
    if p.exists() and war == "W1":
        b = json.loads(p.read_text(encoding="utf-8"))["obiekty"]
        por("Bonsai (Blender) ↔ dane", {k: (np.array(v["min"]), np.array(v["max"])) for k, v in b.items()}, "elementów", bb2)
    # scena renderów
    inf = json.loads((S.WYJ["rob"] / f"scena_{war}.json").read_text(encoding="utf-8"))
    V = np.load(S.WYJ["rob"] / f"scena_{war}.npz")["V"]
    sc = {}
    for c in inf["czesci"]:
        v = V[c["v"][0]:c["v"][1]]
        a = sc.get(c["el"])
        sc[c["el"]] = (v.min(0), v.max(0)) if a is None else (np.minimum(a[0], v.min(0)), np.maximum(a[1], v.max(0)))
    por("scena wizualizacji ↔ dane", sc, "elementów")
    # DXF: wstawienia bloków na rzutach technicznych P2-02 (W1) i P2-03 (W2); opisy punktów na P2-14
    ark = {"W1": "P2-02", "W2": "P2-03"}[war]
    K = [e for e in m.elementy if e.grupa == "wyposazenie" and e.typ and e.pom in ("1.11", "1.13") and not e.typ.startswith("DEK-")]
    d = ezdxf.readfile(S.WYJ["dxf"] / f"{ark}.dxf").modelspace()
    ins = {}
    for b in d.query("INSERT"):
        ins.setdefault(b.dxf.name, []).append((b.dxf.insert.x, b.dxf.insert.y, b.dxf.rotation % 360))
    n, zle = 0, []
    for e in K:
        k = next((q for q in ins if q == f"B_{e.typ}" or q.startswith(f"B_{e.typ}_")), None)
        if k is None:
            continue
        n += 1
        if not any(math.dist(q[:2], e.xyz[:2]) < .5 and abs((q[2] - e.rot + 180) % 360 - 180) < .1 for q in ins[k]):
            zle.append(e.id)
    wy.append([f"DXF {ark} (bloki) ↔ dane", f"{n} wstawień", "położenie ≤ 0,5 mm, obrót ≤ 0,1°", "", f"niezgodne: {zle}" if zle else "", "OK" if not zle and n >= 10 else "BŁĄD"])
    from bagnowka.arkusze_kuchnia2 import w_zakresie, wiersze_podlaczen
    wp = wiersze_podlaczen(m)
    if war == "W1":
        dx = ezdxf.readfile(S.WYJ["dxf"] / "P2-14.dxf")
        tx = " ".join(t.dxf.text for t in dx.modelspace().query("TEXT")) + " " + " ".join(t.dxf.text for q in dx.layouts if q.name != "Model" for t in q.query("TEXT"))
        wyb = [p["id"] for p in m.inst["punkty"] if w_zakresie(p) and p.get("mont") != "sufit"]
        br = [i for i in wyb if i not in tx]
        wy.append(["DXF P2-14 (opisy punktów) ↔ dane", f"{len(wyb)} punktów", "każdy punkt opisany", f"braki: {br}" if br else "", "", "OK" if not br else "BŁĄD"])
    # zestawienia
    kon = "" if war == "W1" else f"_{war}"
    for pl, kol_, ocz in ((f"podlaczenia_kuchnia{kon}.csv", "ID", {w["id"] for w in wp}), (f"wyposazenie{kon}.csv", "ID", {w["id"] for w in m.wy if w["pom"] in ("1.11", "1.13", "1.10") and not w["id"].startswith(("J-", "S-"))}), (f"zmiany_el_punkty{kon}.csv", "ID", {w["id"] for w in wp} | {"PN4"})):
        q = S.WYJ["csv"] / pl
        if q.exists():
            with open(q, encoding="utf-8-sig") as h:
                jest = {r[kol_] for r in csv.DictReader(h, delimiter=";")}
            wy.append([f"{pl} ↔ dane", f"{len(jest)} pozycji", "", "", str(sorted(jest ^ ocz)[:8]) if jest != ocz else "", "OK" if jest == ocz else "BŁĄD"])
    with open(S.WYJ["qa"] / f"spojnosc_{war}.csv", "w", newline="", encoding="utf-8-sig") as h:
        csv.writer(h, delimiter=";").writerows([["Porównanie", "Zakres", "Kryterium / wynik", "Braki", "Niezgodności", "Wynik"]] + wy)
    for w in wy:
        print(f"{w[-1]:<5} {war} {w[0]:<36} {w[1]:<22} {w[2]} {w[3]} {w[4]}")
    return 1 if any(w[-1] != "OK" for w in wy) else 0


if __name__ == "__main__":
    sys.exit(max([main(w) for w in ("W1", "W2")]))
