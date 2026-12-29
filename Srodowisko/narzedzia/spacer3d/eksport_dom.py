# -*- coding: utf-8 -*-
"""Dom → siatki, instalacje, pomieszczenia i siatka chodzenia dla spaceru 3D.
Bryły: IFC wydania PT03 (Parter.ifc: parter; Poddasze.ifc: poddasze i dach). Trasy: YAML z 01_Baza_Domu i te same funkcje, z których powstają arkusze CO / IS.
Kable parteru: projekt podaje punkt, obwód i rozdzielnicę, bez trasy; trasa jest tu wyznaczona najkrótszą drogą przy ścianach i w aplikacji opisana jako poglądowa."""
import colorsys
import heapq
import json
import math
import sys

import numpy as np
import trimesh
import yaml
from PIL import Image, ImageDraw
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from ifc_siatki import licz
from wspolne import OUT, ROOT, Zapis
from zamienniki import zamien

sys.path.insert(0, str(ROOT / "Srodowisko/narzedzia/pt2"))
import cad_instalacje_dom as CI  # noqa: E402
import kable_poddasza as KP  # noqa: E402
import podlogowka_dom as PD  # noqa: E402

Y = lambda n: yaml.safe_load((ROOT / "01_Baza_Domu" / n).read_text("utf8"))
BUD = Y("budynek.yaml")
INS = BUD["instalacje"]
ZP = 3.23                                               # gotowa posadzka poddasza
Z = Zapis("dom")
EL = {"IfcOutlet", "IfcLightFixture", "IfcJunctionBox", "IfcElectricDistributionBoard", "IfcSwitchingDevice", "IfcElectricGenerator"}
SH = {"IfcSensor", "IfcCommunicationsAppliance", "IfcController", "IfcActuator"}
KON = {"IfcFooting", "IfcMember", "IfcBeam", "IfcColumn"}


def material(r, i, w):
    """Klucz materiału: nazwa z biblioteki aplikacji albo kolor #rrggbb z IFC."""
    n, rgb = r["name"], r["mats"][i][1]
    tr = r["mats"][i][2]
    c = tuple(round(v, 2) for v in rgb)
    if tr == tr and tr > .4:
        return "szklo"
    if w == "sciany":
        return "elewacja" if c == (.93, .93, .9) else "beton" if c in ((.75, .75, .73), (.8, .8, .78)) else "blacha" if c == (.22, .24, .26) else "tynk"
    if w == "dach":
        return "blacha" if c == (.28, .31, .33) else "papa" if c == (.36, .37, .38) else "tynk"
    if w == "podlogi":
        return "gres60" if "1.14" in n else "pu" if "1.15" in n else "dab" if "dąb" in n else "panel" if "Panele" in n else "gres"
    if r["cls"] in KON:
        return "drewnokon" if r["cls"] == "IfcMember" else "beton"
    return "#%02x%02x%02x" % tuple(int(round(v * 255)) for v in rgb)


def warstwa(r):
    c, n, k = r["cls"], r["name"], r["cont"] or ""
    if c in ("IfcPipeSegment", "IfcDuctSegment"):
        return None                                     # rysowane jako osie z budynek.yaml
    if c in KON or k == "Fundamenty":
        return "konstrukcja"
    if n.startswith(("POS-", "PODLOGA-")):
        return "podlogi"
    if c in ("IfcWall", "IfcChimney") or n.startswith(("ZG-", "T17", "M06", "R00", "OB-2.07")):
        return "sciany"
    if c == "IfcSlab" and k == "Dach" or n.startswith("D2 ") or c == "IfcRoof":
        return "dach"
    if c == "IfcSlab" or n.startswith(("SUF-", "OCI-", "P3-")):
        return "stropy"
    if c in ("IfcDoor", "IfcWindow"):
        return "stolarka"
    if c in EL | SH:
        return "osprzet"
    if c in ("IfcUnitaryEquipment", "IfcTank", "IfcFilter", "IfcDistributionChamberElement", "IfcFlowMeter", "IfcDuctSilencer") or c == "IfcValve" and n.startswith("CO0"):
        return "urzadzenia"
    return "wyposazenie"


