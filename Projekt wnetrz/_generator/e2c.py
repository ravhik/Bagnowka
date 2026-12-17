# -*- coding: utf-8 -*-
"""E2 rev. C — projekt funkcjonalny W01/W02 bez zmian (meble, numery pozycji, ramki pomieszczeń) + punktowe korekty Z-xx
wynikające z decyzji inwestorów ([S], [A2], [A3], K-rozstrzygnięcia). Korekty rysowane na czerwono (W-KOREKTA) z markerem."""
import json
import math

import ezdxf
from ezdxf import bbox
from shapely.geometry import box
from shapely.ops import unary_union

import e0_plans as P
import e2
import e2b
import src
import wlib as L

S = 50.0
KOR = "W-KOREKTA"
KEEP_DROP = {"W_Tabele", "TR-PION", "A_Wymiary", "REF-PION-W02", "K_Infrastruktura", "A_Osie"}
# (Z-id, kond., pom., usuń bloki [nazwy W01/W02], nowe elementy [(fid-symbolu, prostokąt, rodzaj, opis)], nr pozycji, opis korekty, źródło)
CORR = [
    ("Z01", 0, "1.05", ["W105-01_Prysznic_z_wejsciem_od_srodka"], [("L02", (16620, -10980, 17620, -9980), "mebel", "kabina 100 × 100")], "01",
     "Prysznic walk-in → kabina 100 × 100 z drzwiami uchylnymi, bez brodzika, odpływ liniowy; wnęka z LED w ścianie bocznej", "[S] 04, [A2], K3"),
    ("Z02", 0, "1.05", ["W105-02_Umywalka_z_szafka"], [("L01", (15720, -8240, 17520, -7660), "mebel", "blat 180, 2 umywalki")], "02",
     "Na istniejącym blacie 2,0 m dwie umywalki (Corian zintegrowany lub konglomerat + podblatowe), szafka podwieszana 2 szuflady, szafka lustrzana z LED i gniazdami", "[S] 04, [A3]"),
    ("Z03", 0, "1.05", [], [("BID", (16960, -9260, 17260, -9100), "mebel", "bidetta")], "04", "Bidetta przy WC (bateria podtynkowa z rączką)", "[A2]"),
    ("Z04", 0, "1.11", ["W111-02_Zmywarka", "W111-04_Blat_roboczy"], [("K04", (2668, -10848, 3268, -10248), "mebel", "ekspres"), ("K06", (2668, -12274, 3268, -11574), "mebel", "zmywarka")], "02",
     "Zmywarka między zlewem a płytą (zamiana z blatem roboczym); przy zlewie blat z ekspresem Solis i Aquaphor w szafce", "szkic inwestora [A3], v1, K19"),
    ("Z05", 0, "1.11", ["W111-05_Plyta_z_piekarnikiem"], [("K07", (2668, -12929, 3260, -12329), "mebel", "indukcja + okap")], "05",
     "Płyta indukcyjna 60 bez piekarnika pod spodem (szuflady), okap przyścienny z silnikiem zewnętrznym", "[A2] piekarnik w słupku"),
    ("Z06", 0, "1.11", ["W111-01_Lodowka_wysoka"], [("K14", (3460, -9615, 4060, -9015), "mebel", "piekarnik"), ("K11", (4060, -9615, 4860, -9015), "mebel", "lodówka 70")], "06",
     "Słupek z piekarnikiem z pirolizą (wys. oczu) + wnęka 80 na lodówkę Haier 70 wolnostojącą bez blendy", "[A2], [S] 02"),
    ("Z07", 0, "1.11", [], [("K21", (5558, -13180, 5900, -12900), "mebel", "")], "", "Kieszeń GK z LED przy ścianie obok półwyspu — chowa zasłonę przeszklenia (wariant: witryna 35)", "[S] 02 — do wyboru"),
    ("Z08", 0, "1.13", [], [("DOOR_IN", (4720, -8900, 5520, -8100), "drzwi", "")], "", "Drzwi do spiżarni otwierane do środka, licowane z zabudową kuchni", "[S] 02 (v3), [A3]"),
    ("Z09", 0, "1.12", [], [("SLIDE", (8000, -6460, 9000, -6330), "mebel", "")], "", "Drzwi garderoby przesuwne naścienne (na co dzień otwarte)", "[A3]"),
    ("Z10", 0, "1.01", [], [("E01", (11240, -7100, 11540, -6200), "mebel", "konsola"), ("E02", (11490, -5900, 11540, -5100), "modul", "lustra"),
                           ("E04", (11030, -7650, 11470, -7210), "krzeslo", "pufa")], "01",
     "Na ścianie z pralnią: konsola podwieszana z szufladą na klucze, pufa, 2 pionowe lustra z LED (pełna postać)", "[S] 01, [A3]"),
    ("Z11", 0, "1.10", [], [("J03", (6480, -9578, 7280, -8578), "mebel", "szafa"), ("J04", (7280, -9578, 7780, -8578), "mebel", "robot"), ("J05", (7780, -9578, 8270, -8578), "mebel", "pies")], "08",
     "Zabudowa pod schodami: szafa gospodarcza (LZ-J), stacja robota, legowisko psa", "[S] 06, [A2], K7"),
    ("Z12", 0, "1.09", [], [("S04", (12200, -14650, 12800, -14050), "krzeslo", "fotel"), ("S07", (12995, -13800, 13355, -13450), "mebel", ""), ("S08", (12995, -16660, 13355, -16310), "mebel", "")], "05",
     "Fotel obrotowy; kolumny wolnostojące po bokach szafki RTV; TV 85\" → 98\" w płytkiej zabudowie z LED", "[S] 03"),
    ("Z13", 0, "1.08", ["W108-01_WC_kompaktowe"], [("W01", (11692, -10850, 11902, -10200), "mebel", ""), ("W02", (11902, -10715, 12442, -10335), "mebel", "WC")], "01",
     "WC wiszące na stelażu (zabudowa GK + płytki, szafka nad stelażem)", "[A2], [A1]"),
    ("Z14", 0, "1.08", ["W108-02_Umywalka_goscinna"], [("W03", (12578, -11620, 13438, -11182), "mebel", "")], "02",
     "Umywalka prostokątna podblatowa w blacie 86 cm (miejsce na mydło i telefon), szafka podwieszana", "[S] 04 (WC v3)"),
    ("Z15", 0, "1.03", ["W103-02_Suszarka"], [("R02", (11680, -6190, 12300, -5590), "mebel", "kosz")], "02",
     "Suszarka na pralce (słupek); pod zrzutem z 2.03 kosz na pranie w zabudowie", "Q19, K7"),
    ("Z16", 1, "2.03", ["W203-04_Natrysk"], [("A07", (11140, -8180, 12140, -7180), "mebel", "kabina")], "04",
     "Natrysk → kabina 100 × 100 zamknięta, drzwi uchylne, odpływ liniowy, wnęka na ścianie z baterią", "[A2], [A3], K3"),
    ("Z17", 1, "2.03", ["W203-01_Wanna"], [("A04", (10014, -5328, 11814, -4638), "mebel", "wanna 180")], "01",
     "Wanna przyścienna 180 × 70 (zamiast 150), odpływ boczny, bateria podtynkowa, półka pod skosem z LED", "[A2], [S] 05"),
    ("Z18", 1, "2.03", ["W203-05_Rezerwa_kabiny_sauny"], [("A01", (7800, -8240, 9900, -7040), "mebel", "sauna")], "05",
     "Sauna 210 × 120 w całej obudowie W02 (ława 60 + stołek, piec ≈6 kW); maks. możliwe ≈230 × 200 — do decyzji", "Q25, K5"),
    ("Z19", 1, "2.03", [], [("BID", (9810, -5250, 9960, -4900), "mebel", "")], "", "Bidetta przy WC", "[A2]"),
    ("Z20", 1, "2.03", [], [("A06", (11635, -6252, 12180, -5823), "mebel", "zrzut")], "06", "Zrzut prania Ø300 do pralni (otwór w stropie — WK-01) w istniejącej zabudowie W02", "Q19"),
]
SRC_DESC = {  # specyfikacja elementów W01/W02 (karty pomieszczeń)
    "Pralka": "Pralka 60 (słupek z suszarką)", "Suszarka": "Suszarka 60", "Biurko_gabinetu": "Biurko istniejące (wymiary do potwierdzenia), lampa zadaniowa, LAN",
    "Krzeslo_biurowe": "Krzesło biurowe", "Sofa_goscinna_rozkladana": "Sofa rozkładana dla gości", "Regal_na_ksiazki": "Regał na książki", "Szafa_goscinna": "Szafa dla gości, fronty mat",
    "Umywalka_z_szafka": "Umywalka z szafką", "WC_podwieszane": "WC wiszące na stelażu, zabudowa GK + płytki, szafka nad stelażem",
    "Lozko_180_200": "Łóżko 180 × 200 istniejące (Tapirobek, Fargotex Zoya 40266), LED za wezgłowiem", "Szafka_nocna_A": "Szafka nocna z szufladami, kinkiet nad",
    "Szafka_nocna_B": "Szafka nocna z szufladami, kinkiet nad", "Komoda_RTV": "Komoda RTV, TV 75\" w płytkiej zabudowie z LED (Ambilight DIY)",
    "Sofa_trzyosobowa": "Sofa modułowa głęboka (nóżki, tkanina strukturalna odporna na pazury, regulowane zagłówki, podnóżki)", "Szezlong": "Szezlong przy oknie",
    "Stolik_kawowy": "Stolik kawowy (jeden, większy)", "Niska_szafka_medialna": "Szafka RTV na nóżkach z blendą, płyta drewnopodobna bez lakieru; dekoder, PS, amplituner, LAN",
    "Stol_jadalniany": "Stół drewniany prostokątny, rozkładany (6 → 10–15 os.)", "Krzeslo": "Krzesło obrotowe tapicerowane bez podłokietników",
    "Zlew_i_blat": "Zlew BLANCO ETAGON 700-U podblatowy w szafce 80, bateria CATRIS-S Flexo Filter, segregacja 4 frakcje",
    "Miejsce_postojowe": "Miejsce postojowe", "Zasobnik_CWU_rezerwa": "Zasobnik CWU (PW IS)", "Pompa_ciepla_gabaryt_roboczy": "Pompa ciepła (PW IS)",
    "Szafa_gospodarcza": "Szafa gospodarcza (mop, odkurzacz pionowy, środki czystości)", "Biurko_do_nauki": "Biurko do nauki przy oknie + lampa zadaniowa",
    "Szafka_z_umywalka": "Umywalka 1 większa w blacie z konglomeratu, szafka z 3 przegrodami (dla każdego dziecka) + szuflady, lustro LED podgrzewane",
    "WC": "WC wiszące na stelażu", "Lozko_140_200": "Łóżko 140 × 200 (dziś mniejsze wg wieku dziecka)", "Biurko_komputerowe": "Biurko + lampa zadaniowa",
    "Krzeslo_obrotowe": "Krzesło obrotowe", "Komoda": "Komoda", "Bieznia": "Bieżnia", "Stacja_silowa_rezerwa": "Brama / stacja siłowa (kotwienie do sprawdzenia)",
    "Rower_treningowy": "Orbitrek / rower", "Lodowka_wysoka": "Lodówka", "Zmywarka": "Zmywarka 60", "Blat_roboczy": "Blat roboczy",
    "Plyta_z_piekarnikiem": "Płyta z piekarnikiem", "WC_kompaktowe": "WC kompaktowe", "Umywalka_goscinna": "Umywalka", "Prysznic_z_wejsciem_od_srodka": "Prysznic walk-in",
    "Wanna": "Wanna", "Natrysk": "Natrysk", "Rezerwa_kabiny_sauny": "Rezerwa sauny",
}


