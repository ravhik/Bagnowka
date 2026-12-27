# -*- coding: utf-8 -*-
"""Teren i ogród ↔ dom: kontrola połączeń instalacji zewnętrznych z domem, wyciągi instalacji i publikacja opracowania ogrodu E6.

Dane wejściowe (tylko odczyt):
  01_Baza_Domu/instalacje/teren_ogrod.yaml — interfejs ogród ↔ dom (SSOT): punkty, obwody, kanały modułów, przyłącza, sondy;
  02_Kondygnacje/03_Zewnetrze/teren.yaml — karta strefy (rewizja, arkusze, decyzje);
  01_Baza_Domu/budynek.yaml + Srodowisko/dane/architektura.yaml — ściany parteru, trzpienie, urządzenia (SOL), piony (KS1);
  01_Baza_Domu/instalacje/{wod_kan,elektryka_sh}.yaml, 01_Baza_Domu/{katalog_produktow,standardy}.yaml;
  00_Wejscie/Projekt wykonawczy rev2/Zestawienia/Obwody.csv — rejestr obwodów rev2;
  Srodowisko/narzedzia/pt2/obliczenia_pt2.py — numery obwodów RG użyte w obliczeniach PT02 (czytany jako tekst);
  model ogrodu: e6.py, e6_osw.py, e6_naw.py (ten katalog).
Wyniki:
  02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md — wyciąg strefy: kontrole, punkty, grupy, kanały, rejestr E6;
  sekcja „5. Połączenia z terenem i ogrodem” w wyciągach pomieszczeń parteru (sekcja_pokoju, wywołuje scal_dom.py);
  publikacja (publikuj): 03_Projekt_Techniczny_Domu/07_Zagospodarowanie_Terenu_i_Ogrod/ i bramki 03_Zewnetrze/01_funkcja, 02_zielen, 03_instalacje.
Uruchomienie samodzielne:  Srodowisko\\.venv\\Scripts\\python.exe -X utf8 Srodowisko\\narzedzia\\ogrod\\teren_dom.py [--wyciag] [--publikuj]
Kod wyjścia 1, gdy którakolwiek kontrola ma wynik NIE.
"""
import argparse
import csv
import functools
import filecmp
import math
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

import yaml
from shapely.geometry import LineString, Point, box

ROOT = Path(__file__).resolve().parents[3]
GEN = Path(__file__).resolve().parent
D_BAZA = ROOT / "01_Baza_Domu"
F_TEREN = D_BAZA / "instalacje" / "teren_ogrod.yaml"
D_ZEW = ROOT / "02_Kondygnacje" / "03_Zewnetrze"
F_STREFA = D_ZEW / "teren.yaml"
D_TECH7 = ROOT / "03_Projekt_Techniczny_Domu" / "07_Zagospodarowanie_Terenu_i_Ogrod"
D_BUILD = ROOT / "Srodowisko" / "_build" / "ogrod"
F_OBWODY = ROOT / "00_Wejscie" / "Projekt wykonawczy rev2" / "Zestawienia" / "Obwody.csv"
F_OBL_PT2 = ROOT / "Srodowisko" / "narzedzia" / "pt2" / "obliczenia_pt2.py"
F_ARCH = ROOT / "Srodowisko" / "dane" / "architektura.yaml"

TOL_XY = 1.0          # mm — model ogrodu ↔ baza
TOL_PWK = 10.0        # mm — lico ocieplenia w modelu domu ↔ linie ocieplenia PW K K-2 (odczyt wektorów PDF ± 5 mm, budynek.yaml)
TOL_LICO = 1.0        # mm — obrys w modelu ogrodu ↔ lico z modelu domu (rev. I: ogród liczy obrys z modelu domu, więc różnica = błąd)
F_PWK = ROOT / "00_Wejscie" / "PW konstrukcji.pdf"
F_STD_CAD = ROOT / "Srodowisko" / "szablony" / "standard.yaml"
PIS_MIN = 1.8         # mm na papierze — szablony/standard.yaml (pismo.min_wys)
RAY = 800.0           # mm — długość sprawdzanego odcinka przepustu od lica elewacji w głąb domu (ocieplenie 200–250 + mur 240 + zapas)
REZERWA_MIN = 30.0    # % — standardy.yaml, zasady_stale: „rezerwy modułów >= 30%”
BRAMKI = {"01_funkcja": ("E6-01", "E6-07"),
          "02_zielen": ("E6-02", "E6-04", "E6-08", "E6-09", "E6-10", "E6-11", "E6-12"),
          "03_instalacje": ("E6-03", "E6-05", "E6-06")}


def _yaml(p):
    return yaml.safe_load(Path(p).read_text(encoding="utf-8")) or {}


def _lista(v):
    if v is None:
        return []
    return list(v) if isinstance(v, (list, tuple)) else [v]


def _xy(p):
    return f"{p[0]:.0f}, {p[1]:.0f}"


def _n(v, d=1):
    """Liczba w zapisie polskim (przecinek dziesiętny)."""
    return f"{v:.{d}f}".replace(".", ",")


def _punkty(n):
    return "punkt" if n == 1 else ("punkty" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "punktów")


def _md(s):
    return str(s).replace("|", "/").replace("\n", " ")


def wczytaj():
    T = _yaml(F_TEREN)
    S = _yaml(F_STREFA) if F_STREFA.exists() else {}
    return T, S


# ================================================================================================ model ogrodu
def model():
    """Dane z modelu ogrodu E6 potrzebne do kontroli (import modułów e6 z tego katalogu)."""
    if str(GEN) not in sys.path:
        sys.path.insert(0, str(GEN))
    import e6 as G
    import e6_naw as N
    import e6_osw as O
    epts = {k: p for k, p, _ in G.EPTS}
    pts = {}
    pts.update({("GN", k): p for k, p, _ in G.GN})
    pts.update({("SLUPKI", k): v["xy"] for k, v in G.SLUPKI.items()})
    pts.update({("EPTS", k): p for k, p in epts.items()})
    pts.update({("ZO", k): p for k, p in G.ZO.items()})
    pts.update({("PROBES", k): p for k, p in G.PROBES.items()})
    for nm in ("W19", "GARDEN_OUT", "SO", "NAW", "ZD_C", "SOL_IN", "COLL"):
        pts[(nm, None)] = getattr(G, nm)
    pts[("DOL_LINE", None)] = G.DOL_LINE[0]
    pts[("SEWER", None)] = G.SEWER[0]
    pts[("CRATES", None)] = tuple(round(v) for v in G.CRATES.centroid.coords[0])
    pts[("SZ_TANK", None)] = tuple(round(v) for v in G.SZ_TANK.centroid.coords[0])
    pts[("KLAWISZ", None)] = O.KLAWISZ["xy"]
    hs = N.build()
    secs = N.sections(hs)[0]
    min_sc = {g: min((d[g] for _, _, d in O.SCENES if g in d), default=None) for g in O.GROUPS}
    pr, pp = G.probe_check()
    return dict(G=G, O=O, pts=pts, lamps={l["id"]: l for l in O.PTS}, cables=G.CABLES, trench=G.trench_len,
                groups=O.GROUPS, gpower=O.group_power(), min_scene=min_sc, sections={r["sec"]: r for r in secs},
                probes=pr, probe_pairs=pp, bld=G.BLD, acz=G.ACZ.bounds, slupki=G.SLUPKI,
                kable24={r["kabel"]: r for r in O.zasilanie_24v()}, zasilacze={z["zasilacz"]: z for z in O.zasilacze()}, pwm=O.PWM, moduly_pwm=O.moduly_pwm(),
                klawisz=O.KLAWISZ, rho=O.RHO, du_max=O.DU_MAX, zero=G.ZERO, rev=G.REV)


def _model_xy(M, kid, item):
    m = item.get("model")
    if not m:
        return None
    if ":" in m:
        m, kid = m.split(":", 1)
    if m == "SLUPKI" and kid == "JAC":
        kid = "SL3"
    for key in ((m, kid), (m, None)):
        if key in M["pts"]:
            return M["pts"][key]
    return "BRAK"


# ================================================================================================ dane domu
def _sciany_parteru():
    B = _yaml(D_BAZA / "budynek.yaml")
    A = _yaml(F_ARCH) if F_ARCH.exists() else {}
    rd = []
    for src in (B.get("sciany", {}), A.get("sciany", {})):
        for k, s in src.items():
            if s.get("kond", 0) != 0:
                continue
            for r in s.get("rdzen") or []:
                rd.append((k, s.get("klasa", ""), box(*r)))
    tz = []
    for k, r in (B.get("trzpienie", {}).get("parter") or {}).items():
        for q in (r if isinstance(r[0], list) else [r]):
            tz.append((k, box(*q)))
    oc = []
    for src in (B.get("sciany", {}), A.get("sciany", {})):
        for k, s in src.items():
            if s.get("kond", 0) == 0 and s.get("klasa") == "zewn":
                for r in (s.get("ociep") or []) + (s.get("rdzen") or []):
                    oc.append((k, r))
    return B, rd, tz, oc


