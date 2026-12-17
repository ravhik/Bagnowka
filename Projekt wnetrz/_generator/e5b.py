# -*- coding: utf-8 -*-
"""E5 rev. B — rozwinięcia pozostałych pomieszczeń: łazienki 1.05, 1.08 (parter). Silnik i biblioteka: e5.py, e5art.py.
Płytki 60 × 120 pionowo (Ś2 do sufitu w strefie natrysku, Ś3 do +1,20 poza nią), armatura Talis E (A1), WC podwieszane na stelażu (C1),
kabina 100 × 100 z drzwiami uchylnymi (G1), lustra LED (G2)."""
import e5
import e5art as A
from e5 import wall, base, front, counter, LY, PL

H = e5.H
BW = 850.0                                   # wierzch blatu umywalkowego w łazienkach
# ---------------------------------------------------------------- punkty E5 (łazienki) — dopisywane do e5.E5_PTS / e5.WODKAN
PTS_B = {
    "GN9": ((15897, -7630), 500, "w podwieszanej szafce umywalkowej: 2 × 2P+Z (strefa poza 0–2)", "—", "G2"),
    "GN81": ((16620, -7625), 1500, "w szafce lustrzanej: 2 × 2P+Z (suszarka, prostownica, szczoteczka)", "WE", "G2"),
    "GN50": ((17447, -7625), 970, "podwójne IP44 nad blatem przy końcu — obniżone spod szafki lustrzanej (było h 1,10)", "WE", "G2"),
    "GN82": ((17610, -9220), 400, "przy WC od płn.: 2P+Z (myjka / deska z bidetem, [A1]) — poza strefą 2 natrysku (było −9,80, w strefie 2)", "WE", "G1"),
    "GN83": ((11690, -10150), 400, "przy WC: 2P+Z rezerwa (myjka)", "—", "G1"),
}
WOD_B = [
    *[(f"U1{c}-ZW", (x - 60, -7625), 550, "ZW", "umywalka") for c, x in (("a", 16170), ("b", 17070))],
    *[(f"U1{c}-CW", (x + 60, -7625), 550, "CW", "umywalka") for c, x in (("a", 16170), ("b", 17070))],
    *[(f"U1{c}-K", (x, -7625), 480, "K", "umywalka DN40") for c, x in (("a", 16170), ("b", 17070))],
    ("WC1-ZW", (17615, -9471), 1000, "ZW", "stelaż WC (w zabudowie)"), ("WC1-K", (17615, -9471), 220, "K", "WC DN110"),
    ("BD1-M", (17615, -9720), 650, "CW", "bidetta: bateria podtynkowa z rączką"),
    ("N1-M", (17615, -10500), 1000, "CW", "natrysk: termostat podtynkowy"),
    ("U2-ZW", (12948, -11615), 550, "ZW", "umywalka"), ("U2-CW", (13068, -11615), 550, "CW", "umywalka"), ("U2-K", (13008, -11615), 480, "K", "umywalka DN40"),
    ("WC2-ZW", (11695, -10525), 1000, "ZW", "stelaż WC"), ("WC2-K", (11695, -10525), 220, "K", "WC DN110"),
]
e5.E5_PTS.update(PTS_B)
e5.WODKAN.extend(WOD_B)


def vanity(E, s0, s1, z0=350, drawers=2, cols=2, basins=(), mat="F2"):
    """Szafka podwieszana z szufladami (cols kolumn × drawers rzędów), blat z umywalkami podblatowymi + baterie Talis E."""
    w = (s1 - s0) / cols
    hh = (BW - 15 - z0) / drawers
    for c in range(cols):
        for r in range(drawers):
            front(E, s0 + c * w, z0 + r * hh, s0 + (c + 1) * w, z0 + (r + 1) * hh, None, mat)
    A.rfill(E, s0, BW - 15, s1, BW, A.C["white"])
    E.rect(s0, BW - 15, s1, BW, LY["furn"], lineweight=35)
    E.line((s0 + 40, z0 - 20), (s1 - 40, z0 - 20), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50)     # LED pod szafką
    for c in basins:
        A.basin_tap(E, c, BW)


