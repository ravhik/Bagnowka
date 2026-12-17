# -*- coding: utf-8 -*-
"""Raport etapu P1 (BIM budynku + pilotaż kuchni 1.11) → Raport_P1_BIM_i_kuchnia.pdf oraz Kontrola/rejestr_decyzji.csv. Liczby czytane z wyników ostatniej przebudowy."""
import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import pymupdf
import yaml
from PIL import Image

from bagnowka import sciezki as S, warianty
from raport import EDGE, czyt, fig, md, obraz, pdf, tab

DECYZJE = [  # (nr, decyzja, rekomendacja, dlaczego / co się stanie bez decyzji, kto, termin)
    ("D1", "**Standard pilotażu**: sposób rysowania, opisu i wizualizacji", "zaakceptować lub nanieść uwagi na komplecie K-01…K-14", "bez tego nie zaczynam kolejnych pomieszczeń", "inwestor", "teraz"),
    ("D2", "**Układ kuchni**: wariant A albo B (K-13)", "A — urządzenia zostają na miejscach z E5", "B daje 94 cm blatu przy oknie zamiast 64, ale zostawia 32 cm za płytą i zmienia przyjęte E5", "inwestor", "teraz"),
    ("D3", "**Kącik kawowy**: nisza z szafką i LED w narożu (P-30)", "tak", "odpowiada ankiecie („w rogu, podświetlany”) i zasłania trzpień T-0.2", "inwestor", "teraz"),
    ("D4", "**Trzpień T-0.2** wystaje 14,8 cm w kuchnię (P-25)", "zapytać, czy może się cofnąć do pomieszczenia 1.14", "projekt działa w obu przypadkach; po wylaniu trzpienia decyzji nie da się cofnąć", "konstruktor", "przed zbrojeniem parteru"),
    ("D5", "**Przepust Ø220 w stropie** pod kanał okapu i otwór Ø180 w ścianie pod nawiew (P-33, P-34)", "wpisać do PW konstrukcji", "brak na rysunku K-2; kucie w gotowym stropie jest droższe i ryzykowne", "konstruktor, projektant IS", "przed betonowaniem stropu"),
    ("D6", "**Drzwi tarasowe O7**: zawias od wschodu (P-29)", "zmienić przed zamówieniem stolarki", "otwarte skrzydło zasłania szafkę i część płyty; wariant B bez tego odpada", "inwestor, dostawca okien", "przed zamówieniem okien"),
    ("D7", "**Skrócenie ramienia trzpienia T-0.8 o 10 cm** po przesunięciu okna O1 (P-38)", "potwierdzić obliczeniowo", "skutek przyjętej w E5 zmiany okna, którego nikt nie zgłosił konstruktorowi", "konstruktor", "przed zbrojeniem parteru"),
    ("D8", "**Czujka zbicia szkła** zamiast kontaktronu na O1 (P-32)", "tak, na tym samym przewodzie", "okno jest stałe, kontaktron nic by nie wykrył", "inwestor", "przed zamówieniem SSWiN"),
    ("D9", "**Bateria BLANCO i filtr Aquaphor** (P-09, z P0)", "wybrać jeden system wody filtrowanej", "producent dopuszcza tę baterię z własną filtracją", "inwestor", "przed zakupem"),
    ("D10", "**Modele AGD**: piekarnik, płyta, zmywarka, okap", "wybrać przed rysunkami warsztatowymi", "w projekcie są modele zastępcze; od modelu zależą wnęki, moc i wentylacja", "inwestor", "przed zamówieniem zabudów"),
    ("D11", "**Data wniosku o pozwolenie** (z P0)", "podać datę", "od niej zależy, czy obowiązują warunki techniczne 2026, czy 2002", "inwestor", "teraz"),
]

