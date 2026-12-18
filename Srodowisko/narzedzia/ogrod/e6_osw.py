# -*- coding: utf-8 -*-
"""E6 — oświetlenie ogrodu warstwami: wejście (LED liniowe), dojścia, taras, drzewa, trawy, szklarnia jak lampion.
Zasady inwestora (2026-12-11): żadnych słupków na trawniku, bez kinkietów na garażu i przy wejściu, drzewa podświetlone,
słupki „z wyczuciem”. Wszystko 2700 K i ciepłej, ściemniane, 24 V SELV w ogrodzie. Obliczenia i kontrole na geometrii e6.
Rev. E (uwagi inwestora): światło roślin rozłożone równo po widocznym obwodzie ogrodu (nie skupione przy tarasach) — funkcja ring();
bez reflektorów przy ślepej ścianie sypialni (graby G6–G9 usunięte); front: aleja przy dojściu, świdośliwa na tle ściany garażu.
Rev. F (kreski inwestora): bez punktów w chodniku przy garażu (OG4.1–3) — zamiast nich 3 grzybki w rabacie zach. (OG6); kinkiety: 2 na ścianie
wsch. (EL4, EL5), 1 na lamelach tarasu głównego (EL3), 1 między salonem a sypialnią (EL1); EL2 usunięty.
Rev. G: oprawy przestawione do nowych grup roślin i hierarchia: 1. gaj brzozowy i świdośliwa Lamarcka (450 lm), 2. graby i 'Limelight' (300/200 lm),
3. trawy i grzybki (150 lm); grab F3, kosodrzewiny i żywopłot celowo ciemne."""
import math

from shapely.geometry import Point, LineString, box

import e6 as G

LINES = [  # id, odcinki [mm], h [mm], lm/m, W/m, opis, obwód
    ("LB", [((480, G.Y_GN - 50), (5980, G.Y_GN - 50))], 2280, 700, 9.6, "profil LED w nadprożu nad bramą garażową (w podcięciu, niewidoczny z ulicy), świeci w dół na drewno bramy i podjazd", "RG-Q42"),
    ("LW", [((G.X_GE + 60, G.Y_WN + 120), (G.X_WE - 60, G.Y_WN + 120))], 2300, 500, 7.0, "profil LED w podsufitce wnęki wejściowej, 12 cm od ściany: muska drewniane lamele i drzwi", "RG-Q42"),
    ("PG1", [((-1260, G.Y_PN - 110), (G.X_SW - 50, G.Y_PN - 110)), ((-1260, G.Y_S + 110), (G.X_SW - 50, G.Y_S + 110))], 2550, 400, 5.0, "LED w belkach pergoli (płn. i płd.), ściemnialny", "RG-Q07"),
    ("GIR", [((-1200, -17600), (2500, -17000), (5700, -17600), (8700, -17000))], 2450, 60, 1.2, "girlanda 2200 K na haczykach w belkach: scena Przyjęcie", "RG-Q07"),
    ("SZK", [((18300, -27950), (21500, -27950))], 2100, 300, 4.0, "LED w kalenicy szklarni: szklarnia świeci jak lampion w tle ogrodu", "SL4"),
]
PTS = []


def add(id_, grp, kind, xy, h, lm, W, note, circ, beam=None, az=None, el=None, tree=None, ip="IP67"):
    PTS.append(dict(id=id_, grp=grp, kind=kind, xy=(round(xy[0]), round(xy[1])), h=h, lm=lm, W=W, note=note, circ=circ, beam=beam, az=az, el=el, tree=tree, ip=ip))


for i, xy in enumerate(G.OG1_XY, 1):
    add(f"OG1.{i}", "OG1", "niski słupek h 0,60 z daszkiem, światło tylko w dół", xy, 600, 200, 4, "przy dojściu, w paśmie śmiałka (wolne koło 0,5 m)", "RG-Q42", ip="IP65")
add("OG4.4", "OG4", "punkt w płycie chodnika Ø 60, emisja boczna", (-560, -12000), 0, 40, 1, "koniec chodnika, przy rabacie kuchennej i wejściu na taras", "RG-Q42", beam=None)
for i, xy in enumerate(G.OG6_XY, 1):
    add(f"OG6.{i}", "OG6", "grzybek h 0,50 na skraju rabaty, światło tylko w dół", xy, 500, 250, 4, "rabata zach. między hortensjami: oświetla rośliny, daje orientację na chodniku", "RG-Q42", ip="IP65")
for id_, xy, why in (("EL1", (13250, G.Y_S2), "lamele między wyjściem z salonu i z sypialni; rev. I: 0,31 m na zach. od osi ściany SW18 (KT-10)"), ("EL3", (5080, G.Y_JS), "lamele tarasu głównego między drzwiami kuchni a HS jadalni, nad gniazdem GN-T"),
                     ("EL4", (G.X_E2, -7000), "ściana wsch. między oknami 1.04 i 1.05"), ("EL5", (G.X_E2, -10500), "ściana wsch. między oknami 1.05 i 1.06, nad jednostką AC-Z")):
    add(id_, "ELW" if id_ in ("EL4", "EL5") else "EL", "mały kinkiet-tuba, światło tylko w dół", xy, 2150 if id_ != "EL3" else 2000, 300, 5, why, "RG-Q42", ip="IP54")
