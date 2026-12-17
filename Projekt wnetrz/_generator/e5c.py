# -*- coding: utf-8 -*-
"""E5 rev. B — rozwinięcia: ściana TV salonu 1.09 i sypialni 1.07, wiatrołap 1.01, garderoba/śluza 1.12."""
import math

import e5
import e5art as A
from e5 import wall, front, LY, TOPU

H = e5.H
PTS_C = {
    "TS08": ((13410, -13100), 1500, "czujnik temperatury nad KL24 (w rev2 −13,85 = pod krawędzią zabudowy TV)", "WE", "T"),
    "TH03": ((13410, -16900), 1500, "czujnik CO₂/RH/T — z dala od kominka (w rev2 −12,95 = przy wkładzie)", "WE", "T"),
    "TS01": ((11380, -4925), 1500, "czujnik temperatury obok KL1 na ścianie (w rev2 punkt poza ścianą)", "WE", "T"),
    "KL12": ((7950, -6525), 1050, "przycisk bramy przy otworze, poza ościeżem (w rev2 x 8,05 = w ościeżu)", "WE", "KL"),
}
e5.E5_PTS.update(PTS_C)


def curtain(E, s0, s1, z0, z1):
    A.rfill(E, s0, z0, s1, z1, A.C["fabric"] if False else (233, 226, 214))
    E.rect(s0, z0, s1, z1, LY["furn"])
    x = s0 + 40
    while x < s1 - 20:
        E.line((x, z0 + 20), (x, z1 - 20), "W_ROZW_FAKTURA", color=8)
        x += 70


def plant(E, c, h=1800, pot=350):
    A.rfill(E, c - pot / 2, 0, c + pot / 2, 380, (42, 42, 42))
    E.rect(c - pot / 2, 0, c + pot / 2, 380, LY["furn"])
    E.line((c, 380), (c, h * 0.75), LY["furn"], lineweight=35)
    for k in range(9):
        a = math.radians(30 + k * 15)
        z = 700 + k * 120
        for sgn in (-1, 1):
            x2, z2 = c + sgn * 260 * math.cos(a), z + 160
            E.poly([(c, z), ((c + x2) / 2, z2 + 40), (x2, z2), ((c + x2) / 2, z2 - 30)], LY["furn"], close=True, color=94)


def fireplace(E, s0, s1, top=2780):
    """Kominek narożny w obudowie GK z płytą konglomeratu: wkład z szybą, półka."""
    A.rfill(E, s0, 0, s1, top, A.C["wall"])
    E.rect(s0, 0, s1, top, LY["furn"], lineweight=35)
    A.rfill(E, s0, 0, s1, 420, A.C["stone"])
    E.rect(s0, 0, s1, 420, LY["furn"])
    A.rfill(E, s0 + 60, 420, s1 - 60, 1050, A.C["black"])
    A.rfill(E, s0 + 110, 470, s1 - 110, 980, (120, 72, 40))
    E.rect(s0 + 60, 420, s1 - 60, 1050, LY["app"], lineweight=35)
    E.rect(s0 + 110, 470, s1 - 110, 980, LY["app"])
    A.rfill(E, s0 - 20, 1050, s1 + 20, 1090, A.C["stone"])
    E.rect(s0 - 20, 1050, s1 + 20, 1090, LY["furn"])


def rtv_cabinet(E, s0, s1, z1=450, n=4):
    for x in (s0 + 60, s1 - 60):
        E.line((x, 0), (x, 100), LY["furn"], lineweight=35)
    w = (s1 - s0) / n
    for k in range(n):
        front(E, s0 + k * w, 100, s0 + (k + 1) * w, z1, None, "F2")


def console(E, s0, s1):
    A.rfill(E, s0, 750, s1, 900, A.C["oak"])
    front(E, s0, 750, s1, 880, None, "F2")
    E.rect(s0, 880, s1, 900, LY["furn"], lineweight=35)


def pouf(E, c, d=440):
    A.fill(E, [(c - d / 2, 30), (c + d / 2, 30), (c + d / 2 - 20, 450), (c - d / 2 + 20, 450)], A.C["fabric"])
    E.poly([(c - d / 2, 30), (c + d / 2, 30), (c + d / 2 - 20, 450), (c - d / 2 + 20, 450)], LY["furn"], close=True)


