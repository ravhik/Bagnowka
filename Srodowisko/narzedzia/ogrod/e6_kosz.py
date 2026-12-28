# -*- coding: utf-8 -*-
"""E6 — zestawienie materiałów, kosztorys, harmonogram, kalendarz pielęgnacji i rejestr zmian rev. G → H. Ilości z modelu e6.py i e6_naw.py; ceny jednostkowe to
szacunek brutto z robocizną (bez ofert). Kolumna „wobec rev. G” liczona z archiwalnego kosztorysu rev. G."""
from collections import Counter

from shapely.ops import unary_union

import e6 as G
import e6_naw as N
import e6_osw as O
import e6_ros as RO

import csv
from pathlib import Path

_G = Path(__file__).parent / "dane" / "E6_rev_G_kosztorys.csv"   # kopia z archiwum rev. G (Bagnowka_Archiwum/v1_przed_restrukturyzacja/Projekt wnetrz/_archiwum/E6_rev_G/CSV)
OLD = {r["Pozycja"]: float(r["tys. zł brutto (szacunek)"].replace(",", ".")) for r in csv.DictReader(open(_G, encoding="utf-8-sig"), delimiter=";")}
COST_G = round(sum(OLD.values()), 1)      # tys. zł — suma rev. G
RENAMED = {"szklarnia, 3 skrzynie, kompostownik": "szklarnia, 3 skrzynie, kompostownik, podpory malin", "rośliny: drzewa (13 szt.)": "rośliny: drzewa (14 szt.)", "rośliny: borówki, truskawki": "rośliny: borówki, maliny, truskawki"}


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
    g = {"drzewa (13 szt.)": ("D1", "D3", "D4"), "żywopłot świerkowy": ("Z1",), "kosodrzewiny i krzewy": ("K3", "K4", "KR1", "KR2", "KR3", "KR4"), "trawy": ("T2", "T5", "T6", "T7"),
         "byliny, lawenda, zioła": ("B1", "B2", "L1", "H1"), "borówki, truskawki": ("O1", "O3")}
    return [(k, sum(q["plants"][c] for c in cs), sum(q["plants"][c] * RO.PRICE[c] for c in cs)) for k, cs in g.items()]


def cost():
    """[(pozycja, ilość, kwota tys. zł, zmiana wobec rev. G)]"""
    q = qty()
    pl = plants_cost(q)
    k = lambda v: round(v / 1000, 1)
    rows = [("nasyp i ziemia urodzajna", "ok. 315 + 69 m³", 33.0, "bez zmian"), ("podmurówka oporowa pod ogrodzeniem", "ok. 107 m", 37.0, "bez zmian"),
            ("kostka, dojście, podest, chodnik", "ok. 130 m²", 34.0, "bez zmian"), ("tarasy z polem pod jacuzzi", "72 m²", 46.0, "bez zmian"),
            ("pergola z LED, 3 roletami ZIP, promiennikiem i głośnikami", "10,25 × 4,11 m", 115.0, "bez zmian"), ("jacuzzi dmuchane, grill", "kpl.", 12.0, "bez zmian"),
            ("ogrodzenie frontowe, brama, furtka; panele 3D", "28 m + 107 m", 59.0, "bez zmian"), ("śmietnik, drewutnia, domek gospodarczy", "6,25 m", 18.0, "bez zmian"), ("ławka, 3 donice", "kpl.", 4.0, "rośliny donic przeniesione niżej"),
            ("szklarnia, 3 skrzynie, kompostownik", "kpl.", 11.5, ""), ("skrzynia corten na truskawki 300 × 80 × 60", "1 szt.", 2.4, "nowa"), ("kwaśne podłoże borówek z wykopem i geowłókniną", f"{q['bor'] * .5:.1f} m³".replace(".", ","), 2.6, "nowe"),
            ("plac zabaw (wieża, huśtawka, zjeżdżalnia, kora)", "6,5 × 5,1 m", 14.0, "bez zmian")]
    rows += [(f"rośliny: {a}", f"{n} szt.", k(v), "nowa kompozycja") for a, n, v in pl]
    rows += [("obrzeża stalowe rabat i placu", f"{q['edge']:.0f} m", k(q["edge"] * 75), "dokładny pomiar; w rev. F tylko przy tarasie i placu"), ("ściółka z kory kompostowanej i grys", f"{q['kora']:.1f} m³ + {q['grys']:.0f} m²".replace(".", ","), k(q["kora"] * 260 + q["grys"] * 45), "nowa pozycja"),
             ("trawnik z rolki i robot", f"{q['lawn']:.0f} m²", 16.0, "−24 m² trawnika"), ("nawadnianie: zraszacze, 7 sekcji, linie kroplujące, pompa, sterowanie", f"{q['heads']} zraszaczy, ok. {q['drip'] / 10:.0f}0 m linii", 24.0, "+2 elektrozawory, linie S4 i S5"),
             ("oświetlenie ogrodu i frontu (bez kabli)", f"{len(O.PTS)} opraw, {len(O.LINES)} linii LED", 16.0, "20 opraw zamiast 29, bez girlandy, modułów PWM i wzmacniaczy (szacunek)"), ("słupki z gniazdami i kranami", "4 szt.", 6.0, "bez zmian")]
    out = []
    for a, b, c, _ in rows:
        o = OLD.get(RENAMED.get(a, a))
        d = None if o is None else round(c - o, 1)
        out.append((a, b, c, "nowe" if d is None else ("bez zmian" if abs(d) < .05 else f"{d:+.1f}".replace(".", ",").replace("-", "−"))))
    return out


