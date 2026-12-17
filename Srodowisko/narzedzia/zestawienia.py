# -*- coding: utf-8 -*-
"""Zestawienia kuchni 1.11 z danych nadrzędnych → CSV (;) i jeden XLSX: wyposażenie (ze strefami i rodzajem modelu), zabudowy, zawartość, rozkrój, okucia, materiały, podłączenia, obwody, zmiany elektryczne, otwieranie frontów, rejestr."""
import csv, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import arkusze_kuchnia as AK, arkusze_kuchnia2 as A2, kinematyka, sciezki as S, zmiany_el as ZE
from bagnowka.model import Model
POM = ("1.11", "1.13", "1.10")
def ilosci(m):
    """Materiały netto z rozkroju i brył: kuchnia, spiżarnia, schody razem."""
    import math
    q = {}
    for c in m.ciagi.values():
        for f in c.formatki:
            if isinstance(f["szer"], (int, float)): q[f["mat"]] = q.get(f["mat"], 0) + f["dl"] * f["szer"] * f["szt"] / 1e6
    q["F2"] += sum((p["rect"][2] - p["rect"][0]) * (p["rect"][3] - p["rect"][1]) * len(p["z"]) for p in m.zb["polki"].values()) / 1e6
    bl = sum(m.el(k).ob.obrys("z").area for k in m.zb["blaty"]) / 1e6
    ok = sum(max(v["rect"][2] - v["rect"][0], v["rect"][3] - v["rect"][1]) * (v["z"][1] - v["z"][0]) / 1e6 for v in m.zb["okladziny"].values() if v["mat"] == "Ś7")
    led = {l["id"]: sum(math.dist(a, b) for a, b in l["linie"]) / 1000 for l in m.inst["led"] if l["pom"] in ("1.11", "1.13")}
    if "Ku5" in led: led["Ku5"] = 2 * 1.22
    return q, bl, ok, led
