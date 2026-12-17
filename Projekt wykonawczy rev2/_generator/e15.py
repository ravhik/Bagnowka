# -*- coding: utf-8 -*-
"""E15 — Pom. 1.14 i ściana garażu: rzut 1:20 + elewacje ścian (zlecenie rev2, sekcja B).

E15.1 — wariant 1 (rev1, skorygowany): RG-E i RG-A w garażu 1.15, R-AUT w 1.14.
E15.2 — wariant 2 (z koordynacji): jedna RG w 1.14; w garażu tylko falownik W10 i BESS.
Rysunek przed decyzją: lokalizacja rozdzielnic NIE jest zatwierdzona — nie zmieniać architektury, nie zamawiać obudów.
Wszystkie wymiary rzeczywiste [mm]; wysokość pomieszczeń przyjęta 2,70 m (do weryfikacji z PB).
"""
import json
import math
import re

import ezdxf

import bglib as L
from bglib import Sheet, Placer, text, line, rect, pline
import plans

S = 20.0
HT = 2.5                      # min. wysokość tekstu [mm papieru]
ROOM_H = 2700
XMIN, XMAX, YMIN, YMAX = -700.0, 7700.0, -10000.0, -4800.0
PX0, PY0 = 25.0, 302.0        # położenie rzutu na arkuszu
X0, Y0 = XMIN - PX0 * S, YMIN - PY0 * S
RED = 1
RC = L.REV_COLOR
E14 = json.loads((L.OUT / "e14_summary.json").read_text(encoding="utf-8")) if (L.OUT / "e14_summary.json").exists() else {}

# ------------------------------------------------------------------ elewacje: (kod, tytuł, px, długość [mm], rzutowanie)
ELEV = {
    "A": dict(title="Elewacja A — ściany południowe garażu 1.15 (widok z garażu)", px=25.0, L=7360.0,
              u=lambda x, y: 7500.0 - x, ends=("wschód", "zachód")),
    "C": dict(title="Elewacja C — 1.14, ściana północna", px=410.0, L=3460.0,
              u=lambda x, y: x - 140.0, ends=("zachód", "wschód")),
    "B": dict(title="Elewacja B — 1.14, ściana zachodnia", px=598.0, L=2400.0,
              u=lambda x, y: y + 9420.0, ends=("południe", "północ")),
    "D": dict(title="Elewacja D — 1.14, ściana wschodnia", px=733.0, L=1820.0,
              u=lambda x, y: -7020.0 - y, ends=("północ", "południe")),
    # rozwinięcie: ściana wschodnia wnęki (x 2480, y −8820…−9420) + ściana południowa wnęki (y −9420, x 2480…140)
    "E": dict(title="Elewacja E — 1.14, narożnik płd.-wsch. (rozwinięcie: ściana wsch. wnęki + ściana płd.) [rev2]",
              px=512.0, py=300.0, L=2940.0, u=lambda x, y: 600.0 + 2480.0 - x,
              uw={"E14b": lambda x, y: -8820.0 - y, "S14": lambda x, y: 600.0 + 2480.0 - x}, ends=("północ", "zachód")),
}
EPY = 152.0                   # poziom posadzki elewacji na arkuszu
WALL_ELEV = {"GS": "A", "GS2": "A", "N14": "C", "W14": "B", "E14": "D", "S14": "E", "E14b": "E"}
FRONT = {"GS": (0, 1), "GS2": (0, 1), "N14": (0, -1), "W14": (1, 0), "E14": (-1, 0), "S14": (0, 1), "E14b": (-1, 0)}


def eo(code):
    e = ELEV[code]
    return X0 + e["px"] * S, Y0 + e.get("py", EPY) * S


# ------------------------------------------------------------------ elementy (wymiary rzeczywiste)
def E(id_, lines, rect_, wall, h0, h1, kind="dev", zone=700, clear=None, lay="E15-URZ", note="", plan=True, rev=False):
    return dict(id=id_, lines=lines, rect=rect_, wall=wall, h0=h0, h1=h1, kind=kind, zone=zone, clear=clear, lay=lay, note=note,
                plan=plan, rev=rev)


COMMON = [
    E("PC", ["PC — moduł wewn.", "600 × 1850 × 750 (gabaryt PB)"], (2920, -7835, 3520, -7085), "N14", 0, 1850, zone=700,
      note="hydraulika PC wg projektu IS"),
    E("ZAS", ["zasobnik CWU", "(rezerwa) Ø650"], (2839, -8744, 3488, -8094), "E14", 0, 1700, zone=0),
    E("CO01", ["CO01 szafka", "550 × 700 × 110"], (2125, -7130, 2675, -7020), "N14", 350, 1050, zone=700, lay="E-HVAC"),
    E("LS01", ["LS01 listwa", "220 × 90 × 60"], (2700, -7080, 2920, -7020), "N14", 1150, 1240, zone=700, lay="E-HVAC"),
    E("ZM", ["zmiękczacz (wg IS)", "330 × 1100 × 500"], (1730, -7530, 2060, -7030), "N14", 0, 1100, zone=700),
    # wnęka w narożniku płd.-wsch. — kolektor sond (solanka) i przyłącze wody [rev2, uwagi inwestora 2026-12-09]
    E("SOL", ["kolektor sond SOL (solanka)", "600 × 550 × 200 (3 pętle, z izolacją)"], (1380, -9420, 1980, -9220), "S14", 350, 900,
      zone=700, rev=True, note="3 sondy → 6 rur PE 40 z posadzki; rozdzielacz glikolowy z zaworami i rotametrami na pętlach; obrys rezerwowy wg IS i projektu robót geologicznych"),
    E("NW", ["naczynie wzbiorcze solanki", "+ zawór bezp. + zestaw napełniania"], (1430, -9420, 1930, -9120), "S14", 1200, 1850,
      zone=0, rev=True, plan=False),
    E("WODA", ["przyłącze wody — zestaw wodomierzowy", "560 × 1250 × 150 (pionowy)"], (2330, -9400, 2480, -8840), "E14b", 250, 1500,
      zone=700, rev=True, note="zawór główny, wodomierz WM, zawór antyskażeniowy, filtr, reduktor, W7; za W7 odgałęzienie ogrodowe (DOL) i rura do zmiękczacza"),
    E("WM", ["WM wodomierz", "impuls → RG/IO3.DI01"], (2420, -9070, 2480, -8910), "E14b", 450, 650, zone=0, lay="E-HVAC", rev=True, plan=False),
    E("DOL", ["DOL", "zawór dolewki 24 V AC"], (2420, -9380, 2480, -9240), "E14b", 850, 1000, zone=0, lay="E-SILA", rev=True, plan=False),
    E("W7", ["W7 zawór 12 V", "zawór główny z napędem"], (2420, -9060, 2480, -8920), "E14b", 1230, 1380, zone=0, lay="E-SILA", rev=True,
      plan=False),
]


