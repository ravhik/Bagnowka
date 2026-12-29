# -*- coding: utf-8 -*-
"""Narzędzia modeli spaceru 3D (Blender 5.2, bez okna). Jednostki w wywołaniach: milimetry; w plikach .blend: metry, z w górę.
Materiały: Principled z mapami zestawu (barwa, normalna, ORM), eksportowalne do glTF. Biblioteka: jeden plik .blend na model;
plik poprawiony ręcznie (inna suma niż w wytworzone.json) nie jest nadpisywany."""
import hashlib
import json
import math
import sys
from pathlib import Path

if "--factory-startup" not in sys.argv:
    sys.exit("Uruchomić: blender -b --factory-startup -P <skrypt> (z pustym BLENDER_USER_RESOURCES)")
sys.dont_write_bytecode = True
import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

R = Path(__file__).resolve().parents[3]
BIB, TEX = R / "biblioteka/spacer3d/modele", R / "biblioteka/spacer3d/tekstury"
PH = R / "biblioteka/zewnetrzne/polyhaven"
BUD = R / "_build/spacer3d"
MM = .001
ZEST = json.loads((TEX / "zestawy.json").read_text("utf8"))
ARG = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


# ---------------------------------------------------------------- materiały
def mat(nazwa, zestaw=None, kol="FFFFFF", szorst=.5, met=0.0, emis=None, moc=0.0, szklo=False, wl="z", kol_wierz=False, dwu=False, polysk=0.0, meszek=0.0):
    """wl: oś włókien w układzie modelu (x, y, z) — używa jej uv()."""
    if nazwa in bpy.data.materials:
        return bpy.data.materials[nazwa]
    m = bpy.data.materials.new(nazwa)
    m.use_nodes = True
    m.use_backface_culling = not dwu
    m["zestaw"], m["wl"] = zestaw or "", wl
    for k, v in (("szklo", szklo), ("polysk", polysk), ("meszek", meszek)):
        if v:
            m[k] = v
    t = m.node_tree
    b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = szorst, met
    b.inputs["Base Color"].default_value = (*lin(kol), 1)
    if zestaw:
        def ob(s, dane):
            i = t.nodes.new("ShaderNodeTexImage")
            i.image = bpy.data.images.load(str(TEX / f"{zestaw}_{s}.jpg"), check_existing=True)
            i.image.colorspace_settings.name = "Non-Color" if dane else "sRGB"
            return i.outputs["Color"]
        t.links.new(ob("kolor", False), b.inputs["Base Color"])
        s = t.nodes.new("ShaderNodeSeparateColor")
        t.links.new(ob("orm", True), s.inputs[0])
        t.links.new(s.outputs[1], b.inputs["Roughness"])
        if met:
            t.links.new(s.outputs[2], b.inputs["Metallic"])
        n = t.nodes.new("ShaderNodeNormalMap")
        t.links.new(ob("norm", True), n.inputs["Color"])
        t.links.new(n.outputs[0], b.inputs["Normal"])
    if kol_wierz:
        a = t.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        t.links.new(a.outputs[0], b.inputs["Base Color"])
    if emis:
        b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = (*lin(emis), 1), moc
    if szklo:
        b.inputs["Alpha"].default_value = .12
        m.surface_render_method = "BLENDED"
    return m


