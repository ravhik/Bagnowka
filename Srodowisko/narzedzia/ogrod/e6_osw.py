# -*- coding: utf-8 -*-
"""E6 — oświetlenie ogrodu warstwami: wejście (LED liniowe), dojścia, taras, drzewa, trawy, szklarnia jak lampion.
Zasady inwestora (2026-12-11): żadnych słupków na trawniku, bez kinkietów na garażu i przy wejściu, drzewa podświetlone,
słupki „z wyczuciem”. Wszystko 2700 K, włącz / wyłącz (rev. L). Obliczenia i kontrole na geometrii e6.
Rev. E (uwagi inwestora): światło roślin rozłożone równo po widocznym obwodzie ogrodu (nie skupione przy tarasach) — funkcja ring();
bez reflektorów przy ślepej ścianie sypialni (graby G6–G9 usunięte); front: aleja przy dojściu, świdośliwa na tle ściany garażu.
Rev. F (kreski inwestora): bez punktów w chodniku przy garażu (OG4.1–3) — zamiast nich 3 grzybki w rabacie zach. (OG6); kinkiety: 2 na ścianie
wsch. (EL4, EL5), 1 na lamelach tarasu głównego (EL3), 1 między salonem a sypialnią (EL1); EL2 usunięty.
Rev. G: oprawy przestawione do nowych grup roślin i hierarchia: 1. gaj brzozowy (450 lm), 2. graby i 'Limelight' (300/200 lm),
3. trawy i grzybki (150 lm); grab F3, kosodrzewiny i żywopłot celowo ciemne.
Rev. L (inwestor 2026-12-28, P-286): bez ściemniania — grupy włącza przekaźnik boneIO, każda oprawa ma własny zasilacz albo zasilacz stoi obok;
bez girlandy i bez opraw hortensji i traw (OG2, OG5 — zostają tylko rury pod kable, REZERWA); szklarnia zwykłą oprawą 230 V razem z drzewami.
Strumienie dobrane tak, żeby pełna moc dawała światło dawnych scen ściemnionych."""
import math

from shapely.geometry import Point, LineString, box

import e6 as G

LINES = [  # id, odcinki [mm], h [mm], lm/m, W/m, opis, obwód
    ("LB", [((480, G.Y_GN - 50), (5980, G.Y_GN - 50))], 2280, 300, 3.0, "profil LED w nadprożu nad bramą garażową (w podcięciu, niewidoczny z ulicy), świeci w dół na drewno bramy i podjazd", "RG-Q42"),
    ("LW", [((G.X_GE + 60, G.Y_WN + 120), (G.X_WE - 60, G.Y_WN + 120))], 2300, 350, 4.0, "profil LED w podsufitce wnęki wejściowej, 12 cm od ściany: muska drewniane lamele i drzwi", "RG-Q42"),
    ("PG1", [((-1260, G.Y_PN - 110), (G.X_SW - 50, G.Y_PN - 110))], 2550, 200, 2.4, "LED w belce pergoli od domu (płn.): zwykły wieczór", "RG-Q12"),
    ("PG3", [((-1260, G.Y_S + 110), (G.X_SW - 50, G.Y_S + 110))], 2550, 200, 2.4, "LED w belce pergoli od ogrodu (płd.): więcej światła, przyjęcie i sprzątanie", "RG-Q12"),
    ("SZK", [((19300, -27950), (20500, -27950))], 2100, 670, 6.7, "zwykła oprawa liniowa IP65 230 V 1,2 m, 8 W, w kalenicy szklarni", "RG-Q12"),
]
PTS = []


def add(id_, grp, kind, xy, h, lm, W, note, circ, beam=None, az=None, el=None, tree=None, ip="IP67"):
    PTS.append(dict(id=id_, grp=grp, kind=kind, xy=(round(xy[0]), round(xy[1])), h=h, lm=lm, W=W, note=note, circ=circ, beam=beam, az=az, el=el, tree=tree, ip=ip))


for i, xy in enumerate(G.OG1_XY, 1):
    add(f"OG1.{i}", "OG1", "niski słupek h 0,60 z daszkiem, światło tylko w dół", xy, 600, 120, 2, "przy dojściu, w paśmie śmiałka (wolne koło 0,5 m)", "RG-Q42", ip="IP65")