def variant1():
    return COMMON + [
        E("RG-E", ["RG-E 1000 × 1650 × 250", "h 400–2050, 10 rzędów"], (1780, -6640, 2780, -6390), "GS", 400, 2050, "board", 1000, lay="E-ROZDZIELNICE"),
        E("GSU", ["GSU 300 × 100", "pod RG-E, h 200–300"], (1830, -6640, 2130, -6580), "GS", 200, 300, zone=0, lay="E-ROZDZIELNICE",
          note="pod RG-E (h 20–30 cm), bednarka z uziomu"),
        E("RG-A", ["RG-A 750 × 1100 × 200", "h 800–1900"], (2830, -6640, 3580, -6440), "GS", 800, 1900, "board", 700, lay="E-ROZDZIELNICE"),
        E("W10", ["W10 falownik", "500 × 600 × 250, h 1200"], (3880, -6640, 4380, -6390), "GS", 1200, 1800, zone=1000,
          clear=dict(l=300, r=300, t=500, b=500), lay="E-SILA"),
        E("BESS", ["BESS 15–20 kWh", "650 × 1500 × 300"], (6500, -6040, 7150, -5740), "GS2", 0, 1500, zone=1000,
          clear=dict(l=300, r=300, t=300, b=0), lay="E-SILA"),
        E("R-AUT", ["R-AUT 1100 × 1450 × 250", "2 pola, h 400–1850"], (140, -8130, 390, -7030), "W14", 400, 1850, "board", 700, lay="E-ROZDZIELNICE"),
        E("MAN02", ["MAN02", "h 150"], (140, -8285, 180, -8145), "W14", 1450, 1550, zone=0, lay="E-SATEL"),
        E("SATEL", ["SATEL 400 × 400 × 120", "h 1500–1900"], (140, -8700, 260, -8300), "W14", 1500, 1900, "board", 700, lay="E-ROZDZIELNICE"),
        E("GN32", ["GN32", "h 110"], (140, -8570, 200, -8430), "W14", 1040, 1160, zone=0, lay="E-GNIAZDA"),
        E("RACK", ["RACK 22U", "600 × 1100 × 600"], (140, -9400, 740, -8800), "W14", 0, 1100, "board", 700, lay="E-ROZDZIELNICE"),
        E("LEP", ["LEP 1.14", "h 300"], (450, -7060, 750, -7020), "N14", 300, 380, zone=0, lay="E-ROZDZIELNICE"),
    ]


def variant2():
    return COMMON + [
        E("RG", ["RG (RG-E + RG-A + R-AUT)", "1100 × 2200 × 500, wolnostojąca"], (140, -8130, 640, -7030), "W14", 0, 2200, "board", 1000,
          lay="E-ROZDZIELNICE", note="2 pola × 13 rzędów (E14 rev2: RG-E 10 + RG-A 4 + R-AUT 11); GSU w cokole RG"),
        E("MAN02", ["MAN02", "h 150"], (140, -8285, 180, -8145), "W14", 1450, 1550, zone=0, lay="E-SATEL"),
        E("SATEL", ["SATEL 400 × 400 × 120", "h 1500–1900"], (140, -8700, 260, -8300), "W14", 1500, 1900, "board", 700, lay="E-ROZDZIELNICE"),
        E("GN32", ["GN32", "h 110"], (140, -8570, 200, -8430), "W14", 1040, 1160, zone=0, lay="E-GNIAZDA"),
        E("RACK", ["RACK 22U", "600 × 1100 × 600"], (140, -9400, 740, -8800), "W14", 0, 1100, "board", 700, lay="E-ROZDZIELNICE",
          note="RACK 22U zamiast obrysu 750 × 790 z koordynacji — przepust P04 dostępny"),
        E("W10", ["W10 falownik", "500 × 600 × 250, h 1200"], (2000, -6640, 2500, -6390), "GS", 1200, 1800, zone=1000,
          clear=dict(l=300, r=300, t=500, b=500), lay="E-SILA"),
        E("BESS", ["BESS 15–20 kWh", "650 × 1500 × 300"], (3100, -6640, 3750, -6340), "GS", 0, 1500, zone=1000,
          clear=dict(l=300, r=300, t=300, b=0), lay="E-SILA"),
        E("LEP-G", ["LEP garażu", "h 300"], (4100, -6680, 4400, -6640), "GS", 300, 380, zone=0, lay="E-ROZDZIELNICE"),
    ]


# ------------------------------------------------------------------ kolizje usunięte — przyjęte rozwiązania
KOL_SOL = ("Drzwi zewnętrzne 1.14 zlikwidowane — otwór zamurowany, ściana płd. ciągła; pas x 740–1340 wolny na skrzydło drzwi RACK (90°). Kolektor sond SOL (3 sondy → 6 rur PE 40 "
           "z posadzki, przepusty szczelne; obrys rezerwowy wg IS) na ścianie płd. x 1380–1980, h 350–900, nad nim naczynie wzbiorcze, zawór bezpieczeństwa i zestaw napełniania "
           "(h 1200–1850); rury solanki (0–5 °C, izolacja paroszczelna) do PC pod stropem, ≥ 1 m od rozdzielnic i RACK; strefa 70 cm wolna — bez składowania [rev2].")
KOL_WODA = ("Przyłącze wody na ścianie wsch. wnęki (x 2480, y −8840…−9400): wejście rury z posadzki przy płn. końcu ściany (≥ 0,65 m od przepustów sond), zawór główny, wodomierz WM (impuls → RG/IO3.DI01), filtr, reduktor, "
            "zawór W7 h 130; za W7 odgałęzienie ogrodowe z DOL i rura do zmiękczacza pod stropem. Woda nie przechodzi nad ani obok obudów elektrycznych; "
            "czujnik zalania ZA08 (Z41) na posadzce wnęki; zalecany wpust podłogowy wg IS [rev2].")
CONFL = {
    1: [
        ("K1", (4130, -6250), "W10 z odstępami wg DTR: GSU pod RG-E, RG-A x 2830–3580, W10 x 3880–4380 — odstęp boczny 300 mm do RG-A i do lica przy drzwiach D2, góra / dół 500 mm (h 700–2300)."),
        ("K2", (6825, -5560), "BESS na ścianie y −6040 (x 6500–7150): odstępy 300 mm, strefa 1,0 m wolna, ≥ 1 m od stanowiska EV (W8); kabel DC W10–BESS ≈ 3 m w kanale T09."),
        ("K3", (2300, -5600), "Strefy 1,0 m przed RG-E i W10 oraz 0,7 m przed RG-A: odboje parkingowe na y −5390 dla miejsc A i B i oznakowanie posadzki — bez zmiany architektury."),
        ("K4", (1060, -7450), "Drzwi D1 w ścianie oddzielenia pożarowego — samozamykające (EI): przy zamkniętych drzwiach strefa 70 cm przed R-AUT wolna, skrzydło wchodzi w nią tylko na czas przejścia. Jedyne wejście do 1.14 — zalecane skrzydło 90 cm (transport PC 600 × 750, zasobnika Ø650) [rev2]."),
        ("K5", (265, -7600), "R-AUT 1100 × 1450 × 250 (2 pola × 6 rzędów wg E14.3) na ścianie zach. y −7030…−8130 — mieści 12 rzędów; przyłącze wody ze ściany zachodniej przeniesione do wnęki w narożniku płd.-wsch. (K11) [rev2]."),
        ("K6", (440, -9100), "GN32 przeniesione spod RACK pod obudowę SATEL (y −8500, h 110); SATEL y −8300…−8700 (h 150–190); MAN02 y −8215 (h 150); RACK y −8800…−9400, drzwi na 90°."),
        ("K7", (3250, -8560), "Pion T02 przesunięty na (2920; −8800): 4 × Ø75 w rzędzie przy ścianie płd., poza obrysem zasobnika CWU, w obrysie szachtu piętra."),
        ("K8", (2810, -7300), "LS01 (220 mm, x 2700–2920) przy CO01, dostęp od przodu wolny; CO01 i LS01 rozsunięte."),
        ("K9", (465, -6830), "Przepust PE1 (T01: 2 × Ø110 + Ø110 rezerwa) w ścianie oddzielenia pożarowego — uszczelnienie systemowe EI 60 z tabliczką."),
        ("K10", (1680, -9000), KOL_SOL),
        ("K11", (2250, -8700), KOL_WODA),
    ],
    2: [
        ("K1", (390, -7580), "RG wolnostojąca 1100 × 2200 × 500 (2 pola × 13 rzędów: RG-E 10 + RG-A 4 + R-AUT 11) na y −7030…−8130; przyłącze wody przeniesione do wnęki w narożniku płd.-wsch. (K10) [rev2]."),
        ("K2", (1060, -7450), "Strefa 1,0 m przed RG: drzwi D1 samozamykające (EI) — strefa wolna przy zamkniętych drzwiach. Jedyne wejście do 1.14 — zalecane skrzydło 90 cm (transport PC 600 × 750, zasobnika Ø650) [rev2]."),
        ("K3", (440, -9100), "RACK 22U 600 × 600 (zamiast obrysu 750 × 790 z koordynacji) na y −8800…−9400 — przepust P04 (y −8500) dostępny."),
        ("K4", (330, -8500), "SATEL y −8300…−8700 (h 150–190) nad GN32 (przeniesione spod RACK), MAN02 między RG a SATEL (h 150)."),
        ("K5", (2900, -5600), "W garażu W10 (x 2000–2500) i BESS (x 3100–3750) z odstępami wg DTR; odboje parkingowe na y −5390; LEP garażu x 4100–4400."),
        ("K6", (465, -6830), "WLZ C308 + zasilanie W10 (GRID/EPS 2 × YDY 5×10) + T01 przez przepust PE1 EI 60 (2 × Ø110 + Ø110 rezerwa)."),
        ("K7", (3250, -8560), "Pion T02 przesunięty na (2920; −8800) poza obrys zasobnika CWU — jak w wariancie 1."),
        ("K8", (2250, -6250), "QS-B1/QS-B2, RG-Q19/Q22 w RG (1.14); przy W10 rozłącznik AC i DC wg DTR; GSU w cokole RG, LEP garażu przy W10/BESS."),
        ("K9", (1680, -9000), KOL_SOL),
        ("K10", (2250, -8700), KOL_WODA),
    ],
}


