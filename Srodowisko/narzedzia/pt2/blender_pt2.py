# -*- coding: utf-8 -*-
"""Profesjonalna scena 3D i renderer Cycles GPU dla Parter PT02 (Blender 5.2.5 LTS).
Cechy PT02:
- Realistyczne wieloczęściowe modele mebli (bmesh + Subsurf + Smooth Shading) — koniec z prostopadłościanami!
- Płaskie ramki podtynkowe Simon 55 Line (7,5 mm) zorientowane dokładnie do normalnej ściany
- Ściana 3D z płytek ryflowanych (1.05, 1.08), podział płytek 120×60 z fugą 2 mm
- Zlicowane drzwiczki CO02 (przedścianka SW11) i zabudowa RPral (SW10) + osobny tryb OTWARTY z rurami PEX, belkami InoxFlow, szynami DIN i modułami BoneIO 32x10A!
- Otwarte wnętrza garderób 1.06 i 1.12 (drążki, ubrania na wieszakach, półki na buty, kosze, ciepłe LED)
- Fizyczne niebo Nishita (północ 8,2°) + rzeczywiste oprawy katalogowe + OpenImageDenoise + AgX
Użycie:
  blender -b --factory-startup -P blender_pt2.py -- etap_f      (5 ujęć próbnych Etapu F: salon, sypialnia, łazienka, pralnia zamk./otw.)
  blender -b --factory-startup -P blender_pt2.py -- final save  (pełny pakiet finalny + Parter_PT02.blend)
"""
import json, math, os, sys
from pathlib import Path
import bpy as b
import bmesh
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['etap_f']
mode = argv[0] if argv else 'etap_f'
save_blend = 'save' in argv

ROOT = Path(r'C:\Projects\Bagnowka')
O = ROOT / 'Srodowisko/_build/parter'
VIZ = O / 'Wizualizacje'
VIZ_F = O / '_robocze/etap_f'
SRC = O / '18_Modele_i_Pliki_Zrodlowe_PT02'
OAK_TEX = ROOT / 'Srodowisko/szablony/tekstury/dab.jpg'
VIZ.mkdir(parents=True, exist_ok=True)
VIZ_F.mkdir(parents=True, exist_ok=True)

MODEL = json.loads((O / 'Model_PT02.json').read_text('utf8'))
BASE_MESHES = json.loads((O / '_robocze/baza_pt02.json').read_text('utf8'))
PALETA = {
    'tynk': 'ECE5DC', 'tynk_sufit': 'F4F1EC', 'biel': 'F3EFE9', 'kaszmir': 'BEB1A0',
    'greige': 'B4A899', 'len': 'EAE4DB', 'dab': '9E876F', 'dab_ciemny': '6A5440',
    'kamien': 'EEE8DD', 'trawertyn': 'D6C6B0', 'gres': 'DAD0C2', 'gres_tech': 'C8C5BF',
    'plytka_laz': 'E2D9CB', 'plytka_ryf': 'F3F0EA', 'parkiet': 'B89167', 'panel': 'B2916E',
    'cokol': '746A5E', 'tkanina': 'C4B8A8', 'tkanina_jasna': 'E7E1D6', 'boucle': 'C8BFB3',
    'akcent_syp': '98A196', 'akcent_gab': '7B8978', 'akcent_sal': '9A8268',
    'antracyt': '282A2E', 'grafit': '43474D', 'chrom_cz': '4A4845', 'stal': 'BDBEB9',
    'mosiadz': 'B99968', 'miedz': 'B67346', 'osprzet': 'D5CEC4', 'osprzet_dab': 'B69874',
    'szklo': 'D8ECEC', 'szklo_mleczne': 'E9EEEF', 'szyba': 'C5DAE0', 'lustro': 'E4E7E8',
    'ekran': '0B0C0E', 'swiatlo': 'FFE1B2', 'ogien': 'FF8830', 'mech': '456334',
    'glina': 'B68A6A', 'auto_lakier': '3D4956', 'auto_lakier2': '5A5D62', 'guma': '1A1B1D',
    'pex_czerw': 'B83A2D', 'pex_nieb': '2B6198', 'szafa_ral7035': 'D4D8D5', 'szafa_biala': 'EFECE7',
    'oled': '38B6FF', 'mcb_red': 'C93B2B', 'mcb_blue': '2962A8',
}

# Reset sceny
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
s.render.engine = 'CYCLES'
s.cycles.use_denoising = True
s.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
s.cycles.max_bounces = 8
s.cycles.diffuse_bounces = 4
s.cycles.glossy_bounces = 6
s.cycles.transmission_bounces = 6
s.cycles.transparent_max_bounces = 10
s.cycles.sample_clamp_indirect = 8.0
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.view_settings.view_transform = 'AgX'
try:
    s.view_settings.look = 'AgX - Medium High Contrast'
except Exception:
    pass

# GPU CUDA (GTX 1660 Ti — CUDA bez OptiX)
prefs = b.context.preferences.addons['cycles'].preferences
for dev_type in ('CUDA',):
    try:
        prefs.compute_device_type = dev_type
        prefs.get_devices()
        devs = [d for d in prefs.devices if d.type == dev_type]
        if devs:
            for d in prefs.devices:
                d.use = (d.type == dev_type)
            s.cycles.device = 'GPU'
            break
    except Exception:
        pass

# Fizyczne niebo Nishita (północ 8,2° wg PB A03)
w_world = b.data.worlds.new('Swiat_PT02')
s.world = w_world
w_world.use_nodes = True
wn = w_world.node_tree.nodes
wl = w_world.node_tree.links
wn.clear()
w_out = wn.new('ShaderNodeOutputWorld')
w_bg = wn.new('ShaderNodeBackground')
w_sky = wn.new('ShaderNodeTexSky')
w_sky.sky_type = 'MULTIPLE_SCATTERING'
w_sky.sun_disc = True
w_sky.sun_elevation = math.radians(31.0)
w_sky.sun_rotation = math.radians(142.0)  # ciepłe światło południowo-zachodnie przez okna tarasowe!
w_sky.air_density = 1.15
w_bg.inputs['Strength'].default_value = 0.55
wl.new(w_sky.outputs[0], w_bg.inputs[0])
wl.new(w_bg.outputs[0], w_out.inputs[0])


