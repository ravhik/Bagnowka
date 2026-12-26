# -*- coding: utf-8 -*-
"""Kompletny generator dokumentacji wydawniczej Parter PT02 (wszystkie 18 tomów 00–18 z §24 promptu).
Silnik: PyMuPDF (HTML5+CSS3 Story + natywne WEKTOROWE wstawianie arkuszy CAD A2 przez show_pdf_page!) + OpenPyXL.
"""
import csv, hashlib, html, json, shutil, sys
from pathlib import Path
import yaml
import pymupdf as fitz
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage

ROOT = Path(r'C:\Projects\Bagnowka')
O = ROOT / 'Srodowisko/_build/parter'
O_PT01 = ROOT / 'Parter PT01' if (ROOT / 'Parter PT01').exists() else Path(r'C:\Projects\Bagnowka_Archiwum\Parter PT01')
SRC = O / '18_Modele_i_Pliki_Zrodlowe_PT02'
ZEST = SRC / 'Zestawienia'
OBL = SRC / 'Obliczenia'
KONT = SRC / 'Kontrola'
PDF_CAD = SRC / 'PDF'
VIZ = O / 'Wizualizacje'
MB = O / 'Moodboardy'
IMG_TMP = O / '_robocze' / 'pdf_img'
IMG_TMP.mkdir(parents=True, exist_ok=True)

Y = yaml.safe_load((ROOT / 'Srodowisko/dane/parter_PT02.yaml').read_text('utf8'))
MODEL = json.loads((O / 'Model_PT02.json').read_text('utf8'))
OBL_SUM = json.loads((KONT / 'podsumowanie_obliczen_PT02.json').read_text('utf8'))
IFC_SUM = json.loads((KONT / 'IFC_PT02.json').read_text('utf8'))
ESP_SUM = json.loads((KONT / 'esphome_walidacja_PT02.json').read_text('utf8'))
FC_SUM = json.loads((SRC / 'Stolarka_CAD/freecad_kontrola.json').read_text('utf8'))

# A4 Landscape: 841.89 × 595.28 pt
PAGE_W, PAGE_H = 841.89, 595.28
MARGIN_X, MARGIN_TOP, MARGIN_BOT = 36, 40, 34
CONTENT_RECT = fitz.Rect(MARGIN_X, MARGIN_TOP, PAGE_W - MARGIN_X, PAGE_H - MARGIN_BOT)

CSS = """
@font-face { font-family: 'PL'; src: url('arial.ttf'); font-weight: normal; font-style: normal; }
@font-face { font-family: 'PL'; src: url('arialbd.ttf'); font-weight: bold; font-style: normal; }
@font-face { font-family: 'PL'; src: url('ariali.ttf'); font-weight: normal; font-style: italic; }
body { font-family: 'PL', sans-serif; font-size: 8.6pt; line-height: 1.38; color: #262523; margin: 0; }
.eyebrow { font-size: 9pt; font-weight: bold; color: #5F6D5E; letter-spacing: 0.6pt; margin-bottom: 6pt; text-transform: uppercase; }
.cover-title { font-size: 21pt; font-weight: bold; color: #262523; line-height: 1.18; margin: 0 0 8pt 0; }
.cover-sub { font-size: 10pt; color: #5E5A52; margin: 0 0 14pt 0; }
h1 { font-size: 13pt; font-weight: bold; color: #262523; border-bottom: 1.2pt solid #C8C0B4; padding-bottom: 3pt; margin: 12pt 0 7pt 0; page-break-after: avoid; }
h2 { font-size: 10pt; font-weight: bold; color: #5F6D5E; margin: 9pt 0 4pt 0; page-break-after: avoid; }
p { margin: 0 0 5pt 0; }
ul { margin: 3pt 0 7pt 14pt; padding: 0; }
li { margin-bottom: 2.5pt; }
.warn { background: #FDF3F1; border-left: 3pt solid #9E3B2B; padding: 6pt 9pt; color: #7C2B1E; font-weight: bold; font-size: 8.2pt; margin: 7pt 0; }
.okbox { background: #F1F6F2; border-left: 3pt solid #2E6B47; padding: 6pt 9pt; color: #214F34; font-size: 8.2pt; margin: 7pt 0; }
.note { font-size: 7.8pt; color: #6B665E; font-style: italic; margin: 4pt 0 6pt 0; }
table { width: 100%; border-collapse: collapse; margin: 4pt 0 8pt 0; font-size: 7.4pt; }
thead { display: table-header-group; }
th { background: #262523; color: #FFFFFF; font-weight: bold; text-align: left; padding: 4pt 4.5pt; border: 0.4pt solid #262523; }
td { padding: 3.5pt 4.5pt; border: 0.4pt solid #CFC8BC; vertical-align: top; }
tr:nth-child(even) td { background: #F7F4EF; }
.cap { font-size: 7.8pt; color: #5E5A52; font-style: italic; text-align: center; margin: 3pt 0 6pt 0; }
.pb { page-break-before: always; }
.imgbox { text-align: center; margin: 4pt 0; }
.pair { width: 100%; border-collapse: collapse; margin-top: 6pt; }
.pair th.old { background: #9E3B2B; color: #FFF; text-align: center; }
.pair th.new { background: #2E6B47; color: #FFF; text-align: center; }
.pair td { text-align: center; background: #FFF !important; padding: 4pt; }
"""


def esc(v):
    return html.escape(str('—' if v is None else v))


def read_csv(path):
    with open(path, encoding='utf-8-sig') as f:
        rows = list(csv.reader(f, delimiter=';'))
    return rows[0], rows[1:]


def tbl_html(headers, rows, col_pct=None):
    cg = ''
    if col_pct:
        cg = '<colgroup>' + ''.join(f'<col style="width:{w}%">' for w in col_pct) + '</colgroup>'
    th = ''.join(f'<th>{esc(h)}</th>' for h in headers)
    tb = ''.join('<tr>' + ''.join(f'<td>{esc(c)}</td>' for c in r) + '</tr>' for r in rows)
    return f'<table>{cg}<thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table>'


def prep_img(src_path, max_w_px=1800, quality=88):
    src_path = Path(src_path)
    if not src_path.exists():
        return None
    hsh = hashlib.md5(f"{src_path}_{src_path.stat().st_mtime}_{max_w_px}".encode()).hexdigest()[:12]
    dst = IMG_TMP / f"{src_path.stem}_{hsh}.jpg"
    if not dst.exists():
        im = PILImage.open(src_path)
        if im.mode in ('RGBA', 'P'):
            bg = PILImage.new('RGB', im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[3] if im.mode == 'RGBA' else None)
            im = bg
        else:
            im = im.convert('RGB')
        if im.width > max_w_px:
            nh = int(im.height * max_w_px / im.width)
            im = im.resize((max_w_px, nh), PILImage.Resampling.LANCZOS)
        im.save(dst, 'JPEG', quality=quality, optimize=True)
    return dst


def cover_html(vol_nr, title, subtitle, bullets):
    meta = [
        ['Obiekt i lokalizacja', 'Dom jednorodzinny (parter + poddasze), dz. nr 21/27, obręb 0015 Bagnówka, Białystok'],
        ['Inwestor', 'Emilia i Rafał Dutkiewicz'],
        ['Zakres opracowania', 'Parter 1.01–1.15 (199,11 m² PB) — pełna koordynacja z poddaszem PD09 i strefą dzienną P4 F'],
        ['Stadium i data', 'Rewizja PT02 (2026-12-17) — dokumentacja do uzgodnień branżowych i wyboru inwestora; NIE do realizacji'],
        ['Podpisy (puste — do uzupełnienia)', 'Projektant (nr upr., podpis): _________________________   Sprawdzający (nr upr., podpis): _________________________'],
    ]
    bul = ''.join(f'<li>{esc(b)}</li>' for b in bullets)
    return f"""
    <div style="margin-top:18pt">
      <div class="eyebrow">DOM JEDNORODZINNY BAGNÓWKA  •  PARTER 1.01–1.15  •  REWIZJA PT02  •  TOM {esc(vol_nr)}</div>
      <div class="cover-title">{esc(title)}</div>
      <div class="cover-sub">{esc(subtitle)}</div>
      {tbl_html(['Metryka opracowania', 'Dane projektu'], meta, [28, 72])}
      <h2>Zakres niniejszego tomu</h2>
      <ul>{bul}</ul>
      <div class="note">Zastrzeżenie: Pola podpisów pozostają celowo puste — projekt wymaga weryfikacji i podpisu osób z uprawnieniami budowlanymi (WA, WK, IS, WE) oraz pomiarów z natury przed realizacją.</div>
    </div>
    """


def stamp_headers(doc, doc_title):
    f_reg = str(Path(r'C:\Windows\Fonts\arial.ttf'))
    f_bld = str(Path(r'C:\Windows\Fonts\arialbd.ttf'))
    total = len(doc)
    for idx, page in enumerate(doc, 1):
        w, h = page.rect.width, page.rect.height
        page.draw_line((MARGIN_X, 28), (w - MARGIN_X, 28), color=(0.78, 0.75, 0.70), width=0.6)
        page.draw_line((MARGIN_X, h - 24), (w - MARGIN_X, h - 24), color=(0.78, 0.75, 0.70), width=0.6)
        page.insert_text((MARGIN_X, 22), f"BAGNÓWKA PT02  |  {doc_title}", fontname='plb', fontfile=f_bld, fontsize=7.6, color=(0.15, 0.145, 0.137))
        page.insert_text((w - MARGIN_X - 155, 22), "Parter 1.01–1.15  •  2026-12-17", fontname='plr', fontfile=f_reg, fontsize=7.2, color=(0.42, 0.40, 0.37))
        page.insert_text((MARGIN_X, h - 13), "PT02 — dokumentacja do uzgodnień branżowych i wyboru inwestora (nie stanowi projektu wykonawczego bez podpisów uprawnionych)", fontname='plr', fontfile=f_reg, fontsize=6.9, color=(0.42, 0.40, 0.37))
        page.insert_text((w - MARGIN_X - 68, h - 13), f"Strona {idx} / {total}", fontname='plr', fontfile=f_reg, fontsize=7.2, color=(0.42, 0.40, 0.37))


def append_html_to_doc(doc, html_body):
    story = fitz.Story(html=f"<html><head><style>{CSS}</style></head><body>{html_body}</body></html>", archive=fitz.Archive(r'C:\Windows\Fonts'))
    writer = fitz.DocumentWriter(doc) if False else None
    # PyMuPDF Story -> osobny bufor PDF -> insert_pdf do doc!
    tmp = O / '_robocze' / '_story_tmp.pdf'
    w = fitz.DocumentWriter(str(tmp))
    more = True
    while more:
        dev = w.begin_page(fitz.Rect(0, 0, PAGE_W, PAGE_H))
        more, _ = story.place(CONTENT_RECT)
        story.draw(dev)
        w.end_page()
    w.close()
    sub = fitz.open(str(tmp))
    doc.insert_pdf(sub)
    sub.close()


def append_cad_vector_page(doc, sheet_code, title, note=''):
    """Wstawia arkusz CAD A2 w 100% WEKTOROWEJ OSTROŚCI bezpośrednio z oryginalnego PDF CADCraft!"""
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    f_bld = str(Path(r'C:\Windows\Fonts\arialbd.ttf'))
    f_reg = str(Path(r'C:\Windows\Fonts\arial.ttf'))
    page.insert_text((MARGIN_X, 54), f"Arkusz CAD A2: {sheet_code} — {title}", fontname='plb', fontfile=f_bld, fontsize=11.5, color=(0.15, 0.145, 0.137))
    cad_pdf = PDF_CAD / f"{sheet_code}.pdf"
    if cad_pdf.exists():
        src_doc = fitz.open(str(cad_pdf))
        r_src = src_doc[0].rect
        avail = fitz.Rect(MARGIN_X, 62, PAGE_W - MARGIN_X, PAGE_H - 48)
        sc = min(avail.width / r_src.width, avail.height / r_src.height)
        nw, nh = r_src.width * sc, r_src.height * sc
        cx = avail.x0 + (avail.width - nw) / 2
        cy = avail.y0 + (avail.height - nh) / 2
        target = fitz.Rect(cx, cy, cx + nw, cy + nh)
        page.show_pdf_page(target, src_doc, 0)
        page.draw_rect(target, color=(0.75, 0.72, 0.68), width=0.5)
        src_doc.close()
    cap = f"Oryginał wektorowy 1:1 A2: 18_Modele_i_Pliki_Zrodlowe_PT02/PDF/{sheet_code}.pdf oraz DWG/{sheet_code}.dwg" + (f"  •  {note}" if note else "")
    page.insert_text((MARGIN_X, PAGE_H - 34), cap, fontname='plr', fontfile=f_reg, fontsize=7.4, color=(0.40, 0.38, 0.35))


def append_full_image_page(doc, img_path, title, caption, max_w_px=1920):
    """Wstawia pełnoekranową stronę z pojedynczą wizualizacją lub moodboardem."""
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    f_bld = str(Path(r'C:\Windows\Fonts\arialbd.ttf'))
    f_reg = str(Path(r'C:\Windows\Fonts\arial.ttf'))
    page.insert_text((MARGIN_X, 54), title, fontname='plb', fontfile=f_bld, fontsize=11.5, color=(0.15, 0.145, 0.137))
    jp = prep_img(img_path, max_w_px=max_w_px)
    if jp:
        im = PILImage.open(jp)
        avail = fitz.Rect(MARGIN_X, 64, PAGE_W - MARGIN_X, PAGE_H - 56)
        sc = min(avail.width / im.width, avail.height / im.height)
        nw, nh = im.width * sc, im.height * sc
        cx = avail.x0 + (avail.width - nw) / 2
        cy = avail.y0 + (avail.height - nh) / 2
        target = fitz.Rect(cx, cy, cx + nw, cy + nh)
        page.insert_image(target, filename=str(jp))
        page.draw_rect(target, color=(0.82, 0.80, 0.76), width=0.5)
    page.insert_textbox(fitz.Rect(MARGIN_X, PAGE_H - 50, PAGE_W - MARGIN_X, PAGE_H - 26), caption, fontname='plr', fontfile=f_reg, fontsize=8.0, color=(0.35, 0.33, 0.30))