def _przepust(p, bld, rd, tz):
    """Odcinek od punktu na elewacji w głąb domu (prostopadle do najbliższej krawędzi obrysu modelu ogrodu) i co przecina."""
    ext = bld.exterior
    best = None
    cs = list(ext.coords)
    for a, b in zip(cs[:-1], cs[1:]):
        d = LineString([a, b]).distance(Point(p))
        if best is None or d < best[0]:
            best = (d, a, b)
    _, a, b = best
    if a[0] == b[0]:
        n = (1, 0) if bld.contains(Point(a[0] + 50, (a[1] + b[1]) / 2)) else (-1, 0)
        q0 = (a[0], p[1])
    else:
        n = (0, 1) if bld.contains(Point((a[0] + b[0]) / 2, a[1] + 50)) else (0, -1)
        q0 = (p[0], a[1])
    seg = LineString([q0, (q0[0] + n[0] * RAY, q0[1] + n[1] * RAY)])
    walls = {}
    for k, kl, g in rd:
        if seg.intersects(g):
            walls[k] = max(walls.get(k, 0.0), seg.intersection(g).length)
    trz = sorted({k for k, g in tz if seg.intersects(g)})
    return walls, trz


# ================================================================================================ kontrole
def kontrole(T, M=None):
    """Lista wyników: dict(nr, nazwa, wynik OK/UWAGA/NIE, opis, adresat, id)."""
    M = M or model()
    R = []

    def add(nr, nazwa, wynik, opis, adresat="—", ids=()):
        R.append(dict(nr=nr, nazwa=nazwa, wynik=wynik, opis=opis, adresat=adresat, ids=list(ids)))

    E, W, P = T["elektryka"], T["wod_kan"], T["dolne_zrodlo_pc"]
    # --- KT-01 położenia: baza ↔ model ogrodu
    items = [(k, v) for sec in (E["punkty"], W["punkty"], P["sondy"]) for k, v in sec.items()]
    items += [("przejście solanki", P["przejscie_do_domu"]), ("kolektor w gruncie", P["kolektor_w_gruncie"])]
    zle, brak = [], []
    for k, v in items:
        mxy = _model_xy(M, k, v)
        if mxy is None:
            continue
        if mxy == "BRAK":
            brak.append(k)
        elif math.dist(mxy, v["xy"]) > TOL_XY:
            zle.append(f"{k}: baza ({_xy(v['xy'])}) ≠ model ({_xy(mxy)})")
    for k, v in E.get("oprawy_na_elewacji", {}).items():
        l = M["lamps"].get(k)
        if not l:
            brak.append(k)
        elif math.dist(l["xy"], v["xy"]) > TOL_XY or abs(l["h"] - v["h"]) > TOL_XY:
            zle.append(f"{k}: baza ({_xy(v['xy'])}, h {v['h']}) ≠ model ({_xy(l['xy'])}, h {l['h']})")
    for k, v in E["trasy_kablowe"].items():
        c = M["cables"].get(k)
        if not c:
            brak.append(k)
            continue
        if math.dist(c[0], v["start"]) > TOL_XY or abs(M["trench"]([c]) - v["dl_m"]) > 0.05 + 1e-9:          # trench_len zwraca metry
            zle.append(f"{k}: baza start ({_xy(v['start'])}), {v['dl_m']} m ≠ model ({_xy(c[0])}), {M['trench']([c]):.1f} m")
    for k, v in E["oswietlenie_grupy"].items():
        if k not in M["gpower"]:
            brak.append(k)
            continue
        if abs(M["gpower"][k] - v["moc_W"]) > 0.1:
            zle.append(f"grupa {k}: baza {v['moc_W']} W ≠ model {M['gpower'][k]:.1f} W")
        pw = M["pwm"].get(k)
        if pw and (v.get("wyjscie") != f"{pw[0]}.{pw[1]}" or v.get("obwod") != pw[2]):
            zle.append(f"grupa {k}: baza {v.get('wyjscie')} / {v.get('obwod')} ≠ model {pw[0]}.{pw[1]} / {pw[2]}")
    for k, v in E.get("kable_24V", {}).items():                              # D2 A: kable 24 V z zasilacza w RG
        r = M["kable24"].get(k)
        if not r or r["D2"] != "A":
            brak.append(k)
        elif v["przewod"] != r["przewod"] or abs(v["dl_m"] - r["L"]) > 0.05 + 1e-9 or abs(v["du_pct"] - r["du"]) > 0.005 + 1e-9 or v["kanaly"] != r["kanaly"]:
            zle.append(f"{k}: baza {v['przewod']}, {v['dl_m']} m, ΔU {v['du_pct']} %, {v['kanaly']} ≠ model {r['przewod']}, {r['L']:.1f} m, ΔU {r['du']:.2f} %, {r['kanaly']}")
    for k, v in E.get("zasilacze_lokalne", {}).items():                      # D2 C: zasilacze lokalne ze wzmacniaczem PWM
        r, z = M["kable24"].get(k), M["zasilacze"].get(k)
        if not r or not z or r["D2"] != "C":
            brak.append(k)
        elif (v["moc_W"] != z["Pn"] or abs(v["obciazenie_W"] - z["W"]) > 0.1 or v["kanaly"] != r["kanaly"] or abs(v["sygnal_m"] - r["L"]) > 0.05 + 1e-9
              or abs(v["du_pct"] - r["du"]) > 0.005 + 1e-9 or abs(v["du_z_RG"] - r["du_rg"]) > 0.005 + 1e-9):
            zle.append(f"{k}: baza {v['moc_W']} W / {v['obciazenie_W']} W, {v['kanaly']}, Cat.6 {v['sygnal_m']} m, ΔU {v['du_pct']} % ≠ model {z['Pn']} W / {z['W']} W, {r['kanaly']}, {r['L']:.1f} m, ΔU {r['du']:.2f} %")
    for k, v in E.get("zasilacze_24V", {}).items():
        z = M["zasilacze"].get(k)
        if not z:
            brak.append(k)
        elif (v["moc_W"], v["obwod"], v["modul"]) != (z["Pn"], z["obwod"], z["modul"]) or abs(v["obciazenie_W"] - z["W"]) > 0.1:
            zle.append(f"{k}: baza {v['moc_W']} W, {v['obwod']}, {v['modul']}, {v['obciazenie_W']} W ≠ model {z['Pn']} W, {z['obwod']}, {z['modul']}, {z['W']} W")
    for mod in {p[0] for p in M["pwm"].values()}:
        kan = {g: c for g, c in ((g, p[1]) for g, p in M["pwm"].items() if p[0] == mod)}
        baza = {v: k for k, v in E["sterowanie"].get(mod, {}).items() if k.startswith("CH")}
        if baza != kan:
            zle.append(f"{mod}: kanały w bazie {baza} ≠ model {kan}")
    ax = T["klimatyzacja"]["AC-Z"]["box"]
    if max(abs(a - b) for a, b in zip(ax, M["acz"])) > TOL_XY:
        zle.append(f"AC-Z: baza {ax} ≠ model {[round(v) for v in M['acz']]}")
    # kompletność: każdy punkt modelu ogrodu, który wymaga instalacji domu, jest w bazie
    znane = set(E["punkty"]) | set(W["punkty"]) | set(P["sondy"]) | set(E["trasy_kablowe"]) | set(E["oswietlenie_grupy"]) | set(E.get("oprawy_na_elewacji", {})) \
        | set(E.get("kable_24V", {})) | set(E.get("zasilacze_24V", {})) | set(E.get("zasilacze_lokalne", {}))
    wymagane = {k for (m, k) in M["pts"] if m in ("GN", "SLUPKI", "EPTS", "ZO", "PROBES") and k} | set(M["cables"]) | set(M["groups"]) \
        | {k for k, l in M["lamps"].items() if l["grp"] in ("EL", "ELW")} | set(M["kable24"]) | set(M["zasilacze"]) | {M["klawisz"]["id"]}
    poza = sorted(wymagane - znane)
    ok = not zle and not brak and not poza
    add("KT-01", "Baza instalacji terenu = model ogrodu E6 (położenia ±1 mm, trasy, moc i kanały grup, kable 24 V, zasilacze, kompletność)", "OK" if ok else "NIE",
        (f"{len(items) + len(E.get('oprawy_na_elewacji', {}))} {_punkty(len(items) + len(E.get('oprawy_na_elewacji', {})))}, {len(E['trasy_kablowe'])} tras, {len(E['oswietlenie_grupy'])} grup, "
         f"{len(E.get('kable_24V', {}))} kabli 24 V z RG, {len(E.get('zasilacze_lokalne', {}))} zasilacze lokalne, {len(E.get('zasilacze_24V', {}))} zasilacz w RG — zgodne"
         if ok else "; ".join(zle + [f"brak w modelu: {', '.join(brak)}"] * bool(brak) + [f"brak w bazie: {', '.join(poza)}"] * bool(poza))),
        "projektant ogrodu / koordynator" if not ok else "—")

    # --- KT-02 nawadnianie
    zle = [f"{s}: baza q {v['q']} / p {v['p']} ≠ model {M['sections'][s]['q']:.2f} / {M['sections'][s]['need']:.1f}"
           for s, v in W["nawadnianie"].items() if s not in M["sections"] or abs(M["sections"][s]["q"] - v["q"]) > 0.005 or abs(M["sections"][s]["need"] - v["p"]) > 0.05]
    zle += [f"sekcja {s} modelu nie ma w bazie" for s in M["sections"] if s not in W["nawadnianie"]]
    qmax = max(v["q"] for v in W["nawadnianie"].values())
    pmax = max(v["p"] for v in W["nawadnianie"].values())
    pomp = W["pompa_DZ-P"]
    pok = qmax <= pomp["q_m3h"] and pmax <= pomp["p_bar"]
    add("KT-02", "Nawadnianie: sekcje bazy = model; największa sekcja w zasięgu pompy DZ-P", "OK" if not zle and pok else "NIE",
        ("; ".join(zle) + " " if zle else "") + f"{len(W['nawadnianie'])} sekcji; max {_n(qmax, 2)} m³/h przy {_n(pmax)} bar ≤ pompa {_n(pomp['q_m3h'])} m³/h / {_n(pomp['p_bar'])} bar"
        + ("" if pok else " — PRZEKROCZONE"), "projektant IS (dobór pompy)" if not pok or zle else "—")

    # --- KT-03 obwody w rejestrze rev2
    rev2 = {r["Obwód"]: r for r in csv.DictReader(open(F_OBWODY, encoding="utf-8-sig"), delimiter=";")}
    uzyte = {}
    for sec in ("punkty", "oswietlenie_grupy"):
        for k, v in E[sec].items():
            for o in _lista(v.get("obwod")):
                if o not in ("—", "WLZ"):
                    uzyte.setdefault(o, []).append(k)
    uzyte.setdefault(T["klimatyzacja"]["AC-Z"]["obwod"], []).append("AC-Z")
    brak = sorted(o for o in uzyte if o not in rev2)
    add("KT-03", "Obwody terenu istnieją w rejestrze obwodów rev2 (Obwody.csv)", "OK" if not brak else "NIE",
        f"{len(uzyte)} obwodów: " + ", ".join(sorted(uzyte)) if not brak else "brak w rev2: " + ", ".join(brak), "projektant WE" if brak else "—")

    # --- KT-04 numeracja obwodów PT02 ↔ rev2
    stop = {"wewnętrzny", "zasilanie", "sekcji", "obwód", "rezerwa", "tylko", "miejsce", "szyna", "peszel", "zrzut", "rev2"}
    tok = lambda s: {w for w in re.findall(r"[0-9a-ząćęłńóśźż\-]+", s.lower()) if len(w) >= 3 and w not in stop and not w.isdigit()}
    pt2 = {}
    if F_OBL_PT2.exists():
        for o, d in re.findall(r"\('((?:RG|RA|RP|RPral|RP1)-Q\d+)',\s*'([^']+)'", F_OBL_PT2.read_text(encoding="utf-8")):
            pt2.setdefault(o, d)
    par = {}
    if F_OBL_PT2.exists():                                                   # rev. I: także zabezpieczenie i przekrój (typ błędu z KT-04 rev. H)
        for o, d, S_, zab in re.findall(r"\('((?:RG|RA|RP|RPral|RP1)-Q\d+)',\s*'([^']+)',\s*\d+,\s*\d+,\s*\d+,\s*\d+,\s*([\d.]+),\s*'([^']+)'", F_OBL_PT2.read_text(encoding="utf-8")):
            par.setdefault(o, (float(S_), zab.split()[0]))
    def _s_rev2(kabel):
        m_ = re.search(r"×\s*([\d,]+)", kabel)
        return float(m_.group(1).replace(",", ".")) if m_ else None
    konf = {o: d for o, d in pt2.items() if o in rev2 and not (tok(d) & tok(rev2[o]["Odbiór"]))}
    for o, (S_, zab) in par.items():
        if o in rev2 and o not in konf:
            r2 = rev2[o]
            if zab != r2["Zabezp."].replace("RCBO ", "").split()[0] or (_s_rev2(r2["Kabel"]) is not None and abs(S_ - _s_rev2(r2["Kabel"])) > 0.01):
                konf[o] = f"{pt2[o]} — {zab}, {_n(S_)} mm² (rev2: {r2['Zabezp.']}, {r2['Kabel']})"
    kog = {o: d for o, d in konf.items() if o in uzyte}
    inne = {o: d for o, d in konf.items() if o not in uzyte}
    opis = "; ".join(f"{o}: w obliczeniach PT02 „{d}”, w rev2 i w ogrodzie „{rev2[o]['Odbiór']}” ({rev2[o]['Zabezp.']}, {rev2[o]['Kabel']})" for o, d in kog.items())
    if inne:
        opis += (" | " if opis else "") + "poza ogrodem ta sama niezgodność: " + "; ".join(f"{o} PT02 „{d}” ↔ rev2 „{rev2[o]['Odbiór']}”" for o, d in inne.items())
    add("KT-04", "Obwody w obliczeniach PT02 (obliczenia_pt2.py) = rejestr rev2: numer i odbiór, zabezpieczenie, przekrój", "NIE" if kog else ("UWAGA" if inne else "OK"),
        opis or f"sprawdzono {len(pt2)} obwodów z obliczeń PT02 (w tym {len(par)} z zabezpieczeniem i przekrojem) — zgodne z rev2", "projektant WE — ujednolicić numerację przed PT instalacji" if konf else "—", ids=kog)

    # --- KT-05 moc oświetlenia na obwodach
    moc = {}
    for k, v in E["oswietlenie_grupy"].items():
        moc[v["obwod"]] = moc.get(v["obwod"], 0.0) + v["moc_W"]
    zle = [f"{o}: {w:.0f} W > {rev2[o]['P [kW]']} kW" for o, w in moc.items() if o in rev2 and w / 1000 > float(rev2[o]["P [kW]"].replace(",", "."))]
    add("KT-05", "Moc opraw ogrodu na obwodach ≤ moc obwodu przyjęta w rev2", "OK" if not zle else "NIE",
        "; ".join(f"{o}: {_n(w)} W (rev2 {rev2[o]['P [kW]']} kW, {rev2[o]['Zabezp.']})" for o, w in sorted(moc.items()) if o in rev2) + (" — " + "; ".join(zle) if zle else "")
        + "; moc bez strat zasilaczy 24 V", "projektant WE" if zle else "—")

    # --- KT-06 sondy dolnego źródła
    kat = _yaml(D_BAZA / "katalog_produktow.yaml").get("produkty", {}).get(P["urzadzenie"], {})
    m = re.search(r"(\d+)\s*[×x]\s*(\d+)\s*m sond", str(kat.get("zrodlo", "")))
    n_kat, gl_kat = (int(m.group(1)), int(m.group(2))) if m else (None, None)
    gl = {v["glebokosc_m"] for v in P["sondy"].values()}
    zle_s = [f"{a} — {b}: {_n(d, 2)} m < {_n(dmin)} m" for a, b, d, dmin, okk in M["probes"] if not okk] + [f"{a}: {d} m" for a, d, okk in M["probe_pairs"] if not okk]
    ok = n_kat == len(P["sondy"]) and gl == {gl_kat} and not zle_s
    add("KT-06", "Sondy PC: liczba i głębokość = katalog; odległości S-01 (model ogrodu)", "OK" if ok else "NIE",
        f"{len(P['sondy'])} × {'/'.join(map(str, gl))} m (katalog {P['urzadzenie']}: {n_kat} × {gl_kat} m); kryteria S-01: {len(M['probes'])} odległości + {len(M['probe_pairs'])} rozstawów"
        + (" — wszystkie spełnione" if not zle_s else " — niespełnione: " + "; ".join(zle_s)), "projektant IS / ogrodu" if not ok else "—", ids=list(P["sondy"]))

    # --- KT-07 przejście solanki → kolektor SOL w 1.14 (z dopuszczalnym podejściem pod posadzką -1,5 m do narożnika SE)
    B, rd, tz, oc = _sciany_parteru()
    sol = B.get("instalacje", {}).get("urzadzenia", {}).get("SOL", {})
    sx0, sy0, _, sx1, sy1, _ = sol.get("box", [0] * 6)
    pz = P["przejscie_do_domu"]
    dx_sol = max(0.0, sx0 - pz["xy"][0], pz["xy"][0] - sx1)
    ok = sol.get("pom") == pz["pom"] and dx_sol <= 1200.0
    add("KT-07", "Przejście rur solanki trafia w ścianę pomieszczenia kolektora SOL (poza trzpieniem T-0.8, podejście pod płytą do SOL)", "OK" if ok else "NIE",
        f"przejście x {pz['xy'][0]:.0f} (pom. {pz['pom']}); kolektor SOL x {sx0:.0f}…{sx1:.0f} (pom. {sol.get('pom')}, podejście pod płytą {dx_sol:.0f} mm)", "projektant IS" if not ok else "—", ids=["przejście solanki"])

    # --- KT-08 źródło wody dla ogrodu w 1.14
    wk = _yaml(D_BAZA / "instalacje" / "wod_kan.yaml").get("sanitarne", {})
    zr = {k: v for k, v in wk.items() if "ogr" in str(v.get("opis", "")).lower()}
    wyj = W["punkty"]["WYJ-OG"]
    ok = wyj.get("zasilanie") in zr and zr[wyj["zasilanie"]]["pom"] == wyj["pom"] and W["punkty"]["DOL"]["pom"] == wyj["pom"]
    add("KT-08", "Linia ogrodowa i dolewka ZD wychodzą z pomieszczenia, w którym wod_kan.yaml ma zawór „wyjście ogród”", "OK" if ok else "NIE",
        f"WYJ-OG i DOL — pom. {wyj['pom']}; wod_kan.yaml: " + (", ".join(f"{k} ({v['pom']}, {v['opis']})" for k, v in zr.items()) or "brak zaworu dla ogrodu"),
        "projektant IS" if not ok else "—", ids=["WYJ-OG", "DOL"])

    # --- KT-09 kanalizacja sanitarna z pionu KS1
    ks = W["punkty"]["KS-ZB"]
    pion = B.get("instalacje", {}).get("piony", {}).get(ks.get("pion", ""), {})
    px = pion.get("rury", [[None]])[0][0]
    ok = px is not None and abs(px - ks["xy"][0]) <= 50 and pion.get("pom") == ks["pom"]
    add("KT-09", "Kanalizacja do zbiornika szczelnego startuje w osi pionu (budynek.yaml)", "OK" if ok else "NIE",
        f"KS-ZB x {ks['xy'][0]:.0f}, pion {ks.get('pion')} x {px} (pom. {pion.get('pom')})", "projektant IS" if not ok else "—", ids=["KS-ZB"])

    # --- KT-10 przepusty przez ściany domu
    przep = [(k, v.get("przepust_xy") or v["xy"]) for sec in (E["punkty"], E.get("oprawy_na_elewacji", {}), W["punkty"]) for k, v in sec.items() if v.get("przepust")]
    przep += [(k, v["start"]) for k, v in E["trasy_kablowe"].items() if v.get("przepust")]
    przep += [("przejście solanki", pz["xy"])] if pz.get("przepust") else []
    uw = []
    for k, p in przep:
        walls, trz = _przepust(p, M["bld"], rd, tz)
        why = []
        if not walls:
            why.append(f"za punktem nie ma muru na {_n(RAY / 1000)} m (naroże / samo ocieplenie)")
        if trz:
            why.append("przez trzpień " + ", ".join(trz))
        if len(walls) >= 2:
            why.append("na styku ścian " + " + ".join(sorted(walls)))
        if walls and max(walls.values()) > 300:
            why.append("wzdłuż ściany " + max(walls, key=walls.get) + f" ({max(walls.values()):.0f} mm w murze)")
        if why:
            uw.append((k, "; ".join(why)))
    add("KT-10", f"Przepusty instalacji ogrodu przez ściany parteru: w polu jednej ściany, poza trzpieniami ({len(przep)} miejsc)", "UWAGA" if uw else "OK",
        "; ".join(f"{k}: {w}" for k, w in uw) + (" — przesunąć albo potwierdzić z konstruktorem (rzut ścian parteru z budynek.yaml i architektura.yaml)" if uw else "") or "wszystkie przepusty w polu jednej ściany",
        "projektant WE / IS + konstruktor" if uw else "—", ids=[k for k, _ in uw])

    # --- KT-11 obrys budynku wg PW K: (a) model domu ↔ linie ocieplenia PW K K-2 (wektory PDF), (b) model ogrodu ↔ model domu
    pwk = _pwk_linie(12)
    obr = _lico_domu(oc)
    odch_k, brak_k = [], []
    for c, lo, hi, pion_, kier in obr:
        if hi - lo < 300:
            continue
        L_ = [(abs(cc - c), ov) for cc, ov in ((q[0], min(hi, q[2]) - max(lo, q[1])) for q in pwk[pion_]) if ov > 50 and abs(cc - c) <= 40]
        pokr = sum(ov for d_, ov in L_ if d_ <= TOL_PWK)
        if pokr < 0.4 * (hi - lo):                                          # PW K przerywa linię ocieplenia w otworach (okna, drzwi Dz2 — R-B08)
            dd = min((d_ for d_, ov in L_), default=None)
            (odch_k if dd is not None else brak_k).append(f"{'x' if pion_ else 'y'} {_n(c / 1000, 3)} ({_n(lo / 1000, 2)}…{_n(hi / 1000, 2)})" + (f": {dd:.0f} mm" if dd is not None else ""))
    G_ = M["G"]
    roz = M["bld"].symmetric_difference(G_.src.obrys_domu()[0]).area / max(M["bld"].length, 1)
    ok_a, ok_b = not odch_k and not brak_k, roz <= TOL_LICO
    add("KT-11", f"Obrys budynku wg projektu konstrukcyjnego: lico ocieplenia w modelu domu = PW K K-2 (±{TOL_PWK:.0f} mm), obrys w modelu ogrodu = model domu + warstwa wykończeniowa (±{TOL_LICO:.0f} mm)",
        "OK" if ok_a and ok_b else ("NIE" if not ok_b else "UWAGA"),
        (f"{len([o for o in obr if o[2] - o[1] >= 300])} odcinków elewacji parteru zgodnych z liniami ocieplenia PW K K-2" if ok_a else
         "niezgodne z PW K K-2: " + "; ".join(odch_k + [f"{t} — brak linii w PW K" for t in brak_k]))
        + f"; ogród: obrys z modelu domu (src.obrys_domu), średnia odchyłka {_n(roz, 1)} mm; rev. H brała lica z PB A01 (do 13 cm dalej od domu) — decyzja inwestora 2026-12-18: wymiary budynku wg PW K",
        "—" if ok_a and ok_b else "koordynator (model domu ↔ PW K)")

    # --- KT-12 moduły boneIO RG: rezerwa ≥ 30 % (stan po E6 zapisany w elektryka_sh.yaml) i zgodność kanałów PWM z bazą terenu
    el = _yaml(D_BAZA / "instalacje" / "elektryka_sh.yaml").get("smarthome_pt02", [])
    zaj = {r["modul"]: r for r in el}
    ster = E["sterowanie"]
    wyn, zle = [], []
    for mod, r in zaj.items():
        if not mod.startswith("RG/"):
            continue
        mm = re.search(r"(DO|CH) (\d+)/(\d+)", str(r.get("zajetosc", "")))
        if not mm:
            continue
        n_, cap = int(mm.group(2)), int(mm.group(3))
        rez = (cap - n_) / cap * 100
        wyn.append(f"{mod} {mm.group(1)} {n_}/{cap} (rezerwa {_n(rez)} %)")
        if rez < REZERWA_MIN:
            zle.append(f"{mod} rezerwa {_n(rez)} % < {REZERWA_MIN:.0f} %")
        if abs(rez - float(r.get("rez_pct", rez))) > 0.15:
            zle.append(f"{mod}: rez_pct {r.get('rez_pct')} ≠ {_n(rez)} % z zajętości")
        if mm.group(1) == "CH":
            kb = len([k for k in ster.get(mod, {}) if k.startswith("CH")])
            km = sum(1 for p_ in M["pwm"].values() if p_[0] == mod)
            if not (n_ == kb == km):
                zle.append(f"{mod}: kanały elektryka_sh {n_}, teren_ogrod {kb}, model {km}")
    for mod in {p_[0] for p_ in M["pwm"].values()} - set(zaj):
        zle.append(f"{mod}: brak w elektryka_sh.yaml")
    zw = [f"{mod}.{k}" for mod, kan in ster.items() for k, v in kan.items() if isinstance(v, dict) and str(v.get("e6", "")).startswith("wolne")]
    add("KT-12", f"Moduły boneIO w RG: rezerwa ≥ {REZERWA_MIN:.0f} % na moduł (standardy.yaml), kanały PWM ogrodu = elektryka_sh.yaml = model",
        "OK" if not zle else "NIE", "; ".join(wyn + zle) + f"; zwolnione przez E6: {', '.join(zw)}", "projektant SH" if zle else "—")

    # --- KT-13 ściemnianie grup oświetlenia ogrodu: sprzęt jak w domu (24 V → PWM boneIO, 230 V → Shelly Pro Dimmer)
    potrz = {g: lv for g, lv in M["min_scene"].items() if lv is not None and lv < 100}
    bez = []
    for g, lv in sorted(potrz.items()):
        v = E["oswietlenie_grupy"].get(g, {})
        w = str(v.get("wyjscie") or "")
        mod = w.split(".")[0]
        typ = str(zaj.get(mod, {}).get("typ", ""))
        zas24 = str(v.get("zasilanie", "")).startswith(("ZAS-", "LZ-")) or "24 V" in str(v.get("zasilanie", ""))
        if not w or re.search(r"\.DO\d", w):
            bez.append(f"{g} ({lv} %, {w or 'nieprzydzielone'} — przekaźnik nie ściemnia)")
        elif zas24 and not re.match(r"RG/PWM\d\.CH\d$", w) or zas24 and "Dimmer LED" not in typ:
            bez.append(f"{g} ({lv} %, {w}: 24 V wymaga kanału PWM boneIO Dimmer LED, jest „{typ or 'brak modułu'}”)")
        elif not zas24 and "Shelly" not in typ:
            bez.append(f"{g} ({lv} %, {w}: 230 V wymaga ściemniacza TE Shelly Pro Dimmer 2PM)")
    mp = [m_ for m_ in M["moduly_pwm"] if not m_["ok"]]
    bez += [f"{m_['modul']}: {m_['zajete']} kanałów / prąd stron {_n(max(m_['I']), 1)} A" for m_ in mp]
    add("KT-13", "Grupy oświetlenia ogrodu ściemniane w scenach E6 mają sprzęt do ściemniania zgodny ze standardem domu (24 V → PWM boneIO, 230 V → Shelly TE)", "NIE" if bez else "OK",
        ("; ".join(bez)) if bez else (f"{len(potrz)} z {len(M['min_scene'])} grup ściemnianych w scenach (5–60 %) — wszystkie na kanałach PWM: "
                                      + "; ".join(f"{m_['modul']} {m_['zajete']}/8 kan., strony {_n(m_['I'][0], 1)} / {_n(m_['I'][1], 1)} A ≤ 10 A" for m_ in M["moduly_pwm"])
                                      + f"; klawisz {M['klawisz']['id']} na {M['klawisz']['wejscia']} (L1 bez LAN i HA)"),
        "projektant SH + projektant ogrodu" if bez else "—", ids=[b_.split()[0] for b_ in bez])

    # --- KT-14 AC-Z: położenie rev2 w obrysie modelu ogrodu
    ac = T["klimatyzacja"]["AC-Z"]
    rx, ry = ac["rev2_xy"]
    ok = ac["box"][0] <= rx <= ac["box"][2] and ac["box"][1] <= ry <= ac["box"][3]
    add("KT-14", "Jednostka AC-Z: położenie rev2 mieści się w obrysie z modelu ogrodu", "OK" if ok else "NIE",
        f"rev2 ({_xy(ac['rev2_xy'])}), obrys ogrodu {ac['box']}; nad jednostką kinkiet EL5 (WE-E6-29)", "projektant AC" if not ok else "—", ids=["AC-Z"])

    # --- KT-15 rejestr E6: odwołania i stan wdrożenia
    reg = _rejestr()
    nry = {r["Nr"] for r in reg}
    refs = set()
    for sec in (E["punkty"], E["oswietlenie_grupy"], W["punkty"], P["sondy"], {"p": P["przejscie_do_domu"]}):
        for v in sec.values():
            refs |= set(_lista(v.get("rejestr")))
    refs |= {v["id"] for v in T.get("konstrukcja", [])}
    refs |= set(_lista(W.get("kanalizacja_deszczowa", {}).get("rejestr")))
    brak = sorted(r for r in refs if r not in nry)
    c = Counter(r["Rejestr"] for r in reg)
    add("KT-15", "Odwołania bazy do rejestru zmian E6 istnieją; stan wdrożenia zmian w projektach domu", "NIE" if brak or not reg else "UWAGA",
        (f"brak w rejestrze: {', '.join(brak)}; " if brak else "") + (f"rejestr {len(reg)} poz. (WE {c['WE']}, WS {c['WS']}, WK {c['WK']}), baza odwołuje się do {len(refs)}; "
         "wdrożone w bazie domu: moduły RG/PWM1–3, adresy RG/IO1 i RG/IO2 (P-267), obwody obliczeń PT02 (KT-04); pozostałe zmiany WE/WS/WK do uzgodnień z projektantami (E6 rev. " + str(M["rev"]) + ", zaakceptowany 27.12.2026)" if reg else "nie znaleziono E6_rejestr_zmian.csv"),
        "projektanci WE / IS / konstruktor")

    # --- KT-16 standardy ogrodu = standardy domu (decyzja inwestora 2026-12-18)
    std = _yaml(D_BAZA / "standardy.yaml")
    kat = _yaml(D_BAZA / "katalog_produktow.yaml").get("produkty", {})
    G_, O_ = M["G"], M["O"]
    tech, cad = [], []                                                       # (standard, źródło, wynik w ogrodzie, ok)
    k11 = next(r for r in R if r["nr"] == "KT-11")
    tech.append(("wymiary budynku wg projektu konstrukcyjnego", "decyzja inwestora 2026-12-18; budynek.yaml (PW K)", f"KT-11 {k11['wynik']}", k11["wynik"] == "OK"))
    hdr = (D_BAZA / "budynek.yaml").read_text(encoding="utf-8").splitlines()[0]
    tech.append(("±0,00 = 154,00 m n.p.m., osie 1/A", "budynek.yaml", f"e6.ZERO = {_n(M['zero'], 2)}", abs(M["zero"] - 154.0) < 1e-6 and "154,0" in hdr))
    law = B.get("fundamenty", {}).get("lawy", {})
    osie = []
    for k_, x_ in G_.src.AXES_X.items():
        rr = law.get(f"Ł-60 oś {k_}")
        if rr:
            r_ = max(rr, key=lambda q: (q[3] - q[1]) / max(q[2] - q[0], 1))
            osie.append(abs((r_[0] + r_[2]) / 2 - x_))
    tech.append(("osie konstrukcyjne 1–6", "PW K K-1 (ławy w budynek.yaml)", f"{len(osie)} osi, odchyłka max {max(osie):.0f} mm" if osie else "brak", bool(osie) and max(osie) <= 10))
    pwm_kat = [k_ for k_, v in kat.items() if "Dimmer LED" in str(v.get("model", "")) and v.get("status") == "wybrany"]
    typy = {str(r.get("typ")) for mod_, r in zaj.items() if mod_.startswith("RG/PWM")}
    tech.append(("sterowniki z katalogu domu: LED 24 V → boneIO ESP Dimmer LED gen2, 230 V → Shelly Pro Dimmer 2PM", "katalog_produktow.yaml (SH-BONEIO-PWM, SH-SHELLY-DIM)",
                 f"RG/PWM1–3: {', '.join(sorted(typy))}; w katalogu: {', '.join(pwm_kat)}", bool(pwm_kat) and typy == {"boneIO Dimmer LED 8CH"}))
    cct = sorted({l_["cct"] for l_ in O_.PTS}) + sorted(O_.LINE_CCT.values())
    cri = min(l_["cri"] for l_ in O_.PTS)
    tech.append(("barwa 2700–3000 K (dekoracyjne do 1800 K), CRI ≥ 90", "skill oświetlenie — standard E4B", f"oprawy {', '.join(map(str, sorted(set(cct))))} K, CRI ≥ {cri}",
                 all(2700 <= c_ <= 3000 for c_ in {l_["cct"] for l_ in O_.PTS}) and all(1800 <= c_ for c_ in O_.LINE_CCT.values()) and cri >= 90))
    rho_dom = re.search(r"rho_cu = ([\d.]+)", F_OBL_PT2.read_text(encoding="utf-8")) if F_OBL_PT2.exists() else None
    du = max(r_["du"] for r_ in M["kable24"].values())
    tech.append(("spadek napięcia oświetlenia ≤ 3 %, ρ Cu jak w obliczeniach domu", "normy.md; obliczenia_pt2.py", f"od zasilacza do najdalszej oprawy: max {_n(du, 2)} %, ρ = {M['rho']}",
                 du <= M["du_max"] <= 3.0 and rho_dom is not None and abs(float(rho_dom.group(1)) - M["rho"]) < 1e-9))
    rA = [r_ for r_ in M["kable24"].values() if r_["D2"] == "A"]
    rC = [r_ for r_ in M["kable24"].values() if r_["D2"] == "C"]
    zle_d2 = [f"{r_['kabel']} {r_['przewod']}" for r_ in rA if r_["S"] > 2.5 or not r_["ok"]] + [f"{r_['kabel']}: z RG {_n(r_['du_rg'], 2)} % > 3 % — wymaga zasilacza lokalnego" for r_ in rA if r_["du_rg"] > 3.0]
    tech.append(("reguła D2 zasilania LED: z rozdzielnicy kabel ≤ 3×2,5 mm² i ΔU ≤ 3 %, dalej zasilacz lokalny + wzmacniacz PWM (bez grubych przewodów do opraw)",
                 "Specyfikacja elektryki v1 (D2); decyzja inwestora 2026-12-18",
                 f"A: {len(rA)} kabli, max {max((r_['S'] for r_ in rA), default=0):.1f} mm²; C: {', '.join(r_['kabel'] for r_ in rC)}" + (f"; niezgodne: {', '.join(zle_d2)}" if zle_d2 else ""),
                 not zle_d2 and all(r_["ok"] for r_ in rC)))
    rcd = [o for o in uzyte if o in rev2 and "30 mA" not in rev2[o]["RCD / grupa"]]
    tech.append(("RCD 30 mA na obwodach gniazd i oświetlenia", "skill instalacje-elektryczne-pl, PN-HD 60364-4-41", f"{len(uzyte)} obwodów terenu" + (f"; bez 30 mA: {', '.join(rcd)}" if rcd else " — wszystkie 30 mA"),
                 not [o for o in rcd if o not in ("RPral-Q14",)]))
    zly_kab = [k_ for k_, v in E.get("kable_24V", {}).items() if "K-" in v.get("trasa", "") and not v["przewod"].startswith("YKY")]
    tech.append(("kable w gruncie YKY w rurach osłonowych", "rev2 (Obwody.csv), E6", "kable 24 V w wykopach: " + ("YKY" if not zly_kab else "nie-YKY: " + ", ".join(zly_kab)), not zly_kab))
    mod_pg = M["pwm"]["PG1"][0]
    tech.append(("lokalna autonomia L1: klawisz i wyjście w tej samej rozdzielnicy, bez LAN i HA", "standardy.yaml, skill automatyka-boneio",
                 f"{M['klawisz']['id']} na {M['klawisz']['wejscia']}, oświetlenie tarasu na {mod_pg}", M["klawisz"]["wejscia"].startswith(mod_pg)))
    k12 = next(r for r in R if r["nr"] == "KT-12")
    tech.append(("rezerwy modułów ≥ 30 %", "standardy.yaml (zasady_stale)", f"KT-12 {k12['wynik']}", k12["wynik"] == "OK"))
    rv = str(_yaml(F_STREFA).get("opracowanie", {}).get("rewizja", "")) if F_STREFA.exists() else ""
    tech.append(("rewizja karty strefy = model", "teren.yaml", f"teren.yaml rev. {rv or '?'}, model rev. {M['rev']}", rv == M["rev"]))
    ca = _cad_audyt()
    sc = _yaml(F_STD_CAD)
    cad.append(("pismo Arial / Arial Bold", "szablony/standard.yaml (pismo)", ", ".join(sorted(ca["fonty"])), ca["fonty"] <= {"arial.ttf", "arialbd.ttf"}))
    cad.append(("tabelka: pola INWESTOR … FORMAT, pola podpisów puste", "standard.yaml (tabelka)", "brak pól: " + ", ".join(ca["brak_pol"]) if ca["brak_pol"] else "komplet", not ca["brak_pol"]))
    cad.append((f"najmniejszy napis ≥ {_n(PIS_MIN)} mm na papierze", "standard.yaml (pismo.min_wys)", f"{ca['male']} z {ca['napisy']} napisów w {ca['n']} arkuszach mniejsze", ca["male"] == 0))
    cad.append(("warstwy wg standardu (branża–element, PN-EN ISO 13567)", "standard.yaml (warstwy)", "spoza standardu: " + ", ".join(ca["warstwy"]) if ca["warstwy"] else "wszystkie ze standardu", not ca["warstwy"]))
    zle_t = [t_[0] for t_ in tech if not t_[3]]
    zle_c = [t_[0] for t_ in cad if not t_[3]]
    add("KT-16", f"Standardy ogrodu = standardy domu: {len(tech)} technicznych, {len(cad)} rysunkowych (standardy.yaml, katalog, standard.yaml CAD, skille)",
        "NIE" if zle_t else ("UWAGA" if zle_c else "OK"),
        "; ".join(f"{t_[0]} — {t_[2]} {'OK' if t_[3] else 'NIEZGODNE'}" for t_ in tech + cad),
        ("projektant ogrodu" if zle_t else "projektant ogrodu (arkusze E6)") if zle_t or zle_c else "—", ids=zle_t + zle_c)
    M["standardy"] = tech + cad
    return R