for i, (x, az) in enumerate([(2560, 0.0), (5640, 180.0)], 1):
    add(f"PG2.{i}", "PG2", "reflektor nastawny w belce między modułami, 36°", (x, -16500), 2550, 500, 6, "na blat stołu, z boku: nie świeci w oczy siedzącym", "RG-Q07", beam=36.0, az=az, el=-48.0, ip="IP65")

_T = {t: (c, p) for c, p, t in G.TREES}
_K = {}


def _up(tid, lamp, beam, lm, W, circ, el=76.0):
    p = _T[tid][1] if tid in _T else _K[tid]
    nm = {"B": "brzoza", "G": "grab kolumnowy", "F": "grab kolumnowy", "A": "świdośliwa"}[tid[0]]
    n = sum(q["grp"] == "OG3" for q in PTS) + 1
    add(f"OG3.{n}", "OG3", f"reflektor na szpilce {beam:.0f}° z osłoną i kratką", lamp, 100, lm, W, f"{nm} {tid}", circ, beam=beam,
        az=math.degrees(math.atan2(p[1] - lamp[1], p[0] - lamp[0])), el=el, tree=tid)


def _off(tid, dx, dy):
    p = _T[tid][1] if tid in _T else _K[tid]
    return (p[0] + dx, p[1] + dy)


# drzewa w ogrodzie: 3 brzozy (reflektory w rabacie, nie na korze placu), co drugi grab przy tarasie (G3, G5 — dalej od siedzisk niż G2, G4)
for tid, dx, dy in (("B1", 60, 640), ("B2", 640, 60), ("B3", 640, 80)):
    _up(tid, _off(tid, dx, dy), 36.0, 450, 6, "SL2")
for tid in ("G3", "G5"):
    _up(tid, _off(tid, 300, -620), 24.0, 300, 4, "SL3", el=80.0)
# front: graby po obu stronach furtki (F1, F2), świdośliwa na dziedzińcu (cień korony na ścianie garażu), soliter na trawniku (najmocniejszy akcent)
_up("F1", _off("F1", 600, -450), 24.0, 300, 4, "RG-Q42", el=78.0)
_up("F2", _off("F2", 0, -650), 24.0, 300, 4, "RG-Q42", el=78.0)
_up("A1", _off("A1", 600, -650), 24.0, 300, 4, "RG-Q42", el=74.0)
_up("A2", _off("A2", -550, 150), 36.0, 450, 6, "RG-Q42", el=78.0)
# grupy hortensji i traw: lampa z boku grupy, wiązka wzdłuż rabaty — żywopłot zostaje ciemnym tłem
GRASS = [(G._W(2480, -21750), 250.0, 62.0, 200, "SL3", "hortensje i miskant w poszerzonej rabacie zach. (widok z jacuzzi)"),
         (G._S(5700, 2050), 340.0, 50.0, 150, "SL2", "miskant w rabacie płd."),
         (G._S(8420, 1900), 0.0, 45.0, 200, "SL2", "'Limelight' — grupa w osi salonu, od zach."), (G._S(12420, 2150), 180.0, 45.0, 200, "SL4", "'Limelight' — grupa w osi salonu, od wsch."),
         (G._E(1350, -17980), 95.0, 50.0, 150, "SL4", "hortensje i kosodrzewina w rabacie wsch., przed winoroślą"), (G._E(1000, -20420), 290.0, 40.0, 150, "SL4", "szpaler winorośli, światło wzdłuż rzędu; widok z salonu i sypialni")]
for i, (xy, az, el, lm, c, why) in enumerate(GRASS, 1):
    add(f"OG2.{i}", "OG2", "mały reflektor na szpilce 36°, wiązka wzdłuż rabaty", xy, 100, lm, 3, why, c, beam=36.0, az=az, el=el)
for i, (xy, (why, c)) in enumerate(zip(G.OG5_XY, [("rabata przed oknem kuchni", "SL3"), ("plac zabaw / palenisko, od brzóz", "SL2"),
                                                ("plac zabaw / palenisko, od rabaty płd.", "SL2")]), 1):
    add(f"OG5.{i}", "OG5", "grzybek h 0,50 na skraju rabaty, światło tylko w dół", xy, 500, 150, 3, why, c, ip="IP65")


