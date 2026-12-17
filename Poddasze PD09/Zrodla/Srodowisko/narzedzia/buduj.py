# -*- coding: utf-8 -*-
"""Pełna przebudowa dokumentacji pilotażu (P2: kuchnia 1.11, spiżarnia 1.13, zabudowa schodów; warianty W1 i W2 + BIM budynku) z danych nadrzędnych + wszystkie kontrole. buduj.py [--szybko] [tylko krok…]
Wynik: <pilotaż>/Kontrola/wyniki_testow.csv (katalog pilotażu: bagnowka/sciezki.py). Kod 1, gdy którykolwiek krok się nie powiódł.
Poza tym skryptem pozostają: konwersja DXF→DWG/PDF (CADCraft przez MCP, potem pdf_obraz.py) i rendery (renderuj_p2.py podglad | final — czas GPU)."""
import csv, os, subprocess, sys, time
from pathlib import Path
N = Path(__file__).resolve().parent; sys.path.insert(0, str(N))
if __name__ == "__main__" and sys.argv[1:] == ["--pd09"]:
    import os
    os.chdir(N.parents[1])
    sys.path.insert(0, str(N / "pd9"))
    from pakiet import wydaj
    wydaj()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd07"]:
    import os
    os.chdir(N.parents[1])
    sys.path.insert(0, str(N / "pd7"))
    from pakiet import wydaj
    wydaj()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd06"]:
    import os
    os.chdir(N.parents[1])
    sys.path.insert(0, str(N / "pd6"))
    from pakiet import wydaj
    wydaj()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd05"]:
    # Złożenie PD05 po druku CADCraft i renderach. Kroki P2 zachowują własny zakres.
    sys.path.insert(0, str(N / "pd5"))
    from wydanie_pd import sheets, check, album, quality, pakiet
    sheets()
    check()
    album()
    quality()
    pakiet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd04"]:
    # Złożenie PD04 po druku CADCraft i renderach. Kroki P2 zachowują własny zakres.
    sys.path.insert(0, str(N / "pd4"))
    from wydanie_pd import sheets, check, album, quality, pakiet
    sheets()
    check()
    album()
    quality()
    pakiet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd03"]:
    # Złożenie PD03 po druku CADCraft i renderach. Kroki P2 zachowują własny zakres.
    sys.path.insert(0, str(N / "pd3"))
    from wydanie_pd import sheets, check, album, quality, pakiet
    sheets()
    check()
    album()
    quality()
    pakiet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd02"]:
    # Złożenie PD02 po druku CADCraft i renderach. Kroki P2 zachowują własny zakres.
    sys.path.insert(0, str(N / "pd2"))
    from wydanie_pd import sheets, register, more, check, album, quality, pakiet
    sheets()
    register()
    more()
    check()
    album()
    quality()
    pakiet()
    sys.exit(0)
if __name__ == "__main__" and sys.argv[1:] == ["--pd01"]:
    # Złożenie PD01 po druku CADCraft i renderach. Kroki P2 zachowują własny zakres.
    sys.path.insert(0, str(N / "pd"))
    from wydanie_pd import sheets, register, more, check, album, quality, pakiet
    sheets()
    register()
    more()
    check()
    album()
    quality()
    pakiet()
    sys.exit(0)
