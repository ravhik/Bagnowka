# -*- coding: utf-8 -*-
"""Wizualizacje sypialni 1.07, przejścia i garderoby 1.06 — rev. 4 (2026-12-19, fotorealizm). Blender 5.2 LTS, Cycles GPU (CUDA).

Geometria wyłącznie z syp_dane.py (ta sama co rysunki cad_sypialnia.py). Realizm wg skilla wizualizacje-architektoniczne i silnika
Srodowisko/narzedzia/blender/render.py: fornir dębu z porami i słojami, podłoga z desek P3 1380 × 190 (N–S) z losowym odcieniem desek,
tkaniny z meszkiem, lakier supermat; zasoby CC0 Poly Haven z Srodowisko/biblioteka/zewnetrzne (roślina potted_plant_04, wazon
ceramic_vase_02); tło za oknem — HDRI CC0 dołączone do Blendera (studiolights: forest / night) — POGLĄDOWE; kamery poziome z przesunięciem
obiektywu (piony pionowe); balans bieli jak w aparacie (dzień 5450 K, wieczór i noc 3700 K).

Uruchomienie:  blender.exe -b --factory-startup -P render_sypialnia.py -- [kadr ...] [--s próbki] [--w szerokość]
Wyniki: 02_Kondygnacje/01_Parter/1.07_Sypialnia_master/02_wnetrze i 1.06_Garderoba_rodzicow/02_wnetrze."""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import syp_dane as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT107 = ROOT / "02_Kondygnacje" / "01_Parter" / "1.07_Sypialnia_master" / "02_wnetrze"
OUT106 = ROOT / "02_Kondygnacje" / "01_Parter" / "1.06_Garderoba_rodzicow" / "02_wnetrze"
ZEWN = ROOT / "Srodowisko" / "biblioteka" / "zewnetrzne" / "polyhaven"
HDRI = Path(bpy.utils.system_resource("DATAFILES")) / "studiolights" / "world"
MM = 0.001


def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mnoz_c(c, f):
    return tuple(min(1.0, v * f) for v in c)


def temp(k):
    """Kolor światła (liniowe RGB, jasność 1) z temperatury barwowej — jak w render.py."""
    t = k / 100
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -.0755
    b = 255 if t >= 66 else 0 if t <= 19 else 138.5 * math.log(t - 10) - 305
    c = [max(0, min(255, v)) / 255 for v in (r, g, b)]
    c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
    y = c[0] * .2126 + c[1] * .7152 + c[2] * .0722
    return tuple(v / y for v in c)


