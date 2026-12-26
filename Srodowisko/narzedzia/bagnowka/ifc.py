# -*- coding: utf-8 -*-
"""Model IFC4 strefy z danych nadrzędnych (IfcOpenShell): ściany warstwowe z otworami, okna i drzwi, stropy, schody, pomieszczenia z powierzchniami,
wyposażenie i osprzęt jako typy z geometrią wspólną (IfcRepresentationMap), obwody elektryczne jako systemy, dane projektowe w zestawie właściwości BAG_Dane."""
import math
import uuid

import ifcopenshell
import ifcopenshell.api
import ifcopenshell.guid
import numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

from . import obiekty
from .cad import _wiel
from .ksztalt import pudlo

NS = uuid.UUID("6f1d3b52-5a0e-4d4b-9a55-ba6a0f0ca001")


LED_W = {"SCHODY": "J2", "KW-1": "Ku5", "KK-1": "Ku6", "KK-2": "Ku6", "K-O6": "J3", "K-O5": "S3", "KA-COK": "Ku3", "KC-COK": "Ku3", "S-ZABTV": "S4"}     # profile LED narysowane w elemencie → osobne oprawy w IFC


def bez_led(id, czesci):
    """Części elementu bez profili LED, które w IFC są osobnymi oprawami."""
    return [c for c in czesci if not (id in LED_W and c.mat == "LED")]


def guid(*k):
    """Stały GUID z identyfikatora danych — kolejne wydania IFC zachowują tożsamość elementów."""
    return ifcopenshell.guid.compress(uuid.uuid5(NS, "|".join(map(str, k))).hex)


