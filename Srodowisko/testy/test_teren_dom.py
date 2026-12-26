# -*- coding: utf-8 -*-
"""Test kontroli połączeń ogród ↔ dom (Srodowisko/narzedzia/ogrod/teren_dom.py): celowe błędy wstawiane w pamięci do kopii
01_Baza_Domu/instalacje/teren_ogrod.yaml muszą zostać wykryte, a poprawki — zdjąć wynik NIE. Danych projektu nie zmienia (obliczenia PT02 i model ogrodu podmieniane tylko w pamięci / w katalogu tymczasowym).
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


# stan wyjściowy (E6 rev. I, 2026-12-18): ustalenia KT-04, KT-10, KT-11, KT-13 poprawione — kontrole mają wynik OK
for nr in ("KT-01", "KT-04", "KT-10", "KT-11", "KT-12", "KT-13"):
    oczekuj("stan bazy rev. I", T0, nr, "OK")
oczekuj("arkusze E6: pismo < 1,8 mm wykryte (otwarte odstępstwo od standardu rysunków)", T0, "KT-16", "UWAGA", "mniejsze")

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
T["elektryka"]["kable_24V"]["K24-F"]["przewod"] = "YKY 4×2,5"
oczekuj("kabel 24 V o złym przekroju wykryty", T, "KT-01", "NIE", "K24-F")

T = copy.deepcopy(T0)
T["elektryka"]["zasilacze_lokalne"]["LZ-PG"]["moc_W"] = 150
oczekuj("za mały zasilacz lokalny LZ-PG wykryty", T, "KT-01", "NIE", "LZ-PG")

T = copy.deepcopy(T0)
T["elektryka"]["oswietlenie_grupy"]["DRO"]["wyjscie"] = "RG/PWM3.CH2"
oczekuj("kanał PWM grupy niezgodny z modelem wykryty", T, "KT-01", "NIE", "grupa DRO")

T = copy.deepcopy(T0)
T["elektryka"]["punkty"]["SL2"]["obwod"] = ["RG-Q99"]
oczekuj("nieistniejący obwód RG-Q99 wykryty", T, "KT-03", "NIE", "RG-Q99")

T = copy.deepcopy(T0)
T["wod_kan"]["nawadnianie"]["S2"]["q"] = 2.80
oczekuj("sekcja S2 ponad wydajność pompy wykryta", T, "KT-02", "NIE")

T = copy.deepcopy(T0)
T["dolne_zrodlo_pc"]["przejscie_do_domu"]["xy"] = [4200, -9900]
oczekuj("przejście solanki obok kolektora SOL wykryte", T, "KT-07", "NIE")

T = copy.deepcopy(T0)
T["dolne_zrodlo_pc"]["sondy"]["SG3"]["glebokosc_m"] = 80
oczekuj("sonda płytsza niż w katalogu wykryta", T, "KT-06", "NIE")

T = copy.deepcopy(T0)
T["wod_kan"]["punkty"]["KS-ZB"]["xy"] = [12300, -4280]
oczekuj("kanalizacja poza osią pionu KS1 wykryta", T, "KT-09", "NIE")

T = copy.deepcopy(T0)
T["elektryka"]["punkty"]["GN-W1"]["xy"] = [8080, -3900]
oczekuj("gniazdo GN-W1 w trzpieniu T-0.3 (położenie rev. H) wykryte", T, "KT-10", "UWAGA", "GN-W1: przez trzpień T-0.3")

T = copy.deepcopy(T0)
del T["elektryka"]["punkty"]["GN-K2"]["przepust_xy"]
oczekuj("gniazdo GN-K2 bez muru za puszką wykryte", T, "KT-10", "UWAGA", "GN-K2: za punktem nie ma muru")

T = copy.deepcopy(T0)
T["elektryka"]["oswietlenie_grupy"]["LB"]["wyjscie"] = "RG/IO1.DO12"
oczekuj("przekaźnik dla grupy ściemnianej wykryty", T, "KT-13", "NIE", "LB (20 %, RG/IO1.DO12")

T = copy.deepcopy(T0)
T["elektryka"]["oswietlenie_grupy"]["TRA"]["wyjscie"] = "R-AUT/DIM1.O2"
oczekuj("ściemniacz 230 V dla grupy 24 V wykryty", T, "KT-13", "NIE", "24 V wymaga kanału PWM")

T = copy.deepcopy(T0)
T["elektryka"]["sterowanie"]["RG/PWM3"]["CH4"] = "X"
oczekuj("kanały PWM bazy ≠ elektryka_sh.yaml wykryte", T, "KT-12", "NIE", "RG/PWM3")

from shapely.geometry import Polygon  # noqa: E402
M_pb = dict(M, bld=Polygon(M["G"].BLD_PB_PTS))
r = next(x for x in TD.kontrole(T0, M_pb) if x["nr"] == "KT-11")
ok = r["wynik"] == "NIE"
print("OK " if ok else "BŁĄD", f"KT-11 obrys ogrodu z PB A01 (rev. H) zamiast PW K wykryty: {r['wynik']}")
if not ok:
    bledy.append("KT-11 obrys PB")

M_rho = dict(M, rho=0.0178)
r = next(x for x in TD.kontrole(T0, M_rho) if x["nr"] == "KT-16")
ok = r["wynik"] == "NIE" and "spadek napięcia" in " ".join(r["ids"])
print("OK " if ok else "BŁĄD", f"KT-16 inna stała ρ niż w obliczeniach domu wykryta: {r['wynik']}")
if not ok:
    bledy.append("KT-16 rho")

import copy as _cp  # noqa: E402
K24 = _cp.deepcopy(M["kable24"])
K24["K24-LB"].update(S=4.0, przewod="YDY 3×4")                             # gruby przewód z RG — reguła D2 łamana
K24["K24-LW"].update(du_rg=3.4)                                            # spadek z RG > 3 % przy zasilaniu centralnym
r = next(x for x in TD.kontrole(T0, dict(M, kable24=K24)) if x["nr"] == "KT-16")
ok = r["wynik"] == "NIE" and any("reguła D2" in i for i in r["ids"]) and "K24-LB" in r["opis"] and "K24-LW" in r["opis"]
print("OK " if ok else "BŁĄD", f"KT-16 reguła D2: gruby kabel z RG i spadek > 3 % bez zasilacza lokalnego wykryte: {r['wynik']}")
if not ok:
    bledy.append("KT-16 D2")

import tempfile  # noqa: E402
stary = TD.F_OBL_PT2.read_text(encoding="utf-8").replace("('RG-Q03', 'Wallbox W8 (1.15, 11 kW 3F)',           400, 3, 11000,  9,  6.0, 'C20 3P',  3.0)",
                                                       "('RG-Q07', 'Wallbox W8 (1.15, 11 kW 3F)',           400, 3, 11000,  9,  4.0, 'B16 3P',  3.0)")
with tempfile.TemporaryDirectory() as td:
    f = Path(td) / "obliczenia_pt2.py"
    f.write_text(stary, encoding="utf-8")
    F0, TD.F_OBL_PT2 = TD.F_OBL_PT2, f
    try:
        oczekuj("numer RG-Q07 (wallbox) w obliczeniach PT02 ≠ rev2 (pergola) wykryty", T0, "KT-04", "NIE", "RG-Q07")
    finally:
        TD.F_OBL_PT2 = F0

print("WYNIK:", "kontrole wykrywają wszystkie wstawione błędy" if not bledy else f"{len(bledy)} przeoczonych: {bledy}")
sys.exit(1 if bledy else 0)
