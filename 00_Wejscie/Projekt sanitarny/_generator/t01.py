# -*- coding: utf-8 -*-
"""T-01: maszynownia 1.14 — rzut 1:20 i widoki ścian (A2), koordynacja z PW elektryki rev2 (E15, wariant 1)."""
import sanlib as L

S = 20.0
ROOM = [(160, -7020), (840, -7020), (840, -6940), (1660, -6940), (1660, -7020), (3580, -7020), (3580, -8820),
        (2480, -8820), (2480, -9420), (160, -9420), (160, -7020)]
# (id, opis, plan (x1,y1,x2,y2) albo ("c", x, y, d), ściana, h1, h2, warstwa, branża)
ITEMS = [
    ("PC", "pompa ciepła solanka–woda 12 kW, 600×620×1500", (2960, -7620, 3580, -7020), "N", 0, 1500, "S-URZ", "S"),
    ("PCS", "moduł chłodzenia pasywnego", (2980, -7090, 3560, -7020), "N", 1650, 2250, "S-URZ", "S"),
    ("BUF", "bufor/sprzęgło 100 l Ø450", ("c", 3355, -7850, 450), "E", 900, 1900, "S-URZ", "S"),
    ("P1", "grupa pompowa obiegu CO + separator", (3130, -8090, 3580, -7990), "E", 300, 800, "S-URZ", "S"),
    ("ZAS", "zasobnik CWU 400 l Ø700", ("c", 3225, -8445, 700), "E", 0, 1950, "S-URZ", "S"),
    ("R-W", "rozdział ZW/CWU/CYR, mieszacz 55 °C, pompa cyrk. (GN30)", (2500, -8820, 2860, -8740), "S", 300, 1000, "S-URZ", "S"),
    ("NW-CO", "naczynie wzbiorcze CO 25 l (nad CO01)", ("c", 2290, -7170, 280), "N", 1400, 1900, "S-URZ", "S"),
    ("NW-CWU", "naczynie CWU 25 l przepływowe (nad CO01)", ("c", 2590, -7170, 280), "N", 1400, 1900, "S-URZ", "S"),
    ("CO01", "rozdzielacz CO01 (6 obw.) w szafce", (2125, -7130, 2675, -7020), "N", 350, 1050, "S-URZ", "S"),
    ("ZM", "zmiękczacz kolumnowy z by-passem", (1730, -7530, 2060, -7030), "N", 0, 1100, "S-URZ", "S"),
    ("SOL", "kolektor sond 3 obw. (rotametry, zawory)", (1380, -9420, 1980, -9220), "S", 350, 900, "S-URZ", "S"),
    ("NW-S", "naczynie solanki 25 l + zawór bezp. 3 bar + napełnianie", (1430, -9420, 1930, -9320), "S", 1200, 1850, "S-URZ", "S"),
    ("WODA", "zestaw wodomierzowy: zawór, filtr, WM, EA, reduktor, W7", (2330, -9400, 2480, -8840), "E2", 250, 1500, "S-URZ", "S"),
    ("WP2", "wpust podłogowy Ø50 + lejek zaworów bezp.", ("c", 2000, -8600, 200), None, 0, 0, "S-KAN", "S"),
    ("OGR", "linia ogrodowa: zawór, EA, odpowietrzenie, spust", (2200, -9420, 2330, -9340), "S", 300, 700, "S-WZ-OGR", "S"),
    ("R-AUT", "R-AUT (elektryka)", (140, -8130, 390, -7030), "W", 400, 1850, "S-ELEKTR", "E"),
    ("SATEL", "SATEL (elektryka)", (140, -8700, 260, -8300), "W", 1500, 1900, "S-ELEKTR", "E"),
    ("RACK", "RACK 22U (elektryka)", (140, -9400, 740, -8800), "W", 0, 1100, "S-ELEKTR", "E"),
    ("LS01", "listwa LS01 (elektryka)", (2700, -7080, 2920, -7020), "N", 1150, 1240, "S-ELEKTR", "E"),
    ("LEP", "LEP 1.14 (elektryka)", (450, -7060, 750, -7020), "N", 300, 380, "S-ELEKTR", "E"),
]
ZONES = [("strefa obsługi PC 800", (2160, -7620, 2960, -7020)), ("strefa przed rozdzielnicami 700", (390, -8800, 1090, -7030)),
         ("skrzydło drzwi RACK", (740, -9400, 1340, -8800))]
