# -*- coding: utf-8 -*-
"""Arkusze projektu docelowego P4 (A2), część 2: P4-08 zabudowa schodów i robot, P4-09 moduł uniwersalny, P4-10 spiżarnia, P4-11 ergonomia, P4-12 punkty elektryczne, P4-13 oświetlenie i sterowanie, P4-14 wod-kan i wentylacja, P4-15 rejestr zgód, P4-16 zestawienia."""
import math

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box

from . import kontrola, rzuty as R
from .arkusze import _rozw
from .arkusze_inst import KOLOR, _punkty
from .arkusze_kuchnia import cm, uwagi
from .arkusze_kuchnia2 import rysuj_poziomy, wiersze_podlaczen
from .arkusze_p2 import DEK, OKNO, _tab_agd, b, plan, wstaw
from .arkusze_p2b import okno_poz, przek
from .arkusze_p3 import mini, przecinek
from .arkusze_p4 import ark, bryla, mod, sc, scen, zgody
from .oswietlenie import Oswietlenie
from .scenariusze import HOL, HOL_N, KUCHNIA, OB_DUZY, SALON, SPIZ, droga, osoba, siedzi

JAD = ("J-STOL", "J-KRZ1", "J-KRZ2", "J-KRZ3", "J-KRZ4", "J-KRZ5", "J-KRZ6")


# ================================================================= P4-08
def p08(m):
    r = ark("P4-08", "Zabudowa pod schodami i stacja robota", "Kolejność wg szkicu inwestora: panel – robot – szafa gospodarcza – moduł uniwersalny – końcówka; przekroje z widokiem na wschód", "1:20, 1:25, 1:50", m)
    s = 20
    D = (0, -20000)
    okno_poz(r, m, 300, (6440, -9800, 9560, -8480), D, s, 24, 298, "Rzut +0,30", zapas=(240, 300, 60, 10))
    W = r.wymiary
    W([6480, 6720, 7320, 7920, 9120, 9403], D[1] - 9880, s, "x", D[1] - 9615, strona=-1)
    W([D[1] + v for v in (-9615, -8574)], 6330, s, "y", 6480)
    for n, p in (("16", (6560, -9300)), ("17", (7020, -9450)), ("18", (7780, -9100)), ("19", (8800, -9350))):
        r.numer(n, (p[0], p[1] + D[1]), s, 2.4, 2.0)
    for t, p, kk in ((["stacja"], (7020, -8900), [90]), (["RB-ZW, RB-K"], (6940, -8574), [90, 80]), (["GN17 h 75"], (6722, -9250), [150, 180, 200]), (["ZA04"], (7200, -8640), [30, 60])):
        r.opis(t, (p[0], p[1] + D[1]), s, 1.9, "X-OPISY", 3, None, kier=kk, tlo=True, maxr=60)
    s = 25
    for i, (t, xx, pion, odn, poz) in enumerate((
            ("Garaż robota, x 7,02", 7020, [0, 150, 890, 910, 1850], [((720, 1400), 1500, "osobna szafka: worki, filtry"), ((1000, 700), 760, "miejsce na pokrywy stacji"), ((1250, 400), 440, "stacja 34 × 49 × 56"), ((400, 60), 180, "otwór 60 × 15 bez progu")], [185, 663, 1150, 1226]),
            ("Szafa gospodarcza, x 7,50", 7500, [0, 100, 890, 910, 1480], [((300, 900), 1350, "odkurzacz, ładowanie GN82"), ((900, 1000), 1080, "deska do prasowania, mop"), ((500, 400), 500, "półki za przegrodą: środki czystości")], [185, 1226]))):
        T = (14000 + i * 5000, 0)
        przek(r, m, T, s, t, (xx, -9800), 90, 1400, 420, pion, poz, odn, z=(-290, 2450), bez=JAD, xo=1520)
        r.rzutnia(24 + i * 128, 160, 126, 130, (T[0] + 1280, 1080), s)
    s_ = sc("F")
    pas = box(6810, -13080, 7230, -9616)
    w, h = mini(r, s_, (0, 60000), 50, (3000, -13450, 11500, -8300), 24, 46, "Wyjazd robota przy codziennym ustawieniu krzeseł", drzwi=[s_.rzut(("KB-2", 0), 0)], robot=(pas, "348 cm wolne", True), opis="instrukcje producentów: co najmniej 100 cm przed stacją")
    wstaw(r, "17b_robot_wyjazd", 204, 149, 96, "Robot wyjeżdża w wolny pas")
    wstaw(r, "17a_robot_jadalnia", 304, 149, 96, "Garaż widziany z jadalni")
    y = wstaw(r, "16b_elewacja_otwarta", 228, 386, 172, "Zabudowa otwarta: drzwi mieszczą się przy dosuniętych krzesłach")
    wstaw(r, "02_kuchnia_i_schody", 284, y - 3, 116, "Schody i kuchnia jako jeden mebel")
    x, w = 404, 180
    wi = []
    for q in m.zb["ciagi"]["ZS"]["moduly"]:
        za, zb = m.ciagi["ZS"].zgora(q["x"]) / 10, max(0, m.ciagi["ZS"].zgora(q["x"] + q["szer"]) / 10)
        wi.append([q.get("nr", "—"), q["id"], cm(q["szer"]), f"{za:.0f} → {zb:.0f}", "; ".join(z["co"] for z in q.get("zawartosc", [])) or "zamknięcie, bez schowka"])
    y = r.tabela(x, 386, [("Nr", 8), ("Moduł", 13), ("Szer.", 11), ("Wys. [cm]", 20), ("Zawartość", w - 52)], wi, 2.1, 1.1, "MODUŁY")
    wi = [["Stacja", "miejsce do 54 × 70 × 84 cm — mieszczą się stacje z myciem i suszeniem (model wybrać; gabaryt przyjęty 34 × 49 × 56)"], ["Wyjazd", "otwór na całą szerokość modułu, 15 cm wysokości, posadzka bez progu; front nad otworem zamknięty"], ["Serwis", "pełne otwarcie frontu 60 × 74; stacja wyjeżdża na płycie HPL z fazowaną krawędzią 10 mm"], ["Woda i prąd", "GN17 IP44 25 cm nad zaworem, na bocznej ściance; zawór odcinający, filtr, czujnik zalania ZA04 → zamknięcie wody"], ["Wilgoć", "wnętrze z kompaktu HPL, otwór dołem, szczelina 2 cm u góry"], ["Hałas", "opróżnianie stacji ok. 70–80 dB przez kilkanaście sekund (dane typowe) — godzinę ustawić w aplikacji"], ["Dzieci", "środki czystości w szafie ZS-1 za przegrodą, zamek magnetyczny"]]
    y = r.tabela(x, y - 5, [("", 26), ("Robot i szafa gospodarcza", w - 26)], wi, 2.1, 1.1)
    uwagi(r, x, y - 3, w, ["1. Zabudowa stoi na posadzce i jest kotwiona do ściany SW06. Do spodu biegu nic nie mocować.", "2. Spód biegu w modelu przyjęto z grubości płyty 16 cm. Zmierzyć po rozszalowaniu, przed cięciem skosów.", "3. Korzystanie z szaf przy dosuniętych krzesłach: za krzesłami zostaje 95 cm; przy otwartych drzwiach szafy 60 cm druga osoba przechodzi bokiem (52 cm).", "4. Woda i odpływ wymagają zgody Z-4. Bez niej stacja działa z ręcznie opróżnianymi zbiornikami."], 2.1, odst=1.0)
    return r