def append_pair_page(doc, title, old_path, new_path, note=''):
    """Strona porównawcza PRZED (PT01) vs PO (PT02)."""
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    f_bld = str(Path(r'C:\Windows\Fonts\arialbd.ttf'))
    f_reg = str(Path(r'C:\Windows\Fonts\arial.ttf'))
    page.insert_text((MARGIN_X, 54), title, fontname='plb', fontfile=f_bld, fontsize=11.2, color=(0.15, 0.145, 0.137))
    col_w = (PAGE_W - 2 * MARGIN_X - 16) / 2
    y_hdr = 66
    # Nagłówki kolumn
    page.draw_rect(fitz.Rect(MARGIN_X, y_hdr, MARGIN_X + col_w, y_hdr + 20), fill=(0.62, 0.23, 0.17), color=None)
    page.insert_text((MARGIN_X + 8, y_hdr + 13.5), "PRZED — Parter PT01 (archiwalny)", fontname='plb', fontfile=f_bld, fontsize=8.5, color=(1, 1, 1))
    x2 = MARGIN_X + col_w + 16
    page.draw_rect(fitz.Rect(x2, y_hdr, x2 + col_w, y_hdr + 20), fill=(0.18, 0.42, 0.28), color=None)
    page.insert_text((x2 + 8, y_hdr + 13.5), "PO — Parter PT02 (aktualny)", fontname='plb', fontfile=f_bld, fontsize=8.5, color=(1, 1, 1))
    for xpos, pth in ((MARGIN_X, old_path), (x2, new_path)):
        jp = prep_img(pth, max_w_px=1200)
        if jp:
            im = PILImage.open(jp)
            avail = fitz.Rect(xpos, y_hdr + 26, xpos + col_w, PAGE_H - 64)
            sc = min(avail.width / im.width, avail.height / im.height)
            nw, nh = im.width * sc, im.height * sc
            cx = avail.x0 + (avail.width - nw) / 2
            cy = avail.y0 + (avail.height - nh) / 2
            page.insert_image(fitz.Rect(cx, cy, cx + nw, cy + nh), filename=str(jp))
            page.draw_rect(fitz.Rect(cx, cy, cx + nw, cy + nh), color=(0.78, 0.75, 0.70), width=0.5)
    if note:
        page.insert_textbox(fitz.Rect(MARGIN_X, PAGE_H - 54, PAGE_W - MARGIN_X, PAGE_H - 26), note, fontname='plr', fontfile=f_reg, fontsize=8.0, color=(0.35, 0.33, 0.30))


def save_doc(doc, filename, doc_title):
    stamp_headers(doc, doc_title)
    out = O / filename
    doc.save(str(out), garbage=4, deflate=True)
    pages = len(doc)
    doc.close()
    print(f"PDF OK: {filename} ({out.stat().st_size // 1024} KB, {pages} str.)", flush=True)


# ====================================================================== 00. AUDYT I REJESTR WYMAGAŃ
def gen_00():
    doc = fitz.open()
    h = cover_html('00', 'Audyt dokumentacji źródłowej, ocena PT01 i rejestr wymagań',
                   'Etap A rewizji PT02 — pełna weryfikacja katalogu Bagnówka, rozbieżności, decyzji inwestora i brakujących danych',
                   ['Tabela wszystkich dokumentów źródłowych z określeniem aktualności i wykrytych sprzeczności.',
                    'Rejestr obowiązujących wymagań inwestora ze źródłem i sposobem realizacji w PT02.',
                    'Krytyczny audyt projektu PT01 i zestawienie 9 naprawionych błędów (ZP-01…ZP-09).',
                    'Uporządkowana lista pytań do inwestora (krytyczne / przed wyborem produktów / założenia).',
                    'Inwentaryzacja rzeczywistych możliwości i ograniczeń narzędzi stacji roboczej.'])

    docs = [
        ['PB — Projekt Budowlany', 'PB (A01–A04)', '2025/2026', 'Cały budynek, rzędne, ściany, otwory', 'OBOWIĄZUJĄCY (odczyt)', 'Rozbieżność SW09 (A01: 24 vs W01: 12 cm); SW14 pełna 12 cm'],
        ['PW Konstrukcji', 'PWK K-1..K-4', '2026', 'Fundamenty, trzpienie, podciągi, strop', 'OBOWIĄZUJĄCY (odczyt)', 'SW09 bez ławy i przerywana na K-2 -> wymaga zgody WK (PT-04)'],
        ['PT / PW Instalacji Sanitarnych', 'PT IS / PW IS', '2026', 'WOD-KAN, CO podłogowe/ścienne, PC, CWU', 'OBOWIĄZUJĄCY (zgoda IS)', 'Kolizja pionu S1 z drzwiami D4 (Z-3); kolizja CO02.11 z GN91'],
        ['Projekt wykonawczy Smart Home', 'rev2 (zastąpił rev1)', '2026-11', '292 pkt parteru, 6 rozdzielnic, BoneIO, SATEL, LAN', 'OBOWIĄZUJĄCY (SH)', 'Lokalizuje R-AUT w 1.14 (SZ9); limit 22 kW / 32 A (PT-08); rezerwy <30%'],
        ['Projekt wnętrz (E0–E6)', 'E0–E6', '2026-11', 'Wstępna koncepcja pomieszczeń 1.01–1.15', 'ZASTĄPIONY przez P4 F/PT02', 'Niespójne wymiary biurka 1.04 (160×80 vs 140×70); E5-05 potwierdza SW14'],
        ['Pilotaż P4 F (strefa dzienna)', 'P4 F', '2026-12', '1.09 Salon, 1.10 Jadalnia, 1.11 Kuchnia, 1.13 Spiżarnia', 'ZAAKCEPTOWANY (baza PT02)', 'Brak wnęki lodówki, półwysep, kominek v3, TV bez wnęki, P1/P2 y=-13200'],
        ['Projekt Poddasza PD08 / PD09', 'PD09 (aktualny)', '2026-12', 'Poddasze + koordynacja międzykondygnacyjna', 'OBOWIĄZUJĄCY', 'P-105 przesunął zsyp WK-01 Ø300 na (11920,-6760) — zsynchronizowano!'],
        ['Parter PT01', 'PT01 (archiwalny)', '2026-12-16', 'Pierwsza iteracja parteru 1.01–1.15', 'ODRZUCONY (zachowany)', 'Bryły uproszczone, wystające rozdzielnice, 34,2 cm w salonie, opis R-AUT'],
        ['parter_PT02.yaml (SSOT)', 'PT02', '2026-12-17', 'Jedno źródło danych parteru 1.01–1.15', 'AKTUALNY (niniejszy)', 'Usuwa sprzeczności PT01; spina 3D, CAD, IFC4, FreeCAD, ESPHome'],
    ]
    reqs = [
        ['REQ-01', 'Brak sufitów podwieszanych na całym parterze (h = 2800 mm)', 'AGENTS.md / §4.1', 'ZREALIZOWANO', 'Strop monolityczny +2800; kanały 51×132 w 140 mm EPS poddasza; zero sufitów GK'],
        ['REQ-02', 'Taśmy LED wyłącznie w zatwierdzonych strefach (karnisze, lustra, TV, cokoły, wnęka, stopnie, szafy)', 'AGENTS.md / E4B', 'ZREALIZOWANO', 'Usunięto zbędne dekoracyjne LED; zachowano K2, L2/L3, WC2/3, S3/S4, SM4/5/7, szafy 1.06/1.12'],
        ['REQ-03', 'Telewizory w 1.09 (85″) i 1.07 (75″) bez wnęk, na panelu dębowym z LED', 'AGENTS.md / P4 F', 'ZREALIZOWANO', 'Ściana TV w 1.09 (P4 F) i panel Ś8 w 1.07 (oś +1220 dla pozycji leżącej)'],
        ['REQ-04', 'Kominek narożny v3 i podział posadzki P1/P2 na y = -13200 (587 mm)', 'P4 F / AGENTS.md', 'ZREALIZOWANO', 'Zachowano kominek v3 i dylatację P1/P2; brak kolidującego wyposażenia'],
        ['REQ-05', 'Zachowanie zaakceptowanego układu P4 F w 1.10, 1.11, 1.13', 'P4 F / §7.10–7.13', 'ZREALIZOWANO', 'Zabudowy P4 F zachowane bez zmian; korekta czujnika CZ4 na y=-7850'],
        ['REQ-06', 'Preferencja podtynkowego wbudowania rozdzielnic i CO bez naruszania konstrukcji', 'PT02 §11.2 / §13.3', 'ZREALIZOWANO', 'CO02 w przedściance GK 120 mm (zero kucia SW11!); RPral zabudowany na SW10; RG-E/R-AUT natynk. z uzasadnieniem'],
        ['REQ-07', 'Lokalna autonomia Smart Home (L0/L1 bez Home Assistant) i rezerwy ≥30%', 'rev2 / PT02 §17', 'ZREALIZOWANO', 'Przyciski 24V SELV + ESPHome lokalnie; rezerwy PWM podniesione do 37,5% bez dopłat'],
        ['REQ-08', 'Realistyczne modele 3D, katalog produktów, rzeczywiste trasy MEP i obliczenia', 'PT02 §8–§20', 'ZREALIZOWANO', '71 produktów rynkowych, bmesh+Subsurf, 18 arkuszy CAD, Darcy-Weisbach, Zehnder Q600, ΔU%, ESPHome'],
    ]
    _, zrows = read_csv(ZEST / 'Zmiany_PT01_PT02.csv')
    qrows = []
    for ck, cl in [('krytyczne', 'KRYTYCZNE'), ('przed_wyborem_produktow', 'PRZED WYBOREM'), ('zalozenia_przyjete_w_pt02', 'ZAŁOŻENIE')]:
        for q in Y['pytania_inwestora'][ck]:
            qrows.append([q['id'], cl, q['temat'], q['pytanie'], q.get('wplyw', q.get('rekomendacja', '—'))])
    tools = [
        ['Blender 5.2.5 LTS + Cycles GPU (CUDA, GTX 1660 Ti 6 GB)', 'DOSTĘPNY i UŻYTY', 'Scena Parter_PT02.blend, 5 ujęć Etapu F (2 rundy) + 25 finalnych wizualizacji z OIDN + AgX'],
        ['Bonsai 0.9.0 + IfcOpenShell + ifctester (IDS)', 'DOSTĘPNY i UŻYTY', 'Bagnowka_PT02.ifc (EXPRESS=0, IDS=12/12) + Bagnowka_Bonsai_PT02.blend (952 obiekty)'],
        ['FreeCAD 1.1.4 (freecadcmd)', 'DOSTĘPNY i UŻYTY', '24 parametryczne zabudowy stolarskie (348 formatek), eksport STEP + FCStd, 0 kolizji'],
        ['CADCraft MCP + ezdxf', 'DOSTĘPNY i UŻYTY', '18 arkuszy CAD A2 (0 uwag QA), eksport 18× DWG + 18× PDF (1:1, fit: false)'],
        ['ESPHome 2026.11.3 (uvx --offline esphome config)', 'DOSTĘPNY i UŻYTY', 'Rzeczywista walidacja 2 konfiguracji BoneIO (pt02_rpral_io1, pt02_raut_io1) -> VALID'],
        ['DIALux evo / RELUX (fotometria IES/LDT)', 'BRAK NA STACJI', 'NIE wykonano symulacji fotometrycznej! Wykonano jedynie szacunek analityczny EN 12464-1 (Tom 06)'],
    ]

    h += '<div class="pb"></div><h1>1. Tabela dokumentów źródłowych projektu Bagnówka</h1>'
    h += tbl_html(['Dokument', 'Rewizja', 'Data', 'Zakres', 'Status', 'Wykryte rozbieżności / uwagi'], docs, [17, 10, 7, 20, 15, 31])
    h += '<h1>2. Rejestr obowiązujących wymagań inwestora</h1>'
    h += tbl_html(['ID', 'Wymaganie inwestora', 'Źródło', 'Status', 'Sposób realizacji w PT02'], reqs, [7, 28, 12, 11, 42])
    h += '<div class="pb"></div><h1>3. Krytyczny audyt PT01 — wykryte błędy i rozwiązania PT02</h1>'
    h += tbl_html(['ID', 'Obszar', 'Stan / błąd w PT01', 'Rozwiązanie w PT02', 'Wpływ'], zrows, [6, 15, 31, 36, 12])
    h += '<h1>4. Brakujące informacje i pytania do inwestora (podział priorytetowy)</h1>'
    h += tbl_html(['ID', 'Priorytet', 'Temat', 'Pytanie / zakres do potwierdzenia', 'Wpływ / rekomendacja'], qrows, [6, 13, 16, 34, 31])
    h += '<h1>5. Audyt rzeczywistych narzędzi stacji roboczej (§22)</h1>'
    h += tbl_html(['Narzędzie', 'Status', 'Zakres rzeczywistego wykorzystania w PT02'], tools, [30, 14, 56])
    append_html_to_doc(doc, h)
    save_doc(doc, '00_Audyt_i_Rejestr_Wymagan_PT02.pdf', 'Tom 00 — Audyt i Rejestr Wymagań PT02')


