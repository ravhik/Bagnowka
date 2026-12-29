# -*- coding: utf-8 -*-
"""Elewacja E2, jednostki zewnętrzne i przewody klimatyzacji w modelu IFC. Źródła: budynek.yaml: elewacja_lamele (P-319, P-320), klimatyzacja.yaml (P-322)."""
import json
import subprocess
import sys
from pathlib import Path

import yaml
from shapely.geometry import Polygon, box

sys.path.append(str(Path(__file__).resolve().parents[1] / "spacer3d/blender"))
from dane_sceny import pola  # noqa: E402  podział lameli wspólny ze spacerem 3D
from bagnowka.ksztalt import pudlo, rura, wyciag  # noqa: E402

BAZA = Path(__file__).resolve().parents[3] / "01_Baza_Domu"
OPIS = {"wejscie_zach": "przy wejściu, zachód", "wejscie_wsch": "przy wejściu, wschód", "kuchnia": "między drzwiami kuchni i jadalnią", "salon": "między oknami salonu i sypialni", "sypialnia": "przy sypialni",
        "wsch_pln": "ściana wschodnia, północ", "wsch_pld": "ściana wschodnia, południe", "szczyt": "szczyt południowy"}


def otwory():
    """Wszystkie otwory parteru: budynek.yaml i strefa dzienna O1, O5–O7, O11 z architektura.yaml."""
    A = yaml.safe_load((BAZA.parent / "Srodowisko/dane/architektura.yaml").read_text("utf8"))["otwory"]
    B = yaml.safe_load((BAZA / "budynek.yaml").read_text("utf8"))["otwory"]
    return {**{k: {"kond": 0, **o} for k, o in A.items()}, **B}


def gora_szczytu(x):
    """Górna krawędź pola lameli w szczycie: jak trapez okna O9 (skos połaci 30°)."""
    return min(6123 - .577 * abs(x - 13420), 6050)


def tynk(EL, otw):
    """Pogrubienie ocieplenia do 25 cm poza polami lameli i otworami: {id: części}."""
    g, out = EL["tynk_grubszy"], {}
    for k, os_x, a, b, baza, lico in (("E", False, -11839, -5669, 18100, g["E"]), ("S", True, 12860, 16160, -17780, g["S"]), ("K", True, 4340, 8820, -13660, g["K"])):
        dz = [tuple(p["zakres"]) for n, p in EL["pola"].items() if n != "szczyt" and (p["os"] == "x") == os_x and p["baza"] == baza]
        i = 0 if os_x else 1
        for o in otw.values():
            r = o["rect"]
            if o["kond"] == 0 and o["strona"] == {"E": "E", "S": "S", "K": "S"}[k] and abs(r[2 if k == "E" else 1] - baza) == 220:
                dz.append((r[i], r[i + 2]))
        cz, cur = [], a
        def dodaj(u0, u1, z0, z1):
            cz.append(pudlo(u0, u1, baza, lico, z0, z1, "TYNK_ZEWN") if os_x else pudlo(baza, lico, u0, u1, z0, z1, "TYNK_ZEWN"))
        for u0, u1 in sorted(dz):
            if u0 - cur > 1:
                dodaj(cur, min(u0, b), -470, 2300)
            cur = max(cur, u1)
        if b - cur > 1:
            dodaj(cur, b, -470, 2300)
        dodaj(a, b, 2300, 3530)
        out[k] = cz
    p = EL["pola"]["szczyt"]
    a, b = p["zakres"]
    dach = lambda x: 6880 - 155 - .577 * abs(x - 13420)
    pole = Polygon([(a, p["z"][0]), (b, p["z"][0]), (b, gora_szczytu(b)), (13547, gora_szczytu(13547)), (13293, gora_szczytu(13293)), (a, gora_szczytu(a))])
    szczyt = Polygon([(a, 3530), (17950, 3530), (17950, dach(17950)), (13420, dach(13420)), (a, dach(a))]).difference(pole.buffer(.5, join_style=2))
    out["SZCZYT"] = [wyciag(q, g["szczyt"], p["baza"], "TYNK_ZEWN", plaszcz="xz") for q in getattr(szczyt, "geoms", [szczyt]) if q.area > 1e3]
    return out


