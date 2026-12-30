# -*- coding: utf-8 -*-
"""Wizualizacje projektu docelowego P4 — silnik, materiały i kamery porównawcze z render_p2.py (C1–C4, E1 bez zmian, żeby P2 i P3 dało się położyć obok siebie).
blender -b --factory-startup -P render_p4.py -- <scena_X> <katalog> <V01,…> [--s próbki] [--w szerokość] [--nazwa plik] [--blend plik] [--szybko]"""
import sys
from pathlib import Path

_z2 = Path(__file__).resolve().parent / "render_p2.py"
exec(compile(_z2.read_text(encoding="utf-8").rsplit("\nmain()", 1)[0].replace("Path(__file__)", "_z2"), str(_z2), "exec"), globals())

WIDOKI.update({
    "D1": ("Drzwi spiżarni z wejścia do kuchni", (4350, -11950, 1520), (5500, -9500, 1200), 20, "dzien", None, 1.35, .95),
    "K1": ("Kącik kawowy", (4050, -11050, 1500), (3270, -9250, 1330), 26, "dzien", "kawa", 1.15, .8),
    "R1": ("Garaż robota w kontekście jadalni", (9650, -12950, 1750), (6750, -10050, 700), 21, "dzien", None, 1.6, .75),
    "R2": ("Wyjazd robota — wolny pas od zabudowy do tarasu", (6700, -13000, 1750), (7000, -9800, 500), 19, "dzien", None, 1.25, .95),
    "T1": ("Stały panel KB-3: włącznik KL25", (5450, -11100, 1480), (5920, -9615, 1200), 40, "dzien", None, 1.2, .9),
    "W1": ("Półwysep z bokiem z konglomeratu", (7050, -9900, 1380), (4950, -11350, 620), 23, "dzien", None, 1.5, .6),
    "S1": ("Przejście do spiżarni i półki boczne", (5820, -11550, 1500), (5080, -9220, 1180), 23, "dzien", None, 1.0, 1.0),
    "U1": ("Moduł uniwersalny pod schodami", (9950, -11900, 1650), (8330, -9650, 520), 27, "dzien", None, 1.5, 1.15),
    "F1": ("Lodówka względem frontów", (5450, -11650, 1500), (4330, -9650, 1180), 27, "dzien", None, 1.2, .85),
    "L1": ("Stół i półwysep — lampy", (10300, -12800, 1450), (5600, -11300, 1150), 24, "dzien", None, 1.7, .7),
    "TAB": ("Ściana WC: klawisze przy wejściu z holu, tablet pod klimatyzatorem", (8350, -11250, 1480), (11525, -10560, 1400), 25, "dzien", None, 1.2, 1.1),
    "V07": ("Spiżarnia — strefa przy drzwiach (ściana płd.)", (5120, -7480, 1460), (4920, -8825, 1120), 17, "sztuczne", None, 1.35, 1.1),
})
BALANS.update(V07=4150)
TINTA.update(V07=-14)


_dekoracje2 = dekoracje


def dekoracje():
    """Jednostka W3 na ścianie WC (klimatyzacja.yaml: 798 × 245 × 299, oś y −10984, H 2350), bryła poglądowa."""
    _dekoracje2()
    mat = bpy.data.materials.new("W3")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.82, .82, .81, 1)
    ciem = bpy.data.materials.new("W3 wylot")
    ciem.use_nodes = True
    ciem.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.05, .05, .05, 1)
    for n, sx, sy, sz, x, z_, m, r in (("W3", .245, .798, .299, 11.4025, 2.35, mat, .035), ("W3 wylot", .10, .70, .012, 11.35, 2.205, ciem, .003)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, -10.984, z_))
        o = bpy.context.object
        o.name, o.scale = n, (sx, sy, sz)
        bpy.ops.object.transform_apply(scale=True)
        b = o.modifiers.new("faza", "BEVEL")
        b.width, b.segments = r, 5
        o.data.materials.append(m)
        for f in o.data.polygons:
            f.use_smooth = False