# ================================================================= P4-09
PIES_STOI = [(0, 0), (4, 0), (5, 22), (9, 30), (36, 30), (40, 22), (41, 0), (45, 0), (47, 30), (50, 44), (54, 50), (66, 46), (68, 52), (62, 60), (56, 66), (52, 62), (46, 56), (40, 53), (6, 53), (-2, 60), (-6, 58), (0, 46)]   # sylwetka boczna [cm], kłąb 53, głowa 66
PIES_LEZY = [(0, 0), (82, 0), (88, 4), (90, 12), (84, 18), (74, 20), (68, 26), (20, 26), (8, 20), (0, 10)]


def _pies(r, pkt, T, k, lustro=False):
    g = Polygon([((-x if lustro else x) * 10 * k + T[0], y * 10 * k + T[1]) for x, y in pkt]).buffer(18).buffer(-12)
    r.wypelnij(g, (150, 130, 108))
    r.linie(g.boundary, "W-MEBLE", lineweight=25)


def p09(m):
    r = ark("P4-09", "Moduł uniwersalny pod schodami: szafka dziś, legowisko w przyszłości", "Ten sam mebel w dwóch stanach; zdejmuje się drzwi, przegrodę, półki i odcinek cokołu; schody i sąsiednie szafki zostają nietknięte", "1:20", m)
    p = mod("P")
    s = 20
    for i, (q, t) in enumerate(((m, "Dziś: szafka 120 cm, dwoje drzwi"), (p, "W przyszłości: otwarta wnęka"))):
        T = (i * 9000, 0)
        _rozw(r, q, "Uz", T, s, pomy=(), opis_pkt=False, lancuch_pkt=False, otwieranie=i == 0, tytul=False, dol=[600, 1200, 1800, 2083] if i == 0 else [600, 645, 1645, 1800, 2083], piony=[[0, 100, 890, 910]] if i == 0 else [[0, 420, 745, 1151]], rzedne=[])
        if i:
            _pies(r, PIES_STOI, (T[0] + 690, 152), 1.0)
        r.rzutnia(24 + i * 190, 284, 186, 96, (T[0] + 1120, 520), s)
        r.pt(t + "   1:20", 24 + i * 190, 382, 2.6, gr=True)
        D = (i * 9000, -30000)
        okno_poz(r, q, 250, (7300, -9700, 9480, -8500), D, s, 24 + i * 190, 188, ("Rzut +0,25: półki na stelażu, przegroda wyjmowana" if i == 0 else "Rzut +0,25: legowisko 98 × 78"), zapas=(220, 330, 100, 10))
        r.wymiary([D[0] + v for v in ((7920, 8520, 9120) if i == 0 else (7920, 7965, 8965, 9120))], D[1] - 9860, s, "x", D[1] - 9615, strona=-1)
        r.wymiary([D[1] + v for v in (-9596, -8604)], D[0] + 7190, s, "y", D[0] + 7320)
        if i:
            for tt, pp, kk in ((["posłanie 98 × 78"], (8450, -9150), [90]), (["próg 12 mm"], (8700, -9570), [60])):
                r.opis(tt, (pp[0] + D[0], pp[1] + D[1]), s, 1.9, "X-OPISY", 3, None, kier=kk, tlo=True, maxr=60)
    T = (30000, 0)
    przek(r, p, T, 20, "Przekrój przez wnękę, x 8,20", (8200, -9800), 90, 1400, 900, [0, 152, 979, 1184], [185, 1196], [((700, 90), 220, "materac 14 cm, pokrowiec zdejmowany"), ((900, 600), 620, "kompakt HPL 8 i 12 mm: boki, plecy, sufit"), ((1204, 500), 420, "szczelina 2 cm za plecami"), ((250, 900), 900, "bez drzwi: pełna wentylacja od frontu")], z=(-90, 1400), bez=JAD, xo=1540)
    r.rzutnia(24, 84, 160, 92, (T[0] + 1350, 640), 20)
    yy = wstaw(r, "15a_modul_dzis", 190, 180, 103, "Dziś")
    wstaw(r, "15c_modul_pies", 297, 180, 103, "W przyszłości")
    wstaw(r, "15b_modul_otwarty", 190, yy - 2, 60, "Szafka otwarta")
    wi = [["1", "Zdjąć drzwi", "4 zawiasy na wcisk; zaślepki w prowadnikach"], ["2", "Wyjąć półki i przegrodę", "4 złącza mimośrodowe, bez kleju"], ["3", "Odpiąć odcinek cokołu 100 cm", "klipsy, jak przy czyszczeniu"], ["4", "Wsunąć ramę dębową 4,5 cm", "zamówić razem z frontami, z tego samego pakietu okleiny"], ["5", "Położyć legowisko", "posadzka wnęki z HPL jest już na miejscu"]]
    r.tabela(254, yy - 4, [("", 6), ("Adaptacja, ok. 1 godz.", 56), ("Jak", 84)], wi, 2.0, 1.0)
    x, w = 404, 180
    wi = [["Dlaczego 120 cm", "jeden moduł 60 cm daje posłanie 50 cm — za mało dla psa większego niż mały. Dwa połączone moduły z wyjmowaną przegrodą dają 100 cm"], ["Dlaczego nie niżej", "za x 9,12 wysokość spada poniżej 31 cm: pies nie wstanie, a sprzątanie wymaga leżenia. Zostaje stała końcówka"], ["Wejście", "po lewej, gdzie wnęka ma 115–75 cm wysokości na szerokości 55 cm; tu pies wstaje i się obraca"], ["Odpoczynek", "po prawej, pod niższym skosem 75–42 cm: ciasno jak w budce, głowa ku wyjściu"], ["Materiał", "kompakt HPL, krawędzie fazowane, naroża z silikonem; zmywalne, odporne na pazury i wodę"],
          ["Powietrze", "front otwarty w całości, szczelina 2 cm za plecami i pod skosem"], ["Oddzielenie", "stacja robota 60 cm dalej, za szafą gospodarczą i dwiema płytami; LZ-J, GN17 i woda w innych modułach; piekarnik 144 cm dalej; w module nie ma żadnego przewodu"], ["Ogrzewanie", "bez pętli pod modułem (zgoda Z-10) albo mata izolacyjna pod legowiskiem"]]
    y = r.tabela(x, 386, [("", 28), ("Rozwiązanie", w - 28)], wi, 2.1, 1.1, "UZASADNIENIE")
    wi = [["Długość od nosa do nasady ogona", "do ok. 90 cm", "posłanie 98 cm"], ["Wysokość głowy na stojąco", "do ok. 75 cm", "75 cm na 55 cm szerokości"], ["Masa — orientacyjnie", "do ok. 30 kg", "płyta 12 mm na pełnym podparciu"]]
    y = r.tabela(x, y - 5, [("Jaki pies się zmieści", 62), ("Granica", 40), ("Wynika z", w - 102)], wi, 2.1, 1.1, "WIELKOŚĆ PSA")
    y = uwagi(r, x, y - 3, w, ["Zasada doboru: długość i wysokość psa + 10 cm (wytyczne producentów klatek). Labrador ma 91–107 cm długości i 71–84 cm wysokości z głową: mniejsze osobniki się zmieszczą, duże będą miały za ciasno. Dla dużej rasy lepsze jest legowisko w salonie (9,64; −13,01), a moduł zostaje szafką.",
                               "Miski: osobno, przy ścianie WC w jadalni (x 11,52; y −11,42), 2,4 m od legowiska, na zmywalnej macie, poza drogą z holu do kuchni i poza pasem robota.",
                               "Na pokaz stanu przyszłego legowisko i miski są tylko w wariancie P modelu; w projekcie bazowym ich nie ma."], 2.1, odst=1.0)
    return r


