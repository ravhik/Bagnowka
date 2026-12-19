# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D Łazienki rodziców 1.05 — Blender 5.2 LTS, Cycles GPU (CUDA).

Geometria 100% z laz_dane.py (SSOT wspólny z rysunkami cad_lazienka.py).
Standard realizmu wg render_sypialnia.py (AgX, balans bieli, kamery poziome z shift_y, HDRI CC0 forest/night,
prawdziwe płytki 120×60 z fugą 2 mm, frezowana płytka ryflowana 3D, Corian z wyfrezowanymi misami,
fornir dąb F2 z porami, armatura Hansgrohe szczotkowany czarny chrom / stal, szkło hartowane + mleczne O3-1.05).

Uruchomienie:
  blender.exe -b --factory-startup -P render_lazienka.py -- [kadr ...] [--s 160] [--w 1920]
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
            b.inputs["Coat Roughness"].default_value = 0.08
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
    """Płytka wielkoformatowa 120×60 cm (ciepły piaskowy wapień/trawertyn) z realną fugą 2 mm i delikatnym użyleniem."""
    m = M(nazwa)
    # Dopasuj płaszczyznę tekstury Brick (używa osi X i Y wektora wejściowego)
    if os_sciany == "xy":      # posadzka (X = 1200, Y = 600), wyrównana do startu płytki
        przes = (-D.XW_G * MM, -D.YS_G * MM, 0)
        obrot = (0, 0, 0)
    elif os_sciany == "xz":    # ściany N i S (X = 1200, Z = 600)
        przes = (-D.XW_G * MM, 0, 0)
        obrot = (math.radians(90), 0, 0)
    else:                      # ściany E i W (Y = 1200, Z = 600)
        przes = (0, -D.YS_G * MM, 0)
        obrot = (math.radians(90), 0, math.radians(90))
    vec_tile = m.poz(skala=(1, 1, 1), przes=przes, obrot=obrot)

    br = m.n("ShaderNodeTexBrick")
    br.offset = 0.0            # układ prosty (rektyfikowany) bez przesunięcia!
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

    # Delikatne kamienne użylenie wapienia + mikrostruktura
    p_stone = m.poz(skala=(2.2, 2.2, 5.5))
    vein = m.szum(p_stone, 2.4, detal=7, rough=0.62)
    fine = m.szum(m.poz(), 95.0, detal=4, rough=0.6)
    stone_tint = m.rampa(vein, [(0.25, (0.90, 0.88, 0.85)), (0.55, (1.0, 1.0, 1.0)), (0.82, (1.04, 1.02, 0.99))])
    col = m.mnoz(br.outputs["Color"], stone_tint, 0.65)

    # Połącz fugę (wgłębienie) z mikroporami kamienia na mapie Bump
    sub = m.n("ShaderNodeMath", operation="MULTIPLY_ADD")
    sub.inputs[1].default_value = -0.85
    m.l(br.outputs["Fac"], sub.inputs[0])
    m.l(fine, sub.inputs[2])

    b = m.bsdf(col, szorst=szorst, wyp=sub.outputs[0], wyp_s=0.14, wyp_d=0.0012, powl=0.10)
    # Delikatna zmienność szorstkości na kamieniu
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


def tkanina(nazwa, hx, sheen=0.45, skala=800, wyp=0.75, szorst=0.92):
    m = M(nazwa)
    rgb = lin(hx)
    s = m.szum(m.poz(), skala, 3, 0.65)
    k = m.rampa(m.szum(m.poz(), skala * 0.25, 4, 0.6), [(0.3, mnoz_c(rgb, 0.86)), (0.7, mnoz_c(rgb, 1.08))])
    b = m.bsdf(k, szorst=szorst, wyp=s, wyp_s=wyp, wyp_d=0.0016)
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.45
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
    m.bsdf(k, szorst=szorst, powl=powl, sss=sss, wyp=m.szum(m.poz(), 2200, 2, 0.5), wyp_s=0.025, wyp_d=0.0002)
    return m.m


def metal(nazwa, hx, szorst=0.24, met=0.96):
    m = M(nazwa)
    # Subtelne szczotkowanie metalu
    brush = m.szum(m.poz((8, 120, 8)), 6.0, 3, 0.5)
    m.bsdf(rgb=lin(hx), szorst=szorst, met=met, wyp=brush, wyp_s=0.03, wyp_d=0.0002)
    return m.m


def szklo_czyste(nazwa="SzkloKabina"):
    m = M(nazwa)
    g = m.n("ShaderNodeBsdfGlossy")
    t = m.n("ShaderNodeBsdfTransparent")
    x = m.n("ShaderNodeMixShader")
    lp = m.n("ShaderNodeLayerWeight")
    mx = m.n("ShaderNodeMath", operation="MULTIPLY")
    g.inputs["Roughness"].default_value = 0.015
    t.inputs[0].default_value = (0.91, 0.95, 0.94, 1)
    lp.inputs[0].default_value = 0.16
    mx.inputs[1].default_value = 0.52
    m.l(lp.outputs["Fresnel"], mx.inputs[0])
    m.l(mx.outputs[0], x.inputs[0])
    m.l(t.outputs[0], x.inputs[1])
    m.l(g.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def szklo_mleczne(nazwa="SzkloMleczne"):
    """Mleczne szkło dolnej części okna O3-1.05 (0..+160 cm): miękko przepuszcza światło dzienne, chroni prywatność."""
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
        "sufit":    tynk("SufitBialy", "F3F0EA"),
        "dab":      drewno("F2_DabFornir", "BC9467", "z", 0.42),
        "dab_x":    drewno("F2_DabFornirX", "BC9467", "x", 0.42),
        "woodec":   drewno("WoodecTurnerOak", "B58858", "z", 0.56),
        "corian":   lakier("CorianGlacierWhite", "F4F2EE", szorst=0.22, powl=0.22, sss=0.06),
        "ceramika": lakier("CeramikaVB", "F7F6F4", szorst=0.07, powl=0.92),
        "armatura": metal("HansgroheBrushedBlackChrome", "363432", szorst=0.24, met=0.95),
        "chrom":    metal("StalSzczotk", "C6C3BE", szorst=0.22, met=0.96),
        "lustro":   metal("LustroSrebrne", "ECEEEE", szorst=0.008, met=1.0),
        "szklo":    szklo_czyste("SzkloKabina"),
        "szklo_o":  szklo_czyste("SzkloOknoGora"),
        "mleczne":  szklo_mleczne("SzkloMleczneO3"),
        "bursztyn": szklo_bursztyn("ButelkaBursztyn"),
        "osprzet":  lakier("Simon55Kaszmir", "DDD5C8", szorst=0.40),
        "ekran_pn": lakier("TabletEkran", "1A1C1E", szorst=0.12, powl=0.9),
        "drzwi":    lakier("DrzwiKaszmir", "CFC6B8", szorst=0.48),
        "recz_b":   tkanina("RecznikLenBez", "D8CFC2", sheen=0.50, skala=750, wyp=0.85),
        "recz_s":   tkanina("RecznikOliwka", "8E9284", sheen=0.45, skala=750, wyp=0.85),
        "recz_k":   tkanina("RecznikKrem", "EAE4DA", sheen=0.45, skala=820, wyp=0.75),
        "zielony":  lakier("Eukaliptus", "4D644B", szorst=0.52),
        "kamien_d": lakier("TacaTrawertyn", "CFC4B4", szorst=0.58),
        # Emisje LED / opraw (wyłączony pas lustra w nocy = mleczny dyfuzor led_off, nie czarny!)
        "led_lustro": lakier("DyfuzorLustroOff", "E4DED5", szorst=0.32) if noc else emisja("LED_Lustro", temp(3000), 0.5 if dzien else 9.0),
        "led_noc":    emisja("LED_Noc", temp(2700), 0.3 if dzien else (11.0 if noc else 7.5)),
        "led_wneka":  emisja("LED_Wneka", temp(2700), 0.4 if dzien else (7.5 if noc else 10.0)),
        "led_sufit":  emisja("LED_Sufit", temp(2700), 0.4 if dzien else (5.0 if noc else 10.5)),
        "led_off":    lakier("DyfuzorLED_Off", "E4DED5", szorst=0.35),
        "oczko_on":   emisja("OprawaOn", temp(3000), 22.0),
        "oczko_off":  lakier("OprawaOff", "52504C", szorst=0.45),
        "oprawa_ob":  lakier("ObudowaOprawy", "EFECE7", szorst=0.42),
    }


