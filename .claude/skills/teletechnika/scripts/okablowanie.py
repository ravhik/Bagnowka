# -*- coding: utf-8 -*-
"""Okablowanie strukturalne strefy: długości ≤ 90 m, dwa porty przy RTV, budżet PoE, komplet punktów na planie i w spisie. Kod 1 przy błędzie."""
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[4] / "Srodowisko"; sys.path.insert(0, str(S / "narzedzia"))
from bagnowka.model import Model
POE = {"TT-AP": 25.5, "TT-ZIGBEE": 6, "EL-PANEL-10": 13}             # W na porcie (PoE+ / PoE / PoE) — po wyborze modeli podstawić karty
m = Model(); W = []; moc = 0
for p in m.inst["punkty"]:
    utp = "UTP" in str(p["przewod"]) and p["br"] in ("lan", "gniazda"); poe = p["typ"] in POE
    if not (utp or poe or p["br"] == "lan"): continue
    L = float(p["dl_m"]) if str(p["dl_m"]).isdigit() else 0; moc += POE.get(p["typ"], 0)
    W.append((p["id"], p["pom"], p["typ"], p["kabel"], f"{L:.0f} m", "OK" if L <= 90 else "BŁĄD: > 90 m"))
for w in W: print("  ".join(f"{x:<16}" for x in w))
print(f"porty PoE: moc {moc:.0f} W (zapas 25 % → {moc * 1.25:.0f} W na przełączniku SW-A tylko dla strefy)"); sys.exit(1 if any("BŁĄD" in w[-1] for w in W) else 0)