def skrzydlo(r):
    """Podział stolarki na części stałe i ruchome: (maska trójkątów, opis ruchu) — drzwi obrotowe, przesuwne, brama."""
    n, V, F = r["name"], r["v"], r["f"]
    m = trimesh.Trimesh(V, F, process=True)
    cc = trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(m.faces)), min_len=1)
    if len(m.faces) != len(F):
        return None
    q = []
    for c in cc:
        P = m.vertices[np.unique(m.faces[c])]
        q.append((c, P.min(0), P.max(0), np.prod(np.sort(P.max(0) - P.min(0))[1:])))
    q.sort(key=lambda a: -a[3])
    lo0, hi0 = V.min(0), V.max(0)
    ax = 0 if hi0[0] - lo0[0] > hi0[1] - lo0[1] else 1
    wez = lambda f: [a for a in q if f(a)]
    klucz = n.split()[0]
    if klucz.startswith("DG1"):
        return [(np.concatenate([a[0] for a in q]), dict(t="brama", z=float(hi0[2]), c=[float((lo0[0] + hi0[0]) / 2), float((lo0[1] + hi0[1]) / 2)]))]
    if klucz == "O6":
        L, dx = wez(lambda a: a[1][0] > 7.31 and a[1][1] < -13.35 or abs(a[1][0] - 7.34) < .015), -1.42
    elif klucz == "O4-1.07":
        L, dx = wez(lambda a: a[1][0] > 15.2), -.9
    elif klucz == "O5":
        L, dx = wez(lambda a: a[1][0] > 11.85), 0
    elif klucz == "O7":
        L, dx = q, 0
    elif klucz == "KB-2":
        L, dx = wez(lambda a: a[2][1] <= -9.55 and a[2][2] <= 2.21), 0
    elif klucz == "Dz1":
        L, dx = wez(lambda a: a[1][0] > 10.12 and a[2][0] < 11.2), 0
    elif klucz.startswith("D-"):
        s = q[0]
        L, dx = [s] + [a for a in q[1:] if a[1][ax] >= s[1][ax] - .01 and a[2][ax] <= s[2][ax] + .01 and a[2][2] - a[1][2] < .3 and a[2][2] < s[2][2] - .3], 0
    else:
        return None
    if not L:
        return None
    lo, hi = np.min([a[1] for a in L], 0), np.max([a[2] for a in L], 0)
    c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2]
    if dx:
        d = dict(t="przesuw", d=[dx, .075, 0], c=c)
    else:
        kl = [a for a in L if a[3] < .05]                # klamka wskazuje bok zamka
        zam = np.mean([(a[1][ax] + a[2][ax]) / 2 for a in kl]) if kl else lo[ax]
        os_ = hi[ax] if zam < c[ax] else lo[ax]
        if klucz == "KB-2":
            os_ = 4.94
        elif klucz in ("O5", "Dz1"):
            os_ = hi[ax]
        p = [os_, c[1]] if ax == 0 else [c[0], os_]
        zew = {"Dz1": 1, "O5": 1, "O7": 1, "KB-2": 1}.get(klucz, 1)    # strona otwarcia liczona w aplikacji: skrzydło otwiera się od osoby
        d = dict(t="obrot", o=p, c=c, zew=zew, stale=klucz in ("Dz1", "O5", "O7", "KB-2"))
    return [(np.concatenate([a[0] for a in L]), {k: ([float(x) for x in v] if isinstance(v, list) else v) for k, v in d.items()})]


SPEC = []


def bryly():
    P, _ = licz("Parter")
    G, sp = licz("Poddasze")
    gora = lambda k: k in ("Piętro", "Dach") or (k or "").startswith("2.")
    R = [r for r in P if not gora(r["cont"])] + [r for r in G if gora(r["cont"])]
    for r in R:
        w = warstwa(r)
        n, k = r["name"], r["cont"] or ""
        r["name"] = n = n.replace("{'", "").replace("': '", ": ").replace("'}", "")
        if w == "wyposazenie" and k[:2] == "1." and zamien(Z, r):
            continue
        if w is None or not len(r["f"]) or n.startswith(("E06", "E04", "B02 ", "DACH ")) and len(r["f"]) <= 12:
            if n.startswith(("E06", "E04", "B02 ")):
                SPEC.append(r)
            continue
        kon = 2 if k == "Dach" and w != "stropy" or n.startswith("OCI-") else 1 if k == "Piętro" or k.startswith("2.") else 0
        if n.startswith(("D2 ", "Sc-0.1")):
            kon = 0 if n.startswith("Sc") else 1
        if n.startswith("SUF-"):                         # sufity poddasza znikają razem z dachem, strop parteru razem z poddaszem
            kon = 2
        if n.startswith("STROP-0"):
            kon = 1
        pok = k if k[:1] in "12" and "." in k else {"Parter": "parter", "Piętro": "poddasze", "Dach": "dach"}.get(k, "fundamenty")
        ruch = skrzydlo(r) if w == "stolarka" and r["cls"] == "IfcDoor" else None
        if n.startswith("E13"):
            ruch = [(np.arange(len(r["f"])), dict(t="przesuw", d=[-.98, 0, 0], c=[7.9, -6.43]))]
            w = "stolarka"
        if n.startswith("P3-"):
            w = "podlogi"
        zost = np.ones(len(r["f"]), bool)
        for t, d in ruch or []:
            zost[t] = False
            for i in np.unique(r["mi"][t]):
                Z.dodaj(w, kon, pok, n, material(r, i, w), r["v"], r["f"][t][r["mi"][t] == i], d)
        for i in np.unique(r["mi"]):
            s = (r["mi"] == i) & zost
            m = material(r, i, w) if i >= 0 else "tynk"
            if n.startswith("P3-"):                      # posadzka piętra: wierzch wg pomieszczenia, reszta to jastrych i styropian
                f = r["f"][s]
                c = r["v"][f].mean(1)
                if round(r["mats"][i][1][0], 2) == .74:
                    laz = (c[:, 0] > 7.74) & (c[:, 0] < 12.24) & (c[:, 1] > -8.38)
                    Z.dodaj("podlogi", kon, pok, n + ", łazienka", "gres", r["v"], f[laz])
                    Z.dodaj("podlogi", kon, pok, n, "panel", r["v"], f[~laz])
                else:
                    Z.dodaj("stropy", kon, pok, n, "beton", r["v"], f)
                continue
            Z.dodaj(w, kon, pok, n, m, r["v"], r["f"][s])
    for r in SPEC:                                       # w IFC jeden prostopadłościan; kształt wg opisu elementu
        lo, hi, n = r["v"].min(0), r["v"].max(0), r["name"]
        if n.startswith("E04"):
            Z.walec("wyposazenie", 0, "1.01", n, "tkanina", *((lo + hi)[:2] / 2), .02, hi[2], .21, .22)
        elif n.startswith("B02"):
            x0, y0, x1, y1 = lo[0], lo[1], hi[0], hi[1]
            s = lambda m, *L: Z.skrzynki("wyposazenie", 0, "1.07", n, m, L)
            s("tkanina2", ((x0, y0, .08), (x1 - .12, y1, .34)), ((x1 - .12, y0, .08), (x1, y1, hi[2])))
            s("#f1efe9", ((x0 + .06, y0 + .08, .34), (x1 - .12, y1 - .08, .54)))
            s("#d8d2c6", ((x0 + .05, y0 + .05, .54), (x1 - .75, y1 - .05, .60)))
            ym = (y0 + y1) / 2
            s("#f7f5f0", ((x1 - .62, y0 + .16, .54), (x1 - .16, ym - .06, .68)), ((x1 - .62, ym + .06, .54), (x1 - .16, y1 - .16, .68)))
        else:                                            # ścianka loftowa: rama 40 mm, dwa pola stałe i skrzydło po środku
            x0, x1, y = lo[0], hi[0], (lo[1] + hi[1]) / 2
            a, c = x0 + .36, x1 - .36
            fr = [((x0, y - .02, 0), (x0 + .04, y + .02, 2.8)), ((x1 - .04, y - .02, 0), (x1, y + .02, 2.8)), ((x0 + .04, y - .02, 2.76), (x1 - .04, y + .02, 2.8)), ((a - .04, y - .02, 0), (a, y + .02, 2.76)), ((c, y - .02, 0), (c + .04, y + .02, 2.76)), ((a, y - .02, 2.12), (c, y + .02, 2.16))]
            fr += [((u, y - .012, z), (v, y + .012, z + .02)) for u, v in ((x0 + .04, a - .04), (c + .04, x1 - .04)) for z in (0, .9, 1.8)]
            Z.skrzynki("stolarka", 0, "1.01", n, "ciemny", fr)
            Z.skrzynki("stolarka", 0, "1.01", n, "szklo", [((x0 + .04, y - .004, 0), (a - .04, y + .004, 2.76)), ((c + .04, y - .004, 0), (x1 - .04, y + .004, 2.76)), ((a, y - .004, 2.16), (c, y + .004, 2.76))])
            d = dict(t="obrot", o=[float(c), float(y)], c=[float((a + c) / 2), float(y)], zew=1, stale=False)
            Z.skrzynki("stolarka", 0, "1.01", n, "ciemny", [((a, y - .015, .01), (a + .035, y + .015, 2.12)), ((c - .035, y - .015, .01), (c, y + .015, 2.12)), *[((a + .035, y - .015, z), (c - .035, y + .015, z + .035)) for z in (.01, .9, 2.085)]], d)
            Z.skrzynki("stolarka", 0, "1.01", n, "szklo", [((a + .035, y - .004, .01), (c - .035, y + .004, 2.12))], d)
    return R, sp


