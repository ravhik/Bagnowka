# -*- coding: utf-8 -*-
"""Bramka 3 gabinetu 1.04 — instalacje elektryczne, Smart Home i sanitarne (2026-12-20, po akceptacji rev. 4 przez inwestora).
Jedno źródło danych i obliczeń dla arkuszy IE-1.04, IE-1.04_02, IS-1.04 (cad_gabinet_inst.py), konfiguracji ESPHome (gab_esphome.py),
wpisów bazy domu (polecenie --zapisz-baze) i testu Srodowisko/testy/test_gab_instalacje.py.

Geometria pokoju, ramki osprzętu i punkty — gab_dane.py. Metoda obliczeń podłogówki — PN-EN 1264-2 jak w PW IS (podlogowka.py, tylko
odczyt). Wartości bez karty producenta są oznaczone jako założenie. Układ osi 1/A, mm.

Zmiany względem PW IS i PW rev2 (rejestr P-176…P-181):
  • rozdzielacz CO02 stoi po zach. stronie pralni (od wersji W4), a SW11 jest nośna — pętle wchodzą do pokoju progiem D-1.04, a nie przez SW11;
    przez podłogę gabinetu nie idą już cudze pętle (1.05–1.08);
  • podłogówka omija witrynę i komodę (zabudowa stała do podłogi), obejmuje kanapę i dywan ze zmniejszoną mocą;
  • nawiew N-1.04 przed oknem O4; kanały 2 × 51 × 132 w warstwie styropianu nad stropem;
  • nowy obwód RPral-Q17 drukarki 3D z przekaźnikiem K-3D odcinanym przez SATEL (L0);
  • LED witryny G5 na RPral/PWM2.CH8 (wolny w bazie punktów i w elektryka_sh.yaml).
Uruchomienie: gab_instalacje.py [--zapisz-baze]."""
import json
import math
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True                        # nie zapisywać __pycache__ w 00_Wejscie
from shapely.geometry import LineString, Polygon, box  # noqa: E402

TU = Path(__file__).resolve().parent
ROOT = TU.parents[2]
sys.path.insert(0, str(TU))
sys.path.insert(0, str(ROOT / "00_Wejscie" / "Projekt sanitarny" / "_generator"))
import gab_dane as D  # noqa: E402
import podlogowka as PW  # noqa: E402  — PW IS, tylko odczyt (K_H, dth, dp_pipe)

# ============================================================ położenia wspólne — z modelu domu (pralnia 1.03 jest jeszcze zmieniana; trasy przeliczają się same)
def _box_bud(nazwa):
    """Prostopadłościan [x0, y0, z0, x1, y1, z1] urządzenia z budynek.yaml (instalacje)."""
    t = (ROOT / "01_Baza_Domu" / "budynek.yaml").read_text(encoding="utf-8")
    return [int(v) for v in re.search(rf"^\s+{nazwa}:\s*\{{klasa.*?box: \[([^\]]+)\]", t, re.M)[1].split(",")]


BOX_RPRAL, BOX_CO02 = _box_bud("RPral"), _box_bud("CO02")
RPRAL = (round((BOX_RPRAL[0] + BOX_RPRAL[3]) / 2), round((BOX_RPRAL[1] + BOX_RPRAL[4]) / 2), BOX_RPRAL[5])      # środek w rzucie, góra szafy
CO02 = (BOX_CO02[3], round((BOX_CO02[1] + BOX_CO02[4]) / 2))          # front rozdzielacza, oś
LS02 = (round((BOX_CO02[0] + BOX_CO02[3]) / 2), CO02[1], 780)         # listwa LS02 w komorze CO02
YE, YSG = RPRAL[1], RPRAL[1] - 140                    # wiązki E0 / S0: wyjście z RPral, odstęp 140
RACK = (440, -9100, 1500)
SATEL = (730, -7760, 1600)
Z_STROP = 3000                                        # wierzch płyty (sufit +2,80, płyta 20 cm)

# ============================================================ 1. OGRZEWANIE I CHŁODZENIE PODŁOGOWE
T = 100                                               # rozstaw rur
R_GIECIA = 80                                         # promień gięcia PE-Xa 16×2: 5 × d
Y_PROG = (D.DRZWI[2] - 0, -7609, -7369)               # grubość SW12 w progu D-1.04 (rury w osłonie)
YP = -5569                                            # granica pętli N / S (równe pola; w tej samej osi co oprawa G1)
# obszary rur: obrys osi rur skrajnych (70–100 od lica ścian, 85 przed frontem komody i witryny); PN-EN 1264-4: ≥ 50 od przegród
P_N = Polygon([(14450, YP + 50), (14450, D.YN - 100), (D.XE - 100, D.YN - 100), (D.XE - 100, YP + 50)])
P_S = Polygon([(14320, D.YS + 70), (14320, -6724), (14650, -6724), (14650, YP - 50), (D.XE - 100, YP - 50), (D.XE - 100, D.YS + 70)])   # 70 od SW12 — zawrót R 80 przy wejściu
WEJ_N = [(14170, -7700), (14170, -6574), (14500, -6574)]          # oś pary rur pętli N od progu do ślimaka (ogrzewa róg za drzwiami)
WEJ_S = [(14370, -7700)]
# dojścia w posadzce 1.02 i 1.03 do CO02 (oś pary) — propozycja, do potwierdzenia razem z pralnią 1.03
DOJ_N = [(14170, -7700), (14170, -8760), (13380, -8760), (13380, CO02[1] + 100), (CO02[0], CO02[1] + 100)]
DOJ_S = [(14370, -7700), (14370, -8960), (13180, -8960), (13180, CO02[1] - 100), (CO02[0], CO02[1] - 100)]


def _ring(poly):
    """Wierzchołki obrysu prostokątnego zgodnie z ruchem wskazówek zegara od narożnika płd.-zach. (start na północ)."""
    c = list(Polygon(poly.exterior).simplify(0.5).exterior.coords)[:-1]
    if Polygon(c).exterior.is_ccw:
        c = c[::-1]
    y0 = min(p[1] for p in c)
    i = min(range(len(c)), key=lambda k: (abs(c[k][1] - y0) > 1, c[k][0]))
    return c[i:] + c[:i]


def slimak(obrys, wejscie):
    """Oś pary rur (zasilanie + powrót) ślimaka: spirala o skoku 2T do środka. Rury leżą w odległości T/2 po obu stronach osi."""
    ringi, k = [], 0
    while True:
        g = obrys.buffer(-(T / 2 + 2 * T * k), join_style=2)
        if g.is_empty or g.geom_type != "Polygon" or min(g.bounds[2] - g.bounds[0], g.bounds[3] - g.bounds[1]) < T:
            break
        ringi.append(_ring(g))
        k += 1
    sc = list(wejscie)
    for i, r in enumerate(ringi):
        pts = r[1:] if i == 0 else [(r[0][0], ringi[i - 1][-1][1])] + r[1:]      # ostatnią krawędzią poprzedniego ringu do osi następnego
        sc += pts
    r = ringi[-1]
    x0, y0, x1, y1 = Polygon(r).bounds
    if y1 - y0 >= 4 * T - 20:                                                     # środek: odcinek po osi, gdy zostaje pas ≥ 4T
        ym = (y0 + y1) / 2
        sc += [(x0 + 2 * T, y0), (x0 + 2 * T, ym), (x1 - 2 * T, ym)]
    else:
        sc += [(x0 + T + R_GIECIA, y0)]
    out = [sc[0]]
    for p in sc[1:]:                                                              # bez punktów zdublowanych i współliniowych
        if math.dist(p, out[-1]) > 1:
            if len(out) > 1 and abs((out[-1][0] - out[-2][0]) * (p[1] - out[-1][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-1][0])) < 1:
                out[-1] = p
            else:
                out.append(p)
    return out


