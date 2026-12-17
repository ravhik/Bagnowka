# -*- coding: utf-8 -*-
"""E6 — opis koncepcji ogrodu (HTML → PDF) + scalenie z arkuszami E6-01…E6-04; CSV: rośliny, elementy, nawadnianie,
oświetlenie, rejestr zmian WE/WS/WK. Wszystkie liczby z modelu e6.py (kontrole automatyczne)."""
import csv
import html
import subprocess
from collections import Counter

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e6 as G
import qa_overlap as QA
import src

OUT = src.OUTP
SHEETS = [("E6-01", "E6-01_Plan_zagospodarowania_ogrodu", "Plan zagospodarowania 1:100 (A2 pion)"),
          ("E6-02", "E6-02_Plan_nasadzen", "Plan nasadzeń 1:100"),
          ("E6-03", "E6-03_Sondy_nawadnianie_oswietlenie", "Sondy PC, nawadnianie 8 sekcji, oświetlenie, punkty WE 1:100"),
          ("E6-04", "E6-04_Detale_ogrodu", "Detale: tarasik w poziomie trawnika 1:25, ogrodzenie na podmurówce oporowej 1:25, taras główny 1:50, widok tarasu i ogrodzenie frontowe 1:100")]
esc = html.escape
f1 = lambda v, n=1: f"{v:.{n}f}".replace(".", ",")
xy = lambda p: f"({f1(p[0] / 1000, 2)}; {f1(p[1] / 1000, 2)})"


