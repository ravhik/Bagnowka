# -*- coding: utf-8 -*-
"""E2 rev. D — jak rev. C (W01/W02 + korekty), ale wszystkie nowe meble i sprzęty jako bloki W01 (encje na warstwie 0, BYLAYER)
wstawione na W_Meble / W_Sanitarne_AGD, numery na W_Numer_wyposazenia (h 125, styl Opis, środek), drzwi na A_Stolarka,
znaczniki Z-xx na osobnej warstwie W-KOREKTY-ZNACZNIKI. Dodane usprawnienia mebli Z21–Z25."""
import json
import re

import ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment
from shapely.geometry import box
from shapely.ops import unary_union

import e0_plans as P
import e2
import e2b
import e2c
import src
import wlib as L

S = 50.0
ZLAY = "W-KOREKTY-ZNACZNIKI"
SAN_FID = e2b.SANITARY | {"BID", "R02", "A06", "K04", "K14", "K11", "K06", "K07"}
CORR = list(e2c.CORR) + [
    ("Z21", 0, "1.09", ["W109-01_Sofa_trzyosobowa", "W109-02_Szezlong", "W109-03_Stolik_kawowy"],
     [("S01", (9380, -16600, 10430, -13600), "mebel", "sofa"), ("S02", (10430, -16600, 11080, -15650), "mebel", "szezlong"), ("S03", (10900, -15600, 11600, -14400), "mebel", "stolik")], "01",
     "Sofa modułowa głęboka (105) w układzie L z szezlongiem przy oknie zamiast sofy 3-os. 88 cm i małego szezlongu; jeden większy stolik 70 × 120", "[A1] must-have, [S] 03"),
    ("Z22", 0, "1.10", ["W110-01_Stol_jadalniany", ("W110-0", (8000, -12500, 10500, -10000))],
     [("J01", (6950, -12030, 8950, -11030), "mebel", "stół"), ("J02", (8950, -12030, 10350, -11030), "strefa", "rozłożony do 340")] +
     [(f"J1{i}", (x - 215, y - 215, x + 215, y + 215), "krzeslo", "") for i, (x, y) in enumerate([(7200, -10750), (7950, -10750), (8700, -10750), (7200, -12310), (7950, -12310), (8700, -12310)])],
     "01", "Stół 200 × 100 w osi lampy J1, rozkładany na wschód do 340 (linia przerywana; 10–15 os.); odstępy: schody 1,45, przeszklenie 1,31, hokery 0,91, ściana WC po rozłożeniu 1,19 m; 6 krzeseł obrotowych", "[A2], zasady E2 (≥ 0,90)"),
    ("Z23", 0, "1.11", [("PL", (2640, -9638, 4740, -8980))], [("K02", (2640, -9638, 3460, -8980), "mebel", "")], "",
     "Blat narożny 2,64–3,46 zamiast ciągłego blatu płn. (miejsce na słupek piekarnika i wnękę lodówki Z06)", "porządek rysunku Z06"),
    ("Z24", 1, "2.01", [], [("H01", (10150, -10800, 11850, -10250), "mebel", "szafa"), ("H02", (2700, -10050, 3500, -9250), "krzeslo", "fotel"), ("H03", (3550, -10800, 4150, -10450), "mebel", "regał")], "01",
     "Szafa na pościel 1,7 mb (h 1,95 pod połacią) i kącik czytania przy oknie zach. (fotel, regał)", "Q18"),
    ("Z25", 1, "2.07", [], [("VAC", (4100, -11350, 4400, -11050), "mebel", "")], "01", "Odkurzacz pionowy ze stacją i gniazdem przy wejściu", "Q18, K7"),
]
CREATED = {}
ELNUM = dict(e2c.ELNUM)
ELNUM.update({("Z21", "S01"): "01", ("Z21", "S02"): "02", ("Z21", "S03"): "03", ("Z22", "J01"): "01", ("Z23", "K02"): "",
              ("Z24", "H01"): "01", ("Z24", "H02"): "02", ("Z24", "H03"): "03", ("Z25", "VAC"): "01"})
