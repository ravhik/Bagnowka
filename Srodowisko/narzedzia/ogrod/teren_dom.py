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
TOL_LICO = 30.0       # mm — ZAŁOŻENIE: dopuszczalna różnica lica elewacji między modelem ogrodu a modelem domu (tynk + klej)
RAY = 800.0           # mm — długość sprawdzanego odcinka przepustu od lica elewacji w głąb domu (ocieplenie 200–250 + mur 240 + zapas)
REZERWA_MIN = 30.0    # % — standardy.yaml, zasady_stale: „rezerwy modułów >= 30%”
BRAMKI = {"01_funkcja": ("E6-01", "E6-07"),
          "02_zielen": ("E6-02", "E6-04", "E6-08", "E6-09", "E6-10", "E6-11", "E6-12", "E6-13", "E6-14"),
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
    hs = N.build()
    secs = N.sections(hs)[0]
    min_sc = {g: min((d[g] for _, _, d in O.SCENES if g in d), default=None) for g in O.GROUPS}
    pr, pp = G.probe_check()
    return dict(G=G, O=O, pts=pts, lamps={l["id"]: l for l in O.PTS}, cables=G.CABLES, trench=G.trench_len,
                groups=O.GROUPS, gpower=O.group_power(), min_scene=min_sc, sections={r["sec"]: r for r in secs},
                probes=pr, probe_pairs=pp, bld=G.BLD, acz=G.ACZ.bounds, slupki=G.SLUPKI)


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
        elif abs(M["gpower"][k] - v["moc_W"]) > 0.1:
            zle.append(f"grupa {k}: baza {v['moc_W']} W ≠ model {M['gpower'][k]:.1f} W")
    ax = T["klimatyzacja"]["AC-Z"]["box"]
    if max(abs(a - b) for a, b in zip(ax, M["acz"])) > TOL_XY:
        zle.append(f"AC-Z: baza {ax} ≠ model {[round(v) for v in M['acz']]}")
    # kompletność: każdy punkt modelu ogrodu, który wymaga instalacji domu, jest w bazie
    znane = set(E["punkty"]) | set(W["punkty"]) | set(P["sondy"]) | set(E["trasy_kablowe"]) | set(E["oswietlenie_grupy"]) | set(E.get("oprawy_na_elewacji", {}))
    wymagane = {k for (m, k) in M["pts"] if m in ("GN", "SLUPKI", "EPTS", "ZO", "PROBES") and k} | set(M["cables"]) | set(M["groups"]) \
        | {k for k, l in M["lamps"].items() if l["grp"] in ("EL", "ELW")}
    poza = sorted(wymagane - znane)
    ok = not zle and not brak and not poza
    add("KT-01", "Baza instalacji terenu = model ogrodu E6 (położenia ±1 mm, trasy, moc grup, kompletność)", "OK" if ok else "NIE",
        (f"{len(items) + len(E.get('oprawy_na_elewacji', {}))} {_punkty(len(items) + len(E.get('oprawy_na_elewacji', {})))}, {len(E['trasy_kablowe'])} tras, {len(E['oswietlenie_grupy'])} grup — zgodne"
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
    konf = {o: d for o, d in pt2.items() if o in rev2 and not (tok(d) & tok(rev2[o]["Odbiór"]))}
    kog = {o: d for o, d in konf.items() if o in uzyte}
    inne = {o: d for o, d in konf.items() if o not in uzyte}
    opis = "; ".join(f"{o}: w obliczeniach PT02 „{d}”, w rev2 i w ogrodzie „{rev2[o]['Odbiór']}” ({rev2[o]['Zabezp.']}, {rev2[o]['Kabel']})" for o, d in kog.items())
    if inne:
        opis += (" | " if opis else "") + "poza ogrodem ta sama niezgodność: " + "; ".join(f"{o} PT02 „{d}” ↔ rev2 „{rev2[o]['Odbiór']}”" for o, d in inne.items())
    add("KT-04", "Numery obwodów terenu w obliczeniach PT02 (obliczenia_pt2.py) = rejestr rev2", "NIE" if kog else ("UWAGA" if inne else "OK"),
        opis or f"sprawdzono {len(pt2)} obwodów z obliczeń PT02", "projektant WE — ujednolicić numerację przed PT instalacji" if konf else "—", ids=kog)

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

    # --- KT-07 przejście solanki → kolektor SOL w 1.14
    B, rd, tz, oc = _sciany_parteru()
    sol = B.get("instalacje", {}).get("urzadzenia", {}).get("SOL", {})
    sx0, sy0, _, sx1, sy1, _ = sol.get("box", [0] * 6)
    pz = P["przejscie_do_domu"]
    ok = sol.get("pom") == pz["pom"] and sx0 <= pz["xy"][0] <= sx1
    add("KT-07", "Przejście rur solanki trafia w ścianę pomieszczenia kolektora SOL i pod kolektor", "OK" if ok else "NIE",
        f"przejście x {pz['xy'][0]:.0f} (pom. {pz['pom']}); kolektor SOL x {sx0:.0f}…{sx1:.0f} (pom. {sol.get('pom')}, budynek.yaml)", "projektant IS" if not ok else "—", ids=["przejście solanki"])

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
    przep = [(k, v["xy"]) for sec in (E["punkty"], E.get("oprawy_na_elewacji", {}), W["punkty"]) for k, v in sec.items() if v.get("przepust")]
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

    # --- KT-11 obrys budynku: model ogrodu ↔ model domu
    pts = list(M["bld"].exterior.coords)[:-1]
    odch = []
    for a, b in zip(pts, pts[1:] + pts[:1]):
        pion_ = a[0] == b[0]
        c = a[0] if pion_ else a[1]
        lo, hi = sorted((a[1], b[1]) if pion_ else (a[0], b[0]))
        mid = Point(c - 50, (lo + hi) / 2) if pion_ else Point((lo + hi) / 2, c - 50)
        out = 1 if M["bld"].contains(mid) else -1
        idx = (2 if out > 0 else 0) if pion_ else (3 if out > 0 else 1)
        f = [r[idx] for _, r in oc if (r[1] < hi - 50 and r[3] > lo + 50 if pion_ else r[0] < hi - 50 and r[2] > lo + 50) and abs(r[idx] - c) < 400]
        if f:
            lico = max(f) if out > 0 else min(f)
            d = (c - lico) * out
            if abs(d) > TOL_LICO:
                odch.append((("x" if pion_ else "y") + f" {_n(c / 1000, 2)}", d))
    add("KT-11", f"Obrys budynku w modelu ogrodu (PB A01) = lico ocieplenia w modelu domu (±{TOL_LICO:.0f} mm, założenie)", "UWAGA" if odch else "OK",
        ("ogród ma lico dalej od domu o: " + ", ".join(f"{n} {d:+.0f} mm" for n, d in odch)
         + f" (max {max(abs(d) for _, d in odch):.0f} mm); tarasy, opaska i punkty na elewacji liczone od lica z PB — ustalić jedno lico (warstwy elewacji z lamelami / ocieplenie wg PB vs K01/PW K)")
        if odch else "zgodne", "autor PB + projektant ogrodu" if odch else "—")

    # --- KT-12 moduły boneIO RG: zajętość po zmianach E6
    el = _yaml(D_BAZA / "instalacje" / "elektryka_sh.yaml").get("smarthome_pt02", [])
    zaj = {r["modul"]: r for r in el}
    ster = E["sterowanie"]
    nowe = [k for k, v in E["oswietlenie_grupy"].items() if not v.get("wyjscie")]
    wyn, zle = [], []
    for mod, kan in ster.items():
        r = zaj.get(mod)
        if not r:
            zle.append(f"{mod}: brak w elektryka_sh.yaml")
            continue
        mm = re.search(r"DO (\d+)/(\d+)", r["zajetosc"])
        do, cap = int(mm.group(1)), int(mm.group(2))
        zw = sum(1 for k, v in kan.items() if k.startswith("DO") and str(v.get("e6", "")).startswith("wolne"))
        po = do - zw + (len(nowe) if mod == "RG/IO1" else 0)
        rez = (cap - po) / cap * 100
        wyn.append(f"{mod} DO {do}/{cap} → {po}/{cap} (rezerwa {_n(rez)} %)")
        if rez < REZERWA_MIN:
            zle.append(f"{mod} rezerwa {_n(rez)} % < {REZERWA_MIN:.0f} %")
    add("KT-12", f"Moduły boneIO RG po zmianach E6: rezerwa wyjść ≥ {REZERWA_MIN:.0f} % (nowe wyjścia grup światła liczone na RG/IO1 — najgorszy przypadek)",
        "OK" if not zle else "NIE", "; ".join(wyn + zle) + f"; nowe wyjścia: {len(nowe)} grup ({', '.join(nowe)}), zwolnione: NAW7, NAW8",
        "projektant SH" if zle else "—")

    # --- KT-13 ściemnianie grup oświetlenia ogrodu
    potrz = {g: lv for g, lv in M["min_scene"].items() if lv is not None and lv < 100}
    bez = []
    for g, lv in sorted(potrz.items()):
        v = E["oswietlenie_grupy"].get(g, {})
        w = str(v.get("wyjscie") or "")
        if not w or re.search(r"\.DO\d", w):
            bez.append(f"{g} ({lv} %, {w or 'nieprzydzielone'})")
    add("KT-13", "Grupy oświetlenia ogrodu ściemniane w scenach E6 mają sprzęt do ściemniania", "NIE" if bez else "OK",
        (f"{len(potrz)} z {len(M['min_scene'])} grup ma w scenach poziom < 100 % (e6_osw.SCENES), a w E6 i w PT02 dostają wyjście przekaźnikowe DO albo żadne: "
         + ", ".join(bez) + ". Moduły RG to boneIO 32 × 10 A (wyjścia przekaźnikowe); kanałów PWM / DIM w RG brak (elektryka_sh.yaml). "
         "Do decyzji przed PT instalacji: (A) ściemnianie po stronie 230 V — zasilacze 24 V ściemnialne + Shelly Pro Dimmer 2PM w RG, jak w domu; "
         "(B) sterowniki PWM 24 V przy zasilaczach w słupkach SL2–SL4 i w garażu; (C) sceny tylko wł./wył. — zmiana E6-06")
        if bez else "wszystkie grupy ściemniane mają sprzęt", "projektant SH + projektant ogrodu → decyzja inwestora" if bez else "—", ids=[b.split()[0] for b in bez])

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
         "zmiany NIE są jeszcze wprowadzone do tomów PT02 (elektryka, WOD-KAN, CO) — czekają na akceptację E6 rev. H" if reg else "nie znaleziono E6_rejestr_zmian.csv"),
        "inwestor (akceptacja E6) → projektanci WE / IS / konstruktor")
    return R


def _rejestr():
    for f in (D_TECH7 / "Zestawienia" / "E6_rejestr_zmian.csv", D_BUILD / "CSV" / "E6_rejestr_zmian.csv"):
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
    for k, v in E["oswietlenie_grupy"].items():
        if kod in _pomy(v) and v.get("zasilanie", "").startswith(("zasilacz", "z puszki")):
            rows.append((k, "oświetlenie", f"grupa {k}: {v['nazwa']} ({_n(v['moc_W'])} W)", "—", "—", v["obwod"], f"{v['zasilanie']}; {v['elementy']}"))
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
    md = [f"\n## 5. Połączenia z terenem i ogrodem — E6 rev. H, czeka na akceptację ({len(rows)} {_punkty(len(rows))})"]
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
    md += ["\n## 3. Kanały modułów boneIO w RG związane z terenem (rev2 → E6)", "| Moduł | Kanał | rev2 | E6 rev. H |", "|---|---|---|---|"]
    md += [f"| {m} | {k} | {_md(v['rev2'])} | {_md(v['e6'])} |" for m, kan in E["sterowanie"].items() for k, v in kan.items()]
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
    md += [f"\n## 9. Rejestr zmian międzybranżowych E6 rev. H ({len(reg)} pozycji, z `E6_rejestr_zmian.csv`)", "| Rejestr | Nr | ID | Element | Zmiana | Uzasadnienie |", "|---|---|---|---|---|---|"]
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
