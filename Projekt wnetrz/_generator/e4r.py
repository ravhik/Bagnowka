# -*- coding: utf-8 -*-
"""E4 rev. B — oświetlenie pozostałych pomieszczeń parteru i piętra, tą samą metodą co strefa dzienna (e4c, przyjęta 2026-12-10).
Każda oprawa na osi wyprowadzonej z mebla / drzwi / strefy pracy (`why`); urządzenia sufitowe innych branż w tych samych osiach.
Piętro: sufit GK +2,50 i skosy 30° (wysokość oprawy z modelu dachu e2.hceil) — oprawy na skosach z kompensacją kąta, bez opraw
w strefie głów (h < 2,0 m) tam, gdzie się chodzi. Obliczenia punkt po punkcie + składowa odbita (jak e4c)."""
import math

import numpy as np
from shapely.geometry import LineString, Point, box

import e2
import src

MF, RHO = 0.8, 0.5
H0 = 2800.0
BEAMS_DOWN = [b for b in src.BEAMS if b[5] == "dół"]
BEAMS_UP = [b for b in src.BEAMS if b[5] == "góra"]


def hc(floor, x, y):
    return H0 if floor == 0 else e2.hceil(x, y)


def L_(id, room, kind, xy, **k):
    d = dict(id=id, room=room, floor=1 if room.startswith("2.") else 0, kind=kind, xy=xy)
    d.update(k)
    return d


