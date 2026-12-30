# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D Pralni 1.03 — WERSJA 2 (Standard PBR 2K + Poly Haven 3D + AO, Blender 5.2 LTS Cycles CUDA).

Zgodne ze zaktualizowanym skillem `wizualizacje-architektoniczne` oraz SSOT `pral_dane.py` (W2):
  - Prawdziwe mapy PBR 2K z Poly Haven (`oak_veneer_01`) + zieleń 3D za oknem (`tree_small_02`, `shrub_04`)!
  - Ambient Occlusion w materiałach dla naturalnych cieni kontaktowych, uszczelki EPDM w oknie, brak przepaleń.
  - ZERO zlewu; na czystej ścianie E (SW11) WYŁĄCZNIE 2 gniazdka (GN54 przy drzwiach i GN6 przy oknie/desce!).
  - Ściana W (od wejścia S → okno N):
      1. R-TECH (95×28 cm): pionowa szafa techniczna — dół CO02 (12 obw.+LS02), przegroda wodoodporna, góra RPral (5 szyn DIN).
      2. R02 (95×64 cm): blat do składania z koszem i pofałdowanym praniem pod zsypem WK-01 Ø300, rozkładana suszarka
         ścienna po lewej od zsypu, 4 wysuwane kosze pod blatem (Kolorowe, Białe, Czarne, Sportowe).
      3. R01 (127×66 cm): pralka + suszarka Bosch Serie 8 OBOK SIEBIE na podwyższeniu +45 cm na 2 niezależnych
         wysuwnych stelażach serwisowych 150 kg (w kadrze 03c pralka wysunięta na szynach!) + szafki wiszące do +280 z LED.
      4. R00/R07: pion KS1 + otwarte dębowe półki 31,5 cm przy oknie O3-1.03 z ręcznikami i akcesoriami.
  - Wiecznie rozłożona, wyprofilowana deska do prasowania z żelazkiem podłączonym do GN6 w świetle okna O3-1.03!

Uruchomienie:
  blender.exe -b --factory-startup -P render_pralnia.py -- [kadr ...] [--s 140] [--w 1920]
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
POLYHAVEN = ROOT / "Srodowisko" / "biblioteka" / "zewnetrzne" / "polyhaven"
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


# ====================================================================== 1. Materiały PBR 2K + Ambient Occlusion!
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

    def z_ao(self, kol_sock, sila=0.22, dyst=0.20):
        """Wplata subtelny Ambient Occlusion dla realistycznych cieni kontaktowych w narożnikach i szczelinach."""
        ao = self.n("ShaderNodeAmbientOcclusion", samples=8)
        ao.inputs["Distance"].default_value = dyst
        self.l(kol_sock, ao.inputs["Color"])
        mix = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        mix.inputs[0].default_value = sila
        self.l(kol_sock, mix.inputs[6])
        self.l(ao.outputs["AO"], mix.inputs[7])
        return mix.outputs[2]

    def bsdf(self, kol=None, rgb=(1, 1, 1), szorst=0.5, szorst_sock=None, met=0.0, wyp=None, wyp_s=0.1, wyp_d=0.001, normal_sock=None, powl=0.0, ao_s=0.18):
        b = self.n("ShaderNodeBsdfPrincipled")
        b.inputs["Metallic"].default_value = met
        if szorst_sock is not None:
            self.l(szorst_sock, b.inputs["Roughness"])
        else:
            b.inputs["Roughness"].default_value = szorst
        if kol is not None:
            k_out = self.z_ao(kol, sila=ao_s) if ao_s > 0 else kol
            self.l(k_out, b.inputs["Base Color"])
        else:
            if ao_s > 0:
                ao = self.n("ShaderNodeAmbientOcclusion", samples=8)
                ao.inputs["Distance"].default_value = 0.20
                mix = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
                mix.inputs[0].default_value = ao_s
                mix.inputs[6].default_value = (*rgb, 1)
                self.l(ao.outputs["AO"], mix.inputs[7])
                self.l(mix.outputs[2], b.inputs["Base Color"])
            else:
                b.inputs["Base Color"].default_value = (*rgb, 1)
        if powl:
            b.inputs["Coat Weight"].default_value = powl
            b.inputs["Coat Roughness"].default_value = 0.08
        if normal_sock is not None:
            self.l(normal_sock, b.inputs["Normal"])
        elif wyp is not None:
            u = self.n("ShaderNodeBump")
            u.inputs["Strength"].default_value = wyp_s
            u.inputs["Distance"].default_value = wyp_d
            self.l(wyp, u.inputs["Height"])
            self.l(u.outputs[0], b.inputs["Normal"])
        self.l(b.outputs[0], self.out.inputs[0])
        return b


def dab_pbr_2k(nazwa, jasnosc=1.05, nasyc=0.92, obrot=(0, 0, 0), skala=(1.2, 1.2, 1.2)):
    """Prawdziwy materiał dębu z map PBR 2K Poly Haven (Diffuse + Normal + Roughness + AO)."""
    oak_dir = POLYHAVEN / "oak_veneer_01"
    m = M(nazwa)
    tc = m.n("ShaderNodeTexCoord")
    mp = m.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = skala
    mp.inputs["Rotation"].default_value = obrot
    m.l(tc.outputs["Object"], mp.inputs["Vector"])

    def _img(fname, cs="sRGB"):
        t = m.n("ShaderNodeTexImage", projection="BOX", projection_blend=0.18)
        im = bpy.data.images.load(str(oak_dir / fname), check_existing=True)
        im.colorspace_settings.name = cs
        t.image = im
        m.l(mp.outputs[0], t.inputs["Vector"])
        return t.outputs["Color"]

    diff = _img("oak_veneer_01_diff_2k.jpg", "sRGB")
    hsv = m.n("ShaderNodeHueSaturation")
    hsv.inputs["Value"].default_value = jasnosc
    hsv.inputs["Saturation"].default_value = nasyc
    m.l(diff, hsv.inputs["Color"])

    rough = _img("oak_veneer_01_rough_2k.jpg", "Non-Color")
    r_map = m.n("ShaderNodeMapRange")
    r_map.inputs["To Min"].default_value = 0.28
    r_map.inputs["To Max"].default_value = 0.56
    m.l(rough, r_map.inputs["Value"])

    nor_c = _img("oak_veneer_01_nor_gl_2k.jpg", "Non-Color")
    nor = m.n("ShaderNodeNormalMap")
    nor.inputs["Strength"].default_value = 0.35
    m.l(nor_c, nor.inputs["Color"])

    m.bsdf(kol=hsv.outputs[0], szorst_sock=r_map.outputs[0], normal_sock=nor.outputs[0], powl=0.08, ao_s=0.22)
    return m.m