def colof(el, var):
    if el["id"] in ("W10", "BESS", "RG", "LEP-G") and var == 2:
        return RED
    return RC if el.get("rev") else None


# ------------------------------------------------------------------ geometria podkładu (przycięta)
def clip_seg(a, b, R):
    x1, y1, x2, y2 = R
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, ax - x1), (dx, x2 - ax), (-dy, ay - y1), (dy, y2 - ay)):
        if abs(p) < 1e-12:
            if q < 0:
                return None
        else:
            t = q / p
            if p < 0:
                if t > t1:
                    return None
                t0 = max(t0, t)
            else:
                if t < t0:
                    return None
                t1 = min(t1, t)
    if t0 > t1:
        return None
    return (ax + t0 * dx, ay + t0 * dy), (ax + t1 * dx, ay + t1 * dy)


def clip_base(msp):
    R = (XMIN, YMIN, XMAX, YMAX)
    for e in list(msp.query("INSERT")):
        if e.dxf.layer.startswith(("W_", "A_")):
            try:
                e.explode()
            except Exception:
                msp.delete_entity(e)
    for e in list(msp):
        t = e.dxftype()
        a = dict(layer=e.dxf.layer)
        for k in ("color", "lineweight", "linetype"):
            if e.dxf.hasattr(k):
                a[k] = e.dxf.get(k)
        if t == "LINE":
            c = clip_seg((e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y), R)
            if c is None:
                msp.delete_entity(e)
            else:
                e.dxf.start, e.dxf.end = c
        elif t == "LWPOLYLINE":
            pts = [(p[0], p[1]) for p in e.get_points()]
            if e.closed and pts:
                pts.append(pts[0])
            inside = all(XMIN <= x <= XMAX and YMIN <= y <= YMAX for x, y in pts)
            if inside:
                continue
            for p, q in zip(pts[:-1], pts[1:]):
                c = clip_seg(p, q, R)
                if c:
                    msp.add_line(c[0], c[1], dxfattribs=a)
            msp.delete_entity(e)
        elif t in ("ARC", "CIRCLE"):
            c, r = e.dxf.center, e.dxf.radius
            if not (XMIN <= c.x - r and c.x + r <= XMAX and YMIN <= c.y - r and c.y + r <= YMAX):
                if t == "ARC" and XMIN <= c.x <= XMAX and YMIN <= c.y <= YMAX:
                    continue
                msp.delete_entity(e)
        elif t in ("TEXT", "MTEXT", "POINT", "INSERT"):
            p = e.dxf.insert if t != "POINT" else e.dxf.location
            if not (XMIN <= p.x <= XMAX and YMIN <= p.y <= YMAX):
                msp.delete_entity(e)
        elif t in ("HATCH", "SOLID", "SPLINE", "ELLIPSE", "DIMENSION"):
            msp.delete_entity(e)


# ------------------------------------------------------------------ rysowanie
def lay(doc, name, color, lt="Continuous", lw=25):
    if name not in doc.layers:
        doc.layers.add(name, color=color, linetype=lt, lineweight=lw)


def put_block(msp, placer, lines, x, y, r, h=HT, layer="E-OPISY", color=None, bold_first=True, prefer=None, leader=True):
    ws = [L.text_width(s, h, "OPIS-WB" if (i == 0 and bold_first) else "OPIS-W") * S for i, s in enumerate(lines)]
    w = max(ws) + 0.6 * S
    lh = h * 1.35 * S
    hh = lh * len(lines) + 0.3 * S
    box, need, _ = placer.place(x, y, w, hh, r, 1.0 * S, rings=50, gap=0.6 * S, prefer=prefer, leader_from=2)
    yy = box[3] - 0.15 * S
    for i, s in enumerate(lines):
        yy -= lh
        text(msp, s, (box[0] + 0.3 * S, yy + 0.3 * h * S), h * S, layer, "OPIS-WB" if (i == 0 and bold_first) else "OPIS-W",
             "LEFT", color=color)
    if need and leader:
        p0, p1 = Placer.leader_pts(x, y, r, box)
        line(msp, p0, p1, layer, lineweight=13, **({"color": color} if color else {}))
    return box


def dim_h(msp, placer, xa, xb, y, layer="E15-WYM", above=True, tick=None):
    """Wymiar poziomy (model), tekst nad linią; zwraca None."""
    tick = tick or 0.9 * S
    line(msp, (xa, y), (xb, y), layer)
    for x in (xa, xb):
        line(msp, (x - tick / 2, y - tick / 2), (x + tick / 2, y + tick / 2), layer)
        line(msp, (x, y - tick), (x, y + tick), layer)
    placer.add_segment((xa, y), (xb, y), pad=0.1 * S)
    s = f"{abs(xb - xa):.0f}"
    w = L.text_width(s, HT, "OPIS-W") * S
    if w + 0.6 * S <= abs(xb - xa):
        tx, ty = (xa + xb) / 2, y + 0.5 * S
        text(msp, s, (tx, ty), HT * S, layer, "OPIS-W", "BOTTOM_CENTER")
        placer.add_obstacle(tx - w / 2, ty, tx + w / 2, ty + HT * 1.25 * S)
    else:
        put_block(msp, placer, [s], (xa + xb) / 2, y, 0.3 * S, layer=layer, bold_first=False, prefer=[(0, 1), (1, 1), (-1, 1)])


