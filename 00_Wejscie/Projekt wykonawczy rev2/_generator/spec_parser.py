# -*- coding: utf-8 -*-
"""Parser specyfikacji Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md -> spec.json.

Czyta tabele Markdown z rozdzialow 2.x (obwody), 3.x (punkty CAD), 3.9 (trasy, przepusty),
3.10 (rozdzielnice), 4.1 (kable), 4.4 (przydzial I/O). Wiersze "↳" dopisuja kolejne kable
do poprzedniego punktu.
"""
import json
import re
import sys
from pathlib import Path

SPEC = Path(r"C:\Projects\Bagnowka\Specyfikacja_Elektryka_SmartHome_Bagnowka_v1.md")
OUT = Path(__file__).with_name("spec.json")


def clean(cell: str) -> str:
    cell = cell.strip()
    cell = re.sub(r"\*\*(.*?)\*\*", r"\1", cell)
    return cell.strip()


def split_row(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [clean(c) for c in line.split("|")]


def sections(md: str):
    """Zwraca liste (naglowek, tekst) dla naglowkow ###/##."""
    out = []
    cur_h, buf = None, []
    for line in md.splitlines():
        m = re.match(r"^(#{2,3})\s+(.*)$", line)
        if m:
            if cur_h is not None:
                out.append((cur_h, "\n".join(buf)))
            cur_h, buf = m.group(2).strip(), []
        else:
            buf.append(line)
    if cur_h is not None:
        out.append((cur_h, "\n".join(buf)))
    return out


def tables(text: str):
    """Wszystkie tabele w sekcji jako listy wierszy (pierwszy = naglowek)."""
    res, cur = [], []
    for line in text.splitlines():
        if line.strip().startswith("|"):
            cur.append(line)
        else:
            if cur:
                res.append(cur)
                cur = []
    if cur:
        res.append(cur)
    parsed = []
    for t in res:
        rows = [split_row(l) for l in t]
        rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c or "---") for c in r)]
        parsed.append(rows)
    return parsed


def parse_xy(s):
    m = re.match(r"\s*(-?\d+(?:[.,]\d+)?)\s*;\s*([−-]?\s*\d+(?:[.,]\d+)?)", s or "")
    if not m:
        return None
    x = float(m.group(1).replace(",", "."))
    y = float(m.group(2).replace("−", "-").replace(" ", "").replace(",", "."))
    return [x, y]


def main():
    md = SPEC.read_text(encoding="utf-8")
    secs = sections(md)
    data = {"circuits": [], "points": [], "routes": [], "passages": [], "boards": [],
            "cables": [], "io": {}, "removed_cables": []}

    for head, text in secs:
        code = head.split()[0]
        tabs = tables(text)
        # --- obwody rozdzielnic
        if code in ("2.6", "2.7", "2.8", "2.9"):
            board = {"2.6": "RG", "2.7": "R-AUT", "2.8": "RPral", "2.9": "RP1"}[code]
            for t in tabs:
                hdr = t[0]
                if hdr[0] != "Obwód":
                    continue
                for r in t[1:]:
                    d = dict(zip(hdr, r))
                    data["circuits"].append({
                        "board": board, "id": d["Obwód"], "bus": d["Szyna"], "phase": d["Faza"],
                        "load": d["Odbiór"], "prot": d["Zabezp."], "rcd": d["RCD / grupa"],
                        "cable": d["Kabel"], "p_kw": float(d["P [kW]"].replace(",", ".")),
                    })
        # --- punkty warstw CAD
        elif code.startswith("3.") and code not in ("3.0", "3.9", "3.10"):
            layer = head.split()[1] if len(head.split()) > 1 else head
            for t in tabs:
                hdr = t[0]
                if hdr[0] != "ID":
                    continue
                last = None
                for r in t[1:]:
                    d = dict(zip(hdr, r))
                    if d["ID"] == "↳":
                        if last is not None:
                            last["extra_cables"].append({
                                "cable": d.get("Kabel", ""), "type": d.get("Typ", ""),
                                "from": d.get("Od", ""), "len": d.get("L [m]", ""),
                            })
                        continue
                    p = {
                        "layer": layer, "sec": code, "id": d["ID"], "room": d["Pom."],
                        "desc": d["Opis"], "h": d["h [cm]"], "xy": parse_xy(d["X; Y [mm]"]),
                        "xy_raw": d["X; Y [mm]"], "board": d["Rozdz."], "ctrl": d["Sterowanie / adres"],
                        "circuit": d["Obwód"], "cable": d["Kabel"], "type": d["Typ"], "from": d["Od"],
                        "len": d["L [m]"], "grp": d["Gr. LED"], "status": d["Status"],
                        "note": d["Uwagi"], "extra_cables": [],
                    }
                    data["points"].append(p)
                    last = p
        elif code == "3.9":
            for t in tabs:
                hdr = t[0]
                if hdr[0] == "ID trasy":
                    for r in t[1:]:
                        d = dict(zip(hdr, r))
                        data["routes"].append({"id": d["ID trasy"], "path": d["Przebieg"],
                                               "content": d["Zawartość"], "constr": d["Konstrukcja"],
                                               "note": d["Uwagi"]})
                elif hdr[0] == "ID" and "Rury" in hdr:
                    for r in t[1:]:
                        d = dict(zip(hdr, r))
                        data["passages"].append({"id": d["ID"], "place": d["Miejsce"],
                                                 "xy": parse_xy(d["X; Y [mm]"]), "pipes": d["Rury"],
                                                 "cables": d["Kable"]})
        elif code == "3.10":
            for t in tabs:
                hdr = t[0]
                if hdr[0] != "ID":
                    continue
                for r in t[1:]:
                    d = dict(zip(hdr, r))
                    data["boards"].append({"id": d["ID"], "room": d["Pom."], "xy": parse_xy(d["X; Y [mm]"]),
                                           "level": d["Kondygnacja"], "dims": d["Wymiary (szer. × wys. × gł.)"],
                                           "h": d["h dolnej krawędzi [cm]"], "supply": d["Zasilanie"],
                                           "note": d["Uwagi"]})
        elif code == "4.1":
            for t in tabs:
                hdr = t[0]
                if hdr[0] == "Kabel" and "Typ" in hdr:
                    for r in t[1:]:
                        d = dict(zip(hdr, r))
                        data["cables"].append({"id": d["Kabel"], "type": d["Typ"], "from": d["Od"],
                                               "to": d["Do"], "room": d["Pom."], "len": d["L [m]"],
                                               "circuit": d["Obwód"], **({"order": d["Zamówić"]} if "Zamówić" in d else {})})
                elif hdr[0] == "Kabel":
                    for r in t[1:]:
                        data["removed_cables"].append(dict(zip(hdr, r)))
        elif code == "4.4":
            board = None
            for line in text.splitlines():
                m = re.match(r"^\*\*(.+?)\*\*\s*$", line.strip())
                if m:
                    board = m.group(1)
                if line.strip().startswith("|") and board and not line.strip().startswith("| Moduł") and not re.match(r"^\|\s*-", line.strip()):
                    r = split_row(line)
                    if len(r) >= 5:
                        data["io"].setdefault(board, []).append({"module": r[0], "assign": r[1], "used": r[2],
                                                                  "cap": r[3], "free": r[4]})
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("circuits", len(data["circuits"]), "points", len(data["points"]), "routes", len(data["routes"]),
          "passages", len(data["passages"]), "boards", len(data["boards"]), "cables", len(data["cables"]),
          "removed", len(data["removed_cables"]), "io boards", {k: len(v) for k, v in data["io"].items()})


if __name__ == "__main__":
    main()
