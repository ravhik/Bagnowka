# -*- coding: utf-8 -*-
"""E4 — oświetlenie i wytyczne elektryczne. Podstawa: PW elektryki rev2 (spec_rev2.json — ID zachowane), układ E2 rev. D.
Arkusze: E4-01/E4-02 plan sufitów (RCP), E4-03/E4-04 wytyczne elektryczne (A2 1:50). Zestawienie opraw (format 4.3 + lm, W, CCT, CRI, UGR,
IP, montaż, otwór, grupa, sterowanie, sceny), obliczenia (metoda sprawności + punktowa), sceny, rejestr WE względem rev2."""
import csv
import json
import math

from ezdxf import bbox
from shapely.geometry import Point, box

import e0_plans as P
import e2b
import e2c
import e2d
import src
import wlib as L

S = 50.0
OUT = src.OUTP
CH = "E4-ZMIANA"
# ---------------------------------------------------------------- zmiany względem rev2 (punkty świetlne)
MOVE = {  # ID: (nowe xy, opis zmiany)
    "S1a": ((11250, -14300), "przesunięta poza sofę (zasada: bez opraw nad głowami na sofie)"),
    "S1b": ((11250, -16100), "przesunięta poza szezlong"),
    "Ku3": ((2960, -10550), "taśma podszafkowa → LED we wnęce kącika kawowego (brak szafek wiszących)"),
    "Ku2": ((5060, -11980), "lampa liniowa wisząca w osi półwyspu W01"),
    "Ł2": ((16620, -7700), "LED pod szafką lustrzaną nad blatem 2 umywalek"),
    "ŁP2.03.04": ((7850, -5950), "LED lustra nad umywalką W02 (ściana zach.)"),
    "ŁP2.03.06": ((12110, -7700), "LED wnęki kosmetycznej w kabinie (IP67) zamiast zabudowy"),
    "K2": ((11520, -5500), "LED pionowy przy lustrach wiatrołapu"),
}
PARAM = {"Ku2": "lampa liniowa wisząca 1 szt. nad półwyspem (zamiast opraw punktowych)", "J1": "lampa nad stołem 200 × 100 (oś bez zmian), zaczep ≥ 10 kg"}
NEW = [  # ID, pom., xy, opis, rodzaj, grupa, sterowanie (propozycja)
    ("Ł4", "1.05", (15720, -7700), "LED pionowe boczne przy lustrze — oświetlenie twarzy (2 × 0,9 m)", "tasma", "A", "PWM (RPral) — kanał z rezerwy"),
    ("Ł5", "1.05", (17100, -10950), "LED wnęki kosmetycznej w kabinie, IP67", "tasma", "B", "IO RPral — z Ł3"),
    ("SM6", "1.07", (17600, -15230), "LED za wezgłowiem łóżka (dim-to-warm)", "tasma", "A", "PWM2 (RPral)"),
    ("SM7", "1.07", (13780, -15240), "LED płytkiej zabudowy TV (Ambilight DIY / tło)", "tasma", "A", "PWM2 (RPral)"),
    ("K5", "1.01", (10600, -5600), "LED szczeliny obniżenia GK wiatrołapu", "tasma", "A", "PWM2 (RPral) z K2"),
    ("J4a", "1.10", (6600, -8620), "Kinkiet schodów (dolny)", "kinkiet", "—", "IO R-AUT, przycisk KL10"),
    ("J4b", "1.10", (8600, -8620), "Kinkiet schodów (górny)", "kinkiet", "—", "IO R-AUT, przycisk KL10"),
    ("J5", "1.10", (7950, -11530), "LED krawędzi obniżenia GK nad stołem", "tasma", "A", "PWM1 (R-AUT)"),
    ("ŁP2.03.07", "2.03", (10900, -4680), "LED półki pod skosem przy wannie", "tasma", "A", "PWM1 (RP1)"),
    ("K7", "2.01", (2700, -9250), "Kinkiet / lampa do czytania przy fotelu", "kinkiet", "—", "IO RP1"),
    ("G4", "1.04", (16360, -4300), "Oprawa liniowa nad biurkiem, mikropryzmat UGR < 16 (bez odbić w monitorach)", "downlight", "—", "IO RPral (z G1, osobny klawisz KL3)"),
    ("P5b", "2.05", (15900, -10300), "Druga oprawa ogólna pokoju (strefa biurka/zabawy)", "downlight", "—", "IO RP1 (z P5)"),
    ("P2.05.2", "2.05", (14200, -9000), "Taśma LED wzdłuż ściany (jak 2.02, 2.04), mono 3000 K", "tasma", "A", "PWM (RP1) z rezerwy"),
    ("J6a", "1.10", (6900, -10050), "Oprawa ogólna komunikacji przy schodach", "downlight", "—", "IO R-AUT, KL10/KL11 (z J1 w scenie Goście)"),
    ("J6b", "1.10", (8900, -10050), "Oprawa ogólna komunikacji przy schodach", "downlight", "—", "IO R-AUT (z J6a)"),
    ("J6c", "1.10", (10600, -12250), "Oprawa ogólna przejścia do salonu", "downlight", "—", "IO R-AUT (z J6a)"),
    ("PG3", "2.07", (4250, -11200), "Oprawa przy stacji odkurzacza (czujnik CZ6)", "downlight", "—", "IO RP1"),
]
GK = [  # (ID, kond., pom., prostokąt, opis)
    ("GK1", 0, "1.09", (10105, -17480, 12860, -17230), "karnisz GK 25 cm, spód +2,65, szyna podwójna + tor na lampki, LED zasłon (S3)"),
    ("GK2", 0, "1.10", (5820, -13340, 8820, -13090), "karnisz GK 25 cm, spód +2,65, szyna podwójna, LED (J3), kieszeń zasłony przy półwyspie (Z07)"),
    ("GK3", 0, "1.10", (6750, -12130, 9150, -10930), "obniżenie GK nad stołem 240 × 120, spód +2,60, LED krawędzi (J5), lampa J1 w osi"),
    ("GK4", 0, "1.07", (14260, -17480, 16160, -17230), "karnisz GK 25 cm, spód +2,65, szyna dwutorowa, LED (SM4)"),
    ("GK5", 0, "1.04", (14600, -3790, 15700, -3540), "karnisz GK nad oknem płn. z LED (G3a), szyna dla N10"),
    ("GK6", 0, "1.04", (17370, -5670, 17620, -4770), "karnisz GK nad oknem wsch. z LED (G3b)"),
    ("GK7", 0, "1.01", (9800, -6300, 11400, -4800), "obniżenie GK wiatrołapu, spód +2,60, szczelina LED (K5), K1 w obniżeniu"),
    ("GK8", 0, "1.11", (5560, -13180, 5900, -12900), "kieszeń GK zasłony do sufitu z LED (Z07)"),
]
# ---------------------------------------------------------------- gniazda / LAN / sterowanie — zmiany względem rev2
EMOVE = {"GN19": ((2650, -11900), "zmywarka przesunięta (Z04)"), "GN21": ((3760, -9000), "piekarnik w słupku (Z06)"),
         "GN17": ((7530, -8640), "baza robota we wnęce pod schodami (Z11)"), "GN8": ((17620, -6600), "przy końcu sofy gościnnej W01 (ściana wsch.)")}