MATERIALS = lambda q: [
    ("Płyty betonowe 120 × 60 × 8 i 60 × 40, jasnoszare", "dojście, podest, pod ławką, chodnik przy garażu", "46,6 m²"), ("Gres 2 cm 60 × 120, jasny beż-szary, R11", "tarasy", "72,3 m²"), ("Kostka betonowa 60 × 30 × 8, grafit", "podjazd, plac gospodarczy", "82,8 m²"),
    ("Aluminium RAL 7024 / czarne", "pergola, ogrodzenie frontowe, słupki, oprawy", "—"), ("Drewno olejowane (modrzew / sosna termo)", "ławka, wieża, skrzynia tarasowa, później ławy przy palenisku", "—"),
    ("Stal corten 3 mm", "3 skrzynie warzywne, skrzynia na truskawki, później misa ogniowa", "4 szt."), ("Płaskownik stalowy 150 × 3 mm, antracyt", "ukryte obrzeża wszystkich rabat i placu", f"{q['edge']:.0f} m"),
    ("Ciemna kora kompostowana 10/40", "rabaty (bez preriowca i lawendy)", f"{q['kora']:.1f} m³".replace(".", ",")), ("Grys szary 8/16 i 2/8", "lawenda, zioła, preriowiec, szałwia", f"{q['grys']:.0f} m²"), ("Żwir szaro-beżowy 8/16", "warzywnik, pas techniczny, opaska", "43,7 m²"),
    ("Kora sosnowa świeża", "tylko borówki", f"{q['bor'] * .08:.1f} m³".replace(".", ",")), ("Kora placowa 10/50, 30 cm", "plac zabaw", "33,0 m²")]

