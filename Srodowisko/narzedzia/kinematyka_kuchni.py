# -*- coding: utf-8 -*-
"""Otwieranie frontów kuchni i zabudowy schodów w 4 położeniach, oba warianty półwyspu: kolizje, przejścia, pary wykluczające się, dostęp do przycisków. Kod 1 przy kolizji lub przejściu < 55 cm."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import kinematyka
from bagnowka.model import Model
if __name__ == "__main__":
    zle = 0
    for w in ("F", "Z"):
        m = Model(wariant=w)
        K = kinematyka.sprawdz(m)
        P = [k for k in K if k["przejscie"] is not None and not k["id"].startswith(("ZS", "Z-", "KS", "K-LOD", "K-PIEK", "KB-2"))]      # wejście do kuchni przy otwartej lodówce, piekarniku i spiżarni — osobno (przejscia)
        for k in K:
            if k["kolizje"] or "-v" in sys.argv or k in P and k["przejscie"] < 55: print("  ", w, k["id"], k["nr"], k["ruch"], k["kolizje"], k["przejscie"], k["do"])
        zle += sum(bool(k["kolizje"]) for k in K) + sum(k["przejscie"] < 55 for k in P)
        for n, d in kinematyka.przejscia(m): print(f"   {w} wejście do kuchni — {n}: {d} cm")
        for a, b, x in kinematyka.pary(m): print(f"   {w} nie otworzy się jednocześnie: {a[0]}/{a[1]} i {b[0]}/{b[1]}")
        for i, u in kinematyka.przyciski(m):
            print(f"   {w} {i}: zasłonięte {u} % przy otwartej spiżarni i lodówce"); zle += u > 5
        print(f"otwieranie {w}: {len(K)} ruchów, kolizji {sum(bool(k['kolizje']) for k in K)}, najmniejsze przejście {min(k['przejscie'] for k in P)} cm")
    sys.exit(1 if zle else 0)