ENEW = [  # ID, pom., xy, h [cm], opis
    ("GN80", "1.11", (2650, -10550), 110, "Blat kącika kawowego: 2 × 2P+Z (ekspres Solis, młynek)"),
    ("GN81", "1.05", (16620, -7640), 150, "W szafce lustrzanej: 2 × 2P+Z (suszarka, prostownica, szczoteczka) — Q26"),
    ("GN82", "1.05", (17620, -9800), 50, "Przy WC: 2P+Z (rezerwa — [A1])"),
    ("GN83", "1.08", (11700, -10150), 50, "Przy WC: 2P+Z (rezerwa)"),
    ("GN84", "1.10", (8820, -13200), 240, "Świąteczne nad przeszkleniem O6 (w karniszu GK)"),
    ("GN85", "1.09", (12860, -17300), 240, "Świąteczne nad przeszkleniem O5 (w karniszu GK)"),
    ("GN86", "1.01", (11520, -5500), 200, "Zasilanie luster LED (puszka za lustrem)"),
    ("GN87", "2.07", (4100, -11200), 30, "Stacja odkurzacza pionowego (Q18)"),
    ("GN88", "2.01", (2650, -9500), 30, "Kącik czytania: 2P+Z + USB-C"),
    ("PN5", "2.03", (10050, -8250), 145, "Panel PoE łazienki piętra (poza strefami 0–2), rezerwa 230 V — Q29"),
    ("WD1", "1.10", (11505, -10900), 145, "Monitor wideodomofonu IP (SIP) przy HA1 — strefa dzienna ([A2])"),
    ("KG1", "1.09", (13180, -13700), 0, "Przewód głośnikowy kolumny L w peszlu Ø25 w posadzce od szafki RTV"),
    ("KG2", "1.09", (13180, -16550), 0, "Przewód głośnikowy kolumny P w peszlu Ø25 w posadzce od szafki RTV"),
    ("N10", "1.04", (15150, -3660), 0, "Napęd karnisza 1.04 (D6) — brak punktu w spec_rev2 (R-13)"),
]
OTHER_WE = [("W15", "2.03", "Piec sauny 9 kW → ≈6 kW (kabina 210 × 120 × 205 ≈ 5,2 m³); RP1-Q21 bez zmian kabla, nastawa/dobór pieca", "zmiana parametrów"),
            ("KL10", "1.10", "Stacja przy schodach: dodatkowy klawisz kinkietów J4 (lub k2 J2+J4)", "zmiana"),
            ("J1", "1.10", "Oś stołu zgodna z J1 (Δ 0,04 m) — bez przesunięcia; lampa nad stołem 200 × 100", "bez zmian")]
