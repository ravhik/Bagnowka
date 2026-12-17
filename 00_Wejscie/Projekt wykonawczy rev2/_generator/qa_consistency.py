# -*- coding: utf-8 -*-
"""Kontrola spójności i kompletności rev2 (kryterium G zlecenia).

1. Zestawienia CSV ↔ dane rev2 (spec_rev2.json): punkty, obwody, kable, przydział IO — pole po polu.
2. Rzuty E02–E07: każdy punkt arkusza narysowany dokładnie raz; atrybuty bloku (OBWOD, KABEL, ADRES) = dane;
   wykaz punktów (str. 2) zawiera ID, obwód, kable i pełny opis (wszystkie słowa).
3. Schematy E10.3, E10.4, E11.1–E11.4: kolumna obwodu — faza, zabezpieczenie, przewód = dane; pełny opis odbioru.
4. E12: każde przypisanie wejścia/wyjścia (kanał + pełny opis) na arkuszu właściwego modułu.
5. E14: każdy obwód z aparatem w tabeli widoku swojej rozdzielnicy (obwód + pełny opis odbioru).
6. E08 (karty pomieszczeń), E01 (tabela terenu), K00 (legenda), uwagi rzutów: pełne teksty.
7. Brak tekstów uciętych wielokropkiem (… na końcu napisu) we wszystkich arkuszach.
8. Opis (HTML): pełne opisy punktów, obwodów i ID kabli w tabelach 7.x.
Wynik: lista niezgodności (pusta = spełnione) + plik Zestawienia/Kontrola_QA_rev2.csv.
"""
import csv
import html
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import ezdxf

import bglib as L
import plans

ROOT = Path(r"C:\Projects\Bagnowka\Projekt wykonawczy rev2")
OUT = L.OUT
SPEC = L.SPEC
PTS = {p["id"]: p for p in SPEC["points"]}
CIRC = {c["id"]: c for c in SPEC["circuits"]}
ISSUES = []
STATS = []
_TXT = {}


def issue(check, elem, msg):
    ISSUES.append((check, elem, msg))


def dxf_texts(name):
    if name not in _TXT:
        doc = ezdxf.readfile(str(OUT / f"{name}.dxf"))
        msp = doc.modelspace()
        items = []
        for t in msp.query("TEXT"):
            items.append((t.dxf.text, t))
        _TXT[name] = (doc, items)
    return _TXT[name]


def tokens(name):
    doc, items = dxf_texts(name)
    tk = Counter()
    for s, _ in items:
        for w in s.split():
            tk[w] += 1
    return tk


def words_present(src, tk):
    """Słowa tekstu źródłowego nieobecne w tekstach arkusza (wykrywa ucięcia)."""
    return [w for w in src.split() if tk[w] == 0]


# ------------------------------------------------------------------ 1. CSV
def check_csv():
    d = ROOT / "Zestawienia"

    def rd(n):
        with open(d / n, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f, delimiter=";"))
    n = 0
    rows = rd("Punkty.csv")
    if len(rows) != len(SPEC["points"]):
        issue("CSV", "Punkty.csv", f"liczba wierszy {len(rows)} ≠ {len(SPEC['points'])}")
    for r, p in zip(rows, SPEC["points"]):
        n += 1
        exp = {"ID": p["id"], "Pom.": p["room"], "Opis": p["desc"], "h [cm]": p["h"], "Rozdz.": p["board"],
               "Sterowanie / adres": p["ctrl"], "Obwód": p["circuit"], "Kabel": " ".join([p["cable"]] + [x["cable"] for x in p["extra_cables"]]),
               "Typ": p["type"], "X [mm]": str(p["xy"][0]) if p["xy"] else "", "Y [mm]": str(p["xy"][1]) if p["xy"] else ""}
        for k, v in exp.items():
            if r.get(k) != v:
                issue("CSV", f"Punkty.csv {p['id']}", f"{k}: '{r.get(k)}' ≠ '{v}'")
    rows = rd("Obwody.csv")
    for r, c in zip(rows, SPEC["circuits"]):
        n += 1
        for k, v in {"Obwód": c["id"], "Szyna": c["bus"], "Faza": c["phase"], "Odbiór": c["load"], "Zabezp.": c["prot"],
                     "RCD / grupa": c["rcd"], "Kabel": c["cable"]}.items():
            if r.get(k) != v:
                issue("CSV", f"Obwody.csv {c['id']}", f"{k}: '{r.get(k)}' ≠ '{v}'")
    rows = rd("Kable.csv")
    for r, c in zip(rows, SPEC["cables"]):
        n += 1
        for k, v in {"Kabel": c["id"], "Typ": c["type"], "Od": c["from"], "Do": c["to"], "L [m]": str(c["len"]), "Obwód": c["circuit"]}.items():
            if r.get(k) != v:
                issue("CSV", f"Kable.csv {c['id']}", f"{k}: '{r.get(k)}' ≠ '{v}'")
    rows = rd("Przydzial_IO.csv")
    flat = [(b, x) for b, rws in SPEC["io"].items() for x in rws]
    for r, (b, x) in zip(rows, flat):
        n += 1
        if r.get("Moduł") != x["module"] or r.get("Przydział") != x["assign"]:
            issue("CSV", f"Przydzial_IO.csv {x['module']}", "przydział ≠ dane")
    if len(rows) != len(flat):
        issue("CSV", "Przydzial_IO.csv", f"liczba wierszy {len(rows)} ≠ {len(flat)}")
    STATS.append(("CSV ↔ dane rev2 (pole po polu)", n))