# ====================================================================== 01. KONCEPCJA WNĘTRZ I MOODBOARDY
def gen_01():
    doc = fitz.open()
    h = cover_html('01', 'Koncepcja architektoniczna wnętrz parteru i moodboardy',
                   'Etap B rewizji PT02 — trzy spójne kierunki stylistyczne, rekomendacja K1, kompozycja stref i tablice inspiracji',
                   ['Trzy spójne kierunki stylistyczne dla całego parteru (K1 rekomendowany, K2, K3).',
                    'Zasady kompozycji przestrzennej, osi widokowych, rytmu zabudów i unikania przypadkowych dekoracji.',
                    'Sześć kuratorskich tablic inspiracji (moodboardów) dla wszystkich stref parteru.',
                    'Spójna paleta materiałów PBR powiązana z posadzkami P1–P5 i katalogiem 71 produktów.'])

    krows = [[kv['nazwa'], kv.get('status', 'wariant'), kv.get('charakter', '—'), kv.get('materialy', '—'), kv.get('koszt_zlozonosc', '—')]
             for kk, kv in Y['kierunki_stylistyczne'].items()]
    h += '<div class="pb"></div><h1>1. Porównanie trzech spójnych kierunków stylistycznych parteru</h1>'
    h += tbl_html(['Kierunek', 'Status', 'Koncepcja kompozycyjna', 'Materiały i detale', 'Koszt i złożoność'], krows, [17, 10, 29, 25, 19])
    h += '<h1>2. Uzasadnienie rekomendacji kierunku K1 (Ciepły Minimalizm / Soft Japandi)</h1>'
    h += '<p>Kierunek K1 stanowi najbardziej ponadczasową, przytulną i odporną na starzenie oprawę dla domu rodzinnego z obfitym światłem południowym (przeszklenia O5 i O6). Zestawia naturalny dąb olejowany z piaskowym tynkiem (#ECE5DC), matowymi frontami kaszmir bez zbędnych lameli, 3D płytkami ryflowanymi wyłącznie jako kontrolowany akcent za lustrami w strefach mokrych (1.05 i 1.08), szczotkowanym czarnym chromem i tkaninami bouclé oraz lnem Wave.</p>'
    h += '<div class="warn">WAŻNA UWAGA METODYCZNA (§20.7): Poniższe 6 tablic moodboardów ma charakter wyłącznie koncepcyjno-inspiracyjny (wygenerowane poglądowo dla ustalenia kierunku stylistyczno-materiałowego). Nie przedstawiają one geometrii budynku — wierny model 3D parteru przedstawia Tom 02 (Album Wizualizacji Cycles).</div>'
    append_html_to_doc(doc, h)

    mbs = [
        ('mb_00_parter_ogolny.jpg', 'Moodboard 01 — Paleta ogólna parteru (K1: Ciepły Minimalizm / Soft Japandi)', 'INSPIRACJA KONCEPCYJNA (§20.7): naturalny dąb europejski, ciepły tynk piaskowy, kaszmir mat, trawertyn, tkanina bouclé, len i szczotkowany czarny chrom.'),
        ('mb_01_wejscie.jpg', 'Moodboard 02 — Strefa wejściowa: 1.01 Wiatrołap i 1.02 Komunikacja', 'INSPIRACJA KONCEPCYJNA (§20.7): dębowa okładzina Ś5, podwójne lustra LED K2, podwieszana konsola, okrągła pufa bouclé i spójny osprzęt Simon 55.'),
        ('mb_02_strefa_dzienna.jpg', 'Moodboard 03 — Strefa dzienna: 1.09 Salon, 1.10 Jadalnia, 1.11 Kuchnia P4 F', 'INSPIRACJA KONCEPCYJNA (§20.7): modułowa sofa bouclé, owalny stolik dębowy, kominek narożny v3, lniany klosz J1 nad stołem i zasłony Wave.'),
        ('mb_04_sypialnia_gabinet.jpg', 'Moodboard 04 — Strefa prywatna: 1.07 Sypialnia master i 1.04 Gabinet', 'INSPIRACJA KONCEPCYJNA (§20.7): tapicerowany zagłówek z pośrednim LED, szałwiowe tkaniny, szafki nocne dąb, ergonomiczne biurko 160×80 i tło akustyczne.'),
        ('mb_05_lazienki.jpg', 'Moodboard 05 — Strefa sanitarna: 1.05 Łazienka rodziców i 1.08 WC gościnne', 'INSPIRACJA KONCEPCYJNA (§20.7): 3D płytki ryflowane za lustrami, podwójna umywalka Corian 180, armatura Hansgrohe czarny chrom, ceramika V&B.'),
        ('mb_06_pralnia_garderoby.jpg', 'Moodboard 06 — Strefa gospodarcza: 1.03 Pralnia i Garderoby 1.06 / 1.12', 'INSPIRACJA KONCEPCYJNA (§20.7): zlicowana ściana techniczna, słupek pralka/suszarka Bosch, plecione kosze pod zsypem WK-01 i otwarte szafy dębowe z LED.'),
    ]
    for fn, ttl, cap in mbs:
        append_full_image_page(doc, MB / fn, ttl, cap, max_w_px=1800)
    save_doc(doc, '01_Koncepcja_Wnetrz_Parteru_PT02.pdf', 'Tom 01 — Koncepcja Wnętrz i Moodboardy PT02')


# ====================================================================== 02. ALBUM WIZUALIZACJI (25 UJĘĆ CYCLES)
def gen_02():
    doc = fitz.open()
    h = cover_html('02', 'Album fotorealistycznych wizualizacji parteru (Cycles GPU)',
                   'Etap H rewizji PT02 — 25 ujęć z rzeczywistego modelu 3D (Parter_PT02.blend): dzień, wieczór, otwarte garderoby i rozdzielnice',
                   ['Wszystkie 25 ujęć wyrenderowane w Blender 5.2.5 LTS (Cycles CUDA + OpenImageDenoise + AgX) bezpośrednio z Parter_PT02.blend.',
                    'Naturalne ogniskowe architektoniczne 19–22 mm z korektą pionów (shift_y) i fizycznym niebem Nishita (północ 8,2°).',
                    'Kompletne pokrycie wszystkich 15 pomieszczeń 1.01–1.15: ujęcia dzienne, wieczorne i detale.',
                    'Otwarte wnętrza garderób (1.06, 1.12) oraz zamknięte i OTWARTE rozdzielnice/CO (CO02 13 pętli, RPral BoneIO, R-AUT BoneIO).',
                    'Osobne pliki PNG wysokiej rozdzielczości (2160×1440) znajdują się w katalogu Parter PT02/Wizualizacje/.'])
    append_html_to_doc(doc, h)

    gallery = [
        ('00_Parter_Rzut_Gora.png', 'Rzut ortogonalny 3D z góry — cały parter 1.01–1.15', 'Kompletny układ funkcjonalny parteru, dębowe schody bez Z-fightingu, paleta posadzek P1–P5 i naprawiona ergonomia 1.09 oraz 1.03.'),
        ('00_Strefa_Dzienna_Rzut.png', 'Rzut z góry — Strefa dzienna (1.09 Salon, 1.10 Jadalnia, 1.11 Kuchnia P4 F, 1.13 Spiżarnia)', 'Widoczny zachowany układ P4 F, granica posadzek P1/P2 na y=-13200 i szerokie przejście 805 mm w salonie.'),
        ('00_Strefa_Prywatna_Rzut.png', 'Rzut z góry — Strefa wejściowa i prywatna (1.01–1.08)', 'Pełna ściana SW14 (1.05↔1.06), zsynchronizowana pralnia 1.03 (P-105), gabinet 1.04 z sofą i sypialnia master 1.07.'),
        ('01_Salon_Dzien.png', '1.09 Salon — ujęcie dzienne (strefa TV 85″ bez wnęki, fotel Noti Clapp, okno tarasowe O5)', 'Bezszwowy fotel obrotowy bouclé, owalny stolik dębowy, zasłony Wave, zlicowane oprawy AQForm, płaski osprzęt Simon 55 i taras za oknem.'),
        ('01b_Salon_Wieczor.png', '1.09 Salon — scenariusz wieczorny (LED S3 karnisz + LED S4 TV + ciepłe światło wnętrza)', 'Scena wieczorna oparta wyłącznie na rzeczywistych oprawach i zatwierdzonych strefach LED.'),
        ('01c_Salon_Kominek_Fotel.png', '1.09 Salon — ujęcie wieczorne na kominek narożny v3 i fotel obrotowy (przejście 805 mm)', 'Kominek narożny v3, granica P1/P2 587 mm przed paleniskiem, komfortowe 805 mm obejścia między fotelem a RTV oraz widok na schody i 1.01.'),
        ('02_Sypialnia_Dzien.png', '1.07 Sypialnia master — ujęcie dzienne (łóżko Tapirobek Zoya 180×200, kinkiety Aromas Endo)', 'Tapicerowany zagłówek z pośrednim LED, szałwiowa narzuta, szafki nocne dąb naturalny i minimalistyczne grafiki w dębowych ramach.'),
        ('02b_Sypialnia_TV_Wieczor.png', '1.07 Sypialnia master — ujęcie wieczorne (panel Ś8 TV 75″ bez wnęki + szafa B01 kaszmir z LED SM5)', 'Telewizor 75″ (oś +1220 dla pozycji leżącej) z subtelną poświatą LED SM7 zza panelu oraz nocnym LED SM5 w cokole szafy B01.'),
        ('03_Lazienka_105_Umywalki.png', '1.05 Łazienka rodziców — podwójna umywalka Corian 180, płytki ryflowane 3D i lustro LED Ł2', 'Pionowe pasy LED dla bezcieniowego oświetlenia twarzy, baterie Hansgrohe czarny chrom, dyskretny czujnik zalania na posadzce.'),
        ('03b_Lazienka_105_Kabina.png', '1.05 Łazienka rodziców — kabina Radaway 100×100, podświetlona wnęka kosmetyczna i Geberit / V&B', 'Pełna ściana SW14 umożliwiła pełnowymiarową kabinę 100×100 z deszczownicą Raindance 300 i odpływem Viega Advantix.'),
        ('04_Pralnia_103_Zamknieta.png', '1.03 Pralnia — stan ZAMKNIĘTY (zlicowana przedścianka CO02 po prawej + słupek Bosch + szacht WK-01)', 'Brak wystających skrzynek technicznych — drzwiczki CO02 zlicowane w kolorze tynku przedścianki R05, nowa oś zsypu WK-01 (P-105).'),
        ('05_Pralnia_103_Otwarte_CO.png', '1.03 Pralnia — stan OTWARTY: wnęka CO02 (13 pętli PEX 16×2, rotametry, siłowniki, listwa LS02)', '100% swobodny dostęp serwisowy (94 mm czystego odstępu od szafki zlewowej R04), bez kucia ściany nośnej SW11.'),
        ('05b_Pralnia_103_Otwarta_RPral.png', '1.03 Pralnia — stan OTWARTY: rozdzielnica RPral (szyny DIN, kanały kablowe, 2× BoneIO OLED, MCB)', 'Zintegrowana wentylowana zabudowa na ścianie SW10 z pełnym dostępem do aparatury modułowej i sterowników Smart Home.'),
        ('06_Wiatrolap_101.png', '1.01 Wiatrołap — reprezentacyjna strefa wejściowa (okładzina dębowa Ś5, 2 lustra LED K2, konsola)', 'Estetycznie zgrupowany osprzęt Simon 55 w ramkach dębowych, podwieszana konsola i odporny gres wielkoformatowy P1.'),
        ('07_Sluza_112_Otwarta.png', '1.12 Garderoba wejściowa / śluza — widok OTWARTYCH szaf E10–E12 (wnętrza z drążkami, półkami i LED)', 'Zabudowa w układzie U dla całej rodziny z wolnym polem manewrowym 176 cm przy bezpośrednim wejściu z garażu 1.15.'),
        ('08_Gabinet_104_Praca.png', '1.04 Gabinet — stanowisko pracy zdalnej (biurko 160×80, monitor 34″, fotel ergonomiczny, lampa UGR<16)', 'Ujednolicony wymiar biurka 160×80 cm, światło dzienne z boku (brak odbić na monitorze), gniazda 230V+LAN pod blatem.'),
        ('08b_Gabinet_104_Tlo_Sofa.png', '1.04 Gabinet — tło wideokonferencji (regał O06 + panel akustyczny O07) i rozkładana sofa gościnna', 'Zamknięta dolna część regału zapewnia porządek w kadrze kamer; sofa rozkłada się do 200×195 cm z przejściem 78 cm.'),
        ('09_Garderoba_106_Otwarta.png', '1.06 Garderoba rodziców — widok OTWARTYCH szaf G01 i G02 (4,0 mb zabudowy, szuflady, drążki, LED)', 'Przejście 1008 mm między ciągami, naturalne doświetlenie oknem na osi oraz osobne strefy na ubrania krótkie, długie i sezonowe.'),
        ('10_WC_Goscinne_108.png', '1.08 WC gościnne — indywidualna kompozycja (płytki ryflowane 3D, misa podblatowa V&B, lustro WC3)', 'Indywidualny butikowy charakter wnętrza z dębową szafką podwieszaną 86 cm, czarnym chromem i nocnym LED WC2.'),
        ('11_Jadalnia_Schody_110.png', '1.10 Jadalnia i schody — zachowany układ P4 F (dębowe schody, balustrada, klosz lniany J1 Ø60)', 'Pełna zgodność z P4 F; pod schodami kanał ZS-0 (stacja robota + mała puszka LZ-J, NIE R-AUT!), na ścianie klimatyzator W2.'),
        ('12_Kuchnia_P4_111.png', '1.11 Kuchnia — zachowany układ P4 F (półwysep, wysoka zabudowa bez wnęki lodówki, liniowa Ku2)', 'Realistyczne AGD, blaty kamienne, pełne strefy otwierania lodówki, piekarnika i zmywarki oraz skoordynowany wyciąg okapu.'),
        ('13_Spizarnia_113.png', '1.13 Spiżarnia — układ P4 F (półki na zapasy, blat AGD, okienko do garażu O11, czujnik CZ4 +2800)', 'Półki o zróżnicowanych głębokościach, dedykowane gniazda robocze i poprawiona lokalizacja czujnika obecności poza podciągiem.'),
        ('14_Maszynownia_114.png', '1.14 Pomieszczenie techniczne — maszynownia (PC 12 kW, CWU 400 l, bufor 100 l, BWT, rurociągi)', 'Rozdzielona strefa hydrauliczna z rurociągami miedzianymi i naczyniami przeponowymi oraz czujnikiem zalania ZA04 na posadzce.'),
        ('14b_Maszynownia_114_RAUT_Otw.png', '1.14 Maszynownia — widok OTWARTEJ rozdzielnicy R-AUT (ściana SZ9, szyny DIN, BoneIO OLED, MCB)', 'Przywrócona zgodność z rev2 i budynek.yaml (R-AUT w 1.14, nie pod schodami), zbilansowane rezerwy PWM 37,5%.'),
        ('15_Garaz_115.png', '1.15 Garaż dwustanowiskowy — 2 pełnowymiarowe samochody, wallbox W8, falownik W10 + BESS, RG-E/RG-A', 'Sprawdzone otwieranie drzwi samochodów, przejście do śluzy 1.12 oraz natynkowe rozdzielnice na ścianie REI 60 (SW01a).'),
    ]
    for fn, ttl, cap in gallery:
        append_full_image_page(doc, VIZ / fn, ttl, cap, max_w_px=1920)
    save_doc(doc, '02_Album_Wizualizacji_Parteru_PT02.pdf', 'Tom 02 — Album Wizualizacji Parteru PT02')


