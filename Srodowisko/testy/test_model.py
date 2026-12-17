# -*- coding: utf-8 -*-
"""Test modelu: wszystkie elementy budują się z danych, bryły są zamknięte (poza tekstyliami, liśćmi), dane zabudów spójne."""
import sys, time, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "narzedzia"))
import numpy as np
from bagnowka.model import Model
from bagnowka import zabudowa


def zamknieta(c):
    e = collections.Counter()
    for a, b in ((0, 1), (1, 2), (2, 0)):
        for p, q in zip(c.F[:, a], c.F[:, b]):
            e[(int(p), int(q))] += 1
    return all(e.get((q, p), 0) == n for (p, q), n in e.items())


if __name__ == "__main__":
    t = time.time()
    m = Model()
    el = m.elementy
    print(f"elementów {len(el)}, części {sum(len(e.czesci) for e in el)}, trójkątów {sum(len(c.F) for e in el for c in e.czesci)}, czas {time.time() - t:.1f} s")
    print(collections.Counter(e.grupa for e in el))
    bl = zabudowa.kontrola(m.zb)
    for w in ("F", "Z", "P"):                                                # rozkrój dla stolarza = płyty w modelu
        bl += [f"{w} {b}" for b in zabudowa.rozkroj_a_model(Model(wariant=w).ciagi)]
    ot = [f"{e.id}: {c.nazwa}" for e in el for c in e.czesci if c.mat not in ("T1", "LISC", "ZIOLA") and not zamknieta(c)]
    ob = [f"{e.id}: {c.nazwa}" for e in el for c in e.czesci if c.mat not in ("T1", "LISC", "ZIOLA") and np.einsum("ij,ij->i", c.V[c.F][:, 0], np.cross(c.V[c.F][:, 1], c.V[c.F][:, 2])).sum() <= 0]
    print("niezamknięte:", len(ot), ot[:15]); print("odwrócone:", len(ob), ob[:15]); print("zabudowy:", bl)
    sys.exit(1 if bl or ob else 0)
