# -*- coding: utf-8 -*-
"""Opis instalacji dla elektryka: tresc.md + Obwody.csv rev2 ze zmianami -> MD, SVG i PDF (Edge, lokalnie)."""
import csv
import subprocess
import tempfile
from pathlib import Path

from markdown_it import MarkdownIt

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
OUT = ROOT / "02_Kondygnacje" / "Opis_dla_elektryka"
NAZWA = "Opis_instalacji_dla_elektryka"
CSV = ROOT / "00_Wejscie/Projekt wykonawczy rev2/Zestawienia/Obwody.csv"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# kolumny: 0 obwód, 1 szyna, 2 faza, 3 odbiór, 4 aparat, 5 RCD, 6 kabel, 7 kW
ZM = {
    "RG-Q02": {3: "Zasilanie sekcji N RP1 (sauna), przez K-ZN1", 7: "6,0"},
    "RG-Q05": {3: "Grzałka PC W6: tylko rezerwa, bez napięcia"},
    "RG-Q06": {3: "Jacuzzi, gniazdo w słupku SL3, przez K-ZN3"},
    "RG-Q08": {3: "Gniazda tarasów GN-K1, GN-K2, GN-T"},
    "RG-Q09": {3: "Słupek SL1, robot koszący"},
    "RG-Q10": {6: "YKY 3×4"},
    "RG-Q12": {3: "Światło ogrodu: drzewa, pergola, kinkiety"},
    "RG-Q13": {3: "Gniazda sterowane GN-W1, GN-W2 (lampki)"},
    "RG-Q14": {3: "Gniazda GN-W1, GN-W2, słupki SL2–SL4, szklarnia", 6: "YKY 3×2,5; do SL2, SL3 5×2,5; do SL4 5×4"},
    "RG-Q18": {3: "Transformator TR-NAW 24 V AC: 6 zaworów i ZN"},
    "RG-Q33": {4: "C32 3P", 6: "YDY 5×10"},
    "RG-Q42": {3: "Światło frontu: brama, wnęka, dojście, drzewa", 6: "YKY 3×1,5 wg E6"},
    "RA-Q01": {3: "Oświetlenie 1.09, 1.10 i Ku4: S1, J1, J4, LZ-S, LZ-J"},
    "RA-Q02": {3: "Oświetlenie 1.11–1.14: Ku1, Śl, Sp, PG1, PG2"},
    "RA-Q03": {3: "Zasilacze LED 24 V w R-AUT (J3, Ku2, Ku3, Ku6)"},
    "RA-Q05": {3: "Gniazda salonu GN16, GN59, jadalni GN92, robot GN17, GN82, lampki GN84, GN85"},
    "RA-Q09": {3: "Blat kuchni GN23, GN80"},
    "RA-Q24": {3: "Blat kuchni GN24"},
    "RA-Q25": {3: "Okap GN22 (pochłaniacz) i filtr GN20"},
    "RA-Q26": {3: "Spiżarnia blat A GN28, GN83"},
    "RPral-Q01": {3: "Oświetlenie 1.01–1.04", 4: "RCBO B10", 5: "własny, 30 mA A"},
    "RPral-Q02": {3: "Zasilacze LED 24 V w RPral", 4: "RCBO B6", 5: "własny, 30 mA A"},
    "RPral-Q03": {3: "Oświetlenie 1.05–1.08", 4: "RCBO B10", 5: "własny, 30 mA A"},
    "RPral-Q09": {3: "Napędy N1–N4"},
    "RPral-Q14": {3: "Klimatyzacja AC-W3, strefa dzienna", 4: "RCBO C16", 5: "własny, 30 mA A", 6: "YKY 3×2,5", 7: "1,6"},
    "RP1-Q10": {4: "RCBO B16", 7: "do 2,6"},
    "RP1-Q13": {3: "Gniazdo W14 w łazience 2.03, bez grzejnika"},
    "RP1-Q21": {3: "Sauna 6 kW + sterownik W16. **Aparat wg pieca**", 7: "6,0"},
}
NOWE = {"RG-Q42": ["RG-Q43", "N", "L3", "Pompa studni ST-P, przez stycznik (P-308)", "RCBO C16", "RCBO 30 mA A", "YKY 3×4 (C501)", "1,1"], "RA-Q28": ["RA-Q29", "N", "do ustalenia", "Półwysep GN25, GN81", "B16", "RCBO do doboru", "YDYp 3×2,5", "2,8"]}
import yaml as _y
KLIMA = {k: v for k, v in _y.safe_load((Path(__file__).resolve().parents[3] / "01_Baza_Domu/instalacje/elektryka_sh.yaml").read_text("utf8"))["obwody_nowe"].items() if k.startswith("RPral-")}
SZAFY = [("RG-", "RG: źródła, garaż, teren"), ("RA-", "R-AUT: kuchnia, jadalnia, salon, 1.12–1.14"),
         ("RPral-", "RPral: strefa prywatna 1.01–1.08"), ("RP1-", "RP1: poddasze")]


