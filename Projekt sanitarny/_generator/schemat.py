# -*- coding: utf-8 -*-
"""CO-03: schemat technologiczny źródła ciepła i chłodu, CWU i wody (A2, bez skali).
WK-03: schematy rozwinięć instalacji wodociągowej i kanalizacji (A2, bez skali)."""
import json
import math

import co_plans as CP
import sanlib as L

GEN = L.GEN


class Sch:
    def __init__(self, code, title, subtitle):
        self.doc = L.new_doc()
        self.msp = self.doc.modelspace()
        self.sh = L.Sheet(self.msp, "A2", 1.0, (0.0, 0.0), code, title, subtitle=subtitle, scale_txt="—")
        self.code = code

    def ln(self, pts, lay="S-SCH", lw=35):
        e = self.msp.add_lwpolyline(pts, dxfattribs={"layer": lay, "lineweight": lw})
        e.dxf.ltscale = 0.6
        return e

    def t(self, s, x, y, h=1.9, st="OPIS", al="LEFT", lay="S-SCH-OPIS"):
        L.text(self.msp, s, (x, y), h, lay, st, al)

    def box(self, x1, y1, x2, y2, name="", sub="", lay="S-SCH", h=2.2):
        L.rect(self.msp, x1, y1, x2, y2, lay, lineweight=35)
        if name:
            self.t(name, (x1 + x2) / 2, (y1 + y2) / 2 + (1.6 if sub else 0), h, "OPIS-B", "MIDDLE_CENTER")
        if sub:
            for i, s in enumerate(sub.split("\n")):
                self.t(s, (x1 + x2) / 2, (y1 + y2) / 2 - 1.6 - i * 2.4, 1.6, "OPIS", "MIDDLE_CENTER")

    def pump(self, x, y, d="r", label=""):
        self.msp.add_circle((x, y), 3.0, dxfattribs={"layer": "S-SCH", "lineweight": 35})
        k = {"r": 0, "l": 180, "u": 90, "d": 270}[d]
        a = math.radians(k)
        p1 = (x + 2.6 * math.cos(a), y + 2.6 * math.sin(a))
        p2 = (x + 2.6 * math.cos(a + 2.4), y + 2.6 * math.sin(a + 2.4))
        p3 = (x + 2.6 * math.cos(a - 2.4), y + 2.6 * math.sin(a - 2.4))
        self.ln([p1, p2, p3, p1], lw=25)
        if label:
            self.t(label, x + 4, y + 3.2, 1.7, "OPIS-B")

    def valve(self, x, y, vert=False, label="", kind="odc"):
        s = 1.6
        if not vert:
            self.ln([(x - s, y - s * 0.8), (x + s, y + s * 0.8), (x + s, y - s * 0.8), (x - s, y + s * 0.8), (x - s, y - s * 0.8)], lw=25)
        else:
            self.ln([(x - s * 0.8, y - s), (x + s * 0.8, y + s), (x - s * 0.8, y + s), (x + s * 0.8, y - s), (x - s * 0.8, y - s)], lw=25)
        if kind == "zwr":
            self.msp.add_circle((x, y), 0.6, dxfattribs={"layer": "S-SCH"})
        if kind == "3d":
            self.ln([(x - 1.0, y - 1.6), (x + 1.0, y - 1.6), (x, y), (x - 1.0, y - 1.6)], lw=25)
        if label:
            self.t(label, x + 2.2, y + 1.8, 1.5)

    def vessel(self, x, y, label):
        self.msp.add_circle((x, y), 4.0, dxfattribs={"layer": "S-SCH", "lineweight": 35})
        self.ln([(x - 4, y), (x + 4, y)], lw=18)
        self.t(label, x + 5, y - 0.8, 1.6)

    def sv(self, x, y, label):
        self.ln([(x, y), (x, y + 3), (x + 2, y + 4), (x - 2, y + 5), (x + 2, y + 6)], lw=25)
        self.t(label, x + 2.5, y + 3.5, 1.5)

    def sensor(self, x, y, label):
        self.msp.add_circle((x, y), 1.4, dxfattribs={"layer": "S-SCH-STER"})
        self.t(label, x + 2, y - 0.7, 1.5)

    def save(self):
        out = L.OUT / f"{self.code}.dxf"
        self.doc.saveas(out)
        print("zapisano", out, self.sh.window)


