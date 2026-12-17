# -*- coding: utf-8 -*-
"""Rev2 — dane projektu: zestawienia CSV rev1 (jedyne źródło) + decyzje inwestora ze zlecenia rev2.

Wynik: spec_rev2.json (punkty, kable, obwody, przydział I/O, rozdzielnice, trasy, przepusty, łatki tabel)
oraz rejestr zmian (lista pozycji A–F). Każdy zmieniony / nowy element ma znacznik "rev2": True.
"""
import csv
import json
import re
from pathlib import Path

GEN = Path(__file__).parent
REV1 = Path(r"C:\Projects\Bagnowka\Projekt wykonawczy rev1")
CSV1 = REV1 / "Zestawienia"
SPEC1 = json.loads((GEN / "spec.json").read_text(encoding="utf-8"))
OUT = GEN / "spec_rev2.json"

CHANGES = []


def log(cid, sec, opis, elem="", ark=""):
    CHANGES.append({"id": cid, "sek": sec, "opis": opis, "elementy": elem, "arkusze": ark})


def rd(name):
    with open(CSV1 / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def fnum(s):
    try:
        return float(str(s).replace(",", "."))
    except ValueError:
        return None


# ---------------------------------------------------------------------------- baza z CSV rev1
def load_base():
    kab = rd("Kable.csv")
    cab_by_id = {}
    for r in kab:
        cab_by_id.setdefault(r["Kabel"], r)
    cables = [{"id": r["Kabel"], "type": r["Typ"], "from": r["Od"], "to": r["Do"], "room": r["Pom."],
               "len": r["L [m]"], "circuit": r["Obwód"]} for r in kab]
    pts = []
    for r in rd("Punkty.csv"):
        ids = r["Kabel"].split()
        x, y = fnum(r["X [mm]"]), fnum(r["Y [mm]"])
        p = {"layer": r["Warstwa"], "id": r["ID"], "room": r["Pom."], "desc": r["Opis"], "h": r["h [cm]"],
             "xy": [x, y] if x is not None and y is not None else None,
             "xy_raw": (f"{int(x)}; {int(y)}" if x is not None and y is not None else "—"),
             "board": r["Rozdz."], "ctrl": r["Sterowanie / adres"], "circuit": r["Obwód"],
             "cable": ids[0] if ids else "", "type": r["Typ"], "from": r["Od"], "len": r["L [m]"],
             "grp": r["Gr. LED"], "status": r["Status"], "note": r["Uwagi"], "extra_cables": [],
             "rev2": False, "hold": False}
        for cid in ids[1:]:
            c = cab_by_id.get(cid)
            if c:
                p["extra_cables"].append({"cable": cid, "type": c["Typ"], "from": c["Od"], "len": c["L [m]"]})
        pts.append(p)
    circuits = []
    for r in rd("Obwody.csv"):
        cid = r["Obwód"]
        b = cid.split("-Q")[0]
        circuits.append({"board": {"RA": "R-AUT"}.get(b, b), "id": cid, "bus": r["Szyna"], "phase": r["Faza"],
                         "load": r["Odbiór"], "prot": r["Zabezp."], "rcd": r["RCD / grupa"], "cable": r["Kabel"],
                         "p_kw": fnum(r["P [kW]"]) or 0.0, "rev2": False})
    io = {}
    for r in rd("Przydzial_IO.csv"):
        io.setdefault(r["Rozdzielnica"], []).append({"module": r["Moduł"], "assign": r["Przydział"], "used": r["Zajęte"],
                                                     "cap": r["Pojemność"], "free": r["Rezerwa"], "rev2": False})
    spec = {"points": pts, "cables": cables, "circuits": circuits, "io": io,
            "boards": [dict(b, rev2=False, hold=False) for b in SPEC1["boards"]], "routes": SPEC1["routes"],
            "passages": SPEC1["passages"], "removed_cables": list(SPEC1["removed_cables"]), "patches": {},
            "led_segments": {}, "devices": {}}
    # kontrola zgodności z danymi, z których powstały CSV rev1
    assert len(pts) == len(SPEC1["points"]), "liczba punktów różna od rev1"
    assert len(circuits) == len(SPEC1["circuits"])
    return spec


# ---------------------------------------------------------------------------- narzędzia
def P(spec, pid):
    for p in spec["points"]:
        if p["id"] == pid:
            return p
    raise KeyError(pid)


def C(spec, cid):
    for c in spec["circuits"]:
        if c["id"] == cid:
            return c
    raise KeyError(cid)


def K(spec, cid):
    return [c for c in spec["cables"] if c["id"] == cid]


def B(spec, bid):
    for b in spec["boards"]:
        if b["id"] == bid:
            return b
    raise KeyError(bid)


def io_row(spec, board, module):
    for r in spec["io"][board]:
        if r["module"] == module:
            return r
    raise KeyError(module)


def io_edit(spec, board, module, remove=(), add=(), used=None, free=None):
    r = io_row(spec, board, module)
    items = [s.strip() for s in r["assign"].split(";") if s.strip()]
    items = [s for s in items if not any(s.startswith(x + " ") for x in remove)]
    items += list(add)

    def key(s):
        m = re.match(r"(DO|DI|CH|IN|O|RS485)(\d*)", s)
        order = {"DO": 0, "DI": 1, "CH": 2, "IN": 3, "O": 4, "RS485": 5}
        return (order.get(m.group(1), 9), int(m.group(2) or 0)) if m else (9, 0)
    items.sort(key=key)
    r["assign"] = "; ".join(items)
    if used:
        r["used"] = used
    if free:
        r["free"] = free
    r["rev2"] = True


def touch(p, **kw):
    p.update(kw)
    p["rev2"] = True
    return p


# ---------------------------------------------------------------------------- zmiany
def apply(spec):
    pat = spec["patches"]
    # ======================= A1 — moc 22 kW + zrzuty
    pat["D11"] = ("Moc przyłącza", "**22 kW (32 A)** + sprzętowe zrzuty odbiorów szyny N z LM01 [rev2]",
                  "Zabezpieczenie przedlicznikowe 32 A gG wg warunków OSD dla 22 kW; WLZ YKY 5×16 bez zmian; zrzuty W15, W6, JAC "
                  "(K-ZN1…K-ZN3 ← RG/IO2.DO07–DO09); DLB W8 w limicie 22 kW")
    pat["U1"] = ("Warunki przyłączenia 22 kW (32 A): lokalizacja ZK, zabezpieczenie przedlicznikowe 32 A gG, potwierdzenie WLZ YKY 5×16 [rev2]",
                 "OSD (PGE Dystrybucja)", "Przed wykonaniem przyłącza",
                 "Nastawy zrzutów K-ZN1…K-ZN3 i limitu DLB wg warunków OSD")
    spec["devices"]["K-ZN"] = [
        {"id": "K-ZN1", "circuit": "RG-Q02", "odbior": "sauna W15 (sekcja N RP1)", "do": "RG/IO2.DO07", "prio": 3},
        {"id": "K-ZN2", "circuit": "RG-Q05", "odbior": "grzałka szczytowa PC W6", "do": "RG/IO2.DO08", "prio": 2},
        {"id": "K-ZN3", "circuit": "RG-Q06", "odbior": "jacuzzi JAC", "do": "RG/IO2.DO09", "prio": 1}]
    io_edit(spec, "RG", "RG/IO2", add=["DO07 K-ZN1 zrzut sauny W15 (RG-Q02)", "DO08 K-ZN2 zrzut grzałki W6 (RG-Q05)",
                                       "DO09 K-ZN3 zrzut jacuzzi JAC (RG-Q06)"], used="DI 7 / DO 9", free="DI 17 / DO 7")
    for cid, kz in (("RG-Q02", "K-ZN1"), ("RG-Q05", "K-ZN2"), ("RG-Q06", "K-ZN3")):
        c = C(spec, cid)
        c["load"] = re.sub(r"\s*\(blokada EVU sprzętowo przez stycznik\)", "", c["load"]) + f" — zrzut {kz} [rev2]"
        c["rev2"] = True
    touch(P(spec, "W15"), ctrl="zrzut K-ZN1 (w RG-E na RG-Q02) ← RG/IO2.DO07 [rev2]")
    touch(P(spec, "W6"), ctrl="EVU + zrzut K-ZN2 ← RG/IO2.DO08 [rev2]")
    touch(P(spec, "JAC"), ctrl="zrzut K-ZN3 ← RG/IO2.DO09 [rev2]")
    w8 = P(spec, "W8")
    touch(w8, ctrl="DLB z LM01: I(EV) ≤ 0,9×32 A − I(reszta) + W8-EN ← RG/IO2.DO06 [rev2]")
    zk = P(spec, "ZK")
    touch(zk, note="Moc 22 kW (32 A), zabezpieczenie przedlicznikowe 32 A gG wg warunków OSD; WLZ YKY 5×16 Cu [rev2]")
    log("A1.1", "A1", "Moc przyłączeniowa 22 kW (32 A); zabezpieczenie przedlicznikowe 32 A gG wg warunków OSD; WLZ C308 YKY 5×16 bez zmian; usunięte zalecenie R1 (5×25).",
        "D11, U1, ZK, C308", "E10.1, E10.2, rozdz. 1.4, 4, 5.3, 8.3")
    log("A1.2", "A1", "Sprzętowe zrzuty odbiorów szyny N z licznika LM01: styczniki K-ZN1 (sauna W15, RG-Q02), K-ZN2 (grzałka W6, RG-Q05), K-ZN3 (jacuzzi JAC, RG-Q06), cewki 24 V DC z RG/IO2.DO07–DO09 (fail-safe); kolejność stopni wg systemu zarządzania mocą PMS (A1.5).",
        "RG-Q02, RG-Q05, RG-Q06, RG/IO2", "E10.1, E10.2, E10.3, E12.2, E12.3, E14.1, rozdz. 2.1, 4, 7.5")
    log("A1.3", "A1", "DLB wallboxa W8 ograniczony do limitu 22 kW: I(EV) ≤ 0,9 × 32 A − I(reszta); W9 bez zmian (peszel Ø50 + miejsce w RG).",
        "W8, LM01", "E10.2, rozdz. 2.1, 4")
    log("A1.4", "A1", "Bilans mocy przeliczony dla 32 A/fazę (rozdz. 4): zapotrzebowanie niesterowane po wszystkich stopniach PMS nie przekracza 32 A w żadnej fazie; bufor BESS (limit poboru falownika z sieci) daje zapas do 0,9 × 32 A.",
        "bilans 2.3", "rozdz. 4")
    # system zarządzania mocą (PMS) — wyłącznie istniejący sprzęt, logika w RG/IO2 + GW-RG, bez HA
    spec["devices"]["PMS"] = [
        {"st": 1, "odbior": "ładowanie BESS z sieci", "srodek": "blokada w falowniku W10 (Modbus, GW-RG)", "rodzaj": "programowy"},
        {"st": 2, "odbior": "wallbox W8", "srodek": "DLB do 0 A + W8-EN (RG/IO2.DO06)", "rodzaj": "programowy + sprzętowy"},
        {"st": 3, "odbior": "oświetlenie ogrodu OG2/OG3, gniazda ŚW1/ŚW2, grzanie rynien RS-D2, pompa DZ-P", "srodek": "wyjścia RG/IO1.DO05–DO08, RG/IO3.DO10", "rodzaj": "programowy (istniejące DO)"},
        {"st": 4, "odbior": "jacuzzi JAC (RG-Q06)", "srodek": "K-ZN3 ← RG/IO2.DO09", "rodzaj": "sprzętowy"},
        {"st": 5, "odbior": "grzałka szczytowa PC W6 (RG-Q05)", "srodek": "K-ZN2 ← RG/IO2.DO08", "rodzaj": "sprzętowy"},
        {"st": 6, "odbior": "sauna W15 (RG-Q02)", "srodek": "K-ZN1 ← RG/IO2.DO07", "rodzaj": "sprzętowy"},
        {"st": 7, "odbior": "szyna B2 (pralka, suszarka, AC-Z, W14, bieżnia)", "srodek": "K-B2 w RPral i RP1 ← linia ZRZUT RG/IO2.DO01", "rodzaj": "sprzętowy (istniejące K-B2)"},
        {"st": 8, "odbior": "sprężarka PC W5", "srodek": "EVU ← RG/IO2.DO03", "rodzaj": "sprzętowy"},
        {"st": 9, "odbior": "bufor: zasilanie szyny B1 z BESS", "srodek": "limit poboru W10 z sieci (peak shaving), SOC ≥ 50 %", "rodzaj": "programowy (zapas)"},
    ]
    for pid in ("OG2", "OG3", "ŚW1", "ŚW2", "RS-D2", "DZ-P"):
        p = P(spec, pid)
        touch(p, ctrl=p["ctrl"] + " • zrzut PMS st. 3 [rev2]")
    for pid in ("ZRZUT-RPral", "ZRZUT-RP1"):
        p = P(spec, pid)
        touch(p, ctrl=p["ctrl"] + " • także PMS 22 kW st. 7 (praca sieciowa) [rev2]")
    for cid in ("RG-Q35", "RA-Q10"):
        c = C(spec, cid)
        c["phase"] = "L2"
        c["rev2"] = True
    log("A1.5", "A1", "System zarządzania mocą przyłączeniową (PMS) na istniejącym sprzęcie, logika w RG/IO2 + GW-RG bez udziału HA: st. 1 ładowanie BESS z sieci, st. 2 EV (DLB → 0), st. 3 odbiory N z wyjść DO (OG2/OG3, ŚW1/ŚW2, RS-D2, DZ-P, nawadnianie NAW1–NAW8), st. 4 JAC (K-ZN3), st. 5 W6 (K-ZN2), st. 6 sauna W15 (K-ZN1), st. 7 szyna B2 (K-B2 przez linię ZRZUT także w pracy sieciowej), st. 8 EVU sprężarki PC, st. 9 bufor BESS (limit poboru W10). Progi: prąd fazy > 30 A przez 5 s albo > 32 A przez 2 s (dalej co 1 s), stopnie nieaktywne pomijane; koordynacja z wkładką gG 32 A (≤ 9 s, ≤ 46 A < I_min(10 s) = 65 A) i próba odbiorcza PMS z kryteriami akceptacji (rozdz. 4, 5.2). Wyrównanie faz: RG-Q35 (RACK/UPS) i RA-Q10 (PC-AUT + LS01) L1 → L2.",
        "LM01, RG/IO1, RG/IO2, RG/IO3, K-ZN1…3, K-B2, W8, W10, RG-Q35, RA-Q10", "E10.1–E10.4, E11.1, E11.3, E11.4, E12.2, rozdz. 2.1, 4, 5.2, 7.1")
    # ======================= A2 — bez zmian
    log("A2.1", "A2", "Wallboxy bez zmian względem rev1: W8 zasilony (RG-Q03), W9 tylko peszel Ø50 z pilotem + miejsce RG-Q04.", "W8, W9", "—")
    # ======================= A3 — światła nocne 230 V
    ln_desc = "Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K, przy łóżku; zasilanie z wyjścia DO [rev2]"
    kn_desc = "Oprawa nocna ścienna dopuszkowa 230 V (puszka Ø60), 1–3 W, 2700 K; zasilanie z wyjścia DO [rev2]"
    for pid in ("LN01", "LN02", "LN03", "LN04", "LN05"):
        p = P(spec, pid)
        touch(p, desc=ln_desc, grp="—", h="25", hold=True,
              note="h 25–30 cm wg łóżka (U11); zasilacz 24 V usunięty [rev2]")
    for pid in ("KN-P1", "KN-P2", "KN1a", "KN1b", "KN2a", "KN2b"):
        touch(P(spec, pid), desc=kn_desc, h="30")
    log("A3.1", "A3", "Światła nocne LN01–LN05 oraz KN-P1, KN-P2, KN1a/b, KN2a/b: oprawy ścienne dopuszkowe 230 V (puszka Ø60, 1–3 W, 2700 K) z wyjść DO modułów IO (adresy jak w rev1); KN h 30, LN h 25–30 przy łóżku; LN z grupy B na oprawę 230 V — usunięte zasilacze 24 V 20 W w szafkach nocnych.",
        "LN01–LN05, KN-P1, KN-P2, KN1a, KN1b, KN2a, KN2b", "E02, E03, tab. 7.3, 7.4, 7.6")
    # ======================= A4 — lustro i mata na osobnych wyjściach
    l2 = P(spec, "Ł2")
    touch(l2, desc="LED nad lustrem 230 V (zasilacz w lustrze); mata W1 na osobnym wyjściu IO2.DO10 [rev2]",
          type="YDYp 4×1,5", note="Do puszki za lustrem YDYp 4×1,5 (L-LED, L-mata, N, PE) [rev2]")
    for c in K(spec, "C343"):
        c["type"] = "YDYp 4×1,5"
    touch(P(spec, "W1"), ctrl="IO2.DO10 (osobne wyjście) [rev2]",
          note="Zasilanie z puszki lustra: żyła L-mata w C343 YDYp 4×1,5 [rev2]")
    lp = P(spec, "ŁP2.03.04")
    touch(lp, desc="LED nad lustrem 230 V; mata W13 na osobnym wyjściu IO1.DO10 [rev2]", type="YDYp 4×1,5",
          note="Do puszki za lustrem YDYp 4×1,5 (L-LED, L-mata, N, PE) [rev2]")
    for c in K(spec, "C361"):
        c["type"] = "YDYp 4×1,5"
    touch(P(spec, "W13"), ctrl="IO1.DO10 (osobne wyjście) [rev2]",
          note="Zasilanie z puszki lustra: żyła L-mata w C361 YDYp 4×1,5 [rev2]")
    io_edit(spec, "RPral", "RPral/IO2", remove=["DO02"], add=["DO02 Ł2 LED lustra", "DO10 W1 mata"],
            used="DI 13 / DO 10", free="DI 11 / DO 6")
    io_edit(spec, "RP1", "RP1/IO1", remove=["DO07"], add=["DO07 ŁP2.03.04 LED lustra", "DO10 W13 mata"],
            used="DI 11 / DO 10", free="DI 13 / DO 6")
    k5 = P(spec, "KL5")
    touch(k5, desc="Stacja 3-klaw.: k1 Ł1, k2 lustro: krótko LED Ł2, długo mata W1 (30 min), k3 Ł3 / tryb dzień-noc-ręczny [rev2]")
    k18 = P(spec, "KL18")
    touch(k18, desc="Stacja 4-klaw.: k1 ŁP-main, k2 lustro: krótko LED ŁP2.03.04, długo mata W13 (30 min), k3 ŁP2.03.05 / tryb, k4 ŁP2.03.06 [rev2]")
    log("A4.1", "A4", "Łazienka 1.05: LED nad lustrem Ł2 (RPral/IO2.DO02) i mata W1 (RPral/IO2.DO10) na osobnych wyjściach; do puszki za lustrem C343 YDYp 4×1,5 (L-LED, L-mata, N, PE); KL5.k2: krótko LED, długo mata.",
        "Ł2, W1, C343, KL5, RPral/IO2", "E02, E04, E12.7, tab. 7.2, 7.5")
    log("A4.2", "A4", "Łazienka 2.03: LED nad lustrem ŁP2.03.04 (RP1/IO1.DO07) i mata W13 (RP1/IO1.DO10) na osobnych wyjściach; C361 YDYp 4×1,5; KL18.k2: krótko LED, długo mata.",
        "ŁP2.03.04, W13, C361, KL18, RP1/IO1", "E03, E05, E12.10, tab. 7.2, 7.5")
    # ======================= A5 — ogrzewanie: pomiar w każdym pokoju, sterowanie w strefach
    zones = {  # TS: (funkcja, listwa, strefa, pomieszczenia strefy)
        "TS01": ("S", "LS02", "Z5", "1.01 + 1.02"), "TS02": ("P", "LS02", None, "1.02"),
        "TS03": ("S", "LS02", "Z6", "1.03"), "TS04": ("S", "LS02", "Z1", "1.04"), "TS05": ("S", "LS02", "Z2", "1.05"),
        "TS06": ("S", "LS02", "Z3", "1.07 + 1.06"), "TS07": ("S", "LS02", "Z4", "1.08"),
        "TS08": ("S", "LS01", "Z1", "1.09"), "TS09": ("S", "LS01", "Z2", "1.10"), "TS10": ("S", "LS01", "Z3", "1.11"),
        "TS11": ("P", "LS03", None, "2.01"), "TS12": ("S", "LS03", "Z1", "2.02"), "TS13": ("S", "LS03", "Z2", "2.03"),
        "TS14": ("S", "LS03", "Z3", "2.04"), "TS15": ("S", "LS03", "Z4", "2.05"), "TS16": ("S", "LS03", "Z5", "2.06")}
    gw = {"LS02": "GW-RPral", "LS01": "GW-RA", "LS03": "GW-RP1"}
    for ts, (fn, ls, z, rooms) in zones.items():
        p = P(spec, ts)
        if fn == "S":
            desc = f"Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — STERUJĄCY strefę {ls}.{z} ({rooms}) [rev2]"
            ctrl = f"→ {ls} strefa {z} (sterujący)"
        else:
            desc = f"Czujnik temperatury / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy — POMIAROWY ({rooms}) [rev2]"
            ctrl = f"→ {ls} wejście czujnika niesterującego; jeśli listwa nie obsługuje — {gw[ls]} (Modbus / 1-Wire)"
        touch(p, desc=desc, ctrl=ctrl, func=fn, zone=(f"{ls}.{z}" if z else None))
    tp07 = {"layer": "E-HVAC", "id": "TP07", "room": "1.03",
            "desc": "Czujnik podłogowy NTC (wg termostatu) w rurce osłonowej Ø16 zaślepionej, wymienny [rev2]",
            "h": "posadzka", "xy": [12650.0, -6350.0], "xy_raw": "12650; -6350", "board": "TS03", "ctrl": "→ TS03 wejście FS",
            "circuit": "—", "cable": "—", "type": "—", "from": "—", "len": "—", "grp": "—", "status": "nowy [rev2]",
            "note": "Rurka Ø16 od puszki TS03 do pętli pralni", "extra_cables": [], "rev2": True, "hold": False}
    idx = [i for i, p in enumerate(spec["points"]) if p["id"] == "TP06"][0]
    spec["points"].insert(idx + 1, tp07)
    touch(P(spec, "TS03"), note="Czujnik podłogowy TP07 → wejście NTC [rev2]")
    pat["D7"] = ("Ogrzewanie", "Strefy CO **sterowane sprzętowo** przez czujniki sterujące S → listwy LS01–LS03 → siłowniki; w każdym pokoju czujnik / termostat ukryty bez nastawy (S / P) [rev2]",
                 "Nastawy z panelu i HA, logika strefy w listwie (działa bez HA); czujniki podłogowe NTC w 1.01, 1.03 (TP07), 1.05, 1.08, 1.10, 1.11, 2.03; grzejniki elektryczne parteru usunięte; zostaje W14 i maty W1/W13")
    log("A5.1", "A5", "Ogrzewanie: w każdym pokoju z TS01–TS16 czujnik / termostat ukryty w puszce pod zaślepką, bez lokalnej nastawy. Funkcje rozdzielone: S — sterujący (przypisany w LS01–LS03 do strefy CO), P — pomiarowy (TS02 1.02, TS11 2.01; do listwy lub GW Modbus/1-Wire). Przydział stref wg pętli z projektu IS SO-01/SO-02 — do potwierdzenia (U2). Nastawy z panelu i HA, logika strefy w listwie.",
        "TS01–TS16, LS01–LS03, D7", "E06, E07, rozdz. 2.6, tab. 7.6")
    log("A5.2", "A5", "Dodany czujnik podłogowy TP07 w pralni 1.03 → TS03 (rurka Ø16); czujniki podłogowe w pomieszczeniach z płytkami: 1.01, 1.03, 1.05, 1.08, 1.10, 1.11, 2.03.",
        "TP07, TS03", "E06, tab. 7.6")
    # ======================= A6 — pokój 1.04 bez karniszy, LED w karniszu
    n10 = P(spec, "N10")
    spec["points"].remove(n10)
    spec["cables"] = [c for c in spec["cables"] if c["id"] != "C421"]
    spec["removed_cables"].append({"Kabel": "C421", "Powód": "karnisz N10 usunięty — pokój 1.04 bez karniszy [rev2]"})
    io_edit(spec, "RPral", "RPral/IO3", remove=["DO09", "DO10", "DI03", "DI04"], used="DI 9 / DO 8", free="DI 15 / DO 8")
    q9 = C(spec, "RPral-Q09")
    q9["load"] = "Napędy N1–N4 [rev2: N10 usunięty]"
    q9["rev2"] = True
    g3a = {"layer": "E-OSW-PUNKTY", "id": "G3a", "room": "1.04",
           "desc": "Taśma LED w karniszu nad oknem północnym, mono 2700 K, ≈1,6 m; zasilanie punktu G3 (grupa A z LZ1) [rev2]",
           "h": "karnisz", "xy": [14600.0, -3950.0], "xy_raw": "14600; -3950", "board": "RPral", "ctrl": "PWM2.CH5",
           "circuit": "RPral-Q02", "cable": "C452", "type": "YDYp 3×2,5 (24 V DC)", "from": "RPral", "len": "11", "grp": "A",
           "status": "nowy [rev2]", "note": "G3 = G3a + G3b, łącznie ≈2,9 m, ≤30 W; zasilacz 24 V 60 W w LZ1 (nowy); mostek 24 V do G3b",
           "extra_cables": [], "rev2": True, "hold": False}
    g3b = dict(g3a, id="G3b", desc="Taśma LED w karniszu nad oknem wschodnim, mono 2700 K, ≈1,3 m (mostek 24 V od G3a) [rev2]",
               xy=[17450.0, -4300.0], xy_raw="17450; -4300", cable="C453", type="YDYp 2×2,5 (24 V, mostek)", **{"from": "G3a"},
               len="7", note="Mostek 24 V między oknami")
    idx = [i for i, p in enumerate(spec["points"]) if p["id"] == "G2"][0]
    spec["points"][idx + 1:idx + 1] = [g3a, g3b]
    spec["led_segments"]["G3a"] = [[14600.0, -3950.0], [16200.0, -3950.0]]
    spec["led_segments"]["G3b"] = [[17450.0, -4300.0], [17450.0, -5600.0]]
    ci = [i for i, c in enumerate(spec["cables"]) if c["id"] == "C451"][0]
    spec["cables"][ci + 1:ci + 1] = [
        {"id": "C452", "type": "YDYp 3×2,5 (24 V DC)", "from": "RPral", "to": "G3a", "room": "1.04", "len": "11", "circuit": "RPral-Q02"},
        {"id": "C453", "type": "YDYp 2×2,5 (24 V, mostek)", "from": "G3a", "to": "G3b", "room": "1.04", "len": "7", "circuit": "RPral-Q02"}]
    io_edit(spec, "RPral", "RPral/PWM2", add=["CH5 G3", "IN6 KL3.k4", "IN7 KL4.k2"], used="CH 5 / IN 7", free="CH 3 / IN 1")
    q2 = C(spec, "RPral-Q02")
    q2["load"] = "LZ1 — zasilacze LED grupy A (K2, Ł3, SM4, WC2, G3 [rev2])"
    q2["rev2"] = True
    touch(P(spec, "KL3"), desc="Stacja 4-klaw. przy wejściu: k1 G1, k2 N1+N2 ↑, k3 N1+N2 ↓, k4 LED karnisza G3 [rev2]",
          ctrl="k1→IO1.DI04; k2→IO3.DI01; k3→IO3.DI02; k4→PWM2.IN6")
    touch(P(spec, "KL4"), desc="Stacja 2-klaw. przy sofie: k1 G1, k2 LED karnisza G3 [rev2]",
          ctrl="k1→IO1.DI05; k2→PWM2.IN7")
    pat["D6"] = ("Osłony", "Żaluzje fasadowe N1–N8 + **stacja pogodowa obowiązkowa**; karnisze tylko 1.07 (N4), 1.09 (N6), 1.10 (N8); w 1.04 bez karnisza — LED karniszowy G3 [rev2]; piętro bez karniszy; PDLC O9 w 2.06 (N9/W18)",
                 "Alarm wiatrowy sprzętowy (przekaźnik) do wejść modułów napędów w RPral i R-AUT")
    log("A6.1", "A6", "Pokój 1.04 bez karniszy: usunięty karnisz N10, kabel C421, wyjścia RPral/IO3.DO09–DO10, wejścia IO3.DI03–DI04; tab. 7.3 poz. 14: 3 szt. (N4, N6, N8); D6 zaktualizowane. Żaluzje N1, N2 bez zmian.",
        "N10, C421, RPral/IO3, D6", "E04, E12.8, tab. 7.2, 7.3, 7.5")
    log("A6.2", "A6", "Dodany LED karniszowy G3 (G3a okno północne, G3b okno wschodnie): grupa A, 24 V z LZ1, kanał RPral/PWM2.CH5; C452 YDYp 3×2,5 „24 V DC” z RPral, mostek 24 V C453; Δu 1,0 % ≤ 3 %; KL3.k4 → PWM2.IN6, KL4.k2 → PWM2.IN7.",
        "G3a, G3b, C452, C453, KL3, KL4, RPral/PWM2", "E02, E12.8, rozdz. 5.4, tab. 7.2, 7.4, 7.5")
    # ======================= B — rozdzielnice (bez zmiany architektury)
    plan = {"RG-E": (1780, -6640, 2780, -6390), "RG-A": (2830, -6640, 3580, -6440), "GSU": (1830, -6640, 2130, -6580),
            "R-AUT": (140, -8130, 390, -7030), "SATEL": (140, -8700, 260, -8300), "RACK": (140, -9400, 740, -8800)}
    for bid, r in plan.items():
        b = B(spec, bid)
        b["plan_rect"] = list(r)
        b["xy"] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        b["rev2"] = True
        b["note"] = (b.get("note", "") + " • położenie wariantu rev1 skorygowane (E15.1) — lokalizacja niezatwierdzona [rev2]").strip(" •")
    gsu = B(spec, "GSU")
    gsu["under"] = "RG-E"
    gsu["h"] = "20–30 (pod RG-E)"
    for bid, dims, h, nt in (("R-AUT", "1100 × 1450 × 250 (2 pola × 24 mod.)", "40", "2 pola × 6 rzędów wg E14.3 + przedział LZ2"),
                             ("RPral", "900 × 2000 × 250 (szafa od posadzki)", "0", "1 pole × 11 rzędów wg E14.4 + LZ1 u dołu; ściana płd. 1.03 ma 960 mm"),
                             ("RP1", "1100 × 1300 × 120 (2 pola × 24 mod.)", "40", "2 pola × 6 rzędów wg E14.5 + LZ3")):
        b = B(spec, bid)
        b["dims"] = dims
        b["h"] = h
        b["rev2"] = True
        b["note"] = (b.get("note", "") + f" • obudowa wg E14 rev2: {nt} [rev2]").strip(" •")
    w10 = P(spec, "W10")
    touch(w10, xy=[4130.0, -6515.0], xy_raw="4130; -6515",
          note="Y skorygowane z −6630 (lico ściany); x 3880–4380 z odstępami 300 mm wg DTR (E15.1) [rev2]")
    touch(P(spec, "GN32"), xy=[155.0, -8500.0], xy_raw="155; -8500", note="Przeniesione spod RACK — pod obudową SATEL [rev2]")
    touch(P(spec, "MAN02"), xy=[155.0, -8215.0], xy_raw="155; -8215", note="Manipulator serwisowy w 1.14 — między R-AUT a SATEL, h 150 [rev2]")
    spec["pion"] = [2920.0, -8800.0]
    for bid, r in (("RPral", (11720, -8319, 12620, -8069)), ("RP1", (7420, -11052, 8520, -10932))):
        bb = B(spec, bid)
        bb["plan_rect"] = list(r)
        bb["xy"] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    for pid, xy in (("LS01", (2810.0, -7050.0)), ("CO01", (2400.0, -7085.0)), ("LS02", (11830.0, -7380.0)),
                    ("LS03", (9080.0, -11790.0))):
        p = P(spec, pid)
        touch(p, xy=list(xy), xy_raw=f"{int(xy[0])}; {int(xy[1])}")
        if pid in ("LS01", "CO01"):
            p["note"] = (p["note"] + " • rozsunięte LS01/CO01 na ścianie północnej 1.14 — położenie rozdzielacza wg IS do potwierdzenia (U2) [rev2]").strip(" •")
    for bid, xy in (("LS01", (2810.0, -7050.0)), ("LS02", (11830.0, -7380.0)), ("LS03", (9080.0, -11790.0))):
        b = B(spec, bid)
        b["xy"] = list(xy)
        b["rev2"] = True
    for bid in ("LZ-S", "LZ-J"):
        b = B(spec, bid)
        b["hold"] = True
        b["note"] = (b["note"] + " • repeater wymaga wentylacji i rewizji — do potwierdzenia przez inwestora [rev2]").strip(" •")
    spec["routes"] = json.loads(json.dumps(spec["routes"]))
    for r in spec["routes"]:
        if r["id"] == "T04":
            r["content"] = r["content"].replace("napędy N1–N4, N10, termostaty TS01–TS07",
                                                "napędy N1–N4 (N10 usunięty [rev2]), czujniki TS01–TS07 i TP, LED karnisza G3 (C452/C453) [rev2]")
        if r["id"] == "T05":
            r["content"] = r["content"].replace("TS08–TS10", "czujniki TS08–TS10 i TP")
        if r["id"] == "T02":
            r["path"] = r["path"].replace("(2858; −8727)", "(2920; −8800) [rev2]")
    log("B.1", "B", "Lokalizacja rozdzielnic niezatwierdzona — bez zmiany architektury i bez zamawiania obudów do decyzji. Nowe arkusze E15.1 (wariant rev1: RG-E i RG-A w garażu, R-AUT w 1.14) i E15.2 (wariant z koordynacji: jedna RG w 1.14, w garażu tylko W10 i BESS) — rzut 1:20 i elewacje ścian.",
        "RG-E, RG-A, R-AUT, RACK, SATEL, W10, BESS", "E15.1, E15.2")
    log("B.2", "B", "Usunięta kolizja na E02, E04, E06: RG-E przeniesiona ze strefy skrzydła drzwi garaż ↔ 1.14 na ścianę południową garażu (x 1780–2780), GSU pod RG-E (h 20–30 cm), RG-A x 2830–3580; obrysy w rzeczywistych wymiarach, opisy odsłonięte.",
        "RG-E, GSU, RG-A, R-AUT, SATEL, RACK", "E02, E04, E06, E08")
    log("B.3", "B", "W10: Y = −6630 leżało w licu ściany — punkt przeniesiony do garażu (4130; −6515), x 3880–4380 z odstępami 300 mm wg DTR. LS01 i CO01 rozsunięte (ściana północna 1.14: CO01 x 2400, LS01 x 2810); analogicznie LS02 i LS03 odsunięte od CO02/CO03.",
        "W10, LS01, CO01, LS02, LS03", "E04, E06, E07, E15")
    log("B.4", "B", "Oba warianty E15 rozwiązane bez kolizji: (1) garaż — GSU pod RG-E, W10 z odstępami 300/500 mm wg DTR, BESS na ścianie y −6040 (x 6500–7150), odboje parkingowe na y −5390 (strefy 1,0 m przed RG-E i W10 wolne); (2) 1.14 — R-AUT y −7030…−8130, MAN02 i zawór W7 wolne, SATEL y −8300…−8700 nad gniazdem GN32 (przeniesione spod RACK), RACK y −8800…−9400, przepust P04 dostępny; drzwi D1 w ścianie oddzielenia pożarowego samozamykające — strefa dostępu wolna przy zamkniętych drzwiach; wariant 2 — RG wolnostojąca 1100 × 2200 × 500 (2 pola × 13 rzędów) y −7030…−8130, W10 i BESS na ścianie południowej garażu.",
        "RG-E, GSU, RG-A, W10, BESS, R-AUT, SATEL, RACK, GN32, MAN02, W7, P04", "E15.1, E15.2, E02, E04, E06")
    log("B.5", "B", "Pion T02 przesunięty z (2858; −8727) — oś w obrysie zasobnika CWU — na (2920; −8800): 4 rury Ø75 w rzędzie przy ścianie południowej, w obrysie szachtu piętra (x 2770–3113), poza zasobnikiem (y ≥ −8744).",
        "PION, T02", "E02–E08, E15")
    # ======================= C, D — rysunki
    log("C.1", "C", "E14 przerysowane: jeden arkusz na rozdzielnicę (RG-E, RG-A, R-AUT, RPral, RP1), 1 rząd = 1 grupa w kolejności E10/E11 (wejście, B1, B2 za K-B2, N, automatyka SELV za przegrodą), tytuł rzędu po lewej, 20–30 % wolnych modułów na końcu rzędu, numery pozycji i tabela pozycji, szyna DIN pod aparatami, kolor ramki wg szyny (spójny z E10/E11).",
        "RG-E, RG-A, R-AUT, RPral, RP1", "E14.1–E14.5, E10, E11")
    log("C.2", "C", "Obudowy dobrane do E14 rev2 (1 rząd = 1 grupa, rezerwa ≥ 20 %): RG-E 1000 × 1650 × 250 (10 rzędów), RG-A 750 × 1100 × 200 (4), R-AUT 1100 × 1450 × 250 — 2 pola × 6 rzędów, RPral 900 × 2000 × 250 — szafa od posadzki 11 rzędów, RP1 1100 × 1300 × 120 — 2 pola × 6 rzędów; wariant 2: RG 1100 × 2200 × 500 (2 pola × 13 rzędów).",
        "RG-E, RG-A, R-AUT, RPral, RP1", "E14.1–E14.5, E15, rozdz. 2.2")
    log("D.1", "D", "Rzuty E02–E07: na rzucie tylko ID punktu (+ h, gdy niestandardowa) i krótki znacznik obwodu („Q01”); typ i ID kabla tylko na mostkach; usunięte adresy modułów (zostają w E12 i tab. 7.5).",
        "wszystkie punkty", "E02–E07")
    log("D.2", "D", "Do każdego rzutu dodana strona z wykazem punktów po pomieszczeniach: ID · opis · h · obwód · kabel (wzór: E02–E07 z koordynacji).",
        "—", "E02–E07 (strony 2…)")
    log("D.3", "D", "Wydruk monochromatyczny (pióra czarne i szare wg warstw), kolor tylko dla elementów [rev2]; tekst ≥ 2,5 mm na wydruku A2; strzałki zbiorcze „→ RPral · 6 kabli”.",
        "—", "E02–E07")
    log("D.4", "D", "E08 uzupełniony o karty pomieszczeń (punkt → kabel → zakończenie → obwód) w nowej numeracji; teksty w tabelach zawijane (tab. 7.6, E01, E04).",
        "—", "E08.2…, E01, rozdz. 7.6")
    # ======================= E — błędy rev1
    q02 = C(spec, "RG-Q02")
    q02["prot"] = "C20 3P"
    q02["rev2"] = True
    q21 = C(spec, "RG-Q21")
    q21["prot"] = "C25 3P"
    q21["rev2"] = True
    log("E.1", "E", "RG-Q02 (sauna, YDY 5×4): C25 → C20 3P (IB ≈ 14 A; In ≤ 0,8·Iz); zamknięte R4.", "RG-Q02", "E10.1, E10.3, E14.1, rozdz. 5.3")
    log("E.2", "E", "RG-Q21 (agregat, YKY 5×6): C32 → C25 3P (agregat 12–15 kVA, IB ≤ 22 A; In ≤ 0,8·Iz); zamknięte R5.", "RG-Q21", "E10.2, E14.1, rozdz. 5.3")
    d7 = P(spec, "DET07")
    touch(d7, room="1.02", desc="Czujka dymu optyczna 4-przewodowa z pamięcią alarmu — korytarz 1.02; uzasadnienie: droga ewakuacyjna strefy sypialnej parteru (dojście do 1.04, 1.05, 1.07) [rev2]",
          note="Do potwierdzenia przez inwestora (F); linia pożarowa 24 h Z47", hold=True)
    d8 = P(spec, "DET08")
    touch(d8, room="2.07", desc="Czujka ciepła klasy A2 4-przewodowa — magazynek / serwis 2.07; uzasadnienie: urządzenia AHU, RP1, transformator PDLC i wzmacniacz audio w pomieszczeniu bez stałego pobytu (czujka ciepła — mniej fałszywych alarmów od kurzu) [rev2]",
          note="Do potwierdzenia przez inwestora (F); linia pożarowa 24 h Z48", hold=True)
    log("E.3", "E", "DET07 (1.02, czujka dymu, droga ewakuacyjna strefy sypialnej) i DET08 (2.07, czujka ciepła A2, urządzenia techniczne) — uzupełnione pomieszczenie, typ i uzasadnienie; do potwierdzenia przez inwestora.",
        "DET07, DET08", "E06, E07, E13.2, tab. 7.6")
    touch(P(spec, "SAT01"), desc="Centrala INTEGRA 64 Plus z akumulatorem 17 Ah; integracja z HA wyłącznie przez ETHM-1 Plus (C305, LAN, VLAN 30); INT-RS Plus nie stosuje się [rev2]",
          note="Jeden wariant integracji: ETHM-1 Plus; C306 usunięty")
    log("E.4", "E", "SATEL: jeden wariant integracji — ETHM-1 Plus (C305); opis SAT01 bez INT-RS Plus, zgodny z kablami (C306 usunięty).", "SAT01, C305, C306", "E06, E13.2, tab. 7.6")
    log("E.5", "E", "Rozdz. 6.4 i E04: przewód napędów „YDYp 4×1,5 (L↑, L↓, N, PE)”.", "N1–N8", "E04, rozdz. 6.4")
    log("E.6", "E", "Ujednolicony spadek napięcia na WLZ: Δu = 0,37 % przy 32 A (25 m, 16 mm²) — ta sama wartość w rozdz. 5.3 i na E10.2.", "C308", "E10.2, rozdz. 5.3")
    rows = [c for c in spec["cables"] if c["id"] == "C257"]
    if len(rows) > 1:
        keep = rows[0]
        keep.update({"to": "BR01 + BR02", "len": "17", "room": "1.15"})
        spec["cables"] = [c for c in spec["cables"] if c["id"] != "C257" or c is keep]
    log("E.7", "E", "Tab. 7.2: C257 jako jeden wiersz „BR01 + BR02” (YTKSY 4×2×0,5, L = 17 m).", "C257", "tab. 7.2, Kable.csv")
    log("E.8", "E", "Usunięte nałożone teksty (E03 „CC336623”, E06 „CLSO”, E12.1 „IO2.DI12FR5Pre1z…”) — rozmieszczenie wszystkich opisów przez algorytm kolizji i kontrola automatyczna: brak nałożeń tekst/tekst i tekst/symbol na wszystkich arkuszach.",
        "—", "E03, E06, E12.1, wszystkie")
    # ======================= F — wstrzymane
    for pid in ("AGR", "GN22"):
        P(spec, pid)["hold"] = True
    furniture = re.compile(r"(nocne|przy łóżku|RTV|[Bb]lat|zabudow|szafk|sofie|za ekranem|Lodówka|Zmywarka|Piekarnik|Zamrażarka|półwysep|biurko|Biurko)")
    for p in spec["points"]:
        if p["layer"] in ("E-GNIAZDA", "E-OSW-STEROWANIE", "E-LAN") and furniture.search(p["desc"]) and re.fullmatch(r"\d+", p["h"] or ""):
            p["hold"] = True
    log("F.1", "F", "Wstrzymane — oznaczone „do potwierdzenia przez inwestora” (?): gniazdo agregatu AGR + QS-B2 (bypass serwisowy zostaje), czujki DET07 i DET08, repeatery LZ-S (szafka RTV 1.09) i LZ-J (pod schodami — wentylacja i rewizja), wysokość GN22 h 200 oraz punkty przy meblach (U11). Bez zmian: KL24 (salon), KL25 (kuchnia).",
        "AGR, QS-B2, DET07, DET08, LZ-S, LZ-J, GN22, punkty U11", "E02–E07, E10.2, E13.2, rozdz. 8.4")
    # aparatura 4.2 — łatki wierszy
    pat["apar"] = {
        "8": ("Zasilacze LED 24 V", "LZ1: 5 (w tym G3 [rev2]), LZ2: 2, LZ3: 4, LZ-S: 1 × 150 W, LZ-J: 1 × 150 W, lokalne grupy B: 15 × 20–60 W (LN bez zasilaczy [rev2])"),
        "14": ("Napęd karnisza 230 V", "3 (N4, N6, N8) [rev2: N10 usunięty]"),
        "28": ("Styczniki K-B2 (2), K-OK (1), K-ZN1…K-ZN3 (3) [rev2], przekaźniki pośrednie", "wg tabel 2.6–2.9"),
    }
    pat["apar_add"] = [("30", "Oprawy nocne ścienne dopuszkowe 230 V [rev2]", "11 (LN01–LN05, KN-P1, KN-P2, KN1a/b, KN2a/b)",
                        "Puszka Ø60, 1–3 W, 2700 K, z wyjścia DO", "Kanlux / LEDIX / Hager — oprawa schodowa dopuszkowa")]
    apply_u1(spec)
    return spec


# ---------------------------------------------------------------------------- uwagi inwestora 2026-12-09
U1_SEK = "Uwagi inwestora 2026-12-09"


def newp(spec, **kw):
    p = {"layer": "", "id": "", "room": "", "desc": "", "h": "", "xy": None, "xy_raw": "—", "board": "", "ctrl": "",
         "circuit": "", "cable": "", "type": "", "from": "", "len": "", "grp": "—", "status": "nowy", "note": "—",
         "extra_cables": [], "rev2": True, "hold": False}
    p.update(kw)
    if p["xy"]:
        p["xy_raw"] = f"{int(p['xy'][0])}; {int(p['xy'][1])}"
    assert not [q for q in spec["points"] if q["id"] == p["id"]], p["id"]
    spec["points"].append(p)
    return p


def newc(spec, **kw):
    assert not K(spec, kw["id"]), kw["id"]
    spec["cables"].append(kw)


def apply_u1(spec):
    """Pom. 1.14: kolektor sond pionowych PC i przyłącze wody w „mokrej” wnęce w narożniku płd.-wsch. (E15)."""
    # przyłącze wody: ze ściany zachodniej (między R-AUT a SATEL) do wnęki w narożniku płd.-wsch.
    w7 = P(spec, "W7")
    touch(w7, xy=[2250.0, -9300.0], xy_raw="2250; -9300", h="130",
          desc="Zawór główny wody z napędem 12 V DC (2 krańcówki) — w zestawie wodomierzowym przyłącza wody, wnęka w narożniku płd.-wsch. [rev2]",
          note="Przyłącze wody przeniesione ze ściany zachodniej (między R-AUT a SATEL) do wnęki w narożniku płd.-wsch.; zamyka się sprzętowo: ZA01–ZA08 → SATEL → OUT; działa bez HA i bez sieci")
    for c in K(spec, "C120"):
        c["len"] = "7"
    newp(spec, layer="E-HVAC", id="WM", room="1.14", h="55", xy=[2250.0, -9000.0], board="RG", ctrl="IO3.DI01",
         desc="Wodomierz główny z nadajnikiem impulsów — zestaw wodomierzowy przyłącza wody, wnęka w narożniku płd.-wsch. [rev2]",
         circuit="— (SELV 24 V z PS24)", cable="C454", type="YTKSY 2×2×0,8", **{"from": "RG"}, len="12",
         note="Nadajnik impulsów wg typu wodomierza dostawcy wody; kabel do RG-A, moduł IO3")
    newc(spec, id="C454", type="YTKSY 2×2×0,8", **{"from": "RG"}, to="WM", room="1.14", len="12", circuit="— (SELV 24 V z PS24)")
    io_edit(spec, "RG", "RG/IO3", remove=("DI01",), add=("DI01 WM wodomierz (impuls)",))
    dol = P(spec, "DOL")
    touch(dol, xy=[2250.0, -8950.0], xy_raw="2250; -8950",
          desc="Elektrozawór dolewki wody do deszczówki 24 V AC (NC) w 1.14 — na odgałęzieniu ogrodowym za W7, wnęka w narożniku płd.-wsch. [rev2]")
    for c in K(spec, "C334"):
        c["len"] = "11"
    newp(spec, layer="E-SATEL", id="ZA08", room="1.14", h="posadzka", xy=[2000.0, -9250.0], board="SATEL", ctrl="Z41",
         desc="Czujnik zalania, przyłącze wody i kolektor sond; sygnał do odcięcia wody.",
         circuit="— (SATEL)", cable="C455", type="YTDY 6×0,5", **{"from": "SATEL"}, len="7",
         note="Zalanie → SATEL → W7 zamknięcie (sprzętowo)")
    newc(spec, id="C455", type="YTDY 6×0,5", **{"from": "SATEL"}, to="ZA08", room="1.14", len="7", circuit="— (SATEL)")
    log("U1.1", U1_SEK, "Kolektor sond pionowych pompy ciepła (dolne źródło bez studni rozdzielaczowej w ogrodzie): 3 sondy → 6 rur PE 40 wprowadzonych do pom. 1.14 "
        "przepustami szczelnymi w posadzce pod kolektorem; kolektor 3 pętle na ścianie płd. x 1380–1980, h 350–900, nad nim naczynie wzbiorcze, zawór bezpieczeństwa i zestaw napełniania (h 1200–1850); "
        "rury solanki do PC pod stropem (izolacja paroszczelna), ≥ 1 m od rozdzielnic i RACK; strefa 70 cm wolna; pas ściany x 740–1340 wolny na skrzydło drzwi RACK.",
        "SOL (obrys rezerwowy, wg IS)", "E15.1, E15.2")
    log("U1.2", U1_SEK, "Przyłącze wody z zaworem głównym w pom. 1.14 przeniesione ze ściany zachodniej (między R-AUT a SATEL) na ścianę wschodnią wnęki w narożniku płd.-wsch.: "
        "zawór główny, wodomierz WM z nadajnikiem impulsów (→ RG/IO3.DI01, C454 — wcześniej przydział bez kabla), filtr, reduktor, zawór W7 (h 130, C120 L = 7 m), "
        "odgałęzienie ogrodowe z elektrozaworem DOL (C334 L = 11 m); woda nie przechodzi nad ani obok obudów elektrycznych.",
        "W7, WM, C454, DOL, C120, C334, RG/IO3", "E15.1, E15.2, E04, E06, E01, E12.4, tab. 7.2, 7.5, 7.6")
    # drzwi zewnętrzne 1.14 zlikwidowane — kontaktron KT12 zbędny
    kt12 = P(spec, "KT12")
    spec["points"].remove(kt12)
    spec["cables"] = [c for c in spec["cables"] if c["id"] != "C247"]
    spec["removed_cables"].append({"Kabel": "C247", "Powód": "kontaktron KT12 usunięty — drzwi zewnętrzne 1.14 zlikwidowane (uwagi inwestora 2026-12-09) [rev2]"})
    log("U1.3", U1_SEK, "Drzwi zewnętrzne z pom. 1.14 zlikwidowane (decyzja inwestora) — otwór zamurowany: ściana zewnętrzna ciągła, wejście do 1.14 tylko z garażu przez D1 "
        "(zalecane skrzydło 90 cm — transport PC i zasobnika); usunięty kontaktron KT12 (linia Z12 wolna) i kabel C247. Zmiana elewacji do zakwalifikowania przez autora PB (uzgodnienie U13).",
        "otwór drzwi 1.14, KT12, C247, D1", "E01, E02, E04, E06, E08, E13.2, E15.1, E15.2, tab. 7.2, 7.6")
    log("U1.4", U1_SEK, "Czujnik zalania ZA08 (linia SATEL Z41, C455 YTDY 6×0,5) na posadzce wnęki — przyłącze wody i kolektor sond; zalanie zamyka W7 sprzętowo (ZA01–ZA08).",
        "ZA08, C455", "E06, E13.2, E12.2, E15.1, E15.2, tab. 7.6")


def main():
    spec = load_base()
    spec = apply(spec)
    spec["changes"] = CHANGES
    OUT.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
    n2 = sum(1 for p in spec["points"] if p["rev2"])
    print("punkty:", len(spec["points"]), "zmienione/nowe [rev2]:", n2, "| kable:", len(spec["cables"]),
          "| obwody:", len(spec["circuits"]), "| pozycje rejestru:", len(CHANGES), "| wstrzymane:", sum(p["hold"] for p in spec["points"]))


if __name__ == "__main__":
    main()
