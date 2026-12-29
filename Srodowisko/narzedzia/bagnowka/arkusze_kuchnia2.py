# -*- coding: utf-8 -*-
"""Arkusze pilotażu kuchni 1.11 (A2), część 2: K-08 elektryka, K-09 oświetlenie i sufit, K-10 wod-kan i wentylacja, K-11 schemat podłączeń, K-12 detale, K-13 warianty, K-14 zestawienia."""
import math
import re

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union

from . import kontrola, rzuty as R, warianty
from .arkusze_inst import KOLOR, _punkty, _z
from .arkusze_kuchnia import BR, OKNO, PRAWA, X0, _przek, ark, cm, plan, przekroj_k, rodzaj_modelu, uwagi
from .cad import num, zawin
from .oswietlenie import Oswietlenie

POM = "1.11"


ZAKRES_P2 = ("1.11", "1.13")
IDS_110 = ("GN17", "GN82", "ZA04", "HA1-R", "KL10", "RB-ZW", "RB-K")            # punkty 1.10 należące do zabudowy schodów


def w_zakresie(p):
    return p["pom"] in ZAKRES_P2 or p["id"] in IDS_110


def wiersze_podlaczen(m):
    """Pełne powiązanie każdego punktu: obwód, rozdzielnica, zabezpieczenie, przewód, kabel, wysokość, moduł, adres, funkcja, sposób podłączenia."""
    pod, ob = m.inst["podlaczenia"], {c["id"]: c for c in m.inst["obwody"]}
    out = []

    def dodaj(i, rodz, funkcja, h, rozdz, obw, przewod, kabel, dl, od, ster, podl):
        c = ob.get(obw)
        zab = f"{c['prot']}" + (f" + {c['rcd'].split(' (')[0]}" if c and not c["rcd"].startswith("RCBO") else " (30 mA)") if c else "SELV" if "SELV" in str(obw) or "24 V" in str(obw) else "centrala SATEL" if "SATEL" in str(obw) else "—"
        faza = c["phase"] if c else "—"
        out.append(dict(id=i, rodz=rodz, funkcja=funkcja, h=h, rozdz=rozdz, obw=obw if c else "—", faza=faza, zab=zab, przewod=przewod, kabel=kabel, dl=dl, od=od, ster=ster or "—", podl=podl))
    for p in m.inst["punkty"]:
        if not w_zakresie(p):
            continue
        q = pod.get(p["id"], {})
        h = {"sufit": "sufit", "posadzka": "podł."}.get(p.get("mont"), f"{p['z'] / 10:.0f}")
        dodaj(p["id"], p["br"], q.get("funkcja", p["opis"]), h, p["rozdz"], p["obwod"], p["przewod"], p["kabel"], p["dl_m"], p["od"], p["ster"], q.get("podl", "—"))
    for o in m.inst["oprawy"] + m.inst["led"]:
        if not w_zakresie(o):
            continue
        q = pod.get(o["id"], {})
        h = "sufit" if o.get("z", 0) >= 2790 else f"{o.get('z', 910) / 10:.0f}" if o["id"] != "Ku5" else "91–220"
        dodaj(o["id"], "oświetlenie", (m.kat[o["typ"]]["nazwa"].split(",")[0] if "typ" in o else "profil LED 24 V") + f", {o.get('lm', str(o.get('lm_m')) + '/m')} lm, {o['cct'].split('(')[0].strip()}", h, "R-AUT", o["obwod"], q.get("przewod", "—"), q.get("kabel", "—"), q.get("dl_m", "—"), q.get("od", "—"), o["ster"], q.get("podl", "—"))
    for i in ("TP05", "KN-1.11", "W-OK"):                                         # KN-1.11 i W-OK usunięte w P-324 (okap pochłaniacz)
        if i not in pod:
            continue
        q = pod[i]
        dodaj(i, "hvac" if i == "TP05" else "wentylacja", q["funkcja"], {"KN": "245", "TP": "podł.", "W-": "dach"}[i[:2]], q["rozdz"], q["obwod"], q["przewod"], q["kabel"], q["dl_m"], q["od"], q["ster"], q["podl"])
    return out


# ================================================================= K-08 elektryka
def k08(m):
    s = 25
    r = ark("K-08", "Instalacja elektryczna kuchni — punkty i powiązania", "h — oś puszki od posadzki gotowej [cm]; baza PW rev2 + zmiany E4B, E5 i pilotażu P1 (kable „nowy” = propozycja do rev3)", "Elektryka", "1:25", m)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=("DEK-",), pom=(3905, -11000))
    el = [p for p in m.inst["punkty"] if p["pom"] == POM and p.get("mont") != "sufit"]
    px = _punkty(r, m, el, s)
    poz = {p["id"]: p for p in m.inst["punkty"]}
    prz = unary_union([m.obrys_scian(), m.el("B-KC").ob.obrys("z"), m.el("K-LOD").ob.obrys("z")])
    kier = {"GN23": [0], "W4": [0], "GN22": [0], "GN20": [0], "GN19": [0, 340], "GN80": [0, 20], "GN24": [270, 285], "GN21": [270], "GN18": [270], "GN25": [0, 20, 340], "KL25": [270, 290], "PN4": [300, 320, 340], "TS10": [90, 60], "ZA05": [0, 330], "KT10": [200, 210, 190], "KT11": [270, 250]}
    for p in el:
        ob = p["obwod"].replace("RA-", "") if p["obwod"].startswith("RA") else {"SATEL": "SATEL"}.get(p["rozdz"], "SELV")
        nowy = "*" if "pilotaż" in p["zrodlo"] else ""
        r.opis([p["id"] + nowy, ("podłoga" if p.get("mont") == "posadzka" else f"h {p['z'] / 10:.0f}") + f" • {ob}"], px[p["id"]], s, 1.8, KOLOR[p["br"]], 4.2, None, kier=kier.get(p["id"]), maxr=60)
    W = r.wymiary
    W([-13185, -12890, -12270, -11280, -10970, -9870, -9800, -8975], 1760, s, "y", 2160)
    W([2635, 3170, 3561, 4261, 5710, 6160, 6320], -8350, s, "x", -8840)
    W([-13185, -12700, -10755], 6480, s, "y", 5560, strona=-1)
    W([-13185, -12830, -12270], 1560, s, "y", 2160)
    R.sym_prost(r, (2635, -12830), 90, s, "KN", "S-WENTYLACJA", 4.4, 2.4)
    r.opis(["KN-1.11*", "h 245 • Q25"], (2560, -12830), s, 1.8, "S-WENTYLACJA", 4.4, None, kier=[0, 340, 320], maxr=60)
    tp = m.inst["podlaczenia"]["TP05"]["xy"]
    R.sym_okrag(r, tp, s, "T", "T-AUTOMATYKA", 1.7, 1.8)
    r.opis(["TP05", "w posadzce"], tp, s, 1.8, "T-AUTOMATYKA", 3.0, None, kier=[270, 250, 290])
    for a, b in (("GN23", "GN80"), ("GN24", "GN25")):
        pa, pb = poz[a]["xy"], poz[b]["xy"]
        pk = [(2608, pa[1]), (2608, pb[1])] if b == "GN80" else [pa, (3230, -8990), (3230, -9900), (5140, -9900), (5140, -12700), pb]
        r.m.add_lwpolyline(pk, dxfattribs={"layer": "E-TRASA"})
    r.tekst("trasa Q24 pod posadzką do KC", (4180, -9960), 1.8, s, "MC", "E-OPIS", tlo=True)
    r.tekst("R-AUT (1.14) — zasilanie z góry", (1400, -7850), 1.9, s, "ML", "E-OPIS", gr=True)
    r.polnoc(36, 66, 5)
    r.podzialka(56, 62, 25, 3)
    y = R.legenda(r, 24, 52, ["S-GN1", "S-GN2", "S-GN1-IP44", "S-3F"], krok=5.6, tytul="")
    R.legenda(r, 92, 52, ["S-KL1", "S-PN", "S-T", "S-KT"], krok=5.6, tytul="")
    R.legenda(r, 160, 52, ["S-ZALANIE"], krok=5.6, tytul="")
    r.pt("* położenie lub funkcja zmienione w pilotażu", 165, 40.5, 1.9)
    r.pt("KN — nawiew kompensacyjny z siłownikiem", 165, 35, 1.9)
    w = [q for q in wiersze_podlaczen(m) if q["rodz"] != "oświetlenie"]
    # skrót do tabeli: jedna linia na punkt, dane pełne w Zestawienia/podlaczenia_kuchnia.csv
    wi = [[q["id"], q["funkcja"], q["h"], f"{q['rozdz']} {q['obw'].replace('RA-', '')}" if q["obw"] != "—" else q["rozdz"], q["faza"], q["zab"], q["przewod"], q["kabel"], str(q["dl"]), q["ster"].replace("wzmacniacz strefowy ", ""), q["podl"]] for q in w]
    y = r.tabela(X0, 386, [("ID", 13), ("Funkcja", 55), ("h", 11), ("Rozdz., obwód", 20), ("Faza", 10), ("Zabezpieczenie", 25), ("Przewód", 24), ("Kabel", 18), ("m", 7), ("Moduł, adres", 41), ("Sposób podłączenia", PRAWA - 224)], wi, 1.9, .85, "POWIĄZANIA PUNKTÓW (oświetlenie — K-09)")
    uwagi(r, X0, y - 3, PRAWA - 4, ["1. Obwody gniazd i światła za RCD 30 mA. Płyta: projekt 7,4 kW 3F; model wzorcowy 4,6 kW — zapas.",
                              "2. GN22 i wentylator okapu przez stycznik K-OK (blokada przy rozgrzanym kominku).",
                              "3. GN19, GN20, GN21 i W4 są za wysuwanymi szufladami lub drzwiami — dostęp bez demontażu zabudowy. GN18 w nadstawce nad lodówką. GN22 za zdejmowaną osłoną komina.",
                              "4. Trasa Q24 do półwyspu pod posadzką w rurze Ø28 — ułożyć przed wylewką, poza pętlami ogrzewania. Pozostałe trasy w ścianach strefami poziomymi h 30 i pionami od osprzętu.",
                              "5. Liczba w symbolu — liczba gniazd lub klawiszy. Rysunek koordynacyjny; projekt podpisuje osoba z uprawnieniami."], 2.0)
    return r