def osie_klimatyzacji():
    """Osie z klima_osie.py w osobnym procesie, żeby import modułu poddasza nie zmieniał budowanego modelu."""
    q = subprocess.run([sys.executable, "-X", "utf8", str(Path(__file__).with_name("klima_osie.py"))], capture_output=True, text=True, encoding="utf8", check=True)
    return json.loads(q.stdout.split("OSIE")[1])


def dodaj(f, mat_lamel="WOODEC"):
    """Dopisuje elementy do modelu IfcBudynek; zwraca listę klimatyzatorów do systemu."""
    B = yaml.safe_load((BAZA / "budynek.yaml").read_text("utf8"))
    EL = B["elewacja_lamele"]
    KL = yaml.safe_load((BAZA / "instalacje/klimatyzacja.yaml").read_text("utf8"))
    for k, cz in tynk(EL, otwory()).items():
        f.element("IfcCovering", "CLADDING", f"ELEW-25-{k}", "Ocieplenie 25 cm z białym tynkiem poza polami lameli", f.rep(cz), dane=dict(Zrodlo="P-319", Rewizja="PT03"), kontener=f.kon["1" if k == "SZCZYT" else "0"])
    for n, p in EL["pola"].items():
        L = pola({**EL, "pola": {n: p}})[0]
        if n == "szczyt":
            L = [[x0, y0, z0, x1, y1, min(z1, gora_szczytu(x0), gora_szczytu(x1))] for x0, y0, z0, x1, y1, z1 in L]
        cz = [pudlo(q[0], q[3], q[1], q[4], q[2], q[5], mat_lamel) for q in L]
        f.element("IfcCovering", "CLADDING", f"LAM-{n}", f"Lamele drewniane E2, {OPIS[n]}, z ościeżami", f.rep(cz),
                  dane=dict(Zrodlo="P-319, P-320", Lamele=len(L), Przekroj="50 × 40, ościeża 50 × 20 (założenie)", Rewizja="PT03"), kontener=f.kon["1" if n == "szczyt" else "0"])
    P = KL["posadowienie"]["plyta"]
    x0, y0, x1, y1 = P["box"]
    f.element("IfcSlab", "BASESLAB", "AC-PLYTA", f"Płyta pod jednostki zewnętrzne, {P['beton']}", f.rep([pudlo(x0, x1, y0, y1, *P["z"], "ZELBET")]), dane=dict(Zrodlo="P-322, IS-K3", Rewizja="PT03"), kontener=f.site)
    AC = []
    for k, j in KL["jednostki_zewn"].items():
        x0, y0, x1, y1 = j["box"]
        AC.append(f.element("IfcUnitaryEquipment", "SPLITSYSTEM", k, f"Jednostka zewnętrzna klimatyzacji dla {j['dla']}", f.rep([pudlo(x0, x1, y0, y1, *j["z"], "BIEL")]),
                            dane=dict(Zrodlo="P-322, klimatyzacja.yaml", Producent="Mitsubishi Electric", Model=j["model"], Obwod=j["obwod"], Kabel=j["kabel"], Masa_kg=float(j["masa_kg"]), Rewizja="PT03"), kontener=f.site))
    for w in osie_klimatyzacji():
        kabel = w["rodzaj"] in ("sygnal", "zasilanie")
        dl = sum(sum((a - b) ** 2 for a, b in zip(p, q)) ** .5 for p, q in zip(w["pkt"], w["pkt"][1:])) / 1000
        AC.append(f.element("IfcCableSegment" if kabel else "IfcPipeSegment", "CABLESEGMENT" if kabel else "FLEXIBLESEGMENT" if w["rodzaj"] != "skropliny" else "RIGIDSEGMENT", w["id"], f"{w['dla']}: {w['opis']}",
                            f.rep([rura(w["pkt"], w["d"] / 2, "MIEDZ" if w["rodzaj"] in ("gaz", "ciecz") else "GRAFIT" if kabel else "SZARY", n=10, nazwa=w["id"])]),
                            dane=dict(Zrodlo="P-323, klimatyzacja.yaml, IS-K1…K6", Srednica_zewn_mm=float(w["d"]), Dlugosc_osi_m=round(dl, 2), Uwaga="bez zwoju antywibracyjnego przy zaworach, zwój na IS-K5" if w["rodzaj"] in ("gaz", "ciecz") else "", Rewizja="PT03"),
                            kontener=f.kon["1"]))
    return AC
