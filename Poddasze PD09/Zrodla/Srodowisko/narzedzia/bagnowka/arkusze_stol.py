# -*- coding: utf-8 -*-
"""P-M-01 — rysunek warsztatowy zabudowy kuchni: ciąg zachodni bez frontów i z frontami, przekroje 1:10, detale 1:5, rozkrój."""
import numpy as np
from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union

from . import rzuty as R
from .cad import Rys, num


def przekroj_mebla(r, m, T, s, p0, rot, L, z, gl, tylko_pom=True, bez=(), mj="mm"):
    """Przekrój pionowy z widokiem w głąb (gl) — kreskowanie wg materiału."""
    w = R.Widok(m, p0, rot, L, 0, z=z, za=gl)
    org = w.zbierz

    def zb(bez_=(), tylko=None):
        out = []
        for c in org(bez_, tylko):
            if c.el is None or c.V[:, 1].max() <= 1:
                continue
            c.V = c.V.copy()
            c.V[:, 1] = np.maximum(c.V[:, 1], 0)
            c._sil = {}
            out.append(c)
        return out
    w.zbierz = zb
    w.rysuj(r, T, s, bez=bez, uprosc=.5)
    okno = box(0, z[0], L, z[1])
    u = np.array([np.cos(np.radians(rot)), np.sin(np.radians(rot))])
    for (i, mt), g in R.przekroj_plaski(m, p0, rot, L, bez=bez).items():
        g = affinity.translate(g.intersection(okno), *T)
        if g.is_empty:
            continue
        if i == "SCIANY":
            r.wypelnij(g, (255, 255, 255))
            from shapely.geometry import LineString
            lin = LineString([tuple(p0), (p0[0] + u[0] * L, p0[1] + u[1] * L)])
            for rodz, mat in (("rdzen", "SILIKAT"), ("ociep", "EPS")):
                q = lin.intersection(m.mury(400, rodz))
                for k in getattr(q, "geoms", [q]):
                    if k.is_empty:
                        continue
                    ss = sorted((np.array(pt) - np.array(p0)) @ u for pt in k.coords)
                    h = g.intersection(affinity.translate(box(ss[0], -1e4, ss[-1], 1e4), *T))
                    r.kreskuj(h, mat, s)
                    r.linie(h.boundary, "A-SCIANA-PRZEKROJ" if rodz == "rdzen" else "A-SCIANA-WYKONCZ")
            r.linie(g.boundary, "A-SCIANA-WYKONCZ", lineweight=25)
        elif i == "PLYTA-GRUNT":
            for a, b, q in ((-90, -20, "ZELBET"), (-290, -90, "EPS")):
                h = g.intersection(box(-1e6, T[1] + a, 1e6, T[1] + b))
                r.wypelnij(h, (255, 255, 255))
                r.kreskuj(h, q, s)
                r.linie(h.boundary, "A-SCIANA-WYKONCZ")
        elif mt in ("F1", "F2", "F3", "COK"):
            r.wypelnij(g, (255, 252, 244))
            for q in getattr(g, "geoms", [g]):
                a, b, c, d = q.bounds
                r.wypelnij(q, desen="ANSI31", skala=.16 * s, kat=0 if (c - a) > (d - b) else 90, w="A-SCIANA-KRESK")
            r.linie(g.boundary, "W-ZABUDOWA", lineweight=35)
        else:
            rgb = {"B1": (214, 208, 198), "Ś7": (214, 208, 198), "SZKLO": (205, 224, 232)}.get(mt) or tuple(int(v * .55 + 115) for v in m.mat[mt]["rgb"])
            r.wypelnij(g, rgb)
            r.linie(g.boundary, "W-ZABUDOWA" if mt in ("B1", "Ś7") else "A-KONTUR", lineweight=35)