# ================================================================= K-09 oświetlenie i sufit
def k09(m):
    s = 25
    r = ark("K-09", "Oświetlenie kuchni i urządzenia sufitowe", "Sufit w odbiciu nad układem mebli; oprawy w osiach szafek i półwyspu (standard E4B); izoluksy na +0,75 — scena pełna; bez sufitów podwieszanych", "Oświetlenie", "1:25", m)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=("DEK-", "OSW-"), pom=(3905, -12300))
    o = Oswietlenie(m)
    sc = "Pełne (Goście / sprzątanie)"
    okno = box(*OKNO)
    for lv, seg in o.izoluksy(sc, poziomy=(200, 300, 500)):
        g = LineString(seg).intersection(m.pom["1.11"])
        r.linie(g, "O-IZOLUKSY")
        L = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "LineString" and q.length > 900]
        if L:
            p = max(L, key=lambda q: q.length).interpolate(.5, normalized=True)
            r.tekst(f"{lv:.0f}", (p.x, p.y), 1.8, s, "MC", "O-IZOLUKSY", tlo=True)
    for l in m.inst["led"]:
        if l["pom"] == POM:
            for a, b in l["linie"]:
                r.linia(a, b, "O-LED")
    # obrys szafek pod sufitem i okapu
    for i in ("KK-1", "KB-1", "KB-2", "KW-1", "K-OKAP"):
        g = unary_union([c.sylwetka("z") for c in m.el(i).czesci if c.V[:, 2].max() > 2500]).envelope
        r.linie(g.boundary, "A-NAD", lineweight=30)
    op = [q for q in m.inst["oprawy"] if q["pom"] == POM]
    for q in op:
        R.sym_oprawa(r, q, s)
    we = [w for w in m.inst["wentylacja"] if w["pom"] == POM and w["typ"] != "TE-KN-160"]
    for w in we:
        R.sym_went(r, w["xy"], s, w["rodzaj"])
    suf = [p for p in m.inst["punkty"] if p["pom"] == POM and p.get("mont") == "sufit"]
    for p in suf:
        R.punkt(r, m, p, s)
    prz = unary_union([m.obrys_scian()])
    for q in op:
        r.opis([q["id"] + ("*" if q.get("zrodlo") == "pilotaż P1" else ""), f"{q['lm']} lm" + (f", {q['rozsyl']}°" if q.get("rozsyl") else ""), f"({num(q['xy'][0])}; {num(q['xy'][1])})".replace("-", "−")], q["xy"], s, 1.8, "O-OPRAWA", 3.0, prz, kier=[0] if q["id"].startswith("Ku1") else [0, 90, 270, 180] if q["id"] != "Ku2" else [0])
    for w in we:
        r.opis([w["id"], f"wywiew {w['q']} m³/h"], w["xy"], s, 1.8, "S-WENTYLACJA", 3.2, prz, kier=[0, 270])
    for p in suf:
        r.opis([p["id"], {"TT-CZUJKA-SUF": "czujka ciepła", "TT-GLOSNIK-200": "głośnik"}.get(p["typ"], "")], p["xy"], s, 1.8, {"TT-CZUJKA-SUF": "T-SSWIN"}.get(p["typ"], "T-LAN"), 3.0, prz, kier=[0, 90, 270])
    for i, t, p, k in (("Ku3", "LED cokołu", (3261, -12700), [0]), ("Ku5", "LED witryny", (5400, -12850), [45, 20, 60]), ("Ku6*", "LED niszy kawowej", (3100, -9440), [270, 290, 300])):
        r.opis([i, t], p, s, 1.8, "O-OPRAWA", 4.0, None, kier=k)
    W = r.wymiary
    W([-13185, -12870, -11670, -10970, -10270, -9600, -8975], 2300, s, "y")
    W([2635, 3000, 4200, 5058, 5700], -13450, s, "x")
    W([-13185, -12605, -11005, -10800, -10070, -9615], 6350, s, "y", strona=-1)
    r.polnoc(36, 66, 5)
    r.podzialka(56, 62, 25, 3)
    R.legenda(r, 24, 52, ["S-DL", "S-DL-W", "S-WYWIEW"], krok=5.6, tytul="")
    R.legenda(r, 92, 52, ["S-DYM", "S-GL"], krok=5.6, tytul="")
    for t, w, yy in (("profil LED", "O-LED", 35.6), ("izoluksy [lx]", "O-IZOLUKSY", 30)):
        r.p.add_line((93, yy + 1), (101, yy + 1), dxfattribs={"layer": w})
        r.pt(t, 104, yy, 2.0)
    r.pt("* zmiana pilotażu; współrzędne w cm od osi 1/A", 165, 40.6, 1.9)
    # tabele
    wi = [[q["id"], q["funkcja"], q["h"], q["obw"], q["zab"], q["przewod"], q["kabel"], str(q["dl"]), q["od"], q["ster"], q["podl"]] for q in wiersze_podlaczen(m) if q["rodz"] == "oświetlenie"]
    y = r.tabela(X0, 386, [("ID", 11), ("Oprawa", 62), ("h", 14), ("Obwód", 15), ("Zabezp.", 18), ("Przewód", 28), ("Kabel", 20), ("m", 7), ("Z", 12), ("Sterowanie", 34), ("Podłączenie", PRAWA - 221)], wi, 1.9, .9, "OPRAWY I ICH PODŁĄCZENIE")
    st = {n: o.strefy(n) for n in (sc, "Gotowanie", "Kolacja")}
    f = lambda q: f"{q['Em']} / {q['U0']:.2f}".replace(".", ",") + ("" if q["ok"] is None else "  OK" if q["ok"] else "  za mało")
    wi = [[a["strefa"], cm(a["z"], 0), f"{a['cel'][0]} / {a['cel'][1]}".replace(".", ",") if a["cel"] else "—", f(a), f(b), f(c)] for a, b, c in zip(*st.values()) if a["pom"] == POM]
    y1 = r.tabela(X0, y - 4, [("Strefa", 62), ("h", 8), ("Cel Em / U0", 24), ("Pełne", 26), ("Gotowanie", 26), ("Kolacja", 26)], wi, 2.0, 1.0, "OBLICZENIA [lx / —]   MF 0,8; ρ 0,5")
    sceny = list(m.inst["sceny"])
    ob = [q["id"] for q in op] + ["Ku3", "Ku5", "Ku6"]
    wi, wid = [], set()
    for g in ob:
        w = [f"{round(m.inst['sceny'][n].get(g, 1.0) * 100)}" for n in sceny]
        k = g if g[-1].isdigit() else g[:-1]
        if k not in wid:
            wid.add(k)
            wi.append([k] + w)
    y2 = r.tabela(X0 + 178, y - 4, [("Grupa", 18)] + [(n.split(" (")[0], 28) for n in sceny], wi, 2.0, 1.0, "SCENY [% strumienia]")
    uwagi(r, X0, min(y1, y2) - 3, PRAWA - 4, [
        "1. Ku1a…e: oś 36,5 cm od ściany, rytm ok. 70 cm, rozsył 36° — światło pada przed osobą pracującą, bez cienia na blacie. Nad płytą nie ma oprawy: świeci okap 2 × 250 lm.",
        "2. Ku1e przesunięta na y −9,60, bo poprzednie miejsce wypada nad szafką kącika (P-35). Niszę kawową oświetla Ku6 (P-30).",
        "3. Ku2: spód +1,71, 80 cm nad blatem — nie zasłania twarzy siedzących i stojących po obu stronach.",
        "4. Odstępy: oprawa – czujka ≥ 50 cm, oprawa – wywiew ≥ 40 cm, czujka – wywiew ≥ 50 cm; sprawdzone automatycznie bez uwag.",
        "5. Czujka w kuchni reaguje na ciepło (A2R), nie na dym — nie wywoła alarmu przy gotowaniu. Puszki wtapiane w strop wg tego arkusza, przed betonowaniem."], 2.1, odst=1.2)
    return r


