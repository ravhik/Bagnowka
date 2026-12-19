# -*- coding: utf-8 -*-
"""Wizualizacje gabinetu 1.04 — koncepcja 2026-12-19 (fotorealizm jak rev. 4 sypialni). Blender 5.2 LTS, Cycles GPU (CUDA).

Geometria wyłącznie z gab_dane.py (ta sama co rysunki cad_gabinet.py). Materiały, bryły, roślina, zasłona i światło dzienne — z silnika
render_sypialnia.py (fornir z porami, deski P3 1380 × 190 E–W, tkaniny z meszkiem, lakier supermat, HDRI CC0 dołączone do Blendera —
tło za oknem POGLĄDOWE). Modele samochodów LEGO, drukarki, fotela i monitora — uproszczone bryły w wymiarach z kart producentów.

Uruchomienie:  blender.exe -b --factory-startup -P render_gabinet.py -- [kadr ...] [--s próbki] [--w szerokość]
Wyniki: 02_Kondygnacje/01_Parter/1.04_Gabinet/02_wnetrze."""
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gab_dane as D  # noqa: E402
import render_modele as RMod  # noqa: E402
import render_sypialnia as RS  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "02_Kondygnacje" / "01_Parter" / "1.04_Gabinet" / "02_wnetrze"
MM = 0.001
XF = D.XW + D.WD


# ====================================================================== materiały
def ekran_kod(nazwa, jasnosc, panele=2, wiersze=52):
    """Ekran z edytorem kodu (ciemny motyw), z węzłów na UV: panele edytora, wiersze o losowej długości i wcięciu, przerwy między
    „znakami”, kolorowanie składni (szary, niebieski, pomarańczowy, zielony), pasek boczny z drzewem plików."""
    m = RS.M(nazwa)
    N = lambda t, **kw: m.n(t, **kw)

    def op(o, a, b=None):
        x = N("ShaderNodeMath", operation=o)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                m.l(v, x.inputs[i])
        return x.outputs[0]

    def wn(a, b, c=0.0):
        cx = N("ShaderNodeCombineXYZ")
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)):
                cx.inputs[i].default_value = v
            else:
                m.l(v, cx.inputs[i])
        w = N("ShaderNodeTexWhiteNoise")
        w.noise_dimensions = "3D"
        m.l(cx.outputs[0], w.inputs["Vector"])
        return w.outputs["Value"]
    tc, sx = N("ShaderNodeTexCoord"), N("ShaderNodeSeparateXYZ")
    m.l(tc.outputs["UV"], sx.inputs[0])
    u, v = sx.outputs[0], sx.outputs[1]
    up = op("MULTIPLY", u, panele)
    pane, ul = op("FLOOR", up), op("FRACT", up)
    vn = op("MULTIPLY", v, wiersze)
    row, fr = op("FLOOR", vn), op("FRACT", vn)
    r1, r2 = wn(row, pane, 1.0), wn(row, pane, 2.0)
    pusty = op("GREATER_THAN", r1, .18)                                   # ok. 18 % wierszy pustych
    wc = op("ADD", op("MULTIPLY", op("FLOOR", op("MULTIPLY", r2, 4)), .045), .08)
    dl = op("ADD", op("MULTIPLY", r1, .55), .06)
    w1 = op("GREATER_THAN", ul, wc)
    w2 = op("LESS_THAN", ul, op("ADD", wc, dl))
    h1, h2 = op("GREATER_THAN", fr, .28), op("LESS_THAN", fr, .72)
    znak = op("GREATER_THAN", wn(op("FLOOR", op("MULTIPLY", u, 520)), row, 3.0), .22)
    num = op("MULTIPLY", op("LESS_THAN", ul, .045), op("GREATER_THAN", ul, .015))  # numery wierszy przy lewej krawędzi panelu
    tekst = op("MULTIPLY", op("MULTIPLY", op("MULTIPLY", w1, w2), op("MULTIPLY", h1, h2)), op("MULTIPLY", znak, pusty))
    tok = wn(op("FLOOR", op("MULTIPLY", ul, 14)), row, 4.0)
    kol = m.rampa(tok, [(0.0, (.80, .82, .85)), (.55, (.80, .82, .85)), (.56, (.45, .68, 1.0)), (.74, (.45, .68, 1.0)), (.75, (.96, .64, .32)), (.87, (.96, .64, .32)), (.88, (.62, .86, .52))])
    tlo = N("ShaderNodeMix", data_type="RGBA")
    tlo.inputs[6].default_value, tlo.inputs[7].default_value = (.016, .018, .024, 1), (.03, .034, .045, 1)
    m.l(op("LESS_THAN", u, .08), tlo.inputs[0])                          # pasek boczny jaśniejszy
    mx = N("ShaderNodeMix", data_type="RGBA")
    m.l(op("MAXIMUM", tekst, op("MULTIPLY", op("MULTIPLY", num, op("MULTIPLY", h1, h2)), .35)), mx.inputs[0])
    m.l(tlo.outputs[2], mx.inputs[6])
    m.l(kol, mx.inputs[7])
    e = N("ShaderNodeEmission")
    e.inputs[1].default_value = jasnosc
    m.l(mx.outputs[2], e.inputs[0])
    m.l(e.outputs[0], m.out.inputs[0])
    return m.m