def paleta():
    """Wspólne materiały; barwy z pokoj.yaml, standardy.yaml i zatwierdzonych wizualizacji S1."""
    M = {k: mat(n, z, wl=w) for k, n, z, w in (
        ("dab_x", "F2 dąb mat, włókna X", "dab", "x"), ("dab_y", "F2 dąb mat, włókna Y", "dab", "y"), ("dab_z", "F2 dąb mat, włókna Z", "dab", "z"),
        ("st_x", "Stolarka drewnopodobna, X", "stolarka", "x"), ("st_y", "Stolarka drewnopodobna, Y", "stolarka", "y"), ("st_z", "Stolarka drewnopodobna, Z", "stolarka", "z"),
        ("teak_x", "Drewno tarasowe, X", "teak", "x"), ("teak_y", "Drewno tarasowe, Y", "teak", "y"), ("teak_z", "Drewno tarasowe, Z", "teak", "z"),
        ("lamela", "E2 lamele drewniane", "lamela", "z"), ("podloga", "P2 deska dąb 14 mm", "podloga", "x"), ("mineral", "Panel mineralny mat", "mineral", "z"),
        ("spiek", "Spiek jasny", "spiek", "z"), ("tynkw", "Tynk wewnętrzny NCS S 1502-Y50R", "tynkw", "z"), ("baranek", "E1 tynk baranek biały", "baranek", "z"),
        ("beton", "Beton architektoniczny", "beton", "z"), ("gres_taras", "Gres tarasowy 120 × 60", "gres_taras", "x"), ("kora", "Ściółka z kory", "kora", "x"), ("pien", "Kora drzewa", "pien", "z"))}
    M |= {k: mat(n, z, wl="z", meszek=s, dwu=d) for k, n, z, s, d in (
        ("boucle", "Sofia bouclé", "boucle", .5, False), ("fotel", "Fotelik bouclé", "fotel", .5, False), ("dywan", "Dywan wełna", "dywan", .5, False), ("zaslona", "Zasłona len blackout", "zaslona", .3, True),
        ("szalwia", "Poduszka szałwia", "szalwia", .3, False), ("len", "Poduszka len", "len", .3, False), ("taupe", "Tkanina akustyczna taupe", "taupe", .2, False),
        ("zewn", "Tkanina tarasowa", "zewn", .2, False), ("pled", "Pled wełniany", "pled", .5, True))}
    M |= {
        "sufit": mat("Sufit biały mat", "tynkw", wl="x"), "blacha": mat("E4 blacha RAL 7024", "blacha", polysk=0), "biel": mat("Biel mat", kol="EFECE7", szorst=.55),
        "czarny": mat("Czarny mat", kol="232427", szorst=.48), "ral": mat("Aluminium RAL 7024", kol="474A50", szorst=.42), "antr": mat("Aluminium antracyt", kol="3A3D41", szorst=.40),
        "guma": mat("Uszczelka EPDM", kol="17181A", szorst=.75), "stal": mat("Stal szczotkowana", kol="B9BBBD", szorst=.32, met=1.0), "chrom": mat("Stal polerowana", kol="D2D3D4", szorst=.12, met=1.0),
        "ekran": mat("Ekran satynowy", kol="08090B", szorst=.16, polysk=1), "kolumna": mat("Kolumna grafit mat", kol="2B2C2F", szorst=.38), "membrana": mat("Membrana", kol="121315", szorst=.62),
        "stalcz": mat("Stal czarna", kol="1D1E20", szorst=.5, met=.6), "szamot": mat("Szamot", kol="3A302A", szorst=.92), "ceramika": mat("Ceramika matowa", kol="DAD4C9", szorst=.62),
        "mleczne": mat("Szkło mleczne", kol="E9EEEF", szorst=.35), "szyba": mat("Szyba zespolona", kol="E8F0EE", szorst=.03, szklo=True), "ramka": mat("Ramka dystansowa", kol="8D9092", szorst=.35, met=.8), "ziemia": mat("Podłoże", kol="33271E", szorst=.97),
        "lisc_f": mat("Liść fikusa", "lisc_fikus", wl="uv", dwu=True), "lodyga": mat("Łodyga", kol="5E5038", szorst=.75), "druki": mat("Grafika", "druki", wl="uv"), "passe": mat("Passe-partout", kol="F1EEE7", szorst=.9),
        "papier": mat("Papier", kol="E6E0D2", szorst=.95), "okl1": mat("Okładka szałwia", kol="8C9A84", szorst=.7), "okl2": mat("Okładka piasek", kol="E8E2D6", szorst=.7),
        "pcv": mat("PCV jacuzzi", kol="B9B4AA", szorst=.5), "woda": mat("Woda", kol="7FC4CC", szorst=.04, szklo=True), "dno": mat("Dno niecki", kol="8FB9BD", szorst=.6),
        "kaszmir": mat("Kaszmir mat, drzwi wewnętrzne", kol="D5CCC0", szorst=.46), "pvd": mat("Stal szczotkowana PVD", kol="C4C1B9", szorst=.24, met=1.0), "bialy": mat("Biały RAL 9016", kol="F1F1EC", szorst=.5),
        "gres": mat("P1 gres 120 × 60", "gres", wl="x"), "kamien": mat("B1 konglomerat ciepła biel", "kamien", wl="x"), "dab_p": mat("F2 dąb proste usłojenie, Z", "dab_prosty", wl="z"), "trawertyn": mat("Ś9 spiek trawertyn", "trawertyn", wl="z"),
        "tapic": mat("Tapicerka krzeseł i hokerów", "tapic", meszek=.3), "zaslona_j": mat("Zasłona jadalni", "zaslona_j", meszek=.3, dwu=True), "front_b": mat("Front biel supermat", kol="F3EFE9", szorst=.5), "front_k": mat("F4 kaszmir supermat", kol="BEB1A0", szorst=.52),
        "cokol": mat("Cokół", kol="746A5E", szorst=.5), "czszklo": mat("Szkło czarne", kol="0C0D0F", szorst=.07, polysk=1), "szkliwo": mat("Ceramika szkliwiona", kol="F0EEE8", szorst=.14), "nadruk": mat("Nadruk pól grzejnych", kol="8F9294", szorst=.3),
        "listwa_g": mat("Listwa L2", kol="DAD0C2", szorst=.5), "klosz": mat("Dyfuzor LED klosz", kol="ECE4D4", szorst=.95, dwu=True, emis="FFD9A6", moc=0.0),
        "panel_y": mat("P3 panele dąb AC5", "panel", wl="y"), "panel_x": mat("P3 panele dąb AC5, X", "panel", wl="x"), "dab_jasny": mat("Dąb jasny laminat", "dab_jasny", wl="z"), "welur": mat("Zoya 40266 welur", "welur", meszek=.6), "posciel": mat("Pościel perkal", "posciel", meszek=.15, dwu=True), "len2": mat("Poszewka len", "zaslona_j", meszek=.2),
        "zaslona_s": mat("Zasłona sypialni len", "zaslona_s", meszek=.3, dwu=True), "lam_tlo": mat("Tło lameli", kol="3A3028", szorst=.75), "mosiadz": mat("Mosiądz szczotkowany", kol="B99968", szorst=.32, met=1.0), "lustro": mat("Lustro", kol="E6E8E8", szorst=.02, met=1.0),
        "siatka": mat("Siatka soundbara", kol="18191C", szorst=.9), "terakota": mat("Ceramika terakota", kol="B68A6A", szorst=.65), "tk1": mat("Tkanina szara", kol="8E8A84", szorst=.95, meszek=.2), "tk2": mat("Tkanina jasna", kol="D9D2C7", szorst=.95, meszek=.2), "tk3": mat("Tkanina granat", kol="5E6B74", szorst=.95, meszek=.2),
        "osprzet": mat("Simon 55 kaszmir", kol="D5CEC4", szorst=.42), "gn_cien": mat("Gniazdo wkładka", kol="B9B2A8", szorst=.5),
        "led": mat("Dyfuzor LED", kol="EFE8DA", szorst=.5, emis="FFD9A6", moc=0.0), "lina": mat("Lina i pasy", kol="4B4C4E", szorst=.85),
    }
    return M


