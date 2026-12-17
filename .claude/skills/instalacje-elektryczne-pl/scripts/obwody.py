# -*- coding: utf-8 -*-
"""Dobór obwodów strefy: Ib ≤ In ≤ Iz, spadek napięcia, pętla zwarcia, RCD 30 mA, liczba punktów, zgodność obwód–przewód. Kod 1 przy błędzie.
Założenia: ułożenie B2 (PN-HD 60364-5-52, 30 °C, PVC), ρ = 0,0225 Ω·mm²/m, cos φ 0,95 (grzejne: 1,0), impedancja sieci do R-AUT 0,5 Ω — do potwierdzenia pomiarem; nie zastępuje obliczeń projektanta z uprawnieniami."""
import re
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[4] / "Srodowisko"; sys.path.insert(0, str(S / "narzedzia"))
from bagnowka.model import Model
IZ = {1: {1.5: 16.5, 2.5: 23, 4: 30, 6: 38}, 3: {1.5: 15, 2.5: 20, 4: 27, 6: 34}}; KRZ = {"B": 5, "C": 10}
m = Model(); I = m.inst; bl = 0
print(f"{'obwód':<8}{'zab.':<10}{'przewód':<14}{'Ib':>6}{'In':>5}{'Iz':>6}{'L max':>7}{'ΔU %':>7}{'Zs Ω':>7}{'Zs dop.':>8}  wynik")
for c in I["obwody"]:
    pk = [p for p in I["punkty"] + I["napedy"] if p["obwod"] == c["id"]]; f3 = "3P" in c["prot"]
    k, In = re.search(r"([BC])(\d+)", c["prot"]).groups(); In = int(In); q = re.search(r"×(\d+(?:,\d+)?)", c["cable"])
    if not q: print(f"{c['id']:<8}{c['prot']:<10}{c['cable'][:13]:<14}  połączenia wewnętrzne rozdzielnicy — sprawdza prefabrykator"); continue
    cf = 1.0 if re.search("Piekarnik|Płyta", c["load"]) else .95; S_ = float(q[1].replace(",", ".")); n = 3 if f3 else 1; Ib = c["p_kw"] * 1000 / ((3 ** .5 * 400 if f3 else 230) * cf)
    L = max([float(p.get("dl_m") or 0) for p in pk if str(p.get("dl_m", "")).replace(".", "").isdigit()] or [0])
    suma = sum(float(p["dl_m"]) for p in pk if str(p.get("dl_m", "")).isdigit()) if "GN" in "".join(p["id"] for p in pk) else L       # gniazda przelotowo: sumuje odcinki
    L = max(L, min(suma, 60)); dU = (1 if f3 else 2) * .0225 * L * (c["p_kw"] * 1000) / (S_ * (400 ** 2 if f3 else 230 ** 2)) * 100
    Zs = .5 + 2 * .0225 * L / S_; Zd = 230 / (KRZ[k] * In); osw = c["id"] in ("RA-Q01", "RA-Q02"); lim = 2 if osw else 4
    u = []
    if not Ib <= In <= IZ[n][S_]: u.append("Ib ≤ In ≤ Iz niespełnione")
    if dU > lim: u.append(f"ΔU > {lim} %")
    if Zs > Zd * .8: u.append("pętla zwarcia za duża")
    if not re.search(r"30 mA|RA\d|RA-N\d", c["rcd"]): u.append("brak RCD 30 mA")
    if sum(p["id"].startswith("GN") for p in pk) > 10: u.append("> 10 gniazd w obwodzie")
    for p in pk:
        if "UTP" in str(p.get("przewod")) and "YDY" not in str(p["przewod"]): print(f"   uwaga {p['id']}: przypisany obwód {c['id']}, a przewód {p['przewod']} — brak przewodu 230 V w danych")
    bl += bool(u); print(f"{c['id']:<8}{c['prot']:<10}{c['cable']:<14}{Ib:6.1f}{In:5}{IZ[n][S_]:6.1f}{L:7.0f}{dU:7.2f}{Zs:7.2f}{Zd:8.2f}  {'OK' if not u else 'BŁĄD: ' + '; '.join(u)}")
b = {}; [b.setdefault(c["phase"], []).append(c["p_kw"]) for c in I["obwody"]]
print("moc zainstalowana wg faz:", {k: round(sum(v), 2) for k, v in b.items()}); sys.exit(1 if bl else 0)
