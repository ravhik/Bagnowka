# -*- coding: utf-8 -*-
"""E2 rev. B — rzuty w konwencji W01 (obramowane numery pomieszczeń, bloki z numerem pozycji, szafy z „X”,
sanitariaty/AGD osobnym kolorem, opisy w tabelach) + szczegóły wykończenia: posadzki (siatka gresu, deski, panele),
kody wykończeń ścian i drzwi, karty pomieszczeń (A4) ze specyfikacją pozycji. Układ mebli = E2 (e2.F_, kontrole e2.checks)."""
import math

from shapely.geometry import LineString, box
from shapely.ops import unary_union

import e0_plans as P
import e2
import src
import wlib as L

S = 50.0
MEB, SAN, NUM, POS, SCI = "W-MEBLE", "W-SAN", "W-NUMER", "A_Posadzki", "W-SCIANY-WYK"
SANITARY = {"K05", "K06", "K07", "K11", "K14", "W02", "W03", "L01", "L02", "L04", "A03", "A04", "A05", "A07", "A08", "R01", "R04", "A01"}
# orientacja oparcia/wezgłowia: strona prostokąta przy ścianie
BACK = {"S01": "W", "S02": "S", "B02": "E", "D01": "N", "C01": "N", "M01": "S", "D05": "N", "C05": "N", "M03": "S", "O03": "W", "E12": "W"}
WARDROBE = {"G01", "G02", "B01", "O05", "E10", "J03", "D02", "C02", "M02", "H01", "R03", "K10", "K12", "K15", "P01", "P03"}

