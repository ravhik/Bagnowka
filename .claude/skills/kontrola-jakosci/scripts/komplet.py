# -*- coding: utf-8 -*-
"""Kompletność i aktualność dokumentacji strefy: każdy arkusz ma DXF, DWG i PDF w dobrym formacie, pliki nowsze niż dane, wyniki kontroli bez błędów. Kod 1 przy brakach."""
import csv
import json
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[4]; S = P / "Srodowisko"; sys.path.insert(0, str(S / "narzedzia"))
if __name__ == "__main__" and sys.argv[1:] == ["--pd09"]:
    import os
    os.chdir(S.parent)
    sys.path.insert(0, str(S / "narzedzia" / "pd9"))
    from pakiet import komplet
    komplet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd07"]:
    import os
    os.chdir(S.parent)
    sys.path.insert(0, str(S / "narzedzia" / "pd7"))
    from pakiet import komplet
    komplet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd06"]:
    import os
    os.chdir(S.parent)
    sys.path.insert(0, str(S / "narzedzia" / "pd6"))
    from pakiet import komplet
    komplet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd05"]:
    sys.path.insert(0, str(S / "narzedzia" / "pd5"))
    from wydanie_pd import check
    import zipfile, hashlib
    folder = P / "Poddasze PD05"
    with zipfile.ZipFile(folder / "PD05_do_uzgodnien.zip") as z:
        assert not z.testzip()
        with (folder / "Kontrola/SHA256.csv").open(encoding="utf-8-sig", newline="") as src:
            for name, size, digest in list(csv.reader(src, delimiter=";"))[1:]:
                path = folder / name.replace("DXF/", "_robocze/dxf/")
                assert hashlib.sha256(path.read_bytes()).hexdigest() == digest == hashlib.sha256(z.read(name)).hexdigest(), name
    check(zapis=False)
    print("PD05 • sprawdzono komplet projektu wnętrz i sumy kontrolne")
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd04"]:
    sys.path.insert(0, str(S / "narzedzia" / "pd4"))
    from wydanie_pd import check
    import zipfile, hashlib
    folder = P / "Poddasze PD04"
    with zipfile.ZipFile(folder / "PD04_do_uzgodnien.zip") as z:
        assert not z.testzip()
        with (folder / "Kontrola/SHA256.csv").open(encoding="utf-8-sig", newline="") as src:
            for name, size, digest in list(csv.reader(src, delimiter=";"))[1:]:
                path = folder / name.replace("DXF/", "_robocze/dxf/")
                assert hashlib.sha256(path.read_bytes()).hexdigest() == digest == hashlib.sha256(z.read(name)).hexdigest(), name
    check(zapis=False)
    print("PD04 • sprawdzono komplet projektu wnętrz i sumy kontrolne")
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd03"]:
    sys.path.insert(0, str(S / "narzedzia" / "pd3"))
    from wydanie_pd import check
    import zipfile, hashlib
    folder = P / "Poddasze PD03"
    with zipfile.ZipFile(folder / "PD03_do_uzgodnien.zip") as z:
        assert not z.testzip()
        with (folder / "Kontrola/SHA256.csv").open(encoding="utf-8-sig", newline="") as src:
            for name, size, digest in list(csv.reader(src, delimiter=";"))[1:]:
                path = folder / name.replace("DXF/", "_robocze/dxf/")
                assert hashlib.sha256(path.read_bytes()).hexdigest() == digest == hashlib.sha256(z.read(name)).hexdigest(), name
    check(zapis=False)
    print("PD03 • sprawdzono komplet projektu wnętrz i sumy kontrolne")
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd02"]:
    sys.path.insert(0, str(S / "narzedzia" / "pd2"))
    from wydanie_pd import check
    import zipfile, hashlib
    folder = P / "Poddasze PD02"
    with zipfile.ZipFile(folder / "PD02_do_uzgodnien.zip") as z:
        assert not z.testzip()
        with (folder / "Kontrola/SHA256.csv").open(encoding="utf-8-sig", newline="") as src:
            for name, size, digest in list(csv.reader(src, delimiter=";"))[1:]:
                path = folder / name.replace("DXF/", "_robocze/dxf/")
                assert hashlib.sha256(path.read_bytes()).hexdigest() == digest == hashlib.sha256(z.read(name)).hexdigest(), name
    check(zapis=False)
    print("PD02 • sprawdzono komplet wydania koordynacyjnego i sumy kontrolne")
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd01"]:
    sys.path.insert(0, str(S / "narzedzia" / "pd"))
    from wydanie_pd import check
    import zipfile, hashlib
    folder = P / "Poddasze PD01"
    with zipfile.ZipFile(folder / "PD01_do_uzgodnien.zip") as z:
        assert not z.testzip()
        with (folder / "Kontrola/SHA256.csv").open(encoding="utf-8-sig", newline="") as src:
            for name, size, digest in list(csv.reader(src, delimiter=";"))[1:]:
                path = folder / name.replace("DXF/", "_robocze/dxf/")
                assert hashlib.sha256(path.read_bytes()).hexdigest() == digest == hashlib.sha256(z.read(name)).hexdigest(), name
    check(zapis=False)
    print("PD01 • sprawdzono komplet wydania koordynacyjnego i sumy kontrolne")
    sys.exit(0)
