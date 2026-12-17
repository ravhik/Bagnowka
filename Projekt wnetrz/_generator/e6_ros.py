# -*- coding: utf-8 -*-
"""E6 — dane roślin (rev. H): przewidywany wzrost w latach 0 / 5 / 10 / 20 (drzewa frontu także 30), wymagania, toksyczność, kwitnienie, pielęgnacja, porównanie żywopłotów.
GROWTH to ocena projektowa dla strefy 6a na żyznym nasypie z podlewaniem (interpolacja między wielkością sadzonki a wymiarami katalogowymi dojrzałych roślin:
Ebben, Związek Szkółkarzy Polskich, RHS) — żadne źródło nie podaje wprost wymiaru po 5 czy 10 latach dla tych odmian drzew."""
YEARS = (0, 5, 10, 20)
GROWTH = {  # kod: {rok: (wysokość [m], szerokość [m])}; żywopłot i krzewy cięte zgodnie z kalendarzem
    "D1": {0: (3.2, 1.4), 5: (5.6, 2.8), 10: (7.6, 4.2), 20: (10.5, 6.2), 30: (12.0, 7.0)}, "D3": {0: (2.8, 0.8), 5: (4.3, 1.2), 10: (5.8, 1.7), 20: (8.0, 2.5), 30: (9.0, 2.8)},
    "D4": {0: (2.2, 0.8), 5: (3.3, 1.1), 10: (4.2, 1.4), 20: (5.0, 1.8)}, "D6": {0: (2.7, 1.5), 5: (3.8, 2.7), 10: (5.0, 3.9), 20: (6.5, 5.2), 30: (7.5, 6.2)}, "D7": {0: (2.3, 1.1), 5: (3.4, 1.8), 10: (4.5, 2.6), 20: (6.0, 3.5), 30: (7.0, 4.0)},
   
    "Z1": {0: (1.1, 0.45), 5: (2.0, 0.80), 10: (2.1, 0.85), 20: (2.1, 0.90)}, "K3": {0: (0.30, 0.45), 5: (0.40, 0.70), 10: (0.55, 1.0), 20: (0.80, 1.6)},
    "K4": {0: (0.25, 0.35), 5: (0.38, 0.52), 10: (0.55, 0.75), 20: (0.90, 1.1)}, "KR1": {0: (0.7, 0.6), 5: (1.7, 1.4), 10: (1.8, 1.6), 20: (1.8, 1.6)},
    "KR2": {0: (0.5, 0.45), 5: (1.25, 1.2), 10: (1.3, 1.3), 20: (1.3, 1.3)}, "KR3": {0: (0.7, 0.6), 5: (1.1, 1.0), 10: (1.3, 1.2), 20: (1.5, 1.5)},
    "KR4": {0: (1.5, 0.5), 5: (1.7, 0.8), 10: (1.9, 1.1), 20: (2.0, 1.3)}, "T2": {0: (0.5, 0.3), 5: (1.5, 1.0), 10: (1.5, 1.1), 20: (1.5, 1.1)},
    "T5": {0: (0.25, 0.2), 5: (0.6, 0.5), 10: (0.6, 0.5), 20: (0.6, 0.5)}, "T6": {0: (0.2, 0.18), 5: (0.45, 0.45), 10: (0.45, 0.5), 20: (0.45, 0.5)},
    "T7": {0: (0.25, 0.18), 5: (0.5, 0.4), 10: (0.5, 0.4), 20: (0.5, 0.4)}, "B1": {0: (0.2, 0.25), 5: (0.6, 0.6), 10: (0.6, 0.6), 20: (0.6, 0.6)},
    "B2": {0: (0.2, 0.2), 5: (0.55, 0.4), 10: (0.55, 0.4), 20: (0.55, 0.4)}, "L1": {0: (0.2, 0.2), 5: (0.4, 0.4), 10: (0.4, 0.45), 20: (0.4, 0.45)},
    "H1": {0: (0.15, 0.15), 5: (0.35, 0.4), 10: (0.35, 0.4), 20: (0.35, 0.4)}, "O1": {0: (0.5, 0.35), 5: (1.2, 0.9), 10: (1.6, 1.2), 20: (1.6, 1.3)},
    "V1": {0: (0.5, 0.15), 5: (1.95, 0.5), 10: (1.95, 0.5), 20: (1.95, 0.5)}, "O3": {0: (0.15, 0.2), 5: (0.25, 0.33), 10: (0.25, 0.33), 20: (0.25, 0.33)},
}


def size(code, year):
    """(H, S) [m] w danym roku — interpolacja liniowa."""
    g = GROWTH[code]
    ks = sorted(g)
    year = min(max(year, ks[0]), ks[-1])
    for a, b in zip(ks[:-1], ks[1:]):
        if a <= year <= b:
            t = (year - a) / (b - a)
            return tuple(g[a][i] + (g[b][i] - g[a][i]) * t for i in (0, 1))
    return g[ks[-1]]