def trawertyn():
    """Ciepły spiek jak trawertyn: poziome, nieregularne pasma i drobne pory, satyna."""
    m = M("Ś9")
    g = m.poz((.6, .6, 5.5))
    n1 = m.n("ShaderNodeTexNoise")
    n1.inputs["Scale"].default_value, n1.inputs["Detail"].default_value, n1.inputs["Roughness"].default_value = 2.2, 8, .62
    m.l(g, n1.inputs["Vector"])
    k = m.rampa(n1.outputs["Fac"], [(.30, lin((198, 180, 156))), (.46, lin((216, 201, 180))), (.60, lin((224, 211, 193))), (.74, lin((206, 189, 166)))])
    b = m.bsdf(k, szorst=.42)
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


def dab_prosty(kod, d):
    """Okleina dębowa cięta prosto (ćwiartkowo), liście 16 cm w dobrym doborze: drobny pionowy prążek bez „płomieni”; rysunek ciągły przez poziome podziały."""
    m = M(kod)
    ge = m.n("ShaderNodeNewGeometry")
    r_ = m.n("ShaderNodeSeparateXYZ")
    m.l(ge.outputs["Position"], r_.inputs[0])
    u = m.n("ShaderNodeMath", operation="ADD")
    m.l(r_.outputs["X"], u.inputs[0])
    m.l(r_.outputs["Y"], u.inputs[1])

    def wek(sx, sz, dx=0.0):
        a, b, c = m.n("ShaderNodeMath", operation="MULTIPLY_ADD"), m.n("ShaderNodeMath", operation="MULTIPLY"), m.n("ShaderNodeCombineXYZ")
        m.l(u.outputs[0], a.inputs[0])
        a.inputs[1].default_value, a.inputs[2].default_value = sx, dx
        m.l(r_.outputs["Z"], b.inputs[0])
        b.inputs[1].default_value = sz
        m.l(a.outputs[0], c.inputs[0])
        m.l(b.outputs[0], c.inputs[1])
        return c.outputs[0]

    def szum_(sx, sz, det, dx=0.0):
        n = m.n("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 1.0, det, .6
        m.l(wek(sx, sz, dx), n.inputs["Vector"])
        return n.outputs["Fac"]
    slo, por, pas = szum_(95, .9, 5), szum_(620, 9, 3, 7.3), szum_(6.2, .12, 2, 31.0)
    x = m.n("ShaderNodeMath", operation="MULTIPLY_ADD")
    m.l(slo, x.inputs[0])
    m.l(pas, x.inputs[2])
    x.inputs[1].default_value = 1.15
    y = m.n("ShaderNodeMath", operation="MULTIPLY")
    m.l(x.outputs[0], y.inputs[0])
    y.inputs[1].default_value = .465
    k = m.rampa(y.outputs[0], [(.34, lin((158, 124, 87))), (.45, lin((181, 147, 108))), (.55, lin((195, 163, 125))), (.68, lin((208, 179, 143)))])
    p2 = m.rampa(por, [(.30, (.80, .78, .74)), (.46, (1, 1, 1)), (1, (1, 1, 1))])
    mx = m.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    mx.inputs[0].default_value = .8
    m.l(k, mx.inputs[6])
    m.l(p2, mx.inputs[7])
    b = m.bsdf(mx.outputs[2], szorst=.55, wyp=por, wyp_s=.12, wyp_d=.0004)
    m.l(b.outputs[0], m.out.inputs[0])
    return m.m


_material2 = material


def material(kod, d):
    if d.get("wzor") == "trawertyn":
        return trawertyn()
    return dab_prosty(kod, d) if kod == "F2" else _material2(kod, d)


_emisja2 = emisja


def emisja(mats, pora, scena_n=None, sn=None):
    _emisja2(mats, pora, scena_n, sn)
    p = info["sceny"].get(sn, {}).get("J1", 0) if pora == "wieczor" and sn else 0
    if "KLOSZ" in bpy.data.materials and p > 0:
        b = bpy.data.materials["KLOSZ"].node_tree.nodes.get("Principled BSDF") or next(n for n in bpy.data.materials["KLOSZ"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*temp(2400), 1), 0.55 * p


main()