class Ifc:
    def __init__(self, m):
        self.m = m
        run = ifcopenshell.api.run
        self.run = run
        f = self.f = run("project.create_file", version="IFC4")
        p = m.pr["projekt"]
        self.proj = run("root.create_entity", f, ifc_class="IfcProject", name=p["nazwa"])
        self.proj.GlobalId = guid("projekt")
        self.proj.Phase = f"{p['faza']} rew. {p['rewizja']}"
        mm = run("unit.add_si_unit", f, unit_type="LENGTHUNIT", prefix="MILLI")
        run("unit.assign_unit", f, units=[mm, run("unit.add_si_unit", f, unit_type="AREAUNIT"), run("unit.add_si_unit", f, unit_type="VOLUMEUNIT"), run("unit.add_si_unit", f, unit_type="POWERUNIT")])
        c3 = run("context.add_context", f, context_type="Model")
        self.body = run("context.add_context", f, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=c3)
        self.st = {}
        self.site, self.bud, self.kond = (run("root.create_entity", f, ifc_class=c, name=n) for c, n in (("IfcSite", "Działka 21/27"), ("IfcBuilding", p["nazwa"]), ("IfcBuildingStorey", "Parter")))
        for e, n in ((self.site, "site"), (self.bud, "budynek"), (self.kond, "parter")):
            e.GlobalId = guid(n)
            self.miejsce(e, (0, 0, 0), 0)
        self.kond.Elevation = 0.0
        run("aggregate.assign_object", f, products=[self.site], relating_object=self.proj)
        run("aggregate.assign_object", f, products=[self.bud], relating_object=self.site)
        run("aggregate.assign_object", f, products=[self.kond], relating_object=self.bud)
        self.mat, self.typy, self.prod = {}, {}, {}
        self.przestrzenie()
        self.sciany()
        self.reszta()
        self.led_i_napedy()
        self.systemy()

    # ------------------------------------------------------------ pomocnicze
    def miejsce(self, e, xyz, rot):
        a = math.radians(rot)
        M = np.eye(4)
        M[:2, :2] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
        M[:3, 3] = xyz
        self.run("geometry.edit_object_placement", self.f, product=e, matrix=M, is_si=False)

    def styl(self, kod):
        if kod not in self.st:
            d = self.m.mat[kod]
            s = self.run("style.add_style", self.f, name=kod)
            r, g, b = (v / 255 for v in d["rgb"])
            self.run("style.add_surface_style", self.f, style=s, ifc_class="IfcSurfaceStyleShading",
                     attributes={"SurfaceColour": {"Name": d["nazwa"][:60], "Red": r, "Green": g, "Blue": b}, "Transparency": .7 if d.get("szklo") else 0.0})
            self.st[kod] = s
        return self.st[kod]

    def material(self, kod):
        if kod not in self.mat:
            self.mat[kod] = self.run("material.add_material", self.f, name=f"{kod} — {self.m.mat[kod]['nazwa']}")
        return self.mat[kod]

    def siatki(self, czesci):
        """Reprezentacja: jedna siatka (IfcTriangulatedFaceSet) na materiał."""
        f, gr = self.f, {}
        for c in czesci:
            if not getattr(c, "symbol", False):
                gr.setdefault(c.mat, []).append(c)
        it = []
        for k, cz in gr.items():
            V, F, n = [], [], 0
            for c in cz:
                V.append(c.V)
                F.append(c.F + n + 1)
                n += len(c.V)
            V, F = np.round(np.concatenate(V), 1), np.concatenate(F)
            s = f.createIfcTriangulatedFaceSet(f.createIfcCartesianPointList3D(V.tolist()), None, all(q.mat not in ("T1", "LISC", "ZIOLA") for q in cz), F.tolist(), None)
            f.createIfcStyledItem(s, [self.styl(k)], None)
            it.append(s)
        return f.createIfcShapeRepresentation(self.body, "Body", "Tessellation", it)

    def wyciag(self, poly, z0, z1, kod=None):
        f, it = self.f, []
        for g in _wiel(poly):
            pl = lambda r: f.createIfcPolyline([f.createIfcCartesianPoint((float(x), float(y))) for x, y in r.coords])
            prof = f.createIfcArbitraryProfileDefWithVoids("AREA", None, pl(g.exterior), [pl(r) for r in g.interiors]) if g.interiors else f.createIfcArbitraryClosedProfileDef("AREA", None, pl(g.exterior))
            ax = f.createIfcAxis2Placement3D(f.createIfcCartesianPoint((0.0, 0.0, float(z0))), None, None)
            s = f.createIfcExtrudedAreaSolid(prof, ax, f.createIfcDirection((0.0, 0.0, 1.0)), float(z1 - z0))
            if kod:
                f.createIfcStyledItem(s, [self.styl(kod)], None)
            it.append(s)
        return f.createIfcShapeRepresentation(self.body, "Body", "SweptSolid", it)

    def element(self, cls, pre, id, nazwa, rep=None, xyz=(0, 0, 0), rot=0, pom=None, dane=None, typ=None, kontener=None):
        e = self.run("root.create_entity", self.f, ifc_class=cls, name=f"{id} {nazwa}"[:250])
        e.GlobalId = guid("el", id)
        if pre and hasattr(e, "PredefinedType"):
            try:
                e.PredefinedType = pre
            except Exception:
                e.PredefinedType = "USERDEFINED"
                e.ObjectType = pre
        if pre == "USERDEFINED" and hasattr(e, "ObjectType") and not e.ObjectType:
            e.ObjectType = nazwa[:60]
        if hasattr(e, "Tag"):
            e.Tag = id
        self.miejsce(e, xyz, rot)
        if rep is not None:
            self.run("geometry.assign_representation", self.f, product=e, representation=rep)
        sp = self.sp.get(pom)
        if kontener is not False:
            self.run("spatial.assign_container", self.f, products=[e], relating_structure=kontener if kontener is not None else sp if sp is not None else self.kond)
        d = {"Id": id, "Pomieszczenie": pom or "", "Rewizja": self.m.pr["projekt"]["rewizja"], **{k: v for k, v in (dane or {}).items() if v not in (None, "")}}
        ps = self.run("pset.add_pset", self.f, product=e, name="BAG_Dane")
        self.run("pset.edit_pset", self.f, pset=ps, properties={k: (float(v) if isinstance(v, float) else int(v) if isinstance(v, int) else str(v)) for k, v in d.items()})
        if typ is not None:
            self.run("type.assign_type", self.f, related_objects=[e], relating_type=typ, should_map_representations=False)
        self.prod[id] = e
        return e

    # ------------------------------------------------------------ zawartość
    def przestrzenie(self):
        self.sp = {}
        for k, p in self.m.pom.items():
            d = self.m.ar["pomieszczenia"][k]
            s = self.run("root.create_entity", self.f, ifc_class="IfcSpace", name=k)
            s.GlobalId, s.LongName, s.PredefinedType = guid("pom", k), d["nazwa"], "INTERNAL"
            self.miejsce(s, (0, 0, 0), 0)
            self.run("geometry.assign_representation", self.f, product=s, representation=self.wyciag(p, 0, d["wys"]))
            self.run("aggregate.assign_object", self.f, products=[s], relating_object=self.kond)
            q = self.run("pset.add_qto", self.f, product=s, name="Qto_SpaceBaseQuantities")
            self.run("pset.edit_qto", self.f, qto=q, properties={"NetFloorArea": round(p.area / 1e6, 3), "Height": float(d["wys"]), "NetPerimeter": round(p.length, 1)})
            ps = self.run("pset.add_pset", self.f, product=s, name="BAG_Dane")
            self.run("pset.edit_pset", self.f, pset=ps, properties={"Id": k, "Pow_PB": float(d["pow_pb"]), "Rewizja": self.m.pr["projekt"]["rewizja"]})
            self.sp[k] = s

    def sciany(self):
        m, f = self.m, self.f
        W = m.ar["sciany"]
        gr = {k: {k} for k in W}                                            # ściany rozdzielone otworem łączone w jeden IfcWall
        g = {k: unary_union([box(*r) for r in v["rdzen"]]) for k, v in W.items()}
        naotw = {}
        for o, d in m.ar["otwory"].items():
            b = box(*d["rect"])
            s = [k for k in W if g[k].buffer(3).intersects(b) and W[k]["klasa"] != "komin"]
            u = set().union(*(gr[k] for k in s))
            for k in u:
                gr[k] = u
            naotw[o] = u
        sets = {}
        for k in W:
            z = frozenset(gr[k])
            if z in sets:
                continue
            naz = "+".join(sorted(z))
            d = W[sorted(z)[0]]
            ot = [o for o, u in naotw.items() if frozenset(gr[next(iter(u))]) == z] if naotw else []
            rd = unary_union([g[q] for q in z] + [box(*m.ar["otwory"][o]["rect"]) for o in ot])
            oc = unary_union([box(*r) for q in z for r in W[q]["ociep"]] + [m.otwor_pelny(m.ar["otwory"][o]).intersection(m.pas_ocieplenia) for o in ot])
            body = unary_union([rd.buffer(m.tynk, join_style="mitre"), oc.buffer(m.ar["warstwy"]["tynk_zewn"], join_style="mitre")] if not oc.is_empty else [rd.buffer(m.tynk, join_style="mitre")])
            e = self.element("IfcWall", "SOLIDWALL", naz, d["opis"], self.wyciag(body, 0, m.H, "Ś1"), dane=dict(Klasa=d["klasa"], Zrodlo="K01, PB A01"))
            ps = self.run("pset.add_pset", f, product=e, name="Pset_WallCommon")
            self.run("pset.edit_pset", f, pset=ps, properties={"IsExternal": d["klasa"] == "zewn", "LoadBearing": d["klasa"] in ("zewn", "nosna"), "Reference": naz})
            ls = self.run("material.add_material_set", f, name=f"Warstwy {naz}", set_type="IfcMaterialLayerSet")
            gb = min(d["rdzen"][0][2] - d["rdzen"][0][0], d["rdzen"][0][3] - d["rdzen"][0][1])
            lw = [("Ś1", 15)] + [(d["mat"][0], gb)] + ([(d["mat"][1], 100 if d["mat"][1] == "WELNA" else 200), ("TYNK_ZEWN", 20)] if len(d["mat"]) > 1 and d["ociep"] else [("Ś1", 15)])
            for mt, t in lw:
                l = self.run("material.add_layer", f, layer_set=ls, material=self.material(mt))
                self.run("material.edit_layer", f, layer=l, attributes={"LayerThickness": float(t)})
            self.run("material.assign_material", f, products=[e], material=ls)
            sets[z] = e
            for o in ot:
                od = m.ar["otwory"][o]
                b = m.otwor_pelny(od).buffer(60, join_style="mitre")
                x0, y0, x1, y1 = od["rect"]
                b = b.intersection(box(x0, -99999, x1, 99999) if od["strona"] in ("S", "N") else box(-99999, y0, 99999, y1))
                op = self.run("root.create_entity", f, ifc_class="IfcOpeningElement", name=f"Otwór {o}")
                op.GlobalId = guid("otw", o)
                self.miejsce(op, (0, 0, 0), 0)
                self.run("geometry.assign_representation", f, product=op, representation=self.wyciag(b, od["z"][0] - od.get("podciecie", 0), od["z"][1]))
                self.run("feature.add_feature", f, feature=op, element=e)
                el = next((q for q in m.elementy if q.id == o), None)
                if el is not None:
                    w = self.element(el.ifc[0], el.ifc[1], o, el.nazwa, self.siatki(el.czesci), pom=el.pom, dane=dict(Podtyp=od["podtyp"], Uwagi=od.get("uwagi", "")))
                    w.OverallWidth, w.OverallHeight = float(max(x1 - x0, y1 - y0) if od["strona"] in ("S", "N") else y1 - y0), float(od["z"][1] - od["z"][0])
                    self.run("feature.add_filling", f, opening=op, element=w)

    def typ(self, e):
        """Typ IFC z geometrią wspólną dla wszystkich wystąpień danego obiektu biblioteki."""
        par = e.meta.get("par")
        k = e.typ + (str(par) if par else "")
        if k not in self.typy:
            d = self.m.kat[e.typ]
            cls = d["ifc"][0] + "Type"
            try:
                t = self.run("root.create_entity", self.f, ifc_class=cls, name=f"{e.typ} {d['nazwa']}"[:250])
            except Exception:
                t = self.run("root.create_entity", self.f, ifc_class="IfcFurnishingElementType", name=f"{e.typ} {d['nazwa']}"[:250])
            t.GlobalId = guid("typ", k)
            if hasattr(t, "PredefinedType") and d["ifc"][1]:
                try:
                    t.PredefinedType = d["ifc"][1]
                except Exception:
                    t.PredefinedType = "USERDEFINED"
            if hasattr(t, "ElementType"):
                t.ElementType = d["nazwa"][:60]
            rep = self.siatki(bez_led(e.id, obiekty.zbuduj(e.typ, **(par or {})).czesci))
            o = self.f.createIfcAxis2Placement3D(self.f.createIfcCartesianPoint((0.0, 0.0, 0.0)), None, None)
            mp = self.f.createIfcRepresentationMap(o, rep)
            t.RepresentationMaps = [mp]
            ps = self.run("pset.add_pset", self.f, product=t, name="BAG_Biblioteka")
            self.run("pset.edit_pset", self.f, pset=ps, properties={"Producent": d["producent"], "Model": d["model"], "Szerokosc": float(d["wym"][0]), "Glebokosc": float(d["wym"][1]), "Wysokosc": float(d["wym"][2]),
                                                                    "Weryfikacja": d["wer"], "Zrodlo": "; ".join(d["zrodlo"])[:250]})
            self.typy[k] = (t, mp)
        return self.typy[k]

    def mapowana(self, mp):
        f = self.f
        o = f.createIfcCartesianTransformationOperator3D(None, None, f.createIfcCartesianPoint((0.0, 0.0, 0.0)), 1.0, None)
        return f.createIfcShapeRepresentation(self.body, "Body", "MappedRepresentation", [f.createIfcMappedItem(mp, o)])

    def reszta(self):
        for e in self.m.elementy:
            if e.id in self.prod or e.id == "SCIANY" or e.id in getattr(self, "pomin", ()):
                continue
            md = e.meta
            dane = {"Nr": e.nr}
            for a, b in (("zrodlo", "Zrodlo"), ("obwod", "Obwod"), ("kabel", "Kabel"), ("przewod", "Przewod"), ("rozdz", "Rozdzielnica"), ("ster", "Sterowanie"), ("opis", "Opis"), ("q", "Strumien_m3h"), ("lm", "Strumien_lm"),
                         ("rozsyl", "Kat_rozsylu"), ("cct", "Barwa"), ("cri", "CRI"), ("uklad", "Uklad_frontow"), ("ciag", "Ciag"), ("medium", "Medium")):
                if isinstance(md, dict) and md.get(a) not in (None, ""):
                    dane[b] = md[a]
            if e.typ and e.typ in self.m.kat and not (e.grupa == "oswietlenie" and md.get("zwis")):
                t, mp = self.typ(e)
                self.element(*e.ifc, e.id, e.nazwa, self.mapowana(mp), e.xyz, e.rot, e.pom or None, dane, t)
            else:
                t = self.typ(e)[0] if (e.typ and e.typ in self.m.kat) else None
                self.element(*e.ifc, e.id, e.nazwa, self.siatki(bez_led(e.id, e.czesci)), pom=e.pom or None, dane=dane, typ=None if t is None else t)

    def led_i_napedy(self):
        """Profile LED (IfcLightFixture) i napędy żaluzji/karniszy (IfcActuator) jako osobne obiekty z obwodem i adresem."""
        el = {e.id: e for e in self.m.elementy}
        for l in self.m.inst["led"]:
            if l["id"] not in self.prod:
                cz = [c for k, v in LED_W.items() if v == l["id"] and k in el for c in el[k].czesci if c.mat == "LED"]
                if cz:
                    self.element("IfcLightFixture", "USERDEFINED", l["id"], l["opis"][:80], self.siatki(cz), pom=l["pom"], dane=dict(Obwod=l["obwod"], Sterowanie=l["ster"], Strumien_lm_m=l["lm_m"], Barwa=l["cct"], CRI=l["cri"], Opis=l["opis"]))
        for n in self.m.inst["napedy"]:
            x, y = n["xy"]
            self.element("IfcActuator", "ELECTRICACTUATOR", n["id"], n["opis"][:80], self.siatki([pudlo(x - 150, x + 150, y - 30, y + 30, 2700, 2760, "GRAFIT", nazwa="napęd")]), pom=n["pom"],
                         dane=dict(Obwod=n["obwod"], Kabel=n["kabel"], Przewod=n["przewod"], Sterowanie=n["ster"], Opis=n["opis"], Uwagi=n["uwagi"]))

    def systemy(self):
        """Obwody elektryczne i instalacje jako IfcDistributionSystem."""
        S_ = {}
        for q in self.m.inst["led"] + self.m.inst["napedy"]:
            if q["id"] in self.prod and q["id"] not in {e.id for e in self.m.elementy}:
                S_.setdefault(("ELECTRICAL", q["obwod"]), []).append(self.prod[q["id"]])
        for e in self.m.elementy:
            o = e.meta.get("obwod") if isinstance(e.meta, dict) else None
            if o and str(o).startswith(("RA-Q", "RG-Q")):
                S_.setdefault(("ELECTRICAL", o), []).append(self.prod[e.id])
            elif e.typ == "TE-NAWIEW":
                S_.setdefault(("VENTILATION", "Wentylacja AHU"), []).append(self.prod[e.id])
            elif e.meta.get("branza") == "wodkan":
                S_.setdefault(("SEWAGE", "Kanalizacja") if e.meta["medium"] == "K" else ("DOMESTICCOLDWATER", "Woda zimna") if e.meta["medium"] == "ZW" else ("DOMESTICHOTWATER", "Woda ciepła"), []).append(self.prod[e.id])
        ob = {c["id"]: c for c in self.m.inst["obwody"]}
        for (t, n), el in S_.items():
            s = self.run("system.add_system", self.f, ifc_class="IfcDistributionSystem")
            s.GlobalId, s.Name, s.PredefinedType = guid("sys", n), n, t
            if n in ob:
                s.LongName = ob[n]["load"][:200]
                ps = self.run("pset.add_pset", self.f, product=s, name="BAG_Obwod")
                self.run("pset.edit_pset", self.f, pset=ps, properties={"Zabezpieczenie": ob[n]["prot"], "RCD": ob[n]["rcd"], "Przewod": ob[n]["cable"], "Faza": ob[n]["phase"], "Moc_kW": float(ob[n]["p_kw"])})
            self.run("system.assign_system", self.f, products=el, system=s)

    def zapisz(self, p):
        self.f.write(str(p))
        return p


