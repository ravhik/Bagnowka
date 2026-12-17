# -*- coding: utf-8 -*-
"""Raport rewizji P2 (kuchnia, spiżarnia, zabudowa pod schodami; warianty W1 i W2) → Raport_P2.pdf oraz Kontrola/rejestr_decyzji.csv. Liczby czytane z wyników ostatniej przebudowy."""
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
from bagnowka import kinematyka, sciezki as S
from bagnowka.arkusze_p2 import L_, miary
from bagnowka.arkusze_p2c import DECYZJE as DEC_ARKUSZ, ocena
from bagnowka.model import Model
from raport import EDGE, czyt, fig, md, obraz, pdf, tab

DECYZJE = [  # (nr, decyzja, rekomendacja, co się stanie bez decyzji, kto, termin)
    ("D1", "**Wariant półwyspu**: W1 (witryna) albo W2 (bez witryny)", "W1", "bez wyboru nie można zamówić zabudowy ani rozłożyć rury do gniazd półwyspu", "inwestor", "teraz"),
    ("D2", "**Układ ściany i ukryte drzwi spiżarni**", "przyjąć; przysłać zdjęcie referencyjne", "zdjęcie wspomniane w zleceniu nie dotarło — drzwi zaprojektowane wg opisu", "inwestor", "teraz"),
    ("D3", "**Model lodówki**", "odczytać z tabliczki; przyjęty Haier HTW7720DNGB", "od modelu zależy wnęka 90 cm i kierunek drzwi", "inwestor", "przed zamówieniem zabudowy"),
    ("D4", "**Pion S1 w świetle drzwi spiżarni**", "przesunąć o ok. 1 m na zachód", "według PW IS obudowa zwęża przejście z 80 do 58 cm", "projektant instalacji", "przed ułożeniem rur w podłodze"),
    ("D5", "**Woda i odpływ stacji robota**", "wykonać podejścia teraz", "później wymaga kucia posadzki", "inwestor, projektant instalacji", "przed kanalizacją podposadzkową"),
    ("D6", "**Okno O11 do garażu**", "wyrób EI 30, szczelny na spaliny", "zwykłe okno nie spełnia WT 2026 § 287 ust. 5", "projektant PB", "przed zamówieniem okna"),
    ("D7", "**Jeden tablet i dwie stacje przycisków**", "tablet i KL25 w panelu przy schodach, KL26 na boku półwyspu", "trasy kabli przed tynkami", "inwestor", "teraz"),
    ("D8", "**Miejsce psa**", "miski przy ścianie WC w jadalni, legowisko w kącie salonu", "alternatywa: miski w pralni 1.03", "inwestor", "teraz"),
    ("D9", "**Wejście do garderoby 1.12**", "potwierdzić, o który otwór chodziło", "drzwi do 1.12 są w wiatrołapie, nie przy kuchni; układ P2 nie wymaga przesuwania żadnego otworu", "inwestor", "teraz"),
]
Z_P1 = "Z P1 nadal czekają: trzpień T-0.2 (P-25), skrócenie ramienia T-0.8 (P-38), przepust Ø220 i otwór Ø180 (P-33, P-34) — konstruktor; zawias drzwi O7 (P-29), czujka szkła O1 (P-32), bateria i filtr (P-09), data wniosku o pozwolenie — inwestor."