# ---------------------------------------------------------------- kody wykończeń
FIN = {
    "P1": "gres rektyfikowany 120 × 60 (ciepły jasny beż, mat R10), fuga 2 mm w kolorze płytki, układ wzdłuż osi wsch.–zach.",
    "P2": "deska warstwowa dąb naturalny przygaszony, 2-warstw. 14 mm (lamela 3,5 mm), 180 × 1800–2200, lakier mat twardy, klejona — cały salon",
    "P3": "panele laminowane AC5/33, 10 mm, dąb jasny (dopasowany do Woodec Turner Oak), do podłogówki (R ≤ 0,05)",
    "P4": "gres techniczny 60 × 60 szary jasny, mat",
    "P5": "gres 120 × 60 jak P1, w łazienkach antypoślizg R10/B, spadek do odpływu liniowego",
    "Ś1": "tynk gipsowy + gładź, farba lateksowa mat kl. 1 ciepła biel NCS S 1502-Y50R",
    "Ś2": "płytki 120 × 60 jasny kremowo-beżowy mat do sufitu (strefa mokra), hydroizolacja",
    "Ś3": "płytki 120 × 60 jak Ś2 do h 1,20 + farba Ś1 powyżej",
    "Ś4": "płytki ryflowane/drobne białe za lustrem (h 0,90–2,10), podświetlane LED lustra",
    "Ś5": "okładzina ścian: płyta meblowa dąb (Turner Oak) 18 mm na stelażu, cokół cofnięty 2 cm",
    "Ś6": "tapeta winylowa zmywalna o strukturze lnu (ciepła biel), LED liniowy z góry",
    "Ś7": "pas nad blatem z konglomeratu (jak blat), h 0,55",
    "Ś8": "płytka zabudowa ściany TV: płyta drewnopodobna 18 mm / GK, głębokość wieszaka 6–8 cm, LED góra-dół",
    "L1": "listwa przypodłogowa prosta 8 cm (typ Vox Espumo), malowana w kolorze ściany",
    "L2": "cokół z płytek P1/P5 h 8 cm, krawędź szlifowana",
    "D1": "drzwi 80/200 gładkie, lakier mat ciepła biel, ościeżnica regulowana, zawiasy ukryte, klamka stal szczotkowana",
    "D2": "drzwi 80/200 kasetowe (garderoba 1.06), lakier mat",
    "D3": "drzwi przesuwne naścienne 90/200 z domykiem, płyta lakierowana mat (1.12)",
    "D4": "drzwi ukryte licowane z frontami kuchni, otwierane do spiżarni, zawias 3D",
    "D5": "drzwi łazienkowe 80/200 jak D1, podcięcie/tuleja wentylacyjna",
}
ROOMFIN = {  # posadzka, ściany, sufit, listwa, uwagi
    "1.01": ("P1", "Ś1, Ś5 (ściana z lustrem)", "tynk malowany + obniżenie GK z LED", "L2"),
    "1.02": ("P1", "Ś1", "tynk malowany", "L2"), "1.03": ("P1", "Ś1, Ś3 przy zlewie", "tynk malowany", "L2"),
    "1.04": ("P3", "Ś1", "tynk malowany, karnisz GK z LED", "L1"), "1.05": ("P5", "Ś2 prysznic, Ś3, Ś4 za lustrem", "GK wodoodporna, wnęka LED", "—"),
    "1.06": ("P3", "Ś1", "tynk malowany", "L1"), "1.07": ("P3", "Ś1, Ś8 ściana TV, LED za łóżkiem", "tynk malowany, karnisz GK z LED", "L1"),
    "1.08": ("P5", "Ś3, Ś4 za lustrem", "tynk malowany", "—"), "1.09": ("P2 (cały salon, także pod szafką RTV) / P1 (pas przy kominku)", "Ś1, Ś8 ściana TV, Ś6 opcja", "obniżenie GK z LED, karnisz GK", "L1"),
    "1.10": ("P1", "Ś1, Ś6 przy stole (tapeta 3D z LED — etap III)", "obniżenie GK z LED nad stołem", "L2"),
    "1.11": ("P1", "Ś1, Ś7 nad blatem", "tynk malowany, kieszeń GK zasłony", "L2"), "1.12": ("P1", "Ś5", "tynk malowany", "L2"),
    "1.13": ("P1", "Ś1", "tynk malowany", "L2"), "1.14": ("P4", "Ś1", "tynk malowany", "—"), "1.15": ("P4 (etap III)", "Ś1", "—", "—"),
    "2.01": ("P3", "Ś1", "GK malowana", "L1"), "2.02": ("P3", "Ś1", "GK malowana, skosy", "L1"), "2.03": ("P5", "Ś2 prysznic i wanna, Ś3, Ś4 za lustrem", "GK wodoodporna, skos", "—"),
    "2.04": ("P3", "Ś1", "GK malowana, skosy", "L1"), "2.05": ("P3", "Ś1", "GK malowana, skos", "L1"), "2.06": ("P3 + maty gumowe", "Ś1", "GK po skosach", "L1"),
    "2.07": ("P4", "Ś1", "GK", "—"),
}
FLOORMAT = {"P1": "grid", "P5": "grid", "P2": "plank", "P3": "lam", "P4": "grid6"}
WALLFIN = [  # (kod, kond., linia wzdłuż lica)
    ("Ś7", 0, (2680, -13180, 2680, -8980)), ("Ś5", 0, (11520, -8300, 11520, -4900)), ("Ś8", 0, (13440, -16600, 13440, -13500)),
    ("Ś5", 0, (6600, -8260, 9540, -8260)), ("Ś2", 0, (17620, -10980, 17620, -9780)), ("Ś4", 0, (15800, -7640, 17400, -7640)),
    ("Ś4", 0, (12560, -11640, 13440, -11640)), ("Ś8", 0, (13660, -16000, 13660, -14400)), ("Ś6", 0, (6600, -9560, 9800, -9560)),
    ("Ś2", 1, (11160, -8160, 12120, -8160)), ("Ś4", 1, (12120, -7150, 12120, -6000)), ("Ś2", 1, (8200, -4620, 10000, -4620)),
]
DOORCODE = {(10675, -4660): None, (12900, -9914): "D5", (14820, -10004): "D1", (14480, -7444): "D1", (13080, -8394): "D1",
            (15495, -8789): "D5", (15495, -12239): "D2", (8440, -6395): "D3", (7785, -5460): "EI", (1230, -6925): "EI",
            (12880, -8394): "D1", (10560, -8484): "D5", (4620, -8394): "D1", (13565, -9443): "D1", (4620, -10827): "D1", (12360, -10917): "D1"}