# ====================================================================== materiały (wzorzec: Srodowisko/narzedzia/blender/render.py)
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
        m.inputs["Location"].default_value, m.inputs["Scale"].default_value, m.inputs["Rotation"].default_value = przes, skala, obrot
        self.l(g.outputs["Position"], m.inputs["Vector"])
        return m.outputs[0]

    def szum(self, wekt, skala, detal=6, rough=.55):
        t = self.n("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value, t.inputs["Detail"].default_value, t.inputs["Roughness"].default_value = skala, detal, rough
        self.l(wekt, t.inputs["Vector"])
        return t.outputs[0]

    def rampa(self, fac, punkty):
        r = self.n("ShaderNodeValToRGB")
        e = r.color_ramp.elements
        while len(e) < len(punkty):
            e.new(.5)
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

    def bsdf(self, kol=None, rgb=(1, 1, 1), szorst=.5, met=0.0, wyp=None, wyp_s=.1, wyp_d=.001, powl=0.0):
        b = self.n("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = szorst, met
        if kol is not None:
            self.l(kol, b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*rgb, 1)
        if powl:
            b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = powl, .08
        if wyp is not None:
            u = self.n("ShaderNodeBump")
            u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = wyp_s, wyp_d
            self.l(wyp, u.inputs["Height"])
            self.l(u.outputs[0], b.inputs["Normal"])
        self.l(b.outputs[0], self.out.inputs[0])
        return b


def drewno(nazwa, hx, kier, szorst=.42, deska=None):
    """Dąb: słoje wzdłuż włókien (kier x | y | z), pory, przygaszone nasycenie (K1); deska = (dł, szer) — podłoga z losowym odcieniem desek
    i fugą, deski wzdłuż osi kier."""
    m = M(nazwa)
    sk = {"x": (.55, 9, 9), "y": (9, .55, 9), "z": (9, 9, .55)}[kier]
    p = m.poz(sk)
    t = None
    if deska:
        t = m.n("ShaderNodeTexBrick")
        t.offset, t.squash = .37, 1
        for k, v in (("Scale", 1), ("Brick Width", deska[0] * MM), ("Row Height", deska[1] * MM), ("Mortar Size", .0011), ("Mortar Smooth", .2)):
            t.inputs[k].default_value = v
        t.inputs["Color1"].default_value, t.inputs["Color2"].default_value, t.inputs["Mortar"].default_value = (0, 0, 0, 1), (1, 1, 1, 1), (.5, .5, .5, 1)
        m.l(m.poz(przes=(0, .005, 0), obrot=(0, 0, math.radians(90) if kier == "y" else 0)), t.inputs["Vector"])
        ad, sc = m.n("ShaderNodeVectorMath", operation="ADD"), m.n("ShaderNodeVectorMath", operation="SCALE")
        sc.inputs[3].default_value = 37.0
        m.l(t.outputs["Color"], sc.inputs[0])
        m.l(p, ad.inputs[0])
        m.l(sc.outputs[0], ad.inputs[1])
        p = ad.outputs[0]
    c = lin(hx)
    y = c[0] * .2126 + c[1] * .7152 + c[2] * .0722
    c = tuple(v * .62 + y * .38 * w for v, w in zip(c, (1.06, 1.0, .90)))
    k = m.rampa(m.szum(p, 1.6, 8, .62), [(.30, mnoz_c(c, .74)), (.48, mnoz_c(c, .98)), (.62, mnoz_c(c, 1.10)), (.78, mnoz_c(c, 1.22))])
    por = m.szum(m.poz({"x": (3, 160, 160), "y": (160, 3, 160), "z": (160, 160, 3)}[kier]), 1.0, 3, .5)
    k = m.mnoz(k, m.rampa(por, [(.36, (.70, .64, .58)), (.50, (1, 1, 1))]), .55)
    if deska:
        k = m.mnoz(k, m.rampa(t.outputs["Color"], [(0, (.82, .80, .78)), (1, (1.0, 1.0, 1.0))]), .75)
        k = m.mnoz(k, m.rampa(t.outputs["Fac"], [(0, (1, 1, 1)), (1, (.32, .26, .2))]), 1.0)
    m.bsdf(k, szorst=szorst, wyp=por, wyp_s=.12, wyp_d=.0006)
    return m.m


def tkanina(nazwa, hx, sheen=.3, skala=900, wyp=.55, szorst=.93, transl=0.0, plamy=.10):
    m = M(nazwa)
    rgb = lin(hx)
    s = m.szum(m.poz(), skala, 2, .6)
    k = m.rampa(m.szum(m.poz(), skala * .3, 4, .6), [(.3, mnoz_c(rgb, 1 - plamy * 2)), (.7, mnoz_c(rgb, 1 + plamy))])
    b = m.bsdf(k, szorst=szorst, wyp=s, wyp_s=wyp, wyp_d=.0012)
    b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = sheen, .45
    if transl:
        t, x = m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
        t.inputs[0].default_value, x.inputs[0].default_value = (*rgb, 1), transl
        m.l(b.outputs[0], x.inputs[1])
        m.l(t.outputs[0], x.inputs[2])
        m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def lakier(nazwa, hx, szorst=.5, powl=0.0, ziarno=.012):
    """Lakier supermat / płyta lakierowana: bardzo drobna zmienność i mikrostruktura (bez plastikowej gładkości)."""
    m = M(nazwa)
    rgb = lin(hx)
    k = m.rampa(m.szum(m.poz(), 3.0, 4, .5), [(.35, mnoz_c(rgb, 1 - ziarno)), (.65, mnoz_c(rgb, 1 + ziarno))])
    m.bsdf(k, szorst=szorst, powl=powl, wyp=m.szum(m.poz(), 2500, 2, .5), wyp_s=.03, wyp_d=.0002)
    return m.m


def tynk(nazwa, hx):
    m = M(nazwa)
    rgb = lin(hx)
    k = m.rampa(m.szum(m.poz(), 1.2, 5, .55), [(.35, mnoz_c(rgb, .985)), (.65, mnoz_c(rgb, 1.01))])
    m.bsdf(k, szorst=.92, wyp=m.szum(m.poz(), 900, 3, .6), wyp_s=.06, wyp_d=.0004)
    return m.m


def metal(nazwa, hx, szorst=.3, met=1.0):
    m = M(nazwa)
    m.bsdf(rgb=lin(hx), szorst=szorst, met=met)
    return m.m


def szklo():
    """Szyba bez szumu (jak render.py): odbicie wg Fresnela + przezroczystość."""
    m = M("Szyba")
    g, t, x, lp, mx = m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeMixShader"), m.n("ShaderNodeLayerWeight"), m.n("ShaderNodeMath", operation="MULTIPLY")
    g.inputs["Roughness"].default_value = 0.0
    t.inputs[0].default_value = (.92, .95, .95, 1)
    lp.inputs[0].default_value = .18
    mx.inputs[1].default_value = .55
    m.l(lp.outputs["Fresnel"], mx.inputs[0])
    m.l(mx.outputs[0], x.inputs[0])
    m.l(t.outputs[0], x.inputs[1])
    m.l(g.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def emisja(nazwa, kolor, moc):
    m = M(nazwa)
    e = m.n("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = (*kolor, 1), moc
    m.l(e.outputs[0], m.out.inputs[0])
    return m.m


def ekran_on():
    """Włączony ekran TV (kadr seansu): stonowany kinowy pejzaż górski o zmierzchu (ciepły horyzont + ciemne sylwetki)."""
    m = M("EkranOn")
    tc = m.n("ShaderNodeTexCoord")
    sx = m.n("ShaderNodeSeparateXYZ")
    m.l(tc.outputs["Generated"], sx.inputs[0])
    # Horyzont z miękkim pasmem gór (szum 1D wzdłuż Y ekranu)
    nz_g = m.n("ShaderNodeTexNoise")
    nz_g.inputs["Scale"].default_value = 3.2
    nz_g.inputs["Detail"].default_value = 4.5
    nz_g.inputs["Roughness"].default_value = 0.55
    m.l(tc.outputs["Generated"], nz_g.inputs["Vector"])
    mul_g = m.n("ShaderNodeMath", operation="MULTIPLY")
    mul_g.inputs[1].default_value = 0.16
    m.l(nz_g.outputs["Fac"], mul_g.inputs[0])
    sub_z = m.n("ShaderNodeMath", operation="SUBTRACT")
    m.l(sx.outputs[2], sub_z.inputs[0])
    m.l(mul_g.outputs[0], sub_z.inputs[1])
    k = m.rampa(sub_z.outputs[0], [
        (0.00, (0.010, 0.012, 0.016)),
        (0.24, (0.025, 0.028, 0.036)),
        (0.32, (0.280, 0.120, 0.045)),
        (0.42, (0.580, 0.300, 0.130)),
        (0.56, (0.160, 0.145, 0.180)),
        (0.76, (0.045, 0.062, 0.105)),
        (1.00, (0.015, 0.024, 0.048)),
    ])
    e = m.n("ShaderNodeEmission")
    e.inputs[1].default_value = 0.85
    m.l(k, e.inputs[0])
    m.l(e.outputs[0], m.out.inputs[0])
    return m.m


def lisc():
    """Liść fikusa: ciemna zieleń, połysk woskowy, lekkie przeświecanie, nerwy z szumu."""
    m = M("Liść fikusa")
    k = m.rampa(m.szum(m.poz(), 40, 4, .5), [(.35, lin("1F3319")), (.65, lin("2E4A26"))])
    b = m.bsdf(k, szorst=.32, powl=.25)
    t, x = m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
    t.inputs[0].default_value, x.inputs[0].default_value = (*lin("4F7A2E"), 1), .12
    m.l(b.outputs[0], x.inputs[1])
    m.l(t.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def materialy(pora):
    led = {"dzien": .6, "wieczor": 6.0, "noc": 6.0, "seans": 6.0}[pora]
    return {
        "tynk": tynk("Tynk NCS S 1502-Y50R", "ECE5DC"), "sufit": tynk("Sufit", "F4F1EC"),
        "kaszmir": lakier("F4 kaszmir supermat", "BEB1A0", .52), "biel": lakier("Korpus biały", "EFECE7", .55),
        "akcent_syp": lakier("Akcent 98A196", "98A196", .55), "cokol": lakier("Cokół czarny mat", "3A3836", .6),
        "lam_tlo": lakier("Tło lameli", "4A3D31", .7), "dab": drewno("F2 dąb fornir", "C39C6E", "z", .45), "dab_jasny": drewno("Dąb jasny laminat", "CFAE85", "x", .5), "dab_jasny_z": drewno("Dąb jasny laminat (pion)", "CFAE85", "z", .5),
        "podloga": drewno("P3 panel dąb", "BC9A72", "y", .38, deska=(1380, 190)), "woodec": drewno("Woodec Turner Oak", "B78B5C", "z", .6),
        "welur": tkanina("Zoya 40266 welur", "B8ADA0", sheen=.85, skala=1400, wyp=.35, szorst=.85),
        "posciel": tkanina("Pościel perkal", "F2EEE8", sheen=.15, skala=700, wyp=.25, plamy=.03),
        "poszewka": tkanina("Poszewka len", "E9E2D7", sheen=.2, skala=600, wyp=.45, plamy=.04),
        "len": tkanina("Narzuta len", "CFC3B2", sheen=.35, skala=420, wyp=.9),
        "dywan": tkanina("Dywan wełna", "DCD4C7", sheen=.6, skala=260, wyp=1.2, plamy=.05),
        "zaslona": tkanina("Zasłona len blackout", "D6CCBE", sheen=.35, skala=500, wyp=.6, transl=.25),
        "czarny": metal("Czarny mat", "2A2B2E", .45, .3), "mosiadz": metal("Mosiądz szczotkowany", "B99968", .32),
        "tk_sb": tkanina("Siatka soundbara", "18191C", sheen=.12, skala=2200, wyp=.35, szorst=.88, plamy=.02),
        "lustro": metal("Lustro", "E6E8E8", .02), "szklo_cz": lakier("Ekran TV wyłączony", "0B0C0E", .08, powl=1.0, ziarno=0),
        "donica": lakier("Ceramika", "B68A6A", .65), "osprzet": lakier("Simon 55 kaszmir", "E2DACB", .45),
        "tk1": tkanina("Tk1", "8E8A84"), "tk2": tkanina("Tk2", "D9D2C7"), "tk3": tkanina("Tk3", "5E6B74"),
        "led": emisja("LED 2700 K", temp(2700), led), "led4k": emisja("LED 3000 K", temp(3000), led),
        "led_off": lakier("Profil LED (wył.)", "E4DED4", .4), "szyba": szklo(), "ekran_on": ekran_on(),
        "oczko_on": emisja("Downlight", temp(2700), 25.0), "oczko_off": lakier("Downlight (wył.)", "55524E", .5),
        "ceramika": lakier("Ceramika matowa", "D8D1C5", .7, ziarno=.03), "ziemia": tkanina("Ziemia", "3A2C22", sheen=0, skala=300, wyp=1.5),
        "lodyga": lakier("Łodyga", "5A4A36", .6), "lisc": lisc(),
    }


# ====================================================================== bryły
def _wygladz(o):
    for p in o.data.polygons:
        p.use_smooth = True


def box(name, b, m, bevel=1.5, seg=2):
    x0, y0, z0, x1, y1, z1 = b
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2000, (y0 + y1) / 2000, (z0 + z1) / 2000))
    o = bpy.context.active_object
    o.name = name
    o.scale = ((x1 - x0) / 1000, (y1 - y0) / 1000, (z1 - z0) / 1000)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)   # domyślnie Blender stosuje też położenie — środek obrotu musi zostać w bryle
    if bevel and min(x1 - x0, y1 - y0, z1 - z0) > 4 * bevel:
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method = bevel * MM, seg, "NONE"
    o.data.materials.append(m)
    return o


def miekki(name, b, m, r=30, seg=6, subsurf=0, disp=0.0, disp_skala=.12, obrot=None):
    """Bryła tapicerowana / tekstylna: duży promień krawędzi, wygładzenie, delikatne zafalowanie (kołdra, poduszka, narzuta)."""
    o = box(name, b, m, bevel=0)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments, bv.limit_method = r * MM, seg, "NONE"
    if subsurf:
        sd = o.modifiers.new("Subsurf", "SUBSURF")
        sd.levels = sd.render_levels = subsurf
    if disp:
        rm = o.modifiers.new("Remesh", "SUBSURF")
        rm.subdivision_type, rm.levels, rm.render_levels = "SIMPLE", 3, 3
        tx = bpy.data.textures.new(name + "_fale", "CLOUDS")
        tx.noise_scale = disp_skala
        dp = o.modifiers.new("Displace", "DISPLACE")
        dp.texture, dp.strength, dp.mid_level = tx, disp, .5
    if obrot:
        o.rotation_euler = obrot
    _wygladz(o)
    return o


def walec(name, c, r, a0, a1, m, os_="z", seg=40):
    """Walec: c — środek w płaszczyźnie prostopadłej do osi, a0…a1 — zakres wzdłuż osi [mm]."""
    dl = a1 - a0
    if os_ == "z":
        loc, rot = (c[0], c[1], (a0 + a1) / 2), (0, 0, 0)
    elif os_ == "x":
        loc, rot = ((a0 + a1) / 2, c[0], c[1]), (0, math.radians(90), 0)
    else:
        loc, rot = (c[0], (a0 + a1) / 2, c[1]), (math.radians(90), 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r * MM, depth=dl * MM, location=tuple(v * MM for v in loc), rotation=rot)
    o = bpy.context.active_object
    o.name = name
    _wygladz(o)
    o.data.materials.append(m)
    return o


def gltf(zasob, wys, x, y, z, obrot=0.0):
    """Model CC0 Poly Haven (glTF): skala do zadanej wysokości [mm], dół i środek rzutu w (x, y, z)."""
    przed = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(ZEWN / zasob / f"{zasob}_1k.gltf"))
    nowe = [o for o in bpy.data.objects if o not in przed]
    kor = bpy.data.objects.new(zasob, None)
    bpy.context.collection.objects.link(kor)
    for o in nowe:
        if o.parent is None:
            o.parent = kor
    bpy.context.view_layer.update()

    def ramka():
        pk = [o.matrix_world @ Vector(v) for o in nowe if o.type == "MESH" for v in o.bound_box]
        return Vector((min(p.x for p in pk), min(p.y for p in pk), min(p.z for p in pk))), Vector((max(p.x for p in pk), max(p.y for p in pk), max(p.z for p in pk)))
    a, b = ramka()
    s = wys * MM / (b.z - a.z)
    kor.scale = (s, s, s)
    kor.rotation_euler = (0, 0, obrot)
    bpy.context.view_layer.update()
    a, b = ramka()
    kor.location += Vector((x * MM - (a.x + b.x) / 2, y * MM - (a.y + b.y) / 2, z * MM - a.z))
    return kor


def fikus(M_, cx, cy, z0, wys, seed=11):
    """Fikus sprężysty w ceramicznej doniczce: łodygi i ok. 45 osobnych, wygiętych liści (połysk + przeświecanie) — zamiast brył."""
    import random
    rnd = random.Random(seed)
    dr, dh = 120, 230                                    # promień i wysokość doniczki [mm]
    o = walec("Donica", (cx, cy), dr, z0, z0 + dh, M_["ceramika"], seg=48)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments = .006, 3
    walec("Ziemia", (cx, cy), dr - 12, z0 + dh - 30, z0 + dh - 18, M_["ziemia"], seg=32)
    vs, fs = [], []                                      # liść: dł. 1 (oś x), szer. 0,42, wygięty w dół i złożony wzdłuż nerwu
    nt = 14
    for i in range(nt + 1):
        t = i / nt
        hw = .21 * math.sin(math.pi * min(1, t * 1.05)) ** .75
        zz = -.18 * t * t
        vs += [(t, -hw, zz - .05 * hw), (t, 0, zz), (t, hw, zz - .05 * hw)]
        if i:
            a = 3 * (i - 1)
            fs += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    me = bpy.data.meshes.new("lisc")
    me.from_pydata(vs, [], fs)
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.append(M_["lisc"])
    zp = z0 + dh - 20
    for k in range(3):                                   # trzy łodygi pochylone na zewnątrz
        ang = k * 2.1 + rnd.uniform(-.3, .3)
        tilt = math.radians(rnd.uniform(4, 11))
        L = wys - dh - rnd.uniform(0, 160)
        kier = Vector((math.cos(ang) * math.sin(tilt), math.sin(ang) * math.sin(tilt), math.cos(tilt)))
        baza = Vector((cx + 25 * math.cos(ang), cy + 25 * math.sin(ang), zp)) * MM
        bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.006, depth=L * MM, location=baza + kier * L * MM / 2)
        st = bpy.context.active_object
        st.rotation_euler = kier.to_track_quat("Z", "Y").to_euler()
        st.data.materials.append(M_["lodyga"])
        n = 14 + k * 2
        for j in range(n):
            sj = .25 + .75 * j / (n - 1)
            pos = baza + kier * L * MM * sj
            dl = rnd.uniform(.17, .24) * (1.1 - .35 * sj)
            li = bpy.data.objects.new(f"lisc{k}_{j}", me)
            bpy.context.collection.objects.link(li)
            li.location = pos
            li.scale = (dl, dl, dl)
            li.rotation_euler = (rnd.uniform(-.25, .25), -math.radians(rnd.uniform(20, 55)), ang + j * 2.4 + rnd.uniform(-.4, .4))