# ============================================================ instalacje: osie [m]
I = []


def rura(w, t, n, d, p, **k):
    p = [[round(float(c), 4) for c in q] for q in p]
    p = [q for i, q in enumerate(p) if not i or q != p[i - 1]]
    if len(p) > 1:
        I.append(dict(w=w, t=t, n=n, d=d, p=p, **k))


mz = lambda P, z: [(x / 1000, y / 1000, z) for x, y in P]


def ogrzewanie():
    for k in (0, 1):
        M, z = PD.model(k), (ZP if k else 0) - .082      # oś 16×2 na styropianie: jastrych −0,02…−0,09
        dl = {}
        for p, g in M.rury().items():
            c, s, pol = list(g.coords), 0, g.length / 2
            a, b_ = [c[0]], []
            for u, v in zip(c[:-1], c[1:]):
                s += math.dist(u, v)
                (a if s < pol else b_).append(v)
            nz = M.D["petle"].get(p, {}).get("nazwa", "gabinet")
            op = f"{p} pętla podłogówki 16×2, {nz}, {g.length / 1000:.1f} m".replace(".", ",").replace("CO01,", "CO01.").replace("CO02,", "CO02.").replace("CO03,", "CO03.")
            rura("co", "zas", op + " — zasilanie", .016, mz(a, z), k=k)
            rura("co", "pow", op + " — powrót", .016, mz([a[-1], *b_], z), k=k)
        zm = 3.06 if k else -.15
        for n, r in CI.magistrale(k):
            for w, g in r.items():
                rura("co", "zas" if w == "S-CO-ZAS" else "pow", f"Magistrala {n} 26×3 w izolacji podłogi", .034, mz(g.coords, zm), k=k)
    T = CI.trasy()
    for n, x, y, z0, z1 in (("CO01", 4760, -6700, -.15, .3), ("CO02", 11740, -7220, -.15, .3), ("CO03", 9210, -11490, 3.06, 3.7)):
        for dx, t in ((-40, "zas"), (40, "pow")):
            rura("co", t, f"Podejście do rozdzielacza {n}", .034, [((x + dx) / 1000, y / 1000, z0), ((x + dx) / 1000, y / 1000, z1)], k=int(n == "CO03"))
    return T