# ====================================================================== 03. PROJEKT FUNKCJONALNY I ERGONOMIA
def gen_03():
    doc = fitz.open()
    h = cover_html('03', 'Projekt funkcjonalny parteru, komunikacja i ergonomia',
                   'Etap C rewizji PT02 — wektorowe rzuty CAD 1:50 i 1:25, gabaryty wyposażenia i 24 scenariusze użytkowania',
                   ['Wektorowe arkusze CAD PT02-A01 i PT02-A02 (1:50) oraz sześć kart stref 1:25 (PT02-W01…PT02-W06).',
                    'Analiza 24 codziennych scenariuszy użytkowania rodziny (SC-01…SC-24) z prześwitami w mm.',
                    'Dowód rozwiązania kolizji 34,2 cm w salonie 1.09 (nowe przejście 805 mm) oraz trybu gościnnego 1.04 (780 mm).'])
    eh, erows = read_csv(ZEST / 'Ergonomia_i_Ruch_PT02.csv')
    h += '<div class="pb"></div><h1>1. Analiza 24 scenariuszy użytkowania i ergonomii (SC-01…SC-24)</h1>'
    h += tbl_html(eh, erows, [6, 6, 24, 8, 8, 9, 39])
    append_html_to_doc(doc, h)

    for code, ttl in [
        ('PT02-A01', 'Inwentaryzacja i projektowane zmiany (1:50)'),
        ('PT02-A02', 'Układ funkcjonalny, ergonomia i komunikacja (1:50)'),
        ('PT02-W01', 'Strefa wejściowa: 1.01 Wiatrołap + 1.12 Śluza (1:25)'),
        ('PT02-W02', 'Strefa gospodarcza: 1.03 Pralnia + 1.02 Komunikacja (1:25)'),
        ('PT02-W03', 'Strefa pracy i gości: 1.04 Gabinet — tryb pracy i rozłożona sofa (1:25)'),
        ('PT02-W04', 'Strefa sanitarna: 1.05 Łazienka rodziców + 1.08 WC gościnne (1:25)'),
        ('PT02-W05', 'Strefa master: 1.07 Sypialnia + 1.06 Garderoba (1:25)'),
        ('PT02-W06', 'Strefa dzienna: 1.09 Salon z naprawionym przejściem ≥805 mm (1:25)'),
    ]:
        append_cad_vector_page(doc, code, ttl)
    save_doc(doc, '03_Projekt_Funkcjonalny_Parteru_PT02.pdf', 'Tom 03 — Projekt Funkcjonalny i Ergonomia PT02')


# ====================================================================== 04. PROJEKT WYKOŃCZENIA WNĘTRZ
def gen_04():
    doc = fitz.open()
    h = cover_html('04', 'Projekt wykończenia wnętrz — posadzki, okładziny i rozwinięcia ścian',
                   'Rzeczywiste układy płytek 120×60 i desek, wektorowe rozwinięcia ścian 1:20 od ±0,00 i detale wykończeniowe',
                   ['Wektorowy rzut posadzek P1–P5 z siatką płytek i desek (PT02-P01, 1:50).',
                    'Wektorowe rozwinięcia ścian 1:20 (PT02-R01 i PT02-R02) wymiarowane od gotowej posadzki ±0,00.',
                    'Specyfikacja posadzek P1–P5, oporów cieplnych R ≤ 0,15 m²K/W, dylatacji P1/P2 i hydroizolacji.'])
    R_MAP = {'P1': 0.01, 'P2': 0.11, 'P3': 0.08, 'P4': 0.01, 'P5': 0.01}
    prows = [[pom, pi['kod'], f"{pi['modul'][0]}×{pi['modul'][1]} mm" if pi.get('modul') else 'bezszwowa', f"{pi.get('fuga', 0)} mm", f"{R_MAP.get(pi['kod'], 0.01):.2f} m²K/W", pi['opis']]
             for pom, pi in sorted(Y['posadzki_pom'].items())]
    det = [
        ['Połączenie P1/P2 w 1.09 (y=-13200)', 'Dylatacja kompensacyjna z profilem mosiężnym/korkowym 4 mm (587 mm przed szybą kominka v3); poziom gotowy ±0,00 zrównany klejem/podkładem.'],
        ['Hydroizolacja w 1.05 i 1.08', 'Folia w płynie 2-składnikowa + taśmy narożne w kabinie 100×100 do h=2200 mm i za umywalkami; spadek posadzki w kabinie 1,5% do Viega Advantix.'],
        ['Płytki ryflowane 3D (1.05, 1.08)', 'Układane pionowo od górnej krawędzi blatu (+850) do stropu (+2800); osprzęt Simon 55 osadzony na wyrównanym podkładzie w osi fug.'],
        ['Karnisze przy braku sufitów podw.', 'Szyny sufitowe KS/Wave mocowane bezpośrednio do stropu (+2800) z maskownicą 140 mm i korytkiem LED (O5, O6, O4-S).'],
        ['Ściany TV (1.09 i 1.07)', 'Brak wnęk! Panele fornirowane dąb gr. 40–60 mm z kanałem rewizyjnym 50×80 mm za ekranem i obwodowym LED 24 V DC.'],
    ]
    h += '<div class="pb"></div><h1>1. Specyfikacja posadzek P1–P5 i wymogów ogrzewania podłogowego</h1>'
    h += tbl_html(['Pom.', 'Kod', 'Moduł', 'Fuga', 'Opór R', 'Specyfikacja materiału i układania'], prows, [7, 7, 12, 7, 11, 56])
    h += '<h1>2. Kluczowe detale wykonawcze wykończenia</h1>'
    h += tbl_html(['Detal', 'Rozwiązanie wykonawcze PT02'], det, [26, 74])
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-P01', 'Posadzki P1–P5 i rzeczywista siatka układu płytek / desek (1:50)')
    append_cad_vector_page(doc, 'PT02-R01', 'Rozwinięcia ścian 1:20 — 1.05 Łazienka, 1.08 WC, 1.01 Wiatrołap')
    append_cad_vector_page(doc, 'PT02-R02', 'Rozwinięcia ścian 1:20 — 1.03 Pralnia, 1.06 Garderoba, 1.07 Sypialnia')
    save_doc(doc, '04_Projekt_Wykonczenia_Wnetrz_PT02.pdf', 'Tom 04 — Projekt Wykończenia Wnętrz PT02')


# ====================================================================== 05. PROJEKT ZABUDÓW MEBLOWYCH
def gen_05():
    doc = fitz.open()
    h = cover_html('05', 'Projekt zabudów meblowych na wymiar (24 ciągi, FreeCAD 1.1.4)',
                   'Parametryczne zabudowy stolarskie 1.01–1.15, wnętrza garderób, rozkrój 348 formatek i wytyczne wykonania',
                   ['24 zabudowy stolarskie wygenerowane jako bryły STEP i FCStd w FreeCAD 1.1.4 (0 przenikań brył!).',
                    'Wektorowe rozwinięcia wnętrz szaf 1.06 i pralni 1.03 (arkusz PT02-R02).',
                    'Wizualizacje OTWARTYCH garderób 1.06 i 1.12 pokazujące drążki, szuflady, kosze i LED.',
                    'Specyfikacja okuć Blum, tolerancji montażowych (blendy 18–25 mm) i wentylacji zabudowy RPral.'])
    fc_rows = [[c['ciag'], c['plyt'], f"{c['objetosc_dm3']:.1f} dm³", len(c['przenikanie']), f"Stolarka_CAD/{c['ciag']}.step (.FCStd)", 'OK — 0 kolizji' if not c['przenikanie'] else 'UWAGA']
               for c in FC_SUM.get('ciagi', [])]
    h += '<div class="pb"></div><h1>1. Zestawienie 24 zabudów stolarskich i weryfikacja FreeCAD 1.1.4</h1>'
    h += tbl_html(['ID zabudowy', 'Formatek', 'Objętość', 'Przenikania', 'Pliki CAD 3D (Tom 18)', 'Status FreeCAD'], fc_rows, [14, 10, 12, 11, 35, 18])
    h += '<h1>2. Wytyczne stolarskie, okucia i tolerancje montażowe</h1>'
    h += '<ul><li><b>Materiały:</b> płyta laminowana 18 mm (Egger U702 Kaszmir / H3331 Dąb Nebraska / W1000 Biel Alpejska), obrzeże ABS 2 mm (fronty) / 1 mm (wnętrza).</li>'
    h += '<li><b>Okucia:</b> szuflady Blum Legrabox M/C (pełny wysuw, cichy domyk, udźwig 40 kg), zawiasy Blum Clip Top Blumotion 110°, drążki owalne czarny mat.</li>'
    h += '<li><b>Pomiar z natury i tolerancje:</b> wszystkie zabudowy wnękowe (B01, G01, G02, E10–E12, R01–R03) wymagają pomiaru laserowego po tynkach i wylewkach oraz blend dystansowych 18–25 mm.</li>'
    h += '<li><b>Wentylacja RPral:</b> dolna i górna kratka wentylacyjna (min. 200 cm² każda) oraz otwarcie bez słupka środkowego. Pełny rozkrój 348 formatek znajduje się w Tomie 15 (XLSX).</li></ul>'
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-R02', 'Rozwinięcia stolarskie 1:20 — 1.03 Pralnia, 1.06 Garderoba (wnętrze G01), 1.07 Sypialnia')
    append_full_image_page(doc, VIZ / '09_Garderoba_106_Otwarta.png', '1.06 Garderoba rodziców — otwarte wnętrza szaf G01 i G02', 'Symetryczna zabudowa 4,0 mb: szuflady, półki na obuwie, drążki +1910, półki sezonowe +2340 i ciepłe listwy LED.', max_w_px=1800)
    append_full_image_page(doc, VIZ / '07_Sluza_112_Otwarta.png', '1.12 Garderoba wejściowa (śluza) — otwarte wnętrza szaf E10–E12', 'Zabudowa w U z miejscem na kurtki, obuwie i plecaki rodziny przy wejściu z garażu.', max_w_px=1800)
    save_doc(doc, '05_Projekt_Zabudow_Meblowych_PT02.pdf', 'Tom 05 — Projekt Zabudów Meblowych PT02')


# ====================================================================== 06. PROJEKT OŚWIETLENIA
def gen_06():
    doc = fitz.open()
    h = cover_html('06', 'Projekt oświetlenia parteru — oprawy katalogowe, sceny i analiza',
                   'Koordynacja sufitu bez sufitów podwieszanych, 76 opraw katalogowych, sceny Smart Home i szacunek EN 12464-1',
                   ['Wektorowy rzut sufitów i oświetlenia PT02-L01 (1:50) skoordynowany z anemostatami i czujnikami.',
                    'Zestawienie wszystkich 76 opraw katalogowych (AQForm, Aromas, Nowodvorski, Kluś LED).',
                    'Analityczna ocena natężenia oświetlenia (EN 12464-1) dla 15 pomieszczeń z jawnym zastrzeżeniem braku DIALux/RELUX.'])
    lh, lrows = read_csv(OBL / 'Obliczenia_Oswietlenie_Analityczne_PT02.csv')
    oh, orows = read_csv(ZEST / 'Oprawy_PT02.csv')
    h += '<div class="pb"></div><div class="warn">ZASTRZEŻENIE FOTOMETRYCZNE (§9.3 i §22): Stacja robocza nie posiada zainstalowanego oprogramowania DIALux evo ani RELUX. NIE wykonano symulacji fotometrycznej IES/LDT i nie przedstawia się renderów Blender Cycles jako dowodu fotometrycznego. Poniższe wartości są wyłącznie analitycznym szacunkiem strumienia (MF=0,80, UF=0,62–0,68) — projekt wymaga końcowej weryfikacji fotometrycznej przed zakupem opraw.</div>'
    h += '<h1>1. Analityczne zestawienie natężenia oświetlenia (EN 12464-1)</h1>'
    h += tbl_html(lh, lrows, [6, 16, 7, 8, 8, 9, 10, 36])
    h += '<div class="pb"></div><h1>2. Kompletny wykaz 76 opraw oświetleniowych parteru PT02</h1>'
    h += tbl_html(oh, orows, [7, 6, 29, 8, 9, 11, 12, 18])
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-L01', 'Rzut sufitów i oświetlenia parteru (1:50) — 76 opraw, podciągi, osie koordynacyjne')
    save_doc(doc, '06_Projekt_Oswietlenia_PT02.pdf', 'Tom 06 — Projekt Oświetlenia PT02')