# ---------------------------------------------------------------- siatki
def obj(nazwa, V, F, m, gladko=True, uvs=None):
    """Siatka z tablic [mm]; m: materiał albo lista z indeksami w F jako trzeci element."""
    me = bpy.data.meshes.new(nazwa)
    me.from_pydata([tuple(np.asarray(v, float) * MM) for v in V], [], [tuple(int(i) for i in f) for f in F])
    if gladko:
        me.shade_smooth()
    if uvs is not None:
        l = me.uv_layers.new(name="UV0")
        l.data.foreach_set("uv", np.asarray([uvs[i] for f in F for i in f], "f4").ravel())
    o = bpy.data.objects.new(nazwa, me)
    bpy.context.collection.objects.link(o)
    me.materials.append(m)
    me.update()
    return o


def z_bm(nazwa, bm, m, gladko=False):
    me = bpy.data.meshes.new(nazwa)
    bm.to_mesh(me)
    bm.free()
    if gladko:
        me.shade_smooth()
    me.materials.append(m)
    o = bpy.data.objects.new(nazwa, me)
    bpy.context.collection.objects.link(o)
    return o


def faza(o, r, seg=2, kat=30):
    b = o.modifiers.new("Faza", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit, b.harden_normals = r * MM, seg, "ANGLE", math.radians(kat), True
    b.use_clamp_overlap = True
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def pudla(nazwa, L, m, r=1.0, seg=2):
    """Prostopadłościany [(x0, y0, z0, x1, y1, z1), …] w jednym obiekcie, z fazą r."""
    V, F = [], []
    for b in L:
        x0, y0, z0, x1, y1, z1 = (*(min(b[i], b[i + 3]) for i in range(3)), *(max(b[i], b[i + 3]) for i in range(3)))
        n = len(V)
        V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        F += [[n + i for i in q] for q in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    o = obj(nazwa, V, F, m, gladko=False)
    return faza(o, r, seg) if r else o


pudlo = lambda nazwa, b, m, r=1.0, seg=2: pudla(nazwa, [b], m, r, seg)


def toczony(nazwa, prof, m, c=(0, 0), seg=48, os="z", skala=(1, 1), r=0):
    """Bryła obrotowa z profilu [(promień, wysokość)], oś przez c. os = x albo y: oś pozioma, c = współrzędne w płaszczyźnie prostopadłej."""
    V, F = [], []
    n = len(prof)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for q, h in prof:
            u, v = q * math.cos(a) * skala[0], q * math.sin(a) * skala[1]
            V.append({"z": (c[0] + u, c[1] + v, h), "x": (h, c[0] + u, c[1] + v), "y": (c[0] - u, h, c[1] + v)}[os])
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            f = [i * n + k, j * n + k, j * n + k + 1, i * n + k + 1]
            if prof[k][0] < 1e-6:
                f = [i * n, j * n + k + 1, i * n + k + 1]
            elif prof[k + 1][0] < 1e-6:
                f = [i * n + k, j * n + k, i * n + k + 1]
            F.append(f)
    o = obj(nazwa, V, F, m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    if r:
        faza(o, r, 2, 40)
    else:
        ostre(o)
    return o


def ostre(o, kat=35):
    o.data.shade_smooth()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for e in bm.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(kat):
            e.smooth = False
    bm.to_mesh(o.data)
    bm.free()
    return o


walec = lambda nazwa, c, r, a0, a1, m, os="z", seg=32, f=0: toczony(nazwa, [(0, a0), (r, a0), (r, a1), (0, a1)], m, c, seg, os, r=f)


def rura(nazwa, P, r, m, seg=10, zam=False, prof=None):
    """Rura albo profil (lista (u, v)) po łamanej/krzywej P [mm]."""
    P = [Vector(p) for p in P]
    K = prof or [(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    V, F, n, k = [], [], len(P), len(K)
    g = None
    for i, p in enumerate(P):
        a, b = P[i - 1] if i or zam else p, P[(i + 1) % n] if i < n - 1 or zam else p
        t1, t2 = (p - a).normalized() if (p - a).length > 1e-6 else (b - p).normalized(), (b - p).normalized() if (b - p).length > 1e-6 else (p - a).normalized()
        t = (t1 + t2).normalized()
        if g is None:
            g = Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))
        u = t.cross(g).normalized()
        g = u.cross(t).normalized()
        s = 1 / max(.35, t.dot(t2))
        q = (t2 - t1)
        for x, y in K:
            d = u * x + g * y
            if q.length > 1e-4:
                d += q.normalized() * d.dot(q.normalized()) * (s - 1)
            V.append(p + d)
    for i in range(n if zam else n - 1):
        j = (i + 1) % n
        F += [[i * k + a, i * k + (a + 1) % k, j * k + (a + 1) % k, j * k + a] for a in range(k)]
    if not zam:
        F += [list(range(k))[::-1], [(n - 1) * k + a for a in range(k)]]
    o = obj(nazwa, V, F, m)
    norm_na_zewn(o)
    return ostre(o, 40)


def norm_na_zewn(o):
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()


def wielobok(nazwa, P, z0, z1, m, r=1.0, os="z"):
    """Graniastosłup z obrysu P; os = kierunek wyciągnięcia."""
    f = {"z": lambda a, b, h: (a, b, h), "x": lambda a, b, h: (h, a, b), "y": lambda a, b, h: (a, h, b)}[os]
    n = len(P)
    V = [f(*p, z0) for p in P] + [f(*p, z1) for p in P]
    F = [list(range(n))[::-1], [n + i for i in range(n)]] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    o = obj(nazwa, V, F, m, gladko=False)
    norm_na_zewn(o)
    return faza(o, r) if r else o


def elipsa(a, b, n=96, c=(0, 0), pot=2.0):
    s = lambda v: math.copysign(abs(v) ** (2 / pot), v)
    return [(c[0] + a * s(math.cos(2 * math.pi * i / n)), c[1] + b * s(math.sin(2 * math.pi * i / n))) for i in range(n)]


def miekka(nazwa, b, m, r=80, kopula=18, fald=3.0, ziarno=0, gest=42, skala=.16, spod=.25, seg=7, pot=2.6):
    """Bryła tapicerowana: zaokrąglenie r, wypukłość lica (kopula), miękkie zagniecenia (fald) silniejsze przy krawędziach."""
    x0, y0, z0, x1, y1, z1 = b
    c, h = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]), np.array([x1 - x0, y1 - y0, z1 - z0]) / 2
    r = min(r, *(h * .98))

    def os_(q):
        n = max(2, int(2 * (q - r) / gest))
        a = np.linspace(0, math.pi / 4, seg)
        t = np.tan(a) * r + (q - r)
        s = np.linspace(-(q - r), q - r, n + 1)
        return np.unique(np.concatenate([-t[::-1], s, t]).round(4))
    G = [os_(q) for q in h]
    V, F, sl = [], [], {}
    for ax in range(3):
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3
        for s in (-1, 1):
            ix = np.empty((len(G[a1]), len(G[a2])), int)
            for i, u in enumerate(G[a1]):
                for j, w in enumerate(G[a2]):
                    p = np.zeros(3)
                    p[ax], p[a1], p[a2] = s * h[ax], u, w
                    k = tuple(p.round(3))
                    if k not in sl:
                        sl[k] = len(V)
                        V.append(p)
                    ix[i, j] = sl[k]
            for i in range(len(G[a1]) - 1):
                for j in range(len(G[a2]) - 1):
                    q = [ix[i, j], ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]]
                    F.append(q if s > 0 else q[::-1])
    V = np.array(V)
    q = np.clip(V, -(h - r), h - r)
    d = V - q
    N = d / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9)
    P = q + N * r
    u = np.abs(P / h)
    kop = np.zeros(len(P))
    for ax in range(3):
        a1, a2 = (ax + 1) % 3, (ax + 2) % 3
        g = kopula if ax == 2 else kopula * .45
        kop += np.abs(N[:, ax]) ** 2 * g * np.clip(1 - u[:, a1] ** pot, 0, 1) * np.clip(1 - u[:, a2] ** pot, 0, 1) * np.where((ax == 2) & (N[:, 2] < 0), spod, 1)
    f = np.empty(len(P))
    for i, p in enumerate(P):
        v = Vector(p * MM / skala) + Vector((ziarno * 7.1, ziarno * 3.3, 0))
        kr = max(sorted(u[i])[1], .3)
        f[i] = (noise.noise(v) + .5 * noise.noise(v * 2.3)) * fald * (.45 + kr ** 3)
    P = P + N * (kop + f)[:, None] + c
    return obj(nazwa, P, F, m)