# ================================================================= K-10 wod-kan i wentylacja
def k10(m):
    s = 25
    r = ark("K-10", "Koordynacja wod-kan i wentylacji", "Podejścia, przewody w szafkach, okap z kompensacją i wywiew ogólny; baza: Projekt sanitarny wyd. 0 + pilotaż P1", "Instalacje sanitarne", "1:25", m)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=("DEK-", "MEB-"), pom=(3905, -11500))
    for p in m.inst["wodkan"]:
        if p["pom"] == POM:
            R.sym_okrag(r, (p["xy"][0] + 45, p["xy"][1]), s, {"ZW": "Z", "CW": "C", "K": "K"}[p["medium"]], "S-WODKAN", 1.6, 1.4)
    g = m.el("K-FILTR").ob.obrys("z")
    r.linie(g.boundary, "S-WODKAN")
    r.wypelnij(Point(2870, -12270).buffer(75), (222, 232, 244))
    r.m.add_circle((2870, -12270), 75, dxfattribs={"layer": "S-WENTYLACJA"})
    r.m.add_circle((2870, -12270), 110, dxfattribs={"layer": "S-WENTYLACJA", "linetype": "KRESKOWA"})
    R.sym_went(r, (4200, -10800), s, "wywiew")
    r.m.add_lwpolyline([(2630, -12750), (2160, -12750), (2160, -12910), (2630, -12910)], close=True, dxfattribs={"layer": "S-WENTYLACJA"})
    r.linia((2000, -12830), (2610, -12830), "S-WENTYLACJA")
    r.lam([(2520, -12790), (2610, -12830), (2520, -12870)], "S-WENTYLACJA")
    for t, p, w, k in ((["okap: kanał Ø150 (x 2,87)", "przepust Ø220 w stropie (x 2,87)", "na poddaszu oś x 2,91"], (2910, -12270), "S-WENTYLACJA", [0]), (["W-1.11", "wywiew 110 m³/h"], (4200, -10800), "S-WENTYLACJA", [0, 20]), (["KN-1.11 Ø160", "h 245"], (2400, -12910), "S-WENTYLACJA", [250, 270, 290, 240]),
                       (["Z1: ZW, CW h 50", "K DN 50 h 45"], (2700, -10970), "S-WODKAN", [0]), (["filtr RO", "KA-6"], (2890, -9802), "S-WODKAN", [0]), (["zmywarka"], (2960, -10270), "S-WODKAN", [0])):
        r.opis(t, p, s, 1.8, w, 5, None, kier=k, maxr=60)
    W = r.wymiary
    W([-13185, -12830, -12270, -11070, -10970, -10870, -9800, -8975], 1900, s, "y", 2160)
    W([-13185, -10800, -8975], 5900, s, "y", strona=-1)
    W([2635, 4200, 5558], -13380, s, "x")
    r.polnoc(36, 66, 5)
    r.podzialka(56, 62, 25, 3)
    # widok A z przewodami (1:25)
    D = (20000, 0)
    w = R.Widok(m, (2640, -13185), 90, 4210, 760, z=(0, 2800))
    for e in m.elementy:
        if e.id in ("K-FILTR", "K-SYFON"):
            for q in e.czesci:
                q._w, q.widok = q.widok, True
    org = w.zbierz
    w.zbierz = lambda bez=(), tylko=None: [q for q in org(bez, tylko) if not (q.nazwa == "front" and q.el.id in ("KA-4", "KA-5", "KA-6")) and "uchwyt krawędziowy" not in q.nazwa and q.el.grupa != "oswietlenie"]
    w.rysuj(r, D, s, bez=("K-CZAJNIK", "K-EKSPRES", "K-KUBKI", "K-DESKA", "K-ZIOLA", "K-SORT", "KK-1", "KK-P1"), kolory=False, war=lambda c: "A-STOLARKA" if c.el is None or not c.el.id.startswith(("K-FILTR", "K-SYFON", "Z1")) else "S-WODKAN")
    for q in (e for e in m.elementy if e.id in ("K-FILTR", "K-SYFON")):
        for c in q.czesci:
            c.widok = c._w
    P = lambda y, z: (D[0] + y + 13185, z)
    rury = [("ZW 3/8″: zawór → bateria", (0, 90, 200), [(-11070, 500), (-11070, 560), (-10985, 620), (-10985, 900)]), ("CW 3/8″: zawór → bateria", (200, 30, 30), [(-10870, 500), (-10870, 560), (-10955, 620), (-10955, 900)]),
            ("ZW do zmywarki 3/4″", (0, 90, 200), [(-11070, 470), (-11070, 150), (-10270, 150), (-10270, 220)]), ("ZW 1/4″ do filtra RO", (60, 150, 230), [(-11050, 470), (-11050, 190), (-9850, 190), (-9850, 240)]),
            ("woda filtrowana 1/4″ → bateria", (0, 160, 160), [(-9770, 500), (-9770, 640), (-10560, 640), (-10560, 840), (-10975, 840)]), ("odpływ DN 50", (120, 90, 50), [(-10970, 450), (-10970, 60)]), ("odpływ zmywarki do syfonu", (150, 120, 80), [(-10350, 220), (-10350, 560), (-10880, 560), (-10940, 540)])]
    for n, c, pk in rury:
        e = r.m.add_lwpolyline([P(*a) for a in pk], dxfattribs={"layer": "S-WODKAN", "lineweight": 50})
        e.rgb = c
    e = r.m.add_lwpolyline([P(-12345, 1640), P(-12345, 2800)], dxfattribs={"layer": "S-WENTYLACJA", "lineweight": 35})
    e = r.m.add_lwpolyline([P(-12195, 1640), P(-12195, 2800)], dxfattribs={"layer": "S-WENTYLACJA", "lineweight": 35})
    r.m.add_circle(P(-12830, 2450), 80, dxfattribs={"layer": "S-WENTYLACJA"})
    r.tekst("Ø150", P(-12270, 2300), 1.8, s, "MC", "S-WENTYLACJA", tlo=True)
    r.tekst("KN Ø160", P(-12830, 2280), 1.8, s, "MC", "S-WENTYLACJA")
    r.linia(P(-13185, 0), P(-8975, 0), "A-SCIANA-PRZEKROJ")
    r.wymiary([0, 450, 500, 910, 1560, 2450, 2800], D[0] - 150, s, "y", D[0])
    r.wymiary([D[0] + v + 13185 for v in (-13185, -12830, -12270, -11070, -10970, -10870, -9800, -8975)], -180, s, "x", -10)
    r.pt("Widok A — przewody w szafkach (fronty KA-4…KA-6 zdjęte)   1:25", X0, 384, 2.5, gr=True)
    r.rzutnia(X0, 252, 186, 128, (D[0] + 2050, 1290), s)
    xx, yy = X0 + 192, 374
    for n, c, _ in rury:
        e = r.p.add_line((xx, yy), (xx + 9, yy), dxfattribs={"layer": "S-WODKAN", "lineweight": 50})
        e.rgb = c
        r.pt(n, xx + 12, yy - .9, 1.9)
        yy -= 5
    uwagi(r, xx, yy - 2, 578 - xx, ["Wszystkie złącza w zasięgu po wysunięciu frontu KA-4 i otwarciu KA-6; kosze wyjmuje się bez narzędzi.", "Przewody filtra i zmywarki przechodzą za korpusami (2,5 cm) przez otwory Ø60 w bokach szafek, tuleje z zaślepką.",
                                    "Czujnik zalania ZA05 na posadzce za cokołem KA-4; sygnał zamyka główny zawór wody."], 1.9, tytul="DOSTĘP SERWISOWY")
    wi = [["Z1-ZW", "zlew, filtr RO, zmywarka", "ZW 16×2, zawór kątowy z odejściem", "(263,5; −1107)", "50", "PW IS, E5"], ["Z1-CW", "zlew", "CW 16×2, zawór kątowy", "(263,5; −1087)", "50", "PW IS, E5"], ["Z1-K", "zlew, zmywarka, odrzut RO", "PP DN 50, syfon płaski z 2 króćcami", "(263,5; −1097)", "45", "PW IS, E5"],
          ["W-1.11", "wywiew ogólny", "anemostat Ø125, 110 m³/h", "(420; −1080)", "280", "PW IS"], ["OKAP", "wyciąg znad płyty", "Ø150 w kominie okapu → Ø200 na poddaszu → wentylator dachowy 400–600 m³/h", "(287; −1227)", "156–280", "PW IS zm., P-34"],
          ["KN-1.11", "nawiew kompensacyjny", "Ø160 z przepustnicą, kratka zewn. z siatką, tłumik, izolacja 50 mm", "(263,5; −1283)", "245", "P-33"]]
    y = r.tabela(X0, 246, [("ID", 16), ("Służy do", 44), ("Wykonanie", 126), ("Położenie osi [cm]", 34), ("h [cm]", 18), ("Źródło", PRAWA - 238)], wi, 2.0, 1.1, "PODEJŚCIA I URZĄDZENIA")
    wi = [["okap – kominek", "stycznik K-OK odcina okap i wentylator, gdy czopuch kominka ma > 60 °C (TK01, sprzętowo)", "podciśnienie mogłoby cofnąć spaliny"], ["okap – kompensacja", "KN-1.11 otwiera się, gdy wentylator pobiera prąd (przekaźnik PP-OK w R-AUT, próg 0,15 A); zamyka sprężyna", "500 m³/h wyciągu bez dopływu zatrzymałoby okap i rozregulowało rekuperację"],
          ["okap – rekuperacja", "okap nie łączy się z instalacją wentylacji mechanicznej", "tłuszcz w kanałach i wymienniku"], ["KN – czerpnia", "dolna krawędź +2,37 nad posadzką, ok. 2,4 m nad terenem", "WT 2026 § 151 ust. 3: ≥ 2 m nad terenem"], ["KN – płyta, O1", "56 cm od osi płyty, nad strefą pary; nawiew zimnego powietrza nad głową", "zimą dopływ tylko w czasie gotowania"],
          ["zlew – gniazda", "GN20 IP44 31 cm od podejść; GN19 nad filtrem, h 72", "zalanie nie sięga gniazda"]]
    y = r.tabela(X0, y - 4, [("Powiązanie", 36), ("Rozwiązanie", 160), ("Dlaczego", PRAWA - 196)], wi, 2.0, 1.1, "KOORDYNACJA")
    uwagi(r, X0, y - 3, 122, ["1. Przepust w stropie Ø220 i otwór w ścianie Ø180 dla KN nie są na rysunkach PW K — do zgody konstruktora przed betonowaniem (P-33, P-34).",
                              "2. Trasy w ścianach i pod posadzką — wg projektu sanitarnego; tu pokazano tylko odcinki w szafkach.", "3. Wydatek okapu i opory — po wyborze modelu."], 2.0)
    return r


