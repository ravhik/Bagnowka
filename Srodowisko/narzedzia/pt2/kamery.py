# -*- coding: utf-8 -*-
"""Kamery zewnętrzne i czujka PIR09 (P-300, P-301): pole widzenia w rzucie i miejsce przejścia przez ścianę.
Położenia: punkty_parter_baza.json. Kierunek i kąt: 1.14/pokoj.yaml → technika.kamery.pola (azymut 0 = wschód, 90 = północ).
Rzut pokazuje tylko, czy budynek nie zasłania celu; rośliny, okapy i jakość obrazu sprawdza się próbą na miejscu."""
import json
import math
import sys
from pathlib import Path

import yaml
from shapely.geometry import LineString, Point

S = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(S / "narzedzia" / "ogrod"))
import teren_dom as TD  # noqa: E402

Z_MAX = 2650          # wieniec W1 leży na +2,75…+3,00 (budynek.yaml), przewiert musi zostać pod nim
CELE = {  # miejsce: (punkt [mm], największa odległość [m]); wszystkie muszą być w polu przynajmniej jednej kamery
    "brama garażowa": ((3230, 900), 12), "brama wjazdowa": ((3600, 6700), 12), "drzwi wejściowe": ((10270, -4000), 5),
    "podest": ((10675, -2700), 6), "furtka od strony domu": ((10055, 6500), 13), "taras, drzwi kuchni O7": ((3840, -13900), 8),
    "taras, jadalnia O6": ((7320, -13900), 8), "stół pod pergolą": ((4100, -15600), 8), "salon O5": ((11480, -18200), 9),
    "sypialnia O4": ((15210, -18200), 9), "okno 1.05": ((18400, -8750), 9), "okno 1.06": ((18400, -12240), 9),
    "drewutnia": ((-4150, -1500), 10), "chodnik zachodni": ((-900, -6000), 10)}


def dane():
    p = json.loads((S / "dane" / "punkty_parter_baza.json").read_text("utf8"))["punkty"]
    f = next((S.parent / "02_Kondygnacje").glob("*/1.14_*/pokoj.yaml"))

    def szukaj(d):
        if isinstance(d, dict):
            if "kamery" in d:
                return d["kamery"]
            return next((w for w in map(szukaj, d.values()) if w), None)
    return p, szukaj(yaml.safe_load(f.read_text("utf8")))


def widzi(xy, pole, cel, bld):
    c, zasieg = cel
    az = math.degrees(math.atan2(c[1] - xy[1], c[0] - xy[0]))
    odch = abs((az - pole["os"] + 180) % 360 - 180)
    return (odch <= pole["kat"] / 2 and math.dist(xy, c) / 1000 <= zasieg
            and LineString([xy, c]).intersection(bld.buffer(-5)).length < 1)


def kontrola(p=None, k=None, bld=None):
    p0, k0 = dane()
    p, k = p or p0, k or k0
    bld = bld or __import__("e6").BLD
    _, rd, tz, _ = TD._sciany_parteru()
    err, pok = [], {}
    for n in [*k["pola"], "PIR09", "AP04"]:
        xy, z = tuple(p[n][2:4]), p[n][4]
        if bld.exterior.distance(Point(xy)) > 1:
            err.append(f"{n} nie leży na licu ściany")
        if z > Z_MAX:
            err.append(f"{n} przewiert przez wieniec")
        mur, trz = TD._przepust(xy, bld, rd, tz)
        if len(mur) != 1 or trz:
            err.append(f"{n} przewiert poza polem jednej ściany: {sorted(mur)} {trz}")
    for nazwa, cel in CELE.items():
        pok[nazwa] = [n for n, pole in k["pola"].items() if widzi(tuple(p[n][2:4]), pole, cel, bld)]
        if not pok[nazwa]:
            err.append(f"{nazwa} poza polem kamer")
    return err, pok


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    e, w = kontrola()
    for n, v in w.items():
        print(f"{n:26s} {', '.join(v)}")
    print("BŁĘDY:" if e else "OK", *e, sep="\n  " if e else " ")
    sys.exit(bool(e))