SCHEDULE = [  # nr, kiedy, prace, warunek
    ("1", "po stanie surowym zamkniętym, przed nasypem", "sondy PC i rowy solanki; studnia; kanalizacja deszczowa (odcinki przy drzewach z PE zgrzewanego), zbiornik ZD, drenaż RZ w nowym miejscu; linia do kranu ZO2, komora NAW, rury osłonowe kabli", "odbiór i inwentaryzacja geodezyjna sieci"),
    ("2", "następne 2–3 tygodnie", "podmurówka oporowa, ogrodzenie boczne, nasyp warstwami 30 cm, ziemia urodzajna", "zgoda projektanta PB na rzędne przy granicy"),
    ("3", "IV–VIII", "taras, dojście, podjazd, pergola, kable i słupki SL, pętle 7 sekcji", "przed ciężkim sprzętem wytyczyć strefy sond"),
    ("4", "2 tygodnie przed sadzeniem", "obrzeża stalowe, wykopy pod drzewa i żywopłot, podłoże 1 : 1 z grysem, kwaśne podłoże borówek, linie kroplujące", "próba szczelności sekcji"),
    ("5", "druga połowa IX – X", "żywopłot świerkowy, graby, świdośliwa, kosodrzewiny, hortensje, lilaki, miskant, sesleria; cebulowe", "świerk najpóźniej 6 tygodni przed mrozem"),
    ("6", "IV następnego roku", "brzozy (brzozy źle znoszą jesienne przesadzanie), śmiałek, preriowiec, szałwia, kocimiętka, lawenda; plac zabaw", "podlewanie S5 od pierwszego dnia"),
    ("7", "V", "truskawki, borówki; trawnik z rolki, robot", "po ostatnich przymrozkach (ok. 15–20 V)"),
    ("8", "V–VI", "reflektory na szpilkach ustawione wieczorem do gotowych grup; sceny", "kontrola olśnienia z okien i jacuzzi"),
    ("9", "rok 2–3", "dosadzenie wypadów, pierwsze cięcie żywopłotu w trapez; jacuzzi, szklarnia, donice, jeśli budżet rozłożony", "przegląd wypadów po dwóch zimach"),
    ("10", "kiedy dzieci wyrosną (ok. 10 lat)", "demontaż wieży i huśtawki, grys zamiast kory, misa ogniowa, ławy", "podkrzesanie brzóz do 3 m nad misą")]

CARE = [("II (druga połowa)", "ścięcie miskanta, śmiałka i preriowca, wyczesanie seslerii; główne cięcie żywopłotu — przed 1 III; prześwietlenie borówek i świdośliwy 'Obelisk'"), ("III", "hortensje: 'Limelight' na 40–60 cm, 'Strong Annabelle' na 30–40 cm; nawóz; start nawadniania i kontrola filtra"),
        ("IV", "lekkie cięcie lawendy; pH podłoża borówek; start robota"), ("V", "wymiana wypadów szałwii; odchwaszczanie dywanów (najważniejsze w pierwszych 2 latach)"), ("VI", "cięcie lilaków po kwitnieniu; siatka na truskawki; nawóz do hortensji"),
        ("VII", "ścięcie szałwii i kocimiętki po pierwszym kwitnieniu; prześwietlanie brzóz (co 3–5 lat); siatka na borówki"), ("VIII", "cięcie lawendy; pod koniec miesiąca korekta żywopłotu po sprawdzeniu gniazd"), ("IX–X", "dosadzenia, cebulowe, nawóz jesienny bez azotu"),
        ("XI", "wyłączenie sezonu, spust i przedmuchanie 7 sekcji sprężarką, filtry i pompa zbiornika do garażu; robot i jacuzzi do garażu"), ("XII–I", "strząsanie mokrego śniegu z żywopłotu i kosodrzewin; trawy i hortensje zostają nieścięte")]
HOURS = [("cięcie żywopłotu (2 × w roku)", 6), ("trawy, hortensje, byliny", 12), ("odchwaszczanie (od 3. roku)", 14), ("owoce i warzywnik (bez zbiorów)", 18), ("nawadnianie, robot, oświetlenie", 6), ("jesień i zima", 6)]