QA = [  # (perspektywa, co sprawdzono, co znaleziono i poprawiono, co zostaje)
    ("Architekt wnętrz", "wspólne linie, płaszczyzny, proporcje witryny, 34 obrazy i 19 arkuszy obejrzane", "linia cokołu urywała się na drzwiach spiżarni — dolne 10 cm skrzydła cofnięte; jasne czoła przegród przy cokole; spód biegu schodów w modelu nierównoległy do stopni", "fornir na renderach to fotografia podobnego dębu — kolor zatwierdzić na próbce"),
    ("Użytkownik", "droga zakupy – spiżarnia – lodówka – blat, kawa dla kilku osób, odkurzanie, pies, robot", "zawias lodówki zmieniony na lewy; odkurzacz wisiał metr w głębi za deską do prasowania — przeniesiony do frontu", "otwarty piekarnik zwęża wejście do kuchni do 44 cm (W1) lub 61 cm (W2)"),
    ("Stolarz", "ruchy wszystkich frontów w 4 położeniach, przenikanie płyt w FreeCAD, szerokości szafek", "3 × 80 cm nie mieści się w blacie 240 — szafki 78; płyta wysuwna stacji była szersza niż przerwa w cokole; w rozkroju brakowało listew skośnych pod schodami, a przegrody były o 10 cm za krótkie", "rysunki warsztatowe po pomiarze z natury i wyborze sprzętu"),
    ("Elektryk", "moce jednoczesne, obwody, adresy, wysokości, dostęp do przycisków, konfiguracja ESPHome", "ekspres, AGD półwyspu i czajnik rozdzielone na trzy obwody; światło główne kuchni dostało własny kanał ściemniacza", "moce typowe, nie z tabliczek; wyłączanie ściemniaczy klawiszem „wyłącz kuchnię” wymaga sieci lokalnej"),
    ("Instalator", "piony, podejścia, kolektor pod posadzką, odstępy lodówki, wentylacja spiżarni i garażu robota", "pion S1 w świetle drzwi D4 — nikt tego dotąd nie zgłosił; kolektor Ø110 biegnie pod garażem robota, więc odpływ jest krótki", "spadki i rzędne trójnika ustala projektant PW IS"),
]


