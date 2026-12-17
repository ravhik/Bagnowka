# -*- coding: utf-8 -*-
"""Raport z przygotowania środowiska i pilotażu → Raport_pilotaz_P0.pdf (przez Edge w trybie bez okna). Liczby czytane z plików wynikowych ostatniej przebudowy."""
import base64
import csv
import html
import io
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pymupdf
import yaml
from PIL import Image

from bagnowka import sciezki as S

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
P = S.PROJEKT
e = html.escape
czyt = lambda p: list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=";"))


def md(t):
    """Odnośniki [tekst](adres), **pogrubienie** i `kod` w zwykłym tekście."""
    t = e(str(t), quote=False)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t))


def tab(nag, wi, szer=None, klasa=""):
    k = "".join(f'<col style="width:{w}%">' for w in szer) if szer else ""
    return f'<table class="{klasa}"><colgroup>{k}</colgroup><thead><tr>' + "".join(f"<th>{md(n)}</th>" for n in nag) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(f"<td>{md(c)}</td>" for c in w) + "</tr>" for w in wi) + "</tbody></table>"


def obraz(im, w, q=82):
    im = im.convert("RGB")
    im.thumbnail((w, 10000), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=q)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


def pdf(nr, dpi=110, klip=None):
    s = pymupdf.open(S.WYJ["pdf"] / f"{nr}.pdf")[0]
    k = 72 / 25.4
    x = s.get_pixmap(dpi=dpi, clip=pymupdf.Rect(*[v * k for v in klip]) if klip else None)
    return Image.frombytes("RGB", (x.width, x.height), x.samples)


fig = lambda src, pod, kl="": f'<figure class="{kl}"><img src="{src}"><figcaption>{md(pod)}</figcaption></figure>'