D3 = dict(cct="3000 K", cri="≥ 90")
# kind: DL downlight | LIN oprawa liniowa (xy = środek, dl = długość, ori = "x"/"y") | LED profil (xy = odcinki) | WALL kinkiet | NIGHT nocna dopuszkowa
LUM = [
    # ------------------------------------------------------------ 1.01 wiatrołap
    L_("K1a", "1.01", "DL", (10675, -5300), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO01 (K1)", rev2="K1 (10,35; −6,03) → linia 3 opraw w osi drzwi",
       why="Oś drzwi wejściowych x 10,68 (skrzydło 10,16–11,19); 0,64 m za progiem — twarz wchodzącego, zamek; początek rytmu 1,30 m do węzła z korytarzem (K4a)"),
    L_("K1b", "1.01", "DL", (10675, -6600), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO01 (K1)", rev2="nowa (linia K1)",
       why="Oś drzwi; y = środek konsoli podwieszanej (−6,20…−7,10) — blat konsoli, klucze; lustra z własnym LED (K2)"),
    L_("K1c", "1.01", "DL", (10675, -7900), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO01 (K1)", rev2="nowa (linia K1)",
       why="Oś drzwi, rytm 1,30 m; pufa (−7,21…−7,65) i przejście do holu; wywiew 1.01 (−7,40) w osi między K1b i K1c"),
    L_("K1d", "1.01", "DL", (8750, -5460), lm=700, beam=60, **D3, ip="IP20", ctrl="IO1.DO01 (K1)", rev2="nowa",
       why="Przedsionek do garażu: oś drzwi do garażu y −5,46 (skrzydło −5,06…−5,87), środek pasa 7,80–9,70"),
    L_("K2", "1.01", "MIR", [(11490, -5100), (11490, -5900)], z=(300, 2000), n=(-1, 0), face=(10920, -5500), lmm=550, **D3, ip="IP20", ctrl="PWM2.CH1-2 (A)",
       rev2="taśma w zabudowie → pionowe LED na krawędziach 2 luster (E02)",
       why="Dwa pionowe pasy LED na zewnętrznych krawędziach luster pełnej postaci (y −5,10 / −5,90, h 0,30–2,00): twarz i sylwetka oświetlone z boków, bez cieni pod oczami"),
    L_("KN-P1", "1.01", "NIGHT", (9700, -7300), lm=40, h=300, cct="2700 K", cri="—", ip="IP20", ctrl="IO1.DO03", rev2="przeniesiona na ścianę zach. (w rev2 w środku pomieszczenia)",
       why="Ściana zach., h 0,30 — światło nocne na drodze drzwi wejściowe → hol"),
    # ------------------------------------------------------------ 1.02 komunikacja (węzeł w 1.10 + korytarz)
    L_("K4a", "1.02", "DL", (10675, -9210), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO02 (K4)", rev2="przesunięta 0,15 m — na przecięcie osi",
       why="Węzeł: oś wejścia (x 10,68) × oś korytarza (y −9,21 = środek pasa −8,56…−9,86) — wejście, korytarz, schody, jadalnia"),
    L_("K4b", "1.02", "DL", (13000, -9210), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO02 (K4)", rev2="przesunięta 0,29 m — oś drzwi",
       why="Oś korytarza; x = środek między osiami drzwi WC (12,90) i pralni (13,08) — próg i klamka w świetle"),
    L_("K4c", "1.02", "DL", (14650, -9210), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO02 (K4)", rev2="bez zmian (Δ 0,07 m)",
       why="Oś korytarza; x = środek między drzwiami gabinetu (14,48) i sypialni (14,82); 0,9 m od drzwi łazienki 1.05"),
    # ------------------------------------------------------------ 1.03 pralnia
    L_("Pr1a", "1.03", "DL", (12600, -5220), lm=1600, beam=60, **D3, ip="IP44", ctrl="IO1.DO05 (Pr1)", rev2="przesunięta 0,46 m — przed fronty",
       why="x 12,60 = 0,30–0,34 m przed frontami (12,26–12,30): światło na front i wnętrze pralki; y = oś słupka pralka + suszarka (−5,22)"),
    L_("Pr1b", "1.03", "DL", (12600, -6840), lm=1600, beam=60, **D3, ip="IP44", ctrl="IO1.DO05 (Pr1)", rev2="przesunięta 0,57 m — przed fronty",
       why="Linia frontów jw.; y = oś pary szaf gospodarczych (−6,22…−7,45); kosz zrzutu (−5,89) między oprawami"),
    # ------------------------------------------------------------ 1.04 gabinet / pokój gościnny
    L_("G1a", "1.04", "DL", (14800, -5810), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO06 (G1)", rev2="G1 (15,40; −5,68) → para G1a/G1b",
       why="Strefa regału i wejścia: 0,58 m przed frontem regału (14,22; y −4,79…−5,84), w linii G1b; y −5,81 = środek pasa krzesło (−5,16) – sofa (−6,47)"),
    L_("G1b", "1.04", "DL", (16400, -5810), lm=800, beam=60, **D3, ip="IP20", ctrl="IO1.DO06 (G1)", rev2="nowa (para G1)",
       why="Oś zestawu biurko – krzesło – sofa (x 16,36…16,47); nawiew 1.04 w osi, w połowie między G1a i G1b"),
    L_("G4", "1.04", "LIN", (16362, -4245), dl=1200, ori="x", lm=3000, beam=90, **D3, ip="IP20", ugr="< 16", ctrl="IO1.DO06 → osobny klawisz (WE)", rev2="nowa", task=True,
       why="Nad środkiem biurka (−3,92…−4,57), równolegle do monitora, przed użytkownikiem — odbicie oprawy w ekranie poza kątem widzenia; mikropryzmat UGR < 16"),
    L_("G3a", "1.04", "LED", [((14540, -3850), (15780, -3850))], lmm=500, cct="2700 K", cri="≥ 90", ip="IP20", ctrl="PWM2.CH5 (A)", rev2="bez zmian — karnisz w maskownicy (D1)",
       why="LED w maskownicy karnisza nad oknem płn. (D1): zasłona zamiast czarnej szyby"),
    L_("G3b", "1.04", "LED", [((17550, -4700), (17550, -5740))], lmm=500, cct="2700 K", cri="≥ 90", ip="IP20", ctrl="PWM2.CH5 (A)", rev2="bez zmian — karnisz w maskownicy (D1)",
       why="LED w maskownicy karnisza nad oknem wsch. (D1)"),
    L_("LN01", "1.04", "NIGHT", (17620, -6900), lm=40, h=250, cct="2700 K", cri="—", ip="IP20", ctrl="IO1.DO07", rev2="przeniesiona na ścianę wsch. przy sofie",
       why="Ściana wsch. przy końcu sofy-łóżka, h 0,25 — nocna droga do drzwi i łazienki"),
    # ------------------------------------------------------------ 1.05 łazienka
    L_("Ł2", "1.05", "MIR", [(15720, -7630), (16620, -7630), (17520, -7630)], z=(1150, 1950), n=(0, -1), face=[(16170, -8500), (17070, -8500)], lmm=1000,
       **D3, ip="IP44", ctrl="IO2.DO02 (Ł2)", rev2="LED nad lustrem → 3 pionowe pasy w szafce lustrzanej (skraje i środek)",
       why="Szafka lustrzana 1,80 m nad dwiema umywalkami: pionowe pasy LED na obu skrajach i pośrodku (x 15,72 / 16,62 / 17,52) — każda osoba ma światło z obu stron twarzy"),
    L_("Ł1a", "1.05", "DL", (16170, -8100), lm=600, beam=36, **D3, ip="IP44", ctrl="IO2.DO01 (Ł1)", rev2="Ł1 (16,50; −9,17) → 3 oprawy w osiach",
       why="Oś umywalki zach. (16,17); nad przednią połową blatu (−7,66…−8,24) — umywalka i twarz z góry-przodu (z boków światło lustra Ł2)"),
    L_("Ł1b", "1.05", "DL", (17070, -8100), lm=600, beam=36, **D3, ip="IP44", ctrl="IO2.DO01 (Ł1)", rev2="nowa (Ł1)",
       why="Oś umywalki wsch. (17,07); w tej samej linii Ł6 nad kabiną"),
    L_("Ł1c", "1.05", "DL", (16170, -10110), lm=800, beam=60, **D3, ip="IP44", ctrl="IO2.DO01 (Ł1)", rev2="nowa (Ł1)",
       why="Oś umywalki zach. (16,17) — środek wolnej posadzki przy kabinie (15,64–16,62 × −9,24…−10,98); zabudowa z LED Ł3"),
    L_("Ł6", "1.05", "DL", (17070, -10480), lm=800, beam=60, **D3, ip="IP65", ctrl="IO2.DO01 (Ł1)", rev2="nowa",
       why="Kabina 100 × 100: y = środek kabiny (−10,48), x = oś umywalki wsch. (17,07; środek kabiny 17,12 — odchyłka 5 cm dla jednej linii)"),
    # ------------------------------------------------------------ 1.06 garderoba
    L_("Ga3a", "1.06", "DL", (16140, -12230), lm=800, beam=60, **D3, ip="IP20", ctrl="IO2.DO03 (Ga3)", rev2="Ga3 (16,64; −12,33) była 0,04 m od wywiewu → para",
       why="Oś przejścia garderoby (fronty −11,80 / −12,68) = oś drzwi z sypialni; 0,44 m od frontów — światło na fronty i półki; wywiew między oprawami"),
    L_("Ga3b", "1.06", "DL", (17120, -12230), lm=800, beam=60, **D3, ip="IP20", ctrl="IO2.DO03 (Ga3)", rev2="nowa (para Ga3)",
       why="Oś przejścia, symetrycznie do wywiewu (0,52 m); przy oknie wsch."),
    # ------------------------------------------------------------ 1.07 sypialnia
    L_("SM1a", "1.07", "DL", (14860, -10850), lm=700, beam=60, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ip="IP20", ctrl="DIM1.O1 (SM1)", rev2="SM1 (15,16; −14,78) → linia 4 opraw",
       why="Wspólna oś przejścia i pasa przed łóżkiem x 14,86: środek przejścia front szafy (14,37) – ściana (15,46) = 14,92, środek pasa komoda (14,14) – łóżko (15,46) = 14,80; 0,85 m za drzwiami"),
    L_("SM1b", "1.07", "DL", (14860, -12240), lm=700, beam=60, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ip="IP20", ctrl="DIM1.O1 (SM1)", rev2="nowa (SM1)",
       why="Oś przejścia; y = oś drzwi do garderoby (−11,83…−12,64)"),
    L_("SM1c", "1.07", "DL", (14860, -14275), lm=700, beam=60, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ip="IP20", ctrl="DIM1.O1 (SM1)", rev2="nowa (SM1)",
       why="Pas między komodą TV (14,14) a nogami łóżka (15,46); y = oś łóżka + 1,00 — poza polem widzenia leżącego"),
    L_("SM1d", "1.07", "DL", (14860, -16275), lm=700, beam=60, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ip="IP20", ctrl="DIM1.O1 (SM1)", rev2="nowa (SM1)",
       why="y = oś łóżka − 1,00; para symetryczna względem osi łóżka i TV; nawiew między SM1c i SM1d"),
    L_("SM4", "1.07", "LED", [((13660, -17150), (17620, -17150))], lmm=500, cct="1800–3000 K (CCT)", cri="≥ 90", ip="IP20", ctrl="PWM2.CH3-4 (A)", rev2="wnęka sufitu → karnisz w maskownicy (D1)",
       why="LED w maskownicy karnisza nad przeszkleniem płd. (D1), od ściany do ściany — świecąca zasłona"),
    L_("SM7", "1.07", "LED", [((13740, -16085), (13740, -14385))], lmm=600, cct="2700–6500 K", cri="≥ 90", ip="IP20", ctrl="PWM2 (RPral) — kanał z rezerwy (WE)", rev2="nowa",
       why="Zabudowa TV Ś8 jak w salonie (D2): LED góra + dół, tło do oglądania TV z łóżka"),
    L_("LN02", "1.07", "NIGHT", (16450, -13480), lm=40, h=250, cct="2700 K", cri="—", ip="IP20", ctrl="IO2.DO07", rev2="przeniesiona na ścianę płn. (droga łóżko → garderoba)",
       why="Ściana płn. strefy łóżka, h 0,25 — nocna droga do garderoby i łazienki"),
    # ------------------------------------------------------------ 1.08 WC
    L_("WC3", "1.08", "MIR", [(12708, -11610), (13308, -11610)], z=(1150, 1850), n=(0, 1), face=(13008, -10900), lmm=1000, **D3, ip="IP44",
       ctrl="z WC1 (IO2.DO08) — zasilacz w szafce", rev2="nowa",
       why="Lustro 0,60 m w osi umywalki (13,01): pionowe pasy LED po bokach (h 1,15–1,85) — światło twarzy z obu stron"),
    L_("WC1", "1.08", "DL", (13008, -11050), lm=800, beam=36, **D3, ip="IP44", ctrl="IO2.DO08 (WC1)", rev2="przesunięta 0,58 m — nad umywalkę",
       why="Oś umywalki (12,58…13,44); 0,13 m przed krawędzią blatu — umywalka i twarz przy lustrze; nie nad głową na WC"),
    # ------------------------------------------------------------ 1.12 śluza / garderoba garażowa
    L_("Śl1", "1.12", "DL", (8125, -6900), lm=1800, beam=60, **D3, ip="IP20", ctrl="IO1.DO03 (Śl1)", rev2="przesunięta 0,18 m",
       why="Oś wolnego pola między szafami (fronty 7,34 / 8,88, środek 8,11); 0,42 m od wywiewu — bez przenoszenia wywiewu"),
    # ------------------------------------------------------------ 1.13 spiżarnia
    L_("Sp1", "1.13", "LIN", (5000, -7880), dl=560, ori="y", lm=1600, beam=120, **D3, ip="IP20", ctrl="IO1.DO04 (Sp1)", rev2="punktowa → liniowa w tej samej osi",
       why="Oś przejścia spiżarni E5 (regał 4,16 / chłodziarka 4,41 – blat wsch. 5,72); od blatu płn. (−7,52) do podciągu Poz-0.5; oprawa wzdłuż przejścia oświetla obie ściany półek od góry do dołu; kończy się przed podciągiem Poz-0.5 (−8,32)"),
    # ------------------------------------------------------------ 1.14 pom. techniczne
    L_("PG1", "1.14", "LIN", (2230, -7850), dl=1200, ori="y", lm=2500, beam=120, cct="4000 K", cri="≥ 80", ip="IP65", ctrl="IO1.DO05 (PG1)", rev2="przesunięta 0,70 m — przed urządzenia",
       why="0,61–0,69 m przed frontami pompy ciepła i zasobnika (2,84–2,92): światło na urządzenia i rozdzielacz CO01; obok belki Poz-0.3 (2,38…2,62) — puszka poza belką"),
    # ------------------------------------------------------------ 1.15 garaż
    L_("Gr1a", "1.15", "LIN", (1819, -3200), dl=1500, ori="x", lm=4000, beam=120, cct="4000 K", cri="≥ 80", ip="IP65", ctrl="IO1.DO01 (Gr1)", rev2="przesunięta 1,14 m — w rev2 nad otwartą bramą",
       why="Rząd płn.: między końcem otwartej bramy segmentowej (≈ −2,90) a podciągiem Poz-0.4 (−3,53); oś stanowiska A; w poprzek auta — światło na oba boki"),
    L_("Gr1b", "1.15", "LIN", (5126, -3200), dl=1500, ori="x", lm=4000, beam=120, cct="4000 K", cri="≥ 80", ip="IP65", ctrl="IO1.DO01 (Gr1)", rev2="przesunięta 1,14 m — jw.",
       why="Rząd płn.; oś stanowiska B"),
    L_("Gr2a", "1.15", "LIN", (1819, -4935), dl=1500, ori="x", lm=4000, beam=120, cct="4000 K", cri="≥ 80", ip="IP65", ctrl="IO1.DO02 (Gr2)", rev2="bez zmian osi (y −4,86 → −4,94)",
       why="Rząd płd.: środek pasa podciąg (−3,77) – fronty szaf (−6,10); oś stanowiska A"),
    L_("Gr2b", "1.15", "LIN", (5126, -4935), dl=1500, ori="x", lm=4000, beam=120, cct="4000 K", cri="≥ 80", ip="IP65", ctrl="IO1.DO02 (Gr2)", rev2="przesunięta 0,23 m — oś stanowiska B",
       why="Rząd płd.; oś stanowiska B"),
    L_("Gr3", "1.15", "DL", (6975, -5460), lm=800, beam=60, cct="4000 K", cri="≥ 80", ip="IP65", ctrl="IO1.DO01 (Gr1)", rev2="nowa",
       why="Pas komunikacji wsch. (6,35…7,60) w osi drzwi do domu (−5,46) — próg i stopień"),
    # ------------------------------------------------------------ 2.01 hol piętra
    *[L_(f"K6{c}", "2.01", "DL", (x, -9900), lm=1100, beam=60, **D3, ip="IP20", ctrl="IO1.DO01 (K6)", rev2=r, why=w) for c, x, r, w in (
        ("a", 3800, "przesunięta — linia holu", "Oś holu y −9,90 — pas wspólny całego holu (krawędź otworu schodów −9,58 / front szafy na pościel −10,25), sufit płaski +2,50; x 3,80 = kącik z fotelem (0,74 m od środka fotela)"),
        ("b", 5650, "przesunięta — linia holu", "Oś holu; rytm 1,85 m; nad wyjściem ze schodów (ostatni stopień ≈ 5,72)"),
        ("c", 7500, "nowa (linia K6)", "Oś holu; rytm 1,85 m — przejście wzdłuż otworu schodów"),
        ("d", 9350, "nowa (linia K6)", "Oś holu; rytm 1,85 m; AP03 obok (0,41 m)"),
        ("e", 11200, "przesunięta — linia holu", "Oś holu; rytm 1,85 m; przed szafą na pościel (10,15…11,85) i drzwiami łazienki 2.03"),
        ("f", 13050, "przesunięta — linia holu", "Oś holu; rytm 1,85 m; przed drzwiami 2.04, 2.05, 2.06 — 0,53 m od końca holu"))],
    L_("K7", "2.01", "WALL", (2600, -9300), lm=450, h=1500, cct="2700 K", cri="≥ 90", ip="IP20", ctrl="IO1 — wyjście z rezerwy (WE)", rev2="nowa",
       why="Kinkiet do czytania nad fotelem (ściana zach., h 1,50) — światło z boku-z tyłu na książkę"),
    # ------------------------------------------------------------ 2.02 pokój córki
    L_("P02.1a", "2.02", "DL", (4985, -6900), lm=1300, beam=60, **D3, ip="IP20", ctrl="IO1.DO04 (P02.1)", rev2="P02.1 (4,98; −7,19) → para P02.1a/b",
       why="Para w ćwiartkach wolnej podłogi (krzesło 4,10 – ściana 7,64) na linii y −6,90 = granica płaskiego sufitu +2,50, między łóżkiem (−6,06) a szafą (−7,69); nawiew 2.02 0,70 m"),
    L_("P02.1b", "2.02", "DL", (6755, -6900), lm=1300, beam=60, **D3, ip="IP20", ctrl="IO1.DO04 (P02.1)", rev2="nowa (para P02.1)",
       why="Druga z pary, rozstaw 1,77 m; nad bokiem łóżka i frontem szafy"),
    *[L_(f"P02.3{c}", "2.02", "DL", (3300, y), lm=600, beam=50, **D3, ip="IP20", ctrl="IO1.DO04 → osobny klawisz (WE)", rev2="nowa", tilt=True, task=True,
         why=f"Biurko (głęb. 0,80, dł. 1,60): nad środkiem głębokości blatu (x 3,30), w ćwiartce długości (y {y / 1000:.2f}); skos — oprawa z kompensacją kąta 30°; przed uczniem, nie nad głową".replace(".", ","))
      for c, y in (("a", -5705), ("b", -6505))],
    # ------------------------------------------------------------ 2.03 łazienka / sauna
    L_("ŁP2.03.03", "2.03", "DL", (8950, -6550), lm=1200, beam=60, **D3, ip="IP44", ctrl="IO1.DO06 (ŁP)", rev2="przesunięta 0,60 m",
       why="Strefa umywalki i drzwi sauny: 0,7 m od osoby przy umywalce — światło z boku, nie zza głowy; twarz oświetla lustro (ŁP2.03.04); skos +2,34", tilt=True),
    L_("ŁP2.03.02", "2.03", "DL", (10560, -6550), lm=1200, beam=60, **D3, ip="IP44", ctrl="IO1.DO06 (ŁP)", rev2="przesunięta 0,60 m",
       why="Oś drzwi (10,56) — środek łazienki przed wanną i kabiną; skos +2,34", tilt=True),
    L_("ŁP2.03.01", "2.03", "DL", (10560, -7700), lm=1200, beam=60, **D3, ip="IP44", ctrl="IO1.DO06 (ŁP)", rev2="bez zmian (Δ 0,41 m — oś drzwi)",
       why="Oś drzwi, za progiem; sufit płaski +2,50; wywiew między ŁP2.03.02 i ŁP2.03.01"),
    L_("ŁP2.03.08", "2.03", "DL", (11640, -7680), lm=800, beam=60, **D3, ip="IP65", ctrl="IO1.DO06 (ŁP)", rev2="nowa",
       why="Środek kabiny 100 × 100 (Z16)"),
    L_("ŁP2.03.04", "2.03", "MIR", [(7830, -5645), (7830, -6245)], z=(1150, 1750), n=(1, 0), face=(8650, -5945), lmm=1100, **D3, ip="IP44", ctrl="IO1.DO07",
       rev2="przeniesiona — lustro nad umywalką (ściana zach.), LED pionowe po bokach",
       why="Lustro 60 × 60 w osi umywalki (−5,95), do +1,75 — pod skosem (sufit +1,82 przy krawędzi lustra): pionowe pasy LED po bokach"),
    L_("ŁP2.03.07", "2.03", "LED", [((10014, -5420), (11814, -5420))], lmm=300, cct="2700 K", cri="≥ 90", ip="IP65", ctrl="PWM1 (RP1) — kanał z rezerwy (WE)", rev2="nowa (E2 Z17)",
       why="LED półki pod skosem przy wannie — światło przy kąpieli bez oprawy nad twarzą leżącego"),
    # ------------------------------------------------------------ 2.04 pokój starszego syna
    L_("P3a", "2.04", "DL", (13320, -7000), lm=1450, beam=60, **D3, ip="IP20", ctrl="IO2.DO01 (P3)", rev2="P3 (14,56; −7,30) → para P3a/P3b",
       why="Oś strefy łóżka (12,32–14,32) na płaskim suficie +2,50, między nogami łóżka (−6,07) a wejściem (drzwi 12,48–13,29)"),
    L_("P3b", "2.04", "DL", (15255, -7000), lm=1450, beam=60, **D3, ip="IP20", ctrl="IO2.DO01 (P3)", rev2="nowa (para P3)",
       why="Środek wolnej podłogi łóżko (14,32) – krzesło (16,19), łóżko (−6,07) – szafa (−8,06); rozstaw pary 1,94 m; nawiew 2.04 0,75 m"),
    *[L_(f"P2.04.3{c}", "2.04", "DL", (16990, y), lm=600, beam=50, **D3, ip="IP20", ctrl="IO2.DO01 → osobny klawisz (WE)", rev2="nowa", tilt=True, task=True,
         why=f"Biurko przy ścianie wsch. (front 16,76): nad środkiem głębokości blatu (x 16,99), w ćwiartce długości (y {y / 1000:.2f}); skos — kompensacja kąta".replace(".", ","))
      for c, y in (("a", -5780), ("b", -6555))],
    # ------------------------------------------------------------ 2.05 pokój młodszego syna
    L_("P5a", "2.05", "DL", (14450, -9700), lm=1300, beam=60, **D3, ip="IP20", ctrl="IO2.DO03 (P5)", rev2="P5 (15,70; −9,57) → para P5a/P5b",
       why="Linia y −9,70 w środku pasa front szafy (−8,91) – łóżko (−11,26), sufit +2,50 (część płaska dachu głównego); x w ćwiartce od drzwi (13,58)"),
    L_("P5b", "2.05", "DL", (16050, -9700), lm=1300, beam=60, **D3, ip="IP20", ctrl="IO2.DO03 (P5)", rev2="nowa (para P5)",
       why="Druga z pary, rozstaw 1,60 m; przed biurkiem i komodą; nawiew 2.05 0,74 m"),
    *[L_(f"P2.05.3{c}", "2.05", "DL", (17030, y), lm=600, beam=50, **D3, ip="IP20", ctrl="IO2.DO03 → osobny klawisz (WE)", rev2="nowa", tilt=True, task=True,
         why=f"Biurko przy ścianie wsch. (front 16,80): nad środkiem głębokości blatu (x 17,03), w ćwiartce długości (y {y / 1000:.2f}); skos — kompensacja kąta".replace(".", ","))
      for c, y in (("a", -10470), ("b", -11245))],
    # ------------------------------------------------------------ 2.06 siłownia
    L_("Si1a", "2.06", "DL", (12360, -11650), lm=900, beam=60, cct="4000 K", cri="≥ 90", ip="IP20", ctrl="IO2.DO05 (Si1)", rev2="przesunięta 2,9 m — wejście",
       why="Oś drzwi (12,36), 0,75 m za progiem; skos +2,44"),
    L_("Si1b", "2.06", "LIN", (13966, -15000), dl=1500, ori="y", lm=4500, beam=90, cct="4000 K", cri="≥ 90", ip="IP20", ugr="< 16", ctrl="IO2.DO05 (Si1)",
       rev2="przesunięta — w rev2 na skosie +1,87 (wysokość głowy)", why="Pas płaski pod kalenicą (+2,50); w szczelinie między bieżnią (≤ 13,53) a rowerem (≥ 14,26) — nad przejściem, nie nad ćwiczącym"),
    L_("Si1c", "2.06", "LIN", (12950, -13650), dl=1500, ori="y", lm=4500, beam=90, cct="4000 K", cri="≥ 90", ip="IP20", ugr="< 16", ctrl="IO2.DO05 (Si1)", rev2="nowa",
       why="Pas płaski pod kalenicą; wolna podłoga na zach. od stacji siłowej, przed bieżnią (−14,84) — mata / ćwiczenia w staniu"),
    # ------------------------------------------------------------ 2.07 magazynek
    *[L_(i, "2.07", "DL", xy, lm=600, beam=90, cct="4000 K", cri="≥ 80", ip="IP20", ctrl="IO2.DO06 (PG2)", rev2="bez zmian", why=w) for i, xy, w in (
        ("PG2a", (4171, -11807), "0,36 m przed frontem serwisowym centrali AHU (3,81), przy stacji odkurzacza; nad strefą składowania pod skosem (+1,49) — poza przejściem przy ścianie płn."),
        ("PG2b", (6179, -11807), "Nad strefą składowania pod skosem (+1,49), rytm 2,0 m"),
        ("PG2c", (8034, -11832), "Nad strefą składowania pod skosem (+1,47), rytm 1,85 m"))],
]
REMOVED = [("K3", "1.01", "LED szafy wnękowej — w E2 rev. D brak szafy w 1.01 (szafa w śluzie 1.12, LED Śl2)")]
UNCHANGED = ["G2", "Ł3", "Ga1", "Ga2", "SM2", "SM3", "SM5", "WC2", "Śl2", "Sp2a", "Sp2b", "KN-P2", "KN1a", "KN1b", "KN2a", "KN2b", "P2", "P2.02.2", "LN03",
             "ŁP2.03.05", "ŁP2.03.06", "Sa1", "P4", "P2.04.2", "LN04", "P6", "LN05", "Si2a", "Si2b", "Si2c"]
