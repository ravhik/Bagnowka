# -*- coding: utf-8 -*-
"""Biblioteka generatora rysunków koncepcji wnętrz i ogrodu Bagnówka (ezdxf -> DXF -> CADCraft DWG/PDF).
Kopia biblioteki PW IS (Projekt sanitarny/_generator/sanlib.py) z własnymi warstwami i tabelką.
Wzorowana na bibliotece projektu elektrycznego (bglib.py, rev2): te same zasady tekstu, ramek i
rozmieszczania etykiet. Jednostki: rzuty w mm modelu (układ osi 1/A), schematy 1:1 w mm papieru."""
import json
import math
import re
from pathlib import Path

import ezdxf
from ezdxf.enums import TextEntityAlignment

GEN = Path(__file__).parent
OUT = GEN.parents[1] / "_build" / "ogrod" / "out"   # = src.OUT (bufor ignorowany przez Git)
OUT.mkdir(parents=True, exist_ok=True)

REV = "E0"
DATE = "2026-12-10"
PROJECT = "Dom jednorodzinny Bagnówka"
ADDRESS = "dz. nr 21/27, obręb 0015, Białystok"
INVESTOR = "Emilia i Rafał Dutkiewicz"
BRANZA = "Architektura wnętrz, oświetlenie, architektura krajobrazu"
STADIUM = "Stadium: KONCEPCJA • etap E0 inwentaryzacja • stan 2026-12-10"

# ---------------------------------------------------------------- warstwy
# nazwa: (ACI, linetype, lineweight [1/100 mm], opis)
SPEC_LAYERS = {
    "S-CO-Z": (1, "Continuous", 35, "C.o. — zasilanie"),
    "S-CO-P": (5, "DASHED2", 35, "C.o. — powrót"),
    "S-PETLE": (6, "Continuous", 18, "Pętle ogrzewania/chłodzenia płaszczyznowego"),
    "S-PETLE-Z": (1, "Continuous", 18, "Pętle — doprowadzenia zasilanie"),
    "S-PETLE-P": (5, "Continuous", 18, "Pętle — doprowadzenia powrót"),
    "S-SOL": (150, "Continuous", 35, "Solanka (dolne źródło)"),
    "S-WZ": (3, "Continuous", 35, "Woda zimna"),
    "S-WZ-OGR": (94, "DASHED2", 35, "Woda zimna niezmiękczona — linia ogrodowa"),
    "S-CWU": (1, "Continuous", 35, "Ciepła woda użytkowa"),
    "S-CYR": (6, "DASHED2", 25, "Cyrkulacja CWU"),
    "S-KAN": (34, "Continuous", 50, "Kanalizacja sanitarna"),
    "S-KAN-POD": (34, "DASHED", 50, "Kanalizacja pod posadzką / w gruncie"),
    "S-KAN-WENT": (34, "DOT", 25, "Kanalizacja — wentylacja pionów"),
    "S-DESZCZ": (94, "DASHED", 35, "Kanalizacja deszczowa"),
    "S-WENT-N": (5, "Continuous", 35, "Wentylacja — nawiew"),
    "S-WENT-W": (30, "Continuous", 35, "Wentylacja — wywiew"),
    "S-WENT-CZ": (3, "Continuous", 50, "Wentylacja — powietrze zewnętrzne (czerpnia)"),
    "S-WENT-WY": (34, "Continuous", 50, "Wentylacja — wyrzut"),
    "S-WENT-OK": (6, "Continuous", 50, "Okap — wywiew i nawiew kompensacyjny"),
    "S-URZ": (7, "Continuous", 35, "Urządzenia"),
    "S-URZ-ZAKR": (8, "DASHED", 18, "Strefy obsługi / gabaryty rezerwowe"),
    "S-ARMATURA": (7, "Continuous", 25, "Armatura"),
    "S-ELEKTR": (142, "DASHED2", 18, "Koordynacja z elektryką (rev2)"),
    "S-KONSTR": (8, "PHANTOM", 25, "Koordynacja z konstrukcją (podciągi, przepusty)"),
    "S-TEREN": (8, "Continuous", 18, "Plan terenu — podkład"),
    "S-OPISY": (7, "Continuous", 18, "Opisy"),
    "S-WYMIARY": (7, "Continuous", 13, "Wymiary"),
    "S-RAMKA": (7, "Continuous", 35, "Ramka i tabelka rysunkowa"),
    "S-RAMKA-CIENKA": (7, "Continuous", 13, "Linie pomocnicze ramki/tabel"),
    # schematy
    "S-SCH": (7, "Continuous", 25, "Schemat — elementy"),
    "S-SCH-OPIS": (7, "Continuous", 18, "Schemat — opisy"),
    "S-SCH-STER": (142, "DASHED2", 18, "Schemat — sygnały sterownicze"),
    "S-TABELA": (7, "Continuous", 13, "Tabele"),
    # --- koncepcja wnętrz (W-*)
    "W-SCIANY-NOSNE": (1, "Continuous", 35, "Ściany nośne (SN1/SN2, żelbet) — wypełnienie"),
    "W-SCIANY-DZIAL": (2, "Continuous", 25, "Ściany działowe (SD) — wypełnienie"),
    "W-SCIANY-ZEWN": (8, "Continuous", 25, "Ściany zewnętrzne"),
    "W-OTWORY": (5, "Continuous", 25, "Okna i drzwi — opisy"),
    "W-POM": (7, "Continuous", 18, "Pomieszczenia — numery, powierzchnie, wysokości"),
    "W-STALE": (6, "Continuous", 35, "Elementy stałe (piony, rozdzielnice, urządzenia, komin)"),
    "W-PODCIAGI": (8, "PHANTOM", 25, "Podciągi i belki (PW konstrukcji)"),
    "W-WENT": (4, "Continuous", 18, "Nawiewniki i wywiewniki (PW IS)"),
    "W-PRZYBORY": (3, "Continuous", 18, "Przybory sanitarne (PW IS)"),
    "W-ELEKTR": (142, "Continuous", 13, "Punkty elektryki rev2 (koordynacja)"),
    "W-ANALIZA": (30, "DASHED2", 25, "Analizy E0 (zrzut, sauna, ściana TV, strefy wysokości)"),
    "W-SKOS": (8, "DASHED", 18, "Linie wysokości pod skosem (h = 1,20 / 1,90 / 2,10 m)"),
}
# kolory do wydruku PDF (czytelne na białym papierze)
PRINT_COLOR = {"S-SOL": 150, "S-WZ": 94, "S-WZ-OGR": 94, "S-WENT-W": 30, "S-ELEKTR": 142}