def zaokraglij(pts, R=R_GIECIA, n=6):
    """Łamana prostokątna z łukami R w narożach (promień zmniejszony, gdy odcinek jest krótki)."""
    out = [pts[0]]
    for a, b, c in zip(pts[:-2], pts[1:-1], pts[2:]):
        d1, d2 = math.dist(a, b), math.dist(b, c)
        r = min(R, d1 / 2, d2 / 2)
        u, v = ((a[0] - b[0]) / d1, (a[1] - b[1]) / d1), ((c[0] - b[0]) / d2, (c[1] - b[1]) / d2)
        p, q = (b[0] + u[0] * r, b[1] + u[1] * r), (b[0] + v[0] * r, b[1] + v[1] * r)
        s = (p[0] + v[0] * r, p[1] + v[1] * r)                                    # środek łuku (kąt prosty)
        a0, a1 = math.atan2(p[1] - s[1], p[0] - s[0]), math.atan2(q[1] - s[1], q[0] - s[0])
        da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(s[0] + r * math.cos(a0 + da * i / n), s[1] + r * math.sin(a0 + da * i / n)) for i in range(n + 1)]
    return out + [pts[-1]]


def rury(os_pary, od_rozdzielacza=True):
    """(zasilanie, powrót) — łamane z łukami R 80; zasilanie od strony ścian: lewa strona osi w kierunku do środka ślimaka
    (od_rozdzielacza=False — oś prowadzona od pokoju do CO02, strony zamienione)."""
    L, s = LineString(os_pary), T / 2 if od_rozdzielacza else -T / 2
    z = list(L.offset_curve(s, join_style=2).coords)
    p = list(L.offset_curve(-s, join_style=2).coords)
    return zaokraglij(z), zaokraglij(p)


def zawrot(os_pary):
    """Połączenie zasilania z powrotem w środku ślimaka: powrót odsunięty o 60 mm na odcinku 250 mm i łuk 180° o promieniu 80."""
    (xa, ya), (xb, yb) = os_pary[-2:]
    d = math.dist((xa, ya), (xb, yb))
    u = ((xb - xa) / d, (yb - ya) / d)
    n = (-u[1], u[0])                                                             # lewa strona — zasilanie
    q = lambda a, b: (xb + u[0] * a + n[0] * b, yb + u[1] * a + n[1] * b)
    luk = [q(R_GIECIA * math.sin(math.pi * i / 12), 50 - R_GIECIA + R_GIECIA * math.cos(math.pi * i / 12)) for i in range(13)]
    return luk + [q(-250, -50)]


def min_promien(pts):
    """Najmniejszy promień łuku łamanej prostokątnej przed zaokrągleniem: pół krótszego z odcinków między dwoma skrętami w tę samą stronę."""
    r = R_GIECIA
    for a, b, c, d in zip(pts[:-3], pts[1:-2], pts[2:-1], pts[3:]):
        k1 = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        k2 = (c[0] - b[0]) * (d[1] - c[1]) - (c[1] - b[1]) * (d[0] - c[0])
        if k1 * k2 > 0:
            r = min(r, math.dist(b, c) / 2)
    return r


def dl(pts):
    return sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])) / 1000


TV_, TI = PW.TV, 20.0                                 # zasilanie 36 °C przy θe −22 °C, pokój 20 °C (PW IS)
PHI = 557.5                                           # strata ciepła 1.04 wg OZC (PW IS)
THE = -22.0
R_PANEL, R_DYWAN = 0.10, 0.12                         # PW IS D10: panele z podkładem ≤ 0,10; dywan wełniany 12 mm — założenie
F_KANAPA = 0.5                                        # moc pod kanapą na nóżkach 90 mm (pojemnik DL) — założenie
DYW = box(15100, -6650, 17100, -5450)
SOF = box(D.SX0, D.SY0, D.SX1, D.SY1)
ZAB = box(D.XW, D.LY0, D.XW + D.WD, D.YN)             # komoda + witryna (na cokole do podłogi)
JASTR = dict(chudy=100, eps=200, jastrych=77, rura=16, panel=10, podklad=3)    # PB P1; jastrych 77 zamiast 70 — panel cieńszy od gresu (lico ±0,00)


def petle():
    """Dane pętli CO02.03 (N) i CO02.04 (S): geometria, długości, moc, przepływ, strata ciśnienia, nastawa."""
    out = []
    for pid, obr, wej, doj, nazwa in (("CO02.03", P_N, WEJ_N, DOJ_N, "N — biurko, okno O4, róg za drzwiami"), ("CO02.04", P_S, WEJ_S, DOJ_S, "S — kanapa / łóżko, wejście")):
        os_ = slimak(obr, wej)
        z, p = rury(os_)
        dz, dp = rury(doj, False)
        zw = zawrot(os_)
        p = [q for q in p[:-1]] + [zw[-1]]                                        # powrót kończy się 250 mm przed środkiem — dalej odsunięty
        L_pok = dl(z) + dl(p) + dl(zw)
        Lo = LineString(os_)
        R_min = min(min_promien(list(Lo.offset_curve(v, join_style=2).coords)) for v in (T / 2, -T / 2))
        L_doj = dl(dz) + dl(dp) + 2 * 0.8                                         # 0,8 m: podejście z posadzki do belki CO02
        pole = L_pok * T / 1000
        out.append(dict(id=pid, nazwa=nazwa, os=os_, zas=z, pow=p, zawrot=zw, R_min=R_min, doj_zas=dz, doj_pow=dp, L_pok=L_pok, L_doj=L_doj, L=L_pok + L_doj, A=pole, obrys=obr))
    return out


