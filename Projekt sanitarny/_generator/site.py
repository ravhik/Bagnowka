# -*- coding: utf-8 -*-
"""S-01: plan sytuacyjny instalacji zewnętrznych (1:200, A2): sondy pionowe i rury solanki, przyłącze wody,
kanalizacja do zbiornika szczelnego (+ rezerwa sieci), kanalizacja deszczowa, zbiornik deszczówki z rozsączaniem,
linia ogrodowa, dolewka, nawadnianie."""
import math

import ezdxf

import base
import co_plans as CP
import sanlib as L

S = 150.0


def e01_transform():
    e1, e2 = (13277.0, -16227.0), (28976.0, -37041.0)
    k1, k2 = (-340.0, 340.0), (18150.0, -17830.0)
    ve = (e2[0] - e1[0], e2[1] - e1[1])
    vk = (k2[0] - k1[0], k2[1] - k1[1])
    s = math.hypot(*vk) / math.hypot(*ve)
    th = math.atan2(vk[1], vk[0]) - math.atan2(ve[1], ve[0])
    c, sn = math.cos(th) * s, math.sin(th) * s
    return lambda p: (k1[0] + c * (p[0] - e1[0]) - sn * (p[1] - e1[1]), k1[1] + sn * (p[0] - e1[0]) + c * (p[1] - e1[1]))


PLOT = [(-5510.0, 7372.0), (22463.0, 7373.0), (22635.0, -32456.0), (-5389.0, -32420.0)]
SONDY = {"SG1": (1800.0, -27200.0), "SG2": (10000.0, -28300.0), "SG3": (17800.0, -27200.0)}
SOL_IN = (1700.0, -9880.0)          # wejście rur solanki — ściana płd. 1.14 (pod zamurowanym otworem drzwi)
COLL = (1700.0, -21500.0)           # punkt zbiorczy tras rur solanki
WATER_PATH = [(-3500.0, 7372.0), (-3500.0, -8900.0), (-340.0, -8900.0)]   # przyłącze PE 40 (wg odrębnego opracowania) → 1.14
TANK = dict(c=(18800.0, 3600.0), w=3200.0, h=2800.0)   # zbiornik szczelny 10 m³ (zewn.)
S1 = (12300.0, -3300.0)
S2 = (12300.0, 3600.0)
SEWER = [(11900.0, -4280.0), S1, S2, (17200.0, 3600.0)]
RESERVE = [S2, (12300.0, 7372.0)]
RAIN_TANK = dict(c=(-2900.0, -19300.0), d=2200.0)
CRATES = (-4600.0, -23600.0, -1200.0, -22400.0)
RS = {"RS1": (-450.0, 450.0), "RS2": (8200.0, 450.0), "RS3": (-450.0, -9750.0), "RS4": (18250.0, -3400.0),
      "RS5": (18250.0, -13300.0), "RS6": (18250.0, -17950.0), "RS7": (8650.0, -17950.0), "RS8": (8650.0, -13450.0),
      "RS9": (2300.0, -13450.0), "RS10": (7950.0, -3500.0)}
RAIN_N = [(18250.0, -3400.0), (18250.0, -2600.0), (8200.0, -2600.0), (8200.0, 1200.0), (-1200.0, 1200.0),
          (-1200.0, -18200.0), (-1800.0, -18200.0)]
RAIN_S = [(18250.0, -13300.0), (18250.0, -18700.0), (8650.0, -18700.0), (2300.0, -18700.0), (-1800.0, -18700.0)]
RAIN_BR = [[(8650.0, -13450.0), (8650.0, -18700.0)], [(2300.0, -13450.0), (2300.0, -18700.0)], [(-450.0, -9750.0), (-1200.0, -9750.0)],
           [(-450.0, 450.0), (-1200.0, 450.0)], [(7950.0, -3500.0), (7950.0, -2600.0)]]
GARDEN = [(2200.0, -9880.0), (2200.0, -10800.0)]                      # wyjście linii ogrodowej → studzienka odwadniająca SO
SO = (2200.0, -10800.0)
GARDEN_LINES = [[SO, (-3200.0, -10800.0), (-3200.0, -11500.0)],
                [SO, (2200.0, -19300.0), (8200.0, -19300.0)],
                [SO, (-2400.0, -10800.0), (-2400.0, 2600.0), (5200.0, 2600.0)]]
