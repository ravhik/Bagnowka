# -*- coding: utf-8 -*-
"""Model IFC4 całego budynku: fundamenty, parter, piętro, dach — z dane/budynek.yaml (budynek.py) + szczegółowa strefa dzienna z modelu pilotażu.
Ściany z warstwami i otworami, stolarka w otworach, trzpienie, belki, nadproża, więźba, połacie, pomieszczenia (IfcSpace), siatka osi, elementy stałe instalacji."""
import json
import math

import ifcopenshell.util.placement as up
import numpy as np
import trimesh
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union

from . import sciezki as S
from .budynek import Budynek, wiel
from .ifc import Ifc, guid
from .ksztalt import poducha, pudlo, rura, toczony, walec, wyciag

SYS = {"ZW": ("DOMESTICCOLDWATER", "Woda zimna"), "CWU": ("DOMESTICHOTWATER", "Woda ciepła"), "KS": ("SEWAGE", "Kanalizacja"), "CO": ("HEATING", "Ogrzewanie i źródło ciepła"), "WM": ("VENTILATION", "Wentylacja AHU"),
       "OKAP": ("EXHAUST", "Wywiew okapu"), "KOMINEK": ("AIRCONDITIONING", "Powietrze do kominka"), "EL": ("ELECTRICAL", "Rozdzielnice")}


def przybory():
    """Uproszczone, ale rozpoznawalne bryły przyborów poza strefą pilotażu (gabaryt typowy — modele nie są wybrane)."""
    def wc():
        return [poducha(-180, 180, -540, 0, 180, 400, "CERAM", r=70, n=4, podz=60, nazwa="miska"), poducha(-185, 185, -545, -40, 400, 425, "BIEL", r=12, nazwa="deska"), pudlo(-120, 120, -8, 0, 900, 1060, "BIEL", r=2, nazwa="przycisk")]

    def umyw():
        return [wyciag(box(-300, -460, 300, 0).difference(box(-250, -400, 250, -90)), 730, 850, "CERAM", nazwa="umywalka"), pudlo(-250, 250, -400, -90, 730, 745, "CERAM", nazwa="dno"), pudlo(-12, 12, -190, -50, 900, 925, "STAL", r=4), pudlo(-14, 14, -64, -36, 850, 925, "STAL", r=3)]

    def wanna():
        return [wyciag(box(-850, -750, 850, 0).buffer(-40).buffer(40).difference(box(-760, -660, 760, -90).buffer(-120).buffer(120)), 0, 570, "CERAM", nazwa="wanna"), pudlo(-780, 780, -680, -70, 120, 140, "CERAM", nazwa="dno")]

    def natrysk():
        return [pudlo(-450, 450, -900, 0, 0, 4, "STAL", nazwa="strefa natrysku"), pudlo(-400, 400, -60, -10, 0, 8, "STAL", nazwa="odpływ liniowy"), pudlo(-450, -442, -900, 0, 10, 2000, "SZKLO", nazwa="ścianka"), rura([(0, -20, 1050), (0, -20, 2100), (0, -330, 2100)], 10, "STAL", nazwa="deszczownica"), walec(0, -330, 2075, 2095, 110, "STAL")]

    def pralka():
        return [pudlo(-298, 298, -600, 0, 10, 850, "BIEL", r=6, nazwa="pralka"), wyciag(Point(0, 430).buffer(180).difference(Point(0, 430).buffer(130)), -612, -598, "STAL", "xz", nazwa="drzwi")]

    def zlew():
        return [wyciag(box(-250, -400, 250, 0).difference(box(-210, -360, 210, -60)), 700, 900, "STAL", nazwa="zlew gospodarczy"), pudlo(-210, 210, -360, -60, 700, 712, "STAL")]

    def wpust():
        return [pudlo(-75, 75, -75, 75, -4, 4, "STAL", nazwa="wpust Ø50")]

    def zawor():
        return [pudlo(-25, 25, -90, 0, 480, 540, "STAL", r=6, nazwa="zawór czerpalny")]
    return dict(WC=("TOILETPAN", wc), U=("WASHHANDBASIN", umyw), W=("BATH", wanna), N=("SHOWER", natrysk), PR=("WASH", pralka), ZG=("SINK", zlew), WP=("FLOORTRAP", wpust), ZS=("FAUCET", zawor))