CHANGES = [  # rejestr rev. K → O: (co, było, jest, dlaczego, arkusz)
    ("Sterowanie światłem", "12 grup ściemnianych, 3 moduły PWM, wzmacniacze przy zasilaczach", "10 grup włącz / wyłącz na przekaźnikach RG/IO1", "decyzja inwestora 28.12.2026 (P-286): oprawy z własnymi zasilaczami, boneIO tylko włącza obwody", "E6-06"),
    ("Zasilanie opraw", "zasilacz 240 W w RG i lokalne ze wzmacniaczem PWM, sygnał Cat.6", "oprawy 230 V z zasilaczem w środku; przy taśmach i drzewach mały zasilacz 24 V obok", "mniej urządzeń, wymiana bez ingerencji w rozdzielnicę", "E6-06, E6-04"),
    ("Strumienie opraw", "450–300 lm i taśmy 400–700 lm/m, używane po 5–60 %", "300–100 lm i taśmy 200–350 lm/m", "bez ściemniania pełna moc ma dawać to samo wieczorne światło", "E6-06"),
    ("Pergola", "taśma w dwóch belkach na jednym kanale i girlanda", "każda belka osobno, bez girlandy", "jedna belka na co dzień, dwie na przyjęcie; girlanda powielała taśmę", "E6-04, E6-06"),
    ("Hortensje i trawy", "6 reflektorów i 3 grzybki", "bez opraw, puste rury z pilotem do tych miejsc", "decyzja inwestora: dołożyć później, jeśli będzie za ciemno", "E6-06"),
    ("Szklarnia", "taśma 24 V 3,2 m ze słupka SL4", "zwykła oprawa IP65 230 V, włączana razem z drzewami", "tańszy sposób, bez osobnego zasilacza", "E6-06"),
    ("Włączanie światła (rev. M)", "sceny na ruch bez czujki", "czujka PIR09 przy wejściu, zmierzch liczony w module, klawisz „Ogród” zamiast „Jacuzzi”", "P-301, P-302: każde światło ma ustalony sposób włączania", "E6-06"),
    ("Drenaż deszczówki (rev. M)", "5,2 × 2,0 × 0,12 m, ok. 1,2 m³", "9,0 × 2,0 × 0,42 m, 7,2 m³", "P-305: poprzedni nie mieścił ulewy przy pełnym zbiorniku", "E6-03"),
    ("Pompa deszczówki (rev. M)", "2,5 m³/h przy 4,2 bar", "2,5 m³/h przy co najmniej 4,8 bar, naczynie 24 l", "P-306: zapas dla sekcji S2 i mały przepływ S6", "E6-05"),
    ("Źródło wody (rev. N)", "zbiornik 6 m³ z dolewką z wodociągu, 3 krany, w tym przy drewutni", "zbiornik 5 m³ uzupełniany ze studni; kran przy szklarni ze studni, przy grillu i w garażu z wodociągu za podlicznikiem", "decyzja inwestora 28.12.2026 (P-308): ogród bez wody domowej", "E6-03, E6-05, E6-06"),
    ("Sekcje (rev. N)", "rury gałęziowe, 1 rura do sekcji", "każda sekcja w zamkniętej pętli; pompa zbiornika co najmniej 4,5 bar", "decyzja inwestora 28.12.2026 (P-309): równe ciśnienie na zraszaczach", "E6-05"),
    ("Pętle i zraszacze (rev. O)", "6 sekcji do 2,4 m³/h, 32 zraszacze, dwie rury pod podjazdem", "7 sekcji do 1,4 m³/h, 35 zraszaczy, osobne pętle rabat od zachodu i wschodu, nic pod podjazdem; pompa 1,8 m³/h", "decyzja inwestora (P-312): dokładniejszy układ, dopasowany do wydajności studni", "E6-05"),
    ("Komora NAW (rev. N)", "studzienka 60 × 40 na krawędzi zbiornika", "komora 80 × 120 obok zbiornika: zawory, filtry, naczynia, spusty, przyłącza sprężarki", "serwis przed sezonem i po nim w jednym miejscu", "E6-03, E6-11"),
    ("Głośnik (rev. N)", "2 głośniki w pergoli i 2 na elewacji", "1 głośnik w belce pergoli", "decyzja inwestora 28.12.2026 (P-311)", "E6-06"),
]