def mirror_cab(E, s0, s1, z0, z1, doors=2, leds=()):
    w = (s1 - s0) / doors
    for k in range(doors):
        A.rfill(E, s0 + k * w + 2, z0, s0 + (k + 1) * w - 2, z1, A.C["mirror"])
        E.rect(s0 + k * w + 2, z0, s0 + (k + 1) * w - 2, z1, LY["furn"], lineweight=35)
        E.line((s0 + k * w + 0.25 * w, z0 + 120), (s0 + k * w + 0.45 * w, z0 + 320), LY["furn"], color=8)
    for x in leds:
        E.line((x, z0 + 30), (x, z1 - 30), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50)


def frame_box(E, s0, s1, z1=1200):
    """Zabudowa stelaża WC (GK + płytki) z półką na wierzchu."""
    E.rect(s0, 0, s1, z1, LY["furn"], lineweight=35)
    A.rfill(E, s0, z1, s1, z1 + 20, A.C["stone"])
    E.rect(s0, z1, s1, z1 + 20, LY["furn"])


# ---------------------------------------------------------------- 1.05 łazienka z prysznicem (x 15,64…17,62; y −7,62…−10,98)
X0, X1, Y0, Y1 = 15640.0, 17620.0, -7620.0, -10980.0
LA = wall((X0, Y0), (X1, Y0), title="Ł-A  Łazienka 1.05 — ściana północna (umywalki, szafka lustrzana), widok na płn.", items=[
    (lambda E: A.tiles(E, 0, 0, 1980, 1200, s_ref=980),),
    (lambda E: vanity(E, 80, 1880, basins=(530, 1430)),),
    (lambda E: mirror_cab(E, 80, 1880, 1100, 1900, 2, (80, 980, 1880)),),
], lwall=(140, 0), rwall=(240, 150), ptol=150, ldepth=900,
    sdims=[80, 530, 980, 1430, 1880], zdims=[350, BW, 1100, 1200, 1900],
    levels=[(0, "±0,00"), (BW, "+0,85"), (1100, "+1,10"), (1900, "+1,90"), (H, "+2,80")],
    nums=[(51, 300, 600), (52, 980, 1500), (53, 1700, 1000)])

LB = wall((X1, Y0), (X1, Y1), title="Ł-B  Łazienka 1.05 — ściana wschodnia (okno O3, WC, natrysk), widok na wsch.", items=[
    (lambda E: A.tiles(E, 0, 0, 2360, 1200, s_ref=720),),
    (lambda E: A.tiles(E, 2360, 0, 3360, H, s_ref=2360),),
    (lambda E: (A.rfill(E, 0, 350, 620, BW, A.C["oak"]), E.rect(0, 350, 620, BW, LY["furn"]), A.rfill(E, 0, 1100, 150, 1900, A.C["mirror"]), E.rect(0, 1100, 150, 1900, LY["furn"])),),
    (lambda E: (A.window_open(E, 720, 1540, 0, 2300, "RU", "L"), A.rfill(E, 840, 120, 1420, 1600, (236, 240, 242)),
                E.rect(840, 120, 1420, 1600, LY["open"], color=8)),),
    (lambda E: (frame_box(E, 1600, 2140), A.wc(E, 1851, 1000)),),
    (lambda E: A.bidet_spray(E, 2200, 650),),
    (lambda E: A.shower(E, 2360, 3360, 2000, (None, None), mixer=2880, head=2880, hand=3150),),
], lwall=(0, 0), rwall=(0, 0), ptol=150, ldepth=900,
    sdims=[620, 720, 1540, 1600, 1851, 2140, 2360, 2880], odims=[720, 1540], zdims=[220, 420, 1000, 1200, 2000, 2300],
    levels=[(0, "±0,00"), (1200, "+1,20"), (2300, "+2,30"), (H, "+2,80")],
    nums=[(54, 1130, 1700), (55, 1870, 600), (56, 2860, 1500), (57, 300, 600)])