add("OG4.4", "OG4", "punkt w płycie chodnika Ø 60, emisja boczna", (-560, -12000), 0, 40, 1, "koniec chodnika, przy rabacie kuchennej i wejściu na taras", "RG-Q42", beam=None)
for i, xy in enumerate(G.OG6_XY, 1):
    add(f"OG6.{i}", "OG6", "grzybek h 0,50 na skraju rabaty, światło tylko w dół", xy, 500, 100, 2, "rabata zach. między hortensjami: oświetla rośliny, daje orientację na chodniku", "RG-Q42", ip="IP65")
for id_, xy, why in (("EL1", (13250, G.Y_S2), "lamele między wyjściem z salonu i z sypialni; rev. I: 0,31 m na zach. od osi ściany SW18 (KT-10)"), ("EL3", (5080, G.Y_JS), "lamele tarasu głównego między drzwiami kuchni a HS jadalni, nad gniazdem GN-T"),
                     ("EL4", (G.X_E2, -7000), "ściana wsch. między oknami 1.04 i 1.05"), ("EL5", (G.X_E2, -10500), "ściana wsch. między oknami 1.05 i 1.06, nad jednostką AC-Z")):
    add(id_, "ELW" if id_ in ("EL4", "EL5") else "EL", "mały kinkiet-tuba, światło tylko w dół", xy, 2150 if id_ != "EL3" else 2000, 150, 3, why, "RG-Q42", ip="IP54")
for i, (x, az) in enumerate([(2560, 0.0), (5640, 180.0)], 1):
    add(f"PG2.{i}", "PG2", "reflektor nastawny w belce między modułami, 36°", (x, -16500), 2550, 250, 3, "na blat stołu, z boku: nie świeci w oczy siedzącym", "RG-Q12", beam=36.0, az=az, el=-48.0, ip="IP65")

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
    _up(tid, _off(tid, dx, dy), 36.0, 300, 4, "SL2")
for tid in ("G3", "G5"):
    _up(tid, _off(tid, 300, -620), 24.0, 200, 3, "SL3", el=80.0)
# front: graby po obu stronach furtki (F1, F2), świdośliwa na dziedzińcu (cień korony na ścianie garażu)
_up("F1", _off("F1", 600, -450), 24.0, 200, 3, "RG-Q42", el=78.0)
_up("F2", _off("F2", 0, -650), 24.0, 200, 3, "RG-Q42", el=78.0)
_up("A1", _off("A1", 600, -650), 24.0, 200, 3, "RG-Q42", el=74.0)
# grupy hortensji i traw: lampa z boku grupy, wiązka wzdłuż rabaty — żywopłot zostaje ciemnym tłem
GRASS = [(G._W(2480, -21750), 250.0, 62.0, 200, "SL3", "hortensje i miskant w poszerzonej rabacie zach. (widok z jacuzzi)"),
         (G._S(5700, 2050), 340.0, 50.0, 150, "SL2", "miskant w rabacie płd."),
         (G._S(8420, 1900), 0.0, 45.0, 200, "SL2", "'Limelight' — grupa w osi salonu, od zach."), (G._S(12420, 2150), 180.0, 45.0, 200, "SL4", "'Limelight' — grupa w osi salonu, od wsch."),
         (G._E(1350, -17980), 95.0, 50.0, 150, "SL4", "hortensje i kosodrzewina w rabacie wsch."), (G._E(1000, -20420), 290.0, 40.0, 150, "SL4", "miskant i hortensje na końcu rabaty wsch.; widok z salonu i sypialni")]
REZERWA = [(f"OG2.{i}", xy, c, why) for i, (xy, az, el, lm, c, why) in enumerate(GRASS, 1)] + \
          [(f"OG5.{i}", xy, c, why) for i, (xy, (why, c)) in enumerate(zip(G.OG5_XY, [
              ("rabata przed oknem kuchni", "SL3"), ("plac zabaw / palenisko, od brzóz", "SL2"), ("plac zabaw / palenisko, od rabaty płd.", "SL2")]), 1)]