def moc(sigma=None, R_d=R_DYWAN, tv=TV_):
    """Moc podłogi 1.04 z uwzględnieniem dywanu i kanapy. Zwraca słownik: K, tr, q, nominalna, skuteczna, pokrycie, θe pełnego pokrycia."""
    P = petle()
    A = sum(p["A"] for p in P)
    K0, Kd = PW.K_H(T / 1000, R_PANEL), PW.K_H(T / 1000, min(0.15, R_PANEL)) * (1 / 10.8 + .045 / 1.2 + .15) / (1 / 10.8 + .045 / 1.2 + R_PANEL + R_d)
    if sigma is None:
        sigma = tv - PW.solve_tr(tv, TI, PHI / A / K0) if PHI / A / K0 < (tv - TI) * .999 else 5.0
        sigma = min(PW.SIG_MAX, max(PW.SIG_MIN, sigma))
    dt = PW.dth(tv, tv - sigma, TI)
    q, qd = K0 * dt, Kd * dt
    Ak = SOF.intersection(P_S.buffer(50, join_style=2)).area / 1e6
    Ad = DYW.difference(SOF).intersection(P_N.union(P_S).buffer(51, join_style=2)).area / 1e6
    nom = q * A
    skut = q * (A - Ak - Ad) + q * F_KANAPA * Ak + qd * Ad
    qc = 0.75 * K0 * (3.0 / math.log(8.0 / 5.0))                                  # chłodzenie 18/21 °C przy 26 °C (wzór PW IS)
    return dict(A=A, K=K0, Kd=Kd, sigma=sigma, tr=tv - sigma, dt=dt, q=q, qd=qd, A_kanapa=Ak, A_dywan=Ad, nominalna=nom, skuteczna=skut, pokrycie=skut / PHI,
                the_pelne=TI - (TI - THE) * skut / PHI, t_pusty=TI - max(0.0, PHI - skut) / (PHI / (TI - THE) + skut / dt), t_podl=TI + (q / 8.92) ** (1 / 1.1), qc=qc, Qc=qc * (A - Ak * (1 - F_KANAPA) - Ad * (1 - Kd / K0)))


def hydraulika(m=None):
    """Przepływy i straty pętli: moc rozdzielona wg pól, +8 % na straty w dół (PW IS), σ z moc()."""
    m = m or moc()
    P = petle()
    for p in P:
        p["Q"] = m["nominalna"] * p["A"] / m["A"]
        p["G"] = p["Q"] * 1.08 / (1.163 * m["sigma"])
        p["l_min"] = p["G"] / 60
        p["dp"] = PW.dp_pipe(p["G"], p["L"]) / 1000
        p["v"] = p["G"] / 3600 / 1000 / (math.pi * PW.PIPE_DI ** 2 / 4)
    return P


def zyski():
    """Zyski ciepła w upalny dzień pracy [W] — szacunek (założenia w opisie), do decyzji D16."""
    szklo = lambda w, h: (w - .22) * (h - .22)
    s3, s4 = szklo(.9, 2.3), szklo(1.1, 2.3)
    return [
        ("osoba przy biurku (ciepło jawne)", 75, "PN-EN ISO 7730, praca siedząca — założenie"),
        ("komputer, monitor 49″, stacja dokująca", 250, "średnia moc pracy — założenie"),
        ("laptop, router, ładowarki", 50, "założenie"),
        ("drukarka P1S w czasie druku (średnio)", 120, "założenie; zmierzyć licznikiem"),
        ("słońce przez O3 (wsch.), żaluzja opuszczona", round(s3 * 600 * .5 * .15), f"{s3:.2f} m² szyby, 600 W/m², g 0,5, żaluzja 0,15".replace(".", ",")),
        ("światło rozproszone przez O4 (płn.)", round(s4 * 120 * .5 * .3), f"{s4:.2f} m² szyby, 120 W/m², g 0,5, lamele uchylone 0,3".replace(".", ",")),
        ("powietrze nawiewane 60 m³/h, +30 °C na zewnątrz", round(60 * .34 * 4 * .15), "odzysk 85 % (PW IS)"),
    ]


# ============================================================ 2. WENTYLACJA
WENT = dict(id="N-1.04", xy=D.NAWIEW, q=60, rury=2, kanal=(51, 132), zawor=125,
            trasa=[(13030, -9100), (13030, -5570), (15150, -5570), D.NAWIEW], A_kan=0.0052)
DL_WENT_PWIS, WENT_PWIS = 16.5, (15600, -5600)        # baza domu: trasa 16,5 m do 15,60 / −5,60


def wentylacja():
    """Prędkości, CO2 w stanie ustalonym, przepływ pod drzwiami. Emisja CO2: praca siedząca 18 l/h, sen 13 l/h na osobę (założenie)."""
    q = WENT["q"]
    v = q / WENT["rury"] / 3600 / WENT["A_kan"]
    co2 = lambda l_h: 420 + l_h / (q * 1000) * 1e6
    tr = DL_WENT_PWIS - abs(WENT_PWIS[0] - WENT["xy"][0]) / 1000 + abs(WENT_PWIS[1] - WENT["xy"][1]) / 1000
    szcz = 0.80 * 0.015
    dz = (D.XE - D.XW) * (D.YN - D.YS) / 1e6
    return dict(v_kan=v, v_zaw=q / 3600 / (math.pi * .125 ** 2 / 4), praca1=co2(18), praca2=co2(36), sen2=co2(26), trasa=tr, v_drzwi=q / 3600 / szcz,
                krotnosc=q / (dz * 2.8), szczelina=szcz * 1e4)


# ============================================================ 3. ELEKTRYKA — obwody
RHO = 0.0225                                          # Ω·mm²/m (obwody.py)
ZS0 = 0.5                                             # pętla zwarcia do RPral [Ω] — założenie jak w obwody.py; zmierzyć
IZ = {1.5: 16.5, 2.5: 23.0}                           # sposób B2, PVC, 30 °C (references/normy.md)
OBWODY = [  # id, szyna/faza, zabezpieczenie, RCD, przewód, odbiory 1.04, P [kW] w 1.04, granica ΔU [%], status
    ("RPral-Q01", "B1 / L1", "B10", "P1: RCD 40 A 30 mA typ A", "YDYp 3×1,5", "G1 przez DIM2, LN01, LN01b, GN8a (lampka)", .14, 2, "istniejący (oświetlenie 1.01–1.04)"),
    ("RPral-Q02", "B1 / L2", "B6", "P2: RCD 40 A 30 mA typ A", "H07V-K 1,5 → zasilacz LZ1 24 V; dalej YDYp 3×2,5 (24 V DC)", "G5 LED witryny 35 W (zasilacz 60 W po karniszach G3)", .04, 3, "istniejący (zasilacze LZ1)"),
    ("RPral-Q08", "B1 / L1", "B16", "P2: RCD 40 A 30 mA typ A", "YDYp 3×2,5", "GN7 (4), GN8, GN8b, GN51 (3), GN53 — 10 gniazd, 5 punktów", 2.0, 4, "istniejący, tylko gabinet"),
    ("RPral-Q09", "B1 / L1", "B10", "P3: RCD 40 A 30 mA typ A", "YDYp 4×1,5", "napędy żaluzji N1, N2", .30, 4, "istniejący (napędy N1–N4)"),
    ("RPral-Q17", "B1 / L2", "RCBO B10", "RCBO 30 mA typ A", "YDYp 3×2,5", "GN3D drukarka 3D przez K-3D i IO1.DO10", 1.0, 4, "NOWY — RCBO 2 M + K-3D 1 M w RPral"),
]

# ============================================================ kable: id, typ, od, punkt, wiązka, węzły trasy w rzucie, obwód, status
_E = [RPRAL[:2], (14050, YE)]
_S = [(RPRAL[0], YSG), (14200, YSG)]
_N14 = [(11940, YSG)]                               # z 1.14 trasą T03 przez 1.02
_P = {p[0]: (p[3], p[4], p[5]) for p in D.PUNKTY}


