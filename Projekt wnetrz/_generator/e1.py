# -*- coding: utf-8 -*-
"""E1 — brief i etapy: program funkcjonalny (kto, co, gdzie, ile przechowywania), rozstrzygnięcia K1–K26 i D-E0-1…7,
plan etapów realizacji (etap I ≤ 500 tys. zł) i kosztorys wskaźnikowy: materiały / robocizna wykonawcy / wariant z pracą własną.
Ceny brutto (materiały VAT 23 %, usługi VAT 8 % — budynek < 300 m² p.u.), poziom IV kw. 2026, rynek podlaski; dokładność ±20 %.
Wynik: CSV/E1_*.csv, E1_brief_i_etapy.pdf."""
import csv
import html
import json
import subprocess

import src

OUT = src.OUTP
E0 = json.loads((src.DATA / "e0.json").read_text(encoding="utf-8"))
AREA = {r[0]: r[5] for r in E0["rooms"]}          # pow. w obrysie (bez przestrzeni instalacyjnej) — do ilości posadzek
esc = lambda s: html.escape(str(s))
zl = lambda v: f"{v:,.0f}".replace(",", " ")

# ================================================================ 1. program funkcjonalny
PROGRAM = [
    ("1.01", "wszyscy, goście", "wejście reprezentacyjne, odłożenie kluczy/torebki, przejrzenie się", "konsola podwieszana z szufladą, pufa, pionowe lustra LED (pełna postać), okładzina ścian, panel alarmowy, gniazdo odkurzacza",
     "konsola 0,8–1,0 mb (szuflada na klucze)", "lustro niczym nieprzedzielone; okładzina zmywalna; drzwi szklane do holu — opcja (R-28)", "I: posadzka, oświetlenie ogólne; II: konsola, lustra, okładzina"),
    ("1.12", "5 domowników (wejście codzienne z garażu)", "zdejmowanie butów i kurtek, siedzisko, kaski, plecaki", "szafy zamknięte z uchwytami, otwarte wieszaki, siedzisko, szuflady na buty, LED w szafach, drzwi przesuwne",
     "≈4,0 mb zabudowy h 2,4–2,6 (rozdz. 2)", "szuflady na buty głęb. ≥ 35 cm, prowadnice ≥ 40 kg, dno 18 mm", "I (lub II przy pełnej robociźnie)"),
    ("1.11", "1–2 osoby gotują codziennie; dzieci jedzą przy półwyspie", "gotowanie, kawa, posiłki przy półwyspie (3 hokery), segregacja", "wariant 1: ciąg zach. 4,2 m (60|40|60|80 zlew|60 zmyw.|60 indukcja|60), wysoka zabudowa płn. (lodówka Haier 70 we wnęce ≤ 80, cargo 30, piekarnik w słupku, ukryte drzwi spiżarni), półwysep 240 × 90–100 (3 × 80 po 3 szuflady)",
     "≈14 szuflad w ciągu + 9 w półwyspie; segregacja 4 frakcje", "ekspres Solis przy zlewie, robot planetarny na blacie, miski psa, parapet O1 +1,05", "I"),
    ("1.13", "domownicy", "zapasy, małe AGD, 2. lodówka", "regały 5 poziomów, blat 1,2 m na mikrofalówkę i AirFryer, mała lodówka, mop", "≈30–35 mb półek", "drzwi do środka licowane z zabudową kuchni (K18)", "I: regały systemowe; II: zabudowa"),
    ("1.10", "5 os. na co dzień, 10–15 przy przyjęciach", "posiłki, prace plastyczne, planszówki, komunikacja, schody", "stół rozkładany 6 → 12–15 os., 6 krzeseł obrotowych, lampa nad stołem, wideodomofon, tablet HA1, zabudowa pod schodami (szafa gosp., robot, legowisko psa)",
     "pod schodami ≈2,3 mb (h 1,0–3,0)", "przejścia ≥ 90 cm wokół stołu także po rozłożeniu (E2)", "I: posadzka, schody, balustrada; II: zabudowa pod schodami"),
    ("1.09", "cała rodzina wieczorem", "TV 85 → 98\", muzyka (amplituner + kolumny), kominek", "sofa z szezlongiem przy oknie, fotel obrotowy, stolik, ściana TV z płytką zabudową i LED, szafka RTV na nóżkach, kominek narożny, choinka, fikus",
     "szafka RTV ≈2,4 mb + zamknięta zabudowa na dokumenty/gry/koce", "bez oczek nad sofą; gniazda po obu stronach sofy", "I: posadzka, LED zasłon; II: kominek, ściana TV; III: nowa sofa"),
    ("1.08", "domownicy i goście", "WC dzienne", "WC wiszące, umywalka prostokątna podblatowa/zintegrowana z miejscem na mydło i telefon, szafka nad stelażem, lustro LED + płytki ryflowane",
     "szafka podumywalkowa + nad stelażem", "płytki do połowy wysokości", "I"),
    ("1.05", "rodzice, rano i wieczorem", "prysznic, makijaż, golenie", "kabina uchylna ≥ 100, 2 umywalki z blatem, szafka podwieszana 2 szuflady, szafka lustrzana z LED i gniazdami, WC z bidettą, wnęka boczna z LED",
     "szafka lustrzana + 2 szuflady + wieszaki 3/2/1", "drzwi z garderoby 1.06 (K21)", "I: podejścia, stelaż, odpływ, korpus; II: wykończenie"),
    ("1.06/1.07", "rodzice", "sen, ubieranie", "łóżko 180 (istniejące), szafki nocne z szufladami, kinkiety, TV 75\" w płytkiej zabudowie z LED, karnisz dwuszynowy z LED, szafa w przejściu, garderoba z drzwiami kasetowymi",
     "≈7 mb zabudowy (szafy + garderoba)", "zasłony zaciemniające", "I: posadzka, oświetlenie; II: szafy, zabudowa TV, zasłony"),
    ("1.04", "Rafał (praca cały tydzień, gry wieczorem), goście okazjonalnie", "praca, wideorozmowy, nocleg gości", "biurko istniejące, sofa rozkładana, regał/szafa, panele akustyczne, światło na twarz (bez odbić w monitorach)",
     "szafa gości ≈1,2 mb", "UGR < 19 przy biurku; tło kamery", "I: posadzka, oświetlenie; II: akustyka, zabudowa"),
    ("1.03", "domownicy", "pranie, suszenie, odbiór zrzutu, mop, odkurzacz pionowy", "słupek pralka + suszarka, zlew gospodarczy, kosz zrzutu, szafa na mop/odkurzacz, dostęp do RPral",
     "≈2,6 mb zabudowy", "front RPral wolny ≥ 0,8 m", "I: regał systemowy; II: zabudowa"),
    ("2.01", "dzieci", "komunikacja, czytanie/nauka wspólna", "szafa na pościel, kącik czytania, balustrada antresoli", "szafa ≈1,5 mb", "zabezpieczenie okna O8 (hp 0,30)", "I: posadzka, balustrada; II: szafa, kącik"),
    ("2.02/2.04/2.05", "córka 8 l., syn 7 l., syn 3 l.", "sen, zabawa, za 8 lat nauka i prywatność", "dziś: łóżko 90–120, regały nisko, strefa zabawy; za 8 lat: biurko 120–140 z lampą zadaniową, łóżko 120–140, szafa",
     "szafa ≈2,2 mb na pokój (pod płaskim sufitem)", "okna O8 hp 0,30 → VSG do 1,1 m (K25)", "I: posadzka; II: szafy; III: meble „za 8 lat”"),
    ("2.03", "dzieci, później goście i relaks", "kąpiel, prysznic, mycie psa, SPA", "wanna przyścienna 180, kabina 100 × 100 uchylna, 1 większa umywalka z szafką z przegrodami ×3, WC z bidettą, lustro podgrzewane, zrzut prania w zabudowie z ręcznikami, sauna 210 × 150",
     "szafka umywalkowa z 3 przegrodami + zabudowa zrzutu", "panel PoE poza strefami (R-11)", "I: bez sauny; III: sauna, półki pod skosem"),
    ("2.06", "rodzina", "bieżnia, orbitrek, brama, piłkarzyki, ping-pong", "strefy ćwiczeń w pasie h ≥ 2,1 m, wnęka na złożony stół, robot piętra", "wnęka ping-ponga", "mata antywibracyjna nad 1.07/1.09", "I: posadzka + mata; III: sprzęt"),
    ("2.07", "serwis", "AHU, RP1, CO03, odkurzacz pionowy", "strefy serwisowe, gniazdo odkurzacza", "—", "przesunięcie ściany 2.06/2.07", "I-A"),
]

