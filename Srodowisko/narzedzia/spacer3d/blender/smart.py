# -*- coding: utf-8 -*-
"""Obwody światła z ../smart_home.yaml dla wypału i eksportu: który obwód zasila lampę lub świecącą bryłę."""
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:                                       # Blender nie ma PyYAML
    sys.path.append(str(Path(__file__).resolve().parents[3] / ".venv/Lib/site-packages"))
    import yaml
D = yaml.safe_load((Path(__file__).resolve().parents[1] / "smart_home.yaml").read_text("utf8"))
OB = D["obwody"]
PKT = {p: k for k, o in OB.items() for p in o["p"]}
# lampy wpisane w strefy.py, w kolejności listy
RECZNE = {"salon": "S1 S1 S2 S2 S3 S4".split(), "dzienna": "Ku1 Ku1 Ku1 Ku1 Ku4 Ku4 J4 J4 J4 J4 Ku2 Ku3 Ku6 Ku6 J3 J1 J1".split() + ["J2"] * 15,
          "sypialnia": "SM1 SM1 SM1 SM1 Ga Ga SM4 SM8 SM7 SM7 SM2 SM3 SM2 SM3 Ga Ga Ga Ga Ga Ga SM5 SM5".split(), "gabinet": ["G1"]}


def kanaly(pak):
    return [k for k, o in OB.items() if o["pak"] == pak]


def bryla(pak, nazwa, c):
    """Obwód świecącej bryły: pakiet, nazwa obiektu, środek [m]."""
    for k, o in OB.items():
        if o["pak"] == pak:
            for pocz, war in o.get("led", ()):
                if nazwa.startswith(pocz) and (not war or eval(war, {}, dict(x=c[0], y=c[1], z=c[2]))):
                    return k
    m = re.match(r"\S+", nazwa)
    return PKT.get(m[0]) if m and pak == "zewn" else None


def rozdziel(bpy, L):
    """Świecące bryły: rozdzielone na osobne części, tam gdzie obiekt łączy kilka obwodów; każda dostaje pole ob."""
    from mathutils import Vector
    for o in list(L):
        pak = o.get("pak")
        if o.type != "MESH" or not pak or not o.data.materials or not o.data.materials[0].name.startswith("Dyfuzor LED"):
            continue
        W = [o]
        if any(war for k, q in OB.items() if q["pak"] == pak for pocz, war in q.get("led", ()) if o.name.startswith(pocz)):
            bpy.ops.object.select_all(action="DESELECT")
            o.data = o.data.copy() if o.data.users > 1 else o.data
            o.select_set(True)
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.mesh.separate(type="LOOSE")
            bpy.ops.object.mode_set(mode="OBJECT")
            W = list(bpy.context.selected_objects)
        nazwa = o.name
        for q in W:
            P = [q.matrix_world @ Vector(b) for b in q.bound_box]
            k = bryla(pak, nazwa, sum(P, Vector()) / 8)
            q["ob"] = k or ""
            if not o.data.materials[0].name.startswith("Dyfuzor LED klosz") or pak != "dzienna":
                q["lm"] = 0                                    # świeci sama, bez mapy światła


DODATKOWE = {"salon": ["J1", "J3", "J4"], "dzienna": ["S1", "S2", "S3"], "wejscie": ["J4"]}      # światło z sąsiedniej strefy przez otwarte przejście


def wszystkie(pak):
    return kanaly(pak) + DODATKOWE.get(pak, [])


def pola():
    """Ramki wielokrotne strefy dziennej (sterowanie_dzienna.yaml): {punkt: {nr: [u, v, szer, wys]}} w metrach od środka ramki, u w prawo, v w górę."""
    S = yaml.safe_load((Path(__file__).resolve().parents[4] / "01_Baza_Domu/instalacje/sterowanie_dzienna.yaml").read_text("utf8"))["punkty"]
    out = {}
    for n, p in S.items():
        M, pion = p["moduly"], p["uklad"] == "pionowa"
        for i, m in enumerate(M):
            r = (i - (len(M) - 1) / 2) * .071
            K = list(m.get("klawisze", ()))
            rz = max(1, len(K) // 2)
            for j, k in enumerate(K):
                w, h = .055 / (1 if len(K) == 1 else 2), .055 / rz
                out.setdefault(n, {})[k[1:]] = [round(q, 4) for q in ((0 if pion else r) - .0275 + (j // rz + .5) * w, (-r if pion else 0) + .0275 - (j % rz + .5) * h, w, h)]
        if set(out[n]) != {str(q) for q in D["klawisze"][n]}:
            raise SystemExit(f"{n}: klawisze w smart_home.yaml inne niż w sterowanie_dzienna.yaml")
    return out


def sprawdz(punkty):
    """Zgodność smart_home.yaml z projektem: odwołania klawiszy, scen i czujników, ściemnianie, komplet stacji i punktów świetlnych."""
    B, st = [], {p["id"] for p in punkty}

    def dz(a, g):
        for k in [*a.get("tog", ()), *a.get("ust", {}), *a.get("na", {})]:
            if k not in OB:
                B.append(f"{g}: nieznany obwód {k}")
        for k in [*a.get("osl", ()), *a.get("lamele", ())]:
            if k not in D["oslony"]:
                B.append(f"{g}: nieznana osłona {k}")
        if a.get("scena") and a["scena"] not in D["sceny"]:
            B.append(f"{g}: nieznana scena {a['scena']}")
    for kl, q in D["klawisze"].items():
        for nr, a in q.items():
            for t in ("k", "d", "dd"):
                dz(a.get(t, {}), f"{kl}.{nr}")
            B += [f"{kl}.{nr}: obwód {k} nie jest ściemniany" for k in a.get("dim", ()) if not OB.get(k, {}).get("sc")]
    for n, a in D["sceny"].items():
        dz(a, f"scena {n}")
    for n, c in D["czujniki"].items():
        dz({"ust": {**c.get("dzien", {}), **c.get("noc", {})}}, f"czujnik {n}")
    B += [f"brak punktu {p} w projekcie" for p in [*PKT, *D["klawisze"]] if p not in st]
    B += [f"stacja {p} z projektu bez opisu w smart_home.yaml" for p in st if re.match(r"KL[-\d]", p) and p not in D["klawisze"]]
    if B:
        raise SystemExit("smart_home.yaml:\n  " + "\n  ".join(B))
