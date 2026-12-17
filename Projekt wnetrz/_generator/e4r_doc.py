# -*- coding: utf-8 -*-
"""E4 rev. B — opis całego domu (HTML → PDF) + CSV + scalenie z arkuszami E4-01, E4-02, E4-11, E4-03, E4-04 → E4B_oswietlenie.pdf."""
import csv
import math
import subprocess

import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e4c as D
import e4c_doc as CD
import e4r as R
import e4r_sheet as RS
import qa_overlap as QA
import src

OUT = src.OUTP
esc, T, fmtxy = CD.esc, CD.T, CD.fmtxy
SHEETS = [("E4-01", "E4-01_Oswietlenie_parter"), ("E4-02", "E4-02_Oswietlenie_pietro"), ("E4-11", "E4-11_Oswietlenie_strefa_dzienna"),
          ("E4-03", "E4-03_Wytyczne_elektryczne_parter"), ("E4-04", "E4-04_Wytyczne_elektryczne_pietro")]
ROOMNAME = {k: v["name"] for k, v in src.OZC.items()}
KIND = {"DL": "downlight", "SP": "spot kierunkowy", "PEN": "lampa wisząca", "LIN": "oprawa liniowa", "LED": "profil LED", "STEP": "LED stopni",
        "WALL": "kinkiet", "NIGHT": "nocna dopuszkowa", "MIR": "LED lustra (pionowe pasy)"}
DAYMAP = {"Ku1": "Ku1", "Ku2": "Ku2", "Ku3": "Ku3", "Ku4": "Ku4 + J4", "J4": "Ku4 + J4", "J1": "J1", "J2": "J2", "J3": "J3", "S1": "S1", "S2": "S2", "S3": "S3", "S4": "S4"}


def scenes_for(l):
    """Sceny, w których oprawa świeci (z tabel scen E4-11 i SCENES_ROOM)."""
    import e4c_sheet as CS
    pre = next((k for k in DAYMAP if l["id"].startswith(k)), None)
    if l["room"] in ("1.09", "1.10", "1.11") and pre:
        row = next((r for r in CS.SCENE_ROWS if r[0].startswith(DAYMAP[pre])), None)
        out = [f"{sc} {v}" for sc, v in zip(CS.SCENE_COLS, row[1:]) if v not in ("—", "")] if row else []
        return ", ".join(out) or "—"
    key = next((k for k in SCENES_ROOM if l["room"] == k or l["room"] in k.replace("/", " ").split()
                or ("–" in k and k.split("–")[0].strip().split()[-1] <= l["room"] <= "1." + k.split("–")[1].strip()[2:4])), None)
    if key is None:
        return "ręcznie / czujnik"
    gid = l["id"].rstrip("abcdef")
    gid = "ŁP" if gid.startswith("ŁP") else ("P" if gid.startswith(("P02", "P3", "P5")) else gid)
    vals = SCENES_ROOM[key]
    if not any(v for v in vals[1:]):
        return vals[0]
    out = [f"{sc}: {v}" for sc, v in zip(SC, vals) if v not in ("—", "", "wył.") and (gid in v or l["id"] in v)]
    return "; ".join(out) or ("osobny klawisz" if l.get("task") else "Goście / ręcznie")
SC = ["Rano", "Gotowanie", "Kolacja", "Film", "Goście", "Noc", "Wyjście", "Nieobecność"]
SCENES_ROOM = {
    "1.01": ["K1 60 %", "—", "—", "—", "K1 80 %, K2 lustra 100 %", "KN-P1 5 % (MW1)", "wszystko wył. po 60 s", "symulacja K1"],
    "1.02": ["K4 50 %", "—", "K4 20 %", "K4 wył.", "K4 80 %", "K4 10 % + KN-P2 (MW5 / PIR02)", "wył.", "symulacja K4"],
    "1.03 / 1.06 / 1.12–1.14": ["automatycznie: czujniki obecności CZ1–CZ5 → Pr1 / Ga3 / Śl1 / Sp1 / PG1 100 % (w scenie Noc 30 %), LED mebli od kontaktronów; Wyjście — wył.", "", "", "", "", "", "", ""],
    "1.04": ["G1 60 %", "—", "—", "—", "G1 80 %, G3 60 %", "LN01 5 %", "wył.", "—"],
    "1.05": ["Ł1 100 %, Ł2 100 %", "—", "—", "—", "Ł1 60 %, Ł3 40 %", "Ł3 10 % (MW3)", "wył.", "—"],
    "1.07": ["SM1 40 % 3000 K", "—", "—", "SM7 20 %, SM5 5 %", "—", "SM5 5 % (PIR08), LN02", "wył.", "symulacja SM4"],
    "1.08": ["WC1 100 %", "—", "—", "—", "WC1 80 %, WC2 40 %", "WC2 10 % (MW4)", "wył.", "—"],
    "1.09–1.11": ["zob. E4-11 (tabela scen strefy dziennej)", "", "", "", "", "", "", ""],
    "1.15": ["automatycznie: otwarcie bramy → Gr1 + Gr3 100 % na 3 min; Gr2 ręcznie; Wyjście — wył.", "", "", "", "", "", "", ""],
    "2.01": ["K6 50 %", "—", "—", "—", "K6 80 %", "KN1 / KN2 5 % (PIR06 / PIR07)", "wył.", "symulacja K6"],
    "2.02 / 2.04 / 2.05": ["P 60 % (biurka osobnym klawiszem)", "—", "—", "—", "P 80 %", "LN 5 %", "wył.", "symulacja P"],
    "2.03": ["ŁP 100 %, lustro 100 %", "—", "—", "kąpiel: ŁP2.03.07 40 %, ŁP 20 %", "ŁP 60 %", "ŁP2.03.05 10 % (MW7)", "wył.", "—"],
    "2.06 / 2.07": ["Si1 / Si2 ręcznie; PG2 automatycznie od CZ6; Wyjście — wył.", "", "", "", "", "", "", ""],
}