# urządzenia sufitowe innych branż przenoszone (pozostałe — bez zmian, sprawdzane automatycznie)
MOVES = {  # id: (nowe xy, uzasadnienie, rejestr)
    "N-1.04": ((15600, -5810), "nawiew w osi G1a–G1b, w połowie (0,80 m od każdej)", "WS"),
    "N-1.07": ((14860, -15275), "nawiew był nad łóżkiem (strefa stóp) → oś łóżka w pasie przed łóżkiem, między SM1c i SM1d", "WS"),
    "W-2.03": ((10560, -7120), "wywiew był 0,28 m od oprawy → oś drzwi między ŁP2.03.02 i ŁP2.03.01, bliżej kabiny i wanny", "WS"),
    "DET07": ((11825, -9210), "czujka dymu 0,31 m od K4b → oś korytarza w połowie K4a–K4b", "WE"),
    "DET01": ((3472, -4935), "czujka ciepła na spodzie podciągu Poz-0.4 → strop, oś między stanowiskami, rząd Gr2", "WE"),
    "DET03": ((4400, -7800), "czujka ciepła 0,13 m od oprawy Sp1 → nad regałem zach.: ≥ 0,5 m od ścian, podciągu, oprawy i wywiewu", "WE"),
    "CZ4": ((5000, -8440), "czujnik obecności → spód podciągu Poz-0.5 w osi przejścia: widzi drzwi, 0,29 m za oprawą Sp1", "WE"),
    "CZ5": ((1250, -7550), "czujnik obecności w osi drzwi (wykrywa wejście); zwalnia miejsce dla oprawy PG1 przed urządzeniami", "WE"),
    "W-1.13": ((4400, -7250), "wywiew przesunięty 0,22 m nad regał zach. — miejsce na czujkę ciepła ≥ 0,5 m od wywiewu", "WS"),
}
NEW_POINTS = [  # punkty instalacji (gniazda / sterowanie) wynikające z oświetlenia
    ("GN85", "1.09", "gniazdo świąteczne w maskownicy karnisza S3 (h 2,70)", "WE"),
    ("GN84", "1.10", "gniazdo świąteczne w maskownicy karnisza J3 (h 2,70)", "WE"),
    ("GN86", "1.01", "zasilanie luster LED (puszka za lustrem, h 2,00)", "WE"),
    ("GN59", "1.09", "gniazdo zwykłe → sterowane (lampa podłogowa do czytania przy szezlongu)", "WE"),
]