def woda(T):
    kol = {"S-KAN": "kan", "S-WOD-ZW": "zw", "S-WOD-CWU": "cwu", "S-WOD-CYR": "cyr"}
    naz = {"kan": "Kanalizacja", "zw": "Zimna woda", "cwu": "Ciepła woda", "cyr": "Cyrkulacja CWU"}
    SAN = Y("instalacje/wod_kan.yaml")["sanitarne"]
    for q in T["rury"]:
        t = kol[q["w"]]
        d = float(q["dn"].replace("Ø", "").split("×")[0]) / 1000
        z = -.205 if t != "kan" else (-1.0 if q["id"] == "KA-ZB" else -.9 if q["id"].startswith("KA") else -.7)
        p = mz(q["pkt"], z)
        s = SAN.get(q["do"])
        if s:                                            # pion do przyboru na wysokość podejścia
            e = np.array(s["xy"]) / 1000
            koniec = min((0, -1), key=lambda i: math.dist(p[i][:2], e))
            h = max(s["h"] / 1000, .02)
            if q["do"] in ("N1", "WP1") and t == "kan":
                h = -.05
            if q["do"].startswith("WC") and t == "kan":
                h = .22
            x, y, _ = p[koniec]
            p = [(x, y, h), *p] if koniec == 0 else [*p, (x, y, h)]
        elif t == "kan" and not q["id"].startswith("KA"):
            pass
        rura("wod" if t != "kan" else "kan", t, f"{q['id']} {naz[t].lower()} {q['dn']} do {q['do']}" + (f": {s['opis'][:60]}" if s else ""), d + (.012 if t != "kan" else 0), p, k=0)
        if t == "kan" and not q["id"].startswith("KA"):  # zejście odgałęzienia do kolektora
            x, y, _ = p[-1] if not s or math.dist(p[0][:2], np.array(s["xy"]) / 1000) < .3 else p[0]
            rura("kan", "kan", f"{q['id']} włączenie do kolektora", d, [(x, y, -.7), (x, y, -.9)], k=0)
    x, y = 2.625, -8.675
    for i, t in enumerate(("zw", "cwu", "cyr")):         # od urządzeń w 1.14 do izolacji posadzki
        rura("wod", t, f"{naz[t]}, zejście z kotłowni 1.14", .03, [(x, y + (i - 1) * .045, -.205), (x, y + (i - 1) * .045, 1.2)], k=0)
    # pion S1
    S = Y("instalacje/pion_s1.yaml")
    for (kx, (z, d, p)), (x, y, z0, z1, dd) in zip(S["podejscia"].items(), INS["piony"]["S1"]["rury"]):
        t = {"CO-Z": "zas", "CO-P": "pow", "ZW": "zw", "CWU": "cwu", "CYR": "cyr"}[kx]
        w = "co" if t in ("zas", "pow") else "wod"
        rura(w, t, f"Pion S1, {kx} {S['rury'][kx]} do: {S['cel'][kx]}", dd / 1000 * .7, [*mz(p, z / 1000), (x / 1000, y / 1000, z / 1000), (x / 1000, y / 1000, 3.09)], k=0)
        rura(w, t, f"Podejście z urządzeń kotłowni, {kx}", dd / 1000 * .7, [(p[0][0] / 1000, p[0][1] / 1000, 1.5), (p[0][0] / 1000, p[0][1] / 1000, z / 1000)], k=0)
    for x, y, z0, z1, d in INS["piony"]["KS1"]["rury"]:
        rura("kan", "kan", "Pion KS1 Ø110", d / 1000, [(x / 1000, y / 1000, z0 / 1000), (x / 1000, y / 1000, z1 / 1000)], k=0 if z0 < 0 else 1)
    rura("kan", "kan", "Wywiewka KS1 Ø110: pod krokwiami do kalenicy, wylot 0,5 m nad połacią", .11, [[c / 1000 for c in q] for q in INS["piony"]["KS1"]["wywiewka"]["pkt"]], k=1)
    rura("kan", "kan", "Pion KS1, odsadzka w izolacji podłogi 2.03", .11, [(11.9, -5.0, 3.06), (11.9, -4.45, 3.07)], k=1)
    W, B = Y("instalacje/poddasze_co_PD11.yaml"), Y("instalacje/poddasze.yaml")
    for g, L in W["woda"].items():
        for i, t in enumerate(("zw", "cwu", "cyr")):
            if g == "WC3" and t != "zw" or g != "magistrala" and t == "cyr":
                continue
            o = LineString([(x, -s) for x, s in L]).offset_curve((i - 1) * 45, join_style=2)
            p = mz(o.coords, 3.09)
            if g != "magistrala":
                p.append((*p[-1][:2], ZP + (1.0 if g == "WC3" else .55 if g == "U3" else .6 if g == "W1" else 1.1)))
            rura("wod", t, f"Poddasze, {naz[t].lower()}: {g}", .03, p, k=1)
    for g, L in B["odpływy"].items():
        z = ZP + W["os_odplywu"][g] / 1000
        dn = W["dn_dodatkowe"].get(g, 110 if g == "WC3" else 50)
        rura("kan", "kan", f"Poddasze, odpływ {g} DN{dn}", dn / 1000, mz(L, z), k=1)
    K = Y("instalacje/klimatyzacja.yaml")
    for g, s in K["skropliny"].items():
        z0, z1 = (v / 1000 for v in s["z"])
        p = [(x / 1000, y / 1000, z0 + (z1 - z0) * i / (len(s["pkt"]) - 1)) for i, (x, y) in enumerate(s["pkt"])]
        if s.get("syfon"):
            p.append((p[-1][0], p[-1][1], s["syfon"][2] / 1000))
        rura("klim", "skropliny", f"Skropliny {g}, {s['rura']}, do: {s['do']}", .032, p, k=int(g == "W17"))
    for g, t in K["trasy"].items():
        b = t["bruzda"]
        x, y = (v / 1000 for v in b["xy"])
        br = [((x, u / 1000) if b["sciana"] == "SW19a" else (u / 1000, y)) + (v / 1000,) for u, v in b["pkt"]]      # bruzda razem z odcinkiem skośnym
        p = [*br, (*br[-1][:2], 3.07), *mz(t["podloga"][1:], 3.07), (K["elewacja"]["x"] / 1000, t["podloga"][-1][1] / 1000, 3.06), (K["elewacja"]["x"] / 1000, t["podloga"][-1][1] / 1000, .4), (18.42, t["podloga"][-1][1] / 1000, .3)]
        rura("klim", "czynnik", f"Czynnik R32 do {g}: {K['jednostki'][g]['model']}, {K['jednostki'][g]['kW']} kW", .07, p, k=0 if g != "W17" else 1)
    rura("went", "kominek", INS["kanaly"]["KOMINEK"]["opis"], .12, [[c / 1000 for c in q] for q in INS["kanaly"]["KOMINEK"]["pkt"]], k=0)


