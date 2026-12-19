# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D Łazienki rodziców 1.05 — WERSJA 2 (Blender 5.2 LTS, Cycles GPU CUDA).

100% zgodne z uwagami inwestora (2026-12-19) i SSOT laz_dane.py:
  - Armatura, okucia, kabina Radaway, przycisk Geberit, wieszaki, uchwyt papieru: STAL SZCZOTKOWANA (PVD).
  - Miska WC Geberit Acanto — idealnie gładka ceramika (ZERO ryflowania — gładka bryła lofted + Subsurf).
  - Podwieszany sufit GK H2 (h=2660 mm) z pływającą obwodową szczeliną LED 2700K nad prysznicem (W+S+E)
    oraz niszą LED 3000K w suficie nad szafką lustrzaną (Ł2g) + LED pod szafką lustrzaną (Ł2d); ZERO LED na lustrach!
  - Wnęka w prysznicu SW14 OD ŚCIANY DO ŚCIANY (pełne 179×32×11 cm z ciągłym LED IP67).
  - Kabina Radaway Essenza Pro DWJ (drzwi uchylne 80 cm na zawiasach szkło-szkło + ścianka stała 99 cm + skośny wspornik).
  - Ręczniki: rzeźbiona tkanina z naturalnymi fałdami i zwisem z haczyka (bmesh draped cloth + Solidify + Subsurf).
  - Elegancki minimalistyczny uchwyt papieru ze stali szczotkowanej + realistyczna rolka z luźnym listkiem.
  - ZERO widocznych gniazd na ścianie pod szafką lustrzaną (ukryte 2×2 pod spodem + 2×1 w środku).
  - Bez tabletu PN1 → elegancka 2-krotna ramka przycisków monostabilnych KL5 + KL5-ROL + 4 wieszaki L05.

Uruchomienie:
  blender.exe -b --factory-startup -P render_lazienka.py -- [kadr ...] [--s 120] [--w 1920]
