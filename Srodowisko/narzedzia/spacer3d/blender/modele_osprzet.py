# -*- coding: utf-8 -*-
"""Osprzęt i oprawy w miejsce znaczników 4 cm z IFC: ramki Simon 55 (gniazda poziomo), klawisze, tuby natynkowe, oprawy wpuszczane, czujki.
Położenie i opis: punkt z IFC. Powierzchnia i kierunek: najbliższa ściana, mebel albo sufit (promienie w siatce domu). Kształty czujek i opraw są uproszczone: ZAŁOŻENIE tam, gdzie projekt nie podaje modelu.
Punkty ukryte (taśmy LED, czujniki podłogowe, kontaktrony, puszki, zasilacze) dostają pole x = 1: aplikacja pokazuje je tylko w X-Ray."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from modele_elewacja import *  # noqa: E402,F403
from modele_elewacja import J, DV, DF, scalone  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

ZNAK = [i for i, e in enumerate(J["el"]) if e["w"] == "osprzet" and e["m"] == "#d5cec4" and np.ptp(DV[e["v"][0]:sum(e["v"])], 0).max() < .05]


def drzewo():
    V, F, n = [], [], 0
    for e in J["el"]:
        if e["w"] in ("sciany", "stropy", "wyposazenie", "konstrukcja", "podlogi", "dach") and e["m"] != "szklo" and not e["n"].startswith("P1-WARSTWY"):
            V.append(DV[e["v"][0]:sum(e["v"])])
            F.append(DF[e["f"][0]:sum(e["f"])] + n)
            n += e["v"][1]
    return BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist())


def lico(T, c):
    """(punkt na licu, normalna do pokoju) dla punktu na ścianie albo None."""
    naj = None
    for n in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0))):
        for o in (.05, .12):
            h = T.ray_cast(c + n * o, -n, .26)
            if h[0] is None or abs(h[1].dot(n)) < .8:
                continue
            w = T.ray_cast(c + n * o, n, 6)[3] or 6
            if w < .25:
                continue
            d = (h[0] - c).length - min(w, 3) * .004
            if naj is None or d < naj[0]:
                naj = (d, h[0], n)
    return naj and naj[1:]


class Ramka:
    """Układ na ścianie: u w prawo (patrząc na ścianę), v w górę, w od lica [mm]."""

    def __init__(s, p, n):
        s.p, s.n, s.u = p * 1000, n, Vector((0, 0, 1)).cross(n)

    def k(s, u, v, w):
        return tuple(s.p + s.u * u + Vector((0, 0, v)) + s.n * w)

    def pudlo(s, nz, b, m, r):
        a, c = s.k(*b[:3]), s.k(*b[3:])
        return pudlo(nz, (*a, *c), m, r=r)

    def krazek(s, nz, u, v, r, w0, w1, m):
        return rura(nz, [s.k(u, v, w0), s.k(u, v, w1)], r, m, seg=24)


def typ(i, n):
    t = n.lower()
    if re.match(r"(S3|S4|S5|SM\d|Ł3|Ł6-LED|K2|WC2|Śl2|Ga[12]|GrW|G5|G6|TP|KT|W\d|W1|N\d|PS|ZRZUT|LS|C\d|HV|K-OK|BR|SAT|UP-|ISP|WM|TS\d+|TH0[23]|TH-R|PR\d+|TK\d+|KD-T|AC-T|PC-AUT|AU-AC|HD|KG|ZA|KD02|AGR|SY|RH05|AU04|G1\b)", i) and "tuba" not in t:
        return "ukryty"
    if i.startswith("CAM") or i == "PIR09" or i.startswith(("KD01", "MAN")):
        return "zostaje"
    if "tuba natynkowa" in t:
        return "tuba"
    if "wpuszczan" in t or "podtynkowa dark" in t:
        return "oczko" if i[0] in "KŁW" else "ukryty"
    if "oprawa liniowa" in t or i.startswith(("Pr1", "PG")):
        return "liniowa"
    if "kinkiet" in t:
        return "kinkiet"
    if i.startswith("AU"):
        return "glosnik"
    if i.startswith("AP"):
        return "ap"
    if i.startswith(("MW", "CZ", "PIR", "DET")):
        return "czujka"
    if i.startswith("GN"):
        return "gniazdo"
    if i.startswith("LAN"):
        return "lan"
    if i.startswith(("KN-P", "LN")):
        return "nocna"
    if i.startswith(("KL", "Ł-T")):
        return "klawisz"
    if i.startswith(("PR", "TS", "TH")):
        return "zaslepka"
    return "ukryty"


def osprzet(M):
    """Gniazda, klawisze, oprawy i czujki w całym parterze"""
    T, zle, licz = drzewo(), [], {}
    PKT = {(p["id"], p["p"]): p for p in J["punkty"]}
    rejestr = {"zast": [], "xray": [], "lampy": []}
    for ix in ZNAK:
        e = J["el"][ix]
        i, n = e["n"].split(" ")[0], e["n"]
        t = typ(i, n + " " + PKT.get((i, e["p"]), {}).get("n", ""))
        opis = PKT.get((i, e["p"]), {}).get("n", n)
        v = DV[e["v"][0]:sum(e["v"])]
        c = Vector(((v.min(0) + v.max(0)) / 2).tolist())
        licz[t] = licz.get(t, 0) + 1
        if t == "ukryty":
            rejestr["xray"].append(ix)
            continue
        if t == "zostaje":
            continue
        przed = set(bpy.context.scene.objects)
        if t in ("tuba", "oczko", "ap", "glosnik") or t in ("czujka", "liniowa") and c.z > 2.55:
            h = T.ray_cast(c - Vector((0, 0, .25)), Vector((0, 0, 1)), .6)
            z = c.z * 1000 if c.z < 2.75 else h[0].z * 1000 if h[0] else 2800            # sufit GK (1.02, 1.05, 1.08) nie jest bryłą IFC: poziom z punktu
            x, y = c.x * 1000, c.y * 1000
            if t == "tuba":
                toczony("tuba", [(29, z - 121), (36, z - 121), (37, z - 119), (37, z), (0, z)], M["bialy"], (x, y), 40)
                toczony("odbłyśnik", [(29, z - 121), (24, z - 98), (0, z - 97)], M["czarny"], (x, y), 40)
                walec("źródło", (x, y), 20, z - 99, z - 96.5, M["led"], seg=24)
            elif t == "oczko":
                toczony("oczko", [(33, z + 2), (33, z - 2), (41, z - 2.5), (42, z)], M["bialy"], (x, y), 40)
                walec("źródło", (x, y), 32, z - 1, z + 1, M["led"], seg=24)
            elif t in ("ap", "glosnik"):
                R0, g = (98, 32) if t == "ap" else (90, 4)
                toczony(t, [(0, z - g), (R0 * .8, z - g), (R0 * .97, z - g * .7), (R0, z)], M["bialy"], (x, y), 56)
            elif t == "czujka":
                R0, g = (50, 45) if i.startswith("DET") else (40, 26)
                toczony("czujka", [(0, z - g), (R0 * .45, z - g), (R0 * .62, z - g * .8), (R0 * .95, z - g * .45), (R0, z)], M["bialy"], (x, y), 48)
            else:
                dl = 1200
                a = T.ray_cast(Vector((c.x, c.y, 2.5)), Vector((1, 0, 0)), 9)[3] or 9
                a += T.ray_cast(Vector((c.x, c.y, 2.5)), Vector((-1, 0, 0)), 9)[3] or 9
                d = T.ray_cast(Vector((c.x, c.y, 2.5)), Vector((0, 1, 0)), 9)[3] or 9
                d += T.ray_cast(Vector((c.x, c.y, 2.5)), Vector((0, -1, 0)), 9)[3] or 9
                q = (dl / 2, 32) if a > d else (32, dl / 2)                      # wzdłuż dłuższego wymiaru pomieszczenia
                pudlo("oprawa liniowa", (x - q[0], y - q[1], z - 58, x + q[0], y + q[1], z), M["bialy"], r=4)
                pudlo("klosz", (x - q[0] + 6, y - q[1] + 6, z - 62, x + q[0] - 6, y + q[1] - 6, z - 56), M["led"], r=2)
        else:
            L = lico(T, c)
            if not L:
                zle.append(i + "@" + e["p"])
                licz[t] -= 1
                continue
            R_ = Ramka(*L)
            if t == "kinkiet":
                R_.pudlo("kinkiet", (-110, -45, 0, 110, 45, 70), M["antr"], 4)
                R_.pudlo("źródło", (-96, -48, 12, 96, -44, 60), M["led"], 0)
            elif t == "czujka":
                R_.pudlo("czujka", (-30, -55, 0, 30, 55, 42), M["bialy"], 9)
                R_.pudlo("soczewka", (-20, -30, 40, 20, 12, 44), M["mleczne"], 2)
            else:
                o = opis.lower()
                g = re.search(r"([234])\s*×\s*(2p|rj45)", o)
                kr = int(g[1]) if g and t in ("gniazdo", "lan") else 2 if "podwójn" in o and t == "gniazdo" else 1
                kr = 1 if t == "lan" else kr
                w = 81 + 71 * (kr - 1)
                R_.pudlo("ramka", (-w / 2, -40.5, 0, w / 2, 40.5, 8), M["osprzet"], 1.6)
                for q in range(kr):
                    u = (q - (kr - 1) / 2) * 71
                    if t == "klawisz":
                        k = re.search(r"(\d)\s*(?:-?\s*klaw|duże)", o)
                        k = int(k[1]) if k else 1
                        kol, rz = (1, 1) if k == 1 else (2, max(1, -(-k // 2)))
                        for a in range(kol):
                            for b in range(rz):
                                sz, wy = 55 / kol, 55 / rz
                                R_.pudlo("klawisz", (-27.5 + a * sz + .5, -27.5 + b * wy + .5, 6, -27.5 + (a + 1) * sz - .5, -27.5 + (b + 1) * wy - .5, 11), M["osprzet"], 1.2)
                    else:
                        R_.pudlo("wkładka", (u - 27.5, -27.5, 6, u + 27.5, 27.5, 9.6), M["osprzet"], 1)
                    if t == "gniazdo":
                        R_.krazek("gniazdo", u, 0, 20, 9, 9.9, M["gn_cien"])
                        for a in (-9.5, 9.5):
                            R_.krazek("otwór", u + a, 0, 2.6, 9.5, 10.2, M["guma"])
                        R_.krazek("bolec", u, 11, 2.4, 9.5, 19, M["stal"])
                    elif t == "lan":
                        for a in (-13, 13):
                            R_.pudlo("RJ45", (u + a - 8, -8, 9, u + a + 8, 6, 10.2), M["guma"], 0)
                    elif t == "nocna":
                        R_.pudlo("źródło", (u - 22, -20, 9, u + 22, -6, 10.4), M["led"], 0)
                    elif t == "zaslepka" and not i.startswith("PR"):
                        for a in range(4):
                            R_.pudlo("szczelina", (u - 14, -8 + a * 5, 9, u + 14, -6.6 + a * 5, 9.9), M["guma"], 0)
        rejestr["zast"].append(ix)
        if t in ("tuba", "oczko", "liniowa", "kinkiet", "nocna"):
            rejestr["lampy"].append([e["p"], t, *[round(v * 1000) for v in c]])
        G = {}
        for o in set(bpy.context.scene.objects) - przed:
            utrwal(o)
            o["info"], o["w"], o["k"], o["pom"] = n, "osprzet", 0, e["p"]
            G.setdefault(o.data.materials[0].name, []).append(o)
        for m, L in G.items():
            scalone(L, f"{i} {m}")
    for e in J["el"]:                                                       # poddasze: świecące części opraw z IFC
        if e["k"] == 1 and e["w"] == "osprzet" and e["m"] == "#fff2dc":
            v = DV[e["v"][0]:sum(e["v"])]
            c = (v.min(0) + v.max(0)) / 2
            dl = round(float(v[:, 1].max() - v[:, 1].min()) / .75) if e["p"] == "2.06" else 1
            for i in range(dl):
                rejestr["lampy"].append([e["p"], "nocna" if c[2] < 4 else "tuba" if e["p"] != "2.07" else "liniowa", round(float(c[0]) * 1000), round(float(c[1] if dl == 1 else v[:, 1].min() + .37 + .75 * i) * 1000), round(float(c[2]) * 1000)])
        elif e["p"] == "1.13" and e["m"] == "#ffe2b2":
            v = DV[e["v"][0]:sum(e["v"])] * 1000
            c, d = (v.min(0) + v.max(0)) / 2, np.ptp(v, 0)
            rejestr["lampy"].append(["1.13", "tasma", *[round(float(t)) for t in (*c, *d[:2])]])
    (BUD / "osprzet.json").write_text(json.dumps(rejestr), "utf8")
    print("MODEL typy", licz, "bez ściany:", zle)


if __name__ == "__main__":
    M = nowa()
    osprzet(M)
    zapisz("osprzet", "osprzet", osprzet.__doc__, lm=False)
