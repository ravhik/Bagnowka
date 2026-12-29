# -*- coding: utf-8 -*-
"""Strefa dzienna: kuchnia 1.11, jadalnia 1.10, schody. Bryły z IFC (te same wymiary i miejsca co w projekcie), gładkie cieniowanie, fazy i materiały wg standardy.yaml.
Podział na modele i materiały: dane_sceny.py (GRUPY, BARWY). Zasłony jadalni modelowane od nowa w obrysie K-O6. Układ budynku."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modele_elewacja import *  # noqa: E402,F403
from modele_elewacja import J, DV, DF, PIL, z_ifc, scalone  # noqa: E402
from modele_salon import zaslona  # noqa: E402

DZ = {int(i): q for i, q in PIL["dzienna"].items()}
OPISY = dict(ciag_zach="Kuchnia: ciąg roboczy zachodni i kącik kawowy, blat B1", polwysep="Kuchnia: półwysep z bokiem kamiennym", wysoka="Kuchnia: wysoka zabudowa, kaszmir", hokery="Hokery", agd="AGD, zlew i bateria", drobiazgi="Aranżacja kuchni i stołu",
             krzesla="Krzesła Kave Home Jenna", stol="Stół dębowy 200 × 100", schody="Schody i balustrada", zabudowa_schody="Zabudowa pod schodami, dąb", listwy="Listwy L2", lampa="Lampa J1", posadzka="P1 gres 120 × 60")


def material(M, m):
    if m in M:
        return M[m]
    return mat("Barwa " + m[1:], kol=m[1:].upper(), szorst=.55)


def model(M, g):
    G = {}
    for i, (gr, m) in DZ.items():
        if gr != g:
            continue
        e = J["el"][i]
        o = z_ifc(e, material(M, m), f"{e['n'].split(' ')[0]} {m}")
        o["pom"] = e["p"]
        for q in o.data.polygons:
            q.use_smooth = True
        bm = bmesh.new()
        bm.from_mesh(o.data)
        ost = [x for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > math.radians(35)]
        for x in ost:
            x.smooth = False
        n = len(bm.faces)
        bm.to_mesh(o.data)
        bm.free()
        if n < 40 and m in ("kamien", "trawertyn", "dab_x", "dab_y", "dab_p", "cokol", "stal"):       # ostre płyty z IFC: mikrofaza
            faza(o, 1.2 if m == "kamien" else .8, 2)
        w = o.modifiers.new("Normalne", "WEIGHTED_NORMAL")                  # płaskie lica bez cieni po fazach
        w.keep_sharp, w.weight = True, 90
        utrwal(o)
        if m.startswith("dab"):
            o["deski"] = 1
        G.setdefault((e["n"], m, e.get("dyn") and e["n"]), []).append(o)
    for (n, m, d), L in G.items():
        o = scalone(L, L[0].name) or L[0]
        if d:
            o["dyn"] = d


def karnisz_j(M):
    v = np.concatenate([DV[e["v"][0]:sum(e["v"])] for e in J["el"] if e["n"].startswith("K-O6") and e["m"] == "#e9e2d6"]) * 1000
    x = v[:, 0]
    s = (x.min() + x.max()) / 2
    y = float(v[:, 1].min() + v[:, 1].max()) / 2
    zaslona("zasłona zachodnia", float(x.min()), float(x[x < s].max()), y, M["zaslona_j"], 3, H=2796)
    zaslona("zasłona wschodnia", float(x[x > s].min()), float(x.max()), y, M["zaslona_j"], 4, H=2796)
    for e in J["el"]:
        if e["n"].startswith("K-O6") and e["m"] != "#e9e2d6":
            o = z_ifc(e, M["biel"], "maskownica" if e["m"] == "#ece5dc" else "szyna")
            faza(o, 1)
    for o in bpy.context.scene.objects:
        o["info"], o["k"], o["w"], o["pom"] = next(e["n"] for e in J["el"] if e["n"].startswith("K-O6")), 0, "wyposazenie", "1.10"


if __name__ == "__main__":
    for n in [a for a in ARG if a in OPISY or a == "karnisz_j"] or [*OPISY, "karnisz_j"]:
        M = nowa()
        karnisz_j(M) if n == "karnisz_j" else model(M, n)
        zapisz(n, "dzienna", OPISY.get(n, "Karnisz jadalni z zasłonami"))