# ====================================================================== 2. Prymitywy i rzeźba detali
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


def miekki(name, b, m, r=18, seg=5, subsurf=1, disp=0.0, disp_skala=0.08):
    o = box(name, b, m, bevel=0)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width = r * MM
    bv.segments = seg
    bv.limit_method = "NONE"
    if subsurf:
        sd = o.modifiers.new("Subsurf", "SUBSURF")
        sd.levels = sd.render_levels = subsurf
    if disp:
        rm = o.modifiers.new("Remesh", "SUBSURF")
        rm.subdivision_type = "SIMPLE"
        rm.levels = rm.render_levels = 2
        tx = bpy.data.textures.new(name + "_f", "CLOUDS")
        tx.noise_scale = disp_skala
        dp = o.modifiers.new("Displace", "DISPLACE")
        dp.texture = tx
        dp.strength = disp
        dp.mid_level = 0.5
    _wygladz(o)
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


def kula(name, loc, rx, ry, rz, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=20, radius=1.0, location=tuple(v * MM for v in loc))
    o = bpy.context.active_object
    o.name = name
    o.scale = (rx * MM, ry * MM, rz * MM)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m)
    _wygladz(o)
    return o


# ====================================================================== 3. Powłoka architektoniczna, płytki, okno, drzwi
def powloka(M_):
    # Posadzka + sufit
    box("Posadzka", (D.XW - 20, D.YS - 20, -30, D.XE + 20, D.YN + 20, 0), M_["gres_pod"], bevel=0)
    box("Sufit", (D.XW - 40, D.YS - 40, D.H, D.XE + 40, D.YN + 40, D.H + 180), M_["sufit"], bevel=0)

    # Ściana północna (SW12) — dół płytka gres, góra od +850 mm płytka ryflowana 3D!
    box("Sciana_N_dol", (D.XW, D.YN_G, 0, D.XE, D.YN + 240, 855), M_["gres_ns"], bevel=0)
    box("Sciana_N_tlo", (D.XW, D.YN_G + 4, 850, D.XE, D.YN + 240, D.H), M_["ryfel"], bevel=0)
    # Prawdziwe 3D żłobki (ryfle pionowe co 26 mm na ścianie północnej nad blatem)
    rib_w = 18
    step = 26
    x = D.XW_G + 10
    idx = 0
    me = bpy.data.meshes.new("Ryfle_N_3D")
    bm = bmesh.new()
    while x < D.XE_G - 10:
        # Półokrągły/ścięty żłobek wystający 5 mm przed tło
        bmesh.ops.create_cube(
            bm, size=1.0,
            matrix=Matrix.Translation(((x) * MM, (D.YN_G + 2) * MM, 1825 * MM))
            @ Matrix.Diagonal((rib_w * MM, 6 * MM, 1950 * MM, 1.0)),
        )
        x += step
        idx += 1
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=2.5 * MM, segments=2, affect="EDGES")
    bm.to_mesh(me)
    bm.free()
    o_ryf = bpy.data.objects.new("Ryfle_N_3D", me)
    bpy.context.collection.objects.link(o_ryf)
    o_ryf.data.materials.append(M_["ryfel"])
    _wygladz(o_ryf)

    # Ściana południowa (SW14) Z WYCIĘTĄ WNĘKĄ KOSMETYCZNĄ 120×32×11 cm!
    wn = D.KABINA["wneka"]
    box("Sciana_S_dol", (D.XW, D.YS - 120, 0, D.XE, D.YS_G, wn["z0"]), M_["gres_ns"], bevel=1.0)
    box("Sciana_S_gora", (D.XW, D.YS - 120, wn["z1"], D.XE, D.YS_G, D.H), M_["gres_ns"], bevel=1.0)
    box("Sciana_S_lewa", (D.XW, D.YS - 120, wn["z0"], wn["x0"], D.YS_G, wn["z1"]), M_["gres_ns"], bevel=1.0)
    box("Sciana_S_prawa", (wn["x1"], D.YS - 120, wn["z0"], D.XE, D.YS_G, wn["z1"]), M_["gres_ns"], bevel=1.0)
    # Plecy i okładzina wnęki (ciemniejszy ciepły kamień dla głębi!)
    box("Wneka_plecy", (wn["x0"] - 10, wn["y0"] - 20, wn["z0"] - 10, wn["x1"] + 10, wn["y0"], wn["z1"] + 10), M_["gres_wn"], bevel=0)
    box("Wneka_polka", (wn["x0"], wn["y0"], wn["z0"] - 12, wn["x1"], D.YS_G + 2, wn["z0"]), M_["gres_wn"], bevel=1.0)
    box("Wneka_sufit", (wn["x0"], wn["y0"], wn["z1"], wn["x1"], D.YS_G + 2, wn["z1"] + 12), M_["gres_wn"], bevel=1.0)
    # Listwa LED IP67 w górnej krawędzi wnęki
    box("Wneka_LED_profil", (wn["x0"] + 15, D.YS_G - 28, wn["z1"] - 10, wn["x1"] - 15, D.YS_G - 14, wn["z1"]), M_["led_wneka"], bevel=0)

    # Ściana zachodnia (SW13/SW15) z otworem drzwi D-1.05 (-9249..-8329, h 2080)
    dr = D.DRZWI
    box("Sciana_W_N", (D.XW - 135, dr["y1"], 0, D.XW_G, D.YN, D.H), M_["gres_ew"], bevel=1.0)
    box("Sciana_W_S", (D.XW - 135, D.YS, 0, D.XW_G, dr["y0"], D.H), M_["gres_ew"], bevel=1.0)
    box("Sciana_W_nad", (D.XW - 135, dr["y0"], dr["z1"], D.XW_G, dr["y1"], D.H), M_["gres_ew"], bevel=1.0)
    # Drzwi D-1.05 zamknięte (ościeżnica kaszmir — słupki docięte pod nadprożem = ZERO nakładania narożników!)
    box("Drzwi_osc_N", (D.XW - 135, dr["y1"] - 42, 0, D.XW_G + 14, dr["y1"] + 58, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_S", (D.XW - 135, dr["y0"] - 58, 0, D.XW_G + 14, dr["y0"] + 42, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_G", (D.XW - 135, dr["y0"] - 58, dr["z1"] - 42, D.XW_G + 14, dr["y1"] + 58, dr["z1"] + 58), M_["drzwi"], bevel=2.0)
    box("Drzwi_skrzydlo", (D.XW - 70, dr["y0"] + 44, 8, D.XW - 25, dr["y1"] - 44, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    # Klamka + zamek WC
    walec("Drzwi_roz", (dr["y0"] + 100, 1020), 26, D.XW - 26, D.XW - 16, M_["armatura"], os_="x")
    walec("Drzwi_trz", (dr["y0"] + 100, 1020), 9, D.XW - 16, D.XW + 34, M_["armatura"], os_="x")
    box("Drzwi_klamka", (D.XW + 22, dr["y0"] + 90, 1012, D.XW + 38, dr["y0"] + 215, 1028), M_["armatura"], bevel=3.0)
    walec("Drzwi_wc_roz", (dr["y0"] + 100, 940), 22, D.XW - 26, D.XW - 16, M_["armatura"], os_="x")
    box("Drzwi_wc_pokr", (D.XW - 16, dr["y0"] + 94, 922, D.XW + 6, dr["y0"] + 106, 958), M_["armatura"], bevel=2.0)

    # Ściana wschodnia (SZ, zewn.) z oknem O3-1.05 (-9169..-8329, z=0..2300)
    ok = D.OKNO
    box("Sciana_E_N", (D.XE_G, ok["y1"], 0, D.XE + 260, D.YN, D.H), M_["gres_ew"], bevel=1.0)
    box("Sciana_E_S", (D.XE_G, D.YS, 0, D.XE + 260, ok["y0"], D.H), M_["gres_ew"], bevel=1.0)
    box("Sciana_E_nad", (D.XE_G, ok["y0"], ok["z1"], D.XE + 260, ok["y1"], D.H), M_["gres_ew"], bevel=1.0)
    # Pełne glify okienne (okładzina ościeża od lica płytek do ramy Woodec — ZERO czarnych szczelin!)
    ox0, ox1 = D.XE + 65, D.XE + 145
    box("Okno_glif_S", (D.XE_G, ok["y0"] - 12, 0, ox1, ok["y0"] + 6, ok["z1"]), M_["gres_ns"], bevel=0.5)
    box("Okno_glif_N", (D.XE_G, ok["y1"] - 6, 0, ox1, ok["y1"] + 12, ok["z1"]), M_["gres_ns"], bevel=0.5)
    box("Okno_glif_G", (D.XE_G, ok["y0"] - 12, ok["z1"] - 6, ox1, ok["y1"] + 12, ok["z1"] + 12), M_["gres_pod"], bevel=0.5)
    box("Okno_prog_D", (D.XE_G, ok["y0"] - 12, -12, ox1, ok["y1"] + 12, 8), M_["gres_pod"], bevel=0.5)
    # Okno O3-1.05 — rama Woodec Turner Oak (słupki docięte między progiem a nadprożem = ZERO nakładania narożników!)
    r_gr = 68
    box("Okno_rama_L", (ox0, ok["y0"] - 4, r_gr, ox1, ok["y0"] + r_gr, ok["z1"] - r_gr), M_["woodec"], bevel=2.0)
    box("Okno_rama_P", (ox0, ok["y1"] - r_gr, r_gr, ox1, ok["y1"] + 4, ok["z1"] - r_gr), M_["woodec"], bevel=2.0)
    box("Okno_rama_D", (ox0, ok["y0"] - 4, -4, ox1, ok["y1"] + 4, r_gr), M_["woodec"], bevel=2.0)
    box("Okno_rama_G", (ox0, ok["y0"] - 4, ok["z1"] - r_gr, ox1, ok["y1"] + 4, ok["z1"] + 4), M_["woodec"], bevel=2.0)
    # Szpros / granica szkła mlecznego na +1600 (delikatny profil 12 mm lub czysty szlif)
    box("Okno_szyba_mleczna", (ox0 + 32, ok["y0"] + r_gr, r_gr, ox0 + 46, ok["y1"] - r_gr, ok["z_mleczne"]), M_["mleczne"], bevel=0)
    box("Okno_szyba_gora", (ox0 + 34, ok["y0"] + r_gr, ok["z_mleczne"], ox0 + 44, ok["y1"] - r_gr, ok["z1"] - r_gr), M_["szklo_o"], bevel=0)
    # Klamka okna
    box("Okno_klamka_b", (ox0 - 10, ok["y1"] - 42, 1080, ox0 + 2, ok["y1"] - 16, 1145), M_["armatura"], bevel=2.0)
    box("Okno_klamka_r", (ox0 - 38, ok["y1"] - 36, 1005, ox0 - 18, ok["y1"] - 22, 1122), M_["armatura"], bevel=2.0)

    # Przedścianka instalacyjna E (x = 17415..17625, y = -10974..-9169)
    ze = D.ZAB_E
    # Część prysznicowa (pełna wysokość 0..2800)
    box("ZabE_prysznic", (ze["x_lico"], D.YS_G, 0, D.XE, ze["y_split"], D.H), M_["gres_ew"], bevel=1.5)
    # Część WC (Geberit 0..1200 + półka kamienna + zlicowana szafka dębowa 1220..2650 + blenda do sufitu)
    box("ZabE_WC_dol", (ze["x_lico"], ze["y_split"], 0, D.XE, ze["y1"], ze["z_wc_polka"]), M_["gres_ew"], bevel=1.5)
    box("ZabE_WC_polka", (ze["x_lico"] - 3, ze["y_split"], ze["z_wc_polka"] - 14, D.XE, ze["y1"], ze["z_wc_polka"] + 6), M_["gres_pod"], bevel=1.5)
    # Szafka nadstelażowa dąb F2 (2 fronty push-to-open, szczelina cieniowa 3 mm)
    ym = (ze["y_split"] + ze["y1"]) / 2.0
    box("ZabE_szafka_korp", (ze["x_lico"] + 20, ze["y_split"] + 6, ze["z_szafka0"], D.XE - 2, ze["y1"] - 6, ze["z_szafka1"]), M_["dab"], bevel=1.0)
    box("ZabE_front_S", (ze["x_lico"], ze["y_split"] + 4, ze["z_szafka0"], ze["x_lico"] + 19, ym - 2, ze["z_szafka1"]), M_["dab"], bevel=1.5)
    box("ZabE_front_N", (ze["x_lico"], ym + 2, ze["z_szafka0"], ze["x_lico"] + 19, ze["y1"] - 4, ze["z_szafka1"]), M_["dab"], bevel=1.5)
    # Nadstawka nad szafką do sufitu
    box("ZabE_gora", (ze["x_lico"] + 12, ze["y_split"], ze["z_szafka1"] + 4, D.XE, ze["y1"], D.H), M_["gres_ew"], bevel=1.0)


# ====================================================================== 4. Kabina 181×110, armatura, WC, Corian 196, dodatki
def kabina_i_armatura(M_, pora):
    kb = D.KABINA
    # Profil aluminiowy wtynkowy LED w suficie (10 mm, BEZ sufitu podwieszanego!)
    ls = kb["led_sufit"]
    box("Sufit_LED_profil", (ls["x0"] - 4, ls["y0"] - 4, ls["z0"] - 2, ls["x1"] + 4, ls["y1"] + 4, ls["z1"]), M_["armatura"], bevel=0)
    box("Sufit_LED_dyfuzor", (ls["x0"], ls["y0"], ls["z0"] - 3, ls["x1"], ls["y1"], ls["z1"] - 1), M_["led_sufit"], bevel=0)

    # Odpływ liniowy Viega Advantix Vario 800 mm (szczelina w posadzce)
    od = kb["odplyw"]
    box("Odplyw_ramka", (od["x0"], od["y0"], 0, od["x1"], od["y1"], 4), M_["armatura"], bevel=0.5)
    box("Odplyw_ruszt", (od["x0"] + 6, od["y0"] + 6, 1, od["x1"] - 6, od["y1"] - 6, 5), M_["chrom"], bevel=0.5)

    # Szkło kabiny przesuwnej 181×110 (y = -9884, h = 2050)
    ys = kb["y_szklo"]
    # Stała tafla wschodnia (chroni strefę WC)
    box("Kabina_stala", (kb["x_stala0"], ys - 4, 2, kb["x_stala1"] - 8, ys + 4, kb["z1"] - 24), M_["szklo"], bevel=0.5)
    # Drzwi przesuwne zachodnie (lekko przesunięte o 18 mm na prowadnicy)
    box("Kabina_drzwi", (kb["x_drzwi0"] + 8, ys + 12, 8, kb["x_drzwi1"], ys + 20, kb["z1"] - 32), M_["szklo"], bevel=0.5)
    # Profile obwodowe + górna szyna przesuwna + rolki + pionowy pochwyt (szczotkowany czarny chrom)
    box("Kabina_szyna_G", (kb["x0"], ys - 12, kb["z1"] - 26, kb["x1"], ys + 26, kb["z1"]), M_["armatura"], bevel=1.5)
    box("Kabina_profil_W", (kb["x0"], ys - 10, 0, kb["x0"] + 16, ys + 24, kb["z1"]), M_["armatura"], bevel=1.0)
    box("Kabina_profil_E", (kb["x1"] - 16, ys - 12, 0, kb["x1"], ys + 12, kb["z1"]), M_["armatura"], bevel=1.0)
    box("Kabina_listwa_D", (kb["x0"], ys - 6, 0, kb["x1"], ys + 20, 12), M_["armatura"], bevel=1.0)
    # Rolki górne drzwi przesuwnych
    for rx in (kb["x_drzwi0"] + 110, kb["x_drzwi1"] - 110):
        walec(f"Kabina_rolka_{rx}", (rx, kb["z1"] - 14), 16, ys + 6, ys + 28, M_["armatura"], os_="y", seg=24)
    # Pionowy pochwyt drzwi po lewej stronie drzwi
    hx = kb["x_drzwi0"] + 95
    walec("Kabina_pochwyt_zew", (hx, ys + 52), 8, 860, 1240, M_["armatura"], os_="z", seg=20)
    walec("Kabina_pochwyt_wew", (hx, ys - 18), 8, 860, 1240, M_["armatura"], os_="z", seg=20)
    for hz in (900, 1200):
        walec(f"Kabina_pochwyt_lac_{hz}", (hx, hz), 6, ys - 18, ys + 52, M_["armatura"], os_="y", seg=16)

    # Hansgrohe Raindance S 300 + termostat ShowerSelect + słuchawka na drążku (na przedściance E)
    des = kb["deszczownica"]
    xe = D.ZAB_E["x_lico"]
    # Ramię ścienne z przedścianki E do głowicy Ø300
    walec("Raindance_roz", (des["y"], des["z"] + 45), 32, xe - 10, xe + 2, M_["armatura"], os_="x", seg=28)
    walec("Raindance_ramie", (des["y"], des["z"] + 45), 11, des["x"], xe, M_["armatura"], os_="x", seg=24)
    walec("Raindance_kolanko", (des["x"], des["y"]), 11, des["z"], des["z"] + 50, M_["armatura"], os_="z", seg=24)
    walec("Raindance_talerz", (des["x"], des["y"]), des["r"], des["z"] - 14, des["z"], M_["armatura"], os_="z", seg=48)
    walec("Raindance_dysze", (des["x"], des["y"]), des["r"] - 10, des["z"] - 16, des["z"] - 13, M_["chrom"], os_="z", seg=48)
    # Termostat podtynkowy Hansgrohe ShowerSelect S
    bat = kb["bateria"]
    box("Termostat_roz", (xe - 14, bat["y"] - 78, bat["z"] - 78, xe + 2, bat["y"] + 78, bat["z"] + 78), M_["armatura"], bevel=4.0)
    walec("Termostat_pokr", (bat["y"], bat["z"] - 26), 24, xe - 48, xe - 12, M_["armatura"], os_="x", seg=28)
    for dy in (-32, 32):
        walec(f"Termostat_przyc_{dy}", (bat["y"] + dy, bat["z"] + 34), 17, xe - 26, xe - 12, M_["armatura"], os_="x", seg=24)
    # Drążek + słuchawka prysznicowa
    sl = kb["sluchawka"]
    walec("Drazek_pion", (xe - 52, sl["y"]), 10, sl["z0"], sl["z1"], M_["armatura"], os_="z", seg=20)
    for sz in (sl["z0"] + 30, sl["z1"] - 30):
        walec(f"Drazek_uchw_{sz}", (sl["y"], sz), 14, xe - 56, xe + 2, M_["armatura"], os_="x", seg=20)
    walec("Sluchawka_trzon", (xe - 72, sl["y"]), 11, 1340, 1480, M_["armatura"], os_="z", seg=20)
    walec("Sluchawka_glow", (xe - 78, sl["y"]), 48, 1480, 1502, M_["armatura"], os_="z", seg=28)

    # Kosmetyki w podświetlanej wnęce SW14 (5 minimalistycznych butelek z pompką!)
    wn = kb["wneka"]
    butelki = [
        (16080, 36, 205, M_["bursztyn"]),
        (16200, 34, 185, M_["bursztyn"]),
        (16330, 32, 165, M_["kamien_d"]),
        (16790, 36, 210, M_["bursztyn"]),
        (16930, 30, 150, M_["osprzet"]),
    ]
    for i, (bx, br, bh, bm_) in enumerate(butelki):
        by = (wn["y0"] + D.YS_G) / 2.0 - 5
        walec(f"Butelka_{i}", (bx, by), br, wn["z0"] + 2, wn["z0"] + bh - 25, bm_, os_="z", seg=28)
        walec(f"Butelka_szyjka_{i}", (bx, by), 10, wn["z0"] + bh - 26, wn["z0"] + bh, M_["armatura"], os_="z", seg=16)
        box(f"Butelka_pompka_{i}", (bx - 5, by - 5, wn["z0"] + bh - 6, bx + 5, by + 26, wn["z0"] + bh + 2), M_["armatura"], bevel=1.5)


def strefa_wc(M_):
    wc = D.WC
    xe = wc["x_sciana"]
    yc = wc["y_os"]
    # Miska WC Villeroy & Boch Subway 2.0 (jednolita D-kształtna bryła bmesh — ZERO nakładających się ścianek!)
    def _d_bryla(nm, x_back, x_cyl, yc_, r, z0, z1, bev=6.0):
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        pts2d = [(x_back, yc_ - r), (x_cyl, yc_ - r)]
        for i in range(1, 24):
            a = -math.pi / 2.0 - math.pi * i / 24.0
            pts2d.append((x_cyl + r * math.cos(a), yc_ + r * math.sin(a)))
        pts2d.append((x_cyl, yc_ + r))
        pts2d.append((x_back, yc_ + r))
        v_bot = [bm.verts.new((px * MM, py * MM, z0 * MM)) for px, py in pts2d]
        v_top = [bm.verts.new((px * MM, py * MM, z1 * MM)) for px, py in pts2d]
        bm.faces.new(list(reversed(v_bot)))
        bm.faces.new(v_top)
        n = len(pts2d)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([v_bot[i], v_bot[j], v_top[j], v_top[i]])
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev * MM, segments=3, affect="EDGES")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(M_["ceramika"])
        _wygladz(o)
        return o

    _d_bryla("WC_misa", xe + 2, xe - 375, yc, 180, 145, wc["z_siedzisko"] - 18, bev=26.0)
    _d_bryla("WC_deska", xe - 38, xe - 375, yc, 178, wc["z_siedzisko"] - 17, wc["z_siedzisko"] - 2, bev=4.5)
    _d_bryla("WC_pokrywa", xe - 42, xe - 375, yc, 176, wc["z_siedzisko"] - 1, wc["z_siedzisko"] + 15, bev=4.5)
    # Przycisk Geberit Sigma 30
    box("Geberit_plytka", (xe - 12, yc - 123, wc["przycisk_z"] - 82, xe + 2, yc + 123, wc["przycisk_z"] + 82), M_["armatura"], bevel=3.0)
    box("Geberit_przyc1", (xe - 16, yc - 92, wc["przycisk_z"] - 42, xe - 10, yc - 8, wc["przycisk_z"] + 42), M_["chrom"], bevel=2.0)
    box("Geberit_przyc2", (xe - 16, yc + 10, wc["przycisk_z"] - 42, xe - 10, yc + 76, wc["przycisk_z"] + 42), M_["chrom"], bevel=2.0)
    # Bidetta Hansgrohe S (strona S od miski)
    bd = wc["bidetta"]
    box("Bidetta_roz", (xe - 14, bd["y"] - 34, bd["z"] - 34, xe + 2, bd["y"] + 34, bd["z"] + 34), M_["armatura"], bevel=3.0)
    walec("Bidetta_raczka", (xe - 44, bd["y"]), 12, bd["z"] - 40, bd["z"] + 75, M_["armatura"], os_="z", seg=20)
    # Uchwyt na papier (strona N od miski)
    pp = wc["papier"]
    box("Papier_uchw", (xe - 68, pp["y"] - 68, pp["z"] - 6, xe + 2, pp["y"] + 68, pp["z"] + 6), M_["armatura"], bevel=2.0)
    walec("Papier_rolka", (xe - 56, pp["z"] - 28), 54, pp["y"] - 50, pp["y"] + 50, M_["recz_k"], os_="y", seg=28)
    # Drobny akcent na półce nad WC (+120 cm): kamienny wazonik z gałązkami eukaliptusa
    vx, vy, vz = xe + 90, yc - 190, D.ZAB_E["z_wc_polka"] + 6
    # Uwaga: półka jest nad zlicowaną częścią albo przed szafką — dajmy delikatny dyfuzor zapachowy na krawędzi półki (jeśli szafka jest cofnięta 12 mm lub na umywalce)
    # Szafka nadstelażowa jest zlicowana z przedścianką, więc wazonik postawimy na blacie umywalki!


def zabudowa_umywalkowa(M_):
    u = D.UMYWALKA
    # Blendy boczne 15 mm (od ściany do ściany = 0 szczelin!)
    box("Umyw_blenda_W", (D.XW_G, u["y0"] + 15, u["z0"], u["x0"], u["y1"], u["z1"] - u["blat_gr"]), M_["dab"], bevel=0.5)
    box("Umyw_blenda_E", (u["x1"], u["y0"] + 15, u["z0"], D.XE_G, u["y1"], u["z1"] - u["blat_gr"]), M_["dab"], bevel=0.5)
    # Korpus główny podwieszany (dąb F2) — góra Z=700 mm PONIŻEJ wyfrezowanych mis Corian (Z=725), ZERO przenikania drewna do mis!
    z_top_korp = u["z1"] - u["blat_gr"]
    box("Umyw_korpus", (u["x0"], u["y0"] + 20, u["z0"], u["x1"], u["y1"], z_top_korp - 125), M_["dab"], bevel=1.0)
    # Boki korpusu dociągnięte do blatu po zewnętrznej (nie wchodzą pod misy)
    box("Umyw_bok_L", (u["x0"], u["y0"] + 20, z_top_korp - 125, u["x0"] + 22, u["y1"], z_top_korp), M_["dab"], bevel=0.5)
    box("Umyw_bok_P", (u["x1"] - 22, u["y0"] + 20, z_top_korp - 125, u["x1"], u["y1"], z_top_korp), M_["dab"], bevel=0.5)

    # 2×2 PEŁNE SZUFLADY (2 kolumny × 980 mm × 2 rzędy — dokładnie wg decyzji inwestora!)
    xm = (u["x0"] + u["x1"]) / 2.0
    zm = (u["z0"] + z_top_korp) / 2.0
    fronty = [
        ("Szufl_L_D", u["x0"] + 2,  xm - 2,      u["z0"] + 2, zm - 2),
        ("Szufl_L_G", u["x0"] + 2,  xm - 2,      zm + 2,      z_top_korp - 3),
        ("Szufl_P_D", xm + 2,       u["x1"] - 2, u["z0"] + 2, zm - 2),
        ("Szufl_P_G", xm + 2,       u["x1"] - 2, zm + 2,      z_top_korp - 3),
    ]
    for nm, fx0, fx1, fz0, fz1 in fronty:
        box(nm, (fx0, u["y0"], fz0, fx1, u["y0"] + 20, fz1), M_["dab"], bevel=1.8)
        # Podfrezowany ciemny uchwyt krawędziowy u góry szuflady
        box(nm + "_uchw", (fx0 + 18, u["y0"] + 2, fz1 - 14, fx1 - 18, u["y0"] + 18, fz1 - 2), M_["armatura"], bevel=0.5)

    # LED nocny Ł3 pod szafką (schowany w spodnim cofnięciu 60 mm od frontu)
    box("LED_L3_profil", (u["x0"] + 30, u["y0"] + 55, u["z0"] - 8, u["x1"] - 30, u["y0"] + 72, u["z0"]), M_["led_noc"], bevel=0)

    # ZINTEGROWANY BLAT CORIAN 196×52 cm Z 2 PRAWDZIWYMI WYFREZOWANYMI MISAMI!
    # Budujemy blat z 5 fragmentów wokół 2 prostokątnych zagłębionych mis (520×340×125 mm)
    # + zaoblone ścianki wewnętrzne i dno mis ze spadkiem + korek klik-klak Corian!
    mw, md, mh = u["misa_w"], u["misa_d"], u["misa_h"]
    y_m1 = u["y1"] - 105              # pas tylny 105 mm na baterię stojącą!
    y_m0 = y_m1 - md                  # pas przedni ~75 mm
    z_top = u["z1"]
    z_bot = z_top - u["blat_gr"]
    axL, axR = u["osie_x"]
    # Pasy pełnego blatu (przedni, tylny, lewy, środkowy, prawy)
    box("Corian_pas_tyl", (D.XW_G, y_m1, z_bot, D.XE_G, u["y1"], z_top), M_["corian"], bevel=2.0)
    box("Corian_pas_przod", (D.XW_G, u["y0"], z_bot, D.XE_G, y_m0, z_top), M_["corian"], bevel=2.0)
    box("Corian_deck_L", (D.XW_G, y_m0, z_bot, axL - mw / 2.0, y_m1, z_top), M_["corian"], bevel=1.5)
    box("Corian_deck_S", (axL + mw / 2.0, y_m0, z_bot, axR - mw / 2.0, y_m1, z_top), M_["corian"], bevel=1.5)
    box("Corian_deck_P", (axR + mw / 2.0, y_m0, z_bot, D.XE_G, y_m1, z_top), M_["corian"], bevel=1.5)
    # Miseczki wgłębione (4 ścianki + dno + korek Corian + przelew)
    for i, ax in enumerate((axL, axR)):
        mx0, mx1 = ax - mw / 2.0, ax + mw / 2.0
        zd = z_top - mh
        box(f"Misa_{i}_dno", (mx0 - 12, y_m0 - 12, zd - 14, mx1 + 12, y_m1 + 12, zd), M_["corian"], bevel=2.0)
        box(f"Misa_{i}_L", (mx0 - 14, y_m0, zd, mx0 + 4, y_m1, z_top - 4), M_["corian"], bevel=3.0)
        box(f"Misa_{i}_P", (mx1 - 4, y_m0, zd, mx1 + 14, y_m1, z_top - 4), M_["corian"], bevel=3.0)
        box(f"Misa_{i}_T", (mx0, y_m1 - 4, zd, mx1, y_m1 + 14, z_top - 4), M_["corian"], bevel=3.0)
        box(f"Misa_{i}_F", (mx0, y_m0 - 14, zd, mx1, y_m0 + 4, z_top - 4), M_["corian"], bevel=3.0)
        # Korek odpływowy
        walec(f"Misa_{i}_korek", (ax, (y_m0 + y_m1) / 2.0 + 15), 24, zd - 1, zd + 3, M_["armatura"], os_="z", seg=28)

        # Bateria stojąca Hansgrohe Talis E 110 (szczotkowany czarny chrom)
        by = u["y1"] - 56
        walec(f"Bat_{i}_korpus", (ax, by), 21, z_top, z_top + 165, M_["armatura"], os_="z", seg=28)
        box(f"Bat_{i}_wylewka", (ax - 12, by - 128, z_top + 112, ax + 12, by, z_top + 132), M_["armatura"], bevel=4.0)
        box(f"Bat_{i}_dzwignia", (ax - 11, by - 78, z_top + 166, ax + 11, by + 16, z_top + 177), M_["armatura"], bevel=3.0)

    # Szafka lustrzana 196×105 cm z 3 pionowymi pasami LED Ł2!
    lu = u["lustro"]
    box("Lustro_korpus", (lu["x0"], lu["y0"] + 18, lu["z0"], lu["x1"], lu["y1"], lu["z1"]), M_["dab"], bevel=1.0)
    # 3 skrzydła lustrzane z minimalną fugą 2 mm
    w3 = (lu["x1"] - lu["x0"]) / 3.0
    for k in range(3):
        lx0 = lu["x0"] + k * w3 + 1.5
        lx1 = lu["x0"] + (k + 1) * w3 - 1.5
        box(f"Lustro_tafla_{k}", (lx0, lu["y0"], lu["z0"], lx1, lu["y0"] + 16, lu["z1"]), M_["lustro"], bevel=0.8)
    # 3 pionowe zlicowane pasy LED Ł2 (L, Ś, P)
    for k, px in enumerate(lu["led_pasy_x"]):
        box(f"Lustro_LED_{k}", (px - 11, lu["y0"] - 2, lu["z0"] + 35, px + 11, lu["y0"] + 3, lu["z1"] - 35), M_["led_lustro"], bevel=0)

    # Dekoracje na hojnych blatach Corian (27 / 38 / 27 cm)
    # Środek (38 cm): kamienna taca + 2 butelki mydła bursztynowego + kubek na szczoteczki
    cx = (axL + axR) / 2.0
    box("Blat_taca", (cx - 115, u["y1"] - 185, z_top, cx + 115, u["y1"] - 65, z_top + 14), M_["kamien_d"], bevel=3.0)
    walec("Blat_mydlo1", (cx - 55, u["y1"] - 125), 32, z_top + 14, z_top + 155, M_["bursztyn"], os_="z", seg=28)
    walec("Blat_mydlo1_p", (cx - 55, u["y1"] - 125), 9, z_top + 154, z_top + 185, M_["armatura"], os_="z", seg=16)
    walec("Blat_mydlo2", (cx + 25, u["y1"] - 125), 28, z_top + 14, z_top + 135, M_["bursztyn"], os_="z", seg=28)
    walec("Blat_kubek", (cx + 85, u["y1"] - 125), 28, z_top + 14, z_top + 108, M_["kamien_d"], os_="z", seg=28)
    # Prawy blat (27 cm): zwinięty jasny ręcznik do rąk + ceramiczny wazonik z eukaliptusem
    walec("Blat_recznik_P", (17460, u["y1"] - 220), 42, z_top, z_top + 145, M_["recz_k"], os_="z", seg=24)
    # Lewy blat (27 cm): mały kamienny wazon z 3 gałązkami
    walec("Blat_wazon_L", (15770, u["y1"] - 130), 40, z_top, z_top + 140, M_["kamien_d"], os_="z", seg=28)
    for ang, dz in ((-0.18, 220), (0.06, 260), (0.24, 195)):
        o_g = walec(f"Galazka_{dz}", (15770, u["y1"] - 130), 3.5, z_top + 125, z_top + 125 + dz, M_["zielony"], os_="z", seg=10)
        o_g.rotation_euler = (ang * 0.7, ang, 0)
        # Listki wzdłuż gałązki
        for h_l in range(40, dz - 10, 38):
            kula(f"Lisc_{dz}_{h_l}", (15770 + math.sin(ang) * h_l + (18 if h_l % 76 == 40 else -18),
                                      u["y1"] - 130 + math.cos(ang) * 14, z_top + 125 + h_l),
                 14, 6, 18, M_["zielony"], seg=12)


def wieszaki_i_osprzet(M_, pora):
    # Listwa dębowa + 3 haczyki na ręczniki kąpielowe na ścianie W (h=+168 cm — bezpieczna strefa nad CO02.06!)
    wi = D.WIESZAKI
    xw = D.XW_G
    box("Wieszak_listwa", (xw, wi["y0"], wi["z_listwa"] - 32, xw + 22, wi["y1"], wi["z_listwa"] + 32), M_["dab"], bevel=2.5)
    tkaniny = [M_["recz_b"], M_["recz_s"], M_["recz_k"]]
    for i, hy in enumerate(wi["haczyki_y"]):
        walec(f"Haczyk_{i}", (hy, wi["z_listwa"]), 11, xw + 20, xw + 56, M_["armatura"], os_="x", seg=20)
        walec(f"Haczyk_k_{i}", (hy, wi["z_listwa"]), 14, xw + 54, xw + 62, M_["armatura"], os_="x", seg=20)
        # Naturalnie wiszący puszysty ręcznik kąpielowy (z=920..1675)
        dl_r = 660 + i * 45
        miekki(
            f"Recznik_kap_{i}",
            (xw + 24, hy - 44, wi["z_listwa"] - dl_r, xw + 82, hy + 44, wi["z_listwa"] - 5),
            tkaniny[i], r=18, seg=4, subsurf=1, disp=0.008, disp_skala=0.09,
        )

    # 2 haczyki na ręczniki do rąk przy umywalce (W i E)
    for k, (hx, hy, hz), sgn in (("W", wi["recznik_rece_W"], 1), ("E", wi["recznik_rece_E"], -1)):
        walec(f"Haczyk_rece_{k}", (hy, hz), 10, hx, hx + sgn * 38, M_["armatura"], os_="x", seg=18)
        miekki(
            f"Recznik_rece_{k}",
            (min(hx + sgn * 14, hx + sgn * 56), hy - 34, hz - 380, max(hx + sgn * 14, hx + sgn * 56), hy + 34, hz - 4),
            M_["recz_k"], r=14, seg=4, subsurf=1, disp=0.006, disp_skala=0.08,
        )

    # Osprzęt ścienny (płaski, realistyczny, zlicowany z płytką!)
    # KL5 (ściana W, y=-9385, z=1050)
    kl = D.PUNKTY_EL["KL5"]
    box("KL5_ramka", (xw, kl["y"] - 43, kl["z"] - 43, xw + 9, kl["y"] + 43, kl["z"] + 43), M_["osprzet"], bevel=1.5)
    for dy in (-22, 0, 22):
        box(f"KL5_kl_{dy}", (xw + 8, kl["y"] + dy - 9, kl["z"] - 28, xw + 13, kl["y"] + dy + 9, kl["z"] + 28), M_["osprzet"], bevel=1.0)

    # PN1 (opcjonalny tablet PoE 8" w cienkiej ramce przy drzwiach)
    pn = D.PUNKTY_EL["PN1"]
    box("PN1_ramka", (xw, pn["y"] - 102, pn["z"] - 68, xw + 12, pn["y"] + 102, pn["z"] + 68), M_["armatura"], bevel=2.5)
    box("PN1_ekran", (xw + 10, pn["y"] - 92, pn["z"] - 58, xw + 14, pn["y"] + 92, pn["z"] + 58), M_["ekran_pn"], bevel=0.5)

    # TS05 (czujnik temp. podtynkowy na pasie W między umywalką a drzwiami!)
    ts = D.PUNKTY_EL["TS05"]
    box("TS05_ramka", (xw, ts["y"] - 42, ts["z"] - 42, xw + 8, ts["y"] + 42, ts["z"] + 42), M_["osprzet"], bevel=1.5)

    # GN50 (podwójne gniazdo IP44 z klapką nad prawym blatem Corian)
    gn = D.PUNKTY_EL["GN50"]
    box("GN50_ramka", (gn["x"] - 78, D.YN_G - 11, gn["z"] - 43, gn["x"] + 78, D.YN_G + 2, gn["z"] + 43), M_["osprzet"], bevel=1.5)
    for dx in (-36, 36):
        box(f"GN50_klapka_{dx}", (gn["x"] + dx - 26, D.YN_G - 15, gn["z"] - 26, gn["x"] + dx + 26, D.YN_G - 10, gn["z"] + 26), M_["osprzet"], bevel=1.2)

    # Oprawy sufitowe natynkowe architektoniczne (BEZ sufitu podwieszanego! Cylinder Ø64×72 mm)
    oprawy_on = pora == "wieczor"
    for oid in ("Ł1a", "Ł1b", "Ł1c", "Ł6"):
        p = D.PUNKTY_EL[oid]
        walec(f"Opr_{oid}_korp", (p["x"], p["y"]), 32, D.H - 72, D.H, M_["oprawa_ob"], os_="z", seg=32)
        walec(f"Opr_{oid}_socz", (p["x"], p["y"]), 24, D.H - 73, D.H - 68, M_["oczko_on"] if oprawy_on else M_["oczko_off"], os_="z", seg=28)

    # Wywiew W-1.05 (minimalistyczny biały anemostat talerzowy Ø140)
    w = D.WENT
    walec("W105_talerz", (w["x"], w["y"]), 72, D.H - 14, D.H, M_["oprawa_ob"], os_="z", seg=36)
    # Czujnik MW3 (dyskretny krążek Ø52) + Głośnik AU03 (siatka Ø160)
    mw = D.PUNKTY_EL["MW3"]
    walec("MW3_czujnik", (mw["x"], mw["y"]), 26, D.H - 10, D.H, M_["oprawa_ob"], os_="z", seg=28)
    au = D.PUNKTY_EL["AU03"]
    walec("AU03_glosnik", (au["x"], au["y"]), 80, D.H - 6, D.H, M_["oprawa_ob"], os_="z", seg=36)


# ====================================================================== 5. Światło (HDRI + realne oprawy + LED)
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
    # Portal w oknie O3-1.05 + światło poranne/wschodnie w dzień
    if pora == "dzien":
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy = 4.2
        d.angle = math.radians(2.0)
        d.color = temp(5400)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        # Słońce od wschodu (okno E) pod kątem 30°
        o.rotation_euler = Vector((0.86, -0.25, 0.44)).to_track_quat("Z", "Y").to_euler()
        area("Portal_O3", (D.XE + 210, (ok["y0"] + ok["y1"]) / 2.0, 1150),
             (D.XW, (ok["y0"] + ok["y1"]) / 2.0, 1150), 820, 2250, 1.0, portal=True)
        # Miękkie rozproszone światło dzienne z mlecznej szyby O3 (realistycznie symuluje dyfuzję matowego szkła)
        area("Dyfuzja_O3_dzien", (D.XE + 10, (ok["y0"] + ok["y1"]) / 2.0, 1100),
             (D.XW, (ok["y0"] + ok["y1"]) / 2.0, 1050), 740, 2100, 95.0, kol=temp(5500))
        # Subtelne doświetlenie LED wnęki + lustra (minimalne)
        wn = D.KABINA["wneka"]
        area("LED_wneka_d", ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 35, wn["z1"] - 14),
             ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 35, wn["z0"]), 1140, 22, 5.0, temp(2700))
        return

    # Tryb WIECZÓR: wszystkie główne oprawy + lustro Ł2 + wnęka + sufit LED + podszafkowy Ł3
    if pora == "wieczor":
        for oid, e, k in (("Ł1a", 28, 52), ("Ł1b", 28, 52), ("Ł1c", 36, 75), ("Ł6", 34, 72)):
            p = D.PUNKTY_EL[oid]
            spot(f"Sw_{oid}", (p["x"], p["y"], D.H - 78), e, kat=k, kol=temp(3000))
        # 3 pionowe pasy LED lustra Ł2 (świecą na twarz/blat)
        lu = D.UMYWALKA["lustro"]
        for i, px in enumerate(lu["led_pasy_x"]):
            area(f"Sw_L2_{i}", (px, lu["y0"] - 16, (lu["z0"] + lu["z1"]) / 2.0),
                 (px, lu["y0"] - 900, (lu["z0"] + lu["z1"]) / 2.0), 22, 960, 11.0, temp(3000))
        # Spójny LED sufitowy (myje ścianę S) + LED wnęki SW14
        ls = D.KABINA["led_sufit"]
        area("Sw_LED_sufit", ((ls["x0"] + ls["x1"]) / 2.0, (ls["y0"] + ls["y1"]) / 2.0, D.H - 18),
             ((ls["x0"] + ls["x1"]) / 2.0, D.YS_G, 1400), 1380, 24, 24.0, temp(2700))
        wn = D.KABINA["wneka"]
        area("Sw_LED_wneka", ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 35, wn["z1"] - 14),
             ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 35, wn["z0"]), 1150, 24, 16.0, temp(2700))
        # Podszafkowy LED Ł3
        u = D.UMYWALKA
        area("Sw_L3", ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, u["z0"] - 14),
             ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, 0), 1860, 25, 14.0, temp(2700))
        return

    # Tryb NOC: wyłącznie ciepłe światło nocne LED (Ł3 pod szafką + przygaszona wnęka + delikatna linia sufitu)
    if pora == "noc":
        u = D.UMYWALKA
        area("Sw_L3_noc", ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, u["z0"] - 14),
             ((u["x0"] + u["x1"]) / 2.0, u["y0"] + 65, 0), 1860, 25, 22.0, temp(2600))
        wn = D.KABINA["wneka"]
        area("Sw_LED_wneka_noc", ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 35, wn["z1"] - 14),
             ((wn["x0"] + wn["x1"]) / 2.0, D.YS_G - 35, wn["z0"]), 1150, 24, 9.0, temp(2600))
        ls = D.KABINA["led_sufit"]
        area("Sw_LED_sufit_noc", ((ls["x0"] + ls["x1"]) / 2.0, (ls["y0"] + ls["y1"]) / 2.0, D.H - 18),
             ((ls["x0"] + ls["x1"]) / 2.0, D.YS_G, 1400), 1380, 24, 5.5, temp(2600))


