# -*- coding: utf-8 -*-
"""Test kontroli połączeń ogród ↔ dom (Srodowisko/narzedzia/ogrod/teren_dom.py): celowe błędy wstawiane w pamięci do kopii
01_Baza_Domu/instalacje/teren_ogrod.yaml muszą zostać wykryte, a poprawki — zdjąć wynik NIE. Danych projektu nie zmienia.
Uruchomienie: Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\testy\\test_teren_dom.py   (kod 1, gdy kontrola coś przeoczy)"""
import copy
import sys
from pathlib import Path

S = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(S / "narzedzia" / "ogrod"))
import teren_dom as TD  # noqa: E402

T0, _ = TD.wczytaj()
M = TD.model()                      # model ogrodu liczony raz
bledy = []


def wynik(T, nr):
    return next(r for r in TD.kontrole(T, M) if r["nr"] == nr)


def oczekuj(opis, T, nr, wyn, w_opisie=None):
    r = wynik(T, nr)
    ok = r["wynik"] == wyn and (w_opisie is None or w_opisie in r["opis"])
    print("OK " if ok else "BŁĄD", f"{nr} {opis}: {r['wynik']}" + ("" if ok else f" (oczekiwano {wyn}{' z „' + w_opisie + '”' if w_opisie else ''}) — {r['opis'][:160]}"))
    if not ok:
        bledy.append(opis)


# stan wyjściowy (2026-12-18): baza = model; znane ustalenia KT-04 (RG-Q07) i KT-13 (ściemnianie) zostają NIE, dopóki ich nie rozstrzygnie projektant
oczekuj("stan bazy zgodny z modelem", T0, "KT-01", "OK")
oczekuj("konflikt numeru RG-Q07 PT02 ↔ rev2 wykryty", T0, "KT-04", "NIE", "RG-Q07")
oczekuj("grupy ściemniane bez sprzętu wykryte", T0, "KT-13", "NIE", "PG1")
oczekuj("gniazdo GN-W1 w trzpieniu T-0.3 wykryte", T0, "KT-10", "UWAGA", "GN-W1: przez trzpień T-0.3")

T = copy.deepcopy(T0)
T["elektryka"]["punkty"]["SL4"]["xy"] = [15550, -26750]
oczekuj("przesunięty słupek SL4 (+50 mm) wykryty", T, "KT-01", "NIE", "SL4")

T = copy.deepcopy(T0)
del T["elektryka"]["punkty"]["GRUNT"]
oczekuj("brak punktu modelu w bazie wykryty", T, "KT-01", "NIE", "GRUNT")

T = copy.deepcopy(T0)
T["elektryka"]["oswietlenie_grupy"]["PG1"]["moc_W"] = 80.0
oczekuj("zła moc grupy PG1 wykryta", T, "KT-01", "NIE", "PG1")

T = copy.deepcopy(T0)
T["elektryka"]["punkty"]["SL2"]["obwod"] = ["RG-Q99"]
oczekuj("nieistniejący obwód RG-Q99 wykryty", T, "KT-03", "NIE", "RG-Q99")

T = copy.deepcopy(T0)
T["wod_kan"]["nawadnianie"]["S2"]["q"] = 2.80
oczekuj("sekcja S2 ponad wydajność pompy wykryta", T, "KT-02", "NIE")

T = copy.deepcopy(T0)
T["dolne_zrodlo_pc"]["przejscie_do_domu"]["xy"] = [2300, -9880]
oczekuj("przejście solanki obok kolektora SOL wykryte", T, "KT-07", "NIE")

T = copy.deepcopy(T0)
T["dolne_zrodlo_pc"]["sondy"]["SG3"]["glebokosc_m"] = 80
oczekuj("sonda płytsza niż w katalogu wykryta", T, "KT-06", "NIE")

T = copy.deepcopy(T0)
T["wod_kan"]["punkty"]["KS-ZB"]["xy"] = [12300, -4280]
oczekuj("kanalizacja poza osią pionu KS1 wykryta", T, "KT-09", "NIE")

T = copy.deepcopy(T0)
for g in ("LB", "LW"):
    T["elektryka"]["oswietlenie_grupy"][g]["wyjscie"] = "RG/IO1.DO" + ("12" if g == "LB" else "13")
oczekuj("przekaźnik dla grupy ściemnianej nadal wykryty", T, "KT-13", "NIE", "LB (20 %, RG/IO1.DO12)")

T = copy.deepcopy(T0)
for i, g in enumerate(T["elektryka"]["oswietlenie_grupy"].values(), 1):
    g["wyjscie"] = f"RG-A/DIM{(i + 1) // 2}.O{2 - i % 2}"       # wszystkie grupy na kanałach ściemniaczy
oczekuj("po przydziale ściemniaczy KT-13 zdjęte", T, "KT-13", "OK")

T = copy.deepcopy(T0)
nowe = {f"X{i}": {"nazwa": "test", "moc_W": 1.0, "obwod": "RG-Q42", "zasilanie": "24 V", "elementy": "—", "wyjscie": None} for i in range(6)}
T["elektryka"]["oswietlenie_grupy"].update(nowe)
oczekuj("rezerwa RG/IO1 < 30 % wykryta", T, "KT-12", "NIE", "RG/IO1")

print("WYNIK:", "kontrole wykrywają wszystkie wstawione błędy" if not bledy else f"{len(bledy)} przeoczonych: {bledy}")
sys.exit(1 if bledy else 0)