ELNUM.update({("Z22", f"J1{i}"): f"{i + 2:02d}" for i in range(6)})
NAMES = {"L02": "Kabina_100x100_drzwi_uchylne", "L01": "Blat_2_umywalki", "BID": "Bidetta", "K04": "Blat_ekspres_Aquaphor", "K06": "Zmywarka_60",
         "K07": "Plyta_indukcyjna_okap", "K14": "Slupek_piekarnik", "K11": "Lodowka_Haier_70_wneka_80", "K21": "Kieszen_GK_zaslona", "E01": "Konsola_podwieszana",
         "E02": "Lustra_pionowe_LED", "E04": "Pufa", "J03": "Szafa_pod_schodami", "J04": "Stacja_robota", "J05": "Legowisko_psa", "S04": "Fotel_obrotowy",
         "S07": "Kolumna_L", "S08": "Kolumna_P", "W01": "Stelaz_WC_zabudowa", "W02": "WC_podwieszane", "W03": "Umywalka_blat_86", "R02": "Kosz_zrzutu",
         "A07": "Kabina_100x100", "A04": "Wanna_180", "A01": "Sauna_210x120", "A06": "Zrzut_prania", "S01": "Sofa_modulowa_gleboka", "S02": "Szezlong",
         "S03": "Stolik_kawowy_70x120", "J01": "Stol_200x100_rozkladany", "J02": "Stol_rozlozony_340_opcja", "K02": "Blat_narozny", "H01": "Szafa_na_poscel", "H02": "Fotel", "H03": "Regal",
         "VAC": "Odkurzacz_pionowy"}


def _match(it, spec):
    if isinstance(spec, tuple) and spec[0] == "PL":
        return False
    if isinstance(spec, tuple):
        pref, zone = spec
        c = box(*it["rect"]).centroid
        return it["name"].startswith(pref) and box(*zone).contains(c)
    return it["name"] == spec or (it["name"].startswith(spec.split("_", 1)[0]) and it["name"].endswith(spec.split("_", 1)[1]))


def make_block(doc, name, fid, floor, room, rect, kind, lab):
    blk = doc.blocks.new(name=name, base_point=(0, 0, 0))
    if fid == "VAC":
        L.rect(blk, *rect, "0")
        blk.add_circle(((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2), 90, dxfattribs={"layer": "0"})
    elif fid == "BID":
        L.rect(blk, *rect, "0")
        blk.add_circle(((rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2), min(rect[2] - rect[0], rect[3] - rect[1]) * 0.3, dxfattribs={"layer": "0"})
    else:
        e2b.symbol(blk, (fid, floor, room, rect, None, lab, kind, {"R"}))
    for e in blk:
        e.translate(-rect[0], -rect[1], 0)        # geometria względem punktu wstawienia (lewy dolny narożnik) — jak bloki W01
        e.dxf.layer, e.dxf.color = "0", 256
        if e.dxf.hasattr("lineweight"):
            e.dxf.lineweight = -1
    return blk


def apply(floor, doc, msp):
    items = e2c.w01_items(msp, floor)
    removed, added = [], []
    used = set(b.name for b in doc.blocks)
    for zid, fl, room, rm, new, num, desc, srcs in CORR:
        if fl != floor:
            continue
        for spec in rm:
            if isinstance(spec, tuple) and spec[0] == "PL":
                for e in list(msp):
                    if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "W_Meble":
                        b = bbox.extents([e])
                        if all(abs(a - c) < 30 for a, c in zip((b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y), spec[1])):
                            msp.delete_entity(e)
                            removed.append((zid, "PL zabudowy"))
                continue
            for it in items:
                if _match(it, spec) and it["ent"].is_alive:
                    r = it["rect"]
                    for t in list(msp):
                        if t.dxftype() == "TEXT" and t.dxf.layer == "W_Numer_wyposazenia" and r[0] - 50 <= t.dxf.insert.x <= r[2] + 50 and r[1] - 50 <= t.dxf.insert.y <= r[3] + 50:
                            msp.delete_entity(t)
                    msp.delete_entity(it["ent"])
                    removed.append((zid, it["name"]))
        for fid, rect, kind, lab in new:
            x1, y1, x2, y2 = rect
            if fid == "DOOR_IN":
                msp.add_arc((x1, y1), x2 - x1, 0, 90, dxfattribs={"layer": "A_Stolarka"})
                L.line(msp, (x1, y1), (x1, y1 + (x2 - x1)), "A_Stolarka")
            elif fid == "SLIDE":
                L.rect(msp, x1, y1, x2, y2, "A_Stolarka")
                L.line(msp, (x1 - 800, (y1 + y2) / 2), (x2, (y1 + y2) / 2), "A_Stolarka").dxf.linetype = "DASHED"
            else:
                n = ELNUM.get((zid, fid), "") or "xx"
                base = f"W{room.replace('.', '')}-{n}_{NAMES.get(fid, fid)}"
                name, k = base, 2
                while name in used:
                    name, k = f"{base}_{k}", k + 1
                used.add(name)
                make_block(doc, name, fid, floor, room, rect, kind, lab)
                CREATED[name] = (zid, fid)
                lay = "W_Sanitarne_AGD" if fid in SAN_FID else "W_Meble"
                msp.add_blockref(name, (x1, y1), dxfattribs={"layer": lay})
            added.append((zid, fid, rect))
    return removed, added


def number(msp, placer, rect, txt):
    x1, y1, x2, y2 = rect
    hh = 125.0
    tw, th = L.text_width(txt, hh) + 30, hh * 1.3
    cands = [((x1 + x2) / 2, (y1 + y2) / 2)] + [((x1 + x2) / 2 + dx * (x2 - x1) / 4, (y1 + y2) / 2 + dy * (y2 - y1) / 4) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1))]
    cands += [(x2 + tw / 2 + 40, (y1 + y2) / 2), (x1 - tw / 2 - 40, (y1 + y2) / 2), ((x1 + x2) / 2, y2 + th / 2 + 40), ((x1 + x2) / 2, y1 - th / 2 - 40)]
    for cx, cy in cands:
        b = (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)
        if placer.free(b, 0.0, True):
            break
    t = msp.add_text(txt, height=hh, dxfattribs={"layer": "W_Numer_wyposazenia", "style": "Opis" if "Opis" in msp.doc.styles else "OPIS"})
    t.set_placement((cx, cy), align=TextEntityAlignment.MIDDLE_CENTER)
    placer.add_obstacle(cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)