# ================================================================= P4-10
def p10(m):
    r = ark("P4-10", "Spiżarnia", "Układ z P3 bez zmian; nowe są drzwi i półki w przejściu", "1:25", m)
    s = 25
    plan(r, m, s, posadzki=False, bez=("DEK-WARZYWA",), x=24, y=256, okno=(3480, -9700, 6700, -6500), osie=False)
    r.wymiary([3735, 4135, 5685, 6305], -8400, s, "x")
    r.wymiary([-8825, -7615, -7015], 5450, s, "y")
    for t, p, kk in ((["AirFryer pod W-1.13"], (4400, -7300), [250, 270]), (["opiekacz"], (5130, -7250), [270]), (["blender"], (5880, -7250), [230, 250]), (["robot planetarny"], (6150, -8010), [180]), (["mikrofala,", "pod nią lodówka"], (6100, -8510), [180, 200]), (["O11 — EI 30 (Z-5)"], (5140, -6760), [90])):
        r.opis(t, p, s, 1.9, "X-OPISY", 5, None, kier=kk, tlo=True, maxr=60)
    r.pt("Rzut +1,10   1:25", 24, 385.5, 2.6, gr=True)
    for i, (k, d, p) in enumerate((("Q2", [0, 405, 925, 945, 1865, 1885, 2270, 2570], [0, 470, 910, 1560, 1900, 2060, 2400, 2800]), ("Q3", [0, 625, 1190, 1225, 1775, 1810], [0, 320, 600, 910, 1560, 1900, 2240, 2800]))):
        T = (30000 + i * 6000, 0)
        _rozw(r, m, k, T, s, pomy=("1.13",), lancuch_pkt=False, dol=d, piony=[p], rzedne=[], otwieranie=False)
        r.rzutnia((156, 290)[i], 236, (132, 108)[i], 154, (T[0] + (1150, 800)[i], 1320), s)
    y = wstaw(r, "18_spizarnia_blat", 24, 232, 186, "Blat pod oknem i pod półkami, światło na całej długości")
    wstaw(r, "19_spizarnia_regal", 214, 232, 186, "Regał zachodni")
    x, w = 404, 180
    wi = [["Regał 180 × 40 × 248", "sześć półek w rastrze 32 mm, dół na wodę i warzywa"], ["Blat L, gł. 60", "AirFryer, opiekacz, blender, robot planetarny na ślizgu; 50 cm wolnego blatu przy robocie"], ["Półki nad blatem", "pierwsza 65 cm nad blatem — głowica robota i pokrywa blendera otwierają się bez wysuwania"], ["Lodówka podblatowa", "55 × 59 × 85, luz 3,5 cm z boków, kratka w blacie; model wybrać"], ["Półki w przejściu", "KB-3: 7 półek 21 × 20 cm na oleje, przyprawy i słoiki — sięga się do nich z progu kuchni"], ["Światło", "Sp1 w osi i LED pod półkami; zapala czujnik CZ4"],
          ["Gniazda", "GN28 AirFryer (Q26), GN29 mikrofala i robot (Q27), GN83 przy AirFryerze, GN27 lodówka (Q08)"], ["Drzwi", "skrzydło zachodzi 14 cm w głąb spiżarni i staje przy obudowie pionu; nie zabiera blatu ani regału"]]
    y = r.tabela(x, 386, [("", 36), ("Rozwiązanie", w - 36)], wi, 2.1, 1.1, "WYPOSAŻENIE")
    uwagi(r, x, y - 3, w, ["1. AirFryer i mikrofalówka razem oddają do ok. 2 kW: przy 20 m³/h pomieszczenie 4,8 m² szybko się nagrzewa. Rekomendowane 50 m³/h — zgoda Z-6.", "2. Opiekacza (0,9 kW) nie włączać razem z mikrofalówką: wspólny obwód Q27, 3,7 kW.", "3. Okno do garażu: EI 30 i szczelność na spaliny — zgoda Z-5. Blat i półki pasują do okna otwieranego i stałego.", "4. Po zgodzie Z-2 regał kotwić w profilach przegrody lodówki, nie w silikacie (x 3,78–4,14)."], 2.1, odst=1.0)
    return r