# ================================================================ 2. przechowywanie — ilości
STORAGE = [
    ("Buty w sezonie (1.12)", "5 os. × (3 pary + kapcie + kalosze) = 25 par", "szuflada 60 × 35–40 cm mieści 3 pary dorosłe / 4 dziecięce", "8 szuflad 60 cm (2 kolumny × 4) ≈ 1,2 mb", "1.12", "I/II"),
    ("Buty poza sezonem i eleganckie", "5 os. × 4 pary = 20 par", "pudełka na półkach górnych", "≈3 mb półek (nadstawki 1.12, garderoba 1.06)", "1.12, 1.06", "II"),
    ("Kurtki i płaszcze codzienne", "5 os. × 2 = 10", "otwarte wieszaki", "10 haczyków ≈1,2 mb ściany", "1.12", "I"),
    ("Kurtki sezonowe, płaszcze, goście", "15 + 4 gości", "≈7 cm drążka na sztukę", "≈1,4 mb drążka w szafie zamkniętej", "1.12", "I/II"),
    ("Czapki, szaliki, rękawiczki", "5 os.", "1 szuflada na osobę", "5 szuflad 60 cm", "1.12", "I/II"),
    ("Kaski, plecaki, torby, parasole", "3 kaski, 5 plecaków", "półka + haki", "≈0,8 mb", "1.12", "I/II"),
    ("Zapasy suche, przetwory, napoje, karma", "rodzina 5 os. + pies", "półki 30–40 cm, 5 poziomów", "≈30–35 mb półek", "1.13", "I"),
    ("Małe AGD poza kuchnią", "mikrofalówka, opiekacz, kostkarka, maszynka do lodów, piekarnik do pizzy, AirFryer", "blat roboczy + szafki", "blat ≈1,2 mb + 1,2 mb szafek", "1.13", "II"),
    ("Kuchnia — szuflady", "naczynia, garnki, sztućce, zapasy dzienne", "1 niska + 2 równe na szafkę", "≈23 szuflady (14 w ciągu + 9 w półwyspie)", "1.11", "I"),
    ("Salon — dokumenty, gry, koce, poduszki, świece, albumy, kable", "—", "zamknięta zabudowa", "≈2,4 mb szafki RTV + ≈1,5 mb zamkniętej zabudowy", "1.09", "II"),
    ("Pościel i ręczniki zapasowe", "5 os.", "półki 40 cm", "szafa ≈1,5 mb (hol 2.01) + zabudowa zrzutu (2.03)", "2.01, 2.03", "II"),
    ("Ubrania rodziców", "2 os.", "drążek + półki + szuflady", "≈7 mb (szafa w przejściu + garderoba)", "1.06/1.07", "II"),
    ("Ubrania dzieci", "3 × 1 os.", "szafa", "≈2,2 mb na pokój", "2.02, 2.04, 2.05", "II"),
    ("Środki czystości, mop, odkurzacz pionowy, robot", "—", "szafa gospodarcza + stacje", "pralnia ≈0,6 mb, pod schodami ≈1,0 mb, 2.07 gniazdo odkurzacza", "1.03, 1.10, 2.07", "II"),
]