def _do(pid, *w):
    return [*w, _P[pid][:2]]


WIAZKI = {  # id: (rodzaj, łamana w rzucie, opis) — peszle na płycie stropu, w styropianie podłogi poddasza; zejścia w ścianach
    "E0": ("E", [*_E], "RPral → 1.04, energia"),
    "E1": ("E", [(14050, YE), (14050, -3900), (17425, -3900)], "ściana zach. (za zabudową) i płn. (biurko, O4)"),
    "E2": ("E", [(14050, -7150), (17540, -7150), (17540, -4700)], "strop (G1) i ściana wsch. (kanapa, O3)"),
    "E3": ("E", [(14050, YE), (15130, YE), (15130, D.YS)], "wejście"),
    "S0": ("S", [*_S], "RPral i 1.14 → 1.04, sygnał"),
    "S1": ("S", [(14200, YSG), (14200, -4020), (17180, -4020)], "ściana zach. (TV), O4, biurko"),
    "S2": ("S", [(14200, -7000), (17400, -7000), (17400, -5769.5)], "strop (CZ11) i ściana wsch. (kanapa, O3)"),
    "S3": ("S", [(14200, YSG), (15030, YSG), (15030, D.YS)], "wejście"),
}
KABLE = [
    ("C023", "YDYp 3×1,5", "RPral/DIM2.O1", "G1", "E0–E2", _do("G1", *_E, (14050, -7150), (D.XC, -7150)), "RPral-Q01", "nowa trasa (było do G1a)"),
    ("C452", "YDYp 3×2,5 (24 V DC)", "RPral/LZ1, PWM2.CH8", "G5", "E0–E1", _do("G5", *_E, (14050, _P["G5"][1])), "RPral-Q02", "przejęty po G3a"),
    ("C470", "YDYp 3×1,5", "RPral/IO1.DO11", "G6", "E0–E1", _do("G6", *_E, (14050, _P["G6"][1])), "RPral-Q01", "NOWY"),
    ("C387", "YDYp 3×1,5", "RPral/IO1.DO07", "LN01", "E0–E3", _do("LN01", *_E, (15130, YE)), "RPral-Q01", "nowa trasa"),
    ("C471", "YDYp 3×1,5", "RPral/IO1.DO07", "LN01b", "E0–E1", _do("LN01b", *_E, (14050, _P["LN01b"][1])), "RPral-Q01", "NOWY"),
    ("C472", "YDYp 3×1,5", "RPral/IO1.DO09", "GN8a", "E0–E2", _do("GN8a", *_E, (14050, -7150), (17540, -7150), (17540, _P["GN8a"][1])), "RPral-Q01", "NOWY"),
    ("C026", "YDYp 3×2,5", "RPral-Q08", "GN7", "E0–E1", _do("GN7", *_E, (14050, -3900), (_P["GN7"][0], -3900)), "RPral-Q08", "nowa trasa"),
    ("C027", "YDYp 3×2,5", "RPral-Q08", "GN8", "E0–E2", _do("GN8", *_E, (14050, -7150), (17540, -7150), (17540, _P["GN8"][1])), "RPral-Q08", "nowa trasa"),
    ("C473", "YDYp 3×2,5", "GN8", "GN8b", "w ścianie", [_P["GN8"][:2], _P["GN8b"][:2]], "RPral-Q08", "NOWY — mostek pionowy 0,40 m"),
    ("C373", "YDYp 3×2,5", "RPral-Q08", "GN53", "E0–E3", _do("GN53", *_E, (15130, YE)), "RPral-Q08", "nowa trasa"),
    ("C371", "YDYp 3×2,5", "GN53", "GN51", "E3–E1", _do("GN51", _P["GN53"][:2], (15130, YE), (14050, YE), (14050, _P["GN51"][1])), "RPral-Q08", "nowa trasa, pętla od GN53"),
    ("C474", "YDYp 3×2,5", "RPral/K-3D", "GN3D", "E0–E1", _do("GN3D", *_E, (14050, _P["GN3D"][1])), "RPral-Q17", "NOWY"),
    ("C029", "YDYp 4×1,5", "RPral/IO3.DO01-02", "N1", "E0–E2", _do("N1", *_E, (14050, -7150), (17540, -7150), (17540, _P["N1"][1])), "RPral-Q09", "nowa trasa, puszka nad nadprożem"),
    ("C030", "YDYp 4×1,5", "RPral/IO3.DO03-04", "N2", "E0–E1", _do("N2", *_E, (14050, -3900), (_P["N2"][0], -3900)), "RPral-Q09", "nowa trasa, puszka nad nadprożem"),
    ("C025", "U/UTP Cat.6", "RPral/IO1, IO3, PWM2", "KL3", "S0–S3", _do("KL3", *_S, (15030, YSG)), "SELV 24 V", "bez zmian; jeden kabel dla KL3 i KL3-ROL"),
    ("C028", "U/UTP Cat.6", "RPral/IO1, IO3, PWM2", "KL4", "S0–S2", _do("KL4", *_S, (14200, -7000), (17400, -7000), (17400, _P["KL4"][1])), "SELV 24 V", "nowa trasa"),
    ("C386", "U/UTP Cat.6", "RPral/IO1.DI12", "CZ11", "S0–S2", _do("CZ11", *_S, (14200, -7000), (D.CZ[0], -7000)), "SELV 24 V", "przejęty po PNO01"),
    ("C475", "U/UTP Cat.6", "RPral/GW-RPral", "TH08", "S0–S3", _do("TH08", *_S, (15030, YSG)), "SELV 24 V", "NOWY — RS-485 tam i z powrotem (magistrala przelotowa)"),
    ("C426", "YTKSY 2×2×0,8", "LS02.Z1", "TS04", "S0–S3", _do("TS04", LS02[:2], (LS02[0], YSG), (14200, YSG), (15030, YSG)), "24 V z LS02", "nowa trasa"),
    ("C203", "U/UTP Cat.6", "RACK", "LAN01", "T03–S0–S1", _do("LAN01", *_N14, (14200, YSG), (14200, -4020), (_P["LAN01"][0], -4020)), "—", "nowa trasa"),
    ("C204", "U/UTP Cat.6", "RACK", "LAN01", "T03–S0–S1", _do("LAN01", *_N14, (14200, YSG), (14200, -4020), (_P["LAN01"][0], -4020)), "—", "nowa trasa"),
    ("C381", "U/UTP Cat.6", "RACK", "LAN08", "T03–S0–S1", _do("LAN08", *_N14, (14200, YSG), (14200, _P["LAN08"][1])), "—", "nowa trasa"),
    ("C382", "U/UTP Cat.6", "RACK", "LAN08", "T03–S0–S1", _do("LAN08", *_N14, (14200, YSG), (14200, _P["LAN08"][1])), "—", "nowa trasa"),
    ("C383", "peszel Ø50 z pilotem", "HD04", "M3", "za zabudową TV", [_P["HD04"][:2], (D.XW, D.M3[0] + 100)], "—", "w przestrzeni 50 za zabudową, bez kucia"),
    ("C476", "YTDY 6×0,5", "SATEL Z42", "DET09", "T03–S0–S1", _do("DET09", *_N14, (14200, YSG), (14200, D.DET[1])), "12 V SATEL", "NOWY, linia pożarowa 24 h"),
    ("C477", "YTKSY 2×2×0,8", "SATEL INT-ORS OUT7", "K-3D", "T03", [(11940, YSG), RPRAL[:2]], "24 V SELV", "NOWY — styk NC w obwodzie cewki K-3D (L0)"),
    ("C238", "YTKSY 2×2×0,5", "SATEL Z03", "KT03", "T03–S0–S1", _do("KT03", *_N14, (14200, YSG), (14200, -4020), (_P["KT03"][0], -4020)), "12 V SATEL", "bez zmian"),
    ("C239", "YTKSY 2×2×0,5", "SATEL Z04", "KT04", "T03–S0–S2", _do("KT04", *_N14, (14200, YSG), (14200, -7000), (17400, -7000), (17400, -5750), (17760, -5750)), "12 V SATEL", "bez zmian"),
]
KABLE_USUNIETE = [("C024", "G2 — LED szafy"), ("C453", "G3b — karnisz O3"), ("C372", "GN52"), ("C421", "N10 — karnisz O4"), ("D-G1b, D-G4", "G1b, G4")]


