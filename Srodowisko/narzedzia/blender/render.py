# -*- coding: utf-8 -*-
"""Wizualizacje strefy z pliku sceny (scena.py) — Blender 5.2 LTS, Cycles.
blender -b --factory-startup -P render.py -- <scena bez rozszerzenia> <katalog wyjściowy> <widok,widok…> [--s próbki] [--w szerokość] [--blend plik.blend] [--szybko]
Fotometria: strumień i kąt opraw z danych projektu (cd → W przez 683 lm/W), sceny świetlne z dane/instalacje.yaml. Pora: dzien | wieczor."""
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index("--") + 1:]
PLIK, WYJ, WID = Path(A[0]), Path(A[1]), A[2].split(",")


def arg(k, d):
    return type(d)(A[A.index(k) + 1]) if k in A else d


S_, W_, SZYBKO = arg("--s", 220), arg("--w", 1920), "--szybko" in A
info = json.loads(PLIK.with_suffix(".json").read_text(encoding="utf-8"))
D = np.load(PLIK.with_suffix(".npz"))
TEX = Path(arg("--tex", str(PLIK.parent / "tekstury")))

# widok: (opis, oko, cel, ogniskowa mm, pora, scena świetlna, proporcja, ekspozycja EV)
WIDOKI = {
    "V01": ("Kuchnia od jadalni", (7350, -9950, 1520), (2900, -11650, 1080), 21, "dzien", None, 1.6, 0.25),
    "V02": ("Ciąg roboczy z oknem w osi zlewu", (4330, -10100, 1520), (2650, -11900, 1060), 19, "dzien", None, 1.45, 0.3),
    "V03": ("Zabudowa wysoka i drzwi ukryte do spiżarni", (4950, -12350, 1500), (4150, -8900, 1250), 20, "dzien", None, 1.35, 0.5),
    "V04": ("Spiżarnia", (4950, -8830, 1520), (5650, -7050, 1150), 15, "sztuczne", "Pełne (Goście / sprzątanie)", 1.2, 0.0),
    "V05": ("Jadalnia, schody i kuchnia", (10950, -12950, 1560), (6300, -10350, 1080), 20, "dzien", None, 1.6, 0.45),
    "V06": ("Salon — kominek i ściana TV", (9700, -17050, 1500), (12900, -13350, 1050), 19, "dzien", None, 1.6, 0.75),
    "V07": ("Salon — sofa i przeszklenie", (13250, -12900, 1600), (10050, -16400, 780), 18, "dzien", None, 1.6, 0.3),
    "V08": ("Wieczór — scena Kolacja", (10950, -12950, 1560), (6300, -10350, 1080), 20, "wieczor", "Kolacja", 1.6, 0.0),
    "V09": ("Wieczór — scena Film", (9700, -17050, 1500), (12900, -13350, 1050), 19, "wieczor", "Film", 1.6, 0.0),
    "V10": ("Wieczór — scena Gotowanie", (7350, -9950, 1520), (2900, -11650, 1080), 21, "wieczor", "Gotowanie", 1.6, 0.0),
    "GORA": ("Rzut izometryczny z góry", (7400, -22500, 13500), (7800, -12300, 0), 30, "makieta", None, 1.35, 0.0),
}
MM = 0.001


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# ---------------------------------------------------------------- materiały
class M:
    def __init__(self, nazwa):
        self.m = bpy.data.materials.new(nazwa)
        if not self.m.use_nodes:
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

    def bsdf(self, kol=None, rgb=(1, 1, 1), szorst=.5, met=0.0, wyp=None, wyp_s=.1, wyp_d=.001, powl=0.0, szorst_w=None):
        b = self.n("ShaderNodeBsdfPrincipled")
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = szorst, met
        if kol is not None:
            self.l(kol, b.inputs["Base Color"])
        else:
            b.inputs["Base Color"].default_value = (*rgb, 1)
        if szorst_w is not None:
            self.l(szorst_w, b.inputs["Roughness"])
        if powl:
            b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = powl, .06
        if wyp is not None:
            u = self.n("ShaderNodeBump")
            u.inputs["Strength"].default_value, u.inputs["Distance"].default_value = wyp_s, wyp_d
            self.l(wyp, u.inputs["Height"])
            self.l(u.outputs[0], b.inputs["Normal"])
        return b