SCENES = ["Rano", "Gotowanie", "Kolacja", "Film", "Goście", "Noc", "Wyjście", "Nieobecność"]
SC_ROOM = {  # pomieszczenie: {scena: opis poziomów}
    "1.11": ["Ku1 60 %, Ku3 100 %", "Ku1 100 %, Ku2 100 %, Ku3 100 %", "Ku2 40 %, Ku3 30 %", "wył.", "Ku2 60 %, Ku3 60 %", "wył. (czujnik → Ku3 10 %)", "wył.", "symulacja Ku2"],
    "1.10": ["J1 50 %", "J1 70 %", "J1 60 % 2700 K, J3 40 %, J5 30 %", "J3 10 %", "J1 100 %, J3 60 %, J5 60 %", "J2 5 % (stopnie)", "wył.", "symulacja J1"],
    "1.09": ["S3 40 %", "—", "S3 40 %, S4 30 %", "S2 wył., S3 15 % 2200 K, S4 20 % (tło TV)", "S1 80 %, S2 60 %, S3 70 %", "wył.", "wył.", "symulacja S3"],
    "1.07": ["SM1 40 % 3000 K", "—", "—", "SM7 20 %, SM6 15 %", "—", "SM5 5 % (czujnik PIR08)", "wył.", "—"],
    "1.05": ["Ł1 100 %, Ł2 + Ł4 100 %", "—", "—", "—", "Ł2 60 %, Ł3 40 %", "Ł3 10 % (czujnik MW3)", "wył.", "—"],
    "2.03": ["ŁP 100 %, ŁP2.03.04 100 %", "—", "—", "—", "ŁP2.03.07 40 %", "ŁP2.03.05 10 % (czujnik MW7)", "wył.", "—"],
    "1.01": ["K1 100 %", "—", "—", "—", "K1 80 %, K2 + K5 60 %", "KN-P1 5 % (czujnik MW1)", "wszystko wył. po 60 s (długie K1)", "symulacja K1"],
    "2.01": ["K6 60 %", "—", "—", "—", "K6 80 %", "KN1/KN2 5 %", "wył.", "symulacja K6"],
}