def wentylacja():
    V = Y("instalacje/wentylacja_ac.yaml")["wentylacja"]
    for k, L in CI.kanaly().items():
        t, z = ("naw", 3.027) if k[0] == "N" else ("wyw", 3.081)
        for g in L:
            c = mz(g.coords, z)
            rura("went", t, f"{k} kanał płaski 51 × 132 w ociepleniu nad stropem parteru, {V[k]['q']} m³/h", [.132, .051], c, k=0)
        x, y = (v / 1000 for v in V[k]["xy"])
        rura("went", t, f"{k} skrzynka rozprężna i zawór, {V[k]['q']} m³/h: {V[k]['uwaga'][:90]}", .125, [(x, y, z), (x, y, 2.79)], k=0)
    x, y = (v / 1000 for v in V["KN-1.11"]["xy"])
    rura("went", "czerp", "KN-1.11 kompensacja okapu Ø160", .16, [(x, y, 2.45), (x - .5, y, 2.45)], k=0)
    for k, q in INS["kanaly"].items():
        if k == "KOMINEK":
            continue
        t = "okap" if k == "OKAP" else "czerp" if k == "CZERP" else "wyrz" if k == "WYRZ" else "naw" if k.startswith(("NAW", "R-N")) else "wyw"
        rura("went", t, f"{k}: {q['opis']}", q["d"] / 1000, [[c / 1000 for c in p] for p in q["pkt"]], k=1)


# ============================================================ elektryka
def punkty():
    o = []
    D = json.loads((ROOT / "01_Baza_Domu/instalacje/punkty_parter_baza.json").read_text("utf8"))["punkty"]
    for i, p in D.items():
        o.append(dict(id=i, p=p[0], g=p[1], x=p[2] / 1000, y=p[3] / 1000, z=p[4] / 1000, ob=p[6], st=p[5], kab=p[7], n=p[8], r=p[9], k=0))
    for f in sorted((ROOT / "02_Kondygnacje/02_Poddasze").glob("2.0*/pokoj.yaml")):
        y = yaml.safe_load(f.read_text("utf8"))
        for i, v in y["punkty"].items():
            x, yy, h = v["xyz"]
            o.append(dict(id=i, p=y["pomieszczenie"], g=v["grupa"], x=x / 1000, y=yy / 1000, z=h / 1000 + ZP, ob=str(v.get("obwod")), st=str(v.get("ster")), kab=str(v["kabel"][0]), typ=str(v["kabel"][1]), n=v["funkcja"], r="RP1", k=1))
    return o


ROZ = {"RG": (.275, -7.6), "R-AUT": (.275, -7.6), "SATEL": (.33, -8.4), "RACK": (.43, -8.9), "AUDIO-1.14": (.43, -8.9), "RPral": (11.94, -7.97), "LS02": (11.75, -7.0), "LS01": (5.14, -6.72)}