def drewno(m, rgb, kier, szorst, deska=None):
    """Dąb: słoje rozciągnięte wzdłuż włókien (kier: x | z), pory, delikatna zmienność; deska = (dł, szer) — podłoga z losowym odcieniem desek."""
    sk = {"x": (.55, 9, 9), "z": (9, 9, .55), "y": (9, .55, 9)}[kier]
    p = m.poz(sk)
    if deska:
        t = m.n("ShaderNodeTexBrick")
        t.offset, t.squash = .37, 1
        for k, v in (("Scale", 1), ("Brick Width", deska[0] * MM), ("Row Height", deska[1] * MM), ("Mortar Size", .0011), ("Mortar Smooth", .2)):
            t.inputs[k].default_value = v
        t.inputs["Color1"].default_value, t.inputs["Color2"].default_value, t.inputs["Mortar"].default_value = (0, 0, 0, 1), (1, 1, 1, 1), (.5, .5, .5, 1)
        m.l(m.poz(przes=(0, .005, 0)), t.inputs["Vector"])
        ad = m.n("ShaderNodeVectorMath", operation="ADD")
        sc = m.n("ShaderNodeVectorMath", operation="SCALE")
        sc.inputs[3].default_value = 37.0
        m.l(t.outputs["Color"], sc.inputs[0])
        m.l(p, ad.inputs[0])
        m.l(sc.outputs[0], ad.inputs[1])
        p = ad.outputs[0]
    c = lin(rgb)
    sz_ = float(c @ [.2126, .7152, .0722])
    c = c * .62 + sz_ * .38 * np.array([1.06, 1.0, .90])                    # dąb przygaszony (K5) — mniejsze nasycenie
    s1 = m.szum(p, 1.6, 8, .62)
    k = m.rampa(s1, [(.30, c * .74), (.48, c * .98), (.62, c * 1.10), (.78, np.clip(c * 1.22, 0, 1))])
    por = m.szum(m.poz({"x": (3, 160, 160), "z": (160, 160, 3), "y": (160, 3, 160)}[kier]), 1.0, 3, .5)
    k = m.mnoz(k, m.rampa(por, [(.36, (.70, .64, .58)), (.50, (1, 1, 1))]), .55)
    if deska:
        k = m.mnoz(k, m.rampa(t.outputs["Color"], [(0, (.80, .78, .76)), (1, (1.0, 1.0, 1.0))]), .75)
        k = m.mnoz(k, m.rampa(t.outputs["Fac"], [(0, (1, 1, 1)), (1, (.32, .26, .2))]), 1.0)
    return m.bsdf(k, szorst=szorst, wyp=por, wyp_s=.12, wyp_d=.0006)