def poduszka(nazwa, szer, wys, gr, m, ziarno=0, n=40):
    """Poduszka dekoracyjna leżąca w płaszczyźnie XY, środek w zerze: wciągnięte boki, rogi, fałdki od szwu."""
    V, F = [], []
    for s in (1, -1):
        for i in range(n + 1):
            for j in range(n + 1):
                u, v = math.sin(math.pi * (i / n - .5)), math.sin(math.pi * (j / n - .5))
                e = max(0, (1 - abs(u) ** 2.6)) * max(0, (1 - abs(v) ** 2.6))
                z = gr / 2 * e ** .42
                x = u * szer / 2 * (1 - .055 * (1 - abs(v) ** 2) * abs(u) ** 3)
                y = v * wys / 2 * (1 - .055 * (1 - abs(u) ** 2) * abs(v) ** 3)
                k = math.atan2(v, u)
                br = max(abs(u), abs(v)) ** 4 * (1 - max(abs(u), abs(v)) ** 24)
                z += br * 4.5 * noise.noise(Vector((k * 5.5, ziarno * 3.1 + s, 0))) + e * 5 * noise.noise(Vector((u * 1.7, v * 1.7, ziarno + s * 4)))
                V.append((x, y, s * max(z, .8 if e else 0)))
        o = (n + 1) ** 2 * (0 if s > 0 else 1)
        for i in range(n):
            for j in range(n):
                q = [o + i * (n + 1) + j, o + (i + 1) * (n + 1) + j, o + (i + 1) * (n + 1) + j + 1, o + i * (n + 1) + j + 1]
                F.append(q if s > 0 else q[::-1])
    o = obj(nazwa, V, F, m)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
    bm.to_mesh(o.data)
    bm.free()
    return o