def zaslona(name, b, m):
    """Zasłona marszczona: fala co ok. 110 mm na pełną głębokość pakietu, grubość 3 mm, wygładzona."""
    x0, y0, z0, x1, y1, z1 = b
    n = max(12, int((x1 - x0) / 14))
    vs, fs = [], []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        y = (y0 + y1) / 2 + math.sin(2 * math.pi * (x - x0) / 110) * (y1 - y0) * .45
        vs += [(x * MM, y * MM, z0 * MM), (x * MM, y * MM, z1 * MM)]
        if i:
            fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    sol = o.modifiers.new("Grubosc", "SOLIDIFY")
    sol.thickness = .003
    _wygladz(o)
    return o


# ====================================================================== powłoka pomieszczeń
def powloka(M_):
    T, Hh = M_["tynk"], D.H
    box("Posadzka", (13300, -17700, -40, 18000, -9800, 0), M_["podloga"], bevel=0)
    box("Strop", (13300, -17700, Hh, 18000, -9800, Hh + 200), M_["sufit"], bevel=0)
    box("SW18", (13300, -17600, 0, D.XW, -9800, Hh), T, bevel=0)
    box("SZ17_N", (D.XE, D.OKNO_O8[1], 0, 18000, -11000, Hh), T, bevel=0)
    box("SZ17_O8_nad", (D.XE, D.OKNO_O8[0], D.OKNO_O8[3], 18000, D.OKNO_O8[1], Hh), T, bevel=0)
    box("SZ17_S", (D.XE, -17600, 0, 18000, D.OKNO_O8[0], Hh), T, bevel=0)
    box("O8_szyba", (17760, D.OKNO_O8[0] + 60, 60, 17766, D.OKNO_O8[1] - 60, D.OKNO_O8[3] - 60), M_["szyba"], bevel=0)
    # Słupki pionowe skrócone do 60 .. z1-60 -> zero Z-fightingu w narożnikach ramy O8!
    for k, (ya, yb, za, zb) in enumerate((
        (D.OKNO_O8[0], D.OKNO_O8[0] + 60, 60, D.OKNO_O8[3] - 60),
        (D.OKNO_O8[1] - 60, D.OKNO_O8[1], 60, D.OKNO_O8[3] - 60),
        (D.OKNO_O8[0], D.OKNO_O8[1], 0, 60),
        (D.OKNO_O8[0], D.OKNO_O8[1], D.OKNO_O8[3] - 60, D.OKNO_O8[3]),
    )):
        box(f"O8_rama{k}", (17730, ya, za, 17800, yb, zb), M_["woodec"])
    x0, x1, _, z1 = D.OKNO_O4
    box("SZ_S_W", (13300, -17700, 0, x0, D.YS, Hh), T, bevel=0)
    box("SZ_S_E", (x1, -17700, 0, 18000, D.YS, Hh), T, bevel=0)
    box("SZ_S_nad", (x0, -17700, z1, x1, D.YS, Hh), T, bevel=0)
    box("O4_szyba_W", (x0 + 70, -17452, 40, (x0 + x1) / 2 - 40, -17446, z1 - 70), M_["szyba"], bevel=0)
    box("O4_szyba_E", ((x0 + x1) / 2 + 40, -17432, 40, x1 - 70, -17426, z1 - 70), M_["szyba"], bevel=0)
    # Słupki pionowe O4 skrócone do 40 .. z1-70 -> zero Z-fightingu na styku z progiem i nadprożem!
    for k, (xa, xb) in enumerate(((x0, x0 + 70), ((x0 + x1) / 2 - 45, (x0 + x1) / 2 + 45), (x1 - 70, x1))):
        box(f"O4_rama{k}", (xa, -17480, 40, xb, -17400, z1 - 70), M_["woodec"])
    box("O4_rama_g", (x0, -17480, z1 - 70, x1, -17400, z1), M_["woodec"])
    box("O4_prog", (x0, -17480, 0, x1, -17400, 40), M_["woodec"])
    a0, a1, _, zd = D.DRZWI_D107
    box("SW17_W", (13300, D.YNP, 0, a0, -9800, Hh), T, bevel=0)
    box("SW17_E", (a1, D.YNP, 0, 15620, -9800, Hh), T, bevel=0)
    box("SW17_nad", (a0, D.YNP, zd, a1, -9800, Hh), T, bevel=0)
    box("D107_skrzydlo", (a0 + 40, -9960, 0, a1 - 40, -9920, zd - 20), M_["biel"])
    box("SW15_lazienka", (D.XP, -11119, 0, 15620, -9800, Hh), T, bevel=0)
    box("SW14", (15565, -11119, 0, 18000, D.YG_N, Hh), T, bevel=0)


