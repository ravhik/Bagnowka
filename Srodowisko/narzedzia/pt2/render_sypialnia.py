# -*- coding: utf-8 -*-
"""Wizualizacje sypialni 1.07, przejścia i garderoby 1.06 — koncepcja 2026-12-18 (Blender 5.2, Cycles GPU).
Geometria wyłącznie z syp_dane.py (ta sama co rysunki cad_sypialnia.py). Uruchomienie:
  blender.exe -b --factory-startup -P render_sypialnia.py -- [kadr ...] [--s 128] [--w 1600]
Kadry: patrz KADRY. Wyniki: 02_Kondygnacje/01_Parter/1.07_Sypialnia_master/02_wnetrze i 1.06_Garderoba_rodzicow/02_wnetrze."""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import syp_dane as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT107 = ROOT / "02_Kondygnacje" / "01_Parter" / "1.07_Sypialnia_master" / "02_wnetrze"
OUT106 = ROOT / "02_Kondygnacje" / "01_Parter" / "1.06_Garderoba_rodzicow" / "02_wnetrze"

PAL = {  # sRGB z 01_Baza_Domu/standardy.yaml (paleta K1) + tkaniny inwestora
    "tynk": "ECE5DC", "sufit": "F4F1EC", "kaszmir": "BEB1A0", "dab": "C39C6E", "dab_jasny": "CFAE85", "podloga": "BC9A72", "cokol": "746A5E",
    "welur": "B8ADA0", "posciel": "F3EFE9", "len": "DCD3C6", "dywan": "DDD6CA", "zaslona": "D2C8BB", "czarny": "282A2E", "mosiadz": "B99968",
    "lustro": "E4E7E8", "akcent_syp": "98A196", "szklo_cz": "0B0C0E", "donica": "B68A6A", "liscie": "4E6B3A", "biel": "EFECE7", "tk1": "8E8A84", "tk2": "D9D2C7", "tk3": "5E6B74",
}


