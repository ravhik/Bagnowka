# -*- coding: utf-8 -*-
"""Fotorealistyczne wizualizacje 3D Spiżarni 1.13 v2 + drzwi pivotowych KB-2 (Blender 5.2 Cycles GPU).

1:1 z geometrią cad_spizarnia.py (układ równoległy bez martwych narożników, mikrofalówka w PW-2, wolne okno O11,
drzwi pivotowe KB-2 z przesuniętą osią x=5620, spójne fronty KB 480+480 | 580+579 | 600).
"""
import math
import os
import sys
from pathlib import Path

import bpy
from mathutils import Euler, Vector

OUT_DIR = Path(r'C:\Projects\Bagnowka\02_Kondygnacje\01_Parter\1.13_Spizarnia\02_wnetrze')
OUT_DIR.mkdir(parents=True, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dev_type in ('CUDA', 'HIP', 'ONEAPI'):
        try:
            prefs.compute_device_type = dev_type
            prefs.get_devices()
            if any(d.type == dev_type for d in prefs.devices):
                for d in prefs.devices:
                    d.use = (d.type == dev_type)
                sc.cycles.device = 'GPU'
                print(f'CYCLES GPU: {dev_type}', flush=True)
                break
        except Exception:
            pass
    sc.cycles.samples = 96
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    sc.cycles.max_bounces = 8
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 4
    sc.render.resolution_x = 1600
    sc.render.resolution_y = 1200
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Base Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = -0.25

    world = bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.78, 0.80, 0.84, 1.0)
    bg.inputs[1].default_value = 0.35


def make_mat(name, col, rough=0.45, metal=0.0, coat=0.0, em=0.0, em_col=None, wood=False, trans=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (*col, 1.0)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    if 'Coat Weight' in bsdf.inputs:
        bsdf.inputs['Coat Weight'].default_value = coat
    if trans > 0 and 'Transmission Weight' in bsdf.inputs:
        bsdf.inputs['Transmission Weight'].default_value = trans
        bsdf.inputs['IOR'].default_value = 1.5
    if em > 0 and 'Emission Strength' in bsdf.inputs:
        bsdf.inputs['Emission Color'].default_value = (*(em_col or col), 1.0)
        bsdf.inputs['Emission Strength'].default_value = em
    if wood:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (1.5, 12.0, 2.0)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        noi = nt.nodes.new('ShaderNodeTexNoise')
        noi.inputs['Scale'].default_value = 6.0
        noi.inputs['Detail'].default_value = 8.0
        noi.inputs['Distortion'].default_value = 0.8
        nt.links.new(mp.outputs['Vector'], noi.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].color = (col[0] * 0.72, col[1] * 0.68, col[2] * 0.64, 1.0)
        cr.color_ramp.elements[1].color = (min(1, col[0] * 1.12), min(1, col[1] * 1.10), min(1, col[2] * 1.06), 1.0)
        nt.links.new(noi.outputs['Fac'], cr.inputs['Fac'])
        nt.links.new(cr.outputs['Color'], bsdf.inputs['Base Color'])
    return m


def add_box(name, x0, y0, z0, x1, y1, z1, mat, bevel=0.002):
    cx, cy, cz = (x0 + x1) / 2000.0, (y0 + y1) / 2000.0, (z0 + z1) / 2000.0
    sx, sy, sz = abs(x1 - x0) / 1000.0, abs(y1 - y0) / 1000.0, abs(z1 - z0) / 1000.0
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, cz))
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0 and min(sx, sy, sz) > bevel * 4:
        mod = ob.modifiers.new('Bevel', 'BEVEL')
        mod.width = bevel
        mod.segments = 2
    ob.data.materials.append(mat)
    return ob


def add_cyl(name, x, y, z0, z1, r_mm, mat, seg=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r_mm / 1000.0, depth=(z1 - z0) / 1000.0,
                                        location=(x / 1000.0, y / 1000.0, (z0 + z1) / 2000.0))
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    return ob