def oprawy_i_osprzet(M_, pora, dodatkowe=()):
    """Tuby natynkowe dark-light Ø 72 × 120 (SM1a–d, Ga3a/b — P-229) i osprzęt Simon 55 na widocznych licach (TH02 ukryty pod PTV!)."""
    on = pora == "wieczor"
    for k, (x, y) in {"SM1a": (14920, -10850), "SM1b": (14920, -12240), "SM1c": (14920, D.OS + 1000), "SM1d": (14920, D.OS - 1000),
                      "Ga3a": (16140, -12230), "Ga3b": (17120, -12230)}.items():
        walec(f"{k}_ring", (x, y), 36, D.H - 120, D.H - 0.5, M_["biel"])
        walec(f"{k}_wn",   (x, y), 29, D.H - 121, D.H - 96,  M_["czarny"])
        walec(f"{k}_lico", (x, y), 22, D.H - 98,  D.H - 92,  M_["oczko_on"] if on or ("SM1" in dodatkowe and k in ("SM1a", "SM1b")) else M_["oczko_off"])
    # czujki na stropie: dym DET10 (TSD-1), ruch PIR08 (AQUA S), obecność CZ2 (MSA200D RC)
    for k, (x, y), r_, g in (("DET10", (14920, -13320), 50, 45), ("PIR08", (14797, -12891), 32, 40), ("CZ2", (16000, -12284), 26, 34)):
        walec(k, (x, y), r_, D.H - g, D.H - 0.5, M_["biel"])
    for p in D.PUNKTY:
        pid, x, y, h = p[0], p[3], p[4], p[5]
        if pid not in ("GN10", "GN11", "KL6", "KL7", "KL8"):
            continue
        w = 152 if pid.startswith("GN") else 81
        if pid == "KL8":
            box(pid, (x, y - w / 2, h - 40, x + 9, y + w / 2, h + 40), M_["osprzet"], bevel=1)
        else:
            box(pid, (x - 9, y - w / 2, h - 40, x, y + w / 2, h + 40), M_["osprzet"], bevel=1)