# rev. L: w REZERWA nie ma opraw — od słupka idzie tylko pusta rura z pilotem do tych punktów


def ring(views=(("salon (HS O5)", (11480, G.Y_S2)), ("stół pod pergolą", (4100, -15600)))):
    """Rozkład świateł roślin widzianych z domu i tarasu: azymuty punktów (drzewa i trawy w ogrodzie, grzybki, szklarnia) i odstępy
    kątowe między sąsiednimi — miara „równo po całym ogrodzie”. Rev. D: z salonu luki do 60° po stronie wsch.-płd. i skupienie przy tarasach."""
    feats = [(l["id"], _T[l["tree"]][1] if l["grp"] == "OG3" else l["xy"]) for l in PTS
             if l["grp"] == "OG3" and (l["tree"] or "B")[0] in "BG"] + [("SZK", (19900, -27950))]
    out = []
    for nm, v in views:
        a = sorted((math.degrees(math.atan2(p[1] - v[1], p[0] - v[0])) % 360, i) for i, p in feats if p[1] < -17000 or p[0] < 0)
        out.append((nm, a, [b_[0] - a_[0] for a_, b_ in zip(a[:-1], a[1:])]))
    return out


GROUPS = {  # grupa włączana jednym wyjściem: (nazwa, elementy)
    "LB": ("LED nad bramą garażową", ["LB"]), "LW": ("LED we wnęce wejściowej", ["LW"]), "DOJ": ("dojście i chodnik", ["OG1", "OG6"]),
    "DRF": ("graby i świdośliwa od frontu", ["OG3 graby F, świdośliwa"]), "EL": ("kinkiety od ogrodu", ["EL"]), "ELW": ("kinkiety na ścianie wsch.", ["ELW"]),
    "DRO": ("drzewa w ogrodzie, szklarnia, punkt w chodniku", ["OG3 brzozy, graby", "SZK", "OG4"]),
    "PG2": ("reflektory stołu", ["PG2"]), "PG1": ("LED pergoli, belka od domu", ["PG1"]), "PG3": ("LED pergoli, belka od ogrodu", ["PG3"])}
def _wl(*g):
    return {k: 100 for k in g}
SCENES = [  # nazwa, kiedy, {grupa: %} — rev. L: tylko 100 % (włączone)
    ("Zmierzch", "codziennie od zmierzchu do 22:30", _wl("LB", "LW", "DOJ", "DRF", "ELW", "DRO")),
    ("Powrót", "po 22:30: otwarta brama, do 3 min po zamknięciu", _wl("LB", "LW", "DOJ")),
    ("Kolacja", "przycisk na tarasie", _wl("LW", "EL", "DRO", "PG2", "PG1")),
    ("Ogród", "przycisk na tarasie", _wl("DRO")),
    ("Przyjęcie", "przycisk na tarasie", _wl("LW", "DOJ", "DRF", "EL", "ELW", "DRO", "PG2", "PG1", "PG3")),
    ("Film / wieczór w salonie", "razem ze scenami salonu: bez „czarnego lustra” w szybach", _wl("DRO")),
    ("Noc", "22:30–świt: tylko na ruch (PIR09), do 3 min po ostatnim", _wl("LW", "DOJ")),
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
    ("sąsiad wsch. przy szklarni", (G.xE(-31000) + 5500, -31000), 1600), ("sąsiad wsch. przy końcu rabaty", (G.xE(-21000) + 4000, -21000), 1600), ("sąsiad wsch. przy końcu rabaty, piętro", (G.xE(-21000) + 4000, -21000), 4500), ("przechodzień na ulicy", (13000, G.YN + 2500), 1600),
    ("podest wejściowy", (10675, -3000), 1600), ("dojście przy furtce", (10675, 6500), 1600), ("dojście przy ławce", (10675, -800), 1600), ("siedzący na ławce", (12600, -825), 1150),
    ("okno pokoju 1.04", (15150, G.Y_104), 1600)]