def add_area(name, loc_mm, target_mm, sx, sy, energy, col=(1.0, 0.96, 0.90)):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.shape = 'RECTANGLE'
    ld.size = sx / 1000.0
    ld.size_y = sy / 1000.0
    ld.color = col
    ob = bpy.data.objects.new(name, ld)
    bpy.context.collection.objects.link(ob)
    ob.location = Vector((loc_mm[0] / 1000.0, loc_mm[1] / 1000.0, loc_mm[2] / 1000.0))
    d = Vector((target_mm[0] / 1000.0, target_mm[1] / 1000.0, target_mm[2] / 1000.0)) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def build_scene():
    clear_scene()
    M = {
        'wall': make_mat('Tynk', (0.86, 0.84, 0.81), rough=0.72),
        'ceil': make_mat('Sufit', (0.93, 0.92, 0.90), rough=0.80),
        'floor': make_mat('GresP1', (0.76, 0.74, 0.70), rough=0.35, coat=0.1),
        'kaszmir': make_mat('KaszmirF4', (0.64, 0.59, 0.54), rough=0.32, coat=0.1),
        'biel_meb': make_mat('BielMebF3', (0.88, 0.86, 0.83), rough=0.36),
        'dab': make_mat('DabF2', (0.48, 0.34, 0.21), rough=0.40, wood=True),
        'blat': make_mat('KonglomeratB1', (0.88, 0.86, 0.82), rough=0.22, coat=0.25),
        'cokol': make_mat('Cokol', (0.16, 0.16, 0.16), rough=0.45),
        'grafit': make_mat('Grafit', (0.10, 0.10, 0.11), rough=0.38),
        'czarny': make_mat('CzarnyMat', (0.04, 0.04, 0.05), rough=0.30, metal=0.6),
        'szklo_cz': make_mat('SzkloCzarne', (0.03, 0.03, 0.04), rough=0.06, coat=0.9),
        'stal': make_mat('StalInox', (0.62, 0.64, 0.66), rough=0.24, metal=0.92),
        'szklo': make_mat('Szklo', (0.88, 0.94, 0.96), rough=0.04, trans=0.88),
        'led': make_mat('LED3000K', (1.0, 0.92, 0.78), em=14.0, em_col=(1.0, 0.90, 0.72)),
        'led4k': make_mat('LED4000K', (1.0, 0.98, 0.94), em=18.0, em_col=(1.0, 0.97, 0.92)),
        'wiklina': make_mat('SkrzynkaDab', (0.42, 0.28, 0.16), rough=0.65, wood=True),
        'sloik1': make_mat('SloikTerakota', (0.52, 0.26, 0.16), rough=0.25, coat=0.4),
        'sloik2': make_mat('SloikOliwka', (0.34, 0.40, 0.24), rough=0.25, coat=0.4),
        'sloik3': make_mat('SloikKrem', (0.76, 0.70, 0.58), rough=0.35),
        'garaz': make_mat('GarazTlo', (0.32, 0.34, 0.36), rough=0.85),
    }

    # 1. ARCHITEKTURA SPIŻARNI 1.13 + PRZYLEGŁY PAS KUCHNI 1.11 + TŁO GARAŻU (ZA O11)
    # Posadzka i sufit
    add_box('Posadzka', 2600, -13200, -40, 7400, -6700, 0, M['floor'], 0)
    add_box('Sufit', 2600, -13200, 2800, 7400, -6700, 2900, M['ceil'], 0)
    # Ściany spiżarni
    add_box('Sciana_W', 3480, -9000, 0, 3735, -6760, 2800, M['wall'], 0)
    add_box('Sciana_E', 6305, -9000, 0, 6560, -6760, 2800, M['wall'], 0)
    add_box('Sciana_N_W', 3735, -7015, 0, 4680, -6760, 2800, M['wall'], 0)
    add_box('Sciana_N_E', 5600, -7015, 0, 6305, -6760, 2800, M['wall'], 0)
    add_box('Sciana_N_PodOknem', 4680, -7015, 0, 5600, -6760, 910, M['wall'], 0)
    add_box('Sciana_N_NadOknem', 4680, -7015, 2010, 5600, -6760, 2800, M['wall'], 0)
    # Ściana południowa D4 (z poszerzonym otworem 4720..5670, wys 2220!)
    add_box('Sciana_S_W', 3735, -8975, 0, 4720, -8825, 2800, M['wall'], 0)
    add_box('Sciana_S_E', 5670, -8975, 0, 6560, -8825, 2800, M['wall'], 0)
    add_box('Sciana_S_NadD4', 4720, -8975, 2220, 5670, -8825, 2800, M['wall'], 0)
    # Obudowa przesuniętego pionu S1 (4385..4700, -8825..-8695)
    add_box('Pion_S1', 4385, -8825, 0, 4700, -8695, 2800, M['wall'], 0.002)
    # Ściany pomocnicze kuchni i garażu (zamknięcie przestrzeni)
    add_box('Sciana_Kuch_W', 2600, -13200, 0, 2650, -8975, 2800, M['wall'], 0)
    add_box('Sciana_Kuch_S', 2600, -13250, 0, 7400, -13200, 2800, M['wall'], 0)
    add_box('Garaz_Tlo_N', 3400, -5200, 0, 6800, -5100, 2800, M['garaz'], 0)
    add_box('Garaz_Tlo_Podl', 3400, -6760, -40, 6800, -5100, 0, M['garaz'], 0)

    # OKNO PODAWCZE O11 (4680..5600, h 910..2010) — dębowa rama + szyba + wzmocniony parapet przeładunkowy B1!
    add_box('O11_RamaL', 4680, -7005, 910, 4740, -6770, 2010, M['dab'], 0.002)
    add_box('O11_RamaP', 5540, -7005, 910, 5600, -6770, 2010, M['dab'], 0.002)
    add_box('O11_RamaG', 4740, -7005, 1950, 5540, -6770, 2010, M['dab'], 0.002)
    add_box('O11_RamaD', 4740, -7005, 910, 5540, -6770, 965, M['dab'], 0.002)
    add_box('O11_Szyba', 4740, -6890, 965, 5540, -6870, 1950, M['szklo'], 0)
    # Poszerzony parapet przeładunkowy B1 (960×350 mm, h 880..910 — pod spodem 100% wolna podłoga!)
    add_box('Parapet_O11', 4660, -7125, 880, 5620, -6780, 910, M['blat'], 0.003)
    # Składany stołek-drabinka oparty płasko pod oknem O11 (dowód wolnej przestrzeni!)
    add_box('Stolek_BokL', 4940, -7060, 0, 4970, -7018, 560, M['dab'], 0.002)
    add_box('Stolek_BokP', 5310, -7060, 0, 5340, -7018, 560, M['dab'], 0.002)
    add_box('Stolek_St1', 4970, -7075, 220, 5310, -7018, 245, M['dab'], 0.002)
    add_box('Stolek_St2', 4970, -7085, 450, 5310, -7018, 475, M['dab'], 0.002)
    # Szyna ścienna z 4 hakami na torby zakupowe (po lewej od O11: x=4250..4620)
    add_box('Szyna_Torby', 4260, -7015, 1520, 4610, -6995, 1555, M['czarny'], 0.001)

    # 2. ŚCIANA ZACHODNIA PW (3 równe moduły 600+600+600, gł. 450 mm: x=3735..4185, y=-8815..-7021, h=2650!)
    add_box('PW_Cokol', 3735, -8815, 0, 4135, -7021, 80, M['cokol'], 0)
    # Pionowe przegrody korpusu (4 ściany pionowe 18 mm)
    for y_div in (-8815, -8217, -7619, -7039):
        add_box(f'PW_Bok_{y_div}', 3735, y_div, 80, 4185, y_div + 18, 2650, M['biel_meb'], 0.001)
    add_box('PW_Gora', 3735, -8815, 2632, 4185, -7021, 2650, M['biel_meb'], 0.001)
    add_box('PW_Plecy', 3735, -8815, 80, 3750, -7021, 2650, M['biel_meb'], 0)

    # PW-1 (płd.: -8797..-8217): 2 głębokie szuflady (80..450, 454..820) + 5 półek
    for z0, z1 in ((82, 448), (454, 818)):
        add_box(f'PW1_Szufl_{z0}', 4166, -8795, z0, 4186, -8219, z1, M['kaszmir'], 0.002)
        add_box(f'PW1_Uchw_{z0}', 4186, -8580, z1 - 36, 4202, -8430, z1 - 22, M['czarny'], 0.001)
    for zp in (820, 1140, 1460, 1780, 2100, 2380):
        add_box(f'PW1_Polka_{zp}', 3750, -8797, zp, 4175, -8217, zp + 20, M['dab'], 0.001)
    # Produkty na półkach PW-1 (słoiki/puszki/pudełka)
    for zp in (840, 1160, 1480, 1800):
        for k in range(5):
            add_cyl(f'PW1_Jar_{zp}_{k}', 3980, -8730 + k * 105, zp, zp + 165, 38, M['sloik3'] if k % 2 else M['sloik2'])

    # PW-2 (środkowy: -8199..-7619): 3 szuflady + WNĘKA MIKROFALÓWKI (1020..1410) z LED Sp2b + 3 półki!
    for z0, z1 in ((82, 476), (482, 776), (782, 1000)):
        add_box(f'PW2_Szufl_{z0}', 4166, -8197, z0, 4186, -7621, z1, M['kaszmir'], 0.002)
        add_box(f'PW2_Uchw_{z0}', 4186, -7980, z1 - 36, 4202, -7830, z1 - 22, M['czarny'], 0.001)
    add_box('PW2_BlatMikro', 3750, -8199, 1000, 4185, -7619, 1022, M['dab'], 0.002)
    add_box('PW2_GoraMikro', 3750, -8199, 1410, 4185, -7619, 1432, M['dab'], 0.002)
    add_box('PW2_LED_Sp2b', 4135, -8185, 1404, 4155, -7635, 1410, M['led'], 0)
    # Czarna nowoczesna mikrofalówka we wnęce PW-2 (h 1022..1332, gł. 380 mm!)
    add_box('Mikrofalowka_Korp', 3790, -8155, 1022, 4150, -7665, 1332, M['czarny'], 0.004)
    add_box('Mikrofalowka_Szyba', 4150, -8140, 1055, 4166, -7770, 1300, M['szklo_cz'], 0.002)
    add_box('Mikrofalowka_Panel', 4150, -7755, 1055, 4164, -7680, 1300, M['grafit'], 0.001)
    add_box('Mikrofalowka_Uchwyt', 4166, -7790, 1085, 4185, -7774, 1270, M['stal'], 0.002)
    for zp in (1760, 2080, 2380):
        add_box(f'PW2_Polka_{zp}', 3750, -8199, zp, 4175, -7619, zp + 20, M['dab'], 0.001)
    for zp in (1432, 1780, 2100):
        for k in range(5):
            add_cyl(f'PW2_Jar_{zp}_{k}', 3990, -8130 + k * 105, zp, zp + 150, 36, M['sloik1'] if k % 2 else M['sloik3'])

    # PW-3 (północny przy O11: -7601..-7039): 3 wysuwane ażurowe skrzynki na warzywa + półki górne!
    for idx_sk, (z0, z1) in enumerate(((100, 360), (400, 660), (700, 960))):
        # Ażurowa skrzynka dębowa (3 poziome szczebelki frontowe — widać przewiew!)
        add_box(f'PW3_SkrzDno_{idx_sk}', 3770, -7580, z0, 4170, -7060, z0 + 16, M['wiklina'], 0.001)
        add_box(f'PW3_SkrzBokL_{idx_sk}', 3770, -7580, z0, 4170, -7564, z1, M['wiklina'], 0.001)
        add_box(f'PW3_SkrzBokP_{idx_sk}', 3770, -7076, z0, 4170, -7060, z1, M['wiklina'], 0.001)
        for zb in (z0 + 20, z0 + 95, z0 + 170):
            add_box(f'PW3_Listwa_{idx_sk}_{zb}', 4155, -7580, zb, 4174, -7060, zb + 52, M['wiklina'], 0.002)
    for zp in (1000, 1410, 1780, 2120, 2380):
        add_box(f'PW3_Polka_{zp}', 3750, -7601, zp, 4175, -7039, zp + 20, M['dab'], 0.001)
    for zp in (1020, 1430, 1800):
        add_box(f'PW3_Kosz_{zp}', 3810, -7540, zp, 4150, -7100, zp + 210, M['sloik3'], 0.005)

    # 3. ŚCIANA WSCHODNIA PE (3 równe moduły 600+600+600, gł. 600 mm: x=5705..6305, blat B1 h=890..910!)
    add_box('PE_Blat', 5705, -8820, 890, 6305, -7020, 910, M['blat'], 0.003)
    add_box('PE_Cokol', 5755, -8815, 0, 6305, -7021, 80, M['cokol'], 0)
    # PE-1 (płd.: -8815..-8217): chłodziarka podblatowa 550×560×850
    add_box('PE1_Chlodziarka', 5730, -8785, 0, 6280, -8245, 850, M['biel_meb'], 0.005)
    add_box('PE1_ChlodUchw', 5712, -8740, 760, 5730, -8560, 780, M['stal'], 0.002)
    # PE-2 (środkowy: -8217..-7619): 3 szuflady pełny wysuw
    add_box('PE2_Korpus', 5725, -8217, 80, 6305, -7619, 890, M['biel_meb'], 0.001)
    for z0, z1 in ((82, 376), (382, 646), (652, 886)):
        add_box(f'PE2_Szufl_{z0}', 5705, -8214, z0, 5725, -7622, z1, M['kaszmir'], 0.002)
        add_box(f'PE2_Uchw_{z0}', 5689, -7990, z1 - 36, 5705, -7840, z1 - 22, M['czarny'], 0.001)
    # PE-3 (płn. przy O11: -7619..-7021): wysuwana segregacja (szkło + papier)
    add_box('PE3_Korpus', 5725, -7619, 80, 6305, -7021, 890, M['biel_meb'], 0.001)
    add_box('PE3_SegregFront', 5705, -7616, 82, 5725, -7024, 886, M['kaszmir'], 0.002)
    add_box('PE3_SegregUchw', 5689, -7395, 850, 5705, -7245, 864, M['czarny'], 0.001)

    # Sprzęty na blacie wschodnim PE (robot planetarny w PE-1, opiekacz+blender w PE-2, AirFryer w PE-3 pod wywiewem!)
    # Robot planetarny
    add_box('Robot_Podst', 5880, -8680, 910, 6180, -8440, 955, M['biel_meb'], 0.006)
    add_box('Robot_Ramie', 6060, -8640, 955, 6190, -8480, 1210, M['biel_meb'], 0.008)
    add_box('Robot_Glowa', 5870, -8635, 1140, 6190, -8485, 1245, M['biel_meb'], 0.010)
    add_cyl('Robot_Misa', 5960, -8560, 955, 1120, 105, M['stal'])
    # Opiekacz + blender
    add_box('Opiekacz', 5960, -8110, 910, 6190, -7870, 1070, M['stal'], 0.006)
    add_cyl('Blender_Podst', 6060, -7740, 910, 1050, 72, M['czarny'])
    add_cyl('Blender_Dzban', 6060, -7740, 1050, 1270, 68, M['szklo'])
    # AirFryer (PE-3 pod wywiewem W-1.13!)
    add_box('AirFryer', 5860, -7490, 910, 6200, -7140, 1230, M['czarny'], 0.018)
    add_box('AirFryer_Uchw', 5838, -7365, 970, 5860, -7265, 1120, M['stal'], 0.003)

    # 3 półki dębowe nad blatem wschodnim PE (+1560, +1900, +2240) + LED Sp2a + gniazda GN28, GN83!
    for zp in (1560, 1900, 2240):
        add_box(f'PE_Polka_{zp}', 6005, -8820, zp, 6305, -7020, zp + 24, M['dab'], 0.002)
        for k in range(11):
            add_cyl(f'PE_Jar_{zp}_{k}', 6150, -8720 + k * 160, zp + 24, zp + 165, 38,
                    [M['sloik1'], M['sloik2'], M['sloik3']][k % 3])
    add_box('PE_LED_Sp2a', 6025, -8800, 1554, 6045, -7040, 1560, M['led'], 0)
    # Gniazda podwójne Simon 55 na ścianie wschodniej
    for gy, nm in ((-7320, 'GN28'), (-8220, 'GN83')):
        add_box(f'{nm}_Ramka', 6294, gy - 75, 1060, 6305, gy + 75, 1140, M['biel_meb'], 0.001)
    # Wywiew W-1.13 na suficie nad AirFryerem + oprawa liniowa Sp1 w osi x=4945
    add_cyl('W_113_Anem', 5700, -7320, 2782, 2800, 82, M['biel_meb'])
    add_box('Sp1_Oprawa', 4915, -8320, 2765, 4975, -7320, 2800, M['czarny'], 0.002)
    add_box('Sp1_Klosz', 4923, -8310, 2760, 4967, -7330, 2766, M['led4k'], 0)

    # 4. ZABUDOWA WYSOKA KUCHNI KB + SPÓJNE FRONTY + DRZWI PIVOTOWE KB-2 (UCHYLONE O 55°!) + ZS-0 Z KL25/HA1!
    # Cokół ciągły PRZERWANY w świetle drzwi pivotowych KB-2 (zero progu w przejściu!)
    add_box('KB_Cokol_L', 3761, -9546, 0, 4721, -8995, 100, M['cokol'], 0)
    add_box('KB_Cokol_P', 5880, -9546, 0, 6720, -8995, 100, M['cokol'], 0)
    # KB-1 wnęka lodówki 800 mm (3781..4581) + nadstawka 2×480 (3761..4721) + prawy słupek 140 (4581..4721)
    add_box('KB1_BokL', 3761, -9596, 0, 3781, -8995, 2780, M['grafit'], 0.001)
    add_box('KB1_BokP', 4581, -9596, 100, 4721, -8995, 2200, M['kaszmir'], 0.002)
    add_box('KB1_NadL', 3761, -9596, 2204, 4239, -8995, 2780, M['kaszmir'], 0.002)
    add_box('KB1_NadP', 4243, -9596, 2204, 4719, -8995, 2780, M['kaszmir'], 0.002)
    # Lodówka Haier 70 (czarne szkło)
    add_box('Lodowka_Haier', 3831, -9655, 0, 4531, -9020, 2005, M['szklo_cz'], 0.006)
    add_box('Lodowka_Szpara', 3831, -9658, 720, 4531, -9650, 728, M['czarny'], 0)
    # Nadstawka nad drzwiami pivotowymi KB-2 (4721..5880, h 2204..2780, 2 równe fronty 580+579!)
    add_box('KB2_NadL', 4723, -9596, 2204, 5299, -8995, 2780, M['kaszmir'], 0.002)
    add_box('KB2_NadP', 5303, -9596, 2204, 5878, -8995, 2780, M['kaszmir'], 0.002)
    # Dębowy sufit i boki tunelu wejścia do spiżarni
    add_box('Tunel_Sufit', 4721, -9596, 2196, 5880, -8825, 2208, M['dab'], 0)
    add_box('Tunel_BokL', 4716, -9596, 0, 4728, -8825, 2200, M['dab'], 0)

    # DRZWI PIVOTOWE KB-2 (1159 × 2190 × 46 mm, OŚ PIVOTU x=5620, y=-9570 — UCHYLONE O 58° DO SPIŻARNI!)
    # Tworzymy skrzydło w układzie osi pivotu (0,0), obracamy wokół Z o -58° (długie ramię 899 wchodzi w +Y do spiżarni, ogon 260 w -Y do kuchni!)
    piv = Vector((5.620, -9.570, 0.0))
    ang_rad = math.radians(-58.0)  # obrót CW: (-0.899, 0) -> (-0.476, +0.762) do spiżarni; (+0.260, 0) -> (+0.138, -0.220) do kuchni!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    leaf = bpy.context.active_object
    leaf.name = 'KB2_Drzwi_Pivot'
    # Przesuń geometrię w lokalnych współrzędnych tak, by (0,0) było na osi pivotu!
    # Lokalnie X: -0.899 .. +0.260 (szer. 1.159), Y: -0.023 .. +0.023, Z: 0.010 .. 2.195
    for v in leaf.data.vertices:
        v.co.x = -0.899 if v.co.x < 0 else 0.260
        v.co.y = -0.023 if v.co.y < 0 else 0.023
        v.co.z = 0.010 if v.co.z < 0 else 2.195
    leaf.location = piv
    leaf.rotation_euler = Euler((0, 0, ang_rad), 'XYZ')
    leaf.data.materials.append(M['kaszmir'])
    # Pionowy frez optyczny pośrodku skrzydła (580+579 mm) + poziomy frez +910
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0))
    frez = bpy.context.active_object
    frez.name = 'KB2_Frez_Srodek'
    for v in frez.data.vertices:
        v.co.x = -0.322 if v.co.x < 0 else -0.318
        v.co.y = -0.025 if v.co.y < 0 else -0.021
        v.co.z = 0.100 if v.co.z < 0 else 2.195
    frez.location = piv
    frez.rotation_euler = Euler((0, 0, ang_rad), 'XYZ')
    frez.data.materials.append(M['cokol'])
    # Dolny i górny trzpień osi pivotu (widoczny detal stalowy!)
    add_cyl('Pivot_Os_Dol', 5620, -9570, 0, 12, 16, M['stal'])
    add_cyl('Pivot_Os_Gora', 5620, -9570, 2190, 2200, 16, M['stal'])

    # KB-4 Słupek piekarnika (5880..6480 = 600 mm)
    add_box('KB4_Szufl1', 5882, -9596, 102, 6478, -8995, 492, M['kaszmir'], 0.002)
    add_box('KB4_Szufl2', 5882, -9596, 498, 6478, -8995, 892, M['kaszmir'], 0.002)
    add_box('KB4_Piekarnik', 5885, -9598, 910, 6475, -8995, 1502, M['szklo_cz'], 0.004)
    add_box('KB4_PiekUchw', 5960, -9622, 1445, 6400, -9600, 1465, M['stal'], 0.002)
    add_box('KB4_Klapa', 5882, -9596, 1508, 6478, -8995, 2198, M['kaszmir'], 0.002)
    add_box('KB4_Nad', 5882, -9596, 2204, 6478, -8995, 2780, M['kaszmir'], 0.002)

    # ZS-0 Panel dębowy pod schodami (6480..6720) z tabletem HA1 i włącznikiem KL25 (86 cm od osi pivotu!)
    add_box('ZS0_Panel', 6480, -9596, 100, 6720, -8995, 2230, M['dab'], 0.002)
    add_box('HA1_Tablet', 6515, -9612, 1380, 6685, -9596, 1500, M['szklo_cz'], 0.002)
    add_box('KL25_Przycisk', 6558, -9606, 1060, 6642, -9596, 1144, M['czarny'], 0.001)

    # Światła architektoniczne (realistyczne — bez ukrytych „oszukanych” reflektorów, tylko oprawy + światło dzienne z kuchni/garażu)
    add_area('L_Sp1', (4945, -7820, 2750), (4945, -7820, 0), 220, 1050, 95, (1.0, 0.96, 0.90))
    add_area('L_Sp2a', (6035, -7920, 1545), (5950, -7920, 910), 120, 1700, 38, (1.0, 0.90, 0.74))
    add_area('L_Sp2b', (4130, -7920, 1400), (3960, -7920, 1020), 90, 520, 12, (1.0, 0.90, 0.74))
    add_area('L_Kuchnia', (5200, -11200, 2750), (5200, -9500, 1100), 1800, 1200, 260, (1.0, 0.97, 0.92))
    add_area('L_Garaz_O11', (5140, -6100, 1900), (5140, -7800, 1000), 900, 900, 70, (0.86, 0.91, 1.0))