class IfcBudynek(Ifc):
    def __init__(self, m, b=None):
        import ifcopenshell.api
        self.m, self.b = m, b or Budynek(m)
        run = self.run = ifcopenshell.api.run
        f = self.f = run("project.create_file", version="IFC4")
        p = m.pr["projekt"]
        self.proj = run("root.create_entity", f, ifc_class="IfcProject", name=p["nazwa"])
        self.proj.GlobalId, self.proj.Phase = guid("projekt"), f"{p['faza']} rew. {p['rewizja']}"
        mm = run("unit.add_si_unit", f, unit_type="LENGTHUNIT", prefix="MILLI")
        run("unit.assign_unit", f, units=[mm, run("unit.add_si_unit", f, unit_type="AREAUNIT"), run("unit.add_si_unit", f, unit_type="VOLUMEUNIT"), run("unit.add_si_unit", f, unit_type="POWERUNIT"), run("unit.add_si_unit", f, unit_type="PLANEANGLEUNIT")])
        c3 = run("context.add_context", f, context_type="Model")
        a = math.radians(m.pr["uklad"]["polnoc_deg"])
        c3.TrueNorth = f.createIfcDirection((-math.sin(a), math.cos(a)))
        self.body = run("context.add_context", f, context_type="Model", context_identifier="Body", target_view="MODEL_VIEW", parent=c3)
        self.axis = run("context.add_context", f, context_type="Model", context_identifier="Axis", target_view="GRAPH_VIEW", parent=c3)
        self.st, self.mat, self.typy, self.prod, self.sp = {}, {}, {}, {}, {}
        self.site, self.bud = (run("root.create_entity", f, ifc_class=c, name=n) for c, n in (("IfcSite", "Działka 21/27, obręb 0015, Białystok"), ("IfcBuilding", p["nazwa"])))
        self.site.GlobalId, self.bud.GlobalId = guid("site"), guid("budynek")
        self.site.RefElevation = self.bud.ElevationOfRefHeight = 154000.0
        self.site.LandTitleNumber = "21/27"
        for e in (self.site, self.bud):
            self.miejsce(e, (0, 0, 0), 0)
        run("aggregate.assign_object", f, products=[self.site], relating_object=self.proj)
        run("aggregate.assign_object", f, products=[self.bud], relating_object=self.site)
        self.kon = {}
        for k, n, z in (("F", "Fundamenty", -1800), ("0", "Parter", 0), ("1", "Piętro", 3230), ("D", "Dach", 4280)):
            e = run("root.create_entity", f, ifc_class="IfcBuildingStorey", name=n)
            e.GlobalId, e.Elevation = guid({"0": "parter"}.get(k, "kond" + k)), float(z)
            self.miejsce(e, (0, 0, z), 0)
            self.kon[k] = e
        run("aggregate.assign_object", f, products=list(self.kon.values()), relating_object=self.bud)
        self.kond = self.kon["0"]
        self.pomin = {"STROP", "PLYTA-GRUNT", "Poz-0.5"} | {k for k, o in m.ar["otwory"].items()}
        self.osie()
        self.przestrzenie()
        self.sciany()
        self.konstrukcja()
        self.stropy()
        self.dach()
        self.reszta()
        self.led_i_napedy()
        self.systemy()
        self.instalacje_stale()

    # ------------------------------------------------------------ narzędzia
    def rep(self, czesci):
        """Reprezentacja: wyciągnięcia (SweptSolid), gdy wszystkie części są graniastosłupami pionowymi; inaczej siatki zamknięte."""
        f = self.f
        czesci = [c for c in czesci if c is not None and len(c.F)]
        if all(hasattr(c, "ekstr") for c in czesci):
            it = []
            for c in czesci:
                r = self.wyciag(*c.ekstr, c.mat)
                it += r.Items
                f.remove(r)
            return f.createIfcShapeRepresentation(self.body, "Body", "SweptSolid", it)
        it = []
        for c in czesci:
            zam = trimesh.Trimesh(c.V, c.F, process=False).is_watertight
            s = f.createIfcTriangulatedFaceSet(f.createIfcCartesianPointList3D(np.round(c.V, 1).tolist()), None, bool(zam), (c.F + 1).tolist(), None)
            f.createIfcStyledItem(s, [self.styl(c.mat)], None)
            it.append(s)
        return f.createIfcShapeRepresentation(self.body, "Body", "Tessellation", it)

    def qto(self, e, nazwa, **q):
        s = self.run("pset.add_qto", self.f, product=e, name=nazwa)
        self.run("pset.edit_qto", self.f, qto=s, properties={k: float(v) for k, v in q.items()})

    def pset(self, e, nazwa, **q):
        s = self.run("pset.add_pset", self.f, product=e, name=nazwa)
        self.run("pset.edit_pset", self.f, pset=s, properties=q)

    def osie(self):
        f, u = self.f, self.m.pr["uklad"]
        x, y = u["osie_x"], u["osie_y"]
        xa, xb, ya, yb = -1500.0, 19300.0, -19000.0, 1500.0
        li = lambda n, a, b: f.createIfcGridAxis(n, f.createIfcPolyline([f.createIfcCartesianPoint(a), f.createIfcCartesianPoint(b)]), True)
        U = [li(str(k), (float(v), ya), (float(v), yb)) for k, v in x.items()]
        V = [li(str(k), (xa, float(v)), (xb, float(v))) for k, v in y.items()]
        g = self.run("root.create_entity", f, ifc_class="IfcGrid", name="Osie konstrukcyjne 1–6 / A–H")
        g.GlobalId, g.UAxes, g.VAxes = guid("osie"), U, V
        self.miejsce(g, (0, 0, 0), 0)
        fp = self.run("context.add_context", f, context_type="Model", context_identifier="FootPrint", target_view="MODEL_VIEW", parent=self.body.ParentContext)
        krz = f.createIfcGeometricCurveSet([a.AxisCurve for a in U + V])
        g.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(fp, "FootPrint", "GeometricCurveSet", [krz])])
        self.run("spatial.assign_container", f, products=[g], relating_structure=self.kond)

    # ------------------------------------------------------------ pomieszczenia
    def przestrzenie(self):
        for k, p in self.b.pomieszczenia.items():
            d = self.b.d["pomieszczenia"][k]
            s = self.run("root.create_entity", self.f, ifc_class="IfcSpace", name=k)
            s.GlobalId, s.LongName, s.PredefinedType = guid("pom", k), d["nazwa"], "INTERNAL"
            self.miejsce(s, (0, 0, 0), 0)
            c = self.b.bryla_pomieszczenia(k)
            c.mat = "SZKLO"
            self.run("geometry.assign_representation", self.f, product=s, representation=self.rep([c]))
            self.run("aggregate.assign_object", self.f, products=[s], relating_object=self.kon[str(int(k[0]) - 1)])
            h = float(c.V[:, 2].max() - c.V[:, 2].min())
            V = float(trimesh.Trimesh(c.V, c.F, process=False).volume) / 1e9
            self.qto(s, "Qto_SpaceBaseQuantities", NetFloorArea=round(p.area / 1e6, 3), Height=h, NetPerimeter=round(p.length, 1), NetVolume=round(V, 2))
            self.pset(s, "BAG_Dane", Id=k, Pow_PB=float(d["pow_pb"]), Pow_uzytkowa=float(self.pow_uz(k)), Posadzka=d["posadzka"], Rewizja=self.m.pr["projekt"]["rewizja"])
            self.sp[k] = s

    def pow_uz(self, k):
        """Powierzchnia liczona jak w PB: wysokość ≥ 2,20 m — 100 %, 1,40–2,20 m — 50 %, niżej — 0."""
        p, d = self.b.pomieszczenia[k], self.b.da
        if k[0] == "1":
            return round(p.area / 1e6, 2)
        out = 0
        for w, h in ((.5, 1400), (.5, 2200)):
            for q, (g, _) in self.b.polacie.items():
                kal = d["kalenica_gl"] if q in ("DN", "DSW", "DSE") else d["kalenica_skrzydla"]
                r = (kal["z"] - d["grubosc_pion"] - 3230 - h) / d["spadek"]
                pas = box(-1e5, kal["y"] - r, 1e5, kal["y"] + r) if "y" in kal else box(kal["x"] - r, -1e5, kal["x"] + r, 1e5)
                out += w * p.intersection(g).intersection(pas).area
        return round(out / 1e6, 2)

    # ------------------------------------------------------------ ściany, otwory, stolarka
    def sciany(self):
        m, f, b = self.m, self.f, self.b
        el = {e.id: e for e in m.elementy}
        WT = {"nosna": True, "zewn": True, "dzialowa": False, "gk": False, "komin": False}
        for k, s in b.sciany.items():
            cz, q = b.sciana(k)
            kon = self.kon[str(s["kond"])]
            klasa = ("IfcWall", {"gk": "PARTITIONING", "dzialowa": "PARTITIONING"}.get(s["klasa"], "SOLIDWALL")) if s["klasa"] != "komin" else ("IfcChimney", "NOTDEFINED")
            e = self.element(*klasa, k, s["opis"], self.rep(cz), dane=dict(Klasa=s["klasa"], Typ_PB=s.get("pb", ""), Oznaczenie_PWK=s.get("k", ""), Zrodlo="K01/K02, PB A01–A08, PW K"), kontener=kon)
            if klasa[0] == "IfcWall":
                self.pset(e, "Pset_WallCommon", IsExternal=s["klasa"] == "zewn", LoadBearing=WT[s["klasa"]], Reference=s.get("pb") or s["klasa"])
                gb = q["grubosc"]
                V = sum(trimesh.Trimesh(c.V, c.F, process=False).volume for c in cz) / 1e9
                h = max(c.V[:, 2].max() for c in cz) - min(c.V[:, 2].min() for c in cz)
                self.qto(e, "Qto_WallBaseQuantities", Length=q["dlugosc"], Width=gb, Height=h, GrossVolume=round(float(V), 3))
                if s["klasa"] != "gk":
                    ls = self.run("material.add_material_set", f, name=f"Warstwy {k}", set_type="IfcMaterialLayerSet")
                    oc = s.get("ociep") or []
                    lw = [("Ś1", 15)] + [(s["mat"][0], gb)] + ([(s["mat"][1], 100 if s["mat"][1] == "WELNA" else 200)] + ([("TYNK_ZEWN", 20)] if s["klasa"] == "zewn" else []) if oc else [("Ś1", 15)])
                    for mt, t in lw:
                        l = self.run("material.add_layer", f, layer_set=ls, material=self.material(mt))
                        self.run("material.edit_layer", f, layer=l, attributes={"LayerThickness": float(t)})
                    self.run("material.assign_material", f, products=[e], material=ls)
                else:
                    self.run("material.assign_material", f, products=[e], material=self.material("GK"))
            else:
                self.run("material.assign_material", f, products=[e], material=self.material("SILIKAT"))
            for o in q["otwory"]:
                self.otwor(o, e, el, kon)

    OTWIERANIE = {  # strona i sposób otwierania: PB A07/A08 (symbole na elewacjach); apeks trójkąta = klamka
        "O7": ("SINGLE_SWING_RIGHT", "do środka, zawias wsch. — propozycja P-29 (PB A07: zawias zach.)"), "O6": ("SLIDING_TO_RIGHT", "skrzydło zach. przesuwne na wsch. (PB A07)"),
        "O5": ("SWING_FIXED_RIGHT", "kwatera wsch. rozwierno-uchylna do środka; strona zawiasu założona (PB nie określa)"), "DG1": ("ROLLINGUP", "segmentowa, do góry (PB A07)"),
        "O4-1.07": ("DOUBLE_PANEL_VERTICAL", "skrzydło wsch. przesuwne na zach. (PB A07)"), "O9": ("DOUBLE_PANEL_VERTICAL", "FIX + rozwierno-uchylne; strona zawiasu nieokreślona w PB"),
        "O11": ("SINGLE_PANEL", "rozwierne do garażu (E5)"), "O2": ("SINGLE_PANEL", "uchylne"), "O1": ("SINGLE_PANEL", "stałe (E5)")}

    def otwieranie(self, w, o, od):
        t, opis = self.OTWIERANIE.get(o, ("SINGLE_PANEL", "stałe" if od["podtyp"].startswith("FIX") else "rozwierno-uchylne do środka; PB nie określa strony zawiasu — ustalić przy zamówieniu"))
        if od.get("skrzydlo"):
            opis = f"rozwierne, zawias wg rzutu PB, otwiera się na {od['skrzydlo'].get('kier', '?')}"
        elif w.is_a("IfcDoor"):
            w.OperationType = t
        else:
            w.PartitioningType = t
        return opis

    def otwor(self, o, sciana, el, kon):
        f, b = self.f, self.b
        od = b.otwory[o]
        x0, y0, x1, y1 = od["rect"]
        g = b.otwor_pelny(od)
        op = self.run("root.create_entity", f, ifc_class="IfcOpeningElement", name=f"Otwór {o}")
        op.GlobalId, op.PredefinedType = guid("otw", o), "OPENING"
        self.miejsce(op, (0, 0, 0), 0)
        z0 = od["z"][0] - od.get("podciecie", 0)
        if od["z"][0] == 0 and od["strona"] in ("N", "S", "E", "W"):
            z0 = -480 if b._gospodarz(od)["klasa"] == "zewn" else 0           # próg: ocieplenie pod drzwiami balkonowymi zostaje w posadzce
            z0 = 0
        if od.get("trapez"):
            rp = self.rep([wyciag(b.obrys_trapezu(od), g.bounds[1], g.bounds[3], "SZKLO", "xz")])
        else:
            rp = self.wyciag(g, z0, od["z"][1])
        self.run("geometry.assign_representation", f, product=op, representation=rp)
        self.run("feature.add_feature", f, feature=op, element=sciana)
        if od["typ"] == "otwor":
            self.wolne = {**getattr(self, "wolne", {}), o: op}
            return
        if o in el:
            e, cz, naz, klasa = el[o], el[o].czesci, el[o].nazwa, el[o].ifc
        else:
            cz = b.ramy(o)
            klasa = {"okno": ("IfcWindow", "WINDOW"), "drzwi": ("IfcDoor", "DOOR"), "drzwi_wej": ("IfcDoor", "DOOR"), "brama": ("IfcDoor", "GATE")}[od["typ"]]
            naz = {"okno": "Okno", "drzwi": "Drzwi", "drzwi_wej": "Drzwi wejściowe", "brama": "Brama garażowa"}[od["typ"]] + f" {od['podtyp']}"
        szer = (x1 - x0) if od["strona"] in ("S", "N", "H") else (y1 - y0)
        kier = od.get("skrzydlo", {}).get("kier", "")
        w = self.element(klasa[0], klasa[1], o, naz, self.rep(cz), pom=None, kontener=kon, dane=dict(Podtyp=od["podtyp"], Pomieszczenie=od["pom"], Otwiera_do=kier, Wymiar_w_murze=f"{szer / 10:.0f} × {(od['z'][1] - od['z'][0]) / 10:.0f} cm", Zrodlo=od.get("zrodlo", ""), Uwagi=od.get("uwagi", "")))
        w.OverallWidth, w.OverallHeight = float(szer), float(od["z"][1] - od["z"][0])
        self.pset(w, "BAG_Otwieranie", Otwieranie=self.otwieranie(w, o, od))
        if klasa[0] == "IfcDoor" and od.get("skrzydlo"):
            z = od["skrzydlo"]
            pion = od["strona"] == "V" or od["strona"] in ("E", "W")
            u, sr = (z["zawias"][1], (y0 + y1) / 2) if pion else (z["zawias"][0], (x0 + x1) / 2)
            # strona zawiasu patrząc w kierunku otwierania
            kk = z.get("kier", "N" if not pion else "E")
            lewy = {"N": u < sr, "S": u > sr, "E": u > sr, "W": u < sr}[kk]
            try:
                w.OperationType = "SINGLE_SWING_LEFT" if lewy else "SINGLE_SWING_RIGHT"
            except Exception:
                pass
        self.run("feature.add_filling", f, opening=op, element=w)

    # ------------------------------------------------------------ konstrukcja
    def konstrukcja(self):
        b, R = self.b, self.b.rz
        mat = lambda e, k: self.run("material.assign_material", self.f, products=[e], material=self.material(k))
        for k, r, cz in b.fundamenty():
            kl = {"stopa": ("IfcFooting", "PAD_FOOTING"), "ława": ("IfcFooting", "STRIP_FOOTING"), "ściana fundamentowa": ("IfcWall", "SOLIDWALL"), "ściana cokołowa": ("IfcWall", "SOLIDWALL"), "wieniec fundamentowy": ("IfcBeam", "BEAM")}[r]
            e = self.element(*kl, k, r, self.rep(cz), dane=dict(Zrodlo="PW K K-1, K-9", Beton="C25/30" if cz[0].mat == "ZELBET" else ""), kontener=self.kon["F"])
            if kl[0] == "IfcWall":
                self.pset(e, "Pset_WallCommon", IsExternal=True, LoadBearing=True, Reference=k)
            mat(e, cz[0].mat)
        for kn, naz, z0, z1 in (("0", "parter", R["lawa"][1], R["strop"][0]), ("1", "pietro", R["strop"][1], None)):
            for k, r in b.d["trzpienie"][naz].items():
                g = unary_union([box(*q) for q in (r if isinstance(r[0], list) else [r])])
                zt = z1
                if zt is None:
                    zt = min(b.z_dach(x, y) for x, y in g.exterior.coords) - 400
                    zt = R["wieniec_W2"][1] if k.startswith("T-1.2") else zt
                e = self.element("IfcColumn", "PILASTER", k, "trzpień żelbetowy", self.rep([wyciag(g, z0, zt, "ZELBET", nazwa=k)]), dane=dict(Zrodlo="PW K K-2/K-3, K-10…K-12", Beton="C25/30"), kontener=self.kon[kn])
                self.pset(e, "Pset_ColumnCommon", LoadBearing=True, Reference=k.split("/")[0])
                mat(e, "ZELBET")
        bel = {**{k: v for k, v in self.m.ar["belki"].items()}, **b.d["belki"]}
        for k, v in bel.items():
            x0, y0, x1, y1 = v["rect"]
            e = self.element("IfcBeam", "BEAM", k, v["rodzaj"], self.rep([wyciag(box(x0, y0, x1, y1), *v["z"], "ZELBET", nazwa=k)]), dane=dict(Zrodlo="PW K K-2", Beton="C25/30", Uwagi=v.get("uwagi", "")), kontener=self.kon["0"])
            self.pset(e, "Pset_BeamCommon", LoadBearing=True, Reference=k)
            mat(e, "ZELBET")
        for k, o, cz in b.nadproza():
            e = self.element("IfcBeam", "LINTEL", k, "nadproże żelbetowe", self.rep(cz), dane=dict(Zrodlo="PW K K-2/K-3; wysokość belki wg rysunku zbrojeniowego — do potwierdzenia", Otwor=o), kontener=self.kon[str(b.otwory[o]["kond"])])
            mat(e, "ZELBET")

    def stropy(self):
        b = self.b
        e = self.element("IfcSlab", "FLOOR", "STROP-0", "Strop nad parterem, płyta żelbetowa 20 cm", self.rep(b.strop()), dane=dict(Zrodlo="PW K K-2 (+2,80/+3,00)", Beton="C25/30"), kontener=self.kon["0"])
        self.pset(e, "Pset_SlabCommon", LoadBearing=True, Reference="P3")
        g = b.obrys_stropu.difference(box(*b.d["strop_otwor"]))
        self.qto(e, "Qto_SlabBaseQuantities", NetArea=round(g.area / 1e6, 2), Width=200.0, NetVolume=round(g.area / 1e6 * .2, 2))
        e = self.element("IfcSlab", "BASESLAB", "P1-WARSTWY", "Podłoga na gruncie: chudy beton 10, EPS 20, wylewka 7", self.rep(b.plyta_gruntowa()), dane=dict(Zrodlo="PB A04: P1/P2"), kontener=self.kon["0"])
        w = b.warstwy_pietra()
        self.element("IfcCovering", "FLOORING", "P3-WARSTWY", "Warstwy posadzki piętra: EPS 14, wylewka 7, wykończenie 2", self.rep(w), dane=dict(Zrodlo="PB A04: P3"), kontener=self.kon["1"])
        for k, c in b.posadzki().items():
            self.element("IfcCovering", "FLOORING", f"POS-{k}", self.m.mat[c.mat]["nazwa"], self.rep([c]), pom=k, dane=dict(Kod=c.mat))
        for k, c in b.sufity().items():
            self.element("IfcCovering", "CEILING", f"SUF-{k}", "Sufit podwieszany GK +2,50", self.rep([c]), pom=k, dane=dict(Zrodlo="PB A04, A05"))

    # ------------------------------------------------------------ dach
    def dach(self):
        b, f = self.b, self.f
        D = self.kon["D"]
        r = self.run("root.create_entity", f, ifc_class="IfcRoof", name="DACH Dach dwuspadowy 30° ze skrzydłem południowym")
        r.GlobalId, r.PredefinedType, r.Tag = guid("el", "DACH"), "GABLE_ROOF", "DACH"
        self.miejsce(r, (0, 0, 0), 0)
        self.run("spatial.assign_container", f, products=[r], relating_structure=D)
        self.pset(r, "BAG_Dane", Id="DACH", Rewizja=self.m.pr["projekt"]["rewizja"], Zrodlo="PB A03, A04, A06; PW K K-4", Kalenica_glowna="+7,18", Kalenica_skrzydla="+6,88", Okap="+4,28")
        cze = []
        for k in b.polacie:
            e = self.element("IfcSlab", "ROOF", k, f"Połać dachu {k}: blacha na rąbek, łaty, papa, OSB", self.rep([b.polac(k)]), dane=dict(Zrodlo="PB A03", Spadek="57,7 % (30°)"), kontener=False)
            g = b.polacie[k][0]
            self.qto(e, "Qto_SlabBaseQuantities", GrossArea=round(g.area / 1e6 / math.cos(math.radians(30)), 2), Width=130.0)
            cze.append(e)
            for o, od in b.d["okna_dachowe"].items():
                if od["polac"] != k:
                    continue
                q = box(*od["rect"])
                op = self.run("root.create_entity", f, ifc_class="IfcOpeningElement", name=f"Otwór {o}")
                op.GlobalId, op.PredefinedType = guid("otw", o), "OPENING"
                self.miejsce(op, (0, 0, 0), 0)
                self.run("geometry.assign_representation", f, product=op, representation=self.wyciag(q, 4000, 7300))
                self.run("feature.add_feature", f, feature=op, element=e)
                w = self.element("IfcWindow", "SKYLIGHT", o, od["opis"], self.rep(b.okno_dachowe(o)), dane=dict(Pomieszczenie=od["pom"], Zrodlo=od["zrodlo"]), kontener=D)
                w.OverallWidth, w.OverallHeight, w.PartitioningType = 800.0, 1600.0, "SINGLE_PANEL"
                self.pset(w, "BAG_Otwieranie", Otwieranie="okno dachowe, sposób otwierania wg wybranego systemu")
                self.run("feature.add_filling", f, opening=op, element=w)
        n = {}
        T = {"K-1": "RAFTER", "K-2": "RAFTER", "KK-1": "RAFTER", "Pł-1": "PURLIN", "MR-1": "PLATE", "Sd-1": "POST", "Sd-2": "POST", "J-1": "COLLAR", "WM-1": "MEMBER"}
        OP = {"K-1": "krokiew 8 × 20", "K-2": "krokiew 10 × 22", "KK-1": "krokiew koszowa 12 × 22", "Pł-1": "płatew 14 × 20", "MR-1": "murłata 14 × 14", "Sd-1": "słupek 14 × 14", "Sd-2": "słupek 12 × 12", "J-1": "jętka 2 × 5 × 18", "WM-1": "wymian przy oknie dachowym, przekrój jak krokwie"}
        for oz, c in b.krokwie():
            n[oz] = n.get(oz, 0) + 1
            e = self.element("IfcMember", T[oz], f"{oz}/{n[oz]}", OP[oz] + ", C24", self.rep([c]), dane=dict(Zrodlo="PW K K-4", Drewno="C24"), kontener=False)
            self.run("material.assign_material", f, products=[e], material=self.material("DREWNO"))
            cze.append(e)
        self.run("aggregate.assign_object", f, products=cze, relating_object=r)
        for k in b.polacie:
            c = b.podsufitka(k)
            if c is not None:
                self.element("IfcCovering", "CEILING", f"OCI-{k}", "Wełna 10 cm + GK pod krokwiami (między krokwiami wełna 20 cm)", self.rep([c]), dane=dict(Zrodlo="PB A04: D1"), kontener=self.kon["1"])
        e = self.element("IfcSlab", "ROOF", "D2", "Stropodach nad garażem: papa, kliny EPS, spadek 5 %", self.rep(b.stropodach()), dane=dict(Zrodlo="PB A03, A05: D2"), kontener=self.kon["1"])
        e = self.element("IfcWall", "PARAPET", "Sc-0.1", "Attyka żelbetowa 24 cm z ociepleniem i obróbką", self.rep(b.attyka()), dane=dict(Zrodlo="PW K K-3, K-9; PB A05"), kontener=self.kon["1"])
        self.pset(e, "Pset_WallCommon", IsExternal=True, LoadBearing=False, Reference="Sc-0.1")
        self.element("IfcChimney", "NOTDEFINED", "KOMIN-1", "Komin 36 × 50 z kanałem wentylacyjnym, wierzch +7,65", self.rep(b.komin()), dane=dict(Zrodlo="PB A03, A06; K02"), kontener=self.kon["1"])

    # ------------------------------------------------------------ instalacje
    def instalacje_stale(self):
        d, S_ = self.b.d["instalacje"], {}
        do = lambda sy, e: S_.setdefault(sy, []).append(e)
        for k, u in d["urzadzenia"].items():
            if "walec" in u:
                x, y, z, sr, h = u["walec"]
                cz = [walec(x, y, z, z + h, sr / 2, "BIEL", faza=12, nazwa=k)]
            else:
                x0, y0, z0, x1, y1, z1 = u["box"]
                cz = [pudlo(x0, x1, y0, y1, z0, z1, "BIEL" if u["system"] != "WM" else "SZARY", r=4, nazwa=k)]
            # rozdzielacze M04 i M07 mają te same numery co meble poddasza, stąd przedrostek w IFC
            e = self.element(*u["klasa"], "ROZ-" + k if u["klasa"][0] == "IfcDuctFitting" else k, u["opis"], self.rep(cz), pom=u["pom"], dane=dict(Zrodlo="PW IS wyd. 0 / PW elektryki rev2", Gabaryt="uproszczony"))
            do(u["system"], e)
        for k, p in d["piony"].items():
            cz = [walec(x, y, z0, z1, sr / 2, "SZARY", nazwa=k) for x, y, z0, z1, sr in p["rury"]]
            if p.get("wywiewka"):
                cz.append(rura(p["wywiewka"]["pkt"], p["wywiewka"]["d"] / 2, "SZARY", n=20, nazwa=k))
            do(p["system"], self.element("IfcPipeSegment", "RIGIDSEGMENT", f"PION-{k}", p["opis"], self.rep(cz), pom=p["pom"], dane=dict(Zrodlo="PW IS wyd. 0")))
            if p.get("obudowa"):
                g = box(*p["obudowa"])
                e = self.element("IfcWall", "PARTITIONING", f"OBUD-{k}", f"Obudowa GK pionu {k}", self.rep([wyciag(g.difference(g.buffer(-13, join_style="mitre")), *p.get("obudowa_z", (0, 2800)), "GK", nazwa="obudowa")]), dane=dict(Zrodlo="PW IS plant.py"), kontener=self.kon["0"])
                self.pset(e, "Pset_WallCommon", IsExternal=False, LoadBearing=False, Reference="GK")
        for k, p in d["kanaly"].items():
            do(p["system"], self.element("IfcDuctSegment", "RIGIDSEGMENT", f"KAN-{k}", p["opis"], self.rep([rura(p["pkt"], p["d"] / 2, "SZARY", n=20, nazwa=k)]), pom=p["pom"], dane=dict(Zrodlo="PW IS wyd. 0", Srednica=int(p["d"]))))
        ins = json.loads((S.PROJEKT / "00_Wejscie/Projekt sanitarny/_generator/inst.json").read_text(encoding="utf-8"))
        strefa = set(self.m.pom) | set(getattr(self.b, "migracja_instalacji", ()))
        for v in ins["vent"]:
            pom = v["pom"].rstrip("S")
            if pom in strefa or getattr(self.b, "zawory_aktualne", False):
                continue
            x, y = v["xy"]
            kon = int(pom[0]) - 1
            z = 2800 if kon == 0 else min(5730, self.b.z_dach(x, y) - self.b.da["grubosc_pion"])
            cz = [toczony(x, y, [(62, z - 40), (82, z - 8), (82, z)], "BIEL", nazwa="zawór")]
            do("WM", self.element("IfcAirTerminal", "DIFFUSER", f"{'N' if v['rodzaj'] == 'nawiew' else 'W'}-{v['pom']}", f"{v['rodzaj']} {v['q']} m³/h", self.rep(cz), pom=pom, dane=dict(Strumien_m3h=int(v["q"]), Przewody=f"{v['rury']} × {v['typ']}", Zrodlo="PW IS wyd. 0")))
        P = przybory()
        for x in ins["fix"]:
            if x["room"] in strefa:
                continue
            rodz = "".join(c for c in x["id"] if not c.isdigit())
            typ, fn = P[rodz]
            poz, rot = self._przybor(x, rodz)
            from .model import swiat
            cz = swiat(fn(), poz, rot)
            kl = {"WASH": ("IfcElectricAppliance", "WASHINGMACHINE"), "FLOORTRAP": ("IfcWasteTerminal", "FLOORTRAP"), "FAUCET": ("IfcValve", "FAUCET")}.get(typ, ("IfcSanitaryTerminal", typ))
            e = self.element(*kl, x["id"], x["opis"], self.rep(cz), pom=x["room"], dane=dict(Zrodlo="PW IS wyd. 0 (inst.json); układ E2/E5 ma pierwszeństwo przy migracji pomieszczenia", Model="nie wybrany — bryła zastępcza", DN=int(x["dn"])))
            do("KS", e)
        for sy, el in S_.items():
            t, n = SYS[sy]
            ist = next((s for s in self.f.by_type("IfcDistributionSystem") if s.Name == n), None)
            if ist is None:
                ist = self.run("system.add_system", self.f, ifc_class="IfcDistributionSystem")
                ist.GlobalId, ist.Name, ist.PredefinedType = guid("sys", n), n, t
            self.run("system.assign_system", self.f, products=el, system=ist)

    def _przybor(self, x, rodz):
        """Tył przyboru do najbliższej ściany pomieszczenia; obrót wg normalnej ściany."""
        p = self.b.pomieszczenia[x["room"]]
        z = 0 if x["room"][0] == "1" else 3230
        if rodz == "WP":
            return (*x["xy"], z), 0
        c = Point(x["xy"])
        naj = None
        K = list(p.exterior.coords)
        for (x1, y1), (x2, y2) in zip(K[:-1], K[1:]):
            L = math.dist((x1, y1), (x2, y2))
            if L < 500:
                continue
            t = max(0, min(1, ((c.x - x1) * (x2 - x1) + (c.y - y1) * (y2 - y1)) / L ** 2))
            q = (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
            d = math.dist(q, (c.x, c.y))
            if naj is None or d < naj[0]:
                n = ((y2 - y1) / L, -(x2 - x1) / L)                         # normalna; zwrot do wnętrza
                if not p.contains(Point(q[0] + n[0] * 50, q[1] + n[1] * 50)):
                    n = (-n[0], -n[1])
                naj = (d, q, n)
        _, q, n = naj
        rot = round(math.degrees(math.atan2(n[0], -n[1])) / 90) * 90 % 360
        if rodz in ("W", "N"):                                               # trzymaj obrys w pomieszczeniu
            pol = 860 if rodz == "W" else 460
            a, b, c_, d = p.bounds
            q = (min(max(q[0], a + pol), c_ - pol), q[1]) if rot in (0, 180) else (q[0], min(max(q[1], b + pol), d - pol))
        return (*q, z), rot

    # ------------------------------------------------------------ zapis
    def zapisz(self, p):
        """Drzwi ukryte D4 powstają ze stolarką (KB-2) — tu wiązane z otworem w ścianie 1.11 | 1.13."""
        e = next((x for x in self.f.by_type("IfcDoor") if x.Tag == "KB-2"), None)
        if e is not None and "D4" in getattr(self, "wolne", {}):
            self.run("feature.add_filling", self.f, opening=self.wolne["D4"], element=e)
            e.OverallWidth, e.OverallHeight, e.OperationType = 800.0, 2200.0, "SINGLE_SWING_RIGHT"
            self.pset(e, "BAG_Otwieranie", Otwieranie="rozwierne do kuchni (S), zawias wsch., ogranicznik 150°, bez klamki (P-45)")
        return super().zapisz(p)