LC = wall((X1, Y1), (X0, Y1), title="Ł-C  Łazienka 1.05 — ściana południowa (natrysk), widok na płd.", items=[
    (lambda E: A.tiles(E, 0, 0, 1000, H, s_ref=1000),),
    (lambda E: A.tiles(E, 1000, 0, 1980, 1200, s_ref=1000),),
    (lambda E: (A.rfill(E, 990, 20, 1010, 2000, A.C["glass"]), E.rect(990, 20, 1010, 2000, LY["furn"], lineweight=35)),),
], lwall=(150, 240), rwall=(140, 0), ptol=150, ldepth=900, sdims=[1000], zdims=[1200, 2000],
    levels=[(0, "±0,00"), (1200, "+1,20"), (2000, "+2,00 szkło"), (H, "+2,80")],
    nums=[(58, 500, 1500)])

LD = wall((X0, Y1), (X0, Y0), title="Ł-D  Łazienka 1.05 — ściana zachodnia (drzwi, sterowanie), widok na zach.", items=[
    (lambda E: A.tiles(E, 0, 0, 3360, 1200, s_ref=1786),),
    (lambda E: A.door_leaf(E, 1786, 2596, 2050, "R"),),
    (lambda E: (A.rfill(E, 2740, 350, 3360, BW, A.C["oak"]), E.rect(2740, 350, 3360, BW, LY["furn"]), A.rfill(E, 3210, 1100, 3360, 1900, A.C["mirror"]),
                E.rect(3210, 1100, 3360, 1900, LY["furn"])),),
], lwall=(140, 0), rwall=(140, 0), ptol=150, ldepth=900, sdims=[1786, 2596, 2740], odims=[1786, 2596], zdims=[1050, 1200, 1450, 1500, 2050],
    levels=[(0, "±0,00"), (1200, "+1,20"), (2050, "+2,05"), (H, "+2,80")],
    nums=[(60, 2190, 1300)])

ITEMS_L = [
    (51, "Szafka podwieszana 180 — 2 × 2 szuflady, LED pod spodem (Ł3 — światło nocne)", "180 × 46 × 48", "F2, Z1", "spód +0,35; GN9 w środku"),
    (52, "Szafka lustrzana 2 × 90, pionowe LED na skrajach i pośrodku (Ł2), gniazda w środku", "180 × 15 × 80", "lustro, G2", "+1,10…+1,90; GN81 h 1,50 w środku"),
    (53, "Blat Corian z 2 umywalkami zintegrowanymi + 2 baterie Talis E", "180 × 58", "B3, A1", "+0,85; osie umywalek 16,17 / 17,07 (WS)"),
    (54, "Okno O3 od posadzki, szkło mleczne do +1,60 (decyzja inwestora)", "84 × 230", "—", "PB; prywatność (WC obok); bez grzejnika w łazience"),
    (55, "WC podwieszane na stelażu, zabudowa GK + płytki z półką +1,20", "54 × 37", "C1, Ś3", "przycisk +1,00; bidetta z rączką obok (h 0,65)"),
    (56, "Kabina 100 × 100: szkło 8 mm, drzwi uchylne, termostat, deszczownica 30, słuchawka na drążku", "100 × 100 × 200", "G1, A3", "odpływ liniowy przy ścianie; Ś2 do sufitu"),
    (57, "Szafka umywalkowa i lustrzana w widoku z boku", "58 / 15", "F2", ""),
    (58, "Ściana natrysku Ś2 (płytki do sufitu)", "100 × 280", "Ś2", "hydroizolacja 2-warstwowa"),
    (60, "Drzwi D5 80/205 z podcięciem wentylacyjnym, otwierane na korytarz", "80 × 205", "D5", "KL5, PN1, TS05 obok"),
]