def dim_v(msp, placer, x, ya, yb, layer="E15-WYM"):
    tick = 0.9 * S
    line(msp, (x, ya), (x, yb), layer)
    for y in (ya, yb):
        line(msp, (x - tick / 2, y - tick / 2), (x + tick / 2, y + tick / 2), layer)
        line(msp, (x - tick, y), (x + tick, y), layer)
    placer.add_segment((x, ya), (x, yb), pad=0.1 * S)
    s = f"{abs(yb - ya):.0f}"
    w = L.text_width(s, HT, "OPIS-W") * S
    if w + 0.6 * S <= abs(yb - ya):
        tx, ty = x - 0.5 * S, (ya + yb) / 2
        text(msp, s, (tx, ty), HT * S, layer, "OPIS-W", "BOTTOM_CENTER", rot=90)
        placer.add_obstacle(tx - HT * 1.25 * S, ty - w / 2, tx, ty + w / 2)
    else:
        put_block(msp, placer, [s], x, (ya + yb) / 2, 0.3 * S, layer=layer, bold_first=False, prefer=[(-1, 0), (-1, 1), (-1, -1)])


def zone_rect(el):
    x1, y1, x2, y2 = el["rect"]
    d = el["zone"]
    fx, fy = FRONT[el["wall"]]
    if fy > 0:
        return (x1, y2, x2, y2 + d)
    if fy < 0:
        return (x1, y1 - d, x2, y1)
    if fx > 0:
        return (x2, y1, x2 + d, y2)
    return (x1 - d, y1, x1, y2)


def draw_plan(msp, placer, els, var):
    # strefy dostępu
    els = [el for el in els if el.get("plan", True)]
    for el in els:
        if el["zone"] <= 0:
            continue
        zx1, zy1, zx2, zy2 = zone_rect(el)
        rect(msp, zx1, zy1, zx2, zy2, "E15-STREFY")
        s = f"{el['zone'] // 10} cm"
        tw = L.text_width(s, HT, "OPIS-W") * S
        cx, cy = (zx1 + zx2) / 2, (zy1 + zy2) / 2
        bx = (cx - tw / 2 - 0.2 * S, cy - 0.7 * S, cx + tw / 2 + 0.2 * S, cy + HT * S)
        if placer.free(bx):
            text(msp, s, (cx, cy - 0.4 * S), HT * S, "E15-STREFY", "OPIS-W", "BOTTOM_CENTER")
            placer.add_obstacle(*bx)
    # odstępy wg DTR (rzut: boki)
    for el in els:
        c = el.get("clear")
        if not c:
            continue
        x1, y1, x2, y2 = el["rect"]
        rect(msp, x1 - c["l"], y1, x2 + c["r"], y2 + 60, "E15-DTR")
    # urządzenia i obudowy
    for el in els:
        x1, y1, x2, y2 = el["rect"]
        col = {"color": colof(el, var)} if colof(el, var) else {}
        if el["id"] == "GSU":  # pod RG-E — w rzucie niewidoczna, linią przerywaną
            pl = rect(msp, x1, y1, x2, y2, el["lay"], linetype="DASHED2", **col)
            pl.dxf.ltscale = S * 0.3
            continue
        rect(msp, x1, y1, x2, y2, el["lay"], **col)
        placer.add_obstacle(x1, y1, x2, y2)
        if el["kind"] == "board":
            h = msp.add_hatch(dxfattribs={"layer": el["lay"], **col})
            h.paths.add_polyline_path([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], is_closed=True)
            h.set_pattern_fill("ANSI31", scale=8.0)
    # drzwi RACK (90°)
    for el in els:
        if el["id"] == "RACK":
            x1, y1, x2, y2 = el["rect"]
            wdoor = y2 - y1
            arc = msp.add_arc((x2, y1), wdoor, 0, 90, dxfattribs={"layer": "E15-STREFY"})
            line(msp, (x2, y1), (x2 + wdoor, y1), "E15-STREFY")
    # pion, przepusty, trasa T01, P04
    px, py = plans.PION
    msp.add_circle((px, py), 150, dxfattribs={"layer": "E-PION"})
    line(msp, (px - 220, py), (px + 220, py), "E-PION")
    line(msp, (px, py - 220), (px, py + 220), "E-PION")
    placer.add_obstacle(px - 230, py - 230, px + 230, py + 230)
    for xx in (380, 550):
        msp.add_circle((xx, -6830), 55, dxfattribs={"layer": "E15-TRASY"})
        placer.add_obstacle(xx - 70, -6900, xx + 70, -6760)
    # P04 (ściana zachodnia), ISP01
    for (xx, yy) in ((-230, -8500), (830, -9130)):
        msp.add_circle((xx, yy), 60, dxfattribs={"layer": "E15-TRASY"})
        placer.add_obstacle(xx - 80, yy - 80, xx + 80, yy + 80)
    # trasa T01 (korytko 200 × 60 pod stropem): garaż wzdłuż ściany + 1.14 wzdłuż ściany zachodniej
    xend = 4380 if var == 1 else 2500
    for (a, b) in (((465, -6620), (xend, -6620)), ((465, -6420), (xend, -6420))):
        line(msp, a, b, "E15-TRASY")
        placer.add_segment(a, b, pad=10)
    for (a, b) in (((160, -7040), (160, -9400 if var == 1 else -9218)), ((360, -7040), (360, -9400 if var == 1 else -9218))):
        line(msp, a, b, "E15-TRASY")
        placer.add_segment(a, b, pad=10)
    # wymiary
    if var == 1:
        xs = [140, 790, 1670, 1780, 2780, 2830, 3580, 3880, 4380, 4700, 5580, 6200]
    else:
        xs = [140, 790, 1670, 2000, 2500, 3100, 3750, 4700, 5580, 6200]
    ydim = -4980
    for xa, xb in zip(xs[:-1], xs[1:]):
        dim_h(msp, placer, xa, xb, ydim)
    ys = [-9420, -9400, -8800, -8700, -8300, -8130, -7030, -7020]
    for ya, yb in zip(ys[:-1], ys[1:]):
        dim_v(msp, placer, -520, ya, yb)
    # opisy elementów
    for el in els:
        x1, y1, x2, y2 = el["rect"]
        put_block(msp, placer, el["lines"], (x1 + x2) / 2, (y1 + y2) / 2, math.hypot(x2 - x1, y2 - y1) / 2,
                  layer="E-OPISY", color=colof(el, var))
    # wnęka w narożniku płd.-wsch.: czujnik zalania ZA08, przebiegi rur (orientacyjnie, wg IS) [rev2]
    zx, zy = 2150, -9120
    rect(msp, zx - 60, zy - 60, zx + 60, zy + 60, "E-SATEL", color=RC)
    text(msp, "ZA", (zx, zy), 1.6 * S, "E-SATEL", "OPIS-B", "MIDDLE_CENTER", color=RC)
    placer.add_obstacle(zx - 70, zy - 70, zx + 70, zy + 70)
    put_block(msp, placer, ["ZA08 (Z41) posadzka"], zx, zy, 90, bold_first=False, color=RC)
    routes = [([(1660, -9220), (1660, -7960), (3220, -7960), (3220, -7835)], ["solanka → PC", "(pod stropem, wg IS)"], (1660, -8450)),
              ([(2405, -8840), (2405, -8150), (1895, -8150), (1895, -7530)], ["woda → zmiękczacz ZM", "(pod stropem, wg IS)"], (2405, -8720))]
    for pts, lab, anc in routes:
        pl = msp.add_lwpolyline(pts, dxfattribs={"layer": "E15-RURY", "color": RC})
        pl.dxf.ltscale = S * 0.5
        placer.add_polyline(pts, pad=0.1 * S)
    for pts, lab, anc in routes[:1]:   # rura wody → ZM opisana w legendzie i na elewacji E
        put_block(msp, placer, lab, anc[0], anc[1], 0.4 * S, color=RC, bold_first=False)
    for xa, xb in zip([740, 1380, 1980, 2330], [1380, 1980, 2330, 2480]):
        dim_h(msp, placer, xa, xb, -8600)
    # przepusty: 6 rur sond (3 sondy) pod kolektorem, wejście wody przy płn. końcu ściany wnęki
    for i in range(6):
        msp.add_circle((1440 + i * 96, -9330), 38, dxfattribs={"layer": "E15-RURY", "color": RC})
    placer.add_obstacle(1395, -9375, 1960, -9285)
    msp.add_circle((2440, -8920), 35, dxfattribs={"layer": "E15-RURY", "color": RC})
    placer.add_obstacle(2400, -8960, 2480, -8880)
    put_block(msp, placer, ["PION T02 (2920; −8800)", "4 × Ø75 w rzędzie, EI 60"], px, py, 240)
    put_block(msp, placer, ["PE1 — przepust EI 60", "T01: 2 × Ø110 (h 2450)"], 465, -6830, 200)
    put_block(msp, placer, ["P04 (posadzka)", "2 × Ø50 + 2 × Ø40"], -230, -8500, 90)
    put_block(msp, placer, ["ISP01 światłowód"], 830, -9130, 90, bold_first=False)
    put_block(msp, placer, ["T01 korytko 200 × 60", "pod stropem (h 2450)"], (465 + xend) / 2, -6520, 120)
    put_block(msp, placer, ["drzwi D1 (R 810)"], 1230, -7330, 120, bold_first=False)
    # nazwy pomieszczeń
    put_block(msp, placer, ["1.14 Pom. techniczne"], 1700, -8200, 0, bold_first=False, prefer=[(0, 0.01)], leader=False)
    put_block(msp, placer, ["1.15 Garaż"], 1100, -5200, 0, bold_first=False, prefer=[(0, 0.01)], leader=False)