def lum_params(pid, room, desc):
    d = desc.lower()
    bath = room in ("1.05", "1.08", "2.03")
    dtw = room in ("1.07", "1.09")
    if "taśma" in d or "led" in d and ("szaf" in d or "blatu" in d or "zabudow" in d or "profil" in d or "wnęk" in d or "pod " in d or "stopni" in d or "karnisz" in d or "pionow" in d or "półki" in d or "krawędzi" in d or "szczelin" in d or "lustr" in d):
        w = 10.0
        for tok in d.replace("≤", " ").replace(",", " ").split():
            if tok.endswith("w") and tok[:-1].replace(".", "").isdigit():
                w = float(tok[:-1])
        return dict(typ="profil LED z taśmą", lm=round(w * 95), W=w, CCT="1800–3000 K (dim-to-warm)" if dtw else "3000 K", CRI=90 if not ("stopni" in d) else 80, UGR="—",
                    IP="IP65" if bath or "kabin" in d else "IP20", montaz="profil wpuszczany/nawierzchniowy z dyfuzorem", otwor="—")
    if "nocna" in d:
        return dict(typ="oprawa nocna dopuszkowa", lm=60, W=2, CCT="2700 K", CRI=80, UGR="—", IP="IP20", montaz="puszka Ø60, h 25–30", otwor="—")
    if "kinkiet" in d:
        return dict(typ="kinkiet", lm=450, W=6, CCT="1800–3000 K (dim-to-warm)" if dtw else "2700 K", CRI=90, UGR="—", IP="IP20", montaz="ścienny", otwor="—")
    if "wisząc" in d or "liniow" in d and "wisząc" in PARAM.get(pid, ""):
        return dict(typ="lampa wisząca" if pid == "J1" else "lampa liniowa wisząca", lm=2500, W=25, CCT="2700 K" if pid == "J1" else "3000 K", CRI=90, UGR="<19",
                    IP="IP20", montaz="zwis, zaczep w stropie", otwor="—")
    if "hermetyczna" in d or "ip65 garaż" in d or "liniowa ip65" in d:
        return dict(typ="oprawa liniowa hermetyczna", lm=4000, W=32, CCT="4000 K", CRI=80, UGR="—", IP="IP65", montaz="natynkowa", otwor="—")
    if "pod ławką" in d:
        return dict(typ="taśma LED silikonowa ≤ 90 °C", lm=400, W=5, CCT="2700 K", CRI=80, UGR="—", IP="IP67", montaz="pod ławą sauny", otwor="—")
    if bath:
        return dict(typ="downlight hermetyczny", lm=800, W=9, CCT="3000 K", CRI=90, UGR="<19", IP="IP44 (IP65 nad kabiną)", montaz="wpuszczany w GK", otwor="Ø75")
    if room in ("1.04", "1.11", "1.10", "2.02", "2.04", "2.05"):
        return dict(typ="downlight/plafon mikropryzmatyczny", lm=1800, W=16, CCT="3000 K", CRI=90, UGR="<19", IP="IP20", montaz="wpuszczany lub natynkowy", otwor="Ø150 / natynk")
    return dict(typ="downlight", lm=900, W=9, CCT="1800–3000 K (dim-to-warm)" if dtw else "3000 K", CRI=90, UGR="<19", IP="IP20", montaz="wpuszczany w puszkę stropową / GK", otwor="Ø75")


def schedule():
    rows = []
    for p in src.rev2_points("E-OSW-PUNKTY"):
        pid, room = p["id"], p["room"]
        xy = p["xy"]
        status = "bez zmian"
        note = ""
        if pid in MOVE:
            xy, note = MOVE[pid]
            status = "przesunięta / zmiana funkcji" if math.dist(xy, p["xy"]) > 250 else "zmiana parametrów"
        if pid in PARAM:
            note = (note + "; " if note else "") + PARAM[pid]
            if status == "bez zmian":
                status = "zmiana parametrów"
        par = lum_params(pid, room, p["desc"] + " " + note)
        rows.append(dict(id=pid, room=room, xy=xy, xy0=p["xy"], desc=p["desc"], grp=p["grp"] or "—", ctrl=p["ctrl"], board=p["board"], status=status, note=note, **par))
    for nid, room, xy, desc, kind, grp, ctrl in NEW:
        par = lum_params(nid, room, desc)
        rows.append(dict(id=nid, room=room, xy=xy, xy0=None, desc=desc, grp=grp, ctrl=ctrl, board="RP1" if room.startswith("2") else ("RPral" if room in ("1.01", "1.02", "1.03", "1.04", "1.05", "1.06", "1.07", "1.08") else "R-AUT"),
                         status="nowa", note="", **par))
    TARGET = {"1.01": 150, "1.02": 100, "1.03": 300, "1.04": 200, "1.05": 200, "1.06": 250, "1.07": 120, "1.08": 200, "1.09": 120, "1.10": 150, "1.11": 200,
              "1.12": 200, "1.13": 200, "2.01": 100, "2.02": 150, "2.03": 200, "2.04": 150, "2.05": 150, "2.06": 250}
    GENERAL = lambda r: r["typ"] not in ("profil LED z taśmą", "oprawa nocna dopuszkowa", "taśma LED silikonowa ≤ 90 °C", "kinkiet")
    for room, Et in TARGET.items():
        gen = [r for r in rows if r["room"] == room and GENERAL(r)]
        if not gen:
            continue
        A = next(q[5] for q in P.E0["rooms"] if q[0] == room)
        need = Et * A / (0.55 * 0.8)
        fixed = sum(r["lm"] for r in gen if "lampa" in r["typ"])
        var = [r for r in gen if "lampa" not in r["typ"]]
        if var:
            each = max(0.0, need - fixed) / len(var)
            pack = next((v for v in (600, 800, 1000, 1200, 1500, 1800, 2200, 2500, 3000, 3500, 4000, 5000) if v >= each), 5000)
            for r in var:
                if pack != r["lm"]:
                    r["lm"], r["W"] = pack, round(pack / 100)
    for r in rows:       # odsunięcie opraw sufitowych od nawiewników/wywiewników PW IS na ≥ 0,40 m
        fl = 1 if r["room"].startswith("2.") else 0
        if not GENERAL(r):
            continue
        for v in src.INST["vent"]:
            if (v["pom"].startswith("2.")) == (fl == 1):
                d = math.dist(v["xy"], r["xy"])
                if d < 300:
                    ux, uy = ((r["xy"][0] - v["xy"][0]) / d, (r["xy"][1] - v["xy"][1]) / d) if d > 1 else (1.0, 0.0)
                    r["xy"] = (v["xy"][0] + ux * 400, v["xy"][1] + uy * 400)
                    r["note"] = (r["note"] + "; " if r["note"] else "") + f"odsunięta od {'nawiewnika' if v['rodzaj'] == 'nawiew' else 'wywiewnika'} {v['pom']} (było {d:.0f} mm) — koordynacja PW IS"
                    r["status"] = "przesunięta / zmiana funkcji"
    for r in rows:
        r["sceny"] = ", ".join(s for s, lv in zip(SCENES, SC_ROOM.get(r["room"], [""] * 8)) if lv and lv not in ("—", "wył.") and (r["id"].split(".")[0][:2] in lv or r["id"] in lv)) or "Rano, Goście (ogólne)"
    return rows


