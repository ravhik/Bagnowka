# -*- coding: utf-8 -*-
"""E6 — zestawienie materiałów, kosztorys, harmonogram, kalendarz pielęgnacji i rejestr zmian rev. F → G. Ilości z modelu e6.py i e6_naw.py; ceny jednostkowe to
szacunek brutto z robocizną (bez ofert), kwoty pozycji niezmienionych od rev. F przeniesione z tamtej rewizji."""
from collections import Counter

from shapely.ops import unary_union

import e6 as G
import e6_naw as N
import e6_osw as O
import e6_ros as RO

COST_F = 476          # tys. zł — suma rev. F


def qty():
    """Ilości robót i materiałów z geometrii modelu."""
    hard, beds, hedges, lawn = G.surfaces()
    b = unary_union(list(G.BEDS.values()))
    paved = unary_union([G.DRIVE, G.PASS, G.YARD, G.FPATH, G.LAND, G.BENCH_PAD, G.WPATH, G.TERR]).buffer(30)
    e = b.boundary.intersection(G.PLOT.buffer(-400)).difference(G.BLD.buffer(50)).difference(G.HEDGE_POLY.buffer(10)).difference(paved).length / 1000
    e += G.PLAY.boundary.difference(b.buffer(20)).length / 1000
    grys = unary_union([G.DRY, G.KBED]).area / 1e6
    sand = sum(G.cover()[k].get(c, 0) for k in ("GAJ", "GAJ2", "RS") for c in ("T7", "B2"))
    kora = b.area / 1e6 - grys - sand - G.BOR.area / 1e6
    cnt = Counter(c for c, p, _ in G.plantings())
    for c, n in G.POT_PLANTS.items():
        cnt[c] += n
    z = N.drip_zones()
    return dict(edge=e, grys=grys + sand, kora=kora * .05, lawn=lawn.area / 1e6, beds=b.area / 1e6, plants=cnt, bor=G.BOR.area / 1e6, hedge=G.HEDGES["Ż1"].length / 1000,
                drip=(z["wet"] * 2 + z["dry"] * 2 + z["hedge"] * 2 + len(G.TREES) * 6 + z["veg"] * 2.5 + z["fruit"] * 2), heads=len(N.build()), hard=hard)


def plants_cost(q):
    g = {"drzewa (14 szt.)": ("D1", "D3", "D4", "D6"), "żywopłot świerkowy": ("Z1",), "kosodrzewiny i krzewy": ("K3", "K4", "KR1", "KR2", "KR3", "KR4"), "trawy": ("T2", "T5", "T6", "T7"),
         "byliny, lawenda, zioła": ("B1", "B2", "L1", "H1"), "borówki, maliny, truskawki": ("O1", "O2", "O3")}
    return [(k, sum(q["plants"][c] for c in cs), sum(q["plants"][c] * RO.PRICE[c] for c in cs)) for k, cs in g.items()]