def ids(p):
    """Wymagania informacyjne (IDS 1.0) sprawdzane na każdym wydaniu IFC."""
    from ifctester import ids as I
    s = I.Ids(title="Bagnówka — wymagania dla modelu strefy", copyright="Projekt Bagnówka", version="1.0", purpose="Kontrola kompletności danych", milestone="Pilotaż")

    def sp(nazwa, ent, wym, opis=""):
        q = I.Specification(name=nazwa, ifcVersion=["IFC4"], description=opis, minOccurs=1)
        q.applicability.append(I.Entity(name=ent))
        q.requirements += wym
        s.specifications.append(q)
    pr = lambda n, ps="BAG_Dane", t="IFCLABEL": I.Property(baseName=n, propertySet=ps, dataType=t)
    for e in ("IFCWALL", "IFCWINDOW", "IFCDOOR", "IFCFURNITURE", "IFCELECTRICAPPLIANCE", "IFCOUTLET", "IFCLIGHTFIXTURE", "IFCSENSOR"):
        sp(f"{e}: identyfikator i rewizja", e, [pr("Id"), pr("Rewizja"), I.Attribute(name="Name")])
    sp("Gniazda mają obwód, kabel i rozdzielnicę", "IFCOUTLET", [pr("Obwod"), pr("Kabel"), pr("Rozdzielnica")])
    sp("Oprawy mają sterowanie", "IFCLIGHTFIXTURE", [pr("Sterowanie")])
    sp("Pomieszczenia mają powierzchnię i nazwę", "IFCSPACE", [I.Attribute(name="LongName"), I.Property(baseName="NetFloorArea", propertySet="Qto_SpaceBaseQuantities", dataType="IFCAREAMEASURE")])
    sp("Ściany: nośność i położenie", "IFCWALL", [pr("LoadBearing", "Pset_WallCommon", "IFCBOOLEAN"), pr("IsExternal", "Pset_WallCommon", "IFCBOOLEAN")])
    s.to_xml(str(p))
    return s