def obwody():
    with open(CSV, encoding="utf-8-sig") as f:
        w = [list(r.values()) for r in csv.DictReader(f, delimiter=";")]
    brak = set(ZM) - {r[0] for r in w}
    assert not brak, brak
    out = []
    for pre, tyt in SZAFY:
        out += [f"### {tyt}", "", "| Obwód | Szyna | Faza | Odbiór | Aparat | RCD | Kabel | kW |", "|---|---|---|---|---|---|---|---|"]
        for r in w:
            if not r[0].startswith(pre):
                continue
            r = [str(x).replace(" [rev2]", "").replace("L1-L3", "L1–L3").replace("[rev2: N10 usunięty]", "") for x in r[:8]]
            for k, v in ZM.get(r[0], {}).items():
                r[k] = v
            out.append("| " + " | ".join(r) + " |")
            if r[0] in NOWE:
                out.append("| " + " | ".join(NOWE[r[0]]) + " |")
        if pre == "RPral-":                                # P-322
            out += [f"| {k} | {o['Szyna']} | {o['Faza']} | {o['Odbiór']} | {o['Zabezp.']} | własny, 30 mA A | {o['Kabel']} | {o['P [kW]']} |" for k, o in KLIMA.items()]
        out.append("")
    return "\n".join(out)


def led():
    """Tabela zasilaczy z 01_Baza_Domu/instalacje/led.yaml."""
    import yaml
    d = yaml.safe_load((ROOT / "01_Baza_Domu/instalacje/led.yaml").read_text("utf8"))
    out = ["| Zasilacz | Pomieszczenie i miejsce | Dostęp | Zasila | Obciążenie |", "|---|---|---|---|---|"]
    for k, z in d["zasilacze"].items():
        t = {n: v["W"] for n, v in d["taśmy"].items() if v["zasilacz"] == k}
        out.append(f"| {k}, {z['W']} W, {z['obwod']} | {z['pokoj']}, {z['miejsce']} | {z['dostep']} | {', '.join(t)} | {sum(t.values())} W |")
    return "\n".join(out)


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Arial, sans-serif">'
            '<defs><marker id="s" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            '<path d="M0 0L10 5L0 10z" fill="#333"/></marker></defs>'
            f'<rect width="{w}" height="{h}" fill="#fff"/>{body}</svg>')


def box(x, y, w, h, tyt, linie=(), fill="#fff"):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="{fill}" stroke="#333" stroke-width="1.3"/>'
    n = len(linie)
    y0 = y + h / 2 - n * 8.5 + 5
    s += f'<text x="{x+w/2}" y="{y0}" font-size="14" font-weight="bold" text-anchor="middle">{tyt}</text>'
    for i, t in enumerate(linie):
        s += f'<text x="{x+w/2}" y="{y0+17*(i+1)}" font-size="12.5" text-anchor="middle">{t}</text>'
    return s


def ln(*p, strz=True, kr=False):
    d = "M" + " L".join(f"{a} {b}" for a, b in p)
    return (f'<path d="{d}" fill="none" stroke="#333" stroke-width="1.6"' + (' stroke-dasharray="6 4"' if kr else "")
            + (' marker-end="url(#s)"' if strz else "") + "/>")


def t(x, y, s, a="start"):
    return f'<text x="{x}" y="{y}" font-size="12.5" text-anchor="{a}" fill="#333">{s}</text>'