# ---------------------------------------------------------------- 1.08 WC gościnne (x 11,68…13,46; y −9,90…−11,62)
WX0, WX1, WY0, WY1 = 11680.0, 13460.0, -9900.0, -11620.0
WA = wall((WX1, WY1), (WX0, WY1), title="W-A  WC 1.08 — ściana południowa (umywalka, lustro), widok na płd.", items=[
    (lambda E: A.tiles(E, 0, 0, 1780, 1200, s_ref=452),),
    (lambda E: vanity(E, 22, 882, 500, 1, 1, basins=(452,)),),
    (lambda E: A.mirror(E, 152, 752, 1150, 1850, True),),
], lwall=(200, 0), rwall=(140, 0), ptol=150, ldepth=900, sdims=[22, 152, 452, 752, 882], zdims=[500, BW, 1150, 1200, 1850],
    levels=[(0, "±0,00"), (BW, "+0,85"), (1150, "+1,15"), (1850, "+1,85"), (H, "+2,80")],
    nums=[(61, 300, 680), (62, 600, 1500)])
WB = wall((WX0, WY1), (WX0, WY0), title="W-B  WC 1.08 — ściana zachodnia (WC na stelażu), widok na zach.", items=[
    (lambda E: A.tiles(E, 0, 0, 1720, 1200, s_ref=1095),),
    (lambda E: (frame_box(E, 770, 1420), A.wc(E, 1095, 1000)),),
    (lambda E: (A.rfill(E, 0, 500, 438, BW, A.C["oak"]), E.rect(0, 500, 438, BW, LY["furn"])),),
], lwall=(140, 0), rwall=(140, 0), ptol=150, ldepth=900, sdims=[438, 770, 1095, 1420], zdims=[220, 420, 1000, 1200],
    levels=[(0, "±0,00"), (1200, "+1,20"), (H, "+2,80")], nums=[(63, 1095, 650)])
WC_ = wall((WX0, WY0), (WX1, WY0), title="W-C  WC 1.08 — ściana północna (drzwi, łącznik), widok na płn.", items=[
    (lambda E: A.tiles(E, 0, 0, 1780, 1200, s_ref=815),),
    (lambda E: A.door_leaf(E, 815, 1625, 2050, "R"),),
], lwall=(140, 0), rwall=(140, 0), ptol=150, ldepth=900, sdims=[815, 1625], odims=[815, 1625], zdims=[1050, 1200, 2050],
    levels=[(0, "±0,00"), (2050, "+2,05")], nums=[(64, 1220, 1300)])
ITEMS_W = [
    (61, "Szafka podwieszana 86 z 1 szufladą, blat B1 z umywalką podblatową 50 × 35 + Talis E", "86 × 44", "F2, B1, C2, A1", "LED WC2 pod szafką (nocne)"),
    (62, "Lustro LED 60 × 70, pionowe pasy po bokach (WC3), podgrzewane", "60 × 70", "G2", "+1,15…+1,85; GN13 h 1,10 obok"),
    (63, "WC podwieszane na stelażu, zabudowa z półką +1,20", "54 × 37", "C1, Ś3", "przycisk +1,00; GN83 h 0,40 obok"),
    (64, "Drzwi D5 80/205, otwierane na korytarz", "80 × 205", "D5", "KL9 h 1,05 obok"),
]


# ---------------------------------------------------------------- 2.03 łazienka / sauna (piętro; skos 30°, sufit płaski +2,50 od y −6,83)
import e2  # noqa: E402

