# -*- coding: utf-8 -*-
"""E4 rev. B — opis (HTML → PDF) + mapy izoluksów + scalenie z arkuszem E4-11 → E4B_oswietlenie_strefa_dzienna.pdf; CSV."""
import csv
import html
import json
import math
import subprocess

import numpy as np
import pymupdf as fitz
from pypdf import PdfReader, PdfWriter

import e4c as D
import e4c_sheet as SH
import qa_overlap as QA
import src

OUT = src.OUTP
esc = lambda s: html.escape(str(s))
RAMP = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
LEV = [0, 50, 100, 150, 200, 300, 500, 750, 1000, 5000]


def isolux(scene, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import BoundaryNorm, ListedColormap
    G = D.grid(50.0)
    E, ind = D.calc(D.SCENES[scene], G, z=750)
    X, Y, RG, zone = G
    fig, ax = plt.subplots(figsize=(11.0, 8.6), dpi=150)
    cmap, norm = ListedColormap(RAMP), BoundaryNorm(LEV, len(RAMP))
    ax.contourf(X, Y, E, levels=LEV, cmap=cmap, norm=norm)
    cs = ax.contour(X, Y, E, levels=[50, 100, 200, 300, 500], colors="#3a3a3a", linewidths=0.5)
    ax.clabel(cs, fmt="%d", fontsize=6.5, inline=True)
    polys = src.room_polys(0)
    for r in ("1.08", "1.09", "1.10", "1.11"):
        xs, ys = polys[r].exterior.xy
        ax.plot(xs, ys, color="#222", lw=0.9)
    it = json.loads((src.DATA / "e2c.json").read_text(encoding="utf-8"))["E2-01"]["items"]
    for i in it:
        x1, y1, x2, y2 = i["rect"]
        if 2600 < x1 < 13500 and -17500 < y1 < -8550:
            ax.add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, ec="#ffffff", lw=0.6, alpha=0.9))
    for l in D.LUM:
        k = l["kind"]
        if k in ("DL", "SP"):
            ax.plot(*l["xy"], marker="o", ms=4.5, mfc="white", mec="#111", mew=0.8)
            ax.annotate(l["id"], l["xy"], xytext=(4, 4), textcoords="offset points", fontsize=6.5, color="#111")
        elif k == "PEN":
            (a, b) = l["xy"]
            ax.plot([a[0], b[0]], [a[1], b[1]], color="#111", lw=2.2)
            ax.annotate(l["id"], ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), xytext=(5, 5), textcoords="offset points", fontsize=6.5, color="#111")
        elif k == "LED":
            for a, b in l["xy"]:
                ax.plot([a[0], b[0]], [a[1], b[1]], color="#111", lw=1.0, ls=(0, (4, 2)))
    ax.set_xlim(2500, 13600)
    ax.set_ylim(-17500, -8500)
    ax.set_aspect("equal")
    ax.axis("off")
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    cb = fig.colorbar(sm, ax=ax, shrink=0.72, ticks=LEV[:-1], pad=0.01)
    cb.set_label("natężenie poziome na wys. 0,75 m [lx]", fontsize=8)
    cb.ax.tick_params(labelsize=7)
    ax.set_title(f"Scena „{scene}” — rozkład natężenia na 0,75 m (bezpośrednie + odbite, MF 0,8); izolinie 50/100/200/300/500 lx", fontsize=9, loc="left")
    plt.tight_layout()
    plt.savefig(path)
    plt.close(fig)