def ring(views=(("salon (HS O5)", (11480, G.Y_S2)), ("stół pod pergolą", (4100, -15600)))):
    """Rozkład świateł roślin widzianych z domu i tarasu: azymuty punktów (drzewa i trawy w ogrodzie, grzybki, szklarnia) i odstępy
    kątowe między sąsiednimi — miara „równo po całym ogrodzie”. Rev. D: z salonu luki do 60° po stronie wsch.-płd. i skupienie przy tarasach."""
    feats = [(l["id"], _T[l["tree"]][1] if l["grp"] == "OG3" else l["xy"]) for l in PTS
             if l["grp"] in ("OG2", "OG3", "OG5") and (l["tree"] or "B")[0] in "BG"] + [("SZK", (19900, -27950))]
    out = []
    for nm, v in views:
        a = sorted((math.degrees(math.atan2(p[1] - v[1], p[0] - v[0])) % 360, i) for i, p in feats if p[1] < -17000 or p[0] < 0)
        out.append((nm, a, [b_[0] - a_[0] for a_, b_ in zip(a[:-1], a[1:])]))
    return out


GROUPS = {  # grupa sterowana: (nazwa, elementy)
    "LB": ("LED nad bramą garażową", ["LB"]), "LW": ("LED we wnęce wejściowej", ["LW"]), "DOJ": ("dojście i chodnik", ["OG1", "OG4", "OG6"]),
    "EL": ("kinkiety od ogrodu", ["EL"]), "ELW": ("kinkiety na ścianie wsch.", ["ELW"]), "PG1": ("LED pergoli", ["PG1"]), "PG2": ("reflektory stołu", ["PG2"]), "GIR": ("girlanda", ["GIR"]),
    "DRO": ("drzewa w ogrodzie", ["OG3 brzozy, graby"]), "DRF": ("graby i świdośliwy od frontu", ["OG3 graby F, świdośliwy"]), "TRA": ("hortensje, trawy i grzybki", ["OG2", "OG5"]), "SZK": ("szklarnia", ["SZK"])}
SCENES = [  # nazwa, kiedy, {grupa: %}
    ("Zmierzch", "codziennie od zmierzchu do 22:30", dict(LB=20, LW=40, DOJ=40, ELW=20, DRO=30, DRF=40, TRA=30, SZK=25)),
    ("Powrót", "ruch na podjeździe / otwarcie bramy, 3 min", dict(LB=60, LW=100, DOJ=100, ELW=40, DRF=40)),
    ("Kolacja", "przycisk na tarasie", dict(LW=20, EL=20, PG1=15, PG2=40, DRO=50, TRA=40, SZK=30)),
    ("Jacuzzi", "przycisk / pilot", dict(PG1=5, DRO=60, TRA=50, SZK=25)),
    ("Przyjęcie", "przycisk na tarasie", dict(LW=40, DOJ=60, EL=40, ELW=30, PG1=30, PG2=50, GIR=100, DRO=100, DRF=60, TRA=80, SZK=60)),
    ("Film / wieczór w salonie", "razem ze scenami salonu: bez „czarnego lustra” w szybach", dict(PG1=5, DRO=45, TRA=40, SZK=30)),
    ("Noc", "22:30–świt: ciemno, dojścia tylko na ruch (40 %, 2 min)", dict()),
]
VIEWERS = [  # punkty widza: okna domu, siedzący na tarasie i w jacuzzi, palenisko, okna sąsiadów (parter 1,6 m, piętro 4,5 m, 4 m za granicą)
    ("salon (HS O5)", (11480, -17600), 1600), ("jadalnia (HS O6)", (7320, -13500), 1600), ("kuchnia (O1)", (2430, -10970), 1600),
    ("sypialnia (O4)", (15210, -17600), 1600), ("łazienka / 1.06", (18100, -12240), 1600), ("okna piętra od ogrodu", (13000, -17600), 4600),
    ("okna piętra od zach.", (2000, -9000), 4600), ("siedzący w jacuzzi", G.TUB_C, 800),
    ("kanapa", (8300, -16550), 1100), ("stół", (4100, -15600), 1200), ("palenisko (później)", G.FIRE_C, 900),
    ("sąsiad zach.", (G.xW(-13000) - 4000, -13000), 1600), ("sąsiad zach. piętro", (G.xW(-13000) - 4000, -13000), 4500),
    ("sąsiad płd.", (8000, G.yS(8000) - 4000), 1600), ("sąsiad płd. piętro", (8000, G.yS(8000) - 4000), 4500),
    ("sąsiad wsch.", (G.xE(-15000) + 5500, -15000), 1600), ("sąsiad wsch. piętro", (G.xE(-15000) + 5500, -15000), 4500),
    ("sąsiad zach. przy gaju", (G.xW(-30000) - 4000, -30000), 1600), ("sąsiad zach. przy gaju, piętro", (G.xW(-30000) - 4000, -30000), 4500),
    ("sąsiad wsch. przy szklarni", (G.xE(-31000) + 5500, -31000), 1600), ("sąsiad wsch. przy winorośli", (G.xE(-21000) + 4000, -21000), 1600), ("sąsiad wsch. przy winorośli, piętro", (G.xE(-21000) + 4000, -21000), 4500), ("przechodzień na ulicy", (13000, G.YN + 2500), 1600),
    ("podest wejściowy", (10675, -3000), 1600), ("dojście przy furtce", (10675, 6500), 1600), ("dojście przy ławce", (10675, -800), 1600), ("siedzący na ławce", (12600, -825), 1150),
    ("okno pokoju 1.04", (15150, G.Y_104), 1600)]


