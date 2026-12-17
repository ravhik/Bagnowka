# -*- coding: utf-8 -*-
"""Eksport bazy architektonicznej (ściany, stolarka, posadzki P1–P5, listwy, sufit, P4 F) do _robocze/baza_pt02.json dla Blender PT02.
UWAGA: Meble PT02 (1.01–1.08, 1.12, 1.14, 1.15), ulepszone meble 1.09 (sofa, fotel, owalny stolik, rośliny),
podtynkowy osprzęt Simon 55 Line, zlicowane/otwieralne rozdzielnice, szafka CO02 z rurami PEX,
otwierane garderoby z ubraniami, realne oprawy AQForm i falujące zasłony Wave powstają natywnie w blender_pt2.py (bmesh + Subsurf)!"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import ifcopenshell
import ifcopenshell.geom as ig
import numpy as np
from shapely.geometry import box

from bagnowka.ksztalt import pudlo, wyciag
from model_pt2 import Y, B, m, O, SRC_DIR, ROB_DIR, rooms, save_json

IFC_PATH = SRC_DIR / 'IFC/Bagnowka_PT02.ifc'


def export_base_scene():
    out = []

    def add(key, mat, name, v, f):
        if len(v) and len(f):
            out.append([key, mat, name, np.round(np.asarray(v) / 1000.0, 5).tolist(), [list(map(int, t)) for t in f]])

    def add_cz(key, cz):
        add(key, cz.mat, cz.nazwa, cz.V, cz.F)

    # 1. Ściany, słupy, podciągi, płyty, schody z Bagnowka_PT02.ifc (parter z <= 3.05 m)
    f_ifc = ifcopenshell.open(str(IFC_PATH))
    cfg = ig.settings()
    cfg.set(cfg.USE_WORLD_COORDS, True)
    for cls in ('IfcWall', 'IfcWallStandardCase', 'IfcColumn', 'IfcBeam', 'IfcStair', 'IfcStairFlight', 'IfcRailing'):
        for el in f_ifc.by_type(cls):
            try:
                sh = ig.create_shape(cfg, el)
            except Exception:
                continue
            v = np.asarray(sh.geometry.verts).reshape(-1, 3) * 1000.0
            fa = np.asarray(sh.geometry.faces).reshape(-1, 3)
            if len(v) == 0:
                continue
            if v[:, 2].min() > 2950 or v[:, 2].max() < -50:
                continue
            mat_name = 'tynk'
            if cls == 'IfcRailing':
                mat_name = 'chrom_cz'
            elif cls in ('IfcStair', 'IfcStairFlight'):
                mat_name = 'dab'
            elif el.Name and 'SW20' in el.Name:
                mat_name = 'tynk'
            add(f'Mur.{el.Tag or cls}', mat_name, el.Name or cls, v, fa)

    # 2. Stolarka okienna i drzwiowa parteru z Budynek.ramy()
    for k, a in {**B.d['otwory'], **m.ar['otwory']}.items():
        if a.get('kond', 0) != 0:
            continue
        if 'podzial' in a or 'skrzydlo' in a:
            try:
                for cz in B.ramy(k):
                    mat_c = 'szklo_mleczne' if (k == 'O3-1.05' and cz.mat in ('szyba', 'szklo')) else (
                        'dab' if cz.mat == 'WOODEC' else ('biel' if cz.mat in ('F1', 'BIEL') else cz.mat.lower()))
                    add_cz(f'Stol.{k}', type(cz)(cz.V, cz.F, mat_c, cz.nazwa))
            except Exception:
                pass

    # 3. Posadzki strefowe P1–P5 (z granicą P1/P2 w salonie 1.09 dokładnie na y = -13200!)
    for k, poly in rooms.items():
        if k == '1.09':
            p_gres = poly.intersection(box(9000, -13200, 13600, -12400))
            p_desk = poly.intersection(box(9000, -17400, 13600, -13200))
            if p_gres.area > 10:
                add_cz('Posadzka.1.09_P1', wyciag(p_gres, -20, 0, 'gres', nazwa='P1 przy kominku'))
            if p_desk.area > 10:
                add_cz('Posadzka.1.09_P2', wyciag(p_desk, -20, 0, 'parkiet', nazwa='P2 deska salon'))
        else:
            mat_p = Y['posadzki_pom'][k]['mat']
            add_cz(f'Posadzka.{k}', wyciag(poly, -20, 0, mat_p, nazwa=f'Posadzka {k}'))

    # 4. Sufit monolityczny parteru (+2800..+2980) z wycięciem otworu schodów (5722..9909, -9578..-8559)
    otw_sch = box(5722, -9578, 9909, -8559)
    for k, poly in rooms.items():
        s_poly = poly.difference(otw_sch)
        if s_poly.area > 100:
            add_cz(f'Sufit.{k}', wyciag(s_poly, 2800, 2980, 'tynk_sufit', nazwa=f'Sufit {k}'))

    # 5. Listwy przypodłogowe 80 × 12 mm wzdłuż ścian wewnętrznych (bez garażu/kotłowni i strefy mokrej)
    for k, poly in rooms.items():
        if k in ('1.05', '1.08', '1.14', '1.15'):
            continue
        ring = poly.buffer(-1)
        shell = poly.difference(ring.buffer(-12))
        if shell.area > 10:
            add_cz(f'Listwa.{k}', wyciag(shell, 0, 80, 'biel', nazwa=f'Listwa {k}'))

    # 6. Strefa dzienna P4 F (1.10, 1.11, 1.13 + ściana TV i kominek 1.09)
    # Pomijamy S-SOFA, S-FOTEL, S-STOLIK, S-FIKUS, S-LAMPA, J-KRZ*, K-HOKER* -> zastępujemy w blender_pt2.py modelami Subsurf!
    replace_in_blender = ('S-SOFA', 'S-FOTEL', 'S-STOLIK', 'S-FIKUS', 'S-LAMPA')
    mat_map = {
        'F1': 'biel', 'F2': 'dab', 'F3': 'len', 'F4': 'kaszmir', 'B1': 'kamien', 'COK': 'cokol',
        'STAL': 'stal', 'CHROM_CZ': 'chrom_cz', 'ALU': 'stal', 'CZARNY': 'antracyt', 'CZ_SZKLO': 'ekran',
        'SZKLO': 'szklo', 'LUSTRO': 'lustro', 'BIEL': 'biel', 'OSPRZET': 'osprzet', 'OSP_PIASEK': 'osprzet_dab',
        'SZARY': 'szafa_ral7035', 'GRAFIT': 'grafit', 'CERAM': 'biel', 'CERAM_B': 'glina', 'GUMA': 'guma',
        'T1': 'tkanina_jasna', 'T2': 'tkanina', 'T3': 'akcent_sal', 'DAB_LITY': 'dab', 'WOODEC': 'dab',
        'LED': 'swiatlo', 'EKRAN': 'ekran', 'OGIEN': 'ogien', 'LISC': 'mech', 'ZIEMIA': 'dab_ciemny',
        'KORA': 'dab_ciemny', 'Ś1': 'tynk', 'Ś7': 'kamien', 'Ś8': 'dab', 'Ś9': 'trawertyn',
        'HPL': 'greige', 'HPL_C': 'grafit', 'KLOSZ': 'tkanina_jasna', 'WIKLINA': 'dab',
        'KARTON': 'len', 'OP_ZIEL': 'akcent_gab', 'OP_CZER': 'glina', 'OP_ZOL': 'mosiadz', 'OP_KREM': 'tkanina_jasna',
        'JABLKO': 'glina', 'CYTRYNA': 'mosiadz', 'ZIOLA': 'mech',
    }
    for el in m.elementy:
        if el.id in replace_in_blender:
            continue
        if el.grupa in ('instalacja', 'oswietlenie'):
            continue  # Osprzęt i oprawy budujemy natywnie i dokładnie w blender_pt2.py!
        for cz in el.czesci:
            mc = mat_map.get(cz.mat, cz.mat.lower())
            if mc not in Y['paleta']:
                mc = 'biel'
            add(f'P4.{el.id}', mc, cz.nazwa or el.id, cz.V, cz.F)

    # Kominek narożny v3 w 1.09 (dokładnie z architektura.yaml)
    kom = m.ar['kominek']
    zx0, zy0, zx1, zy1 = kom['zabudowa']
    wx0, wy0, wx1, wy1 = kom['wklad']['rect']
    dx0, dy0, dx1, dy1 = kom['drewno']['rect']
    add_cz('Kominek.baza', pudlo(zx0, zx1, zy0, zy1, 0, 420, 'tynk', r=1, nazwa='ława kominka'))
    add_cz('Kominek.polka', pudlo(zx0, zx1, zy0 - 60, zy1, 1050, 1090, 'kamien', r=2, nazwa='półka kamienna'))
    add_cz('Kominek.gora', pudlo(zx0, zx1, zy0, zy1, 1090, 2800, 'tynk', r=1, nazwa='czopuch'))
    add_cz('Kominek.tyl', pudlo(wx1, zx1, dy1, zy1, 420, 1050, 'tynk', r=1, nazwa='tył kominka'))
    add_cz('Kominek.srodek', pudlo(wx1, dx0, zy0, dy1, 420, 1050, 'tynk', r=1, nazwa='filarek'))
    add_cz('Kominek.bokP', pudlo(dx1, zx1, zy0, dy1, 420, 1050, 'tynk', r=1, nazwa='bok P'))
    add_cz('Kominek.rama', pudlo(wx0, wx1, wy0, wy1, 420, 1050, 'antracyt', r=2, nazwa='wkład narożny v3'))
    add_cz('Kominek.szybaS', pudlo(wx0 + 25, wx1 - 25, wy0 - 4, wy0 + 4, 460, 1010, 'szklo', r=0, nazwa='szyba S'))
    add_cz('Kominek.szybaW', pudlo(wx0 - 4, wx0 + 4, wy0 + 25, wy1 - 25, 460, 1010, 'szklo', r=0, nazwa='szyba W'))
    add_cz('Kominek.ogien', pudlo(wx0 + 140, wx1 - 160, wy0 + 140, wy1 - 140, 470, 680, 'ogien', r=20, nazwa='płomień'))

    out_path = ROB_DIR / 'baza_pt02.json'
    out_path.write_text(json.dumps(out), 'utf8')
    print(f'BAZA SCENY PT02 OK: {len(out)} brył w {out_path.name}')


if __name__ == '__main__':
    export_base_scene()
