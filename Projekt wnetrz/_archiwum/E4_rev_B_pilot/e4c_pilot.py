# -*- coding: utf-8 -*-
"""E4 rev. B — oświetlenie strefy dziennej (1.11 kuchnia, 1.10 jadalnia, 1.09 salon) zaprojektowane od mebli.
Zasada: każda oprawa leży na osi wyprowadzonej z mebla/strefy pracy (podana w `why`); nawiewy, głośniki i czujki
włączone w te same osie (koordynacja sufitu). Obliczenia punkt po punkcie (rozsył cos^m z kąta połówkowego, linie LED
jako szereg źródeł) + składowa odbita metodą sfery całkującej dla każdego pomieszczenia osobno (zachowawczo)."""
import math

import numpy as np
from shapely.geometry import Point, box

import src

H = 2800.0          # spód stropu parteru (beton, puszki wtapiane)
MF = 0.8            # współczynnik utrzymania
RHO = 0.5           # średni współczynnik odbicia (wieczór: szkło za zasłoną)
WALL = dict(k_w=2660, k_n=-8980, stair=-9578, j_s=-13340, s_w=9280, s_e=13460, s_s=-17300, s_n=-12580)

# ---------------------------------------------------------------- osie (mm) i ich pochodzenie
AX = {
    "blat": (3000, "34 cm od lica ściany zach. (2,66) = nad przednią połową blatu 62 cm: dłonie i głowa nie rzucają cienia na blat"),
    "zlew": (-11207, "oś zlewu (blok K05 −10,86…−11,56)"),
    "kom": (-10070, "środek pasa między krawędzią biegu (−9,58) a linią krzeseł (−10,56): oś komunikacji kuchnia–jadalnia–schody"),
    "pol": (5058, "oś podłużna półwyspu (4,56…5,56)"),
    "stol_x": (7950, "środek stołu 200 × 100"), "stol_y": (-11530, "środek stołu"),
    "tv": (-15060, "oś ekranu TV = oś szafki RTV (−13,83…−16,28) i stolika kawowego"),
    "stolik": (11250, "środek stolika kawowego (10,90…11,60)"),
    "przedtv": (12300, "połowa odstępu stolik (11,60) – front szafki RTV (13,00)"),
    "przejscie": (3910, "środek przejścia 1,30 m między blatem (3,26) a półwyspem (4,56)"),
}
# ---------------------------------------------------------------- oprawy
# kind: DL downlight | SP spot kierunkowy | PEN lampa wisząca liniowa | LED profil LED (pośredni) | STEP
LUM = [
    dict(id="Ku1d", room="1.11", kind="DL", xy=(3000, -9607), lm=900, beam=36, cct="3000 K", cri="≥ 95, R9 > 50", ctrl="IO1.DO01 (Ku1)", rev2="nowa (4. oprawa linii blatu)",
         why="Linia blatu x 3,00; rytm 0,80 m od osi zlewu — nad narożnikiem roboczym przy słupkach"),
    dict(id="Ku1c", room="1.11", kind="DL", xy=(3000, -10407), lm=900, beam=36, cct="3000 K", cri="≥ 95, R9 > 50", ctrl="IO1.DO01 (Ku1)", rev2="przesunięta 0,12 m (rytm)",
         why="Linia blatu; nad kącikiem kawowym"),
    dict(id="Ku1b", room="1.11", kind="DL", xy=(3000, -11207), lm=900, beam=36, cct="3000 K", cri="≥ 95, R9 > 50", ctrl="IO1.DO01 (Ku1)", rev2="przesunięta 0,06 m (oś zlewu)",
         why="Linia blatu; dokładnie w osi zlewu (oś odniesienia rytmu)"),
    dict(id="Ku1a", room="1.11", kind="DL", xy=(3000, -12007), lm=900, beam=36, cct="3000 K", cri="≥ 95, R9 > 50", ctrl="IO1.DO01 (Ku1)", rev2="przesunięta 0,53 m — w rev2 nad kominem okapu",
         why="Linia blatu; nad strefą przygotowania (zmywarka), 0,55 m od osi okapu — płyta ma światło okapu"),
    dict(id="Ku2", room="1.11", kind="PEN", xy=((5058, -11180), (5058, -12780)), z=1710, lm=2600, up=0, m=1.2, cct="3000 K", cri="≥ 90", ctrl="IO1.DO02 (Ku2)", rev2="bez zmian (Δ 1 cm)",
         why="Lampa liniowa 160 cm w osi półwyspu, środek w połowie długości (−11,98), po 0,40 m od końców; spód 80 cm nad blatem (+1,71)"),
    dict(id="Ku3", room="1.11", kind="LED", xy=[((3261, -9700), (3261, -13150)), ((4558, -10800), (4558, -13150))], lmm=300, cct="2700 K", cri="≥ 90",
         ctrl="PWM1.CH4-5 (A)", rev2="zmiana: cokół zamiast podszafkowej (brak szafek wiszących)",
         why="LED w cokole ciągu zach. i półwyspu od strony przejścia — światło nocne, podświetlona posadzka przejścia"),
    dict(id="Ku4a", room="1.11", kind="DL", xy=(4200, -10070), lm=800, beam=60, cct="3000 K", cri="≥ 90", ctrl="nowy DIM z rezerwy R-AUT (oś komunikacji)", rev2="nowa",
         why="Oś komunikacji y −10,07, rytm 1,50 m; 0,46 m przed frontami piekarnika i lodówki; w jednej linii z wywiewem 1.11 (x 4,20)"),
    dict(id="Ku4b", room="1.11", kind="DL", xy=(5700, -10070), lm=800, beam=60, cct="3000 K", cri="≥ 90", ctrl="jw.", rev2="nowa",
         why="Oś komunikacji, rytm 1,50 m — przy wejściu z płn. i końcu półwyspu"),
    dict(id="J1", room="1.10", kind="PEN", xy=((7200, -11530), (8700, -11530)), z=1500, lm=1500, up=700, m=2.0, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95",
         ctrl="DIM2.O1 (J1)", rev2="przesunięta 4,6 cm do środka stołu",
         why="Lampa liniowa 150 cm w środku stołu, końce w osiach skrajnych krzeseł (7,20 / 8,70); spód 75 cm nad blatem (+1,50); 30 % w górę na sufit"),
    dict(id="J2", room="1.10", kind="STEP", xy=((5900, -9078), (9800, -9078)), lmm=120, cct="2700 K", cri="≥ 90", ctrl="PWM1.CH1-2 (C)", rev2="bez zmian",
         why="LED pod noskami 15 stopni (rev2)"),
    dict(id="J3", room="1.10", kind="LED", xy=[((5600, -13190), (8780, -13190))], lmm=600, cct="2700 K", cri="≥ 90", ctrl="PWM1.CH3 (A)", rev2="długość 4 → 3,2 m; 2700 K zamiast 3000 K",
         why="LED w pasie GK z karniszem (D1) nad przeszkleniem HS: świecąca zasłona — brak efektu czarnego lustra"),
    dict(id="J4a", room="1.10", kind="DL", xy=(7200, -10070), lm=800, beam=60, cct="3000 K", cri="≥ 90", ctrl="nowy DIM (oś komunikacji, z Ku4)", rev2="nowa",
         why="Oś komunikacji; x = oś krzesła zach. (7,20) — symetrycznie do osi stołu"),
    dict(id="J4b", room="1.10", kind="DL", xy=(8700, -10070), lm=800, beam=60, cct="3000 K", cri="≥ 90", ctrl="jw.", rev2="nowa",
         why="Oś komunikacji; x = oś krzesła wsch. (8,70); między J4a i J4b nawiew 1.10 w osi stołu"),
    dict(id="J4c", room="1.10", kind="DL", xy=(10200, -10070), lm=800, beam=60, cct="3000 K", cri="≥ 90", ctrl="jw.", rev2="nowa",
         why="Oś komunikacji, rytm 1,50 m — 0,32 m za pierwszym stopniem: oświetla wejście na schody"),
    dict(id="J4d", room="1.10", kind="DL", xy=(10945, -12305), lm=800, beam=60, cct="3000 K", cri="≥ 90", ctrl="jw.", rev2="nowa",
         why="Przejście jadalnia–salon: x = środek między końcem stołu rozłożonego (10,35) a ścianą WC (11,54); y = połowa między krawędzią stołu (−12,03) a linią salonu (−12,58)"),
    dict(id="S1a", room="1.09", kind="DL", xy=(11250, -15060), lm=600, beam=24, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ctrl="DIM1.O1 (S1)",
         rev2="przesunięta 1,4 m — w rev2 nad oparciem sofy", why="Nad środkiem stolika kawowego, na osi TV; 0,9 m od głów na szezlongu"),
    dict(id="S1b", room="1.09", kind="SP", xy=(12490, -12900), aim=(12490, -12613, 1100), lm=500, beam=20, cct="2700 K", cri="≥ 95", ctrl="DIM1.O1 (S1)",
         rev2="przesunięta 3,4 m — w rev2 nad szezlongiem", why="Oś kominka (11,52…13,46); 0,29 m od lica — światło ślizgowe na okładzinie"),
    dict(id="S2a", room="1.09", kind="DL", xy=(12300, -13760), lm=900, beam=36, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ctrl="DIM1.O2 (S2)",
         rev2="rev2: 1 punkt S2 → para", why="x: połowa odstępu stolik–szafka RTV; y: oś TV + 1,30 = linia boku szafki RTV; 0,62 m od głowy w fotelu"),
    dict(id="S2b", room="1.09", kind="DL", xy=(12300, -16360), lm=900, beam=36, cct="2700 → 1800 K (dim-to-warm)", cri="≥ 95", ctrl="DIM1.O2 (S2)",
         rev2="nowa (para S2)", why="Symetrycznie: oś TV − 1,30 = linia drugiego boku szafki"),
    dict(id="S3a", room="1.09", kind="LED", xy=[((9380, -13250), (9380, -17000))], lmm=700, cct="1800–4000 K (CCT)", cri="≥ 90", ctrl="PWM2.CH1-2 (C)",
         rev2="S3 ≈6 m → 2 sekcje 3,75 + 4,2 m", why="Szczelina wall-grazing przy ścianie zach. nad sofą (D1-W): światło na ścianie za siedzącymi, nie na głowach"),
    dict(id="S3b", room="1.09", kind="LED", xy=[((9280, -17150), (13460, -17150))], lmm=700, cct="1800–4000 K (CCT)", cri="≥ 90", ctrl="2 kanały z rezerwy PWM2 (WE)",
         rev2="osobna sekcja (scena Film)", why="LED w pasie GK z karniszem nad przeszkleniem płd. (D1): świecąca zasłona wieczorem"),
    dict(id="S4", room="1.09", kind="LED", xy=[((13420, -14400), (13420, -15720))], lmm=300, cct="CCT (Film: 6500 K 10 %)", cri="≥ 90", ctrl="PWM2.CH3 (C)",
         rev2="zmiana: za ekranem zamiast pionu w narożu", why="Podświetlenie tła za ekranem (bias light) — zmniejsza kontrast i zmęczenie oczu przy filmie"),
]
# ---------------------------------------------------------------- urządzenia sufitowe innych branż (koordynacja)
DEV = [  # id, rodzaj, było, jest, uzasadnienie, rejestr
    ("W-1.11", "wywiew", (4200, -10800), (4200, -10800), "bez zmian — w linii Ku4a (x 4,20)", "—"),
    ("N-1.10", "nawiew", (8300, -11300), (7950, -10070), "był nad stołem, 0,23 m od lampy J1 (strumień na biesiadników i ruch lampy); → oś stołu na osi komunikacji, między J4a i J4b", "WS"),
    ("N-1.09", "nawiew", (10200, -15500), (12300, -15060), "był nad siedziskiem sofy (przeciąg na głowy); → oś TV między S2a i S2b", "WS"),
    ("AU01", "głośnik", (3710, -10350), (3910, -11207), "para stereo w osi przejścia, w rzędach opraw Ku1b / Ku1a (−11,21 / −12,01)", "WE"),
    ("AU02", "głośnik", (3910, -12560), (3910, -12007), "jw.", "WE"),
    ("DET04", "czujka ciepła", (4410, -10200), (4950, -10070), "≥ 0,5 m od opraw, na osi komunikacji między Ku4a i Ku4b; 2,2 m od płyty (≥ 1,5 m)", "WE"),
    ("DET06", "czujka dymu+CO", (11600, -13690), (11600, -13690), "bez zmian (≥ 0,7 m od opraw)", "—"),
    ("AP01", "Wi-Fi", (10640, -11100), (10640, -11100), "bez zmian", "—"),
    ("ZB01", "Zigbee", (11080, -11100), (11080, -11100), "bez zmian", "—"),
    ("MW5", "czujnik obecności", (10870, -9490), (10870, -9490), "bez zmian", "—"),
]
BEAM01 = (9140, -13440, 13780, -13200)   # Poz-0.1 — strefa bez puszek wtapianych
ROOMS = ("1.11", "1.10", "1.09")


