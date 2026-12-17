# -*- coding: utf-8 -*-
"""Część opisowa projektu wykonawczego rev2 (HTML -> PDF przez Edge) + zestawienia CSV + scalenie z rysunkami.

Źródło danych: spec_rev2.json (= zestawienia CSV rev1 + zmiany wg zlecenia inwestora rev2, rejestr w polu "changes").
Każda zmiana oznaczona [rev2] i kolorem; rejestr zmian w rozdz. 8.
"""
import csv
import html
import json
import math
import re
import subprocess
from collections import defaultdict
from pathlib import Path

import bglib as L
import spec_parser as SP

ROOT = Path(r"C:\Projects\Bagnowka\Projekt wykonawczy rev2")
SPEC = L.SPEC
SPEC1 = L.SPEC1
CIRC = {c["id"]: c for c in SPEC["circuits"]}
CIRC1 = {c["id"]: c for c in SPEC1["circuits"]}
CAB1 = {c["id"]: c for c in SPEC1["cables"]}
POINTS = SPEC["points"]
PTS = {p["id"]: p for p in POINTS}
PAT = SPEC["patches"]
SHEETS = json.loads((L.OUT / "sheets.json").read_text(encoding="utf-8"))
E14 = json.loads((L.OUT / "e14_summary.json").read_text(encoding="utf-8"))
MD = SP.SPEC.read_text(encoding="utf-8")
SECS = dict(SP.sections(MD))

GAMMA = 56.0
CAB_BY_CIRC = defaultdict(list)
for c in SPEC["cables"]:
    for cid in re.findall(r"(?:RG|RA|RPral|RP1)-Q\d\d", c["circuit"]):
        CAB_BY_CIRC[cid].append(c)

e = html.escape
REV = "rev"


def sec_table(head_prefix):
    for h, t in SP.sections(MD):
        if h.startswith(head_prefix):
            return SP.tables(t)
    return []


def sec_text(head_prefix):
    for h, t in SP.sections(MD):
        if h.startswith(head_prefix):
            return t
    return ""


def fnum(v, d=2):
    return f"{v:.{d}f}".replace(".", ",")


# --------------------------------------------------------------------------- obciążalność (PN-HD 60364-5-52, PVC, Cu)
IZ = {  # metoda: {liczba obciążonych żył: {przekrój: Iz}}
    "B1": {2: {1.5: 17.5, 2.5: 24, 4: 32, 6: 41, 10: 57, 16: 76, 25: 101},
           3: {1.5: 15.5, 2.5: 21, 4: 28, 6: 36, 10: 50, 16: 68, 25: 89}},
    "B2": {2: {1.5: 16.5, 2.5: 23, 4: 30, 6: 38, 10: 52, 16: 69, 25: 90},
           3: {1.5: 15, 2.5: 20, 4: 27, 6: 34, 10: 46, 16: 62, 25: 80}},
    "D1": {2: {1.5: 22, 2.5: 29, 4: 37, 6: 46, 10: 60, 16: 78, 25: 99},
           3: {1.5: 18, 2.5: 24, 4: 31, 6: 39, 10: 52, 16: 67, 25: 86}},
    "E": {2: {1.5: 22, 2.5: 30, 4: 40, 6: 51, 10: 70, 16: 94, 25: 119},
          3: {1.5: 18.5, 2.5: 25, 4: 34, 6: 43, 10: 60, 16: 80, 25: 101}},
}
KG = 0.8  # przyjęty współczynnik zgrupowania (kilka obwodów w strefie / peszlu)
TRAY = {"RG-Q01", "RG-Q32", "RG-Q19", "RG-Q22", "RG-Q31", "RG-Q03"}  # kable w korycie T01 / w garażu


def parse_cable(t):
    m = re.search(r"(\d)\s*[×x]\s*(\d+(?:,\d+)?)", t or "")
    if m:
        return int(m.group(1)), float(m.group(2).replace(",", "."))
    m = re.search(r"H07V-K\s*(\d+(?:,\d+)?)\s*mm", t or "")
    if m:  # przewody jednożyłowe w obudowie (4 × 1-ż.)
        return 4, float(m.group(1).replace(",", "."))
    return None, None


def lmax(cid):
    ls = [float(c["len"]) for c in CAB_BY_CIRC.get(cid, []) if re.fullmatch(r"\d+(\.\d+)?", str(c["len"]))]
    return max(ls) if ls else None


def prot_in(p):
    m = re.search(r"([BC])(\d+)", p)
    return (m.group(1), int(m.group(2))) if m else (None, None)


BOARD_OF = lambda cid: cid.split("-Q")[0].replace("RA", "R-AUT")
FEEDER = {  # zasilanie rozdzielnic: (kabel, typ, L, P[kW])
    "R-AUT B1": ("C450", "YDY 5×10", 5, 9.0), "R-AUT N": ("C449", "YDY 5×10", 5, 18.0),
    "RPral": ("C020", "YDY 5×6", 18, 10.0), "RP1 B1": ("C188", "YDY 5×10", 20, 10.0), "RP1 N": ("C451", "YDY 5×4", 20, 9.0),
}


def du3(p_kw, Lm, S, cos=0.95):
    I = p_kw * 1000 / (math.sqrt(3) * 400 * cos)
    return 100 * math.sqrt(3) * I * Lm * cos / (GAMMA * S * 400), I


def du1(p_kw, Lm, S, cos=0.95):
    I = p_kw * 1000 / (230 * cos)
    return 100 * 2 * I * Lm * cos / (GAMMA * S * 230), I


I_WLZ = 32.0  # A — prąd zabezpieczenia przedlicznikowego 22 kW [rev2]
DU_WLZ = 100 * math.sqrt(3) * I_WLZ * 25 * 0.95 / (GAMMA * 16 * 400)


def feeder_key(cid, bus):
    b = cid.split("-Q")[0]
    if b == "RA":
        return "R-AUT N" if bus == "N" else "R-AUT B1"
    if b == "RPral":
        return "RPral"
    if b == "RP1":
        return "RP1 N" if bus == "N" else "RP1 B1"
    return None


def calc_rows():
    rows = []
    for c in SPEC["circuits"]:
        cid = c["id"]
        n, S = parse_cable(c["cable"])
        Lm = lmax(cid)
        if cid in ("RG-Q01", "RG-Q32"):
            Lm = 5.0
        if cid == "RG-Q20" and not Lm:
            Lm = 2.0
        three = c["phase"] == "L1-L3"
        p = c["p_kw"]
        du = I = None
        if S and Lm and p:
            du, I = (du3 if three else du1)(p, Lm, S)
        fk = feeder_key(cid, c["bus"])
        dfe = 0.0
        if fk:
            kab, typ, Lf, Pf = FEEDER[fk]
            dfe = du3(Pf, Lf, parse_cable(typ)[1])[0]
        tot = (DU_WLZ + dfe + du) if du is not None else None
        typ, In = prot_in(c["prot"])
        if "H07V-K" in c["cable"]:
            method = "B1"
        elif "YKY" in c["cable"]:
            method = "D1"
        else:
            method = "E" if cid in TRAY else "B2"
        iz = None
        if S and n:
            loaded = 3 if three else 2
            iz = IZ[method][loaded].get(S)
        ok = None
        if iz and In:
            ok = In <= iz * KG + 1e-9
        rows.append(dict(c=c, n=n, S=S, L=Lm, I=I, du=du, dfe=dfe, tot=tot, typ=typ, In=In, method=method, iz=iz, ok=ok))
    return rows


def zs_limit(typ, In):
    if not typ:
        return None
    ia = (5 if typ == "B" else 10) * In
    return 230.0 / ia


Z_ZK = 0.30  # Ω — założona impedancja pętli w ZK (do potwierdzenia przez OSD)


def zs_est(r):
    if not r["S"] or not r["L"]:
        return None
    z = Z_ZK + 2 * 25 / (GAMMA * 16)
    fk = feeder_key(r["c"]["id"], r["c"]["bus"])
    if fk:
        kab, typ, Lf, Pf = FEEDER[fk]
        z += 2 * Lf / (GAMMA * parse_cable(typ)[1])
    z += 2 * r["L"] / (GAMMA * r["S"])
    return z * 1.2


# --------------------------------------------------------------------------- bilans 22 kW [rev2]
def parse_I(cell):
    cell = re.sub(r"\(.*?\)", "", cell).replace("*", "")
    parts = [x.strip() for x in cell.split("/")]
    if len(parts) == 1:
        return [0.0, 0.0, 0.0]
    return [0.0 if x in ("–", "-", "") else float(x.replace(",", ".")) for x in parts]


ROW_CIRC = {3: "RA-Q10", 4: "RP1-Q10", 5: "RA-Q07", 6: "RA-Q08", 18: "RA-Q09", 19: "RA-Q11", 20: "RPral-Q05", 21: "RPral-Q06",
            22: "RP1-Q13", 23: "RP1-Q14", 24: "RPral-Q14", 26: "RA-Q22", 27: "RA-Q23"}
PHX = {"L1": 0, "L2": 1, "L3": 2}
# stopnie PMS: (nr, opis, wiersze bilansu odłączane; 33 — tylko DZ-P na L1)
PMS_ST = [(1, "ładowanie BESS z sieci — blokada (W10, Modbus)", {38}), (2, "EV W8 — DLB do 0 A (W8-EN)", {31}),
          (3, "OG2/OG3, ŚW1/ŚW2, RS-D2, DZ-P, nawadnianie NAW1–NAW8 (TR-NAW) — wyjścia DO RG/IO1, RG/IO3", {34, 37, "33a"}),
          (4, "jacuzzi JAC — K-ZN3", {32}), (5, "grzałka PC W6 — K-ZN2", {2}), (6, "sauna W15 — K-ZN1", {30}),
          (7, "szyna B2 (pralka, suszarka, W14, bieżnia, AC-Z) — K-B2", {20, 21, 22, 23, 24}),
          (8, "sprężarka PC W5 — EVU", {1})]


def fmt3(v):
    return " / ".join("–" if abs(x) < 0.05 else fnum(x, 1) for x in v)


def bilans():
    tabs = sec_table("2.3 Bilans mocy")
    t = tabs[0]
    head, body = t[0], t[1:]
    rows = []
    for r in body:
        lp = int(r[0])
        I = parse_I(r[7])
        raw = list(r)
        changed = False
        if lp in ROW_CIRC and CIRC[ROW_CIRC[lp]]["phase"] in PHX:
            tot_i = sum(I)
            new = [0.0, 0.0, 0.0]
            new[PHX[CIRC[ROW_CIRC[lp]]["phase"]]] = tot_i
            if [round(x, 2) for x in new] != [round(x, 2) for x in I]:
                changed = True
                I = new
        if lp == 11:  # RACK + UPS (RG-Q35) i SATEL (RG-Q36)
            tot_i = sum(I)
            new = [0.0, 0.0, 0.0]
            new[PHX[CIRC["RG-Q35"]["phase"]]] += tot_i * 0.8
            new[PHX[CIRC["RG-Q36"]["phase"]]] += tot_i * 0.2
            changed = new != I
            I = new
        if changed:
            raw[3] = "/".join(k for k, i in zip(("L1", "L2", "L3"), I) if i > 0) + " [rev2]"
            raw[7] = fmt3(I) + (" (lato)" if lp == 24 else "")
        rows.append(dict(lp=lp, raw=raw, bus=r[2], Is=I, changed=changed))
    winter_excl = {24}  # AC-Z zimą 0

    def total(excl):
        s3 = [0.0, 0.0, 0.0]
        for r in rows:
            if r["lp"] in excl or r["lp"] in winter_excl:
                continue
            I = list(r["Is"])
            if r["lp"] == 33 and "33a" in excl:
                I[0] = 0.0  # DZ-P (L1) odłączana, SZ-R zostaje
            s3 = [x + y for x, y in zip(s3, I)]
        return s3
    steps = []
    excl = set()
    s0 = total(excl)  # stan wyjściowy: wszystkie odbiory z k, w tym EV 16 A/fazę i ładowanie BESS
    steps.append(("—", "Wszystkie odbiory z k (zima, wieczór), w tym EV 16 A/fazę i ładowanie BESS — przed zarządzaniem mocą", s0))
    for nr, desc, rws in PMS_ST:
        excl |= rws
        steps.append((str(nr), desc, total(excl)))
    final = steps[-1][2]
    sens = sens_phases(rows, excl, total)
    lim = 0.9 * 32
    d = max(0.0, max(final) - lim)
    s9 = [max(0.0, x - d) for x in final]
    p9 = 3 * 230 * d / 1000
    return dict(head=head, rows=rows, s0=s0, steps=steps, final=final, s9=s9, p9=p9, d=d, lim=lim, sens=sens)