# ---------------------------------------------------------------- urządzenia sufitowe (rev2 + PW IS) z przesunięciami
def ceiling_devices():
    out = []
    for v in src.INST["vent"]:
        vid = ("N-" if v["rodzaj"] == "nawiew" else "W-") + v["pom"]
        fl = 1 if v["pom"].startswith("2.") else 0
        new = MOVES.get(vid, (tuple(v["xy"]),))[0]
        out.append(dict(id=vid, kind=v["rodzaj"], floor=fl, room=v["pom"], old=tuple(v["xy"]), xy=tuple(new)))
    for p in src.SPEC["points"]:
        if p["layer"] == "E-OSW-PUNKTY" or not p.get("xy"):
            continue
        if not (str(p["h"]).startswith("sufit")):
            continue
        if p["room"] in ("1.09", "1.10", "1.11"):
            continue
        fl = 1 if p["room"].startswith("2.") else 0
        k = ("czujka" if p["id"].startswith(("DET",)) else "głośnik" if p["id"].startswith("AU") else
             "czujnik" if p["id"].startswith(("MW", "CZ", "PIR")) else "napęd" if p["id"].startswith("W1") else "inne")
        new = MOVES.get(p["id"], (tuple(p["xy"]),))[0]
        out.append(dict(id=p["id"], kind=k, floor=fl, room=p["room"], old=tuple(p["xy"]), xy=tuple(new)))
    return out