# ====================================================================== 6. Kadry i rendering
EV = {"dzien": 0.15, "wieczor": 0.45, "noc": 1.35}
BALANS = {"dzien": (5450, 10), "wieczor": (3450, -32), "noc": (3250, -35)}

# Kamera pozioma z shift_y (piony pionowe!); nazwa: (oko, cel, ogniskowa, pora, korekta EV)
KADRY = {
    # 1. Dzień: czysty widok sprzed kabiny (bez tafli szkła w kadrze!) — Corian 196, lustro, okno mleczne O3, WC
    "05a_Lazienka_Wejscie_Dzien": (
        (15920, -9820, 1440), (16750, -7850, 1150), 18, "dzien", 0.05,
    ),
    # 2. Wieczór: widok na pełnoszerokościową kabinę 181×110, długą wnękę LED SW14, LED sufitowy i WC z bidettą
    "05b_Lazienka_Prysznic_Wneka_Wieczor": (
        (15850, -8260, 1440), (16680, -10850, 1280), 18, "wieczor", 0.0,
    ),
    # 3. Wieczór: zbliżenie na zabudowę Corian 196 cm (blat z 2 stron, 2×2 szuflady, ryfle 3D, 3 pasy LED Ł2, LED Ł3)
    "05c_Lazienka_Umywalka_Corian_Wieczor": (
        (16550, -9800, 1340), (16620, -7640, 1180), 20, "wieczor", 0.0,
    ),
    # 4. Noc: wyłącznie nastrojowe światło nocne LED (Ł3 pod szafką + delikatna poświata wnęki) — sprzed kabiny
    "05d_Lazienka_Noc_LED": (
        (15920, -9820, 1340), (16720, -7850, 960), 18, "noc", 0.15,
    ),
    # 5. Dzień: ściana zachodnia — wejście przesuwne do kabiny, wieszaki L05 z ręcznikami, KL5/PN1/TS05, drzwi D-1.05
    "05e_Lazienka_Sciana_Wieszaki_Dzien": (
        (17360, -8350, 1420), (15625, -9620, 1240), 19, "dzien", 0.1,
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
    kabina_i_armatura(M_, pora)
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
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 160
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