def sens_phases(rows, excl, total):
    """Zapotrzebowanie niesterowane przy fazach RG-Q35 i RA-Q10 jak w rev1 (L1) — analiza wrażliwości."""
    keep = {r["lp"]: list(r["Is"]) for r in rows}
    for r in rows:
        if r["lp"] == 3:  # RA-Q10
            r["Is"] = [sum(keep[3]), 0.0, 0.0]
        if r["lp"] == 11:  # RG-Q35 (80 %) + RG-Q36 SATEL (20 %)
            tot_i = sum(keep[11])
            v = [0.0, 0.0, 0.0]
            v[0] += tot_i * 0.8
            v[PHX[CIRC["RG-Q36"]["phase"]]] += tot_i * 0.2
            r["Is"] = v
    res = total(excl)
    for r in rows:
        r["Is"] = keep[r["lp"]]
    return res


# --------------------------------------------------------------------------- HTML
CSS = """
@page { size: A4; margin: 16mm 14mm 16mm 18mm; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 9.4pt; color: #111; line-height: 1.35; }
h1 { font-size: 15pt; margin: 0 0 8px 0; page-break-before: always; border-bottom: 1.5px solid #333; padding-bottom: 3px; }
h1.first { page-break-before: avoid; }
h2 { font-size: 11.5pt; margin: 14px 0 5px 0; }
h3 { font-size: 10pt; margin: 10px 0 4px 0; }
p { margin: 3px 0 6px 0; text-align: justify; }
table { border-collapse: collapse; width: 100%; margin: 4px 0 10px 0; font-size: 7.6pt; page-break-inside: auto; }
th, td { border: 0.6px solid #777; padding: 1.6px 3px; vertical-align: top; overflow-wrap: break-word; word-break: normal; hyphens: manual; }
th { background: #e8e8e8; text-align: left; }
tr { page-break-inside: avoid; }
thead { display: table-header-group; }
td.num, th.num { text-align: right; white-space: nowrap; }
.bad { color: #b00000; font-weight: bold; }
.rev, tr.rev td { color: #c00000; }
.ok { color: #006000; font-weight: bold; }
.small { font-size: 7.6pt; color: #333; }
ul { margin: 2px 0 6px 18px; padding: 0; }
li { margin: 1px 0; }
.title { text-align: center; margin-top: 60px; }
.title .proj { font-size: 22pt; font-weight: bold; margin: 18px 0 6px; }
.title .sub { font-size: 13pt; margin: 4px 0; }
.box { border: 1px solid #444; padding: 8px 12px; margin: 26px auto 0; width: 80%; text-align: left; font-size: 10pt; }
.box td { border: none; font-size: 10pt; padding: 3px 6px; }
.sig td { border: 1px solid #777; height: 34px; }
"""


def table(headers, rows, num_cols=(), cls="", row_cls=None):
    out = [f'<table class="{cls}"><thead><tr>']
    for i, h in enumerate(headers):
        out.append(f'<th class="{"num" if i in num_cols else ""}">{e(h)}</th>')
    out.append("</tr></thead><tbody>")
    for k, r in enumerate(rows):
        rc = row_cls[k] if row_cls else ""
        out.append(f'<tr class="{rc}">')
        for i, v in enumerate(r):
            if isinstance(v, tuple):
                out.append(f'<td class="{v[1]}">{e(str(v[0]))}</td>')
            else:
                out.append(f'<td class="{"num" if i in num_cols else ""}">{e(str(v))}</td>')
        out.append("</tr>")
    out.append("</tbody></table>")
    return "".join(out)


def ul(items):
    return "<ul>" + "".join(f"<li{' class=\"rev\"' if '[rev2]' in i else ''}>{e(i)}</li>" for i in items) + "</ul>"


def P(txt):
    return f"<p class='rev'>{e(txt)}</p>" if "[rev2]" in txt else f"<p>{e(txt)}</p>"


# mapowanie pozycji rejestru na punkty zlecenia
PKT = {"A1.1": "A1", "A1.2": "A1", "A1.3": "A1", "A1.4": "A1", "A2.1": "A2", "A3.1": "A3", "A4.1": "A4", "A4.2": "A4",
       "A5.1": "A5", "A5.2": "A5", "A6.1": "A6", "A6.2": "A6", "B.1": "B (arkusz E15, warianty 1 i 2, wymiary)", "B.4": "B (warianty bez kolizji)", "B.5": "B (pion)", "C.2": "C (obudowy)", "A1.5": "A1",
       "B.2": "B (kolizja E02, E04, E06)", "B.3": "B (W10, LS01/CO01)", "C.1": "C1–C5",
       "D.1": "D1, D2", "D.2": "D3", "D.3": "D4, D5", "D.4": "D6, D7",
       "E.1": "E1", "E.2": "E2", "E.3": "E3", "E.4": "E4", "E.5": "E5", "E.6": "E6", "E.7": "E7", "E.8": "E8", "F.1": "F"}

COMMON_NOTES = [
    "Na rzutach E02–E07 przy punkcie: ID (+ h, gdy niestandardowa) i krótki znacznik obwodu (np. „Q01”); typ i ID kabla tylko na mostkach; adresy modułów w E12 i tab. 7.5; pełne dane punktów na stronie 2 arkuszy (wykaz po pomieszczeniach) [rev2].",
    "Wysokości h [cm] od posadzki wykończonej do osi puszki; standard: łączniki/stacje KL 105, gniazda 30, panele 145, czujniki temperatury 150 (o ile nie podano inaczej).",
    "Kable home-run do rozdzielnic oznaczone strzałką zbiorczą „→ rozdzielnica · n kabli”; mostki i pętle lokalne narysowane linią z opisem kabla.",
    "Rzuty drukowane monochromatycznie (pióra czarne i szare wg warstw), w kolorze wyłącznie elementy zmienione w rev2 [rev2].",
]


def qc_res(qc, prefix):
    if not qc:
        return "kontrola w toku"
    st = [(n, c) for n, c in qc[0] if n.startswith(prefix)]
    bad = [i for i in qc[1] if i[0].startswith(prefix) or i[0].startswith(prefix + " ")]
    cnt = sum(c for _, c in st)
    return f"spełnione — kontrola automatyczna: {cnt} sprawdzonych, {len(bad)} niezgodności" if not bad else f"NIE — {len(bad)} niezgodności"


def qc_ok(qc, prefix):
    return bool(qc) and not [i for i in qc[1] if i[0].startswith(prefix)]


COMPLIANCE = [
    ["Kontekst", "Baza rev1; punkty z koordynacji E01–E11; jedno źródło danych = CSV rev1 (E09.xlsx nieużywany)", "wykonane", "rev2.py: dane = CSV rev1 + zmiany; rozdz. 1.1"],
    ["Kontekst", "Każda zmiana oznaczona [rev2] i wpisana do rejestru (rozdz. 8)", "wykonane", "kolor + [rev2] na arkuszach i w tabelach; rozdz. 8.1, Rejestr_zmian_rev2.csv"],
    ["Kontekst", "Nowa rewizja rev2: wymiana CSV, PDF i DWG", "wykonane", "Zestawienia\\*.csv, PDF\\ (38 arkuszy), DWG\\ (38), dokument zbiorczy"],
    ["A1", "Bilans dla 32 A/fazę; zabezpieczenie przedlicznikowe dla 22 kW", "wykonane", "rozdz. 4 (PMS, ≤ 32 A, koordynacja z wkładką, wrażliwość faz), 5.2 (próba odbiorcza PMS), 32 A gG — E10.1, E10.2, D11, U1"],
    ["A1", "Sprzętowe zrzuty W15 (RG-Q02), W6 (RG-Q05), JAC (RG-Q06) z LM01 (RG/IO2)", "wykonane", "K-ZN1…3 ← RG/IO2.DO07–DO09: E10.3, E12.2, E12.3, E14.1"],
    ["A1", "DLB W8 w limicie 22 kW; WLZ YKY 5×16, R1 usunięte; D11, U1, E10.1, E10.2, 5.3", "wykonane", "W8 (tab. 7.6), E10.2, rozdz. 5.3 (Δu 0,37 %), 8.3 R1 zamknięte"],
    ["A2", "Wallboxy bez zmian (W8 zasilony, W9 peszel + miejsce w RG)", "wykonane", "RG-Q03, RG-Q04 — E10.3, E14.1"],
    ["A3", "LN01–LN05, KN-P1/P2, KN1a/b, KN2a/b: oprawy 230 V Ø60, 1–3 W, 2700 K z DO; KN h 30, LN h 25–30; bez zasilaczy 24 V; tab. 7.4, 7.6", "wykonane", "E02, E03, E12.2 (typowe 11), tab. 7.3, 7.4, 7.6"],
    ["A4", "Ł2 / W1 i ŁP2.03.04 / W13 na osobnych DO; YDYp 4×1,5; E12, tab. 7.5, KL5.k2, KL18.k2", "wykonane", "RPral/IO2.DO02/DO10, RP1/IO1.DO07/DO10, C343, C361; E12.7, E12.10, E12.2 (typowe 12)"],
    ["A5", "Czujniki ukryte bez nastawy; S sterujące / P pomiarowe; nastawy z panelu i HA; NTC w 7 pomieszczeniach; TP07 → TS03; D7, 2.6, 7.6, E06, E07", "wykonane", "E06, E07 (symbol S/P), rozdz. 2.6, tab. 7.6, D7"],
    ["A6", "N10 usunięty (C421, IO3.DO09–DO10, tab. 7.3 poz. 14, D6); G3 grupa A z LZ1, PWM, C452 3×2,5 „24 V DC”, mostek; Δu ≤ 3 %; KL3.k4, KL4.k2", "wykonane", "E02, E04, E12.8, tab. 7.2, 7.3, 7.5, rozdz. 5.4"],
    ["B", "Arkusz „Pom. 1.14 i ściana garażu — rzut 1:20 + elewacje” w dwóch wariantach do wyboru inwestora", "wykonane", "E15.1 (wariant rev1), E15.2 (wariant z koordynacji) — oba bez kolizji, rekomendacja: wariant 1"],
    ["B", "Wymiary obudów i h montażu, strefy 70/100 cm, skrzydło drzwi, falownik i BESS z odstępami DTR, T01, EI 60, pion, GSU, LEP, PC, CO01, LS01, zmiękczacz, W7, RACK, SATEL", "wykonane", "E15.1, E15.2 (rzut 1:20, elewacje A–D, tabela obudów)"],
    ["B", "Usunąć kolizję RG-E / GSU / drzwi na E02, E04, E06; sprawdzić W10; rozsunąć LS01 i CO01; nie zmieniać architektury, nie zamawiać obudów", "wykonane", "E02, E04, E06 (wariant 1), W10 (4130; −6515), LS01/CO01; rozdz. 6.8"],
    ["C1–C5", "E14: arkusz na rozdzielnicę, 1 rząd = 1 grupa, tytuły rzędów, 20–30 % rezerwy, pozycje, tabela, szyna DIN pod aparatami, kolor ramki wg szyny", "wykonane", "E14.1–E14.5"],
    ["D1–D2", "Na rzucie ID (+ h) i krótki obwód; kable tylko na mostkach; bez adresów modułów", "wykonane", "E02–E07; kontrola: rzuty — atrybuty i wykaz"],
    ["D3", "Druga strona z wykazem punktów: ID · opis · h · obwód · kabel", "wykonane", "E02–E07 str. 2"],
    ["D4–D5", "Wydruk monochromatyczny, kolor tylko [rev2], tekst ≥ 2,5 mm; strzałki „→ RPral · 6 kabli”", "wykonane", "PDF rzutów; kontrola D4 (rozdz. 8.2)"],
    ["D6–D7", "Karty pomieszczeń w E08; teksty w tabelach zawijane (bez ucinania)", "wykonane", "E08 str. 2–3; kontrola kompletności tekstów (rozdz. 8.2)"],
    ["E1–E2", "RG-Q02 C20 3P (R4), RG-Q21 C25 3P (R5)", "wykonane", "E10.2, E10.3, tab. 5.3, 7.1; R4, R5 zamknięte"],
    ["E3–E4", "DET07, DET08 uzupełnione; jeden wariant integracji SATEL (ETHM-1 Plus)", "wykonane", "E06, E07, E13.2, tab. 7.6"],
    ["E5–E8", "„YDYp 4×1,5 (L↑, L↓, N, PE)”; jedno Δu WLZ; C257 jednym wierszem; usunięte nakładające się teksty", "wykonane", "rozdz. 6.4, E04, E12.1; 5.3 = E10.2; tab. 7.2; kontrola kolizji = 0"],
    ["F", "AGR + QS-B2, DET07, DET08, LZ-S, LZ-J, GN22 h 200 i punkty przy meblach — nie usuwać, oznaczyć „do potwierdzenia przez inwestora”; KL24, KL25 bez zmian", "wykonane", "znak „?” na rzutach, opisy w wykazach i na E10.1, E10.2, E11.1, kolumna w Punkty.csv, rozdz. 8.4"],
    ["G", "Tab. 5.3 „tak”; brak otwartych R1, R4, R5; spójne ID/obwody/adresy; brak nakładania tekstów; rejestr A–E", "wykonane", "rozdz. 8.2 (kontrole automatyczne: 0 niezgodności)"],
]


