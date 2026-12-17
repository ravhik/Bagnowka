# -*- coding: utf-8 -*-
"""E0 — inwentaryzacja (bez projektowania). Zbiera dane z PB, PW konstrukcji, W01/W02, PW IS wyd. 0 i PW elektryki rev2,
liczy analizy (zrzut prania, sauna, ściana TV, schody, 2.07, parapet okna kuchni) i zapisuje:
  CSV/E0_*.csv (separator ';', UTF-8 z BOM) oraz _generator/data/e0.json (dane dla arkuszy i opisu).
Współrzędne w mm, układ osi 1/A (x na wschód, y ujemne na południe)."""
import csv
import json
import math
from collections import Counter

from shapely.geometry import Point, box

import geom
import src

CSVD = src.OUTP / "CSV"
CSVD.mkdir(exist_ok=True)
TAN30 = math.tan(math.radians(30))


def wcsv(name, header, rows):
    with open(CSVD / f"E0_{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(header)
        for r in rows:
            w.writerow(["" if v is None else (f"{v}".replace(".", ",") if isinstance(v, float) else v) for v in r])
    return len(rows)


def fm(v, n=2):
    return f"{v:.{n}f}".replace(".", ",")


# ================================================================ 1. pomieszczenia
PB_AREA = {"1.01": 9.05, "1.02": 6.78, "1.03": 6.84, "1.04": 13.47, "1.05": 6.92, "1.06": 4.57, "1.07": 21.73, "1.08": 2.95,
           "1.09": 19.84, "1.10": 24.52, "1.11": 15.35, "1.12": 5.46, "1.13": 4.78, "1.14": 7.83, "1.15": 49.02,
           "2.01": 18.89, "2.02": 13.31, "2.03": 11.87, "2.04": 14.44, "2.05": 14.36, "2.06": 27.64, "2.07": 3.66}
PB_NAME = {"1.01": "Wiatrołap", "1.02": "Komunikacja", "1.03": "Pralnia", "1.04": "Pokój", "1.05": "Łazienka", "1.06": "Garderoba",
           "1.07": "Sypialnia", "1.08": "WC", "1.09": "Salon", "1.10": "Jadalnia", "1.11": "Kuchnia", "1.12": "Garderoba",
           "1.13": "Spiżarnia", "1.14": "Pom. techniczne", "1.15": "Garaż", "2.01": "Komunikacja", "2.02": "Pokój", "2.03": "Łazienka",
           "2.04": "Pokój", "2.05": "Pokój", "2.06": "Pokój", "2.07": "Pom. gospodarcze"}
FUNKCJA = {"1.01": "Wiatrołap reprezentacyjny (lustro, konsola, pufa)", "1.02": "Korytarz strefy prywatnej",
           "1.03": "Pralnia (odbiór zrzutu z 2.03), RPral", "1.04": "Gabinet Rafała + nocleg gości (sofa rozkładana)",
           "1.05": "Łazienka rodziców (master)", "1.06": "Garderoba master (drzwi kasetowe)", "1.07": "Sypialnia master",
           "1.08": "WC gości i domowników", "1.09": "Salon: TV 85→98\", kominek narożny, sofa z szezlongiem",
           "1.10": "Jadalnia (stół 6→10–15 os.) + komunikacja, schody", "1.11": "Kuchnia (wariant 1), półwysep 240 × 90–100",
           "1.12": "Garderoba wejściowa / śluza z garażu", "1.13": "Spiżarnia (2. lodówka, małe AGD)",
           "1.14": "Pom. techniczne (PC, CWU, R-AUT, RACK, SATEL)", "1.15": "Garaż 2-stanowiskowy (RG, falownik, BESS)",
           "2.01": "Hol piętra (kącik nauki/czytania, szafa na pościel — do E2)", "2.02": "Pokój córki (8 l.)",
           "2.03": "Łazienka dzieci + SPA (wanna, kabina, sauna, zrzut)", "2.04": "Pokój syna (7 l.)", "2.05": "Pokój syna (3 l.)",
           "2.06": "Siłownia (bieżnia, orbitrek, brama, piłkarzyki, ping-pong)", "2.07": "Pom. techniczne piętra (AHU, RP1, CO03, odkurzacz)"}
# wysokości (PB A04–A06, PW K: spód stropu +2,80; posadzka piętra +3,23; skosy 30°)
WYS = {
    "1.01": "2,80 (spód stropu); nadproża +2,30", "1.02": "2,80", "1.03": "2,80", "1.04": "2,80", "1.05": "2,80", "1.06": "2,80",
    "1.07": "2,80", "1.08": "2,80", "1.09": "2,80", "1.10": "2,80; pod biegiem schodów 0–2,98", "1.11": "2,80",
    "1.12": "2,80", "1.13": "2,80; Poz-0.5 spód +2,60 (pas y −8,32…−8,56)", "1.14": "2,80; Poz-0.5 spód +2,60",
    "1.15": "2,80; Poz-0.4 spód +2,40 (oś B)",
    "2.01": "2,50 (sufit podwieszany); część płd. y < −10,06 pod połacią — do weryfikacji", "2.02": "2,50; skos płn. 30°: h 1,90 przy y≈−5,7, ścianka kol. 1,20 przy y≈−4,6",
    "2.03": "2,50 do y −6,82; skos płn. 30°: h 2,10 przy y −6,13, h 1,90 przy y −5,78, ścianka kol. 1,20 przy y −4,57",
    "2.04": "2,50; skos płn. jak 2.02", "2.05": "2,50 do y −10,06; skos płd. 30° (symetria do płn. wzgl. osi E, ±0,15): h 2,10 przy y −10,75, h 1,90 przy y −11,10, h 1,20 przy y −12,31",
    "2.06": "bez sufitu płaskiego: skosy 30° od h 1,20 (x 10,21 / 16,69) przez h 1,90 (x 11,45 / 15,46) do ≈3,05–3,13 pod kalenicą (x≈13,45)",
    "2.07": "skos płd.: h ≈1,95 przy ścianie płn. (y −11,0), h 1,90 przy y −11,10, h 1,20 przy y −12,31, ≈0,9 przy ścianie płd. (y −12,95)",
}
POSADZKA_PB = {"1.01": "gres / deska", "1.02": "gres / deska", "1.03": "gres / deska", "1.04": "gres / deska", "1.05": "gres",
               "1.06": "deska", "1.07": "gres / deska", "1.08": "gres", "1.09": "gres / deska", "1.10": "gres / deska",
               "1.11": "gres / deska", "1.12": "gres / deska", "1.13": "gres", "1.14": "gres", "1.15": "gres",
               "2.01": "deska", "2.02": "deska", "2.03": "gres", "2.04": "deska", "2.05": "deska", "2.06": "deska", "2.07": "deska"}
POSADZKA_BRIEF = {"1.01": "gres", "1.02": "gres (W2) / do E3", "1.03": "gres", "1.04": "panele lam.", "1.05": "gres", "1.06": "panele lam.",
                  "1.07": "panele lam.", "1.08": "gres", "1.09": "drewno (W1/W2) / gres drewnopodobny (W3)",
                  "1.10": "W1 drewno / W2 gres / W3 gres drewnopodobny", "1.11": "gres", "1.12": "gres", "1.13": "gres",
                  "1.14": "gres", "1.15": "gres mrozoodporny", "2.01": "panele lam. (do E3)", "2.02": "panele lam.",
                  "2.03": "gres", "2.04": "panele lam.", "2.05": "panele lam.", "2.06": "panele lam. + mata antywibr.", "2.07": "gres"}

# ================================================================ 2. otwory (geometria z K01/K02 + oznaczenia PB/OZC + wysokości z elewacji)
# klucz: środek ramy (z geom.windows) -> (ID, wys., parapet, źródło wysokości)
WIN_ID = {
    (-80, -3070): ("O2", 0.80, 1.50, "OZC/PB: wys. 0,80, nadproże +2,30"),
    (2420, -11070): ("O1", 1.40, 0.90, "pomiar A08 elew. zach.: dół ramy +0,90, góra +2,28"),
    (3840, -13400): ("O7", 2.30, 0.0, "PB: drzwi tarasowe, nadproże +2,30"),
    (5140, -6880): ("O11", None, None, "PB A01: okno wewn. 92 cm w ścianie garaż/spiżarnia — wys. nieokreślona"),
    (7320, -13400): ("O6", 2.30, 0.0, "PB/OZC: przeszklenie 2-dzielne"),
    (9679, -4717): ("Dz1-d", 2.30, 0.0, "doświetle stałe przy Dz1 (A07)"),
    (11483, -17520): ("O5", 2.30, 0.0, "PB/OZC: 1,755 + 1,00"),
    (13060, -4700): ("O3", 2.30, 0.0, "A07: okno od posadzki"),
    (15210, -17520): ("O4", 2.30, 0.0, "PB/OZC: 2 × 0,95"),
    (15150, -3569): ("O4", 2.30, 0.0, "A07: okno od posadzki"),
    (17840, -12239): ("O8", 2.30, 0.0, "A08 elew. wsch.: od posadzki"),
    (17840, -8749): ("O3", 2.30, 0.0, "A08 elew. wsch.: od posadzki — łazienka"),
    (17840, -5219): ("O3", 2.30, 0.0, "A08 elew. wsch.: od posadzki"),
    (2570, -9485): ("O8", 1.90, 0.30, "PB A02 hp=30; A08"),
    (2570, -7485): ("O8", 1.90, 0.30, "PB A02 hp=30"),
    (11483, -17370): ("O9", 2.60, 0.20, "OZC 2,75 × 2,60; parapet ≈0,2 odczyt A07 (do potwierdzenia); PDLC N9"),
    (17690, -9485): ("O8", 1.90, 0.30, "PB A02 hp=30"),
    (17690, -7485): ("O8", 1.90, 0.30, "PB A02 hp=30"),
}
ROOF_WIN = [  # okna dachowe O10 0,78 × 1,60 (K-3, elewacje A07/A08) — środek rzutu
    ("O10", "2.03", (9065.0, -5260.0), "N", "dachowe 0,78 × 1,60; dolna krawędź ≈1,2 nad posadzką (A03: rzut y −4,63…−5,89)"),
    ("O10", "2.03", (11146.0, -5260.0), "N", "jw.; OZC przypisuje O10 do 2.02 — 2.02 nie ma okna dachowego (A07)"),
    ("O10", "2.04", (14908.0, -5260.0), "N", "jw."),
    ("O10", "2.06", (16160.0, -14260.0), "E", "dachowe na połaci wsch. 2.06 (A02, A08) — poza briefem"),
]
DOOR_TYPE = {  # środek skrzydła zamkniętego -> typ PB (kółka D1/D2/D3, Dz1)
    (10675, -4660): "Dz1", (12900, -9914): "D2", (14820, -10004): "D1", (14480, -7444): "D1", (13080, -8394): "D2",
    (15495, -8789): "D2", (15495, -12239): "D2", (8440, -6395): "D2", (7785, -5460): "D3", (1230, -6925): "D3",
    (1280, -9605): "Dz2", (12880, -8394): "D1", (10560, -8484): "D2", (4620, -8394): "D1", (13565, -9443): "D1",
    (4620, -10827): "D1", (12360, -10917): "D1",
}


def openings():
    rows = []
    for fl in (0, 1):
        for w in geom.windows(fl):
            idd, h, hp, srcw = WIN_ID.get(tuple(w["c"]), ("?", None, None, "brak w tabeli"))
            room = w["room"]
            orient = w["orient"]
            if idd == "O11":
                room, orient = "1.15/1.13", "wewn."
            rows.append(dict(id=idd, typ="okno/przeszklenie" if idd != "O7" else "drzwi tarasowe", kond=fl, room=room, orient=orient,
                             w=w["w"] / 1000, h=h, hp=hp, xy=w["c"], rect=w["rect"], parts=w["parts"], zrodlo=srcw))
        for d in geom.doors(fl):
            t = DOOR_TYPE.get(tuple(d["mid"]), "?")
            rows.append(dict(id=t, typ="drzwi" + (" (zlikwidowane — rev2 U1.3)" if d["removed"] else ""), kond=fl,
                             room=f"{d['z']} → {d['do']}", orient=d["wall_dir"], w=d["w"] / 1000, h=2.05 if t.startswith("D") and not t.startswith("Dz") else 2.30,
                             hp=0.0, xy=d["mid"], rect=None, parts=1, zrodlo=f"K0{fl + 1}: łuk skrzydła r={d['w']} mm, zawias {d['hinge']}; otwiera się do: {d['do']}",
                             hinge=d["hinge"]))
    rows.append(dict(id="DG1", typ="brama garażowa", kond=0, room="1.15", orient="N", w=5.50, h=2.30, hp=0.0, xy=(3230, 0),
                     rect=(480, -40, 5980, 120), parts=1, zrodlo="PB A01/A07, OZC"))
    for idd, room, xy, o, note in ROOF_WIN:
        rows.append(dict(id=idd, typ="okno dachowe", kond=1, room=room, orient=o, w=0.78, h=1.60, hp=1.2, xy=xy, rect=None,
                         parts=1, zrodlo=note))
    return rows


# ================================================================ 3. ściany wewnętrzne (zestawienie z PB A01/A02 + PW konstrukcji K-2/K-3 + W01/W02)
# (ID, kond., między, prostokąt w osi ściany x1,y1,x2,y2 [mm], grub. W01 [mm], PB, PW K, klasa, uwagi)
WALLS = [
    ("SW01", 0, "1.15 | 1.14, 1.13", (120, -7000, 6220, -6640), "240 + 100 wełny", "SN1 (+10 cm wełny od garażu)", "K-2: W-1, Nw/202/24", "NOŚNA",
     "ściana oddzielenia garażu; okienko O11 (92) i drzwi D3 do 1.14"),
    ("SW02", 0, "1.15 | 1.01", (7500, -6640, 7880, -4400), "≈380 (z ociepl.)", "SN1", "K-2: W-1", "NOŚNA", "drzwi D3 garaż → 1.01"),
    ("SW03", 0, "1.14 | 1.13", (3600, -8840, 3720, -7000), "120", "SD", "brak", "DZIAŁOWA", "pion elektryczny (2920; −8800) w 1.14"),
    ("SW04", 0, "1.13 | 1.12", (6300, -8560, 6440, -6900), "140", "SN1", "K-2: W-1", "NOŚNA", "W01 rysuje 14 cm — PB 24 cm (R-15)"),
    ("SW05", 0, "1.11 | 1.14, 1.13", (2500, -8960, 6440, -8840), "120", "SD", "brak (Poz-0.5 nad 1.13/1.14 w osi E)", "DZIAŁOWA",
     "otwór 1.13 → 1.10/1.11 bez drzwi (x 4,72–5,52)"),
    ("SW06", 0, "1.12 | schody/1.10", (6300, -8560, 9900, -8400), "160–240", "SN1", "K-2: W-1 + T-0.1, T-0.1b (oś E)", "NOŚNA", "oparcie biegu schodów"),
    ("SW07", 0, "1.12 | 1.01", (9560, -8320, 9680, -6380), "120", "SD", "brak", "DZIAŁOWA", "przesuwalna ≤ 30 cm"),
    ("SW08", 0, "1.12 | 1.01 (płn.)", (6560, -6500, 9680, -6380), "120", "SD", "brak", "DZIAŁOWA", "drzwi D2 1.12 → 1.01"),
    ("SW09", 0, "1.01 | 1.03", (11540, -8320, 11660, -4900), "120", "SN1", "K-2: brak W-1 (linia przerywana)", "NIEJASNA",
     "PB: nośna 24 cm, W01: 12 cm, K-2: nie wykazana — nie przesuwać do wyjaśnienia z konstruktorem (R-14)"),
    ("SW10", 0, "1.03 | 1.02", (11540, -8560, 13640, -8320), "240", "—", "K-2: W-1, Nw/92/24a", "NOŚNA", "RPral przy tej ścianie (12170; −8194)"),
    ("SW11", 0, "1.03 | 1.04", (13460, -8560, 13940, -4660), "≈240–300", "SN1", "K-2: W-1 (oś 5)", "NOŚNA", "CO02 wg PW IS na tej ścianie (13585; −6750)"),
    ("SW12", 0, "1.04 | 1.02, 1.05", (13940, -7620, 17640, -7460), "≈160", "SN1", "K-2: W-1, Nw/92/24", "NOŚNA", "drzwi D1 1.02 → 1.04"),
    ("SW13", 0, "1.05 | 1.02", (15480, -9250, 15600, -7610), "120", "SD", "brak", "DZIAŁOWA", "drzwi D2 1.05 → 1.02 (otwierane na korytarz)"),
    ("SW14", 0, "1.05 | 1.06", (15600, -11120, 17640, -11000), "120", "SD", "brak", "DZIAŁOWA", "brak przejścia garderoba → łazienka (życzenie [M], Q15)"),
    ("SW15", 0, "1.07 | 1.05, 1.06", (15480, -13480, 15600, -9250), "120", "SD", "brak", "DZIAŁOWA", "drzwi D2 1.07 → 1.06"),
    ("SW16", 0, "1.06 | 1.07 (płd.)", (15600, -13480, 17640, -13360), "120", "SD", "brak", "DZIAŁOWA", "przesuwalna ≤ 30 cm"),
    ("SW17", 0, "1.02 | 1.07", (13640, -10020, 15480, -9900), "120", "SD", "brak", "DZIAŁOWA", "drzwi D1 1.02 → 1.07"),
    ("SW18", 0, "1.07 | 1.08, 1.09, 1.10", (13460, -17320, 13640, -9900), "180", "SN2", "K-2: W-1a 18 cm, Poz-0.2", "NOŚNA",
     "ściana TV salonu (lico x 13,46) i ściana za łóżkiem/TV sypialni"),
    ("SW19", 0, "1.08 | 1.10, 1.02", (11540, -11900, 13460, -9900), "120", "SD", "brak", "DZIAŁOWA", "WC gości — obudowy stelaży GK"),
    ("SW20", 0, "komin (1.08/1.10/1.09)", (13080, -12300, 13440, -11800), "360 × 500", "PB: komin", "—", "STAŁY", "czopuch, TK01; nie przesuwać"),
    ("SP01", 1, "2.02, 2.03, 2.04 | 2.01 (oś E)", (2750, -8560, 13600, -8400), "≈160", "SN1 (4 etykiety)", "K-3: T-1.1, Nw/92/24", "NOŚNA",
     "ściana pod kalenicą głównej bryły"),
    ("SP02", 1, "2.02 | 2.03", (7600, -8400, 7750, -4000), "≈150", "SD", "brak", "DZIAŁOWA", "przesuwalna ≤ 30 cm"),
    ("SP03", 1, "2.03 | 2.04", (12150, -8400, 12300, -4000), "≈150", "SD", "brak", "DZIAŁOWA", "przy niej KS1/pas zrzutu (x 11,70–12,14)"),
    ("SP04", 1, "rezerwa sauny w 2.03 (W02)", (7750, -8300, 9950, -7000), "≈100", "— (W02)", "brak", "LEKKA",
     "obudowa rezerwy sauny 2,10 × 1,20 (wnętrze) — układ funkcjonalny, nie PB"),
    ("SP05", 1, "2.04 | 2.05", (13600, -8900, 17450, -8600), "≈140", "SD", "brak", "DZIAŁOWA", "przebieg schodkowy"),
    ("SP06", 1, "2.01 | 2.05", (13450, -13000, 13600, -8900), "≈150", "SD", "brak", "DZIAŁOWA", "komin przechodzi przy (13,6; −12,0)"),
    ("SP07", 1, "2.05 | 2.06", (13450, -13100, 17450, -12950), "≈150", "SD", "brak", "DZIAŁOWA", "izolacja akustyczna siłowni"),
    ("SP08", 1, "2.01 | 2.07", (2750, -11000, 9300, -10850), "≈150", "SD", "brak", "DZIAŁOWA", "RP1 na tej ścianie od strony 2.07 (x 7,42–8,52)"),
    ("SP09", 1, "2.01 | 2.06", (9400, -11000, 13450, -10850), "≈150", "SD", "brak", "DZIAŁOWA", "drzwi D1 2.01 → 2.06"),
    ("SP10", 1, "2.06 | 2.07", (9250, -12950, 9400, -11000), "≈150", "SD", "brak", "DZIAŁOWA",
     "przesuwalna z CO03 i RP1 (decyzja 2026-12-10) — wnęka ping-ponga"),
    ("SP11", 1, "ścianki kolankowe GK (2.02–2.04 płn.; 2.06 zach./wsch.)", (2750, -4650, 17450, -4550), "GK", "przestrzeń instalacyjna",
     "—", "LEKKA", "za nimi przestrzeń instalacyjna (kanały Ø90, rury) — przesunięcie zmienia h ścianki"),
]


# ================================================================ 4. elementy stałe
def fixed_elements():
    E = []
    add = lambda *a: E.append(a)
    # (element, kond., pomieszczenie, x, y, wymiar/opis, źródło, ograniczenie dla wnętrz)
    add("Komin z czopuchem kominka", 0, "1.10/1.09 (narożnik przy 1.08)", 13260, -12050, "360 × 500", "K01, PB A01",
        "nie przesuwać; kominek narożny v3 przy kominie; TK01 (13250; −11930)")
    add("Doprowadzenie powietrza do kominka Ø120", 0, "1.09", 13000, -12900, "rura pod posadzką", "PB A01 (opis)",
        "trasa pod posadzką — ułożyć przed wylewką; bez pętli CO na trasie")
    add("Schody żelbetowe, bieg prosty", 0, "1.10", 7802, -9078, "4,16 × 1,00; 17 × 19,0 / 26", "K01, PB A01, PW K 4.10",
        "wejście od wsch. (x 9,88); pod biegiem h ≥ 1,0 m dla x ≤ 8,27; h ≥ 2,0 dla x ≤ 6,98")
    add("Pion instalacyjny S1 (CO03, ZW, CWU, CYR)", 0, "1.13 (narożnik płd.-wsch.)", 5450, -8730, "350 × 260", "PW IS plant.py",
        "obudowa GK w spiżarni; dostęp rewizyjny")
    add("Pion kanalizacyjny KS1", 0, "1.03 (narożnik płn.-zach.)", 11900, -5000, "Ø110 + obudowa", "PW IS", "pralka PR1 przesunięta o 0,2 m na płd.")
    add("Pion elektryczny", 0, "1.14", 2920, -8800, "koryto/rury", "rev2", "przejście do 2.07")
    add("RPral (podrozdzielnica, szafa)", 0, "1.03", 12170, -8194, "900 × 2000 × 250", "rev2 boards", "pas x 11,72–12,62 przy ścianie płd.")
    add("LS02 listwa strefowa (rev2) / CO02 (PW IS)", 0, "1.03", 11830, -7380, "rev2: ściana zach.; PW IS: CO02 ściana wsch. (13585; −6750)",
        "rev2 / PW IS", "niezgodne położenie — zmiana E1 PW IS nie wprowadzona do rev2 (R-09)")
    add("Pralka PR1, zlew ZG1, wpust WP1", 0, "1.03", 11990, -5350, "PR1 (11990; −5350), ZG1 (13420; −5300), WP1 (12900; −7700)", "PW IS inst.json", "")
    add("R-AUT", 0, "1.14", 265, -7580, "1100 × 1450 × 250", "rev2", "")
    add("RACK 22U", 0, "1.14", 440, -9100, "600 × 1100 × 600", "rev2", "")
    add("SATEL", 0, "1.14", 200, -8500, "400 × 400 × 120", "rev2", "")
    for k, (r, d) in src.IS_EQUIP.items():
        if src.IS_EQUIP_FLOOR.get(k, 0) == 0:
            add(d, 0, d.split("(")[-1].rstrip(")"), round((r[0] + r[2]) / 2), round((r[1] + r[3]) / 2),
                f"{round(r[2] - r[0])} × {round(r[3] - r[1])}", "PW IS plant.py", "")
    add("RG-E / RG-A (rozdzielnica główna)", 0, "1.15", 2280, -6515, "1000 × 1650 × 250 + 750 × 1100 × 200", "rev2", "ściana płd. garażu")
    add("LZ-S (zasilacze LED salonu)", 0, "1.09", 13400, -15600, "w szafce RTV", "rev2 (D2 C)", "szafka RTV na ścianie wsch. salonu")
    add("LZ-J (zasilacz LED stopni)", 0, "1.10", 6800, -8900, "pod schodami", "rev2 (D2 C)", "dostęp rewizyjny w zabudowie pod schodami")
    add("Tablet główny HA1", 0, "1.10", 11505, -10500, "PoE 10–13″, h 145", "rev2", "")
    for p in src.rev2_points():
        if p["id"] in ("PN1", "PN2", "PN3", "PN4"):
            add(f"Panel PoE {p['id']}", 0, p["room"], p["xy"][0], p["xy"][1], "8–10″, h 145", "rev2", "")
    add("Okap — pion wywiewny Ø150/Ø200", 0, "1.11", src.OKAP["riser"][0], src.OKAP["riser"][1], "okap (2900; −12650)", "PW IS went_plans (D5)",
        "pion w zabudowie przy ścianie zach.; dalej przez 2.07 do wentylatora dachowego (3030; −9030)")
    add("Nawiew kompensacyjny okapu", 0, "1.11", src.OKAP["komp"][0], src.OKAP["komp"][1], "przy cokole", "PW IS", "")
    add("Czerpnia powietrza Ø250", 0, "1.14 (elew. zach.)", -320, -8170, "Ø250", "PB A08", "")
    for b in src.BEAMS:
        add(b[0], 0, "strop nad parterem", round((b[1] + b[3]) / 2), round((b[2] + b[4]) / 2), f"{b[1]:.0f}…{b[3]:.0f} × {b[2]:.0f}…{b[4]:.0f}",
            "PW K K-2 / PW IS base.py", "w suficie parteru" if b[5] == "dół" else "w warstwie posadzki piętra")
    # piętro
    add("AHU — centrala wentylacyjna", 1, "2.07", 3105, -11180, "570 × 440 (rzut), ściana zach.", "PW IS went_plans", "strefa serwisowa ≥ 0,6 m przed frontem")
    add("RP1 (podrozdzielnica piętra)", 1, "2.07 (ściana płn., nie 2.06/2.07)", 7970, -10992, "1100 × 1300 × 120, h 40–170", "rev2 boards",
        "koryguje fakt z briefu: RP1 stoi na ścianie 2.01/2.07, 0,74 m od ściany 2.06/2.07 (R-12)")
    add("CO03 rozdzielacz piętra + LS03", 1, "2.07 (ściana 2.06/2.07)", 9205, -12100, "szafka 110 × 1100", "PW IS / rev2", "przesuwalny ze ścianą (decyzja 2026-12-10)")
    add("Półka AUDIO-2.07 19″ 4U", 1, "2.07", 7700, -12900, "4U", "rev2", "pod skosem (h ≈ 1,0 m) — sprawdzić dostęp")
    add("Okap — trasa Ø200 w poddaszu", 1, "2.07 → dach", 2920, -10000, "(2920; −12850) → (2920; −10000) → (3030; −9030)", "PW IS", "")
    add("Rezerwa sauny (obudowa W02)", 1, "2.03", 8850, -7650, "zewn. 2,20 × 1,30; wewn. ≈2,10 × 1,20", "W02", "zasilanie W15 9 kW (rev2 RP1-Q21)")
    add("Komin (przejście przez piętro)", 1, "2.01/2.05/2.06", 13600, -12000, "≈300 × 900 obudowa", "K02", "")
    return E


# ================================================================ 5. analizy E0
def analyses():
    A = {}
    R0, R1 = src.room_polys(0), src.room_polys(1)
    # --- zrzut prania 2.03 -> 1.03
    x1 = max(R1["2.03"].bounds[0], R0["1.03"].bounds[0])
    x2 = min(12140.0, R0["1.03"].bounds[2])  # lico wsch. 2.03 = 12,14 (ściana 2.03/2.04 12,14–12,32)
    A["zrzut"] = dict(
        pas_x=(x1, x2), szer=x2 - x1,
        zajete=[("KS1 Ø110 + obudowa", (11800, -5100, 12000, -4900)), ("pralka PR1 600 × 600", (11690, -5650, 12290, -5050)),
                ("LS02 rev2 (do przeniesienia wg PW IS)", (11720, -7530, 11940, -7230)), ("RPral 900 × 250", (11720, -8380, 12620, -8130))],
        kolizje_PWIS=["WK-02: przewód kanalizacyjny z N2 (11,65; −8,05) do KS1 biegnie w pasie x 11,7–12,1",
                      "CO-02: pętle podłogówki 2.03 w obu strefach kandydujących",
                      "W-02: wywiew 2.03 w poddaszu (nad sufitem — bez kolizji z otworem w stropie)"],
        kandydat=(11720, -6350, 12120, -5850), os=(11920, -6100),
        h_203=2.50 - (6820 - 6100) / 1000 * TAN30,
        wniosek=("Wykonalny: otwór Ø300 (lub 300 × 400) w płycie 20 cm w osi ≈(11,92; −6,10) — w 1.03 między pralką (do y −5,65) "
                 "a LS02/RPral, w 2.03 przy ścianie wsch. między wanną a prysznicem (h sufitu ≈2,08 m). Warunki: otwór w stanie surowym "
                 "ze wzmocnieniem zbrojenia (PW K pkt 5) → WK; przełożenie odpływu N2 poza pas (WS); pętle CO-02 omijają otwór (WS)."))
    # --- ściana TV salonu
    s = R0["1.09"].bounds
    gross = (s[3] - s[1]) / 1000
    A["tv"] = dict(lico_x=13460, y_od=s[3], y_do=s[1], brutto=gross, kominek=0.75, odstep=0.30, roslina=0.76,
                   netto=gross - 0.75 - 0.30 - 0.76,
                   tv={"85\"": (1.89, 1.06, 2.16), "98\"": (2.17, 1.22, 2.49)},
                   eye_x=9020 + 150 + 750, scr_x=13460 - 110)
    A["tv"]["dist"] = (A["tv"]["scr_x"] - A["tv"]["eye_x"]) / 1000
    # --- sauna 2.03
    yS, xW, xDoor = -8300.0, 7750.0, 10155.0
    y_flat = -6820.0
    hreq = 2.20
    y_lim = y_flat + (2.50 - hreq) / TAN30 * 1000
    A["sauna"] = dict(lico_pld=yS, lico_zach=xW, drzwi_x=xDoor, y_plaski=y_flat, h_wymag=hreq, y_lim=y_lim,
                      max_glebokosc=(y_lim - yS) / 1000, max_dlugosc=(xDoor - 100 - xW) / 1000,
                      test_210x130=dict(rect=(xW, yS, xW + 2100, yS + 1300), front_y=yS + 1300,
                                        h_luk=2.50 - max(0.0, (yS + 1300 + 700) - y_flat) / 1000 * TAN30),
                      test_210x150=dict(rect=(xW, yS, xW + 2100, yS + 1500),
                                        h_luk=2.50 - max(0.0, (yS + 1500 + 700) - y_flat) / 1000 * TAN30),
                      kubatura_210x130=2.1 * 1.3 * 2.05, kubatura_210x150=2.1 * 1.5 * 2.05)
    # --- schody: wysokość pod biegiem
    st = src.STAIR
    k = (st["risers"] * st["rise"]) / (st["x2"] - st["x1"])
    tslab = 200 / math.cos(math.atan(k))
    hx = lambda h: st["x2"] - (h * 1000 + tslab) / k
    A["schody"] = dict(nachylenie=math.degrees(math.atan(k)), x_h1=hx(1.0), x_h15=hx(1.5), x_h2=hx(2.0), tslab=tslab,
                       h_top=(st["x2"] - st["x1"]) * k / 1000 - tslab / 1000, wzor=2 * st["rise"] + st["tread"])
    # --- 2.07 (wysokości, wnęka ping-ponga)
    A["207"] = dict(y_h19=-11096.0, rp1=(7420, -11060, 8520, -10940), co03=(9150, -12650, 9260, -11550),
                    wniosek=("Złożony stół (≈160 × 50–70 × 155 cm) wymaga h ≥ 1,6 m — w 2.07 spełnia to tylko pas przy ścianie płn. "
                             "y −11,0…−11,6 (h 1,95 → 1,60). Wnęka możliwa jako kieszeń wzdłuż ściany płn. (x ≈7,6–9,25, stół wtaczany bokiem); "
                             "koliduje z RP1 (x 7,42–8,52) i górą CO03 — wymaga przeniesienia RP1 (np. ściana zach. obok AHU) i CO03 — rejestr WE/WS w E2."))
    # --- K14 parapet okna kuchni
    A["k14"] = dict(parapet=0.90, gora=2.28, blat=(0.90, 0.91), wniosek=(
        "Parapet O1 = +0,90 (pomiar A08) — w poziomie blatu 90–91 cm: brak miejsca na cokół ścienny/listwę i kolizja skrzydła rozwieranego "
        "do wewnątrz z baterią CATRIS-S przy zlewie pod oknem. Rekomendacja: parapet +1,05 (okno 1,70 × 1,25, nadproże bez zmian) — "
        "uzgodnienie z autorem PB przed zamówieniem stolarki (WK); alternatywa: blat wpuszczony w glif + dolna część okna stała."))
    # --- J1 a oś stołu (Whitehill v1, odczyt z rastra 1:50, ±0,05 m)
    A["j1"] = dict(j1=(7928, -11490), stol_v1=(7930, -11630), dy=0.14,
                   wniosek="J1 leży ≈0,14 m na płn. od osi stołu v1 (220 × 90); oś stołu i długość po rozłożeniu ustalić w E2 i ewentualnie przesunąć J1 (WE).")
    # --- okap
    A["okap"] = dict(isxy=src.OKAP["hood"], szkic_y=-8980 - 3300, dy=(-12650 - (-8980 - 3300)) / 1000,
                     wniosek=("Szkic inwestora (A3, image2): od ściany płn. 60 | 40 | 60 | 80 zlew | 60 zmywarka | 60 indukcja | 60 → oś płyty y ≈ −12,28; "
                              "PW IS: okap y −12,65 (0,37 m dalej na płd.), zmywarka ZM1 na płn. od zlewu (szkic i v1: na płd.). Pion Ø150/Ø200 przy ścianie zach. "
                              "przechodzi do 2.07 (h ≈0,9 m pod skosem) — trasa wykonalna; korekta położenia w E2 (WS)."))
    # --- doświetlenie 2.03
    A["d203"] = dict(okna=2, pow_okien=2 * 0.78 * 1.60, pow_pom=11.87, stosunek=11.87 / (2 * 0.78 * 1.60))
    return A


# ================================================================ 6. rozbieżności (W01 ↔ Whitehill ↔ PW IS ↔ rev2 ↔ PB)
ROZB = [
    ("R-01", "Zrzut prania 2.03 → 1.03", "Wspólny pas rzutów x 11,70–12,14 (0,44 m) przy KS1 i pralce; w pasie: przewód kan. N2→KS1 (WK-02) i pętle CO-02",
     "Q19: tak; Whitehill: kanał zrzutowy na ścianie wsch. 2.03", "Otwór Ø300 w osi (11,92; −6,10) — WK-01; przełożenie odpływu N2 i pętli — WS", "WK, WS"),
    ("R-02", "Prysznice 1.05 i 2.03", "PW IS: walk-in N1, N2 (D12)", "[S], [A2]: kabiny z drzwiami uchylnymi, bez brodzika, odpływ liniowy", "K3 → kabiny (WS)", "WS"),
    ("R-03", "Umywalki 1.05", "PW IS: 1 umywalka U1 (16,70; −7,90)", "[S], [A2]: 2 umywalki, blat po obu stronach, szafka podwieszana; bateria stojąca (A3: podtynkowa NIE)",
     "2 podejścia (WS)", "WS"),
    ("R-04", "Bidetta 1.05 i 2.03", "PW IS: brak", "[A2]: bidetta w 1.05 i 2.03 (bidet w 1.05, jeśli się zmieści)", "Podejście ZW+CWU przy WC (WS)", "WS"),
    ("R-05", "Umywalki 2.03", "PW IS: 1 umywalka U3 (8,00; −5,95); Whitehill: 2 × 150 × 50", "[A3]: 1 większa z szafką z przegrodami", "K2 → 1 większa + wariant 2", "WS"),
    ("R-06", "Zmywarka 1.11", "PW IS: ZM1 na płn. od zlewu (2,90; −10,55)", "Szkic inwestora i v1: zmywarka między zlewem a płytą (na płd.)", "K19 → wg szkicu (WS)", "WS"),
    ("R-07", "Okap 1.11", "PW IS: okap (2,90; −12,65), pion (2,92; −12,85)", "Szkic: oś płyty ≈ −12,28", "Korekta pionu o ≈0,37 m w E2 (WS)", "WS"),
    ("R-08", "Podszafkowy LED Ku3 (5,47; −12,99)", "rev2: taśma pod szafkami przy ścianie płd.", "Kuchnia v1: bez szafek wiszących; półwysep dochodzi do ściany płd.",
     "Ku3 do przeniesienia/zmiany funkcji (WE)", "WE"),
    ("R-09", "Rozdzielacz CO02 / LS02 w 1.03", "PW IS: CO02 na ścianie wsch. (13,59; −6,75); rev2: LS02 na ścianie zach. (11,83; −7,38)", "—",
     "Wprowadzić zmianę E1 PW IS do elektryki (WE) — zwalnia pas zrzutu", "WE"),
    ("R-10", "J1 nad stołem", "rev2: J1 (7,93; −11,49)", "Whitehill v1: oś stołu ≈ (7,93; −11,63)", "Oś stołu w E2; ewent. przesunięcie J1 (WE)", "WE"),
    ("R-11", "Panele PoE w łazienkach", "rev2: PN1 w 1.05; 2.03 bez panelu (KL18)", "Q29: panele PoE w łazienkach głównych (poza strefami)", "Nowy panel 2.03 (WE)", "WE"),
    ("R-12", "RP1 w 2.07", "rev2: RP1 (7,97; −10,99) na ścianie płn. 2.07", "Brief: RP1 i CO03 na ścianie 2.06/2.07", "Korekta faktu; RP1 koliduje z wnęką ping-ponga (WE)", "WE"),
    ("R-13", "Karnisz N10 w 1.04", "rev2 D6: karnisz N10 w 1.04; brak punktu N10 w spec_rev2.json (jest tylko LED G3)", "Brief: karnisze 1.04/1.07/1.09/1.10", "Uzupełnić N10 (WE)", "WE"),
    ("R-14", "Ściana 1.01/1.03", "PB A01: SN1 (24); W01: 12 cm; K-2: brak W-1", "—", "Nie przesuwać; wyjaśnić z konstruktorem (WK)", "WK"),
    ("R-15", "Grubości ścian W01", "W01 rysuje SN1 1.13/1.12 jako 14 cm, PB 24 cm", "—", "Rzuty koncepcji na grubościach PB (E2)", "—"),
    ("R-16", "Ścieżka master 1.07 → 1.06 → 1.05", "W01: 1.05 tylko z korytarza 1.02; brak drzwi 1.06↔1.05", "[M], Q15: przejście sypialnia → garderoba → łazienka",
     "Nowe drzwi w SW14 (działowa) — E2; WE (wyłącznik), WS (bez)", "WE"),
    ("R-17", "Drzwi do spiżarni", "W01: otwór 1.13 bez drzwi (x 4,72–5,52)", "[S] v3: drzwi otwierane do środka; A3: drzwi ukryte w wysokiej zabudowie",
     "K18 — drzwi licowane z zabudową, otwierane do środka", "—"),
    ("R-18", "Moc pieca sauny", "rev2: W15 9 kW (RP1-Q21)", "Sauna 2 os. ≈ 210 × 130–150 × 205 → 5,6–6,5 m³ → 6 kW", "Korekta doboru (WE)", "WE"),
    ("R-19", "Lustro i umywalka 2.03", "rev2: LED lustra ŁP2.03.04 (7,89; −5,07); PW IS U3 (8,00; −5,95)", "—", "Ujednolicić w E2 (WE/WS)", "WE, WS"),
    ("R-20", "Okna dachowe O10", "OZC: po 1 w 2.02, 2.03, 2.04", "PB/K-3/A07: 2 w 2.03, 1 w 2.04, 0 w 2.02, 1 w 2.06 (połać wsch.)", "Informacyjnie dla PW IS (OZC)", "WS"),
    ("R-21", "Położenia terenowe", "PW IS: NAW (0,86; −19,92), ZD (−2,9; −19,3); rev2: NAW (−3,0; −19,0), DZ-P (−4,0; −16,0)",
     "Decyzja 2026-12-10: sondy bliżej budynku (E6)", "Ujednolicenie w E6 (WE, WS)", "WE, WS"),
    ("R-22", "Jacuzzi", "PW IS: punkt roboczy (9,0; −24,0)", "Q33: przy tarasie salonu", "K13 — nowe położenie w E6 (WE, WS)", "WE, WS"),
    ("R-23", "Schody — konstrukcja", "PW K 4.10: żelbetowe wylewane 20 cm", "[S]: „schody z duszą” (projekt Whitehill)", "K22 — żelbet + okładzina (ZAŁOŻENIE)", "—"),
    ("R-24", "Parapet okna kuchni O1", "PB: +0,90 (A08)", "Blat 90–91 cm, zlew pod oknem, bateria CATRIS-S", "K14 — parapet +1,05 (WK)", "WK"),
    ("R-25", "Okna piętra O8", "PB: parapet 0,30 (hp=30) w 2.01, 2.02, 2.04, 2.05", "Pokoje dzieci 3–8 lat", "Zabezpieczenie do 1,1 m (szkło VSG w dolnej kwaterze lub barierka) — K25", "—"),
    ("R-26", "Okno łazienki 1.05", "PB: O3 0,84 × 2,30 od posadzki (elew. wsch.)", "Prywatność, strefa mokra", "Dolna kwatera matowa / folia — E3", "—"),
    ("R-27", "Okienko O11 garaż ↔ spiżarnia", "PB A01: okno wewn. 92 cm w ścianie oddzielenia garażu", "—", "Sprawdzić wymagania ppoż. z autorem PB", "WK"),
    ("R-29", "Układ współrzędnych E01 (rev2, teren)", "rev2: ZK, FO, BW, FT-Z, LIST w y = 11,0–12,0 m — ≈4 m poza granicą płn. działki z PW IS (y 7,37)",
     "—", "Sprawdzić transformację E01 (e01_transform.json) przed E6 (WE)", "WE"),
    ("R-28", "Wiatrołap 1.01 ↔ hol 1.10", "W01: otwór bez drzwi", "[A1]: lubią drzwi loftowe do wiatrołapu; [A2]: stalowe/szklane tylko wiatrołap", "Opcja drzwi szklanych w E2", "—"),
]

# ================================================================ 7. sprzeczności K (brief) + nowe z E0
KLIST = [
    ("K1", "Wariant: Q14 „v3” a [S] wybory per pomieszczenie", "[S] dla każdego pomieszczenia (kuchnia v1, sofa v1, kominek v3, wiatrołap/garderoba v3, WC v3)", "brief"),
    ("K2", "Umywalki 2.03: Whitehill 2 × 150 × 50, [A3] 1 większa", "1 większa z szafką z przegrodami; wariant z 2", "brief"),
    ("K3", "Prysznice: PW IS/D12 walk-in, [S]/[A2] kabiny uchylne", "kabiny, odpływ liniowy, bez brodzika (WS)", "brief"),
    ("K4", "Drzwi: Q13 standardowe vs kasetowe 1.06 i przesuwne 1.12", "standardowe 200 cm + 2 wyjątki", "brief"),
    ("K5", "Sauna 165 × 110 (Whitehill) vs 210 × 130", "E0: 210 × 130 mieści się (rezerwa W02); maks. ≈230 × 150 przy drzwiach od płn.", "brief + E0"),
    ("K6", "DGP z kominka [A2] vs rekuperacja + podłogówka", "bez DGP (opinia w E1)", "brief"),
    ("K7", "Robot/odkurzacz: [A2] vs Q18", "robot parteru pod schodami, piętra w 2.06; odkurzacz pionowy w 2.07 i pralni", "brief"),
    ("K8", "Podłoga strefy dziennej W1/W2", "W1, W2, W3 z kosztami (E3)", "brief"),
    ("K9", "Budżet", "ROZSTRZYGNIĘTE: etap I ≤ 500 tys. zł", "brief"),
    ("K10", "Smart home: SATEL INTEGRA [A2] vs D1 BoneIO/ESPHome", "obowiązuje D1", "brief"),
    ("K11", "Wiek dzieci [A1] vs Q1", "Q1: 8, 7, 3 lata", "brief"),
    ("K12", "Ogród — kolizje", "bariery korzeniowe, korekty (E6)", "brief"),
    ("K13", "Jacuzzi (9,0; −24,0) vs przy tarasie", "przy tarasie salonu (E6)", "brief"),
    ("K14", "Parapet okna kuchni", "E0: parapet +0,90 potwierdzony → rekomendacja +1,05 (WK)", "brief + E0"),
    ("K15", "Kuchnia w etapie I", "ZAAKCEPTOWANE", "brief"),
    ("K16", "Łazienka w etapie I", "ZAAKCEPTOWANE: 2.03 bez sauny + WC 1.08", "brief"),
    ("K17", "Metal w [A3]: „x czarny, x stal szczotkowana” przy legendzie X = NIE", "Kontekst A3 („baterie – szczotkowana stal”) → TAK dla stali; czarny tylko jako akcent", "E0 — nowa"),
    ("K18", "Spiżarnia: [S] drzwi do środka jak v3 vs [A3] „ukryte drzwi do spiżarni w wysokiej zabudowie”", "drzwi otwierane do środka, front licowany z wysoką zabudową", "E0 — nowa"),
    ("K19", "Zmywarka: PW IS na płn. od zlewu vs szkic/v1 na płd.", "wg szkicu inwestora (WS)", "E0 — nowa"),
    ("K20", "Kącik kawowy: [A3] „w rogu kuchni” vs must-have „ekspres przy zlewie”", "ekspres przy zlewie (narożnik płn.-zach. przy zlewie) — do potwierdzenia w E2", "E0 — nowa"),
    ("K21", "Ścieżka master: W01 bez drzwi 1.06↔1.05", "nowe drzwi 1.06 → 1.05; drzwi z 1.02 do decyzji w E2", "E0 — nowa"),
    ("K22", "Schody: żelbet (PW K) vs „dusza” ([S])", "żelbet + okładzina drewniana (ZAŁOŻENIE)", "E0 — nowa"),
    ("K23", "RP1: brief „na ścianie 2.06/2.07” vs rev2 ściana płn. 2.07", "obowiązuje rev2; przeniesienie w E2 z wnęką", "E0 — nowa"),
    ("K24", "Ściana 1.01/1.03: PB SN1 vs W01 12 cm vs K-2 brak", "traktować jako nośną (nie przesuwać)", "E0 — nowa"),
    ("K25", "Parapety 0,30 na piętrze a dzieci", "zabezpieczenie do 1,1 m (szkło VSG/barierka) — do E3", "E0 — nowa"),
    ("K26", "TV w salonie: [S] „TV na ścianie z płytką zabudową”, [A3] „za TV płyta lub tapeta, LED góra/dół”", "płytka zabudowa na głębokość wieszaka + LED (E2/E5)", "E0 — nowa"),
]

# ================================================================ 8. obrazy z ankiet (przegląd E0)
OBRAZY = [
    ("A2", "image1, image14, image5", "Umywalki WC 1.08: podblatowa / meblowa / zintegrowana", "TAK", "WC: prostokątna podblatowa lub zintegrowana"),
    ("A2", "image9, image17, image19, image4", "Umywalki: nablatowa, wpuszczana, wisząca, wolnostojąca", "NIE", "wykluczone we wszystkich łazienkach"),
    ("A2", "image6, image7, image23, image15", "Kształty: okrągła, owalna, zaoblona, asymetryczna (WC)", "NIE", "WC: tylko prostokątna (1.05/2.03 dopuszczają owalną/zaobloną)"),
    ("A2", "image10", "Kształt prostokątny", "TAK", ""),
    ("A2", "image16, image25", "Armatura: stal szczotkowana, grafit szczotkowany", "TAK (x)", "pozostałe wykończenia bez oceny; chrom/czarny wykluczone tekstem A3"),
    ("A2", "image32, image30", "Osprzęt: ramki wielokrotne jasne, Simon 55", "TAK", "Simon 55 Line, jasnoszary mat / kaszmir"),
    ("A2", "image31, image27, image34", "Osprzęt: retro porcelana, kolorowe ramki", "NIE", ""),
    ("A2", "image38, image45", "Listwy: prosta biała, cokół licowany z płytką", "TAK", "Vox Espumo; koszt listew ukrytych w E3"),
    ("A2", "image40, image50, image41", "Listwy: profilowana, aluminiowa ciemna, wysoka MDF", "NIE", ""),
    ("A2", "image47, image46", "Karnisze: gotowa listwa maskująca z LED, szczelina w suficie", "TAK", "maskownica systemowa (nie GK) przy szynie"),
    ("A2", "image55, image35, image51", "Karnisze: sztukateria, szyna natynkowa, karnisz drążkowy", "NIE", ""),
    ("A2", "image42, image53, image54, image28", "Drzwi: ramiakowe gładkie, gładkie, fornir, ukryte", "TAK", "wys. 200 cm"),
    ("A2", "image52, image49", "Drzwi: kasetonowe ramiakowe, frezowane", "NIE", "wyjątek: garderoba 1.06 kasetowe [M]"),
    ("A2", "image18, image21", "Drzwi stalowe/szklane", "TAK tylko wiatrołap", ""),
    ("A2", "image26, image20, image48, image24", "Uchwyty: krawędziowe, podcięcie, montowane, tip-on (górne)", "TAK", "krawędziowe rysują się (czarne) — w E3 jasny profil"),
    ("A2", "image22, image29, image33", "Uchwyty: frezowane, zintegrowane, listwa korytkowa", "NIE", ""),
    ("A3", "image93, image100, image96, image98, image63", "Drewno: dąb naturalny jasny, spokojne usłojenie", "V (TAK)", "dopasowanie do okien Woodec Turner Oak"),
    ("A3", "image66–71, image75, image16, image21", "Drewno: ciemne, szare, rustykalne, orzech", "bez V", "wykluczone kierunkowo"),
    ("A3", "image5, image9 (grupy 1-6-5, 8-7-9)", "Kamień/konglomerat: jasny, ciepły, bez wyraźnych żył", "V (TAK)", "Technistone Noble Ivory White / Emperador Beige"),
    ("A3", "image1, image15, image48, image40 i in.", "Kamień: wyraźne żyły, ciemny, kolorowy", "bez V", ""),
    ("A3", "image26, image46", "Metal: czarny, stal szczotkowana", "„x” (K17)", "stal — armatura; czarny — akcenty"),
    ("A3", "image78–97", "Palety kolorów ścian", "brak oceny", "ściany jednolicie ciepła biel ≈ NCS S 1502-Y50R"),
    ("A3", "image62, image74, image27, image34, image36, image43", "Łazienka rodziców: umywalka zintegrowana, dąb + jasne płytki, szafka lustrzana z LED; nisza z boku",
     "inspiracja", "image36: szafka stojąca i bateria podtynkowa — NIE"),
    ("A3", "image2", "Szkic podziału szafek kuchni (inwestor)", "wytyczna", "60|40|60|80 zlew|60 zmyw.|60 indukcja|60; płn.: lodówka 80, cargo 30, drzwi ukryte do spiżarni; półwysep 3 × 80 szuflady"),
    ("A3", "image49, image45, image64", "Kącik kawowy z LED w rogu kuchni", "inspiracja", "K20"),
    ("A3", "image72", "Drobne płytki nad blatem (dużo fug)", "NIE", "nad blatem duży format / konglomerat"),
    ("A3", "image42, image14, image59, image3, image13, image58, image55", "Kuchnia: dąb + kremowe fronty; obecna kuchnia inwestorów", "inspiracja", "image59: zaokrąglona wyspa — NIE"),
    ("A3", "image95, image65, image80, image11", "WC: obecne WC, płytki Soloss Power Pearl (wycofane), tapeta z LED", "inspiracja", "szukać zamiennika płytek ciepło-beżowych"),
    ("A3", "image76, image56, image77, image47", "Salon: jasne beże, zasłony; tapeta winylowa strukturalna (zmywalna)", "inspiracja", "tapety białe/jasnobeżowe, struktura lnu"),
    ("A3", "image57 / image10", "Ściana TV: płyta prostokątna za TV (średnio) / płyta z LED góra-dół (lepiej)", "porównanie", "K26"),
    ("A3", "image73, image52", "Łazienka piętra pod skosem — tonacja jak parter", "inspiracja", "wanna wolnostojąca z image52 — NIE"),
]


def main():
    R0, R1 = src.room_polys(0), src.room_polys(1)
    ops = openings()
    vent = src.INST["vent"]
    fix = src.INST["fix"]
    pts = src.rev2_points()
    rows = []
    for r in sorted(src.OZC):
        fl = src.OZC[r]["floor"]
        win = [f"{o['id']} {o['w']:.2f}×{o['h']:.2f} {o['orient']}" + (f" hp {o['hp']:.2f}" if o["hp"] else "")
               for o in ops if o["typ"] != "drzwi" and not o["typ"].startswith("drzwi (") and o["kond"] == fl and r in str(o["room"]).split("/")
               and o["h"] is not None]
        drz = [f"{o['id']} {o['w'] * 100:.0f} ({o['room']})" for o in ops if o["typ"].startswith("drzwi") and r in o["room"].split(" → ")
               and o["kond"] == fl and "zlikw" not in o["typ"]]
        v = [f"{x['rodzaj'][0].upper()} {x['q']}" for x in vent if x["pom"].startswith(r)]
        fx = [x["id"] for x in fix if x["room"] == r]
        cnt = Counter(p["layer"] for p in pts if p["room"] == r)
        poly_a = src.OZC[r]["A"] - src.OZC[r].get("strip", 0.0)
        rows.append([r, PB_NAME[r], FUNKCJA[r], "parter" if fl == 0 else "piętro", PB_AREA[r], round(poly_a, 2), WYS[r],
                     "; ".join(win) or "—", "; ".join(drz) or "—", POSADZKA_PB[r], POSADZKA_BRIEF[r],
                     "; ".join(v) or "—", ", ".join(fx) or "—",
                     cnt.get("E-OSW-PUNKTY", 0), cnt.get("E-OSW-STEROWANIE", 0), cnt.get("E-GNIAZDA", 0), cnt.get("E-LAN", 0)])
    n_room = wcsv("pomieszczenia", ["Nr", "Nazwa PB", "Funkcja docelowa (brief)", "Kondygnacja", "Pow. PB [m²]", "Pow. w obrysie PW IS bez przestrzeni instal. [m²]",
                                    "Wysokość [m]", "Okna (szer.×wys., orient., parapet)", "Drzwi (szer. cm, z → do)", "Posadzka PB", "Posadzka brief",
                                    "Wentylacja PW IS [m³/h]", "Przybory PW IS", "Pkt świetlne rev2", "Sterowanie rev2", "Gniazda rev2", "LAN rev2"], rows)
    n_op = wcsv("otwory", ["ID", "Typ", "Kondygnacja", "Pomieszczenie", "Orientacja / ściana", "Szer. [m]", "Wys. [m]", "Parapet [m]", "x [mm]", "y [mm]", "Źródło / uwagi"],
                [[o["id"], o["typ"], o["kond"], o["room"], o["orient"], round(o["w"], 3), o["h"], o["hp"], o["xy"][0], o["xy"][1], o["zrodlo"]] for o in ops])
    n_w = wcsv("sciany", ["ID", "Kondygnacja", "Między", "x1", "y1", "x2", "y2", "Grubość W01/W02 [mm]", "PB A01/A02", "PW konstrukcji", "Klasyfikacja", "Uwagi"],
               [[w[0], w[1], w[2], *w[3], w[4], w[5], w[6], w[7], w[8]] for w in WALLS])
    FE = fixed_elements()
    n_fe = wcsv("elementy_stale", ["Element", "Kondygnacja", "Pomieszczenie", "x [mm]", "y [mm]", "Wymiar / opis", "Źródło", "Ograniczenie dla wnętrz"], FE)
    n_r = wcsv("rozbieznosci", ["ID", "Temat", "Stan dokumentacji (W01/PB/PW IS/rev2)", "Życzenie / Whitehill", "Wniosek E0", "Rejestr"], ROZB)
    n_k = wcsv("sprzecznosci_K", ["ID", "Sprzeczność", "Przyjęte domyślnie (ZAŁOŻENIE — do akceptacji)", "Źródło"], KLIST)
    n_o = wcsv("obrazy_ankiet", ["Ankieta", "Obrazy (word/media)", "Treść", "Ocena", "Wniosek"], OBRAZY)
    A = analyses()
    site = []
    for k, xy in src.SITE["SONDY"].items():
        site.append([k, "sonda PC r = 4 m", xy[0], xy[1], "PW IS S-01 / site.py", "do przeniesienia bliżej budynku (decyzja 2026-12-10)"])
    site += [["ZD", "zbiornik deszczówki Ø2,2 m", -2900, -19300, "PW IS", ""], ["RZ", "skrzynki rozsączające", -2900, -23000, "PW IS", "obok narożnika płd.-zach. 6 × 6"],
             ["NAW", "studzienka nawadniania 8 sekcji", 857, -19919, "PW IS", "rev2: (−3000; −19000)"], ["SO", "studzienka odwadniająca linii ogrodowej", 2200, -10800, "PW IS", ""],
             ["ZO1", "kran na słupku", 5200, 2600, "PW IS", ""], ["ZO2", "kran na słupku", 8200, -19300, "PW IS", ""], ["ZO3", "kran na słupku", -3200, -11500, "PW IS", ""],
             ["SZ", "zbiornik szczelny 10 m³", 18800, 3600, "PW IS", "dojazd wozu asenizacyjnego"], ["JAC", "jacuzzi (punkt roboczy)", 9000, -24000, "PW IS", "K13"],
             ["COLL", "punkt zbiorczy rur solanki", 1700, -21500, "PW IS", "trasa na płn. do 1.14 (1700; −9880)"]]
    for p in src.rev2_points("E-TEREN"):
        site.append([p["id"], p["desc"][:60], p["xy"][0], p["xy"][1], "rev2 E-TEREN (położenie robocze)", ""])
    n_s = wcsv("teren", ["ID", "Element", "x [mm]", "y [mm]", "Źródło", "Uwagi"], site)
    data = dict(openings=ops, walls=WALLS, fixed=FE, analyses=A, rozb=ROZB, klist=KLIST, obrazy=OBRAZY, site=site,
                rooms=rows, counts=dict(pomieszczenia=n_room, otwory=n_op, sciany=n_w, elementy=n_fe, rozbieznosci=n_r, K=n_k, obrazy=n_o, teren=n_s))
    (src.DATA / "e0.json").write_text(json.dumps(data, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("CSV:", data["counts"])
    s = A["sauna"]
    print(f"sauna: maks. głęb. {s['max_glebokosc']:.2f} m, maks. dł. {s['max_dlugosc']:.2f} m; 210×130 h przy łuku drzwi {s['test_210x130']['h_luk']:.2f}; "
          f"210×150 h {s['test_210x150']['h_luk']:.2f}")
    t = A["tv"]
    print(f"TV: ściana brutto {t['brutto']:.2f}, netto {t['netto']:.2f}, odległość {t['dist']:.2f}")
    sc = A["schody"]
    print(f"schody: {sc['nachylenie']:.1f}°, h1,0 x≤{sc['x_h1']:.0f}, h1,5 x≤{sc['x_h15']:.0f}, h2,0 x≤{sc['x_h2']:.0f}, 2h+s={sc['wzor']:.0f}")
    print(f"zrzut: pas {A['zrzut']['pas_x']}, szer {A['zrzut']['szer']:.0f}, h 2.03 {A['zrzut']['h_203']:.2f}")


if __name__ == "__main__":
    main()