def dlugosc(k):
    """Długość kabla [m]: trasa w rzucie + pion od szafy do wierzchu płyty + zejście do punktu + zapas (1,0 m w szafie, 0,3 m w puszce)."""
    _, _, od, pid, _, pts, *_ = k
    plan = dl(pts)
    if od.startswith("SATEL") or od == "RACK":
        src = RACK if od == "RACK" else SATEL
        plan += (abs(src[0] - pts[0][0]) + abs(src[1] - pts[0][1])) / 1000
        gora = (Z_STROP - src[2]) / 1000 + 1.0
    elif od.startswith("LS02"):
        gora = (Z_STROP - LS02[2]) / 1000 + .5
    elif od in _P:                                                                # odcinek między punktami
        if pid == "M3" or k[4] == "w ścianie":
            return plan + abs(_P[od][2] - (_P[pid][2] if pid in _P else 400)) / 1000 + .3
        gora = (Z_STROP - _P[od][2]) / 1000 + .3
    else:
        gora = (Z_STROP - RPRAL[2]) / 1000 + 1.0
    if pid in ("K-3D",):
        return plan + gora + (Z_STROP - RPRAL[2]) / 1000 + 1.0
    h = _P[pid][2] if pid in _P else 400
    return plan + gora + (Z_STROP - min(h, 2800)) / 1000 + .3


def oblicz_obwody():
    """[słownik] — Ib ≤ In ≤ Iz, spadek napięcia od RPral (najdłuższy odcinek), pętla zwarcia z zapasem 20 %."""
    L = {}
    for k in KABLE:
        if k[6].startswith("RPral"):
            d = dlugosc(k) + (dlugosc(next(q for q in KABLE if q[3] == k[2])) if k[2] in _P else 0)
            L.setdefault(k[6], []).append((d, k[0]))
    out = []
    for oid, sz, zab, rcd, kab, odb, P_, lim, st in OBWODY:
        In = int(re.search(r"B(\d+)", zab)[1])
        S_ = 1.5 if "1,5" in kab and "2,5" not in kab else 2.5
        d, kid = max(L[oid])
        if oid == "RPral-Q02":                                                    # 24 V DC: prąd LED, spadek od zasilacza
            I = 35 / 24
            dU = 2 * RHO * d * I / S_ / 24 * 100
            out.append(dict(id=oid, In=In, Ib=P_ * 1000 / 230, Iz=16.5, L=d, kabel=kid, dU=dU, lim=lim, Zs=None, Zd=None, ok=dU <= lim, szyna=sz, zab=zab, rcd=rcd, przewod=kab, odb=odb, P=P_, st=st))
            continue
        Ib = P_ * 1000 / 230 / (.95 if oid != "RPral-Q01" else .9)
        dU = 2 * RHO * d * P_ * 1000 / (S_ * 230 ** 2) * 100
        Zs = ZS0 + 2 * RHO * d / S_
        Zd = 230 / (5 * In)
        out.append(dict(id=oid, In=In, Ib=Ib, Iz=IZ[S_], L=d, kabel=kid, dU=dU, lim=lim, Zs=Zs, Zd=Zd, ok=Ib <= In <= IZ[S_] and dU <= lim and Zs <= .8 * Zd,
                        szyna=sz, zab=zab, rcd=rcd, przewod=kab, odb=odb, P=P_, st=st))
    return out


# ============================================================ zaciski RPral — przydział 1.04 (źródło schematu IE-1.04_02 i bazy domu)
WYJSCIA = [  # moduł, zacisk, funkcja, punkt, kabel, obwód / zasilanie
    ("IO1", "DO06", "lustro klawiszy KL3.k1 i KL4.k1 → wejście SW1 ściemniacza DIM2", "G1", "wewn.", "Q01"),
    ("DIM2", "O1", "oprawa centralna G1, ściemnianie 230 V (trailing edge — wg karty oprawy)", "G1", "C023", "Q01"),
    ("DIM2", "O2", "rezerwa", "—", "—", "—"),
    ("IO1", "DO07", "oprawa nocna LN01 i LED cokołów LN01b", "LN01, LN01b", "C387, C471", "Q01"),
    ("IO1", "DO09", "gniazdo lampki GN8a", "GN8a", "C472", "Q01"),
    ("IO1", "DO10", "zezwolenie drukarki → cewka K-3D (przez styk NC SATEL OUT7)", "GN3D", "C477", "24 V SELV"),
    ("IO1", "DO11", "LED halo zabudowy TV, zasilacz G6 w komodzie M3", "G6", "C470", "Q01"),
    ("PWM2", "CH8", "LED witryny G5, 24 V, 4000 K", "G5", "C452", "Q02 / LZ1"),
    ("IO3", "DO01", "żaluzja O3 — załączenie", "N1", "C029", "Q09"),
    ("IO3", "DO02", "żaluzja O3 — kierunek (styk przełączny)", "N1", "C029", "Q09"),
    ("IO3", "DO03", "żaluzja O4 — załączenie", "N2", "C030", "Q09"),
    ("IO3", "DO04", "żaluzja O4 — kierunek (styk przełączny)", "N2", "C030", "Q09"),
]
WEJSCIA = [  # moduł, zacisk, źródło, żyła kabla, funkcja lokalna
    ("IO1", "DI04", "KL3.k1", "C025", "para 2 biała", "G1: krótko zał./wył., przytrzymanie ściemnia"),
    ("IO1", "DI05", "KL4.k1", "C028", "para 2 biała", "G1: jak wyżej"),
    ("IO1", "DI10", "KL3.k2", "C025", "para 2 kolor", "Wieczór: G6 i lampka zał.; przytrzymanie: wył."),
    ("PWM2", "IN6", "KL3.k2", "C025", "mostek w RPral", "Wieczór: G5 40 %; przytrzymanie: wył."),
    ("IO1", "DI11", "KL4.k2", "C028", "para 2 kolor", "lampka GN8a; przytrzymanie: Dobranoc (G6, lampka wył.)"),
    ("IO3", "DI10", "KL4.k2", "C028", "mostek w RPral", "przytrzymanie: Dobranoc — żaluzje N1, N2 w dół"),
    ("PWM2", "IN7", "KL4.k2", "C028", "mostek w RPral", "przytrzymanie: Dobranoc — G5 wył."),
    ("IO3", "DI01", "KL3-ROL.k1", "C025", "para 3 biała", "O3 (N1) w górę / stop; przytrzymanie: lamele"),
    ("IO3", "DI02", "KL3-ROL.k3", "C025", "para 3 kolor", "O3 (N1) w dół / stop; przytrzymanie: lamele"),
    ("IO3", "DI03", "KL3-ROL.k2", "C025", "para 4 biała", "O4 (N2) w górę / stop; przytrzymanie: lamele"),
    ("IO3", "DI04", "KL3-ROL.k4", "C025", "para 4 kolor", "O4 (N2) w dół / stop; przytrzymanie: lamele"),
    ("IO1", "DI12", "CZ11", "C386", "para 2 biała", "ruch nocą: LN01 + LN01b na 2 min"),
    ("IO1", "DI13", "K-3D styk pomocniczy", "wewn.", "—", "stan zasilania drukarki; zanik zasilania kasuje zezwolenie DO10"),
    ("GW-RPral", "RS-485", "TH08", "C475", "pary 2 i 3 (A/B tam, A/B powrót)", "CO2, wilgotność, temperatura; punkt rosy przy chłodzeniu"),
    ("LS02", "Z1", "TS04", "C426", "para 1", "temperatura strefy; siłowniki CO02.03 i CO02.04"),
    ("SATEL", "Z42", "DET09", "C476", "4 żyły + 2 rezerwa", "dym → OUT7 → K-3D rozłączony (L0), alarm"),
    ("SATEL", "Z03 / Z04", "KT03, KT04", "C238, C239", "1 para", "okno O4 / O3 otwarte"),
]


