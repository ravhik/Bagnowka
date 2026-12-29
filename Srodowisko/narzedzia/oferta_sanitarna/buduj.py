# -*- coding: utf-8 -*-
"""Pakiet zapytania ofertowego: mail, zakres, arkusz XLSX do własnego porównania ofert, wyciąg z projektu architekta (bez danych inwestora), rysunki poglądowe."""
import re
import subprocess
import tempfile
from pathlib import Path

import pymupdf
from markdown_it import MarkdownIt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

import rysunki

ROOT = rysunki.ROOT
TU = Path(__file__).resolve().parent
OUT = ROOT / "02_Kondygnacje" / "Zapytanie_ofertowe_sanitarne"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PRYWATNE = ["Emilia Dutkiewicz", "Rafał Dutkiewicz", "ul. Korczaka 29/1", "05-800 Pruszków"]
CSS = """
@page { size: A4; margin: 16mm 16mm 17mm 16mm;
  @bottom-left { content: "Bagnówka, instalacje sanitarne: zakres do oferty, 29.12.2026"; font: 8pt Arial; color:#555; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt Arial; color:#555; } }
body { font: 10pt/1.42 Arial; color:#1a1a1a; margin:0; } h1 { font-size:20pt; margin:0 0 3mm; }
h2 { font-size:14pt; margin:7mm 0 2.5mm; border-bottom:1.2px solid #444; padding-bottom:1mm; break-after:avoid; } h3 { font-size:11pt; margin:4.5mm 0 1.5mm; break-after:avoid; }
p { margin:1.8mm 0; } ul,ol { margin:1.5mm 0; padding-left:6mm; } li { margin:.9mm 0; break-inside:avoid; }
table { border-collapse:collapse; width:100%; margin:2mm 0 3mm; font-size:9.2pt; break-inside:avoid; } th,td { border:.6px solid #aaa; padding:1.2mm 1.8mm; text-align:left; vertical-align:top; } th { background:#e9ecef; }
blockquote { margin:3mm 0; padding:2mm 4mm; border:1px solid #b98a2f; background:#fdf6e6; }
"""


def pdf(html, cel):
    cel.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        h = Path(d) / "o.html"
        h.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/p", "--no-pdf-header-footer", f"--print-to-pdf={cel}", h.as_uri()], timeout=120, capture_output=True)
    assert cel.exists(), cel


def architekt(cel):
    """Kopia stron potrzebnych do wyceny. Nazwiska i adres inwestora usunięte trwale (redakcja PDF), autorzy projektu zostają."""
    o = pymupdf.open()
    z = pymupdf.open(ROOT / "00_Wejscie/D_PT_BAGNÓWKA_2026_08_01.pdf")
    b = pymupdf.open(ROOT / "00_Wejscie/PB_BAGNOWKA_26_08_2026.pdf")
    toc = []
    for src, str_, t in ((z, range(36, 46), "Opis instalacji sanitarnych"), (z, [47], "S-01 plan sytuacyjny"), (z, [48, 49], "SO-01, SO-02 ogrzewanie"), (z, [52, 53], "SV-02, SV-03 wentylacja"),
                         (z, [54, 55, 56, 57], "SW-01…SW-04 woda i kanalizacja"), (b, [2, 3], "Rzuty parteru i poddasza"), (b, [5, 6, 7], "Przekroje")):
        toc.append([1, t, len(o) + 1])
        for i in str_:
            o.insert_pdf(src, from_page=i - 1, to_page=i - 1, annots=False)
    n = 0
    for p in o:
        for w in PRYWATNE:
            for r in p.search_for(w):
                p.add_redact_annot(r, fill=(1, 1, 1))
                n += 1
        p.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
    o.set_toc(toc)
    o.set_metadata({"title": "Projekt architekta: instalacje sanitarne i rzuty (wyciąg do oferty)"})
    o.del_xml_metadata()
    cel.unlink(missing_ok=True)
    o.save(cel, garbage=4, deflate=True)
    print("usunięte pola z danymi inwestora:", n, "stron:", len(o))


