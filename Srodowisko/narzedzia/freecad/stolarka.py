# -*- coding: utf-8 -*-
"""Uruchamiać przez freecadcmd: płyty ciągu (JSON z danych nadrzędnych) → bryły B-rep, FCStd + STEP, kontrola objętości i przenikania płyt."""
import json, os, sys
import FreeCAD as App, Part
wej, wyj = os.environ["BAG_WEJ"], os.environ["BAG_WYJ"]
D = json.load(open(wej, encoding="utf-8")); rap = []
for ciag, pl in D.items():
    doc = App.newDocument(ciag); br = []
    gr = {}
    for p in pl:
        if p.get("wielokat"):                                                   # front ze skosem: wielokąt xz wyciągnięty w y
            b = Part.Face(Part.makePolygon([App.Vector(x, p["y0"], z) for x, z in p["wielokat"]])).extrude(App.Vector(0, p["y1"] - p["y0"], 0))
            if b.Volume < 0: b.reverse()
        else:
            b = Part.makeBox(p["x1"] - p["x0"], p["y1"] - p["y0"], p["z1"] - p["z0"], App.Vector(p["x0"], p["y0"], p["z0"]))
        o = doc.addObject("Part::Feature", "P"); o.Shape = b; o.Label = f"{p['modul']} {p['nazwa']} [{p['mat']}]"
        if p["modul"] not in gr:
            gr[p["modul"]] = doc.addObject("App::DocumentObjectGroup", p["modul"].replace("-", "_")); gr[p["modul"]].Label = p["modul"]
        gr[p["modul"]].addObject(o); br.append((p, b, o))
    doc.recompute(); prz = []; obr = []
    for i, (p, a, _) in enumerate(br):
        for q, b, _ in br[i + 1:]:
            if a.BoundBox.intersect(b.BoundBox):
                v = a.common(b).Volume
                n = p["nazwa"] + " " + q["nazwa"]
                if v > 50 and ("plecy HDF" in n or "szyba drzwi" in n): obr.append([p["modul"], p["nazwa"], q["nazwa"], "nut 8 × 9" if "plecy" in n else "wręb 4 × 8"])
                elif v > 50 and p["modul"] == q["modul"] and any(x["nazwa"].startswith("front — ") for x in (p, q)) and all(x["nazwa"].startswith(("front", "panel stały")) for x in (p, q)): obr.append([p["modul"], p["nazwa"], q["nazwa"], "frez 20 × 11 w jednej płycie"])      # dno frezu i front to ta sama płyta
                elif v > 50: prz.append([p["modul"], p["nazwa"], q["modul"], q["nazwa"], round(v / 1000, 1)])
    f = os.path.join(wyj, f"{ciag}.FCStd"); doc.saveAs(f)
    Part.export([o for _, _, o in br], os.path.join(wyj, f"{ciag}.step"))
    r = Part.Shape(); r.read(os.path.join(wyj, f"{ciag}.step"))
    rap.append(dict(ciag=ciag, plyt=len(br), objetosc_dm3=round(sum(b.Volume for _, b, _ in br) / 1e6, 3), step_bryl=len(r.Solids), step_objetosc_dm3=round(sum(s.Volume for s in r.Solids) / 1e6, 3), przenikanie=prz, obrobka=obr))
    App.closeDocument(doc.Name)
json.dump(dict(freecad=".".join(App.Version()[:3]), ciagi=rap), open(os.path.join(wyj, "freecad_kontrola.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("FREECAD", App.Version()[:3], [(r["ciag"], r["plyt"], r["step_bryl"], len(r["przenikanie"])) for r in rap])