# ================================================================ 3. rozstrzygnięcia
RESOLVE = {
    "K1": "Przyjęte: wybory [S] per pomieszczenie; ogólne „v3” tylko tam, gdzie [S] milczy.",
    "K2": "1 większa umywalka (≈120 cm) z szafką z 3 przegrodami i szufladami; wariant z 2 umywalkami pokazany w E2.",
    "K3": "Kabiny z drzwiami uchylnymi, bez brodzika, odpływ liniowy w posadzce (spadki w wylewce — etap I) — WS.",
    "K4": "Drzwi standardowe 200 cm; wyjątki: kasetowe do 1.06, przesuwne naścienne w 1.12.",
    "K5": "Sauna 210 × 150 (D-E0-3); rezerwa zasilania z rev2 z korektą pieca do ≈6 kW (R-18).",
    "K6": "Bez DGP. Dom z rekuperacją i podłogówką (OZC 8 kW) przegrzewa się już od wkładu 6–8 kW; DGP dokłada kanały, hałas, kurz, ryzyko pożarowe i zaburza bilans AHU. "
          "Zalecenie: szczelny wkład 4–6 kW z powietrzem zewn. Ø120 (jest w PB), ewentualnie z akumulacją; rozprowadzenie ciepła przez otwartą strefę i AHU.",
    "K7": "Robot parteru pod schodami (dojazd od jadalni, h ≥ 1,0 m), robot piętra w 2.06; odkurzacze pionowe w 2.07 i w pralni.",
    "K8": "Rekomendacja W2: gres 120 × 60/120 × 120 w kuchni, jadalni, komunikacji i strefie kominka; deska warstwowa dąb (lakier mat) tylko w strefie sofy. Pies (pazury), wyjście na taras i chłodzenie podłogowe przemawiają przeciw drewnu w jadalni. W1/W3 w kosztorysie dla porównania (rozdz. 5).",
    "K9": "Rozstrzygnięte 2026-12-10: etap I ≤ 500 tys. zł.",
    "K10": "Obowiązuje elektryka D1 (BoneIO/ESPHome); SATEL tylko alarm.",
    "K11": "Wiek dzieci wg Q1: 8, 7, 3 lata.",
    "K12": "Bariery korzeniowe przy rurach/zbiornikach, korekty położeń — E6.",
    "K13": "Jacuzzi przy tarasie salonu — położenie w E6 (WE, WS).",
    "K14": "Parapet O1 +1,05 (D-E0-1) — uzgodnienie z autorem PB przed zamówieniem okien (WK).",
    "K15": "Zaakceptowane: kuchnia w etapie I w układzie docelowym; rezerwa: tańszy blat (kompakt) → wymiana w II.",
    "K16": "Zaakceptowane: 2.03 bez sauny + WC 1.08 w etapie I; 1.05 w II (instalacje i elementy w wylewce w I).",
    "K17": "Stal szczotkowana — armatura; czarny metal — akcenty (balustrada, doniczki).",
    "K18": "Drzwi spiżarni otwierane do środka, front licowany z wysoką zabudową kuchni.",
    "K19": "Zmywarka między zlewem a płytą (szkic inwestora) — WS.",
    "K20": "Ekspres przy zlewie w ciągu zach.; „kącik kawowy” = blat 60 + wnęka z LED obok zlewu (bez otwartej półki).",
    "K21": "Drzwi 1.06 → 1.05 + drzwi z 1.02 zostają (D-E0-6).",
    "K22": "Schody żelbetowe (PW K) + okładzina: stopnie dąb 40 mm, podstopnice białe płytki mat; pochwyt przy „duszy” rozwiązany w E2.",
    "K23": "RP1 przeniesiona razem ze ścianą 2.06/2.07 (wnęka ping-ponga) — WE w E2.",
    "K24": "Ściana 1.01/1.03 nośna do wyjaśnienia z konstruktorem (D-E0-4).",
    "K25": "Dolne kwatery O8 stałe ze szkłem VSG do 1,1 m (D-E0-5).",
    "K26": "Płytka zabudowa na głębokość wieszaka z LED góra/dół; bez wnęki na TV.",
}