POZ = [
    ("A. Projekt", [("Projekt wykonawczy: ogrzewanie, pompa ciepła, chłodzenie", "kpl."), ("Projekt wykonawczy: woda i kanalizacja", "kpl."), ("Projekt wykonawczy: rekuperacja", "kpl."),
                    ("Rysunek otworów i przepustów do uzgodnienia z konstruktorem", "kpl."), ("Dokumentacja powykonawcza (PDF i DWG)", "kpl.")]),
    ("B. Dolne źródło", [("Odwierty z sondami, wypełnienie, próby (założenie 3 × 100 m)", "m", 300), ("Rowy, rury do domu, kolektor, glikol, napełnienie", "kpl."), ("Test odpowiedzi termicznej gruntu (jeśli zalecany)", "kpl.")]),
    ("C. Pompa ciepła i kotłownia", [("Gruntowa pompa ciepła, klasa 12 kW", "szt."), ("Moduł chłodzenia pasywnego z ochroną przed skraplaniem", "kpl."), ("Zasobnik ciepłej wody 400 l", "szt."), ("Bufor (jeśli wynika z obliczeń)", "szt."),
                                      ("Pompy, armatura, naczynia, zabezpieczenia, izolacja", "kpl."), ("Montaż i uruchomienie przez serwis", "kpl.")]),
    ("D. Ogrzewanie podłogowe", [("Rura 16 × 2 z ułożeniem", "m", "L"), ("Rozdzielacze z szafkami i przepływomierzami", "szt.", 3), ("Siłowniki 24 V", "szt.", "n"), ("Przewody główne z izolacją", "kpl."), ("Próby, regulacja, protokół wygrzewania", "kpl.")]),
    ("E. Woda i kanalizacja", [("Kanalizacja pod płytą i przejścia przez fundament", "kpl."), ("Piony, podejścia, wywiewka", "kpl."), ("Woda zimna, ciepła, cyrkulacja z izolacją", "kpl."), ("Zestaw wodomierzowy, filtr, reduktor, zawór z napędem", "kpl."),
                                ("Zmiękczacz z obejściem", "szt."), ("Stelaże podtynkowe WC", "szt.", 3), ("Montaż białej armatury (bez armatury)", "kpl."), ("Rura do zbiornika na ścieki", "kpl.")]),
    ("F. Rekuperacja", [("Centrala ok. 600 m³/h z wymiennikiem entalpicznym", "szt."), ("Kanały, rozdzielacze, tłumiki, izolacja", "kpl."), ("Zawory nawiewne i wywiewne", "szt.", "z"), ("Czerpnia i wyrzutnia", "kpl."),
                        ("Kratka pęczniejąca EI 30 między 1.13 i 1.14", "szt."), ("Regulacja i protokół pomiarów", "kpl.")]),
    ("G. Pozostałe", [("Komunikacja: moduł Modbus TCP pompy ciepła, styki rekuperacji", "kpl."), ("Szkolenie, instrukcje, karty gwarancyjne", "kpl."), ("Inne konieczne pozycje (proszę opisać)", "kpl.")]),
]
OPCJE = [("Zbiornik szczelny na ścieki 10 m³ z montażem", "kpl."), ("Klimatyzacja: trzy osobne zestawy, jednostki zewnętrzne na płycie przy domu", "kpl.")]
PYT = ["Nazwa firmy, osoba do kontaktu, telefon", "Czy firma robi własny projekt wykonawczy? (tak / nie / z projektantem zewnętrznym)", "Kto podpisuje projekt (specjalność i numer uprawnień)", "Czy projektant ma ubezpieczenie OC", "Czas przygotowania projektu",
       "Czy cena projektu jest odliczana od wykonania", "Czy projekt mogę wykorzystać z innym wykonawcą", "Najbliższy termin rozpoczęcia prac", "Czas wykonania", "Kto wykonuje odwierty", "Zakres powierzany podwykonawcom", "Pompa ciepła: producent i model",
       "Centrala wentylacyjna: producent i model", "Autoryzacje producentów", "Gwarancja na robociznę", "Gwarancja na pompę ciepła i centralę", "Czas reakcji serwisu", "Etapy płatności", "Ważność oferty", "Czego cena nie obejmuje", "Proponowane zmiany w założeniach"]