def cost():
    """[(pozycja, ilość, kwota tys. zł, zmiana wobec rev. F)]"""
    q = qty()
    pl = plants_cost(q)
    k = lambda v: round(v / 1000, 1)
    rows = [("nasyp i ziemia urodzajna", "ok. 315 + 69 m³", 33.0, "bez zmian"), ("podmurówka oporowa pod ogrodzeniem", "ok. 107 m", 37.0, "bez zmian"),
            ("kostka, dojście, podest, chodnik", "ok. 130 m²", 34.0, "bez zmian"), ("tarasy z polem pod jacuzzi", "72 m²", 46.0, "bez zmian"),
            ("pergola z LED, 3 roletami ZIP, promiennikiem i głośnikami", "10,25 × 4,11 m", 115.0, "bez zmian"), ("jacuzzi dmuchane, grill", "kpl.", 12.0, "bez zmian"),
            ("ogrodzenie frontowe, brama, furtka; panele 3D", "28 m + 107 m", 59.0, "bez zmian"), ("śmietnik, drewutnia, domek gospodarczy", "6,25 m", 18.0, "bez zmian"), ("ławka, 3 donice", "kpl.", 4.0, "rośliny donic przeniesione niżej"),
            ("szklarnia, 3 skrzynie, kompostownik, podpory malin", "kpl.", 12.0, "bez zmian"), ("skrzynia corten na truskawki 300 × 80 × 60", "1 szt.", 2.4, "nowa"), ("kwaśne podłoże borówek z wykopem i geowłókniną", f"{q['bor'] * .5:.1f} m³".replace(".", ","), 2.6, "nowe"),
            ("plac zabaw (wieża, huśtawka, zjeżdżalnia, kora)", "6,5 × 5,1 m", 14.0, "bez zmian")]
    rows += [(f"rośliny: {a}", f"{n} szt.", k(v), "nowa kompozycja") for a, n, v in pl]
    rows += [("obrzeża stalowe rabat i placu", f"{q['edge']:.0f} m", k(q["edge"] * 75), "dokładny pomiar; w rev. F tylko przy tarasie i placu"), ("ściółka z kory kompostowanej i grys", f"{q['kora']:.1f} m³ + {q['grys']:.0f} m²".replace(".", ","), k(q["kora"] * 260 + q["grys"] * 45), "nowa pozycja"),
             ("trawnik z rolki i robot", f"{q['lawn']:.0f} m²", 16.0, "−24 m² trawnika"), ("nawadnianie: zraszacze, 6 sekcji, linie kroplujące, pompa, sterowanie", f"{q['heads']} zraszaczy, ok. {q['drip'] / 10:.0f}0 m linii", 20.5, "+2 elektrozawory, linie S4 i S5"),
             ("oświetlenie ogrodu i frontu (bez kabli)", f"{len(O.PTS)} opraw, {len(O.LINES)} linii LED", 25.0, "−1 reflektor, nowe położenia"), ("słupki z gniazdami i kranami", "4 szt.", 6.0, "bez zmian")]
    return rows


MATERIALS = lambda q: [
    ("Płyty betonowe 120 × 60 × 8 i 60 × 40, jasnoszare", "dojście, podest, pod ławką, chodnik przy garażu", "46,6 m²"), ("Gres 2 cm 60 × 120, jasny beż-szary, R11", "tarasy", "72,3 m²"), ("Kostka betonowa 60 × 30 × 8, grafit", "podjazd, plac gospodarczy", "82,8 m²"),
    ("Aluminium RAL 7024 / czarne", "pergola, ogrodzenie frontowe, słupki, oprawy", "—"), ("Drewno olejowane (modrzew / sosna termo)", "ławka, wieża, skrzynia tarasowa, później ławy przy palenisku", "—"),
    ("Stal corten 3 mm", "3 skrzynie warzywne, skrzynia na truskawki, później misa ogniowa", "4 szt."), ("Płaskownik stalowy 150 × 3 mm, antracyt", "ukryte obrzeża wszystkich rabat i placu", f"{q['edge']:.0f} m"),
    ("Ciemna kora kompostowana 10/40", "rabaty (bez ostnicy i lawendy)", f"{q['kora']:.1f} m³".replace(".", ",")), ("Grys szary 8/16 i 2/8", "lawenda, zioła, ostnica, szałwia", f"{q['grys']:.0f} m²"), ("Żwir szaro-beżowy 8/16", "warzywnik, pas techniczny, opaska", "43,7 m²"),
    ("Kora sosnowa świeża", "tylko borówki", f"{q['bor'] * .08:.1f} m³".replace(".", ",")), ("Kora placowa 10/50, 30 cm", "plac zabaw", "33,0 m²")]