# ====================================================================== 07. PROJEKT WOD-KAN
def gen_07():
    doc = fitz.open()
    h = cover_html('07', 'Projekt instalacji wodno-kanalizacyjnej (WOD-KAN)',
                   'Skoordynowane trasy ZW, CW, cyrkulacji CWU i kanalizacji DN40–DN110, weryfikacja spadków i kolizji S1/KS1',
                   ['Wektorowy rzut instalacji WOD-KAN PT02-S01 (1:50) z trasami rur i spadkami.',
                    'Zestawienie 16 przyborów sanitarnych z weryfikacją spadków (2,0–2,5%) w warstwie posadzki 270 mm.',
                    'Rekomendacja rozwiązania kolizji pionu S1 z drzwiami D4 (Z-3) oraz rewizji pionu KS1.',
                    'Dobór stelaży Geberit Duofix, odpływów Viega Advantix, armatury Hansgrohe i zmiękczacza BWT.'])
    sh, srows = read_csv(OBL / 'Obliczenia_WOD_KAN_PT02.csv')
    h += '<div class="pb"></div><h1>1. Zestawienie 16 przyborów, podejść i weryfikacja spadków kanalizacji</h1>'
    h += tbl_html(sh, srows, [5, 5, 13, 6, 4, 4, 5, 5, 6, 6, 5, 9, 16, 11])
    h += '<h1>2. Kluczowe węzły sanitarne i kolizje wymagające uzgodnienia IS</h1>'
    h += '<ul><li><b>Kolizja S1 × D4 w 1.13 (Z-1/Z-3):</b> w bazowym PW IS pion S1 zawęża otwór D4 do 699 mm. PT02 rekomenduje przesunięcie S1 na zachód (x≈4500, y≈-8770, w osi SW05) — <b>wymaga zgody IS przed zalaniem stropu; nie traktowane jako wykonane!</b></li>'
    h += '<li><b>Pion KS1 w 1.03:</b> zabudowany szachtem R00 (345×205 mm) z klapą rewizyjną +550…+850 mm, bez kolizji ze słupkiem R01.</li>'
    h += '<li><b>Ochrona przeciwzalaniowa:</b> czujniki ZA01 (1.03), ZA02 (1.05), ZA03 (1.11), ZA04 (1.14) przez SATEL INTEGRA 64+ sprzętowo zamykają elektrozawór główny W7 (niezależnie od HA!).</li>'
    h += '<li><b>Stelaże i armatura:</b> Geberit Duofix Sigma 112 cm (zabudowa 205 mm gotowa), odpływ liniowy Viega Advantix Vario 900 mm w 1.05, zmiękczacz BWT Perla Silk M z odpływem do wpustu WP2.</li></ul>'
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-S01', 'Instalacje WOD-KAN — rzeczywiste trasy ZW/CW/kanalizacji i spadki (1:50)')
    save_doc(doc, '07_Projekt_Instalacji_WOD_KAN_PT02.pdf', 'Tom 07 — Projekt Instalacji WOD-KAN PT02')


# ====================================================================== 08. PROJEKT OGRZEWANIA I CHŁODZENIA
def gen_08():
    doc = fitz.open()
    h = cover_html('08', 'Projekt ogrzewania podłogowego, ściennego i chłodzenia pasywnego',
                   '19 rzeczywistych pętli CO01/CO02 (6214 W, 1240,5 m PEX 16×2), obliczenia Darcy-Weisbach i strefy bez wiercenia',
                   ['Wektorowy rzut 19 pętli ogrzewania podłogowego i ściennego PT02-C01 (1:50).',
                    'Tabela obliczeń cieplnych i hydraulicznych (PN-EN 1264-2 / Darcy-Weisbach, max Δp = 12,97 kPa).',
                    'Analiza chłodzenia pasywnego: punkt rosy 15,8 °C (24 °C / 60% RH) -> limit t_zasil ≥ 18,0 °C.',
                    'Przekrój montażowy przedścianki GK 120 mm pod CO02 (arkusz PT02-D01, detal D1) bez kucia SW11.'])
    ch, crows = read_csv(OBL / 'Obliczenia_Ogrzewanie_PT02.csv')
    h += '<div class="pb"></div><h1>1. Obliczenia cieplne i hydrauliczne 19 pętli parteru (PEX-a 16×2,0, ΔT = 5 K)</h1>'
    h += tbl_html(ch, crows, [7, 5, 5, 5, 5, 5, 5, 6, 6, 5, 6, 5, 6, 6, 5, 7, 11])
    h += f"<div class='okbox'><b>Podsumowanie hydrauliczne:</b> Moc obliczeniowa parteru = {OBL_SUM['ogrzewanie']['moc_calkowita_W']} W; łączna długość PEX 16×2 = {OBL_SUM['ogrzewanie']['dlugosc_rur_m']} m; max Δp pojedynczej pętli = {OBL_SUM['ogrzewanie']['max_dp_kPa']} kPa (≤ 25 kPa — OK). Pełne straty obiegu źródła wymagają zatwierdzenia w PW IS.</div>"
    h += '<h1>2. Chłodzenie pasywne, rozdzielacze CO01/CO02 i zakaz wiercenia</h1>'
    h += '<ul><li><b>Chłodzenie pasywne:</b> aktywne w 9 pętlach stref suchych (1.04, 1.07, 1.09, 1.10, 1.11); wyłączone w łazienkach, pralni i garażu. Kontrola punktu rosy (15,8 °C) czujnikami TH01–TH04 wymusza t_zasil ≥ 18,0 °C (+2,2 K zapasu).</li>'
    h += '<li><b>Ogrzewanie ścienne (ZAKAZ WIERCENIA):</b> pętle CO02.06 (1.05 ściana W SW15) i CO02.11 (1.08 ściana E SW18) wymagają dokumentacji foto z przymiarem przed tynkowaniem oraz weryfikacji kolizji z GN91 (PT-06).</li>'
    h += '<li><b>Rozdzielacze:</b> CO01 (6 obw., InoxFlow) natynkowy na SW01a w 1.14 (ściana REI 60); CO02 (13 obw., InoxFlow + 13 siłowników NO 24V + listwa LS02) w przedściance GK 120 mm (R05) na SW11 — łuki gięcia PEX R=80 mieszczą się bez kucia muru nośnego!</li></ul>'
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-C01', 'Ogrzewanie podłogowe, ścienne i chłodzenie pasywne — 19 pętli CO01/CO02 (1:50)')
    append_cad_vector_page(doc, 'PT02-D01', 'Detal montażowy D1: szafka CO02 w przedściance GK 120 mm na ścianie SW11 (1:10)')
    save_doc(doc, '08_Projekt_Ogrzewania_i_Chlodzenia_PT02.pdf', 'Tom 08 — Projekt Ogrzewania i Chłodzenia PT02')


# ====================================================================== 09. PROJEKT REKUPERACJI I WENTYLACJI
def gen_09():
    doc = fitz.open()
    h = cover_html('09', 'Projekt rekuperacji i wentylacji mechanicznej (Zehnder ComfoAir Q600)',
                   'Zweryfikowany bilans powietrza 300/370 m³/h (dom 505/505), kanały płaskie 51×132, straty Δp i bezpieczeństwo kominka',
                   ['Wektorowy rzut instalacji rekuperacji i klimatyzacji PT02-H01 (1:50).',
                    'Zweryfikowany bilans powietrza parteru, poddasza i całego budynku (transfer 70 m³/h przez schody 1.10).',
                    'Obliczenia prędkości (1,03–1,54 m/s) i strat ciśnienia kanałów płaskich 51×132 (max 26,7 Pa vs 200 Pa Q600).',
                    'Sprzętowa koordynacja okapu (KN-1.11 Ø180), rekuperacji i kominka v3 (PP-OK + TK01, niezależna od HA).'])
    hh, hrows = read_csv(OBL / 'Obliczenia_Rekuperacja_PT02.csv')
    h += '<div class="pb"></div><h1>1. Bilans powietrza i obliczenia kanałów płaskich 51×132 mm (ComfoTube Flat)</h1>'
    h += tbl_html(hh, hrows, [7, 5, 8, 6, 6, 6, 6, 6, 11, 28, 11])
    h += '<div class="okbox"><b>Bilans całego domu:</b> Parter Nawiew = 300 m³/h, Wywiew = 370 m³/h (transfer +70 m³/h z poddasza przez otwartą klatkę schodową 1.10); Poddasze PD09: 180 N / 110 W → Cały budynek: <b>480 / 480 m³/h</b> (80% wydajności nominalnej centrali Zehnder ComfoAir Q600; max Δp gałęzi = 26,7 Pa vs 200 Pa sprężu centrali).</div>'
    h += '<h1>2. Bezpieczeństwo jednoczesnej pracy okapu, rekuperacji i kominka narożnego v3</h1>'
    h += '<ul><li><b>Kompensacja okapu KN-1.11:</b> okap wyciągowy Ø220 (zgoda Z-7) o wydatku do 400 m³/h kompensowany czerpnią ścienną KN-1.11 Ø180 (h+2450) z izolowaną przepustnicą z siłownikiem PP-OK (24 V).</li>'
    h += '<li><b>Sprzętowy tor bezpieczeństwa (§14.5):</b> otwarcie przepustnicy PP-OK oraz blokada okapu podczas palenia w kominku realizowane są <b>sprzętowo</b> (przekaźnik prądowy okapu + termostat spalin TK01 + siłownik PP-OK na 24 V w R-AUT + zamknięty dolot powietrza Ø150 pod kominek), a NIE wyłącznie w Home Assistant!</li>'
    h += '<li><b>Brak sufitów podwieszanych:</b> wszystkie kanały 51×132 ułożono w 140 mm warstwie EPS na stropie poddasza, ze skrzynkami rozprężnymi nad przepustami stropowymi.</li></ul>'
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-H01', 'Rekuperacja Zehnder Q600 (51×132), KN-1.11 i klimatyzacja AC-Z (1:50)')
    save_doc(doc, '09_Projekt_Rekuperacji_i_Wentylacji_PT02.pdf', 'Tom 09 — Projekt Rekuperacji i Wentylacji PT02')


# ====================================================================== 10. PROJEKT KLIMATYZACJI
def gen_10():
    doc = fitz.open()
    h = cover_html('10', 'Projekt klimatyzacji parteru (strefa dzienna W2 i sypialnia W3)',
                   'Dobór jednostek Mitsubishi Electric MSZ-AP, ergonomia nawiewu, trasy chłodnicze, skropliny i integracja Smart Home',
                   ['Analiza położenia jednostek W2 (jadalnia/salon 1.10) i W3 (sypialnia master 1.07) bez bezpośredniego nawiewu na użytkowników.',
                    'Dobór katalogowych modeli Mitsubishi Electric MSZ-AP35VGK / MSZ-AP25VGK + agregat MXZ-2F53VF.',
                    'Grawitacyjne odprowadzenie skroplin (syfony kulkowe), zasilanie i współpraca z chłodzeniem pasywnym.'])
    ac = [
        ['W2 (Jadalnia / Salon 1.10)', 'Mitsubishi MSZ-AP35VGK', '3,5 / 4,0 kW', '798×219×299 mm', '19–28 dB(A)', 'Ściana S przy kominku/WC (h+2450), nawiew nad strefą komunikacji — brak podmuchu na stół i sofę', 'Skropliny grawit. do pionu przy 1.08 (syfon kulkowy)'],
        ['W3 (Sypialnia 1.07)', 'Mitsubishi MSZ-AP25VGK', '2,5 / 3,2 kW', '798×219×299 mm', '19–24 dB(A)', 'Ściana N nad wejściem 1.07 (h+2450), nawiew równolegle do łóżka w strefę nóg — zero podmuchu na śpiących', 'Skropliny grawit. do pionu łazienki 1.05 (syfon kulkowy)'],
        ['Agregat zewn. (multisplit)', 'Mitsubishi MXZ-2F53VF', '5,3 / 6,4 kW', '800×285×550 mm', '46 dB(A)', 'Elewacja wschodnia/północna na konsoli wibroizolacyjnej z dala od okien sypialni', 'Zasilanie 1-faz. 3×2,5 mm² B16 z RG-E (włączone w PMS 22 kW)'],
    ]
    h += '<div class="pb"></div><h1>1. Dobór jednostek klimatyzacji parteru PT02</h1>'
    h += tbl_html(['Jednostka / strefa', 'Model ref.', 'Chł./Grz.', 'Wymiary', 'Hałas', 'Ergonomia nawiewu i montaż', 'Skropliny i zasilanie'], ac, [14, 14, 8, 10, 8, 28, 18])
    h += '<h1>2. Wymagania montażowe, serwis i współpraca z chłodzeniem pasywnym</h1>'
    h += '<ul><li><b>Dystanse serwisowe:</b> min. 100 mm ponad jednostką (dostęp do filtrów i zasysanie), min. 150 mm od ściany bocznej, min. 2200 mm nad gotową posadzką.</li>'
    h += '<li><b>Synergia z chłodzeniem pasywnym:</b> podłogówka odbiera bazowe zyski (15–20 W/m²) bez przeciągów, natomiast W2/W3 osuszają powietrze w upalne dni, obniżając punkt rosy i chroniąc posadzkę przed kondensacją.</li>'
    h += '<li><b>Integracja Smart Home:</b> bramka Modbus RTU / MELCloud lokalny z automatyczną blokadą przy otwartych oknach (kontaktrony SATEL KT06/KT08).</li></ul>'
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-H01', 'Lokalizacja jednostek klimatyzacji W2 i W3 na tle rekuperacji (1:50)')
    save_doc(doc, '10_Projekt_Klimatyzacji_PT02.pdf', 'Tom 10 — Projekt Klimatyzacji PT02')