# ============================================================ 4. kontrole
def kontrole():
    """[(nr, opis, wartość, wynik bool)] — reguły I-01…I-14 (test_gab_instalacje.py)."""
    P = petle()
    K = []
    a = lambda nr, t, v, ok: K.append((nr, t, v, bool(ok)))
    pok = box(D.XW, D.YS, D.XE, D.YN).union(box(*D.DRZWI[:1], -7720, D.DRZWI[1], D.YS))
    wsz = {p["id"] + s: LineString(p[k]) for p in P for s, k in ((" zas.", "zas"), (" pow.", "pow"))}
    a("I-01", "rury w pokoju i w świetle progu D-1.04 (≥ 50 od przegród, PN-EN 1264-4)", min(round(pok.exterior.distance(LineString([q for q in g.coords if q[1] > D.YS + 1]))) for g in wsz.values()),
      all(pok.contains(g) for g in wsz.values()) and min(pok.exterior.distance(LineString([q for q in g.coords if q[1] > D.YS + 60])) for g in wsz.values()) >= 50)
    a("I-02", "rury poza zabudową stałą (komoda, witryna) — odstęp od frontów [mm]", round(min(g.distance(ZAB) for g in wsz.values())), min(g.distance(ZAB) for g in wsz.values()) >= 80)
    od = [(x, y, wsz[x].distance(wsz[y])) for i, x in enumerate(wsz) for y in list(wsz)[i + 1:]]
    a("I-03", "odstęp sąsiednich rur ≥ 90 mm, bez przecięć", round(min(d for *_, d in od)), min(d for *_, d in od) >= 90)
    pola = P_N.buffer(T / 2, join_style=2).union(P_S.buffer(T / 2, join_style=2))
    wolne = pola.difference(LineString([]).buffer(1)).difference(Polygon())
    for g in wsz.values():
        wolne = wolne.difference(g.buffer(100, join_style=2))
    a("I-04", "pola bez rury szersze niż 200 mm wewnątrz pętli [m²]", round(wolne.buffer(-5).area / 1e6, 2), wolne.buffer(-5).area / 1e6 < .25)
    a("I-05", "długość pętli z dojściem ≤ 100 m, różnica ≤ 15 %", " / ".join(f"{p['L']:.1f}" for p in P), max(p["L"] for p in P) <= 100 and max(p["L"] for p in P) / min(p["L"] for p in P) <= 1.15)
    m = moc()
    a("I-06", "temperatura powierzchni podłogi ≤ 29 °C", round(m["t_podl"], 1), m["t_podl"] <= 29)
    a("I-07", "pusty pokój przy −22 °C, z dywanem i kanapą, bez zysków ciepła: ≥ 18 °C (projektowo 20)", round(m["t_pusty"], 1), m["t_pusty"] >= 18)
    w = wentylacja()
    a("I-08", "prędkość w kanałach ≤ 2,0 m/s; CO2 przy 1 osobie ≤ 1000 ppm", f"{w['v_kan']:.1f} m/s; {w['praca1']:.0f} ppm", w["v_kan"] <= 2 and w["praca1"] <= 1000)
    a("I-09", "nawiew ≥ 0,5 m od ścian, ≥ 0,4 od G1, ≥ 1,0 od DET09", "", min(D.NAWIEW[0] - D.XW, D.YN - D.NAWIEW[1]) >= 500 and math.dist(D.NAWIEW, (D.XC, D.YC)) >= 400 and math.dist(D.NAWIEW, D.DET) >= 1000)
    ob = oblicz_obwody()
    a("I-10", "obwody: Ib ≤ In ≤ Iz, ΔU, pętla zwarcia", ", ".join(o["id"][6:] for o in ob if not o["ok"]) or "wszystkie", all(o["ok"] for o in ob))
    gn = sum(n for pid, n in (("GN7", 4), ("GN8", 1), ("GN8b", 1), ("GN51", 3), ("GN53", 1)))
    a("I-11", "gniazda w obwodzie Q08 ≤ 10 (N SEP-E-002)", gn, gn <= 10)
    el = {p[0] for p in D.PUNKTY if p[2] not in ("nawiew", "przepust")}
    ma = {k[3] for k in KABLE} | {"KL3-ROL", "HD04"}
    a("I-12", "każdy punkt elektryczny ma kabel", sorted(el - ma) or "komplet", not (el - ma))
    es = min(LineString(WIAZKI[e][1]).distance(LineString(WIAZKI[s][1])) if not LineString(WIAZKI[e][1]).intersects(LineString(WIAZKI[s][1])) else 999
             for e in WIAZKI if e[0] == "E" for s in WIAZKI if s[0] == "S")
    a("I-13", "wiązki energii i sygnału równolegle ≥ 50 mm, przecięcia pod kątem 90° [mm]", round(es), es >= 50 and all(_prosto(WIAZKI[e][1], WIAZKI[s][1]) for e in WIAZKI if e[0] == "E" for s in WIAZKI if s[0] == "S"))
    zw = {(x[0], x[1]) for x in WYJSCIA if x[0] in ("IO1", "IO3", "PWM2", "DIM2")}
    a("I-14", "zaciski wyjść i wejść bez powtórzeń", "", len(zw) == len([x for x in WYJSCIA if x[0] in ("IO1", "IO3", "PWM2", "DIM2")]) and len({x[:2] for x in WEJSCIA}) == len(WEJSCIA))
    a("I-15", "promień gięcia rur ≥ 80 mm (5 × d, PE-Xa 16×2)", round(min(p["R_min"] for p in P)), min(p["R_min"] for p in P) >= R_GIECIA - .5)
    return K