# ---------------------------------------------------------------- specyfikacja pozycji (karty pomieszczeń)
SPEC = {
    "K01": "Ciąg dolny 420 × 62 × 91: korpusy 18 mm białe, fronty lakier mat ciepła biel (NCS S 1502-Y50R), uchwyty krawędziowe jasne, cokół 10 cm aluminium, blat konglomerat 2 cm Technistone Noble Ivory White polerowany",
    "K02": "Narożnik 60: szuflady narożne/LeMans, blat ciągły", "K03": "Szafka 40: filtr Aquaphor Morion RO + szuflada", "K04": "Kącik kawowy 60: ekspres Solis Perfetta, gniazdo w ścianie, LED we wnęce GK nad blatem",
    "K05": "Szafka zlewowa 80: zlew BLANCO ETAGON 700-U podblatowy, bateria CATRIS-S Flexo Filter (stal szczotkowana), segregacja 4 frakcje w szufladzie",
    "K06": "Zmywarka 60 w pełnej zabudowie, front jak K01", "K07": "Szafka 60 z płytą indukcyjną 60 (4 pola), szuflada na garnki; okap przyścienny ozdobny 90 z silnikiem zewnętrznym (D5)",
    "K08": "Szafka 60: 1 niska + 2 równe szuflady (Blum, pełny wysuw, 70 kg)",
    "K10": "Wysoka 40: cargo spożywcze, fronty okleina dąb Turner Oak (wysoka zabudowa w drewnie)", "K11": "Wnęka 80 na lodówkę Haier 70 wolnostojącą (czarne szkło), bez blendy, wentylacja cokołu",
    "K12": "Cargo 30 (przyprawy, deski)", "K13": "Drzwi ukryte do spiżarni (D4), front dąb jak zabudowa", "K14": "Słupek 60: piekarnik z pirolizą na wys. oczu + szuflady",
    "K15": "Wysoka 34: blachy/tace (pod biegiem schodów, h 2,30)",
    "K20": "Półwysep 240 × 95: od kuchni 3 × 80 po 3 szuflady, od jadalni panel dąb + nadwieszenie 35 cm, blat konglomerat, gniazdo w blacie po stronie hokerów",
    "K21": "Kieszeń GK 42 × 30 do sufitu z LED: chowa zasłonę przeszklenia O6", "K22": "Witryna 35 z LED (wariant B): szkło bezbarwne, półki szklane, plecy dąb",
    "K23": "Hoker standardowy (siedzisko h 65), tapicerowany, obrotowy", "K24": "Hoker jw.", "K25": "Hoker jw.",
    "J01": "Stół 200 × 100, blat dąb lity olejowany twardo, rozkładany do 340 (2 dostawki wsch.)", "J02": "Strefa rozłożenia stołu",
    "J03": "Szafa gospodarcza pod schodami: fronty jak ściana (bezuchwytowe), rewizja LZ-J, gniazdo", "J04": "Stacja robota parteru: wnęka 50 × 100, h 1,5, gniazdo, wentylacja",
    "J05": "Legowisko psa: wnęka otwarta 50 × 100, poduszka zmywalna",
    "J10": "Krzesło obrotowe tapicerowane bez podłokietników (typ Kave Home Jenna / Lepukka Alison)",
    "S01": "Sofa modułowa głęboka 105, na nóżkach, tkanina strukturalna odporna na pazury (Martindale > 50 000), regulowane zagłówki, podnóżki", "S02": "Szezlong sofy (przy oknie)",
    "S03": "Stolik kawowy 120 × 70, blat dąb / konglomerat", "S04": "Fotel obrotowy kompaktowy", "S05": "Szafka RTV 240 × 45 na nóżkach z blendą, płyta drewnopodobna bez lakieru, wentylowana półka na amplituner, LAN + gniazda",
    "S06": "TV 85\" (docelowo 98\") na wieszaku w płytkiej zabudowie Ś8, środek ekranu h 1,05", "S07": "Kolumna wolnostojąca L", "S08": "Kolumna wolnostojąca P",
    "S09": "Kominek narożny: wkład szczelny 4–6 kW z powietrzem zewn. Ø120, obudowa GK ogniochronna + płyta konglomerat, półka wzdłuż wkładu, schowek na szczotkę i drewno",
    "S10": "Fikus dębolistny w czarnej donicy", "S11": "Miejsce na choinkę z gniazdem",
    "W01": "Stelaż WC z zabudową GK + płytki, szafka nad stelażem (fronty jak łazienka)", "W02": "Miska WC wisząca bezrantowa, deska wolnoopadająca",
    "W03": "Umywalka prostokątna podblatowa w blacie konglomerat 90 × 45 (miejsce na mydło i telefon), szafka podwieszana z szufladą, bateria stojąca stal szczotkowana, lustro LED nad",
    "L01": "Blat 160 × 50 Corian zintegrowany z 2 umywalkami (wariant A: konglomerat + 2 podblatowe), szafka podwieszana 2 szuflady (dąb), baterie stojące stal szczotkowana; nad blatem płytka szafka z lustrem, LED pod szafką, gniazda w szafce",
    "L02": "Kabina 110 × 120 Radaway, drzwi uchylne, szkło 8 mm, bez brodzika, odpływ liniowy przy ścianie, bateria podtynkowa termostatyczna: deszczownica 30 cm + słuchawka klasyczna; wnęka 110 × 30 z LED w ścianie płd.",
    "L03": "Stelaż WC z zabudową GK + płytki, szafka nad stelażem", "L04": "WC wiszące + bidetta (bateria podtynkowa z rączką)", "L05": "Wieszaki: 3 kąpielowe, 2 do twarzy, 1 do rąk (stal szczotkowana)",
    "G01": "Szafy garderoby 2,0 mb, drążek + półki + szuflady, LED z czujnikiem", "G02": "Regał/szafa 0,7 mb (obudowa wnęki 1.05 po stronie garderoby)",
    "B01": "Szafa w przejściu 3,4 mb, drzwi otwierane, fronty lakier mat, LED wewnątrz", "B02": "Łóżko 180 × 200 istniejące (Tapirobek, Fargotex Zoya 40266), LED za wezgłowiem",
    "B03": "Szafka nocna z szufladami, kinkiet SM2 nad", "B04": "Szafka nocna z szufladami, kinkiet SM3 nad", "B05": "TV 75\" w płytkiej zabudowie Ś8 z LED (Ambilight DIY)", "B06": "Kwiat w narożniku",
    "O01": "Biurko istniejące 160 × 80 (wymiary do potwierdzenia), lampa zadaniowa, LAN", "O02": "Krzesło biurowe", "O03": "Sofa rozkładana dla gości 200 × 90 (po rozłożeniu 200 × 160)",
    "O04": "Strefa sofy rozłożonej", "O05": "Szafa 120 × 60 (tło kamery, fronty mat)",
    "E01": "Konsola podwieszana 90 × 30 z szufladą na klucze, dąb", "E02": "2 lustra pionowe 35 × 190 z LED między nimi, pełna postać (wariant B: półokrągłe 80 × 200)", "E03": "Lustro półokrągłe 80 × 200 z LED (wariant B)",
    "E04": "Pufa tapicerowana Ø45",
    "E10": "Szafy zamknięte 3,0 mb (h 2,40): drążek 1,4 m, 8 szuflad na buty 60 × 35 (Legrabox 40 kg), 5 szuflad na czapki/szaliki, fronty z uchwytami, LED",
    "E11": "Szafka na buty 140 × 35 (kapcie, kalosze) + półka na torby", "E12": "Siedzisko 85 × 42 + 10 haczyków na kurtki codzienne",
    "P01": "Regał 40 cm, 5 półek (zapasy)", "P02": "Blat 220 × 60 z szafkami: mała lodówka 55, mikrofalówka, AirFryer, opiekacz", "P03": "Regał 40 cm (napoje, karma)",
    "R01": "Słupek pralka + suszarka (łącznik), na podeście 30 cm z szufladą", "R02": "Kosz zrzutu prania pod otworem Ø300, front uchylny", "R03": "Szafa: mop, odkurzacz pionowy (gniazdo), środki czystości",
    "R04": "Zlew gospodarczy w blacie konglomerat + szafki",
    "D01": "Łóżko 90 × 200 pod skosem (h nad łóżkiem ≥ 1,2)", "D02": "Szafa 2,2 mb pod płaskim sufitem, LED z czujnikiem", "D03": "Biurko 120 × 60 przy oknie + lampa zadaniowa", "D04": "Regał niski pod skosem",
    "D05": "Łóżko 140 × 200 (za ≈8 lat)", "D06": "Biurko 140 × 70 + lampa zadaniowa (za ≈8 lat)",
    "C01": "Łóżko 90 × 200 pod skosem", "C02": "Szafa 2,2 mb", "C03": "Biurko 120 × 60 przy oknie", "C04": "Regał niski pod skosem", "C05": "Łóżko 120 × 200 (za ≈8 lat)", "C06": "Biurko 140 × 70 (za ≈8 lat)",
    "M01": "Łóżko 90 × 200 pod połacią płd.", "M02": "Szafa 2,2 mb", "M03": "Łóżko 120 × 200 (za ≈8 lat)", "M04": "Biurko 120 + lampa (za ≈8 lat)",
    "A01": "Sauna sucha 210 × 150 × 205 na wymiar (świerk/osika), ława 60 + wysuwany stołek, piec ≈6 kW, drzwi szklane 70 × 190 od płn., LED pod ławą",
    "A02": "Stelaż WC z zabudową GK + płytki, szafka nad stelażem", "A03": "WC wiszące + bidetta", "A04": "Wanna przyścienna 180 × 80 do zabudowy, odpływ boczny, bateria podtynkowa, półka pod skosem z LED",
    "A05": "Umywalka 115 podblatowa w blacie konglomerat, szafka z 3 przegrodami (dla każdego dziecka) + szuflady, lustro LED podgrzewane", "A06": "Szafka ze zrzutem prania (klapa), ręczniki, środki czystości",
    "A07": "Kabina 100 × 100 zamknięta, drzwi uchylne, odpływ liniowy, deszczownica + słuchawka, wnęka w ścianie z baterią", "A08": "2 umywalki na blacie 140 (wariant B) ze zrzutem w szafce",
    "H01": "Szafa na pościel 1,7 mb, h 1,95 (pod połacią)", "H02": "Fotel do czytania przy oknie", "H03": "Regał na książki",
    "T01": "Bieżnia (składana, na kółkach)", "T02": "Orbitrek", "T03": "Brama do ćwiczeń (kotwy do stropu/ściany — do sprawdzenia)", "T04": "Piłkarzyki 140 × 75",
    "T05": "Stół do ping-ponga złożony (160 × 50 × 155)", "T06": "Stół do ping-ponga w kieszeni 2.07 (wariant A)", "T07": "Strefa stołu rozłożonego 274 × 153", "T08": "Strefa gracza", "T09": "Strefa gracza",
    "T10": "RP1 w nowym położeniu (wariant A)", "T11": "Stacja robota piętra",
}