def formularz(cel, q):
    wb = Workbook()
    w = wb.active
    w.title = "Ceny"
    sz, zol, nag = PatternFill("solid", fgColor="E9ECEF"), PatternFill("solid", fgColor="FFF8DC"), PatternFill("solid", fgColor="D5DCE4")
    kr = Border(*[Side(style="thin", color="AAAAAA")] * 4)
    zaw = Alignment(wrap_text=True, vertical="center")
    w["A1"], w["A2"] = "Porównanie ofert: instalacje sanitarne, dom jednorodzinny, Białystok, dz. 21/27", "Do własnego użytku: jedna kopia na firmę, żółte pola według jej oferty. Ceny netto w zł, ilości orientacyjne."
    w["A1"].font = Font(bold=True, size=14)
    w.append([])
    w.append(["Nr", "Pozycja", "Jedn.", "Ilość", "Cena jedn. netto", "Wartość netto", "Producent, model, uwagi"])
    for c in w[4]:
        c.font, c.fill, c.border, c.alignment = Font(bold=True), nag, kr, zaw
    sumy = []

    def grupa(t, poz, lit):
        w.append([t])
        g = w.max_row
        for c in w[g][:7]:
            c.fill, c.font, c.border = sz, Font(bold=True), kr
        for i, p in enumerate(poz, 1):
            il = p[2] if len(p) > 2 else 1
            il = {"L": round(q["L"], -1), "n": q["n"], "z": q["z"]}.get(il, il)
            r = w.max_row + 1
            w.append([f"{lit}{i}", p[0], p[1], il, None, f'=IF(E{r}="","",D{r}*E{r})', None])
            for c in w[r]:
                c.border, c.alignment = kr, zaw
            for k in "DEG":
                w[f"{k}{r}"].fill = zol
            for k in "EF":
                w[f"{k}{r}"].number_format = "#,##0.00"
        w[f"F{g}"] = f"=SUM(F{g+1}:F{w.max_row})"
        w[f"F{g}"].number_format = "#,##0.00"
        return g
    for t, p in POZ:
        sumy.append(grupa(t, p, t[0]))
    r = w.max_row + 1
    for i, (t, f, nf) in enumerate((("Razem netto, bez opcji", "=" + "+".join(f"F{g}" for g in sumy), "#,##0.00"), ("Stawka VAT (proszę wpisać)", None, "0%"), ("Razem brutto, bez opcji", f'=IF(F{r+1}="","",F{r}*(1+F{r+1}))', "#,##0.00"))):
        w[f"B{r+i}"], w[f"F{r+i}"] = t, f
        for k in "ABCDEFG":
            w[f"{k}{r+i}"].border, w[f"{k}{r+i}"].font = kr, Font(bold=True)
        w[f"F{r+i}"].number_format = nf
    w[f"F{r+1}"].fill = zol
    w.append([])
    grupa("H. Opcje, poza sumą", OPCJE, "H")
    for k, v in dict(A=6, B=58, C=8, D=9, E=17, F=18, G=46).items():
        w.column_dimensions[k].width = v
    w.freeze_panes = "A5"
    u = wb.create_sheet("Informacje o firmie")
    u.append(["Pytanie", "Odpowiedź"])
    for p in PYT:
        u.append([p, None])
    for i, x in enumerate(u.iter_rows(), 1):
        for c in x:
            c.border, c.alignment = kr, zaw
        if i == 1:
            for c in x:
                c.font, c.fill = Font(bold=True), nag
        else:
            x[1].fill = zol
            u.row_dimensions[i].height = 32
    u.column_dimensions["A"].width, u.column_dimensions["B"].width = 62, 80
    for a in (w, u):
        a.page_setup.orientation, a.page_setup.paperSize, a.page_setup.fitToWidth, a.page_setup.fitToHeight = "landscape", 9, 1, 0
        a.sheet_properties.pageSetUpPr.fitToPage = True
    w.print_title_rows = "4:4"
    wb.properties.creator = ""
    wb.save(cel)


def main():
    OUT.mkdir(exist_ok=True)
    h, q = rysunki.html()
    pdf(h, OUT / "3_Rysunki_pogladowe_instalacji.pdf")
    md = (TU / "zakres.md").read_text(encoding="utf-8")
    for k, v in dict(q, L=f"{round(q['L'], -1):.0f}", A=f"{q['A']:.0f}").items():
        md = md.replace("{{%s}}" % k, str(v))
    assert "{{" not in md
    pdf(f'<!doctype html><html lang="pl"><meta charset="utf-8"><title>Zakres i wymagania do oferty</title><style>{CSS}</style><body>{MarkdownIt("commonmark").enable("table").render(md)}</body></html>', OUT / "1_Zakres_i_wymagania.pdf")
    (OUT / "Nie_wysylac").mkdir(exist_ok=True)
    formularz(OUT / "Nie_wysylac/Porownanie_ofert.xlsx", q)
    architekt(OUT / "2_Projekt_architekta_wyciag.pdf")
    (OUT / "0_Mail.md").write_text((TU / "mail.md").read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
    # kontrola: dane inwestora nie mogą wyjść w żadnym załączniku
    for f in sorted(OUT.iterdir()):
        if f.suffix == ".pdf":
            d = pymupdf.open(f)
            t = " ".join(p.get_text() for p in d) + str(d.metadata)
            zle = re.findall(r"dutkiewicz|korczaka|pruszk|pesel|gliniana|porosły", t, re.I)
            assert not zle, (f.name, zle)
            print(f"{f.name}: {len(d)} str., {f.stat().st_size/1e6:.1f} MB")
        else:
            print(f"{f.name}: {f.stat().st_size/1e6:.2f} MB")


if __name__ == "__main__":
    main()