def load(floor):
    old = set(P.DROP)
    P.DROP.clear()
    P.DROP.update(KEEP_DROP)
    try:
        doc, msp, labels = P.load_base(floor)
    finally:
        P.DROP.clear()
        P.DROP.update(old)
    return doc, msp


def w01_items(msp, floor):
    """Bloki W01/W02 + numery W_Numer_wyposazenia leżące w ich obrysie."""
    nums = [(e.dxf.text.strip(), (e.dxf.insert.x, e.dxf.insert.y)) for e in msp if e.dxftype() == "TEXT" and e.dxf.layer == "W_Numer_wyposazenia"]
    out = []
    for e in msp:
        if e.dxftype() == "INSERT" and e.dxf.layer in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy"):
            b = bbox.extents([e])
            r = (b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
            n = next((t for t, (x, y) in nums if r[0] - 50 <= x <= r[2] + 50 and r[1] - 50 <= y <= r[3] + 50), "")
            room = next((k for k, g in src.room_polys(floor).items() if g.buffer(80).contains(box(*r).centroid)), "?")
            out.append(dict(name=e.dxf.name, rect=r, num=n, room=room, ent=e))
    return out


def apply(floor, doc, msp):
    items = w01_items(msp, floor)
    removed, added = [], []
    for zid, fl, room, rm, new, num, desc, srcs in CORR:
        if fl != floor:
            continue
        for it in items:
            if any(it["name"].endswith(n.split("_", 1)[1]) and it["name"].startswith(n.split("_", 1)[0]) for n in rm):
                r = it["rect"]
                for t in list(msp):
                    if t.dxftype() == "TEXT" and t.dxf.layer == "W_Numer_wyposazenia" and r[0] - 50 <= t.dxf.insert.x <= r[2] + 50 and r[1] - 50 <= t.dxf.insert.y <= r[3] + 50:
                        msp.delete_entity(t)
                msp.delete_entity(it["ent"])
                removed.append((zid, it["name"]))
        n0 = len(msp)
        for fid, rect, kind, lab in new:
            x1, y1, x2, y2 = rect
            if fid == "DOOR_IN":
                msp.add_arc((x1, y1), x2 - x1, 0, 90, dxfattribs={"layer": KOR})
                L.line(msp, (x1, y1), (x1, y1 + (x2 - x1)), KOR)
            elif fid == "SLIDE":
                L.rect(msp, x1, y1, x2, y2, KOR)
                L.line(msp, (x1 - 800, (y1 + y2) / 2), (x2, (y1 + y2) / 2), KOR).dxf.linetype = "DASHED"
            elif fid == "BID":
                L.rect(msp, x1, y1, x2, y2, KOR)
                msp.add_circle(((x1 + x2) / 2, (y1 + y2) / 2), min(x2 - x1, y2 - y1) * 0.3, dxfattribs={"layer": KOR})
            else:
                e2b.symbol(msp, (fid, floor, room, rect, None, lab, kind, {"R"}))
            added.append((zid, fid, rect))
        for e in list(msp)[n0:]:
            e.dxf.layer = KOR
            e.dxf.color = 256
    return items, removed, added


def build(num, floor, title):
    P.LATER.clear()
    L.REV, L.STADIUM = "E2-C", "Stadium: KONCEPCJA • E2 rev. C: projekt funkcjonalny W01/W02 + korekty Z01–Z20 • 2026-12-10"
    doc, msp = load(floor)
    for nm, col, lw in ((KOR, 1, 25), (e2b.POS, 9, 0), (e2b.SCI, 6, 50), ("W-STREFY", 8, 13)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    sh = L.Sheet(msp, "A2", S, (-2300.0, -19200.0), num, title, "Podstawa: projekt funkcjonalny W01/W02 (meble i numery pozycji bez zmian); korekty na czerwono, opis w tabeli Z01–Z20")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(418, 402)), cell=400.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(418, 10), *sh.m(590, 410))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))
    P.PL[0] = placer
    e2b.floors(msp, floor)
    items, removed, added = apply(floor, doc, msp)
    for e in msp:   # przeszkody: ściany, stolarka, meble W01 i korekty, numery W01
        if e.dxf.layer in ("A_Sciany_PB", "A_Stolarka", "A_Schody", "W_Meble", "W_Sanitarne_AGD", "W_Rezerwy", KOR) and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
        elif e.dxftype() == "INSERT" and e.dxf.layer.startswith("W_"):
            b = bbox.extents([e])
            placer.add_obstacle(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
        elif e.dxftype() == "TEXT" and e.dxf.layer in ("W_Numer_wyposazenia", "W_Numer_pomieszczenia", "W_Meble"):
            p = e.dxf.insert
            placer.add_obstacle(p.x - 250, p.y - 200, p.x + 250, p.y + 200)
        elif e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "W_Numer_pomieszczenia":
            b = bbox.extents([e])
            placer.add_obstacle(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
    marks = {}
    for zid, fid, rect in added:
        marks.setdefault(zid, rect)
        if (zid, fid) in ELNUM:
            e2b.number_in(msp, placer, rect, ELNUM[(zid, fid)])
    for zid, fl, room, rm, new, nm, desc, srcs in CORR:
        if fl != floor:
            continue
        x1, y1, x2, y2 = marks[zid]
        P.tag(msp, placer, [(zid, 1.8, "OPIS-WB")], ((x1 + x2) / 2, (y1 + y2) / 2), r=max(60, min(x2 - x1, y2 - y1) / 2), color=1, rings=50)
    P.flush()
    for e in list(msp):
        if e.dxf.layer == NUMLAY:
            e.dxf.color = 1
    y = 400
    sh.t("KOREKTY WZGLĘDEM PROJEKTU FUNKCJONALNEGO", 424, y, 2.6, "S-OPISY", "OPIS-B")
    y -= 5
    for zid, fl, room, rm, new, nm, desc, srcs in CORR:
        if fl != floor:
            continue
        lines = L.wrap(f"{room}: {desc} [{srcs}]", 1.7, 140)
        sh.t(zid, 424, y, 1.8, "S-OPISY", "OPIS-B")
        for ln in lines:
            sh.t(ln, 434, y, 1.7, "S-OPISY")
            y -= 3.2
        y -= 0.8
    y -= 3
    sh.t("WYKOŃCZENIA (kody — karty pomieszczeń)", 424, y, 2.4, "S-OPISY", "OPIS-B")
    y -= 4.6
    for r in P.E0["rooms"]:
        if (r[3] == "parter") == (floor == 0):
            fin = e2b.ROOMFIN[r[0]]
            sh.t(f"{r[0]}  {r[1]}", 424, y, 1.7, "S-OPISY", "OPIS-B")
            sh.t(f"posadzka {fin[0]} • ściany {fin[1]} • listwa {fin[3]}", 458, y, 1.6, "S-OPISY")
            y -= 3.2
    y -= 2
    sh.t("Meble i numery pozycji (cyjan/zielony) — z W01/W02 bez zmian; czerwony — korekta Z-xx. Opisy kodów P/Ś/L/D: E2_karty_pomieszczen.pdf.", 424, y, 1.6, "S-OPISY")
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path, items, removed


NUMLAY = "W-NUMER"
ELNUM = {("Z01", "L02"): "01", ("Z02", "L01"): "02", ("Z03", "BID"): "04", ("Z04", "K04"): "04", ("Z04", "K06"): "02", ("Z06", "K14"): "07",
         ("Z06", "K11"): "01", ("Z10", "E01"): "01", ("Z10", "E02"): "02", ("Z10", "E04"): "03", ("Z11", "J03"): "08", ("Z11", "J04"): "09",
         ("Z11", "J05"): "10", ("Z12", "S04"): "05", ("Z12", "S07"): "06", ("Z12", "S08"): "07", ("Z13", "W02"): "01", ("Z14", "W03"): "02",
         ("Z15", "R02"): "05", ("Z16", "A07"): "04", ("Z17", "A04"): "01", ("Z18", "A01"): "05", ("Z19", "BID"): "07", ("Z20", "A06"): "06"}


def main():
    res = {}
    for num, fl, title in (("E2-01", 0, "Układ funkcjonalny — parter (W01 + korekty)"), ("E2-02", 1, "Układ funkcjonalny — piętro (W02 + korekty)")):
        p, items, removed = build(num, fl, title)
        res[num] = dict(path=str(p), items=[dict(name=i["name"], rect=i["rect"], num=i["num"], room=i["room"]) for i in items], removed=removed)
        print(num, "bloki W0x:", len(items), "usunięte/zastąpione:", len(removed))
    # kontrola korekt: w pomieszczeniu, bez kolizji ze skrzydłami drzwi i z pozostawionymi meblami W01/W02
    errs = []
    for zid, fl, room, rm, new, nm, desc, srcs in CORR:
        rooms = unary_union(list(src.room_polys(fl).values()) + ([box(7750, -8300, 10000, -6980)] if fl == 1 else [])).buffer(40, join_style=2)
        doors = [d for d in e2.door_sectors(fl, "X")]
        kept = [i for i in res[f"E2-0{fl + 1}"]["items"] if not any((zid, i["name"]) == r for r in [tuple(x) for x in res[f"E2-0{fl + 1}"]["removed"]])]
        for fid, rect, kind, lab in new:
            g = box(*rect)
            if fid in ("DOOR_IN", "SLIDE"):
                continue
            if not rooms.contains(g):
                errs.append((zid, fid, "poza pomieszczeniem", round(g.difference(rooms).area / 1e6, 3)))
            for nmd, sec in doors:
                if sec.intersection(g).area > 2500:
                    errs.append((zid, fid, "skrzydło " + nmd, round(sec.intersection(g).area / 1e6, 3)))
            for k in kept:
                rem = [x[1] for x in res[f"E2-0{fl + 1}"]["removed"]]
                if k["name"] in rem:
                    continue
                a = box(*k["rect"]).intersection(g).area
                if a > 5000:
                    errs.append((zid, fid, "nakłada się na " + k["name"], round(a / 1e6, 3)))
    res["errors"] = errs
    (src.DATA / "e2c.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("kontrola korekt — błędów:", len(errs))
    for e in errs:
        print("  !!", e)


if __name__ == "__main__":
    main()