QA = [  # (perspektywa, co sprawdzono, co znaleziono i poprawiono, co zostaje)
    ("Architekt wnętrz", "proporcje podziałów, osie, linie poziome, materiały na renderach, kompozycja arkuszy",
     "pas 10 cm malowanej ściany pod okapem (P-37); oprawa Ku1e nad szafką (P-35); trójkąt roboczy liczony inaczej na dwóch arkuszach; deska na płycie i owoce przenikające misę na renderach",
     "dąb na renderach jest fotografią podobnej okleiny, nie próbki Turner Oak — kolor zatwierdzić na próbce"),
    ("Użytkownik", "droga zakupy → stół, zmywarka – talerze, dzieci przy szufladach, pies, sprzątanie, ekspres",
     "sztućce z dolnej szuflady przeniesione na górę (P-27); kosze wysuwane z frontem (P-28); miejsce na miski psa (P-31); gniazdo zmywarki i filtra dostępne bez demontażu",
     "64 cm blatu między zlewem a płytą to minimum; przy otwartej zmywarce zostaje 60 cm przejścia"),
    ("Stolarz", "35 ruchów frontów w 4 położeniach, przenikanie 188 płyt (FreeCAD), prowadnice NL 500, szczeliny",
     "drzwi lodówki mogły ocierać o boczki wnęki (P-39); otwarta szczelina 2,2 cm w narożu (P-40); kratka słupka narysowana 5 cm przed cokołem i za mały dopływ powietrza do płyty (P-42)",
     "rysunek warsztatowy z wymiarami płyt powstanie po pomiarze z natury i wyborze AGD; na teraz jest rozkrój CSV i STEP"),
    ("Elektryk", "każdy punkt: obwód, aparat, przewód, kabel, adres; obciążenie; dostęp; ESPHome",
     "ekspres i czajnik na jednym B16 (ok. 17 A) — rozdzielone (P-41); nawiew kompensacyjny byłby zimą stale otwarty — dodany przekaźnik prądowy; brak zasilania wentylatora dachowego w rev2 (P-33)",
     "moce ekspresu i czajnika przyjęte jako typowe; długości kabli szacunkowe; pomiar impedancji po stronie wykonawcy"),
    ("Instalator", "podejścia, syfon i kosze, filtr, odległość gniazd od wody, okap, kompensacja",
     "Ø160 nie mieści się w cokole 10 cm (P-33); odsadzka kanału okapu wchodziła w żelbet — przesunięta do warstwy EPS (detal D6)",
     "opory okapu i dobór wentylatora po wyborze modelu; wymiar kolan sprawdzić z katalogu"),
]