@functools.lru_cache(maxsize=None)      # PDF konstrukcji czyta raz na uruchomienie
def _pwk_linie(strona):
    """Linie ocieplenia (grubość 0,36 pt) z rzutu PW K w układzie osi 1/A [mm] — przekształcenie jak w narzedzia/kontrola_bim.py (K-1…K-3, ± 5 mm)."""
    import pymupdf
    K = 25.4 / 72 * 100
    out = {True: [], False: []}
    for x in pymupdf.open(str(F_PWK))[strona - 1].get_drawings():
        if abs((x.get("width") or 0) - 0.36) > 0.05:
            continue
        for i in x["items"]:
            if i[0] != "l":
                continue
            a = ((i[1].x - 220.7) * K, (144.8 - i[1].y) * K)
            b = ((i[2].x - 220.7) * K, (144.8 - i[2].y) * K)
            if abs(a[0] - b[0]) < 3:
                out[True].append((a[0], min(a[1], b[1]), max(a[1], b[1])))
            elif abs(a[1] - b[1]) < 3:
                out[False].append((a[1], min(a[0], b[0]), max(a[0], b[0])))
    return out


def _lico_domu(oc=None):
    """Odcinki lica ocieplenia parteru w modelu domu (bez warstwy wykończeniowej): (c, od, do, pionowy, kierunek na zewnątrz)."""
    from shapely.ops import unary_union
    if str(GEN) not in sys.path:
        sys.path.insert(0, str(GEN))
    import src as S_
    sc = S_.sciany_parteru()
    ot = S_.obrys_domu()[1]                                                  # otwory zewnętrzne — żeby obrys był jednym wielokątem
    U = unary_union([q for _, _, _, q in sc] + [box(*r) for _, _, r in ot]).buffer(1, join_style=2).buffer(-1, join_style=2)
    P = max(U.geoms, key=lambda g: g.area) if hasattr(U, "geoms") else U
    oc_ = unary_union([q.exterior for _, kl, w, q in sc if w == "ociep" and kl == "zewn"])
    out = []
    cs = list(P.exterior.coords)
    for a, b in zip(cs[:-1], cs[1:]):
        pion_ = abs(a[0] - b[0]) < 0.5
        if not pion_ and abs(a[1] - b[1]) > 0.5:
            continue
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if oc_.distance(Point(mid)) > 1:
            continue                                                         # odcinek nie leży na licu ocieplenia (otwór, rdzeń)
        c = a[0] if pion_ else a[1]
        lo, hi = sorted((a[1], b[1]) if pion_ else (a[0], b[0]))
        kier = 1 if not P.contains(Point(c + 20, mid[1]) if pion_ else Point(mid[0], c + 20)) else -1
        out.append((c, lo, hi, pion_, kier))
    return out