import numpy as np
import pymupdf
from bagnowka import sciezki as K
W = []; d = lambda co, ok, inf="": W.append((bool(ok), co, inf))
dane = max(f.stat().st_mtime for f in list((S / "dane").glob("*.yaml")) + [S / "biblioteka" / "katalog.yaml"])
ARK = {f"P2-{i:02d}": "A2" for i in range(1, 20)}; FM = {"A1": (841, 594), "A2": (594, 420)}
for a, f in ARK.items():
    x, w, p = K.WYJ["dxf"] / f"{a}.dxf", K.WYJ["dwg"] / f"{a}.dwg", K.WYJ["pdf"] / f"{a}.pdf"
    br = [q.suffix for q in (x, w, p) if not q.exists()]
    if br: d(a, False, f"brak {br}"); continue
    t = [q.stat().st_mtime for q in (x, w, p)]; s = pymupdf.open(p)[0].rect; mm = (round(s.width / 72 * 25.4), round(s.height / 72 * 25.4))
    u = (["DXF starszy niż dane"] if t[0] < dane else []) + (["DWG/PDF starsze niż DXF"] if min(t[1:]) < t[0] else []) + ([f"format {mm}"] if mm != FM[f] else [])
    d(a, not u, "; ".join(u) or f"{f} {mm[0]} × {mm[1]} mm, 1:1")
for n, q, il in (("IFC", K.WYJ["ifc"].glob("*.ifc"), 2), ("STEP stolarki", K.WYJ["stol"].glob("*.step"), 5), ("ESPHome", K.WYJ["auto"].glob("r-aut-*.yaml"), 4), ("sceny HA", K.WYJ["auto"].glob("ha_sceny.yaml"), 1), ("zestawienia XLSX", K.WYJ["csv"].glob("*.xlsx"), 1), ):
    q = list(q); st = [f.name for f in q if f.stat().st_mtime < dane]; d(n, len(q) >= il and not st, f"{len(q)} plików" + (f"; starsze niż dane: {st[:6]}" if st else ""))
def odchylka(a, b):
    """Największa odległość [mm] zmienionego wierzchołka od najbliższego w drugiej scenie (w obie strony) — kolejność punktów w siatce nie ma znaczenia."""
    p, q = np.load(a)["V"], np.load(b)["V"]
    if p.shape != q.shape: return 1e9                                        # inna liczba punktów = inna geometria
    z = np.abs(p - q).max(axis=1) > 1e-3
    if z.sum() > 5000: return 1e9                                            # zmiana na dużą skalę — renderować od nowa
    return float(max((np.sqrt(((Q - v) ** 2).sum(axis=1).min()) for P, Q in ((p, q), (q, p)) for v in P[z]), default=0.0))
odch = []
vz = sorted(K.WYJ["viz"].glob("*.png")); geo = []                                                                                      # rendery: ta sama geometria, z której je liczono (kopie scen *_final.npz z chwili renderowania)
for a in sorted(q for q in K.WYJ["rob"].glob("scena_*.npz") if not q.stem.endswith("_final")):
    b = a.with_name(a.stem + "_final.npz"); odch.append(odchylka(a, b) if b.exists() else 1e9); geo.append(odch[-1] < .5)
from PIL import Image
mn = [f.name for f in vz if max(Image.open(f).size) < 1920 or min(Image.open(f).size) < (900 if f.name[0] == "E" else 1080)]   # E* — panoramiczne elewacje
d("wizualizacje", len(vz) >= 33 and geo and all(geo) and not mn, f"{len(vz)} plików PNG; geometria renderów {'zgodna z aktualną sceną' if all(geo) else 'NIEAKTUALNA'} (odchyłka maks. {max(odch):.2f} mm); poniżej 1920 × 1080: {mn or 'brak'}")
d("scena Blender", len(list(K.WYJ["viz"].glob("*.blend"))) >= 2, "scena z materiałami, światłem i kamerami")
q = K.WYJ["ifc"] / K.IFC["W1"].replace(".ifc", "_Bonsai.blend"); d("projekt Bonsai", q.exists() and q.stat().st_mtime > (K.WYJ["ifc"] / K.IFC["W1"]).stat().st_mtime, "IFC wczytany w Bonsai")
d("biblioteka", (il := len(list((S / "biblioteka" / "obiekty").rglob("meta.json")))) >= 67 and all((f.parent / g).exists() for f in (S / "biblioteka" / "obiekty").rglob("meta.json") for g in ("rzut.dxf", "widok.dxf", "model.glb")), f"{il} obiektów z rzutem, widokiem, GLB i metadanymi")
d("szablony", len(list((S / "szablony").glob("SZ-*.dxf"))) >= 4, "architektura, instalacje, warsztat, schemat")
sk = sorted((P / ".claude" / "skills").glob("*/SKILL.md")); zl = [f.parent.name for f in sk if not (t := f.read_text(encoding="utf-8")).startswith("---") or f"name: {f.parent.name}" not in t or any(h not in t for h in ("## Dane wejściowe", "## Procedura", "## Kryteria odbioru", "## Dokumentacja")) or not list((f.parent / "references").glob("*.md"))]
d("skille", len(sk) == 14 and not zl, f"{len(sk)} skilli; niekompletne: {zl or 'brak'}")
q = K.WYJ["qa"] / "wyniki_testow.csv"
if q.exists():
    with open(q, encoding="utf-8-sig") as h: r = list(csv.DictReader(h, delimiter=";"))
    d("ostatnia pełna przebudowa", all(x["Wynik"] == "OK" for x in r) and q.stat().st_mtime > dane, f"{sum(x['Wynik'] == 'OK' for x in r)}/{len(r)} kroków OK" + ("" if q.stat().st_mtime > dane else "; starsza niż dane"))
else: d("ostatnia pełna przebudowa", False, "brak wyniki_testow.csv")
for ok, co, inf in W: print(f"{'OK' if ok else 'BRAK':<5} {co:<28} {inf}")
sys.exit(0 if all(w[0] for w in W) else 1)
