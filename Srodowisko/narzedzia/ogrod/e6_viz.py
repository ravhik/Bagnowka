# -*- coding: utf-8 -*-
"""E6 — wizualizacje rev. G (Blender Cycles przez moduł bpy): scena budowana wprost z modelu e6.py — działka, dom wg PB A01/A03/A07/A08, nawierzchnie,
mała architektura, każda roślina na swoim miejscu z planu E6-02 i w rozmiarze wg e6_ros.GROWTH dla roku 0 / 5 / 10 / 20, oprawy wg e6_osw.
Uruchomienie: python e6_viz.py <widok> <rok> [--w 1600] [--s 96]  (środowisko z pakietem bpy).  Widoki: patrz VIEWS."""
import math
import random
import sys

import bpy
import numpy as np
from mathutils import Vector
from shapely.geometry import Point, Polygon, box as sbox
from shapely.ops import unary_union

import e6 as G
import e6_flora as F
import e6_ros as RO
from pathlib import Path

import src
import yaml

MM = 1000.0
ELEW = yaml.safe_load((Path(__file__).resolve().parents[3] / "01_Baza_Domu/budynek.yaml").read_text("utf8"))["elewacja_lamele"]   # pola lameli, glify i lico tynku (P-319, P-320)
Z_LAWN, Z_BED, Z_TERR = -0.09, -0.07, -0.02
OUT = src.OUT / "viz"
# widok: (opis, oko, cel, ogniskowa [mm], pora, rodzaj)
VIEWS = {
    "01": ("Ogród z lotu ptaka", (29.5, -50.0, 27.0), (8.6, -18.6, 0.0), 33, "lot", "plac"),
    "02": ("Z salonu na rabatę południową", (10.80, -16.95, 1.60), (9.3, -31.0, 0.95), 25, "dzien", "plac"),
    "03": ("Z tarasu spod pergoli", (8.15, -14.25, 1.66), (0.9, -26.0, 0.75), 20, "dzien", "plac"),
    "04": ("Z jacuzzi", (0.15, -16.35, 1.16), (-2.2, -27.5, 0.85), 23, "dzien", "plac"),
    "05": ("Brzozowy zakątek z placem zabaw", (6.9, -21.6, 1.62), (-0.9, -28.6, 1.75), 24, "dzien", "plac"),
    "06": ("Brzozowy zakątek z paleniskiem", (6.6, -21.9, 1.62), (-0.7, -28.4, 1.55), 25, "zlota", "palenisko"),
    "07": ("Warzywnik ze szklarnią, borówkami i truskawkami", (12.4, -21.4, 2.75), (18.6, -28.6, 0.35), 21, "dzien", "plac"),
    "08": ("Front domu od strony furtki", (10.675, 6.25, 1.66), (10.80, -3.0, 1.30), 17, "ranek", "plac"),
    "09": ("Rabata południowa zimą", (6.1, -22.4, 1.62), (9.0, -31.2, 0.85), 26, "zima", "plac"),
    "11": ("Front z lotu ptaka", (24.5, 24.0, 15.5), (9.3, 0.3, 0.0), 30, "lotf", "plac"),
    # front z czterech stałych punktów
    "21": ("Front: od furtki", (10.675, 6.25, 1.66), (14.6, -3.3, 1.75), 17, "ranek", "plac"),
    "22": ("Front: z ulicy", (17.14, 14.20, 1.25), (16.4, 0.0, 2.85), 27, "ranek", "plac"),
    "23": ("Front: z okna pokoju 1.04", (15.15, -4.60, 1.50), (15.15, 5.0, 1.55), 33, "ranek", "plac"),
    "24": ("Front: z dojścia, przy wyjściu z domu", (10.675, -1.60, 1.66), (16.6, 4.0, 2.1), 19, "ranek", "plac"),
    "12": ("Plan z góry wieczorem (scena Przyjęcie)", (8.56, -12.53, 60.0), (8.56, -12.52, 0.0), 0, "wieczor", "plac"),
    "10": ("Ogród wieczorem (scena Kolacja)", (8.15, -14.25, 1.66), (0.9, -26.0, 0.85), 20, "wieczor", "plac"),
    "13": ("Wieczorem z gaju na dom (scena Kolacja)", (5.2, -27.6, 1.62), (6.4, -14.0, 1.75), 22, "wieczor", "plac"),
}


FRONT_V = ("21", "22", "23", "24")
AIR = ("01", "11", "12")                      # widoki z góry