def _prosto(a, b):
    """Odcinki dwóch łamanych przecinają się wyłącznie pod kątem prostym."""
    for p, q in zip(a[:-1], a[1:]):
        for r, s in zip(b[:-1], b[1:]):
            if LineString([p, q]).intersects(LineString([r, s])):
                if abs((q[0] - p[0]) * (s[0] - r[0]) + (q[1] - p[1]) * (s[1] - r[1])) > 1:
                    return False
    return True


# ============================================================ 5. zapis do bazy domu (01_Baza_Domu/instalacje) — tylko wpisy 1.04
def _wpis(p):
    """Wiersz punkty_parter_baza.json: [pom, grupa, x, y, z, ster, obwód, kabel, opis, szafa, źródło, uwagi]."""
    pid, pom, rodz, x, y, h, opis, zm, ster = p
    gr = {"oprawa": "L", "LED": "L", "nocna": "L", "gniazdo": "G", "łącznik": "K", "napęd": "K", "LAN": "T", "czujka": "T", "przepust": "T", "czujnik": "K"}[rodz]
    gr = "H" if pid.startswith(("TS", "TH")) else gr
    kab = " ".join(dict.fromkeys(k[0] for k in KABLE if k[3] == ("KL3" if pid == "KL3-ROL" else pid) or (pid == "HD04" and k[2] == "HD04"))) or "—"
    obw = next((k[6] for k in KABLE if k[3] == pid and k[6].startswith("RPral")), None)
    szafa = "RACK" if pid.startswith("LAN") else "SATEL" if pid.startswith(("DET", "KT")) else "LS02" if pid == "TS04" else "lokalnie" if pid == "HD04" else "RPral"
    obw = obw or {"RACK": "—", "SATEL": "— (SATEL)", "LS02": "— (24 V z LS)", "lokalnie": "—", "RPral": "— (SELV 24 V z PS24)"}[szafa]
    st = {"KL3": "k1→IO1.DI04; k2→IO1.DI10 + PWM2.IN6", "KL3-ROL": "k1→IO3.DI01; k2→IO3.DI03; k3→IO3.DI02; k4→IO3.DI04", "KL4": "k1→IO1.DI05; k2→IO1.DI11 + IO3.DI10 + PWM2.IN7",
          "G1": "DIM2.O1 (SW1 ← IO1.DO06)", "G5": "PWM2.CH8", "G6": "IO1.DO11", "LN01": "IO1.DO07", "LN01b": "IO1.DO07", "GN8a": "IO1.DO09", "GN3D": "K-3D ← IO1.DO10 i SATEL OUT7 (NC)", "CZ11": "IO1.DI12",
          "N1": "IO3.DO01 ZAŁ / DO02 KIER", "N2": "IO3.DO03 ZAŁ / DO04 KIER", "TH08": "GW-RPral (RS-485)", "TS04": "→ LS02 strefa Z1 (sterujący)", "DET09": "Z42", "KT03": "Z03", "KT04": "Z04",
          "HD04": "przepust ekran ↔ komoda M3"}.get(pid, "SW-B; VLAN 20 (port 2: 60 SERW/IoT wg potrzeby)" if pid.startswith("LAN") else "—")
    uw = "WIATR → podnieś i blokuj; klawisze KL3-ROL; blokada kierunków: przekaźnik przełączny (DO ZAŁ + DO KIER), czas 60 s" if pid in ("N1", "N2") else \
         "Czujka 4-przewodowa z pamięcią alarmu; linia pożarowa 24 h; Z42 do potwierdzenia" if pid == "DET09" else "Osobny obwód RCBO B10; odcięcie L0 z DET09" if pid == "GN3D" else "—"
    return [pom, gr, round(x), round(y), round(h), st, obw, kab, opis[0].upper() + opis[1:], szafa, "Gabinet 1.04 rev. 4 / Bramka 3", uw]


OPRAWY = {  # id: [pom, opis, lm, W, CCT, CRI, IP, ster, obwód, uzasadnienie]
    "G1": ["1.04", "plafon natynkowy Ø 600, ściemniany", "5500", "46,0", "3000 K", "≥ 90", "IP20", "DIM2.O1 (SW1 ← IO1.DO06)", "RPral-Q01", "Oprawa centralna (wytyczna inwestora): środek pokoju 449 lx, klawiatura z lampką monitorową 650 lx"],
    "G5": ["1.04", "profil LED witryny (6 półek)", "3000", "35,0", "4000 K", "≥ 95", "IP20", "PWM2.CH8", "RPral-Q02", "LED pod półkami witryny LEGO; 24 V z zasilacza LZ1"],
    "G6": ["1.04", "profil LED halo zabudowy TV", "1800", "20,0", "2700 K", "≥ 90", "IP20", "IO1.DO11", "RPral-Q01", "Krawędź górna i płd. zabudowy TV; zasilacz 24 V 30 W w komodzie M3 (reguła D2-B)"],
    "LN01": ["1.04", "nocna dopuszkowa", "40", "1,0", "2700 K", "—", "IP20", "IO1.DO07", "RPral-Q01", "W ramce z GN53 przy drzwiach, h 0,30 — droga nocna (CZ11)"],
    "LN01b": ["1.04", "profil LED cokołów komody i witryny", "900", "10,0", "2700 K", "≥ 90", "IP20", "IO1.DO07", "RPral-Q01", "LED nocny w cofniętym cokole; zasilacz 24 V 30 W w komodzie M3 (reguła D2-B)"],
}