def glare():
    """Zapas kąta między krawędzią wiązki a okiem widza; wymagane ≥ 15° (z kratką plaster miodu)."""
    rows = []
    for l in PTS:
        if l["beam"] is None or l["grp"] != "OG3":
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
    """Kontrolne obliczenia natężenia (rev. L: pełna moc, bez ściemniania)."""
    grid = lambda x0, x1, y0, y1, s=400: [(x, y) for x in range(int(x0), int(x1), s) for y in range(int(y0), int(y1), s)]
    avg = lambda v: sum(v) / len(v)
    rows = []
    e = avg(line_E("LB", grid(600, 5900, 500, 3000)))
    rows.append(("podjazd 3 m przed bramą garażową (LB)", "20–50 lx przy Powrocie", f"{e:.0f} lx", 20 <= e <= 50))
    e = avg(line_E("LW", grid(9900, 11450, -4400, -3300, 250)))
    rows.append(("podest przed drzwiami wejściowymi (LW)", "50–150 lx przy Powrocie", f"{e:.0f} lx", 50 <= e <= 150))
    # stół: dwa reflektory 250 lm, 36°
    I = 250 * 0.75 / (2 * math.pi * (1 - math.cos(math.radians(18))))
    h, d = 2.55 - 0.75, 1.54
    e = 2 * I * h / (h * h + d * d) ** 1.5
    rows.append(("blat stołu na tarasie (PG2)", "100–200 lx przy Kolacji", f"{e:.0f} lx", 100 <= e <= 200))
    g_ = grid(2600, 5600, -17000, -15000)
    e, e2 = avg(line_E("PG1", g_)), avg(line_E("PG3", g_))
    rows.append(("taras pod pergolą (PG1, PG1 + PG3)", "10–30 lx jedna belka", f"{e:.0f} lx przy Kolacji, {e + e2:.0f} lx z obu belek", 10 <= e <= 30))
    # słupek z daszkiem: strumień użyteczny 60 % na kole r = 1,6 m
    e = 120 * 0.6 / (math.pi * 1.6 ** 2)
    rows.append(("dojście przy słupku OG1 (koło r 1,6 m)", "≥ 5 lx", f"{e:.0f} lx", e >= 5))
    # grzybek w rabacie zach.: 100 lm, 60 % na kole r 2,2 m; chodnik przy garażu (oś x −0,92) jest ok. 3 m od lampy — liczone z kąta i odległości (Lambert z daszkiem 70°)
    ep = []
    for y in range(-9000, -1000, 500):
        e = 0.0
        for q in G.OG6_XY:
            d, h = math.dist((-1200, y), q) / 1000, 0.45
            e += 100 / math.pi * (h / math.hypot(d, h)) ** 2 / (d * d + h * h)
        ep.append(e)
    e0 = 100 * 0.6 / (math.pi * 1.2 ** 2)
    rows.append(("rabata zach. i skraj trawnika przy grzybku OG6 (r 1,2 m)", "≥ 5 lx", f"{e0:.0f} lx", e0 >= 5))
    rows.append(("chodnik przy garażu z grzybków OG6", "tylko orientacja", "ok. " + f"{sum(ep) / len(ep):.1f} lx".replace(".", ","), True))
    # kinkiet w dół, stożek ok. 60°
    e = 150 * 0.8 / (math.pi * (2.15 * math.tan(math.radians(30))) ** 2)
    rows.append(("pas przy ścianie wsch. pod kinkietem EL4, EL5", "≥ 5 lx", f"{e:.0f} lx", e >= 5))
    for nm, lm, beam, off, hh in (("pień i korona brzozy na 3 m (OG3)", 300, 36, 0.9, 3.0), ("grab kolumnowy na 3 m (OG3)", 200, 24, 0.68, 3.0)):
        I = lm * 0.7 / (2 * math.pi * (1 - math.cos(math.radians(beam / 2))))
        e = I * off / (off * off + hh * hh) ** 1.5
        rows.append((nm, "10–50 lx pionowo", f"{e:.0f} lx", 10 <= e <= 50))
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
    g = {k: 0 for k in GROUPS}
    for o in odbiorniki():
        g[o[1]] = round(g[o[1]] + o[3], 1)
    return g