def ustaw(o, xyz=(0, 0, 0), obrot=(0, 0, 0)):
    """Położenie [mm] i obrót [stopnie], od razu wpisane w siatkę."""
    M = Matrix.Translation(Vector(xyz) * MM) @ Matrix.Rotation(math.radians(obrot[2]), 4, "Z") @ Matrix.Rotation(math.radians(obrot[1]), 4, "Y") @ Matrix.Rotation(math.radians(obrot[0]), 4, "X")
    for q in (o if isinstance(o, (list, tuple)) else [o]):
        q.data.transform(M)
    return o


def utrwal(o):
    """Modyfikatory wpisane w siatkę."""
    if o.modifiers:
        d = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d)
        o.modifiers.clear()
        o.data = me
    return o


def uv(o, zak=False):
    """UV0 w skali rzeczywistej z osi dominującej normalnej; włókna (V, a dla podłogi U) wzdłuż osi materiału."""
    me = o.data
    if "UV0" in me.uv_layers and not zak:
        return
    l = me.uv_layers.get("UV0") or me.uv_layers.new(name="UV0")
    n = len(me.loops)
    co, vi, nr = np.empty(len(me.vertices) * 3, "f4"), np.empty(n, "i4"), np.empty(len(me.polygons) * 3, "f4")
    me.vertices.foreach_get("co", co)
    me.loops.foreach_get("vertex_index", vi)
    me.polygons.foreach_get("normal", nr)
    co, nr = co.reshape(-1, 3), nr.reshape(-1, 3)
    ls, mi = np.empty(len(me.polygons), "i4"), np.empty(len(me.polygons), "i4")
    me.polygons.foreach_get("loop_total", ls)
    me.polygons.foreach_get("material_index", mi)
    pi = np.repeat(np.arange(len(ls)), ls)
    ax = np.abs(nr).argmax(1)[pi]
    P, U = co[vi], np.zeros((n, 2), "f4")
    for j, m in enumerate(me.materials):
        z, wl = m.get("zestaw", ""), m.get("wl", "z")
        sx, sy = ZEST.get(z, [1, 1])
        w = "xyz".index(wl) if wl in "xyz" else 2
        for a in range(3):
            s = (ax == a) & (mi[pi] == j)
            rest = [q for q in range(3) if q != a]
            v = w if w != a else rest[1]                              # włókna; na czole deski druga oś
            u = next(q for q in rest if q != v)
            if z in ("podloga", "gres_taras", "gres", "panel"):
                U[s, 0], U[s, 1] = P[s, v] / sx, P[s, u] / sy
            else:
                U[s, 0], U[s, 1] = P[s, u] / sx, P[s, v] / sy
    if o.get("deski") or any(m.get("zestaw") in ("lamela", "teak", "stolarka") for m in me.materials):      # każda listwa z innego miejsca deski
        r = np.arange(len(co))
        E = np.empty(len(me.edges) * 2, "i4")
        me.edges.foreach_get("vertices", E)
        E = E.reshape(-1, 2)
        while True:
            q = r.copy()
            np.minimum.at(q, E[:, 0], r[E[:, 1]])
            np.minimum.at(q, E[:, 1], r[E[:, 0]])
            q = q[q]
            if (q == r).all():
                break
            r = q
        h = r[vi].astype("f8")
        U[:, 0] += np.abs(np.sin(h * 12.9898 + 1) * 43758.5453) % 1
        U[:, 1] += np.abs(np.sin(h * 78.233 + 2) * 24634.6345) % 1
    l.data.foreach_set("uv", U.ravel())