PTS_2 = {
    "TS13": ((11080, -8170), 1500, "czujnik temperatury — nad KL18 (w rev2 x 10,85 = w otworze drzwi)", "WE", "T"),
    "W16": ((9600, -7090), 1600, "sterownik sauny na froncie sauny obok drzwi (w rev2 y −7,34 = wewnątrz kabiny)", "WE", "KL"),
    "GN38": ((7830, -6260), 500, "w szafce umywalkowej: 2 × 2P+Z IP44", "—", "G2"),
}
WOD_2 = [("U3-ZW", (7825, -5890), 550, "ZW", "umywalka"), ("U3-CW", (7825, -6010), 550, "CW", "umywalka"), ("U3-K", (7825, -5950), 480, "K", "DN40"),
         ("WC3-ZW", (9613, -4605), 900, "ZW", "stelaż WC (niski, pod skosem)"), ("WC3-K", (9613, -4605), 220, "K", "DN110"),
         ("W1-M", (11060, -4605), 600, "CW", "wanna: bateria ścienna"), ("N2-M", (11650, -8175), 1000, "CW", "natrysk: termostat")]
e5.E5_PTS.update(PTS_2)
e5.WODKAN.extend(WOD_2)


def prof_ns(y0, y1, n=12):
    """Profil sufitu wzdłuż ściany biegnącej z płn. na płd. lub odwrotnie: lista (s, h) dla s od y0 do y1."""
    L_ = abs(y1 - y0)
    return [(L_ * i / n, min(2500.0, e2.hceil(10000, y0 + (y1 - y0) * i / n))) for i in range(n + 1)]


PW = wall((7820, -6980), (7820, -4600), title="P2-A  Łazienka 2.03 — ściana zachodnia (umywalka pod skosem), widok na zach.", items=[
    (lambda E: A.tiles(E, 0, 0, 2380, 1200, s_ref=1035),),
    (lambda E: A.towel_rail(E, 60, 560, 300, 1500),),
    (lambda E: vanity(E, 600, 1470, 400, 1, 2, basins=(1035,)),),
    (lambda E: A.mirror(E, 735, 1335, 1150, 1750, True),),
    (lambda E: (front(E, 1500, 100, 1940, 850, "L", "F2"), front(E, 1940, 100, 2380, 850, "R", "F2"), counter(E, 1500, 2380, 870)),),
], lwall=(150, 0), rwall=(240, 0), ptol=150, ldepth=1000, floor_prefix="2.", H=2500, ceil=prof_ns(-6980, -4600),
    sdims=[60, 560, 600, 735, 1035, 1335, 1470, 1940], zdims=[300, BW, 1150, 1200, 1750],
    levels=[(0, "±0,00"), (BW, "+0,85"), (1750, "+1,75"), (2500, "+2,50")],
    nums=[(71, 310, 900), (72, 1035, 600), (73, 1035, 1450), (74, 1940, 500)])

PN = wall((7820, -4600), (12140, -4600), title="P2-B  Łazienka 2.03 — ścianka kolankowa płn. (WC, wanna, okna dachowe), widok na płn.", items=[
    (lambda E: (A.fill(E, [(0, 1213), (4320, 1213), (4320, 2500), (0, 2500)], (226, 220, 212)), E.rect(0, 1213, 4320, 2500, LY["fin"])),),
    (lambda E: A.tiles(E, 0, 0, 4320, 1213, s_ref=1793),),
    (lambda E: [A.window_fix(E, x - 7820 - 390, x - 7820 + 390, 1250, 2000) for x in (9065, 11146)],),
    (lambda E: (frame_box(E, 1543, 2043, 1100), A.wc(E, 1793, 900)),),
    (lambda E: A.bidet_spray(E, 2100, 650),),
    (lambda E: (A.rfill(E, 2194, 0, 3994, 560, A.C["tile"]), E.rect(2194, 0, 3994, 560, LY["furn"], lineweight=35), E.rect(2194, 540, 3994, 580, LY["furn"])),),
    (lambda E: (E.rect(3200, 580, 3300, 640, LY["app"]), E.line((3250, 640), (3250, 700), LY["app"])),),
    (lambda E: (A.rfill(E, 2194, 1120, 3994, 1150, A.C["stone"]), E.rect(2194, 1120, 3994, 1150, LY["furn"]),
                E.line((2214, 1110), (3974, 1110), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50)),),
    (lambda E: (A.rfill(E, 0, 0, 603, 1213, A.C["oak"]), E.rect(0, 0, 603, 1213, LY["furn"])),),
], lwall=(150, 0), rwall=(150, 0), ptol=150, ldepth=900, floor_prefix="2.", H=2500,
    sdims=[603, 855, 1543, 1793, 2043, 2194, 3326, 3994], odims=[855, 1635, 2936, 3716], zdims=[560, 900, 1150, 1213, 2000],
    levels=[(0, "±0,00"), (1213, "+1,21 ścianka kolankowa"), (2500, "+2,50")],
    nums=[(75, 1245, 1620), (76, 1793, 600), (77, 3094, 300), (78, 3094, 1300)])