def material(kod, d):
    m = M(kod)
    rgb, sz, met = lin(d["rgb"]), d.get("szorst", .5), d.get("met", 0.0)
    w = d.get("wzor")
    if d.get("swieci"):
        e = m.n("ShaderNodeEmission")
        e.inputs[0].default_value, e.inputs[1].default_value = (*rgb, 1), 1.0
        m.l(e.outputs[0], m.out.inputs[0])
        return m.m
    if d.get("szklo"):
        g, t, x, lp, mx = m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeMixShader"), m.n("ShaderNodeLayerWeight"), m.n("ShaderNodeMath", operation="MULTIPLY")
        g.inputs["Roughness"].default_value = 0.0
        t.inputs[0].default_value = (*(rgb ** .25), 1)
        lp.inputs[0].default_value = .18
        mx.inputs[1].default_value = .55
        m.l(lp.outputs["Fresnel"], mx.inputs[0])
        m.l(mx.outputs[0], x.inputs[0])
        m.l(t.outputs[0], x.inputs[1])
        m.l(g.outputs[0], x.inputs[2])
        m.l(x.outputs[0], m.out.inputs[0])
        return m.m
    if w == "plytka":
        t = m.n("ShaderNodeTexBrick")
        t.offset, t.squash = .5, 1
        dx, dy = (v * MM for v in d["modul"])
        for k, v in (("Scale", 1), ("Brick Width", dx), ("Row Height", dy), ("Mortar Size", .0011), ("Mortar Smooth", .1)):
            t.inputs[k].default_value = v
        q = info["posadzki"]["P1"]["start"]
        m.l(m.poz(przes=(-q[0] * MM + 20 * dx, -q[1] * MM + 20 * dy, 0)), t.inputs["Vector"])
        t.inputs["Color1"].default_value, t.inputs["Color2"].default_value = (.965, .965, .965, 1), (1, 1, 1, 1)
        t.inputs["Mortar"].default_value = (.60, .58, .55, 1)
        ch = m.rampa(m.szum(m.poz((1, 1, 1)), 2.2, 9, .6), [(.3, rgb * .86), (.5, rgb), (.72, np.clip(rgb * 1.08, 0, 1))])
        m.l(m.bsdf(m.mnoz(ch, t.outputs["Color"]), szorst=sz, wyp=t.outputs["Fac"], wyp_s=-.5, wyp_d=.0008).outputs[0], m.out.inputs[0])
        return m.m
    if w == "deska":
        b = drewno(m, d["rgb"], "x", sz, d["modul"])
    elif w == "fornir":
        b = drewno(m, d["rgb"], "x" if kod == "DAB_LITY" else "z", sz)
    elif w == "konglomerat":
        v = m.rampa(m.szum(m.poz((1, 1, 1)), 3.2, 12, .68), [(.36, rgb * .87), (.47, rgb), (.60, np.clip(rgb * 1.03, 0, 1))])
        z = m.rampa(m.szum(m.poz((1, 1, 1)), 420, 2, .5), [(.30, (.86, .84, .80)), (.42, (1, 1, 1))])
        b = m.bsdf(m.mnoz(v, z, .6), szorst=sz, powl=.25)
    elif d.get("tkanina"):
        s = m.szum(m.poz((1, 1, 1)), 900, 2, .6)
        k = m.rampa(m.szum(m.poz((1, 1, 1)), 260, 4, .6), [(.3, rgb * .80), (.7, np.clip(rgb * 1.10, 0, 1))])
        b = m.bsdf(k, szorst=.95, wyp=s, wyp_s=.55, wyp_d=.0012)
        b.inputs["Sheen Weight"].default_value, b.inputs["Sheen Roughness"].default_value = .25, .5
        if kod == "T1":
            t, x = m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
            t.inputs[0].default_value, x.inputs[0].default_value = (*rgb, 1), .42
            m.l(b.outputs[0], x.inputs[1])
            m.l(t.outputs[0], x.inputs[2])
            m.l(x.outputs[0], m.out.inputs[0])
            return m.m
    elif d.get("lisc"):
        k = m.rampa(m.szum(m.poz((1, 1, 1)), 14, 4, .6), [(.3, rgb * .7), (.7, rgb * 1.5)])
        b = m.bsdf(k, szorst=sz)
        t, x = m.n("ShaderNodeBsdfTranslucent"), m.n("ShaderNodeMixShader")
        t.inputs[0].default_value, x.inputs[0].default_value = (*np.clip(rgb * 2.2, 0, 1), 1), .25
        m.l(b.outputs[0], x.inputs[1])
        m.l(t.outputs[0], x.inputs[2])
        m.l(x.outputs[0], m.out.inputs[0])
        return m.m
    elif kod == "STAL" or kod == "CHROM_CZ" or kod == "ALU":
        s = m.szum(m.poz((4, 4, 700)), 1.0, 2, .5)
        b = m.bsdf(rgb=rgb, szorst=sz, met=met, wyp=s, wyp_s=.05, wyp_d=.0004)
    elif kod == "Ś1":
        b = m.bsdf(rgb=rgb, szorst=sz, wyp=m.szum(m.poz((1, 1, 1)), 240, 3, .6), wyp_s=.04, wyp_d=.0006)
    else:
        b = m.bsdf(rgb=rgb, szorst=sz, met=met, powl=.5 if kod == "CZ_SZKLO" else 0.0)
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


# ---------------------------------------------------------------- geometria
def scena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mats = {k: material(k, v) for k, v in info["materialy"].items()}
    V, F = D["V"] * MM, D["F"]
    kol = {}
    for c in info["czesci"]:
        kol.setdefault((c["el"], c["grupa"]), []).append(c)
    for (el, gr), cz in kol.items():
        k = bpy.data.collections.get(gr) or bpy.data.collections.new(gr)
        if k.name not in sc.collection.children:
            sc.collection.children.link(k)
        vv, ff, mi, gl, ml, b = [], [], [], [], [], 0
        for c in cz:
            v, f = V[c["v"][0]:c["v"][1]], F[c["f"][0]:c["f"][1]]
            if c["mat"] not in ml:
                ml.append(c["mat"])
            vv.append(v)
            ff.append(f + b)
            mi += [ml.index(c["mat"])] * len(f)
            gl += [c["gladka"]] * len(f)
            b += len(v)
        me = bpy.data.meshes.new(el)
        vv, ff = np.concatenate(vv), np.concatenate(ff)
        me.vertices.add(len(vv))
        me.vertices.foreach_set("co", vv.astype(np.float32).ravel())
        me.loops.add(len(ff) * 3)
        me.loops.foreach_set("vertex_index", ff.ravel())
        me.polygons.add(len(ff))
        me.polygons.foreach_set("loop_start", np.arange(0, len(ff) * 3, 3))
        me.polygons.foreach_set("loop_total", np.full(len(ff), 3))
        for q in ml:
            me.materials.append(mats[q])
        me.polygons.foreach_set("material_index", mi)
        me.polygons.foreach_set("use_smooth", gl)
        me.update(calc_edges=True)
        me.validate()
        o = bpy.data.objects.new(el, me)
        k.objects.link(o)
        if any(gl):
            me.set_sharp_from_angle(angle=math.radians(50))
    return sc, mats