# ------------------------------------------------------------------ 2. rzuty
def check_plans():
    n = 0
    for code, cfg in plans.SHEETS.items():
        doc, items = dxf_texts(code)
        tk = tokens(code)
        drawn = Counter()
        attrs = {}
        for ins in doc.modelspace().query("INSERT"):
            if not ins.has_attrib("ID"):
                continue
            pid = ins.get_attrib_text("ID")
            drawn[pid] += 1
            attrs[pid] = {a.dxf.tag: a.dxf.text for a in ins.attribs}
        exp = [p for p in plans.sheet_points(cfg) if plans.sym_for(p)[0]]
        for p in exp:
            n += 1
            pid = p["id"]
            if drawn[pid] != 1:
                issue(f"Rzut {code}", pid, f"narysowany {drawn[pid]} razy (oczekiwano 1)")
                continue
            a = attrs[pid]
            cab = " ".join([p["cable"]] + [e["cable"] for e in p["extra_cables"]])
            for tag, v in (("OBWOD", p["circuit"]), ("KABEL", cab), ("ADRES", p["ctrl"])):
                if a.get(tag) != v:
                    issue(f"Rzut {code}", pid, f"atrybut {tag} '{a.get(tag)}' ≠ '{v}'")
            if tk[pid] == 0 and tk[pid + "?"] == 0:
                issue(f"Rzut {code}", pid, "brak ID w opisach / wykazie")
            miss = words_present(p["desc"], tk)
            if miss:
                issue(f"Wykaz {code}", pid, f"opis niepełny — brak słów: {' '.join(miss[:6])}")
            if p["circuit"] not in ("", "—") and words_present(p["circuit"], tk):
                issue(f"Wykaz {code}", pid, f"brak obwodu {p['circuit']}")
            for c in cab.split():
                if c != "—" and tk[c] == 0:
                    issue(f"Wykaz {code}", pid, f"brak kabla {c}")
        extra = set(drawn) - {p["id"] for p in exp}
        for pid in sorted(extra):
            issue(f"Rzut {code}", pid, "punkt spoza danych arkusza")
        for note in plans.NOTES[code]:
            miss = words_present(note, tk)
            if miss:
                issue(f"Rzut {code}", "uwagi", f"uwaga niepełna: {note[:50]}…")
    STATS.append(("Rzuty E02–E07: punkty, atrybuty, wykaz (str. 2), uwagi", n))


# ------------------------------------------------------------------ 3. schematy
ROWS = ["Obwód", "Faza", "Zabezp.", "RCD / gr.", "Przewód", "Kable / Lmax", "P [kW]", "Δu [%]"]
TAB_TOP, ROW_H = 138.0, 6.2