def m01(m):
    s = 10
    r = Rys("A1", "P-M-01", "Rysunek warsztatowy — ciąg zachodni kuchni (KA)", "Wymiary w mm; korpusy płyta 18 mm, fronty MDF 19 mm lakier F1, fuga 3 mm; przed produkcją potwierdzić wymiary z natury po tynkach i posadzkach", "Stolarka meblowa", "1:10, 1:5", m, stadium="PILOTAŻ — warsztatowy")
    c = m.ciagi["KA"]
    o = c.c["pocz"]
    X = lambda T, a, b: (T[0] + a, T[1] + b)
    # 1. widok frontów  2. widok korpusów bez frontów
    M = [0, 15, 615, 1215, 1815, 2615, 3215, 3550, 3570]
    fr = {e.id: [q for q in e.czesci if q.nazwa == "front" or "uchwyt" in q.nazwa] for e in m.elementy if e.meta.get("ciag") == "KA"}
    for k, (T, tyt) in enumerate((((0, 0), "1  Widok frontów"), ((3980, 0), "2  Widok korpusów (bez frontów)"))):
        w = R.Widok(m, (2640, -13185), 90, 3575, 760, z=(0, 915))
        org = w.zbierz

        def zb(bez=(), tylko=None, org=org, k=k):
            return [q for q in org(bez, tylko) if not (k == 1 and (q.nazwa == "front" or "uchwyt" in q.nazwa)) and q.el.grupa in ("zabudowa", "wyposazenie") and q.el.id not in ("K-EKSPRES", "K-CZAJNIK", "K-OKAP")]
        w.zbierz = zb
        if k == 1:
            for e in m.elementy:                                           # elementy wewnętrzne pokazywane tylko na tym widoku
                if e.meta.get("ciag") == "KA":
                    for q in e.czesci:
                        q._w = q.widok
                        q.widok = True
        w.rysuj(r, T, s, kolory=True, uprosc=.5)
        if k == 1:
            for e in m.elementy:
                if e.meta.get("ciag") == "KA":
                    for q in e.czesci:
                        q.widok = q._w
        r.linia(X(T, -60, 0), X(T, 3650, 0), "A-SCIANA-PRZEKROJ", lineweight=70)
        r.linia(X(T, 0, -40), X(T, 0, 1000), "A-SCIANA-PRZEKROJ", lineweight=50)
        r.wymiary([T[0] + v for v in M], T[1] - 12 * s, s, "x", T[1] - 10, j="mm")
        r.wymiary([T[0] + v for v in (0, 3570)], T[1] - 20 * s, s, "x", T[1] - 10, j="mm")
        r.wymiary([T[1] + v for v in ((0, 98, 268, 579, 890, 910) if k == 0 else (0, 100, 118, 872, 890, 910))], T[0] - 12 * s, s, "y", T[0] - 10, j="mm")
        r.tekst(f"{tyt}   1:{s}", X(T, 0, 1010), 3.0, s, "L", gr=True)
        for md in c.c["moduly"]:
            p = X(T, 15 + md["x"] + md["szer"] / 2, 955)
            r.tekst(md["id"], p, 2.5, s, "MC", "W-NUMER", gr=True)
    # 3. przekroje A-A (szuflady), B-B (zlew)
    T3 = (0, -2500)
    przekroj_mebla(r, m, T3, s, (2150, -12870), 0, 1250, (-300, 1500), 330)
    r.tekst(f"A–A  Przez szafkę z szufladami KA-1   1:{s}", X(T3, 0, 1530), 3.0, s, "L", gr=True)
    T4 = (2050, -2500)
    przekroj_mebla(r, m, T4, s, (2150, -11110), 0, 1250, (-300, 1500), 420)
    r.tekst(f"B–B  Przez szafkę zlewozmywakową KA-4   1:{s}", X(T4, 0, 1530), 3.0, s, "L", gr=True)
    for T in (T3, T4):
        r.wymiary([T[0] + v for v in (30, 230, 470, 485, 510, 1070, 1089, 1111)], T[1] - 300 - 8 * s, s, "x", T[1] - 300, j="mm")
        r.wymiary([T[0] + v for v in (485, 1111)], T[1] - 300 - 16 * s, s, "x", T[1] - 300, j="mm")
    r.wymiary([T3[1] + v for v in (0, 98, 268, 579, 890, 910, 1460)], T3[0] + 1111 + 14 * s, s, "y", T3[0] + 1115, j="mm", strona=-1)
    r.wymiary([T4[1] + v for v in (0, 450, 500, 690, 910)], T4[0] + 1111 + 14 * s, s, "y", T4[0] + 1115, j="mm", strona=-1)
    for T, zb in ((T3, (((495, 1300), 1440, "okładzina Ś7 20"), ((1000, 900), 1060, "blat B1 20, nawis 22"), ((1080, 720), 800, "front F1 19, fuga 3"), ((700, 300), 420, "szuflada LEGRABOX M / C, NL 500"), ((514, 380), 300, "plecy HDF 8 w nucie 9"), ((1032, 50), 60, "cokół 98, cofnięty 50"), ((800, -10), -60, "gres P1, wylewka z ogrzewaniem"))),
                  (T4, (((270, 1300), 1440, "O1 FIX — szyba od blatu"), ((650, 1250), 1330, "bateria CATRIS-S, otwór Ø 35"), ((420, 900), 1150, "blat wchodzi w ościeże do ramy"), ((1060, 885), 1000, "kątownik alu 20 × 20 pod krawędzią"), ((1010, 780), 830, "ETAGON 700-U, wycięcie 700 × 400 R20"), ((800, 400), 420, "filtr RO 19 × 37 × 42, GN20 z boku"), ((560, 500), 240, "zawory ZW, CW h 50; K DN50 h 45")))):
        for q, yy, t in zb:
            r.odnosnik(X(T, *q), X(T, 1360, yy), t, s)
    # 4. detal 1:5 — krawędź blatu, front, uchwyt
    d = 5
    T5 = (4200, -2350)
    przekroj_mebla(r, m, T5, d, (3080, -12870), 0, 240, (640, 960), 120)
    r.tekst("D1  Krawędź blatu i uchwyt U1   1:5", (T5[0], T5[1] + 985), 3.0, d, "L", gr=True)
    r.wymiary([T5[0] + v for v in (140, 159, 181)], T5[1] + 640 - 8 * d, d, "x", T5[1] + 640, j="mm")
    r.wymiary([T5[1] + v for v in (872, 886, 890, 910)], T5[0] + 181 + 12 * d, d, "y", T5[0] + 181, j="mm", strona=-1)
    T6 = (5000, -2350)
    przekroj_mebla(r, m, T6, d, (3080, -12870), 0, 240, (-60, 260), 120)
    r.tekst("D2  Cokół i LED Ku3   1:5", (T6[0], T6[1] + 285), 3.0, d, "L", gr=True)
    r.wymiary([T6[0] + v for v in (93, 109, 140, 159)], T6[1] - 60 - 8 * d, d, "x", T6[1] - 60, j="mm")
    r.wymiary([T6[1] + v for v in (0, 98, 101.5, 118)], T6[0] + 159 + 14 * d, d, "y", T6[0] + 159, j="mm", strona=-1)
    for q, yy, t in (((60, 900), 950, "blat B1 konglomerat 20"), ((100, 881), 915, "listwa wieńca 18 × 80"), ((176, 882), 845, "uchwyt U1 alu, na górnej krawędzi frontu"), ((150, 760), 780, "front F1 MDF 19, lakier"), ((160, 888), 810, "fuga 4 pod blatem na chwyt")):
        r.odnosnik((T5[0] + q[0], T5[1] + q[1]), (T5[0] + 265, T5[1] + yy), t, d)
    for q, yy, t in (((150, 200), 215, "front F1 19"), ((60, 109), 160, "dno korpusu 18"), ((148, 100), 60, "profil LED Ku3 2700 K, opal"), ((101, 50), 25, "cokół 16 × 98, uszczelka dołem"), ((40, -10), -20, "gres P1 na kleju")):
        r.odnosnik((T6[0] + q[0], T6[1] + q[1]), (T6[0] + 265, T6[1] + yy), t, d)
    r.rzutnia(24, 424, 795, 138, (3750, 420), s)
    r.rzutnia(24, 172, 414, 246, (1960, -1930), s)
    r.rzutnia(442, 300, 134, 118, (T5[0] + 185, T5[1] + 800), d)
    r.rzutnia(442, 176, 134, 118, (T6[0] + 185, T6[1] + 100), d)
    # 5. rozkrój
    wi, sc = [], {}
    for f in c.formatki:
        k = (f["element"], f["dl"], f["szer"], f["grub"], f["mat"], f["obrzeze"])
        sc.setdefault(k, []).append(f["modul"].replace("KA-", ""))
    f1 = lambda v: f"{v:.0f}" if isinstance(v, (int, float)) and abs(v - round(v)) < .05 else f"{v}".replace(".", ",")
    for k, mo in sc.items():
        wi.append([k[0], f1(k[1]), f1(k[2]), f1(k[3]), str(len(mo)), k[4], k[5], ", ".join(sorted(set(mo)))])
    pol = (len(wi) + 1) // 2
    kol = [("Element", 62), ("Dł.", 18), ("Szer.", 30), ("Gr.", 12), ("Szt.", 12), ("Mat.", 14), ("Obrzeże", 44), ("Moduły", 36)]
    y = r.tabela(580, 418, kol, wi, 2.2, .9, f"ROZKRÓJ CIĄGU KA — {sum(len(v) for v in sc.values())} elementów [mm]")
    ok = {}
    for q in c.okucia:
        ok[q["okucie"]] = ok.get(q["okucie"], 0) + q["szt"]
    r.tabela(26, 160, [("Okucia", 74), ("Szt.", 12)], [[k, str(v)] for k, v in ok.items()], 1.8, .7, "OKUCIA")
    yy = 157
    r.pt("ZASADY WYKONANIA", 124, yy, 2.5, gr=True)
    yy -= 3
    for t in ("Szuflady: min. głębokość wewnętrzna korpusu = NL + 3 mm (503 mm) — jest 550 mm. Wymiary ścian tylnych szuflad wg karty Blum dla typu N/M/C/F.",
              "Szafka KA-4 bez pleców i wieńca (zlew podblatowy); krawędzie cięć zabezpieczyć silikonem; kątownik pod przednią krawędzią blatu.",
              "Szafka KA-5 to sam front zmywarki; wycięcie w boku KA-6 na wąż, gniazdo GN19 w KA-6.", "Płyta indukcyjna: wycięcie 560 × 490, 55 mm od przedniej krawędzi; pod płytą szuflada z przegrodą — szczelina wg DTR modelu.",
              "Za korpusami 25 mm luzu na przewody i krzywizny ściany; blenda płd. 15 mm docinana na miejscu."):
        yy = r.pakapit("• " + t, 124, yy, 268, 2.0) - .8
    return r