# ================================================================= K-11 schemat podłączeń
def k11(m):
    r = ark("K-11", "Schemat podłączeń kuchni do rozdzielnic i automatyki", "Rozdzielnica R-AUT w 1.14: sekcja B1 (rezerwowana) i N (sieciowa); obwody, aparaty i przewody wg PW rev2 ze zmianami P1; symbole PN-EN 60617", "Elektryka i automatyka", "—", m)
    m_ = r.m
    S_ = {"layer": "X-SCHEMAT"}
    r.rzutnia(22, 226, 560, 160, (280, 158), 1)
    L = lambda a, b, w=25, **k: m_.add_line(a, b, dxfattribs={**S_, "lineweight": w, **k})
    T = lambda t, p, h=1.9, al="L", gr=False, w="X-OPISY": r.tekst(t, p, h, 1, al, w, gr=gr)
    uz = [p for g in ("punkty", "oprawy", "led") for p in m.inst[g] if p["pom"] == POM]
    ids = {}
    for p in uz:
        ids.setdefault(p["obwod"], []).append(p["id"])
    ids.setdefault("RA-Q25", []).extend(["KN-1.11", "W-OK"])
    ob = {c["id"]: c for c in m.inst["obwody"]}
    B1 = [c for c in ob.values() if c["bus"] == "B1" and c["id"] in ids]
    N = [c for c in ob.values() if c["bus"] == "N" and c["id"] in ids]
    dx = 54
    y0 = 226
    x = 8
    T("R-AUT — TH 35, pomieszczenie techniczne 1.14", (8, 234), 2.5, gr=True)
    for sek, kol, t in (("B1", B1, "Sekcja B1 — z RG-Q32, YDY 5×10, zasilanie rezerwowane (BESS / agregat)"), ("N", N, "Sekcja N — z RG-Q01, YDY 5×10, zasilanie sieciowe")):
        L((x, y0), (x + len(kol) * dx - 4, y0), 100)
        T(t, (x, y0 + 2.5), 2.0, gr=True)
        for i, c in enumerate(sorted(kol, key=lambda c: int(c["id"].split("Q")[1]))):
            xx = x + (i + .45) * dx
            y = y0
            L((xx, y), (xx, y - 8))
            y -= 8
            if not c["rcd"].startswith("RCBO"):
                m_.add_lwpolyline([(xx - 4, y), (xx + 4, y), (xx + 4, y - 9), (xx - 4, y - 9)], close=True, dxfattribs=S_)
                T("IΔ", (xx, y - 4.5), 2.2, "MC", gr=True)
                for k, q in enumerate(zawin(c["rcd"], 1.8, 23)):
                    T(q, (xx + 5.5, y - 2.5 - k * 2.7), 1.8)
            else:
                L((xx, y), (xx, y - 9))
                T("RCBO 30 mA typ A", (xx + 3, y - 5), 1.8)
            y -= 9
            L((xx, y), (xx, y - 6))
            y -= 6
            L((xx, y), (xx - 3, y - 8), 35)
            L((xx - 1.2, y - 9.2), (xx + 1.2, y - 6.8))
            L((xx - 1.2, y - 6.8), (xx + 1.2, y - 9.2))
            T(c["id"].replace("RA-", ""), (xx + 5.5, y - 4), 2.6, gr=True)
            T(c["prot"].replace("RCBO ", ""), (xx + 5.5, y - 8.2), 2.2, gr=True)
            y -= 8
            if c["id"] == "RA-Q25":                                          # stycznik okapu
                L((xx, y), (xx, y - 4))
                m_.add_lwpolyline([(xx - 5, y - 4), (xx + 5, y - 4), (xx + 5, y - 11), (xx - 5, y - 11)], close=True, dxfattribs=S_)
                T("K-OK", (xx, y - 7.5), 1.9, "MC", gr=True)
                T("cewka 24 V", (xx + 6.5, y - 6), 1.8)
                T("przez TK01 NC", (xx + 6.5, y - 9), 1.8)
                L((xx, y - 11), (xx, y - 24))
            else:
                L((xx, y), (xx, y - 24))
            L((xx - 1.5, y - 16), (xx + 1.5, y - 14), 18)
            T(c["cable"].replace("(wewn.)", "wewn."), (xx + 2, y - 15.6), 1.8)
            T(f"{c['phase']}, {c['p_kw']:g} kW".replace(".", ","), (xx + 2, y - 19), 1.8)
            y -= 24
            b = 82
            m_.add_lwpolyline([(xx - .45 * dx + 1, y), (xx + .55 * dx - 3, y), (xx + .55 * dx - 3, y - b), (xx - .45 * dx + 1, y - b)], close=True, dxfattribs=S_)
            yy = y - 4
            for i_ in ids[c["id"]]:
                q = next((p for p in uz if p["id"] == i_), {})
                d = m.inst["podlaczenia"].get(i_, {})
                kb = q.get("kabel") if q.get("kabel") and "typ" in q and "dl_m" in q else d.get("kabel", "—")
                od = q.get("od") or d.get("od", "")
                T(i_, (xx - .45 * dx + 3, yy), 1.9, gr=True, w="E-OPIS")
                T(f"{kb}" + (f", z {od}" if od and not od.startswith("R-AUT") else ""), (xx - .45 * dx + 18, yy), 1.8)
                yy -= 3.1
                for k in zawin(d.get("funkcja") or (m.kat[q["typ"]]["nazwa"].split(",")[0] if q.get("typ") else "profil LED 24 V"), 1.8, dx - 10)[:4]:
                    T(k, (xx - .45 * dx + 5, yy), 1.8)
                    yy -= 2.8
                st = q.get("ster") or d.get("ster")
                if st and st != "—":
                    for k in zawin(st.replace(" (A)", ""), 1.8, dx - 10)[:4]:
                        T(k, (xx - .45 * dx + 5, yy), 1.8)
                        yy -= 2.8
                yy -= .7
        x += len(kol) * dx + 4
    # automatyka
    P = [("IO1 (boneIO 32×10)", ["DO01 → Ku1a…e (230 V)", "DO02 → DIM2.SW2 (Ku2)", "DO12 → DIM3.SW1 (Ku4)", "DI05 ← KL25.k1", "DI06 ← KL25.k2", "DI11 ← TK01, DI12 ← K-OK", "DI13 ← PP-OK* (okap pracuje)"]), ("PWM1 (24 V DC, zasilacz LZ2)", ["CH4-5 → Ku3 cokół", "CH6 → Ku5 witryna", "CH7 → Ku6 nisza kawowa*", "IN3 ← KL25.k3 (krótko Ku3, długo Ku6)"]),
         ("DIM2 / DIM3 (fazowe)", ["DIM2.O2 → Ku2", "DIM3.O1 → Ku4a, b (z J4)"]), ("SATEL", ["Z10 ← KT10 czujka szkła*", "Z11 ← KT11 kontaktron O7", "Z31 ← DET04 ciepło", "Z38 ← ZA05 zalanie → zawór wody"]), ("LS01 ogrzewanie", ["Z3 ← TS10 termostat 1.11"]), ("RACK / AUDIO", ["SW-A PoE → PN4 tablet", "AUDIO-1.14 → AU01, AU02"])]
    r.pt("SŁABOPRĄDY I AUTOMATYKA (SELV 24 V, magistrale — osobne puszki i rury od 230 V)", 24, 218, 2.6, gr=True)
    x = 24
    for t, li in P:
        w = 93.3
        r.p.add_lwpolyline([(x, 213), (x + w - 3, 213), (x + w - 3, 172), (x, 172)], close=True, dxfattribs=S_)
        r.p.add_line((x, 206.5), (x + w - 3, 206.5), dxfattribs=S_)
        r.pt(t, x + 2, 208.5, 2.1, gr=True)
        yy = 202
        for q in li:
            r.pt(q, x + 2, yy, 2.0)
            yy -= 4.4
        x += w
    wi = [["C456", "GN80 — gniazdo blatu przy oknie (Q09)", "YDYp 3×2,5", "GN23", "5"], ["C457, C458", "Ku1d, Ku1e — oprawy linii blatu", "YDYp 3×1,5", "Ku1c, Ku1d", "2 + 2"], ["C459, C460", "Ku4a, Ku4b — oś komunikacji", "YDYp 3×1,5", "R-AUT, Ku4a", "9 + 2"], ["C461", "Ku6 — LED niszy kawowej 24 V", "YDYp 3×1,5", "R-AUT", "8"],
          ["C462", "KN-1.11 — siłownik przepustnicy", "YDYp 4×1,5", "R-AUT, styk PP-OK", "12"], ["C463", "W-OK — wentylator dachowy okapu", "YDYp 5×1,5", "GN22", "14"], ["C464", "Ku5 — LED witryny 24 V", "YDYp 3×1,5", "R-AUT", "17"]]
    y = r.tabela(24, 164, [("Kabel", 26), ("Odbiór", 78), ("Przewód", 28), ("Zasilanie z", 28), ("m", 14)], wi, 2.1, 1.1, "NOWE KABLE (propozycja do rev3)")
    uwagi(r, 212, 164, 366, ["1. Światło i LED działają lokalnie w modułach ESPHome — bez serwera i sieci. Okap: odcięcie przy kominku sprzętowe (TK01, K-OK), nie programowe. Przepustnicę KN otwiera przekaźnik prądowy PP-OK na przewodzie C095.",
                            "2. Ekspres (Q24) i czajnik (Q09) na osobnych obwodach — razem ok. 17 A (P-41). Płyta indukcyjna: stałe podłączenie L1–L2–L3, odłącznikiem jest RA-Q21; przewód 5 × 4 mm² wystarcza do 11 kW.",
                            "3. Lodówka na osobnym RCBO w sekcji rezerwowanej — zadziałanie innego obwodu jej nie wyłączy.",
                            "4. Spadek napięcia LED: Ku5 17 m, 0,55 m × 600 lm/m, ok. 4 W — poniżej 1 %; Ku3 2 × 2,5 mm².",
                            "5. * — nowe w pilotażu P1. Pełna tabela: K-08, K-09 i Zestawienia/podlaczenia_kuchnia.csv.", "6. Schemat koordynacyjny — nie zastępuje projektu podpisanego przez osobę z uprawnieniami."], 2.1, odst=1.4)
    return r