SCHEDULE = [  # nr, kiedy, prace, warunek
    ("1", "po stanie surowym zamkniętym, przed nasypem", "sondy PC i rowy solanki; kanalizacja deszczowa (odcinki przy drzewach z PE zgrzewanego), zbiornik ZD, drenaż RZ w nowym miejscu; woda, dolewka, rury osłonowe kabli", "odbiór i inwentaryzacja geodezyjna sieci"),
    ("2", "następne 2–3 tygodnie", "podmurówka oporowa, ogrodzenie boczne, nasyp warstwami 30 cm, ziemia urodzajna", "zgoda projektanta PB na rzędne przy granicy"),
    ("3", "IV–VIII", "taras, dojście, podjazd, pergola, kable i słupki SL, rurociągi 6 sekcji", "przed ciężkim sprzętem wytyczyć strefy sond"),
    ("4", "2 tygodnie przed sadzeniem", "obrzeża stalowe, wykopy pod drzewa i żywopłot, podłoże 1 : 1 z grysem, kwaśne podłoże borówek, linie kroplujące", "próba szczelności sekcji"),
    ("5", "druga połowa IX – X", "żywopłot świerkowy, graby, świdośliwy, kosodrzewiny, hortensje, lilaki, miskant, sesleria; cebulowe", "świerk najpóźniej 6 tygodni przed mrozem"),
    ("6", "IV następnego roku", "brzozy (brzozy źle znoszą jesienne przesadzanie), śmiałek, szałwia, kocimiętka, lawenda; plac zabaw", "podlewanie S5 od pierwszego dnia"),
    ("7", "V", "ostnica, truskawki, borówki, maliny; trawnik z rolki, robot", "po ostatnich przymrozkach (ok. 15–20 V)"),
    ("8", "V–VI", "reflektory na szpilkach ustawione wieczorem do gotowych grup; sceny", "kontrola olśnienia z okien i jacuzzi"),
    ("9", "rok 2–3", "dosadzenie wypadów, pierwsze cięcie żywopłotu w trapez; jacuzzi, szklarnia, donice, jeśli budżet rozłożony", "decyzja: ostnica czy preriowiec po dwóch zimach"),
    ("10", "kiedy dzieci wyrosną (ok. 10 lat)", "demontaż wieży i huśtawki, grys zamiast kory, misa ogniowa, ławy", "podkrzesanie brzóz do 3 m nad misą")]

CARE = [("II (druga połowa)", "ścięcie miskanta i śmiałka, wyczesanie seslerii; główne cięcie żywopłotu — przed 1 III; prześwietlenie borówek i świdośliwy"), ("III", "hortensje: 'Limelight' na 40–60 cm, 'Strong Annabelle' na 30–40 cm; nawóz; start nawadniania i kontrola filtra"),
        ("IV", "wyczesanie ostnicy, lekkie cięcie lawendy; pH podłoża borówek; start robota"), ("V", "wymiana wypadów ostnicy i szałwii; odchwaszczanie dywanów (najważniejsze w pierwszych 2 latach)"), ("VI", "cięcie lilaków po kwitnieniu; siatka na truskawki; nawóz do hortensji"),
        ("VII", "ścięcie szałwii i kocimiętki po pierwszym kwitnieniu; prześwietlanie brzóz (co 3–5 lat); siatka na borówki"), ("VIII", "cięcie lawendy; pod koniec miesiąca korekta żywopłotu po sprawdzeniu gniazd"), ("IX–X", "dosadzenia, cebulowe, nawóz jesienny bez azotu"),
        ("XI", "okrycie ostnicy stroiszem; ścięcie malin; przedmuchanie 6 sekcji sprężarką; robot i jacuzzi do garażu"), ("XII–I", "strząsanie mokrego śniegu z żywopłotu i kosodrzewin; trawy i hortensje zostają nieścięte")]
HOURS = [("cięcie żywopłotu (2 × w roku)", 6), ("trawy, hortensje, byliny", 12), ("odchwaszczanie (od 3. roku)", 14), ("owoce i warzywnik (bez zbiorów)", 20), ("nawadnianie, robot, oświetlenie", 6), ("jesień i zima", 6)]

