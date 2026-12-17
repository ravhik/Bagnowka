# -*- coding: utf-8 -*-
"""Test biblioteki: każdy obiekt ma kształt, gabaryt bryły = wymiary z katalogu (±2 mm), punkt wstawienia wg montażu,
kody materiałów istnieją, metadane są kompletne, rzut i widok niepuste."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "narzedzia"))
import yaml

from bagnowka import obiekty, sciezki as S

WYMAG = ("nazwa", "kat", "producent", "model", "wym", "wer", "zrodlo", "ifc", "mont", "uzyt", "serw")


def sprawdz():
    kat = yaml.safe_load((S.BIBL / "katalog.yaml").read_text(encoding="utf-8"))
    mat = yaml.safe_load((S.DANE / "materialy.yaml").read_text(encoding="utf-8"))
    bl = []
    for i, m in kat.items():
        bl += [f"{i}: brak pola {k}" for k in WYMAG if k not in m]
        bl += [f"{i}: brak strefy {'użytkowej' if k == 'uzyt' else 'serwisowej'}" for k in ("uzyt", "serw") if not m.get(k)]
        bl += [f"{i}: błędna strefa {k} {b}" for k in ("uzyt", "serw") for b in m.get(k) or [] if len(b) != 6 or any(b[j] >= b[j + 3] for j in range(3))]
        if i not in obiekty.REJ:
            bl.append(f"{i}: brak kształtu")
            continue
        try:
            o = obiekty.zbuduj(i)
        except Exception as e:
            bl.append(f"{i}: {type(e).__name__} {e}")
            continue
        lo, hi = o.bbox()
        d = hi - lo
        if m.get("zmienny"):                                                 # wypełnienie półki o zmiennej liczbie elementów: gabaryt z katalogu jest maksimum
            if any(a > b + 2 for a, b in zip(d, m["wym"])) or hi[1] > 2:
                bl.append(f"{i}: wypełnienie większe niż gabaryt {d.round(1).tolist()} > {m['wym']}")
            bl += [f"{i}: nieznany materiał {c.mat}" for c in o.czesci if c.mat not in mat]
            continue
        if any(abs(a - b) > 2 for a, b in zip(d, m["wym"])):
            bl.append(f"{i}: bryła {d.round(1).tolist()} ≠ katalog {m['wym']}")
        if m["mont"] in ("scienny", "puszka", "zabudowa") and abs(hi[1]) > 2:
            bl.append(f"{i}: tył nie leży w y = 0 ({hi[1]:.1f})")
        if m["mont"] == "wolny" and max(abs(lo[0] + hi[0]), abs(lo[1] + hi[1])) > 4:
            bl.append(f"{i}: środek rzutu ≠ (0, 0): {lo.round()} … {hi.round()}")
        bl += [f"{i}: nieznany materiał {c.mat}" for c in o.czesci if c.mat not in mat]
        if not o.widok("z") or not o.widok("y"):
            bl.append(f"{i}: pusty rzut lub widok")
    bl += [f"{i}: kształt bez metadanych" for i in obiekty.REJ if i not in kat]
    return len(kat), bl


if __name__ == "__main__":
    n, bl = sprawdz()
    print(f"biblioteka: obiektów {n}, błędów {len(bl)}")
    print("\n".join(bl))
    sys.exit(1 if bl else 0)