BASE_GRAY = (150, 150, 150)
BASE_GRAY_LIGHT = (195, 195, 195)

FONT = "arial.ttf"
FONT_B = "arialbd.ttf"


def setup_doc(doc):
    """Warstwy, style tekstu, rodzaje linii."""
    for name, pattern in (("DASHED", [10.0, 6.0, -4.0]), ("DASHED2", [5.0, 3.0, -2.0]),
                          ("PHANTOM", [25.0, 12.5, -2.5, 2.5, -2.5, 2.5, -2.5]),
                          ("DOT", [2.0, 0.0, -2.0]), ("CENTER", [20.0, 12.5, -2.5, 2.5, -2.5])):
        if name not in doc.linetypes:
            doc.linetypes.add(name, pattern=pattern, description=name)
    for name, (aci, lt, lw, desc) in SPEC_LAYERS.items():
        if name not in doc.layers:
            lay = doc.layers.add(name, color=aci, linetype=lt, lineweight=lw)
            lay.description = desc
    for name, font in (("OPIS", FONT), ("OPIS-B", FONT_B)):
        if name not in doc.styles:
            doc.styles.add(name, font=font)
    doc.header["$LTSCALE"] = 1.0
    doc.header["$PSLTSCALE"] = 0
    doc.header["$INSUNITS"] = 4  # mm
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LWDISPLAY"] = 1
    return doc


def new_doc():
    doc = ezdxf.new("R2018", setup=False)
    setup_doc(doc)
    return doc


# ---------------------------------------------------------------- tekst
PSEUDO = {"OPIS": ("OPIS", 1.0), "OPIS-B": ("OPIS-B", 1.0), "OPIS-W": ("OPIS", 0.85),
          "OPIS-WB": ("OPIS-B", 0.85), "OPIS-N": ("OPIS", 0.78), "OPIS-NB": ("OPIS-B", 0.78)}


# rev. K: pismo na wydruku ≥ 1,8 mm (standard.yaml). Arkusze gęste drukowane 2 × większe (A0, skala 1:50 zamiast 1:100); na pozostałych najmniejsze napisy podniesione do 1,8 mm.
DRUK_A0 = ("E6-01", "E6-02", "E6-03", "E6-04", "E6-05", "E6-06", "E6-07", "E6-13")
_PISMO = {"S": 0.0}                       # skala arkusza, na którym obowiązuje podnoszenie pisma (0 — bez zmian)


def hmin(h):
    """Wysokość pisma nie mniejsza niż 1,8 mm na papierze; h w mm papieru (< 10) albo w jednostkach modelu."""
    s = _PISMO["S"]
    return h if not s else max(h, 1.8 if h < 10 else 1.8 * s)


