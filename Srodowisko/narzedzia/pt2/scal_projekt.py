# -*- coding: utf-8 -*-
"""Scalenie projektu technicznego całego domu (PT03) z aktualnych arkuszy pokoi.
scal_projekt.py            składa tomy w Srodowisko/_build/PT03 i sprawdza komplet
scal_projekt.py --publikuj kopiuje sprawdzony wynik do 03_Projekt_Techniczny_Domu (bez katalogu 07, który publikuje scal_dom.py --tylko-ogrod)
Źródłem są opublikowane arkusze w 02_Kondygnacje. Skrypt niczego nie przerysowuje."""
import csv
import io
import json
import re
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pymupdf
import yaml
from markdown_it import MarkdownIt
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
K, BAZA, CEL, OUT = ROOT / "02_Kondygnacje", ROOT / "01_Baza_Domu", ROOT / "03_Projekt_Techniczny_Domu", ROOT / "Srodowisko/_build/PT03"
WYD, DATA, STAN = "PT03", "29.12.2026", "do uzgodnień branżowych, nie do realizacji"
CZ = {"ar": "C:/Windows/Fonts/arial.ttf", "arb": "C:/Windows/Fonts/arialbd.ttf"}
POKOJE = sorted([p for d in ("01_Parter", "02_Poddasze") for p in (K / d).iterdir() if p.is_dir() and p.name[:2] in ("1.", "2.")], key=lambda p: p.name)


NAZWY = dict(re.findall(r"^\| ([12]\.\d\d) ([^|]+?) \|", (K / "Komplet_instalacji.md").read_text("utf8"), re.M))


def sekrety_przyklad(kat):
    """Wzór secrets.yaml z kompletem haseł, których używają programy w folderze (P-332); same nazwy, bez wartości."""
    N = sorted({n for f in kat.glob("*.yaml") for n in re.findall(r"!secret (\w+)", f.read_text("utf-8"))})
    (kat / "secrets.przyklad.yaml").write_text("# Skopiować do secrets.yaml i wpisać własne wartości. Pliku secrets.yaml nie przekazywać i nie zapisywać w Git.\n"
                                               + "".join(f'{n}: "WPISAC{" — openssl rand -base64 32" if n.startswith("api_key") else ""}"\n' for n in N), encoding="utf-8")


def nazwa(p):
    return f"{p.name[:4]} {NAZWY[p.name[:4]]}"


def pokojowe(podkat, *wzory):
    """[(pokój, [pdf])]; ten sam arkusz w dwóch pokojach wchodzi raz."""
    out, byly = [], set()
    for p in POKOJE:
        q = sorted({f for w in wzory for f in p.glob(f"{podkat}/{w}.pdf")})
        q = [f for f in q if f.name not in byly]
        byly |= {f.name for f in q}
        if q:
            out.append((nazwa(p), q))
    return out


def dolacz(sekcje, nowe):
    q = {a: list(b) for a, b in sekcje}
    for a, b in nowe:
        q.setdefault(a, []).extend(b)
    return sorted(q.items())