def kable(P):
    """Parter: najkrótsza droga po siatce 0,1 m nad stropem, przy ścianach taniej (wspólne wiązki). Poddasze: koryta i gałęzie z kable_poddasza.yaml."""
    U = unary_union([g for _, g in CI.sciany(0)]).buffer(60)
    x0, y0, s = -.1, -17.6, .1
    nx, ny = 183, 180
    im = Image.new("L", (nx, ny), 0)
    dr = ImageDraw.Draw(im)
    for g in getattr(U, "geoms", [U]):
        dr.polygon([((x / 1000 - x0) / s, (y / 1000 - y0) / s) for x, y in g.exterior.coords], fill=1)
        for r in g.interiors:
            dr.polygon([((x / 1000 - x0) / s, (y / 1000 - y0) / s) for x, y in r.coords], fill=0)
    mur = np.array(im)
    dom = CI.PD.box(-120, -17560, 17880, 120)
    kraw = {}
    for roz in ROZ:
        q = [p for p in P if p["k"] == 0 and p["r"] == roz]
        if not q:
            continue
        kom = lambda x, y: (min(nx - 1, max(0, round((x - x0) / s))), min(ny - 1, max(0, round((y - y0) / s))))
        a = kom(*ROZ[roz])
        D, pop, H = {a: 0}, {}, [(0, a, None)]
        while H:
            d, u, kier = heapq.heappop(H)
            if d > D[u]:
                continue
            for k_, (dx, dy) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
                v = (u[0] + dx, u[1] + dy)
                if 0 <= v[0] < nx and 0 <= v[1] < ny:
                    e = d + (.4 if mur[v[1], v[0]] else 1) + (0 if kier in (None, k_) else .6)
                    if e < D.get(v, 1e9):
                        D[v], pop[v] = e, u
                        heapq.heappush(H, (e, v, k_))
        for p in q:
            t = "230" if p["g"] in "GL" and not (p["ob"].startswith("—") or "24 V" in p["n"][:40]) else "selv"
            z = 2.965 if t == "230" else 2.985
            u = kom(p["x"], p["y"])
            cx, cy = x0 + u[0] * s, y0 + u[1] * s
            rura("el" if t == "230" else "sh", t, f"{p['kab']} do {p['id']}, obwód {p['ob']}, z {roz}; trasa poglądowa", .012, [(cx, cy, z), (p["x"], p["y"], z), (p["x"], p["y"], p["z"])], k=0)
            while u in pop:
                e = tuple(sorted((u, pop[u])))
                kraw.setdefault((t, e), set()).add(p["kab"])
                u = pop[u]
        x, y = ROZ[roz]
        for t, w, z, dx in (("230", "el", 2.965, -.05), ("selv", "sh", 2.985, .05)):
            rura(w, t, f"Pion kabli {roz}", .05, [(x, y + dx, z), (x, y + dx, {"RPral": 1.9, "RACK": 1.1, "AUDIO-1.14": 1.1, "LS01": .8, "LS02": .8}.get(roz, 1.9))], k=0)
    # łączenie krawędzi drzewa w proste odcinki o tej samej liczbie kabli
    for t in ("230", "selv"):
        E = {e: len(c) for (q, e), c in kraw.items() if q == t}
        for ax in (0, 1):
            gr = {}
            for (a, b), n in E.items():
                if a[1 - ax] == b[1 - ax]:
                    gr.setdefault((a[1 - ax], n), []).append(a[ax])
            for (c, n), L in gr.items():
                L.sort()
                st = L[0]
                for i, v in enumerate(L):
                    if i + 1 == len(L) or L[i + 1] != v + 1:
                        f = lambda q: (x0 + q * s, y0 + c * s) if ax == 0 else (x0 + c * s, y0 + q * s)
                        z = 2.965 if t == "230" else 2.985
                        rura("el" if t == "230" else "sh", t, f"Wiązka {n} {'kabla' if n == 1 else 'kabli'}; trasa poglądowa", round(.010 + .008 * math.sqrt(n), 3), [(*f(st), z), (*f(v + 1), z)], k=0)
                        st = L[i + 1] if i + 1 < len(L) else 0
    # poddasze
    K = KP.K
    for t in ("230", "selv"):
        for o in K["koryto"]["odcinki"].values():
            y = sum(o[t]) / 2000
            rura("el" if t == "230" else "sh", t, f"Koryto poddasza 60 mm, {'230 V' if t == '230' else '24 V i sygnały'}", [.06, .05], [(o["x"][0] / 1000, y, ZP + 2.72), (o["x"][1] / 1000, y, ZP + 2.72)], k=1)
    for n, g in K["galezie"].items():
        rura("el", "230", f"Gałąź kabli {n} wzdłuż jętek", [.1, .04], [(a / 1000, b / 1000, h / 1000 + ZP) for a, b, h in g["pkt"]], k=1)
    for t, w in (("230", "el"), ("selv", "sh")):
        x = sum(K["zejscie_RP1"][t]) / 2000
        rura(w, t, "Zejście pod skosem do RP1", [.25, .02], [(x, -9.5, ZP + 2.70), (x, -10.87, ZP + 1.98), (x, -11.03, ZP + 1.5)], k=1)
    rura("sh", "selv", "Kable z kotłowni do poddasza, otwór przy pionie S1", .07, [(.43, -8.9, 2.75), (3.18, -8.9, 2.75), (3.18, -8.66, 2.75), (3.18, -8.66, ZP + 2.6), (3.18, -9.4, ZP + 2.72)], k=1)
    rura("el", "230", "C188 WLZ RP1, YDY 5×10", .03, [(.275, -7.6, 2.7), (3.15, -8.6, 2.7), (3.15, -8.6, ZP + 2.6), (3.15, -9.5, ZP + 2.72)], k=1)
    for i, typ, pok, naz, skad, tor, (x, y, h) in KP.kable():
        x, y, h = x / 1000, y / 1000, h / 1000 + ZP
        g = K["galezie"].get(pok)
        w = "el" if tor == "230" else "sh"
        zk = ZP + 2.72
        if g and pok != "2.07":
            q = [np.array(a) / 1000 + (0, 0, ZP) for a in g["pkt"]]
            u, v = q[-2], q[-1]
            yy = max(min(y, max(u[1], v[1])), min(u[1], v[1]))
            p = [(u[0], yy, u[2] + (v[2] - u[2]) * (abs(yy - u[1]) / (abs(v[1] - u[1]) or 1))), (u[0], y, ZP + 2.60), (x, y, ZP + 2.60)]
        else:
            yk = -9.5 if tor == "230" else -9.38
            p = [(min(max(x, 3.2), 13.2), yk, zk), (min(max(x, 3.2), 13.2), y, ZP + 2.6 if y > -10.8 else h), (x, y, ZP + 2.6 if y > -10.8 else h)]
        rura(w, "230" if tor == "230" else "selv", f"{i} {typ} do {naz} ({pok}) z {'kotłowni' if skad == 'S1' else skad}", .011, [*p, (x, y, h)], k=1)