# ---------------------------------------------------------------- sterowanie i zasilanie (rev. L, P-286)
# Decyzja inwestora 2026-12-28: oprawy z własnymi zasilaczami albo zasilacz przy oprawach; boneIO tylko włącza obwody. Bez modułów PWM, wzmacniaczy i Cat.6.
#   „230” — oprawa na 230 V z zasilaczem w środku; „LZ” — zasilacz 24 V w dostępnym miejscu przy LED, wejście 230 V z przekaźnika.
WYJ = {  # grupa: (moduł, wyjście, obwód 230 V). Pary styków (wspólny COM): DO05-06, DO13-14, DO19-20 — RG-Q12; DO15-16, DO17-18 — RG-Q42
    "LB": ("RG/IO1", "DO15", "RG-Q42"), "LW": ("RG/IO1", "DO16", "RG-Q42"), "DOJ": ("RG/IO1", "DO17", "RG-Q42"), "DRF": ("RG/IO1", "DO18", "RG-Q42"),
    "EL": ("RG/IO1", "DO19", "RG-Q12"), "ELW": ("RG/IO1", "DO20", "RG-Q12"),
    "DRO": ("RG/IO1", "DO05", "RG-Q12"), "PG2": ("RG/IO1", "DO06", "RG-Q12"), "PG1": ("RG/IO1", "DO13", "RG-Q12"), "PG3": ("RG/IO1", "DO14", "RG-Q12")}
CZUJKA = dict(id="PIR09", xy=(14150, G.Y_104), h=2400, wejscie="RG/IO1.DI15")      # P-301; położenie = punkty_parter_baza.json
KLAWISZ = dict(id="KL-T", xy=(4620, G.Y_JS), h=1100, wejscia="RG/IO1.DI11–DI14",
               opis="klawisz 4-polowy na filarze między O7 i O6, na lewo od GN-T: Kolacja, Ogród, Przyjęcie, wyłącz; działa bez LAN i HA, wejścia i wyjścia w tym samym module RG/IO1 (L1)")
RHO = 0.0185                                     # Ω·mm²/m — ta sama stała co w obliczeniach domu (obliczenia_pt2.py)
DU_MAX = 3.0                                     # % — oświetlenie ≤ 3 % (normy.md, PN-HD 60364-5-52 zał. G)
RG_XY = (2280, -6520)                            # środek rozdzielnicy RG (budynek.yaml: box 1,78…2,78 × −6,645…−6,395)
OBC_LZ = {"ogród": 0.6, "garaż": 0.8}            # największe obciążenie zasilacza (założenie: zamknięta obudowa na zewnątrz latem do ok. 60 °C)
COS_FI = 0.9                                     # założenie do prądu na 230 V


def _w_domu(p, pion=5.0):
    """Długość kabla w budynku od RG do przepustu / oprawy: odległość w osiach × 1,2 + piony (założenie: 2 × 2,5 m)."""
    return (abs(p[0] - RG_XY[0]) + abs(p[1] - RG_XY[1])) / 1000 * 1.2 + pion


def _po_trasie(nazwa, do=None):
    ls = LineString(G.CABLES[nazwa])
    return (ls.length if do is None else ls.project(Point(do))) / 1000


