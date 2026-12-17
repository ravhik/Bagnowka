# -*- coding: utf-8 -*-
"""Scenariusze rodzinne: P2 (W1, W2 z archiwum) i P3 (W2, W3) na tych samych regułach → Kontrola/scenariusze.csv. Kod 1, gdy P3 ma błąd w scenariuszu."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import sciezki as S
from bagnowka.model import Model
from bagnowka.scenariusze import Scenariusze
ARCH = S.PROJEKT / "_archiwum" / "Pilotaz_P2_2026-12-13_dane_i_generatory" / "dane"
ARCH3 = S.PROJEKT / "_archiwum" / "Pilotaz_P3_2026-12-14_dane_i_generatory" / "dane"
def licz():
    M = {"P2": Model(dane=ARCH, wariant="W2"), "P3": Model(dane=ARCH3, wariant="W2"), "P4 bez zgody": Model(wariant="F"), "P4 po zgodzie": Model(wariant="Z")}
    return {k: Scenariusze(m).wszystkie() for k, m in M.items()}
if __name__ == "__main__":
    S.katalogi(); W = licz(); k = list(W)
    with open(S.WYJ["qa"] / "scenariusze.csv", "w", newline="", encoding="utf-8-sig") as f:
        c = csv.writer(f, delimiter=";"); c.writerow(["Nr", "Sytuacja", "Jak często", "Droga", "Wymagane [cm]"] + [f"{q} [cm]" for q in k] + [f"{q} ocena" for q in k])
        for r in zip(*W.values()):
            c.writerow([r[0]["nr"], r[0]["sytuacja"], r[0]["jak_czesto"], r[0]["droga"], r[0]["wymog"]] + [q["cm"] for q in r] + [f"{q['wynik']}: {q['ocena']}" for q in r])
            print(f"{r[0]['nr']:>2} {r[0]['sytuacja'][:58]:<58} ≥{r[0]['wymog']:<4}" + "".join(f"{q['cm']:>7}{'  ' if q['wynik'] == 'OK' else ' !'}" for q in r), "|", r[2]["gdzie"])
    print(" " * 64, *[f"{q}: {sum(x['wynik'] != 'OK' for x in W[q])} błędów" for q in k], sep="  ")
    sys.exit(1 if any(x["wynik"] != "OK" for q in ("P4 po zgodzie",) for x in W[q]) else 0)
