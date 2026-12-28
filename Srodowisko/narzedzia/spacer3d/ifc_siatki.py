# -*- coding: utf-8 -*-
"""IFC → siatki trójkątów w pliku podręcznym _build/spacer3d/<nazwa>.pkl (1–2 min na plik; liczy tylko, gdy IFC jest nowszy)."""
import multiprocessing
import pickle
import sys

import ifcopenshell
import ifcopenshell.geom
import ifcopenshell.util.element as ue
import numpy as np

from wspolne import OUT, ROOT

IFC = ROOT / "03_Projekt_Techniczny_Domu/05_Koordynacja_BIM_CAD/IFC"


def licz(nazwa):
    src, cel = IFC / f"{nazwa}.ifc", OUT / f"{nazwa}.pkl"
    if cel.exists() and cel.stat().st_mtime > src.stat().st_mtime:
        return pickle.loads(cel.read_bytes())
    f = ifcopenshell.open(str(src))
    st = ifcopenshell.geom.settings()
    st.set("use-world-coords", True)
    it, R = ifcopenshell.geom.iterator(st, f, max(1, multiprocessing.cpu_count() // 2), exclude=["IfcOpeningElement", "IfcSpace"]), []
    ok = it.initialize()
    while ok:
        s = it.get()
        g, e = s.geometry, f.by_guid(s.guid)
        c = ue.get_container(e)
        R.append(dict(cls=e.is_a(), name=e.Name, cont=c.Name if c else None, v=np.array(g.verts).reshape(-1, 3), f=np.array(g.faces).reshape(-1, 3), mi=np.array(g.material_ids),
                      mats=[(m.name, tuple(m.diffuse.components) if hasattr(m.diffuse, "components") else tuple(m.diffuse), m.transparency) for m in g.materials]))
        ok = it.next()
    sp = []
    for s in f.by_type("IfcSpace"):
        g = ifcopenshell.geom.create_shape(st, s).geometry
        sp.append((s.Name, s.LongName, np.array(g.verts).reshape(-1, 3), np.array(g.faces).reshape(-1, 3)))
    cel.write_bytes(pickle.dumps((R, sp)))
    return R, sp


if __name__ == "__main__":
    print(len(licz(sys.argv[1])[0]))