_DO_SL2 = _w_domu(G.CABLES["K-Z"][0], 3.0) + _po_trasie("K-Z", (-2700, -6500)) + _po_trasie("K-P", (4000, -20300)) + _po_trasie("K-SL2")
_DO_SL3 = _w_domu(G.CABLES["K-SL3"][0], 3.0) + _po_trasie("K-SL3")
_DO_SL4 = _w_domu(G.CABLES["K-Z"][0], 3.0) + _po_trasie("K-Z", (-2700, -6500)) + _po_trasie("K-P")
KABLE = {  # kabel 230 V z RG: (długość [m], żyły i przekrój, trasa)
    "K23-F": (_w_domu(G.CABLES["K-F"][0]) + _po_trasie("K-F") + _po_trasie("K-F2"), "YKY 4×1,5", "RG → przez dom → przepust K-F we wnęce → K-F, K-F2; osobna żyła DOJ i DRF"),
    "K23-ZACH": (_w_domu(G.CABLES["K-Z"][0], 3.0) + _po_trasie("K-Z", (-2700, -5600)) + _po_trasie("K-OG6") + _po_trasie("K-OG6b"), "YKY 3×1,5", "RG → przepust K-Z → K-OG6 → grzybki w rabacie zach."),
    "K23-EL1": (_w_domu((13250, G.Y_S2)), "YDY 3×1,5", "RG → przez dom → kinkiet EL1"),
    "K23-ELW": (_w_domu((G.X_E2, -8750)) + 3.5, "YDY 3×1,5", "RG → przez dom → kinkiety EL4 i EL5"),
    "K23-LB": (_w_domu((6300, G.Y_GN - 500), 3.0), "YDY 3×1,5", "RG → garaż → zasilacz LZ-LB pod stropem przy bramie"),
    "K23-LW": (_w_domu((7550, -4320), 3.0), "YDY 3×1,5", "RG → garaż → zasilacz LZ-LW na ścianie od wnęki wejściowej"),
    "K23-PG": (_w_domu(G.W19), "YDY 7×1,5", "RG → przepust W19 → puszka LZ-PG: osobne żyły PG1, PG3, PG2, EL3, wspólne N i PE, 1 rezerwa"),
    "K-SL2": (_DO_SL2, "YKY 5×2,5", "w kablu słupka: żyła łączona RG-Q12 + gniazda RG-Q14"),
    "K-SL3": (_DO_SL3, "YKY 5×2,5", "w kablu słupka: żyła łączona RG-Q12 + gniazda RG-Q14; jacuzzi osobno RG-Q06"),
    "K-SL4": (_DO_SL4, "YKY 5×4", "w kablu słupka: żyła łączona RG-Q12 (szklarnia) + RG-Q14 gniazda i zasilanie szklarni"),
}
LZ = {  # zasilacz 24 V: (miejsce, punkt, kabel 230 V, warunki, dostęp)
    "LZ-LB": ("garaż 1.15, pod stropem przy bramie", (6300, G.Y_GN - 500), "K23-LB", "garaż", "obudowa natynkowa, dostęp z drabiny w garażu; 24 V przez nadproże"),
    "LZ-LW": ("garaż 1.15, ściana od wnęki wejściowej", (7550, -4320), "K23-LW", "garaż", "obudowa natynkowa h 2,30; 24 V przez ścianę wprost do podsufitki"),
    "LZ-SL2": ("słupek SL2", G.SLUPKI["SL2"]["xy"], "K-SL2", "ogród", "w komorze słupka nad gniazdami, za drzwiczkami"),
    "LZ-SL3": ("słupek SL3", G.SLUPKI["SL3"]["xy"], "K-SL3", "ogród", "w komorze słupka nad gniazdami, za drzwiczkami"),
    "LZ-PG1": ("puszka przy W19 pod belką pergoli", G.W19, "K23-PG", "ogród", "IP65, h 2,45, dostęp z drabiny"),
    "LZ-PG3": ("puszka przy W19 pod belką pergoli", G.W19, "K23-PG", "ogród", "w tej samej puszce co LZ-PG1"),
}


def ctrl(l):
    """Grupa włączana: DOJ = OG1 + OG6, DRO = brzozy, graby zach., SZK i OG4 (słupki mają jedną żyłę łączoną), DRF = graby F i świdośliwa."""
    g = l["grp"]
    if g in ("OG1", "OG6"):
        return "DOJ"
    if g == "OG3":
        return "DRO" if l["tree"][0] in "BG" else "DRF"
    return "DRO" if g == "OG4" else g


def feeder(l):
    """Zasilacz 24 V (LZ-…) albo kabel 230 V (K23-…) oprawy."""
    if l["circ"] in ("SL2", "SL3"):
        return "LZ-" + l["circ"]
    return {"OG1": "K23-F", "OG3": "K23-F", "OG6": "K23-ZACH", "OG4": "LZ-SL3", "ELW": "K23-ELW", "PG2": "K23-PG"}.get(l["grp"]) or {"EL1": "K23-EL1", "EL3": "K23-PG"}[l["id"]]