INSIDE = []   # opisy elewacji do umieszczenia wewnątrz obrysów (gdy się mieszczą)


def place_inside(msp, placer, lab, r, color):
    """Opis wewnątrz obrysu obudowy (górna część); zwraca True, jeśli się zmieścił."""
    x1, y1, x2, y2 = r
    ws = [L.text_width(s, HT, "OPIS-WB" if i == 0 else "OPIS-W") * S for i, s in enumerate(lab)]
    w = max(ws) + 0.6 * S
    lh = HT * 1.35 * S
    hh = lh * len(lab) + 0.3 * S
    if w > (x2 - x1) - 1.0 * S or hh > (y2 - y1) - 1.0 * S:
        return False
    cx = (x1 + x2) / 2
    for top in (y2 - 0.6 * S, (y1 + y2) / 2 + hh / 2, y1 + hh + 0.6 * S):
        box = (cx - w / 2, top - hh, cx + w / 2, top)
        if placer.free(box):
            placer.add_obstacle(*box)
            yy = box[3] - 0.15 * S
            for i, s in enumerate(lab):
                yy -= lh
                text(msp, s, (box[0] + 0.3 * S, yy + 0.3 * HT * S), HT * S, "E-OPISY", "OPIS-WB" if i == 0 else "OPIS-W",
                     "LEFT", color=color)
            return True
    return False