@functools.lru_cache(maxsize=None)      # arkusze czyta raz na uruchomienie
def _cad_audyt():
    """Arkusze DXF ogrodu wobec szablony/standard.yaml: pismo, warstwy, wysokość napisów na papierze (skala z ramki A2), pola tabelki."""
    import ezdxf
    import wlib as L_
    std = _yaml(F_STD_CAD)
    W = set(std.get("warstwy", {}))
    fonty, war, male, nap, pola = set(), set(), 0, 0, set()
    pliki = sorted((D_BUILD / "out").glob("E6-*.dxf"))
    for f in pliki:
        d = ezdxf.readfile(str(f))
        fonty |= {st.dxf.font for st in d.styles if st.dxf.name.upper() not in ("STANDARD",)}
        m = d.modelspace()
        war |= {e.dxf.layer for e in m} - W
        dims = max((max(q[0] for q in e.get_points()) - min(q[0] for q in e.get_points()), max(q[1] for q in e.get_points()) - min(q[1] for q in e.get_points()))
                   for e in m.query("LWPOLYLINE") if e.dxf.layer in ("S-RAMKA-CIENKA", "X-TABELA") and len(e) == 4 or e.dxf.layer in ("S-RAMKA-CIENKA", "X-TABELA") and e.closed)
        sk = max(dims) / (1188 if f.stem in L_.DRUK_A0 else 594)
        for e in m.query("TEXT MTEXT"):
            h = (e.dxf.height if e.dxftype() == "TEXT" else e.dxf.char_height) / sk
            nap += 1
            male += h < PIS_MIN - 0.05
            if f.stem == "E6-01" and e.dxftype() == "TEXT":
                pola.add(e.dxf.text.strip().lower())
    wym = {"INWESTOR": "inwestor", "OBIEKT": "obiekt", "ADRES": "adres", "BRANZA": "branża", "STADIUM": "stadium", "TYTUL": "tytuł rysunku", "NR": "nr rysunku",
           "REW": "rewizja", "SKALA": "skala", "DATA": "data", "FORMAT": "format"}
    brak_pol = [k for k, t in wym.items() if not any(x.startswith(t) for x in pola)]
    return dict(n=len(pliki), fonty=fonty, warstwy=sorted(war), male=male, napisy=nap, brak_pol=brak_pol)


