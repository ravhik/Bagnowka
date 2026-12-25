"""Wpisuje pętle parteru z podlogowka_dom do 01_Baza_Domu/instalacje/ogrzewanie_co.yaml (idempotentnie, blok po bloku, komentarze zostają).

1.04 zapisuje gab_instalacje.py, więc CO02.03 i CO02.04 pomijamy. Poddasze ma własne dane w podlogowka_poddasze.yaml.
Użycie: podlogowka_baza.py [--sprawdz]
"""
import re
import sys

import podlogowka_dom as M

PLIK = M.ROOT / "01_Baza_Domu/instalacje/ogrzewanie_co.yaml"
# P-193, P-194: pętle przeniesione z CO02 zachowują czujnik, strefę i chłodzenie; numery w STARE znikają z bazy
STARE = {"CO02.01": ("CO01.06", "LS01.Z5"), "CO02.12": ("CO01.07", "LS01.Z1"), "CO02.13": ("CO01.08", "LS01.Z1")}
NOWE = {"CO02.06": ("nastawa ręczna", "bez siłownika")}


def wartosci():
    S, O = M.petle(), M.obliczenia()
    out = {}
    for k, s in S.items():
        if k in ("CO02.03", "CO02.04"):
            continue
        b = s["pole"].bounds
        out[k] = dict(pom="/".join(s["pom"]), rozstaw=s["d"]["T"], pow_m2=round(O[k]["A"], 2), dl_m=round(O[k]["L"], 1), q_w=round(O[k]["phi"]), strefa=[round(v) for v in b],
                      uwagi=f"Cała posadzka, także pod meblami (P-01). Przebieg i dojście: CO-{s['pom'][0]}, dane podlogowka_parter.yaml")
    return out


def tekst():
    t = PLIK.read_bytes().decode("utf8")
    nl = "\r\n" if "\r\n" in t else "\n"
    t = t.replace("\r\n", "\n")
    bl = re.split(r"(?m)^(?=  CO0\d\.\d\d:\n)", t)
    glowa, bl = bl[0], {re.match(r"  (CO0\d\.\d\d)", b).group(1): b for b in bl[1:]}
    for a, (b, ls) in STARE.items():
        if a in bl:
            bl[b] = re.sub(r"(?m)^    listwa: .*$", f"    listwa: {ls}", bl.pop(a).replace(a, b).replace("rozdz: CO02", "rozdz: CO01"))
    for k, w in wartosci().items():
        if k not in bl:
            ts, ls = NOWE[k]
            bl[k] = (f"  {k}:\n    rozdz: {k[:4]}\n    pom: x\n    typ: podlogowe\n    rozstaw: 0\n    pow_m2: 0\n    dl_m: 0\n    q_w: 0\n    chlodz: false\n    ts: {ts}\n    listwa: {ls}\n"
                     "    strefa_rect:\n    - 0\n    - 0\n    - 0\n    - 0\n    uwagi: x\n")
        b = bl[k]
        if k in NOWE:
            b = re.sub(r"(?m)^    ts: .*$", f"    ts: {NOWE[k][0]}", re.sub(r"(?m)^    listwa: .*$", f"    listwa: {NOWE[k][1]}", b))
        for p in ("rozstaw", "pow_m2", "dl_m", "q_w"):
            b = re.sub(rf"(?m)^    {p}: .*$", f"    {p}: {w[p]}", b)
        b = re.sub(r"(?m)^    pom: .*$", "    pom: " + (w["pom"] if "/" in w["pom"] else f"'{w['pom']}'"), b)
        b = re.sub(r"strefa_rect:\n(    - -?\d+\n){4}", "strefa_rect:\n" + "".join(f"    - {v}\n" for v in w["strefa"]), b)
        bl[k] = re.sub(r"(?m)^    uwagi: .*(\n      .*)*$", f"    uwagi: '{w['uwagi']}'", b)
    return (glowa + "".join(bl[k] for k in sorted(bl))).replace("\n", nl)


if __name__ == "__main__":
    n = tekst().encode("utf8")
    if "--sprawdz" in sys.argv:
        print("OK" if n == PLIK.read_bytes() else "RÓŻNE")
    else:
        PLIK.write_bytes(n)
        print("zapisano", PLIK)
