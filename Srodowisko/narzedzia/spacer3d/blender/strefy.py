# -*- coding: utf-8 -*-
"""Strefy z własną mapą światła: jeden wpis = jeden pokój lub ciąg pokoi. Czytają to scena.py, piecz.py, eksport_glb.py, lm_koduj.py i zbuduj_modele.sh.
px: bok mapy; pr: próbki; z: tryb w shaderze (1 pokój zamknięty, 2 strefa dzienna z wygaszaniem ku holowi); reg: prostokąty wnętrza [m] do wyboru lic tynku i sufitu;
x, y: płaszczyzny cięcia; pom: pomieszczenie; podl: początek nazwy posadzki → materiał; lampy: (typ, położenie mm, W, parametry)."""
import math

GORA = (math.pi, 0, 0)


def SP(x, y, w, kat, z=2672, r=.03, mk=.85):
    return "SPOT", (x, y, z), w, dict(spot_size=kat, spot_blend=mk, shadow_soft_size=r)


def PAS(x, y, z, w, sx, sy, **k):
    return "AREA", (x, y, z), w, dict(shape="RECTANGLE", size=sx, size_y=sy, **k)


STREFY = {
    "salon": dict(px=2048, pr=256, z=1, pom="1.09", lampy=[
        SP(11120, -15000, 50, 2.0, 2650, .04), SP(12490, -12900, 40, 1.8, 2650, .04),
        SP(11120, -13650, 50, 2.0, 2650, .04), SP(11120, -16350, 50, 2.0, 2650, .04),
        PAS(11360, -17260, 2690, 26, 4.0, .02), PAS(13425, -15060, 2010, 12, .02, 2.3, obr=GORA)]),
    "dzienna": dict(px=3072, pr=160, z=2, pom=None, reg=((2.36, -13.46, 6.47, -8.88), (6.40, -13.46, 9.271, -8.56), (9.27, -13.19, 11.522, -8.56), (11.5, -12.58, 13.45, -11.78)),
        x=(2.36, 6.44, 9.2705, 11.521, 13.445), y=(-13.19, -12.58, -11.785, -8.88, -8.56), podl={}, lampy=[                        # strumienie z instalacje.yaml
        *[SP(3000, y, 45, 1.3) for y in (-10030, -10970, -11670, -12870)], *[SP(x, y, 40, 1.9) for x, y in ((4200, -10070), (5700, -10070), (7200, -10070), (8700, -10070), (10200, -10070), (11120, -12300))],
        PAS(5058, -11985, 1700, 15, .03, 1.36), PAS(5200, -11745, 876, 5, .015, 1.8), PAS(3285, -9340, 1552, 5, .88, .012), PAS(3040, -9200, 2160, 1.2, .4, .012), PAS(7280, -13070, 2655, 22, 3.3, .02),
        ("AREA", (8250, -11610, 1650), 10, dict(shape="DISK", size=.46)), ("AREA", (8250, -11610, 1842), 4.5, dict(shape="DISK", size=.40, obr=GORA)),
        *[PAS(9900 - 260 * i, -9080, 146 + 190 * i, 2.2, .012, .86) for i in range(15)]]),
    "sypialnia": dict(px=2048, pr=192, z=1, pom="1.07", reg=((13.655, -17.49, 17.64, -13.40), (13.655, -13.6, 15.48, -10.034), (15.46, -13.45, 17.64, -11.13)),
        x=(13.6549, 15.47, 17.626), y=(-17.306, -13.45, -11.12, -10.0335), podl={"POS-1.07": "panel_y", "POS-1.06": "panel_x"}, lampy=[
        *[SP(14920, y, 40, 1.9) for y in (-10850, -12240, -14400, -16400)], *[SP(x, -12230, 40, 1.9) for x in (16140, 17120)],
        PAS(15640, -17151, 2640, 24, 3.9, .02), PAS(17605, -15420, 1310, 14, .02, 3.7, obr=GORA),
        PAS(13690, -15050, 2276, 9, .012, 3.0, obr=GORA), PAS(13690, -15100, 624, 7, .012, 2.8),
        *[SP(17315, y, 14, 1.5, 1086, .02) for y in (-13907, -16893)], *[PAS(17565, y, 1215, 1.5, .05, .06, obr=GORA) for y in (-13907, -16893)],
        *[PAS(16595, y, 1390 + 350 * k, 3, 1.95, .012) for y in (-12940, -11628) for k in range(3)], PAS(14210, -11814, 71, 2.5, .02, 3.3), PAS(13937, -15320, 91, 2.5, .015, 3.5)]),
}

# Pozostałe pokoje: łupina liczona z obrysu pomieszczenia (scena.lupina_auto), lampy z opraw modele_osprzet.py i świecących taśm (auto).
# nazwa: (pomieszczenia, model z modele_pokoje.py, bok mapy, {początek nazwy posadzki: materiał})
AUTO = {
    "wejscie": (("1.01", "1.02", "1.12"), ("wejscie", "hol"), 2048, {"POS-1.01": "gres", "POS-1.02": "panel_y", "POS-1.12": "gres"}),
    "pralnia": (("1.03",), ("pralnia",), 1024, {"POS-1.03": "gres"}),
    "gabinet": (("1.04",), ("gabinet",), 2048, {"POS-1.04": "panel_x"}),
    "lazienka": (("1.05",), ("lazienka",), 1024, {"POS-1.05": "gres"}),
    "wc": (("1.08",), ("wc",), 1024, {"POS-1.08": "gres"}),
    "spizarnia": (("1.13",), ("spizarnia",), 1024, {"PODLOGA-P1": "gres"}),
    "techniczne": (("1.14",), ("techniczne",), 1024, {"POS-1.14": "gres"}),
    "garaz": (("1.15",), ("garaz",), 2048, {"POS-1.15": "pu"}),
    **{f"p{n}": ((f"2.0{n[-1]}",), (f"p{n}",), 1024 if n in ("203", "207") else 2048, {"P3-WARSTWY": "gres" if n == "203" else "panel_y"}) for n in ("201", "202", "203", "204", "205", "206", "207")},
}
LAMPY = {"gabinet": [("AREA", (15770, -5569, 2678), 55, dict(shape="DISK", size=.56))]}      # G1
for n, (pom, mod, px, podl) in AUTO.items():
    STREFY[n] = dict(px=px, pr=128, z=1, pom=pom[0], poms=pom, modele=mod, podl=podl, lampy=LAMPY.get(n, []), auto=1)