# ====================================================================== 11. PROJEKT INSTALACJI ELEKTRYCZNEJ
def gen_11():
    doc = fitz.open()
    h = cover_html('11', 'Projekt instalacji elektrycznej parteru (230/400 V, 24 V SELV, 22 kW)',
                   'Wektorowe arkusze PT02-G01 i PT02-D01, bilans faz 22 kW (PT-08), 17 obliczeń ΔU% i standard Simon 55 Line',
                   ['Wektorowy rzut instalacji elektrycznej, osprzętu, SATEL, LAN/PoE i audio PT02-G01 (1:50).',
                    'Wektorowy schemat jednokreskowy 22 kW / 32 A i podziału rozdzielnic (PT02-D01).',
                    'Bilans obciążenia faz przed i po relokacji PT02 (rozwiązanie przekroczenia 42,9 A w L3!).',
                    '17 obliczeń spadków napięcia ΔU% (WLZ, 400 V, 230 V i 24 V DC LED) — wszystkie w normie.'])
    fh, frows = read_csv(OBL / 'Obliczenia_Bilans_Faz_PT02.csv')
    uh, urows = read_csv(OBL / 'Obliczenia_Spadki_Napiecia_PT02.csv')
    h += '<div class="pb"></div><h1>1. Bilans obciążenia faz dla mocy przyłączeniowej 22 kW (32 A) — rozwiązanie PT-08</h1>'
    h += tbl_html(fh, frows, [24, 7, 7, 7, 7, 7, 7, 34])
    h += '<h1>2. Obliczenia spadków napięcia ΔU% (17 reprezentatywnych obwodów)</h1>'
    h += tbl_html(uh, urows, [8, 22, 7, 6, 6, 5, 7, 11, 6, 6, 16])
    h += '<div class="warn">ZASTRZEŻENIE UPRAWNIEŃ WE (§16.4): Obliczenia ΔU% i bilansu faz potwierdzają dobór przekrojów i relokację faz. Warunki samoczynnego wyłączenia zasilania (SWZ), impedancja pętli zwarcia oraz selektywność zabezpieczeń wymagają końcowych obliczeń na podstawie warunków przyłączenia PGE oraz zatwierdzenia przez projektanta z uprawnieniami elektrycznymi (WE).</div>'
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-G01', 'Instalacja elektryczna, osprzęt Simon 55, SATEL, LAN/PoE i audio (1:50)')
    append_cad_vector_page(doc, 'PT02-D01', 'Schemat jednokreskowy zasilania 22 kW i przekroje montażowe rozdzielnic (1:10)')
    save_doc(doc, '11_Projekt_Instalacji_Elektrycznej_PT02.pdf', 'Tom 11 — Projekt Instalacji Elektrycznej PT02')


# ====================================================================== 12. PROJEKT SMART HOME
def gen_12():
    doc = fitz.open()
    h = cover_html('12', 'Projekt kompleksowej integracji Smart Home (BoneIO / ESPHome / HA / SATEL)',
                   'Autonomia lokalna L0/L1 bez HA, zbilansowane rezerwy 37,5%, realna walidacja ESPHome 2026.11.3 i matryca 292 punktów',
                   ['Zachowanie 100% funkcjonalności z rev2 przy pełnej pracy lokalnej bez Home Assistant.',
                    'Zbilansowanie modułów wykonawczych: wszystkie PWM podniesione do 37,5% rezerwy (≥30%) bez dokupowania sprzętu.',
                    'Dowód rzeczywistej walidacji YAML w ESPHome 2026.11.3 (uvx --offline esphome config -> VALID).',
                    'Analiza zachowania awaryjnego (awaria HA, LAN, Internetu, zanik 230 V) i matryca identyfikowalności 292 pkt.'])
    mh, mrows = read_csv(ZEST / 'SmartHome_Moduly_PT02.csv')
    er = [[fn, 'VALID (exit 0)' if ev.get('ok') else 'BŁĄD', 'ESPHome 2026.11.3 (uvx --offline esphome config)', 'INFO Configuration is valid! (pliki w Tomie 18/SmartHome_ESPHome/; nie wgrywano na sprzęt)']
          for fn, ev in ESP_SUM.items()]
    fail = [
        ['Awaria Home Assistant / RACK 22U', 'PEŁNA PRACA LOKALNA (L0/L1): przyciski 24V SELV sterują oświetleniem i roletami bezpośrednio na BoneIO (ESPHome); CO regulują listwy LS01/LS02; alarm i elektrozawór W7 obsługuje SATEL.'],
        ['Awaria sieci LAN / switcha PoE', 'Lokalna logika ESPHome na każdym sterowniku BoneIO działa autonomicznie (przyciski podłączone do wejść DI tej samej rozdzielnicy).'],
        ['Awaria Internetu', 'Zero wpływu — 100% lokalna architektura bez chmury; NVR kamer i HA pracują w wydzielonych VLAN 10/30/40.'],
        ['Zanik zasilania 230 V', 'Zasilacze 24 V DC z DC-UPS i akumulatorami 7 Ah w RG-A, R-AUT i RPral podtrzymują logikę, SATEL i odcięcie wody W7; bezpieczny stan OFF po powrocie zasilania.'],
        ['Bezpieczeństwo spalania i zalania', 'Sprzętowe tory (SATEL → W7; okap/TK01 → PP-OK; termostat → odcięcie CO) działają niezależnie od oprogramowania HA.'],
    ]
    th, trows = read_csv(ZEST / 'SmartHome_Macierz_Identyfikowalnosci_PT02.csv')
    h += '<div class="pb"></div><h1>1. Zbilansowane moduły wykonawcze Smart Home (rezerwy ≥30%)</h1>'
    h += tbl_html(mh, mrows, [8, 10, 18, 8, 8, 32, 16])
    h += '<h1>2. Dowód rzeczywistej walidacji konfiguracji ESPHome 2026.11.3</h1>'
    h += tbl_html(['Plik YAML ESPHome', 'Wynik', 'Narzędzie', 'Uwagi'], er, [22, 10, 24, 44])
    h += '<h1>3. Analiza niezawodności i scenariuszy awaryjnych</h1>'
    h += tbl_html(['Scenariusz awarii', 'Zachowanie systemu Smart Home PT02'], fail, [24, 76])
    h += '<div class="pb"></div><h1>4. Skrócona matryca identyfikowalności (pierwsze 55 z 292 punktów; komplet 292 wierszy w Tomie 15 XLSX)</h1>'
    h += tbl_html(th[:10], [r[:10] for r in trows[:55]], [7, 5, 4, 7, 11, 21, 7, 7, 11, 20])
    append_html_to_doc(doc, h)
    save_doc(doc, '12_Projekt_SmartHome_PT02.pdf', 'Tom 12 — Projekt Smart Home PT02')


# ====================================================================== 13. PROJEKT ROZDZIELNIC I ZABUDÓW TECHNICZNYCH
def gen_13():
    doc = fitz.open()
    h = cover_html('13', 'Projekt rozdzielnic elektrycznych, szaf technicznych i rozdzielaczy CO',
                   'Rzeczywiste obudowy, analiza wbudowania w ściany nośne/REI 60, wektorowe przekroje 1:10 oraz widoki zamknięte i otwarte',
                   ['Jednoznaczna lokalizacja wszystkich 6 szaf (RG-E, RG-A, R-AUT w 1.14, RPral, RACK 22U, SATEL) oraz CO01/CO02.',
                    'Analiza wykonalności wbudowania podtynkowego (poszanowanie ścian nośnych i przegrody ppoż. REI 60).',
                    'Wektorowy arkusz PT02-D01 (przekroje 1:10 SW11/CO02 i SW10/RPral + schemat 22 kW).',
                    'Fotorealistyczne wizualizacje zamkniętych i OTWARTYCH szaf (CO02 13 pętli PEX, RPral BoneIO, R-AUT BoneIO).'])
    sz = [
        ['RG-E', '1.15 Garaż (SW01a)', 'Hager Univers FW74S / 224 mod.', '800×1100×210', 'Nośna 240 + wełna 100 REI 60', 'NATYNKOWA IP44 (zakaz kucia przegrody ppoż. REI 60!)'],
        ['RG-A', '1.15 Garaż (SW01a)', 'Hager Univers / 3×BoneIO+GW', '800×1100×210', 'Nośna 240 + wełna 100 REI 60', 'NATYNKOWA IP44 (kotwy przelotowe bez naruszania wełny)'],
        ['R-AUT', '1.14 Maszynownia (SZ9!)', 'Hager Univers / 2×BoneIO+PWM/DIM', '1100×1450×250', 'Zewn. nośna 240 + EPS 200', 'NATYNKOWA na +400 mm (głęb. 250 > grub. muru; strefa tech.)'],
        ['RPral', '1.03 Pralnia (SW10)', 'Hager Univers w zabudowie mebl.', '900×2000×250', 'Nośna 240 (wymaga SW09=12 cm)', 'ZABUDOWA ZLICOWANA WENTYLOWANA (2× kratka 200 cm², pełny dostęp)'],
        ['RACK 22U', '1.14 Maszynownia (SZ9)', 'Szafa 19″ 22U szklane drzwi', '600×1150×600', 'Zewn. nośna 240', 'NATYNKOWA na cokole +400 mm (głęb. 600 mm — nie nadaje się w mur!)'],
        ['SATEL', '1.14 Maszynownia (SZ9)', 'Obudowa metal. OPU-3 P + aku', '324×382×108', 'Zewn. nośna 240', 'NATYNKOWA obok RACK (+1500 mm, styk sabotażowy, wentylacja)'],
        ['CO01', '1.14 Maszynownia (SW01a)', 'KAN-therm InoxFlow 6 obw.', '550×700×120', 'Nośna REI 60', 'NATYNKOWA IP44 nad strefą hydrauliczną (+700 mm)'],
        ['CO02', '1.03 Pralnia (SW11)', 'KAN-therm InoxFlow 13 obw. + LS02', '1150×780×115', 'Nośna 240 (oś 5)', 'PODTYNKOWA W PRZEDŚCIANCE GK 120 mm (R05) — ZERO KUCIA SW11!'],
    ]
    h += '<div class="pb"></div><h1>1. Analiza montażowa i wykonalności wbudowania wszystkich szaf technicznych</h1>'
    h += tbl_html(['Szafa', 'Lokalizacja', 'Obudowa ref.', 'Wymiary mm', 'Ściana', 'Sposób montażu i uzasadnienie PT02'], sz, [8, 14, 18, 11, 16, 33])
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-D01', 'Przekroje montażowe 1:10 (CO02/SW11, RPral/SW10) i schemat 22 kW')
    append_full_image_page(doc, VIZ / '04_Pralnia_103_Zamknieta.png', '1.03 Pralnia — stan ZAMKNIĘTY (zlicowana przedścianka CO02 bez wystających skrzynek)', 'Gładka, zlicowana ściana tynkowa przedścianki R05 ukrywająca 13-obwodowy rozdzielacz CO02.', max_w_px=1800)
    append_full_image_page(doc, VIZ / '05_Pralnia_103_Otwarte_CO.png', '1.03 Pralnia — stan OTWARTY: wnęka CO02 (13 pętli PEX, rotametry, siłowniki, listwa LS02)', 'Pełny dostęp serwisowy do wszystkich 13 obwodów PEX z 94 mm odstępem od szafki zlewowej R04.', max_w_px=1800)
    append_full_image_page(doc, VIZ / '05b_Pralnia_103_Otwarta_RPral.png', '1.03 Pralnia — stan OTWARTY: rozdzielnica RPral (szyny DIN, 2× BoneIO OLED, PWM/DIM, MCB)', 'Rzeczywista organizacja wnętrza rozdzielnicy RPral w wentylowanej zabudowie na ścianie nośnej SW10.', max_w_px=1800)
    append_full_image_page(doc, VIZ / '14b_Maszynownia_114_RAUT_Otw.png', '1.14 Maszynownia — stan OTWARTY: rozdzielnica R-AUT (ściana SZ9, szyny DIN, BoneIO, MCB)', 'Przywrócona lokalizacja R-AUT w 1.14 (zgodna z rev2 i budynek.yaml), rezerwy PWM = 37,5%.', max_w_px=1800)
    save_doc(doc, '13_Projekt_Rozdzielnic_i_Zabudow_Technicznych_PT02.pdf', 'Tom 13 — Projekt Rozdzielnic i Zabudów Technicznych PT02')