def glare():
    """Zapas kąta między krawędzią wiązki a okiem widza; wymagane ≥ 15° (z kratką plaster miodu)."""
    rows = []
    for l in PTS:
        if l["beam"] is None or l["grp"] not in ("OG3", "OG2"):
            continue
        az, el, half = math.radians(l["az"]), math.radians(l["el"]), l["beam"] / 2
        ax = (math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el))
        worst = (999, "")
        for nm, v, h in VIEWERS:
            d = (v[0] - l["xy"][0], v[1] - l["xy"][1], h - l["h"])
            n = math.sqrt(sum(c * c for c in d))
            ang = math.degrees(math.acos(max(-1, min(1, sum(a * b / n for a, b in zip(ax, d))))))
            if ang - half < worst[0]:
                worst = (ang - half, nm)
        rows.append((l["id"], l["note"], worst[1], worst[0], worst[0] >= 15.0))
    return rows


def lamps_not_on_lawn():
    hard, beds, hedges, lawn = G.surfaces()
    return [l["id"] for l in PTS if lawn.buffer(-30).contains(Point(l["xy"]))]


def line_E(lid, pts, n=200):
    """Natężenie poziome [lx] od linii LED (lambert, w dół) w punktach na nawierzchni (100 %)."""
    L = next(l for l in LINES if l[0] == lid)
    out = []
    for px, py in pts:
        e = 0.0
        for seg in L[1]:
            for a, b in zip(seg[:-1], seg[1:]):
                ln = math.dist(a, b) / 1000
                for k in range(n):
                    t = (k + .5) / n
                    d = math.hypot(a[0] + (b[0] - a[0]) * t - px, a[1] + (b[1] - a[1]) * t - py) / 1000
                    h = L[2] / 1000
                    r2 = d * d + h * h
                    e += (L[3] * ln / n / math.pi) * (h * h / r2) / r2
        out.append(e)
    return out


def calc():
    """Kontrolne obliczenia natężenia (wartości przy ściemnieniu sceny)."""
    grid = lambda x0, x1, y0, y1, s=400: [(x, y) for x in range(int(x0), int(x1), s) for y in range(int(y0), int(y1), s)]
    avg = lambda v: sum(v) / len(v)
    rows = []
    e = avg(line_E("LB", grid(600, 5900, 500, 3000)))
    rows.append(("podjazd 3 m przed bramą garażową (LB)", "20–50 lx przy Powrocie", f"{e * .6:.0f} lx przy Powrocie, {e * .2:.0f} lx o zmierzchu", 20 <= e * .6 <= 50))
    e = avg(line_E("LW", grid(9900, 11450, -4400, -3300, 250)))
    rows.append(("podest przed drzwiami wejściowymi (LW)", "50–150 lx przy Powrocie", f"{e:.0f} lx przy Powrocie, {e * .4:.0f} lx o zmierzchu", 50 <= e <= 150))
    # stół: dwa reflektory 500 lm, 36°
    I = 500 * 0.75 / (2 * math.pi * (1 - math.cos(math.radians(18))))
    h, d = 2.55 - 0.75, 1.54
    e = 2 * I * h / (h * h + d * d) ** 1.5
    rows.append(("blat stołu na tarasie (PG2)", "100–200 lx przy Kolacji", f"{e * .4:.0f} lx przy Kolacji (do {e:.0f} lx)", 100 <= e * .4 <= 200))
    e = avg(line_E("PG1", grid(2600, 5600, -17000, -15000)))
    rows.append(("taras pod pergolą (PG1)", "10–20 lx nastrojowo", f"{e * .15:.0f} lx przy Kolacji (do {e:.0f} lx do sprzątania)", 10 <= e * .15 <= 30))
    # słupek z daszkiem: strumień użyteczny 60 % na kole r = 1,6 m
    e = 200 * 0.6 / (math.pi * 1.6 ** 2)
    rows.append(("dojście przy słupku OG1 (koło r 1,6 m)", "≥ 5 lx", f"{e * .4:.0f} lx o zmierzchu, {e:.0f} lx przy Powrocie", e * .4 >= 5))
    # grzybek w rabacie zach.: 250 lm, 60 % na kole r 2,2 m; chodnik przy garażu (oś x −0,92) jest ok. 3 m od lampy — liczone z kąta i odległości (Lambert z daszkiem 70°)
    ep = []
    for y in range(-9000, -1000, 500):
        e = 0.0
        for q in G.OG6_XY:
            d, h = math.dist((-1200, y), q) / 1000, 0.45
            e += 250 / math.pi * (h / math.hypot(d, h)) ** 2 / (d * d + h * h)
        ep.append(e)
    e0 = 250 * 0.6 / (math.pi * 1.2 ** 2)
    rows.append(("rabata zach. i skraj trawnika przy grzybku OG6 (r 1,2 m)", "≥ 5 lx", f"{e0 * .4:.0f} lx o zmierzchu, {e0:.0f} lx przy Powrocie", e0 * .4 >= 5))
    rows.append(("chodnik przy garażu z grzybków OG6", "tylko orientacja", "ok. " + f"{sum(ep) / len(ep):.1f} lx przy 100 %".replace(".", ","), True))
    # kinkiet w dół, stożek ok. 60°
    e = 300 * 0.8 / (math.pi * (2.15 * math.tan(math.radians(30))) ** 2)
    rows.append(("pas przy ścianie wsch. pod kinkietem EL4, EL5", "≥ 5 lx", f"{e * .2:.0f} lx o zmierzchu, {e * .4:.0f} lx przy Powrocie", e * .2 >= 5))
    for nm, lm, beam, off, hh in (("pień i korona brzozy na 3 m (OG3)", 450, 36, 0.9, 3.0), ("grab kolumnowy na 3 m (OG3)", 300, 24, 0.68, 3.0)):
        I = lm * 0.7 / (2 * math.pi * (1 - math.cos(math.radians(beam / 2))))
        e = I * off / (off * off + hh * hh) ** 1.5
        rows.append((nm, "10–50 lx pionowo", f"{e * .5:.0f} lx przy Kolacji, {e:.0f} lx przy Przyjęciu", 10 <= e * .5 <= 50))
    return rows