# ---------------------------------------------------------------- biblioteka
def nowa():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system, s.unit_settings.length_unit = "METRIC", "MILLIMETERS"
    return paleta()


def zapisz(nazwa, grupa, opis="", lm=True):
    """Wszystkie obiekty sceny → kolekcja `nazwa` → biblioteka/spacer3d/modele/<grupa>/<nazwa>.blend"""
    for o in list(bpy.context.scene.collection.all_objects):
        if o.type == "MESH":
            utrwal(o)
            uv(o)
            o["lm"] = int(o.get("lm", lm))
    k = bpy.data.collections.new(nazwa)
    k["opis"] = opis
    bpy.context.scene.collection.children.link(k)
    tr = 0
    for o in list(bpy.context.scene.collection.objects):
        k.objects.link(o)
        bpy.context.scene.collection.objects.unlink(o)
        tr += sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == "MESH" else 0
    k.asset_mark()
    k.asset_data.description = opis
    for m in list(bpy.data.materials):
        if not m.users:
            bpy.data.materials.remove(m)
    for i in list(bpy.data.images):
        if not i.users:
            bpy.data.images.remove(i)
    cel = BIB / grupa / f"{nazwa}.blend"
    cel.parent.mkdir(parents=True, exist_ok=True)
    rej = cel.parent / f"{nazwa}.md5"                                   # suma pliku wytworzonego przez skrypt
    if cel.exists() and rej.exists() and "--nadpisz" not in ARG and hashlib.md5(cel.read_bytes()).hexdigest() != rej.read_text().strip():
        print(f"POMINIĘTO {nazwa}: plik poprawiony ręcznie (wymuszenie: --nadpisz)")
        return
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(cel), compress=True, relative_remap=True)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile(compress=True)
    rej.write_text(hashlib.md5(cel.read_bytes()).hexdigest())
    print(f"MODEL {nazwa}: {len(k.objects)} obiektów, {tr} trójkątów")