from bagnowka import sciezki as S
BL = os.environ.get("BLENDER_PATH", str(Path.home() / "AppData/Local/Programs/Blender 5.2 LTS/blender-5.2.5-windows-x64/blender.exe"))
PY = [sys.executable, "-X", "utf8"]; T = S.TESTY; R = S.WYJ["rob"]
KROKI = [  # (nazwa, polecenie, opis, szybko?)
    ("kształty", PY + [str(T / "test_ksztalt.py")], "bryły zamknięte, dodatnia objętość", 1),
    ("biblioteka", PY + [str(T / "test_biblioteka.py")], "gabaryt bryły = metadane, strefy, źródła", 1),
    ("model", PY + [str(T / "test_model.py")], "siatki zamknięte, zgodność rozkroju z modelem", 1),
    ("pliki biblioteki", PY + [str(N / "biblioteka.py")], "rzut.dxf, widok.dxf, model.glb, meta.json", 0),
    ("szablony", PY + [str(N / "szablony.py")], "szablony DXF, audyt ezdxf", 0),
    ("koordynacja", PY + [str(N / "kontroluj.py")], "kolizje, strefy, ergonomia, osprzęt, oświetlenie", 1),
    ("zestawienia", PY + [str(N / "zestawienia.py")], "CSV i XLSX", 1),
    ("rysunki", PY + [str(N / "rysuj.py")], "arkusze DXF", 0),
    ("kontrola rysunków", PY + [str(N / "kontrola_rysunkow.py")], "napisy, warstwy, skale, wymiary", 0),
    ("otwieranie frontów", PY + [str(N / "kinematyka_kuchni.py")], "fronty, drzwi, szuflady i moduły W1 i W2: kolizje, przejścia, przyciski", 1),
    ("IFC budynku", PY + [str(N / "buduj_ifc_budynek.py")], "IFC4 całego domu w W1 i W2, EXPRESS, IDS", 0),
    ("BIM ↔ dokumentacja", PY + [str(N / "kontrola_bim.py")], "nałożenie na CAD, powierzchnie, rzędne, otwory, konstrukcja", 0),
    ("sceny renderów", PY + [str(N / "scena_kuchni.py")], "bryły dla Blendera: warianty i stany otwarcia", 0),
    ("Bonsai", [BL, "-b", "-P", str(N / "blender" / "bonsai_budynek.py"), "--", str(S.WYJ["ifc"] / S.IFC["W1"]), str(R / "bonsai.json"), str(R / "bim"), str(S.WYJ["ifc"] / S.IFC["W1"].replace(".ifc", "_Bonsai.blend"))], "niezależne wczytanie IFC, projekt .blend", 0),
    ("stolarka FreeCAD", PY + [str(N / "stolarka_freecad.py")], "FCStd, STEP, przenikanie płyt", 0),
    ("automatyka", PY + [str(N / "automatyka.py")], "adresy, sceny, esphome config", 0),
    ("test kontroli", PY + [str(T / "test_kontroli.py")], "celowe błędy muszą zostać wykryte", 0),
    ("obwody", PY + [str(S.PROJEKT / ".claude/skills/instalacje-elektryczne-pl/scripts/obwody.py")], "Ib ≤ In ≤ Iz, ΔU, pętla, RCD", 1),
    ("warunki techniczne", PY + [str(S.PROJEKT / ".claude/skills/architektura-mieszkaniowa/scripts/sprawdz_wt.py")], "WT 2026 i WT 2002", 1),
    ("układ kuchni", PY + [str(S.PROJEKT / ".claude/skills/uklady-funkcjonalne/scripts/uklad_kuchni.py")], "trójkąt roboczy, odległości", 1),
    ("okablowanie", PY + [str(S.PROJEKT / ".claude/skills/teletechnika/scripts/okablowanie.py")], "długości, PoE", 1),
    ("spójność", PY + [str(N / "spojnosc.py")], "dane ↔ IFC ↔ Bonsai ↔ DXF ↔ scena ↔ CSV", 0)]
if __name__ == "__main__":
    S.katalogi(); szybko = "--szybko" in sys.argv; wyb = [a for a in sys.argv[1:] if not a.startswith("-")]; wy = []
    for n, p, op, s in KROKI:
        if (wyb and n not in wyb) or (szybko and not s): continue
        t = time.time(); r = subprocess.run(p, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=S.SROD)
        l = [x for x in (r.stdout + r.stderr).splitlines() if x.strip()]
        if n == "Bonsai": l = [x for x in l if x.startswith("BONSAI")] or l
        ok = r.returncode == 0 and not (n == "Bonsai" and not l[0].startswith("BONSAI"))
        wy.append([n, op, "OK" if ok else "BŁĄD", l[-1][:200] if l else "", f"{time.time() - t:.0f} s"]); print(f"{wy[-1][2]:<5} {n:<18} {wy[-1][4]:>6}  {wy[-1][3]}", flush=True)
        if not ok: print("\n".join("      " + x for x in l[-25:]))
    f = S.WYJ["qa"] / "wyniki_testow.csv"; st = {}                           # wybrane kroki podmieniają swoje wiersze; kompletna tabela powstaje po pełnym przebiegu
    if (wyb or szybko) and f.exists():
        with open(f, encoding="utf-8-sig", newline="") as h: st = {w[0]: w for w in list(csv.reader(h, delimiter=";"))[1:]}
    st.update({w[0]: w for w in wy})
    with open(f, "w", newline="", encoding="utf-8-sig") as h: csv.writer(h, delimiter=";").writerows([["Krok", "Co sprawdza", "Wynik", "Ostatni komunikat", "Czas"]] + [st[k[0]] for k in KROKI if k[0] in st])
    sys.exit(1 if any(w[2] != "OK" for w in wy) else 0)
