"""W6 • materiały i powłoka rozwinięte na podstawie lokalnej sceny pralni W2."""
import bpy
import bmesh
import math
from mathutils import Vector
from pathlib import Path
from types import SimpleNamespace
import json

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'Srodowisko/_build/W6/widoki'
D = SimpleNamespace(**json.loads((OUT/'scena.json').read_text('utf8')))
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
        ao = self.n("ShaderNodeAmbientOcclusion", samples=1)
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
                ao = self.n("ShaderNodeAmbientOcclusion", samples=1)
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
    nor = m.n("ShaderNodeNormalMap", space="OBJECT")
    nor.inputs["Strength"].default_value = 0.07
    m.l(nor_c, nor.inputs["Color"])

    m.bsdf(kol=hsv.outputs[0], szorst_sock=r_map.outputs[0], normal_sock=nor.outputs[0], powl=0.08, ao_s=0.22)
    return m.m


def gres_posadzka(nazwa, hx_jasny, hx_ciemny, hx_fuga):
    m = M(nazwa)
    w = m.poz((1, 1, 1), (-D.XW*MM,-D.YS*MM,0))
    br = m.n("ShaderNodeTexBrick", offset=0.0, squash=1.0)
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Brick Width"].default_value = 0.60
    br.inputs["Row Height"].default_value = 1.20
    br.inputs["Mortar Size"].default_value = 0.0013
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
    m.bsdf(kol=kol, szorst_sock=m.rampa(sz,[(0.0,(szorst-0.09,)*3),(1.0,(szorst+0.09,)*3)]), wyp=sz, wyp_s=0.04, wyp_d=0.0006, ao_s=0.24)
    return m.m


def tkanina_pbr(nazwa, hx, skala=160.0):
    """Tkanina z widocznym mikro-splotem (bump + wysoka chropowatość + miękkie AO)."""
    m = M(nazwa)
    w = m.poz((skala, skala, skala))
    wx = m.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z")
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
    m.bsdf(kol=kol, szorst_sock=m.rampa(spl.outputs[0],[(0,(0.68,)*3),(1,(0.9,)*3)]), wyp=spl.outputs[0], wyp_s=0.14, wyp_d=0.0008, ao_s=0.28)
    return m.m


def metal_szczotk(nazwa, hx="BFC4C7", szorst=0.24):
    m = M(nazwa)
    w = m.poz((2, 42, 2))
    sz = m.szum(w, 9.0, 3, 0.45)
    b = m.bsdf(rgb=lin(hx), szorst=szorst, met=0.95, wyp=sz, wyp_s=0.035, wyp_d=0.0003, ao_s=0.15)
    if "Anisotropic" in b.inputs:
        b.inputs["Anisotropic"].default_value = 0.25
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
    """Wieloskalowa faktura trawnika."""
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
        "kaszmir": tynk_pbr("Front_Len", "D4CCBF", 0.4),
        "korpus": prosty("Korpus_Jasny", "E2DDD5", 0.44, ao_s=0.24),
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
        "szklo_agd": szklo_pbr("Szklo_AGD", 1.22, 0.05, (0.49, 0.55, 0.59), 0.95),
        "drzwi": prosty("Drzwi_Biale", "EAE6DF", 0.38, powl=0.05, ao_s=0.20),
        "osprzet": prosty("Osprzet_Bialy", "F2F0EC", 0.26, powl=0.10, ao_s=0.16),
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
        o.modifiers.new("Krawędzie","WEIGHTED_NORMAL").weight = 48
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
    for face in o.data.polygons:
        face.use_smooth = len(face.vertices) == 4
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
    """Tkanina modelowana z bmesh i wygładzona przez Subsurf."""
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