"""
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import laz_dane as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT105 = ROOT / "02_Kondygnacje" / "01_Parter" / "1.05_Lazienka_rodzicow" / "02_wnetrze"
HDRI = Path(bpy.utils.system_resource("DATAFILES")) / "studiolights" / "world"
MM = 0.001


def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mnoz_c(c, f):
    return tuple(min(1.0, v * f) for v in c)


def temp(k):
    t = k / 100.0
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else 0 if t <= 19 else 138.5 * math.log(t - 10) - 305
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    y = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722
    return tuple(v / y for v in c)


# ====================================================================== 1. Materiały PBR
class M:
    def __init__(self, nazwa):
        self.m = bpy.data.materials.new(nazwa)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.nt.nodes.clear()
        self.out = self.n("ShaderNodeOutputMaterial")

    def n(self, t, **kw):
        x = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def l(self, a, b):
        self.nt.links.new(a, b)

    def poz(self, skala=(1, 1, 1), przes=(0, 0, 0), obrot=(0, 0, 0)):
        g = self.n("ShaderNodeNewGeometry")
        m = self.n("ShaderNodeMapping")
        m.inputs["Location"].default_value = przes
        m.inputs["Scale"].default_value = skala
        m.inputs["Rotation"].default_value = obrot
        self.l(g.outputs["Position"], m.inputs["Vector"])
        return m.outputs[0]

    def szum(self, wekt, skala, detal=6, rough=0.55):
        t = self.n("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = skala
        t.inputs["Detail"].default_value = detal
        t.inputs["Roughness"].default_value = rough
        self.l(wekt, t.inputs["Vector"])
        return t.outputs[0]

    def rampa(self, fac, punkty):
        r = self.n("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        while len(e) < len(punkty):
            e.new(0.5)
        for q, (p, c) in zip(e, punkty):
            q.position, q.color = p, (*c, 1)
        self.l(fac, r.inputs[0])
        return r.outputs[0]

    def mnoz(self, a, b, f=1.0):
        x = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        x.inputs[0].default_value = f
        self.l(a, x.inputs[6])
        self.l(b, x.inputs[7])
        return x.outputs[2]

    def bsdf(self, kol=None, rgb=(1, 1, 1), szorst=0.5, met=0.0, wyp=None, wyp_s=0.1, wyp_d=0.001, powl=0.0, sss=0.0):
        b = self.n("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value = szorst
        b.inputs["Metallic"].default_value = met
        if kol is not None:
            self.l(kol, b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*rgb, 1)
        if powl:
            b.inputs["Coat Weight"].default_value = powl
            b.inputs["Coat Roughness"].default_value = 0.07
        if sss:
            b.inputs["Subsurface Weight"].default_value = sss
            b.inputs["Subsurface Scale"].default_value = 0.008
        if wyp is not None:
            u = self.n("ShaderNodeBump")
            u.inputs["Strength"].default_value = wyp_s
            u.inputs["Distance"].default_value = wyp_d
            self.l(wyp, u.inputs["Height"])
            self.l(u.outputs[0], b.inputs["Normal"])
        self.l(b.outputs[0], self.out.inputs[0])
        return b


def gres_120x60(nazwa, hx_jasny, hx_ciemny, hx_fuga, os_sciany="xy", szorst=0.40):
    m = M(nazwa)
    if os_sciany == "xy":
        przes, obrot = (-D.XW_G * MM, -D.YS_G * MM, 0), (0, 0, 0)
    elif os_sciany == "xz":
        przes, obrot = (-D.XW_G * MM, 0, 0), (math.radians(90), 0, 0)
    else:
        przes, obrot = (0, -D.YS_G * MM, 0), (math.radians(90), 0, math.radians(90))
    vec_tile = m.poz(skala=(1, 1, 1), przes=przes, obrot=obrot)

    br = m.n("ShaderNodeTexBrick")
    br.offset = 0.0
    br.squash = 1.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 1.200
    br.inputs["Row Height"].default_value = 0.600
    br.inputs["Mortar Size"].default_value = 0.0022
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Color1"].default_value = (*lin(hx_jasny), 1)
    br.inputs["Color2"].default_value = (*lin(hx_ciemny), 1)
    br.inputs["Mortar"].default_value = (*lin(hx_fuga), 1)
    m.l(vec_tile, br.inputs["Vector"])

    vein = m.szum(m.poz(skala=(2.2, 2.2, 5.5)), 2.4, detal=7, rough=0.62)
    fine = m.szum(m.poz(), 95.0, detal=4, rough=0.6)
    stone_tint = m.rampa(vein, [(0.25, (0.90, 0.88, 0.85)), (0.55, (1.0, 1.0, 1.0)), (0.82, (1.04, 1.02, 0.99))])
    col = m.mnoz(br.outputs["Color"], stone_tint, 0.65)

    sub = m.n("ShaderNodeMath", operation="MULTIPLY_ADD")
    sub.inputs[1].default_value = -0.85
    m.l(br.outputs["Fac"], sub.inputs[0])
    m.l(fine, sub.inputs[2])

    b = m.bsdf(col, szorst=szorst, wyp=sub.outputs[0], wyp_s=0.14, wyp_d=0.0012, powl=0.10)
    r_map = m.rampa(vein, [(0.2, (szorst - 0.06,) * 3), (0.8, (szorst + 0.08,) * 3)])
    m.l(r_map, b.inputs["Roughness"])
    return m.m


def drewno(nazwa, hx, kier="z", szorst=0.42):
    m = M(nazwa)
    sk = {"x": (0.55, 9, 9), "y": (9, 0.55, 9), "z": (9, 9, 0.55)}[kier]
    p = m.poz(sk)
    c = lin(hx)
    y = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722
    c = tuple(v * 0.64 + y * 0.36 * w for v, w in zip(c, (1.06, 1.0, 0.90)))
    k = m.rampa(m.szum(p, 1.6, 8, 0.62), [
        (0.30, mnoz_c(c, 0.76)), (0.48, mnoz_c(c, 0.98)),
        (0.62, mnoz_c(c, 1.09)), (0.78, mnoz_c(c, 1.20)),
    ])
    por = m.szum(m.poz({"x": (3, 160, 160), "y": (160, 3, 160), "z": (160, 160, 3)}[kier]), 1.0, 3, 0.5)
    k = m.mnoz(k, m.rampa(por, [(0.36, (0.72, 0.66, 0.60)), (0.50, (1, 1, 1))]), 0.52)
    m.bsdf(k, szorst=szorst, wyp=por, wyp_s=0.11, wyp_d=0.0005, powl=0.06)
    return m.m


def tkanina_wafel(nazwa, hx, sheen=0.55, skala=520, wyp=0.95, szorst=0.94):
    """Puszysta bawełna / len waflowy na ręczniki: wyraźny splot, miękki połysk włókien (sheen)."""
    m = M(nazwa)
    rgb = lin(hx)
    w1 = m.szum(m.poz((1.0, 1.0, 1.0)), skala, 4, 0.70)
    w2 = m.szum(m.poz((2.0, 2.0, 2.0)), skala * 0.18, 4, 0.60)
    k = m.rampa(w2, [(0.25, mnoz_c(rgb, 0.84)), (0.75, mnoz_c(rgb, 1.08))])
    b = m.bsdf(k, szorst=szorst, wyp=w1, wyp_s=wyp, wyp_d=0.0022)
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.48
    return m.m


def tynk(nazwa, hx):
    m = M(nazwa)
    rgb = lin(hx)
    k = m.rampa(m.szum(m.poz(), 1.4, 5, 0.55), [(0.35, mnoz_c(rgb, 0.985)), (0.65, mnoz_c(rgb, 1.01))])
    m.bsdf(k, szorst=0.92, wyp=m.szum(m.poz(), 900, 3, 0.6), wyp_s=0.05, wyp_d=0.0004)
    return m.m


def lakier(nazwa, hx, szorst=0.45, powl=0.0, sss=0.0):
    m = M(nazwa)
    rgb = lin(hx)
    k = m.rampa(m.szum(m.poz(), 3.0, 4, 0.5), [(0.35, mnoz_c(rgb, 0.99)), (0.65, mnoz_c(rgb, 1.01))])
    m.bsdf(k, szorst=szorst, powl=powl, sss=sss, wyp=m.szum(m.poz(), 2200, 2, 0.5), wyp_s=0.02, wyp_d=0.00018)
    return m.m


def stal_szczotk(nazwa, hx="C6C3BC", szorst=0.22, met=0.97):
    """Prawdziwa stal szczotkowana PVD (satynowa z kierunkowym rysowaniem)."""
    m = M(nazwa)
    brush = m.szum(m.poz((6, 180, 6)), 10.0, 4, 0.55)
    b = m.bsdf(rgb=lin(hx), szorst=szorst, met=met, wyp=brush, wyp_s=0.045, wyp_d=0.00025)
    r_map = m.rampa(brush, [(0.25, (szorst - 0.04,) * 3), (0.75, (szorst + 0.05,) * 3)])
    m.l(r_map, b.inputs["Roughness"])
    return m.m


def szklo_czyste(nazwa="SzkloKabina"):
    m = M(nazwa)
    g = m.n("ShaderNodeBsdfGlossy")
    t = m.n("ShaderNodeBsdfTransparent")
    x = m.n("ShaderNodeMixShader")
    lp = m.n("ShaderNodeLayerWeight")
    mx = m.n("ShaderNodeMath", operation="MULTIPLY")
    g.inputs["Roughness"].default_value = 0.012
    t.inputs[0].default_value = (0.91, 0.96, 0.95, 1)
    lp.inputs[0].default_value = 0.16
    mx.inputs[1].default_value = 0.50
    m.l(lp.outputs["Fresnel"], mx.inputs[0])
    m.l(mx.outputs[0], x.inputs[0])
    m.l(t.outputs[0], x.inputs[1])
    m.l(g.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def szklo_mleczne(nazwa="SzkloMleczne"):
    m = M(nazwa)
    b = m.n("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.92, 0.93, 0.92, 1)
    b.inputs["Roughness"].default_value = 0.36
    b.inputs["Transmission Weight"].default_value = 0.72
    b.inputs["IOR"].default_value = 1.50
    tr = m.n("ShaderNodeBsdfTranslucent")
    tr.inputs[0].default_value = (0.94, 0.94, 0.93, 1)
    x = m.n("ShaderNodeMixShader")
    x.inputs[0].default_value = 0.42
    m.l(b.outputs[0], x.inputs[1])
    m.l(tr.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def szklo_bursztyn(nazwa="ButelkaBursztyn"):
    m = M(nazwa)
    b = m.n("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*lin("6E3B16"), 1)
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Transmission Weight"].default_value = 0.78
    b.inputs["IOR"].default_value = 1.52
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


def emisja(nazwa, kolor, moc):
    m = M(nazwa)
    e = m.n("ShaderNodeEmission")
    e.inputs[0].default_value = (*kolor, 1)
    e.inputs[1].default_value = moc
    m.l(e.outputs[0], m.out.inputs[0])
    return m.m


def materialy(pora):
    dzien = pora == "dzien"
    noc = pora == "noc"
    return {
        "gres_pod": gres_120x60("GresPodloga", "D8CFC2", "CFC5B7", "B8AFA2", "xy", szorst=0.44),
        "gres_ns":  gres_120x60("GresScianaNS", "DCD4C8", "D3CABC", "BEB6AA", "xz", szorst=0.38),
        "gres_ew":  gres_120x60("GresScianaEW", "DCD4C8", "D3CABC", "BEB6AA", "yz", szorst=0.38),
        "gres_wn":  gres_120x60("GresWneka", "C9BFAE", "BFB4A2", "A69C8E", "xz", szorst=0.36),
        "ryfel":    gres_120x60("PlytkaRyflowana", "D4CABB", "C9BEB0", "B5AA9B", "xz", szorst=0.36),
        "sufit":    tynk("SufitGK_H2", "F4F1EC"),
        "dab":      drewno("F2_DabFornir", "BC9467", "z", 0.42),
        "woodec":   drewno("WoodecTurnerOak", "B58858", "z", 0.56),
        "corian":   lakier("CorianGlacierWhite", "F5F3EF", szorst=0.20, powl=0.24, sss=0.06),
        "ceramika": lakier("CeramikaGeberit", "F8F7F5", szorst=0.06, powl=0.95),
        # ARMATURA I OKUCIA = STAL SZCZOTKOWANA (decyzja inwestora W2!)
        "armatura": stal_szczotk("StalSzczotkowanaPVD", "C5C2BA", szorst=0.22, met=0.97),
        "stal_c":   stal_szczotk("StalSzczotkowanaCiemn", "9A9790", szorst=0.26, met=0.95),
        "lustro":   stal_szczotk("LustroSrebrne", "ECEEEE", szorst=0.006, met=1.0),
        "szklo":    szklo_czyste("SzkloKabina"),
        "szklo_o":  szklo_czyste("SzkloOknoGora"),
        "mleczne":  szklo_mleczne("SzkloMleczneO3"),
        "bursztyn": szklo_bursztyn("ButelkaBursztyn"),
        "osprzet":  lakier("Simon55Kaszmir", "DDD5C8", szorst=0.40),
        "drzwi":    lakier("DrzwiKaszmir", "CFC6B8", szorst=0.48),
        "recz_b":   tkanina_wafel("RecznikLenBez", "D8CFC2"),
        "recz_s":   tkanina_wafel("RecznikOliwka", "8E9385"),
        "recz_k":   tkanina_wafel("RecznikKrem", "EBE5DC"),
        "recz_t":   tkanina_wafel("RecznikTaupe", "B4A99A"),
        "papier":   lakier("PapierToaletowy", "F4F2EE", szorst=0.88),
        "tektura":  lakier("TulejaTektura", "9E8970", szorst=0.85),
        "zielony":  lakier("Eukaliptus", "4D644B", szorst=0.52),
        "kamien_d": lakier("TacaTrawertyn", "CFC4B4", szorst=0.58),
        # Emisje LED / opraw (dyfuzory wyłączone = mleczny biały, nigdy czarny!)
        "led_szafka": lakier("LED_SzafkaOff", "EAE5DC", 0.35) if noc else emisja("LED_Szafka3000K", temp(3000), 0.6 if dzien else 9.5),
        "led_noc":    emisja("LED_Noc2700K", temp(2700), 0.3 if dzien else (11.5 if noc else 7.5)),
        "led_wneka":  emisja("LED_Wneka2700K", temp(2700), 0.5 if dzien else (7.0 if noc else 10.5)),
        "led_sufit":  emisja("LED_SufitKabina2700K", temp(2700), 0.4 if dzien else (4.5 if noc else 11.0)),
        "oczko_on":   emisja("OprawaOn", temp(3000), 22.0),
        "oczko_off":  lakier("OprawaOff", "5A5854", szorst=0.45),
        "oprawa_ob":  lakier("RamkaGK", "F0EDE8", szorst=0.45),
    }


# ====================================================================== 2. Prymitywy i realistyczne bryły rzeźbione
def _wygladz(o):
    for p in o.data.polygons:
        p.use_smooth = True


def box(name, b, m, bevel=1.5, seg=2):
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


def walec(name, c, r, a0, a1, m, os_="z", seg=36):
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


def rura_krzywa(name, pkt_mm, r_mm, m, seg=12):
    """Płynny przewód / wąż prysznicowy / wspornik z krzywej Beziera."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r_mm * MM
    cu.bevel_resolution = 5
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pkt_mm) - 1)
    for i, (px, py, pz) in enumerate(pkt_mm):
        sp.points[i].co = (px * MM, py * MM, pz * MM, 1.0)
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(pkt_mm))
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def kula(name, loc, rx, ry, rz, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=20, radius=1.0, location=tuple(v * MM for v in loc))
    o = bpy.context.active_object
    o.name = name
    o.scale = (rx * MM, ry * MM, rz * MM)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    _wygladz(o)
    return o


