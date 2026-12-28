"""Wyjścia i wejścia ogrodu w RG/IO1 (P-286), wprost z modelu ogrodu e6_osw.WYJ."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ogrod"))


def wiersze():
    import e6_osw as E
    out = [[m, do, f"Ogród {g}, {q}", "P-286"] for g, (m, do, q) in E.WYJ.items()]
    return out + [["RG/IO1", f"DI{10 + i}", f"KL-T.{i}", "P-286"] for i in range(1, 5)] + \
        [["RG/IO1", "DI15", "PIR09 z INT-IORS, światło wejścia", "P-301"], ["RG/IO1", "DO12", "ST-P studnia, stycznik z RG-Q43", "P-308"], ["RG/IO2", "DO23", "NAW sekcja S7", "P-312"]]