def wywroc(L):
    """Zamknięte części o ujemnej objętości mają ścianki do środka (w spacerze widać przez nie tło): odwraca je, UV zostają."""
    import bmesh
    ile = 0
    for o in L:
        if o.type != "MESH" or not o.data.polygons or not o.get("pak"):
            continue
        b = bmesh.new()
        b.from_mesh(o.data)
        b.faces.ensure_lookup_table()
        kl = [b.verts[i].co.to_tuple(5) for i in range(len(b.verts))] if b.verts.ensure_lookup_table() is None else []
        kr, znak = {}, 1 if o.matrix_world.determinant() > 0 else -1
        for f in b.faces:                                                      # krawędzie wg położenia, bo UV i ostre krawędzie rozcinają siatkę
            for e in f.edges:
                kr.setdefault(frozenset(kl[v.index] for v in e.verts), []).append(f)
        vis, zle = set(), []
        for f0 in b.faces:
            if f0.index in vis:
                continue
            vis.add(f0.index)
            st, K, zam = [f0], [], True
            while st:
                f = st.pop()
                K.append(f)
                for e in f.edges:
                    s = kr[frozenset(kl[v.index] for v in e.verts)]
                    zam &= len(s) == 2
                    for g in s:
                        if g.index not in vis:
                            vis.add(g.index)
                            st.append(g)
            c = K[0].verts[0].co.copy()
            obj_ = sum(q[0].dot(q[i].cross(q[i + 1])) for f in K for q in [[v.co - c for v in f.verts]] for i in range(1, len(q) - 1)) * znak
            if zam and obj_ < -1e-8:
                zle += K
        if zle:
            bmesh.ops.reverse_faces(b, faces=zle)
            b.to_mesh(o.data)
            ile += len(zle)
            print("odwrócone", o.name, len(zle))
        b.free()
    return ile