# ================================================================= P4-11
def p11(m):
    r = ark("P4-11", "Ergonomia: trzynaście sytuacji z życia domu", "Niebieskie — ludzie 52 × 30 cm, brązowe — otwarte drzwi, koło — najwęższe miejsce drogi (średnica = szerokość)", "1:50", m)
    s = 50

    def scena(i, kol, rz, w, ok, tyt, st, a, c, wym, dr, dod=()):
        q = sc(w)
        o = q.stan(**st)
        d, g = droga(o, a, c, OB_DUZY)
        z = [q.rzut(("K-PIEK", "drzwi"))] if st.get("piekarnik") else []
        z += [q.rzut(("K-LOD", "drzwi"), 90 / 105)] if st.get("lodowka") else []
        z += [q.rzut(k) for k in st.get("szafy", ())]
        stol = not st.get("rozlozony")
        if not stol:
            ds = q.swieta
            z += [affinity.translate(q.stol, ds, 0), affinity.translate(q.stol, 1400 + ds, 0)] + [affinity.translate(k, ds, 120 if j < 3 else -120) for j, k in enumerate(q.krz)] + [affinity.translate(q.krz[j], 1400 - e + ds, 120 if j < 3 else -120) for j in (2, 5) for e in (0, 700)]
        skr = [q.rzut(("KB-2", 0), {None: 0, "90": 90 / q.drzwi_kat, "max": 1}[st.get("drzwi")])]
        mini(r, q, (i * 14000, -30000), s, ok, 24 + kol, rz, tyt, przeszkody=z, osoby=list(st.get("osoby", ())) + list(dod), drzwi=skr, wezl=(g, float(d), d >= wym) if g else None, opis=dr, stol=stol)
    A = (2950, -12350, 9000, -7700)
    B_ = (2950, -13500, 11560, -8450)
    pf, pz = sc("F").osoby(), sc("Z").osoby()
    scena(0, 0, 286, "F", A, "2 bez zgody: zakupy, ktoś gotuje", dict(drzwi="max", osoby=[pf["gotuje"]]), HOL, SPIZ, 75, "hol → spiżarnia, potrzeba 75 cm")
    scena(1, 125, 286, "Z", A, "2 po zgodzie Z-1: zakupy, ktoś gotuje", dict(drzwi="max", osoby=[pz["gotuje"]]), HOL, SPIZ, 75, "hol → spiżarnia, potrzeba 75 cm")
    scena(2, 0, 180, "F", A, "1 Ktoś piecze, drugi wchodzi", dict(piekarnik=True, osoby=[pf["piecze"], pf["gotuje"]]), HOL, KUCHNIA, 60, "hol → kuchnia, potrzeba 60 cm")
    scena(3, 125, 180, "F", A, "5 Poranek: kawa, lodówka, hokery", dict(osoby=[pf["kawa"], pf["lodowka"]], lodowka=True, siedza_hok=2), HOL, KUCHNIA, 60, "hol → kuchnia, potrzeba 60 cm", [siedzi(x_[0] - 20, x_[1], 270) for _, x_ in sc("F").hok[1:]])
    scena(4, 0, 66, "F", B_, "12 Święta: stół 340 cm, 10 osób i ktoś u szczytu", dict(jedza=True, rozlozony=True, szczyt=True), HOL_N, SALON, 60, "hol → salon; stół przesunięty o 40 cm na zachód")
    zs = next(q for q in m.zb["ciagi"]["ZS"]["moduly"] if q["id"] == "ZS-1")
    scena(5, 178, 66, "F", B_, "13 Wyjmowanie odkurzacza, ktoś przechodzi", dict(szafy=[("ZS-1", 0)], osoby=[osoba(6480 + zs["x"] + zs["szer"] * .35, -9945, 180)]), HOL, KUCHNIA, 45, "hol → kuchnia, przejście bokiem")
    x, w = 404, 180
    q = scen()
    f = lambda z, k: przecinek(float(z[k + " [cm]"]), 0) + ("" if z[k + " ocena"].startswith("OK") else " ×")
    y = r.tabela(x, 386, [("Nr", 8), ("Sytuacja", 84), ("min.", 12), ("P2", 16), ("P3", 16), ("P4", 18), ("P4 + zgody", w - 154)], [[z["Nr"], z["Sytuacja"], z["Wymagane [cm]"]] + [f(z, k) for k in ("P2", "P3", "P4 bez zgody", "P4 po zgodzie")] for z in q], 2.0, 1.1, "DROGA W NAJWĘŻSZYM MIEJSCU [cm]")
    y = uwagi(r, x, y - 3, w, ["× — mniej niż potrzeba. P4 ma jeden taki przypadek: wejście do spiżarni z torbami. Wynika z otworu 80 cm w projekcie budowlanym i znika po zgodzie Z-1.", "Wyniki liczy siatka co 2,5 cm, więc mogą być niższe od wymiaru z rysunku o 1–2 cm.", "Sprawdzono też 45 ruchów drzwi i szuflad w obu stanach: 0 kolizji."], 2.1, odst=1.0)
    wi = [["≥ 90", "wygodnie"], ["75–90", "z tacą lub zakupami"], ["60–75", "jedna osoba z wolnymi rękami"], ["45–60", "tylko bokiem"], ["< 45", "zablokowane"]]
    y = r.tabela(x, y - 5, [("cm", 20), ("Ocena", 64)], wi, 2.1, .9, "SKALA")
    uwagi(r, x + 90, y + 33, 90, ["Na co dzień stół stoi w osi x 8,25: za krzesłami zostaje 95 cm do zabudowy, od hokerów 120 cm.", "Na święta trzeba przesunąć stół o 40 cm na zachód. Robot wtedy nie wyjeżdża."], 2.1, tytul="STÓŁ", odst=1.0)
    return r


# ================================================================= P4-12
ZAKRES = ("1.11", "1.13")
IDS_110 = ("GN17", "GN82", "ZA04", "HA1-R", "KL25", "HA1")
KIER = {"GN23": [0], "W4": [0], "GN22": [0, 350], "GN20": [0], "GN19": [0, 340], "GN80": [0, 20], "GN24": [270, 285, 300], "GN21": [90, 60, 120], "GN18": [270], "GN25": [0, 20, 340], "GN81": [90, 80], "KL25": [250, 240, 230], "HA1": [300, 320, 340], "KL26": [60, 45, 80], "TS10": [60, 75, 90], "KT10": [180],
        "ZA05": [0], "KT11": [270, 300], "GN27": [180], "GN28": [180], "GN29": [180], "GN83": [270], "GN17": [0, 340], "GN82": [300, 320, 0], "ZA04": [60, 45, 30]}


def w_zakresie(p):
    return p["pom"] in ZAKRES or p["id"] in IDS_110