def draw_elev(msp, placer, code, els, var):
    """Geometria elewacji (przeszkody od razu); opisy zwracane jako zadania do wykonania po wszystkich elewacjach."""
    tasks = []

    def PB(*args, **kw):
        tasks.append((args, kw))
    e = ELEV[code]
    ox, oy = eo(code)
    Lw = e["L"]
    # obrys ściany, posadzka, strop
    line(msp, (ox, oy), (ox + Lw, oy), "E15-ELEW", lineweight=50)
    line(msp, (ox, oy + ROOM_H), (ox + Lw, oy + ROOM_H), "E15-ELEW")
    line(msp, (ox, oy), (ox, oy + ROOM_H), "E15-ELEW")
    line(msp, (ox + Lw, oy), (ox + Lw, oy + ROOM_H), "E15-ELEW")
    placer.add_segment((ox, oy), (ox + Lw, oy), pad=0.2 * S)
    placer.add_segment((ox, oy + ROOM_H), (ox + Lw, oy + ROOM_H), pad=0.2 * S)
    text(msp, e["title"], (ox, oy + ROOM_H + 1.2 * S), 2.8 * S, "E-OPISY", "OPIS-WB")
    placer.add_obstacle(ox, oy + ROOM_H + 1.0 * S, ox + L.text_width(e["title"], 2.8, "OPIS-WB") * S, oy + ROOM_H + 4.4 * S)
    for k, s in enumerate(e["ends"]):
        xx = ox + (0 if k == 0 else Lw)
        text(msp, s, (xx, oy - 3.4 * S), HT * S, "E-OPISY", "OPIS-W", "LEFT" if k == 0 else "RIGHT")
        tw = L.text_width(s, HT, "OPIS-W") * S
        placer.add_obstacle(xx - (0 if k == 0 else tw), oy - 3.6 * S, xx + (tw if k == 0 else 0), oy - 3.4 * S + HT * 1.2 * S)
    # podziałka wysokości
    for hh in (0, 1000, 2000, ROOM_H):
        line(msp, (ox - 0.8 * S, oy + hh), (ox, oy + hh), "E15-WYM")
    # otwory drzwiowe
    doors = {"A": [(790, 1670), (4700, 5580)], "C": [(790, 1670)], "B": [], "D": [], "E": []}[code]
    for xa, xb in doors:
        ua, ub = sorted((e["u"](xa, 0), e["u"](xb, 0)))
        rect(msp, ox + ua, oy, ox + ub, oy + 2050, "E15-ELEW")
        line(msp, (ox + ua, oy), (ox + ub, oy + 2050), "E15-ELEW", linetype="DASHED2")
        placer.add_obstacle(ox + ua, oy, ox + ub, oy + 2050)
    if code == "A":
        # uskok ściany (x 6200: płaszczyzna y −6040 bliżej widza)
        u = e["u"](6200, 0)
        line(msp, (ox + u, oy), (ox + u, oy + ROOM_H), "E15-ELEW", linetype="DASHED2")
        PB(["uskok ściany: y −6040"], ox + u, oy + 2550, 0.2 * S, bold_first=False)
        # korytko T01 pod stropem
        xa, xb = 465, (4650 if var == 1 else 2500)
        ua, ub = sorted((e["u"](xa, 0), e["u"](xb, 0)))
        rect(msp, ox + ua, oy + 2450, ox + ub, oy + 2510, "E15-TRASY")
        placer.add_obstacle(ox + ua, oy + 2440, ox + ub, oy + 2520)
        for xx in (380, 550):
            u = e["u"](xx, 0)
            msp.add_circle((ox + u, oy + 2480), 55, dxfattribs={"layer": "E15-TRASY"})
    if code == "C":
        for xx in (380, 550):
            u = e["u"](xx, 0)
            msp.add_circle((ox + u, oy + 2480), 55, dxfattribs={"layer": "E15-TRASY"})
        placer.add_obstacle(ox + e["u"](320, 0), oy + 2410, ox + e["u"](610, 0), oy + 2550)
        PB(["PE1 EI 60"], ox + e["u"](465, 0), oy + 2480, 3.4 * S, bold_first=False)
    # elementy na ścianie: obrysy (przeszkody), potem opisy
    todo = []
    for el in els:
        if WALL_ELEV.get(el["wall"]) != code:
            continue
        x1, y1, x2, y2 = el["rect"]
        if "uw" in e:
            f = e["uw"][el["wall"]]
            ua, ub = sorted((f(x1, y1), f(x2, y2)))
        elif el["wall"] in ("GS", "GS2", "N14"):
            ua, ub = sorted((e["u"](x1, 0), e["u"](x2, 0)))
        else:
            ua, ub = sorted((e["u"](0, y1), e["u"](0, y2)))
        col = {"color": colof(el, var)} if colof(el, var) else {}
        rect(msp, ox + ua, oy + el["h0"], ox + ub, oy + el["h1"], el["lay"], **col)
        rx1, ry1, rx2, ry2 = ox + ua, oy + el["h0"], ox + ub, oy + el["h1"]
        for p, q in (((rx1, ry1), (rx2, ry1)), ((rx2, ry1), (rx2, ry2)), ((rx2, ry2), (rx1, ry2)), ((rx1, ry2), (rx1, ry1))):
            placer.add_segment(p, q, pad=0.15 * S)
        c = el.get("clear")
        if c:
            cx1, cy1 = ox + ua - c["l"], oy + max(0, el["h0"] - c["b"])
            cx2, cy2 = ox + ub + c["r"], oy + min(ROOM_H, el["h1"] + c["t"])
            rect(msp, cx1, cy1, cx2, cy2, "E15-DTR")
            for p, q in (((cx1, cy1), (cx2, cy1)), ((cx2, cy1), (cx2, cy2)), ((cx2, cy2), (cx1, cy2)), ((cx1, cy2), (cx1, cy1))):
                placer.add_segment(p, q, pad=0.1 * S)
        todo.append((el, ua, ub, col))
    small = {"WM": "wodomierz (impuls)", "DOL": "zawór dolewki 24 V AC", "W7": "zawór 12 V z napędem"}
    for el, ua, ub, col in todo:
        if code == "E" and el["id"] in small:
            text(msp, el["id"], (ox + (ua + ub) / 2, oy + (el["h0"] + el["h1"]) / 2), 1.8 * S, el["lay"], "OPIS-B", "MIDDLE_CENTER",
                 color=col.get("color"))
            continue
        if code == "E":   # opisy szczegółowe w bloku obok elewacji (armatura_blok)
            lab = [el["id"], f"h {el['h0']}–{el['h1']}"]
            pref = [(0, 1), (1, 1), (-1, 1), (1, 0), (-1, 0)]
        else:
            lab = [el["id"] if el["id"] not in ("PC", "ZAS", "ZM") else el["lines"][0],
                   f"{int(ub - ua)} szer., h {el['h0']}–{el['h1']}"]
            pref = None
        INSIDE.append((lab, (ox + ua, oy + el["h0"], ox + ub, oy + el["h1"]), col.get("color"), pref))
    # elementy widziane z boku (przy ścianie prostopadłej) — tylko obrys przerywany
    if code == "D":
        for el in els:
            if el["id"] in ("PC",):
                x1, y1, x2, y2 = el["rect"]
                ua, ub = sorted((e["u"](0, y1), e["u"](0, y2)))
                rect(msp, ox + ua, oy + el["h0"], ox + ub, oy + el["h1"], "E15-URZ", linetype="DASHED2")
                placer.add_obstacle(ox + ua, oy + el["h0"], ox + ub, oy + el["h1"])
                PB([el["lines"][0] + " (widok z boku)"], ox + (ua + ub) / 2, oy + el["h1"] / 2, (ub - ua) / 2,
                          bold_first=False)
        # W5 / W6 wyłączniki serwisowe PC
        for wid, yy in (("W5", -7390), ("W6", -7720)):
            u = e["u"](0, yy)
            rect(msp, ox + u - 60, oy + 1140, ox + u + 60, oy + 1260, "E-SILA")
            placer.add_obstacle(ox + u - 60, oy + 1140, ox + u + 60, oy + 1260)
            PB([f"{wid} h 120"], ox + u, oy + 1200, 80, bold_first=False)
    if code == "C":
        for gid, xx in (("GN31", 1870), ("GN30", 2240)):
            u = e["u"](xx, 0)
            rect(msp, ox + u - 70, oy + 1140, ox + u + 70, oy + 1260, "E-GNIAZDA")
            placer.add_obstacle(ox + u - 70, oy + 1140, ox + u + 70, oy + 1260)
            PB([f"{gid} h 120"], ox + u, oy + 1200, 90, bold_first=False)
    if code == "E":
        # narożnik wnęki, RACK z boku, wejścia rur z posadzki
        line(msp, (ox + 600, oy), (ox + 600, oy + 2150), "E15-ELEW", linetype="DASHED2")
        PB(["narożnik wnęki"], ox + 600, oy + 2200, 0.2 * S, bold_first=False, prefer=[(0, 1), (1, 0.5)])
        ua, ub = e["u"](740, 0), e["u"](140, 0)
        rect(msp, ox + ua, oy, ox + ub, oy + 1100, "E15-URZ", linetype="DASHED2")
        placer.add_obstacle(ox + ua, oy, ox + ub, oy + 1100)
        PB(["RACK (widok z boku)"], ox + (ua + ub) / 2, oy + 550, (ub - ua) / 2, bold_first=False)
        for i in range(6):   # 6 rur sond z posadzki do kolektora
            uu = e["u"](1440 + i * 96, 0)
            line(msp, (ox + uu, oy), (ox + uu, oy + 350), "E15-RURY", color=RC)
        ua, ub = e["u"](1340, 0), e["u"](740, 0)
        rect(msp, ox + ua, oy, ox + ub, oy + 1200, "E15-STREFY")
        placer.add_obstacle(ox + ua, oy, ox + ub, oy + 1200)
        PB(["skrzydło drzwi RACK (90°)"], ox + (ua + ub) / 2, oy + 1200, 0.2 * S, bold_first=False, prefer=[(0, 1), (0.5, 1)])
        uw = e["uw"]["E14b"](0, -8920)
        line(msp, (ox + uw, oy), (ox + uw, oy + 250), "E15-RURY", color=RC)
        for uu in (e["uw"]["E14b"](0, -9220), e["u"](1660, 0)):
            line(msp, (ox + uu, oy + (1500 if uu < 600 else 1850)), (ox + uu, oy + 2450), "E15-RURY", color=RC)
        line(msp, (ox + e["uw"]["E14b"](0, -9220), oy + 2450), (ox + e["u"](1660, 0), oy + 2450), "E15-RURY", color=RC)
        PB(["pod stropem: woda → ZM, solanka → PC"], ox + 700, oy + 2450, 0.3 * S, bold_first=False, color=RC,
           prefer=[(0, 1), (0.5, 1), (1, 1)])
    if code == "B":
        u = e["u"](0, -8500)
        msp.add_circle((ox + u, oy + 120), 60, dxfattribs={"layer": "E15-TRASY"})
        placer.add_obstacle(ox + u - 80, oy + 40, ox + u + 80, oy + 200)
        PB(["P04"], ox + u, oy + 120, 90, bold_first=False)
    return tasks


