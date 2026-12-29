# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D WC gościnnego 1.08 — WERSJA 3 PREMIUM (Blender 5.2 LTS, Cycles GPU CUDA).

Architektura wnętrz klasy boutique-hotel, 100% spójna z zatwierdzoną Łazienką rodziców 1.05 (W5):
  - Ściana S: architektoniczny portal pionowych ryfli 3D (96 cm, od podłogi do sufitu!) oddzielony od gładkiego
    piaskowego gresu 120×60 wbudowaną PIONOWĄ LINIĄ ŚWIATŁA LED 2700K + górnym myciem ryfli!
  - Rzeźbiarska konsola umywalkowa 96 cm (57 cm czystego oddechu od strefy WC — ZERO kolizji z papierem/szczotką!):
    monoblok Corian Glacier White (gr. 6,5 cm) ze zintegrowaną misą + PODTYNKOWA bateria ścienna Hansgrohe (stal szczotk.)
    + lekka podwieszana szafka dąb F2 (wys. 34,5 cm, 1 czysty bezuchwytowy front + LED nocny WC2a pod spodem).
  - Designerskie bezramowe lustro — CZYSTY PÓŁOKRĄG 180° (R=74 cm, +108..+256 cm) wychodzący wprost ze ściany E
    z aksamitnym HALO LED 3000K (36 cm przerwy nad blatem w osi umywalki — ZERO chlapania!).
  - Monolityczna zabudowa Geberitu (1:1 jak nad WC w zatwierdzonej 1.05!):
    gładki gres 120×60 + Geberit Acanto + Sigma 30 + ścienny uchwyt papieru z półeczką i podwieszana szczotka (PVD)
    + 26 mm ARCHITEKTONICZNA SZCZELINA CIENIOWA LED 2700K (+120..+122,6 cm) pod lewitującą 3-frontową szafką dębową F2
    DO SUFITU (5 półek na środki czystości, zapas 30+ rolek papieru i ręczniki gościnne!).
  - ZERO zbędnych bibelotów, kaktusów i kubełków — czysty, ponadczasowy minimalizm Japandi!

Uruchomienie:
  blender.exe -b --factory-startup -P render_wc.py -- [kadr ...] [--s 128] [--w 1920]
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wc_dane as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "02_Kondygnacje" / "01_Parter" / "1.08_WC_goscinne" / "02_wnetrze"
OUT_DIR.mkdir(parents=True, exist_ok=True)
MM = 0.001


def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mnoz_c(c, f):
    return tuple(min(1.0, v * f) for v in c)


