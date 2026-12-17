# -*- coding: utf-8 -*-
"""Zapis scen do renderów P4: projekt docelowy (F), stan po zgodach (Z), przyszłe miejsce psa (P) i stany otwarcia. scena_kuchni.py [nazwa…]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import scena, sciezki as S
from bagnowka.model import Model
SZUF = {"KA-1": {2: 430}, "KA-3": {2: 440, 1: 300, 0: 160}, "KA-4": {0: 440}, "KC-1": {2: 430, 1: 250}, "KC-2": {2: 300}, "KC-3": {1: 380}, "KD-1": {2: 380, 1: 220}, "KB-4": {1: 350}, "KS-1": {2: 230, 1: 150}}
SCHODY = {"ZS-1": {0: 100}, "ZS-3": {0: 100, 1: 95}, "ZS-4": {0: 100, 1: 95}}
STANY = {  # nazwa: (wariant, stan otwarcia)
    "F": ("F", {}), "Z": ("Z", {}), "P": ("P", {}), "zaslona": ("F", {"K-O6": {"zasunieta": 1}}), "szuflady": ("F", SZUF), "lodowka": ("F", {"K-LOD": {"drzwi": 100, "szuflada": 330}}),
    "spiz45": ("Z", {"KB-2": {0: 45}}), "spiz": ("Z", {"KB-2": {0: 90}}), "praca": ("Z", {"KB-2": {0: 90}, "K-PIEK": {"otwarty": 1}}),
    "robot_wyj": ("F", {"Z-ROBOT": {"xy": [6940, -10300], "rot": 8}}), "robot_otw": ("F", {"ZS-3": {0: 100}}),
    "schody_otw": ("F", SCHODY), "wszystko_otw": ("F", {**SCHODY, "KB-2": {0: 90}, "KK-2": {0: 90}, "KD-1": {2: 380}, "K-PIEK": {"otwarty": 1}}),
}
if __name__ == "__main__":
    S.katalogi()
    for n in sys.argv[1:] or STANY:
        w, st = STANY[n]
        print(f"scena {n}:", scena.zapisz(Model(wariant=w, stan=st), S.WYJ["rob"] / f"scena_{n}"), "części", flush=True)