def p12(m):
    s = 25
    r = ark("P4-12", "Punkty elektryczne i teletechniczne", "h — oś puszki od posadzki gotowej [cm]; gwiazdka — kabel nowy względem rev2; propozycja do rev3, rev2 bez zmian (zgoda Z-11)", "1:25", m, br="Elektryka")
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=DEK + ("MEB-",), pom={"1.11": (3905, -12300), "1.13": (4800, -8050)})
    el = [p for p in m.inst["punkty"] if w_zakresie(p) and p.get("mont") != "sufit" and OKNO[0] < p["xy"][0] < OKNO[2] and OKNO[1] < p["xy"][1] < OKNO[3]]
    px = _punkty(r, m, el, s)
    now = lambda p: "*" if "nowy" in str(p["kabel"]) else ""
    for p in el:
        ob = p["obwod"].replace("RA-", "") if p["obwod"].startswith("RA") else "SATEL" if p["rozdz"] == "SATEL" else "SELV"
        r.opis([p["id"] + now(p), ("podłoga" if p.get("mont") == "posadzka" else f"h {p['z'] / 10:.0f}") + f" • {ob}"], px[p["id"]], s, 1.8, KOLOR[p["br"]], 4.2, None, kier=KIER.get(p["id"]), maxr=60)
    W = r.wymiary
    W([-13185, -12890, -12270, -11280, -10970, -9850, -8975], 1850, s, "y", 2160)
    W([2635, 3590, 4230, 6180, 6600], -10300, s, "x", -9600, strona=-1)
    W([-8825, -8250, -8100, -7800, -7015], 6680, s, "y", 6305, strona=-1)
    n8 = next(q for q in m.inst["napedy"] if q["id"] == "N8")
    R.sym_prost(r, n8["xy"], 180, s, "M", "E-STEROWANIE", 4.4, 2.4)
    r.opis(["N8 karnisz", "230 V • Q06"], n8["xy"], s, 1.8, "E-STEROWANIE", 5, None, kier=[250, 270, 230])
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    for xx, ids in ((24, ["S-GN1", "S-GN2", "S-GN1-IP44", "S-3F"]), (92, ["S-KL1", "S-PN", "S-T", "S-KT"]), (160, ["S-ZALANIE", "S-NAPED"])):
        R.legenda(r, xx, 64, ids, krok=5.6, tytul="")
    pod, obw = m.inst["podlaczenia"], {c["id"]: c for c in m.inst["obwody"]}
    wi = []
    for p in sorted([p for p in m.inst["punkty"] if w_zakresie(p) and p.get("mont") != "sufit"], key=lambda p: (p["br"], p["id"])):
        c = obw.get(p["obwod"])
        wi.append([p["id"] + now(p), pod.get(p["id"], {}).get("funkcja", p["opis"])[:96], "podł." if p.get("mont") == "posadzka" else f"{p['z'] / 10:.0f}", p["obwod"].replace("RA-", "") if c else "—", c["prot"].replace("RCBO ", "") if c else "SELV" if "SELV" in p["obwod"] or "24 V" in p["obwod"] else "SATEL", str(p["kabel"]).replace(" (nowy)", "*"), p["dl_m"]])
    x, w = 376, 208
    y = r.tabela(x, 387, [("ID", 14), ("Funkcja", w - 78), ("h", 10), ("Obw.", 11), ("Zab.", 14), ("Kabel", 21), ("m", 8)], wi, 1.9, .75, "PUNKTY")
    P = kontrola.Kontrola(m).w["moce_typowe"]
    wi = []
    for c in m.inst["obwody"]:
        g = [p["id"] for p in m.inst["punkty"] if p["obwod"] == c["id"] and p["id"] in P]
        if g and any(w_zakresie(p) for p in m.inst["punkty"] if p["id"] in g):
            mo = sum(P[q] for q in g)
            wi.append([c["id"].replace("RA-", ""), " + ".join(g), przecinek(mo, 1), przecinek(int("".join(z for z in c["prot"].split("B")[-1].split(" ")[0] if z.isdigit())) * .23 * (1 if "3P" not in c["prot"] else 3), 1)])
    h = (len(wi) + 1) // 2
    k_ = [("Obw.", 12), ("Punkty", 58), ("kW", 14), ("maks.", 18)]
    r.tabela(x, y - 4, k_, wi[:h], 1.9, .7, "MOC JEDNOCZESNA — TYPOWA, ZAŁOŻONA [kW]")
    r.tabela(x + 105, y - 4, k_, wi[h:], 1.9, .7, " ")
    uwagi(r, 24, 34, 340, ["1. W KL25, HA1, GN17, GN21 i GN82 wysokość i położenie wynikają z mebla: puszki wyprowadzić w ścianie, zapas przewodu 1,5 m w kanale lub za cokołem.", "2. Trasa do półwyspu w rurze pod posadzką — przed wylewką. Rysunek koordynacyjny: projekt rev3 podpisuje osoba z uprawnieniami."], 1.9, tytul=None)
    return r


# ================================================================= P4-13
def _schemat(r, x, y):
    """Schemat działania przycisków: co naciskam → wejście → moduł → wyjście → światło. Papier, mm."""
    L = {"layer": "X-RAMKA", "lineweight": 18}
    H = 8.2

    def pole(xx, yy, w, t, t2=None, rgb=None):
        if rgb:
            h = r.p.add_hatch(dxfattribs={"layer": "W-WYPELNIENIE"})
            h.rgb = rgb
            h.paths.add_polyline_path([(xx, yy), (xx + w, yy), (xx + w, yy + H - 1.4), (xx, yy + H - 1.4)])
        r.p.add_lwpolyline([(xx, yy), (xx + w, yy), (xx + w, yy + H - 1.4), (xx, yy + H - 1.4)], close=True, dxfattribs=L)
        r.pt(t, xx + 1.4, yy + (3.5 if t2 else 2.3), 2.0, gr=True)
        if t2:
            r.pt(t2, xx + 1.4, yy + .9, 1.7)
    K = [("KL25.1 + KL26.1", "krótko", "IO1.DI05", "IO1.DO01", "Ku1 blat, 5 opraw", "230 V, przekaźnik"), ("", "przytrzymanie", "IO1.DI05", "IO1.DO13", "Ku4 główne, 2 oprawy", "230 V, przekaźnik"), ("KL25.2", "krótko / ściemnianie", "PWM1.IN3", "PWM1.CH6", "Ku2 półwysep", "24 V, PWM"), ("KL25.3", "krótko", "PWM1.IN5", "PWM1.CH7", "Ku6 kącik i wnęka", "24 V, PWM"),
         ("", "przytrzymanie", "PWM1.IN5", "PWM1.CH4–5", "Ku3 cokół, 30 %", "24 V, PWM"), ("KL25.4 + KL26.2", "krótko", "IO1.DI06", "IO1.DO01, DO13", "Ku1, Ku4 wyłącz", "lokalnie"), ("", "ten sam styk", "PWM1.IN6", "PWM1.CH4–7", "Ku2, Ku3, Ku6 wyłącz", "lokalnie")]
    xs = (x, x + 36, x + 70, x + 98, x + 134)
    for t, xx in zip(("Klawisz", "Naciśnięcie", "Wejście", "Wyjście", "Światło"), xs):
        r.pt(t, xx, y + 1.5, 2.2, gr=True)
    for i, (a, b_, c, d, e, f) in enumerate(K):
        yy = y - (i + 1) * H
        if a:
            pole(xs[0], yy, 32, a, None, (238, 232, 221))
        kol = (226, 234, 240) if "IO1" in c else (232, 238, 224)
        pole(xs[1], yy, 30, b_)
        pole(xs[2], yy, 24, c, None, kol)
        pole(xs[3], yy, 32, d, None, kol)
        pole(xs[4], yy, 44, e, f, (255, 244, 214))
        for q, p in ((xs[0] + 32, xs[1]), (xs[1] + 30, xs[2]), (xs[2] + 24, xs[3]), (xs[3] + 32, xs[4])):
            if a or q != xs[0] + 32:
                r.p.add_line((q, yy + 3.4), (p, yy + 3.4), dxfattribs={"layer": "E-STEROWANIE", "lineweight": 25})
    return y - len(K) * H