def strefy(k, rodz): return " | ".join(f"x {b[0]}…{b[3]}, y {b[1]}…{b[4]}, z {b[2]}…{b[5]}" for b in k.get(rodz, []))
def main(war="W1"):
    S.katalogi(); m = Model(wariant=war); Z = {}; tu = lambda L: [x for x in L if x["pom"] in POM and not x["id"].startswith(("J-", "S-"))]
    Z["wyposazenie"] = [["ID", "Nr", "Typ biblioteki", "Nazwa", "Producent", "Model", "Rodzaj modelu 3D", "Szer. [mm]", "Gł. [mm]", "Wys. [mm]", "x [mm]", "y [mm]", "z [mm]", "Obrót [°]", "Strefa użytkowa (układ obiektu, mm)", "Strefa serwisowa (układ obiektu, mm)", "Źródło wymiarów", "Źródło położenia"]] + [[i["id"], i.get("nr", ""), i["typ"], k["nazwa"], k["producent"], k["model"], AK.rodzaj_modelu(k), *k["wym"], *i["xy"], i.get("z", 0), i["rot"], strefy(k, "uzyt"), strefy(k, "serw"), "; ".join(map(str, k["zrodlo"])), i.get("zrodlo", "")] for i in tu(m.wy) for k in [m.kat[i["typ"]]]]
    ci = {a: c for a, c in m.zb["ciagi"].items() if c["pom"] in POM}
    Z["zabudowy"] = [["Moduł", "Nr", "Ciąg", "Szerokość [mm]", "Front", "Układ frontów", "Opis"]] + [[q["id"], q.get("nr", ""), c["nazwa"], q["szer"], c["front"], q["uklad"], q["opis"]] for c in ci.values() for q in c["moduly"]]
    Z["zawartosc"] = [["Moduł", "Poziom (od dołu)", "Zawartość"]] + [[q["id"], i + 1, z["co"]] for c in ci.values() for q in c["moduly"] for i, z in enumerate(q.get("zawartosc") or [])]
    Z["rozkroj"] = [["Ciąg", "Moduł", "Element", "Długość", "Szerokość", "Grubość", "Szt.", "Materiał", "Obrzeże"]] + [[f[k] for k in ("ciag", "modul", "element", "dl", "szer", "grub", "szt", "mat", "obrzeze")] for a, c in m.ciagi.items() if a in ci for f in c.formatki]
    Z["okucia"] = [["Ciąg", "Moduł", "Okucie", "Szt."]] + [[o["ciag"], o["modul"], o["okucie"], o["szt"]] for a, c in m.ciagi.items() if a in ci for o in c.okucia]
    q, bl, ok, led = ilosci(m)
    Z["materialy"] = [["Kod", "Materiał", "Kolor", "Ilość netto", "Jedn."]] + [[k, m.mat[k]["nazwa"], m.mat[k]["ncs"], round(v, 2), j] for k, v, j in (("F1", q.get("F1", 0), "m²"), ("F2", q.get("F2", 0), "m²"), ("F3", q.get("F3", 0), "m²"), ("COK", q.get("COK", 0), "m²"), ("B1", bl, "m²"), ("Ś7", ok, "m²"), ("P1", sum(m.ar["pomieszczenia"][p]["pow_pb"] for p in ("1.11", "1.13")), "m²"))] + [["LED", f"profil 24 V {a}", "—", round(b, 2), "m"] for a, b in led.items()]
    Z["podlaczenia_kuchnia"] = [["ID", "Branża", "Funkcja", "h [cm]", "Rozdzielnica", "Obwód", "Faza", "Zabezpieczenie", "Przewód", "Kabel", "Długość [m]", "Zasilanie z", "Moduł i adres", "Sposób podłączenia"]] + [[w[k] for k in ("id", "rodz", "funkcja", "h", "rozdz", "obw", "faza", "zab", "przewod", "kabel", "dl", "od", "ster", "podl")] for w in A2.wiersze_podlaczen(m)]
    Z["zmiany_el_punkty"] = [ZE.NAG] + ZE.punkty(m); Z["zmiany_el_obwody"] = [ZE.NAG_OB] + ZE.obwody(m); Z["zmiany_el_moduly"] = [ZE.NAG_MO] + ZE.moduly(m)
    Z["wodkan_wentylacja"] = [["ID", "Medium / rodzaj", "Opis", "x [mm]", "y [mm]", "z [mm]", "Źródło"]] + [[p["id"], p.get("medium", p.get("rodzaj")), p.get("opis", f"{p.get('q', '')} m³/h"), *p["xy"], p["z"], p["zrodlo"]] for g in ("wodkan", "wentylacja") for p in tu(m.inst[g])]
    Z["otwieranie"] = [["Element", "Front / szuflada", "Ruch", "Opis", "Kolizje", "Wolne przejście [cm]", "do"]] + [[w["id"], w["nr"], w["ruch"], w["opis"], ", ".join(f"{a} {b} mm" for a, b in w["kolizje"].items()) or "brak", w["przejscie"] if w["przejscie"] is not None else "—", w["do"]] for w in kinematyka.sprawdz(m)]
    Z["przejscia"] = [["Stan", "Najwęższe miejsce wejścia do kuchni [cm]"]] + [list(x) for x in kinematyka.przejscia(m)]
    Z["rejestr_zmian"] = [["Nr", "Gdzie", "Było", "Jest", "Dlaczego", "Status", "Rejestr"]] + [[z[k] for k in ("id", "gdzie", "bylo", "jest", "dlaczego", "status", "rejestr")] for z in m.pr["rejestr_zmian"]]
    for n, w in Z.items():
        with open(S.WYJ["csv"] / (f"{n}.csv" if war == "W1" else f"{n}_{war}.csv"), "w", newline="", encoding="utf-8-sig") as f: csv.writer(f, delimiter=";").writerows(w)
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb = Workbook(); wb.remove(wb.active)
    for n, w in Z.items():
        s = wb.create_sheet(n[:31]); [s.append(r) for r in w]; s.freeze_panes = "A2"; s.auto_filter.ref = s.dimensions
        for c in s[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="4A4A4A"); c.alignment = Alignment(wrap_text=True, vertical="top")
        for i, k in enumerate(zip(*[list(map(str, r)) for r in w]), 1): s.column_dimensions[get_column_letter(i)].width = min(60, max(8, max(len(x) for x in k) + 2))
    wb.save(S.WYJ["csv"] / f"Zestawienia_{S.REW}_{war}.xlsx"); print({n: len(w) - 1 for n, w in Z.items()})
if __name__ == "__main__":
    for w in ("W1", "W2"): main(w)