def check_schem():
    n = 0
    seen = set()
    for code in ("E10.3", "E10.4", "E11.1", "E11.2", "E11.3", "E11.4"):
        doc, items = dxf_texts(code)
        tk = tokens(code)
        cells = defaultdict(list)
        for s, t in items:
            if t.dxf.layer != "S-TABELA":
                continue
            p = t.dxf.align_point if t.dxf.hasattr("align_point") else t.dxf.insert
            r = int((TAB_TOP - p.y) // ROW_H)
            if 0 <= r < len(ROWS) and p.x > 55:
                cells[(round(p.x, 1), r)].append((-p.y, s))
        cols = sorted({x for (x, r) in cells})
        for x in cols:
            def cell(r):
                return " ".join(s for _, s in sorted(cells.get((x, r), [])))
            cid = cell(0).replace("RPral- ", "RPral-")
            if cid not in CIRC:
                continue
            n += 1
            seen.add(cid)
            c = CIRC[cid]
            three = "3P" in c["prot"] or c["phase"] == "L1-L3"
            exp = {1: "3F" if three else c["phase"], 2: c["prot"].replace("RCBO ", ""),
                   4: c["cable"].replace(" (wewn.)", "")}
            for r, v in exp.items():
                got = cell(r)
                if got.replace(" ", "") != v.replace(" ", ""):
                    issue(f"Schemat {code}", cid, f"{ROWS[r]}: '{got}' ≠ '{v}'")
            load = re.sub(r"\s*—\s*zrzut K-ZN\d\s*\[rev2\]", "", c["load"])
            miss = words_present(load, tk)
            if miss:
                issue(f"Schemat {code}", cid, f"opis odbioru niepełny — brak: {' '.join(miss[:6])}")
    for cid, c in CIRC.items():
        b = cid.split("-Q")[0]
        num = int(cid.split("-Q")[1])
        if b == "RG" and (num <= 18 or 31 <= num <= 42) or b in ("RA", "RPral", "RP1"):
            if cid not in seen:
                issue("Schematy E10/E11", cid, "obwód nie występuje w tabeli schematu")
    STATS.append(("Schematy E10.3–E11.4: faza, zabezpieczenie, przewód, opis", n))


# ------------------------------------------------------------------ 4. E12
E12_PLAN = [("E12.3", "RG", ["IO1", "IO2"]), ("E12.4", "RG", ["IO3", "GW"]), ("E12.5", "R-AUT", ["IO1", "IO2"]),
            ("E12.6", "R-AUT", ["PWM1", "PWM2", "DIM1", "DIM2", "GW"]), ("E12.7", "RPral", ["IO1", "IO2"]),
            ("E12.8", "RPral", ["IO3", "PWM1", "PWM2"]), ("E12.9", "RPral", ["DIM1", "GW"]), ("E12.10", "RP1", ["IO1", "IO2"]),
            ("E12.11", "RP1", ["PWM1", "PWM2", "GW"])]


def check_e12():
    n = 0
    where = {}
    for code, board, units in E12_PLAN:
        for u in units:
            where[(board, u)] = code
    for board, rws in SPEC["io"].items():
        for r in rws:
            unit = r["module"].split("/")[1]
            code = where.get((board, unit))
            if not code:
                issue("E12", r["module"], "moduł bez arkusza zacisków")
                continue
            tk = tokens(code)
            for it in [x.strip() for x in r["assign"].split(";") if x.strip()]:
                n += 1
                m = re.match(r"(DO\d\d|DI\d\d|CH\d(?:-\d)?|IN\d|O\d|RS485)\s+(.*)", it)
                if not m:
                    continue
                miss = words_present(m.group(2), tk)
                if miss:
                    issue(f"E12 {code}", f"{r['module']} {m.group(1)}", f"opis zacisku niepełny — brak: {' '.join(miss[:6])}")
    STATS.append(("E12: przypisania wejść/wyjść (kanał + pełny opis)", n))


# ------------------------------------------------------------------ 5. E14
def check_e14():
    n = 0
    sheet = {"RG": "E14.1", "RA": "E14.3", "RPral": "E14.4", "RP1": "E14.5"}
    for cid, c in CIRC.items():
        b = cid.split("-Q")[0]
        if c["prot"].startswith("—") and cid != "RG-Q04":
            continue
        code = sheet[b]
        tk = tokens(code)
        n += 1
        if tk[cid] == 0:
            issue(f"E14 {code}", cid, "obwód nie występuje w tabeli aparatów")
        miss = words_present(c["load"], tk)
        if miss:
            issue(f"E14 {code}", cid, f"opis odbioru niepełny — brak: {' '.join(miss[:6])}")
    STATS.append(("E14: obwody i opisy odbiorów w tabelach aparatów", n))


# ------------------------------------------------------------------ 6. E08, E01, K00
def check_misc():
    n = 0
    tk = tokens("E08")
    for p in SPEC["points"]:
        n += 1
        if tk[p["id"]] == 0 and tk[p["id"] + "?"] == 0:
            issue("E08 karty", p["id"], "brak punktu w kartach pomieszczeń")
        for c in [p["cable"]] + [e["cable"] for e in p["extra_cables"]]:
            if c and c != "—" and tk[c] == 0:
                issue("E08 karty", p["id"], f"brak kabla {c}")
    tk = tokens("E01")
    for p in [q for q in SPEC["points"] if q["layer"] == "E-TEREN" and q["xy"]] + [PTS["JAC"]]:
        n += 1
        miss = words_present(p["desc"], tk)
        if miss:
            issue("E01 tabela", p["id"], f"opis niepełny — brak: {' '.join(miss[:6])}")
    tk = tokens("K00")
    for blk, desc in plans.LEGEND_TEXT.items():
        n += 1
        miss = words_present(desc, tk)
        if miss:
            issue("K00 legenda", blk, f"opis niepełny — brak: {' '.join(miss[:6])}")
    STATS.append(("E08 karty pomieszczeń, E01 tabela terenu, K00 legenda", n))


# ------------------------------------------------------------------ 7. wielokropek
def check_ellipsis():
    n = 0
    sheets = json.loads((OUT / "sheets.json").read_text(encoding="utf-8"))
    for s in sheets:
        for f in {Path(s["dxf"]).stem, Path(s["plot_dxf"]).stem}:
            doc, items = dxf_texts(f)
            for txt, t in items:
                n += 1
                st = txt.rstrip()
                # pola do wypełnienia (linie kropkowe ≥ 4 kropki) nie są ucięciem
                if re.search(r"\.{4,}$", st):
                    continue
                if st.endswith("…") or re.search(r"\w\.\.\.$", st):
                    issue(f"Teksty {f}", st[:40], "tekst zakończony wielokropkiem (ucięty?)")
    STATS.append(("Wszystkie teksty arkuszy: brak ucięć wielokropkiem", n))


# ------------------------------------------------------------------ 8. opis HTML
def check_html():
    n = 0
    h = html.unescape((OUT / "opis.html").read_text(encoding="utf-8"))
    for p in SPEC["points"]:
        n += 1
        if p["desc"] not in h:
            issue("Opis 7.6", p["id"], "opis punktu niepełny w tab. 7.6")
    for c in SPEC["circuits"]:
        n += 1
        if c["load"] not in h:
            issue("Opis 7.1", c["id"], "opis obwodu niepełny w tab. 7.1")
    for c in SPEC["cables"]:
        n += 1
        if f">{c['id']}<" not in (OUT / "opis.html").read_text(encoding="utf-8"):
            issue("Opis 7.2", c["id"], "brak kabla w tab. 7.2")
    STATS.append(("Opis (tab. 7.1, 7.2, 7.6): pełne teksty", n))


# ------------------------------------------------------------------ 9. F — oznaczenia „do potwierdzenia przez inwestora”
def check_holds():
    n = 0
    SPEC1 = L.SPEC1
    P1 = {p["id"]: p for p in SPEC1["points"]}
    d = ROOT / "Zestawienia"
    with open(d / "Punkty.csv", encoding="utf-8-sig", newline="") as f:
        csvp = {r["ID"]: r for r in csv.DictReader(f, delimiter=";")}
    sheet_of = {}
    for code, cfg in plans.SHEETS.items():
        for p in plans.sheet_points(cfg):
            if plans.sym_for(p)[0]:
                sheet_of[p["id"]] = code
    for p in SPEC["points"]:
        if not p.get("hold"):
            continue
        n += 1
        if csvp.get(p["id"], {}).get("Do potwierdzenia przez inwestora") != "tak":
            issue("F oznaczenia", p["id"], "brak oznaczenia w Punkty.csv")
        code = sheet_of.get(p["id"])
        if code:
            tk = tokens(code)
            if tk[p["id"] + "?"] == 0:
                issue("F oznaczenia", p["id"], f"brak znaku „?” przy ID na {code}")
            if words_present("do potwierdzenia przez inwestora", tk):
                issue("F oznaczenia", p["id"], f"brak opisu „do potwierdzenia przez inwestora” w wykazie {code}")
    for code, key in (("E10.1", "do potwierdzenia przez inwestora"), ("E10.2", "AGR + QS-B2 — do potwierdzenia przez inwestora")):
        n += 1
        doc, items = dxf_texts(code)
        if not any(key in s_ for s_, _ in items):
            issue("F oznaczenia", f"AGR / QS-B2 ({code})", "brak opisu „do potwierdzenia przez inwestora”")
    for bid in ("LZ-S", "LZ-J"):
        n += 1
        if tokens("E02")[bid + "?"] == 0:
            issue("F oznaczenia", bid, "brak znaku „?” na E02")
    n += 1
    if not any("LZ-S i LZ-J — do potwierdzenia przez inwestora" in s_ for s_, _ in dxf_texts("E11.1")[1]):
        issue("F oznaczenia", "LZ-S / LZ-J (E11.1)", "brak uwagi")
    for pid in ("KL24", "KL25"):
        n += 1
        a_, b_ = PTS[pid], P1[pid]
        for k in ("desc", "ctrl", "h", "xy", "circuit", "cable", "type", "board"):
            if a_.get(k) != b_.get(k):
                issue("F bez zmian", pid, f"pole {k} zmienione względem rev1")
    STATS.append(("F: elementy wstrzymane oznaczone (rysunki „?”, wykazy, CSV, schematy); KL24/KL25 bez zmian", n))


# ------------------------------------------------------------------ 10. PMS — sprzęt stopni i bilans
PMS_IO = {0: [("RG/GW", "RS485", "LM01")], 1: [("RG/GW", "RS485", "W10")],
          2: [("RG/IO2", "DO06", "W8-EN"), ("RG/GW", "RS485", "W8")],
          3: [("RG/IO1", "DO05", "OG2"), ("RG/IO1", "DO06", "OG3"), ("RG/IO1", "DO07", "ŚW1"), ("RG/IO1", "DO08", "RS-D2"),
              ("RG/IO3", "DO10", "DZ-P")] + [("RG/IO3", f"DO0{i}", f"NAW{i}") for i in range(1, 9)],
          4: [("RG/IO2", "DO09", "K-ZN3")], 5: [("RG/IO2", "DO08", "K-ZN2")], 6: [("RG/IO2", "DO07", "K-ZN1")],
          7: [("RG/IO2", "DO01", "ZRZUT")], 8: [("RG/IO2", "DO03", "EVU")]}
# wiersze bilansu odłączane w stopniu → słowa kluczowe nazw odbiorów (st. 7: wszystkie wiersze szyny B2)
PMS_ROWS = {1: ("BESS",), 2: ("Wallbox W8",), 3: ("OG2", "RS-D2", "DZ-P"), 4: ("Jacuzzi",), 5: ("grzałka",), 6: ("Sauna",),
            8: ("sprężarka",)}
PMS_TXT = ("> 30 A przez 5 s", "> 32 A przez 2 s")


def check_pms():
    import docs
    n = 0
    io = {r["module"]: r["assign"] for b, rws in SPEC["io"].items() for r in rws}
    for st, outs in PMS_IO.items():
        for mod, ch, key in outs:
            n += 1
            chans = [x.strip() for x in re.split(r";\s*", io.get(mod, ""))]
            if not any(x.startswith(ch + " ") and key in x for x in chans):
                issue("PMS", f"st. {st}", f"brak {mod}.{ch} → {key} w przydziale IO")
    cab = {c["id"]: c for c in SPEC["cables"]}
    for cid, to in (("C447", "ZRZUT-RPral"), ("C190", "ZRZUT-RP1")):
        n += 1
        if cab.get(cid, {}).get("to") != to:
            issue("PMS", cid, f"brak kabla linii ZRZUT do {to}")
    for code, keys in (("E10.3", ("K-ZN1", "K-ZN2", "K-ZN3")), ("E14.1", ("K-ZN1", "K-ZN2", "K-ZN3")),
                       ("E11.3", ("K-B2",)), ("E11.4", ("K-B2",)), ("E14.4", ("K-B2",)), ("E14.5", ("K-B2",))):
        tk = tokens(code)
        for k in keys:
            n += 1
            if tk[k] == 0:
                issue("PMS", f"{k} ({code})", "aparat stopnia nie występuje na arkuszu")
    for cid in ("RG-Q35", "RA-Q10"):
        n += 1
        if CIRC[cid]["phase"] != "L2":
            issue("PMS fazy", cid, f"faza {CIRC[cid]['phase']} ≠ L2")
    bil = docs.bilans()
    rows = {r["lp"]: r for r in bil["rows"]}
    for nr, desc, rws in docs.PMS_ST:
        for rw in rws:
            n += 1
            r = rows[33 if rw == "33a" else rw]
            name = r["raw"][1]
            if nr == 7:
                if r["bus"] != "B2":
                    issue("PMS bilans", f"st. 7 wiersz {rw}", f"odbiór „{name}” nie jest na szynie B2")
            elif not any(k in name for k in PMS_ROWS[nr]):
                issue("PMS bilans", f"st. {nr} wiersz {rw}", f"odbiór „{name}” nie odpowiada stopniowi")
    for r in bil["rows"]:
        if r["bus"] == "B2":
            n += 1
            if r["lp"] not in docs.PMS_ST[6][2]:
                issue("PMS bilans", f"wiersz {r['lp']}", "odbiór szyny B2 poza stopniem 7")
    n += 1
    if max(bil["final"]) > 32.0:
        issue("PMS bilans", "zapotrzebowanie niesterowane", f"maks. {max(bil['final']):.1f} A > 32 A")
    # te same progi PMS na arkuszach i w opisie
    import html as _h
    srcs = {code: re.sub(r"\s+", " ", " ".join(s_ for s_, _ in dxf_texts(code)[1])) for code in ("E10.3", "E12.2")}
    hp = OUT / "opis.html"
    if hp.exists():
        srcs["opis (rozdz. 2.1, 4)"] = re.sub(r"\s+", " ", _h.unescape(re.sub("<[^>]+>", " ", hp.read_text(encoding="utf-8"))))
    for where, txt in srcs.items():
        for k in PMS_TXT:
            n += 1
            if k not in txt:
                issue("PMS progi", where, f"brak progu „{k}”")
    STATS.append(("PMS: wyjścia, kable i aparaty stopni 1–8, przypisanie wierszy bilansu, fazy RG-Q35/RA-Q10, progi na arkuszach i w opisie, "
                  "zapotrzebowanie niesterowane ≤ 32 A", n))


# ------------------------------------------------------------------ 11. D4 — wydruk A2: kolor tylko rev2, tekst ≥ 2,5 mm
def check_print():
    n = 0
    for code in plans.SHEETS:
        doc = ezdxf.readfile(str(OUT / f"{code}_print.dxf"))
        for lay in doc.layers:
            nm = lay.dxf.name
            if nm.startswith(("E-", "S-")) and lay.color not in (7, 8):
                issue("D4 wydruk", f"{code} warstwa {nm}", f"kolor warstwy {lay.color} (oczekiwano 7/8)")
        for e in doc.modelspace():
            lay = e.dxf.layer
            if not lay.startswith("E-"):
                continue
            n += 1
            col = e.dxf.color if e.dxf.hasattr("color") else 256
            if col not in (256, 0, 7, 8, L.REV_COLOR):
                issue("D4 wydruk", f"{code} {e.dxftype()} {e.dxf.handle}", f"kolor {col} spoza palety (czarny/szary/rev2)")
            if e.dxftype() == "TEXT" and e.dxf.height < 2.5 * plans.S - 1e-6:
                issue("D4 wydruk", f"{code} '{e.dxf.text[:30]}'", f"tekst {e.dxf.height / plans.S:.2f} mm < 2,5 mm")
    STATS.append(("D4: wydruk rzutów — pióra czarne/szare, kolor tylko rev2, teksty ≥ 2,5 mm", n))


def run(write=True):
    ISSUES.clear()
    STATS.clear()
    for f in (check_csv, check_plans, check_schem, check_e12, check_e14, check_misc, check_ellipsis, check_html, check_holds,
              check_pms, check_print):
        f()
    if write:
        with open(ROOT / "Zestawienia" / "Kontrola_QA_rev2.csv", "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh, delimiter=";")
            w.writerow(["Kontrola", "Sprawdzonych elementów", "Niezgodności"])
            per = Counter(i[0].split(" ")[0] for i in ISSUES)
            for name, cnt in STATS:
                w.writerow([name, cnt, sum(1 for i in ISSUES if name.split(" ")[0].rstrip(":") in i[0])])
            w.writerow([])
            w.writerow(["Kontrola", "Element", "Niezgodność"])
            for i in ISSUES:
                w.writerow(list(i))
    return STATS, ISSUES


if __name__ == "__main__":
    stats, issues = run(write="--nowrite" not in sys.argv)
    for name, cnt in stats:
        print(f"{name}: sprawdzonych {cnt}")
    print("NIEZGODNOŚCI:", len(issues))
    for i in issues[:60]:
        print("  ", " | ".join(i))
