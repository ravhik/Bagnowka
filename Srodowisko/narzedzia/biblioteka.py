# -*- coding: utf-8 -*-
"""Buduje pliki biblioteki z katalogu i kształtów: biblioteka/obiekty/<kategoria>/<id>/{meta.json, rzut.dxf, widok.dxf, model.glb} + katalog.csv.
Reprezentacje 2D i 3D powstają z jednego opisu (bagnowka/obiekty.py), więc mają te same wymiary."""
import csv, json, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ezdxf, numpy as np, trimesh, yaml
from shapely.geometry import box
from bagnowka import obiekty, sciezki as S
W = {"uzyt": ("STREFA-UZYTKOWA", 3), "serw": ("STREFA-SERWISOWA", 30)}
def dxf(o, os, k, plik):
    d = ezdxf.new("R2018"); d.header["$INSUNITS"] = 4; m = d.modelspace()
    for n, c in (("OBRYS", 7), ("SZCZEGOL", 8), ("STREFA-UZYTKOWA", 3), ("STREFA-SERWISOWA", 30), ("PUNKT-WSTAWIENIA", 1)): d.layers.add(n, color=c)
    for ln, pole, mat, nz in o.widok(os, min_pole=40):
        for q in ln: m.add_lwpolyline(list(q.coords), dxfattribs={"layer": "SZCZEGOL"})
    ob = o.obrys(os)
    for g in getattr(ob, "geoms", [ob]): m.add_lwpolyline(list(g.exterior.coords), close=True, dxfattribs={"layer": "OBRYS", "lineweight": 35})
    for r, (w, _) in W.items():
        for b in k.get(r, []):
            a = (b[0], b[1], b[3], b[4]) if os == "z" else (b[0], b[2], b[3], b[5]); m.add_lwpolyline([(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])], close=True, dxfattribs={"layer": w})
    m.add_point((0, 0), dxfattribs={"layer": "PUNKT-WSTAWIENIA"}); d.saveas(plik)
def main():
    kat = yaml.safe_load((S.BIBL / "katalog.yaml").read_text(encoding="utf-8")); mat = yaml.safe_load((S.DANE / "materialy.yaml").read_text(encoding="utf-8")); wi = []
    for i, k in kat.items():
        p = S.BIBL / "obiekty" / k["kat"] / i; p.mkdir(parents=True, exist_ok=True); o = obiekty.zbuduj(i)
        dxf(o, "z", k, p / "rzut.dxf"); dxf(o, "y", k, p / "widok.dxf"); sc = trimesh.Scene()
        gr = {}
        for c in o.czesci:
            if not getattr(c, "symbol", False): gr.setdefault(c.mat, []).append(c)
        for n, cz in gr.items():
            V, F, q = [], [], 0
            for c in cz: V.append(c.V); F.append(c.F + q); q += len(c.V)
            V = np.concatenate(V) / 1000; V = V[:, (0, 2, 1)] * [1, 1, -1]                              # GLB: metry, oś Y w górę
            d = mat[n]; t = trimesh.Trimesh(V, np.concatenate(F), process=False)
            t.visual = trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=n, baseColorFactor=[*d["rgb"], 90 if d.get("szklo") else 255], metallicFactor=float(d.get("met", 0)), roughnessFactor=float(d.get("szorst", .5)), alphaMode="BLEND" if d.get("szklo") else "OPAQUE"))
            sc.add_geometry(t, node_name=n, geom_name=n)
        sc.export(p / "model.glb"); lo, hi = o.bbox()
        (p / "meta.json").write_text(json.dumps(dict(id=i, **k, gabaryt_bryly=[round(float(v), 1) for v in hi - lo], trojkaty=int(sum(len(c.F) for c in o.czesci)), pliki=["rzut.dxf", "widok.dxf", "model.glb"]), ensure_ascii=False, indent=1), encoding="utf-8")
        wi.append([i, k["kat"], k["nazwa"], k["producent"], k["model"], *k["wym"], k["wer"], "; ".join(k["zrodlo"]), k["mont"], len(k["uzyt"]), len(k["serw"]), "/".join(str(x) for x in k["ifc"])])
    with open(S.BIBL / "katalog.csv", "w", newline="", encoding="utf-8-sig") as f: csv.writer(f, delimiter=";").writerows([["ID", "Kategoria", "Nazwa", "Producent", "Model", "Szer.", "Gł.", "Wys.", "Weryfikacja wymiarów", "Źródło", "Montaż", "Strefy użytkowe", "Strefy serwisowe", "Klasa IFC"]] + wi)
    print(len(wi), "obiektów;", sum(f.stat().st_size for f in (S.BIBL / "obiekty").rglob("*.*")) // 1000, "kB")
if __name__ == "__main__": main()