def naroznik_r(name, x0, y0, r, z0, z1, m, x_wew, y_wew, seg=40):
    """Płynny zaoblony narożnik ćwierćwalcowy (SW: od (x0, y0+r) do (x0+r, y0)) z wycięciem pod G01 i gładkim cieniowaniem łuku."""
    cx, cy = x0 + r, y0 + r
    pts2d = [(cx + r * math.cos(math.pi + 0.5 * math.pi * i / seg), cy + r * math.sin(math.pi + 0.5 * math.pi * i / seg)) for i in range(seg + 1)]
    # zamknięcie tylne bez kolizji z G01 (x_wew, y_wew)
    pts2d += [(cx, y_wew), (x_wew, y_wew), (x_wew, cy)]
    n = len(pts2d)
    vs = [(px * MM, py * MM, z0 * MM) for px, py in pts2d] + [(px * MM, py * MM, z1 * MM) for px, py in pts2d]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs.append((i, j, n + j, n + i))
    fs.append(tuple(range(n - 1, -1, -1)))
    fs.append(tuple(range(n, 2 * n)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    for idx, poly in enumerate(me.polygons):
        poly.use_smooth = idx < seg
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def kinkiet(M_, k, E):
    """Kinkiet: tarcza ścienna, ramię, głowica z rozpraszaczem (z brył KK-k* w syp_dane)."""
    b = E[f"KK-{k}"]["b"]
    yc, zc = (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
    walec(f"KK-{k}-tarcza", (yc, zc), 38, D.XE - 54, D.XE - 40, M_["czarny"], os_="x")
    r_ = E[f"KK-{k}-r"]["b"]
    walec(f"KK-{k}-ramie", (yc, (r_[2] + r_[5]) / 2), 6, r_[0], r_[3], M_["czarny"], os_="x")
    g = E[f"KK-{k}-g"]["b"]
    xg = (g[0] + g[3]) / 2
    walec(f"KK-{k}-glowica", (xg, yc), 36, g[2] + 6, g[5], M_["mosiadz"])
    walec(f"KK-{k}-klosz", (xg, yc), 31, g[2] + 2, g[2] + 6, M_["led"])


def plachta(name, m, x0, x1, y0, y1, ztop, zdol, zwis=70, gr=25, fala=(150, 16), puch=7, seed=3, nogi=True):
    """Płachta tkaniny na materacu (kołdra, narzuta): wierzch z delikatnym puchem, boki i koniec od nóg opadają z pionowymi fałdami."""
    import random
    rnd = random.Random(seed)
    f1, f2, f3 = (rnd.uniform(0, 6.28) for _ in range(3))
    xa, ya, yb = x0 - (zwis if nogi else 0), y0 - zwis, y1 + zwis
    nx, ny = max(60, int((x1 - xa) / 16)), max(60, int((yb - ya) / 16))
    vs, fs = [], []
    for i in range(nx + 1):
        x = xa + (x1 - xa) * i / nx
        for j in range(ny + 1):
            y = ya + (yb - ya) * j / ny
            dy, dx = max(y0 - y, y - y1, 0), (max(x0 - x, 0) if nogi else 0)
            t = min(1.0, max(dy, dx) / zwis)
            st = t * t * (3 - 2 * t)
            z = ztop - (ztop - zdol) * st + puch * (1 - st) * (math.sin(x / 230 + f1) * math.sin(y / 170 + f2) + .5 * math.sin(x / 97 + f3))
            fx = fala[1] * st * (math.sin(2 * math.pi * x / fala[0] + f2) + .4 * math.sin(2 * math.pi * x / (fala[0] * .37) + f3))
            yy = y + (fx if dy > 0 else 0) * (-1 if y < y0 else 1)          # łagodne fale tylko wzdłuż długich boków
            xx = x
            vs.append((xx * MM, yy * MM, z * MM))
            if i and j:
                a = (i - 1) * (ny + 1) + j - 1
                fs.append((a, a + ny + 1, a + ny + 2, a + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    so = o.modifiers.new("Grubosc", "SOLIDIFY")
    so.thickness = gr * MM
    sd = o.modifiers.new("Wygladz", "SUBSURF")
    sd.levels = sd.render_levels = 1
    _wygladz(o)
    return o


def lozko(M_, E):
    """Łóżko Tapirobek z pościelą: rama i zagłówek tapicerowane (welur), materac, kołdra, poduszki, narzuta lniana."""
    x0, y0, z0, x1, y1, z1 = E["LOZ"]["b"]
    miekki("LOZ-rama", (x0, y0, z0, x1, y1, z1), M_["welur"], r=18, seg=4)
    xm0, ym0, _, xm1, ym1, _ = E["LOZ-mat"]["b"]
    miekki("LOZ-materac", (xm0, ym0, 400, xm1, ym1, 615), M_["posciel"], r=45, seg=6)
    plachta("LOZ-koldra", M_["posciel"], xm0, xm1 - 470, ym0, ym1, 645, 450, zwis=70, gr=30, fala=(360, 7), puch=9, seed=3)
    plachta("LOZ-narzuta", M_["len"], xm0 - 10, xm0 + 610, ym0 - 5, ym1 + 5, 670, 470, zwis=80, gr=7, fala=(300, 8), puch=3, seed=8)
    for k in [k for k in E if k.startswith("LOZ-pod")]:
        a, b_, c, d, e, f = E[k]["b"]
        miekki(k, (a + 40, b_ + 10, 630, d + 40, e - 10, 860), M_["poszewka"], r=95, seg=6, subsurf=1, disp=.010, disp_skala=.12, obrot=(0, math.radians(20), 0))
    for k in [k for k in E if k.startswith("LOZ-zag")]:
        miekki(k, E[k]["b"], M_["welur"], r=28, seg=6)
    for k in [k for k in E if k.startswith("LOZ-n")]:
        a, b_, c, d, e, f = E[k]["b"]
        walec(k, ((a + d) / 2, (b_ + e) / 2), 14, c, f, M_["czarny"], seg=16)


# ====================================================================== światło
def swiat(pora):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Swiat")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out, bg = nt.nodes.new("ShaderNodeOutputWorld"), nt.nodes.new("ShaderNodeBackground")
    t, mp, tc = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexCoord")
    t.image = bpy.data.images.load(str(HDRI / ("forest.exr" if pora == "dzien" else "night.exr")))
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(110))
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    nt.links.new(t.outputs[0], bg.inputs[0])
    nt.links.new(bg.outputs[0], out.inputs[0])
    bg.inputs[1].default_value = {"dzien": 2.2, "wieczor": .45, "seans": .05, "noc": .05}[pora]     # wieczór = niebieska godzina za oknem


def swiatla(pora, dodatkowe=()):
    col = bpy.context.collection

    def obj(nm, ld, loc):
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = Vector([v * MM for v in loc])
        return o

    def area(nm, loc, tgt, sx, sy, e, kol=temp(2700), portal=False):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, "RECTANGLE", sx * MM, sy * MM, kol
        if portal:
            ld.cycles.is_portal = True
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()

    def spot(nm, loc, e, kat=60, kol=temp(2700)):
        ld = bpy.data.lights.new(nm, "SPOT")
        ld.energy, ld.spot_size, ld.spot_blend, ld.color, ld.shadow_soft_size = e, math.radians(kat), .6, kol, .03
        obj(nm, ld, loc)

    def pas(nm, p0, p1, tgt, szer, e, kol=temp(2700)):
        """Taśma LED od p0 do p1 świecąca w stronę tgt — światło powierzchniowe z jawną orientacją."""
        a0, a1, t = (Vector([v * MM for v in q]) for q in (p0, p1, tgt))
        c = (a0 + a1) / 2
        xl = (a1 - a0).normalized()
        zl = -(t - c).normalized()
        xl = (xl - xl.dot(zl) * zl).normalized()
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, "RECTANGLE", (a1 - a0).length, szer * MM, kol
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = c
        o.rotation_euler = Matrix((xl, zl.cross(xl), zl)).transposed().to_euler()

    def punkt(nm, loc, e, r=.03, kol=temp(2700)):
        ld = bpy.data.lights.new(nm, "POINT")
        ld.energy, ld.shadow_soft_size, ld.color = e, r, kol
        obj(nm, ld, loc)

    if pora == "dzien":                                   # słońce popołudniowe od płd.-zach. przez HS O4 + portale w oknach
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy, d.angle, d.color = 4.5, math.radians(1.2), temp(5200)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        az, h = math.radians(205), math.radians(24)
        o.rotation_euler = Vector((math.sin(az) * math.cos(h), math.cos(az) * math.cos(h), math.sin(h))).to_track_quat("Z", "Y").to_euler()
        x0, x1, _, z1 = D.OKNO_O4
        area("Portal_O4", ((x0 + x1) / 2, -17490, z1 / 2), ((x0 + x1) / 2, -15000, z1 / 2), x1 - x0, z1, 1, portal=True)
        area("Portal_O8", (17810, (D.OKNO_O8[0] + D.OKNO_O8[1]) / 2, 1150), (16000, (D.OKNO_O8[0] + D.OKNO_O8[1]) / 2, 1150), 800, 2300, 1, portal=True)
        if "SM1" in dodatkowe:                              # przejście bez okna: downlighty SM1a/b włączone także w dzień
            for k, y in (("a", -10850), ("b", -12240)):
                spot(f"SM1{k}", (14920, y, D.H - 124), 9.0)
        return
    wieczor = pora == "wieczor"
    if pora in ("wieczor", "seans"):                       # SM7: halo zabudowy TV — taśma na tylnym obwodzie świeci na ścianę (3 krawędzie)
        f = 1.0 if wieczor else .7
        x, P0, P1, Z0, Z1 = D.XW + 44, D.OS - 1170, D.YR - 48, 630, 2270
        pas("SM7_G", (x, P0, Z1), (x, P1, Z1), (D.XW, (P0 + P1) / 2, Z1 + 400), 12, 9 * f)
        pas("SM7_D", (x, P0, Z0), (x, P1 - 130, Z0), (D.XW, (P0 + P1 - 130) / 2, Z0 - 400), 12, 6.2 * f)
        pas("SM7_L", (x, P0, Z0), (x, P0, Z1), (D.XW, P0 - 400, (Z0 + Z1) / 2), 12, 5 * f)
    if wieczor:
        for k, y in (("a", -10850), ("b", -12240), ("c", D.OS + 1000), ("d", D.OS - 1000)):
            spot(f"SM1{k}", (14920, y, D.H - 124), 5.0)
        for k, s in (("N", 1), ("S", -1)):
            yc = D.OS + s * 1493
            spot(f"KK-{k}-swiatlo", (D.XE - 310, yc, 1088), 6.0, kat=80)
            area(f"KK-{k}-gora", (D.XE - 60, yc, 1215), (D.XE - 60, yc, 1800), 60, 60, 1.2)
        area("SM8_E", (D.XE - 20, (D.YS + D.Y_ZGS) / 2, 1310), (D.XE - 20, (D.YS + D.Y_ZGS) / 2, 2800), 30, D.Y_ZGS - D.YS - 40, 10)
        area("SM4", (15640, D.YS + 154, 2640), (15640, D.YS + 154, 0), 3900, 20, 22)
        area("Ga3", (16600, -12280, 2780), (16600, -12280, 0), 1200, 200, 16, temp(3000))
        for k, yy in (("G01", -12804), ("G02", -11764)):
            area(f"Ga_{k}", (16600, yy, 2380), (16600, yy, 0), 1900, 30, 3, temp(3000))
    area("SM5a", (D.XW + 555, -11764, 70), (D.XW + 555, -11764, 0), 20, 3400, 6 if wieczor else 14)
    kl = D.K1 - D.K0 - 120
    area("SM5c", (D.XW + 282, (D.K0 + D.K1) / 2, 90), (D.XW + 282, (D.K0 + D.K1) / 2, 0), 20, kl, (4 if wieczor else 8) * kl / 2480)
    if pora == "noc":
        for k, s in (("N", 1), ("S", -1)):
            area(f"SM9{k}", (D.XE - 245, D.OS + s * 1493, 244), (D.XE - 245, D.OS + s * 1493, 0), 340, 440, 3.0)


WLACZONE = {  # LED świecące w danym trybie (prefiks id elementu)
    "dzien": (),
    "wieczor": ("SM4", "SM5", "SM7", "SM8", "G01-led", "G02-led"),
    "noc": ("SM5", "SM9"),
    "seans": ("SM5", "SM7"),
}
EV = {"dzien": -.2, "wieczor": .7, "noc": 2.0, "seans": 1.0}                 # ekspozycja [EV] (AgX, Medium High Contrast)
BALANS = {"dzien": (5450, 15), "wieczor": (3300, -40), "noc": (3300, -40), "seans": (4000, -30)}   # odcień ujemny usuwa magentę (test 2026-12-19: a* 11,5 → 3,9)

KADRY = {  # nazwa: (oko [mm], cel [mm], ogniskowa, pora, katalog, korekta EV) — kamera w poziomie, kadr przesunięty (piony pionowe)
    "07a_Sypialnia_Sciana_TV_Wieczor": ((16950, -15550, 1250), (13700, -15050, 1250), 21, "wieczor", OUT107, 0.0),
    "07f_Sciana_TV_Seans": ((16750, -15400, 1150), (13700, -15250, 1380), 24, "seans", OUT107, 0.0),
    "07b_Sypialnia_Lozko_Wieczor": ((14650, -17080, 1550), (17600, -14600, 950), 20, "wieczor", OUT107, -.3),
    "07c_Przejscie_LED_nocny": ((15250, -10350, 1450), (14300, -15300, 700), 20, "noc", OUT107, 0.0),
    "07d_Sypialnia_Dzien": ((14250, -13700, 1550), (17200, -16700, 1000), 20, "dzien", OUT107, .2),
    "07e_Przejscie_Szafa_Dzien": ((14880, -10300, 1550), (14700, -14800, 1150), 20, "dzien", OUT107, 1.6),
    "06a_Garderoba_Wieczor": ((15640, -12284, 1550), (17625, -12284, 1250), 18, "wieczor", OUT106, 0.0),
}


def scena(pora, dodatkowe=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    try:                                                   # OptiX nie kompiluje jąder na GTX 1660 Ti (sprawdzone 2026-12-18) — tylko CUDA
        pr.compute_device_type = "CUDA"
        pr.get_devices()
        for d in pr.devices:
            d.use = d.type == "CUDA"
        sc.cycles.device = "GPU"
    except Exception:
        pass
    M_ = materialy(pora)
    powloka(M_)
    E = {e["id"]: e for e in D.elementy()}
    wl = WLACZONE[pora]
    for k, e in E.items():
        t = e["typ"]
        if t in ("szafa_gard", "obrys", "czujnik", "drzwi"):          # obrysy tylko do rzutu; drzwi garderoby otwarte (skrzydło w kieszeni)
            continue
        if k.startswith(("LOZ", "KK-")):
            continue
        if t == "led":
            box(k, e["b"], M_["led"] if any(k.startswith(p) for p in wl) else M_["led_off"], bevel=0)
        elif t == "tv":
            box(k, e["b"], M_["ekran_on"] if pora == "seans" else M_["szklo_cz"], bevel=4, seg=3)
        elif t == "soundbar":
            x0, y0, z0, x1, y1, z1 = e["b"]
            miekki(k, (x0, y0, z0, x1, y1, z1), M_["czarny"], r=14, seg=4)
            box(k + "_siatka", (x1 - 3, y0 + 18, z0 + 12, x1 + 1, y1 - 18, z1 - 12), M_["tk_sb"], bevel=2, seg=2)
            box(k + "_dioda", (x1, (y0 + y1) / 2 - 4, z0 + 28, x1 + 1.5, (y0 + y1) / 2 + 4, z0 + 32), M_["led"] if pora in ("wieczor", "seans") else M_["led_off"], bevel=0)
        elif t == "naroznik_r":
            naroznik_r(k, D.PART_W[0], D.Y_ZGS, D.ZG_R, 40, D.H, M_["tynk"], D.PART_W[1], D.PART_S[1], seg=44)
            naroznik_r(k + "_cok", D.PART_W[0] + 10, D.Y_ZGS + 10, D.ZG_R - 10, 0, 40, M_["cokol"], D.PART_W[1], D.PART_S[1], seg=32)
        elif k in ("ZG-W", "ZG-S"):
            box(k, e["b"], M_.get(e["mat"], M_["dab"]), bevel=0)
        elif t == "zaslona":
            zaslona(k, e["b"], M_["zaslona"])
        elif t in ("roslina", "roslina_k"):
            x0, y0, z0, x1, y1, z1 = e["b"]
            fikus(M_, (x0 + x1) / 2, (y0 + y1) / 2, z0, (z1 - z0) if t == "roslina_k" else 1500)
        elif t == "dekor":
            x0, y0, z0, x1, y1, z1 = e["b"]
            gltf("ceramic_vase_02", z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, z0)
        elif t == "dywan":
            miekki(k, e["b"], M_["dywan"], r=6, seg=2)
        elif t in ("ubranie",):                         # odzież na wieszaku: miękka bryła z fałdami + haczyk wieszaka
            x0, y0, z0, x1, y1, z1 = e["b"]
            xc = (x0 + x1) / 2
            miekki(k, (xc - 9, y0, z0, xc + 9, y1, z1 - 25), M_.get(e["mat"], M_["tk2"]), r=8, seg=3, disp=.006, disp_skala=.05)
            walec(k + "_wieszak", ((y0 + y1) / 2, z1 - 12), 2.5, xc - 2, xc + 2, M_["czarny"], os_="x", seg=8)
        elif t in ("zlozone", "but", "pudelko"):          # rzeczy na półkach: miękkie krawędzie
            miekki(k, e["b"], M_.get(e["mat"], M_["tk2"]), r={"zlozone": 14, "but": 24}.get(t, 6), seg=4)
        elif e["mat"] == "dab_jasny" and t in ("przegroda",):
            box(k, e["b"], M_["dab_jasny_z"])
        else:
            box(k, e["b"], M_.get(e["mat"], M_["biel"]))
    lozko(M_, E)
    for s in ("N", "S"):
        kinkiet(M_, s, E)
    oprawy_i_osprzet(M_, pora, dodatkowe)
    swiat(pora)
    swiatla(pora, dodatkowe)
    return sc


def render(nazwa, spp, szer):
    oko, cel, f, pora, kat, dev = KADRY[nazwa]
    sc = scena(pora, ("SM1",) if nazwa.startswith("07e") else ())
    cam = bpy.data.cameras.new(nazwa)
    cam.lens, cam.sensor_width, cam.clip_start = f, 36, .02
    o = bpy.data.objects.new(nazwa, cam)
    e, c = Vector(oko) * MM, Vector(cel) * MM
    o.location = e
    d = c - e
    o.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat("-Z", "Y").to_euler()   # poziomo: piony pionowe, kadr przesunięty obiektywem
    cam.shift_y = d.z / math.hypot(d.x, d.y) * f / 36
    sc.collection.objects.link(o)
    sc.camera = o
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = szer, int(szer * .75), 100
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = spp, True, .01
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 10, 6, 4, 4, 16
    cy.sample_clamp_indirect = 6.0
    vs = sc.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    vs.exposure = EV[pora] + dev
    wb = os.environ.get("SYP_WB")                          # test balansu: SYP_WB="T,tint" albo "off"; SYP_LOOK — nazwa looku AgX
    if os.environ.get("SYP_LOOK"):
        vs.look = os.environ["SYP_LOOK"]
    if hasattr(vs, "use_white_balance"):
        vs.use_white_balance = wb != "off"
        vs.white_balance_temperature, vs.white_balance_tint = tuple(float(v) for v in wb.split(",")) if wb and wb != "off" else BALANS[pora]
    kat.mkdir(parents=True, exist_ok=True)
    r.image_settings.file_format = "PNG"
    r.filepath = str(kat / f"{nazwa}{os.environ.get('SYP_SUFIKS', '')}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 200
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