def T(head, rows, cls=""):
    h = "".join(f"<th>{esc(str(c))}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c if str(c).startswith('<') else esc(str(c))}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table class='{cls}'><tr>{h}</tr>{b}</table>"


def register():
    reg = []
    so = G.PROBES_OLD
    reg.append(("WS", "SG1–SG3", "sondy PC (S-01, site.py)", f"{xy(so['SG1'])} / {xy(so['SG2'])} / {xy(so['SG3'])} → "
                f"{xy(G.PROBES['SG1'])} / {xy(G.PROBES['SG2'])} / {xy(G.PROBES['SG3'])}",
                "bliżej budynku (decyzja 2026-12-10): rząd 3,2 m od tarasu; wszystkie kryteria S-01 spełnione"))
    reg.append(("WS", "COLL / pień solanki", "rowy solanki", f"{xy(G.COLL_OLD)} → {xy(G.COLL)}; jeden rów wzdłuż y = −22,60 i pień 6 × PE100-RC 40 wzdłuż x = 1,40; "
                f"rowy {f1(G.trench_len(G.BRINE_OLD))} → {f1(G.trench_len(G.BRINE))} m", "krótsze trasy; ≥ 0,7 m od linii ogrodowej (VDI 4640)"))
    reg.append(("WS", "SOL_IN", "przejście rur solanki przez ścianę 1.14", f"{xy(G.SOL_IN_OLD)} → {xy(G.SOL_IN)}",
                "w PW IS 0,5 m od linii ogrodowej x = 2,20 — po zmianie 0,8 m"))
    reg.append(("WS", "ZD", "zbiornik deszczówki 6 m³", f"{xy(G.ZD_C_OLD)} → {xy(G.ZD_C)}",
                "w PW IS wchodził 0,5 m² pod narożnik tarasu i kolidował ze stopą pergoli; właz w trawniku"))
    reg.append(("WS", "RAIN_N / RAIN_S", "kanalizacja deszczowa", "RAIN_N przedłużona wzdłuż x = −1,20 do nowego ZD; RAIN_S włączona do RAIN_N w (−1,20; −18,70)",
                "skutek przesunięcia ZD"))
    reg.append(("WS", "NAW", "studzienka zaworów nawadniania", f"{xy(G.NAW_OLD)} → {xy(G.NAW)}", "w PW IS 1,5 m od nowej sondy; przy ZD i pompie DZ-P, poza strefami sond"))
    reg.append(("WS", "kanalizacja sanitarna", "odcinek do zbiornika szczelnego", "x = 12,30 → x = 13,30 (od (11,90; −4,28) do (13,30; 3,60))",
                "w PW IS 0,3 m pod rzędem roślin przy dojściu; po zmianie hortensje ≥ 1,0 m od rury"))
    reg.append(("WS", "ZO1", "kran na słupku", f"{xy(G.ZO_OLD['ZO1'])} → {xy(G.ZO['ZO1'])}", "w PW IS stał na środku podjazdu przed garażem; teraz na skraju wyspy przy dojściu"))
    reg.append(("WS", "ZO2", "kran na słupku", f"{xy(G.ZO_OLD['ZO2'])} → {xy(G.ZO['ZO2'])}", "w PW IS 0,1 m w obrysie tarasu głównego"))
    reg.append(("WS", "ZO3", "kran na słupku", f"{xy(G.ZO_OLD['ZO3'])} → {xy(G.ZO['ZO3'])}", "przy chodniku i tarasie (napełnianie jacuzzi wężem 6 m); ≥ 2 m od grabów"))
    reg.append(("WS", "ZO4 (nowy)", "punkt czerpalny deszczówki", f"{xy(G.ZO['ZO4'])} — warzywnik, na linii głównej nawadniania (S8)", "podlewanie ręczne warzyw deszczówką"))
    reg.append(("WS", "JAC", "jacuzzi", f"{xy(G.SITE_JAC)} → {xy(G.TUB_C)}: jacuzzi dmuchane Ø 2,0 na tarasie głównym",
                "napełnianie wężem z ZO3, spust na trawnik po odstaniu (bez chloru) — bez stałych rur i fundamentu"))
    reg.append(("WS", "NAW 8 sekcji", "nawadnianie", "zakresy i przepływy sekcji S1–S8 wg E6-03; pompa DZ-P ≥ 3,6 m³/h przy 3 bar",
                f"maks. sekcja {f1(max(r[4] for r in G.irrigation()), 2)} m³/h ≤ 85 % pompy"))
    reg.append(("WS", "nasyp", "wszystkie sieci w ogrodzie", "ok. 0,45 m więcej przykrycia; włazy ZD, NAW, rewizje i SO podnieść do nowego terenu",
                "ogród nawieziony do poziomu tarasów (decyzja 2026-12-11)"))
    for l in G.LIGHTS:
        rev = {"OG1": "słupki — położenie robocze", "EL": "kinkiety — położenie robocze", "OG2": "oprawy rabat — położenie robocze",
               "OG3": "reflektory drzew — położenie robocze"}[l["grp"]]
        extra = f", kierunek {l['aim_az']:.0f}°, el. {l['aim_el']:.0f}°" if l["grp"] == "OG3" else (f", h {f1(l['h'] / 1000, 2)}" if l["h"] else "")
        reg.append(("WE", l["id"], l["kind"], f"{rev} → {xy(l['xy'])}{extra}", f"{l['note']}; {l['lm']} lm, 2700 K, {l['ip']}, {l['circ']}"))
    for lid, segs, lmm in G.LED_LINES:
        L_ = sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in segs) / 1000
        reg.append(("WE", lid, "LED pergoli, ściemnialny (nowy)", f"nowy: {f1(L_)} mb, {lmm} lm/m", "belki pergoli; nowy obwód ściemniany"))
    reg.append(("WE", "OG2.S1–S3", "LED w stopniach (rev. B)", "usunięte", "bez stopni — ogród w poziomie tarasów"))
    old = {pt["id"]: pt for pt in src.SPEC["points"]}
    for k, p, d in G.EPTS:
        o = old.get(k.split("/")[0])
        was = xy(o["xy"]) if o else "nowy"
        reg.append(("WE", k, d, f"{was} → {xy(p)}", "położenia robocze rev2 E-TEREN skorygowane do planu E6 rev. C"))
    fa, fv, fh = G.fill_volume()
    reg += [("WK", "teren ogrodu", "rzędne PZT", f"ogród nawieziony do P153,88–153,95 (ok. {f1(fv, 0)} m³ nasypu + {f1(fh, 0)} m³ ziemi urodzajnej)",
             "PB: „bez zmian rzędnych terenu na granicy” — uzgodnić z projektantem PB; woda nie może spływać na działki sąsiednie (art. 234 Prawa wodnego)"),
            ("WK", "cokół budynku", "izolacja przeciwwodna i XPS cokołu", "do min. +0,30 ponad nowy teren (≈ +0,20 ponad ±0,00); opaska P153,90",
             "teren przy ścianach podniesiony o ok. 0,37 m względem PB"),
            ("WK", "podmurówka oporowa", "ogrodzenie zach., płd., wsch. (ok. 107 m)", "prefabrykaty L h ok. 1,15, 0,5–0,6 m nad terenem sąsiada; panel 3D na ściance",
             "sprawdzenie konstruktora (parcie nasypu, posadowienie przy wodzie gruntowej)"),
            ("WK", "pergola", "belka na ścianie płd. kuchni + 4 słupy", "kotwy chemiczne przez ocieplenie — konsole termoizolacyjne; stopy 40 × 40 × 90", "mostki termiczne, nośność"),
            ("WK", "pole pod jacuzzi", "płyta C20/25 12 cm pod wspornikami", "obciążenie ≈ 4 kN/m² (Ø 2,0, ok. 1,3 t)", "sprawdzenie konstruktora"),
            ("WK", "ZG, szklarnia", "posadowienie", "ZG na wkrętach gruntowych (0,64 m od przyłącza wody); szklarnia na cokole w nasypie", "")]
    return [(r[0], f"{r[0]}-E6-{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]


G.SITE_JAC = src.SITE["JAC"]

CARE = [("III", "cięcie traw i bylin, hortensje; nawożenie; start robota; przegląd nawadniania (po mrozach)"),
        ("IV–V", "ściółkowanie uzupełniające; odchwaszczanie; siew/rozsada w skrzyniach i szklarni; uruchomienie NAW (V); jacuzzi i grill z garażu"),
        ("VI", "kontrola linii kroplujących; cięcie formujące grabów kolumnowych (co 2–3 lata)"),
        ("VII–VIII", "podlewanie automatyczne; zbiór owoców i warzyw"),
        ("IX–X", "nawożenie jesienne trawnika; kompost; porządki bez cięcia traw (zimowa struktura)"),
        ("XI", "opróżnienie linii ogrodowej przez SO i przedmuchanie NAW; robot, grill i jacuzzi (spuszczone) do garażu"),
        ("XII–II", "przegląd; śnieg z tarasu bez soli (gres R11), kontrola opraw")]
COST = [("nasyp ok. 315 m³ + ziemia urodzajna ok. 70 m³, rozplantowanie, zagęszczenie", 33), ("podmurówka oporowa pod ogrodzeniem ok. 107 m (prefabrykaty L)", 37),
        ("podjazd, plac gospodarczy, dojście, podest, chodnik (ok. 123 m²)", 30), ("tarasy w poziomie trawnika z polem pod jacuzzi (80 m²)", 50),
        ("pergola bioklimatyczna 8,05 × 4,1 z LED", 75), ("jacuzzi dmuchane Ø 2,0", 6), ("grill gazowy wolnostojący", 6),
        ("ogrodzenie frontowe, brama przesuwna z napędem, furtka", 45), ("panele 3D ok. 107 m (bez podmurówki)", 14),
        ("ZG (śmietnik, drewutnia, narzędzia; dach zielony)", 15), ("szklarnia, skrzynie, kompostownik", 13),
        ("plac zabaw z huśtawką (zestaw, kora ok. 60 m², obrzeże)", 16), ("rośliny (11 drzew, 6 sosen, ok. 270 traw, bylin, krzewów i ziół)", 20),
        ("trawnik z rolki ok. 370 m² + robot", 18), ("nawadnianie 8 sekcji", 17), ("oświetlenie ogrodu (oprawy, LED, zasilacze; bez kabli)", 24)]
STAGES = [("I — wprowadzenie się", "w ziemi przed nasypem: sondy, solanka, deszczówka i ZD, linia ogrodowa, rury osłonowe kabli i nawadniania; podmurówka oporowa; "
           "nasyp; podjazd, dojście, podest i chodnik; ogrodzenie z bramą i furtką; trawnik z siewu"),
          ("II — rok 1–2", "tarasy, pergola, ZG, oświetlenie podstawowe (OG1, EL), drzewa i sosny (sadzenie jesienią)"),
          ("III — rok 2–4", "jacuzzi, plac zabaw, warzywnik ze szklarnią, rabaty, nawadnianie, OG2/OG3")]
OWN = ("praca własna: rozplantowanie ziemi urodzajnej, rabaty i sadzenie, ściółkowanie, trawnik z siewu, skrzynie i kompostownik, montaż ZG z zestawu, "
       "montaż placu zabaw, montaż opraw (podłączenia — elektryk)")
FIXES = [
    "Front: miejsce dla gości nie miało dojazdu (ZG stała między nim a podjazdem) → ZG przy granicy zach. (budynek gosp. ≤ 6,5 × 3 m może stać przy granicy), plac gospodarczy z miejscem postojowym i 1,5 m wolnego przed pojemnikami.",
    "Rzędne frontu źle odczytane (podjazd „7,3 %”, furtka 153,45) → wg PB: podjazd 1,5 % (P153,96 → P153,86), furtka P153,68.",
    "Brama 4,50 z przeciwwagą wjeżdżała w słupek ZK/FO w narożniku → brama 4,00, tor kończy się 0,5 m przed słupkiem.",
    "Tuje stały 0,3 m nad kanalizacją do szamba, a front był odwrotnie niż w modelu inwestora → kolumnowe iglaki przy ogrodzeniu, białe hortensje przy dojściu i na wyspie; kanalizacja odsunięta o 1 m (WS).",
    "Tuje są trujące (pies, dzieci) → sosna kolumnowa 'Fastigiata' (nietrująca, dobra na piaski).",
    "Kran ZO1 stał na środku podjazdu → na skraju wyspy przy dojściu (WS).",
    "Kanapa, fotele i stolik zastawiały wyjście z HS jadalni → przed HS 1,5 m wolne, przejście 1,05 m między stołem a wypoczynkiem.",
    "Słup pergoli przy narożniku stołu, krzesła przy linii słupów → słupy poza krzesłami (≥ 0,37 m), stół 200 × 100 przed drzwiami kuchni.",
    "Grill 0,9 m od dmuchanego jacuzzi i pod dachem → grill wolnostojący 1,7 m od jacuzzi, palniki poza dachem pergoli, kucharz pod dachem.",
    "Zbiornik deszczówki wchodził pod narożnik tarasu i pod stopę pergoli → przesunięty o 1,7 m (WS).",
    "Krawędź 45 cm wzdłuż 20 m tarasu (ryzyko dla 3-latka) i 3 osobne schodki → ogród nawieziony do poziomu tarasów, bez stopni (decyzja inwestora).",
    "Strefy sond przecinały ławy obrzeża i stopnie, kryterium poluzowane do 1,5 m → rząd sond 3,2 m od tarasu; taras w nasypie bez ław; wszystkie kryteria S-01 spełnione.",
    "Pas płyt przy oknie kuchni bez funkcji → rabata ziołowa (widok z blatu), chodnik prosto do tarasu.",
    "Korony drzew wychodziły na działki sąsiadów → graby 1,1 m od granicy (korona 2 m), brzozy 3,1 m od ogrodzenia.",
    "Brzoza na zachód od warzywnika (cień, korzenie w skrzyniach) → para brzóz na osi widoku z salonu, z dala od warzywnika i ≥ 4 m od sond.",
    "Szklarnia przyklejona do płotu płd. → na północnym skraju warzywnika (nie zacienia skrzyń, dostęp z każdej strony); kompostownik obok.",
    "Zjeżdżalnia skierowana na południe (nagrzewa się) → na północ; huśtawka: dzieci przodem do domu, słońce za plecami.",
    "Od wschodu nic nie zasłaniało okien piętrowego domu sąsiada (ok. 5 m od granicy) → 4 graby kolumnowe naprzeciw sypialni i jej tarasiku.",
    "Pergola RAL 7016, a dach i obróbki RAL 7024 → RAL 7024.",
    "Plan E6-01 zaśmiecony strefami sond → strefy tylko na E6-03.",
]


def main():
    s = G.summary()
    qa = {}
    for num, *_ in SHEETS:
        f = src.GEN / "out" / f"{num}.dxf"
        t, tt, ts, tl = QA.check(f)
        qa[num] = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(f)))
    reg = register()
    cnt = Counter(p[0] for p in G.plantings())
    with open(OUT / "CSV" / "E6_rosliny.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kod", "Łacina", "Nazwa polska", "Warstwa", "Wielkość przy sadzeniu", "H docelowa [m]", "Szer. [m]", "Rozstaw [m]", "Szt.",
                    "Woda gruntowa", "Mróz (USDA)", "Uwagi"])
        for c, sp in G.PLANTS.items():
            w.writerow([c, sp[0], sp[1], sp[2], sp[3], f1(sp[4]), f1(sp[5]), f1(sp[6], 2), cnt.get(c, 0), sp[7], sp[8], sp[9]])
    with open(OUT / "CSV" / "E6_elementy.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Nr", "Element", "Wymiary", "Materiał / uwagi"])
        w.writerows([(n, t, d, m) for n, t, d, m, _ in G.ELEMENTS])
    with open(OUT / "CSV" / "E6_nawadnianie.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Sekcja", "Zakres", "Powierzchnia / szt.", "Jedn.", "Przepływ [m³/h]", "≤ 85 % pompy"])
        w.writerows([(a, b, f1(c), d, f1(e, 2), "tak" if ok else "NIE") for a, b, c, d, e, ok in s["irr"]])
    with open(OUT / "CSV" / "E6_oswietlenie.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ID", "Grupa", "Rodzaj", "x [m]", "y [m]", "h [m]", "lm", "W", "IP", "Obwód", "Uwagi"])
        for l in G.LIGHTS:
            w.writerow([l["id"], l["grp"], l["kind"], f1(l["xy"][0] / 1000, 2), f1(l["xy"][1] / 1000, 2), f1(l["h"] / 1000, 2), l["lm"], l["W"], l["ip"], l["circ"], l["note"]])
    with open(OUT / "CSV" / "E6_rejestr_zmian.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Rejestr", "Nr", "ID", "Element", "Zmiana", "Uzasadnienie"])
        w.writerows(reg)
    pod = OUT / "Podglad"
    for num, name, _ in SHEETS:
        fitz.open(str(OUT / "PDF" / f"{name}.pdf"))[0].get_pixmap(dpi=90).save(str(pod / f"{name}.png"))

    rows, A, pbc, tot = s["pbc"]
    pr, pp = s["probes"]
    fa, fv, fh = s["fill"]
    H = [STYLE]
    H.append("<h1>Bagnówka — E6 rev. C: koncepcja ogrodu</h1><p class='meta'>2026-12-11 • plan 1:100, nasadzenia, sondy PC, nawadnianie, oświetlenie, detale • "
             "podstawa: PB Z01/A01 (rzędne, zjazd, miejsce na odpady), szkic i model inwestora, PW IS S-01, rev2 E-TEREN, brief Q32–Q37, decyzje 2026-12-10 i 2026-12-11</p>")
    H.append("<div class='box'><b>Decyzje inwestora z 2026-12-11 (wprowadzone).</b><ul>"
             "<li><b>Teren nawieziony do poziomu tarasów — bez stopni i skarp.</b> Konsekwencje:<ul>"
             f"<li>nasyp piaszczysty ok. {f1(fv, 0)} m³ i ok. {f1(fh, 0)} m³ ziemi urodzajnej;</li>"
             "<li>ogród jest 0,4–0,6 m wyżej niż teren sąsiadów, dlatego pod panelem 3D jest podmurówka oporowa (detal E);</li>"
             "<li>izolacja cokołu ma sięgać min. 0,30 m nad nowy teren (rejestr WK);</li>"
             "<li>zmianę rzędnych na granicy trzeba uzgodnić z projektantem PB.</li></ul></li>"
             "<li><b>Od zachodu graby kolumnowe i trawy.</b> Graby posadzone 1,1 m od granicy, w rozstawie 1,7 m przy tarasie i jacuzzi.</li>"
             "<li><b>Grill gazowy wolnostojący.</b> Palniki są poza dachem pergoli, kucharz stoi pod dachem; zimą grill wraca do garażu.</li>"
             "<li><b>Plac zabaw z huśtawką</b> (7,6 × 8,0 m): huśtawka podwójna, wieża z piaskownicą pod podestem i zjeżdżalnia; strefy EN 1176 mieszczą się w obrysie.</li></ul></div>")
    H.append("<div class='box'><b>Błędy rev. B poprawione w rev. C</b> (przegląd po uwadze inwestora).<ol>" + "".join(f"<li>{esc(t)}</li>" for t in FIXES) + "</ol></div>")
    lay = s["layout"]
    H.append("<div class='box'><b>W skrócie.</b><ul>"
             f"<li>Sondy w jednym rzędzie 3,2 m od tarasu: wszystkie kryteria S-01 spełnione, rowy solanki {f1(s['trench'][0])} → {f1(s['trench'][1])} m.</li>"
             f"<li>Powierzchnia biologicznie czynna {f1(pbc / A * 100)} % (wymagane ≥ 40 %).</li>"
             f"<li>Taras: {sum(1 for r in lay if r[3])}/{len(lay)} kontroli odstępów spełnionych (przejścia, grill–jacuzzi, HS, drzwi kuchni, słupy).</li>"
             "<li>Kolizje K12: drzewa ≥ 1,5 m od sieci (bariery korzeniowe), krany poza podjazdem i tarasem, tor bramy wolny.</li>"
             "<li>Gniazdo jacuzzi 2,8 m od brzegu, poza strefą 1; oświetlenie 2700 K bez olśnienia (sprawdzone obliczeniowo).</li></ul></div>")
    H.append("<h2>1. Arkusze</h2>" + T(["Nr", "Zawartość", "Teksty / kolizje"], [[n, d, f"{qa[n][0]} / {qa[n][1]}"] for n, _, d in SHEETS]))
    H.append("<h2>2. Strefy</h2><ol>"
             "<li><b>Front</b> (rzędne wg PB).<ul>"
             "<li>Podjazd i plac przed garażem ze spadkiem 1,5 %, brama przesuwna 4,00, furtka z wideodomofonem.</li>"
             "<li>W narożniku płn.-zach. budynek gospodarczy przy granicy: 5 pojemników, drewutnia 3 mp, szafa na narzędzia; ściana od sąsiada pełna, dach zielony.</li>"
             "<li>Plac gospodarczy z miejscem postojowym; przed pojemnikami zostaje 1,5 m wolnego.</li>"
             "<li>Dojście bez stopni (ok. 3 %) obsadzone białymi hortensjami. Na wyspie sosna kolumnowa z hortensjami, "
             "wzdłuż ogrodzenia frontowego 5 sosen kolumnowych i hortensje 'Limelight' — jak w modelu inwestora.</li></ul></li>"
             "<li><b>Strona zachodnia.</b> Chodnik wzdłuż garażu dochodzi prosto do tarasu, w jego poziomie. Dalej pas trawnika i rabata.<ul>"
             "<li>Przy garażu: białe hortensje i trzcinnik.</li>"
             "<li>Przy tarasie i jacuzzi: 5 grabów kolumnowych co 1,7 m ze śmiałkiem.</li>"
             "<li>Nad zbiornikiem: miskant i trzęślica.</li>"
             "<li>Przed oknem kuchni rabata ziołowa — to widok z blatu.</li></ul></li>"
             "<li><b>Taras główny</b> (P153,98, w poziomie trawnika), od zachodu:<ul>"
             "<li>grill gazowy wolnostojący;</li><li>jacuzzi dmuchane Ø 2,0;</li><li>stół 200 × 100 przed drzwiami kuchni;</li>"
             "<li>kanapa z fotelami przy HS jadalni (przed HS 1,5 m wolne).</li></ul>"
             "Pergola bioklimatyczna 8,05 × 4,1 m przykrywa stół, jacuzzi i miejsce kucharza. Skrzynia-siedzisko mieści poduchy i pokrywę jacuzzi.</li>"
             "<li><b>Tarasik 1,5 m</b> przed salonem i sypialnią: krzesło i stolik przy każdym wyjściu, bez stopni.</li>"
             "<li><b>Ogród płd.</b><ul>"
             "<li>Otwarty trawnik do zabawy, pod nim rząd sond.</li>"
             "<li>Na osi widoku z salonu para brzóz 'Doorenbos' w rabacie płd.; miskant od strony pola.</li>"
             "<li>W narożniku płd.-zach. plac zabaw z huśtawką; w płd.-wsch. warzywnik: szklarnia na płn. skraju, 3 skrzynie, kompostownik obok, maliny przy płocie.</li>"
             "<li>Bez ścieżek — dojście po trawniku.</li></ul></li>"
             "<li><b>Strona wschodnia</b> (sypialnia, garderoba): opaska, trawnik i rabata.<ul>"
             "<li>Naprzeciw sypialni 4 graby kolumnowe zasłaniają okna piętrowego domu sąsiada.</li>"
             "<li>W części płn. rabaty hortensje i trzcinnik.</li></ul></li></ol>")
    H.append("<h2>3. Taras główny — kontrola odstępów</h2>" + T(["Kontrola", "Wymagane [m]", "Jest", "Wynik"], [[a, b, c, "OK" if ok else "NIE"] for a, b, c, ok in lay]))
    agg = {}
    for k, a, t in rows:
        agg["biologicznie czynna" if t == "tak" else k] = agg.get("biologicznie czynna" if t == "tak" else k, 0) + a
    H.append("<h2>4. Bilans terenu i nasyp</h2>" + T(["Pozycja", "m²", "%"], [[k, f1(a), f1(a / A * 100)] for k, a in agg.items()]) +
             f"<p>Działka wg mapy {f1(A)} m² (PB: 1123 m²). Wymagane ≥ 40 % PBC — jest {f1(pbc / A * 100)} %.</p>"
             f"<p><b>Nasyp:</b> ok. {f1(fa, 0)} m² za frontem podniesione średnio o ok. 0,47 m (teren pierwotny ok. 153,40, PB przy domu 153,53, "
             f"nowy 153,88–153,95), czyli ok. {f1(fv, 0)} m³ piasku zagęszczanego warstwami po 30 cm. Pod trawniki i rabaty dochodzi ok. {f1(fh, 0)} m³ ziemi urodzajnej. "
             "Woda gruntowa będzie ok. 0,45 m głębiej pod powierzchnią — to korzyść dla drzew i trawnika.</p>")
    H.append("<h2>5. Elementy (numery z E6-01)</h2>" + T(["Nr", "Element", "Wymiary", "Materiał / uwagi"], [[n, t, d, m] for n, t, d, m, _ in G.ELEMENTS], "s"))
    H.append("<h2>6. Rośliny</h2>" + T(["Kod", "Gatunek", "Warstwa", "Sadzenie", "H × S docel. [m]", "Rozstaw [m]", "Szt.", "Woda gruntowa", "Mróz (USDA)", "Uwagi"],
                                       [[c, f"<span>{esc(sp[1])}</span><br><i>{esc(sp[0])}</i>", sp[2], sp[3], f"{f1(sp[4])} × {f1(sp[5])}", f1(sp[6], 2),
                                         cnt.get(c, 0), sp[7], sp[8], sp[9]] for c, sp in G.PLANTS.items()], "s") +
             "<ul><li>Białystok leży w strefie 6a (−23 °C); wszystkie gatunki mają strefę 2–5, czyli zapas mrozoodporności.</li>"
             "<li>Korony mieszczą się w działce: graby 1,1 m od granicy, brzozy 3,1 m od ogrodzenia, sosny 0,65 m.</li>"
             "<li>Nie ma roślin silnie trujących. Hortensje z modelu inwestora szkodzą tylko po zjedzeniu większej ilości.</li>"
             "<li>Drzewa stoją co najmniej 4 m od sond.</li></ul>")
    H.append("<h2>7. Sondy PC — nowe położenie (PW IS S-01)</h2>" +
             T(["Kryterium", "Wymagane [m]", "SG1", "SG2", "SG3", "Wynik"],
               [[nm, f1(v[0][1])] + [f1(d) for d, _, _ in v] + ["OK" if all(o for _, _, o in v) else "NIE"]
                for nm, v in _group(pr).items()] + [[f"rozstaw {k}", "8,0", f1(d, 2), "", "", "OK" if ok else "NIE"] for k, d, ok in pp]) +
             f"<p>Sondy stoją w jednym rzędzie y = −22,60, 3,2 m od krawędzi tarasu, co 8,0 m. Przegląd siatki co 0,25 m ({s['search'][0]} dopuszczalnych pozycji) "
             f"wskazał rząd 0,6 m bliżej tarasu ({xy(s['search'][1][1])}, {xy(s['search'][1][2])}, {xy(s['search'][1][3])}). "
             "Przyjęto rząd dalszy, żeby wiertnica miała miejsce do pracy. "
             f"Rowy solanki: {f1(s['trench'][0])} → {f1(s['trench'][1])} m — jeden prosty rów i pień 6 rur wzdłuż x = 1,40 pod tarasem, ułożony przed nasypem. "
             "W strefach r = 4 m nie ma fundamentów, słupów ani drzew. Nawierzchnie leżą w nasypie, bez ław. "
             "Położenia trzeba uzgodnić z wiertnikiem (rejestr WS).</p>")
    H.append("<h2>8. Kolizje K12 i koordynacja</h2>" + T(["Element", "Sieć / obiekt", "Odległość [m]", "Rozwiązanie"],
                                                         [[a, b, f1(d, 2), r] for a, b, d, r in s["k12"]], "s"))
    pl, ov = s["play"]
    H.append("<p>Plac zabaw (EN 1176): " + "; ".join(f"{esc(n)} — strefa {f1(a)} m² {'w obrysie' if ok else 'POZA obrysem'}" for n, ok, a in pl) +
             (". Strefa huśtawki nie nachodzi na inne urządzenia." if not ov else ". KOLIZJE stref.") + "</p>")
    H.append("<h2>9. Nawadnianie — 8 sekcji (NAW, deszczówka ZD + dolewka DOL)</h2>" +
             T(["Sekcja", "Zakres", "Pow. / szt.", "Przepływ [m³/h]", "≤ 85 % pompy"],
               [[a, b, f"{f1(c, 0)} {d}", f1(e, 2), "tak" if ok else "NIE"] for a, b, c, d, e, ok in s["irr"]]) +
             f"<p>Założenia: zraszacze ok. {f1(G.Q_ROTOR, 0)} mm/h, linia kroplująca ok. {f1(G.Q_DRIP_M2, 0)} l/h/m², 2 bublery po 30 l/h na drzewo, "
             f"pompa DZ-P {f1(G.PUMP_M3H)} m³/h. W upalną dobę ogród potrzebuje ok. {f1(s['water'][0], 2)} m³, więc ZD 6 m³ wystarcza na ok. {f1(s['water'][1])} dnia; "
             "dalej uzupełnia go dolewka DOL. Czujnik GRUNT wstrzymuje podlewanie po deszczu.</p>")
    gl, bnd = s["glare"]
    H.append("<h2>10. Oświetlenie ogrodu (2700 K)</h2>" +
             T(["ID", "Rodzaj", "x; y [m]", "h [m]", "lm", "IP", "Obwód", "Uwagi"],
               [[l["id"], l["kind"], xy(l["xy"]), f1(l["h"] / 1000, 2), l["lm"], l["ip"], l["circ"], l["note"]] for l in G.LIGHTS], "s") +
             "<p><b>Kontrola olśnienia (OG3).</b> Kąt między osią wiązki a okiem widza ma być ≥ połowa wiązki + 15° (z kratką). "
             "Widzowie: okna domu, osoba siedząca w jacuzzi, kanapa oraz okna sąsiadów na parterze i piętrze.</p>" +
             T(["Oprawa", "Cel", "Najbliższy widz", "Zapas kąta [°]", "Wynik"], [[a, b, c, f1(d, 0), "OK" if ok else "NIE"] for a, b, c, d, ok in gl]) +
             "<ul><li>Bez stopni nie ma LED w stopniach. Na tarasie świeci LED w belkach pergoli (PG1) i kinkiety EL.</li>"
             "<li><b>Bez „czarnego lustra” w HS:</b> scena Ogród wieczór (OG3 + OG2 + PG1 10 %) włącza się razem ze scenami Kolacja i Film.</li></ul>")
    H.append("<h2>11. Pielęgnacja (1–2 h / tydzień)</h2>" + T(["Miesiąc", "Prace"], CARE))
    tot_c = sum(c for _, c in COST)
    H.append("<h2>12. Etapowanie i koszt (orientacyjnie, w tle)</h2>" + T(["Etap", "Zakres"], STAGES) +
             T(["Pozycja", "tys. zł brutto (materiał + robocizna)"], [[k, v] for k, v in COST] + [["RAZEM (bez kabli i instalacji PW IS)", tot_c]]) +
             f"<p>{esc(OWN)}. Wzrost względem rev. B (ok. 374 tys.) wynika z nasypu i podmurówki oporowej (ok. 70 tys.). Pełny plan etapów będzie w E7.</p>")
    H.append(f"<h2>13. Rejestr zmian dla innych branż ({len(reg)} pozycji)</h2>" +
             T(["Nr", "ID", "Element", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5]] for r in reg], "s"))
    H.append("<h2>14. Decyzje</h2><ol>"
             "<li><b>Iglaki kolumnowe przy ogrodzeniu i na wyspie:</b> sosna kolumnowa 'Fastigiata' (rekomendacja: nietrująca dla psa, dobra na piaski) "
             "czy tuja 'Smaragd' jak w modelu?</li>"
             "<li><b>Nawierzchnia tarasów:</b> gres 2 cm na wspornikach (rekomendacja, jak w PB) czy deska z drewna termo?</li>"
             "<li><b>Rowery:</b> przyjęto 5 rowerów w garażu na hakach i stojak na 3 przy wejściu — czy tak zostaje?</li></ol>"
             "<p>Po akceptacji: E7 — pakiet końcowy.</p>")
    H.append("<h2>15. Pliki</h2><ul><li>E6_ogrod.pdf — ten opis + 4 arkusze (rev. C; rev. A i B w _archiwum)</li><li>DWG\\ i PDF\\: E6-01 … E6-04</li>"
             "<li>CSV\\: E6_rosliny.csv, E6_elementy.csv, E6_nawadnianie.csv, E6_oswietlenie.csv, E6_rejestr_zmian.csv</li>"
             "<li>_generator\\: e6.py (model i kontrole), e6_plan.py (E6-01…03), e6_det.py (E6-04), e6_doc.py</li></ul></body></html>")
    hp = src.GEN / "out" / "E6_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E6_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf-no-header", "--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wr = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        wr.add_page(p)
    for num, name, _ in SHEETS:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            wr.add_page(p)
    with open(OUT / "E6_ogrod.pdf", "wb") as f:
        wr.write(f)
    print(f"opis {n} str. + {len(SHEETS)} arkusze; QA {qa}; rejestr {len(reg)} (WE {sum(r[0] == 'WE' for r in reg)}, WS {sum(r[0] == 'WS' for r in reg)}, "
          f"WK {sum(r[0] == 'WK' for r in reg)}); PBC {f1(pbc / A * 100)} %; koszt {tot_c} tys.")


def _group(pr):
    out = {}
    for k, nm, d, dmin, ok in pr:
        out.setdefault(nm, []).append((d, dmin, ok))
    return out


STYLE = """<html><head><meta charset='utf-8'><style>
@page { size: A4 landscape; margin: 11mm 12mm 11mm 13mm; } body { font-family: Arial, sans-serif; font-size: 8.8pt; line-height: 1.36; color:#111; }
h1 { font-size: 16pt; margin: 0 0 1mm 0; } h2 { font-size: 11pt; margin: 4mm 0 1.5mm 0; border-bottom: 1px solid #999; page-break-after: avoid; }
p { margin: 1mm 0; } li { margin: 0.6mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.5mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.4pt; } td { font-size: 7.6pt; } table.s td { font-size: 7.2pt; } tr { page-break-inside: avoid; }
.box { border: 1px solid #555; padding: 2mm 3mm; margin: 2mm 0; background: #f6f6f6; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
</style></head><body>"""

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