PE = wall((12140, -4600), (12140, -8180), title="P2-C  Łazienka 2.03 — ściana wschodnia (zrzut prania, kabina), widok na wsch.", items=[
    (lambda E: A.tiles(E, 0, 0, 2580, 1200, s_ref=2580),),
    (lambda E: A.tiles(E, 2580, 0, 3580, 2500, s_ref=2580),),
    (lambda E: (A.rfill(E, 0, 0, 690, 560, A.C["tile"]), E.rect(0, 0, 690, 560, LY["furn"])),),
    (lambda E: (front(E, 1180, 100, 1700, 850, "U", "F2"), counter(E, 1180, 1700, 870), E.msp.add_circle(E.T(1440, 600), 150, dxfattribs={"layer": LY["hid"]})),),
    (lambda E: A.shower(E, 2580, 3580, 2000, (2580, 3180), mixer=3450, head=3080, hand=3300),),
], lwall=(150, 0), rwall=(150, 0), ptol=150, ldepth=900, floor_prefix="2.", H=2500, ceil=[(s, z) for s, z in reversed([(3580 - s_, z_) for s_, z_ in prof_ns(-8180, -4600)])],
    sdims=[690, 1180, 1700, 2580], zdims=[560, 870, 1200, 2000], levels=[(0, "±0,00"), (1200, "+1,20"), (2500, "+2,50")],
    nums=[(79, 1440, 400), (80, 3080, 1500)])

PS = wall((12140, -8180), (7820, -8180), title="P2-D  Łazienka 2.03 — ściana południowa (kabina, wejście, sauna), widok na płd.", items=[
    (lambda E: A.tiles(E, 0, 0, 1000, 2500, s_ref=1000),),
    (lambda E: A.tiles(E, 1000, 0, 2140, 1200, s_ref=1180),),
    (lambda E: (A.rfill(E, 0, 20, 1000, 2000, A.C["glass"]), E.rect(0, 20, 1000, 2000, LY["furn"], lineweight=35),
                E.rect(400, 30, 990, 1990, LY["furn"]), E.rect(430, 950, 450, 1250, LY["furn"])),),
    (lambda E: A.door_leaf(E, 1180, 1980, 2050, "L"),),
    (lambda E: (A.rfill(E, 2140, 0, 4320, 2050, A.C["wood"]), E.rect(2140, 0, 4320, 2050, LY["furn"], lineweight=35),
                [E.line((x, 0), (x, 2050), "W_ROZW_FAKTURA", color=33) for x in range(2240, 4320, 100)],
                A.rfill(E, 2880, 0, 3620, 1900, A.C["glass"]), E.rect(2880, 0, 3620, 1900, LY["furn"], lineweight=35),
                E.rect(3540, 850, 3570, 1150, LY["furn"])),),
], lwall=(150, 0), rwall=(150, 0), ptol=330, ldepth=1000, floor_prefix="2.", H=2500,
    sdims=[1000, 1180, 1980, 2140, 2880, 3620], odims=[1180, 1980], zdims=[1050, 1200, 1500, 1600, 1900, 2000, 2050],
    levels=[(0, "±0,00"), (2050, "+2,05 sauna"), (2500, "+2,50")],
    nums=[(81, 500, 1500), (82, 1580, 1300), (83, 3250, 1000)])

