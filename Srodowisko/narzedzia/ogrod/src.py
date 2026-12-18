# -*- coding: utf-8 -*-
"""Źródła danych koncepcji ogrodu E6 (tylko odczyt): podkłady K01/K02 (kopie W01/W02), PB (etykiety z PDF),
PW IS wyd. 0 (ozc.json, inst.json, plant.py, went_plans.py, site.py), PW elektryki rev2 (spec_rev2.json).
Żaden plik źródłowy nie jest zapisywany — rule 1 zlecenia.
Po restrukturyzacji (2026-12-18) dokumenty wejściowe leżą w 00_Wejscie/, a wyniki generatora w buforze
Srodowisko/_build/ogrod/ (out/ — DXF, JSON, obrazy robocze; CSV/, PDF/, DWG/, Podglad/ — wyniki do publikacji przez scal_dom.py)."""
import json
import math
from pathlib import Path

import ezdxf
from shapely.geometry import Polygon, Point, box

ROOT = Path(r"C:\Projects\Bagnowka")
GEN = Path(__file__).parent                     # kod generatora (Srodowisko/narzedzia/ogrod)
DATA = GEN / "dane"                              # dane pomocnicze generatora (kosztorys rev. G do porównań)
OUTP = ROOT / "Srodowisko" / "_build" / "ogrod"  # bufor wyników (ignorowany przez Git): CSV/, PDF/, DWG/, Podglad/, E6_ogrod.pdf
OUT = OUTP / "out"                               # robocze: DXF, wino.json, viz/, doc_img/, E6_opis.html/pdf
for _d in (OUT, OUTP / "CSV", OUTP / "PDF", OUTP / "DWG", OUTP / "Podglad"):
    _d.mkdir(parents=True, exist_ok=True)
WEJ = ROOT / "00_Wejscie"
SAN = WEJ / "Projekt sanitarny" / "_generator"
REV2 = WEJ / "Projekt wykonawczy rev2" / "_generator"
PB_PDF = WEJ / "PB_BAGNOWKA_26_08_2026.pdf"
PODKLAD = {0: SAN / "podklady" / "K01.dxf", 1: SAN / "podklady" / "K02.dxf"}

# ---------------------------------------------------------------- konstrukcja (PW konstrukcji K-1…K-3, kopia z PW IS base.py)
AXES_X = {"1": 0.0, "2": 2500.0, "3": 7740.0, "4": 9140.0, "5": 13780.0, "6": 17760.0}
AXES_Y = {"A": 0.0, "B": -3650.0, "C": -4780.0, "D": -6880.0, "E": -8440.0, "F": -9560.0, "G": -13320.0, "H": -17440.0}
BEAMS = [  # (opis, x1, y1, x2, y2, typ) — typ "góra": ponad płytę (w warstwach posadzki piętra), "dół": poniżej spodu płyty
    ("Poz-0.1 24×40, wierzch +3,20 (ponad płytę)", 9140.0, -13440.0, 13780.0, -13200.0, "góra"),
    ("Poz-0.3 24×30, wierzch +3,10 (ponad płytę)", 2380.0, -8440.0, 2620.0, -3650.0, "góra"),
    ("Poz-0.4 24×60, spód +2,40", 0.0, -3770.0, 13780.0, -3530.0, "dół"),
    ("Poz-0.5 24×40, spód +2,60", 2500.0, -8560.0, 7740.0, -8320.0, "dół"),
    ("Poz-0.2 18×25, spód +2,75", 13640.0, -9900.0, 13820.0, -8560.0, "dół"),
]
STAIR = dict(x1=5722.0, x2=9882.0, y1=-9578.0, y2=-8578.0, risers=17, rise=190.0, tread=260.0, bottom="E")  # bieg prosty, wejście od wsch.

# ---------------------------------------------------------------- PW IS wyd. 0 (wartości przepisane z plant.py / went_plans.py / site.py)
IS_EQUIP = {
    "PC": ((2960.0, -7620.0, 3580.0, -7020.0), "Pompa ciepła 12 kW (1.14)"),
    "ZAS": ((2875.0, -8795.0, 3575.0, -8095.0), "Zasobnik CWU 400 l Ø700 (1.14)"),
    "BUF": ((3130.0, -8075.0, 3580.0, -7625.0), "Bufor 100 l (1.14)"),
    "ZM": ((1730.0, -7530.0, 2060.0, -7030.0), "Zmiękczacz (1.14)"),
    "SOL": ((1380.0, -9420.0, 1980.0, -9220.0), "Kolektor sond SOL (1.14)"),
    "WODA": ((2330.0, -9400.0, 2480.0, -8840.0), "Zestaw wodomierzowy (1.14)"),
    "CO01": ((2125.0, -7130.0, 2675.0, -7020.0), "Rozdzielacz CO01 (1.14)"),
    "CO02": ((13530.0, -7280.0, 13640.0, -6220.0), "Rozdzielacz CO02 (1.03, ściana wsch.)"),
    "CO03": ((9150.0, -12650.0, 9260.0, -11550.0), "Rozdzielacz CO03 piętra (ściana 2.06/2.07)"),
    "AHU": ((2820.0, -11400.0, 3390.0, -10960.0), "Centrala wentylacyjna AHU (2.07)"),
}
IS_EQUIP_FLOOR = {"AHU": 1, "CO03": 1}
PION_S1 = (5450.0, -8730.0)
PION_KS1 = (11900.0, -5000.0)
OKAP = dict(hood=(2900.0, -12650.0), riser=(2920.0, -12850.0), roof=(3030.0, -9030.0), komp=(2600.0, -12200.0))
SITE = dict(
    PLOT=[(-5510.0, 7372.0), (22463.0, 7373.0), (22635.0, -32456.0), (-5389.0, -32420.0)],
    SONDY={"SG1": (1800.0, -27200.0), "SG2": (10000.0, -28300.0), "SG3": (17800.0, -27200.0)},
    COLL=(1700.0, -21500.0), SOL_IN=(1700.0, -9880.0),
    RAIN_TANK=dict(c=(-2900.0, -19300.0), d=2200.0), CRATES=(-4600.0, -23600.0, -1200.0, -22400.0),
    NAW=(857.0, -19919.0), JAC=(9000.0, -24000.0), TANK=dict(c=(18800.0, 3600.0), w=3200.0, h=2800.0),
    SO=(2200.0, -10800.0), WATER_X=-3500.0,
)


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