def tomy():
    f = dolacz(pokojowe("01_funkcja", "*"), pokojowe("S1/01_funkcja", "F-1.09_0[12]*"))
    f = [(a, [x for x in b if x.name != "F-1.04_03_SmartHome.pdf"]) for a, b in f]
    is_ = pokojowe("03_instalacje", "IS*")
    ie = dolacz(pokojowe("03_instalacje", "IE-*", "P4-13*"), pokojowe("S1/03_instalacje", "IE-*"))
    g = K / "01_Parter/1.04_Gabinet/01_funkcja/F-1.04_03_SmartHome.pdf"
    t = K / "01_Parter/1.14_Pomieszczenie_techniczne/03_instalacje/IE2-1.14_T1.pdf"
    s = K / "01_Parter/1.04_Gabinet/03_instalacje/IE-1.04_02_Schemat_polaczen.pdf"
    return [
        ("01_Projekt_Wnetrz", "01_Funkcja_i_Rozwiniecia", "Układ funkcjonalny i rozwinięcia ścian", f),
        ("02_Instalacje_Sanitarne", "03_Ogrzewanie_i_Chlodzenie", "Ogrzewanie i chłodzenie podłogowe", pokojowe("03_instalacje", "CO-*")),
        ("02_Instalacje_Sanitarne", "04_Woda_Kanalizacja_Wentylacja", "Woda, kanalizacja i rekuperacja", is_ + [("Poddasze, arkusze wspólne", sorted((K / "02_Poddasze/Detale_PD11").glob("*.pdf")))]),
        ("02_Instalacje_Sanitarne", "05_Klimatyzacja", "Klimatyzacja", [("Klimatyzacja domu", sorted((K / "Klimatyzacja").glob("*.pdf")))]),
        ("03_Instalacje_Elektryczne", "06_Elektryka_i_Oswietlenie", "Instalacja elektryczna i oświetlenie", ie),
        ("04_SmartHome_i_Teletechnika", "07_SmartHome", "Smart Home, schematy sterowania", [("Dom, zależności sterowania i zasilania", [t]), ("1.04 Gabinet, schemat wzorcowy pokoju", [g, s])]),
        ("05_Koordynacja_BIM_CAD", "08_Otwory_i_Wzmocnienia", "Otwory, tuleje i wzmocnienia", [("Otwory", sorted((K / "Otwory").glob("*.pdf"))), ("Wzmocnienia", sorted((K / "Wzmocnienia").glob("*.pdf")))]),
    ]


def pisz(pg, x, y, t, s=11, b=False, c=(.13, .16, .2)):
    pg.insert_text((x, y), t, fontname="arb" if b else "ar", fontfile=CZ["arb" if b else "ar"], fontsize=s, color=c)


def okladka(d, tytul, poz, nr=0):
    """Karta tytułowa i spis, A3 poziomo. poz: [(pokój, opis, strona)]."""
    W, H, n = 1191, 842, 34
    kol = [poz[i:i + n] for i in range(0, len(poz), n)] or [[]]
    str_ = [kol[i:i + 2] for i in range(0, len(kol), 2)]
    for i, dwa in enumerate(str_):
        pg = d.new_page(pno=i, width=W, height=H)
        pisz(pg, 60, 78, tytul + (f" ({i + 1}/{len(str_)})" if len(str_) > 1 else ""), 28, True)
        pisz(pg, 60, 104, f"Dom jednorodzinny Bagnówka, dz. 21/27, Białystok   •   wydanie {WYD}, {DATA}", 12)
        pisz(pg, 60, 124, "Status: " + STAN + ". Pola podpisów wypełniają projektanci.", 12, True, (.72, .2, .1))
        for k, lst in enumerate(dwa):
            x, y, akt = 60 + k * 550, 164, None
            for pok, op, st in lst:
                pisz(pg, x, y, "" if pok == akt else pok[:34], 9.5, True)
                pisz(pg, x + 178, y, op[:58], 9.5)
                pisz(pg, x + 500, y, str(st), 9.5)
                akt = pok
                y += 18.5
    return len(str_)