def oak_panels(E, s0, s1, z1=2780, w=600):
    A.rfill(E, s0, 0, s1, z1, A.C["oak"])
    A.grain(E, s0, 0, s1, z1, 120)
    x = s0 + w
    while x < s1:
        E.line((x, 0), (x, z1), LY["fin"])
        x += w
    E.rect(s0, 0, s1, z1, LY["fin"])


def front_door(E, s0, s1, z1=2300):
    A.rfill(E, s0, 0, s1, z1, A.C["oak"])
    E.rect(s0, 0, s1, z1, LY["open"], lineweight=35)
    E.rect(s0 + 70, 10, s1 - 70, z1 - 70, LY["open"])
    A.rfill(E, s1 - 330, 300, s1 - 230, z1 - 300, A.C["glass"])                                 # przeszklenie pionowe
    E.rect(s1 - 330, 300, s1 - 230, z1 - 300, LY["open"])
    E.rect(s0 + 120, 700, s0 + 150, 1800, LY["app"], lineweight=35)                               # pochwyt
    E.line((s0 + 70, 10), (s1 - 70, z1 / 2), LY["hid"], linetype="DASHED", ltscale=25 * 0.15)
    E.line((s1 - 70, z1 / 2), (s0 + 70, z1 - 70), LY["hid"], linetype="DASHED", ltscale=25 * 0.15)


def wardrobe(E, s0, s1, doors, z1=TOPU, split=2200):
    w = (s1 - s0) / doors
    A.rfill(E, s0, 0, s1, 98, (120, 116, 110))
    E.rect(s0, 0, s1, 98, LY["furn"])
    for k in range(doors):
        h = "L" if k % 2 == 0 else "R"
        front(E, s0 + k * w, 100, s0 + (k + 1) * w, split, h, "F1")
        front(E, s0 + k * w, split, s0 + (k + 1) * w, z1, "U", "F1")


# ---------------------------------------------------------------- ściana TV salonu (x 13,46; y −12,28…−17,30), widok na wsch.
def _s(y):
    return -12280 - y


TVS = wall((13460, -12280), (13460, -17300), title="TV-S  Salon 1.09 — ściana wschodnia (kominek, TV 98″, zabudowa Ś8), widok na wsch.", items=[
    (lambda E: fireplace(E, 0, 670),),
    (lambda E: E.rect(_s(-13450), 0, _s(-13800), 1100, LY["furn"]),),
    (lambda E: A.speaker(E, _s(-13450), _s(-13800), 1100),),
    (lambda E: A.speaker(E, _s(-16310), _s(-16660), 1100),),
    (lambda E: (A.rfill(E, _s(-13830), 550, _s(-16280), 2200, A.C["oak"]), A.grain(E, _s(-13830), 550, _s(-16280), 2200), E.rect(_s(-13830), 550, _s(-16280), 2200, LY["furn"]),
                E.line((_s(-13830) + 30, 2190), (_s(-16280) - 30, 2190), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50),
                E.line((_s(-13830) + 30, 560), (_s(-16280) - 30, 560), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50)),),
    (lambda E: A.tv(E, _s(-13975), _s(-16145), 550, 1770),),
    (lambda E: rtv_cabinet(E, _s(-13833), _s(-16279)),),
    (lambda E: (curtain(E, _s(-17000), _s(-17300), 0, 2640), A.rfill(E, _s(-17000), 2650, _s(-17300), 2800, A.C["wall"]), E.rect(_s(-17000), 2650, _s(-17300), 2800, LY["furn"])),),
    (lambda E: plant(E, _s(-16980) - 250),),
], lwall=(0, 0), rwall=(240, 150), ptol=150, ldepth=1250,
    sdims=[670, _s(-13450), _s(-13800), _s(-13830), _s(-13975), _s(-15060), _s(-16145), _s(-16280), _s(-16310), _s(-16660), _s(-17000)],
    zdims=[450, 550, 1100, 1770, 2200], levels=[(0, "±0,00"), (550, "+0,55"), (1160, "+1,16 oś ekranu"), (2200, "+2,20"), (H, "+2,80")],
    nums=[(84, 335, 1600), (85, _s(-15060), 1150), (86, _s(-15060), 300), (87, _s(-13625), 600), (88, _s(-15060), 2000), (89, 4870, 1300)])

