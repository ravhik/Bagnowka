# -*- coding: utf-8 -*-
"""Projektowe obciążenie cieplne pomieszczeń (PN-EN 12831, metoda uproszczona z danymi
przegród z charakterystyki energetycznej PT) + bilans powietrza wentylacyjnego.

Geometria: rooms.py (wieloboki z podkładu K01/K02). Krawędzie wieloboku klasyfikowane sondą
prostopadłą (300…1500 mm): pomieszczenie sąsiednie / zewnątrz / przestrzeń nieoznaczona
(na piętrze: przestrzeń instalacyjna za ścianką kolankową — wewnątrz izolacji dachu)."""
import csv
import json
import math
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box

import rooms as R

GEN = Path(__file__).parent
OUTD = GEN.parent / "Obliczenia"
OUTD.mkdir(exist_ok=True)

TE = -22.0          # projektowa temperatura zewnętrzna, strefa IV (Białystok)
TME = 6.9           # średnia roczna temperatura zewnętrzna
ETA_HRV = 0.85      # sprawność odzysku ciepła (wartość obliczeniowa)
N50 = 1.5           # krotność wymian przy 50 Pa (wymóg dla budynku z wentylacją mechaniczną — wartość max)
DU_TB = 0.05        # dodatek na mostki cieplne [W/m²K]
U = {"SZ": 0.131, "D1": 0.113, "D2": 0.138, "P1": 0.129, "P2": 0.180, "P3": 0.132, "P4": 0.103,
     "OKNO": 0.90, "OKNO_DACH": 1.10, "DRZWI": 1.30, "SWDG": 0.285, "SD": 2.30, "SN": 1.90, "STROP": 0.25,
     "BRAMA": 1.30}
H_KOND = {0: 3.23, 1: 2.50}   # wysokość ściany zewnętrznej w obliczeniach (parter: posadzka→posadzka; piętro: średnia ściany szczytowej)
H_ROOM = {0: 2.80, 1: 2.45}   # średnia wysokość pomieszczenia (kubatura)
STRIP_W = 680.0               # szerokość przestrzeni instalacyjnej za ścianką kolankową [mm]
COS_DACH = math.cos(math.radians(30.0))
KNEE = {("2.07", "S"), ("2.01", "S"), ("2.02", "N"), ("2.03", "N"), ("2.04", "N")}   # krawędzie zewn. po stronie okapu
STAIR_VOID = box(5722.0, -9578.0, 9882.0, -8578.0)   # otwór schodów w stropie (piętro)

# ---------------------------------------------------------------- dane pomieszczeń
# ti: temperatura [°C]; posadzka (R_λB): gres / panele / deska (decyzja D10); su/ex: nawiew / wywiew [m³/h]
ROOMS = {
    "1.01": dict(n="Wiatrołap", ti=20, fin="gres", su=0, ex=20),
    "1.02": dict(n="Komunikacja", ti=20, fin="gres", su=0, ex=0),
    "1.03": dict(n="Pralnia", ti=20, fin="gres", su=0, ex=50),
    "1.04": dict(n="Gabinet / pokój gościnny", ti=20, fin="panele", su=60, ex=0),
    "1.05": dict(n="Łazienka z prysznicem", ti=24, fin="gres", su=0, ex=60),
    "1.06": dict(n="Garderoba główna", ti=20, fin="panele", su=0, ex=20),
    "1.07": dict(n="Sypialnia główna", ti=20, fin="panele", su=60, ex=0),
    "1.08": dict(n="WC gościnne", ti=24, fin="gres", su=0, ex=40),
    "1.09": dict(n="Salon", ti=20, fin="deska", su=90, ex=0),
    "1.10": dict(n="Jadalnia i komunikacja", ti=20, fin="gres", su=90, ex=0),
    "1.11": dict(n="Kuchnia", ti=20, fin="gres", su=0, ex=110),
    "1.12": dict(n="Śluza / garderoba garażowa", ti=20, fin="gres", su=0, ex=20),
    "1.13": dict(n="Spiżarnia", ti=20, fin="gres", su=0, ex=20),
    "1.14": dict(n="Pomieszczenie techniczne", ti=20, fin="gres", su=0, ex=30),
    "1.15": dict(n="Garaż dwustanowiskowy", ti=12, fin="gres", su=0, ex=0),
    "2.01": dict(n="Hol i schody", ti=20, fin="gres", su=0, ex=0),
    "2.02": dict(n="Pokój córki", ti=20, fin="panele", su=40, ex=0),
    "2.03": dict(n="Łazienka / sauna", ti=24, fin="gres", su=0, ex=80),
    "2.04": dict(n="Pokój starszego syna", ti=20, fin="panele", su=40, ex=0),
    "2.05": dict(n="Pokój młodszego syna", ti=20, fin="panele", su=40, ex=0),
    "2.06": dict(n="Siłownia / rekreacja", ti=20, fin="panele", su=60, ex=0),
    "2.07": dict(n="Magazynek / serwis (rekuperator)", ti=20, fin="gres", su=0, ex=30),
}
R_LB = {"gres": 0.02, "panele": 0.10, "deska": 0.10}