def co03():
    s = Sch("CO-03", "Schemat technologiczny — PC, dolne źródło, chłodzenie, CWU, woda",
            "Bez skali • oznaczenia armatury wg PN-EN ISO 10628 (uproszczone) • nastawy i dobory w opisie technicznym rozdz. 3–5")
    pd = json.loads((GEN / "podlogowka.json").read_text(encoding="utf-8"))
    loops = pd["loops"]
    # ---- dolne źródło
    for i, x in enumerate((30, 48, 66)):
        s.ln([(x, 120), (x, 70), (x + 6, 70), (x + 6, 120)], "S-SOL", 50)
        s.t(f"SG{i + 1}", x + 3, 66, 1.8, "OPIS-B", "MIDDLE_CENTER")
    s.t("3 sondy pionowe U, PE100-RC 40×3,7, głęb. 100 m", 26, 60, 1.8)
    s.t("(6 rur w gruncie do 1.14, S-01)", 26, 57, 1.6)
    s.ln([(25, 124), (98, 124)], "S-SCH", 18)
    s.t("ściana fundamentowa 1.14 / teren", 26, 121, 1.5)
    for i, x in enumerate((30, 48, 66)):
        s.ln([(x, 120), (x, 140 + i * 6), (100, 140 + i * 6)], "S-SOL", 35)
        s.ln([(x + 6, 120), (x + 6, 129 + i * 2), (100, 129 + i * 2)], "S-SOL", 35)
    s.box(100, 128, 112, 160, "", "")
    s.t("SOL", 106, 162, 2.2, "OPIS-B", "MIDDLE_CENTER")
    s.t("kolektor 3 obw.,", 98, 168, 1.5)
    s.t("rotametry, zawory", 98, 165.5, 1.5)
    # zasilanie / powrót solanki do PC
    s.ln([(112, 150), (150, 150), (150, 200), (170, 200)], "S-SOL", 50)
    s.ln([(112, 136), (160, 136), (160, 188), (170, 188)], "S-SOL", 50)
    s.valve(122, 150, label="")
    s.valve(122, 136)
    s.box(128, 146, 136, 154, "F", "")
    s.t("filtr / odpowietrzacz", 126, 156, 1.5)
    s.vessel(142, 128, "NW-S 25 l, p0 1,0 bar")
    s.ln([(142, 132), (142, 136)], "S-SOL", 25)
    s.sv(154, 136, "ZB 3 bar")
    s.box(126, 104, 146, 114, "napełnianie", "")
    s.ln([(136, 114), (136, 128)], "S-SOL", 18)
    s.t("glikol propylenowy ~30 % (do −15 °C)", 112, 100, 1.6)
    # PC
    s.box(170, 175, 225, 260, "PC", "solanka–woda 12 kW\n(NIBE S1155-12\nlub równoważna)\npompy solanki i CO,\nzawór 3D CWU,\ngrzałka 7 kW (W6)")
    s.t("B0/W35: 12 kW, COP ≥ 4,5", 172, 172, 1.6)
    s.sensor(178, 266, "BT1 czujnik zewn. (ściana płn.)")
    s.t("Modbus TCP/RTU, SG-Ready (SG1/SG2), EVU, „heat demand” LS01 — PW elektryki 2.11", 172, 270, 1.6, lay="S-SCH-STER")
    s.ln([(198, 260), (198, 268)], "S-SCH-STER", 18)
    # chłodzenie pasywne
    s.box(240, 290, 270, 312, "PCS", "chłodzenie\npasywne")
    s.ln([(150, 200), (150, 300), (240, 300)], "S-SOL", 35)
    s.ln([(160, 188), (160, 296), (240, 296)], "S-SOL", 35)
    s.valve(150, 230, vert=True, kind="3d", label="zawór 3D solanki (PCS)")
    s.sensor(276, 318, "punkt rosy: RH w strefach ch. (LS01–LS03)")
    # wyjście grzewcze PC
    s.ln([(225, 240), (300, 240)], "S-CO-Z", 50)
    s.ln([(225, 228), (290, 228)], "S-CO-P", 50)
    s.valve(240, 240, kind="3d", label="3D CWU (w PC)")
    # zasobnik CWU
    s.box(250, 90, 290, 190, "ZAS", "CWU 400 l\nwężownica PC ≥ 4 m²\nanoda tytanowa\nØ ≤ 700")
    s.ln([(240, 240), (240, 175), (250, 175)], "S-CO-Z", 35)
    s.ln([(246, 228), (246, 120), (250, 120)], "S-CO-P", 35)
    s.ln([(250, 175), (262, 165), (250, 155), (262, 145), (250, 135), (262, 125), (250, 120)], "S-CO-Z", 18)
    s.sensor(294, 150, "BT6 (PC)")
    # bufor
    s.box(300, 200, 318, 270, "BUF", "100 l\n4 króćce\nizol.\nparo-\nszczelna")
    s.ln([(270, 300), (310, 300), (310, 270)], "S-CO-Z", 35)
    s.ln([(270, 304), (314, 304), (314, 270)], "S-CO-P", 35)
    s.t("woda lodowa ≥ θ rosy + 2 K", 272, 307, 1.5)
    s.ln([(290, 228), (290, 210), (300, 210)], "S-CO-P", 35)
    s.ln([(300, 240), (300, 240)], "S-CO-Z", 35)
    # obieg rozdzielaczy
    s.ln([(318, 260), (340, 260)], "S-CO-Z", 50)
    s.ln([(318, 212), (340, 212)], "S-CO-P", 50)
    s.pump(328, 260, "r", "P1 (Δp = const)")
    s.valve(336, 260, kind="zwr")
    s.box(322, 205, 332, 209, "", "")
    s.t("separator magn. + filtr", 318, 202, 1.5)
    s.vessel(330, 190, "NW-CO 25 l, p0 1,0 bar")
    s.ln([(330, 194), (330, 212)], "S-CO-P", 25)
    s.sv(338, 212, "ZB 2,5 bar")
    s.ln([(340, 260), (340, 380), (350, 380)], "S-CO-Z", 50)
    s.ln([(344, 212), (344, 375), (350, 375)], "S-CO-P", 50)
    yy = {"CO01": 370, "CO02": 330, "CO03": 290}
    for m, y in yy.items():
        ls = [l for l in loops if l["man"] == m]
        s.ln([(340, y + 8), (360, y + 8)], "S-CO-Z", 35)
        s.ln([(344, y + 2), (360, y + 2)], "S-CO-P", 35)
        s.box(360, y, 470, y + 12, "", "")
        n = len(ls)
        for i in range(n):
            xx = 364 + i * (102 / max(n, 1))
            s.ln([(xx, y + 12), (xx, y + 16)], "S-CO-Z", 18)
            s.ln([(xx + 2, y + 12), (xx + 2, y + 16)], "S-CO-P", 18)
        s.t(f"{m} — {pd['manifolds'][m]['room']}, {n} obw., Q = {sum(l['Q'] for l in ls)} W, {sum(l['flow'] for l in ls):.0f} l/h",
            360, y - 3, 1.8, "OPIS-B")
        s.t(f"siłowniki NO 24 V ← {pd['manifolds'][m]['ls']} (termostaty TS)", 360, y - 5.6, 1.5, lay="S-SCH-STER")
    s.t("Przewody rozdzielcze: do CO02 i CO03 PE-RT/Al/PE 26×3 (V ≈ 450 l/h, v ≈ 0,4 m/s), do CO01 bezpośrednio.", 345, 395, 1.6)
    s.t("P1: Q ≈ 1,3 m³/h, H ≈ 3,5 m (Δp pętli 5,3 + rozdzielacz 5 + przewody 8 + bufor 1 kPa + zapas).", 345, 392, 1.6)
    # CWU: woda zimna, mieszacz, cyrkulacja
    s.ln([(205, 60), (250, 60), (250, 95)], "S-WZ", 50)
    s.valve(215, 60, kind="zwr", label="")
    s.sv(225, 60, "ZB 6 bar")
    s.vessel(235, 48, "NW-CWU 25 l przepływowe")
    s.ln([(235, 52), (235, 60)], "S-WZ", 25)
    s.ln([(290, 180), (320, 180), (320, 150)], "S-CWU", 50)
    s.box(316, 140, 324, 150, "TMV", "")
    s.t("mieszacz termostatyczny 55 °C", 326, 146, 1.5)
    s.ln([(320, 140), (320, 120), (380, 120)], "S-CWU", 50)
    s.ln([(205, 60), (205, 70), (330, 70), (330, 145), (324, 145)], "S-WZ", 25)
    s.t("CWU → R-W → kuchnia, gałąź wsch., pion S1 (WK-03)", 340, 122, 1.6)
    s.ln([(380, 110), (300, 110), (300, 105), (290, 105)], "S-CYR", 35)
    s.pump(340, 110, "l", "GN30 pompa cyrkulacji")
    s.valve(325, 110, kind="zwr")
    s.t("CYR ← zawory termostatyczne 55 °C na gałęziach", 340, 104, 1.5)
    s.t("dezynfekcja termiczna 1×/tydz. 65 °C (PC + grzałka) — TMV chroni przed poparzeniem", 255, 84, 1.5)
    # przyłącze wody
    xw = 30.0
    s.t("PRZYŁĄCZE WODY PE 40 (wg odrębnego opracowania)", xw, 42, 1.8, "OPIS-B")
    s.ln([(xw, 30), (200, 30)], "S-WZ", 50)
    seq = [("zawór główny", "odc"), ("filtr siatkowy", "f"), ("WM wodomierz (impuls)", "wm"), ("EA zawór antyskażeniowy", "zwr"),
           ("reduktor 4 bar", "red"), ("W7 zawór z napędem (SATEL)", "w7")]
    for i, (nm, k) in enumerate(seq):
        x = xw + 10 + i * 22
        if k == "f":
            s.box(x - 3, 27, x + 3, 33, "", "")
        elif k == "wm":
            s.msp.add_circle((x, 30), 3.0, dxfattribs={"layer": "S-SCH"})
        elif k == "red":
            s.box(x - 2.5, 27.5, x + 2.5, 32.5, "", "")
            s.ln([(x - 2.5, 27.5), (x + 2.5, 32.5)], lw=18)
        else:
            s.valve(x, 30, kind="zwr" if k == "zwr" else "odc")
        s.t(nm, x - 3, 22 - (i % 2) * 3, 1.5)
    s.ln([(176, 30), (176, 50), (190, 50)], "S-WZ-OGR", 35)
    s.t("linia ogrodowa (niezmiękczona): zawór, EA, spust → ZO1–ZO3; DOL elektrozawór → zbiornik deszczówki (przerwa AA)", 150, 53, 1.5)
    s.box(186, 26, 200, 40, "ZM", "")
    s.t("zmiękczacz + by-pass", 186, 42.5, 1.5)
    s.ln([(200, 33), (205, 33), (205, 60)], "S-WZ", 50)
    s.t("ZW zmiękczona → R-W, ZAS, napełnianie (wąż)", 210, 33, 1.5)
    # uwagi
    x0, y = 480.0, 402.0
    s.sh.t("Uwagi", x0, y, 2.8, "S-OPISY", "OPIS-B")
    y -= 5
    for n in ["Krzywa grzewcza: 36 °C przy −22 °C, 30 °C przy 0 °C, 24 °C przy +15 °C (do korekty przy rozruchu).",
              "Chłodzenie pasywne: PC wyłącza sprężarkę, solanka przez PCS; zasilanie podłogi ≥ θ rosy + 2 K, min. 18 °C; łazienki, WC, garaż, 1.03, 1.06, 2.07 zamknięte w trybie chłodzenia (LS).",
              "Bufor pracuje jako sprzęgło: zapewnia min. przepływ PC przy zamkniętych strefach (100 % pętli z siłownikami — wymóg z SO-03 PT).",
              "Solanka: próba ciśnieniowa sond 6 bar przed i po zasypaniu (VDI 4640), płukanie, napełnianie mieszaniną gotową; protokół stężenia.",
              "Rurociągi solanki w 1.14 w izolacji paroszczelnej (kauczuk 19 mm) — temp. 0…5 °C.",
              "CWU: zasobnik 400 l, nastawa 52 °C, dezynfekcja 65 °C; TMV 55 °C; cyrkulacja z zegarem i termostatem.",
              "Woda: ciśnienie wymagane 2,9 bar (WK-01); zawór W7 zamykany przez czujniki zalania ZA01–ZA08 (SATEL)."]:
        y = s.sh.para("• " + n, x0, y, 1.7, 98, "S-OPISY") - 0.8
    s.save()