def gres_posadzka(nazwa, hx_jasny, hx_ciemny, hx_fuga):
    m = M(nazwa)
    w = m.poz((1, 1, 1))
    br = m.n("ShaderNodeTexBrick", offset=0.0, squash=1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.60
    br.inputs["Row Height"].default_value = 1.20
    br.inputs["Mortar Size"].default_value = 0.0028
    br.inputs["Mortar Smooth"].default_value = 0.12
    br.inputs["Color1"].default_value = (*lin(hx_jasny), 1)
    br.inputs["Color2"].default_value = (*lin(hx_ciemny), 1)
    br.inputs["Mortar"].default_value = (*lin(hx_fuga), 1)
    m.l(w, br.inputs["Vector"])
    sz = m.szum(m.poz((2.8, 2.8, 2.8)), 3.2, 6, 0.55)
    mix = m.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mix.inputs[0].default_value = 0.14
    m.l(br.outputs["Color"], mix.inputs[6])
    m.l(m.rampa(sz, [(0.2, (0.85, 0.85, 0.85)), (0.8, (1.0, 1.0, 1.0))]), mix.inputs[7])
    # Zróżnicowana chropowatość: matowa fuga (0.78) vs satynowy gres (0.34..0.44)
    rm = m.n("ShaderNodeMix", data_type="FLOAT")
    rm.inputs[2].default_value = 0.36
    rm.inputs[3].default_value = 0.78
    m.l(br.outputs["Fac"], rm.inputs[0])
    m.bsdf(kol=mix.outputs[2], szorst_sock=rm.outputs[0], wyp=br.outputs["Fac"], wyp_s=0.22, wyp_d=0.0018, ao_s=0.20)
    return m.m


def tynk_pbr(nazwa, hx, szorst=0.72):
    m = M(nazwa)
    sz = m.szum(m.poz((5, 5, 5)), 14.0, 5, 0.60)
    kol = m.rampa(sz, [(0.15, mnoz_c(lin(hx), 0.96)), (0.85, lin(hx))])
    m.bsdf(kol=kol, szorst=szorst, wyp=sz, wyp_s=0.04, wyp_d=0.0006, ao_s=0.24)
    return m.m


def tkanina_pbr(nazwa, hx, skala=160.0):
    """Tkanina z widocznym mikro-splotem (bump + wysoka chropowatość + miękkie AO)."""
    m = M(nazwa)
    w = m.poz((skala, skala, skala))
    wx = m.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
    wx.inputs["Scale"].default_value = 1.0
    wy = m.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Y")
    wy.inputs["Scale"].default_value = 1.0
    m.l(w, wx.inputs["Vector"])
    m.l(w, wy.inputs["Vector"])
    spl = m.n("ShaderNodeMix", data_type="FLOAT")
    spl.inputs[0].default_value = 0.5
    m.l(wx.outputs[0], spl.inputs[2])
    m.l(wy.outputs[0], spl.inputs[3])
    kol = m.rampa(spl.outputs[0], [(0.1, mnoz_c(lin(hx), 0.90)), (0.9, lin(hx))])
    m.bsdf(kol=kol, szorst=0.88, wyp=spl.outputs[0], wyp_s=0.14, wyp_d=0.0008, ao_s=0.28)
    return m.m


def metal_szczotk(nazwa, hx="BFC4C7", szorst=0.24):
    m = M(nazwa)
    w = m.poz((2, 42, 2))
    sz = m.szum(w, 9.0, 3, 0.45)
    m.bsdf(rgb=lin(hx), szorst=szorst, met=0.95, wyp=sz, wyp_s=0.035, wyp_d=0.0003, ao_s=0.15)
    return m.m


def szklo_pbr(nazwa, ior=1.48, rough=0.02, kol=(0.95, 0.97, 0.96), trans=0.92):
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


def trawa_pbr(nazwa):
    """Naturalna, wieloskalowa nawierzchnia ogrodu (trawa/ziemia + silny bump — ZERO gładkiego zielonego prostokąta!)."""
    m = M(nazwa)
    sz1 = m.szum(m.poz((3.5, 3.5, 3.5)), 2.2, 8, 0.72)
    sz2 = m.szum(m.poz((28.0, 28.0, 28.0)), 6.0, 10, 0.80)
    mix = m.n("ShaderNodeMix", data_type="FLOAT")
    mix.inputs[0].default_value = 0.45
    m.l(sz1, mix.inputs[2])
    m.l(sz2, mix.inputs[3])
    kol = m.rampa(mix.outputs[0], [
        (0.18, lin("2D3F1E")),
        (0.45, lin("435B2B")),
        (0.72, lin("5B7238")),
        (0.92, lin("736B42")),
    ])
    m.bsdf(kol=kol, szorst=0.92, wyp=sz2, wyp_s=0.65, wyp_d=0.018, ao_s=0.30)
    return m.m


def prosty(nazwa, hx, szorst=0.45, met=0.0, powl=0.0, ao_s=0.18):
    m = M(nazwa)
    m.bsdf(rgb=lin(hx), szorst=szorst, met=met, powl=powl, ao_s=ao_s)
    return m.m


def materialy(pora):
    sw_led = pora == "wieczor"
    return {
        "gres": gres_posadzka("Gres_P1", "DFD7CA", "D5CCBE", "B8AFA0"),
        "tynk": tynk_pbr("Tynk_103", "EAE6DE", 0.72),
        "sufit": tynk_pbr("Sufit_103", "F0EDE6", 0.75),
        "kaszmir": prosty("Front_Kaszmir", "D6CEC2", 0.36, powl=0.05, ao_s=0.22),
        "korpus": prosty("Korpus_Jasny", "E2DDD5", 0.44, ao_s=0.24),
        # Prawdziwe mapy PBR 2K dębu (osobne orientacje dla blatu/półek i słupków okna!)
        "dab_blat": dab_pbr_2k("Dab_Blat_2K", jasnosc=1.18, nasyc=0.88, obrot=(0, 0, math.pi / 2), skala=(0.9, 0.9, 0.9)),
        "dab_polka": dab_pbr_2k("Dab_Polka_2K", jasnosc=1.15, nasyc=0.88, obrot=(0, 0, 0), skala=(1.1, 1.1, 1.1)),
        "woodec_v": dab_pbr_2k("Woodec_V_2K", jasnosc=0.92, nasyc=0.98, obrot=(math.pi / 2, 0, 0), skala=(1.4, 1.4, 1.4)),
        "woodec_h": dab_pbr_2k("Woodec_H_2K", jasnosc=0.92, nasyc=0.98, obrot=(0, 0, 0), skala=(1.4, 1.4, 1.4)),
        "epdm": prosty("Uszczelka_EPDM", "1A1C1E", 0.58, ao_s=0.10),
        "stal": metal_szczotk("Stal_Szczotk", "C4C8CC", 0.22),
        "stal_c": metal_szczotk("Stal_Ciemna", "3E4247", 0.30),
        "chrom": metal_szczotk("Chrom_Beben", "D6DADF", 0.14),
        "agd_biel": prosty("AGD_Biel", "EEEEEC", 0.22, powl=0.25, ao_s=0.18),
        "agd_czern": prosty("AGD_Czern", "131518", 0.10, powl=0.45, ao_s=0.10),
        "guma_beben": prosty("Guma_Beben", "44484E", 0.62, ao_s=0.25),
        "szklo_o": szklo_pbr("Szklo_Okno", 1.50, 0.01, (0.96, 0.98, 0.97), 0.94),
        "szklo_agd": szklo_pbr("Szklo_AGD", 1.22, 0.05, (0.14, 0.16, 0.18), 0.82),
        "drzwi": prosty("Drzwi_Biale", "EAE6DF", 0.38, powl=0.05, ao_s=0.20),
        "osprzet": prosty("Osprzet_Bialy", "F2F0EC", 0.26, powl=0.10, ao_s=0.16),
        # Miękkie tkaniny z mikro-splotem do 4 koszy segregacyjnych i deski!
        "tk_biala": tkanina_pbr("Tkanina_Biala", "E7E3DC", 180.0),
        "tk_kolor": tkanina_pbr("Tkanina_Kolor", "B66F52", 160.0),
        "tk_czarna": tkanina_pbr("Tkanina_Czarna", "282B30", 160.0),
        "tk_sport": tkanina_pbr("Tkanina_Sport", "4A758C", 160.0),
        "tk_deska": tkanina_pbr("Pokrowiec_Deski", "D4D7DA", 220.0),
        "tk_bez": tkanina_pbr("Tkanina_Bez", "CFC3B2", 170.0),
        "kosz_plec": tkanina_pbr("Kosz_Plecionka", "B8A58C", 65.0),
        "kosz_siatka": prosty("Kosz_Siatka", "3A3E44", 0.42, met=0.65, ao_s=0.25),
        "woda_zb": szklo_pbr("Zbiornik_Zelazko", 1.44, 0.05, (0.55, 0.78, 0.92), 0.85),
        "trawa": trawa_pbr("Trawnik_Zewn"),
        "zwir": tynk_pbr("Zwir_Opaska", "B7B0A4", 0.90),
        "plot_drewno": dab_pbr_2k("Plot_Ogrod_2K", jasnosc=0.62, nasyc=0.72, obrot=(0, 0, 0), skala=(0.8, 0.8, 0.8)),
        "rura_pex_c": prosty("PEX_Czerw", "BD382A", 0.34, ao_s=0.15),
        "rura_pex_n": prosty("PEX_Nieb", "29679B", 0.34, ao_s=0.15),
        "silownik": prosty("Silownik_Bialy", "E8E8E4", 0.32, ao_s=0.20),
        "din_szafa": prosty("Hager_Biel", "E4E6E8", 0.36, met=0.15, ao_s=0.22),
        "din_kanal": prosty("Kanal_Szary", "707780", 0.44, ao_s=0.22),
        "mcb_bialy": prosty("MCB_Bialy", "ECECE8", 0.32, ao_s=0.18),
        "mcb_nieb": prosty("MCB_Nieb", "1C589E", 0.32, ao_s=0.15),
        "mcb_czerw": prosty("MCB_Czerw", "BF2820", 0.32, ao_s=0.15),
        "boneio": prosty("BoneIO_Czarny", "1B1E22", 0.28, ao_s=0.15),
        "oled": emisja_pbr("OLED_Ekran", 7200, 2.8),
        "led_ziel": emisja_pbr("LED_Zielony", 5200, 3.5),
        "led_pr": emisja_pbr("LED_Pr", 3000, 12.0 if sw_led else 4.0),
        "led_op": emisja_pbr("LED_Oprawa", 3000, 14.0 if sw_led else 0.0) if sw_led else prosty("Oprawa_Off", "ECEAE5", 0.34),
        "but_bursz": prosty("Butelka_Burszt", "844820", 0.16, powl=0.45),
        "but_biala": prosty("Butelka_Biala", "E8E6E0", 0.28, powl=0.18),
        "but_ziel": prosty("Butelka_Mietowa", "6F8F82", 0.28, powl=0.18),
    }


# ====================================================================== 2. Prymitywy i rzeźbione tkaniny / zieleń 3D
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


def walec(nm, os_xy, r, a0, a1, mat, os_="z", seg=32, r2=None):
    me = bpy.data.meshes.new(nm)
    bm = bmesh.new()
    dl = abs(a1 - a0) * MM
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r * MM, radius2=(r2 if r2 is not None else r) * MM, depth=dl)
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
    cu.bevel_resolution = 5
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, c in zip(sp.points, pts):
        p.co = (c[0] * MM, c[1] * MM, c[2] * MM, 1.0)
    o = bpy.data.objects.new(nm, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def sterta_ubran(nm, xc, yc, z0, rx, ry, h, mat, seed=0):
    """Miękka, pofałdowana sterta prania (bmesh + Subsurf — ZERO kanciastych pudełek!)."""
    me = bpy.data.meshes.new(nm)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=14, radius=1.0)
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        fald = 1.0 + 0.14 * math.sin(ang * 3.0 + seed) + 0.08 * math.cos(ang * 5.0 - seed * 1.7)
        vz = max(-0.2, v.co.z)
        v.co.x = (xc + v.co.x * rx * fald) * MM
        v.co.y = (yc + v.co.y * ry * fald) * MM
        v.co.z = (z0 + (vz + 0.2) / 1.2 * h * (0.85 + 0.15 * math.sin(ang * 2.0 + seed))) * MM
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nm, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    sd = o.modifiers.new("Smooth", "SUBSURF")
    sd.levels = sd.render_levels = 2
    _wygladz(o)


