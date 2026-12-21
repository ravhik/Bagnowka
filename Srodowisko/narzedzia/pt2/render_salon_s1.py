# -*- coding: utf-8 -*-
"""Wstępne wizualizacje salonu 1.09 S1, etap 1. Blender 5.2 LTS, Cycles GPU (CUDA).

Geometria z Srodowisko/_build/S1/scena.json (eksport salon_s1.py — te same obrysy co rysunki F-1.09-01…03).
Materiały, bryły, fikus, zasłona i świat — silnik render_sypialnia.py. Sofa Saga, fotelik, stolik, szafka RTV,
panel TV, kolumny i kominek to bryły w wymiarach z karty producenta lub z koncepcji; tło za oknem poglądowe (HDRI CC0).

Uruchomienie:  blender.exe -b --factory-startup --python-exit-code 1 -P render_salon_s1.py -- [kadr ...] [--s próbki] [--w szerokość]
Wyniki: 02_Kondygnacje/01_Parter/1.09_Salon/S1/02_wnetrze."""
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_sypialnia as RS  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "02_Kondygnacje" / "01_Parter" / "1.09_Salon" / "S1" / "02_wnetrze"
D = json.loads((ROOT / "Srodowisko" / "_build" / "S1" / "scena.json").read_text("utf8"))
MM = 0.001
H, XE, YS, XW = D["H"], D["E"], D["S"], D["W"]
YN = -12613