# ================================================================ 4. kosztorys (q, jm, cena mat./jm, robocizna/jm, kto: W = praca własna możliwa, F = fachowiec wymagany (uprawnienia/ryzyko), Z = fachowiec zalecany)
gres_q = round(sum(AREA[r] for r in ("1.01", "1.02", "1.03", "1.10", "1.11", "1.12", "1.13", "1.08", "2.03")) + 4.0, 1)
panel_q = round(sum(AREA[r] for r in ("1.04", "1.06", "1.07", "2.01", "2.02", "2.04", "2.05", "2.06")), 1)
tech_q = round(AREA["1.14"] + AREA["2.07"], 1)
wood_q = round(AREA["1.09"] - 4.0, 1)
COST = [
    # --- I-A: z koncepcji, w trakcie budowy
    ("I-A", "Konstrukcja", "Otwór zrzutu Ø300 w stropie (tuleja, zbrojenie dodatkowe) — WK", 1, "kpl", 400, 600, "F"),
    ("I-A", "Konstrukcja", "Nadproża/wnęki na kosmetyki (1.05, 2.03) — WK", 2, "szt", 250, 450, "F"),
    ("I-A", "Konstrukcja", "Otwór drzwiowy 1.06 → 1.05 w ścianie działowej z nadprożem", 1, "szt", 200, 400, "W"),
    ("I-A", "Konstrukcja", "Przesunięcie ściany 2.06/2.07 + przeniesienie RP1 i CO03", 1, "kpl", 2500, 4000, "F"),
    ("I-A", "Instalacje", "Zrzut prania: rura Ø300 + klapa wrzutowa i rewizyjna", 1, "kpl", 1800, 500, "W"),
    ("I-A", "Instalacje", "Puszki stropowe i peszle dodatkowe z koncepcji (oprawy, głośniki, czujniki)", 40, "szt", 45, 35, "F"),
    ("I-A", "Instalacje", "Okablowanie dodatkowe LED/audio/paneli ponad rev2 (rezerwa do E4)", 1, "kpl", 3500, 3000, "F"),
    ("I-A", "Instalacje", "Odpływy liniowe ze spadkiem w wylewce (1.05, 2.03)", 2, "szt", 1100, 400, "Z"),
    ("I-A", "Instalacje", "Korpusy baterii podtynkowych (1.05, 2.03 prysznic, 2.03 wanna)", 3, "szt", 700, 300, "Z"),
    ("I-A", "Instalacje", "Stelaże WC z zabudową (1.05, 2.03, 1.08)", 3, "szt", 1100, 300, "W"),
    ("I-A", "Instalacje", "Podejścia bidetty i 2. umywalki (1.05, 2.03) — WS", 3, "szt", 150, 250, "Z"),
    ("I-A", "Stolarka", "Szkło VSG w dolnych kwaterach O8 (dopłata do okien)", 4, "szt", 600, 0, "F"),
    ("I-A", "Posadzki", "Mata antywibracyjna pod wylewką 2.06 (nad 1.07/1.09)", 25, "m²", 60, 15, "Z"),
    # --- I-B: wykończenie do wprowadzenia się
    ("I-B", "Posadzki", f"Gres 120 × 60 / 120 × 120 rektyfikowany (W2: 1.01–1.03, 1.08, 1.10–1.13, strefa kominka, 2.03)", gres_q, "m²", 230, 170, "Z"),
    ("I-B", "Posadzki", "Gres techniczny 60 × 60 (1.14, 2.07)", tech_q, "m²", 110, 100, "W"),
    ("I-B", "Posadzki", "Deska warstwowa dąb, lakier mat, klejona (1.09 strefa sofy, W2)", wood_q, "m²", 380, 110, "Z"),
    ("I-B", "Posadzki", "Panele laminowane AC5/33 do podłogówki + podkład (pokoje, hol 2.01, siłownia)", panel_q, "m²", 115, 40, "W"),
    ("I-B", "Posadzki", "Listwy przypodłogowe proste (typ Vox Espumo), malowane", 175, "mb", 32, 20, "W"),
    ("I-B", "Posadzki", "Cokół z płytek w strefie gresu", 95, "mb", 15, 30, "Z"),
    ("I-B", "Posadzki", "Profile przejścia płytka–drewno w jednym poziomie", 6, "mb", 120, 40, "Z"),
    ("I-B", "Ściany i sufity", "Malowanie ścian i sufitów (grunt + 2 × lateks mat kl. 1), ciepła biel NCS S 1502-Y50R", 1050, "m²", 11, 26, "W"),
    ("I-B", "Ściany i sufity", "Obniżenia GK z wnękami LED (salon, jadalnia, kuchnia, sypialnia, wiatrołap)", 40, "m²", 70, 95, "W"),
    ("I-B", "Ściany i sufity", "Karnisze GK z wnęką LED i szyną (1.04, 1.07, 1.09, 1.10, 1.11)", 22, "mb", 120, 110, "W"),
    ("I-B", "Łazienki", "Płytki ścienne 2.03 (strefy mokre do sufitu, reszta 1,2 m)", 32, "m²", 190, 180, "Z"),
    ("I-B", "Łazienki", "Płytki ścienne 1.08 (do połowy wysokości + ryflowane za lustrem)", 9, "m²", 220, 190, "Z"),
    ("I-B", "Łazienki", "Hydroizolacja stref mokrych (2.03, 1.08)", 18, "m²", 45, 55, "F"),
    ("I-B", "Łazienki", "2.03 wyposażenie: wanna 180 × 80 z obudową, kabina 100 × 100 uchylna, WC + bidetta, umywalka 120 z szafką z przegrodami i blatem z konglomeratu, lustro LED podgrzewane, W14, armatura stal szczotkowana, akcesoria, szafka zrzutu", 1, "kpl", 26500, 4500, "Z"),
    ("I-B", "Łazienki", "1.08 wyposażenie: WC, umywalka podblatowa/zintegrowana, szafka, szafka nad stelażem, lustro LED, bateria", 1, "kpl", 7500, 1200, "Z"),
    ("I-B", "Łazienki", "Obudowy stelaży GK + płytki (2.03, 1.08)", 2, "szt", 400, 700, "Z"),
    ("I-B", "Drzwi", "Drzwi wewn. gładkie 80/200 (lakier mat lub fornir) z ościeżnicą regulowaną i klamką", 12, "szt", 1950, 300, "W"),
    ("I-B", "Drzwi", "Drzwi kasetowe do garderoby 1.06", 1, "szt", 2600, 350, "W"),
    ("I-B", "Drzwi", "Drzwi przesuwne naścienne z domykiem (1.12)", 1, "szt", 2400, 400, "W"),
    ("I-B", "Kuchnia", "Meble kuchenne na wymiar (ciąg 4,2 m, wysoka zabudowa z ukrytymi drzwiami spiżarni, półwysep 2,4 m), Blum, fronty mat + okleina dąb", 1, "kpl", 46000, 6000, "F"),
    ("I-B", "Kuchnia", "Blat konglomerat 2 cm + pas nad blatem 55 cm, wycięcia (Technistone Noble Ivory White / Emperador Beige)", 7.4, "m²", 1050, 350, "F"),
    ("I-B", "Kuchnia", "AGD: piekarnik z pirolizą, indukcja 60, okap przyścienny do silnika zewn., zmywarka 60 (lodówka Haier 70 i ekspres — istniejące)", 1, "kpl", 15500, 600, "F"),
    ("I-B", "Kuchnia", "Zlew BLANCO ETAGON 700-U, bateria CATRIS-S Flexo Filter, Aquaphor Morion, kosze 4 frakcje", 1, "kpl", 6600, 600, "Z"),
    ("I-B", "Schody", "Okładzina schodów: stopnie dąb 40 mm, podstopnice białe płytki mat (17)", 17, "szt", 900, 300, "F"),
    ("I-B", "Schody", "Balustrada stalowa ażurowa (szczeble pionowe) z pochwytem dębowym — bieg + antresola", 10.5, "mb", 1100, 450, "F"),
    ("I-B", "Schody", "Obróbka boku schodów (lżejsza niż czarna blacha — E2)", 1, "kpl", 1500, 800, "Z"),
    ("I-B", "Oświetlenie i osprzęt", "Osprzęt Simon 55 Line (gniazda, przyciski) — moduły", 235, "szt", 55, 25, "F"),
    ("I-B", "Oświetlenie i osprzęt", "Ramki Simon 55 Line (jasnoszary mat / kaszmir)", 120, "szt", 45, 0, "W"),
    ("I-B", "Oświetlenie i osprzęt", "Oprawy oświetlenia ogólnego i zadaniowego, CRI ≥ 90 (wszystkie pomieszczenia)", 70, "szt", 280, 60, "F"),
    ("I-B", "Oświetlenie i osprzęt", "LED dekoracyjne etapu I: profile, taśmy CRI 90, zasilacze (kuchnia, karnisze, schody, łazienki)", 60, "mb", 160, 60, "F"),
    ("I-B", "Oświetlenie i osprzęt", "Lampy dekoracyjne: liniowa nad półwyspem, nad stołem, kinkiety sypialni i schodów", 1, "kpl", 6500, 800, "F"),
    ("I-B", "Zabudowy", "Garderoba wejściowa 1.12 (szafy, szuflady na buty, siedzisko, wieszaki, LED)", 4.0, "mb", 3000, 400, "F"),
    ("I-B", "Zabudowy", "Regały systemowe w spiżarni i pralni (tymczasowe/docelowe)", 1, "kpl", 2500, 0, "W"),
    ("I-B", "Zabudowy", "Parapety wewn. z konglomeratu (O8 × 4, O2)", 5, "szt", 450, 100, "W"),
    ("I-B", "Inne", "Sprzątanie, wywóz, transport, drobne materiały", 1, "kpl", 3000, 3000, "W"),
    # --- II
    ("II", "Łazienki", "1.05 płytki 120 × 60 (posadzka + ściany)", 33, "m²", 230, 190, "Z"),
    ("II", "Łazienki", "1.05 hydroizolacja", 12, "m²", 45, 55, "F"),
    ("II", "Łazienki", "1.05 wyposażenie: kabina Radaway uchylna ≥ 100, deszczownica + słuchawka, 2 umywalki podblatowe w blacie z konglomeratu, szafka podwieszana 2 szuflady, szafka lustrzana LED z gniazdami, WC z bidettą, wieszaki", 1, "kpl", 24000, 4500, "Z"),
    ("II", "Kominek", "Kominek narożny: szczelny wkład 4–6 kW z powietrzem zewn., obudowa, półka, schowek na drewno — montaż i odbiór kominiarski", 1, "kpl", 17000, 6000, "F"),
    ("II", "Zabudowy", "Ściana TV salonu: płytka zabudowa z LED + szafka RTV na nóżkach z blendą", 1, "kpl", 9000, 2000, "Z"),
    ("II", "Zabudowy", "Wiatrołap: okładzina ścian, lustra pionowe LED, konsola podwieszana, pufa", 1, "kpl", 8500, 1500, "Z"),
    ("II", "Zabudowy", "Szafy sypialni (przejście) + garderoba 1.06 z LED", 7, "mb", 2700, 300, "Z"),
    ("II", "Zabudowy", "Zabudowa pod schodami: szafa gospodarcza, stacja robota, legowisko", 1, "kpl", 6500, 800, "Z"),
    ("II", "Zabudowy", "Pralnia 1.03: słupek pralka + suszarka, szafka zlewu, kosz zrzutu, szafa", 2.6, "mb", 2000, 300, "Z"),
    ("II", "Zabudowy", "Spiżarnia: zabudowa + blat + mała lodówka", 1, "kpl", 7500, 600, "Z"),
    ("II", "Zabudowy", "Hol 2.01: szafa na pościel + kącik czytania/nauki", 1, "kpl", 6000, 500, "Z"),
    ("II", "Zabudowy", "Pokoje dzieci: szafy na wymiar", 6.6, "mb", 2200, 250, "Z"),
    ("II", "Zabudowy", "Pokoje dzieci: biurka z oświetleniem zadaniowym", 3, "szt", 1500, 0, "W"),
    ("II", "Smart home", "Tablety PoE PN1–PN4, HA1 + panel 2.03", 6, "szt", 900, 100, "F"),
    ("II", "Audio", "Głośniki sufitowe kuchnia + łazienki z wzmacniaczami strefowymi", 3, "strefa", 2200, 300, "F"),
    ("II", "Oświetlenie i osprzęt", "LED dekoracyjne etapu II (zabudowy, szafy, wnęki, tapeta 3D)", 40, "mb", 160, 60, "F"),
    ("II", "Tekstylia", "Zasłony Wave + szyny podwójne (salon, jadalnia, sypialnia, gabinet) + napędy karniszy N4/N6/N8/N10", 1, "kpl", 21000, 1000, "W"),
    ("II", "Gabinet", "Akustyka gabinetu (panele/tekstylia), regał", 1, "kpl", 3500, 0, "W"),
    # --- III
    ("III", "SPA", "Sauna sucha 210 × 150 na wymiar + piec ≈6 kW + sterownik + LED pod ławką + drzwi szklane", 1, "kpl", 38000, 4000, "F"),
    ("III", "Zabudowy", "2.03: półki pod skosem z LED, zabudowa ręczników przy zrzucie", 1, "kpl", 5500, 700, "Z"),
    ("III", "Siłownia", "2.06: maty gumowe strefy ćwiczeń, kotwienie bramy, wnęka ping-ponga — wykończenie", 1, "kpl", 4500, 500, "W"),
    ("III", "Meble ruchome", "Sofa modułowa z szezlongiem, fotel obrotowy, stolik, stół rozkładany, 6 krzeseł obrotowych", 1, "kpl", 32000, 0, "W"),
    ("III", "Dekoracje", "Tapety strukturalne/3D z LED, obrazy, rośliny, dekoracje", 1, "kpl", 8000, 1500, "W"),
    ("III", "Garaż", "Posadzka garażu: gres mrozoodporny", 49, "m²", 130, 110, "W"),
    ("III", "Pokoje dzieci", "Meble „za 8 lat”: większe biurka, łóżka 120–140, regały", 1, "kpl", 15000, 0, "W"),
    # --- ogród
    ("O-I", "Ogród", "Ogrodzenie panelowe boczne i tylne (≈100 mb) — bezpieczeństwo dzieci i psa", 100, "mb", 180, 70, "W"),
    ("O-I", "Ogród", "Ogrodzenie frontowe pełne, czarne, na słupkach", 28, "mb", 900, 300, "Z"),
    ("O-I", "Ogród", "Brama przesuwna (napęd BW w rev2) + furtka", 1, "kpl", 13500, 2500, "F"),
    ("O-I", "Ogród", "Tymczasowe stopnie/podesty przy wyjściach tarasowych (różnica 0,45 m)", 1, "kpl", 1500, 0, "W"),
    ("O-II", "Ogród", "Taras (okładzina gres 2 cm na wspornikach) — kształt L", 70, "m²", 280, 90, "Z"),
    ("O-II", "Ogród", "Stopnie i siedziska tarasu z LED", 1, "kpl", 4500, 1500, "Z"),
    ("O-II", "Ogród", "Pergola aluminiowa lamelowa ≈4 × 3 m", 1, "kpl", 32000, 3000, "F"),
    ("O-II", "Ogród", "Nawadnianie 8 sekcji (linie, zraszacze, linie kroplujące)", 1, "kpl", 7000, 3000, "W"),
    ("O-II", "Ogród", "Trawnik (≈450 m²) + robot koszący", 450, "m²", 18, 8, "W"),
    ("O-II", "Ogród", "Robot koszący", 1, "szt", 4000, 0, "W"),
    ("O-II", "Ogród", "Nasadzenia: graby, brzozy 'Doorenbos', trawy, rabaty, bariery korzeniowe", 1, "kpl", 18000, 4000, "W"),
    ("O-II", "Ogród", "Oświetlenie ogrodu (oprawy OG1–OG3, 2700 K)", 1, "kpl", 6500, 1500, "F"),
    ("O-III", "Ogród", "Jacuzzi przy tarasie + płyta/fundament", 1, "kpl", 32000, 2500, "Z"),
    ("O-III", "Ogród", "Plac zabaw 6 × 6 z nawierzchnią bezpieczną", 1, "kpl", 12000, 2000, "W"),
    ("O-III", "Ogród", "Warzywnik + szklarnia 6 × 6 + kompostownik", 1, "kpl", 9000, 1500, "W"),
    ("O-III", "Ogród", "Drewutnia, wiata śmietnikowa, rowery, domek narzędziowy", 1, "kpl", 12000, 2000, "W"),
]
RESERVE = 0.10
STAGES = [("I-A", "Etap I-A — elementy z koncepcji w trakcie budowy (przed tynkami, wylewkami, zbrojeniem stropu)"),
          ("I-B", "Etap I-B — wykończenie do wprowadzenia się"),
          ("II", "Etap II — 1.05, kominek, zabudowy, smart home, audio, zasłony (≈1–3 lata)"),
          ("III", "Etap III — sauna, meble ruchome docelowe, dekoracje, garaż, siłownia (≈3–6 lat)"),
          ("O-I", "Ogród I — ogrodzenie, brama, furtka (przy wprowadzeniu; budżet zagospodarowania — do decyzji)"),
          ("O-II", "Ogród II — taras, pergola, nawadnianie, trawnik, nasadzenia, światło"),
          ("O-III", "Ogród III — jacuzzi, plac zabaw, warzywnik, drewutnia")]