def geo(l):
    if l["kind"] == "MIR":
        return " + ".join(fmtxy(p) for p in l["xy"]) + f", h {l['z'][0] / 1000:.2f}–{l['z'][1] / 1000:.2f}".replace(".", ",")
    if l["kind"] in ("LED",):
        return " + ".join(f"{fmtxy(a)}–{fmtxy(b)}" for a, b in l["xy"])
    if l["kind"] in ("PEN", "STEP"):
        return f"{fmtxy(l['xy'][0])}–{fmtxy(l['xy'][1])}"
    return fmtxy(l["xy"])


def lm(l):
    if l["kind"] == "MIR":
        return f"{l['lmm']} lm/m × {len(l['xy'])} × {(l['z'][1] - l['z'][0]) / 1000:.1f} m".replace(".", ",")
    if "lmm" in l:
        segs = l["xy"] if l["kind"] == "LED" else [l["xy"]]
        return f"{l['lmm']} lm/m × {sum(math.dist(a, b) for a, b in segs) / 1000:.1f} m".replace(".", ",")
    s = f"{l['lm']} lm" + (f" + {l['up']} ↑" if l.get("up") else "")
    if l["kind"] == "LIN":
        s += f" ({l['dl'] / 1000:.1f} m)".replace(".", ",")
    return s


def params(l):
    p = [KIND[l["kind"]] + (" ze skosem" if l.get("tilt") else "")]
    if l.get("beam") and l["kind"] in ("DL", "SP"):
        p.append(f"{l['beam']}°")
    p.append(lm(l))
    p.append(f"{l['cct']}, CRI {l['cri']}")
    if l.get("ip"):
        p.append(l["ip"])
    if l.get("ugr"):
        p.append(f"UGR {l['ugr']}")
    return ", ".join(p)


