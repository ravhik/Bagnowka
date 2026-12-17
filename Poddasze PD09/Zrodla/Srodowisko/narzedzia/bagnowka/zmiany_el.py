# -*- coding: utf-8 -*-
"""Zestaw zmian elektrycznych wynikających z pilotażu kuchni: porównanie PW rev2 (spec_rev2.json) z danymi nadrzędnymi. Materiał do rev3 — rev2 nie jest zmieniany."""
import json
import math

import yaml

from . import sciezki as S

PUNKT_RAUT = (260, -7580)                                                     # oś R-AUT (budynek.yaml → instalacje)
POWOD = {  # id: (co się zmienia, dokument źródłowy, nr rejestru)
    "Ku1a": ("oś szafki KA-1", "E4B", "—"), "Ku1b": ("oś szafki roboczej KA-3", "E4B", "—"), "Ku1c": ("oś zlewu = oś O1", "E4B, E5", "—"), "Ku1d": ("nowa oprawa w osi zmywarki", "E4B", "—"), "Ku1e": ("nowa oprawa przy kąciku kawowym", "E4B, P1", "P-35"),
    "Ku2": ("jedna lampa liniowa 160 cm, ściemniana", "E4B, P0", "—"), "Ku3": ("LED w cokole zamiast pod szafkami", "E4B", "—"), "Ku4a": ("nowa oprawa osi komunikacji", "E4B", "P-20"), "Ku4b": ("nowa oprawa osi komunikacji", "E4B", "P-20"), "Ku5": ("LED witryny", "E3, E4B", "—"), "Ku6": ("LED niszy kawowej", "P1", "P-30"),
    "KL25": ("przytrzymanie k3 włącza Ku6", "P1", "P-30"), "GN18": ("gniazdo w nadstawce nad lodówką, dostępne bez wysuwania", "E5", "—"), "GN19": ("w szafce KA-6 po płn. stronie zmywarki", "E5, P1", "P-36"), "GN20": ("filtr przeniesiony; gniazdo na napęd frontu", "P1", "P-28, P-36"), "GN21": ("piekarnik przeniesiony do słupka KB-1", "E5", "—"),
    "GN22": ("oś płyty −12,27; h 220 nad półką okapu", "E5", "—"), "GN23": ("po płd. stronie płyty", "E5", "—"), "GN24": ("obsługuje ekspres w niszy", "P1", "P-36"), "GN25": ("panel tylny półwyspu, h 75", "E5", "—"), "GN80": ("nowe gniazdo blatu przy oknie: czajnik, robot; osobno od ekspresu", "E4B, P1", "P-36, P-41"), "W4": ("oś płyty −12,27", "E5", "—"),
    "KT10": ("czujka zbicia szkła zamiast kontaktronu", "P1", "P-32"), "AU01": ("symetria względem przejścia", "E4B", "—"), "AU02": ("symetria względem przejścia", "E4B", "—"), "DET04": ("odsunięta od wywiewu i opraw", "E4B", "—"), "KN-1.11": ("nowy odbiornik: siłownik przepustnicy", "PW IS E6, P1", "P-33"), "W-OK": ("nowy odbiornik: wentylator dachowy okapu", "PW IS E6, P1", "P-33"), "PN4": ("bez zmian", "rev2", "—"), "TS10": ("bez zmian", "rev2", "—"), "KT11": ("bez zmian", "rev2", "—"), "ZA05": ("bez zmian", "rev2", "—"), "TP05": ("bez zmian", "rev2", "—")}