def rr(msp, x1, y1, x2, y2, lay, r=0.0):
    if r <= 0:
        return L.rect(msp, x1, y1, x2, y2, lay)
    pts = []
    for cx, cy, a0 in ((x2 - r, y2 - r, 0), (x1 + r, y2 - r, 90), (x1 + r, y1 + r, 180), (x2 - r, y1 + r, 270)):
        pts += [(cx + r * math.cos(math.radians(a0 + k * 15)), cy + r * math.sin(math.radians(a0 + k * 15))) for k in range(7)]
    return L.pline(msp, pts, lay, close=True)


def symbol(msp, f):
    fid, rect, kind, desc = f[0], f[3], f[6], f[5]
    x1, y1, x2, y2 = rect
    w, h = x2 - x1, y2 - y1
    lay = SAN if fid in SANITARY else MEB
    if kind == "strefa":
        e = L.rect(msp, x1, y1, x2, y2, "W-STREFY")
        e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
        return
    if kind == "krzeslo":
        if fid.startswith(("J1", "J2")):                        # krzesło jadalni z oparciem od strony przeciwnej do stołu
            L.rect(msp, x1 + 20, y1 + 20, x2 - 20, y2 - 20, MEB)
            yb = y2 - 90 if (y1 + y2) / 2 > -11530 else y1 + 90
            L.line(msp, (x1 + 20, yb), (x2 - 20, yb), MEB)
        else:
            cx, cy, r = (x1 + x2) / 2, (y1 + y2) / 2, min(w, h) / 2
            msp.add_circle((cx, cy), r, dxfattribs={"layer": MEB})
            if fid in ("S10", "B06"):
                for k in range(6):
                    a = math.radians(k * 60)
                    L.line(msp, (cx + 0.25 * r * math.cos(a), cy + 0.25 * r * math.sin(a)), (cx + 0.85 * r * math.cos(a), cy + 0.85 * r * math.sin(a)), MEB)
            elif fid == "S04":
                msp.add_arc((cx, cy), r * 0.78, 200, 340, dxfattribs={"layer": MEB})
        return
    L.rect(msp, x1, y1, x2, y2, lay)
    if fid in WARDROBE:
        L.line(msp, (x1, y1), (x2, y2), lay)
        L.line(msp, (x1, y2), (x2, y1), lay)
        return
    if fid in BACK:                                             # sofy i łóżka
        side = BACK[fid]
        d = 200 if fid.startswith("S") else 90
        if side == "W":
            L.line(msp, (x1 + d, y1), (x1 + d, y2), lay)
        elif side == "E":
            L.line(msp, (x2 - d, y1), (x2 - d, y2), lay)
        elif side == "N":
            L.line(msp, (x1, y2 - d), (x2, y2 - d), lay)
        else:
            L.line(msp, (x1, y1 + d), (x2, y1 + d), lay)
        if fid.startswith(("B", "D0", "C0", "M0")) and fid not in ("D02", "D03", "D04", "D06", "C02", "C03", "C04", "C06", "M02", "M04"):
            n = 2 if (w if side in "NS" else h) > 1300 else 1
            span = (x1, x2) if side in "NS" else (y1, y2)
            for k in range(n):
                a = span[0] + (span[1] - span[0]) * (k + 0.5) / n
                if side == "E":
                    rr(msp, x2 - d - 400, a - 300, x2 - d - 50, a + 300, lay, 60)
                elif side == "N":
                    rr(msp, a - 300, y2 - d - 400, a + 300, y2 - d - 50, lay, 60)
                elif side == "S":
                    rr(msp, a - 300, y1 + d + 50, a + 300, y1 + d + 400, lay, 60)
            fold = 0.33
            if side == "E":
                L.line(msp, (x2 - (x2 - x1) * fold - d, y1), (x2 - (x2 - x1) * fold - d, y2), lay)
            elif side == "N":
                L.line(msp, (x1, y2 - (y2 - y1) * fold - d), (x2, y2 - (y2 - y1) * fold - d), lay)
            elif side == "S":
                L.line(msp, (x1, y1 + (y2 - y1) * fold + d), (x2, y1 + (y2 - y1) * fold + d), lay)
        elif fid == "S01":
            for k in (1, 2):
                yy = y1 + h * k / 3
                L.line(msp, (x1 + 200, yy), (x2, yy), lay)
        return
    if fid == "K05" or fid in ("W03", "L01", "A05", "A08", "R04"):     # umywalki / zlewy
        n = 2 if fid in ("L01", "A08") else 1
        horiz = w >= h
        for k in range(n):
            if horiz:
                cx = x1 + w * (k + 0.5) / n
                rr(msp, cx - 220, y1 + 70, cx + 220, y2 - 110, lay, 80)
                msp.add_circle((cx, y2 - 60), 25, dxfattribs={"layer": lay})
            else:
                cy = y1 + h * (k + 0.5) / n
                xb0, xb1 = (x1 + 80, x2 - 120) if fid != "K05" else (x1 + 130, x2 - 60)
                rr(msp, xb0, cy - 220 if fid != "K05" else cy - 330, xb1, cy + 220 if fid != "K05" else cy + 330, lay, 80)
                msp.add_circle(((x2 - 60) if fid != "K05" else (x1 + 60), cy), 25, dxfattribs={"layer": lay})
        return
    if fid == "K07":
        for dx in (0.3, 0.7):
            for dy in (0.3, 0.7):
                msp.add_circle((x1 + w * dx, y1 + h * dy), min(w, h) * 0.16, dxfattribs={"layer": lay})
        return
    if fid in ("K06", "K14", "K11"):
        L.rect(msp, x1 + 40, y1 + 40, x2 - 40, y2 - 40, lay).dxf.linetype = "DASHED"
        return
    if fid in ("W02", "L04", "A03"):                            # miska WC
        horiz = w >= h
        if horiz:
            pts = [(x1, y1 + 30), (x1 + w * 0.45, y1 + 30)] + [((x1 + w * 0.45) + (h / 2 - 30) * math.sin(math.radians(a)), (y1 + y2) / 2 - (h / 2 - 30) * math.cos(math.radians(a))) for a in range(0, 181, 20)] + [(x1, y2 - 30)]
            L.pline(msp, pts, lay, close=True)
        return
    if fid in ("L02", "A07"):                                   # kabina z odpływem liniowym i drzwiami uchylnymi
        L.line(msp, (x1 + 80, y1 + 120), (x2 - 80, y1 + 120), lay)
        L.line(msp, (x1, y1), (x2, y2), lay)
        L.line(msp, (x1, y2), (x2, y1), lay)
        return
    if fid == "A04":
        rr(msp, x1 + 70, y1 + 70, x2 - 70, y2 - 70, lay, 250)
        msp.add_circle((x2 - 250, (y1 + y2) / 2), 30, dxfattribs={"layer": lay})
        return
    if fid == "A01":                                            # sauna: ława + stołek + piec
        L.line(msp, (x1, y1 + 600), (x2, y1 + 600), lay)
        L.rect(msp, x2 - 450, y2 - 450, x2 - 100, y2 - 100, lay)
        L.line(msp, (x1 + 150, y2 - 150), (x1 + 650, y2 - 150), lay)
        return
    if fid == "R01":
        msp.add_circle(((x1 + x2) / 2, (y1 + y2) / 2), min(w, h) * 0.32, dxfattribs={"layer": lay})
        return
    if fid in ("K20",):                                         # półwysep: moduły od kuchni + nadwieszenie
        L.line(msp, (x1 + 600, y1), (x1 + 600, y2), lay)
        for k in (1, 2):
            L.line(msp, (x1, y1 + h * k / 3), (x1 + 600, y1 + h * k / 3), lay)
        return
    if fid == "K01":
        L.line(msp, (x2 - 20, y1), (x2 - 20, y2), lay)
        return
    if fid in ("T01", "T02", "T03", "T04"):
        L.rect(msp, x1 + w * 0.2, y1 + h * 0.1, x2 - w * 0.2, y2 - h * 0.1, lay)
        return
    if fid in ("P01", "P03", "H03", "D04", "C04"):
        L.line(msp, (x1 + w / 2, y1), (x1 + w / 2, y2), lay) if h > w else L.line(msp, (x1, y1 + h / 2), (x2, y1 + h / 2), lay)


