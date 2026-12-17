# -*- coding: utf-8 -*-
"""Migracja instalacji strefy dziennej do nadrzędnych danych (dane/instalacje.yaml): rev2 (spec_rev2.json) + zmiany E4 (e4c.py) + E5 (e5.py, e5c.py) + PW IS.
Uruchamiana JEDNORAZOWO przy przenoszeniu strefy; później dane edytuje się bezpośrednio w YAML. Ponowne uruchomienie wymaga --nadpisz.
Zapisuje też skróty SHA-256 plików źródłowych (dane/zrodla.lock.json) — kontrola ostrzega, gdy dokument wejściowy się zmieni."""
import hashlib
import csv
import json
import math
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from bagnowka import sciezki as S

GEN = S.PROJEKT / "Projekt wnetrz" / "_generator"
POM = ("1.09", "1.10", "1.11", "1.13")
# typ obiektu biblioteki wg identyfikatora punktu
TYP = {"GN14": "EL-GN4", "GN15": "EL-GN2", "GN16": "EL-GN2", "GN59": "EL-GN2", "GN17": "EL-GN1", "GN18": "EL-GN1", "GN19": "EL-GN1", "GN20": "EL-GN1", "GN21": "EL-GN1",
       "GN22": "EL-GN1", "GN23": "EL-GN2", "GN24": "EL-GN2", "GN25": "EL-GN2", "GN27": "EL-GN1", "GN28": "EL-GN2", "GN29": "EL-GN2", "GN80": "EL-GN2",
       "PN3": "EL-PANEL-10", "PN4": "EL-PANEL-10", "HA1": "EL-PANEL-10", "W4": "EL-PUSZKA-3F", "LAN03": "EL-LAN2", "AP01": "TT-AP", "ZB01": "TT-ZIGBEE",
       "AU01": "TT-GLOSNIK-200", "AU02": "TT-GLOSNIK-200", "MW5": "TT-OBECNOSC", "CZ4": "TT-OBECNOSC", "DET03": "TT-CZUJKA-SUF", "DET04": "TT-CZUJKA-SUF", "DET06": "TT-CZUJKA-SUF",
       "ZA04": "EL-ZALANIE", "ZA05": "EL-ZALANIE", "PIR03": "EL-PIR", "PIR04": "EL-PIR", "KT08": "EL-KONTAKTRON", "KT09": "EL-KONTAKTRON", "KT10": "EL-KONTAKTRON", "KT11": "EL-KONTAKTRON"}
KLAW = {"KL10": 2, "KL11": 4, "KL24": 6, "KL25": 3}
SUFIT = {"TT-AP", "TT-ZIGBEE", "TT-GLOSNIK-200", "TT-OBECNOSC", "TT-CZUJKA-SUF"}
POMIN = {"GN48", "W19", "AP04", "CAM05", "AU04", "AU05", "S1a", "S1b", "S2", "S3", "S4", "J1", "J2", "J3", "Ku1a", "Ku1b", "Ku1c", "Ku2", "Ku3", "Sp1", "Sp2a", "Sp2b", "HD02", "TP04", "TP05", "N5", "N6", "N7", "N8"}
BR = {"E-GNIAZDA": "gniazda", "E-OSW-STEROWANIE": "sterowanie", "E-SILA": "sila", "E-LAN": "lan", "E-SATEL": "sswin", "E-HVAC": "hvac"}


def sciany_licowe():
    """Odcinki lic wykończonych pomieszczeń (z obrysów) — do przyciągania punktów ściennych: (p0, p1, normalna do wnętrza)."""
    a = yaml.safe_load((S.DANE / "architektura.yaml").read_text(encoding="utf-8"))
    out = []
    for k, v in a["pomieszczenia"].items():
        P = v["poly"]
        for p, q in zip(P, P[1:] + P[:1]):
            dx, dy = q[0] - p[0], q[1] - p[1]
            L = math.hypot(dx, dy)
            out.append((k, p, q, (-dy / L, dx / L)))                     # obrysy przeciwnie do zegara → normalna w lewo = do wnętrza
    return out