def lin(hx):
    c = [int(hx[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def mat(name, hx, rough=0.5, metal=0.0, coat=0.0, wood=False, em=0.0, em_hx=None, trans=0.0, sheen=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    col = lin(hx)
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = coat
    if sheen and "Sheen Weight" in b.inputs:
        b.inputs["Sheen Weight"].default_value = sheen
    if trans and "Transmission Weight" in b.inputs:
        b.inputs["Transmission Weight"].default_value = trans
    if em:
        b.inputs["Emission Color"].default_value = (*lin(em_hx or hx), 1)
        b.inputs["Emission Strength"].default_value = em
    if wood:                                                   # słoje pionowe (fornir) — szum rozciągnięty w osi Z
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (14.0, 14.0, 1.2)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 3.5
        nz.inputs["Detail"].default_value = 9.0
        nz.inputs["Distortion"].default_value = 1.2
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.elements[0].color = (col[0] * 0.78, col[1] * 0.74, col[2] * 0.70, 1)
        cr.color_ramp.elements[1].color = (min(1, col[0] * 1.10), min(1, col[1] * 1.08), min(1, col[2] * 1.05), 1)
        nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
        nt.links.new(cr.outputs["Color"], b.inputs["Base Color"])
    return m


def ekran():
    """Włączony ekran TV (kadr seansu): pejzaż o zmierzchu — gradient pionowy + chmury, emisja."""
    m = bpy.data.materials.new("EkranOn")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sx = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sx.inputs[0])          # Generated: 0…1 na bryle ekranu (Z = wysokość)
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 4.0
    nt.links.new(tc.outputs["Generated"], nz.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MULTIPLY_ADD"
    mx.inputs[1].default_value = 0.10
    nt.links.new(nz.outputs["Fac"], mx.inputs[0])
    nt.links.new(sx.outputs[2], mx.inputs[2])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    E = cr.color_ramp.elements
    E[0].position, E[0].color = 0.0, (0.02, 0.03, 0.02, 1)
    E[1].position, E[1].color = 1.0, (0.05, 0.12, 0.35, 1)
    for pos, col in ((0.30, (0.06, 0.08, 0.04, 1)), (0.42, (0.95, 0.42, 0.12, 1)), (0.55, (0.85, 0.55, 0.35, 1)), (0.75, (0.25, 0.35, 0.65, 1))):
        e = E.new(pos)
        e.color = col
    nt.links.new(mx.outputs[0], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.0
    b.inputs["Base Color"].default_value = (0.01, 0.01, 0.01, 1)
    b.inputs["Roughness"].default_value = 0.15
    return m


def materialy(noc):
    led = 9.0 if noc else 2.0
    return {
        "tynk": mat("Tynk", PAL["tynk"], 0.85), "sufit": mat("Sufit", PAL["sufit"], 0.9), "kaszmir": mat("KaszmirF4", PAL["kaszmir"], 0.55),
        "dab": mat("DabF2", PAL["dab"], 0.45, wood=True), "dab_jasny": mat("DabJasny", PAL["dab_jasny"], 0.5, wood=True),
        "podloga": mat("PanelP3", PAL["podloga"], 0.4, wood=True), "cokol": mat("Cokol", PAL["cokol"], 0.6), "welur": mat("WelurZoya", PAL["welur"], 0.85, sheen=0.6),
        "posciel": mat("Posciel", PAL["posciel"], 0.9, sheen=0.3), "len": mat("Narzuta", PAL["len"], 0.9, sheen=0.4), "dywan": mat("Dywan", PAL["dywan"], 0.95, sheen=0.5),
        "zaslona": mat("Zaslona", PAL["zaslona"], 0.9, sheen=0.4), "czarny": mat("CzarnyMat", PAL["czarny"], 0.35, metal=0.4), "mosiadz": mat("Mosiadz", PAL["mosiadz"], 0.3, metal=0.9),
        "lustro": mat("Lustro", PAL["lustro"], 0.02, metal=1.0), "szklo_cz": mat("EkranTV", PAL["szklo_cz"], 0.08, coat=1.0), "donica": mat("Donica", PAL["donica"], 0.6),
        "liscie": mat("Liscie", PAL["liscie"], 0.6), "biel": mat("Korpus", PAL["biel"], 0.5), "tk1": mat("Tk1", PAL["tk1"], 0.9), "tk2": mat("Tk2", PAL["tk2"], 0.9),
        "tk3": mat("Tk3", PAL["tk3"], 0.9), "led": mat("LED2700", "FFE1B2", 0.5, em=led, em_hx="FFD39A"), "led4k": mat("LED3000", "FFF1DC", 0.5, em=led, em_hx="FFE8C8"),
        "led_off": mat("LEDwyl", "E8E2D8", 0.4),
        "szklo": mat("Szyba", "C5DAE0", 0.02, trans=0.95), "akcent_syp": mat("AkcentSyp", PAL["akcent_syp"], 0.6),
        "ekran_on": ekran(),
    }


def box(name, b, m):
    x0, y0, z0, x1, y1, z1 = b
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2000, (y0 + y1) / 2000, (z0 + z1) / 2000))
    o = bpy.context.active_object
    o.name = name
    o.scale = ((x1 - x0) / 1000, (y1 - y0) / 1000, (z1 - z0) / 1000)
    bpy.ops.object.transform_apply(scale=True)
    if min(x1 - x0, y1 - y0, z1 - z0) > 12:
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width = 0.0015
        bv.segments = 2
    o.data.materials.append(m)
    return o


def zaslona(name, b, m, fale=0.12):
    """Zasłona marszczona: siatka w X z falą w Y (pakiet przy ścianie płd.)."""
    x0, y0, z0, x1, y1, z1 = b
    nx = max(8, int((x1 - x0) / 25))
    vs, fs = [], []
    for i in range(nx + 1):
        x = (x0 + (x1 - x0) * i / nx) / 1000
        y = ((y0 + y1) / 2 + math.sin(i * math.pi / 2.2) * (y1 - y0) / 2) / 1000
        vs += [(x, y, z0 / 1000), (x, y, z1 / 1000)]
        if i:
            fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    sol = o.modifiers.new("Grubosc", "SOLIDIFY")
    sol.thickness = 0.004
    return o


def roslina(M, b):
    """Drzewko w donicy (oliwka / fikus): pień, 3 gałęzie, ok. 40 drobnych skupisk liści."""
    import random
    rnd = random.Random(7)
    x0, y0, z0, x1, y1, z1 = b
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r / 1000, depth=z1 / 1000, location=(cx / 1000, cy / 1000, z1 / 2000))
    o = bpy.context.active_object
    o.data.materials.append(M["donica"])
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments = 0.01, 3
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.018, depth=1.0, location=(cx / 1000, cy / 1000, 0.95))
    bpy.context.active_object.data.materials.append(M["cokol"])
    for k in range(42):
        ang, rr = rnd.uniform(0, 6.283), rnd.uniform(40, 300)
        zz = rnd.uniform(1050, 1900)
        rad = rnd.uniform(70, 150)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad / 1000,
                                              location=((cx + rr * math.cos(ang)) / 1000, (cy + rr * math.sin(ang)) / 1000, zz / 1000))
        o = bpy.context.active_object
        o.scale = (1.0, 1.0, 0.7)
        o.rotation_euler = (rnd.uniform(0, 1), rnd.uniform(0, 1), rnd.uniform(0, 3))
        o.data.materials.append(M["liscie"])


