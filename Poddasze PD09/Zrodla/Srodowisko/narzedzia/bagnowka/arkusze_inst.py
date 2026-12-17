# -*- coding: utf-8 -*-
"""Arkusze instalacyjne pilotażu: P-O-01 oświetlenie, P-E-01 elektryka, P-E-02 schemat, P-T-01 teletechnika i automatyka, P-K-01 koordynacja."""
import math

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import kontrola as K, rzuty as R
from .arkusze import POZ_POM, SK, _plan_arkusz
from .cad import Rys, num
from .oswietlenie import Oswietlenie

X0 = 636
KOLOR = {"gniazda": "E-GNIAZDO", "sterowanie": "E-STEROWANIE", "sila": "E-SILA", "lan": "T-LAN", "sswin": "T-SSWIN", "hvac": "T-AUTOMATYKA"}


def _tlo(nr, tytul, pod, branza, m, pom=True):
    r = _plan_arkusz(nr, tytul, pod, branza, m)
    R.rzut(r, m, SK, tlo=True, posadzki=False, kresk=False, bez_typow=("DEK-", "OSW-"))
    R.osie(r, m, SK)
    if pom:
        R.pomieszczenia(r, m, SK, {**POZ_POM, "1.13": (5330, -7270)}, pelne=False)
    return r


def _rozsun(pk, s):
    """Punkty w jednym pionie (różne h): kolejne symbole odsunięte od ściany o 5 mm papieru, z linią do lica."""
    out, zaj = {}, []
    for p in pk:
        if p.get("mont") != "sciana":
            out[p["id"]] = tuple(p["xy"])
            zaj.append(tuple(p["xy"]))
            continue
        a = math.radians(p["rot"])
        n, k = (math.sin(a), -math.cos(a)), 0
        q = tuple(p["xy"])
        while any(math.dist(q, z) < 4.4 * s for z in zaj):
            k += 1
            q = (p["xy"][0] + n[0] * 5 * s * k, p["xy"][1] + n[1] * 5 * s * k)
        out[p["id"]] = q
        zaj.append(q)
    return out


def _punkty(r, m, pk, s):
    poz = _rozsun(pk, s)
    for p in pk:
        q = poz[p["id"]]
        if math.dist(q, p["xy"]) > 1:
            r.linia(tuple(p["xy"]), q, "E-TRASA", linetype="Continuous")
        R.punkt(r, m, {**p, "xy": list(q)}, s)
    return poz


def _pole(m, pom):
    g = m.pom["1.13"].buffer(60)
    return g if pom == "1.13" else box(0, -20000, 20000, 0).difference(g)


def _grupa(o):
    return "".join(c for c in o["id"] if not c.islower() or c == "u" or c == "p") if o["id"][:2] in ("Ku", "Sp") else o["id"].rstrip("abcd")