def _rejestr():
    for f in (D_BUILD / "CSV" / "E6_rejestr_zmian.csv", D_TECH7 / "Zestawienia" / "E6_rejestr_zmian.csv"):
        if f.exists():
            return list(csv.DictReader(open(f, encoding="utf-8-sig"), delimiter=";"))
    return []


# ================================================================================================ wyciągi
def _pomy(v):
    return [str(p) for p in _lista(v.get("pom"))]


def sekcja_pokoju(T, kod, K=None):
    """Sekcja wyciągu instalacji pomieszczenia: punkty terenu, które przechodzą przez jego przegrody albo stoją na jego ścianie."""
    E, W, P = T["elektryka"], T["wod_kan"], T["dolne_zrodlo_pc"]
    rows = []
    for k, v in E["punkty"].items():
        if kod in _pomy(v):
            rows.append((k, "elektryka", v["rodzaj"], _xy(v["xy"]), v.get("h", "—"), ", ".join(_lista(v.get("obwod"))), v.get("opis", "")))
    for k, v in E.get("oprawy_na_elewacji", {}).items():
        if kod in _pomy(v):
            g = E["oswietlenie_grupy"][v["grupa"]]
            rows.append((k, "oświetlenie", f"kinkiet ogrodu, grupa {v['grupa']}", _xy(v["xy"]), v["h"], g["obwod"], v["opis"]))
    kinkiety = {v["grupa"] for v in E.get("oprawy_na_elewacji", {}).values()}
    for k, v in E["oswietlenie_grupy"].items():
        if kod in _pomy(v) and k not in kinkiety:                          # grupy z kinkietami są w wierszach EL1…EL5
            rows.append((k, "oświetlenie", f"grupa {k}: {v['nazwa']} ({_n(v['moc_W'])} W)", "—", "—", v["obwod"],
                         f"{v['zasilanie']}, {v.get('wyjscie') or '—'}, kabel {', '.join(_lista(v.get('kabel_24V'))) or '—'}; {v['elementy']}"))
    for k, v in E["trasy_kablowe"].items():
        if kod in _pomy(v):
            rows.append((k, "elektryka", "przepust trasy kablowej do ogrodu", _xy(v["start"]), "w gruncie", "—", f"{v['opis']} ({_n(v['dl_m'])} m)"))
    for k, v in W["punkty"].items():
        if kod in _pomy(v):
            rows.append((k, "WOD-KAN", v["rodzaj"], _xy(v["xy"]), "w gruncie", v.get("zasilanie", v.get("pion", "—")), v.get("opis", "")))
    pz = P["przejscie_do_domu"]
    if kod in _pomy(pz):
        rows.append(("SOL-IN", "dolne źródło PC", "przejście rur solanki 3 sond", _xy(pz["xy"]), "w gruncie", pz.get("do", "—"), pz.get("opis", "")))
    ac = T["klimatyzacja"]["AC-Z"]
    if kod in _pomy(ac):
        rows.append(("AC-Z", "klimatyzacja", "jednostka zewn. na ścianie", _xy(((ac["box"][0] + ac["box"][2]) / 2, (ac["box"][1] + ac["box"][3]) / 2)), "—", ac["obwod"], ac["opis"]))
    uw = {}
    for r in K or []:
        if r["wynik"] != "OK":
            for i in r["ids"]:
                uw.setdefault(i, []).append(f"{r['nr']} {r['wynik']}")
    rv = _yaml(F_STREFA).get("opracowanie", {}).get("rewizja", "?") if F_STREFA.exists() else "?"
    md = [f"\n## 5. Połączenia z terenem i ogrodem — E6 rev. {rv}, czeka na akceptację ({len(rows)} {_punkty(len(rows))})"]
    if rows:
        md += ["> Źródło: `01_Baza_Domu/instalacje/teren_ogrod.yaml`; kontrole i pełny wykaz: `02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md`.\n",
               "| ID | Branża | Rodzaj | X, Y [mm] | h [mm] | Obwód / źródło | Uwagi | Kontrola |", "|---|---|---|---|---|---|---|---|"]
        for k, br, rz, xy, h, ob, op in rows:
            md.append(f"| `{k}` | {br} | {_md(rz)} | {xy} | {h} | {_md(ob)} | {_md(op)} | {', '.join(uw.get(k, [])) or '—'} |")
    else:
        md.append("_Brak przyłączy terenu w tym pomieszczeniu._")
    return md