def lumen_calcs(rows):
    """Metoda sprawności: E = Σ Φ · UF · MF / A (UF 0,55 — jasne ściany i sufity, MF 0,8) dla oświetlenia ogólnego
    + metoda punktowa dla blatu kuchni (spoty 36° nad frontem blatu)."""
    target = {"1.01": 150, "1.02": 100, "1.03": 300, "1.04": 200, "1.05": 200, "1.06": 250, "1.07": 120, "1.08": 200, "1.09": 120, "1.10": 150, "1.11": 200,
              "1.12": 200, "1.13": 200, "2.01": 100, "2.02": 150, "2.03": 200, "2.04": 150, "2.05": 150, "2.06": 250}
    out = []
    for room, Et in target.items():
        A = next(r[5] for r in P.E0["rooms"] if r[0] == room)
        gen = [r for r in rows if r["room"] == room and r["typ"] not in ("profil LED z taśmą", "oprawa nocna dopuszkowa", "taśma LED silikonowa ≤ 90 °C", "kinkiet")]
        phi = sum(r["lm"] for r in gen)
        E = phi * 0.55 * 0.8 / max(A, 1)
        out.append((room, round(A, 1), len(gen), phi, round(E), Et, "spełnione" if E >= Et * 0.95 else "uzupełnić LED/zadaniowe"))
    # punktowo: blat kuchni pod spotem 900 lm, kąt 36°, h nad blatem 1,90 m
    ku = next((r["lm"] for r in rows if r["id"] == "Ku1a"), 900)
    I = 0.85 * ku / (2 * math.pi * (1 - math.cos(math.radians(25))))
    E_blat = I / 1.9 ** 2
    I2 = 0.85 * 2500 / (2 * math.pi * (1 - math.cos(math.radians(50))))
    E_pol = I2 / 0.85 ** 2
    E_mirror = (1000 * 0.8 / math.pi) / 0.5
    return out, [(f"Blat kuchni pod Ku1 ({ku} lm, rozsył 50°, 1,90 m)", round(E_blat), 500), ("Półwysep pod lampą liniową (2500 lm, 0,85 m)", round(E_pol), 500),
                 ("Twarz przy lustrze — pionowo (profile boczne 1000 lm/m, 0,5 m)", round(E_mirror), 300),
                 ("Biurko pod G4 (oprawa liniowa 2500 lm, 1,05 m nad blatem) + lampa zadaniowa", round(0.85 * 2500 / math.pi / 1.05 ** 2 * 1.2), 500)]