CHANGES = [  # rejestr rev. F → G: (co, było, jest, dlaczego, arkusz)
    ("Żywopłot", "brak (miskant przy ogrodzeniu płd.)", "świerk pospolity formowany, 24,7 m, h 2,0–2,2, szer. 0,85; ściana płd. i zach. gaju", "osłona przez cały rok, ciemne tło dla kwiatów i białych pni", "E6-09"),
    ("Rabata płd.", "1,5 m na całej długości", "2,2 m (1,85 m długości) i 3,0 m (7,6 m)", "trzy piętra roślin przed żywopłotem i pas serwisowy", "E6-09"),
    ("Kompozycja rabaty płd.", "rząd miskanta, rząd kocimiętki i szałwii", "grupy: 'Mops', miskant ×3, 'Limelight' ×3, wstęga szałwii, sesleria; przerwy z widokiem na żywopłot", "koniec równoległych rzędów", "E6-09"),
    ("Gaj brzozowy", "bodziszek i miskant pod brzozami", "sesleria, ostnica, szałwia; bez miskanta i bodziszka", "lekki, jednolity dywan", "E6-10"),
    ("Brzozy", "pnie 2,0–2,1 m od granic", "2,2–2,4 m od granic", "korona po 20 latach ma ok. 6 m (w rev. F przyjęto za małe 5 m)", "E6-10"),
    ("Rabata zach. przy tarasie", "1,5 m, miskant i trzęślica", "2,5 m od narożnika tarasu do gaju: 'Pumilio', 'Strong Annabelle', miskant, sesleria", "osłona jacuzzi od płd.-zach., łagodne przejście taras–gaj", "E6-02"),
    ("Graby przy tarasie", "5 szt., 1,05 m od granicy, pod nimi śmiałek", "6 szt., 1,20 m od granicy, pod nimi sesleria", "szósty zamyka skośny widok na jacuzzi; korona po 20 latach mieści się w działce", "E6-02"),
    ("Graby na froncie", "4 × 'Fastigiata', cięte co roku", "3 × 'Frans Fontaine', bez cięcia", "jedna odmiana; docelowo 2,5 m zamiast 5–6 m", "E6-08"),
    ("Aleja przy dojściu", "hortensje i kosodrzewina na przemian", "lustrzane grupy: 'Mops' przy furtce, dalej 'Strong Annabelle', brzeg ze śmiałka", "spokojniejszy, formalny front", "E6-07"),
    ("Pod świdośliwą Lamarcka", "krąg ściółki Ø 1,4", "kwadrat 2,4 × 2,4 m ze śmiałkiem i krokusami", "zgodność rysunku z opisem, geometria ogrodu", "E6-08"),
    ("Rabata wsch.", "rząd trzcinnika i pojedyncze krzewy", "dwa powtórzone moduły: miskant – hortensje – kosodrzewina na seslerii; kocimiętka na końcu", "rytm grup, osłona okien 1.04 i 1.06", "E6-02"),
    ("Trawy", "trzcinnik, miskant, trzęślica, śmiałek", "sesleria (ogród), śmiałek (front), miskant i ostnica jako akcenty", "bez wrażenia kolekcji", "E6-02"),
    ("Zieleń zimozielona", "5 kosodrzewin, ok. 2,5 % rabat", "21 % rabat ozdobnych", "szkielet kompozycji zimą", "E6-12"),
    ("Truskawki", "brak", "skrzynia corten 300 × 80 × 60, 18 sadzonek, 3 odmiany", "zlecenie", "E6-11"),
    ("Borówki", "3 × 'Bluecrop' w skrzyni warzywnej", "2 × 'Duke', 2 × 'Bluecrop', 1 × 'Chandler' w osobnej kwaśnej rabacie wsch.", "skrzynia mieści tylko 2 dojrzałe krzewy", "E6-11"),
    ("Warzywnik", "7,3 × 7,5 m", "dodany pas 2,0 × 3,5 m na truskawki; trzecia skrzynia wraca do warzyw", "miejsce poza trasą rur", "E6-11"),
    ("Drenaż rozsączający RZ", "0,5 m od krawędzi rabaty", "1,8 m na północ", "teraz 2,8 m od żywopłotu i 1,4 m od krzewów", "E6-03"),
    ("Słupek SL2", "1,1 m od granicy", "0,8 m na północ, przed żywopłotem", "dostęp do gniazd", "E6-06"),
    ("Bariery korzeniowe", "przy grabach i świdośliwach", "tylko przy malinach; rury deszczowe przy drzewach z PE zgrzewanego", "ekran ogranicza korzenie w pasie 3 m; szczelna rura usuwa przyczynę", "E6-03"),
    ("Nawadnianie", "4 sekcje, 31 zraszaczy", "6 sekcji, 32 zraszacze", "osobno rośliny sucholubne oraz drzewa z żywopłotem", "E6-05"),
    ("Oświetlenie", "10 reflektorów drzew, 6 traw", "9 reflektorów drzew, 6 grup hortensji i traw, trzy poziomy jasności", "hierarchia i ciemne tło żywopłotu", "E6-06"),
    ("Model słońca", "skrzydło płd. jako dach płaski +4,28", "dach dwuspadowy z kalenicą +6,88 (PB A03, A07)", "błąd rev. F; wpływ na taras i trawnik, nie na front", "E6-08, E6-11"),
]