def _m(beam):
    return math.log(0.5) / math.log(math.cos(math.radians(beam / 2)))


def sources(l, dim=1.0):
    """Źródła punktowe (x, y, z, I0, m, oś) — oś: wektor kierunku maksimum (domyślnie w dół)."""
    k = l["kind"]
    if k == "DL":
        m = _m(l["beam"])
        return [(l["xy"][0], l["xy"][1], H, dim * l["lm"] * (m + 1) / (2 * math.pi), m, (0, 0, -1))]
    if k == "SP":
        m = _m(l["beam"])
        ax = np.array(l["aim"]) - np.array([l["xy"][0], l["xy"][1], H])
        ax = tuple(ax / np.linalg.norm(ax))
        return [(l["xy"][0], l["xy"][1], H, dim * l["lm"] * (m + 1) / (2 * math.pi), m, ax)]
    if k == "PEN":
        (x1, y1), (x2, y2) = l["xy"]
        n = 12
        I0 = dim * l["lm"] * (l["m"] + 1) / (2 * math.pi) / n
        return [(x1 + (x2 - x1) * (i + 0.5) / n, y1 + (y2 - y1) * (i + 0.5) / n, l["z"], I0, l["m"], (0, 0, -1)) for i in range(n)]
    return []


def flux(l):
    if l["kind"] in ("LED", "STEP"):
        segs = l["xy"] if l["kind"] == "LED" else [l["xy"]]
        return sum(math.dist(a, b) for a, b in segs) / 1000 * l["lmm"]
    return l["lm"] + l.get("up", 0)