def temp(k):
    t = k / 100.0
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -0.0755
    b = 255 if t >= 66 else 0 if t <= 19 else 138.5 * math.log(t - 10) - 305
    c = [max(0, min(255, v)) / 255.0 for v in (r, g, b)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    y = c[0] * 0.2126 + c[1] * 0.7152 + c[2] * 0.0722
    return tuple(v / y for v in c)


# ====================================================================== 1. Materiały PBR (identyczne z 1.05 + AO)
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

    def dodaj_ao(self, kol_out, moc=0.18, dist=0.15):
        ao = self.n("ShaderNodeAmbientOcclusion", samples=8)
        ao.inputs["Distance"].default_value = dist
        return self.mnoz(kol_out, ao.outputs["Color"], moc)

    def bsdf(self, kol=None, rgb=(1, 1, 1), szorst=0.5, met=0.0, wyp=None, wyp_s=0.1, wyp_d=0.001, powl=0.0, sss=0.0, ao=0.18):
        b = self.n("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value = szorst
        b.inputs["Metallic"].default_value = met
        if kol is not None:
            col_in = self.dodaj_ao(kol, moc=ao) if (ao > 0 and met < 0.5) else kol
            self.l(col_in, b.inputs["Base Color"])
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

    b = m.bsdf(col, szorst=szorst, wyp=sub.outputs[0], wyp_s=0.14, wyp_d=0.0012, powl=0.10, ao=0.20)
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
    m.bsdf(k, szorst=szorst, wyp=por, wyp_s=0.11, wyp_d=0.0005, powl=0.06, ao=0.22)
    return m.m


def tkanina_wafel(nazwa, hx, sheen=0.55, skala=520, wyp=0.95, szorst=0.94):
    m = M(nazwa)
    rgb = lin(hx)
    w1 = m.szum(m.poz((1.0, 1.0, 1.0)), skala, 4, 0.70)
    w2 = m.szum(m.poz((2.0, 2.0, 2.0)), skala * 0.18, 4, 0.60)
    k = m.rampa(w2, [(0.25, mnoz_c(rgb, 0.84)), (0.75, mnoz_c(rgb, 1.08))])
    b = m.bsdf(k, szorst=szorst, wyp=w1, wyp_s=wyp, wyp_d=0.0022, ao=0.14)
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Roughness"].default_value = 0.48
    return m.m


def tynk(nazwa, hx):
    m = M(nazwa)
    rgb = lin(hx)
    k = m.rampa(m.szum(m.poz(), 1.4, 5, 0.55), [(0.35, mnoz_c(rgb, 0.985)), (0.65, mnoz_c(rgb, 1.01))])
    m.bsdf(k, szorst=0.92, wyp=m.szum(m.poz(), 900, 3, 0.6), wyp_s=0.05, wyp_d=0.0004, ao=0.14)
    return m.m


def lakier(nazwa, hx, szorst=0.45, powl=0.0, sss=0.0, ao=0.12):
    m = M(nazwa)
    rgb = lin(hx)
    k = m.rampa(m.szum(m.poz(), 3.0, 4, 0.5), [(0.35, mnoz_c(rgb, 0.99)), (0.65, mnoz_c(rgb, 1.01))])
    m.bsdf(k, szorst=szorst, powl=powl, sss=sss, wyp=m.szum(m.poz(), 2200, 2, 0.5), wyp_s=0.02, wyp_d=0.00018, ao=ao)
    return m.m


def stal_szczotk(nazwa, hx="C6C3BC", szorst=0.22, met=0.97):
    m = M(nazwa)
    brush = m.szum(m.poz((6, 180, 6)), 10.0, 4, 0.55)
    b = m.bsdf(rgb=lin(hx), szorst=szorst, met=met, wyp=brush, wyp_s=0.045, wyp_d=0.00025, ao=0.0)
    r_map = m.rampa(brush, [(0.25, (szorst - 0.04,) * 3), (0.75, (szorst + 0.05,) * 3)])
    m.l(r_map, b.inputs["Roughness"])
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
        "ryfel":    gres_120x60("PlytkaRyflowana", "D4CABB", "C9BEB0", "B5AA9B", "xz", szorst=0.36),
        "sufit":    tynk("SufitMonolit", "F4F1EC"),
        "farba_sc": tynk("FarbaScianaKaszmir", "E5DDD1"),
        "dab":      drewno("F2_DabFornir", "BC9467", "z", 0.42),
        "dab_poz":  drewno("F2_DabPoziom", "BC9467", "y", 0.44),
        "corian":   lakier("CorianGlacierWhite", "F5F3EF", szorst=0.20, powl=0.24, sss=0.06, ao=0.10),
        "ceramika": lakier("CeramikaGeberit", "F8F7F5", szorst=0.06, powl=0.95, ao=0.08),
        "armatura": stal_szczotk("StalSzczotkowanaPVD", "C5C2BA", szorst=0.22, met=0.97),
        "stal_c":   stal_szczotk("StalSzczotkowanaCiemn", "9A9790", szorst=0.26, met=0.95),
        "lustro":   stal_szczotk("LustroSrebrne", "ECEEEE", szorst=0.005, met=1.0),
        "bursztyn": szklo_bursztyn("ButelkaBursztyn"),
        "osprzet":  lakier("Simon55Kaszmir", "DDD5C8", szorst=0.40),
        "drzwi":    lakier("DrzwiKaszmir", "CFC6B8", szorst=0.48),
        "recz_b":   tkanina_wafel("RecznikLenBez", "D8CFC2"),
        "recz_s":   tkanina_wafel("RecznikOliwka", "8E9385"),
        "recz_k":   tkanina_wafel("RecznikKrem", "EBE5DC"),
        "papier":   lakier("PapierToaletowy", "F4F2EE", szorst=0.88),
        "tektura":  lakier("TulejaTektura", "9E8970", szorst=0.85),
        "kamien_d": lakier("TacaTrawertyn", "CFC4B4", szorst=0.58),
        "chemia_1": lakier("ButelkaChemiaBiala", "ECE9E2", szorst=0.28, powl=0.25),
        "chemia_2": lakier("ButelkaChemiaSzałwia", "8A9686", szorst=0.30, powl=0.25),
        "chemia_3": lakier("ButelkaChemiaPiasek", "C2B49E", szorst=0.32, powl=0.20),
        "blenda_c": lakier("BlendaCieniowa", "3A3835", szorst=0.75, ao=0.0),
        # Emisje LED i opraw (czyste, nienachalne, ciepłe architektoniczne światło!)
        "led_halo":  emisja("LED_Halo3000K", temp(3000), 7.0 if dzien else (6.0 if noc else 14.0)),
        "led_noc":   emisja("LED_Noc2700K", temp(2700), 3.0 if dzien else (14.0 if noc else 10.0)),
        "led_arch":  emisja("LED_Arch2700K", temp(2700), 5.5 if dzien else (11.0 if noc else 14.0)),
        "oczko_on":  emisja("OprawaOn", temp(3000), 22.0),
        "oczko_off": lakier("OprawaOff", "66635E", szorst=0.45),
        "oprawa_ob": lakier("RamkaSufit", "F0EDE8", szorst=0.45),
    }


# ====================================================================== 2. Prymitywy i realistyczne bryły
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


def recznik_na_relingu(name, x0, x1, y_bar, z_bar, dl_przod, dl_tyl, m):
    """Pięknie, naturalnie przewieszony ręcznik lniany przez poziomy reling ścienny (bmesh + Solidify + Subsurf)."""
    nu, nv = 24, 34
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    r_bar = 11.0
    grid = []
    # Parametr v: 0..0.42 tylna warstwa (od dołu w górę), 0.42..0.58 łuk na relingu, 0.58..1.00 przednia warstwa (w dół)
    for iv in range(nv + 1):
        v = iv / nv
        row = []
        for iu in range(nu + 1):
            u = iu / nu
            x = x0 + u * (x1 - x0)
            wave = 4.5 * math.sin(u * math.pi * 3.0) * math.sin(v * math.pi)
            if v < 0.42:
                t = v / 0.42  # 0=dół tyłu, 1=styk z relingiem tył
                y = y_bar - r_bar - 2.0 + 3.0 * (1.0 - t) + wave * 0.4
                z = z_bar - dl_tyl * (1.0 - t)
            elif v <= 0.58:
                ang = math.pi * (v - 0.42) / 0.16  # 0 (tył -Y) -> pi (przód +Y)
                y = y_bar - (r_bar + 3.0) * math.cos(ang)
                z = z_bar + (r_bar + 3.0) * math.sin(ang)
            else:
                t = (v - 0.58) / 0.42  # 0=styk z relingiem przód, 1=dół przodu
                y = y_bar + r_bar + 3.0 + 6.0 * math.sin(t * math.pi * 0.7) + wave
                z = z_bar - dl_przod * t - 4.0 * math.sin(u * math.pi) * t
            row.append(bm.verts.new((x * MM, y * MM, z * MM)))
        grid.append(row)
    for iv in range(nv):
        for iu in range(nu):
            bm.faces.new([grid[iv][iu], grid[iv][iu + 1], grid[iv + 1][iu + 1], grid[iv + 1][iu]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    so = o.modifiers.new("Grubosc", "SOLIDIFY")
    so.thickness = 4.2 * MM
    sd = o.modifiers.new("Wygladz", "SUBSURF")
    sd.levels = sd.render_levels = 2
    _wygladz(o)
    return o


def czysty_polokrag_plyta(name, x_wall, y0, y1, zc, rad, m, segs=72):
    """Czysty półokrąg 180° (R=rad) wychodzący wprost ze ściany E (x_wall) z 100% płaskim frontem."""
    pts = []
    for i in range(segs + 1):
        a = math.pi * 0.5 + math.pi * i / segs  # pi/2 (góra na x_wall) .. 3*pi/2 (dół na x_wall) przez lewy łuk!
        pts.append((x_wall + rad * math.cos(a), zc + rad * math.sin(a)))
    bm = bmesh.new()
    front = [bm.verts.new((px * MM, y1 * MM, pz * MM)) for px, pz in pts]
    back = [bm.verts.new((px * MM, y0 * MM, pz * MM)) for px, pz in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([front[i], back[i], back[j], front[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def czysty_polokrag_halo(name, x_wall, y0, y1, zc, rad_o, grub, m, segs=72):
    """Półokrągły dyfuzor HALO LED schowany za bezramowym lustrem 180°."""
    rad_i = rad_o - grub
    po, pi = [], []
    for i in range(segs + 1):
        a = math.pi * 0.5 + math.pi * i / segs
        po.append((x_wall - 12 + rad_o * math.cos(a), zc + rad_o * math.sin(a)))
        pi.append((x_wall - 12 + rad_i * math.cos(a), zc + rad_i * math.sin(a)))
    bm = bmesh.new()
    fo = [bm.verts.new((px * MM, y1 * MM, pz * MM)) for px, pz in po]
    bo = [bm.verts.new((px * MM, y0 * MM, pz * MM)) for px, pz in po]
    fi = [bm.verts.new((px * MM, y1 * MM, pz * MM)) for px, pz in pi]
    bi = [bm.verts.new((px * MM, y0 * MM, pz * MM)) for px, pz in pi]
    n = len(po)
    for i in range(n - 1):
        j = i + 1
        bm.faces.new([fo[i], bo[i], bo[j], fo[j]])
        bm.faces.new([bi[i], fi[i], fi[j], bi[j]])
        bm.faces.new([fo[i], fo[j], fi[j], fi[i]])
        bm.faces.new([bo[j], bo[i], bi[i], bi[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = False
    return o


def rolka_papieru(name, xc, yc, zc, r_out, r_in, wys, m_pap, m_tekt, os_="z", listek=False):
    me = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    n_s = 32
    v_o0, v_o1, v_i0, v_i1 = [], [], [], []
    for i in range(n_s):
        a = 2.0 * math.pi * i / n_s
        ca, sa = math.cos(a), math.sin(a)
        if os_ == "z":
            v_o0.append(bm.verts.new(((xc + r_out * ca) * MM, (yc + r_out * sa) * MM, (zc - wys / 2) * MM)))
            v_o1.append(bm.verts.new(((xc + r_out * ca) * MM, (yc + r_out * sa) * MM, (zc + wys / 2) * MM)))
            v_i0.append(bm.verts.new(((xc + r_in * ca) * MM, (yc + r_in * sa) * MM, (zc - wys / 2) * MM)))
            v_i1.append(bm.verts.new(((xc + r_in * ca) * MM, (yc + r_in * sa) * MM, (zc + wys / 2) * MM)))
        else:
            v_o0.append(bm.verts.new(((xc + r_out * ca) * MM, (yc - wys / 2) * MM, (zc + r_out * sa) * MM)))
            v_o1.append(bm.verts.new(((xc + r_out * ca) * MM, (yc + wys / 2) * MM, (zc + r_out * sa) * MM)))
            v_i0.append(bm.verts.new(((xc + r_in * ca) * MM, (yc - wys / 2) * MM, (zc + r_in * sa) * MM)))
            v_i1.append(bm.verts.new(((xc + r_in * ca) * MM, (yc + wys / 2) * MM, (zc + r_in * sa) * MM)))
    for i in range(n_s):
        j = (i + 1) % n_s
        bm.faces.new([v_o0[i], v_o0[j], v_o1[j], v_o1[i]])
        bm.faces.new([v_i0[j], v_i0[i], v_i1[i], v_i1[j]])
        bm.faces.new([v_i0[i], v_o0[i], v_o0[j], v_i0[j]])
        bm.faces.new([v_o1[i], v_i1[i], v_i1[j], v_o1[j]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m_pap)
    _wygladz(o)
    if os_ == "z":
        walec(name + "_tuleja", (xc, yc), r_in - 1, zc - wys / 2 + 1, zc + wys / 2 - 1, m_tekt, os_="z", seg=20)
    if listek and os_ == "y":
        box(name + "_listek", (xc + r_out - 0.5, yc - wys / 2 + 1, zc - 90, xc + r_out + 1.0, yc + wys / 2 - 1, zc - 2), m_pap, bevel=0)
    return o


# ====================================================================== 3. Powłoka pomieszczenia i ściany 1.08
def powloka(M_):
    hp = D.H_PLYTKI  # 1200 mm — jednolita linia płytek na wszystkich ścianach równo z zabudową Geberitu!
    # Cieniutki uskok 5 mm między płytką (0..1200) a gładką matową malowaną ścianą (+1200..+2660) + estetyczna listwa 2 mm
    box("Posadzka", (D.XW - 20, D.YS - 20, -30, D.XE + 20, D.YN + 20, 0), M_["gres_pod"], bevel=0)
    box("Sufit_GK", (D.XW - 40, D.YS - 40, D.H, D.XE + 40, D.YN + 40, D.H + 140), M_["sufit"], bevel=0)
    box("Sciana_W_mur", (D.XW - 135, D.YS - 120, 0, D.XW_G, D.YN + 120, D.H), M_["farba_sc"], bevel=0)

    # Ściana E (SW18): 0..1200 piaskowy gres 120×60 + powyżej +1200 ciepła, aksamitna malowana ściana!
    box("Sciana_E_gres", (D.XE_G, D.YS - 120, 0, D.XE + 180, D.YN + 120, hp), M_["gres_ew"], bevel=1.2)
    box("Sciana_E_farba", (D.XE_G + 6, D.YS - 120, hp, D.XE + 180, D.YN + 120, D.H), M_["farba_sc"], bevel=0.0)
    box("Listwa_E_120", (D.XE_G - 0.5, D.YS_G, hp - 1, D.XE_G + 7, D.YN_G, hp + 2), M_["armatura"], bevel=0.4)

    # Ściana N z drzwiami D-WC (kaszmir + klamka stal szczotkowana): gres 0..1200, wyżej ciepła matowa farba!
    dr = D.DRZWI
    box("Sciana_N_W_gres", (D.XW, D.YN_G, 0, dr["x0"], D.YN + 140, hp), M_["gres_ns"], bevel=1.0)
    box("Sciana_N_W_farba", (D.XW, D.YN_G + 6, hp, dr["x0"], D.YN + 140, D.H), M_["farba_sc"], bevel=0.0)
    box("Listwa_NW_120", (D.ZAB_WC["x_lico"], D.YN_G - 0.5, hp - 1, dr["x0"], D.YN_G + 7, hp + 2), M_["armatura"], bevel=0.4)
    box("Sciana_N_E_gres", (dr["x1"], D.YN_G, 0, D.XE, D.YN + 140, hp), M_["gres_ns"], bevel=1.0)
    box("Sciana_N_E_farba", (dr["x1"], D.YN_G + 6, hp, D.XE, D.YN + 140, D.H), M_["farba_sc"], bevel=0.0)
    box("Sciana_N_nad", (dr["x0"], D.YN_G + 6, dr["z1"], dr["x1"], D.YN + 140, D.H), M_["farba_sc"], bevel=0.0)
    box("Drzwi_osc_W", (dr["x0"] - 48, D.YN_G - 14, 0, dr["x0"] + 42, D.YN + 135, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_E", (dr["x1"] - 42, D.YN_G - 14, 0, dr["x1"] + 48, D.YN + 135, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_G", (dr["x0"] - 48, D.YN_G - 14, dr["z1"] - 42, dr["x1"] + 48, D.YN + 135, dr["z1"] + 54), M_["drzwi"], bevel=2.0)
    box("Drzwi_skrz", (dr["x0"] + 44, D.YN + 22, 8, dr["x1"] - 44, D.YN + 66, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    kx = dr["x0"] + 100
    walec("Drzwi_roz", (kx, 1020), 25, D.YN + 14, D.YN + 23, M_["armatura"], os_="y")
    walec("Drzwi_trz", (kx, 1020), 8.5, D.YN - 26, D.YN + 16, M_["armatura"], os_="y")
    box("Drzwi_klamka", (kx - 10, D.YN - 34, 1012, kx + 115, D.YN - 18, 1028), M_["armatura"], bevel=3.0)
    walec("Drzwi_wc_roz", (kx, 940), 21, D.YN + 14, D.YN + 23, M_["armatura"], os_="y")
    box("Drzwi_wc_pokr", (kx - 6, D.YN - 4, 924, kx + 6, D.YN + 16, 956), M_["armatura"], bevel=2.0)

    # Ściana S (SW19b): 0..1200 piaskowy gres 120×60 (chroni konsolę, baterię nablatową i ręcznik AK3!)
    # +1200..+2660 ciepła aksamitna matowa ściana (idealne, czyste tło dla okrągłego ściętego lustra z HALO LED!).
    box("Sciana_S_gres", (D.XW, D.YS - 120, 0, D.XE, D.YS_G, hp), M_["gres_ns"], bevel=1.2)
    box("Sciana_S_farba", (D.XW, D.YS - 120, hp, D.XE, D.YS_G - 6, D.H), M_["farba_sc"], bevel=0.0)
    box("Listwa_S_120", (D.ZAB_WC["x_lico"], D.YS_G - 7, hp - 1, D.XE_G, D.YS_G + 0.5, hp + 2), M_["armatura"], bevel=0.4)


# ====================================================================== 4. Monolityczna zabudowa Geberit — CZYSTY STYK 4 mm BEZ LED-a!
def zabudowa_wc(M_, otwarta=False):
    z = D.ZAB_WC
    xl = z["x_lico"]  # 11905
    hp = D.H_PLYTKI   # 1200 mm

    # Ścianka boczna W od S do -11194: gres 0..1200 (równo z Geberitem!), wyżej ciepła matowa farba!
    box("ZabW_bok_S_gres", (D.XW_G, z["y_bok_s0"], 0, xl, z["y_bok_s1"], hp), M_["gres_ew"], bevel=1.2)
    box("ZabW_bok_S_farba", (D.XW_G, z["y_bok_s0"], hp, xl - 6, z["y_bok_s1"], D.H), M_["farba_sc"], bevel=0.0)
    box("Listwa_WS_120", (xl - 7, z["y_bok_s0"], hp - 1, xl + 0.5, z["y_bok_s1"], hp + 2), M_["armatura"], bevel=0.4)
    # Dolna zabudowa Geberit (0..1200) w gładkim piaskowym gresie 120×60
    box("ZabW_Geberit_dol", (D.XW_G, z["y0"], 0, xl, z["y1"], z["z_stelaz"]), M_["gres_ew"], bevel=1.2)
    # Czysta, cienka 4 mm spoina cieniowa (+1200..+1204) — BEZ LED-a nad Geberitem!
    box("ZabW_spoina_cien", (D.XW_G, z["y0"], z["z_stelaz"], xl - 14, z["y1"], z["z_szafka0"]), M_["blenda_c"], bevel=0)

    # CZYSTY MONOLIT 3-frontowej szafki dębowej F2 tip-on DO SUFITU (+1204..+2645, 5 półek!)
    s0, s1 = z["z_szafka0"], z["z_szafka1"]
    box("ZabW_blenda_G", (D.XW_G, z["y0"] + 8, s1, xl - 24, z["y1"] - 8, D.H), M_["blenda_c"], bevel=0)
    box("ZabW_korp_plecy", (D.XW_G, z["y0"], s0, D.XW_G + 18, z["y1"], s1), M_["dab"], bevel=0)
    box("ZabW_korp_bokS", (D.XW_G, z["y0"], s0, xl - 20, z["y0"] + 18, s1), M_["dab"], bevel=0.5)
    box("ZabW_korp_bokN", (D.XW_G, z["y1"] - 18, s0, xl - 20, z["y1"], s1), M_["dab"], bevel=0.5)
    box("ZabW_korp_dol", (D.XW_G, z["y0"], s0, xl - 20, z["y1"], s0 + 18), M_["dab_poz"], bevel=0.0)
    box("ZabW_korp_gora", (D.XW_G, z["y0"], s1 - 18, xl - 20, z["y1"], s1), M_["dab_poz"], bevel=0.0)
    w_tot = z["y1"] - z["y0"]
    y_p1 = z["y0"] + w_tot / 3.0
    y_p2 = z["y0"] + 2.0 * w_tot / 3.0
    box("ZabW_przeg_1", (D.XW_G + 18, y_p1 - 9, s0 + 18, xl - 24, y_p1 + 9, s1 - 18), M_["dab"], bevel=0.0)
    box("ZabW_przeg_2", (D.XW_G + 18, y_p2 - 9, s0 + 18, xl - 24, y_p2 + 9, s1 - 18), M_["dab"], bevel=0.0)
    for i, pz in enumerate(z["polki_z"][1:]):
        for j, (ya, yb) in enumerate([(z["y0"] + 18, y_p1 - 9), (y_p1 + 9, y_p2 - 9), (y_p2 + 9, z["y1"] - 18)]):
            box(f"ZabW_polka_{i}_{j}", (D.XW_G + 18, ya, pz - 18, xl - 24, yb, pz), M_["dab_poz"], bevel=0.0)

    # Realistyczne wnętrze 5-półkowej szafki (widoczne w kadrze otwartym 04!)
    p0, p1, p2, p3, p4 = z["polki_z"]
    # Półka p0 (+1244 — idealnie w zasięgu ręki!) i p1 (+1550): środki czystości po lewej + 24 rolki papieru po środku/prawej!
    for j, (by, br, bh, bm_) in enumerate([
        (z["y0"] + 80, 34, 235, M_["chemia_1"]),
        (z["y0"] + 165, 36, 250, M_["chemia_2"]),
        (z["y0"] + 255, 32, 210, M_["chemia_3"]),
        (z["y0"] + 330, 28, 185, M_["bursztyn"]),
    ]):
        walec(f"Chemia_d_{j}", (D.XW_G + 108, by), br, p0, p0 + bh - 35, bm_, os_="z", seg=24)
        walec(f"Chemia_dk_{j}", (D.XW_G + 108, by), 13, p0 + bh - 36, p0 + bh, M_["armatura"], os_="z", seg=16)
    for row_z in (p0, p1):
        for ky in (y_p1 + 78, y_p1 + 190, y_p1 + 302, y_p2 + 78, y_p2 + 190, y_p2 + 302):
            for stack in range(2):
                rolka_papieru(
                    f"ZapasPap_{row_z}_{int(ky)}_{stack}",
                    D.XW_G + 106, ky, row_z + 52 + stack * 102,
                    48, 20, 98, M_["papier"], M_["tektura"], os_="z",
                )
    for j, (by, br, bh, bm_) in enumerate([
        (z["y0"] + 90, 34, 210, M_["bursztyn"]),
        (z["y0"] + 185, 34, 195, M_["chemia_1"]),
        (z["y0"] + 285, 30, 175, M_["chemia_2"]),
    ]):
        walec(f"Chemia_g_{j}", (D.XW_G + 108, by), br, p1, p1 + bh - 30, bm_, os_="z", seg=24)
        walec(f"Chemia_gk_{j}", (D.XW_G + 108, by), 12, p1 + bh - 31, p1 + bh, M_["armatura"], os_="z", seg=16)
    # Półka p2 (+1855) i p3 (+2160): eleganckie stosy lnianych ręczników gościnnych!
    for k, (cy, cm) in enumerate([(z["y0"] + 190, M_["recz_k"]), (y_p1 + 190, M_["recz_b"]), (y_p2 + 190, M_["recz_s"])]):
        for st in range(3):
            box(f"StosRecz_{k}_{st}", (D.XW_G + 36, cy - 135, p2 + st * 44, xl - 34, cy + 135, p2 + (st + 1) * 44 - 3), cm, bevel=8.0, seg=3)

    # 3 równiutkie bezuchwytowe fronty dębowe F2 tip-on (czysty monolit jak w 1.05!)
    f_bounds = [(z["y0"], y_p1 - 1.5), (y_p1 + 1.5, y_p2 - 1.5), (y_p2 + 1.5, z["y1"])]
    for idx, (fy0, fy1) in enumerate(f_bounds):
        o = box(f"ZabW_front_{idx}", (xl - 19, fy0, s0, xl, fy1, s1 - 1), M_["dab"], bevel=1.2)
        if otwarta and idx in (0, 1):
            pivot_y = fy0 if idx == 0 else fy1
            ang = math.radians(-78 if idx == 0 else 78)
            pivot = Vector(((xl - 10) * MM, pivot_y * MM, ((s0 + s1) * 0.5) * MM))
            o.location = pivot + (Matrix.Rotation(ang, 3, 'Z') @ (o.location - pivot))
            o.rotation_euler = (0, 0, ang)


# ====================================================================== 5. Strefa WC: gładka Geberit Acanto + akcesoria 1.05 PVD
def strefa_wc(M_):
    wc = D.WC
    xl = D.ZAB_WC["x_lico"]
    yc = wc["y_os"]

    def _gladka_misa(nm, z_levels, x_back, mat, sub=2):
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        n_arc = 36
        rings = []
        for z_mm, x_f, ry in z_levels:
            x_cyl = x_f - ry
            pts2d = [(x_back, yc + ry), (x_cyl, yc + ry)]
            for i in range(1, n_arc):
                a = math.pi / 2.0 - math.pi * i / n_arc
                pts2d.append((x_cyl + ry * math.cos(a), yc + ry * math.sin(a)))
            pts2d.append((x_cyl, yc - ry))
            pts2d.append((x_back, yc - ry))
            rings.append([bm.verts.new((px * MM, py * MM, z_mm * MM)) for px, py in pts2d])
        n = len(rings[0])
        for ir in range(len(rings) - 1):
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new([rings[ir][i], rings[ir][j], rings[ir + 1][j], rings[ir + 1][i]])
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(mat)
        sd = o.modifiers.new("Smooth", "SUBSURF")
        sd.levels = sd.render_levels = sub
        _wygladz(o)
        return o

    _gladka_misa("WC_Acanto_misa", [
        (135, xl + 370, 125), (165, xl + 455, 152), (235, xl + 515, 173),
        (345, xl + 530, 180), (395, xl + 530, 180), (402, xl + 524, 175),
    ], xl - 4, M_["ceramika"], sub=2)
    _gladka_misa("WC_Acanto_deska", [
        (403, xl + 524, 175), (409, xl + 528, 178), (416, xl + 524, 175),
    ], xl + 36, M_["ceramika"], sub=2)
    _gladka_misa("WC_Acanto_pokrywa", [
        (418, xl + 522, 174), (425, xl + 526, 176), (432, xl + 520, 172),
    ], xl + 40, M_["ceramika"], sub=2)

    # Przycisk Geberit Sigma 30 — STAL SZCZOTKOWANA PVD (identyczny z 1.05!)
    pz = D.ZAB_WC["przycisk_z"]
    box("Geberit_plytka", (xl - 2, yc - 123, pz - 82, xl + 11, yc + 123, pz + 82), M_["armatura"], bevel=2.5)
    box("Geberit_przyc1", (xl + 9, yc - 92, pz - 42, xl + 15, yc - 8, pz + 42), M_["stal_c"], bevel=2.0)
    box("Geberit_przyc2", (xl + 9, yc + 10, pz - 42, xl + 15, yc + 76, pz + 42), M_["stal_c"], bevel=2.0)

    # AK1: Ścienny uchwyt papieru z półeczką na tel. (1:1 jak w 1.05 — 57 cm od konsoli, ZERO kolizji!)
    pa = D.AKCESORIA[0]
    py, zp, zt = pa["y"], pa["z_papier"], pa["z_polka"]
    pw, pd = pa["szer"] / 2.0, pa["gleb"]
    box("Papier_plyta", (xl - 2, py - pw, zt - 38, xl + 5, py + pw, zt + 6), M_["armatura"], bevel=1.5)
    box("Papier_polka", (xl + 4, py - pw, zt - 4, xl + pd, py + pw, zt + 2), M_["armatura"], bevel=1.5)
    box("Papier_rant", (xl + pd - 5, py - pw, zt + 1, xl + pd, py + pw, zt + 7), M_["armatura"], bevel=1.0)
    box("Papier_mata", (xl + 12, py - pw + 10, zt + 1.5, xl + pd - 10, py + pw - 10, zt + 3.2), M_["stal_c"], bevel=0.5)
    box("Papier_ramie", (xl + 40, py - pw + 6, zp - 10, xl + 56, py - pw + 16, zt - 3), M_["armatura"], bevel=1.5)
    box("Papier_trzpien", (xl + 42, py - pw + 8, zp - 4, xl + 54, py + pw - 16, zp + 4), M_["armatura"], bevel=1.5)
    box("Papier_stoper", (xl + 41, py + pw - 20, zp - 4, xl + 55, py + pw - 14, zp + 16), M_["armatura"], bevel=1.2)
    rolka_papieru("Papier_rolka_AK1", xl + 48, py, zp - 18, 48, 20, 98, M_["papier"], M_["tektura"], os_="y", listek=True)

    # AK2: Podwieszana ścienna szczotka WC ze stali szczotkowanej (1:1 jak w 1.05, czysta posadzka!)
    sz = D.AKCESORIA[1]
    szy = sz["y"]
    walec("Szczotka_roz", (szy, sz["z0"] + 130), 22, xl - 2, xl + 10, M_["armatura"], os_="x", seg=24)
    box("Szczotka_uchw", (xl + 8, szy - 10, sz["z0"] + 124, xl + 72, szy + 10, sz["z0"] + 136), M_["armatura"], bevel=1.5)
    walec("Szczotka_poj", (xl + 68, szy), 44, sz["z0"], sz["z0"] + 175, M_["armatura"], os_="z", seg=32)
    walec("Szczotka_pokr", (xl + 68, szy), 45, sz["z0"] + 174, sz["z0"] + 186, M_["armatura"], os_="z", seg=32)
    walec("Szczotka_trzon", (xl + 68, szy), 7, sz["z0"] + 184, sz["z1"], M_["armatura"], os_="z", seg=18)


# ====================================================================== 6. Rzeźbiarska konsola 96 cm + bateria podtynkowa + czysty półokrąg lustra
def zabudowa_umywalkowa(M_):
    u = D.UMYWALKA
    z_top_korp = u["z_szafka1"]  # 785
    # Smukła podwieszana bryła dębowa F2 (96×44×34,5 cm, 1 czysty gładki front bez podziałów!)
    # Korpus obniżony poniżej dna misy Corian (zd=725 mm) -> ZERO przenikania drewna w głąb białej misy!
    box("Umyw_blenda_E", (u["szafka_x1"] + 2, u["y0"], u["z_szafka0"], u["x1"], u["y1"] - 4, z_top_korp), M_["dab"], bevel=1.0)
    box("Umyw_korpus", (u["szafka_x0"], u["y0"], u["z_szafka0"], u["szafka_x1"], u["y1"] - 20, z_top_korp - 90), M_["dab"], bevel=1.0)
    box("Umyw_bok_L", (u["szafka_x0"], u["y0"], z_top_korp - 90, u["szafka_x0"] + 20, u["y1"] - 20, z_top_korp), M_["dab"], bevel=1.0)
    box("Umyw_bok_P", (u["szafka_x1"] - 20, u["y0"], z_top_korp - 90, u["szafka_x1"], u["y1"] - 20, z_top_korp), M_["dab"], bevel=1.0)
    # 1 czysty, gładki bezuchwytowy front szuflady (podchwyt od góry pod monoblokiem Corian!)
    box("Szufl_front", (u["szafka_x0"] + 2, u["y1"] - 20, u["z_szafka0"] + 2, u["szafka_x1"] - 2, u["y1"], z_top_korp - 3), M_["dab"], bevel=1.8)
    box("Szufl_podchw", (u["szafka_x0"] + 24, u["y1"] - 18, z_top_korp - 12, u["szafka_x1"] - 24, u["y1"] - 2, z_top_korp - 2), M_["stal_c"], bevel=0.5)
    # LED nocny WC2a pod całą lewitującą konsolą 96 cm (+440 mm)!
    box("LED_WC2a_profil", (u["szafka_x0"] + 24, u["y1"] - 82, u["z_szafka0"] - 8, u["szafka_x1"] - 24, u["y1"] - 64, u["z_szafka0"]), M_["led_noc"], bevel=0)

    # Monoblok CORIAN GLACIER WHITE 96×44×6,5 cm (+785..+850) ze zintegrowaną bezspoinowo misą + tylna półka 96 mm pod baterię nablatową!
    mw, md, mh = u["misa_w"], u["misa_d"], u["misa_h"]
    y_m0 = u["y0"] + 96           # 96 mm tylna półka na stojącą baterię nablatową (100% spójnie z 1.05!)
    y_m1 = y_m0 + md
    z_top = u["z_blat1"]          # 850
    z_bot = u["z_blat0"]          # 785
    ax = u["x_os"]                # 13010
    mx0, mx1 = ax - mw / 2.0, ax + mw / 2.0

    box("Corian_pas_tyl", (u["x0"], u["y0"], z_bot, u["x1"], y_m0, z_top), M_["corian"], bevel=2.0)
    box("Corian_pas_przod", (u["x0"], y_m1, z_bot, u["x1"], u["y1"], z_top), M_["corian"], bevel=2.0)
    box("Corian_deck_L", (u["x0"], y_m0, z_bot, mx0, y_m1, z_top), M_["corian"], bevel=1.5)
    box("Corian_deck_P", (mx1, y_m0, z_bot, u["x1"], y_m1, z_top), M_["corian"], bevel=1.5)
    zd = z_top - mh
    box("Misa_dno", (mx0 - 12, y_m0 - 12, zd - 14, mx1 + 12, y_m1 + 12, zd), M_["corian"], bevel=2.0)
    box("Misa_L", (mx0 - 14, y_m0, zd, mx0 + 4, y_m1, z_top - 4), M_["corian"], bevel=3.0)
    box("Misa_P", (mx1 - 4, y_m0, zd, mx1 + 14, y_m1, z_top - 4), M_["corian"], bevel=3.0)
    box("Misa_T", (mx0, y_m0 - 14, zd, mx1, y_m0 + 4, z_top - 4), M_["corian"], bevel=3.0)
    box("Misa_F", (mx0, y_m1 - 4, zd, mx1, y_m1 + 14, z_top - 4), M_["corian"], bevel=3.0)
    walec("Misa_korek", (ax, (y_m0 + y_m1) / 2.0), 23, zd - 1, zd + 3, M_["armatura"], os_="z", seg=32)

    # STOJĄCA BATERIA NABLATOWA HANSGROHE FINORIS / REBRIS S (stal szczotkowana PVD — jak w 1.05, 100% czysta ściana!)
    by_b = u["bateria_y"]         # YS_G + 52 (-11582 mm)
    walec("Bat_podstawa", (ax, by_b), 24, z_top - 1, z_top + 6, M_["armatura"], os_="z", seg=36)
    walec("Bat_korpus", (ax, by_b), 19, z_top + 4, z_top + 158, M_["armatura"], os_="z", seg=36)
    walec("Bat_glowica", (ax, by_b), 18.5, z_top + 156, z_top + 170, M_["stal_c"], os_="z", seg=36)
    # Smukła pozioma wylewka z lekko wyprofilowanym perlatorem skierowanym w misę
    box("Bat_wylewka", (ax - 9, by_b + 8, z_top + 114, ax + 9, by_b + 148, z_top + 128), M_["armatura"], bevel=4.5, seg=3)
    walec("Bat_perlator", (ax, by_b + 136), 8.5, z_top + 105, z_top + 116, M_["armatura"], os_="z", seg=24)
    # Minimalistyczna dźwignia na górze korpusu
    box("Bat_dzwignia", (ax - 10, by_b - 12, z_top + 168, ax + 10, by_b + 64, z_top + 175), M_["armatura"], bevel=2.5, seg=2)

    # DESIGNERSKIE BEZRAMOWE LUSTRO OKRĄGŁE ŚCIĘTE (Ø 112 cm, R=56 cm, ścięte NIE przez środek!)
    # Prosta ścięta krawędź (40 cm od środka = 71,4% R) przylega idealnie do narożnika ściany E (x=XE_G+6 na malowanej ścianie)!
    ls = D.LUSTRO
    xc, zc, rad = ls["xc"], ls["zc"], ls["r"]
    x_wall_e = D.XE_G + 6   # lico malowanej ściany E (+1200..+2660) — prosta krawędź lustra przylega dokładnie do narożnika!
    y_wall_s = D.YS_G - 6   # lico malowanej ściany S (+1200..+2660)
    d_m = ls["dystans"]     # 22 mm dystansu od malowanej ściany S
    t_m = 6                 # 6 mm kryształowe bezramowe szkło

    def _clipped_circle_pts(xc_, zc_, r_, x_cut, segs=96):
        """Okrąg ścięty pionową prostą krawędzią x=x_cut (x_cut > xc_ -> ucięta prawa część przy narożniku E)."""
        cos_a = max(-1.0, min(1.0, (x_cut - xc_) / r_))
        a_cut = math.acos(cos_a)  # np. ~44° -> pełny łuk od +a_cut do 2*pi - a_cut (~272°!)
        pts = []
        for i in range(segs + 1):
            a = a_cut + (2.0 * math.pi - 2.0 * a_cut) * i / segs
            pts.append((xc_ + r_ * math.cos(a), zc_ + r_ * math.sin(a)))
        return pts

    def _plyta_sciete_kolo(nm, xc_, zc_, r_, x_cut, y_b, y_f, mat):
        pts = _clipped_circle_pts(xc_, zc_, r_, x_cut)
        bm = bmesh.new()
        vb = [bm.verts.new((px * MM, y_b * MM, pz * MM)) for px, pz in pts]
        vf = [bm.verts.new((px * MM, y_f * MM, pz * MM)) for px, pz in pts]
        bm.faces.new(vf)
        bm.faces.new(list(reversed(vb)))
        n = len(pts)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([vf[i], vb[i], vb[j], vf[j]])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(nm)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(mat)
        for p in o.data.polygons:
            p.use_smooth = False
        return o

    y_b = y_wall_s + d_m
    # Bezramowa kryształowa tafla ściętego okręgu (100% płaskie odbicie, prosta krawędź dokładnie przy narożniku E!)
    _plyta_sciete_kolo("WC3_Tafla_ScieteKolo", xc, zc, rad, x_wall_e, y_b, y_b + t_m, M_["lustro"])
    # Cofnięty o 20 mm obwodowy dyfuzor HALO LED 3000K + cofnięty o 42 mm dystans montażowy
    _plyta_sciete_kolo("WC3_Halo_LED", xc, zc, rad - 20, x_wall_e - 8, y_wall_s + 5, y_b - 2, M_["led_halo"])
    _plyta_sciete_kolo("WC3_Dystans", xc, zc, rad - 44, x_wall_e - 18, y_wall_s, y_b - 1, M_["blenda_c"])

    # Minimalistyczna dekoracja na lewej krawędzi monobloku Corian (spójna z 1.05 — bez kaktusów i bibelotów!)
    tx = 12610
    box("Blat_taca", (tx - 95, u["y0"] + 75, z_top, tx + 95, u["y0"] + 195, z_top + 14), M_["kamien_d"], bevel=3.0)
    walec("Blat_mydlo", (tx - 38, u["y0"] + 135), 32, z_top + 14, z_top + 155, M_["bursztyn"], os_="z", seg=28)
    walec("Blat_mydlo_p", (tx - 38, u["y0"] + 135), 9, z_top + 154, z_top + 185, M_["armatura"], os_="z", seg=16)
    walec("Blat_swieca", (tx + 42, u["y0"] + 135), 30, z_top + 14, z_top + 102, M_["kamien_d"], os_="z", seg=28)


# ====================================================================== 7. Poziomy reling AK3 (w 57 cm strefie między WC a umywalką!), osprzęt i sufit
def akcesoria_i_osprzet(M_, pora):
    # AK3: Elegancki poziomy reling 30 cm ze stali szczotkowanej PVD na gładkim gresie ściany S (h=+92 cm, obok umywalki!)
    ak3 = D.AKCESORIA[2]
    y_s = D.YS_G - 1
    y_bar = D.YS_G + 62
    for tag, rx in (("L", ak3["x0"]), ("P", ak3["x1"])):
        walec(f"Reling_roz_{tag}", (rx, ak3["z"]), 19, y_s, y_s + 9, M_["armatura"], os_="y", seg=28)
        walec(f"Reling_wsp_{tag}", (rx, ak3["z"]), 7, y_s + 7, y_bar, M_["armatura"], os_="y", seg=20)
    walec("Reling_drazek", (y_bar, ak3["z"]), 8.5, ak3["x0"] - 10, ak3["x1"] + 10, M_["armatura"], os_="x", seg=28)
    recznik_na_relingu("AK3_recznik", ak3["x0"] + 38, ak3["x1"] - 38, y_bar, ak3["z"], 335, 315, M_["recz_k"])

    # GN13: dyskretne gniazdo serwisowe IP44 (Simon 55 Line kaszmir) NISKO na h=+30 cm (czysta ściana nad relingiem!)
    box("GN13_ramka", (12205 - 42, D.YS_G - 1, 300 - 42, 12205 + 42, D.YS_G + 8, 300 + 42), M_["osprzet"], bevel=1.5)
    box("GN13_klapka", (12205 - 26, D.YS_G + 7, 300 - 26, 12205 + 26, D.YS_G + 12, 300 + 26), M_["osprzet"], bevel=1.0)

    # Ściana N: GN91 (+30), KL9 i TS07 w jednej ramce (+110)
    box("GN91_ramka", (12050 - 42, D.YN_G - 8, 300 - 42, 12050 + 42, D.YN_G + 1, 300 + 42), M_["osprzet"], bevel=1.5)
    box("GN91_klapka", (12050 - 26, D.YN_G - 11, 300 - 26, 12050 + 26, D.YN_G - 7, 300 + 26), M_["osprzet"], bevel=1.0)
    box("KL9_ramka", (12320 - 42, D.YN_G - 8, 1100 - 42, 12320 + 42, D.YN_G + 1, 1100 + 42), M_["osprzet"], bevel=1.5)
    for dx in (-18, 18):
        box(f"KL9_kl_{dx}", (12320 + dx - 14, D.YN_G - 12, 1100 - 26, 12320 + dx + 14, D.YN_G - 7, 1100 + 26), M_["osprzet"], bevel=1.0)
    box("TS07_ramka", (12249 - 35, D.YN_G - 8, 1100 - 42, 12249 + 42, D.YN_G + 1, 1100 + 42), M_["osprzet"], bevel=1.5)      # P-281: w ramce z KL9
    for dz in (-10, 0, 10):
        box(f"TS07_szczelina_{dz}", (12249 - 14, D.YN_G - 8.6, 1100 + dz - 1.2, 12249 + 14, D.YN_G - 7.6, 1100 + dz + 1.2), M_["oczko_off"])

    # Sufit GK (+2660 mm): lampa wpuszczana WC1, anemostat W-1.08, czujnik MW4
    oprawa_on = pora in ("dzien", "wieczor")
    walec("WC1_ramka", (13010, -11050), 41, D.H - 3, D.H + 2, M_["oprawa_ob"], os_="z", seg=32)
    walec("WC1_socz", (13010, -11050), 25, D.H - 5, D.H - 1, M_["oczko_on"] if oprawa_on else M_["oczko_off"], os_="z", seg=28)
    walec("W108_anemostat", (12600, -10700), 72, D.H - 10, D.H, M_["oprawa_ob"], os_="z", seg=36)
    walec("MW4_czujnik", (12200, -10420), 26, D.H - 6, D.H, M_["oprawa_ob"], os_="z", seg=28)


# ====================================================================== 8. Światło architektoniczne (rzeźbiący światłocień!)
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

    def area(nm, loc, tgt, sx, sy, e, kol=temp(2700), vis_glossy=False):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = e
        ld.shape = "RECTANGLE"
        ld.size = sx * MM
        ld.size_y = sy * MM
        ld.color = kol
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()
        o.visible_camera = False
        o.visible_glossy = vis_glossy

    def spot(nm, loc, tgt, e, kat=65, kol=temp(3000)):
        ld = bpy.data.lights.new(nm, "SPOT")
        ld.energy = e
        ld.spot_size = math.radians(kat)
        ld.spot_blend = 0.65
        ld.color = kol
        ld.shadow_soft_size = 0.04
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()

    u = D.UMYWALKA
    ls = D.LUSTRO
    xc, zc, rad = ls["xc"], ls["zc"], ls["r"]
    x_wall_e = D.XE_G + 6
    y_wall_s = D.YS_G - 6

    def halo_sciete_kolo(en, kol):
        """100% JEDWABIŚCIE GŁADKIE obwodowe HALO LED za ściętym okręgiem Ø 112 cm (22 gęste segmenty co ~12°!)."""
        r_l = rad - 68.0
        a_cut = math.acos(max(-1.0, min(1.0, (x_wall_e - 28.0 - xc) / r_l)))
        a_start = a_cut + 0.06
        a_end = 2.0 * math.pi - a_cut - 0.06
        n_seg = 22
        for i in range(n_seg):
            a = a_start + (a_end - a_start) * (i + 0.5) / n_seg
            hx = xc + r_l * math.cos(a)
            hz = zc + r_l * math.sin(a)
            area(f"Sw_Halo_C_{i}", (hx, y_wall_s + 12, hz), (hx + 55 * math.cos(a), y_wall_s - 240, hz + 55 * math.sin(a)), 50, 110, en * 0.125, kol=kol)

    if pora == "dzien":
        spot("Sw_WC1", (13010, -11050, D.H - 14), (13010, -11350, 850), 58.0, kat=68, kol=temp(3000))
        area("Sw_Fill_Sufit", (12560, -10600, D.H - 25), (12380, -10850, 900), 900, 900, 28.0, kol=temp(3800))
        halo_sciete_kolo(13.0, temp(3000))
        area("Sw_WC2a_Pod", ((u["szafka_x0"] + u["szafka_x1"]) * 0.5, u["y1"] - 72, u["z_szafka0"] - 14), ((u["szafka_x0"] + u["szafka_x1"]) * 0.5, u["y1"] - 72, 0), 880, 26, 13.0, kol=temp(2700))
        return

    if pora == "wieczor":
        spot("Sw_WC1", (13010, -11050, D.H - 14), (13010, -11350, 850), 26.0, kat=62, kol=temp(3000))
        area("Sw_Fill_Wieczor", (12560, -10600, D.H - 25), (12560, -11200, 1100), 850, 850, 10.0, kol=temp(3000))
        halo_sciete_kolo(24.0, temp(3000))
        area("Sw_WC2a_Pod", ((u["szafka_x0"] + u["szafka_x1"]) * 0.5, u["y1"] - 72, u["z_szafka0"] - 14), ((u["szafka_x0"] + u["szafka_x1"]) * 0.5, u["y1"] - 72, 0), 880, 26, 22.0, kol=temp(2700))
        return

    if pora == "noc":
        area("Sw_WC2a_Noc", ((u["szafka_x0"] + u["szafka_x1"]) * 0.5, u["y1"] - 72, u["z_szafka0"] - 14), ((u["szafka_x0"] + u["szafka_x1"]) * 0.5, u["y1"] - 72, 0), 880, 26, 18.0, kol=temp(2600))
        halo_sciete_kolo(12.0, temp(2700))


# ====================================================================== 9. Kadry (pionowe linie przez shift_y!) i rendering
EV = {"dzien": -0.15, "wieczor": -0.05, "noc": -0.40}
BALANS = {"dzien": (3650, -18), "wieczor": (3350, -28), "noc": (3200, -32)}

KADRY = {
    "01_WC_Widok_Ogolny_Dzien": (
        (13350, -10110, 1380), (12320, -11220, 1150), 16, "dzien", False, 0.0,
    ),
    "02_WC_Umywalka_Lustro_Wieczor": (
        (12700, -10110, 1340), (12700, -11630, 1280), 16.5, "wieczor", False, 0.0,
    ),
    "03_WC_Zabudowa_Geberit_Dzien": (
        (13350, -10850, 1360), (11860, -10560, 1240), 17, "dzien", False, 0.0,
    ),
    "04_WC_Szafka_Otwarta_Schowki": (
        (13340, -10660, 1620), (11840, -10640, 1740), 18, "dzien", True, 0.05,
    ),
    "05_WC_Scena_Nocna_LED": (
        (13350, -10110, 1340), (12350, -11220, 1120), 16, "noc", False, 0.0,
    ),
}


def scena(pora, otwarta=False):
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
    powloka(M_)
    zabudowa_wc(M_, otwarta=otwarta)
    strefa_wc(M_)
    zabudowa_umywalkowa(M_)
    akcesoria_i_osprzet(M_, pora)
    swiatla(pora)
    return sc


def render(nazwa, spp, szer):
    oko, cel, f, pora, otwarta, dev = KADRY[nazwa]
    sc = scena(pora, otwarta=otwarta)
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
    r.filepath = str(OUT_DIR / f"{nazwa}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK:", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 120
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