def p13(m):
    s = 50
    r = ark("P4-13", "Oświetlenie i sterowanie", "Układ opraw, działanie klawiszy, zasilacze i przewody, obliczenia natężenia; podstawowe funkcje działają w modułach, bez sieci i bez Home Assistant", "1:50, 1:10", m, br="Elektryka")
    ok = (2100, -13700, 11700, -6700)
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=DEK + ("OSW-",), x=24, y=238, okno=ok, osie=False)
    o = Oswietlenie(m)
    for l in m.inst["led"]:
        if l["pom"] in ("1.10", "1.11", "1.13"):
            for a, c in l["linie"]:
                r.linia(a[:2], c[:2], "O-LED", lineweight=50)
    op = [q for q in m.inst["oprawy"] if q["pom"] in ("1.10", "1.11", "1.13")]
    for q in op:
        R.sym_oprawa(r, q, s)
    vid = set()
    for q in op:
        g = q["id"].rstrip("abcde")
        r.opis([q["id"]], q["xy"], s, 1.8, "O-OPRAWA", 2.6, None, kier={"Ku2": [90, 270], "J1": [60, 45]}.get(g, [0, 45]))
        vid.add(g)
    for i, p, k in (("Ku3", (3261, -12900), [0, 20]), ("Ku6", (3300, -9330), [90, 80]), ("J2", (9000, -9100), [60, 45]), ("J3", (8300, -13100), [90]), ("KL25, HA1", (6600, -9640), [250, 270]), ("KL26", (3200, -13185), [90, 80])):
        r.opis([i], p, s, 1.8, "E-STEROWANIE" if i.startswith("K") and "L" in i else "O-OPRAWA", 3, None, kier=k, tlo=True)
    r.pt("Oprawy, LED i przyciski   1:50", 24, 381, 2.6, gr=True)
    yk = _schemat(r, 220, 372)
    r.pt("Działanie klawiszy — wszystko w modułach R-AUT", 220, 381, 2.6, gr=True)
    wstaw(r, "14_panel_tablet_wlacznik", 220, yk - 5, 88, "Panel przy schodach: KL25 i tablet")
    wi = [["J3 zasłona", "PWM1.CH3", "21"], ["Ku2 półwysep", "PWM1.CH6", "27"], ["Ku3 cokoły", "PWM1.CH4–5", "19"], ["Ku6 kącik", "PWM1.CH7", "11"], ["Razem", "LZ2, 150 W", "78"]]
    r.tabela(312, yk - 5, [("LZ2 — 24 V", 34), ("Kanał", 30), ("W", 12)], wi, 2.0, 1.0, "OBCIĄŻENIE ZASILACZA")
    uwagi(r, 312, yk - 51, 84, ["LZ2 obciążony w 52 %. PWM1: strona CH5–8 ok. 2 A z 10 A.", "Spadek napięcia do Ku2: 13 m, 2 × 2,5 mm², ok. 0,2 V (1 %)."], 2.0, tytul=None, odst=.8)
    wstaw(r, "21_wieczor_gotowanie", 24, 232, 94, "Scena Gotowanie")
    wstaw(r, "22_wieczor_kolacja", 122, 232, 94, "Scena Kolacja")
    W = [q for q in wiersze_podlaczen(m) if q["rodz"] == "oświetlenie"]
    wi = []
    for q in W:
        wi.append([q["id"], q["funkcja"], q["h"], q["obw"].replace("RA-", ""), q["przewod"], str(q["kabel"]).replace(" (nowy)", "*"), str(q["dl"]), q["ster"].split(" (")[0]])
    yt = r.tabela(24, 164, [("ID", 12), ("Oprawa", 100), ("h", 12), ("Obw.", 12), ("Przewód", 44), ("Kabel", 22), ("m", 8), ("Wyjście", 30)], wi, 1.9, .8, "OPRAWY I PRZEWODY (* kabel nowy względem rev2)")
    x, w = 404, 180
    pe = "Pełne (Goście / sprzątanie)"
    st = [o.strefy(n) for n in (pe, "Gotowanie", "Kolacja")]
    wi = [[a["strefa"], f"{a['cel'][0]} / {a['cel'][1]}".replace(".", ",") if a["cel"] else "—"] + [f"{q['Em']} / {q['U0']:.2f}".replace(".", ",") for q in (a, c, d)] for a, c, d in zip(*st) if a["pom"] in ("1.11", "1.10", "1.13")]
    y = r.tabela(x, 386, [("Em [lx] / U0", 84), ("Cel", 24), ("Pełne", 24), ("Gotow.", 24), ("Kolacja", 24)], wi, 2.0, 1.0, "OBLICZENIA   MF 0,8; ρ 0,5")
    sn = list(m.inst["sceny"])
    wi = [[g.rstrip("ab")] + [f"{round(m.inst['sceny'][n].get(g, 1.0) * 100)}" for n in sn] for g in ("Ku1a", "Ku4a", "Ku2", "Ku3", "Ku6", "J1", "J2", "J3", "J4a")]
    y = r.tabela(x, y - 4, [("Scena [%]", 30)] + [(n.split(" (")[0], 30) for n in sn], wi, 2.0, .8, "SCENY Z TABLETU (Home Assistant)")
    wi = [["Brak sieci lub HA", "działają wszystkie klawisze, ściemnianie Ku2, czujniki schodów i spiżarni; nie działają tablet i sceny"], ["Brak zasilania", "po powrocie światła zostają wyłączone; LZ-S i LZ-J włączają się same"], ["Przyciski", "4 + 2 klawisze 24 V, zestyk zwierny; KL26 równolegle na tych samych wejściach"], ["Ku4 na przekaźniku", "bez ściemniania: światło ogólne i do sprzątania; nastrój dają Ku2, Ku6, Ku3"], ["Tablet HA1", "8″, RJ45 PoE; kable C099 + C100; sceny, osłony, ogrzewanie"], ["Wspólny styk k4", "wejścia IO1 i PWM1 na jednym zasilaczu PS24; typ wejść obu płytek sprawdzić przy dostawie"]]
    y = r.tabela(x, y - 4, [("", 34), ("Działanie", w - 34)], wi, 2.0, 1.0, "NIEZAWODNOŚĆ")
    uwagi(r, x, y - 3, w, ["Konfiguracja czterech modułów ESPHome powstaje z tych samych danych co rysunek i przeszła walidację składni (ESPHome 2026.11.3). Nie była uruchomiona na sprzęcie."], 2.0)
    return r