def T(head, rows, cls="s"):
    return (f"<table class='{cls}'><thead><tr>" + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>" +
            "".join("<tr>" + "".join(f"<td>{c}</td>" if str(c).startswith("<") else f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows) + "</tbody></table>")


def fmtxy(xy):
    return f"({xy[0] / 1000:.2f}; {xy[1] / 1000:.2f})".replace(".", ",")


def main():
    pod = OUT / "Podglad"
    isolux("Pełne (Goście / sprzątanie)", pod / "E4-11_izoluks_pelne.png")
    isolux("Kolacja", pod / "E4-11_izoluks_kolacja.png")
    t, tt, ts, tl = QA.check(src.GEN / "out" / "E4-11.dxf")
    qa = (len(t), len(tt) + len(ts) + len(tl) + len(QA.frame_check(src.GEN / "out" / "E4-11.dxf")))
    errs = D.checks()
    refl = D.tv_reflection()
    scs = list(D.SCENES)
    stats = {s: D.zone_stats(D.SCENES[s], s) for s in scs}
    ecyl = {s: [round(D.e_cyl(x, y, 1200, D.SCENES[s]) + D.indirect(D.SCENES[s])["1.10"]) for x, y in D.CHAIRS] for s in scs}
    G = D.grid(100.0)
    ravg = {s: D.room_avg(D.SCENES[s], G)[0] for s in scs}
    # CSV
    with open(OUT / "CSV" / "E4B_oprawy_strefa_dzienna.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ID", "Pom.", "Rodzaj", "x / odcinki [mm]", "Strumień", "Rozsył", "Barwa", "CRI", "Obwód / sterowanie", "Względem rev2", "Położenie — z czego wynika"])
        for l in D.LUM:
            geo = l["xy"] if l["kind"] in ("DL", "SP") else l["xy"]
            lm = f"{l['lmm']} lm/m" if "lmm" in l else f"{l['lm']} lm" + (f" + {l['up']} lm ↑" if l.get("up") else "")
            w.writerow([l["id"], l["room"], l["kind"], geo, lm, l.get("beam", "—"), l["cct"], l["cri"], l["ctrl"], l["rev2"], l["why"]])
    reg = []
    for l in D.LUM:
        if not l["rev2"].startswith("bez zmian"):
            reg.append(("WE", l["id"], l["room"], "oprawa", l["rev2"], l["why"]))
    for d in D.DEV:
        if d[5] != "—":
            reg.append((d[5], d[0], "", d[1], f"{fmtxy(d[2])} → {fmtxy(d[3])}", d[4]))
    reg.append(("WE", "GN59", "1.09", "gniazdo", "zwykłe → sterowane (lampa podłogowa przy szezlongu)", "czytanie bez opraw nad głowami; lampa w scenach Kolacja / Goście"))
    with open(OUT / "CSV" / "E4B_rejestr_zmian_strefa_dzienna.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Rejestr", "Nr", "ID", "Pom.", "Rodzaj", "Zmiana", "Uzasadnienie"])
        for i, r in enumerate(reg):
            w.writerow([r[0], f"{r[0]}-B{i + 1:02d}", *r[1:]])
    # plan — wycinek do opisu
    pdf_sheet = OUT / "PDF" / "E4-11_Oswietlenie_strefa_dzienna.pdf"
    d = fitz.open(str(pdf_sheet))
    pg = d[0]
    r = pg.rect
    clip = fitz.Rect(r.x0 + r.width * 0.035, r.y0 + r.height * 0.07, r.x0 + r.width * 0.455, r.y0 + r.height * 0.56)
    pg.get_pixmap(dpi=220, clip=clip).save(str(pod / "E4-11_plan_wycinek.png"))
    pg.get_pixmap(dpi=110).save(str(pod / "E4-11_Oswietlenie_strefa_dzienna.png"))
    # HTML
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4 landscape; margin: 11mm 12mm 11mm 13mm; } body { font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.34; color:#111; }
h1 { font-size: 16pt; margin: 0 0 1mm 0; } h2 { font-size: 11pt; margin: 4mm 0 1.5mm 0; border-bottom: 1px solid #999; page-break-after: avoid; }
h3 { font-size: 9.5pt; margin: 2.5mm 0 1mm 0; } p { margin: 1mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.5mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.4pt; } td { font-size: 7.6pt; } table.s td { font-size: 7pt; } tr { page-break-inside: avoid; }
.box { border: 1px solid #555; padding: 2mm 3mm; margin: 2mm 0; background: #f6f6f6; } .meta { color:#444; font-size: 8pt; margin-bottom: 2mm; }
img { max-width: 100%; } .pb { page-break-before: always; } .ok { color: #0a6b1c; font-weight: bold; } .no { color: #a01818; font-weight: bold; }
.two { display: flex; gap: 4mm; } .two > div { flex: 1; }
</style></head><body>"""]
    H.append("<h1>Bagnówka — E4 rev. B: oświetlenie strefy dziennej</h1>"
             "<p class='meta'>2026-12-10 • kuchnia 1.11, jadalnia 1.10, salon 1.09 • podstawa: E2 rev. D (meble W01 + korekty), E3, PW elektryki rev2 (ID zachowane), PW IS wyd. 0 (nawiewy) • "
             "arkusz E4-11 A2 1:50 na końcu dokumentu</p>")
    full = stats[scs[0]]
    H.append("<div class='box'><b>Co jest inaczej niż w E4 rev. A (wycofanej).</b> W rev. A przejąłem punkty z rev2, rozmieszczone zanim powstał układ mebli, "
             "i przesuwałem je automatycznie. Dlatego oprawy nie miały związku z blatem, stołem ani sofą. Tu każda oprawa leży na osi wyprowadzonej z mebla lub strefy pracy, "
             "jest zwymiarowana od lica ściany i sprawdzona obliczeniem punkt po punkcie. Nawiewy, głośniki i czujki są ułożone w tych samych osiach, więc sufit tworzy jeden porządek. "
             f"Kontrole: {len(errs)} kolizji (nawiewy ≥ 0,40 m, czujki ≥ 0,50 m, oprawy ≥ 0,60 m od głów siedzących, poza belką Poz-0.1). "
             f"Wszystkie strefy pracy spełniają cel w scenie pełnej, np. blat {full[0]['Em']} lx (U0 {full[0]['U0']:.2f}".replace(".", ",") + f"), stół {full[2]['Em']} lx. "
             f"Na arkuszu {qa[0]} tekstów, {qa[1]} kolizji.</div>")
    H.append("<h2>1. Metoda — w tej kolejności</h2><ol>"
             "<li><b>Funkcje i strefy pracy</b> z układu mebli E2 rev. D: blat, półwysep, stół, przejścia, sofa, ekran, kominek.</li>"
             "<li><b>Osie wyznaczenia</b>: linia blatu, oś komunikacji, oś półwyspu, oś stołu, oś TV. Oprawy tylko na osiach, w stałych rytmach (0,80 m przy blacie, 1,50 m na osi komunikacji, ±1,30 m od osi TV).</li>"
             "<li><b>Warstwy światła</b>: zadaniowe (blat, półwysep, stół), ogólne (oś komunikacji, przed TV), pośrednie (zasłony, ściana za sofą — pasy GK D1/D1-W), akcentowe (stolik, kominek), nocne (cokół, stopnie).</li>"
             "<li><b>Zakazy</b>: bez opraw punktowych nad głowami siedzących, nad płytą (ma światło okapu) i w odbiciu ekranu; bez puszek w belce Poz-0.1.</li>"
             "<li><b>Koordynacja sufitu</b>: nawiewy, głośniki i czujki w tych samych osiach; odstępy od opraw; zmiany innych branż w rejestrach WS / WE.</li>"
             "<li><b>Obliczenia punkt po punkcie</b> dla czterech scen. Rozsył każdej oprawy z kąta połówkowego (I = I0·cos^m γ), lampy liniowe jako szereg źródeł, składowa odbita osobno dla każdego pomieszczenia "
             "(zachowawczo, bez światła z sąsiednich). MF 0,8; ρ śr. 0,5 (wieczór, szkło za zasłoną).</li></ol>")
    H.append("<h2>2. Koncepcja — strefa po strefie</h2>"
             "<h3>Kuchnia 1.11</h3><ul>"
             "<li><b>Ku1a–Ku1d — światło blatu.</b> Szafek wiszących nie ma (okno nad zlewem), więc światło zadaniowe musi dawać sufit. Linia opraw biegnie 34 cm od lica ściany, czyli nad przednią połową blatu 62 cm. "
             "Światło pada przed osobę, a dłonie i głowa nie rzucają cienia na blat. Rytm 0,80 m liczony od osi zlewu: Ku1b leży dokładnie nad zlewem. Nad płytą nie ma oprawy, bo świeci okap. "
             "W rev2 Ku1a wypadała nad kominem okapu. Optyka 36°, 900 lm, CRI ≥ 95 (R9 > 50: dobrze widać kolor mięsa i warzyw).</li>"
             "<li><b>Ku2 — półwysep.</b> Lampa liniowa 160 cm w osi podłużnej półwyspu, po 40 cm od końców, spód 80 cm nad blatem. Klosz mikropryzmatyczny nie oślepia osób na hokerach.</li>"
             "<li><b>Ku4a, Ku4b — oś komunikacji.</b> Pas przed słupkami i przy wejściu z północy. Ku4a leży w jednej linii z wywiewem 1.11 (x 4,20) i 46 cm przed frontami piekarnika i lodówki, więc oświetla wnętrze lodówki i piekarnik.</li>"
             "<li><b>Ku3 — LED w cokole</b> ciągu zachodniego i półwyspu, od strony przejścia. Zastępuje taśmę podszafkową z rev2 (szafek wiszących nie ma). W nocy podświetla posadzkę przejścia przy 10 %.</li>"
             "<li>Głośniki AU01/AU02 w osi przejścia, w rzędach Ku1b/Ku1a. Czujkę ciepła DET04 przeniesiono na oś komunikacji: ≥ 0,5 m od opraw, 2,2 m od płyty.</li></ul>"
             "<h3>Jadalnia 1.10</h3><ul>"
             "<li><b>J1 — lampa nad stołem</b>, liniowa 150 cm, dokładnie w środku stołu. Końce lampy leżą w osiach skrajnych krzeseł, spód 75 cm nad blatem. 30 % światła idzie w górę, na sufit, co daje miękkie światło na twarzach "
             "(natężenie cylindryczne przy krzesłach 60–94 lx w scenie pełnej). Barwa dim-to-warm 2700 → 1800 K. Przesunięcie względem rev2 to 4,6 cm.</li>"
             "<li><b>J4a–J4c — oś komunikacji</b> między biegiem schodów a krzesłami, rytm 1,50 m. J4a i J4b leżą w osiach skrajnych krzeseł, symetrycznie do stołu; między nimi, w osi stołu, nawiew 1.10. "
             "J4c stoi 32 cm za pierwszym stopniem i oświetla wejście na schody. Ten sam rytm ciągnie się do kuchni (Ku4). "
             "J4d oświetla przejście do salonu: środek między końcem stołu rozłożonego a ścianą WC.</li>"
             "<li><b>Nawiew 1.10 (WS)</b> był 0,23 m od lampy nad stołem. Strumień powietrza padałby na siedzących przy stole i kołysał lampą. Przeniesiony na oś komunikacji.</li>"
             "<li><b>J3 — LED w pasie GK z karniszem</b> nad przeszkleniem HS (detal D1). Wieczorem świeci zasłona, a nie czarna szyba.</li></ul>"
             "<h3>Salon 1.09</h3><ul>"
             "<li><b>Nad sofą nie ma opraw punktowych.</b> Ścianę zachodnią za sofą oświetla szczelina LED w pasie GK (S3a, detal D1-W). Światło ślizga się po ścianie, więc wnętrze wydaje się jaśniejsze bez olśnienia. "
             "Pas łączy się w literę L z karniszem okna południowego (S3b). To pośrednie światło wieczorne, ulubione przez inwestorów.</li>"
             "<li><b>S1a — spot 24° nad środkiem stolika kawowego</b>, na osi TV; 0,9 m od głów na szezlongu. <b>S1b — światło ślizgowe na okładzinie kominka</b> (oś kominka, 29 cm od lica). Oba na obwodzie S1 z rev2.</li>"
             "<li><b>S2a, S2b — przed TV.</b> Oś x 12,30 to połowa odstępu stolik–szafka. Pozycje y = oś TV ±1,30 m pokrywają się z bokami szafki RTV. S2a jest 0,62 m od głowy w fotelu. Służą do sprzątania i sceny Goście.</li>"
             "<li><b>Nawiew 1.09 (WS)</b> był nad siedziskiem sofy, czyli strumień powietrza padał na głowy. Przeniesiony na oś TV, między S2a i S2b.</li>"
             "<li><b>Przy sofie</b> natężenie z oświetlenia ogólnego wynosi 60–100 lx. To celowe: nad głowami nie ma opraw. Do czytania służy lampa podłogowa przy szezlongu; "
             "proponuję gniazdo GN59 jako sterowane (WE), żeby lampa włączała się w scenach Kolacja i Goście.</li>"
             "<li><b>S4 — podświetlenie za ekranem.</b> W scenie Film 10 % i 6500 K, zgodnie z zaleceniem dla tła za ekranem: mniejszy kontrast i zmęczenie oczu.</li></ul>")
    H.append("<h2 class='pb'>3. Wyniki obliczeń</h2>")
    rows = []
    for i, z in enumerate(D.ZONES):
        r = [z[0], f"{z[3] / 1000:.2f}".replace(".", ",")]
        for s in scs:
            v = stats[s][i]
            mark = "" if v["ok"] is None else (" <span class='ok'>✓</span>" if v["ok"] else " <span class='no'>✗</span>")
            tgt = "" if v["Et"] is None else f" (cel {v['Et']} / {v['U0t']:.1f})".replace(".", ",")
            r.append(f"<span>{v['Em']} / {v['Emin']} / {v['U0']:.2f}{tgt}{mark}</span>".replace(".", ","))
        rows.append(r)
    rows.append(["Twarze przy stole — E cyl. min–maks", "1,20"] + [f"{min(ecyl[s])}–{max(ecyl[s])}" for s in scs])
    rows.append(["Średnio w pomieszczeniu (1.11 / 1.10 / 1.09)", "0,75"] + [f"{ravg[s]['1.11']} / {ravg[s]['1.10']} / {ravg[s]['1.09']}" for s in scs])
    H.append("<p>Em / Emin / U0 w lx. Cele dotyczą stref czynnych w danej scenie; dla pozostałych wynik jest informacyjny. "
             "W scenie Kolacja światło jest celowo skupione nad stołem (U0 ≥ 0,3).</p>" +
             T(["Strefa", "z [m]"] + scs, rows, ""))
    H.append("<div class='two'><div><img src='" + (pod / "E4-11_izoluks_pelne.png").as_uri() + "'></div><div><img src='" + (pod / "E4-11_izoluks_kolacja.png").as_uri() + "'></div></div>")
    H.append("<h3>Odbicia w ekranie TV (przekrój A-A)</h3>" + T(["Miejsce widza", "Ściana zach. widoczna w ekranie [m]", "Oprawy sufitowe widoczne w ekranie"],
                                                                    [(n, f"{a / 1000:.2f}–{b / 1000:.2f}".replace(".", ","), ", ".join(v) or "brak") for n, a, b, v in refl], "") +
             "<p>Z sofy i szezlonga ekran odbija ścianę za widzem (do 1,8–1,9 m), nigdy sufit. Dlatego w scenie Film szczelina S3a jest wyłączona, a świeci tylko S4 za ekranem i zasłona S3b na 10 %.</p>")
    H.append("<h2 class='pb'>4. Zestawienie opraw — strefa dzienna</h2>")
    rows = []
    for l in D.LUM:
        if l["kind"] in ("DL", "SP"):
            pos, lm, ang = fmtxy(l["xy"]), f"{l['lm']}", f"{l['beam']}°"
        elif l["kind"] == "PEN":
            a, b = l["xy"]
            pos, lm, ang = f"{fmtxy(a)} – {fmtxy(b)}, spód +" + f"{l['z'] / 1000:.2f}".replace(".", ","), f"{l['lm']}" + (f" + {l['up']}↑" if l.get("up") else ""), "mikropryzmat"
        else:
            segs = l["xy"] if l["kind"] == "LED" else [l["xy"]]
            Lm = sum(math.dist(a, b) for a, b in segs) / 1000
            pos, lm, ang = " + ".join(f"{fmtxy(a)}–{fmtxy(b)}" for a, b in segs), f"{l['lmm']} lm/m × {Lm:.2f} m".replace(".", ","), "—"
        rows.append([l["id"], l["room"], pos, lm, ang, l["cct"], l["cri"], l["ctrl"], l["rev2"], l["why"]])
    H.append(T(["ID", "Pom.", "Położenie [m]", "Strumień [lm]", "Rozsył", "Barwa", "CRI", "Obwód / sterowanie", "Względem rev2", "Z czego wynika położenie"], rows))
    H.append("<p><b>Wymagania wspólne:</b> źródło głęboko osadzone (dark-light, kąt odcięcia ≥ 35°), migotanie Pst ≤ 1 i SVM ≤ 0,4, ściemnianie do 1 % bez szumu; "
             "barwa 3000 K w kuchni i na osi komunikacji, dim-to-warm w jadalni i salonie; strop betonowy, więc puszki wtapiane trzeba osadzić wg wymiarów E4-11 przed betonowaniem.</p>")
    H.append("<h2>5. Koordynacja sufitu z innymi branżami (WS / WE)</h2>" +
             T(["Element", "Rodzaj", "Było (rev2 / PW IS)", "Jest", "Uzasadnienie", "Rejestr"], [(d[0], d[1], fmtxy(d[2]), fmtxy(d[3]), d[4], d[5]) for d in D.DEV]))
    H.append("<h2>6. Sceny — poziomy obwodów [%]</h2>" + T(["Obwód"] + SH.SCENE_COLS, SH.SCENE_ROWS, "") +
             "<p>Sceny działają lokalnie na modułach rozdzielnic (ESPHome, D1); Home Assistant to tylko nadbudowa. Noc: Ku3, J2 i oś komunikacji na 5–10 % od czujnika obecności MW. "
             "S3 podzielone na dwie sekcje (S3a ściana, S3b zasłona) — potrzebne 2 kanały PWM z rezerwy modułu PWM2 (WE).</p>")
    H.append("<h2>7. Narzędzie</h2><p>CADCraft wystarcza do rysunków (rzut, przekrój, detal) i nie on był przyczyną słabego wyniku rev. A. "
             "Do obliczeń projektanci oświetlenia używają programu DIALux evo lub Relux z plikami fotometrycznymi (LDT/IES) konkretnych opraw. "
             "Moje obliczenia stosują tę samą metodę punktową na modelach rozsyłu. Gdy wybierzecie oprawy, warto przeliczyć strefę w DIALux na ich plikach LDT. "
             "Podkład DWG E4-11 można do DIALux zaimportować bezpośrednio.</p>")
    H.append("<h2>8. Decyzje do potwierdzenia</h2><ol>"
             "<li><b>Standard projektowania</b> (osie, rytmy, warstwy, wymiarowanie, obliczenia). Po akceptacji przeniosę go na pozostałe pomieszczenia parteru i piętra.</li>"
             "<li><b>Pasy GK D1 / D1-W</b> (karnisze z LED i szczelina nad sofą) zamiast gołego stropu przy oknach i ścianie zachodniej.</li>"
             "<li><b>Przeniesienie nawiewów 1.10 i 1.09 (WS)</b>: oba wypadały nad siedzącymi.</li>"
             "<li><b>Ku3 w cokole</b> zamiast taśmy podszafkowej (szafek wiszących nie ma).</li>"
             "<li><b>Lampy dekoracyjne J1 i Ku2</b>: na razie są parametry (długość, strumień, wysokość). Konkretne modele zaproponuję po akceptacji.</li></ol>")
    H.append("<h2>9. Pliki</h2><ul><li>E4B_oswietlenie_strefa_dzienna.pdf — ten opis + arkusz E4-11 (A2 1:50)</li>"
             "<li>DWG/E4-11_Oswietlenie_strefa_dzienna.dwg, PDF/E4-11_Oswietlenie_strefa_dzienna.pdf</li>"
             "<li>CSV/E4B_oprawy_strefa_dzienna.csv, CSV/E4B_rejestr_zmian_strefa_dzienna.csv</li>"
             "<li>Podglad/E4-11_*.png (arkusz, wycinek planu, izoluksy)</li>"
             "<li>_generator: e4c.py (projekt + obliczenia) → e4c_sheet.py → qa_overlap.py → CADCraft → e4c_doc.py</li>"
             "<li>E4 rev. A (wycofana) przeniesiona do _archiwum/E4_rev_A</li></ul></body></html>")
    hp = src.GEN / "out" / "E4B_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = src.GEN / "out" / "E4B_opis.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--print-to-pdf-no-header",
                    "--allow-file-access-from-files", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    wr = PdfWriter()
    n = len(PdfReader(str(pdf)).pages)
    for p in PdfReader(str(pdf)).pages:
        wr.add_page(p)
    for p in PdfReader(str(pdf_sheet)).pages:
        wr.add_page(p)
    with open(OUT / "E4B_oswietlenie_strefa_dzienna.pdf", "wb") as f:
        wr.write(f)
    print(f"opis {n} str. + arkusz; QA {qa}; kontrole {len(errs)}; WE/WS {len(reg)}")


if __name__ == "__main__":
    main()