# otwory zewnętrzne (z podkładu: szerokość, PB: wysokość) — (pomieszczenie, opis, szer., wys., U-klucz, kierunek)
OPENINGS = [
    ("1.01", "Dz1 drzwi wejściowe", 1.00, 2.30, "DRZWI", "N"),
    ("1.01", "doświetle przy Dz1", 0.80, 2.30, "OKNO", "N"),
    ("1.03", "O3", 0.80, 2.30, "OKNO", "N"),
    ("1.04", "O4", 1.10, 2.30, "OKNO", "N"),
    ("1.04", "O3", 0.90, 2.30, "OKNO", "E"),
    ("1.05", "O3", 0.84, 2.30, "OKNO", "E"),
    ("1.06", "O8", 0.80, 2.30, "OKNO", "E"),
    ("1.07", "O4", 1.90, 2.30, "OKNO", "S"),
    ("1.09", "O5", 2.75, 2.30, "OKNO", "S"),
    ("1.10", "O6", 3.00, 2.30, "OKNO", "S"),
    ("1.11", "O1", 1.70, 1.40, "OKNO", "W"),
    ("1.11", "O7", 1.00, 2.30, "OKNO", "S"),
    ("1.15", "O2", 2.00, 0.80, "OKNO", "W"),
    ("1.15", "DG1 brama garażowa", 5.50, 2.30, "BRAMA", "N"),
    ("2.01", "O8", 1.20, 1.90, "OKNO", "W"),
    ("2.02", "O8", 1.20, 1.90, "OKNO", "W"),
    ("2.02", "O10 okno dachowe", 0.78, 1.60, "OKNO_DACH", "N"),
    ("2.03", "O10 okno dachowe", 0.78, 1.60, "OKNO_DACH", "N"),
    ("2.04", "O8", 1.20, 1.90, "OKNO", "E"),
    ("2.04", "O10 okno dachowe", 0.78, 1.60, "OKNO_DACH", "N"),
    ("2.05", "O8", 1.20, 1.90, "OKNO", "E"),
    ("2.06", "O9 (PDLC)", 2.75, 2.60, "OKNO", "S"),
]


def classify_edges(floor, poly, name):
    """Lista (długość [m], rodzaj, sąsiad) dla krawędzi wieloboku."""
    lab, outside, _, _w = R.labelled(floor)
    my = R.ROOM_LAB[floor][name]
    inv = {v: k for k, v in R.ROOM_LAB[floor].items()}
    out = []
    cs = list(poly.exterior.coords)
    sign = 1.0 if Polygon(cs).exterior.is_ccw else -1.0
    for a, b in zip(cs[:-1], cs[1:]):
        L = math.dist(a, b)
        if L < 60:
            continue
        dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        nx, ny = dy * sign, -dx * sign          # normalna zewnętrzna
        kinds = {}
        for t in (0.2, 0.5, 0.8):                # kilka punktów wzdłuż krawędzi
            mx, my_ = a[0] + dx * L * t, a[1] + dy * L * t
            kind = None
            for d in (120, 300, 500, 700, 900, 1200, 1500):
                v = R.lab_at(floor, mx + nx * d, my_ + ny * d)
                if v in (0, my):
                    continue
                if v in outside or v == -1:
                    kind = ("ext", None)
                elif v in inv:
                    kind = ("room", inv[v])
                else:
                    kind = ("strip", v)
                break
            kinds[kind] = kinds.get(kind, 0) + 1
        kind = max(kinds, key=kinds.get) if kinds else (None, None)
        if kind is None:
            kind = (None, None)
        out.append((L / 1000.0, kind[0], kind[1], (dx, dy), (nx, ny)))
    return out