def main():
    a_, b_ = [(d[0], d[1].split("**")[1]) for d in DECYZJE], [tuple(d[:2]) for d in DEC_ARKUSZ]
    assert a_ == b_, f"numeracja decyzji w raporcie i na P2-19 się różni: {set(a_) ^ set(b_)}"
    Q, V = S.WYJ["qa"], S.WYJ["viz"]
    W1, W2 = Model(), Model(wariant="W2")
    t, ry, au = (czyt(Q / f"{n}.csv") for n in ("wyniki_testow", "kontrola_rysunkow", "automatyka"))
    ko = {w: czyt(Q / f"kontrola_koordynacyjna_{w}.csv") for w in ("W1", "W2")}
    sp = {w: czyt(Q / f"spojnosc_{w}.csv") for w in ("W1", "W2")}
    ifc = {w: json.loads((Q / f"ifc_walidacja_{w}.json").read_text(encoding="utf-8")) for w in ("W1", "W2")}
    pr = yaml.safe_load((S.DANE / "projekt.yaml").read_text(encoding="utf-8"))
    fc = json.loads((S.WYJ["stol"] / "freecad_kontrola.json").read_text(encoding="utf-8"))["ciagi"]
    rej = [r for r in pr["rejestr_zmian"] if int(r["id"][2:]) >= 43]
    with open(Q / "rejestr_decyzji.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([["Nr", "Decyzja", "Rekomendacja", "Bez decyzji", "Kto", "Termin", "Decyzja inwestora", "Data"]] + [[str(c).replace("**", "") for c in d] + ["", ""] for d in DECYZJE])
    H = []
    a = H.append
    ok = sum(x["Wynik"] == "OK" for x in t)

    def o(n, w=1300):
        return obraz(Image.open(V / f"{n}.png"), w)
    ma, mb = miary(W1), miary(W2)
    pa, pb = dict(kinematyka.przejscia(W1)), dict(kinematyka.przejscia(W2))
    arkuszy = len(list(S.WYJ["pdf"].glob("P2-*.pdf")))
    a("<h1>Rewizja P2: kuchnia, spiżarnia i zabudowa pod schodami</h1>")
    a(f"<p class='sub'>Raport dla inwestora · {pr['projekt']['data']}</p>")
    a(f"<p class='lead'>Oba warianty półwyspu są gotowe do wyboru. Ściana od kącika kawowego do schodów jest jednym meblem w kolejności, o którą Państwo prosili, bez ruszania ścian, trzpieni i nadproży. Rekomenduję W1 z witryną: chowa zasłonę i drobny sprzęt, kosztem wejścia do kuchni węższego o 17 cm ({L_(ma['przejscie'])} zamiast {L_(mb['przejscie'])} cm). "
      f"Wydanie ma {arkuszy} arkuszy, {len(list(V.glob('*.png')))} wizualizacji i dwa modele IFC. Najpilniejszy jest pion instalacyjny S1: w projekcie sanitarnym stoi w świetle drzwi spiżarni.</p>")
    a(fig(o("01_kuchnia_od_jadalni", 1900), "Wariant W1 od jadalni: witryna, półwysep, ukryta spiżarnia i zabudowa schodów", "sz"))
    a("<h2>1. Decyzje</h2>")
    a(tab(["", "Decyzja", "Rekomendacja", "Bez decyzji", "Kto", "Kiedy"], DECYZJE, [5, 23, 21, 24, 13, 14]))
    a(f"<p class='m'>{Z_P1}</p>")
    a("<h2>2. Półwysep: W1 czy W2</h2>")
    a("<div class='g2'>" + "".join(fig(o(n), c) for n, c in (("W1_b_od_stolu", "W1 od stołu"), ("W2_b_od_stolu", "W2 od stołu"), ("W1_c_od_zlewu", "W1 od zlewu: plecy witryny zasłaniają małe AGD"), ("W2_c_od_zlewu", "W2 od zlewu"))) + "</div>")
    a(tab(["Kryterium", "W1 — witryna", "W2 — bez witryny", "Lepszy"], ocena(W1, W2), [18, 37, 37, 8]))
    a("<p><b>Blat 240 × 100 cm</b> jest w obu wariantach. Trzy szafki po 80 cm z bokami mają 243,8 cm i wystawałyby poza blat, dlatego mają po 78 cm. W W1 poza obrysem blatu leży tylko kieszeń zasłony (17 cm przy ścianie); w W2 nic poza hokerami.</p>")
    a("<p><b>Zasłona w W1</b> musi być jednoczęściowa. Jej pakiet policzyłem z danych systemu wzorcowego: 23 cm na metr szyny, razem ok. 85 cm, głębokość fali 12 cm. Kieszeń ma 98 × 17 cm. Po wyborze tkaniny trzeba to sprawdzić próbką.</p>")
    a("<h2>3. Ściana: kącik kawowy, lodówka, spiżarnia, piekarnik, schody</h2>")
    a(fig(o("E1_elewacja_zamknieta", 1900), "Wszystkie fronty w jednej płaszczyźnie; wspólne linie: cokół 10, blat 91, podział 220, góra 278 cm", "sz"))
    a(fig(o("E2_elewacja_otwarta", 1900), "Ta sama ściana z otwartymi frontami", "sz"))
    a("<ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "**Kącik kawowy** ma 96 cm blatu od trzpienia do lodówki i 67 cm do okna. Nad ekspresem zostają 33 cm na wyjęcie zbiornika wody. Ekspres i czajnik mają osobne obwody.",
        f"**Lodówka** stoi we wnęce 90 cm, bo instrukcja Haier wymaga 10 cm luzu z każdej strony. Drzwi wystają 13,5 cm przed fronty. Zawias jest z lewej: przy prawym otwarte drzwi zostawiałyby w wejściu 23 cm, teraz zostaje {L_(pa['drzwi lodówki otwarte 90°'])} cm.",
        f"**Drzwi spiżarni** otwierają się do kuchni i odstawiają przed piekarnik na 150°. Wejście ma wtedy {L_(pa['drzwi spiżarni odstawione 150°'])} cm (W1) lub {L_(pb['drzwi spiżarni odstawione 150°'])} cm (W2). Piekarnika nie da się w tym czasie otworzyć.",
        "**Trzpień T-0.2** zostaje. Zabiera kącikowi 14,8 × 48 cm w samym narożniku i jest obłożony jak reszta ściany.")) + "</ul>")
    a("<div class='g2'>" + "".join(fig(o(n), c) for n, c in (("04_kacik_kawowy", "Kącik kawowy"), ("05_lodowka_otwarta", "Lodówka otwarta"), ("06a_spizarnia_zamknieta", "Wejście do spiżarni zamknięte"), ("07_spizarnia_otwarta", "Wejście otwarte, skrzydło na 150°"))) + "</div>")
    a("<h2>4. Spiżarnia</h2>")
    a("<div class='g2'>" + "".join(fig(o(n), c) for n, c in (("08a_spizarnia_blat", "Blat L: zakupy przy oknie do garażu, urządzenia po prawej"), ("08b_spizarnia_regaly", "Regał po lewej stronie wejścia"))) + "</div>")
    a("<p>Zakupy trafiają z garażu przez okno na blat. Po lewej jest regał 180 × 248 cm, po prawej mikrofalówka, robot planetarny i AirFryer, pod blatem mała lodówka. Pierwsza półka nad urządzeniami wisi 65 cm nad blatem, więc robot otwiera się do góry. Razem jest 25,6 m półek. Urządzenia są rozdzielone na trzy obwody; AirFryer i mikrofalówka mogą pracować jednocześnie.</p>")
    a("<h2>5. Zabudowa pod schodami i robot</h2>")
    a("<div class='g2'>" + "".join(fig(o(n), c) for n, c in (("09_schody_zamkniete", "Zamknięta"), ("10b_schody_otwarte_na_wprost", "Otwarta"), ("13b_robot_serwis", "Garaż robota otwarty"), ("13c_robot_wyjezdza", "Robot wyjeżdża przez otwór przy posadzce"))) + "</div>")
    a("<p>Od kuchni w stronę wejścia na schody: panel z tabletem i przyciskami, szafa gospodarcza 100 cm, garaż robota 60 cm i dwa głębokie moduły wysuwne. Stacja stoi za frontem, a robot wyjeżdża przez otwór 48 × 16 cm. Mieszczą się stacje do 46 × 70 × 90 cm, więc model można kiedyś wymienić. Pod garażem biegnie już kolektor kanalizacji z projektu sanitarnego, dlatego odpływ jest krótki; woda i odpływ to jednak zmiana tego projektu.</p>")
    a("<p>Rozważyłem też wnękę otwartą, pralnię, spiżarnię i garderobę. Pralnia jest rezerwą: ma wodę i odpływ, ale drzwi musiałyby być stale otwarte. Porównanie jest na P2-13.</p>")
    a("<h2>6. Sterowanie, prąd, pies</h2><ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "**Jeden tablet** w panelu przy schodach. Drugi (dawny PN4) jest zbędny; w holu zostaje tylko puszka z kablami.",
        "**Sześć przycisków** w dwóch miejscach: główne, robocze, półwysep, dekoracyjne, nocne, wyłącz kuchnię. Pięć pierwszych działa bez sieci i bez Home Assistant. Ostatni gasi lampę nad półwyspem i światło główne przez sieć lokalną.",
        "**Prąd**: jeden nowy obwód (półwysep, RA-Q29). Komplet zmian do rev3 jest w zestawieniach; rev2 nie zmieniałem.",
        "**Pies**: miski przy ścianie WC, 4,2 m od garażu robota, poza przejściami; legowisko w kącie salonu przy tarasie.")) + "</ul>")
    a("<div class='g2'>" + "".join(fig(o(n), c) for n, c in (("11a_wieczor_gotowanie", "Wieczór, scena Gotowanie"), ("11b_wieczor_kolacja", "Wieczór, scena Kolacja"))) + "</div>")
    a("<h2>7. Słabe miejsca, o których trzeba wiedzieć</h2><ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        f"Otwarty piekarnik zwęża wejście do kuchni do {L_(pa['piekarnik otwarty'])} cm (W1) lub {L_(pb['piekarnik otwarty'])} cm (W2). Wynika to z piekarnika po prawej stronie drzwi i blatu 240 cm.",
        f"Drzwi spiżarni otwarte na 90° zamykają wejście ({L_(pa['drzwi spiżarni otwarte 90°'])} lub {L_(pb['drzwi spiżarni otwarte 90°'])} cm). Trzeba je odstawiać na 150°.",
        "W W1 pierwsza osoba przy półwyspie ma przed sobą 36 cm blatu i szkło witryny.",
        "Robot potrzebuje przed otworem ok. 1 m; przy krzesłach jest 88 cm, więc krzesło naprzeciw otworu trzeba dosuwać.",
        "Między zlewem a płytą jest 64 cm blatu, jak w P1.")) + "</ul>")
    a("<h2>8. Co sprawdziłem</h2>")
    zle = lambda K: (sum(x["wynik"] == "BŁĄD" for x in K), sum(x["wynik"] == "UWAGA" for x in K))
    K1, K2 = kinematyka.sprawdz(W1), kinematyka.sprawdz(W2)
    wi = [["Przebudowa z danych", f"{ok}/{len(t)} kroków OK"],
          ["Koordynacja: kolizje, strefy, ergonomia, światło", "; ".join(f"{w}: {len(ko[w])} sprawdzeń, {zle(ko[w])[0]} błędów, {zle(ko[w])[1]} uwag" for w in ko)],
          ["Otwieranie frontów, drzwi i szuflad", f"W1: {len(K1)} ruchów, W2: {len(K2)} ruchów, kolizji {sum(bool(k['kolizje']) for k in K1 + K2)}"],
          ["IFC4", "; ".join(f"{w}: {ifc[w]['bledy_schematu']} błędów schematu, {sum(ifc[w]['ids'].values())}/{len(ifc[w]['ids'])} wymagań IDS" for w in ifc)],
          ["Zgodność dane – IFC – rysunki – sceny – zestawienia", "; ".join(f"{w}: {sum(x['Wynik'] == 'OK' for x in sp[w])}/{len(sp[w])}" for w in sp)],
          ["Stolarka w FreeCAD", f"{sum(c['plyt'] for c in fc)} płyt, przenikań {sum(len(c['przenikanie']) for c in fc)}"],
          ["Automatyka", f"{len(au)} sprawdzeń, błędów {sum(x['Wynik'] != 'OK' for x in au)}; konfiguracje przyjęte przez ESPHome"],
          ["Arkusze", f"{len(ry)} szt., uwag kontroli {sum(int(x['Uwagi']) for x in ry)}; każdy obejrzany po wydruku"],
          ["Test samych kontroli", "28 celowych błędów i alarmów, wszystkie rozpoznane; 8 przypadków nowych w P2"]]
    a(tab(["Sprawdzenie", "Wynik"], wi, [36, 64]))
    a("<p>Automat nie wystarcza. Obejrzałem wszystkie rysunki i obrazy, a projekt przeszedłem kolejno z pięciu perspektyw:</p>")
    a(tab(["Perspektywa", "Co sprawdziłem", "Co poprawiłem", "Co zostaje"], QA, [12, 26, 34, 28]))
    a("<h2>9. Czego nie zrobiłem i czego nie wiem</h2><ul>" + "".join(f"<li>{md(x)}</li>" for x in (
        "Zdjęcie referencyjne drzwi nie dotarło. Po jego otrzymaniu porównam sposób otwierania, podział frontu i pochwyt.",
        "Lodówka, piekarnik, płyta, okap, zmywarka, mała lodówka, młynek, stacja robota i sprzęt spiżarni to modele zastępcze. Zawias lodówki i podział jej frontów przyjąłem ze zdjęć.",
        "Nie policzyłem kosztów: nie ma ofert.",
        "Wody i odpływu stacji, przesunięcia pionu S1 i klasy okna O11 nie zatwierdzili projektanci branżowi. Pozycja trójnika na kolektorze wynika z rysunku, nie z niwelacji.",
        "Nie sprawdziłem, czy istnieje okno rozwierane EI 30 z samozamykaczem w wymiarze 92 × 110 cm.",
        "Zasięgu Wi-Fi w zamkniętej wnęce i hałasu stacji nie da się ocenić z modelu.",
        "Połączenie z FreeCAD przez MCP nadal nie działa na tym komputerze; stolarkę sprawdziłem przez FreeCAD uruchamiany z wiersza poleceń.")) + "</ul>")
    a("<h2>10. Zmiany P1 → P2</h2>")
    a(tab(["Nr", "Gdzie", "Było", "Jest / propozycja", "Powód", "Status"], [[r["id"], r["gdzie"], r["bylo"], r["jest"], r["dlaczego"], r["status"]] for r in rej], [6, 13, 19, 28, 22, 12], "ma"))
    a("<h2>11. Pliki</h2>")
    a(tab(["Katalog", "Zawartość"], [["`PDF`, `DWG`", f"{arkuszy} arkuszy i komplet `Komplet_rysunkow_P2.pdf`"], ["`IFC`", "modele domu w wariantach W1 i W2, projekt Bonsai"], ["`Wizualizacje`", "obrazy PNG oraz sceny Blender obu wariantów"], ["`Zestawienia`", "osobno dla W1 i W2: wyposażenie, rozkrój, okucia, podłączenia, zmiany do rev3"], ["`Stolarka CAD`", "FCStd i STEP każdego ciągu (W1)"], ["`Automatyka`", "konfiguracje ESPHome i sceny Home Assistant"], ["`Kontrola`", "wyniki sprawdzeń, rejestr decyzji"]], [22, 78]))
    a("<h2>12. Źródła</h2><ul class='zr'>" + "".join(f"<li>{md(x)}</li>" for x in (
        "[Haier HTW7720DNGB / DNGW — instrukcja PL](https://www.avans.pl/products/files/60/6061628/instrukcja-obslugi-HAIER-HTW7720DNGW.pdf): wymiary, odstępy, odwracalne drzwi", "[Haier HTW7720DNGW — alza.cz](https://www.alza.cz/haier-htw7720dngw-3d-70-series-7-d12792146.htm)",
        "[Roborock Qrevo — wymiary robota i stacji](https://au.roborock.com/pages/roborock-q-revo)", "[Roborock S8 Max Ultra, Refill & Drainage — instrukcja](https://support.roborock.com/hc/en-us/article_attachments/31712913136025): próg, odpływ, ciśnienie", "[Dreame X50 Ultra](https://global.dreametech.com/products/x50-ultra)", "[Roborock S8 MaxV Ultra — rtings](https://rtings.com/robot-vacuum/reviews/roborock/s8-maxv-ultra)",
        "[Bosch Spotless Built-In — robot w cokole](https://media3.bosch-home.com/Documents/29233107_Spotless_BuiltIn_Salesfolder_Robotics_PL.pdf)", "[Simonswerk TECTUS TE 540 3D A8](https://cdn.mediavalet.com/usva/bridgeportworldwide/J5vrb0LzxkaCIicbayqmMQ/EgAWN2OPL06MmgiIJIDflA/Original/TE-540-3D-A8_SIMONSWERK_SpecSheet.pdf)",
        "[Silent Gliss 6010 — pakiet zasłony](https://thehomeofinteriors.co.uk/wp-content/uploads/Silent-Gliss-Curtain-Track-6010.pdf)", "Warunki techniczne 2026 (Dz.U. 2026 poz. 1579) § 104, 287, 292")) + "</ul>")
    a("<p class='m'>Pozostałe źródła wymiarów: <code>Srodowisko/biblioteka/katalog.yaml</code>. Dokumenty projektu: PB, PW konstrukcji, Projekt sanitarny, PW rev2, E0–E6, ankieta.</p>")
    css = inspect.getsource(raport.main).split('css = """')[1].split('"""')[0]
    h = S.WYJ["rob"] / "raport.html"
    h.write_text(f"<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><title>Rewizja P2: kuchnia, spiżarnia i zabudowa pod schodami</title><style>{css}</style></head><body>{''.join(H)}</body></html>", encoding="utf-8")
    cel = S.PILOT / "Raport_P2.pdf"
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={S.WYJ['rob'] / 'edge'}", f"--print-to-pdf={cel}", h.as_uri()], check=True, capture_output=True, timeout=180)
    print(cel.name, f"{cel.stat().st_size / 1e6:.1f} MB", len(pymupdf.open(cel)), "stron")


if __name__ == "__main__":
    main()