def main():
    Q, V = S.WYJ["qa"], S.WYJ["viz"]
    t, sp, ko, ry, au = (czyt(Q / f"{n}.csv") for n in ("wyniki_testow", "spojnosc", "kontrola_koordynacyjna", "kontrola_rysunkow", "automatyka"))
    bim = json.loads((Q / "roznice_bim.json").read_text(encoding="utf-8"))
    ifc = json.loads((Q / "ifc_walidacja.json").read_text(encoding="utf-8"))
    pr = yaml.safe_load((S.DANE / "projekt.yaml").read_text(encoding="utf-8"))
    kat = yaml.safe_load((S.BIBL / "katalog.yaml").read_text(encoding="utf-8"))
    zp, zo, zm = (czyt(S.WYJ["csv"] / f"zmiany_el_{n}.csv") for n in ("punkty", "obwody", "moduly"))
    fc = json.loads((S.WYJ["stol"] / "freecad_kontrola.json").read_text(encoding="utf-8"))["ciagi"]
    rej = [r for r in pr["rejestr_zmian"] if int(r["id"][2:]) >= 25]
    with open(Q / "rejestr_decyzji.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f, delimiter=";").writerows([["Nr", "Decyzja", "Rekomendacja", "Uzasadnienie", "Kto", "Termin", "Decyzja inwestora", "Data"]] + [[str(c).replace("**", "") for c in d] + ["", ""] for d in DECYZJE])
    H = []
    a = H.append
    ok = sum(x["Wynik"] == "OK" for x in t)
    a("<h1>Model BIM domu i pilotaż kuchni 1.11</h1>")
    a(f"<p class='sub'>Raport dla inwestora · rewizja {pr['projekt']['rewizja']} · {pr['projekt']['data']}</p>")
    a(f"<p class='lead'>Powstał model IFC całego domu, porównany z projektem budowlanym i konstrukcją, oraz kompletny projekt kuchni: 14 arkuszy, 9 wizualizacji, zestawienia, pliki dla stolarza i zestaw zmian elektrycznych. Przebudowa z danych ma {ok} z {len(t)} kroków z wynikiem OK. "
      "Rekomenduję wariant A: urządzenia zostają tam, gdzie ustaliliśmy w E5, a zmienia się to, co w nim przeszkadzało. Najpilniejsze są dwa pytania do konstruktora — trzpień T-0.2 i przepust w stropie — bo po betonowaniu nie da się ich załatwić tanio.</p>")
    a(fig(obraz(Image.open(V / "K1_od_jadalni.png"), 1900), "Kuchnia od strony jadalni, wariant A (Blender Cycles, model w skali 1:1)", "sz"))
    a("<h2>1. Decyzje</h2>")
    a(tab(["", "Decyzja", "Rekomendacja", "Dlaczego", "Kto", "Kiedy"], DECYZJE, [5, 23, 20, 25, 12, 15]))
    a("<h2>2. Kuchnia — co zmieniam i dlaczego</h2>")
    W = {k: warianty.miary(v) for k, v in warianty.wszystkie().items()}
    f = lambda v, n=0: f"{v:.{n}f}".replace(".", ",")
    a("<p>Układ E5 (L z półwyspem, zlew pod oknem, wysoka zabudowa od północy) jest dobry i go zachowuję. Słabe miejsca były w środku: sztućce przy podłodze, kosze obok filtra za podwójnymi drzwiami, martwy narożnik i brak kącika kawowego, o który prosiła ankieta. Model BIM pokazał też coś, czego nie widać na żadnym rysunku wnętrz — żelbetowy trzpień wystający w naroże kuchni.</p>")
    a(tab(["Miara z modelu", "E5 / P0", "A — rekomendowany", "B — płyta 30 cm na płd."], [[n, *(f(W[k][q], d) + " " + j for k in ("W0", "A", "B"))] for n, q, j, d in (("Blat zlew – płyta", "blat_zp", "cm", 0), ("Blat za płytą, płd.", "blat_pld", "cm", 0), ("Wolny blat zlew – naroże płn.", "blat_pln", "cm", 0), ("Przejście robocze", "przejscie", "cm", 0), ("Trójkąt roboczy", "trojkat", "m", 1), ("Szuflady", "szuflady", "szt.", 0), ("Dna szuflad razem", "dno", "m²", 1))], [34, 20, 23, 23]))
    a("<p><b>Okno O1 i zmywarka.</b> Sprawdziłem historię ustaleń: szkic i E1 miały zmywarkę między zlewem a płytą; obowiązuje późniejsze, przyjęte E5 rev. B — okno stałe 170 × 137 w osi zlewu, parapet równy z blatem, zmywarka po północnej stronie zlewu. Tak jest w modelu.</p>")
    a("<div class='g2'>" + "".join(fig(obraz(Image.open(V / f"{n}.png"), 1300), o) for n, o in (("K2_ciag_roboczy", "Główny ciąg roboczy"), ("K3_polwysep_i_zabudowa", "Półwysep i wysoka zabudowa"), ("K4_kacik_kawowy", "Kącik kawowy"), ("K8_szuflady", "Otwarte szuflady i segregacja"), ("K5_wieczor_gotowanie", "Wieczór, scena Gotowanie"), ("K6_wieczor_kolacja", "Wieczór, scena Kolacja"))) + "</div>")
    a("<p class='m'>Wieczorem świecą tylko oprawy z projektu, z mocą i poziomami scen. Ogród za oknem wg E6 rev. H, uproszczony; dalsze tło ze zdjęcia. Lodówka, zlew, bateria, filtr, sortownik i ekspres mają wymiary konkretnych produktów; płyta, piekarnik, zmywarka, okap, czajnik i hokery to modele zastępcze.</p>")
    a("<h2>3. Model BIM budynku</h2>")
    kn = ifc["kondygnacje"]
    a(f"<p><code>Bagnowka_budynek_P1.ifc</code> (IFC4): fundamenty, parter, piętro i dach; {sum(ifc['elementy'].values())} elementów, {ifc['pomieszczenia']} pomieszczenia, {ifc['systemy']} systemów instalacyjnych. Ściany, stropy, trzpienie, wieńce i nadproża, więźba, połacie, ścianki kolankowe, schody, komin, kominek, okna i drzwi z kierunkiem otwierania, przybory i urządzenia stałe. Osie, współrzędne i identyfikatory jak w dotychczasowych projektach. Walidacja: {ifc['bledy_schematu']} błędów schematu i reguł EXPRESS, {sum(ifc['ids'].values())} z {len(ifc['ids'])} wymagań IDS spełnionych; plik otwarty niezależnie w Bonsai.</p>")
    bi = S.WYJ["rob"] / "bim"
    a("<div class='g2'>" + "".join(fig(obraz(Image.open(bi / f"bim_{n}.png"), 1100), o) for n, o in (("elewacja_SW", "Widok od południowego zachodu"), ("konstrukcja", "Konstrukcja: fundamenty, trzpienie, strop, więźba"), ("parter", "Parter po zdjęciu stropu"), ("pietro", "Piętro po zdjęciu dachu"))) + "</div>")
    gr = {}
    for w in bim:
        if w["grupa"] != "różnica w dokumentach":
            g = gr.setdefault(w["grupa"], [0, 0])
            g[w["wynik"] != "OK"] += 1
    op = {"rzut": "linie ścian z rzutów CAD (PB) co 5 cm", "powierzchnia": "powierzchnie pomieszczeń z PB", "rzędna": "stropy, kalenice, okapy, komin, fundamenty", "konstrukcja": "trzpienie, ławy i stopy z PW K", "otwór": "szerokość i wysokość okien, drzwi, bramy", "BIM": "osadzenie stolarki, przypisanie do kondygnacji, brak obiektów zastępczych"}
    a("<h3>Porównanie z dokumentacją</h3>" + tab(["Grupa", "Co porównano", "Zgodne", "Do wyjaśnienia"], [[g, op.get(g, ""), str(v[0]), str(v[1])] for g, v in gr.items()], [16, 54, 14, 16]))
    rz = [w for w in bim if w["grupa"] == "rzut"]
    a(f"<p>Na rzutach {rz[0]['wartosc_ifc'].split(' w ')[0]} (parter) i {rz[1]['wartosc_ifc'].split(' w ')[0]} (piętro) punktów linii CAD leży w odległości do 6 mm od ścian modelu; reszta to znane różnice z tabeli niżej i symbole 2D. Nałożenie obejrzałem — plik <code>Kontrola/Nalozenie_IFC_na_CAD.pdf</code>.</p>")
    a("<h3>Powierzchnie i konstrukcja wymagające wyjaśnienia</h3>" + tab(["Element", "Dokument", "Model", "Różnica", "Przyczyna"], [[w["element"], w["wartosc_dok"], w["wartosc_ifc"], w["odchylka"], (w["uwaga"] or "—").replace("T-0.7: 3081 mm", "T-0.7: nieodczytany z PDF")] for w in bim if w["grupa"] in ("powierzchnia", "konstrukcja") and w["wynik"] != "OK"], [24, 11, 14, 17, 34], "ma"))
    a("<h3>Sprzeczności między dokumentami</h3>" + tab(["Nr", "Dokumenty", "Przyjęto w modelu", "Skutek, kto wyjaśnia"], [[w["element"], w["dokument"], w["wartosc_ifc"], w["uwaga"]] for w in bim if w["grupa"] == "różnica w dokumentach"], [20, 34, 18, 28], "ma"))
    a("<h2>4. Rysunki</h2>")
    from bagnowka import arkusze_kuchnia  # noqa: F401
    AR = [("K-01", "Rzut funkcjonalny w kolorze, widok z góry", "1:20"), ("K-02", "Rzut techniczny z wymiarami i rzut górnej zabudowy", "1:25, 1:50"), ("K-03", "Rzut ergonomiczny: otwieranie, przejścia, zasięg", "1:25"), ("K-04", "Rozwinięcia A, B i ciąg bez frontów", "1:20"), ("K-05", "Rozwinięcia C, D, E", "1:20"), ("K-06", "7 przekrojów przez zabudowę", "1:20"), ("K-07", "Wnętrza szafek i szuflad z zawartością", "1:20"),
          ("K-08", "Elektryka: punkty i pełne powiązania", "1:25"), ("K-09", "Oświetlenie, urządzenia sufitowe, obliczenia, sceny", "1:25"), ("K-10", "Wod-kan i wentylacja", "1:25"), ("K-11", "Schemat podłączeń do rozdzielnic i automatyki", "—"), ("K-12", "7 szczegółów montażowych", "1:5, 1:10"), ("K-13", "Porównanie wariantów", "1:25"), ("K-14", "Zestawienia", "—")]
    a(tab(["Arkusz", "Treść", "Skala (A2)"], AR, [14, 66, 20]))
    a("<div class='g2'>" + "".join(fig(obraz(pdf(n), 1500), o) for n, o in (("K-01", "K-01 — rzut funkcjonalny"), ("K-02", "K-02 — rzut techniczny"), ("K-04", "K-04 — rozwinięcia"), ("K-06", "K-06 — przekroje"), ("K-08", "K-08 — elektryka"), ("K-12", "K-12 — szczegóły"))) + "</div>")
    a("<h2>5. Zmiany elektryczne wynikające z pilotażu</h2>")
    n_ = sum(x["Rodzaj zmiany"] == "NOWY" for x in zp)
    b_ = sum(x["Rodzaj zmiany"] == "bez zmian" for x in zp)
    a(f"<p>Porównałem dane kuchni z projektem rev2: {len(zp)} punktów, w tym {n_} nowych, {len(zp) - n_ - b_} zmienionych i {b_} bez zmian. Rev2 i Smart Home zostają nietknięte — to materiał do rev3. Pełna tabela z kablami i adresami: <code>Zestawienia/zmiany_el_punkty.csv</code>.</p>")
    a(tab(["ID", "Zmiana", "rev2", "P1", "Obwód", "Kabel", "Co i dlaczego", "Status"], [[x["ID"], x["Rodzaj zmiany"], x["rev2: x; y; h [cm]"], x["P1: x; y; h [cm]"], x["Obwód"], x["Kabel"], x["Co i dlaczego"] + (f" ({x['Rejestr']})" if x["Rejestr"] != "—" else ""), x["Status"]] for x in zp if x["Rodzaj zmiany"] != "bez zmian"], [8, 12, 13, 14, 11, 11, 18, 13], "ma"))
    a(tab(["Obwód", "Odbiory w rev2", "Odbiory po pilotażu"], [[x["Obwód"], x["rev2: odbiory"], x["P1: odbiory"]] for x in zo if x["Zmiana"] != "bez zmian"], [12, 44, 44], "ma"))
    a(tab(["Moduł", "Było", "Jest", "Wolne"], [[x["Moduł"], x["rev2: było"], x["P1: jest"], x["Wolne"]] for x in zm], [18, 30, 36, 16], "ma"))
    a(f"<p>Sprawdzone: prąd i przewód, spadek napięcia, pętla zwarcia, RCD, moc jednoczesna, adresy wejść i wyjść, poziomy scen ({len(au)} sprawdzeń, {sum(x['Wynik'] != 'OK' for x in au)} błędów); cztery konfiguracje ESPHome przeszły walidację.</p>")
    a("<h2>6. Kontrola jakości z pięciu stron</h2><p>Kontrolę robiłem ja, jako osobny przegląd po zakończeniu rysowania. Nie zastępuje ona sprawdzenia przez uprawnionego projektanta ani wykonawców.</p>")
    a(tab(["Kto patrzy", "Na co", "Co znalazłem i poprawiłem", "Co zostaje"], QA, [13, 24, 37, 26]))
    uw = [q for q in ko if q["wynik"] == "UWAGA"]
    a("<h3>Wyniki automatyczne</h3>" + tab(["Krok", "Co sprawdza", "Wynik", "Czas"], [[x["Krok"], x["Co sprawdza"], x["Wynik"], x["Czas"]] for x in t], [26, 54, 10, 10], "ma"))
    a(f"<p>Koordynacja: {len(ko)} sprawdzeń, {sum(q['wynik'] == 'BŁĄD' for q in ko)} błędów, {len(uw)} uwag. Rysunki: {sum(int(x['Wymiary']) for x in ry if x['Arkusz'].startswith('K'))} wymiarów, {sum(int(x['Napisy']) for x in ry if x['Arkusz'].startswith('K'))} napisów, {sum(int(x['Uwagi']) for x in ry)} uwag. Zgodność dane – IFC – Bonsai – DXF – scena – zestawienia: {sum(x['Wynik'] == 'OK' for x in sp)} z {len(sp)} porównań. FreeCAD: {sum(c['plyt'] for c in fc)} płyt, {sum(len(c['przenikanie']) for c in fc)} przenikań.</p>")
    a("<h3>Uwagi przyjęte świadomie</h3>" + tab(["Miejsce", "Jest / zalecenie"], [[q["opis"], f"{q['wartosc']} / {q['wymog']}"] for q in uw], [60, 40]))
    a("<h2>7. Narzędzia — co naprawdę działa</h2>")
    a(tab(["Narzędzie", "Sprawdzenie", "Wynik"], [
        ["CADCraft MCP", "otwarcie DXF, zapis DWG, druk PDF 1:1 wszystkich arkuszy", "działa; nie drukuje obrazów rastrowych — zdjęcia na K-01 i K-07 podkłada skrypt, w DWG są odnośnikami"],
        ["Blender + Cycles", "sceny, rendery, plik .blend", "działa (tryb CUDA)"],
        ["Blender MCP", "pełna ścieżka na osobnym Blenderze 5.2 w tle", "działa; w Twoim otwartym Blenderze 5.3 nie ma dodatku MCP, więc połączenie z nim nie działa"],
        ["Bonsai, IfcOpenShell", "budowa, zapis, ponowne otwarcie, walidacja", "działa"],
        ["FreeCAD bez okna", "bryły, STEP, kontrola przenikania", "działa"],
        ["FreeCAD MCP", "połączenie i lista narzędzi", "**częściowo**: AVG przerabia odpowiedzi serwera i Claude ich nie rozumie. Napisałem pośrednika, przez który łączność działa, ale wykonania polecenia nie potwierdziłem — wymaga Twojej zgody w oknie FreeCAD. Plik `.mcp.json` zostawiłem bez zmian; jest w nim jawny token — bezpieczniej trzymać go w zmiennej środowiskowej"],
        ["ESPHome", "walidacja konfiguracji", "działa"]], [20, 36, 44]))
    a("<h2>8. Czego nie zrobiłem i czego nie sprawdziłem</h2><ul>")
    zas = sum(k["wer"] == "referencyjne" or "referencja" in str(k["model"]) for k in kat.values())
    for x in ("**Odstępy wentylacyjne lodówki Haier i piekarnika** — nie znalazłem ich w dostępnych kartach; w projekcie są 3,7 cm z tyłu i 9 cm nad lodówką, do potwierdzenia w instrukcji.",
              "**Okap**: brak modelu, więc nie policzyłem oporów ani wentylatora.",
              "**Rysunek warsztatowy** z pełnym zwymiarowaniem płyt — po pomiarze z natury i wyborze AGD. Na dziś jest rozkrój, okucia i STEP.",
              "**Kosztów** nie podaję — nie mam aktualnych ofert.",
              "**Otwory pod okap i nawiew** są na arkuszach kuchni i w rejestrze, ale nie wyciąłem ich w stropie i ścianie modelu IFC, bo konstruktor ich jeszcze nie zatwierdził.",
              "**Trzpień T-0.1b/1** (24 × 24) wystaje ok. 12 cm ze ścianki spiżarni do pomieszczenia technicznego 1.14. Kuchni nie dotyczy; trzeba go uwzględnić przy ustawianiu rozdzielnic i szafy RACK.",
              "**Dwa trzpienie parteru**: T-0.1/6 różni się o 43 mm między rysunkami K-1 i K-2, a T-0.7 nie dał się odczytać automatycznie z rysunku; sprawdzić na PW K.",
              "**Strona zawiasów 8 okien** nie jest podana w projekcie budowlanym (elewacje A07, A08); w modelu zapisałem to wprost — ustalić przy zamówieniu stolarki.",
              "**Trasy kabli i rur** poza kuchnią i poza szafkami nie są w modelu; kolizji z pętlami ogrzewania nie sprawdzałem.",
              f"**Biblioteka**: {zas} z {len(kat)} obiektów to modele zastępcze.",
              "**Pozostałe pomieszczenia**: w modelu są ściany, stolarka i stałe przybory, bez projektu wnętrz. Nie zaczynam ich przed akceptacją.",
              "**Wydanie P0**: przy sprawdzaniu środowiska skrypt zapisał ponownie zestawienia i wyniki kontroli w katalogu „Pilotaz strefa dzienna” — z niezmienionych jeszcze danych. Rysunków, IFC i renderów P0 nie ruszałem. Kopia danych i generatorów P0 jest w `_archiwum`.",
              "**Podpisy**: pola projektanta i sprawdzającego są puste; to dokumentacja koordynacyjna."):
        a(f"<li>{md(x)}</li>")
    a("</ul><h2>9. Zmiany zapisane w rejestrze (P-25 i dalsze)</h2>")
    a(tab(["Nr", "Gdzie", "Było", "Jest / propozycja", "Powód", "Status"], [[r["id"], r["gdzie"], r["bylo"], r["jest"], r["dlaczego"], r["status"]] for r in rej], [6, 13, 20, 25, 23, 13], "ma"))
    a("<h2>10. Gdzie co jest</h2>")
    a(tab(["W katalogu „Pilotaz kuchnia 1.11”", "Zawartość"], [["`PDF`, `DWG`, `_robocze/dxf`", "14 arkuszy i zszyty komplet `Komplet_rysunkow_kuchnia_P1.pdf`"], ["`IFC`", "model budynku `.ifc` i projekt Bonsai `.blend`"], ["`Wizualizacje`", "9 obrazów PNG i scena `Kuchnia_1.11_P1.blend`"], ["`Zestawienia`", "`Zestawienia_kuchnia_P1.xlsx` i te same tabele w CSV, w tym zmiany elektryczne"], ["`Stolarka CAD`", "STEP i FCStd ciągów"], ["`Automatyka`", "ESPHome i sceny Home Assistant"], ["`Kontrola`", "różnice BIM, wyniki testów, `rejestr_decyzji.csv` z miejscem na Twoje odpowiedzi"]], [42, 58]))
    a("<h2>11. Źródła użyte w tym etapie</h2><ul class='zr'>")
    for x in ("[BLANCO FLEXON II 80/3 — mediaexpert](https://www.mediaexpert.pl/dom/utrzymanie-czystosci/kosze-do-segregacji/sortownik-odpadow-blanco-flexon-ii-80-3-30l-19l-16l)", "[BLANCO FLEXON II Low 80/3 — digitec](https://www.digitec.ch/en/s1/product/blanco-flexon-ii-low-803-65-l-household-bins-20857137)", "[Haier HFR5719ENPB](https://www.haier-europe.com/en_GB/multi-door-fridge-freezers/34005054/hfr5719enpb-uk/)",
              "[Aquaphor RO-101S](https://aquaphor.com/en-lt/reverse-osmosis/ro-101s)", "[Bosch — wentylacja płyt indukcyjnych](https://bosch-home.co.uk/customer-service/get-support/installation-hub/induction-hobs-ventilation)", "[Warunki techniczne 2026, Dz.U. 2026 poz. 1579](https://api.sejm.gov.pl/eli/acts/DU/2026/1579/text.pdf)", "[Poly Haven — tekstura dębu i modele dekoracji, CC0](https://polyhaven.com/license)"):
        a(f"<li>{md(x)}</li>")
    a("</ul><p class='m'>Pozostałe źródła wymiarów: <code>Srodowisko/biblioteka/katalog.yaml</code>. Dokumenty projektu: PB, PW konstrukcji, Projekt sanitarny, PW rev2, E0–E6, ankieta.</p>")
    import inspect

    import raport
    css = inspect.getsource(raport.main).split('css = """')[1].split('"""')[0]
    h = S.WYJ["rob"] / "raport.html"
    h.write_text(f"<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'><title>Model BIM domu i pilotaż kuchni 1.11</title><style>{css}</style></head><body>{''.join(H)}</body></html>", encoding="utf-8")
    cel = S.PILOT / "Raport_P1_BIM_i_kuchnia.pdf"
    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={S.WYJ['rob'] / 'edge'}", f"--print-to-pdf={cel}", h.as_uri()], check=True, capture_output=True, timeout=180)
    print(cel.name, f"{cel.stat().st_size / 1e6:.1f} MB", len(pymupdf.open(cel)), "stron")


if __name__ == "__main__":
    main()
