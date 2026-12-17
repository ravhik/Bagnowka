# -*- coding: utf-8 -*-
"""Dane i obliczenia instalacji wod-kan i wentylacji (jedno źródło dla rzutów, schematów i opisu).

Woda: PN-92/B-01706 (jak w PT) — q = 0,682·(Σqn)^0,45 − 0,14; sprawdzenie PN-EN 806-3 (LU).
Kanalizacja: PN-EN 12056-2, system I, K = 0,5.
Wentylacja: PN-B-03430/Az3, WT 2021; strumienie jak w PT (480/480 m³/h) z korektą 1.14 (RACK) i kuchni."""
import csv
import json
import math
from pathlib import Path

GEN = Path(__file__).parent
OUTD = GEN.parent / "Obliczenia"

# ---------------------------------------------------------------- przybory (punkty czerpalne i odpływy)
# id, pom., opis, xy (mm), ZW, CWU, qn ZW [l/s], qn CWU [l/s], DU [l/s], podejście kan. [mm], h [cm]
FIX = [
    ("Z1", "1.11", "zlewozmywak + filtr RO", (2900.0, -11200.0), 1, 1, 0.07, 0.07, 0.8, 50, 50),
    ("ZM1", "1.11", "zmywarka", (2900.0, -10550.0), 1, 0, 0.15, 0.0, 0.8, 50, 50),
    ("PR1", "1.03", "pralka (przesunięta o 0,2 m na płd. — pion KS1 w narożniku)", (11990.0, -5350.0), 1, 0, 0.25, 0.0, 0.8, 50, 90),
    ("ZG1", "1.03", "zlew gospodarczy", (13420.0, -5300.0), 1, 1, 0.07, 0.07, 0.8, 50, 50),
    ("WP1", "1.03", "wpust podłogowy Ø50 z syfonem suchym", (12900.0, -7700.0), 0, 0, 0.0, 0.0, 0.8, 50, 0),
    ("U1", "1.05", "umywalka", (16700.0, -7900.0), 1, 1, 0.07, 0.07, 0.5, 40, 55),
    ("WC1", "1.05", "miska WC podwieszana, stelaż z AAV", (17450.0, -9470.0), 1, 0, 0.13, 0.0, 2.0, 110, 100),
    ("N1", "1.05", "natrysk walk-in, bateria podtynkowa, odpływ liniowy", (17300.0, -10500.0), 1, 1, 0.15, 0.15, 0.6, 50, 100),
    ("WC2", "1.08", "miska WC podwieszana, stelaż z AAV", (11850.0, -10520.0), 1, 0, 0.13, 0.0, 2.0, 110, 100),
    ("U2", "1.08", "umywalka", (12930.0, -11500.0), 1, 1, 0.07, 0.07, 0.5, 40, 55),
    ("ZG2", "1.15", "zlew gospodarczy w garażu", (420.0, -5600.0), 1, 1, 0.07, 0.07, 0.8, 50, 50),
    ("WP2", "1.14", "wpust podłogowy Ø50 z syfonem suchym (zawory bezp., zmiękczacz)", (2000.0, -8600.0), 0, 0, 0.0, 0.0, 0.8, 50, 0),
    ("ZS1", "1.14", "zawór czerpalny serwisowy ze złączką + napełnianie instalacji", (2400.0, -8700.0), 1, 0, 0.15, 0.0, 0.0, 0, 50),
    ("U3", "2.03", "umywalka", (8000.0, -5950.0), 1, 1, 0.07, 0.07, 0.5, 40, 55),
    ("WC3", "2.03", "miska WC podwieszana, stelaż", (9610.0, -4800.0), 1, 0, 0.13, 0.0, 2.0, 110, 100),
    ("W1", "2.03", "wanna", (11060.0, -5000.0), 1, 1, 0.15, 0.15, 0.8, 50, 60),
    ("N2", "2.03", "natrysk walk-in, bateria podtynkowa, odpływ liniowy", (11650.0, -8050.0), 1, 1, 0.15, 0.15, 0.6, 50, 100),
]
GARDEN = [  # punkty poboru w ogrodzie (słupki), linia sezonowa niezmiękczona
    ("ZO1", "teren", "punkt poboru wody — słupek przy podjeździe (płn.)", (5200.0, 2600.0)),
    ("ZO2", "teren", "punkt poboru wody — słupek przy tarasie (płd.)", (8200.0, -19300.0)),
    ("ZO3", "teren", "punkt poboru wody — słupek w ogrodzie zach.", (-3200.0, -11500.0)),
]
FLOOR_OF = lambda room: 1 if room.startswith("2.") else 0

# piony kanalizacyjne
KS = {
    "KS1": dict(xy=(11900.0, -5000.0), d=110, opis="pion KS1 Ø110 (1.03 / 2.03), wywiewka Ø110 ponad dach (PB: wietrzak Ø120)", vent=True),
}
# odpowietrzenia przyborów parteru: zawory napowietrzające (AAV) w stelażach / pod zlewami
AAV = ["WC1", "WC2", "Z1", "ZG2"]


