# -*- coding: utf-8 -*-
"""Sprawdzenie strefy wobec WT (obie wersje: 2026 i 2002): światło dzienne 1:8, wysokości, schody, balustrada, drzwi, posadzka przed paleniskiem. Kod 1 przy niespełnieniu."""
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[4] / "Srodowisko"; sys.path.insert(0, str(S / "narzedzia"))
from bagnowka.model import Model
m = Model(); A = m.ar; W = []
d = lambda p, n, jest, wym, ok: W.append((p, n, jest, wym, ok))
def szklo(o):                                                       # światło ościeżnicy: otwór minus rama (ok. 70 mm z każdej strony, słupek 80)
    x0, y0, x1, y1 = o["rect"]; b = max(x1 - x0, y1 - y0) - 140 - 80 * (len(o.get("podzial", [1])) - 1); h = o["z"][1] - o["z"][0] - 140
    return b * h / 1e6
for n, pk in (("1.09 Salon", ["1.09"]), ("1.10 + 1.11 Jadalnia z kuchnią (otwarte)", ["1.10", "1.11"])):
    ok = [o for o in A["otwory"].values() if o["pom"] in pk and o["strona"] in "SWNE" and o["typ"] in ("okno", "drzwi_tarasowe", "przeszklenie")]
    f, s = sum(m.pom[p].area for p in pk) / 1e6, sum(szklo(o) for o in ok)
    d("WT26 § 53, WT02 § 57", f"światło dzienne: {n}", f"{s:.2f} / {f:.2f} m² = 1:{f / s:.1f}", "≥ 1:8", s / f >= 1 / 8)
for k, p in A["pomieszczenia"].items():
    if k in ("1.09", "1.10", "1.11"): d("WT26 § 67, WT02 § 72", f"wysokość {k}", f"{p['wys'] / 1000:.2f} m", "≥ 2,50 m", p["wys"] >= 2500)
s = A["schody"]; b = s["rect"][3] - s["rect"][1]
d("WT26 § 63, WT02 § 68", "schody: wysokość stopnia", f"{s['wys']} mm", "≤ 190 mm", s["wys"] <= 190)
d("WT26 § 63, WT02 § 68", "schody: szerokość użytkowa biegu (minus balustrada 60 mm)", f"{b - 60} mm", "≥ 800 mm", b - 60 >= 800)
d("WT26 § 64, WT02 § 69", "schody: 2h + s", f"{2 * s['wys'] + s['gl']} mm", "600–650 mm", 600 <= 2 * s["wys"] + s["gl"] <= 650)
d("WT26 § 326, WT02 § 298", "balustrada schodów", f"{s['balustrada']['wys']} mm", "≥ 900 mm (dom jednorodzinny)", s["balustrada"]["wys"] >= 900)
o = A["otwory"]["D4"]; d("WT26 § 70", "drzwi D4 do spiżarni (wymóg dotyczy pomieszczeń stałego pobytu i kuchni — tu zalecenie)", f"{o['rect'][2] - o['rect'][0]} × {o['z'][1]} mm", "≥ 800 × 2000 mm", o["rect"][2] - o["rect"][0] >= 800 and o["z"][1] >= 2000)
k, g = A["kominek"]["wklad"]["rect"], A["posadzki"]["P2"]["granica_y"]
d("WT26 § 277 (WT02 § 265: 0,3 m)", "posadzka niepalna przed szybą płd. kominka", f"{k[1] - g} mm", "≥ 500 mm", k[1] - g >= 500)
for p, n, j, w, ok in W: print(f"{'OK' if ok else 'BŁĄD':<5} {n:<70} {j:<28} {w:<28} {p}")
sys.exit(0 if all(w[-1] for w in W) else 1)
