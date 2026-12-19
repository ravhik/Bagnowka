# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D Pralni 1.03 — WERSJA 1 (Blender 5.2 LTS, Cycles GPU CUDA).

100% zgodne z SSOT pral_dane.py:
  - Pełna wysokość 2800 mm (BEZ sufitu podwieszanego!), 100% odsłonięte okno FIX O3-1.03 (80×230 cm).
  - Ciąg zabudowy na ścianie W (gł. 64 cm → 120,5 cm przejścia!):
      * R00/R04: zlew gospodarczy BLANCO LEMIS stal szczotk., wysoka bateria z wyciąganą wylewką,
        LED podszafkowy Pr-LED, reling ociekowy, gniazda GN6 i ukryte w szafce GN3/GN4 + rewizja KS1.
      * R01: słupek AGD Bosch Serie 8 (pralka z bębnem, wysuwny łącznik, suszarka bębnowa, szafka górna).
      * R02: stacja zsypu WK-01 Ø300 (oś PD10 11920, -6760!) + 2 wysuwane kosze cargo + szafka przed rurą.
      * R03: wysoka szafa gospodarcza 52 cm (odkurzacz pionowy na stacji przy GN5, mop, deska do prasowania, półki).
  - Ściana E (nośna SW11 + przedścianka GK H2 125 mm, ZERO kucia!):
      * Zlicowana szafka rozdzielacza CO02 (KAN-therm InoxFlow 13-obw. + siłowniki + listwa LS02!).
      * Składany ścienny blat dębowy R06 (95×45 cm) + gniazdo żelazka GN54 + reling na koszule (+175 cm).
  - Ściana S (nośna SW10):
      * Rozdzielnica RPral (Hager Univers 900×2000×250 na cokole +30 cm) w zlicowanej zabudowie technicznej
        z kratkami wentylacji i 6 szczegółowo zamodelowanymi szynami DIN (MCB/RCD/SPD, 3×BoneIO IO,
        2×PWM, DIM1, SW-DIN, PS24 + DC-UPS + Aku 7Ah!).

Uruchomienie:
  blender.exe -b --factory-startup -P render_pralnia.py -- [kadr ...] [--s 115] [--w 1920]
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pral_dane as D  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT103 = ROOT / "02_Kondygnacje" / "01_Parter" / "1.03_Pralnia" / "02_wnetrze"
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

    def bsdf(self, kol=None, rgb=(1, 1, 1), szorst=0.5, met=0.0, wyp=None, wyp_s=0.1, wyp_d=0.001, powl=0.0):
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
        if wyp is not None:
            u = self.n("ShaderNodeBump")
            u.inputs["Strength"].default_value = wyp_s
            u.inputs["Distance"].default_value = wyp_d
            self.l(wyp, u.inputs["Height"])
            self.l(u.outputs[0], b.inputs["Normal"])
        self.l(b.outputs[0], self.out.inputs[0])
        return b


def gres_posadzka(nazwa, hx_jasny, hx_ciemny, hx_fuga):
    m = M(nazwa)
    w = m.poz((1, 1, 1))
    br = m.n("ShaderNodeTexBrick", offset=0.0, squash=1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.60
    br.inputs["Row Height"].default_value = 1.20
    br.inputs["Mortar Size"].default_value = 0.0025
    br.inputs["Mortar Smooth"].default_value = 0.15
    br.inputs["Color1"].default_value = (*lin(hx_jasny), 1)
    br.inputs["Color2"].default_value = (*lin(hx_ciemny), 1)
    br.inputs["Mortar"].default_value = (*lin(hx_fuga), 1)
    m.l(w, br.inputs["Vector"])
    sz = m.szum(m.poz((3.5, 3.5, 3.5)), 2.2, 6, 0.55)
    mix = m.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mix.inputs[0].default_value = 0.10
    m.l(br.outputs["Color"], mix.inputs[6])
    m.l(m.rampa(sz, [(0.2, (0.88, 0.88, 0.88)), (0.8, (1.0, 1.0, 1.0))]), mix.inputs[7])
    m.bsdf(kol=mix.outputs[2], szorst=0.40, wyp=br.outputs["Fac"], wyp_s=0.14, wyp_d=0.0012)
    return m.m


def dab_pbr(nazwa, hx_jasny, hx_ciemny, os_sloj="Y"):
    m = M(nazwa)
    skala = (10.0, 1.4, 10.0) if os_sloj == "Y" else (10.0, 10.0, 1.4) if os_sloj == "Z" else (1.4, 10.0, 10.0)
    w = m.poz(skala)
    f = m.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X" if os_sloj != "X" else "Z", wave_profile="SIN")
    f.inputs["Scale"].default_value = 3.2
    f.inputs["Distortion"].default_value = 6.5
    f.inputs["Detail"].default_value = 4.0
    m.l(w, f.inputs["Vector"])
    sz = m.szum(w, 6.0, 5, 0.55)
    mix_f = m.n("ShaderNodeMix", data_type="FLOAT")
    mix_f.inputs[0].default_value = 0.45
    m.l(f.outputs[0], mix_f.inputs[2])
    m.l(sz, mix_f.inputs[3])
    kol = m.rampa(mix_f.outputs[0], [(0.20, lin(hx_ciemny)), (0.58, lin(hx_jasny)), (0.92, mnoz_c(lin(hx_jasny), 1.04))])
    m.bsdf(kol=kol, szorst=0.40, wyp=mix_f.outputs[0], wyp_s=0.035, wyp_d=0.0005, powl=0.10)
    return m.m


def tynk_pbr(nazwa, hx, szorst=0.68):
    m = M(nazwa)
    sz = m.szum(m.poz((6, 6, 6)), 10.0, 4, 0.55)
    kol = m.rampa(sz, [(0.15, mnoz_c(lin(hx), 0.97)), (0.85, lin(hx))])
    m.bsdf(kol=kol, szorst=szorst, wyp=sz, wyp_s=0.03, wyp_d=0.0005)
    return m.m


def metal_szczotk(nazwa, hx="BFC4C7", szorst=0.22):
    m = M(nazwa)
    w = m.poz((2, 35, 2))
    sz = m.szum(w, 8.0, 3, 0.45)
    m.bsdf(rgb=lin(hx), szorst=szorst, met=0.96, wyp=sz, wyp_s=0.03, wyp_d=0.0003)
    return m.m


def szklo_pbr(nazwa, ior=1.50, rough=0.02, kol=(0.95, 0.97, 0.96), trans=0.92):
    m = M(nazwa)
    b = m.n("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*kol, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = trans
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


def emisja_pbr(nazwa, k, sila):
    m = M(nazwa)
    e = m.n("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*temp(k), 1)
    e.inputs["Strength"].default_value = sila
    m.l(e.outputs[0], m.out.inputs[0])
    return m.m


def prosty(nazwa, hx, szorst=0.45, met=0.0, powl=0.0):
    m = M(nazwa)
    m.bsdf(rgb=lin(hx), szorst=szorst, met=met, powl=powl)
    return m.m


def materialy(pora):
    sw_led = pora == "wieczor"
    return {
        "gres": gres_posadzka("Gres_P1", "E5DED2", "DDD4C6", "C8BFB0"),
        "tynk": tynk_pbr("Tynk_103", "EFECE5", 0.68),
        "sufit": tynk_pbr("Sufit_103", "F3F0EA", 0.72),
        "plytka_sc": gres_posadzka("Plytka_sc", "EAE4DA", "E2DBD0", "CEC5B8"),
        "kaszmir": prosty("Front_Kaszmir", "DDD5C9", 0.34, powl=0.06),
        "korpus": prosty("Korpus_Jasny", "E8E3DC", 0.42),
        "dab": dab_pbr("Dab_F2", "CEAC86", "B48E66", os_sloj="Y"),
        "dab_blat": dab_pbr("Dab_Blat", "D2B08A", "B8926A", os_sloj="Y"),
        "woodec_v": dab_pbr("Woodec_V", "BA8E5F", "9C7245", os_sloj="Z"),
        "woodec_h": dab_pbr("Woodec_H", "BA8E5F", "9C7245", os_sloj="X"),
        "stal": metal_szczotk("Stal_Szczotk", "C6CACD", 0.21),
        "stal_c": metal_szczotk("Stal_Ciemna", "45494D", 0.28),
        "chrom": metal_szczotk("Chrom_Beben", "D8DCDF", 0.14),
        "agd_biel": prosty("AGD_Biel", "F2F2F0", 0.18, powl=0.35),
        "agd_czern": prosty("AGD_Czern", "14161A", 0.08, powl=0.6),
        "szklo_o": szklo_pbr("Szklo_Okno", 1.50, 0.01, (0.96, 0.98, 0.97), 0.94),
        "szklo_agd": szklo_pbr("Szklo_AGD", 1.38, 0.06, (0.12, 0.14, 0.16), 0.80),
        "drzwi": prosty("Drzwi_Biale", "EDEAE4", 0.36, powl=0.06),
        "osprzet": prosty("Osprzet_Bialy", "F4F2EE", 0.26, powl=0.10),
        "tkanina_j": prosty("Tkanina_Jasna", "EAE5DC", 0.88),
        "tkanina_s": prosty("Tkanina_Szara", "929699", 0.88),
        "tkanina_b": prosty("Tkanina_Blekit", "B5C7D3", 0.85),
        "tkanina_k": prosty("Tkanina_Karmel", "B58963", 0.85),
        "kosz_ln": prosty("Kosz_Len", "C5B8A5", 0.90),
        "rura_pex_c": prosty("PEX_Czerw", "C63B2D", 0.32),
        "rura_pex_n": prosty("PEX_Nieb", "2D6DA3", 0.32),
        "silownik": prosty("Silownik_Bialy", "ECECE8", 0.30),
        "din_szafa": prosty("Hager_Biel", "E8EAEB", 0.35, met=0.15),
        "din_kanal": prosty("Kanal_Szary", "7A8189", 0.42),
        "mcb_bialy": prosty("MCB_Bialy", "F0F0EE", 0.30),
        "mcb_nieb": prosty("MCB_Nieb", "1F5EA8", 0.30),
        "mcb_czerw": prosty("MCB_Czerw", "C42B23", 0.30),
        "boneio": prosty("BoneIO_Czarny", "1D2024", 0.28),
        "oled": emisja_pbr("OLED_Ekran", 7500, 3.2),
        "led_ziel": emisja_pbr("LED_Zielony", 5200, 4.0),
        "led_pr": emisja_pbr("LED_Pr", 3000, 14.0 if sw_led else 4.5),
        "led_op": emisja_pbr("LED_Oprawa", 3000, 18.0 if sw_led else 0.0) if sw_led else prosty("Oprawa_Off", "F0EEEA", 0.30),
        "but_bursz": prosty("Butelka_Burszt", "8B4E24", 0.14, powl=0.5),
        "but_biala": prosty("Butelka_Biala", "ECEAE4", 0.26, powl=0.2),
        "but_ziel": prosty("Butelka_Mietowa", "7C9A8E", 0.26, powl=0.2),
    }


# ====================================================================== 2. Prymitywy
def _wygladz(o):
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))


def box(nm, b, mat, bevel=1.5):
    x0, y0, z0, x1, y1, z1 = b
    me = bpy.data.meshes.new(nm)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = (x0 if v.co.x < 0 else x1) * MM
        v.co.y = (y0 if v.co.y < 0 else y1) * MM
        v.co.z = (z0 if v.co.z < 0 else z1) * MM
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel * MM, segments=2, affect="EDGES", clamp_overlap=True)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nm, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    if bevel > 0:
        _wygladz(o)
    return o