def power():
    g = {}
    for l in PTS:
        g[l["grp"]] = g.get(l["grp"], 0) + l["W"]
    for lid, segs, h, lmm, wm, d, c in LINES:
        L_ = sum(math.dist(a, b) for s in segs for a, b in zip(s[:-1], s[1:])) / 1000
        g[lid] = round(L_ * wm, 1)
    return g


def group_power():
    pw = power()
    br = sum(l["W"] for l in PTS if l["grp"] == "OG3" and l["tree"][0] in "BG")     # DRF = graby F + świdośliwy
    return {"LB": pw["LB"], "LW": pw["LW"], "DOJ": pw["OG1"] + pw["OG4"] + pw["OG6"], "EL": pw["EL"], "ELW": pw["ELW"], "PG1": pw["PG1"], "PG2": pw["PG2"], "GIR": pw["GIR"],
            "DRO": br, "DRF": pw["OG3"] - br, "TRA": pw["OG2"] + pw["OG5"], "SZK": pw["SZK"]}


# ---------------------------------------------------------------- sterowanie i zasilanie 24 V wg standardu domu (rev. I: PWM; rev. J: reguła D2)
# Standard domu (Specyfikacja elektryki v1, decyzja D2 — reguła hybrydowa A/B/C; katalog SH-BONEIO-PWM, elektryka_sh.yaml):
#   A — LED ściemniany blisko rozdzielnicy: moduł PWM i zasilacz 24 V w rozdzielnicy, kabel 24 V ≤ 3×2,5 mm² i Δu ≤ 3 %;
#   B — LED wł./wył.: 230 V z przekaźnika + zasilacz przy LED w miejscu dostępnym;
#   C — LED ściemniany daleko (Δu > 3 % na 3×2,5 mm²) albo z dostępnym miejscem przy oprawach: sygnał PWM z modułu w rozdzielnicy
#       po Cat.6 do wzmacniacza (repeatera) + zasilacz lokalny; 230 V do zasilacza z przekaźnika.
# Rev. I miała wszystkie zasilacze w RG i kable 24 V do 47 m (YDY 3×6, YKY 4×4) — niezgodne z D2. Rev. J: słupki SL2–SL4 i pergola = C,
# oprawy przy domu, front i rabata zach. = A. Moduły i kanały PWM bez zmian (sterowanie lokalne L1 zostaje w RG).
PWM = {  # grupa sterowana: (moduł, kanał, obwód 230 V zasilacza głównej części grupy)
    "LB": ("RG/PWM1", "CH1", "RG-Q42"), "LW": ("RG/PWM1", "CH2", "RG-Q42"), "DOJ": ("RG/PWM1", "CH3", "RG-Q42"),
    "DRF": ("RG/PWM1", "CH4", "RG-Q42"), "ELW": ("RG/PWM1", "CH5", "RG-Q42"),
    "PG1": ("RG/PWM2", "CH1", "RG-Q12"), "PG2": ("RG/PWM2", "CH2", "RG-Q12"), "EL": ("RG/PWM2", "CH3", "RG-Q42"),
    "GIR": ("RG/PWM2", "CH4", "RG-Q12"),
    "DRO": ("RG/PWM3", "CH1", "RG-Q12"), "TRA": ("RG/PWM3", "CH2", "RG-Q12"), "SZK": ("RG/PWM3", "CH3", "RG-Q12")}