def recznik_wiszacy(name, x_wall, y_hook, z_hook, dlugosc, szer_dol, m, kier_x=1, seed=0):
    """Prawdziwa rzeźbiona tkanina ręcznika wiszącego z haczyka: wąski uchwyt u góry,
    naturalne pionowe fałdy rozszerzające się ku dołowi, miękki zwis grawitacyjny, Solidify + Subsurf!"""
    nu, nv = 24, 28
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    grid = []
    for iv in range(nv + 1):
        v = iv / nv                                # 0 = haczyk (góra), 1 = dolna krawędź ręcznika
        # Szerokość rozszerza się organicznie od 16 mm przy haczyku do szer_dol na dole
        w_cur = 18.0 + (szer_dol - 18.0) * (1.0 - math.exp(-4.2 * v))
        # Naturalne ugięcie dolnej krawędzi (środek wisi nieco niżej — grawitacja!)
        z_cur = z_hook - v * dlugosc
        row = []
        for iu in range(nu + 1):
            u = (iu / nu) * 2.0 - 1.0              # -1 .. +1
            # Środkowa część na łuku spada lekko niżej przy krawędziach (naturalny trójkątny zwis)
            z_sag = -22.0 * (v ** 1.3) * (1.0 - 0.65 * u * u)
            # Organiczne pionowe fałdy (3 główne fałdy + subtelna asymetria)
            amp = (6.0 + 26.0 * (v ** 0.75)) * (1.0 - 0.25 * u * u)
            fold = (
                math.sin(u * math.pi * 2.4 + seed * 1.7) * 0.65
                + math.cos(u * math.pi * 4.1 - seed * 0.9) * 0.35
            )
            # Profil odstępu od ściany (odchodzi od ściany z lekkim wybrzuszeniem i wraca w dół)
            dx_base = 34.0 + 22.0 * math.sin(v * math.pi * 0.85) + amp * (0.55 + 0.45 * fold)
            # Lekki naturalny skręt/przechył w osi Y
            dy = u * (w_cur * 0.5) + 8.0 * math.sin(v * 2.2 + seed) * v
            px = x_wall + kier_x * dx_base
            py = y_hook + dy
            pz = z_cur + z_sag
            row.append(bm.verts.new((px * MM, py * MM, pz * MM)))
        grid.append(row)

    for iv in range(nv):
        for iu in range(nu):
            bm.faces.new([grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]])
    bm.to_mesh(me)
    bm.free()

    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    so = o.modifiers.new("Grubosc", "SOLIDIFY")
    so.thickness = 4.2 * MM
    so.offset = 0.0
    sd = o.modifiers.new("Wygladz", "SUBSURF")
    sd.levels = sd.render_levels = 2
    _wygladz(o)
    return o