def druk(number, paper, scale_txt):
    """(format, skala) wydruku: arkusze z DRUK_A0 mają geometrię A2 powiększoną 2 ×."""
    if number not in DRUK_A0:
        return paper, scale_txt
    return "A0", scale_txt                # skalę w napisach przelicza text()


def text(msp, s, pos, h, layer="S-OPISY", style="OPIS", align="LEFT", rot=0.0, color=None):
    h = hmin(h)
    if _PISMO.get("A0"):                   # wydruk 2 × większy: „1:50” w napisie to na papierze 1:25
        s = re.sub(r"\b1:(\d{2,3})\b", lambda m: f"1:{int(m.group(1)) / 2:g}".replace(".", ","), str(s))
    real, wf = PSEUDO.get(style, (style, 1.0))
    t = msp.add_text(s, height=h, rotation=rot, dxfattribs={"layer": layer, "style": real, "width": wf})
    al = {"LEFT": TextEntityAlignment.LEFT, "CENTER": TextEntityAlignment.CENTER,
          "RIGHT": TextEntityAlignment.RIGHT, "MIDDLE_LEFT": TextEntityAlignment.MIDDLE_LEFT,
          "MIDDLE_CENTER": TextEntityAlignment.MIDDLE_CENTER,
          "MIDDLE_RIGHT": TextEntityAlignment.MIDDLE_RIGHT, "TOP_LEFT": TextEntityAlignment.TOP_LEFT,
          "TOP_CENTER": TextEntityAlignment.TOP_CENTER, "TOP_RIGHT": TextEntityAlignment.TOP_RIGHT,
          "BOTTOM_LEFT": TextEntityAlignment.BOTTOM_LEFT, "BOTTOM_CENTER": TextEntityAlignment.BOTTOM_CENTER,
          "BOTTOM_RIGHT": TextEntityAlignment.BOTTOM_RIGHT}[align]
    t.set_placement(pos, align=al)
    if color is not None:
        t.dxf.color = color
    return t


_AR = {' ': 278, '!': 278, '"': 355, '#': 556, '$': 556, '%': 889, '&': 667, "'": 191, '(': 333, ')': 333,
       '*': 389, '+': 584, ',': 278, '-': 333, '.': 278, '/': 278, ':': 278, ';': 278, '<': 584, '=': 584,
       '>': 584, '?': 556, '@': 1015, '[': 278, ']': 278, '_': 556, '|': 260,
       'A': 667, 'B': 667, 'C': 722, 'D': 722, 'E': 667, 'F': 611, 'G': 778, 'H': 722, 'I': 278, 'J': 500,
       'K': 667, 'L': 556, 'M': 833, 'N': 722, 'O': 778, 'P': 667, 'Q': 778, 'R': 722, 'S': 667, 'T': 611,
       'U': 722, 'V': 667, 'W': 944, 'X': 667, 'Y': 667, 'Z': 611,
       'a': 556, 'b': 556, 'c': 500, 'd': 556, 'e': 556, 'f': 278, 'g': 556, 'h': 556, 'i': 222, 'j': 222,
       'k': 500, 'l': 222, 'm': 833, 'n': 556, 'o': 556, 'p': 556, 'q': 556, 'r': 333, 's': 500, 't': 278,
       'u': 556, 'v': 500, 'w': 722, 'x': 500, 'y': 500, 'z': 500,
       'ą': 556, 'ć': 500, 'ę': 556, 'ł': 222, 'ń': 556, 'ó': 556, 'ś': 500, 'ź': 500, 'ż': 500, 'Ą': 667,
       'Ć': 722, 'Ę': 667, 'Ł': 556, 'Ń': 722, 'Ó': 778, 'Ś': 667, 'Ź': 611, 'Ż': 611, '·': 278, '×': 584,
       '←': 1000, '→': 1000, '↑': 500, '↓': 500, '↕': 500, '–': 556, '—': 1000, '≥': 549, '≤': 549,
       'Ø': 778, '°': 400, 'θ': 556, '„': 333, '”': 333, '≈': 549, '↔': 1000, '•': 350, '…': 1000,
       '−': 584, 'Δ': 612, '₂': 556, '~': 584}
for _d in '0123456789':
    _AR[_d] = 556
_ARB = dict(_AR)
_ARB.update({'A': 722, 'B': 722, 'C': 722, 'D': 722, 'J': 556, 'K': 722, 'L': 611, 'b': 611, 'c': 556,
             'd': 611, 'f': 333, 'g': 611, 'h': 611, 'i': 278, 'j': 278, 'k': 556, 'l': 278, 'm': 889,
             'n': 611, 'o': 611, 'p': 611, 'q': 611, 'r': 389, 's': 556, 't': 333, 'u': 611, 'v': 556,
             'w': 778, 'x': 556, 'y': 556, 'ó': 611, 'ł': 278, 'ś': 556, ':': 333, 'ń': 611, 'ć': 556,
             'ź': 500, 'ż': 500})


