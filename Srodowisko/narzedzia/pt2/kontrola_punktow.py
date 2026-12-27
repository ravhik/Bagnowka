# -*- coding: utf-8 -*-
"""Reguła kontrolna KP-01/KP-02 (2026-12-18): położenie punktów instalacyjnych względem ścian i otworów.

Typ błędu znaleziony przy koncepcji sypialni 1.07 (punkty_parter_baza.json):
  • KL8 (stacja klawiszy) x 15,15 — w świetle drzwi D-1.07 14,36…15,28;
  • N4 (zasilanie napędu karnisza) h 1,10 — w świetle okna O4;
  • TH02 (czujnik CO₂) 14,65 / −13,56 — punkt nie leży na żadnej ścianie ani zabudowie.

KP-01  punkt ścienny (h < 2,70) nie może leżeć w świetle otworu (rzut otworu poszerzony o tolerancję, wysokość w zakresie z otworu);
KP-02  punkt ścienny musi leżeć na licu ściany (rdzeń + tynk) albo na licu zabudowy podanej jako dodatkowa powierzchnia (tolerancja 80 mm).
KP-03  (P-260, decyzja inwestora 2026-12-27) gniazda ogólne na H 300, włączniki na H 1100; inne wysokości tylko z listy WYJATKI_H;
Punkty stropowe (h ≥ 2,70) są pomijane. Moduł czyta model domu (budynek.yaml + architektura.yaml), niczego nie zapisuje.
Wywołanie z innego skryptu: sprawdz(punkty, dodatkowe=[shapely…]) → lista ustaleń; test: Srodowisko/testy/test_kontrola_punktow.py.
"""
import sys
from pathlib import Path

import yaml
from shapely.geometry import Point, box
from shapely.ops import unary_union

TU = Path(__file__).resolve().parent
sys.path.insert(0, str(TU.parent / 'ogrod'))
import src as OG  # noqa: E402

TYNK = 15
TOL_OTW = 30          # punkt bliżej niż 30 mm od krawędzi otworu też jest „w otworze” (ramka osprzętu 81 mm)
TOL_LICO = 80         # punkt ścienny dalej niż 80 mm od lica — nie leży na ścianie
H_STROP = 2700

H_GNIAZDO, H_WLACZNIK = 300, 1100
WYJATKI_H = {         # P-260: punkty, których wysokość wynika z urządzenia lub mebla
    'pralnia, przyłącza AGD i blat': ('GN3', 'GN4', 'GN5', 'GN6'),
    'za telewizorem': ('GN51', 'GN12', 'GN15'),
    'przy łóżku, nad szafką nocną': ('GN8', 'KL4', 'GN10', 'GN11', 'KL6', 'KL7'),
    'łazienka: lustro, umywalka, przedścianka WC': ('GN-WC', 'GN50a', 'GN50b', 'GN89a', 'GN89b', 'GN90'),
    'drugi moduł ramki pionowej nad KL5': ('KL5-ROL',),
    'w zabudowie garderoby': ('GN55', 'GN56'),
    'nad oparciem sofy': ('GN59',),
    'stacja robota, ładowarka odkurzacza, taras': ('GN17', 'GN82', 'GN48'),
    'kuchnia: blaty i AGD': ('GN18', 'GN19', 'GN20', 'GN21', 'GN22', 'GN23', 'GN24', 'GN25', 'GN80', 'GN81'),
    'spiżarnia: blat i chłodziarka': ('GN27', 'GN28', 'GN29', 'GN83'),
    'garaż: nad strefą mokrą i przy stole warsztatowym': ('GN33', 'GN33b', 'GN34'),
}


def wysokosci(pts, pomin_pom=('1.14',)):
    """KP-03: pts w układzie bazy {id: [pom, grupa, x, y, z, …]}. Pomieszczenie techniczne 1.14 pominięte (osprzęt przy urządzeniach)."""
    wyj = {k for v in WYJATKI_H.values() for k in v}
    out = []
    for k, a in pts.items():
        if not a or a[0] in pomin_pom or not str(a[0]).startswith('1.') or k in wyj or not isinstance(a[4], (int, float)) or a[4] >= H_STROP:
            continue
        cel = H_GNIAZDO if k.startswith('GN') and a[1] == 'G' else H_WLACZNIK if k.startswith('KL') and a[1] == 'K' else None
        if cel and a[4] != cel:
            out.append((k, 'KP-03', f'H {a[4]} zamiast {cel}'))
    return out


def otwory_parteru():
    B = yaml.safe_load(OG.F_BUDYNEK.read_text(encoding='utf-8'))
    A = yaml.safe_load(OG.F_ARCH.read_text(encoding='utf-8'))
    out = []
    for zr in (B.get('otwory', {}), A.get('otwory', {})):
        for k, o in zr.items():
            if o.get('kond', 0) != 0 or not o.get('rect'):
                continue
            z = o.get('z') or [0, 2080]
            out.append((k, box(*o['rect']), z[0], z[1]))
    return out


def lica_scian(pomin=()):
    """Lica ścian parteru: rdzeń + tynk. pomin — id ścian pominiętych (np. ścianki zastąpione zabudową)."""
    return unary_union([b.buffer(TYNK, join_style=2) for k, _, w, b in OG.sciany_parteru() if k not in pomin])


def sprawdz(punkty, dodatkowe=(), pomin_sciany=(), wytnij=None, pomin_id=('KT', 'KD')):
    """punkty: [(id, x, y, h)]; dodatkowe: powierzchnie zabudów (shapely) liczone jak lico; wytnij: obszar usuwany z murów (propozycja);
    pomin_id: przedrostki punktów montowanych celowo w otworze (kontaktrony KT, kontrola dostępu KD w ościeżnicy). Zwraca [(id, 'KP-01' | 'KP-02', opis)]."""
    otw = otwory_parteru()
    lica = lica_scian(pomin_sciany)
    if wytnij is not None:
        lica = lica.difference(wytnij)
    pow_ = unary_union([lica, *dodatkowe]) if dodatkowe else lica
    wyn = []
    for pid, x, y, h in punkty:
        if h >= H_STROP or pid.startswith(tuple(pomin_id)):
            continue
        p = Point(x, y)
        for k, g, z0, z1 in otw:
            if z0 <= h < z1 - 40 and _strefa(g).contains(p):          # puszka nad nadprożem (h ≥ z1 − 40) — poza światłem
                wyn.append((pid, 'KP-01', f'w świetle otworu {k} (h {h / 1000:.2f} w zakresie {z0 / 1000:.2f}…{z1 / 1000:.2f})'.replace('.', ',')))
                break
        d = pow_.distance(p)
        if d > TOL_LICO:
            wyn.append((pid, 'KP-02', f'nie leży na ścianie ani zabudowie (najbliższe lico {d:.0f} mm)'))
    return wyn


def _strefa(g):
    """Strefa otworu: wzdłuż ściany + pół ramki osprzętu (40 mm), w poprzek — tynk + tolerancja lica."""
    x0, y0, x1, y1 = g.bounds
    n = TYNK + TOL_LICO
    if (x1 - x0) >= (y1 - y0):
        return box(x0 - 40, y0 - n, x1 + 40, y1 + n)
    return box(x0 - n, y0 - 40, x1 + n, y1 + 40)