POWOD.update({                                                                # rewizja P2
    "Ku2": ("W1: 130 cm nad wolną częścią blatu; W2: 160 cm", "P2", "P-46"), "Ku4a": ("osobny kanał — światło główne kuchni", "P2", "P-52"), "Ku4b": ("osobny kanał — światło główne kuchni", "P2", "P-52"), "Ku5": ("witryna na półwyspie, tylko W1", "P2", "P-46"), "Ku6": ("LED nad kącikiem 91 cm", "P2", "P-43"),
    "KL25": ("6 klawiszy w panelu ZS-0", "P2", "P-52"), "KL26": ("druga stacja na boku półwyspu, równolegle z KL25", "P2", "P-52"), "HA1": ("jeden tablet; miejsce i kable dawnego PN4", "P2", "P-51"), "HA1-R": ("dawne miejsce HA1 — zaślepka, rezerwa", "P2", "P-51"), "PN4": ("usunięty, kable przejmuje HA1", "P2", "P-51"),
    "TS10": ("poprzednie miejsce zajęła zabudowa", "P2", "P-54"), "GN17": ("stacja robota: h 75, IP44, na przegrodzie wnęki", "P2", "P-50"), "GN82": ("ładowarka odkurzacza w szafie", "P2", "P-49"), "ZA04": ("za stacją robota", "P2", "P-50"), "GN18": ("lodówka przesunięta", "P2", "P-43"), "GN21": ("piekarnik na prawo od drzwi spiżarni", "P2", "P-43"),
    "GN24": ("4 gniazda kącika kawowego, osobny obwód", "P2", "P-53"), "GN25": ("półwysep na nowym obwodzie Q29", "P2", "P-53"), "GN81": ("małe AGD półwyspu", "P2", "P-53"), "GN80": ("czajnik na osobnym obwodzie", "P1, P2", "P-41, P-53"), "GN27": ("mała lodówka na ścianie wsch.", "P2", "P-48"), "GN28": ("AirFryer i rezerwa", "P2", "P-48"),
    "GN29": ("mikrofalówka i robot planetarny", "P2", "P-48"), "GN83": ("rezerwa pod oknem O11", "P2", "P-48"), "CZ4": ("bez zmian", "rev2", "—"), "DET03": ("bez zmian", "rev2", "—"), "Sp1": ("bez zmian", "E4B", "—"), "Sp2a": ("pod półką +1,56", "P2", "P-48"), "Sp2b": ("pod półką +1,56", "P2", "P-48"), "KL10": ("bez zmian", "rev2", "—")})


def _n(v):
    return f"{v:.0f}".replace("-", "−")


def punkty(m):
    """Wiersze: ID, zmiana, rev2 (x; y; h), P1 (x; y; h), przesunięcie, obwód, kabel, przewód, długość, adres, dokument, rejestr, status."""
    from .arkusze_kuchnia2 import wiersze_podlaczen
    sp = json.loads((S.PROJEKT / "Projekt wykonawczy rev2" / "_generator" / "spec_rev2.json").read_text(encoding="utf-8"))
    st = {p["id"]: p for p in sp["points"]}
    poz = {p["id"]: p["xy"] for g in ("punkty", "oprawy", "wentylacja") for p in m.inst[g]}
    poz.update({l["id"]: l["linie"][0][0] for l in m.inst["led"]}, TP05=m.inst["podlaczenia"]["TP05"]["xy"])
    stat = {r["id"]: r["status"] for r in m.pr["rejestr_zmian"]}
    out = []
    for q in wiersze_podlaczen(m):
        a, i = st.get(q["id"]), q["id"]
        xy = poz.get(i)
        co, dok, rej = POWOD[i]
        ob = {"—": None}.get(q["obw"], q["obw"])
        if a:
            d = math.dist(a["xy"], xy) / 10 if xy and i not in ("Ku3",) else 0
            manh = lambda p: abs(p[0] - PUNKT_RAUT[0]) + abs(p[1] - PUNKT_RAUT[1])
            dl = f"{a['len']}"
            if str(a["len"]).isdigit() and a["from"] == "R-AUT" and xy and d > 25:
                nd = max(3, round(int(a["len"]) + (manh(xy) - manh(a["xy"])) / 1000))
                dl = a["len"] if nd == int(a["len"]) else f"{a['len']} → ok. {nd}"
            r2 = f"{_n(a['xy'][0] / 10)}; {_n(a['xy'][1] / 10)}; {a['h'].split(' (')[0]}"
            zm = []
            if d > 5:
                zm.append("położenie")
            if a["h"].isdigit() and a["h"] != str(q["h"]):
                zm.append("wysokość")
            if ob and a["circuit"] != ob:
                zm.append("obwód")
            adr = a["ctrl"].split(" (")[0]
            if adr.split("→")[-1].strip() not in q["ster"] and a["ctrl"] != "—" and not i.startswith(("AU", "TS", "TP", "KT", "DET", "ZA")):
                zm.append("sterowanie")
            if i in ("GN20", "GN24", "KT10", "KL25", "Ku3", "HA1", "GN17"):
                zm.append("funkcja")
            rodz = ", ".join(zm) or "bez zmian"
            kab, prz = a["cable"] if a["cable"] in q["kabel"] or q["kabel"] == a["cable"] else f"{a['cable']} → {q['kabel']}", a["type"] if a["type"] == q["przewod"] or q["kabel"].startswith(a["cable"]) else f"{a['type']} → {q['przewod']}"
            obw = a["circuit"].split(" (")[0] if not ob or a["circuit"] == ob else f"{a['circuit']} → {ob}"
            ster = q["ster"] if "sterowanie" not in zm else f"{a['ctrl']} → {q['ster']}"
        else:
            d, r2, rodz, kab, prz, obw, dl, ster = 0, "—", "NOWY", q["kabel"], q["przewod"], ob or "—", str(q["dl"]), q["ster"]
        p1 = (f"{_n(xy[0] / 10)}; {_n(xy[1] / 10)}; " if xy else "poddasze; ") + str(q["h"])
        s = " ".join({stat[x.strip()] for x in rej.split(",") if x.strip() in stat}) or ("przyjęte w " + dok.split(",")[0] if rodz != "bez zmian" else "—")
        out.append([i, rodz, r2, p1, f"{d:.0f}" if d > 5 else "—", obw, kab, prz, dl, ster, co, dok, rej, s])
    if not any(p["id"] == "PN4" for p in m.inst["punkty"]):
        a = st["PN4"]
        out.append(["PN4", "USUNIĘTY", f"{_n(a['xy'][0] / 10)}; {_n(a['xy'][1] / 10)}; {a['h']}", "—", "—", a["circuit"], "C099 + C100 → HA1", a["type"], a["len"], "—", *POWOD["PN4"], stat["P-51"]])
    return out


