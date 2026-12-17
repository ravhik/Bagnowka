# -*- coding: utf-8 -*-
"""Warianty układu kuchni do porównania: W0 — stan E5 / pilotaż P0 (kopia danych w _archiwum), A — rekomendowany (dane nadrzędne), B — płyta przesunięta 30 cm na południe."""
import math

from . import sciezki as S
from .model import Model

P0 = S.PROJEKT / "_archiwum" / "Pilotaz_P0_2026-12-13_dane_i_generatory" / "dane"


def _b(m):
    q = {x["id"]: x for x in m.zb["ciagi"]["KA"]["moduly"]}
    q["KA-1"].update(szer=300, uklad="D", opis="Szafka 30 — wysuwany kosz na oleje i butelki")
    q["KA-2"].update(x=300)
    q["KA-3"].update(x=900, szer=900, opis="Szafka 90 robocza między płytą a zlewem — 3 szuflady")
    for w in m.wy:
        if w["id"] in ("K-PLYTA", "K-OKAP"):
            w["xy"] = [w["xy"][0], -12570]
    for p in m.inst["punkty"]:
        if p["id"] in ("W4", "GN22"):
            p["xy"] = [p["xy"][0], -12570]
        if p["id"] == "GN23":
            p["xy"] = [p["xy"][0], -12000]


def wszystkie():
    return {"W0": Model(P0), "A": Model(), "B": Model(nadpisz=_b)}


OPIS = {"W0": "W0 — stan E5 / P0", "A": "A — rekomendowany", "B": "B — płyta 30 cm na południe"}


def stanowisko(m, i):
    """Miejsce, w którym się stoi przy urządzeniu: 0,8 m przed środkiem obrysu [mm] — wspólne dla K-01, K-03, K-13 i kontroli układu."""
    e = m.el(i)
    a = math.radians(e.rot)
    x0, y0, x1, y1 = e.ob.obrys("z").bounds
    return (x0 + x1) / 2 + 800 * math.sin(a), (y0 + y1) / 2 - 800 * math.cos(a)


def miary(m):
    """Wartości porównawcze w cm / m / szt. — liczone z brył."""
    b = lambda i: m.el(i).ob.obrys("z").bounds
    zl, pl, pw, ka = b("K-ZLEW"), b("K-PLYTA"), b("B-KC"), b("B-KA")
    c = m.ciagi
    szu = [o for k in ("KA", "KB", "KC") for o in c[k].okucia if o["okucie"].startswith("LEGRABOX")]
    q = {x["id"]: x for k in ("KA", "KB", "KC") for x in m.zb["ciagi"][k]["moduly"]}
    ob = sum((q[o["modul"]]["szer"] - 48) / 10 * 49 for o in szu) / 1e4
    t = [math.dist(stanowisko(m, x), stanowisko(m, y)) / 1000 for x, y in (("K-LOD", "K-ZLEW"), ("K-ZLEW", "K-PLYTA"), ("K-PLYTA", "K-LOD"))]
    ek = b("K-EKSPRES")
    o7 = m.ar["otwory"]["O7"]
    wolny = max(0., -9455 - zl[3]) if "KK" in c else max(0., -9010 - zl[3])
    return {"blat_zp": (zl[1] - pl[3]) / 10, "blat_pld": (pl[1] + 13185) / 10, "plyta_okno": (-11820 - pl[3]) / 10, "blat_pln": wolny / 10, "przejscie": (pw[0] - ka[2]) / 10,
            "trojkat": sum(t), "szuflady": len(szu), "dno": ob, "o7": o7.get("zawias", "W"), "ekspres": ek}