def wyciag_strefy(T, S, K):
    E, W, P = T["elektryka"], T["wod_kan"], T["dolne_zrodlo_pc"]
    op = S.get("opracowanie", {})
    n = {w: sum(r["wynik"] == w for r in K) for w in ("OK", "UWAGA", "NIE")}
    md = [f"# Wyciąg instalacji — {S.get('kod', 'ZEW')} {S.get('nazwa', 'Teren i ogród')}\n",
          "> Wygenerowano automatycznie przez `scal_dom.py` (`Srodowisko/narzedzia/ogrod/teren_dom.py`) z `01_Baza_Domu/instalacje/teren_ogrod.yaml`, "
          "modelu ogrodu i bazy domu. **Nie edytuj tego pliku ręcznie.**\n",
          f"Opracowanie: {op.get('etap', 'E6')} rev. {op.get('rewizja', '?')} z {op.get('data', '?')} — status: `{S.get('status', '?')}`.\n",
          f"## 0. Kontrola połączeń ogród ↔ dom — OK {n['OK']}, UWAGA {n['UWAGA']}, NIE {n['NIE']}",
          "| Nr | Kontrola | Wynik | Ustalenie | Adresat |", "|---|---|---|---|---|"]
    md += [f"| {r['nr']} | {_md(r['nazwa'])} | **{r['wynik']}** | {_md(r['opis'])} | {_md(r['adresat'])} |" for r in K]
    md += [f"\n## 1. Elektryka i Smart Home — punkty ({len(E['punkty'])})", f"Rozdzielnica: {E['rozdzielnica']}.\n",
           "| ID | Rodzaj | X, Y [mm] | h [mm] | Pom. | Obwód | Sterowanie / kabel | Zastępuje (rev2) | Rejestr | Opis |", "|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in E["punkty"].items():
        md.append(f"| `{k}` | {_md(v['rodzaj'])} | {_xy(v['xy'])} | {v.get('h', '—')} | {', '.join(_pomy(v)) or 'teren'} | {_md(', '.join(_lista(v.get('obwod'))))} | "
                  f"{_md(' • '.join(str(x) for x in (v.get('sterowanie'), v.get('kabel')) if x) or '—')} | {', '.join(_lista(v.get('rev2'))) or '—'} | "
                  f"{', '.join(_lista(v.get('rejestr'))) or '—'} | {_md(v.get('opis', ''))} |")
    md += [f"\n## 2. Oświetlenie ogrodu — grupy sterowane ({len(E['oswietlenie_grupy'])})",
           "| Grupa | Nazwa | Moc [W] | Obwód | Zasilanie | Elementy | Wyjście sterujące | Rejestr |", "|---|---|---|---|---|---|---|---|"]
    for k, v in E["oswietlenie_grupy"].items():
        md.append(f"| `{k}` | {_md(v['nazwa'])} | {v['moc_W']} | {v['obwod']} | {_md(v['zasilanie'])} | {_md(v['elementy'])} | {v.get('wyjscie') or '**nieprzydzielone**'} | "
                  f"{', '.join(_lista(v.get('rejestr'))) or '—'} |")
    md += ["\nKinkiety na elewacji (przepust przez ścianę domu):\n", "| ID | X, Y [mm] | h [mm] | Pom. | Grupa | Opis |", "|---|---|---|---|---|---|"]
    md += [f"| `{k}` | {_xy(v['xy'])} | {v['h']} | {', '.join(_pomy(v))} | {v['grupa']} | {_md(v['opis'])} |" for k, v in E.get("oprawy_na_elewacji", {}).items()]
    md += ["\n## 3. Kanały modułów boneIO w RG związane z terenem (rev2 → E6)", f"| Moduł | Kanał | rev2 | E6 rev. {op.get('rewizja', '?')} |", "|---|---|---|---|"]
    md += [f"| {m} | {k} | {_md(v['rev2']) if isinstance(v, dict) else '— (nowy moduł)'} | {_md(v['e6']) if isinstance(v, dict) else _md(v)} |" for m, kan in E["sterowanie"].items() for k, v in kan.items()]
    md += ["\nKable 24 V z RG (ΔU od zasilacza do najdalszej oprawy):\n", "| Kabel | Przewód | Dł. [m] | Do | Kanały | ΔU [%] | Trasa |", "|---|---|---|---|---|---|---|"]
    md += [f"| `{k}` | {v['przewod']} | {v['dl_m']} | {_md(v['do'])} | {', '.join(v['kanaly'])} | {v['du_pct']} | {_md(v['trasa'])} |" for k, v in E.get("kable_24V", {}).items()]
    md += ["\nZasilacze 24 V DC w RG:\n", "| Zasilacz | Moc [W] | Obwód 230 V | Moduł | Obciążenie [W] |", "|---|---|---|---|---|"]
    md += [f"| `{k}` | {v['moc_W']} | {v['obwod']} | {v['modul']} | {v['obciazenie_W']} |" for k, v in E.get("zasilacze_24V", {}).items()]
    md += [f"\n## 4. Trasy kablowe ({len(E['trasy_kablowe'])})", "| Trasa | Start X, Y [mm] | Pom. (przepust) | Dł. [m] | Do | Opis |", "|---|---|---|---|---|---|"]
    md += [f"| `{k}` | {_xy(v['start'])} | {', '.join(_pomy(v)) or '— (odgałęzienie)'} | {v['dl_m']} | {', '.join(_lista(v.get('do')))} | {_md(v['opis'])} |" for k, v in E["trasy_kablowe"].items()]
    md += [f"\n## 5. WOD-KAN, deszczówka i nawadnianie ({len(W['punkty'])} {_punkty(len(W['punkty']))})", "| ID | Rodzaj | X, Y [mm] | Pom. | Rejestr | Opis |", "|---|---|---|---|---|---|"]
    md += [f"| `{k}` | {_md(v['rodzaj'])} | {_xy(v['xy'])} | {', '.join(_pomy(v)) or 'teren'} | {', '.join(_lista(v.get('rejestr'))) or '—'} | {_md(v.get('opis', ''))} |" for k, v in W["punkty"].items()]
    kd = W.get("kanalizacja_deszczowa", {})
    md += [f"\nKanalizacja deszczowa: {kd.get('kolektory')}, ok. {kd.get('dlugosc_m')} m, rury spustowe {', '.join(kd.get('rury_spustowe', []))} — {_md(kd.get('opis', ''))}. "
           f"Linia ogrodowa z 1.14: {W.get('linia_ogrodowa_m')} m. Pompa DZ-P: {W['pompa_DZ-P']['q_m3h']} m³/h przy {W['pompa_DZ-P']['p_bar']} bar.\n",
           "| Sekcja | Zakres | Rodzaj | q [m³/h] | p [bar] | Uwagi |", "|---|---|---|---|---|---|"]
    md += [f"| {k} | {_md(v['zakres'])} | {_md(v['rodzaj'])} | {v['q']} | {v['p']} | {_md(v.get('uwaga', '—'))} |" for k, v in W["nawadnianie"].items()]
    pz = P["przejscie_do_domu"]
    md += [f"\n## 6. Dolne źródło pompy ciepła ({P['urzadzenie']})", "| ID | X, Y [mm] | Głębokość [m] | PW IS (było) | Rejestr |", "|---|---|---|---|---|"]
    md += [f"| `{k}` | {_xy(v['xy'])} | {v['glebokosc_m']} | {_xy(v['pw_is'])} | {v['rejestr']} |" for k, v in P["sondy"].items()]
    md += [f"\nKolektor w gruncie ({_xy(P['kolektor_w_gruncie']['xy'])}) — {_md(P['kolektor_w_gruncie']['opis'])}; przejście do domu ({_xy(pz['xy'])}, pom. {pz['pom']}) → {pz['do']}; rowy {P['rowy_m']} m."]
    ac = T["klimatyzacja"]["AC-Z"]
    md += [f"\n## 7. Klimatyzacja\n`AC-Z` obrys {ac['box']} (pom. {ac['pom']}), obwód {ac['obwod']} — {_md(ac['opis'])}."]
    md += ["\n## 8. Konstrukcja i architektura (WK)", "| Nr | Temat | Adresat |", "|---|---|---|"]
    md += [f"| {v['id']} | {_md(v['temat'])} | {v['adresat']} |" for v in T.get("konstrukcja", [])]
    reg = _rejestr()
    md += [f"\n## 9. Rejestr zmian międzybranżowych E6 rev. {op.get('rewizja', '?')} ({len(reg)} pozycji, z `E6_rejestr_zmian.csv`)", "| Rejestr | Nr | ID | Element | Zmiana | Uzasadnienie |", "|---|---|---|---|---|---|"]
    md += [f"| {r['Rejestr']} | {r['Nr']} | {_md(r['ID'])} | {_md(r['Element'])} | {_md(r['Zmiana'])} | {_md(r['Uzasadnienie'])} |" for r in reg]
    return "\n".join(md) + "\n"


def zapisz_wyciag(T, S, K):
    out = D_ZEW / "03_instalacje" / "wyciag_instalacji.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(wyciag_strefy(T, S, K), encoding="utf-8")
    return out


# ================================================================================================ publikacja
def _kopiuj(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and filecmp.cmp(src, dst, shallow=False):
        return 0
    shutil.copy2(src, dst)
    return 1


def publikuj(S, K):
    """Kopiuje wyniki generatora ogrodu z bufora Srodowisko/_build/ogrod do 03_Projekt_Techniczny_Domu i do bramek strefy 03_Zewnetrze."""
    if not (D_BUILD / "E6_ogrod.pdf").exists():
        print("Brak bufora Srodowisko/_build/ogrod (E6_ogrod.pdf) — publikacja ogrodu pominięta.")
        return 0
    op = S.get("opracowanie", {})
    tom = f"19_Projekt_Zagospodarowania_Terenu_i_Ogrodu_E6_rev{op.get('rewizja', 'X')}.pdf"
    n = _kopiuj(D_BUILD / "E6_ogrod.pdf", D_TECH7 / tom)
    lista = [tom]
    for sub, pat in (("PDF", "E6-*.pdf"), ("DWG", "E6-*.dwg"), ("CSV", "E6_*.csv")):
        dd = {"PDF": "Arkusze_CAD_PDF", "DWG": "Arkusze_CAD_DWG", "CSV": "Zestawienia"}[sub]
        for f in sorted((D_BUILD / sub).glob(pat)):
            n += _kopiuj(f, D_TECH7 / dd / f.name)
            lista.append(f"{dd}/{f.name}")
    with open(D_TECH7 / "Zestawienia" / "Koordynacja_teren_dom.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["Nr", "Kontrola", "Wynik", "Ustalenie", "Adresat"])
        w.writerows([r["nr"], r["nazwa"], r["wynik"], r["opis"], r["adresat"]] for r in K)
    for bramka, nums in BRAMKI.items():
        for num in nums:
            for f in (D_BUILD / "PDF").glob(f"{num}_*.pdf"):
                n += _kopiuj(f, D_ZEW / bramka / f.name)
    for f in sorted((D_BUILD / "Podglad" / "wizualizacje").glob("*.jpg")):
        n += _kopiuj(f, D_ZEW / "02_zielen" / "wizualizacje" / f.name)
    zb = {D_TECH7 / x for x in lista} | {D_TECH7 / "Zestawienia" / "Koordynacja_teren_dom.csv"}
    stare = [f for f in D_TECH7.rglob("*") if f.is_file() and f not in zb]
    if stare:
        print("UWAGA — w 07_Zagospodarowanie_Terenu_i_Ogrod są pliki spoza bieżącego wydania (nie usunięto):", ", ".join(str(f.relative_to(D_TECH7)) for f in stare))
    print(f"Ogród: opublikowano / zaktualizowano {n} plików (tom {tom}).")
    return n


# ================================================================================================ wejście
def uruchom(wyciag=True, publ=False, M=None):
    T, S = wczytaj()
    K = kontrole(T, M)
    if wyciag:
        zapisz_wyciag(T, S, K)
    if publ:
        publikuj(S, K)
    return T, S, K


def main():
    ap = argparse.ArgumentParser(description="Kontrola połączeń ogród ↔ dom, wyciąg strefy 03_Zewnetrze i publikacja E6.")
    ap.add_argument("--wyciag", action="store_true", help="zapisz 02_Kondygnacje/03_Zewnetrze/03_instalacje/wyciag_instalacji.md")
    ap.add_argument("--publikuj", action="store_true", help="kopiuj wyniki z Srodowisko/_build/ogrod do 03_Projekt_Techniczny_Domu i bramek strefy")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    T, S, K = uruchom(a.wyciag, a.publikuj)
    for r in K:
        print(f"{r['nr']} {r['wynik']:5s} {r['nazwa']}\n        {r['opis']}")
    nie = sum(r["wynik"] == "NIE" for r in K)
    print(f"Wynik: OK {sum(r['wynik'] == 'OK' for r in K)}, UWAGA {sum(r['wynik'] == 'UWAGA' for r in K)}, NIE {nie}")
    sys.exit(1 if nie else 0)


if __name__ == "__main__":
    main()