def room_of(l):
    return l["room"]


def indirect(levels):
    """Składowa odbita w każdym pomieszczeniu osobno: E = MF·ρ·Φ / (A_pow·(1−ρ)). Linie LED w szczelinach ×0,7 (straty)."""
    out = {}
    polys = src.room_polys(0)
    for r in ROOMS:
        p = polys[r]
        A = p.area / 1e6
        As = 2 * A + p.length / 1000 * H / 1000
        phi = sum(flux(l) * levels.get(l["id"], 1.0) * (0.7 if l["kind"] in ("LED", "STEP") else 1.0) for l in LUM if l["room"] == r)
        out[r] = MF * RHO * phi / (As * (1 - RHO))
    return out


def e_h(X, Y, z, levels):
    """Natężenie poziome bezpośrednie na wysokości z (mm)."""
    E = np.zeros_like(X, dtype=float)
    for l in LUM:
        dim = levels.get(l["id"], 1.0)
        if dim <= 0:
            continue
        for x, y, zs, I0, m, ax in sources(l, dim):
            h = (zs - z) / 1000.0
            if h <= 0:
                continue
            dx, dy = (X - x) / 1000.0, (Y - y) / 1000.0
            d2 = dx * dx + dy * dy + h * h
            d = np.sqrt(d2)
            cosg = (dx * ax[0] + dy * ax[1] - h * ax[2]) / d          # kąt do osi oprawy
            cosi = h / d                                               # kąt padania na poziomą płaszczyznę
            E += MF * I0 * np.clip(cosg, 0, None) ** m * cosi / d2
    return E