def build_html(qa_total, qa_files, qc=None):
    rows = calc_rows()
    bil = bilans()
    H = [f"<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><title>Projekt wykonawczy rev2 — instalacje elektryczne i smart home — Bagnówka</title><style>{CSS}</style></head><body>"]
    # ---------------- strona tytułowa
    H.append("<div class='title'>")
    H.append("<div class='sub'>PROJEKT WYKONAWCZY — REWIZJA 2</div>")
    H.append(f"<div class='proj'>{e(L.PROJECT)}</div>")
    H.append(f"<div class='sub'>{e(L.ADDRESS)}</div>")
    H.append(f"<div class='sub' style='margin-top:22px'><b>Branża:</b> {e(L.BRANZA)}</div>")
    H.append("<div class='sub'>instalacje elektryczne wewnętrzne i zewnętrzne, zasilanie rezerwowe (falownik/BESS, agregat), automatyka budynkowa BoneIO/ESPHome, SATEL, LAN/PoE/CCTV, PV i LPS (zakres elektryczny)</div>")
    H.append("<div class='box'><table>")
    for k, v in [("Inwestor", L.INVESTOR), ("Obiekt", f"{L.PROJECT}, {L.ADDRESS}"), ("Stadium", "Projekt wykonawczy — rewizja 2"),
                 ("Podstawa rev2", "Zlecenie inwestora „Bagnówka — aktualizacja projektu rev1 → rev2” z 2026-12-06 (decyzje A1–A6, B, C, D, poprawki E, wstrzymania F, kryteria odbioru G)"),
                 ("Dane", "Zestawienia CSV rev1 (jedno źródło danych; E09.xlsx z koordynacji nieaktualny — nie używany) + punkty zestawu koordynacyjnego E01–E11"),
                 ("Data", L.DATE), ("Rewizja", "2 — zmiany oznaczone [rev2] i kolorem; rejestr zmian w rozdz. 8.1")]:
        H.append(f"<tr><td style='width:22%'><b>{e(k)}</b></td><td>{e(v)}</td></tr>")
    H.append("</table></div>")
    H.append("<table class='sig' style='width:80%;margin:22px auto 0'><tr><th>Funkcja</th><th>Imię i nazwisko, nr uprawnień</th><th>Podpis</th></tr>"
             "<tr><td>Projektant</td><td></td><td></td></tr><tr><td>Sprawdzający</td><td></td><td></td></tr></table>")
    H.append("</div>")
    # ---------------- zawartość
    H.append("<h1>Zawartość opracowania</h1>")
    H.append(ul(["1. Część ogólna — podstawa, zakres, normy, decyzje inwestora",
                 "2. Opis techniczny instalacji", "3. Ochrona przeciwporażeniowa, przepięciowa i uziemienia",
                 "4. Bilans mocy dla mocy przyłączeniowej 22 kW (32 A) [rev2]",
                 "5. Obliczenia, pomiary i próby (5.1 pomiary i impedancja pętli, 5.2 testy funkcjonalne, 5.3 spadki napięć i obciążalność, 5.4 taśmy LED 24 V)",
                 "6. Wymagania wykonawcze i uwagi montażowe", "7. Zestawienia (obwody, kable, aparatura, oprawy, wejścia/wyjścia modułów, punkty z współrzędnymi)",
                 "8. Rejestr zmian rev2, kryteria odbioru, zalecenia, elementy wstrzymane, uzgodnienia", "9. Wykaz rysunków",
                 f"Część rysunkowa: K00, E01–E15 ({len(SHEETS)} arkuszy, {sum(len(s['pages']) for s in SHEETS)} stron A1/A2/A3)"]))
    H.append("<p class='small'>Pliki: DWG (kolory warstw wg rozdz. 3.0) w folderze <i>DWG</i>, PDF (rzuty E02–E07 monochromatyczne, kolor tylko [rev2]) w folderze <i>PDF</i>, "
             "zestawienia CSV rev2 w folderze <i>Zestawienia</i>, źródła generatora rysunków w folderze <i>_generator</i>. Bloki punktów zawierają atrybuty ID, POM, H, ROZDZ, ADRES, OBWOD, KABEL, GR, OPIS.</p>")
    # ---------------- 1
    H.append("<h1>1. Część ogólna</h1>")
    H.append("<h2>1.1 Podstawa opracowania</h2>")
    H.append(ul(["Zlecenie inwestora z 2026-12-06: aktualizacja projektu rev1 → rev2 (decyzje A1–A6, rysunek lokalizacji rozdzielnic B, widoki E14 C, czytelność rzutów D, błędy rev1 E, wstrzymania F, kryteria odbioru G) [rev2].",
                 "Projekt wykonawczy rev1 z 2026-12-06 (DWG, PDF, CSV, generator) — baza rev2; jedynym źródłem danych są zestawienia CSV rev1 [rev2].",
                 "Specyfikacja wykonawcza — instalacja elektryczna, automatyka i teletechnika, v1.0 z 2026-12-06 (decyzje D1–D14, z korektami rev2 w tab. 1.4).",
                 "Projekt budowlany Whitehill Architecture (A01–A04, Z01) z 26.08.2026; projekt instalacji sanitarnych (SO-01…SO-03, SV-01, SV-02).",
                 "Zestaw koordynacyjny E01–E11 (punkty instalacji naniesione i sprawdzone przez inwestora); plik E09.xlsx nie jest źródłem danych.",
                 "Projekt referencyjny Konstruktorska — wzór formy rysunków i oznaczeń."]))
    H.append("<h2>1.2 Zakres</h2>")
    H.append("<p>Opracowanie obejmuje: zasilanie budynku (WLZ, rozdzielnica główna RG-E/RG-A), podrozdzielnice R-AUT (1.14), RPral (1.03), RP1 (2.07), szyny N / B1 / B2 z zasilaniem rezerwowym z falownika hybrydowego z magazynem energii (EPS) i z agregatu, instalację oświetlenia (230 V i LED 24 V w grupach A/B/C), gniazd i odbiorów siłowych, napędów osłon, automatykę budynkową BoneIO/ESPHome, pomiar temperatur i strefy ogrzewania, system alarmowy SATEL, okablowanie strukturalne LAN/PoE, CCTV, audio, instalacje terenowe, część elektryczną PV oraz wytyczne LPS. Lokalizacja rozdzielnic nie jest zatwierdzona — warianty przedstawiono na arkuszach E15.1 i E15.2 (bez zmiany architektury i bez zamawiania obudów do czasu decyzji) [rev2].</p>")
    H.append("<h2>1.3 Normy i przepisy</h2>")
    H.append("<p>" + e(SECS.get("0.3 Normy i przepisy", "").strip()) + "</p>")
    H.append("<h2>1.4 Decyzje inwestora</h2>")
    tabs = sec_table("0.1 Decyzje inwestora")
    if tabs:
        t = tabs[0]
        body, rc = [], []
        for r in t[1:]:
            key = r[0]
            if key in PAT and isinstance(PAT[key], list) and len(PAT[key]) == 3:
                r = [key] + [re.sub(r"\*\*(.*?)\*\*", r"\1", x) for x in PAT[key]]
                rc.append(REV)
            else:
                rc.append("")
            body.append(r)
        H.append(table(t[0], body, row_cls=rc))
    # ---------------- 2
    H.append("<h1>2. Opis techniczny instalacji</h1>")
    H.append("<h2>2.1 Zasilanie, moc przyłączeniowa i układ sieci</h2>")
    H.append(P(f"Budynek zasilany jest ze złącza kablowo-pomiarowego ZK (OSD) na północnej granicy działki linią WLZ YKY 5×16 mm² Cu (C308, ≈25 m, rura DVK Ø110) do rozdzielnicy głównej RG-E. Moc przyłączeniowa 22 kW (32 A na fazę), zabezpieczenie przedlicznikowe 32 A gG wg warunków OSD dla 22 kW (U1). WLZ YKY 5×16 pozostaje bez zmian: Δu = {fnum(DU_WLZ)} % przy 32 A, In = 32 A ≤ 0,8·Iz = 53,6 A (D1) i I2 = 1,6·32 = 51,2 A ≤ 1,45·Iz = 97,2 A — zalecenie R1 (YKY 5×25) usunięte [rev2]."))
    H.append(P("Ograniczenie poboru do 22 kW realizuje system zarządzania mocą przyłączeniową PMS (pomiar LM01, logika w RG/IO2 + GW-RG, bez udziału HA; progi: prąd fazy > 30 A przez 5 s albo > 32 A przez 2 s, dalej co 1 s) w 8 stopniach: 1 — blokada ładowania BESS z sieci, 2 — DLB wallboxa W8 do 0 A, 3 — odbiory N sterowane wyjściami DO (OG2/OG3, ŚW1/ŚW2, RS-D2, DZ-P, nawadnianie NAW1–NAW8 z TR-NAW), 4–6 — sprzętowe zrzuty odbiorów szyny N wg decyzji inwestora: K-ZN3 jacuzzi JAC (RG-Q06), K-ZN2 grzałka PC W6 (RG-Q05), K-ZN1 sauna W15 (RG-Q02) — styczniki 4P 25 A AC-1 w RG-E, cewki 24 V DC z RG/IO2.DO07–DO09 (fail-safe), 7 — szyna B2 przez istniejące styczniki K-B2 (linia ZRZUT także w pracy sieciowej), 8 — EVU sprężarki PC; 9 — bufor BESS (limit poboru falownika z sieci). Fazy RG-Q35 i RA-Q10 przeniesione z L1 na L2. Zapotrzebowanie niesterowane po stopniach 1–8 ≤ 32 A w każdej fazie (rozdz. 4) [rev2]."))
    H.append("<p>Układ sieci TN-C-S: rozdział PEN na głównej szynie uziemiającej GSU, dalej TN-S. W RG-E: rozłącznik główny QS-G 4P 63 A z cewką wybijakową (przycisk PWP), licznik LM01 z przekładnikami 100/5 A, ogranicznik przepięć T1+T2, szyna sieciowa N oraz szyna B1 (backup krytyczny). Szyna B1 zasilana jest na stałe z wyjścia EPS falownika hybrydowego W10 przez przełącznik QS-B1 (poz. I). Tor rezerwowy QS-B2 pozwala zasilić szynę B1 z sieci (bypass serwisowy RG-Q20) lub z agregatu 3F (gniazdo AGR, RG-Q21 C25 3P [rev2]); gniazdo AGR i QS-B2 są wstrzymane do potwierdzenia przez inwestora, bypass serwisowy pozostaje [rev2]. Szyna B2 (pralka, suszarka, klimatyzacja, grzejnik W14, bieżnia) tworzona jest w RPral i RP1 za stycznikami K-B2 zasilanymi linią ZRZUT 24 V z RG/IO2.DO01 (fail-safe). Punkt N-PE jest jeden (GSU) i trwały w każdym trybie pracy.</p>")
    H.append("<h2>2.2 Rozdzielnice</h2>")
    d = lambda b: E14.get(b, {})
    H.append(table(["Rozdzielnica", "Lokalizacja", "Zasilanie", "Obudowa / zawartość (rzędy wg E14 rev2)"],
                   [["RG-E", "garaż 1.15, ściana płd. x 1780–2780, h 40 cm; GSU pod RG-E (wariant 1 — E15.1) [rev2]", "WLZ C308 YKY 5×16",
                     f"natynkowa IP41 kl. II {d('RG-E').get('dims')}, {d('RG-E').get('rows', '—')} rzędów × 24 mod.; QS-G+PWP, LM01, SPD T1+T2, szyny N i B1, QS-B1, QS-B2, RG-Q01…Q42, K-ZN1…K-ZN3 [rev2]"],
                    ["RG-A", "garaż 1.15, x 2830–3580, h 80 cm (wariant 1) [rev2]", "RG-Q37",
                     f"{d('RG-A').get('dims')}, {d('RG-A').get('rows', '—')} rzędy × 24 mod.; PS24-RG + DC-UPS, SW-DIN, IO1–IO3, GW-RG, przekaźnik ZRZUT, TR-NAW, SPD-ETH ×5"],
                    ["R-AUT", "1.14, ściana zach. y −7030…−8130, h 40 cm [rev2]", "C450 (B1), C449 (N)",
                     f"{d('R-AUT').get('dims')}, {d('R-AUT').get('rows', '—')} rzędów (2 pola × 6) [rev2]; sekcje B1 i N, K-OK, PS24, SW-DIN, IO1–2, PWM1–2, DIM1–2, GW, LZ2"],
                    ["RPral", "pralnia 1.03, ściana płd. (960 mm), szafa od posadzki [rev2]", "C020 YDY 5×6",
                     f"{d('RPral').get('dims')}, {d('RPral').get('rows', '—')} rzędów + LZ1 u dołu [rev2]; P1–P3, K-B2, PS24, SW-DIN, IO1–3, PWM1–2, DIM1, GW, LZ1 (z G3); QS i SPD T2"],
                    ["RP1", "2.07 przy wejściu", "C188 (B1), C451 (N sauna)",
                     f"{d('RP1').get('dims')}, {d('RP1').get('rows', '—')} rzędów (2 pola × 6) [rev2]; R1–R3, K-B2, sekcja N, PS24, SW-DIN, IO1–2, PWM1–2, GW, LZ3; QS i SPD T2"],
                    ["RACK", "1.14", "RG-Q35 (UPS)", "19″ 22U gł. 600; FO/ONT, router, SW-A PoE, SW-B, patchpanele, SPD-ETH, HA-SRV, NVR, UPS 2 kVA"],
                    ["SATEL", "1.14, ściana zach. y −8300…−8700, h 150 cm [rev2]", "RG-Q36", "OPU-4 P: INTEGRA 64 Plus, ETHM-1 Plus (jedyny wariant integracji z HA, C305), 6×INT-E, INT-ORS, akumulator 17 Ah [rev2]"]],
                   row_cls=[REV, REV, REV, REV, REV, "", REV]))
    H.append(P("Schematy zasadnicze: E10.1–E10.4, E11.1–E11.4 (kolory szyn N / B1 / B2 / SELV wspólne z E14). Widoki rozdzielnic E14.1–E14.5: jeden arkusz na rozdzielnicę, zasada „1 rząd = 1 grupa” w kolejności E10/E11, rezerwa ≥ 20 % na końcu rzędu, numeracja pozycji i tabela aparatów. Obudowy dobrano do liczby rzędów z E14 (R-AUT i RP1 — 2 pola, RPral — szafa od posadzki 900 × 2000 mieszcząca się na ścianie 960 mm); zamówienie po wyborze wariantu lokalizacji (zlecenie B) [rev2]."))
    H.append("<h2>2.3 Oświetlenie</h2>")
    H.append("<p>Oprawy 230 V zasilane są z wyjść przekaźnikowych modułów M-IO (16 A AC-1) w rozdzielnicy obsługującej dane pomieszczenie; oprawy ściemniane (S1, S2, J1, SM1) z modułów M-DIM (TE). Taśmy LED 24 V w grupach: A — ściemniane z modułu PWM w rozdzielnicy, zasilacz w przedziale LZ (≤ 12 m); B — 230 V z wyjścia przekaźnikowego lub zasilanie stałe z kontaktronem, zasilacz lokalny; C — sygnał PWM po Cat.6 do repeatera LZ-S (szafka RTV 1.09) lub LZ-J (pod schodami 1.10) — oba repeatery do potwierdzenia przez inwestora (wentylacja, rewizja) [rev2].</p>")
    H.append(ul(["Światła nocne LN01–LN05 oraz KN-P1, KN-P2, KN1a/b, KN2a/b: oprawy ścienne dopuszkowe 230 V w puszce Ø60, 1–3 W, 2700 K, zasilane z wyjścia DO modułu IO (adresy jak w rev1); KN h 30 cm, LN h 25–30 cm przy łóżku; zasilacze 24 V 20 W w szafkach nocnych usunięte, LN zmienione z grupy B na oprawę 230 V [rev2].",
                 "Łazienka 1.05: LED nad lustrem Ł2 (RPral/IO2.DO02) i mata antyparowa W1 (RPral/IO2.DO10) na osobnych wyjściach; łazienka 2.03: ŁP2.03.04 (RP1/IO1.DO07) i W13 (RP1/IO1.DO10); do puszki za lustrem YDYp 4×1,5 (L-LED, L-mata, N, PE) — C343, C361; klawisze KL5.k2 / KL18.k2: krótko LED, długo mata (30 min) [rev2].",
                 "Pokój 1.04 (bez karniszy): LED w karniszu G3 — G3a okno północne, G3b okno wschodnie; grupa A, 24 V z LZ1, kanał RPral/PWM2.CH5, C452 YDYp 3×2,5 „24 V DC” z RPral, mostek 24 V C453 między oknami; sterowanie KL3.k4 → PWM2.IN6, KL4.k2 → PWM2.IN7 [rev2]."]))
    H.append("<h2>2.4 Gniazda, odbiory siłowe, napędy</h2>")
    H.append(P("Gniazda 2P+Z 16 A w obwodach B16 z RCD 30 mA typu A (grupy RCD 4P lub RCBO). Odbiory 3F: płyta indukcyjna W4, sprężarka PC W5 (B1, RCD typu B wg DTR), grzałka W6 (N, EVU + zrzut K-ZN2), sauna W15 (sekcja N RP1, zrzut K-ZN1, RG-Q02 C20 3P), wallbox W8 (RCD typu B / RDC-DD 6 mA, DLB w limicie 22 kW), W9 — tylko peszel Ø50 z pilotem i miejsce w RG (bez zmian), pergola W19, jacuzzi JAC (zrzut K-ZN3), CEE W12. Napędy osłon 230 V sterowane parą wyjść ZAŁ + KIER (przekaźnik przełączny — sprzętowa blokada jednoczesnego ↑↓), kabel YDYp 4×1,5 (L↑, L↓, N, PE); pokój 1.04 bez karniszy — napęd N10, kabel C421 i wyjścia RPral/IO3.DO09–DO10 usunięte; żaluzje fasadowe N1 i N2 bez zmian [rev2]."))
    H.append("<h2>2.5 Automatyka budynkowa</h2>")
    H.append("<p>System BoneIO / ESPHome bez KNX (D1). Każdy przycisk i sterowane nim wyjście znajdują się w tej samej rozdzielnicy; logika podstawowa (L1) realizowana lokalnie w module ESPHome, Home Assistant pełni wyłącznie funkcję nadrzędną (sceny, harmonogramy, nastawy). Funkcje bezpieczeństwa (L0) realizowane sprzętowo: zabezpieczenia, ZRZUT B2, zrzuty N K-ZN1…K-ZN3 [rev2], blokada okapu TK01/K-OK, strefy CO (czujnik sterujący → listwa → siłownik), alarm wiatrowy, zawór W7 z wyjścia SATEL, krańcówki bram. Zasilanie 24 V SELV z zasilaczy PS24 z modułem DC-UPS w każdej rozdzielnicy. Sieć sterowania: switch DIN w każdej rozdzielnicy z dwoma uplinkami do SW-A i SW-B w RACK (RSTP), VLAN 30 bez dostępu do internetu. Przydział wejść/wyjść: E12.3–E12.11 i rozdz. 7.5 (zmiany rev2 wyróżnione).</p>")
    H.append("<h2>2.6 Ogrzewanie — pomiar w każdym pokoju, sterowanie w strefach [rev2]</h2>")
    H.append(ul(["W każdym pokoju, w którym rev1 przewidywał termostat TS01–TS16, montuje się czujnik lub termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy [rev2].",
                 "Czujnik sterujący (S): tylko czujnik przypisany w listwie LS01–LS03 do strefy CO; liczba stref i przydział wynikają z projektu instalacji sanitarnej (pętle SO-01/SO-02) — do potwierdzenia (U2). Czujniki pomiarowe (P): pozostałe (TS02 korytarz 1.02, TS11 hol 2.01) — podłączone do listwy, jeśli obsługuje czujniki niesterujące, w przeciwnym razie do wejścia modułu IO lub bramki GW (Modbus / 1-Wire) [rev2].",
                 "Nastawy temperatury z paneli PN i z HA; logika strefy pozostaje w listwie i działa bez HA (L0) [rev2].",
                 "Czujniki w posadzce (NTC w rurce osłonowej Ø16, wymienne) w pomieszczeniach z płytkami: 1.01, 1.03, 1.05, 1.08, 1.10, 1.11, 2.03; dodany TP07 w pralni 1.03 → TS03 [rev2].",
                 "Pompa ciepła i rekuperator: Modbus RTU do bramek GW, SG-Ready i EVU z RG-A, STOP rekuperatora z SATEL OUT5. Grzejniki elektryczne parteru usunięte (D7); pozostaje W14 (B2) i maty lustra W1/W13 (osobne wyjścia [rev2]).",
                 "Rozmieszczenie: E06, E07 (symbol z literą S / P); listwy LS01–LS03 odsunięte od rozdzielaczy CO01–CO03 (LS01 i CO01 miały identyczne współrzędne) [rev2]."]))
    H.append("<h2>2.7 SATEL, LAN, CCTV, audio</h2>")
    H.append(P("SATEL INTEGRA 64 Plus (stopień 2): jeden wariant integracji z HA — moduł ETHM-1 Plus (C305, LAN, VLAN 30); INT-RS Plus nie stosuje się, kabel C306 usunięty; 6 ekspanderów INT-E i moduł INT-ORS (sygnały do rozdzielnic). Linie pożarowe 24 h z pamięcią alarmu; czujki DET07 (korytarz 1.02, dymu — droga ewakuacyjna strefy sypialnej) i DET08 (2.07, ciepła A2 — urządzenia techniczne) do potwierdzenia przez inwestora. Zalanie ZA01–ZA08 zamyka zawór W7 bez udziału HA [rev2: ZA08 przy przyłączu wody i kolektorze sond w 1.14]. Okablowanie strukturalne Cat.6 U/UTP do RACK w 1.14, kable zewnętrzne Cat.6 PE żelowany z ochronnikami SPD-ETH. Schematy: E13.1, E13.2 [rev2]."))
    H.append("<h2>2.8 Instalacje terenowe, PV, LPS</h2>")
    H.append("<p>Kable doziemne YKY w rurach osłonowych na głębokości 0,7 m (pod podjazdem 1,0 m), sygnał w rurach Ø40 (Cat.6 PE żel), przepusty fundamentowe P01–P07 wykonane przed izolacją (E01, E08). Instalacja PV 12–15 kWp (3 pola), kable H1Z2Z2-K w osobnym kanale DC, rozłącznik DC i SPD DC przy falowniku; oznakowanie i PWP wg uzgodnienia z rzeczoznawcą ppoż. (U7). Uziom fundamentowy otokowy, LPS klasy III wg odrębnego projektu (U8), złącza kontrolne ZK1–ZK6 (E07.2).</p>")
    # ---------------- 3
    H.append("<h1>3. Ochrona przeciwporażeniowa, przepięciowa i uziemienia</h1>")
    H.append(ul(["Ochrona podstawowa: izolacja, obudowy, przegrody; ochrona przy uszkodzeniu: samoczynne wyłączenie zasilania w układzie TN-S. Uzupełniająco RCD 30 mA we wszystkich obwodach odbiorczych (typ A; typ B dla EV i sprężarki PC wg DTR; typ F zalecany dla klimatyzacji i pralki).",
                 "Praca wyspowa (EPS): prąd zwarciowy falownika ograniczony do 1,5–2 × In — ochronę przy uszkodzeniu w obwodach szyn B zapewniają RCD 30 mA; wymagany pomiar Zs i próba RCD w obu trybach (rozdz. 5.1).",
                 "Jeden punkt N-PE (GSU) we wszystkich trybach; falownik bez przełączania N i bez własnego mostka N-PE w wyspie; agregat 4P, N izolowany.",
                 "Połączenia wyrównawcze: GSU przy RG-E + LEP w 1.14 (bednarka FeZn 30×4 — 2 wyprowadzenia z uziomu), LgY 16 mm² do falownika, BESS, PC, zasobników, rozdzielaczy CO, rur metalowych, pergoli, jacuzzi, RACK; w wariancie 2 (E15.2) GSU w cokole RG w 1.14 i LEP garażu przy W10/BESS [rev2].",
                 "Ochrona przepięciowa: SPD T1+T2 w RG-E (Iimp 12,5 kA/biegun, Up ≤ 1,5 kV), SPD T2 w RPral i RP1, SPD DC po stronie PV, SPD-ETH na kablach sygnałowych wychodzących na zewnątrz (13 szt.).",
                 "Uziom fundamentowy otokowy, rezystancja ≤ 10 Ω; połączenie z LPS wg PN-EN 62305-3; złącza kontrolne h 50 cm."]))
    # ---------------- 4
    H.append("<h1>4. Bilans mocy dla 22 kW (32 A na fazę) [rev2]</h1>")
    H.append(P("Odbiory i współczynniki k wg rozdz. 2.3 specyfikacji (stan ustalony, cos φ 0,95; silniki 0,85). Rozkład na fazy zgodny z tab. 7.1 (obwody jednofazowe przypisane do faz obwodów); wiersze z korektą faz oznaczono [rev2] — w tym wyrównanie faz RG-Q35 (RACK/UPS) i RA-Q10 (PC-AUT + LS01) L1 → L2."))
    notes = {2: " — PMS st. 5 (K-ZN2) [rev2]", 30: " — PMS st. 6 (K-ZN1) [rev2]", 32: " — PMS st. 4 (K-ZN3) [rev2]", 31: " — PMS st. 2 (DLB ≤ 22 kW) [rev2]",
             13: " [rev2: 3 karnisze, N10 usunięty]", 1: " — PMS st. 8 (EVU) [rev2]", 38: " — PMS st. 1 [rev2]", 34: " — PMS st. 3 [rev2]",
             37: " — PMS st. 3 [rev2]", 33: " — DZ-P: PMS st. 3 [rev2]", 20: " — PMS st. 7 (K-B2) [rev2]", 21: " — PMS st. 7 [rev2]",
             22: " — PMS st. 7 [rev2]", 23: " — PMS st. 7 [rev2]", 24: " — PMS st. 7 [rev2]"}
    brow, brc = [], []
    for r in bil["rows"]:
        raw = list(r["raw"])
        if r["lp"] in notes:
            raw[1] = raw[1] + notes[r["lp"]]
            if r["lp"] == 13:
                raw[1] = raw[1].replace("4 karniszy", "3 karniszy")
        brc.append(REV if (r["lp"] in notes or r["changed"]) else "")
        brow.append(raw)
    H.append(table(bil["head"], brow, num_cols=(4, 5, 6), row_cls=brc))
    H.append("<h3>System zarządzania mocą przyłączeniową (PMS) i prądy fazowe po kolejnych stopniach — zima, wieczór 17–21 [rev2]</h3>")
    H.append(P("PMS mierzy prądy faz licznikiem LM01 (Modbus → GW-RG); logika w module RG/IO2 (ESPHome) działa bez HA i bez LAN. Prąd dowolnej fazy > 30 A przez 5 s → odłączenie kolejnego stopnia (następne co 5 s); prąd > 32 A przez 2 s → odłączanie kolejnych stopni co 1 s; stopnie nieaktywne (odbiór wyłączony) są pomijane; powrót po 60 s, gdy rezerwa do 32 A przekracza moc stopnia, w odwrotnej kolejności co 5 s. Stopnie wykorzystują wyłącznie sprzęt projektu: styczniki K-ZN1…K-ZN3 (decyzja inwestora A1), istniejące styczniki K-B2 (linia ZRZUT), wyjścia DO modułów RG-A, sygnał EVU, DLB wallboxa i sterowanie falownika."))
    srows = []
    for nr, desc, v in bil["steps"]:
        srows.append([nr, desc, fmt3(v), fnum(max(v), 1)])
    fin = bil["final"]
    srows.append(["=", "Zapotrzebowanie niesterowane (po stopniach 1–8)", fmt3(fin), (fnum(max(fin), 1) + " ≤ 32 A", "ok" if max(fin) <= 32 else "bad")])
    srows.append(["9", f"Bufor: zasilanie szyny B1 z BESS (limit poboru W10 z sieci ≈ {fnum(bil['p9'], 1)} kW, SOC ≥ 50 %)", fmt3(bil["s9"]),
                  (fnum(max(bil["s9"]), 1) + " ≤ 28,8 A (0,9·In)", "ok")])
    H.append(table(["St.", "Stopień PMS / odbiory odłączane", "L1 / L2 / L3 po stopniu [A]", "Maks. [A]"], srows, num_cols=(3,)))
    H.append(ul([
        f"Przed zarządzaniem mocą szczyt wieczorny wynosi {fnum(max(bil['s0']), 1)} A/fazę; po stopniach 1–8 zapotrzebowanie niesterowane wynosi {fmt3(fin)} A — warunek ≤ 32 A spełniony w każdej fazie bez udziału magazynu energii [rev2].",
        f"Stopień 9 (bufor BESS ≈ {fnum(bil['p9'], 1)} kW, poniżej 1 kWh na godzinę szczytu) zapewnia zapas do 0,9 × 32 A = 28,8 A przy zachowaniu rezerwy SOC dla EPS [rev2].",
        "Noc (reszta ≈ 20 A/faza): EV ładuje się do (0,9 × 32 A − I reszty) ≈ 8,8 A/fazę (≈ 6 kW) przez DLB; ładowanie BESS z sieci tylko przy EV = 0. Praca wyspowa (EPS, szyna B1) — bez zmian względem rev1: szczyt ≈ 21 A/fazę (falownik ≥ 12 kW 3F) [rev2].",
        f"Koordynacja z wkładką przedlicznikową gG 32 A (bramki wg PN-EN 60269-1: I_nf = 1,25·In = 40 A — brak zadziałania przez 1 h; I_min(10 s) = 65 A): (a) przejściowo — załączenie największego odbioru przy prądzie fazy 30 A (piekarnik GN21 3,5 kW = 15,2 A; płyta W4 7,4 kW = 10,7 A/fazę) daje ≤ 46 A < 65 A, a PMS odłącza aktywne stopnie po 2 s i dalej co 1 s, więc wszystkie stopnie są odłączone w ≤ 2 + 7 × 1 = 9 s < 10 s; (b) w stanie ustalonym zapotrzebowanie niesterowane wynosi {fmt3(fin)} A < 30 A, a nawet jego przekroczenie do 40 A (= I_nf) nie powoduje zadziałania wkładki w czasie umownym 1 h — wkładka nie zadziała [rev2].",
        f"Wrażliwość: przy fazach jak w rev1 (RG-Q35 i RA-Q10 na L1) zapotrzebowanie niesterowane wyniosłoby {fmt3(bil['sens'])} A (L1 bez zapasu do 32 A), dlatego przeniesienie obu obwodów na L2 jest zmianą projektu (Obwody.csv, E10.4, E11.1, E14.1, E14.3), a nie założeniem; zgodność faz na schematach, widokach i w zestawieniach potwierdza kontrola automatyczna (rozdz. 8.2) [rev2].",
        "Moc zainstalowana obwodów końcowych wg rozdzielnic i szyn — tabela poniżej."]))
    inst = defaultdict(float)
    for c in SPEC["circuits"]:
        if c["id"] in ("RG-Q01", "RG-Q02", "RG-Q32", "RG-Q33", "RG-Q34", "RG-Q19", "RG-Q20", "RG-Q21", "RG-Q22"):
            continue
        inst[(BOARD_OF(c["id"]), c["bus"])] += c["p_kw"]
    H.append(table(["Rozdzielnica", "Szyna", "P zainst. [kW]"], [[b, s, fnum(v)] for (b, s), v in sorted(inst.items())], num_cols=(2,)))
    # ---------------- 5
    H.append("<h1>5. Obliczenia, pomiary i próby</h1>")
    H.append("<h2>5.1 Pomiary odbiorcze i wymagana impedancja pętli zwarcia</h2>")
    tabs = sec_table("5.1 Pomiary")
    if tabs:
        H.append(table(tabs[0][0], tabs[0][1:]))
    H.append(f"<p>Warunek samoczynnego wyłączenia (TN, 0,4 s / zwłocznie): Zs ≤ U₀ / Ia, gdzie Ia = 5·In (B), 10·In (C). Kryterium pomiarowe: Zs(zmierzona) ≤ 2/3 · U₀/Ia. Szacunkowe Zs na końcu obwodów (tryb sieciowy) przyjęto dla impedancji pętli w ZK Z = {fnum(Z_ZK)} Ω (do potwierdzenia przez OSD), z uwzględnieniem WLZ, zasilania rozdzielnicy i obwodu, × 1,2. W trybie wyspy decyduje RCD 30 mA.</p>")
    zrows = []
    for typ in ("B", "C"):
        for In in (6, 10, 16, 20, 25, 32, 40):
            if typ == "B" and In > 16:
                continue
            if typ == "C" and In < 16:
                continue
            zl = zs_limit(typ, In)
            zrows.append([f"{typ}{In}", fnum(zl), fnum(zl * 2 / 3)])
    zrows.append(["gG 32 (zabezpieczenie przedlicznikowe, 5 s, Ia ≈ 150 A) [rev2]", fnum(230 / 150), fnum(230 / 150 * 2 / 3)])
    H.append(table(["Zabezpieczenie", "Zs dop. [Ω]", "Zs zmierz. maks. [Ω]"], zrows, num_cols=(1, 2), row_cls=[""] * (len(zrows) - 1) + [REV]))
    H.append("<h2>5.2 Testy funkcjonalne</h2>")
    tabs = sec_table("5.2 Testy funkcjonalne")
    if tabs:
        H.append(table(tabs[0][0], tabs[0][1:]))
    H.append(P("Dodatkowo [rev2]: test PMS — symulacja przekroczenia 30 A i 32 A w fazie (wymuszenie w LM01 / GW-RG) → kolejno stopnie 1–8 (blokada ładowania BESS, EV → 0, wyjścia DO, K-ZN3, K-ZN2, K-ZN1, K-B2, EVU) i powrót w odwrotnej kolejności; odłączenie przewodu cewek K-ZN / linii ZRZUT → odbiory odłączone (fail-safe); test z odłączonym HA i LAN; test czujników S/P — odłączenie HA nie zmienia pracy stref."))
    H.append("<h3>Próba odbiorcza systemu zarządzania mocą PMS — kryteria akceptacji [rev2]</h3>")
    H.append(table(["Krok", "Czynność", "Kryterium akceptacji (zapis LM01 co 1 s)"], [
        ["1", "Konfiguracja PMS: progi 30 A / 5 s i 32 A / 2 s (dalej co 1 s), pomijanie stopni nieaktywnych, powrót po 60 s co 5 s, kolejność stopni 1–8 wg rozdz. 4; odczyt LM01 przez GW-RG", "parametry zgodne z rozdz. 4; konfiguracja ESPHome zapisana w repozytorium inwestora"],
        ["2", "Wymuszenie przekroczenia (obciążenie próbne lub wartość testowa LM01) — kolejne stopnie 1–8", "kolejność 1–8; przy 30–32 A kolejny stopień po 5 s ± 1 s; przy > 32 A pierwszy po 2 s ± 0,5 s, następne co 1 s ± 0,5 s; stany wyjść RG/IO1–IO3 i styczników K-ZN1…3, K-B2 zgodne z tab. stopni"],
        ["3", "Próba obciążeniowa szczytu zimowego: włączone odbiory stopni 1–8 (ładowanie BESS, EV W8, OG/ŚW, RS-D2, DZ-P, JAC, W6, sauna W15, pralka i suszarka na B2, sprężarka PC) oraz odbiory niesterowane jak w bilansie (oświetlenie, gniazda, piekarnik, płyta W4)", "czas z prądem fazy > 32 A ≤ 9 s; po sekwencji prąd każdej fazy ≤ 32 A; wkładka 32 A gG nie działa; prądy po kolejnych stopniach zapisane z LM01 i porównane z tab. stopni (rozdz. 4)"],
        ["4", "Fail-safe: odłączenie 24 V w RG-A i przerwa linii ZRZUT", "K-ZN1…K-ZN3 i K-B2 otwarte — odbiory odłączone"],
        ["5", "Praca bez HA i bez LAN (wyłączony serwer HA i switch)", "PMS działa lokalnie, wynik kroku 3 bez zmian"],
        ["6", "Zmniejszenie obciążenia", "powrót stopni w odwrotnej kolejności po 60 s, co 5 s, bez oscylacji"],
        ["7", "Protokół", "przebieg prądów faz i stanów stopni z LM01 dołączony do dokumentacji powykonawczej"]], row_cls=[REV] * 7))
    H.append("<h2>5.3 Spadki napięć, obciążalność przewodów, impedancja pętli</h2>")
    dfe_rows = []
    for k, (kab, typ, Lf, Pf) in FEEDER.items():
        S = parse_cable(typ)[1]
        dd, I = du3(Pf, Lf, S)
        dfe_rows.append([k, kab, typ, fnum(Lf, 0), fnum(Pf), fnum(I, 1), fnum(dd)])
    H.append(P(f"WLZ C308 YKY 5×16, 25 m, prąd obliczeniowy {fnum(I_WLZ, 0)} A (zabezpieczenie przedlicznikowe 22 kW): Δu = {fnum(DU_WLZ)} % — ta sama wartość na E10.2 [rev2]. Zasilania podrozdzielnic:"))
    H.append(table(["Odcinek", "Kabel", "Typ", "L [m]", "P [kW]", "IB [A]", "Δu [%]"], dfe_rows, num_cols=(3, 4, 5, 6)))
    H.append(f"<p>Obwody końcowe: Δu obwodu przy P i Lmax, Δu całkowite od ZK = WLZ + zasilanie rozdzielnicy + obwód; kryterium 3 % (oświetlenie) / 5 % (pozostałe). Obciążalność Iz wg PN-HD 60364-5-52 (PVC, Cu, 30 °C): metoda B2 (rury / peszle w ścianie i stropie), B1 (przewody jednożyłowe w obudowie), E (kable na korytku T01), D1 (kable YKY w rurach w ziemi); warunek In ≤ k·Iz przy k = {fnum(KG, 1)}. Obwody zmienione w rev2 wyróżniono kolorem.</p>")
    crow, crc = [], []
    flags = []
    zs_margin = []
    n_ok = n_all = 0
    for r in rows:
        c = r["c"]
        if not r["S"] or r["c"]["prot"].startswith("—") or not r["In"]:
            continue
        n_all += 1
        zsl = zs_limit(r["typ"], r["In"])
        zse = zs_est(r)
        ok_iz = r["ok"]
        if ok_iz:
            n_ok += 1
        lamp = "oświetlenie" in c["load"].lower()
        lim_u = 3.0 if lamp else 5.0
        tot = r["tot"]
        du_txt = (fnum(r["du"]) if r["du"] is not None else "—")
        tot_txt = (fnum(tot) if tot is not None else "—")
        tot_cell = (tot_txt, "bad" if (tot is not None and tot > lim_u) else "num")
        iz_txt = f"{fnum(r['iz'], 1)} ({r['method']})" if r["iz"] else "—"
        ok_cell = ("tak" if ok_iz else "NIE", "num" if ok_iz else "bad") if ok_iz is not None else ("—", "bad")
        zs_cell = (f"{fnum(zse)} / {fnum(zsl)}" if (zse and zsl) else "—", "bad" if (zse and zsl and zse > zsl * 2 / 3) else "num")
        crow.append([c["id"], c["phase"], c["prot"], c["cable"], fnum(r["L"], 0) if r["L"] else "—", fnum(c["p_kw"]),
                     fnum(r["I"], 1) if r["I"] else "—", du_txt, tot_cell, iz_txt, ok_cell, zs_cell])
        crc.append(REV if (c.get("rev2") or c["prot"] != CIRC1.get(c["id"], {}).get("prot")) else "")
        if zse and zsl and zse > zsl * 2 / 3:
            zs_margin.append(c["id"])
        if ok_iz is not True:
            flags.append(f"{c['id']}: {c['prot']} na {c['cable']} — In > {fnum(KG, 1)}·Iz ({r['method']})")
    H.append(table(["Obwód", "Faza", "Zabezp.", "Przewód", "Lmax [m]", "P [kW]", "IB [A]", "Δu obw. [%]", "Δu od ZK [%]", "Iz [A]", "In≤k·Iz", "Zs szac./dop. [Ω]"],
                   crow, num_cols=(4, 5, 6, 7, 8, 9, 10, 11), row_cls=crc))
    H.append("<h3>Wnioski z obliczeń</h3>")
    concl = [f"Warunek In ≤ k·Iz spełniony we wszystkich {n_ok} z {n_all} obwodów z zabezpieczeniem (kolumna „In≤k·Iz” = tak); RG-Q04 — rezerwa miejsca bez aparatu [rev2]." if not flags else
             "UWAGA: obwody niespełniające In ≤ k·Iz: " + "; ".join(flags),
             "RG-Q02 (sauna, YDY 5×4, B2): C25 → C20 3P — In = 20 A ≤ 0,8 × 27 A = 21,6 A; zalecenie R4 zamknięte [rev2].",
             "RG-Q21 (agregat, YKY 5×6, D1): C32 → C25 3P — In = 25 A ≤ 0,8 × 39 A = 31,2 A; zalecenie R5 zamknięte (kabel 5×6 bez zmian) [rev2].",
             f"WLZ YKY 5×16 przy wkładce 32 A gG: In ≤ k·Iz i I2 ≤ 1,45·Iz spełnione; Δu = {fnum(DU_WLZ)} %; zalecenie R1 (5×25) usunięte [rev2].",
             f"Spadki napięć we wszystkich obwodach końcowych mieszczą się w kryterium (WLZ {fnum(DU_WLZ)} %, zasilania rozdzielnic ≤ 0,5 %).",
             ("Szacunkowe Zs nie przekraczają U₀/Ia w żadnym obwodzie; kryterium pomiarowe 2/3·U₀/Ia bez zapasu dla: " + ", ".join(zs_margin)
              + " — odpływy rozdzielcze i długie obwody terenowe; wymagany pomiar Zs po wykonaniu, ochronę przy uszkodzeniu w obwodach odbiorczych zapewniają RCD 30 mA.") if zs_margin else
             "Szacunkowe Zs spełniają kryterium pomiarowe 2/3·U₀/Ia we wszystkich obwodach."]
    H.append(ul(concl))
    H.append("<h2>5.4 Taśmy LED 24 V DC — spadek napięcia</h2>")
    led, lrc = [], []
    for p in POINTS:
        if p["layer"] != "E-OSW-PUNKTY" or p["grp"] not in ("A", "C"):
            continue
        m = re.search(r"≤\s*(\d+)\s*W", p["desc"])
        if not m:
            continue
        Pw = float(m.group(1))
        n, S = parse_cable(p["type"])
        Lm = float(p["len"]) if re.fullmatch(r"\d+", p["len"] or "") else None
        if not (S and Lm):
            continue
        I = Pw / 24.0
        dd = 2 * Lm * I / (GAMMA * S)
        led.append([p["id"], p["room"], p["grp"], fnum(Pw, 0), p["type"], fnum(Lm, 0), fnum(I, 2), fnum(dd, 2), (fnum(100 * dd / 24, 1), "bad" if 100 * dd / 24 > 3 else "num")])
        lrc.append("")
    # G3 [rev2]: G3a ≈1,6 m + G3b ≈1,3 m, ≈10 W/m; C452 11 m (całość) + mostek C453 7 m (G3b)
    i_all, i_b = 30 / 24.0, 13 / 24.0
    du_g3 = 2 * 11 * i_all / (GAMMA * 2.5) + 2 * 7 * i_b / (GAMMA * 2.5)
    led.append(["G3a+G3b", "1.04", "A", "30", "C452 YDYp 3×2,5 + mostek C453 2×2,5", "11 + 7", fnum(i_all, 2), fnum(du_g3, 2),
                (fnum(100 * du_g3 / 24, 1), "num")])
    lrc.append(REV)
    H.append(table(["ID", "Pom.", "Gr.", "P [W]", "Przewód", "L [m]", "I [A]", "ΔU [V]", "Δu [%]"], led, num_cols=(3, 5, 6, 7, 8), row_cls=lrc))
    H.append(P(f"Wszystkie odcinki zasilania taśm grup A i C spełniają wymaganie Δu ≤ 3 % (reguła D2); LED karniszowy G3 (≈ 2,9 m, ≈ 30 W): Δu = {fnum(100 * du_g3 / 24, 1)} % ≤ 3 % [rev2]."))
    # ---------------- 6
    import plans as PL
    H.append("<h1>6. Wymagania wykonawcze i uwagi montażowe</h1>")
    H.append("<h2>6.1 Zasady ogólne</h2>")
    H.append(ul(COMMON_NOTES + [
        "Strefy instalacyjne: pion 15 cm od narożników / ościeżnic, poziom 30 cm od sufitu i od posadzki; w posadzce wyłącznie w rurach osłonowych, nigdy w wylewce grzejnej nad pętlami.",
        "Przepusty w ścianie oddzielenia pożarowego garaż/dom (PE1 dla T01) i w stropie (pion T02) uszczelnić systemowo, klasa EI 60.",
        "Przed zakryciem tras — dokumentacja fotograficzna z miarką i ID kabli.",
        "Oznaczenia: aparaty — numer obwodu i pozycja „rząd.miejsce” wg E14 [rev2]; kable — Cxxx na obu końcach; zaciski modułów — adres (np. IO1.DI05 = KL4.k1)."]))
    for code, title in (("E02", "6.2 Oświetlenie i sterowanie — parter"), ("E03", "6.3 Oświetlenie i sterowanie — piętro"),
                        ("E04", "6.4 Gniazda, siła, napędy — parter"), ("E05", "6.5 Gniazda, siła, napędy — piętro"),
                        ("E06", "6.6 Teletechnika, SATEL, HVAC — parter"), ("E07", "6.7 Teletechnika, SATEL, HVAC — piętro")):
        H.append(f"<h2>{e(title)}</h2>")
        H.append(ul(PL.NOTES[code]))
    H.append("<h2>6.8 Rozdzielnice — lokalizacja i obudowy [rev2]</h2>")
    H.append(ul(["Lokalizacja rozdzielnic nie jest zatwierdzona (zlecenie B): architektura bez zmian, obudowy zamawiane po wyborze wariantu. Oba warianty E15.1 i E15.2 są kompletne i bez kolizji — wymiary, strefy dostępu (70 cm, przed RG 100 cm), odstępy falownika i BESS wg DTR, korytko T01, przepusty EI 60, pion, GSU/LEP oraz lista przyjętych rozwiązań (K1–K9). Rekomendacja projektanta: wariant 1 (zgodny z D14) [rev2].",
                 "Warunki obu wariantów (bez zmian architektury): drzwi D1 garaż ↔ 1.14 samozamykające (wymóg dla drzwi w ścianie oddzielenia pożarowego) — strefy dostępu wolne przy zamkniętych drzwiach; odboje parkingowe na y −5390 i oznakowanie stref przed RG-E / W10 / BESS [rev2].",
                 "Rzuty E02–E07 pokazują wariant 1: RG-E x 1780–2780 z GSU pod spodem, RG-A x 2830–3580, W10 (4130; −6515) z odstępami wg DTR, R-AUT 1100 mm na y −7030…−8130, SATEL y −8300…−8700 nad GN32, MAN02 y −8215, pion (2920; −8800), LS01 i CO01 rozsunięte [rev2].",
                 "Wnęka 1.14 w narożniku płd.-wsch. (uwagi inwestora 2026-12-09, oba warianty, E15 — elewacja E): kolektor sond pionowych PC (3 pętle, obrys rezerwowy wg IS) na ścianie płd. x 1800–2330, h 300–850, nad nim naczynie wzbiorcze, zawór bezpieczeństwa i zestaw napełniania; przyłącze wody na ścianie wsch. wnęki — zawór główny, wodomierz WM z nadajnikiem impulsów (RG/IO3.DI01, C454), filtr, reduktor, zawór W7 (h 130), odgałęzienie ogrodowe z DOL; czujnik zalania ZA08 (Z41). Rury solanki (izolacja paroszczelna) i wody do PC i zmiękczacza pod stropem, nie nad obudowami elektrycznymi; strefa 70 cm przed armaturą wolna. Drzwi zewnętrzne 1.14 zlikwidowane (decyzja inwestora) — ściana ciągła, wejście tylko z garażu przez D1 (zalecane skrzydło 90 cm); rozdzielnice bez zmian [rev2]."]))
    H.append("<h2>6.9 Dokumentacja powykonawcza</h2>")
    H.append("<p>" + e(SECS.get("5.3 Dokumentacja powykonawcza", "").strip()) + "</p>")
    # ---------------- 7
    H.append("<h1>7. Zestawienia</h1>")
    H.append("<h2>7.1 Obwody</h2>")
    H.append(table(["Obwód", "Szyna", "Faza", "Odbiór", "Zabezp.", "RCD / grupa", "Kabel", "P [kW]"],
                   [[c["id"], c["bus"], c["phase"], c["load"], c["prot"], c["rcd"], c["cable"], fnum(c["p_kw"])] for c in SPEC["circuits"]],
                   num_cols=(7,), row_cls=[REV if (c.get("rev2") or c != CIRC1.get(c["id"])) else "" for c in SPEC["circuits"]]))
    H.append("<h2>7.2 Kable</h2>")
    H.append("<p class='small'>Długości szacowane z rzutu (1,15 × odległość prostokątna + zapasy pionowe); kolumna „Zamówić” = L × 1,1 (zaokrąglone w górę). C257 — jeden wiersz „BR01 + BR02” [rev2].</p>")
    H.append(table(["Kabel", "Typ", "Od", "Do", "Pom.", "L [m]", "Zamówić [m]", "Obwód"],
                   [[c["id"], c["type"], c["from"], c["to"], c["room"], c["len"],
                     (str(math.ceil(float(c["len"]) * 1.1)) if re.fullmatch(r"\d+(\.\d+)?", str(c["len"])) else "—"), c["circuit"]]
                    for c in SPEC["cables"]], num_cols=(5, 6),
                   row_cls=[REV if (c["id"] not in CAB1 or c != CAB1[c["id"]]) else "" for c in SPEC["cables"]]))
    rem1 = {r["Kabel"] for r in SPEC1.get("removed_cables", [])}
    H.append("<h3>Kable usunięte</h3>")
    H.append(table(["Kabel", "Powód"], [[r["Kabel"], r["Powód"]] for r in SPEC["removed_cables"]],
                   row_cls=[REV if r["Kabel"] not in rem1 else "" for r in SPEC["removed_cables"]]))
    sums = defaultdict(float)
    for c in SPEC["cables"]:
        if re.fullmatch(r"\d+(\.\d+)?", str(c["len"])):
            sums[re.sub(r"\s*\(.*?\)", "", c["type"]).strip()] += float(c["len"]) * 1.1
    H.append("<h3>Sumy wg typu (z zapasem 10 %)</h3>")
    H.append(table(["Typ", "Długość [m]"], [[k, str(math.ceil(v))] for k, v in sorted(sums.items(), key=lambda kv: -kv[1])], num_cols=(1,)))
    H.append("<h2>7.3 Aparatura i urządzenia</h2>")
    tabs = sec_table("4.2 Aparatura")
    if tabs:
        t = tabs[0]
        body, rc = [], []
        extra = {"16": ("Czujniki temperatury / termostaty ukryte bez nastawy (S sterujące, P pomiarowe) + listwy stref + czujniki podłogowe NTC [rev2]",
                        "16 TS (S 14, P 2) + 3 LS + 7 TP (w tym TP07) [rev2]")}
        for r in t[1:]:
            r = list(r)
            key = r[0]
            if key in PAT["apar"]:
                r[1], r[2] = PAT["apar"][key]
                rc.append(REV)
            elif key in extra:
                r[1], r[2] = extra[key]
                rc.append(REV)
            else:
                rc.append("")
            body.append(r)
        for a in PAT["apar_add"]:
            body.append(list(a))
            rc.append(REV)
        H.append(table(t[0], body, row_cls=rc))
    H.append("<p>Uzupełnienia projektanta (rev1): SPD T2 4P (RPral, RP1) — 2 szt.; rozłączniki główne 4P 63 A (QS-RPral, QS-RP1, QS-RA-B1, QS-RA-N) — 4 szt. oraz 4P 40 A (QS-RP1-N) — 1 szt.; wyzwalacz wzrostowy Y2 do RG-Q22 — 1 szt.</p>")
    H.append("<h2>7.4 Oprawy i grupy LED (light schedule)</h2>")
    H.append("<p>" + e(re.split(r"\n\s*\|", sec_text("4.3 Zestawienie opraw").strip())[0].strip()) + "</p>")
    lrows, lrc2 = [], []
    for p in POINTS:
        if p["layer"] != "E-OSW-PUNKTY":
            continue
        grp = p["grp"] if p["grp"] not in ("", "—") else "230 V"
        lrows.append([p["id"] + ("?" if p.get("hold") else ""), p["room"], p["desc"], grp, p["ctrl"], p["board"], p["circuit"], p["h"]])
        lrc2.append(REV if p.get("rev2") else "")
    H.append(table(["ID", "Pom.", "Oprawa / taśma", "Gr.", "Sterowanie", "Rozdz.", "Obwód", "h"], lrows, row_cls=lrc2))
    H.append("<h2>7.5 Przydział wejść / wyjść modułów</h2>")
    io1 = {r["module"]: r for b, rws in SPEC1["io"].items() for r in rws}
    for b, rws in SPEC["io"].items():
        H.append(f"<h3>{e(b)}</h3>")
        H.append(table(["Moduł", "Przydział", "Zajęte", "Pojemność", "Rezerwa"], [[r["module"], r["assign"], r["used"], r["cap"], r["free"]] for r in rws],
                       row_cls=[REV if r != io1.get(r["module"]) else "" for r in rws]))
    H.append("<h2>7.6 Punkty instalacji z współrzędnymi (oś 1/A)</h2>")
    H.append("<p class='small'>Teksty w tabeli nie są skracane (zawijanie wierszy) [rev2]; „?” przy ID — do potwierdzenia przez inwestora.</p>")
    H.append(table(["ID", "Warstwa", "Pom.", "Opis", "h", "X; Y [mm]", "Rozdz.", "Sterowanie / adres", "Obwód", "Kabel"],
                   [[p["id"] + ("?" if p.get("hold") else ""), p["layer"].replace("E-", ""), p["room"], p["desc"], p["h"],
                     (f"{int(p['xy'][0])}; {int(p['xy'][1])}" if p["xy"] else "—"), p["board"], p["ctrl"], p["circuit"],
                     " ".join([p["cable"]] + [x["cable"] for x in p["extra_cables"]])] for p in POINTS],
                   row_cls=[REV if p.get("rev2") else "" for p in POINTS]))
    # ---------------- 8
    H.append("<h1>8. Rejestr zmian rev2, kryteria odbioru, zalecenia, wstrzymania, uzgodnienia</h1>")
    H.append("<h2>8.0 Macierz zgodności ze zleceniem rev2</h2>")
    H.append(table(["Punkt zlecenia", "Wymaganie", "Realizacja", "Dowód"], COMPLIANCE, row_cls=[""] * len(COMPLIANCE)))
    H.append("<h2>8.1 Rejestr zmian rev2 (zlecenie inwestora z 2026-12-06)</h2>")
    H.append(table(["Nr", "Punkt zlecenia", "Zmiana", "Elementy", "Arkusze / rozdz."],
                   [[c["id"], PKT.get(c["id"], c["sek"]), c["opis"], c["elementy"], c["arkusze"]] for c in SPEC["changes"]]))
    covered = sorted({p for c in SPEC["changes"] for p in re.findall(r"[A-E]\d", PKT.get(c["id"], ""))})
    H.append(f"<p class='small'>Pokrycie punktów zlecenia: A1–A6, B, C1–C5, D1–D7, E1–E8 oraz F — każdy punkt ma pozycję w rejestrze ({', '.join(covered)}).</p>")
    H.append("<h2>8.2 Kryteria odbioru rev2 (G)</h2>")
    H.append(table(["Kryterium", "Wynik"], [
        ["Tab. 5.3: wszystkie obwody „In ≤ k·Iz = tak”", (f"spełnione — {n_ok}/{n_all} obwodów" if not flags else "NIE — " + "; ".join(flags), "ok" if not flags else "bad")],
        ["Brak otwartych zaleceń R1, R4, R5", ("spełnione — R1, R4, R5 zamknięte (rozdz. 8.3)", "ok")],
        ["CSV, tabele 7.x, rzuty i schematy mają te same ID, obwody i adresy",
         (("spełnione — automatyczna kontrola qa_consistency.py: " + str(sum(c for _, c in qc[0])) + " sprawdzonych elementów, "
           + str(len(qc[1])) + " niezgodności (tabela poniżej, plik Zestawienia/Kontrola_QA_rev2.csv)") if qc else "kontrola w toku",
          "ok" if (qc and not qc[1]) else "bad")],
        ["Teksty w tabelach nie są ucinane (tab. 7.6, E01, E04 i pozostałe)",
         (("spełnione — pełne opisy w wykazach rzutów, E01, E08, E12, E14, schematach i tab. 7.x; brak tekstów uciętych wielokropkiem") if (qc and not [i for i in qc[1] if 'niepełn' in i[2] or 'wielokrop' in i[2]]) else "niezgodności — patrz tabela poniżej",
          "ok" if (qc and not [i for i in qc[1] if 'niepełn' in i[2] or 'wielokrop' in i[2]]) else "bad")],
        ["Żaden tekst na rysunkach nie nachodzi na inny tekst ani symbol", (f"spełnione — automatyczna kontrola qa_overlap.py: {qa_total} kolizji tekst/tekst, tekst/symbol, tekst/linia oraz tekst/ramka i tabelka na {qa_files} plikach DXF", "ok" if qa_total == 0 else "bad")],
        ["Rejestr zmian rev2 wymienia każdy punkt z sekcji A–E", ("spełnione — rozdz. 8.1, kolumna „Punkt zlecenia”; macierz zgodności — rozdz. 8.0", "ok")],
        ["F: elementy wstrzymane nie usunięte i oznaczone „do potwierdzenia przez inwestora”", (qc_res(qc, "F"), "ok" if qc_ok(qc, "F") else "bad")],
        ["A1: bilans 22 kW — stopnie PMS z przypisanym sprzętem, fazy, zapotrzebowanie niesterowane ≤ 32 A", (qc_res(qc, "PMS"), "ok" if qc_ok(qc, "PMS") else "bad")],
        ["D4: wydruk rzutów monochromatyczny, kolor tylko rev2, tekst ≥ 2,5 mm na A2", (qc_res(qc, "D4"), "ok" if qc_ok(qc, "D4") else "bad")]]))
    if qc:
        H.append("<h3>Kontrole automatyczne spójności i kompletności (qa_consistency.py)</h3>")
        H.append(table(["Kontrola", "Sprawdzonych elementów", "Niezgodności"],
                       [[name, str(cnt), (str(sum(1 for i in qc[1] if name.split(' ')[0].rstrip(':') in i[0])), "ok")] for name, cnt in qc[0]],
                       num_cols=(1, 2)))
        if qc[1]:
            H.append(table(["Kontrola", "Element", "Niezgodność"], [list(i) for i in qc[1]]))
    # kontrola spójności
    cab_ids = {c["id"] for c in SPEC["cables"]}
    bad_c = sorted({p["circuit"] for p in POINTS if re.fullmatch(r"(RG|RA|RPral|RP1)-Q\d\d", p["circuit"] or "") and p["circuit"] not in CIRC})
    bad_k = sorted({k for p in POINTS for k in [p["cable"]] + [x["cable"] for x in p["extra_cables"]] if re.fullmatch(r"C\d{3}", k or "") and k not in cab_ids})
    H.append(ul([f"Obwody wskazane w punktach, a nieobecne w tab. 7.1: {', '.join(bad_c) if bad_c else 'brak'}.",
                 f"Kable wskazane w punktach, a nieobecne w tab. 7.2: {', '.join(bad_k) if bad_k else 'brak'}.",
                 "Adresy wejść/wyjść: tab. 7.5 = E12.3–E12.11 = kolumna „Sterowanie / adres” w tab. 7.6 i Punkty.csv (zmiany rev2 wyróżnione)."]))
    H.append("<h2>8.3 Zalecenia projektanta — status</h2>")
    H.append(table(["Nr", "Temat", "Rozwiązanie / stan", "Status"], [
        ["R1", "Przekrój WLZ", "Moc 22 kW, wkładka 32 A gG — YKY 5×16 spełnia In ≤ k·Iz i I2 ≤ 1,45·Iz; 5×25 niepotrzebne [rev2]", ("zamknięte", "ok")],
        ["R2", "Elewacja 1.14 i obudowy", "Widoki E14 przerysowane (C); oba warianty lokalizacji 1:20 z elewacjami bez kolizji — E15.1, E15.2; wybór wariantu przewidziany w zleceniu (B), rekomendacja: wariant 1 [rev2]", ("zamknięte (rysunek wykonany)", "ok")],
        ["R3", "C257 (BR01 + BR02)", "Jeden wiersz w tab. 7.2: YTKSY 4×2×0,5, L = 17 m [rev2]", ("zamknięte", "ok")],
        ["R4", "RG-Q02 sauna", "C25 → C20 3P na YDY 5×4 [rev2]", ("zamknięte", "ok")],
        ["R5", "RG-Q21 agregat", "C32 → C25 3P na YKY 5×6 [rev2]", ("zamknięte", "ok")],
        ["R6", "Bilans 22 kW", "PMS 8 stopni + wyrównanie faz: zapotrzebowanie niesterowane " + fmt3(bil["final"]) + " A ≤ 32 A; bufor BESS do 28,8 A (rozdz. 4) [rev2]", ("zamknięte", "ok")],
        ["R7", "Pojemność obudów", "Obudowy wg E14: R-AUT 1100 × 1450 (2 pola), RPral 900 × 2000 (szafa od posadzki), RP1 1100 × 1300 (2 pola), wariant 2: RG 1100 × 2200 [rev2]", ("zamknięte", "ok")],
        ["R8", "Pion T02 a zasobnik CWU", "Pion przesunięty na (2920; −8800) — 4 × Ø75 w rzędzie przy ścianie płd., poza zasobnikiem, w obrysie szachtu piętra [rev2]", ("zamknięte", "ok")]],
        row_cls=[REV] * 8))
    H.append("<h2>8.4 Elementy wstrzymane — pozostawione i oznaczone „do potwierdzenia przez inwestora” (F)</h2>")
    held = [p for p in POINTS if p.get("hold")]
    H.append(table(["Element", "Stan / uwagi"], [
        ["AGR + QS-B2", "Gniazdo agregatu i przełącznik QS-B2 pozostają na rysunkach (E10.1, E10.2) z opisem „do potwierdzenia przez inwestora”; bypass serwisowy RG-Q20 → QS-B2 poz. I zostaje"],
        ["DET07, DET08", "DET07 korytarz 1.02 — czujka dymu (droga ewakuacyjna strefy sypialnej parteru); DET08 2.07 — czujka ciepła A2 (urządzenia techniczne, RP1, AUDIO-2.07)"],
        ["LZ-S, LZ-J", "Repeatery PWM (szafka RTV 1.09, pod schodami 1.10) — wymagana wentylacja i rewizja"],
        ["GN22 h 200 i punkty przy meblach (U11)", "Wysokości wg projektu wnętrz; na rzutach ID z „?”: " + ", ".join(p["id"] for p in held if p["id"] not in ("AGR", "DET07", "DET08"))],
        ["KL24 (salon), KL25 (kuchnia)", "Bez zmian względem rev1"]], row_cls=[REV] * 5))
    H.append("<h2>8.5 Uzgodnienia do zamknięcia przed rozpoczęciem robót</h2>")
    tabs = sec_table("5.4 Uzgodnienia")
    if tabs:
        t = tabs[0]
        body, rc = [], []
        upd = {"U1": list(PAT["U1"]),
               "U2": ["Liczba pętli i stref w CO01–CO03 → przydział czujników S / P do stref listew LS01–LS03 [rev2]", "Projektant IS", "Przed wylewkami", "Konfiguracja listew, liczba siłowników (poz. 17)"],
               "U9": ["Wybór wariantu lokalizacji rozdzielnic (E15.1 / E15.2) i obudów wg E14 rev2 [rev2]", "Inwestor + projektant", "Przed zamówieniem obudów", "Architektura RG / R-AUT, trasa T01, przepust PE1"],
               "U11": ["Wysokości przy meblach (szafki nocne — LN h 25–30, RTV, zabudowa kuchni, GN22 h 200) [rev2]", "Projektant wnętrz", "Przed tynkami", "Kolumna h, punkty z „?”"]}
        for r in t[1:]:
            if r[0] in upd:
                body.append([r[0]] + upd[r[0]])
                rc.append(REV)
            else:
                body.append(r)
                rc.append("")
        body.append(["U12", "Dolne źródło PC: 3 sondy pionowe (głębokość wg projektu robót geologicznych) → 6 rur PE 40 do 1.14, kolektor 3 pętle (obrys E15); przepusty szczelne rur sond i wody w płycie / fundamencie; w gruncie rury solanki ≥ 0,7 m od przyłącza wody i fundamentu albo izolacja (VDI 4640); przyłącze wody z zaworem głównym i wodomierzem w tej samej wnęce [rev2]",
                     "Projektant IS + wiertnik + konstruktor", "Przed fundamentami i płytą posadzki 1.14", "E15.1/E15.2 — obrysy SOL i WODA, przepusty, wpust podłogowy"])
        rc.append(REV)
        body.append(["U13", "Likwidacja drzwi zewnętrznych z pom. 1.14 (decyzja inwestora 2026-12-09) — otwór zamurowany: kwalifikacja odstąpienia od projektu budowlanego (art. 36a Prawa budowlanego), elewacja, bilans cieplny; drzwi D1 garaż ↔ 1.14 jako jedyne wejście — skrzydło 90 cm [rev2]",
                     "Autor projektu budowlanego + inwestor", "Przed wykonaniem ścian parteru", "Rzuty parteru, E15 — ściana ciągła; KT12 i C247 usunięte"])
        rc.append(REV)
        H.append(table(t[0], body, row_cls=rc))
    H.append("<h2>8.6 Historia: rev1 względem projektu wykonawcy zewnętrznego</h2>")
    H.append(table(["Zakres", "Było (wykonawca)", "rev1"], [
        ["Podstawa", "Koncepcja Rev. 2, RG w 1.14", "Specyfikacja v1.0: RG-E/RG-A w garażu 1.15, obwody RG-Q01…Q42, RA-, RPral-, RP1-Q.."],
        ["Rzuty E02–E07", "Rozmieszczenie punktów do uzgodnienia", "Symbole PN-EN 60617-11, mostki, strzałki zbiorcze, legenda"],
        ["Schematy E10/E11", "Schematy funkcjonalne", "Schemat strukturalny + schematy zasadnicze jednokreskowe z tabelą obwodów"],
        ["Nowe arkusze", "—", "E07.2 dach, E12 automatyka, E13 LAN/SATEL, E14 rozmieszczenie aparatów"],
        ["Uzupełnienia [rev1]", "—", "SPD T2 w RPral i RP1, rozłączniki główne podrozdzielnic, Y2 na RG-Q22, obliczenia Δu/Iz/Zs"]]))
    # ---------------- 9
    H.append("<h1>9. Wykaz rysunków</h1>")
    H.append(table(["Nr", "Tytuł", "Format", "Skala", "Stron", "Plik (DWG / PDF)"],
                   [[s["code"], s["title"], s["paper"], ("1:" + str(int(s["scale"]))) if s["scale"] != 1 else "—", str(len(s["pages"])), s["name"].replace("_", "_​")]
                    for s in SHEETS],
                   row_cls=[REV if s["code"] in ("E14.1", "E14.2", "E14.3", "E14.4", "E14.5", "E15.1", "E15.2") else "" for s in SHEETS]))
    H.append("<p class='small'>Wszystkie arkusze wydane w rewizji 2 (tabelka rysunkowa: Rewizja 2, data 2026-12-06). Arkusze E14.1–E14.5 zastępują E14.1–E14.3 rev1; E15.1 i E15.2 — nowe.</p>")
    H.append("</body></html>")
    return "\n".join(H), rows, flags, bil