# ================================================================= K-12 detale
def przekroj_poziomy(m, z, okno):
    """Ślady cięcia poziomego na wysokości z: [(element, część, wielokąt)]."""
    import trimesh
    out = []
    O = box(*okno)
    for e in m.elementy:
        if e.grupa in ("oswietlenie", "instalacja") or e.id in ("SCIANY", "STROP"):
            continue
        for c in e.czesci:
            lo, hi = c.V.min(0), c.V.max(0)
            if lo[2] > z - .2 or hi[2] < z + .2 or not box(lo[0], lo[1], hi[0], hi[1]).intersects(O):
                continue
            s = trimesh.intersections.mesh_plane(trimesh.Trimesh(c.V, c.F, process=False), (0, 0, 1), (0, 0, z + .137))
            seg = [LineString(k) for k in np.round(s[:, :, :2], 2) if not np.array_equal(k[0], k[1])]
            pg = unary_union(list(polygonize(unary_union(seg)))) if seg else None
            if pg is not None and not pg.is_empty:
                out.append((e, c, pg.intersection(O)))
    return out


def rysuj_poziomy(r, m, z, okno, D, s, bez=()):
    mv = lambda g: affinity.translate(g, *D)
    O = box(*okno)
    wyk = m.obrys_scian(z).intersection(O)
    r.wypelnij(mv(wyk), (255, 255, 255))
    mur = m.mury(z).intersection(O)
    tr = R.trzpienie().intersection(mur)
    r.kreskuj(mv(mur.difference(tr)), "SILIKAT", s)
    if not tr.is_empty:
        r.kreskuj(mv(tr), "ZELBET", s)
        r.linie(mv(tr.boundary), "A-SCIANA-PRZEKROJ", lineweight=35)
    if not mur.is_empty and mur.boundary is not None:
        r.linie(mv(mur.boundary.difference(O.boundary.buffer(1))), "A-SCIANA-PRZEKROJ", lineweight=35)
    if not wyk.is_empty and wyk.boundary is not None:
        r.linie(mv(wyk.boundary.difference(O.boundary.buffer(1))), "A-SCIANA-WYKONCZ")
    for e, c, g in przekroj_poziomy(m, z, okno):
        if e.id in bez or g.is_empty:
            continue
        if c.mat in ("F1", "F2", "F3"):
            r.wypelnij(mv(g), (255, 250, 238))
            for q in getattr(g, "geoms", [g]):
                a, b, cc, d = q.bounds
                r.wypelnij(mv(q), desen="ANSI31", skala=.16 * s, kat=0 if (cc - a) > (d - b) else 90, w="A-SCIANA-KRESK")
        else:
            r.wypelnij(mv(g), {"B1": (206, 198, 186), "Ś7": (206, 198, 186)}.get(c.mat) or tuple(int(v * .5 + 127) for v in m.mat[c.mat]["rgb"]))
        r.linie(mv(g.boundary), "W-ZABUDOWA", lineweight=30)