WHO = {"W": "praca własna możliwa", "Z": "fachowiec zalecany", "F": "fachowiec wymagany"}
F_REASON = "uprawnienia SEP, kominek/komin, hydroizolacje, schody i balustrada, blaty z konglomeratu, konstrukcja, meble na wymiar"
DEPEND = [
    ("I-A", "przed zbrojeniem stropu nad parterem (otwór zrzutu, puszki), przed tynkami (nadproża wnęk, okablowanie), przed wylewkami (odpływy, mata 2.06), przed zamówieniem okien (O1, VSG O8)"),
    ("I-B", "po stanie deweloperskim: GK → szpachlowanie → gruntowanie → płytki i hydroizolacje → malowanie 1. warstwa → posadzki → drzwi i listwy → meble kuchni i blat → biały montaż → osprzęt i oprawy → malowanie końcowe"),
    ("II", "nie niszczy etapu I: 1.05 zamknięta, z gotowymi podejściami i spadkami; kominek na gotowej posadzce gres (strefa kominka w W2), dopływ Ø120 w posadzce; zabudowy montowane na gotowe ściany; zasłony na szyny z I"),
    ("III", "sauna na zasilaniu i wentylacji z I (2.03S); siłownia na posadzce z matą z I-A; meble ruchome bez wpływu na instalacje"),
    ("O-I…O-III", "po pracach ziemnych PW IS (sondy, zbiorniki, kable OG/NAW) — strefy r = 4 m sond bez drzew i fundamentów; taras przed pergolą i jacuzzi"),
]