# ---------------------------------------------------------------- ściana TV sypialni (x 13,66; y −17,28…−13,44), widok na zach.
def _b(y):
    return y + 17280


TVB = wall((13660, -17280), (13660, -13441), title="TV-B  Sypialnia 1.07 — ściana zachodnia (komoda, TV 75″, zabudowa Ś8), widok na zach.", items=[
    (lambda E: curtain(E, 0, 300, 0, 2640),),
    (lambda E: (A.rfill(E, _b(-16085), 780, _b(-14385), 2200, A.C["oak"]), A.grain(E, _b(-16085), 780, _b(-14385), 2200), E.rect(_b(-16085), 780, _b(-14385), 2200, LY["furn"]),
                E.line((_b(-16085) + 30, 2190), (_b(-14385) - 30, 2190), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50),
                E.line((_b(-16085) + 30, 790), (_b(-14385) - 30, 790), LY["osw"], linetype="DASHED2", ltscale=25 * 0.4, lineweight=50)),),
    (lambda E: A.tv(E, _b(-15235) - 830, _b(-15235) + 830, 780, 1720),),
    (lambda E: (E.rect(_b(-15875), 0, _b(-14595), 100, LY["furn"]), [front(E, _b(-15875), z0, _b(-14595), z1, None, "F1") for z0, z1 in ((100, 320), (320, 540), (540, 750))]),),
    (lambda E: (A.rfill(E, 3780, 0, 3839, TOPU, A.C["front"]), E.rect(3780, 0, 3839, TOPU, LY["furn"])),),
], lwall=(240, 150), rwall=(0, 0), ptol=150, ldepth=1250,
    sdims=[300, _b(-16085), _b(-15875), _b(-15235), _b(-14595), _b(-14385), 3780],
    zdims=[750, 780, 1720, 2200], levels=[(0, "±0,00"), (750, "+0,75"), (1250, "+1,25 oś ekranu"), (2200, "+2,20")],
    nums=[(90, _b(-15235), 1250), (91, _b(-15235), 430), (92, _b(-15235), 2000), (93, 150, 1300)])

ITEMS_TV = [
    (84, "Kominek narożny: wkład szczelny 4–6 kW, obudowa GK ogniochronna, płyta i półka z konglomeratu", "100 × 67", "B1, Ś1", "S1b doświetla okładzinę"),
    (85, "TV 98″ na wieszaku płaskim we wnęce zabudowy", "217 × 122", "—", "oś ekranu +1,16; GN15 h 1,20 za ekranem"),
    (86, "Szafka RTV na nóżkach, 4 fronty (uchylne / szuflada na sprzęt), wentylowana półka", "245 × 36 × 45", "F2", "GN14 h 0,30 i LAN03 w środku"),
    (87, "Kolumny głośnikowe wolnostojące L / P", "35 × 35 × 110", "—", "kable w peszlu w posadzce (KG1/KG2)"),
    (88, "Zabudowa ściany TV Ś8 z LED góra / dół (S4) — detal D2 na E4-11", "245 × 8 × 165", "F2 (dąb)", "+0,55…+2,20"),
    (89, "Zasłona Wave na karniszu w maskownicy D1 (pakiet przy ścianie), roślina", "pakiet ≈ 30", "T1", "LED S3 w maskownicy"),
    (90, "TV 75″ na wieszaku płaskim", "166 × 95", "—", "oś ekranu +1,25 (oglądanie z łóżka); GN12 h 1,20 za ekranem"),
    (91, "Komoda RTV 3 szuflady", "128 × 38 × 75", "F1", "LAN02 h 0,30, GN57 / GN58 h 0,30 przy ścianie"),
    (92, "Zabudowa ściany TV Ś8 z LED góra / dół (SM7)", "170 × 8 × 142", "F2 (dąb)", "+0,78…+2,20"),
    (93, "Zasłona zaciemniająca na karniszu w maskownicy (SM4)", "pakiet ≈ 30", "T1", ""),
]