def e_cyl(x0, y0, z0, levels):
    """Natężenie cylindryczne w punkcie (modelowanie twarzy) — bezpośrednie + odbite."""
    E = 0.0
    for l in LUM:
        dim = levels.get(l["id"], 1.0)
        for x, y, zs, I0, m, ax in sources(l, dim):
            h = (zs - z0) / 1000.0
            if h <= 0:
                continue
            dx, dy = (x0 - x) / 1000.0, (y0 - y) / 1000.0
            d2 = dx * dx + dy * dy + h * h
            d = math.sqrt(d2)
            cosg = (dx * ax[0] + dy * ax[1] - h * ax[2]) / d
            sin_e = math.sqrt(dx * dx + dy * dy) / d
            E += MF * I0 * max(cosg, 0) ** m * sin_e / (math.pi * d2)
    return E


ZONES = [  # nazwa, pom., prostokąt, z [mm], Em cel, U0 cel
    ("Blat ciągu zach. (bez płyty)", "1.11", (2660, -12300, 3261, -9640), 910, 500, 0.6),
    ("Półwysep", "1.11", (4558, -13180, 5558, -10780), 910, 300, 0.4),
    ("Stół 200 × 100", "1.10", (6950, -12030, 8950, -11030), 750, 200, 0.4),
    ("Oś komunikacji — posadzka", "1.10", (3300, -10550, 10350, -9600), 0, 100, 0.4),
    ("Stolik kawowy", "1.09", (10900, -15600, 11600, -14400), 400, 200, 0.4),
    ("Przed TV — posadzka", "1.09", (11600, -16300, 12995, -13800), 0, 100, 0.4),
]
SCENES = {
    "Pełne (Goście / sprzątanie)": {},
    "Gotowanie": {"Ku1a": 1, "Ku1b": 1, "Ku1c": 1, "Ku1d": 1, "Ku2": 1, "Ku4a": .6, "Ku4b": .6, "J4a": .6, "J4b": .6, "J4c": .6, "J4d": .6, "J1": .3, "J3": .4, "S1a": 0, "S1b": 0,
                  "S2a": 0, "S2b": 0, "S3a": .3, "S3b": .3, "S4": 0, "Ku3": 0, "J2": .3},
    "Kolacja": {"Ku1a": 0, "Ku1b": 0, "Ku1c": 0, "Ku1d": 0, "Ku2": .2, "Ku3": .3, "Ku4a": 0, "Ku4b": 0, "J4a": 0, "J4b": 0, "J4c": 0, "J4d": 0, "J1": .6, "J3": .4,
                "S1a": .3, "S1b": .4, "S2a": 0, "S2b": 0, "S3a": .4, "S3b": .4, "S4": 0, "J2": .3},
    "Film": {k: 0 for k in ("Ku1a", "Ku1b", "Ku1c", "Ku1d", "Ku2", "Ku4a", "Ku4b", "J4a", "J4b", "J4c", "J4d", "J1", "J3", "S1a", "S1b", "S2a", "S2b", "S3a")} |
            {"S3b": .1, "S4": .1, "Ku3": .1, "J2": .1},
}