def text_width(s, h, style="OPIS"):
    """Szerokość tekstu Arial w CADCraft: suma metryk [em] × 1,40 × h × współczynnik szerokości."""
    h = hmin(h)
    real, wf = PSEUDO.get(style, (style, 1.0))
    tab = _ARB if real.endswith("B") else _AR
    em = sum(tab.get(ch, 556) for ch in s) / 1000.0
    return em * 1.40 * h * wf


def mtext(msp, s, pos, h, width, layer="S-OPISY", style="OPIS", attach=1, line_spacing=1.0):
    m = msp.add_mtext(s, dxfattribs={"layer": layer, "style": PSEUDO.get(style, (style, 1))[0], "char_height": h,
                                      "width": width, "attachment_point": attach})
    m.dxf.insert = pos
    m.dxf.line_spacing_factor = line_spacing
    return m


def wrap(s, h, width, style="OPIS"):
    """Prosty podział tekstu na linie wg szerokości."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_width(trial, h, style) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def para(msp, s, x, y, h, width, layer="S-OPISY", style="OPIS", lead=1.45):
    """Akapit z ręcznym łamaniem (TEXT) - zwraca y po akapicie."""
    h = hmin(h)
    for ln in wrap(s, h, width, style):
        text(msp, ln, (x, y - h), h, layer, style, "LEFT")
        y -= h * lead
    return y


# ---------------------------------------------------------------- geometria
def rect(msp, x1, y1, x2, y2, layer, **kw):
    return msp.add_lwpolyline([(x1, y1), (x2, y1), (x2, y2), (x1, y2)], close=True,
                              dxfattribs={"layer": layer, **kw})


def line(msp, p1, p2, layer, **kw):
    return msp.add_line(p1, p2, dxfattribs={"layer": layer, **kw})


def pline(msp, pts, layer, close=False, **kw):
    return msp.add_lwpolyline(pts, close=close, dxfattribs={"layer": layer, **kw})


def solid_tri(msp, p1, p2, p3, layer, **kw):
    h = msp.add_hatch(dxfattribs={"layer": layer, **kw})
    h.paths.add_polyline_path([p1, p2, p3], is_closed=True)
    h.set_solid_fill()
    return h


def arrow(msp, p1, p2, size, layer, **kw):
    """Linia ze strzałką (grot w p2), size w jednostkach modelu."""
    line(msp, p1, p2, layer, **kw)
    ang = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    a1 = ang + math.radians(160)
    a2 = ang - math.radians(160)
    solid_tri(msp, p2, (p2[0] + size * math.cos(a1), p2[1] + size * math.sin(a1)),
              (p2[0] + size * math.cos(a2), p2[1] + size * math.sin(a2)), layer, **kw)


# ---------------------------------------------------------------- arkusze
PAPER = {"A2": (594.0, 420.0), "A3": (420.0, 297.0), "A1": (841.0, 594.0), "A4": (297.0, 210.0)}


def plural_kabel(n):
    if n == 1:
        return "1 kabel"
    if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14):
        return f"{n} kable"
    return f"{n} kabli"


class Sheet:
    """Ramka arkusza w przestrzeni modelu (skala S): punkt (px,py) papieru -> model."""

    def __init__(self, msp, paper, scale, origin, number, title, subtitle="", scale_txt=None,
                 title_w=180.0):
        self.msp, self.paper, self.S = msp, paper, scale
        self.X0, self.Y0 = origin
        self.W, self.H = PAPER[paper]
        self.number, self.title, self.subtitle = number, title, subtitle
        self.scale_txt = scale_txt or (f"1:{int(scale)}" if scale != 1 else "—")
        self.title_w = title_w
        self.draw_frame()

    def m(self, px, py):
        return (self.X0 + px * self.S, self.Y0 + py * self.S)

    def ml(self, v):
        return v * self.S

    @property
    def window(self):
        return [list(self.m(0, 0)), list(self.m(self.W, self.H))]

    def t(self, s, px, py, h, layer="S-RAMKA", style="OPIS", align="LEFT", rot=0.0):
        return text(self.msp, s, self.m(px, py), h * self.S, layer, style, align, rot)

    def para(self, s, px, py, h, width, layer="S-OPISY", style="OPIS", lead=1.45):
        y = para(self.msp, s, self.m(px, py)[0], self.m(px, py)[1], h * self.S, width * self.S,
                 layer, style, lead)
        return (y - self.Y0) / self.S

    def ln(self, p1, p2, layer="S-RAMKA", **kw):
        return line(self.msp, self.m(*p1), self.m(*p2), layer, **kw)

    def rc(self, x1, y1, x2, y2, layer="S-RAMKA", **kw):
        return rect(self.msp, *self.m(x1, y1), *self.m(x2, y2), layer, **kw)

    def draw_frame(self):
        W, H = self.W, self.H
        _PISMO["A0"] = self.number in DRUK_A0
        _PISMO["S"] = 0.0 if self.number in DRUK_A0 else self.S
        # obrys arkusza (cienka linia cięcia) i ramka (margines 20 mm z lewej)
        self.rc(0, 0, W, H, "S-RAMKA-CIENKA")
        self.rc(20, 10, W - 10, H - 10, "S-RAMKA")
        self.draw_title_block()

    def draw_title_block(self):
        W = self.W
        big = self.paper in ("A2", "A1")
        k = 1.25 if big else 1.0
        hm = 2.5 if big else 0.0
        H = lambda h: max(h * k, hm)
        tw = 175.0 if big else self.title_w
        th = 62.0 * (1.22 if big else 1.0)
        x1, y1, x2, y2 = W - 10 - tw, 10, W - 10, 10 + th
        self.tb = (x1, y1, x2, y2)
        self.rc(x1, y1, x2, y2)
        r = [y1 + 9 * th / 62, y1 + 18 * th / 62, y1 + 27 * th / 62, y1 + 40 * th / 62, y1 + 50 * th / 62]
        for y in r:
            self.ln((x1, y), (x2, y), "S-RAMKA-CIENKA")
        xm = x1 + tw * 0.5
        xs = [x1, x1 + tw * 0.34, x1 + tw * 0.50, x1 + tw * 0.68, x1 + tw * 0.86, x2]
        for x in xs[1:-1]:
            self.ln((x, y1), (x, r[0]), "S-RAMKA-CIENKA")
        fmt, skala = druk(self.number, self.paper, self.scale_txt)
        labels = [("Nr rysunku", self.number), ("Rewizja", REV), ("Skala", skala), ("Data", DATE), ("Format", fmt)]
        for (lab, val), xa in zip(labels, xs[:-1]):
            self.t(lab, xa + 1.5, r[0] - H(1.6) - 0.8, H(1.6), "S-RAMKA-CIENKA")
            self.t(val, xa + 1.5, y1 + 1.4, H(3.2 if lab == "Nr rysunku" else 2.6), "S-RAMKA", "OPIS-B")
        self.t("Tytuł rysunku", x1 + 1.5, r[1] - H(1.6) - 0.8, H(1.6), "S-RAMKA-CIENKA")
        th_t = H(2.8)
        tl = wrap(self.title, th_t, tw - 4, "OPIS-B")
        if len(tl) == 1:
            self.t(self.title, x1 + 1.5, r[0] + 1.6, th_t, "S-RAMKA", "OPIS-B")
        else:
            avail = (r[1] - r[0]) - (H(1.6) + 0.8) - 1.6
            th_t = min(H(2.4), avail / 2.3)
            tl = wrap(self.title, th_t, tw - 4, "OPIS-B")
            if len(tl) > 2:
                tl = [tl[0], " ".join(tl[1:])]
            if len(tl) == 1:
                tl = tl + [""]
            self.t(tl[0], x1 + 1.5, r[0] + 1.0 + th_t * 1.2, th_t, "S-RAMKA", "OPIS-B")
            self.t(tl[1], x1 + 1.5, r[0] + 1.0, th_t, "S-RAMKA", "OPIS-B")
        self.ln((xm, r[1]), (xm, r[2]), "S-RAMKA-CIENKA")
        hs = H(1.7)
        self.t("Projektant: ......................................", x1 + 1.5, r[2] - hs - 0.9, hs, "S-RAMKA")
        self.t("nr upr. ...................  podpis:", x1 + 1.5, r[1] + 0.9, hs, "S-RAMKA")
        self.t("Sprawdzający: ..............................", xm + 1.5, r[2] - hs - 0.9, hs, "S-RAMKA")
        self.t("nr upr. ...................  podpis:", xm + 1.5, r[1] + 0.9, hs, "S-RAMKA")
        self.t("Branża", x1 + 1.5, r[3] - H(1.6) - 0.8, H(1.6), "S-RAMKA-CIENKA")
        self.t(BRANZA, x1 + 1.5, r[3] - H(1.6) - H(2.1) - 1.6, H(2.1), "S-RAMKA", "OPIS-B")
        self.t(STADIUM, x1 + 1.5, r[2] + 0.9, H(1.5), "S-RAMKA")
        self.t("Obiekt", x1 + 1.5, r[4] - H(1.6) - 0.8, H(1.6), "S-RAMKA-CIENKA")
        self.t(PROJECT, x1 + 1.5, r[3] + 1.0, H(2.4), "S-RAMKA", "OPIS-B")
        self.t(ADDRESS, x1 + 1.5 + text_width(PROJECT, H(2.4), "OPIS-B") + 3, r[3] + 1.0, H(1.9), "S-RAMKA")
        self.t("Adres", x1 + 1.5 + text_width(PROJECT, H(2.4), "OPIS-B") + 3, r[4] - H(1.6) - 0.8, H(1.6), "S-RAMKA-CIENKA")
        self.t("Inwestor", x1 + 1.5, y2 - H(1.6) - 0.8, H(1.6), "S-RAMKA-CIENKA")
        self.t(INVESTOR, x1 + 1.5, r[4] + 1.0, H(2.6), "S-RAMKA", "OPIS-B")
        self.t("Koordynacja: PB, PW K, PW IS wyd. 0, rev2", xm, r[4] + 1.0, H(1.6), "S-RAMKA-CIENKA")
        # nagłówek arkusza (lewy górny róg)
        self.t(f"{self.number}  {self.title}", 24, self.H - 18, 5.0, "S-RAMKA", "OPIS-B")
        if self.subtitle:
            self.t(self.subtitle, 24, self.H - 24, max(2.6, hm), "S-RAMKA")


# ---------------------------------------------------------------- etykiety z unikaniem kolizji
class Placer:
    """Rozmieszcza etykiety (prostokąty) wokół punktów, unikając nakładania na teksty, symbole,
    linie przeszkód (ściany, stolarka, mostki) oraz krzyżowania odnośników z tekstami."""

    def __init__(self, bounds=None, cell=400.0):
        self.boxes = []  # (x1,y1,x2,y2)
        self.bounds = bounds
        self.cell = cell
        self.items = []
        self.grid = {}

    def _cells(self, x1, y1, x2, y2):
        c = self.cell
        gx1, gx2 = int(math.floor(x1 / c)), int(math.floor(x2 / c))
        gy1, gy2 = int(math.floor(y1 / c)), int(math.floor(y2 / c))
        if (gx2 - gx1 + 1) * (gy2 - gy1 + 1) > 40000:
            gx2, gy2 = gx1 + 199, gy1 + 199
        for gx in range(gx1, gx2 + 1):
            for gy in range(gy1, gy2 + 1):
                yield (gx, gy)

    def _add(self, kind, data, bb):
        k = len(self.items)
        self.items.append((kind, data))
        for cc in self._cells(*bb):
            self.grid.setdefault(cc, []).append(k)

    def add_obstacle(self, x1, y1, x2, y2):
        b = (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        self.boxes.append(b)
        self._add("b", b, b)

    def add_segment(self, a, b, pad=0.0):
        (ax, ay), (bx, by) = a, b
        self._add("s", (ax, ay, bx, by, pad), (min(ax, bx) - pad, min(ay, by) - pad, max(ax, bx) + pad, max(ay, by) + pad))

    def add_polyline(self, pts, pad=0.0):
        for p, q in zip(pts[:-1], pts[1:]):
            self.add_segment(p, q, pad)

    @staticmethod
    def seg_hits_box(s, b, pad=0.0):
        ax, ay, bx, by, sp = s
        p = pad + sp
        x1, y1, x2, y2 = b[0] - p, b[1] - p, b[2] + p, b[3] + p
        if x2 <= x1 or y2 <= y1:
            return False
        dx, dy = bx - ax, by - ay
        t0, t1 = 0.0, 1.0
        for pp, qq in ((-dx, ax - x1), (dx, x2 - ax), (-dy, ay - y1), (dy, y2 - ay)):
            if abs(pp) < 1e-12:
                if qq < 0:
                    return False
            else:
                t = qq / pp
                if pp < 0:
                    if t > t1:
                        return False
                    t0 = max(t0, t)
                else:
                    if t < t0:
                        return False
                    t1 = min(t1, t)
        return t0 < t1 or (t0 == t1 and dx == 0 and dy == 0)

    def free(self, b, pad=0.0, segs=True):
        x1, y1, x2, y2 = b
        if self.bounds:
            bx1, by1, bx2, by2 = self.bounds
            if x1 < bx1 or y1 < by1 or x2 > bx2 or y2 > by2:
                return False
        seen = set()
        for cc in self._cells(x1 - pad, y1 - pad, x2 + pad, y2 + pad):
            for k in self.grid.get(cc, ()):
                if k in seen:
                    continue
                seen.add(k)
                kind, d = self.items[k]
                if kind == "b":
                    a1, b1, a2, b2 = d
                    if x1 < a2 + pad and x2 > a1 - pad and y1 < b2 + pad and y2 > b1 - pad:
                        return False
                elif segs and self.seg_hits_box(d, b, pad):
                    return False
        return True

    def path_clear(self, a, b, ignore_pt=None, shrink=0.0):
        """Odcinek a→b nie przecina prostokątów (poza zawierającymi ignore_pt)."""
        (ax, ay), (bx, by) = a, b
        s = (ax, ay, bx, by, 0.0)
        seen = set()
        for cc in self._cells(min(ax, bx), min(ay, by), max(ax, bx), max(ay, by)):
            for k in self.grid.get(cc, ()):
                if k in seen:
                    continue
                seen.add(k)
                kind, d = self.items[k]
                if kind != "b":
                    continue
                if ignore_pt and d[0] <= ignore_pt[0] <= d[2] and d[1] <= ignore_pt[1] <= d[3]:
                    continue
                if self.seg_hits_box(s, d, -shrink):
                    return False
        return True

    @staticmethod
    def leader_pts(x, y, r, b):
        tx, ty = min(max(x, b[0]), b[2]), min(max(y, b[1]), b[3])
        ang = math.atan2(ty - y, tx - x)
        return (x + r * math.cos(ang), y + r * math.sin(ang)), (tx, ty)

    ANGLES = [0, 180, 90, 270, 30, 150, 210, 330, 60, 120, 240, 300]

    def _try(self, x, y, r, b, pad, need_leader, segs=True, check_leader=True):
        if not self.free(b, pad, segs):
            return False
        if need_leader:
            p0, p1 = self.leader_pts(x, y, r, b)
            if check_leader and not self.path_clear(p0, p1, ignore_pt=(x, y), shrink=min(b[3] - b[1], b[2] - b[0]) * 0.05):
                return False
            self.add_segment(p0, p1)
        self.boxes.append(b)
        self._add("b", b, b)
        return True

    def _cands(self, x, y, w, h, r, step, gap, angs, r0, r1):
        for ring in range(r0, r1):
            d = r + gap + step * ring
            for a in angs:
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                c = max(-1.0, min(1.0, ca * 1.6))
                s = max(-1.0, min(1.0, sa * 1.6))
                x1 = x + d * ca - w * (1 - c) / 2
                y1 = y + d * sa - h * (1 - s) / 2
                yield ring, (x1, y1, x1 + w, y1 + h), (ca, sa)

    def place(self, x, y, w, h, r, step, rings=40, prefer=None, pad=0.0, gap=None, leader_from=2):
        """Zwraca (box, leader_needed, kierunek). Kandydaci: kierunki × kolejne pierścienie; etapy łagodzenia
        ograniczeń: (1) pełne, (2) dalsze pierścienie, (3) dopuszczone linie podkładu, (4) bez kontroli odnośnika."""
        gap = step * 0.3 if gap is None else gap
        angs = [math.degrees(math.atan2(dy, dx)) for dx, dy in prefer] if prefer else self.ANGLES
        stages = [(angs, 0, rings, True, True), (self.ANGLES, 0, rings * 3, True, True),
                  (self.ANGLES, 0, rings * 3, False, True), (self.ANGLES, 0, rings * 6, False, True),
                  (self.ANGLES, 0, rings * 3, False, False)]
        for ang_l, r0, r1, segs, chk in stages:
            for ring, b, dirv in self._cands(x, y, w, h, r, step, gap, ang_l, r0, r1):
                need = ring >= leader_from
                if self._try(x, y, r, b, pad, need, segs, chk):
                    return b, need, dirv
        b = (x + r + gap, y - h / 2, x + r + gap + w, y + h / 2)
        self.boxes.append(b)
        self._add("b", b, b)
        print("  !! Placer: brak miejsca dla etykiety przy", round(x), round(y))
        return b, False, (1, 0)


def mask_rect(msp, b, layer="S-OPISY"):
    """Białe tło pod opisem (maskuje linie instalacji pod tekstem na wydruku)."""
    h = msp.add_hatch(dxfattribs={"layer": layer})
    h.set_solid_fill(color=7, rgb=(255, 255, 255))
    h.paths.add_polyline_path([(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], is_closed=True)
    return h


def put_lines(msp, placer, lines, x, y, r, S, h=1.8, layer="S-OPISY", bold_first=True, prefer=None, leader=True,
              color=None, step=None, styles=None, rings=50, mask=True):
    """Blok wierszy tekstu rozmieszczony przez Placer (bez nakładania); lines: lista str lub (str, h, styl)."""
    items = []
    for i, it in enumerate(lines):
        if isinstance(it, tuple):
            items.append(it)
        else:
            st = (styles[i] if styles else ("OPIS-WB" if (i == 0 and bold_first) else "OPIS-W"))
            items.append((it, h, st))
    items = [(s, hmin(hh), st) for s, hh, st in items]
    w = max(text_width(s, hh, st) for s, hh, st in items) * S + 0.6 * S
    hh_tot = sum(hh * 1.32 for _, hh, _ in items) * S + 0.3 * S
    box, need, _ = placer.place(x, y, w, hh_tot, r, step or 0.8 * S, rings=rings, gap=0.5 * S, prefer=prefer, leader_from=2)
    if mask:
        mask_rect(msp, box, layer)
    yy = box[3] - 0.15 * S
    for s, hh, st in items:
        yy -= hh * 1.32 * S
        text(msp, s, (box[0] + 0.3 * S, yy + 0.28 * hh * S), hh * S, layer, st, "LEFT", color=color)
    if need and leader:
        p0, p1 = Placer.leader_pts(x, y, r, box)
        line(msp, p0, p1, layer, lineweight=13, **({"color": color} if color else {}))
    return box


def fmt_len(v):
    return str(v).replace(".", ",")



def fmt(v, n=1):
    return f"{v:.{n}f}".replace(".", ",")


# ---------------------------------------------------------------- rev. I: warstwy wg standardu rysunków domu (Srodowisko/szablony/standard.yaml)
# Generator rysuje na warstwach roboczych (logika etykiet i kontroli qa_overlap); przy zapisie DXF warstwy dostają nazwy i właściwości ze standardu.
WARSTWY_STD = {
    "A_PODKLAD": "A-PODKLAD", "W-OGR-BUD": "A-SCIANA-WYKONCZ", "W_DET": "A-KONTUR",
    "W-OGR-NAW": "Z-NAWIERZCHNIA", "W_OGR_ROSL": "Z-ROSLINY", "W-OGR-MALA": "Z-MALA-ARCH", "W-OGR-OGRODZ": "Z-OGRODZENIE",
    "W_OGR_FAKT": "Z-FAKTURA", "W_DET_FAKT": "Z-FAKTURA", "W_OGR_WYP": "W-WYPELNIENIE", "W_DET_WYP": "W-WYPELNIENIE",
    "W-OGR-MEBLE": "W-MEBLE", "W-OGR-NUM": "W-NUMER", "W-OGR-OSW": "O-OPRAWA", "W-OGR-ELEKTR": "E-TRASA",
    "W-OGR-WODA": "S-WODKAN", "W-OGR-DESZCZ": "S-DESZCZ", "W-OGR-NAWADN": "S-NAWADNIANIE", "W-OGR-SOL": "S-SOL",
    "W-OGR-OPIS": "X-OPISY", "W-DET-OPIS": "X-OPISY", "W-DET-ODN": "X-OPISY", "S-OPISY": "X-OPISY",
    "W-OGR-WYM": "X-WYMIARY", "W-DET-WYM": "X-WYMIARY", "S-RAMKA": "X-RAMKA", "S-RAMKA-CIENKA": "X-TABELA", "S-TABELA": "X-TABELA",
}


def standaryzuj(doc):
    """Zmienia warstwy robocze na warstwy standardu (kolor ACI, grubość, rodzaj linii z standard.yaml); encje z kolorem własnym go zachowują."""
    import yaml
    std = yaml.safe_load((Path(__file__).resolve().parents[2] / "szablony" / "standard.yaml").read_text(encoding="utf-8"))
    lt = {"CONTINUOUS": "Continuous", "KRESKOWA": "DASHED", "OSIOWA": "CENTER", "KROPKOWA": "DOT"}
    uzyte = {e.dxf.layer for e in doc.entitydb.values() if e.dxf.hasattr("layer")}
    for stara, nowa in WARSTWY_STD.items():
        if stara not in uzyte and stara not in doc.layers:
            continue
        if nowa not in doc.layers:
            aci, lw, typ, opis = std["warstwy"][nowa]
            lay = doc.layers.add(nowa, color=aci, linetype=lt.get(typ, "Continuous"), lineweight=lw)
            lay.description = opis
        for e in doc.entitydb.values():
            if e.dxf.hasattr("layer") and e.dxf.layer == stara:
                e.dxf.layer = nowa
        if stara in doc.layers:
            doc.layers.remove(stara)
    for nm in [l.dxf.name for l in doc.layers]:                    # puste warstwy robocze spoza standardu nie zostają w pliku
        if nm not in std["warstwy"] and nm not in ("0", "Defpoints") and not any(e.dxf.hasattr("layer") and e.dxf.layer == nm for e in doc.entitydb.values()):
            doc.layers.remove(nm)
    return doc


def zapisz(doc, path):
    standaryzuj(doc)
    doc.saveas(str(path))
    return path