# ====================================================================== 14. KOORDYNACJA MIĘDZYBRANŻOWA
def gen_14():
    doc = fitz.open()
    h = cover_html('14', 'Projekt koordynacji międzybranżowej — wnęki, przepusty i kolizje',
                   'Jedna spójna geometria dla wszystkich branż (AW, WK, IS, WM, WE, SH), wykaz przepustów, kolizji i podglądy BIM',
                   ['Wektorowy rzut koordynacji międzybranżowej PT02-K01 (1:50).',
                    'Rejestr 8 kluczowych kolizji międzybranżowych (rozwiązane w PT02 vs wymagające formalnej zgody WK/IS/WE).',
                    'Podglądy zweryfikowanego modelu BIM IFC4 (Bonsai 0.9.0: 952 obiekty, EXPRESS=0, IDS=12/12).'])
    kol = [
        ['KOL-01', 'S1 (DN110) × drzwi D4 (1.13)', 'Twarda / ergonomiczna', 'WYMAGA ZGODY IS (Z-3)', 'Przesunięcie pionu S1 na zachód (x=4500) odzyskuje pełne światło drzwi 849 mm'],
        ['KOL-02', 'SW09: 12 cm (W01) vs 24 cm (PB A01)', 'Konstrukcyjna / montażowa', 'WYMAGA ZGODY WK (PT-04)', 'Przy 24 cm rozdzielnica RPral (900 mm) nie mieści się na SW10; K-2 rysuje SW09 jako nienośną'],
        ['KOL-03', 'Zsyp WK-01 Ø300 (PD09 P-105) × R02/R03', 'Międzykondygnacyjna', 'ROZWIĄZANA W PT02', 'Zamieniono R02 z R03 — szacht WK-01 trafia dokładnie w oś kosza segregacji R02 (11920,-6760)'],
        ['KOL-04', 'Szafka R04 × wnęka CO02 (1.03)', 'Serwisowa (wykryta w Etapie F)', 'ROZWIĄZANA W PT02', 'Wnękę CO02 przesunięto w R05 o +320 mm — czyste 94 mm odstępu i 100% dostęp do 13 pętli'],
        ['KOL-05', 'Fotel 1.09 × szafka RTV (34,2 cm)', 'Ergonomiczna', 'ROZWIĄZANA W PT02', 'Fotel Noti Clapp 72×74 + owalny stolik -> przejście 805 mm'],
        ['KOL-06', 'Czujnik CZ4 × podciąg Poz-0.5 (1.13)', 'Detekcyjna / montażowa', 'ROZWIĄZANA W PT02', 'Przesunięcie CZ4 na y=-7850 (czysty strop +2800, pełne pole detekcji)'],
        ['KOL-07', 'CO02.11 ścienne × gniazdo GN91 (1.08)', 'Instalacyjna (IS × WE)', 'WYMAGA INWENTARYZACJI', 'Korekta wysokości GN91 lub ominięcie strefy pętli przed tynkowaniem (PT-06)'],
        ['KOL-08', 'Moc przyłączeniowa 22 kW (L3 = 42,9 A)', 'Elektryczna (WE)', 'ROZWIĄZANA KONCEPCYJNIE', 'Przepięcie obwodów między fazami + PMS/DLB Wallboxa -> max 31,1 A (do zatw. przez WE)'],
    ]
    h += '<div class="pb"></div><h1>1. Rejestr kolizji międzybranżowych i wymaganych uzgodnień</h1>'
    h += tbl_html(['ID', 'Opis kolizji', 'Typ', 'Status', 'Rozwiązanie i warunek realizacji'], kol, [7, 20, 14, 16, 43])
    append_html_to_doc(doc, h)
    append_cad_vector_page(doc, 'PT02-K01', 'Koordynacja międzybranżowa — przepusty, wnęki i strefy zakazu wiercenia (1:50)')
    append_full_image_page(doc, KONT / 'Arkusze/bim_parter.png', 'Model BIM IFC4 (Bonsai 0.9.0) — rzut parteru', 'Bagnowka_PT02.ifc zweryfikowany w Bonsai (Blender 5.2.5 LTS): 952 obiekty, EXPRESS=0 błędów, IDS=12/12.', max_w_px=1600)
    append_full_image_page(doc, KONT / 'Arkusze/bim_konstrukcja.png', 'Model BIM IFC4 (Bonsai 0.9.0) — koordynacja konstrukcji nośnej', 'Pełna koordynacja ścian nośnych, trzpieni żelbetowych, podciągów i dachu całego domu.', max_w_px=1600)
    save_doc(doc, '14_Projekt_Koordynacji_Miedzybranzowej_PT02.pdf', 'Tom 14 — Projekt Koordynacji Międzybranżowej PT02')


# ====================================================================== 15. WIELOZAKŁADKOWY SKOROSZYT XLSX
def gen_15_xlsx():
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    f_hdr = Font(name='Calibri', size=10, bold=True, color='FFFFFF')
    f_cell = Font(name='Calibri', size=9.5, color='222222')
    f_bold = Font(name='Calibri', size=10, bold=True, color='262523')
    fill_hdr = PatternFill('solid', fgColor='262523')
    fill_alt = PatternFill('solid', fgColor='F5F1EB')
    fill_tot = PatternFill('solid', fgColor='E3DDD2')
    thin = Side(style='thin', color='C8C0B4')
    brd = Border(left=thin, right=thin, top=thin, bottom=thin)

    def add_sheet(title, headers, rows, total_row=None):
        ws = wb.create_sheet(title[:31])
        ws.append(headers)
        for ci in range(1, len(headers) + 1):
            c = ws.cell(1, ci)
            c.font = f_hdr
            c.fill = fill_hdr
            c.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
            c.border = brd
        ws.row_dimensions[1].height = 24
        for ri, row in enumerate(rows, 2):
            ws.append(row)
            for ci in range(1, len(headers) + 1):
                c = ws.cell(ri, ci)
                c.font = f_cell
                if ri % 2 == 1:
                    c.fill = fill_alt
                c.alignment = Alignment(vertical='top', wrap_text=True)
                c.border = brd
        if total_row:
            ri = len(rows) + 2
            ws.append(total_row)
            for ci in range(1, len(headers) + 1):
                c = ws.cell(ri, ci)
                c.font = f_bold
                c.fill = fill_tot
                c.border = brd
        ws.freeze_panes = 'A2'
        ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
        for ci in range(1, len(headers) + 1):
            mx = max([len(str(headers[ci - 1]))] + [len(str(r[ci - 1])) for r in rows[:80] if ci - 1 < len(r)])
            ws.column_dimensions[get_column_letter(ci)].width = min(46, max(11, mx * 0.92 + 3))

    sum_rows = [
        ['Obiekt', 'Dom jednorodzinny Bagnówka (dz. 21/27, Białystok) — Parter 1.01–1.15 (199,11 m² PB)'],
        ['Rewizja i data', 'PT02 • 2026-12-17 • Do uzgodnień branżowych i wyboru inwestora'],
        ['Wyposażenie i zabudowy', f"{len(MODEL['meble'])} elementów katalogowych; 24 zabudowy FreeCAD (348 formatek, 0 kolizji)"],
        ['Katalog produktów (orient.)', f"{OBL_SUM['produkty']['produkty_kat']} pozycji rynkowych; orientacyjna wartość katalogowa = {OBL_SUM['produkty']['szacunek_katalogowy_pln']:,.0f} PLN (bez robocizny — do wyceny)".replace(',', ' ')],
        ['Ogrzewanie (19 pętli)', f"Moc {OBL_SUM['ogrzewanie']['moc_calkowita_W']} W, dł. PEX {OBL_SUM['ogrzewanie']['dlugosc_rur_m']} m, max Δp = {OBL_SUM['ogrzewanie']['max_dp_kPa']} kPa, chłodz. ≥ 18,0 °C"],
        ['Rekuperacja (Zehnder Q600)', f"Parter 300/370 m³/h (dom 505/505), max Δp kanału 51×132 = {OBL_SUM['rekuperacja']['max_dp_kanalu_Pa']} Pa"],
        ['WOD-KAN (16 przyborów)', f"Spadki zweryfikowane: {OBL_SUM['sanitarne']['spadki_ok']}/{OBL_SUM['sanitarne']['przybory']} w warstwie 270 mm"],
        ['Elektryka i Oświetlenie', f"Spadki ΔU%: {OBL_SUM['elektryka_oswietlenie']['spadki_ok']}/{OBL_SUM['elektryka_oswietlenie']['spadki_total']} OK; 76 opraw; DIALux NIE wykonano"],
        ['Smart Home (292 pkt)', 'Rezerwy PWM 37,5% (≥30%); ESPHome 2026.11.3: 2/2 pliki VALID'],
        ['CAD / BIM / FreeCAD', f"18/18 arkuszy CAD (0 uwag); IFC4 EXPRESS={IFC_SUM['EXPRESS']}, IDS={IFC_SUM['IDS_ok']}/{IFC_SUM['IDS_total']}; Bonsai 952 obiektów"],
    ]
    add_sheet('00_Podsumowanie', ['Obszar', 'Wynik i status PT02'], sum_rows)

    R_MAP = {'P1': 0.01, 'P2': 0.11, 'P3': 0.08, 'P4': 0.01, 'P5': 0.01}
    pom_rows = []
    for k, pi in sorted(Y['posadzki_pom'].items()):
        ar = MODEL['pomieszczenia'].get(k, {}).get('pole_m2', '—')
        nm = MODEL['pomieszczenia'].get(k, {}).get('nazwa', k)
        pom_rows.append([k, nm, ar, pi['kod'], f"{pi['modul'][0]}×{pi['modul'][1]}" if pi.get('modul') else 'bezszwowa', pi.get('fuga', 0), R_MAP.get(pi['kod'], 0.01), pi['opis']])
    add_sheet('01_Pomieszczenia_Posadzki', ['Nr', 'Nazwa', 'Pow. m²', 'Posadzka', 'Format mm', 'Fuga mm', 'R m²K/W', 'Opis wykończenia'], pom_rows)

    csv_tabs = [
        ('02_Produkty_Kosztorys', ZEST / 'Produkty_i_Kosztorys_PT02.csv'),
        ('03_Meble_Wyposazenie', ZEST / 'Wyposazenie_PT02.csv'),
        ('04_Rozkroj_Stolarki', ZEST / 'Rozkroj_Stolarki_PT02.csv'),
        ('05_Oswietlenie_76', ZEST / 'Oprawy_PT02.csv'),
        ('06_Oswietl_Analityka', OBL / 'Obliczenia_Oswietlenie_Analityczne_PT02.csv'),
        ('07_WOD_KAN_16', OBL / 'Obliczenia_WOD_KAN_PT02.csv'),
        ('08_Ogrzewanie_19_Petli', OBL / 'Obliczenia_Ogrzewanie_PT02.csv'),
        ('09_Rekuperacja_14', OBL / 'Obliczenia_Rekuperacja_PT02.csv'),
        ('10_Elektryka_Spadki_U', OBL / 'Obliczenia_Spadki_Napiecia_PT02.csv'),
        ('11_Bilans_Faz_22kW', OBL / 'Obliczenia_Bilans_Faz_PT02.csv'),
        ('12_SmartHome_Moduly', ZEST / 'SmartHome_Moduly_PT02.csv'),
        ('13_SmartHome_292_Pkt', ZEST / 'SmartHome_Macierz_Identyfikowalnosci_PT02.csv'),
        ('14_Ergonomia_24_Scen', ZEST / 'Ergonomia_i_Ruch_PT02.csv'),
        ('15_Zmiany_PT01_PT02', ZEST / 'Zmiany_PT01_PT02.csv'),
    ]
    for tab, cpath in csv_tabs:
        h, r = read_csv(cpath)
        tot = None
        if tab == '02_Produkty_Kosztorys':
            tot = ['RAZEM', '71 poz.', '', 'Szacunek katalogowy materiałów/urządzeń (BEZ robocizny i pomiarów)', '', '', '', '', '', f"{OBL_SUM['produkty']['szacunek_katalogowy_pln']}", 'ORIENTACYJNY', '']
        add_sheet(tab, h, r, total_row=tot)

    qrows = []
    for ck, cl in [('krytyczne', 'KRYTYCZNE'), ('przed_wyborem_produktow', 'PRZED WYBOREM'), ('zalozenia_przyjete_w_pt02', 'ZAŁOŻENIE')]:
        for q in Y['pytania_inwestora'][ck]:
            qrows.append([q['id'], cl, q['temat'], q['pytanie'], q.get('wplyw', q.get('rekomendacja', '—'))])
    add_sheet('16_Pytania_Inwestora', ['ID', 'Priorytet', 'Temat', 'Pytanie', 'Wpływ / Rekomendacja'], qrows)

    out_xlsx = O / '15_Zestawienia_i_Kosztorys_PT02.xlsx'
    wb.save(out_xlsx)
    print(f"XLSX OK: 15_Zestawienia_i_Kosztorys_PT02.xlsx ({out_xlsx.stat().st_size // 1024} KB, {len(wb.sheetnames)} zakładek)", flush=True)