def armatura_blok(sh, placer, els):
    """Opis armatury wnęki w narożniku płd.-wsch. — obok elewacji E (stałe położenie, kolor zmiany)."""
    e = ELEV["E"]
    x0, ytop = 448.0, e["py"] + ROOM_H / S - 4.0
    by = {el["id"]: el for el in els}
    rows = [("Wnęka 1.14 — armatura [rev2]", "OPIS-WB")]
    for k, d in (("SOL", "kolektor sond: 3 sondy → 6 rur PE 40 (obrys wg IS)"), ("NW", "naczynie wzbiorcze, zawór bezp., zestaw napełniania"),
                 ("WODA", "zestaw wodomierzowy (pionowy)"), ("WM", "wodomierz z nadajnikiem impulsów → RG/IO3.DI01"),
                 ("DOL", "zawór dolewki 24 V AC (odgałęzienie ogrodowe)"), ("W7", "zawór główny 12 V z napędem (SATEL OUT1)")):
        el = by[k]
        rows.append((f"{k} — {d}, h {el['h0']}–{el['h1']}", "OPIS-W"))
    rows += [("rury sond i wody z posadzki — przepusty szczelne; wejście wody ≥ 0,65 m od rur sond, w gruncie ≥ 0,7 m (VDI 4640)", "OPIS-W"),
             ("ZA08 — czujnik zalania na posadzce wnęki (Z41)", "OPIS-W")]
    y = ytop
    wmax = 0.0
    for s0, st in rows:
        for ln in L.wrap(s0, HT, 60.0, st):
            text(sh.msp, ln, sh.m(x0, y), HT * S, "E-OPISY", st, color=RC)
            wmax = max(wmax, L.text_width(ln, HT, st))
            y -= 3.4
    placer.add_obstacle(*sh.m(x0 - 0.5, y + 2.0), *sh.m(x0 + wmax + 0.5, ytop + 3.0))


def draw_konfl(msp, placer, var):
    for kid, (x, y), _ in CONFL[var]:
        msp.add_circle((x, y), 1.9 * S, dxfattribs={"layer": "E15-KOLIZJE"})
        text(msp, kid, (x, y), HT * S, "E15-KOLIZJE", "OPIS-B", "MIDDLE_CENTER")
        placer.add_obstacle(x - 2.0 * S, y - 2.0 * S, x + 2.0 * S, y + 2.0 * S)


def side_tables(sh, els, var):
    x0, y = 456.0, 562.0
    sh.t("Obudowy i urządzenia — " + ("wariant 1 (rev1, skorygowany)" if var == 1 else "wariant 2 (z koordynacji)"), x0, y, 3.0,
         "E-OPISY", "OPIS-B")
    y -= 6.0
    cols = [("ID", 22), ("szer. × wys. × gł. [mm]", 60), ("montaż", 48), ("strefa", 20), ("uwagi", 220)]
    xx = x0
    for name, w in cols:
        sh.t(name, xx + 0.8, y, HT, "E-OPISY", "OPIS-WB")
        xx += w
    sh.ln((x0, y - 1.2), (x0 + sum(w for _, w in cols), y - 1.2), "E-RAMKA-CIENKA")
    y -= 4.4
    rows = []
    for el in els:
        if el["id"] in ("ZM", "W7", "ZAS", "MAN02", "GN32", "NW", "WM", "DOL"):
            continue
        m = re.search(r"(\d+)\s*×\s*(\d+)\s*×\s*(\d+)", " ".join(el["lines"]))
        dims = m.group(0) if m else el["lines"][-1]
        mont = (f"h {el['h0']}–{el['h1']}" + (" (podłoga)" if el["h0"] == 0 else ""))
        zone = f"{el['zone'] // 10} cm" if el["zone"] else "—"
        note = el["note"] or {"RG-E": "ściana płd. garażu, na prawo od drzwi D1 [rev2]",
                              "RG-A": "obok RG-E; automatyka", "GSU": "obok RG-E (garaż)",
                              "W10": "odstępy wg DTR (ramka przerywana)", "BESS": "≥ 1 m od stanowiska EV (W8)",
                              "R-AUT": "ściana zach. 1.14", "SATEL": "ściana zach. 1.14", "RACK": "drzwi 90°, strefa 70 cm",
                              "LEP": "lokalna szyna wyrównawcza 1.14", "PC": "wg PB / IS", "CO01": "wg IS (U2)",
                              "LS01": "przy CO01 [rev2]", "LEP-G": "LEP garażu przy W10/BESS"}.get(el["id"], "")
        rows.append((el["id"], dims, mont, zone, note))
    for r in rows:
        wrapped = [L.wrap(v, HT, w - 1.6, "OPIS-W") or [""] for v, (_, w) in zip(r, cols)]
        n = max(len(v) for v in wrapped)
        xx = x0
        for (name, w), ls in zip(cols, wrapped):
            for i, s in enumerate(ls):
                sh.t(s, xx + 0.8, y - i * 3.4, HT, "E-OPISY", "OPIS-WB" if name == "ID" else "OPIS-W")
            xx += w
        y -= n * 3.4 + 0.6
        sh.ln((x0, y + 2.2), (x0 + sum(w for _, w in cols), y + 2.2), "E-RAMKA-CIENKA")
    y -= 4.0
    sh.t("Założenia (do weryfikacji z DTR wybranych urządzeń — U4):", x0, y, 2.8, "E-OPISY", "OPIS-B")
    y -= 4.6
    for s in ["Falownik W10: odstępy boki 300 mm, góra 500 mm, dół 500 mm, przód 1000 mm; rozłącznik DC przy falowniku (T09 osobny kanał PV DC).",
              "BESS LFP 15–20 kWh: stos modułów 650 × 1500 × 300 na posadzce, boki 300 mm, przód 1000 mm, ≥ 1 m od stanowiska EV, czujka DET01.",
              "Strefa dostępu: 70 cm przed obudowami i urządzeniami, 100 cm przed RG / RG-E; drzwi RACK otwierane na 90°.",
              "Wysokość pomieszczeń przyjęta 2,70 m; wymiary urządzeń PC i zasobnika wg PB / projektu IS; przejścia T01 pod stropem h 2450.",
              "Kolektor sond SOL i przyłącze wody (wnęka w narożniku płd.-wsch.) — obrysy rezerwowe [rev2]; liczba pętli i układ armatury wg projektu IS i projektu robót geologicznych; rury solanki i wody nie przechodzą nad obudowami elektrycznymi."]:
        for i, ln in enumerate(L.wrap(s, HT, 372, "OPIS-W")):
            sh.t(("• " if i == 0 else "   ") + ln, x0, y, HT, "E-OPISY", "OPIS-W")
            y -= 3.4
        y -= 0.6
    y -= 3.0
    sh.t("Pojemność obudów wg E14 rev2 (1 rząd = 1 grupa, rezerwa ≥ 20 %):", x0, y, 2.8, "E-OPISY", "OPIS-B")
    y -= 4.6
    for bid in ("RG-E", "RG-A", "R-AUT", "RPral", "RP1"):
        d = E14.get(bid)
        if not d:
            continue
        s = (f"{bid}: {d['rows']} rzędów × 24 mod. (rev1: {d['rows_rev1']}) — obudowa rev2 {d['dims']}"
             + (f", {d['fields']} pola" if d.get("fields", 1) > 1 else "") + f", pole ≈ {d['need_mm']} mm — mieści"
             + ("" if d['dims'] == d['dims_rev1'] else f" (rev1: {d['dims_rev1']})"))
        for i, ln in enumerate(L.wrap(s, HT, 372, "OPIS-W")):
            sh.t(("• " if i == 0 else "   ") + ln, x0, y, HT, "E-OPISY", "OPIS-W")
            y -= 3.4
    if var == 2:
        for i, ln in enumerate(L.wrap("• Wariant 2: RG = RG-E + RG-A + R-AUT (bez rzędu wejściowego R-AUT) → 25 rzędów → 2 pola × 13 rzędów + LZ2 (≈ 2175 mm) w szafie wolnostojącej 1100 × 2200 × 500, aparaty na wys. 0,3–1,95 m.",
                                      HT, 372, "OPIS-W")):
            sh.t(("" if i == 0 else "   ") + ln, x0, y, HT, "E-OPISY", "OPIS-W")
            y -= 3.4
    return y