# ================================================================= P4-14
def p14(m):
    s = 25
    r = ark("P4-14", "Koordynacja wod-kan i wentylacji", "Propozycje zmian do PW IS: pion S1, woda i odpływ stacji robota, wywiew spiżarni; pozostałe podejścia bez zmian — potwierdza projektant instalacji", "1:25", m, br="Instalacje sanitarne")
    plan(r, m, s, tlo=True, posadzki=False, kresk=False, bez=DEK + ("MEB-",), pom={"1.11": (3905, -12300), "1.13": (4950, -8050)})
    for p in m.inst["wodkan"]:
        R.sym_okrag(r, (p["xy"][0] + (45 if p["rot"] == 90 else 0), p["xy"][1] - (45 if p["rot"] == 0 else 0)), s, {"ZW": "Z", "CW": "C", "K": "K"}[p["medium"]], "S-WODKAN", 1.6, 1.4)
    r.m.add_lwpolyline([(2000, -9150), (10100, -9150)], dxfattribs={"layer": "S-WODKAN", "linetype": "KRESKOWA", "lineweight": 50})
    r.m.add_lwpolyline([(7020, -8620), (7020, -9150)], dxfattribs={"layer": "S-WODKAN", "lineweight": 50})
    r.m.add_lwpolyline([(4545, -8760), (4545, -8650), (4900, -8650), (4900, -9050), (6860, -9050), (6860, -8620)], dxfattribs={"layer": "S-WODKAN", "lineweight": 25})
    r.lam([(5300, -8825), (5650, -8825), (5650, -8600), (5300, -8600)], "K-KOLIZJA", True, linetype="KRESKOWA", lineweight=35)
    r.m.add_lwpolyline([(5300, -8712), (4710, -8712)], dxfattribs={"layer": "K-KOLIZJA", "lineweight": 25})
    r.lam([(4770, -8690), (4710, -8712), (4770, -8734)], "K-KOLIZJA")
    for w in m.inst["wentylacja"]:
        if w["pom"] in ZAKRES and w["typ"] != "TE-KN-160":
            R.sym_went(r, w["xy"], s, w["rodzaj"])
            r.opis([w["id"], f"{w['rodzaj']} {w['q']} m³/h"], w["xy"], s, 1.8, "S-WENTYLACJA", 3.6, None, kier=[0, 180, 270])
    r.m.add_circle((2870, -12270), 75, dxfattribs={"layer": "S-WENTYLACJA"})
    for t, p, w_, k in ((["S1 wg PW IS:", "22 cm w świetle drzwi"], (5475, -8712), "K-KOLIZJA", [0, 20]), (["S1 — propozycja (Z-3)"], (4540, -8760), "S-WODKAN", [100, 110, 90]), (["KB Ø110 pod posadzką (PW IS)"], (9300, -9150), "S-WODKAN", [270, 290]), (["RB-K DN 50 h 35 (Z-4)"], (7020, -8640), "S-WODKAN", [0]), (["RB-ZW 1/2″ h 50"], (6860, -8640), "S-WODKAN", [90, 100, 110]),
                        (["ZW 16 × 2 w warstwie EPS"], (5900, -9050), "S-WODKAN", [270, 260, 280]), (["Z1: ZW, CW, K — bez zmian"], (2700, -10970), "S-WODKAN", [0]), (["filtr RO w KA-6"], (2890, -9802), "S-WODKAN", [0]), (["okap Ø150, strop Ø220 (Z-7)"], (2910, -12270), "S-WENTYLACJA", [0]), (["KN-1.11 Ø160 (Z-7)"], (2640, -12830), "S-WENTYLACJA", [0])):
        r.opis(t, p, s, 1.8, w_, 4, None, kier=k, maxr=60)
    r.polnoc(364, 78, 5)
    r.podzialka(250, 58, 25, 3)
    x, w = 404, 180
    wi = [["Pion S1", "PW IS: x 5,30–5,65, zostawia 58 cm drzwi", "5 rur w jednym rzędzie, x 4,39–4,70, obudowa 31,5 × 13; odsadzka pod stropem do przepustu (5,45; −8,73)", "Z-3"], ["Woda do robota", "brak", "PE-RT 16 × 2 z S1, zawór 1/2″, filtr, h 50; za reduktorem ciśnienia", "Z-4"], ["Odpływ robota", "brak", "DN 50 do kolektora Ø110, syfon z zasypką albo suchy, h 35", "Z-4"], ["Wywiew 1.13", "20 m³/h", "50 m³/h przy pracy AirFryera", "Z-6"], ["Dopływ do 1.13", "—", "szczelina 10 mm pod drzwiami, 89 cm²", "—"], ["Okap", "bez otworów na K-2", "Ø150 w kominie, przepust Ø220, nawiew KN-1.11 otwierany z wentylatorem", "Z-7"], ["Ogrzewanie podłogowe", "pętle pod całą kuchnią", "bez pętli pod KB i ZS", "Z-10"]]
    y = r.tabela(x, 386, [("Element", 30), ("Jest w PW IS", 46), ("Propozycja", w - 88), ("Zgoda", 12)], wi, 2.1, 1.2, "ZMIANY")
    uwagi(r, x, y - 3, w, ["1. Przyłącza S1 i robota leżą w warstwach podłogi: zatwierdzić przed kanalizacją i styropianem.", "2. Trójnik na KB: spadek i rzędną kolektora sprawdzić z WK-01; podejście nie może się cofać do stacji.", "3. Żadnego nowego przebicia ścian ani stropu poza okapem. Rura ZW idzie pod posadzką w świetle drzwi D4.", "4. Czujniki zalania ZA04 i ZA05 zamykają zawór główny W7 przez centralę SATEL, bez udziału sieci.", "5. Lodówka i piekarnik mają drogę powietrza w cokole i nad zabudową; nie zasłaniać kratek KB-KR i ZS-KR."], 2.2, odst=1.2)
    return r


