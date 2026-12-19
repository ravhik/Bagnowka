# -*- coding: utf-8 -*-
"""Szczegółowe modele wyposażenia do wizualizacji (Blender 5.2, Cycles) — gabinet 1.04 i kolejne pomieszczenia.

Wymiary z kart producentów (LEGO Technic 1:8, Bambu Lab P1S + AMS, TV 65″) lub oznaczone w gab_dane.py. Modele budowane
z siatek parametrycznych (przekroje nadwozi, gięte siatki, krzywe z fazą), nie z prostopadłościanów:
  auto_lego()   — nadwozie z przekrojów superelipsy wzdłuż osi auta (wygładzone), kabina przyciemniana, dach, dwukolorowe
                  malowanie (Bugatti), wloty boczne, skrzydła (Porsche, Koenigsegg), koła z oponą, felgą 5-ramienną i zaciskiem,
                  nadkola, światła, tabliczka LEGO;
  drukarka_p1s()— obudowa z ramą i szybami, stół z płytą PEI, głowica na prowadnicach węglowych, oświetlenie komory, wydruk, ekran;
  ams()         — korpus, przydymiona pokrywa, 4 szpule, diody podajników;
  tv()          — ekran w ramce 5 mm, obudowa z garbem elektroniki;
  fotel_ergo()  — podstawa aluminiowa 5-ramienna z kółkami podwójnymi, mechanizm, siedzisko, gięte oparcie siatkowe w ramie,
                  podparcie lędźwi, zagłówek, podłokietniki;
  klawiatura(), mysz(), laptop(), kubek(), notes(), stoliczek(), lozko(), szafka_nocna().
Jednostki wejściowe: mm (układ osi budynku)."""
import math

import bpy
import bmesh
from mathutils import Vector

import render_sypialnia as RS

MM = 0.001


# ====================================================================== narzędzia
def siatka(name, vs, fs, m, gladko=True, subsurf=0, uv=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v * MM for v in p) for p in vs], [], fs)
    me.validate()
    if uv is not None:
        ul = me.uv_layers.new()
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices):
                ul.data[li].uv = uv[vi]
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    if gladko:
        for p in me.polygons:
            p.use_smooth = True
    if subsurf:
        s = o.modifiers.new("Subsurf", "SUBSURF")
        s.levels = s.render_levels = subsurf
    return o


def _gladz(pk, u):
    """Interpolacja wartości z punktów kontrolnych [(u, v)] z łagodnym przejściem (smoothstep)."""
    if u <= pk[0][0]:
        return pk[0][1]
    for (a, va), (b, vb) in zip(pk[:-1], pk[1:]):
        if a <= u <= b:
            t = (u - a) / (b - a) if b > a else 0
            t = t * t * (3 - 2 * t)
            return va + (vb - va) * t
    return pk[-1][1]


def loft(name, sekcje, m, K=32, subsurf=1, n_dol=None):
    """Bryła z przekrojów: sekcje = [(y, cx, pół-szer., z dół, z góra, wykładnik superelipsy)]; przekrój w płaszczyźnie x–z."""
    vs, fs = [], []
    for y, cx, hw, zb, zt, n in sekcje:
        zm, hz = (zb + zt) / 2, (zt - zb) / 2
        for k in range(K):
            t = 2 * math.pi * k / K
            c, s = math.cos(t), math.sin(t)
            ne = n if s >= 0 or n_dol is None else n_dol
            x = cx + hw * math.copysign(abs(c) ** (2 / ne), c)
            z = zm + hz * math.copysign(abs(s) ** (2 / ne), s)
            vs.append((x, y, z))
    S = len(sekcje)
    for i in range(S - 1):
        for k in range(K):
            a, b = i * K + k, i * K + (k + 1) % K
            fs.append((a, a + K, b + K, b))
    fs.append(tuple(range(K - 1, -1, -1)))
    fs.append(tuple(range((S - 1) * K, S * K)))
    return siatka(name, vs, fs, m, subsurf=subsurf)