def render_cam(name, loc_mm, target_mm, lens=26.0):
    sc = bpy.context.scene
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens
    cam_data.sensor_width = 36.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.collection.objects.link(cam_obj)
    cam_obj.location = Vector((loc_mm[0] / 1000.0, loc_mm[1] / 1000.0, loc_mm[2] / 1000.0))
    d = Vector((target_mm[0] / 1000.0, target_mm[1] / 1000.0, target_mm[2] / 1000.0)) - cam_obj.location
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.camera = cam_obj
    out = OUT_DIR / f'{name}.png'
    sc.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(f'RENDER OK: {out}', flush=True)


if __name__ == '__main__':
    build_scene()
    # 1. Widok z kuchni na spójne fronty KB + uchylone drzwi pivotowe KB-2 + wgląd w spiżarnię na okno O11
    render_cam('13a_Spizarnia_Wejscie_Pivot', (5450, -12150, 1480), (5200, -9200, 1320), lens=26.0)
    # 2. Wnętrze spiżarni — strona wschodnia PE (AGD, chłodziarka, 3 szuflady, segregacja) + w 100% wolne okno O11! (kamera przed skrzydłem drzwi!)
    render_cam('13b_Spizarnia_Wschod_AGD_Okno', (4280, -8580, 1420), (5780, -7620, 1140), lens=20.0)
    # 3. Wnętrze spiżarni — strona zachodnia PW (3×60 cm: szuflady, mikrofalówka w wnęce PW-2, skrzynki na warzywa!)
    render_cam('13c_Spizarnia_Zachod_Mikrofalowka_Regal', (5520, -8680, 1420), (3980, -7680, 1220), lens=21.0)