# ---------------------------------------------------------------- fotometria
def _m(beam):
    return math.log(0.5) / math.log(math.cos(math.radians(beam / 2)))


def zc(l):
    x, y = l["xy"] if l["kind"] not in ("LED", "MIR") else (l["xy"][0][0] if l["kind"] == "LED" else l["xy"][0])
    return hc(l["floor"], x, y)


def sources(l, dim=1.0):
    k = l["kind"]
    if k == "DL":
        m = _m(l["beam"])
        return [(l["xy"][0], l["xy"][1], zc(l), dim * l["lm"] * (m + 1) / (2 * math.pi), m)]
    if k == "LIN":
        m = _m(l["beam"]) if l["beam"] < 120 else 1.0
        n = 8
        x, y = l["xy"]
        dx, dy = (l["dl"], 0) if l["ori"] == "x" else (0, l["dl"])
        pts = [(x - dx / 2 + dx * (i + .5) / n, y - dy / 2 + dy * (i + .5) / n) for i in range(n)]
        return [(px, py, hc(l["floor"], px, py), dim * l["lm"] * (m + 1) / (2 * math.pi) / n, m) for px, py in pts]
    return []


def flux(l):
    if l["kind"] == "STEP":
        return math.dist(*l["xy"]) / 1000 * l["lmm"]
    if l["kind"] == "MIR":
        return len(l["xy"]) * (l["z"][1] - l["z"][0]) / 1000 * l["lmm"]
    if l["kind"] == "LED":
        return sum(math.dist(a, b) for a, b in l["xy"]) / 1000 * l["lmm"]
    if l["kind"] in ("NIGHT",):
        return 0
    return l["lm"]