# ---------------------------------------------------------------- budynek z modelu domu (rev. I, 2026-12-18)
# Decyzja inwestora 2026-12-18: ostateczne wymiary budynku wg projektu konstrukcyjnego (PW K — podstawa dla wykonawcy).
# Model domu (01_Baza_Domu/budynek.yaml + Srodowisko/dane/architektura.yaml) ma rdzenie, trzpienie i ocieplenie parteru odczytane z PW K K-2
# (zgodność z wektorami PDF sprawdza KT-11 w teren_dom.py). Ogród bierze obrys stąd — nie z PB A01 jak do rev. H.
F_BUDYNEK = ROOT / "01_Baza_Domu" / "budynek.yaml"
F_ARCH = ROOT / "Srodowisko" / "dane" / "architektura.yaml"


def _yaml(p):
    import yaml
    return yaml.safe_load(Path(p).read_text(encoding="utf-8"))


def sciany_parteru():
    """Ściany zewnętrzne i wewnętrzne parteru z modelu domu: [(id, klasa, 'rdzen' | 'ociep', box)], trzpienie dołączone jako rdzeń."""
    B, A = _yaml(F_BUDYNEK), _yaml(F_ARCH)
    out = []
    for zr in (B["sciany"], A["sciany"]):
        for k, s in zr.items():
            if s.get("kond", 0) != 0:
                continue
            for w in ("rdzen", "ociep"):
                for r in s.get(w) or []:
                    out.append((k, s.get("klasa", ""), w, box(*r)))
    for k, r in B["trzpienie"]["parter"].items():
        for q in (r if isinstance(r[0], list) else [r]):
            out.append((k, "trzpien", "rdzen", box(*q)))
    return out


def obrys_domu():
    """Lico wykończone elewacji parteru = rdzeń + ocieplenie wg PW K (model domu) + warstwa wykończeniowa (PB SZ1/SZ2: 2 cm,
    architektura.yaml `warstwy.tynk_zewn`). Otwory zewnętrzne zamknięte do lica mniej wysuniętej z sąsiednich ścian (ościeże).
    Zwraca (Polygon, otwory [(id, kierunek, prostokąt w murze)], grubość warstwy wykończeniowej)."""
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    B, A = _yaml(F_BUDYNEK), _yaml(F_ARCH)
    tz = A["warstwy"]["tynk_zewn"]
    g = [q for _, _, _, q in sciany_parteru()]
    ot = [(k, o["strona"], o["rect"]) for k, o in B["otwory"].items() if o["kond"] == 0 and o["strona"] in ("N", "S", "E", "W")]
    ot += [(k, o["strona"], o["rect"]) for k, o in A["otwory"].items() if o.get("strona") in ("N", "S", "E", "W") and o["typ"] in ("okno", "drzwi_tarasowe", "przeszklenie", "drzwi_wej", "brama")]
    U = unary_union(g + [box(*r) for _, _, r in ot]).buffer(1, join_style=2).buffer(-1, join_style=2)
    P = Polygon((max(U.geoms, key=lambda p: p.area) if hasattr(U, "geoms") else U).exterior)
    zamk = []
    for k, s, (x0, y0, x1, y1) in ot:
        d = 1 if s in ("N", "E") else -1

        def gl(px, py, dx, dy):                       # głębokość lica od płaszczyzny muru w otworze (próbka 5 mm w murze)
            return LineString([(px, py), (px + dx * 800, py + dy * 800)]).intersection(P).length - 5
        if s in ("N", "S"):
            yc = y1 if s == "N" else y0
            e = min(gl(x0 - 30, yc - d * 5, 0, d), gl(x1 + 30, yc - d * 5, 0, d))
            zamk.append(box(x0, min(yc, yc + d * e), x1, max(yc, yc + d * e)))
        else:
            xc = x1 if s == "E" else x0
            e = min(gl(xc - d * 5, y0 - 30, d, 0), gl(xc - d * 5, y1 + 30, d, 0))
            zamk.append(box(min(xc, xc + d * e), y0, max(xc, xc + d * e), y1))
    P = unary_union([P] + zamk).buffer(1, join_style=2).buffer(-1, join_style=2)
    P = Polygon(P.buffer(tz, join_style=2).exterior).simplify(0.5)
    return P, ot, tz


OZC = load_json(SAN / "ozc.json")
INST = load_json(SAN / "inst.json")
SPEC = load_json(REV2 / "spec_rev2.json")


def room_polys(floor):
    return {k: Polygon(v["poly"]).buffer(0) for k, v in OZC.items() if v["floor"] == floor}


def pb_labels():
    return load_json(DATA / "pb_labels.json")


def rev2_points(layer_prefix=None, floor=None):
    out = []
    for p in SPEC["points"]:
        if layer_prefix and not p["layer"].startswith(layer_prefix):
            continue
        r = p["room"]
        fl = 1 if r.startswith("2.") else (0 if r.startswith("1.") else None)
        if floor is not None and fl != floor:
            continue
        out.append(p)
    return out