LINE_FEED = {"LB": "LZ-LB", "LW": "LZ-LW", "PG1": "LZ-PG1", "PG3": "LZ-PG3", "SZK": "K-SL4"}
LINE_CTRL = {"SZK": "DRO"}
for _l in PTS:
    _g = ctrl(_l)
    _l["ster"] = f"{WYJ[_g][0]}.{WYJ[_g][1]}"
    _l["kabel"] = feeder(_l)
    _l["obw230"] = _l["circ"] = WYJ[_g][2]
    _l["cct"], _l["cri"] = (2700, 90)            # standard domu: strefa dzienna 2700–3000 K, CRI ≥ 90 (skill oświetlenie, E4B)
LINE_CCT = {}


def kabel_230(k):
    return LZ[k][2] if k in LZ else k


def odbiorniki():
    """[(id, grupa, zasilacz albo kabel 230 V, W, punkt zasilenia)] — linie LED zasilone w punkcie najbliższym zasilacza."""
    out = [(l["id"], ctrl(l), l["kabel"], l["W"], l["xy"]) for l in PTS]
    for lid, segs, h, lmm, wm, d, c in LINES:
        f = LINE_FEED[lid]
        for sg in segs:
            ls = LineString(sg)
            q = ls.interpolate(ls.project(Point(LZ[f][1]))) if f in LZ else ls.centroid
            out.append((lid, LINE_CTRL.get(lid, lid), f, round(ls.length / 1000 * wm, 1), (q.x, q.y)))
    return out


def zasilacze():
    """Zasilacze 24 V przy LED: moc z obciążeniem ≤ OBC_LZ, spadek na przewodzie 2×1,5 do najdalszej oprawy."""
    out = []
    for k, (miejsce, xy, kab, war, dost) in LZ.items():
        ls = [o for o in odbiorniki() if o[2] == k]
        W = round(sum(o[3] for o in ls), 1)
        Pn = next(p for p in (20, 40, 60, 100, 150, 240) if p * OBC_LZ[war] >= W)
        du = max(2 * math.dist(o[4], xy) / 1000 * 1.25 * (o[3] / 24) * RHO / 1.5 / 24 * 100 for o in ls)
        gr = sorted({o[1] for o in ls}, key=list(WYJ).index)
        out.append(dict(zasilacz=k, miejsce=miejsce, xy=xy, kabel=kab, obwod=WYJ[gr[0]][2], grupy=gr, W=W, Pn=Pn, obc=W / Pn * 100, du=du, dostep=dost,
                        ok=du <= DU_MAX and len({WYJ[g][2] for g in gr}) == 1))
    return out


def zasilanie_230v():
    """Kable 230 V oświetlenia: grupy, wyjścia, moc i spadek napięcia (cała moc na końcu kabla — ostrożnie)."""
    out = []
    for k, (L_, przewod, trasa) in KABLE.items():
        ls = [o for o in odbiorniki() if kabel_230(o[2]) == k]
        W = round(sum(o[3] for o in ls), 1)
        S = float(przewod.split("×")[1].replace(",", "."))
        gr = sorted({o[1] for o in ls}, key=list(WYJ).index)
        du = 2 * L_ * W / COS_FI / 230 * RHO / S / 230 * 100
        out.append(dict(kabel=k, przewod=przewod, L=L_, S=S, W=W, grupy=gr, wyjscia=[f"{WYJ[g][0]}.{WYJ[g][1]}" for g in gr], du=du, trasa=trasa, ok=du <= DU_MAX and S <= 4 and len({WYJ[g][2] for g in gr}) == 1))     # jeden obwód oświetlenia w kablu: wspólny N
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
    for r in zasilanie_230v():
        print("kabel", r["kabel"], r["przewod"], f"{r['L']:.1f} m", r["W"], "W", f"ΔU {r['du']:.2f} %", r["wyjscia"], r["ok"])
    for r in zasilacze():
        print("zasilacz", r["zasilacz"], r["Pn"], "W", r["W"], f"{r['obc']:.0f} %", f"ΔU {r['du']:.2f} %", r["grupy"], r["ok"])
    gp = group_power()
    for n, w, d in SCENES:
        print(n, round(sum(gp[k] * v / 100 for k, v in d.items()), 1), "W")