# ================================================================= P4-15
def p15(m):
    r = ark("P4-15", "Rejestr zgód projektantów", "Osobny rejestr spraw, których inwestor ani projektant wnętrz nie może zatwierdzić sam. Żadna pozycja nie jest zatwierdzona", "—", m)
    wi = [[z["id"], z["sprawa"], z["kto"], z["dlaczego"], z["rekomendacja"], z["alternatywa"], z["baza"], z["termin"], ""] for z in zgody()]
    y = r.tabela(24, 386, [("Nr", 10), ("Sprawa", 78), ("Kto zatwierdza", 46), ("Dlaczego", 88), ("Rekomendacja", 84), ("Bezpieczna alternatywa", 92), ("Co jest narysowane", 70), ("Termin", 46), ("Decyzja, data, podpis", 46)], wi, 2.1, 1.4, "REJESTR ZGÓD")
    uwagi(r, 24, y - 4, 366, ["1. Kolejność uzgodnień: najpierw Z-1, Z-2 i Z-3 (jedno pismo — ta sama ścianka i pion), potem Z-4, Z-7, Z-8, Z-9 przed zbrojeniem i posadzkami, na końcu Z-5, Z-6, Z-10, Z-11.",
                              "2. Bez żadnej zgody projekt stolarki i wyposażenia pozostaje ważny. Wyjątek: pion S1 (Z-3) — w położeniu z PW IS drzwi spiżarni mają 58 cm światła i któraś z dwóch zmian jest konieczna.",
                              "3. Podstawy i odniesienia do dokumentów: dane/rejestr_zgod.yaml oraz Zestawienia/rejestr_zgod.csv. Ostatnia kolumna jest pusta celowo."], 2.3, odst=1.4)
    return r


# ================================================================= P4-16
def ilosci(m):
    q, ok_ = {}, {}
    grupy = {"kuchnia": ("KA", "KB", "KC", "KD", "KK", "KS"), "spiżarnia": ("PW", "PN", "PE"), "schody": ("ZS",)}
    for g, cs in grupy.items():
        for k in cs:
            c = m.ciagi[k]
            for f in c.formatki:
                if isinstance(f["szer"], (int, float)):
                    q.setdefault(f["mat"], {}).setdefault(g, 0)
                    q[f["mat"]][g] += f["dl"] * f["szer"] * f["szt"] / 1e6
            for o in c.okucia:
                ok_.setdefault(o["okucie"], {}).setdefault(g, 0)
                ok_[o["okucie"]][g] += o["szt"]
    q.setdefault("B1", {})
    for g, p in (("kuchnia", "1.11"), ("spiżarnia", "1.13")):
        q["B1"][g] = q["B1"].get(g, 0) + sum(m.el(k).ob.obrys("z").area for k, z in m.zb["blaty"].items() if z["pom"] == p) / 1e6
    for mat in ("Ś7", "Ś9"):
        q[mat] = {"kuchnia": sum(max(z["rect"][2] - z["rect"][0], z["rect"][3] - z["rect"][1]) * (z["z"][1] - z["z"][0]) / 1e6 for z in m.zb["okladziny"].values() if z["mat"] == mat)}
    q.setdefault("F2", {}).setdefault("spiżarnia", 0)
    q["F2"]["spiżarnia"] += sum((p["rect"][2] - p["rect"][0]) * (p["rect"][3] - p["rect"][1]) * len(p["z"]) for p in m.zb["polki"].values()) / 1e6
    return q, ok_, list(grupy)


def p16(m):
    r = ark("P4-16", "Urządzenia, okucia, materiały", "Ilości netto z modelu i rozkroju; ceny podane tylko tam, gdzie je sprawdzono", "—", m)
    q, ok_, gr = ilosci(m)
    n = lambda d, g: przecinek(d[g], 1) if d.get(g) else "—"
    wi = [[k, m.mat[k]["nazwa"] + (", " + m.mat[k]["ncs"] if m.mat[k]["ncs"] != "—" else "")] + [n(q[k], g) for g in gr] for k in ("F4", "F1", "F2", "F3", "HPL", "HPL_C", "COK", "B1", "Ś7", "Ś9", "GRAFIT") if k in q]
    y = r.tabela(24, 386, [("Kod", 14), ("Materiał [m²]", 178), ("Kuchnia", 22), ("Spiżarnia", 22), ("Schody", 22)], wi, 2.2, 1.2, "MATERIAŁY (netto)")
    y = _tab_agd(r, m, 24, y - 5, 258, ("K-LOD", "K-PIEK", "K-PLYTA", "K-OKAP", "K-ZMYW", "K-ZLEW", "K-BATERIA", "K-FILTR", "K-EKSPRES", "K-MLYNEK", "K-CZAJNIK", "K-OPIEKACZ", "K-BLENDER", "P-CHLOD", "P-MIKRO", "P-AIRF", "P-ROBOT", "Z-STACJA", "Z-ROBOT", "Z-ODKURZ", "K-HOKER1"), "URZĄDZENIA — MODEL RZECZYWISTY CZY ZASTĘPCZY")
    wi = [[k] + [str(d.get(g, "—")) for g in gr] for k, d in ok_.items()]
    y2 = r.tabela(290, 386, [("Okucia [szt.]", 228), ("Kuchnia", 22), ("Spiżarnia", 22), ("Schody", 22)], wi, 2.2, 1.1, "OKUCIA")
    led = {l["id"]: sum(math.dist(a, c) for a, c in l["linie"]) / 1000 for l in m.inst["led"] if l["id"] in ("Ku3", "Ku6", "Sp2a", "Sp2b")}
    uwagi(r, 290, y2 - 4, 110 if y2 < 150 else 294, ["1. Profile LED: " + ", ".join(f"{k} {przecinek(v, 1)} m" for k, v in led.items()) + "; lampa Ku2 140 cm na zamówienie (profil Ø 30 z taśmą 24 V).",
                              "2. Konglomerat: dwie płyty 318,5 × 155. Z pierwszej blat półwyspu i jego bok, z drugiej blat ciągu zachodniego i kącika; plan cięcia — kamieniarz.", "3. Fornir: doliczyć ok. 15 % na dobór usłojenia. Ramę wnęki przyszłego legowiska wykonać z tego samego pakietu.",
                              "4. ZASTĘPCZY — bryła o gabarycie wzorcowym. Przed zamówieniem stolarki podać modele: lodówka, piekarnik, zmywarka, płyta, stacja robota, chłodziarka podblatowa.", "5. Rozkrój: Zestawienia/rozkroj.csv; bryły dla stolarza: Stolarka CAD (STEP)."], 2.2, odst=1.2)
    return r


REJ = {"P4-08": p08, "P4-09": p09, "P4-10": p10, "P4-11": p11, "P4-12": p12, "P4-13": p13, "P4-14": p14, "P4-15": p15, "P4-16": p16}