def zasilanie():
    N, B, Z = "#e4e8ee", "#dcecdf", "#fbf1d8"
    b = box(20, 30, 150, 60, "Sieć 22 kW", ["3 × 32 A, licznik OSD"])
    b += ln((170, 60), (218, 60)) + box(220, 30, 170, 60, "QS-G + LM01", ["PWP, SPD T1+T2"])
    b += ln((390, 60), (438, 60)) + box(440, 30, 440, 60, "Szyna N: tylko sieć", ["kuchnia, sauna, ładowarka auta, jacuzzi, ogród, garaż"], N)
    b += box(20, 170, 150, 60, "PV 7,2–8,0 kWp", ["na dachu"], Z) + box(20, 260, 150, 60, "Magazyn", ["13,8 kWh"], Z)
    b += box(220, 200, 170, 90, "Falownik", ["hybrydowy 12 kW", "wyjście EPS"], Z)
    b += ln((170, 200), (195, 200), (195, 230), (218, 230)) + ln((170, 290), (195, 290), (195, 260), (218, 260))
    b += ln((480, 90), (480, 140), (305, 140), (305, 198)) + t(392, 133, "sieć", "middle")
    b += box(440, 210, 130, 70, "QS-B1", ["I falownik", "II rezerwa"]) + ln((390, 245), (438, 245)) + t(414, 237, "I", "middle")
    b += box(440, 350, 130, 70, "QS-B2", ["I sieć", "II agregat"]) + ln((505, 350), (505, 282)) + t(513, 320, "II")
    b += box(220, 355, 170, 60, "Gniazdo agregatu", ["CEE 32 A, elewacja zach."]) + ln((390, 385), (438, 385)) + t(414, 377, "II", "middle")
    b += ln((605, 90), (605, 385), (572, 385)) + t(613, 340, "I: obejście falownika")
    b += ln((570, 245), (648, 245)) + box(650, 205, 230, 80, "Szyna B1: zawsze", ["światło, gniazda, pompa ciepła,", "lodówka, IT, alarm, bramy"], B)
    b += ln((765, 285), (765, 362)) + t(773, 318, "styczniki K-B2")
    b += box(650, 364, 230, 72, "Szyna B2: odłączana", ["pralka, suszarka,", "klimatyzacja, bieżnia"], B)
    return svg(900, 455, b)


def sterowanie():
    L1, L2, L0 = "#dcecdf", "#e4e8ee", "#f7e3dc"
    b = t(20, 24, "L2: wygoda (może nie działać)")
    b += box(20, 34, 260, 62, "Home Assistant", ["sceny, harmonogramy, nastawy"], L2) + box(320, 34, 260, 62, "Panel HA1, telefony", ["obsługa, domofon, podgląd"], L2)
    b += box(620, 34, 260, 62, "Internet (opcjonalny)", ["VPN, prognoza pogody"], L2)
    b += ln((320, 65), (282, 65)) + ln((620, 82), (600, 82), (600, 112), (150, 112), (150, 98))
    b += t(20, 150, "L1: moduły w rozdzielnicach, działają same")
    b += box(20, 170, 200, 78, "Klawisze i czujniki", ["24 V, własna skrętka", "z każdego punktu"], L1)
    b += ln((220, 209), (278, 209)) + box(280, 160, 320, 98, "RG / R-AUT / RPral / RP1", ["boneIO IO: przekaźniki", "boneIO PWM: LED 24 V", "Shelly: ściemnianie 230 V"], L1)
    b += ln((600, 209), (658, 209)) + box(660, 170, 220, 78, "Lampy, LED, żaluzje", ["osobny przewód", "do każdej grupy"], L1)
    b += ln((440, 114), (440, 158), kr=True) + t(450, 140, "LAN")
    b += t(20, 300, "L0: bezpieczeństwo, niezależne od reszty")
    b += box(20, 312, 270, 78, "SATEL", ["włamanie, dym, CO, zalanie", "własny akumulator"], L0) + ln((290, 351), (338, 351))
    b += box(340, 312, 230, 78, "Reakcja przewodowa", ["syreny, zawór wody W7,", "stop rekuperatora"], L0)
    b += box(610, 312, 270, 78, "Termostaty stref", ["czujnik → listwa → siłownik", "ogrzewanie podłogowe"], L0)
    b += ln((440, 312), (440, 260), kr=True) + t(450, 291, "styki: ruch w nocy, drzwi tarasu")
    return svg(900, 410, b)


def boneio():
    G, L, S = "#eef0f3", "#dcecdf", "#fbf1d8"
    b = t(20, 24, "1. Lampa 230 V: moduł IO")
    b += box(20, 40, 110, 56, "RCD", ["30 mA"], G) + ln((130, 68), (168, 68)) + box(170, 40, 130, 56, "Wyłącznik", ["do 10 A"], G)
    b += ln((300, 68), (358, 68)) + t(329, 60, "L", "middle")
    b += box(360, 34, 220, 68, "boneIO IO", ["COM 1  →  przekaźnik  →  OUT 1"], L) + ln((580, 68), (698, 68)) + t(639, 60, "L po załączeniu", "middle")
    b += box(700, 40, 180, 68, "Lampa", ["YDYp 3×1,5"])
    b += ln((130, 128), (790, 128), (790, 110)) + t(20, 132, "listwy N i PE") + t(470, 121, "N i PE z pominięciem boneIO", "middle")
    b += t(20, 180, "2. Klawisz i czujnik: tylko 24 V")
    b += box(20, 196, 200, 60, "Klawisz chwilowy", ["bez napięcia 230 V"]) + ln((220, 214), (358, 214)) + t(289, 207, "skrętka: IN", "middle")
    b += ln((360, 240), (222, 240), strz=False) + t(289, 254, "skrętka: GND", "middle")
    b += box(360, 192, 220, 68, "boneIO IO lub PWM", ["wejście IN, wspólna masa GND"], L)
    b += ln((700, 226), (582, 226)) + t(641, 218, "24 V", "middle") + box(700, 192, 180, 68, "Zasilacz 24 V", ["z podtrzymaniem"], S)
    b += t(20, 306, "3. Taśma LED 24 V: moduł PWM")
    b += box(20, 322, 200, 68, "Zasilacz LED 24 V", ["w szafie"], S) + ln((220, 356), (358, 356)) + t(289, 348, "+ i GND", "middle")
    b += box(360, 322, 220, 68, "boneIO PWM", ["wspólny plus sekcji,", "minus z kanału CH"], L)
    b += ln((580, 342), (698, 342), strz=False) + t(639, 335, "+ stały", "middle") + ln((580, 372), (698, 372), strz=False) + t(639, 388, "CH: minus PWM", "middle")
    b += box(700, 322, 180, 68, "Taśma LED", ["w karniszu, meblu"])
    return svg(900, 405, b)