# ---------------------------------------------------------------- wiatrołap 1.01
def _e(y):
    return -4920 - y


EA = wall((11520, -4920), (11520, -8560), title="E-A  Wiatrołap 1.01 — ściana wschodnia (lustra LED, konsola, pufa), widok na wsch.", items=[
    (lambda E: oak_panels(E, 0, _e(-7700), TOPU),),
    (lambda E: [A.mirror(E, a, b, 300, 2000, True) for a, b in ((200, 560), (620, 960))],),
    (lambda E: console(E, _e(-6200), _e(-7100)),),
    (lambda E: pouf(E, _e(-7430)),),
], lwall=(120, 0), rwall=(0, 0), ptol=150, ldepth=1000,
    sdims=[200, 560, 620, 960, _e(-6200), _e(-7100), _e(-7700)], zdims=[300, 450, 750, 900, 2000, TOPU],
    levels=[(0, "±0,00"), (900, "+0,90"), (2000, "+2,00"), (H, "+2,80")],
    nums=[(94, 580, 1200), (95, _e(-6650), 820), (96, _e(-7430), 250), (97, 2900, 1700)])
EB = wall((9700, -4920), (11520, -4920), title="E-B  Wiatrołap 1.01 — ściana północna (drzwi wejściowe), widok na płn.", items=[
    (lambda E: front_door(E, 10060 - 9700, 11240 - 9700, 2300),),
    (lambda E: oak_panels(E, 11240 - 9700, 1820, TOPU),),
], lwall=(240, 150), rwall=(120, 0), ptol=150, ldepth=900, sdims=[360, 1540], odims=[360, 1540], zdims=[1050, 1500, 2300],
    levels=[(0, "±0,00"), (2300, "+2,30"), (H, "+2,80")], nums=[(98, 950, 1500)])
EC = wall((9700, -6380), (7800, -6380), title="E-C  Wiatrołap 1.01 — przejście do garażu: ściana z wejściem do garderoby 1.12, widok na płd.", items=[
    (lambda E: A.door_leaf(E, 9700 - 8845, 9700 - 8035, 2050, "R"),),
], lwall=(140, 0), rwall=(300, 0), ptol=150, ldepth=900, sdims=[855, 1665], odims=[855, 1665], zdims=[2050],
    levels=[(0, "±0,00"), (2050, "+2,05")], nums=[(99, 1260, 1100)])
ITEMS_E = [
    (94, "2 lustra pionowe pełnej postaci z LED na krawędziach (K2)", "36 × 170", "G2", "+0,30…+2,00; GN86 zasilanie za lustrem"),
    (95, "Konsola podwieszana z szufladą na klucze", "90 × 30 × 15", "F2", "+0,75…+0,90; GN1 h 0,30 pod konsolą"),
    (96, "Pufa Ø 44", "44 × 45", "T2", ""),
    (97, "Okładzina Ś5 z płyty dąb, panele 60 cm, fuga 5 mm, do +2,78", "—", "Ś5 (F2)", "chroni ścianę strefy wejścia"),
    (98, "Drzwi wejściowe Dz1 z pionowym przeszkleniem i pochwytem", "103 × 230", "jak stolarka (dąb)", "KL1 h 1,05, TS01 h 1,50 obok"),
    (99, "Wejście do śluzy 1.12: drzwi 80/205 otwierane do śluzy, z magnesem do trzymania otwartych (decyzja inwestora)", "80 × 205", "D1 (K2)",
     "zamiast D3 przesuwnych 90 (nie mieszczą się)"),
]

# ---------------------------------------------------------------- garderoba / śluza 1.12 (szafy W, S, E)
GA = wall((9540, -8280), (6580, -8280), title="G-A  Śluza 1.12 — szafa płd. (kurtki, buty), widok na płd.", items=[
    (lambda E: wardrobe(E, 0, 2960, 4),),
], lwall=(120, 0), rwall=(120, 0), ptol=700, ldepth=1100, sdims=[740, 1480, 2220], zdims=[100, 2200, TOPU],
    levels=[(0, "±0,00"), (2200, "+2,20"), (TOPU, "+2,78")], nums=[(100, 1110, 1200)])