DOOR = (840, 1660)


def rect_of(it):
    r = it[2]
    if r[0] == "c":
        _, x, y, d = r
        return (x - d / 2, y - d / 2, x + d / 2, y + d / 2)
    return r


def build():
    doc = L.new_doc()
    msp = doc.modelspace()
    X0, Y0 = -400.0, -9800.0 - 300 * S
    sh = L.Sheet(msp, "A2", S, (X0 - 22 * S, Y0), "T-01", "Maszynownia 1.14 — rzut 1:20 i widoki ścian",
                 subtitle="Pompa ciepła, CWU 400 l, bufor, kolektor sond, przyłącze wody, zmiękczacz, rozdzielacz CO01; koordynacja z E15 (PW elektryki rev2, wariant 1)",
                 scale_txt="1:20")
    P = lambda px, py: sh.m(px, py)
    # ---- rzut: przesunięcie modelu tak, by (160,-9420) → papier (40, 255)
    ox, oy = sh.m(40, 255)
    dx, dy = ox - 160, oy - (-9420)
    T = lambda p: (p[0] + dx, p[1] + dy)
    L.pline(msp, [T(p) for p in ROOM], "S-RAMKA", lineweight=70)
    L.line(msp, T((DOOR[0], -6940)), T((DOOR[1], -6940)), "S-RAMKA", color=8)
    sh.t("Rzut 1:20 (h — wysokości montażu od posadzki [mm])", 40, 386, 3.0, "S-OPISY", "OPIS-B")
    placer = L.Placer(bounds=(*sh.m(22, 245), *sh.m(212, 383)), cell=400.0)
    for nm, (x1, y1, x2, y2) in ZONES:
        e = L.rect(msp, *T((x1, y1)), *T((x2, y2)), "S-URZ-ZAKR")
        msp.add_text(nm, height=1.6 * S, dxfattribs={"layer": "S-URZ-ZAKR", "style": "OPIS"}).set_placement(T(((x1 + x2) / 2 - 300, (y1 + y2) / 2)))
    for it in ITEMS:
        x1, y1, x2, y2 = rect_of(it)
        if it[2][0] == "c":
            msp.add_circle(T((it[2][1], it[2][2])), it[2][3] / 2, dxfattribs={"layer": it[6], "lineweight": 35})
        else:
            L.rect(msp, *T((x1, y1)), *T((x2, y2)), it[6], lineweight=35)
        placer.add_obstacle(*T((x1, y1)), *T((x2, y2)))
    for it in ITEMS:
        x1, y1, x2, y2 = rect_of(it)
        cx, cy = T(((x1 + x2) / 2, (y1 + y2) / 2))
        L.put_lines(msp, placer, [it[0]], cx, cy, 60, S, h=2.0, bold_first=True, prefer=[(0, 1), (0, -1), (1, 0), (-1, 0)])
    # rury przez ścianę (wyjście do 1.13 / pionu S1) i wejścia z gruntu
    for xy, nm in (((3580, -8700), "wyjście: c.o. 2×26 → CO02 i S1, ZW/CWU/CYR → S1 i gałąź wsch."),
                   ((1700, -9420), "wejście 6 × PE 40 solanki (pod zamurowanym otworem)"),
                   ((2440, -8920), "wejście wody PE 40 z gruntu"), ((160, -8900), "")):
        if nm:
            msp.add_circle(T(xy), 60, dxfattribs={"layer": "S-SOL" if "solanki" in nm else "S-CO-Z"})
            L.put_lines(msp, placer, [nm], *T(xy), 80, S, h=1.7, bold_first=False, prefer=[(1, -1), (0, -1)])
    # ---- widoki ścian
    def elev(px, py, title, items, axis, x_from, x_to, walllen_mm, flip=False):
        """axis: współrzędna pozioma ('x' lub 'y'); flip: odwrócenie kierunku."""
        W = abs(x_to - x_from)
        bx, by = sh.m(px, py)
        L.rect(msp, bx, by, bx + W, by + 2800, "S-RAMKA", lineweight=50)
        sh.t(title, px, py + 2800 / S + 3, 2.6, "S-OPISY", "OPIS-B")
        pl = L.Placer(bounds=(bx - 5 * S, by - 25 * S, bx + W + 60 * S, by + 2800 + 2 * S), cell=300.0)
        for it in items:
            x1, y1, x2, y2 = rect_of(it)
            a, b = (x1, x2) if axis == "x" else (y1, y2)
            u1, u2 = (a - x_from, b - x_from) if not flip else (x_from - b, x_from - a)
            if it[2][0] == "c" and axis == "y":
                pass
            if it[5] <= it[4]:
                continue
            L.rect(msp, bx + u1, by + it[4], bx + u2, by + it[5], it[6], lineweight=35)
            pl.add_obstacle(bx + u1, by + it[4], bx + u2, by + it[5])
        for it in items:
            x1, y1, x2, y2 = rect_of(it)
            a, b = (x1, x2) if axis == "x" else (y1, y2)
            u1, u2 = (a - x_from, b - x_from) if not flip else (x_from - b, x_from - a)
            if it[5] <= it[4]:
                continue
            L.put_lines(msp, pl, [it[0], f"h {it[4]}–{it[5]}"], bx + (u1 + u2) / 2, by + (it[4] + it[5]) / 2, 40, S, h=1.8,
                        prefer=[(0, 1), (0, -1), (1, 0)])
        for h in (0, 1000, 2000, 2800):
            sh.t(f"{h}", px - 4.5, py + h / S - 0.8, 1.4, "S-OPISY", align="RIGHT") if px > 30 else sh.t(f"{h}", px + 1, py + h / S + 0.4, 1.4, "S-OPISY")
    elev(220, 250, "Widok A — ściana północna (od środka 1.14)", [i for i in ITEMS if i[3] == "N"], "x", 160, 3580, 3420)
    elev(25, 95, "Widok B — ściany południowe (od środka; od lewej: wnęka płd.-wsch., ściana płd.)",
         [i for i in ITEMS if i[3] in ("S",)], "x", 3580, 160, 3420, flip=True)
    elev(220, 95, "Widok C — ściana wsch. wnęki", [i for i in ITEMS if i[3] == "E"], "y", -7020, -8820, 1800, flip=True)
    elev(330, 95, "Widok D — ściana E14b (przyłącze)", [i for i in ITEMS if i[3] == "E2"], "y", -8840, -9420, 580, flip=True)
    # ---- tabela urządzeń
    x0, y = 410.0, 392.0
    sh.t("Wykaz urządzeń i elementów 1.14", x0, y, 2.8, "S-OPISY", "OPIS-B")
    y -= 3
    import co_plans as CP
    rows = [[i[0], i[1][:58], f"{i[4]}–{i[5]}" if i[5] > i[4] else "posadzka", "IS" if i[7] == "S" else "E (rev2)"] for i in ITEMS]
    y = CP.table(sh, x0, y, [("ID", 15), ("Opis", 112), ("h [mm]", 22), ("branża", 22)], rows, h=1.9) - 4
    notes = [
        "Rozmieszczenie elektryki wg E15.1 (wariant 1, rev2). Przy wyborze wariantu 2 (RG w 1.14) — aktualizacja T-01 przed zamówieniem urządzeń.",
        "Strefy obsługi: przed PC 800 mm, przed rozdzielnicami 700 mm, skrzydło RACK 90° — bez składowania. Zasobnik z anodą tytanową (brak wymogu wolnej przestrzeni nad zasobnikiem).",
        "Rurociągi pod stropem (h ≥ 2200): solanka w izolacji kauczukowej paroszczelnej 19 mm, c.o./CWU w izolacji wg WT; ≥ 1 m od rozdzielnic nie prowadzić nad R-AUT, SATEL i RACK.",
        "Zawory bezpieczeństwa (CO 2,5 bar, solanka 3 bar, CWU 6 bar) z odprowadzeniem do lejka nad WP2; solanka — wylot do kanistra (glikol nie do kanalizacji).",
        "Czujnik zalania ZA06/ZA08 przy WP2 i SOL; zawór W7 w zestawie wodomierzowym (SATEL).",
        "Przejścia przez strop i ściany: tuleje z uszczelnieniem; przejścia przez ścianę fundamentową — szczelne przepusty systemowe (woda gruntowa).",
    ]
    for n in notes:
        y = sh.para("• " + n, x0, y, 1.9, 172, "S-OPISY") - 0.8
    out = L.OUT / "T-01.dxf"
    doc.saveas(out)
    print("zapisano", out, sh.window)


if __name__ == "__main__":
    build()
