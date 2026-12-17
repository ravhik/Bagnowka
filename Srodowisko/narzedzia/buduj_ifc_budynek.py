# -*- coding: utf-8 -*-
"""Buduje IFC4 całego budynku, sprawdza schemat i reguły EXPRESS, wymagania IDS, zapisuje zestawienie elementów. Kod 1 przy błędach."""
import collections, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import ifcopenshell, ifcopenshell.validate
from bagnowka import ifc as I, ifc_budynek as IB, sciezki as S
from bagnowka.model import Model
def buduj(war):
    t = time.time(); m = Model(wariant=war); p = S.WYJ["ifc"] / S.IFC[war]
    IB.IfcBudynek(m).zapisz(p); print(f"{p.name}: {p.stat().st_size / 1e6:.1f} MB, {time.time() - t:.0f} s", flush=True)
    f = ifcopenshell.open(str(p)); log = ifcopenshell.validate.json_logger(); ifcopenshell.validate.validate(f, log, express_rules=True)
    bl = list(log.statements); print("walidacja schematu i reguł EXPRESS:", len(bl), "błędów")
    for x in bl[:15]: print("  ", str(x.get("message", x))[:300].replace("\n", " "))
    q = S.SZABL / "bagnowka.ids"; I.ids(q)
    from ifctester import ids as T
    s = T.open(str(q)); s.validate(f); zle = 0
    for x in s.specifications:
        zle += not x.status; print(f"  IDS {'OK ' if x.status else 'BŁĄD'} {x.name}: {len(x.applicable_entities)} elementów")
        if not x.status:
            for r in x.requirements:
                for k in list(r.failures)[:4]: print("       ", str(k)[:200])
    li = collections.Counter(e.is_a() for e in f.by_type("IfcElement")); print(dict(li))
    kon = {k.Name: sum(len(r.RelatedElements) for r in k.ContainsElements) + sum(len(r2.RelatedElements) for r in k.IsDecomposedBy for sp in r.RelatedObjects for r2 in getattr(sp, "ContainsElements", ())) for k in f.by_type("IfcBuildingStorey")}; print(kon)
    (S.WYJ["qa"] / f"ifc_walidacja_{war}.json").write_text(json.dumps(dict(plik=p.name, bledy_schematu=len(bl), komunikaty=[str(x.get("message", x))[:400] for x in bl[:50]], ids={x.name: bool(x.status) for x in s.specifications}, elementy=dict(li), kondygnacje=kon,
        pomieszczenia=len(f.by_type("IfcSpace")), systemy=len(f.by_type("IfcDistributionSystem")), typy=len(f.by_type("IfcTypeProduct"))), ensure_ascii=False, indent=1), encoding="utf-8")
    return bool(bl or zle)


if __name__ == "__main__":
    S.katalogi()
    sys.exit(1 if any([buduj(w) for w in ("W1", "W2")]) else 0)