def powloka(M):
    """Ściany, posadzka i strop z otworami (lica z syp_dane = budynek.yaml + tynk)."""
    T, Hh = M["tynk"], D.H
    box("Posadzka", (13300, -17700, -40, 18000, -9800, 0), M["podloga"])
    box("Strop", (13300, -17700, Hh, 18000, -9800, Hh + 200), M["sufit"])
    box("SW18", (13300, -17600, 0, D.XW, -9800, Hh), T)
    box("SZ17_N", (D.XE, D.OKNO_O8[1], 0, 18000, -11000, Hh), T)
    box("SZ17_O8_nad", (D.XE, D.OKNO_O8[0], D.OKNO_O8[3], 18000, D.OKNO_O8[1], Hh), T)
    box("SZ17_S", (D.XE, -17600, 0, 18000, D.OKNO_O8[0], Hh), T)
    box("O8_szyba", (17730, D.OKNO_O8[0], 0, 17740, D.OKNO_O8[1], D.OKNO_O8[3]), M["szklo"])
    x0, x1, _, z1 = D.OKNO_O4
    box("SZ_S_W", (13300, -17700, 0, x0, D.YS, Hh), T)
    box("SZ_S_E", (x1, -17700, 0, 18000, D.YS, Hh), T)
    box("SZ_S_nad", (x0, -17700, z1, x1, D.YS, Hh), T)
    box("O4_szyba", (x0, -17450, 0, x1, -17440, z1), M["szklo"])
    for k, xx in enumerate((x0, (x0 + x1) / 2 - 30, x1 - 60)):
        box(f"O4_rama{k}", (xx, -17470, 0, xx + 60, -17410, z1), M["dab"])
    box("O4_rama_g", (x0, -17470, z1 - 60, x1, -17410, z1), M["dab"])
    a0, a1, _, zd = D.DRZWI_D107
    box("SW17_W", (13300, D.YNP, 0, a0, -9800, Hh), T)
    box("SW17_E", (a1, D.YNP, 0, 15620, -9800, Hh), T)
    box("SW17_nad", (a0, D.YNP, zd, a1, -9800, Hh), T)
    box("D107_skrzydlo", (a0 + 40, -9960, 0, a1 - 40, -9920, zd - 20), M["biel"])
    box("SW15_lazienka", (D.XP, -11119, 0, 15620, -9800, Hh), T)
    box("SW14", (15565, -11119, 0, 18000, D.YG_N, Hh), T)
    box("Tlo_ogrod", (13000, -26000, -100, 19000, -25900, 6000), mat("Ogrod", "A9B59A", 0.9))