KANALY_MODULU, KANALY_MAX = 8, 5                 # boneIO ESP Dimmer LED gen2: 8 kanałów; ≤ 5 zajętych = rezerwa ≥ 37,5 % (zasada domu ≥ 30 %)
PRAD_STRONA = 10.0                               # A — 2 × 10 A 24 V DC na moduł (katalog SH-BONEIO-PWM): kanały 1–4 i 5–8
KLAWISZ = dict(id="KL-T", xy=(4620, G.Y_JS), h=1100, wejscia="RG/PWM2.IN1–IN4",
               opis="klawisz 4-polowy na filarze między O7 i O6, na lewo od GN-T: Kolacja, Jacuzzi, Przyjęcie, wyłącz; bez LAN steruje kanałami RG/PWM2 (L1)")
RHO = 0.0185                                     # Ω·mm²/m — ta sama stała co w obliczeniach domu (obliczenia_pt2.py)
DU_MAX = 3.0                                     # % — oświetlenie ≤ 3 % (normy.md, PN-HD 60364-5-52 zał. G), od zasilacza 24 V do najdalszej oprawy
S_MAX_A = 2.5                                    # mm² — D2: kabel 24 V z rozdzielnicy najwyżej 3×2,5; więcej = zasilacz lokalny (C)
PRZEKROJE = (1.5, 2.5)                           # kable 24 V i odejścia do opraw — bez grubych przewodów (decyzja inwestora 2026-12-18)
RG_XY = (2280, -6520)                            # środek rozdzielnicy RG (budynek.yaml: box 1,78…2,78 × −6,645…−6,395)
OBC_LZ = 0.6                                     # obciążenie zasilacza lokalnego w zamkniętej obudowie na zewnątrz (założenie, derating)
PRZEKAZNIK_LZ = "RG/IO1.DO05"                    # 230 V (RG-Q12) do zasilaczy lokalnych ogrodu — wł., gdy świeci którakolwiek ich grupa (jak LZ-S/LZ-J w domu)


def _w_domu(p, pion=5.0):
    """Długość kabla w budynku od RG do przepustu / oprawy: odległość w osiach × 1,2 + piony (założenie: 2 × 2,5 m)."""
    return (abs(p[0] - RG_XY[0]) + abs(p[1] - RG_XY[1])) / 1000 * 1.2 + pion


def _po_trasie(nazwa, do=None):
    ls = LineString(G.CABLES[nazwa])
    return (ls.length if do is None else ls.project(Point(do))) / 1000


_DO_SL2 = _w_domu(G.CABLES["K-Z"][0], 3.0) + _po_trasie("K-Z", (-2700, -6500)) + _po_trasie("K-P", (4000, -20300)) + _po_trasie("K-SL2")
_DO_SL3 = _w_domu(G.CABLES["K-SL3"][0], 3.0) + _po_trasie("K-SL3")
_DO_SL4 = _w_domu(G.CABLES["K-Z"][0], 3.0) + _po_trasie("K-Z", (-2700, -6500)) + _po_trasie("K-P")
FEED = {  # A — kabel 24 V z zasilacza ZAS-G1 w RG: (długość [m], koniec, rodzaj kabla, opis trasy)
    "K24-ZACH": (_w_domu(G.CABLES["K-Z"][0], 3.0) + _po_trasie("K-Z", (-2700, -5600)) + _po_trasie("K-OG6"), G.CABLES["K-OG6"][-1], "YKY", "RG → przepust K-Z → K-OG6 → rabata zach. (x −3,90)"),
    "K24-F": (_w_domu(G.CABLES["K-F"][0]) + _po_trasie("K-F", (11700, -1900)), (11700, -1900), "YKY", "RG → przez dom do przepustu K-F we wnęce → K-F, K-F2, K-F3 (front)"),
    "K24-EL1": (_w_domu((13250, G.Y_S2)), (13250, G.Y_S2), "YDY", "RG → przez dom do kinkietu EL1 (ściana płd. salonu)"),
    "K24-ELW": (_w_domu((G.X_E2, -8750)), (G.X_E2, -8750), "YDY", "RG → przez dom do ściany wsch. (EL4, EL5)"),
    "K24-LB": (_w_domu((3230, G.Y_GN - 50), 3.0), (3230, G.Y_GN - 50), "YDY", "RG → garaż → środek profilu LB w nadprożu bramy"),
    "K24-LW": (_w_domu((10760, G.Y_WN + 120)), (10760, G.Y_WN + 120), "YDY", "RG → przez dom → środek profilu LW w podsufitce wnęki"),
}
LZ = {  # C — zasilacz lokalny IP67 + wzmacniacz PWM przy oprawach: (miejsce, punkt, sygnał Cat.6 z RG [m], kabel 230 V, opis)
    "LZ-SL2": ("słupek SL2", G.SLUPKI["SL2"]["xy"], _DO_SL2, "w kablu słupka: RG-Q12 przez przekaźnik + RG-Q14 gniazda (YKY 5×2,5)", "w komorze słupka nad gniazdami, dostęp przez drzwiczki"),
    "LZ-SL3": ("słupek SL3", G.SLUPKI["SL3"]["xy"], _DO_SL3, "w kablu słupka: RG-Q12 przez przekaźnik + RG-Q14 gniazda (YKY 5×2,5); jacuzzi osobno RG-Q06", "w komorze słupka nad gniazdami"),
    "LZ-SL4": ("słupek SL4", G.SLUPKI["SL4"]["xy"], _DO_SL4, "w kablu słupka: RG-Q12 przez przekaźnik + RG-Q14 gniazda i szklarnia (YKY 5×4)", "w komorze słupka nad gniazdami"),
    "LZ-PG": ("puszka przy W19 pod belką pergoli", G.W19, _w_domu(G.W19), "YDY 3×1,5 z RG-Q12 przez przekaźnik, przez przepust W19", "IP65, h 2,45 pod belką przy W19 — dostęp z drabiny"),
}