def walec_os(name, p0, p1, r, m, seg=32):
    """Walec między punktami p0 i p1 [mm]."""
    a, b = Vector(p0) * MM, Vector(p1) * MM
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r * MM, depth=d.length, location=(a + b) / 2)
    o = bpy.context.active_object
    o.name = name
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def torus(name, c, R, r, os_, m, seg=48, seg2=16):
    bpy.ops.mesh.primitive_torus_add(major_radius=R * MM, minor_radius=r * MM, major_segments=seg, minor_segments=seg2, location=tuple(v * MM for v in c))
    o = bpy.context.active_object
    o.name = name
    if os_ == "x":
        o.rotation_euler = (0, math.radians(90), 0)
    elif os_ == "y":
        o.rotation_euler = (math.radians(90), 0, 0)
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def krzywa(name, pts, gr, m, zamk=True):
    """Rura po łamanej (rama oparcia, ramiona) — krzywa z fazą."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.fill_mode = "3D", gr * MM, 4, "FULL"
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (p[0] * MM, p[1] * MM, p[2] * MM, 1)
    sp.use_cyclic_u = zamk
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def kostka(name, b, m, bevel=1.5, seg=2):
    return RS.box(name, b, m, bevel=bevel, seg=seg)


# ====================================================================== materiały dodatkowe
def materialy_modeli():
    M = {}
    M["guma"] = RS.lakier("Opona guma", "18191B", .75, ziarno=.03)
    M["felga_srebro"] = RS.metal("Felga srebrna", "C7C9CC", .25)
    M["felga_zloto"] = RS.metal("Felga złota (Sián)", "C9A24E", .28)
    M["felga_czarna"] = RS.metal("Felga czarna", "2A2B2E", .35, .6)
    M["zacisk_cz"] = RS.lakier("Zacisk czerwony", "B3141B", .35)
    M["zacisk_zl"] = RS.lakier("Zacisk żółty", "E3B51E", .35)
    M["szyba_auta"] = RS.lakier("Szyba auta", "101215", .08, powl=1.0, ziarno=0)
    M["czern_lego"] = RS.lakier("LEGO czarny", "1B1C1E", .35, powl=.3)
    M["swiatlo_p"] = RS.emisja("Światło przednie", (1.0, .97, .9), 1.2)
    M["swiatlo_t"] = RS.emisja("Światło tylne", (1.0, .05, .03), 1.0)
    M["pei"] = RS.lakier("Płyta PEI", "8E6B3E", .65, ziarno=.06)
    M["weglowy"] = RS.lakier("Pręt węglowy", "1E1F21", .3, powl=.5)
    M["korpus_p1s"] = RS.lakier("P1S korpus", "26282B", .42)
    M["rama_p1s"] = RS.metal("P1S rama", "3A3C40", .4, .5)
    M["ams_szary"] = RS.lakier("AMS korpus", "9A9DA1", .38)
    M["led_biale"] = RS.emisja("LED biały", (1, 1, 1), 4.0)
    M["led_zielone"] = RS.emisja("LED zielony", (.3, 1, .4), 3.0)
    M["ekran_ui"] = RS.emisja("Ekran UI", (.20, .38, .75), .35)
    M["szklo_p1s"] = szklo_jasne("Szkło P1S", (.55, .56, .58), .25)
    M["szklo_ams"] = szklo_jasne("Pokrywa AMS", (.72, .72, .74), .25)
    M["klawiatura"] = klaw_mat("Klawiatura", 23, 6)
    M["klaw_lap"] = klaw_mat("Klawiatura laptopa", 15, 6, tlo="9EA1A5", klawisz="2A2B2E")
    M["trawertyn"] = trawertyn()
    M["siatka_ergo"] = siatka_mat()
    M["plastik_cz"] = RS.lakier("Plastik czarny mat", "1C1D1F", .55)
    M["chrom"] = RS.metal("Chrom", "D9DBDD", .12)
    M["ceramika_b"] = RS.lakier("Ceramika biała", "EEECE7", .35, powl=.4)
    M["notes"] = RS.tkanina("Okładka notesu", "3E4A44", sheen=.1, skala=900, wyp=.3)
    return M


def klaw_mat(nazwa, kol, wier, tlo="141517", klawisz="2B2D31"):
    """Klawisze z tekstury cegieł na współrzędnych Generated (górna płaszczyzna bryły)."""
    m = RS.M(nazwa)
    tc, sx, cx, br = m.n("ShaderNodeTexCoord"), m.n("ShaderNodeSeparateXYZ"), m.n("ShaderNodeCombineXYZ"), m.n("ShaderNodeTexBrick")
    m.l(tc.outputs["Generated"], sx.inputs[0])
    m.l(sx.outputs[0], cx.inputs[0])
    m.l(sx.outputs[1], cx.inputs[1])
    m.l(cx.outputs[0], br.inputs["Vector"])
    br.offset, br.squash = 0.0, 1.0
    for k, v in (("Scale", 1.0), ("Brick Width", 1 / kol), ("Row Height", 1 / wier), ("Mortar Size", .012), ("Mortar Smooth", .3)):
        br.inputs[k].default_value = v
    br.inputs["Color1"].default_value = br.inputs["Color2"].default_value = (*RS.lin(klawisz), 1)
    br.inputs["Mortar"].default_value = (*RS.lin(tlo), 1)
    m.bsdf(br.outputs["Color"], szorst=.5, wyp=br.outputs["Fac"], wyp_s=.4, wyp_d=.0015)
    return m.m


def szklo_jasne(nazwa, kol, odbicie):
    """Szkło lekko przydymione (drzwiczki P1S, pokrywa AMS): przezierne, z odbiciem wg Fresnela."""
    m = RS.M(nazwa)
    g, t, x, lw = m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeMixShader"), m.n("ShaderNodeLayerWeight")
    g.inputs["Roughness"].default_value = .04
    t.inputs[0].default_value = (*kol, 1)
    lw.inputs[0].default_value = odbicie
    m.l(lw.outputs["Fresnel"], x.inputs[0])
    m.l(t.outputs[0], x.inputs[1])
    m.l(g.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def trawertyn():
    """Trawertyn Ś9: pasma wzdłuż jednej osi, drobne pory (Voronoi), półmat."""
    m = RS.M("Trawertyn Ś9")
    p = m.poz((2.5, 30, 30))
    k = m.rampa(m.szum(p, 3.0, 8, .65), [(.3, RS.lin("CDBBA0")), (.5, RS.lin("D9C8AE")), (.7, RS.lin("E2D4BD"))])
    vo = m.n("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 260
    m.l(m.poz(), vo.inputs["Vector"])
    por = m.rampa(vo.outputs["Distance"], [(.0, (.55, .5, .45)), (.12, (1, 1, 1))])
    k = m.mnoz(k, por, .6)
    m.bsdf(k, szorst=.45, wyp=vo.outputs["Distance"], wyp_s=.15, wyp_d=.0008)
    return m.m


def siatka_mat():
    """Siatka oparcia fotela: ciemna dzianina, częściowo przezierna (wzór oczek), lekki połysk włókien."""
    m = RS.M("Siatka fotela")
    tc = m.n("ShaderNodeTexCoord")
    ch = m.n("ShaderNodeTexChecker")
    ch.inputs["Scale"].default_value = 140
    m.l(tc.outputs["UV"], ch.inputs["Vector"])
    b = m.n("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (*RS.lin("24262A"), 1)
    b.inputs["Roughness"].default_value = .55
    b.inputs["Sheen Weight"].default_value = .3
    t, x, mx = m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeMixShader"), m.n("ShaderNodeMath", operation="MULTIPLY_ADD")
    mx.inputs[1].default_value, mx.inputs[2].default_value = .35, .05
    m.l(ch.outputs["Fac"], mx.inputs[0])
    m.l(mx.outputs[0], x.inputs[0])
    m.l(b.outputs[0], x.inputs[1])
    m.l(t.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


# ====================================================================== samochody LEGO Technic 1:8
PROFILE = {   # kształt: szerokość, dół, góra nadwozia; kabina (u od–do, szer., profil góry); wykładnik przekroju
    "bugatti": dict(w=[(0, .82), (.07, .95), (.2, 1.0), (.68, 1.0), (.86, .96), (1, .80)], zt=[(0, .52), (.05, .60), (.24, .64), (.34, .62), (.72, .56), (.90, .46), (1, .33)],
                    cab=(.30, .80, .70, [(.30, .60), (.42, .92), (.52, 1.0), (.63, .98), (.80, .57)]), n=3.0, felga="felga_srebro", zacisk="zacisk_cz"),
    "lambo": dict(w=[(0, .80), (.06, .95), (.2, 1.0), (.70, 1.0), (.88, .92), (1, .72)], zt=[(0, .52), (.05, .58), (.22, .62), (.34, .58), (.72, .50), (.92, .36), (1, .24)],
                  cab=(.32, .80, .66, [(.32, .56), (.44, .92), (.55, 1.0), (.64, .97), (.80, .50)]), n=3.4, felga="felga_zloto", zacisk="zacisk_zl"),
    "ferrari": dict(w=[(0, .82), (.07, .95), (.2, 1.0), (.70, 1.0), (.88, .94), (1, .76)], zt=[(0, .50), (.05, .58), (.24, .63), (.36, .60), (.72, .52), (.90, .42), (1, .30)],
                    cab=(.32, .80, .68, [(.32, .58), (.44, .93), (.54, 1.0), (.64, .97), (.80, .54)]), n=3.4, felga="felga_srebro", zacisk="zacisk_zl"),
    "mclaren": dict(w=[(0, .78), (.06, .94), (.2, 1.0), (.70, 1.0), (.88, .93), (1, .74)], zt=[(0, .54), (.05, .60), (.22, .62), (.36, .58), (.72, .52), (.90, .40), (1, .28)],
                    cab=(.30, .82, .64, [(.30, .57), (.44, .94), (.56, 1.0), (.66, .96), (.82, .52)]), n=3.2, felga="felga_czarna", zacisk="zacisk_cz"),
    "porsche": dict(w=[(0, .86), (.08, .97), (.2, 1.0), (.75, 1.0), (.90, .95), (1, .82)], zt=[(0, .48), (.06, .56), (.20, .60), (.60, .58), (.84, .52), (1, .34)],
                    cab=(.16, .70, .72, [(.16, .57), (.36, .95), (.50, 1.0), (.58, .98), (.70, .55)]), n=3.2, felga="felga_srebro", zacisk="zacisk_zl", skrzydlo=.86),
    "koenigsegg": dict(w=[(0, .80), (.06, .95), (.2, 1.0), (.70, 1.0), (.88, .93), (1, .76)], zt=[(0, .52), (.05, .60), (.24, .64), (.36, .60), (.72, .52), (.90, .40), (1, .28)],
                       cab=(.32, .80, .66, [(.32, .58), (.44, .94), (.56, 1.0), (.65, .97), (.80, .52)]), n=3.4, felga="felga_czarna", zacisk="zacisk_cz", skrzydlo=.82),
}


def auto_lego(M, Mm, nm, b, kol):
    """Model LEGO Technic 1:8 w obrysie b (długość wzdłuż y, przód na +y)."""
    x0, y0, z0, x1, y1, z1 = b
    L, W, Hh = y1 - y0, x1 - x0, z1 - z0
    xc = (x0 + x1) / 2
    P = PROFILE[kol]
    rk = min(.155 * L, .33 * Hh)
    zw = z0 + rk
    uk = (.19, .80) if kol != "porsche" else (.20, .83)
    N = 34
    zb = lambda u: z0 + Hh * _gladz([(0, .18), (.05, .12), (.95, .12), (1, .17)], u)
    def zt_(u):                                                   # linia nadwozia + przetłoczenia błotników nad kołami (opona schowana)
        z = z0 + Hh * _gladz(P["zt"], u)
        for uw in uk:
            g = math.exp(-((u - uw) / .085) ** 2)
            z = max(z, z0 + (2 * rk + 9) * g + (z - z0) * (1 - g))
        return z
    sek = [(y0 + L * i / (N - 1), xc, W / 2 * _gladz(P["w"], i / (N - 1)), zb(i / (N - 1)), zt_(i / (N - 1)), P["n"]) for i in range(N)]
    korpusy = [loft(f"{nm}_nadwozie", sek, M[kol], K=40, subsurf=2, n_dol=6.0)]
    if kol == "bugatti":                                          # dwukolorowe: przód i „C” w ciemnym niebieskim
        sk = [s for s in sek if s[0] > y0 + .58 * L]
        korpusy.append(loft(f"{nm}_przod", [(y, cx, hw + 1.2, z_b - .5, z_t + 1.2, n) for y, cx, hw, z_b, z_t, n in sk], M["bugatti2"], K=40, subsurf=2, n_dol=6.0))
    u0, u1, cw, czt = P["cab"]
    Nc = 18
    sc = []
    for i in range(Nc):
        u = u0 + (u1 - u0) * i / (Nc - 1)
        zt_ = z0 + Hh * _gladz(czt, u)
        zb_ = z0 + Hh * _gladz(P["zt"], u) - 6
        sc.append((y0 + L * u, xc, W / 2 * cw * (1 - .25 * ((zt_ - zb_) / Hh)), zb_, max(zt_, zb_ + 2), 3.0))
    loft(f"{nm}_kabina", sc, M[kol], K=28, subsurf=1)              # kabina w kolorze nadwozia (dach, słupki) …
    pas = [(y, cx, hw + 1.0, z_b + 2, z_b + (z_t - z_b) * .84, 6.0) for y, cx, hw, z_b, z_t, n in sc[1:-1]]
    loft(f"{nm}_szyby", pas, Mm["szyba_auta"], K=28, subsurf=1)     # … i pas szyb (boczne + przednia), dach zostaje lakierowany
    for s in (-1, 1):                                             # wloty boczne (centralny silnik) i lusterka
        if kol != "porsche":
            kostka(f"{nm}_wlot{s}", (xc + s * W / 2 * .93 - 3, y0 + .30 * L, z0 + .26 * Hh, xc + s * W / 2 * .93 + 3, y0 + .42 * L, z0 + .48 * Hh), Mm["czern_lego"], bevel=2)
        kostka(f"{nm}_lusterko{s}", (xc + s * W / 2 * .80 - 10, y0 + .74 * L, z0 + .66 * Hh, xc + s * (W / 2 * .80 + 16), y0 + .74 * L + 14, z0 + .66 * Hh + 9), M[kol], bevel=2)
    if P.get("skrzydlo"):                                         # tylne skrzydło na wspornikach
        zs = z0 + Hh * P["skrzydlo"]
        kostka(f"{nm}_skrzydlo", (xc - W * .44, y0 + .015 * L, zs, xc + W * .44, y0 + .10 * L, zs + .05 * Hh), Mm["czern_lego"], bevel=2)
        for s in (-1, 1):
            kostka(f"{nm}_wspornik{s}", (xc + s * W * .25 - 4, y0 + .05 * L, z0 + Hh * .50, xc + s * W * .25 + 4, y0 + .08 * L, zs), Mm["czern_lego"], bevel=1)
    for s in (-1, 1):                                             # światła
        kostka(f"{nm}_lampa{s}", (xc + s * W * .30 - W * .09, y1 - .045 * L, z0 + .33 * Hh, xc + s * W * .30 + W * .09, y1 - .01 * L, z0 + .40 * Hh), Mm["swiatlo_p"], bevel=1)
    kostka(f"{nm}_tyl", (xc - W * .36, y0 + 2, z0 + .40 * Hh, xc + W * .36, y0 + 7, z0 + .46 * Hh), Mm["swiatlo_t"], bevel=1)
    kostka(f"{nm}_dyfuzor", (xc - W * .38, y0 - 2, z0 + .10 * Hh, xc + W * .38, y0 + .06 * L, z0 + .22 * Hh), Mm["czern_lego"], bevel=2)
    tw = W * .16
    for u in uk:                                                  # nadkola: wycięcia boolowskie tylko z boków (środek pełny — bez prześwitu)
        yc_ = y0 + u * L
        for s in (-1, 1):
            ct = walec_os(f"{nm}_ciecie{u}{s}", (xc + s * W * .18, yc_, zw), (xc + s * (W / 2 + 30), yc_, zw), rk + 5, Mm["czern_lego"], seg=48)
            ct.hide_render, ct.display_type = True, "WIRE"
            ct.visible_camera = ct.visible_shadow = False
            for kp in korpusy:
                bo = kp.modifiers.new(f"Nadkole{u}{s}", "BOOLEAN")
                bo.object, bo.operation, bo.solver = ct, "DIFFERENCE", "EXACT"
                try:
                    bo.material_mode = "TRANSFER"
                except Exception:
                    pass
    for u in uk:                                                  # koła: opona, felga 5-ramienna, zacisk
        yc_ = y0 + u * L
        for s in (-1, 1):
            xw = xc + s * (W / 2 - tw / 2 - 2)
            torus(f"{nm}_opona{u}{s}", (xw, yc_, zw), rk - tw * .32, tw * .45, "x", Mm["guma"], seg=48, seg2=14)
            walec_os(f"{nm}_oponaw{u}{s}", (xw - tw * .4, yc_, zw), (xw + tw * .4, yc_, zw), rk - tw * .3, Mm["guma"], seg=40)
            xf_ = xw + s * tw * .42
            walec_os(f"{nm}_felga{u}{s}", (xf_ - s * 3, yc_, zw), (xf_, yc_, zw), rk * .64, Mm[P["felga"]], seg=40)
            for j in range(5):
                a = 2 * math.pi * j / 5
                p0 = (xf_ + s * .5, yc_ + rk * .12 * math.cos(a), zw + rk * .12 * math.sin(a))
                p1 = (xf_ + s * .5, yc_ + rk * .60 * math.cos(a), zw + rk * .60 * math.sin(a))
                walec_os(f"{nm}_szprycha{u}{s}{j}", p0, p1, rk * .055, Mm[P["felga"]], seg=10)
            walec_os(f"{nm}_piasta{u}{s}", (xf_, yc_, zw), (xf_ + s * 3, yc_, zw), rk * .14, Mm["czern_lego"], seg=20)
            kostka(f"{nm}_zacisk{u}{s}", (xf_ - s * 9 - 3, yc_ - rk * .18, zw + rk * .28, xf_ - s * 9 + 3, yc_ + rk * .18, zw + rk * .52), Mm[P["zacisk"]], bevel=1)
    # tabliczka LEGO z naklejką (podstawka skośna) przed autem
    o = kostka(f"{nm}_tabliczka", (xc + W / 2 - 10, y1 - 40, z0 - 6, xc + W / 2 + 40, y1 + 40 if L > 400 else y1 + 10, z0 + 18), Mm["czern_lego"], bevel=1)
    return o


# ====================================================================== drukarka Bambu Lab P1S i AMS
def drukarka_p1s(M, Mm, b, druk=True):
    """P1S w obrysie b (front na +x): obudowa z panelami, rama frontu, drzwi szklane, pokrywa szklana, wnętrze."""
    x0, y0, z0, x1, y1, z1 = b
    S = Mm["korpus_p1s"]
    kostka("P1S_tyl", (x0, y0, z0, x0 + 12, y1, z1), S, bevel=3)
    kostka("P1S_bokL", (x0, y0, z0, x1, y0 + 14, z1), S, bevel=4)
    kostka("P1S_bokP", (x0, y1 - 14, z0, x1, y1, z1), S, bevel=4)
    kostka("P1S_dno", (x0, y0, z0, x1, y1, z0 + 40), S, bevel=3)
    kostka("P1S_gora_rama", (x0, y0, z1 - 22, x1, y1, z1), S, bevel=3)
    kostka("P1S_pokrywa", (x0 + 20, y0 + 20, z1 - 6, x1 - 20, y1 - 20, z1 + 1), Mm["szklo_p1s"], bevel=1)
    kostka("P1S_front_d", (x1 - 18, y0, z0, x1, y1, z0 + 58), Mm["rama_p1s"], bevel=3)
    kostka("P1S_front_g", (x1 - 18, y0, z1 - 40, x1, y1, z1), Mm["rama_p1s"], bevel=3)
    kostka("P1S_drzwi", (x1 - 8, y0 + 18, z0 + 60, x1 - 2, y1 - 18, z1 - 42), Mm["szklo_p1s"], bevel=2)
    kostka("P1S_klamka", (x1 - 2, y1 - 42, z0 + 170, x1 + 8, y1 - 32, z0 + 330), Mm["plastik_cz"], bevel=2)
    kostka("P1S_ekran", (x1 - .5, y0 + 26, z0 + 14, x1 + .5, y0 + 96, z0 + 46), Mm["ekran_ui"], bevel=0)
    for i, yy in enumerate((y0 + 110, y0 + 124)):
        kostka(f"P1S_przycisk{i}", (x1, yy - 4, z0 + 26, x1 + 2, yy + 4, z0 + 34), Mm["plastik_cz"], bevel=1)
    for xx in (x0 + 30, x1 - 40):
        for yy in (y0 + 30, y1 - 40):
            RS.walec(f"P1S_nozka{xx}{yy}", (xx + 5, yy + 5), 12, z0 - 4, z0, Mm["guma"], seg=16)
    # wnętrze: stół, płyta PEI, prowadnice, głowica, wydruk, oświetlenie komory
    yc = (y0 + y1) / 2
    kostka("P1S_stol", (x0 + 50, yc - 140, z0 + 112, x0 + 330, yc + 140, z0 + 122), Mm["plastik_cz"], bevel=2)
    kostka("P1S_pei", (x0 + 62, yc - 128, z0 + 122, x0 + 318, yc + 128, z0 + 125), Mm["pei"], bevel=1)
    for yy in (y0 + 24, y1 - 24):                                 # prowadnice Y (tył–przód) i pręty węglowe X
        walec_os(f"P1S_Y{yy}", (x0 + 20, yy, z1 - 60), (x1 - 22, yy, z1 - 60), 5, Mm["chrom"], seg=14)
    xg = x0 + 190
    for dz in (-12, 12):
        walec_os(f"P1S_X{dz}", (xg, y0 + 24, z1 - 60 + dz), (xg, y1 - 24, z1 - 60 + dz), 4, Mm["weglowy"], seg=14)
    kostka("P1S_glowica", (xg - 32, yc - 32, z1 - 140, xg + 34, yc + 32, z1 - 44), Mm["plastik_cz"], bevel=6)
    kostka("P1S_glowica_front", (xg + 34, yc - 28, z1 - 132, xg + 37, yc + 28, z1 - 52), Mm["rama_p1s"], bevel=2)
    kostka("P1S_dysza", (xg - 6, yc - 6, z1 - 160, xg + 6, yc + 6, z1 - 140), Mm["chrom"], bevel=1)
    if druk:
        o = kostka("P1S_wydruk", (x0 + 150, yc - 40, z0 + 125, x0 + 230, yc + 45, z0 + 190), M["spula3"], bevel=10, seg=4)
        kostka("P1S_wydruk2", (x0 + 160, yc - 20, z0 + 190, x0 + 205, yc + 25, z0 + 228), M["spula3"], bevel=8, seg=4)
    kostka("P1S_led", (x1 - 30, y0 + 30, z1 - 26, x1 - 24, y1 - 30, z1 - 23), Mm["led_biale"] if druk else Mm["plastik_cz"], bevel=0)


def ams(M, Mm, b):
    """AMS w obrysie b (front na +x): korpus, przydymiona pokrywa, 4 szpule (osie przód–tył), diody."""
    x0, y0, z0, x1, y1, z1 = b
    kostka("AMS_korpus", (x0, y0, z0, x1, y1, z0 + 110), Mm["ams_szary"], bevel=8, seg=3)
    kostka("AMS_front", (x1 - 6, y0 + 10, z0 + 10, x1, y1 - 10, z0 + 100), Mm["ams_szary"], bevel=4)
    o = kostka("AMS_pokrywa", (x0 + 4, y0 + 4, z0 + 110, x1 - 4, y1 - 4, z1), Mm["szklo_ams"], bevel=20, seg=4)
    for i in range(4):
        yy = y0 + 46 + i * (y1 - y0 - 92) / 3
        walec_os(f"AMS_szpula{i}", (x0 + 40, yy, z0 + 112), (x1 - 40, yy, z0 + 112), 98, M[f"spula{i + 1}"], seg=40)
        walec_os(f"AMS_kolnierz{i}a", (x0 + 36, yy, z0 + 112), (x0 + 40, yy, z0 + 112), 100, Mm["plastik_cz"], seg=40)
        walec_os(f"AMS_kolnierz{i}b", (x1 - 40, yy, z0 + 112), (x1 - 36, yy, z0 + 112), 100, Mm["plastik_cz"], seg=40)
        kostka(f"AMS_led{i}", (x1, yy - 6, z0 + 70, x1 + 1, yy + 6, z0 + 76), Mm["led_zielone"], bevel=0)
        kostka(f"AMS_przycisk{i}", (x1, yy - 10, z0 + 40, x1 + 2, yy + 10, z0 + 54), Mm["plastik_cz"], bevel=1)


# ====================================================================== TV 65″
def tv(M, Mm, b, ekran):
    """TV w obrysie b (ekran na +x): szkło ekranu, rama 5 mm, obudowa z garbem elektroniki w dolnej części."""
    x0, y0, z0, x1, y1, z1 = b
    kostka("TV_rama", (x1 - 12, y0, z0, x1 - 2, y1, z1), Mm["felga_czarna"], bevel=2)
    kostka("TV_ekran", (x1 - 2, y0 + 5, z0 + 5, x1, y1 - 5, z1 - 5), ekran, bevel=0)
    kostka("TV_plecy", (x0 + 10, y0 + 15, z0 + 15, x1 - 12, y1 - 15, z1 - 15), Mm["plastik_cz"], bevel=4)
    kostka("TV_garb", (x0, y0 + 300, z0 + 60, x0 + 12, y1 - 300, z0 + 420), Mm["plastik_cz"], bevel=4)


# ====================================================================== fotel ergonomiczny
def fotel_ergo(M, Mm, cx, cy, obrot=0.0):
    """Fotel przodem na +y (do biurka)."""
    al, cz = Mm["felga_srebro"], Mm["plastik_cz"]
    for i in range(5):                                            # ramiona podstawy: zwężające się, aluminium
        a = math.radians(90 + 72 * i) + obrot
        ca, sa = math.cos(a), math.sin(a)
        pr = lambda r_, d: (cx + r_ * ca - d * sa, cy + r_ * sa + d * ca)
        vs = []
        for r_, w_, zb_, zt_ in ((40, 24, 78, 108), (320, 15, 62, 80)):
            for d in (-w_, w_):
                px, py = pr(r_, d)
                vs += [(px, py, zb_), (px, py, zt_)]
        fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)]
        o = siatka(f"KRZ_ramie{i}", vs, fs, al, gladko=False)
        bv = o.modifiers.new("Bevel", "BEVEL")
        bv.width, bv.segments = .004, 3
        px, py = pr(330, 0)                                       # kółko podwójne z osłoną
        kostka(f"KRZ_oslona{i}", (px - 22, py - 22, 34, px + 22, py + 22, 66), cz, bevel=8)
        for d in (-10, 10):
            qx, qy = px - d * sa, py + d * ca
            walec_os(f"KRZ_kolko{i}{d}", (qx - 6 * ca, qy - 6 * sa, 26), (qx + 6 * ca, qy + 6 * sa, 26), 26, cz, seg=24)
    walec_os("KRZ_kolumna", (cx, cy, 100), (cx, cy, 300), 27, cz, seg=32)
    walec_os("KRZ_tlok", (cx, cy, 300), (cx, cy, 440), 17, Mm["chrom"], seg=24)
    kostka("KRZ_mechanizm", (cx - 120, cy - 110, 430, cx + 120, cy + 120, 478), cz, bevel=10)
    kostka("KRZ_skorupa", (cx - 245, cy - 225, 470, cx + 245, cy + 245, 500), cz, bevel=12)
    RS.miekki("KRZ_siedzisko", (cx - 240, cy - 220, 494, cx + 240, cy + 250, 566), M["siatka"], r=34, seg=6, subsurf=1)
    # oparcie: gięta siatka w ramie (promień 650, odchylenie 9°, wybrzuszenie lędźwiowe)
    R, wb, zb_, zt_ = 650, 230, 610, 1190
    nu, nv = 16, 18
    vs, uv = [], []
    yb = lambda u, z: cy - 300 + (R - math.sqrt(R * R - u * u)) - (z - zb_) * math.tan(math.radians(9)) + 16 * math.sin(math.pi * min(1, (z - zb_) / 380))
    for j in range(nv + 1):
        z = zb_ + (zt_ - zb_) * j / nv
        w = wb * (1 - .10 * (j / nv) ** 2)
        for i in range(nu + 1):
            u = -w + 2 * w * i / nu
            vs.append((cx + u, yb(u, z), z))
            uv.append((i / nu * 3, j / nv * 4))
    fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    siatka("KRZ_oparcie", vs, fs, Mm["siatka_ergo"], uv=uv)
    rama = [vs[j * (nu + 1)] for j in range(nv + 1)] + [vs[nv * (nu + 1) + i] for i in range(nu + 1)] + \
           [vs[j * (nu + 1) + nu] for j in range(nv, -1, -1)] + [vs[i] for i in range(nu, -1, -1)]
    krzywa("KRZ_rama", rama, 11, cz)
    lv = [(cx + u, yb(u, z) + 8, z) for z in (740, 860) for u in (-190, -95, 0, 95, 190)]
    siatka("KRZ_ledzwie", lv, [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8)], M["siatka"], subsurf=2)
    kostka("KRZ_kregoslup", (cx - 24, cy - 340, 470, cx + 24, cy - 300, 720), cz, bevel=8)
    zg = [(cx + u, yb(u, 1190) - 18, z) for z in (1235, 1340) for u in (-140, -70, 0, 70, 140)]
    siatka("KRZ_zaglowek", zg, [(0, 1, 6, 5), (1, 2, 7, 6), (2, 3, 8, 7), (3, 4, 9, 8)], Mm["siatka_ergo"], subsurf=1)
    krzywa("KRZ_zaglowek_rama", [zg[0], zg[4], zg[9], zg[5]], 9, cz)
    kostka("KRZ_zaglowek_wsp", (cx - 15, yb(0, 1150) - 30, 1150, cx + 15, yb(0, 1150) - 14, 1240), cz, bevel=5)
    for s in (-1, 1):                                             # podłokietniki 4D
        kostka(f"KRZ_podl_slup{s}", (cx + s * 255 - 14, cy - 120, 478, cx + s * 255 + 14, cy - 70, 690), cz, bevel=6)
        kostka(f"KRZ_podl_lacz{s}", (cx + s * 120, cy - 110, 450, cx + s * 260, cy - 80, 474), cz, bevel=4)
        RS.miekki(f"KRZ_podl{s}", (cx + s * 255 - 42, cy - 210, 690, cx + s * 255 + 42, cy + 60, 722), M["siatka"], r=13, seg=4)


# ====================================================================== drobne sprzęty i meble
def klawiatura(M, Mm, b):
    x0, y0, z0, x1, y1, z1 = b
    kostka("KLW_obudowa", (x0, y0, z0, x1, y1, z0 + 14), Mm["felga_czarna"], bevel=3)
    kostka("KLW_klawisze", (x0 + 8, y0 + 8, z0 + 14, x1 - 8, y1 - 8, z0 + 20), Mm["klawiatura"], bevel=1)


def mysz(M, Mm, b):
    x0, y0, z0, x1, y1, z1 = b
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=((x0 + x1) / 2 * MM, (y0 + y1) / 2 * MM, z0 * MM))
    o = bpy.context.active_object
    o.name = "MYS"
    o.scale = ((x1 - x0) / 2 * MM, (y1 - y0) / 2 * MM, (z1 - z0) * MM)
    for p in o.data.polygons:
        p.use_smooth = True
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 0], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.append(Mm["plastik_cz"])


def laptop(M, Mm, b, ekran_m, ekran_fn):
    x0, y0, z0, x1, y1, z1 = b
    for s_ in (x0 + 40, x1 - 46):
        kostka(f"LAP_podst{s_}", (s_, y0 + 20, z0 - 110, s_ + 6, y1 - 10, z0 - 15), M["alu"], bevel=1)
    kostka("LAP_baza", (x0, y0, z0 - 15, x1, y1 - 10, z0), M["alu"], bevel=4)
    kostka("LAP_klawisze", (x0 + 25, y0 + 70, z0, x1 - 25, y1 - 30, z0 + .8), Mm["klaw_lap"], bevel=0)
    kostka("LAP_gladzik", (x0 + 100, y0 + 12, z0, x1 - 100, y0 + 62, z0 + .5), RS.lakier("Gładzik", "B9BCBF", .3), bevel=0)
    kostka("LAP_ekran_tyl", (x0, y1 - 10, z0, x1, y1, z1), M["alu"], bevel=3)
    ekran_fn("LAP_ekran", x0 + 10, x1 - 10, y1 - 11, z0 + 12, z1 - 10, ekran_m)


def kubek(M, Mm, cx, cy, z0):
    o = RS.walec("Kubek", (cx, cy), 42, z0, z0 + 95, Mm["ceramika_b"], seg=40)
    torus("Kubek_ucho", (cx + 50, cy, z0 + 50), 22, 6, "y", Mm["ceramika_b"], seg=24, seg2=10)
    RS.walec("Kubek_kawa", (cx, cy), 37, z0 + 80, z0 + 82, RS.lakier("Kawa", "2B1A10", .1, powl=1.0), seg=32)
    return o


def notes(M, Mm, b):
    x0, y0, z0, x1, y1, z1 = b
    kostka("Notes", (x0, y0, z0, x1, y1, z1), Mm["notes"], bevel=2)
    kostka("Notes_kartki", (x0 + 2, y0 + 3, z0 + 2, x1 - 4, y1 - 3, z1 - 2), M["passe"], bevel=0)
    walec_os("Dlugopis", (x1 - 20, y0 - 10, z1 + 5), (x1 - 40, y1 + 10, z1 + 5), 4.5, Mm["plastik_cz"], seg=12)


def kwiatek(M, Mm, cx, cy, z0, wys=430, seed=7):
    """Pilea peperomioides w matowej doniczce ceramicznej Ø 140: łodyga, ok. 22 liście tarczowate na ogonkach (spirala złotego kąta),
    liście lekko wypukłe (siatka pierścieniowa), niższe większe i na dłuższych ogonkach."""
    import random
    rnd = random.Random(seed)
    o = RS.walec("KWI_donica", (cx, cy), 70, z0, z0 + 125, Mm["ceramika_b"], seg=48)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments = .004, 3
    RS.walec("KWI_ziemia", (cx, cy), 63, z0 + 100, z0 + 113, M["ziemia"], seg=32)
    zb, zt = z0 + 105, z0 + wys - 45
    walec_os("KWI_lodyga", (cx, cy, zb), (cx + 8, cy - 5, zt), 5, M["lodyga"], seg=10)
    vs, fs = [], []
    n, R, S = 22, 4, 16
    for i in range(n):
        t = i / (n - 1)
        h = zb + 45 + (zt - zb - 45) * t ** .8
        f = (h - zb) / (zt - zb)
        ps = Vector((cx + 8 * f, cy - 5 * f, h))
        ang = i * 2.39996 + rnd.uniform(-.25, .25)
        d = Vector((math.cos(ang), math.sin(ang), .25 + .6 * t)).normalized()
        p1 = ps + d * (75 + 85 * (1 - t) + rnd.uniform(-12, 12))
        walec_os(f"KWI_og{i}", tuple(ps), tuple(p1), 1.6, M["lodyga"], seg=6)
        r = 26 + 22 * (1 - t) + rnd.uniform(-5, 5)
        nrm = Vector((math.cos(ang) * (.55 - .3 * t), math.sin(ang) * (.55 - .3 * t), 1)).normalized()
        u = nrm.cross(Vector((0, 0, 1))).normalized() if abs(nrm.z) < .999 else Vector((1, 0, 0))
        v = nrm.cross(u)
        b0 = len(vs)
        vs.append(tuple(p1 + nrm * 3))
        for a_ in range(1, R + 1):
            rr = r * a_ / R
            for k in range(S):
                th = 2 * math.pi * k / S
                q = p1 + u * (rr * math.cos(th)) + v * (rr * math.sin(th)) + nrm * (3 - 5 * (rr / r) ** 2)
                vs.append(tuple(q))
        for k in range(S):
            fs.append((b0, b0 + 1 + k, b0 + 1 + (k + 1) % S))
        for a_ in range(R - 1):
            r0, r1 = b0 + 1 + a_ * S, b0 + 1 + (a_ + 1) * S
            for k in range(S):
                fs.append((r0 + k, r1 + k, r1 + (k + 1) % S, r0 + (k + 1) % S))
    siatka("KWI_liscie", vs, fs, M["lisc"], subsurf=1)


def stoliczek(M, Mm, cx, cy, r, h):
    RS.walec("STO_podstawa", (cx, cy), r * .72, 0, 12, Mm["felga_czarna"], seg=56)
    RS.walec("STO_kolumna", (cx, cy), 20, 12, h - 18, Mm["felga_czarna"], seg=32)
    o = RS.walec("STO_blat", (cx, cy), r, h - 18, h, Mm["trawertyn"], seg=72)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments = .003, 3
    RS.walec("STO_podkladka", (cx, cy), 60, h - 26, h - 18, Mm["felga_czarna"], seg=32)


def lozko(M, Mm, b, zag):
    """Łóżko 140 × 200 tapicerowane: rama, materac, kołdra, poduszki, narzuta; zagłówek z pionowymi pikowaniami (ściana wsch.)."""
    x0, y0, z0, x1, y1, z1 = b
    RS.miekki("LOZ_rama", (x0, y0, 80, x1, y1, 320), M["welur"], r=22, seg=4)
    for xx in (x0 + 60, x1 - 90):
        for yy in (y0 + 60, y1 - 90):
            RS.walec(f"LOZ_noga{xx}{yy}", (xx + 15, yy + 15), 14, 0, 80, M["czarny"], seg=16)
    RS.miekki("LOZ_materac", (x0 + 25, y0 + 25, 320, x1 - 20, y1 - 25, 520), M["posciel"], r=45, seg=6)
    RS.plachta("LOZ_koldra", M["posciel"], x0 + 40, x1 - 520, y0 + 40, y1 - 40, 548, 360, zwis=60, gr=30, fala=(320, 6), puch=9, seed=4)
    RS.plachta("LOZ_narzuta", M["len"], x0 + 40, x0 + 620, y0 + 35, y1 - 35, 575, 380, zwis=70, gr=7, fala=(300, 8), puch=3, seed=7)
    ym = (y0 + y1) / 2
    for k, yp in enumerate((ym - 340, ym + 340)):
        o = RS.miekki(f"LOZ_pod{k}", (x1 - 560, yp - 320, 530, x1 - 140, yp + 320, 700), M["poszewka"], r=95, seg=6, subsurf=1, disp=.010, disp_skala=.12)
        o.rotation_euler = (0, math.radians(18), 0)
    zx0, zy0, _, zx1, zy1, zz1 = zag
    n = 5
    for i in range(n):
        ya = zy0 + (zy1 - zy0) * i / n
        RS.miekki(f"LOZ_zag{i}", (zx0, ya + 2, 300, zx1, ya + (zy1 - zy0) / n - 2, zz1), M["welur"], r=30, seg=6)


def szafka_nocna(M, Mm, b):
    x0, y0, z0, x1, y1, z1 = b
    for xx in (x0 + 30, x1 - 50):
        for yy in (y0 + 30, y1 - 50):
            RS.walec(f"SZN_noga{xx}{yy}", (xx + 10, yy + 10), 10, 0, z0, M["czarny"], seg=16)
    kostka("SZN_korpus", (x0 + 19, y0, z0, x1, y1, z1), M["kaszmir"], bevel=2)
    kostka("SZN_wneka", (x0 + 1, y0 + 18, z0 + 18, x0 + 19, y1 - 18, z0 + 170), M["antracyt"], bevel=0)
    kostka("SZN_szuflada", (x0, y0 + 1.5, z0 + 175, x0 + 19, y1 - 1.5, z1 - 2), M["kaszmir"], bevel=1)


# ====================================================================== osprzęt Simon 55 Line (gab_dane.RAMKI, rev. 4)
_WYJ = {"S": ((-1, 0), (0, 1)), "N": ((1, 0), (0, -1)), "E": ((0, -1), (-1, 0)), "W": ((0, 1), (1, 0))}   # ściana: (prawo patrzącego, od ściany)


def _macierz(sc, x, y, h):
    """Układ lokalny ramki: x — w prawo (patrząc na ścianę), y — w górę, z — od ściany do pokoju; początek w środku ramki na licu [mm]."""
    from mathutils import Matrix
    (px, py), (nx, ny) = _WYJ[sc]
    return Matrix(((px, 0, nx, x * MM), (py, 0, ny, y * MM), (0, 1, 0, h * MM), (0, 0, 0, 1)))


def _zaokr(w, h, r, n=6):
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cy + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def plytka(name, T, c, w, h, d0, d1, m, r=3.0, faza=.8, otwory=()):
    """Płytka o zaokrąglonych narożach z miękką krawędzią czołową; otwory — [(cx, cy, szer., wys., promień, od d)] wycinane na wylot lub do d."""
    ring = []
    for d, ins in ((d0, 0), (d1 - faza, 0), (d1 - faza * .3, faza * .3), (d1, faza)):
        ring.append([(c[0] + x, c[1] + y, d) for x, y in _zaokr(w - 2 * ins, h - 2 * ins, max(r - ins, .3))])
    k = len(ring[0])
    vs = [v for q in ring for v in q]
    fs = [tuple(range(k))[::-1], tuple(range(3 * k, 4 * k))]
    for j in range(3):
        fs += [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for i in range(k)]
    o = siatka(name, vs, fs, m, gladko=False)
    o.matrix_world = T
    for i, (cx, cy, sw, sh, sr, sd) in enumerate(otwory):
        pk = _zaokr(sw, sh, min(sr, sw / 2 - .01, sh / 2 - .01), 12)
        n = len(pk)
        t = siatka(f"{name}_wyc{i}", [(cx + x, cy + y, d) for d in (sd, d1 + 5) for x, y in pk],
                   [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(a, (a + 1) % n, n + (a + 1) % n, n + a) for a in range(n)], m, gladko=False)
        t.matrix_world = T
        t.hide_render, t.display_type = True, "WIRE"
        b = o.modifiers.new(f"Wyc{i}", "BOOLEAN")
        b.operation, b.object, b.solver = "DIFFERENCE", t, "EXACT"
    return o


def _plaski(name, T, pkt, d, m, gr=.06):
    """Nadruk / ciemne dno: wielokąt pkt [(x, y)] na głębokości d, grubość gr."""
    n = len(pkt)
    o = siatka(name, [(x, y, z) for z in (d, d + gr) for x, y in pkt],
               [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(a, (a + 1) % n, n + (a + 1) % n, n + a) for a in range(n)], m, gladko=False)
    o.matrix_world = T
    return o


def kabel_gladki(name, pts, gr, m):
    """Przewód przez punkty [mm] — krzywa Beziera z automatycznymi uchwytami."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", gr * MM, 4, 16
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for q, p in zip(sp.bezier_points, pts):
        q.co = tuple(v * MM for v in p)
        q.handle_left_type = q.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def osprzet(M, Mm, D, noc=False, ukryte=False):
    """Wszystkie ramki z gab_dane.RAMKI: płytka 90 × n, moduły 55 × 55 co 71 — klawisze z piktogramami, gniazda 2P+Z z bolcem (GN8 z USB-C),
    2 × RJ45, czujniki, oprawa nocna."""
    os_m, ciemny = M["osprzet"], Mm["czern_lego"]
    nadruk = RS.lakier("Nadruk klawiszy", "4A4642", .6, ziarno=0)
    mat_b = RS.lakier("Dyfuzor oprawy nocnej", "F3EEE4", .35, ziarno=0)
    for rid, sc, oska, h, mod, wid, _ in D.RAMKI:
        if not wid and not ukryte:
            continue
        ax, lico, s = D.SCIANA[sc]
        x, y = (oska, lico) if ax == "x" else (lico, oska)
        T = _macierz(sc, x, y, h)
        n = len(mod)
        cu = [((i - (n - 1) / 2) * D.MODUL) for i in range(n)]
        plytka(rid, T, (0, 0), D.RAMKA_SZER[n], D.RAMKA_H, 0, D.RAMKA_GL, os_m, r=4, faza=1.4, otwory=[(u, 0, 56, 56, 2.5, 1.2) for u in cu])
        for i, (pid, u) in enumerate(zip(mod, cu)):
            nm = f"{rid}_{i}_{pid}"
            _plaski(nm + "_dno", T, [(u + a, b) for a, b in _zaokr(55.8, 55.8, 2.2)], 1.21, ciemny)
            if pid in D.KLAWISZE:
                (ko, wi), kl = D.KLAWISZE[pid]
                kw, kh = (55 - .8 * (ko - 1)) / ko, (55 - .8 * (wi - 1)) / wi
                for j, q in enumerate(kl):
                    cx, cy = u - 27.5 + kw / 2 + (j % ko) * (kw + .8), 27.5 - kh / 2 - (j // ko) * (kh + .8)
                    plytka(f"{nm}_k{j}", T, (cx, cy), kw, kh, 1.3, 9.4, os_m, r=1.6, faza=1.0)
                    dz = 2.6 if q[2] else 0
                    for p_, pg in enumerate(D.ikona(q[1])):
                        _plaski(f"{nm}_ik{j}_{p_}", T, [(cx + a, cy + dz + b) for a, b in pg], 9.4, nadruk)
                    if q[2]:
                        tx = bpy.data.curves.new(f"{nm}_t{j}", "FONT")
                        tx.body, tx.size, tx.align_x, tx.align_y, tx.extrude = q[2], 4.4 * MM, "CENTER", "CENTER", .00003
                        to = bpy.data.objects.new(f"{nm}_t{j}", tx)
                        bpy.context.collection.objects.link(to)
                        from mathutils import Matrix
                        to.matrix_world = T @ Matrix.Translation((cx * MM, (cy - 7.6) * MM, 9.45 * MM))
                        to.data.materials.append(nadruk)
            elif pid.startswith("GN"):
                usb = pid == "GN8"
                cy = 5.5 if usb else 0
                ot = [(u, cy, 39.4, 39.4, 19.7, 1.6)] + ([(u, -20.8, 9.4, 3.6, 1.8, 4.0)] if usb else [])
                plytka(nm, T, (u, 0), 55, 55, 1.3, 9.4, os_m, r=2.2, faza=.9, otwory=ot)
                for du in (-9.5, 9.5):
                    _plaski(f"{nm}_o{du}", T, [(u + du + a, cy + b) for a, b in _zaokr(5.2, 5.2, 2.59)], 1.62, ciemny)
                b = siatka(nm + "_bolec", [(u + 2.4 * math.cos(q) * w, cy + 10.5 + 2.4 * math.sin(q) * w, d) for d, w in ((1.6, 1), (8.0, 1), (9.2, .5))
                                          for q in (2 * math.pi * a / 20 for a in range(20))],
                           [tuple(range(40, 60))] + [(j * 20 + a, j * 20 + (a + 1) % 20, j * 20 + 20 + (a + 1) % 20, j * 20 + 20 + a) for j in range(2) for a in range(20)],
                           Mm["chrom"])
                b.matrix_world = T
                if usb:
                    _plaski(nm + "_usb", T, [(u + a, -20.8 + b_) for a, b_ in _zaokr(9.0, 3.2, 1.55)], 4.1, ciemny)
                    _plaski(nm + "_usbj", T, [(u + a, -20.8 + b_) for a, b_ in _zaokr(6.6, .9, .4)], 4.2, Mm["chrom"], .8)
                if pid == "GN8a":                                     # oznaczenie gniazda sterowanego — mały piktogram lampki
                    for p_, pg in enumerate(D.ikona("lampka")):
                        _plaski(f"{nm}_ik{p_}", T, [(u + 21.5 + a * .55, -21.5 + b_ * .55) for a, b_ in pg], 9.4, nadruk)
            elif pid.startswith("LAN"):
                plytka(nm, T, (u, 0), 55, 55, 1.3, 9.4, os_m, r=2.2, faza=.9, otwory=[(u + du, 0, 15, 13, .8, 3.0) for du in (-11, 11)])
                for du in (-11, 11):
                    _plaski(f"{nm}_rj{du}", T, [(u + du + a, b_) for a, b_ in _zaokr(14.6, 12.6, .6)], 3.05, ciemny)
                    for q in range(8):                                # styki
                        _plaski(f"{nm}_st{du}_{q}", T, [(u + du - 4.4 + q * 1.2 + a, 2.0 + b_) for a, b_ in ((0, 0), (.5, 0), (.5, 4), (0, 4))], 3.2, Mm["felga_zloto"], .4)
                _plaski(nm + "_pole", T, [(u + a, 15.5 + b_) for a, b_ in _zaokr(38, 6, 1)], 9.4, mat_b)
            elif pid == "LN01":
                plytka(nm, T, (u, 0), 55, 55, 1.3, 9.4, os_m, r=2.2, faza=.9, otwory=[(u, 0, 44, 44, 2, 4.0)])
                plytka(nm + "_dyf", T, (u, 0), 43.6, 43.6, 4.0, 8.2, M["led_nocny"] if noc else mat_b, r=2, faza=.6)
            else:                                                     # TS04 — zaślepka z mikroszczelinami, TH08 — kratka czujnika CO2
                sz = [(u + du, 0, 2.2, 20, 1.1, 5.0) for du in (-12, -6, 0, 6, 12)] if pid.startswith("TH") else [(u + du, -19, 10, 1.4, .7, 6.0) for du in (-6.5, 6.5)]
                plytka(nm, T, (u, 0), 55, 55, 1.3, 9.4, os_m, r=2.2, faza=.9, otwory=sz)
                for q, (a0, b0, w, hh, *_r) in enumerate(sz):
                    _plaski(f"{nm}_sz{q}", T, [(a0 + a, b0 + b_) for a, b_ in _zaokr(w - .2, hh - .2, .5)], 5.05 if pid.startswith("TH") else 6.05, ciemny)


def wtyczki_biurko(M, Mm, D, px, py):
    """Dwie wtyczki w GN7 (listwa w koszu, napęd biurka) i dwa przewody RJ45 — do prowadnicy kabli w (px, py), dalej w górę do kosza."""
    g = [q for q in D.moduly(D.ramka_punktu("GN7"))][:2]
    for i, (_, x, y, h) in enumerate(g):
        walec_os(f"WT_{i}", (x, y - 2, h), (x, y - 30, h), 18.6, M["czarny"], seg=40)
        walec_os(f"WT_{i}b", (x, y - 30, h), (x, y - 38, h), 13, M["czarny"], seg=32)
        kabel_gladki(f"WT_{i}k", [(x, y - 34, h - 12), (x - 4, y - 44, h - 60), (x - 30 - 20 * i, y - 62, h - 105 - 22 * i), (px + 22, py + 12, h - 70), (px + 4, py + 6, h + 60),
                                  (px, py, h + 200)], 3.6, M["czarny"])
    _, x, y, h = D.moduly(D.ramka_punktu("LAN01"))[0]
    for i, du in enumerate((-11, 11)):
        RS.box(f"RJ_{i}", (x + du - 5.8, y - 26, h - 4.5, x + du + 5.8, y - 4, h + 4), Mm["guma"], bevel=1)
        kabel_gladki(f"RJ_{i}k", [(x + du, y - 24, h), (x + du + 2, y - 48, h - 14), (x + du + 22, y - 66, h - 60 - 10 * i), (px - 14, py + 8, h - 40), (px - 8, py + 4, h + 70),
                                  (px - 6, py, h + 200)], 2.7, Mm["ams_szary"])


def klamka(M, Mm, x, y, z, w=1):
    """Klamka drzwi na okrągłej rozecie (czarny mat): rozeta Ø 52, szyjka, dźwignia 125 w kierunku w·x; y — lico skrzydła od strony pokoju (+y)."""
    walec_os("KLA_rozeta", (x, y, z), (x, y + 8, z), 26, M["czarny_sat"], seg=48)
    walec_os("KLA_szyjka", (x, y + 8, z), (x, y + 46, z), 9, M["czarny_sat"], seg=32)
    b = (min(x - 10 * w, x + 125 * w), y + 40, z - 9, max(x - 10 * w, x + 125 * w), y + 54, z + 9)
    kostka("KLA_dzwignia", b, M["czarny_sat"], bevel=3.5, seg=4)
    walec_os("KLA_rozeta2", (x, y, z - 90), (x, y + 8, z - 90), 26, M["czarny_sat"], seg=48)          # rozeta klucza / WC