def tkanina_przewieszona(nm, x0, x1, y_pret, z_pret, dl, mat, seed=0):
    """Naturalnie przewieszona ściereczka/ubranie przez pręt suszarki (miękkie fałdy z obu stron!)."""
    me = bpy.data.meshes.new(nm)
    bm = bmesh.new()
    nx, nu = 16, 20
    grid = []
    for iu in range(nu + 1):
        s = (iu / nu) * 2.0 - 1.0  # -1 (tył dół) .. 0 (góra pręta) .. +1 (przód dół)
        row = []
        for ix in range(nx + 1):
            tx = ix / nx
            x = x0 + tx * (x1 - x0)
            if abs(s) < 0.12:
                a = (s / 0.12) * math.pi * 0.5
                y = y_pret + 14.0 * math.sin(a)
                z = z_pret + 14.0 * math.cos(a)
            else:
                dt = (abs(s) - 0.12) / 0.88
                fold = (8.5 * math.sin(tx * math.pi * 3.0 + seed) + 4.0 * math.cos(tx * math.pi * 5.0)) * dt
                y = y_pret + (14.0 if s > 0 else -14.0) + fold
                z = z_pret - dt * dl
            row.append(bm.verts.new((x * MM, y * MM, z * MM)))
        grid.append(row)
    for iu in range(nu):
        for ix in range(nx):
            bm.faces.new([grid[iu][ix], grid[iu][ix + 1], grid[iu + 1][ix + 1], grid[iu + 1][ix]])
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nm, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(mat)
    sol = o.modifiers.new("Grub", "SOLIDIFY")
    sol.thickness = 0.004
    sd = o.modifiers.new("Smooth", "SUBSURF")
    sd.levels = sd.render_levels = 2
    _wygladz(o)


def wstaw_zielen_za_oknem(M_):
    """Importuje prawdziwą zieleń 3D CC0 z Poly Haven (tree_small_02 + gęste krzewy shrub_04) + opaskę i ogrodzenie!"""
    # Opaska żwirowa przy ścianie budynku + wieloskalowy trawnik + drewniane ogrodzenie w głębi ogrodu
    box("Opaska_zwir", (10500, -4680, -140, 16500, -3950, -90), M_["zwir"], bevel=0)
    box("Trawnik_ogrod", (8000, -4000, -180, 18000, 4500, -110), M_["trawa"], bevel=0)
    # Poziome sztachety ogrodzenia w tle (y = -800, z = -110..1750) — naturalna głębia ogrodu!
    for fz in range(0, 1720, 165):
        box(f"Plot_deska_{fz}", (9000, -820, fz, 17500, -780, fz + 135), M_["plot_drewno"], bevel=2.0)
    for gltf_rel, loc, skala, rot_z in [
        # Gęsty pas krzewów 3D bezpośrednio przed dolną strefą okna O3-1.03 (skala 3.8..4.5 = realne krzewy ~75..95 cm!)
        ("shrub_04/shrub_04_1k.gltf",         (12550, -3650, -110), 4.1, 0.4),
        ("shrub_04/shrub_04_1k.gltf",         (13180, -3450, -110), 3.8, 1.7),
        ("shrub_04/shrub_04_1k.gltf",         (13820, -3600, -110), 4.4, 2.9),
        ("shrub_04/shrub_04_1k.gltf",         (12880, -2850, -110), 4.6, 0.9),
        ("tree_small_02/tree_small_02_1k.gltf",(13120, -2150, -110), 1.20, 0.8),
        ("tree_small_02/tree_small_02_1k.gltf",(11650, -1650, -110), 1.32, 2.5),
    ]:
        p = POLYHAVEN / gltf_rel
        if not p.exists():
            continue
        przed = set(bpy.data.objects)
        try:
            bpy.ops.import_scene.gltf(filepath=str(p))
        except Exception:
            continue
        nowe = [o for o in bpy.data.objects if o not in przed]
        korzenie = [o for o in nowe if o.parent is None]
        for o in korzenie:
            o.location = Vector((loc[0] * MM, loc[1] * MM, loc[2] * MM))
            o.scale = (skala, skala, skala)
            o.rotation_euler = (0, 0, rot_z)


