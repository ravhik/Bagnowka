# -*- coding: utf-8 -*-
"""Raport koncepcji P3 → Raport_P3_koncepcja.pdf oraz Kontrola/rejestr_decyzji.csv. Liczby z Kontrola/scenariusze.csv, Kontrola/alternatywy.json i modelu."""
import csv
import inspect
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pymupdf
import yaml
from PIL import Image

import raport
from bagnowka import sciezki as S
from raport import EDGE, fig, md, obraz, tab

DECYZJE = [
    ("K1", "**Półwysep**", "W2 (bez witryny)", "W3 (witryna w ścianie) ma tę samą ergonomię; kosztuje 22 cm blatu przy ścianie i trudniejsze wykonanie"),
    ("K2", "**Materiał wysokiej zabudowy**", "B (kaszmir + dąb)", "A (sam dąb) jest spokojny, ale to ok. 14 m² jednego drewna na wprost jadalni"),
    ("K3", "**Drzwi spiżarni do środka tunelu**, otwór w ściance 84 zamiast 80 cm", "przyjąć; otwór po zgodzie projektanta; przysłać zdjęcie referencyjne", "każde otwieranie na zewnątrz zwęża wejście do kuchni albo zasłania piekarnik"),
    ("K4", "**Piekarnik z drzwiami chowanymi**", "tak", "zwykły też się zmieści, ale gdy ktoś przy nim stoi, do kuchni nie da się wejść (37 cm)"),
    ("K5", "**Lodówka wsunięta w ściankę działową (L)**", "tak, po zgodzie projektanta", "bez tego drzwi wystają 13,5 cm, a obok osoby przy lodówce przechodzi się na styk (60 cm)"),
    ("K6", "**Stół 15 cm na wschód, 8 cm na południe, lampa z kloszem**", "przyjąć", "bez przesunięcia robot zahacza o narożne krzesło, a za krzesłami zostaje 87 cm"),
    ("K7", "**Włącznik 4-klawiszowy i 2-klawiszowy przy tarasie**", "przyjąć", "zmienia sterowanie dwóch opraw na 24 V — wpis do Smart Home rev3"),
]