NAG = ["ID", "Rodzaj zmiany", "rev2: x; y; h [cm]", "P2: x; y; h [cm]", "Przesunięcie [cm]", "Obwód", "Kabel", "Przewód", "Długość [m]", "Sterowanie / adres", "Co i dlaczego", "Dokument", "Rejestr", "Status"]


def obwody(m):
    sp = json.loads((S.PROJEKT / "Projekt wykonawczy rev2" / "_generator" / "spec_rev2.json").read_text(encoding="utf-8"))
    st = {c["id"]: c for c in sp["circuits"]}
    uz = {p["obwod"] for g in ("punkty", "oprawy", "led") for p in m.inst[g] if p["pom"] in ("1.11", "1.13") or p["id"] in ("GN17", "GN82")}
    out = []
    for c in m.inst["obwody"]:
        if c["id"] in uz:
            a = st.get(c["id"])
            if a is None:
                out.append([c["id"], c["phase"], "—", c["load"], c["prot"], c["cable"], f"{c['p_kw']:g}".replace(".", ","), "NOWY OBWÓD (P-53)"])
                continue
            n = lambda x: str(x).replace("40 A A 30", "40 A typ A 30").replace("25 A A 30", "25 A typ A 30").replace("30 mA A", "30 mA typ A")
            r = [k for k in ("load", "prot", "cable", "p_kw") if n(a[k]) != n(c[k])]
            out.append([c["id"], c["phase"], a["load"], c["load"], c["prot"], c["cable"], f"{c['p_kw']:g}".replace(".", ","), "opis odbiorów" if r == ["load"] else ", ".join(r) or "bez zmian"])
    return out


NAG_OB = ["Obwód", "Faza", "rev2: odbiory", "P2: odbiory", "Zabezpieczenie", "Przewód", "Moc [kW]", "Zmiana"]


def moduly(m):
    sp = json.loads((S.PROJEKT / "Projekt wykonawczy rev2" / "_generator" / "spec_rev2.json").read_text(encoding="utf-8"))
    st = {x["module"]: x for v in sp["io"].values() for x in v}
    out = []
    z = lambda t: {a.strip() for a in t.split(";")}
    for x in m.inst["moduly_io"]:
        a = st.get(x["module"])
        if a is None:
            out.append([x["module"], "—", x["assign"], x["used"], x["free"], "NOWY MODUŁ (P-20)"])
            continue
        ub, no = z(a["assign"]) - z(x["assign"]), z(x["assign"]) - z(a["assign"])
        if ub or no:
            out.append([x["module"], "; ".join(sorted(ub)) or "—", "; ".join(sorted(no)) or "—", x["used"], x["free"], "zmiana przydziału"])
    return out


NAG_MO = ["Moduł", "rev2: było", "P2: jest", "Użyte", "Wolne", "Uwaga"]