def room_of_point(floor, x, y):
    for r, p in src.room_polys(floor).items():
        if p.buffer(30).contains(Point(x, y)):
            return r
    return None


def mean_h(floor, poly):
    if floor == 0:
        return H0
    b = poly.bounds
    hs = [e2.hceil(x, y) for x in np.arange(b[0], b[2], 200) for y in np.arange(b[1], b[3], 200) if poly.contains(Point(x, y))]
    return float(np.mean(hs)) if hs else 2500.0


def indirect(room):
    fl = 1 if room.startswith("2.") else 0
    p = src.room_polys(fl)[room]
    A = p.area / 1e6
    As = 2 * A + p.length / 1000 * mean_h(fl, p) / 1000
    phi = 0.0
    for l in LUM:
        c = l["xy"] if l["kind"] not in ("LED", "MIR") else (l["xy"][0][0] if l["kind"] == "LED" else l["xy"][0])
        if l["floor"] == fl and room_of_point(fl, *c) == room:
            phi += flux(l) * (0.7 if l["kind"] == "LED" else 1.0)
    return MF * RHO * phi / (As * (1 - RHO))


def e_h(fl, X, Y, z):
    E = np.zeros_like(X, dtype=float)
    for l in LUM:
        if l["floor"] != fl:
            continue
        for x, y, zs, I0, m in sources(l):
            h = (zs - z) / 1000.0
            if h <= 0:
                continue
            dx, dy = (X - x) / 1000.0, (Y - y) / 1000.0
            d2 = dx * dx + dy * dy + h * h
            cos = h / np.sqrt(d2)
            E += MF * I0 * cos ** m * cos / d2
    return E


ZONES = [  # nazwa, pom., prostokąt, z [mm], Em cel, U0 cel
    ("Wiatrołap — posadzka (oś wejścia)", "1.01", (9700, -8560, 11240, -4660), 0, 100, 0.4),
    ("Konsola — blat", "1.01", (11240, -7100, 11540, -6200), 850, 150, 0.4),
    ("Korytarz — posadzka", "1.02", (11540, -9860, 15460, -8560), 0, 100, 0.4),
    ("Pralnia — przed frontami", "1.03", (12300, -7450, 13300, -4920), 900, 200, 0.4),
    ("Gabinet — biurko (500 z lampą biurkową)", "1.04", (15612, -4570, 17112, -3920), 750, 300, 0.6),
    ("Gabinet — posadzka", "1.04", (14470, -7286, 17620, -4570), 0, 100, 0.4),
    ("Łazienka 1.05 — blat umywalek", "1.05", (15720, -8240, 17520, -7660), 850, 300, 0.5),
    ("Łazienka 1.05 — posadzka", "1.05", (15640, -10980, 17620, -8240), 0, 150, 0.4),
    ("Garderoba — przejście", "1.06", (15640, -12700, 17620, -11760), 0, 150, 0.4),
    ("Sypialnia — przejście przy szafie", "1.07", (14400, -13480, 15460, -10020), 0, 100, 0.4),
    ("Sypialnia — pas przed łóżkiem", "1.07", (14141, -16175, 15456, -14375), 0, 100, 0.4),
    ("WC — blat umywalki", "1.08", (12578, -11620, 13438, -11182), 850, 200, 0.5),
    ("Śluza — przed szafami", "1.12", (7350, -7650, 8900, -6520), 0, 100, 0.4),
    ("Spiżarnia — przejście, h 1,0", "1.13", (4410, -8820, 5720, -7520), 1000, 150, 0.4),
    ("Techniczne — przed urządzeniami, h 1,0", "1.14", (2300, -8820, 2875, -7020), 1000, 200, 0.4),
    ("Garaż — stanowiska", "1.15", (594, -5823, 6351, -973), 0, 100, 0.4),
    ("Hol piętra — pas przejścia", "2.01", (3140, -10250, 13440, -9600), 0, 100, 0.4),
    ("Pokój 2.02 — biurko (+ lampa biurkowa)", "2.02", (2787, -6905, 3590, -5305), 750, 300, 0.4),
    ("Pokój 2.02 — wolna podłoga", "2.02", (4100, -7700, 7640, -6060), 0, 100, 0.4),
    ("Łazienka 2.03 — środek", "2.03", (9920, -8180, 11140, -5328), 0, 150, 0.4),
    ("Pokój 2.04 — biurko (+ lampa biurkowa)", "2.04", (16757, -6943, 17377, -5393), 750, 300, 0.4),
    ("Pokój 2.04 — wolna podłoga", "2.04", (14324, -8080, 16187, -6070), 0, 100, 0.4),
    ("Pokój 2.05 — biurko (+ lampa biurkowa)", "2.05", (16799, -11633, 17419, -10083), 750, 300, 0.4),
    ("Pokój 2.05 — wolna podłoga", "2.05", (13620, -11261, 16232, -8900), 0, 100, 0.4),
    ("Siłownia — pas pod kalenicą", "2.06", (12500, -16500, 14400, -12900), 0, 200, 0.4),
]