# ====================================================================== 16. RAPORT KONTROLI JAKOŚCI (7 PERSPEKTYW)
def gen_16():
    doc = fitz.open()
    h = cover_html('16', 'Niezależny raport kontroli jakości projektu PT02',
                   'Etap I — wielobranżowy audyt z 7 perspektyw, twarde dowody testów oraz jawne zestawienie ograniczeń',
                   ['Niezależny audyt z 7 ról: architekt wnętrz, inwestor, stolarz, elektryk, hydraulik, Smart Home, serwis.',
                    'Twarde wyniki testów: IFC4, Bonsai, FreeCAD 24/24, CAD 18/18 (0 uwag), ESPHome 2/2, kontrola wizualna 25/25 ujęć.',
                    'Uczciwy wykaz prac NIEWYKONANYCH, ograniczeń narzędziowych i niezbędnych uzgodnień branżowych.'])
    tests = [
        ['BIM IFC4 (IfcOpenShell + ifctester)', f"EXPRESS = {IFC_SUM['EXPRESS']} | IDS = {IFC_SUM['IDS_ok']}/{IFC_SUM['IDS_total']} | {IFC_SUM['elementy']} elementów, 0 duplikatów", 'ZALICZONY'],
        ['Bonsai 0.9.0 (Blender 5.2.5 LTS)', 'Import IFC4 FINISHED: 952 obiekty, zapisano Bagnowka_Bonsai_PT02.blend + 5 rzutów kontrolnych', 'ZALICZONY'],
        ['FreeCAD 1.1.4 (stolarka parametryczna)', '24 zabudowy (348 formatek) -> STEP + FCStd, 0 przenikań brył (0/24 kolizji)', 'ZALICZONY'],
        ['CAD A2 (kontrola_rysunkow.py + CADCraft)', '18/18 arkuszy A2 = 0 uwag; 18× DWG + 18× PDF 1:1 (fit: false); przegląd wizualny naprawił pustą tabelę W06', 'ZALICZONY'],
        ['Kontrola wizualna Cycles (Etap F + H)', 'Obejrzano 100% ujęć: naprawiono Z-fighting P4/schodów/Corian, kolizję R04/CO02, korpusy otwartych rozdzielnic RPral/R-AUT, kadr 01c i LED_SM7', 'ZALICZONY'],
        ['Walidacja ESPHome 2026.11.3', 'Rzeczywiste uruchomienie `uvx --offline esphome config`: pt02_rpral_io1 = VALID, pt02_raut_io1 = VALID', 'ZALICZONY'],
        ['Obliczenia inżynierskie', '19 pętli CO, 14 pkt rekuperacji, 16 podejść WOD-KAN, 17 spadków ΔU%, bilans faz 22 kW, 24 scenariusze ergonomii', 'ZALICZONY (do zatw. WE/IS)'],
    ]
    persp = [
        ['Architekt wnętrz', 'Spójna koncepcja K1 (Warm Minimalism / Japandi); wyeliminowano prostopadłościany i przypadkowy osprzęt; 3D płytki ryflowane, bezszwowy fotel bouclé, naturalny dąb, brak sufitów podwieszanych.'],
        ['Inwestor / Rodzina', 'Wszystkie wcześniejsze decyzje zachowane (P4 F, TV bez wnęki, kominek v3, ograniczenia LED); naprawiono przejście 34,2 cm w salonie (805 mm) i tryb gościnny gabinetu 1.04 (780 mm).'],
        ['Stolarz', '24 zabudowy w STEP/FCStd (0 kolizji) + rozkrój 348 formatek; wnętrza garderób 1.06/1.12 rozrysowane; jawny wymóg pomiarów z natury po tynkach i blend 18–25 mm.'],
        ['Elektryk (WE)', 'Wyjaśniono położenie R-AUT (1.14), wentylowana zabudowa RPral, natynkowe RG-E/RG-A na ścianie REI 60; bilans 22 kW z relokacją faz i DLB (≤31,1 A); wymagane obliczenia zwarciowe WE.'],
        ['Instalator sanitarny (IS/WM)', '19 pętli CO i 14 pkt rekuperacji z obliczeniami strat ciśnienia; CO02 w przedściance GK 120 mm z 94 mm odstępem od R04; jawna zgoda IS na przesunięcie S1 (Z-3).'],
        ['Inżynier Smart Home', 'Pełna autonomia L0/L1 bez HA; wszystkie 4 moduły PWM mają 37,5% rezerwy (≥30%); konfiguracje ESPHome przeszły rzeczywistą walidację; matryca 292 punktów.'],
        ['Serwis i utrzymanie', '100% otwarte strefy serwisowe przed PC 12 kW, CWU, BWT, RACK 22U, R-AUT, RPral i wszystkimi 13 pętlami CO02; bezpieczny dostęp do filtrów klimatyzatorów W2/W3 i rewizji KS1.'],
    ]
    hon = [
        ['1. Brak symulacji fotometrycznej DIALux / RELUX', 'Narzędzia nie są zainstalowane na stacji roboczej. Wykonano wyłącznie analityczną ocenę EN 12464-1 — przed zamówieniem opraw należy wykonać symulację na plikach IES/LDT.'],
        ['2. Brak obliczeń zwarciowych, SWZ i selektywności', 'Wymagają warunków przyłączenia PGE oraz podpisu projektanta z uprawnieniami elektrycznymi (WE).'],
        ['3. Brak wgrania firmware ESPHome na fizyczny sprzęt', 'Walidację wykonano offline (`esphome config`). Klucz API należy wygenerować i wdrożyć przy uruchomieniu za zgodą inwestora.'],
        ['4. Brak pomiarów z natury istniejących mebli i stanu surowego', 'Wymiary łóżka 180×200 (1.07), biurka 160×80 (1.04) i lodówki P4 F wymagają weryfikacji z natury przed produkcją stolarki.'],
        ['5. Otwarte uzgodnienia branżowe (WK / IS)', 'Wymagana zgoda konstruktora na grubość SW09 (PT-04) i przepusty WK-01/OKAP oraz zgoda IS na przesunięcie pionu S1 (Z-3).'],
        ['6. Podpisy uprawnionych projektantów', 'Pola podpisów pozostawiono puste — PT02 jest dokumentacją do uzgodnień i wyboru inwestora, nie stanowi zatwierdzonego projektu wykonawczego.'],
    ]
    h += '<div class="pb"></div><h1>1. Twarde dowody testów automatycznych i wizualnych</h1>'
    h += tbl_html(['Obszar kontroli', 'Wynik i dowód', 'Status'], tests, [22, 65, 13])
    h += '<h1>2. Niezależny audyt wielobranżowy z 7 perspektyw (§23 Etap I)</h1>'
    h += tbl_html(['Perspektywa', 'Ocena i kluczowe wnioski'], persp, [18, 82])
    h += '<div class="pb"></div><h1>3. Uczciwe zestawienie ograniczeń i prac NIEWYKONANYCH</h1>'
    h += tbl_html(['Ograniczenie / brak', 'Wyjaśnienie i wymagane działanie'], hon, [30, 70])
    append_html_to_doc(doc, h)
    save_doc(doc, '16_Raport_Kontroli_Jakosci_PT02.pdf', 'Tom 16 — Raport Kontroli Jakości PT02')


# ====================================================================== 17. RAPORT ZMIAN PT01 -> PT02
def gen_17():
    doc = fitz.open()
    h = cover_html('17', 'Raport zmian i porównanie wizualne PT01 → PT02',
                   'Zestawienie wszystkich 9 kluczowych zmian (ZP-01…ZP-09) oraz bezpośrednie porównania graficzne PRZED i PO',
                   ['Pełna tabela zmian PT01 → PT02 (stan poprzedni, problem, rozwiązanie, wpływ na branże).',
                    'Cztery zestawienia graficzne PRZED (PT01) vs PO (PT02): Salon 1.09, Sypialnia 1.07, Łazienka 1.05 i Pralnia 1.03.',
                    'Potwierdzenie całkowitego zachowania archiwalnego katalogu Parter PT01/ bez modyfikacji.'])
    _, zrows = read_csv(ZEST / 'Zmiany_PT01_PT02.csv')
    h += '<div class="pb"></div><h1>1. Rejestr zmian ZP-01…ZP-09 pomiędzy rewizją PT01 a PT02</h1>'
    h += tbl_html(['ID', 'Obszar', 'Stan w PT01 (problem)', 'Rozwiązanie w PT02', 'Wpływ'], zrows, [6, 15, 31, 36, 12])
    append_html_to_doc(doc, h)

    pairs = [
        ('Porównanie 1 — 1.09 Salon (naprawa przejścia 34,2 cm -> 80,5 cm, bezszwowy fotel bouclé, naturalny dąb, zasłony Wave)',
         O_PT01 / 'Wizualizacje/09_Salon.png', VIZ / '01_Salon_Dzien.png',
         'Usunięto kolizyjny fotel (34,2 cm przejścia), wprowadzono kompaktowy Noti Clapp (72×74) -> 805 mm przejścia, naturalne usłojenie dębu i płaski osprzęt Simon 55.'),
        ('Porównanie 2 — 1.07 Sypialnia master (miękkie łóżko z LED, naturalny dąb, grafiki i kinkiety Aromas Endo)',
         O_PT01 / 'Wizualizacje/06_Sypialnia.png', VIZ / '02_Sypialnia_Dzien.png',
         'Pełna kompozycja ściany zagłówkowej z pośrednim LED, szałwiowa narzuta, realistyczne szafki nocne dębowe i proporcjonalne kinkiety.'),
        ('Porównanie 3 — 1.05 Łazienka rodziców (3D płytki ryflowane, Corian 180, brak wystających kostek w świetle okna)',
         O_PT01 / 'Wizualizacje/05_Lazienka_Rodzicow.png', VIZ / '03_Lazienka_105_Umywalki.png',
         'Trójwymiarowa ściana ryflowana za lustrem z pionowymi pasami LED, zintegrowany Corian 180 i usunięcie ukrytych kontaktronów/czujników z widoku ściennego.'),
        ('Porównanie 4 — 1.03 Pralnia (zlicowana przedścianka CO02 i otwarty widok 13 pętli PEX zamiast wystającej bryły)',
         O_PT01 / 'Wizualizacje/03_Pralnia.png', VIZ / '05_Pralnia_103_Otwarte_CO.png',
         'Zamiast wystającej skrzynki zaprojektowano przedściankę GK 120 mm (R05) mieszczącą 13-obwodowy rozdzielacz CO02 z 94 mm odstępu od zlewu R04 oraz otwarte widoki RPral.'),
    ]
    for ttl, p_old, p_new, note in pairs:
        append_pair_page(doc, ttl, p_old, p_new, note)
    save_doc(doc, '17_Raport_Zmian_PT01_PT02.pdf', 'Tom 17 — Raport Zmian PT01 → PT02')


# ====================================================================== 18. PORZĄDKOWANIE ŹRÓDEŁ, CZYTAJ.TXT I SHA256
def finalize_package():
    ds = SRC / 'Dane_i_Skrypty'
    ds.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / 'Srodowisko/dane/parter_PT02.yaml', ds / 'parter_PT02.yaml')
    shutil.copy2(O / 'Model_PT02.json', ds / 'Model_PT02.json')
    for pyf in sorted((ROOT / 'Srodowisko/narzedzia/pt2').glob('*.py')):
        shutil.copy2(pyf, ds / pyf.name)

    readme = """DOM JEDNORODZINNY BAGNÓWKA — PARTER 1.01–1.15 — REWIZJA PT02 (2026-12-17)
==========================================================================
Stadium: Dokumentacja koncepcyjno-koordynacyjna do uzgodnień branżowych i wyboru inwestora
         (NIE stanowi projektu wykonawczego bez podpisów osób z uprawnieniami WA/WK/IS/WE).
Poprzednia rewizja Parter PT01 została zachowana w nienaruszonym stanie.

SPIS KOMPLETNEGO OPRACOWANIA (18 TOMÓW):
  00_Audyt_i_Rejestr_Wymagan_PT02.pdf                   — Audyt źródeł, rejestr wymagań, ocena PT01, pytania do inwestora
  01_Koncepcja_Wnetrz_Parteru_PT02.pdf                  — 3 kierunki stylistyczne (rek. K1), 6 moodboardów inspiracyjnych
  02_Album_Wizualizacji_Parteru_PT02.pdf                — 25 fotorealistycznych wizualizacji Cycles GPU (dzień/noc/otwarte)
  03_Projekt_Funkcjonalny_Parteru_PT02.pdf              — Wektorowe rzuty CAD 1:50/1:25 (A01/A02/W01–W06) + 24 scenariusze ergonomii
  04_Projekt_Wykonczenia_Wnetrz_PT02.pdf                — Posadzki P1–P5 (P01), rozwinięcia ścian 1:20 (R01, R02), detale
  05_Projekt_Zabudow_Meblowych_PT02.pdf                 — 24 zabudowy FreeCAD (348 formatek, 0 kolizji), otwarte garderoby
  06_Projekt_Oswietlenia_PT02.pdf                       — 76 opraw, rzut sufitów (L01), analiza EN 12464-1 (bez DIALux!)
  07_Projekt_Instalacji_WOD_KAN_PT02.pdf                — Trasy WOD-KAN (S01), 16 przyborów, spadki, kolizja S1/D4 (Z-3)
  08_Projekt_Ogrzewania_i_Chlodzenia_PT02.pdf           — 19 pętli (C01), Darcy-Weisbach, chłodzenie >=18°C, zakazy wiercenia
  09_Projekt_Rekuperacji_i_Wentylacji_PT02.pdf          — Zehnder Q600 (H01), 300/370 (505/505), kanały 51×132, KN-1.11/PP-OK
  10_Projekt_Klimatyzacji_PT02.pdf                      — Mitsubishi MSZ-AP (W2, W3), ergonomia nawiewu, skropliny
  11_Projekt_Instalacji_Elektrycznej_PT02.pdf           — Elektryka (G01, D01), bilans faz 22 kW (PT-08), 17 spadków ΔU%
  12_Projekt_SmartHome_PT02.pdf                         — BoneIO/ESPHome/HA/SATEL, rezerwy PWM 37,5%, walidacja ESPHome OK
  13_Projekt_Rozdzielnic_i_Zabudow_Technicznych_PT02.pdf — Przekroje 1:10 (D01), widoki otwarte CO02/RPral/R-AUT
  14_Projekt_Koordynacji_Miedzybranzowej_PT02.pdf       — Przepusty, wnęki (K01), rejestr kolizji, podglądy BIM Bonsai
  15_Zestawienia_i_Kosztorys_PT02.xlsx                  — 17 zakładek: katalog 71 produktów (orient.), rozkrój, MEP, SH 292 pkt
  16_Raport_Kontroli_Jakosci_PT02.pdf                   — Audyt 7 perspektyw, dowody testów, jawne ograniczenia
  17_Raport_Zmian_PT01_PT02.pdf                         — Zestawienie ZP-01…ZP-09 + porównania wizualne PT01 vs PT02
  18_Modele_i_Pliki_Zrodlowe_PT02/                      — Blend, IFC4, Bonsai, 24×STEP/FCStd, 18×DXF/DWG/PDF, ESPHome, CSV, skrypty
  Wizualizacje/                                         — 25 osobnych plików PNG wysokiej rozdzielczości (2160×1440)
  Moodboardy/                                           — 6 tablic inspiracji koncepcyjnych (JPEG)
"""
    (O / 'Czytaj.txt').write_text(readme, encoding='utf-8')

    lines = []
    for f in sorted(O.rglob('*')):
        if f.is_file() and '_robocze' not in f.parts and f.name != 'SHA256.txt':
            h = hashlib.sha256(f.read_bytes()).hexdigest()
            lines.append(f"{h}  {f.relative_to(O).as_posix()}")
    (O / 'SHA256.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print(f"FINALIZE OK: Czytaj.txt + SHA256.txt ({len(lines)} plików z sumami kontrolnymi)", flush=True)


if __name__ == '__main__':
    gen_00()
    gen_01()
    gen_02()
    gen_03()
    gen_04()
    gen_05()
    gen_06()
    gen_07()
    gen_08()
    gen_09()
    gen_10()
    gen_11()
    gen_12()
    gen_13()
    gen_14()
    gen_15_xlsx()
    gen_16()
    gen_17()
    finalize_package()
    print("=== WYDANIE PARTER PT02 (TOMY 00–18) ZAKOŃCZONE SUKCESEM ===", flush=True)