# ====================================================================== 3. Powłoka pralni 1.03 W2 (BEZ przedścianki E!)
def powloka(M_):
    # Podłoga gres P1 + wpust podłogowy WP1 (kratka ze stali szczotkowanej z otworami)
    box("Podloga", (D.XW - 80, D.YS - 80, -25, D.XE + 80, D.YN + 80, 0), M_["gres"], bevel=0)
    wp = D.WPUST_WP1
    box("WP1_ramka", (wp["x"] - 68, wp["y"] - 68, 0, wp["x"] + 68, wp["y"] + 68, 2.5), M_["stal_c"], bevel=0.5)
    box("WP1_ruszt", (wp["x"] - 60, wp["y"] - 60, 1, wp["x"] + 60, wp["y"] + 60, 3.5), M_["stal"], bevel=0.5)
    for sl in range(-45, 50, 18):
        box(f"WP1_sl_{sl}", (wp["x"] + sl - 3, wp["y"] - 48, 2.5, wp["x"] + sl + 3, wp["y"] + 48, 4.2), M_["epdm"], bevel=0)

    # Sufit pełny tynkowany (+2800 mm — BEZ sufitu podwieszanego!)
    box("Sufit", (D.XW - 80, D.YS - 80, D.H, D.XE + 80, D.YN + 80, D.H + 140), M_["sufit"], bevel=0)

    # Ściana W (SW09) i CZYSTA Ściana E (SW11 — pełne 197 cm szerokości!)
    box("Sciana_W", (D.XW - 140, D.YS - 120, 0, D.XW_G, D.YN + 120, D.H), M_["tynk"], bevel=0)
    box("Sciana_E", (D.XE_G, D.YS - 120, 0, D.XE + 240, D.YN + 120, D.H), M_["tynk"], bevel=0)

    # Ściana N (SZ14) z wysokim oknem FIX O3-1.03 (12660..13460, z=0..2300) + uszczelki EPDM + wielostopniowa rama!
    ok = D.OKNO
    box("Sciana_N_W", (D.XW - 120, D.YN_G, 0, ok["x0"], D.YN_G + 260, D.H), M_["tynk"], bevel=1.0)
    box("Sciana_N_E", (ok["x1"], D.YN_G, 0, D.XE + 140, D.YN_G + 260, D.H), M_["tynk"], bevel=1.0)
    box("Sciana_N_nad", (ok["x0"], D.YN_G, ok["z1"], ok["x1"], D.YN_G + 260, D.H), M_["tynk"], bevel=1.0)
    oy0, oy1 = D.YN_G + 95, D.YN_G + 185
    r_gr = 68
    box("Okno_rama_L", (ok["x0"], oy0, r_gr, ok["x0"] + r_gr, oy1, ok["z1"] - r_gr), M_["woodec_v"], bevel=2.0)
    box("Okno_rama_P", (ok["x1"] - r_gr, oy0, r_gr, ok["x1"], oy1, ok["z1"] - r_gr), M_["woodec_v"], bevel=2.0)
    box("Okno_rama_D", (ok["x0"], oy0, 0, ok["x1"], oy1, r_gr), M_["woodec_h"], bevel=2.0)
    box("Okno_rama_G", (ok["x0"], oy0, ok["z1"] - r_gr, ok["x1"], oy1, ok["z1"]), M_["woodec_h"], bevel=2.0)
    # Czarne uszczelki EPDM na styku ramy Woodec ze szkłem!
    box("Okno_epdm_L", (ok["x0"] + r_gr - 2, oy0 + 26, r_gr, ok["x0"] + r_gr + 6, oy0 + 54, ok["z1"] - r_gr), M_["epdm"], bevel=0.5)
    box("Okno_epdm_P", (ok["x1"] - r_gr - 6, oy0 + 26, r_gr, ok["x1"] - r_gr + 2, oy0 + 54, ok["z1"] - r_gr), M_["epdm"], bevel=0.5)
    box("Okno_epdm_D", (ok["x0"] + r_gr, oy0 + 26, r_gr - 2, ok["x1"] - r_gr, oy0 + 54, r_gr + 6), M_["epdm"], bevel=0.5)
    box("Okno_epdm_G", (ok["x0"] + r_gr, oy0 + 26, ok["z1"] - r_gr - 6, ok["x1"] - r_gr, oy0 + 54, ok["z1"] - r_gr + 2), M_["epdm"], bevel=0.5)
    box("Okno_szyba", (ok["x0"] + r_gr + 4, oy0 + 36, r_gr + 4, ok["x1"] - r_gr - 4, oy0 + 44, ok["z1"] - r_gr - 4), M_["szklo_o"], bevel=0)

    # Ściana S (SW10) + drzwi D-1.03 (12620..13540)
    dr = D.DRZWI
    box("Sciana_S_W", (D.XW - 120, D.YS_G - 260, 0, dr["x0"], D.YS_G, D.H), M_["tynk"], bevel=1.0)
    box("Sciana_S_nad", (dr["x0"], D.YS_G - 260, dr["z1"], D.XE + 140, D.YS_G, D.H), M_["tynk"], bevel=1.0)
    box("Drzwi_osc_L", (dr["x0"] - 42, D.YS_G - 130, 0, dr["x0"] + 42, D.YS_G + 12, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_P", (dr["x1"] - 42, D.YS_G - 130, 0, dr["x1"] + 42, D.YS_G + 12, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_G", (dr["x0"] - 42, D.YS_G - 130, dr["z1"] - 42, dr["x1"] + 42, D.YS_G + 12, dr["z1"] + 48), M_["drzwi"], bevel=2.0)
    box("Drzwi_skrzydlo", (dr["x0"] + 44, D.YS_G - 52, 10, dr["x1"] - 44, D.YS_G - 8, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    walec("Drzwi_klam_roz", (dr["x0"] + 100, 1020), 24, D.YS_G - 8, D.YS_G + 4, M_["stal"], os_="y")
    box("Drzwi_klamka", (dr["x0"] + 90, D.YS_G + 26, 1012, dr["x0"] + 215, D.YS_G + 42, 1028), M_["stal"], bevel=3.0)
    walec("Drzwi_trz", (dr["x0"] + 100, 1020), 8, D.YS_G + 2, D.YS_G + 34, M_["stal"], os_="y")

    # Listwy przypodłogowe białe z fazą
    box("Cokol_E", (D.XE_G - 14, D.YS_G, 0, D.XE_G, D.YN_G, 78), M_["drzwi"], bevel=1.5)
    box("Cokol_N_E", (ok["x1"], D.YN_G - 14, 0, D.XE_G, D.YN_G, 78), M_["drzwi"], bevel=1.5)


# ====================================================================== 4. Szafa techniczna R-TECH (CO02 pod RPral na SW09!)
def szafa_rtech(M_, tryb):
    rt = D.RTECH
    otw = tryb == "otwarta_rtech"
    x0, x1, y0, y1 = rt["x0"], rt["x1"], rt["y0"], rt["y1"]

    # Korpus zabudowy 28 cm przy SW09 (zlicowany do sufitu +280 cm!)
    box("RTECH_bok_S", (x0, y0, 0, x1, y0 + 20, D.H - 4), M_["kaszmir"], bevel=1.2)
    box("RTECH_bok_N", (x0, y1 - 20, 0, x1, y1, D.H - 4), M_["kaszmir"], bevel=1.2)
    box("RTECH_cokol", (x0, y0 + 20, 0, x1 - 24, y1 - 20, rt["z_co0"]), M_["kaszmir"], bevel=1.0)
    box("RTECH_nadst", (x0, y0 + 20, rt["z_rp1"], x1, y1 - 20, D.H - 4), M_["kaszmir"], bevel=1.0)
    # Górna kratka wentylacji grawitacyjnej (stal szczotkowana!)
    box("RTECH_kratka_r", (x1 - 8, y0 + 130, 2530, x1 + 4, y1 - 130, 2630), M_["stal"], bevel=1.5)
    for sl in range(4):
        sz = 2545 + sl * 20
        box(f"RTECH_kratka_l_{sl}", (x1 - 10, y0 + 145, sz, x1 + 6, y1 - 145, sz + 7), M_["stal_c"], bevel=0.5)

    # Szczelna wodoodporna przegroda rozdzielająca CO02 (dół) od RPral (góra) + wlot wentylacyjny!
    box("RTECH_przegroda", (x0 + 6, y0 + 20, rt["z_przegroda0"], x1 - 4, y1 - 20, rt["z_przegroda1"]), M_["stal"], bevel=1.5)
    box("RTECH_uszczelka", (x1 - 12, y0 + 22, rt["z_przegroda0"] - 4, x1 - 4, y1 - 22, rt["z_przegroda0"] + 2), M_["epdm"], bevel=0.5)

    # DÓŁ (+20..+90 cm): 12-obwodowy rozdzielacz KAN-therm InoxFlow + listwa strefowa LS02!
    box("CO02_plecy", (x0 + 6, y0 + 35, rt["z_co0"] + 6, x0 + 18, y1 - 35, rt["z_co1"] - 6), M_["din_szafa"], bevel=0)
    xb = x0 + 105
    walec("CO02_belka_Z", (xb, 635), 20, y0 + 95, y1 - 95, M_["stal"], os_="y", seg=28)
    walec("CO02_belka_P", (xb, 485), 20, y0 + 95, y1 - 95, M_["stal"], os_="y", seg=28)
    walec("CO02_zaw_Z", (xb, 635), 24, y1 - 95, y1 - 45, M_["rura_pex_c"], os_="y", seg=20)
    walec("CO02_zaw_P", (xb, 485), 24, y1 - 95, y1 - 45, M_["rura_pex_n"], os_="y", seg=20)
    for k in range(12):
        ky = y0 + 130 + k * 60
        walec(f"CO02_rot_{k}", (xb, ky), 9, 655, 712, M_["szklo_o"], os_="z", seg=16)
        walec(f"CO02_rot_w_{k}", (xb, ky), 6, 666, 686, M_["rura_pex_c"], os_="z", seg=12)
        walec(f"CO02_rZ_{k}", (xb - 9, ky - 10), 7.5, rt["z_co0"], 615, M_["rura_pex_c"], os_="z", seg=16)
        walec(f"CO02_rP_{k}", (xb + 9, ky + 10), 7.5, rt["z_co0"], 465, M_["rura_pex_n"], os_="z", seg=16)
        walec(f"CO02_sil_{k}", (xb, ky), 17, 505, 575, M_["silownik"], os_="z", seg=20)
        walec(f"CO02_sil_r_{k}", (xb, ky), 18, 565, 577, M_["rura_pex_n"], os_="z", seg=20)
    box("LS02_obud", (x0 + 24, y0 + 140, 765, x0 + 95, y1 - 140, 860), M_["osprzet"], bevel=2.0)
    for dk in range(8):
        box(f"LS02_led_{dk}", (x0 + 94, y0 + 185 + dk * 75, 808, x0 + 98, y0 + 198 + dk * 75, 818), M_["led_ziel"], bevel=0)

    # GÓRA (+98..+238 cm): Rozdzielnica RPral (Hager Univers 800×1400×250, 5 szyn DIN z kanałami i wiązkami!)
    box("Hager_plecy", (x0 + 12, y0 + 35, rt["z_rp0"] + 10, x0 + 26, y1 - 35, rt["z_rp1"] - 10), M_["din_szafa"], bevel=0)
    box("Hager_kan_S", (x0 + 26, y0 + 42, rt["z_rp0"] + 35, x0 + 95, y0 + 82, rt["z_rp1"] - 35), M_["din_kanal"], bevel=1.0)
    box("Hager_kan_N", (x0 + 26, y1 - 82, rt["z_rp0"] + 35, x0 + 95, y1 - 42, rt["z_rp1"] - 35), M_["din_kanal"], bevel=1.0)
    for si, sz in enumerate([2200, 1950, 1700, 1450, 1170]):
        box(f"DIN_sz_{si}", (x0 + 26, y0 + 86, sz - 17, x0 + 42, y1 - 86, sz + 17), M_["stal"], bevel=0.5)
        box(f"DIN_kan_{si}", (x0 + 26, y0 + 86, sz + 64, x0 + 88, y1 - 86, sz + 102), M_["din_kanal"], bevel=1.0)
    # Szyna 2 (1450 — ergonomiczna wysokość ręki!): FR + SPD + 2×RCD + 16×MCB!
    cy = y0 + 95
    for idx, (mw, ma, dz) in enumerate([
        (54, M_["mcb_czerw"], M_["mcb_czerw"]), (72, M_["mcb_czerw"], M_["mcb_bialy"]),
        (36, M_["mcb_nieb"],  M_["mcb_nieb"]),  (36, M_["mcb_nieb"],  M_["mcb_nieb"]),
    ] + [(18, M_["mcb_bialy"], M_["mcb_nieb"] if i % 4 == 0 else M_["stal_c"]) for i in range(18)]):
        if cy + mw > y1 - 95:
            break
        box(f"S2_ap_{idx}", (x0 + 42, cy + 1, 1406, x0 + 112, cy + mw - 1, 1494), ma, bevel=1.2)
        box(f"S2_dz_{idx}", (x0 + 112, cy + 4, 1442, x0 + 124, cy + mw - 4, 1456), dz, bevel=0.8)
        cy += mw
    # Szyna 3 (1700): BoneIO IO1 + BoneIO IO2 + SW-DIN
    for bi, by in enumerate((y0 + 100, y0 + 355)):
        box(f"BoneIO_IO{bi+1}", (x0 + 42, by, 1650, x0 + 118, by + 230, 1750), M_["boneio"], bevel=2.0)
        box(f"OLED_IO{bi+1}", (x0 + 118, by + 35, 1686, x0 + 121, by + 85, 1716), M_["oled"], bevel=0)
        box(f"LED_IO{bi+1}", (x0 + 118, by + 190, 1720, x0 + 121, by + 202, 1728), M_["led_ziel"], bevel=0)
    box("SW_DIN", (x0 + 42, y0 + 610, 1652, x0 + 118, y0 + 715, 1748), M_["stal_c"], bevel=2.0)
    # Szyna 4 (1950): BoneIO IO3 + GW-RS485 + K-B2
    box("BoneIO_IO3", (x0 + 42, y0 + 100, 1900, x0 + 118, y0 + 330, 2000), M_["boneio"], bevel=2.0)
    box("OLED_IO3", (x0 + 118, y0 + 135, 1936, x0 + 121, y0 + 185, 1966), M_["oled"], bevel=0)
    box("GW_RS485", (x0 + 42, y0 + 355, 1904, x0 + 115, y0 + 425, 1996), M_["mcb_nieb"], bevel=2.0)
    box("Stycznik_KB2", (x0 + 42, y0 + 445, 1904, x0 + 115, y0 + 495, 1996), M_["mcb_bialy"], bevel=1.5)
    # Szyna 1 (1170): 2×PWM + DIM1 + PS24 + DC-UPS + Aku 7Ah
    for pi, py in enumerate((y0 + 100, y0 + 265)):
        box(f"PWM_{pi+1}", (x0 + 42, py, 1122, x0 + 115, py + 145, 1218), M_["boneio"], bevel=2.0)
    box("DIM1", (x0 + 42, y0 + 425, 1126, x0 + 112, y0 + 465, 1214), M_["mcb_nieb"], bevel=1.5)
    box("PS24", (x0 + 42, y0 + 485, 1110, x0 + 148, y0 + 585, 1230), M_["stal"], bevel=2.0)
    box("DC_UPS", (x0 + 42, y0 + 600, 1118, x0 + 140, y0 + 665, 1222), M_["stal_c"], bevel=2.0)
    box("Aku_7Ah", (x0 + 42, y0 + 680, 1085, x0 + 142, y0 + 825, 1225), M_["agd_czern"], bevel=3.0)
    # Szyna 5 (2200): listwy zaciskowe WAGO + wolne miejsce na przewody
    for wk in range(30):
        wy = y0 + 110 + wk * 14
        if wy < y1 - 110:
            box(f"Wago_{wk}", (x0 + 42, wy, 2175, x0 + 98, wy + 11, 2225), M_["din_kanal"] if wk % 4 else M_["mcb_nieb"], bevel=0.5)

    # Fronty szafy R-TECH (zamknięte gładkie kaszmirowe lub otwarte na 115° w kadrze 03d!)
    ym = (y0 + y1) / 2.0
    if otw:
        for nm, y_piv, ang, z0, z1 in [
            ("RTECH_drz_S_otw", y0 + 20, -88, 200, 2380),
            ("RTECH_drz_N_otw", y1 - 20,  88, 200, 2380),
        ]:
            o_d = box(nm, (0, 0 if ang < 0 else -452, z0, 18, 452 if ang < 0 else 0, z1), M_["kaszmir"], bevel=1.5)
            o_d.location = Vector((x1 * MM, y_piv * MM, 0))
            o_d.rotation_euler = (0, 0, math.radians(ang))
    else:
        box("RTECH_drz_S", (x1 - 18, y0 + 22, 72, x1, ym - 2, rt["z_rp1"] - 2), M_["kaszmir"], bevel=1.5)
        box("RTECH_drz_N", (x1 - 18, ym + 2, 72, x1, y1 - 22, rt["z_rp1"] - 2), M_["kaszmir"], bevel=1.5)
        for hy in (ym - 36, ym + 36):
            box(f"RTECH_uchw_{hy:.0f}", (x1, hy - 6, 1120, x1 + 16, hy + 6, 1280), M_["stal"], bevel=1.5)


# ====================================================================== 5. Strefa R02: Blat + Zsyp WK-01 + Kosz na blacie + 4 Kosze pod blatem + Suszarka ścienna!
def strefa_blat_zsyp(M_, tryb):
    r02 = D.R02_BLAT
    otw_kosze = tryb == "otwarte_kosze"
    x0, x1, y0, y1 = r02["x0"], r02["x1"], r02["y0"], r02["y1"]
    zb = r02["z_blat"]
    bt = r02["blat_gr"]

    # Korpus pod blatem + cofnięty cokół 70 mm + 4 WYSUWANE KOSZE SEGREGACYJNE (Kolorowe, Białe, Czarne, Sportowe!)
    box("R02_cokol", (x0, y0, 0, x1 - 45, y1, 70), M_["stal_c"], bevel=0.5)
    box("R02_bok_S", (x0, y0, 70, x1 - 20, y0 + 18, zb - bt), M_["kaszmir"], bevel=1.0)
    box("R02_bok_N", (x0, y1 - 18, 70, x1 - 20, y1, zb - bt), M_["kaszmir"], bevel=1.0)
    box("R02_przeg", (x0 + 10, (y0 + y1) / 2 - 9, 70, x1 - 24, (y0 + y1) / 2 + 9, zb - bt), M_["korpus"], bevel=0.5)

    # Blat dębowy PBR 2K (95×64 cm, h=+90 cm)
    box("R02_blat", (x0, y0, zb - bt, x1 + 8, y1, zb), M_["dab_blat"], bevel=2.0)

    # 4 szuflady/kosze segregacyjne (2×2 układ: górny rząd Kolorowe/Białe, dolny Czarne/Sportowe!)
    ym = (y0 + y1) / 2.0
    kosze_spec = [
        ("Kolorowe", y0 + 20, ym - 10, 475, zb - bt - 4, M_["tk_kolor"],  320 if otw_kosze else 0, 1.1),
        ("Biale",    ym + 10, y1 - 20, 475, zb - bt - 4, M_["tk_biala"],  180 if otw_kosze else 0, 2.3),
        ("Czarne",   y0 + 20, ym - 10, 74,  470,         M_["tk_czarna"], 420 if otw_kosze else 0, 3.7),
        ("Sportowe", ym + 10, y1 - 20, 74,  470,         M_["tk_sport"],  260 if otw_kosze else 0, 4.9),
    ]
    for nm, ky0, ky1, kz0, kz1, tmat, wysuw, sd in kosze_spec:
        # Front szuflady kaszmir + elegancki uchwyt stal szczotkowana z ramką etykiety!
        box(f"Kosz_{nm}_fr", (x1 - 20 + wysuw, ky0, kz0, x1 + wysuw, ky1, kz1), M_["kaszmir"], bevel=1.5)
        box(f"Kosz_{nm}_uchw", (x1 + wysuw, (ky0 + ky1) / 2 - 65, kz1 - 48, x1 + 16 + wysuw, (ky0 + ky1) / 2 + 65, kz1 - 34), M_["stal"], bevel=1.5)
        if wysuw > 0:
            # Wnętrze wysuniętego kosza (boczne ścianki + ażurowy kosz + miękkie pranie w odpowiednim kolorze!)
            box(f"Kosz_{nm}_dno", (x0 + 60 + wysuw, ky0 + 16, kz0 + 18, x1 - 20 + wysuw, ky1 - 16, kz0 + 34), M_["korpus"], bevel=0.8)
            box(f"Kosz_{nm}_bS", (x0 + 60 + wysuw, ky0 + 16, kz0 + 34, x1 - 20 + wysuw, ky0 + 28, kz1 - 35), M_["kosz_plec"], bevel=1.0)
            box(f"Kosz_{nm}_bN", (x0 + 60 + wysuw, ky1 - 28, kz0 + 34, x1 - 20 + wysuw, ky1 - 16, kz1 - 35), M_["kosz_plec"], bevel=1.0)
            box(f"Kosz_{nm}_bW", (x0 + 60 + wysuw, ky0 + 16, kz0 + 34, x0 + 72 + wysuw, ky1 - 16, kz1 - 35), M_["kosz_plec"], bevel=1.0)
            sterta_ubran(f"Pranie_{nm}", (x0 + 60 + x1 - 20) / 2 + wysuw, (ky0 + ky1) / 2, kz0 + 40, 210, (ky1 - ky0) * 0.38, (kz1 - kz0) * 0.72, tmat, seed=sd)

    # WIDOCZNY ZSYP PRANIA WK-01 Ø300 (PD10: 11920, -6760) schodzący z sufitu do h=+146 cm + KOSZ ODBIORCZY NA BLACIE!
    zs = D.ZSYP_WK01
    # Elegancka wyciszona biała/kaszmirowa obudowa cylindryczna ze szczotkowanym stalowym kołnierzem sufitowym i wylotem!
    walec("WK01_rura_zew", (zs["x"], zs["y"]), 158, zs["z_wylot"] + 15, D.H, M_["drzwi"], os_="z", seg=48)
    walec("WK01_roz_sufit", (zs["x"], zs["y"]), 178, D.H - 18, D.H + 2, M_["stal"], os_="z", seg=48)
    walec("WK01_wylot_stal", (zs["x"], zs["y"]), 164, zs["z_wylot"] - 12, zs["z_wylot"] + 22, M_["stal"], os_="z", seg=48)
    walec("WK01_wnetrze", (zs["x"], zs["y"]), 146, zs["z_wylot"] - 14, zs["z_wylot"] + 10, M_["epdm"], os_="z", seg=36)

    # Pleciony kosz odbiorczy stojący NA BLACIE bezpośrednio pod wylotem zsypu WK-01 + miękka sterta świeżo zrzuconych ubrań!
    kx, ky = zs["x"] + 25, zs["y"]
    walec("Kosz_blat_dno", (kx, ky), 185, zb, zb + 16, M_["kosz_plec"], os_="z", seg=36)
    # Wydrążony stożkowy kosz pleciony (obręcz górna + ścianki + rączki skórzane/dębowe!)
    me_k = bpy.data.meshes.new("Kosz_blat_mesh")
    bm_k = bmesh.new()
    n_k = 40
    v_b0, v_b1, v_t0, v_t1 = [], [], [], []
    for i in range(n_k):
        a = 2.0 * math.pi * i / n_k
        ca, sa = math.cos(a), math.sin(a)
        v_b0.append(bm_k.verts.new(((kx + 185 * ca) * MM, (ky + 185 * sa) * MM, (zb + 12) * MM)))
        v_b1.append(bm_k.verts.new(((kx + 172 * ca) * MM, (ky + 172 * sa) * MM, (zb + 12) * MM)))
        v_t0.append(bm_k.verts.new(((kx + 218 * ca) * MM, (ky + 218 * sa) * MM, (zb + 345) * MM)))
        v_t1.append(bm_k.verts.new(((kx + 202 * ca) * MM, (ky + 202 * sa) * MM, (zb + 345) * MM)))
    for i in range(n_k):
        j = (i + 1) % n_k
        bm_k.faces.new([v_b0[i], v_b0[j], v_t0[j], v_t0[i]])
        bm_k.faces.new([v_t1[i], v_t1[j], v_b1[j], v_b1[i]])
        bm_k.faces.new([v_t0[i], v_t0[j], v_t1[j], v_t1[i]])
    bm_k.to_mesh(me_k)
    bm_k.free()
    ok_k = bpy.data.objects.new("Kosz_blat", me_k)
    bpy.context.collection.objects.link(ok_k)
    ok_k.data.materials.append(M_["kosz_plec"])
    _wygladz(ok_k)
    # 3 miękkie warstwy ubrań w koszu na blacie (białe + kolor + sport!)
    sterta_ubran("Zsyp_ubr_1", kx - 35, ky - 25, zb + 160, 145, 135, 190, M_["tk_biala"], seed=1.2)
    sterta_ubran("Zsyp_ubr_2", kx + 45, ky + 35, zb + 190, 125, 115, 175, M_["tk_sport"], seed=2.8)
    sterta_ubran("Zsyp_ubr_3", kx - 10, ky + 55, zb + 220, 105, 95,  140, M_["tk_kolor"], seed=4.1)

    # ROZKŁADANA ŚCIENNA SUSZARKA HARMONIJKOWA w strefie blatu BEZ zsypu (y = -7330..-6930, h = +158..+205 cm)!
    su = r02["suszarka_scienna"]
    sy0, sy1 = su["y0"] + 15, su["y1"] - 15
    rozl = 320 if otw_kosze else 185  # w widoku ogólnym lekko wysunięta lub rozłożona na 32 cm w 03b!
    box("Susz_sc_baza", (x0, sy0, 1660, x0 + 28, sy1, 1765), M_["osprzet"], bevel=2.0)
    # Nożycowe ramiona harmonijkowe ze stali szczotkowanej po obu stronach
    for ay in (sy0 + 18, sy1 - 18):
        rura_krzywa(f"Susz_noz1_{ay:.0f}", [(x0 + 26, ay, 1750), (x0 + 26 + rozl * 0.5, ay, 1685), (x0 + 26 + rozl, ay, 1750)], 4.0, M_["stal"])
        rura_krzywa(f"Susz_noz2_{ay:.0f}", [(x0 + 26, ay, 1685), (x0 + 26 + rozl * 0.5, ay, 1750), (x0 + 26 + rozl, ay, 1685)], 4.0, M_["stal"])
    # 5 prętów suszarki ze stali szczotkowanej
    for pi in range(5):
        px = x0 + 55 + pi * ((rozl - 35) / 4.0)
        walec(f"Susz_pret_{pi}", (px, 1735), 4.5, sy0 + 14, sy1 - 14, M_["stal"], os_="y", seg=16)
    # 2 miękko przewieszone ściereczki/koszulka na prętach suszarki (ZERO pudełek!)
    tkanina_przewieszona("Susz_tk_1", x0 + 90, x0 + 90 + (rozl - 75) * 0.4, (sy0 + sy1) / 2 - 45, 1735, 290, M_["tk_biala"], seed=0.5)
    if otw_kosze:
        tkanina_przewieszona("Susz_tk_2", x0 + 170, x0 + 170 + (rozl - 75) * 0.4, (sy0 + sy1) / 2 + 45, 1735, 260, M_["tk_bez"], seed=2.2)

    # Złożona sterta ręczników na wolnym kawałku blatu do składania (y = -7200)
    for ti, (tz, tm) in enumerate([(0, M_["tk_bez"]), (34, M_["tk_biala"]), (68, M_["tk_sport"])]):
        box(f"Blat_recz_{ti}", (x0 + 180, y0 + 75, zb + tz + 1, x0 + 440, y0 + 310, zb + tz + 32), tm, bevel=10.0)


# ====================================================================== 6. Strefa R01: Pralka + Suszarka OBOK SIEBIE na +45 cm + WYSUWANY STELAŻ + Szafki wiszące!
def strefa_pralka_suszarka(M_, tryb):
    r01 = D.R01_AGD
    wysuw_serwis = tryb == "serwis_stelaz"
    x0, x1, y0, y1 = r01["x0"], r01["x1"], r01["y0"], r01["y1"]
    zp = r01["z_podw"]  # 450 mm
    ym = (y0 + y1) / 2.0

    # Podstawa podwyższenia +45 cm: cofnięty cokół + spawana rama stalowa + 2 głębokie szuflady na detergenty!
    box("R01_cokol", (x0, y0, 0, x1 - 45, y1, 65), M_["stal_c"], bevel=0.5)
    box("R01_bok_S", (x0, y0, 65, x1, y0 + 22, r01["z_blat_g"] - 35), M_["kaszmir"], bevel=1.2)
    box("R01_bok_N", (x0, y1 - 22, 65, x1, y1, r01["z_blat_g"] - 35), M_["kaszmir"], bevel=1.2)
    box("R01_przeg_sr", (x0, ym - 14, 65, x1 - 12, ym + 14, r01["z_blat_g"] - 35), M_["kaszmir"], bevel=1.0)
    # 2 głębokie szuflady pod podwyższeniem (z=68..375)
    for nm, sy0, sy1 in (("Szufl_susz", y0 + 24, ym - 16), ("Szufl_pral", ym + 16, y1 - 24)):
        box(f"{nm}_fr", (x1 - 20, sy0, 68, x1, sy1, 378), M_["kaszmir"], bevel=1.5)
        box(f"{nm}_uchw", (x1, (sy0 + sy1) / 2 - 80, 325, x1 + 16, (sy0 + sy1) / 2 + 80, 340), M_["stal"], bevel=1.5)

    # 2 NIEZALEŻNE WYSUWNE STELAŻE SERWISOWE (szyny teleskopowe 150 kg na wys. z=385..448!)
    # W kadrze 03c PRALKA (po stronie N) wysunięta na +430 mm do przodu na stalowych szynach serwisowych!
    for nm, yc, ys0, ys1, dx_wys in [
        ("Suszarka", r01["y_suszarka_os"], y0 + 24, ym - 16, 0),
        ("Pralka",   r01["y_pralka_os"],   ym + 16, y1 - 24, 420 if wysuw_serwis else 0),
    ]:
        # Szyny teleskopowe heavy-duty 150 kg (stała + wysuwna) + stalowa platforma stelaża!
        for sy_sz in (ys0 + 8, ys1 - 8):
            box(f"{nm}_szyna_st_{sy_sz:.0f}", (x0 + 25, sy_sz - 6, 392, x1 - 6, sy_sz + 6, 434), M_["stal_c"], bevel=1.0)
            if dx_wys > 0:
                box(f"{nm}_szyna_wys_{sy_sz:.0f}", (x0 + 45 + dx_wys * 0.5, sy_sz - 4, 398, x1 + dx_wys, sy_sz + 4, 428), M_["stal"], bevel=0.8)
        box(f"{nm}_stelaz_pl", (x0 + 30 + dx_wys, ys0 + 12, 425, x1 + dx_wys, ys1 - 12, zp), M_["stal_c"], bevel=1.5)
        # Uchwyt / blokada wysuwu z przodu stelaża!
        box(f"{nm}_blokada", (x1 + dx_wys, yc - 55, 426, x1 + 12 + dx_wys, yc + 55, 444), M_["stal"], bevel=1.2)

        # SZCZEGÓŁOWY MODEL BOSCH SERIE 8 (obudowa, uszczelka gumowa, perforowany bęben, szkło, panel sterowania!)
        bx0, bx1 = x0 + 42 + dx_wys, x1 - 8 + dx_wys
        by0, by1 = yc - 298, yc + 298
        bz0, bz1 = zp + 12, zp + 848
        # 4 gumowe nóżki antywibracyjne na stelażu
        for nx in (bx0 + 45, bx1 - 45):
            for ny in (by0 + 45, by1 - 45):
                walec(f"{nm}_noz_{nx:.0f}_{ny:.0f}", (nx, ny), 18, zp, bz0 + 2, M_["epdm"], os_="z", seg=16)
        box(f"{nm}_korpus", (bx0, by0, bz0, bx1, by1, bz1), M_["agd_biel"], bevel=3.5)
        # Górny czarny szklany panel sterowania + pokrętło ze stalowym pierścieniem + wyświetlacz LED + szuflada proszku!
        box(f"{nm}_panel", (bx1 - 6, by0 + 4, bz1 - 132, bx1 + 2, by1 - 4, bz1 - 6), M_["agd_czern"], bevel=2.0)
        walec(f"{nm}_pokr_b", (yc, bz1 - 69), 26, bx1 + 1, bx1 + 16, M_["stal"], os_="x", seg=32)
        walec(f"{nm}_pokr_c", (yc, bz1 - 69), 21, bx1 + 15, bx1 + 20, M_["agd_czern"], os_="x", seg=32)
        box(f"{nm}_ekran", (bx1 + 1, yc - 165, bz1 - 90, bx1 + 4, yc - 58, bz1 - 48), M_["oled"], bevel=0.5)
        box(f"{nm}_szufl", (bx1 - 4, yc + 62, bz1 - 128, bx1 + 4, by1 - 10, bz1 - 10), M_["agd_biel"], bevel=1.8)
        box(f"{nm}_szufl_uch", (bx1 + 2, yc + 115, bz1 - 118, bx1 + 6, by1 - 55, bz1 - 108), M_["stal_c"], bevel=0.8)
        # Głęboko wymodelowane drzwi bębna: ciemna ramka + stalowy pierścień + ciemna gumowa uszczelka + bęben z zabierakami + szkło!
        zb_o = bz0 + 388
        walec(f"{nm}_drz_z", (yc, zb_o), 232, bx1 - 10, bx1 + 16, M_["agd_czern"], os_="x", seg=48)
        walec(f"{nm}_drz_s", (yc, zb_o), 208, bx1 - 8, bx1 + 18, M_["stal"], os_="x", seg=48)
        walec(f"{nm}_drz_guma", (yc, zb_o), 190, bx1 - 35, bx1 + 8, M_["guma_beben"], os_="x", seg=40)
        walec(f"{nm}_beben", (yc, zb_o), 174, bx0 + 80, bx1 - 32, M_["chrom"], os_="x", seg=36)
        # 3 zabieraki wewnątrz bębna (widoczne przez przyciemnianą szybę!)
        for zi in range(3):
            a = math.radians(zi * 120 + 25)
            walec(f"{nm}_zab_{zi}", (yc + 135 * math.cos(a), zb_o + 135 * math.sin(a)), 18, bx0 + 100, bx1 - 40, M_["stal_c"], os_="x", seg=12)
        walec(f"{nm}_szyba", (yc, zb_o), 186, bx1 + 14, bx1 + 20, M_["szklo_agd"], os_="x", seg=48)

    # W kadrze serwisowym (wysunięta pralka!) pokażmy wyraźnie przyłącza na tylnej ścianie SW09 za pralką!
    if wysuw_serwis:
        yp = r01["y_pralka_os"]
        walec("PR1_zawor_k", (yp - 60, 560), 22, x0, x0 + 38, M_["stal"], os_="x", seg=20)
        walec("PR1_syfon", (yp + 60, 560), 26, x0, x0 + 32, M_["osprzet"], os_="x", seg=20)
        rura_krzywa("PR1_waz_dop", [(x0 + 34, yp - 60, 560), (x0 + 180, yp - 80, 480), (x0 + 460, yp - 40, 520)], 10.0, M_["rura_pex_n"])
        rura_krzywa("PR1_waz_odp", [(x0 + 28, yp + 60, 560), (x0 + 190, yp + 90, 470), (x0 + 460, yp + 50, 510)], 13.0, M_["din_kanal"])
        box("GN3_serwis", (x0, yp - 42, 280, x0 + 14, yp + 42, 364), M_["osprzet"], bevel=1.5)

    # Ciągły blat dębowy PBR 2K nad pralką i suszarką (+1300..+1335) + szafki wiszące do sufitu (+1950..+2800) z LED!
    box("R01_blat_nad", (x0, y0, r01["z_blat_g"] - 35, x1 + 6, y1, r01["z_blat_g"]), M_["dab_blat"], bevel=2.0)
    # Estetyczne butelki z płynami i szklany słoik z kapsułkami na blacie nad pralką/suszarką
    for idx, (by_b, br_b, bh_b, bm_b) in enumerate([
        (y1 - 120, 36, 210, M_["but_bursz"]), (y1 - 215, 32, 180, M_["but_biala"]), (y1 - 305, 34, 195, M_["but_ziel"]),
    ]):
        walec(f"AGD_but_{idx}", (x0 + 165, by_b), br_b, r01["z_blat_g"], r01["z_blat_g"] + bh_b - 22, bm_b, os_="z", seg=24)
        walec(f"AGD_szyj_{idx}", (x0 + 165, by_b), 11, r01["z_blat_g"] + bh_b - 22, r01["z_blat_g"] + bh_b, M_["stal"], os_="z", seg=16)

    # Szafki wiszące do sufitu (+1950..+2800, gł. 38 cm) + LED podszafkowy Pr-LED!
    zg0, xg1 = r01["z_szafka_g0"], x0 + 385
    box("R01_gora_korp", (x0, y0 + 2, zg0, xg1 - 18, y1 - 2, D.H - 4), M_["korpus"], bevel=0.5)
    box("R01_gora_fS", (xg1 - 18, y0 + 3, zg0, xg1, ym - 2, D.H - 4), M_["kaszmir"], bevel=1.5)
    box("R01_gora_fN", (xg1 - 18, ym + 2, zg0, xg1, y1 - 3, D.H - 4), M_["kaszmir"], bevel=1.5)
    box("Pr_LED_prof", (x0 + 305, y0 + 25, zg0 - 6, x0 + 322, y1 - 25, zg0 + 1), M_["led_pr"], bevel=0)

    # Pion KS1 w rogu N-W (obudowa do sufitu!) + Otwarte dębowe półki R07 między pralką a oknem O3-1.03!
    ks = D.PION_KS1["obudowa"]
    box("KS1_obud", (ks[0], ks[1], 0, D.ZAB_W_X1, ks[3], D.H - 4), M_["kaszmir"], bevel=1.0)
    r07 = D.R07_POLKI
    box("R07_bok_W", (r07["x0"], r07["y0"], 0, r07["x0"] + 18, r07["y1"], r07["z1"]), M_["dab_polka"], bevel=1.2)
    box("R07_bok_E", (r07["x1"] - 18, r07["y0"], 0, r07["x1"], r07["y1"], r07["z1"]), M_["dab_polka"], bevel=1.2)
    box("R07_plecy", (r07["x0"] + 18, r07["y1"] - 14, 0, r07["x1"] - 18, r07["y1"], r07["z1"]), M_["korpus"], bevel=0)
    for pi, pz in enumerate([45, 420, 800, 1180, 1560, 1940, 2278]):
        box(f"R07_p_{pi}", (r07["x0"] + 18, r07["y0"] + 4, pz, r07["x1"] - 18, r07["y1"] - 14, pz + 22), M_["dab_polka"], bevel=1.2)
    # Realistyczne akcesoria na otwartych półkach R07: złożone miękkie ręczniki, koszyczek, spryskiwacz!
    for ti, (tz, tm) in enumerate([(823, M_["tk_biala"]), (858, M_["tk_bez"]), (1203, M_["tk_sport"]), (1238, M_["tk_biala"])]):
        box(f"R07_recz_{ti}", (r07["x0"] + 38, r07["y0"] + 35, tz, r07["x1"] - 38, r07["y1"] - 38, tz + 32), tm, bevel=9.0)
    box("R07_kosz", (r07["x0"] + 35, r07["y0"] + 25, 443, r07["x1"] - 35, r07["y1"] - 30, 620), M_["kosz_plec"], bevel=6.0)
    walec("R07_sprysk", ((r07["x0"] + r07["x1"]) / 2 - 45, (r07["y0"] + r07["y1"]) / 2), 34, 1583, 1745, M_["but_ziel"], os_="z", seg=24)
    walec("R07_szyj", ((r07["x0"] + r07["x1"]) / 2 - 45, (r07["y0"] + r07["y1"]) / 2), 11, 1745, 1795, M_["stal_c"], os_="z", seg=16)


# ====================================================================== 7. Wiecznie rozłożona deska do prasowania + realistyczne żelazko podłączone do GN6!
def deska_do_prasowania(M_):
    ds = D.DESKA
    x0, x1, y0, y1, zd = ds["x0"], ds["x1"], ds["y0"], ds["y1"], ds["z"]
    xm = (x0 + x1) / 2.0

    # Wyprofilowany blat deski z zaokrąglonym zwężanym noskiem (strona S: y0) + miękki pokrowiec!
    pts2d = [
        (x0 + 18, y1), (x1 - 18, y1), (x1, y1 - 28), (x1, y0 + 260),
        (x1 - 22, y0 + 165), (x1 - 68, y0 + 75), (x1 - 125, y0 + 22),
        (xm, y0), (x0 + 125, y0 + 22), (x0 + 68, y0 + 75),
        (x0 + 22, y0 + 165), (x0, y0 + 260), (x0, y1 - 28),
    ]
    me = bpy.data.meshes.new("Deska_blat_mesh")
    bm = bmesh.new()
    bot = [bm.verts.new((px * MM, py * MM, (zd - 26) * MM)) for px, py in pts2d]
    mid = [bm.verts.new((px * MM, py * MM, (zd - 10) * MM)) for px, py in pts2d]
    top = [bm.verts.new(((xm + (px - xm) * 0.94) * MM, (y0 + (py - y0) * 0.99) * MM, (zd + 4) * MM)) for px, py in pts2d]
    n = len(pts2d)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([bot[i], bot[j], mid[j], mid[i]])
        bm.faces.new([mid[i], mid[j], top[j], top[i]])
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    bm.to_mesh(me)
    bm.free()
    od = bpy.data.objects.new("Deska_blat", me)
    bpy.context.collection.objects.link(od)
    od.data.materials.append(M_["tk_deska"])
    sd = od.modifiers.new("Smooth", "SUBSURF")
    sd.levels = sd.render_levels = 2
    _wygladz(od)

    # Metalowa podstawka na żelazko z tyłu deski (strona N, przy oknie!)
    box("Deska_podst", (x0 + 40, y1 - 10, zd - 20, x1 - 40, y1 + 145, zd - 6), M_["stal_c"], bevel=2.0)
    for px in (x0 + 60, x1 - 60):
        rura_krzywa(f"Deska_p_ram_{px:.0f}", [(px, y1 - 40, zd - 20), (px, y1 + 130, zd - 12)], 6.0, M_["stal"])

    # Realistyczny krzyżowy stelaż stalowy z gumowymi stopkami antypoślizgowymi!
    for dx_n, sgn in ((x0 + 48, -1), (x1 - 48, 1)):
        rura_krzywa(f"Deska_nogaA_{sgn}", [(dx_n, y0 + 230, 14), (dx_n, y1 - 200, zd - 26)], 11.5, M_["stal_c"])
        rura_krzywa(f"Deska_nogaB_{sgn}", [(dx_n, y1 - 180, 14), (dx_n, y0 + 250, zd - 26)], 11.5, M_["stal_c"])
    for ny in (y0 + 230, y1 - 180):
        walec(f"Deska_poprz_{ny:.0f}", (ny, 18), 12, x0 + 22, x1 - 22, M_["stal_c"], os_="x", seg=20)
        for sx in (x0 + 22, x1 - 22):
            walec(f"Deska_stopka_{ny:.0f}_{sx:.0f}", (ny, 18), 16, sx - 16, sx + 16, M_["epdm"], os_="x", seg=16)

    # Szczegółowe, wyprofilowane żelazko parowe stojące na podstawce + przewód w oplocie wpięty do GN6!
    jx, jy, jz = xm, y1 + 52, zd - 5
    # Wyprofilowana stopa stalowa (szersza z tyłu, ostro zwężona z przodu)
    j_pts = [(jx - 56, jy + 60), (jx + 56, jy + 60), (jx + 48, jy - 40), (jx, jy - 125), (jx - 48, jy - 40)]
    me_j = bpy.data.meshes.new("Zelazko_stopa_m")
    bm_j = bmesh.new()
    jb = [bm_j.verts.new((px * MM, py * MM, jz * MM)) for px, py in j_pts]
    jt = [bm_j.verts.new((px * MM, py * MM, (jz + 12) * MM)) for px, py in j_pts]
    for i in range(len(j_pts)):
        j = (i + 1) % len(j_pts)
        bm_j.faces.new([jb[i], jb[j], jt[j], jt[i]])
    bm_j.faces.new(list(reversed(jb)))
    bm_j.faces.new(jt)
    bm_j.to_mesh(me_j)
    bm_j.free()
    oj = bpy.data.objects.new("Zelazko_stopa", me_j)
    bpy.context.collection.objects.link(oj)
    oj.data.materials.append(M_["stal"])
    _wygladz(oj)
    # Korpus + półprzezroczysty niebieskawy zbiornik na wodę + wygięta ergonomiczna rączka!
    walec("Zelazko_zbiornik", (jx, jy - 15), 48, jz + 12, jz + 82, M_["woda_zb"], os_="z", seg=28, r2=36)
    rura_krzywa("Zelazko_raczka", [
        (jx, jy - 85, jz + 65), (jx, jy - 30, jz + 132), (jx, jy + 55, jz + 128), (jx, jy + 62, jz + 65),
    ], 15.0, M_["agd_biel"])
    # Przewód zasilający w oplocie z wtyczką wpiętą prosto do gniazda GN6 na ścianie E!
    gn6 = D.PUNKTY_EL["GN6"]
    rura_krzywa("Zelazko_kabel", [
        (jx, jy + 68, jz + 75), (jx + 115, jy + 120, jz - 40), (D.XE_G - 85, gn6["y"] + 160, jz - 80),
        (D.XE_G - 48, gn6["y"] + 42, gn6["z"] - 60), (D.XE_G - 22, gn6["y"] + 34, gn6["z"]),
    ], 4.2, M_["epdm"])
    walec("GN6_wtyczka", (gn6["y"] + 34, gn6["z"]), 17, D.XE_G - 32, D.XE_G - 8, M_["epdm"], os_="x", seg=20)


# ====================================================================== 8. Sufit i osprzęt (NA ŚCIANIE E TYLKO 2 GNIAZDKA!)
def osprzet_i_sufit(M_):
    # 2 minimalistyczne natynkowe oprawy LED IP44 (+2,80 m) + czujnik CZ1 + wywiew W-1.03
    for oid in ("Pr1a", "Pr1b"):
        p = D.PUNKTY_EL[oid]
        walec(f"Op_{oid}_korp", (p["x"], p["y"]), 115, D.H - 34, D.H, M_["osprzet"], os_="z", seg=36)
        walec(f"Op_{oid}_klosz", (p["x"], p["y"]), 104, D.H - 36, D.H - 32, M_["led_op"], os_="z", seg=36)
    cz = D.PUNKTY_EL["CZ1"]
    walec("CZ1_korp", (cz["x"], cz["y"]), 36, D.H - 14, D.H, M_["osprzet"], os_="z", seg=24)
    walec("W103_anem", (D.WENT["x"], D.WENT["y"]), 88, D.H - 14, D.H, M_["osprzet"], os_="z", seg=32)

    # NA ŚCIANIE WSCHODNIEJ (PRAWEJ) WYŁĄCZNIE 2 GNIAZDKA: GN54 (drzwi) i GN6 (2× przy oknie/desce)!
    gn54 = D.PUNKTY_EL["GN54"]
    box("GN54_ramka", (D.XE_G - 10, gn54["y"] - 42, gn54["z"] - 42, D.XE_G + 2, gn54["y"] + 42, gn54["z"] + 42), M_["osprzet"], bevel=1.5)
    walec("GN54_gn", (gn54["y"], gn54["z"]), 20, D.XE_G - 12, D.XE_G - 8, M_["korpus"], os_="x", seg=20)

    gn6 = D.PUNKTY_EL["GN6"]
    box("GN6_ramka", (D.XE_G - 10, gn6["y"] - 78, gn6["z"] - 42, D.XE_G + 2, gn6["y"] + 78, gn6["z"] + 42), M_["osprzet"], bevel=1.5)
    for dy in (-35, 35):
        walec(f"GN6_gn_{dy}", (gn6["y"] + dy, gn6["z"]), 20, D.XE_G - 12, D.XE_G - 8, M_["korpus"], os_="x", seg=20)

    # Gniazdo GN5 nad blatem (ściana W)
    gn5 = D.PUNKTY_EL["GN5"]
    box("GN5_ramka", (D.XW_G - 2, gn5["y"] - 42, gn5["z"] - 42, D.XW_G + 10, gn5["y"] + 42, gn5["z"] + 42), M_["osprzet"], bevel=1.5)

    # Przycisk KL-1.03 i czujnik wilgoci TH01 na ścianie S; TS03 ukryty w puszce pod klawiszem (P-333)
    for pid in ("KL-1.03", "TH01"):
        p = D.PUNKTY_EL[pid]
        box(f"{pid}_ramka", (p["x"] - 40, D.YS_G - 2, p["z"] - 40, p["x"] + 40, D.YS_G + 10, p["z"] + 40), M_["osprzet"], bevel=1.5)


# ====================================================================== 9. Światło fotograficzne z kontrastem (ZERO przepaleń!)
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
        mp.inputs["Rotation"].default_value = (0, 0, math.radians(240))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], env.inputs["Vector"])
        nt.links.new(env.outputs[0], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.45
    else:
        bg.inputs["Color"].default_value = (0.012, 0.020, 0.038, 1.0)
        bg.inputs["Strength"].default_value = 0.20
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
    r01 = D.R01_AGD
    # LED podszafkowy pod szafkami wiszącymi nad pralką i suszarką
    area("Sw_Pr_LED", (D.XW_G + 310, (r01["y0"] + r01["y1"]) / 2.0, r01["z_szafka_g0"] - 14),
         (D.XW_G + 310, (r01["y0"] + r01["y1"]) / 2.0, 1250), 1180, 26, 22.0 if pora == "wieczor" else 9.0, temp(3000))

    if pora == "dzien":
        # Naturalne słońce kierunkowe wpadające przez okno O3-1.03 i rzucające miękkie cienie zieleni 3D!
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy = 4.5
        d.angle = math.radians(1.8)
        d.color = temp(5300)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        o.rotation_euler = Vector((-0.38, 0.82, 0.44)).to_track_quat("Z", "Y").to_euler()
        area("Portal_O3", ((ok["x0"] + ok["x1"]) / 2.0, D.YN_G + 205, 1150),
             ((ok["x0"] + ok["x1"]) / 2.0, D.YS_G, 1150), 760, 2220, 1.0, portal=True)
        # Delikatne realistyczne rozproszenie nieba (bez zabijania cieni!)
        area("Niebo_O3", ((ok["x0"] + ok["x1"]) / 2.0, D.YN_G + 35, 1300),
             ((ok["x0"] + ok["x1"]) / 2.0, D.YS_G, 1100), 680, 2000, 58.0, temp(5800))
        if tryb in ("otwarta_rtech", "otwarte_kosze"):
            for oid in ("Pr1a", "Pr1b"):
                p = D.PUNKTY_EL[oid]
                area(f"Sw_aux_{oid}", (p["x"], p["y"], D.H - 42), (p["x"], p["y"], 0), 210, 210, 24.0, temp(3400))
    else:
        for oid in ("Pr1a", "Pr1b"):
            p = D.PUNKTY_EL[oid]
            area(f"Sw_{oid}", (p["x"], p["y"], D.H - 42), (p["x"], p["y"], 0), 220, 220, 48.0, temp(3000))


# 5 fotorealistycznych kadrów pralni 1.03 W2
KADRY = {
    "03a_Pralnia_Widok_Ogolny_Dzien":       ((13150, -8120, 1440), (12540, -5120, 1180), 20, "dzien",   "zamknieta",     -0.35),
    "03b_Pralnia_Blat_Zsyp_4Kosze_Dzien":   ((13450, -5820, 1260), (12020, -6920, 960),  22, "dzien",   "otwarte_kosze", -0.25),
    "03c_Pralnia_Pralka_Stelaz_Wieczor":    ((13460, -7220, 1180), (12180, -5620, 920),  23, "wieczor", "serwis_stelaz", -0.15),
    "03d_Pralnia_Otwarta_Szafa_CO02_RPral": ((13480, -7830, 1280), (11810, -7830, 1260), 17, "dzien",   "otwarta_rtech", -0.25),
    "03e_Pralnia_Deska_Okno_Detal_Dzien":   ((12680, -6950, 1220), (13220, -5150, 1020), 24, "dzien",   "zamknieta",     -0.35),
}
EV = {"dzien": -0.20, "wieczor": 0.05}
BALANS = {"dzien": (5450, 4.0), "wieczor": (4100, 0.0)}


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
    powloka(M_)
    if pora == "dzien":
        wstaw_zielen_za_oknem(M_)
    szafa_rtech(M_, tryb)
    strefa_blat_zsyp(M_, tryb)
    strefa_pralka_suszarka(M_, tryb)
    deska_do_prasowania(M_)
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
    cy.adaptive_threshold = 0.010
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 10
    cy.diffuse_bounces = 5
    cy.glossy_bounces = 4
    cy.transmission_bounces = 6
    cy.transparent_max_bounces = 12
    cy.sample_clamp_indirect = 5.0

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
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 140
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