def grid(step=100.0):
    polys = src.room_polys(0)
    zone = polys["1.11"].union(polys["1.10"]).union(polys["1.09"])
    xs, ys = np.arange(2600, 13500, step), np.arange(-17450, -8550, step)
    X, Y = np.meshgrid(xs, ys)
    roomgrid = np.full(X.shape, "", dtype=object)
    for r in ROOMS:
        p = polys[r]
        roomgrid[np.vectorize(lambda x, y: p.contains(Point(x, y)))(X, Y)] = r
    return X, Y, roomgrid, zone


def calc(levels, G=None, z=750):
    X, Y, RG, zone = G or grid()
    ind = indirect(levels)
    E = e_h(X, Y, z, levels) + np.vectorize(lambda r: ind.get(r, np.nan))(RG).astype(float)
    E[RG == ""] = np.nan
    return E, ind


SC_T = {  # cele stref w scenach (Em, U0); brak = strefa nieaktywna w scenie (wynik informacyjny)
    "Pełne (Goście / sprzątanie)": {z[0]: (z[4], z[5]) for z in ZONES},
    "Gotowanie": {"Blat ciągu zach. (bez płyty)": (500, 0.6), "Półwysep": (300, 0.4), "Oś komunikacji — posadzka": (100, 0.4)},
    "Kolacja": {"Stół 200 × 100": (150, 0.3), "Oś komunikacji — posadzka": (20, 0.3), "Stolik kawowy": (50, 0.3)},
    "Film": {},
}


def zone_stats(levels, scene=None):
    ind = indirect(levels)
    out = []
    tg = SC_T.get(scene, {z[0]: (z[4], z[5]) for z in ZONES})
    for name, room, rc, z, _Et, _U0t in ZONES:
        Et, U0t = tg.get(name, (None, None))
        xs, ys = np.arange(rc[0] + 50, rc[2], 100.0), np.arange(rc[1] + 50, rc[3], 100.0)
        X, Y = np.meshgrid(xs, ys)
        E = e_h(X, Y, z, levels) + ind[room]
        Em, Emin = float(E.mean()), float(E.min())
        out.append(dict(name=name, room=room, z=z, Em=round(Em), Emin=round(Emin), U0=round(Emin / Em, 2) if Em > 0 else 1.0, Et=Et, U0t=U0t,
                        ok=None if Et is None else (Em >= Et * 0.97 and Emin / Em >= U0t - 0.005)))
    return out


