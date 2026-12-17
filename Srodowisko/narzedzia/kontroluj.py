# -*- coding: utf-8 -*-
"""Kontrola koordynacyjna i obliczenia oświetlenia obu wariantów → CSV w Pilotaz…/Kontrola. Kod wyjścia 1, gdy są błędy."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import kontrola as K, sciezki as S
from bagnowka.model import Model
if __name__ == "__main__":
    S.katalogi(); zle = 0
    for war in ("F", "Z"):
        w = K.Kontrola(Model(wariant=war)).wszystko()
        with open(S.WYJ["qa"] / f"kontrola_koordynacyjna_{war}.csv", "w", newline="", encoding="utf-8-sig") as f:
            c = csv.DictWriter(f, fieldnames=list(w[0]), delimiter=";"); c.writeheader(); c.writerows(w)
        for k, v in K.podsumowanie(w).items(): print(f"{war} {k:<14} {v}")
        for q in w:
            if q["wynik"] != "OK" or "-v" in sys.argv: print(f"{war} {q['wynik']:<6} {q['kat']}: {q['id']} — {q['opis']} [{q['wartosc']} / {q['wymog']}]")
        b = sum(q["wynik"] == "BŁĄD" for q in w); u = sum(q["wynik"] == "UWAGA" for q in w); zle += b
        print(f"{war}: {len(w)} sprawdzeń, błędów {b}, uwag {u}")
    sys.exit(1 if zle else 0)