def floors(msp, floor):
    rooms = src.room_polys(floor)
    for name, poly in rooms.items():
        code = ROOMFIN.get(name, ("—",))[0][:2]
        kind = FLOORMAT.get(code)
        if not kind:
            continue
        g = poly.buffer(-20)
        if name == "1.09":                                      # W2: deska w strefie sofy, gres przy kominku i przejściu
            wood = g.intersection(box(9200, -17500, 13460, -13100))
            draw_pattern(msp, wood, "plank")
            draw_pattern(msp, g.difference(box(9200, -17500, 13460, -13100)), "grid")
            for pa, pb in (((9200, -13100), (13460, -13100)),):
                e = L.line(msp, pa, pb, POS)
                e.dxf.linetype, e.dxf.ltscale, e.dxf.color, e.dxf.lineweight = "DASHED", S * 0.3, 8, 25
            continue
        draw_pattern(msp, g, kind)


def draw_pattern(msp, g, kind):
    if g.is_empty:
        return
    x1, y1, x2, y2 = g.bounds
    lines = []
    if kind in ("grid", "grid6"):
        sx, sy = (1200, 600) if kind == "grid" else (600, 600)
        lines += [LineString([(x, y1), (x, y2)]) for x in _rng(x1, x2, sx)] + [LineString([(x1, y), (x2, y)]) for y in _rng(y1, y2, sy)]
    elif kind == "plank":
        lines += [LineString([(x1, y), (x2, y)]) for y in _rng(y1, y2, 180)]
    elif kind == "lam":
        lines += [LineString([(x1, y), (x2, y)]) for y in _rng(y1, y2, 192)]
    for ln in lines:
        c = ln.intersection(g)
        for s in ([c] if c.geom_type == "LineString" else list(getattr(c, "geoms", []))):
            if s.geom_type == "LineString" and s.length > 50:
                e = L.line(msp, s.coords[0], s.coords[-1], POS)
                e.rgb = (222, 222, 222)
                e.dxf.lineweight = 0