def materialy(pora):
    M = RS.materialy("dzien" if pora == "dzien" else "wieczor")
    led = 7.0 if pora != "dzien" else .5
    M.update({
        "podloga": RS.drewno("P2 deska dąb", "BC9A72", "x", .38, deska=(2000, 180)),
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
    return M


# ====================================================================== powłoka
def powloka(M):
    T = M["tynk"]
    RS.box("Posadzka_P2", (XW, YS, -40, XE, D["granica_p2"], 0), M["podloga"], bevel=0)
    RS.box("Posadzka_P1", (5575, D["granica_p2"], -40, 11525, -8574, 0), M["gres"], bevel=0)
    RS.box("Posadzka_P1_kominek", (11525, D["granica_p2"], -40, XE, YN, 0), M["gres"], bevel=0)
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
    # dalej tło HDRI (poglądowe) — płaszczyzna trawy odbijała niebo jako blady pas


def okno(M, nm, x0, x1, yc, zt, podzial=.5):
    fr = M["woodec"]
    RS.box(f"{nm}_rama_L", (x0, yc - 40, 0, x0 + 90, yc + 40, zt), fr)
    RS.box(f"{nm}_rama_P", (x1 - 90, yc - 40, 0, x1, yc + 40, zt), fr)
    RS.box(f"{nm}_rama_G", (x0, yc - 40, zt - 90, x1, yc + 40, zt), fr)
    RS.box(f"{nm}_prog", (x0, yc - 40, 0, x1, yc + 40, 30), fr)
    xs = x0 + (x1 - x0) * podzial
    RS.box(f"{nm}_slupek", (xs - 55, yc - 40, 0, xs + 55, yc + 40, zt), fr)
    for k, (a, b) in enumerate(((x0 + 90, xs - 55), (xs + 55, x1 - 90))):
        o = RS.box(f"Okno_szyba_{nm}{k}", (a, yc - 3, 30, b, yc + 3, zt - 90), M["szyba"], bevel=0)
        o.visible_shadow = False
    if nm == "O5":                                                # klamka skrzydła RU od strony salonu
        RS.box("O5_klamka", (x1 - 170, yc + 40, 1050, x1 - 150, yc + 75, 1200), M["czarny"], bevel=1)


# ====================================================================== meble
def sofa(M, zaglowki=(1, 1, 0)):
    s = D["sofa"]
    x0, (y0, y1) = s["plecy_x"], s["y"]
    gl, sz = s["glebokosc"], s["szezlong"]
    ya = y0 + sz["szer"]
    bok = 250
    for xx in (x0 + 70, x0 + gl - 90):
        for yy in (y0 + 80, ya, y1 - 90):
            RS.walec(f"SAG_noga{xx}{yy}", (xx, yy), 11, 0, 125, M["czarny"], seg=16)
    for yy in (y0 + 80, ya - 90):
        RS.walec(f"SAG_nogaO{yy}", (x0 + sz["dl"] - 110, yy), 11, 0, 125, M["czarny"], seg=16)
    RS.miekki("SAG_rama", (x0, ya, 120, x0 + gl, y1, 300), M["boucle"], r=60, seg=6)
    RS.miekki("SAG_rama_otomana", (x0, y0, 120, x0 + sz["dl"], ya + 40, 300), M["boucle"], r=90, seg=6)
    RS.miekki("SAG_oparcie", (x0, y0 + 30, 300, x0 + 210, y1 - bok + 40, 700), M["boucle"], r=80, seg=6, subsurf=1)
    RS.miekki("SAG_bok_N", (x0, y1 - bok, 120, x0 + gl, y1, 640), M["boucle"], r=110, seg=8, subsurf=1)
    RS.miekki("SAG_bok_otomana", (x0 + 200, y0, 290, x0 + sz["dl"], y0 + 170, 520), M["boucle"], r=80, seg=8, subsurf=1)
    RS.miekki("SAG_siedzisko_otomana", (x0 + 200, y0 + 160, 290, x0 + sz["dl"] - 10, ya + 20, 445), M["boucle"], r=60, seg=6, subsurf=1)
    n = 3
    for i in range(n):
        a = ya + 10 + (y1 - bok - ya - 20) * i / n
        b = ya + 10 + (y1 - bok - ya - 20) * (i + 1) / n
        RS.miekki(f"SAG_siedzisko{i}", (x0 + 200, a + 4, 290, x0 + gl - 10, b - 4, 445), M["boucle"], r=60, seg=6, subsurf=1)
        o = RS.miekki(f"SAG_poduszka_opar{i}", (x0 + 170, a + 10, 430, x0 + 340, b - 10, 790), M["boucle"], r=70, seg=6, subsurf=1)
        o.rotation_euler = (0, math.radians(-9), 0)
        z1 = 980 if zaglowki[i] else 800
        o = RS.miekki(f"SAG_zaglowek{i}", (x0 + 70, a + 40, z1 - 200, x0 + 210, b - 40, z1), M["boucle"], r=60, seg=6, subsurf=1)
    o = RS.miekki("SAG_poduszka_opar_ot", (x0 + 170, y0 + 180, 430, x0 + 340, ya - 10, 790), M["boucle"], r=70, seg=6, subsurf=1)
    o.rotation_euler = (0, math.radians(-9), 0)
    RS.miekki("SAG_zaglowek_ot", (x0 + 70, y0 + 210, 780, x0 + 210, ya - 40, 980), M["boucle"], r=60, seg=6, subsurf=1)
    # poduszki dekoracyjne i pled na otomanie
    for k, (yy, m, kat) in enumerate(((y1 - bok - 330, "poduszka1", 8), (y1 - bok - 640, "poduszka2", -6), (ya + 300, "poduszka2", 5))):
        o = RS.miekki(f"SAG_poduszka{k}", (x0 + 300, yy - 230, 445, x0 + 440, yy + 230, 880), M[m], r=80, seg=6, subsurf=1, disp=.006, disp_skala=.1)
        o.rotation_euler = (0, math.radians(-14), math.radians(kat))
    RS.plachta("SAG_pled", M["pled"], x0 + 1150, x0 + sz["dl"] - 40, y0 + 200, ya - 60, 470, 300, zwis=50, gr=8, fala=(260, 7), puch=4, seed=6, nogi=False)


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
    c, n = r["cokol"], r["nogi"]
    RS.box("RTV_cokol", (xr + c, r["y"][0] + 40, 0, XE, r["y"][1] - 40, n), M["tynk"], bevel=1)
    RS.box("RTV_korpus", (xr + 18, r["y"][0], n, XE, r["y"][1], r["h"] - 18), M["dab_y"], bevel=1)
    RS.box("RTV_blat", (xr, r["y"][0], r["h"] - 18, XE, r["y"][1], r["h"]), M["dab_y"], bevel=1.5)
    m = (r["y"][1] - r["y"][0]) / r["moduly"]
    for i in range(r["moduly"]):
        a, b = r["y"][0] + m * i + 2, r["y"][0] + m * (i + 1) - 2
        RS.box(f"RTV_front{i}", (xr, a, n + 3, xr + 18, b, r["h"] - 21), M["dab_perf"] if i in (1, 2) else M["dab_y"], bevel=1)
    RS.box("PANEL_TV", (XE - p["gl"], p["y"][0], p["z"][0], XE, p["y"][1], p["z"][1]), M["tynk"], bevel=2)
    tw = t["wym"]
    xt = XE - p["gl"] - tw[2]
    RS.box("TV_korpus", (xt + 6, t["os_y"] - tw[0] / 2, t["spod"], XE - p["gl"], t["os_y"] + tw[0] / 2, t["spod"] + tw[1]), M["czarny"], bevel=3)
    RS.box("TV_ekran", (xt, t["os_y"] - tw[0] / 2 + 6, t["spod"] + 6, xt + 6, t["os_y"] + tw[0] / 2 - 6, t["spod"] + tw[1] - 6), M["szklo_cz"], bevel=0)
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
    RS.box("KOM_lawa", (x0, y0, 0, x1, y1, z0), S, bevel=2)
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
    if pora != "dzien":
        RS.miekki("KOM_ogien", ((wx0 + wx1) / 2 - 220, (wy0 + wy1) / 2 - 120, z0 + 120, (wx0 + wx1) / 2 + 220, (wy0 + wy1) / 2 + 120, z0 + 420),
                  M["ogien"], r=90, seg=6, subsurf=1, disp=.03, disp_skala=.08)
    pk = k["polka"]
    RS.box("KOM_polka", (x0, y0 - pk["wysuniecie"], pk["z"][0], x1, y0 + 20, pk["z"][1]), M["dab_x"], bevel=1.5)
    for i in range(3):                                            # polana we wnęce
        for j in range(4):
            RS.walec(f"KOM_drewno{i}{j}", (dr[0] + 80 + j * 145, z0 + 70 + i * 130), 60, dr[1] + 10, dr[3] - 10, M["polano"], os_="y", seg=20)
    sc = k["schowek"]["rect"]
    RS.box("KOM_schowek", (sc[0], y0 - 2, 25, sc[2], y0, z0 - 25), M["spiek"], bevel=1)


def karnisz(M, pora):
    k = D["karnisz"]
    x0, y0, x1, y1 = k["rect"]
    RS.box("KAR_maskownica", (x0, y0 + 140, k["z"][0], x1, y1, H), M["biel"], bevel=1)
    RS.box("KAR_LED", (x0 + 30, y0 + 120, k["z"][0] + 20, x1 - 30, y0 + 140, k["z"][0] + 30), M["led_s3"] if pora != "dzien" else M["led_off"], bevel=0)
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
    for k in ("S1a", "S1b", "S2a", "S2b"):
        x, y, _ = P[k]
        RS.walec(k, (x, y), 45, H - 60, H, M["biel"], seg=32)
        RS.walec(k + "_dyf", (x, y), 32, H - 62, H - 60, M["oczko_on"] if (pora != "dzien" and k.startswith("S2")) else M["oczko_off"], seg=32)
    for k in ("DET06",):
        x, y, _ = P[k]
        RS.walec(k, (x, y), 50, H - 45, H, M["biel"], seg=32)
    RS.walec("N109", (12300, -15060), 110, H - 8, H, M["biel"], seg=48)
    x, y, z = P["KL24"]
    RS.box("KL24", (XE - 10, y - 120, z - 45, XE, y + 120, z + 45), M["osprzet"], bevel=2)
    x, y, z = P["PN3"]
    RS.box("PN3", (XE - 12, y - 130, z - 85, XE, y + 130, z + 85), M["szklo_cz"], bevel=3)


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
    powloka(M)
    dywan(M)
    if D["sofa"].get("model") == "SOFIA":
        sofa_sofia(M)
    else:
        sofa(M, (1, 1, 1) if pora != "dzien" else (1, 0, 1))
    fotelik(M)
    stolik(M)
    strefa_tv(M, pora)
    kominek(M, pora)
    karnisz(M, pora)
    obrazy(M)
    jadalnia(M)
    sufit_i_osprzet(M, pora)
    RS.swiat("dzien" if pora == "dzien" else "wieczor")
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
        d.energy, d.angle, d.color = 3.6, math.radians(1.2), RS.temp(5200)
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
    pas("S3_LED", (k["rect"][0] + 60, k["rect"][1] + 130, zk), (k["rect"][2] - 60, k["rect"][1] + 130, zk), ((k["rect"][0] + k["rect"][2]) / 2, k["rect"][1] + 40, 0), 20, 55)
    p = D["panel"]
    pas("S4_gora", (XE - 35, p["y"][0] + 60, p["z"][1] + 8), (XE - 35, p["y"][1] - 60, p["z"][1] + 8), (XE + 80, (p["y"][0] + p["y"][1]) / 2, H), 15, 26)
    pas("S4_dol", (XE - 35, p["y"][0] + 60, p["z"][0] - 8), (XE - 35, p["y"][1] - 60, p["z"][0] - 8), (XE - 250, (p["y"][0] + p["y"][1]) / 2, 0), 15, 16)
    for nm in ("S2a", "S2b"):
        x, y, _ = D["punkty"][nm]
        area(nm + "_s", (x, y, H - 64), (x, y, 0), 60, 60, 9, RS.temp(2700))
    wx0, wy0, wx1, wy1 = D["kominek"]["wklad"]["rect"]
    ld = bpy.data.lights.new("Ogien", "POINT")
    ld.energy, ld.shadow_soft_size, ld.color = 60, .12, (1.0, .5, .2)
    o = bpy.data.objects.new("Ogien", ld)
    col.objects.link(o)
    o.location = Vector(((wx0 + wx1) / 2 * MM, (wy0 + wy1) / 2 * MM, (D["kominek"]["wklad"]["z"][0] + 300) * MM))


EV = {"dzien": 1.0, "wieczor": .0}
BALANS = {"dzien": (5450, 12), "wieczor": (4100, -25)}
KADRY = {  # nazwa: (oko, cel, ogniskowa, pora, korekta EV)
    "S1_a_Salon_od_jadalni_Dzien": ((10550, -12350, 1600), (11000, -16800, 1000), 17, "dzien", 0.0),
    "S1_b_Sciana_TV_i_kominek_Dzien": ((9900, -15350, 1350), (13445, -14650, 1100), 17, "dzien", 0.0),
    "S1_c_Wieczor_Zaslona_LED": ((12750, -12950, 1550), (10150, -16750, 850), 18, "wieczor", 0.0),
}


def render(nazwa, spp, szer):
    oko, cel, f, pora, dev = KADRY[nazwa]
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
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = spp, True, .01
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
    r.filepath = str(OUT / f"{nazwa}{os.environ.get('SAL_SUFIKS', '')}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDER OK", r.filepath, flush=True)


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    spp = int(argv[argv.index("--s") + 1]) if "--s" in argv else 160
    szer = int(argv[argv.index("--w") + 1]) if "--w" in argv else 1920
    kadry = [a for a in argv if a in KADRY] or list(KADRY)
    for k in kadry:
        render(k, spp, szer)