def facing(n):
    nx, ny = n
    if abs(nx) > abs(ny):
        return "E" if nx > 0 else "W"
    return "N" if ny > 0 else "S"


def compute():
    polys = {0: R.rooms(0), 1: R.rooms(1)}
    garage = polys[0]["1.15"]
    fp = {0: R.footprint(0), 1: R.footprint(1)}
    res = {}
    for fl in (0, 1):
        for name, poly in polys[fl].items():
            d = dict(ROOMS[name])
            ti = d["ti"]
            dT = ti - TE
            A = poly.area / 1e6
            if name == "2.01":
                A -= poly.intersection(STAIR_VOID).area / 1e6
            edges = classify_edges(fl, poly, name)
            ext_len = {}
            room_len = {}
            strip_len = 0.0
            for L, kind, nb, dvec, nvec in edges:
                if kind == "ext":
                    f = facing(nvec)
                    ext_len[f] = ext_len.get(f, 0.0) + L
                elif kind == "room":
                    room_len[nb] = room_len.get(nb, 0.0) + L
                elif kind == "strip":
                    strip_len += L
            ops = [o for o in OPENINGS if o[0] == name]
            A_win = {}
            phi = {}
            # otwory
            for _, opis, w, h, uk, f in ops:
                a = w * h
                A_win[f] = A_win.get(f, 0.0) + (a if uk != "OKNO_DACH" else 0.0)
                phi[f"otwór {opis}"] = a * (U[uk] + DU_TB) * dT
            # ściany zewnętrzne (netto)
            for f, L in ext_len.items():
                hw = H_KOND[fl]
                if fl == 1 and (name, f) in KNEE:
                    hw = 1.05                                        # ścianka kolankowa zewnętrzna (strona okapu)
                Aw = max(0.0, L * 1.06 * hw - A_win.get(f, 0.0))    # ×1,06 ≈ wymiar zewnętrzny w narożach
                phi[f"ściana zewn. {f}"] = Aw * (U["SZ"] + DU_TB) * dT
            # podłoga na gruncie (PN-EN 12831: f_g1·f_g2·U_equiv·G_w)
            if fl == 0:
                fg2 = (ti - TME) / (ti - TE)
                Ueq = 0.13 if name != "1.15" else 0.17
                phi["podłoga na gruncie"] = A * 1.45 * fg2 * (Ueq + DU_TB * 0.0) * dT
            # garaż (12 °C) — ściany i strop
            if fl == 0 and name != "1.15":
                Lg = room_len.get("1.15", 0.0)
                if Lg:
                    phi["ściana do garażu"] = Lg * 2.80 * U["SWDG"] * (ti - 12.0)
            if fl == 1:
                over_g = poly.intersection(garage).area / 1e6
                if over_g > 0.2:
                    phi["strop nad garażem"] = over_g * (U["P3"] + DU_TB) * (ti - 12.0)
                # dach: rzut pomieszczenia + przestrzeń za ścianką kolankową, pochylenie 30°
                A_strip = strip_len * STRIP_W / 1000.0
                A_roof = (A + A_strip) / COS_DACH
                A_rw = sum(w * h for _, _, w, h, uk, _ in ops if uk == "OKNO_DACH")
                phi["dach"] = max(0.0, A_roof - A_rw) * (U["D1"] + DU_TB) * dT
            if fl == 0 and name != "1.15":
                unc = poly.difference(fp[1]).area / 1e6
                if unc > 0.3:
                    phi["dach nad parterem"] = unc * (U["D2"] + DU_TB) * dT
            if fl == 1:
                exp_ = poly.difference(fp[0]).area / 1e6
                if exp_ > 0.3:
                    phi["podłoga nad terenem (P4)"] = exp_ * (U["P4"] + DU_TB) * dT
            if name == "1.15":
                # garaż: stropodach D2 nad częścią bez piętra
                over = polys[1]
                cov = sum(p.intersection(poly).area for p in over.values()) / 1e6
                phi["stropodach D2"] = max(0.0, A - cov - 10.0) * (U["D2"] + DU_TB) * dT   # -10 m² pod strefą 2.02 (strop P3 do pom. ogrzewanych)
            # pomieszczenia o innej temperaturze (łazienki 24 °C -> sąsiedzi 20 °C)
            for nb, L in room_len.items():
                tn = ROOMS[nb]["ti"]
                if tn < ti and nb != "1.15":
                    phi[f"do {nb}"] = L * H_ROOM[fl] * U["SD"] * (ti - tn)
            if ti > 20 and fl == 0:
                phi["strop do pom. 20 °C"] = A * U["STROP"] * (ti - 20.0)
            if ti > 20 and fl == 1:
                pass
            PHI_T = sum(phi.values())
            # wentylacja
            V = A * H_ROOM[fl]
            n_exp = len([f for f in A_win])
            e = 0.0 if not ops else (0.03 if n_exp > 1 else 0.02)
            V_inf = 2.0 * V * N50 * e
            th_su = TE + ETA_HRV * (20.0 - TE)
            fv = (ti - th_su) / (ti - TE)
            V_tr = max(0.0, d["ex"] - d["su"])          # powietrze dopływające z sąsiednich pomieszczeń (20 °C)
            f_tr = max(0.0, (ti - 20.0) / (ti - TE))
            if name == "1.15":
                V_inf = 0.0
                V_nat = 0.5 * V                       # wentylacja grawitacyjna garażu, n = 0,5 1/h
                PHI_V = 0.34 * V_nat * dT
            else:
                PHI_V = 0.34 * (V_inf + d["su"] * fv + V_tr * f_tr) * dT
            PHI = PHI_T + PHI_V
            res[name] = dict(name=d["n"], floor=fl, ti=ti, A=round(A, 2), V=round(V, 1), fin=d["fin"],
                             R_lb=R_LB[d["fin"]], su=d["su"], ex=d["ex"],
                             ext={k: round(v, 2) for k, v in ext_len.items()}, strip=round(strip_len, 2),
                             nb={k: round(v, 2) for k, v in room_len.items()},
                             phi_parts={k: round(v, 1) for k, v in phi.items()},
                             PHI_T=round(PHI_T, 1), V_inf=round(V_inf, 1), PHI_V=round(PHI_V, 1), PHI=round(PHI, 1),
                             q=round(PHI / A, 1) if A else 0.0,
                             poly=[[round(x, 1), round(y, 1)] for x, y in poly.exterior.coords])
    return res