# ====================================================================== MATERIAŁY PBR
def srgb_lin(hx):
    hx = hx.lstrip('#')
    r, g, bl = [int(hx[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in (r, g, bl)) + (1.0,)


MAT_CACHE = {}


def get_mat(k):
    if k in MAT_CACHE:
        return MAT_CACHE[k]
    hx = PALETA.get(k, 'E5DFD5')
    col = srgb_lin(hx)
    m_ = b.data.materials.new(f'PT02_{k}')
    m_.use_nodes = True
    nt = m_.node_tree
    nodes, links = nt.nodes, nt.links
    bs = nodes.get('Principled BSDF')
    out_n = nodes.get('Material Output')
    bs.inputs['Base Color'].default_value = col
    bs.inputs['Roughness'].default_value = 0.55

    if k in ('szklo', 'szyba', 'szklo_mleczne'):
        trans = nodes.new('ShaderNodeBsdfTransparent')
        gloss = nodes.new('ShaderNodeBsdfGlossy')
        mix = nodes.new('ShaderNodeMixShader')
        fr = nodes.new('ShaderNodeFresnel')
        fr.inputs['IOR'].default_value = 1.48
        if k == 'szklo_mleczne':
            bs.inputs['Base Color'].default_value = (0.92, 0.94, 0.95, 1.0)
            bs.inputs['Roughness'].default_value = 0.42
            if 'Transmission Weight' in bs.inputs:
                bs.inputs['Transmission Weight'].default_value = 0.55
            MAT_CACHE[k] = m_
            return m_
        trans.inputs['Color'].default_value = (0.94, 0.98, 0.98, 1.0)
        gloss.inputs['Roughness'].default_value = 0.04
        links.new(fr.outputs[0], mix.inputs[0])
        links.new(trans.outputs[0], mix.inputs[1])
        links.new(gloss.outputs[0], mix.inputs[2])
        links.new(mix.outputs[0], out_n.inputs[0])
    elif k in ('swiatlo', 'ogien', 'oled'):
        ec = (1.0, 0.78, 0.52, 1.0) if k == 'swiatlo' else ((1.0, 0.42, 0.10, 1.0) if k == 'ogien' else (0.2, 0.72, 1.0, 1.0))
        bs.inputs['Emission Color'].default_value = ec
        bs.inputs['Emission Strength'].default_value = 5.5 if k == 'swiatlo' else (9.0 if k == 'ogien' else 3.0)
        bs.inputs['Roughness'].default_value = 0.2
    elif k == 'lustro':
        bs.inputs['Metallic'].default_value = 1.0
        bs.inputs['Roughness'].default_value = 0.015
    elif k in ('stal', 'chrom_cz', 'mosiadz', 'miedz'):
        bs.inputs['Metallic'].default_value = 0.95
        bs.inputs['Roughness'].default_value = 0.24 if k != 'chrom_cz' else 0.28
    elif k in ('auto_lakier', 'auto_lakier2'):
        bs.inputs['Metallic'].default_value = 0.72
        bs.inputs['Roughness'].default_value = 0.16
        if 'Coat Weight' in bs.inputs:
            bs.inputs['Coat Weight'].default_value = 0.85
            bs.inputs['Coat Roughness'].default_value = 0.05
    elif k == 'ekran':
        bs.inputs['Metallic'].default_value = 0.15
        bs.inputs['Roughness'].default_value = 0.05
        if 'Coat Weight' in bs.inputs:
            bs.inputs['Coat Weight'].default_value = 0.6
    elif k in ('tkanina', 'tkanina_jasna', 'boucle', 'akcent_syp', 'akcent_gab', 'akcent_sal'):
        bs.inputs['Roughness'].default_value = 0.92
        if 'Sheen Weight' in bs.inputs:
            bs.inputs['Sheen Weight'].default_value = 0.55
            bs.inputs['Sheen Roughness'].default_value = 0.6
        co = nodes.new('ShaderNodeTexCoord')
        ns = nodes.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 340.0 if k == 'boucle' else 220.0
        ns.inputs['Detail'].default_value = 8.0
        links.new(co.outputs['Object'], ns.inputs[0])
        mixc = nodes.new('ShaderNodeMix')
        mixc.data_type = 'RGBA'
        mixc.inputs['Factor'].default_value = 0.10
        mixc.inputs[6].default_value = col
        links.new(ns.outputs['Fac'], mixc.inputs[7])
        links.new(mixc.outputs[2], bs.inputs['Base Color'])
        bmp = nodes.new('ShaderNodeBump')
        bmp.inputs['Strength'].default_value = 0.28 if k == 'boucle' else 0.16
        bmp.inputs['Distance'].default_value = 0.0025
        links.new(ns.outputs['Fac'], bmp.inputs['Height'])
        links.new(bmp.outputs[0], bs.inputs['Normal'])
        if k == 'tkanina_jasna':
            # Półprzezroczysty len zasłon Wave
            transl = nodes.new('ShaderNodeBsdfTranslucent')
            transl.inputs['Color'].default_value = col
            mixs = nodes.new('ShaderNodeMixShader')
            mixs.inputs[0].default_value = 0.22
            links.new(bs.outputs[0], mixs.inputs[1])
            links.new(transl.outputs[0], mixs.inputs[2])
            links.new(mixs.outputs[0], out_n.inputs[0])
    elif k in ('dab', 'dab_ciemny', 'parkiet', 'panel', 'gres', 'gres_tech', 'plytka_laz', 'kamien', 'trawertyn', 'tynk', 'tynk_sufit', 'kaszmir', 'biel', 'plytka_ryf'):
        co = nodes.new('ShaderNodeTexCoord')
        vec = co.outputs['Object']
        ns = nodes.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 6.0 if k in ('kamien', 'trawertyn', 'gres', 'plytka_laz') else 45.0
        ns.inputs['Detail'].default_value = 6.0
        links.new(vec, ns.inputs[0])
        base_out = ns.outputs['Fac']

        if k in ('dab', 'dab_ciemny', 'parkiet', 'panel'):
            # Naturalny, szlachetny fornir dębowy (organiczne rozciągnięte usłojenie Noise+Wave BEZ sztucznych prążków!)
            mp = nodes.new('ShaderNodeMapping')
            mp.inputs['Scale'].default_value = (0.32, 3.2, 3.2) if k in ('parkiet', 'panel') else (3.0, 3.0, 0.22)
            links.new(vec, mp.inputs[0])
            ns_w = nodes.new('ShaderNodeTexNoise')
            ns_w.inputs['Scale'].default_value = 3.8
            ns_w.inputs['Detail'].default_value = 8.0
            ns_w.inputs['Roughness'].default_value = 0.62
            ns_w.inputs['Distortion'].default_value = 0.85
            links.new(mp.outputs[0], ns_w.inputs[0])
            wv = nodes.new('ShaderNodeTexWave')
            wv.wave_type = 'BANDS'
            wv.bands_direction = 'Y' if k in ('parkiet', 'panel') else 'X'
            wv.wave_profile = 'SIN'
            wv.inputs['Scale'].default_value = 0.65
            wv.inputs['Distortion'].default_value = 7.5
            wv.inputs['Detail'].default_value = 5.0
            wv.inputs['Detail Scale'].default_value = 1.8
            links.new(mp.outputs[0], wv.inputs[0])
            # Mieszamy 70% organicznego szumu włókien + 30% miękkiej fali słojów (koniec z efektem kartonu falistego!)
            m_pat = nodes.new('ShaderNodeMix')
            m_pat.data_type = 'FLOAT'
            m_pat.inputs['Factor'].default_value = 0.30
            links.new(ns_w.outputs['Fac'], m_pat.inputs['A'])
            links.new(wv.outputs['Fac'], m_pat.inputs['B'])
            col_dark = tuple(c * 0.72 for c in col[:3]) + (1.0,)
            mw = nodes.new('ShaderNodeMix')
            mw.data_type = 'RGBA'
            mw.inputs[6].default_value = col_dark
            mw.inputs[7].default_value = col
            links.new(m_pat.outputs['Result'], mw.inputs['Factor'])
            base_out = mw.outputs[2]

        mixc = nodes.new('ShaderNodeMix')
        mixc.data_type = 'RGBA'
        mixc.inputs['Factor'].default_value = 0.85 if k in ('dab', 'dab_ciemny', 'parkiet', 'panel') else (0.14 if k in ('trawertyn', 'kamien') else 0.05)
        mixc.inputs[6].default_value = col
        links.new(base_out, mixc.inputs[7])
        c_out = mixc.outputs[2]

        if k in ('parkiet', 'panel', 'gres', 'gres_tech', 'plytka_laz'):
            br = nodes.new('ShaderNodeTexBrick')
            links.new(vec, br.inputs[0])
            br.inputs['Scale'].default_value = 1.0
            br.inputs['Brick Width'].default_value = 1.80 if k == 'parkiet' else (1.38 if k == 'panel' else (1.20 if k in ('gres', 'plytka_laz') else 0.60))
            br.inputs['Row Height'].default_value = 0.18 if k == 'parkiet' else (0.19 if k == 'panel' else 0.60)
            br.inputs['Mortar Size'].default_value = 0.0022 if k in ('gres', 'plytka_laz', 'gres_tech') else 0.0014
            br.inputs['Mortar Smooth'].default_value = 0.2
            br.inputs['Mortar'].default_value = srgb_lin('9E968B') if k in ('gres', 'plytka_laz', 'gres_tech') else srgb_lin('6B4D30')
            if k in ('gres', 'gres_tech', 'plytka_laz'):
                br.offset = 0.0
            links.new(c_out, br.inputs['Color1'])
            links.new(c_out, br.inputs['Color2'])
            c_out = br.outputs['Color']
            bmp = nodes.new('ShaderNodeBump')
            bmp.inputs['Strength'].default_value = 0.22
            bmp.inputs['Distance'].default_value = 0.002
            links.new(br.outputs['Fac'], bmp.inputs['Height'])
            links.new(bmp.outputs[0], bs.inputs['Normal'])
        else:
            bmp = nodes.new('ShaderNodeBump')
            bmp.inputs['Strength'].default_value = 0.08 if k in ('tynk', 'tynk_sufit', 'kaszmir', 'biel') else 0.16
            bmp.inputs['Distance'].default_value = 0.0012
            links.new(ns.outputs['Fac'], bmp.inputs['Height'])
            links.new(bmp.outputs[0], bs.inputs['Normal'])

        links.new(c_out, bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value = (
            0.16 if k == 'kamien' else (0.36 if k in ('gres', 'plytka_laz', 'trawertyn') else
            (0.44 if k in ('dab', 'parkiet', 'panel') else (0.78 if k in ('tynk', 'tynk_sufit') else 0.56)))
        )

    MAT_CACHE[k] = m_
    return m_


# ====================================================================== KOLEKCJE I HELPERY GEOMETRII
COLL = {}


def get_coll(name):
    if name not in COLL:
        c = b.data.collections.new(name)
        s.collection.children.link(c)
        COLL[name] = c
    return COLL[name]


def link_obj(obj, cname):
    get_coll(cname).objects.link(obj)
    return obj


def set_smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True


def add_box(cname, name, cx, cy, cz, sx, sy, sz, mat, rot_z=0.0, bevel=0.002, subsurf=0):
    """Dodaje prostopadłościan w metrach z opcją fazowania i Subsurf (dla miękkich brył!)."""
    me = b.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = b.data.objects.new(name, me)
    ob.location = (cx, cy, cz)
    ob.rotation_euler = (0.0, 0.0, math.radians(rot_z))
    me.materials.append(get_mat(mat))
    link_obj(ob, cname)
    if bevel > 0 and subsurf == 0:
        bv = ob.modifiers.new('Bevel', 'BEVEL')
        bv.width = bevel
        bv.segments = 2
    if subsurf > 0:
        bv = ob.modifiers.new('EdgeBevel', 'BEVEL')
        bv.width = min(sx, sy, sz) * 0.14
        bv.segments = 2
        ss = ob.modifiers.new('Subsurf', 'SUBSURF')
        ss.levels = subsurf
        ss.render_levels = subsurf
        set_smooth(ob)
    return ob


def add_cyl(cname, name, cx, cy, cz, r, h, mat, segs=32, rot_x=0.0, rot_y=0.0, rot_z=0.0, bevel=0.0):
    me = b.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me)
    bm.free()
    ob = b.data.objects.new(name, me)
    ob.location = (cx, cy, cz)
    ob.rotation_euler = (math.radians(rot_x), math.radians(rot_y), math.radians(rot_z))
    me.materials.append(get_mat(mat))
    set_smooth(ob)
    if bevel > 0:
        bv = ob.modifiers.new('Bevel', 'BEVEL')
        bv.width = bevel
        bv.segments = 2
    link_obj(ob, cname)
    return ob


def add_sphere(cname, name, cx, cy, cz, rx, ry, rz, mat, segs=24):
    me = b.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=segs // 2, radius=1.0)
    bmesh.ops.scale(bm, vec=(rx, ry, rz), verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    ob = b.data.objects.new(name, me)
    ob.location = (cx, cy, cz)
    me.materials.append(get_mat(mat))
    set_smooth(ob)
    link_obj(ob, cname)
    return ob


def add_tube(cname, name, pts_m, radius, mat):
    """Tworzy gładką rurę 3D wzdłuż łamanej (PEX, miedź, baterie, kable, nóżki)."""
    cu = b.data.curves.new(name, type='CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts_m) - 1)
    for i, (px, py, pz) in enumerate(pts_m):
        sp.points[i].co = (px, py, pz, 1.0)
    ob = b.data.objects.new(name, cu)
    cu.materials.append(get_mat(mat))
    link_obj(ob, cname)
    return ob


def xf_local(x_mm, y_mm, w0, d0, rot_deg, lx, ly, lz):
    """Transformacja punktu lokalnego (front w -Y, tył w +d) do globalnych metrów."""
    rot = math.radians(rot_deg)
    w, d = (d0, w0) if rot_deg % 180 else (w0, d0)
    dx, dy = (lx - w / 2.0) / 1000.0, (ly - d / 2.0) / 1000.0
    cx, cy = (x_mm + w0 / 2.0) / 1000.0, (y_mm + d0 / 2.0) / 1000.0
    gx = cx + dx * math.cos(rot) - dy * math.sin(rot)
    gy = cy + dx * math.sin(rot) + dy * math.cos(rot)
    return gx, gy, lz / 1000.0


# ====================================================================== 1. BAZA ARCHITEKTONICZNA I P4 F (BEZ DUPLIKATÓW P4 POWODUJĄCYCH Z-FIGHTING!)
SKIP_P4 = {
    'P4.SCIANY', 'P4.STROP', 'P4.PODLOGA-P1', 'P4.PODLOGA-P2', 'P4.PLYTA-GRUNT',
    'P4.KOMINEK', 'P4.O1', 'P4.O11', 'P4.O5', 'P4.O6', 'P4.O7', 'P4.D-WC',
    'P4.L1-1.09', 'P4.L2-1.10', 'P4.L2-1.11', 'P4.K-O5', 'P4.K-O6',
    'P4.SCHODY', 'P4.Poz-0.5',
    # Wiatrołap 1.01 / Garderoba 1.12 wg RZUT_WERSJA 3: usunięto działówki SW07, wsch. SW08 i drzwi D-1.12!
    'Mur.SW07', 'Mur.SW08', 'Stol.D-1.12', 'Listwa.1.01', 'Listwa.1.12',
}
for k, t, n, v, f in BASE_MESHES:
    if k in SKIP_P4:
        continue
    me = b.data.meshes.new(k)
    me.from_pydata(v, [], f)
    me.update()
    ob = b.data.objects.new(f"{k} {n}".strip(), me)
    me.materials.append(get_mat(t))
    link_obj(ob, k.split('.')[0])
    if len(f) < 60 and not k.startswith(('Posadzka.', 'Sufit.', 'Mur.')):
        bv = ob.modifiers.new('Bevel', 'BEVEL')
        bv.width = 0.0018
        bv.segments = 2

# Zachowany zachodni fragment ścianki SW08 przy garażu (pod drzwi przesuwne 1.12 wg RZUT_WERSJA 3) + ciągła posadzka P1 pod dawną SW07/SW08!
add_box('Mur', 'SW08_zach_W3', 7.21, -6.44, 1.40, 1.30, 0.12, 2.80, 'tynk', bevel=0.002)
add_box('Posadzka', 'Posadzka_101_112_W3', 8.80, -7.35, -0.011, 2.15, 2.05, 0.02, 'gres', bevel=0.0)
add_box('Sufit', 'Sufit_101_112_W3', 8.80, -7.35, 2.89, 2.15, 2.05, 0.18, 'tynk_sufit', bevel=0.0)

# ====================================================================== 1B. NATURALNY OGRÓD I TARAS ZA OKNAMI (CZYSTY TARAS + TRAWNIK + HORYZONT!)
def build_garden_context():
    cn = 'Otoczenie_Ogrod'
    # Matowy naturalny trawnik wokół domu (bez sztucznych kul!)
    add_box(cn, 'Ogrod_trawnik', 9.0, -9.0, -0.34, 140.0, 140.0, 0.10, 'mech', bevel=0.0)
    # Taras południowy za oknami O5/O6 i sypialnią O4-S (deska tarasowa dębowa na z=-0.05)
    add_box(cn, 'Taras_poludnie', 11.2, -19.8, -0.09, 13.8, 4.6, 0.12, 'dab_ciemny', bevel=0.005)
    # Delikatne drewniane ogrodzenie w głębi działki (14 m od domu — naturalna linia horyzontu!)
    add_box(cn, 'Ogrodzenie_S', 11.0, -33.0, 0.65, 36.0, 0.18, 1.80, 'dab_ciemny', bevel=0.005)
    add_box(cn, 'Ogrodzenie_E', 29.0, -10.0, 0.65, 0.18, 36.0, 1.80, 'dab_ciemny', bevel=0.005)
    add_box(cn, 'Ogrodzenie_N', 12.0, 7.5, 0.65, 32.0, 0.18, 1.80, 'dab_ciemny', bevel=0.005)


build_garden_context()


# ====================================================================== 2. RZECZYWISTE FALUJĄCE ZASŁONY WAVE
def add_wave_curtain(cname, x0_m, y0_m, x1_m, y1_m, z0_m, z1_m, mat='tkanina_jasna'):
    """Tworzy realistyczną, sinusoidalnie pofalowaną zasłonę Wave o gładkim cieniowaniu."""
    L = math.hypot(x1_m - x0_m, y1_m - y0_m)
    if L < 0.15:
        return
    ang = math.atan2(y1_m - y0_m, x1_m - x0_m)
    nx_steps = max(24, int(L * 42))
    nz_steps = 10
    me = b.data.meshes.new(f'Zaslona_{cname}')
    bm = bmesh.new()
    grid = []
    amp = 0.048
    freq = max(3, int(L / 0.14))
    for iz in range(nz_steps + 1):
        row = []
        tz = iz / nz_steps
        zz = z0_m + (z1_m - z0_m) * tz
        sway = (1.0 - tz) * 0.012  # delikatne rozszerzenie ku podłodze
        for ix in range(nx_steps + 1):
            tx = ix / nx_steps
            lx = tx * L
            ly = (amp + sway) * math.sin(tx * freq * 2.0 * math.pi)
            gx = x0_m + lx * math.cos(ang) - ly * math.sin(ang)
            gy = y0_m + lx * math.sin(ang) + ly * math.cos(ang)
            row.append(bm.verts.new((gx, gy, zz)))
        grid.append(row)
    for iz in range(nz_steps):
        for ix in range(nx_steps):
            bm.faces.new((grid[iz][ix], grid[iz][ix + 1], grid[iz + 1][ix + 1], grid[iz + 1][ix]))
    bm.to_mesh(me)
    bm.free()
    ob = b.data.objects.new(f'Zaslona_{cname}', me)
    me.materials.append(get_mat(mat))
    set_smooth(ob)
    sol = ob.modifiers.new('Solid', 'SOLIDIFY')
    sol.thickness = 0.004
    link_obj(ob, 'Zaslony')


# Karnisze + zasłony Wave dla salonu (O5), jadalni (O6), sypialni (O4-S) i gabinetu (O4-N, O3-E)
# 1.09 Salon O5 (pakiety po bokach przeszklenia 10,10..12,86)
add_wave_curtain('O5_L', 9.34, -17.22, 10.18, -17.22, 0.02, 2.74, 'tkanina_jasna')
add_wave_curtain('O5_P', 12.74, -17.22, 13.38, -17.22, 0.02, 2.74, 'tkanina_jasna')
add_box('Zaslony', 'Maskownica_O5', 11.36, -17.23, 2.73, 4.14, 0.14, 0.14, 'tynk_sufit', bevel=0.001)
# 1.10 Jadalnia O6
add_wave_curtain('O6_L', 5.60, -13.10, 6.12, -13.10, 0.02, 2.74, 'tkanina_jasna')
add_wave_curtain('O6_P', 8.48, -13.10, 8.96, -13.10, 0.02, 2.74, 'tkanina_jasna')
add_box('Zaslony', 'Maskownica_O6', 7.28, -13.11, 2.73, 3.40, 0.14, 0.14, 'tynk_sufit', bevel=0.001)
# 1.07 Sypialnia O4-S
add_wave_curtain('O4S_L', 13.90, -17.22, 14.48, -17.22, 0.02, 2.74, 'tkanina_jasna')
add_wave_curtain('O4S_P', 16.08, -17.22, 17.38, -17.22, 0.02, 2.74, 'tkanina_jasna')
add_box('Zaslony', 'Maskownica_O4S', 15.64, -17.23, 2.73, 3.56, 0.14, 0.14, 'tynk_sufit', bevel=0.001)
# 1.04 Gabinet O4-N i O3-E
add_wave_curtain('O4N_L', 14.32, -3.86, 14.66, -3.86, 0.02, 2.74, 'tkanina_jasna')
add_wave_curtain('O4N_P', 15.64, -3.86, 15.98, -3.86, 0.02, 2.74, 'tkanina_jasna')
add_wave_curtain('O3E_L', 17.55, -5.96, 17.55, -5.62, 0.02, 2.74, 'tkanina_jasna')
add_wave_curtain('O3E_P', 17.55, -4.82, 17.55, -4.48, 0.02, 2.74, 'tkanina_jasna')


# ====================================================================== 3. REALISTYCZNA ROŚLINNOŚĆ (FIKUSY / OLIWKI)
def add_plant(cname, name, x_m, y_m, h_m=1.65, pot_r=0.19):
    add_cyl(cname, f'{name}_donica', x_m, y_m, 0.19, pot_r, 0.38, 'glina', segs=32, bevel=0.012)
    add_cyl(cname, f'{name}_ziemia', x_m, y_m, 0.365, pot_r - 0.015, 0.02, 'dab_ciemny', segs=24)
    # 3 rozgałęzione pnie
    for b_idx, (dx, dy, bh) in enumerate([(0.0, 0.0, h_m * 0.72), (-0.06, 0.05, h_m * 0.58), (0.07, -0.04, h_m * 0.62)]):
        add_tube(cname, f'{name}_pien_{b_idx}', [
            (x_m, y_m, 0.34),
            (x_m + dx * 0.5, y_m + dy * 0.5, 0.34 + (bh - 0.34) * 0.5),
            (x_m + dx, y_m + dy, bh),
        ], 0.014 - b_idx * 0.002, 'dab_ciemny')
    # 38 zakrzywionych liści
    for j in range(38):
        ang = j * 2.39996
        t = j / 38.0
        rr = 0.09 + 0.24 * math.sin(t * math.pi)
        zz = 0.68 + t * (h_m - 0.72)
        lx = x_m + rr * math.cos(ang)
        ly = y_m + rr * math.sin(ang)
        add_tube(cname, f'{name}_gal_{j}', [(x_m, y_m, zz - 0.08), (lx, ly, zz)], 0.003, 'dab_ciemny')
        leaf = add_sphere(cname, f'{name}_lisc_{j}', lx, ly, zz, 0.055, 0.105, 0.008, 'mech', segs=12)
        leaf.rotation_euler = (math.radians(28 + (j % 3) * 14), math.radians(-12 + (j % 4) * 8), ang)


# ====================================================================== 4. SALON 1.09 — RZEŹBIONE MEBLE SUBSURF + NAPRAWIONA ERGONOMIA!
# A. Sofa modułowa Sits 300×105 + szezlong 170 (ściana zach. x=9.275, środek y=-15.10, front na wschód +X)
def build_salon_109():
    cn = 'Salon_109'
    # Dywan wełniany pod strefą wypoczynku
    add_box(cn, 'S_Dywan', 11.15, -15.25, 0.008, 3.10, 3.45, 0.016, 'tkanina_jasna', bevel=0.004)
    # Korpus główny sofy (x 9.36..10.42, y -16.60..-13.60) + szezlong (x 10.42..11.08, y -16.60..-15.55)
    for lx in (9.46, 10.32):
        for ly in (-16.48, -15.10, -13.72):
            add_cyl(cn, f'Sofa_noga_{lx}_{ly}', lx, ly, 0.04, 0.022, 0.08, 'antracyt', segs=16)
    add_cyl(cn, 'Sofa_noga_sz1', 10.98, -16.48, 0.04, 0.022, 0.08, 'antracyt', segs=16)
    add_cyl(cn, 'Sofa_noga_sz2', 10.98, -15.65, 0.04, 0.022, 0.08, 'antracyt', segs=16)
    # Baza tapicerowana
    add_box(cn, 'Sofa_baza', 9.89, -15.10, 0.16, 1.04, 2.98, 0.16, 'boucle', subsurf=2)
    add_box(cn, 'Sofa_szez_baza', 10.72, -16.08, 0.16, 0.72, 1.02, 0.16, 'boucle', subsurf=2)
    # Miękkie podłokietniki
    add_box(cn, 'Sofa_podl_N', 9.89, -13.72, 0.42, 1.04, 0.24, 0.44, 'boucle', subsurf=2)
    add_box(cn, 'Sofa_podl_S', 10.05, -16.48, 0.42, 1.36, 0.24, 0.44, 'boucle', subsurf=2)
    # Oparcie tylne
    add_box(cn, 'Sofa_oparcie', 9.48, -15.10, 0.56, 0.24, 2.94, 0.56, 'boucle', subsurf=2)
    # 3 głębokie miękkie poduchy siedziskowe + poducha szezlonga
    for iy, cy in enumerate((-14.22, -15.10, -16.00)):
        sx = 1.48 if iy == 2 else 0.84
        cx = 10.30 if iy == 2 else 9.98
        add_box(cn, f'Sofa_siedz_{iy}', cx, cy, 0.34, sx, 0.86, 0.20, 'boucle', subsurf=2)
        # Poducha oparciowa pochylona
        op = add_box(cn, f'Sofa_op_pod_{iy}', 9.68, cy, 0.63, 0.22, 0.82, 0.40, 'boucle', subsurf=2)
        op.rotation_euler = (0.0, math.radians(-14), 0.0)
    # Poduszki dekoracyjne (5 szt. w kolorach akcentowych len / ciepły karmel / szałwia)
    deko = [
        (9.82, -13.98, 0.58, 0.14, 0.44, 0.40, 'akcent_sal', 18, -16),
        (9.84, -14.32, 0.55, 0.13, 0.38, 0.36, 'tkanina_jasna', -12, -18),
        (9.84, -15.15, 0.56, 0.13, 0.42, 0.38, 'tkanina', 8, -15),
        (9.84, -15.95, 0.58, 0.14, 0.44, 0.40, 'akcent_sal', -22, -16),
        (9.92, -16.24, 0.54, 0.13, 0.36, 0.34, 'tkanina_jasna', 32, -14),
    ]
    for idx, (px, py, pz, sx, sy, sz, mt, rz, ry) in enumerate(deko):
        pd = add_box(cn, f'Sofa_pod_{idx}', px, py, pz, sx, sy, sz, mt, rot_z=rz, subsurf=2)
        pd.rotation_euler = (0.0, math.radians(ry), math.radians(rz))

    # B. Owalny stolik kawowy dębowy 115 × 65 × 38 (oś 11.18, -15.02)
    sx, sy = 11.18, -15.02
    blat = add_cyl(cn, 'Stolik_blat', sx, sy, 0.365, 0.325, 0.032, 'dab', segs=48, bevel=0.008)
    blat.scale = (1.0, 1.77, 1.0)  # 0,65 × 1,15 m owal!
    for dy in (-0.30, 0.30):
        ng = add_cyl(cn, f'Stolik_noga_{dy}', sx, sy + dy, 0.175, 0.12, 0.35, 'dab', segs=32, bevel=0.006)
        ng.scale = (1.25, 0.52, 1.0)
    # Dekoracja na stoliku: taca ceramiczna + 2 książki albumowe + kubek
    add_cyl(cn, 'Stolik_taca', sx, sy - 0.18, 0.392, 0.13, 0.022, 'glina', segs=32, bevel=0.004)
    add_box(cn, 'Stolik_ksiazka1', sx + 0.03, sy + 0.22, 0.396, 0.24, 0.31, 0.026, 'len', rot_z=8, bevel=0.002)
    add_box(cn, 'Stolik_ksiazka2', sx + 0.02, sy + 0.21, 0.420, 0.21, 0.27, 0.022, 'kaszmir', rot_z=15, bevel=0.002)

    # C. NOWY KOMPAKTOWY FOTEL OBROTOWY BOUCLÉ 72×74 (Noti Clapp) w naprawionej osi (11.82, -13.76) -> przejście 80,5 cm!
    fx, fy, frot = 11.82, -13.76, -42.0
    add_cyl(cn, 'Fotel_baza', fx, fy, 0.02, 0.26, 0.035, 'antracyt', segs=36, bevel=0.004)
    add_cyl(cn, 'Fotel_trzon', fx, fy, 0.14, 0.032, 0.22, 'antracyt', segs=20)
    add_cyl(cn, 'Fotel_siedzisko', fx, fy, 0.34, 0.33, 0.18, 'boucle', segs=40, bevel=0.05)
    # Bezszwowe, gładkie oparcie kubełkowe w jednej siatce bmesh + Solidify + Subsurf (ZERO szwów!)
    me_f = b.data.meshes.new('Fotel_oparcie_smooth')
    bm_f = bmesh.new()
    n_arc = 28
    r_in, r_out = 0.24, 0.35
    z_lo, z_hi = 0.32, 0.77
    ring_lo_in, ring_hi_in, ring_lo_out, ring_hi_out = [], [], [], []
    for j in range(n_arc + 1):
        t = j / n_arc
        ang = math.radians(frot + 180 - 102 + t * 204)
        # Delikatne obniżenie podłokietników na końcach łuku
        z_top = z_hi - 0.11 * ((2 * t - 1.0) ** 4)
        ca, sa = math.cos(ang), math.sin(ang)
        ring_lo_in.append(bm_f.verts.new((fx + r_in * ca, fy + r_in * sa, z_lo)))
        ring_hi_in.append(bm_f.verts.new((fx + (r_in + 0.02) * ca, fy + (r_in + 0.02) * sa, z_top)))
        ring_lo_out.append(bm_f.verts.new((fx + r_out * ca, fy + r_out * sa, z_lo)))
        ring_hi_out.append(bm_f.verts.new((fx + (r_out + 0.015) * ca, fy + (r_out + 0.015) * sa, z_top)))
    for j in range(n_arc):
        bm_f.faces.new((ring_lo_out[j], ring_lo_out[j + 1], ring_hi_out[j + 1], ring_hi_out[j]))
        bm_f.faces.new((ring_lo_in[j + 1], ring_lo_in[j], ring_hi_in[j], ring_hi_in[j + 1]))
        bm_f.faces.new((ring_hi_out[j], ring_hi_out[j + 1], ring_hi_in[j + 1], ring_hi_in[j]))
        bm_f.faces.new((ring_lo_in[j], ring_lo_in[j + 1], ring_lo_out[j + 1], ring_lo_out[j]))
    bm_f.faces.new((ring_lo_in[0], ring_lo_out[0], ring_hi_out[0], ring_hi_in[0]))
    bm_f.faces.new((ring_lo_out[-1], ring_lo_in[-1], ring_hi_in[-1], ring_hi_out[-1]))
    bmesh.ops.recalc_face_normals(bm_f, faces=bm_f.faces)
    bm_f.to_mesh(me_f)
    bm_f.free()
    ob_f = b.data.objects.new('Fotel_oparcie_smooth', me_f)
    me_f.materials.append(get_mat('boucle'))
    bv_f = ob_f.modifiers.new('Bevel', 'BEVEL')
    bv_f.width = 0.022
    bv_f.segments = 2
    ss_f = ob_f.modifiers.new('Subsurf', 'SUBSURF')
    ss_f.levels = 2
    ss_f.render_levels = 2
    set_smooth(ob_f)
    link_obj(ob_f, cn)
    add_box(cn, 'Fotel_poduszka', fx - 0.06, fy + 0.06, 0.50, 0.11, 0.30, 0.28, 'akcent_sal', rot_z=frot + 10, subsurf=2)

    # D. Realistyczny Fikus dębolistny przy oknie O5 + lampa podłogowa przy szezlongu
    add_plant(cn, 'Fikus_109', 13.06, -16.84, h_m=1.82, pot_r=0.20)
    # Lampa podłogowa (9.56, -16.86)
    add_cyl(cn, 'Lampa_podl_baza', 9.56, -16.86, 0.015, 0.16, 0.03, 'chrom_cz', segs=32)
    add_tube(cn, 'Lampa_podl_ramie', [(9.56, -16.86, 0.03), (9.56, -16.86, 1.48), (9.78, -16.65, 1.54), (9.88, -16.55, 1.45)], 0.011, 'chrom_cz')
    add_cyl(cn, 'Lampa_podl_klosz', 9.88, -16.55, 1.40, 0.14, 0.16, 'tkanina_jasna', segs=32)
    add_sphere(cn, 'Lampa_podl_zar', 9.88, -16.55, 1.38, 0.04, 0.04, 0.04, 'swiatlo')


build_salon_109()


# ====================================================================== 5. SZCZEGÓŁOWE MEBLE PT02 (1.01–1.08, 1.12, 1.14, 1.15)
def build_room_furniture():
    # Kolekcje sterowalne do otwierania szaf i rozdzielnic!
    for k, a in MODEL['meble'].items():
        pom, t, x, y, w0, d0, h, f, opis, etap, prod = a
        rot = {'S': 0, 'N': 180, 'E': 90, 'W': 270}.get(f, 0)      # kierunki skośne (rowery w garażu, np. SE): obrys jest już ukośny, bez obrotu
        w, d = (d0, w0) if rot % 180 else (w0, d0)
        cn = f'Meb_{pom.replace(".", "_")}'

        def lbox(name, lx0, lx1, ly0, ly1, lz0, lz1, mat, bevel=0.002, subsurf=0, col_ov=None):
            cx, cy, cz = xf_local(x, y, w0, d0, rot, (lx0 + lx1) / 2, (ly0 + ly1) / 2, (lz0 + lz1) / 2)
            return add_box(col_ov or cn, f'{k}_{name}', cx, cy, cz, (lx1 - lx0) / 1000, (ly1 - ly0) / 1000, (lz1 - lz0) / 1000, mat, rot_z=rot, bevel=bevel, subsurf=subsurf)

        def lcyl(name, lx, ly, lz0, lz1, r_mm, mat, col_ov=None):
            cx, cy, cz = xf_local(x, y, w0, d0, rot, lx, ly, (lz0 + lz1) / 2)
            return add_cyl(col_ov or cn, f'{k}_{name}', cx, cy, cz, r_mm / 1000, (lz1 - lz0) / 1000, mat, segs=32, bevel=0.002)

        if t == 'okladzina_w3':
            # ZATWIERDZONY WARIANT A v5 (konsola w narożniku przy Dz1 + przesunięte lustra -> 119 cm bezpiecznego dębu przy drzwiach loftowych 95 cm!):
            # - Panel 1 w narożniku przy Dz1: 0..300 (30 cm)
            # - Wąskie lustro 1 (za konsolą): 300..680 (38 cm)
            # - Wąski filar dębowy (kończy konsolę równo na 1100!): 680..1100 (42 cm)
            # - Szerokie główne lustro 2 (pełna sylwetka, zawężone do 110 cm): 1100..2200 (110 cm)
            # - Bezpieczny pas dębu przy ściance loftowej (2 równe panele 59,5+59,5 cm = 119 cm > 95 cm drzwi!): 2200..2795 i 2795..3389
            panels = [(0, 300), (680, 1100), (2200, 2795), (2795, w)]
            for j, (x0p, x1p) in enumerate(panels):
                lbox(f'panD_{j}', x0p + 2, x1p - 2, 0, d, 0, 2098, 'dab', bevel=0.0015, col_ov='WariantA_Lustro')
                lbox(f'panG_{j}', x0p + 2, x1p - 2, 0, d, 2102, h, 'dab', bevel=0.0015, col_ov='WariantA_Lustro')
                lbox(f'fuga_{j}', x0p + 2, x1p - 2, 12, d, 2098, 2102, 'antracyt', bevel=0.0, col_ov='WariantA_Lustro')
            mirrors = [(300, 680), (1100, 2200)]  # (38 cm wąskie za konsolą w narożniku, 110 cm szerokie główne — 119 cm bezpiecznego dębu przed drzwiami!)
            for j, (m0, m1) in enumerate(mirrors):
                lbox(f'lust_{j}', m0 + 5, m1 - 5, 22, d, 0, h - 5, 'lustro', bevel=0.0005, col_ov='WariantA_Lustro')
                lbox(f'ledL_{j}', m0 + 1, m0 + 7, 14, 24, 6, h - 6, 'swiatlo', bevel=0.0, col_ov='WariantA_Lustro')
                lbox(f'ledP_{j}', m1 - 7, m1 - 1, 14, 24, 6, h - 6, 'swiatlo', bevel=0.0, col_ov='WariantA_Lustro')
                lbox(f'ledG_{j}', m0 + 7, m1 - 7, 14, 24, h - 8, h - 2, 'swiatlo', bevel=0.0, col_ov='WariantA_Lustro')

            # WARIANT B (OPCJA DO PORÓWNANIA — 1:1 wg inspiracji nr 2 z 09.11.2026: półokrągłe lustro z LED + ryfle + 3 lampy + konsola taupe!)
            # Pas ciemnych dębowych lameli/ryfli przy drzwiach (lx = 460..1120)
            lbox('vb_tlo', 460, 1120, 22, d, 80, h, 'antracyt', bevel=0.0, col_ov='WariantB_Lustro')
            for il in range(15):
                lx_r = 468 + il * 43
                lbox(f'vb_lam_{il}', lx_r, lx_r + 22, 0, 24, 80, h, 'dab_ciemny', bevel=0.0015, col_ov='WariantB_Lustro')
            # Duże półokrągłe lustro (pionowa krawędź przy ściance loftowej lx=2940, łuk R=1220 mm otwiera się ku drzwiom, zachodząc lekko za konsolę jak na zdj. 2!)
            R_m = 1.22
            zc_m = 1.44
            y_edge = -4.915 - 2.940  # krawędź pionowa od strony ścianki loftowej (-7.855 m) -> łuk sięga -6.635 m (nachodzi nad prawy skraj konsoli!)
            n_arc = 48
            for is_frame, dr_m, x_f, x_b, mat_m, nm_m in [
                (True,  0.012, 11.498, 11.516, 'antracyt', 'vb_lust_rama'),
                (False, 0.000, 11.495, 11.504, 'lustro',   'vb_lust_tafla'),
                (True,  0.004, 11.514, 11.522, 'swiatlo',  'vb_lust_led'),
            ]:
                me_s = b.data.meshes.new(nm_m)
                bm_s = bmesh.new()
                rr = R_m + dr_m
                f_verts, b_verts = [], []
                for ia in range(n_arc + 1):
                    ang = -math.pi / 2.0 + math.pi * (ia / n_arc)
                    yy = y_edge + rr * math.cos(ang)  # otwiera się na północ (+Y ku drzwiom!)
                    zz = zc_m + rr * math.sin(ang)
                    f_verts.append(bm_s.verts.new((x_f, yy, zz)))
                    b_verts.append(bm_s.verts.new((x_b, yy, zz)))
                bm_s.faces.new(f_verts)
                bm_s.faces.new(list(reversed(b_verts)))
                for ia in range(n_arc):
                    bm_s.faces.new((f_verts[ia], b_verts[ia], b_verts[ia + 1], f_verts[ia + 1]))
                bm_s.faces.new((f_verts[-1], b_verts[-1], b_verts[0], f_verts[0]))
                bmesh.ops.recalc_face_normals(bm_s, faces=bm_s.faces)
                bm_s.to_mesh(me_s)
                bm_s.free()
                ob_s = b.data.objects.new(nm_m, me_s)
                me_s.materials.append(get_mat(mat_m))
                link_obj(ob_s, 'WariantB_Lustro')
            # Podwieszana konsola taupe/kaszmir (lx = 640..1780, gł. 270, h=740..940) efektownie zachodząca na dolny łuk półokrągłego lustra (1:1 jak na zdj. 2!)
            lbox('vb_kons_korp', 640, 1780, -250, 0, 740, 940, 'greige', bevel=0.003, col_ov='WariantB_Lustro')
            lbox('vb_kons_fr1', 643, 1208, -268, -249, 743, 937, 'greige', bevel=0.002, col_ov='WariantB_Lustro')
            lbox('vb_kons_fr2', 1212, 1777, -268, -249, 743, 937, 'greige', bevel=0.002, col_ov='WariantB_Lustro')
            # Wazony ceramiczne na konsoli Wariantu B
            lcyl('vb_waz1', 880, -135, 940, 1150, 48, 'tkanina_jasna', col_ov='WariantB_Lustro')
            lcyl('vb_waz2', 1420, -135, 940, 1085, 42, 'chrom_cz', col_ov='WariantB_Lustro')
            lcyl('vb_waz3', 1535, -135, 940, 1030, 38, 'chrom_cz', col_ov='WariantB_Lustro')
            # 3 smukłe lampy wiszące (czarne tuby/szkło) nad konsolą na tle lameli (dokładnie jak na zdj. 2!)
            for ip, (plx, pz) in enumerate([(760, 1720), (880, 1920), (990, 1810)]):
                lcyl(f'vb_kab_{ip}', plx, -155, pz + 240, h, 3, 'antracyt', col_ov='WariantB_Lustro')
                lcyl(f'vb_op_{ip}', plx, -155, pz + 80, pz + 240, 16, 'chrom_cz', col_ov='WariantB_Lustro')
                lcyl(f'vb_szk_{ip}', plx, -155, pz, pz + 85, 22, 'swiatlo', col_ov='WariantB_Lustro')

        elif t == 'konsola_w3':
            # Lekka, lewitująca konsola-szufladka DREWNOPODOBNA (dąb naturalny spójny z panelami — wg decyzji inwestora + inspiracji nr 1 z 09.11.2026!)
            # Wymiary 105×25×15 cm (h +760…+910), 2 bezuchwytowe szufladki na klik, pod spodem ustawiona miękka okrągła pufa E04!
            lbox('blat', 0, w, 0, d, 892, 910, 'dab', bevel=0.003, col_ov='WariantA_Lustro')
            lbox('korp', 0, w, 18, d, 760, 892, 'dab', bevel=0.002, col_ov='WariantA_Lustro')
            lbox('fr1', 2, w / 2 - 2, 0, 19, 762, 890, 'dab', bevel=0.002, col_ov='WariantA_Lustro')
            lbox('fr2', w / 2 + 2, w - 2, 0, 19, 762, 890, 'dab', bevel=0.002, col_ov='WariantA_Lustro')
            # Elegancka dekoracja: ciemna szklana karafka-dyfuzor z czarnymi patyczkami + mała kamienna miseczka na klucze
            lcyl('miska', 240, d * 0.52, 910, 936, 68, 'kamien', col_ov='WariantA_Lustro')
            lcyl('dyf', w - 210, d * 0.50, 910, 1020, 32, 'chrom_cz', col_ov='WariantA_Lustro')
            for si, ang_s in enumerate((-20, -8, 4, 16, 26)):
                p1 = xf_local(x, y, w0, d0, rot, w - 210, d * 0.50, 1015)
                p2 = xf_local(x, y, w0, d0, rot, w - 210 + ang_s * 2.1, d * 0.50 + (si - 2.0) * 12, 1185)
                add_tube('WariantA_Lustro', f'{k}_pat_{si}', [p1, p2], 0.0022, 'antracyt')

        elif t in ('drzwi_wiat', 'scianka_loft'):
            # PRZESZKLONA ŚCIANKA LOFTOWA DO SUFITU (2800 mm!) z drzwiami loftowymi do sufitu — wg uwagi inwestora!
            # Lokalnie front na N: lx=0 to wschód (SW09 x=11525), lx=w (1625) to zachód (blok E12a / SW06 x=9900)
            # Rama zewnętrzna aluminiowo-stalowa czarny mat RAL 9005 (32 × 48 mm)
            lbox('rama_L', 0, 32, 0, d, 0, h, 'antracyt', bevel=0.0015)
            lbox('rama_P', w - 32, w, 0, d, 0, h, 'antracyt', bevel=0.0015)
            lbox('rama_G', 32, w - 32, 0, d, h - 32, h, 'antracyt', bevel=0.0015)
            # Słupek pośredni między drzwiami (szer. skrzydła 950 mm, światło 910 mm) a stałą witryną (579 mm)
            sl0, sl1 = 982, 1014
            lbox('slup', sl0, sl1, 0, d, 0, h - 32, 'antracyt', bevel=0.0015)
            # Skrzydło drzwi loftowych DO SUFITU (lx = 36..978, h = 8..2764) — 4 równe pola szprosami na z=700, 1400, 2100 mm!
            lbox('drz_L', 36, 66, 6, d - 6, 8, h - 36, 'antracyt', bevel=0.0015)
            lbox('drz_P', 948, 978, 6, d - 6, 8, h - 36, 'antracyt', bevel=0.0015)
            lbox('drz_D', 66, 948, 6, d - 6, 8, 42, 'antracyt', bevel=0.0015)
            lbox('drz_G', 66, 948, 6, d - 6, h - 66, h - 36, 'antracyt', bevel=0.0015)
            lbox('drz_szklo', 66, 948, d / 2 - 4, d / 2 + 4, 42, h - 66, 'szklo', bevel=0.0)
            for zs in (700, 1400, 2100):
                lbox(f'drz_szpr_{zs}', 66, 948, 12, d - 12, zs - 9, zs + 9, 'antracyt', bevel=0.001)
            # Minimalistyczny czarny pionowy pochwyt drzwi loftowych po obu stronach (przy słupku pośrednim)
            lbox('poch_N', 918, 932, -26, -14, 920, 1240, 'antracyt', bevel=0.002)
            lbox('poch_N1', 920, 930, -14, 6, 940, 954, 'antracyt', bevel=0.001)
            lbox('poch_N2', 920, 930, -14, 6, 1206, 1220, 'antracyt', bevel=0.001)
            lbox('poch_S', 918, 932, d + 14, d + 26, 920, 1240, 'antracyt', bevel=0.002)
            lbox('poch_S1', 920, 930, d - 6, d + 14, 940, 954, 'antracyt', bevel=0.001)
            lbox('poch_S2', 920, 930, d - 6, d + 14, 1206, 1220, 'antracyt', bevel=0.001)
            # Stała witryna boczna DO SUFITU (lx = 1014..w-32) — identyczny rytm szprosów na z=700, 1400, 2100 mm!
            lbox('wit_D', sl1, w - 32, 4, d - 4, 0, 32, 'antracyt', bevel=0.0015)
            lbox('wit_szklo', sl1, w - 32, d / 2 - 4, d / 2 + 4, 32, h - 32, 'szklo', bevel=0.0)
            for zs in (700, 1400, 2100):
                lbox(f'wit_szpr_{zs}', sl1, w - 32, 12, d - 12, zs - 9, zs + 9, 'antracyt', bevel=0.001)

        elif t == 'blok_wiat':
            # W 100% ZAMKNIĘTA wysoka szafa od strony wiatrołapu (bez wnęki/siedziska, wg decyzji inwestora!),
            # równo z SW06 (x=9900) i płynnie przechodząca w zaoblony narożnik R=240 mm w E12b!
            # 3 równe pełne skrzydła dębowe (po ~570 mm) z poziomym podziałem +2100 zgranym ze ścianką loftową!
            lbox('cok', 0, w, 40, d, 0, 80, 'cokol', bevel=0.001)
            lbox('korp', 0, w, 20, d, 80, h, 'dab', bevel=0.002)
            n_sk = 3
            sw_s = w / n_sk
            for js in range(n_sk):
                x0s, x1s = js * sw_s, (js + 1) * sw_s
                lbox(f'frD_{js}', x0s + 2, x1s - 2, 0, 19, 82, 2096, 'dab', bevel=0.0018)
                lbox(f'frG_{js}', x0s + 2, x1s - 2, 0, 19, 2104, h - 2, 'dab', bevel=0.0018)
                lbox(f'fuga_{js}', x0s + 2, x1s - 2, 10, 22, 2096, 2104, 'antracyt', bevel=0.0)
            # Smukłe czarne pionowe uchwyty na styku skrzydeł (spokojny minimalizm)
            lbox('uch_0', sw_s - 34, sw_s - 22, -14, 0, 960, 1260, 'antracyt', bevel=0.001)
            lbox('uch_1', sw_s + 22, sw_s + 34, -14, 0, 960, 1260, 'antracyt', bevel=0.001)
            lbox('uch_2', 2 * sw_s + 22, 2 * sw_s + 34, -14, 0, 960, 1260, 'antracyt', bevel=0.001)

        elif t == 'siedz_wneka':
            # Wnęka siedziskowa wewnątrz garderoby 1.12 (94,4×48,5 cm, za plecami E12a wg RZUT_WERSJA 3!)
            lbox('cok', 0, w, 40, d, 0, 80, 'cokol', bevel=0.001)
            lbox('bokL', 0, 22, 0, d, 80, h, 'dab', bevel=0.002)
            lbox('bokP', w - 22, w, 0, d, 80, h, 'dab', bevel=0.002)
            lbox('dol', 22, w - 22, 0, d, 80, 385, 'dab', bevel=0.002)
            lbox('siedz_pod', 26, w - 26, 12, d - 15, 385, 465, 'boucle', subsurf=2)
            n_pik = 6
            pw_p = (w - 52) / n_pik
            for jp in range(n_pik):
                lbox(f'pik_{jp}', 26 + jp * pw_p + 2, 26 + (jp + 1) * pw_p - 2, d - 58, d - 8, 468, 2088, 'tkanina_jasna', subsurf=2)
            for jh in range(4):
                hx = 115 + jh * ((w - 230) / 3.0)
                lbox(f'hak_{jh}', hx - 10, hx + 10, d - 95, d - 52, 1680, 1730, 'antracyt', bevel=0.003)
            lbox('pod_dek', 60, 340, 110, 250, 465, 740, 'akcent_syp', subsurf=2)
            lbox('gora', 22, w - 22, 0, d, 2100, h, 'dab', bevel=0.002)
            lbox('led_siedz', 32, w - 32, 35, 50, 2088, 2100, 'swiatlo', bevel=0.0)

        elif t == 'szafka_buty':
            # Zamknięta zabudowa na buty od północy z PŁYNNYM ZAOBLONYM NAROŻNIKIEM R=240 mm od strony wiatrołapu (wg decyzji inwestora!)
            # Lokalnie (front N, rot=180): lx=0 to wschód (x=9900, lico E12a!), lx=240 to koniec łuku (x=9660), lx=w (1045) to zachód (x=8855)!
            # ly=0 to północ (y=-6350), ly=240 to styk z E12a (y=-6590), ly=d (430) to tył (y=-6780).
            R_c = 240.0
            # 1. Zaoblony ćwierćwalec narożnika R=240 mm (środek lokalny lx=240, ly=240 -> globalny x=9660, y=-6590), w 3 segmentach Z (cokół, dół, fuga, góra)
            def add_qarc(nm_q, z0_mm, z1_mm, rad_mm, mat_q):
                me_q = b.data.meshes.new(f'{k}_{nm_q}')
                bm_q = bmesh.new()
                n_s = 32
                pts_2d = [(R_c, R_c)]
                for iseg in range(n_s + 1):
                    ang = math.pi * 0.5 * (iseg / n_s)  # 0 => (0, R_c) lico E12a; pi/2 => (R_c, 0) lico N E12b!
                    lx_a = R_c - rad_mm * math.cos(ang)
                    ly_a = R_c - rad_mm * math.sin(ang)
                    pts_2d.append((lx_a, ly_a))
                bot_v = [bm_q.verts.new(xf_local(x, y, w0, d0, rot, px, py, z0_mm)) for px, py in pts_2d]
                top_v = [bm_q.verts.new(xf_local(x, y, w0, d0, rot, px, py, z1_mm)) for px, py in pts_2d]
                bm_q.faces.new(list(reversed(bot_v)))
                bm_q.faces.new(top_v)
                nn = len(pts_2d)
                for ii in range(nn):
                    jj = (ii + 1) % nn
                    bm_q.faces.new((bot_v[ii], bot_v[jj], top_v[jj], top_v[ii]))
                bmesh.ops.recalc_face_normals(bm_q, faces=bm_q.faces)
                bm_q.to_mesh(me_q)
                bm_q.free()
                for poly in me_q.polygons:
                    if abs(poly.normal.z) < 0.5:
                        poly.use_smooth = True
                ob_q = b.data.objects.new(f'{k}_{nm_q}', me_q)
                me_q.materials.append(get_mat(mat_q))
                link_obj(ob_q, cn)

            add_qarc('arc_cok', 0, 80, R_c - 40, 'cokol')
            add_qarc('arc_D', 82, 2096, R_c, 'dab')
            add_qarc('arc_fuga', 2096, 2104, R_c - 8, 'antracyt')
            add_qarc('arc_G', 2104, h - 2, R_c, 'dab')

            # 2. Wypełnienie za łukiem odsunięte od lica E12a (lx=28..R_c) — zero Z-fightingu z frontami E12a!
            lbox('korp_arc', 28, R_c, R_c, d, 80, h, 'dab', bevel=0.001)
            lbox('cok_arc', 40, R_c, R_c, d, 0, 80, 'cokol', bevel=0.001)

            # 3. Prosty odcinek północny szafki na buty (lx=240..w, czyli 805 mm = 2 równe zamknięte fronty dębowe po 400 mm w tej samej linii +2100!)
            lbox('cok', R_c, w, 40, d, 0, 80, 'cokol', bevel=0.001)
            lbox('korp', R_c, w, 20, d, 80, h, 'dab', bevel=0.002)
            mid_x = R_c + (w - R_c) / 2.0
            lbox('frL', R_c + 2, mid_x - 2, 0, 19, 82, 2096, 'dab', bevel=0.0018)
            lbox('frP', mid_x + 2, w - 2, 0, 19, 82, 2096, 'dab', bevel=0.0018)
            lbox('fugaN', R_c + 2, w - 2, 10, 22, 2096, 2104, 'antracyt', bevel=0.0)
            lbox('frLG', R_c + 2, mid_x - 2, 0, 19, 2104, h - 2, 'dab', bevel=0.0018)
            lbox('frPG', mid_x + 2, w - 2, 0, 19, 2104, h - 2, 'dab', bevel=0.0018)
            lbox('uchL', mid_x - 34, mid_x - 22, -14, 0, 960, 1260, 'antracyt', bevel=0.001)
            lbox('uchP', mid_x + 22, mid_x + 34, -14, 0, 960, 1260, 'antracyt', bevel=0.001)

        elif t == 'drzwi_przes_112':
            # Eleganckie, gładkie, bezramowe skrzydło przesuwne DO SUFITU (wg RZUT_WERSJA 3, światło 99,5 cm między SW02 a E12b!)
            # Dyskretna czarna szyna górna pod stropem + gładkie skrzydło kaszmirowe (półotwarte na ścianie SW02) z wpuszczanym czarnym pochwytem!
            lbox('szyna', 0, w, 12, 58, h - 25, h + 18, 'antracyt', bevel=0.0015)
            # Skrzydło szer. 1030 mm półotwarte (lx = 560..1590 — pokazuje wejście do garderoby 1.12 bez kolidowania z E12b!)
            lbox('skrzydlo', 560, 1590, 16, 54, 12, h - 28, 'kaszmir', bevel=0.002, col_ov='Drzwi_Przes_112')
            lbox('uchw_N', 605, 622, 12, 18, 940, 1260, 'antracyt', bevel=0.0015, col_ov='Drzwi_Przes_112')
            lbox('uchw_S', 605, 622, 52, 58, 940, 1260, 'antracyt', bevel=0.0015, col_ov='Drzwi_Przes_112')

        elif t == 'okladzina':
            n_p = max(1, round(w / 600))
            pw = w / n_p
            for j in range(n_p):
                lbox(f'pan_{j}', j * pw + 3, (j + 1) * pw - 3, 0, d, 80, h, 'dab', bevel=0.0015)
            lbox('cok', 0, w, 0, d, 0, 80, 'cokol', bevel=0.001)

        elif t == 'lustro_para':
            for idx, aa in enumerate((0, w - 360)):
                lbox(f'pod_{idx}', aa, aa + 360, 12, d, 300, 2000, 'grafit', bevel=0.002)
                lbox(f'tafla_{idx}', aa, aa + 360, 0, 12, 300, 2000, 'lustro', bevel=0.001)
                lbox(f'ledL_{idx}', aa + 8, aa + 18, -2, 8, 320, 1980, 'swiatlo', bevel=0.0)
                lbox(f'ledP_{idx}', aa + 342, aa + 352, -2, 8, 320, 1980, 'swiatlo', bevel=0.0)

        elif t == 'konsola':
            lbox('blat', 0, w, 0, d, 880, 900, 'dab', bevel=0.003)
            lbox('korp', 0, w, 18, d, 740, 880, 'dab', bevel=0.002)
            lbox('front1', 2, w / 2 - 2, 0, 19, 743, 877, 'dab', bevel=0.002)
            lbox('front2', w / 2 + 2, w - 2, 0, 19, 743, 877, 'dab', bevel=0.002)
            lbox('uch1', w / 4 - 55, w / 4 + 55, -10, 0, 855, 865, 'chrom_cz', bevel=0.001)
            lbox('uch2', 3 * w / 4 - 55, 3 * w / 4 + 55, -10, 0, 855, 865, 'chrom_cz', bevel=0.001)
            lcyl('miska', 220, d * 0.55, 900, 932, 82, 'glina')
            lcyl('wazon', w - 200, d * 0.55, 900, 1085, 44, 'kamien')

        elif t == 'pufa':
            # Niska, miękka, pękata okrągła pufa bouclé greige (jak na inspiracjach nr 1 i 3 z 09.11.2026!)
            lcyl('cok', w / 2, d / 2, 0, 26, w / 2 - 42, 'antracyt')
            cx, cy, cz = xf_local(x, y, w0, d0, rot, w / 2, d / 2, 205)
            ob_p = add_cyl(cn, f'{k}_siedz', cx, cy, cz, (w / 2 - 4) / 1000, 0.355, 'boucle', segs=48, bevel=0.095)
            ob_p.modifiers.new('Subsurf', 'SUBSURF').levels = 2
            ob_p.modifiers['Subsurf'].render_levels = 2

        elif t in ('szafa_u', 'szafa_gosp', 'szafa_pok', 'szafa_gard', 'szafa_syp'):
            n = {'E10': 4, 'E10a': 2, 'E10b': 2, 'E11': 3, 'E12': 2, 'R03': 1, 'O05': 2, 'G01': 3, 'G02': 3, 'B01': 5}.get(k, max(1, round(w / 620)))
            L = w / n
            mat_f = 'kaszmir' if k == 'B01' else ('biel' if k in ('E10', 'E10a', 'E10b', 'E11', 'E12', 'R03') else 'len')
            mat_in = 'dab' if k in ('G01', 'G02', 'E10', 'E10a', 'E10b', 'E11', 'E12') else 'len'
            lbox('cok', 0, w, 50, d - 10, 0, 100, 'cokol', bevel=0.001)
            for j in range(n):
                aa, bb = j * L, (j + 1) * L
                lbox(f'bokL_{j}', aa, aa + 18, 22, d - 10, 100, h, mat_in, bevel=0.001)
                lbox(f'bokP_{j}', bb - 18, bb, 22, d - 10, 100, h, mat_in, bevel=0.001)
                lbox(f'wienD_{j}', aa + 18, bb - 18, 22, d - 18, 100, 118, mat_in, bevel=0.001)
                lbox(f'wienG_{j}', aa + 18, bb - 18, 22, d - 18, h - 18, h, mat_in, bevel=0.001)
                lbox(f'plecy_{j}', aa + 18, bb - 18, d - 18, d - 10, 100, h, mat_in, bevel=0.001)

                # PEŁNE WNĘTRZE GARDERÓB (1.06 i 1.12): półki, szuflady, czarne drążki, ubrania na wieszakach, buty i LED!
                if k in ('G01', 'G02', 'E10', 'E10a', 'E10b', 'E11', 'E12'):
                    for sz in (360, 620, 880, 1980, 2340):
                        lbox(f'pol_{j}_{sz}', aa + 18, bb - 18, 35, d - 20, sz, sz + 18, mat_in, bevel=0.001)
                    # Szuflady wewnętrzne (dolna strefa)
                    if j % 2 == 0:
                        for sz in (130, 385, 645):
                            lbox(f'szuf_{j}_{sz}', aa + 24, bb - 24, 38, 56, sz, sz + 215, 'dab', bevel=0.002)
                            lbox(f'szuf_u_{j}_{sz}', (aa + bb) / 2 - 45, (aa + bb) / 2 + 45, 32, 38, sz + 185, sz + 195, 'chrom_cz', bevel=0.001)
                    else:
                        # Strefa butów i koszy
                        for sz in (130, 385):
                            lbox(f'kosz_{j}_{sz}', aa + 45, bb - 45, 65, d - 50, sz, sz + 195, 'glina', bevel=0.008)
                    # Drążek ubraniowy + wiszące ubrania (sylwetki kurtek/koszul)
                    p1 = xf_local(x, y, w0, d0, rot, aa + 20, d * 0.52, 1910)
                    p2 = xf_local(x, y, w0, d0, rot, bb - 20, d * 0.52, 1910)
                    add_tube(cn, f'{k}_drazek_{j}', [p1, p2], 0.014, 'chrom_cz')
                    cl_cols = ['tkanina_jasna', 'kaszmir', 'akcent_syp', 'boucle', 'greige', 'antracyt']
                    for ci in range(5):
                        ux = aa + 75 + ci * ((L - 150) / 4.5)
                        lbox(f'ubr_{j}_{ci}', ux - 22, ux + 22, 85, d - 85, 1180 + (ci % 2) * 140, 1850, cl_cols[(j + ci) % len(cl_cols)], subsurf=1)
                    # Ciepła listwa LED wewnątrz garderoby
                    lbox(f'led_in_{j}', aa + 24, bb - 24, 52, 62, 1966, 1978, 'swiatlo', bevel=0.0)

                # Fronty w osobnej kolekcji dla 1.06/1.12 (umożliwiają ujęcia OTWARTYCH garderób!)
                f_coll = 'Fronty_Garderob' if k in ('G01', 'G02', 'E10', 'E10a', 'E10b', 'E11', 'E12') else cn
                if h > 2450:
                    lbox(f'fr_{j}', aa + 2, bb - 2, 0, 19, 103, 2180, mat_f, bevel=0.002, col_ov=f_coll)
                    lbox(f'nad_{j}', aa + 2, bb - 2, 0, 19, 2184, h - 3, mat_f, bevel=0.002, col_ov=f_coll)
                else:
                    lbox(f'fr_{j}', aa + 2, bb - 2, 0, 19, 103, h - 3, mat_f, bevel=0.002, col_ov=f_coll)
                ux = bb - 34 if j % 2 == 0 else aa + 22
                lbox(f'uch_{j}', ux, ux + 12, -16, 0, 920, 1280, 'chrom_cz', bevel=0.001, col_ov=f_coll)
            if k == 'B01':
                lbox('led_sm5', 40, w - 40, 40, 50, 10, 22, 'swiatlo', bevel=0.0)

        elif t == 'obudowa_ks':
            lbox('obud', 0, w, 0, d, 0, h, 'tynk', bevel=0.001)
            lbox('rew', w * 0.25, w * 0.75, -2, 2, 550, 850, 'szafa_biala', bevel=0.001)

        elif t == 'pralka_susz':
            # Pralka + łącznik + suszarka Bosch Serie 8 z realistycznym dużym ciemnym oknem bębna!
            for idx, (z0, nm) in enumerate(((0, 'pralka'), (890, 'suszarka'))):
                lbox(f'{nm}_korp', 8, w - 8, 20, d, z0, z0 + 848, 'biel', bevel=0.006)
                lbox(f'{nm}_panel', 8, w - 8, 14, 22, z0 + 715, z0 + 840, 'antracyt', bevel=0.003)
                lbox(f'{nm}_disp', w * 0.35, w * 0.72, 12, 15, z0 + 755, z0 + 805, 'oled', bevel=0.001)
                # Okrągły bęben + pierścień chromowy
                cx, cy, cz = xf_local(x, y, w0, d0, rot, w / 2, 8, z0 + 420)
                rx, ry = (90, 0) if rot % 180 == 0 else (0, 90)
                add_cyl(cn, f'{k}_{nm}_ring', cx, cy, cz, 0.215, 0.032, 'grafit', segs=36, rot_x=rx, rot_y=ry, bevel=0.005)
                cx2, cy2, cz2 = xf_local(x, y, w0, d0, rot, w / 2, -6, z0 + 420)
                add_cyl(cn, f'{k}_{nm}_glass', cx2, cy2, cz2, 0.165, 0.018, 'ekran', segs=36, rot_x=rx, rot_y=ry, bevel=0.003)
            lbox('lacz', 12, w - 12, 24, d - 10, 848, 890, 'biel', bevel=0.002)

        elif t == 'zrzut_kosz':
            # Stacja segregacji pod NOWĄ osią WK-01 (y=-6760 wg PD09!): blat B1 + 2 otwarte wnęki na plecione kosze + rura zrzutu Ø300 w obudowie GK!
            lbox('cok', 0, w, 50, d - 10, 0, 100, 'cokol', bevel=0.001)
            lbox('blat', 0, w, 0, d, h - 22, h, 'kamien', bevel=0.003)
            for aa in (0, w / 2 - 9, w - 18):
                lbox(f'bok_{aa}', aa, aa + 18, 20, d - 10, 100, h - 22, 'biel', bevel=0.001)
            lbox('wien', 18, w - 18, 20, d - 10, 100, 118, 'biel', bevel=0.001)
            # Dwa plecione kosze na bieliznę
            lbox('kosz1', 35, w / 2 - 25, 35, d - 40, 125, h - 85, 'glina', bevel=0.025)
            lbox('kosz2', w / 2 + 25, w - 35, 35, d - 40, 125, h - 85, 'dab', bevel=0.025)
            # Estetyczna obudowa GK kanału zrzutu Ø300 od blatu/góry szafki do stropu
            lbox('szacht_wk01', 120, 480, d - 360, d, h, 2800, 'tynk', bevel=0.002)
            lbox('klapa_wk01', 160, 440, d - 364, d - 358, h + 60, h + 320, 'szafa_biala', bevel=0.002)

        elif t == 'zlew_gosp':
            lbox('cok', 0, w, 50, d - 10, 0, 100, 'cokol', bevel=0.001)
            lbox('korp', 0, w, 20, d - 10, 100, h - 22, 'biel', bevel=0.001)
            lbox('frL', 2, w / 2 - 2, 0, 19, 103, h - 25, 'biel', bevel=0.002)
            lbox('frP', w / 2 + 2, w - 2, 0, 19, 103, h - 25, 'biel', bevel=0.002)
            lbox('blatL', 0, 210, 0, d, h - 22, h, 'kamien', bevel=0.002)
            lbox('blatP', 710, w, 0, d, h - 22, h, 'kamien', bevel=0.002)
            lbox('blatT', 210, 710, 480, d, h - 22, h, 'kamien', bevel=0.002)
            lbox('blatF', 210, 710, 0, 80, h - 22, h, 'kamien', bevel=0.002)
            lbox('komora', 215, 705, 85, 475, h - 210, h - 22, 'stal', bevel=0.004)
            # Bateria stojąca wysoka
            p_b = [xf_local(x, y, w0, d0, rot, 460, 520, h), xf_local(x, y, w0, d0, rot, 460, 520, h + 280),
                   xf_local(x, y, w0, d0, rot, 460, 340, h + 280), xf_local(x, y, w0, d0, rot, 460, 340, h + 220)]
            add_tube(cn, f'{k}_bat', p_b, 0.013, 'chrom_cz')

        elif t == 'przedscianka_co':
            # Pralnia 1.03 ściana wsch. SW11: gładka tynkowana przedścianka 120 mm ze ZLICOWANYMI drzwiczkami CO02 + WNĘTRZE 13 PĘTLI PEX!
            # Wnęka przesunięta na lx=1320..2470 (czyste 94 mm za bokiem szafki zlewowej R04 — 100% swobodny dostęp serwisowy!)
            lbox('sciana_D', 0, w, 0, d, 0, 320, 'tynk', bevel=0.001)
            lbox('sciana_G', 0, w, 0, d, 1100, h, 'tynk', bevel=0.001)
            lbox('sciana_L', 0, 1320, 0, d, 320, 1100, 'tynk', bevel=0.001)
            lbox('sciana_P', 2470, w, 0, d, 320, 1100, 'tynk', bevel=0.001)
            lbox('wn_tyl', 1320, 2470, d - 12, d, 320, 1100, 'szafa_ral7035', bevel=0.001)
            # Drzwiczki ZAMKNIĘTE (zlicowane w kolorze ściany z 2 mm ramką!)
            lbox('drzwi_Z', 1324, 2466, 0, 14, 324, 1096, 'tynk', bevel=0.001, col_ov='Drzwi_Tech_Zamkniete')
            lbox('zamek_Z', 1875, 1915, -2, 1, 700, 720, 'stal', bevel=0.001, col_ov='Drzwi_Tech_Zamkniete')
            # WNĘTRZE OTWARTE: 2 belki InoxFlow + 13 rotametrów + 13 siłowników + 26 rur PEX czerw./nieb. + listwa LS02!
            p_b1a = xf_local(x, y, w0, d0, rot, 1400, 55, 860)
            p_b1b = xf_local(x, y, w0, d0, rot, 2380, 55, 860)
            p_b2a = xf_local(x, y, w0, d0, rot, 1400, 55, 680)
            p_b2b = xf_local(x, y, w0, d0, rot, 2380, 55, 680)
            add_tube('Wnetrze_Tech_Otwarte', 'CO02_belka_Z', [p_b1a, p_b1b], 0.022, 'stal')
            add_tube('Wnetrze_Tech_Otwarte', 'CO02_belka_P', [p_b2a, p_b2b], 0.022, 'stal')
            for ip in range(13):
                px_l = 1450 + ip * 72
                lcyl(f'rot_{ip}', px_l, 55, 882, 940, 11, 'szklo', col_ov='Wnetrze_Tech_Otwarte')
                lcyl(f'sil_{ip}', px_l, 55, 702, 768, 16, 'pex_nieb', col_ov='Wnetrze_Tech_Otwarte')
                pr1 = [xf_local(x, y, w0, d0, rot, px_l - 12, 55, 840), xf_local(x, y, w0, d0, rot, px_l - 12, 75, 340)]
                pr2 = [xf_local(x, y, w0, d0, rot, px_l + 12, 55, 660), xf_local(x, y, w0, d0, rot, px_l + 12, 75, 340)]
                add_tube('Wnetrze_Tech_Otwarte', f'CO02_pexZ_{ip}', pr1, 0.008, 'pex_czerw')
                add_tube('Wnetrze_Tech_Otwarte', f'CO02_pexP_{ip}', pr2, 0.008, 'pex_nieb')
            # Listwa sterująca LS02 (Tech / Salus) na górze szafki
            lbox('LS02_mod', 1640, 2160, 45, 105, 965, 1065, 'biel', bevel=0.003, col_ov='Wnetrze_Tech_Otwarte')

        elif t in ('szafa_el_zab', 'szafa_raut', 'szafa_rge', 'szafa_rga'):
            # Realistyczna rozdzielnica Hager Univers (lub zabudowana RPral) z OTWARTYM korpusem (tylna płyta + boki + wieniec) i PEŁNYM wnętrzem DIN/BoneIO/MCB!
            z0 = 0 if t == 'szafa_el_zab' else (400 if t == 'szafa_raut' else (350 if t == 'szafa_rge' else 500))
            mat_body = 'biel' if t == 'szafa_el_zab' else 'szafa_biala'
            lbox('plecy_mont', 0, w, d - 20, d, z0, h, 'szafa_ral7035', bevel=0.002)
            lbox('bok_L', 0, 22, 20, d, z0, h, mat_body, bevel=0.002)
            lbox('bok_P', w - 22, w, 20, d, z0, h, mat_body, bevel=0.002)
            lbox('wien_D', 22, w - 22, 20, d, z0, z0 + 22, mat_body, bevel=0.002)
            lbox('wien_G', 22, w - 22, 20, d, h - 22, h, mat_body, bevel=0.002)
            # Drzwi ZAMKNIĘTE (zlicowane, bez wystających klocków)
            lbox('drzwi_L', 4, w / 2 - 2, 0, 20, z0 + 10, h - 10, mat_body, bevel=0.002, col_ov='Drzwi_Tech_Zamkniete')
            lbox('drzwi_P', w / 2 + 2, w - 4, 0, 20, z0 + 10, h - 10, mat_body, bevel=0.002, col_ov='Drzwi_Tech_Zamkniete')
            lbox('uch_L', w / 2 - 28, w / 2 - 14, -10, 0, z0 + (h - z0) * 0.45, z0 + (h - z0) * 0.58, 'chrom_cz', bevel=0.001, col_ov='Drzwi_Tech_Zamkniete')
            lbox('uch_P', w / 2 + 14, w / 2 + 28, -10, 0, z0 + (h - z0) * 0.45, z0 + (h - z0) * 0.58, 'chrom_cz', bevel=0.001, col_ov='Drzwi_Tech_Zamkniete')
            if t == 'szafa_el_zab':
                # Dyskretna szczelina wentylacyjna u dołu i góry zabudowy RPral
                lbox('went_D', 120, w - 120, -2, 4, 45, 75, 'antracyt', bevel=0.001, col_ov='Drzwi_Tech_Zamkniete')
                lbox('went_G', 120, w - 120, -2, 4, h - 75, h - 45, 'antracyt', bevel=0.001, col_ov='Drzwi_Tech_Zamkniete')

            # WNĘTRZE OTWARTE ROZDZIELNICY: szyny DIN, kanały kablowe grzebieniowe, BoneIO 32x10A z OLED, PWM, MCB/RCD!
            n_rows = 5 if (h - z0) >= 1300 else 4
            for ir in range(n_rows):
                rz = z0 + 180 + ir * ((h - z0 - 320) / max(1, n_rows - 1))
                lbox(f'din_{ir}', 55, w - 55, 85, 110, rz - 18, rz + 18, 'stal', bevel=0.001, col_ov='Wnetrze_Tech_Otwarte')
                lbox(f'kan_{ir}', 55, w - 55, 45, 115, rz + 68, rz + 108, 'szafa_ral7035', bevel=0.001, col_ov='Wnetrze_Tech_Otwarte')
                if ir in (1, 2) and t in ('szafa_el_zab', 'szafa_raut', 'szafa_rga'):
                    # Moduły BoneIO ESP 32x10A (216 mm) + Dimmer PWM (126 mm)
                    lbox(f'boneio_{ir}_1', 80, 296, 35, 92, rz - 58, rz + 58, 'antracyt', bevel=0.002, col_ov='Wnetrze_Tech_Otwarte')
                    lbox(f'boneio_oled_{ir}', 155, 225, 32, 36, rz - 18, rz + 18, 'oled', bevel=0.001, col_ov='Wnetrze_Tech_Otwarte')
                    if w > 720:
                        lbox(f'pwm_{ir}', 335, 461, 35, 92, rz - 52, rz + 52, 'grafit', bevel=0.002, col_ov='Wnetrze_Tech_Otwarte')
                        lbox(f'dim_{ir}', 490, 580, 35, 92, rz - 46, rz + 46, 'mcb_blue', bevel=0.002, col_ov='Wnetrze_Tech_Otwarte')
                else:
                    # Rząd aparatów modułowych MCB / RCD / zasilacze 24V
                    n_mcb = max(6, int((w - 140) / 38))
                    for im in range(n_mcb):
                        mx = 75 + im * 38
                        lbox(f'mcb_{ir}_{im}', mx, mx + 32, 38, 95, rz - 42, rz + 42, 'biel', bevel=0.001, col_ov='Wnetrze_Tech_Otwarte')
                        lbox(f'dzw_{ir}_{im}', mx + 6, mx + 26, 30, 38, rz - 6, rz + 8, 'mcb_red' if im % 5 == 0 else 'mcb_blue', bevel=0.001, col_ov='Wnetrze_Tech_Otwarte')

        elif t == 'biurko':
            lbox('blat', 0, w, 0, d, h - 32, h, 'dab', bevel=0.005)
            for aa in (60, w - 110):
                lbox(f'stopa_{aa}', aa, aa + 50, 70, d - 70, 0, 28, 'antracyt', bevel=0.003)
                lbox(f'noga_{aa}', aa + 5, aa + 45, d / 2 - 28, d / 2 + 28, 28, h - 32, 'antracyt', bevel=0.002)
            lbox('korytko', 120, w - 120, d - 115, d - 45, h - 105, h - 32, 'grafit', bevel=0.002)
            # Monitor ultrawide 34″ + klawiatura + myszka + lampka
            lcyl('mon_stoj', w / 2, d - 135, h, h + 300, 18, 'antracyt')
            lbox('mon_ekr', w / 2 - 410, w / 2 + 410, d - 180, d - 145, h + 135, h + 515, 'antracyt', bevel=0.006)
            lbox('mon_mat', w / 2 - 398, w / 2 + 398, d - 183, d - 179, h + 147, h + 503, 'ekran', bevel=0.001)
            lbox('podkl', w / 2 - 310, w / 2 + 310, 140, 420, h, h + 5, 'grafit', bevel=0.002)
            lbox('klaw', w / 2 - 200, w / 2 + 120, 210, 330, h + 5, h + 18, 'antracyt', bevel=0.002)
            lbox('mysz', w / 2 + 175, w / 2 + 240, 225, 315, h + 5, h + 36, 'antracyt', subsurf=1)

        elif t == 'fotel_biur':
            lcyl('kolumna', w / 2, d / 2, 65, 455, 28, 'antracyt')
            for j in range(5):
                ang = j * 2 * math.pi / 5
                p1 = xf_local(x, y, w0, d0, rot, w / 2, d / 2, 95)
                p2 = xf_local(x, y, w0, d0, rot, w / 2 + 260 * math.cos(ang), d / 2 + 260 * math.sin(ang), 55)
                add_tube(cn, f'{k}_ram_{j}', [p1, p2], 0.016, 'antracyt')
                lcyl(f'kol_{j}', w / 2 + 260 * math.cos(ang), d / 2 + 260 * math.sin(ang), 0, 55, 24, 'guma')
            lbox('siedz', 55, w - 55, 55, d - 75, 430, 520, 'akcent_gab', subsurf=2)
            lbox('opar', 75, w - 75, d - 135, d - 45, 510, h, 'akcent_gab', subsurf=2)
            for lx in (45, w - 65):
                lbox(f'podl_{lx}', lx - 10, lx + 30, 170, 420, 650, 685, 'antracyt', bevel=0.008)

        elif t == 'sofa_gosc':
            for lx in (45, w - 85):
                for ly in (45, d - 85):
                    lcyl(f'n_{lx}_{ly}', lx + 20, ly + 20, 0, 110, 20, 'dab')
            lbox('baza', 15, w - 15, 15, d - 15, 110, 285, 'tkanina', subsurf=2)
            for aa in (0, w - 155):
                lbox(f'podl_{aa}', aa, aa + 155, 15, d - 15, 110, 640, 'tkanina', subsurf=2)
            lbox('opar', 150, w - 150, d - 210, d, 280, h, 'tkanina', subsurf=2)
            for j in range(2):
                sx0 = 155 + j * (w - 310) / 2
                lbox(f'siedz_{j}', sx0, sx0 + (w - 310) / 2 - 8, 12, d - 200, 280, 450, 'tkanina', subsurf=2)
                lbox(f'pod_{j}', sx0 + 35, sx0 + (w - 310) / 2 - 45, d - 345, d - 195, 440, 760, 'akcent_gab', subsurf=2)

        elif t == 'regal_gab':
            lbox('cok', 0, w, 40, d - 10, 0, 80, 'cokol', bevel=0.001)
            for aa in (0, w - 18):
                lbox(f'bok_{aa}', aa, aa + 18, 0, d, 80, h, 'dab', bevel=0.001)
            lbox('przeg', w / 2 - 9, w / 2 + 9, 0, d - 12, 80, h, 'dab', bevel=0.001)
            lbox('plecy', 18, w - 18, d - 12, d, 80, h, 'len', bevel=0.001)
            for sz in (80, 420, 760, 1100, 1440, 1780, h - 18):
                lbox(f'polL_{sz}', 18, w / 2 - 9, 8, d - 12, sz, sz + 18, 'dab', bevel=0.001)
                lbox(f'polP_{sz}', w / 2 + 9, w - 18, 8, d - 12, sz, sz + 18, 'dab', bevel=0.001)
            # Zamknięta strefa dolna (kaszmir) — porządek w tle wideokonferencji!
            lbox('frL', 2, w / 2 - 2, -19, 0, 82, 756, 'kaszmir', bevel=0.002)
            lbox('frP', w / 2 + 2, w - 2, -19, 0, 82, 756, 'kaszmir', bevel=0.002)
            # Książki i ceramika na górnych półkach
            b_cols = ['len', 'akcent_gab', 'glina', 'kaszmir', 'grafit']
            for sz in (778, 1118, 1458):
                for j in range(6):
                    bx = 42 + j * 58
                    lbox(f'ks_{sz}_{j}', bx, bx + 42, 45, d - 55, sz, sz + 225 + (j % 3) * 28, b_cols[j % len(b_cols)], bevel=0.002)
                lcyl(f'dek_{sz}', w * 0.74, d * 0.5, sz, sz + 180, 45, 'kamien')

        elif t == 'panel_aku':
            lbox('rama', 0, w, 12, d, 100, h, 'dab', bevel=0.003)
            for j in range(3):
                aa = 22 + j * (w - 44) / 3
                lbox(f'tap_{j}', aa, aa + (w - 44) / 3 - 12, 0, 32, 120, h - 20, 'akcent_gab' if j == 1 else 'tkanina_jasna', subsurf=1)

        elif t == 'stolik_pom':
            lcyl('baza', w / 2, d / 2, 0, 26, w * 0.36, 'antracyt')
            lcyl('noga', w / 2, d / 2, 26, h - 24, 24, 'dab')
            lcyl('blat', w / 2, d / 2, h - 24, h, w / 2, 'dab')

        elif t == 'dywan':
            lbox('dyw', 0, w, 0, d, 0, h, 'tkanina_jasna', bevel=0.003)

        elif t == 'umyw_podw':
            # 1.05: ŚCIANA 3D Z PŁYTEK RYFLOWANYCH za szafką lustrzaną + dębowa szafka 180 + Corian 2 umywalki + Hansgrohe Talis E + szafka lustrzana 2×90!
            # 3D płytki ryflowane za lustrem (pionowe żeberka co 28 mm od posadzki do stropu!)
            for ir in range(int(w / 28)):
                rx_l = ir * 28
                lbox(f'ryf_{ir}', rx_l + 3, rx_l + 22, d - 10, d + 6, 850, 2780, 'plytka_ryf', bevel=0.002)
            z0, zb = 350, 825
            lbox('korp_L', 0, 18, 22, d, z0, zb, 'dab', bevel=0.002)
            lbox('korp_S', w / 2 - 9, w / 2 + 9, 22, d, z0, zb, 'dab', bevel=0.002)
            lbox('korp_P', w - 18, w, 22, d, z0, zb, 'dab', bevel=0.002)
            lbox('spod', 18, w - 18, 22, d - 15, z0, z0 + 18, 'dab', bevel=0.002)
            for j in range(2):
                aa = j * (w / 2)
                for zs in (z0 + 3, (z0 + zb) / 2 + 2):
                    lbox(f'fr_{j}_{zs}', aa + 3, aa + w / 2 - 3, 0, 19, zs, zs + (zb - z0) / 2 - 5, 'dab', bevel=0.002)
                    lbox(f'uch_{j}_{zs}', aa + w / 4 - 90, aa + w / 4 + 90, -10, 0, zs + 195, zs + 205, 'chrom_cz', bevel=0.001)
            lbox('led_L3', 60, w - 60, 68, 82, z0 - 8, z0, 'swiatlo', bevel=0.0)
            # Blat Corian 180 z 2 wycięciami pod zintegrowane niecki (ZERO nakładania się brył -> brak Z-fighting!)
            lbox('cor_L', 0, 190, 0, d, zb, h, 'biel', bevel=0.003)
            lbox('cor_M', 710, 1090, 75, 425, zb, h, 'biel', bevel=0.003)
            lbox('cor_P', 1610, w, 0, d, zb, h, 'biel', bevel=0.003)
            lbox('cor_T', 190, 1610, 425, d, zb, h, 'biel', bevel=0.003)
            lbox('cor_F', 190, 1610, 0, 75, zb, h, 'biel', bevel=0.003)
            for idx_b, (bx0, bx1, cx_b) in enumerate(((190, 710, 450), (1090, 1610, 1350))):
                lbox(f'misa_dno_{idx_b}', bx0, bx1, 75, 425, zb - 125, zb - 108, 'biel', bevel=0.008)
                lbox(f'misa_b1_{idx_b}', bx0, bx0 + 16, 75, 425, zb - 125, zb, 'biel', bevel=0.004)
                lbox(f'misa_b2_{idx_b}', bx1 - 16, bx1, 75, 425, zb - 125, zb, 'biel', bevel=0.004)
                lbox(f'misa_b3_{idx_b}', bx0, bx1, 75, 91, zb - 125, zb, 'biel', bevel=0.004)
                lbox(f'misa_b4_{idx_b}', bx0, bx1, 409, 425, zb - 125, zb, 'biel', bevel=0.004)
                # Bateria Hansgrohe Talis E 110 stojąca
                lcyl(f'bat_k_{idx_b}', cx_b, 485, h, h + 165, 22, 'chrom_cz')
                p_w = [xf_local(x, y, w0, d0, rot, cx_b, 485, h + 148), xf_local(x, y, w0, d0, rot, cx_b, 355, h + 135)]
                add_tube(cn, f'{k}_bat_w_{idx_b}', p_w, 0.012, 'chrom_cz')
            # Dozownik mydła + kubek
            lcyl('mydlo', w / 2, 460, h, h + 145, 36, 'glina')
            # Szafka lustrzana 2×90 z 3 pionowymi pasami LED Ł2
            lbox('sz_lust', 0, w, d - 150, d, 1100, 1900, 'dab', bevel=0.002)
            lbox('lust_L', 2, w / 2 - 2, d - 158, d - 150, 1102, 1898, 'lustro', bevel=0.001)
            lbox('lust_P', w / 2 + 2, w - 2, d - 158, d - 150, 1102, 1898, 'lustro', bevel=0.001)
            for lx_i, lx in enumerate((16, w / 2 - 8, w - 32)):
                lbox(f'led_L2_{lx_i}', lx, lx + 16, d - 161, d - 157, 1125, 1875, 'swiatlo', bevel=0.0)

        elif t == 'kabina':
            # Kabina Radaway 100×100 + Viega + Raindance 300 + PODŚWIETLONA WNĘKA NA KOSMETYKI!
            lbox('odplyw', 120, w - 120, d - 110, d - 45, 0, 5, 'chrom_cz', bevel=0.001)
            lbox('szklo_F', 0, w, 0, 10, 10, h, 'szklo', bevel=0.001)
            lbox('szklo_B', 0, 10, 10, d, 10, h, 'szklo', bevel=0.001)
            lbox('prof_G', 0, w, 0, 18, h - 18, h, 'chrom_cz', bevel=0.001)
            lbox('prof_P', w - 18, w, 0, 18, 0, h, 'chrom_cz', bevel=0.001)
            lbox('uchwyt', w - 175, w - 160, -24, 24, 920, 1180, 'chrom_cz', bevel=0.002)
            # Bateria ShowerSelect + deszczownica Raindance 300
            lbox('termostat', w / 2 - 115, w / 2 + 115, d - 42, d, 980, 1065, 'chrom_cz', bevel=0.003)
            p_d = [xf_local(x, y, w0, d0, rot, w / 2, d - 10, 2140), xf_local(x, y, w0, d0, rot, w / 2, d - 390, 2140)]
            add_tube(cn, f'{k}_ramie_d', p_d, 0.012, 'chrom_cz')
            lcyl('deszcz300', w / 2, d - 390, 2115, 2138, 150, 'chrom_cz')
            # Podświetlona wnęka na kosmetyki (na ścianie tylnej d) + 3 buteleczki
            lbox('wneka_ram', 180, w - 180, d - 25, d, 1260, 1560, 'kamien', bevel=0.002)
            lbox('wneka_led', 195, w - 195, d - 20, d - 8, 1545, 1558, 'swiatlo', bevel=0.0)
            for bi, bx in enumerate((290, 420, 560)):
                lcyl(f'but_{bi}', bx, d - 15, 1275, 1455 - bi * 15, 28, 'glina' if bi == 1 else 'antracyt')

        elif t in ('stelaz_laz', 'stelaz_wc'):
            lbox('obud', 0, w, 0, d, 0, 1200, 'plytka_laz', bevel=0.002)
            lbox('polka', 0, w, 0, d, 1185, 1208, 'kamien', bevel=0.002)
            lbox('przyc', w / 2 - 110, w / 2 + 110, -8, 0, 960, 1100, 'chrom_cz', bevel=0.002)
            lbox('szafka', 0, w, 0, d, 1208, h, 'dab', bevel=0.002)
            lbox('front', 2, w - 2, -19, 0, 1210, h - 3, 'dab', bevel=0.002)

        elif t == 'wc':
            # Gładka zaokrąglona miska Villeroy & Boch Subway 2.0 (Subsurf!)
            lbox('miska', 15, w - 15, 25, d, 185, 395, 'biel', subsurf=2)
            lbox('deska', 25, w - 25, 35, d - 40, 398, 422, 'biel', subsurf=2)

        elif t == 'wieszaki':
            for j, zz in enumerate((1150, 1450, 1650)):
                lbox(f'hak_{j}', w * 0.1 + j * 220, w * 0.1 + j * 220 + 55, d - 55, d, zz - 18, zz + 18, 'chrom_cz', bevel=0.003)

        elif t == 'lozko_180':
            # Miękkie tapicerowane łóżko Tapirobek Zoya 180×200 (Subsurf!) z LED za zagłówkiem!
            lbox('led_zagl', 60, w - 60, d - 18, d - 4, h - 25, h - 10, 'swiatlo', bevel=0.0)
            lbox('zagl_baza', 0, w, d - 110, d, 0, h, 'tkanina', subsurf=1)
            for j in range(4):
                aa = 18 + j * (w - 36) / 4
                lbox(f'zagl_p_{j}', aa, aa + (w - 36) / 4 - 8, d - 140, d - 100, 410, h - 15, 'tkanina', subsurf=2)
            lbox('skrzynia', 0, w, 0, d - 110, 65, 335, 'tkanina', subsurf=2)
            lbox('materac', 25, w - 25, 25, d - 125, 310, 560, 'biel', subsurf=2)
            # Puszysta kołdra z opadającym miękkim brzegiem + narzuta w zgaszonej szałwii
            lbox('koldra', 10, w - 10, 10, d - 540, 520, 635, 'tkanina_jasna', subsurf=2)
            lbox('narzuta', 5, w - 5, 5, d - 1180, 530, 645, 'akcent_syp', subsurf=2)
            # 4 miękkie poduszki + 2 minimalistyczne obrazy w dębowych ramkach nad zagłówkiem
            for j, lx in enumerate((120, w / 2 + 40)):
                p1 = lbox(f'pod_ty_{j}', lx, lx + w / 2 - 160, d - 500, d - 155, 555, 760, 'tkanina_jasna', subsurf=2)
                p1.rotation_euler = (math.radians(16), 0.0, math.radians(rot))
                p2 = lbox(f'pod_pr_{j}', lx + 55, lx + w / 2 - 215, d - 635, d - 385, 560, 745, 'akcent_syp', subsurf=2)
                p2.rotation_euler = (math.radians(22), 0.0, math.radians(rot))
                # Dwa eleganckie obrazy nad zagłówkiem (dębowa ramka 54×72 cm + płótno len + relief)
                ox0 = 260 + j * 740
                lbox(f'obr_ram_{j}', ox0, ox0 + 540, d - 28, d, 1460, 2180, 'dab', bevel=0.002)
                lbox(f'obr_tlo_{j}', ox0 + 22, ox0 + 518, d - 30, d - 22, 1482, 2158, 'len', bevel=0.001)
                lbox(f'obr_art_{j}', ox0 + 115, ox0 + 425, d - 34, d - 28, 1620 + j * 45, 2000 + j * 25, 'kaszmir' if j == 0 else 'akcent_syp', bevel=0.004)

        elif t == 'szafka_noc':
            lbox('blat', 0, w, 0, d, h - 22, h, 'dab', bevel=0.003)
            lbox('korp', 0, w, 20, d, 85, h - 22, 'dab', bevel=0.002)
            for sz in (88, 295):
                lbox(f'szuf_{sz}', 3, w - 3, 0, 19, sz, sz + 200, 'dab', bevel=0.002)
                lbox(f'uch_{sz}', w / 2 - 55, w / 2 + 55, -10, 0, sz + 160, sz + 170, 'chrom_cz', bevel=0.001)
            for lx in (28, w - 48):
                for ly in (32, d - 52):
                    lcyl(f'n_{lx}_{ly}', lx + 10, ly + 10, 0, 85, 14, 'dab')

        elif t == 'komoda_rtv':
            lbox('blat', 0, w, 0, d, h - 22, h, 'biel', bevel=0.003)
            lbox('korp', 0, w, 20, d, 120, h - 22, 'biel', bevel=0.002)
            for j in range(3):
                aa = j * (w / 3)
                lbox(f'fr_{j}', aa + 2, aa + w / 3 - 2, 0, 19, 123, h - 25, 'biel', bevel=0.002)
            for lx in (55, w - 75):
                for ly in (55, d - 75):
                    lcyl(f'n_{lx}_{ly}', lx + 10, ly + 10, 0, 120, 16, 'dab')

        elif t == 'sciana_tv75':
            lbox('panel', 0, w, d - 60, d, 780, 2200, 'dab', bevel=0.003)
            lbox('led_G', 30, w - 30, d - 35, d - 15, 2200, 2212, 'swiatlo', bevel=0.0)
            lbox('led_D', 30, w - 30, d - 35, d - 15, 768, 780, 'swiatlo', bevel=0.0)
            lbox('tv_korp', 20, w - 20, d - 108, d - 65, 780, 1730, 'antracyt', bevel=0.004)
            lbox('tv_ekr', 32, w - 32, d - 110, d - 107, 792, 1718, 'ekran', bevel=0.001)

        elif t == 'roslina':
            cx, cy, _ = xf_local(x, y, w0, d0, rot, w / 2, d / 2, 0)
            add_plant(cn, k, cx, cy, h_m=h / 1000.0, pot_r=0.17)

        elif t == 'umyw_wc':
            # 1.08 WC: 3D płytki ryflowane za lustrem WC3 + czysta biała misa podblatowa V&B + dębowa szafka + lustro LED!
            for ir in range(int(w / 28)):
                rx_l = ir * 28
                lbox(f'ryf_{ir}', rx_l + 3, rx_l + 22, d - 10, d + 5, 850, 2780, 'plytka_ryf', bevel=0.002)
            z0, zb = 350, 825
            lbox('bokL', 0, 18, 22, d, z0, zb, 'dab', bevel=0.002)
            lbox('bokP', w - 18, w, 22, d, z0, zb, 'dab', bevel=0.002)
            lbox('wien', 18, w - 18, 22, d - 15, z0, z0 + 18, 'dab', bevel=0.002)
            lbox('fr', 2, w - 2, 0, 19, z0 + 2, zb - 3, 'dab', bevel=0.002)
            lbox('uch', w / 2 - 70, w / 2 + 70, -10, 0, zb - 45, zb - 35, 'chrom_cz', bevel=0.001)
            lbox('led_WC2', 40, w - 40, 60, 72, z0 - 8, z0, 'swiatlo', bevel=0.0)
            # Blat B1 z wycięciem pod czystą białą misę V&B 51×35
            lbox('blatL', 0, w / 2 - 245, 0, d, zb, h, 'kamien', bevel=0.002)
            lbox('blatP', w / 2 + 245, w, 0, d, zb, h, 'kamien', bevel=0.002)
            lbox('blatT', w / 2 - 245, w / 2 + 245, 365, d, zb, h, 'kamien', bevel=0.002)
            lbox('blatF', w / 2 - 245, w / 2 + 245, 0, 65, zb, h, 'kamien', bevel=0.002)
            lbox('misa_dno', w / 2 - 245, w / 2 + 245, 65, 365, zb - 125, zb - 110, 'biel', bevel=0.006)
            lbox('misa_L', w / 2 - 245, w / 2 - 230, 65, 365, zb - 125, zb, 'biel', bevel=0.003)
            lbox('misa_P', w / 2 + 230, w / 2 + 245, 65, 365, zb - 125, zb, 'biel', bevel=0.003)
            lbox('misa_F', w / 2 - 245, w / 2 + 245, 65, 80, zb - 125, zb, 'biel', bevel=0.003)
            lbox('misa_T', w / 2 - 245, w / 2 + 245, 350, 365, zb - 125, zb, 'biel', bevel=0.003)
            lcyl('bat_k', w / 2, d - 48, h, h + 160, 20, 'chrom_cz')
            p_w = [xf_local(x, y, w0, d0, rot, w / 2, d - 48, h + 146), xf_local(x, y, w0, d0, rot, w / 2, d - 165, h + 135)]
            add_tube(cn, f'{k}_bat_w', p_w, 0.011, 'chrom_cz')
            # Lustro LED WC3
            lbox('rama_l', w / 2 - 300, w / 2 + 300, d - 24, d, 1150, 1850, 'grafit', bevel=0.002)
            lbox('lustro', w / 2 - 300, w / 2 + 300, d - 30, d - 24, 1150, 1850, 'lustro', bevel=0.001)
            for lx_i, lx in enumerate((w / 2 - 290, w / 2 + 276)):
                lbox(f'led_WC3_{lx_i}', lx, lx + 14, d - 33, d - 29, 1170, 1830, 'swiatlo', bevel=0.0)

        elif t == 'szafa_rack':
            # Szafa RACK 19″ 22U ze szklanymi drzwiami i widocznymi switchami PoE + serwerem HA!
            lbox('korp', 0, w, 25, d, 400, h, 'szafa_ral7035', bevel=0.004)
            lbox('drzwi_ramL', 0, 55, 0, 25, 400, h, 'antracyt', bevel=0.002)
            lbox('drzwi_ramP', w - 55, w, 0, 25, 400, h, 'antracyt', bevel=0.002)
            lbox('drzwi_szklo', 55, w - 55, 8, 16, 450, h - 50, 'szklo', bevel=0.001)
            for iu, uz in enumerate((520, 680, 860, 1020, 1200, 1340)):
                lbox(f'u_{iu}', 65, w - 65, 50, d - 60, uz, uz + 55, 'antracyt' if iu % 2 == 0 else 'grafit', bevel=0.002)
                lbox(f'led_{iu}', 95, 165, 46, 50, uz + 22, uz + 30, 'oled', bevel=0.0)

        elif t in ('szafka_sat', 'falownik', 'bess', 'wallbox'):
            z0 = {'szafka_sat': 1500, 'falownik': 1150, 'bess': 0, 'wallbox': 1200}[t]
            mat_e = {'szafka_sat': 'biel', 'falownik': 'grafit', 'bess': 'biel', 'wallbox': 'antracyt'}[t]
            lbox('korp', 0, w, 0, d, z0, h, mat_e, bevel=0.008)
            if t in ('falownik', 'wallbox'):
                lbox('ekr', w * 0.22, w * 0.78, -4, 0, (z0 + h) / 2 - 40, (z0 + h) / 2 + 40, 'ekran', bevel=0.002)
                lbox('led', w * 0.35, w * 0.65, -5, -2, (z0 + h) / 2 + 52, (z0 + h) / 2 + 60, 'oled', bevel=0.0)
            if t == 'bess':
                for z in (350, 700, 1050):
                    lbox(f'mod_{z}', 4, w - 4, -3, 3, z, z + 8, 'grafit', bevel=0.001)

        elif t == 'zlew_gar':
            for lx in (25, w - 55):
                for ly in (25, d - 55):
                    lbox(f'n_{lx}_{ly}', lx, lx + 30, ly, ly + 30, 0, h - 220, 'stal', bevel=0.002)
            lbox('kom', 0, w, 0, d, h - 220, h, 'stal', bevel=0.004)
            p_b = [xf_local(x, y, w0, d0, rot, w / 2, d - 45, h), xf_local(x, y, w0, d0, rot, w / 2, d - 45, h + 240),
                   xf_local(x, y, w0, d0, rot, w / 2, d - 200, h + 240), xf_local(x, y, w0, d0, rot, w / 2, d - 200, h + 190)]
            add_tube(cn, f'{k}_bat', p_b, 0.012, 'stal')

        elif t == 'polka_gar':
            lbox('pol', 0, w, 0, d, h - 28, h, 'dab', bevel=0.003)
            for lx in (60, w - 85):
                lbox(f'wsp_{lx}', lx, lx + 25, d - 260, d, h - 260, h - 28, 'antracyt', bevel=0.002)

        elif t == 'regal_gar':
            for lx in (0, w - 35):
                for ly in (0, d - 35):
                    lbox(f'sl_{lx}_{ly}', lx, lx + 35, ly, ly + 35, 0, h, 'antracyt', bevel=0.002)
            for sz in (120, 620, 1120, 1620, h - 30):
                lbox(f'p_{sz}', 10, w - 10, 10, d - 10, sz, sz + 24, 'dab', bevel=0.002)
            # Skrzynki narzędziowe
            lbox('box1', 120, 560, 60, d - 60, 644, 920, 'grafit', bevel=0.008)
            lbox('box2', 640, 1080, 60, d - 60, 644, 880, 'mcb_blue', bevel=0.008)

        elif t in ('auto_suv', 'auto_kombi'):
            # Realistyczna, opływowa sylwetka auta (Subsurf SUV / Kombi z kołami, felgami, szybami i reflektorami!)
            mat_car = 'auto_lakier' if t == 'auto_suv' else 'auto_lakier2'
            # 4 koła z oponą i aluminiową felgą
            for lx_k in (240, w - 240):
                for ly_k in (950, d - 950):
                    cx, cy, cz = xf_local(x, y, w0, d0, rot, lx_k, ly_k, 340)
                    add_cyl(cn, f'{k}_opona_{lx_k}_{ly_k}', cx, cy, cz, 0.34, 0.22, 'guma', segs=32, rot_y=90, bevel=0.02)
                    add_cyl(cn, f'{k}_felga_{lx_k}_{ly_k}', cx, cy, cz, 0.23, 0.23, 'stal', segs=24, rot_y=90, bevel=0.005)
            # Dolne nadwozie (zaokrąglone Subsurf!)
            lbox('nadwozie', 140, w - 140, 120, d - 120, 260, 860, mat_car, subsurf=2)
            # Kabina pochylona (mniejsza szerokość i zaokrąglony dach)
            lbox('kabina', 250, w - 250, 1320, d - 920, 780, h, mat_car, subsurf=2)
            # Szyby przyciemniane + lusterka + pas reflektorów LED
            lbox('szyba_P', 270, w - 270, 1220, 1460, 880, h - 100, 'ekran', subsurf=1)
            lbox('szyba_T', 270, w - 270, d - 1020, d - 820, 880, h - 100, 'ekran', subsurf=1)
            lbox('szyba_B', 235, w - 235, 1480, d - 1050, 880, h - 110, 'ekran', subsurf=1)
            lbox('reflektor_L', 220, 560, 105, 160, 620, 710, 'swiatlo', bevel=0.01)
            lbox('reflektor_P', w - 560, w - 220, 105, 160, 620, 710, 'swiatlo', bevel=0.01)
            for lx_m in (15, w - 165):
                lbox(f'lust_{lx_m}', lx_m, lx_m + 150, 1480, 1640, 910, 1020, mat_car, subsurf=1)


build_room_furniture()


# ====================================================================== 6. REALISTYCZNA MASZYNOWNIA 1.14 (RURY, NACZYNIA, GRUPY POMPOWE)
def build_plant_114():
    cn = 'Maszynownia_114'
    # Urządzenia główne z dokładnymi proporcjami (PC 12 kW, CWU 400 l, Bufor 100 l, Zmiękczacz, CO01)
    add_box(cn, 'PC_12kW', 3.27, -7.32, 0.72, 0.60, 0.60, 1.44, 'biel', bevel=0.012)
    add_box(cn, 'PC_ekran', 2.968, -7.32, 1.15, 0.01, 0.24, 0.16, 'ekran', bevel=0.002)
    add_cyl(cn, 'ZAS_400L', 3.225, -8.445, 0.925, 0.35, 1.85, 'biel', segs=40, bevel=0.03)
    add_cyl(cn, 'BUF_100L', 3.355, -7.85, 1.40, 0.225, 1.00, 'biel', segs=36, bevel=0.025)
    add_box(cn, 'ZM_BWT', 1.895, -7.28, 0.55, 0.33, 0.50, 1.10, 'biel', bevel=0.015)
    add_box(cn, 'ZM_klapa', 1.895, -7.28, 1.06, 0.31, 0.46, 0.08, 'grafit', bevel=0.008)
    # Szafka CO01 (6 obw. na ścianie płn. SW01a)
    add_box(cn, 'CO01_szafka', 2.40, -7.08, 0.70, 0.55, 0.12, 0.70, 'szafa_biala', bevel=0.003)
    # Naczynia przeponowe (czerwone CO 25 l + niebieskie CWU 18 l)
    add_cyl(cn, 'Naczynie_CO', 2.82, -7.95, 1.68, 0.16, 0.42, 'pex_czerw', segs=32, bevel=0.04)
    add_cyl(cn, 'Naczynie_CWU', 2.82, -8.52, 1.72, 0.14, 0.36, 'pex_nieb', segs=32, bevel=0.04)
    # Rzeczywiste rurociągi miedziane i w otulinie łączące PC -> Bufor -> CWU -> CO01
    pipes_114 = [
        ([(3.20, -7.32, 1.44), (3.20, -7.32, 2.15), (2.40, -7.12, 2.15), (2.40, -7.12, 1.05)], 0.018, 'miedz'),
        ([(3.34, -7.32, 1.44), (3.34, -7.32, 2.02), (2.52, -7.12, 2.02), (2.52, -7.12, 1.05)], 0.018, 'grafit'),
        ([(3.25, -7.62, 1.44), (3.25, -7.85, 1.92), (3.25, -8.44, 1.92), (3.25, -8.44, 1.85)], 0.018, 'miedz'),
        ([(2.82, -7.95, 1.92), (3.25, -7.95, 1.92)], 0.014, 'miedz'),
        ([(2.82, -8.52, 1.92), (3.25, -8.52, 1.92)], 0.014, 'miedz'),
        ([(1.90, -7.08, 1.10), (1.90, -7.08, 2.25), (3.10, -8.44, 2.25), (3.10, -8.44, 1.85)], 0.016, 'pex_nieb'),
    ]
    for ip, (pts_p, rr, mt) in enumerate(pipes_114):
        add_tube(cn, f'Rura_114_{ip}', pts_p, rr, mt)


build_plant_114()


# ====================================================================== 7. PODTYNKOWY OSPRZĘT SIMON 55 LINE + REALNE OPRAWY I ANEMOSTATY (ZERO WYSTAJĄCYCH KOSTEK!)
lights = []
NORM_ROT = {'N': 180.0, 'S': 0.0, 'E': 90.0, 'W': 270.0}

for k, a in MODEL['punkty'].items():
    pom, gr, x, y, z = a[0], a[1], a[2], a[3], a[4]
    xm, ym, zm = x / 1000.0, y / 1000.0, z / 1000.0
    norm = MODEL['punkty_normalne'].get(k, 'N')

    if gr == 'L':
        # Rzeczywiste oprawy wg modelu PT02
        if k in ('SM2', 'SM3'):
            # Kinkiet sypialni Aromas Endo: rozeta czarny chrom + mleczna szklana kula Ø130!
            ang = math.radians(NORM_ROT.get(norm, 270.0))
            dx, dy = -0.075 if norm == 'W' else 0.075, 0.0
            add_cyl('Oprawy', f'Op_{k}_roz', xm, ym, zm, 0.045, 0.022, 'chrom_cz', segs=24, rot_y=90)
            add_sphere('Oprawy', f'Op_{k}_kula', xm + dx, ym + dy, zm + 0.03, 0.068, 0.068, 0.068, 'swiatlo')
            ld = b.data.lights.new(f'L_{k}', 'POINT')
            ld.energy = 14.0
            ld.shadow_soft_size = 0.09
            ld.color = (1.0, 0.74, 0.44)
            lo = b.data.objects.new(f'L_{k}', ld)
            lo.location = (xm + dx * 1.3, ym + dy * 1.3, zm + 0.03)
            link_obj(lo, 'Swiatla')
            lights.append((ld, ld.energy, pom, k))
        elif k == 'J1':
            # Płaski lniany klosz Ø60 nad stołem jadalni!
            add_tube('Oprawy', 'Op_J1_linka', [(xm, ym, 2.80), (xm, ym, 1.82)], 0.004, 'antracyt')
            add_cyl('Oprawy', 'Op_J1_klosz', xm, ym, 1.72, 0.30, 0.17, 'tkanina_jasna', segs=48, bevel=0.01)
            add_cyl('Oprawy', 'Op_J1_dyf', xm, ym, 1.64, 0.27, 0.015, 'swiatlo', segs=36)
            ld = b.data.lights.new('L_J1', 'AREA')
            ld.shape = 'DISK'
            ld.size = 0.50
            ld.energy = 38.0
            ld.color = (1.0, 0.78, 0.52)
            lo = b.data.objects.new('L_J1', ld)
            lo.location = (xm, ym, 1.61)
            link_obj(lo, 'Swiatla')
            lights.append((ld, ld.energy, pom, k))
        elif k == 'Ku2':
            # Smukła czarna tuba liniowa 140 cm nad półwyspem
            add_tube('Oprawy', 'Op_Ku2_l1', [(xm, ym - 0.55, 2.80), (xm, ym - 0.55, 1.76)], 0.002, 'antracyt')
            add_tube('Oprawy', 'Op_Ku2_l2', [(xm, ym + 0.55, 2.80), (xm, ym + 0.55, 1.76)], 0.002, 'antracyt')
            add_cyl('Oprawy', 'Op_Ku2_tuba', xm, ym, 1.75, 0.018, 1.40, 'antracyt', segs=24, rot_x=90)
            ld = b.data.lights.new('L_Ku2', 'AREA')
            ld.shape = 'RECTANGLE'
            ld.size = 0.06
            ld.size_y = 1.35
            ld.energy = 32.0
            ld.color = (1.0, 0.84, 0.64)
            lo = b.data.objects.new('L_Ku2', ld)
            lo.location = (xm, ym, 1.72)
            link_obj(lo, 'Swiatla')
            lights.append((ld, ld.energy, pom, k))
        elif k in ('G4', 'PG1', 'Sp1', 'Gr1a', 'Gr1b', 'Gr2a', 'Gr2b'):
            add_box('Oprawy', f'Op_{k}', xm, ym, 2.77, 1.15, 0.055, 0.055, 'biel', bevel=0.002)
            add_box('Oprawy', f'Op_{k}_em', xm, ym, 2.742, 1.13, 0.048, 0.004, 'swiatlo', bevel=0.0)
            ld = b.data.lights.new(f'L_{k}', 'AREA')
            ld.shape = 'RECTANGLE'
            ld.size = 1.10
            ld.size_y = 0.06
            ld.energy = 36.0 if k.startswith('Gr') else 26.0
            ld.color = (1.0, 0.90, 0.78) if pom in ('1.13', '1.14', '1.15') else (1.0, 0.86, 0.70)
            lo = b.data.objects.new(f'L_{k}', ld)
            lo.location = (xm, ym, 2.73)
            link_obj(lo, 'Swiatla')
            lights.append((ld, ld.energy, pom, k))
        elif z >= 2550 and k not in ('S3', 'J3', 'SM4', 'G3a', 'G3b'):
            # Tuba natynkowa Ø 83 × 120 (P-229): biała obudowa, ciemna przesłona, cofnięte źródło; w 1.05 oprawa wpuszczana w GK
            dz = 0.0 if pom == '1.05' else 0.112
            add_cyl('Oprawy', f'Op_{k}_ram', xm, ym, 2.796 - dz / 2, 0.044, 0.008 + dz, 'biel', segs=24)
            add_cyl('Oprawy', f'Op_{k}_dark', xm, ym, 2.791 - dz, 0.032, 0.006, 'antracyt', segs=24)
            add_cyl('Oprawy', f'Op_{k}_led', xm, ym, 2.789 - dz, 0.022, 0.004, 'swiatlo', segs=20)
            ld = b.data.lights.new(f'L_{k}', 'AREA')
            ld.shape = 'DISK'
            ld.size = 0.14
            ld.energy = 15.0 if pom in ('1.09', '1.07') else 18.0
            ld.color = (1.0, 0.78, 0.54) if pom in ('1.09', '1.07') else (1.0, 0.84, 0.65)
            lo = b.data.objects.new(f'L_{k}', ld)
            lo.location = (xm, ym, 2.77 - dz)
            link_obj(lo, 'Swiatla')
            lights.append((ld, ld.energy, pom, k))
    else:
        # PODTYNKOWY OSPRZĘT SIMON 55 LINE — TYLKO WIDOCZNE PUNKTY NAŚCIENNE (POMIJAMY KONTAKTRONY W RAMACH, CZUJNIKI W WYLEWCE, WNĘTRZA SZAF!)
        if norm == 'SUFIT':
            if not k.startswith('CAM'):
                add_cyl('Osprzet', f'Suf_{k}', xm, ym, 2.792, 0.042 if k.startswith(('MW', 'CZ')) else 0.055, 0.016, 'biel', segs=24)
            continue
        if k in ('W2', 'W3'):
            # Realistyczny klimatyzator ścienny Mitsubishi MSZ-AP (798 × 219 × 299)
            rz = NORM_ROT.get(norm, 0.0)
            add_box('Osprzet', f'AC_{k}', xm, ym, zm, 0.798, 0.219, 0.299, 'biel', rot_z=rz, bevel=0.018)
            continue
        # Elementy ukryte (kontaktrony w oknach, czujniki podłogowe, mata za lustrem, moduły w rozdzielnicach, gniazda/manipulator w szafach)
        if k.startswith(('KT', 'TP', 'CO', 'LS', 'PS24', 'ZRZUT', 'UP-', 'C430', 'GW', 'SW-', 'RG', 'R-', 'CAM', 'W1', 'W7', 'PV', 'WB')) or k in ('GN9', 'GN89', 'GN3', 'GN4', 'GN5', 'MAN01', 'GN86', 'KN-P1', 'PIR01', 'GN1'):
            continue
        if k.startswith('ZA'):
            # Dyskretny czujnik zalania na posadzce (biały krążek Ø36×10 mm pod pralką/umywalką!)
            add_cyl('Osprzet', f'Zal_{k}', xm, ym, 0.006, 0.018, 0.010, 'biel', segs=20, bevel=0.002)
            continue
        rz = NORM_ROT.get(norm, 0.0)
        is_panel = k.startswith(('PN', 'HA1', 'MAN'))
        is_multi = k in ('GN14', 'GN24', 'GN52')
        sw = 0.206 if is_panel else (0.232 if is_multi else 0.088)
        sh = 0.131 if is_panel else 0.088
        sd = 0.010 if is_panel else 0.0075  # Płaska ramka podtynkowa 7,5–10 mm!
        off = sd / 2.0
        ox = xm + (off if norm == 'E' else (-off if norm == 'W' else 0.0))
        oy = ym + (off if norm == 'N' else (-off if norm == 'S' else 0.0))
        mat_o = 'ekran' if is_panel else ('osprzet_dab' if (pom == '1.01' or k == 'KL25') else 'osprzet')
        add_box('Osprzet', f'S55_{k}', ox, oy, zm, sw, sd, sh, mat_o, rot_z=rz, bevel=0.0015)

# Anemostaty Zehnder ComfoValve Luna (płaski biały dysk 25 mm pod stropem)
for k, a in MODEL['wentylacja'].items():
    if a['rodzaj'] == 'kompensacja':
        continue
    add_cyl('Osprzet', f'Anem_{k}', a['xy'][0] / 1000.0, a['xy'][1] / 1000.0, 2.785, 0.082, 0.025, 'biel', segs=32, bevel=0.006)

# Dedykowane fizyczne światła liniowe LED (TYLKO zatwierdzone strefy LED: lustra, karnisze, panel TV, wnęka kabiny, kominek, szafy 1.06/1.12!)
accent_lights = [
    ('LED_K2',   (11.42, -6.56, 1.40), (10.20, -6.56, 1.40), 1.06, 2.65, 22, (1.0, 0.80, 0.54)),
    ('LED_K2b',  (11.42, -5.40, 1.40), (10.20, -5.40, 1.40), 0.36, 2.65, 14, (1.0, 0.80, 0.54)),
    ('LED_W3_S', (9.08,  -7.25, 2.04), (9.08,  -7.25, 0.40), 0.14, 0.88, 14, (1.0, 0.78, 0.52)),
    ('LED_L2',   (16.62, -7.82, 1.50), (16.62, -9.20, 1.35), 1.65, 0.65, 24, (1.0, 0.84, 0.66)),
    ('LED_L3',   (16.62, -7.85, 0.34), (16.62, -7.85, 0.00), 1.60, 0.08, 8,  (1.0, 0.76, 0.48)),
    ('LED_WNEK', (17.52, -10.48, 1.52),(17.10, -10.48, 1.30), 0.08, 0.62, 10, (1.0, 0.78, 0.52)),
    ('LED_WC3',  (13.01, -11.55, 1.50),(13.01, -10.50, 1.40), 0.55, 0.65, 14, (1.0, 0.82, 0.62)),
    ('LED_S3',   (11.35, -17.12, 2.66),(11.35, -17.12, 1.20), 3.80, 0.08, 28, (1.0, 0.74, 0.46)),
    ('LED_S4',   (13.34, -15.05, 1.45),(13.44, -15.05, 1.45), 2.30, 0.10, 22, (1.0, 0.76, 0.50)),
    ('LED_SM4',  (15.64, -17.12, 2.66),(15.64, -17.12, 1.20), 3.40, 0.08, 24, (1.0, 0.74, 0.46)),
    ('LED_SM5',  (14.32, -11.75, 0.05),(14.60, -11.75, 0.00), 0.08, 3.20, 10, (1.0, 0.72, 0.42)),
    ('LED_SM7',  (13.69, -15.27, 1.50),(13.65, -15.27, 1.50), 1.55, 0.10, 18, (1.0, 0.74, 0.48)),
    ('LED_ZAGL', (17.52, -15.24, 1.18),(17.52, -15.24, 2.40), 0.08, 1.85, 14, (1.0, 0.74, 0.46)),
    ('LED_KOM',  (11.90, -12.68, 0.72),(11.40, -14.50, 0.72), 0.65, 0.45, 32, (1.0, 0.44, 0.14)),
    ('LED_GAR1', (16.62, -12.80, 1.95),(16.62, -12.80, 0.60), 1.80, 0.10, 14, (1.0, 0.80, 0.56)),
    ('LED_GAR2', (16.62, -11.68, 1.95),(16.62, -11.68, 0.60), 1.80, 0.10, 14, (1.0, 0.80, 0.56)),
]
for name, loc, aim, sx, sy, en, col in accent_lights:
    ld = b.data.lights.new(name, 'AREA')
    ld.shape = 'RECTANGLE'
    ld.size = sx
    ld.size_y = sy
    ld.energy = en
    ld.color = col
    lo = b.data.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    link_obj(lo, 'Swiatla')
    lights.append((ld, en, 'ACCENT', name))

# Miękkie doświetlenie dzienne TYLKO dla rzutów ortogonalnych z góry
sun_top = b.data.lights.new('SunTop_Ortho', 'AREA')
sun_top.shape = 'DISK'
sun_top.size = 18.0
sun_top.energy = 0.0
sun_top.color = (1.0, 0.96, 0.92)
sun_ob = b.data.objects.new('SunTop_Ortho', sun_top)
sun_ob.location = (8.9, -8.7, 15.0)
link_obj(sun_ob, 'Swiatla')


# ====================================================================== 8. KAMERY ARCHITEKTONICZNE (NATURALNE OGNISKOWE 22–28 mm, PIONY PIONOWE!)
# Format: nazwa: (pos, aim, lens_mm_lub_ortho, flagi: 'ortho' | 'night' | 'open_tech' | 'open_wardrobe')
CAMS = {
    # --- 5 UJĘĆ PRÓBNYCH ETAPU F (BRAMKA JAKOŚCIOWA!) ---
    '01_Salon_Dzien':             ((9.92, -12.95, 1.48), (12.55, -15.55, 1.10), 22.0, ''),
    '02_Sypialnia_Dzien':         ((14.22, -16.82, 1.45), (16.75, -15.05, 1.05), 22.0, ''),
    '03_Lazienka_105_Umywalki':   ((16.02, -10.55, 1.46), (16.65, -7.82, 1.16), 20.0, ''),
    '04_Pralnia_103_Zamknieta':   ((12.88, -7.92, 1.48), (12.55, -5.35, 1.12), 20.0, ''),
    '05_Pralnia_103_Otwarte_CO':  ((12.32, -7.85, 1.38), (13.52, -6.92, 0.80), 21.0, 'open_tech'),

    # --- POZOSTAŁE UJĘCIA FINALNE ETAPU H (WSZYSTKIE 15 POMIESZCZEŃ + WIECZÓR + OTWARTE SZAFY + RZUTY!) ---
    '00_Parter_Rzut_Gora':        ((8.90, -8.75, 26.0),  (8.90, -8.75, 0.0),   26.5, 'ortho'),
    '00_Strefa_Dzienna_Rzut':     ((7.90, -12.40, 18.0), (7.90, -12.40, 0.0),  12.2, 'ortho'),
    '00_Strefa_Prywatna_Rzut':    ((14.80, -10.50, 18.0),(14.80, -10.50, 0.0), 14.5, 'ortho'),
    '01b_Salon_Wieczor':          ((9.92, -12.95, 1.48), (12.55, -15.55, 1.10), 22.0, 'night'),
    '01c_Salon_Kominek_Fotel':    ((10.72, -16.25, 1.44), (12.15, -12.55, 1.00), 22.0, 'night'),
    '02b_Sypialnia_TV_Wieczor':   ((16.55, -16.60, 1.46),(13.85, -15.10, 1.15), 22.0, 'night'),
    '03b_Lazienka_105_Kabina':    ((16.12, -8.40, 1.46), (17.20, -10.45, 1.15), 20.0, ''),
    '05b_Pralnia_103_Otwarta_RPral': ((12.95, -6.45, 1.35), (12.15, -8.18, 1.18), 21.0, 'open_tech'),
    '06_Wiatrolap_101':           ((9.92, -4.96, 1.36),  (11.45, -6.72, 1.18), 17.5, ''),
    '06b_Wiatrolap_Zabudowa_W3':  ((11.24, -5.18, 1.42), (9.22, -7.28, 1.30),  19.0, ''),
    '06c_Wiatrolap_WariantB_Polokragle': ((10.02, -5.12, 1.44), (11.38, -7.55, 1.32), 18.5, 'var_b'),
    '06d_Wiatrolap_Sciana_Lustra_Front': ((7.75, -6.62, 1.38), (11.50, -6.62, 1.36), 24.0, 'front_mirror'),
    '07_Sluza_112_Otwarta':       ((7.42, -6.58, 1.42),  (8.85, -7.52, 1.15),  19.0, 'open_wardrobe'),
    '08_Gabinet_104_Praca':       ((14.42, -6.92, 1.48), (16.45, -4.45, 1.08), 22.0, ''),
    '08b_Gabinet_104_Tlo_Sofa':   ((16.85, -4.65, 1.46), (14.55, -6.85, 1.12), 22.0, ''),
    '09_Garderoba_106_Otwarta':   ((15.72, -12.24, 1.48),(17.45, -12.24, 1.22), 19.0, 'open_wardrobe'),
    '10_WC_Goscinne_108':         ((12.75, -10.18, 1.46),(12.65, -11.45, 1.15), 19.0, ''),
    '11_Jadalnia_Schody_110':     ((6.20, -12.68, 1.50), (8.65, -9.85, 1.20),  22.0, ''),
    '12_Kuchnia_P4_111':          ((6.25, -12.42, 1.50), (3.65, -10.15, 1.15), 22.0, ''),
    '13_Spizarnia_113':           ((5.15, -8.62, 1.48),  (4.85, -7.25, 1.15),  19.0, ''),
    '14_Maszynownia_114':         ((1.12, -7.12, 1.50),  (2.75, -8.45, 1.15),  19.0, ''),
    '14b_Maszynownia_114_RAUT_Otw': ((1.45, -7.55, 1.38),(0.28, -7.58, 1.15),  21.0, 'open_tech'),
    '15_Garaz_115':               ((6.55, -0.45, 2.22),  (1.85, -6.20, 1.10),  19.0, ''),
}

CAM_OBJS = {}
for k, (pos, aim, val_lens, flags) in CAMS.items():
    cd = b.data.cameras.new(k)
    co = b.data.objects.new(k, cd)
    co.location = pos
    cd.clip_start = 2.22 if flags == 'front_mirror' else 0.04
    if flags == 'ortho':
        cd.type = 'ORTHO'
        cd.ortho_scale = val_lens
    else:
        cd.lens = val_lens
        # Piony idealnie pionowe (architektoniczny shift_y zamiast pochylania kamery!)
        dist = max(0.5, (Vector(aim) - Vector(pos)).length)
        cd.shift_y = max(-0.22, min(0.18, (aim[2] - pos[2]) / dist * 0.55))
        aim = (aim[0], aim[1], pos[2])
    co.rotation_euler = (Vector(aim) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    link_obj(co, 'Kamery')
    CAM_OBJS[k] = co


def apply_camera_state(k):
    pos, aim, val_lens, flags = CAMS[k]
    s.camera = CAM_OBJS[k]
    is_ortho = (flags == 'ortho')
    is_night = (flags == 'night')
    is_open_tech = (flags == 'open_tech')
    is_open_ward = (flags == 'open_wardrobe')
    is_var_b = (flags == 'var_b')

    w_bg.inputs['Strength'].default_value = 0.015 if is_night else (0.55 if is_ortho else 0.55)
    s.view_settings.exposure = 0.85 if is_night else (-0.35 if is_ortho else 0.25)
    sun_top.energy = 1100.0 if is_ortho else 0.0

    for ld, en, pom, name in lights:
        if is_ortho:
            ld.energy = en * 0.25
        elif is_night:
            if name in ('LED_S3', 'LED_S4', 'LED_KOM', 'LED_SM4', 'LED_SM5', 'LED_SM7', 'LED_ZAGL', 'SM2', 'SM3', 'S1a', 'S1b'):
                ld.energy = en * (1.35 if name.startswith('LED_') else 0.75)
            else:
                ld.energy = en * 0.12
        else:
            ld.energy = en * 0.90

    # Sterowanie widocznością sufitów, otwartych szaf i otwartych rozdzielnic!
    for cname, col in COLL.items():
        if cname in ('Sufit', 'Oprawy', 'Osprzet'):
            col.hide_render = is_ortho if cname == 'Sufit' else is_ortho
        elif cname == 'Drzwi_Tech_Zamkniete':
            col.hide_render = is_open_tech
        elif cname == 'Wnetrze_Tech_Otwarte':
            col.hide_render = not is_open_tech
        elif cname in ('Fronty_Garderob', 'Drzwi_Przes_112'):
            col.hide_render = is_open_ward
        elif cname == 'WariantA_Lustro':
            col.hide_render = is_var_b
        elif cname == 'WariantB_Lustro':
            col.hide_render = not is_var_b


ETAP_F_KEYS = ['01_Salon_Dzien', '02_Sypialnia_Dzien', '03_Lazienka_105_Umywalki', '04_Pralnia_103_Zamknieta', '05_Pralnia_103_Otwarte_CO']

if mode == 'etap_f':
    selected = ETAP_F_KEYS
    out_dir = VIZ_F
    s.render.resolution_x, s.render.resolution_y = 1920, 1280
    s.cycles.samples = 64
elif mode == 'final':
    selected = list(CAMS.keys())
    out_dir = VIZ
    s.render.resolution_x, s.render.resolution_y = 2160, 1440
    s.cycles.samples = 64
else:
    selected = [x.strip() for x in mode.split(',') if x.strip() in CAMS]
    out_dir = VIZ
    s.render.resolution_x, s.render.resolution_y = 2160, 1440
    s.cycles.samples = 64

apply_camera_state('01_Salon_Dzien')
if save_blend:
    b.context.preferences.filepaths.save_version = 0
    try:
        b.ops.file.pack_all()
    except Exception:
        pass
    b.ops.wm.save_as_mainfile(filepath=str(SRC / 'Parter_PT02.blend'))
    print('SAVED BLEND: Parter_PT02.blend', flush=True)

for k in selected:
    apply_camera_state(k)
    s.render.filepath = str(out_dir / f'{k}.png')
    b.ops.render.render(write_still=True)
    print(f'RENDER PT02 OK: {k}.png ({s.render.resolution_x}x{s.render.resolution_y}, {s.cycles.samples} spp)', flush=True)
