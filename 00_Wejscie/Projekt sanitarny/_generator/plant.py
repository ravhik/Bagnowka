# -*- coding: utf-8 -*-
"""Wspólne położenia elementów instalacji (mm, układ osi 1/A): maszynownia 1.14, piony, rozdzielacze,
punkty koordynacyjne z elektryki rev2. Jedno źródło dla rzutów, T-01 i schematów."""

# maszynownia 1.14 (obrysy x1, y1, x2, y2 na rzucie; h = wysokość [mm]) — patrz T-01
EQUIP = {
    "PC": dict(r=(2960.0, -7620.0, 3580.0, -7020.0), h=1500, opis="Pompa ciepła solanka–woda 12 kW (NIBE S1155-12 lub równoważna), 600 × 620 × 1500, front na zachód"),
    "ZAS": dict(c=(3225.0, -8445.0), d=700.0, h=1950, opis="Zasobnik CWU 400 l, wężownica PC ≥ 4,0 m², Ø ≤ 700 z izolacją, h ≤ 1950, anoda tytanowa"),
    "BUF": dict(c=(3355.0, -7850.0), d=450.0, h=1000, opis="Bufor/sprzęgło 100 l, 4 króćce, izolacja paroszczelna (praca chłodnicza), na ścianie wsch. h 900–1900"),
    "PCS": dict(r=(2980.0, -7070.0, 3560.0, -7020.0), h=0, opis="Moduł chłodzenia pasywnego nad PC, h 1650–2250"),
    "NW-CO": dict(c=(3470.0, -8960.0), d=0.0, h=0, opis=""),
    "CO01": dict(r=(2125.0, -7130.0, 2675.0, -7020.0), h=0, opis="Rozdzielacz CO01 6 obw. w szafce natynkowej 550 × 700 × 110, h 350–1050"),
    "ZM": dict(r=(1730.0, -7530.0, 2060.0, -7030.0), h=1100, opis="Zmiękczacz wody (kolumnowy) 330 × 500 × 1100"),
    "SOL": dict(r=(1380.0, -9420.0, 1980.0, -9220.0), h=0, opis="Kolektor sond SOL 3 obw., h 350–900"),
    "WODA": dict(r=(2330.0, -9400.0, 2480.0, -8840.0), h=0, opis="Zestaw wodomierzowy (pionowy) h 250–1500"),
}
# pion instalacyjny S1 (narożnik płd.-wsch. spiżarni 1.13 / hol 2.01): CO03 zas./pow., ZW, CWU, CYR
PION_S1 = dict(xy=(5450.0, -8730.0), box=(5300.0, -8860.0, 5650.0, -8600.0))
# wyjście przewodów z 1.14 do 1.13 (przejście przez ścianę wsch. niszy)
EXIT_114 = (3650.0, -8700.0)
# rozdzielacze (środek) — jak w podlogowka.MANIFOLD
MANIFOLDS = {"CO01": (2400.0, -7120.0), "CO02": (13540.0, -6750.0), "CO03": (9160.0, -12100.0)}
CABINETS = {  # obrysy szafek (x1, y1, x2, y2), kierunek frontu
    "CO01": ((2125.0, -7130.0, 2675.0, -7020.0), "S"),
    "CO02": ((13530.0, -7280.0, 13640.0, -6220.0), "W"),
    "CO03": ((9150.0, -12650.0, 9260.0, -11550.0), "W"),
}
# termostaty (z elektryki rev2 — położenia orientacyjne do koordynacji)
TS = {
    "TS01": (11245.0, -5230.0), "TS02": (15080.0, -9570.0), "TS03": (13580.0, -6600.0), "TS04": (15100.0, -7040.0),
    "TS05": (15630.0, -10150.0), "TS06": (15450.0, -11510.0), "TS07": (12360.0, -9740.0), "TS08": (13410.0, -13850.0),
    "TS09": (11505.0, -10300.0), "TS10": (6160.0, -8990.0), "TS11": (6500.0, -10800.0), "TS12": (4944.0, -8212.0),
    "TS13": (10851.0, -8170.0), "TS14": (13449.0, -7797.0), "TS15": (13884.0, -10288.0), "TS16": (11673.0, -11241.0),
    "TS17": (1100.0, -6400.0),
}

# przejścia przewodów przez ściany (tuleje) — dopuszczone w trasowaniu poza otworami drzwiowymi
PASSAGES = {
    0: [(3520.0, -8790.0, 3820.0, -8610.0),      # 1.14 (nisza) -> 1.13: c.o., woda, do pionu S1 i dalej na wschód
        (5330.0, -8990.0, 5650.0, -8820.0),      # 1.13 -> 1.10 (pod pionem S1)
        ],
    1: [],
}
