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
          ("E6-04", "E6-04_Detale_ogrodu", "Detale: tarasik przy salonie 1:25; taras główny (grill, jacuzzi, pergola), ogrodzenie, widok tarasu 1:50")]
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
                "bliżej budynku (decyzja 2026-12-10); wszystkie kryteria S-01 spełnione, strefy r = 4 m poza narożnikami 6 × 6, jacuzzi i stopami pergoli"))
    reg.append(("WS", "COLL / pień solanki", "rowy solanki", f"{xy(G.COLL_OLD)} → {xy(G.COLL)}; pień 6 × PE100-RC 40 wzdłuż x = 1,40; "
                f"rowy {f1(G.trench_len(G.BRINE_OLD))} → {f1(G.trench_len(G.BRINE))} m", "krótsze trasy; ≥ 0,7 m od linii ogrodowej (VDI 4640)"))
    reg.append(("WS", "SOL_IN", "przejście rur solanki przez ścianę 1.14", f"{xy(G.SOL_IN_OLD)} → {xy(G.SOL_IN)}",
                "w PW IS 0,5 m od linii ogrodowej x = 2,20 — po zmianie 0,8 m"))
    reg.append(("WS", "NAW", "studzienka zaworów nawadniania", f"{xy(G.NAW_OLD)} → {xy(G.NAW)}", "w PW IS 1,5 m od nowej sondy; przy zbiorniku ZD i pompie DZ-P"))
    reg.append(("WS", "ZO2", "kran na słupku", "(8,20; −19,30) → (8,20; −19,70)", "w PW IS wypadał na krawędzi tarasu głównego (−19,40)"))
    reg.append(("WS", "ZO4 (nowy)", "punkt czerpalny deszczówki", f"{xy(G.ZO['ZO4'])} — warzywnik, na linii głównej nawadniania (S8)", "podlewanie ręczne warzyw deszczówką (D6)"))
    reg.append(("WS", "JAC", "jacuzzi", f"{xy(G.SITE_JAC)} → {xy(G.TUB_C)}: jacuzzi dmuchane Ø 2,0 na tarasie głównym",
                "napełnianie wężem z ZO3 (ok. 5 m), spust na trawnik — bez stałych rur i bez fundamentu (D13)"))
    reg.append(("WS", "NAW 8 sekcji", "nawadnianie", "zakresy i przepływy sekcji S1–S8 wg E6-03; pompa DZ-P ≥ 3,6 m³/h przy 3 bar", "maks. sekcja 1,62 m³/h ≤ 85 % pompy"))
    reg.append(("WS", "SO, RS7, RS9", "rewizje pod tarasem", "klapy rewizyjne w nawierzchni tarasu (płyty na wspornikach)", "dostęp serwisowy"))
    for l in G.LIGHTS:
        rev = {"OG1": "6 słupków (pętla) — położenie robocze", "EL": "6 kinkietów — położenie robocze", "OG2": "8 opraw rabat/tarasu — położenie robocze",
               "OG3": "6 reflektorów drzew — położenie robocze"}[l["grp"]]
        extra = f", kierunek {l['aim_az']:.0f}°, el. {l['aim_el']:.0f}°" if l["grp"] == "OG3" else (f", h {f1(l['h'] / 1000, 2)}" if l["h"] else "")
        reg.append(("WE", l["id"], l["kind"], f"{rev} → {xy(l['xy'])}{extra}", f"{l['note']}; {l['lm']} lm, 2700 K, {l['ip']}, {l['circ']}"))
    for lid, segs, lmm in G.LED_LINES:
        L_ = sum(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in segs) / 1000
        reg.append(("WE", lid, "LED 24 V IP67 2700 K" if lid != "PG1" else "LED pergoli, ściemnialny (nowy)", f"nowy: {f1(L_)} mb, {lmm} lm/m",
                    "pod noskami stopni (zasilacz w szafce IP67, RG-Q12)" if lid != "PG1" else "belki pergoli; nowy obwód ściemniany"))
    for k, p, d in G.EPTS:
        old = {pt["id"]: pt for pt in src.SPEC["points"]}
        o = old.get(k.split("/")[0].replace("JAC", "—").replace("GN-T1", "—").replace("GN-SZK", "—"))
        was = xy(o["xy"]) if o else "nowy"
        reg.append(("WE", k, d, f"{was} → {xy(p)}", "położenia robocze rev2 E-TEREN (część poza działką) skorygowane do planu E6"))
    reg += [("WK", "obrzeże / stopnie", "tarasy", "obwód tarasów h 0,45 na ławach 45 × 30; stopnie S1–S3 z prefabrykatów", "sprawdzenie konstruktora (PW K)"),
            ("WK", "pergola", "belka na ścianie płd. kuchni + 4 słupy", "kotwy chemiczne przez ocieplenie — konsole termoizolacyjne", "mostki termiczne, nośność"),
            ("WK", "pole pod jacuzzi", "płyta C20/25 12 cm pod wspornikami, wsporniki co 30 cm", "obciążenie ≈ 4 kN/m² (Ø 2,0, ok. 1,3 t)", "sprawdzenie konstruktora"),
            ("WK", "ZG, szklarnia", "fundamenty punktowe / cokół", "ZG ≥ 1,0 m od przyłącza wody (stopy punktowe)", "")]
    return [(r[0], f"{r[0]}-E6-{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]


G.SITE_JAC = src.SITE["JAC"]

CARE = [("III", "cięcie traw i bylin, hortensje; nawożenie; start robota; przegląd nawadniania (po mrozach)"),
        ("IV–V", "ściółkowanie uzupełniające; pierwsze odchwaszczanie; siew/rozsada w skrzyniach i szklarni; uruchomienie NAW (V)"),
        ("VI", "kontrola linii kroplujących; ewentualne cięcie formujące grabów kolumnowych (co 2–3 lata)"),
        ("VII–VIII", "podlewanie automatyczne; zbiór owoców i warzyw"),
        ("IX–X", "nawożenie jesienne trawnika; kompost; jesienne porządki bez cięcia traw (zimowa struktura)"),
        ("XI", "opróżnienie linii ogrodowej przez SO i przedmuchanie NAW; robot do ZG / garażu; jacuzzi dmuchane spuszczone i schowane"),
        ("XII–II", "przegląd; śnieg z tarasu bez soli (gres R11), kontrola opraw")]
COST = [("ziemne, ukształtowanie, ziemia urodzajna, obrzeża", 20), ("podjazd, plac, miejsce dla gości, dojście, podest, chodnik (110 m²)", 27),
        ("tarasy z obrzeżem, stopniami i polem pod jacuzzi (100 m²)", 70), ("pergola bioklimatyczna 7,9 × 3,5 z LED", 70),
        ("jacuzzi dmuchane Ø 2,0", 6), ("ogrodzenie frontowe, brama przesuwna z napędem, furtka", 45), ("ogrodzenie panelowe ok. 107 m", 16),
        ("ZG (śmietnik, drewutnia, narzędzia; dach zielony)", 17), ("szklarnia, skrzynie, kompostownik", 13),
        ("plac zabaw (wieża, zjeżdżalnia, piaskownica, kora)", 12), ("rośliny (9 drzew, 6 kolumn, ok. 300 traw, bylin i krzewów)", 18),
        ("trawnik z rolki ok. 410 m² + robot", 19), ("nawadnianie 8 sekcji", 17), ("oświetlenie ogrodu (oprawy, LED, zasilacze; bez kabli)", 24)]
STAGES = [("I — wprowadzenie się", "ukształtowanie terenu, podjazd, dojście, podest i chodnik przy garażu, ogrodzenie z bramą i furtką, trawnik z siewu; "
           "w ziemi przed zasypaniem: sondy, solanka, deszczówka, linia ogrodowa, rury osłonowe kabli i nawadniania (koszt w PW IS / elektryce)"),
          ("II — rok 1–2", "tarasy ze stopniami i LED, pergola, ZG, oświetlenie podstawowe (OG1, EL), drzewa (sadzenie jesienią)"),
          ("III — rok 2–4", "jacuzzi, plac zabaw, warzywnik ze szklarnią, rabaty, nawadnianie, OG2/OG3")]
OWN = "praca własna: rabaty i sadzenie, ściółkowanie, trawnik z siewu, skrzynie i kompostownik, montaż ZG z zestawu, donica z ziołami, montaż opraw (podłączenia — elektryk)"


def main():
    s = G.summary()
    qa = {}
    for num, *_ in SHEETS:
        f = src.GEN / "out" / f"{num}.dxf"
        t, tt, ts, tl = QA.check(f)
        qa[num] = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(f)))
    reg = register()
    cnt = Counter(p[0] for p in G.plantings())
    hed = round(sum(h.length for h in G.HEDGES.values()) / 1000 * 3)
    with open(OUT / "CSV" / "E6_rosliny.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kod", "Łacina", "Nazwa polska", "Warstwa", "Wielkość przy sadzeniu", "H docelowa [m]", "Szer. [m]", "Rozstaw [m]", "Szt.",
                    "Woda gruntowa", "Mróz (USDA)", "Uwagi"])
        for c, sp in G.PLANTS.items():
            w.writerow([c, sp[0], sp[1], sp[2], sp[3], f1(sp[4]), f1(sp[5]), f1(sp[6], 2), hed if c == "Z1" else cnt.get(c, 0), sp[7], sp[8], sp[9]])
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
    H = [STYLE]
    H.append("<h1>Bagnówka — E6 rev. B: koncepcja ogrodu</h1><p class='meta'>2026-12-11 • plan 1:100, nasadzenia, sondy PC, nawadnianie, oświetlenie, detale • "
             "podstawa: PB Z01/A01 (rzędne, tarasy, zjazd), szkic inwestora, PW IS S-01, rev2 E-TEREN, brief Q32–Q37, decyzje 2026-12-10</p>")
    H.append("<div class='box'><b>Rev. B — zmiany wg uwag inwestora do rev. A (2026-12-11).</b><ul>"
             "<li>Przy salonie i sypialni tylko tarasik 1,5 m — przy każdym wyjściu krzesło i stolik kawowy; stopnie S1 przy salonie.</li>"
             "<li>Taras główny od jadalni: kanapa z fotelami przy wyjściu HS O6, stół na 8 osób przed kuchnią (wyjście O7), "
             "taras przedłużony na zachód poza lico kuchni, na końcu grill.</li>"
             "<li>Jacuzzi dmuchane Ø 2,0 m między grillem a stołem, na polu wzmocnionym tarasu (bez fundamentu i zagłębienia).</li>"
             "<li>Pergola nad stołem, jacuzzi i częścią grilla: 7,9 × 3,5 m, mocowana do ściany kuchni, 4 słupy.</li>"
             "<li>Chodnik tylko wzdłuż garażu. Od strony sypialni i garderoby tylko opaska, trawnik i rabata — bez ścieżki i domku.</li>"
             "<li>Bez ścieżek do szklarni i placu zabaw — dojście po trawniku.</li>"
             "<li>Wg szkicu:<ul>"
             "<li>rabaty 1,5 m wzdłuż ogrodzeń, od zachodu rząd grabów kolumnowych;</li>"
             "<li>rząd kolumnowych 'Smaragd' wzdłuż dojścia;</li>"
             "<li>utwardzony front płn.-zach. z miejscem dla gości;</li>"
             "<li>donica z ziołami w miejscu zielonego wcięcia przy kuchni.</li></ul></li>"
             "<li>Żywopłoty formowane i domek narzędziowy usunięte — narzędzia w ZG.</li></ul></div>")
    H.append("<div class='box'><b>W skrócie.</b><ul>"
             f"<li>Sondy bliżej budynku: wszystkie kryteria S-01 spełnione, rowy solanki {f1(s['trench'][0])} → {f1(s['trench'][1])} m.</li>"
             f"<li>Powierzchnia biologicznie czynna {f1(pbc / A * 100)} % (wymagane ≥ 40 %).</li>"
             "<li>Kolizje K12 rozwiązane: bariery korzeniowe, słupy pergoli przesunięte od rur.</li>"
             "<li>Gniazdo jacuzzi poza strefą 1.</li>"
             "<li>Oświetlenie 2700 K bez olśnienia — sprawdzone obliczeniowo.</li></ul></div>")
    H.append("<h2>1. Arkusze</h2>" + T(["Nr", "Zawartość", "Teksty / kolizje"], [[n, d, f"{qa[n][0]} / {qa[n][1]}"] for n, _, d in SHEETS]))
    H.append("<h2>2. Strefy</h2><ol>"
             "<li><b>Taras główny</b> (P153,98, 45 cm nad ogrodem) — od zachodu: grill, jacuzzi dmuchane, stół na 8 osób przed kuchnią, kanapa z fotelami przy HS jadalni.<ul>"
             "<li>Pergola bioklimatyczna nad stołem, jacuzzi i częścią grilla; przy grillowaniu lamele są otwarte.</li>"
             "<li>Od chodnika wzdłuż garażu wchodzi się na taras przy kuchni stopniami S3.</li>"
             "<li>Do ogrodu prowadzą stopnie S2 przed stołem.</li>"
             "<li>Krawędź tarasu ma 45 cm, więc służy jako siedzisko i nie wymaga balustrady.</li></ul></li>"
             "<li><b>Tarasik 1,5 m</b> przed salonem i sypialnią — krzesło i stolik kawowy przy każdym wyjściu, stopnie S1 przy HS salonu.</li>"
             "<li><b>Jacuzzi dmuchane Ø 2,0</b> stoi na polu wzmocnionym 2,2 × 2,2 (płyta 12 cm pod wspornikami co 30 cm).<ul>"
             "<li>Gniazdo 16 A IP44 z osobnym obwodem i RCD 30 mA na ścianie kuchni, 4 m od brzegu — poza strefą 1.</li>"
             "<li>Wodę nalewa się wężem z kranu ZO3, a spuszcza na trawnik.</li></ul></li>"
             "<li><b>Front</b> wg szkicu.<ul>"
             "<li>Podjazd i plac przed garażem.</li>"
             "<li>Wyspa ze świdośliwą.</li>"
             "<li>Dojście bez stopni do podestu na poziomie progu, wzdłuż niego rząd 'Smaragd'.</li>"
             "<li>W narożniku płn.-zach.: utwardzenie z miejscem dla gości i ZG (śmietnik na 5 pojemników, drewutnia, schowek na narzędzia; dach z sedum), "
             "1,8 m od przyłącza wody.</li></ul></li>"
             "<li><b>Strona zachodnia.</b> Chodnik wzdłuż garażu, pas trawnika i rabata 1,5 m z grabami kolumnowymi 'Frans Fontaine' — wysoka osłona tarasu od zachodu.<ul>"
             "<li>Graby stoją z dala od zbiornika i skrzynek (nad nimi rosną tylko trawy).</li>"
             "<li>Przy przyłączu wody, linii ogrodowej i zbiorniku ZD mają bariery korzeniowe.</li></ul></li>"
             "<li><b>Strona wschodnia</b> (sypialnia, garderoba): opaska żwirowa, trawnik i rabata z hortensjami i trawami — bez ścieżek i budynków.</li>"
             "<li><b>Narożniki 6 × 6</b> bez ścieżek, dojście po trawniku.<ul>"
             "<li>Plac zabaw: wieża, zjeżdżalnia, ścianka, piaskownica; strefy EN 1176 mieszczą się w obrysie.</li>"
             "<li>Warzywnik: 3 skrzynie, szklarnia, kompostownik, maliny i borówki, kran deszczówki ZO4.</li></ul></li></ol>")
    agg = {}
    for k, a, t in rows:
        agg["biologicznie czynna" if t == "tak" else k] = agg.get("biologicznie czynna" if t == "tak" else k, 0) + a
    H.append("<h2>3. Bilans terenu</h2>" + T(["Pozycja", "m²", "%"], [[k, f1(a), f1(a / A * 100)] for k, a in agg.items()]) +
             f"<p>Działka wg mapy {f1(A)} m² (PB: 1123 m²). Wymagane ≥ 40 % PBC — jest {f1(pbc / A * 100)} %.</p>")
    H.append("<h2>4. Elementy (numery z E6-01)</h2>" + T(["Nr", "Element", "Wymiary", "Materiał / uwagi"], [[n, t, d, m] for n, t, d, m, _ in G.ELEMENTS], "s"))
    H.append("<h2>5. Rośliny</h2>" + T(["Kod", "Gatunek", "Warstwa", "Sadzenie", "H × S docel. [m]", "Rozstaw [m]", "Szt.", "Woda gruntowa", "Mróz (USDA)", "Uwagi"],
                                       [[c, f"<span>{esc(sp[1])}</span><br><i>{esc(sp[0])}</i>", sp[2], sp[3], f"{f1(sp[4])} × {f1(sp[5])}", f1(sp[6], 2),
                                         hed if c == "Z1" else cnt.get(c, 0), sp[7], sp[8], sp[9]] for c, sp in G.PLANTS.items()], "s") +
             "<p>Białystok to strefa 6a (−23 °C). Wszystkie gatunki mają strefę 3–5, czyli zapas mrozoodporności. "
             "Woda gruntowa 1,0–1,4 m: drzewa i krzewy tolerują wilgotne podłoże, a nad zbiornikiem i skrzynkami rosną tylko trawy o płytkich korzeniach (trzęślica, śmiałek). "
             "Nie ma roślin trujących. Strefy sond obsadzone są tylko trawnikiem; drzewa stoją co najmniej 4 m od sond.</p>")
    H.append("<h2>6. Sondy PC — nowe położenie (PW IS S-01)</h2>" +
             T(["Kryterium", "Wymagane [m]", "SG1", "SG2", "SG3", "Wynik"],
               [[nm, f1(v[0][1])] + [f1(d) for d, _, _ in v] + ["OK" if all(o for _, _, o in v) else "NIE"]
                for nm, v in _group(pr).items()] + [[f"rozstaw {k}", "8,0", f1(d, 2), "", "", "OK" if ok else "NIE"] for k, d, ok in pp]) +
             f"<p>Przegląd siatki co 0,25 m ({s['search'][0]} dopuszczalnych pozycji) z kryterium najkrótszych rowów do wejścia SOL_IN wskazał trójkę "
             f"{xy(s['search'][1][1])}, {xy(s['search'][1][2])}, {xy(s['search'][1][3])}, przyjętą w projekcie. "
             f"Rowy solanki: {f1(s['trench'][0])} → {f1(s['trench'][1])} m. Pień 6 rur biegnie wzdłuż x = 1,40 pod tarasem — trzeba go ułożyć przed tarasem. "
             "W strefach r = 4 m nie ma fundamentów, drzew ani wykopów głębszych niż 0,4 m. Odwierty wykonuje firma wiertnicza wg projektu robót geologicznych, "
             "a położenia sond trzeba uzgodnić z wiertnikiem (rejestr WS).</p>")
    H.append("<h2>7. Kolizje K12 i koordynacja</h2>" + T(["Element", "Sieć / obiekt", "Odległość [m]", "Rozwiązanie"],
                                                         [[a, b, f1(d, 2), r] for a, b, d, r in s["k12"]], "s"))
    pl, ov = s["play"]
    H.append("<p>Plac zabaw (EN 1176): " + "; ".join(f"{esc(n)} — strefa {f1(a)} m² {'w obrysie' if ok else 'POZA obrysem'}" for n, ok, a in pl) +
             (". Strefy nie nachodzą na inne urządzenia." if not ov else ". KOLIZJE stref.") + "</p>")
    H.append("<h2>8. Nawadnianie — 8 sekcji (NAW, deszczówka ZD + dolewka DOL)</h2>" +
             T(["Sekcja", "Zakres", "Pow. / szt.", "Przepływ [m³/h]", "≤ 85 % pompy"],
               [[a, b, f"{f1(c, 0)} {d}", f1(e, 2), "tak" if ok else "NIE"] for a, b, c, d, e, ok in s["irr"]]) +
             f"<p>Założenia: zraszacze turbinowe ok. {f1(G.Q_ROTOR, 0)} mm/h, linia kroplująca ok. {f1(G.Q_DRIP_M2, 0)} l/h/m² w rabatach i "
             f"{f1(G.Q_DRIP_M, 0)} l/h/mb pod grabami kolumnowymi, 2 bublery po 30 l/h na drzewo, pompa DZ-P {f1(G.PUMP_M3H)} m³/h. "
             f"W upalną dobę ogród potrzebuje ok. {f1(s['water'][0], 2)} m³, więc zbiornik ZD 6 m³ wystarcza na ok. {f1(s['water'][1])} dnia, "
             "a dalej uzupełnia go dolewka z sieci DOL. Czujnik GRUNT wstrzymuje podlewanie po deszczu, a sterowanie idzie z HA/ESPHome przez NAW (24 V AC). "
             "Warzywnik (S8) ma osobny harmonogram i kran deszczówki ZO4.</p>")
    gl, bnd = s["glare"]
    H.append("<h2>9. Oświetlenie ogrodu (korekta OG1–OG3 i EL z rev2, 2700 K)</h2>" +
             T(["ID", "Rodzaj", "x; y [m]", "h [m]", "lm", "IP", "Obwód", "Uwagi"],
               [[l["id"], l["kind"], xy(l["xy"]), f1(l["h"] / 1000, 2), l["lm"], l["ip"], l["circ"], l["note"]] for l in G.LIGHTS], "s") +
             "<p><b>Kontrola olśnienia (reflektory drzew OG3).</b> Dla każdego reflektora liczony jest kąt między osią wiązki a kierunkiem do oka widza. "
             "Widzowie to okna salonu, jadalni, kuchni i sypialni oraz okna sąsiadów na parterze (1,6 m) i piętrze (4,5 m), 4 m za granicą. "
             "Warunek: kąt ≥ wiązka/2 + 15° (z kratką antyolśnieniową).</p>" +
             T(["Oprawa", "Cel", "Najbliższy widz", "Zapas kąta [°]", "Wynik"], [[a, b, c, f1(d, 0), "OK" if ok else "NIE"] for a, b, c, d, ok in gl]) +
             "<ul><li>Słupki OG1 mają ULOR 0 % i optykę asymetryczną skierowaną na dojście; kinkiety EL świecą tylko w dół; LED w stopniach jest ukryty pod noskami.</li>"
             f"<li>Najmniejsza odległość oprawy od granicy działki to {f1(min(d for _, d in bnd), 2)} m — reflektor traw OG2.5 przy ogrodzeniu frontowym "
             "(od strony ulicy), skierowany do środka działki.</li>"
             "<li><b>Bez „czarnego lustra” w HS:</b> scena Ogród wieczór (OG3 + OG2 + LED stopni 10 %) włącza się razem ze scenami Kolacja i Film "
             "w salonie i jadalni, więc za szybą widać oświetlone pnie brzóz i trawy zamiast odbicia wnętrza.</li></ul>")
    H.append("<h2>10. Pielęgnacja (1–2 h / tydzień)</h2>" + T(["Miesiąc", "Prace"], CARE) +
             "<p>Na co dzień pracę ograniczają: robot koszący, automatyczne nawadnianie, ściółka w rabatach, brak żywopłotów do strzyżenia, trawy cięte raz w roku (III).</p>")
    tot_c = sum(c for _, c in COST)
    H.append("<h2>11. Etapowanie i koszt (orientacyjnie, w tle)</h2>" + T(["Etap", "Zakres"], STAGES) +
             T(["Pozycja", "tys. zł brutto (materiał + robocizna)"], [[k, v] for k, v in COST] + [["RAZEM (bez kabli i instalacji PW IS)", tot_c]]) +
             f"<p>{esc(OWN)}. Pełny plan etapów z kosztorysem będzie w E7.</p>")
    H.append(f"<h2>12. Rejestr zmian dla innych branż ({len(reg)} pozycji)</h2>" +
             T(["Nr", "ID", "Element", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5]] for r in reg], "s"))
    H.append("<h2>13. Decyzje</h2><ol>"
             "<li><b>Plac zabaw bez huśtawki.</b> Huśtawka bocianie gniazdo (strefa ok. 3,4 × 6,2 m) razem z wieżą nie mieści się w 6 × 6. "
             "Do wyboru: wieża, zjeżdżalnia, ścianka i piaskownica (rekomendacja) albo plac ok. 6,4 × 8 m z huśtawką, kosztem trawnika.</li>"
             "<li><b>Rowery:</b> 5 rowerów w garażu na hakach na ścianie zachodniej i stojak na 3 rowery przy wejściu (rekomendacja), "
             "czy wiata rowerowa na utwardzeniu płn.-zach. (zamiast miejsca dla gości)?</li>"
             "<li><b>Nawierzchnia tarasów:</b> gres 2 cm 60 × 120 na wspornikach (rekomendacja, jak w PB) czy deska z drewna termo?</li>"
             "<li><b>Osłona od zachodu:</b> graby kolumnowe i trawy (rekomendacja), czy dodatkowo pełne przęsła ogrodzenia na odcinku przy tarasie (ok. 10 m)?</li></ol>"
             "<p>Po akceptacji: E7 — pakiet końcowy.</p>")
    H.append("<h2>14. Pliki</h2><ul><li>E6_ogrod.pdf — ten opis + 4 arkusze (rev. B; rev. A w _archiwum\\E6_rev_A)</li><li>DWG\\ i PDF\\: E6-01 … E6-04</li>"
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
          f"WK {sum(r[0] == 'WK' for r in reg)}); PBC {f1(pbc / A * 100)} %")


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