def wstaw_zielen_za_oknem(M_):
    """Zieleń z Poly Haven, opaska i tło za oknem."""
    box("Opaska_zwir", (10500, -4680, -140, 16500, -3950, -90), M_["zwir"], bevel=0)
    box("Trawnik_ogrod", (8000, -4000, -180, 18000, 4500, -110), M_["trawa"], bevel=0)
    for fz in range(0, 1720, 165):
        box(f"Plot_deska_{fz}", (9000, -820, fz, 17500, -780, fz + 135), M_["plot_drewno"], bevel=2.0)
    cache = {}
    for gltf_rel, loc, skala, rot_z in [
        ("shrub_04/shrub_04_1k.gltf",         (12930, -3810, -135), 3.4, 2.3),
        ("shrub_04/shrub_04_1k.gltf",         (13400, -3780, -160), 4.1, 0.9),
        ("shrub_04/shrub_04_1k.gltf",         (12550, -3650, -110), 5.9, 0.4),
        ("shrub_04/shrub_04_1k.gltf",         (13180, -3450, -110), 6.7, 1.7),
        ("shrub_04/shrub_04_1k.gltf",         (13820, -3600, -110), 6.1, 2.9),
        ("shrub_04/shrub_04_1k.gltf",         (12880, -2850, -110), 7, 0.9),
        ("tree_small_02/tree_small_02_1k.gltf",(13620, -2150, -110), 1.20, 0.8),
        ("tree_small_02/tree_small_02_1k.gltf",(11650, -1650, -110), 1.32, 2.5),
    ]:
        p = POLYHAVEN / gltf_rel
        if not p.exists():
            continue
        if p not in cache:
            przed = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=str(p))
            cache[p]=[o for o in bpy.data.objects if o not in przed and o.parent is None]
            nowe=cache[p]
        else:
            nowe=[o.copy() for o in cache[p]]
            for ob in nowe:
                bpy.context.collection.objects.link(ob)
        for o in nowe:
            o.location = Vector((loc[0] * MM, loc[1] * MM, loc[2] * MM))
            o.scale = (skala, skala, skala)
            o.rotation_euler = (0, 0, rot_z)


