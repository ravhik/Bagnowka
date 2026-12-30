# -*- coding: utf-8 -*-
"""Salon S1. Blender Cycles CUDA, geometria z salon_s1.py. Kadr d z odsłoniętym sprzętem."""
import json
import math
import os
import random
import sys
from pathlib import Path

if "--factory-startup" not in sys.argv:                 # bez tego read_factory_settings wyłącza dodatki i Blender kasuje biblioteki Bonsai
    sys.exit("Uruchomić: blender -b --factory-startup -P render_salon_s1.py -- [kadry]")

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_sypialnia as RS  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "02_Kondygnacje" / "01_Parter" / "1.09_Salon" / "S1" / "02_wnetrze"
D = json.loads((ROOT / "Srodowisko" / "_build" / "S1" / "scena.json").read_text("utf8"))
PRE = ROOT / "Srodowisko/_build/S1"
MM = 0.001
H, XE, YS, XW = D["H"], D["E"], D["S"], D["W"]
YN = -12613


def fornir_rtv():
    """F2 z lokalnych map Poly Haven CC0. Kierunek włókien po szerokości szafki."""
    m = RS.M("F2 · dąb mat")
    mapping = m.n("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (.65, .65, .65)
    mapping.inputs["Rotation"].default_value = (math.pi/2, 0, 0)
    m.l(m.n("ShaderNodeTexCoord").outputs["Object"], mapping.inputs["Vector"])

    def mapa(typ):
        plik = RS.ZEWN / "oak_veneer_01" / f"oak_veneer_01_{typ}_2k.jpg"
        tex = m.n("ShaderNodeTexImage", projection="BOX", projection_blend=.18)
        tex.image = bpy.data.images.load(str(plik), check_existing=True)
        tex.image.colorspace_settings.name = "sRGB" if typ=="diff" else "Non-Color"
        m.l(mapping.outputs[0], tex.inputs["Vector"])
        return tex.outputs["Color"]

    ton = m.n("ShaderNodeHueSaturation")
    ton.inputs["Value"].default_value = .88
    ton.inputs["Saturation"].default_value = .8
    m.l(mapa("diff"), ton.inputs["Color"])
    ao = m.n("ShaderNodeAmbientOcclusion", samples=8)
    ao.inputs["Distance"].default_value = .2
    m.l(ton.outputs[0], ao.inputs["Color"])
    shader = m.bsdf(kol=m.mnoz(ton.outputs[0], ao.outputs["AO"], .22), powl=.08)
    szorst = m.n("ShaderNodeMapRange")
    szorst.inputs["To Min"].default_value = .28
    szorst.inputs["To Max"].default_value = .56
    m.l(mapa("rough"), szorst.inputs["Value"])
    m.l(szorst.outputs[0], shader.inputs["Roughness"])
    relief = m.n("ShaderNodeNormalMap")
    relief.inputs["Strength"].default_value = .35
    m.l(mapa("nor_gl"), relief.inputs["Color"])
    m.l(relief.outputs[0], shader.inputs["Normal"])
    return m.m


def materialy(pora):
    M = RS.materialy("dzien" if pora == "dzien" else "wieczor")
    led = 7.0 if pora != "dzien" else .5
    M.update({
        "podloga": RS.drewno("P2 deska dąb", "BC9A72", "y", .38, deska=(2000, 180)),
        "gres": RS.lakier("P1 gres jasny", "D9D3C9", .45, ziarno=.03),
        "spiek": RS.lakier("Spiek jasny", "E6E0D6", .32, ziarno=.05),
        "boucle": RS.tkanina("Sofia tkanina strukturalna", "D9D1C3", sheen=.5, skala=420, wyp=1.2, szorst=.95, plamy=.05),
        "fotel": RS.tkanina("Fotelik bouclé", "CBBCA6", sheen=.55, skala=380, wyp=1.4, szorst=.95, plamy=.05),
        "dab_x": RS.drewno("Dąb naturalny mat (x)", "C39C6E", "x", .42), "dab_y": RS.drewno("Dąb naturalny mat (y)", "C39C6E", "y", .42),
        "dab_perf": RS.drewno("Dąb perforowany", "A98560", "y", .5),
        "kolumna": RS.lakier("Kolumna grafit", "2B2C2F", .42), "membrana": RS.lakier("Membrana", "141516", .6),
        "wklad": RS.metal("Wkład stal czarna", "1D1E20", .5, .6), "szamot": RS.lakier("Szamot", "3A302A", .9, ziarno=.05),
        "ogien": RS.emisja("Ogień", (1.0, .42, .12), 22.0 if pora != "dzien" else 0.0),
        "polano": RS.drewno("Polano", "6E5338", "z", .8),
        "poduszka1": RS.tkanina("Poduszka szałwia", "8A977F", sheen=.4, skala=600, wyp=.6),
        "poduszka2": RS.tkanina("Poduszka len", "D8CFC0", sheen=.3, skala=520, wyp=.7),
        "pled": RS.tkanina("Pled wełna", "B9A58A", sheen=.4, skala=300, wyp=1.1),
        "druk1": RS.lakier("Druk — pejzaż szałwia", "9AA595", .7), "druk2": RS.lakier("Druk — pejzaż piasek", "C9B49A", .7),
        "passe": RS.lakier("Passe-partout", "F3F0EA", .85),
        "taras": RS.drewno("Taras deska", "6F5E4E", "x", .7, deska=(2000, 140)), "trawa": RS.lakier("Trawa", "4A5E33", .95, ziarno=.08),
        "led_s3": RS.emisja("LED S3", RS.temp(2700), led), "led_s4": RS.emisja("LED S4", RS.temp(2700), led),
        "stol": RS.drewno("Stół dąb", "C39C6E", "x", .42),
    })
    M["dab_y"] = fornir_rtv()
    M["plotno"] = RS.tkanina("Siatka akustyczna taupe", "756454", skala=900, wyp=.6)
    M["mineral"] = RS.tynk("Panel · ciepły mineralny mat", "C5BBAA")
    M["szklo_cz"] = RS.lakier("Ekran satynowy", "101113", .24)
    return M


# ====================================================================== powłoka
def powloka(M, pora):
    T = M["tynk"]
    RS.box("Posadzka_P2", (XW, YS, -40, XE, D["granica_p2"], 0), M["podloga"], bevel=0)
    RS.box("Posadzka_P1", (5575, D["granica_p2"], -40, 11525, -8574, 0), M["gres"], bevel=0)
    RS.box("Posadzka_P1_kominek", (11525, D["granica_p2"], -40, XE, D["kominek"]["zabudowa"][3], 0), M["gres"], bevel=0)    # także pod wnęką kominka
    RS.box("Strop", (5400, YS - 300, H, 14000, -8300, H + 200), M["sufit"], bevel=0)
    x0, _, x1, _ = D["O5"]["rect"]
    zt = 2300
    RS.box("SZ6", (XW - 300, YS - 255, 0, x0, YS, H), T, bevel=0)
    RS.box("SZ7", (x1, YS - 255, 0, XE + 200, YS, H), T, bevel=0)
    RS.box("SZ_nad_O5", (x0, YS - 255, zt, x1, YS, H), T, bevel=0)
    RS.box("SZ5", (XW - 255, YS, 0, XW, -13185, H), T, bevel=0)
    RS.box("SW18", (XE, YS, 0, XE + 200, -11600, H), T, bevel=0)
    # jadalnia: ściana płd. z oknem O6, wsch. ściana nad kominkiem do kuchni, tło
    o6 = D["O6"]["rect"]
    RS.box("SZ4", (8820, -13440, 0, XW, -13185, H), T, bevel=0)
    RS.box("J_pld_nad_O6", (o6[0], -13440, 2300, o6[2], -13185, H), T, bevel=0)
    RS.box("J_pld_zach", (5575, -13440, 0, o6[0], -13185, H), T, bevel=0)
    RS.box("SW19a", (11525, -11779, 0, 11660, -8574, H), T, bevel=0)
    RS.box("SW19b", (11525, -11794, 1, XE, -11660, H), T, bevel=0)
    RS.box("J_pln", (5400, -8700, 0, 11700, -8574, H), T, bevel=0)
    RS.box("J_zach", (5400, -13440, 0, 5575, -8574, H), T, bevel=0)
    okno(M, "O5", x0, x1, YS - 140, zt, podzial=D["O5"]["podzial"][0])
    okno(M, "O6", o6[0], o6[2], -13320, 2300, podzial=.5)
    # na zewnątrz: taras przy salonie
    RS.box("Taras", (XW - 300, YS - 1900, -60, XE + 300, YS - 255, -20), M["taras"], bevel=0)
    for x in (XW, XE-12):
        RS.box("Listwa", (x, YS, 0, x+12, -13185, 65), T, 1)
    if pora != "dzien":
        return
    RS.box("Trawnik", (-9000, -46000, -200, 32000, YS - 1900, -85), M["trawa"])
    for i, x in enumerate((11000,)):
        RS.gltf("tree_small_02", 4300 + i * 340, x, -25400 + i * 340, -100, i * 1.7)
    for i, x in enumerate(range(6100, 18500, 1120)):
        RS.gltf("shrub_04", 1900 + (i % 3) * 310, x, -22100 + (i % 2)*410, -100, i)


def okno(M, nm, x0, x1, yc, zt, podzial=.5):
    fr = M["woodec"]
    RS.box(f"{nm}_rama_L", (x0, yc - 40, 0, x0 + 90, yc + 40, zt), fr)
    RS.box(f"{nm}_rama_P", (x1 - 90, yc - 40, 0, x1, yc + 40, zt), fr)
    RS.box(f"{nm}_rama_G", (x0, yc - 40, zt - 90, x1, yc + 40, zt), fr)
    RS.box(f"{nm}_prog", (x0, yc - 40, 0, x1, yc + 40, 30), fr)
    xs = x0 + (x1 - x0) * podzial
    RS.box(f"{nm}_slupek", (xs - 55, yc - 40, 0, xs + 55, yc + 40, zt), fr)
    for k, (a, b) in enumerate(((x0 + 90, xs - 55), (xs + 55, x1 - 90))):
        for y in (yc+8, yc+34):
            for x in (a, b-9):
                RS.box("EPDM", (x, y, 30, x+9, y+5, zt-90), M["czarny"], 1)
            for z in (30, zt-99):
                RS.box("EPDM", (a, y, z, b, y+5, z+9), M["czarny"], 1)
        o = RS.box(f"Okno_szyba_{nm}{k}", (a, yc - 3, 30, b, yc + 3, zt - 90), M["szyba"], bevel=0)
        o.visible_shadow = False
    if nm == "O5":                                                # klamka skrzydła RU od strony salonu
        for x in (xs+55, x1-132):
            RS.box("Profil RU", (x,yc+10,30,x+42,yc+59,zt-90),fr)
        RS.box("Rozeta", (x1-129, yc+59, 1120, x1-99, yc+74, 1200), M["czarny"])
        RS.walec("Trzpień", (x1-114,1160), 11, yc+74, yc+120, M["czarny"], "y")
        RS.walec("Klamka", (x1-114, yc+120), 11, 1040,1170, M["czarny"])


# ====================================================================== meble
def sofa_sofia(M):
    """Westwing Sofia z szezlongiem 4-os.: obłe moduły na nóżkach 25 mm, szezlong od okna, podłokietnik od jadalni, puf jako podnóżek."""
    s = D["sofa"]
    x0, (y0, y1) = s["plecy_x"], s["y"]
    gl, nogi, op, pl = s["glebokosc"], s["nogi"], s["oparcie"][0], s["podlokietnik"]
    for xx in (x0 + 90, x0 + gl - 110):
        for yy in (y0 + 90, y0 + 1600, y1 - 110):
            RS.walec(f"SOF_noga{xx}{yy}", (xx, yy), 22, 0, nogi, M["czarny"], seg=16)
    RS.miekki("SOF_baza", (x0, y0, nogi, x0 + gl, y1, 300), M["boucle"], r=110, seg=8, subsurf=1)
    RS.miekki("SOF_oparcie", (x0, y0, nogi, x0 + 270, y1 - pl + 60, op), M["boucle"], r=130, seg=8, subsurf=1)
    RS.miekki("SOF_podlokietnik", (x0, y1 - pl, nogi, x0 + gl, y1, 600), M["boucle"], r=105, seg=8, subsurf=1)
    yy = y0
    for i, m_ in enumerate(s["moduly"]):
        a, b = yy + (25 if i == 0 else 4), yy + m_ - (4 if i < len(s["moduly"]) - 1 else pl + 4)
        RS.miekki(f"SOF_siedzisko{i}", (x0 + 240, a, 290, x0 + gl - 15, b, s["siedzisko"]), M["boucle"], r=95, seg=8, subsurf=1)
        yy += m_
    for k, (yc, m, kat) in enumerate(((y1 - pl - 330, "poduszka1", 8), (-15060, "poduszka2", -5), (y0 + 380, "poduszka2", 6))):
        o = RS.miekki(f"SOF_poduszka{k}", (x0 + 270, yc - 230, s["siedzisko"], x0 + 400, yc + 230, s["siedzisko"] + 420), M[m], r=90, seg=6, subsurf=1, disp=.006, disp_skala=.1)
        o.rotation_euler = (0, math.radians(-12), math.radians(kat))
    RS.plachta("SOF_pled", M["pled"], x0 + 300, x0 + gl + 40, y0 + 120, y0 + 900, s["siedzisko"] + 25, 250, zwis=60, gr=8, fala=(260, 7), puch=4, seed=6, nogi=True)
    p = D.get("podnozek")
    if p:
        (px, py), (w, d, h) = p["xy"], p["wym"]
        for xx in (px - w / 2 + 90, px + w / 2 - 90):
            for yy in (py - d / 2 + 90, py + d / 2 - 90):
                RS.walec(f"PUF_noga{xx}{yy}", (xx, yy), 20, 0, nogi, M["czarny"], seg=16)
        RS.miekki("PUF_Sofia", (px - w / 2, py - d / 2, nogi, px + w / 2, py + d / 2, h), M["boucle"], r=120, seg=8, subsurf=1)


def fotelik(M, xy=None, kat=None):
    f = D["fotelik"]
    x, y = xy or f["xy"]
    k = f["kat"] if kat is None else kat
    przed = set(bpy.data.objects)
    w, d = f["wym"][0] / 2, f["wym"][1] / 2
    for xx in (-w + 90, w - 90):
        for yy in (-d + 90, d - 110):
            RS.walec(f"FOT_noga{xx}{yy}", (xx, yy), 13, 0, 160, M["dab_x"], seg=16)
    RS.miekki("FOT_siedzisko", (-w + 40, -d + 10, 150, w - 40, d - 80, 430), M["fotel"], r=110, seg=8, subsurf=1)
    RS.miekki("FOT_oparcie", (-w, d - 210, 150, w, d, 760), M["fotel"], r=120, seg=8, subsurf=1)
    for s in (-1, 1):
        RS.miekki(f"FOT_bok{s}", ((-w if s < 0 else w - 150), -d + 40, 150, (-w + 150 if s < 0 else w), d - 60, 620), M["fotel"], r=90, seg=8, subsurf=1)
    nowe = [o for o in bpy.data.objects if o not in przed]
    kor = bpy.data.objects.new("FOTELIK", None)
    bpy.context.collection.objects.link(kor)
    for o in nowe:
        o.parent = kor
    kor.rotation_euler = (0, 0, math.radians(k))
    kor.location = Vector((x * MM, y * MM, 0))


def stolik(M):
    s = D["stolik"]
    x, y = s["xy"]
    sx, sy, h = s["wym"]
    o = RS.walec("STO_blat", (x, y), sy / 2, h - 40, h, M["dab_y"], seg=96)
    o.scale = (sx / sy, 1, 1)
    bv = o.modifiers.new("Bevel", "BEVEL")
    bv.width, bv.segments = .006, 3
    o = RS.walec("STO_podstawa", (x, y), sy / 2 * .62, 0, h - 40, M["dab_y"], seg=96)
    o.scale = (sx / sy, 1, 1)
    RS.gltf("ceramic_vase_01", 260, x - 60, y + 260, h)
    RS.box("STO_ksiazka1", (x - 120, y - 330, h, x + 120, y - 20, h + 28), M["passe"], bevel=2)
    RS.box("STO_ksiazka2", (x - 105, y - 310, h + 28, x + 105, y - 60, h + 50), M["druk1"], bevel=2)


def dywan(M):
    x, y = D["dywan"]["x"], D["dywan"]["y"]
    RS.miekki("Dywan", (x[0], y[0], 0, x[1], y[1], 12), M["dywan"], r=5, seg=2)


def strefa_tv(M, pora):
    p, r, t = D["panel"], D["rtv"], D["tv"]
    xr = XE - r["gl"]
    n, h, ply = r["spod"], r["h"], r["plyta"]
    y0, y1 = r["y"]
    m = (y1-y0)/r["moduly"]
    oak = M["dab_y"]
    for z in (n, h-ply):
        RS.box("RTV_plyta", (xr+20, y0, z, XE-r["tyl"], y1, z+ply), oak, 1.5)
    for i in range(5):
        a = min(y1-ply, max(y0, y0+m*i-ply/2))
        RS.box("RTV_bok", (xr+20, a, n+ply, XE-r["tyl"], a+ply, h-ply), oak, 1)
    for i in range(4):
        a, b = y0+i*m+r["fuga"]/2, y0+(i+1)*m-r["fuga"]/2
        if i in (1, 2):
            yc = (a+b)/2
            z = n+ply
            if i == 1:
                RS.box("Amplituner", (xr+34, yc-217, z+8, xr+373, yc+217, z+151), M["czarny"], 3)
                for dy in (-161, 161):
                    RS.walec("Regulator", (yc+dy, z+83), 31, xr+21, xr+34, M["kolumna"], "x")
                RS.box("OLED", (xr+32, yc-81, z+66, xr+34, yc+81, z+115), M["szklo_cz"])
                for j in range(8):
                    RS.walec("Klawisz", (yc-70+j*20,z+40), 5, xr+30, xr+34, M["kolumna"], "x")
            else:
                RS.miekki("Konsola", (xr+42, yc-183, z, xr+282, yc+183, z+88), M["biel"], 18)
                RS.miekki("Konsola szczelina", (xr+40, yc-184, z+28, xr+284, yc+184, z+60), M["czarny"], 12)
            if OTWARTE:
                continue
        RS.box("RTV_front", (xr, a, n+2, xr+r["front"], b, h-ply-r["pod_blatem"]), M["plotno"] if i in (1, 2) else oak, 1)
    RS.box("PANEL_TV", (XE-p["gl"], y0, p["z"][0], XE-p["gl"]+19, y1, p["z"][1]), M["mineral"], 3)
    RS.box("PANEL_ruszt", (XE-p["gl"]+19, y0+55, p["z"][0]+55, XE, y1-55, p["z"][1]-55), M["cokol"])
    if START:
        t = dict(t, wym=[1890,1080,90], spod=t["spod"]+t["wym"][1]/2-540)
    tw = t["wym"]
    xt = XE - p["gl"] - tw[2]
    RS.box("TV_korpus", (xt + 6, t["os_y"] - tw[0] / 2, t["spod"], XE - p["gl"], t["os_y"] + tw[0] / 2, t["spod"] + tw[1]), M["czarny"], bevel=3)
    RS.box("TV_ekran", (xt, t["os_y"] - tw[0] / 2 + 6, t["spod"] + 6, xt + 6, t["os_y"] + tw[0] / 2 - 6, t["spod"] + tw[1] - 6), M["ekran_on"] if pora=="film" else M["szklo_cz"], bevel=0)
    kw, kd, kh = D["kolumny"]["wym"]
    for j, yc in enumerate(D["kolumny"]["y"]):
        x1 = XE - D["kolumny"]["od_sciany"]
        RS.miekki(f"KOL{j}", (x1 - kd, yc - kw / 2, 0, x1, yc + kw / 2, kh), M["kolumna"], r=30, seg=5)
        for zz, rr in ((kh - 140, 22), (kh - 330, 70), (kh - 560, 70)):
            o = RS.walec(f"KOL{j}_gl{zz}", (yc, zz), rr, x1 - kd - 4, x1 - kd + 2, M["membrana"], os_="x", seg=48)
            for pl in o.data.polygons:                               # płaska membrana, bez wygładzania walca
                pl.use_smooth = False
            o = RS.walec(f"KOL{j}_ring{zz}", (yc, zz), rr + 12, x1 - kd - 2, x1 - kd + 1, M["czarny"], os_="x", seg=48)
            for pl in o.data.polygons:
                pl.use_smooth = False
    fx, fy = D["fikus"]["xy"]
    przed = set(bpy.data.objects)
    RS.fikus(M, 0, 0, 0, 1800 / 1.9, seed=23)
    nowe = [o for o in bpy.data.objects if o not in przed]
    kor = bpy.data.objects.new("FIKUS", None)
    bpy.context.collection.objects.link(kor)
    for o in nowe:
        if o.parent is None:
            o.parent = kor
    kor.scale = (1.9, 1.9, 1.9)
    kor.location = Vector((fx * MM, fy * MM, 0))


def kominek(M, pora):
    k = D["kominek"]
    x0, y0, x1, y1 = k["zabudowa"]
    wx0, wy0, wx1, wy1 = k["wklad"]["rect"]
    z0, z1 = k["wklad"]["z"]
    S = M["spiek"]
    wz, wg = k["wneka"]["z"][1], k["wneka"]["gl"]
    RS.box("KOM_lawa", (x0, y0, wz, x1, y1, z0), S, bevel=2)
    RS.box("KOM_cokol", (x0 + wg, y0 + wg, 0, x1, y1, wz), S, bevel=0)     # jasny tył wnęki, od niego odbija się LED
    RS.box("KOM_gora", (x0, y0, z1, x1, y1, H), S, bevel=2)
    RS.box("KOM_tyl", (wx1, wy1, z0, x1, y1, z1), S, bevel=0)
    RS.box("KOM_mid", (wx1, y0, z0, k["drewno"]["rect"][0], wy1, z1), S, bevel=1)
    dr = k["drewno"]["rect"]
    RS.box("KOM_drewno_tyl", (dr[0], dr[3], z0, dr[2], y1, z1), S, bevel=0)
    RS.box("KOM_prawy", (dr[2], y0, z0, x1, y1, z1), S, bevel=1)
    # wkład: komora, szyby S i W, palenisko
    RS.box("KOM_wklad_tyl", (wx0 + 40, wy0 + 40, z0, wx1, wy1, z0 + 40), M["wklad"], bevel=0)
    RS.box("KOM_wklad_scianki", (wx0 + 40, wy1 - 40, z0, wx1, wy1, z1), M["szamot"], bevel=0)
    RS.box("KOM_wklad_bok", (wx1 - 40, wy0 + 40, z0, wx1, wy1, z1), M["szamot"], bevel=0)
    RS.box("KOM_wklad_gora", (wx0, wy0, z1 - 60, wx1, wy1, z1), M["wklad"], bevel=0)
    RS.box("KOM_rama_S", (wx0, wy0, z0, wx1, wy0 + 30, z0 + 40), M["wklad"], bevel=0)
    RS.box("KOM_rama_W", (wx0, wy0, z0, wx0 + 30, wy1, z0 + 40), M["wklad"], bevel=0)
    RS.box("KOM_rama_naroze", (wx0, wy0, z0, wx0 + 30, wy0 + 30, z1), M["wklad"], bevel=0)
    o = RS.box("Okno_szyba_kom_S", (wx0 + 30, wy0 + 10, z0 + 40, wx1 - 40, wy0 + 16, z1 - 60), M["szyba"], bevel=0)
    o.visible_shadow = False
    o = RS.box("Okno_szyba_kom_W", (wx0 + 10, wy0 + 30, z0 + 40, wx0 + 16, wy1 - 40, z1 - 60), M["szyba"], bevel=0)
    o.visible_shadow = False
    rnd = random.Random(4)
    for i in range(3):
        cx, cy = (wx0 + wx1) / 2 + rnd.uniform(-120, 120), (wy0 + wy1) / 2 + rnd.uniform(-60, 60)
        o = RS.walec(f"KOM_polano{i}", (cy, z0 + 90 + i * 40), 45, cx - 220, cx + 220, M["polano"], os_="x", seg=20)
        o.rotation_euler = (0, math.radians(90), math.radians(rnd.uniform(-25, 25)))
    pk = k["polka"]
    RS.box("KOM_polka", (x0, y0 - pk["wysuniecie"], pk["z"][0], x1, y0 + 20, pk["z"][1]), M["dab_x"], bevel=1.5)
    for i in range(3):                                            # polana we wnęce
        for j in range(4):
            RS.walec(f"KOM_drewno{i}{j}", (dr[0] + 80 + j * 145, z0 + 70 + i * 130), 60, dr[1] + 10, dr[3] - 10, M["polano"], os_="y", seg=20)
    sc = k["schowek"]["rect"]
    RS.box("KOM_schowek", (sc[0], y0 - 2, wz + 20, sc[2], y0, z0 - 25), M["spiek"], bevel=1)


def karnisz(M, pora):
    k = D["karnisz"]
    x0, y0, x1, y1 = k["rect"]
    RS.box("KAR_maskownica", (x0, y0 + 140, k["z"][0], x1, y1, H), M["biel"], bevel=1)
    RS.box("KAR_LED", (x0 + 30, y0 + 120, k["z"][0] + 20, x1 - 30, y0 + 140, k["z"][0] + 30), M["led_s3"] if pora == "wieczor" else M["led_off"], bevel=0)
    z = k["zaslona"]
    if pora == "dzien":
        RS.zaslona("ZAS_L", (z["od"], y0 + 20, 25, z["od"] + z["pakiet_l"], y0 + 110, k["z"][0]), M["zaslona"])
        RS.zaslona("ZAS_P", (z["do"] - z["pakiet_p"], y0 + 20, 25, z["do"], y0 + 110, k["z"][0]), M["zaslona"])
    else:
        RS.zaslona("ZAS", (z["od"], y0 + 30, 25, z["do"], y0 + 100, k["z"][0]), M["zaslona"])


def obrazy(M):
    for k, yc in enumerate((-14420, -15040, -15660)):
        RS.box(f"OBR_rama{k}", (XW, yc - 260, 1300, XW + 26, yc + 260, 1980), M["dab_x"], bevel=1)
        RS.box(f"OBR_passe{k}", (XW + 26, yc - 245, 1315, XW + 28, yc + 245, 1965), M["passe"], bevel=0)
        RS.box(f"OBR_druk{k}", (XW + 28, yc - 170, 1420, XW + 29, yc + 170, 1860), M["druk1" if k != 1 else "druk2"], bevel=0)


def jadalnia(M):
    st = D["stol"]
    x, y = st["xy"]
    w, d, h = st["wym"]
    RS.box("J_stol_blat", (x - w / 2, y - d / 2, h - 30, x + w / 2, y + d / 2, h), M["stol"], bevel=2)
    for xx in (x - w / 2 + 80, x + w / 2 - 140):
        RS.box(f"J_stol_noga{xx}", (xx, y - d / 2 + 80, 0, xx + 60, y + d / 2 - 80, h - 30), M["stol"], bevel=2)
    kw, kd, kh = D["krzeslo"]
    for i, (cx, cy) in enumerate(D["krzesla"]):
        s = 1 if cy < y else -1                                   # oparcie od strony przeciwnej do stołu
        RS.miekki(f"J_krz{i}_s", (cx - kw / 2, cy - kd / 2, 420, cx + kw / 2, cy + kd / 2, 480), M["fotel"], r=40, seg=4)
        yb = cy - s * kd / 2
        RS.miekki(f"J_krz{i}_o", (cx - kw / 2, min(yb, yb + s * 60), 480, cx + kw / 2, max(yb, yb + s * 60), kh), M["fotel"], r=30, seg=4)
        for dx in (-kw / 2 + 40, kw / 2 - 40):
            for dy in (-kd / 2 + 40, kd / 2 - 40):
                RS.walec(f"J_krz{i}_n{dx}{dy}", (cx + dx, cy + dy), 12, 0, 420, M["czarny"], seg=12)


def sufit_i_osprzet(M, pora):
    P = D["punkty"]
    for k in ("J4d", "S1a", "S1b", "S1c", "S1d"):
        x, y, _ = P[k]
        # Osłona natynkowa z rzeczywistym otworem oraz cofniętym źródłem.
        ob = D["oswietlenie"]
        z = H-ob["wysokosc"]
        RS.walec(k, (x, y), 34, z+ob["cofniecie"], H, M["biel"])
        RS.walec(k+"_LED", (x, y), ob["zrodlo"]/2, z+ob["cofniecie"]-1, z+ob["cofniecie"], M["oczko_on"] if pora=="wieczor" else M["oczko_off"])
        for rad, mat in ((34, "biel"), (ob["otwor"]/2, "czarny")):
            bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=rad*MM, depth=ob["cofniecie"]*MM,
                end_fill_type="NOTHING", location=(x*MM,y*MM,(z+ob["cofniecie"]/2)*MM))
            tube = bpy.context.object
            tube.data.materials.append(M[mat])
            if mat=="biel":
                solid=tube.modifiers.new("Ścianka","SOLIDIFY")
                solid.thickness=.0159
    for k in ("DET06",):
        x, y, _ = P[k]
        RS.walec(k, (x, y), 50, H - 45, H, M["biel"], seg=32)
    for i, yn in enumerate((-15060, -16650)):                   # N-1.09, N-1.09b (P-327)
        RS.walec(f"N109_{i}", (12300, yn), 110, H - 8, H, M["biel"], seg=48)
    x, y, z = P["KL24"]
    RS.box("KL24", (x,y-45,z-45,x+7,y+45,z+45), M["kaszmir"], 1)              # P-333: jeden klawisz LED, TS08 pod nim
    for dy, n in ((0, 1),):
        for i in range(n):
            a, b, h = (y+dy-27, y+dy+27, 54) if n == 1 else (y+dy-27+(i//(n//2))*27.5, y+dy-.5+(i//(n//2))*27.5, 108/n)
            v = z+27-(i%max(1,n//2)+1)*h
            RS.box("Klawisz", (x+7,a,v+.5,x+11,b,v+h-.5), M["kaszmir"], .8)
    x,y,z = P["PIR03"]
    RS.miekki("PIR03", (x-52,y-32,z-58,x,y+32,z+58), M["biel"], 13)
    RS.miekki("Soczewka", (x-61,y-32,z-39,x-44,y+25,z+19), M["osprzet"], 8)
    for k in ("GN16", "GN59"):
        x,y,z = P[k]
        w = 80
        RS.box(k, (x,y-w,z-42,x+9,y+w,z+42), M["osprzet"], 2)
        if True:
            for j in (-36,36):
                RS.walec("Gniazdo", (y+j,z), 21, x+9,x+11,M["kaszmir"],"x")


def scena(pora, opcje=()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "CUDA"
    pr.get_devices()
    for d_ in pr.devices:
        d_.use = d_.type == "CUDA"
    assert any(d_.use for d_ in pr.devices)
    sc.cycles.device = "GPU"
    M = materialy(pora)
    powloka(M, pora)
    dywan(M)
    sofa_sofia(M)
    fotelik(M)
    stolik(M)
    strefa_tv(M, pora)
    kominek(M, pora)
    karnisz(M, pora)
    obrazy(M)
    jadalnia(M)
    sufit_i_osprzet(M, pora)
    RS.swiat("seans" if pora=="film" else pora)
    swiatla(pora)
    return sc


def swiatla(pora):
    col = bpy.context.collection

    def area(nm, loc, tgt, sx, sy, e, kol=RS.temp(2700), portal=False):
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, "RECTANGLE", sx * MM, sy * MM, kol
        if portal:
            ld.cycles.is_portal = True
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.location = Vector([v * MM for v in loc])
        o.rotation_euler = (Vector([v * MM for v in tgt]) - o.location).to_track_quat("-Z", "Y").to_euler()
        if not portal:
            o.visible_glossy = False
            o.visible_camera = False

    x0, _, x1, _ = D["O5"]["rect"]
    o6 = D["O6"]["rect"]
    if pora == "dzien":
        d = bpy.data.lights.new("Slonce", "SUN")
        d.energy, d.angle, d.color = 1.8, math.radians(2.5), RS.temp(5200)
        o = bpy.data.objects.new("Slonce", d)
        col.objects.link(o)
        az, h = math.radians(205), math.radians(24)
        o.rotation_euler = Vector((math.sin(az) * math.cos(h), math.cos(az) * math.cos(h), math.sin(h))).to_track_quat("Z", "Y").to_euler()
        area("Portal_O5", ((x0 + x1) / 2, YS - 120, 1150), ((x0 + x1) / 2, YS + 2000, 1150), x1 - x0, 2300, 1, portal=True)
        area("Portal_O6", ((o6[0] + o6[2]) / 2, -13300, 1150), ((o6[0] + o6[2]) / 2, -11000, 1150), o6[2] - o6[0], 2300, 1, portal=True)
        return
    def pas(nm, p0, p1, tgt, szer, e, kol=RS.temp(2700)):
        """Taśma LED od p0 do p1 świecąca w stronę tgt (jawna orientacja, także pionowo w dół)."""
        from mathutils import Matrix
        a0, a1, t = (Vector([v * MM for v in q]) for q in (p0, p1, tgt))
        c = (a0 + a1) / 2
        xl = (a1 - a0).normalized()
        zl = -(t - c).normalized()
        xl = (xl - xl.dot(zl) * zl).normalized()
        yl = zl.cross(xl)
        ld = bpy.data.lights.new(nm, "AREA")
        ld.energy, ld.shape, ld.size, ld.size_y, ld.color = e, "RECTANGLE", (a1 - a0).length, szer * MM, kol
        o = bpy.data.objects.new(nm, ld)
        col.objects.link(o)
        o.matrix_world = Matrix(((xl.x, yl.x, zl.x, c.x), (xl.y, yl.y, zl.y, c.y), (xl.z, yl.z, zl.z, c.z), (0, 0, 0, 1)))
        o.visible_glossy = False
        o.visible_camera = False

    k = D["karnisz"]
    zk = k["z"][0] + 15
    a, c, e = D["oswietlenie"]["sceny"]["Film" if pora=="film" else "Rozmowa"]
    if c:
        pas("S3_LED", (XW+60, YS+130, zk), (XE-60, YS+130, zk), ((XW+XE)/2, YS+40, 0), 16, 68*c)
    kz = D["kominek"]                                             # S5: wnęka pod kominkiem, świeci na cofnięty cokół i posadzkę (P-287)
    (kx0, ky0, kx1, ky1), wz, wg = kz["zabudowa"], kz["wneka"]["z"][1], kz["wneka"]["gl"]
    if c:
        pas("S5_S", (kx0+30, ky0+25, wz-6), (kx1-20, ky0+25, wz-6), ((kx0+kx1)/2, ky0+wg, 15), 10, 14*c)
        pas("S5_W", (kx0+25, ky0+30, wz-6), (kx0+25, ky1-10, wz-6), (kx0+wg, (ky0+ky1)/2, 15), 10, 6*c)
    p = D["panel"]
    for i, z in enumerate(p["z"]):
        z += 20 if i==0 else -20
        pas("S4", (XE-25,p["y"][0]+60,z), (XE-25,p["y"][1]-60,z), (XE+25,D["tv"]["os_y"],z+(90 if i else -90)), 12, (10 if pora=="film" else 26)*e, RS.temp(6500 if pora=="film" else 2700))
    for k, scale in (("S1a",a),("S1b",a),("S1c",a),("S1d",a)):
        if not scale:
            continue
        x,y,_ = D["punkty"][k]
        ld=bpy.data.lights.new(k, "SPOT")
        ld.energy=scale*(35 if k=="S1b" else 50)
        ld.color=RS.temp(2400)
        ld.spot_size=math.radians({"S1b":30}.get(k,52))
        ld.spot_blend=.85
        ld.shadow_soft_size=.01
        o=bpy.data.objects.new(k,ld)
        col.objects.link(o)
        o.location=Vector((x*MM,y*MM,(H-101)*MM))
        if k=="S1b":
            o.rotation_euler.x=math.radians(12)


EV = {"dzien": 1.18, "wieczor": .7, "film": 1.25}
BALANS = {"film": (5200, 0), "dzien": (5450, 12), "wieczor": (3350, -14)}
KADRY = {  # nazwa: (oko, cel, ogniskowa, pora, korekta EV)
    "S1_a_Salon_od_jadalni_Dzien": ((10740,-12160,1530),(11200,-16100,1030),20,"dzien",0),
    "S1_b_Sciana_TV_i_kominek_Dzien": ((9570,-15700,1250),(13445,-14430,1160),21,"dzien",0),
    "S1_c_Wieczor_Zaslona_LED": ((13060,-12890,1480),(10400,-16300,1050),21,"wieczor",0),
    "S1_d_RTV_Serwis": ((11050,-16350,940),(13445,-15060,755),26,"dzien",0),
    "S1_e_Film": ((9875,-15065,1030),(13445,-15060,1190),24,"film",0),
    "S1_g_Kominek_Wieczor": ((9900,-14650,1150),(12350,-12350,760),26,"wieczor",0),
    "S1_f_Rozmowa": ((9630,-16280,1280),(13445,-14560,1140),23,"wieczor",0),
}


def render(nazwa, spp, szer):
    oko, cel, f, pora, dev = KADRY[nazwa]
    global OTWARTE, START
    START = pora == "dzien"
    OTWARTE = nazwa.startswith("S1_d")
    sc = scena(pora)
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
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = spp, True, (.018 if nazwa[:4] in ("S1_b", "S1_f", "S1_g") else .045)
    cy.adaptive_min_samples = 64 if nazwa[:4] in ("S1_b", "S1_f", "S1_g") else 12
    cy.use_denoising, cy.denoiser = True, "OPENIMAGEDENOISE"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 10, 6, 4, 6, 16
    cy.sample_clamp_indirect = 6.0
    vs = sc.view_settings
    vs.view_transform = "AgX"
    vs.look = "AgX - Medium High Contrast"
    vs.exposure = EV[pora] + dev + float(os.environ.get("SAL_EV", "0"))
    vs.use_white_balance = True
    vs.white_balance_temperature, vs.white_balance_tint = BALANS[pora]
    OUT.mkdir(parents=True, exist_ok=True)
    r.image_settings.file_format = "PNG"
    r.filepath = str((PRE if szer < 1920 else OUT) / f"{nazwa}{os.environ.get('SAL_SUFIKS', '')}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 160
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