def main():
    pod = OUT / "Podglad"
    CD.isolux("Pełne (Goście / sprzątanie)", pod / "E4-11_izoluks_pelne.png")
    CD.isolux("Kolacja", pod / "E4-11_izoluks_kolacja.png")
    qa = {}
    for num, _ in SHEETS:
        f = src.GEN / "out" / f"{num}.dxf"
        t, tt, ts, tl = QA.check(f)
        qa[num] = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(f)))
    errs_d, errs_r = D.checks(), R.checks()
    zs_d = D.zone_stats(D.SCENES["Pełne (Goście / sprzątanie)"], "Pełne (Goście / sprzątanie)")
    zs_r = R.zone_stats()
    refl = D.tv_reflection()
    ravg_d = D.room_avg({}, D.grid(100.0))[0]
    allL = [dict(l, floor=0) for l in D.LUM] + R.LUM
    # ------------------------------------------------ CSV
    sched = []
    for l in allL:
        sp = R.spec(l, l["floor"])
        sched.append([l["id"], l["room"], KIND[l["kind"]] + (" ze skosem" if l.get("tilt") else "") + (f" {l['beam']}°" if l["kind"] in ("DL", "SP") else ""),
                      sp["lm"], str(sp["W"]).replace(".", ","), l["cct"], l["cri"], sp["ugr"], l.get("ip", "IP20"), sp["mont"], sp["otw"], sp["grp"], l["ctrl"], scenes_for(l)])
    with open(OUT / "CSV" / "E4B_oprawy.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ID", "Kond.", "Pom.", "Rodzaj", "Położenie [m]", "lm", "W", "CCT", "CRI", "UGR", "IP", "Montaż", "Otwór", "Grupa", "Sterowanie (rev2)", "Sceny",
                    "Względem rev2", "Położenie — z czego wynika"])
        for l, r in zip(allL, sched):
            w.writerow([l["id"], "parter" if l["floor"] == 0 else "piętro", l["room"], r[2], geo(l), *r[3:12], r[12], r[13], l["rev2"], l["why"]])
        for i in R.UNCHANGED:
            p = next(q for q in src.SPEC["points"] if q["id"] == i)
            w.writerow([i, "parter" if p["room"].startswith("1.") else "piętro", p["room"], "rev2", fmtxy(p["xy"]), p["desc"], p["ctrl"], "bez zmian", "element mebla / kinkiet / nocna — wg rev2"])
    reg = []
    for l in allL:
        if not l["rev2"].startswith("bez zmian"):
            reg.append(("WE", l["id"], l["room"], "punkt świetlny", l["rev2"], l["why"]))
    for i, room, why in R.REMOVED:
        reg.append(("WE", i, room, "punkt świetlny", "usunięty", why))
    for d in D.DEV:
        if d[5] != "—":
            reg.append((d[5], d[0], "", d[1], f"{fmtxy(d[2])} → {fmtxy(d[3])}", d[4]))
    devs = {d["id"]: d for d in R.ceiling_devices()}
    for did, (xy, why, rg) in R.MOVES.items():
        reg.append((rg, did, devs[did]["room"], devs[did]["kind"], f"{fmtxy(devs[did]['old'])} → {fmtxy(xy)}", why))
    for n, r, xy, h, d in RS.ENEW:
        reg.append(("WE", n, r, "punkt instalacji", f"nowy {fmtxy(xy)}" + (f", h {h}" if h else ""), d))
    for pid, (xy, d) in RS.EMOVE.items():
        p = next(q for q in src.SPEC["points"] if q["id"] == pid)
        reg.append(("WE", pid, p["room"], "gniazdo", f"{fmtxy(p['xy'])} → {fmtxy(xy)}", d))
    for i, r, d in RS.ECHG:
        reg.append(("WE", i, r, "gniazdo", "zmiana funkcji", d))
    for a, b, c in RS.CTRL:
        reg.append(("WE", a, b, "sterowanie", "zmiana / nowe wyjście", c))
    reg.append(("WE", "W15", "2.03", "urządzenie", "piec sauny 9 → ≈ 6 kW (do potwierdzenia z decyzją Z18)", "kabina 210 × 120 × 205 ≈ 5,2 m³; RP1-Q21 bez zmian kabla"))
    reg = [(r[0], f"{r[0]}-B{i + 1:02d}", *r[1:]) for i, r in enumerate(reg)]
    with open(OUT / "CSV" / "E4B_rejestr_zmian.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Rejestr", "Nr", "ID", "Pom.", "Rodzaj", "Zmiana", "Uzasadnienie"])
        w.writerows(reg)
    with open(OUT / "CSV" / "E4B_sceny.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Pomieszczenie"] + SC)
        for k, v in SCENES_ROOM.items():
            w.writerow([k] + v)
        for r in RS_SCENES_DAY():
            w.writerow(r)
    nWE, nWS = sum(1 for r in reg if r[0] == "WE"), sum(1 for r in reg if r[0] == "WS")
    # ------------------------------------------------ podglądy
    for num, name in SHEETS:
        d = fitz.open(str(OUT / "PDF" / f"{name}.pdf"))
        d[0].get_pixmap(dpi=110).save(str(pod / f"{name}.png"))
    crops = []
    for name, fr, fn in (("E4-01_Oswietlenie_parter", (0.035, 0.03, 0.70, 0.98), "E4-01_plan.png"), ("E4-02_Oswietlenie_pietro", (0.035, 0.03, 0.70, 0.98), "E4-02_plan.png")):
        d = fitz.open(str(OUT / "PDF" / f"{name}.pdf"))
        pg = d[0]
        r = pg.rect
        clip = fitz.Rect(r.x0 + r.width * fr[0], r.y0 + r.height * fr[1], r.x0 + r.width * fr[2], r.y0 + r.height * fr[3])
        pg.get_pixmap(dpi=150, clip=clip).save(str(pod / fn))
        crops.append(fn)
    # ------------------------------------------------ HTML
    H = [CD_STYLE]
    H.append("<h1>Bagnówka — E4 rev. B: oświetlenie i wytyczne elektryczne (cały dom)</h1>"
             "<p class='meta'>2026-12-10 • parter i piętro • podstawa: E2 rev. D (meble), E3, PW elektryki rev2 (ID zachowane), PW IS wyd. 0 (nawiewy, wywiewy), "
             "PW konstrukcji (belki) • standard przyjęty przez inwestora na pilotażu strefy dziennej (E4-11)</p>")
    H.append("<div class='box'><b>Uwagi inwestora do pilotażu (2026-12-10) — wprowadzone.</b><ul>"
             "<li><b>Bez sufitu podwieszanego nad sofą</b> (nad stropem nadciąg Poz-0.1, nie ma czego maskować): szczelina S3a i pas GK D1-W usunięte. Ściana za sofą bez światła — w ekranie TV 98″ i tak odbija się ona aż do " + f"{refl[0][2] / 1000:.2f}".replace(".", ",") + " m, więc to również lepsze dla filmu.</li>"
             "<li><b>LED tylko w karniszu i w zabudowie za TV.</b> Karnisz to maskownica 15 × 15 cm przykręcona do stropu tylko nad oknem (detal D1), nie sufit. "
             "Zabudowa TV Ś8 ma dwie wnęki LED: górną na ścianę i dolną nad szafką (nowy detal D2). Tę samą zasadę stosuję w całym domu: karnisze w 1.04 i 1.07, zabudowa TV w 1.07, "
             "żadnych obniżeń GK (także w wiatrołapie, gdzie E2 przewidywało obniżenie).</li>"
             "<li>Analizę odbić w ekranie przeliczyłem dla TV 98″ (wcześniej przyjąłem 65″). Z sofy widać w ekranie całą ścianę zach. i część zasłony. Żadna oprawa sufitowa się nie odbija. W scenie Film świeci tylko S4 za ekranem.</li>"
             "<li><b>Przegląd kontrolny przed E5:</b> sprawdziłem wszystkie położenia na geometrii rysunku (bloki, szafy, łuki drzwi), a nie na podglądzie. Poprawione: oś drzwi wejściowych 10,68, oś spiżarni 5,07, oś drzwi 2.03 10,56, fronty szaf 1.06 / 1.07 / 1.12 oraz opisy. Uzupełniłem wymagania briefu: tabelę opraw w formacie 4.3 (W, montaż, otwór, grupa, sceny — załącznik A), natężenie pionowe na twarzy przy lustrach (pionowe pasy LED w 1.01, 1.05, 1.08, 2.03), kontrolę metodą sprawności i drugą oprawę ogólną w pokojach dzieci.</li>"
             f"<li>Wyniki strefy dziennej po zmianach (scena Pełne): stolik kawowy {zs_d[4]['Em']} lx, przed TV {zs_d[5]['Em']} lx, salon średnio {ravg_d['1.09']} lx (wcześniej 172). Cele nadal spełnione.</li></ul></div>")
    H.append("<h2>1. Standard — ten sam w każdym pomieszczeniu</h2><ol>"
             "<li><b>Oś z mebla, drzwi lub strefy pracy.</b> Każda oprawa ma w zestawieniu zapisane, z czego wynika jej położenie; na arkuszach jest zwymiarowana od lic ścian.</li>"
             "<li><b>Rytm i symetria.</b> Oprawy w linii dzielą ją równo (np. hol piętra co 1,85 m, wiatrołap co 1,30 m) albo stoją w osiach drzwi, umywalek i szaf.</li>"
             "<li><b>Nic nad głowami</b> siedzących i leżących: łóżka, sofy, fotele, WC — co najmniej 0,60 m w rzucie. Przy biurkach oprawy stoją przed użytkownikiem, nad blatem.</li>"
             "<li><b>Koordynacja sufitu.</b> Nawiewy, wywiewy, czujki i głośniki stoją w tych samych osiach. Oprawy są co najmniej 0,40 m od nawiewów i 0,50 m od czujek. Na parterze puszki są poza obrysem belek; na piętrze oprawy na skosach stoją tylko nad meblami.</li>"
             "<li><b>Sprawdzenie obliczeniem</b> punkt po punkcie (rozsył cos^m, oprawy liniowe jako szereg źródeł, składowa odbita, MF 0,8). Na piętrze wysokość każdej oprawy pochodzi z modelu dachu.</li>"
             "<li><b>LED tylko z funkcją</b>: karnisze (zasłona zamiast czarnej szyby), zabudowa TV, meble (rev2), półka przy wannie. Bez sufitów podwieszanych.</li></ol>")
    # pomieszczenia
    H.append("<h2 class='pb'>2. Pomieszczenie po pomieszczeniu — położenie każdej oprawy</h2>"
             "<p>Współrzędne w metrach względem osi 1/A (y ujemne na południe). Strefa dzienna 1.09–1.11 jest szczegółowo na arkuszu E4-11 i w zestawieniu poniżej; "
             "punkty mebli, kinkiety i oprawy nocne bez zmian względem rev2 są wymienione na arkuszach.</p>")
    order = ["1.11", "1.10", "1.09", "1.01", "1.02", "1.03", "1.04", "1.05", "1.06", "1.07", "1.08", "1.12", "1.13", "1.14", "1.15", "2.01", "2.02", "2.03", "2.04", "2.05", "2.06", "2.07"]
    notes = {
        "1.01": "Wszystkie oprawy stoją w jednej osi od drzwi wejściowych do węzła z korytarzem (K4a), co 1,30 m. Lustra mają własne pionowe LED: światło pada na twarz z przodu, bez cieni pod oczami. Obniżenie GK z karty E2 skreślone.",
        "1.02": "Oprawy stoją w osiach drzwi, więc próg i klamka są zawsze oświetlone. K4a leży na przecięciu osi wejścia i osi korytarza. Czujka dymu DET07 przeniesiona na oś, w połowie odstępu.",
        "1.03": "Oprawy stoją 0,30 m przed frontami pralki, suszarki i szaf, nie na środku pomieszczenia. Światło wpada do bębna i do szaf.",
        "1.04": "Para G1a/G1b z nawiewem pośrodku na tej samej osi. Nad biurkiem oprawa liniowa UGR < 16 równoległa do monitora: przed użytkownikiem, więc jej odbicie w ekranie jest poza polem widzenia. Do 500 lx — lampa biurkowa.",
        "1.05": "Dwie osie: umywalka zach. (Ł1a, Ł1c) oraz umywalka wsch. z kabiną (Ł1b, Ł6). Nad umywalkami oprawy 36° nad przednią połową blatu, twarz oświetlają trzy pionowe pasy LED w szafce lustrzanej (Ł2): każda osoba ma światło z obu stron, ok. 430 lx na twarzy.",
        "1.06": "W rev2 oprawa Ga3 wypadała 4 cm od wywiewu. Teraz para opraw stoi w osi przejścia, a wywiew pośrodku między nimi.",
        "1.07": "Jedna oś (x 14,86) prowadzi przejściem przy szafie i pasem przed łóżkiem. Oprawy przed łóżkiem są symetryczne względem osi łóżka i TV. Nawiew był nad nogami śpiących, przeniosłem go na oś łóżka między SM1c i SM1d. Przy łóżku kinkiety rev2, nad oknem karnisz z LED, na ścianie TV zabudowa Ś8 z LED jak w salonie.",
        "1.08": "Oprawa nad umywalką, a nie nad głową siedzącego na WC (jak w rev2). Lustro ma pionowe pasy LED po bokach (WC3).",
        "1.13": "Oprawa liniowa wzdłuż przejścia między regałami oświetla obie ściany półek. Kończy się przed podciągiem Poz-0.5. Czujka ciepła i wywiew przesunięte tak, by zachować odstępy normowe.",
        "1.14": "Oprawa liniowa IP65 w środku pasa obsługi przed pompą ciepła, buforem i zasobnikiem. Czujnik obecności przeniesiony nad drzwi, gdzie wykrywa wejście.",
        "1.15": "W rev2 oprawy Gr1 wisiały w strefie otwartej bramy segmentowej: otwarta brama by je zasłaniała. Teraz są dwa rzędy opraw liniowych w poprzek stanowisk, po obu stronach podciągu Poz-0.4. Czujka ciepła przeniesiona ze spodu podciągu na strop.",
        "2.01": "Jedna oś przez cały hol w pasie wspólnym dla wszystkich jego części, rytm 1,85 m. Oprawy stoją na płaskim suficie +2,50 i nie wiszą nad otworem schodów. Przy fotelu kinkiet do czytania.",
        "2.02": "Dwie oprawy ogólne na granicy płaskiego sufitu, między łóżkiem a szafą — jedna to za mało do zabawy na podłodze w pokoju 18 m². Nad biurkiem dwie oprawy w ćwiartkach długości blatu, na skosie, z kompensacją kąta.",
        "2.03": "Oś drzwi wyznacza oprawy i wywiew (przeniesiony bliżej kabiny i wanny). Przy umywalce światło z boku, a nie zza głowy; twarz oświetlają pionowe pasy LED lustra. Nad wanną nie ma oprawy, bo patrzyłaby w oczy leżącemu; zamiast niej LED w półce pod skosem. Kabina ma własną oprawę IP65.",
        "2.04": "Jak 2.02: para opraw ogólnych na płaskim suficie (oś strefy łóżka i środek wolnej podłogi), dwie oprawy nad biurkiem przy ścianie wsch.",
        "2.05": "Jak 2.02: para opraw ogólnych na linii między szafą a łóżkiem (płaski sufit). Biurko stoi pod skosem; oprawy nad środkiem jego głębokości.",
        "2.06": "W rev2 oprawa Si1b była na skosie +1,87, na wysokości głowy. Teraz oprawy liniowe UGR < 16 stoją w pasie płaskim pod kalenicą, nad przejściami między bieżnią, rowerem i stacją, a nie nad ćwiczącym.",
        "2.07": "Pomieszczenie jest niskie (+0,80…+1,93). Oprawy rev2 nad strefą składowania zostają; przy ścianie płn. jest przejście bez opraw.",
    }
    for r in order:
        ls = [l for l in allL if l["room"] == r or (r == "1.02" and l["id"].startswith("K4"))]
        if r == "1.10":
            ls = [l for l in allL if l["room"] == "1.10"]
        if not ls:
            continue
        H.append(f"<h3>{r} {esc(ROOMNAME.get(r, ''))}</h3>")
        if r in notes:
            H.append(f"<p>{esc(notes[r])}</p>")
        H.append(T(["ID", "Położenie — z czego wynika", "Parametry", "Sterowanie", "Względem rev2"],
                   [[l["id"], l["why"], params(l), l["ctrl"], l["rev2"]] for l in ls], "s"))
    # wyniki
    H.append("<h2 class='pb'>3. Wyniki obliczeń — scena Pełne</h2>"
             "<p>Natężenie poziome na wysokości zadania (blat 0,85–0,91 m, stół i biurko 0,75 m, posadzka 0 m), bezpośrednie + odbite, MF 0,8, ρ 0,5 (wieczór). "
             "Cele dla domu (PN-EN 12464-1 nie obejmuje mieszkań, przyjęte jak dla podobnych zadań): blat 500, biurko 300 + lampa (500), łazienka przy lustrze 300, komunikacja 100 lx.</p>")
    rows = []
    for s in zs_d:
        rows.append([s["room"], s["name"], f"{s['z'] / 1000:.2f}".replace(".", ","), s["Em"], s["Emin"], f"{s['U0']:.2f}".replace(".", ","),
                     f"{s['Et']} / {s['U0t']:.1f}".replace(".", ","), "<span class='ok'>✓</span>" if s["ok"] else "<span class='no'>✗</span>"])
    for s in zs_r:
        rows.append([s["room"], s["name"], f"{s['z'] / 1000:.2f}".replace(".", ","), s["Em"], s["Emin"], f"{s['U0']:.2f}".replace(".", ","),
                     f"{s['Et']} / {s['U0t']:.1f}".replace(".", ","), "<span class='ok'>✓</span>" if s["ok"] else "<span class='no'>✗</span>"])
    H.append(T(["Pom.", "Strefa", "z [m]", "Em [lx]", "Emin", "U0", "cel Em / U0", ""], rows))
    nok = sum(1 for s in zs_d + zs_r if s["ok"])
    H.append(f"<p><b>{nok} z {len(zs_d) + len(zs_r)} stref spełnia cele.</b> Średnie na 0,75 m: " +
             ", ".join(f"{k} {v[0]} lx" for k, v in R.room_avg().items()) + ".</p>")
    mir = R.mirror_check()
    H.append("<h3>Lustra — natężenie pionowe na twarzy (h 1,60, 0,3–0,6 m przed lustrem; cel briefu 300–500 lx)</h3>")
    H.append(T(["Lustro", "Pom.", "Punkt twarzy [m]", "z pasów LED lustra", "z opraw sufitowych", "odbite", "Ev [lx]", ""],
               [[m["id"], m["room"], fmtxy(m["face"]), m["mirror"], m["ceiling"], m["ind"], m["Ev"], "<span class='ok'>✓</span>" if m["ok"] else "<span class='no'>✗</span>"] for m in mir]))
    H.append("<p>Pionowe pasy LED stoją po obu stronach twarzy (boczne światło wg briefu). Downlighty nad umywalkami dodają niewiele światła na twarz (10–80 lx), oświetlają za to umywalkę i blat.</p>")
    effs = R.efficiency([dict(l, floor=0) for l in D.LUM])
    H.append("<h3>Metoda sprawności (kontrola wymagana briefem): E = Φ · UF · MF / A</h3>"
             "<p>Φ — oprawy ogólne + 50 % strumienia LED i luster; UF z indeksu pomieszczenia k = A / (h_m · (a + b)) dla downlightów, ρ 0,7 / 0,5 / 0,2; MF 0,8; "
             "hol piętra bez otworu schodów. Metoda daje średnią z całego pomieszczenia i jest zachowawcza dla małych pomieszczeń (UF 0,38). "
             "Strefy zadań (blat, biurko, lustro) sprawdzono punktowo powyżej.</p>")
    H.append(T(["Pom.", "Rodzaj", "A [m²]", "k", "UF", "Φ [lm]", "E śr. [lx]", "cel [lx]", ""],
               [[e["room"], e["typ"], str(e["A"]).replace(".", ","), str(e["k"]).replace(".", ","), str(e["UF"]).replace(".", ","), e["phi"], e["E"], e["Et"],
                 "<span class='ok'>✓</span>" if e["ok"] else "<span class='no'>✗</span>"] for e in effs]))
    H.append("<p><b>Odbicia w ekranie TV 98″ (salon):</b> " + "; ".join(
        f"{nm}: ściana zach. widoczna {a / 1000:.2f}–{b / 1000:.2f} m".replace(".", ",") + (", oprawy: " + ", ".join(v) if v else ", oprawy sufitowe — brak") +
        (", zasłona płd. — widoczna" if c else "") for nm, a, b, v, c in refl) + ". Dlatego w scenie Film świeci tylko S4 za ekranem (10 %, 6500 K).</p>")
    H.append("<div class='two'><div><img src='" + (pod / "E4-11_izoluks_pelne.png").as_uri() + "'></div><div><img src='" + (pod / "E4-11_izoluks_kolacja.png").as_uri() + "'></div></div>")
    # piętro — wysokości
    H.append("<h3>Piętro — wysokość montażu opraw (model dachu, skos 30°)</h3>")
    H.append(T(["ID", "Pom.", "Sufit w miejscu oprawy", "Montaż"],
               [[l["id"], l["room"], f"+{R.zc(l) / 1000:.2f}".replace(".", ","), "na skosie — kompensacja kąta 30°" if l.get("tilt") or R.zc(l) < 2490 else "sufit płaski GK"]
                for l in R.LUM if l["floor"] == 1 and l["kind"] in ("DL", "LIN")], "s"))
    # koordynacja
    H.append(f"<h2 class='pb'>4. Rejestr zmian dla innych branż — {nWE} × WE (elektryka), {nWS} × WS (sanitarna)</h2>"
             "<p>Pełna lista w CSV/E4B_rejestr_zmian.csv. Zmiany WS to przesunięcia nawiewników i wywiewników w obrębie tego samego pomieszczenia, bez zmiany wydatków. "
             "Zmiany WE to nowe lub przesunięte puszki, kanały PWM i wyjścia IO z rezerwy modułów (rezerwa ≥ 30 % wg PW rev2) oraz przesunięcia czujek.</p>")
    H.append(T(["Nr", "ID", "Pom.", "Rodzaj", "Zmiana", "Uzasadnienie"], [[r[1], r[2], r[3], r[4], r[5], r[6]] for r in reg if r[4] != "punkt świetlny"], "s"))
    H.append("<p>Punkty świetlne nowe lub przesunięte (" + str(sum(1 for r in reg if r[4] == "punkt świetlny")) + "): " +
             esc(", ".join(r[2] for r in reg if r[4] == "punkt świetlny")) + " — położenia i uzasadnienia w rozdziale 2 i na arkuszach.</p>")
    # sceny
    H.append("<h2>5. Sceny (lokalnie w ESPHome; Home Assistant tylko jako nakładka)</h2>")
    H.append(T(["Pomieszczenie"] + SC, [[k] + v for k, v in SCENES_ROOM.items()], "s"))
    H.append("<h3>Strefa dzienna (E4-11)</h3>")
    H.append(T(["Obwód"] + RS_COLS(), [r for r in RS_SCENES_DAY()], "s"))
    # sprawdzenia
    H.append("<h2 class='pb'>6. Sprawdzenia</h2><ul>"
             f"<li>Kontrole geometrii: strefa dzienna {len(errs_d)} błędów, reszta domu {len(errs_r)} błędów. Sprawdzane są odstępy od nawiewów, wywiewów i czujek, belki, głowy siedzących, wysokość skosu, ID oraz to, czy każdy punkt rev2 ma decyzję.</li>"
             "<li>Arkusze — kolizje opisów (tekst/tekst, tekst/symbol, tekst/linia, ramka): " + ", ".join(f"{k}: {v[0]} tekstów, {v[1]} kolizji" for k, v in qa.items()) + ".</li>"
             "<li>Ograniczenie metody: obliczenia stosują uproszczoną bryłę fotometryczną (cos^m z kąta połówkowego). Po wyborze konkretnych opraw warto przeliczyć salon, kuchnię i pokoje dzieci w DIALux evo z plikami LDT producenta; arkusze DWG da się wczytać jako podkład.</li></ul>")
    H.append("<h2>7. Decyzje dla inwestora</h2><ol>"
             "<li><b>Przesunięcia nawiewów i wywiewów (WS):</b> 1.04 (w oś opraw), 1.07 (znad łóżka), 2.03 (bliżej kabiny), 1.13 (miejsce na czujkę), a ze strefy dziennej 1.09 i 1.10. Rekomenduję wszystkie — wydatki się nie zmieniają.</li>"
             "<li><b>Oprawy nad biurkami</b> (1.04, 2.02, 2.04, 2.05) na osobnym klawiszu — rekomenduję. Lampa biurkowa nadal potrzebna do 500 lx.</li>"
             "<li><b>Zabudowa TV z LED w sypialni (SM7)</b>, jak w salonie — rekomenduję, bo zabudowa Ś8 jest już w E3. Alternatywa: TV na zwykłym wieszaku, bez LED.</li>"
             "<li><b>Karnisze w maskownicach</b> w 1.04 (dwa okna) i 1.07 — rekomenduję, dla spójności z salonem i jadalnią.</li>"
             "<li><b>Garaż:</b> oprawy liniowe w poprzek stanowisk zamiast nad otwartą bramą. Do potwierdzenia wysokość prowadnic bramy u producenta (przyjąłem koniec otwartej bramy ≈ 2,9 m od nadproża).</li>"
             "<li>Otwarte z wcześniejszych etapów: ping-pong (E2), kieszeń GK zasłony / witryna Z07, wielkość sauny Z18 (moc pieca W15).</li></ol>")
    H.append("<h2 class='pb'>Załącznik A — zestawienie opraw w formacie 4.3 (rozszerzone)</h2>"
             "<p>Moc szacowana dla opraw o skuteczności 80 lm/W (downlighty dark-light), 110 lm/W (liniowe), 10 W/m na 1000 lm/m (LED). Grupy LED wg D2: A — LED 24 V PWM z rozdzielnicy, "
             "B — LED stałe z zasilaczem w meblu (kontaktron / czujnik), C — LED z lokalnym zasilaczem LZ; oprawy 230 V bez grupy, ściemnianie trailing edge. "
             "Punkty rev2 bez zmian (LED mebli, kinkiety, nocne) — wg PW elektryki rev2.</p>")
    H.append(T(["ID", "Pom.", "Typ", "lm", "W", "CCT", "CRI", "UGR", "IP", "Montaż", "Otwór", "Gr.", "Sterowanie", "Sceny"], sched, "s"))
    H.append("<h2>8. Pliki</h2><ul>"
             "<li>E4B_oswietlenie.pdf — ten opis + arkusze A2: E4-01, E4-02 (plan sufitu i oświetlenia), E4-11 (strefa dzienna z detalami D1, D2 i przekrojem A-A), E4-03, E4-04 (wytyczne elektryczne)</li>"
             "<li>DWG\\ i PDF\\: E4-01_Oswietlenie_parter, E4-02_Oswietlenie_pietro, E4-11_Oswietlenie_strefa_dzienna, E4-03_Wytyczne_elektryczne_parter, E4-04_Wytyczne_elektryczne_pietro</li>"
             "<li>CSV\\: E4B_oprawy.csv, E4B_rejestr_zmian.csv, E4B_sceny.csv</li>"
             "<li>Podglad\\: PNG arkuszy, izoluksy strefy dziennej</li>"
             "<li>_generator: e4c.py (strefa dzienna) + e4r.py (reszta domu) → e4c_sheet.py, e4r_sheet.py → qa_overlap.py → CADCraft → e4r_doc.py</li>"
             "<li>Pilotaż strefy dziennej (wersja przed uwagami) → _archiwum\\E4_rev_B_pilot; rev. A → _archiwum\\E4_rev_A</li></ul></body></html>")
    hp = src.GEN / "out" / "E4B_dom_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E4B_dom_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    "--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wr = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        wr.add_page(p)
    for num, name in SHEETS:
        for p in PdfReader(str(OUT / "PDF" / f"{name}.pdf")).pages:
            wr.add_page(p)
    with open(OUT / "E4B_oswietlenie.pdf", "wb") as f:
        wr.write(f)
    fitz.open(str(pdf))[0].get_pixmap(dpi=90).save(str(pod / "E4B_opis_str1.png"))
    print(f"opis {n} str. + {len(SHEETS)} arkuszy; QA {qa}; kontrole {len(errs_d)}/{len(errs_r)}; WE {nWE}, WS {nWS}; strefy OK {nok}/{len(zs_d) + len(zs_r)}")


def RS_COLS():
    import e4c_sheet
    return e4c_sheet.SCENE_COLS


def RS_SCENES_DAY():
    import e4c_sheet
    return e4c_sheet.SCENE_ROWS


CD_STYLE = """<html><head><meta charset='utf-8'><style>
@page { size: A4 landscape; margin: 11mm 12mm 11mm 13mm; } body { font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.34; color:#111; }
h1 { font-size: 16pt; margin: 0 0 1mm 0; } h2 { font-size: 11pt; margin: 4mm 0 1.5mm 0; border-bottom: 1px solid #999; page-break-after: avoid; }
h3 { font-size: 9.5pt; margin: 2.5mm 0 1mm 0; page-break-after: avoid; } p { margin: 1mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.5mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.4pt; } td { font-size: 7.6pt; } table.s td { font-size: 7pt; } tr { page-break-inside: avoid; }
.box { border: 1px solid #555; padding: 2mm 3mm; margin: 2mm 0; background: #f6f6f6; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
img { max-width: 100%; } .pb { page-break-before: always; } .ok { color: #0a6b1c; font-weight: bold; } .no { color: #a01818; font-weight: bold; }
.two { display: flex; gap: 4mm; } .two > div { flex: 1; }
</style></head><body>"""

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    main()
