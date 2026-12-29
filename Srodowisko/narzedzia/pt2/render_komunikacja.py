# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D Cycles GPU dla Komunikacji / Holu 1.02 (Parter, K1).

Spójne w 100% z zatwierdzonymi pomieszczeniami parteru (1.01 Wiatrołap, 1.05 Łazienka, 1.08 WC W9, 1.09/1.10 Salon/Jadalnia)
oraz wszystkimi decyzjami inwestora z 26.12.2026 (P-206, P-215, P-227, P-228, P-230, P-232):
  - Sufit podwieszany GK na +2700 mm w strefie korytarza i wnęki (x 11525..15465, pustka 100 mm) ukrywający całkowicie podciąg Poz-0.2 (+2750 mm).
  - W suficie GK +2700 mm oprawy podtynkowe dark-light K4b–K4d i podtynkowe czujniki MW2/MW6 (K4a w węźle wejścia +2800 mm natynkowa).
  - Lampka nocna ścienna KN-P2 (+300 mm we wnęce przy gabinecie, 2700 K).
  - Osprzęt podtynkowy Simon 55 Line kaszmir w standardzie 12–15,5 cm od ościeża/narożnika: KL27 (11675), PR2/TS02 (14240), PR28 (15095), GN2, GN60.
  - Posadzka: panele dąb P3 w całym holu od portalu x = 11525, dłuższą krawędzią do gresu P1 120×60 (P-316). Układ paneli z komunikacja.py (deski.json).
  - Ściany ciepły tynk/farba NCS S 1502-Y50R (#ECE5DC), drzwi supermat kaszmir z klamkami stal szczotkowana PVD.
  - Przeszklona ścianka loftowa E06 do wiatrołapu 1.01 (z widocznym zaoblonym dębem F2 za szkłem) oraz dębowe schody ZS w tle.

Uruchomienie:
  PYTHONPATH=Srodowisko/narzedzia python Srodowisko/narzedzia/pt2/komunikacja.py          (zapisuje Srodowisko/_build/komunikacja/deski.json)
  blender -b --factory-startup -P Srodowisko/narzedzia/pt2/render_komunikacja.py -- --s 128 --w 1920
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "02_Kondygnacje" / "01_Parter" / "1.02_Komunikacja" / "02_wnetrze"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MM = 0.001

# Geometria 1.02 z modelu (budynek.yaml + komunikacja.py, mm)
H = 2800          # strop monolityczny w strefie dziennej / wejściu (x < 11525)
H_GK = 2700       # sufit podwieszany GK w korytarzu i wnęce (P-232 — kryje podciąg Poz-0.2 +2750!)
Y_S = -9885       # ściana południowa holu (WC + sypialnia)
Y_N = -8574       # ściana północna głównego korytarza (pralnia)
Y_WN_N = -7624    # ściana północna wnęki przy gabinecie 1.04
X_W = 11525       # granica holu z węzłem wejściowym (portal sufitu GK / E06 / schody)
X_WN_W = 13915    # zachodnia ściana wnęki przy gabinecie (SW12)
OBROT_DESKI = 0   # włókna mapy oak_veneer_01 biegną wzdłuż V, panele wzdłuż Y
X_E = 15465       # wschodnia ściana holu (drzwi do łazienki 1.05)


# ====================================================================== 1. Materiały PBR (identyczne DNA jak 1.05/1.08/1.01)
def rgb(h):
    h = h.lstrip("#")
    return tuple((int(h[i:i + 2], 16) / 255.0) ** 2.2 for i in (0, 2, 4)) + (1.0,)


def temp(k):
    t = k / 100.0
    r = 1.0 if t <= 66 else max(0.0, min(1.0, 1.292936 * (t - 60) ** -0.1332047592))
    g = max(0.0, min(1.0, 0.3900815787 * math.log(t) - 0.6318414438)) if t <= 66 else max(0.0, min(1.0, 1.129891 * (t - 60) ** -0.0755148492))
    b = 1.0 if t >= 66 else (0.0 if t <= 19 else max(0.0, min(1.0, 0.5432067891 * math.log(t - 10) - 1.196254089)))
    return (r ** 2.2, g ** 2.2, b ** 2.2)


class Mat:
    def __init__(self, nazwa):
        self.m = bpy.data.materials.new(nazwa)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.nt.nodes.clear()
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.bsdf = self.nt.nodes.new("ShaderNodeBsdfPrincipled")
        self.nt.links.new(self.bsdf.outputs["BSDF"], self.out.inputs["Surface"])

    def n(self, typ, **kw):
        o = self.nt.nodes.new(typ)
        for k, v in kw.items():
            if hasattr(o, k):
                setattr(o, k, v)
            elif k in o.inputs:
                o.inputs[k].default_value = v
        return o

    def l(self, a, b):
        self.nt.links.new(a, b)

    def ao(self, base_out, sil=0.18, dist=0.22):
        ao = self.n("ShaderNodeAmbientOcclusion", samples=16, Distance=dist)
        self.l(base_out, ao.inputs["Color"])
        dark = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY", Factor=sil)
        self.l(base_out, dark.inputs[6])
        self.l(ao.outputs["Color"], dark.inputs[7])
        return dark.outputs[2]


def gres_120x60(nazwa, k1, k2, fuga_kol, szorst=0.40):
    m = Mat(nazwa)
    tc = m.n("ShaderNodeTexCoord")
    mp = m.n("ShaderNodeMapping")
    m.l(tc.outputs["Object"], mp.inputs["Vector"])
    sep = m.n("ShaderNodeSeparateXYZ")
    m.l(mp.outputs["Vector"], sep.inputs["Vector"])
    comb = m.n("ShaderNodeCombineXYZ")
    m.l(sep.outputs["X"], comb.inputs["X"])
    m.l(sep.outputs["Y"], comb.inputs["Y"])
    br = m.n(
        "ShaderNodeTexBrick",
        offset=0.0,
        **{"Scale": 1.0, "Mortar Size": 0.0025, "Mortar Smooth": 0.12, "Brick Width": 1.20, "Row Height": 0.60},
    )
    br.inputs["Color1"].default_value = rgb(k1)
    br.inputs["Color2"].default_value = rgb(k2)
    br.inputs["Mortar"].default_value = rgb(fuga_kol)
    m.l(comb.outputs["Vector"], br.inputs["Vector"])
    ns = m.n("ShaderNodeTexNoise", Scale=6.5, Detail=8.0, Roughness=0.62)
    m.l(mp.outputs["Vector"], ns.inputs["Vector"])
    ns2 = m.n("ShaderNodeTexNoise", Scale=1.6, Detail=5.0, Roughness=0.58)
    m.l(mp.outputs["Vector"], ns2.inputs["Vector"])
    cr = m.n("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.25
    cr.color_ramp.elements[0].color = rgb(k2)
    cr.color_ramp.elements[1].position = 0.78
    cr.color_ramp.elements[1].color = rgb(k1)
    m.l(ns2.outputs["Fac"], cr.inputs["Fac"])
    mix_k = m.n("ShaderNodeMix", data_type="RGBA", Factor=0.62)
    m.l(br.outputs["Color"], mix_k.inputs[6])
    m.l(cr.outputs["Color"], mix_k.inputs[7])
    mix_f = m.n("ShaderNodeMix", data_type="RGBA")
    m.l(br.outputs["Fac"], mix_f.inputs["Factor"])
    m.l(mix_k.outputs[2], mix_f.inputs[6])
    mix_f.inputs[7].default_value = rgb(fuga_kol)
    m.l(m.ao(mix_f.outputs[2], 0.14, 0.28), m.bsdf.inputs["Base Color"])
    rm = m.n("ShaderNodeMapRange", **{"From Min": 0.2, "From Max": 0.8, "To Min": szorst - 0.06, "To Max": szorst + 0.08})
    m.l(ns.outputs["Fac"], rm.inputs["Value"])
    m.l(rm.outputs["Result"], m.bsdf.inputs["Roughness"])
    bp = m.n("ShaderNodeBump", Strength=0.045, Distance=0.002)
    m.l(br.outputs["Fac"], bp.inputs["Height"])
    m.l(bp.outputs["Normal"], m.bsdf.inputs["Normal"])
    return m.m


def drewno(nazwa, hex_kol, os_="z", szorst=0.40):
    m = Mat(nazwa)
    tc = m.n("ShaderNodeTexCoord")
    mp = m.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (12.0, 12.0, 1.4) if os_ == "z" else ((1.4, 12.0, 12.0) if os_ == "x" else (12.0, 1.4, 12.0))
    m.l(tc.outputs["Object"], mp.inputs["Vector"])
    wv = m.n(
        "ShaderNodeTexWave",
        wave_type="BANDS",
        bands_direction="X" if os_ != "x" else "Y",
        **{"Scale": 2.6, "Distortion": 5.2, "Detail": 5.5, "Detail Scale": 1.6, "Detail Roughness": 0.58},
    )
    m.l(mp.outputs["Vector"], wv.inputs["Vector"])
    ns = m.n("ShaderNodeTexNoise", Scale=10.0, Detail=6.0, Roughness=0.6)
    m.l(mp.outputs["Vector"], ns.inputs["Vector"])
    c0 = rgb(hex_kol)
    c_dk = tuple(c0[i] * 0.66 for i in range(3)) + (1.0,)
    c_lt = tuple(min(1.0, c0[i] * 1.15) for i in range(3)) + (1.0,)
    cr = m.n("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.20
    cr.color_ramp.elements[0].color = c_dk
    e1 = cr.color_ramp.elements.new(0.54)
    e1.color = c0
    cr.color_ramp.elements[2].position = 0.86
    cr.color_ramp.elements[2].color = c_lt
    m.l(wv.outputs["Fac"], cr.inputs["Fac"])
    m.l(m.ao(cr.outputs["Color"], 0.22, 0.24), m.bsdf.inputs["Base Color"])
    rm = m.n("ShaderNodeMapRange", **{"From Min": 0.2, "From Max": 0.8, "To Min": szorst - 0.06, "To Max": szorst + 0.08})
    m.l(ns.outputs["Fac"], rm.inputs["Value"])
    m.l(rm.outputs["Result"], m.bsdf.inputs["Roughness"])
    bp = m.n("ShaderNodeBump", Strength=0.045, Distance=0.0015)
    m.l(wv.outputs["Fac"], bp.inputs["Height"])
    m.l(bp.outputs["Normal"], m.bsdf.inputs["Normal"])
    return m.m


def panel_p3(nazwa):
    """Dąb z map Poly Haven CC0 (oak_veneer_01), włókna wzdłuż Y; każdy panel ma własne przesunięcie i odcień."""
    m = Mat(nazwa)
    kat = ROOT / "Srodowisko/biblioteka/zewnetrzne/polyhaven/oak_veneer_01"
    los = m.n("ShaderNodeObjectInfo")
    mn = m.n("ShaderNodeVectorMath", operation="SCALE")
    prz = m.n("ShaderNodeCombineXYZ")
    for i, w in enumerate((7.31, 13.7, 0.0)):
        q = m.n("ShaderNodeMath", operation="MULTIPLY")
        q.inputs[1].default_value = w
        m.l(los.outputs["Random"], q.inputs[0])
        m.l(q.outputs[0], prz.inputs[i])
    geo = m.n("ShaderNodeNewGeometry")
    dod = m.n("ShaderNodeVectorMath", operation="ADD")
    m.l(geo.outputs["Position"], dod.inputs[0])
    m.l(prz.outputs[0], dod.inputs[1])
    mp = m.n("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(OBROT_DESKI))
    mp.inputs["Scale"].default_value = (0.8, 0.8, 0.8)
    m.l(dod.outputs[0], mp.inputs["Vector"])

    def mapa(typ):
        t = m.n("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(kat / f"oak_veneer_01_{typ}_2k.jpg"), check_existing=True)
        t.image.colorspace_settings.name = "sRGB" if typ == "diff" else "Non-Color"
        m.l(mp.outputs[0], t.inputs["Vector"])
        return t.outputs["Color"]

    ton = m.n("ShaderNodeHueSaturation")
    ton.inputs["Saturation"].default_value = 0.76
    odc = m.n("ShaderNodeMapRange", **{"To Min": 0.95, "To Max": 1.22})
    m.l(los.outputs["Random"], odc.inputs["Value"])
    m.l(odc.outputs["Result"], ton.inputs["Value"])
    m.l(mapa("diff"), ton.inputs["Color"])
    m.l(m.ao(ton.outputs[0], 0.18, 0.24), m.bsdf.inputs["Base Color"])
    rm = m.n("ShaderNodeMapRange", **{"To Min": 0.36, "To Max": 0.60})
    m.l(mapa("rough"), rm.inputs["Value"])
    m.l(rm.outputs["Result"], m.bsdf.inputs["Roughness"])
    return m.m


def tynk(nazwa, hex_kol, szorst=0.72, ao_s=0.16):
    m = Mat(nazwa)
    tc = m.n("ShaderNodeTexCoord")
    ns = m.n("ShaderNodeTexNoise", Scale=45.0, Detail=6.0, Roughness=0.7)
    m.l(tc.outputs["Object"], ns.inputs["Vector"])
    col_n = m.n("ShaderNodeRGB")
    col_n.outputs[0].default_value = rgb(hex_kol)
    m.l(m.ao(col_n.outputs[0], ao_s, 0.30), m.bsdf.inputs["Base Color"])
    m.bsdf.inputs["Roughness"].default_value = szorst
    bp = m.n("ShaderNodeBump", Strength=0.014, Distance=0.001)
    m.l(ns.outputs["Fac"], bp.inputs["Height"])
    m.l(bp.outputs["Normal"], m.bsdf.inputs["Normal"])
    return m.m


def lakier(nazwa, hex_kol, szorst=0.38, powl=0.0, ao_s=0.14):
    m = Mat(nazwa)
    col_n = m.n("ShaderNodeRGB")
    col_n.outputs[0].default_value = rgb(hex_kol)
    m.l(m.ao(col_n.outputs[0], ao_s, 0.22) if ao_s > 0 else col_n.outputs[0], m.bsdf.inputs["Base Color"])
    m.bsdf.inputs["Roughness"].default_value = szorst
    if powl and "Coat Weight" in m.bsdf.inputs:
        m.bsdf.inputs["Coat Weight"].default_value = powl
    return m.m


def metal(nazwa, hex_kol, szorst=0.24, met=0.96):
    m = Mat(nazwa)
    tc = m.n("ShaderNodeTexCoord")
    mp = m.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (4.0, 4.0, 35.0)
    m.l(tc.outputs["Object"], mp.inputs["Vector"])
    ns = m.n("ShaderNodeTexNoise", Scale=8.0, Detail=5.0)
    m.l(mp.outputs["Vector"], ns.inputs["Vector"])
    m.bsdf.inputs["Base Color"].default_value = rgb(hex_kol)
    m.bsdf.inputs["Metallic"].default_value = met
    rm = m.n("ShaderNodeMapRange", **{"From Min": 0.25, "From Max": 0.75, "To Min": max(0.08, szorst - 0.04), "To Max": szorst + 0.05})
    m.l(ns.outputs["Fac"], rm.inputs["Value"])
    m.l(rm.outputs["Result"], m.bsdf.inputs["Roughness"])
    return m.m


def szklo_loft(nazwa):
    m = Mat(nazwa)
    m.bsdf.inputs["Base Color"].default_value = (0.95, 0.98, 0.97, 1.0)
    m.bsdf.inputs["Roughness"].default_value = 0.02
    m.bsdf.inputs["IOR"].default_value = 1.50
    if "Transmission Weight" in m.bsdf.inputs:
        m.bsdf.inputs["Transmission Weight"].default_value = 0.94
    m.bsdf.inputs["Alpha"].default_value = 0.14
    return m.m


def obraz_canvas(nazwa):
    """Surowe teksturowane płótno lniane tła obrazu Japandi (ciepły kredowy len)."""
    m = Mat(nazwa)
    tc = m.n("ShaderNodeTexCoord")
    ns = m.n("ShaderNodeTexNoise", Scale=160.0, Detail=8.0, Roughness=0.7)
    m.l(tc.outputs["Generated"], ns.inputs["Vector"])
    wv = m.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z", Scale=95.0, Distortion=0.8, Detail=2.0)
    m.l(tc.outputs["Generated"], wv.inputs["Vector"])
    col_n = m.n("ShaderNodeRGB")
    col_n.outputs[0].default_value = rgb("EAE3D7")
    m.l(m.ao(col_n.outputs[0], 0.14, 0.08), m.bsdf.inputs["Base Color"])
    m.bsdf.inputs["Roughness"].default_value = 0.88
    bp = m.n("ShaderNodeBump", Strength=0.04, Distance=0.0015)
    m.l(wv.outputs["Fac"], bp.inputs["Height"])
    m.l(bp.outputs["Normal"], m.bsdf.inputs["Normal"])
    return m.m


def emisja(nazwa, kol, moc):
    m = Mat(nazwa)
    em = m.n("ShaderNodeEmission", Strength=moc)
    em.inputs["Color"].default_value = kol + (1.0,)
    m.l(em.outputs["Emission"], m.out.inputs["Surface"])
    return m.m


def materialy(pora):
    noc = pora == "noc"
    return {
        "gres_p1":   gres_120x60("GresP1_Hol", "DFD6C8", "D6CDBE", "C2B8A9", szorst=0.40),
        "panel_p3":  panel_p3("P3_PanelDab"),
        "fuga_p3":   lakier("FugaDeski", "4A3726", szorst=0.8),
        "sciana":    tynk("ScianaHol_Kaszmir", "ECE5DC", szorst=0.72, ao_s=0.18),
        "sufit":     tynk("SufitMonolit", "F4F1EC", szorst=0.76, ao_s=0.14),
        "cokol":     lakier("CokolKaszmir", "DDD4C8", szorst=0.46),
        "drzwi":     lakier("DrzwiKaszmir", "D5CCC0", szorst=0.46, ao_s=0.16),
        "dab":       drewno("F2_DabFornir", "BE976B", "z", 0.40),
        "dab_poz":   drewno("F2_DabPoziom", "BE976B", "x", 0.40),
        "stal_pvd":  metal("StalSzczotkPVD", "C4C1B9", szorst=0.22, met=0.97),
        "stal_cz":   metal("SlusarkaLoft", "27282A", szorst=0.34, met=0.88),
        "szklo":     szklo_loft("SzkloLoft"),
        "osprzet":   lakier("Simon55Kaszmir", "DDD5C8", szorst=0.38),
        "osprzet_wn": lakier("Simon55Wnetrze", "C4BAA9", szorst=0.48),
        "oprawa":    lakier("OprawaBialyMat", "F1EEE9", szorst=0.44),
        "czujnik":   lakier("CzujnikBialyMat", "EFECE7", szorst=0.46),
        "tuba_wn":   lakier("TubaDarkLight", "2A2A2C", szorst=0.55, ao_s=0.0),
        "obraz":     obraz_canvas("ObrazJapandi"),
        "obraz_gl":  tynk("ObrazRelief_Glina", "B9A58E", szorst=0.80, ao_s=0.14),
        "obraz_pi":  tynk("ObrazRelief_Piasek", "CFC1AF", szorst=0.82, ao_s=0.12),
        "obraz_gr":  tynk("ObrazRelief_Taupe", "7E7062", szorst=0.78, ao_s=0.10),
        "tuba_led":  emisja("TubaK4_ON", temp(3000), 22.0 if not noc else 0.0),
        "tuba_off":  lakier("TubaK4_OFF", "3A3937", szorst=0.50),
        "kn_led":    emisja("KN_P2_ON", temp(2700), 22.0 if noc else (9.0 if pora == "wieczor" else 0.6)),
        "schody_led": emisja("Schody_J2", temp(2700), 8.0 if noc else (8.0 if pora == "wieczor" else 1.5)),
        "niebo":     emisja("SwiatloZewn", temp(5200), 6.0 if pora == "dzien" else 0.08),
    }


# ====================================================================== 2. Prymitywy
def _wygladz(o):
    for p in o.data.polygons:
        p.use_smooth = True


def box(name, b, m, bevel=1.2, seg=2):
    x0, y0, z0, x1, y1, z1 = b
    bpy.ops.mesh.primitive_cube_add(
        size=1,
        location=((x0 + x1) / 2000.0, (y0 + y1) / 2000.0, (z0 + z1) / 2000.0),
    )
    o = bpy.context.active_object
    o.name = name
    o.scale = ((x1 - x0) / 1000.0, (y1 - y0) / 1000.0, (z1 - z0) / 1000.0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel and min(x1 - x0, y1 - y0, z1 - z0) > 4 * bevel:
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width = bevel * MM
        bv.segments = seg
        bv.limit_method = "NONE"
    o.data.materials.append(m)
    return o


def deska(name, pts, m, fuga=0.5):
    """Deska z wielokąta [mm], wierzch na ±0, krawędzie fazowane 0,4 mm."""
    x, y = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new(((a - x) * MM, (b - y) * MM, 0)) for a, b in pts])
    f.normal_update()
    if f.normal.z < 0:
        f.normal_flip()
    bmesh.ops.inset_region(bm, faces=[f], thickness=fuga * MM, depth=0)
    for e in [q for q in bm.faces if q is not f]:
        for v in e.verts:
            if v not in f.verts:
                v.co.z = -0.8 * MM
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.location = (x * MM, y * MM, 0)
    o.data.materials.append(m)
    bpy.context.scene.collection.objects.link(o)
    return o


def walec(name, c, r, a0, a1, m, os_="z", seg=32):
    dl = abs(a1 - a0)
    mid = (a0 + a1) / 2.0
    if os_ == "z":
        loc, rot = (c[0], c[1], mid), (0, 0, 0)
    elif os_ == "x":
        loc, rot = (mid, c[0], c[1]), (0, math.radians(90), 0)
    else:
        loc, rot = (c[0], mid, c[1]), (math.radians(90), 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=seg, radius=r * MM, depth=dl * MM,
        location=tuple(v * MM for v in loc), rotation=rot,
    )
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(m)
    _wygladz(o)
    return o


def drzwi_komplet(nm, orient, c0, c1, lico, strona_hol, klamka_przy_c0, M_, wc_lock=False):
    """Bezprzylgowe / minimalistyczne drzwi 80×205 w kaszmirze supermat z klamką stal szczotkowana PVD (ZERO nakładania narożników)."""
    zh = 2080
    fw = 52   # szerokość opaski ościeżnicy
    fg = 14   # występ opaski w stronę holu
    sh = strona_hol  # +1 lub -1 kierunek w stronę holu

    if orient == "H":  # ściana równoległa do X (c0..c1 w X, lico w Y)
        y_op0 = min(lico, lico + sh * fg)
        y_op1 = max(lico, lico + sh * fg)
        y_gl0 = min(lico - sh * 90, lico)
        y_gl1 = max(lico - sh * 90, lico)
        y_sk0 = min(lico - sh * 10, lico - sh * 52)
        y_sk1 = max(lico - sh * 10, lico - sh * 52)
        # Opaski (pionowe kończą się dokładnie pod poziomym nadprożem zh - 38 -> zero Z-fightingu!)
        box(f"{nm}_oscL", (c0 - fw, y_op0, 0, c0 + 38, y_op1, zh - 38), M_["drzwi"], bevel=1.5)
        box(f"{nm}_oscP", (c1 - 38, y_op0, 0, c1 + fw, y_op1, zh - 38), M_["drzwi"], bevel=1.5)
        box(f"{nm}_oscG", (c0 - fw, y_op0, zh - 38, c1 + fw, y_op1, zh + fw), M_["drzwi"], bevel=1.5)
        # Futryna wewnętrzna w grubości muru (kryje szczelinę w ościeżu)
        box(f"{nm}_glL", (c0, y_gl0, 0, c0 + 38, y_gl1, zh - 38), M_["drzwi"], bevel=0.5)
        box(f"{nm}_glP", (c1 - 38, y_gl0, 0, c1, y_gl1, zh - 38), M_["drzwi"], bevel=0.5)
        box(f"{nm}_glG", (c0, y_gl0, zh - 38, c1, y_gl1, zh), M_["drzwi"], bevel=0.5)
        # Skrzydło drzwiowe (3 mm szczelina montażowa)
        box(f"{nm}_skrz", (c0 + 41, y_sk0, 10, c1 - 41, y_sk1, zh - 41), M_["drzwi"], bevel=1.6)
        kx = (c0 + 96) if klamka_przy_c0 else (c1 - 96)
        k_dir = 1 if klamka_przy_c0 else -1
        y_face = lico - sh * 10
        walec(f"{nm}_roz", (kx, 1020), 24, y_face, y_face + sh * 8, M_["stal_pvd"], os_="y")
        walec(f"{nm}_trz", (kx, 1020), 8, y_face + sh * 6, y_face + sh * 48, M_["stal_pvd"], os_="y")
        x_h0, x_h1 = sorted((kx - k_dir * 10, kx + k_dir * 116))
        box(f"{nm}_kl", (x_h0, min(y_face + sh * 42, y_face + sh * 56), 1012, x_h1, max(y_face + sh * 42, y_face + sh * 56), 1028), M_["stal_pvd"], bevel=2.5)
        if wc_lock:
            walec(f"{nm}_wcr", (kx, 940), 20, y_face, y_face + sh * 7, M_["stal_pvd"], os_="y")
    else:  # ściana równoległa do Y (c0..c1 w Y, lico w X)
        x_op0 = min(lico, lico + sh * fg)
        x_op1 = max(lico, lico + sh * fg)
        x_gl0 = min(lico - sh * 90, lico)
        x_gl1 = max(lico - sh * 90, lico)
        x_sk0 = min(lico - sh * 10, lico - sh * 52)
        x_sk1 = max(lico - sh * 10, lico - sh * 52)
        box(f"{nm}_oscL", (x_op0, c0 - fw, 0, x_op1, c0 + 38, zh - 38), M_["drzwi"], bevel=1.5)
        box(f"{nm}_oscP", (x_op0, c1 - 38, 0, x_op1, c1 + fw, zh - 38), M_["drzwi"], bevel=1.5)
        box(f"{nm}_oscG", (x_op0, c0 - fw, zh - 38, x_op1, c1 + fw, zh + fw), M_["drzwi"], bevel=1.5)
        box(f"{nm}_glL", (x_gl0, c0, 0, x_gl1, c0 + 38, zh - 38), M_["drzwi"], bevel=0.5)
        box(f"{nm}_glP", (x_gl0, c1 - 38, 0, x_gl1, c1, zh - 38), M_["drzwi"], bevel=0.5)
        box(f"{nm}_glG", (x_gl0, c0, zh - 38, x_gl1, c1, zh), M_["drzwi"], bevel=0.5)
        box(f"{nm}_skrz", (x_sk0, c0 + 41, 10, x_sk1, c1 - 41, zh - 41), M_["drzwi"], bevel=1.6)
        ky = (c0 + 96) if klamka_przy_c0 else (c1 - 96)
        k_dir = 1 if klamka_przy_c0 else -1
        x_face = lico - sh * 10
        walec(f"{nm}_roz", (ky, 1020), 24, x_face, x_face + sh * 8, M_["stal_pvd"], os_="x")
        walec(f"{nm}_trz", (ky, 1020), 8, x_face + sh * 6, x_face + sh * 48, M_["stal_pvd"], os_="x")
        y_h0, y_h1 = sorted((ky - k_dir * 10, ky + k_dir * 116))
        box(f"{nm}_kl", (min(x_face + sh * 42, x_face + sh * 56), y_h0, 1012, max(x_face + sh * 42, x_face + sh * 56), y_h1, 1028), M_["stal_pvd"], bevel=2.5)
        if wc_lock:
            walec(f"{nm}_wcr", (ky, 940), 20, x_face, x_face + sh * 7, M_["stal_pvd"], os_="x")


# ====================================================================== 3. Architektura 1.02 + kontekst 1.01 i 1.10
def architektura(M_):
    # Gres P1 do portalu, dalej panele P3 (P-316); profil T 25 na dylatacji i pod skrzydłami drzwi
    box("Posadzka_P1", (5600, -13500, -30, X_W, -4800, 0), M_["gres_p1"], bevel=0)
    box("Podklad_P3", (X_W, -10100, -30, 15800, -7300, -2), M_["fuga_p3"], bevel=0)
    P3 = json.loads((ROOT / "Srodowisko/_build/komunikacja/deski.json").read_text("utf8"))
    for i, pts in enumerate(P3["deski"]):
        deska(f"P3_{i:02d}", pts, M_["panel_p3"])
    for i, (x0, y0, x1, y1) in enumerate(P3["profile"]):
        box(f"Profil_{i}", (x0, y0, -2, x1, y1, 1.5), M_["stal_pvd"], bevel=0)
    # Strop monolityczny +2800 mm (otwór nad schodami pozostawiony otwarty na klatkę — ZERO nakładania!)
    box("Sufit_Hol_i_Jadalnia", (9880, -13500, H, 15800, -4800, H + 180), M_["sufit"], bevel=0)
    box("Sufit_Jadalnia_W", (5600, -13500, H, 9880, -9580, H + 180), M_["sufit"], bevel=0)
    box("Sufit_Klatka_Gora", (5600, -9600, H + 2800, 9920, -8540, H + 2980), M_["sufit"], bevel=0)
    box("Sciana_Klatka_N", (5600, -8560, 0, 9900, -8320, H + 2800), M_["sciana"], bevel=0)
    box("Sciana_Klatka_W", (5500, -13500, 0, 5720, -8300, H + 2800), M_["sciana"], bevel=0)

    # SUFIT PODWIESZANY GK +2700 mm (P-232: gładka jednolita płaszczyzna w korytarzu i wnęce, całkowicie kryje podciąg Poz-0.2!)
    # Na linii portalu wejściowego x = 11525 czysty uskok pionowy 10 cm (+2700 -> +2800 mm); bevel=0 dla idealnie gładkiego styku z wnęką.
    box("Sufit_GK_Hol", (X_W, Y_S + 0.5, H_GK, X_E - 0.5, Y_N, H - 0.5), M_["sufit"], bevel=0)
    box("Sufit_GK_Wneka", (X_WN_W + 0.5, Y_N, H_GK, X_E - 0.5, Y_WN_N - 0.5, H - 0.5), M_["sufit"], bevel=0)

    # --- ŚCIANA POŁUDNIOWA HOLU (y = Y_S = -9885, x = 11525 .. 15465): drzwi D-WC (12440..13360) i D-1.07 (14360..15280)
    box("Sc_S_1", (11525, Y_S - 135, 0, 12440, Y_S, H), M_["sciana"], bevel=1.0)
    box("Sc_S_nadWC", (12440, Y_S - 135, 2080, 13360, Y_S, H), M_["sciana"], bevel=0.5)
    box("Sc_S_2", (13360, Y_S - 135, 0, 14360, Y_S, H), M_["sciana"], bevel=1.0)
    box("Sc_S_nad107", (14360, Y_S - 135, 2080, 15280, Y_S, H), M_["sciana"], bevel=0.5)
    box("Sc_S_3", (15280, Y_S - 135, 0, X_E, Y_S, H), M_["sciana"], bevel=1.0)
    # Narożnik ściany zachodniej WC (od strony jadalni/salonu — kończy się dokładnie na Y_S - 135 -> zero Z-fightingu!)
    box("Sc_WC_W_zewn", (11525, -11800, 0, 11675, Y_S - 135, H), M_["sciana"], bevel=1.5)
    # Tło za drzwiami WC i sypialni (odsunięte o 5 mm od lica muru)
    box("Tlo_WC_Syp", (11680, -10800, 0, X_E - 5, Y_S - 140, H), M_["sciana"], bevel=0)

    # --- ŚCIANA PÓŁNOCNA GŁÓWNEGO HOLU (y = Y_N = -8574, x = 11525 .. 13915): drzwi D-1.03 (12620..13540)
    box("Sc_N_1", (11525, Y_N, 0, 12620, Y_N + 255, H), M_["sciana"], bevel=1.0)
    box("Sc_N_nad103", (12620, Y_N, 2080, 13540, Y_N + 255, H), M_["sciana"], bevel=0.5)
    box("Sc_N_2", (13540, Y_N, 0, X_WN_W - 240, Y_N + 255, H), M_["sciana"], bevel=1.0)
    box("Tlo_Pralnia", (11525, Y_N + 260, 0, X_WN_W - 245, -6500, H), M_["sciana"], bevel=0)

    # --- WNĘKA PRZY GABINECIE 1.04 (x = 13915 .. 15465, y = -8574 .. -7624)
    box("Sc_WN_W", (X_WN_W - 240, Y_N, 0, X_WN_W, Y_WN_N + 255, H), M_["sciana"], bevel=1.0)
    # Północna ściana wnęki: drzwi D-1.04 (14020..14940)
    box("Sc_WN_N1", (X_WN_W, Y_WN_N, 0, 14020, Y_WN_N + 255, H), M_["sciana"], bevel=1.0)
    box("Sc_WN_nad104", (14020, Y_WN_N, 2080, 14940, Y_WN_N + 255, H), M_["sciana"], bevel=0.5)
    box("Sc_WN_N2", (14940, Y_WN_N, 0, X_E, Y_WN_N + 255, H), M_["sciana"], bevel=1.0)
    box("Tlo_Gabinet", (X_WN_W, Y_WN_N + 260, 0, X_E - 5, -6400, H), M_["sciana"], bevel=0)

    # --- ŚCIANA WSCHODNIA HOLU (x = X_E = 15465, y = -9885 .. -7624): drzwi D-1.05 (y = -9249 .. -8329)
    box("Sc_E_1", (X_E, Y_S - 135, 0, X_E + 140, -9249, H), M_["sciana"], bevel=1.0)
    box("Sc_E_nad105", (X_E, -9249, 2080, X_E + 140, -8329, H), M_["sciana"], bevel=0.5)
    box("Sc_E_2", (X_E, -8329, 0, X_E + 140, Y_WN_N + 255, H), M_["sciana"], bevel=1.0)
    box("Tlo_Lazienka", (X_E + 150, Y_S - 135, 0, X_E + 900, Y_WN_N, H), M_["sciana"], bevel=0)

    # --- DYSKRETNE COKOŁY PRZYPODŁOGOWE 65 mm (kolor ciepłego kaszmiru)
    ch, cg = 65, 11
    for nm, b in [
        ("Cok_S1", (11525, Y_S, 0, 12388, Y_S + cg, ch)),
        ("Cok_S2", (13412, Y_S, 0, 14308, Y_S + cg, ch)),
        ("Cok_S3", (15332, Y_S, 0, X_E, Y_S + cg, ch)),
        ("Cok_N1", (11525, Y_N - cg, 0, 12568, Y_N, ch)),
        ("Cok_N2", (13592, Y_N - cg, 0, X_WN_W, Y_N, ch)),
        ("Cok_WNW", (X_WN_W, Y_N, 0, X_WN_W + cg, Y_WN_N, ch)),
        ("Cok_WNN", (14992, Y_WN_N - cg, 0, X_E, Y_WN_N, ch)),
        ("Cok_E1", (X_E - cg, Y_S, 0, X_E, -9301, ch)),
        ("Cok_E2", (X_E - cg, -8277, 0, X_E, Y_WN_N, ch)),
    ]:
        box(nm, b, M_["cokol"], bevel=1.0)

    # --- 5 DRZWI HOLU (kaszmir supermat + klamki stal szczotkowana PVD!)
    drzwi_komplet("D_WC",   "H", 12440, 13360, Y_S,    +1, True,  M_, wc_lock=True)   # zawiasy E (13305), klamka W!
    drzwi_komplet("D_107",  "H", 14360, 15280, Y_S,    +1, True,  M_, wc_lock=False)  # zawiasy E (15225), klamka W!
    drzwi_komplet("D_103",  "H", 12620, 13540, Y_N,    -1, True,  M_, wc_lock=False)  # zawiasy E (13485), klamka W!
    drzwi_komplet("D_104",  "H", 14020, 14940, Y_WN_N, -1, False, M_, wc_lock=False)  # zawiasy W (14075), klamka E!
    drzwi_komplet("D_105",  "V", -9249, -8329, X_E,    -1, True,  M_, wc_lock=True)   # zawiasy N (-8384), klamka S!

    # Niski dyskretny magnetyczny odbojnik na posadzce dla skrzydła D-WC (otwarcie 180°, P-206!)
    walec("Odbojnik_DWC", (14080, Y_S + 55), 16, 0, 26, M_["stal_pvd"], os_="z", seg=24)

    # --- ŚCIANKA LOFTOWA E06 (y = -8319..-8269, x = 9900..11525) + KONTEKST WIATROŁAPU 1.01
    y_l0, y_l1 = -8319, -8269
    # Pionowe profile ślusarki loftowej (32×50 mm): 9900, 10511 (podział na fix + drzwi 95 cm), 11493
    for idx, xl in enumerate((9900, 10511, 11493)):
        box(f"Loft_sl_{idx}", (xl, y_l0, 0, xl + 32, y_l1, H), M_["stal_cz"], bevel=1.0)
    # Poziome ramy i szprosy (1:1 z zatwierdzonym wiatrołapem 1.01!)
    for idx, (za, zb) in enumerate([(0, 28), (H - 32, H), (700, 722), (1400, 1422), (2100, 2122)]):
        box(f"Loft_szp_{idx}", (9932, y_l0 + 4, za, 11493, y_l1 - 4, zb), M_["stal_cz"], bevel=0.8)
    # Szyby loftowe
    box("Loft_szyba_fix", (9932, y_l0 + 21, 28, 10511, y_l0 + 29, H - 32), M_["szklo"], bevel=0)
    box("Loft_szyba_drz", (10543, y_l0 + 21, 28, 11493, y_l0 + 29, H - 32), M_["szklo"], bevel=0)
    # Smukły czarny pochwyt drzwi loftowych (po obu stronach)
    box("Loft_pochw_S", (10578, y_l0 - 34, 900, 10594, y_l0 - 16, 1260), M_["stal_cz"], bevel=2.0)
    box("Loft_pochw_N", (10578, y_l1 + 16, 900, 10594, y_l1 + 34, 1260), M_["stal_cz"], bevel=2.0)

    # Kontekst za ścianką loftową (Wiatrołap 1.01: ściany + dębowa szafa E12a/b widoczna przez szkło!)
    box("Wiatrolap_ScE", (11525, -8268, 0, 11720, -4800, H), M_["sciana"], bevel=0)
    box("Wiatrolap_ScW", (9000, -8268, 0, 9150, -4800, H), M_["sciana"], bevel=0)
    box("Wiatrolap_ScN", (9000, -4900, 0, 11720, -4750, H), M_["sciana"], bevel=0)
    box("Wiatrolap_SzafaDab", (9160, -7850, 0, 9910, -5600, H - 15), M_["dab"], bevel=8.0)
    box("Wiatrolap_OknoSw", (9950, -4920, 200, 11100, -4905, 2250), M_["niebo"], bevel=0)

    # --- KONTEKST STREFY DZIENNEJ (Schody dębowe ZS + Jadalnia 1.10 z oknem O6 HS na południu!)
    # Bok schodów w dębie F2 + 15 stopni dębowych (wejście z E x=9882 w kierunku W!)
    box("Schody_bok_S", (5722, -9612, 0, 9882, -9568, 200), M_["dab"], bevel=1.5)
    for st in range(15):
        x_a = 9882 - (st + 1) * 260
        x_b = 9882 - st * 260
        z_t = (st + 1) * 190
        if z_t > H + 100:
            break
        box(f"Stop_pod_{st}", (x_b - 22, -9560, z_t - 190, x_b, -8578, z_t - 40), M_["sufit"], bevel=0.5)
        box(f"Stop_trep_{st}", (x_a - 15, -9565, z_t - 40, x_b + 12, -8578, z_t), M_["dab_poz"], bevel=2.5)
        box(f"Stop_led_{st}", (x_b - 4, -9540, z_t - 44, x_b + 6, -8600, z_t - 38), M_["schody_led"], bevel=0)
        # Podstawa pod schodami (zabudowa ZS w dębie F2!)
        box(f"Schody_zab_{st}", (x_a, -9580, 0, x_b, -8578, max(20, z_t - 190)), M_["dab"], bevel=0.5)
    # Czarna balustrada schodowa przy południowej krawędzi schodów
    for st in (1, 4, 7, 10, 13):
        xs = 9882 - st * 260 - 130
        zs = st * 190
        if zs < H:
            box(f"Bal_sl_{st}", (xs - 14, -9590, zs, xs + 14, -9562, zs + 900), M_["stal_cz"], bevel=1.5)
    # Ściana południowa jadalni z wielkim oknem tarasowym O6 HS (daje miękkie światło dzienne w głąb holu!)
    box("Jad_Sc_S", (5600, -13450, 0, 11650, -13300, H), M_["sciana"], bevel=0)
    box("Jad_Okno_O6", (6200, -13305, 80, 10600, -13290, 2380), M_["niebo"], bevel=0)
    # Stół jadalniany dębowy w tle (widoczny w perspektywie z głębi holu!)
    box("Jad_Stol_blat", (7300, -11850, 725, 9300, -10850, 760), M_["dab_poz"], bevel=4.0)
    for lx in (7440, 9160):
        for ly in (-11740, -10960):
            box(f"Jad_noga_{lx}_{ly}", (lx - 26, ly - 26, 0, lx + 26, ly + 26, 725), M_["dab"], bevel=2.0)

    # --- SUBTELNY AKCENT ARTYSTYCZNY WE WNĘCE PRZY GABINECIE (ściana SW12: x = 13915, y = -8574..-7624)
    # Minimalistyczny, rzeźbiarski relief gipsowo-lniany Japandi 64×96 cm w cienkiej dębowej ramie nad KN-P2 (ZERO kolizji!)
    yc_ob = -8100
    ow, oh = 640, 960
    z_ob0, z_ob1 = 1220, 1220 + oh
    ram = 18
    box("Obraz_rama_D", (X_WN_W, yc_ob - ow / 2, z_ob0, X_WN_W + 28, yc_ob + ow / 2, z_ob0 + ram), M_["dab"], bevel=1.5)
    box("Obraz_rama_G", (X_WN_W, yc_ob - ow / 2, z_ob1 - ram, X_WN_W + 28, yc_ob + ow / 2, z_ob1), M_["dab"], bevel=1.5)
    box("Obraz_rama_L", (X_WN_W, yc_ob - ow / 2, z_ob0 + ram, X_WN_W + 28, yc_ob - ow / 2 + ram, z_ob1 - ram), M_["dab"], bevel=1.5)
    box("Obraz_rama_P", (X_WN_W, yc_ob + ow / 2 - ram, z_ob0 + ram, X_WN_W + 28, yc_ob + ow / 2, z_ob1 - ram), M_["dab"], bevel=1.5)
    box("Obraz_plotno", (X_WN_W + 4, yc_ob - ow / 2 + ram, z_ob0 + ram, X_WN_W + 15, yc_ob + ow / 2 - ram, z_ob1 - ram), M_["obraz"], bevel=0.5)
    # Minimalistyczna 3D kompozycja architektoniczna (łuk gliniany + blok piaskowy + dyskretny dysk taupe — łapie światło z K4d i KN-P2!)
    box("Obraz_blok_gl", (X_WN_W + 15.2, yc_ob - 230, z_ob0 + 75, X_WN_W + 19.5, yc_ob + 70, z_ob0 + 495), M_["obraz_gl"], bevel=1.5)
    walec("Obraz_luk_gl", (yc_ob - 80, z_ob0 + 495), 150, X_WN_W + 15.4, X_WN_W + 20.2, M_["obraz_gl"], os_="x", seg=48)
    box("Obraz_blok_pi", (X_WN_W + 15.6, yc_ob - 15, z_ob0 + 210, X_WN_W + 22.2, yc_ob + 235, z_ob0 + 715), M_["obraz_pi"], bevel=1.5)
    walec("Obraz_kolo_taupe", (yc_ob + 108, z_ob0 + 715), 74, X_WN_W + 15.8, X_WN_W + 24.2, M_["obraz_gr"], os_="x", seg=48)


# ====================================================================== 4. Wszystkie 16 punktów instalacyjnych 1.02 (1:1 ze SSOT!)
def instalacje_102(M_, pora):
    noc = pora == "noc"

    # K4a (węzeł wejścia x=10680, poza sufitem GK -> strop +2800 mm): biała tuba natynkowa dark-light h=120 mm
    walec("K4a_korp", (10680, -9210), 34, H - 120, H - 0.5, M_["oprawa"], os_="z", seg=36)
    walec("K4a_wn",   (10680, -9210), 28, H - 121, H - 96, M_["tuba_wn"], os_="z", seg=32)
    walec("K4a_socz", (10680, -9210), 22, H - 98, H - 92, M_["tuba_off"] if noc else M_["tuba_led"], os_="z", seg=28)

    # K4b, K4c, K4d (w suficie podwieszanym GK +2700 mm — P-232): smukłe oprawy podtynkowe dark-light (cienka biała ramka + czarna przesłona)
    for pid, x, y in [
        ("K4b", 12490, -9210),
        ("K4c", 14550, -9210),
        ("K4d", 14550, -8100),
    ]:
        walec(f"{pid}_ramka", (x, y), 44, H_GK - 3.2, H_GK - 0.3, M_["oprawa"], os_="z", seg=40)
        walec(f"{pid}_wn",    (x, y), 32, H_GK - 4.0, H_GK - 1.5, M_["tuba_wn"], os_="z", seg=36)
        walec(f"{pid}_socz",  (x, y), 22, H_GK - 4.5, H_GK - 2.6, M_["tuba_off"] if noc else M_["tuba_led"], os_="z", seg=32)

    # Czujniki i AP w/na suficie GK +2700 mm (MW2/MW6 podtynkowe płaskie w GK, DET07/PIR02/AP02 na płaszczyźnie +2700 mm)
    walec("DET07_czujka", (11820, -9210), 46, H_GK - 30, H_GK - 0.3, M_["czujnik"], os_="z", seg=36)
    walec("MW2_czujnik",  (12980, -9210), 30, H_GK - 5,  H_GK - 0.3, M_["czujnik"], os_="z", seg=32)
    walec("AP02_unifi",   (13990, -9210), 78, H_GK - 26, H_GK - 0.3, M_["czujnik"], os_="z", seg=40)
    box("PIR02_czujnik",  (14550 - 20, -8655 - 20, H_GK - 22, 14550 + 20, -8655 + 20, H_GK - 0.3), M_["czujnik"], bevel=4.0)
    walec("MW6_czujnik",  (14950, -8655), 30, H_GK - 5,  H_GK - 0.3, M_["czujnik"], os_="z", seg=32)

    # Lampka nocna ścienna KN-P2 (x=13915, y=-8219, z=+300 mm, normalna E — wpuszczana 80×80 mm z ciepłą szczeliną 2700 K!)
    box("KNP2_ramka", (X_WN_W - 1, -8219 - 41, 300 - 41, X_WN_W + 7, -8219 + 41, 300 + 41), M_["osprzet"], bevel=1.5)
    box("KNP2_wn",    (X_WN_W + 4, -8219 - 28, 300 - 24, X_WN_W + 8, -8219 + 28, 300 + 18), M_["tuba_wn"], bevel=0.5)
    box("KNP2_led",   (X_WN_W + 5, -8219 - 25, 300 + 8,  X_WN_W + 8.5, -8219 + 25, 300 + 17), M_["kn_led"], bevel=0)

    # Osprzęt Simon 55 Line kaszmir (płaski 7,5 mm, realistyczne gniazda 2P+Z i klawisze!)
    def osprzet_sc(nm, norm, x, y, z, typ="zaslepka"):
        if norm == "S":  # ściana północna (patrzy w -Y)
            box(f"{nm}_r", (x - 42, y - 8, z - 42, x + 42, y + 1, z + 42), M_["osprzet"], bevel=1.5)
            if typ == "klaw":
                box(f"{nm}_k", (x - 27, y - 12, z - 27, x + 27, y - 7.5, z + 27), M_["osprzet"], bevel=1.0)
            elif typ == "gn":
                walec(f"{nm}_g", (x, z), 21, y - 8.5, y - 4, M_["osprzet_wn"], os_="y", seg=28)
                walec(f"{nm}_p1", (x - 9.5, z), 2.3, y - 9.2, y - 7.5, M_["tuba_wn"], os_="y", seg=12)
                walec(f"{nm}_p2", (x + 9.5, z), 2.3, y - 9.2, y - 7.5, M_["tuba_wn"], os_="y", seg=12)
                walec(f"{nm}_pe", (x, z + 10), 2.2, y - 13, y - 7.5, M_["stal_pvd"], os_="y", seg=12)
        elif norm == "N":  # ściana południowa (patrzy w +Y)
            box(f"{nm}_r", (x - 42, y - 1, z - 42, x + 42, y + 8, z + 42), M_["osprzet"], bevel=1.5)
            if typ == "ts":
                for dz in (-12, 0, 12):
                    box(f"{nm}_sz{dz}", (x - 16, y + 7.5, z + dz - 1.2, x + 16, y + 8.6, z + dz + 1.2), M_["tuba_wn"], bevel=0)
        elif norm == "E":  # ściana zachodnia (patrzy w +X)
            box(f"{nm}_r", (x - 1, y - 42, z - 42, x + 8, y + 42, z + 42), M_["osprzet"], bevel=1.5)
            if typ == "gn":
                walec(f"{nm}_g", (y, z), 21, x + 4, x + 8.5, M_["osprzet_wn"], os_="x", seg=28)
                walec(f"{nm}_p1", (y - 9.5, z), 2.3, x + 7.5, x + 9.2, M_["tuba_wn"], os_="x", seg=12)
                walec(f"{nm}_p2", (y + 9.5, z), 2.3, x + 7.5, x + 9.2, M_["tuba_wn"], os_="x", seg=12)
                walec(f"{nm}_pe", (y, z + 10), 2.2, x + 7.5, x + 13, M_["stal_pvd"], os_="x", seg=12)

    # Standardowe odległości od drzwi / narożnika (12–15,5 cm od ościeża, P-232)
    osprzet_sc("KL27", "S", 11675, Y_N,    1100, "klaw")
    osprzet_sc("GN2",  "S", 12470, Y_N,     300, "gn")
    osprzet_sc("GN60", "E", X_WN_W, -7900,  300, "gn")
    osprzet_sc("PR2",  "N", 14240, Y_S,    1100, "zaslepka")
    osprzet_sc("TS02", "N", 14240, Y_S,    1500, "ts")
    osprzet_sc("PR28", "S", 15095, Y_WN_N, 1100, "zaslepka")


# ====================================================================== 5. Światło (dzień / wieczór / noc KN-P2)
def swiatla(pora):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Swiat")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes.get("Background").inputs["Strength"].default_value = 0.0
    col = bpy.context.collection

    def obj(nm, ld, loc):
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = Vector([v * MM for v in loc])
        return o

    def area(nm, loc, tgt, sx, sy, e, kol=temp(3000)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = e
        ld.shape = "RECTANGLE"
        ld.size = sx * MM
        ld.size_y = sy * MM
        ld.color = kol
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        o.visible_glossy = False

    def spot(nm, loc, tgt, e, kat=64, kol=temp(3000)):
        ld = bpy.data.lights.new(nm, "SPOT")
        ld.energy = e
        ld.spot_size = math.radians(kat)
        ld.spot_blend = 0.62
        ld.color = kol
        ld.shadow_soft_size = 0.038
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()

    tuby = [
        ("K4a", 10680, -9210, H - 125),
        ("K4b", 12490, -9210, H_GK - 18),
        ("K4c", 14550, -9210, H_GK - 18),
        ("K4d", 14550, -8100, H_GK - 18),
    ]

    if pora == "dzien":
        # Naturalne światło dzienne z jadalni (O6 HS) i z wiatrołapu (przez szkło loftowe E06!) + delikatnie włączone oprawy K4
        area("Sw_Dzien_Jadalnia", (8600, -12400, 1450), (11600, -9200, 950), 3400, 1800, 235.0, kol=temp(5000))
        area("Sw_Dzien_Wiatrolap", (10550, -6400, 1600), (10800, -9000, 1000), 1400, 1600, 95.0, kol=temp(4800))
        for pid, x, y, z_sw in tuby:
            en = 82.0 if pid in ("K4c", "K4d") else 52.0
            spot(f"Sw_{pid}", (x, y, z_sw), (x, y, 0), en, kat=68, kol=temp(3050))
        area("Sw_Fill_Hol", (13800, -9150, H_GK - 50), (13800, -9150, 0), 3200, 800, 32.0, kol=temp(3800))
        return

    if pora == "wieczor":
        # Pełne wieczorne oświetlenie architektoniczne 3000 K (K4a-K4d ~160 lx) z miękkim modelunkiem stożków 60°
        for pid, x, y, z_sw in tuby:
            en = 175.0 if pid in ("K4c", "K4d") else 135.0
            spot(f"Sw_{pid}", (x, y, z_sw), (x, y, 0), en, kat=64, kol=temp(3000))
        # Delikatne podświetlenie obrazu od K4d + ciepła poświata lampki nocnej KN-P2
        spot("Sw_Obraz_akc", (14580, -8100, H_GK - 25), (X_WN_W, -8100, 1680), 42.0, kat=48, kol=temp(2950))
        spot("Sw_KNP2_wiecz", (X_WN_W + 18, -8219, 305), (X_WN_W + 780, -8219, 0), 12.0, kat=105, kol=temp(2700))
        area("Sw_Wiecz_Bounce", (14550, -8700, H_GK - 50), (14550, -8700, 0), 1400, 1800, 22.0, kol=temp(3000))
        area("Sw_Jad_Wiecz", (8600, -11200, 2400), (11200, -9200, 900), 2000, 1400, 68.0, kol=temp(2850))
        return

    if pora == "noc":
        # Scena nocna (P-230): WYŁĄCZNIE lampka nocna KN-P2 (2700 K, miękki wachlarz światła przy podłodze!) + delikatne LED stopni J2
        spot("Sw_KNP2_Noc", (X_WN_W + 18, -8219, 308), (X_WN_W + 860, -8260, 0), 36.0, kat=120, kol=temp(2650))
        area("Sw_KNP2_Glow", (X_WN_W + 22, -8219, 285), (X_WN_W + 950, -8450, 180), 180, 80, 9.5, kol=temp(2650))
        area("Sw_Schody_Noc", (9650, -9070, 520), (11600, -9210, 180), 1000, 480, 12.0, kol=temp(2650))
        area("Sw_Noc_Ksi", (8600, -12000, 1600), (12000, -9200, 900), 2600, 1600, 4.0, kol=temp(4600))


# ====================================================================== 6. Kadry (pionowe linie przez shift_y!)
EV = {"dzien": -0.18, "wieczor": 0.22, "noc": 0.25}
BALANS = {"dzien": (4050, -8), "wieczor": (3350, -16), "noc": (3200, -18)}

KADRY = {
    "01_Hol_Widok_Od_Salonu_Dzien": (
        (9650, -9720, 1420), (15460, -9120, 640), 20, "dzien", 0.0,
    ),
    "02_Hol_Widok_Na_Wiatrolap_i_Schody_Dzien": (
        (14250, -9360, 1420), (9800, -8880, 1360), 19, "dzien", 0.0,
    ),
    "03_Hol_Wneka_Gabinet_Wieczor": (
        (15220, -9680, 1440), (14180, -8080, 1520), 18, "wieczor", 0.0,
    ),
    "04_Hol_Scena_Nocna_KNP2": (
        (15250, -9650, 1240), (14120, -8250, 880), 18, "noc", 0.0,
    ),
}


def scena(pora):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "CUDA"
        pr.get_devices()
        if any(dev.type == "CUDA" for dev in pr.devices):
            for dev in pr.devices:
                dev.use = dev.type == "CUDA"
            sc.cycles.device = "GPU"
    except Exception:
        pass
    M_ = materialy(pora)
    architektura(M_)
    instalacje_102(M_, pora)
    swiatla(pora)
    return sc


def render(nazwa, spp, szer):
    oko, cel, f, pora, dev = KADRY[nazwa]
    sc = scena(pora)
    cam = bpy.data.cameras.new(nazwa)
    cam.lens = f
    cam.sensor_width = 36
    cam.clip_start = 0.02
    o = bpy.data.objects.new(nazwa, cam)
    e = Vector(oko) * MM
    c = Vector(cel) * MM
    o.location = e
    d = c - e
    o.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat("-Z", "Y").to_euler()
    cam.shift_y = d.z / math.hypot(d.x, d.y) * f / 36.0
    sc.collection.objects.link(o)
    sc.camera = o

    r = sc.render
    r.resolution_x = szer
    r.resolution_y = int(szer * 0.75)
    r.resolution_percentage = 100
    cy = sc.cycles
    cy.samples = spp
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.015
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 10
    cy.diffuse_bounces = 5
    cy.glossy_bounces = 4
    cy.transmission_bounces = 6
    cy.sample_clamp_indirect = 6.0

    vs = sc.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    vs.exposure = EV[pora] + dev
    if hasattr(vs, "use_white_balance"):
        vs.use_white_balance = True
        vs.white_balance_temperature, vs.white_balance_tint = BALANS[pora]

    r.image_settings.file_format = "PNG"
    r.filepath = str((OUT_DIR if szer >= 1920 else ROOT / "Srodowisko/_build/komunikacja") / f"{nazwa}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK:", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 128
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