def walec(nm, os_xy, r, a0, a1, mat, os_="z", seg=32):
    me = bpy.data.meshes.new(nm)
    bm = bmesh.new()
    dl = abs(a1 - a0) * MM
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r * MM, radius2=r * MM, depth=dl)
    sr = (a0 + a1) * 0.5 * MM
    for v in bm.verts:
        x, y, z = v.co.x, v.co.y, v.co.z
        if os_ == "z":
            v.co = Vector((os_xy[0] * MM + x, os_xy[1] * MM + y, sr + z))
        elif os_ == "x":
            v.co = Vector((sr + z, os_xy[0] * MM + x, os_xy[1] * MM + y))
        else:
            v.co = Vector((os_xy[0] * MM + x, sr + z, os_xy[1] * MM + y))
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nm, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    _wygladz(o)
    return o


def rura_krzywa(nm, pts, r, mat):
    cu = bpy.data.curves.new(nm, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r * MM
    cu.bevel_resolution = 4
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c[0] * MM, c[1] * MM, c[2] * MM, 1.0)
    o = bpy.data.objects.new(nm, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


# ====================================================================== 3. Powłoka pralni 1.03 (bez sufitu podwieszanego!)
def powloka(M_, tryb):
    # Podłoga gres P1 + wpust podłogowy WP1 (kratka stal szczotkowana)
    box("Podloga", (D.XW - 80, D.YS - 80, -25, D.XE + 80, D.YN + 80, 0), M_["gres"], bevel=0)
    wp = D.WPUST_WP1
    box("WP1_ramka", (wp["x"] - 65, wp["y"] - 65, 0, wp["x"] + 65, wp["y"] + 65, 3), M_["stal_c"], bevel=0.5)
    box("WP1_ruszt", (wp["x"] - 58, wp["y"] - 58, 1, wp["x"] + 58, wp["y"] + 58, 4), M_["stal"], bevel=0.5)

    # Sufit pełny tynkowany (+2800 mm — BEZ sufitu podwieszanego!)
    box("Sufit", (D.XW - 80, D.YS - 80, D.H, D.XE + 80, D.YN + 80, D.H + 140), M_["sufit"], bevel=0)

    # Ściana W (SW09) — pełna z tynkiem + pas płytek wodoodpornych za zlewem/blatem R04
    box("Sciana_W", (D.XW - 140, D.YS - 120, 0, D.XW_G, D.YN + 120, D.H), M_["tynk"], bevel=0)
    r04 = D.MODULY_W["R04"]
    box("Backsplash_R04", (D.XW_G, r04["y0"], 880, D.XW_G + 8, D.YN_G, r04["z_szafka_g0"] + 10), M_["plytka_sc"], bevel=0.5)

    # Ściana N (SZ14) z w 100% odsłoniętym oknem FIX O3-1.03 (12660..13460, z=0..2300)!
    ok = D.OKNO
    box("Sciana_N_W", (D.XW - 120, D.YN_G, 0, ok["x0"], D.YN_G + 260, D.H), M_["tynk"], bevel=0.8)
    box("Sciana_N_E", (ok["x1"], D.YN_G, 0, D.XE + 140, D.YN_G + 260, D.H), M_["tynk"], bevel=0.8)
    box("Sciana_N_nad", (ok["x0"], D.YN_G, ok["z1"], ok["x1"], D.YN_G + 260, D.H), M_["tynk"], bevel=0.8)
    oy0, oy1 = D.YN_G + 95, D.YN_G + 175
    r_gr = 68
    box("Okno_rama_L", (ok["x0"], oy0, r_gr, ok["x0"] + r_gr, oy1, ok["z1"] - r_gr), M_["woodec_v"], bevel=2.0)
    box("Okno_rama_P", (ok["x1"] - r_gr, oy0, r_gr, ok["x1"], oy1, ok["z1"] - r_gr), M_["woodec_v"], bevel=2.0)
    box("Okno_rama_D", (ok["x0"], oy0, 0, ok["x1"], oy1, r_gr), M_["woodec_h"], bevel=2.0)
    box("Okno_rama_G", (ok["x0"], oy0, ok["z1"] - r_gr, ok["x1"], oy1, ok["z1"]), M_["woodec_h"], bevel=2.0)
    box("Okno_szyba", (ok["x0"] + r_gr, oy0 + 34, r_gr, ok["x1"] - r_gr, oy0 + 44, ok["z1"] - r_gr), M_["szklo_o"], bevel=0)

    # Ściana S (SW10) + drzwi D-1.03 (12620..13540)
    dr = D.DRZWI
    box("Sciana_S_W", (D.XW - 120, D.YS_G - 260, 0, dr["x0"], D.YS_G, D.H), M_["tynk"], bevel=0.8)
    box("Sciana_S_nad", (dr["x0"], D.YS_G - 260, dr["z1"], D.XE + 140, D.YS_G, D.H), M_["tynk"], bevel=0.8)
    box("Drzwi_osc_L", (dr["x0"] - 42, D.YS_G - 130, 0, dr["x0"] + 42, D.YS_G + 12, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_P", (dr["x1"] - 42, D.YS_G - 130, 0, dr["x1"] + 42, D.YS_G + 12, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_G", (dr["x0"] - 42, D.YS_G - 130, dr["z1"] - 42, dr["x1"] + 42, D.YS_G + 12, dr["z1"] + 48), M_["drzwi"], bevel=2.0)
    box("Drzwi_skrzydlo", (dr["x0"] + 44, D.YS_G - 52, 10, dr["x1"] - 44, D.YS_G - 8, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    walec("Drzwi_klam_roz", (dr["x0"] + 100, 1020), 24, D.YS_G - 8, D.YS_G + 4, M_["stal"], os_="y")
    box("Drzwi_klamka", (dr["x0"] + 90, D.YS_G + 26, 1012, dr["x0"] + 215, D.YS_G + 42, 1028), M_["stal"], bevel=3.0)
    walec("Drzwi_trz", (dr["x0"] + 100, 1020), 8, D.YS_G + 2, D.YS_G + 34, M_["stal"], os_="y")

    # Ściana E: nośna SW11 + CIĄGŁA PRZEDŚCIANKA GK H2 125 mm z wnęką szafki rozdzielacza CO02!
    co = D.CO02_SZAFKA
    box("Sciana_E_mur", (D.XE, D.YS - 120, 0, D.XE + 240, D.YN + 120, D.H), M_["tynk"], bevel=0)
    # 4 segmenty przedścianki GK wokół otworu szafki CO02 (13520..13645)
    box("Przedsc_E_N", (D.XE_G, co["y1"], 0, D.XE, D.YN_G, D.H), M_["tynk"], bevel=0.8)
    box("Przedsc_E_S", (D.XE_G, D.YS_G, 0, D.XE, co["y0"], D.H), M_["tynk"], bevel=0.8)
    box("Przedsc_E_dol", (D.XE_G, co["y0"], 0, D.XE, co["y1"], co["z0"]), M_["tynk"], bevel=0.5)
    box("Przedsc_E_gora", (D.XE_G, co["y0"], co["z1"], D.XE, co["y1"], D.H), M_["tynk"], bevel=0.5)

    # Listwy przypodłogowe białe (tylko w strefach bez mebli)
    box("Cokol_E", (D.XE_G - 12, D.YS_G, 0, D.XE_G, D.YN_G, 75), M_["drzwi"], bevel=1.0)
    box("Cokol_N_W", (D.ZAB_W_X1, D.YN_G - 12, 0, ok["x0"], D.YN_G, 75), M_["drzwi"], bevel=1.0)


# ====================================================================== 4. Ciąg zabudowy zachodniej (R04 + R01 + R02 + R03)
def zabudowa_zachodnia(M_, tryb):
    x0, x1 = D.ZAB_W_X0, D.ZAB_W_X1
    otw_szafy = tryb == "otwarte_szafy"

    # ---- A. R04: Zlew gospodarczy BLANCO LEMIS + blat dębowy 92 cm + szafka górna z LED + reling ociekowy! ----
    r04 = D.MODULY_W["R04"]
    zb = r04["z_blat"]
    # Szafka dolna pod zlewem (z cokołem 70 mm, fronty kaszmir z 2 mm szczelinami i uchwytami stal szczotk.)
    box("R04_cokol", (x0, r04["y0"], 0, x1 - 45, r04["y1"], 70), M_["stal_c"], bevel=0.5)
    box("R04_korpus", (x0, r04["y0"] + 2, 70, x1 - 20, r04["y1"] - 2, zb - r04["blat_gr"]), M_["korpus"], bevel=0.5)
    ym4 = (r04["y0"] + r04["y1"]) / 2.0
    box("R04_front_S", (x1 - 20, r04["y0"] + 3, 72, x1, ym4 - 2, zb - r04["blat_gr"] - 2), M_["kaszmir"], bevel=1.5)
    box("R04_front_N", (x1 - 20, ym4 + 2, 72, x1, r04["y1"] - 3, zb - r04["blat_gr"] - 2), M_["kaszmir"], bevel=1.5)
    for hy in (ym4 - 45, ym4 + 45):
        box(f"R04_uchw_{hy:.0f}", (x1, hy - 8, zb - 180, x1 + 18, hy + 8, zb - 70), M_["stal"], bevel=1.5)

    # Blat dębowy z wycięciem pod wpuszczaną komorę zlewu BLANCO 50×40 (stal szczotkowana!)
    xc, yc = r04["x_komora_os"], r04["y_komora_os"]
    kw, kd = 200, 250  # połówki: 400×500 mm
    bt = r04["blat_gr"]
    box("R04_blat_S", (x0, r04["y0"], zb - bt, x1 + 6, yc - kd, zb), M_["dab_blat"], bevel=1.5)
    box("R04_blat_N", (x0, yc + kd, zb - bt, x1 + 6, r04["y1"], zb), M_["dab_blat"], bevel=1.5)
    box("R04_blat_W", (x0, yc - kd, zb - bt, xc - kw, yc + kd, zb), M_["dab_blat"], bevel=1.5)
    box("R04_blat_E", (xc + kw, yc - kd, zb - bt, x1 + 6, yc + kd, zb), M_["dab_blat"], bevel=1.5)
    # Komora zlewu BLANCO stal szczotkowana (rant + 4 ścianki + dno + odpływ sitkowy)
    box("Zlew_rant_S", (xc - kw - 18, yc - kd - 18, zb - 2, xc + kw + 18, yc - kd + 2, zb + 3), M_["stal"], bevel=1.0)
    box("Zlew_rant_N", (xc - kw - 18, yc + kd - 2, zb - 2, xc + kw + 18, yc + kd + 18, zb + 3), M_["stal"], bevel=1.0)
    box("Zlew_rant_W", (xc - kw - 18, yc - kd, zb - 2, xc - kw + 2, yc + kd, zb + 3), M_["stal"], bevel=1.0)
    box("Zlew_rant_E", (xc + kw - 2, yc - kd, zb - 2, xc + kw + 18, yc + kd, zb + 3), M_["stal"], bevel=1.0)
    box("Zlew_dno", (xc - kw, yc - kd, zb - 205, xc + kw, yc + kd, zb - 196), M_["stal"], bevel=0)
    box("Zlew_sc_S", (xc - kw, yc - kd, zb - 200, xc + kw, yc - kd + 4, zb), M_["stal"], bevel=0)
    box("Zlew_sc_N", (xc - kw, yc + kd - 4, zb - 200, xc + kw, yc + kd, zb), M_["stal"], bevel=0)
    box("Zlew_sc_W", (xc - kw, yc - kd, zb - 200, xc - kw + 4, yc + kd, zb), M_["stal"], bevel=0)
    box("Zlew_sc_E", (xc + kw - 4, yc - kd, zb - 200, xc + kw, yc + kd, zb), M_["stal"], bevel=0)
    walec("Zlew_odplyw", (xc, yc), 42, zb - 197, zb - 194, M_["stal_c"], os_="z", seg=28)

    # Wysoka bateria gospodarcza z wyciąganą wylewką (stal szczotkowana!)
    bx, by = x0 + 68, yc
    walec("Bat_korp", (bx, by), 22, zb, zb + 165, M_["stal"], os_="z", seg=28)
    rura_krzywa("Bat_wylewka", [
        (bx, by, zb + 150), (bx, by, zb + 320), (bx + 45, by, zb + 360),
        (bx + 155, by, zb + 360), (bx + 195, by, zb + 320), (bx + 195, by, zb + 240),
    ], 11.0, M_["stal"])
    walec("Bat_perlator", (bx + 195, by), 15, zb + 200, zb + 245, M_["stal"], os_="z", seg=24)
    walec("Bat_dzwignia", (by + 45, zb + 95), 6, bx - 10, bx + 42, M_["stal"], os_="x", seg=16)

    # Szafka górna nad zlewem do sufitu (+1520..+2800, gł. 38 cm) + LED podszafkowy Pr-LED + reling ociekowy!
    zg0 = r04["z_szafka_g0"]
    xg1 = x0 + 380
    box("R04_gora_korp", (x0, r04["y0"] + 2, zg0, xg1 - 18, r04["y1"] - 2, D.H - 4), M_["korpus"], bevel=0.5)
    box("R04_gora_fS", (xg1 - 18, r04["y0"] + 3, zg0, xg1, ym4 - 2, D.H - 4), M_["kaszmir"], bevel=1.5)
    box("R04_gora_fN", (xg1 - 18, ym4 + 2, zg0, xg1, r04["y1"] - 3, D.H - 4), M_["kaszmir"], bevel=1.5)
    box("Pr_LED_profil", (x0 + 290, r04["y0"] + 20, zg0 - 6, x0 + 306, r04["y1"] - 20, zg0 + 1), M_["led_pr"], bevel=0)
    # Reling ociekowy pod szafką nad zlewem + estetyczne butelki z detergentem obok zlewu
    walec("Reling_zlew", (x0 + 240, zg0 - 55), 8, r04["y0"] + 50, r04["y1"] - 180, M_["stal"], os_="y", seg=20)
    for ry in (r04["y0"] + 65, r04["y1"] - 195):
        walec(f"Reling_wsp_{ry:.0f}", (x0 + 240, ry), 5, zg0 - 55, zg0, M_["stal"], os_="z", seg=16)
    for idx, (by_b, br_b, bh_b, mat_b) in enumerate([
        (r04["y1"] - 135, 34, 195, M_["but_bursz"]),
        (r04["y1"] - 220, 30, 165, M_["but_biala"]),
        (r04["y0"] + 75,  32, 180, M_["but_ziel"]),
    ]):
        walec(f"Det_but_{idx}", (x0 + 140, by_b), br_b, zb + 1, zb + bh_b - 22, mat_b, os_="z", seg=24)
        walec(f"Det_szyj_{idx}", (x0 + 140, by_b), 10, zb + bh_b - 22, zb + bh_b, M_["stal"], os_="z", seg=16)

    # ---- B. R01: Słupek AGD Bosch Serie 8 (pralka + wysuwny łącznik + suszarka + szafka górna!) ----
    r01 = D.MODULY_W["R01"]
    # Boczne ścianki stolarskie 18 mm ujmujące słupek w czystą architektoniczną ramę
    box("R01_bok_S", (x0, r01["y0"], 0, x1, r01["y0"] + 18, D.H - 4), M_["kaszmir"], bevel=1.0)
    box("R01_bok_N", (x0, r01["y1"] - 18, 0, x1, r01["y1"], D.H - 4), M_["kaszmir"], bevel=1.0)
    box("R01_cokol", (x0, r01["y0"] + 18, 0, x1 - 30, r01["y1"] - 18, r01["z_cokol"]), M_["stal_c"], bevel=0.5)
    # Pralka i suszarka Bosch Serie 8 (realistyczne drzwiczki, bębny, panele sterowania!)
    y_agd0, y_agd1 = r01["y0"] + 21, r01["y1"] - 21
    y_mid = (y_agd0 + y_agd1) / 2.0
    for nm, z0, z1 in (("Pralka", r01["z_pralka0"], r01["z_pralka1"]), ("Suszarka", r01["z_suszarka0"], r01["z_suszarka1"])):
        box(f"{nm}_korpus", (x0 + 18, y_agd0, z0, x1 - 16, y_agd1, z1), M_["agd_biel"], bevel=3.0)
        # Górny czarny szklany panel sterowania + pokrętło + biały ekran OLED
        box(f"{nm}_panel", (x1 - 18, y_agd0 + 4, z1 - 128, x1 - 10, y_agd1 - 4, z1 - 8), M_["agd_czern"], bevel=2.0)
        walec(f"{nm}_pokr", (y_mid, z1 - 68), 24, x1 - 12, x1 + 6, M_["stal"], os_="x", seg=32)
        box(f"{nm}_ekran", (x1 - 11, y_mid - 155, z1 - 88, x1 - 8, y_mid - 55, z1 - 48), M_["oled"], bevel=0.5)
        # Szuflada na detergenty po lewej (pralka) / zbiornik kondensatu (suszarka)
        box(f"{nm}_szufl", (x1 - 16, y_mid + 60, z1 - 124, x1 - 9, y_agd1 - 10, z1 - 12), M_["agd_biel"], bevel=1.5)
        # Realistyczne czarne drzwi bębna z pierścieniem ze stali szczotkowanej + widoczny metalowy bęben w środku!
        z_beb = z0 + 395
        walec(f"{nm}_pierscien_z", (y_mid, z_beb), 228, x1 - 18, x1 + 14, M_["agd_czern"], os_="x", seg=48)
        walec(f"{nm}_pierscien_s", (y_mid, z_beb), 205, x1 - 16, x1 + 16, M_["stal"], os_="x", seg=48)
        walec(f"{nm}_szyba", (y_mid, z_beb), 185, x1 - 18, x1 + 17, M_["szklo_agd"], os_="x", seg=48)
        walec(f"{nm}_beben", (y_mid, z_beb), 172, x0 + 90, x1 - 24, M_["chrom"], os_="x", seg=36)
    # Łącznik z wysuwną półką między pralką a suszarką (w trybie otwarte_szafy półka wysunięta na 28 cm!)
    wysuw_l = 260 if otw_szafy else 0
    box("R01_lacznik", (x0 + 18, y_agd0, r01["z_lacznik0"], x1 - 10, y_agd1, r01["z_lacznik1"]), M_["agd_biel"], bevel=2.0)
    box("R01_polka_wys", (x1 - 320 + wysuw_l, y_agd0 + 20, r01["z_lacznik0"] + 16, x1 - 4 + wysuw_l, y_agd1 - 20, r01["z_lacznik1"] - 14), M_["dab_blat"], bevel=1.5)
    # Szafka górna nad suszarką (+1836..+2800)
    box("R01_gora_korp", (x0, r01["y0"] + 18, r01["z_szafka_g0"], x1 - 20, r01["y1"] - 18, D.H - 4), M_["korpus"], bevel=0.5)
    box("R01_gora_front", (x1 - 20, r01["y0"] + 20, r01["z_szafka_g0"], x1, r01["y1"] - 20, D.H - 4), M_["kaszmir"], bevel=1.5)

    # ---- C. R02: Stacja zsypu WK-01 Ø300 + 2 wysuwane kosze cargo + szafka na detergenty przed rurą! ----
    r02 = D.MODULY_W["R02"]
    box("R02_cokol", (x0, r02["y0"], 0, x1 - 45, r02["y1"], 70), M_["stal_c"], bevel=0.5)
    box("R02_korpus", (x0, r02["y0"] + 2, 70, x1 - 20, r02["y1"] - 2, D.H - 4), M_["korpus"], bevel=0.5)
    # Rura zsypu WK-01 Ø300 (widoczna od środka przy otwartej szafce!)
    zs = D.ZSYP_WK01
    walec("WK01_rura", (zs["x"], zs["y"]), 150, zs["z_wylot"], D.H, M_["stal"], os_="z", seg=36)
    walec("WK01_kolnierz", (zs["x"], zs["y"]), 165, zs["z_wylot"] - 15, zs["z_wylot"] + 15, M_["stal_c"], os_="z", seg=36)

    if otw_szafy:
        # Wysunięty wózek cargo (44 cm do przodu!) z 2 koszami tekstylnymi i ubraniami w środku!
        dw = 440
        box("R02_cargo_front", (x1 - 20 + dw, r02["y0"] + 3, 72, x1 + dw, r02["y1"] - 3, r02["z_kosze1"] - 2), M_["kaszmir"], bevel=1.5)
        box("R02_cargo_dno", (x0 + 35 + dw, r02["y0"] + 24, 95, x1 - 20 + dw, r02["y1"] - 24, 115), M_["korpus"], bevel=1.0)
        box("R02_uchw_dol", (x1 + dw, r02["y0"] + 200, r02["z_kosze1"] - 70, x1 + 18 + dw, r02["y1"] - 200, r02["z_kosze1"] - 54), M_["stal"], bevel=1.5)
        for ki, (ky0, ky1, tmat) in enumerate([
            (r02["y0"] + 34, (r02["y0"] + r02["y1"]) / 2 - 8, M_["tkanina_j"]),
            ((r02["y0"] + r02["y1"]) / 2 + 8, r02["y1"] - 34, M_["tkanina_b"]),
        ]):
            # Kosz lniany otwarty u góry + złożone pranie
            box(f"Kosz_{ki}_dno", (x0 + 55 + dw, ky0, 120, x1 - 35 + dw, ky1, 138), M_["kosz_ln"], bevel=1.0)
            box(f"Kosz_{ki}_S", (x0 + 55 + dw, ky0, 138, x1 - 35 + dw, ky0 + 12, 640), M_["kosz_ln"], bevel=1.0)
            box(f"Kosz_{ki}_N", (x0 + 55 + dw, ky1 - 12, 138, x1 - 35 + dw, ky1, 640), M_["kosz_ln"], bevel=1.0)
            box(f"Kosz_{ki}_W", (x0 + 55 + dw, ky0, 138, x0 + 67 + dw, ky1, 640), M_["kosz_ln"], bevel=1.0)
            box(f"Kosz_{ki}_E", (x1 - 47 + dw, ky0, 138, x1 - 35 + dw, ky1, 640), M_["kosz_ln"], bevel=1.0)
            box(f"Pranie_{ki}", (x0 + 75 + dw, ky0 + 18, 140, x1 - 55 + dw, ky1 - 18, 560), tmat, bevel=18.0)
        # Górne skrzydło R02 otwarte szeroko (na 115° w stronę północną = poza kadrem, odsłania półki i rurę WK-01 Ø300!)
        for pz in (1220, 1560, 1900, 2240):
            box(f"R02_polka_{pz}", (x1 - 210, r02["y0"] + 20, pz, x1 - 24, r02["y1"] - 20, pz + 18), M_["dab"], bevel=0.8)
        for bi, (by_p, bm_p) in enumerate([(r02["y0"] + 120, M_["but_bursz"]), (r02["y0"] + 250, M_["but_biala"]), (r02["y0"] + 380, M_["but_ziel"])]):
            walec(f"R02_but_{bi}", (x1 - 115, by_p), 32, 1238, 1420, bm_p, os_="z", seg=22)
    else:
        box("R02_front_dol", (x1 - 20, r02["y0"] + 3, 72, x1, r02["y1"] - 3, r02["z_kosze1"] - 2), M_["kaszmir"], bevel=1.5)
        box("R02_front_gora", (x1 - 20, r02["y0"] + 3, r02["z_szafka_g0"], x1, r02["y1"] - 3, D.H - 4), M_["kaszmir"], bevel=1.5)
        box("R02_uchw_d", (x1, r02["y0"] + 200, r02["z_kosze1"] - 68, x1 + 18, r02["y1"] - 200, r02["z_kosze1"] - 52), M_["stal"], bevel=1.5)
        box("R02_uchw_g", (x1, r02["y0"] + 28, 1080, x1 + 18, r02["y0"] + 44, 1260), M_["stal"], bevel=1.5)

    # ---- D. R03: Wysoka szafa gospodarcza 52 cm (odkurzacz pionowy GN5 + mop + deska + półki!) ----
    r03 = D.MODULY_W["R03"]
    box("R03_cokol", (x0, r03["y0"], 0, x1 - 45, r03["y1"], 70), M_["stal_c"], bevel=0.5)
    box("R03_bok_S", (x0, r03["y0"], 70, x1 - 20, r03["y0"] + 18, D.H - 4), M_["kaszmir"], bevel=0.8)
    box("R03_bok_N", (x0, r03["y1"] - 18, 70, x1 - 20, r03["y1"], D.H - 4), M_["korpus"], bevel=0.5)
    box("R03_dno", (x0, r03["y0"] + 18, 70, x1 - 20, r03["y1"] - 18, 88), M_["korpus"], bevel=0.5)
    box("R03_gora", (x0, r03["y0"] + 18, D.H - 22, x1 - 20, r03["y1"] - 18, D.H - 4), M_["korpus"], bevel=0.5)
    # Wnętrze szafy R03 (zawsze zamodelowane, widoczne przy otwartych drzwiach!)
    ym3 = (r03["y0"] + r03["y1"]) / 2.0
    box("R03_przegroda", (x0 + 12, ym3 - 9, 88, x1 - 35, ym3 + 9, 1850), M_["korpus"], bevel=0.5)
    for pz in (1850, 2180, 2490):
        box(f"R03_polka_{pz}", (x0 + 12, r03["y0"] + 18, pz, x1 - 32, r03["y1"] - 18, pz + 18), M_["dab"], bevel=0.8)
    # Odkurzacz pionowy na stacji ładowania przy GN5 (w lewej/południowej komorze!)
    yo = r03["y0"] + 130
    walec("Odk_rura", (x0 + 165, yo), 18, 220, 1080, M_["stal"], os_="z", seg=24)
    box("Odk_glowica", (x0 + 100, yo - 110, 90, x0 + 260, yo + 110, 155), M_["stal_c"], bevel=6.0)
    walec("Odk_silnik", (yo, 1140), 58, x0 + 95, x0 + 250, M_["stal_c"], os_="x", seg=28)
    walec("Odk_zbiornik", (yo, 1100), 46, x0 + 155, x0 + 280, M_["szklo_agd"], os_="x", seg=24)
    box("Odk_stacja", (x0, yo - 42, 1120, x0 + 65, yo + 42, 1280), M_["agd_czern"], bevel=2.0)
    # Składana deska do prasowania w prawej/północnej komorze!
    yd = r03["y1"] - 115
    box("Deska_blat", (x0 + 120, yd - 25, 130, x0 + 490, yd + 20, 1520), M_["tkanina_s"], bevel=12.0)
    walec("Deska_noga1", (x0 + 250, yd + 32), 11, 90, 1320, M_["stal"], os_="z", seg=16)
    walec("Deska_noga2", (x0 + 360, yd + 32), 11, 90, 1320, M_["stal"], os_="z", seg=16)
    # Butelki/zapasy na górnych półkach
    for idx, (py_s, mat_s) in enumerate([(r03["y0"] + 95, M_["but_biala"]), (r03["y0"] + 205, M_["but_ziel"]), (r03["y0"] + 335, M_["but_bursz"])]):
        box(f"Zapas_box_{idx}", (x0 + 140, py_s - 45, 1870, x0 + 340, py_s + 45, 2110), mat_s, bevel=5.0)

    if otw_szafy:
        # Drzwi R03 odchylone w lewo (w strefę RPral) — odsłaniają całe wnętrze z odkurzaczem GN5 i deską!
        o_drz = box("R03_front_otw", (0, -20, 72, 495, 0, D.H - 4), M_["kaszmir"], bevel=1.5)
        o_drz.location = Vector((x1 * MM, r03["y0"] * MM, 0))
        o_drz.rotation_euler = (0, 0, math.radians(-125))
    else:
        box("R03_front_zam", (x1 - 20, r03["y0"] + 3, 72, x1, r03["y1"] - 3, D.H - 4), M_["kaszmir"], bevel=1.5)
        box("R03_uchw", (x1, r03["y1"] - 44, 1080, x1 + 18, r03["y1"] - 28, 1260), M_["stal"], bevel=1.5)


# ====================================================================== 5. Ściana wschodnia: szafka CO02+LS02 + składany blat R06 + reling
def sciana_wschodnia_tech(M_, tryb):
    xe = D.XE_G
    co = D.CO02_SZAFKA
    otw_co = tryb == "otwarte_co"

    # ---- A. Szafka rozdzielacza CO02 (13 obw. KAN-therm InoxFlow + siłowniki NO 24V + listwa LS02!) ----
    # Wnętrze szafki (stalowa biała skrzynka wpuszczona czysto 2 mm za lico przedścianki GK 125 mm — ZERO czarnych narożników!)
    box("CO02_plecy", (D.XE - 12, co["y0"] + 6, co["z0"] + 6, D.XE - 2, co["y1"] - 6, co["z1"] - 6), M_["din_szafa"], bevel=0)
    box("CO02_rama_D", (xe + 2, co["y0"] + 2, co["z0"] + 2, D.XE - 2, co["y1"] - 2, co["z0"] + 16), M_["din_szafa"], bevel=0.5)
    box("CO02_rama_G", (xe + 2, co["y0"] + 2, co["z1"] - 16, D.XE - 2, co["y1"] - 2, co["z1"] - 2), M_["din_szafa"], bevel=0.5)
    box("CO02_rama_S", (xe + 2, co["y0"] + 2, co["z0"] + 2, D.XE - 2, co["y0"] + 16, co["z1"] - 2), M_["din_szafa"], bevel=0.5)
    box("CO02_rama_N", (xe + 2, co["y1"] - 16, co["z0"] + 2, D.XE - 2, co["y1"] - 2, co["z1"] - 2), M_["din_szafa"], bevel=0.5)

    # Realistyczny 13-obwodowy rozdzielacz ze stali nierdzewnej!
    xb = xe + 62
    walec("CO02_belka_Z", (xb, 785), 22, co["y0"] + 95, co["y1"] - 85, M_["stal"], os_="y", seg=28)
    walec("CO02_belka_P", (xb, 610), 22, co["y0"] + 95, co["y1"] - 85, M_["stal"], os_="y", seg=28)
    # Zawory kulowe po lewej (czerwony/niebieski) + odpowietrzniki automatyczne po prawej
    walec("CO02_zaw_Z", (xb, 785), 26, co["y1"] - 85, co["y1"] - 30, M_["rura_pex_c"], os_="y", seg=20)
    walec("CO02_zaw_P", (xb, 610), 26, co["y1"] - 85, co["y1"] - 30, M_["rura_pex_n"], os_="y", seg=20)
    walec("CO02_odp_Z", (xb, co["y0"] + 80), 14, 785, 845, M_["stal"], os_="z", seg=16)
    walec("CO02_odp_P", (xb, co["y0"] + 80), 14, 610, 670, M_["stal"], os_="z", seg=16)
    # 13 obwodów: rotametry na górnej belce + 12 siłowników NO 24V (13. obwód = rezerwa z zatyczką!) + 26 rur PEX!
    for k in range(13):
        ky = co["y0"] + 145 + k * 70
        # Rotametr (przepływomierz na belce zasilającej)
        walec(f"CO02_rot_{k}", (xb, ky), 10, 807, 868, M_["szklo_o"], os_="z", seg=16)
        walec(f"CO02_rot_w_{k}", (xb, ky), 7, 818, 840, M_["rura_pex_c"], os_="z", seg=12)
        # Rura zasilająca czerwona + powrotna niebieska PEX 16×2
        walec(f"CO02_rZ_{k}", (xb - 10, ky - 11), 8, co["z0"] + 16, 765, M_["rura_pex_c"], os_="z", seg=16)
        walec(f"CO02_rP_{k}", (xb + 10, ky + 11), 8, co["z0"] + 16, 590, M_["rura_pex_n"], os_="z", seg=16)
        # Siłownik elektrotermiczny 24V (12 czynnych + 1 wolna rezerwa po 1.05!)
        if k < 12:
            walec(f"CO02_sil_{k}", (xb, ky), 19, 632, 705, M_["silownik"], os_="z", seg=20)
            walec(f"CO02_sil_ring_{k}", (xb, ky), 20, 695, 708, M_["rura_pex_n"], os_="z", seg=20)
        else:
            walec("CO02_rez_korek", (xb, ky), 12, 632, 655, M_["stal_c"], os_="z", seg=16)

    # Listwa strefowa LS02 (8 stref NO 24V) w górnej części szafki CO02 + diody LED stanu!
    box("LS02_obudowa", (xe + 28, co["y0"] + 210, 935, D.XE - 14, co["y1"] - 210, 1045), M_["osprzet"], bevel=2.5)
    for dk in range(8):
        box(f"LS02_led_{dk}", (xe + 25, co["y0"] + 265 + dk * 82, 985, xe + 29, co["y0"] + 279 + dk * 82, 997), M_["led_ziel"], bevel=0)

    if otw_co:
        # Podwójne drzwiczki CO02 otwarte szeroko na 135° (odsłaniają 100% 13 rotametrów, 12 siłowników + rezerwę i LS02!)
        d_s = box("CO02_drzwi_S_otw", (-560, 0, co["z0"] + 8, 0, 14, co["z1"] - 8), M_["tynk"], bevel=1.0)
        d_s.location = Vector((xe * MM, co["y0"] * MM, 0))
        d_s.rotation_euler = (0, 0, math.radians(48))
        d_n = box("CO02_drzwi_N_otw", (-560, -14, co["z0"] + 8, 0, 0, co["z1"] - 8), M_["tynk"], bevel=1.0)
        d_n.location = Vector((xe * MM, co["y1"] * MM, 0))
        d_n.rotation_euler = (0, 0, math.radians(-48))
    else:
        # Idealnie zlicowane drzwiczki lakierowane pod kolor ściany (subtelna 2 mm fuga!)
        box("CO02_drzwi_zam", (xe - 1, co["y0"] + 3, co["z0"] + 3, xe + 14, co["y1"] - 3, co["z1"] - 3), M_["tynk"], bevel=0.8)

    # ---- B. Składany ścienny blat dębowy R06 (95×45 cm) + gniazdo żelazka GN54 + reling z koszulami! ----
    bs = D.BLAT_SKLADANY
    if otw_co:
        # ROZŁOŻONY blat roboczy (poziomo na h = +90 cm, na 2 stalowych wspornikach trójkątnych!)
        box("R06_blat_rozl", (bs["x0"], bs["y0"], bs["z"] - bs["gr"], xe - 2, bs["y1"], bs["z"]), M_["dab_blat"], bevel=2.0)
        for wy in (bs["y0"] + 120, bs["y1"] - 120):
            box(f"R06_wsp_p_{wy:.0f}", (xe - 22, wy - 10, bs["z"] - 320, xe - 2, wy + 10, bs["z"] - bs["gr"]), M_["stal"], bevel=1.0)
            box(f"R06_wsp_h_{wy:.0f}", (bs["x0"] + 40, wy - 10, bs["z"] - bs["gr"] - 22, xe - 2, wy + 10, bs["z"] - bs["gr"]), M_["stal"], bevel=1.0)
            rura_krzywa(f"R06_wsp_d_{wy:.0f}", [(xe - 12, wy, bs["z"] - 295), (bs["x0"] + 75, wy, bs["z"] - bs["gr"] - 12)], 7.0, M_["stal"])
        # Złożona sterta ręczników na blacie + minimalistyczne żelazko!
        for ti, (tz, tm) in enumerate([(0, M_["tkanina_j"]), (42, M_["tkanina_b"]), (84, M_["tkanina_k"])]):
            box(f"Recz_sterta_{ti}", (bs["x0"] + 95, bs["y1"] - 380, bs["z"] + tz + 1, xe - 75, bs["y1"] - 95, bs["z"] + tz + 40), tm, bevel=8.0)
        box("Zelazko_stopa", (bs["x0"] + 140, bs["y0"] + 120, bs["z"] + 1, xe - 135, bs["y0"] + 340, bs["z"] + 14), M_["stal"], bevel=4.0)
        box("Zelazko_korp", (bs["x0"] + 150, bs["y0"] + 135, bs["z"] + 14, xe - 145, bs["y0"] + 325, bs["z"] + 115), M_["agd_biel"], bevel=14.0)
    else:
        # ZŁOŻONY pionowo na ścianie E (odstaje tylko 40 mm — pełne 120 cm przejścia!)
        box("R06_listwa_g", (xe - 40, bs["y0"], bs["z"] - 25, xe - 2, bs["y1"], bs["z"] + 5), M_["dab"], bevel=1.5)
        box("R06_blat_zloz", (xe - 36, bs["y0"], bs["z"] - 475, xe - 8, bs["y1"], bs["z"] - 26), M_["dab_blat"], bevel=2.0)

    # Elegancki reling ze stali szczotkowanej na koszule (h = +175 cm) + 3 drewniane wieszaki i miękko rzeźbiona koszula z fałdami!
    rz = bs["reling_z"]
    walec("Reling_kosz", (xe - 165, rz), 10, bs["y0"] + 45, bs["y1"] - 45, M_["stal"], os_="y", seg=24)
    for ry in (bs["y0"] + 55, bs["y1"] - 55):
        walec(f"Reling_k_wsp_{ry:.0f}", (ry, rz), 8, xe - 170, xe + 2, M_["stal"], os_="x", seg=18)
        walec(f"Reling_k_roz_{ry:.0f}", (ry, rz), 22, xe - 8, xe + 2, M_["stal"], os_="x", seg=24)

    def _koszula_faldowana(nm, xc, yc, z_top, dl, mat):
        """Miękka, naturalnie pofałdowana koszula z zaokrąglonymi ramionami na wieszaku (ZERO pudełek!)."""
        me = bpy.data.meshes.new(nm)
        bm = bmesh.new()
        nx, nz = 22, 24
        grid = []
        for iz in range(nz + 1):
            t = iz / nz  # 0 = góra (ramiona), 1 = dół
            z = z_top - t * dl
            # Profil szerokości: wąska szyja → ramiona → lekko rozkloszowany dół
            w_half = 175 * (0.35 + 0.65 * math.sin(min(1.0, t * 4.5) * math.pi / 2.0)) * (1.0 + 0.08 * t)
            row = []
            for ix in range(nx + 1):
                u = (ix / nx) * 2.0 - 1.0  # -1..+1
                x = xc + u * w_half
                # Miękkie fałdy tkaniny i pełniejsza objętość w torsie
                fold = (11.0 * math.sin(u * math.pi * 2.5 + 0.4) + 5.0 * math.cos(u * math.pi * 4.5)) * (0.25 + 0.75 * t)
                y = yc + fold + 16.0 * (1.0 - u * u) * (1.0 - 0.4 * t)
                row.append(bm.verts.new((x * MM, y * MM, z * MM)))
            grid.append(row)
        for iz in range(nz):
            for ix in range(nx):
                bm.faces.new([grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]])
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(nm, me)
        bpy.context.collection.objects.link(o)
        o.data.materials.append(mat)
        sol = o.modifiers.new("Grub", "SOLIDIFY")
        sol.thickness = 0.018
        sol.offset = -0.5
        sd = o.modifiers.new("Smooth", "SUBSURF")
        sd.levels = sd.render_levels = 2
        _wygladz(o)

    for idx, (ky, kmat, ma_kosz) in enumerate([
        (bs["y1"] - 190, M_["tkanina_j"], True),
        (bs["y1"] - 285, M_["tkanina_b"], True),
        (bs["y1"] - 395, M_["dab"], False),
        (bs["y1"] - 445, M_["dab"], False),
    ]):
        rura_krzywa(f"Wieszak_{idx}", [(xe - 165, ky, rz + 14), (xe - 165, ky, rz - 44), (xe - 335, ky, rz - 102), (xe - 15, ky, rz - 102), (xe - 165, ky, rz - 44)], 5.5, M_["dab"])
        if ma_kosz:
            _koszula_faldowana(f"Koszula_{idx}", xe - 175, ky, rz - 95, 560, kmat)


# ====================================================================== 6. Ściana południowa: Rozdzielnica RPral (Hager Univers 900×2000×250!)
def rozdzielnica_rpral(M_, tryb):
    rp = D.RPRAL
    otw_rp = tryb == "otwarta_rpral"
    x0, x1, y0, y1 = rp["x0"], rp["x1"], rp["y0"], rp["y1"]

    # Obudowa meblowa zlicowana do sufitu (+280 cm) z cokołem +30 cm oraz dolną i górną kratką wentylacji!
    box("RPral_bok_W", (x0, y0, 0, x0 + 20, y1, D.H - 4), M_["kaszmir"], bevel=1.0)
    box("RPral_bok_E", (x1 - 20, y0, 0, x1, y1, D.H - 4), M_["kaszmir"], bevel=1.0)
    box("RPral_cokol", (x0 + 20, y0, 0, x1 - 20, y1, rp["z_szafa0"]), M_["kaszmir"], bevel=1.0)
    box("RPral_nadst", (x0 + 20, y0, rp["z_szafa1"], x1 - 20, y1, D.H - 4), M_["kaszmir"], bevel=1.0)
    # Dolna i górna kratka wentylacji grawitacyjnej (stal szczotkowana + ciemne żaluzje)
    for kn, kz0, kz1 in (("dol", 115, 205), ("gora", 2520, 2610)):
        box(f"RPral_kratka_r_{kn}", (x0 + 110, y1 - 8, kz0, x1 - 110, y1 + 4, kz1), M_["stal"], bevel=1.5)
        for sl in range(4):
            sz = kz0 + 14 + sl * 19
            box(f"RPral_kratka_l_{kn}_{sl}", (x0 + 125, y1 - 10, sz, x1 - 125, y1 + 6, sz + 7), M_["stal_c"], bevel=0.5)

    # Wnętrze stalowej szafy Hager Univers (+300..+2300 mm) — 6 szczegółowych szyn DIN!
    box("Hager_plecy", (x0 + 24, y0 + 14, rp["z_szafa0"] + 12, x1 - 24, y0 + 26, rp["z_szafa1"] - 12), M_["din_szafa"], bevel=0)
    # Pionowe kanały grzebieniowe po bokach
    box("Hager_kan_W", (x0 + 36, y0 + 26, rp["z_szafa0"] + 50, x0 + 82, y0 + 95, rp["z_szafa1"] - 50), M_["din_kanal"], bevel=1.0)
    box("Hager_kan_E", (x1 - 82, y0 + 26, rp["z_szafa0"] + 50, x1 - 36, y0 + 95, rp["z_szafa1"] - 50), M_["din_kanal"], bevel=1.0)

    # 6 poziomych szyn DIN + kanały poziome + rzeczywiste moduły!
    szyny_z = [2120, 1820, 1520, 1220, 920, 560]
    for si, sz in enumerate(szyny_z):
        box(f"DIN_szyna_{si}", (x0 + 86, y0 + 26, sz - 18, x1 - 86, y0 + 42, sz + 18), M_["stal"], bevel=0.5)
        box(f"DIN_kanal_{si}", (x0 + 86, y0 + 26, sz + 75, x1 - 86, y0 + 88, sz + 115), M_["din_kanal"], bevel=1.0)

    # Szyna 1 (2120): FR (3P czerw.) + SPD T2 (4P czerw.) + 2× RCD A (nieb.) + 16× MCB (białe z dźwigienkami)
    cx = x0 + 95
    for idx, (mw, mat_a, dzw) in enumerate([
        (54, M_["mcb_czerw"], M_["mcb_czerw"]),  # FR
        (72, M_["mcb_czerw"], M_["mcb_bialy"]),  # SPD
        (36, M_["mcb_nieb"],  M_["mcb_nieb"]),   # RCD 1
        (36, M_["mcb_nieb"],  M_["mcb_nieb"]),   # RCD 2
    ] + [(18, M_["mcb_bialy"], M_["mcb_nieb"] if i % 4 == 0 else M_["stal_c"]) for i in range(18)]):
        if cx + mw > x1 - 95:
            break
        box(f"S1_ap_{idx}", (cx + 1, y0 + 42, 2075, cx + mw - 1, y0 + 112, 2165), mat_a, bevel=1.2)
        box(f"S1_dzw_{idx}", (cx + 4, y0 + 112, 2110, cx + mw - 4, y0 + 124, 2126), dzw, bevel=0.8)
        cx += mw

    # Szyny 2, 3, 4 (1820, 1520, 1220): 3× BoneIO ESP 32x10A (szer. 220 mm z OLED!) + SW-DIN / GW-RS485 / K-B2!
    for si, (sz, ext_nm, ext_mat) in enumerate([
        (1820, "SW_DIN", M_["stal_c"]),
        (1520, "GW_RS485", M_["mcb_nieb"]),
        (1220, "Stycznik_KB2", M_["mcb_bialy"]),
    ]):
        bx0 = x0 + 105
        box(f"BoneIO_IO{si+1}", (bx0, y0 + 42, sz - 52, bx0 + 235, y0 + 116, sz + 52), M_["boneio"], bevel=2.0)
        box(f"BoneIO_OLED_{si+1}", (bx0 + 32, y0 + 116, sz - 14, bx0 + 82, y0 + 119, sz + 18), M_["oled"], bevel=0)
        box(f"BoneIO_LED_{si+1}", (bx0 + 195, y0 + 116, sz + 22, bx0 + 207, y0 + 119, sz + 30), M_["led_ziel"], bevel=0)
        box(f"Aux_{ext_nm}", (bx0 + 265, y0 + 42, sz - 48, bx0 + 385, y0 + 118, sz + 48), ext_mat, bevel=2.0)
        # Rezerwa na szynie DIN (puste zaślepione pole ≥30%!)

    # Szyna 5 (920): 2× BoneIO PWM 8CH + Shelly Pro Dimmer 2PM + rezerwa!
    for pi, px in enumerate((x0 + 105, x0 + 280)):
        box(f"BoneIO_PWM{pi+1}", (px, y0 + 42, 872, px + 150, y0 + 114, 968), M_["boneio"], bevel=2.0)
        box(f"PWM_LED_{pi+1}", (px + 122, y0 + 114, 938, px + 134, y0 + 117, 946), M_["led_ziel"], bevel=0)
    box("Shelly_DIM1", (x0 + 455, y0 + 42, 875, x0 + 495, y0 + 112, 965), M_["mcb_nieb"], bevel=1.5)

    # Szyna 6 (560): Zasilacz Mean Well 24V 10A + DC-UPS + czarny akumulator 7Ah + listwy zaciskowe WAGO!
    box("PS24_MeanWell", (x0 + 105, y0 + 42, 495, x0 + 225, y0 + 152, 625), M_["stal"], bevel=2.0)
    box("DC_UPS", (x0 + 245, y0 + 42, 505, x0 + 325, y0 + 142, 615), M_["stal_c"], bevel=2.0)
    box("Aku_7Ah", (x0 + 355, y0 + 42, 440, x0 + 506, y0 + 140, 595), M_["agd_czern"], bevel=3.0)
    for wk in range(20):
        wx = x0 + 545 + wk * 12
        if wx < x1 - 95:
            box(f"Wago_{wk}", (wx, y0 + 42, 535, wx + 10, y0 + 98, 585), M_["din_kanal"] if wk % 3 else M_["mcb_nieb"], bevel=0.5)

    # Drzwi rewizyjne zabudowy RPral (2 skrzydła po 430 mm) — otwarte szeroko w kadrze 03d (100° L / 135° P)!
    if otw_rp:
        dw = box("RPral_drzwi_W_otw", (0, 0, rp["z_szafa0"] + 2, 20, rp["skrzydlo_w"], rp["z_szafa1"] - 2), M_["kaszmir"], bevel=1.5)
        dw.location = Vector((x0 * MM, y1 * MM, 0))
        dw.rotation_euler = (0, 0, math.radians(8))
        de = box("RPral_drzwi_E_otw", (-20, 0, rp["z_szafa0"] + 2, 0, rp["skrzydlo_w"], rp["z_szafa1"] - 2), M_["kaszmir"], bevel=1.5)
        de.location = Vector((x1 * MM, y1 * MM, 0))
        de.rotation_euler = (0, 0, math.radians(-45))
    else:
        xm = (x0 + x1) / 2.0
        box("RPral_drzwi_W_zam", (x0 + 2, y1 - 18, rp["z_szafa0"] + 2, xm - 2, y1, rp["z_szafa1"] - 2), M_["kaszmir"], bevel=1.5)
        box("RPral_drzwi_E_zam", (xm + 2, y1 - 18, rp["z_szafa0"] + 2, x1 - 2, y1, rp["z_szafa1"] - 2), M_["kaszmir"], bevel=1.5)


# ====================================================================== 7. Oprawy sufitowe, wywiew W-1.03 i osprzęt ścienny
def osprzet_i_sufit(M_):
    # 2 natynkowe minimalistyczne oprawy sufitowe LED IP44 (h = 2800 mm!)
    for oid in ("Pr1a", "Pr1b"):
        p = D.PUNKTY_EL[oid]
        walec(f"Op_{oid}_korp", (p["x"], p["y"]), 115, D.H - 36, D.H, M_["osprzet"], os_="z", seg=36)
        walec(f"Op_{oid}_klosz", (p["x"], p["y"]), 104, D.H - 38, D.H - 34, M_["led_op"], os_="z", seg=36)

    # Czujnik obecności CZ1 + wywiew W-1.03 na suficie
    cz = D.PUNKTY_EL["CZ1"]
    walec("CZ1_korp", (cz["x"], cz["y"]), 38, D.H - 16, D.H, M_["osprzet"], os_="z", seg=24)
    walec("W103_anem", (D.WENT["x"], D.WENT["y"]), 88, D.H - 14, D.H, M_["osprzet"], os_="z", seg=32)

    # Gniazdo podwójne IP44 GN6 nad blatem (ściana W)
    gn6 = D.PUNKTY_EL["GN6"]
    box("GN6_ramka", (D.XW_G + 6, gn6["y"] - 78, gn6["z"] - 42, D.XW_G + 18, gn6["y"] + 78, gn6["z"] + 42), M_["osprzet"], bevel=1.5)

    # Gniazdo żelazka GN54 + czujniki TS03/TH01 na ścianie E (przedścianka GK)
    gn54 = D.PUNKTY_EL["GN54"]
    box("GN54_ramka", (D.XE_G - 12, gn54["y"] - 42, gn54["z"] - 42, D.XE_G + 2, gn54["y"] + 42, gn54["z"] + 42), M_["osprzet"], bevel=1.5)
    for pid in ("TS03", "TH01"):
        p = D.PUNKTY_EL[pid]
        box(f"{pid}_ramka", (D.XE_G - 10, p["y"] - 36, p["z"] - 36, D.XE_G + 2, p["y"] + 36, p["z"] + 36), M_["osprzet"], bevel=1.5)

    # Przycisk 2-klawiszowy KL-1.03 przy drzwiach (bok obudowy RPral)
    kl = D.PUNKTY_EL["KL-1.03"]
    box("KL103_ramka", (kl["x"] - 10, kl["y"] - 42, kl["z"] - 42, kl["x"] + 8, kl["y"] + 42, kl["z"] + 42), M_["osprzet"], bevel=1.5)


# ====================================================================== 8. Światło i kadry
def swiat(pora):
    w = bpy.context.scene.world or bpy.data.worlds.new("Swiat")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    if pora == "dzien":
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(str(HDRI / "forest.exr"), check_existing=True)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(265))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], env.inputs["Vector"])
        nt.links.new(env.outputs[0], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.6
    else:
        bg.inputs["Color"].default_value = (0.015, 0.025, 0.045, 1.0)
        bg.inputs["Strength"].default_value = 0.25
    nt.links.new(bg.outputs[0], out.inputs[0])


def swiatla(pora, tryb):
    col = bpy.context.collection

    def area(nm, loc, tgt, sx, sy, e, kol=temp(3000), portal=False):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy = e
        ld.shape = "RECTANGLE"
        ld.size = sx * MM
        ld.size_y = sy * MM
        ld.color = kol
        if portal:
            ld.cycles.is_portal = True
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = Vector([v * MM for v in loc])
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()

    ok = D.OKNO
    r04 = D.MODULY_W["R04"]
    # Zawsze włączony dyskretny LED roboczy nad zlewem (mocniejszy wieczorem!)
    area("Sw_Pr_LED", (D.XW_G + 295, (r04["y0"] + r04["y1"]) / 2.0, r04["z_szafka_g0"] - 14),
         (D.XW_G + 295, (r04["y0"] + r04["y1"]) / 2.0, 900), 840, 28, 18.0 if pora == "wieczor" else 8.0, temp(3000))

    if pora == "dzien":
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy = 3.5
        d.angle = math.radians(2.5)
        d.color = temp(5500)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        o.rotation_euler = Vector((0.35, 0.85, 0.42)).to_track_quat("Z", "Y").to_euler()
        area("Portal_O3", ((ok["x0"] + ok["x1"]) / 2.0, D.YN_G + 210, 1150),
             ((ok["x0"] + ok["x1"]) / 2.0, D.YS_G, 1150), 780, 2240, 1.0, portal=True)
        area("Dyfuzja_O3", ((ok["x0"] + ok["x1"]) / 2.0, D.YN_G + 20, 1200),
             ((ok["x0"] + ok["x1"]) / 2.0, D.YS_G, 1100), 720, 2100, 115.0, temp(5500))
        # Łagodne doświetlenie sufitowe w trybach technicznych (serwis RPral/otwarte szafy), żeby detale były krystalicznie czytelne
        if tryb in ("otwarta_rpral", "otwarte_szafy"):
            for oid in ("Pr1a", "Pr1b"):
                p = D.PUNKTY_EL[oid]
                area(f"Sw_aux_{oid}", (p["x"], p["y"], D.H - 45), (p["x"], p["y"], 0), 220, 220, 32.0, temp(3500))
    else:
        # Scena wieczorna: 2 główne oprawy sufitowe Pr1a i Pr1b + LED podszafkowy!
        for oid in ("Pr1a", "Pr1b"):
            p = D.PUNKTY_EL[oid]
            area(f"Sw_{oid}", (p["x"], p["y"], D.H - 44), (p["x"], p["y"], 0), 230, 230, 56.0, temp(3000))


# 5 kadrów pralni 1.03 (oko, cel, ogniskowa, pora, tryb, EV_delta)
KADRY = {
    "03a_Pralnia_Widok_Ogolny_Dzien":        ((13180, -8120, 1420), (12560, -5150, 1260), 22, "dzien",   "zamknieta",     0.15),
    "03b_Pralnia_Otwarte_Szafy_Zsyp_Dzien":  ((13350, -7680, 1340), (12040, -6720, 1180), 21, "dzien",   "otwarte_szafy", 0.25),
    "03c_Pralnia_Otwarta_CO02_Blat_Wieczor": ((12420, -7720, 1180), (13520, -6180, 960),  24, "wieczor", "otwarte_co",    0.15),
    "03d_Pralnia_Otwarta_RPral_Serwis":      ((12850, -7220, 1280), (12150, -8180, 1280), 18, "dzien",   "otwarta_rpral", 0.30),
    "03e_Pralnia_Strefa_Zlewu_Detal_Wieczor":((13340, -6680, 1280), (11980, -5520, 1120), 28, "wieczor", "zamknieta",     0.10),
}
EV = {"dzien": -0.25, "wieczor": 0.15}
BALANS = {"dzien": (5600, 0.0), "wieczor": (4600, 0.0)}


def scena(pora, tryb):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        cp = bpy.context.preferences.addons["cycles"].preferences
        cp.compute_device_type = "CUDA"
        cp.get_devices()
        for dev in cp.devices:
            dev.use = dev.type == "CUDA"
        sc.cycles.device = "GPU"
    except Exception:
        pass
    M_ = materialy(pora)
    powloka(M_, tryb)
    zabudowa_zachodnia(M_, tryb)
    sciana_wschodnia_tech(M_, tryb)
    rozdzielnica_rpral(M_, tryb)
    osprzet_i_sufit(M_)
    swiat(pora)
    swiatla(pora, tryb)
    return sc


def render(nazwa, spp, szer):
    oko, cel, f, pora, tryb, dev = KADRY[nazwa]
    sc = scena(pora, tryb)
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

    OUT103.mkdir(parents=True, exist_ok=True)
    r.image_settings.file_format = "PNG"
    r.filepath = str(OUT103 / f"{nazwa}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 115
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