ZO = {"ZO1": (5200.0, 2600.0), "ZO2": (8200.0, -19300.0), "ZO3": (-3200.0, -11500.0)}
DOL_LINE = [(-340.0, -9200.0), (-2000.0, -9200.0), (-2000.0, -18200.0)]
NAW = (857.0, -19919.0)
JAC = (9000.0, -24000.0)


def build():
    doc = L.new_doc()
    msp = doc.modelspace()
    sh = L.Sheet(msp, "A2", S, (-11510.0, -50378.0), "S-01", "Plan sytuacyjny — instalacje zewnętrzne sanitarne",
                 subtitle="Sondy gruntowe, przyłącze wody, kanalizacja sanitarna i deszczowa, zbiorniki, linia ogrodowa • 1:150 • wytyczenie geodezyjne przed wykopami",
                 scale_txt="1:150")
    placer = L.Placer(bounds=(*sh.m(21, 12), *sh.m(330, 392)), cell=1500.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1]), *sh.m(sh.tb[2], sh.tb[3] + 2))
    # podkład: granice działki (Z01 / E01) i obrys budynku (K01, K02 obrys piętra)
    tf = e01_transform()
    src = ezdxf.readfile(str(L.GEN / "podklady" / "E01_teren_wyk.dxf"))
    for e in src.modelspace():
        if e.dxf.layer == "REF-PB" and e.dxftype() == "LINE":
            a, b = tf((e.dxf.start.x, e.dxf.start.y)), tf((e.dxf.end.x, e.dxf.end.y))
            L.line(msp, a, b, "S-TEREN", color=8, lineweight=25)
            placer.add_segment(a, b, pad=30)
    L.pline(msp, PLOT, "S-TEREN", close=True, color=1, lineweight=35)
    k = ezdxf.readfile(str(L.GEN / "podklady" / "K01.dxf"))
    for e in k.modelspace():
        if e.dxf.layer == "A_Sciany_PB" and e.dxftype() in ("LWPOLYLINE", "LINE"):
            pts = ([(p[0], p[1]) for p in e.get_points()] if e.dxftype() == "LWPOLYLINE" else
                   [(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)])
            if e.dxftype() == "LWPOLYLINE" and e.closed:
                pts.append(pts[0])
            L.pline(msp, pts, "S-TEREN", color=250, lineweight=18)
    later = []
    T = lambda lines, xy, pref=None, r=400: later.append(lambda: L.put_lines(msp, placer, lines, xy[0], xy[1], r, S, h=1.9, prefer=pref))
    # sondy i rury solanki
    for k_, (x, y) in SONDY.items():
        msp.add_circle((x, y), 300.0, dxfattribs={"layer": "S-SOL", "lineweight": 50})
        msp.add_circle((x, y), 4000.0, dxfattribs={"layer": "S-URZ-ZAKR"}).dxf.ltscale = S
        placer.add_obstacle(x - 350, y - 350, x + 350, y + 350)
        T([f"{k_} sonda pionowa 2U? — nie: pojedyncze U, PE100-RC 40×3,7", "głęb. 100 m, wypełnienie bentonit–cement λ ≥ 2,0"] if False else
          [f"{k_} sonda U, PE100-RC 2×40×3,7, głęb. 100 m", "wypełnienie: bentonit–cement λ ≥ 2,0 W/mK"], (x, y), [(0, 1), (1, 1), (-1, 1)], 450)
        path = [(x, y), (x, COLL[1] - 0.0 if abs(x - COLL[0]) < 1 else -21500.0), (COLL[0], -21500.0)] if x != COLL[0] else [(x, y), COLL]
        for d in (-90.0, 90.0):
            pts = [(p[0] + d, p[1]) if i == 0 else (p[0] + d * (1 if abs(p[0] - x) < 1 else 0), p[1] + (d if abs(p[1] + 21500.0) < 1 else 0)) for i, p in enumerate(path)]
            L.pline(msp, pts, "S-SOL", lineweight=35)
    for d in (-250.0, -150.0, -50.0, 50.0, 150.0, 250.0):
        L.pline(msp, [(COLL[0] + d, COLL[1]), (SOL_IN[0] + d, SOL_IN[1])], "S-SOL", lineweight=25)
    placer.add_polyline([COLL, SOL_IN], pad=300)
    T(["6 × PE100-RC 40×3,7 (3 pętle) do kolektora SOL w 1.14", "głębokość 1,2–1,4 m, spadek 0,5 % do budynku, piasek 10 + 30 cm,",
       "taśma ostrzegawcza; przejście przez fundament — tuleje szczelne (U12)"], ((COLL[0] + SOL_IN[0]) / 2, -15500.0), [(1, 0)], 350)
    # przyłącze wody
    L.pline(msp, WATER_PATH + [(2440.0, -8920.0)], "S-WZ", lineweight=50)
    placer.add_polyline(WATER_PATH, pad=200)
    T(["Przyłącze wody PE 40 — wg odrębnego opracowania i warunków", "dostawcy; głębokość ≥ 1,4 m (strefa przemarzania 1,2 m),",
       "≥ 0,7 m od rur solanki i kanalizacji; wejście pod fundamentem w tulei"], (-3500.0, -2000.0), [(-1, 0), (1, 0)], 300)
    # kanalizacja sanitarna i zbiornik szczelny
    L.pline(msp, SEWER, "S-KAN", lineweight=50)
    placer.add_polyline(SEWER, pad=200)
    L.pline(msp, RESERVE, "S-KAN-POD", lineweight=35).dxf.ltscale = S
    for p, nm in ((S1, "S1"), (S2, "S2")):
        msp.add_circle(p, 300.0, dxfattribs={"layer": "S-KAN", "lineweight": 35})
        placer.add_obstacle(p[0] - 350, p[1] - 350, p[0] + 350, p[1] + 350)
    T(["S1 studzienka PP Ø425, kineta przelotowa"], S1, [(1, 0), (1, -1)])
    T(["S2 studzienka PP Ø425, kineta + odgałęzienie zaślepione", "Ø160 w kierunku ulicy — rezerwa przyszłej sieci (D9)"], S2, [(-1, 0), (-1, 1)])
    cx, cy = TANK["c"]
    L.rect(msp, cx - TANK["w"] / 2, cy - TANK["h"] / 2, cx + TANK["w"] / 2, cy + TANK["h"] / 2, "S-KAN", lineweight=70)
    msp.add_circle((cx, cy), 300.0, dxfattribs={"layer": "S-KAN"})
    placer.add_obstacle(cx - TANK["w"] / 2 - 50, cy - TANK["h"] / 2 - 50, cx + TANK["w"] / 2 + 50, cy + TANK["h"] / 2 + 50)
    T(["ZS zbiornik szczelny 10 m³ (PB/PT), żelbetowy monolityczny lub prefabrykat", "z atestem, właz Ø600 żeliwny, odpowietrzenie Ø110 0,5 m n.p.t.,",
       "sonda poziomu SZ (elektryka); zabezpieczenie przed wyporem (woda gruntowa 1,0 m)", "odległości: granica ≥ 2 m, okna/drzwi ≥ 5 m (WT § 36)"], (cx, cy), [(-1, -1), (0, -1)], 1700)
    T(["Kanał Ø160 PVC-U SN8, i = 1,5 %, przykrycie ≥ 1,0 m", "(płycej — izolacja XPS 5 cm nad rurą)"], (12300.0, 0.0), [(1, 0), (-1, 0)], 250)
    # deszczówka
    for k_, (x, y) in RS.items():
        msp.add_circle((x, y), 150.0, dxfattribs={"layer": "S-DESZCZ", "lineweight": 35})
        placer.add_obstacle(x - 200, y - 200, x + 200, y + 200)
    for path in [RAIN_N, RAIN_S] + RAIN_BR:
        L.pline(msp, path, "S-DESZCZ", lineweight=35).dxf.ltscale = S
        placer.add_polyline(path, pad=150)
    x, y = RAIN_TANK["c"]
    msp.add_circle((x, y), RAIN_TANK["d"] / 2, dxfattribs={"layer": "S-DESZCZ", "lineweight": 70})
    placer.add_obstacle(x - 1150, y - 1150, x + 1150, y + 1150)
    L.rect(msp, *CRATES, "S-DESZCZ", lineweight=35)
    L.pline(msp, [(x, y - 1100), (x, CRATES[3])], "S-DESZCZ", lineweight=35).dxf.ltscale = S
    placer.add_obstacle(*CRATES)
    T(["ZD zbiornik deszczówki 6 m³ (PE, podziemny) z filtrem koszowym,", "pompa zatapialna DZ-P i pływak DZ-S (elektryka), kotwienie: płyta",
       "betonowa + pasy (wypór przy wodzie gruntowej); przelew Ø110 z syfonem"], (x, y), [(1, 0), (1, 1)], 1200)
    T(["RZ skrzynki rozsączające 12 × 0,3 m³ w geowłókninie, dno ≥ 0,4 m", "nad wysokim poziomem wody gruntowej (piaski drobne warstwy 1a)"], ((CRATES[0] + CRATES[2]) / 2, CRATES[1]), [(1, -1), (0, -1)], 400)
    T(["Kanalizacja deszczowa PVC-U Ø160 (Ø110 od rur spustowych), i ≥ 1 %,", "osadniki/rewizje z koszem pod każdą rurą spustową RS1–RS10"], (8000.0, -18700.0), [(0, -1), (1, -1)], 250)
    for k_, (x, y) in RS.items():
        later.append(lambda k_=k_, x=x, y=y: L.put_lines(msp, placer, [k_], x, y, 220, S, h=1.7, bold_first=False))
    # linia ogrodowa, punkty poboru, dolewka, nawadnianie
    L.pline(msp, GARDEN, "S-WZ-OGR", lineweight=35).dxf.ltscale = S
    for gl in GARDEN_LINES:
        L.pline(msp, gl, "S-WZ-OGR", lineweight=35).dxf.ltscale = S
        placer.add_polyline(gl, pad=150)
    msp.add_circle(SO, 250.0, dxfattribs={"layer": "S-WZ-OGR", "lineweight": 35})
    T(["SO studzienka z zaworem spustowym (najniższy punkt linii", "ogrodowej, drenaż żwirowy) — opróżnianie przed zimą"], SO, [(1, 0), (1, 1)], 300)
    for k_, (x, y) in ZO.items():
        L.rect(msp, x - 150, y - 150, x + 150, y + 150, "S-WZ-OGR", lineweight=35)
        placer.add_obstacle(x - 200, y - 200, x + 200, y + 200)
        T([f"{k_} słupek z zaworem ogrodowym i EA (HA)", "linia sezonowa PE 32, gł. 0,6–0,8 m, spadek do SO"], (x, y), [(1, 0), (-1, 0), (0, 1)], 250)
    L.pline(msp, DOL_LINE, "S-WZ-OGR", lineweight=25).dxf.ltscale = S
    T(["DOL dolewka z sieci PE 25 (zawór DOL w 1.14), spadek do zbiornika,", "wylot ponad poziomem przelewu — przerwa powietrzna AA (PN-EN 1717)"], (-2000.0, -13000.0), [(-1, 0), (1, 0)], 200)
    L.pline(msp, [(x - 0 if False else RAIN_TANK["c"][0] + 1100, RAIN_TANK["c"][1]), (NAW[0], RAIN_TANK["c"][1]), NAW], "S-WZ-OGR", lineweight=25).dxf.ltscale = S
    msp.add_circle(NAW, 250.0, dxfattribs={"layer": "S-WZ-OGR"})
    T(["NAW studzienka zaworów nawadniania (8 sekcji, elektryka)", "zasilanie z pompy DZ-P: PE 32 PN10"], NAW, [(1, -1), (1, 0)], 300)
    msp.add_circle(JAC, 1100.0, dxfattribs={"layer": "S-URZ-ZAKR"}).dxf.ltscale = S
    T(["JAC jacuzzi zewnętrzne (D13): napełnianie z ZO2,", "spust wężem na trawnik / do RZ — bez stałych rur"], JAC, [(1, 0), (-1, 0)], 1150)
    for f in later:
        f()
    # tabela / uwagi
    x0, y = 338.0, 392.0
    sh.t("Uwagi do planu instalacji zewnętrznych", x0, y, 3.0, "S-OPISY", "OPIS-B")
    y -= 5.5
    notes = [
        "Podkład: granice działki i obrys budynku wg PB/Z01 (przez E01 PW elektryki). Przed wykopami wytyczenie geodezyjne i inwentaryzacja powykonawcza (sondy, przyłącza, zbiorniki).",
        "Sondy: 3 × 100 m (PT) — odwierty wykonuje firma wiertnicza wg projektu robót geologicznych (Prawo geologiczne i górnicze); test TRT na pierwszym odwiercie potwierdza długość. "
        "Rozstaw ≥ 8 m, od budynku ≥ 4 m, od granic ≥ 4 m, od zbiorników ≥ 3 m. Pętle bez połączeń w gruncie aż do kolektora SOL w 1.14 (każda pętla z rotametrem i zaworami).",
        "Rury solanki i wody krzyżują się pod kątem prostym, odstęp ≥ 0,7 m lub izolacja rur solanki (VDI 4640); rury solanki 1,2–1,4 m p.p.t., w strefie wody gruntowej — wykop z odwodnieniem.",
        "Woda gruntowa 1,0–1,4 m p.p.t. (PW konstrukcji): zbiornik szczelny i zbiornik deszczówki sprawdzić na wypór (min. współczynnik 1,1 przy pustym zbiorniku); "
        "zbiornik PE — płyta kotwiąca i pasy wg producenta, zbiornik żelbetowy — sprawdzenie ciężaru + nadsypka.",
        "Kanalizacja sanitarna: PVC-U lite SN8 Ø160, i = 1,5 % (PT), uszczelki EPDM, podsypka piaskowa 10 cm, obsypka 30 cm nad rurą zagęszczana ręcznie (BN-83/8836-02); "
        "rezerwa przyłączenia do sieci — odgałęzienie zaślepione w S2 i rura osłonowa do granicy (D9).",
        "Kanalizacja deszczowa: dach 300 m², q = 130 l/(s·ha), ψ = 0,95 → Q ≈ 3,7 l/s; Ø160 i ≥ 1 %. Wpusty/rury spustowe wg PB A03 (położenia do potwierdzenia z wykonawcą dachu).",
        "Zbiornik deszczówki 6 m³ ≈ 3 dni podlewania ogrodu 770 m² w suszy; dolewka z sieci DOL tylko przez przerwę powietrzną AA; deszczówka wyłącznie do ogrodu (D6).",
        "Linia ogrodowa: niezmiękczona, za zaworem W7; w 1.14 zawór odcinający, zawór antyskażeniowy i odpowietrzający; przed zimą zamknąć zawór w 1.14 i opróżnić linię przez SO "
        "(przy wysokim stanie wody gruntowej — przedmuchać sprężonym powietrzem).",
    ]
    for n in notes:
        y = sh.para("• " + n, x0, y, 1.9, 240, "S-OPISY") - 0.8
    y -= 3
    sh.t("Legenda", x0, y, 3.0, "S-OPISY", "OPIS-B")
    y -= 5
    for lay, txt in (("S-SOL", "solanka (rury sond)"), ("S-WZ", "przyłącze wody"), ("S-KAN", "kanalizacja sanitarna"),
                     ("S-DESZCZ", "kanalizacja deszczowa"), ("S-WZ-OGR", "linia ogrodowa / dolewka / nawadnianie"),
                     ("S-URZ-ZAKR", "strefa oddziaływania sondy r = 4 m / obrys jacuzzi")):
        sh.ln((x0, y + 0.8), (x0 + 12, y + 0.8), lay)
        sh.t(txt, x0 + 15, y, 1.9, "S-OPISY")
        y -= 4.2
    sh.t("N ↑", 300, 375, 6.0, "S-OPISY", "OPIS-B")
    out = L.OUT / "S-01.dxf"
    doc.saveas(out)
    print("zapisano", out, sh.window)


if __name__ == "__main__":
    build()