def szklo_przyc(nazwa, kol=(.10, .10, .11), alfa=.85):
    """Szkło przyciemniane (drzwiczki drukarki, pokrywa AMS)."""
    m = RS.M(nazwa)
    g, t, x, lw = m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeMixShader"), m.n("ShaderNodeLayerWeight")
    g.inputs["Roughness"].default_value = .05
    t.inputs[0].default_value = (*kol, 1)
    lw.inputs[0].default_value = .10
    mm = m.n("ShaderNodeMath", operation="MAXIMUM")
    mm.inputs[1].default_value = .08
    m.l(lw.outputs["Fresnel"], mm.inputs[0])
    m.l(mm.outputs[0], x.inputs[0])
    m.l(t.outputs[0], x.inputs[1])
    m.l(g.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def zdjecie_pejzaz(nazwa="Zdjęcie — pejzaż górski (tryptyk)", z0=1.15, wys=.50, x0=15.8):
    """Fotografia: pejzaż górski we mgle, warstwy grzbietów od dalekich (jasne) do bliskich (ciemne). Współrzędne świata —
    trzy ramy galerii pokazują jedną panoramę (tryptyk), grzbiety przechodzą z ramy do ramy. z0, wys — pas zdjęć [m]."""
    m = RS.M(nazwa)
    N = m.n

    def op(o, a, b=None):
        x = N("ShaderNodeMath", operation=o)
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                m.l(v, x.inputs[i])
        return x.outputs[0]

    g, sx = N("ShaderNodeNewGeometry"), N("ShaderNodeSeparateXYZ")
    m.l(g.outputs["Position"], sx.inputs[0])
    X = op("SUBTRACT", sx.outputs[0], x0)
    v = op("DIVIDE", op("SUBTRACT", sx.outputs[2], z0), wys)               # 0 — dół zdjęcia, 1 — góra
    niebo = m.rampa(v, [(0.30, (.93, .88, .80)), (.62, (.80, .80, .80)), (1.0, (.50, .57, .66))])
    mgla = (.86, .85, .83)
    kol = niebo
    for i, (h0, amp, fr, det, c) in enumerate(((.66, .13, 1.3, 2.2, (.68, .71, .75)), (.55, .14, 1.9, 2.4, (.50, .54, .60)),
                                               (.42, .13, 2.7, 2.6, (.32, .36, .42)), (.24, .10, 3.8, 3.0, (.13, .15, .17)))):
        nz = N("ShaderNodeTexNoise", noise_dimensions="1D")
        nz.inputs["Detail"].default_value, nz.inputs["Roughness"].default_value = det, .45
        m.l(op("ADD", op("MULTIPLY", X, fr), 7.3 * (i + 1)), nz.inputs["W"])
        h = op("ADD", h0, op("MULTIPLY", op("SUBTRACT", nz.outputs["Fac"], .5), amp * 2.2))
        maska = op("LESS_THAN", v, h)
        f_mgly = op("MULTIPLY", op("MINIMUM", op("MAXIMUM", op("DIVIDE", op("SUBTRACT", op("SUBTRACT", h, .05), v), .16), 0), 1), .55 - .1 * i)
        warstwa = N("ShaderNodeMix", data_type="RGBA")
        warstwa.inputs[6].default_value, warstwa.inputs[7].default_value = (*c, 1), (*mgla, 1)
        m.l(f_mgly, warstwa.inputs[0])
        mx = N("ShaderNodeMix", data_type="RGBA")
        m.l(maska, mx.inputs[0])
        m.l(kol, mx.inputs[6])
        m.l(warstwa.outputs[2], mx.inputs[7])
        kol = mx.outputs[2]
    zi = N("ShaderNodeTexWhiteNoise", noise_dimensions="3D")               # ziarno odbitki
    m.l(g.outputs["Position"], zi.inputs["Vector"])
    ziarno = N("ShaderNodeMix", data_type="RGBA", blend_type="OVERLAY")
    ziarno.inputs[0].default_value = .05
    m.l(kol, ziarno.inputs[6])
    m.l(zi.outputs["Color"], ziarno.inputs[7])
    m.bsdf(ziarno.outputs[2], szorst=.45)
    return m.m


def akryl_ar(nazwa="Akryl antyrefleksyjny"):
    """Szkło akrylowe AR w ramie: słabe odbicie (Fresnel ~ 0,25 szyby zwykłej), pełna przezroczystość."""
    m = RS.M(nazwa)
    g, t, x, lw, mm = m.n("ShaderNodeBsdfGlossy"), m.n("ShaderNodeBsdfTransparent"), m.n("ShaderNodeMixShader"), m.n("ShaderNodeLayerWeight"), m.n("ShaderNodeMath", operation="MULTIPLY")
    g.inputs["Roughness"].default_value = .04
    t.inputs[0].default_value = (.97, .97, .97, 1)
    lw.inputs[0].default_value = .08
    mm.inputs[1].default_value = .30
    m.l(lw.outputs["Fresnel"], mm.inputs[0])
    m.l(mm.outputs[0], x.inputs[0])
    m.l(t.outputs[0], x.inputs[1])
    m.l(g.outputs[0], x.inputs[2])
    m.l(x.outputs[0], m.out.inputs[0])
    return m.m


def obraz(M_, k, b, szklo=True):
    """Zdjęcie w ramie alu czarnej 20 × 25 z passe-partout 80 (fazowane okno) i szkłem akrylowym AR; rama odsunięta 3 mm od ściany."""
    x0, y0, z0, x1, y1, z1 = b
    for j, bb in enumerate(((x0, y0 + 3, z0, x0 + 20, y1, z1), (x1 - 20, y0 + 3, z0, x1, y1, z1),
                            (x0 + 20, y0 + 3, z0, x1 - 20, y1, z0 + 20), (x0 + 20, y0 + 3, z1 - 20, x1 - 20, y1, z1))):
        RS.box(f"{k}_rama{j}", bb, M_["czarny_sat"], bevel=1.2)
    RS.box(f"{k}_tyl", (x0 + 20, y0 + 3, z0 + 20, x1 - 20, y0 + 8, z1 - 20), M_["czarny"], bevel=0)
    RS.box(f"{k}_zdj", (x0 + 95, y1 - 9, z0 + 95, x1 - 95, y1 - 8, z1 - 95), M_["zdjecie"], bevel=0)
    pp = y1 - 8
    for j, bb in enumerate(((x0 + 20, pp, z0 + 20, x0 + 100, pp + 2.5, z1 - 20), (x1 - 100, pp, z0 + 20, x1 - 20, pp + 2.5, z1 - 20),
                            (x0 + 100, pp, z0 + 20, x1 - 100, pp + 2.5, z0 + 100), (x0 + 100, pp, z1 - 100, x1 - 100, pp + 2.5, z1 - 20))):
        RS.box(f"{k}_pp{j}", bb, M_["passe"], bevel=.6)
    if szklo:
        RS.box(f"{k}_akryl", (x0 + 20, y1 - 4, z0 + 20, x1 - 20, y1 - 2, z1 - 20), M_["akryl"], bevel=0)


def materialy(pora):
    M_ = RS.materialy("dzien" if pora == "dzien" else "wieczor")
    led = {"dzien": .6, "wieczor": 6.0, "noc": 6.0}[pora]
    M_.update({
        "podloga": RS.drewno("P3 panel dąb (E–W)", "BC9A72", "x", .38, deska=(1380, 190)),
        "dab_blat": RS.drewno("F2 dąb blat (x)", "C39C6E", "x", .40), "dab_blat_y": RS.drewno("F2 dąb blat (y)", "C39C6E", "y", .40),
        "boucle": RS.tkanina("Bouclé jasne", "DDD6CA", sheen=.55, skala=380, wyp=1.4, szorst=.95, plamy=.06),
        "len": RS.tkanina("Len abażur", "E7E0D3", sheen=.2, skala=520, wyp=.5, transl=.35),
        "dywan": RS.tkanina("Dywan wełna greige", "C9BFB0", sheen=.5, skala=240, wyp=1.3, plamy=.05),
        "czarny_sat": RS.metal("Alu czarne satyna", "1C1C1E", .38), "kaszmir_c": RS.lakier("F4 kaszmir — dno frezu", "A89B88", .6),
        "zaluzja": RS.metal("Żaluzja fasadowa RAL 7016", "383E42", .45, .6),
        "zdjecie": zdjecie_pejzaz(), "akryl": akryl_ar(),
        "filc_ciemny": RS.tkanina("Filc ciemny", "3A3D40", sheen=.05, skala=1600, wyp=.3),
        "poduszka_gab": RS.tkanina("Poduszka szałwia", "8A977F", sheen=.4, skala=600, wyp=.6),
        "poduszka_len": RS.tkanina("Poduszka len", "D8CFC0", sheen=.3, skala=520, wyp=.7),
        "siatka": RS.tkanina("Siatka fotela", "2B2C2F", sheen=.15, skala=900, wyp=.8, szorst=.8),
        "antracyt": RS.lakier("Antracyt supermat", "282A2E", .5), "alu": RS.metal("Aluminium", "C4C6C8", .32),
        "ekran": RS.lakier("Ekran wyłączony", "0B0C0E", .08, powl=1.0, ziarno=0), "ekran_kod": ekran_kod("Ekran — kod", 1.6 if pora != "dzien" else 2.6),
        "ekran_lap": ekran_kod("Laptop — kod", 1.2 if pora != "dzien" else 2.2, panele=1, wiersze=30),
        "drukarka": RS.lakier("P1S korpus", "2B2D30", .45), "ams": RS.lakier("AMS korpus", "3C3E42", .35), "szklo_przyc": szklo_przyc("Szkło przyciemniane"),
        "kamien": RS.lakier("Granit grafit", "55565A", .35, ziarno=.06), "passe": RS.lakier("Passe-partout", "F3F0EA", .85),
        "guma": RS.lakier("Opona", "1A1B1D", .7), "felga": RS.metal("Felga", "B8BABD", .3),
        "bugatti": RS.lakier("LEGO Bugatti", "1E4E9C", .28, powl=.4), "bugatti2": RS.lakier("LEGO Bugatti ciemny", "0F2347", .28, powl=.4),
        "lambo": RS.lakier("LEGO Lamborghini", "86C43D", .28, powl=.4), "ferrari": RS.lakier("LEGO Ferrari", "C4161C", .28, powl=.4),
        "mclaren": RS.lakier("LEGO McLaren", "F2B705", .28, powl=.4), "porsche": RS.lakier("LEGO Porsche", "EE7A1C", .28, powl=.4),
        "koenigsegg": RS.lakier("LEGO Koenigsegg", "8C9096", .28, powl=.4), "szyba_auta": RS.lakier("Szyba auta", "15171A", .1, powl=.8, ziarno=0),
        "led": RS.emisja("LED 2700 K", RS.temp(2700), led), "led4k": RS.emisja("LED 4000 K", RS.temp(4000), led if pora == "wieczor" else .4),
        "led_nocny": RS.emisja("LED nocny", RS.temp(2700), 6.0 if pora == "noc" else .4),
        "opal_on": RS.emisja("Opal G1", RS.temp(3000), {"dzien": 0.6, "wieczor": 9.0, "noc": .6}[pora]),
        "lampka_on": RS.emisja("Lampka", RS.temp(2700), 14.0 if pora == "wieczor" else .5),
        "posciel": RS.tkanina("Pościel perkal", "F2EEE8", sheen=.15, skala=700, wyp=.25, plamy=.03),
        "spula1": RS.lakier("Filament biały", "EDEDED", .4), "spula2": RS.lakier("Filament czarny", "202022", .4),
        "spula3": RS.lakier("Filament pomarańcz", "E8731E", .4), "spula4": RS.lakier("Filament szary", "8B8E92", .4),
    })
    return M_


# ====================================================================== powłoka
def powloka(M_):
    T, Hh = M_["tynk"], D.H
    RS.box("Posadzka", (13300, -7900, -40, 18200, -3300, 0), M_["podloga"], bevel=0)
    RS.box("Strop", (13300, -7900, Hh, 18200, -3300, Hh + 200), M_["sufit"], bevel=0)
    RS.box("Sciana_W", (13300, -7900, 0, D.XW, -3300, Hh), T, bevel=0)
    x0, x1, _, zt = D.OKNO_O4
    RS.box("Sciana_N_W", (13300, D.YN, 0, x0, -3300, Hh), T, bevel=0)
    RS.box("Sciana_N_E", (x1, D.YN, 0, 18200, -3300, Hh), T, bevel=0)
    RS.box("Sciana_N_nad", (x0, D.YN, zt, x1, -3300, Hh), T, bevel=0)
    y0, y1 = D.OKNO_O3[:2]
    RS.box("Sciana_E_S", (D.XE, -7900, 0, 18200, y0, Hh), T, bevel=0)
    RS.box("Sciana_E_N", (D.XE, y1, 0, 18200, -3300, Hh), T, bevel=0)
    RS.box("Sciana_E_nad", (D.XE, y0, zt, 18200, y1, Hh), T, bevel=0)
    a0, a1, _, zd = D.DRZWI
    RS.box("Sciana_S_W", (13300, -7900, 0, a0, D.YS, Hh), T, bevel=0)
    RS.box("Sciana_S_E", (a1, -7900, 0, 18200, D.YS, Hh), T, bevel=0)
    RS.box("Sciana_S_nad", (a0, -7900, zd, a1, D.YS, Hh), T, bevel=0)
    RS.box("Drzwi", (a0 + 40, -7410, 0, a1 - 40, -7370, zd - 20), M_["biel"], bevel=2)
    for nm, bb in (("Oscieznica_L", (a0, -7609, 0, a0 + 42, D.YS, zd)), ("Oscieznica_P", (a1 - 42, -7609, 0, a1, D.YS, zd)),
                   ("Oscieznica_G", (a0, -7609, zd - 22, a1, D.YS, zd))):
        RS.box(nm, bb, M_["biel"], bevel=1)
    RS.box("Opaska", (a0 - 60, D.YS, 0, a1 + 60, D.YS + 12, zd + 60), M_["biel"], bevel=1).hide_render = True
    RS.box("Korytarz_tlo", (13300, -8300, 0, 18200, -7900, Hh), T, bevel=0)
    RS.box("Klamka", (a1 - 120, -7368, 1020, a1 - 100, -7340, 1040), M_["czarny"], bevel=1)
    RS.box("Klamka2", (a1 - 240, -7350, 1020, a1 - 100, -7340, 1040), M_["czarny"], bevel=1)
    # okna RU (Woodec Turner Oak): rama 80 + skrzydło, szyba
    fr = M_["woodec"]
    for k, (ax0, ax1) in enumerate(((x0, x0 + 110), (x1 - 110, x1))):
        RS.box(f"O4_rama{k}", (ax0, -3700, 0, ax1, -3600, zt), fr)
    RS.box("O4_rama_g", (x0, -3700, zt - 110, x1, -3600, zt), fr)
    RS.box("O4_rama_d", (x0, -3700, 0, x1, -3600, 90), fr)
    RS.box("O4_szyba", (x0 + 110, -3654, 90, x1 - 110, -3648, zt - 110), M_["szyba"], bevel=0)
    RS.box("O4_klamka", (x1 - 150, -3605, 1180, x1 - 130, -3570, 1330), M_["czarny"], bevel=1)
    for k, (ay0, ay1) in enumerate(((y0, y0 + 110), (y1 - 110, y1))):
        RS.box(f"O3_rama{k}", (17690, ay0, 0, 17790, ay1, zt), fr)
    RS.box("O3_rama_g", (17690, y0, zt - 110, 17790, y1, zt), fr)
    RS.box("O3_rama_d", (17690, y0, 0, 17790, y1, 90), fr)
    RS.box("O3_szyba", (17736, y0 + 110, 90, 17742, y1 - 110, zt - 110), M_["szyba"], bevel=0)
    RS.box("O3_klamka", (17650, y1 - 150, 1180, 17690, y1 - 130, 1330), M_["czarny"], bevel=1)


# ====================================================================== modele
def ekran_zakrzywiony(name, m_front, m_tyl, cx, y_lico, z0, z1, w=1140, R=3800, gl=60, n=40):
    """Monitor zakrzywiony: lico (UV 0…1) i obudowa; krzywizna R, środek krzywizny po stronie widza (−y)."""
    a = math.asin(w / 2 / R)
    cy = y_lico - R
    vs, fs, uv = [], [], []
    for i in range(n + 1):
        t = -a + 2 * a * i / n
        x, y = cx + R * math.sin(t), cy + R * math.cos(t)
        vs += [(x * MM, y * MM, z0 * MM), (x * MM, y * MM, z1 * MM)]
        if i:
            fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    ul = me.uv_layers.new()
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            ul.data[li].uv = ((vi // 2) / n, vi % 2)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m_front)
    sol = o.modifiers.new("Gr", "SOLIDIFY")
    sol.thickness, sol.offset = .004, 1
    # obudowa za licem (cieńsza krawędź + garb z tyłu)
    vs2, fs2 = [], []
    for i in range(n + 1):
        t = -a + 2 * a * i / n
        for rr in (R + 2, R + gl):
            x, y = cx + rr * math.sin(t), cy + rr * math.cos(t)
            vs2 += [(x * MM, y * MM, (z0 - 5) * MM), (x * MM, y * MM, (z1 + 5) * MM)]
        if i:
            b0, b1 = 4 * (i - 1), 4 * i
            fs2 += [(b0 + 2, b1 + 2, b1 + 3, b0 + 3), (b0, b1, b1 + 2, b0 + 2), (b0 + 1, b0 + 3, b1 + 3, b1 + 1)]
    me2 = bpy.data.meshes.new(name + "_tyl")
    me2.from_pydata(vs2, [], fs2)
    o2 = bpy.data.objects.new(name + "_tyl", me2)
    bpy.context.collection.objects.link(o2)
    o2.data.materials.append(m_tyl)
    return o


def ekran_plaski(name, x0, x1, y, z0, z1, m):
    """Płaski ekran (lico w stronę −y) z UV 0…1 — laptop, wyświetlacz drukarki."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0 * MM, y * MM, z0 * MM), (x1 * MM, y * MM, z0 * MM), (x1 * MM, y * MM, z1 * MM), (x0 * MM, y * MM, z1 * MM)], [], [(0, 1, 2, 3)])
    ul = me.uv_layers.new()
    for li, uv in zip(me.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))):
        ul.data[li].uv = uv
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(m)
    return o


def kanapa(M_, tryb):
    x0, x1, y0, y1 = D.SX0, D.SX1, D.SY0, D.SY1
    for xx in (x0 + 60, x1 - 90):
        for yy in (y0 + 60, y1 - 90):
            RS.box(f"SOF_noga{xx}{yy}", (xx, yy, 0, xx + 30, yy + 30, 90), M_["czarny"], bevel=2)
    RS.miekki("SOF_rama", (x0, y0, 90, x1, y1, 400), M_["boucle"], r=30, seg=5)
    for s, (a, b) in enumerate(((x0, x0 + 190), (x1 - 190, x1))):
        RS.miekki(f"SOF_bok{s}", (a, y0, 380, b, y1, 640), M_["boucle"], r=60, seg=6)
    RS.miekki("SOF_oparcie_rama", (x0 + 170, y0, 380, x1 - 170, y0 + 230, 820), M_["boucle"], r=70, seg=6)
    xm = (x0 + x1) / 2
    for k, (a, b) in enumerate(((x0 + 195, xm - 3), (xm + 3, x1 - 195))):
        RS.miekki(f"SOF_siedzisko{k}", (a, y0 + 230, 400, b, y1 - 10, 470), M_["boucle"], r=45, seg=6, subsurf=1)
        if tryb != "goscie":
            o = RS.miekki(f"SOF_oparcie{k}", (a + 10, y0 + 200, 470, b - 10, y0 + 380, 840), M_["boucle"], r=60, seg=6, subsurf=1)
            o.rotation_euler = (math.radians(-10), 0, 0)
    if tryb != "goscie":
        for k, (xx, m) in enumerate(((x0 + 380, "poduszka_gab"), (x1 - 380, "poduszka_len"), (x1 - 640, "poduszka_gab"))):
            o = RS.miekki(f"SOF_poduszka{k}", (xx - 220, y0 + 420, 475, xx + 220, y0 + 540, 890), M_[m], r=70, seg=6, subsurf=1, disp=.006, disp_skala=.1)
            o.rotation_euler = (math.radians(-16), 0, math.radians(6 * (1 if k % 2 else -1)))
    else:                                                        # rozłożona DL: część wysuwana + materac + pościel
        RS.miekki("SOF_wysuw", (x0 + 30, y1 - 10, 25, x1 - 30, D.SY1R, 400), M_["boucle"], r=30, seg=4)
        RS.miekki("SOF_materac", (x0 + 200, y0 + 240, 400, x1 - 200, D.SY1R - 20, 480), M_["posciel"], r=40, seg=5)
        RS.plachta("SOF_koldra", M_["posciel"], x0 + 200, x1 - 680, y0 + 260, D.SY1R - 40, 520, 330, zwis=60, gr=30, fala=(320, 6), puch=9, seed=5, nogi=False)
        RS.plachta("SOF_narzuta", M_["poduszka_len"], x0 + 220, x0 + 760, y0 + 250, D.SY1R - 30, 545, 360, zwis=60, gr=7, fala=(300, 8), puch=3, seed=9, nogi=False)
        for k, yy in enumerate((-6900, -6250)):
            o = RS.miekki(f"SOF_pod{k}", (x1 - 640, yy - 300, 480, x1 - 240, yy + 300, 640), M_["posciel"], r=90, seg=6, subsurf=1, disp=.008, disp_skala=.12)
            o.rotation_euler = (0, math.radians(-12), 0)


def lampka(M_, b):
    x0, y0, z0, x1, y1, z1 = b
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    RS.walec("LMN_podstawa", (cx, cy), 70, z0, z0 + 180, M_["ceramika"], seg=40)
    RS.walec("LMN_trzon", (cx, cy), 8, z0 + 180, z0 + 260, M_["mosiadz"], seg=12)
    o = RS.walec("LMN_klosz", (cx, cy), 125, z0 + 250, z1, M_["len"], seg=48)
    sol = o.modifiers.new("Gr", "SOLIDIFY")
    sol.thickness = .002
    import bmesh                                                  # otwarty klosz: usuń dno i górę (normalne pionowe)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.z) > .9], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    RS.walec("LMN_zarowka", (cx, cy), 28, z0 + 300, z0 + 360, M_["lampka_on"], seg=16)


def plafon(M_, b):
    x0, y0, z0, x1, y1, z1 = b
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    o = RS.walec("G1_obrecz", (cx, cy), 300, z0, z1, M_["len"], seg=64)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -.9], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    RS.walec("G1_dyfuzor", (cx, cy), 285, z0 + 25, z0 + 30, M_["opal_on"], seg=64)


def fikus_duzy(M_, cx, cy, wys, seed=21):
    """Fikus w dużej donicy Ø 320 (podłogowy) — wariant RS.fikus w skali 1,35."""
    przed = set(bpy.data.objects)
    RS.fikus(M_, 0, 0, 0, wys / 1.35, seed=seed)
    nowe = [o for o in bpy.data.objects if o not in przed]
    kor = bpy.data.objects.new("DON_fikus", None)
    bpy.context.collection.objects.link(kor)
    for o in nowe:
        if o.parent is None:
            o.parent = kor
    kor.scale = (1.35, 1.35, 1.35)
    kor.location = Vector((cx * MM, cy * MM, 0))


WLACZONE = {"dzien": (), "wieczor": ("W1", "W2", "LMP"), "noc": ("SMN",), "tv": ("W2", "SMN")}


def lowboard(M_, wysun=0):
    """Komoda pod TV (rev. 3: 3 × 600): korpus (boki, plecy, blok M2/M3 za frontami), wnęka M1 otwarta (wyłożenie z gab_dane);
    wysun — górna szuflada M2 z AMS wysunięta [mm]."""
    x0, x1 = D.XW, XF
    K = M_["kaszmir"]
    RS.box("KOM_bokS", (x0, D.LY0, 100, x1, D.LY0 + 18, D.LH - 25), K)
    RS.box("KOM_bokN", (x0, D.LY1 - 18, 100, x1 - 19, D.LY1, D.LH - 25), K)
    RS.box("KOM_plecy", (x0, D.LY0 + 18, 136, x0 + 18, D.LY1 - 18, D.LH - 25), K)
    if not wysun:
        RS.box("KOM_blok", (x0 + 18, D.M2[0] + 9, 100, x1 - 19, D.LY1 - 18, D.LH - 25), K, bevel=0)
        return 0
    RS.box("KOM_blokM3", (x0 + 18, D.M3[0], 100, x1 - 19, D.LY1 - 18, D.LH - 25), K, bevel=0)
    RS.box("KOM_blokM2d", (x0 + 18, D.M2[0] + 9, 100, x1 - 19, D.M3[0], D.ZS - 2), K, bevel=0)
    ya, yb = D.M2[0] + 30, D.M3[0] - 30
    xa, xb = x0 + 40 + wysun, x1 - 19 + wysun
    RS.box("SZ_dno", (xa, ya, D.ZS + 12, xb, yb, D.ZS + 20), M_["biel"], bevel=0)
    for nm_, bb in (("SZ_bokL", (xa, ya, D.ZS + 12, xb, ya + 14, D.ZS + 255)), ("SZ_bokP", (xa, yb - 14, D.ZS + 12, xb, yb, D.ZS + 255)),
                    ("SZ_tyl", (xa, ya, D.ZS + 12, xa + 14, yb, D.ZS + 255))):
        RS.box(nm_, bb, M_["biel"], bevel=1)
    RS.box("SZ_front", (xb, D.M2[0] + 1.5, D.ZS + 1.5, xb + 19, D.M2[1] - 1.5, D.LH - 29), K)
    return wysun


def zaluzje(M_):
    """Żaluzje fasadowe N1 (O3) i N2 (O4) opuszczone, lamele zamknięte (scena noc / film): lamele C80 co 72, prowadnice boczne."""
    al = M_["zaluzja"]
    x0, x1, _, zt = D.OKNO_O4
    for i, z in enumerate(range(40, int(zt) - 40, 72)):
        o = RS.box(f"N2_lam{i}", (x0 + 30, -3546, z, x1 - 30, -3544, z + 80), al, bevel=0)
        o.rotation_euler = (math.radians(12), 0, 0)
    for xx in (x0 + 5, x1 - 30):
        RS.box(f"N2_prow{xx}", (xx, -3560, 0, xx + 25, -3530, zt), al, bevel=1)
    y0, y1 = D.OKNO_O3[:2]
    for i, z in enumerate(range(40, int(zt) - 40, 72)):
        o = RS.box(f"N1_lam{i}", (17830, y0 + 30, z, 17832, y1 - 30, z + 80), al, bevel=0)
        o.rotation_euler = (0, math.radians(12), 0)
    for yy in (y0 + 5, y1 - 30):
        RS.box(f"N1_prow{yy}", (17815, yy, 0, 17845, yy + 25, zt), al, bevel=1)


def scena(pora, tryb, opcje=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    try:
        pr.compute_device_type = "CUDA"
        pr.get_devices()
        for d_ in pr.devices:
            d_.use = d_.type == "CUDA"
        sc.cycles.device = "GPU"
    except Exception:
        pass
    M_ = materialy("wieczor" if pora == "tv" else pora)
    Mm = RMod.materialy_modeli()
    powloka(M_)
    E = {e["id"]: e for e in D.elementy(tryb)}
    wl = WLACZONE[pora]
    wysun = 300 if "ams" in opcje else 0
    pomin = ("WIT", "KOM", "SOF", "SOF-R", "LOZ", "LOZ-z", "SZN", "STO", "KRZ", "DRK", "AMS", "LMN", "KWI", "G1", "MON", "LAP", "LAP-p", "LMP",
             "KLW", "MYS", "TV")
    for k, e in E.items():
        t, b = e["typ"], e["b"]
        if k in pomin or (wysun and k == "KOM-M2-1"):
            continue
        if t == "led":
            on = any(k.startswith(p) for p in wl)
            m = (M_["led4k"] if k.startswith("W1") else M_["led_nocny"] if k.startswith("SMN") else M_["led"]) if on else M_["led_off"]
            RS.box(k, b, m, bevel=0)
            if k.startswith("W1"):                                # obudowa alu profilu LED
                RS.box(k + "_prof", (b[0] - 3, b[1], b[5], b[3] + 3, b[4], b[5] + 4), M_["alu"], bevel=0)
        elif t == "blat":
            RS.box(k, b, M_["dab_blat_y" if k.startswith("KOM") else "dab_blat"], bevel=3)
        elif t == "polka_szklo":
            RS.box(k, b, M_["szyba"], bevel=1)
            for xx in (b[0] + 30, b[3] - 30):                     # wsporniki półek (chrom)
                for yy in (b[1] + 6, b[4] - 6):
                    RS.walec(f"{k}_wsp{xx}{yy}", (xx, yy), 4, b[2] - 10, b[2], Mm["chrom"], seg=12)
        elif t == "drzwi_szkl":
            x0, y0, z0, x1, y1, z1 = b
            RS.box(k + "_szyba", (x0 + 6, y0 + 20, z0 + 20, x0 + 12, y1 - 20, z1 - 20), M_["szyba"], bevel=0)
            for j, bb in enumerate(((x0, y0, z0, x1, y0 + 20, z1), (x0, y1 - 20, z0, x1, y1, z1), (x0, y0, z0, x1, y1, z0 + 20), (x0, y0, z1 - 20, x1, y1, z1))):
                RS.box(f"{k}_rama{j}", bb, M_["czarny"], bevel=1)
            RMod.walec_os(k + "_zamek", (x1, y0 + 10, z0 + 770), (x1 + 6, y0 + 10, z0 + 770), 7, Mm["chrom"], seg=16)
        elif t == "auto":
            RMod.auto_lego(M_, Mm, k, b, e["mat"])
        elif t == "zaslona":
            RS.zaslona(k, b, M_["zaslona"])
        elif t == "dywan":
            RS.miekki(k, b, M_["dywan"], r=6, seg=2)
        elif t == "frez":
            RS.box(k, b, M_["kaszmir_c"], bevel=0)
        elif t == "obraz":
            obraz(M_, k, b, szklo=tryb != "sypialnia")
        elif t in ("noga", "kosz", "kabel", "rama"):
            RS.box(k, b, M_["czarny"], bevel=2)
        elif t == "podkladka":
            RS.box(k, b, M_["filc_ciemny"], bevel=1)
        elif t == "plyta":
            RS.box(k, b, M_["kamien"], bevel=2)
            for xx in (b[0] + 20, b[3] - 40):                     # podkładki tłumiące
                for yy in (b[1] + 20, b[4] - 40):
                    RS.walec(f"{k}_tl{xx}{yy}", (xx + 10, yy + 10), 15, b[2] - 6, b[2], Mm["guma"], seg=16)
        elif t == "maskownica":
            RS.box(k, b, M_["sufit"], bevel=1)
        elif t == "panel":
            RS.box(k, b, M_[e["mat"]], bevel=1.5)
        else:
            RS.box(k, b, M_.get(e["mat"], M_["kaszmir"]))
    lowboard(M_, wysun)
    # biurko: monitor zakrzywiony + ramię, lampka monitorowa, laptop, klawiatura, mysz, kubek, notes
    on_ekr = pora != "noc"
    ekran_zakrzywiony("MON", M_["ekran_kod"] if on_ekr else M_["ekran"], M_["czarny"], D.KRZ[0], -4110, 840, 1205)
    RMod.walec_os("MON_ramie_slup", (D.KRZ[0], -3880, D.BH), (D.KRZ[0], -3880, 1080), 16, M_["czarny"], seg=24)
    RMod.walec_os("MON_ramie_1", (D.KRZ[0], -3880, 1060), (D.KRZ[0] - 60, -3960, 1040), 14, M_["czarny"], seg=20)
    RS.box("MON_vesa", (D.KRZ[0] - 60, -3990, 980, D.KRZ[0] + 60, -3965, 1100), M_["czarny"], bevel=3)
    RS.box("MON_zacisk", (D.KRZ[0] - 35, -3905, D.BH - 60, D.KRZ[0] + 35, -3855, D.BH + 25), M_["czarny"], bevel=3)
    x0, y0, z0, x1, y1, z1 = E["LMP"]["b"]
    RS.box("LMP", (x0, y0, z0, x1, y0 + 40, z0 + 25), M_["czarny"], bevel=4)
    RS.box("LMP_led", (x0 + 20, y0 + 2, z0 - 1, x1 - 20, y0 + 30, z0), M_["led"] if "LMP" in wl or pora == "dzien" else M_["led_off"], bevel=0)
    RMod.laptop(M_, Mm, E["LAP"]["b"], M_["ekran_lap"] if on_ekr else M_["ekran"], ekran_plaski)
    RMod.klawiatura(M_, Mm, E["KLW"]["b"])
    RMod.mysz(M_, Mm, E["MYS"]["b"])
    RMod.kubek(M_, Mm, D.BX1 - 190, -4420, D.BH)
    RMod.notes(M_, Mm, (D.BX1 - 420, -4560, D.BH, D.BX1 - 270, -4350, D.BH + 14))
    if os.environ.get("GAB_BEZ_FOTELA") != "1" and "bez_fotela" not in opcje:
        RMod.fotel_ergo(M_, Mm, *D.KRZ)
    RMod.drukarka_p1s(M_, Mm, E["DRK"]["b"], druk=pora != "dzien" or "druk" in opcje)
    a0, b0, c0, a1, b1, c1 = E["AMS"]["b"]
    RMod.ams(M_, Mm, (a0 + wysun, b0, c0, a1 + wysun, b1, c1))
    ekr_tv = RS.ekran_on() if pora == "tv" else Mm["szyba_auta"]
    RMod.tv(M_, Mm, E["TV"]["b"], ekr_tv)
    if "SOF" in E:
        kanapa(M_, tryb)
        RMod.stoliczek(M_, Mm, D.STO[0], D.STO[1], D.STO[2], D.STO[3])
    if "LOZ" in E:
        RMod.lozko(M_, Mm, (D.LOZ[0], D.LOZ[1], 0, D.LOZ[2] - 80, D.LOZ[3], 550), E["LOZ-z"]["b"])
        RMod.szafka_nocna(M_, Mm, E["SZN"]["b"])
    lampka(M_, E["LMN"]["b"])
    plafon(M_, E["G1"]["b"])
    RMod.kwiatek(M_, Mm, D.KWI[0], D.KWI[1], D.BH, D.KWI[3])
    if pora in ("noc", "tv"):
        zaluzje(M_)
    # osprzęt Simon 55 na licach (wg gab_dane.PUNKTY): ramka + klawisz / gniazdo
    for p in D.PUNKTY:
        pid, x, y, h, rodz = p[0], p[3], p[4], p[5], p[2]
        if h >= 2700 or pid.startswith(("KT", "W", "LN01b", "HD04", "GN51", "LAN08", "GN3D", "N")):
            continue
        if pid in ("GN7", "LAN01"):                               # na ścianie za biurkiem, przy prowadnicy kabli
            yo = D.YN
            hz = 150 if pid == "GN7" else 40                      # GN7 — ramka pionowa 4-krotna
            RS.box(pid, (x - 40, yo - 9, h - hz, x + 40, yo, h + hz), M_["osprzet"], bevel=1)
            for j in range(4 if pid == "GN7" else 2):
                zc = h - hz + 37 + j * 75 if pid == "GN7" else h
                xc = x if pid == "GN7" else x - 16 + 32 * j
                if pid == "GN7":
                    RS.walec(f"{pid}_g{j}", (xc, zc), 22, yo - 12, yo - 8, M_["osprzet"], os_="y", seg=24)
                else:
                    RS.box(f"{pid}_rj{j}", (xc - 7, yo - 10, h - 6, xc + 7, yo - 9, h + 6), M_["czarny"], bevel=0)
            continue
        hw, hh = (40, 76) if pid == "GN8" else (40, 40)
        if abs(y - D.YS) < 5:
            RS.box(pid, (x - hw, y, h - hh, x + hw, y + 9, h + hh), M_["osprzet"], bevel=1)
        elif abs(x - D.XE) < 5:
            RS.box(pid, (x - 9, y - hw, h - hh, x, y + hw, h + hh), M_["osprzet"] if pid != "LN01" else M_["led_nocny"], bevel=1)
        elif abs(x - D.XW) < 5:
            RS.box(pid, (x, y - hw, h - hh, x + 9, y + hw, h + hh), M_["osprzet"], bevel=1)
    RS.box("LN01", (15100, D.YS, 215, 15160, D.YS + 6, 285), M_["led_nocny"] if pora == "noc" else M_["osprzet"], bevel=1)
    RS.walec("DET08", D.DET, 50, D.H - 45, D.H, M_["biel"], seg=32)
    RS.walec("CZ11", D.CZ, 35, D.H - 30, D.H, M_["biel"], seg=32)
    RS.box("N104", (D.NAWIEW[0] - 110, D.NAWIEW[1] - 110, D.H - 6, D.NAWIEW[0] + 110, D.NAWIEW[1] + 110, D.H), M_["biel"], bevel=2)
    RS.swiat("dzien" if pora == "dzien" else "wieczor" if pora == "wieczor" else "noc")
    swiatla(pora, tryb, opcje)
    return sc


def swiatla(pora, tryb, opcje=()):
    col = bpy.context.collection

    def obj(nm, ld, loc):
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = Vector([v * MM for v in loc])
        return o

    def area(nm, loc, tgt, sx, sy, e, kol=RS.temp(2700), portal=False, ksztalt="RECTANGLE"):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, ksztalt, sx * MM, sy * MM, kol
        if portal:
            ld.cycles.is_portal = True
        o = obj(nm, ld, loc)
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()
        if not portal and not nm.startswith(("G1", "TV")):          # źródło ukryte w profilu / za zabudową — bez odbić w szybach
            o.visible_glossy = False
            o.visible_camera = False

    def punkt(nm, loc, e, r=.03, kol=RS.temp(2700)):
        ld = bpy.data.lights.new(nm, "POINT")
        ld.energy, ld.shadow_soft_size, ld.color = e, r, kol
        obj(nm, ld, loc)

    x0, x1, _, zt = D.OKNO_O4
    y0, y1 = D.OKNO_O3[:2]
    lmn = D.LMN_S if tryb != "sypialnia" else D.LMN_N
    zl = (D.STO[3] if tryb != "sypialnia" else D.SNH) + 330
    xh = D.XW + 45                                               # halo zabudowy TV
    if pora == "dzien":
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy, d.angle, d.color = 3.8, math.radians(1.2), RS.temp(5200)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        az, h = math.radians(128), math.radians(30)
        o.rotation_euler = Vector((math.sin(az) * math.cos(h), math.cos(az) * math.cos(h), math.sin(h))).to_track_quat("Z", "Y").to_euler()
        area("Portal_O4", ((x0 + x1) / 2, -3560, zt / 2), ((x0 + x1) / 2, -5000, zt / 2), x1 - x0, zt, 1, portal=True)
        area("Portal_O3", (17800, (y0 + y1) / 2, zt / 2), (16000, (y0 + y1) / 2, zt / 2), y1 - y0, zt, 1, portal=True)
        area("LMP_s", (D.KRZ[0], -4050, 1212), (D.KRZ[0], -4350, 750), 480, 30, 3.0, RS.temp(4000))
        if "druk" in opcje:
            area("P1S_s", (XF - 30, (D.M1[0] + D.M1[1]) / 2, 600), (XF - 200, (D.M1[0] + D.M1[1]) / 2, 170), 320, 20, 1.2, RS.temp(5500))
        return
    if pora in ("wieczor", "tv"):
        f = 1.0 if pora == "wieczor" else .45
        area("G1_s", (D.XC, D.YC, D.H - 150), (D.XC, D.YC, 0), 560, 560, 55 * f if pora == "wieczor" else 0.01, RS.temp(3000), ksztalt="DISK")
        for i, z in enumerate(D.POLKI[1:] + [D.WH - 40]):
            area(f"W1_s{i}", (XF - 52, (D.WY0 + D.WY1) / 2, z - 12), (D.XW + 100, (D.WY0 + D.WY1) / 2, z - 250), 15, 700, 4.5 * f, RS.temp(4000))
        fw = 1.0 if pora == "wieczor" else 1.3
        area("W2_G", (xh, (D.PY0 + D.PY1) / 2, D.PZ1 - 29), (D.XW, (D.PY0 + D.PY1) / 2, D.PZ1 + 300), D.PY1 - D.PY0 - 60, 12, 20 * fw)
        area("W2_L", (xh, D.PY0 + 29, (D.PZ0 + D.PZ1) / 2), (D.XW, D.PY0 - 300, (D.PZ0 + D.PZ1) / 2), 12, D.PZ1 - D.PZ0 - 60, 13 * fw)
        punkt("LMN_s", (lmn[0], lmn[1], zl), 9.0, r=.04)
        area("LMP_s", (D.KRZ[0], -4050, 1212), (D.KRZ[0], -4350, 750), 480, 30, 3.0 * f, RS.temp(4000))
        area("MON_s", (D.KRZ[0], -4140, 1020), (D.KRZ[0], -5200, 1100), 1100, 350, 2.2 * f, (0.55, 0.65, 0.9))
        area("P1S_s", (XF - 30, (D.M1[0] + D.M1[1]) / 2, 600), (XF - 200, (D.M1[0] + D.M1[1]) / 2, 170), 320, 20, 1.0, RS.temp(5500))
        if pora == "tv":
            area("TV_s", (D.XW + 160, D.TVY, D.TVZ), (D.XW + 3000, D.TVY, D.TVZ - 200), D.TVW - 20, D.TVH - 20, 22, (0.85, 0.62, 0.45))
    if pora == "noc":
        area("LN01_s", (15130, D.YS + 20, 250), (15130, D.YS + 900, 0), 60, 40, 1.4)
        for nm, (ya, yb) in (("K", (D.LY0, D.LY1)), ("W", (D.WY0, D.WY1))):
            area(f"SMN_{nm}", (XF - D.CR + 13, (ya + yb) / 2, 88), (XF - D.CR + 13, (ya + yb) / 2, 0), 15, yb - ya - 80, 2.2)
        punkt("LMN_s", (lmn[0], lmn[1], zl), 1.2, r=.04)


EV = {"dzien": 1.35, "wieczor": .8, "noc": 2.4, "tv": 1.0}
BALANS = {"dzien": (5450, 12), "wieczor": (3600, -35), "noc": (3300, -40), "tv": (3600, -30)}
KADRY = {  # nazwa: (oko, cel, ogniskowa, pora, tryb, korekta EV, opcje)
    "04a_Gabinet_Biurko_Dzien": ((14650, -6950, 1500), (16700, -4100, 1150), 19, "dzien", "dzien", 0.0, ()),
    "04b_Gabinet_Sciana_TV_Witryna_Wieczor": ((17050, -6200, 1450), (14100, -5250, 1150), 19, "wieczor", "dzien", 0.0, ()),
    "04c_Gabinet_Kanapa_Tlo_Rozmow": ((16675, -4300, 1280), (16450, -7354, 980), 21, "dzien", "dzien", .45, ()),
    "04d_Gabinet_Goscie_Noc": ((14700, -4300, 1600), (16800, -6600, 400), 19, "noc", "goscie", 0.0, ()),
    "04e_Gabinet_Stanowisko_Wieczor": ((15700, -5700, 1450), (16750, -3900, 1050), 22, "wieczor", "dzien", 0.0, ()),
    "04f_Wariant_S_Sypialnia_Wieczor": ((14550, -5000, 1550), (17300, -6200, 650), 19, "tv", "sypialnia", 0.0, ()),
    "04g_Witryna_LEGO_Detal": ((15350, -4540, 1400), (14140, -4224, 1250), 30, "wieczor", "dzien", 0.0, ()),
    "04h_Wneka_Drukarki_Dzien": ((15250, -6600, 1050), (14150, -6000, 380), 24, "dzien", "dzien", .9, ("ams", "druk")),
    "04i_Biurko_Gniazda_Dzien": ((16700, -5300, 800), (17250, -3784, 320), 18, "dzien", "dzien", .35, ("bez_fotela",)),
}


def render(nazwa, spp, szer):
    oko, cel, f, pora, tryb, dev, opcje = KADRY[nazwa]
    if nazwa.startswith("04c"):                                  # widok kamery internetowej z monitora — bez fotela (siedzi użytkownik)
        os.environ["GAB_BEZ_FOTELA"] = "1"
    sc = scena(pora, tryb, opcje)
    os.environ.pop("GAB_BEZ_FOTELA", None)
    cam = bpy.data.cameras.new(nazwa)
    cam.lens, cam.sensor_width, cam.clip_start = f, 36, .02
    o = bpy.data.objects.new(nazwa, cam)
    e, c = Vector(oko) * MM, Vector(cel) * MM
    o.location = e
    d = c - e
    o.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat("-Z", "Y").to_euler()
    cam.shift_y = d.z / math.hypot(d.x, d.y) * f / 36
    sc.collection.objects.link(o)
    sc.camera = o
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = szer, int(szer * .75), 100
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = spp, True, .01
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 10, 6, 4, 6, 16
    cy.sample_clamp_indirect = 6.0
    vs = sc.view_settings
    vs.view_transform = "AgX"
    try:
        vs.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    vs.exposure = EV[pora] + dev + float(os.environ.get("GAB_EV", "0"))
    if hasattr(vs, "use_white_balance"):
        vs.use_white_balance = True
        vs.white_balance_temperature, vs.white_balance_tint = BALANS[pora]
    OUT.mkdir(parents=True, exist_ok=True)
    r.image_settings.file_format = "PNG"
    r.filepath = str(OUT / f"{nazwa}{os.environ.get('GAB_SUFIKS', '')}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 200
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