def main():
    Q, V = S.WYJ["qa"], S.WYJ["viz"]
    with open(Q / "scenariusze.csv", encoding="utf-8-sig") as f:
        sc = list(csv.DictReader(f, delimiter=";"))
    al = json.loads((Q / "alternatywy.json").read_text(encoding="utf-8"))
    pr = yaml.safe_load((S.DANE / "projekt.yaml").read_text(encoding="utf-8"))
    zle = {k: sum(not z[f"{k} ocena"].startswith("OK") for z in sc) for k in ("P2 W1", "P2 W2", "P3 W2", "P3 W3")}
    n = lambda v, d=0: f"{float(v):.{d}f}".replace(".", ",")
    H = []
    a = H.append

    def o(k, w=1300):
        for f_ in (V / f"{k}.png", S.WYJ["rob"] / "podglad" / f"{k}.png"):
            if f_.exists():
                return obraz(Image.open(f_), w)
        raise FileNotFoundError(k)
    para = lambda *l: a("<div class='g2'>" + "".join(fig(o(k), t) for k, t in l) + "</div>")
    a("<h1>Rewizja P3: koncepcja do wyboru</h1>")
    a(f"<p class='sub'>Kuchnia, spiżarnia, zabudowa schodów · {pr['projekt']['data']}</p>")
    a(f"<p class='lead'>Blokowanie wejścia do kuchni jest rozwiązane bez ruszania ścian: drzwi spiżarni chowają się do tunelu za frontami, a piekarnik stoi 32 cm dalej i ma drzwi wsuwane pod komorę. Układ P2 nie przechodzi {zle['P2 W1']} (W1) i {zle['P2 W2']} (W2) z jedenastu codziennych sytuacji, które sprawdziłem. Nowy przechodzi dziesięć; w jedenastej, z zakupami do spiżarni, brakuje 1,5 cm i wystarczy otwór w ściance działowej szerszy o 4 cm. "
      "Zalecam półwysep W2, materiał B i robota w pasie między hokerami a stołem. To koncepcja: dokumentacja wykonawcza, BIM i zmiany do Smart Home powstaną po wyborze.</p>")
    a(fig(o("06_B_kuchnia_i_schody", 1900), "Zalecane: W2 w materiale B — kuchnia w kaszmirze, schody i to, czego się dotyka, w dębie", "sz"))
    a("<h2>1. Do wyboru</h2>")
    a(tab(["", "Decyzja", "Zalecam", "Co warto wiedzieć"], DECYZJE, [6, 28, 24, 42]))
    a("<h2>2. Wejście do kuchni</h2>")
    para(("10b_drzwi_45", "Drzwi w połowie otwarcia: skrzydło wchodzi do tunelu"), ("10c_drzwi_otwarte_piekarnik_otwarty", "Spiżarnia i piekarnik otwarte naraz, wejście wolne"))
    a("<p>Między licem frontów a ścianą spiżarni jest 64 cm głębokości zabudowy. Skrzydło zawieszone w licu i otwierane do środka mieści się w tym tunelu; w spiżarni wystaje 4 cm. Z zakupami w rękach popycha się je biodrem, a zamyka je ukryty samozamykacz. Z zewnątrz wygląda jak sąsiedni front.</p>")
    a(tab(["Otwieranie drzwi [cm]", "Wejście do kuchni", "Skutek"], [[d["nazwa"], n(d["hol_kuchnia"]) + (f", w ruchu {n(d['w_ruchu'])}" if d["w_ruchu"] else ""), d["uwagi"]] for d in al["drzwi"]], [42, 18, 40], "ma"))
    a(tab(["Piekarnik [cm]", "Ktoś przy nim stoi", "Otwarty, bez osoby"], [[d["nazwa"], n(d["z_osoba"]), n(d["bez_osoby"])] for d in al["piekarnik"]], [52, 24, 24], "ma"))
    a("<h2>3. Jedenaście sytuacji</h2>")
    a("<p>Liczba to szerokość najwęższego miejsca na najlepszej drodze, z ludźmi stojącymi przy urządzeniach. Wartości poniżej wymaganej (×) traktuję jako błąd projektu.</p>")
    z_ = lambda z, k: n(z[f"{k} [cm]"]) + ("" if z[f"{k} ocena"].startswith("OK") else " ×")
    a(tab(["Sytuacja", "Jak często", "Wymagane", "P2 W1", "P2 W2", "P3 W2", "P3 W3"], [[z["Sytuacja"], z["Jak często"], z["Wymagane [cm]"], *(z_(z, k) for k in ("P2 W1", "P2 W2", "P3 W2", "P3 W3"))] for z in sc], [40, 16, 10, 8, 8, 9, 9], "ma"))
    a("<h2>4. Półwysep</h2>")
    para(("01_W2_od_jadalni", "W2 od wejścia"), ("01_W3_od_jadalni", "W3 od wejścia: witryna w grubości ściany"), ("02_W2_od_stolu", "W2 od stołu"), ("02_W3_od_stolu", "W3 od stołu: szkło widać pod ostrym kątem"), ("04_W2_zaslona_zsunieta", "W2, zasłona zsunięta na filar, zachodzi 22 cm na okno"), ("04_W3_zaslona_zsunieta", "W3, cała zasłona w kieszeni za ścianą"))
    a("<ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "**Oba warianty** mają blat 240 × 100 i wejście 117 cm. Półwyspu nie przesuwam: sprawdziłem 2 i 5 cm na zachód, nic to nie daje.",
        "**W2**: hokery co 62 cm, ostatni 85 cm od ściany i 41 cm od zasłony (siedzisko). Szafka końcowa 35 cm ma trzy szuflady od jadalni i otwiera się przy ustawionych hokerach. Opiekacz i blender są w spiżarni, więc blat jest pusty.",
        "**W3**: ściana obok okna jest grubsza o 22 cm. Od kuchni mieści witrynę 81 cm, od okna całą zasłonę z karniszem i napędem. Przekroje są na P3-03.")) + "</ul>")
    a("<h2>5. Wysoka zabudowa i schody</h2>")
    a(fig(o("08_A_elewacja", 1900), "A — naturalny dąb, okleina cięta prosto", "sz") + fig(o("08_B_elewacja", 1900), "B — kaszmir i dąb", "sz"))
    a("<ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "**Jedna linia skosu** od sufitu do posadzki zamiast uskoku 31 cm z P2. Fronty pod schodami mają równy podział co 60 cm.",
        "**Poziomy frez** na wysokości blatu biegnie od panelu z tabletem do końca zabudowy. Służy jako uchwyt, więc nie ma gałek ani profili.",
        "**Okleina cięta prosto**: monotonię w P2 robił powtarzający się rysunek „płomieni”, nie sama ilość dębu.",
        "**B ma jedną granicę materiałów** — krawędź drzwi spiżarni. Na lewo kuchnia do sufitu w kaszmirze, na prawo schody w dębie.")) + "</ul>")
    para(("09_A_na_wprost", "A na wprost"), ("09_B_na_wprost", "B na wprost"))
    a("<h2>6. Kącik kawowy i lodówka</h2>")
    para(("11_A_kacik", "Kącik w dębie"), ("11_B_kacik", "Kącik w kaszmirze z dębową wnęką"), ("19_lodowka_jak_P2", "Lodówka jak w P2"), ("19_lodowka_wsunieta_L", "Wariant L: wsunięta o 10,5 cm"))
    lo = al["lodowka"]
    a(f"<p>Wnęki 90 cm nie da się zwęzić: instrukcja Haier HTW7720DNGB każe zostawić co najmniej 10 cm z każdej strony i 10 cm od ściany. Można za to cofnąć lodówkę w grubość ścianki działowej za nią. Drzwi wystają wtedy 3 zamiast 13,5 cm, a obok osoby przy lodówce zostaje {n(lo['poranek'][1])} zamiast {n(lo['poranek'][0])} cm. To zmiana ściany, więc wariant do uzgodnienia. Model lodówki trzeba potwierdzić z tabliczki.</p>")
    a("<h2>7. Robot</h2>")
    para(("12a_robot_jadalnia", "Garaż robota widziany z jadalni"), ("12b_robot_wyjazd", "Wyjazd w wolny pas między hokerami a stołem"))
    a(tab(["Położenie stacji (stół już przesunięty)", "Wysokość", "Głębokość", "Wolny pas (min. 100)", "Ocena"], [[d["nazwa"], str(d["wys_min"]), str(d["glebokosc"]), str(d["pas"]), d["uwagi"]] for d in al["robot"]], [32, 10, 11, 15, 32], "ma"))
    a("<p>Przed otworem jest 3,5 m wolnej podłogi także przy rozłożonym stole. Otwór ma całą szerokość modułu (60 × 15 cm), bez progu. Mieszczą się stacje do 54 × 70 × 84 cm. Woda i odpływ pozostają zmianą projektu sanitarnego, do decyzji przed wylewką.</p>")
    a("<h2>8. Spiżarnia, światło, wykończenie</h2>")
    para(("17_spizarnia_blat", "Spiżarnia: cały blat doświetlony"), ("13_panel", "Tablet i włącznik w stałym panelu"))
    a("<ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "**Spiżarnia**: AirFryer stoi pod wywiewem, światło jest nad całym blatem, w tunelu drzwi powstał schowek na tace i deski. Okno do garażu otwiera się do garażu; musi mieć EI 30.",
        "**Włącznik**: robocze, półwysep, dekoracyjne, wyłącz kuchnię. Wszystkie cztery działają bez sieci i bez Home Assistant. Drugi włącznik (dwa klawisze) jest tylko przy tarasie.",
        "**Okap** zniknął w obudowie w kolorze ściany. **Lampy**: cienka listwa nad półwyspem i niski klosz z tkaniny nad stołem. **Schody**: stopnie dębowe i szczeble bez zmian, zamiast listwy pod biegiem 12 mm cienia.",
        "**Pies**: miski i legowisko zostają tam, gdzie w P2 — są poza wszystkimi drogami z tabeli i ponad 4 m od robota.")) + "</ul>")
    para(("16_A_wieczor", "Wieczór, A"), ("16_B_wieczor", "Wieczór, B"))
    a("<h2>9. Co nadal jest kompromisem</h2><ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        f"Skrzydło 4 cm leży przy boku tunelu, więc do spiżarni przechodzi się przez {n(al['otwor']['2'][0], 1)} cm (w P2 75,5). Z otworem 84 cm w ściance działowej będzie {n(al['otwor']['2'][1], 1)} cm.",
        "Cały efekt przy piekarniku zależy od modelu z drzwiami chowanymi. Znam jednego producenta (NEFF); dostępności w Polsce nie potwierdziłem.",
        f"Bez wariantu L poranek z kimś przy otwartej lodówce jest na styk: {n(lo['poranek'][0])} cm.",
        "Szafa gospodarcza z odkurzaczem otwiera się w przejściu za krzesłami: przy otwartych drzwiach zostaje 41 cm.",
        "Między zlewem a płytą jest 64 cm blatu, jak w P1 i P2.",
        "W W3 witryna jest ozdobą od wejścia i z kuchni; od stołu widać ją słabiej niż w W1.")) + "</ul>")
    a("<h2>10. Czego nie wiem i czego nie zrobiłem</h2><ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "Zdjęcie referencyjne drzwi znów nie dotarło — w wiadomości był tylko tekst.",
        "Wrąb i zawias drzwi w licu otwieranych do środka musi potwierdzić producent drzwi; narysowałem schemat, nie detal wykonawczy.",
        "Progi 45/60/75/90 cm (75 z zakupami lub tacą) to założenie projektowe oparte na szerokości barków ok. 53 cm, nie przepis.",
        "Nie liczyłem kosztów. Nie sprawdziłem mocy zasilacza LZ2 po przejściu dwóch opraw na 24 V.",
        "Nadal otwarte: pion S1, T-0.2, T-0.8, przepusty okapu i nawiewu, okno O11, woda robota, data wniosku o pozwolenie.",
        "Nie odświeżyłem IFC, zestawień ani automatyki: opisują P2, do czasu wyboru koncepcji.")) + "</ul>")
    a("<h2>11. Zmiany P2 → P3</h2>")
    a(tab(["Nr", "Gdzie", "Było", "Jest", "Status"], [[r["id"], r["gdzie"], r["bylo"], r["jest"], r["status"]] for r in pr["rejestr_zmian"] if int(r["id"][2:]) >= 61], [7, 16, 26, 34, 17], "ma"))
    a("<h2>Źródła</h2><ul class='zr'>" + "".join(f"<li>{md(x)}</li>" for x in (
        "[NEFF B64CS71G0B — karta](https://media3.bsh-group.com/Documents/specsheet/en-GB/B64CS71G0B.pdf): nisza 585–595 × 560–568 × 550", "[NEFF Slide&Hide](https://www.neff-home.com/ww/en/mkt-category/ovens-compact-ovens/slideandhide)",
        "[Haier HTW7720DNGB / DNGW — instrukcja PL](https://www.avans.pl/products/files/60/6061628/instrukcja-obslugi-HAIER-HTW7720DNGW.pdf), s. 4 i 32", "[dormakaba ITS 96](https://dormakaba.rokka.io/original/6fdb77/1612179997_ITS96,%20ITS96FL_PL.pdf), [Porta: drzwi ukryte z samozamykaczem](https://www2.porta.com.pl/data/download/INWESTYCYJNY_2019_PL1.pdf)",
        "[Hawa Concepta 50](https://products.hawa.com/tradepro/shopen/artikel/allgemein/SPE_EN_Hawa_Concepta_50.pdf)", "[Roborock S8 Max Ultra — wolne miejsce przed stacją](https://support.roborock.com/hc/en-us/article_attachments/31712913136025)", "[Silent Gliss 6010 — pakiet zasłony](https://thehomeofinteriors.co.uk/wp-content/uploads/Silent-Gliss-Curtain-Track-6010.pdf)", "Warunki techniczne 2026 § 104, § 287")) + "</ul>")
    css = inspect.getsource(raport.main).split('css = """')[1].split('"""')[0]
    h = S.WYJ["rob"] / "raport.html"
    h.write_text(f"<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><title>Rewizja P3: koncepcja do wyboru</title><style>{css}</style></head><body>{''.join(H)}</body></html>", encoding="utf-8")
    with open(Q / "rejestr_decyzji.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([["Nr", "Decyzja", "Zalecenie", "Uwagi", "Decyzja inwestora", "Data"]] + [[str(c).replace("**", "") for c in d] + ["", ""] for d in DECYZJE])
    cel = S.PILOT / "Raport_P3_koncepcja.pdf"
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={S.WYJ['rob'] / 'edge'}", f"--print-to-pdf={cel}", h.as_uri()], check=True, capture_output=True, timeout=180)
    print(cel.name, f"{cel.stat().st_size / 1e6:.1f} MB", len(pymupdf.open(cel)), "stron")


if __name__ == "__main__":
    main()