def build(num, floor, kind, rows):
    P.LATER.clear()
    L.REV, L.STADIUM = "E4", "Stadium: KONCEPCJA • etap E4 oświetlenie i wytyczne elektryczne • 2026-12-10"
    doc, msp = e2c.load(floor)
    e2d.apply(floor, doc, msp)
    for lay in ("W_Meble", "W_Sanitarne_AGD", "W_Rezerwy", "W_Numer_wyposazenia"):
        if lay in doc.layers:
            doc.layers.get(lay).rgb = (200, 200, 200)
    for nm, col in ((CH, 1), ("E4-OPRAWY", 5), ("E4-GK", 8), ("E4-WENT", 4), ("E4-ELEKTR", 5)):
        if nm not in doc.layers:
            doc.layers.add(nm, color=col, lineweight=18)
    title = {("rcp", 0): "Plan sufitów i oświetlenia — parter", ("rcp", 1): "Plan sufitów i oświetlenia — piętro",
             ("el", 0): "Wytyczne elektryczne — parter", ("el", 1): "Wytyczne elektryczne — piętro"}[(kind, floor)]
    sh = L.Sheet(msp, "A2", S, (-2300.0, -19200.0), num, title, "ID wg PW elektryki rev2 (zachowane); zmiany i nowe punkty na czerwono — rejestr WE w E4_oswietlenie.pdf")
    placer = L.Placer(bounds=(*sh.m(22, 12), *sh.m(418, 402)), cell=400.0)
    placer.add_obstacle(*sh.m(sh.tb[0] - 2, sh.tb[1] - 2), *sh.m(sh.tb[2] + 2, sh.tb[3] + 2))
    placer.add_obstacle(*sh.m(418, 10), *sh.m(590, 410))
    placer.add_obstacle(*sh.m(20, 392), *sh.m(330, 410))
    P.PL[0] = placer
    P.base_obstacles(msp, placer)
    for e in msp:
        if e.dxftype() == "LWPOLYLINE" and e.dxf.layer == "W_Numer_pomieszczenia":
            b = bbox.extents([e])
            placer.add_obstacle(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
    fl_rooms = lambda r: (r.startswith("2.")) == (floor == 1)
    if kind == "rcp":
        for gid, fl, room, rc, desc in GK:
            if fl == floor:
                e = L.rect(msp, *rc, "E4-GK")
                e.dxf.linetype, e.dxf.ltscale = "DASHED", S * 0.3
                P.tag(msp, placer, [(gid, 1.6, "OPIS-WB")], ((rc[0] + rc[2]) / 2, (rc[1] + rc[3]) / 2), r=80, color=8, rings=40)
        for v in src.INST["vent"]:
            if (v["pom"].startswith("2.")) == (floor == 1):
                msp.add_circle(v["xy"], 100, dxfattribs={"layer": "E4-WENT"})
                P.tag(msp, placer, [(("N" if v["rodzaj"] == "nawiew" else "W") + str(v["q"]), 1.4, "OPIS-W")], v["xy"], r=110, color=4, rings=40)
        if floor == 0:
            for b in src.BEAMS:
                if b[5] == "dół":
                    e = L.rect(msp, b[1], b[2], b[3], b[4], "E4-GK")
                    e.dxf.linetype, e.dxf.ltscale = "PHANTOM", S * 0.3
        for r in rows:
            if not fl_rooms(r["room"]):
                continue
            lay = CH if r["status"] != "bez zmian" else "E4-OPRAWY"
            x, y = r["xy"]
            if r["typ"].startswith("profil") or r["typ"].startswith("taśma"):
                L.line(msp, (x - 250, y), (x + 250, y), lay).dxf.lineweight = 50
            elif "nocna" in r["typ"] or r["typ"] == "kinkiet":
                msp.add_arc((x, y), 90, 0, 180, dxfattribs={"layer": lay})
            else:
                msp.add_circle((x, y), 110 if "plafon" in r["typ"] or "wisząca" in r["typ"] else 70, dxfattribs={"layer": lay})
                L.line(msp, (x - 90, y), (x + 90, y), lay)
            P.tag(msp, placer, [(r["id"], 1.5, "OPIS-WB")], (x, y), r=120, color=1 if lay == CH else 5, rings=50)
        for p in src.rev2_points("E-OSW-STEROWANIE", floor) + [p for p in src.rev2_points("E-LAN", floor) if p["id"].startswith(("AP", "AU", "ZB"))]:
            if str(p["h"]).startswith("sufit") or p["id"].startswith(("AU", "AP")):
                x, y = p["xy"]
                L.rect(msp, x - 70, y - 70, x + 70, y + 70, "E4-ELEKTR")
                P.tag(msp, placer, [(p["id"], 1.4, "OPIS-W")], (x, y), r=100, color=5, rings=40)
    else:
        moved = {**EMOVE}
        pts = [p for p in src.rev2_points(None, floor) if p["layer"] in ("E-GNIAZDA", "E-LAN", "E-OSW-STEROWANIE") and not str(p["h"]).startswith("sufit")
               and not p["id"].startswith(("CAM", "AU0", "AP04"))]
        for p in pts:
            x, y = moved.get(p["id"], (p["xy"], ""))[0]
            lay = CH if p["id"] in moved else "E4-ELEKTR"
            if p["layer"] == "E-GNIAZDA":
                msp.add_arc((x, y), 80, 0, 180, dxfattribs={"layer": lay})
                L.line(msp, (x - 80, y), (x + 80, y), lay)
            elif p["layer"] == "E-LAN":
                L.rect(msp, x - 60, y - 60, x + 60, y + 60, lay)
            else:
                msp.add_circle((x, y), 60, dxfattribs={"layer": lay})
            P.tag(msp, placer, [(f"{p['id']} h{p['h']}" if str(p["h"]).isdigit() else p["id"], 1.35, "OPIS-W")], (x, y), r=100, color=1 if lay == CH else 5, rings=50)
        for nid, room, xy, h, desc in ENEW:
            if fl_rooms(room):
                x, y = xy
                msp.add_circle((x, y), 70, dxfattribs={"layer": CH})
                L.line(msp, (x - 70, y - 70), (x + 70, y + 70), CH)
                P.tag(msp, placer, [(f"{nid}" + (f" h{h}" if h else ""), 1.45, "OPIS-WB")], (x, y), r=100, color=1, rings=60)
    for e in list(msp):
        if e.dxf.layer in (CH, "E4-OPRAWY", "E4-GK", "E4-WENT", "E4-ELEKTR") and e.dxftype() in ("LINE", "LWPOLYLINE", "CIRCLE", "ARC"):
            P.reg_entity(e)
    P.flush()
    y = 400
    if kind == "rcp":
        sh.t("SUFITY I OPRAWY", 424, y, 2.6, "S-OPISY", "OPIS-B")
        y -= 5
        lines = ["Parter: spód stropu +2,80; obniżenia GK spód +2,60; karnisze GK 25 cm spód +2,65 (nad nadprożem +2,30).",
                 "Piętro: sufit podwieszany 2,50, skosy GK. Oprawy nad łazienkami IP44 (IP65 nad kabiną).",
                 "Bez opraw punktowych nad sofą i łóżkiem; boczne oświetlenie twarzy przy lustrach (Ł4).",
                 "Odstęp opraw od nawiewników/wywiewników ≥ 0,30 m (kontrola E4); bez opraw w obrysie podciągów.",
                 "○ downlight / plafon  ◠ kinkiet, nocna  ━ profil LED  ▭ czujnik/AP/głośnik  - - - GK/karnisz"]
        for gid, fl, room, rc, desc in GK:
            if fl == floor:
                lines.append(f"{gid} ({room}): {desc}")
    else:
        sh.t("WYTYCZNE ELEKTRYCZNE", 424, y, 2.6, "S-OPISY", "OPIS-B")
        y -= 5
        lines = ["◠ gniazdo (h w cm od posadzki)  ▭ LAN  ○ sterowanie (przycisk/panel)  ⊗ nowy punkt E4",
                 "Osprzęt Simon 55 Line, kolor dobrany do tła (jasnoszary mat / kaszmir).",
                 "Panele PoE poza strefami łazienkowymi; przyciski monostabilne przy wejściach."]
        for nid, room, xy, h, desc in ENEW:
            if (room.startswith("2.")) == (floor == 1):
                lines.append(f"{nid} ({room}): {desc}")
        for pid, (xy, d) in EMOVE.items():
            p = next((q for q in src.SPEC["points"] if q["id"] == pid), None)
            if p and (p["room"].startswith("2.")) == (floor == 1):
                lines.append(f"{pid} ({p['room']}): {d}")
    for ln in lines:
        for w in L.wrap(ln, 1.7, 150):
            sh.t(w, 424, y, 1.7, "S-OPISY")
            y -= 3.3
        y -= 0.6
    path = L.OUT / f"{num}.dxf"
    doc.saveas(str(path))
    return path


def checks(rows):
    errs = []
    for r in rows:
        fl = 1 if r["room"].startswith("2.") else 0
        if r["typ"].startswith(("downlight", "plafon", "lampa")) or "downlight" in r["typ"]:
            for v in src.INST["vent"]:
                if (v["pom"].startswith("2.")) == (fl == 1) and math.dist(v["xy"], r["xy"]) < 300:
                    errs.append((r["id"], f"blisko {'nawiewnika' if v['rodzaj'] == 'nawiew' else 'wywiewnika'} {v['pom']} ({math.dist(v['xy'], r['xy']):.0f} mm)"))
            if fl == 0:
                for b in src.BEAMS:
                    if b[5] == "dół" and box(b[1], b[2], b[3], b[4]).buffer(50).contains(Point(r["xy"])):
                        errs.append((r["id"], "w obrysie podciągu " + b[0][:8]))
    for r in rows:   # zasada: brak opraw punktowych nad sofą i łóżkiem (parter)
        if r["typ"].startswith(("downlight", "plafon")) and not r["room"].startswith("2."):
            for zone, nm in (((9380, -16600, 11080, -13600), "sofa"), ((15456, -16175, 17456, -14375), "łóżko")):
                if box(*zone).contains(Point(r["xy"])):
                    errs.append((r["id"], "nad " + nm))
    ids = [r["id"] for r in rows]
    errs += [(i, "duplikat ID") for i in set(ids) if ids.count(i) > 1]
    errs += [(r["id"], "brak grupy/sterowania") for r in rows if not r["ctrl"]]
    return errs


def main():
    rows = schedule()
    errs = checks(rows)
    calc, point = lumen_calcs(rows)
    with open(OUT / "CSV" / "E4_oprawy.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["ID", "Pom.", "Opis (rev2 / E4)", "Typ", "lm", "W", "CCT", "CRI", "UGR", "IP", "Montaż", "Otwór", "Grupa", "Sterowanie", "Rozdzielnica", "Sceny", "x", "y", "Status vs rev2", "Uwagi"])
        for r in rows:
            w.writerow([r["id"], r["room"], r["desc"], r["typ"], r["lm"], r["W"], r["CCT"], r["CRI"], r["UGR"], r["IP"], r["montaz"], r["otwor"], r["grp"], r["ctrl"], r["board"],
                        r["sceny"], round(r["xy"][0]), round(r["xy"][1]), r["status"], r["note"]])
    we = []
    for r in rows:
        if r["status"] != "bez zmian":
            we.append((r["id"], r["room"], "punkt świetlny", "nowy" if r["status"] == "nowa" else "zmiana", f"{r['xy0']}" if r["xy0"] else "—", f"({round(r['xy'][0])}; {round(r['xy'][1])})",
                       r["note"] or r["desc"], f"{r['board']}: {r['ctrl']}" + (" — przydział z rezerwy modułów (≥ 30 % wg 4.4)" if r["status"] == "nowa" else "")))
    for pid, (xy, d) in EMOVE.items():
        p = next(q for q in src.SPEC["points"] if q["id"] == pid)
        we.append((pid, p["room"], "gniazdo", "zmiana", f"{p['xy']}", f"{xy}", d, f"{p['board']}: obwód bez zmian, przesunięcie puszki"))
    for nid, room, xy, h, desc in ENEW:
        we.append((nid, room, "punkt instalacji", "nowy", "—", f"{xy}, h {h}", desc, "obwód gniazd pomieszczenia / LAN z RACK / sterowanie — w rev3"))
    for oid, room, desc, typ in OTHER_WE:
        we.append((oid, room, "urządzenie/sterowanie", typ, "—", "—", desc, "RP1/R-AUT"))
    we = [(f"WE-{i + 1:02d}", *r) for i, r in enumerate(we)]
    with open(OUT / "CSV" / "E4_rejestr_WE.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["WE", "ID rev2/nowe", "Pom.", "Rodzaj", "Nowy/zmiana/usunięty", "Było (xy)", "Jest", "Opis", "Wpływ na moduły i obwody"])
        w.writerows(we)
    with open(OUT / "CSV" / "E4_sceny.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Pomieszczenie"] + SCENES)
        for k, v in SC_ROOM.items():
            w.writerow([k] + v)
    paths = [build("E4-01", 0, "rcp", rows), build("E4-02", 1, "rcp", rows), build("E4-03", 0, "el", rows), build("E4-04", 1, "el", rows)]
    (src.DATA / "e4.json").write_text(json.dumps(dict(errors=errs, calc=calc, point=point, n_rows=len(rows), n_we=len(we),
                                                       status={s: sum(1 for r in rows if r["status"] == s) for s in {r["status"] for r in rows}}), ensure_ascii=False, indent=1), encoding="utf-8")
    print("oprawy:", len(rows), "| WE:", len(we), "| błędy kontroli:", len(errs))
    for e in errs:
        print("  !!", e)
    for c in calc:
        print("  ", c)
    print("  punktowo:", point)


if __name__ == "__main__":
    main()