def k12(m):
    r = ark("K-12", "Szczegóły montażowe", "Przekroje z modelu 3D; wymiary w mm; odstępy wentylacyjne urządzeń — wartości producenta wzorcowego, potwierdzić z instrukcją wybranego modelu", BR, "1:5, 1:10", m)
    d, t_ = 5, 10
    ramka = lambda x, y, w, h: r.p.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True, dxfattribs={"layer": "X-TABELA", "lineweight": 13})

    def det(nr, tyt, x, y, w, h, T, s, sr):
        r.rzutnia(x, y, w, h, sr, s)
        ramka(x, y, w, h + 7)
        r.pt(f"{nr}  {tyt}   1:{s}", x + 2, y + h + 2.2, 2.4, gr=True)
    # D1 krawędź blatu i uchwyt
    T = (0, 0)
    przekroj_k(r, m, T, d, (3080, -12870), 0, 200, (690, 930), 120)
    for q, yy, t in (((60, 900), 925, "blat B1 konglomerat 20"), ((176, 884), 890, "uchwyt U1 alu szampan"), ((100, 881), 850, "listwa wieńca 18 × 80"), ((160, 888), 815, "fuga 4 pod blatem = chwyt"), ((150, 780), 775, "front F1 MDF 19 mm, PU mat"), ((110, 730), 730, "bok szuflady, NL 500")):
        r.odnosnik(q, (262, yy), t, d)
    r.wymiary([140, 159, 181], 690 - 6 * d, d, "x", 690, j="mm")
    r.wymiary([872, 886, 890, 910], -6 * d, d, "y", 0, j="mm")
    det("D1", "Krawędź blatu, front, uchwyt", 24, 285, 132, 96, T, d, (255, 805))
    # D2 cokół i LED
    T = (1000, 0)
    przekroj_k(r, m, T, d, (3080, -12870), 0, 200, (-90, 260), 120)
    for q, yy, t in (((150, 220), 235, "front F1, dół +101"), ((60, 109), 190, "dno korpusu 18"), ((148, 100), 145, "LED Ku3, profil z opalem"), ((101, 50), 95, "cokół 16 × 98, cofnięty 50"), ((101, 2), 45, "uszczelka dołem"), ((40, -10), -10, "gres P1 na kleju"), ((40, -55), -55, "wylewka z ogrzewaniem 7 cm")):
        r.odnosnik((T[0] + q[0], q[1]), (T[0] + 262, yy), t, d)
    r.wymiary([T[0] + v for v in (93, 109, 159)], -90 - 6 * d, d, "x", -90, j="mm")
    r.wymiary([0, 98, 118], T[0] - 6 * d, d, "y", T[0], j="mm")
    det("D2", "Cokół i światło nocne Ku3", 162, 285, 132, 96, T, d, (T[0] + 255, 70))
    # D3 spód szafki kawowej
    T = (2000, 0)
    przekroj_k(r, m, T, d, (2960, -9530), 90, 200, (1440, 1680), 260)
    for q, yy, t in (((60, 1640), 1660, "drzwi F2 19, tip-on"), ((150, 1569), 1615, "spód F2 18"), ((83, 1563), 1565, "LED Ku6 w rowku 14 × 9, opal"), ((150, 1500), 1510, "nisza, tło Ś7; 800 lm/m, 3000 K")):
        r.odnosnik((T[0] + q[0], q[1]), (T[0] + 262, yy), t, d)
    r.wymiary([T[0] + v for v in (55, 74)], 1440 - 5 * d, d, "x", 1440, j="mm")
    r.wymiary([1560, 1578], T[0] - 6 * d, d, "y", T[0], j="mm")
    det("D3", "Spód szafki nad kącikiem, LED Ku6", 300, 285, 132, 96, T, d, (T[0] + 255, 1555))
    # D4 płyta indukcyjna
    T = (3200, 0)
    przekroj_k(r, m, T, d, (2640, -12270), 0, 640, (740, 930), 200)
    for q, xx, yy, t in (((300, 912), 330, 960, "szkło płyty na uszczelce"), ((300, 870), 330, 700, "65 mm od wierzchu blatu do szuflady")):
        r.linia((T[0] + q[0], q[1]), (T[0] + xx, yy - (8 if yy > 900 else -14)), "X-OPISY", lineweight=9)
        r.tekst(t, (T[0] + xx, yy), 1.9, d, "MC")
    r.linia((T[0] + 30, 845), (T[0] + 590, 845), "K-STREFA")
    r.wymiary([845, 910], T[0] - 5 * d, d, "y", T[0] + 20, j="mm")
    for x in (12, 606):
        e = r.lam([(T[0] + x, 760), (T[0] + x, 880)], "S-WENTYLACJA", lineweight=35)
        r.lam([(T[0] + x - 7, 866), (T[0] + x, 880), (T[0] + x + 7, 866)], "S-WENTYLACJA", lineweight=35)
    det("D4", "Wentylacja płyty indukcyjnej", 438, 285, 146, 96, T, d, (T[0] + 310, 835))
    # D5 słupek piekarnika: obieg powietrza
    T = (0, -3000)
    przekroj_k(r, m, T, t_, (3440, -9720), 90, 900, (0, 1620), 420)
    for pk in ([(150, 50), (520, 50), (726, 50), (726, 870)], [(726, 900), (726, 1480), (726, 1600)]):
        r.lam([(T[0] + a, T[1] + b) for a, b in pk], "S-WENTYLACJA", lineweight=35)
        a, b = pk[-1]
        r.lam([(T[0] + a - 14, T[1] + b - 30), (T[0] + a, T[1] + b), (T[0] + a + 14, T[1] + b - 30)], "S-WENTYLACJA", lineweight=35)
    for q, yy, t in (((160, 50), 60, "kratka cokołowa 30 × 5,6 cm"), ((715, 500), 420, "GN21 za szufladą, 12 cm wolne"), ((726, 800), 760, "szczelina 40 mm za korpusem"), ((400, 1190), 1190, "piekarnik 60, oś +119"), ((690, 1500), 1460, "wylot: szczelina 2 cm pod sufitem")):
        r.odnosnik((T[0] + q[0], T[1] + q[1]), (T[0] + 1010, T[1] + yy), t, t_)
    r.wymiary([T[1] + v for v in (0, 100, 893, 1488)], T[0] - 60, t_, "y", T[0], j="mm")
    det("D5", "Powietrze do piekarnika", 24, 96, 168, 176, T, t_, (T[0] + 720, T[1] + 770))
    # D6 kanał okapu przez strop
    T = (3000, -3000)
    k = lambda *q: affinity.translate(box(*q), *T)
    for g, mt in ((k(-250, 0, 5, 1600), "SILIKAT"), (k(-450, 0, -250, 1600), "EPS")):
        pass
    sc = k(-255, -560, 0, -200)
    st = [k(-255, -200, 125, 0), k(345, -200, 800, 0)]
    eps = [k(400, 0, 800, 140)]
    wy = [k(400, 140, 800, 210)]
    sp = k(-100, 0, 150, 900)
    r.kreskuj(sc, "SILIKAT", t_)
    r.linie(sc.boundary, "A-SCIANA-PRZEKROJ")
    for g in st:
        r.kreskuj(g, "ZELBET", t_)
        r.linie(g.boundary, "A-SCIANA-PRZEKROJ")
    for g in eps:
        r.kreskuj(g, "EPS", t_)
        r.linie(g.boundary, "A-SCIANA-WYKONCZ")
    for g in wy:
        r.linie(g.boundary, "A-SCIANA-WYKONCZ")
    r.kreskuj(sp, "SILIKAT", t_)
    r.linie(sp.boundary, "A-SCIANA-PRZEKROJ")
    # kanał: oś 235 mm od lica parteru (x 2,87) do wierzchu stropu, odsadzka w warstwie EPS do 275 (x 2,91)
    os_ = [(235, -560), (235, 15), (275, 125), (275, 900)]
    ln = LineString(os_).buffer(75, cap_style="flat", join_style="mitre")
    r.wypelnij(affinity.translate(ln, *T), (226, 234, 244))
    r.linie(affinity.translate(ln.boundary, *T), "S-WENTYLACJA", lineweight=35)
    r.linia((T[0] + 235, T[1] - 600), (T[0] + 235, T[1]), "A-OSIE")
    r.linia((T[0] + 275, T[1] + 135), (T[0] + 275, T[1] + 930), "A-OSIE")
    iz = k(400, 210, 440, 900)
    r.wypelnij(k(360, 210, 400, 900), desen="ANSI37", skala=3, w="A-SCIANA-KRESK")
    r.linie(k(360, 210, 400, 900).boundary, "A-SCIANA-WYKONCZ")
    komin = k(0, -560, 360, -212)
    r.lam([(T[0] + 360, T[1] - 560), (T[0] + 360, T[1] - 200)], "W-AGD")
    for q, yy, t in (((340, -420), -420, "komin okapu, stal"), ((350, -150), -230, "przepust Ø220 w stropie, oś x 2,87 (P-34)"), ((327, -60), -80, "wypełnienie: wełna + masa elastyczna"), ((300, 70), 160, "odsadzka 4 cm w warstwie EPS"), ((600, 70), 40, "EPS 14 cm, wylewka 7 cm"), ((380, 500), 420, "izolacja 40 mm na poddaszu"), ((300, 800), 640, "Ø150, dalej Ø200 wg PW IS"), ((60, 600), 800, "ściana piętra cofnięta 15 cm")):
        r.odnosnik((T[0] + q[0], T[1] + q[1]), (T[0] + 900, T[1] + yy), t, t_)
    r.wymiary([T[0] + v for v in (0, 235, 275)], T[1] - 640, t_, "x", T[1] - 560, j="mm")
    r.wymiary([T[1] + v for v in (-200, 0, 140, 210)], T[0] - 330, t_, "y", T[0] - 255, j="mm")
    det("D6", "Kanał okapu przez strop", 198, 96, 196, 176, T, t_, (T[0] + 560, T[1] + 130))
    # D7 naroże z trzpieniem — rzut
    D = (6000, -3000 + 9300)
    D = (3600, 6100)
    ok = (2450, -9760, 3330, -8850)
    rysuj_poziomy(r, m, 1300, ok, D, t_, bez=("K-EKSPRES", "K-CZAJNIK", "K-KUBKI"))
    g = m.el("B-KA").czesci[0].sylwetka("z").intersection(box(*ok))
    r.linie(affinity.translate(g.boundary.difference(box(*ok).boundary.buffer(2)), *D), "W-ZABUDOWA", lineweight=18)
    g = unary_union([c.sylwetka("z") for c in m.el("KK-1").czesci]).envelope
    r.linie(affinity.translate(g.boundary, *D), "A-NAD", lineweight=30)
    for q, qq, t in (((2650, -9200), (2650, -8790), "T-0.2 żelbet 24 × 60 (PW K K-11)"), ((2793, -9300), (3480, -9160), "Ś7 20 mm na kleju, dylatacja narożna"), ((3050, -9300), (3480, -9290), "KK-1 nad blatem (linia przer.)"), ((2960, -8985), (3480, -9030), "Ś7, GN24 w osi niszy"), ((3000, -9600), (3480, -9420), "blat B1 wycięty 148 × 480")):
        if qq[1] > -8800:
            r.tekst(t, (D[0] + 2460, D[1] + qq[1]), 1.9, t_, "ML")
            r.linia((D[0] + q[0], D[1] + q[1]), (D[0] + 2650, D[1] + qq[1] - 25), "X-OPISY", lineweight=9)
        else:
            r.odnosnik((D[0] + q[0], D[1] + q[1]), (D[0] + qq[0], D[1] + qq[1]), t, t_)
    r.wymiary([D[0] + v for v in (2635, 2783, 2803, 3261)], D[1] - 9820, t_, "x", D[1] - 9760, j="mm")
    r.wymiary([D[1] + v for v in (-9455, -8975)], D[0] + 2390, t_, "y", D[0] + 2450, j="mm")
    det("D7", "Naroże przy trzpieniu T-0.2, rzut +1,30", 400, 162, 184, 110, (0, 0), t_, (D[0] + 3230, D[1] - 9310))
    uwagi(r, 400, 156, 184, ["1. D4: Bosch podaje 65 mm od wierzchu blatu do szuflady, ≥ 20 mm szczeliny z tyłu i przekrój wlotu 100 cm² dla płyty 60 cm. W projekcie: kratka 30 × 5,6 cm w cokole pod KA-2 (ok. 100 cm² prześwitu), szczelina 25 mm za korpusem, plecy szafki obniżone do +79 (P-42).",
                             "2. D6: mimośród 4 cm wynika z cofnięcia ściany piętra o 15 cm; dwa kolana ok. 20°, bez zmniejszania średnicy. Wysokość odsadzki 11 cm — przed wykonaniem sprawdzić wymiar kolan z katalogu.",
                             "3. D7: gdy konstruktor zgodzi się cofnąć trzpień do 1.14, okładzina i wycięcie blatu odpadają (P-25).",
                             "4. Mocowanie KK-1: 2 zawieszki regulowane na listwie w ścianie 12 cm + kołki chemiczne w trzpieniu; nośność ≥ 80 kg — dobiera stolarz.",
                             "5. Krawędź frontu od strony zmywarki zabezpieczyć taśmą paroszczelną; przy piekarniku boki z płyty o odporności do 90 °C.",
                             "6. Uchwyt U1: profil 160 × 14 mm, wkręcany od wewnątrz frontu. Wymiary korpusów i rozkrój: Zestawienia/rozkroj.csv, model STEP."], 1.9)
    uwagi(r, 24, 90, 360, ["Wymiary w mm. Kreskowanie: ukośne gęste — płyty meblowe, ukośne — silikat, podwójne — żelbet, krzyżowe — styropian. Strzałki niebieskie — kierunek powietrza.",
                           "Detale D1–D5 i D7 są przekrojami brył modelu (zmiana danych zmienia detal); D6 narysowany z rzędnych i współrzędnych zapisanych w dane/budynek.yaml.",
                           "Lodówka (bez osobnego detalu, przekrój 4–4 na K-06): 3,7 cm z tyłu, po 3,1 cm z boków, 9 cm nad obudową; wlot przez kratkę cokołową słupka i szczelinę dolną. Producent nie podaje odstępów w dostępnej karcie — potwierdzić w instrukcji."], 1.9, tytul="OBJAŚNIENIA")
    return r