ITEMS_2 = [
    (71, "Grzejnik łazienkowy elektryczny 600 W (W14) z termostatem", "50 × 120", "K8", "h 0,30…1,50"),
    (72, "Szafka podwieszana 87 z 1 szufladą, blat B1 z umywalką podblatową 60 × 40 + Talis E", "87 × 46", "F2, B1, C2, A1", "LED ŁP2.03.05 pod szafką (nocne)"),
    (73, "Lustro LED 60 × 60, pionowe pasy po bokach (ŁP2.03.04), podgrzewane", "60 × 60", "G2", "+1,15…+1,75 — pod skosem (sufit +1,82)"),
    (74, "Szafka pod skosem 2 × 44 z blatem", "88 × 60 × 87", "F2, B1", "GN61 h 1,10 nad blatem"),
    (75, "Okna dachowe O10 (2 szt.), dolna krawędź ≈ +1,20", "78 × 160", "—", "PB; nad WC i nad wanną"),
    (76, "WC podwieszane na niskim stelażu (pod skosem) + bidetta", "54 × 37", "C1, A1", "stelaż do +1,10, przycisk +0,90"),
    (77, "Wanna przyścienna 180 × 70 z obudową z płytek, bateria ścienna", "180 × 70", "C3, Ś2, A1", "rewizja w obudowie"),
    (78, "Półka pod skosem nad wanną z LED (ŁP2.03.07)", "180 × 20", "B1", "na wierzchu ścianki kolankowej"),
    (79, "Zrzut prania Ø300 do pralni w szafce z klapą", "52 × 60 × 87", "F2", "otwór w stropie (WK-01 z E2)"),
    (80, "Kabina 100 × 100 z drzwiami uchylnymi, termostat, deszczownica, słuchawka", "100 × 100 × 200", "G1, A3", "Ś2 do sufitu"),
    (81, "Kabina — front szklany z drzwiami", "100 × 200", "G1", ""),
    (82, "Drzwi D5 80/205 do holu", "80 × 205", "D5", "KL18 h 1,05 i TS13 h 1,50 obok"),
    (83, "Sauna 210 × 120 × 205: obudowa świerk / olcha, drzwi szklane; sterownik W16 obok drzwi h 1,60", "210 × 120 × 205", "drewno", "piec ≈ 6 kW (W15)"),
]


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    out = [e5.build("E5-05", "Rozwinięcia — łazienka 1.05", "Ściany Ł-A … Ł-D: umywalki z szafką lustrzaną, okno O3, WC, natrysk; płytki 60 × 120",
                    [LA, LB, LC, LD], [(70, 240), (225, 240), (70, 56), (225, 56)], ITEMS_L),
           e5.build("E5-06", "Rozwinięcia — WC gościnne 1.08", "Ściany W-A … W-C: umywalka z lustrem LED, WC na stelażu, drzwi",
                    [WA, WB, WC_], [(70, 240), (225, 240), (70, 56)], ITEMS_W),
           e5.build("E5-07", "Rozwinięcia — łazienka z sauną 2.03 (1/2)", "Ściany P2-A (umywalka pod skosem), P2-C (zrzut prania, kabina), P2-B (WC i wanna przy ściance kolankowej)",
                    [PW, PE, PN], [(70, 240), (225, 240), (70, 56)], ITEMS_2),
           e5.build("E5-08", "Rozwinięcia — łazienka z sauną 2.03 (2/2)", "Ściana P2-D: kabina, wejście, sauna",
                    [PS], [(70, 240)], ITEMS_2)]
    for p, w in out:
        print(p)


if __name__ == "__main__":
    main()