# kod: (gleba, woda, strefa podlewania, toksyczność, kwitnienie {miesiące: barwa}, pielęgnacja)
W_, LIM, PINK, VIO, BLU, GOLD, RED = (248, 248, 242), (222, 232, 170), (232, 204, 196), (150, 120, 200), (164, 160, 216), (222, 200, 136), (206, 92, 84)
INFO = {
    "D1": ("świeża, przepuszczalna, pH 5–7", "średnia, 3 lata podlewania", "S5", "nietrująca (pyłek uczula)", {4: GOLD}, "cięcie tylko VII–VIII (wiosną „płacze” sokiem); prześwietlanie od strony granicy co 3–5 lat"),
    "D3": ("żyzna, pH 6–7,5", "średnia, 3 lata podlewania", "S5", "nietrujący", {}, "bez cięcia; po ok. 20 latach ewentualna korekta od strony granicy"),
    "D4": ("przeciętna, pH 5,5–7", "średnia", "S5", "nietrująca, owoce jadalne", {4: W_, 5: W_}, "bez cięcia"),
    "D6": ("przeciętna, pH 5,5–7", "średnia", "S5", "nietrująca, owoce jadalne", {4: W_, 5: W_}, "prześwietlanie co 4–5 lat, II"),
    "Z1": ("świeża, lekko kwaśna, pH 4,5–6,5", "średnia; w suszę podlewać (przędziorki)", "S5", "nietrujący", {}, "cięcie główne w drugiej połowie II (przed okresem lęgowym), korekta pod koniec VIII po sprawdzeniu gniazd"),
    "K3": ("przepuszczalna, pH 5–7", "mała", "S4", "nietrująca", {}, "bez cięcia; świece można skracać w V, gdy chcesz mniejszą"),
    "K4": ("przepuszczalna, pH 5–7", "mała", "S4", "nietrująca", {}, "bez cięcia"),
    "KR1": ("żyzna, pH 5–6,5", "duża", "S3", "lekko szkodliwa po zjedzeniu (ludzie, pies)", {7: LIM, 8: W_, 9: W_, 10: PINK}, "cięcie na 40–60 cm w III; kwiatostany zostają na zimę"),
    "KR2": ("żyzna, pH 5–6,5", "duża", "S3", "lekko szkodliwa po zjedzeniu (ludzie, pies)", {6: LIM, 7: W_, 8: W_, 9: LIM}, "cięcie na 30–40 cm w III"),
    "KR3": ("przepuszczalna, pH 6–7,5", "średnia", "S3", "nietrujący", {5: VIO, 6: VIO}, "cięcie zaraz po kwitnieniu, VI"),
    "KR4": ("przepuszczalna, pH 6–7,5", "średnia", "S4", "nietrujący", {5: VIO, 6: VIO}, "cięcie korony po kwitnieniu, usuwanie odrostów z pnia"),
    "T2": ("przeciętna, pH 5,5–7,5", "średnia", "S3", "nietrujący; ostre krawędzie liści", {8: GOLD, 9: GOLD, 10: GOLD, 11: GOLD, 12: GOLD, 1: GOLD, 2: GOLD}, "ścięcie na 15 cm w drugiej połowie II"),
    "T5": ("świeża–wilgotna, pH 5–7", "średnia–duża", "S3", "nietrujący", {6: GOLD, 7: GOLD, 8: GOLD, 9: GOLD, 10: GOLD, 11: GOLD}, "ścięcie w II"),
    "T6": ("przepuszczalna, obojętna–zasadowa, pH 6,5–8", "mała–średnia", "S3", "nietrująca", {8: GOLD, 9: GOLD, 10: GOLD}, "wyczesanie lub ścięcie na 10 cm w II"),
    "T7": ("uboga, żwirowa, pH 6–8", "bardzo mała", "S4", "nietrująca; ości mogą wbijać się w sierść psa", {6: GOLD, 7: GOLD, 8: GOLD}, "jesienią nie ścinać; okryć stroiszem XI, wyczesać w IV; wymiana wypadów w V"),
    "B1": ("przepuszczalna, pH 6–7,5", "mała", "S4", "nietrująca", {5: BLU, 6: BLU, 7: BLU, 8: BLU, 9: BLU}, "ścięcie o połowę po pierwszym kwitnieniu, VII"),
    "B2": ("przepuszczalna, pH 6–7,5", "mała", "S4", "nietrująca", {5: VIO, 6: VIO, 7: VIO, 8: VIO, 9: VIO}, "ścięcie kwiatostanów w VII, kwitnie drugi raz"),
    "L1": ("uboga, żwirowa, pH 6,5–8", "bardzo mała", "bez podlewania", "szkodliwa dla psa w większej ilości", {6: VIO, 7: VIO, 8: VIO}, "cięcie w VIII po kwitnieniu i lekkie w IV"),
    "H1": ("przepuszczalna, pH 6,5–7,5", "mała", "S4", "zioła jadalne", {6: BLU, 7: BLU, 8: BLU}, "cięcie na bieżąco"),
    "O1": ("kwaśne podłoże pH 4,0–4,8", "duża, stała; deszczówka", "S6", "jadalna", {5: W_}, "cięcie prześwietlające w II od 4. roku; siatka na ptaki VII–IX; kontrola pH co wiosnę"),
    "V1": ("przepuszczalna, ciepła, pH 6–7; pas grysu pod krzewami", "mała; podlewać tylko 2 pierwsze lata", "S6, zawór ręczny", "jadalna; OWOCE SZKODLIWE DLA PSA", {6: (206, 220, 150)}, "cięcie Guyota w III; VI wyłamywanie i podwiązywanie, VII–VIII odsłanianie gron i ogłowienie na 1,95 m; siatka na osy i ptaki od VIII"),
    "O3": ("żyzna, pH 5,5–6,5", "średnia, często małymi dawkami", "S6", "jadalna", {5: W_, 6: W_, 7: W_}, "wymiana sadzonek co 3 lata; usuwanie rozłogów"),
}
HEDGE_CMP = [  # gatunek, wysokość/szerokość po formowaniu, mróz, woda gruntowa, światło od płn. strony, toksyczność, tempo i cięcie, wynik
    ("Świerk pospolity (Picea abies)", "2,0–2,2 × 0,8–1,0 m, 3 szt./m", "strefa 3 — bez ryzyka; gatunek rodzimy", "dobrze: płytki korzeń, świeże i wilgotne gleby; nie w zastoisku",
     "znosi półcień; wymaga trapezu, żeby dół nie łysiał", "NIETRUJĄCY", "ok. 30 cm/rok, pełna wysokość w 3–4 lata; 1 cięcie w roku; nie odbija ze starego drewna", "WYBRANY"),
    ("Cis pośredni 'Hillii' / 'Hicksii'", "2,0–2,2 × 0,7–0,9 m, 2–3 szt./m", "strefa 5a–5b — graniczny zapas, przemarzanie od wiatru z pola", "ŹLE: nie znosi mokrej gleby, ryzyko gnicia korzeni",
     "najlepiej ze wszystkich, odbija ze starego drewna", "SILNIE TRUJĄCY: igły i nasiona (dzieci, pies)", "10–20 cm/rok, pełna wysokość po 7–10 latach; najdroższy", "odrzucony: rósłby 1,5 m od placu zabaw i 0,5 m od truskawek"),
    ("Żywotnik zachodni (Thuja occ. 'Brabant')", "2,0–2,2 × 0,8–1,0 m, 2 szt./m", "strefa 4 — dobrze", "dobrze (gatunek gleb wilgotnych)",
     "dobrze", "szkodliwy po zjedzeniu (tujon), sok drażni skórę", "30–40 cm/rok, 1–2 cięcia; rozgina się pod śniegiem", "rezerwowy: gdy świerk się nie przyjmie"),
    ("Choina kanadyjska (Tsuga canadensis)", "2,0–2,2 × 0,8–1,0 m, 3 szt./m", "strefa 4–5b, źródła rozbieżne", "dobrze, lubi stałą wilgoć", "bardzo dobrze",
     "nietrująca", "20–30 cm/rok; nie znosi wiatru i suszy", "odrzucona: od południa otwarte pole i wiatr"),
    ("Grab pospolity (formowany)", "2,0–2,2 × 0,5–0,7 m, 4–5 szt./m", "strefa 4", "dobrze", "dobrze", "nietrujący", "30–40 cm/rok, 2 cięcia", "odrzucony: zimą tylko suche liście, brak całorocznej osłony"),
]
OSTNICA_ALT = ("Sporobolus heterolepis (preriowiec różnołuskowy)", "strefa 3, 0,6–0,8 × 0,5–0,6 m, 5 szt./m²; ta sama lekkość, jesienią złoty; rośnie wolno (pełna kępa po 3 latach), nie znosi zastoisk")
PRICE = {  # zł brutto za sztukę z posadzeniem — szacunek do kosztorysu, bez ofert
    "D1": 1900, "D3": 850, "D4": 700, "D6": 1100, "Z1": 75, "K3": 85, "K4": 80, "KR1": 95, "KR2": 70, "KR3": 80, "KR4": 190, "T2": 42, "T5": 17, "T6": 15, "T7": 14, "B1": 16, "B2": 15,
    "L1": 14, "H1": 12, "O1": 60, "V1": 45, "O3": 7}