def podziel(L):
    """Wielokąty z wycięciami, których zwykły podział na trójkąty nakłada się sam na siebie (czarne pasy w wypale), dzieli Delaunayem z zachowaniem UV."""
    import bmesh
    from mathutils.geometry import delaunay_2d_cdt
    wyn = {}
    for o in L:
        if o.type != "MESH" or not o.data.polygons or not o.get("pak"):
            continue
        d = o.data
        d.calc_loop_triangles()
        su = np.zeros(len(d.polygons))
        a, i = np.empty(len(d.loop_triangles), "f4"), np.empty(len(d.loop_triangles), "i4")
        d.loop_triangles.foreach_get("area", a)
        d.loop_triangles.foreach_get("polygon_index", i)
        np.add.at(su, i, a)
        pl = np.empty(len(d.polygons), "f4")
        d.polygons.foreach_get("area", pl)
        zle = np.flatnonzero(su > pl + .05)
        if not len(zle):
            continue
        b = bmesh.new()
        b.from_mesh(d)
        b.faces.ensure_lookup_table()
        ile = 0
        for f in [b.faces[k] for k in zle]:
            n = f.normal.copy()
            u = n.orthogonal().normalized()
            v, lo = n.cross(u), list(f.loops)
            P = [Vector((q.vert.co.dot(u), q.vert.co.dot(v))) for q in lo]
            W, _, T, zr, *_ = delaunay_2d_cdt(P, [], [list(range(len(P)))], 3, 1e-5)
            h, X = n * f.verts[0].co.dot(n), np.array([(*p, 1) for p in P])
            uv = [(q, np.linalg.lstsq(X, np.array([l[q].uv for l in lo]), rcond=None)[0]) for q in b.loops.layers.uv.values()]
            nowe = [b.verts.new(u * p.x + v * p.y + h) if not z else lo[z[0]].vert for p, z in zip(W, zr)]
            for t in T:
                if len({nowe[k] for k in t}) < 3 or b.faces.get([nowe[k] for k in t]):
                    continue
                w = b.faces.new([nowe[k] for k in t], f)
                for x, k in zip(w.loops, t):
                    for q, m in uv:
                        x[q].uv = np.array((*W[k], 1)) @ m
            b.faces.remove(f)
            ile += 1
        b.to_mesh(d)
        b.free()
        d.update()
        wyn.setdefault(o["pak"], []).append((o.name, ile, round(float((su - pl)[zle].sum()), 3)))
    return wyn