def zone_stats():
    out = []
    for name, room, rc, z, Et, U0t in ZONES:
        fl = 1 if room.startswith("2.") else 0
        poly = src.room_polys(fl)[room]
        xs, ys = np.arange(rc[0] + 50, rc[2], 100.0), np.arange(rc[1] + 50, rc[3], 100.0)
        X, Y = np.meshgrid(xs, ys)
        inside = np.vectorize(lambda x, y: poly.contains(Point(x, y)))(X, Y)
        E = e_h(fl, X, Y, z) + indirect(room)
        E = E[inside]
        Em, Emin = float(E.mean()), float(E.min())
        out.append(dict(name=name, room=room, z=z, Em=round(Em), Emin=round(Emin), U0=round(Emin / Em, 2), Et=Et, U0t=U0t,
                        ok=Em >= Et * 0.97 and Emin / Em >= U0t - 0.005))
    return out


def room_avg():
    out = {}
    for fl in (0, 1):
        for r, p in src.room_polys(fl).items():
            if r in ("1.09", "1.10", "1.11"):
                continue
            b = p.bounds
            xs, ys = np.arange(b[0] + 50, b[2], 150.0), np.arange(b[1] + 50, b[3], 150.0)
            X, Y = np.meshgrid(xs, ys)
            inside = np.vectorize(lambda x, y: p.contains(Point(x, y)))(X, Y)
            E = (e_h(fl, X, Y, 750) + indirect(r))[inside]
            out[r] = (round(float(E.mean())), round(indirect(r)))
    return out


# ---------------------------------------------------------------- lustra: natężenie pionowe na twarzy (cel 300–500 lx)
def mirror_check():
    out = []
    for m in [l for l in LUM if l["kind"] == "MIR"]:
        faces = m["face"] if isinstance(m["face"], list) else [m["face"]]
        nx, ny = m["n"]
        room = m["room"]
        for fx, fy in faces:
            fz = 1600.0
            Ev_m = 0.0
            z0, z1 = m["z"]
            nseg = 16
            for sx, sy in m["xy"]:
                for i in range(nseg):
                    sz = z0 + (z1 - z0) * (i + .5) / nseg
                    I0 = m["lmm"] * (z1 - z0) / 1000 / nseg / math.pi
                    dx, dy, dz = (fx - sx) / 1000, (fy - sy) / 1000, (fz - sz) / 1000
                    d = math.sqrt(dx * dx + dy * dy + dz * dz)
                    c = (dx * nx + dy * ny) / d
                    if c > 0:
                        Ev_m += MF * I0 * c * c / (d * d)
            Ev_c = 0.0
            for l in LUM:
                if l["floor"] != m["floor"]:
                    continue
                for x, y, zs, I0, mm in sources(l):
                    dx, dy, dz = (fx - x) / 1000, (fy - y) / 1000, (fz - zs) / 1000
                    d = math.sqrt(dx * dx + dy * dy + dz * dz)
                    cg = -dz / d
                    ci = -(dx * nx + dy * ny) / d
                    if cg > 0 and ci > 0:
                        Ev_c += MF * I0 * cg ** mm * ci / (d * d)
            ind = indirect(room)
            E = Ev_m + Ev_c + ind
            out.append(dict(id=m["id"], room=room, face=(fx, fy), mirror=round(Ev_m), ceiling=round(Ev_c), ind=round(ind), Ev=round(E), ok=300 <= E <= 600))
    return out


# ---------------------------------------------------------------- metoda sprawności (kontrola wymagana briefem): E = Φ·UF·MF / A
UF_TAB = [(0.6, 0.38), (0.8, 0.45), (1.0, 0.51), (1.25, 0.56), (1.5, 0.60), (2.0, 0.66), (2.5, 0.70), (3.0, 0.73)]   # downlight, ρ 0,7 / 0,5 / 0,2


def uf(k):
    if k <= UF_TAB[0][0]:
        return UF_TAB[0][1]
    for (k0, u0), (k1, u1) in zip(UF_TAB[:-1], UF_TAB[1:]):
        if k <= k1:
            return u0 + (u1 - u0) * (k - k0) / (k1 - k0)
    return UF_TAB[-1][1]


STAIR_VOID = (5722.0, -9578.0, 9882.0, -8578.0)
EFF_T = {"1.01": (100, "komunikacja"), "1.02": (100, "komunikacja"), "2.01": (100, "komunikacja"), "1.10": (100, "jadalnia + komunikacja"),
         "1.11": (150, "kuchnia (blat 500 — metoda punktowa)"), "1.09": (75, "salon (ogólne; zadania punktowo)"),
         "1.05": (150, "łazienka"), "1.08": (150, "WC"), "2.03": (150, "łazienka"), "1.03": (150, "pralnia"), "1.13": (100, "spiżarnia"),
         "1.14": (100, "techniczne"), "1.15": (100, "garaż"), "1.06": (100, "garderoba (+ LED szaf)"), "1.12": (100, "garderoba (+ LED szaf)"),
         "1.07": (50, "sypialnia"), "1.04": (100, "gabinet (biurko 500 — punktowo + lampa)"), "2.02": (100, "pokój dziecka"),
         "2.04": (100, "pokój dziecka"), "2.05": (100, "pokój dziecka"), "2.06": (150, "siłownia"), "2.07": (50, "magazynek")}


def efficiency(day_lums=()):
    out = []
    for fl in (0, 1):
        for r, p in sorted(src.room_polys(fl).items()):
            allr = [l for l in list(day_lums) + LUM if l.get("floor", 0) == fl and (l["room"] == r or (r == "1.02" and l["id"].startswith("K4")))]
            if r == "1.10":
                allr = [l for l in allr if not l["id"].startswith("K4")]
            ls = [l for l in allr if l["kind"] in ("DL", "LIN", "PEN", "SP")]
            if not ls:
                continue
            phi = sum(l["lm"] + l.get("up", 0) for l in ls) + 0.5 * sum(flux(l) for l in allr if l["kind"] in ("LED", "MIR") or l.get("lmm"))
            if fl == 1 and r == "2.01":
                p = p.difference(box(STAIR_VOID[0], STAIR_VOID[1], STAIR_VOID[2], STAIR_VOID[3]))
            A = p.area / 1e6
            hm = (mean_h(fl, p) - 750) / 1000
            k = A / (hm * p.length / 2000)
            E = phi * uf(k) * MF / A
            Et = EFF_T.get(r, (75, "pomieszczenie"))
            out.append(dict(room=r, A=round(A, 1), k=round(k, 2), UF=round(uf(k), 2), phi=round(phi), E=round(E), Et=Et[0], typ=Et[1], ok=E >= Et[0] * 0.95))
    return out