# ============================================================ siatka chodzenia
def chodzenie(ogrod):
    """Dwie warstwy wysokości (dół, góra) co 5 cm i maska przeszkód poszerzona o 18 cm. Drzwi ruchome nie są przeszkodą."""
    s, X0, Y0, X1, Y1 = .05, -6.0, -34.0, 24.0, 9.0
    nx, ny = int(round((X1 - X0) / s)), int(round((Y1 - Y0) / s))
    px = lambda g: [((x - X0) / s - .5, (y - Y0) / s - .5) for x, y in g]
    NIE = -99.0
    H = np.full((2, ny, nx), NIE, "f4")

    def maluj(L, w=1, n=0):
        im = Image.new("L", (nx, ny), n)
        d = ImageDraw.Draw(im)
        for g in L:
            d.polygon(px(g), fill=w)
        return np.array(im).astype(bool)
    H[0] = -.07
    H[0][maluj(ogrod["taras"])] = -.02
    H[0][maluj([[(.13, -17.45), (.13, -.1), (7.6, -.1), (7.6, -4.7), (13.7, -4.7), (13.7, -3.5), (17.7, -3.5), (17.7, -17.45)]])] = 0
    H[0][maluj([[(-.4, -9.95), (2.3, -9.95), (2.3, -13.3), (-.4, -13.3)]])] = -.05
    H[1][maluj([[(2.78, -3.93), (17.48, -3.93), (17.48, -17.16), (9.0, -17.16), (9.0, -13.04), (2.78, -13.04)]])] = ZP
    dziura = maluj([[(5.72, -9.58), (9.91, -9.58), (9.91, -8.57), (5.72, -8.57)]])
    H[1][dziura] = NIE
    X = (np.arange(nx) + .5) * s + X0
    # stopnie z IFC (SCHODY): 16 stopnic 190/260, pierwsza x 9,88…9,62, ostatnia 5,98…5,72 na +3,04
    prof = np.where((X > 5.72) & (X < 9.88), .19 * np.clip(np.ceil((9.88 - X) / .26), 1, 16), NIE)
    for i in np.where(prof > NIE)[0]:
        kol = dziura[:, i]
        if prof[i] <= 1.2:
            H[0][kol, i] = prof[i]
        else:                                             # wyższa część biegu na warstwie górnej; pod nią spiżarnia i schowek
            H[1][kol, i] = prof[i]
            if prof[i] < 2.1:
                H[0][kol, i] = NIE
    H[1][dziura & (X < 5.8)[None, :] & (H[1] <= NIE)] = ZP  # styk biegu z posadzką holu
    M = np.zeros((2, ny, nx), bool)
    for i, e in enumerate(Z.el):
        if "dyn" in e or e["w"] not in ("sciany", "stolarka", "wyposazenie", "urzadzenia") or e["n"].startswith(("SCHODY", "S-DYWAN", "B08")) or "ywan" in e["n"] or "arnisz" in e["n"]:
            continue
        T = Z.V[i][Z.F[i]]
        z0, z1 = T[:, :, 2].min(1), T[:, :, 2].max(1)
        for k in ((0,) if e["k"] == 0 else (1,)):
            ok = (z1 > (ZP if k else -.1) + .3) & (z0 < (ZP if k else 0) + 1.75)
            t = T[ok]
            if not len(t):
                continue
            n = np.clip(np.ceil(np.linalg.norm(t[:, [1, 2, 0]] - t, axis=2).max(1) / .045), 1, 400).astype(int)
            for m in np.unique(n):
                a, b = np.meshgrid(np.arange(m + 1), np.arange(m + 1))
                w = (a + b) <= m
                a, b = a[w] / m, b[w] / m
                q = t[n == m]
                for blok in np.array_split(q, max(1, len(q) * len(a) // 2_000_000)):
                    Q = (blok[:, None, 0] * (1 - a - b)[None, :, None] + blok[:, None, 1] * a[None, :, None] + blok[:, None, 2] * b[None, :, None]).reshape(-1, 3)
                    ix, iy = ((Q[:, 0] - X0) / s).astype(int), ((Q[:, 1] - Y0) / s).astype(int)
                    g = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
                    ix, iy, zz = ix[g], iy[g], Q[g, 2]
                    h = H[k][iy, ix]
                    g = (zz > h + .32) & (zz < h + 1.72) & (h > NIE)
                    M[k][iy[g], ix[g]] = True
    M[0] |= maluj(ogrod["kolizje"])
    M[0] |= ~maluj([ogrod["dzialka"]])
    M[0][:, :] &= True
    r = 3                                                 # 0,15 m + pół komórki
    P = np.pad(M, ((0, 0), (r, r), (r, r)), constant_values=True)
    D = np.zeros_like(M)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1:
                D |= P[:, r + dy:r + dy + ny, r + dx:r + dx + nx]
    Image.fromarray(np.where(D[1], 0, np.where(H[1] > 0, 255, 90)).astype("u1")[::-1]).crop((150, 230, 500, 540)).resize((1400, 1240)).save(OUT / "maska_gora.png")
    H[D] = NIE
    H[1][H[1] <= NIE] = NIE
    return H, dict(s=s, x0=X0, y0=Y0, nx=nx, ny=ny)


def zalej(H, g, start):
    """Komórki osiągalne pieszo z punktu startu (różnica poziomów ≤ 0,3 m)."""
    R = np.zeros(H.shape, bool)
    ix, iy = int((start[0] - g["x0"]) / g["s"]), int((start[1] - g["y0"]) / g["s"])
    st = [(0, iy, ix)]
    R[0, iy, ix] = True
    while st:
        k, y, x = st.pop()
        h = H[k, y, x]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v, u = y + dy, x + dx
            if 0 <= v < g["ny"] and 0 <= u < g["nx"]:
                for q in (0, 1):
                    if not R[q, v, u] and H[q, v, u] > -50 and abs(H[q, v, u] - h) <= .32:
                        R[q, v, u] = True
                        st.append((q, v, u))
    return R


def widoki(pok, R, H, g):
    """Punkt startowy pokoju: osiągalna komórka o możliwie długim widoku przez środek pokoju."""
    for p in pok:
        x0, y0, x1, y1 = p["b"]
        k = int(p["id"][0] == "2")
        i0, i1 = int((x0 - g["x0"]) / g["s"]), int((x1 - g["x0"]) / g["s"])
        j0, j1 = int((y0 - g["y0"]) / g["s"]), int((y1 - g["y0"]) / g["s"])
        q = np.argwhere(R[k, j0:j1, i0:i1] & (abs(H[k, j0:j1, i0:i1] - (ZP if k else 0)) < .06))
        P = Polygon(p["obrys"])
        L = [(g["x0"] + (i0 + a + .5) * g["s"], g["y0"] + (j0 + b + .5) * g["s"]) for b, a in q[::3]]
        L = [c for c in L if P.contains(Point(c)) and (k == 0 or 1)]
        p["pole"] = len(L)
        if not L:
            print("NIEOSIĄGALNY", p["id"], p["n"])
            continue
        kom = lambda a: H[k, int((a[1] - g["y0"]) / g["s"]), int((a[0] - g["x0"]) / g["s"])]
        wolne = lambda a, r: all(kom((a[0] + r * math.cos(t), a[1] + r * math.sin(t))) > -50 for t in np.linspace(0, 6.283, 9)[:8])
        for r in (.4, .25, .12):                         # stań tak, by ściana ani mebel nie zasłaniały kadru
            luz = [a for a in L if wolne(a, r)]
            if len(luz) > 8:
                L = luz
                break
        E, best = P.exterior, (-1,)
        for a in L[::max(1, len(L) // 40)]:              # najgłębszy widok w obrysie pokoju w kącie ±28°
            d = []
            for t in np.radians(np.arange(0, 360, 14)):
                x = LineString([a, (a[0] + 12 * math.cos(t), a[1] + 12 * math.sin(t))]).intersection(E)
                d.append(min((math.dist(a, c.coords[0]) for c in getattr(x, "geoms", [x]) if not c.is_empty), default=0))
            d = np.minimum(d, 6)
            w = d + np.roll(d, 1) + np.roll(d, -1) + .7 * (np.roll(d, 2) + np.roll(d, -2))
            i = int(w.argmax())
            if w[i] > best[0]:
                best = (float(w[i]), a, math.radians(i * 14), float(d[i]))
        _, a, t, d = best
        p["start"] = [round(a[0], 2), round(a[1], 2)]
        p["cel"] = [round(a[0] + d * .8 * math.cos(t), 2), round(a[1] + d * .8 * math.sin(t), 2)]


def pomieszczenia(sp):
    pok = []
    for n, nz, V, F in sp:
        zmin = V[:, 2].min()
        f = F[(abs(V[F][:, :, 2] - zmin) < .01).all(1)]
        U = unary_union([Polygon(V[t][:, :2]) for t in f]).buffer(.001, join_style=2)
        U = max(getattr(U, "geoms", [U]), key=lambda a: a.area)
        pok.append(dict(id=n, n=nz, b=[round(float(v), 3) for v in U.bounds], z=[float(zmin), float(V[:, 2].max())], a=round(U.area, 1), obrys=[[round(x, 3), round(y, 3)] for x, y in U.exterior.coords]))
    return pok


KADRY = {"1.05": dict(start=[16.0, -8.55], cel=[17.2, -10.2], cz=1.1), "1.08": dict(start=[13.0, -10.2], cel=[12.2, -10.95], cz=.7), "2.07": dict(start=[7.7, -11.5], cel=[4.2, -11.7])}


def spacer(pok):
    og = json.loads((OUT / "ogrod.json").read_text("utf8"))
    H, g = chodzenie(og)
    O = zalej(H, g, (10.67, 3.0))
    widoki(pok, O, H, g)
    H[~O] = -99
    np.where(H < -50, -32768, np.round(H * 1000)).astype("<i2").tofile(OUT / "chod.bin")
    im = np.zeros((g["ny"], g["nx"] * 2), "u1")
    im[:, :g["nx"]], im[:, g["nx"]:] = O[0] * 255, O[1] * 255
    Image.fromarray(im[::-1]).save(OUT / "chod.png")
    for p in pok:                                        # kadry dobrane ręcznie, gdy automatyczny trafia w zabudowę
        p.update(KADRY.get(p["id"], {}))
    print("osiągalne m²:", [round(float(o.sum()) * .0025, 1) for o in O])
    return g


if __name__ == "__main__":
    if "--chod" in sys.argv:                             # tylko siatka chodzenia z zapisanych siatek
        D = json.loads((OUT / "dom.json").read_text("utf8"))
        V, F = np.fromfile(OUT / "dom.v.bin", "<f4").reshape(-1, 3), np.fromfile(OUT / "dom.f.bin", "<u4").reshape(-1, 3)
        Z.el = D["el"]
        Z.V = [V[e["v"][0]:sum(e["v"])] for e in Z.el]
        Z.F = [F[e["f"][0]:sum(e["f"])] for e in Z.el]
        D["chod"] = spacer(D["pokoje"])
        (OUT / "dom.json").write_text(json.dumps(D, ensure_ascii=False), "utf8")
        sys.exit()
    R, sp = bryly()
    woda(ogrzewanie())
    wentylacja()
    P = punkty()
    kable(P)
    pok = pomieszczenia(sp)
    Z.zapisz(rury=I, punkty=P, pokoje=pok, chod=spacer(pok))
    print(len(I), "tras,", len(P), "punktów,", len(pok), "pomieszczeń")