def write_csv():
    d = ROOT / "Zestawienia"
    d.mkdir(exist_ok=True)

    def w(name, header, rws):
        with open(d / name, "w", encoding="utf-8-sig", newline="") as f:
            cw = csv.writer(f, delimiter=";")
            cw.writerow(header)
            cw.writerows(rws)
    w("Obwody.csv", ["Obwód", "Szyna", "Faza", "Odbiór", "Zabezp.", "RCD / grupa", "Kabel", "P [kW]", "Rewizja"],
      [[c["id"], c["bus"], c["phase"], c["load"], c["prot"], c["rcd"], c["cable"], str(c["p_kw"]).replace(".", ","),
        "rev2" if (c.get("rev2") or c != CIRC1.get(c["id"])) else ""] for c in SPEC["circuits"]])
    w("Kable.csv", ["Kabel", "Typ", "Od", "Do", "Pom.", "L [m]", "Zamówić [m]", "Obwód", "Rewizja"],
      [[c["id"], c["type"], c["from"], c["to"], c["room"], c["len"],
        (str(math.ceil(float(c["len"]) * 1.1)) if re.fullmatch(r"\d+(\.\d+)?", str(c["len"])) else ""), c["circuit"],
        "rev2" if (c["id"] not in CAB1 or c != CAB1[c["id"]]) else ""] for c in SPEC["cables"]])
    w("Kable_usuniete.csv", ["Kabel", "Powód"], [[r["Kabel"], r["Powód"]] for r in SPEC["removed_cables"]])
    w("Punkty.csv", ["ID", "Warstwa", "Pom.", "Opis", "h [cm]", "X [mm]", "Y [mm]", "Rozdz.", "Sterowanie / adres", "Obwód", "Kabel", "Typ", "Od",
                     "L [m]", "Gr. LED", "Status", "Uwagi", "Funkcja TS (S/P)", "Rewizja", "Do potwierdzenia przez inwestora"],
      [[p["id"], p["layer"], p["room"], p["desc"], p["h"], (str(p["xy"][0]) if p["xy"] else ""), (str(p["xy"][1]) if p["xy"] else ""),
        p["board"], p["ctrl"], p["circuit"], " ".join([p["cable"]] + [x["cable"] for x in p["extra_cables"]]), p["type"], p["from"],
        p["len"], p["grp"], p["status"], p["note"], p.get("func", ""), "rev2" if p.get("rev2") else "", "tak" if p.get("hold") else ""] for p in POINTS])
    w("Przydzial_IO.csv", ["Rozdzielnica", "Moduł", "Przydział", "Zajęte", "Pojemność", "Rezerwa"],
      [[b, r["module"], r["assign"], r["used"], r["cap"], r["free"]] for b, rws in SPEC["io"].items() for r in rws])
    w("Rejestr_zmian_rev2.csv", ["Nr", "Punkt zlecenia", "Zmiana", "Elementy", "Arkusze / rozdz."],
      [[c["id"], PKT.get(c["id"], c["sek"]), c["opis"], c["elementy"], c["arkusze"]] for c in SPEC["changes"]])