def build(num, floor, title):
    P.LATER.clear()
    L.REV, L.STADIUM = "E2-D", "Stadium: KONCEPCJA • E2 rev. D: W01/W02 + korekty Z01–Z25 (bloki na warstwach W01) • 2026-12-10"
    doc, msp = e2c.load(floor)
    for nm, col, lw in ((ZLAY, 1, 18), (e2b.POS, 9, 0)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=lw)
    sh = L.Sheet(msp, "A2", S, (-2300.0, -19200.0), num, title, "Podstawa: projekt funkcjonalny W01/W02; nowe i zmienione elementy jako bloki na W_Meble / W_Sanitarne_AGD, znaczniki Z-xx na warstwie W-KOREKTY-ZNACZNIKI")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(418, 402)), cell=400.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(418, 10), *sh.m(590, 410))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))
    P.PL[0] = placer
    e2b.floors(msp, floor)
    removed, added = apply(floor, doc, msp)
    for e in msp:
        t = e.dxftype()
        if e.dxf.layer in ("A_Sciany_PB", "A_Stolarka", "A_Schody", "W_Meble", "W_Sanitarne_AGD", "W_Rezerwy") and t in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
        elif t == "INSERT" and e.dxf.layer.startswith("W_"):
            for v in e.virtual_entities():
                if v.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
                    P.reg_entity(v)
        elif t == "TEXT" and e.dxf.layer in ("W_Numer_wyposazenia", "W_Numer_pomieszczenia", "W_Meble"):
            p = e.dxf.insert
            placer.add_obstacle(p.x - 220, p.y - 110, p.x + 220, p.y + 110)
    first = {}
    for zid, fid, rect in added:
        first.setdefault(zid, rect)
        if ELNUM.get((zid, fid)):
            number(msp, placer, rect, ELNUM[(zid, fid)])
    for zid, fl, room, rm, new, nm, desc, srcs in CORR:
        if fl == floor:
            x1, y1, x2, y2 = first[zid]
            sc = S
            P.LATER.append((1, len(P.LATER), (lambda z=zid, c=((x1 + x2) / 2, (y1 + y2) / 2), r=max(60, min(x2 - x1, y2 - y1) / 2):
                                              L.put_lines(msp, placer, [(z, 1.7, "OPIS-WB")], c[0], c[1], r, sc, layer=ZLAY, color=1, rings=50))))
    P.flush()
    y = 400
    sh.t("KOREKTY I USPRAWNIENIA WZGLĘDEM W01/W02", 424, y, 2.6, "S-OPISY", "OPIS-B")
    y -= 5
    for zid, fl, room, rm, new, nm, desc, srcs in CORR:
        if fl != floor:
            continue
        lines = L.wrap(f"{room}: {desc} [{srcs}]", 1.6, 142)
        sh.t(zid, 424, y, 1.7, "S-OPISY", "OPIS-B")
        for ln in lines:
            sh.t(ln, 434, y, 1.6, "S-OPISY")
            y -= 3.0
        y -= 0.7
    y -= 2.5
    sh.t("WARSTWY", 424, y, 2.2, "S-OPISY", "OPIS-B")
    y -= 4
    for a, b in (("W_Meble", "meble i zabudowy (bloki W{pom}-{nr}_{nazwa})"), ("W_Sanitarne_AGD", "sanitariaty, AGD, urządzenia"), ("W_Numer_wyposazenia", "numery pozycji"),
                 ("W_Numer_pomieszczenia", "numery pomieszczeń w ramce"), ("A_Stolarka", "drzwi (w tym nowe Z08, Z09)"), ("A_Posadzki", "rysunek posadzek P1–P5"),
                 ("W-KOREKTY-ZNACZNIKI", "znaczniki Z-xx (do wyłączenia)")):
        sh.t(a, 424, y, 1.6, "S-OPISY", "OPIS-B")
        sh.t(b, 462, y, 1.6, "S-OPISY")
        y -= 3.0
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    final = []
    for it in e2c.w01_items(msp, floor):
        final.append(dict(name=it["name"], rect=it["rect"], num=it["num"], room=it["room"], layer=it["ent"].dxf.layer))
    return path, removed, added, final