# ---------------------------------------------------------------- zestawienie opraw — format 4.3 rozszerzony (lm, W, CCT, CRI, UGR, IP, montaż, otwór, grupa, sterowanie, sceny)
def _len(l):
    if l["kind"] == "MIR":
        return len(l["xy"]) * (l["z"][1] - l["z"][0]) / 1000
    segs = l["xy"] if l["kind"] == "LED" else [l["xy"]]
    return sum(math.dist(a, b) for a, b in segs) / 1000


def spec(l, floor):
    k = l["kind"]
    rev2 = next((p for p in src.SPEC["points"] if p["id"] == l["id"]), None)
    if k in ("LED", "STEP", "MIR"):
        Lm = _len(l)
        W = round(l["lmm"] / 100 * Lm, 1)
        lm = round(l["lmm"] * Lm)
        grp = (rev2["grp"] if rev2 and rev2["grp"] not in ("—", "") else ("C" if "LZ" in l["ctrl"] else "B" if "stał" in l["ctrl"] else "A"))
        mont = {"LED": "profil aluminiowy z dyfuzorem opal (karnisz / zabudowa / cokół)", "STEP": "profil pod noskiem stopnia", "MIR": "profil w szafce / lustrze, pionowo"}[k]
        otw = "—"
    else:
        lm = l["lm"] + l.get("up", 0)
        eff = {"DL": 80, "SP": 75, "PEN": 95, "LIN": 110, "WALL": 80, "NIGHT": 40}[k]
        W = round(lm / eff, 1)
        grp = "— (230 V)"
        if k in ("DL", "SP"):
            otw = "Ø 75" if l.get("beam", 60) <= 36 else "Ø 90"
            mont = ("wpuszczana w obudowę wtapianą w strop (puszka do betonu, poz. wg wymiarów E4-01/E4-11)" if floor == 0 else
                    "wpuszczana w GK" + (" na skosie — z regulacją kąta 0–30°" if l.get("tilt") else ""))
        elif k == "PEN":
            otw, mont = "—", f"zwis linkowy z rozetą, zaczep ≥ 10 kg w stropie; spód +{l['z'] / 1000:.2f}".replace(".", ",")
        elif k == "LIN":
            otw, mont = "—", "natynkowa" + (" (IP65)" if l.get("ip") == "IP65" else "")
        elif k == "WALL":
            otw, mont = "puszka Ø 60", f"ścienna, h {l['h'] / 1000:.2f}".replace(".", ",")
        else:
            otw, mont = "puszka Ø 60", f"ścienna dopuszkowa, h {l['h'] / 1000:.2f}".replace(".", ",")
    ugr = l.get("ugr") or ("< 19" if k in ("DL", "LIN") else "—")
    return dict(lm=lm, W=W, ugr=ugr, mont=mont, otw=otw, grp=grp)


# ---------------------------------------------------------------- kontrole
HEADS = {  # głowy siedzących / leżących (rzut) — bez opraw punktowych ≤ 0,60 m
    "1.04": [(x, -6900) for x in (15800, 16450, 17100)],
    "1.05": [(17300, -9470)],
    "1.07": [(17000, -14830), (17000, -15720)],
    "1.08": [(12150, -10525)],
    "2.01": [(3050, -9650)],
    "2.02": [(7200, -5360)], "2.04": [(12800, -5370)], "2.05": [(14000, -11960)],
}


def checks():
    errs = []
    devs = ceiling_devices()
    pts = [l for l in LUM if l["kind"] in ("DL", "LIN")]

    def geom(l):
        if l["kind"] == "LIN":
            x, y = l["xy"]
            dx, dy = (l["dl"] / 2, 0) if l["ori"] == "x" else (0, l["dl"] / 2)
            return LineString([(x - dx, y - dy), (x + dx, y + dy)])
        return Point(l["xy"])

    for l in pts:
        g = geom(l)
        for d in devs:
            if d["floor"] != l["floor"]:
                continue
            dmin = 400 if d["kind"] in ("nawiew", "wywiew") else 500 if d["kind"] == "czujka" else 250
            dd = g.distance(Point(d["xy"]))
            if dd < dmin:
                errs.append((l["id"], f"{dd:.0f} mm od {d['id']} ({d['kind']}), wymagane ≥ {dmin}"))
        if l["floor"] == 0:
            for b in BEAMS_DOWN + BEAMS_UP:     # podciąg (dół): cała oprawa poza; nadciąg (góra): puszka wtapiana (środek) poza belką
                gg = g if (b[5] == "dół" or l["kind"] == "DL") else Point(l["xy"])
                if box(b[1], b[2], b[3], b[4]).buffer(100).intersects(gg):
                    errs.append((l["id"], "w strefie belki " + b[0][:8]))
        if l["kind"] == "DL" and not l.get("task"):
            for hx, hy in HEADS.get(l["room"], []):
                if math.dist(l["xy"], (hx, hy)) < 600:
                    errs.append((l["id"], f"{math.dist(l['xy'], (hx, hy)):.0f} mm od głowy ({hx}; {hy})"))
        c = l["xy"]
        if room_of_point(l["floor"], *c) is None:
            errs.append((l["id"], "poza obrysem pomieszczeń"))
        if l["floor"] == 1 and zc(l) < 2000 and l["room"] not in ("2.07",) and not l.get("task"):
            errs.append((l["id"], f"sufit {zc(l):.0f} mm < 2,0 m — strefa głowy"))
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            if pts[a]["floor"] == pts[b]["floor"] and geom(pts[a]).distance(geom(pts[b])) < 500:
                errs.append((pts[a]["id"], f"{geom(pts[a]).distance(geom(pts[b])):.0f} mm od {pts[b]['id']}"))
    ids = [l["id"] for l in LUM]
    errs += [(i, "duplikat ID") for i in set(ids) if ids.count(i) > 1]
    rev2ids = {p["id"] for p in src.SPEC["points"] if p["layer"] == "E-OSW-PUNKTY"}
    import e4c
    mine = set(ids) | {l["id"] for l in e4c.LUM} | set(UNCHANGED) | {r[0] for r in REMOVED}
    covered = {i for i in rev2ids if i in mine or any(m.startswith(i) and len(m) <= len(i) + 1 for m in mine)}
    errs += [(i, "punkt rev2 bez decyzji (brak w E4)") for i in sorted(rev2ids - covered)]
    return errs


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    e = checks()
    print("kontrole:", len(e))
    for x in e:
        print("  !!", x)
    for s in zone_stats():
        print(f"  {s['room']} {s['name']:<42} Em {s['Em']:>5}  Emin {s['Emin']:>5}  U0 {s['U0']:.2f}  cel {s['Et']}/{s['U0t']}  {'OK' if s['ok'] else '!!'}")
    print("średnie 0,75 m (bezpośr.+odbite, odbite):", room_avg())
    for l in LUM:
        if l["floor"] == 1 and l["kind"] in ("DL", "LIN"):
            print("  h", l["id"], round(zc(l)))
