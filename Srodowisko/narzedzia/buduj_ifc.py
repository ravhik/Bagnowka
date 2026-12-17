# -*- coding: utf-8 -*-
"""Buduje IFC strefy z danych nadrzędnych, sprawdza schemat (ifcopenshell.validate z regułami EXPRESS) i wymagania IDS. Kod 1 przy błędach."""
import logging, sys, time, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ifcopenshell, ifcopenshell.validate
from bagnowka import ifc as I, sciezki as S
from bagnowka.model import Model
if __name__ == "__main__":
    S.katalogi(); t = time.time(); m = Model(); p = S.WYJ["ifc"] / "Bagnowka_strefa_dzienna_P0.ifc"
    I.Ifc(m).zapisz(p); print(f"{p.name}: {p.stat().st_size / 1e6:.1f} MB, {time.time() - t:.1f} s")
    f = ifcopenshell.open(str(p)); log = ifcopenshell.validate.json_logger(); ifcopenshell.validate.validate(f, log, express_rules=True)
    bl = [x for x in log.statements]; print("walidacja schematu i reguł EXPRESS:", len(bl), "błędów")
    for x in bl[:12]: print("  ", str(x.get("message", x))[:260].replace("\n", " "))
    q = S.SZABL / "bagnowka.ids"; spec = I.ids(q)
    from ifctester import ids as T
    s = T.open(str(q)); s.validate(f)
    zle = 0
    for x in s.specifications:
        n = len(x.applicable_entities); ok = x.status; zle += not ok
        print(f"  IDS {'OK ' if ok else 'BŁĄD'} {x.name}: {n} elementów")
    import collections
    li = collections.Counter(e.is_a() for e in f.by_type("IfcElement")); print(dict(li)); print("typy:", len(f.by_type("IfcTypeProduct")), "systemy:", len(f.by_type("IfcDistributionSystem")), "pomieszczenia:", len(f.by_type("IfcSpace")))
    (S.WYJ["qa"] / "ifc_walidacja.json").write_text(json.dumps(dict(plik=p.name, bledy_schematu=len(bl), komunikaty=[str(x.get("message", x))[:400] for x in bl[:50]], ids={x.name: bool(x.status) for x in s.specifications}, elementy=dict(li)), ensure_ascii=False, indent=1), encoding="utf-8")
    sys.exit(1 if bl or zle else 0)