def bottom_lists(sh, var):
    x0, y = 25.0, 124.0
    sh.t("Kolizje usunięte — przyjęte rozwiązania (oznaczenia K na rzucie)", x0, y, 3.0, "E-OPISY", "OPIS-B")
    y -= 5.2
    for kid, _, s in CONFL[var]:
        lines_ = L.wrap(s, HT, 600, "OPIS-W")
        text(sh.msp, kid, sh.m(x0, y), HT * S, "E15-KOLIZJE", "OPIS-B")
        for i, ln in enumerate(lines_):
            sh.t(ln, x0 + 9, y - i * 3.4, HT, "E-OPISY", "OPIS-W")
        y -= 3.4 * len(lines_) + 0.8
    y -= 2.0
    for s in ["Rysunek przed decyzją (zlecenie rev2, sekcja B): lokalizacja rozdzielnic nie jest zatwierdzona — wybór wariantu należy do inwestora; architektura bez zmian, obudowy zamawiać po wyborze. Oba warianty są kompletne i bez kolizji. Rekomendacja projektanta: wariant 1 (RG przy falowniku, BESS i wejściu WLZ — zgodnie z D14).",
              "Na rzutach E02–E07 pokazano wariant 1 w układzie z tego arkusza: RG-E x 1780–2780 z GSU pod spodem, RG-A x 2830–3580, W10 (4130; −6515), R-AUT 1100 mm, SATEL y −8300…−8700, GN32 i MAN02 przeniesione, pion (2920; −8800), LS01 i CO01 rozsunięte [rev2]."]:
        for i, ln in enumerate(L.wrap(s, HT, 610, "OPIS-W")):
            text(sh.msp, ("• " if i == 0 else "   ") + ln, sh.m(x0, y), HT * S, "E-OPISY", "OPIS-W", color=RED)
            y -= 3.4
    return y


def legend(sh):
    x0, y = 660.0, 126.0
    sh.t("Legenda", x0, y, 3.0, "E-OPISY", "OPIS-B")
    y -= 5.0
    items = [("E-ROZDZIELNICE", "rect_h", "obudowa rozdzielnicy / szafy (kreskowanie)"), ("E15-URZ", "rect", "urządzenie (PC, zasobnik, zmiękczacz)"),
             ("E15-STREFY", "rect", "strefa dostępu 70 / 100 cm"), ("E15-DTR", "rect", "odstępy wg DTR (falownik, BESS)"),
             ("E15-TRASY", "line", "korytko T01, przepusty EI 60, P04"), ("E15-RURY", "line", "rury: solanka → PC, woda → zmiękczacz ZM — przebieg orientacyjny wg IS [rev2]"),
             ("E15-KOLIZJE", "circ", "kolizja usunięta K — rozwiązanie w liście obok")]
    for layer, kind, desc in items:
        if kind.startswith("rect"):
            sh.rc(x0, y - 0.6, x0 + 8, y + 2.4, layer)
        elif kind == "line":
            sh.ln((x0, y + 0.9), (x0 + 8, y + 0.9), layer)
        else:
            sh.msp.add_circle(sh.m(x0 + 4, y + 0.9), 1.6 * S, dxfattribs={"layer": layer})
        sh.t(desc, x0 + 11, y, HT, "E-OPISY", "OPIS-W")
        y -= 5.0


def build(var):
    doc, msp, rooms, walls = plans.load_base(0)
    clip_base(msp)
    lay(doc, "E15-URZ", 7)
    lay(doc, "E15-STREFY", 140, "DASHED", 18)
    lay(doc, "E15-DTR", 6, "DASHED2", 18)
    lay(doc, "E15-TRASY", 30, "Continuous", 35)
    lay(doc, "E15-KOLIZJE", 1, "Continuous", 35)
    lay(doc, "E15-WYM", 8, "Continuous", 13)
    lay(doc, "E15-ELEW", 7, "Continuous", 25)
    lay(doc, "E15-RURY", 5, "DASHED", 25)
    code = f"E15.{var}"
    title = ("Pom. 1.14 i ściana garażu — rzut 1:20 + elewacje ścian, wariant 1" if var == 1 else
             "Pom. 1.14 i ściana garażu — rzut 1:20 + elewacje ścian, wariant 2")
    sub = ("Wariant 1 (rev1): RG-E i RG-A w garażu 1.15, R-AUT w 1.14 • wymiary rzeczywiste [mm] • rysunek przed decyzją — nie zamawiać obudów [rev2]" if var == 1 else
           "Wariant 2 (z koordynacji): jedna RG w 1.14, w garażu tylko falownik W10 i BESS • wymiary rzeczywiste [mm] • rysunek przed decyzją — nie zamawiać obudów [rev2]")
    sh = Sheet(msp, "A1", S, (X0, Y0), code, title, sub)
    placer = Placer(bounds=(*sh.m(21, 12), *sh.m(831, 566)))
    tb = sh.tb
    placer.add_obstacle(*sh.m(tb[0] - 2, tb[1]), *sh.m(tb[2], tb[3] + 2))
    els = variant1() if var == 1 else variant2()
    ytab = side_tables(sh, els, var)
    placer.add_obstacle(*sh.m(450, ytab - 1.0), *sh.m(831, 566))  # tabele po prawej
    ELEV["E"]["py"] = min(300.0, ytab - 3.0 - (ROOM_H / S + 1.2 + 2.8))
    placer.add_obstacle(*sh.m(20, 12), *sh.m(650, 128))        # listy na dole
    placer.add_obstacle(*sh.m(655, 88), *sh.m(831, 130))       # legenda
    for seg in plans.base_segments(msp):
        placer.add_segment(*seg, pad=0.1 * S)
    # ramka rzutu
    rect(msp, XMIN, YMIN, XMAX, YMAX, "E-RAMKA-CIENKA")
    text(msp, "Rzut 1:20 — pom. 1.14 i pas garażu 1.15 przy ścianie południowej", (XMIN, YMAX + 1.0 * S), 2.8 * S, "E-OPISY", "OPIS-WB")
    draw_konfl(msp, placer, var)
    draw_plan(msp, placer, els, var)
    placer.add_obstacle(XMIN, YMIN, XMAX, YMAX + 3.0 * S)    # rzut zamknięty — opisy elewacji poza nim
    tasks = []
    INSIDE.clear()
    armatura_blok(sh, placer, els)
    for code_e in ("A", "C", "B", "D", "E"):
        tasks += draw_elev(msp, placer, code_e, els, var)
    outside = []
    for lab, r, col, pref in INSIDE:
        if not place_inside(msp, placer, lab, r, col):
            outside.append((lab, r, col, pref))
    for lab, r, col, pref in INSIDE:
        placer.add_obstacle(*r)
    for lab, r, col, pref in outside:
        x1, y1, x2, y2 = r
        put_block(msp, placer, lab, (x1 + x2) / 2, (y1 + y2) / 2, max(x2 - x1, y2 - y1) / 2 * 0.9, color=col, prefer=pref)
    for args, kw in tasks:
        put_block(msp, placer, *args, **kw)
    bottom_lists(sh, var)
    legend(sh)
    fn = L.OUT / f"{code}.dxf"
    doc.saveas(str(fn))
    return fn, sh.window


if __name__ == "__main__":
    wf = L.OUT / "windows.json"
    res = json.loads(wf.read_text()) if wf.exists() else {}
    for v in (1, 2):
        fn, win = build(v)
        res[fn.stem] = {"dxf": str(fn), "window": win, "paper": "A1", "scale": 20}
        print(fn.name)
    wf.write_text(json.dumps(res, indent=1))