CSS = """
@page { size: A4; margin: 16mm 15mm 17mm 15mm;
  @bottom-left { content: "Bagnówka: opis instalacji dla elektryka, 29.12.2026"; font: 8pt Arial; color:#555; }
  @bottom-right { content: counter(page) " / " counter(pages); font: 8pt Arial; color:#555; } }
body { font: 9.6pt/1.42 Arial, sans-serif; color:#1a1a1a; margin:0; }
h1 { font-size: 20pt; line-height:1.2; margin:0 0 3mm; }
h2 { font-size: 14pt; margin: 8mm 0 2.5mm; padding-bottom:1mm; border-bottom:1.2px solid #444; break-after:avoid; }
h3 { font-size: 11pt; margin: 5mm 0 1.5mm; break-after:avoid; }
p { margin: 1.6mm 0; orphans:3; widows:3; } ul,ol { margin:1.5mm 0; padding-left:6mm; } li { margin:.8mm 0; }
table { border-collapse:collapse; width:100%; margin:2mm 0 3mm; font-size:8.8pt; line-height:1.32; }
th,td { border:.6px solid #aaa; padding:1.1mm 1.7mm; text-align:left; vertical-align:top; }
th { background:#e9ecef; } table,tr { break-inside:avoid; } thead { display:table-header-group; }
blockquote { margin:3mm 0; padding:2mm 4mm; border:1px solid #b98a2f; background:#fdf6e6; }
img { width:100%; height:auto; display:block; margin:2mm 0; break-inside:avoid; }
code { font: 8.6pt Consolas, monospace; overflow-wrap:anywhere; }
.zal h2 { break-before:page; } .zal table { font-size:7.8pt; break-inside:auto; } .zal td { padding:.7mm 1.3mm; }
.zal td:first-child { white-space:nowrap; } .zal td:nth-child(3),.zal td:nth-child(5) { white-space:nowrap; } .zal td:nth-child(4) { width:35%; }
"""


def main():
    OUT.mkdir(exist_ok=True)
    (OUT / "schemat_zasilania.svg").write_text(zasilanie(), encoding="utf-8")
    (OUT / "schemat_sterowania.svg").write_text(sterowanie(), encoding="utf-8")
    (OUT / "schemat_boneio.svg").write_text(boneio(), encoding="utf-8")
    md = (TU / "tresc.md").read_text(encoding="utf-8").replace("{{OBWODY}}", obwody()).replace("{{LED}}", led())
    (OUT / f"{NAZWA}.md").write_text(md.rstrip() + "\n", encoding="utf-8", newline="\n")
    r = MarkdownIt("commonmark").enable("table")
    a, z = md.split("## Załącznik A.")
    html = (f'<!doctype html><html lang="pl"><meta charset="utf-8"><title>Opis instalacji dla elektryka</title><base href="{OUT.as_uri()}/">'
            f'<style>{CSS}</style><body>{r.render(a)}<div class="zal">{r.render("## Załącznik A." + z)}</div></body></html>')
    pdf = OUT / f"{NAZWA}.pdf"
    pdf.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        h = Path(d) / "o.html"
        h.write_text(html, encoding="utf-8")
        subprocess.run([EDGE, "--headless=new", "--disable-gpu", f"--user-data-dir={d}/p", "--no-pdf-header-footer",
                        "--allow-file-access-from-files", f"--print-to-pdf={pdf}", h.as_uri()], timeout=180, capture_output=True)
    assert pdf.exists(), "brak PDF"
    print(pdf, pdf.stat().st_size)


if __name__ == "__main__":
    main()