def na_sciane(pom, xy, odc):
    best = None
    for k, p, q, n in odc:
        if k != pom:
            continue
        L = math.dist(p, q)
        u = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        s = (xy[0] - p[0]) * u[0] + (xy[1] - p[1]) * u[1]
        d = abs((xy[0] - p[0]) * n[0] + (xy[1] - p[1]) * n[1])
        if -30 <= s <= L + 30 and (best is None or d < best[0]):
            best = (d, (p[0] + u[0] * s, p[1] + u[1] * s), n)
    d, pt, n = best
    rot = round(math.degrees(math.atan2(n[0], -n[1]))) % 360             # front (−y lokalne) w kierunku normalnej
    return [round(pt[0]), round(pt[1])], rot, round(d)


def main():
    cel = S.DANE / "instalacje.yaml"
    if cel.exists() and "--nadpisz" not in sys.argv:
        print("dane/instalacje.yaml już istnieje — edytuj je bezpośrednio (albo --nadpisz)")
        return 1
    sys.path.insert(0, str(GEN))
    import e4c
    import e4r
    import e5
    import e5c  # noqa: F401  (uzupełnia e5.E5_PTS)
    spec = json.loads((S.PROJEKT / "Projekt wykonawczy rev2" / "_generator" / "spec_rev2.json").read_text(encoding="utf-8"))
    odc = sciany_licowe()
    KAB = {}
    with open(S.PROJEKT / "Projekt wykonawczy rev2" / "Zestawienia" / "Kable.csv", encoding="utf-8-sig") as f:
        for k in csv.DictReader(f, delimiter=";"):
            KAB.setdefault(k["Do"], []).append(k)
    dev = {d[0]: d for d in e4c.DEV}
    punkty, rap = [], []
    src = {p["id"]: p for p in spec["points"]}
    ids = [p["id"] for p in spec["points"] if p["room"] in POM and p["id"] not in POMIN] + ["GN80"]
    for pid in ids:
        p = src.get(pid)
        e5p = e5.E5_PTS.get(pid)
        xy = list(e5p[0]) if e5p else list(dev[pid][3]) if pid in dev else list(e4r.MOVES[pid][0]) if pid in e4r.MOVES else list(p["xy"])
        h = e5p[1] if e5p else (int(p["h"]) * 10 if str(p["h"]).isdigit() else None)
        typ = TYP.get(pid) or ("EL-KL" if pid.startswith("KL") else "EL-CZUJNIK" if pid.startswith(("TS", "TH", "TK")) else None)
        if typ is None:
            rap.append(f"{pid}: brak typu — pominięty")
            continue
        pom = p["room"] if p else "1.11"
        if pid == "TK01":
            pom = "1.09"
        r = dict(id=pid, typ=typ, pom=pom, br=BR.get(p["layer"], "gniazda") if p else "gniazda")
        if typ in SUFIT:
            r.update(xy=[round(v) for v in xy], z=2800, rot=0, mont="sufit")
        elif typ == "EL-ZALANIE":
            r.update(xy=[round(v) for v in xy], z=0, rot=0, mont="posadzka")
        elif pid == "TK01":
            r.update(xy=[13260, -12299], z=2300, rot=0, mont="czopuch")
        else:
            pt, rot, d = na_sciane(pom, xy, odc)
            if pid == "GN25":                                              # panel tylny półwyspu pod nawisem (front wsch.)
                pt, rot, d = [5177, -12700], 90, 0
            if pid == "KL11":                                              # rev2: x 8,79 = światło O6 i zasłona → filarek za końcem karnisza
                pt, rot, d = [9150, -13185], 180, 0
            if pid == "TH03":                                              # E5: za rośliną i zasłoną → ściana zach. przy końcu sofy
                pt, rot, d = [9275, -13400], 90, 0
            if pid == "GN20":                                              # E5: w osi zlewu = nad podejściem K i między zaworami → bok szafki, 31 cm od wody
                pt, rot, d = [2635, -11280], 90, 0
            if pid == "TS08":                                              # E5: 43 cm od obudowy kominka → za panelem PN3, 92 cm od obudowy
                pt, rot, d = [13445, -13590], 270, 0
            if pid.startswith("KT"):
                pt, rot, d = [round(v) for v in xy], 0, 0
                h = 2280 if pid != "KT10" else 2240
            if d > 120:
                rap.append(f"{pid}: {d} mm od lica ściany {pom} — przyciągnięty do {pt}")
            r.update(xy=pt, z=int(h), rot=rot, mont="sciana")
        if pid in KLAW:
            r["par"] = {"klaw": KLAW[pid]}
        OP = {"TS08": "Czujnik temperatury strefy salonu (sterujący LS01.Z1), za panelem PN3", "TH03": "Czujnik CO₂/RH/T (Modbus RTU) na ścianie zach., nad końcem sofy", "GN20": "Pod zlewem, bok szafki: filtr Aquaphor, czujnik zalania ZA05 — osprzęt IP44",
              "KL11": "Stacja 4-klaw. na filarku przy tarasie: k1 J1, k2 J3, k3 N7+N8 otwórz, k4 N7+N8 zamknij", "PIR03": "Czujka PIR/dualna na ścianie zach. salonu (pole do sprawdzenia)", "PIR04": "Czujka PIR/dualna na ścianie WC (pole do sprawdzenia)"}
        r["opis"] = OP.get(pid) or re.sub(r"\s*\(w rev2[^)]*\)|\s*\[rev2\]", "", (e5p[2] if e5p else p["desc"])).rstrip(". ")
        if p:
            r.update(rozdz=p["board"], obwod=p["circuit"], kabel=p["cable"], przewod=p["type"], od=p["from"], dl_m=p["len"], ster=p["ctrl"])
        else:
            r.update(rozdz="R-AUT", obwod="RA-Q24", kabel="nowy", przewod="YDYp 3×2,5", od="GN24", dl_m="3", ster="—")
        r["opis"] = r["opis"][0].upper() + r["opis"][1:]
        kb = KAB.get(pid, [])                                                  # wszystkie przewody punktu (panele: PoE + rezerwa 230 V)
        if len(kb) > 1:
            r.update(kabel=" + ".join(k["Kabel"] for k in kb), przewod=(f"{len(kb)} × {kb[0]['Typ']}" if len({k["Typ"] for k in kb}) == 1 else " + ".join(k["Typ"] for k in kb)),
                     od=" + ".join(dict.fromkeys(k["Od"] for k in kb)), dl_m=max((k["L [m]"] for k in kb), key=float))
        r["zrodlo"] = "pilotaż" if pid in ("TH03", "GN20", "TS08") else "E5" if e5p else "E4B" if (pid in dev or pid in e4r.MOVES) else "pilotaż" if pid in ("KL11", "PIR03", "PIR04", "TH03") else "rev2"
        punkty.append(r)
    # oprawy
    oprawy, led = [], []
    KT = {36: "OSW-DL-36", 60: "OSW-DL-60", 24: "OSW-DL-24"}
    kab = {"Ku1": "RA-Q02", "Ku2": "RA-Q02", "Ku4": "RA-Q01", "J1": "RA-Q01", "J4": "RA-Q01", "S1": "RA-Q01", "S2": "RA-Q01", "Sp1": "RA-Q02", "J2": "RA-Q01", "S3": "RA-Q01", "S4": "RA-Q01"}      # grupa C: zasilacze LZ-S / LZ-J z RA-Q01 (rev2)
    for l in e4c.LUM:
        ob = next((v for k, v in kab.items() if l["id"].startswith(k)), "RA-Q03")
        if l["kind"] in ("DL", "SP"):
            o = dict(id=l["id"], typ=KT[l["beam"]] if l["kind"] == "DL" else "OSW-SPOT-20", pom=l["room"], xy=list(l["xy"]), z=2800, rot=0, lm=l["lm"], rozsyl=l["beam"])
            if l["kind"] == "SP":
                o["cel"] = list(l["aim"])
        elif l["kind"] == "PEN":
            (x1, y1), (x2, y2) = l["xy"]
            o = dict(id=l["id"], typ="OSW-LIN-160" if l["id"] == "Ku2" else "OSW-LIN-150", pom=l["room"], xy=[round((x1 + x2) / 2), round((y1 + y2) / 2)], z=l["z"], rot=90 if x1 == x2 else 0,
                     lm=l["lm"], gora=l.get("up", 0), zwis=2800 - l["z"])
        else:
            led.append(dict(id=l["id"], pom=l["room"], rodzaj="stopnie" if l["kind"] == "STEP" else "profil", linie=[[list(a), list(b)] for a, b in (l["xy"] if l["kind"] == "LED" else [l["xy"]])],
                            lm_m=l["lmm"], cct=l["cct"], cri=l["cri"], ster=l["ctrl"], opis=l["why"], obwod=ob))
            continue
        o.update(cct=l["cct"], cri=l["cri"], ster=l["ctrl"], obwod=ob, opis=l["why"], zrodlo="E4B")
        oprawy.append(o)
    sp = next(x for x in e4r.LUM if x["id"] == "Sp1")
    oprawy.append(dict(id="Sp1", typ="OSW-NAT-56", pom="1.13", xy=list(sp["xy"]), z=2800, rot=90, lm=sp["lm"], rozsyl=120, cct="4000 K", cri="≥ 80", ster="IO1.DO04 (Sp1)", obwod="RA-Q02", opis="oś przejścia spiżarni", zrodlo="E4B"))
    for i, seg, ds in (("Sp2a", [[6040, -8800], [6040, -7340]], "LED pod najniższą półką wsch."), ("Sp2b", [[4200, -7290], [4620, -7290]], "LED pod najniższą półką płn.")):
        led.append(dict(id=i, pom="1.13", rodzaj="profil", linie=[seg], lm_m=600, cct="4000 K", cri="≥ 80", ster="IO1.DO06", opis=ds, obwod="RA-Q02", z=1385))
    zz = {"Ku3": 60, "J3": 2660, "S3": 2660, "S4": None, "Ku5": None, "J2": None}
    for l in led:
        if l["id"] in zz and zz[l["id"]]:
            l["z"] = zz[l["id"]]
    # wentylacja i wod-kan
    went = [dict(id="W-1.11", typ="TE-NAWIEW", pom="1.11", xy=list(dev["W-1.11"][3]), z=2800, rodzaj="wywiew", q=110, zrodlo="PW IS"),
            dict(id="N-1.10", typ="TE-NAWIEW", pom="1.10", xy=list(dev["N-1.10"][3]), z=2800, rodzaj="nawiew", q=90, zrodlo="E4B (WS)"),
            dict(id="N-1.09", typ="TE-NAWIEW", pom="1.09", xy=list(dev["N-1.09"][3]), z=2800, rodzaj="nawiew", q=90, zrodlo="E4B (WS)"),
            dict(id="W-1.13", typ="TE-NAWIEW", pom="1.13", xy=list(e4r.MOVES.get("W-1.13", ((4500, -7600),))[0]), z=2800, rodzaj="wywiew", q=20, zrodlo="PW IS / E4B")]
    wod = [dict(id=i, typ="ARM-PODEJSCIE-K50" if s == "K" else "ARM-ZAWOR-KATOWY", pom="1.11", xy=[2635, round(xy[1])], z=h, rot=90, medium=s, opis=d, zrodlo="E5") for i, xy, h, s, d in e5.WODKAN]
    # obwody strefy
    uz = sorted({p["obwod"] for p in punkty + oprawy + led if str(p["obwod"]).startswith("RA-Q")}, key=lambda q: int(q[4:]))
    obw = [{k: c[k] for k in ("id", "board", "bus", "phase", "load", "prot", "rcd", "cable", "p_kw")} for c in spec["circuits"] if c["id"] in uz or c["id"] in ("RA-Q06",)]
    sceny = {n: {k: v for k, v in lv.items()} for n, lv in e4c.SCENES.items()}
    naped = [dict(id=p["id"], pom=p["room"], opis=p["desc"], xy=[round(v) for v in p["xy"]], ster=p["ctrl"], obwod=p["circuit"], kabel=p["cable"], przewod=p["type"], uwagi=p["note"])
             for p in spec["points"] if p["id"] in ("N5", "N6", "N7", "N8")]
    io = [dict(m) for m in spec["io"]["R-AUT"]]
    # pilotaż P-19…P-22: kanały muszą umożliwić wykonanie scen E4B
    STER = {"Ku2": "DIM2.O2 (Ku2)", "Ku4": "DIM3.O1 (Ku4+J4)", "J4": "DIM3.O1 (Ku4+J4)", "Ku5": "PWM1.CH6 (A)", "S4": "PWM2.CH3-4 (C)"}
    for o in oprawy + led:
        k = next((v for q, v in STER.items() if o["id"].startswith(q)), None)
        if k:
            o["ster"], o["zrodlo"] = k, "pilotaż"
        if o["id"] == "Ku2":
            o["obwod"] = "RA-Q01"
    LOAD = {"RA-Q01": "Oświetlenie 1.09/1.10: S1, S2, J1, Ku2, Ku4 + J4, LZ-S (S3, S4), LZ-J (J2), PN3/HA1 (rezerwa)", "RA-Q02": "Oświetlenie 1.11–1.14: Ku1, Śl1, Sp1, Sp2, PG1, PN4 (rezerwa)",
            "RA-Q03": "LZ2 — zasilacze LED grupy A (J3, Ku3, Ku5) w przedziale R-AUT", "RA-Q24": "Blat kuchni GN24 + GN25 + GN80"}
    for c in obw:
        c["load"] = LOAD.get(c["id"], c["load"])
        c["rcd"] = c["rcd"].replace("40 A A 30 mA", "40 A typ A 30 mA").replace("25 A A 30 mA", "25 A typ A 30 mA").replace("30 mA A", "30 mA typ A")
    sceny["Kolacja"].update(S1a=.35, S1b=.35)
    for x in io:
        x["assign"] = (x["assign"].replace("DO02 Ku2;", "DO02 DIM2.SW2 (Ku2);").replace("DO11 LZ-J 230 V;", "DO11 LZ-J 230 V; DO12 DIM3.SW1 (Ku4+J4);").replace("CH4-5 Ku3;", "CH4-5 Ku3; CH6 Ku5;").replace("CH3 S4", "CH3-4 S4").replace("O1 J1", "O1 J1; O2 Ku2"))
    io.insert(6, dict(module="R-AUT/DIM3", assign="O1 Ku4+J4", used="O 1", cap="O 2", free="O 1", rev2=False))
    for x in io:                                                              # bilans po zmianach
        k = x["module"].split("/")[1]
        n = lambda t: sum(int(b or a) - int(a) + 1 for a, b in re.findall(t + r"(\d+)(?:-(\d+))?", x["assign"]))
        if k.startswith("IO"):
            x.update(used=f"DI {n('DI')} / DO {n('DO')}", cap="DI 32 / DO 32", free=f"DI {32 - n('DI')} / DO {32 - n('DO')}")
        elif k.startswith("PWM"):
            x.update(used=f"CH {n('CH')} / IN {n('IN')}", free=f"CH {8 - n('CH')} / IN {8 - n('IN')}")
        elif k == "DIM2":
            x.update(used="O 2", free="O 0")
    dane = dict(punkty=punkty, oprawy=oprawy, led=led, wentylacja=went, wodkan=wod, napedy=naped, obwody=obw, sceny=sceny, moduly_io=io)
    nag = ("# Instalacje strefy dziennej — NADRZĘDNE DANE (po migracji 2026-12-13 edytować bezpośrednio tutaj).\n"
           "# punkty: gniazda, sterowanie, siła, LAN, SSWiN, HVAC; xy — lico ściany wykończonej, z — oś puszki [mm]; rot — kierunek frontu (jak w wyposazenie.yaml)\n"
           "# obwód, kabel, rozdzielnica, adres sterowania: identyfikatory rev2 (bez zmian). zrodlo: rev2 | E4B | E5\n")
    cel.write_text(nag + yaml.dump(dane, allow_unicode=True, sort_keys=False, width=220, default_flow_style=None), encoding="utf-8")
    z = yaml.safe_load((S.DANE / "projekt.yaml").read_text(encoding="utf-8"))["zrodla"]
    lock = {k: dict(plik=v["plik"], sha256=hashlib.sha256((S.PROJEKT / v["plik"]).read_bytes()).hexdigest()) for k, v in z.items()}
    (S.DANE / "zrodla.lock.json").write_text(json.dumps(lock, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"punkty {len(punkty)}, oprawy {len(oprawy)}, led {len(led)}, obwody {len(obw)}; uwagi:")
    print("\n".join("  " + r for r in rap))
    return 0


if __name__ == "__main__":
    sys.exit(main())
