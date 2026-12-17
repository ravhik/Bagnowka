# -*- coding: utf-8 -*-
"""Lista arkuszy rev2 (kolejność wykazu rysunków) → out/sheets.json: kod, nazwa pliku, tytuł, format, skala, strony (okna)."""
import json
import re
import unicodedata

import bglib as L

TITLES = [
    ("K00", "Legenda symboli i zasady oznaczeń"),
    ("E01", "Plan terenu — instalacje zewnętrzne i doziemne"),
    ("E02", "Rzut parteru — oświetlenie i sterowanie"),
    ("E03", "Rzut piętra — oświetlenie i sterowanie"),
    ("E04", "Rzut parteru — gniazda, odbiory siłowe, napędy"),
    ("E05", "Rzut piętra — gniazda, odbiory siłowe, napędy"),
    ("E06", "Rzut parteru — teletechnika, SATEL, HVAC"),
    ("E07", "Rzut piętra — teletechnika, SATEL, HVAC"),
    ("E07.2", "Rzut dachu — PV, LPS, maszt, ogrzewanie rynien"),
    ("E08", "Trasy kablowe, pion i przepusty; karty pomieszczeń"),
    ("E10.1", "Schemat strukturalny zasilania budynku"),
    ("E10.2", "Schemat zasadniczy RG-E — zasilanie, pomiar i źródła"),
    ("E10.3", "Schemat zasadniczy RG-E — odpływy szyny N (RG-Q01…Q18)"),
    ("E10.4", "Schemat zasadniczy RG-E — odpływy szyny B1 (RG-Q31…Q42)"),
    ("E11.1", "Schemat zasadniczy rozdzielnicy R-AUT (1.14) — sekcja B1"),
    ("E11.2", "Schemat zasadniczy rozdzielnicy R-AUT (1.14) — sekcja N"),
    ("E11.3", "Schemat zasadniczy rozdzielnicy RPral (1.03)"),
    ("E11.4", "Schemat zasadniczy rozdzielnicy RP1 (2.07)"),
    ("E12.1", "Automatyka — połączenia typowe (1/2)"),
    ("E12.2", "Automatyka — połączenia typowe (2/2): bezpieczeństwo L0, zrzuty N, światła nocne, lustro"),
    ("E12.3", "Schemat zacisków RG-A — IO1, IO2"),
    ("E12.4", "Schemat zacisków RG-A — IO3, GW"),
    ("E12.5", "Schemat zacisków R-AUT — IO1, IO2"),
    ("E12.6", "Schemat zacisków R-AUT — PWM, DIM, GW"),
    ("E12.7", "Schemat zacisków RPral — IO1, IO2"),
    ("E12.8", "Schemat zacisków RPral — IO3, PWM"),
    ("E12.9", "Schemat zacisków RPral — DIM, GW"),
    ("E12.10", "Schemat zacisków RP1 — IO1, IO2"),
    ("E12.11", "Schemat zacisków RP1 — PWM, GW"),
    ("E13.1", "Sieć LAN / PoE — schemat strukturalny i RACK"),
    ("E13.2", "System alarmowy SATEL — schemat blokowy i przydział linii"),
    ("E14.1", "Widok rozdzielnicy RG-E (garaż 1.15) — rozmieszczenie aparatów"),
    ("E14.2", "Widok rozdzielnicy RG-A (garaż 1.15) — automatyka"),
    ("E14.3", "Widok rozdzielnicy R-AUT (1.14) — sekcje B1 i N"),
    ("E14.4", "Widok rozdzielnicy RPral (1.03)"),
    ("E14.5", "Widok rozdzielnicy RP1 (2.07)"),
    ("E15.1", "Pom. 1.14 i ściana garażu — rzut 1:20 + elewacje ścian, wariant 1 (rev1)"),
    ("E15.2", "Pom. 1.14 i ściana garażu — rzut 1:20 + elewacje ścian, wariant 2 (koordynacja)"),
]
PAPER_NAME = {"A3": "ISO A3 (297.00 x 420.00 MM)", "A2": "ISO A2 (420.00 x 594.00 MM)", "A1": "ISO A1 (594.00 x 841.00 MM)"}
SCALE = {"E01": 150, "E02": 50, "E03": 50, "E04": 50, "E05": 50, "E06": 50, "E07": 50, "E07.2": 100, "E08": 100,
         "E15.1": 20, "E15.2": 20}


def slug(s):
    s = s.replace("ł", "l").replace("Ł", "L")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return s


def main():
    win = json.loads((L.OUT / "windows.json").read_text())
    out = []
    for code, title in TITLES:
        w = win[code]
        pages = w.get("pages") or [w["window"]]
        paper = w.get("paper", "A3")
        sc = SCALE.get(code, 1)
        plot_dxf = w.get("print") or w["dxf"]
        out.append(dict(code=code, title=title, name=code.replace(".", "-") + "_" + slug(title)[:70], paper=paper,
                        paper_name=PAPER_NAME[paper], scale=sc, pages=pages, dxf=w["dxf"], plot_dxf=plot_dxf))
    (L.OUT / "sheets.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(len(out), "arkuszy,", sum(len(s["pages"]) for s in out), "stron")


if __name__ == "__main__":
    main()