# ================================================================= K-13 warianty
def k13(m):
    s = 25
    r = ark("K-13", "Porównanie układów: stan E5, wariant A i B", "Te same ściany, okna i przyłącza; miary liczone z modeli 3D każdego wariantu; rekomendacja: A", BR, "1:25", m)
    W = warianty.wszystkie()
    M = {k: warianty.miary(v) for k, v in W.items()}
    okno = (2130, -13900, 6630, -8450)
    for i, (k, v) in enumerate(W.items()):
        przed = {e.dxf.handle for e in r.m}
        r.zajete = []
        plan(r, v, s, tlo=False, posadzki=False, kresk=False, bez=("DEK-",), x=23 + i * 187, y=164, okno=okno, pom=False, osie=False)
        b = lambda q: v.el(q).ob.obrys("z").bounds
        r.wymiary([-13185, b("K-PLYTA")[1], b("K-PLYTA")[3], b("K-ZLEW")[1], b("K-ZLEW")[3], b("K-EKSPRES")[1] if k == "W0" else -9455], 3560, s, "y", 3261, strona=-1)
        r.wymiary([b("B-KA")[2], b("B-KC")[0]], -11150, s, "x")
        r.wymiary([b("B-KC")[3], -9615], 5000, s, "y")
        r.opis(["zmywarka"], (2950, -10270), s, 1.8, "X-OPISY", 1, None, kier=[0], gr1=False)
        for (x, y), rr in {"A": [((3030, -9230), 400), ((3840, -12700), 560), ((2960, -10970), 420)], "B": [((2950, -12570), 400)]}.get(k, []):
            r.m.add_circle((x, y), rr, dxfattribs={"layer": "K-KOLIZJA", "linetype": "KRESKOWA", "lineweight": 35})
        for e in list(r.m):
            if e.dxf.handle not in przed:
                e.translate(i * 20000, 0, 0)
        rz = r.p.query("VIEWPORT")[-1]
        rz.dxf.view_center_point = ((okno[0] + okno[2]) / 2 + i * 20000, (okno[1] + okno[3]) / 2, 0)
        r.pt(warianty.OPIS[k], 24 + i * 187, 164 + 220.5, 3.2, gr=True)
    f = lambda v, j="cm", n=0: f"{v:.{n}f}".replace(".", ",") + f" {j}"
    q = [("Blat między zlewem a płytą", "blat_zp", "cm", 0, "60–90 zalecane; główne miejsce krojenia"), ("Blat za płytą (płd.)", "blat_pld", "cm", 0, "≥ 30 wymagane"), ("Płyta od krawędzi okna O1", "plyta_okno", "cm", 0, "dalej = mniej pryskania na szybę"), ("Wolny blat zlew – naroże płn.", "blat_pln", "cm", 0, "odkładanie naczyń; W0 bez kącika kawowego i bez trzpienia T-0.2"),
         ("Przejście blat – półwysep", "przejscie", "cm", 0, "≥ 120 dla dwóch osób"), ("Trójkąt roboczy (suma)", "trojkat", "m", 1, "4–6 m"), ("Szuflady", "szuflady", "szt.", 0, ""), ("Powierzchnia den szuflad", "dno", "m²", 1, "")]
    wi = [[n] + [f(M[k][a], j, p) for k in W] + [o] for n, a, j, p, o in q]
    wi += [["Niska szuflada na sztućce", "na dole", "u góry", "u góry", "ankieta: jedna niższa na sztućce"], ["Segregacja", "za drzwiami, obok filtra", "front wysuwny, 3 frakcje", "jak A", "ankieta: 4 frakcje; szkło i papier w spiżarni"], ["Kącik kawowy", "ekspres na otwartym blacie", "podświetlona nisza z szafką", "jak A", "ankieta: „w rogu kuchni, podświetlany”"],
           ["Trzpień T-0.2", "nieuwzględniony", "obudowany", "obudowany", "PW K — wykryte w modelu BIM"], ["Narożnik za słupkiem", "martwy", "schowek w KA-6", "jak A", ""], ["Drzwi O7", "zawias zach., zasłaniają KA-1", "propozycja: zawias wsch.", "warunek konieczny", "bez zmiany wariant B odpada"],
           ["Zmiany w przyjętych dokumentach", "—", "P-27…P-37, bez przesuwania urządzeń", "dodatkowo: płyta, okap, kanał, W4, GN22, GN23, Ku1", "B zmienia przyjętą decyzję E5 (moduły przy płycie 60)"], ["Koszt względem E5 (szacunek jakościowy)", "—", "+ szafka i LED kącika, sortownik", "jak A + szafka 30 z koszem cargo", "bez wyceny"]]
    y = r.tabela(24, 161, [("Kryterium", 58), ("W0 — E5 / P0", 56), ("A — rekomendowany", 70), ("B — płyta 30 cm na płd.", 84), ("Punkt odniesienia", 94)], wi, 2.0, .95, "PORÓWNANIE (czerwone okręgi na rzutach — miejsca zmian)")
    uwagi(r, 396, 161, 184, ["Rekomendacja: wariant A. Zlew, płyta, zmywarka i lodówka zostają na miejscach z E5, więc okno, konstrukcja i pion okapu się nie zmieniają. Usuwa słabości E5: sztućce przy podłodze, kosze obok filtra, martwy narożnik, brak kącika kawowego i kolizję z trzpieniem.",
                             "Słaba strona A: między zlewem a płytą jest 64 cm blatu. Wystarcza jednej osobie; druga pracuje na półwyspie 243 × 100 cm, 130 cm dalej.",
                             "Kiedy B: gdy krojenie przy oknie jest ważniejsze niż odstawianie garnków z prawej strony płyty. B daje 94 cm blatu i odsuwa płytę od szyby, ale zostawia 32 cm do ściany południowej, przy drzwiach tarasowych.",
                             "Odrzucone bez rysowania: zmywarka między zlewem a płytą (wcześniejszy szkic) — otwarta klapa blokuje jedyny blat roboczy; zlew na półwyspie — wymaga pionu pod posadzką i odbiera miejsce hokerom."], 2.0, tytul="WNIOSEK", odst=1.6)
    return r