def q_calc(sqn):
    """PN-92/B-01706, budynki mieszkalne."""
    if sqn <= 0:
        return 0.0
    if sqn < 0.07:
        return sqn
    return max(0.682 * sqn ** 0.45 - 0.14, max(0.07, 0.0))


PIPES = [(16, 2.0), (20, 2.0), (25, 2.5), (32, 3.0), (40, 3.5)]   # rury wielowarstwowe PE-RT/Al/PE


def pick_pipe(q_ls, vmax=1.5):
    for D, s in PIPES:
        di = (D - 2 * s) / 1000.0
        v = q_ls / 1000.0 / (math.pi * di ** 2 / 4)
        if v <= vmax:
            return f"{D}×{s:g}", round(v, 2)
    D, s = PIPES[-1]
    di = (D - 2 * s) / 1000.0
    return f"{D}×{s:g}", round(q_ls / 1000.0 / (math.pi * di ** 2 / 4), 2)


def water():
    groups = {
        "kuchnia 1.11": ["Z1", "ZM1"],
        "pion S1 → 2.03": ["U3", "WC3", "W1", "N2"],
        "gałąź wsch. (1.03, 1.05, 1.08)": ["PR1", "ZG1", "U1", "WC1", "N1", "WC2", "U2"],
        "garaż 1.15": ["ZG2"],
        "maszynownia 1.14": ["ZS1"],
    }
    F = {f[0]: f for f in FIX}
    out = []
    tot_zw = tot_cw = 0.0
    for g, ids in groups.items():
        sz = sum(F[i][6] for i in ids)
        sc = sum(F[i][7] for i in ids)
        tot_zw += sz
        tot_cw += sc
        qz = q_calc(sz + sc)      # odcinek ZW przed podgrzewaczem — sumarycznie
        qzw = q_calc(sz)
        qcw = q_calc(sc)
        out.append(dict(odcinek=g, sqn_zw=round(sz, 2), sqn_cw=round(sc, 2), q_zw=round(qzw, 2), q_cw=round(qcw, 2),
                        dn_zw=pick_pipe(qzw)[0], v_zw=pick_pipe(qzw)[1], dn_cw=pick_pipe(qcw)[0] if qcw else "—",
                        v_cw=pick_pipe(qcw)[1] if qcw else 0.0))
    q_all = q_calc(tot_zw + tot_cw)
    out.append(dict(odcinek="przyłącze / zestaw wodomierzowy (ZW + zasilanie podgrzewacza)", sqn_zw=round(tot_zw + tot_cw, 2),
                    sqn_cw=0.0, q_zw=round(q_all, 2), q_cw=0.0, dn_zw=pick_pipe(q_all, 1.5)[0], v_zw=pick_pipe(q_all, 1.5)[1],
                    dn_cw="—", v_cw=0.0))
    q_cwu = q_calc(tot_cw)
    out.append(dict(odcinek="CWU z podgrzewacza (magistrala)", sqn_zw=0.0, sqn_cw=round(tot_cw, 2), q_zw=0.0, q_cw=round(q_cwu, 2),
                    dn_zw="—", v_zw=0.0, dn_cw=pick_pipe(q_cwu)[0], v_cw=pick_pipe(q_cwu)[1]))
    # ciśnienie wymagane na wejściu (przybory najwyżej: natrysk 2.03, h = 3,23 + 2,0 m)
    dp = dict(geod=round((3.23 + 2.0) * 0.0981, 2), straty_rur=0.35, wodomierz=0.25, filtr=0.15, zmiekczacz=0.6,
              zawor_EA=0.25, wyplyw=1.0)
    dp["suma"] = round(sum(dp.values()), 2)
    return out, dict(sqn=round(tot_zw + tot_cw, 2), q=round(q_all, 2), q_cwu=round(q_cwu, 2), p_req=dp)


def circulation():
    """Cyrkulacja CWU: straty ciepła przewodów izolowanych 9 mm (wg WT — w posadzce 6 mm) ≈ 7 W/m."""
    branches = [("CYR-E gałąź wsch. 1.03/1.05/1.08", 19.0), ("CYR-S1 pion S1 → 2.03", 17.0)]
    out = []
    for name, Lm in branches:
        Q = Lm * 2 * 7.0      # zasilanie + cyrkulacja
        m = Q / (1.163 * 5.0)
        out.append(dict(galaz=name, L=Lm, Q=round(Q), m=round(m, 1), dn="16×2", zawor="termostatyczny zawór cyrkulacji 55 °C (np. Danfoss MTCV)"))
    return out