def main():
    t = czyt(S.WYJ["qa"] / "wyniki_testow.csv")
    sp = czyt(S.WYJ["qa"] / "spojnosc.csv")
    au = czyt(S.WYJ["qa"] / "automatyka.csv")
    ko = czyt(S.WYJ["qa"] / "kontrola_koordynacyjna.csv")
    ry = czyt(S.WYJ["qa"] / "kontrola_rysunkow.csv")
    kat = yaml.safe_load((S.BIBL / "katalog.yaml").read_text(encoding="utf-8"))
    pr = yaml.safe_load((S.DANE / "projekt.yaml").read_text(encoding="utf-8"))
    rej = pr["rejestr_zmian"]
    wer = {k: sum(v["wer"] == k for v in kat.values()) for k in ("producent", "handlowe", "projekt", "referencyjne")}
    fc = json.loads((S.WYJ["stol"] / "freecad_kontrola.json").read_text(encoding="utf-8"))
    uw = [q for q in ko if q["wynik"] == "UWAGA"]
    bl = sum(q["wynik"] == "BŁĄD" for q in ko)
    skl = []
    for f in sorted((P / ".claude" / "skills").glob("*/SKILL.md")):
        op = re.search(r"description: (.+)", f.read_text(encoding="utf-8"))[1]
        skl.append([f"`{f.parent.name}`", op.split(" — ", 1)[-1].split(". ")[0].rstrip(".") + ".", ", ".join(x.name for x in sorted(f.parent.glob("scripts/*.py"))) or "wspólne w `narzedzia/`", ", ".join(x.name for x in sorted(f.parent.glob("references/*.md")))])
    H = []
    a = H.append
    a("<h1>Środowisko projektowe Bagnówka i pilotaż strefy dziennej</h1>")
    a(f"<p class='sub'>Raport dla inwestora · rewizja {pr['projekt']['rewizja']} · {pr['projekt']['data']} · pomieszczenia 1.09 salon, 1.10 jadalnia, 1.11 kuchnia, 1.13 spiżarnia</p>")
    a(f"<p class='lead'>Środowisko działa i pilotaż jest gotowy do oceny. Z jednego zestawu danych powstaje 10 rysunków, model IFC, 11 wizualizacji, zestawienia, pliki dla stolarza i konfiguracja automatyki; pełna przebudowa ma {sum(x['Wynik'] == 'OK' for x in t)} z {len(t)} kroków z wynikiem OK. "
      f"Przy okazji wyszło {len(rej)} rozbieżności w dotychczasowych projektach: {sum(r['status'] == 'wprowadzone' for r in rej)} poprawiono w pilotażu, {sum(r['status'] != 'wprowadzone' for r in rej)} czeka na decyzję. Dokumentacji całego domu nie ruszałem.</p>")
    a("<h2>1. Czego potrzebuję od inwestora</h2>")
    a(tab(["", "Decyzja", "Rekomendacja", "Dlaczego teraz"], [
        ["1", "**Ocena pilotażu**: rysunki, wizualizacje, sposób opisu", "obejrzeć komplet `PDF/Pilotaz_strefa_dzienna_P0.pdf` i rendery; uwagi nanieść przed migracją reszty domu", "od akceptacji zależy rozpoczęcie przebudowy dokumentacji całego domu"],
        ["2", "**Moduły boneIO 24×16 A** (P-19)", "zastąpić modelem ESP 32x10A; wyjścia powyżej 10 A (gniazda ogrodowe, maty grzejne) przez styczniki", "producent wycofał model z rev2 ze sprzedaży; dotyczy 10 modułów w czterech rozdzielnicach"],
        ["3", "**Data wniosku o pozwolenie na budowę**", "podać datę; jeśli przed 1.12.2026 — stosuje się warunki techniczne z 2002 r.", "od daty zależy wersja przepisów; pilotaż spełnia obie w sprawdzonym zakresie"],
        ["4", "**Schody nad narożem spiżarni** (P-18)", "konstruktor potwierdza spód biegu i otwór w stropie", "bieg obniża naroże do ok. 2,4 m; w dotychczasowych projektach niezauważone"],
        ["5", "**Przesuwne skrzydło okna tarasowego O6** (P-12)", "zachodnie", "wyjście na taras prowadzi między hokerami a stołem; za krzesłami zostaje 61 cm"],
        ["6", "**Bateria BLANCO i filtr Aquaphor** (P-09)", "wybrać jeden system: bateria z osobnym kranikiem albo filtr BLANCO", "producent dopuszcza tę baterię tylko z własną filtracją"],
        ["7", "**Centrala Zehnder Q600** (P-10)", "powiększyć miejsce z 57 × 44 do 72,5 × 57 cm przy rewizji projektu sanitarnego", "urządzenie nie mieści się w rezerwie"],
        ["8", "**Czujnik wiatru WS02** (P-23)", "styk NC zamiast NO", "przerwany przewód zostawi żaluzje bez ochrony i nikt tego nie zauważy"]], [4, 28, 36, 32]))
    a("<h2>2. Narzędzia</h2><p>Najpierw sprawdziłem, co już jest. Doinstalowałem tylko to, czego brakowało; każde narzędzie przeszło test na kopii lub danych próbnych, zanim użyłem go w projekcie.</p>")
    a(tab(["Narzędzie", "Wersja", "Rola", "Test i wynik"], [
        ["CADCraft MCP", "0.21.0 (było)", "DXF → DWG i PDF, przegląd rysunku", "arkusz próbny w układzie papieru: odcinek 5000 mm w skali 1:25 = 200,0 mm na PDF; polskie znaki, wymiary i atrybuty poprawne"],
        ["Blender", "5.2.5 LTS", "wizualizacje, silnik Bonsai", "suma kontrolna zgodna z opublikowaną; rendery na karcie graficznej (CUDA)"],
        ["Blender MCP (oficjalny, Blender Lab)", "1.0.3", "praca interaktywna z agentem", "pełna ścieżka klient → serwer → Blender: 26 narzędzi, kod wykonany, plik zapisany"],
        ["Bonsai BIM", "0.9.0", "niezależne wczytanie i przegląd IFC", "model wczytany, 171 z 171 elementów w tym samym miejscu (odchyłka ≤ 0,05 mm)"],
        ["IfcOpenShell, ifctester", "0.9.0", "budowa IFC4, reguły EXPRESS, wymagania IDS", "0 błędów schematu; 12 z 12 wymagań IDS"],
        ["FreeCAD", "1.1.4 (było)", "bryły stolarki, STEP, kontrola przenikania", f"{sum(c['plyt'] for c in fc['ciagi'])} płyt w 5 ciągach; objętość w STEP równa objętości w modelu; 0 przenikań"],
        ["FreeCAD MCP Bridge", "0.1.30 (było)", "praca interaktywna w FreeCAD", "**nieprzetestowane** — wymaga tokenu i zgody użytkownika w oknie FreeCAD (rozdz. 8)"],
        ["ESPHome", "2026.11.3 (przez uvx)", "sprawdzenie konfiguracji automatyki", "4 z 4 konfiguracji poprawne i skompilowane do firmware"],
        ["Python 3.13", "ezdxf 1.4.5, shapely 2.2, trimesh 5.2, PyMuPDF 2.2, openpyxl 3.1 i in.", "generatory i kontrole", "wersje przypięte w `requirements.txt`, środowisko oddzielone od systemu"]], [20, 19, 25, 36]))
    a("<p><b>Świadomie nie instalowałem:</b> społecznościowego Blender MCP (wysyła telemetrię, dubluje oficjalny), drugiego serwera FreeCAD MCP (neka-nat — dubluje już zainstalowany Bridge), Blendera 5.3 (nowszy niż wspierany przez Bonsai), dodatkowych programów do obliczeń oświetlenia (bez wybranych opraw i plików LDT nie dałyby dokładniejszego wyniku).</p>")
    a("<h2>3. AGENTS.md i 14 skilli</h2><p>`AGENTS.md` w katalogu głównym opisuje źródło danych, dokumenty tylko do odczytu, narzędzia i warunek ukończenia pracy; `CLAUDE.md` odsyła do niego. Każdy skill ma dane wejściowe, procedurę, kryteria odbioru, dokumentację referencyjną i — tam, gdzie da się coś policzyć — skrypt.</p>".replace("`AGENTS.md`", "<code>AGENTS.md</code>").replace("`CLAUDE.md`", "<code>CLAUDE.md</code>"))
    a(tab(["Skill", "Zakres", "Skrypty własne", "Referencje"], skl, [24, 44, 17, 15]))
    a("<h2>4. Jedno źródło danych i biblioteka</h2>")
    a(f"<p>Nadrzędne są pliki <code>Srodowisko/dane/*.yaml</code> i katalog biblioteki. Rysunków, IFC i zestawień nie poprawia się ręcznie — zmienia się dane i uruchamia <code>buduj.py</code>. Biblioteka ma {len(kat)} obiektów; każdy ma rzut i widok (DXF), model 3D (GLB), metadane, źródło wymiarów strefę użytkową i strefę serwisową. Rzut i bryła powstają z jednego opisu kształtu, więc nie mogą się różnić.</p>")
    a(tab(["Pochodzenie wymiarów", "Obiektów", "Co to znaczy"], [["producent", wer["producent"], "karta lub strona producenta"], ["handlowe", wer["handlowe"], "dane sprzedawcy lub dokumentacja wtórna"], ["projekt", wer["projekt"], "wymiar ustalony w naszym projekcie (zabudowy, rozdzielnice)"], ["referencyjne", wer["referencyjne"], "produkt nie jest wybrany — typowy gabaryt, w zestawieniu tak oznaczony"]], [24, 12, 64]))
    a("<p>Szablony: rzut architektoniczny A1, instalacyjny A1 z biblioteką symboli, warsztatowy A1, schemat A2 — DXF i DWG, z warstwami, stylami, tabelką i rzutniami w skali.</p>")
    a("<h2>5. Wyniki testów</h2>")
    a(tab(["Krok", "Co sprawdza", "Wynik", "Czas"], [[x["Krok"], x["Co sprawdza"], x["Wynik"], x["Czas"]] for x in t], [24, 52, 12, 12]))
    a(f"<p><b>Koordynacja:</b> {len(ko)} sprawdzeń, {bl} błędów, {len(uw)} uwag. <b>Automatyka:</b> {len(au)} sprawdzeń, {sum(x['Wynik'] != 'OK' for x in au)} błędów. <b>Rysunki:</b> {sum(int(x['Wymiary']) for x in ry)} wymiarów i {sum(int(x['Napisy']) for x in ry)} napisów, {sum(int(x['Uwagi']) for x in ry)} uwag. <b>Test samych kontroli:</b> 12 celowo wstawionych błędów i 3 próby bez błędu — wszystkie rozpoznane.</p>")
    a("<h3>Zgodność wszystkich postaci projektu z danymi</h3>" + tab(["Porównanie", "Zakres", "Kryterium / wynik", "Ocena"], [[x["Porównanie"], x["Zakres"], x["Kryterium / wynik"], x["Wynik"]] for x in sp], [36, 22, 32, 10]))
    a("<h3>Uwagi przyjęte świadomie</h3>" + tab(["Miejsce", "Jest / zalecenie"], [[q["opis"], f"{q['wartosc']} / {q['wymog']}"] for q in uw], [60, 40]))
    a("<h2>6. Pilotaż — przykłady dokumentacji</h2>")
    a(tab(["Arkusz", "Treść", "Format, skala"], [["P-A-01", "Rzut: układ, wymiary, wykończenie", "A1, 1:25"], ["P-A-02", "Przekroje I–I i II–II", "A1, 1:25"], ["P-W-01", "Rozwinięcia ścian kuchni (5 widoków)", "A1, 1:20"], ["P-W-02", "Rozwinięcia salonu i spiżarni (5 widoków)", "A1, 1:25"], ["P-M-01", "Rysunek warsztatowy ciągu kuchennego KA z rozkrojem", "A1, 1:10 i 1:5"], ["P-O-01", "Oświetlenie: sufit, izoluksy, obliczenia, sceny", "A1, 1:25"],
                                                    ["P-E-01", "Gniazda, siła, sterowanie", "A1, 1:25"], ["P-E-02", "Schemat zasilania i sterowania", "A2"], ["P-T-01", "Teletechnika, SSWiN, automatyka", "A1, 1:25"], ["P-K-01", "Koordynacja międzybranżowa", "A1, 1:25"]], [14, 60, 26]))
    a("<div class='g2'>" + "".join(fig(obraz(pdf(n), 1500), o) for n, o in (("P-A-01", "P-A-01 — rzut strefy"), ("P-W-01", "P-W-01 — rozwinięcia kuchni"), ("P-M-01", "P-M-01 — rysunek warsztatowy"), ("P-O-01", "P-O-01 — oświetlenie"), ("P-E-01", "P-E-01 — instalacja elektryczna"), ("P-K-01", "P-K-01 — koordynacja"))) + "</div>")
    a(fig(obraz(pdf("P-W-01", 170, (22, 58, 300, 265)), 1700), "Fragment P-W-01 w druku 1:20: ciąg roboczy z osiami gniazd i podejść", "sz"))
    viz = S.WYJ["viz"]
    a("<div class='g2'>" + "".join(fig(obraz(Image.open(viz / f"{n}.jpg"), 1300), o) for n, o in (("V01", "V01 — kuchnia od jadalni"), ("V05", "V05 — jadalnia i schody"), ("V06", "V06 — kominek i ściana TV"), ("V02", "V02 — zlew w osi okna"), ("V08", "V08 — wieczór, scena Kolacja"), ("V10", "V10 — wieczór, scena Gotowanie"))) + "</div>")
    a("<p class='m'>W renderach wieczornych świecą wyłącznie oprawy z projektu, z poziomami ze scen. Ogród, niebo i sąsiednie zabudowania za oknami są poglądowe. Krzesła, lodówka, zlew, bateria i TV mają wymiary z kart producentów; sofa, fotel, stolik i hokery to obiekty referencyjne.</p>")
    a("<h2>7. Co pilotaż znalazł w dotychczasowych projektach</h2>")
    a(tab(["Nr", "Gdzie", "Było", "Jest / propozycja", "Powód", "Status"], [[r["id"], r["gdzie"], r["bylo"], r["jest"], r["dlaczego"], r["status"]] for r in rej], [6, 14, 22, 24, 24, 10], "ma"))
    a("<h2>8. Ograniczenia środowiska</h2><ul>")
    for x in ("**Podpis uprawnionych.** Dokumentacja jest koordynacyjna i nie zastępuje projektu podpisanego. Pola projektanta i sprawdzającego są puste.",
              "**Norm PN nie mam w całości** (są płatne). Znam numery i wydania przywołane w przepisach; N SEP-E-002 tylko ze źródeł wtórnych, wydanie 2003. Teksty obu wersji warunków technicznych są w `Srodowisko/normy`.",
              "**Obliczenia oświetlenia** są uproszczone (rozsył modelowy, odbicia średnie). Przed zamówieniem opraw potrzebne są pliki LDT wybranych modeli i DIALux lub Relux.",
              "**Obwody:** założony sposób ułożenia B2 i impedancja sieci 0,5 Ω; wartości potwierdzają pomiary wykonawcy. Piekarnik 3,5 kW wykorzystuje 95 % obwodu B16.",
              "**37 obiektów biblioteki to odpowiedniki**, nie wybrane produkty. Po wyborze modeli trzeba podmienić wymiary.",
              "**Zakres modelu:** tylko strefa dzienna. Kontrola kolizji nie widzi tras kanałów, rur i zbrojenia poza danymi.",
              "**IFC** ma układ lokalny osi 1/A, bez odniesienia geodezyjnego.",
              "**Automatyka** skompilowana, ale niesprawdzona na urządzeniach. Czasy przejazdu i kierunki napędów ustala się przy uruchomieniu; wersję płytki boneIO trzeba porównać z dostarczoną.",
              "**FreeCAD MCP Bridge** czeka na ręczne włączenie: FreeCAD → Edit → Preferences → MCP Bridge → Generate new token, potem MCP On i zgoda. Token wpisuje się do zmiennej `FREECAD_MCP_TOKEN`. Do obecnej pracy wystarcza FreeCAD bez okna.",
              "**Blender MCP** działa tylko przy uruchomionym Blenderze. Claude Code zapyta o zgodę na serwery z `.mcp.json` przy następnym uruchomieniu.",
              "**Karta graficzna:** OptiX nie działa ze sterownikiem NVIDIA 561.17, używany jest wolniejszy tryb CUDA. Aktualizacja sterownika jest opcjonalna.",
              "**Antywirus AVG** przechwytuje połączenia szyfrowane; narzędzia działają dzięki certyfikatom systemu Windows. Ustawień antywirusa nie zmieniałem."):
        a(f"<li>{md(x)}</li>")
    a("</ul><h3>Do posprzątania ręcznie</h3><p>Po próbnej kompilacji firmware zostały pliki tymczasowe, których system nie pozwolił mi usunąć lub których wolałem nie usuwać bez zgody: <code>C:\\ei</code> (ok. 2,8 GB) oraz <code>…\\Packages\\PythonSoftwareFoundation.Python.3.13_qbz5n2kfra8p0\\LocalCache\\Local\\esphome</code> (ok. 2,5 GB). Można je skasować w całości.</p>")
    a("<h2>9. Gdzie co jest</h2>")
    a(tab(["Katalog", "Zawartość"], [["`Pilotaz strefa dzienna/PDF`, `DWG`", "10 arkuszy i zszyty komplet"], ["`…/IFC`, `…/Stolarka CAD`", "model IFC4; FCStd i STEP pięciu ciągów"], ["`…/Wizualizacje`", "11 renderów i plik .blend"], ["`…/Zestawienia`", "XLSX i CSV: wyposażenie, zabudowy, rozkrój, okucia, punkty, oprawy, obwody, wykończenia, rejestr"], ["`…/Automatyka`", "4 konfiguracje ESPHome, sceny Home Assistant, wzór haseł"], ["`…/Kontrola`", "wyniki wszystkich kontroli w CSV"], ["`Srodowisko/`", "dane, biblioteka, narzędzia, szablony, testy, przepisy"], ["`.claude/skills/`, `AGENTS.md`, `.mcp.json`", "skille, instrukcja agentów, serwery MCP"]], [40, 60]))
    a("<h2>10. Źródła</h2><ul class='zr'>")
    for x in ("[Warunki techniczne 2026, Dz.U. 2026 poz. 1579](https://api.sejm.gov.pl/eli/acts/DU/2026/1579/text.pdf)", "[Okres przejściowy warunków technicznych — DGP/Onet](https://www.onet.pl/informacje/dziennik-gazeta-prawna/nowe-warunki-techniczne-budynkow-inwestorow-czekaja-zmiany/nxt8k6x,0666d3f1)", "[PN-HD 60364-7-701:2025-02 — PKN](https://sklep.pkn.pl/pn-hd-60364-7-701-2025-02e.html)",
              "[boneIO — konfiguracje ESPHome, historia zmian](https://github.com/boneIO-eu/esphome)", "[boneIO ESP 32x10A](https://store.boneio.eu/product/boneio-esp-32x10a/)", "[boneIO Dimmer LED gen 2](https://store.boneio.eu/product/boneio-dimmer-led-gen-2/)", "[sklep boneIO — kategoria ESP](https://store.boneio.eu/product-category/esp/)",
              "[Bonsai — wersje](https://extensions.blender.org/add-ons/bonsai/versions/)", "[Blender Lab MCP](https://projects.blender.org/lab/blender_mcp)", "[freecad-mcp-bridge](https://github.com/CREATeNG/freecad-mcp-bridge)", "[freecad-mcp (neka-nat)](https://github.com/neka-nat/freecad-mcp)",
              "[BLANCO ETAGON 700-U](https://www.tradingdepot.co.uk/media/wysiwyg/tech-sheets/blanco_527078_spec_sheet.pdf)", "[Haier FD 70](https://www.haier-europe.com/en_GB/multi-door-fridge-freezers/34005046/hfr5719ewmp-uk/)", "[Denon DRA-900H](https://www.denon.com/en/nl-nl/product/av-receivers/dra-900h/DRA900H.html)", "[Kave Home Jenna](https://gr.kavehome.com/gr/en/p/jenna-mustard-swivel-chair-with-steel-legs-with-black-finish)"):
        a(f"<li>{md(x)}</li>")
    a("</ul><p class='m'>Pozostałe źródła wymiarów: kolumna „Źródło” w <code>Srodowisko/biblioteka/katalog.csv</code>.</p>")
    css = """@page{size:A4;margin:16mm 15mm 16mm 15mm}*{box-sizing:border-box}body{font:9.6pt/1.45 'Segoe UI',Arial,sans-serif;color:#1d1d1b;margin:0}h1{font-size:21pt;line-height:1.15;margin:0 0 2mm;font-weight:650;letter-spacing:-.2pt}
h2{font-size:13.5pt;margin:8mm 0 2.5mm;padding-top:2mm;border-top:.6pt solid #b9a78c;break-after:avoid}h3{font-size:10.5pt;margin:5mm 0 1.5mm;break-after:avoid}.sub{color:#6b6459;margin:0 0 5mm}.lead{font-size:11pt;line-height:1.5;margin:0 0 3mm}p{margin:0 0 2.5mm}.m{color:#5d574d;font-size:8.8pt}
table{border-collapse:collapse;width:100%;margin:1.5mm 0 4mm;font-size:8.5pt;line-height:1.36;table-layout:fixed}th{text-align:left;font-weight:650;border-bottom:.9pt solid #3c3a36;padding:1.2mm 1.6mm 1.2mm 0;vertical-align:bottom}td{border-bottom:.35pt solid #d8d0c3;padding:1.2mm 1.6mm 1.2mm 0;vertical-align:top;overflow-wrap:anywhere}tr{break-inside:avoid}thead{display:table-header-group}
table.ma{font-size:7.7pt}code{font:8pt Consolas,monospace;background:#f4f0e9;padding:0 .6mm;border-radius:.5mm}a{color:#7a4e1d}ul{margin:0 0 3mm;padding-left:5mm}li{margin:0 0 1.2mm}.zr{columns:2;font-size:8.4pt}.g2{display:grid;grid-template-columns:1fr 1fr;gap:3mm 4mm;margin:2mm 0 3mm}figure{margin:0;break-inside:avoid}figure img{width:100%;border:.35pt solid #cfc6b8;display:block}figcaption{font-size:8.2pt;color:#5d574d;margin-top:.8mm}.sz{margin:0 0 4mm}"""
    h = S.WYJ["rob"] / "raport.html"
    h.write_text(f"<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><title>Raport — pilotaż strefy dziennej P0</title><style>{css}</style></head><body>{''.join(H)}</body></html>", encoding="utf-8")
    cel = S.PILOT / "Raport_pilotaz_P0.pdf"
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={S.WYJ['rob'] / 'edge'}", f"--print-to-pdf={cel}", h.as_uri()], check=True, capture_output=True, timeout=180)
    print(cel.name, f"{cel.stat().st_size / 1e6:.1f} MB", len(pymupdf.open(cel)), "stron")


if __name__ == "__main__":
    main()