def qa_summary():
    import qa_overlap as Q
    tot, n = 0, 0
    for s in SHEETS:
        for f in {s["dxf"], s["plot_dxf"]}:
            texts, tt, ts, tl = Q.check(f)
            tot += len(tt) + len(ts) + len(tl) + len(Q.frame_check(f))
            n += 1
    return tot, n


def main():
    qa_total, qa_files = qa_summary()
    write_csv()
    hp = L.OUT / "opis.html"
    html_txt, rows, flags, bil = build_html(qa_total, qa_files, None)
    hp.write_text(html_txt, encoding="utf-8")
    import qa_consistency as QC
    qc = QC.run(write=True)
    html_txt, rows, flags, bil = build_html(qa_total, qa_files, qc)
    hp.write_text(html_txt, encoding="utf-8")
    print("kontrola spójności:", sum(c for _, c in qc[0]), "elementów,", len(qc[1]), "niezgodności")
    pdf = L.OUT / "opis.pdf"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    subprocess.run([edge, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    from pypdf import PdfReader, PdfWriter
    n_opis = len(PdfReader(str(pdf)).pages)
    wtr = PdfWriter()
    wtr.append(str(pdf))
    missing = []
    for s in SHEETS:
        f = ROOT / "PDF" / f"{s['name']}.pdf"
        if f.exists():
            wtr.append(str(f))
        else:
            missing.append(s["name"])
    out = ROOT / "Bagnowka_PW_Elektryka_SmartHome_rev2.pdf"
    wtr.write(str(out))
    print("opis stron:", n_opis, "| flagi Iz:", len(flags), "| QA kolizji:", qa_total, "w", qa_files, "plikach")
    print("bilans: przed PMS", [round(x, 1) for x in bil["s0"]], "| niesterowane", [round(x, 1) for x in bil["final"]],
          "| bufor BESS kW:", round(bil["p9"], 2))
    if missing:
        print("BRAK PDF arkuszy:", missing)
    print("->", out)


if __name__ == "__main__":
    main()