def arg(k, d):
    return type(d)(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d


# ---------------------------------------------------------------- materiały
def mat(name, rgb=(200, 200, 200), rough=.6, metal=0.0, spec=.35, attr=False, vary=True, trans=0.0, sub=0.0, noise=None, bump=None, emit=None, es=0.0, alpha=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    if emit is not None:
        e = nt.nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value = (*F.srgb(emit), 1)
        e.inputs[1].default_value = es
        nt.links.new(e.outputs[0], out.inputs[0])
        return m
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    col = None
    if attr:
        a = nt.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        oi = nt.nodes.new("ShaderNodeObjectInfo")
        hs = nt.nodes.new("ShaderNodeHueSaturation")
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs[3].default_value, mr.inputs[4].default_value = (.82, 1.18) if vary else (1.0, 1.0)
        nt.links.new(oi.outputs["Random"], mr.inputs[0])
        nt.links.new(mr.outputs[0], hs.inputs["Value"])
        nt.links.new(a.outputs[0], hs.inputs["Color"])
        col = hs.outputs[0]
    elif noise:
        tc = nt.nodes.new("ShaderNodeNewGeometry")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = noise[0]
        n.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Position"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .32, .68
        r.color_ramp.elements[0].color = (*F.srgb(noise[1]), 1)
        r.color_ramp.elements[1].color = (*F.srgb(noise[2]), 1)
        nt.links.new(n.outputs[0], r.inputs[0])
        col = r.outputs[0]
        if bump:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            bp.inputs["Distance"].default_value = .02
            nt.links.new(n.outputs[0], bp.inputs["Height"])
            nt.links.new(bp.outputs[0], b.inputs["Normal"])
    if col is not None:
        nt.links.new(col, b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*F.srgb(rgb), 1)
    last = b.outputs[0]
    if trans:
        t = nt.nodes.new("ShaderNodeBsdfTranslucent")
        if col is not None:
            nt.links.new(col, t.inputs[0])
        else:
            t.inputs[0].default_value = (*F.srgb(rgb), 1)
        mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = trans
        nt.links.new(last, mx.inputs[1])
        nt.links.new(t.outputs[0], mx.inputs[2])
        last = mx.outputs[0]
    nt.links.new(last, out.inputs[0])
    return m


def tiles(name, dx, dy, rgb, joint, off=.5, j=.004, ox=0.0, oy=0.0, rough=.55, var=.06, vert=False):
    """Płyty: raster dx × dy [m] w układzie działki, fuga j, lekka zmienność odcienia płyt."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-ox, -oy, 0)
    t = nt.nodes.new("ShaderNodeTexBrick")
    t.offset, t.squash = off, 1.0
    t.inputs["Scale"].default_value = 1.0
    t.inputs["Brick Width"].default_value, t.inputs["Row Height"].default_value, t.inputs["Mortar Size"].default_value = dx, dy, j
    t.inputs["Mortar Smooth"].default_value = .1
    c = F.srgb(rgb)
    t.inputs["Color1"].default_value, t.inputs["Color2"].default_value = (*(c * (1 - var)), 1), (*(np.clip(c * (1 + var), 0, 1)), 1)
    t.inputs["Mortar"].default_value = (*F.srgb(joint), 1)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 38
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
    mx.inputs[0].default_value = .25
    if vert:
        sx, ad, cb = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(g.outputs["Position"], sx.inputs[0])
        nt.links.new(sx.outputs[0], ad.inputs[0])
        nt.links.new(sx.outputs[1], ad.inputs[1])
        nt.links.new(ad.outputs[0], cb.inputs[0])
        nt.links.new(sx.outputs[2], cb.inputs[1])
        nt.links.new(cb.outputs[0], mp.inputs[0])
    else:
        nt.links.new(g.outputs["Position"], mp.inputs[0])
    nt.links.new(mp.outputs[0], t.inputs[0])
    nt.links.new(g.outputs["Position"], n.inputs["Vector"])
    nt.links.new(t.outputs[0], mx.inputs[6])
    nt.links.new(n.outputs[0], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m


def bark_white():
    """Kora 'Doorenbos': biała, poziome ciemne przetchlinki."""
    m = bpy.data.materials.new("kora brzozy")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (9, 9, 46)
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = 1.0
    n.inputs["Detail"].default_value = 4
    r = nt.nodes.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = .30, .40
    e[0].color, e[1].color = (*F.srgb((92, 78, 70)), 1), (*F.srgb((240, 236, 228)), 1)
    nt.links.new(g.outputs["Position"], mp.inputs[0])
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    nt.links.new(n.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .55
    return m


def glass(name, tint=(225, 238, 238), thin=True):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = .02
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs[0].default_value = (*F.srgb(tint), 1)
    fr = nt.nodes.new("ShaderNodeFresnel")
    fr.inputs[0].default_value = 1.5
    mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


class Scene:
    def __init__(self, view, year):
        self.view, self.year = view, year
        self.title, self.eye, self.target, self.lens, self.time, self.kind = VIEWS[view]
        self.season = "zima" if self.time == "zima" else "lato"
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.sc = bpy.context.scene
        self.col = self.sc.collection
        self.M = self.materials()
        self.lib = {}

    # ---- pomocnicze
    def obj(self, name, me, loc=(0, 0, 0), rot=0.0, scale=1.0):
        o = bpy.data.objects.new(name, me)
        o.location = loc
        o.rotation_euler = (0, 0, rot)
        o.scale = (scale,) * 3 if np.isscalar(scale) else scale
        self.col.objects.link(o)
        return o

    def poly(self, g, z, m, h=0.0, name="p", scale=MM):
        """Wielokąt shapely [mm] → płyta na rzędnej z (opcjonalnie wyciągnięta w dół o h)."""
        import bmesh
        for P in (g.geoms if hasattr(g, "geoms") else [g]):
            if P.geom_type != "Polygon" or P.is_empty or P.area < 1e3:
                continue
            bm = bmesh.new()
            edges = []
            for ring in [P.exterior] + list(P.interiors):
                vs = [bm.verts.new((x / scale, y / scale, z)) for x, y in list(ring.coords)[:-1]]
                edges += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
            r = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            for f in bm.faces:
                if f.normal.z < 0:
                    f.normal_flip()
            if h:
                ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
                bmesh.ops.translate(bm, verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, -h))
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(self.M[m] if isinstance(m, str) else m)
            self.obj(name, me)

    def bx(self, x0, y0, z0, x1, y1, z1, m, bevel=0.0, name="b"):
        g = F.Geo()
        g.box((min(x0, x1), min(y0, y1), min(z0, z1)), (max(x0, x1), max(y0, y1), max(z0, z1)), (200, 200, 200), 0)
        o = self.obj(name, g.mesh(name, [self.M[m]]))
        if bevel:
            b = o.modifiers.new("b", "BEVEL")
            b.width, b.segments = bevel, 2
        return o

    def boxes(self, L, m, name="bb"):
        g = F.Geo()
        for a, b in L:
            g.box(a, b, (200, 200, 200), 0)
        return self.obj(name, g.mesh(name, [self.M[m]]))

    def cyl(self, x, y, z0, z1, r, m, r2=None, k=40, name="c"):
        g = F.Geo()
        g.tubes([(x, y, z0)], [(x, y, z1)], r, r if r2 is None else r2, (1, 1, 1), k, 0)
        o = self.obj(name, g.mesh(name, [self.M[m]]))
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    def disc(self, x, y, z, r, m, name="d"):
        self.poly(Point(x, y).buffer(r, 32), z, m, name=name, scale=1.0)

    def quad(self, pts, m, name="q"):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in pts], [], [tuple(range(len(pts)))])
        me.materials.append(self.M[m])
        return self.obj(name, me)

    def materials(self):
        win = self.season == "zima"
        M = {
            "leaf": mat("leaf", attr=True, rough=.5, trans=.38, spec=.25), "needle": mat("needle", attr=True, rough=.6, trans=.12, spec=.2),
            "hedge": mat("hedge", attr=True, vary=False, rough=.6, trans=.15, spec=.2), "far": mat("far", attr=True, rough=.9, spec=.0), "flower": mat("flower", attr=True, rough=.7, trans=.35, spec=.1), "stem": mat("stem", attr=True, rough=.8), "grass": mat("grass", attr=True, rough=.6, trans=.35, spec=.2),
            "bark_w": bark_white(), "bark_g": mat("bark_g", noise=(16, (112, 104, 96), (150, 142, 132)), rough=.85, bump=.4), "bark_a": mat("bark_a", noise=(22, (96, 86, 80), (136, 124, 114)), rough=.8, bump=.3),
            "white": mat("white", noise=(55, (228, 226, 220), (240, 239, 235)), rough=.85, bump=.08), "brickg": tiles("brickg", .30, .12, (120, 122, 124), (92, 92, 92), off=0, j=.006, vert=True),
            "roof": mat("roof", (72, 78, 84), rough=.42, metal=.55), "dark": mat("dark", (40, 42, 45), rough=.45, metal=.4), "anth": mat("anth", (62, 68, 74), rough=.45, metal=.45),
            "wood": mat("wood", noise=(7, (158, 120, 82), (190, 152, 110)), rough=.55), "wood2": mat("wood2", noise=(9, (126, 88, 56), (164, 120, 80)), rough=.6), "deck": mat("deck", noise=(9, (160, 124, 88), (190, 154, 114)), rough=.6),
            "corten": mat("corten", noise=(5, (112, 60, 34), (156, 88, 48)), rough=.85, bump=.2), "soil": mat("soil", noise=(26, (46, 35, 27), (72, 56, 42)), rough=.95, bump=.8),
            "mulch": mat("mulch", noise=(42, (46, 34, 26), (92, 70, 52)), rough=.95, bump=1.0), "grys": mat("grys", noise=(60, (96, 96, 94), (168, 166, 160)), rough=.9, bump=1.0), "gravel": mat("gravel", noise=(48, (138, 132, 120), (206, 200, 186)), rough=.9, bump=1.0),
            "bark": mat("bark", noise=(24, (112, 84, 60), (172, 138, 104)), rough=.95, bump=1.0), "lawn": mat("lawn", noise=(3, (58, 78, 34), (80, 104, 44)), rough=.95, bump=.3),
            "field": mat("field", noise=(.9, (84, 104, 50), (122, 130, 74)), rough=.95, bump=.8), "road": mat("road", noise=(30, (112, 112, 112), (134, 134, 132)), rough=.9, bump=.4), "conc": mat("conc", noise=(18, (150, 150, 148), (176, 176, 172)), rough=.85, bump=.2),
            "terr": tiles("terr", 1.2, .6, (206, 200, 188), (150, 146, 138), off=0, rough=.45), "path": tiles("path", 1.2, .6, (188, 188, 184), (128, 128, 124), off=.5, ox=.375), "walk": tiles("walk", .6, .4, (186, 186, 182), (130, 130, 126), off=.5),
            "drive": tiles("drive", .6, .3, (92, 94, 98), (62, 62, 64), off=.5, rough=.7), "milk": mat("milk", (214, 222, 222), rough=.45), "glass": glass("glass"), "gglass": glass("gglass", (236, 246, 244)), "gdark": mat("gdark", (26, 32, 38), rough=.04, spec=.9),
            "fabric": mat("fabric", noise=(90, (164, 160, 150), (186, 182, 172)), rough=.95), "tub": mat("tub", (206, 202, 194), rough=.6), "water": mat("water", (66, 158, 176), rough=.04, spec=.8), "steel": mat("steel", (176, 178, 182), rough=.3, metal=.8),
            "sand": mat("sand", noise=(60, (206, 184, 138), (230, 212, 168)), rough=.95, bump=.5), "slide": mat("slide", (104, 118, 112), rough=.35), "pot": mat("pot", noise=(30, (86, 88, 92), (104, 106, 110)), rough=.8), "sedum": mat("sedum", noise=(30, (110, 132, 72), (150, 140, 92)), rough=.95, bump=1.0),
            "rope": mat("rope", (196, 184, 160), rough=.9), "snow": mat("snow", noise=(5, (226, 232, 242), (244, 247, 252)), rough=.75, bump=.3), "lamp": mat("lamp", emit=(255, 206, 140), es=16.0), "ledl": mat("ledl", emit=(255, 204, 136), es=9.0),
            "fire": mat("fire", emit=(255, 120, 30), es=22.0), "room": mat("room", emit=(255, 206, 146), es=.75), "curtain": mat("curtain", (222, 216, 204), rough=.95), "dinner": mat("dinner", (238, 236, 230), rough=.3),
        }
        if win:
            M["field"] = M["lawn"] = M["snow"]
        return M

    # ---------------------------------------------------------------- dom (PB A01, A03, A07, A08)
    def house(self, hide_salon=False):
        pts = [(x / MM, y / MM) for x, y in G.BLD_PTS]
        ops = []                                               # otwory w ścianach: (x0, y0, x1, y1, z0, z1, rodzaj)
        for oid, a, b, kind in G.OPENINGS:
            z0, z1 = 0.0, 2.30
            if "garażu" in kind and "okno" in kind:
                z0, z1 = 1.45, 2.28
            elif "FIX" in kind:
                z0, z1 = .90, 2.28
            ops.append((a[0] / MM, a[1] / MM, b[0] / MM, b[1] / MM, z0, z1, "brama" if "brama" in kind else ("drzwi" if "wejściowe" in kind else "okno")))
        ops = [(*o[:2], ELEW["pola"]["wejscie_wsch"]["zakres"][0] / MM, *o[3:]) if o[6] == "drzwi" else o for o in ops]      # rama drzwi do pola lameli
        sl = G.SIDELIGHT
        ops.append((sl[0][0] / MM, sl[0][1] / MM, sl[1][0] / MM, sl[1][1] / MM, 0, 2.28, "okno"))
        t = .30
        W, WD, GL, MG = [], [], [], []
        n = len(pts)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            hor = abs(a[1] - b[1]) < 1e-6
            s0, s1 = sorted((a[0], b[0]) if hor else (a[1], b[1]))
            c = a[1] if hor else a[0]
            mid = (s0 + s1) / 2
            q = Point((mid, c + .05) if hor else (c + .05, mid))
            inn = 1 if Polygon(pts).contains(q) else -1            # kierunek do wnętrza
            on = []
            for o in ops:
                oh = abs(o[1] - o[3]) < 1e-6
                if oh == hor and abs((o[1] if hor else o[0]) - c) < .02:
                    u0, u1 = sorted((o[0], o[2]) if hor else (o[1], o[3]))
                    if u0 >= s0 - .03 and u1 <= s1 + .03:
                        on.append((max(u0, s0), min(u1, s1), o[4], o[5], o[6]))
            on.sort()

            def put(u0, u1, z0, z1, d0, d1, L):
                if L is W:                                    # końce ścian cofnięte o 2 mm: bez pokrywających się lic w narożach
                    u0, u1 = u0 + (.002 if abs(u0 - s0) < 1e-6 else 0), u1 - (.002 if abs(u1 - s1) < 1e-6 else 0)
                y0, y1 = sorted((c + inn * d0, c + inn * d1))
                L.append(((u0, y0, z0), (u1, y1, z1)) if hor else ((y0, u0, z0), (y1, u1, z1)))
            cur = s0
            for u0, u1, z0, z1, kind in on:
                if .02 < u0 - cur < .1:                     # słupek ramy drzwi wejściowych
                    put(cur, u0, -.5, 0, 0, t, W), put(cur, u0, 0, 2.30, .22, .29, WD), put(cur, u0, 2.30, 3.53, 0, t, W)
                elif u0 > cur:
                    put(cur, u0, -.5, 3.53, 0, t, W)
                if z0 > 0:
                    put(u0, u1, -.5, z0, 0, t, W)
                put(u0, u1, z1, 3.53, 0, t, W)
                if z0 == 0:
                    put(u0, u1, -.5, 0, 0, t, W)
                if kind == "brama":
                    for k in range(4):
                        put(u0, u1, .575 * k + .006, .575 * (k + 1) - .006, .22, .26, WD)
                elif kind == "drzwi":
                    put(u0, u1, 0, z1, .22, .28, WD)
                else:
                    f = .06
                    put(u0, u0 + f, z0, z1, .22, .29, WD), put(u1 - f, u1, z0, z1, .22, .29, WD)
                    put(u0, u1, z0, z0 + f, .22, .29, WD), put(u0, u1, z1 - f, z1, .22, .29, WD)
                    if u1 - u0 > 2.2:
                        m_ = u0 + (u1 - u0) * .5
                        put(m_ - f, m_ + f, z0, z1, .22, .29, WD)
                    put(u0 + f, u1 - f, z0 + f, z1 - f, .25, .26, GL)
                    if not hor and abs(u0 + 9.169) < .02 or hor and abs(u0 - 12.66) < .02:
                        put(u0 + f, u1 - f, z0 + f, 1.60, .245, .249, MG)     # szkło mleczne do +1,60: łazienka 1.05 i pralnia 1.03 (P-321)
                cur = u1
            if cur < s1:
                put(cur, s1, -.5, 3.53, 0, t, W)
        self.boxes(W, "white", "ściany")
        self.boxes(WD, "wood", "stolarka")
        self.boxes(MG, "milk", "szkło mleczne")
        if self.view not in ("02", "23"):                     # z salonu i z pokoju 1.04 patrzymy przez otwarte drzwi
            self.boxes(GL, "glass", "szyby")
        # wnętrze: podłoga, sufit, ciepłe światło w głębi
        self.poly(G.BLD.buffer(-250, join_style=2), 0.0, "deck")
        self.poly(G.BLD.buffer(-250, join_style=2), 2.75, "white")
        inner = [((9.1, -13.5, 0), (17.9, -13.4, 2.7)), ((13.2, -17.6, 0), (13.3, -13.4, 2.7)), ((2.4, -9.6, 0), (12.0, -9.5, 2.7)), ((9.0, -13.5, 0), (9.1, -13.0, 2.7))]
        self.boxes(inner, "curtain")
        # wnęka wejściowa: podsufitka i pas nad nią
        self.bx(8.04, -4.44, 2.30, 13.43, -3.33, 3.53, "white")
        # lamele E2 w polach z bazy, membrana, glify; biały tynk w licu grubszego ocieplenia poza polami i otworami
        la, me, ty = [], [], []
        sz, gr = (v / MM for v in ELEW["lamela"])
        sg, gg = (v / MM for v in ELEW["lamela_glifu"])

        def kl(L, os_x, u0, u1, v0, v1, z0, z1):
            (u0, u1), (v0, v1) = sorted((u0, u1)), sorted((v0, v1))
            L.append(((u0, v0, z0), (u1, v1, z1)) if os_x else ((v0, u0, z0), (v1, u1, z1)))
        pola = {k: (q["os"] == "x", *(v / MM for v in q["zakres"]), q["baza"] / MM, q["na_zewn"], q.get("glify", {})) for k, q in ELEW["pola"].items() if k != "szczyt"}
        for ox, a, b, y, s, gl in pola.values():
            k = round((b - a - sz) / .085)
            for i in range(k + 1):
                u = a + (b - a - sz) * i / k
                kl(la, ox, u, u + sz, y + s * .004, y + s * gr, 0, 2.30)
            kl(me, ox, a, b, y, y + s * .004, 0, 2.30)
            for kon in gl:                                       # ościeże: cieńsze lamele od ramy okna do lica pola
                u, w = (a, -1) if kon == "a" else (b, 1)
                d = .22 - .004
                m_ = round((d - sg) / .082) + 1
                for i in range(m_):
                    v = y - s * (.22 - .002 - (d - sg) * i / (m_ - 1))
                    kl(la, ox, u + w * .003, u + w * (.003 + gg), v, v + s * sg, .004, 2.296)
                kl(me, ox, u, u + w * .003, y - s * .218, y, .004, 2.296)
        g_ = {k: v / MM for k, v in ELEW["tynk_grubszy"].items()}
        for ox, a, b, y, s, y1 in ((False, -12.619, -4.789, 18.10, 1, g_["E"]), (True, 10.125, 16.14, -17.78, -1, g_["S"]), (True, 3.36, 8.80, -13.66, -1, g_["K"])):
            dz = [(q[1], q[2]) for q in pola.values() if q[0] == ox and abs(q[3] - y) < .02]
            dz += [tuple(sorted((o[0], o[2]) if ox else (o[1], o[3]))) for o in ops if abs((o[1] if ox else o[0]) - y) < .02 and abs((o[3] if ox else o[2]) - y) < .02]
            cur = a
            for u0, u1 in sorted(dz):
                if u0 - cur > .02:
                    kl(ty, ox, cur, u0, y - s * .01, y1, -.5, 2.30)
                cur = max(cur, u1)
            if b - cur > .02:
                kl(ty, ox, cur, b, y - s * .01, y1, -.5, 2.30)
            kl(ty, ox, a, b, y - s * .01, y1, 2.30, 3.53)
        self.boxes(la, "wood", "lamele")
        self.boxes(me, "dark", "membrana")
        self.boxes(ty, "white", "tynk")
        # attyki: czapa z blachy
        cap = unary_union([G.BLD, G.NICHE])
        self.poly(cap.buffer(25, join_style=2).difference(cap.buffer(-330, join_style=2)), 3.565, "roof", .035)
        self.poly(cap.buffer(-300, join_style=2), 3.36, "roof")
        # piętro: dach główny i skrzydło płd.
        rx0, rx1, ry0, ry1, rr = 2.28, 17.92, -13.46, -3.42, -8.44
        ze, zr = 4.28, 7.18
        self.boxes([((rx0 + .05, ry0, 3.3), (rx1 - .05, ry0 + .1, ze)), ((rx0 + .05, ry1 - .1, 3.3), (rx1 - .05, ry1, ze))], "roof")
        for x in (rx0, rx1 - .12):                              # szczyty
            self.quad([(x, ry0, 3.3), (x, ry1, 3.3), (x, ry1, ze), (x, rr, zr), (x, ry0, ze)], "white")
            self.quad([(x + .12, ry0, 3.3), (x + .12, ry1, 3.3), (x + .12, ry1, ze), (x + .12, rr, zr), (x + .12, ry0, ze)], "white")
        for yy in (ry0, ry1):
            s = 1 if yy > rr else -1
            self.quad([(rx0 - .03, yy + s * .05, ze - .03), (rx1 + .03, yy + s * .05, ze - .03), (rx1 + .03, rr, zr + .02), (rx0 - .03, rr, zr + .02)], "roof")
            seam = []
            x = rx0
            g = F.Geo()
            while x < rx1:
                g.tubes([(x, yy + s * .05, ze)], [(x, rr, zr + .05)], .016, .016, (1, 1, 1), 4, 0)
                x += .55
            self.obj("rąbki", g.mesh("rąbki", [self.M["roof"]]))
        # okna w szczytach (po dwa, 1,05 × 2,0)
        for x, s in ((rx0, -1), (rx1, 1)):
            for y0 in (-10.0, -8.0):
                self.bx(x, y0, 3.60, x + s * .03, y0 + 1.15, 5.55, "wood")
                self.bx(x + s * .031, y0 + .08, 3.68, x + s * .036, y0 + 1.07, 5.47, "gdark")
        # okna połaciowe od ulicy
        sn, cs = math.sin(math.radians(30)), math.cos(math.radians(30))
        for xc in (14.9, 11.1, 9.1):
            y0, z0 = ry1 - 1.16, ze + 1.16 * .577
            p = [(xc - .4, y0, z0 + .07), (xc + .4, y0, z0 + .07), (xc + .4, y0 - 1.18 * cs, z0 + 1.18 * sn + .07), (xc - .4, y0 - 1.18 * cs, z0 + 1.18 * sn + .07)]
            self.quad(p, "gdark")
        # skrzydło płd.: kalenica x 13,42 na +6,88, szczyt z lamelami i przeszkleniem w ramie tynku
        wx0, wx1, wy, xr, zw = 8.92, 17.92, -17.63, 13.42, 6.88
        self.boxes([((wx0, wy, 3.3), (wx0 + .1, ry0, ze)), ((wx1 - .1, wy, 3.3), (wx1, ry0, ze))], "roof")
        for x, s in ((wx0, -1), (wx1, 1)):
            yt = rr - .55
            yc = ry0
            self.quad([(x + s * .04, wy - .07, ze - .03), (xr, wy - .07, zw + .02), (xr, yt, zw + .02), (x + s * .04, yc, ze - .03)], "roof")
            g = F.Geo()
            y = wy + .3
            while y < ry0:
                g.tubes([(x, y, ze)], [(xr, y, zw + .05)], .016, .016, (1, 1, 1), 4, 0)
                y += .55
            self.obj("rąbki", g.mesh("rąbki", [self.M["roof"]]))
        yl, (xa, xb) = ELEW["tynk_grubszy"]["szczyt"] / MM, (10.105, 12.86)      # lico tynku; okno O9
        q = ELEW["pola"]["szczyt"]
        fa, fb, yb, zd = q["zakres"][0] / MM, q["zakres"][1] / MM, q["baza"] / MM, q["z"][0] / MM
        zin = lambda x: min(6.123 - .577 * abs(x - xr), q["z"][1] / MM)       # góra okna O9 (trapez) i pola lameli, równolegle do połaci
        outer = [(wx0 + .02, 3.5), (wx1 - .02, 3.5), (wx1 - .02, ze - .06), (xr, zw - .04), (wx0 + .02, ze - .06)]
        inner_ = [(xa, zd), (fb, zd), (fb, zin(fb)), (xr + .127, zin(xr + .127)), (xr - .127, zin(xr - .127)), (xa, zin(xa))]
        fr = Polygon(outer).difference(Polygon(inner_))
        import bmesh
        for P in (fr.geoms if hasattr(fr, "geoms") else [fr]):
            bm = bmesh.new()
            ed = []
            for ring in [P.exterior, *P.interiors]:
                vs = [bm.verts.new((x, yl, z)) for x, z in list(ring.coords)[:-1]]
                ed += [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
            bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=ed)
            ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
            bmesh.ops.translate(bm, verts=[v for v in ex["geom"] if isinstance(v, bmesh.types.BMVert)], vec=(0, .5, 0))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            me = bpy.data.meshes.new("rama")
            bm.to_mesh(me)
            bm.free()
            me.materials.append(self.M["white"])
            self.obj("rama", me)
        pole = [(fa, zd), *inner_[1:5], (fa, zin(fa))]
        self.quad([(x, yb, z) for x, z in pole], "dark")
        g = F.Geo()
        k = round((fb - fa - sz) / .085)
        for i in range(k + 1):
            x = fa + (fb - fa - sz) * i / k
            g.box((x, yb - gr, zd), (x + sz, yb, min(zin(x), zin(x + sz))), (180, 140, 100), 0)
        for i in range(3):                                     # glif przy oknie O9
            g.box((fa - .023, yb + .002 + i * .08, zd), (fa - .003, yb + .052 + i * .08, zin(fa)), (180, 140, 100), 0)
        self.obj("lamele", g.mesh("lamele", [self.M["wood"]]))
        yo = yl + .27
        self.quad([(xa, yo, zd), (xb, yo, zd), (xb, yo, zin(xb)), (xa, yo, zin(xa))], "gdark")
        xm = xa + .637 * (xb - xa)
        self.boxes([((x, yo - .05, zd), (x + .07, yo, zin(x))) for x in (xa, xm - .035, xb - .07)] + [((xa, yo - .049, zd), (xb, yo, zd + .07))], "wood")
        self.quad([(xa, yo - .05, zin(xa) - .08), (xb, yo - .05, zin(xb) - .08), (xb, yo - .05, zin(xb)), (xa, yo - .05, zin(xa))], "wood")
        self.bx(13.0, -12.4, 5.5, 13.8, -11.6, 7.65, "roof")          # komin

    # ---------------------------------------------------------------- teren i nawierzchnie
    def ground(self):
        hard, beds, hedges, lawn = G.surfaces()
        self.lawn, self.beds = lawn, beds
        plot = G.PLOT
        S = 160000
        around = sbox(-S, -S, S, S).difference(plot.buffer(5))
        street = sbox(-S, G.YN + 1500, S, G.YN + 7000)
        self.poly(around.difference(street), -.58, "field", name="pole")
        self.poly(sbox(-S, G.YN + 5, S, G.YN + 1500), -.33, "gravel")
        self.poly(street, -.36, "road")
        self.poly(plot.difference(unary_union([lawn, beds, G.BLD] + list(hard.values()))), -.10, "gravel")
        self.poly(lawn, Z_LAWN, "lawn")
        grys = unary_union([G.DRY, G.KBED])
        # rev. H: każda rabata osobno — na jednym wspólnym wielokącie triangulacja gubiła rabatę borówek
        cut = unary_union([grys] + G.RAISED + [G.STRAW]).buffer(5, join_style=2)
        for nm, bed in G.BEDS.items():
            self.poly(bed.intersection(beds).difference(cut).buffer(-5, join_style=2).buffer(5, join_style=2), Z_BED, "mulch")
        self.poly(grys.difference(G.BLD), Z_BED + .004, "grys")
        self.poly(unary_union([G.DRIVE, G.PASS, G.YARD]).intersection(plot), -.06, "drive", .1)
        self.poly(unary_union([G.FPATH, G.LAND, G.BENCH_PAD]).intersection(plot).difference(G.BLD), -.045, "path", .1)
        self.poly(G.WPATH, -.03, "walk", .1)
        self.poly(G.TERR, Z_TERR, "terr", .08)
        self.poly(G.opaska(), -.095, "gravel")
        self.poly(unary_union([G.VEG, G.TECH, G.VEG2]).difference(unary_union([G.FRUIT])), -.085, "gravel")
        self.poly(G.PLAY, -.075, "gravel" if self.kind == "palenisko" else "bark")
        # obrzeża stalowe rabat
        g = F.Geo()
        ring = unary_union([beds.difference(unary_union(G.RAISED + [G.STRAW])), G.PLAY]).intersection(plot.buffer(-160))
        lines = beds.difference(unary_union(G.RAISED + [G.STRAW])).boundary.union(G.PLAY.boundary)
        for ls in (lines.geoms if hasattr(lines, "geoms") else [lines]):
            c = np.array(ls.coords) / MM
            for a, b in zip(c[:-1], c[1:]):
                if plot.buffer(-250).contains(Point((a[0] + b[0]) * 500, (a[1] + b[1]) * 500)):
                    g.tubes([(a[0], a[1], -.075)], [(b[0], b[1], -.075)], .012, .012, (1, 1, 1), 4, 0)
        self.obj("obrzeża", g.mesh("obrzeża", [self.M["dark"]]))

    def turf(self):
        """Trawnik: kafle źdźbeł; w kadrach z lotu ptaka rzadsze, w zimie tylko pojedyncze źdźbła przez śnieg."""
        if self.season == "zima":
            T = [F.turf(f"tz{k}", [self.M["grass"]], 50 + k, .5, 70, .07, (120, 110, 70), (170, 156, 110)) for k in range(3)]
        else:
            n = 900 if self.view in AIR else 1700
            T = [F.turf(f"t{k}", [self.M["grass"]], k, .5, n, .058 if self.view not in AIR else .07) for k in range(5)]
        x0, y0, x1, y1 = [v / MM for v in self.lawn.bounds]
        inn = self.lawn.buffer(-20)
        rnd = random.Random(5)
        ex, ey = self.eye[:2]
        s = .25
        small = [F.turf(f"ts{k}", [self.M["grass"]], 20 + k, .25, 60 if self.season == "zima" else (230 if self.view in AIR else 430), .058, *(((120, 110, 70), (170, 156, 110)) if self.season == "zima" else ())) for k in range(4)]
        from shapely.prepared import prep
        pr = prep(inn)
        for i in range(int((x1 - x0) / .5) + 1):
            for j in range(int((y1 - y0) / .5) + 1):
                x, y = x0 + .25 + i * .5, y0 + .25 + j * .5
                if not self.visible(x, y, 1.0):
                    continue
                q = sbox((x - .25) * MM, (y - .25) * MM, (x + .25) * MM, (y + .25) * MM)
                if pr.contains(q):
                    self.obj("t", rnd.choice(T), (x, y, Z_LAWN), rnd.choice([0, 1, 2, 3]) * math.pi / 2)
                elif pr.intersects(q):
                    for dx in (-.125, .125):
                        for dy in (-.125, .125):
                            if pr.contains(sbox((x + dx - .11) * MM, (y + dy - .11) * MM, (x + dx + .11) * MM, (y + dy + .11) * MM)):
                                self.obj("t", rnd.choice(small), (x + dx, y + dy, Z_LAWN), rnd.choice([0, 1, 2, 3]) * math.pi / 2)

    def visible(self, x, y, pad=2.0):
        """Czy punkt terenu jest w polu widzenia kamery (z zapasem)."""
        if self.view == "12":
            return True
        d = np.array([x - self.eye[0], y - self.eye[1]])
        f = np.array([self.target[0] - self.eye[0], self.target[1] - self.eye[1]])
        f /= np.linalg.norm(f)
        a, b = d @ f, d[0] * f[1] - d[1] * f[0]
        half = 18.0 / self.lens * 1.12
        return a > -pad and abs(b) < half * max(a, 0) + pad + (1.5 if self.view not in AIR else 6)

    # ---------------------------------------------------------------- rośliny z planu
    def plant_mesh(self, code, year, k, bed=None):
        key = (code, year, k)
        if key in self.lib:
            return self.lib[key]
        M, se = self.M, self.season
        h, w = RO.size(code, year)
        sd = 100 + k * 17 + sum(map(ord, code))
        lv = [M["leaf"], M["stem"], M["flower"], M["stem"]]
        nd = [M["needle"], M["stem"], M["snow"], M["stem"]]
        gr = [M["grass"], M["stem"], M["flower"], M["stem"]]
        tr = lambda b: [M["leaf"], M[b], M["flower"], M["stem"]]
        n = f"{code}_{year}_{k}"
        f = {"D1": lambda: F.birch(n, tr("bark_w"), sd, h, w, se), "D3": lambda: F.hornbeam(n, tr("bark_g"), sd, h, w, se), "D4": lambda: F.obelisk(n, tr("bark_a"), sd, h, w, se), 
             "K3": lambda: F.pine(n, nd, sd, h, w, se), "K4": lambda: F.pine(n, nd, sd, h, w, se), "KR1": lambda: F.hydrangea(n, lv, sd, h, w, se, "lime"), "KR2": lambda: F.hydrangea(n, lv, sd, h, w, se, "ball"),
             "KR3": lambda: F.shrub(n, lv, sd, h, w, se, (92, 124, 72), .038, int(5200 * w * h)), "KR4": lambda: F.shrub(n, lv, sd, h, w, se, (92, 124, 72), .038, int(4200 * w), z0=1.0 - .1),
             "T2": lambda: F.miscanthus(n, gr, sd, h, w, se), "T5": lambda: F.deschampsia(n, gr, sd, h, w, se), "T6": lambda: F.sesleria(n, gr, sd, h, w, se), "T7": lambda: F.feather(n, gr, sd, h, w, se),
             "B1": lambda: F.nepeta(n, lv, sd, h, w, se), "B2": lambda: F.salvia(n, lv, sd, h, w, se), "L1": lambda: F.lavender(n, lv, sd, h, w, se), "H1": lambda: F.mixed_herbs(n, lv, sd + k, h, w, se),
             "O1": lambda: F.shrub(n, lv, sd, h, w, se, (96, 130, 78), .05, int(2600 * w * h), fruit=(70, 84, 140), nf=int(150 * w)),
             "O3": lambda: F.strawberry(n, lv, sd, h, w, se)}[code]
        self.lib[key] = f()
        return self.lib[key]

    def plants(self):
        rnd = random.Random(11)
        yr = self.year
        nv = {"D1": 3, "D3": 4, "D4": 1, "T6": 6, "T5": 5, "T7": 5, "B2": 5, "KR2": 5, "KR1": 4, "T2": 5}
        cnt = 0
        for i, (code, p, bed) in enumerate(G.plantings()):
            x, y = p[0] / MM, p[1] / MM
            if code == "Z1":
                continue
            tall = G.PLANTS[code][4] > 4
            if not self.visible(x, y, 5.0 if tall else 1.2) and not (tall and self.view not in AIR and math.dist((x, y), self.eye[:2]) < 25):
                continue
            if self.view in ("02", "03", "04", "05", "06", "09", "10") and y > -5 or (self.view == "08" or self.view in FRONT_V) and y < -6:
                continue
            k = {"B1": 0, "B2": 1, "B3": 2}.get(next((t for c, q, t in G.TREES if q == p), ""), None) if code == "D1" else None
            k = rnd.randrange(nv.get(code, 3)) if k is None else k
            z = {"TRUS": .52, "RISL": Z_BED + .02}.get(bed, Z_BED)
            yy = yr
            if yr == 0 and code in ("T6", "T5", "T7", "B2", "B1", "L1", "H1", "O3"):
                yy = 0.6                                         # zdjęcie „po realizacji”: pierwsze lato, byliny po ok. 3 miesiącach
            if yr == 0 and code in ("KR1", "KR2", "T2"):
                yy = 0.8
            self.obj(code, self.plant_mesh(code, yy, k), (x, y, z), rnd.uniform(0, 6.283), rnd.uniform(.93, 1.07))
            cnt += 1
        # donice
        for j, p in enumerate(G.POTS):
            x, y = p[0] / MM, p[1] / MM
            self.bx(x - .25, y - .25, Z_TERR, x + .25, y + .25, .58, "pot", .012)
            self.bx(x - .22, y - .22, .5, x + .22, y + .22, .56, "grys")
            self.obj("K4", self.plant_mesh("K4", min(yr, 8), j), (x, y, .55), j, .9)
            for dx in (-.15, .15):
                for dy in (-.15, .15):
                    self.obj("L1", self.plant_mesh("L1", max(1, min(yr, 5)), 0), (x + dx, y + dy, .55), rnd.uniform(0, 6), .62)
        return cnt

    def hedge(self):
        yr = self.year
        h, w = RO.size("Z1", yr)
        M = [self.M["hedge"], self.M["stem"], self.M["snow"], self.M["stem"]]
        rnd = random.Random(3)
        if yr < 1.5:
            T = [F.young_spruce(f"z{k}", M, 60 + k, h, w, self.season) for k in range(5)]
            for code, p, bed in G.plantings():
                if code == "Z1":
                    self.obj("Z1", rnd.choice(T), (p[0] / MM, p[1] / MM, Z_BED), rnd.uniform(0, 6.28), rnd.uniform(.92, 1.08))
            return
        L = .5
        T = [F.hedge_seg(f"hs{k}", M, 70 + k, h, w, L * 1.03, self.season) for k in range(5)]
        E = F.hedge_end("he", M, 90, h, w, self.season)
        a, b, c = [np.array(q) / MM for q in G.HEDGES["Ż1"].coords]
        for p, q, ext0, ext1 in ((a, b, 0, w / 2), (b, c, 0, 0)):
            d = (q - p) / np.linalg.norm(q - p)
            q2 = q + d * ext1
            n = max(1, int(round(np.linalg.norm(q2 - p) / L)))
            ang = math.atan2(d[1], d[0])
            for i in range(n):
                m = p + (q2 - p) * (i + .5) / n
                self.obj("hs", rnd.choice(T), (m[0], m[1], Z_BED), ang + (math.pi if rnd.random() < .5 else 0), (np.linalg.norm(q2 - p) / n / L, 1, rnd.uniform(.99, 1.01)))
        da, dc = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b)
        self.obj("he", E, (*a, Z_BED), math.atan2(da[1], da[0]))
        self.obj("he", E, (*c, Z_BED), math.atan2(dc[1], dc[0]))

    # ---------------------------------------------------------------- ogrodzenia
    def fences(self):
        pl = [(x / MM, y / MM) for x, y in G.PLOT_PTS]
        # panel 3D 2,5 m jako wspólna siatka
        g = F.Geo()
        hw = .0025
        A, B = [], []
        for i in range(50):
            A.append((i * .05, 0, 0)); B.append((i * .05, 0, 1.53))
        for z in [.02, .22, .42, .62, .82, 1.02, 1.22, 1.42, 1.51]:
            A.append((0, 0, z)); B.append((2.5, 0, z))
        g.tubes(A, B, hw, hw, (1, 1, 1), 3, 0)
        for z in (.08, .72, 1.36):                             # przetłoczenia
            g.tubes([(0, .02, z)], [(2.5, .02, z)], hw, hw, (1, 1, 1), 3, 0)
        g.box((-.03, -.03, 0), (.03, .03, 1.56), (40, 40, 42), 0)
        pan = g.mesh("panel", [self.M["dark"]])
        for a, b in ((pl[1], pl[2]), (pl[2], pl[3]), (pl[3], pl[0])):
            L = math.dist(a, b)
            n = round(L / 2.5)
            ang = math.atan2(b[1] - a[1], b[0] - a[0])
            for i in range(n):
                t = i / n
                self.obj("panel", pan, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, -.06), ang, (L / n / 2.5, 1, 1))
        band = G.PLOT.difference(G.PLOT.buffer(-120, join_style=2)).difference(sbox(-9e4, G.YN - 300, 9e4, G.YN + 900))
        self.poly(band, -.05, "conc", .6)
        # front: słupki z bloczków, lamele
        from shapely.geometry import LineString
        cuts = unary_union([sbox(G.GATE[0], G.YN - 500, G.GATE[1], G.YN + 500), sbox(G.WICKET[0], G.YN - 500, G.WICKET[1], G.YN + 500)])
        fr = LineString([G.NW, G.NE]).difference(cuts)
        posts, lam = [], []
        y = G.YN / MM
        for s in fr.geoms:
            x0, x1 = sorted((s.coords[0][0] / MM, s.coords[-1][0] / MM))
            n = max(1, round((x1 - x0) / 2.4))
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n
                posts.append(((x - .15, y - .15, -.4), (x + .15, y + .15, 1.38)))
            for i in range(15):
                z = -.26 + i * .108
                lam.append(((x0, y - .02, z), (x1, y + .02, z + .095)))
        for a, b in (G.GATE, G.WICKET):
            for i in range(15):
                z = -.26 + i * .108
                if self.view in ("08", "21") and (a, b) == G.WICKET:
                    continue
                lam.append(((a / MM + .02, y - .02, z), (b / MM - .02, y + .02, z + .095)))
        self.boxes(posts, "brickg")
        self.boxes([((a[0] - .02, a[1] - .02, 1.38), (b[0] + .02, b[1] + .02, 1.42)) for a, b in posts], "dark")
        self.boxes(lam, "dark")
        if self.view in ("08", "21"):                           # furtka otwarta do środka
            x = G.WICKET[1] / MM
            self.boxes([((x - .02, y - 1.0, -.26 + i * .108), (x + .02, y - .03, -.165 + i * .108)) for i in range(15)], "dark")

    # ---------------------------------------------------------------- mała architektura
    def structures(self):
        b = lambda g: [v / MM for v in g.bounds]
        # ZG
        for g, h in ((G.ZG_BINS, 1.45), (G.ZG_WOOD, 2.2), (G.ZG_TOOLS, 2.2)):
            x0, y0, x1, y1 = b(g)
            self.bx(x0, y0, -.06, x1, y1, h - .1, "anth")
            self.bx(x0 - .04, y0 - .04, h - .1, x1 + .06, y1 + .04, h, "dark")
            self.bx(x0, y0, h, x1, y1, h + .05, "sedum")
        x0, y0, x1, y1 = b(G.ZG_WOOD)
        self.cyls([(x1 + .005 - .3, y0 + .12 + i * .165, .1 + j * .165) for i in range(13) for j in range(12)], .075, .31)
        # pergola
        X0, Y0, X1, Y1 = b(G.PERGOLA)
        z0, z1 = G.PERG_H[0] / MM, G.PERG_H[1] / MM
        for p in G.PERG_POSTS:
            x, y = p[0] / MM, p[1] / MM
            self.bx(x - .06, y - .06, Z_TERR, x + .06, y + .06, z0, "anth", .004)
        B = [((X0, Y0, z0), (X1, Y0 + .14, z1)), ((X0, Y1 - .14, z0), (X1, Y1, z1)), ((X0, Y0, z0), (X0 + .14, Y1, z1)), ((X1 - .1, Y0, z0), (X1, Y1, z1))] + [((x - .07, Y0, z0), (x + .07, Y1, z1)) for x in (2.5, 5.7)]
        self.boxes(B, "anth")
        g = F.Geo()
        y = Y0 + .22
        tl = math.radians(38 if self.time != "wieczor" else 10)
        while y < Y1 - .2:
            c, s = .09 * math.cos(tl), .09 * math.sin(tl)
            zc = (z0 + z1) / 2
            V = [(X0 + .14, y - c, zc - s), (X1 - .1, y - c, zc - s), (X1 - .1, y + c, zc + s), (X0 + .14, y + c, zc + s)]
            V += [(a, b_, z + .02) for a, b_, z in V]
            g.add(V, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], F.srgb((150, 150, 150)), 0)
            y += .20
        self.obj("lamele dachu", g.mesh("lamele", [self.M["anth"]]))
        # stół i krzesła
        x0, y0, x1, y1 = b(G.TABLE)
        self.bx(x0, y0, .70, x1, y1, .74, "wood", .006)
        self.boxes([((x, y, Z_TERR), (x + .07, y + .07, .70)) for x in (x0 + .08, x1 - .15) for y in (y0 + .08, y1 - .15)], "dark")
        for k in range(3):
            x = x0 + .125 + k * .65
            for yy, s in ((y1 + .08, 1), (y0 - .52, -1)):
                self.chair(x, yy, s)
        if self.time == "wieczor":
            for k in range(3):
                for yy in (y0 + .2, y1 - .2):
                    self.cyl(x0 + .35 + k * .65, yy, .742, .752, .13, "dinner")
                self.cyl(x0 + .45 + k * .5, (y0 + y1) / 2, .742, .83, .032, "lamp", k=16)
        # kanapa, fotele, stolik
        for q in [G.SOFA] + G.ARMCH:
            x0, y0, x1, y1 = b(q)
            self.bx(x0, y0, .06, x1, y1, .26, "deck", .01)
            self.bx(x0 + .03, y0 + .03, .26, x1 - .03, y1 - .03, .44, "fabric", .04)
            if q is G.SOFA:
                self.bx(x1 - .2, y0 + .03, .44, x1 - .02, y1 - .03, .80, "fabric", .05)
            else:
                s = y1 > -16.6
                self.bx(x0 + .03, (y1 - .18) if s else (y0 + .02), .44, x1 - .03, (y1 - .02) if s else (y0 + .18), .76, "fabric", .05)
        x0, y0, x1, y1 = b(G.COFFEE)
        self.bx(x0, y0, .32, x1, y1, .36, "wood", .005)
        self.boxes([((x, y, Z_TERR), (x + .04, y + .04, .32)) for x in (x0 + .05, x1 - .09) for y in (y0 + .05, y1 - .09)], "dark")
        for q, t in G.BAND_SEATS:
            x0, y0, x1, y1 = b(q)
            self.bx(x0, y0, .34, x1, y1, .42, "fabric", .02)
            self.bx(x0, y1 - .06, .42, x1, y1, .84, "fabric", .02)
            self.boxes([((x, y, Z_TERR), (x + .03, y + .03, .34)) for x in (x0, x1 - .03) for y in (y0, y1 - .03)], "dark")
            self.cyl(t[0] / MM, t[1] / MM, Z_TERR, .46, .02, "dark", k=12)
            self.disc(t[0] / MM, t[1] / MM, .47, .25, "wood")
        # skrzynia, grill
        x0, y0, x1, y1 = b(G.STORE)
        self.bx(x0, y0, Z_TERR, x1, y1, .45, "wood2", .008)
        x0, y0, x1, y1 = b(G.GRILL)
        self.bx(x0, y0, .84, x1, y1, .88, "steel", .005)
        hx0, _, hx1, _ = b(G.GRILL_HOT)
        self.bx(hx0, y0, .05, hx1, y1, .84, "anth", .01)
        self.bx(hx0, y0 + .04, .88, hx1, y1, 1.16, "steel", .06)
        # jacuzzi
        cx, cy = G.TUB_C[0] / MM, G.TUB_C[1] / MM
        me = self.ring(cx, cy, .80, 1.0, Z_TERR, .68, "tub")
        self.disc(cx, cy, .56, .82, "water")
        # plac zabaw albo palenisko
        if self.kind == "plac":
            self.playground()
        else:
            self.firepit()
        # ławka przy wejściu
        x0, y0, x1, y1 = b(G.BENCH)
        self.boxes([((x0, y0 + k * .09, .37), (x1, y0 + k * .09 + .075, .41)) for k in range(5)] + [((x0, y1 - .035, .52 + k * .11), (x1, y1 - .01, .61 + k * .11)) for k in range(3)], "wood")
        self.boxes([((x, y0 + .03, -.05), (x + .05, y0 + .08, .37)) for x in (x0 + .1, x1 - .15)] + [((x, y1 - .06, -.05), (x + .05, y1 - .01, .85)) for x in (x0 + .1, x1 - .15)], "dark")
        # robot, klimatyzator, słupki
        x0, y0, x1, y1 = b(G.ROBOT)
        self.bx(x0 + .1, y0 + .12, -.07, x1 - .05, y1 - .12, .18, "anth", .05)
        for k, g in G.ACZ.items():
            x0, y0, x1, y1 = b(g)
            self.bx(x0, y0, G.ACZ_Z[k][0] / MM, x1, y1, G.ACZ_Z[k][1] / MM, "white", .02)
        for k, v in G.SLUPKI.items():
            x, y = v["xy"][0] / MM, v["xy"][1] / MM
            self.bx(x - .06, y - .06, -.1, x + .06, y + .06, .52, "anth", .006)
        self.veggarden()

    def cyls(self, P, r, L):
        g = F.Geo()
        P = np.array(P)
        rng = np.random.default_rng(1)
        A = P + rng.normal(size=P.shape) * [0, .008, .008]
        for c in ((206, 168, 120), (184, 144, 100)):
            i = rng.uniform(size=len(P)) < .5
            g.tubes(A[i], A[i] + [L, 0, 0], r, r, F.srgb(c), 9, 0)
            for q in A[i]:
                pass
        self.obj("polana", g.mesh("polana", [self.M["wood2"]]))

    def ring(self, cx, cy, r0, r1, z0, z1, m):
        g = F.Geo()
        n, k = 56, 10
        prof = [(r1, z0), (r1 + .03, z0 + .2), (r1 + .03, z1 - .2), (r1 - .02, z1 - .03), ((r0 + r1) / 2, z1), (r0 + .02, z1 - .03), (r0, z1 - .12), (r0, z0 + .05)]
        V = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r, z in prof]
        p = len(prof)
        Q = [(i * p + j, ((i + 1) % n) * p + j, ((i + 1) % n) * p + j + 1, i * p + j + 1) for i in range(n) for j in range(p - 1)]
        g.add(V, Q, F.srgb((200, 200, 196)), 0)
        o = self.obj("jacuzzi", g.mesh("jacuzzi", [self.M[m]]))
        for f in o.data.polygons:
            f.use_smooth = True
        return o

    def chair(self, x, y, s):
        self.bx(x, y, .42, x + .45, y + .44, .46, "fabric", .012)
        yb = y + .41 if s > 0 else y
        self.bx(x, yb, .46, x + .45, yb + .03, .84, "fabric", .01)
        self.boxes([((x + a, y + c, Z_TERR), (x + a + .025, y + c + .025, .42)) for a in (.01, .41) for c in (.01, .40)], "dark")

    def playground(self):
        b = lambda g: [v / MM for v in g.bounds]
        x0, y0, x1, y1 = b(G.EQUIP[0][1])
        P = [((x, y, -.1), (x + .09, y + .09, 2.5)) for x in (x0, x1 - .09) for y in (y0, y1 - .09)]
        P += [((x0, y0, 1.14), (x1, y1, 1.2))]
        for z in (1.45, 1.70, 1.92):                          # ażurowa balustrada
            P += [((x0, y0 + .02, z), (x1, y0 + .06, z + .06)), ((x0 + .02, y0, z), (x0 + .06, y1, z + .06))]
        P += [((x1 - .06, y0 + .1, .08 + k * .2), (x1 - .02, y1 - .1, .25 + k * .2)) for k in range(6)]     # ścianka wspinaczkowa
        self.boxes(P, "wood")
        self.boxes([((x0 + .05, y0 + .05, -.08), (x1 - .05, y1 - .05, .10))], "sand")
        self.boxes([((x0, y0, -.05), (x1, y0 + .04, .16)), ((x0, y1 - .04, -.05), (x1, y1, .16)), ((x0, y0, -.05), (x0 + .04, y1, .16))], "wood2")
        xm = (x0 + x1) / 2
        for s in (-1, 1):
            self.quad([(xm, y0 - .15, 3.05), (xm, y1 + .15, 3.05), (xm + s * .78, y1 + .15, 2.45), (xm + s * .78, y0 - .15, 2.45)], "slide")
        # zjeżdżalnia
        sx0, sy0, sx1, sy1 = b(G.EQUIP[1][1])
        pr = [(y1, 1.2), (y1 + .25, 1.12), (y1 + 1.6, .26), (y1 + 2.0, .22)]
        for (ya, za), (yb, zb) in zip(pr[:-1], pr[1:]):
            self.quad([(sx0, ya, za), (sx1, ya, za), (sx1, yb, zb), (sx0, yb, zb)], "slide")
            for x in (sx0, sx1):
                self.quad([(x, ya, za), (x, yb, zb), (x, yb, zb + .16), (x, ya, za + .16)], "slide")
        # huśtawka: belka od wieży, podpora A, gniazdo Ø 1,0
        sx, (ya, yb), h = G.SWING_X / MM, [v / MM for v in G.SWING_Y], G.SWING_H / MM
        g = F.Geo()
        g.tubes([(sx, ya, h), (sx - .9, ya + .05, -.1), (sx + .9, ya + .05, -.1)], [(sx, yb + .1, h), (sx, ya + .05, h), (sx, ya + .05, h)], .05, .045, (1, 1, 1), 10, 0)
        self.obj("belka", g.mesh("belka", [self.M["wood"]]))
        cy = (ya + yb) / 2
        g = F.Geo()
        a = np.linspace(0, 2 * math.pi, 33)
        R = np.stack([sx + .5 * np.cos(a), cy + .5 * np.sin(a), np.full(33, .40)], 1)
        g.tubes(R[:-1], R[1:], .03, .03, (1, 1, 1), 7, 0)
        for t in np.linspace(-.42, .42, 9):
            q = math.sqrt(max(0, .5 ** 2 - t * t))
            g.tubes([(sx + t, cy - q, .39), (sx - q, cy + t, .39)], [(sx + t, cy + q, .39), (sx + q, cy + t, .39)], .006, .006, (1, 1, 1), 4, 0)
        for t in (45, 135, 225, 315):
            t = math.radians(t)
            g.tubes([(sx + .5 * math.cos(t), cy + .5 * math.sin(t), .4)], [(sx, cy + (.45 if math.sin(t) > 0 else -.45), h)], .008, .008, (1, 1, 1), 5, 0)
        self.obj("gniazdo", g.mesh("gniazdo", [self.M["rope"]]))
        for p in G.LOGS:
            self.cyl(p[0] / MM, p[1] / MM, -.1, .28, .17, "wood2")
            self.disc(p[0] / MM, p[1] / MM, .281, .17, "deck")

    def firepit(self):
        fx, fy = G.FIRE_C[0] / MM, G.FIRE_C[1] / MM
        self.disc(fx, fy, -.07, 2.0, "grys")
        self.ring_simple(fx, fy, .40, .30, .02, .42, "corten")
        self.disc(fx, fy, .30, .36, "dark")
        rng = np.random.default_rng(4)
        g = F.Geo()
        for k in range(7):
            a = k * .9
            g.tubes([(fx + .26 * math.cos(a), fy + .26 * math.sin(a), .33)], [(fx, fy, .52)], .035, .03, F.srgb((80, 60, 44)), 7, 0)
        self.obj("polana", g.mesh("polana", [self.M["wood2"]]))
        n = 70
        a = rng.uniform(0, 6.28, n)
        r = .16 * np.sqrt(rng.uniform(0, 1, n))
        g = F.Geo()
        B = np.stack([fx + r * np.cos(a), fy + r * np.sin(a), np.full(n, .38)], 1)
        g.blades(B, rng.uniform(0, 6.28, n), rng.uniform(.18, .55, n), .07, .12, .3, F.vary(rng, n, (255, 160, 60)), F.vary(rng, n, (255, 110, 30)), 4, 0)
        self.obj("ogień", g.mesh("ogień", [self.M["fire"]]))
        l = bpy.data.lights.new("ogień", "POINT")
        l.energy, l.color, l.shadow_soft_size = 260, (1, .50, .18), .25
        o = bpy.data.objects.new("ogień", l)
        o.location = (fx, fy, .75)
        self.col.objects.link(o)
        for ang, kind in FIRE_SEATS:
            t = math.radians(ang)
            x, y = fx + 1.9 * math.cos(t), fy + 1.9 * math.sin(t)
            g = F.Geo()
            if kind == "ława":
                for k in range(5):
                    g.box((-.22 + k * .09, -.85, .36), (-.145 + k * .09, .85, .41), (180, 140, 100), 0)
                g.box((-.18, -.75, -.08), (.18, -.69, .36), (60, 60, 60), 1)
                g.box((-.18, .69, -.08), (.18, .75, .36), (60, 60, 60), 1)
            else:
                g.box((-.34, -.34, .28), (.34, .34, .42), (180, 180, 170), 2)
                g.box((.24, -.34, .42), (.36, .34, .80), (180, 180, 170), 2)
                for xx in (-.32, .28):
                    for yy in (-.32, .28):
                        g.box((xx, yy, -.08), (xx + .04, yy + .04, .28), (60, 60, 60), 1)
            self.obj(kind, g.mesh(kind, [self.M["wood"], self.M["dark"], self.M["fabric"]]), (x, y, 0), t)

    def ring_simple(self, cx, cy, r1, r0, z0, z1, m):
        g = F.Geo()
        n = 48
        prof = [(r0 + .03, z0), (r1, z1), (r1 - .015, z1), (r0, z0 + .08)]
        V = [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n), z) for i in range(n) for r, z in prof]
        Q = [(i * 4 + j, ((i + 1) % n) * 4 + j, ((i + 1) % n) * 4 + j + 1, i * 4 + j + 1) for i in range(n) for j in range(3)]
        g.add(V, Q, F.srgb((150, 90, 50)), 0)
        self.obj("misa", g.mesh("misa", [self.M[m]]))

    def veggarden(self):
        b = lambda g: [v / MM for v in g.bounds]
        V = [F.veg_plant(f"v{k}", [self.M["leaf"], self.M["stem"], self.M["flower"], self.M["stem"]], k, k % 4) for k in range(8)]
        rnd = random.Random(2)
        for i, r in enumerate(G.RAISED + [G.STRAW]):
            x0, y0, x1, y1 = b(r)
            h = .62 if r is G.STRAW else .70
            self.boxes([((x0, y0, -.1), (x0 + .03, y1, h)), ((x1 - .03, y0, -.1), (x1, y1, h)), ((x0, y0, -.1), (x1, y0 + .03, h)), ((x0, y1 - .03, -.1), (x1, y1, h))], "corten")
            self.bx(x0 + .03, y0 + .03, .1, x1 - .03, y1 - .03, h - .08, "soil")
            if r is G.STRAW or self.season == "zima":
                continue
            rows = [0, 3, 1, 4, 7] if i == 0 else ([1, 0, 5, 4, 3] if i == 1 else [7, 5, 0, 1, 4])
            y, k = y0 + .28, 0
            while y < y1 - .15:
                for x in np.arange(x0 + .22, x1 - .12, .30):
                    self.obj("w", V[rows[k % 5]], (x, y, h - .08), rnd.uniform(0, 6), rnd.uniform(.85, 1.1))
                y += .42
                k += 1
        # szklarnia
        x0, y0, x1, y1 = b(G.GREENH)
        ym, ze, zr = (y0 + y1) / 2, 1.75, 2.45
        self.boxes([((x0, y0, -.1), (x1, y0 + .06, .12)), ((x0, y1 - .06, -.1), (x1, y1, .12)), ((x0, y0, -.1), (x0 + .06, y1, .12)), ((x1 - .06, y0, -.1), (x1, y1, .12))], "conc")
        g = F.Geo()
        A, B = [], []
        for i in range(7):
            x = x0 + (x1 - x0) * i / 6
            for y in (y0, y1):
                A += [(x, y, .1), (x, y, ze)]
                B += [(x, y, ze), (x, ym, zr)]
        for y, z in ((y0, ze), (y1, ze), (ym, zr), (y0, .12), (y1, .12), (y0, .95), (y1, .95)):
            A.append((x0, y, z)); B.append((x1, y, z))
        for x in (x0, x1):
            for k in range(1, 4):
                y = y0 + (y1 - y0) * k / 4
                A.append((x, y, .1)); B.append((x, y, ze + (zr - ze) * (1 - abs(y - ym) / (ym - y0))))
            A += [(x, y0, ze), (x, y0, .95)]
            B += [(x, y1, ze), (x, y1, .95)]
        g.tubes(A, B, .018, .018, (1, 1, 1), 4, 0)
        self.obj("rama", g.mesh("rama", [self.M["dark"]]))
        for q in ([(x0, y0, .12), (x1, y0, .12), (x1, y0, ze), (x0, y0, ze)], [(x0, y1, .12), (x1, y1, .12), (x1, y1, ze), (x0, y1, ze)], [(x0, y0, ze), (x1, y0, ze), (x1, ym, zr), (x0, ym, zr)], [(x0, y1, ze), (x1, y1, ze), (x1, ym, zr), (x0, ym, zr)],
                  [(x0, y0, .12), (x0, y1, .12), (x0, y1, ze), (x0, ym, zr), (x0, y0, ze)], [(x1, y0, .12), (x1, y1, .12), (x1, y1, ze), (x1, ym, zr), (x1, y0, ze)]):
            self.quad(q, "gglass")
        if self.season != "zima":
            tom = [F.veg_plant(f"tom{k}", [self.M["leaf"], self.M["stem"], self.M["flower"], self.M["stem"]], 40 + k, 2) for k in range(3)]
            for yy in (y0 + .4, y1 - .4):
                self.bx(x0 + .3, yy - .25, -.05, x1 - .2, yy + .25, .22, "wood2")
                for x in np.arange(x0 + .55, x1 - .3, .5):
                    self.obj("tom", rnd.choice(tom), (x, yy, .2), rnd.uniform(0, 6), rnd.uniform(.95, 1.15))
        # kompostownik
        x0, y0, x1, y1 = b(G.COMPOST)
        L = []
        for z in (.0, .16, .32, .48, .64, .80):
            L += [((x0, y0, z), (x1, y0 + .025, z + .12)), ((x0, y1 - .025, z), (x1, y1, z + .12)), ((x0, y0, z), (x0 + .025, y1, z + .12)), ((x1 - .025, y0, z), (x1, y1, z + .12)), ((x0, (y0 + y1) / 2, z), (x1, (y0 + y1) / 2 + .025, z + .12))]
        self.boxes(L, "wood2")
        self.bx(x0 + .05, y0 + .05, -.05, x1 - .05, y1 - .05, .6, "soil")
        self.cyl(G.ZD_C[0] / MM, G.ZD_C[1] / MM, -.09, -.06, .30, "dark")

    # ---------------------------------------------------------------- otoczenie, światło, kamera
    def surroundings(self):
        """Tło: pas drzew na horyzoncie w stronach świata, bez udawania konkretnej zabudowy sąsiadów."""
        rnd = random.Random(8)
        lv = [self.M["far"], self.M["stem"], self.M["flower"], self.M["stem"]]
        T = [F.far_tree(f"f{k}", lv, 200 + k, 11, 8, self.season, conifer=k % 3 == 0) for k in range(6)]
        S = [F.shrub(f"fs{k}", lv, 220 + k, 4.5, 8, self.season, (66, 88, 46), .34, 1500) for k in range(3)]
        for k in range(330):
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(112, 150) + 14 * math.sin(3 * a)
            self.obj("f", rnd.choice(T), (8.5 + r * math.cos(a), -12 + r * math.sin(a), -.9), rnd.uniform(0, 6), rnd.uniform(.75, 1.5))
        for k in range(260):
            a = rnd.uniform(0, 2 * math.pi)
            r = rnd.uniform(104, 116) + 14 * math.sin(3 * a)
            self.obj("fs", rnd.choice(S), (8.5 + r * math.cos(a), -12 + r * math.sin(a), -1.0), rnd.uniform(0, 6), rnd.uniform(.7, 1.3))

    def light(self):
        w = bpy.data.worlds.new("w")
        self.sc.world = w
        w.use_nodes = True
        nt = w.node_tree
        bg = nt.nodes["Background"]
        el, az, sunI, skyI, exp = {"dzien": (25, 283, 1.0, 1.0, -2.45), "lot": (50, 212, 1.0, 1.0, -3.2), "lotf": (38, 292, 1.0, 1.0, -2.9), "zlota": (9, 288, 1.0, 1.0, -1.35), "ranek": (26, 284, 1.0, 1.0, -2.6), "zima": (14, 236, 1.0, 1.0, -1.75), "wieczor": (-4, 300, 0, 1, 0)}[self.time]
        if self.time == "wieczor":
            # ciemnoniebieskie niebo z gradientem do jaśniejszego horyzontu zach.
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sx = nt.nodes.new("ShaderNodeSeparateXYZ")
            r = nt.nodes.new("ShaderNodeValToRGB")
            e = r.color_ramp.elements
            e[0].position, e[1].position = .0, .55
            e[0].color, e[1].color = (.16, .20, .33, 1), (.018, .035, .10, 1)
            nt.links.new(tc.outputs["Generated"], sx.inputs[0])
            nt.links.new(sx.outputs[2], r.inputs[0])
            nt.links.new(r.outputs[0], bg.inputs[0])
            bg.inputs[1].default_value = .60
            self.sc.view_settings.exposure = 1.45 if self.view != "12" else 2.1
            self.lamps("Przyjęcie" if self.view == "12" else "Kolacja")
        else:
            sk = nt.nodes.new("ShaderNodeTexSky")
            types = [i.identifier for i in sk.bl_rna.properties["sky_type"].enum_items]
            sk.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in types else ("NISHITA" if "NISHITA" in types else types[0])
            sk.sun_elevation = math.radians(el)
            sk.sun_rotation = math.radians(az)                  # azymut od północy zgodnie z ruchem wskazówek
            for k, v in (("sun_intensity", .55 if self.time != "zima" else .6), ("sun_size", math.radians(1.1)), ("altitude", 150)):
                if hasattr(sk, k):
                    setattr(sk, k, v)
            nt.links.new(sk.outputs[0], bg.inputs[0])
            self.sc.view_settings.exposure = exp
            if self.view == "02":                                # słabe światło wnętrza, żeby rama okna nie była czarna
                li = bpy.data.lights.new("salon", "AREA")
                li.energy, li.size = 90, 2.5
                o = bpy.data.objects.new("salon", li)
                o.location = (11.0, -15.6, 2.6)
                self.col.objects.link(o)
        vs = self.sc.view_settings
        vs.view_transform = "AgX"
        looks = [l.identifier for l in vs.bl_rna.properties["look"].enum_items] if False else []
        try:
            vs.look = "AgX - Base Contrast" if self.time in ("dzien", "zima") else "AgX - Medium High Contrast"
        except Exception:
            pass

    def lamps(self, scene="Kolacja"):
        """Oprawy z e6_osw.py włączone w scenie; kierunki, wiązki i strumienie jak w projekcie (2700 K)."""
        import e6_osw as O
        d = next(s[2] for s in O.SCENES if s[0].startswith(scene))
        grp = {"OG1": "DOJ", "OG4": "DRO", "OG6": "DOJ", "EL": "EL", "ELW": "ELW", "PG2": "PG2"}
        warm = (1.0, .70, .40)
        K = 9.0                                                 # lm na 1 W źródła punktowego Blendera (dobrane do ekspozycji sceny)
        for l in O.PTS:
            g = grp.get(l["grp"]) or ("DRF" if l["tree"][0] in "FA" else "DRO")
            k = d.get(g, 0) / 100
            if not k:
                continue
            x, y, z = l["xy"][0] / MM, l["xy"][1] / MM, max(l["h"], 60) / MM + Z_BED
            if l["beam"]:
                half = math.radians(l["beam"]) / 2
                li = bpy.data.lights.new(l["id"], "SPOT")
                li.spot_size, li.spot_blend = min(2.6, half * 2 * 1.5), .85
                li.energy = l["lm"] * k / K * 2 / (1 - math.cos(half)) * (1.15 if l["grp"] in ("OG2", "OG3") else .42)
                az, el = math.radians(l["az"]), math.radians(l["el"])
                v = Vector((math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)))
            else:
                li = bpy.data.lights.new(l["id"], "SPOT")
                li.spot_size, li.spot_blend = math.radians(140), .6
                li.energy = l["lm"] * k / K * 3.0
                v = Vector((0, 0, -1))
                if l["grp"] in ("OG5", "OG6", "OG1"):
                    self.cyl(x, y, Z_BED, z - .03, .012, "dark", k=8)
                    self.cyl(x, y, z + .01, z + .03, .075, "dark", k=20)
                    self.disc(x, y, z - .001, .05, "lamp")
            li.color, li.shadow_soft_size = warm, .03
            o = bpy.data.objects.new(l["id"], li)
            o.location = (x, y, z)
            o.rotation_euler = v.to_track_quat("-Z", "Y").to_euler()
            self.col.objects.link(o)
        for lid, segs, h, lmm, wm, desc, c in O.LINES:
            k = d.get(O.LINE_CTRL.get(lid, lid), 0) / 100
            if not k:
                continue
            for sg in segs:
                for a, b in zip(sg[:-1], sg[1:]):
                    L = math.dist(a, b) / MM
                    li = bpy.data.lights.new(lid, "AREA")
                    li.shape, li.size, li.size_y = "RECTANGLE", L, .02
                    li.energy = lmm * k * L / K * .32
                    li.color = warm
                    o = bpy.data.objects.new(lid, li)
                    o.location = ((a[0] + b[0]) / 2 / MM, (a[1] + b[1]) / 2 / MM, h / MM - .02)
                    o.rotation_euler = (0, 0, math.atan2(b[1] - a[1], b[0] - a[0]))
                    self.col.objects.link(o)
                    if lid in ("PG1", "PG3", "LB", "LW"):
                        z = h / MM
                        self.bx(min(a[0], b[0]) / MM, a[1] / MM - .012, z - .012, max(a[0], b[0]) / MM, a[1] / MM + .012, z - .002, "ledl")
            if lid == "SZK":
                gx0, gy0, gx1, gy1 = [v / MM for v in G.GREENH.bounds]
                for i in range(3):
                    li = bpy.data.lights.new("szk", "POINT")
                    li.energy, li.color, li.shadow_soft_size = 300 * 3.2 * k / K, warm, .2
                    o = bpy.data.objects.new("szk", li)
                    o.location = (gx0 + (gx1 - gx0) * (i + .5) / 3, (gy0 + gy1) / 2, 1.9)
                    self.col.objects.link(o)
        # wnętrze domu
        for x, y in ((11.2, -15.6), (6.2, -11.6), (3.9, -11.6)):
            li = bpy.data.lights.new("dom", "AREA")
            li.energy, li.color, li.size = 55, (1, .76, .50), 2.0
            o = bpy.data.objects.new("dom", li)
            o.location = (x, y, 2.6)
            self.col.objects.link(o)

    def camera(self):
        c = bpy.data.cameras.new("cam")
        if self.view == "12":
            c.type, c.ortho_scale = "ORTHO", 41.2
            c.clip_end = 200
            o = bpy.data.objects.new("cam", c)
            o.location = (8.56, -12.53, 60)
            self.col.objects.link(o)
            self.sc.camera = o
            return
        c.lens, c.sensor_width = self.lens, 36
        c.clip_start, c.clip_end = .05, 600
        o = bpy.data.objects.new("cam", c)
        o.location = self.eye
        d = Vector(self.target) - Vector(self.eye)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        if self.view not in AIR:                                    # piony proste: obrót tylko w poziomie + przesunięcie obiektywu
            h = math.hypot(d.x, d.y)
            flat = Vector((d.x, d.y, 0))
            o.rotation_euler = flat.to_track_quat("-Z", "Y").to_euler()
            c.shift_y = d.z / h * self.lens / 36
        self.col.objects.link(o)
        self.sc.camera = o

    def build(self):
        self.ground()
        self.house()
        self.fences()
        self.structures()
        self.turf()
        n = self.plants()
        self.hedge()
        self.surroundings()
        self.light()
        self.camera()
        return n

    def render(self, path, W, H, spp):
        s = self.sc
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "CUDA"
        p.refresh_devices()
        for d in p.devices:
            d.use = d.type == "CUDA"
        s.render.engine = "CYCLES"
        s.cycles.device = "GPU"
        s.cycles.samples = spp
        s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, .015
        s.cycles.use_denoising, s.cycles.denoiser = True, "OPENIMAGEDENOISE"
        s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces, s.cycles.transmission_bounces, s.cycles.transparent_max_bounces = 7, 3, 3, 4, 12
        s.cycles.sample_clamp_indirect = 4.0
        s.cycles.use_auto_tile = True
        s.cycles.tile_size = 1024
        s.render.resolution_x, s.render.resolution_y = W, H
        s.render.image_settings.file_format = "JPEG"
        s.render.image_settings.quality = 93
        s.render.filepath = str(path)
        s.render.use_persistent_data = False
        bpy.ops.render.render(write_still=True)


from e6_fire import SEATS as FIRE_SEATS                   # noqa: E402  miejsca wokół misy — wspólne z arkuszami

if __name__ == "__main__":
    import time
    if "--" in sys.argv:                                   # blender.exe -b -P e6_viz_blender.py -- <widok:rok,…>
        sys.argv = [sys.argv[0]] + sys.argv[sys.argv.index("--") + 1:]
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    W = arg("--w", 1600)
    for job in sys.argv[1].split(","):
        v, yr = job.split(":")
        t0 = time.time()
        sc = Scene(v, int(yr))
        n = sc.build()
        t1 = time.time()
        sc.render(OUT / (f"V{v}_{int(yr):02d}.jpg"), *((int(W * .71), W) if v == "12" else (W, int(W * 9 / 16))), arg("--s", 96))
        print(f"widok {v} rok {yr}: roślin {n}, scena {t1 - t0:.0f} s, render {time.time() - t1:.0f} s", flush=True)