def powloka(M_):
    box("Podloga", (D.XW - 80, D.YS - 80, -25, D.XE + 80, D.YN + 80, 0), M_["gres"], bevel=0)
    wp = D.WPUST_WP1
    box("WP1_ramka", (wp["x"] - 68, wp["y"] - 68, 0, wp["x"] + 68, wp["y"] + 68, 2.5), M_["stal_c"], bevel=0.5)
    box("WP1_ruszt", (wp["x"] - 60, wp["y"] - 60, 1, wp["x"] + 60, wp["y"] + 60, 3.5), M_["stal"], bevel=0.5)
    for sl in range(-45, 50, 18):
        box(f"WP1_sl_{sl}", (wp["x"] + sl - 3, wp["y"] - 48, 2.5, wp["x"] + sl + 3, wp["y"] + 48, 4.2), M_["epdm"], bevel=0)

    box("Sufit", (D.XW - 80, D.YS - 80, D.H, D.XE + 80, D.YN + 80, D.H + 140), M_["sufit"], bevel=0)

    box("Sciana_W", (D.XW - 140, D.YS - 120, 0, D.XW_G, D.YN + 120, D.H), M_["tynk"], bevel=0)
    box("Sciana_E", (D.XE_G, D.YS - 120, 0, D.XE + 240, D.YN + 120, D.H), M_["tynk"], bevel=0)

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
    box("Okno_epdm_L", (ok["x0"] + r_gr - 2, oy0 + 26, r_gr, ok["x0"] + r_gr + 6, oy0 + 54, ok["z1"] - r_gr), M_["epdm"], bevel=0.5)
    box("Okno_epdm_P", (ok["x1"] - r_gr - 6, oy0 + 26, r_gr, ok["x1"] - r_gr + 2, oy0 + 54, ok["z1"] - r_gr), M_["epdm"], bevel=0.5)
    box("Okno_epdm_D", (ok["x0"] + r_gr, oy0 + 26, r_gr - 2, ok["x1"] - r_gr, oy0 + 54, r_gr + 6), M_["epdm"], bevel=0.5)
    box("Okno_epdm_G", (ok["x0"] + r_gr, oy0 + 26, ok["z1"] - r_gr - 6, ok["x1"] - r_gr, oy0 + 54, ok["z1"] - r_gr + 2), M_["epdm"], bevel=0.5)
    from render_lazienka import szklo_mleczne                # ten sam materiał co O3-1.05; dół mleczny do +1600 (P-321)
    box("Okno_szyba_mleczna", (ok["x0"] + r_gr + 4, oy0 + 34, r_gr + 4, ok["x1"] - r_gr - 4, oy0 + 46, 1600), szklo_mleczne("SzkloMleczneO3"), bevel=0).visible_shadow = False
    box("Okno_szyba", (ok["x0"] + r_gr + 4, oy0 + 36, 1600, ok["x1"] - r_gr - 4, oy0 + 44, ok["z1"] - r_gr - 4), M_["szklo_o"], bevel=0).visible_shadow = False

    dr = D.DRZWI
    box("Sciana_S_E",(dr["x1"],D.YS_G-260,0,D.XE,D.YS_G,D.H),M_["tynk"],0)
    box("Sciana_S_W", (D.XW - 120, D.YS_G - 260, 0, dr["x0"], D.YS_G, D.H), M_["tynk"], bevel=1.0)
    box("Sciana_S_nad", (dr["x0"], D.YS_G - 260, dr["z1"], D.XE + 140, D.YS_G, D.H), M_["tynk"], bevel=1.0)
    box("Drzwi_osc_L", (dr["x0"] - 42, D.YS_G - 130, 0, dr["x0"] + 42, D.YS_G + 12, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_P", (dr["x1"] - 42, D.YS_G - 130, 0, dr["x1"] + 42, D.YS_G + 12, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    box("Drzwi_osc_G", (dr["x0"] - 42, D.YS_G - 130, dr["z1"] - 42, dr["x1"] + 42, D.YS_G + 12, dr["z1"] + 48), M_["drzwi"], bevel=2.0)
    box("Drzwi_skrzydlo", (dr["x0"] + 44, D.YS_G - 52, 10, dr["x1"] - 44, D.YS_G - 8, dr["z1"] - 42), M_["drzwi"], bevel=2.0)
    walec("Drzwi_klam_roz", (dr["x0"] + 100, 1020), 24, D.YS_G - 8, D.YS_G + 4, M_["stal"], os_="y")
    box("Drzwi_klamka", (dr["x0"] + 90, D.YS_G + 26, 1012, dr["x0"] + 215, D.YS_G + 42, 1028), M_["stal"], bevel=3.0)
    walec("Drzwi_trz", (dr["x0"] + 100, 1020), 8, D.YS_G + 2, D.YS_G + 34, M_["stal"], os_="y")

    box("Cokol_E", (D.XE_G - 14, D.YS_G, 0, D.XE_G, D.YN_G, 78), M_["drzwi"], bevel=1.5)
    box("Cokol_N_E", (ok["x1"], D.YN_G - 14, 0, D.XE_G, D.YN_G, 78), M_["drzwi"], bevel=1.5)



def osprzet_i_sufit(M_):
    for oid in ("Pr1a", "Pr1b"):
        p = D.PUNKTY_EL[oid]
        walec(f"Op_{oid}_korp", (p["x"], p["y"]), 115, D.H - 34, D.H, M_["osprzet"], os_="z", seg=36)
        walec(f"Op_{oid}_klosz", (p["x"], p["y"]), 104, D.H - 36, D.H - 32, M_["led_op"], os_="z", seg=36)
    cz = D.PUNKTY_EL["CZ1"]
    walec("CZ1_korp", (cz["x"], cz["y"]), 36, D.H - 14, D.H, M_["osprzet"], os_="z", seg=24)
    walec("W103_anem", (D.WENT["x"], D.WENT["y"]), 88, D.H - 14, D.H, M_["osprzet"], os_="z", seg=32)

    gn54 = D.PUNKTY_EL["GN54"]
    box("GN54_ramka", (D.XE_G - 10, gn54["y"] - 42, gn54["z"] - 42, D.XE_G + 2, gn54["y"] + 42, gn54["z"] + 42), M_["osprzet"], bevel=1.5)
    walec("GN54_gn", (gn54["y"], gn54["z"]), 20, D.XE_G - 12, D.XE_G - 8, M_["korpus"], os_="x", seg=20)

    gn6 = D.PUNKTY_EL["GN6"]
    box("GN6_ramka", (D.XE_G - 10, gn6["y"] - 78, gn6["z"] - 42, D.XE_G + 2, gn6["y"] + 78, gn6["z"] + 42), M_["osprzet"], bevel=1.5)
    for dy in (-35, 35):
        walec(f"GN6_gn_{dy}", (gn6["y"] + dy, gn6["z"]), 20, D.XE_G - 12, D.XE_G - 8, M_["korpus"], os_="x", seg=20)

    gn5 = D.PUNKTY_EL["GN5"]
    box("GN5_ramka", (D.XW_G - 2, gn5["y"] - 42, gn5["z"] - 42, D.XW_G + 10, gn5["y"] + 42, gn5["z"] + 42), M_["osprzet"], bevel=1.5)

    for pid in ("KL-1.03", "TS03", "TH01"):
        p = D.PUNKTY_EL[pid]
        box(f"{pid}_ramka", (p["x"] - 40, D.YS_G - 2, p["z"] - 40, p["x"] + 40, D.YS_G + 10, p["z"] + 40), M_["osprzet"], bevel=1.5)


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
        bg.inputs["Strength"].default_value = 1.7
    else:
        bg.inputs["Color"].default_value = (0.012, 0.020, 0.038, 1.0)
        bg.inputs["Strength"].default_value = 0.20
    nt.links.new(bg.outputs[0], out.inputs[0])