# ================================================================= P-O-01
def o01(m):
    s = SK
    r = _tlo("P-O-01", "Oświetlenie strefy dziennej — sufit, oprawy, obliczenia", "Widok sufitu w odbiciu nad układem mebli; oprawy na osiach mebli (standard E4B); izoluksy 0,75 m — scena pełna", "Oświetlenie", m)
    o = Oswietlenie(m)
    sc = "Pełne (Goście / sprzątanie)"
    for lv, seg in o.izoluksy(sc, poziomy=(100, 200, 300, 500)):
        r.lam([tuple(p) for p in seg], "O-IZOLUKSY")
        if len(seg) > 30:
            q = seg[len(seg) // 2]
            r.tekst(f"{lv:.0f}", tuple(q), 1.8, s, "MC", "O-IZOLUKSY", tlo=True)
    for k in m.ar["karnisze"].values():
        x0, y0, x1, y1 = k["rect"]
        r.linia((x0, y1 - 40), (x1, y1 - 40), "O-LED")
        r.opis([k["led"], "LED w maskownicy D1"], ((x0 + x1) / 2, y1 - 40), s, 1.8, "O-OPRAWA", 4, kier=[90, 80, 100])
    for l in m.inst["led"]:
        if l["id"] in ("J3", "S3"):
            continue
        for a, b in l["linie"]:
            if l["id"] == "J2":
                continue
            r.linia(a, b, "O-LED")
    for o_ in m.inst["oprawy"]:
        R.sym_oprawa(r, o_, s)
    for w in m.inst["wentylacja"]:
        R.sym_went(r, w["xy"], s, w["rodzaj"])
    for p in m.inst["punkty"]:
        if p.get("mont") == "sufit":
            R.punkt(r, m, p, s)
    prz = unary_union([m.obrys_scian()])
    for o_ in m.inst["oprawy"]:
        r.opis([o_["id"], f"{o_['lm']}" + (f" + {o_['gora']}↑" if o_.get("gora") else "") + " lm" + (f", {o_['rozsyl']}°" if o_.get("rozsyl") and o_["rozsyl"] < 120 else "")], o_["xy"], s, 1.8, "O-OPRAWA", 2.6, prz)
    for w in m.inst["wentylacja"]:
        r.opis([w["id"], f"{w['q']} m³/h"], w["xy"], s, 1.8, "S-WENTYLACJA", 2.8, prz)
    for p in m.inst["punkty"]:
        if p.get("mont") == "sufit":
            r.opis([p["id"]], p["xy"], s, 1.8, {"TT-CZUJKA-SUF": "T-SSWIN", "TT-OBECNOSC": "T-AUTOMATYKA"}.get(p["typ"], "T-LAN"), 2.6, prz)
    for i, t, p in (("Ku3", "LED cokołu", (3300, -11500)), ("Ku5", "LED witryny", (5300, -12850)), ("J2", "LED 15 stopni", (9000, -9300)), ("S4", "LED Ś8 góra/dół", (13380, -14300)), ("Sp2a", "LED pod półką", (6040, -8200)), ("Sp2b", "LED pod półką", (4400, -7290))):
        r.opis([i, t], p, s, 1.8, "O-OPRAWA", 3.0, prz)
    # wymiary osi opraw od lic ścian
    r.wymiary([-8975, -9300, -10270, -10970, -11670, -12870, -13185], 3560, s, "y")
    r.wymiary([2635, 3000, 4200, 5700, 7200, 8700, 10200, 11525], -9790, s, "x")
    r.wymiary([9275, 11250, 12300, 13445], -14620, s, "x")
    r.wymiary([-12613, -13760, -15060, -16360, -17305], 12720, s, "y")
    r.wymiary([-13185, -11530, -10070, -8574], 9650, s, "y")
    # tabele
    gr = {}
    for q in m.inst["oprawy"]:
        gr.setdefault(_grupa(q), []).append(q)
    wi = [[k, str(len(v)), m.kat[v[0]["typ"]]["nazwa"].split(",")[0], f"{v[0]['lm']}" + (f" + {v[0]['gora']}↑" if v[0].get("gora") else ""), f"{v[0].get('rozsyl', '—')}", v[0]["cct"].replace("(dim-to-warm)", "dtw"), v[0]["cri"].split(",")[0], v[0]["ster"].replace("nowy DIM z rezerwy R-AUT (oś komunikacji)", "DIM z rezerwy R-AUT").replace("nowy DIM (oś komunikacji, z Ku4)", "DIM z rezerwy R-AUT")] for k, v in gr.items()]
    wi += [[l["id"], "—", "profil / taśma LED 24 V", f"{l['lm_m']}/m", "—", l["cct"].split("(")[0], l["cri"], l["ster"]] for l in m.inst["led"]]
    y = r.tabela(X0, 574, [("Grupa", 13), ("Szt.", 8), ("Oprawa", 58), ("lm", 20), ("°", 8), ("Barwa", 26), ("CRI", 11), ("Sterowanie", 37)], wi, 2.0, .8, "ZESTAWIENIE OPRAW")
    st = {n: o.strefy(n) for n in (sc, "Gotowanie", "Kolacja")}
    f = lambda q: f"{q['Em']} / {q['U0']:.2f}".replace(".", ",") + ("" if q["ok"] is None else " ✓" if q["ok"] else " ✗")
    wi = [[a["strefa"], f"{a['z'] / 1000:.2f}".replace(".", ","), f"{a['cel'][0]} / {a['cel'][1]}".replace(".", ","), f(a), f(b), f(c)] for a, b, c in zip(*st.values())]
    y = r.tabela(X0, y - 5, [("Strefa", 62), ("z [m]", 12), ("Cel Em/U0", 22), ("Pełne", 28), ("Gotowanie", 28), ("Kolacja", 29)], wi, 2.0, .9, "OBLICZENIA [lx / —]   MF 0,8, ρ 0,5")
    sceny = list(m.inst["sceny"])
    ob = ["Ku1b", "Ku2", "Ku3", "Ku4a", "Ku5", "J1", "J2", "J3", "J4a", "S1a", "S1b", "S2a", "S3", "S4"]
    wi = [[g.rstrip("ab") if g not in ("S1a", "S1b") else g] + [f"{round(m.inst['sceny'][n].get(g, 1.0) * 100)}" for n in sceny] for g in ob]
    y = r.tabela(X0, y - 5, [("Grupa", 20)] + [(n.split(" (")[0], 24) for n in sceny], wi, 2.0, .8, "SCENY [% strumienia]")
    y -= 5
    r.pt("ZASADY", X0, y - 3, 2.5, gr=True)
    y -= 5
    for t in ("1. Bez sufitów podwieszanych; puszki wtapiane w strop wg wymiarów tego arkusza, poza nadciągiem Poz-0.1.", "2. Oprawa ≥ 40 cm od nawiewu, ≥ 50 cm od czujki; bez opraw punktowych nad głowami siedzących (≥ 60 cm).",
              "3. LED tylko w maskownicach karniszy, zabudowie TV, cokole, witrynie, pod półkami i noskami stopni.", "4. Norma PN-EN 12464-1 dotyczy miejsc pracy — w domu cele przyjęto jako zalecenie (E4B, akceptacja inwestora)."):
        y = r.pakapit(t, X0, y, 181, 1.9) - .5
    R.legenda(r, X0, y - 8, ["S-DL", "S-DL-W", "S-SPOT", "S-MW", "S-DYM"])
    yy = R.legenda(r, X0 + 92, y - 8, ["S-NAWIEW", "S-WYWIEW", "S-AP", "S-GL"], tytul="")
    r.p.add_line((X0 + 93, yy + 1), (X0 + 101, yy + 1), dxfattribs={"layer": "O-LED"})
    r.pt("profil LED (opis przy linii)", X0 + 104, yy - .4, 2.0)
    r.p.add_line((X0 + 1, yy - 5.2), (X0 + 9, yy - 5.2), dxfattribs={"layer": "O-IZOLUKSY"})
    r.pt("izoluksy 100 / 200 / 300 / 500 lx, scena pełna", X0 + 12, yy - 6.6, 2.0)
    return r


# ================================================================= P-E-01
def e01(m):
    s = SK
    r = _tlo("P-E-01", "Instalacja elektryczna — gniazda, siła, sterowanie", "Punkty w licach wykończonych ścian; h — oś puszki od posadzki gotowej [cm]; oznaczenia i kable wg PW rev2", "Elektryka", m)
    el = [p for p in m.inst["punkty"] if p["br"] in ("gniazda", "sila", "sterowanie") and p["typ"] not in ("TT-OBECNOSC",)]
    px = _punkty(r, m, el, s)
    # trasy pętli (od gniazda do gniazda) i strzałki do rozdzielnicy
    poz = {p["id"]: p for p in m.inst["punkty"]}
    for p in el:
        if p.get("od") in poz:
            a, b = poz[p["od"]]["xy"], p["xy"]
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            d = math.dist(a, b) or 1
            n = (-(b[1] - a[1]) / d, (b[0] - a[0]) / d)
            r.m.add_lwpolyline([(a[0], a[1]), (mx + n[0] * 120, my + n[1] * 120), (b[0], b[1])], dxfattribs={"layer": "E-TRASA"})
    for n in m.inst["napedy"]:
        R.sym_prost(r, n["xy"], 0, s, "M", "E-SILA", 3.2, 2.6)
    sc = unary_union([m.obrys_scian(), unary_union([box(*q["rect"]) for q in m.ar["otwory"].values()])])
    prz = unary_union([sc])
    for p in el:
        ob = p["obwod"].replace("RA-", "") if p["obwod"].startswith("RA") else "SELV"
        li = [p["id"] + ("" if p["zrodlo"] != "pilotaż" else " *"), f"h {p['z'] / 10:.0f} • {ob}"]
        if p["kabel"] not in ("nowy", "—"):
            li.append(p["kabel"])
        r.opis(li, px[p["id"]], s, 1.8, KOLOR[p["br"]], 3.6, prz, pole=_pole(m, p["pom"]))
    for n in m.inst["napedy"]:
        r.opis([n["id"], "Q06 • " + n["kabel"]], n["xy"], s, 1.8, "E-SILA", 4.0, prz)
    # wymiary położenia gniazd kuchennych
    r.wymiary([-13185, -12890, -12270, -11280, -9870, -8975], 4330, s, "y")
    r.wymiary([2635, 3170, 3561, 4261, 5710], -10420, s, "x")
    r.wymiary([-13200, -13467, -16700, -17305], 8560, s, "y", 8780)
    r.wymiary([-12613, -13100, -13380, -14670, -15350, -17305], 13880, s, "y", 13660, strona=-1)
    y = 574
    wi = [[p["id"], p["pom"], p["opis"], f"{p['z'] / 10:.0f}", p["obwod"].replace("— (SELV 24 V z PS24)", "SELV 24 V"), p["przewod"].replace("YDYp ", "YDYp "), p["kabel"]] for p in el]
    y = r.tabela(X0, y, [("ID", 12), ("Pom.", 10), ("Opis", 76), ("h", 8), ("Obwód", 19), ("Przewód", 33), ("Kabel", 23)], wi, 1.8, .45, "PUNKTY (h w cm)")
    wi = [[c["id"], c["phase"], c["load"], c["prot"], c["rcd"], c["cable"]] for c in m.inst["obwody"]]
    y = r.tabela(X0, y - 4, [("Obwód", 15), ("Faza", 13), ("Odbiory", 68), ("Zabezp.", 18), ("RCD", 36), ("Przewód", 31)], wi, 1.8, .45, "OBWODY STREFY (R-AUT; opisy po zmianach P-20…P-22)")
    y -= 4
    r.pt("UWAGI", X0, y - 3, 2.5, gr=True)
    y -= 5
    for t in ("1. * — położenie skorygowane w pilotażu (rejestr P-13…P-17); wpisać do rewizji PW elektryki.", "2. GN20 pod zlewem w wykonaniu IP44, 31 cm od podejść wody. GN22 okapu przez stycznik K-OK (blokada przy rozgrzanym kominku).",
              "3. Obwody gniazd i oświetlenia za RCD 30 mA (PN-HD 60364-4-41). Trasy poza pętlami — wg PW rev2.", "4. Rysunek koordynacyjny pilotażu — nie zastępuje projektu podpisanego przez osobę z uprawnieniami."):
        y = r.pakapit(t, X0, y, 181, 1.9) - .5
    R.legenda(r, X0, y - 8, ["S-GN1", "S-GN2", "S-GN1-IP44", "S-3F", "S-NAPED"])
    R.legenda(r, X0 + 92, y - 8, ["S-KL1", "S-KL2", "S-KL4", "S-PN"], tytul="")
    r.pt("Liczba w symbolu — liczba gniazd lub klawiszy; * — położenie zmienione w pilotażu.", X0, y - 48, 1.9)
    r.tekst("→ R-AUT (1.14)", (2080, -9300), 2.5, s, "MR", "E-OPIS", gr=True, rot=0)
    return r


# ================================================================= P-T-01
def t01(m):
    s = SK
    r = _tlo("P-T-01", "Teletechnika, SSWiN i automatyka", "LAN, Wi-Fi, audio, czujki SATEL, czujniki temperatury/CO₂/obecności, panele; adresy po zmianach P-20…P-22 (boneIO / ESPHome / Home Assistant)", "Teletechnika i automatyka", m)
    pk = [p for p in m.inst["punkty"] if p["br"] in ("lan", "sswin", "hvac") or p["typ"] in ("EL-KL", "EL-PANEL-10", "TT-OBECNOSC")]
    for p in pk:                                                            # pola widzenia czujek PIR (12 m, 90°)
        if p["typ"] == "EL-PIR":
            a0 = math.radians(p["rot"] - 90)
            f = Polygon([p["xy"]] + [(p["xy"][0] + 12000 * math.cos(a0 + math.radians(k)), p["xy"][1] + 12000 * math.sin(a0 + math.radians(k))) for k in range(-45, 46, 5)])
            from shapely.geometry import MultiPolygon
            vis = f.intersection(m.strefa_poly.difference(m.obrys_scian()))
            vis = next((q for q in getattr(vis, "geoms", [vis]) if q.distance(Point(p["xy"])) < 60), vis)
            r.linie(vis.boundary, "K-STREFA")
    px = _punkty(r, m, pk, s)
    prz = unary_union([m.obrys_scian(), unary_union([box(*q["rect"]) for q in m.ar["otwory"].values()])])
    for p in pk:
        st = p.get("ster", "—")
        li = [p["id"], R.opis_h(p)] + ([p["kabel"]] if p.get("kabel") not in (None, "nowy", "—") else [])
        w = "T-AUTOMATYKA" if p["typ"] == "TT-OBECNOSC" else KOLOR.get(p["br"], "T-LAN")
        r.opis(li, px[p["id"]], s, 1.8, w, 3.4, prz, pole=_pole(m, p["pom"]))
    wi = [[p["id"], p["pom"], p["opis"], R.opis_h(p).replace("h ", ""), str(p.get("ster", "—")), p["kabel"]] for p in pk]
    y = r.tabela(X0, 574, [("ID", 12), ("Pom.", 10), ("Funkcja", 70), ("h", 14), ("Adres / tor", 52), ("Kabel", 23)], wi, 1.8, .45, "PUNKTY")
    io = m.inst["moduly_io"][0]
    y = r.tabela(X0, y - 4, [("Moduł", 24), ("Wykorzystanie", 157)], [[q["module"], q["assign"]] for q in m.inst["moduly_io"]], 1.8, .5, "MODUŁY R-AUT (po zmianach P-19…P-22)")
    # schemat topologii
    y -= 6
    r.pt("TOPOLOGIA", X0, y - 3, 2.5, gr=True)
    y -= 8
    bl = [("RACK 1.14", 0, 0, 34), ("SW-A PoE+", 44, 0, 30), ("AP01, ZB01, PN3, PN4, HA1", 84, 0, 48), ("SW-B", 44, -11, 30), ("LAN03 (RTV)", 84, -11, 48), ("Home Assistant", 0, -22, 34), ("R-AUT: boneIO / ESPHome", 44, -22, 44), ("KL10, KL11, KL24, KL25, MW5, CZ4", 98, -22, 60),
          ("SATEL", 0, -33, 34), ("PIR03–04, KT08–11, DET03–06, ZA04–05", 44, -33, 70), ("AUDIO-1.14", 0, -44, 34), ("AU01, AU02 (strefa 1)", 44, -44, 44)]
    for t, dx, dy, w in bl:
        x, yy = X0 + dx, y + dy
        r.p.add_lwpolyline([(x, yy), (x + w, yy), (x + w, yy - 7), (x, yy - 7)], close=True, dxfattribs={"layer": "X-SCHEMAT"})
        r.pt(t, x + w / 2, yy - 3.5, 1.8, "MC")
    for a, b in (((34, 3.5), (44, 3.5)), ((74, 3.5), (84, 3.5)), ((74, 14.5), (84, 14.5)), ((39, 3.5), (39, 14.5)), ((39, 14.5), (44, 14.5)), ((17, 7), (17, 22)), ((34, 25.5), (44, 25.5)), ((88, 25.5), (98, 25.5)), ((17, 29), (17, 33)), ((34, 36.5), (44, 36.5)), ((34, 47.5), (44, 47.5)), ((66, 29), (66, 33))):
        r.p.add_line((X0 + a[0], y - a[1]), (X0 + b[0], y - b[1]), dxfattribs={"layer": "X-SCHEMAT"})
    y -= 56
    r.pt("ZASADY", X0, y - 3, 2.5, gr=True)
    y -= 5
    for t in ("1. Sterowanie światłem działa lokalnie w ESPHome — bez Home Assistant i sieci.", "2. Zalanie (ZA04, ZA05) i czujki pożarowe działają sprzętowo przez SATEL.", "3. Okablowanie Cat.6 w gwiazdę do RACK; SELV 24 V i 230 V w osobnych puszkach i rurach.", "4. Linie przerywane — pola czujek PIR 90° / 12 m, orientacyjne — sprawdzić z kartą czujki; nie kierować na kominek i przeszklenia."):
        y = r.pakapit(t, X0, y, 181, 1.9) - .5
    R.legenda(r, X0, y - 8, ["S-KL1", "S-KL2", "S-KL4", "S-PN", "S-LAN2", "S-AP", "S-ZB", "S-GL"])
    R.legenda(r, X0 + 92, y - 8, ["S-MW", "S-DYM", "S-PIR", "S-KT", "S-ZALANIE", "S-T", "S-CO2"], tytul="")
    r.pt("Liczba w symbolu przycisku — liczba klawiszy.", X0, y - 66, 1.9)
    return r


# ================================================================= P-E-02 schemat
def e02(m):
    r = Rys("A2", "P-E-02", "Schemat zasilania i sterowania strefy dziennej", "Wycinek R-AUT: sekcja B1 (rezerwowana) i N; obwody, zabezpieczenia i przewody wg PW rev2", "Elektryka", "—", m)
    m_ = r.m
    S_ = {"layer": "X-SCHEMAT"}
    r.rzutnia(22, 12, 560, 370, (280, 185), 1)
    L = lambda a, b, w=25: m_.add_line(a, b, dxfattribs={**S_, "lineweight": w})
    T = lambda t, p, h=1.8, al="L", gr=False, rot=0: r.tekst(t, p, h, 1, al, "X-OPISY", gr=gr, rot=rot)
    ob = m.inst["obwody"]
    for sek, y0, tyt in (("B1", 352, "Sekcja B1 — zasilanie rezerwowane (BESS / agregat), z RG-Q32, YDY 5×10"), ("N", 172, "Sekcja N — zasilanie sieciowe, z RG-Q01, YDY 5×10")):
        kol = sorted([c for c in ob if c["bus"] == sek], key=lambda c: int(c["id"].split("Q")[1]))
        n = len(kol)
        dx = min(62, 540 / max(n, 1))
        L((8, y0), (8 + n * dx, y0), 100)
        T(tyt, (8, y0 + 4), 2.5, gr=True)
        for i, c in enumerate(kol):
            x = 8 + (i + .5) * dx
            L((x, y0), (x, y0 - 12))
            y = y0 - 12
            rc = c["rcd"]
            if rc.startswith("RCBO"):                                       # aparat zintegrowany — symbol przy wyłączniku
                L((x, y), (x, y - 9))
                T("30 mA typ A", (x + 5.5, y - 4), 1.8)
            else:
                m_.add_lwpolyline([(x - 4, y), (x + 4, y), (x + 4, y - 9), (x - 4, y - 9)], close=True, dxfattribs=S_)
                T("IΔ", (x, y - 4.5), 2.2, "MC", gr=True)
                for k, t in enumerate(_z(rc, 34)):
                    T(t, (x + 5.5, y - 2.5 - k * 2.8), 1.8)
            y -= 9
            L((x, y), (x, y - 7))
            y -= 7
            # wyłącznik nadprądowy
            L((x, y), (x - 3, y - 8), 35)
            m_.add_line((x - 1.2, y - 8.8 + .8), (x + 1.2, y - 8), dxfattribs=S_)
            L((x - 1.2, y - 9.2), (x + 1.2, y - 6.8))
            L((x - 1.2, y - 6.8), (x + 1.2, y - 9.2))
            T(c["prot"], (x + 5.5, y - 5), 2.2, gr=True)
            T(c["id"], (x + 5.5, y - 8.5), 2.0)
            y -= 8
            L((x, y), (x, y - 26))
            L((x - 1.5, y - 9), (x + 1.5, y - 7), 18)
            T(c["cable"].replace("(wewn.)", "wewn."), (x + 1.8, y - 13), 1.8)
            T(f"{c['phase']}  {c['p_kw']:g} kW".replace(".", ","), (x + 1.8, y - 16.5), 1.8)
            y -= 26
            m_.add_lwpolyline([(x - dx / 2 + 2, y), (x + dx / 2 - 2, y), (x + dx / 2 - 2, y - 23), (x - dx / 2 + 2, y - 23)], close=True, dxfattribs=S_)
            od = [p["id"] for p in m.inst["punkty"] + m.inst["oprawy"] + m.inst["led"] + m.inst["napedy"] if p["obwod"] == c["id"]]
            yy = y - 3
            for t in _z(c["load"], dx - 7)[:5]:
                T(t, (x - dx / 2 + 3.5, yy - 1.8), 1.8)
                yy -= 2.9
            if od:
                for t in _z("Strefa: " + ", ".join(od), dx - 7)[:4]:
                    r.tekst(t, (x - dx / 2 + 3.5, yy - 2.4), 1.8, 1, "L", "E-OPIS", gr=True)
                    yy -= 2.9
    # sterowanie: adres modułu → grupa odbiorów
    ad = {}
    for q in m.inst["oprawy"] + m.inst["led"] + m.inst["napedy"]:
        ad.setdefault(q["ster"].replace("nowy DIM z rezerwy R-AUT (oś komunikacji)", "DIM z rezerwy R-AUT").replace("nowy DIM (oś komunikacji, z Ku4)", "DIM z rezerwy R-AUT").split(" (")[0], []).append(q["id"])
    if "jw." in ad:
        ad.setdefault("DIM z rezerwy R-AUT", []).extend(ad.pop("jw."))
    wi = [[k, ", ".join(sorted(set(v)))] for k, v in sorted(ad.items())]
    pol = (len(wi) + 1) // 2
    r.tabela(24, 92, [("Wyjście (R-AUT)", 52), ("Odbiór", 70)], wi[:pol], 2.0, .8, "STEROWANIE — WYJŚCIA boneIO / DIM / PWM")
    r.tabela(152, 92, [("Wyjście (R-AUT)", 52), ("Odbiór", 70)], wi[pol:], 2.0, .8, "cd.")
    wi = [[p["id"], p["ster"]] for p in m.inst["punkty"] if p["typ"] in ("EL-KL", "TT-OBECNOSC")]
    r.tabela(280, 92, [("Wejście", 14), ("Adres", 100)], wi, 2.0, .8, "WEJŚCIA — przyciski i czujniki obecności (SELV 24 V)")
    return r


def _z(t, w):
    from .cad import zawin
    return zawin(t, 1.8, w)


# ================================================================= P-K-01
def k01(m):
    s = SK
    r = _tlo("P-K-01", "Koordynacja międzybranżowa strefy dziennej", "Nałożenie branż z jednego modelu; strefy użytkowe i serwisowe z metadanych biblioteki; wyniki kontroli automatycznej", "Koordynacja", m)
    for rodz, col in (("uzyt", (90, 150, 90)), ("serw", (200, 130, 40))):
        for e in m.elementy:
            k = e.meta.get("kat")
            if not isinstance(k, dict) or k["kat"] not in ("agd", "armatura", "rtv", "meble") or (k["mont"] == "blat" and e.id not in ("K-PLYTA", "K-ZLEW")):
                continue
            for b in k.get(rodz, []):
                from .model import strefa
                g = strefa(b, e.xyz, e.rot)[0].intersection(m.strefa_poly)
                if not g.is_empty:
                    for q in ([g] if g.geom_type == "Polygon" else g.geoms):
                        x = r.m.add_lwpolyline(list(q.exterior.coords), dxfattribs={"layer": "K-STREFA", "lineweight": 18})
                        x.rgb = col
    for o in m.inst["oprawy"]:
        R.sym_oprawa(r, o, s)
    for w in m.inst["wentylacja"]:
        R.sym_went(r, w["xy"], s, w["rodzaj"])
    _punkty(r, m, m.inst["punkty"], s)
    for p in m.inst["wodkan"]:
        R.sym_okrag(r, p["xy"], s, {"ZW": "Z", "CW": "C", "K": "K"}[p["medium"]], "S-WODKAN", 1.6, 1.4)
    b = m.ar["belki"]["Poz-0.1"]["rect"]
    g = box(*b).intersection(box(9005, -14000, 13460, -12000))
    r.wypelnij(g, desen="ANSI31", skala=1.5 * s, w="K-STREFA")
    r.opis(["Poz-0.1 — bez puszek wtapianych"], ((b[0] + b[2]) / 2 - 1300, b[1]), s, 1.8, "K-STREFA", 3)
    w = K.Kontrola(m).wszystko()
    um = [q for q in w if q["wynik"] != "OK"]
    miejsca = {"Za krzesłami płd. do lica okna O6": (7950, -12960), "Szezlong – stolik kawowy": (11000, -15550), "Blat roboczy zlew – płyta": (2940, -11640), "Półki nad blatem spiżarni": (6150, -8300), "P-ROBOT": (6060, -7250)}
    lp = []
    for i, q in enumerate(um, 1):
        p = miejsca.get(q["id"])
        if p:
            r.numer(f"U{i}", p, s, 2.8, 2.0, w="K-KOLIZJA")
        lp.append([f"U{i}", q["kat"], q["opis"] if q["opis"] == q["id"] else f"{q['id']}: {q['opis']}", q["wartosc"], q["wymog"]])
    y = r.tabela(X0, 574, [("Nr", 9), ("Rodzaj", 22), ("Uwaga", 88), ("Jest", 18), ("Wymóg / zalecenie", 44)], lp, 2.0, .9, "UWAGI KOORDYNACYJNE (bez kolizji twardych)")
    pod = K.podsumowanie(w)
    y = r.tabela(X0, y - 5, [("Kontrola", 60), ("OK", 20), ("Uwagi", 20), ("Błędy", 20)], [[k, v["OK"], v["UWAGA"], v["BŁĄD"]] for k, v in pod.items()], 2.0, .8, "WYNIK KONTROLI AUTOMATYCZNEJ")
    zm = [z for z in m.pr["rejestr_zmian"]]
    y = r.tabela(X0, y - 5, [("Nr", 11), ("Gdzie", 46), ("Jest (pilotaż)", 93), ("Rej.", 10), ("Status", 21)], [[z["id"], z["gdzie"], z["jest"], z["rejestr"], z["status"]] for z in zm], 1.9, .7, "ROZBIEŻNOŚCI WYKRYTE W PILOTAŻU")
    y -= 4
    r.pt("LEGENDA", X0, y - 3, 2.5, gr=True)
    y = r.pakapit("Zielone — strefy użytkowe, pomarańczowe — strefy serwisowe. Symbole branż jak na P-O-01, P-E-01, P-T-01. Z / C / K — zimna, ciepła woda, kanalizacja. MW — czujnik obecności, D — czujka, G — głośnik.", X0, y - 5, 181, 1.9)
    return r


REJ = {"P-O-01": o01, "P-E-01": e01, "P-E-02": e02, "P-T-01": t01, "P-K-01": k01}