def check(res):
    errs = []
    for zid, fl, room, rm, new, nm, desc, srcs in CORR:
        rooms = unary_union(list(src.room_polys(fl).values()) + ([box(7750, -8300, 10000, -6980)] if fl == 1 else [])).buffer(40, join_style=2)
        doors = e2.door_sectors(fl, "X")
        others = [i for i in res[f"E2-0{fl + 1}"]["final"] if not re.match(rf"W{room.replace('.', '')}-", i["name"]) or True]
        for fid, rect, kind, lab in new:
            if fid in ("DOOR_IN", "SLIDE"):
                continue
            g = box(*rect)
            if not rooms.contains(g):
                errs.append((zid, fid, "poza pomieszczeniem", round(g.difference(rooms).area / 1e6, 3)))
            for n_, sec in doors:
                if sec.intersection(g).area > 2500:
                    errs.append((zid, fid, "skrzydło " + n_, round(sec.intersection(g).area / 1e6, 3)))
            for o in others:
                ob = box(*o["rect"])
                if ob.equals(g) or abs(ob.area - g.area) < 1 and ob.intersection(g).area > 0.98 * g.area:
                    continue
                a = ob.intersection(g).area
                if a > 5000 and not ({fid, o["name"]} & {"K20"}) and not (fid.startswith("J1") or "Stol" in o["name"] or fid == "J01" and "Krzes" in o["name"]):
                    errs.append((zid, fid, "nakłada się na " + o["name"], round(a / 1e6, 3)))
    return errs


def main():
    res = {}
    for num, fl, title in (("E2-01", 0, "Układ funkcjonalny — parter (W01 + korekty i usprawnienia)"), ("E2-02", 1, "Układ funkcjonalny — piętro (W02 + korekty i usprawnienia)")):
        p, removed, added, final = build(num, fl, title)
        res[num] = dict(path=str(p), removed=removed, final=final, items=final)
        print(num, "usunięte:", len(removed), "dodane:", len(added), "bloków po zmianach:", len(final),
              "| na warstwach:", sorted({f["layer"] for f in final}))
    res["errors"] = check(res)
    # e2c_doc oczekuje struktury e2c.json — zapis zgodny (items = stan końcowy, removed = pusty, bo stan końcowy już bez usuniętych)
    out = {k: dict(path=v["path"], items=v["final"], removed=[]) for k, v in res.items() if k.startswith("E2")}
    out["errors"] = res["errors"]
    out["created"] = CREATED
    (src.DATA / "e2c.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("kontrola korekt — błędów:", len(res["errors"]))
    for e in res["errors"]:
        print("  !!", e)


if __name__ == "__main__":
    main()