def main():
    res = compute()
    (GEN / "ozc.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    heated = {k: v for k, v in res.items() if k != "1.15"}
    tot_T = sum(v["PHI_T"] for v in heated.values())
    tot_V = sum(v["PHI_V"] for v in heated.values())
    with open(OUTD / "OZC_pomieszczenia.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Pom.", "Nazwa", "ti [°C]", "A [m²]", "V [m³]", "Φ_T [W]", "Φ_V [W]", "Φ_HL [W]", "q [W/m²]",
                    "Nawiew [m³/h]", "Wywiew [m³/h]", "Posadzka"])
        for k in sorted(res):
            v = res[k]
            w.writerow([k, v["name"], v["ti"], f"{v['A']:.2f}".replace(".", ","), f"{v['V']:.1f}".replace(".", ","),
                        round(v["PHI_T"]), round(v["PHI_V"]), round(v["PHI"]), f"{v['q']:.1f}".replace(".", ","),
                        v["su"], v["ex"], v["fin"]])
    print(f"{'pom':5s} {'ti':>3s} {'A':>6s} {'Φ_T':>6s} {'Φ_V':>6s} {'Φ':>6s} {'q':>5s}  zewn. [m]  / sąsiedzi")
    for k in sorted(res):
        v = res[k]
        print(f"{k:5s} {v['ti']:3d} {v['A']:6.2f} {v['PHI_T']:6.0f} {v['PHI_V']:6.0f} {v['PHI']:6.0f} {v['q']:5.1f}  {v['ext']}  strip={v['strip']}  {v['nb']}")
    print(f"\nDom (bez garażu): A={sum(v['A'] for v in heated.values()):.1f} m²  Φ_T={tot_T:.0f} W  Φ_V={tot_V:.0f} W  Φ_HL={tot_T + tot_V:.0f} W")
    print(f"Garaż 1.15: Φ={res['1.15']['PHI']:.0f} W")
    print(f"Wentylacja: nawiew {sum(v['su'] for v in res.values())} m³/h, wywiew {sum(v['ex'] for v in res.values())} m³/h")


if __name__ == "__main__":
    main()