GB = wall((6580, -7664), (6580, -6520), title="G-B  Śluza 1.12 — szafa zach., widok na zach.", items=[
    (lambda E: wardrobe(E, 0, 1144, 2),),
], lwall=(120, 0), rwall=(120, 0), ptol=800, ldepth=1100, sdims=[572], zdims=[2200, TOPU], levels=[(0, "±0,00"), (TOPU, "+2,78")],
    nums=[(101, 286, 1200)])
GC = wall((9540, -6520), (9540, -7666), title="G-C  Śluza 1.12 — szafa wsch., widok na wsch.", items=[
    (lambda E: wardrobe(E, 0, 1146, 2),),
], lwall=(120, 0), rwall=(120, 0), ptol=700, ldepth=1100, sdims=[573], zdims=[2200, TOPU], levels=[(0, "±0,00"), (TOPU, "+2,78")],
    nums=[(102, 286, 1200)])
GD = wall((6580, -6520), (9540, -6520), title="G-D  Śluza 1.12 — ściana płn. (wejście z wiatrołapu), widok na płn.", items=[
    (lambda E: (A.rfill(E, 0, 0, 763, TOPU, A.C["front"]), E.rect(0, 0, 763, TOPU, LY["furn"])),),
    (lambda E: A.door_leaf(E, 8035 - 6580, 8845 - 6580, 2050, "L", handle=False, rgb=A.C["wall"]),),
    (lambda E: (A.rfill(E, 2300, 0, 2960, TOPU, A.C["front"]), E.rect(2300, 0, 2960, TOPU, LY["furn"])),),
], lwall=(120, 0), rwall=(120, 0), ptol=150, ldepth=1100, sdims=[763, 1455, 2265, 2300], odims=[1455, 2265], zdims=[1050, 2050, TOPU],
    levels=[(0, "±0,00"), (2050, "+2,05")], nums=[(103, 1860, 1100)])
ITEMS_G = [
    (100, "Szafa płd. 4 × 74: drążki na kurtki (+1,90 / +1,00 i +2,00), szuflady na buty gł. 35 (Z1), nadstawki do +2,78", "296 × 63 × 278", "F1, Z1",
     "GN26 h 0,30 w szafie (suszarka do butów)"),
    (101, "Szafa zach. 2 × 57: półki, kosze na czapki i rękawiczki", "114 × 76 × 278", "F1", ""),
    (102, "Szafa wsch. 2 × 57: odkurzacz, akcesoria psa, półki", "115 × 66 × 278", "F1", ""),
    (103, "Wejście z wiatrołapu: drzwi 80/205 do śluzy, zawiasy od zach., magnes na szafie", "81 × 205", "D1", "KL12 h 1,05 obok (impuls bramy garażu)"),
]


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    out = [e5.build("E5-09", "Rozwinięcia — ściany TV: salon 1.09 i sypialnia 1.07", "Kominek, TV 98″ w zabudowie Ś8 z LED, szafka RTV, kolumny; sypialnia: komoda, TV 75″, Ś8",
                    [TVS, TVB], [(70, 240), (70, 56)], ITEMS_TV),
           e5.build("E5-10", "Rozwinięcia — wiatrołap 1.01", "Lustra pełnej postaci z LED na okładzinie dębowej, konsola, pufa; drzwi wejściowe; wejście do garderoby",
                    [EA, EB, EC], [(70, 240), (275, 240), (70, 56)], ITEMS_E),
           e5.build("E5-11", "Rozwinięcia — śluza / garderoba 1.12", "Szafy płd., zach., wsch. do sufitu; ściana z wejściem",
                    [GA, GB, GD, GC], [(70, 240), (250, 240), (70, 56), (250, 56)], ITEMS_G)]
    for p, w in out:
        print(p)


if __name__ == "__main__":
    main()