# ====================================================================== 3. Powłoka, sufit podwieszany GK H2 z wnękami LED, okno, drzwi
def powloka(M_):
    # Posadzka
    box("Posadzka", (D.XW - 20, D.YS - 20, -30, D.XE + 20, D.YN + 20, 0), M_["gres_pod"], bevel=0)
    # Strop żelbetowy górny (nad sufitem podwieszanym, h=2800 — widoczny w szczelinach świetlnych!)
    box("Strop_gorny", (D.XW - 40, D.YS - 40, D.H_STROP - 25, D.XE + 40, D.YN + 40, D.H_STROP + 160), M_["sufit"], bevel=0)

    # PODWIESZANY SUFIT GK H2 (h=2660 mm) Z 2 RÓWNOLEGŁYMI NISZAMI LED (N nad lustrem + S nad prysznicem SW14!):
    # Wnęka LED nad prysznicem TYLKO wzdłuż ściany południowej SW14 (sąsiadującej z garderobą 1.06)!
    sn = D.KABINA["sufit_nisza"]
    z_gk = D.H                      # 2660 mm
    z_top = D.H_STROP - 20          # 2780 mm

    # Jednolita gładka płyta sufitu GK od ściany W do E i od niszy S (-10874) do niszy N (-7789) — ZERO szczelin na W i E!
    box("Sufit_GK_glowny", (D.XW - 10, sn["y_krawedz"], z_gk, D.XE + 10, D.YN_G - 155, z_top), M_["sufit"], bevel=1.5)

    # Taśmy LED w 2 symetrycznych niszach sufitowych GK (N i S):
    # a) Nad szafką lustrzaną N (Ł2g, 3000K)
    box("LED_L2g_profil", (D.XW_G + 20, D.YN_G - 152, z_gk + 12, D.XE_G - 20, D.YN_G - 135, z_gk + 24), M_["led_szafka"], bevel=0)
    # b) Nad prysznicem TYLKO wzdłuż ściany S (SW14 — 179 cm od ściany do ściany, równolegle nad wnęką kosmetyczną!)
    box("LED_Sufit_S", (D.XW_G + 10, sn["y_krawedz"] - 14, z_gk + 12, D.ZAB_E["x_lico"] - 10, sn["y_krawedz"] + 2, z_gk + 24), M_["led_sufit"], bevel=0)

    # Ściana północna (SW12) — dół gres, góra od +850 do +2800 płytka ryflowana 3D!
    box("Sciana_N_dol", (D.XW, D.YN_G, 0, D.XE, D.YN + 240, 855), M_["gres_ns"], bevel=0)
    box("Sciana_N_tlo", (D.XW, D.YN_G + 4, 850, D.XE, D.YN + 240, D.H_STROP), M_["ryfel"], bevel=0)
    me = bpy.data.meshes.new("Ryfle_N_3D")
    bm = bmesh.new()
    x = D.XW_G + 10
    while x < D.XE_G - 10:
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation((x * MM, (D.YN_G + 2) * MM, 1825 * MM))
            @ Matrix.Diagonal((18 * MM, 6 * MM, 1950 * MM, 1.0)),
        )
        x += 26
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=2.5 * MM, segments=2, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    o_ryf = bpy.data.objects.new("Ryfle_N_3D", me)
    bpy.context.collection.objects.link(o_ryf)
    o_ryf.data.materials.append(M_["ryfel"])
    _wygladz(o_ryf)

    # Ściana południowa (SW14) z WNĘKĄ OD ŚCIANY DO ŚCIANY (pełne 1790 mm: x = 15625..17415!)
    wn = D.KABINA["wneka"]
    box("Sciana_S_dol", (D.XW, D.YS - 120, 0, D.XE, D.YS_G, wn["z0"]), M_["gres_ns"], bevel=1.0)
    box("Sciana_S_gora", (D.XW, D.YS - 120, wn["z1"], D.XE, D.YS_G, D.H_STROP), M_["gres_ns"], bevel=1.0)
    # Plecy, półka i sufit wnęki biegnącej od ściany W aż do przedścianki E!
    box("Wneka_plecy", (wn["x0"] - 15, wn["y0"] - 20, wn["z0"] - 10, wn["x1"] + 15, wn["y0"], wn["z1"] + 10), M_["gres_wn"], bevel=0)
    box("Wneka_polka", (wn["x0"] - 5, wn["y0"], wn["z0"] - 12, wn["x1"] + 5, D.YS_G + 2, wn["z0"]), M_["gres_wn"], bevel=1.0)
    box("Wneka_sufit", (wn["x0"] - 5, wn["y0"], wn["z1"], wn["x1"] + 5, D.YS_G + 2, wn["z1"] + 12), M_["gres_wn"], bevel=1.0)
    # Ciągły profil LED IP67 (177 cm od ściany do ściany!)
    box("Wneka_LED_profil", (wn["x0"] + 8, D.YS_G - 26, wn["z1"] - 10, wn["x1"] - 8, D.YS_G - 12, wn["z1"]), M_["led_wneka"], bevel=0)

    # Ściana zachodnia (SW13/SW15) z otworem drzwi D-1.05 (-9249..-8329, h 2080)
    dr = D.DRZWI
    box("Sciana_W_N", (D.XW - 135, dr["y1"], 0, D.XW_G, D.YN, D.H_STROP), M_["gres_ew"], bevel=1.0)
    box("Sciana_W_S", (D.XW - 135, D.YS - 120, 0, D.XW_G, dr["y0"], D.H_STROP), M_["gres_ew"], bevel=1.0)
    box("Sciana_W_nad", (D.XW - 135, dr["y0"], dr["z1"], D.XW_G, dr["y1"], D.H_STROP), M_["gres_ew"], bevel=1.0)
    # Drzwi D-1.05 (ościeżnica bez nakładania narożników + klamka ze stali szczotkowanej!)
    box("Drzwi_osc_N", (D.XW - 135, dr["y1"] - 42, 0, D.XW_G + 14, dr["y1"] + 58, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_S", (D.XW - 135, dr["y0"] - 58, 0, D.XW_G + 14, dr["y0"] + 42, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_G", (D.XW - 135, dr["y0"] - 58, dr["z1"] - 42, D.XW_G + 14, dr["y1"] + 58, dr["z1"] + 58), M_["drzwi"], bevel=2.0)
    box("Drzwi_skrzydlo", (D.XW - 70, dr["y0"] + 44, 8, D.XW - 25, dr["y1"] - 44, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    walec("Drzwi_roz", (dr["y0"] + 100, 1020), 26, D.XW - 26, D.XW - 16, M_["armatura"], os_="x")
    walec("Drzwi_trz", (dr["y0"] + 100, 1020), 9, D.XW - 16, D.XW + 34, M_["armatura"], os_="x")
    box("Drzwi_klamka", (D.XW + 22, dr["y0"] + 90, 1012, D.XW + 38, dr["y0"] + 215, 1028), M_["armatura"], bevel=3.0)
    walec("Drzwi_wc_roz", (dr["y0"] + 100, 940), 22, D.XW - 26, D.XW - 16, M_["armatura"], os_="x")
    box("Drzwi_wc_pokr", (D.XW - 16, dr["y0"] + 94, 922, D.XW + 6, dr["y0"] + 106, 958), M_["armatura"], bevel=2.0)

    # Ściana wschodnia (SZ) z oknem O3-1.05 (-9169..-8329, z=0..2300, mleczne do +1600)
    ok = D.OKNO
    box("Sciana_E_N", (D.XE_G, ok["y1"], 0, D.XE + 260, D.YN, D.H_STROP), M_["gres_ew"], bevel=1.0)
    box("Sciana_E_S", (D.XE_G, D.YS - 120, 0, D.XE + 260, ok["y0"], D.H_STROP), M_["gres_ew"], bevel=1.0)
    box("Sciana_E_nad", (D.XE_G, ok["y0"], ok["z1"], D.XE + 260, ok["y1"], D.H_STROP), M_["gres_ew"], bevel=1.0)
    ox0, ox1 = D.XE + 65, D.XE + 145
    box("Okno_glif_S", (D.XE_G, ok["y0"] - 12, 0, ox1, ok["y0"] + 6, ok["z1"]), M_["gres_ns"], bevel=0.5)
    box("Okno_glif_N", (D.XE_G, ok["y1"] - 6, 0, ox1, ok["y1"] + 12, ok["z1"]), M_["gres_ns"], bevel=0.5)
    box("Okno_glif_G", (D.XE_G, ok["y0"] - 12, ok["z1"] - 6, ox1, ok["y1"] + 12, ok["z1"] + 12), M_["gres_pod"], bevel=0.5)
    box("Okno_prog_D", (D.XE_G, ok["y0"] - 12, -12, ox1, ok["y1"] + 12, 8), M_["gres_pod"], bevel=0.5)
    r_gr = 68
    box("Okno_rama_L", (ox0, ok["y0"] - 4, r_gr, ox1, ok["y0"] + r_gr, ok["z1"] - r_gr), M_["woodec"], bevel=2.0)
    box("Okno_rama_P", (ox0, ok["y1"] - r_gr, r_gr, ox1, ok["y1"] + 4, ok["z1"] - r_gr), M_["woodec"], bevel=2.0)
    box("Okno_rama_D", (ox0, ok["y0"] - 4, -4, ox1, ok["y1"] + 4, r_gr), M_["woodec"], bevel=2.0)
    box("Okno_rama_G", (ox0, ok["y0"] - 4, ok["z1"] - r_gr, ox1, ok["y1"] + 4, ok["z1"] + 4), M_["woodec"], bevel=2.0)
    box("Okno_szyba_mleczna", (ox0 + 32, ok["y0"] + r_gr, r_gr, ox0 + 46, ok["y1"] - r_gr, ok["z_mleczne"]), M_["mleczne"], bevel=0)
    box("Okno_szyba_gora", (ox0 + 34, ok["y0"] + r_gr, ok["z_mleczne"], ox0 + 44, ok["y1"] - r_gr, ok["z1"] - r_gr), M_["szklo_o"], bevel=0)
    box("Okno_klamka_b", (ox0 - 10, ok["y1"] - 42, 1080, ox0 + 2, ok["y1"] - 16, 1145), M_["armatura"], bevel=2.0)
    box("Okno_klamka_r", (ox0 - 38, ok["y1"] - 36, 1005, ox0 - 18, ok["y1"] - 22, 1122), M_["armatura"], bevel=2.0)

    # Przedścianka instalacyjna E (17415..17625, -10974..-9169) — dociągnięta pod sufit GK H2!
    ze = D.ZAB_E
    box("ZabE_prysznic", (ze["x_lico"], D.YS - 120, 0, D.XE, ze["y_split"], D.H_STROP), M_["gres_ew"], bevel=1.5)
    box("ZabE_WC_dol", (ze["x_lico"], ze["y_split"], 0, D.XE, ze["y1"], ze["z_wc_polka"]), M_["gres_ew"], bevel=1.5)
    box("ZabE_WC_polka", (ze["x_lico"] - 3, ze["y_split"], ze["z_wc_polka"] - 14, D.XE, ze["y1"], ze["z_wc_polka"] + 6), M_["gres_pod"], bevel=1.5)
    # Zlicowana MONOLITYCZNA szafka dębowa nadstelażowa od razu nad Geberitem (+121,5..+264,5 cm — BEZ otwartej półki!)
    ym = (ze["y_split"] + ze["y1"]) / 2.0
    box("ZabE_szafka_korp", (ze["x_lico"] + 20, ze["y_split"] + 6, ze["z_szafka0"], D.XE - 2, ze["y1"] - 6, ze["z_szafka1"]), M_["dab"], bevel=1.0)
    box("ZabE_front_S", (ze["x_lico"], ze["y_split"] + 4, ze["z_szafka0"], ze["x_lico"] + 19, ym - 2, ze["z_szafka1"]), M_["dab"], bevel=1.5)
    box("ZabE_front_N", (ze["x_lico"], ym + 2, ze["z_szafka0"], ze["x_lico"] + 19, ze["y1"] - 4, ze["z_szafka1"]), M_["dab"], bevel=1.5)


# ====================================================================== 4. Kabina Radaway Essenza Pro DWJ + armatura stal szczotkowana
def kabina_radaway_i_armatura(M_):
    kb = D.KABINA
    ys = kb["y_szklo"]

    # Odpływ liniowy Viega Advantix Vario 800 (stal szczotkowana)
    od = kb["odplyw"]
    box("Odplyw_ramka", (od["x0"], od["y0"], 0, od["x1"], od["y1"], 3), M_["stal_c"], bevel=0.5)
    box("Odplyw_ruszt", (od["x0"] + 5, od["y0"] + 5, 1, od["x1"] - 5, od["y1"] - 5, 4), M_["armatura"], bevel=0.5)

    # KABINA 3-ELEMENTOWA RADAWAY ESSENZA PRO DWJ+S (179×200 cm, stal szczotkowana):
    # 1) Stała tafla W (300 mm — osłania wiszące ręczniki L05 i zapewnia +20 cm czystego luzu dla drzwi!)
    box("Radaway_stalaW", (kb["x_stalaW0"] + 10, ys - 4, 4, kb["x_stalaW1"] - 4, ys + 4, kb["z1"]), M_["szklo"], bevel=0.5)
    box("Radaway_profil_W", (kb["x0"] - 1, ys - 9, 0, kb["x0"] + 14, ys + 9, kb["z1"]), M_["armatura"], bevel=1.0)
    # Krótki dyskretny wspornik przyścienny dla stałej tafli W (30 cm)
    box("Radaway_wspW_uchw", (kb["x_stalaW1"] - 44, ys - 11, kb["z1"] - 36, kb["x_stalaW1"] - 6, ys + 11, kb["z1"] + 2), M_["armatura"], bevel=2.0)
    rura_krzywa("Radaway_wspornikW", [(kb["x_stalaW1"] - 25, ys - 6, kb["z1"] - 18), (kb["x0"] - 2, ys - 290, kb["z1"] - 18)], 6.5, M_["armatura"])
    walec("Radaway_wspW_roz", (ys - 290, kb["z1"] - 18), 16, kb["x0"] - 2, kb["x0"] + 10, M_["armatura"], os_="x", seg=20)
    # 2) Drzwi uchylne wahadłowe 180° (740 mm, x=15925..16665 — ZERO kolizji z ręcznikami i WC!)
    box("Radaway_drzwi", (kb["x_drzwi0"] + 4, ys - 4, 10, kb["x_drzwi1"] - 4, ys + 4, kb["z1"]), M_["szklo"], bevel=0.5)
    # 3) Stała tafla E (750 mm, x=16665..17415 — chroni strefę WC) + profil U + skośny wspornik do ściany E
    box("Radaway_stalaE", (kb["x_stala0"] + 4, ys - 4, 4, kb["x_stala1"] - 10, ys + 4, kb["z1"]), M_["szklo"], bevel=0.5)
    box("Radaway_profil_E", (kb["x1"] - 14, ys - 9, 0, kb["x1"] + 1, ys + 9, kb["z1"]), M_["armatura"], bevel=1.0)
    box("Radaway_listwa_D", (kb["x0"], ys - 6, 0, kb["x1"], ys + 6, 9), M_["armatura"], bevel=1.0)
    # 4) 2 precyzyjne zawiasy szkło-szkło Radaway Essenza Pro (stal szczotkowana, x=16665)
    xz = kb["x_zawias"]
    for hz in (310, 1690):
        box(f"Radaway_zawias_plyt_{hz}", (xz - 46, ys - 7, hz - 32, xz + 46, ys + 10, hz + 32), M_["armatura"], bevel=2.5)
        walec(f"Radaway_zawias_os_{hz}", (xz, ys + 12), 11, hz - 34, hz + 34, M_["armatura"], os_="z", seg=24)
    # 5) Wspornik skośny Radaway na tafli stałej E (x=16705 → ściana E)
    box("Radaway_wsp_uchw", (xz + 18, ys - 12, kb["z1"] - 42, xz + 66, ys + 12, kb["z1"] + 2), M_["armatura"], bevel=2.0)
    rura_krzywa("Radaway_wspornik", [(xz + 42, ys - 8, kb["z1"] - 20), (D.ZAB_E["x_lico"] + 2, -10420, kb["z1"] - 20)], 7.5, M_["armatura"])
    walec("Radaway_wsp_roz", (-10420, kb["z1"] - 20), 20, D.ZAB_E["x_lico"] - 12, D.ZAB_E["x_lico"] + 2, M_["armatura"], os_="x", seg=24)
    # 6) Elegancki relingowy pochwyt drzwi uchylnych (stal szczotkowana) przy krawędzi W drzwi (x = 16005 — 38 cm od ściany W!)
    hx = kb["x_drzwi0"] + 80
    walec("Radaway_pochwyt_zew", (hx, ys + 46), 8, 900, 1240, M_["armatura"], os_="z", seg=24)
    walec("Radaway_pochwyt_wew", (hx, ys - 42), 8, 900, 1240, M_["armatura"], os_="z", seg=24)
    for hz in (935, 1205):
        walec(f"Radaway_pochwyt_dyst_{hz}", (hx, hz), 6, ys - 42, ys + 46, M_["armatura"], os_="y", seg=18)

    # ARMATURA HANSGROHE ZE STALI SZCZOTKOWANEJ (Raindance S 300 + ShowerSelect + słuchawka z wężem!)
    des = kb["deszczownica"]
    xe = D.ZAB_E["x_lico"]
    walec("Raindance_roz", (des["y"], des["z"] + 45), 32, xe - 10, xe + 2, M_["armatura"], os_="x", seg=32)
    walec("Raindance_ramie", (des["y"], des["z"] + 45), 11, des["x"], xe, M_["armatura"], os_="x", seg=28)
    walec("Raindance_kolanko", (des["x"], des["y"]), 11, des["z"], des["z"] + 50, M_["armatura"], os_="z", seg=28)
    walec("Raindance_talerz", (des["x"], des["y"]), des["r"], des["z"] - 14, des["z"], M_["armatura"], os_="z", seg=56)
    walec("Raindance_dysze", (des["x"], des["y"]), des["r"] - 10, des["z"] - 16, des["z"] - 13, M_["stal_c"], os_="z", seg=56)

    bat = kb["bateria"]
    box("Termostat_roz", (xe - 13, bat["y"] - 78, bat["z"] - 78, xe + 2, bat["y"] + 78, bat["z"] + 78), M_["armatura"], bevel=4.0)
    walec("Termostat_pokr", (bat["y"], bat["z"] - 26), 24, xe - 48, xe - 12, M_["armatura"], os_="x", seg=32)
    for dy in (-32, 32):
        walec(f"Termostat_przyc_{dy}", (bat["y"] + dy, bat["z"] + 34), 17, xe - 26, xe - 12, M_["armatura"], os_="x", seg=24)

    sl = kb["sluchawka"]
    walec("Drazek_pion", (xe - 52, sl["y"]), 10, sl["z0"], sl["z1"], M_["armatura"], os_="z", seg=24)
    for sz in (sl["z0"] + 30, sl["z1"] - 30):
        walec(f"Drazek_uchw_{sz}", (sl["y"], sz), 14, xe - 56, xe + 2, M_["armatura"], os_="x", seg=24)
    walec("Sluchawka_trzon", (xe - 72, sl["y"]), 11, 1340, 1480, M_["armatura"], os_="z", seg=24)
    walec("Sluchawka_glow", (xe - 78, sl["y"]), 48, 1480, 1502, M_["armatura"], os_="z", seg=32)
    # Realistyczny zwisający wąż prysznicowy (stal szczotkowana!) od przyłącza ściennego do słuchawki
    walec("Waz_przylacze", (sl["y"], 910), 18, xe - 26, xe + 2, M_["armatura"], os_="x", seg=20)
    rura_krzywa("Waz_prysznicowy", [
        (xe - 24, sl["y"], 910), (xe - 62, sl["y"] + 15, 760),
        (xe - 78, sl["y"] + 10, 690), (xe - 72, sl["y"], 960), (xe - 72, sl["y"], 1345),
    ], 6.5, M_["armatura"])

    # Kosmetyki w długiej wnęce od ściany do ściany (179 cm — symetryczne minimalistyczne grupy!)
    wn = kb["wneka"]
    butelki = [
        (15890, 36, 205, M_["bursztyn"]),
        (16015, 33, 180, M_["bursztyn"]),
        (16145, 31, 155, M_["kamien_d"]),
        (16920, 36, 210, M_["bursztyn"]),
        (17060, 32, 165, M_["osprzet"]),
    ]
    for i, (bx, br, bh, bm_) in enumerate(butelki):
        by = (wn["y0"] + D.YS_G) / 2.0 - 4
        walec(f"Butelka_{i}", (bx, by), br, wn["z0"] + 2, wn["z0"] + bh - 25, bm_, os_="z", seg=28)
        walec(f"Butelka_szyjka_{i}", (bx, by), 10, wn["z0"] + bh - 26, wn["z0"] + bh, M_["armatura"], os_="z", seg=16)
        box(f"Butelka_pompka_{i}", (bx - 5, by - 5, wn["z0"] + bh - 6, bx + 5, by + 26, wn["z0"] + bh + 2), M_["armatura"], bevel=1.5)


# ====================================================================== 5. Strefa WC Geberit Acanto (100% GŁADKA!) + elegancki papier
def strefa_wc(M_):
    wc = D.WC
    xe = wc["x_sciana"]
    yc = wc["y_os"]

    # GŁADKA MISKA GEBERIT ACANTO RIMLESS — gładka rzeźbiona bryła warstwowa (ZERO krawędziowego bevela = ZERO ryflowania!)
    def _gladka_misa(nm, z_levels, x_back, mat, sub=2):
        """Tworzy idealnie gładką ceramikę WC z kolejnych przekrojów D-kształtnych (x_back, x_front, ry, z)."""
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        n_arc = 36
        rings = []
        for z_mm, x_f, ry in z_levels:
            x_cyl = x_f + ry
            pts2d = [(x_back, yc - ry), (x_cyl, yc - ry)]
            for i in range(1, n_arc):
                a = -math.pi / 2.0 - math.pi * i / n_arc
                pts2d.append((x_cyl + ry * math.cos(a), yc + ry * math.sin(a)))
            pts2d.append((x_cyl, yc + ry))
            pts2d.append((x_back, yc + ry))
            rings.append([bm.verts.new((px * MM, py * MM, z_mm * MM)) for px, py in pts2d])
        n = len(rings[0])
        for ir in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([rings[ir][i], rings[ir][j], rings[ir + 1][j], rings[ir + 1][i]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(mat)
        sd = o.modifiers.new("Smooth", "SUBSURF")
        sd.levels = sd.render_levels = sub
        _wygladz(o)
        return o

    # Miska: elegancko zwęża się u dołu jak prawdziwy Geberit Acanto / ONE
    _gladka_misa("WC_Geberit_misa", [
        (135, xe - 370, 125),
        (165, xe - 455, 152),
        (235, xe - 515, 173),
        (345, xe - 530, 180),
        (395, xe - 530, 180),
        (402, xe - 524, 175),
    ], xe + 4, M_["ceramika"], sub=2)
    # Cienka, idealnie gładka deska slim + pokrywa Geberit
    _gladka_misa("WC_Geberit_deska", [
        (403, xe - 524, 175),
        (409, xe - 528, 178),
        (416, xe - 524, 175),
    ], xe - 36, M_["ceramika"], sub=2)
    _gladka_misa("WC_Geberit_pokrywa", [
        (418, xe - 522, 174),
        (425, xe - 526, 176),
        (432, xe - 520, 172),
    ], xe - 40, M_["ceramika"], sub=2)

    # Przycisk Geberit Sigma 30 — STAL SZCZOTKOWANA!
    box("Geberit_plytka", (xe - 11, yc - 123, wc["przycisk_z"] - 82, xe + 2, yc + 123, wc["przycisk_z"] + 82), M_["armatura"], bevel=2.5)
    box("Geberit_przyc1", (xe - 15, yc - 92, wc["przycisk_z"] - 42, xe - 9, yc - 8, wc["przycisk_z"] + 42), M_["stal_c"], bevel=2.0)
    box("Geberit_przyc2", (xe - 15, yc + 10, wc["przycisk_z"] - 42, xe - 9, yc + 76, wc["przycisk_z"] + 42), M_["stal_c"], bevel=2.0)

    # Bidetta Hansgrohe S — STAL SZCZOTKOWANA (strona S od miski + subtelny wąż!)
    bd = wc["bidetta"]
    box("Bidetta_roz", (xe - 13, bd["y"] - 32, bd["z"] - 32, xe + 2, bd["y"] + 32, bd["z"] + 32), M_["armatura"], bevel=3.0)
    walec("Bidetta_raczka", (xe - 44, bd["y"]), 11, bd["z"] - 35, bd["z"] + 78, M_["armatura"], os_="z", seg=24)
    rura_krzywa("Bidetta_waz", [
        (xe - 26, bd["y"], bd["z"] - 22), (xe - 52, bd["y"] - 10, bd["z"] - 140),
        (xe - 44, bd["y"], bd["z"] - 34),
    ], 5.0, M_["armatura"])

    # ŚCIENNY UCHWYT PAPIERU TOALETOWEGO ZE STALI SZCZOTKOWANEJ Z PÓŁECZKĄ NA TELEFON (Keuco / Hansgrohe AddStoris):
    # Zamontowany solidnie na froncie zabudowy Geberitu po lewej od miski (BEZ stojaka na podłodze!), 8 cm za rogiem od ukrytego GN-WC!
    pa = wc["papier"]
    py, zp, zt = pa["y"], pa["z_papier"], pa["z_polka"]
    pw, pd = pa["szer"] / 2.0, pa["gleb"]
    # Solidna płaska płyta montażowa przylegająca idealnie do płytek zabudowy Geberitu
    box("Papier_plyta_tyl", (xe - 5, py - pw, zt - 38, xe + 2, py + pw, zt + 6), M_["armatura"], bevel=1.5)
    # Górna elegancka płaska półeczka odkładcza na telefon (144×98 mm, h=+72 cm) z subtelnym przednim rantem i matową wkładką
    box("Papier_polka_tel", (xe - pd, py - pw, zt - 4, xe - 4, py + pw, zt + 2), M_["armatura"], bevel=1.5)
    box("Papier_polka_rant", (xe - pd, py - pw, zt + 1, xe - pd + 5, py + pw, zt + 7), M_["armatura"], bevel=1.0)
    box("Papier_polka_mata", (xe - pd + 10, py - pw + 10, zt + 1.5, xe - 12, py + pw - 10, zt + 3.2), M_["stal_c"], bevel=0.5)
    # Pionowe ramię boczne (od strony okna/północy) + poziomy płaski trzpień na rolkę otwarty od strony miski WC
    box("Papier_ramie_pion", (xe - 56, py + pw - 16, zp - 10, xe - 40, py + pw - 6, zt - 3), M_["armatura"], bevel=1.5)
    box("Papier_trzpień", (xe - 54, py - pw + 16, zp - 4, xe - 42, py + pw - 8, zp + 4), M_["armatura"], bevel=1.5)
    box("Papier_stoper", (xe - 55, py - pw + 14, zp - 4, xe - 41, py - pw + 20, zp + 16), M_["armatura"], bevel=1.2)
    # Realistyczna rolka papieru (Ø100×98 mm) nasunięta osiowo wzdłuż Y (równolegle do ściany Geberitu!)
    me_r = bpy.data.meshes.new("Papier_rolka_mesh")
    bm_r = bmesh.new()
    y_r0, y_r1 = py - 49, py + 49
    xc_r, zc_r = xe - 48, zp - 18
    r_out, r_in = 48.0, 20.0
    n_s = 36
    v_o0, v_o1, v_i0, v_i1 = [], [], [], []
    for i in range(n_s):
        a = 2.0 * math.pi * i / n_s
        ca, sa = math.cos(a), math.sin(a)
        v_o0.append(bm_r.verts.new(((xc_r + r_out * ca) * MM, y_r0 * MM, (zc_r + r_out * sa) * MM)))
        v_o1.append(bm_r.verts.new(((xc_r + r_out * ca) * MM, y_r1 * MM, (zc_r + r_out * sa) * MM)))
        v_i0.append(bm_r.verts.new(((xc_r + r_in * ca) * MM, y_r0 * MM, (zc_r + r_in * sa) * MM)))
        v_i1.append(bm_r.verts.new(((xc_r + r_in * ca) * MM, y_r1 * MM, (zc_r + r_in * sa) * MM)))
    for i in range(n_s):
        j = (i + 1) % n_s
        bm_r.faces.new([v_o0[i], v_o0[j], v_o1[j], v_o1[i]])
        bm_r.faces.new([v_i0[j], v_i0[i], v_i1[i], v_i1[j]])
        bm_r.faces.new([v_i0[i], v_o0[i], v_o0[j], v_i0[j]])
        bm_r.faces.new([v_o1[i], v_i1[i], v_i1[j], v_o1[j]])
    bm_r.to_mesh(me_r)
    bm_r.free()
    o_rol = bpy.data.objects.new("Papier_rolka", me_r)
    bpy.context.collection.objects.link(o_rol)
    o_rol.data.materials.append(M_["papier"])
    _wygladz(o_rol)
    box("Papier_listek", (xc_r - 49.5, y_r0 + 1, zc_r - 92, xc_r - 48.0, y_r1 - 1, zc_r - 2), M_["papier"], bevel=0)

    # PODWIESZANA ŚCIENNA SZCZOTKA WC ZE STALI SZCZOTKOWANEJ (po prawej od miski, pod bidettą — 13,5 cm nad podłogą!)
    sz = wc["szczotka"]
    szy = sz["y"]
    walec("Szczotka_roz", (szy, sz["z0"] + 130), 22, xe - 10, xe + 2, M_["armatura"], os_="x", seg=24)
    box("Szczotka_uchw", (xe - 72, szy - 10, sz["z0"] + 124, xe - 8, szy + 10, sz["z0"] + 136), M_["armatura"], bevel=1.5)
    walec("Szczotka_poj", (xe - 68, szy), 44, sz["z0"], sz["z0"] + 175, M_["armatura"], os_="z", seg=32)
    walec("Szczotka_pokr", (xe - 68, szy), 45, sz["z0"] + 174, sz["z0"] + 186, M_["armatura"], os_="z", seg=32)
    walec("Szczotka_trzon", (xe - 68, szy), 7, sz["z0"] + 184, sz["z1"], M_["armatura"], os_="z", seg=18)

    # DYSKRETNE GNIAZDO ŁADOWARKI GN-WC NA PÓŁNOCNYM BOKU PRZEDŚCIANKI (y = -9169, h = +76 cm — NIEWIDOCZNE Z FRONTU GEBERITU!)
    gnw = D.PUNKTY_EL["GN-WC"]
    box("GNWC_ramka", (gnw["x"] - 43, gnw["y"] - 2, gnw["z"] - 43, gnw["x"] + 43, gnw["y"] + 8, gnw["z"] + 43), M_["osprzet"], bevel=1.5)
    box("GNWC_klapka", (gnw["x"] - 26, gnw["y"] + 7, gnw["z"] - 26, gnw["x"] + 26, gnw["y"] + 12, gnw["z"] + 26), M_["osprzet"], bevel=1.2)


# ====================================================================== 6. Zabudowa umywalkowa Corian 196 + gładka szafka lustrzana (ZERO LED na lustrze!)
def zabudowa_umywalkowa(M_):
    u = D.UMYWALKA
    z_top_korp = u["z1"] - u["blat_gr"]
    # Blendy boczne 40 mm po obu stronach szuflad (cofnięte o 4 mm od frontów = elegancka ramka dystansowa, ZERO kolizji!)
    box("Umyw_blenda_W", (D.XW_G, u["y0"] + 4, u["z0"], u["x0"] - 2, u["y1"], z_top_korp), M_["dab"], bevel=1.0)
    box("Umyw_blenda_E", (u["x1"] + 2, u["y0"] + 4, u["z0"], D.XE_G, u["y1"], z_top_korp), M_["dab"], bevel=1.0)
    box("Umyw_korpus", (u["x0"], u["y0"] + 20, u["z0"], u["x1"], u["y1"], z_top_korp - 125), M_["dab"], bevel=1.0)
    box("Umyw_bok_L", (u["x0"], u["y0"] + 20, z_top_korp - 125, u["x0"] + 22, u["y1"], z_top_korp), M_["dab"], bevel=0.5)
    box("Umyw_bok_P", (u["x1"] - 22, u["y0"] + 20, z_top_korp - 125, u["x1"], u["y1"], z_top_korp), M_["dab"], bevel=0.5)

    # 2×2 PEŁNE SZUFLADY dąb F2 z delikatnymi listwami uchwytowymi ze stali szczotkowanej!
    xm = (u["x0"] + u["x1"]) / 2.0
    zm = (u["z0"] + z_top_korp) / 2.0
    for nm, fx0, fx1, fz0, fz1 in [
        ("Szufl_L_D", u["x0"] + 2,  xm - 2,      u["z0"] + 2, zm - 2),
        ("Szufl_L_G", u["x0"] + 2,  xm - 2,      zm + 2,      z_top_korp - 3),
        ("Szufl_P_D", xm + 2,       u["x1"] - 2, u["z0"] + 2, zm - 2),
        ("Szufl_P_G", xm + 2,       u["x1"] - 2, zm + 2,      z_top_korp - 3),
    ]:
        box(nm, (fx0, u["y0"], fz0, fx1, u["y0"] + 20, fz1), M_["dab"], bevel=1.8)
        box(nm + "_uchw", (fx0 + 18, u["y0"] + 2, fz1 - 12, fx1 - 18, u["y0"] + 18, fz1 - 2), M_["stal_c"], bevel=0.5)

    # LED nocny Ł3 pod szafką dębową
    box("LED_L3_profil", (u["x0"] + 30, u["y0"] + 55, u["z0"] - 8, u["x1"] - 30, u["y0"] + 72, u["z0"]), M_["led_noc"], bevel=0)

    # ZATWIERDZONY BLAT CORIAN GLACIER WHITE 196×52 cm z 2 wyfrezowanymi misami + baterie STAL SZCZOTKOWANA!
    mw, md, mh = u["misa_w"], u["misa_d"], u["misa_h"]
    y_m1 = u["y1"] - 105
    y_m0 = y_m1 - md
    z_top = u["z1"]
    z_bot = z_top - u["blat_gr"]
    axL, axR = u["osie_x"]
    box("Corian_pas_tyl", (D.XW_G, y_m1, z_bot, D.XE_G, u["y1"], z_top), M_["corian"], bevel=2.0)
    box("Corian_pas_przod", (D.XW_G, u["y0"], z_bot, D.XE_G, y_m0, z_top), M_["corian"], bevel=2.0)
    box("Corian_deck_L", (D.XW_G, y_m0, z_bot, axL - mw / 2.0, y_m1, z_top), M_["corian"], bevel=1.5)
    box("Corian_deck_S", (axL + mw / 2.0, y_m0, z_bot, axR - mw / 2.0, y_m1, z_top), M_["corian"], bevel=1.5)
    box("Corian_deck_P", (axR + mw / 2.0, y_m0, z_bot, D.XE_G, y_m1, z_top), M_["corian"], bevel=1.5)
    for i, ax in enumerate((axL, axR)):
        mx0, mx1 = ax - mw / 2.0, ax + mw / 2.0
        zd = z_top - mh
        box(f"Misa_{i}_dno", (mx0 - 12, y_m0 - 12, zd - 14, mx1 + 12, y_m1 + 12, zd), M_["corian"], bevel=2.0)
        box(f"Misa_{i}_L", (mx0 - 14, y_m0, zd, mx0 + 4, y_m1, z_top - 4), M_["corian"], bevel=3.0)
        box(f"Misa_{i}_P", (mx1 - 4, y_m0, zd, mx1 + 14, y_m1, z_top - 4), M_["corian"], bevel=3.0)
        box(f"Misa_{i}_T", (mx0, y_m1 - 4, zd, mx1, y_m1 + 14, z_top - 4), M_["corian"], bevel=3.0)
        box(f"Misa_{i}_F", (mx0, y_m0 - 14, zd, mx1, y_m0 + 4, z_top - 4), M_["corian"], bevel=3.0)
        walec(f"Misa_{i}_korek", (ax, (y_m0 + y_m1) / 2.0 + 15), 24, zd - 1, zd + 3, M_["armatura"], os_="z", seg=32)
        # Bateria stojąca Hansgrohe Talis E 110 — STAL SZCZOTKOWANA!
        by = u["y1"] - 56
        walec(f"Bat_{i}_korpus", (ax, by), 21, z_top, z_top + 165, M_["armatura"], os_="z", seg=32)
        box(f"Bat_{i}_wylewka", (ax - 12, by - 128, z_top + 112, ax + 12, by, z_top + 132), M_["armatura"], bevel=4.0)
        box(f"Bat_{i}_dzwignia", (ax - 11, by - 78, z_top + 166, ax + 11, by + 16, z_top + 177), M_["armatura"], bevel=3.0)

    # SZAFKA LUSTRZANA 196×105 cm — 3 CZYSTE GŁADKIE TAFLE LUSTRZANE (ZERO LED NA SZKLE!)
    # + LED POD SZAFKĄ (Ł2d) + ukryte gniazda od spodu (GN50a, GN50b — niewidoczne na ścianie!)
    lu = u["lustro"]
    box("Lustro_korpus", (lu["x0"], lu["y0"] + 18, lu["z0"], lu["x1"], lu["y1"], lu["z1"]), M_["dab"], bevel=1.0)
    w3 = (lu["x1"] - lu["x0"]) / 3.0
    for k in range(3):
        lx0 = lu["x0"] + k * w3 + 1.2
        lx1 = lu["x0"] + (k + 1) * w3 - 1.2
        box(f"Lustro_tafla_{k}", (lx0, lu["y0"], lu["z0"], lx1, lu["y0"] + 16, lu["z1"]), M_["lustro"], bevel=0.8)
    # Listwa LED Ł2d wpuszczona w spód szafki lustrzanej (świeci w dół na blat Corian i ryfle!)
    box("LED_L2d_profil", (lu["x0"] + 25, lu["led_dol_y"] - 8, lu["z0"] - 4, lu["x1"] - 25, lu["led_dol_y"] + 8, lu["z0"] + 2), M_["led_szafka"], bevel=0)

    # Dekoracje na blatach Corian (27 / 38 / 27 cm) — ZERO gniazd na płytce ryflowanej!
    cx = (axL + axR) / 2.0
    box("Blat_taca", (cx - 115, u["y1"] - 185, z_top, cx + 115, u["y1"] - 65, z_top + 14), M_["kamien_d"], bevel=3.0)
    walec("Blat_mydlo1", (cx - 55, u["y1"] - 125), 32, z_top + 14, z_top + 155, M_["bursztyn"], os_="z", seg=28)
    walec("Blat_mydlo1_p", (cx - 55, u["y1"] - 125), 9, z_top + 154, z_top + 185, M_["armatura"], os_="z", seg=16)
    walec("Blat_mydlo2", (cx + 25, u["y1"] - 125), 28, z_top + 14, z_top + 135, M_["bursztyn"], os_="z", seg=28)
    walec("Blat_kubek", (cx + 85, u["y1"] - 125), 28, z_top + 14, z_top + 108, M_["kamien_d"], os_="z", seg=28)
    # Prawy blat: miękko zwinięty ręcznik (warstwowy rulon z otworem)
    walec("Blat_recznik_P", (17460, u["y1"] - 210), 40, z_top, z_top + 140, M_["recz_k"], os_="z", seg=32)
    # Lewy blat: kamienny wazonik z eukaliptusem
    walec("Blat_wazon_L", (15770, u["y1"] - 130), 40, z_top, z_top + 140, M_["kamien_d"], os_="z", seg=28)
    for ang, dz in ((-0.18, 220), (0.06, 260), (0.24, 195)):
        o_g = walec(f"Galazka_{dz}", (15770, u["y1"] - 130), 3.5, z_top + 125, z_top + 125 + dz, M_["zielony"], os_="z", seg=10)
        o_g.rotation_euler = (ang * 0.7, ang, 0)
        for h_l in range(40, dz - 10, 38):
            kula(f"Lisc_{dz}_{h_l}", (15770 + math.sin(ang) * h_l + (18 if h_l % 76 == 40 else -18),
                                      u["y1"] - 130 + math.cos(ang) * 14, z_top + 125 + h_l),
                 14, 6, 18, M_["zielony"], seg=12)


# ====================================================================== 7. Realistyczne ręczniki, 4 wieszaki L05, KL5+KL5-ROL (BEZ PN1!)
def wieszaki_i_osprzet(M_, pora):
    wi = D.WIESZAKI
    xw = D.XW_G
    # Rozszerzona dębowa listwa + 4 haczyki ze stali szczotkowanej (po usunięciu tabletu PN1!)
    box("Wieszak_listwa", (xw, wi["y0"], wi["z_listwa"] - 30, xw + 20, wi["y1"], wi["z_listwa"] + 30), M_["dab"], bevel=2.5)
    tkaniny = [M_["recz_b"], M_["recz_s"], M_["recz_k"], M_["recz_t"]]
    dlugosci = [720, 770, 690, 0]   # 3 realistyczne ręczniki z naturalnymi fałdami + 1 wolny haczyk na szlafrok!
    for i, hy in enumerate(wi["haczyki_y"]):
        walec(f"Haczyk_{i}", (hy, wi["z_listwa"]), 9, xw + 18, xw + 52, M_["armatura"], os_="x", seg=24)
        walec(f"Haczyk_k_{i}", (hy, wi["z_listwa"]), 12, xw + 50, xw + 58, M_["armatura"], os_="x", seg=24)
        if dlugosci[i] > 0:
            recznik_wiszacy(f"Recznik_kap_{i}", xw + 12, hy, wi["z_listwa"] + 8, dlugosci[i], 130, tkaniny[i], kier_x=1, seed=i * 2.3 + 0.5)

    # 2 realistyczne ręczniki do rąk WYŻEJ NAD BLATEM (h=+122 cm, dół ręcznika +91 cm > +85 cm blatu = ZERO kolizji z szufladami!)
    for k, (hx, hy, hz), sgn, sd in (("W", wi["recznik_rece_W"], 1, 1.1), ("E", wi["recznik_rece_E"], -1, 3.7)):
        walec(f"Haczyk_rece_{k}", (hy, hz), 9, hx, hx + sgn * 36, M_["armatura"], os_="x", seg=20)
        recznik_wiszacy(f"Recznik_rece_{k}", hx, hy, hz + 6, 310, 95, M_["recz_k"], kier_x=sgn, seed=sd)

    # Elegancka 2-krotna ramka pionowa przy drzwiach (KL5 4-klaw. + KL5-ROL góra/dół — BEZ TABLETU PN1!)
    kl = D.PUNKTY_EL["KL5"]
    kr = D.PUNKTY_EL["KL5-ROL"]
    box("KL5_ramka_2x", (xw, kl["y"] - 43, kl["z"] - 43, xw + 8, kl["y"] + 43, kr["z"] + 43), M_["osprzet"], bevel=1.5)
    # Dolny moduł KL5 (4 klawisze: 2×2)
    for dy in (-18, 18):
        for dz in (-16, 16):
            box(f"KL5_kl_{dy}_{dz}", (xw + 7, kl["y"] + dy - 14, kl["z"] + dz - 13, xw + 12, kl["y"] + dy + 14, kl["z"] + dz + 13), M_["osprzet"], bevel=1.0)
    # Górny moduł KL5-ROL (2 klawisze góra/dół rolety O3-1.05)
    for dy in (-18, 18):
        box(f"KL5R_kl_{dy}", (xw + 7, kr["y"] + dy - 14, kr["z"] - 26, xw + 12, kr["y"] + dy + 14, kr["z"] + 26), M_["osprzet"], bevel=1.0)

    # TS05 (dyskretny czujnik temp. podtynkowy na pasie W między umywalką a drzwiami)
    ts = D.PUNKTY_EL["TS05"]
    box("TS05_ramka", (xw, ts["y"] - 42, ts["z"] - 42, xw + 7, ts["y"] + 42, ts["z"] + 42), M_["osprzet"], bevel=1.5)

    # Oprawy wpuszczane zlicowane z sufitem podwieszanym GK H2 (h=2660 mm — brak wystających tub!)
    oprawy_on = pora == "wieczor"
    for oid in ("Ł1a", "Ł1b", "Ł1c", "Ł6"):
        p = D.PUNKTY_EL[oid]
        walec(f"Opr_{oid}_ramka", (p["x"], p["y"]), 34, D.H - 4, D.H + 2, M_["oprawa_ob"], os_="z", seg=32)
        walec(f"Opr_{oid}_socz", (p["x"], p["y"]), 24, D.H - 5, D.H - 1, M_["oczko_on"] if oprawy_on else M_["oczko_off"], os_="z", seg=28)

    # Wywiew W-1.05 + czujnik wilgoci RH05 + MW3 + głośnik IP65 AU03 (zlicowane w suficie GK!)
    w = D.WENT
    walec("W105_talerz", (w["x"], w["y"]), 72, D.H - 10, D.H, M_["oprawa_ob"], os_="z", seg=36)
    mw = D.PUNKTY_EL["MW3"]
    walec("MW3_czujnik", (mw["x"], mw["y"]), 24, D.H - 6, D.H, M_["oprawa_ob"], os_="z", seg=28)
    au = D.PUNKTY_EL["AU03"]
    walec("AU03_glosnik", (au["x"], au["y"]), 88, D.H - 4, D.H, M_["oprawa_ob"], os_="z", seg=36)


# ====================================================================== 8. Światło (HDRI + realne oprawy + klimatyczne wnęki LED GK!)
def swiat(pora):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Swiat")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    t = nt.nodes.new("ShaderNodeTexEnvironment")
    mp = nt.nodes.new("ShaderNodeMapping")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    t.image = bpy.data.images.load(str(HDRI / ("forest.exr" if pora == "dzien" else "night.exr")))
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(40))
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[1].default_value = {"dzien": 3.4, "wieczor": 0.22, "noc": 0.04}[pora]


def swiatla(pora):
    col = bpy.context.collection

    def obj(nm, ld, loc):
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = Vector([v * MM for v in loc])
        return o

    def area(nm, loc, tgt, sx, sy, e, kol=temp(2700), portal=False):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = e
        ld.shape = "RECTANGLE"
        ld.size = sx * MM
        ld.size_y = sy * MM
        ld.color = kol
        if portal:
            ld.cycles.is_portal = True
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()

    def spot(nm, loc, e, kat=65, kol=temp(3000)):
        ld = bpy.data.lights.new(nm, "SPOT")
        ld.energy = e
        ld.spot_size = math.radians(kat)
        ld.spot_blend = 0.65
        ld.color = kol
        ld.shadow_soft_size = 0.035
        obj(nm, ld, loc)

    ok = D.OKNO
    wn = D.KABINA["wneka"]
    sn = D.KABINA["sufit_nisza"]
    sz = sn["szer_szczeliny"]
    u = D.UMYWALKA
    lu = u["lustro"]

    if pora == "dzien":
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy = 4.2
        d.angle = math.radians(2.0)
        d.color = temp(5400)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        o.rotation_euler = Vector((0.86, -0.25, 0.44)).to_track_quat("Z", "Y").to_euler()
        area("Portal_O3", (D.XE + 210, (ok["y0"] + ok["y1"]) / 2.0, 1150),
             (D.XW, (ok["y0"] + ok["y1"]) / 2.0, 1150), 820, 2250, 1.0, portal=True)
        area("Dyfuzja_O3_dzien", (D.XE + 10, (ok["y0"] + ok["y1"]) / 2.0, 1100),
             (D.XW, (ok["y0"] + ok["y1"]) / 2.0, 1050), 740, 2100, 95.0, kol=temp(5500))
        # Subtelny akcent LED w pełnoszerokościowej wnęce SW14
        area("LED_wneka_d", ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 32, wn["z1"] - 14),
             ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 32, wn["z0"]), 1750, 24, 7.0, temp(2700))
        return

    if pora == "wieczor":
        # Wpuszczane oprawy sufitowe GK (łagodne, bez olśnienia)
        for oid, e, k in (("Ł1a", 24, 54), ("Ł1b", 24, 54), ("Ł1c", 32, 74), ("Ł6", 20, 70)):
            p = D.PUNKTY_EL[oid]
            spot(f"Sw_{oid}", (p["x"], p["y"], D.H - 12), e, kat=k, kol=temp(3000))
        # LED POD szafką lustrzaną (Ł2d, 3000K) — oświetla blat Corian i ryfle
        area("Sw_L2d_pod", ((lu["x0"] + lu["x1"]) / 2.0, lu["led_dol_y"], lu["z0"] - 12),
             ((lu["x0"] + lu["x1"]) / 2.0, lu["led_dol_y"], 850), 1900, 25, 22.0, temp(3000))
        # LED W ZABUDOWIE SUFITU NAD szafką lustrzaną (Ł2g, 3000K) — myje górne ryfle 3D!
        area("Sw_L2g_nad", (16620, D.YN_G - 95, D.H + 10),
             (16620, D.YN_G, 2000), 1920, 30, 26.0, temp(3000))
        # KLIMATYCZNA NISZA SUFITU GK PRYSZNICA — WYŁĄCZNIE PRZY ŚCIANIE POŁUDNIOWEJ SW14 (179 cm nad wnęką kosmetyczną!)
        area("Sw_Sufit_S", ((D.XW_G + D.ZAB_E["x_lico"]) / 2.0, D.YS_G + 48, D.H + 15),
             ((D.XW_G + D.ZAB_E["x_lico"]) / 2.0, D.YS_G, 1300), 1740, 35, 38.0, temp(2700))
        # Wnęka SW14 od ściany do ściany (179 cm LED IP67!)
        area("Sw_LED_wneka", ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 32, wn["z1"] - 14),
             ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 32, wn["z0"]), 1750, 24, 20.0, temp(2700))
        # Podszafkowy LED Ł3
        area("Sw_L3", ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, u["z0"] - 14),
             ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, 0), 1860, 25, 15.0, temp(2700))
        return

    if pora == "noc":
        # Wyłącznie nastrojowe światło nocne LED 2600K (Ł3 + przygaszona wnęka + delikatna poświata sufitu prysznica)
        area("Sw_L3_noc", ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, u["z0"] - 14),
             ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, 0), 1860, 25, 22.0, temp(2600))
        area("Sw_LED_wneka_noc", ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 32, wn["z1"] - 14),
             ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 32, wn["z0"]), 1750, 24, 9.0, temp(2600))
        area("Sw_Sufit_S_noc", ((D.XW_G + D.ZAB_E["x_lico"]) / 2.0, D.YS_G + 45, D.H + 15),
             ((D.XW_G + D.ZAB_E["x_lico"]) / 2.0, D.YS_G, 1300), 1720, 35, 8.0, temp(2600))


