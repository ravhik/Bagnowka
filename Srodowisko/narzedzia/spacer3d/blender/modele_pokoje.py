# -*- coding: utf-8 -*-
"""Pokoje poza strefą dzienną i sypialnią. Dwa źródła, oba w układzie budynku:
1. sceny zatwierdzonych wizualizacji (sceny_pokoi.py): gabinet, łazienka, WC, hol, pralnia, garaż, kotłownia: te same meble, urządzenia i dekoracje co na renderach;
2. bryły IFC (wiatrołap, garderoba wejściowa, spiżarnia, całe poddasze), wygładzone i sfazowane jak w strefie dziennej.
Ściany, sufity i posadzki robi scena.py, drzwi i okna modele_stolarka.py, osprzęt modele_osprzet.py. Użycie: -- [pokoje]"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modele_elewacja import *  # noqa: E402,F403
from modele_elewacja import J, DV, DF, z_ifc, scalone  # noqa: E402

SZAFY = ("RG", "RACK", "RPral", "SATEL", "W10-INV", "W8-EV")                # w IFC klocki z grupy osprzętu, na wizualizacjach pełne modele
SCENY = BUD / "sceny"
PNG = TEX / "obrazy"
# wspólne: pomijane tworzywa (powłoka pokoju, stolarka, otoczenie, osprzęt) i przekład nazw na paletę
POMIN = re.compile(r"^(Tynk|Sufit|P3|Woodec|Szyba$|Simon|Nadruk klaw|Dyfuzor opr|FarbaSciana|DrzwiKaszmir|Drzwi_|GresPodloga|GresP1|FugaDeski|SzkloMleczneO3|SzkloOkno|Szklo_Okno|SwiatloZewn|Schody_|Slusarka|SzkloLoft|SufitGK|ScianaHol|Oprawy|Oprawa|Tuba|Czujnik|KN_|RamkaGK|RamkaSufit|"
                   r"Gres_P1|Zwir|Trawnik|Plot|shrub|tree|Osprzet_|grass|pu$|plaster|pane$|tile|cut_)")
PRZEKLAD = [(r"^Opal G1|^Lampka$", "klosz"), (r"^Sufit", "sufit"), (r"F2 dąb blat \(x\)|F2_DabPoziom", "dab_x"), (r"F2 dąb blat \(y\)|^Dab_Blat", "dab_y"), (r"F2_DabFornir|^oak$", "dab_p"), (r"F4 kaszmir", "front_k"), (r"Zoya", "welur"), (r"Pościel", "posciel"), (r"Poszewka|Len abażur|Płótno|Front_Len$", "len2"),
            (r"Dywan", "dywan"), (r"^Chrom", "chrom"), (r"^(StalSzczotk|Stal_Szczotk)", "pvd"), (r"^steel$", "stal"), (r"Lustro", "lustro"), (r"Mosiądz|^brass$", "mosiadz"), (r"Ceramika|CorianG", "szkliwo"), (r"LED|^lamp$", "led"), (r"Passe", "passe"), (r"Liść fikusa", "lisc_f"), (r"Łodyga", "lodyga"),
            (r"GresSciana|GresWneka", "gres_sc"), (r"Trawertyn", "trawertyn"), (r"Tkanina_|Recznik|Szałwia", "TK"), (r"Szkło P1S|Pokrywa AMS|SzkloKabina|^glass$|auto_szklo|Szklo_AGD|Szyba auto", "SZ")]
OPIS = dict(gabinet=("1.04", "Gabinet 1.04"), lazienka=("1.05", "Łazienka rodziców 1.05"), wc=("1.08", "WC gościnne 1.08"), hol=("1.02", "Komunikacja 1.02"), pralnia=("1.03", "Pralnia 1.03"), garaz=("1.15", "Garaż 1.15"), techniczne=("1.14", "Kotłownia i rozdzielnia 1.14"),
            wejscie=(("1.01", "1.12"), "Wiatrołap 1.01 i garderoba 1.12"), spizarnia=(("1.13",), "Spiżarnia 1.13"), p201=(("2.01",), "Hol poddasza 2.01"), p202=(("2.02",), "Pokój 2.02"), p203=(("2.03",), "Łazienka 2.03"), p204=(("2.04",), "Pokój 2.04"), p205=(("2.05",), "Pokój 2.05"), p206=(("2.06",), "Siłownia 2.06"), p207=(("2.07",), "Strych techniczny 2.07"))
GRUPY_POM = {"garaz": ("Architektura", "Kamery", "Nadproże", "Otwarta", "Podjazd", "Sufit", "Sufit - czujki", "Sufit - oprawy", "Zamknięta", "Ściany", "Kinkiety"), "techniczne": ("01  Konstrukcja i podłoga", "D3", "Drzwi otwarte", "Przekroj")}
LIMIT = 170000
hexa = lambda c: "".join(f"{round(255 * max(0, min(1, (v * 12.92 if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)))):02X}" for v in c[:3])


def bsdf(m):
    return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if m and m.node_tree else None


def tworzywo(M, m, p):
    """Materiał sceny wizualizacji → materiał spaceru: paleta albo prosty materiał o tej samej barwie, szorstkości i metaliczności."""
    n = re.sub(r"\.\d{3}$", "", m.name)
    cel = next((c for r, c in PRZEKLAD if re.search(r, n)), None)
    if cel == "gres_sc":
        return mat("Gres ścienny 120 × 60", "gres_sc", wl="z") if "gres_sc" in ZEST else M["gres"]
    if cel in M:
        return M[cel]
    b = bsdf(m)
    kol, sz, me = "A8A49C", .55, 0.0
    if b:
        we = b.inputs["Base Color"]
        if we.is_linked:                                                   # barwa z węzłów: średnia z rampy, mieszania albo obrazu
            q, L = [we.links[0].from_node], []
            while q and len(L) < 6:
                w = q.pop(0)
                if w.type == "VALTORGB":
                    L += [tuple(e.color)[:3] for e in w.color_ramp.elements]
                elif w.type == "TEX_IMAGE" and w.image:
                    try:
                        a = np.empty(len(w.image.pixels), "f4")
                        w.image.pixels.foreach_get(a)
                        a = a.reshape(-1, w.image.channels)[::97, :3].mean(0)
                        L.append(tuple(a if w.image.colorspace_settings.name != "sRGB" else np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)))
                    except (RuntimeError, ValueError):
                        pass
                else:
                    for s in w.inputs:
                        if s.type == "RGBA" and not s.is_linked and w.type in ("MIX", "MIX_RGB", "HUE_SAT", "BRICK_TEXTURE", "TEX_BRICK"):
                            L.append(tuple(s.default_value)[:3])
                        elif s.is_linked and s.type == "RGBA":
                            q.append(s.links[0].from_node)
            kol = hexa(np.mean(L, 0)) if L else hexa(m.diffuse_color)
        else:
            kol = hexa(we.default_value)
        sz = .5 if b.inputs["Roughness"].is_linked else b.inputs["Roughness"].default_value
        me = 0.0 if b.inputs["Metallic"].is_linked else b.inputs["Metallic"].default_value
        if b.inputs["Emission Strength"].default_value > .5 and not b.inputs["Emission Color"].is_linked and re.match(r"^(on|LED)", n) is None and max(b.inputs["Emission Color"].default_value[:3]) > .3:
            kol = hexa(b.inputs["Emission Color"].default_value)
    if cel == "SZ":
        return mat(f"Szkło {kol}", kol=kol, szorst=.04, szklo=True)
    return mat(f"{n} {kol}", kol=kol, szorst=round(max(.05, sz), 2), met=1.0 if me > .5 else 0.0, meszek=.25 if cel == "TK" else 0.0, dwu=cel == "TK")


OBRAZY = re.compile(r"Zdjęcie|Ekran — kod|Laptop — kod|Ekran UI|Klawiatura laptopa|ObrazJapandi|Eukaliptus")


def na_obraz(o, m, p):
    """Materiał proceduralny z rysunkiem (zdjęcie, ekran) → obraz PNG i zwykły materiał z tym obrazem."""
    n = "Obraz " + re.sub(r"\W+", " ", m.name).strip() + (" " + re.sub(r"\W+", " ", o.name) if "Zdj" in m.name else "")
    me = o.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    a = np.array([v.co for v in me.vertices])
    r = np.ptp(a, 0)
    os_ = int(r.argmin())
    u, w = [(1, 2), (0, 2), (0, 1)][os_]
    l = me.uv_layers.new(name="UV0")
    for c in me.loops:
        q = a[c.vertex_index]
        l.data[c.index].uv = (q[u] - a[:, u].min()) / max(r[u], 1e-6), (q[w] - a[:, w].min()) / max(r[w], 1e-6)
    im = bpy.data.images.new(n, 512, max(32, min(1024, round(512 * r[w] / max(r[u], 1e-6)))))
    t = m.node_tree
    x = t.nodes.new("ShaderNodeTexImage")
    x.image, t.nodes.active = im, x
    b = bsdf(m)
    ek = b is None or b.inputs["Emission Strength"].default_value > 0 and (b.inputs["Emission Color"].is_linked or max(b.inputs["Emission Color"].default_value[:3]) > .02)
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", 4
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    s.render.bake.margin = 2
    bpy.ops.object.bake(type="EMIT" if ek else "DIFFUSE", pass_filter=set() if ek else {"COLOR"})
    PNG.mkdir(exist_ok=True)
    im.filepath_raw, im.file_format = str(PNG / f"{n}.png"), "PNG"
    if ek:                                                                 # ekrany: jasność względna, bez prześwietlenia
        d = np.empty(len(im.pixels), "f4")
        im.pixels.foreach_get(d)
        d = d.reshape(-1, 4)
        d[:, :3] = np.clip(d[:, :3] / max(np.percentile(d[:, :3], 99.5), 1e-3), 0, 1)
        im.pixels.foreach_set(d.ravel())
    im.save()
    k = mat(n, kol="FFFFFF", szorst=.35 if ek else .7, wl="uv")
    if not k.get("obraz"):
        i = k.node_tree.nodes.new("ShaderNodeTexImage")
        i.image = bpy.data.images.load(str(PNG / f"{n}.png"))
        k.node_tree.links.new(i.outputs[0], bsdf(k).inputs["Base Color"])
        k["obraz"] = 1
    return k


def opisy(pom):
    """Element IFC (opis do wskazywania) o najmniejszym pudle zawierającym środek bryły."""
    B = []
    for e in J["el"]:
        if e["p"] in pom and (e["w"] in ("wyposazenie", "urzadzenia") or e["n"].split(" ")[0] in SZAFY):
            v = DV[e["v"][0]:sum(e["v"])]
            a, b = v.min(0) - .03, v.max(0) + .03
            B.append((float(np.prod(b - a)), a, b, e["n"]))
    B.sort(key=lambda q: q[0])
    return lambda c, dom: next((n for _, a, b, n in B if (a <= c).all() and (c <= b).all()), dom)


def lekka(o, cel):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if n > cel:
        d = o.modifiers.new("Lżejsza", "DECIMATE")
        d.ratio = max(.015, cel / n)
        utrwal(o)
    return o


def ze_sceny(M, p):
    pom, dom = OPIS[p]
    pk = next(q for q in J["pokoje"] if q["id"] == pom)
    b = np.array(pk["b"])
    przed = set(bpy.data.objects)
    with bpy.data.libraries.load(str(SCENY / f"{p}.blend")) as (a, c):
        c.scenes = a.scenes[:1]
    sc = c.scenes[0]
    bpy.context.window.scene = sc
    sc.view_layers[0].update()
    zle = GRUPY_POM.get(p, ())
    pom_obj = {o.name for k in bpy.data.collections if k.name in zle for o in k.objects}
    dg, W, SI = bpy.context.evaluated_depsgraph_get(), [], []
    dg.update()
    cel = bpy.data.scenes[0] if bpy.data.scenes[0] != sc else bpy.data.scenes[1]
    op = opisy((pom,))
    for o in list(sc.objects):
        if o.type not in ("MESH", "CURVE", "FONT", "SURFACE", "META") or o.name in pom_obj:
            continue
        mt = o.data.materials[0] if o.data.materials else None
        nm = mt.name if mt else "-"
        if not mt or POMIN.match(re.sub(r"\.\d{3}$", "", nm)) and not re.match(r"Sufit_GK", o.name):
            continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        if not len(me.polygons):
            continue
        me.transform(o.matrix_world)
        v = np.array([q.co for q in me.vertices])
        s = (v.min(0) + v.max(0)) / 2
        if not (b[0] - .25 < s[0] < b[2] + .25 and b[1] - .25 < s[1] < b[3] + .25 and -.1 < s[2] < 2.9) or np.ptp(v, 0)[:2].max() > 7.7:
            continue
        SI.append((o.name, me, nm, s))
    MT = {}
    for n0, me, _, s in SI:                                               # nowe obiekty dopiero po odczycie wszystkich siatek: inaczej scena liczy się od nowa co krok
        q = bpy.data.objects.new(n0, me)
        sc.collection.objects.link(q)
        ob = [i for i, m in enumerate(me.materials) if m and OBRAZY.search(m.name)]
        nowe = [na_obraz(q, m, p) if ob and OBRAZY.search(m.name) else MT.get(m.name) or MT.setdefault(m.name, tworzywo(M, m, p)) for m in me.materials]
        for i, m in enumerate(nowe):
            me.materials[i] = m
        if not ob:
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
        q["info"], q["pom"] = "Sufit podwieszany GK" if n0.startswith("Sufit_GK") else op(s, dom), pom
        W.append(q)
    for q in W:
        cel.collection.objects.link(q)
        sc.collection.objects.unlink(q)
    bpy.context.window.scene = cel
    for o in set(bpy.data.objects) - przed - set(W):
        bpy.data.objects.remove(o)
    bpy.data.scenes.remove(sc)
    return W


def z_bryl(M, p):
    pom, dom = OPIS[p]
    W = []
    B = {"#cdae86": "dab_jasny", "#c39c6e": "dab_p", "#c59f77": "dab_p", "#bc9360": "dab_p", "#e9c597": "OLCHA", "#beb1a0": "front_k", "#f3efe9": "front_b", "#eae4db": "front_b", "#ebe7e0": "front_b", "#746a5e": "cokol", "#eee8dd": "kamien", "#b88f61": "dab_y", "#babab6": "stal", "#cbd0cc": "stal", "#a9adb0": "stal", "#b9bcbe": "pvd",
         "#fff2dc": "led", "#e1e0db": "lustro", "#0a0b0d": "ekran", "#20303a": "ekran", "#0e0e0f": "czszklo", "#d9cdbc": "GRES", "#d9d3c8": "GRES", "tkanina": "boucle", "#1c1c1c": "guma", "#c4baaa": "pvd", "szklo": "szyba"}
    TK = re.compile(r"materac|poduch|oparcie|runo|fotel|siedzisko|pufa|ręcznik|mata", re.I)
    for e in J["el"]:
        if e["p"] not in pom or e["w"] not in ("wyposazenie", "urzadzenia") or e["n"].startswith(("N-", "W-", "POS", "Z-", "ZS-")) or e.get("dyn"):
            continue
        k = e["m"]
        tk = TK.search(e["n"]) and k not in ("#383939", "#555351", "#cdae86", "#c59f77", "#fff2dc", "#bfa16c", "#c39c6e", "#beb1a0", "#746a5e", "szklo", "tkanina", "#ece6dc") and k[0] == "#"
        if tk:
            m = mat(f"Tkanina {k[1:].upper()}", kol=k[1:].upper(), szorst=.95, meszek=.3)
        elif B.get(k) in M:
            m = M[B[k]]
        elif B.get(k) == "GRES":
            m = M["gres"]
        elif B.get(k) == "OLCHA":
            m = mat("Olcha sauna", kol="E0B88A", szorst=.6)
        else:
            m = mat("Barwa " + k[1:].upper(), kol=k[1:].upper(), szorst=.3 if k in ("#f6f5f2", "#f7f7f4") else .55) if k[0] == "#" else M["biel"]
        o = z_ifc(e, m, f"{e['n'].split(' ')[0]} {k}")
        for q in o.data.polygons:
            q.use_smooth = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        for x in bm.edges:
            if len(x.link_faces) == 2 and x.calc_face_angle(0) > math.radians(35):
                x.smooth = False
        n = len(bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        if n < 40 and m.name != "Szyba zespolona":
            faza(o, .8, 2)
        w = o.modifiers.new("Normalne", "WEIGHTED_NORMAL")
        w.keep_sharp, w.weight = True, 90
        utrwal(o)
        o["info"], o["pom"] = e["n"], e["p"]
        W.append(o)
    return W


def odchudz(W):
    """Gęste tkaniny i rzeźbione bryły lżejsze; próg obniżany, aż pokój zmieści się w limicie."""
    T = [sum(len(f.vertices) - 2 for f in o.data.polygons) for o in W]
    if sum(T) > LIMIT:
        pr = 40000
        while sum(min(t, pr) for t in T) > LIMIT and pr > 60:
            pr *= .85
        for o, t in zip(W, T):
            if t > pr:
                lekka(o, pr)


def pokoj(p):
    M = nowa()
    W = ze_sceny(M, p) if isinstance(OPIS[p][0], str) else z_bryl(M, p)
    if len(W) < 400:
        odchudz(W)
    G, S = {}, []
    for o in W:
        o["w"], o["k"] = "stropy" if o.data.materials[0].name.startswith("Sufit") else "wyposazenie", 1 if p[0] == "p" and p[1:].isdigit() else 0
        w = o.dimensions
        if o.data.materials[0].name.startswith(("F2 dąb", "Dąb jasny")):
            o["deski"] = 1
        G.setdefault((o["info"], o["pom"], tuple(m.name for m in o.data.materials), max(w) > .22), []).append(o)
    for (i, pm, m, duze), L in G.items():
        o = scalone(L, f"{i.split(' ')[0]} {m[0]}") or L[0]
        o["lm"] = int(duze)
        S.append(o)
    if len(W) >= 400:                                                      # setki drobnych części: najpierw scalone, inaczej każdy modyfikator przelicza całą scenę
        odchudz(S)
    for o in bpy.context.scene.objects:
        o["info"] = o.get("info", OPIS[p][1])
    zapisz(p, "pokoje", OPIS[p][1])


if __name__ == "__main__":
    for p in [a for a in ARG if a in OPIS] or OPIS:
        pokoj(p)