def _rng(a, b, step):
    v = math.ceil(a / step) * step
    while v < b:
        yield v
        v += step


def number_in(msp, placer, rect, txt, h=1.8):
    x1, y1, x2, y2 = rect
    tw, th = L.text_width(txt, h * S) + 0.5 * S, h * S * 1.35
    cands = [((x1 + x2) / 2, (y1 + y2) / 2)] + [((x1 + x2) / 2 + dx * (x2 - x1) / 4, (y1 + y2) / 2 + dy * (y2 - y1) / 4) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))]
    for cx, cy in cands:
        b = (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)
        if b[0] >= x1 and b[2] <= x2 and b[1] >= y1 and b[3] <= y2 and placer.free(b, 0.0, True):
            P_mask(msp, b)
            L.text(msp, txt, (cx, cy), h * S, NUM, "OPIS-B", "MIDDLE_CENTER", color=4)
            placer.add_obstacle(*b)
            return
    P.tag(msp, placer, [(txt, h, "OPIS-WB")], ((x1 + x2) / 2, (y1 + y2) / 2), r=max(40, min(x2 - x1, y2 - y1) / 2), color=4, rings=40)


def P_mask(msp, b):
    hh = msp.add_hatch(dxfattribs={"layer": NUM})
    hh.set_solid_fill(color=7, rgb=(255, 255, 255))
    hh.paths.add_polyline_path([(b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])], is_closed=True)