def zapisz_baze():
    """Idempotentnie wpisuje 1.04 do punkty_parter_baza.json, wentylacja_ac.yaml, ogrzewanie_co.yaml i elektryka_sh.yaml."""
    inst = ROOT / "01_Baza_Domu" / "instalacje"
    f = inst / "punkty_parter_baza.json"
    raw = f.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    d = json.loads(raw)
    usun = {u[0] for u in D.USUNIETE} | {"G3a", "G3b"}
    nowe = {p[0]: _wpis(p) for p in D.PUNKTY if p[2] != "nawiew"}
    obce = [k for k in nowe if k in d["punkty"] and d["punkty"][k][0] != "1.04"]
    assert not obce, f"ID zajęte w innym pokoju: {obce}"
    d["punkty"] = {k: nowe.pop(k, v) for k, v in d["punkty"].items() if not (k in usun and v[0] == "1.04")} | nowe
    op = dict(OPRAWY)
    d["oprawy"] = {k: op.pop(k, v) for k, v in d["oprawy"].items() if not (k in usun and v[0] == "1.04")} | op
    f.write_bytes(json.dumps(d, ensure_ascii=False, indent=2).replace("\n", nl).encode("utf-8") + (nl.encode() if raw.endswith("\n") else b""))

    def blok(plik, poczatek, zmiany):
        """Zmiany w bloku YAML zaczynającym się od wiersza „poczatek” (do następnego klucza tego samego poziomu)."""
        g = inst / plik
        t = g.read_bytes().decode("utf-8")
        n = "\r\n" if "\r\n" in t else "\n"
        t = t.replace("\r\n", "\n")
        i = t.index(poczatek)
        wc = re.match(r" *", poczatek[poczatek.rfind("\n") + 1:])[0] if not poczatek.startswith("- ") else ""
        m_ = re.search(r"\n(?=" + (re.escape(wc) + r"\S" if not poczatek.startswith("- ") else r"- |\S") + ")", t[i + len(poczatek):])
        j = i + len(poczatek) + (m_.start() if m_ else len(t))
        b = t[i:j]
        for wz, na in zmiany:
            b, ile = re.subn(wz, lambda _: na, b, count=1, flags=re.S)
            assert ile == 1, (plik, poczatek, wz)
        g.write_bytes((t[:i] + b + t[j:]).replace("\n", n).encode("utf-8"))
    w = wentylacja()
    blok("wentylacja_ac.yaml", "  N-1.04:", [(r"    xy:\n    - -?\d+\n    - -?\d+", f"    xy:\n    - {D.NAWIEW[0]}\n    - {D.NAWIEW[1]}"), (r"trasa_m: [\d.]+", f"trasa_m: {w['trasa']:.1f}"),
                                             (r"uwaga: .*", "uwaga: Przed oknem O4, 0,99 m od oprawy G1, strumień na szybę; otwór Ø150 w płycie przed betonowaniem (P-164, IS-1.04)")])
    for p, strefa in zip(hydraulika(), ((14400, YP, 17575, -3834), (14270, -7334, 17575, YP))):
        blok("ogrzewanie_co.yaml", f"  {p['id']}:", [(r"pow_m2: [\d.]+", f"pow_m2: {p['A']:.2f}"), (r"dl_m: [\d.]+", f"dl_m: {p['L']:.1f}"), (r"q_w: \d+", f"q_w: {p['Q']:.0f}"),
                                                     (r"strefa_rect:\n(    - -?\d+\n){3}    - -?\d+", "strefa_rect:\n" + "\n".join(f"    - {v}" for v in strefa)),
                                                     (r"uwagi: .*", f"uwagi: Gabinet pętla {p['nazwa'][0]} — ślimak wg IS-1.04, wejście progiem D-1.04, {str(round(p['l_min'], 2)).replace('.', ',')} l/min; bez rur pod witryną i komodą; dojście do CO02 w 1.02 i 1.03 do uzgodnienia z pralnią")])
    sh = "elektryka_sh.yaml"
    blok(sh, "- szafa: RPral\n  modul: RPral/IO1", [(r"zajetosc: .*?\n", "zajetosc: DI 13/32 • DO 10/32\n"), (r"rez_pct: [\d.]+", "rez_pct: 59.4"),
                                                  (r"zakres: .*", "zakres: K1 wiatrołap, K4 korytarz, KN-P1/P2, Pr1 pralnia; 1.04 — DO06 G1 (SW1 DIM2), DO07 LN01/LN01b, DO09 GN8a, DO10 K-3D, DO11 G6; DI09 SATEL PIR02, DI10–DI13 gabinet")])
    blok(sh, "- szafa: RPral\n  modul: RPral/IO3", [(r"zajetosc: .*?\n", "zajetosc: DI 11/32 • DO 8/32\n"), (r"rez_pct: [\d.]+", "rez_pct: 65.6"),
                                                  (r"zakres: .*", "zakres: Napędy N1/N2 (gabinet, DI01–DI04 osobno dla O3 i O4, DI10 Dobranoc), N3/N4 (sypialnia), DI09 WIATR, DI11 zrzut B2")])
    blok(sh, "- szafa: RPral\n  modul: RPral/PWM2", [(r"zajetosc: .*?\n", "zajetosc: CH 4/8 • IN 5/8\n"), (r"rez_pct: [\d.]+", "rez_pct: 50.0"), (r"zakres: .*", "zakres: SM4 karnisz 1.07 (CH1), SM7 TV 1.07 (CH4-5), G5 witryna 1.04 (CH8); CH2-3 wolne po G3a/b. Baza punktów ma inny przydział K2, SM4 i SM7 — P-181")])
    g = inst / sh
    t = g.read_bytes().decode("utf-8")
    if "modul: RPral/DIM2" not in t:
        n = "\r\n" if "\r\n" in t else "\n"
        t = t.replace("\r\n", "\n")
        kon = t.index("\npytania_inwestora:")
        t = t[:kon] + "\n- szafa: RPral\n  modul: RPral/DIM2\n  typ: Shelly Pro Dimmer 2PM\n  zajetosc: O 1/2 (G1 gabinet)\n  rez_pct: 50.0\n  cel: OK (≥30%)\n  zakres: G1 oprawa centralna 1.04 (SW1 ← IO1.DO06) + O2 wolne" + t[kon:]
        g.write_bytes(t.replace("\n", n).encode("utf-8"))
    print("baza: punkty, oprawy, wentylacja, pętle CO02.03–04, moduły RPral — zapisane")


if __name__ == "__main__":
    if "--zapisz-baze" in sys.argv:
        zapisz_baze()
        sys.exit()
    m = moc()
    print({k: round(v, 2) for k, v in m.items()})
    for p in hydraulika(m):
        print(p["id"], f"A {p['A']:.2f} m² L {p['L']:.1f} m (pokój {p['L_pok']:.1f} + dojście {p['L_doj']:.1f}) Q {p['Q']:.0f} W G {p['G']:.1f} l/h {p['l_min']:.2f} l/min dp {p['dp']:.2f} kPa v {p['v']:.2f}")
    print("bez dywanu:", round(moc(R_d=0)["skuteczna"]), "dywan 0,05:", round(moc(R_d=.05)["skuteczna"]), "σ4:", round(moc(sigma=4)["skuteczna"]), "37 °C:", round(moc(sigma=m["sigma"], tv=37)["skuteczna"]))
    print("zyski", sum(z[1] for z in zyski()), zyski())
    print({k: round(v, 2) for k, v in wentylacja().items()})
    for o in oblicz_obwody():
        print(o["id"], {k: round(v, 2) if isinstance(v, float) else v for k, v in o.items() if k in ("Ib", "In", "Iz", "L", "dU", "Zs", "Zd", "ok", "kabel")})
    for k in KABLE:
        print(k[0], k[1], k[2], "→", k[3], f"{dlugosc(k):.1f} m")
    for k in kontrole():
        print(*k)