def stron_okladki(n):
    return -(-(-(-n // 34)) // 2) if n else 1


def sklej(tom):
    kat, plik, tytul, sekcje = tom
    d, poz, toc, spis = pymupdf.open(), [], [], []
    ark = [(p, f) for p, q in sekcje for f in q]
    ok = stron_okladki(len(ark))
    for p, f in ark:
        with pymupdf.open(f) as s:
            st = len(d) + ok + 1
            d.insert_pdf(s)
            poz.append((p, f.stem.replace("_", " "), st))
            toc.append((p, f.stem, st))
            spis.append((plik, p, f.stem, st, len(s), f.relative_to(ROOT).as_posix(), f.with_suffix(".dwg").exists()))
    assert okladka(d, tytul, poz) == ok
    for i, pg in enumerate(d):
        pg.wrap_contents()
        pg.insert_text(pymupdf.Point(24, pg.rect.height - 5) * pg.derotation_matrix, f"{WYD}  •  {DATA}  •  {STAN}  •  {plik}, str. {i + 1} z {len(d)}", fontname="ar", fontfile=CZ["ar"],
                       fontsize=6.5, rotate=pg.rotation, color=(.72, .2, .1))
    t, akt = [], None
    for p, a, st in toc:
        if p != akt:
            t.append([1, p, st])
            akt = p
        t.append([2, a, st])
    d.set_toc(t)
    c = OUT / kat / f"{plik}_{WYD}.pdf"
    c.parent.mkdir(parents=True, exist_ok=True)
    d.subset_fonts()
    d.save(c, garbage=3, deflate=True)
    return spis


def jpg(f):
    im = Image.open(f).convert("RGB")
    im.thumbnail((2000, 1400))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=86)
    return b.getvalue()


def album():
    kad = []
    for p in POKOJE:
        q = sorted(p.glob("02_wnetrze/*.png")) + sorted(p.glob("S1/02_wnetrze/*.png")) + sorted(p.glob("02_wnetrze/G3/*.png"))
        kad += [(nazwa(p), f) for f in q]
    d, ok, poz = pymupdf.open(), stron_okladki(len({a for a, _ in kad})), []
    akt = None
    toc = []
    for p, f in kad:
        pg = d.new_page(width=1191, height=842)
        pisz(pg, 40, 40, p, 15, True)
        pisz(pg, 420, 40, f.stem.replace("_", " "), 10)
        pg.insert_image(pymupdf.Rect(40, 56, 1151, 812), stream=jpg(f))
        if p != akt:
            poz.append((p, f"{sum(a == p for a, _ in kad)} kadrów", len(d) + ok))
            toc.append([1, p, len(d) + ok])
            akt = p
    assert okladka(d, "Album wizualizacji", poz) == ok
    d.set_toc(toc)
    c = OUT / "01_Projekt_Wnetrz" / f"02_Album_Wizualizacji_{WYD}.pdf"
    c.parent.mkdir(parents=True, exist_ok=True)
    d.subset_fonts()
    d.save(c, garbage=3, deflate=True)
    return [("02_Album_Wizualizacji", a, b, s, 1, "02_wnetrze", None) for a, b, s in poz]


def md_pdf(tekst, c, lamacz=()):
    """Markdown → PDF A4 poziomo. lamacz: początki nagłówków od nowej strony."""
    html = MarkdownIt("commonmark").enable("table").render(tekst)
    for n in lamacz:
        html = html.replace(f"<h2>{n}", f'<h2 style="page-break-before:always">{n}')
    css = """body{font-family:sans-serif;font-size:9.5px;color:#222} h1{font-size:21px} h2{font-size:14px;margin-top:14px} h3{font-size:11px;margin-top:10px}
    table{border-collapse:collapse;width:100%} td,th{border:0.6px solid #999;padding:3px 5px;text-align:left} th{font-weight:bold} a{color:#222;text-decoration:none}"""
    c.parent.mkdir(parents=True, exist_ok=True)
    st, wr, r = pymupdf.Story(html, user_css=css), pymupdf.DocumentWriter(str(c)), pymupdf.Rect(0, 0, 842, 595)
    dalej = 1
    while dalej:
        dev = wr.begin_page(r)
        dalej, _ = st.place(r + (45, 40, -45, -40))
        st.draw(dev)
        wr.end_page()
    wr.close()


def raport():
    md_pdf((K / "Weryfikacja_i_podpisy.md").read_text("utf8"), OUT / "06_Zestawienia_i_Kontrola" / f"09_Weryfikacja_i_Miejsca_do_Podpisu_{WYD}.pdf", ("2.", "3.", "4."))


def opis():
    """Opis domu z tabelą pomieszczeń: powierzchnie z budynek.yaml, pętle i moce z Komplet_instalacji.md."""
    pom = yaml.safe_load((BAZA / "budynek.yaml").read_text("utf8"))["pomieszczenia"]
    kom = {m[0]: [q.strip() for q in m[1].split("|")] for m in re.findall(r"^\| ([12]\.\d\d) [^|]+\|(.+)\|$", (K / "Komplet_instalacji.md").read_text("utf8"), re.M)}
    w = ["| Pomieszczenie | Powierzchnia m² | Pętle | Moc / straty W |", "|---|---|---|---|"]
    lz = lambda x: f"{x:.2f}".replace(".", ",")
    for kond, op in (("1", "Parter razem"), ("2", "Poddasze razem")):
        w += [f"| {p} {NAZWY[p]} | {lz(pom[p]['pow_pb'])} | {kom[p][1]} | {re.sub(r' .przyjęte.*', '*', kom[p][3])} |" for p in sorted(pom) if p[0] == kond and p in kom]
        w.append(f"| **{op}** | **{lz(sum(pom[p]['pow_pb'] for p in kom if p[0] == kond))}** | | |")
    return (K / "Opis_domu.md").read_text("utf8").replace("{POKOJE}", "\n".join(w))


ZBIORCZY = f"00_Projekt_Domu_{WYD}.pdf"


def zbiorczy():
    """Jeden plik całego domu: opis, ocena, wizualizacje, wszystkie arkusze, maszynownia, ogród, pytania do konstruktora. Zwraca (stron, błędy)."""
    t = OUT / "_md"
    md_pdf(opis(), t / "opis.pdf", ("2.",))
    md_pdf((K / "Pytania_do_konstruktora.md").read_text("utf8"), t / "pyt.pdf")
    w = pymupdf.open()
    wt = []
    for p in POKOJE:
        q = sorted(p.glob("02_wnetrze/*.png")) + sorted(p.glob("S1/02_wnetrze/*.png"))
        q = [f for f in q if f.name not in {a.name for a, _ in wt}][:2]
        for f in q:
            pg = w.new_page(width=1191, height=842)
            pisz(pg, 40, 40, nazwa(p), 15, True)
            pg.insert_image(pymupdf.Rect(40, 56, 1151, 812), stream=jpg(f))
            wt.append((f, nazwa(p)))
    w.save(t / "wiz.pdf")
    ogr = sorted((CEL / "07_Zagospodarowanie_Terenu_i_Ogrod").glob("19_*.pdf"))
    ark = sorted((CEL / "07_Zagospodarowanie_Terenu_i_Ogrod/Arkusze_CAD_PDF").glob("*.pdf"))
    if len(ogr) != 1:
        raise ValueError(f"w 07 ma być jeden tom ogrodu, jest {len(ogr)}: {[f.name for f in ogr]}")
    rew = ogr[0].stem.rsplit("rev", 1)[1]
    cz = [("Opis domu", [t / "opis.pdf"]), ("Weryfikacja i miejsca do podpisu", [OUT / "06_Zestawienia_i_Kontrola" / f"09_Weryfikacja_i_Miejsca_do_Podpisu_{WYD}.pdf"]), ("Wizualizacje pomieszczeń", [t / "wiz.pdf"])]
    cz += [(a[2], [OUT / a[0] / f"{a[1]}_{WYD}.pdf"]) for a in tomy()]
    cz += [("Maszynownia 1.14", [OUT / "02_Instalacje_Sanitarne/Maszynownia_1.14_T1.pdf"]), (f"Ogród, opis E6 rev. {rew}", ogr), ("Ogród, arkusze", ark), ("Ocena otworów, lista dla konstruktora", [t / "pyt.pdf"])]
    d, poz, toc, ile = pymupdf.open(), [], [], 0
    for n, (tyt, pliki) in enumerate(cz, 1):
        if not pliki:
            raise ValueError("brak pliku: " + tyt)
        poz.append((f"Część {n}", tyt, len(d) + 2))
        toc.append([1, f"{n}. {tyt}", len(d) + 2])
        for f in pliki:
            with pymupdf.open(f) as s:
                st = len(d) + 2
                do = 11 if f.name.startswith("Maszynownia") else len(s) - 1          # dalej są te same arkusze co w tomach branżowych
                d.insert_pdf(s, to_page=do)
                ile += do + 1
                pod = [[min(a + 1, 3), b, st + z - 1] for a, b, z in s.get_toc() if 0 < z <= do + 1]
                toc += pod if pod else [[2, f.stem.replace("_", " "), st]] if len(pliki) > 1 else []
        if tyt.startswith("Wiz"):
            akt = None
            for k, (_, p) in enumerate(wt):
                if p != akt:
                    toc.append([2, p, poz[-1][2] + k])
                    akt = p
    assert okladka(d, "Projekt domu — dokument zbiorczy", poz) == 1
    for i, pg in enumerate(d):
        if i:
            pg.wrap_contents()
            pg.insert_text(pymupdf.Point(pg.rect.width - 118, 11) * pg.derotation_matrix, f"Projekt domu {WYD}  •  {i + 1} / {len(d)}", fontname="ar", fontfile=CZ["ar"], fontsize=6.5, rotate=pg.rotation, color=(.72, .2, .1))
        else:
            for k, (_, _, st) in enumerate(poz):
                pg.insert_link({"kind": pymupdf.LINK_GOTO, "from": pymupdf.Rect(60, 152 + k * 18.5, 590, 169 + k * 18.5), "page": st - 1, "to": pymupdf.Point(0, 0)})
    d.set_toc(toc)
    d.rewrite_images(dpi_threshold=170, dpi_target=150, quality=82)
    d.subset_fonts()
    d.save(OUT / ZBIORCZY, garbage=3, deflate=True, use_objstms=1)
    shutil.rmtree(t)
    bl = [] if len(d) == ile + 1 else ["dokument zbiorczy: liczba stron"]
    bl += [f"dokument zbiorczy: pusta strona {i + 1}" for i, pg in enumerate(d) if not pg.get_contents()]
    tekst = lambda f: " ".join(pymupdf.open(f)[0].get_text().split())
    bl += [f"{f.name}: inna rewizja niż {rew}" for f in ark if f"rev. {rew}" not in tekst(f)]
    return len(d), bl


def arkusz(w, tytul, nag, wiersze, uwaga=""):
    s = w.create_sheet(tytul[:31])
    s.append([uwaga or tytul])
    s["A1"].font = Font(bold=True, size=12)
    s.append(nag)
    for c in s[2]:
        c.font, c.fill = Font(bold=True), PatternFill("solid", fgColor="E6EBEF")
    for q in wiersze:
        s.append([("—" if v is None else v if isinstance(v, (int, float, str)) else str(v)) for v in q])
    for i in range(1, len(nag) + 1):
        dl = max([len(str(s.cell(r, i).value or "")) for r in range(2, min(s.max_row, 400) + 1)] or [8])
        s.column_dimensions[get_column_letter(i)].width = min(max(9, dl + 2), 60)
    for r in s.iter_rows(min_row=3):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if isinstance(c.value, str) and c.value.startswith("="):
                c.data_type = "s"
    s.freeze_panes = "A3"
    s.auto_filter.ref = f"A2:{get_column_letter(len(nag))}{s.max_row}"
    return s


def zestawienia(spis):
    Y = lambda p: yaml.safe_load((ROOT / p).read_text("utf8"))
    w = Workbook()
    w.remove(w.active)
    arkusz(w, "Spis arkuszy", ["Tom", "Pokój", "Arkusz", "Strona", "Stron", "Plik źródłowy", "DWG"], [[*q[:6], {True: "tak", False: "brak", None: "—"}[q[6]]] for q in spis])
    pd = load_workbook(K / "02_Poddasze/Zestawienia_PD10.xlsx", read_only=True, data_only=True)
    wier = lambda n: list(pd[n].iter_rows(values_only=True))[1:]
    pt = json.loads((BAZA / "instalacje/punkty_parter_baza.json").read_text("utf8"))["punkty"]
    q = [[v[0], k, v[1], v[2], v[3], v[4], v[6], v[5], v[7], v[8]] for k, v in pt.items()]
    q += [[r[0], r[1], "", r[2], r[3], r[4], r[5], r[6], f"{r[7]} {r[8]}", r[11]] for r in wier("Punkty") if r[0]]
    arkusz(w, "Punkty instalacyjne", ["Pokój", "ID", "Grupa", "X mm", "Y mm", "H mm", "Obwód", "Sterowanie", "Kabel", "Opis"], sorted(q, key=lambda r: (str(r[0]), str(r[1]))), "Punkty elektryki, Smart Home i teletechniki. Osie w mm od osi 1/A")
    sys.path.insert(0, str(Path(__file__).parent))
    from cad_instalacje_dom import rev2
    _, ob = rev2()
    rp = {r[0]: r for r in wier("Obwody RP1") if r[0]}
    q = [[k, v["Szyna"], v["Faza"], v["Odbiór"].replace(" [rev2]", ""), v["Zabezp."], v["RCD / grupa"], v["Kabel"], v["P [kW]"]] for k, v in ob.items() if k not in rp]
    q += [[r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[8]] for r in rp.values()]
    arkusz(w, "Obwody", ["Obwód", "Szyna", "Faza", "Odbiór", "Zabezpieczenie", "RCD / grupa", "Kabel", "P kW"], q, "Obwody rev2 ze zmianami P-227…P-323. Dobór potwierdza projektant elektryk")
    T = {}
    for m in Y("01_Baza_Domu/instalacje/elektryka_sh.yaml")["smarthome_pt02"]:
        T[m["modul"]] = m
    arkusz(w, "Moduły Smart Home", ["Szafa", "Moduł", "Typ", "Zajętość", "Rezerwa %", "Zakres"], [[m["szafa"], k, m["typ"], m["zajetosc"], m["rez_pct"], m["zakres"]] for k, m in T.items()], "Moduły parteru i ogrodu. Poddasze: arkusz Rezerwa PD10")
    rez = wier("Rezerwa")
    arkusz(w, "Moduły poddasza", [str(c or "") for c in next(pd["Rezerwa"].iter_rows(values_only=True))], [r for r in rez if any(r)])
    csvp = ROOT / "Srodowisko/_build/parter/18_Modele_i_Pliki_Zrodlowe_PT02/Zestawienia/Produkty_i_Kosztorys_PT02.csv"
    pr = [r for r in list(csv.reader(csvp.read_text("utf-8-sig").splitlines(), delimiter=";"))[1:] if r[6] != "0"]
    li = lambda x: float(x) if str(x).replace(".", "").isdigit() else None
    q = [[r[0], r[1], r[2], r[3], r[4], float(r[6]), li(r[8]), None, r[10], r[11]] for r in pr]
    s = arkusz(w, "Produkty i koszty", ["ID", "Kategoria", "Producent", "Model", "Wymiary", "Ilość", "Cena PLN", "Wartość PLN", "Status", "Źródło"], q, "Produkty parteru i techniki. Ceny orientacyjne, tylko tam, gdzie były w katalogu")
    for i in range(3, s.max_row + 1):
        s.cell(i, 8).value, s.cell(i, 7).value = (f"=F{i}*G{i}", s.cell(i, 7).value) if isinstance(s.cell(i, 7).value, (int, float)) else ("—", "brak ceny")
        s.cell(i, 8).data_type = "f" if isinstance(s.cell(i, 7).value, (int, float)) else "s"
    n1 = s.max_row
    q = [[r[0], r[1], r[2], r[9], f"{r[5]}×{r[6]}×{r[7]}", li(r[10]), r[11]] for r in wier("Wyposażenie") if r[0]]
    s2 = arkusz(w, "Wyposażenie poddasza", ["Pokój", "ID", "Typ", "Nazwa", "Wymiary", "Szacunek PLN", "Źródło"], q)
    kosz = [["Parter i technika, pozycje z ceną", f"=SUM('Produkty i koszty'!H3:H{n1})"], ["Poddasze, wyposażenie", f"=SUM('Wyposażenie poddasza'!F3:F{s2.max_row})"], ["Razem", "=B3+B4"],
            ["Pozycje bez ceny (parter i technika)", f"=COUNTIF('Produkty i koszty'!G3:G{n1},\"brak ceny\")"], ["Poza sumą", "roboty, rury, kable, posadzki, stolarka bez wyceny, ogród"]]
    s3 = arkusz(w, "Koszty razem", ["Zakres", "PLN"], kosz, "Suma niepełna. To nie jest budżet budowy")
    for i in range(3, 7):
        s3.cell(i, 2).data_type = "f"
        s3.cell(i, 2).number_format = "#,##0"
    z = Y("Srodowisko/dane/rejestr_zgod.yaml")["zgody"]
    arkusz(w, "Zgody projektantów", ["Nr", "Sprawa", "Kto", "Rekomendacja", "Termin", "Decyzja", "Podpis"], [[a["id"], a["sprawa"], a["kto"], a["rekomendacja"], a["termin"], "", ""] for a in z])
    rz = Y("Srodowisko/dane/projekt.yaml")["rejestr_zmian"]
    arkusz(w, "Rejestr zmian", ["Nr", "Gdzie", "Było", "Jest", "Dlaczego", "Status"], [[a.get(k, "") for k in ("id", "gdzie", "bylo", "jest", "dlaczego", "status")] for a in rz])
    w.move_sheet("Koszty razem", -(len(w.sheetnames) - 1) + 1)
    c = OUT / "06_Zestawienia_i_Kontrola" / f"10_Zestawienia_Domu_{WYD}.xlsx"
    w.save(c)
    return {n: w[n].max_row - 2 for n in w.sheetnames}


def dodatki(spis):
    def kop(f, *c):
        d = OUT.joinpath(*c)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, d)
    for tom, _, a, _, _, src, dwg in spis:
        if dwg:
            kop((ROOT / src).with_suffix(".dwg"), "05_Koordynacja_BIM_CAD/Arkusze_DWG", tom, a + ".dwg")
    kop(ROOT / "Srodowisko/_build/parter/18_Modele_i_Pliki_Zrodlowe_PT02/IFC/Bagnowka_PT02.ifc", "05_Koordynacja_BIM_CAD/IFC", "Parter.ifc")
    kop(K / "02_Poddasze/Modele/Bagnowka_PD10.ifc", "05_Koordynacja_BIM_CAD/IFC", "Poddasze.ifc")
    for f in (K / "01_Parter/1.14_Pomieszczenie_techniczne/Zestawienia_T1.xlsx", K / "02_Poddasze/Zestawienia_PD10.xlsx", K / "02_Poddasze/Obliczenia_PD11.xlsx"):
        kop(f, "06_Zestawienia_i_Kontrola", "Zrodlowe", f.name)
    kop(K / "01_Parter/1.14_Pomieszczenie_techniczne/Maszynownia_1.14_T1.pdf", "02_Instalacje_Sanitarne", "Maszynownia_1.14_T1.pdf")
    for f in (q for r in ("yaml", "js") for q in K.glob(f"0[13]_*/**/SmartHome_ESPHome/*.{r}")):
        if f.name != "secrets.yaml":
            kop(f, "04_SmartHome_i_Teletechnika/ESPHome", f.name)
    sekrety_przyklad(OUT / "04_SmartHome_i_Teletechnika/ESPHome")
    kop(K / "01_Parter/1.10_Jadalnia_schody/03_instalacje/Sterowanie_strefy_dziennej.md", "04_SmartHome_i_Teletechnika", "Sterowanie_strefy_dziennej.md")      # P-332: klawisze i lista prefabrykacji R-AUT


def kontrola(spis):
    """Komplet: każdy pokój ma F, CO, IS i IE; każdy arkusz ma DWG nie starszy o więcej niż dobę od PDF; tomy otwierają się, strony się zgadzają."""
    blad = []
    for p in POKOJE:
        kod = p.name[:4]
        w = [q for q in spis if q[1] == nazwa(p) or kod in q[2]]
        for tom, op in (("01_", "funkcja"), ("03_", "ogrzewanie"), ("04_", "sanitarne"), ("06_", "elektryka"), ("02_", "wizualizacja")):
            if not any(q[0].startswith(tom) for q in w) and not (tom == "02_" and kod == "1.14"):
                blad.append(f"{kod}: brak arkusza, {op}")
    for q in spis:
        if q[6] is False:
            blad.append(f"{q[5]}: brak DWG")
        elif q[6]:
            f = ROOT / q[5]
            if abs(f.stat().st_mtime - f.with_suffix(".dwg").stat().st_mtime) > 86400:
                blad.append(f"{q[5]}: PDF i DWG z różnych dni")
    zrodla = {f.name for f in K.rglob("*.pdf") if "03_Zewnetrze" not in f.parts and f.name[:2] in ("F-", "CO", "IS", "IE", "P4", "OT", "WZ")}
    brak = zrodla - {Path(q[5]).name for q in spis}
    if brak - {"F-1.09_03_S1_Warianty_i_sofy.pdf"}:
        blad.append("arkusze poza tomami: " + ", ".join(sorted(brak)))
    for f in OUT.rglob(f"*_{WYD}.pdf"):
        with pymupdf.open(f) as d:
            if not len(d) or any(not pg.get_contents() for pg in d):
                blad.append(f"{f.name}: pusta strona")
    return blad


README = f"""# Projekt techniczny domu, wydanie {WYD}

{DATA}. Status: **{STAN}**. Komplet dla projektantów i wykonawców do uzgodnień: parter, poddasze i ogród.

| Katalog | Zawartość |
|---|---|
| [01_Projekt_Wnetrz](01_Projekt_Wnetrz/) | funkcja i rozwinięcia, album wizualizacji |
| [02_Instalacje_Sanitarne](02_Instalacje_Sanitarne/) | ogrzewanie, woda, kanalizacja, rekuperacja, klimatyzacja, maszynownia |
| [03_Instalacje_Elektryczne](03_Instalacje_Elektryczne/) | elektryka i oświetlenie |
| [04_SmartHome_i_Teletechnika](04_SmartHome_i_Teletechnika/) | schematy sterowania, konfiguracje ESPHome |
| [05_Koordynacja_BIM_CAD](05_Koordynacja_BIM_CAD/) | otwory i wzmocnienia, wszystkie arkusze DWG, modele IFC |
| [06_Zestawienia_i_Kontrola](06_Zestawienia_i_Kontrola/) | **miejsca do podpisu**, zestawienia, koszty, rejestr zmian |
| [07_Zagospodarowanie_Terenu_i_Ogrod](07_Zagospodarowanie_Terenu_i_Ogrod/) | ogród E6 rev. P |

**Cały dom w jednym pliku: [{ZBIORCZY}]({ZBIORCZY})**, z klikalnym spisem i zakładkami. Zestawienia kosztów, punktów i obwodów są w XLSX.

Zacznij od [weryfikacji i miejsc do podpisu](06_Zestawienia_i_Kontrola/09_Weryfikacja_i_Miejsca_do_Podpisu_{WYD}.pdf). Tomy składa `Srodowisko/narzedzia/pt2/scal_projekt.py` z arkuszy w `02_Kondygnacje`. Nie edytować ręcznie.
"""


def publikuj():
    for kat in sorted(d for d in OUT.iterdir() if d.is_dir()):
        c = CEL / kat.name
        if c.exists():
            shutil.rmtree(c)
        shutil.copytree(kat, c)
    shutil.copy2(OUT / ZBIORCZY, CEL / ZBIORCZY)
    (CEL / "README.md").write_text(README, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if OUT.exists():
        shutil.rmtree(OUT)
    with ProcessPoolExecutor(4) as ex:
        al = ex.submit(album)
        cz = list(ex.map(sklej, tomy()))
        spis = [q for c in cz for q in c] + al.result()
    raport()
    print(zestawienia(spis))
    dodatki(spis)
    bl = kontrola(spis)
    n, b2 = zbiorczy()
    bl += b2
    print("dokument zbiorczy:", n, "stron", (OUT / ZBIORCZY).stat().st_size // 2**20, "MB")
    print("arkuszy", sum(q[6] is not None for q in spis), "stron", sum(q[4] for q in spis if q[6] is not None), "kontrola:", bl or "OK")
    if bl:
        sys.exit(1)
    if "--publikuj" in sys.argv:
        publikuj()
        print("Opublikowano", CEL)