def ctrl(l):
    """Grupa sterowana oprawy (e6_osw.GROUPS): DOJ = OG1 + OG4 + OG6, DRO = brzozy i graby zach., DRF = graby F i świdośliwy, TRA = OG2 + OG5."""
    g = l["grp"]
    if g in ("OG1", "OG4", "OG6"):
        return "DOJ"
    if g == "OG3":
        return "DRO" if l["tree"][0] in "BG" else "DRF"
    if g in ("OG2", "OG5"):
        return "TRA"
    return g


def feeder(l):
    """Skąd oprawa dostaje 24 V: kabel z RG (K24-…, grupa A) albo zasilacz lokalny (LZ-…, grupa C)."""
    if l["circ"] in ("SL2", "SL3", "SL4"):
        return "LZ-" + l["circ"]
    return {"OG1": "K24-F", "OG6": "K24-ZACH", "OG4": "LZ-SL3", "ELW": "K24-ELW", "PG2": "LZ-PG"}.get(l["grp"]) or \
        {"EL1": "K24-EL1", "EL3": "LZ-PG"}.get(l["id"]) or ("K24-F" if l["grp"] == "OG3" else None)


LINE_FEED = {"LB": "K24-LB", "LW": "K24-LW", "PG1": "LZ-PG", "GIR": "LZ-PG", "SZK": "LZ-SL4"}
for _l in PTS:
    _g = ctrl(_l)
    _l["ster"] = f"{PWM[_g][0]}.{PWM[_g][1]}"
    _l["kabel"] = feeder(_l)
    _l["obw230"] = "RG-Q12" if _l["kabel"].startswith("LZ") else "RG-Q42"
    _l["cct"], _l["cri"] = (2700, 90)            # standard domu: strefa dzienna 2700–3000 K, CRI ≥ 90 (skill oświetlenie, E4B)
LINE_CCT = {"GIR": 2200}                          # girlanda dekoracyjna 2200 K (scena Przyjęcie) — jak dim-to-warm w domu (do 1800 K)


def _koniec(k):
    return FEED[k][1] if k in FEED else LZ[k][1]


def odbiorniki():
    """[(id, grupa sterowana, kabel / zasilacz lokalny, W, punkt zasilenia)] — oprawy punktowe i odcinki linii LED (zasilone w punkcie najbliższym źródła)."""
    out = [(l["id"], ctrl(l), l["kabel"], l["W"], l["xy"]) for l in PTS]
    for lid, segs, h, lmm, wm, d, c in LINES:
        end = _koniec(LINE_FEED[lid])
        for sg in segs:
            ls = LineString(sg)
            q = ls.interpolate(ls.project(Point(end)))
            out.append((lid, lid, LINE_FEED[lid], round(ls.length / 1000 * wm, 1), (q.x, q.y)))
    return out


def _du(L_, I, S, ls, end, S_od):
    """Spadek [%] od zasilacza do najdalszej oprawy: kabel L_ o przekroju S (wspólny + i kanał na pełny prąd — ostrożnie) + odejście
    do oprawy 2 × S_od o długości 1,25 × odległość."""
    return max((2 * L_ * I * RHO / S + 2 * math.dist(o[4], end) / 1000 * 1.25 * (o[3] / 24) * RHO / S_od) / 24 * 100 for o in ls)