def sewer():
    F = {f[0]: f for f in FIX}
    sdu = sum(f[8] for f in FIX)
    q = max(0.5 * math.sqrt(sdu), 2.0)
    ks1 = ["U3", "WC3", "W1", "N2", "PR1", "ZG1", "WP1"]
    sdu1 = sum(F[i][8] for i in ks1)
    return dict(sdu=round(sdu, 1), q=round(q, 2), ks1_sdu=round(sdu1, 1), ks1_q=round(max(0.5 * math.sqrt(sdu1), 2.0), 2),
                dn_inside="Ø110 (DN100), i ≥ 2 %", dn_outside="Ø160 PVC-U SN8 (lite), i = 1,5 %",
                daily=0.75, tank=10.0, days=round(10.0 * 0.9 / 0.75, 1))


# ---------------------------------------------------------------- wentylacja
# pomieszczenie: (nawiew, wywiew, liczba rur Ø90 / płaskich 51, punkt zaworu xy, typ zaworu)
VENT = {
    "1.04": dict(su=60, ex=0, xy=(15600.0, -5600.0)),
    "1.07": dict(su=60, ex=0, xy=(15600.0, -15000.0)),
    "1.09": dict(su=90, ex=0, xy=(10200.0, -15500.0)),
    "1.10": dict(su=90, ex=0, xy=(8300.0, -11300.0)),
    "1.01": dict(su=0, ex=20, xy=(10600.0, -7400.0)),
    "1.03": dict(su=0, ex=50, xy=(13000.0, -7600.0)),
    "1.05": dict(su=0, ex=60, xy=(16300.0, -9200.0)),
    "1.06": dict(su=0, ex=20, xy=(16600.0, -12300.0)),
    "1.08": dict(su=0, ex=40, xy=(12600.0, -10700.0)),
    "1.11": dict(su=0, ex=110, xy=(4200.0, -10800.0)),
    "1.12": dict(su=0, ex=20, xy=(8000.0, -7300.0)),
    "1.13": dict(su=0, ex=20, xy=(4500.0, -7600.0)),
    "1.14": dict(su=0, ex=30, xy=(3000.0, -8000.0)),
    "2.02": dict(su=40, ex=0, xy=(5000.0, -6200.0)),
    "2.04": dict(su=40, ex=0, xy=(14800.0, -6400.0)),
    "2.05": dict(su=40, ex=0, xy=(15800.0, -10400.0)),
    "2.06": dict(su=60, ex=0, xy=(12500.0, -15200.0)),
    "2.03": dict(su=0, ex=50, xy=(10300.0, -6400.0)),
    "2.03S": dict(su=0, ex=30, xy=(8700.0, -7300.0)),     # sauna — wywiew z kabiny (rura stalowa Ø100)
    "2.07": dict(su=0, ex=30, xy=(6000.0, -12300.0)),
}
TUBE_Q = 30.0   # m³/h na jedną rurę Ø90 (ComfoTube 90) / płaską 51


def vent():
    out = []
    for k, v in VENT.items():
        q = v["su"] or v["ex"]
        n = max(1, math.ceil(q / TUBE_Q))
        out.append(dict(pom=k, rodzaj="nawiew" if v["su"] else "wywiew", q=q, rury=n,
                        typ=("Ø90 okrągła w poddaszu" if k.startswith("2.") else "płaska 51 × 132 w warstwie stropu"),
                        xy=v["xy"]))
    su = sum(v["su"] for v in VENT.values())
    ex = sum(v["ex"] for v in VENT.values())
    return out, dict(su=su, ex=ex, n_su=sum(o["rury"] for o in out if o["rodzaj"] == "nawiew"),
                     n_ex=sum(o["rury"] for o in out if o["rodzaj"] == "wywiew"))


def main():
    w, ws = water()
    c = circulation()
    k = sewer()
    v, vs = vent()
    data = dict(water=w, water_sum=ws, circ=c, sewer=k, vent=v, vent_sum=vs,
                fix=[dict(id=f[0], room=f[1], opis=f[2], xy=f[3], zw=f[4], cw=f[5], qzw=f[6], qcw=f[7], du=f[8], dn=f[9], h=f[10]) for f in FIX],
                garden=[dict(id=g[0], opis=g[2], xy=g[3]) for g in GARDEN])
    (GEN / "inst.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    with open(OUTD / "Przybory_i_punkty.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["ID", "Pom.", "Opis", "ZW", "CWU", "qn ZW [l/s]", "qn CWU [l/s]", "DU [l/s]", "Podejście kan. [mm]", "h [cm]"])
        for x in FIX:
            wr.writerow([x[0], x[1], x[2], "tak" if x[4] else "—", "tak" if x[5] else "—", str(x[6]).replace(".", ","),
                         str(x[7]).replace(".", ","), str(x[8]).replace(".", ","), x[9] or "—", x[10]])
    with open(OUTD / "Wentylacja_bilans.csv", "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["Pom.", "Rodzaj", "Strumień [m³/h]", "Liczba rur", "Typ przewodu"])
        for o in v:
            wr.writerow([o["pom"], o["rodzaj"], o["q"], o["rury"], o["typ"]])
    print(json.dumps(dict(water=w, sum=ws, circ=c, sewer=k, vent_sum=vs), ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