SHEETS = [("E2-01", 0, "R", "Układ funkcjonalny i wykończenie — parter (wariant rekomendowany)"),
          ("E2-02", 1, "R", "Układ funkcjonalny i wykończenie — piętro dziś (wariant rekomendowany)"),
          ("E2-03", 0, "V", "Warianty — parter (witryna przy półwyspie, lustro półokrągłe, stół rozłożony)"),
          ("E2-04", 1, "V", "Warianty — piętro za ≈8 lat, 2 umywalki 2.03, kieszeń ping-ponga, strefa gry")]


def numbering(floor, sheet):
    out, cnt = {}, {}
    for f in e2.items(floor, sheet):
        if (f[6] == "strefa" and f[0] not in ("J02", "O04", "S11", "T07")) or f[0] in ("K01",):
            continue
        cnt[f[2]] = cnt.get(f[2], 0) + 1
        out[f[0]] = f"{cnt[f[2]]:02d}"
    return out


def build(num, floor, sheet, title):
    P.LATER.clear()
    L.REV, L.STADIUM = "E2-B", "Stadium: KONCEPCJA • etap E2 (rev. B) układ funkcjonalny i wykończenie • 2026-12-10"
    doc, msp, labels = P.load_base(floor)
    for nm, col, lw in ((MEB, 4, 18), (SAN, 3, 18), (NUM, 4, 13), ("W-STREFY", 8, 13), (POS, 9, 5), (SCI, 6, 50), ("W-POM-NR", 7, 25)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    sh = L.Sheet(msp, "A2", S, (-2300.0, -19200.0), num, title, "Rzut z wyposażeniem 1:50 — numery pozycji wg kart pomieszczeń (E2_karty_pomieszczen.pdf); kody wykończeń w legendzie")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(418, 402)), cell=400.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(418, 10), *sh.m(590, 410))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))
    P.base_obstacles(msp, placer)
    P.PL[0] = placer
    floors(msp, floor)
    its = e2.items(floor, sheet)
    for f in its:
        symbol(msp, f)
    for name, fl, hng, dc, do, w, shs in e2.NEW_DOORS:
        if fl == floor and sheet in shs:
            a0, a1 = math.degrees(math.atan2(dc[1], dc[0])), math.degrees(math.atan2(do[1], do[0]))
            msp.add_arc(hng, w, min(a0, a1), max(a0, a1), dxfattribs={"layer": MEB})
            L.line(msp, hng, (hng[0] + do[0] * w, hng[1] + do[1] * w), MEB)
    for code, fl, ln in WALLFIN:
        if fl == floor:
            L.line(msp, ln[:2], ln[2:], SCI)
    if floor == 1:
        L.line(msp, (5722, -9578), (9882, -9578), MEB)
        e2.hcontours(msp, placer)
    for e in list(msp):
        if e.dxf.layer in (MEB, SAN, SCI, "W-STREFY", "W-SKOS") and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
    # numery pomieszczeń w ramce (W01)
    for name, (x, y) in labels:
        if name not in src.OZC:
            continue
        hh = 3.0 * S
        tw = L.text_width(name, hh) + 1.6 * S
        cand = sorted({(dx, dy) for dx in range(-3000, 3001, 300) for dy in range(-3000, 3001, 300)}, key=lambda d: math.hypot(*d))
        for dx, dy in cand:
            b = (x + dx - tw / 2, y + dy - hh * 0.85, x + dx + tw / 2, y + dy + hh * 0.85)
            if placer.free(b, 0.0, True):
                break
        P_mask(msp, b)
        L.rect(msp, *b, "W-POM-NR")
        L.text(msp, name, ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), hh, "W-POM-NR", "OPIS", "MIDDLE_CENTER")
        placer.add_obstacle(*b)
    nums = numbering(floor, sheet)
    for f in its:
        if f[0] in nums:
            number_in(msp, placer, f[3], nums[f[0]])
    for code, fl, ln in WALLFIN:
        if fl == floor:
            P.tag(msp, placer, [(code, 1.6, "OPIS-WB")], ((ln[0] + ln[2]) / 2, (ln[1] + ln[3]) / 2), r=40, color=6, rings=30)
    for o in P.E0["openings"]:
        if o["kond"] == floor and " → " in o["room"] and "zlikw" not in o["typ"]:
            c = DOORCODE.get(tuple(o["xy"]))
            if c:
                P.tag(msp, placer, [(c, 1.6, "OPIS-WB")], o["xy"], r=60, rings=30)
    P.flush()
    # prawa kolumna: tabela pomieszczeń + legenda wykończeń
    y = 400
    sh.t("ZESTAWIENIE POMIESZCZEŃ", 424, y, 2.6, "S-OPISY", "OPIS-B")
    y -= 5
    for r in P.E0["rooms"]:
        if (r[3] == "parter") == (floor == 0):
            fin = ROOMFIN[r[0]]
            sh.t(r[0], 424, y, 1.8, "S-OPISY", "OPIS-B")
            sh.t(r[1], 437, y, 1.8, "S-OPISY")
            sh.t(f"{r[4]:.2f} m²".replace(".", ","), 470, y, 1.8, "S-OPISY")
            sh.t(f"{fin[0]} • {fin[3]}", 490, y, 1.8, "S-OPISY")
            y -= 3.6
    y -= 3
    sh.t("LEGENDA WYKOŃCZEŃ", 424, y, 2.6, "S-OPISY", "OPIS-B")
    y -= 5
    for k, v in FIN.items():
        lines = L.wrap(v, 1.6, 132)
        sh.t(k, 424, y, 1.7, "S-OPISY", "OPIS-B")
        for i, ln in enumerate(lines):
            sh.t(ln, 432, y, 1.6, "S-OPISY")
            y -= 3.0
        y -= 0.6
    y -= 2
    for a, b in (("01", "numer pozycji wyposażenia w pomieszczeniu (karta pomieszczenia)"), ("▭ X", "szafa / zabudowa wysoka"),
                 ("▭ zielony", "sanitariaty i AGD"), ("━ fiolet", "wykończenie ściany (kod Ś)"), ("siatka / linie", "posadzka: gres 120 × 60, deska, panele")):
        sh.t(a, 424, y, 1.7, "S-OPISY", "OPIS-B")
        sh.t(b, 446, y, 1.7, "S-OPISY")
        y -= 3.4
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path


def main():
    for s in SHEETS:
        print(build(*s))


if __name__ == "__main__":
    main()