def compute():
    rows, tot = [], {}
    for st, grp, name, q, jm, pm, pr, who in COST:
        mat, rob = q * pm, q * pr
        own_rob = rob if who in ("F", "Z") else 0.0
        rows.append(dict(st=st, grp=grp, name=name, q=q, jm=jm, pm=pm, pr=pr, who=who, mat=mat, rob=rob, own=mat + own_rob, full=mat + rob))
        t = tot.setdefault(st, dict(mat=0.0, rob=0.0, own=0.0, full=0.0))
        for k in ("mat", "rob", "own", "full"):
            t[k] += rows[-1][k]
    for t in tot.values():
        t["full_r"] = t["full"] * (1 + RESERVE)
        t["own_r"] = t["own"] * (1 + RESERVE)
    return rows, tot


def main():
    rows, tot = compute()
    CSVD = OUT / "CSV"

    def w(name, head, data):
        with open(CSVD / f"E1_{name}.csv", "w", encoding="utf-8-sig", newline="") as f:
            c = csv.writer(f, delimiter=";")
            c.writerow(head)
            for r in data:
                c.writerow([str(x).replace(".", ",") if isinstance(x, float) else x for x in r])
    w("program_funkcjonalny", ["Pomieszczenie", "Kto", "Co (funkcje)", "Wyposażenie stałe", "Przechowywanie", "Wymagania", "Etap"], PROGRAM)
    w("przechowywanie", ["Kategoria", "Ilość", "Założenie", "Potrzeba", "Gdzie", "Etap"], STORAGE)
    klist = {k[0]: k for k in E0["klist"]}
    res = [(k, klist[k][1], RESOLVE[k], "ZAŁOŻENIE przyjęte 2026-12-10 („działaj”)") for k in RESOLVE]
    w("rozstrzygniecia", ["ID", "Sprzeczność", "Rozstrzygnięcie", "Status"], res)
    w("kosztorys", ["Etap", "Grupa", "Pozycja", "Ilość", "j.m.", "Cena mat./j.m. [zł]", "Robocizna/j.m. [zł]", "Wykonanie", "Materiały [zł]", "Robocizna wykonawcy [zł]",
                    "Razem z wykonawcą [zł]", "Wariant z pracą własną [zł]"],
      [(r["st"], r["grp"], r["name"], round(r["q"], 1), r["jm"], r["pm"], r["pr"], WHO[r["who"]], round(r["mat"]), round(r["rob"]), round(r["full"]), round(r["own"])) for r in rows])
    w("etapy", ["Etap", "Opis", "Materiały", "Robocizna wykonawcy", "Razem z wykonawcą + rezerwa 10 %", "Z pracą własną + rezerwa 10 %"],
      [(k, d, round(tot[k]["mat"]), round(tot[k]["rob"]), round(tot[k]["full_r"]), round(tot[k]["own_r"])) for k, d in STAGES])
    I_full = tot["I-A"]["full_r"] + tot["I-B"]["full_r"]
    I_own = tot["I-A"]["own_r"] + tot["I-B"]["own_r"]
    house = sum(tot[k]["full_r"] for k in ("I-A", "I-B", "II", "III"))
    house_own = sum(tot[k]["own_r"] for k in ("I-A", "I-B", "II", "III"))
    garden = sum(tot[k]["full_r"] for k in ("O-I", "O-II", "O-III"))
    cuts = [("Garderoba 1.12 do etapu II (regał tymczasowy 1 500 zł)", 4.0 * 3400 - 1500), ("Lampy dekoracyjne do etapu II", 7300),
            ("K15: blat kompaktowy zamiast konglomeratu (wymiana w II)", 7.4 * 1400 - 7.4 * 600), ("LED dekoracyjne etapu I ograniczone do 35 mb", 25 * 220)]
    cut_sum = sum(c[1] for c in cuts) * (1 + RESERVE)
    summary = dict(I_full=I_full, I_own=I_own, house=house, house_own=house_own, garden=garden, cuts=cuts, cut_sum=cut_sum,
                   per_m2=house / 254.26, per_m2_own=house_own / 254.26, gres_q=gres_q, panel_q=panel_q, wood_q=wood_q, tech_q=tech_q)
    # warianty posadzki strefy dziennej (porównanie do K8)
    day = AREA["1.10"] + AREA["1.09"]
    floors = [("W1 — gres tylko kuchnia + wiatrołap; jadalnia i salon drewno", day, 0.0, 365 + 110 + 0),
              ("W2 — gres kuchnia, jadalnia, strefa kominka; drewno przy sofie (rekomendacja)", wood_q, day - wood_q, None),
              ("W3 — gres drewnopodobny wielki format w całej strefie (20 × 120 / 30 × 180, fuga 2 mm)", 0.0, day, None)]
    fl_rows = []
    for name, wood, gres, _ in floors:
        cost = wood * (380 + 110) + gres * (230 + 170) if "W3" not in name else day * (260 + 190)
        fl_rows.append((name, f"{wood:.1f}".replace(".", ","), f"{(gres if 'W3' not in name else day):.1f}".replace(".", ","), zl(cost),
                        {"W1": "niska w jadalni (pazury psa, krzesła, wyjście na taras); deska wymaga renowacji co 8–12 lat",
                         "W2": "wysoka w strefie ruchu, deska tylko przy sofie; jedno przejście płytka–drewno w poziomie (profil lub korek)",
                         "W3": "najwyższa, jednolita, najlepsza z chłodzeniem podłogowym; ryzyko wrażenia „zimnej” podłogi (złe doświadczenie z Marazzi)"}[name[:2]]))
    (src.DATA / "e1.json").write_text(json.dumps(dict(tot=tot, summary=summary), ensure_ascii=False, indent=1), encoding="utf-8")
    # ------------------------------------------------------------ opis PDF
    T = lambda head, data, cls="": ("<table class='%s'><thead><tr>" % cls + "".join(f"<th>{esc(h)}</th>" for h in head) + "</tr></thead><tbody>" +
                                     "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in data) + "</tbody></table>")
    H = ["""<html><head><meta charset='utf-8'><style>
@page { size: A4; margin: 15mm 13mm 15mm 15mm; } body { font-family: Arial, sans-serif; font-size: 8.6pt; line-height: 1.33; color:#111; }
h1 { font-size: 16pt; margin: 0 0 2mm 0; } h2 { font-size: 11.5pt; margin: 5mm 0 1.5mm 0; border-bottom: 1px solid #999; } h3 { font-size: 9.6pt; margin: 3mm 0 1mm 0; }
table { border-collapse: collapse; width: 100%; margin: 1mm 0 2mm 0; } th, td { border: 0.5px solid #999; padding: 0.7mm 1mm; vertical-align: top; text-align: left; }
th { background: #eee; font-size: 7.8pt; } td { font-size: 7.4pt; } tr { page-break-inside: avoid; } .num td:nth-last-child(-n+4) { text-align: right; white-space: nowrap; } .num1 td:last-child { text-align: right; }
.box { border: 1px solid #c33; padding: 2mm; margin: 2mm 0; background: #fff6f4; } .meta { color:#444; font-size: 8pt; }
</style></head><body>"""]
    H.append("<h1>Bagnówka — koncepcja wnętrz i ogrodu<br>E1 Brief, rozstrzygnięcia i plan etapów</h1>")
    H.append("<p class='meta'>stan na 2026-12-10 • rewizja E1 • podstawa: E0 + rozstrzygnięcia D-E0-1…7 i K1–K26 przyjęte jako ZAŁOŻENIE (polecenie inwestora „działaj”)</p>")
    H.append(f"<div class='box'><b>Wynik E1.</b> Etap I (I-A + I-B) kosztuje ≈{zl(I_own)} zł z pracą własną i ≈{zl(I_full)} zł przy pełnej robociźnie wykonawcy (oba z rezerwą 10 %). "
             f"Limit 500 000 zł jest dotrzymany w wariancie z pracą własną; przy pełnej robociźnie trzeba przesunąć {len(cuts)} pozycje (−{zl(cut_sum)} zł, rozdz. 6). "
             f"Dom docelowo (etapy I–III): ≈{zl(house)} zł z wykonawcą / ≈{zl(house_own)} zł z pracą własną (≈{zl(summary['per_m2'])} / {zl(summary['per_m2_own'])} zł/m² pow. pomieszczeń bez garażu "
             f"— poniżej deklarowanych 4 200–4 600 zł/m² z cennika 2024, bo meble ruchome są częściowo istniejące, a dekoracje oszczędne). Ogród I–III: ≈{zl(garden)} zł.</div>")
    H.append("<h2>1. Założenia kosztorysu</h2><ul><li>Kosztorys wskaźnikowy: ceny brutto IV kw. 2026, rynek podlaski, dokładność ±20 % — do weryfikacji ofertami w E3/E7.</li>"
             "<li>Zakres 500 tys. zł = wykończenie i wyposażenie wnętrz (jak w ankiecie A3: wykończenia, stolarka, meble, oświetlenie, łazienki) + dopłaty z koncepcji w trakcie budowy (I-A). "
             "<b>Poza zakresem (ZAŁOŻENIE do potwierdzenia):</b> stan deweloperski wg PB i PW (tynki, wylewki, okna, instalacje wg PW IS i rev2 z modułami sterowania, PC, sondy, zbiorniki, AHU, okap — silnik i kanał), drzwi EI do garażu, okablowanie wg rev2.</li>"
             "<li>Meble ruchome istniejące przenoszone (łóżko 180, sofa, stół, krzesła, biurko, łóżka dzieci), lodówka Haier 70 i ekspres Solis — istniejące.</li>"
             f"<li>Ilości z E0: gres {str(gres_q).replace('.', ',')} m² (W2), panele {str(panel_q).replace('.', ',')} m², deska {str(wood_q).replace('.', ',')} m², gres techniczny {str(tech_q).replace('.', ',')} m².</li>"
             f"<li>Wariant z pracą własną: robocizna liczona tylko dla prac „fachowiec wymagany” ({F_REASON}) i „fachowiec zalecany” (wielki format, klejenie deski, łazienki).</li></ul>")
    H.append("<h2>2. Program funkcjonalny</h2>" + T(["Pom.", "Kto", "Co", "Wyposażenie stałe", "Przechowywanie", "Wymagania", "Etap"], PROGRAM))
    H.append("<h2>3. Przechowywanie — ilości</h2>" + T(["Kategoria", "Ilość", "Założenie", "Potrzeba", "Gdzie", "Etap"], STORAGE))
    H.append("<h2>4. Rozstrzygnięcia K1–K26 i decyzje E0</h2>" + T(["ID", "Sprzeczność", "Rozstrzygnięcie", "Status"], res))
    dec = [("D-E0-1", "parapet O1 +1,05 (WK, uzgodnienie z autorem PB)"), ("D-E0-2", "zrzut Ø300 w osi (11,92; −6,10) — WK, WS"), ("D-E0-3", "sauna 210 × 150"),
           ("D-E0-4", "ściana 1.01/1.03 nośna do wyjaśnienia z konstruktorem"), ("D-E0-5", "VSG w dolnych kwaterach O8"), ("D-E0-6", "drzwi 1.06 → 1.05, drzwi z 1.02 zostają"),
           ("D-E0-7", "zmiany E1–E8 PW IS wprowadzić do rev2 przed E4")]
    H.append(T(["Decyzja E0", "Przyjęte (ZAŁOŻENIE)"], dec))
    H.append("<h2>5. Posadzka strefy dziennej (K8) — porównanie</h2>" +
             T(["Wariant", "Drewno m²", "Gres m²", "Koszt (mat. + rob.) zł", "Trwałość"], fl_rows) +
             "<p>Ocena eksperta: z podłogówką i chłodzeniem (R ≤ 0,15 m²K/W) dopuszczalna jest deska warstwowa klejona całopowierzchniowo, grubość ≤ 15 mm, warstwa szlachetna 3–4 mm, "
             "lakier matowy twardy (bez oleju w strefie wejścia na taras); przejście płytka–drewno w jednym poziomie przez dobór grubości kleju/podkładu i profil dylatacyjny 2–5 mm lub wkładkę korkową; "
             "linia podziału na osi słupa/krawędzi sofy (E2). Panele laminowane i winyl odrzucone zgodnie z Q10.</p>")
    H.append("<h2>6. Plan etapów i koszty</h2>")
    srows = [(d, zl(tot[k]["mat"]), zl(tot[k]["rob"]), zl(tot[k]["full_r"]), zl(tot[k]["own_r"])) for k, d in STAGES]
    srows.insert(2, ("RAZEM ETAP I (I-A + I-B) — limit 500 000 zł", zl(tot["I-A"]["mat"] + tot["I-B"]["mat"]), zl(tot["I-A"]["rob"] + tot["I-B"]["rob"]), zl(I_full), zl(I_own)))
    H.append(T(["Etap", "Materiały", "Robocizna wykonawcy", "Razem z wykonawcą + 10 %", "Z pracą własną + 10 %"], srows, "num"))
    H.append("<h3>Wariant przy pełnej robociźnie wykonawcy — przesunięcia z etapu I</h3>" + T(["Pozycja", "Oszczędność w I [zł]"], [(c[0], zl(c[1])) for c in cuts] +
             [("Razem z rezerwą 10 %", zl(cut_sum)), ("Etap I po przesunięciach", zl(I_full - cut_sum))], "num1"))
    H.append("<h3>Kolejność i zależności</h3>" + T(["Etap", "Warunki i kolejność"], DEPEND))
    own = {}
    for r in rows:
        if r["who"] == "W" and r["rob"] > 0:
            own.setdefault(r["st"], []).append(f"{r['name']} (oszczędność {zl(r['rob'])} zł)")
    H.append("<h3>Prace własne (robocizna oszczędzona)</h3><ul>" + "".join(f"<li><b>{k}:</b> " + "; ".join(v) + "</li>" for k, v in own.items()) + "</ul>")
    H.append(f"<h3>Prace wymagające fachowca lub uprawnień</h3><p>{F_REASON}. Zalecany fachowiec: gres wielkoformatowy, klejenie deski, płytki łazienek (spadki do odpływów liniowych).</p>")
    H.append("<h2>7. Kosztorys szczegółowy</h2>")
    for k, d in STAGES:
        rr = [(r["grp"], r["name"], f"{r['q']:g} {r['jm']}".replace(".", ","), WHO[r["who"]], zl(r["mat"]), zl(r["rob"]), zl(r["full"]), zl(r["own"])) for r in rows if r["st"] == k]
        H.append(f"<h3>{esc(d)}</h3>" + T(["Grupa", "Pozycja", "Ilość", "Wykonanie", "Materiały", "Robocizna", "Razem", "Z pracą własną"], rr, "num"))
    H.append("<h2>8. Ryzyka i decyzje do potwierdzenia</h2><ul>"
             "<li><b>Granica budżetu 500 tys. zł</b> (ZAŁOŻENIE): bez stanu deweloperskiego i instalacji wg PW. Jeżeli osprzęt, oprawy lub tablety są już w budżecie elektryki — etap I spada o ≈60 tys. zł.</li>"
             "<li><b>Ogrodzenie z bramą i furtką</b> (≈" + zl(tot['O-I']['full_r']) + " zł) potrzebne przy wprowadzeniu (pies, dzieci) — poza 500 tys. zł jako zagospodarowanie terenu; do decyzji.</li>"
             "<li>Ceny ±20 %: największy wpływ mają kuchnia, zabudowy i łazienki — oferty stolarzy w E3.</li>"
             "<li>Elementy I-A mają twarde terminy budowy (strop, okna, wylewki) — zestawienie WK/WS/WE w E2–E4.</li></ul>")
    H.append("<h2>9. Pliki</h2><ul><li>E1_brief_i_etapy.pdf</li><li>CSV/: E1_program_funkcjonalny, E1_przechowywanie, E1_rozstrzygniecia, E1_kosztorys, E1_etapy</li><li>_generator/e1.py</li></ul></body></html>")
    hp = src.GEN / "out" / "E1_opis.html"
    hp.write_text("\n".join(H), encoding="utf-8")
    pdf = OUT / "E1_brief_i_etapy.pdf"
    subprocess.run([r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf-no-header", f"--print-to-pdf={pdf}", hp.as_uri()], check=False, timeout=300, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # kontrole
    errs = 0
    errs += sum(1 for k in [f"K{i}" for i in range(1, 27)] if k not in RESOLVE)
    errs += sum(1 for r in rows if r["q"] <= 0 or r["who"] not in WHO)
    errs += abs(round(sum(t["full"] for t in tot.values())) - round(sum(r["full"] for r in rows)))
    print(f"Etap I: z pracą własną {zl(I_own)} zł, z wykonawcą {zl(I_full)} zł; po przesunięciach {zl(I_full - cut_sum)} zł")
    print(f"Dom I–III: {zl(house)} / {zl(house_own)} zł ({zl(summary['per_m2'])} / {zl(summary['per_m2_own'])} zł/m²); ogród {zl(garden)} zł")
    for k, d in STAGES:
        print(f"  {k:5s} mat {zl(tot[k]['mat']):>9s}  rob {zl(tot[k]['rob']):>8s}  razem+10% {zl(tot[k]['full_r']):>9s}  własna+10% {zl(tot[k]['own_r']):>9s}")
    print("K bez rozstrzygnięcia / błędne pozycje / niezgodność sum:", errs, "| PDF:", pdf.exists())


if __name__ == "__main__":
    main()