def zasilanie_24v():
    """Kable 24 V (A) i zasilacze lokalne (C) z kontrolą reguły D2. Dla C podany też spadek, gdyby zasilić z RG kablem 3×2,5 (uzasadnienie)."""
    rows = []
    od = odbiorniki()
    for k in list(FEED) + list(LZ):
        ls = [o for o in od if o[2] == k]
        if not ls:
            continue
        I = sum(o[3] for o in ls) / 24
        gr = sorted({o[1] for o in ls}, key=list(PWM).index)
        kan = [f"{PWM[g][0]}.{PWM[g][1]}" for g in gr]
        if k in FEED:
            L_, end, typ, opis = FEED[k]
            war = [(S, S_od) for S in PRZEKROJE for S_od in PRZEKROJE if _du(L_, I, S, ls, end, S_od) <= DU_MAX]
            S, S_od = min(war, key=lambda w: (w[0], w[1])) if war else (S_MAX_A, PRZEKROJE[-1])
            du = _du(L_, I, S, ls, end, S_od)
            zyl = next(z for z in (3, 4, 5, 7) if z >= len(gr) + 1 + (1 if typ == "YKY" else 0))
            rows.append(dict(kabel=k, D2="A", opis=opis, grupy=gr, kanaly=kan, W=round(sum(o[3] for o in ls), 1), I=I, L=L_, S=S,
                             przewod=f"{typ} {zyl}×{str(S).replace('.0', '').replace('.', ',')}", du=du, du_rg=du, ok=bool(war) and S <= S_MAX_A, n=len(ls)))
        else:
            miejsce, end, L_sig, k230, opis = LZ[k]
            S_od = next((q for q in PRZEKROJE if _du(0, 0, 1, ls, end, q) <= DU_MAX), PRZEKROJE[-1])
            du = _du(0, 0, 1, ls, end, S_od)
            du_rg = _du(L_sig, I, S_MAX_A, ls, end, PRZEKROJE[-1])           # gdyby z RG kablem 3×2,5 (rev. I)
            rows.append(dict(kabel=k, D2="C", opis=f"{miejsce}: {opis}", grupy=gr, kanaly=kan, W=round(sum(o[3] for o in ls), 1), I=I, L=L_sig, S=S_od,
                             przewod=f"sygnał Cat.6 z RG ok. {L_sig:.0f} m; 230 V {k230}; odejścia 2×{str(S_od).replace('.0', '').replace('.', ',')}",
                             du=du, du_rg=du_rg, ok=du <= DU_MAX, n=len(ls)))
    return rows


def zasilacze():
    """Zasilacze 24 V DC: ZAS-G1 na szynie DIN w RG (grupa A, obciążenie ≤ 80 %) i lokalne IP67 (grupa C, obciążenie ≤ 60 % — założenie: zamknięta
    obudowa słupka / puszki na zewnątrz, latem do ok. 60 °C, obniżenie mocy wg karty zasilacza). Model do wyboru."""
    out = []
    zr = zasilanie_24v()
    W_A = sum(r["W"] for r in zr if r["D2"] == "A")
    Pn = next(p for p in (60, 100, 120, 240, 320, 480) if p * 0.8 >= W_A)
    out.append(dict(zasilacz="ZAS-G1", miejsce="RG-A (DIN)", obwod="RG-Q42", modul="RG/PWM1–3 (wejścia zasilania)", grupy=sorted({g for r in zr if r["D2"] == "A" for g in r["grupy"]}, key=list(PWM).index),
                    W=round(W_A, 1), Pn=Pn, obc=W_A / Pn * 100, D2="A"))
    for r in zr:
        if r["D2"] == "C":
            Pn = next(p for p in (40, 60, 100, 150, 185, 240, 320) if p * OBC_LZ >= r["W"])
            out.append(dict(zasilacz=r["kabel"], miejsce=LZ[r["kabel"]][0], obwod="RG-Q12", modul=f"wzmacniacz PWM {len(r['kanaly'])} kan. ← " + ", ".join(r["kanaly"]),
                            grupy=r["grupy"], W=r["W"], Pn=Pn, obc=r["W"] / Pn * 100, D2="C"))
    return out


def moduly_pwm():
    """Moduły PWM: zajęte kanały (≤ 5 z 8), prąd stron 1–4 i 5–8 (≤ 10 A) — liczony z opraw zasilanych z RG (A); kanały do wzmacniaczy C niosą tylko sygnał."""
    od = [o for o in odbiorniki() if o[2] in FEED]
    out = []
    for m in sorted({v[0] for v in PWM.values()}):
        ch = {g: v[1] for g, v in PWM.items() if v[0] == m}
        strony = [sum(o[3] / 24 for o in od if o[1] in ch and (int(ch[o[1]][2:]) <= 4) == (s == 0)) for s in (0, 1)]
        out.append(dict(modul=m, kanaly=ch, zajete=len(ch), rez=(KANALY_MODULU - len(ch)) / KANALY_MODULU * 100, I=strony,
                        ok=len(ch) <= KANALY_MAX and max(strony) <= PRAD_STRONA))
    return out


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("opraw", len(PTS), "linii", len(LINES), "moc", power(), group_power())
    print("na trawniku:", lamps_not_on_lawn())
    for nm, a, g in ring():
        print("z", nm, len(a), "punktów, odstępy kątowe", [round(x) for x in g])
    for r in glare():
        print(r)
    for r in calc():
        print(r)
    for r in zasilanie_24v():
        print(r["D2"], r["kabel"], r["przewod"], f"{r['L']:.1f} m", f"{r['I']:.2f} A", f"ΔU {r['du']:.2f} %", f"(z RG 3×2,5: {r['du_rg']:.2f} %)", r["kanaly"], r["ok"])
    for r in zasilacze():
        print("zasilacz", r)
    for r in moduly_pwm():
        print("moduł", r)
    gp = group_power()
    for n, w, d in SCENES:
        print(n, round(sum(gp[k] * v / 100 for k, v in d.items()), 1), "W")
