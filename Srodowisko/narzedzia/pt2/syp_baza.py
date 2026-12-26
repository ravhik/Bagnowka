"""Wpisuje punkty sypialni 1.07 i garderoby 1.06 z syp_dane.PUNKTY do punkty_parter_baza.json (idempotentnie).

Położenia według przyjętych decyzji D1–D5. Adresy wejść i wyjść: P-211. Użycie: syp_baza.py [--sprawdz]
"""
import json
import sys

import syp_dane as D
from adresy import PUNKTY, ROOT

REW = "1.06 / 1.07 rev. 7 (26.12.2026, P-240)"
RODZAJ = {"kinkiet": "L", "LED": "L", "downlight": "L", "czujnik": "K", "gniazdo": "G", "łącznik": "K", "przepust": "T", "napęd": "K"}
SELV = "— (SELV 24 V z PS24)"
# id: (sterowanie, obwód, kabel) — tylko punkty, których nie było w bazie albo które zmieniły kanał
STER = {
    "SM4": ("RPral/PWM3.CH1-2", "RPral-Q02", "C047"),
    "SM7": ("RPral/PWM3.CH3 (KL8.k2 dwuklik)", "RPral-Q02", "D-SM7"),
    "SM8": ("RPral/PWM3.CH4", "RPral-Q02", "D-SM8"),
    "SM9N": ("IO2.DO07", "RPral-Q03", "C389"),
    "SM9S": ("IO2.DO07", "RPral-Q03", "D-SM9S"),
    "Ga1": ("IO2.DO03 (razem z Ga3a/b, CZ2)", "RPral-Q03", "C041"),
    "Ga2": ("24 V z zasilacza Ga1 (IO2.DO03)", "RPral-Q03", "C042"),
    "SM10": ("stałe (kontaktrony 24 V)", "RPral-Q03", "D-SM10"),
    "PNO-N": ("IO2.DI13", SELV, "C388"),
    "PNO-S": ("IO2.DI17", SELV, "D-PNO-S"),
    "KL6": ("k1→IO2.DI14; k2→IO2.DI15 + IO3.DI05 + PWM3.IN2", SELV, "C049"),
    "KL7": ("k1→IO2.DI16; k2→IO2.DI15 + IO3.DI05 + PWM3.IN2 (k2 równolegle z KL6.k2)", SELV, "C051"),
    "KL8": ("k1→IO2.DI07; k2→PWM3.IN1; k3→IO3.DI07; k4→IO3.DI08", SELV, "C056"),
}


def wpisy(P):
    """Nowa zawartość „punkty” z punktami 1.06 i 1.07 według syp_dane."""
    P = dict(P)
    for i, pom, typ, x, y, h, opis, _ in D.PUNKTY:
        if typ == "usunięty":
            P.pop(i, None)
            continue
        st = P.get(i)
        assert st is None or st[0] == pom or i == "TS06", (i, st and st[0])
        ster, obw, kab = STER.get(i, st[5:8] if st else (None,) * 3)
        P[i] = [pom, st[1] if st else RODZAJ[typ], round(x), round(y), round(h), ster, obw, kab, opis, st[9] if st else "RPral", REW, st[11] if st and i not in STER else "—"]
    return P


def tekst():
    raw = PUNKTY.read_bytes().decode("utf8")
    d = json.loads(raw)
    d["punkty"] = wpisy(d["punkty"])
    op = d["oprawy"]
    op.pop("LN02", None)
    for k in ("SM4", "SM7"):
        op[k][7] = STER[k][0]
    for k in ("Ga1", "Ga2"):
        op[k][7], op[k][9] = STER[k][0], next(p[6] for p in D.PUNKTY if p[0] == k)
    nl = "\r\n" if "\r\n" in raw else "\n"
    return json.dumps(d, ensure_ascii=False, indent=2).replace("\n", nl) + (nl if raw.endswith("\n") else "")


if __name__ == "__main__":
    n = tekst().encode("utf8")
    kopia = ROOT / "Srodowisko/dane/punkty_parter_baza.json"
    if "--sprawdz" in sys.argv:
        print("OK" if n == PUNKTY.read_bytes() == kopia.read_bytes() else "RÓŻNE")
    else:
        PUNKTY.write_bytes(n)
        kopia.write_bytes(n)
        print("zapisano", PUNKTY.name)