def plaszcz(n, x0, y0, x1, y1, z, mat):
    me = bpy.data.meshes.new(n)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(n, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def otoczenie():
    """Taras, trawnik, żywopłot i drzewa za przeszkleniami (uproszczone tło wg E6), ściany holu zamykające widok."""
    t = M("taras")
    tt = t.n("ShaderNodeTexBrick")
    tt.offset = 0
    for k, v in (("Scale", 1), ("Brick Width", .8), ("Row Height", .8), ("Mortar Size", .003)):
        tt.inputs[k].default_value = v
    tt.inputs["Color1"].default_value, tt.inputs["Color2"].default_value, tt.inputs["Mortar"].default_value = (.21, .19, .165, 1), (.24, .22, .19, 1), (.07, .065, .06, 1)
    t.l(t.poz(), tt.inputs["Vector"])
    t.l(t.bsdf(tt.outputs["Color"], szorst=.7).outputs[0], t.out.inputs[0])
    g = M("trawa")
    g.l(g.bsdf(g.rampa(g.szum(g.poz(), 9, 10, .8), [(.3, (.020, .042, .008)), (.7, (.045, .075, .016))]), szorst=.95, wyp=g.szum(g.poz(), 160, 3), wyp_s=1, wyp_d=.02).outputs[0], g.out.inputs[0])
    z = M("zywoplot")
    z.l(z.bsdf(z.rampa(z.szum(z.poz(), 26, 8, .8), [(.35, (.008, .022, .006)), (.65, (.05, .10, .028))]), szorst=.9).outputs[0], z.out.inputs[0])
    plaszcz("taras", -3, -18.0, 8.82, -13.44, -.02, t.m)
    plaszcz("tarasik", 8.8, -19.3, 14.4, -17.56, -.02, t.m)
    plaszcz("trawnik", -40, -60, 60, 14, -.09, g.m)
    rnd = np.random.RandomState(2)
    lz = M("liscie_zywoplotu")                                             # liście: osobne blaszki, kolor zmienny, światło przechodzące
    oi = lz.n("ShaderNodeNewGeometry")
    kol = lz.rampa(oi.outputs["Random Per Island"], [(0, (.018, .05, .010)), (.55, (.045, .105, .022)), (1, (.10, .17, .045))])
    tr, mx = lz.n("ShaderNodeBsdfTranslucent"), lz.n("ShaderNodeMixShader")
    lz.l(kol, tr.inputs["Color"])
    mx.inputs[0].default_value = .28
    lz.l(lz.bsdf(kol, szorst=.45).outputs[0], mx.inputs[1])
    lz.l(tr.outputs[0], mx.inputs[2])
    lz.l(mx.outputs[0], lz.out.inputs[0])

    def liscie(x0, y0, x1, y1, h, n):
        """Żywopłot: n liści 4–7 cm rozsypanych w warstwie 18 cm przy powierzchni prostopadłościanu."""
        sx, sy = x1 - x0, y1 - y0
        pola = np.array([sx * h, sx * h, sy * h, sy * h, sx * sy])
        k = rnd.choice(5, n, p=pola / pola.sum())
        u, v, g = rnd.rand(n), rnd.rand(n), rnd.rand(n) ** 2 * .18 - .03
        P = np.zeros((n, 3))
        P[:, 0] = np.select([k == 0, k == 1, k == 2, k == 3], [x0 + u * sx, x0 + u * sx, x0 + g, x1 - g], x0 + u * sx)
        P[:, 1] = np.select([k == 0, k == 1, k == 2, k == 3], [y0 + g, y1 - g, y0 + u * sy, y0 + u * sy], y0 + v * sy)
        P[:, 2] = np.where(k == 4, h - g, v * h)
        P += .05 * np.sin(P[:, (1, 0, 0)] * 5.1) + rnd.normal(0, .015, P.shape)
        a, b = rnd.normal(size=(n, 3)), rnd.normal(size=(n, 3))
        a /= np.linalg.norm(a, axis=1)[:, None]
        b -= (b * a).sum(1)[:, None] * a
        b /= np.linalg.norm(b, axis=1)[:, None]
        L = rnd.uniform(.022, .036, (n, 1))
        V = np.stack([P - a * L, P + b * L * .55, P + a * L, P - b * L * .55], 1).reshape(-1, 3)
        me = bpy.data.meshes.new("liscie")
        me.from_pydata(V.tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist())
        me.materials.append(lz.m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("liscie", me))
        bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, h / 2 - .06))
        o = bpy.context.object
        o.scale = (sx - .22, sy - .22, h - .1)
        o.data.materials.append(z.m)
    tz = M("zdzbla")                                                       # trawa: źdźbła 3–6 cm w polu widzenia okien
    kt = tz.rampa(tz.n("ShaderNodeNewGeometry").outputs["Random Per Island"], [(0, (.022, .050, .008)), (.6, (.050, .095, .018)), (1, (.11, .14, .035))])
    tt2, mt = tz.n("ShaderNodeBsdfTranslucent"), tz.n("ShaderNodeMixShader")
    tz.l(kt, tt2.inputs["Color"])
    mt.inputs[0].default_value = .3
    tz.l(tz.bsdf(kt, szorst=.6).outputs[0], mt.inputs[1])
    tz.l(tt2.outputs[0], mt.inputs[2])
    tz.l(mt.outputs[0], tz.out.inputs[0])
    for x0, y0, x1, y1, n in ((-5.6, -18.2, 2.2, 3, 260000), (-5.6, -26.4, 22, -18.2, 420000), (8.8, -19.3, 14.4, -18.2, 0)):
        if not n:
            continue
        P = np.column_stack([rnd.uniform(x0, x1, n), rnd.uniform(y0, y1, n), np.full(n, -.09)])
        taras = ((P[:, 0] > -3.02) & (P[:, 0] < 8.84) & (P[:, 1] > -18.02) & (P[:, 1] < -13.4)) | ((P[:, 0] > 8.78) & (P[:, 0] < 14.42) & (P[:, 1] > -19.32))
        dom = (P[:, 0] > 1.6) & (P[:, 1] > -13.8)
        P = P[~(taras | dom)]
        k, q = rnd.uniform(0, 2 * np.pi, len(P)), rnd.uniform(.03, .062, (len(P), 1))
        w = np.column_stack([np.cos(k), np.sin(k), np.zeros(len(P))]) * .0035
        g_ = np.column_stack([rnd.normal(0, .35, len(P)), rnd.normal(0, .35, len(P)), np.ones(len(P))]) * q
        V = np.stack([P - w, P + w, P + g_], 1).reshape(-1, 3)
        me = bpy.data.meshes.new("trawa")
        me.from_pydata(V.tolist(), [], np.arange(len(V)).reshape(-1, 3).tolist())
        me.materials.append(tz.m)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("trawa", me))
    for q in ((-6, -27.2, 24, -26.4, 1.75, 150000), (-6.4, -26.5, -5.6, 4, 1.75, 150000), (22, -26.5, 22.8, -8, 1.75, 30000)):
        liscie(*q)
    tex = bpy.data.textures.new("lisc", "CLOUDS")
    tex.noise_scale = .22
    for x, y, sx, sy, sz, zc in []:                                          # drzewa w tle: z mapy HDR
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1, location=(x, y, zc)) if sx < 5 and sy < 5 else bpy.ops.mesh.primitive_cube_add(size=2, location=(x, y, zc))
        o = bpy.context.object
        o.scale = (sx, sy, sz)
        o.data.materials.append(z.m)
        if sx >= 5 or sy >= 5:
            s = o.modifiers.new("s", "SUBSURF")
            s.subdivision_type, s.levels, s.render_levels = "SIMPLE", 6, 6
        md = o.modifiers.new("d", "DISPLACE")
        md.texture, md.strength, md.texture_coords = tex, .35, "GLOBAL"
    sw = bpy.data.materials.get("Ś1")
    for x0, y0, x1, y1 in ((9.695, -4.915, 11.525, -4.9), (9.68, -8.3, 9.695, -4.9), (11.525, -8.574, 11.54, -4.9), (13.645, -9.9, 13.66, -8.55)):
        me = bpy.data.meshes.new("hol")
        me.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, 2.8), (x1, y0, 2.8), (x1, y1, 2.8), (x0, y1, 2.8)], [],
                       [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        me.materials.append(sw)
        bpy.context.scene.collection.objects.link(bpy.data.objects.new("hol", me))
    # garaż za oknem podawczym O11 — uproszczone wnętrze (tło), własne słabe światło 4000 K poza strefą projektu
    gm = bpy.data.materials.new("garaz")
    gm.use_nodes = True
    gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.52, .51, .49, 1)
    gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9
    x0, y0, x1, y1, h = 1.75, -6.62, 6.25, -.8, 2.8
    me = bpy.data.meshes.new("garaz")
    me.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [], [(0, 1, 2, 3), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    me.materials.append(gm)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("garaz", me))
    gl = bpy.data.lights.new("garaz", "AREA")
    gl.energy, gl.size, gl.color = 3.0, .6, tuple(temp(4000))
    go = bpy.data.objects.new("garaz_sw", gl)
    go.location = (4.0, -3.2, 2.75)
    bpy.context.scene.collection.objects.link(go)
    # klatka schodowa nad otworem w stropie (zamknięta, biała)
    s = info["schody"]["otwor_strop"]
    x0, y0, x1, y1 = (v * MM for v in s)
    me = bpy.data.meshes.new("klatka")
    me.from_pydata([(x0, y0, 3.0), (x1, y0, 3.0), (x1, y1, 3.0), (x0, y1, 3.0), (x0, y0, 5.4), (x1, y0, 5.4), (x1, y1, 5.4), (x0, y1, 5.4)], [],
                   [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
    me.materials.append(sw)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("klatka", me))


def temp(k):
    """Kolor światła (liniowe RGB, jasność 1) z temperatury barwowej."""
    t = k / 100
    r = 255 if t <= 66 else 329.7 * (t - 60) ** -.1332
    g = 99.47 * math.log(t) - 161.1 if t <= 66 else 288.1 * (t - 60) ** -.0755
    b = 255 if t >= 66 else 0 if t <= 19 else 138.5 * math.log(t - 10) - 305
    c = lin(np.clip([r, g, b], 0, 255))
    return c / (c @ [.2126, .7152, .0722])


def cct(s):
    import re
    q = [int(x) for x in re.findall(r"\d{4}", str(s))]
    return q[0] if q else 3000


def swiatla(scena_n):
    """Oprawy z danych: downlighty = reflektory o intensywności szczytowej I0 [cd], lampy liniowe i LED = powierzchnie świecące [lm]."""
    poz = info["sceny"].get(scena_n, {}) if scena_n else {}
    col = bpy.data.collections.new("swiatla")
    bpy.context.scene.collection.children.link(col)

    def lampa(n, typ, loc, P, kel, cel=None, **kw):
        d = bpy.data.lights.new(n, typ)
        d.energy, d.color = P, tuple(temp(kel))
        for k, v in kw.items():
            setattr(d, k, v)
        o = bpy.data.objects.new(n, d)
        o.location = loc
        if cel is not None:
            o.rotation_euler = (Vector(cel) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        col.objects.link(o)
        return o
    for q in info["oprawy"]:
        p = poz.get(q["id"], 1.0)
        if p <= 0:
            continue
        x, y, z = q["xy"][0] * MM, q["xy"][1] * MM, q["z"] * MM
        kel = cct(q["cct"]) if scena_n not in ("Kolacja", "Film") or "dim" not in q["cct"] else 2200
        if q["typ"].startswith(("OSW-DL", "OSW-SPOT")):
            m = math.log(.5) / math.log(math.cos(math.radians(q["rozsyl"] / 2)))
            I0 = q["lm"] * p * .8 * (m + 1) / (2 * math.pi)
            cel = [v * MM for v in q["cel"]] if q.get("cel") else (x, y, 0)
            lampa(q["id"], "SPOT", (x, y, z - .124), 4 * math.pi * I0 / 683, kel, cel, spot_size=math.radians(min(165, q["rozsyl"] * 2.1)), spot_blend=1.0, shadow_soft_size=.03)
        else:
            dl = {"OSW-LIN-160": 1.58, "OSW-LIN-150": 1.48, "OSW-LIN-130": 1.28, "OSW-TUBA-140": 1.38, "OSW-TUBA-130": 1.28, "OSW-KLOSZ-60": .47, "OSW-NAT-56": .54}[q["typ"]]
            r = math.radians(q["rot"])
            for zn, lm in ((-1, q["lm"]), (1, q.get("gora", 0))):
                if lm:
                    o = lampa(f"{q['id']}{zn}", "AREA", (x, y, z - (.066 if q["typ"] == "OSW-NAT-56" else .004) if zn < 0 else z + (.20 if "KLOSZ" in q["typ"] else .075)), lm * p * .8 / 683, kel, (x, y, -1 if zn < 0 else 9), shape="DISK" if "KLOSZ" in q["typ"] else "RECTANGLE", size=dl, size_y=.044)
                    o.rotation_euler = (0 if zn < 0 else math.pi, 0, r)
    for l in info["led"]:
        p = poz.get(l["id"], 1.0)
        if p <= 0:
            continue
        seg = []
        for a, b in l["linie"]:
            seg.append((a, b))
        kel = 2400 if scena_n == "Kolacja" else 6500 if scena_n == "Film" and l["id"] == "S4" else cct(l["cct"])
        for i, (a, b) in enumerate(seg):
            L = math.dist(a, b) * MM
            mx, my = (a[0] + b[0]) / 2 * MM, (a[1] + b[1]) / 2 * MM
            kat = math.atan2(b[1] - a[1], b[0] - a[0])
            P = l["lm_m"] * L * p * .8 / 683

            def pas(n, loc, cel, frac=1.0, ll=L):
                o = lampa(f"{l['id']}-{i}{n}", "AREA", loc, P * frac, kel, None, shape="RECTANGLE", size=ll, size_y=.012)
                d = Vector(cel) - Vector(loc)
                zz = -d.normalized()
                xx = Vector((math.cos(kat), math.sin(kat), 0))
                yy = zz.cross(xx)
                o.rotation_euler = __import__("mathutils").Matrix((xx, yy, zz)).transposed().to_euler()
            if l["id"] == "Ku3":
                pas("", (mx - .035, my, .085), (mx - .035, my, 0)) if a[0] > 4000 else pas("", (mx - .035, my, .085), (mx - .035, my, 0))
            elif l["id"] in ("J3", "S3"):
                k = next(v for v in info["karnisze"].values() if v["led"] == l["id"])["rect"]
                yl = (k[3] - 40) * MM
                pas("", (mx, yl, 2.655), (mx, (k[1] + 60) * MM, 1.6))
            elif l["id"] == "S4":
                for n, z, c in (("g", 2.215, 2.9), ("d", .535, 0)):
                    pas(n, (13.40, my, z), (13.44, my, c), .5)
            elif l["id"] == "Ku5":
                if a[0] == b[0]:                                             # P2 (W1): profile pionowe w narożach smukłej witryny, od pleców
                    for n, yy, cy_ in (("l", min(a[1], b[1]) * MM, my), ("p", max(a[1], b[1]) * MM, my)):
                        lampa(f"Ku5{n}", "AREA", (4.99, yy, 1.56), l["lm_m"] * 1.22 * p * .4 / 683, kel, (5.10, cy_, 1.56), shape="RECTANGLE", size=.01, size_y=1.2)
                    continue
                for n, x in (("l", 4.59), ("p", 5.526)):
                    o = lampa(f"Ku5{n}", "AREA", (x, -12.86, 1.845), l["lm_m"] * 1.8 * p * .4 / 683, kel, (5.058, -13.05, 1.845), shape="RECTANGLE", size=.012, size_y=1.8)
            elif l["id"] == "J2":
                s = info["schody"]
                x0, y0, x1, y1 = s["rect"]
                for k in range(s["stopnie"] - 2):
                    xa, z = (x1 - k * s["gl"] + 20) * MM, (k + 1) * s["wys"] * MM
                    lampa(f"J2-{k}", "AREA", (xa, (y0 + y1) / 2 * MM, z - .046), 120 * .88 * p * .8 / 683, kel, (xa, (y0 + y1) / 2 * MM, z - 1), shape="RECTANGLE", size=.01, size_y=.86)
            elif l.get("z"):
                pas("", (mx, my, l["z"] * MM - .002), (mx, my, 0))
    # emisja widocznych kloszy — stały, umiarkowany poziom
    return col


def swiat(pora):
    w = bpy.data.worlds.new("swiat")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out, bg = nt.nodes.new("ShaderNodeOutputWorld"), nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], out.inputs[0])
    if pora == "dzien":
        hdr = sorted(TEX.glob("*.hdr")) if TEX.exists() else []
        if hdr:
            t, mp, tc = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexCoord")
            t.image = bpy.data.images.load(str(hdr[0]))
            mp.inputs["Rotation"].default_value = (0, 0, math.radians(200))
            nt.links.new(tc.outputs["Generated"], mp.inputs[0])
            nt.links.new(mp.outputs[0], t.inputs[0])
            nt.links.new(t.outputs[0], bg.inputs[0])
            bg.inputs[1].default_value = 9.0
        else:
            bg.inputs[0].default_value, bg.inputs[1].default_value = (.70, .82, 1.0, 1), 9.0
        d = bpy.data.lights.new("slonce", "SUN")
        d.energy, d.angle, d.color = 48.0, math.radians(1.2), tuple(temp(5200))
        o = bpy.data.objects.new("slonce", d)
        az, h = math.radians(212), math.radians(27)                       # popołudnie, marzec/wrzesień, od płd.-zach.
        kier = Vector((math.sin(az) * math.cos(h), math.cos(az) * math.cos(h), math.sin(h)))
        o.rotation_euler = kier.to_track_quat("Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(o)
        h = bpy.data.lights.new("hol", "AREA")                                # światło dzienne z doświetla Dz1 w holu (tło widoku)
        h.energy, h.size, h.color = 55, 1.4, tuple(temp(6000))
        ho = bpy.data.objects.new("hol", h)
        ho.location, ho.rotation_euler = (10.6, -5.1, 1.5), (math.radians(90), 0, math.radians(180))
        bpy.context.scene.collection.objects.link(ho)
    elif pora == "makieta":
        bg.inputs[0].default_value, bg.inputs[1].default_value = (1, 1, 1, 1), 1.1
        d = bpy.data.lights.new("slonce", "SUN")
        d.energy, d.angle = 2.6, math.radians(6)
        o = bpy.data.objects.new("slonce", d)
        o.rotation_euler = (math.radians(38), math.radians(18), math.radians(-30))
        bpy.context.scene.collection.objects.link(o)
    else:
        bg.inputs[0].default_value, bg.inputs[1].default_value = (.045, .065, .12, 1), .035


def emisja(mats, pora, scena_n):
    """Jaskrawość widocznych powierzchni świecących [cd/m² / 683]; ekran TV: czarny w dzień, świeci w scenie Film."""
    q = {"dzien": 0.6, "makieta": 1.0}.get(pora, 5.0)
    for n in mats["LED"].node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs[1].default_value = q
    for n in mats["OGIEN"].node_tree.nodes:
        if n.type == "EMISSION":
            n.inputs[1].default_value = 4.0
    if scena_n in ("Film", "Kolacja"):                                   # ogień w kominku
        d = bpy.data.lights.new("ogien", "AREA")
        d.energy, d.color, d.size = 5.0, (1.0, .42, .12), .35
        o = bpy.data.objects.new("ogien", d)
        o.location = (11.88, -12.30, .66)
        o.rotation_euler = (Vector((11.2, -13.6, .5)) - o.location).to_track_quat("-Z", "Y").to_euler()
        bpy.context.scene.collection.objects.link(o)


def ekran(scena_n):
    if scena_n != "Film":
        return
    m = M("obraz TV")
    e, g = m.n("ShaderNodeEmission"), m.poz((1, .55, .9), (0, 7.2, 0))
    k = m.rampa(m.szum(g, 1.1, 5, .55), [(.30, (.015, .03, .07)), (.48, (.05, .16, .30)), (.60, (.55, .34, .16)), (.72, (.95, .80, .55))])
    e.inputs[1].default_value = .45
    m.l(k, e.inputs[0])
    m.l(e.outputs[0], m.out.inputs[0])
    o = bpy.data.objects["S-TV"]
    for i, s in enumerate(o.data.materials):
        if s.name == "EKRAN":
            o.data.materials[i] = m.m


TINTA = {}
BALANS = {}                                                              # balans bieli kadru [K], gdy inny niż dla pory dnia


def render(sc, kod, plik):
    opis, oko, cel, f, pora, sn, prop, ev = WIDOKI[kod]
    cam = bpy.data.cameras.new(kod)
    cam.lens, cam.sensor_width, cam.clip_start = f, 36, .02
    o = bpy.data.objects.new(kod, cam)
    e, c = Vector(oko) * MM, Vector(cel) * MM
    o.location = e
    if pora != "makieta":                                                # perspektywa dwuzbiegowa: kamera w poziomie, kadr przesunięty
        d = c - e
        pl = math.hypot(d.x, d.y)
        o.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat("-Z", "Y").to_euler()
        cam.shift_y = d.z / pl * f / 36
    else:
        o.rotation_euler = (c - e).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(o)
    sc.camera = o
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage = W_, int(W_ / prop), 100
    p = bpy.context.preferences.addons["cycles"].preferences
    for typ in (("OPTIX", "CUDA") if "--optix" in A else ("CUDA",)):
        try:
            p.compute_device_type = typ
            p.get_devices()
            if any(d.type == typ for d in p.devices):
                for d in p.devices:
                    d.use = d.type == typ
                sc.cycles.device = "GPU"
                break
        except TypeError:
            continue
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = S_, True, .02 if SZYBKO else .01
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = (6, 3, 2, 2, 10) if SZYBKO else (10, 6, 4, 4, 16)
    cy.sample_clamp_indirect = 6.0
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    # ekspozycja: dzień ≈ EV100 8 (wnętrze 300–800 lx), wieczór ≈ EV100 4,5
    sc.view_settings.exposure = {"dzien": -.95, "wieczor": 2.15, "sztuczne": 1.0, "makieta": -.35}[pora] + ev
    if hasattr(sc.view_settings, "use_white_balance"):                     # balans bieli jak w aparacie: wieczór ok. 3000 K, dzień neutralnie
        sc.view_settings.use_white_balance = True
        sc.view_settings.white_balance_temperature = BALANS.get(kod, {"wieczor": 3700, "sztuczne": 4500}.get(pora, 5450))
        sc.view_settings.white_balance_tint = TINTA.get(kod, {"wieczor": -13, "sztuczne": 2}.get(pora, 15))
    r.image_settings.file_format = "JPEG" if plik.suffix == ".jpg" else "PNG"
    r.image_settings.quality = 92
    r.filepath = str(plik)
    bpy.ops.render.render(write_still=True)
    print(f"RENDER {kod} {opis} -> {plik}", flush=True)


def main():
    WYJ.mkdir(parents=True, exist_ok=True)
    for kod in WID:
        pora, sn = WIDOKI[kod][4], WIDOKI[kod][5]
        sc, mats = scena()
        if pora == "makieta":
            for n in ("STROP", "K-O6", "K-O5"):
                if n in bpy.data.objects:
                    bpy.data.objects.remove(bpy.data.objects[n])
        else:
            otoczenie()
        swiat(pora)
        if pora in ("wieczor", "sztuczne"):
            swiatla(sn)
        emisja(mats, pora, sn)
        ekran(sn)
        if arg("--blend", ""):
            bpy.ops.wm.save_as_mainfile(filepath=arg("--blend", ""))
        render(sc, kod, WYJ / f"{kod}.jpg")


main()