def room_avg(levels, G):
    E, ind = calc(levels, G)
    X, Y, RG, zone = G
    return {r: round(float(np.nanmean(E[RG == r]))) for r in ROOMS}, ind


CHAIRS = [(7200, -10700), (7950, -10700), (8700, -10700), (7200, -12360), (7950, -12360), (8700, -12360)]


def tv_reflection():
    """Odbicie w ekranie (płaszczyzna x 13,46; ekran 65″: y −14,34…−15,78, z 0,62…1,42) widziane z miejsc na sofie/szezlongu.
    Zwraca: dla każdego miejsca zakres wysokości ściany zach. (x 9,28) widocznej w ekranie i listę opraw sufitowych widocznych w ekranie."""
    xs, scr = 13460.0, (-15780.0, -14340.0, 620.0, 1420.0)
    eyes = [("sofa — środek", (9930, -15060, 1100)), ("sofa — płn.", (9930, -14100, 1100)), ("szezlong", (10700, -16100, 1100))]
    res = []
    for nm, (ex, ey, ez) in eyes:
        # obraz lustrzany oka; promienie z oka przez krawędzie ekranu → ściana zach.
        zs = []
        for zz in (scr[2], scr[3]):
            t = (xs - ex)
            slope = (zz - ez) / t
            zs.append(zz + slope * (xs - WALL["s_w"]))
        vis = []
        for l in LUM:
            if l["room"] != "1.09" or l["kind"] not in ("DL", "SP"):
                continue
            lx, ly = l["xy"]
            mx = 2 * xs - lx                       # obraz oprawy za ekranem
            k = (xs - ex) / (mx - ex)
            py, pz = ey + (ly - ey) * k, ez + (H - ez) * k
            if scr[0] <= py <= scr[1] and scr[2] <= pz <= scr[3]:
                vis.append(l["id"])
        res.append((nm, round(max(0, min(zs))), round(max(zs)), vis))
    return res


def checks():
    errs = []
    pts = [(l["id"], l["xy"]) for l in LUM if l["kind"] in ("DL", "SP")]
    dev = [(d[0], d[1], d[3]) for d in DEV]
    for i, xy in pts:
        for did, kind, dxy in dev:
            dmin = 400 if kind in ("nawiew", "wywiew") else (500 if kind.startswith("czujka") else 300)
            if math.dist(xy, dxy) < dmin:
                errs.append((i, f"{math.dist(xy, dxy):.0f} mm od {did} ({kind}), wymagane ≥ {dmin}"))
        if box(*BEAM01).buffer(100).contains(Point(xy)):
            errs.append((i, "w strefie belki Poz-0.1 (zakaz puszek)"))
    for l in LUM:     # bez opraw nad głowami: sofa/szezlong, krzesła, fotel, hokery
        if l["kind"] not in ("DL", "SP"):
            continue
        heads = [(9930, y) for y in range(-16400, -13700, 300)] + [(10700, -16100)] + CHAIRS + [(12500, -14350)] + [(5820, y) for y in (-11166, -11828, -12503)]
        for hx, hy in heads:
            if math.dist(l["xy"], (hx, hy)) < 600:
                errs.append((l["id"], f"{math.dist(l['xy'], (hx, hy)):.0f} mm od głowy siedzącego ({hx}; {hy})"))
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            if math.dist(pts[a][1], pts[b][1]) < 500:
                errs.append((pts[a][0], f"{math.dist(pts[a][1], pts[b][1]):.0f} mm od {pts[b][0]}"))
    return errs


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("kontrole:", checks())
    for sc, lv in SCENES.items():
        print("==", sc, {k: round(v) for k, v in indirect(lv).items()})
        for s in zone_stats(lv, sc):
            print(f"   {s['name']:<32} Em {s['Em']:>5}  Emin {s['Emin']:>5}  U0 {s['U0']:.2f}  cel {s['Et']}/{s['U0t']}  {'—' if s['ok'] is None else ('OK' if s['ok'] else '!!')}")
        print("   Ecyl przy stole:", [round(e_cyl(x, y, 1200, lv) + indirect(lv)["1.10"]) for x, y in CHAIRS])
    G = grid()
    print("średnie pomieszczeń (0,75 m):", room_avg({}, G))
    print("odbicia TV:", tv_reflection())