def swiatla(noc, tryb):
    sc = bpy.context.scene
    if sc.world is None:
        sc.world = bpy.data.worlds.new("World")
    w = sc.world
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.55, 0.66, 0.85, 1) if not noc else (0.02, 0.025, 0.04, 1)
    bg.inputs[1].default_value = 1.0 if not noc else 0.2

    def area(nm, loc, tgt, sx, sy, e, col=(1.0, 0.86, 0.66)):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, "RECTANGLE", sx / 1000, sy / 1000, col
        o = bpy.data.objects.new(nm, ld)
        bpy.context.collection.objects.link(o)
        o.location = Vector([v / 1000 for v in loc])
        o.rotation_euler = (Vector([v / 1000 for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()

    def spot(nm, loc, e, kat=60, col=(1.0, 0.88, 0.72)):
        ld = bpy.data.lights.new(nm, "SPOT")
        ld.energy, ld.spot_size, ld.spot_blend, ld.color, ld.shadow_soft_size = e, math.radians(kat), 0.6, col, 0.04
        o = bpy.data.objects.new(nm, ld)
        bpy.context.collection.objects.link(o)
        o.location = Vector([v / 1000 for v in loc])

    def pas(nm, p0, p1, tgt, szer, e, col=(1.0, 0.84, 0.62)):
        """Pas świetlny (taśma LED) od p0 do p1 świecący w stronę tgt — prostokątne światło powierzchniowe z jawną orientacją."""
        from mathutils import Matrix
        a0, a1, t = (Vector([v / 1000 for v in q]) for q in (p0, p1, tgt))
        c = (a0 + a1) / 2
        xl = (a1 - a0).normalized()
        zl = -(t - c).normalized()
        xl = (xl - xl.dot(zl) * zl).normalized()
        yl = zl.cross(xl)
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, "RECTANGLE", (a1 - a0).length, szer / 1000, col
        o = bpy.data.objects.new(nm, ld)
        bpy.context.collection.objects.link(o)
        o.location = c
        o.rotation_euler = Matrix((xl, yl, zl)).transposed().to_euler()

    def punkt(nm, loc, e, r=0.03, col=(1.0, 0.82, 0.6)):
        ld = bpy.data.lights.new(nm, "POINT")
        ld.energy, ld.shadow_soft_size, ld.color = e, r, col
        o = bpy.data.objects.new(nm, ld)
        bpy.context.collection.objects.link(o)
        o.location = Vector([v / 1000 for v in loc])

    if not noc:
        ld = bpy.data.lights.new("Slonce", "SUN")
        ld.energy, ld.angle = 3.5, math.radians(1.0)
        o = bpy.data.objects.new("Slonce", ld)
        bpy.context.collection.objects.link(o)
        o.rotation_euler = (math.radians(55), 0, math.radians(160))
        area("Okno_O4", (15210, -17600, 1250), (15210, -15000, 1000), 1900, 2300, 900, (0.92, 0.96, 1.0))
        area("Okno_O8", (17900, -12239, 1250), (16000, -12239, 1100), 800, 2300, 250, (0.92, 0.96, 1.0))
        return
    # wieczór: SM1 przyciemnione, kinkiety, LED SM4, SM7, SM8, SM5; seans: TV + halo SM7 + SM5; noc: tylko LED nocne SM5, SM9
    wieczor = tryb == "wieczor"
    if tryb in ("wieczor", "seans"):                               # SM7: halo zabudowy TV (LED na tylnym obwodzie świeci na ścianę) + regał
        f = 1.0 if wieczor else 0.7
        x, P0, P1, Z0, Z1 = D.XW + 44, D.OS - 1170, D.OS + 1170, 630, 2270
        pas("SM7_G", (x, P0, Z1), (x, P1, Z1), (D.XW, (P0 + P1) / 2, Z1 + 400), 12, 7 * f)
        pas("SM7_D", (x, P0, Z0), (x, P1, Z0), (D.XW, (P0 + P1) / 2, Z0 - 400), 12, 5 * f)
        pas("SM7_L", (x, P0, Z0), (x, P0, Z1), (D.XW, P0 - 400, (Z0 + Z1) / 2), 12, 5 * f)
        pas("SM7_P", (x, P1, Z0), (x, P1, Z1), (D.XW, P1 + 400, (Z0 + Z1) / 2), 12, 5 * f)
        for k, y, dy in (("S", D.OS + 1321, 1), ("N", D.YR - 39, -1)):
            pas(f"SM7R_{k}", (D.XW + 300, y, 520), (D.XW + 300, y, 2720), (D.XW + 150, y + dy * 300, 1600), 12, 3.5 * f)
    if wieczor:
        for k, y in (("a", -10850), ("b", -12240), ("c", D.OS + 1000), ("d", D.OS - 1000)):
            spot(f"SM1{k}", (14860, y, D.H - 20), 6.0)
        for k, s in (("N", 1), ("S", -1)):
            yc = D.OS + s * 1493
            punkt(f"SM{'2' if k == 'N' else '3'}", (D.XE - 310, yc, 1080), 5.0)
            area(f"SM{'2' if k == 'N' else '3'}_gora", (D.XE - 60, yc, 1210), (D.XE - 60, yc, 1800), 60, 60, 1.5)
        area("SM8_E", (D.XE - 20, D.OS, 1310), (D.XE - 20, D.OS, 2800), 30, 3800, 10)
        area("SM8_N", (16500, D.YR - 20, 1310), (16500, D.YR - 20, 2800), 2100, 30, 6)
        area("SM4", (15640, D.YS + 154, 2640), (15640, D.YS + 154, 0), 3900, 20, 26)
        area("Ga3", (16600, -12280, 2780), (16600, -12280, 0), 1200, 200, 20, (1.0, 0.9, 0.78))
        for k, x in (("G01", 16600), ("G02", 16600)):
            area(f"Ga_{k}", (x, -12804 if k == "G01" else -11764, 2380), (x, -12804 if k == "G01" else -11764, 0), 1900, 30, 10, (1.0, 0.93, 0.84))
    area("SM5a", (D.XW + 555, -11764, 70), (D.XW + 555, -11764, 0), 20, 3400, 6 if wieczor else 14)
    area("SM5c", (D.XW + 282, D.OS, 90), (D.XW + 282, D.OS, 0), 20, 2480, 4 if wieczor else 8)
    area("SM5b", (D.XW + 282, D.OS + 1594, 90), (D.XW + 282, D.OS + 1594, 0), 20, 470, 1 if wieczor else 2)
    if tryb == "noc":
        for k, s in (("N", 1), ("S", -1)):
            area(f"SM9{k}", (D.XE - 245, D.OS + s * 1493, 244), (D.XE - 245, D.OS + s * 1493, 0), 340, 440, 3.0)


WLACZONE = {  # LED świecące w danym trybie (prefiks id elementu)
    "dzien": (),
    "wieczor": ("SM4", "SM5", "SM7", "SM8", "KK-", "G01-led", "G02-led"),
    "noc": ("SM5", "SM9"),
    "seans": ("SM5", "SM7"),
}

KADRY = {  # nazwa: (kamera [mm], cel [mm], ogniskowa, pora, katalog)
    "07a_Sypialnia_Sciana_TV_Wieczor": ((16950, -15700, 1250), (13700, -14900, 1180), 18, "wieczor", OUT107),
    "07f_Sciana_TV_Seans": ((16750, -15500, 1100), (13700, -15300, 1330), 24, "seans", OUT107),
    "07b_Sypialnia_Lozko_Wieczor": ((14700, -17120, 1550), (17600, -14500, 850), 18, "wieczor", OUT107),
    "07c_Przejscie_LED_nocny": ((15250, -10350, 1450), (14250, -15300, 350), 18, "noc", OUT107),
    "07d_Sypialnia_Dzien": ((14250, -13650, 1600), (17200, -16700, 850), 18, "dzien", OUT107),
    "07e_Przejscie_Szafa_Dzien": ((15050, -10350, 1600), (14600, -14800, 1100), 18, "dzien", OUT107),
    "06a_Garderoba_Wieczor": ((15640, -12284, 1600), (17625, -12284, 1150), 16, "wieczor", OUT106),
}


def scena(pora):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    for dev in ("CUDA",):                                   # OptiX nie kompiluje jąder na GTX 1660 Ti (sprawdzone 2026-12-18)
        try:
            pr.compute_device_type = dev
            pr.get_devices()
            if any(d.type == dev for d in pr.devices):
                for d in pr.devices:
                    d.use = d.type == dev
                sc.cycles.device = "GPU"
                break
        except Exception:
            pass
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Base Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = {"dzien": -0.35, "wieczor": 0.2, "noc": 1.6, "seans": 0.6}[pora]
    noc = pora != "dzien"
    M = materialy(noc)
    powloka(M)
    wl = WLACZONE[pora]
    for e in D.elementy():
        if e["typ"] in ("szafa_gard", "obrys"):              # obrysy zabudów — tylko do rzutu
            continue
        if e["typ"] == "tv" and pora == "seans":
            box(e["id"], e["b"], M["ekran_on"])
            continue
        if e["typ"] == "led" and not any(e["id"].startswith(p) for p in wl):
            box(e["id"], e["b"], M["led_off"])
            continue
        if e["typ"] == "zaslona":
            zaslona(e["id"], e["b"], M["zaslona"])
        elif e["typ"] == "roslina":
            roslina(M, e["b"])
        elif e["typ"] in ("czujnik", "drzwi"):              # drzwi garderoby otwarte — skrzydło w kieszeni
            continue
        else:
            box(e["id"], e["b"], M.get(e["mat"], M["biel"]))
    swiatla(noc, pora)
    return sc


def render(nazwa, spp, szer):
    cam, cel, lens, pora, kat = KADRY[nazwa]
    sc = scena(pora)
    sc.cycles.samples = spp
    sc.render.resolution_x, sc.render.resolution_y = szer, int(szer * 0.75)
    cd = bpy.data.cameras.new(nazwa)
    cd.lens, cd.sensor_width = lens, 36
    co = bpy.data.objects.new(nazwa, cd)
    bpy.context.collection.objects.link(co)
    co.location = Vector([v / 1000 for v in cam])
    co.rotation_euler = (Vector([v / 1000 for v in cel]) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = co
    kat.mkdir(parents=True, exist_ok=True)
    sc.render.filepath = str(kat / f"{nazwa}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", sc.render.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 128
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1600
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