# ================================================================= K-14 zestawienia
def ilosci(m):
    """Ilości materiałów zabudowy kuchni z rozkroju i brył."""
    q = {}
    for k, c in m.ciagi.items():
        if c.c["pom"] != POM:
            continue
        for f in c.formatki:
            if isinstance(f["szer"], (int, float)):
                q[f["mat"]] = q.get(f["mat"], 0) + f["dl"] * f["szer"] * f["szt"] / 1e6
    bl = sum(m.el(k).ob.obrys("z").area for k, v in m.zb["blaty"].items() if v["pom"] == POM) / 1e6
    ok = 0
    for k, v in m.zb["okladziny"].items():
        if v["pom"] == POM:
            a, b, c, d = v["rect"]
            ok += max(c - a, d - b) * (v["z"][1] - v["z"][0]) / 1e6
    led = {l["id"]: sum(math.dist(a, b) for a, b in l["linie"]) / 1000 for l in m.inst["led"] if l["pom"] == POM}
    led["Ku5"] = 2 * 1.81
    return q, bl, ok, led


def k14(m):
    r = ark("K-14", "Zestawienie wyposażenia, materiałów i instalacji kuchni", "Wykaz z modelu nadrzędnego; pełne arkusze: Zestawienia/Zestawienia_kuchnia_P1.xlsx; położenie: cm od osi 1/A, obrót w stopniach", BR, "—", m)
    strefa = lambda k, rodz: "; ".join(sorted({f"{(b[3] - b[0]) / 10:.0f} × {(b[4] - b[1]) / 10:.0f}" for b in k.get(rodz, [])[:1]})) or "—"
    wi = []
    for w in m.wy:
        if w["pom"] == POM:
            k = m.kat[w["typ"]]
            wi.append([w["id"], k["nazwa"], " × ".join(cm(v) for v in (k["wym"] if not w.get("par") else [k["wym"][0], k["wym"][1], w["par"].get("h", k["wym"][2])])), f"{w['xy'][0] / 10:.0f}; {w['xy'][1] / 10:.0f}; {w.get('z', 0) / 10:.0f}".replace("-", "−"), str(w["rot"]), strefa(k, "uzyt"), strefa(k, "serw"), rodzaj_modelu(k)])
    y = r.tabela(24, 386, [("ID", 26), ("Element", 124), ("S × G × W [cm]", 40), ("x; y; z [cm]", 40), ("Obrót", 14), ("Użytkowa", 24), ("Serwisowa", 24), ("Model 3D i źródło", 268)], wi, 2.3, 1.25, "WYPOSAŻENIE — identyfikator, wymiary, położenie, strefy (szer. × gł.), rodzaj modelu")
    q, bl, ok, led = ilosci(m)
    n = lambda v, d=1: f"{v:.{d}f}".replace(".", ",")
    ws = {k: m.mat[k]["nazwa"] for k in m.mat}
    mt = [["F1", ws["F1"] + ", " + m.mat["F1"]["ncs"], f"{n(q.get('F1', 0))} m²"], ["F2", ws["F2"] + ", " + m.mat["F2"]["ncs"], f"{n(q.get('F2', 0))} m²"], ["F3", ws["F3"] + " (korpusy)", f"{n(q.get('F3', 0))} m²"], ["B1", ws["B1"], f"{n(bl)} m²"], ["Ś7", ws["Ś7"], f"{n(ok)} m²"], ["COK", ws.get("COK", "cokół"), f"{n(q.get('COK', 0), 2)} m²"],
          ["P1", ws["P1"], f"{n(m.ar['pomieszczenia'][POM]['pow_pb'], 2)} m²"], ["LED", "profile 24 V: " + ", ".join(f"{k} {n(v)} m" for k, v in led.items()), f"{n(sum(led.values()))} m"]]
    ok_ = {}
    for c in m.ciagi.values():
        if c.c["pom"] == POM:
            for o in c.okucia:
                ok_[o["okucie"]] = ok_.get(o["okucie"], 0) + o["szt"]
    yb = y - 4
    y1 = r.tabela(24, yb, [("Kod", 12), ("Materiał", 146), ("Ilość netto", 26)], mt, 2.2, 1.1, "MATERIAŁY (bez naddatku)")
    y2 = r.tabela(24 + 192, yb, [("Okucia", 90), ("Szt.", 14)], [[a, str(b)] for a, b in ok_.items()], 2.2, 1.1, "OKUCIA")
    pk = [p for p in m.inst["punkty"] if p["pom"] == POM]
    li = lambda f: sum(1 for p in pk if f(p))
    inst = [["Gniazda 230 V (zestawy)", str(li(lambda p: p["typ"].startswith("EL-GN"))), ", ".join(p["id"] for p in pk if p["typ"].startswith("EL-GN"))], ["Wypust 400 V", "1", "W4"], ["Przyciski, panele", "2", "KL25, PN4"], ["Czujniki, czujki", str(li(lambda p: p["br"] in ("sswin", "hvac"))), ", ".join(p["id"] for p in pk if p["br"] in ("sswin", "hvac"))],
            ["Głośniki", "2", "AU01, AU02"], ["Oprawy", str(sum(1 for o in m.inst["oprawy"] if o["pom"] == POM)), ", ".join(o["id"] for o in m.inst["oprawy"] if o["pom"] == POM)], ["Profile LED", "3", "Ku3, Ku5, Ku6"], ["Podejścia wod-kan", "3", "Z1-ZW, Z1-CW, Z1-K"], ["Wentylacja", "3", "W-1.11, KN-1.11, okap z W-OK"]]
    y3 = r.tabela(24 + 304, yb, [("Instalacje", 56), ("Szt.", 12), ("Identyfikatory", 186)], inst, 2.2, 1.1, "INSTALACJE")
    uwagi(r, 24, min(y1, y2, y3) - 2, 360, ["PRODUKT — geometria i wymiary konkretnego modelu wskazanego przez inwestora lub przyjętego w E3. ZASTĘPCZY — bryła o wymiarach urządzenia wzorcowego albo typowym gabarycie; przed zamówieniem zabudów wybrać model i zmienić wpis w biblioteka/katalog.yaml, zabudowa dopasuje się po przebudowie.",
                             "Ilości netto z rozkroju. Naddatki (okleina ok. 15 %, konglomerat wg układu płyt) przyjmuje wykonawca. Cen nie podano — brak aktualnych ofert."], 1.9, tytul=None)
    return r


REJ = {"K-08": k08, "K-09": k09, "K-10": k10, "K-11": k11, "K-12": k12, "K-13": k13, "K-14": k14}