def wk03():
    s = Sch("WK-03", "Schematy rozwinięć — instalacja wodociągowa (ZW, CWU, CYR) i kanalizacja sanitarna",
            "Bez skali • rzędne: posadzka parteru ±0,00 = 154,00 m n.p.m., posadzka piętra +3,23 • średnice rur wielowarstwowych PE-RT/Al/PE")
    d = json.loads((GEN / "inst.json").read_text(encoding="utf-8"))
    F = {f["id"]: f for f in d["fix"]}
    W = {w["odcinek"]: w for w in d["water"]}
    y0, y1 = 120.0, 230.0      # parter / piętro (woda)
    for y, nm in ((y0, "±0,00 posadzka parteru"), (y1, "+3,23 posadzka piętra")):
        s.ln([(25, y), (400, y)], "S-SCH", 13)
        s.t(nm, 26, y + 1, 1.6)
    s.t("WODA ZIMNA, CWU, CYRKULACJA", 25, 300, 2.8, "OPIS-B")
    # rozdział R-W
    rx = 60.0
    s.box(rx - 10, y0 + 5, rx + 10, y0 + 25, "R-W", "1.14")
    groups = [("kuchnia 1.11", ["Z1", "ZM1"], 100), ("garaż 1.15", ["ZG2"], 140),
              ("gałąź wsch. (1.03, 1.05, 1.08)", ["PR1", "ZG1", "U1", "WC1", "N1", "WC2", "U2"], 175),
              ("pion S1 → 2.03", ["U3", "WC3", "W1", "N2"], 320)]
    for gi, (nm, ids, x) in enumerate(groups):
        w = W.get(nm)
        dz = w["dn_zw"] if w else "16×2"
        dc = w["dn_cw"] if w else "16×2"
        s.ln([(rx + 10, y0 + 20), (x, y0 + 20)], "S-WZ", 35)
        s.ln([(rx + 10, y0 + 15), (x + 2, y0 + 15)], "S-CWU", 35)
        s.t(f"{nm}: ZW {dz}, CWU {dc}", 60, y0 + 75 + gi * 4.5, 1.7, "OPIS-B")
        yy = y0 + 20 if "pion" not in nm else y1 + 10
        if "pion" in nm:
            s.ln([(x, y0 + 20), (x, y1 + 10)], "S-WZ", 35)
            s.ln([(x + 2, y0 + 15), (x + 2, y1 + 6)], "S-CWU", 35)
            s.ln([(x + 4, y1 + 2), (x + 4, y0 + 10), (rx + 10, y0 + 10)], "S-CYR", 25)
            s.t("PION S1: ZW 25, CWU 20, CYR 16", x + 6, (y0 + y1) / 2, 1.6)
        for i, fid in enumerate(ids):
            f = F[fid]
            fx = x + 8 + i * 18
            base = yy
            s.ln([(x, base), (fx, base), (fx, base + 25)], "S-WZ", 25)
            if f["cw"]:
                s.ln([(x + 2, base - 5), (fx + 2, base - 5), (fx + 2, base + 25)], "S-CWU", 25)
            s.msp.add_circle((fx + 1, base + 28), 2.2, dxfattribs={"layer": "S-SCH"})
            s.t(fid, fx - 1, base + 32, 1.6, "OPIS-B")
            s.t(f"h {f['h']}", fx - 1, base + 35, 1.4)
        if "wsch" in nm:
            s.ln([(x + 4, y0 + 10), (rx + 10, y0 + 10)], "S-CYR", 25)
    s.t("cyrkulacja CYR 16×2 — zawory termostatyczne 55 °C na końcach gałęzi wsch. i pionu S1; pompa GN30 w 1.14", 60, y0 + 5, 1.5)
    s.ln([(rx, y0 + 5), (rx, y0 - 10)], "S-WZ", 35)
    s.t("← ZW zmiękczona i CWU z maszynowni (CO-03)", rx + 2, y0 - 9, 1.5)
    # kanalizacja
    k = d["sewer"]
    ky0 = 60.0
    s.t("KANALIZACJA SANITARNA", 25, 100, 2.8, "OPIS-B")
    s.ln([(25, ky0 + 20), (400, ky0 + 20)], "S-SCH", 13)
    s.t("±0,00", 26, ky0 + 21, 1.6)
    s.ln([(40, ky0), (300, ky0), (330, ky0 - 8), (380, ky0 - 8)], "S-KAN", 50)
    s.t("KB Ø110 i=2 % (ZG2, WP2, ZM1, Z1)", 42, ky0 + 2, 1.6)
    s.t("KA Ø110 i=2 % (N1, WC1, U1, WC2, U2)", 160, ky0 + 2, 1.6)
    s.t("→ Ø160 i=1,5 % → S1 → S2 → zbiornik 10 m³", 300, ky0 - 6, 1.6)
    s.ln([(280, ky0), (280, 92)], "S-KAN", 50)
    s.t("KS1 Ø110", 282, 90, 1.7, "OPIS-B")
    s.t("wywiewka nad dach", 282, 87.5, 1.5)
    s.t("piętro: WC3, W1, U3, N2", 282, 84, 1.5)
    s.t("parter: PR1, ZG1, WP1", 282, 81.5, 1.5)
    for i, fid in enumerate(["ZG2", "WP2", "ZM1", "Z1"]):
        x = 50 + i * 22
        s.ln([(x, ky0), (x, ky0 + 20)], "S-KAN", 25)
        s.t(fid + (" AAV" if fid in ("Z1", "ZG2") else ""), x + 1, ky0 + 22, 1.5)
    for i, fid in enumerate(["U2", "WC2", "U1", "WC1", "N1"]):
        x = 160 + i * 22
        s.ln([(x, ky0), (x, ky0 + 20)], "S-KAN", 25)
        s.t(fid + (" AAV" if fid.startswith("WC") else ""), x + 1, ky0 + 22, 1.5)
    s.t(f"ΣDU = {L.fmt(k['sdu'], 1)} l/s, Qww = {L.fmt(k['q'], 2)} l/s (PN-EN 12056-2, K = 0,5); KS1: ΣDU = {L.fmt(k['ks1_sdu'], 1)} l/s.",
        25, 40, 1.7)
    s.t("Rewizje: podstawa KS1, końce KA/KB, S1. Zawory napowietrzające (AAV) DN50/110 w stelażach i szafkach — dostęp przez rewizję.", 25, 36, 1.7)
    s.save()


if __name__ == "__main__":
    co03()
    wk03()