# ====================================================================== 9. Kadry i rendering
EV = {"dzien": 0.15, "wieczor": 0.45, "noc": 1.35}
BALANS = {"dzien": (5450, 10), "wieczor": (3450, -32), "noc": (3250, -35)}

KADRY = {
    "05a_Lazienka_Wejscie_Dzien": (
        (15920, -9820, 1440), (16750, -7850, 1150), 18, "dzien", 0.05,
    ),
    "05b_Lazienka_Prysznic_Wneka_Wieczor": (
        (15850, -8260, 1420), (16680, -10850, 1280), 18, "wieczor", 0.0,
    ),
    "05c_Lazienka_Umywalka_Corian_Wieczor": (
        (16550, -9800, 1340), (16620, -7640, 1200), 20, "wieczor", 0.0,
    ),
    "05d_Lazienka_Noc_LED": (
        (15920, -9820, 1340), (16720, -7850, 960), 18, "noc", 0.15,
    ),
    "05e_Lazienka_Sciana_Wieszaki_Dzien": (
        (17360, -8350, 1400), (15625, -9620, 1240), 19, "dzien", 0.10,
    ),
}


def scena(pora):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    try:
        pr.compute_device_type = "CUDA"
        pr.get_devices()
        for dev in pr.devices:
            dev.use = dev.type == "CUDA"
        sc.cycles.device = "GPU"
    except Exception:
        pass
    M_ = materialy(pora)
    powloka(M_)
    kabina_radaway_i_armatura(M_)
    strefa_wc(M_)
    zabudowa_umywalkowa(M_)
    wieszaki_i_osprzet(M_, pora)
    swiat(pora)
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
    cy.adaptive_threshold = 0.012
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 10
    cy.diffuse_bounces = 5
    cy.glossy_bounces = 4
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 12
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

    OUT105.mkdir(parents=True, exist_ok=True)
    r.image_settings.file_format = "PNG"
    r.filepath = str(OUT105 / f"{nazwa}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 120
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
